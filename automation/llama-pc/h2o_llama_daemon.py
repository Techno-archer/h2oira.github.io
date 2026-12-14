#!/usr/bin/env python3
"""
H2O & Platinum Ridge — Zero-Touch Production Autonomous Daemon
Runs under dedicated execution account User=llama (UID 1001):
  1. HUB RAG Rehydration Engine:
     - Indexes sterile repo governance & playbook docs + HUB_RAG_Corpus/ into a live
       retrieval index (auto-refreshed every 5 minutes or via GET /rehydrate).
  2. Dual-Engine Synthesis (Local Ollama Llama + Google Gemini API):
     - Local Ollama (localhost:11434, llama3.2:latest) for private local triage.
     - Google Gemini API (GEMINI_API_KEY from chmod 600 local vault) for deep synthesis
       of Internal Target Reports and External Structured Minutes.
  3. Zero-Touch Automated Watchers (Zero Manual File Drops):
     - Auto-ingests synced Gemini Meet transcripts from Automated_Meet_Sync/ -> splits into:
         (a) Internal_Target_Reports/<stem>_TARGET_REPORT.md (for H2O)
         (b) External_Minutes/<stem>_EXTERNAL_MINUTES.md (for Participants)
     - Auto-executes state transitions from Ledger_Sync_Events/*.json for
       ROUND_2_ADVANCE and CONTRACT_EXECUTED workspace provisioning.
"""

import json
import os
import re
import shutil
import threading
import time
import urllib.request
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlparse

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/generate")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3.2:latest")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")

REPO_DIR = Path(os.environ.get("H2O_REPO_DIR", "/home/heinrich-hattingh/h2oira.github.io"))
BASE_DIR = Path(os.environ.get("H2O_WORKSPACES_DIR", "/home/llama/H2O_Client_Workspaces"))

RAG_CORPUS_DIR = BASE_DIR / "HUB_RAG_Corpus"
MEET_SYNC_DIR = BASE_DIR / "Automated_Meet_Sync"
PROCESSED_TRANSCRIPTS = BASE_DIR / "Processed_Transcripts"
INTERNAL_REPORTS = BASE_DIR / "Internal_Target_Reports"
EXTERNAL_MINUTES = BASE_DIR / "External_Minutes"
LEDGER_EVENTS_DIR = BASE_DIR / "Ledger_Sync_Events"
ROUND_2_DIR = BASE_DIR / "Round_2_Pipeline"
ACTIVE_CLIENTS_DIR = BASE_DIR / "Active_Clients"
DAEMON_LOG = BASE_DIR / "daemon_events.jsonl"


def ensure_dirs() -> None:
    for d in (
        RAG_CORPUS_DIR,
        MEET_SYNC_DIR,
        PROCESSED_TRANSCRIPTS,
        INTERNAL_REPORTS,
        EXTERNAL_MINUTES,
        LEDGER_EVENTS_DIR,
        ROUND_2_DIR,
        ACTIVE_CLIENTS_DIR,
    ):
        d.mkdir(parents=True, exist_ok=True)


def log_event(event_type: str, details: dict) -> None:
    record = {"ts": datetime.now(timezone.utc).isoformat(), "event": event_type, **details}
    with open(DAEMON_LOG, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(record) + "\n")


