// The guides: the search box, and the side menu that folds away on a phone.
//
// This file is the same on phylaxlabs.app and rpc.phylaxlabs.app.
// The search reads docs/search.json (made by site/build.py) when the box is first used and looks through it
// in the page. What is typed stays in the browser.
(function () {
  'use strict';

  // the search box first: it takes room above the menu, which is put in its place next
  var box = document.querySelector('.g-search');
  if (box && window.fetch) box.hidden = false;

  // ---- the menu ---------------------------------------------------------------
  var menu = document.querySelector('.g-menu');
  var narrow = null;
  if (menu && window.matchMedia) {
    narrow = window.matchMedia('(max-width: 900px)');
    var fold = function () { menu.open = !narrow.matches; };
    if (narrow.addEventListener) narrow.addEventListener('change', fold);
    var here = menu.querySelector('[aria-current="page"]');
    var side = document.querySelector('.g-side');
    if (side && !narrow.matches && side.scrollHeight > side.clientHeight) {
      // where it was on the page before, if that was in the same section and the page being read is in view there
      var key = 'guide-menu', sect = location.pathname.replace(/[^\/]*$/, '');
      var place = function () {
        var kept = null;
        try { kept = JSON.parse(sessionStorage.getItem(key)); } catch (e) { /* storage is off */ }
        if (kept && kept.s === sect) side.scrollTop = kept.y;
        if (!here) return;
        var y = here.offsetTop - side.scrollTop;
        if (y < 60 || y > side.clientHeight - 40) side.scrollTop = here.offsetTop - side.clientHeight / 2;
      };
      var keep = function () { if (!document.prerendering) try { sessionStorage.setItem(key, JSON.stringify({ s: sect, y: side.scrollTop })); } catch (e) { /* storage is off */ } };
      place();
      // fetched and built ahead of the click: the menu may have moved since
      if (document.prerendering) document.addEventListener('prerenderingchange', place, { once: true });
      side.addEventListener('scroll', keep, { passive: true });
      addEventListener('pagehide', keep);
    }
  }

  // ---- "On this page": light the section being read -----------------------------
  var see = null;
  function headings() {
    if (see) see.disconnect();
    var toc = document.querySelector('.g-toc');
    if (!toc || !('IntersectionObserver' in window)) return;
    var links = {}, on = null;
    toc.querySelectorAll('a').forEach(function (a) { links[a.hash.slice(1)] = a; });
    see = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting || !links[e.target.id]) return;
        if (on) on.removeAttribute('aria-current');
        on = links[e.target.id];
        on.setAttribute('aria-current', 'true');
      });
    }, { rootMargin: '-90px 0px -65% 0px' });
    document.querySelectorAll('.g-body h2[id]').forEach(function (h) { see.observe(h); });
  }
  headings();

  // ---- from one guide to the next in the same section ---------------------------
  // Only the guide itself is changed; the bar, the menu and the search box stay. Its page is fetched when a link to it
  // is pointed at. Whatever is not a plain guide of this section, or does not come, is opened the ordinary way.
  (function () {
    var frame = document.querySelector('.guide');
    if (!frame || !menu || !window.fetch || !window.DOMParser || !window.Promise || !history.pushState) return;
    var dir = location.pathname.replace(/[^\/]*$/, ''), shown = location.pathname, got = {}, turn = 0;
    var link = navigator.connection || {};

    function mine(u) { return u.origin === location.origin && u.pathname.indexOf(dir) === 0 && !/[\/.]/.test(u.pathname.slice(dir.length)); }
    function get(path) {
      if (!got[path]) got[path] = fetch(path).then(function (r) {
        if (!r.ok || r.redirected && new URL(r.url).pathname !== path) throw new Error('not here');
        return r.text();
      }).then(function (t) {
        var d = new DOMParser().parseFromString(t, 'text/html');
        if (!d.querySelector('.guide > .g-body') || !d.querySelector('.g-menu')) throw new Error('not a guide');
        return d;
      });
      got[path].catch(function () { delete got[path]; });
      return got[path];
    }
    function keepPlace() { history.replaceState({ guide: shown, y: scrollY }, ''); }

    function put(d, path, hash, y) {
      var next = d.querySelector('.guide');
      frame.className = next.className;
      var body = document.importNode(next.querySelector('.g-body'), true);
      body.classList.add('fresh');
      body.addEventListener('animationend', function (e) { if (e.target === body) body.classList.remove('fresh'); });
      frame.replaceChild(body, frame.querySelector('.g-body'));
      document.title = d.title;
      ['meta[name="description"]', 'link[rel="canonical"]'].forEach(function (q) {
        var a = document.head.querySelector(q), b = d.head.querySelector(q), k = q[0] === 'm' ? 'content' : 'href';
        if (a && b) a.setAttribute(k, b.getAttribute(k));
      });
      menu.querySelectorAll('[aria-current="page"]').forEach(function (a) { a.removeAttribute('aria-current'); });
      menu.querySelectorAll('a').forEach(function (a) { if (!a.closest('.g-switch') && !a.classList.contains('g-home') && a.pathname === path) a.setAttribute('aria-current', 'page'); });
      if (narrow && narrow.matches) menu.open = false;
      shown = path;
      headings();
      var to = hash && document.getElementById(decodeURIComponent(hash.slice(1)));
      if (to) to.scrollIntoView({ behavior: 'instant' }); else scrollTo({ top: y || 0, behavior: 'instant' });
      if (window.siteRise) siteRise();
      var h = body.querySelector('h1');               // where a screen reader and the Tab key go on from
      if (h) { h.tabIndex = -1; h.style.outline = 'none'; h.focus({ preventScroll: true }); }
      document.dispatchEvent(new Event('guidechange'));
    }

    document.addEventListener('click', function (e) {
      if (e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      var a = e.target.closest && e.target.closest('a[href]');
      if (!a || a.target && a.target !== '_self' || a.hasAttribute('download') || !mine(a) || a.pathname === shown) return;
      e.preventDefault();
      var me = ++turn, path = a.pathname, hash = a.hash, all = a.href;
      get(path).then(function (d) {
        if (me !== turn) return;
        keepPlace();
        history.scrollRestoration = 'manual';
        history.pushState({ guide: path, y: 0 }, '', path + hash);
        put(d, path, hash, 0);
      }).catch(function () { if (me === turn) location.href = all; });
    });
    addEventListener('popstate', function (e) {
      var path = location.pathname, me = ++turn;
      if (path === shown) {
        var to = location.hash && document.getElementById(decodeURIComponent(location.hash.slice(1)));
        if (history.scrollRestoration === 'manual' && to) to.scrollIntoView({ behavior: 'instant' });
        return;
      }
      get(path).then(function (d) { if (me === turn) put(d, path, e.state ? '' : location.hash, e.state && e.state.y); }).catch(function () { if (me === turn) location.reload(); });
    });
    // the place to come back to, also after a visit to another page
    var later = 0;
    addEventListener('scroll', function () { clearTimeout(later); later = setTimeout(function () { if (location.pathname === shown) keepPlace(); }, 150); }, { passive: true });
    addEventListener('pagehide', function () { history.scrollRestoration = 'auto'; });
    addEventListener('pageshow', function (e) { if (e.persisted) history.scrollRestoration = 'manual'; });

    if (link.saveData || /2g/.test(link.effectiveType || '')) return;
    function early(e) { var a = e.target.closest && e.target.closest('a[href]'); if (a && mine(a) && a.pathname !== shown) get(a.pathname).catch(function () {}); }
    ['mouseover', 'touchstart', 'focusin'].forEach(function (t) { document.addEventListener(t, early, { passive: true }); });
  })();

  // ---- search -------------------------------------------------------------------
  if (!box || !window.fetch) return;
  var input = box.querySelector('input'), hits = box.querySelector('#g-hits'), say = box.querySelector('[role=status]');
  var pages = null, loading = null, at = -1;

  function load() {
    if (!loading) loading = fetch(new URL(box.getAttribute('data-index'), document.baseURI)).then(function (r) {
      if (!r.ok) throw new Error(r.status);
      return r.json();
    }).then(function (j) { pages = j; }).catch(function () { loading = null; });
    return loading;
  }

  function words(q) {
    return q.toLowerCase().replace(/[^\w.+#\/ -]+/g, ' ').split(/\s+/).filter(function (w) { return w.length > 1 || /\d/.test(w); });
  }
  // "wi-fi" finds "wifi" and the other way round
  function flat(s) { return s.toLowerCase().replace(/(\w)-(?=\w)/g, '$1'); }

  // How well a word fits a text: 0 not there, 1 somewhere, 2 the start of a word, 3 a whole word.
  function fit(text, w) {
    var i = text.indexOf(w), best = 0;
    for (var n = 0; i >= 0 && n < 40; n++) {
      var a = !i || /\W/.test(text[i - 1]), z = i + w.length >= text.length || /\W/.test(text[i + w.length]);
      best = Math.max(best, a && z ? 3 : a ? 2 : 1);
      if (best === 3) break;
      i = text.indexOf(w, i + 1);
    }
    return best;
  }

  // Words of a question that say nothing about the answer.
  var SMALL = /^(an?|the|is|are|am|my|me|it|its|to|do|does|did|how|what|why|where|when|which|can|cant|i|im|in|on|of|for|and|or|with|this|that|be|not|use)$/;

  function find(q) {
    var all = words(q).map(flat), ws = all.filter(function (w) { return !SMALL.test(w); });
    if (!ws.length) ws = all;
    // every word first; when no page has them all, the pages with the most of them
    var out = match(ws, 0);
    return out.length || ws.length < 2 ? out : match(ws, ws.length - 1);
  }

  function match(ws, spare) {
    var out = [];
    if (!ws.length) return out;
    var here = box.getAttribute('data-in');
    pages.forEach(function (p) {
      var head = flat(p.t + ' ' + p.n), about = flat(p.d + ' ' + p.k + ' ' + p.g), best = null;
      p.s.forEach(function (s, si) {
        var h = flat(s[1]), x = flat(s[2]), score = 0, gone = 0;
        for (var i = 0; i < ws.length; i++) {
          var one = 9 * fit(head, ws[i]) + 6 * fit(h, ws[i]) + 5 * fit(about, ws[i]) + 2 * fit(x, ws[i]);
          if (!one) { if (++gone > spare) return; score -= 40; continue; }
          score += one;
          if (!si) score += 1;                      // the top of a page, when nothing else decides
        }
        if (p.in === here) score += 8;              // the section being read comes first when the rest is about equal
        if (!best || score > best.score) best = { score: score, p: p, s: s };
      });
      if (best) out.push(best);
    });
    return out.sort(function (a, b) { return b.score - a.score; }).slice(0, 8);
  }

  // A few words around the first match, with the matches marked. Built from text nodes only.
  function snippet(el, text, ws) {
    var low = text.toLowerCase(), i = -1;
    ws.forEach(function (w) { var j = low.indexOf(w); if (j >= 0 && (i < 0 || j < i)) i = j; });
    var from = Math.max(0, i - 40);
    if (from) from = text.indexOf(' ', from) + 1;
    var part = text.slice(from, from + 130);
    if (from + 130 < text.length) part = part.slice(0, part.lastIndexOf(' ')) + ' ...';
    mark(el, (from ? '... ' : '') + part, ws);
  }
  function mark(el, text, ws) {
    var low = text.toLowerCase(), pos = 0;
    while (pos < text.length) {
      var i = -1, len = 0;
      ws.forEach(function (w) { var j = low.indexOf(w, pos); if (j >= 0 && (i < 0 || j < i || (j === i && w.length > len))) { i = j; len = w.length; } });
      if (i < 0) break;
      el.appendChild(document.createTextNode(text.slice(pos, i)));
      var m = document.createElement('mark');
      m.textContent = text.slice(i, i + len);
      el.appendChild(m);
      pos = i + len;
    }
    el.appendChild(document.createTextNode(text.slice(pos)));
  }

  function close() {
    hits.hidden = true; at = -1;
    input.setAttribute('aria-expanded', 'false');
    input.removeAttribute('aria-activedescendant');
  }

  function pick(i) {
    var all = hits.querySelectorAll('a');
    if (!all.length) return;
    at = (i + all.length) % all.length;
    all.forEach(function (a, n) { a.setAttribute('aria-selected', n === at ? 'true' : 'false'); });
    input.setAttribute('aria-activedescendant', all[at].id);
    all[at].scrollIntoView({ block: 'nearest' });
  }

  function show() {
    var q = input.value.trim();
    if (!q) { close(); say.textContent = ''; return; }
    if (!pages) { load().then(function () { if (pages) show(); }); return; }
    var ws = words(q), found = find(q);
    hits.textContent = '';
    at = -1;
    input.removeAttribute('aria-activedescendant');
    found.forEach(function (f, n) {
      var a = document.createElement('a');
      a.href = new URL(f.p.u, new URL(box.getAttribute('data-index'), document.baseURI)) + (f.s[0] ? '#' + f.s[0] : '');
      a.id = 'g-hit-' + n;
      a.setAttribute('role', 'option');
      a.setAttribute('aria-selected', 'false');
      a.tabIndex = -1;
      var t = document.createElement('strong');
      t.textContent = f.p.n + (f.s[1] ? ': ' + f.s[1] : '');
      var x = document.createElement('span'), g = document.createElement('small');
      g.textContent = f.p.g;                        // the section and the group: "Phylax D1: Use it"
      snippet(x, f.s[2] || f.p.d, ws);
      a.appendChild(g); a.appendChild(t); a.appendChild(x);
      hits.appendChild(a);
    });
    if (!found.length) {
      var none = document.createElement('p');
      none.textContent = 'Nothing found for "' + q + '". Try one word, like ' + (box.getAttribute('data-try') || 'install') + '.';
      hits.appendChild(none);
    }
    say.textContent = found.length === 1 ? '1 result' : found.length + ' results';
    hits.hidden = false;
    input.setAttribute('aria-expanded', 'true');
  }

  input.addEventListener('focus', load);
  input.addEventListener('input', show);
  input.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      if (hits.hidden) { show(); return; }
      e.preventDefault();
      pick(e.key === 'ArrowDown' ? at + 1 : at < 0 ? -1 : at - 1);
    } else if (e.key === 'Enter') {
      var all = hits.querySelectorAll('a');
      if (!hits.hidden && all.length) { e.preventDefault(); all[Math.max(at, 0)].click(); }
    } else if (e.key === 'Escape') {
      if (!hits.hidden) { e.preventDefault(); close(); } else input.blur();
    }
  });
  // following a result to a heading on this same page leaves the page in place, so the list is closed by hand
  hits.addEventListener('click', function (e) { if (e.target.closest('a')) close(); });
  document.addEventListener('click', function (e) { if (!box.contains(e.target)) close(); });
  document.addEventListener('keydown', function (e) {
    if (e.key !== '/' || e.ctrlKey || e.metaKey || e.altKey) return;
    var t = e.target;
    if (t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName))) return;
    e.preventDefault();
    input.focus();
  });
})();
