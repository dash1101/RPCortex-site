// Shared behaviour for both sites: the mobile menu, the notice for visitors sent here from the old novalabs.app
// addresses, the theme button, and the motion. The pages work without any of it.
(function () {
  var btn = document.querySelector('.nav-toggle');
  var menu = document.getElementById('menu');
  if (!btn || !menu) return;
  function set(open) {
    menu.classList.toggle('open', open);
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
  }
  btn.addEventListener('click', function (e) { e.stopPropagation(); set(!menu.classList.contains('open')); });
  menu.addEventListener('click', function (e) { if (e.target.closest('a')) set(false); });
  document.addEventListener('click', function (e) { if (!menu.contains(e.target) && e.target !== btn) set(false); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') set(false); });
})();

// The old domains redirect here with ?from=novalabs. Each site's build writes its own wording into
// <template id="moved-t">; this shows it once, then takes the parameter out of the address so a reload
// or a shared link does not show it again.
(function () {
  var t = document.getElementById('moved-t');
  if (!t || !t.content || !window.URL || !history.replaceState) return;
  var u = new URL(location.href);
  if (u.searchParams.get('from') !== 'novalabs') return;
  u.searchParams.delete('from');
  history.replaceState(history.state, '', u.pathname + u.search + u.hash);
  var d = t.content.firstElementChild.cloneNode(true);
  if (typeof d.showModal !== 'function') return;
  document.body.appendChild(d);
  // the dialog box itself has no padding, so a click whose target is the dialog landed on the backdrop
  d.addEventListener('click', function (e) {
    if (e.target === d || e.target.closest('[data-close]')) d.close();
  });
  d.addEventListener('close', function () { d.remove(); });
  d.showModal();
})();

// The theme button: it opens its three choices; ds/theme-head.js keeps the choice and marks the page with it.
(function () {
  var box = document.querySelector('.theme');
  if (!box || !window.siteTheme) return;
  var btn = box.querySelector('.theme-btn'), pop = box.querySelector('.theme-pop');
  var picks = [].slice.call(pop.querySelectorAll('button'));
  function open(on, focus) {
    pop.hidden = !on;
    btn.setAttribute('aria-expanded', on ? 'true' : 'false');
    if (focus) btn.focus({ preventScroll: true });
  }
  function mark() {
    picks.forEach(function (b) { b.setAttribute('aria-pressed', b.value === siteTheme.choice ? 'true' : 'false'); });
  }
  btn.addEventListener('click', function () { open(pop.hidden); });
  picks.forEach(function (b) { b.addEventListener('click', function () { open(false, true); change(b.value); }); });
  // The new theme grows as a circle out of the button. Where the browser cannot do that, or the person wants less
  // motion, or the page would look the same, it just changes.
  function change(v) {
    var root = document.documentElement, was = siteTheme.theme;
    var next = v === 'auto' ? (matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark') : v;
    if (!document.startViewTransition || !root.animate || next === was || matchMedia('(prefers-reduced-motion: reduce)').matches) return siteTheme.set(v);
    var r = btn.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2;
    var far = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
    root.classList.add('theming');
    var t = document.startViewTransition(function () { siteTheme.set(v); });
    t.ready.then(function () {
      root.animate({ clipPath: ['circle(0 at ' + x + 'px ' + y + 'px)', 'circle(' + far + 'px at ' + x + 'px ' + y + 'px)'] },
        { duration: 520, easing: 'cubic-bezier(.4, 0, .2, 1)', fill: 'both', pseudoElement: '::view-transition-new(root)' });
    }).catch(function () { /* skipped, by a second click for one: the theme is set all the same */ });
    var done = function () { if (now === t) root.classList.remove('theming'); };
    now = t;
    t.finished.then(done, done);
  }
  var now = null;
  // while it grows the page itself cannot be hit: a click ends it at once, and then goes where it was meant to
  addEventListener('click', function (e) {
    if (!now || !e.isTrusted || !document.documentElement.classList.contains('theming')) return;
    e.preventDefault(); e.stopPropagation();
    var x = e.clientX, y = e.clientY, t = now;
    t.skipTransition();
    var go = function () { var el = document.elementFromPoint(x, y); if (el && el.click) el.click(); else if (el && el.closest('button, a')) el.closest('button, a').click(); };
    t.finished.then(go, go);
  }, true);
  document.addEventListener('click', function (e) { if (!box.contains(e.target)) open(false); });
  box.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && !pop.hidden) { e.stopPropagation(); open(false, true); return; }
    if (pop.hidden || (e.key !== 'ArrowDown' && e.key !== 'ArrowUp')) return;
    e.preventDefault();
    var i = picks.indexOf(document.activeElement);
    picks[(i + (e.key === 'ArrowDown' ? 1 : i < 0 ? 0 : -1) + picks.length) % picks.length].focus();
  });
  box.addEventListener('focusout', function (e) { if (e.relatedTarget && !box.contains(e.relatedTarget)) open(false); });
  document.addEventListener('themechange', mark);
  mark();
})();

