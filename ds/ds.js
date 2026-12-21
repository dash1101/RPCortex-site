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
