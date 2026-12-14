/**
 * H2O & Platinum Ridge Communities — Specialised Response, Alert, Tasks & Calendar Daemon
 * Aligned to Tier-0 Intake & Process Strategy (docs/SPOKE_TASK_LEDGER.md)
 *
 * REQUIRED SERVICES IN APPS SCRIPT EDITOR:
 * 1. Left sidebar -> Services (+) -> Add "Google Tasks API" (Identifier: Tasks)
 * 2. Left sidebar -> Services (+) -> Add "Google Calendar API" (Identifier: Calendar)
 * 3. Deploy -> Manage deployments -> Edit (pencil) -> New version -> Deploy
 */

const CONFIG = {
  ALERT_EMAIL: "HRH@h2o-esg.com",
  SENDER_ALIAS: "info@h2o-esg.com",
  SENDER_NAME: "H2O Institutional & Regional Desk",
  SPREADSHEET_ID: "", // Optional: paste Sheet ID, or leave blank to auto-bind via ScriptProperties
  SHEET_NAME: "Intake_Ledger",
  TIMEZONE: "Africa/Johannesburg",
  SPONSOR_TASK_LIST: "H2O — 1-on-1 Sponsor Summits",
  COHORT_TASK_LIST: "H2O — Topic Cohort Conferences",
  SITE_BASE: "https://h2o-esg.com"
};

function doPost(e) {
  try {
    const raw = (e && e.postData && e.postData.contents) ? e.postData.contents : "{}";
    const data = JSON.parse(raw);

    const refId = data.refId || ("H2O-" + Utilities.formatDate(new Date(), CONFIG.TIMEZONE, "yyyyMMdd-HHmm"));
    const pillar = String(data.pillar || "General Briefing");
    const tags = Array.isArray(data.tags) ? data.tags : (data.tags ? [String(data.tags)] : []);
    const qualification = String(data.qualification || "");
    const name = String(data.name || "Prospective Partner");
    const organization = String(data.organization || "Unspecified Organization");
    const email = String(data.email || "").trim();
    const phone = String(data.phone || "");
    const notes = String(data.notes || "");
    const page = String(data.page || CONFIG.SITE_BASE);

    // 1. Classify Route: SPONSOR_1ON1 vs GROUP_COHORT
    const route = classifyEngagement_(pillar, tags, qualification, notes);

    // 2. Append to Google Sheet Ledger
    logToSheet_({
      submittedAt: data.submittedAt || new Date().toISOString(),
      refId: refId,
      routeTier: route.tier,
      cohortOrFormat: route.formatLabel,
      pillar: pillar,
      tags: tags.join(", "),
      qualification: qualification,
      name: name,
      organization: organization,
      email: email,
      phone: phone,
      notes: notes,
      deckUrl: route.deckUrl,
      page: page
    });

    // 3. Stage Google Calendar Event (with Google Meet link for 1-on-1 Sponsor Summits)
    const calendarInfo = stageCalendarSession_(refId, route, name, organization, email, phone, pillar, tags);

    // 4. Create Prioritised Google Task
    const taskStatus = createPrioritisedTask_(refId, route, name, organization, email, phone, pillar, tags, notes, calendarInfo);

    // 5. Send Brushed-Metal HTML Auto-Responder from info@h2o-esg.com
    if (email && email.indexOf("@") > 0) {
      sendClientAutoResponder_(email, name, organization, refId, pillar, tags, route, calendarInfo);
    }

    // 6. Send Priority Alert to HRH@h2o-esg.com
    sendExecutiveAlert_(refId, route, pillar, tags, qualification, name, organization, email, phone, notes, calendarInfo, taskStatus);

    return ContentService
      .createTextOutput(JSON.stringify({
        status: "ok",
        refId: refId,
        routeTier: route.tier,
        format: route.formatLabel,
        deckUrl: route.deckUrl
      }))
      .setMimeType(ContentService.MimeType.JSON);

  } catch (err) {
    MailApp.sendEmail(
      CONFIG.ALERT_EMAIL,
      "[H2O DAEMON ERROR] Webhook processing exception",
      "Error: " + err.toString() + "\nPayload: " + JSON.stringify(e || {})
    );
    return ContentService
      .createTextOutput(JSON.stringify({ status: "error", message: err.toString() }))
      .setMimeType(ContentService.MimeType.JSON);
  }
}