// What is further down the page rises in when it is reached. Only what is below the window when the page opens is
// hidden first, so nothing blinks; and each part is let go of once it is in. siteRise() looks again, for new content.
(function () {
  window.siteRise = function () {};
  return;   // sections used to fade in on scroll; they are simply there now
  if (!('IntersectionObserver' in window) || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var main = document.getElementById('main');
  if (!main) return;
  function free(el) { el.classList.remove('rise', 'in'); el.style.removeProperty('--late'); }
  var see = new IntersectionObserver(function (es) {
    var n = 0;
    es.forEach(function (e) {
      if (!e.isIntersecting) return;
      see.unobserve(e.target);
      e.target.style.setProperty('--late', Math.min(n++, 4) * .06 + 's');
      e.target.classList.add('in');
    });
  }, { rootMargin: '0px 0px -9% 0px' });
  window.siteRise = function () {
    see.disconnect();
    var parts = main.querySelectorAll('.g-body > :not(nav, script, .g-toc), .g-front > :not(nav, script), section > .wrap > *, section.wrap > *, section.wrap > .cards > *, section.wrap > .road > *, section.wrap > .inside > *, section.wrap > .facts4 > *, section.wrap > .cmds > *, .link-card, .contact-card, .faq-q');
    var low = innerHeight * 1.02;
    // read every place first, then write: one layout, however long the page is
    var wait = [].filter.call(parts, function (el) {
      return !el.closest('.reveal, .chapter, .d3-box, dialog, form') && !el.querySelector('.reveal, .d3-box, canvas, iframe, form, [hidden], .is-hidden') && el.getBoundingClientRect().top > low;
    });
    wait = wait.filter(function (el) { return !wait.some(function (o) { return o !== el && el.contains(o); }); });
    wait.forEach(function (el) { el.classList.add('rise'); see.observe(el); });
  };
  main.addEventListener('animationend', function (e) { if (e.animationName === 'rise') free(e.target); });
  // the keyboard may get somewhere before the window does
  main.addEventListener('focusin', function (e) { var el = e.target.closest('.rise:not(.in)'); if (el) { see.unobserve(el); free(el); } });
  siteRise();
})();

// The next page is fetched when a link to it is pointed at or touched, so it is there at the click. This site only.
(function () {
  var c = navigator.connection;
  if (c && (c.saveData || /2g/.test(c.effectiveType || ''))) return;
  // inside the guides js/docs.js does this itself
  var own = document.querySelector('.guide') ? location.pathname.replace(/[^\/]*$/, '') : '';
  var not = { not: { href_matches: ['/*sim*', '/*.zip', '/*.uf2', '/*.json'].concat(own ? own + '*' : []) } };
  if (window.HTMLScriptElement && HTMLScriptElement.supports && HTMLScriptElement.supports('speculationrules')) {
    var s = document.createElement('script');
    s.type = 'speculationrules';
    s.textContent = JSON.stringify({
      prefetch: [{ where: { and: [{ href_matches: '/*' }, not] }, eagerness: 'moderate' }]
    });
    document.head.appendChild(s);
    return;
  }
  var had = {};
  function early(e) {
    var a = e.target.closest && e.target.closest('a[href]');
    if (!a || a.origin !== location.origin || a.pathname === location.pathname || (own && a.pathname.indexOf(own) === 0) || had[a.pathname] || /sim|\.(zip|uf2|json)$/.test(a.pathname)) return;
    had[a.pathname] = true;
    var l = document.createElement('link');
    l.rel = 'prefetch'; l.href = a.pathname + a.search;
    document.head.appendChild(l);
  }
  document.addEventListener('mouseover', early, { passive: true });
  document.addEventListener('touchstart', early, { passive: true });
})();

// A link to one question opens it.
(function () {
  function open() {
    var id = decodeURIComponent(location.hash.slice(1)), el = id && document.getElementById(id);
    if (el && el.tagName === 'DETAILS' && !el.open) { el.open = true; el.scrollIntoView(); }
  }
  addEventListener('hashchange', open);
  open();
})();
