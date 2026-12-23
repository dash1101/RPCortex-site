"""The guides: site/docs/*.md in the order of site/data/guides.json, rendered to docs/*.html.

Same reader's path, menu, search and page tools as the guides on phylaxlabs.app, in this site's look.
site/md.py and js/docs.js come from phylax-site (js/docs.js there has another example in "Nothing found").

A guide can ask for a piece by name, on a line of its own:

    {{commands:files}}           the commands of one topic, from site/data/commands.json
    {{status:desk}}              the "has this run on a board?" line; {{status:desk|own words}} for other words
    {{image:studio|A caption}}   img/docs/studio.webp with a caption

A code block says where its lines are typed: ```board, ```computer, ```output (what comes back),
```file (what a file holds). Every command in the first two is held against commands.json by test_guides.py.
"""

import html
import json
import os
import re

import md

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(HERE, "docs")

STATUS = {
    "board": ("ok", "Works on a real board", "It has run on a board with this release."),
    "desk": ("wait", "Not tried with a real part yet", "The software is written and tested on a computer. It has not been tried with the real part wired up yet."),
}
LABEL = {"board": "On the board", "computer": "On your computer", "output": "What you see", "file": "In a file"}


def load(name):
    with open(os.path.join(HERE, "data", name), encoding="utf-8") as f:
        return json.load(f)


def esc(s):
    return html.escape(s, quote=False)


