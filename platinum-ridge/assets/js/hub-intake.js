(() => {
  const WEBHOOK_URL = "https://script.google.com/macros/s/AKfycbzIZcZ8NM3IunwVK3aDpScncikRkXri0QxWuf3yr-2kUa2S2jwQb3aQtkRNZ1-rqgg8_Q/exec";
  const form = document.getElementById("hub-intake-form");
  const receipt = document.getElementById("hub-receipt");
  if (!form) return;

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
    const refId = "PRC-" + new Date().toISOString().slice(0, 10).replace(/-/g, "") + "-" + Math.floor(1000 + Math.random() * 9000);
    const payload = {
      refId,
      submittedAt: new Date().toISOString(),
      pillar: "Platinum Ridge Communities — " + document.getElementById("hub-track").value,
      tags: [document.getElementById("hub-area").value, document.getElementById("hub-track").value],
      qualification: document.getElementById("hub-area").value,
      name: document.getElementById("hub-name").value.trim(),
      organization: document.getElementById("hub-org").value.trim(),
      email: document.getElementById("hub-email").value.trim(),
      phone: document.getElementById("hub-phone").value.trim(),
      notes: document.getElementById("hub-notes").value.trim(),
      page: window.location.href
    };

    try {
      const res = await fetch(WEBHOOK_URL, {
        method: "POST",
        redirect: "follow",
        headers: { "Content-Type": "text/plain;charset=utf-8" },
        body: JSON.stringify(payload)
      });
      if (!res.ok) throw new Error("HTTP " + res.status);
      receipt.innerHTML = `<strong>LOGGED &amp; ROUTED (${refId})</strong><br/>Thank you, ${payload.name}. Your Platinum Ridge Communities inquiry has been recorded and routed to our regional desk.`;
      receipt.classList.add("visible");
      form.reset();
    } catch {
      const subject = encodeURIComponent(`[Platinum Ridge Communities ${refId}] ${payload.pillar}`);
      const body = encodeURIComponent(`Ref: ${refId}\nArea: ${payload.qualification}\nTrack: ${payload.pillar}\nName: ${payload.name}\nBusiness/Org: ${payload.organization}\nPhone: ${payload.phone}\n\n${payload.notes}`);
      receipt.innerHTML = `<strong>BRIEF READY (${refId})</strong><br/>Opening your mail client to dispatch to <b>info@h2o-esg.com</b>.`;
      receipt.classList.add("visible");
      window.location.href = `mailto:info@h2o-esg.com?subject=${subject}&body=${body}`;
    }
  });
})();
