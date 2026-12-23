# Phylax design system

The stylesheet, fonts and menu script shared by phylaxlabs.app and rpc.phylaxlabs.app.

| File | What |
|---|---|
| `ds.css` | Tokens, the night-sky background, the nav, type, buttons, panels, tables, steps, release list, docs prose, footer |
| `ds.js` | The mobile menu, and the one-time notice for visitors the old novalabs.app addresses send here with `?from=novalabs` (its wording is each site's `moved` entry in `site/data/site.json`, written into a `<template id="moved-t">` by the build). It also works the theme button (the new theme grows out of it), lets parts further down a page rise in, and fetches the next page early. No page needs any of it |
| `theme-head.js` | Picks the theme before the first paint. Each build writes it into the `<head>` of every page, ahead of the stylesheets. `siteTheme.set('dark' \| 'light' \| 'auto')` changes it, and `themechange` fires on `document`. The choice is kept in the browser as `site-theme` |
| `theme.html` | The theme button in the nav and its three choices, written into the header by each build; `ds.js` works it. Hidden without script |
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

- Dark first. The brand is the night sky, and a first visit is dark whatever the device asks for. The light theme is the
  same notebook by day: white cards on cool paper, the stars turned into the dots of the page, each hue deep enough to read.
- Every colour is a token. The dark values are on `:root, .on-dark`, the light ones on `:root[data-theme="light"]`; a site's
  own stylesheet re-values both the same way. A tint takes a channel token, `rgb(var(--hi) / .05)`, never a literal white or
  black. Literal colours are only for things that are dark objects in both themes (a device's body, the pin picture's board).
- `.on-dark` goes on a terminal, a device or a log: it sets the dark tokens again, so what is inside looks the same on a
  light page. `.on-dark-only` and `.on-light-only` go on the two versions of one picture; give both `loading="lazy"` when
  they are large, so the hidden one is not fetched.
- Text is at least 4.5:1 and large text and field borders 3:1 on the light theme's grounds.
- One accent per site. Colour that means status (done, partial, next) is separate from it.
- Glass (blur) on the nav bar in `ds.css`. A site may add frosted cards in its own stylesheet
  (phylaxlabs.app does, in `phylax.css`), kept opaque enough that text never loses contrast, with a
  solid fallback where `backdrop-filter` is missing.
- The sky is gradients on `body::before` and `::after`, never extra elements, and it is still under reduced motion.
- The page colour is set on `html` only. A background on `body` paints over the sky (it sits at
  z-index -1), so the stars would show only below the end of the page.
- `body` is a full-height column and `main` grows, so the footer sits at the bottom of a short page.
- A claim on a page is a number read off real hardware, or it says it has not been.
