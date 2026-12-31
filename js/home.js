/* Home page: fill in which build each board last passed the tests on, from the release data.
   The table is written out in full in the page, so this only refines it. */
(function () {
  'use strict';
  var R = window.RPCReleases;
  if (!R) return;
  R.load().then(function (d) {
    (d.boards || []).forEach(function (b) {
      var cell = document.querySelector('#boardRows tr[data-board="' + b.id + '"] [data-status]');
      if (!cell) return;
      cell.textContent = b.status !== 'verified' ? 'not yet' : b.verified_build ? 'build ' + b.verified_build : 'yes';
    });
  });
})();
