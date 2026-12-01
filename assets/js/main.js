(function () {
  var modal = document.getElementById('ira-assessment-modal');
  var openTriggers = document.querySelectorAll('[data-ira-open]');
  var closeTriggers = document.querySelectorAll('[data-ira-close]');

  function openModal(ev) {
    if (ev) ev.preventDefault();
    if (!modal) return;
    modal.hidden = false;
    modal.classList.add('is-open');
    document.body.style.overflow = 'hidden';
    modal.scrollTop = 0;
    var firstInput = document.getElementById('institution');
    if (firstInput) {
      setTimeout(function () { firstInput.focus(); }, 30);
    }
  }

  function closeModal() {
    if (!modal) return;
    modal.classList.remove('is-open');
    modal.hidden = true;
    document.body.style.overflow = '';
  }

  openTriggers.forEach(function (el) {
    el.addEventListener('click', openModal);
  });

  closeTriggers.forEach(function (el) {
    el.addEventListener('click', closeModal);
  });

  if (modal) {
    modal.addEventListener('click', function (ev) {
      if (ev.target === modal) {
        closeModal();
      }
    });
  }

  document.addEventListener('keydown', function (ev) {
    if (ev.key === 'Escape' && modal && modal.classList.contains('is-open')) {
      closeModal();
    }
  });
})();
