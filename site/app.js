'use strict';

(function () {
  // Drawer mobile dal bottone "+"
  var menuBtn = document.querySelector('[data-menu-toggle]');
  var drawer = document.getElementById('mobile-drawer');

  if (menuBtn && drawer) {
    menuBtn.addEventListener('click', function () {
      var willOpen = drawer.hidden;
      drawer.hidden = !willOpen;
      menuBtn.setAttribute('aria-expanded', String(willOpen));
      menuBtn.textContent = willOpen ? '×' : '+';
    });

    drawer.querySelectorAll('a').forEach(function (link) {
      link.addEventListener('click', function () {
        drawer.hidden = true;
        menuBtn.setAttribute('aria-expanded', 'false');
        menuBtn.textContent = '+';
      });
    });
  }

  // Anteprima interattiva degli avatar con i layer PNG reali in resources/img/avatars/
  var avatarPresets = [
    {
      body: './resources/img/avatars/body/sunny_yellow-sport.png',
      expr: './resources/img/avatars/expr/happy.png',
      label: 'Giallo • Felice • Sportivo',
    },
    {
      body: './resources/img/avatars/body/electric_teal-classic.png',
      expr: './resources/img/avatars/expr/cool.png',
      label: 'Azzurro • Spavaldo • Classico',
    },
    {
      body: './resources/img/avatars/body/coral_red-explorer.png',
      expr: './resources/img/avatars/expr/wink.png',
      label: 'Corallo • Occhiolino • Esploratore',
    },
    {
      body: './resources/img/avatars/body/royal_purple-elegant.png',
      expr: './resources/img/avatars/expr/shades.png',
      label: 'Viola • Occhiali da sole • Elegante',
    },
    {
      body: './resources/img/avatars/body/lime_green-denim.png',
      expr: './resources/img/avatars/expr/laugh.png',
      label: 'Verde • Risata • Jeans',
    },
    {
      body: './resources/img/avatars/body/hot_pink-sport.png',
      expr: './resources/img/avatars/expr/love.png',
      label: 'Rosa • Innamorato • Sportivo',
    },
  ];

  var bodyImg = document.querySelector('[data-avatar-body]');
  var exprImg = document.querySelector('[data-avatar-expr]');
  var labelEl = document.querySelector('[data-avatar-label]');
  var nextBtn = document.querySelector('[data-avatar-next]');
  var avatarIndex = 0;

  if (bodyImg && exprImg && labelEl && nextBtn) {
    nextBtn.addEventListener('click', function () {
      avatarIndex = (avatarIndex + 1) % avatarPresets.length;
      var preset = avatarPresets[avatarIndex];
      bodyImg.src = preset.body;
      exprImg.src = preset.expr;
      labelEl.textContent = preset.label;
    });
  }

  // Finestra trailer in hero
  var dialog = document.getElementById('trailer-dialog');
  var openBtn = document.querySelector('[data-open-trailer]');
  var closeBtn = document.querySelector('[data-close-trailer]');
  var dialogVideo = document.querySelector('[data-dialog-video]');

  if (dialog && openBtn && closeBtn && dialogVideo) {
    openBtn.addEventListener('click', function () {
      if (typeof dialog.showModal === 'function') {
        dialog.showModal();
        dialogVideo.play().catch(function () {});
      } else {
        document.getElementById('faq')?.scrollIntoView({ behavior: 'smooth' });
      }
    });

    function closeDialog() {
      dialogVideo.pause();
      if (dialog.open) dialog.close();
    }

    closeBtn.addEventListener('click', closeDialog);
    dialog.addEventListener('click', function (ev) {
      if (ev.target === dialog) closeDialog();
    });
    dialog.addEventListener('close', function () {
      dialogVideo.pause();
    });
  }
})();
