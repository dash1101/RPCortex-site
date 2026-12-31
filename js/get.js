/* Get RPCortex: version, then board, then what to actually do.
   ------------------------------------------------------------------------
   The two operating systems install in completely different ways, so the page
   does not pretend they are one flow:

     v2 (native)  one .uf2 dragged onto the drive the board presents; no drivers,
                  no serial, nothing to install on the host
     v1 (Python)  MicroPython underneath, then the files copied over USB serial
                  by the web installer

   The v2 side reads the release history (js/releases.js). If that cannot be
   read it falls back to the images the update channel always points at, so the
   page never has nothing to offer.                                           */
(function () {
  'use strict';
  var R = window.RPCReleases;
  var esc = R.esc;
  var elVersions = document.getElementById('versionCards');
  var elBoards = document.getElementById('boardCards');
  var elResult = document.getElementById('resultPanel');
  var stepBoard = document.getElementById('stepBoard');
  var stepResult = document.getElementById('stepResult');

  var RAW = 'https://raw.githubusercontent.com/dash1101/RPCortex/main/releases/';
  var FALLBACK_BOARDS = [
    { id: 'pico2_w', name: 'Pico 2 W', chip: 'RP2350', radio: 'Wi-Fi and Bluetooth', status: 'verified' },
    { id: 'pico2', name: 'Pico 2', chip: 'RP2350', radio: 'none', status: 'untested' },
    { id: 'pico_w', name: 'Pico W', chip: 'RP2040', radio: 'Wi-Fi and Bluetooth', status: 'untested' },
    { id: 'pico', name: 'Pico', chip: 'RP2040', radio: 'none', status: 'untested' }
  ];

  var OLD = '<p class="warn"><strong>Is there something on the board already?</strong> Unless it runs RPCortex v2, installing this erases it. ' +
    'That goes for version 1 too. Save anything worth keeping first.</p>';

  var data, v2, v1, chosen, board;

  function kb(n) { return n >= 1048576 ? (n / 1048576).toFixed(1) + ' MB' : Math.round(n / 1024) + ' KB'; }

  function asset(rel, boardId, kind) {
    if (!rel) return null;
    for (var i = 0; i < rel.assets.length; i++) {
      var a = rel.assets[i];
      if (a.board === boardId && a.kind === kind) return a;
    }
    return null;
  }

  function pressed(container, btn) {
    Array.prototype.forEach.call(container.children, function (c) { c.setAttribute('aria-pressed', 'false'); });
    btn.setAttribute('aria-pressed', 'true');
  }

  function card(html, onclick) {
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'get-card';
    b.setAttribute('aria-pressed', 'false');
    b.innerHTML = html;
    b.addEventListener('click', function () { onclick(b); });
    return b;
  }

  // ---- step 1 -----------------------------------------------------------------
  function renderVersions() {
    elVersions.innerHTML = '';
    var cards = [];
    if (v2) {
      var label = data.live ? R.longName(v2) : 'v2.00-beta';
      cards.push({ id: 'v2', el: card(
        '<b>Version 2</b><small>' + esc(label) + '</small>' +
        '<span class="badge ' + (v2.prerelease ? 'b-part' : 'b-done') + '">' + (!v2.prerelease ? 'stable' : /-rc/.test(v2.display || '') ? 'release candidate' : 'beta') + '</span>' +
        '<small>' + (v2.prerelease ? 'The one to get. It&rsquo;s nearly finished, so use a spare board.' : 'The one to get.') + '</small>',
        function (b) { pick('v2', b); }) });
    }
    if (v1) {
      cards.push({ id: 'v1', el: card(
        '<b>Version 1</b><small>' + esc(v1.display) + ' ' + esc(v1.codename) + ', in Python</small>' +
        '<span class="badge b-late">archived</span>' +
        '<small>The old one. It still installs, and it gets no more fixes.</small>',
        function (b) { pick('v1', b); }) });
    }
    cards.forEach(function (c) { elVersions.appendChild(c.el); });
    if (cards.length) { cards[0].el.click(); }
  }

  function pick(which, btn) {
    chosen = which;
    pressed(elVersions, btn);
    if (which === 'v2') {
      renderBoards();
      stepBoard.classList.remove('is-hidden');
    } else {
      stepBoard.classList.add('is-hidden');
      renderV1();
    }
  }

  // ---- step 2 (v2 only) ---------------------------------------------------------
  function renderBoards() {
    elBoards.innerHTML = '';
    var boards = data.boards || FALLBACK_BOARDS;
    boards.forEach(function (b, i) {
      var ran = b.status === 'verified';
      var el = card('<b>' + esc(b.name) + '</b><small>' + esc(b.chip) + (b.radio && b.radio !== 'none' ? ' &middot; ' + esc(b.radio) : '') + '</small>' +
        (ran ? '' : '<span class="badge b-part">not tried yet</span>'),
        function (btn) { board = b; pressed(elBoards, btn); renderV2(); });
      elBoards.appendChild(el);
      if (i === 0) el.click();
    });
  }

  // ---- step 3 ---------------------------------------------------------------------
  function renderV2() {
    stepResult.classList.remove('is-hidden');
    if (/^ESP/.test(board.chip || '')) return renderEsp();
    var uf2 = asset(v2, board.id, 'uf2');
    var bin = asset(v2, board.id, 'bin');
    var url = uf2 ? uf2.url : RAW + 'rpcortex-v2-' + board.id + '.uf2';
    var binUrl = bin ? bin.url : RAW + 'rpcortex-v2-' + board.id + '.bin';
    var fname = uf2 ? uf2.file : 'rpcortex-v2-' + board.id + '.uf2';
    var meta = uf2 ? '<p class="dl-meta">' + esc(fname) + ' &middot; ' + kb(uf2.size) + ' &middot; SHA-256 ' + esc(uf2.sha256) + '</p>' : '';
    var untested = board.status === 'verified' ? '' :
      '<p class="warn"><strong>This board has not been booted yet.</strong> The image builds and passes its checks, ' +
      'but no one has run it on this hardware.</p>';
    elResult.innerHTML =
      '<div><a class="btn btn-primary" href="' + esc(url) + '">Download for ' + esc(board.name) + '</a></div>' + meta + untested +
      '<ol>' +
        '<li>Hold <strong>BOOTSEL</strong> and plug the board into USB. It appears as a drive called <strong>RP2350</strong> or <strong>RPI-RP2</strong>.</li>' +
        '<li>Drag the <code>.uf2</code> onto it. The board restarts by itself.</li>' +
        '<li>Open a serial terminal at <strong>115200 baud</strong>: PuTTY, <code>screen</code> or <a href="tool">RPC Studio</a>. The first start asks a few questions. <a href="docs/first-start">What to answer</a></li>' +
      '</ol>' +
      '<p class="dl-meta">There is also a page that <a href="flash?board=' + esc(board.id) + '">installs it from your browser</a>. It hasn&rsquo;t been tried with a real board yet.</p>' +
      '<div class="info"><strong>For the next version</strong>, ' + (board.id === 'pico_w'
        ? 'come back here and do the same again. A Pico W has no room to update itself. Your files stay.'
        : 'type <code>sudo update install</code> on the board' + (board.radio === 'none' ? ', with <a href="docs/no-wifi">your computer&rsquo;s internet</a>' : '') + '. The guide to <a href="docs/update">updating</a> also shows how to go back.') +
      ' Using your own tools? Here&rsquo;s <a href="' + esc(binUrl) + '">the .bin</a>.</div>' +
      OLD;
  }

  // An ESP32 board has no BOOTSEL drive: the whole image (bootloader, partition
  // table and app) is written at offset 0 from a computer, by RPC Studio or esptool.
  function renderEsp() {
    var img = asset(v2, board.id, 'factory');
    var url = img ? img.url : RAW + 'rpcortex-v2-' + board.id + '.factory.bin';
    var fname = img ? img.file : 'rpcortex-v2-' + board.id + '.factory.bin';
    var meta = img ? '<p class="dl-meta">' + esc(fname) + ' &middot; ' + kb(img.size) + ' &middot; SHA-256 ' + esc(img.sha256) + '</p>' : '';
    var untested = board.status === 'verified' ? '' :
      '<p class="warn"><strong>This board has not been booted yet.</strong> The image builds and passes its checks, ' +
      'but no one has run it on this hardware.</p>';
    elResult.innerHTML =
      '<div><a class="btn btn-primary" href="' + esc(url) + '">Download for ' + esc(board.name) + '</a></div>' + meta + untested +
      '<ol>' +
        '<li>Plug the board into USB, on either of its ports.</li>' +
        '<li>Write the image with <a href="tool">RPC Studio</a>: <code>rpc flash ' + esc(fname) + '</code>, which saves a copy of what was on the board first. ' +
          'Or with esptool: <code>esptool --chip esp32s3 --after watchdog-reset write-flash 0 ' + esc(fname) + '</code>.</li>' +
        '<li>Open a serial terminal at <strong>115200 baud</strong>: PuTTY, <code>screen</code> or RPC Studio. The first start asks a few questions. <a href="docs/first-start">What to answer</a></li>' +
      '</ol>' +
      '<div class="info"><strong>For the next version</strong>, type <code>sudo update install</code> on the board. If the new one doesn&rsquo;t start, ' +
      'the board goes back to the old one by itself.</div>' +
      '<p class="dl-meta">It has to be the kind with 16 MB of flash and 8 MB of PSRAM (N16R8). It runs only WebAssembly packages for now, and Bluetooth, memory cards and your computer&rsquo;s internet don&rsquo;t work on it yet.</p>' +
      '<p class="warn"><strong>This erases what is on the board now.</strong> Save anything worth keeping first.</p>';
  }

  function renderV1() {
    stepResult.classList.remove('is-hidden');
    elResult.innerHTML =
      '<div><a class="btn btn-primary" href="install">Open the web installer</a></div>' +
      '<p class="dl-meta">RPCortex ' + esc(v1.display) + ' installs over USB from your browser.</p>' +
      '<ol>' +
        '<li>Put <a href="https://micropython.org/download/" target="_blank" rel="noopener">MicroPython 1.25+</a> on the board first. Version 1 runs on top of it.</li>' +
        '<li>Open the installer in Chrome or Edge on a computer. Firefox and Safari can&rsquo;t do it.</li>' +
        '<li>Pick <strong>' + esc(v1.display) + '</strong> in the version list and connect.</li>' +
      '</ol>' +
      '<p class="dl-meta">Made for the Pico 2 W and the ESP32-S3. The first Pico and Pico W can&rsquo;t run v1.0; the installer has v0.9.1 for those.</p>' +
      '<div class="info"><strong>Prefer to do it yourself?</strong> The archive is <a href="' + esc(v1.rpc) + '">' + esc(v1.display) +
      '.rpc</a>, which is a ZIP file.</div>';
  }

  // ---- load ---------------------------------------------------------------------------
  R.load().then(function (d) {
    data = d;
    v2 = d.live ? R.newest(d) : { prerelease: true, assets: [], summary: '' };
    for (var i = 0; i < d.legacy.length; i++) { if (d.legacy[i].stable) { v1 = d.legacy[i]; break; } }
    renderVersions();
  }).catch(function (e) {
    elVersions.innerHTML = '<p class="dl-meta">Could not load the release list (' + esc(e.message) + '). ' +
      'The downloads are on <a href="https://github.com/dash1101/RPCortex/releases" target="_blank" rel="noopener">GitHub</a> in the meantime.</p>';
  });
})();
