#!/usr/bin/env python3
"""
H2O & Platinum Ridge — Rehydrated Production Autonomous Daemon
Runs continuously on Llama PC (under dedicated Llama user or primary user):
  1. HUB RAG Rehydration Engine:
     - Indexes repo knowledge docs (docs/*.md, platinum-ridge/index.html) +
       ~/H2O_Client_Workspaces/HUB_RAG_Corpus/ into a live local retrieval index
       so every brief, classification, and report is grounded in real H2O context.
  2. Dual-Engine Intelligence (Local Ollama Llama + Google Gemini API):
     - Local Ollama (localhost:11434) for zero-leakage local classification & triage.
     - Google Gemini API (GEMINI_API_KEY) for deep synthesis of Pre-Summit Dossiers,
       Internal Target Reports, and External Structured Minutes (with automatic local
       Ollama fallback if offline).
  3. Real Drop-Folder Automation (No Meta WhatsApp Cloud API Required):
     - Inbound_WhatsApp/*.txt|.md       -> Classifies WhatsApp inquiries via HUB RAG + Llama,
                                          logs to H2O_Response_Daemon.gs, and writes ready-to-paste
                                          replies to Outbound_WhatsApp_Replies/.
     - Inbound_Transcripts/*.txt|.md    -> Splits real Gemini meeting transcripts into:
                                          (a) Internal_Target_Reports/<stem>_TARGET_REPORT.md
                                          (b) External_Minutes/<stem>_EXTERNAL_MINUTES.md
     - State_Triggers/*.json            -> Provisions Round_2_Pipeline/ (ROUND_2_ADVANCE) and
                                          Active_Clients/ (CONTRACT_EXECUTED) workspaces.
"""

import json
import os
import random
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
APPS_SCRIPT_WEBHOOK = os.environ.get(
    "H2O_APPS_SCRIPT_WEBHOOK",
    "https://script.google.com/macros/s/AKfycbzIZcZ8NM3IunwVK3aDpScncikRkXri0QxWuf3yr-2kUa2S2jwQb3aQtkRNZ1-rqgg8_Q/exec",
)

REPO_DIR = Path(os.environ.get("H2O_REPO_DIR", os.path.expanduser("~/h2oira.github.io")))
BASE_DIR = Path(os.environ.get("H2O_WORKSPACES_DIR", os.path.expanduser("~/H2O_Client_Workspaces")))

RAG_CORPUS_DIR = BASE_DIR / "HUB_RAG_Corpus"
INBOUND_WHATSAPP = BASE_DIR / "Inbound_WhatsApp"
OUTBOUND_WHATSAPP = BASE_DIR / "Outbound_WhatsApp_Replies"
INBOUND_TRANSCRIPTS = BASE_DIR / "Inbound_Transcripts"
PROCESSED_TRANSCRIPTS = BASE_DIR / "Processed_Transcripts"
INTERNAL_REPORTS = BASE_DIR / "Internal_Target_Reports"
EXTERNAL_MINUTES = BASE_DIR / "External_Minutes"
STATE_TRIGGERS = BASE_DIR / "State_Triggers"
ROUND_2_DIR = BASE_DIR / "Round_2_Pipeline"
ACTIVE_CLIENTS_DIR = BASE_DIR / "Active_Clients"
DAEMON_LOG = BASE_DIR / "daemon_events.jsonl"


def ensure_dirs() -> None:
    for d in (
        RAG_CORPUS_DIR,
        INBOUND_WHATSAPP,
        OUTBOUND_WHATSAPP,
        INBOUND_TRANSCRIPTS,
        PROCESSED_TRANSCRIPTS,
        INTERNAL_REPORTS,
        EXTERNAL_MINUTES,
        STATE_TRIGGERS,
        ROUND_2_DIR,
        ACTIVE_CLIENTS_DIR,
    ):
        d.mkdir(parents=True, exist_ok=True)


def log_event(event_type: str, details: dict) -> None:
    record = {"ts": datetime.now(timezone.utc).isoformat(), "event": event_type, **details}
    with open(DAEMON_LOG, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(record) + "\n")


class HubRagStore:
    """Lightweight, zero-dependency live HUB RAG retriever over repo docs & HUB_RAG_Corpus."""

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
    """Use Google Gemini API when GEMINI_API_KEY is configured, else fallback to local Ollama."""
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