/**
 * Deterministic classifier driven by pillar, chosen webhook tags, and qualification tier.
 */
function classifyEngagement_(pillar, tags, qualification, notes) {
  const combined = (pillar + " " + tags.join(" ") + " " + qualification + " " + notes).toLowerCase();

  // Match bespoke 5-slide deck
  let deckUrl = CONFIG.SITE_BASE + "/operations/deck.html";
  let topicName = "Operational Automation & Fleet Proof";
  if (combined.indexOf("capital") !== -1 || combined.indexOf("csi") !== -1 || combined.indexOf("slp") !== -1 || combined.indexOf("social assistance") !== -1 || combined.indexOf("green bond") !== -1) {
    deckUrl = CONFIG.SITE_BASE + "/capital/deck.html";
    topicName = "Capital Access, SLP/CSI & Institutional Legibility";
  } else if (combined.indexOf("governance") !== -1 || combined.indexOf("king v") !== -1 || combined.indexOf("audit") !== -1 || combined.indexOf("offsite") !== -1) {
    deckUrl = CONFIG.SITE_BASE + "/offsite-governance/deck.html";
    topicName = "Offsite Governance & Continuous King V Assurance";
  } else if (combined.indexOf("sme back-office") !== -1 || combined.indexOf("platinum ridge") !== -1) {
    deckUrl = CONFIG.SITE_BASE + "/platinum-ridge/";
    topicName = "Platinum Ridge Regional SME Back-Office & Growth";
  }

  // Priority Sponsor Triggers -> 1-on-1 Personal Summit (Google Meet Video Conference)
  const isSponsor =
    combined.indexOf("03 / capital") !== -1 ||
    combined.indexOf("02 / institutional") !== -1 ||
    combined.indexOf("sponsorship") !== -1 ||
    combined.indexOf("csi") !== -1 ||
    combined.indexOf("slp") !== -1 ||
    combined.indexOf("green bond") !== -1 ||
    combined.indexOf("institutional") !== -1 ||
    combined.indexOf("multi-site") !== -1 ||
    combined.indexOf("enterprise") !== -1 ||
    combined.indexOf("board") !== -1 ||
    combined.indexOf("king v") !== -1;

  if (isSponsor) {
    return {
      tier: "SPONSOR_1ON1",
      formatLabel: "1-on-1 Personal Summit (Google Meet Video Conference)",
      topicName: topicName,
      deckUrl: deckUrl,
      slaHours: 24
    };
  }

  return {
    tier: "GROUP_COHORT",
    formatLabel: "Topic-Grouped Roundtable Conference (" + topicName + ")",
    topicName: topicName,
    deckUrl: deckUrl,
    slaHours: 48
  };
}

function getOrCreateLedgerSpreadsheet_() {
  const props = PropertiesService.getScriptProperties();
  const explicitId = (CONFIG.SPREADSHEET_ID || props.getProperty("H2O_LEDGER_SHEET_ID") || "").trim();
  if (explicitId) {
    try {
      return SpreadsheetApp.openById(explicitId);
    } catch (err) {
      Logger.log("openById fallback: " + err);
    }
  }
  const active = getOrCreateLedgerSpreadsheet_();
  if (active) {
    props.setProperty("H2O_LEDGER_SHEET_ID", active.getId());
    return active;
  }
  const created = SpreadsheetApp.create("H2O & Platinum Ridge — Intake Ledger");
  props.setProperty("H2O_LEDGER_SHEET_ID", created.getId());
  Logger.log("Auto-created Ledger Spreadsheet URL: " + created.getUrl());
  return created;
}

