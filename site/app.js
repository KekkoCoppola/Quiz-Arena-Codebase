'use strict';

(function () {
  // Menu mobile della barra di navigazione
  var toggle = document.querySelector('.nav-toggle');
  var nav = document.getElementById('site-nav');

  if (toggle && nav) {
    toggle.addEventListener('click', function () {
      var isOpen = nav.classList.toggle('is-open');
      toggle.setAttribute('aria-expanded', String(isOpen));
    });

    nav.querySelectorAll('a').forEach(function (link) {
      link.addEventListener('click', function () {
        nav.classList.remove('is-open');
        toggle.setAttribute('aria-expanded', 'false');
      });
    });
  }

  // Anteprima interattiva degli avatar dai file reali in resources/img/avatars/
  var presets = [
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
  ];

  var bodyImg = document.querySelector('[data-avatar-body]');
  var exprImg = document.querySelector('[data-avatar-expr]');
  var labelEl = document.querySelector('[data-avatar-label]');
  var nextBtn = document.querySelector('[data-avatar-next]');
  var index = 0;

  if (bodyImg && exprImg && labelEl && nextBtn) {
    nextBtn.addEventListener('click', function () {
      index = (index + 1) % presets.length;
      var current = presets[index];
      bodyImg.src = current.body;
      exprImg.src = current.expr;
      labelEl.textContent = current.label;
    });
  }
})();
