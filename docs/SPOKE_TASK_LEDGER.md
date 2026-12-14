# H2O & Platinum Ridge — Master Intake Strategy & Spoke Rollout Ledger

> **Golden Rule:** Keep permanent written record of every architecture rule, webhook routing branch, and rollout step in this ledger so zero steps are skipped across sessions.

---

## TIER 0 (TOP-LEVEL ENGINE): INTAKE & PROCESS STRATEGY

Every submission from `https://h2o-esg.com` (`H2O-YYYYMMDD-XXXX`) and `https://h2o-esg.com/platinum-ridge/` (`PRC-YYYYMMDD-XXXX`) carries:
- `pillar` (`01 / Operational Automation`, `02 / Institutional Governance`, `03 / Capital Access`, or `Platinum Ridge Communities — ...`)
- `tags` (chosen focus tags / corridor location)
- `qualification` (enterprise tier, sponsor role, or regional town)

### Routing Rule 1: Priority Sponsors & Institutional Decision-Makers -> 1-on-1 Personal Summit
- **Who Qualifies:**
  - Corporate SLP / CSI Sponsors across the Rustenburg–Marikana–Mooinooi–Brits PGM & Chrome corridor
  - Institutional ESG, Green-Bond, or DFI Capital Allocators
  - Multi-site Workshop / Fleet Enterprise decision-makers & Board / King V Governance leads
- **Automated Daemon Actions:**
  1. Log row to private Google Sheet (`Intake_Ledger`) with `PRIORITY = SPONSOR_1ON1`.
  2. Send brushed-metal HTML response from `info@h2o-esg.com` containing their `H2O-` / `PRC-` reference ID, direct link to the matched **5-Slide Deep-Dive Deck**, and **1-on-1 Personal Summit (Google Meet Video Conference)** scheduling invitation.
  3. Send immediate priority alert to `HRH@h2o-esg.com`.
  4. Create high-priority **Google Task** (`[1-ON-1 SUMMIT] <Org> — <Pillar>`) with 24-hour SLA.
  5. Stage a **Google Calendar** 1-on-1 Personal Summit hold with Google Meet enabled.
- **4-Stage Strategized 1-on-1 Summit Protocol:**
  1. **Curated Visual Briefing:** Present the matched 5-slide deck + NotebookLM schematic visuals tailored to their chosen webhook tags.
  2. **Bidirectional Exploration & Pre-Defined Fact-Finding:** Walk through structured diagnostic questions mapped to their chosen focus tags.
  3. **Gemini Live Record & Automated Outputs:** Record the Google Meet session with Gemini -> generate **Target Report**, **Structured Minutes**, and **Action Brief** sent to all participants.
  4. **Close & Next Steps:** Transition into pilot onboarding, ring-fenced milestone ledger, or workflow automation stream.

### Routing Rule 2: SMEs, Single-Site Operators & Community Leads -> Topic-Grouped Conferences
- **Who Qualifies:**
  - Regional SME Back-Office applicants (*Front-Line Triage*, *Promotional Campaigns*, *Full Fractional Operations*)
  - Single-branch workshops & community project applicants across Mooinooi, Marikana, Barnardsvlei, and Buffelspoort
- **Automated Daemon Actions:**
  1. Log row to private Google Sheet (`Intake_Ledger`) with `PRIORITY = GROUP_COHORT`.
  2. Send tailored HTML response from `info@h2o-esg.com` assigning them to the matching **Topic-Grouped Conference** cohort + WhatsApp quick-connect option.
  3. Create **Google Task** under the topic cohort (`[COHORT: <Topic>] <Org>`) so leads batch cleanly by subject.
  4. Attach to the scheduled **Google Calendar** Topic-Grouped Conference session.
- **4-Stage Grouped Conference Protocol:**
  1. **Topic Deck & Visual Walkthrough** -> 2. **Structured Cohort Q&A & Fact-Finding** -> 3. **Gemini Record -> Cohort Summary Brief & Minutes to All Participants** -> 4. **Onboarding Stream Assignment**.

---

## SEQUENTIAL EXECUTION ROADMAP (STEPS 1–3)

### [x] Foundation (Completed)
- Flagship sovereign deck deployed at `https://h2o-esg.com` (`operations/`, `offsite-governance/`, `capital/`).
- Interactive 5-slide briefing decks deployed across all 3 pillars (`/operations/deck.html`, `/offsite-governance/deck.html`, `/capital/deck.html`).
- IP-sanitized **ESG & Institutional Independence Loop** schematic embedded in `capital/deck.html#slide-3` and `capital/index.html`.
- `info@h2o-esg.com` Workspace alias active + live Google Apps Script webhook logging to private Google Sheet.
- **Platinum Ridge Communities** portal staged at `https://h2o-esg.com/platinum-ridge/` (unlinked from flagship nav until Daemon is live).

### [x] STEP 1 — Permanent Strategy & Spoke Task Ledger (`docs/SPOKE_TASK_LEDGER.md`)
- Document Tier-0 Intake & Process Strategy, 1-on-1 Sponsor Summit vs. Topic-Grouped Conference routing rules, and 3-step rollout sequence in Git.

### [x] STEP 2 — Specialised Response, Alert, Google Tasks & Calendar Daemon (`automation/google-apps-script/H2O_Response_Daemon.gs`)
- Upgrade Google Apps Script webhook (`doPost`) with:
  - Deterministic `SPONSOR_1ON1` vs. `GROUP_COHORT` classifier driven by `pillar`, `tags`, and `qualification`.
  - Brushed-metal HTML auto-responder sent from `info@h2o-esg.com` with matched deck links & summit/cohort details.
  - Instant priority alert email to `HRH@h2o-esg.com`.
  - Automated **Google Tasks API** creation (`H2O — 1-on-1 Sponsor Summits` and `H2O — Topic Cohorts` task lists).
  - Automated **Google Calendar** event staging (Google Meet 1-on-1 Summit hold or Topic Cohort session).

### [ ] STEP 3 — WhatsApp-First Regional Layer & Pre-Summit Content Integration (NEXT)
- Generate custom `1200x630` WhatsApp share card (`platinum-ridge/assets/images/og-hub-main.png`) for **Platinum Ridge Communities**.
- Add pre-filled **Click-to-WhatsApp (`wa.me`)** intake buttons onto `/platinum-ridge/index.html` alongside the web intake form.
- Build pillar-specific **Pre-Defined Fact-Finding Checklists & Gemini Summit Output Templates** (Target Report + Minutes/Brief) ready for live rollout calls.
- Perform final pre-launch check and open **Platinum Ridge Communities** to live WhatsApp traffic.
