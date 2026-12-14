#!/usr/bin/env python3
"""
H2O "No-Touch" Internal Pipeline Worker (Llama PC)
Handles post-intake lifecycle states from docs/LLAMA_PC_PIPELINE_SPEC.md:
  - NEW_INTAKE        -> Builds pre-summit diagnostic brief packet matched to pillar/tags
  - SUMMIT_COMPLETED  -> Splits Gemini Live Record transcript into:
                         (A) Internal Target Report (to H2O)
                         (B) External Structured Minutes & Action Brief (to Participants)
  - ROUND_2_ADVANCE   -> Provisions Round-2 scoping folder & proposal packet (Session 1 close = Round 2 advance)
  - CONTRACT_EXECUTED -> Provisions full client workspace & ring-fenced milestone ledger
"""

import json
import os
import urllib.request
from datetime import datetime
from pathlib import Path

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/generate")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3.1:8b")
BASE_WORKSPACES = Path(os.environ.get("H2O_WORKSPACES_DIR", os.path.expanduser("~/H2O_Client_Workspaces")))


def run_local_llama(prompt: str) -> str:
    req_body = json.dumps({"model": OLLAMA_MODEL, "prompt": prompt, "stream": False}).encode("utf-8")
    req = urllib.request.Request(OLLAMA_URL, data=req_body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8")).get("response", "").strip()


def split_gemini_transcript(ref_id: str, organization: str, transcript_text: str) -> dict:
    internal_prompt = (
        f"Analyze this Gemini meeting transcript for {ref_id} — {organization}. "
        "Produce an INTERNAL H2O TARGET REPORT covering: "
        "1. Confirmed Pain Points & Commercial Reality, 2. Qualification & Decision-Maker Authority, "
        "3. Recommended H2O Pillar / Tier Fit & Scope Band, 4. Risks or Blockers Identified, "
        "5. Concrete Round-2 Deliverable Required to Advance Toward Contract Execution.\n\n"
        f"Transcript:\n{transcript_text}"
    )
    external_prompt = (
        f"Summarize this meeting transcript for {organization} into clean, executive STRUCTURED MINUTES & ACTION BRIEF "
        "suitable for external distribution to all participants. Include: "
        "1. Session Objective & Key Discussion Points, 2. Confirmed Requirements & Scope Priorities, "
        "3. Agreed Round-2 Next Steps & Action Owners. Exclude all internal H2O pricing heuristics or internal terminology.\n\n"
        f"Transcript:\n{transcript_text}"
    )
    return {
        "internal_target_report": run_local_llama(internal_prompt),
        "external_minutes_brief": run_local_llama(external_prompt),
    }


def provision_round_2_workspace(ref_id: str, organization: str, pillar: str) -> Path:
    safe_org = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in organization).strip("_")
    folder = BASE_WORKSPACES / "Round_2_Pipeline" / f"{ref_id}_{safe_org}"
    folder.mkdir(parents=True, exist_ok=True)
    manifest = {
        "ref_id": ref_id,
        "organization": organization,
        "pillar": pillar,
        "stage": "ROUND_2_ADVANCE",
        "updated_at": datetime.now().isoformat(),
        "deliverables": [
            "01_Internal_Target_Report.md",
            "02_External_Minutes_and_Action_Brief.md",
            "03_Round_2_Scoping_and_Proposal_Draft.md",
        ],
    }
    (folder / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return folder


def provision_contract_workspace(ref_id: str, organization: str, pillar: str) -> Path:
    safe_org = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in organization).strip("_")
    folder = BASE_WORKSPACES / "Active_Clients" / f"{ref_id}_{safe_org}"
    for sub in ("01_Governance_and_Mandate", "02_RingFenced_Milestone_Ledger", "03_Operational_Deliverables", "04_Audit_and_Assurance"):
        (folder / sub).mkdir(parents=True, exist_ok=True)
    return folder


if __name__ == "__main__":
    print("H2O Llama PC Pipeline Worker ready. Base workspace dir:", BASE_WORKSPACES)
