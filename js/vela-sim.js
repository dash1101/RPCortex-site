// The RPCortex simulator: the OS itself, running in this page.
//
// sim/rpcortex-sim.wasm is RPCortex v2 compiled to WebAssembly from the same C++ a
// board runs (RPCortex-v2/os/host/build_shell_sim.sh; shellsim/shellsim.cpp in that
// repository says what is real and what is stood in for). This file is the board
// around it: a terminal for its console, the clock, a pretend flash chip that
// survives `reboot`, and the scheduler's context switch.
//
// The OS waits for keys and switches between its tasks with ordinary blocking calls.
// A web page cannot block, so those calls are imported through JSPI
// (WebAssembly.Suspending): the WebAssembly stack making the call is parked until the
// promise it was handed settles, and the browser carries on meanwhile. Each of the
// OS's tasks is one such stack; switching tasks is parking one and waking another.
(function () {
  'use strict';

  var WASM = 'sim/rpcortex-sim.wasm';

  var box = document.getElementById('simTerm');
  if (!box) return;
  var statusEl = document.getElementById('simStatus');
  var stampEl = document.getElementById('simStamp');
  var errEl = document.getElementById('simErr');
  var againBtn = document.getElementById('simAgain');
  var keysEl = document.getElementById('simKeys');

  var frame = document.getElementById('simFrame');
  var tryEl = document.getElementById('simTry');

  function setStatus(s) {
    if (statusEl) statusEl.textContent = s;
    if (frame) frame.setAttribute('data-state', s);
  }

  // Which build this is, from the file the build script writes beside the module, so
  // it shows even where the module cannot run. The module says it again once it starts.
  // the page's copy is a test build: its number is enough, and a release label beside it only confuses
  function stamp(s) { var m = /build (\d+)/.exec(s); return m ? 'RPCortex v2, build ' + m[1] : s; }
  var stampEl0 = document.getElementById('simStamp');
  fetch(new URL('sim/rpcortex-sim.json', document.baseURI)).then(function (r) {
    return r.ok ? r.json() : null;
  }).then(function (j) {
    if (j && j.stamp && stampEl0 && !stampEl0.getAttribute('data-live')) stampEl0.textContent = stamp(j.stamp);
  }).catch(function () {});

  function fail(msg) {
    setStatus('stopped');
    if (errEl) {
      errEl.textContent = msg;
      errEl.classList.remove('is-hidden');
    }
  }

  // ---- can this browser run it -------------------------------------------------------
  var hasJspi = typeof WebAssembly === 'object' && typeof WebAssembly.Suspending === 'function' &&
                typeof WebAssembly.promising === 'function';
  if (!hasJspi) {
    var nj = document.getElementById('simNoJspi');
    if (nj) nj.classList.remove('is-hidden');
    setStatus('not supported here');
    box.classList.add('is-empty');
    if (tryEl) tryEl.querySelectorAll('button').forEach(function (b) { b.disabled = true; });
    if (keysEl) keysEl.classList.add('is-hidden');
    if (againBtn) againBtn.classList.add('is-hidden');
    return;
  }
  if (typeof Terminal !== 'function') {
    fail('The terminal could not be loaded. Check the connection and reload.');
    return;
  }

  // ---- the terminal -------------------------------------------------------------------
  var term = new Terminal({
    // A board's console turns every \n into \r\n on the way out (the Pico SDK's
    // stdio does); this is the same translation, done here.
    convertEol: true,
    cursorBlink: true,
    fontFamily: "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace",
    fontSize: 14,
    scrollback: 2000,
    allowProposedApi: false,
    theme: {
      background: '#07080a', foreground: '#eceef2', cursor: '#5b9bff', cursorAccent: '#07080a',
      selectionBackground: 'rgba(91,155,255,.35)',
      black: '#1b1d22', red: '#f87171', green: '#4ade80', yellow: '#fbbf24', blue: '#5b9bff',
      magenta: '#c084fc', cyan: '#38bdf8', white: '#d6d9e0',
      brightBlack: '#5c616d', brightRed: '#fca5a5', brightGreen: '#86efac', brightYellow: '#fde68a',
      brightBlue: '#8db9ff', brightMagenta: '#d8b4fe', brightCyan: '#7dd3fc', brightWhite: '#ffffff'
    }
  });
  term.open(box);

  // Size the terminal to its box: as many columns as fit, from 40 up to 100, and up
  // to 40 rows. The OS asks the terminal how big it is (ESC [6n) before it draws a
  // full-screen app and xterm answers, so top and the editor follow; past 100x40 the
  // OS does not believe the answer and draws at 80x24, as it would on a board.
  function cell() {
    try {
      var d = term._core._renderService.dimensions.css.cell;
      if (d && d.width && d.height) return d;
    } catch (e) { /* fall through */ }
    return { width: term.options.fontSize * 0.6, height: term.options.fontSize * 1.2 };
  }
  function fit() {
    var small = window.innerWidth < 560;
    var want = small ? 11 : 14;
    if (term.options.fontSize !== want) term.options.fontSize = want;
    var c = cell();
    var style = getComputedStyle(box);
    var w = box.clientWidth - parseFloat(style.paddingLeft) - parseFloat(style.paddingRight) - 2;
    var h = box.clientHeight - parseFloat(style.paddingTop) - parseFloat(style.paddingBottom);
    var cols = Math.min(100, Math.max(40, Math.floor(w / c.width)));
    var rows = Math.min(40, Math.max(10, Math.floor(h / c.height)));
    if (cols !== term.cols || rows !== term.rows) term.resize(cols, rows);
  }
  fit();
  var fitTimer = 0;
  window.addEventListener('resize', function () {
    clearTimeout(fitTimer);
    fitTimer = setTimeout(fit, 120);
  });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(fit);

  // ---- keys ----------------------------------------------------------------------------
  var enc = new TextEncoder();
  var keys = [];            // bytes waiting for the OS to read them
  var waiter = null;        // the one task waiting for a key, if any

  function feed(s) {
    var b = enc.encode(s);
    for (var i = 0; i < b.length; i++) keys.push(b[i]);
    if (waiter) { var w = waiter; waiter = null; w(); }
  }
  term.onData(feed);

  // The bar of keys a phone's keyboard does not have.
  var KEYS = {
    tab: '\t', esc: '\x1b', ctrlc: '\x03', ctrls: '\x13', ctrlx: '\x18', ctrll: '\x0c',
    up: '\x1b[A', down: '\x1b[B', right: '\x1b[C', left: '\x1b[D', pipe: '|', slash: '/', dash: '-'
  };
  if (keysEl) {
    keysEl.addEventListener('pointerdown', function (e) {
      var b = e.target.closest('button[data-key]');
      if (!b) return;
      e.preventDefault();            // keep the terminal focused, and its keyboard up
      feed(KEYS[b.getAttribute('data-key')] || '');
      term.focus();
    });
    keysEl.addEventListener('click', function (e) {
      // A keyboard user activating a button: pointerdown never came.
      var b = e.target.closest('button[data-key]');
      if (!b || e.detail !== 0) return;
      feed(KEYS[b.getAttribute('data-key')] || '');
      term.focus();
    });
  }

  // The commands under the terminal type themselves in.
  if (tryEl) {
    tryEl.addEventListener('click', function (e) {
      var b = e.target.closest('button[data-cmd]');
      if (!b) return;
      feed(b.getAttribute('data-cmd') + '\r');
      term.focus();
    });
  }

  // ---- the module ------------------------------------------------------------------------
  var bytes = null;         // the module, fetched once
  var gen = 0;              // which start this is; anything left over from an older one is ignored
  var x = null, SP = null;  // the running instance's exports, and its stack pointer
  var resumes = null;       // context handle -> the function that wakes it
  var saved = null;         // context handle -> its stack pointer while parked
  var lastTurn = 0;
  var scratch = new Uint32Array(8);     // the watchdog's scratch registers: kept across `reboot`
  var flashCopy = null;                 // the filesystem, kept across `reboot`
  var restarted = false;
  var muted = false;                    // the simulator preparing its flash, before the OS boots
  var dec = new TextDecoder();

  function SimRestart(how) { this.how = how; }

  // One turn of the browser's event loop, sooner than setTimeout(0) gives one.
  var chan = new MessageChannel(), turns = [];
  chan.port1.onmessage = function () { var f = turns.shift(); if (f) f(); };
  function macrotask(f) { turns.push(f); chan.port2.postMessage(0); }

  // The pretend flash chip. Asked for before the memory is looked at: the first ask
  // makes room for it, which grows the memory and replaces its buffer.
  function flashView() {
    var p = x.sim_flash_ptr(), n = x.sim_flash_size();
    return new Uint8Array(x.memory.buffer, p, n);
  }

  function cstr(p) {
    var m = new Uint8Array(x.memory.buffer), e = p;
    while (m[e]) e++;
    return dec.decode(m.subarray(p, e));
  }

  // WASI, as much of it as the C library under the OS uses: writing to the console.
  function wasi() {
    return {
      fd_write: function (fd, iovs, n, nwritten) {
        var dv = new DataView(x.memory.buffer), total = 0;
        for (var i = 0; i < n; i++) {
          var p = dv.getUint32(iovs + i * 8, true), len = dv.getUint32(iovs + i * 8 + 4, true);
          if (len && !muted && (fd === 1 || fd === 2)) term.write(new Uint8Array(x.memory.buffer, p, len).slice());
          total += len;
        }
        dv.setUint32(nwritten, total, true);
        return 0;
      },
      fd_fdstat_get: function (fd, buf) {
        var dv = new DataView(x.memory.buffer);
        dv.setUint8(buf, 2);                  // a character device: the console
        dv.setUint16(buf + 2, 0, true);
        dv.setBigUint64(buf + 8, 0xffffffffn, true);
        dv.setBigUint64(buf + 16, 0xffffffffn, true);
        return 0;
      },
      fd_seek: function () { return 70; },    // ESPIPE: a console cannot seek
      fd_close: function () { return 0; },
      proc_exit: function (code) { throw new SimRestart(2); }
    };
  }

  function imports(g) {
    function live() { return g === gen; }
    // Wait up to `us`; a key ends it early when `byKey`.
    function waitFor(us, byKey) {
      return new Promise(function (resolve) {
        var done = false;
        function fin() { if (done || !live()) return; done = true; lastTurn = performance.now(); resolve(); }
        var ms = Math.max(0, us / 1000);
        if (byKey) {
          if (keys.length) { macrotask(fin); return; }
          waiter = fin;
        }
        if (ms < 1) macrotask(fin); else setTimeout(fin, ms);
      });
    }
    function handoff(to) {
      var go = function () {
        if (!live()) return;
        var r = resumes.get(to);
        if (r) { resumes.delete(to); r(); return; }
        // Never run before: start it on its own stack, which task.cpp allocated.
        SP.value = to;
        enter(g, function () { return WebAssembly.promising(x.sim_ctx_enter)(to); });
      };
      if (performance.now() - lastTurn > 40) { lastTurn = performance.now(); macrotask(go); }
      else queueMicrotask(go);
    }
    return {
      wasi_snapshot_preview1: wasi(),
      rpcsim: {
        now_us: function () { return performance.now() * 1000; },
        epoch_ms: function () { return Date.now(); },
        key: function () { return keys.length ? keys.shift() : -1; },
        wait: new WebAssembly.Suspending(function (us) { return waitFor(us, true); }),
        sleep: new WebAssembly.Suspending(function (us) { return waitFor(us, false); }),
        breathe: new WebAssembly.Suspending(function () {
          return new Promise(function (resolve) {
            macrotask(function () { if (live()) { lastTurn = performance.now(); resolve(); } });
          });
        }),
        ctx_switch: new WebAssembly.Suspending(function (from, to) {
          saved.set(from, SP.value);
          var p = new Promise(function (resolve) { resumes.set(from, resolve); });
          handoff(to);
          return p.then(function () { SP.value = saved.get(from); });
        }),
        ctx_forget: function (h) { resumes.delete(h); saved.delete(h); },
        restart: function (how) { throw new SimRestart(how); },
        rand: function () { return crypto.getRandomValues(new Uint32Array(1))[0]; },
        module_bytes: function () { return bytes.byteLength; },
        scratch_get: function (i) { return scratch[i]; },
        scratch_set: function (i, v) { scratch[i] = v >>> 0; },
        restarted: function () { return restarted ? 1 : 0; },
        tz_minutes: function () { return -new Date().getTimezoneOffset(); },
        mute: function (on) { muted = !!on; }
      }
    };
  }

  // Run one stack of the OS. Whichever stack ends, by `reboot` or by a fault, ends
  // this start: the others are parked and are simply never woken.
  function enter(g, call) {
    var p;
    try { p = call(); } catch (e) { p = Promise.reject(e); }
    p.then(function () {
      if (g === gen) fail('The OS returned from its main loop, which a board never does. "Start again" boots it afresh.');
    }, function (e) {
      if (g !== gen) return;
      if (e instanceof SimRestart && e.how === 0) {
        // `reboot`: what a board keeps through a reset is kept, the rest starts again.
        flashCopy = flashView().slice();
        restarted = true;
        term.write('\r\n');
        boot();
        return;
      }
      if (!(e instanceof SimRestart) && window.console) console.error(e);     // the stack, for a bug report
      var why = e instanceof SimRestart ? 'The OS stopped itself (see the last lines above).'
                                        : (e && e.message ? e.message : String(e));
      fail('The simulator stopped: ' + why + ' "Start again" boots it afresh.');
    });
  }

  function boot() {
    var g = ++gen;
    keys.length = 0;
    waiter = null;
    muted = false;
    resumes = new Map();
    saved = new Map();
    if (errEl) errEl.classList.add('is-hidden');
    setStatus(restarted ? 'restarting' : 'starting');
    return WebAssembly.instantiate(bytes, imports(g)).then(function (r) {
      if (g !== gen) return;
      x = r.instance.exports;
      SP = x.__stack_pointer;
      x._initialize();
      if (flashCopy && restarted) {
        flashView().set(flashCopy);
      }
      if (stampEl) { stampEl.textContent = stamp(cstr(x.sim_stamp())); stampEl.setAttribute('data-live', '1'); }
      setStatus('running');
      lastTurn = performance.now();
      enter(g, function () { return WebAssembly.promising(x.sim_main)(); });
    });
  }

  function startFresh() {
    restarted = false;
    flashCopy = null;
    scratch.fill(0);
    term.reset();
    fit();
    return boot().catch(function (e) { fail(String(e && e.message || e)); });
  }

  if (againBtn) againBtn.addEventListener('click', function () { startFresh(); term.focus(); });

  setStatus('loading');
  fetch(new URL(WASM, document.baseURI)).then(function (r) {
    if (!r.ok) throw new Error('could not load ' + WASM + ' (' + r.status + ')');
    return r.arrayBuffer();
  }).then(function (b) {
    bytes = b;
    return startFresh();
  }).then(function () {
    if (window.matchMedia && window.matchMedia('(hover: hover)').matches) term.focus();
  }).catch(function (e) { fail(String(e && e.message || e)); });

  // For tests and the curious: what the OS has printed, as text.
  window.rpcSim = {
    screen: function () {
      var b = term.buffer.active, out = [];
      for (var i = 0; i < b.length; i++) out.push(b.getLine(i).translateToString(true));
      return out.join('\n');
    },
    type: feed,
    heapCheck: function () { var p = x && x.sim_heap_check(); return p ? cstr(p) : null; },
    status: function () { return statusEl ? statusEl.textContent : ''; }
  };
})();
