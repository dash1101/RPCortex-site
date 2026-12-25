#!/usr/bin/env python3
"""The guides that phylaxlabs.app and rpc.phylaxlabs.app both show. This file is the same in both repositories.

    python3 site/shared_guides.py [OTHER]            copy this site's guides to the other site and rebuild it
    python3 site/shared_guides.py --check [OTHER]    say what is out of date, both ways; write nothing

OTHER is a checkout of the other site's repository. Without it, the one beside this repository is used
(SIBLING in site/build.py).

Every guide has one home, where it is edited: Phylax D1 and D2 in phylax-site, RPCortex in RPCortex-site. The
other site has a copy, already turned into HTML, so it builds without the first repository and without knowing
its building blocks:

    site/shared/<section>/menu.json      the section's names, groups, order and search words
    site/shared/<section>/<guide>.html   one guide
    img/shared/<section>/                the pictures the guides show

Nothing in there is edited by hand. Addresses in the HTML do not depend on the site:

    guide:d1/wifi#join     a guide, wherever the site being read has it (guide:d1/ is the section's first page)
    site:docs/v1.html      a page only the guide's own site has; a full address in the copy
    pic:img/docs/a.webp    a picture

The rest of the file makes the pages of every section, home or copied, for site/build.py of either site.
"""

import argparse
import html
import json
import os
import posixpath
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
COPIES = ("site/shared", "img/shared")
SAME = ("site/shared_guides.py", "js/docs.js")          # kept identical in both repositories


# ---- small helpers --------------------------------------------------------------

