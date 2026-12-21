/* The Phylax D2 page. As each chapter reaches the middle of the screen, the drawing lights that
   chapter's parts, switches the screen to the matching app, and the spec list below it fills in.
   The first time the drawing comes into view the device puts itself together; Replay does that
   again without scrolling, and reruns the chapter on screen. With reduced motion nothing moves, the highlights still change. */
(function () {
  var tour = document.querySelector('.nd-tour');
  if (!tour || !('IntersectionObserver' in window)) return;
  var stage = tour.querySelector('.nd-stage');
  var chapters = [].slice.call(tour.querySelectorAll('.nd-ch'));
  var parts = [].slice.call(stage.querySelectorAll('.nd-part[data-k]'));
  var screens = [].slice.call(stage.querySelectorAll('.nd-scr'));
  var ledger = [].slice.call(stage.querySelectorAll('.nd-ledger li'));
  var rail = [].slice.call(document.querySelectorAll('.nd-rail a'));
  var railNav = document.querySelector('.nd-rail');
  var capN = stage.querySelector('.nd-cap-n'), capT = stage.querySelector('.nd-cap-t');
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  var current = null, timers = [];

  function later(fn, ms) { timers.push(setTimeout(fn, reduce.matches ? 0 : ms)); }
  function screen(name) {
    screens.forEach(function (s) {
      var on = s.getAttribute('data-s') === name;
      s.classList.toggle('on', on);
      s.setAttribute('opacity', on ? '1' : '0');
    });
  }

  function show(ch) {
    if (ch === current) return;
    current = ch;
    timers.forEach(clearTimeout); timers = [];
    var step = +ch.getAttribute('data-step');
    var want = (ch.getAttribute('data-k') || '').split(/\s+/).filter(Boolean);
    parts.forEach(function (p) { p.classList.toggle('on', want.indexOf(p.getAttribute('data-k')) >= 0); });
    chapters.forEach(function (c) { c.classList.toggle('on', c === ch); });
    stage.classList.toggle('lit', want.length > 0);
    stage.classList.toggle('xray', ch.hasAttribute('data-xray'));
    stage.classList.toggle('xfull', ch.hasAttribute('data-xfull'));
    stage.classList.remove('killed', 'booting');
    stage.setAttribute('data-step', step);
    ledger.forEach(function (li) {
      var i = +li.getAttribute('data-i');
      li.classList.toggle('got', i <= step);
      li.classList.toggle('cur', i === step);
    });
    rail.forEach(function (a) {
      var i = +a.getAttribute('href').slice(4);
      a.classList.toggle('on', i === step);
      a.classList.toggle('done', i < step);
    });
    capN.textContent = (step < 10 ? '0' : '') + step;
    capT.textContent = ch.getAttribute('data-title') || '';

    screen(ch.getAttribute('data-s') || 'home');
    if (ch.hasAttribute('data-kill')) {
      stage.setAttribute('data-kill', '');
      later(function () { stage.classList.add('killed'); screen('killed'); }, 900);
    } else {
      stage.removeAttribute('data-kill');
    }
    if (ch.hasAttribute('data-boot')) {
      screen('boot');
      void stage.offsetWidth;            // restart the bar's animation
      stage.classList.add('booting');
      later(function () { stage.classList.remove('booting'); screen('home'); }, 2600);
    }
  }

  var assembleTimer = 0;
  function assemble() {
    if (reduce.matches) return;
    clearTimeout(assembleTimer);
    stage.classList.remove('assemble');
    void stage.offsetWidth;            // restart the animations
    stage.classList.add('assemble');
    assembleTimer = setTimeout(function () { stage.classList.remove('assemble'); }, 2400);
  }

  // which chapter is in the middle of the screen
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) { if (e.isIntersecting) show(e.target); });
  }, { rootMargin: '-45% 0px -45% 0px' });
  chapters.forEach(function (c) { io.observe(c); });
  show(chapters[0]);

  // the first look, and the rail only while the tour is on screen
  // (the tour is many screens tall, so these watch an edge being crossed, not a share of it)
  if (railNav) new IntersectionObserver(function (entries) {
    railNav.classList.toggle('show', entries[0].isIntersecting);
  }, { rootMargin: '-40% 0px -40% 0px' }).observe(tour);
  var seen = false;
  var firstLook = new IntersectionObserver(function (entries) {
    if (entries[0].isIntersecting && !seen) { seen = true; firstLook.disconnect(); assemble(); }
  }, { threshold: 0.5 });
  firstLook.observe(stage);

  var replay = stage.querySelector('.nd-replay');
  if (replay) replay.addEventListener('click', function () {
    // in place: the page stays where it is, the chapter on screen runs again
    var ch = current || chapters[0];
    current = null;
    show(ch);
    assemble();
  });

  // card entrances where scroll-driven animations are missing
  if (!(window.CSS && CSS.supports && CSS.supports('animation-timeline: view()')) && !reduce.matches) {
    document.documentElement.classList.add('nd-js');
    var io2 = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io2.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -10% 0px' });
    [].forEach.call(document.querySelectorAll('.nd-card'), function (el) { io2.observe(el); });
  }
})();