function logToSheet_(rowObj) {
  const ss = getOrCreateLedgerSpreadsheet_();
  let sheet = ss.getSheetByName(CONFIG.SHEET_NAME);
  if (!sheet) {
    sheet = ss.insertSheet(CONFIG.SHEET_NAME);
  }
  const headers = [
    "Submitted_At", "Ref_ID", "Route_Tier", "Session_Format", "Pillar",
    "Chosen_Tags", "Qualification", "Name", "Organization", "Email",
    "Phone_WhatsApp", "Notes", "Matched_Deck_URL", "Source_Page"
  ];
  if (sheet.getLastRow() === 0) {
    sheet.appendRow(headers);
    sheet.getRange(1, 1, 1, headers.length).setFontWeight("bold");
  }
  sheet.appendRow([
    rowObj.submittedAt, rowObj.refId, rowObj.routeTier, rowObj.cohortOrFormat,
    rowObj.pillar, rowObj.tags, rowObj.qualification, rowObj.name,
    rowObj.organization, rowObj.email, rowObj.phone, rowObj.notes,
    rowObj.deckUrl, rowObj.page
  ]);
}

function stageCalendarSession_(refId, route, name, organization, email, phone, pillar, tags) {
  try {
    const start = nextBusinessSlot_(route.tier === "SPONSOR_1ON1" ? 1 : 3, route.tier === "SPONSOR_1ON1" ? 10 : 14);
    const end = new Date(start.getTime() + 45 * 60 * 1000);

    const summary = (route.tier === "SPONSOR_1ON1")
      ? "[1-on-1 Personal Summit] " + organization + " (" + refId + ")"
      : "[Topic Roundtable] " + route.topicName + " — " + organization + " (" + refId + ")";

    const description =
      "Reference ID: " + refId + "\n" +
      "Format: " + route.formatLabel + "\n" +
      "Pillar: " + pillar + "\n" +
      "Chosen Focus Tags: " + (tags.join(", ") || "Standard") + "\n" +
      "Participant: " + name + " (" + organization + ")\n" +
      "Contact: " + email + " | " + phone + "\n" +
      "Curated Briefing Deck: " + route.deckUrl + "\n\n" +
      "SESSION PROTOCOL:\n" +
      "1. Curated Slide Deck & Visual Briefing\n" +
      "2. Bidirectional Exploration & Pre-Defined Fact-Finding Q&A\n" +
      "3. Gemini Live Record -> Target Report, Minutes & Action Brief to All Participants\n" +
      "4. Close & Next Steps (Automation Integration & Workflow Streams)";

    // Use Calendar Advanced Service so Google Meet link is generated automatically
    const eventResource = {
      summary: summary,
      description: description,
      start: { dateTime: start.toISOString(), timeZone: CONFIG.TIMEZONE },
      end: { dateTime: end.toISOString(), timeZone: CONFIG.TIMEZONE },
      conferenceData: {
        createRequest: {
          requestId: refId + "-" + Date.now(),
          conferenceSolutionKey: { type: "hangoutsMeet" }
        }
      }
    };

    const created = Calendar.Events.insert(eventResource, "primary", { conferenceDataVersion: 1 });
    return {
      status: "STAGED",
      when: Utilities.formatDate(start, CONFIG.TIMEZONE, "EEE, dd MMM yyyy 'at' HH:mm 'SAST'"),
      meetLink: created.hangoutLink || created.htmlLink || "",
      htmlLink: created.htmlLink || ""
    };
  } catch (e) {
    return { status: "MANUAL_HOLD_NEEDED (" + e.message + ")", when: "Within " + route.slaHours + "h", meetLink: "", htmlLink: "" };
  }
}

