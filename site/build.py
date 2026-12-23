#!/usr/bin/env python3
"""Build rpc.phylaxlabs.app from its sources.

    python3 site/build.py                  write the site into the repository root
    python3 site/build.py --out DIR        write a complete copy into DIR (for a preview)
    python3 site/build.py --status "text"  show a status bar line, whatever site.json says
    python3 site/build.py --check          build into a scratch folder and only check links

SOURCES
-------
  site/pages/*.html     one page each: a front-matter block, then the body
  site/docs/*.md        the guides (RPCortex v2), rendered to docs/*.html by site/guides.py and site/shared_guides.py
  site/shared/          the Phylax D1 and D2 guides, copied from phylaxlabs.app by site/shared_guides.py
  site/data/guides.json the guides' groups, order, names and descriptions, and where the headings of
                        the old long pages have gone
  site/data/commands.json  the commands of the newest release, written by site/commands.py
  site/docs/*.html      one long body per older version (a contents list and an article)
  site/data/site.json   the nav, the footer, the status bar and where release data is read from
  site/data/docs.json   which older versions have such a page, and their order
  site/data/*.json      the roadmap and the older releases
  ds/                   the shared design system (a copy; see ds/README.md)

Releases are NOT built in. The Get page, the Releases page, the home page and the release
bar read releases.json and boards.json from the OS repository in the browser, so a release
reaches the site the moment its commit is pushed. See site/README.md.

The generated .html files are committed beside the sources, because GitHub Pages serves
the repository as it is. Edit the sources and rebuild, never the output. A build fails on a
broken link, a missing anchor or a placeholder left unfilled.
"""

import argparse
import hashlib
import html
import json
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import guides  # noqa: E402
import shared_guides  # noqa: E402

SIBLING = os.path.join("..", "phylax-site")         # where the other site's repository usually is, from this one
ASSETS = ("ds", "js", "css", "img", "data", "releases", "studio", "vela-tool", "sim", "logo.svg", "favicon.svg", "CNAME", ".nojekyll")


def load(name):
    with open(os.path.join(HERE, "data", name), encoding="utf-8") as f:
        return json.load(f)


def front_matter(text):
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        raise SystemExit("a page has no front matter")
    meta = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip()
    return meta, m.group(2)


def rel_root(path, absolute=False):
    if absolute:
        return "/"
    depth = path.count("/")
    return "../" * depth if depth else "./"


def resolve(href, root):
    if re.match(r"^(https?:|mailto:|#|/)", href):
        return href
    return root + href


def doc_slugs():
    return {d["version"]: d["slug"] for d in load("docs.json") if d.get("version")}


def fix_href(href, root):
    """A link from carried content, written for the old flat site, as it must be written from `root`.

    The old pages used extensionless links (`packages`, `docs?v=v1.0.0#x`) that GitHub Pages
    resolved from the site root. Written out in full, they work from any folder."""
    if re.match(r"^(https?:|mailto:|tel:|#|/|\?|data:|javascript:)", href) or not href:
        return href
    h = href
    while h.startswith("../"):
        h = h[3:]
    h = re.sub(r"^\./", "", h)
    m = re.match(r"^([^?#]*)(.*)$", h)
    path, tail = m.group(1), m.group(2)
    if not path:
        return href
    q = re.match(r"^\?v=([^&#]+)(.*)$", tail)
    if path == "docs" and q and q.group(1) in doc_slugs():
        return "%sdocs/%s%s" % (root, doc_slugs()[q.group(1)], q.group(2))
    # Pages are linked without ".html": GitHub Pages serves /tool from tool.html, and
    # the address people see and share is the short one. The files keep the extension.
    return root + page_url(path) + tail if page_url(path) or root else "./" + tail


# Pages whose short name is also a folder: GitHub Pages answers /releases with the
# releases/ folder (it holds the v1 update files), not releases.html. These are
# linked as the folder and written into it as index.html too.
COLLIDE = {"releases.html": "releases/", "docs.html": "docs/"}


