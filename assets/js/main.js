(function () {
  var modal = document.getElementById('ira-assessment-modal');
  var form = document.getElementById('h2o-assessment-form');
  var statusEl = document.getElementById('h2o-assessment-status');
  var copyBtn = document.getElementById('h2o-copy-brief');
  var openTriggers = document.querySelectorAll('[data-ira-open]');
  var closeTriggers = document.querySelectorAll('[data-ira-close]');

  function openModal(ev) {
    if (ev) ev.preventDefault();
    if (!modal) return;
    modal.hidden = false;
    modal.classList.add('is-open');
    document.body.style.overflow = 'hidden';
    var firstInput = document.getElementById('assess-org');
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

  if (!form) return;

  function buildBrief() {
    var org = (document.getElementById('assess-org').value || '').trim();
    var name = (document.getElementById('assess-name').value || '').trim();
    var email = (document.getElementById('assess-email').value || '').trim();
    var scope = (document.getElementById('assess-scope').value || '').trim();
    var notes = (document.getElementById('assess-notes').value || '').trim();
    return { org: org, name: name, email: email, scope: scope, notes: notes };
  }

  function formatBody(d) {
    return [
      'H2O Institutional Reasoning Assessment Request',
      '---------------------------------------------',
      'Organization: ' + d.org,
      'Contact: ' + d.name,
      'Email: ' + d.email,
      'Assessment Scope: ' + d.scope,
      '',
      'Institutional Context:',
      d.notes
    ].join('\n');
  }

  function validate(d) {
    if (!d.org || !d.name || !d.email || !d.scope || !d.notes) {
      return 'Please complete all required fields marked with *.';
    }
    if (d.email.indexOf('@') < 1 || d.email.indexOf('.') < 3) {
      return 'Please enter a valid institutional email address.';
    }
    return '';
  }

  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    var d = buildBrief();
    var err = validate(d);
    if (err) {
      statusEl.style.color = '#fca5a5';
      statusEl.textContent = err;
      return;
    }
    var subject = encodeURIComponent('Institutional Reasoning Assessment Request — ' + d.org);
    var body = encodeURIComponent(formatBody(d));
    statusEl.style.color = '#86efac';
    statusEl.textContent = 'Assessment brief prepared for HRH@h2o-esg.com. Closing window...';
    window.location.href = 'mailto:HRH@h2o-esg.com?subject=' + subject + '&body=' + body;
    setTimeout(function () {
      form.reset();
      statusEl.textContent = '';
      closeModal();
    }, 900);
  });

  if (copyBtn) {
    copyBtn.addEventListener('click', function () {
      var d = buildBrief();
      var err = validate(d);
      if (err) {
        statusEl.style.color = '#fca5a5';
        statusEl.textContent = err;
        return;
      }
      var text = 'To: HRH@h2o-esg.com\nSubject: Institutional Reasoning Assessment Request — ' + d.org + '\n\n' + formatBody(d);
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(function () {
          statusEl.style.color = '#86efac';
          statusEl.textContent = 'Assessment brief copied to clipboard for HRH@h2o-esg.com.';
        });
      } else {
        statusEl.style.color = '#fde047';
        statusEl.textContent = 'Clipboard unavailable; please use Submit Assessment Request.';
      }
    });
  }
})();