def plain(markup):
    """The words of a piece of HTML, for the search index."""
    markup = re.sub(r"<(script|style|svg)\b.*?</\1>", " ", markup, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", markup))).strip()


# ---- the pieces ---------------------------------------------------------------

def status(arg):
    kind, _, own = arg.partition("|")
    tone, head, text = STATUS[kind]
    return ('<div class="g-status" data-tone="%s"><i aria-hidden="true"></i><div><strong>%s</strong><span>%s</span></div></div>'
            % (tone, head, esc(own or text)))


def image(arg):
    name, _, cap = arg.partition("|")
    path = os.path.join(ROOT, "img", "docs", name + ".webp")
    if not os.path.exists(path):
        raise SystemExit("no picture img/docs/%s.webp" % name)
    with open(path, "rb") as f:
        b = f.read(30)
    if b[12:16] == b"VP8 ":
        w, h = (int.from_bytes(b[i:i + 2], "little") & 0x3FFF for i in (26, 28))
    elif b[12:16] == b"VP8L":
        n = int.from_bytes(b[21:25], "little")
        w, h = (n & 0x3FFF) + 1, ((n >> 14) & 0x3FFF) + 1
    else:
        w, h = (int.from_bytes(b[i:i + 3], "little") + 1 for i in (24, 27))
    return ('<figure class="g-pic"><img src="../img/docs/%s.webp" width="%d" height="%d" alt="%s" loading="lazy" decoding="async"><figcaption>%s</figcaption></figure>'
            % (name, w, h, html.escape(cap, quote=True), esc(cap)))


def commands(topic):
    data = load("commands.json")
    ids = {t[1]: t[0] for t in data["topics"]}
    out = ""
    for c in [c for c in data["commands"] if c["topic"] == ids[topic]]:
        who = {"user": "", "admin": '<span class="g-who">admin</span>', "sudo": '<span class="g-who">sudo</span>'}[c["who"]]
        if c["forms"]:
            # which forms these are is on the "What needs sudo" page, from the same rules
            who += '<a class="g-who" href="needs-sudo.html">%s</a>' % ("admin to set" if c["name"] in ("date", "ntp") else "some need sudo")
        rows = ""
        for u in c["usage"] or [[c["name"]]]:
            rows += "<li><code>%s</code>%s</li>" % (esc(u[0]), " <span>%s</span>" % esc(u[1]) if len(u) > 1 else "")
        eg = "".join("<li><code>%s</code>%s</li>" % (esc(e[0]), " <span>%s</span>" % esc(e[1]) if len(e) > 1 else "") for e in c["examples"])
        first = (c["help"][:1].upper() + c["help"][1:]).rstrip(".") + "."
        out += ('<section class="g-cmd"><h3 id="%s"><code>%s</code>%s</h3><p>%s</p><ul>%s</ul>%s%s</section>'
                % (c["name"], c["name"], who, esc(re.sub(r"\s+", " ", first)), rows,
                   "<p>%s</p>" % esc(c["about"]) if c["about"] else "",
                   '<p class="g-eg">For example</p><ul>%s</ul>' % eg if eg else ""))
    return out


PARTS = {"status": status, "image": image, "commands": commands}


def expand(text):
    def one(m):
        name, _, arg = m.group(1).partition(":")
        if name not in PARTS:
            raise SystemExit("a guide asks for {{%s}}, which does not exist" % m.group(1))
        return PARTS[name](arg)
    return re.sub(r"(?m)^\{\{([^{}]+)\}\}$", one, text)


def link_map(url):
    """other-guide.md, or other-guide.md#heading, as the address of the page made from it."""
    return re.sub(r"^([\w.-]+)\.md(?=#|$)", r"\1.html", url)


# ---- the pages ----------------------------------------------------------------

SEARCH = ('<div class="g-search" data-index="search.json%s" data-try="wifi or sudo" hidden><label class="vh" for="g-q">Search the guides</label>'
          '<input id="g-q" type="search" placeholder="Search the guides" autocomplete="off" spellcheck="false" role="combobox" aria-expanded="false" aria-controls="g-hits" aria-autocomplete="list">'
          '<kbd aria-hidden="true">/</kbd><div id="g-hits" role="listbox" aria-label="Search results" hidden></div><p class="vh" role="status"></p></div>')


class Guides:
    def __init__(self):
        self.cfg = cfg = load("guides.json")
        self.release = load("commands.json")["release"]
        have = {f[:-3] for f in os.listdir(SRC) if f.endswith(".md")}
        self.order = [p for g in cfg["groups"] for p in g["pages"]]
        named = [p["id"] for p in self.order]
        if set(named) != have or len(named) != len(set(named)):
            raise SystemExit("site/data/guides.json and site/docs/*.md do not match: %s"
                             % ", ".join(sorted(set(named) ^ have) or ["a page is listed twice"]))
        for g in cfg["groups"]:
            for p in g["pages"]:
                with open(os.path.join(SRC, p["id"] + ".md"), encoding="utf-8") as f:
                    src = f.read()
                if re.search("[\u2013\u2014]", src):
                    raise SystemExit("site/docs/%s.md has a long dash in it" % p["id"])
                p["html"], p["title"] = md.convert(expand(src.replace("{release}", self.release)), link_map)
                p["html"] = re.sub(r'<pre data-l="(\w+)">', self.pre, p["html"])
                p["group"] = g
        self.v = ""                         # ?v=<hash of search.json>, once build.py has written it

    @staticmethod
    def pre(m):
        if m.group(1) not in LABEL:
            return "<pre>"
        return '<pre data-l="%s"><span class="g-l">%s</span>' % (m.group(1), LABEL[m.group(1)])

    def menu(self, active):
        out = '<a class="g-home" href="./"%s>All guides</a>' % (' aria-current="page"' if active == "index" else "")
        for g in self.cfg["groups"]:
            out += '<h2>%s</h2><ul>' % g["title"]
            for p in g["pages"]:
                out += '<li><a href="%s.html"%s>%s</a></li>' % (p["id"], ' aria-current="page"' if p["id"] == active else "", p["nav"])
            out += "</ul>"
        # open in the page, so the menu is there without script; the line after it folds it on a phone
        return ('<div class="g-side">%s<details class="g-menu" open><summary>Menu</summary><nav aria-label="Guides">%s</nav></details>'
                '<script>if(matchMedia("(max-width:900px)").matches)document.currentScript.previousElementSibling.open=false</script></div>'
                % (SEARCH % self.v, out))

    def page(self, i):
        order, p = self.order, self.order[i]
        g = p["group"]
        heads = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', p["html"], re.S)
        toc = ""
        if len(heads) >= 3:
            toc = ('<nav class="g-toc" aria-labelledby="toc-h"><h2 id="toc-h">On this page</h2><ul>%s</ul></nav>'
                   % "".join('<li><a href="#%s">%s</a></li>' % (h, re.sub(r"</?a[^>]*>", "", t)) for h, t in heads))
        head, _, rest = p["html"].partition("</h1>")
        around = ""
        for cls, word, j in (("prev", "Previous", i - 1), ("next", "Next", i + 1)):
            if 0 <= j < len(order):
                around += ('<a class="g-%s" href="%s.html" rel="%s"><small>%s</small>%s</a>'
                           % (cls, order[j]["id"], cls, word, order[j]["nav"]))
        applies = p.get("applies", g.get("applies", self.cfg["applies"])).replace("{release}", self.release)
        return ('<main id="main"><div class="wrap guide%s">%s<article class="g-body prose"><p class="g-crumb"><a href="./">Guides</a> <span aria-hidden="true">/</span> %s</p>'
                '%s</h1>%s%s%s<nav class="g-around" aria-label="Previous and next guide">%s</nav></article></div></main>'
                % (" has-toc" if toc else "", self.menu(p["id"]), g["title"], head, toc, rest,
                   '<p class="g-applies">%s</p>' % applies if applies else "", around))

    def home(self):
        cfg = self.cfg
        steps = "".join('<li><a href="%s.html"><strong>%s</strong><span>%s</span></a></li>' % (s["id"], s["title"], s["text"]) for s in cfg["path"])
        groups = ""
        for g in cfg["groups"]:
            items = "".join('<li><a href="%s.html">%s</a><span>%s</span></li>' % (p["id"], p["nav"], p["desc"]) for p in g["pages"])
            groups += '<section><h2 id="%s">%s</h2><p>%s</p><ul class="g-list">%s</ul></section>' % (g["id"], g["title"], g["text"], items)
        return ('<main id="main"><div class="wrap guide">%s<div class="g-body g-front"><h1>%s</h1><p class="lede">%s</p>'
                '<h2 class="vh">Start here, step by step</h2><ol class="g-path">%s</ol><div class="g-groups">%s</div></div></div></main>'
                % (self.menu("index"), cfg["heading"], cfg["lede"], steps, groups))

    def search_index(self):
        """docs/search.json: every guide, cut at its headings. The search box reads it in the page; nothing is sent anywhere."""
        out = []
        for g in self.cfg["groups"]:
            for p in g["pages"]:
                body = re.sub(r'<span class="g-l">.*?</span>', "", p["html"].partition("</h1>")[2])
                parts = re.split(r'<h[23] id="([^"]+)">(.*?)</h[23]>', body, flags=re.S)
                secs = [["", "", plain(parts[0])]]
                for i in range(1, len(parts), 3):
                    secs.append([parts[i], plain(re.sub(r'<(span|a) class="g-who".*?</\1>', "", parts[i + 1])), plain(parts[i + 2])])
                out.append({"u": p["id"], "t": plain(p["title"]), "n": plain(p["nav"]), "g": g["title"], "d": plain(p["desc"]),
                            "k": (p.get("words", "") + " " + g.get("words", "")).strip(), "s": secs})
        return json.dumps(out, ensure_ascii=False, separators=(",", ":"))

    # ---- old addresses ----------------------------------------------------------
    def moved(self, old):
        """The script of an old long page: each of its headings forwards to where that part is now."""
        m = self.cfg["moved"][old]
        return m[""], json.dumps(m, separators=(",", ":"))

    def moved_problems(self, ids):
        """ids: page id -> the ids in it. Every place an old heading forwards to has to exist."""
        out = []
        for old, m in self.cfg["moved"].items():
            for frag, to in m.items():
                page, _, h = to.partition("#")
                if page and page + ".html" not in ids or h and h not in ids.get(page + ".html", ()):
                    out.append("guides.json: %s#%s forwards to %s, which does not exist" % (old, frag, to))
        return out
