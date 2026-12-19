/* Quiz-Zata! showcase page: motion and small interactions, no dependencies.
   Without JavaScript, or with reduced motion, the page is complete and still. */
(() => {
  'use strict';

  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const BACK = 'cubic-bezier(.34, 1.56, .64, 1)';
  const DISPLAY = '"Zata Display"';

  /** Runs `enter` (and `leave`) as the element crosses the viewport. */
  function watch(el, enter, { leave, margin = '0px', once = !leave } = {}) {
    const io = new IntersectionObserver((entries) => {
      for (const e of entries) {
        if (e.isIntersecting) { enter(el); if (once) io.disconnect(); } else if (leave) leave(el);
      }
    }, { rootMargin: margin });
    io.observe(el);
  }

  // ── Headlines: one letter at a time, from the last to the first ──────────
  const pen = document.createElement('canvas').getContext('2d');
  const kerning = new Map();

  /** Letters in separate boxes lose their kerning: measure it, put it back. */
  function kern(a, b) {
    const pair = a + b;
    if (!kerning.has(pair)) {
      pen.font = `1000px ${DISPLAY}`;
      const w = (s) => pen.measureText(s).width;
      kerning.set(pair, (w(pair) - w(a) - w(b)) / 1000);
    }
    return kerning.get(pair);
  }

  function split(el) {
    const text = el.textContent;
    el.textContent = '';
    return [...text].map((c, i) => {
      const box = document.createElement('span');
      box.className = 'ch';
      box.textContent = c;
      const k = i ? kern(text[i - 1], c) : 0;
      if (k) box.style.marginLeft = `${k.toFixed(5)}em`;
      el.append(box);
      return box;
    });
  }

  function headlines() {
    for (const el of $$('[data-chars]')) {
      const chars = split(el);
      el.classList.add('is-ready');
      const show = chars.map((c, i) => {
        const a = c.animate([{ opacity: 0, transform: 'translateX(-.25em)' }, { opacity: 1, transform: 'none' }],
          { duration: 320, delay: (chars.length - 1 - i) * 26, easing: BACK, fill: 'backwards' });
        a.pause();
        return a;
      });
      watch(el, () => show.forEach((a) => a.play()), { margin: '0px 0px -6% 0px' });
    }
    for (const el of $$('[data-sub]')) {
      const a = el.animate([{ opacity: 0, transform: 'perspective(1000px) translate3d(0, 0, 5em) rotateY(-45deg)' }, { opacity: 1, offset: 0.5 }, { opacity: 1, transform: 'perspective(1000px) translate3d(0, 0, 0) rotateY(0)' }],
        { duration: 650, easing: 'cubic-bezier(.3, 1.35, .5, 1)', fill: 'backwards' });
      a.pause();
      el.classList.add('is-ready');
      watch(el, () => a.play(), { margin: '0px 0px -8% 0px' });
    }
  }

  // ── Navigation: the pills leave as soon as the page scrolls ──────────────
  // On small screens they would cover the title: there "+" opens them.
  function navigation() {
    const nav = $('[data-nav]');
    const plus = $('[data-nav-toggle]');
    if (!nav || !plus) return;
    $$('.nav__pills > *').forEach((p, i) => p.style.setProperty('--i', i));
    let pinned = false;
    let last = null;
    const set = (open) => {
      if (open === last) return;
      last = open;
      nav.classList.toggle('is-closed', !open);
      plus.setAttribute('aria-expanded', open);
    };
    const spread = () => scrollY < 12 && innerWidth >= 900;
    const onScroll = () => { if (spread()) { pinned = false; set(true); } else if (!pinned) set(false); };
    let pinnedAt = 0;
    addEventListener('scroll', () => { if (pinned && Math.abs(scrollY - pinnedAt) > 160) pinned = false; onScroll(); }, { passive: true });
    addEventListener('resize', onScroll);
    plus.addEventListener('click', () => { nav.dataset.used = ''; pinned = !last; pinnedAt = scrollY; set(!last); });
    nav.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !spread()) { pinned = false; set(false); plus.focus(); } });
    onScroll();
  }

  // ── Phones: real screens, an eleven second loop like the reference ───────
  const SCREENS = {
    join: 'join', 'join-b': 'join-b', lobby: 'lobby', q1: 'q1', 'q1-ok': 'q1-ok', q2: 'q2', 'q2-no': 'q2-no', q3: 'q3',
    morra: 'morra', 'morra-ok': 'morra-ok', coppia: 'coppia', final: 'final',
  };

  function phones() {
    const stage = $('[data-phones]');
    if (!stage) return;
    const LOOP = 11020;
    const running = [];
    for (const box of $$('[data-screens]', stage)) {
      const names = box.dataset.screens.split(',');
      const starts = [0, .09, .28, .42, .56, .70, .94];
      names.forEach((name, i) => {
        const img = new Image();
        img.alt = '';
        img.src = `site/img/app/${SCREENS[name]}.webp`;
        box.append(img);
        if (still) { img.hidden = i !== 2; return; }
        const fade = .025;
        const from = starts[i];
        const to = starts[i + 1];
        // The first screen stays underneath, so the loop closes on itself.
        if (i === 0) return;
        running.push(img.animate([
          { opacity: 0, offset: 0 }, { opacity: 0, offset: from }, { opacity: 1, offset: from + fade },
          { opacity: 1, offset: i === names.length - 1 ? to : Math.min(to + fade, .99) }, { opacity: 0, offset: Math.min(to + fade * 1.1, 1) }, { opacity: 0, offset: 1 },
        ], { duration: LOOP, iterations: Infinity }));
      });
    }
    if (still) return;
    for (const [sel, side] of [['.phone--l', -1], ['.phone--r', 1]]) {
      const up = 'translate(0, 0) rotateZ(0deg) rotateY(0deg) rotateX(0deg)';
      const tilt = (k) => `translate(${side * 3.500 * k}%, ${-2 * k}%) rotateZ(${side * 15 * k}deg) rotateY(${side * -24 * k}deg) rotateX(${7 * k}deg)`;
      running.push($(sel, stage).animate([
        { transform: up, offset: 0 }, { transform: up, offset: .115, easing: 'cubic-bezier(.5, 0, .15, 1)' }, { transform: tilt(1), offset: .24, easing: 'ease-in-out' },
        { transform: tilt(.92), offset: .5, easing: 'ease-in-out' }, { transform: tilt(1), offset: .78, easing: 'cubic-bezier(.6, 0, .2, 1)' }, { transform: up, offset: .95 }, { transform: up, offset: 1 },
      ], { duration: LOOP, iterations: Infinity }));
    }
    const rise = stage.animate([{ opacity: 0, transform: 'translateY(8%)' }, { opacity: 1, transform: 'none' }], { duration: 500, easing: 'cubic-bezier(.2, .8, .2, 1)', fill: 'backwards' });
    [...running, rise].forEach((a) => a.pause());
    // A screen decoded only when it appears would show up one beat late.
    $$('[data-screens] img', stage).forEach((img) => img.decode().catch(() => { /* the phone keeps the previous screen */ }));
    watch(stage, () => { rise.play(); running.forEach((a) => a.play()); }, { leave: () => running.forEach((a) => a.pause()), margin: '0px 0px -12% 0px' });
  }

  // ── Rows that never end; scrolling the page pushes them faster ───────────
  const rows = [];
  let pushed = 0;

  function marquees() {
    const COLORS = ['c-mint', 'c-yellow', 'c-lav', 'c-blue', 'c-ember', 'c-paper'];
    const GAMES = { sasso: 'morra-cinese', carta: 'morra-cinese', forbice: 'morra-cinese', cup: 'cup-game', ball: 'cup-game' };
    for (const ul of $$('[data-tiles]')) {
      ul.innerHTML = ul.dataset.tiles.split(',').map((name, i) => {
        const src = GAMES[name] ? `${GAMES[name]}/${name}` : `coppia-scoppiata/figure/${name}`;
        return `<li class="tile ${COLORS[(i * 5 + name.length) % 6]}"><img src="resources/img/${src}.svg" alt="" loading="lazy"></li>`;
      }).join('');
    }
    const cast = $('[data-cast]');
    if (cast) {
      const faces = ['royal_purple-sport:happy', 'electric_teal-classic:cool', 'hot_pink-elegant:wink', 'lime_green-explorer:laugh', 'tangerine-denim:surprised', 'coral_red-sport:tongue'];
      cast.innerHTML = faces.map((f, i) => {
        const [body, face] = f.split(':');
        return `<li class="cast ${COLORS[(i * 2 + 2) % 6]}" data-body="${body}" data-face="${face}"></li><li class="cast cast--mark"><svg viewBox="0 0 100 100"><use href="#mark"/></svg></li>`;
      }).join('');
      dressCast(cast);
    }

    for (const el of $$('[data-marquee]')) {
      const first = el.firstElementChild;
      const belt = document.createElement('div');
      el.append(belt);
      belt.append(first);
      const row = { el, belt, first, speed: Number(el.dataset.marquee), x: 0, span: 1, on: false };
      const measure = () => {
        row.span = first.getBoundingClientRect().width || 1;
        const copies = Math.ceil(innerWidth / row.span) + 1;
        while (belt.children.length < copies) {
          const copy = first.cloneNode(true);
          copy.setAttribute('aria-hidden', 'true');
          belt.append(copy);
        }
        place(row);
      };
      new ResizeObserver(measure).observe(first);
      measure();
      rows.push(row);
      if (!still) watch(el, () => { row.on = true; wake(); }, { leave: () => { row.on = false; }, margin: '20% 0px' });
    }
  }

  function dressCast(cast) {
    for (const li of $$('[data-body]', cast)) {
      const [color, outfit] = li.dataset.body.split('-');
      li.innerHTML = `<span class="who"><img src="resources/img/avatars/body/${color}-${outfit}.png" alt="" loading="lazy"><img src="resources/img/avatars/expr/${li.dataset.face}.png" alt="" loading="lazy"></span>`;
    }
  }

  const place = (r) => { r.belt.style.transform = `translate3d(${(((r.x % r.span) + r.span) % r.span - r.span).toFixed(2)}px, 0, 0)`; };

  let ticking = false;
  let before = 0;
  let lastY = scrollY;
  const ribbon = $('[data-ribbon]');

  function wake() {
    if (ticking || still) return;
    ticking = true;
    before = performance.now();
    requestAnimationFrame(frame);
  }

  function frame(now) {
    const dt = Math.min(now - before, 64) / 1000;
    before = now;
    const unit = Math.min(innerWidth / 1440, 1.22);
    pushed += ((scrollY - lastY) - pushed) * .12;
    lastY = scrollY;
    let busy = Math.abs(pushed) > .05;
    for (const r of rows) {
      if (!r.on) continue;
      busy = true;
      r.x += r.speed * Math.max(unit, .5) * dt + Math.sign(r.speed) * Math.abs(pushed) * .35;
      place(r);
    }
    if (busy) requestAnimationFrame(frame); else ticking = false;
  }

  /** The ribbon scrolls a little slower than the page until it is gone. */
  function parallax() {
    if (!ribbon || still) return;
    const move = () => {
      const limit = innerWidth < 900 ? 700 : 1640 * Math.min(innerWidth / 1440, 1.22);
      ribbon.style.transform = `translate3d(0, ${(Math.min(scrollY, limit) * .185).toFixed(1)}px, 0)`;
    };
    addEventListener('scroll', () => { move(); wake(); }, { passive: true });
    move();
  }

  // ── Horizontal strips: native scroll, plus dragging with the mouse ───────
  function draggable(view) {
    let from = null;
    let moved = 0;
    let speed = 0;
    view.addEventListener('pointerdown', (e) => {
      if (e.pointerType !== 'mouse' || e.button) return;
      from = { x: e.clientX, left: view.scrollLeft };
      moved = speed = 0;
    });
    addEventListener('pointermove', (e) => {
      if (!from) return;
      const dx = e.clientX - from.x;
      if (Math.abs(dx) > 4) view.classList.add('is-dragging');
      speed = e.movementX;
      moved = dx;
      view.scrollLeft = from.left - dx;
    });
    const drop = () => {
      if (!from) return;
      from = null;
      if (!view.classList.contains('is-dragging')) return;
      // Throw, landing on a card: turning scroll-snap back on half way would stop between two.
      const edge = view.getBoundingClientRect().left + (parseFloat(getComputedStyle(view).scrollPaddingLeft) || 0);
      const thrown = -speed * 14 - Math.sign(moved) * 60;
      const steps = [...view.firstElementChild.children].map((c) => c.getBoundingClientRect().left - edge);
      const step = steps.reduce((best, d) => (Math.abs(d - thrown) < Math.abs(best - thrown) ? d : best));
      const settle = () => {
        clearTimeout(late);
        view.removeEventListener('scrollend', settle);
        if (from) return;                                  // grabbed again meanwhile
        view.classList.remove('is-dragging');
        view.dispatchEvent(new Event('scroll'));
      };
      const late = setTimeout(settle, 900);                // browsers without "scrollend"
      view.addEventListener('scrollend', settle);
      view.scrollBy({ left: step, behavior: still ? 'auto' : 'smooth' });
    };
    addEventListener('pointerup', drop);
    addEventListener('pointercancel', drop);
    view.addEventListener('dragstart', (e) => e.preventDefault());
  }

  function carousel() {
    const view = $('[data-deck]');
    const dots = $('[data-dots]');
    if (!view || !dots) return;
    const track = view.firstElementChild;
    const cards = [...track.children];
    const n = cards.length;
    // One copy on each side: the strip can be pulled forever, both ways.
    for (const side of [-1, 1]) {
      const copies = cards.map((c) => { const k = c.cloneNode(true); k.setAttribute('aria-hidden', 'true'); return k; });
      if (side < 0) track.prepend(...copies); else track.append(...copies);
    }
    const step = () => cards[1].offsetLeft - cards[0].offsetLeft;
    const pad = () => parseFloat(getComputedStyle(view).scrollPaddingLeft) || 0;
    const home = () => cards[0].offsetLeft - pad();
    const jump = (left) => { view.style.scrollBehavior = 'auto'; view.scrollLeft = left; view.style.scrollBehavior = ''; };

    cards.forEach((card, i) => {
      const b = document.createElement('button');
      b.type = 'button';
      b.setAttribute('aria-label', `Vai alla carta ${i + 1}: ${$('h3', card).innerText.replace(/\s+/g, ' ')}`);
      b.addEventListener('click', () => view.scrollTo({ left: home() + i * step(), behavior: still ? 'auto' : 'smooth' }));
      dots.append(b);
    });
    const mark = () => {
      const i = ((Math.round((view.scrollLeft - home()) / step()) % n) + n) % n;
      [...dots.children].forEach((d, k) => d.setAttribute('aria-current', k === i));
    };
    const wrap = () => {
      if (view.classList.contains('is-dragging')) return;
      const off = view.scrollLeft - home();
      const span = n * step();
      if (off < -step() * .5) jump(view.scrollLeft + span); else if (off > span - step() * .5) jump(view.scrollLeft - span);
      mark();
    };
    let quiet = 0;
    view.addEventListener('scroll', () => { mark(); clearTimeout(quiet); quiet = setTimeout(wrap, 140); }, { passive: true });
    view.addEventListener('keydown', (e) => {
      const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
      if (d) { e.preventDefault(); view.scrollBy({ left: d * step(), behavior: still ? 'auto' : 'smooth' }); }
    });
    new ResizeObserver(() => { jump(home()); mark(); }).observe(track);
    jump(home());
    mark();
    draggable(view);
  }

  // ── Tabs ─────────────────────────────────────────────────────────────────
  function tabs() {
    const list = $('[data-tabs]');
    if (!list) return;
    const all = $$('[role="tab"]', list);
    const put = (el, tab) => { el.style.setProperty('--x', `${tab.offsetLeft}px`); el.style.setProperty('--w', `${tab.offsetWidth}px`); };
    const pill = $('.seg__pill', list);
    const hover = $('.seg__hover', list);
    const current = () => all.find((t) => t.getAttribute('aria-selected') === 'true');
    const select = (tab, focus) => {
      if (tab === current()) return;
      for (const t of all) {
        const on = t === tab;
        t.setAttribute('aria-selected', on);
        t.tabIndex = on ? 0 : -1;
        document.getElementById(t.getAttribute('aria-controls')).hidden = !on;
      }
      put(pill, tab);
      if (focus) tab.focus();
      if (still) return;
      const pan = document.getElementById(tab.getAttribute('aria-controls'));
      $('.art', pan).animate([{ opacity: 0, transform: 'translateY(24px)' }, { opacity: 1, transform: 'none' }], { duration: 420, easing: 'cubic-bezier(.2, .8, .2, 1)' });
      $$('.row__text > :not(.title)', pan).forEach((el, i) => el.animate([{ opacity: 0, transform: 'translateY(14px)' }, { opacity: 1, transform: 'none' }], { duration: 360, delay: 80 + i * 60, easing: 'ease-out', fill: 'backwards' }));
    };
    for (const t of all) {
      t.addEventListener('click', () => select(t));
      t.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse' && t !== current()) { put(hover, t); hover.style.opacity = 1; } });
      t.addEventListener('pointerleave', () => { hover.style.opacity = 0; });
    }
    list.addEventListener('keydown', (e) => {
      const i = all.indexOf(document.activeElement);
      const to = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: all.length - 1 }[e.key];
      if (i < 0 || to === undefined) return;
      e.preventDefault();
      select(all[(to + all.length) % all.length], true);
    });
    new ResizeObserver(() => put(pill, current())).observe(list);
    put(pill, current());
  }

  // ── The smiling coin looks at the pointer ────────────────────────────────
  function eyes() {
    const coins = $$('[data-eyes]');
    if (still || !coins.length) return;
    let t = 0;
    const look = (x, y) => { for (const c of coins) { c.style.setProperty('--ex', `${x(c).toFixed(1)}px`); c.style.setProperty('--ey', `${y(c).toFixed(1)}px`); } };
    addEventListener('pointermove', (e) => {
      if (e.pointerType !== 'mouse') return;
      t = performance.now();
      const at = new Map(coins.map((c) => { const r = c.getBoundingClientRect(); return [c, Math.atan2(e.clientY - r.top - r.height / 2, e.clientX - r.left - r.width / 2)]; }));
      look((c) => Math.cos(at.get(c)) * 5 - 2, (c) => Math.sin(at.get(c)) * 3.500);
    }, { passive: true });
    setInterval(() => {
      if (document.hidden || performance.now() - t < 2500) return;
      const a = Math.random() * 7;
      look(() => Math.cos(a) * 5 - 2, () => Math.sin(a) * 3.500);
    }, 1100);
  }

  // ── Nothing moves where nobody is looking ────────────────────────────────
  function rest() {
    // A custom property, because it also reaches the drawings cloned by <use>.
    for (const el of $$('.ticker, .panel, .get, .eco, .foot, .sticker')) {
      watch(el, () => el.style.removeProperty('--play'), { leave: () => el.style.setProperty('--play', 'paused'), margin: '10% 0px' });
    }
  }

  // ── Trailer ──────────────────────────────────────────────────────────────
  function trailer() {
    const box = $('[data-trailer-dialog]');
    if (!box) return;
    const video = $('video', box);
    for (const b of $$('[data-trailer]')) {
      b.addEventListener('click', () => {
        if (!video.src) video.src = video.dataset.src;
        box.showModal();
        video.play().catch(() => { /* the controls are there */ });
      });
    }
    box.addEventListener('close', () => video.pause());
    box.addEventListener('click', (e) => { if (e.target === box) box.close(); });
  }

  // ── Start ────────────────────────────────────────────────────────────────
  const ticker = $('[data-fill]');
  if (ticker) {
    const one = ticker.innerHTML;
    ticker.innerHTML = one.repeat(40);
    ticker.style.animationDuration = `${ticker.scrollWidth / 2 / 38}s`;
  }
  navigation();
  phones();
  marquees();
  parallax();
  carousel();
  tabs();
  eyes();
  rest();
  trailer();
  $$('[data-drag]').forEach(draggable);
  for (const el of $$('.art--phone')) {
    if (still) break;
    el.classList.add('is-wait');
    watch(el, () => el.classList.remove('is-wait'), { margin: '0px 0px -30% 0px' });
  }
  if (!still) {
    // Letters are measured one by one: wait for the typeface, but not forever.
    const font = document.fonts.load(`1em ${DISPLAY}`).catch(() => []);
    Promise.race([font, new Promise((r) => setTimeout(r, 1500))]).then(headlines);
  }
})();
