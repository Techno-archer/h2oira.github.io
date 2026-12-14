# H2O & Platinum Ridge — Master Intake Strategy & Spoke Rollout Ledger

> **Golden Rule:** Keep permanent written record of every architecture rule, webhook routing branch, NotebookLM intelligence mapping, and rollout step in this ledger so zero steps are skipped across sessions.

---

## TIER 0 (TOP-LEVEL ENGINE): INTAKE & PROCESS STRATEGY

Every submission from `https://h2o-esg.com` (`H2O-YYYYMMDD-XXXX`) and `https://h2o-esg.com/platinum-ridge/` (`PRC-YYYYMMDD-XXXX`) is classified by `pillar`, `tags`, and `qualification` into one of two engagement tracks:

### Routing Rule 1: Priority Sponsors & Institutional Decision-Makers -> 1-on-1 Personal Summit
- **Who Qualifies:**
  - Corporate SLP / CSI Sponsors across the Rustenburg–Marikana–Mooinooi–Brits PGM & Chrome corridor
  - Institutional ESG, Green-Bond, or DFI Capital Allocators
  - Multi-site Workshop / Fleet Enterprise decision-makers & Board / King V Governance leads
- **Automated Daemon Actions:**
  1. Log row to private Google Sheet (`Intake_Ledger`) with `PRIORITY = SPONSOR_1ON1`.
  2. Send brushed-metal HTML response from `info@h2o-esg.com` containing their `H2O-` / `PRC-` reference ID, direct link to the matched **5-Slide Deep-Dive Deck**, and a **provisional next-business-day 10:00 SAST (45-min) 1-on-1 Personal Summit (Google Meet)** hold (setting an immediate "let's go" pace while inviting them to reply with their earliest alternative slot if already booked).
  3. Send immediate priority alert to `HRH@h2o-esg.com`.
  4. Create high-priority **Google Task** (`[1-ON-1 SUMMIT] <Org> — <Pillar>`) with 24-hour SLA.
  5. Stage **Google Calendar** 1-on-1 Personal Summit hold with Google Meet conference link auto-generated.
- **4-Stage Strategized 1-on-1 Summit Protocol:**
  1. **Curated Bespoke Briefing (NotebookLM-Primed):** Pull intelligence from the topic-specific NotebookLM knowledge base matched to their chosen webhook tags to generate tailor-made briefing visuals, explainers, and deck supplements (zero generic templates).
  2. **Bidirectional Exploration & Pre-Defined Fact-Finding:** Walk through structured diagnostic Q&A mapped to their chosen focus tags.
  3. **Gemini Live Record & Dual-Destination Outputs:**
     - **Target Report (Internal to H2O):** Routed back into H2O's intelligence ledger & NotebookLM corpus to sharpen diagnostics, scope pricing, and system design.
     - **Structured Minutes & Action Brief (External to All Participants):** Clean, jargon-free minutes and next-step action brief sent to every participant.
  4. **Session Close -> Advance to Next Round (`ROUND_2_ADVANCE`):** Conclude Session 1 by locking the Round-2 scoping/proposal deliverable (advancing to the next round — not final contract close yet), feeding into H2O's internal workflow pipeline.

### Routing Rule 2: SMEs, Single-Site Operators & Community Leads -> Topic-Grouped Conferences
- **Who Qualifies:**
  - Regional SME Back-Office applicants (*Front-Line Triage*, *Promotional Campaigns*, *Full Fractional Operations*)
  - Single-branch workshops & community project applicants across Mooinooi, Marikana, Barnardsvlei, and Buffelspoort
- **Automated Daemon Actions:**
  1. Log row to private Google Sheet (`Intake_Ledger`) with `PRIORITY = GROUP_COHORT`.
  2. Send tailored HTML response from `info@h2o-esg.com` assigning them to the matching **Topic-Grouped Roundtable Conference** cohort + WhatsApp quick-connect option.
  3. Create **Google Task** under the topic cohort (`[COHORT: <Topic>] <Org>`) so leads batch cleanly by subject.
  4. Stage **Google Calendar** Topic-Grouped Conference slot.