def page_url(path):
    """A page's file name as it is linked: tool.html is "tool", index.html is "",
    releases.html is "releases/". Leading ../ and ./ are kept."""
    lead, sp = re.match(r"^(/|(?:\.\./|\./)*)(.*)$", path).groups()
    if sp in COLLIDE:
        return lead + COLLIDE[sp]
    if sp == "index.html" or sp.endswith("/index.html"):
        return lead + sp[: -len("index.html")]
    if sp.endswith(".html"):
        return lead + sp[: -len(".html")]
    return path


def short_links(text):
    """Every local link to a page, without ".html" (see page_url)."""
    def one(m):
        url = m.group(1)
        if re.match(r"^(https?:|mailto:|tel:|#|data:|javascript:|//)", url):
            return m.group(0)
        path, tail = re.match(r"^([^?#]*)(.*)$", url).groups()
        if not path.endswith(".html"):
            return m.group(0)
        short = page_url(path)
        return 'href="%s%s"' % (short or "./", tail)
    return re.sub(r'href="([^"]*)"', one, text)


def file_version(rel):
    """?v=<a hash of the file>, so a browser that kept an old copy under the same name fetches the new one."""
    with open(os.path.join(ROOT, rel), "rb") as f:
        return "?v=" + hashlib.sha1(f.read()).hexdigest()[:10]


# The theme switch, shared with the other site: the script that picks the theme before the first paint, written into
# every page's <head> ahead of the stylesheets, and the button in the nav (ds/theme-head.js, ds/theme.html).
def theme_head():
    with open(os.path.join(ROOT, "ds", "theme-head.js"), encoding="utf-8") as f:
        code = re.sub(r"^/\*.*?\*/\s*", "", f.read(), flags=re.S)
    return "<script>%s</script>" % re.sub(r"\n\s*", "\n", re.sub(r"\s+// .*", "", code)).strip()


def theme_button():
    with open(os.path.join(ROOT, "ds", "theme.html"), encoding="utf-8") as f:
        return f.read().strip()


def fix_links(body, root):
    return re.sub(r'\b(href|src)="([^"]*)"', lambda m: '%s="%s"' % (m.group(1), fix_href(m.group(2), root)), body)


def home_sections():
    """The guides that are edited here, for site/shared_guides.py."""
    return [guides.section(load("site.json")["url"])]


def guide_pages():
    return shared_guides.Pages(load("site.json")["name"], load("guides.json")["front"], home_sections() + shared_guides.copied(),
                               {guides.ID: guides.AT}, file_version)


