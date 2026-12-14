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
