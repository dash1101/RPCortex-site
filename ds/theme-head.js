/* The theme, before the first paint. The build writes this into the <head> of every page, ahead of the stylesheets;
   the button in the nav (ds/ds.js) calls siteTheme.set. Dark is the default: light, or "auto" (what the device asks
   for), only after a visitor picks it, kept in this browser under "site-theme". A change fires "themechange". */
(function () {
  var root = document.documentElement, KEY = 'site-theme';
  var day = window.matchMedia ? matchMedia('(prefers-color-scheme: light)') : { matches: false };
  function clean(v) { return v === 'light' || v === 'auto' ? v : 'dark'; }
  function show(choice) {
    var theme = choice === 'light' || (choice === 'auto' && day.matches) ? 'light' : 'dark', was = root.getAttribute('data-theme');
    root.setAttribute('data-theme-choice', choice);
    root.setAttribute('data-theme', theme);
    var m = document.querySelector('meta[name="theme-color"]');
    if (m) {
      if (!m.hasAttribute('data-dark')) m.setAttribute('data-dark', m.content);
      m.content = theme === 'light' ? m.getAttribute('data-light') || '#f5f6f8' : m.getAttribute('data-dark');
    }
    if (was !== theme || api.choice !== choice) { api.choice = choice; api.theme = theme; document.dispatchEvent(new Event('themechange')); }
  }
  var api = window.siteTheme = {
    choice: '', theme: '',
    set: function (v) {
      v = clean(v);
      try { localStorage.setItem(KEY, v); } catch (e) { /* storage is off: it lasts until the page closes */ }
      show(v);
    }
  };
  var saved = '';
  try { saved = localStorage.getItem(KEY); } catch (e) { /* storage is off */ }
  show(clean(saved));
  function device() { if (api.choice === 'auto') show('auto'); }
  if (day.addEventListener) day.addEventListener('change', device); else if (day.addListener) day.addListener(device);
  window.addEventListener('storage', function (e) { if (e.key === KEY) show(clean(e.newValue)); });   // another tab
})();