class HubRagStore:
    def __init__(self) -> None:
        self.chunks: list[dict] = []
        self.last_indexed: str = ""

    def rehydrate(self) -> int:
        sources: list[Path] = []
        for rel in ("docs/SPOKE_TASK_LEDGER.md", "docs/SUMMIT_PLAYBOOKS.md", "docs/WHATSAPP_TARGET_GROUPS.md", "docs/LLAMA_PC_PIPELINE_SPEC.md"):
            p = REPO_DIR / rel
            if p.exists():
                sources.append(p)
        if RAG_CORPUS_DIR.exists():
            for p in sorted(RAG_CORPUS_DIR.glob("*")):
                if p.is_file() and p.suffix.lower() in (".md", ".txt", ".json"):
                    sources.append(p)

        new_chunks: list[dict] = []
        for src in sources:
            try:
                text = src.read_text(encoding="utf-8", errors="ignore")
                paragraphs = [blk.strip() for blk in re.split(r"\n\s*\n", text) if len(blk.strip()) > 40]
                for idx, para in enumerate(paragraphs):
                    tokens = set(re.findall(r"[a-z0-9]{3,}", para.lower()))
                    new_chunks.append({
                        "source": f"{src.name}#p{idx+1}",
                        "text": para[:1200],
                        "tokens": tokens,
                    })
            except Exception:
                continue

        self.chunks = new_chunks
        self.last_indexed = datetime.now(timezone.utc).isoformat()
        return len(self.chunks)

    def retrieve(self, query: str, top_k: int = 5) -> str:
        if not self.chunks:
            self.rehydrate()
        q_tokens = set(re.findall(r"[a-z0-9]{3,}", query.lower()))
        if not q_tokens:
            return "\n\n".join(c["text"] for c in self.chunks[:top_k])
        scored = []
        for c in self.chunks:
            overlap = len(q_tokens & c["tokens"])
            if overlap > 0:
                scored.append((overlap, c))
        scored.sort(key=lambda x: x[0], reverse=True)
        selected = [c for _, c in scored[:top_k]] or self.chunks[:top_k]
        return "\n\n".join(f"[{c['source']}]\n{c['text']}" for c in selected)


RAG = HubRagStore()


def resolve_ollama_model() -> str:
    try:
        tags_url = OLLAMA_URL.replace("/api/generate", "/api/tags")
        with urllib.request.urlopen(tags_url, timeout=5) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            models = [m.get("name", "") for m in data.get("models", []) if m.get("name")]
            if OLLAMA_MODEL in models:
                return OLLAMA_MODEL
            for m in models:
                if "llama" in m.lower():
                    return m
            if models:
                return models[0]
    except Exception:
        pass
    return OLLAMA_MODEL


def ollama_generate(prompt: str, json_mode: bool = False, timeout: int = 120) -> str:
    model = resolve_ollama_model()
    payload = {"model": model, "prompt": prompt, "stream": False}
    if json_mode:
        payload["format"] = "json"
    req = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = json.loads(resp.read().decode("utf-8"))
        return raw.get("response", "").strip()


def gemini_generate(prompt: str, timeout: int = 90) -> str:
    if not GEMINI_API_KEY:
        return ollama_generate(prompt, json_mode=False, timeout=timeout)
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            candidates = data.get("candidates", [])
            if candidates:
                parts = candidates[0].get("content", {}).get("parts", [])
                text = "".join(p.get("text", "") for p in parts).strip()
                if text:
                    return text
    except Exception as exc:
        log_event("GEMINI_API_FALLBACK_TO_OLLAMA", {"error": str(exc)})
    return ollama_generate(prompt, json_mode=False, timeout=timeout)


def process_synced_transcript(fp: Path) -> None:
    raw_text = fp.read_text(encoding="utf-8").strip()
    if not raw_text:
        return
    stem = fp.stem
    rag_context = RAG.retrieve(raw_text[:1500], top_k=5)

    internal_prompt = (
        f"Using the H2O HUB RAG standards below, analyze this meeting transcript for {stem}.\n\n"
        f"HUB RAG CONTEXT:\n{rag_context}\n\n"
        "Produce an INTERNAL H2O TARGET REPORT covering:\n"
        "1. Confirmed Pain Points & Commercial Reality\n"
        "2. Qualification & Decision-Maker Authority\n"
        "3. Recommended H2O Pillar / Tier Fit & Scope Band\n"
        "4. Risks or Blockers Identified\n"
        "5. Concrete Round-2 Deliverable Required to Advance Toward Contract Execution (ROUND_2_ADVANCE)\n\n"
        f"Transcript:\n{raw_text}"
    )
    external_prompt = (
        f"Summarize this meeting transcript for {stem} into clean, executive STRUCTURED MINUTES & ACTION BRIEF "
        "suitable for external distribution to all participants. Include:\n"
        "1. Session Objective & Key Discussion Points\n"
        "2. Confirmed Requirements & Scope Priorities\n"
        "3. Agreed Round-2 Next Steps & Action Owners\n"
        "Strictly exclude all internal H2O pricing heuristics or internal terminology.\n\n"
        f"Transcript:\n{raw_text}"
    )

    internal_report = gemini_generate(internal_prompt, timeout=180)
    external_minutes = gemini_generate(external_prompt, timeout=180)

    (INTERNAL_REPORTS / f"{stem}_TARGET_REPORT.md").write_text(internal_report + "\n", encoding="utf-8")
    (EXTERNAL_MINUTES / f"{stem}_EXTERNAL_MINUTES.md").write_text(external_minutes + "\n", encoding="utf-8")
    shutil.move(str(fp), str(PROCESSED_TRANSCRIPTS / fp.name))
    log_event("TRANSCRIPT_PROCESSED", {"file": fp.name, "engine": "gemini+rag" if GEMINI_API_KEY else "ollama+rag"})