class Site:
    def __init__(self, status_override=None, releases_base=None):
        self.site = load("site.json")
        self.docs_cfg = load("docs.json")
        if releases_base:
            self.site["releases_base"] = releases_base
        self.noindex = set()
        self.elsewhere = set()
        self.social = ""
        if status_override is not None:
            self.site["status"] = {"text": status_override, "tone": "warn"}

    # ---- chrome -----------------------------------------------------------
    def brand(self, root, key):
        """The brand in the nav: the product's own wordmark where it has one, else mark and name. The footer
        uses the one-letter mark alone, because the wordmark is already in the header."""
        img = self.site.get(key)
        if img:
            # the letters are white, so a light ground has its own file, beside it with "-dark" in the name
            light = re.sub(r"\.png$", "-dark.png", img)
            return ('<img class="wordmark on-dark-only" src="%s%s" alt="%s"><img class="wordmark on-light-only" src="%s%s" alt="%s" loading="lazy">'
                    % (root, img, self.site["name"], root, light, self.site["name"]))
        return '<img src="%slogo.svg" alt="">%s' % (root, self.site["name"])

    def statusbars(self, root):
        out = ""
        s = self.site.get("status") or {}
        if s.get("text"):
            link = ""
            if s.get("link"):
                link = ' <a href="%s">%s</a>' % (resolve(s["link"], root), s.get("link_text", "More"))
            out += '<div class="statusbar" data-tone="%s">%s%s</div>' % (s.get("tone", "warn"), s["text"], link)
        if self.site.get("release_bar"):
            out += '<div class="statusbar" id="relbar" data-tone="ok" hidden></div>'
        return out

    def nav(self, active, root):
        links = ""
        for n in self.site["nav"]:
            cur = ' aria-current="page"' if n.get("key") and n["key"] == active else ""
            links += '<a href="%s"%s>%s</a>' % (resolve(n["href"], root), cur, n["label"])
        e = self.site["external"]
        links += '<a class="ext" href="%s" target="_blank" rel="noopener">%s</a>' % (e["href"], e["label"])
        return ('<header class="nav"><div class="wrap nav-in">'
                '<a class="brand" href="%s">%s</a>'
                '<button class="nav-toggle" aria-label="Menu" aria-expanded="false" aria-controls="menu"><span></span></button>'
                '<nav id="menu" class="menu" aria-label="Main">%s</nav>%s</div></header>'
                % (root, self.brand(root, "brand_image_sm"), links, theme_button()))

    def moved(self):
        """The notice for visitors the old domain redirected here (?from=novalabs); ds/ds.js shows it."""
        m = self.site.get("moved")
        if not m:
            return ""
        return ('<template id="moved-t"><dialog class="moved" aria-labelledby="moved-h" aria-describedby="moved-p">'
                '<div class="moved-in"><button class="moved-x" type="button" data-close aria-label="Close" autofocus>'
                '<svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path d="M3.5 3.5l9 9m0-9l-9 9" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg></button>'
                '<p class="moved-k"><span class="stripes" aria-hidden="true"><i></i><i></i><i></i></span>%s</p>'
                '<h2 id="moved-h">%s</h2><p id="moved-p">%s</p>'
                '<button class="btn btn-primary moved-ok" type="button" data-close>%s</button>'
                '</div></dialog></template>'
                % (m["kicker"], m["heading"], m["body"], m.get("button", "Got it")))

    def footer(self, root):
        links = ""
        for n in self.site["footer"]:
            ext = ' target="_blank" rel="noopener"' if n["href"].startswith("http") else ""
            links += '<a href="%s"%s>%s</a>' % (resolve(n["href"], root), ext, n["label"])
        return ('<footer class="foot"><div class="wrap foot-in">'
                '<a class="brand" href="%s"><img class="on-dark-only" src="%slogo.svg" alt="%s"><img class="on-light-only" src="%simg/logo-dark.svg" alt="%s" loading="lazy"></a>'
                '<div class="foot-links">%s</div><small>%s</small></div></footer>'
                % (root, root, self.site["name"], root, self.site["name"], links, self.site["copyright"]))

    def page(self, meta, body, root):
        title = meta.get("window_title") or (meta["title"] if meta["title"] == self.site["name"]
                                             else "%s | %s" % (meta["title"], self.site["name"]))
        head_scripts = "".join('<script src="%s"></script>' % s for s in
                               filter(None, [x.strip() for x in meta.get("head_scripts", "").split(",")]))
        scripts = '<script src="%sds/ds.js%s"></script><script src="%sjs/count.js" defer></script>' % (root, file_version("ds/ds.js"), root)
        if self.site.get("release_bar") or meta.get("needs_releases"):
            scripts += '<script src="%sjs/releases.js"></script>' % root
        for s in filter(None, [x.strip() for x in meta.get("scripts", "").split(",")]):
            scripts += '<script src="%s%s%s"></script>' % (root, s, file_version(s) if s == "js/docs.js" else "")
        body = body.replace("<main>", '<main id="main">', 1)
        path = meta.get("path", "")
        url = meta.get("canonical") or self.site["url"] + page_url(path)
        if meta.get("canonical"):                      # a copy: the original is the one for search engines
            self.elsewhere.add(path)
        desc = html.escape(meta.get("description", ""), quote=True)
        ttl = html.escape(title, quote=True)
        social = (
            '<meta name="theme-color" content="#090f1d">'
            '<link rel="canonical" href="%s">'
            '<meta property="og:site_name" content="%s"><meta property="og:type" content="website">'
            '<meta property="og:title" content="%s"><meta property="og:description" content="%s">'
            '<meta property="og:url" content="%s"><meta property="og:image" content="%simg/og.png">'
            '<meta name="twitter:card" content="summary_large_image">'
            % (url, self.site["name"], ttl, desc, url, self.site["url"]))
        if meta.get("noindex"):
            social += '<meta name="robots" content="noindex">'
            self.noindex.add(path)
        self.social = social
        legacy = '<link rel="stylesheet" href="%scss/legacy.css%s">' % (root, file_version("css/legacy.css")) if meta.get("legacy") else ""
        if meta.get("guide"):
            legacy += '<link rel="stylesheet" href="%scss/docs.css%s">' % (root, file_version("css/docs.css"))
        return ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
                '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">'
                '<title>%s</title><meta name="description" content="%s">%s%s'
                '<meta name="releases-base" content="%s">'
                '<link rel="icon" type="image/svg+xml" href="%sfavicon.svg">'
                '<link rel="preload" as="font" type="font/woff2" crossorigin href="%sds/fonts/BricolageGrotesque-latin.woff2">'
                '<link rel="preload" as="font" type="font/woff2" crossorigin href="%sds/fonts/InstrumentSans-latin.woff2">'
                '<link rel="stylesheet" href="%sds/ds.css%s"><link rel="stylesheet" href="%scss/rpc.css%s">%s%s'
                '</head><body><a class="skip" href="#main">Skip to content</a>%s%s%s%s%s%s</body></html>\n'
                % (html.escape(title), html.escape(meta.get("description", ""), quote=True), self.social, theme_head(),
                   html.escape(self.site.get("releases_base", ""), quote=True),
                   root, root, root, root, file_version("ds/ds.css"), root, file_version("css/rpc.css"), legacy, head_scripts,
                   self.statusbars(root), self.nav(meta.get("nav", ""), root), body,
                   self.footer(root), self.moved(), scripts))

    def roadmap(self):
        out = '<div class="road">'
        for e in load("roadmap.json")["entries"]:
            badge = {"done": "b-done", "active": "b-part", "planned": "b-late"}[e["tone"]]
            right = ""
            for b in e["blocks"]:
                if b["type"] == "p":
                    right += "<p>%s</p>" % b["html"]
                elif b["type"] == "label":
                    right += '<div class="tag" style="margin-top:14px">%s</div>' % b["html"]
                elif b["type"] == "note":
                    right += '<p class="progress-note">%s</p>' % b["html"]
                else:
                    right += "<ul>%s</ul>" % "".join('<li%s>%s</li>' % (' class="done"' if i["done"] else "", i["html"])
                                                    for i in b["items"])
            out += ('<article class="road-row"><div><div class="v">%s</div><div class="when"><span class="badge %s">%s</span></div></div>'
                    '<div>%s</div></article>' % (e["ver"], badge, e["status"], right))
        return out + "</div>"

    def fill(self, body, root):
        body = body.replace("{{root}}", root)
        if "{{roadmap}}" in body:
            body = body.replace("{{roadmap}}", fix_links(self.roadmap(), root))
        return body

    # ---- the guides, and the long pages of the older versions ----------------
    def guide_pages(self, write):
        """docs/: the RPCortex guides and the copied Phylax ones, docs/search.json, and the front page."""
        g = guide_pages()
        index = g.search_index()
        write("docs/search.json", index)
        g.index_version = "?v=" + hashlib.sha1(index.encode()).hexdigest()[:10]
        for path, meta, body in g.pages():
            if path == "docs/index.html":
                body = self.old_guide_links() + body
            write(path, self.page(meta, body, rel_root(path)))
        # docs.html only matters where /docs is not the folder: it goes to the folder, with what came after it
        write("docs.html", self.page({"title": g.front["title"], "description": g.front["description"], "nav": "docs", "path": "docs.html", "noindex": "1"},
                                     '<main><section class="wrap page-head"><h1>Guides</h1><p class="lede"><a href="docs/index.html">Open the guides</a></p></section></main>'
                                     '<script>location.replace("docs/"+location.search+location.hash)</script>', "./"))

    def old_guide_links(self):
        """The front page also answers the old addresses /docs?v=v1.0.0 and /docs?v=v2.0.0#a-heading, and /docs/#use from
        when it was the first page of the RPCortex guides."""
        old = {d["version"]: d["slug"] for d in self.docs_cfg}
        groups = [x["id"] for x in load("guides.json")["groups"]]
        return ('<script>(function(){var h=location.hash.slice(1),q=/[?&]v=([^&#]+)/.exec(location.search);'
                'if(!q){if(%s.indexOf(h)>=0)location.replace("rpcortex/#"+h);return}var v=decodeURIComponent(q[1]),o=%s,m=%s;'
                'if(o[v])location.replace(o[v]+location.hash);else if(h&&m[h])location.replace(m[h]);})();</script>'
                % (json.dumps(groups, separators=(",", ":")), json.dumps(old, separators=(",", ":")), guides.moved("docs/v2.html")[1]))

    def docs_pages(self, write):
        """The older versions: one long page each, as they were."""
        cfg = self.docs_cfg
        for d in cfg:
            with open(os.path.join(HERE, "docs", d["source"]), encoding="utf-8") as f:
                src = f.read()
            toc = re.search(r'<nav class="docs-toc">(.*?)</nav>', src, re.S)
            art = re.search(r'<article class="docs-article">(.*)</article>', src, re.S)
            if not art:
                raise SystemExit("%s has no article" % d["source"])
            links = re.findall(r'<a href="(#[^"]+)">(.*?)</a>', toc.group(1), re.S) if toc else []
            nav = '<nav class="docs-nav" aria-label="On this page"><div class="tag">On this page</div>%s</nav>' % "".join(
                '<a href="%s">%s</a>' % (h, t) for h, t in links)
            pills = '<a class="pill" href="rpcortex/index.html">v2 Vela II</a>' + "".join('<a class="pill%s" href="%s">%s%s</a>' % (
                " on" if x["slug"] == d["slug"] else "", x["slug"], x["label"],
                (' <small>%s</small>' % x["tag"]) if x.get("tag") else "") for x in cfg)
            main = ('<main><section class="wrap page-head"><div class="eyebrow"><span class="stripes" aria-hidden="true">'
                    '<i></i><i></i><i></i></span>Older version</div><h1>%s</h1><p class="lede">%s</p>'
                    '<div class="pills" role="navigation" aria-label="Version">%s</div></section>'
                    '<div class="wrap docs">%s<article class="docs-body prose legacy-prose">%s</article></div></main>'
                    % (d["title"], d["hero"], pills, nav, fix_links(art.group(1), "../")))
            meta = {"title": d["title"], "description": d["hero"], "nav": "docs", "legacy": "1", "scripts": "js/spy.js", "path": "docs/%s.html" % d["slug"]}
            write("docs/%s.html" % d["slug"], self.page(meta, main, "../"))


