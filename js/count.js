/* Counts visits, not visitors: which page, which outside link, and which site someone came from. No cookies, no id,
   nothing stored. Skipped when the browser asks not to be tracked, or after opening any page with ?nocount. */
(function () {
  'use strict';
  var n = navigator, off = false;
  try {
    if (location.search === '?nocount') localStorage.setItem('nocount', '1');
    if (location.search === '?count') localStorage.removeItem('nocount');
    off = localStorage.getItem('nocount') === '1';
  } catch (e) { /* storage is off: count as usual */ }
  if (off || n.globalPrivacyControl || n.doNotTrack === '1' || n.webdriver || !/^(rpc\.)?phylaxlabs\.app$/.test(location.hostname)) return;
  var page = location.pathname.replace(/(index)?\.html$/, '').replace(/(.)\/$/, '$1') || '/';
  function send(d) {
    d.p = page;
    try { fetch('https://api.phylaxlabs.app/hit', { method: 'POST', body: JSON.stringify(d), keepalive: true, credentials: 'omit', referrerPolicy: 'no-referrer' }).catch(function () {}); } catch (e) { /* never in the way */ }
  }
  function host(u) { try { return new URL(u).hostname; } catch (e) { return ''; } }
  function begin() {
    send({ k: 'view', r: document.referrer ? host(document.referrer) : '' });
    setInterval(function () { if (!document.hidden) send({ k: 'ping' }); }, 45000);
  }
  // one guide took the place of another without a page load (js/docs.js): a view all the same
  document.addEventListener('guidechange', function () {
    page = location.pathname.replace(/(index)?\.html$/, '').replace(/(.)\/$/, '$1') || '/';
    send({ k: 'view', r: location.hostname });
  });
  if (document.prerendering) document.addEventListener('prerenderingchange', begin, { once: true }); else begin();
  function click(e) {
    var a = e.target.closest && e.target.closest('a[href]');
    if (!a) return;
    if (a.protocol === 'mailto:') return send({ k: 'click', c: 'email' });
    if (/^https?:$/.test(a.protocol) && a.hostname !== location.hostname) send({ k: 'click', c: a.hostname + (a.pathname.match(/^\/[A-Za-z0-9@_.-]{0,40}/) || [''])[0] });
  }
  document.addEventListener('click', click);
  document.addEventListener('auxclick', function (e) { if (e.button === 1) click(e); });
}());
