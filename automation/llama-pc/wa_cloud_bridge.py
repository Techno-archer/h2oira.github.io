#!/usr/bin/env python3
"""
H2O & Platinum Ridge — Meta WhatsApp Business Cloud API + Local Llama Bridge
Runs on Llama PC:
  1. Receives official Meta WhatsApp Business Cloud API webhook events (POST /webhook/whatsapp)
  2. Uses local Ollama/Llama model (localhost:11434) to classify intent & extract structured fields
  3. Forwards normalized payload to Google Apps Script H2O_Response_Daemon (/exec)
  4. Sends instant WhatsApp Cloud API confirmation reply with Ref_ID & matched deck/summit link
"""

import json
import os
import random
import urllib.request
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

VERIFY_TOKEN = os.environ.get("WA_VERIFY_TOKEN", "h2o_platinum_ridge_verify_2026")
WA_ACCESS_TOKEN = os.environ.get("WA_ACCESS_TOKEN", "")
WA_PHONE_NUMBER_ID = os.environ.get("WA_PHONE_NUMBER_ID", "")
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/generate")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3.1:8b")
APPS_SCRIPT_WEBHOOK = os.environ.get(
    "H2O_APPS_SCRIPT_WEBHOOK",
    "https://script.google.com/macros/s/AKfycbzIZcZ8NM3IunwVK3aDpScncikRkXri0QxWuf3yr-2kUa2S2jwQb3aQtkRNZ1-rqgg8_Q/exec",
)


def classify_with_local_llama(sender_phone: str, sender_name: str, message_text: str) -> dict:
    """Use local Llama on Llama PC to classify WhatsApp inquiry into H2O / Platinum Ridge schema."""
    prompt = (
        "You are an intake router for H2O (Institutional ESG, Governance & Operational Automation) "
        "and Platinum Ridge Communities (Mooinooi, Marikana, Barnardsvlei, Buffelspoort SME & CSI Desk). "
        "Extract a strict JSON object from this inbound WhatsApp message. Do NOT invent internal jargon.\n\n"
        f"Sender Name: {sender_name}\n"
        f"Sender Phone: {sender_phone}\n"
        f"Message: {message_text}\n\n"
        'Return ONLY valid JSON with keys: "pillar", "area", "organization", "tags" (array), "summary".'
    )
    req_body = json.dumps({
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "format": "json",
        "stream": False,
    }).encode("utf-8")

    try:
        req = urllib.request.Request(OLLAMA_URL, data=req_body, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
            parsed = json.loads(raw.get("response", "{}"))
            if isinstance(parsed, dict) and parsed.get("pillar"):
                return parsed
    except Exception:
        pass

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
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def send_whatsapp_reply(to_phone: str, body_text: str) -> None:
    if not (WA_ACCESS_TOKEN and WA_PHONE_NUMBER_ID):
        print(f"[DRY-RUN WA REPLY -> {to_phone}]: {body_text}")
        return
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
    with urllib.request.urlopen(req, timeout=15) as resp:
        print("WA Cloud API sent:", resp.status)


class WhatsAppWebhookHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        qs = parse_qs(urlparse(self.path).query)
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

                        classified = classify_with_local_llama(sender_phone, sender_name, text)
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
                            f"If you would also like email minutes and calendar invites sent directly, reply with your email address."
                        )
                        send_whatsapp_reply(sender_phone, reply_text)
        except Exception as exc:
            print("Webhook error:", exc)

        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"EVENT_RECEIVED")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8787"))
    print(f"Starting H2O Meta WhatsApp Cloud + Local Llama Bridge on port {port}...")
    HTTPServer(("0.0.0.0", port), WhatsAppWebhookHandler).serve_forever()