def classify_inquiry(sender_label: str, phone: str, message_text: str) -> dict:
    rag_context = RAG.retrieve(message_text, top_k=4)
    prompt = (
        "You are the H2O & Platinum Ridge intake classifier. Ground your classification in the HUB RAG context below. "
        "Never include internal jargon.\n\n"
        f"HUB RAG CONTEXT:\n{rag_context}\n\n"
        f"Sender: {sender_label} ({phone})\n"
        f"Message: {message_text}\n\n"
        'Return ONLY valid JSON with keys: "pillar", "area", "organization", "tags" (array of 1-3 strings), "summary".'
    )
    try:
        parsed = json.loads(ollama_generate(prompt, json_mode=True, timeout=35))
        if isinstance(parsed, dict) and parsed.get("pillar"):
            return parsed
    except Exception as exc:
        log_event("OLLAMA_CLASSIFY_FALLBACK", {"error": str(exc)})

    low = message_text.lower()
    if any(k in low for k in ["csi", "slp", "sponsor", "funding", "green bond", "esg"]):
        pillar = "Platinum Ridge Communities — ESG & CSI Sponsorship"
        tags = ["Corporate CSI", "SLP", "Sponsor"]
    elif any(k in low for k in ["governance", "king v", "audit", "board"]):
        pillar = "02 / Institutional Governance"
        tags = ["King V", "Governance"]
    elif any(k in low for k in ["workshop", "fleet", "fitment", "pos"]):
        pillar = "01 / Operational Automation"
        tags = ["Operational Automation"]
    else:
        pillar = "Platinum Ridge Communities — SME Back-Office"
        tags = ["SME Back-Office", "WhatsApp Intake"]

    return {
        "pillar": pillar,
        "area": "Mooinooi / Marikana Corridor",
        "organization": sender_label,
        "tags": tags,
        "summary": message_text[:240],
    }


def forward_to_apps_script(payload: dict) -> dict:
    req = urllib.request.Request(
        APPS_SCRIPT_WEBHOOK,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "text/plain;charset=utf-8"},
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def process_inbound_whatsapp_file(fp: Path) -> None:
    """Process a real WhatsApp inquiry note/export dropped into Inbound_WhatsApp/."""
    raw_text = fp.read_text(encoding="utf-8").strip()
    if not raw_text:
        return
    stem = fp.stem
    classified = classify_inquiry(stem, "+27", raw_text)
    prefix = "PRC-WA-" if "Platinum Ridge" in classified["pillar"] else "H2O-WA-"
    ref_id = prefix + datetime.now(timezone.utc).strftime("%Y%m%d") + "-" + str(random.randint(1000, 9999))

    daemon_payload = {
        "refId": ref_id,
        "submittedAt": datetime.now(timezone.utc).isoformat(),
        "pillar": classified["pillar"],
        "tags": classified["tags"],
        "qualification": classified["area"],
        "name": stem,
        "organization": classified["organization"],
        "email": "",
        "phone": "",
        "notes": f"[WhatsApp Drop] {classified['summary']}\nRaw: {raw_text}",
        "page": "https://h2o-esg.com/platinum-ridge/#whatsapp-desk",
    }

    deck_url = "https://h2o-esg.com/platinum-ridge/"
    fmt = "Regional Briefing"
    try:
        res = forward_to_apps_script(daemon_payload)
        deck_url = res.get("deckUrl", deck_url)
        fmt = res.get("format", fmt)
    except Exception as exc:
        log_event("APPS_SCRIPT_FORWARD_WARN", {"ref_id": ref_id, "error": str(exc)})

    reply_draft = (
        f"Good day {stem} — thank you for connecting with us. Your inquiry is logged under Reference *{ref_id}*.\n\n"
        f"• *Assigned Track:* {fmt}\n"
        f"• *Briefing & Portal:* {deck_url}\n\n"
        f"Share your email address if you would also like calendar invites and structured session minutes sent directly."
    )
    (OUTBOUND_WHATSAPP / f"{ref_id}_{stem}_REPLY.txt").write_text(reply_draft + "\n", encoding="utf-8")
    shutil.move(str(fp), str(PROCESSED_TRANSCRIPTS / fp.name))
    log_event("WHATSAPP_DROP_PROCESSED", {"ref_id": ref_id, "file": fp.name, "pillar": classified["pillar"]})


def process_real_transcript(fp: Path) -> None:
    """Process a real Gemini meeting transcript dropped into Inbound_Transcripts/ using HUB RAG + Gemini/Ollama."""
    raw_text = fp.read_text(encoding="utf-8").strip()
    if not raw_text:
        return
    stem = fp.stem
    rag_context = RAG.retrieve(raw_text[:1500], top_k=5)

    internal_prompt = (
        f"Using the H2O HUB RAG standards below, analyze this real meeting transcript for {stem}.\n\n"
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
        f"Summarize this real meeting transcript for {stem} into clean, executive STRUCTURED MINUTES & ACTION BRIEF "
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


def process_state_trigger(fp: Path) -> None:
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
            for fp in sorted(INBOUND_WHATSAPP.glob("*")):
                if fp.is_file() and fp.suffix.lower() in (".txt", ".md"):
                    process_inbound_whatsapp_file(fp)
            for fp in sorted(INBOUND_TRANSCRIPTS.glob("*")):
                if fp.is_file() and fp.suffix.lower() in (".txt", ".md"):
                    process_real_transcript(fp)
            for fp in sorted(STATE_TRIGGERS.glob("*.json")):
                if fp.is_file():
                    process_state_trigger(fp)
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
    log_event("DAEMON_REHYDRATED", {"port": port, "ollama_model": resolve_ollama_model(), "gemini_configured": bool(GEMINI_API_KEY), "rag_chunks": chunk_count})
    print(f"H2O Rehydrated Daemon LIVE on 127.0.0.1:{port} (ollama={resolve_ollama_model()}, gemini={bool(GEMINI_API_KEY)}, rag_chunks={chunk_count})")
    HTTPServer(("127.0.0.1", port), LocalControlHandler).serve_forever()