def plain(markup):
    """The words of a piece of HTML, for the search index."""
    markup = re.sub(r"<(script|style|svg)\b.*?</\1>", " ", markup, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", markup))).strip()


def link_map(sec_id, at):
    """For md.convert: guide.md, guide.md#heading, ../d2/guide.md and ../d2/ as guide: addresses, and another page of
    this site (v1.html) as a site: address. `at` is the folder of the section's pages."""
    def one(url):
        m = re.match(r"^(?:\.\./([\w-]+)/)?(?:([\w.-]+)\.md)?(#.*)?$", url)
        if m and (m.group(1) or m.group(2)):
            return "guide:%s/%s%s" % (m.group(1) or sec_id, m.group(2) or "", m.group(3) or "")
        if re.match(r"^[\w.-]+\.html(#|$)", url):
            return "site:" + at + url
        return url
    return one


def guide_list(sec_id, pages):
    return ('<ul class="g-list">%s</ul>'
            % "".join('<li><a href="guide:%s/%s">%s</a><span>%s</span></li>' % (sec_id, p["id"], p["nav"], p["desc"]) for p in pages))


def all_pages(sec):
    return [p for g in sec["groups"] for p in g["pages"]]


def relative(page, target):
    """`target` (a path from the root of the site) as written on `page`."""
    out = posixpath.relpath(target, posixpath.dirname(page) or ".")
    return out + "/" if target.endswith("/") else out


# ---- the copy ---------------------------------------------------------------------

def export(sections, root=ROOT):
    """The files the other site keeps: path -> bytes."""
    out = {}
    for sec in sections:
        base, names = "site/shared/%s/" % sec["id"], {}
        menu = {k: v for k, v in sec.items() if k != "groups"}
        menu["groups"] = [dict(g, pages=[{k: v for k, v in p.items() if k != "html"} for p in g["pages"]]) for g in sec["groups"]]
        out[base + "menu.json"] = (json.dumps(menu, ensure_ascii=False, indent=1) + "\n").encode()
        for p in all_pages(sec):
            out["%s%s.html" % (base, p["id"])] = (p["html"] + "\n").encode()
            for pic in re.findall(r'"pic:([^"]+)"', p["html"]):
                if names.setdefault(os.path.basename(pic), pic) != pic:
                    raise SystemExit("two pictures called %s: %s and %s" % (os.path.basename(pic), names[os.path.basename(pic)], pic))
                with open(os.path.join(root, pic), "rb") as f:
                    out["img/shared/%s/%s" % (sec["id"], os.path.basename(pic))] = f.read()
    return out


def copied(root=ROOT):
    """The sections copied here from the other site."""
    out, base = [], os.path.join(root, "site", "shared")
    for sid in sorted(os.listdir(base)) if os.path.isdir(base) else []:
        with open(os.path.join(base, sid, "menu.json"), encoding="utf-8") as f:
            sec = json.load(f)
        for p in all_pages(sec):
            with open(os.path.join(base, sid, p["id"] + ".html"), encoding="utf-8") as f:
                p["html"] = f.read().rstrip("\n")
        sec["copied"] = True
        out.append(sec)
    return out


def existing(root):
    """The files of the copy in a checkout."""
    return {os.path.relpath(os.path.join(dp, f), root).replace(os.sep, "/")
            for top in COPIES for dp, _, fs in os.walk(os.path.join(root, top)) for f in fs}


def stale(sections, other):
    """What in the copy at `other` is not what this site has now."""
    want, have = export(sections), existing(other)
    out = ["%s is missing" % p for p in sorted(set(want) - have)] + ["%s should not be there" % p for p in sorted(have - set(want))]
    for p in sorted(have & set(want)):
        with open(os.path.join(other, p), "rb") as f:
            if f.read() != want[p]:
                out.append("%s is out of date" % p)
    return out


def send(sections, other):
    want = export(sections)
    for p in existing(other) - set(want):
        os.remove(os.path.join(other, p))
    for p, data in want.items():
        path = os.path.join(other, p)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(data)
    return len(want)


# ---- the pages ----------------------------------------------------------------------

SEARCH = ('<div class="g-search" data-index="%s" data-try="%s" data-in="%s" hidden><label class="vh" for="g-q">Search the guides</label>'
          '<input id="g-q" type="search" placeholder="Search the guides" autocomplete="off" spellcheck="false" role="combobox" aria-expanded="false" aria-controls="g-hits" aria-autocomplete="list">'
          '<kbd aria-hidden="true">/</kbd><div id="g-hits" role="listbox" aria-label="Search results" hidden></div><p class="vh" role="status"></p></div>')


class Pages:
    """The guide pages of one site.

    front       the front page at docs/: title, heading, description, lede, order (of the sections), wide (the section
                with the wide card), try (words for an empty search) and more (other places to go)
    sections    this site's own sections and the copied ones
    at          {section: folder of its pages}, where that is not docs/<section>/
    version     path of a file -> "?v=..." to add to its address, or ""
    """

    def __init__(self, name, front, sections, at=None, version=lambda path: ""):
        by = {s["id"]: s for s in sections}
        if sorted(by) != sorted(front["order"]) or len(by) != len(sections):
            raise SystemExit("the front page of the guides has the sections %s, but there are %s" % (", ".join(front["order"]), ", ".join(sorted(by))))
        self.name, self.front, self.at, self.version = name, front, at or {}, version
        self.sections = [by[i] for i in front["order"]]
        self.index_version = ""

    def folder(self, sec_id):
        return self.at.get(sec_id, "docs/%s/" % sec_id)

    def fill(self, text, page, sec=None):
        """guide:, site: and pic: addresses, as they are written on `page`. `sec` is the section the text comes from."""
        away = sec and sec.get("copied")

        def one(m):
            attr, kind, to = m.groups()
            to, sharp, frag = to.partition("#")
            if kind == "guide":
                sid, _, gid = to.partition("/")
                return '%s="%s%s"' % (attr, relative(page, self.folder(sid) + gid + ".html" if gid else "docs/%s/index.html" % sid), sharp + frag)
            if kind == "site":
                if away:
                    return '%s="%s%s" target="_blank" rel="noopener"' % (attr, sec["home"], re.sub(r"\.html$", "", to) + sharp + frag)
                return '%s="%s%s"' % (attr, relative(page, to), sharp + frag)
            path = "img/shared/%s/%s" % (sec["id"], posixpath.basename(to)) if away else to
            return '%s="%s%s"' % (attr, relative(page, path), self.version(path))
        return re.sub(r'\b(href|src)="(guide|site|pic):([^"]*)"', one, text)

    # ---- the menu at the side
    def side(self, page, sec, inner):
        # open in the page, so the menu is there without script; the line after it folds it on a phone
        return ('<div class="g-side">%s<details class="g-menu" open><summary>Menu</summary><nav aria-label="Guides">%s</nav></details>'
                '<script>if(matchMedia("(max-width:900px)").matches)document.currentScript.previousElementSibling.open=false</script></div>'
                % (SEARCH % (relative(page, "docs/search.json") + self.index_version, html.escape(self.front["try"], quote=True), (sec or self.sections[0])["id"]), inner))

    def menu(self, page, sec, active):
        """A switch between the sections, then the guides of this one."""
        out = '<div class="g-switch">%s</div>' % "".join(
            '<a href="guide:%s/"%s>%s</a>' % (o["id"], ' aria-current="true"' if o is sec else "", o["title"]) for o in self.sections)
        out += '<a class="g-home" href="guide:%s/"%s>All %s guides</a>' % (sec["id"], ' aria-current="page"' if active == "index" else "", sec["title"])
        for g in sec["groups"]:
            out += '<h2>%s</h2><ul>' % g["title"]
            for p in g["pages"]:
                out += '<li><a href="guide:%s/%s"%s>%s</a></li>' % (sec["id"], p["id"], ' aria-current="page"' if p["id"] == active else "", p["nav"])
            out += "</ul>"
        return self.side(page, sec, out)

    def crumb(self, *rest):
        slash = ' <span aria-hidden="true">/</span> '
        return '<p class="g-crumb"><a href="site:docs/index.html">%s</a>%s</p>' % (self.front["title"], "".join(slash + r for r in rest))

    # ---- one guide
    def guide(self, page, sec, order, i, group):
        p = order[i]
        heads = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', p["html"], re.S)
        toc = ""
        if len(heads) >= 3:
            toc = ('<nav class="g-toc" aria-labelledby="toc-h"><h2 id="toc-h">On this page</h2><ul>%s</ul></nav>'
                   % "".join('<li><a href="#%s">%s</a></li>' % (h, re.sub(r"</?a[^>]*>", "", t)) for h, t in heads))
        head, _, rest = p["html"].partition("</h1>")
        around = ""
        for cls, word, j in (("prev", "Previous", i - 1), ("next", "Next", i + 1)):
            if 0 <= j < len(order):
                around += ('<a class="g-%s" href="guide:%s/%s" rel="%s"><small>%s</small>%s</a>'
                           % (cls, sec["id"], order[j]["id"], cls, word, order[j]["nav"]))
        applies = '<p class="g-applies">%s</p>' % p["applies"] if p.get("applies") else ""
        return ('<main id="main"><div class="wrap guide%s">%s<article class="g-body prose">%s%s</h1>%s%s%s'
                '<nav class="g-around" aria-label="Previous and next guide">%s</nav></article></div></main>'
                % (" has-toc" if toc else "", self.menu(page, sec, p["id"]),
                   self.fill(self.crumb('<a href="guide:%s/">%s</a>' % (sec["id"], sec["title"]), group["title"]), page),
                   self.fill(head, page, sec), toc, self.fill(rest, page, sec), applies, around))

    # ---- the first page of a section
    def section(self, page, sec):
        steps = "".join('<li><a href="guide:%s/%s"><strong>%s</strong><span>%s</span></a></li>' % (sec["id"], s["id"], s["title"], s["text"]) for s in sec.get("path", []))
        if steps:
            steps = '<h2 class="vh">Start here, step by step</h2><ol class="g-path">%s</ol>' % steps
        groups = "".join('<section><h2 id="%s">%s</h2><p>%s</p>%s</section>' % (g["id"], g["title"], g["text"], guide_list(sec["id"], g["pages"])) for g in sec["groups"])
        return ('<main id="main"><div class="wrap guide">%s<div class="g-body g-front">%s<h1>%s</h1><p class="lede">%s</p>%s%s<div class="g-groups">%s</div></div></div></main>'
                % (self.menu(page, sec, "index"), self.crumb(sec["title"]), sec["heading"], sec["lede"], sec.get("fcc", ""), steps, groups))

    # ---- the front page
    def home(self, page):
        """One card for each section, with its most useful guides, and the way to everything else."""
        f, cards, menu = self.front, "", ""
        for sec in self.sections:
            top = sec.get("path") or [{"id": p["id"], "title": p["nav"]} for p in all_pages(sec)]
            cards += ('<section class="g-card%s"><h2><a href="guide:%s/">%s</a></h2><p>%s</p><ul>%s</ul><a class="g-all" href="guide:%s/">All %d guides</a>%s</section>'
                      % (" g-wide" if sec["id"] == f.get("wide") else "", sec["id"], sec["title"], sec["card"],
                         "".join('<li><a href="guide:%s/%s">%s</a></li>' % (sec["id"], t["id"], t["title"]) for t in top),
                         sec["id"], len(all_pages(sec)), sec.get("fcc", "")))
            menu += '<li><a href="guide:%s/">%s</a></li>' % (sec["id"], sec["title"])
        more = "".join('<li><a href="%s">%s</a><span>%s</span></li>' % (m["href"], m["title"], m["text"]) for m in f["more"])
        side = ('<a class="g-home" href="site:docs/index.html" aria-current="page">All guides</a><h2>Guides for</h2><ul>%s</ul><h2>More</h2><ul>%s</ul>'
                % (menu, "".join('<li><a href="%s">%s</a></li>' % (m["href"], m["title"]) for m in f["more"])))
        return ('<main id="main"><div class="wrap guide">%s<div class="g-body g-front"><h1>%s</h1><p class="lede">%s</p>'
                '<div class="g-cards">%s</div><section class="g-more"><h2>More</h2><ul class="g-list">%s</ul></section></div></div></main>'
                % (self.side(page, None, side), f["heading"], f["lede"], cards, more))

    # ---- everything, for build.py
    def pages(self):
        """(path, meta, body) of every page. meta["canonical"] is the address of the original of a copied page."""
        def meta(path, title, desc, sec=None, short=""):
            m = {"title": title, "description": desc, "nav": "docs", "guide": "1", "path": path, "scripts": "js/docs.js"}
            if sec and sec.get("copied"):
                m["canonical"] = sec["home"] + short
            return m
        for sec in self.sections:
            path = "docs/%s/index.html" % sec["id"]
            yield path, meta(path, sec["heading"], sec["description"], sec, "docs/%s/" % sec["id"]), self.fill(self.section(path, sec), path)
            order, groups = all_pages(sec), [g for g in sec["groups"] for _ in g["pages"]]
            for i, p in enumerate(order):
                path, title = "%s%s.html" % (self.folder(sec["id"]), p["id"]), plain(p["title"])
                if sec["title"] not in title and sec["title"] != self.name:
                    title += ", " + sec["title"]
                yield (path, meta(path, title, plain(p["desc"]), sec, sec.get("at", "") + p["id"]),
                       self.fill(self.guide(path, sec, order, i, groups[i]), path))
        path = "docs/index.html"
        yield path, meta(path, self.front["title"], self.front["description"]), self.fill(self.home(path), path)

    def search_index(self):
        """docs/search.json: every guide, cut at its headings. The search box reads it in the page; nothing is sent anywhere."""
        out = []
        for sec, g, p in ((sec, g, p) for sec in self.sections for g in sec["groups"] for p in g["pages"]):
            body = re.sub(r'<span class="g-l">.*?</span>', "", p["html"].partition("</h1>")[2])
            parts = re.split(r'<h[23] id="([^"]+)">(.*?)</h[23]>', body, flags=re.S)
            secs = [["", "", plain(parts[0])]]
            for i in range(1, len(parts), 3):
                secs.append([parts[i], plain(re.sub(r'<(span|a) class="g-who".*?</\1>', "", parts[i + 1])), plain(parts[i + 2])])
            out.append({"u": self.folder(sec["id"])[len("docs/"):] + p["id"], "in": sec["id"], "t": plain(p["title"]), "n": plain(p["nav"]),
                        "g": "%s: %s" % (sec["title"], g["title"]), "d": plain(p["desc"]), "k": (p.get("words", "") + " " + g.get("words", "")).strip(), "s": secs})
        return json.dumps(out, ensure_ascii=False, separators=(",", ":"))

    def notice_problems(self, pages):
        """The front page and every page of a section with an FCC notice carry it, word for word. pages: path -> HTML."""
        out = []
        for sec in self.sections:
            if sec.get("fcc"):
                own = ["docs/index.html", "docs/%s/index.html" % sec["id"]] + ["%s%s.html" % (self.folder(sec["id"]), p["id"]) for p in all_pages(sec)]
                out += ["%s: the FCC notice is missing" % p for p in own if sec["fcc"] not in pages.get(p, "")]
        return out


# ---- the command ----------------------------------------------------------------------

def same_problems(other):
    out = []
    for p in SAME:
        try:
            with open(os.path.join(ROOT, p), "rb") as a, open(os.path.join(other, p), "rb") as b:
                if a.read() != b.read():
                    out.append("%s differs between the two sites; copy the newer one over the other" % p)
        except FileNotFoundError:
            out.append("%s is not in both sites" % p)
    return out


def main():
    import build
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("other", nargs="?", default=os.path.join(ROOT, build.SIBLING), help="a checkout of the other site (default: %s)" % build.SIBLING)
    ap.add_argument("--check", action="store_true", help="say what is out of date, both ways, and write nothing")
    ap.add_argument("--one-way", action="store_true", help="with --check: only this site's guides on the other site")
    a = ap.parse_args()
    other = os.path.abspath(a.other)
    if not os.path.exists(os.path.join(other, "site", "build.py")) or other == ROOT:
        raise SystemExit("%s is not a checkout of the other site" % a.other)
    mine, names = build.home_sections(), lambda secs: ", ".join(s["title"] for s in secs)
    if not a.check:
        print("%s: %d files copied" % (names(mine), send(mine, other)))
        for p in same_problems(other):
            print("  ! " + p)
        sys.stdout.flush()
        sys.exit(subprocess.run([sys.executable, os.path.join(other, "site", "build.py")]).returncode)
    bad = stale(mine, other)
    for p in bad:
        print("  ! the other site: " + p)
    print("%s: the copy on the other site is %s" % (names(mine), "out of date (run this without --check, here)" if bad else "up to date"))
    if a.one_way:
        sys.exit(1 if bad else 0)
    sys.stdout.flush()
    back = subprocess.run([sys.executable, os.path.join(other, "site", "shared_guides.py"), "--check", "--one-way", ROOT],
                          capture_output=True, text=True)
    print(back.stdout.replace("  ! the other site: ", "  ! this site: ").replace("the copy on the other site", "the copy on this site")
          .replace("run this without --check, here", "run this without --check, in the other repository").rstrip() or back.stderr.rstrip())
    same = same_problems(other)
    for p in same:
        print("  ! " + p)
    sys.exit(1 if bad or back.returncode or same else 0)


if __name__ == "__main__":
    main()
