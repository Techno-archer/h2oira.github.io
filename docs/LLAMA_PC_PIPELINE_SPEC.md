# Peripheral Sub-Project: H2O "No-Touch" Internal Pipeline (Llama PC)

## Purpose
Automate H2O's internal prospect-to-project lifecycle on the **Llama PC** account holder so 30–100+ active enterprise and regional clients operate with near-zero manual admin overhead.

## Pipeline Stages & State Machine

| State in `Intake_Ledger` | Trigger Event | Automated Llama PC Action |
| :--- | :--- | :--- |
| `NEW_INTAKE` | Apps Script `doPost` logs new `SPONSOR_1ON1` or `GROUP_COHORT` row. | Pulls `Pillar` + `Chosen_Tags`, queries matching NotebookLM knowledge base, and attaches a custom **Pre-Summit Briefing Dossier** to the Google Task & local dossier folder. |
| `SUMMIT_COMPLETED` | Gemini Live Record transcript lands in Google Drive (`Meet Recordings`). | Parses transcript by `Ref_ID`, generates **(A) Internal Target Report** (logged to H2O Drive & NotebookLM) and **(B) External Structured Minutes & Action Brief** (emailed via `info@h2o-esg.com`). |
| `ROUND_2_ADVANCE` | Status updated after Session 1 "Close" (advancing to Round 2 — scoping/proposal, NOT final deal close). | Provisions a **Round-2 Scoping Folder**, generates the custom Round-2 Proposal / Pilot Scope Matrix / SLP Dossier, and schedules the Round-2 review task. |
| `CONTRACT_EXECUTED` | Signed mandate / retainer / SLA confirmed. | Provisions full client workspace: dedicated Drive hierarchy, ring-fenced milestone & billing ledger, recurring Google Tasks cadence, and active workflow automation stream. |

---

## Canonical Production Runtime & Vault Pointer Topology (`CANONICAL_UID1001_VAULT_POINTER`)
- **Active System Service:** `/etc/systemd/system/h2o-llama-daemon.service` (enabled via `multi-user.target.wants`), executing `/home/heinrich-hattingh/h2oira.github.io/automation/llama-pc/h2o_llama_daemon.py` strictly under **`User=llama` (`UID 1001`, `Group=ollama`)**.
- **Canonical Gemini API Vault Container (Zero Secret Exposure):** `/etc/h2o/llama_vault.env` (`chmod 0600`, owned by `llama:llama`), seeded from `/home/heinrich-hattingh/IROS_PLATFORM/state/gemini_api_key.txt`. Future sessions must reference this container path directly rather than re-scanning disk or re-running interactive key setup.
- **Canonical Production Workspaces Root:** `/home/llama/H2O_Client_Workspaces/` (`Automated_Meet_Sync/`, `Processed_Transcripts/`, `Internal_Target_Reports/`, `External_Minutes/`, `Ledger_Sync_Events/`, `Round_2_Pipeline/`, `Active_Clients/`, `HUB_RAG_Corpus/`).
- **Non-Interactive Control:** `heinrich-hattingh` (`UID 1000`) holds scoped `NOPASSWD` sudoers authorization (`/etc/sudoers.d/h2o-zero-touch`) for `systemctl restart/status h2o-llama-daemon.service`, and `GET http://127.0.0.1:8787/rehydrate` refreshes the live HUB RAG index on demand.
