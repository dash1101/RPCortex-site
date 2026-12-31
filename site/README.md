# Working on rpc.phylaxlabs.app

The site is static and is served from this repository as it stands, so **a push to `main` is a
deployment**. Pages are generated from sources in `site/`; the generated `.html` files are committed
next to them.

```
python3 site/build.py            # rebuild the site into the repository root
python3 site/build.py --check    # build to a scratch folder and only check links
python3 site/build.py --out DIR --status "Draft preview"   # a complete copy for a preview
python3 site/test_guides.py      # every command a guide shows, held against the released system
python3 site/test_md.py          # the markdown converter
python3 site/shared_guides.py --check   # are the guides copied between the two sites up to date?
```

A build fails on a broken link, a missing anchor, or a `{{placeholder}}` left unfilled.

## How a release reaches the site

It does without anyone editing this repository.

1. A release is cut in the OS repository with `tools/release.py` (see `RELEASING.md` there). That
   writes `releases/releases.json` (the history) and `releases/boards.json` (which boards have run
   which build) on its `main` branch.
2. The browser reads both files from `raw.githubusercontent.com` (`js/releases.js`). So the moment the
   release commit is pushed:
   - the green **release bar** above the nav on every page names the newest build and links to its notes,
   - the **Releases** page lists it, with its summary and its Added / Changed / Fixed / Known limitations,
   - the **Get** page offers its images for each board, with size and SHA-256, and shows which boards have run it,
   - the **home** page's table of boards shows the build each one last passed the tests on.
3. Older releases (v1 and before) are in `data/legacy.json` on this site; they are not in the OS
   repository's history.

If the data cannot be read, every page keeps the static text it was built with, and the Get page falls
back to the images the update channel always points at. Nothing breaks.

Release notes are shown under whichever headings a release has, in a fixed order: New, Improved,
Fixed, Security, Changed, Known issues for v2.01-beta on; Added, Changed, Fixed, Known limitations for
v2.00-beta, which was published with those. Empty ones are left out (`noteSections` in
`js/releases.js`; `python3 site/test_releases.py` checks both kinds, and needs Playwright).

To change what a release says, change the notes in the OS repository's `CHANGELOG.md` before cutting it.
To change which boards show as run on hardware, edit `releases/boards.json` in the OS repository.

## Where things live

| To change | Edit |
|---|---|
| Wording on the home, Get, Releases or Roadmap page | `site/pages/<page>.html` |
| The roadmap | `site/data/roadmap.json` (one entry per release; each block is a paragraph, a label, a list of items with `done`, or a note) |
| A Phylax D1 or D2 guide | not here: `docs/` in phylax-site, see "Guides on both sites" |
| A guide (RPCortex v2) | `site/docs/<name>.md`, rendered to `docs/<name>.html` |
| The order, groups, names and descriptions of the guides, and the words people search for | `site/data/guides.json` |
| The list of commands | nothing by hand: `python3 site/commands.py` after a release |
| The older versions' pages (v1, v0.9.1, v0.8.1) | `site/data/docs.json`, and a body in `site/docs/` |
| The nav, the footer, a one-line notice on every page | `site/data/site.json` (`status.text`; empty hides it) |
| Releases older than the OS repository's history | `data/legacy.json` |
| Look and feel | `ds/` (shared with phylaxlabs.app, see `ds/README.md`) and `css/rpc.css` |
| The light theme | `ds/theme-head.js` and `ds/theme.html` (shared), the `[data-theme="light"]` values in `ds/ds.css`, `css/rpc.css` and `css/legacy.css`. Terminals and logs keep the dark look with the class `on-dark`. The mark and wordmark with near-black letters are `img/logo-dark.svg` and `img/rpcortex-wordmark-sm-dark.png` (`site/wordmark_dark.py` makes the second) |
| The picture shown when a link is shared (`img/og.png`) | `site/og.html`, then `site/og.py` (needs Playwright) |
| RPC Studio, the browser tool | nothing here: `web/` in the rpcortex-studio repository, then `tools/sync-studio.sh` |