function nextBusinessSlot_(daysAhead, hourOfDay) {
  const d = new Date();
  d.setDate(d.getDate() + daysAhead);
  while (d.getDay() === 0 || d.getDay() === 6) {
    d.setDate(d.getDate() + 1);
  }
  d.setHours(hourOfDay, 0, 0, 0);
  return d;
}

function createPrioritisedTask_(refId, route, name, organization, email, phone, pillar, tags, notes, calendarInfo) {
  try {
    const listTitle = (route.tier === "SPONSOR_1ON1") ? CONFIG.SPONSOR_TASK_LIST : CONFIG.COHORT_TASK_LIST;
    const taskListId = getOrCreateTaskList_(listTitle);

    const due = new Date(Date.now() + route.slaHours * 3600 * 1000);
    const taskBody = {
      title: "[" + refId + "] " + organization + " — " + route.formatLabel,
      due: due.toISOString(),
      notes:
        "Contact: " + name + " | " + email + " | " + phone + "\n" +
        "Pillar: " + pillar + "\n" +
        "Chosen Tags: " + (tags.join(", ") || "None") + "\n" +
        "Curated Deck: " + route.deckUrl + "\n" +
        "Calendar Hold: " + calendarInfo.when + "\n" +
        "Meet Link: " + (calendarInfo.meetLink || "Pending") + "\n\n" +
        "Checklist:\n" +
        "[ ] Confirm Summit/Cohort slot with participant\n" +
        "[ ] Load pre-defined fact-finding Q&A for chosen tags\n" +
        "[ ] Record session via Gemini -> distribute Target Report & Minutes\n" +
        "[ ] Trigger implementation workflow stream\n\n" +
        "Client Notes:\n" + notes
    };

    Tasks.Tasks.insert(taskBody, taskListId);
    return "CREATED in '" + listTitle + "'";
  } catch (e) {
    return "TASK_API_DISABLED (" + e.message + ")";
  }
}

function getOrCreateTaskList_(title) {
  const lists = Tasks.Tasklists.list().items || [];
  for (let i = 0; i < lists.length; i++) {
    if (lists[i].title === title) return lists[i].id;
  }
  const created = Tasks.Tasklists.insert({ title: title });
  return created.id;
}

