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
  if (menu && window.matchMedia) {
    var narrow = window.matchMedia('(max-width: 900px)');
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
  var toc = document.querySelector('.g-toc');
  if (toc && 'IntersectionObserver' in window) {
    var links = {}, on = null;
    toc.querySelectorAll('a').forEach(function (a) { links[a.hash.slice(1)] = a; });
    var see = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting || !links[e.target.id]) return;
        if (on) on.removeAttribute('aria-current');
        on = links[e.target.id];
        on.setAttribute('aria-current', 'true');
      });
    }, { rootMargin: '-90px 0px -65% 0px' });
    document.querySelectorAll('.g-body h2[id]').forEach(function (h) { see.observe(h); });
  }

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
