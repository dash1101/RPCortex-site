// Shared behaviour for both sites: the mobile menu, and the notice for visitors sent here from the old
// novalabs.app addresses. Everything else works without script.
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
    if (focus) btn.focus();
  }
  function mark() {
    picks.forEach(function (b) { b.setAttribute('aria-pressed', b.value === siteTheme.choice ? 'true' : 'false'); });
  }
  btn.addEventListener('click', function () { open(pop.hidden); });
  picks.forEach(function (b) { b.addEventListener('click', function () { siteTheme.set(b.value); open(false, true); }); });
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