function sendClientAutoResponder_(email, name, organization, refId, pillar, tags, route, calendarInfo) {
  const isSponsor = (route.tier === "SPONSOR_1ON1");
  const subject = isSponsor
    ? "[" + refId + "] Your 1-on-1 Personal Summit & Briefing Deck — H2O"
    : "[" + refId + "] Roundtable Briefing & Cohort Confirmation — H2O";

  const meetBlock = calendarInfo.meetLink
    ? '<p style="margin:12px 0;"><strong>Provisional Google Meet Video Conference:</strong><br/>' +
      calendarInfo.when + '<br/>' +
      '<a href="' + calendarInfo.meetLink + '" style="color:#0f172a;font-weight:bold;">' + calendarInfo.meetLink + '</a><br/>' +
      '<span style="font-size:12px;color:#475569;">We have reserved the next available morning slot to keep momentum moving—simply reply with two alternative times if your schedule is already committed.</span></p>'
    : '';

  const htmlBody =
    '<div style="font-family:Inter,Arial,sans-serif;background:#06090e;color:#f1f5f9;padding:28px;border-radius:8px;max-width:640px;margin:0 auto;border:1px solid #d4af37;">' +
      '<div style="font-family:monospace;font-size:12px;letter-spacing:2px;color:#d4af37;text-transform:uppercase;">H2O // SOVEREIGN OPERATIONS &amp; ESG DESK</div>' +
      '<h2 style="margin:8px 0 14px;color:#ffffff;">Briefing Logged: ' + refId + '</h2>' +
      '<p style="color:#cbd5e1;line-height:1.6;">Good day ' + name + ',</p>' +
      '<p style="color:#cbd5e1;line-height:1.6;">Thank you for engaging with us on behalf of <strong>' + organization + '</strong>. Based on your selected focus (<strong>' + pillar + '</strong>' + (tags.length ? ' &middot; ' + tags.join(', ') : '') + '), your inquiry has been routed to:</p>' +
      '<div style="background:#f8fafc;color:#090d16;border-left:5px solid #d4af37;padding:16px 18px;border-radius:5px;margin:18px 0;">' +
        '<div style="font-family:monospace;font-size:11px;letter-spacing:1.5px;text-transform:uppercase;color:#475569;">ASSIGNED ENGAGEMENT TRACK</div>' +
        '<div style="font-size:16px;font-weight:800;margin:4px 0 8px;">' + route.formatLabel + '</div>' +
        meetBlock +
        '<p style="margin:10px 0 0;"><strong>Curated Briefing Deck:</strong> <a href="' + route.deckUrl + '" style="color:#0f172a;font-weight:bold;">Open Interactive Briefing Deck &rarr;</a></p>' +
      '</div>' +
      '<p style="color:#cbd5e1;font-size:14px;line-height:1.6;"><strong>What to Expect in Our Session:</strong><br/>' +
      '1. Targeted walkthrough of the briefing deck &amp; visual architecture matched to your focus areas.<br/>' +
      '2. Bidirectional exploration &amp; structured diagnostic Q&amp;A.<br/>' +
      '3. Structured session minutes &amp; action brief distributed to all participants, followed by your tailored implementation roadmap.</p>' +
      '<hr style="border:none;border-top:1px solid rgba(255,255,255,0.14);margin:20px 0;" />' +
      '<div style="font-size:12px;color:#94a3b8;">Reference: ' + refId + ' &middot; Direct Desk: <a href="mailto:info@h2o-esg.com" style="color:#d4af37;">info@h2o-esg.com</a> &middot; WhatsApp: <a href="https://wa.me/27772968632" style="color:#4ade80;">+27 77 296 8632</a></div>' +
    '</div>';

  try {
    GmailApp.sendEmail(email, subject, "Briefing logged: " + refId + ". View deck: " + route.deckUrl, {
      from: CONFIG.SENDER_ALIAS,
      name: CONFIG.SENDER_NAME,
      htmlBody: htmlBody
    });
  } catch (e) {
    MailApp.sendEmail(email, subject, "Briefing logged: " + refId + ". View deck: " + route.deckUrl, {
      name: CONFIG.SENDER_NAME,
      htmlBody: htmlBody
    });
  }
}

function sendExecutiveAlert_(refId, route, pillar, tags, qualification, name, organization, email, phone, notes, calendarInfo, taskStatus) {
  const badge = (route.tier === "SPONSOR_1ON1") ? "[1-ON-1 SPONSOR SUMMIT]" : "[TOPIC COHORT]";
  const subject = badge + " " + organization + " — " + refId;
  const body =
    "NEW INTAKE ROUTED (" + route.tier + ")\n" +
    "========================================\n" +
    "Ref ID:        " + refId + "\n" +
    "Session Track: " + route.formatLabel + "\n" +
    "Pillar:        " + pillar + "\n" +
    "Chosen Tags:   " + (tags.join(", ") || "None") + "\n" +
    "Qualification: " + qualification + "\n" +
    "Contact:       " + name + " (" + organization + ")\n" +
    "Email:         " + email + "\n" +
    "Phone/WA:      " + phone + "\n" +
    "Matched Deck:  " + route.deckUrl + "\n" +
    "Calendar Hold: " + calendarInfo.when + "\n" +
    "Google Meet:   " + (calendarInfo.meetLink || "N/A") + "\n" +
    "Google Task:   " + taskStatus + "\n\n" +
    "Notes:\n" + notes;

  MailApp.sendEmail(CONFIG.ALERT_EMAIL, subject, body);
}
