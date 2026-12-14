(() => {
  // Optional direct webhook endpoint (Formspree / Google Apps Script / Make)
  // Leave blank to use instant client-side brief generation + mailto dispatch, or paste your endpoint URL:
  const H2O_WEBHOOK_URL = window.H2O_WEBHOOK_URL || "https://script.google.com/macros/s/AKfycbzIZcZ8NM3IunwVK3aDpScncikRkXri0QxWuf3yr-2kUa2S2jwQb3aQtkRNZ1-rqgg8_Q/exec";

  const INTAKE_TAGS = [
    "Explore Fit & Scope",
    "Request Technical Dossier",
    "Benchmark Current Setup",
    "Request Legibility Review",
    "Confidential Executive Briefing"
  ];

  const PILLAR_CONFIG = {
    operations: {
      code: "OPS",
      label: "01 / Workshop & Fleet",
      q1Label: "Operational Scale & Footprint",
      q1Options: [
        "Single Workshop / Fitment Bay (1–5 Bays)",
        "Multi-Branch Workshop or Battery Network (6–25 Bays)",
        "National Distributor / Enterprise Fleet (50+ Vehicles)",
        "Custom Accounting / Point-of-Sale Plugin Integration"
      ],
      q2Label: "Primary Operational Bottleneck",
      q2Options: [
        "Manual VIN / Battery / Parts Lookup & Wrong Fitments",
        "Slow Job-Card Quoting & Inventory Disconnection",
        "Unverified Battery Warranty Claims & Test Logs",
        "Predictive Fleet Maintenance & Stock Visibility"
      ],
      q3Label: "Target Rollout Horizon",
      q3Options: [
        "Immediate Pilot (Within 30 Days)",
        "Next Quarter Rollout (1–3 Months)",
        "Strategic Evaluation & Cost-Benefit Review"
      ],
      placeholder: "Tell us about your current workshop/fleet workflow, accounting software, or specific questions..."
    },
    governance: {
      code: "GOV",
      label: "02 / Offsite Governance",
      q1Label: "Entity & Governance Profile",
      q1Options: [
        "Listed Board / Public Interest Score Entity",
        "Mid-Tier Industrial, Mining or Energy Operator",
        "Multi-Entity Group, Trust or Foundation",
        "Audit & Risk Committee Advisory Mandate"
      ],
      q2Label: "Primary Governance Priority",
      q2Options: [
        "King V Readiness & Board Mandate Alignment",
        "Fractional Offsite Governance Desk (Continuous Retainer)",
        "Live Audit Trail & ISSA 5000 Assurance Preparation",
        "Replacing Fragmented Spreadsheets With Live Controls"
      ],
      q3Label: "Assurance / Board Timeline",
      q3Options: [
        "Ahead of Upcoming Audit / Board Cycle",
        "Within Current Financial Half-Year",
        "Exploratory Governance Architecture Review"
      ],
      placeholder: "Share your entity structure, current board reporting cadence, or specific governance questions..."
    },
    capital: {
      code: "CAP",
      label: "03 / ESG Capital Legibility",
      q1Label: "Project & Sector Classification",
      q1Options: [
        "Clean Energy / Industrial Decarbonization Initiative",
        "Environmental Rehabilitation / Tailings & Resource Stewardship",
        "Green Bond / Sustainability-Linked Underwriting Dossier",
        "Institutional Allocator / Co-Structuring Inquiry"
      ],
      q2Label: "Current Technical & ESG Baseline Status",
      q2Options: [
        "Verified Technical / Laboratory Reports Already Held",
        "Active Operations Seeking Institutional Funding Packaging",
        "Early-Stage Feasibility Requiring Baseline Calibration",
        "Institutional Desk Evaluating Qualified ESG Supply"
      ],
      q3Label: "Capital Engagement Objective",
      q3Options: [
        "Request Capital Legibility Review",
        "Structure Non-Encumbrance Institutional Participation",
        "Align Project Dossier With Green Bond / DFI Standards"
      ],
      placeholder: "Outline your project sector, verified technical/ESG milestones, and specific capital questions..."
    }
  };

  function detectDefaultPillar() {
    const p = window.location.pathname.toLowerCase();
    if (p.includes("/operations")) return "operations";
    if (p.includes("/offsite-governance")) return "governance";
    if (p.includes("/capital")) return "capital";
    return "governance";
  }

  function assetPrefix() {
    const p = window.location.pathname.toLowerCase();
    if (p.includes("/operations") || p.includes("/offsite-governance") || p.includes("/capital")) {
      return "../assets/images/";
    }
    return "assets/images/";
  }

  function injectDrawer() {
    if (document.getElementById("h2o-intake-backdrop")) return;
    const imgBase = assetPrefix();

    const backdrop = document.createElement("div");
    backdrop.id = "h2o-intake-backdrop";
    backdrop.className = "intake-backdrop";
    backdrop.setAttribute("role", "dialog");
    backdrop.setAttribute("aria-modal", "true");
    backdrop.setAttribute("aria-labelledby", "intake-heading");

    backdrop.innerHTML = `
      <aside class="intake-drawer">
        <div class="intake-top">
          <div>
            <span class="intake-eyebrow">TAILORED BRIEFING &amp; INTAKE DESK</span>
            <h2 id="intake-heading">Request More Information</h2>
          </div>
          <button type="button" id="intake-close" class="plaque-btn silver sm">ESC / CLOSE</button>
        </div>

        <p class="intake-lead">
          Select a focus tag and answer three quick scoping dropdowns below so H2O can prepare a tailored briefing, technical dossier, or legibility review.
        </p>

        <div class="field-group">
          <label>Select Inquiry Tag</label>
          <div id="intake-tag-rack" class="tag-rack">
            ${INTAKE_TAGS.map((t, i) => `<button type="button" class="intake-tag${i === 0 ? " selected" : ""}" data-tag="${t}">${t}</button>`).join("")}
          </div>
        </div>

        <form id="h2o-intake-form" class="intake-form">
          <div class="field-group">
            <label for="intake-pillar">Architecture Pillar</label>
            <select id="intake-pillar" name="pillar">
              <option value="operations">01 / Workshop &amp; Fleet</option>
              <option value="governance">02 / Offsite Governance</option>
              <option value="capital">03 / ESG Capital Legibility</option>
            </select>
          </div>

          <div class="field-group">
            <label id="intake-q1-label" for="intake-q1">Scale &amp; Footprint</label>
            <select id="intake-q1" name="q1"></select>
          </div>

          <div class="field-row">
            <div class="field-group">
              <label id="intake-q2-label" for="intake-q2">Primary Focus</label>
              <select id="intake-q2" name="q2"></select>
            </div>
            <div class="field-group">
              <label id="intake-q3-label" for="intake-q3">Target Horizon</label>
              <select id="intake-q3" name="q3"></select>
            </div>
          </div>

          <div class="field-row">
            <div class="field-group">
              <label for="intake-name">Your Name &amp; Role *</label>
              <input id="intake-name" name="name" type="text" required placeholder="Full name &amp; title" />
            </div>
            <div class="field-group">
              <label for="intake-org">Organization / Entity *</label>
              <input id="intake-org" name="org" type="text" required placeholder="Company, fleet, or trust" />
            </div>
          </div>

          <div class="field-row">
            <div class="field-group">
              <label for="intake-email">Work Email *</label>
              <input id="intake-email" name="email" type="email" required placeholder="name@organization.com" />
            </div>
            <div class="field-group">
              <label for="intake-phone">Direct Telephone</label>
              <input id="intake-phone" name="phone" type="tel" placeholder="+27 ..." />
            </div>
          </div>

          <div class="field-group">
            <label for="intake-notes">Specific Questions or Context *</label>
            <textarea id="intake-notes" name="notes" required></textarea>
          </div>

          <div class="intake-actions">
            <button type="submit" class="cta-cluster" style="flex:1;">
              <span class="plaque-btn" style="flex:1;">Send Tailored Request</span>
              <img class="metal-arrow" src="${imgBase}arrow-metal.png" alt="" />
            </button>
            <button type="button" id="intake-copy" class="plaque-btn silver">Copy Brief</button>
          </div>
        </form>

        <div id="intake-receipt" class="intake-receipt" aria-live="polite"></div>

        <div class="intake-footnote">
          Direct Desk: <strong>info@h2o-esg.com</strong> &middot; Inquiries are routed directly to the relevant H2O practice lead under strict confidentiality.
        </div>
      </aside>
    `;

    document.body.appendChild(backdrop);

    let selectedTag = INTAKE_TAGS[0];
    const tagRack = document.getElementById("intake-tag-rack");
    tagRack.addEventListener("click", e => {
      const btn = e.target.closest(".intake-tag");
      if (!btn) return;
      tagRack.querySelectorAll(".intake-tag").forEach(b => b.classList.remove("selected"));
      btn.classList.add("selected");
      selectedTag = btn.dataset.tag;
    });

    const pillarEl = document.getElementById("intake-pillar");
    const q1Label = document.getElementById("intake-q1-label");
    const q1El = document.getElementById("intake-q1");
    const q2Label = document.getElementById("intake-q2-label");
    const q2El = document.getElementById("intake-q2");
    const q3Label = document.getElementById("intake-q3-label");
    const q3El = document.getElementById("intake-q3");
    const notesEl = document.getElementById("intake-notes");
    const formEl = document.getElementById("h2o-intake-form");
    const receiptEl = document.getElementById("intake-receipt");

    function syncPillarFields(pillarKey, preselectContext, preselectTag) {
      const cfg = PILLAR_CONFIG[pillarKey] || PILLAR_CONFIG.governance;
      pillarEl.value = pillarKey;

      q1Label.textContent = cfg.q1Label;
      q1El.innerHTML = cfg.q1Options.map(o => `<option value="${o}">${o}</option>`).join("");

      q2Label.textContent = cfg.q2Label;
      q2El.innerHTML = cfg.q2Options.map(o => `<option value="${o}">${o}</option>`).join("");

      q3Label.textContent = cfg.q3Label;
      q3El.innerHTML = cfg.q3Options.map(o => `<option value="${o}">${o}</option>`).join("");

      notesEl.placeholder = cfg.placeholder;
      if (preselectContext) {
        notesEl.value = `Module Focus: ${preselectContext}\n\n`;
      }
      if (preselectTag) {
        tagRack.querySelectorAll(".intake-tag").forEach(b => {
          const match = b.dataset.tag.toLowerCase() === preselectTag.toLowerCase();
          b.classList.toggle("selected", match);
          if (match) selectedTag = b.dataset.tag;
        });
      }
    }

    pillarEl.addEventListener("change", () => syncPillarFields(pillarEl.value, "", ""));

    function buildPayload() {
      const cfg = PILLAR_CONFIG[pillarEl.value] || PILLAR_CONFIG.governance;
      const stamp = new Date().toISOString().slice(0, 10).replace(/-/g, "");
      const rand = Math.floor(1000 + Math.random() * 9000);
      const refId = `H2O-${cfg.code}-${stamp}-${rand}`;
      const name = document.getElementById("intake-name").value.trim();
      const org = document.getElementById("intake-org").value.trim();
      const email = document.getElementById("intake-email").value.trim();
      const phone = document.getElementById("intake-phone").value.trim() || "Not provided";
      const q1 = q1El.value;
      const q2 = q2El.value;
      const q3 = q3El.value;
      const notes = notesEl.value.trim();

      const structured = {
        reference: refId,
        tag: selectedTag,
        pillar: cfg.label,
        [cfg.q1Label]: q1,
        [cfg.q2Label]: q2,
        [cfg.q3Label]: q3,
        name,
        organization: org,
        email,
        telephone: phone,
        questions: notes
      };

      const body = [
        `INQUIRY REFERENCE: ${refId}`,
        `TAG: ${selectedTag}`,
        `PILLAR: ${cfg.label}`,
        `${cfg.q1Label.toUpperCase()}: ${q1}`,
        `${cfg.q2Label.toUpperCase()}: ${q2}`,
        `${cfg.q3Label.toUpperCase()}: ${q3}`,
        `CONTACT: ${name}`,
        `ORGANIZATION: ${org}`,
        `EMAIL: ${email}`,
        `TELEPHONE: ${phone}`,
        ``,
        `QUESTIONS / CONTEXT:`,
        notes
      ].join("\n");

      return { refId, cfg, org, body, structured };
    }

    formEl.addEventListener("submit", async e => {
      e.preventDefault();
      const { refId, cfg, org, body, structured } = buildPayload();
      const subject = encodeURIComponent(`[${refId}] ${selectedTag} — ${cfg.label} (${org})`);
      const mailBody = encodeURIComponent(body);

      if (H2O_WEBHOOK_URL) {
        try {
          const isGas = H2O_WEBHOOK_URL.includes("script.google.com");
          const res = await fetch(H2O_WEBHOOK_URL, {
            method: "POST",
            redirect: "follow",
            headers: isGas
              ? { "Content-Type": "text/plain;charset=utf-8" }
              : { "Content-Type": "application/json", "Accept": "application/json" },
            body: JSON.stringify(structured)
          });
          if (!res.ok) throw new Error("Webhook HTTP " + res.status);
          receiptEl.innerHTML = `
            <strong>TRANSMITTED &amp; LOGGED (${refId})</strong>
            Your tailored inquiry has been delivered directly to the H2O practice lead. Use <b>Copy Brief</b> if you would like a local copy for your records.
          `;
          receiptEl.classList.add("visible");
          formEl.reset();
          return;
        } catch {
          receiptEl.innerHTML = `
            <strong>DIRECT FALLBACK (${refId})</strong>
            Opening your mail client to dispatch directly to <b>info@h2o-esg.com</b>.
          `;
          receiptEl.classList.add("visible");
        }
      } else {
        receiptEl.innerHTML = `
          <strong>TAILORED BRIEF PREPARED (${refId})</strong>
          Your mail client is opening to send this structured inquiry to <b>info@h2o-esg.com</b>. You can also click <b>Copy Brief</b> to paste it anywhere.
        `;
        receiptEl.classList.add("visible");
      }

      window.location.href = `mailto:info@h2o-esg.com?subject=${subject}&body=${mailBody}`;
    });

    document.getElementById("intake-copy").addEventListener("click", async () => {
      const { refId, body } = buildPayload();
      try {
        await navigator.clipboard.writeText(body);
        receiptEl.innerHTML = `
          <strong>COPIED TO CLIPBOARD (${refId})</strong>
          Formatted inquiry copied. Send to <b>info@h2o-esg.com</b> for a tailored response.
        `;
        receiptEl.classList.add("visible");
      } catch {
        receiptEl.innerHTML = `<strong>REFERENCE ${refId}</strong>Please copy your brief above and email to <b>info@h2o-esg.com</b>.`;
        receiptEl.classList.add("visible");
      }
    });

    const closeDrawer = () => backdrop.classList.remove("open");
    document.getElementById("intake-close").addEventListener("click", closeDrawer);
    backdrop.addEventListener("click", e => { if (e.target === backdrop) closeDrawer(); });
    document.addEventListener("keydown", e => { if (e.key === "Escape") closeDrawer(); });

    window.openH2OIntake = (pillarOverride, contextTitle, tagOverride) => {
      const targetPillar = pillarOverride || detectDefaultPillar();
      syncPillarFields(targetPillar, contextTitle || "", tagOverride || "");
      receiptEl.classList.remove("visible");
      backdrop.classList.add("open");
      setTimeout(() => document.getElementById("intake-name").focus(), 60);
    };

    document.addEventListener("click", e => {
      const trigger = e.target.closest("[data-open-intake]");
      if (!trigger) return;
      e.preventDefault();
      const pillar = trigger.getAttribute("data-pillar") || detectDefaultPillar();
      const tag = trigger.getAttribute("data-tag") || "";
      const modalTitleEl = document.getElementById("m-title");
      const modalOpen = document.getElementById("section-modal")?.classList.contains("open");
      const ctx = trigger.getAttribute("data-context") || (modalOpen && modalTitleEl ? modalTitleEl.textContent : "");
      window.openH2OIntake(pillar, ctx, tag);
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", injectDrawer);
  } else {
    injectDrawer();
  }
})();
