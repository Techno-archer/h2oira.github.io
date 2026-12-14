(() => {
  const slides = Array.from(document.querySelectorAll(".deck-slide"));
  const pills = Array.from(document.querySelectorAll(".slide-pill"));
  const counter = document.getElementById("slide-counter");
  const fill = document.getElementById("slide-progress-fill");
  const prevBtn = document.getElementById("btn-prev-slide");
  const nextBtn = document.getElementById("btn-next-slide");
  if (!slides.length) return;

  let current = 0;

  function render(idx) {
    current = (idx + slides.length) % slides.length;
    slides.forEach((s, i) => s.classList.toggle("active", i === current));
    pills.forEach((p, i) => {
      p.classList.toggle("active", i === current);
      p.setAttribute("aria-selected", i === current ? "true" : "false");
    });
    const num = String(current + 1).padStart(2, "0");
    const tot = String(slides.length).padStart(2, "0");
    if (counter) counter.textContent = `SLIDE ${num} OF ${tot}`;
    if (fill) fill.style.width = `${((current + 1) / slides.length) * 100}%`;
    if (history.replaceState) {
      history.replaceState(null, "", `#slide-${current + 1}`);
    }
  }

  pills.forEach((pill, i) => pill.addEventListener("click", () => render(i)));
  if (prevBtn) prevBtn.addEventListener("click", () => render(current - 1));
  if (nextBtn) nextBtn.addEventListener("click", () => render(current + 1));

  document.addEventListener("keydown", (e) => {
    const drawerOpen = document.querySelector(".h2o-drawer-backdrop.open");
    if (drawerOpen) return;
    if (e.key === "ArrowRight") render(current + 1);
    if (e.key === "ArrowLeft") render(current - 1);
  });

  // Touch swipe support on mobile
  let touchX = null;
  const stage = document.querySelector(".deck-stage");
  if (stage) {
    stage.addEventListener("touchstart", (e) => {
      touchX = e.changedTouches[0].screenX;
    }, { passive: true });
    stage.addEventListener("touchend", (e) => {
      if (touchX === null) return;
      const dx = e.changedTouches[0].screenX - touchX;
      if (Math.abs(dx) > 48) render(dx < 0 ? current + 1 : current - 1);
      touchX = null;
    }, { passive: true });
  }

  const hashMatch = window.location.hash.match(/^#slide-(\d+)$/);
  render(hashMatch ? Math.max(0, Math.min(slides.length - 1, parseInt(hashMatch[1], 10) - 1)) : 0);
})();