MOVED_PAGE = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>This page moved</title><meta name="robots" content="noindex">'
              '<link rel="canonical" href="%s"><meta http-equiv="refresh" content="0; url=%s"><script>location.replace(%s+location.hash)</script></head>'
              '<body><p>This page moved to <a href="%s">%s</a>.</p></body></html>\n')


def write_moved(site, out_dir):
    """A small page at each old address in site.json's "redirects", sending visitors to the new one."""
    for old, new in site.get("redirects", {}).items():
        url = site["url"] + new
        os.makedirs(os.path.dirname(os.path.join(out_dir, old)) or out_dir, exist_ok=True)
        with open(os.path.join(out_dir, old), "w", encoding="utf-8") as f:
            f.write(MOVED_PAGE % (url, url, json.dumps(url), url, url))


OLD_PAGE = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>This page moved</title><meta name="robots" content="noindex">'
            '<link rel="canonical" href="%s"><script>(function(){var m=%s;location.replace(%s+(m[location.hash.slice(1)]||m[""]))})()</script>'
            '<noscript><meta http-equiv="refresh" content="0; url=%s"></noscript></head>'
            '<body><p>This page moved to <a href="%s">%s</a>.</p></body></html>\n')


def write_old_pages(site, out_dir):
    """The long pages the guides replaced (guides.json, "moved"): every heading forwards to its new place."""
    base = site["url"] + "docs/"
    for old in load("guides.json")["moved"]:
        first, table = guides.moved(old)
        url = base + page_url(first.partition("#")[0]) if first else base
        with open(os.path.join(out_dir, old), "w", encoding="utf-8") as f:
            f.write(OLD_PAGE % (url, table, json.dumps(base), url, url, url))


