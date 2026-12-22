# Phylax design system

The stylesheet, fonts and menu script shared by phylaxlabs.app and rpc.phylaxlabs.app.

| File | What |
|---|---|
| `ds.css` | Tokens, the night-sky background, the nav, type, buttons, panels, tables, steps, release list, docs prose, footer |
| `ds.js` | The mobile menu, and the one-time notice for visitors the old novalabs.app addresses send here with `?from=novalabs` (its wording is each site's `moved` entry in `site/data/site.json`, written into a `<template id="moved-t">` by the build). Nothing else needs script |
| `fonts/` | Bricolage Grotesque, Instrument Sans and JetBrains Mono, latin subset, self-hosted (SIL Open Font License) |

Both sites keep an identical copy of this folder. Fonts are served from the site itself because
the privacy page promises no tracking, and a request to a font host would send every visitor's
address to a third party.

## Changing it

The copy in this repository is the source. After a change here:

1. Copy `ds/` over the other site's `ds/` (`cp -r ds/. ../RPCortex-site/ds/`).
2. Rebuild and look at both sites.
3. Commit both repositories together, with the same message, so the two never drift for long.

A site changes its own look only through its own small stylesheet loaded after `ds.css`
(`phylax.css` here, `rpc.css` there). The accent is the one token a site is expected to re-value:
`--accent`, `--on-accent` and `--accent-hover`.

## Rules

- Dark only. The brand is the night sky.
- One accent per site. Colour that means status (done, partial, next) is separate from it.
- Glass (blur) on the nav bar in `ds.css`. A site may add frosted cards in its own stylesheet
  (phylaxlabs.app does, in `phylax.css`), kept opaque enough that text never loses contrast, with a
  solid fallback where `backdrop-filter` is missing.
- The sky is gradients on `body::before` and `::after`, never extra elements, and it is still under reduced motion.
- The page colour is set on `html` only. A background on `body` paints over the sky (it sits at
  z-index -1), so the stars would show only below the end of the page.
- `body` is a full-height column and `main` grows, so the footer sits at the bottom of a short page.
- A claim on a page is a number read off real hardware, or it says it has not been.