## The guides

One place for people who use RPCortex; the repositories on GitHub keep what belongs beside the code. They describe
the **released** version and nothing newer. Short sentences, words a beginner knows, no long dashes (the build stops on one).

**Add one.** Write `site/docs/<name>.md`, starting with a `# Title`, and add it to a group in `site/data/guides.json` (the
build stops if the two do not match). The menu, the front page, previous and next, the list of headings and the search
follow. A link to another guide is written `[text](other-guide.md#heading)`, and to a Phylax one
`[text](../d1/wifi.md)` or, for all of them, `[text](../d1/)`.

A code block says where it is typed: ` ```board `, ` ```computer `, ` ```output ` (what comes back) or ` ```file `. The top of
`site/guides.py` lists the pieces a guide can ask for, such as `{{commands:files}}` and `{{status:desk}}`. When a part
has run on a real board, change its status line and `site/docs/limits.md`.

**After a release**, with the RPCortex and rpcortex-studio repositories beside this one:

```
python3 site/commands.py         # the commands of the newest tags, into site/data/commands.json
python3 site/test_guides.py      # what no longer matches
python3 site/build.py
python3 site/shared_guides.py    # the copy on phylaxlabs.app
```

The Studio version named under the Studio guides is in `site/data/guides.json` ("applies").
`site/guide_pictures.py` takes the pictures in `img/docs/`.

**Old addresses.** `docs/v2` and `PackageDev` were single long pages. `moved` in `guides.json` sends each of their headings to
its new place, and the build checks that the place exists. `docs?v=v1.0.0` and the like still open the old versions.

**Addresses.** The guides here are at `docs/<name>`, their first page at `docs/rpcortex/`, and the Phylax ones at `docs/d1/` and `docs/d2/`.
`docs/#use` and the like, from when `docs/` was the first page of the RPCortex guides, still go to the right place.

`site/md.py` comes from phylaxlabs.app; carry a fix in one over to the other.

## Guides on both sites

phylaxlabs.app and rpc.phylaxlabs.app show the same guides, each in its own look. Every guide has one home, where it is edited:
Phylax D1 and D2 in phylax-site, RPCortex in RPCortex-site. The other site has a copy in `site/shared/` and `img/shared/`.
**Never edit those two folders**: the next copy replaces them.

After changing a guide here, or its place in the menu, with the other repository beside this one:

```
python3 site/build.py                    # this site
python3 site/shared_guides.py            # copy these guides to the other site, and rebuild it
python3 site/shared_guides.py --check    # is anything out of date, in either direction? (exit 1 if so)
```

Another place for the other repository goes at the end: `python3 site/shared_guides.py ../some/phylax-site`. Commit both
repositories, and publish this one first: the copies name the pages here as their originals. `build.py` prints a line when it
finds the other site's copy out of date.

The copy is finished HTML, one file per guide, with the menu as JSON beside it. That way a site builds from its own repository
alone and does not need the other one's building blocks (command cards, wiring tables), and a change is easy to read in a
diff. Addresses in it are written `guide:d1/wifi`, `site:` or `pic:`, and `site/shared_guides.py` turns them into links that stay
on the site being read. That file also makes the menu, the pages, the front page and the search index of all sections.
It and `js/docs.js` are the same in both repositories, and the check says when they differ. The styles of the pieces are in
`css/docs.css` and in `phylax.css` there: a new kind of piece needs its style in both.

A copied page has the original as its canonical address and is not in this site's sitemap. The front page of the guides
(`docs/`) is `front` in `site/data/guides.json`. The FCC notice of the D2 section is copied with it, and the build stops
if a D2 guide or the front page lacks it.

## Carried pages

