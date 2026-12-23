#!/usr/bin/env python3
"""Take the command list out of a released RPCortex, for the guides.

    python3 site/commands.py --source ../RPCortex-v2 --studio ../rpcortex-studio
    python3 site/commands.py ... --check       say what would change, write nothing

It reads the newest release tag of each repository (or --tag, --studio-tag), never a working tree,
so the guides cannot describe something nobody can install yet. What it writes, site/data/commands.json,
is committed: building the site needs neither repository. Run it after every release, then
`python3 site/test_guides.py`, which holds every command a guide shows against this list.

What it takes:
  os/shell/help_db.inc         each command's forms, explanation, examples and topic (what `help` prints)
  os/shell/*.cpp               each command's one-line help, and who may run it
  os/shell/help.cpp            the topics and their order
  os/apps/*/                   the commands packages add
  rpctool/cli.py               the subcommands of `rpc`
"""

import argparse
import ast
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data", "commands.json")
STR = r'"(?:[^"\\]|\\.)*"'


def git(repo, *args):
    return subprocess.run(["git", "-C", repo] + list(args), check=True, capture_output=True, text=True).stdout


def newest_tag(repo, pattern):
    return git(repo, "tag", "--list", pattern, "--sort=-creatordate").split("\n")[0]


def strings(code):
    """The C string literals of one argument, joined as the compiler joins them."""
    return "".join(ast.literal_eval(s) for s in re.findall(STR, code))


def split_args(body):
    """A macro's arguments, split at the commas outside its strings."""
    out, cur, i = [], "", 0
    for m in re.finditer(STR + r"|,|[^\",]+", body):
        if m.group(0) == ",":
            out.append(cur)
            cur = ""
        else:
            cur += m.group(0)
    return out + [cur]


def records(text):
    text = re.sub(r"(?m)^\s*//.*$", "", text)
    for m in re.finditer(r"\bH\(((?:%s|[^\"()])*)\)" % STR, text):
        name, topic, _, usage, about, eg, see = [strings(a) for a in split_args(m.group(1))]
        yield {"name": name, "topic": topic, "about": about,
               "usage": [u.split("\t") for u in usage.split("\n") if u],
               "examples": [e.split("\t") for e in eg.split("\n") if e], "see": see.split()}


def registrations(repo, tag):
    """name -> (one-line help, level, has forms of its own) from where each command registers."""
    out = {}
    files = [f for f in git(repo, "ls-tree", "-r", "--name-only", tag, "os/shell", "os/core/sysapps.cpp").split("\n") if f.endswith(".cpp")]
    # a stand-in for a feature an image leaves out (*_off.cpp) says "not in this image"; the real one wins
    for f in sorted(files, key=lambda f: f.endswith("_off.cpp")):
        text = git(repo, "show", "%s:%s" % (tag, f))
        for m in re.finditer(r"\{\s*(%s)\s*,\s*((?:%s\s*)+),([^{};]*)" % (STR, STR), text):
            name, rest = strings(m.group(1)), m.group(3)
            if f.endswith("sysapps.cpp"):                 # {"top", "top", "one-line help", LEVEL...}: the package's name is in between
                m2 = re.match(r"\s*(%s)" % STR, m.group(3))
                if not m2:
                    continue
                out[name] = (strings(m2.group(1)), "admin" if "LEVEL_ADMIN" in rest else "user", False)
                continue
            if not re.fullmatch(r"[a-z0-9_-]+", name) or name in out:
                continue
            level = "sudo" if "LEVEL_SYSTEM" in rest else "admin" if "LEVEL_ADMIN" in rest else "user"
            out[name] = (strings(m.group(2)), level, "FORMS_" in rest)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--source", default=os.path.join(HERE, "..", "..", "RPCortex-v2"), help="a checkout of the RPCortex repository")
    ap.add_argument("--studio", default=os.path.join(HERE, "..", "..", "rpcortex-studio"), help="a checkout of rpcortex-studio")
    ap.add_argument("--tag", help="the release to read (default: the newest)")
    ap.add_argument("--studio-tag")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    tag = a.tag or newest_tag(a.source, "v2.*")
    stag = a.studio_tag or newest_tag(a.studio, "v*")

    helpc = git(a.source, "show", tag + ":os/shell/help.cpp")
    topics = [[m.group(1), strings(m.group(2)), strings(m.group(3))]
              for m in re.finditer(r"\{'(\w)',\s*(%s),\s*(%s)," % (STR, STR), helpc)]
    reg = registrations(a.source, tag)
    cmds, missing = [], []
    for r in records(git(a.source, "show", tag + ":os/shell/help_db.inc")):
        if r["name"] not in reg:
            missing.append(r["name"])
        r["help"], r["who"], r["forms"] = reg.get(r["name"], ("", "user", False))
        cmds.append(r)
    apps = {}
    for f in git(a.source, "ls-tree", "-r", "--name-only", tag, "os/apps").split("\n"):
        if f.endswith(".cpp"):
            for n in re.findall(r'rpc_register_command\(\s*"([\w-]+)"', git(a.source, "show", "%s:%s" % (tag, f))):
                apps.setdefault(f.split("/")[2], []).append(n)
    cli = git(a.studio, "show", stag + ":rpctool/cli.py")
    rpc = sorted(set(re.findall(r'\badd\(\s*"([a-z]+)"', cli)))
    data = {"release": tag, "studio": stag, "topics": topics, "commands": cmds, "packages": apps, "rpc": rpc}
    text = json.dumps(data, indent=1, ensure_ascii=False) + "\n"
    print("%s: %d commands in %d topics, %d packages; Studio %s: %d subcommands" % (tag, len(cmds), len(topics), len(apps), stag, len(rpc)))
    if missing:
        print("no registration found for: " + " ".join(missing))
    old = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
    if a.check:
        print("up to date" if old == text else "site/data/commands.json is out of date")
        sys.exit(old != text)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(text)


if __name__ == "__main__":
    main()
