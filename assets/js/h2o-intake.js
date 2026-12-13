(() => {
  const PILLAR_CONFIG = {
    operations: {
      code: "OPS",
      label: "01 / Workshop & Fleet Intelligence",
      scopeLabel: "Operational Scale & Deployment Scope",
      scopes: [
        "Single Workshop / Fitment Bay (1–5 Bays)",
        "Multi-Branch Workshop or Battery Network (6–25 Bays)",
        "National Distributor / Enterprise Fleet (50+ Vehicles)",
        "Custom Accounting / Point-of-Sale Plugin Integration"
      ],
      placeholder: "Outline current workshop/fleet size, battery or parts lookup bottlenecks, and target timeline..."
    },
    governance: {
      code: "GOV",
      label: "02 / Offsite Institutional Governance & Live Audit",
      scopeLabel: "Governance & Assurance Mandate",
      scopes: [
        "King V Readiness & Board Mandate Alignment",
        "Fractional Offsite Governance Desk (Continuous Retainer)",
        "Live Audit Trail & ISSA 5000 Assurance Preparation",
        "Multi-Entity Group, Trust or Foundation Governance"
      ],
      placeholder: "Outline entity type, board reporting cadence, regulatory/King V priorities, or audit timeline..."
    },
    capital: {
      code: "CAP",
      label: "03 / ESG Institutional Funding Legibility",
      scopeLabel: "Project & Capital Legibility Profile",
      scopes: [
        "Clean Energy / Industrial Transition Initiative",
        "Environmental Rehabilitation / Tailings & Resource Stewardship",
        "Green Bond / Sustainability-Linked Underwriting Dossier",
        "Institutional Allocator / Co-Structuring Mandate"
      ],
      placeholder: "Summarize project sector, verified ESG/technical baseline status, and target capital horizon..."
    }
  };

  function detectDefaultPillar() {
    const p = window.location.pathname.toLowerCase();
    if (p.includes("/operations")) return "operations";
    if (p.includes("/offsite-governance")) return "governance";
    if (p.includes("/capital")) return "capital";
    return "governance";
  }

  function injectDrawer() {
    if (document.getElementById("h2o-intake-backdrop")) return;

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
            <span class="intake-eyebrow">CONFIDENTIAL EXECUTIVE DESK</span>
            <h2 id="intake-heading">Initiate H2O Mandate</h2>
          </div>
          <button type="button" id="intake-close" class="close-btn">ESC / CLOSE</button>
        </div>

        <p class="intake-lead">
          Select an operational, governance, or capital track below to generate a structured mandate brief for direct review by H2O principals.
        </p>

        <form id="h2o-intake-form" class="intake-form">
          <div class="field-group">
            <label for="intake-pillar">Architecture Pillar</label>
            <select id="intake-pillar" name="pillar">
              <option value="operations">01 / Workshop &amp; Fleet Intelligence</option>
              <option value="governance">02 / Offsite Institutional Governance &amp; Live Audit</option>
              <option value="capital">03 / ESG Institutional Funding Legibility</option>
            </select>
          </div>

          <div class="field-group">
            <label id="intake-scope-label" for="intake-scope">Engagement Scope</label>
            <select id="intake-scope" name="scope"></select>
          </div>

          <div class="field-row">
            <div class="field-group">
              <label for="intake-name">Principal / Executive Name *</label>
              <input id="intake-name" name="name" type="text" required placeholder="Full name &amp; title" />
            </div>
            <div class="field-group">
              <label for="intake-org">Organization / Entity *</label>
              <input id="intake-org" name="org" type="text" required placeholder="Company, fleet, or trust" />
            </div>
          </div>

          <div class="field-row">
            <div class="field-group">
              <label for="intake-email">Corporate Email *</label>
              <input id="intake-email" name="email" type="email" required placeholder="name@organization.com" />
            </div>
            <div class="field-group">
              <label for="intake-phone">Direct Telephone</label>
              <input id="intake-phone" name="phone" type="tel" placeholder="+27 ..." />
            </div>
          </div>

          <div class="field-group">
            <label for="intake-notes">Mandate Summary &amp; Objectives *</label>
            <textarea id="intake-notes" name="notes" required></textarea>
          </div>

          <div class="intake-actions">
            <button type="submit" class="btn-primary-gold">Dispatch Executive Brief &rarr;</button>
            <button type="button" id="intake-copy" class="btn-secondary-chrome">Copy Dossier</button>
          </div>
        </form>

        <div id="intake-receipt" class="intake-receipt" aria-live="polite"></div>

        <div class="intake-footnote">
          Direct Institutional Desk: <strong>info@h2o-esg.com</strong> &middot; All submissions are treated under strict commercial confidentiality.
        </div>
      </aside>
    `;

    document.body.appendChild(backdrop);

    const pillarEl = document.getElementById("intake-pillar");
    const scopeLabelEl = document.getElementById("intake-scope-label");
    const scopeEl = document.getElementById("intake-scope");
    const notesEl = document.getElementById("intake-notes");
    const formEl = document.getElementById("h2o-intake-form");
    const receiptEl = document.getElementById("intake-receipt");

    function syncPillarFields(pillarKey, preselectContext) {
      const cfg = PILLAR_CONFIG[pillarKey] || PILLAR_CONFIG.governance;
      pillarEl.value = pillarKey;
      scopeLabelEl.textContent = cfg.scopeLabel;
      scopeEl.innerHTML = cfg.scopes.map(s => `<option value="${s}">${s}</option>`).join("");
      notesEl.placeholder = cfg.placeholder;
      if (preselectContext) {
        notesEl.value = `Reference Focus: ${preselectContext}\n\n`;
      }
    }

    pillarEl.addEventListener("change", () => syncPillarFields(pillarEl.value, ""));

    function buildPayload() {
      const cfg = PILLAR_CONFIG[pillarEl.value] || PILLAR_CONFIG.governance;
      const stamp = new Date().toISOString().slice(0, 10).replace(/-/g, "");
      const rand = Math.floor(1000 + Math.random() * 9000);
      const refId = `H2O-${cfg.code}-${stamp}-${rand}`;
      const name = document.getElementById("intake-name").value.trim();
      const org = document.getElementById("intake-org").value.trim();
      const email = document.getElementById("intake-email").value.trim();
      const phone = document.getElementById("intake-phone").value.trim() || "Not provided";
      const scope = scopeEl.value;
      const notes = notesEl.value.trim();

      const body = [
        `MANDATE REFERENCE: ${refId}`,
        `PILLAR: ${cfg.label}`,
        `SCOPE: ${scope}`,
        `PRINCIPAL: ${name}`,
        `ORGANIZATION: ${org}`,
        `EMAIL: ${email}`,
        `TELEPHONE: ${phone}`,
        ``,
        `MANDATE BRIEF:`,
        notes
      ].join("\n");

      return { refId, cfg, org, body };
    }

    formEl.addEventListener("submit", e => {
      e.preventDefault();
      const { refId, cfg, org, body } = buildPayload();
      const subject = encodeURIComponent(`[${refId}] ${cfg.label} — ${org}`);
      const mailBody = encodeURIComponent(body);

      receiptEl.innerHTML = `
        <strong>MANDATE DOSSIER PREPARED: ${refId}</strong>
        Your email client is opening to dispatch this brief to <b>info@h2o-esg.com</b>. You may also click <b>Copy Dossier</b> to paste directly into your preferred mail client.
      `;
      receiptEl.classList.add("visible");
      window.location.href = `mailto:info@h2o-esg.com?subject=${subject}&body=${mailBody}`;
    });

    document.getElementById("intake-copy").addEventListener("click", async () => {
      const { refId, body } = buildPayload();
      try {
        await navigator.clipboard.writeText(body);
        receiptEl.innerHTML = `
          <strong>COPIED TO CLIPBOARD: ${refId}</strong>
          Formatted mandate dossier copied. Address to <b>info@h2o-esg.com</b> to initiate principal review.
        `;
        receiptEl.classList.add("visible");
      } catch {
        receiptEl.innerHTML = `<strong>REFERENCE ${refId}</strong>Please copy your brief from the text field above and send to <b>info@h2o-esg.com</b>.`;
        receiptEl.classList.add("visible");
      }
    });

    const closeDrawer = () => backdrop.classList.remove("open");
    document.getElementById("intake-close").addEventListener("click", closeDrawer);
    backdrop.addEventListener("click", e => { if (e.target === backdrop) closeDrawer(); });
    document.addEventListener("keydown", e => { if (e.key === "Escape") closeDrawer(); });

    window.openH2OIntake = (pillarOverride, contextTitle) => {
      const targetPillar = pillarOverride || detectDefaultPillar();
      syncPillarFields(targetPillar, contextTitle || "");
      receiptEl.classList.remove("visible");
      backdrop.classList.add("open");
      setTimeout(() => document.getElementById("intake-name").focus(), 60);
    };

    // Bind all triggers across nav, bottom bars, and section pop-up modals
    document.addEventListener("click", e => {
      const trigger = e.target.closest("[data-open-intake]");
      if (!trigger) return;
      e.preventDefault();
      const pillar = trigger.getAttribute("data-pillar") || detectDefaultPillar();
      const modalTitleEl = document.getElementById("m-title");
      const modalOpen = document.getElementById("section-modal")?.classList.contains("open");
      const ctx = trigger.getAttribute("data-context") || (modalOpen && modalTitleEl ? modalTitleEl.textContent : "");
      window.openH2OIntake(pillar, ctx);
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", injectDrawer);
  } else {
    injectDrawer();
  }
})();