def build(out_dir, status=None, releases_base=None):
    s = Site(status, releases_base)
    written = []

    def write(rel, text):
        if rel.endswith(".html"):
            text = short_links(text)
        path = os.path.join(out_dir, rel)
        os.makedirs(os.path.dirname(path) or out_dir, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        written.append(rel)

    pdir = os.path.join(HERE, "pages")
    for fn in sorted(os.listdir(pdir)):
        with open(os.path.join(pdir, fn), encoding="utf-8") as f:
            meta, body = front_matter(f.read())
        root = rel_root(meta["path"], bool(meta.get("absolute")))
        body = s.fill(body, root)
        if meta.get("legacy"):
            body = fix_links(body, root)
        write(meta["path"], s.page(meta, body, root))
        if meta["path"] in COLLIDE:
            # the same page again as the folder's index, one level down
            m2 = dict(meta, path=COLLIDE[meta["path"]] + "index.html")
            with open(os.path.join(pdir, fn), encoding="utf-8") as f:
                _, body2 = front_matter(f.read())
            r2 = rel_root(m2["path"], bool(m2.get("absolute")))
            body2 = s.fill(body2, r2)
            if m2.get("legacy"):
                body2 = fix_links(body2, r2)
            write(m2["path"], s.page(m2, body2, r2))
            s.noindex.add(m2["path"])
    s.guide_pages(write)
    s.docs_pages(write)
    write_old_pages(s.site, out_dir)
    # the older-releases data the browser reads: one source (site/data), one published copy
    os.makedirs(os.path.join(out_dir, "data"), exist_ok=True)
    shutil.copy(os.path.join(HERE, "data", "legacy.json"), os.path.join(out_dir, "data", "legacy.json"))
    # the files a crawler asks for
    base = s.site["url"]
    urls = [base + page_url(r) for r in written if r.endswith(".html") and r not in s.noindex | s.elsewhere]
    with open(os.path.join(out_dir, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n'
                % "".join("  <url><loc>%s</loc></url>\n" % u for u in sorted(urls)))
    with open(os.path.join(out_dir, "robots.txt"), "w", encoding="utf-8") as f:
        f.write("User-agent: *\nAllow: /\n\nSitemap: %ssitemap.xml\n" % base)
    write_moved(s.site, out_dir)
    return written



def check(out_dir, written):
    """Every local link and anchor in the generated pages resolves."""
    problems = []
    pages = {}
    for rel in written:
        if rel.endswith(".html"):
            with open(os.path.join(out_dir, rel), encoding="utf-8") as fh:
                pages[rel] = fh.read()
    ids = {p: set(re.findall(r'\bid="([^"]+)"', t)) for p, t in pages.items()}
    problems += guide_pages().notice_problems(pages)
    problems += guides.moved_problems({p[len("docs/"):]: i for p, i in ids.items() if p.startswith("docs/")})
    for old, new in load("site.json").get("redirects", {}).items():
        if new + ".html" not in pages or old in pages:
            problems.append("site.json: the old address %s forwards to %s, which is not a page" % (old, new))
    for p, text in pages.items():
        if "{{" in re.sub(r"<script.*?</script>", "", text, flags=re.S):
            problems.append("%s: an unfilled placeholder: %s" % (p, re.search(r"\{\{[^}]*\}\}", text).group(0)))
        for attr, url in re.findall(r'\b(href|src)="([^"]*)"', text):
            if re.match(r"^(https?:|mailto:|tel:|data:|javascript:)", url) or not url:
                continue
            path, _, frag = url.partition("#")
            path = path.partition("?")[0]
            if path.startswith("/"):
                target = path[1:]
                if not target or target.endswith("/"):
                    target += "index.html"
            else:
                target = p if not path else os.path.normpath(os.path.join(os.path.dirname(p), path))
            full = os.path.join(out_dir, target)
            if os.path.isdir(full):
                target = os.path.join(target, "index.html")
                full = os.path.join(out_dir, target)
            elif not os.path.exists(full) and os.path.exists(full + ".html"):
                target += ".html"                    # an extensionless page link, as GitHub Pages serves it
                full = os.path.join(out_dir, target)
            if not os.path.exists(full):
                problems.append("%s: %s=%s does not exist" % (p, attr, url))
            elif frag and target in ids and frag not in ids[target]:
                problems.append("%s: %s has no #%s" % (p, target, frag))
    return problems


def ds_drift():
    """Warn when ds/ differs from the other site's copy; the two are meant to be identical."""
    mine, theirs = os.path.join(ROOT, "ds"), os.path.join(ROOT, SIBLING, "ds")
    if not os.path.isdir(theirs):
        return []
    out = []
    for dp, _, fs in os.walk(mine):
        for f in fs:
            a = os.path.join(dp, f)
            b = os.path.join(theirs, os.path.relpath(a, mine))
            if not os.path.exists(b) or hashlib.sha256(open(a, "rb").read()).hexdigest() != hashlib.sha256(open(b, "rb").read()).hexdigest():
                out.append(os.path.relpath(a, ROOT))
    return out


def copy_drift():
    """Warn when the other site's copy of these guides is not what is here."""
    other = os.path.join(ROOT, SIBLING)
    if not os.path.isdir(os.path.join(other, "site", "shared")):
        return 0
    return len(shared_guides.stale(home_sections(), other))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", help="write a complete copy here instead of the repository root")
    ap.add_argument("--status", help="status bar text for this build")
    ap.add_argument("--releases-base", help="read releases.json and boards.json from here (a preview with sample data)")
    ap.add_argument("--check", action="store_true", help="build to a scratch folder and only check")
    a = ap.parse_args()

    out = a.out or (tempfile.mkdtemp(prefix="rpcortex-") if a.check else ROOT)
    if out != ROOT:
        os.makedirs(out, exist_ok=True)
        for item in ASSETS:
            src = os.path.join(ROOT, item)
            dst = os.path.join(out, item)
            if os.path.isdir(src):
                shutil.copytree(src, dst, dirs_exist_ok=True)
            elif os.path.exists(src):
                shutil.copy(src, dst)
    for f in ds_drift():
        print("  ~ %s differs from the other site's copy (see ds/README.md)" % f)
    if copy_drift():
        print("  ~ the other site's copy of these guides is out of date: python3 site/shared_guides.py")
    written = build(out, a.status, a.releases_base)
    # the browser tool is copied in by tools/sync-studio.sh, not generated; its links are checked too
    tool = [p for p in ("studio/index.html",) if os.path.exists(os.path.join(out, p))]
    problems = check(out, written + tool)
    for p in problems:
        print("  ! " + p)
    print("%d pages%s" % (len(written), "" if not problems else ", %d problem(s)" % len(problems)))
    if a.check:
        shutil.rmtree(out, ignore_errors=True)
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
