(() => {
  const WEBHOOK_URL = "https://script.google.com/macros/s/AKfycbzIZcZ8NM3IunwVK3aDpScncikRkXri0QxWuf3yr-2kUa2S2jwQb3aQtkRNZ1-rqgg8_Q/exec";
  const form = document.getElementById("hub-intake-form");
  const receipt = document.getElementById("hub-receipt");
  if (!form || !receipt) return;

  // Ensure crisp, high-contrast brushed-metal receipt styling regardless of page CSS
  const styleReceipt = (borderColor, bgTint) => {
    receipt.style.display = "block";
    receipt.style.marginTop = "1.25rem";
    receipt.style.padding = "1rem 1.25rem";
    receipt.style.borderRadius = "8px";
    receipt.style.border = `1px solid ${borderColor}`;
    receipt.style.background = bgTint;
    receipt.style.color = "#f3f4f6";
    receipt.style.fontSize = "0.92rem";
    receipt.style.lineHeight = "1.5";
  };

  document.querySelectorAll("[data-prefill-track]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const track = btn.getAttribute("data-prefill-track");
      const sel = document.getElementById("hub-track");
      if (sel && track) sel.value = track;
      document.getElementById("intake")?.scrollIntoView({ behavior: "smooth" });
    });
  });

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const submitBtn = form.querySelector('button[type="submit"]');
    const origBtnHtml = submitBtn ? submitBtn.innerHTML : "";

    const refId = "PRC-" + new Date().toISOString().slice(0, 10).replace(/-/g, "") + "-" + Math.floor(1000 + Math.random() * 9000);
    const trackVal = document.getElementById("hub-track").value;
    const areaVal = document.getElementById("hub-area").value;
    const payload = {
      refId,
      submittedAt: new Date().toISOString(),
      pillar: "Platinum Ridge Communities — " + trackVal,
      tags: [areaVal, trackVal],
      qualification: areaVal,
      name: document.getElementById("hub-name").value.trim(),
      organization: document.getElementById("hub-org").value.trim(),
      email: document.getElementById("hub-email").value.trim(),
      phone: document.getElementById("hub-phone").value.trim(),
      notes: document.getElementById("hub-notes").value.trim(),
      page: window.location.href
    };

    if (submitBtn) {
      submitBtn.disabled = true;
      submitBtn.style.opacity = "0.75";
      submitBtn.textContent = "DISPATCHING TO REGIONAL DESK...";
    }
    styleReceipt("rgba(212, 175, 55, 0.55)", "rgba(212, 175, 55, 0.10)");
    receipt.innerHTML = `<strong>TRANSMITTING BRIEF (${refId})...</strong><br/>Routing your submission to the Platinum Ridge Communities &amp; H2O Intake Ledger.`;

    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 12000);

    try {
      const res = await fetch(WEBHOOK_URL, {
        method: "POST",
        redirect: "follow",
        headers: { "Content-Type": "text/plain;charset=utf-8" },
        body: JSON.stringify(payload),
        signal: controller.signal
      });
      clearTimeout(timer);
      if (!res.ok) throw new Error("HTTP " + res.status);

      let resultData = {};
      try { resultData = await res.json(); } catch (_) {}

      if (resultData.status === "error") {
        throw new Error(resultData.message || "Backend execution error");
      }

      const routeLabel = resultData.cohortOrFormat || trackVal;
      styleReceipt("rgba(34, 197, 94, 0.65)", "rgba(34, 197, 94, 0.12)");
      receipt.innerHTML = `<strong>LOGGED &amp; ROUTED (${refId})</strong><br/>Thank you, <b>${payload.name}</b>. Your brief has been recorded under <b>${routeLabel}</b> and dispatched to <b>info@h2o-esg.com</b>.`;
      form.reset();
    } catch (err) {
      clearTimeout(timer);
      const waText = encodeURIComponent(`Hi Platinum Ridge Desk [${refId}]\nName: ${payload.name}\nOrg: ${payload.organization}\nArea: ${areaVal}\nTrack: ${trackVal}\nEmail: ${payload.email}\nNotes: ${payload.notes}`);
      const mailSubject = encodeURIComponent(`[Platinum Ridge Communities ${refId}] ${payload.pillar}`);
      const mailBody = encodeURIComponent(`Ref: ${refId}\nArea: ${areaVal}\nTrack: ${payload.pillar}\nName: ${payload.name}\nBusiness/Org: ${payload.organization}\nPhone: ${payload.phone}\n\n${payload.notes}`);

      styleReceipt("rgba(212, 175, 55, 0.75)", "rgba(212, 175, 55, 0.12)");
      receipt.innerHTML = `<strong>BRIEF QUEUED (${refId})</strong><br/>Direct desk gateway timed out (${err.name === "AbortError" ? "12s gateway delay" : err.message}). Complete instant dispatch via either direct channel:<br/><div style="margin-top:0.65rem; display:flex; flex-wrap:wrap; gap:0.6rem;"><a href="https://wa.me/27772968632?text=${waText}" target="_blank" rel="noopener" style="padding:0.45rem 0.85rem; background:#16a34a; color:#fff; border-radius:5px; text-decoration:none; font-weight:600;">Send via WhatsApp Desk (+27 77 296 8632)</a><a href="mailto:info@h2o-esg.com?subject=${mailSubject}&body=${mailBody}" style="padding:0.45rem 0.85rem; background:#d4af37; color:#111827; border-radius:5px; text-decoration:none; font-weight:600;">Dispatch via Email (info@h2o-esg.com)</a></div>`;
    } finally {
      if (submitBtn) {
        submitBtn.disabled = false;
        submitBtn.style.opacity = "1";
        submitBtn.innerHTML = origBtnHtml;
      }
    }
  });
})();
