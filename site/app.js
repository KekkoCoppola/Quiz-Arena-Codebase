'use strict';

(function () {
  var prefersReducedMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // 1. Scroll-collapsing top navigation + "+" expand/drawer
  var header = document.querySelector('[data-site-header]');
  var menuBtn = document.querySelector('[data-menu-toggle]');
  var drawer = document.getElementById('nav-drawer');

  function updateHeaderScroll() {
    if (!header) return;
    if (window.scrollY > 48) {
      header.classList.add('is-scrolled');
    } else {
      header.classList.remove('is-scrolled');
      header.classList.remove('is-nav-expanded');
    }
  }

  if (menuBtn && drawer) {
    menuBtn.addEventListener('click', function () {
      var isDesktop = window.innerWidth >= 960;
      if (isDesktop && header && header.classList.contains('is-scrolled')) {
        var expanded = header.classList.toggle('is-nav-expanded');
        menuBtn.setAttribute('aria-expanded', String(expanded));
        menuBtn.textContent = expanded ? '×' : '+';
        return;
      }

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

  // 2. Smooth 60fps Lerp Scroll Choreography across ALL viewports (desktop, tablet, mobile)
  var heroTrack = document.querySelector('[data-hero-track]');
  var targetP = 0;
  var currentP = 0;
  var rafId = null;

  function computeTargetP() {
    updateHeaderScroll();
    if (!heroTrack || prefersReducedMotion) {
      targetP = 0;
      return;
    }
    var rect = heroTrack.getBoundingClientRect();
    var scrollable = Math.max(1, heroTrack.offsetHeight - window.innerHeight);
    targetP = Math.min(1, Math.max(0, -rect.top / scrollable));
  }

  function applyP(p) {
    document.documentElement.style.setProperty('--hero-p', p.toFixed(4));
    if (typeof window.QuizRibbonSetProgress === 'function') {
      window.QuizRibbonSetProgress(p);
    }
  }

  function stepLerp() {
    var diff = targetP - currentP;
    if (Math.abs(diff) < 0.001) {
      currentP = targetP;
      applyP(currentP);
      rafId = null;
      return;
    }
    currentP += diff * 0.16;
    applyP(currentP);
    rafId = window.requestAnimationFrame(stepLerp);
  }

  function onScrollOrResize() {
    computeTargetP();
    if (prefersReducedMotion) {
      currentP = 0;
      applyP(0);
      return;
    }
    if (!rafId) {
      rafId = window.requestAnimationFrame(stepLerp);
    }
  }

  window.addEventListener('scroll', onScrollOrResize, { passive: true });
  window.addEventListener('resize', onScrollOrResize);
  computeTargetP();
  currentP = targetP;
  applyP(currentP);

  // 3. Scroll reveal for [data-reveal] and [data-poster-reveal]
  var revealEls = document.querySelectorAll('[data-reveal], [data-poster-reveal]');
  if ('IntersectionObserver' in window && !prefersReducedMotion) {
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-visible');
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12 });

    revealEls.forEach(function (el) {
      observer.observe(el);
    });
  } else {
    revealEls.forEach(function (el) {
      el.classList.add('is-visible');
    });
  }

  // 4. Interactive Avatar Customizer using real PNG layers
  var avatarPresets = [
    { body: './resources/img/avatars/body/sunny_yellow-sport.png', expr: './resources/img/avatars/expr/happy.png', label: 'Giallo • Felice • Sportivo' },
    { body: './resources/img/avatars/body/electric_teal-classic.png', expr: './resources/img/avatars/expr/cool.png', label: 'Azzurro • Spavaldo • Classico' },
    { body: './resources/img/avatars/body/coral_red-explorer.png', expr: './resources/img/avatars/expr/wink.png', label: 'Corallo • Occhiolino • Esploratore' },
    { body: './resources/img/avatars/body/royal_purple-elegant.png', expr: './resources/img/avatars/expr/shades.png', label: 'Viola • Occhiali da sole • Elegante' },
    { body: './resources/img/avatars/body/lime_green-denim.png', expr: './resources/img/avatars/expr/laugh.png', label: 'Verde • Risata • Jeans' },
    { body: './resources/img/avatars/body/hot_pink-sport.png', expr: './resources/img/avatars/expr/love.png', label: 'Rosa • Innamorato • Sportivo' },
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

  // 5. Deck pagination dots
  var deckViewport = document.querySelector('[data-deck]');
  var deckDots = document.querySelectorAll('[data-dot]');

  if (deckViewport && deckDots.length) {
    deckDots.forEach(function (dot) {
      dot.addEventListener('click', function () {
        var idx = Number(dot.getAttribute('data-dot'));
        var cards = deckViewport.querySelectorAll('.deck-card');
        var target = cards[idx];
        if (!target) return;
        deckViewport.scrollTo({ left: target.offsetLeft - deckViewport.offsetLeft, behavior: prefersReducedMotion ? 'auto' : 'smooth' });
      });
    });

    deckViewport.addEventListener('scroll', function () {
      var cards = deckViewport.querySelectorAll('.deck-card');
      var best = 0;
      var bestDist = Infinity;
      cards.forEach(function (card, i) {
        var d = Math.abs(card.offsetLeft - deckViewport.offsetLeft - deckViewport.scrollLeft);
        if (d < bestDist) {
          bestDist = d;
          best = i;
        }
      });
      deckDots.forEach(function (d, i) {
        d.classList.toggle('is-active', i === best);
      });
    }, { passive: true });
  }

  // 6. Segmented 3-surface tabs
  var tabBtns = document.querySelectorAll('[data-tab]');
  var tabPanels = document.querySelectorAll('[data-panel]');

  tabBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var target = btn.getAttribute('data-tab');
      tabBtns.forEach(function (b) {
        var on = b === btn;
        b.classList.toggle('is-active', on);
        b.setAttribute('aria-selected', String(on));
      });
      tabPanels.forEach(function (panel) {
        var on = panel.getAttribute('data-panel') === target;
        panel.hidden = !on;
        panel.classList.toggle('is-active', on);
      });
    });
  });

  // 7. Hero Trailer Dialog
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
        document.getElementById('superfici')?.scrollIntoView({ behavior: 'smooth' });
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