The web installer, the updater and the package browser (`install`, `update`, `packages`) and the
long-form pages (documentation bodies, release notes for v1 and earlier, the package guides, privacy)
were carried over from the previous site. Their markup and scripts are unchanged, so the class names
and element ids in `site/pages/install.html`, `update.html`, `packages.html` and in `js/installer.js`,
`js/update.js`, `js/packages.js` and `js/serial-device.js` must stay as they are. `css/legacy.css` maps
their old styles onto the shared design system; retire a section of it when its page is rebuilt.

Links inside carried content are written the old way (`packages`, `docs?v=v1.0.0#x`). The generator
rewrites them so they work from any folder.

Hardware pages cannot be tested without a device: the installer and updater use Web Serial, and the
package browser reads a board's installed packages. After changing any of them, try them against a real board.

## The browser installer (v2)

`flash.html` flashes a Pico from the browser: it downloads the `.uf2` from the OS repository
(`raw.githubusercontent.com`, which allows cross-origin downloads; GitHub release downloads do not),
checks it against the SHA-256 in `releases.json`, and writes it through the boot ROM's PICOBOOT
interface over WebUSB (`js/picoboot.js`). A running board can be restarted into BOOTSEL from the
page with a 1200-baud serial touch. It is optional: the drag-and-drop install on the Get page always works.

`python3 site/test_picoboot.py` runs the protocol against a mock of the boot ROM in headless Chromium
(it needs Playwright) and flashes the real images if the OS repository is checked out beside this one.
**It has not been run against a real board.** The first run on hardware is the test that matters; see the
DEVICE-UNCONFIRMED notes at the top of `js/picoboot.js` for what is most likely to need a change.

## The browser tool (v2 and later)

`tool.html` is the page for the RPCortex tool: a terminal, a file manager, a command runner, a package
installer and device details for v2 boards, over Web Serial, speaking the link protocol (`LINK.md` in the OS
repository). The tool itself is `web/` in the rpcortex-studio repository. It is copied, not written, here:

```
tools/sync-studio.sh                    # from ../rpcortex-studio, beside this repository
tools/sync-studio.sh path/to/rpcortex-studio
python3 site/build.py && python3 site/build.py --check
git add studio && git commit -m "Tool: <what changed>"
```

The script replaces `studio/` whole (tests, notes and version-control files left out) and writes
`studio/SOURCE.json` with the commit it came from. Nothing in `studio/` is edited by hand. `js/tool.js`
reads that file: while it names no commit (the placeholder) the page says the tool is not here yet and what
to use instead; once it does, the page links to `studio/` and shows the commit. `--check` also checks the
links in `studio/index.html`.

For v2, installing a package goes through the tool: the v2 cards on the Packages page link to it. The v1
installer, updater and package installs are unchanged.

## Why release images are committed to the OS repository

A browser can only download a file cross-origin if the host sends `Access-Control-Allow-Origin`.
`raw.githubusercontent.com`, GitHub Pages and jsDelivr do; GitHub release downloads redirect to a host that
does not. So the images the update channel and the browser installer read stay in the OS repository's
`releases/` folder, and the web installer's `.rpc` archives stay on this site.

## Things that must not move

- **`releases/`** holds the v1 over-the-air manifest (`latest.json`), the version pickers and the
  `.rpc` archives that v1 devices download. v1 devices fetch these URLs; do not rename or rebuild them.
- **The four file filters** (`js/installer.js`, `js/update.js` here; `Core/rpc_install.py`,
  `Core/rpc_stub.py` in the v1 OS repository) must agree. Change one, change all four.
- **Existing public URLs** (`/get`, `/install`, `/update`, `/packages`, `/roadmap`, `/release-vela2`,
  `/docs?v=v1.0.0`, `/docs/v2`, `/PackageDev`) keep working.

## Statements that must follow the products

- What is current: the home page copy, the Get page's v1 card, `data/legacy.json`.
- The privacy page describes v1 (for example how Wi-Fi passwords are stored). v2 seals them.
