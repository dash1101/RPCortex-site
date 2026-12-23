"""The RPCortex guides: site/docs/*.md in the order of site/data/guides.json. site/shared_guides.py makes the pages
from them, here and on phylaxlabs.app, together with the Phylax D1 and D2 guides copied from there.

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
import shared_guides

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(HERE, "docs")
ID, AT = "rpcortex", "docs/"           # the section, and the folder its pages are in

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
    return ('<figure class="g-pic"><img src="pic:img/docs/%s.webp" width="%d" height="%d" alt="%s" loading="lazy" decoding="async"><figcaption>%s</figcaption></figure>'
            % (name, w, h, html.escape(cap, quote=True), esc(cap)))


def commands(topic):
    data = load("commands.json")
    ids = {t[1]: t[0] for t in data["topics"]}
    out = ""
    for c in [c for c in data["commands"] if c["topic"] == ids[topic]]:
        who = {"user": "", "admin": '<span class="g-who">admin</span>', "sudo": '<span class="g-who">sudo</span>'}[c["who"]]
        if c["forms"]:
            # which forms these are is on the "What needs sudo" page, from the same rules
            who += '<a class="g-who" href="guide:rpcortex/needs-sudo">%s</a>' % ("admin to set" if c["name"] in ("date", "ntp") else "some need sudo")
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


# ---- the section ----------------------------------------------------------------

def pre(m):
    if m.group(1) not in LABEL:
        return "<pre>"
    return '<pre data-l="%s"><span class="g-l">%s</span>' % (m.group(1), LABEL[m.group(1)])


def section(url):
    """The RPCortex section: guides.json, checked against site/docs/*.md, with every page converted. site/shared_guides.py
    makes the pages, and the copy for phylaxlabs.app. `url` is the address of this site."""
    cfg, release = load("guides.json"), load("commands.json")["release"]
    have = {f[:-3] for f in os.listdir(SRC) if f.endswith(".md")}
    named = [p["id"] for g in cfg["groups"] for p in g["pages"]]
    if set(named) != have or len(named) != len(set(named)):
        raise SystemExit("site/data/guides.json and site/docs/*.md do not match: %s"
                         % ", ".join(sorted(set(named) ^ have) or ["a page is listed twice"]))
    for g in cfg["groups"]:
        applies = g.pop("applies", cfg["applies"])
        for p in g["pages"]:
            with open(os.path.join(SRC, p["id"] + ".md"), encoding="utf-8") as f:
                src = f.read()
            if re.search("[\u2013\u2014]", src):
                raise SystemExit("site/docs/%s.md has a long dash in it" % p["id"])
            body, p["title"] = md.convert(expand(src.replace("{release}", release)), shared_guides.link_map(ID, AT))
            p["html"] = re.sub(r'<pre data-l="(\w+)">', pre, body)
            p["applies"] = p.get("applies", applies).replace("{release}", release)
    return dict({k: cfg[k] for k in ("title", "card", "heading", "description", "lede", "path", "groups")}, id=ID, home=url, at=AT)


# ---- old addresses ----------------------------------------------------------------

def moved(old):
    """An old long page: where it has gone, and the same for each of its headings, as script."""
    m = load("guides.json")["moved"][old]
    return m[""], json.dumps(m, separators=(",", ":"))


def moved_problems(ids):
    """ids: page id -> the ids in it. Every place an old heading forwards to has to exist."""
    out = []
    for old, m in load("guides.json")["moved"].items():
        for frag, to in m.items():
            page, _, h = to.partition("#")
            if page and page + ".html" not in ids or h and h not in ids.get(page + ".html", ()):
                out.append("guides.json: %s#%s forwards to %s, which does not exist" % (old, frag, to))
    return out