- **4-Stage Grouped Conference Protocol:**
  1. **NotebookLM-Primed Topic Deck & Visual Walkthrough** -> 2. **Structured Cohort Q&A & Fact-Finding** -> 3. **Gemini Live Record -> Internal Target Report (to H2O) + Cohort Minutes & Brief (to All Participants)** -> 4. **Onboarding Stream Assignment**.

---

## TOPIC-SPECIFIC NOTEBOOKLM INTELLIGENCE MAPPING

| Intake Pillar / Chosen Tags | Primed NotebookLM Knowledge Base | Bespoke Output Generated Pre-Summit |
| :--- | :--- | :--- |
| **01 / Operational Automation** (Workshop, Fleet, Front-Desk Triage) | `Notebook 1: Real Data Intake and Front Desk Architecture Strategy` (+ sanitized operational workflows) | Custom branch-flow explainer, quote-to-bay bottleneck map & pilot ROI brief |
| **02 / Institutional Governance** (King V, Board Assurance, Offsite Desk) | `Judgment Scarcity: The H2O Strategic Reasoning Architecture` & `System Hardening & Precedent Alignment` | Retainer vs. Big-4 consulting comparison brief & continuous assurance architecture |
| **03 / Capital Access** (Green Bonds, DFI, Corporate SLP / CSI) | `H2O ESG Master Context` & `Notebook 3: H2O Treasury Subscription Confirmation and Participation Instrument` | Ring-fenced disbursement ledger brief & ESG / SLP legibility dossier |
| **Platinum Ridge Communities** (Mooinooi, Marikana, Barnardsvlei, Buffelspoort) | Dedicated `Platinum Ridge Communities — Western Limb SME & CSI Desk` Notebook | Corridor SLP/CSI project brief or tailored SME back-office onboarding pack |

---

## SEQUENTIAL EXECUTION ROADMAP (STEPS 1–3)

### [x] Foundation (Completed)
- Flagship sovereign deck deployed at `https://h2o-esg.com` (`operations/`, `offsite-governance/`, `capital/`).
- Interactive 5-slide briefing decks deployed across all 3 pillars (`/operations/deck.html`, `/offsite-governance/deck.html`, `/capital/deck.html`).
- IP-sanitized **ESG & Institutional Independence Loop** schematic embedded in `capital/deck.html#slide-3` and `capital/index.html`.
- `info@h2o-esg.com` Workspace alias active + live Google Apps Script webhook logging to private Google Sheet.
- **Platinum Ridge Communities** portal staged at `https://h2o-esg.com/platinum-ridge/` (unlinked from flagship nav until Daemon & WhatsApp layer are live).

### [x] STEP 1 — Permanent Strategy & Spoke Task Ledger (`docs/SPOKE_TASK_LEDGER.md`)
- Document Tier-0 Intake & Process Strategy, 1-on-1 Sponsor Summit vs. Topic-Grouped Conference routing rules, NotebookLM intelligence mapping, and 3-step rollout sequence in Git.

### [x] STEP 2 — Specialised Response, Alert, Google Tasks & Calendar Daemon (`automation/google-apps-script/H2O_Response_Daemon.gs`)
- Upgraded Google Apps Script webhook (`doPost`) with deterministic `SPONSOR_1ON1` vs. `GROUP_COHORT` classifier, brushed-metal HTML auto-responder (`info@h2o-esg.com`) with next-business-day 10:00 SAST anchor + easy time-propose reply, priority alert (`HRH@h2o-esg.com`), Google Tasks API integration, and Google Calendar Meet staging.
- **Activation Gate:** Paste `automation/google-apps-script/H2O_Response_Daemon.gs` into Apps Script `Code.gs`, enable **Google Tasks API** & **Google Calendar API** under Services, and deploy a New Version.

### [x] STEP 3 — WhatsApp-First Regional Layer & Pre-Summit Content Integration (`+27 77 296 8632` + `docs/SUMMIT_PLAYBOOKS.md`)
- Generate custom `1200x630` WhatsApp share card (`platinum-ridge/assets/images/og-hub-main.png`) for **Platinum Ridge Communities**.
- Add pre-filled **Click-to-WhatsApp (`wa.me`)** intake buttons onto `/platinum-ridge/index.html` alongside the web intake desk.
- Build pillar-specific **Pre-Defined Fact-Finding Checklists & Gemini Summit Output Templates** (Internal Target Report + External Minutes/Brief) ready for live rollout calls.

