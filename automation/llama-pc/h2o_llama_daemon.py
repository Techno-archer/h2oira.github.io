#!/usr/bin/env python3
"""
H2O & Platinum Ridge — Production Autonomous Daemon (Llama PC)
Runs continuously in production:
  1. Live HTTP Server (/webhook/whatsapp) receiving real Meta WhatsApp Business Cloud API events,
     classifying via live local Ollama (localhost:11434), forwarding to H2O_Response_Daemon.gs,
     and dispatching real WhatsApp Cloud API replies (requires WA_ACCESS_TOKEN & WA_PHONE_NUMBER_ID).
  2. Live Drop-Folder & Workspace Watcher:
     - ~/H2O_Client_Workspaces/Inbound_Transcripts/*.txt|.md -> automatically splits real Gemini
       Meeting Transcripts via local Ollama into:
         (a) Internal Target Report -> ~/H2O_Client_Workspaces/Internal_Target_Reports/
         (b) External Structured Minutes & Action Brief -> ~/H2O_Client_Workspaces/External_Minutes/
       and moves processed transcript to Processed_Transcripts/
     - ~/H2O_Client_Workspaces/State_Triggers/*.json -> executes real workspace provisioning
       for ROUND_2_ADVANCE and CONTRACT_EXECUTED state transitions.
"""

import json
import os
import random
import shutil
import threading
import time
import urllib.request
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs

VERIFY_TOKEN = os.environ.get("WA_VERIFY_TOKEN", "h2o_platinum_ridge_verify_2026")
WA_ACCESS_TOKEN = os.environ.get("WA_ACCESS_TOKEN", "").strip()
WA_PHONE_NUMBER_ID = os.environ.get("WA_PHONE_NUMBER_ID", "").strip()
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/generate")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3.1:8b")
APPS_SCRIPT_WEBHOOK = os.environ.get(
    "H2O_APPS_SCRIPT_WEBHOOK",
    "https://script.google.com/macros/s/AKfycbzIZcZ8NM3IunwVK3aDpScncikRkXri0QxWuf3yr-2kUa2S2jwQb3aQtkRNZ1-rqgg8_Q/exec",
)

BASE_DIR = Path(os.environ.get("H2O_WORKSPACES_DIR", os.path.expanduser("~/H2O_Client_Workspaces")))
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


def resolve_ollama_model() -> str:
    """Query live Ollama /api/tags so we use an actually installed local model."""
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


def classify_whatsapp_message(sender_phone: str, sender_name: str, message_text: str) -> dict:
    prompt = (
        "You are an intake classifier for H2O (Institutional ESG, Governance & Operational Automation) "
        "and Platinum Ridge Communities (Mooinooi, Marikana, Barnardsvlei, Buffelspoort SME & CSI Desk). "
        "Extract a strict JSON object from this real inbound WhatsApp message. Never include internal jargon.\n\n"
        f"Sender Name: {sender_name}\n"
        f"Sender Phone: {sender_phone}\n"
        f"Message: {message_text}\n\n"
        'Return ONLY valid JSON with keys: "pillar", "area", "organization", "tags" (array of 1-3 strings), "summary".'
    )
    try:
        parsed = json.loads(ollama_generate(prompt, json_mode=True, timeout=30))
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
        "organization": f"WhatsApp Lead ({sender_name})",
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