def process_ledger_event(fp: Path) -> None:
    data = json.loads(fp.read_text(encoding="utf-8"))
    ref_id = data["ref_id"]
    org = data["organization"]
    state = data["state"]
    safe_org = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in org).strip("_")

    if state == "ROUND_2_ADVANCE":
        target = ROUND_2_DIR / f"{ref_id}_{safe_org}"
        target.mkdir(parents=True, exist_ok=True)
        (target / "round_2_manifest.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
    elif state == "CONTRACT_EXECUTED":
        target = ACTIVE_CLIENTS_DIR / f"{ref_id}_{safe_org}"
        for sub in ("01_Governance_and_Mandate", "02_RingFenced_Milestone_Ledger", "03_Operational_Deliverables", "04_Audit_and_Assurance"):
            (target / sub).mkdir(parents=True, exist_ok=True)
        (target / "contract_manifest.json").write_text(json.dumps(data, indent=2), encoding="utf-8")

    fp.unlink()
    log_event("STATE_PROVISIONED", {"ref_id": ref_id, "state": state, "organization": org})


def background_watcher_loop() -> None:
    cycle = 0
    while True:
        try:
            if cycle % 60 == 0:
                RAG.rehydrate()
            for fp in sorted(MEET_SYNC_DIR.glob("*")):
                if fp.is_file() and fp.suffix.lower() in (".txt", ".md"):
                    process_synced_transcript(fp)
            for fp in sorted(LEDGER_EVENTS_DIR.glob("*.json")):
                if fp.is_file():
                    process_ledger_event(fp)
        except Exception as exc:
            log_event("WATCHER_ERROR", {"error": str(exc)})
        cycle += 1
        time.sleep(5)


class LocalControlHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        return

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/rehydrate":
            count = RAG.rehydrate()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({
                "status": "rehydrated",
                "rag_chunks": count,
                "last_indexed": RAG.last_indexed,
            }).encode("utf-8"))
            return

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps({
            "status": "live",
            "run_uid": os.getuid(),
            "ollama_model": resolve_ollama_model(),
            "gemini_api_configured": bool(GEMINI_API_KEY),
            "gemini_model": GEMINI_MODEL,
            "hub_rag_chunks": len(RAG.chunks),
            "hub_rag_last_indexed": RAG.last_indexed,
            "workspaces_dir": str(BASE_DIR),
        }).encode("utf-8"))


if __name__ == "__main__":
    ensure_dirs()
    chunk_count = RAG.rehydrate()
    t = threading.Thread(target=background_watcher_loop, daemon=True)
    t.start()
    port = int(os.environ.get("PORT", "8787"))
    log_event("DAEMON_STARTED_ZERO_TOUCH", {"uid": os.getuid(), "port": port, "ollama_model": resolve_ollama_model(), "gemini_configured": bool(GEMINI_API_KEY), "rag_chunks": chunk_count})
    print(f"H2O Zero-Touch Daemon LIVE on 127.0.0.1:{port} (uid={os.getuid()}, ollama={resolve_ollama_model()}, gemini={bool(GEMINI_API_KEY)}, rag_chunks={chunk_count})")
    HTTPServer(("127.0.0.1", port), LocalControlHandler).serve_forever()