---

## PERIPHERAL SUB-PROJECT: H2O "NO-TOUCH" INTERNAL PIPELINE (LLAMA PC)
- **Objective:** Automate H2O's internal prospect-to-project lifecycle on the Llama PC account holder so 30–100+ active enterprise and regional clients run with near-zero manual admin overhead.
- **Pipeline Stages to Automate:**
  1. **Webhook & Sheet Watcher:** Detect new `SPONSOR_1ON1` / `GROUP_COHORT` rows and pull matching NotebookLM context to assemble a pre-summit brief packet automatically.
  2. **Post-Summit Gemini Transcript Router:** Ingest Gemini meeting notes -> split into (a) **Internal Target Report** (saved to H2O Drive/NotebookLM) and (b) **External Structured Minutes & Action Brief** (dispatched to participants).
  3. **Round-2 Advancement (`ROUND_2_ADVANCE`):** When Session 1 closes and advances to Round 2 (scoping/proposal stage, prior to final contract execution), auto-provision the Round-2 Scoping Workspace & Proposal Packet.
  4. **Contract Execution (`CONTRACT_EXECUTED`):** Once signed, provision full client workspace, ring-fenced milestone ledger, recurring Google Tasks cadence, and live workflow stream.

---

## FORWARD-LOOKING EXECUTION: WHATSAPP GROUP RESEARCH & TARGET MAPPING
- **Objective:** Before opening public WhatsApp traffic on `https://h2o-esg.com/platinum-ridge/`, conduct targeted WhatsApp group and community channel research across **Mooinooi, Marikana, Barnardsvlei, and Buffelspoort**.
- **Research Deliverables:**
  1. **Target Group Registry:** Earmark active local business forums, workshop/trades groups, agricultural/lodge networks, and ward/community leadership WhatsApp groups along the N4 Rustenburg–Brits belt.
  2. **Group Admin & Gatekeeper Protocol:** Identify group admins and community gatekeepers for sanctioned, high-trust introduction posts (no spam).
  3. **Tailored Drop Assets:** Pair `platinum-ridge/assets/images/og-hub-main.png` (`1200x630` WhatsApp card) with short, value-first WhatsApp voice/text openers mapped to each target group segment.

---

## LLAMA PC + META WHATSAPP CLOUD API BRIDGE (`automation/llama-pc/`)
- **Inbound WhatsApp Catching & Routing (`wa_cloud_bridge.py`):** Official Meta WhatsApp Business Cloud API webhook -> local Llama classification (`localhost:11434`) -> Google Apps Script `H2O_Response_Daemon.gs` -> instant WhatsApp confirmation + Google Task & Calendar routing.
- **Lifecycle Worker (`pipeline_worker.py`):** Automates Gemini transcript splitting (Internal Target Report vs. External Minutes), `ROUND_2_ADVANCE` scoping folders, and `CONTRACT_EXECUTED` client workspaces.

---

## WHATSAPP TARGET GROUP REGISTRY (`docs/WHATSAPP_TARGET_GROUPS.md`)
- **Pre-Launch Research & Gatekeeper Registry:** Structured corridor mapping across **Mooinooi, Marikana, Barnardsvlei, and Buffelspoort** plus pre-approved, zero-jargon WhatsApp openers and final go-live gates.

---

## ACTIVE PRODUCTION DAEMON & GEMINI VAULT POINTER (`UID 1001`)
- **System Service:** `/etc/systemd/system/h2o-llama-daemon.service` running as **`User=llama` (`UID 1001`)** on `127.0.0.1:8787`.
- **Vault Container Pointer:** `/etc/h2o/llama_vault.env` (`chmod 0600`, `llama:llama`, sourced from `/home/heinrich-hattingh/IROS_PLATFORM/state/gemini_api_key.txt`) provides `GEMINI_API_KEY` (`gemini-2.5-flash`) alongside local Ollama (`llama3.2:latest`) with zero public exposure.
- **Workspace Root:** `/home/llama/H2O_Client_Workspaces/`.