def send_real_whatsapp_reply(to_phone: str, body_text: str) -> None:
    if not (WA_ACCESS_TOKEN and WA_PHONE_NUMBER_ID):
        raise RuntimeError("Missing WA_ACCESS_TOKEN or WA_PHONE_NUMBER_ID for live WhatsApp Cloud API dispatch.")
    url = f"https://graph.facebook.com/v21.0/{WA_PHONE_NUMBER_ID}/messages"
    msg = {
        "messaging_product": "whatsapp",
        "to": to_phone,
        "type": "text",
        "text": {"preview_url": True, "body": body_text},
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(msg).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {WA_ACCESS_TOKEN}",
            "Content-Type": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        log_event("WA_CLOUD_REPLY_SENT", {"to": to_phone, "status": resp.status})


def process_real_transcript(fp: Path) -> None:
    """Process a real Gemini meeting transcript dropped into Inbound_Transcripts/."""
    raw_text = fp.read_text(encoding="utf-8").strip()
    if not raw_text:
        return
    stem = fp.stem
    ref_id = stem.split("_")[0] if "_" in stem else stem

    internal_prompt = (
        f"Analyze this real meeting transcript for {stem}. Produce an INTERNAL H2O TARGET REPORT covering: "
        "1. Confirmed Pain Points & Commercial Reality, 2. Qualification & Decision-Maker Authority, "
        "3. Recommended H2O Pillar / Tier Fit & Scope Band, 4. Risks or Blockers Identified, "
        "5. Concrete Round-2 Deliverable Required to Advance Toward Contract Execution.\n\n"
        f"Transcript:\n{raw_text}"
    )
    external_prompt = (
        f"Summarize this real meeting transcript for {stem} into clean, executive STRUCTURED MINUTES & ACTION BRIEF "
        "suitable for external distribution to all participants. Include: "
        "1. Session Objective & Key Discussion Points, 2. Confirmed Requirements & Scope Priorities, "
        "3. Agreed Round-2 Next Steps & Action Owners. Exclude all internal H2O pricing heuristics or internal terminology.\n\n"
        f"Transcript:\n{raw_text}"
    )

    internal_report = ollama_generate(internal_prompt, json_mode=False, timeout=180)
    external_minutes = ollama_generate(external_prompt, json_mode=False, timeout=180)

    (INTERNAL_REPORTS / f"{stem}_TARGET_REPORT.md").write_text(internal_report + "\n", encoding="utf-8")
    (EXTERNAL_MINUTES / f"{stem}_EXTERNAL_MINUTES.md").write_text(external_minutes + "\n", encoding="utf-8")
    shutil.move(str(fp), str(PROCESSED_TRANSCRIPTS / fp.name))
    log_event("TRANSCRIPT_PROCESSED", {"file": fp.name, "ref_id": ref_id})


def process_state_trigger(fp: Path) -> None:
    """Execute real workspace provisioning when ROUND_2_ADVANCE or CONTRACT_EXECUTED JSON arrives."""
    data = json.loads(fp.read_text(encoding="utf-8"))
    ref_id = data["ref_id"]
    org = data["organization"]
    pillar = data.get("pillar", "General")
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
    while True:
        try:
            for fp in sorted(INBOUND_TRANSCRIPTS.glob("*")):
                if fp.is_file() and fp.suffix.lower() in (".txt", ".md"):
                    process_real_transcript(fp)
            for fp in sorted(STATE_TRIGGERS.glob("*.json")):
                if fp.is_file():
                    process_state_trigger(fp)
        except Exception as exc:
            log_event("WATCHER_ERROR", {"error": str(exc)})
        time.sleep(5)


class ProductionWebhookHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        return

    def do_GET(self):
        qs = parse_qs(urlparse(self.path).query)
        if urlparse(self.path).path == "/health":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({
                "status": "live",
                "ollama_model": resolve_ollama_model(),
                "wa_cloud_configured": bool(WA_ACCESS_TOKEN and WA_PHONE_NUMBER_ID),
                "workspaces_dir": str(BASE_DIR),
            }).encode("utf-8"))
            return

        mode = qs.get("hub.mode", [""])[0]
        token = qs.get("hub.verify_token", [""])[0]
        challenge = qs.get("hub.challenge", [""])[0]
        if mode == "subscribe" and token == VERIFY_TOKEN:
            self.send_response(200)
            self.end_headers()
            self.wfile.write(challenge.encode("utf-8"))
        else:
            self.send_response(403)
            self.end_headers()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        raw_body = self.rfile.read(length).decode("utf-8")
        try:
            event = json.loads(raw_body)
            for entry in event.get("entry", []):
                for change in entry.get("changes", []):
                    val = change.get("value", {})
                    contacts = {c["wa_id"]: c.get("profile", {}).get("name", "WhatsApp Contact") for c in val.get("contacts", [])}
                    for msg in val.get("messages", []):
                        if msg.get("type") != "text":
                            continue
                        sender_phone = msg.get("from", "")
                        sender_name = contacts.get(sender_phone, "WhatsApp Contact")
                        text = msg.get("text", {}).get("body", "").strip()

                        classified = classify_whatsapp_message(sender_phone, sender_name, text)
                        prefix = "PRC-WA-" if "Platinum Ridge" in classified["pillar"] else "H2O-WA-"
                        ref_id = prefix + datetime.now(timezone.utc).strftime("%Y%m%d") + "-" + str(random.randint(1000, 9999))

                        daemon_payload = {
                            "refId": ref_id,
                            "submittedAt": datetime.now(timezone.utc).isoformat(),
                            "pillar": classified["pillar"],
                            "tags": classified["tags"],
                            "qualification": classified["area"],
                            "name": sender_name,
                            "organization": classified["organization"],
                            "email": "",
                            "phone": "+" + sender_phone.lstrip("+"),
                            "notes": f"[WhatsApp Inbound] {classified['summary']}\nRaw: {text}",
                            "page": "https://h2o-esg.com/platinum-ridge/#whatsapp-cloud",
                        }

                        daemon_res = forward_to_apps_script(daemon_payload)
                        deck_url = daemon_res.get("deckUrl", "https://h2o-esg.com/platinum-ridge/")
                        fmt = daemon_res.get("format", "Regional Briefing")

                        reply_text = (
                            f"Thank you {sender_name}. Your inquiry has been logged under Reference *{ref_id}*.\n\n"
                            f"• *Track:* {fmt}\n"
                            f"• *Briefing & Portal:* {deck_url}\n\n"
                            f"Reply with your email address if you would also like calendar invites and structured minutes sent directly."
                        )
                        send_real_whatsapp_reply(sender_phone, reply_text)
                        log_event("WA_INTAKE_ROUTED", {"ref_id": ref_id, "from": sender_phone, "pillar": classified["pillar"]})
        except Exception as exc:
            log_event("WA_WEBHOOK_ERROR", {"error": str(exc)})

        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"EVENT_RECEIVED")


if __name__ == "__main__":
    ensure_dirs()
    t = threading.Thread(target=background_watcher_loop, daemon=True)
    t.start()
    port = int(os.environ.get("PORT", "8787"))
    log_event("DAEMON_STARTED", {"port": port, "model": resolve_ollama_model()})
    print(f"H2O Production Llama Daemon LIVE on 0.0.0.0:{port} (model={resolve_ollama_model()})")
    HTTPServer(("0.0.0.0", port), ProductionWebhookHandler).serve_forever()
