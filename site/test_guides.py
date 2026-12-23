#!/usr/bin/env python3
"""Hold every command the guides show against the released system (site/data/commands.json).

    python3 site/test_guides.py

Reads the ```board and ```computer blocks and the commands in tables and text, and fails on a command the release
does not have, a form it does not list, a missing or needless sudo, and an `rpc` subcommand Studio does not have.
"""

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "data", "commands.json"), encoding="utf-8"))
CMDS = {c["name"]: c for c in D["commands"]}
APPS = {n for v in D["packages"].values() for n in v}
SUBS = {}                      # command -> the first words its forms allow
for c in D["commands"]:
    words = set()
    for u in c["usage"] + c["examples"]:
        for alt in re.split(r"\s\|\s|\n", u[0].replace("[", " ").replace("]", " ")):
            w = alt.replace("sudo ", "").split()
            if w and w[0] == c["name"]:
                w = w[1:]
            for x in (w[0].split("|") if w else []):
                words.add(x)
    SUBS[c["name"]] = words
# commands whose first word after the name is one of a fixed set
FIXED = {"wifi", "net", "network", "radio", "pkg", "update", "features", "driver", "startup", "task", "service", "autonomy", "swap", "sd", "bt",
         "btaudio", "display", "hid", "tips", "power", "pulse", "subghz", "lora", "nfc", "ibutton", "bus", "stock", "ntp"}
EXTRA = {"task": {"start", "stop", "reload", "clear"}, "startup": {"clear", "run"}, "service": {"clear", "start", "status", "list"}, "ntp": {"sync"},
         "bt": {"advertise"}, "btaudio": {"stop", "volume", "disconnect"}, "display": {"off", "on", "contrast", "invert"}, "lora": {"send", "recv"},
         "network": {"status"}, "radio": {"status"}, "subghz": {"tx", "rx"}, "driver": {"info", "remove"}, "stock": {"list"}, "swap": {"off", "test", "auto"}}
# what needs sudo, as os/core/perms.cpp has it and `sudo -l` prints it
SUDO = {"pkg": {"install", "remove", "upgrade"}, "update": {"install", "from-file"}, "features": {"add", "remove", "cancel"}, "driver": {"install", "remove", "use"},
        "startup": {"add", "remove", "clear", "run"}, "task": {"add", "remove", "clear", "start", "stop", "reload"},
        "service": {"add", "remove", "clear", "start"}, "network": {"off", "on"}, "swap": {"on", "off"}, "autonomy": {"on", "off"},
        "usermod": None, "rmuser": None, "regreset": None, "factoryreset": None, "failboot": None, "memfrag": None, "unalias": None}


def needs(words):
    c = words[0]
    if c not in SUDO:
        if c == "alias":
            return any("=" in w for w in words)
        if c == "ssh":
            return words[1:2] == ["server"] and words[2:3] and words[2] in ("on", "off", "port", "rekey")
        if c == "bt":
            return words[1:2] == ["link"] and words[2:3] and words[2] in ("on", "off")
        if c == "pkg" or c == "mkacct":
            return "--admin" in words
        return False
    if SUDO[c] is None:
        return len(words) > 1 or c in ("factoryreset",)
    if c == "pkg" and words[1:2] == ["repo"]:
        return len(words) > 2
    if c == "update":
        return words[1:2] and (words[1] in SUDO[c] or words[1:3] in (["rollback", "--now"], ["system", "install"]) or words[1] == "channel" and len(words) > 2)
    if c == "swap" and words[1:2] == ["auto"]:
        return len(words) > 2
    return len(words) > 1 and words[1] in SUDO[c]


def board(line, whole):
    """What is wrong with one line typed at the board, or None. `whole`: the line stands as it is typed."""
    for part in re.split(r"\s(?:\|\|?|&&|;)\s", line):
        w = part.split()
        if not w or w[0].startswith("./") or w[0] in ("a", "b"):
            continue
        sudo = w[0] == "sudo"
        if sudo:
            w = w[1:]
            if not w or w[0].startswith("-"):
                continue
        c = w[0]
        if c not in CMDS and c not in APPS:
            return "no command called %s" % c
        if c in FIXED and len(w) > 1 and not w[1].startswith(("-", "<")) and w[1] not in SUBS[c] | EXTRA.get(c, set()):
            return "%s has no form %s" % (c, w[1])
        if c in CMDS and whole and bool(needs(w)) != sudo and not (sudo and c in ("mkacct", "passwd", "run", "safeboot", "reg", "date")):
            return ("needs sudo" if not sudo else "does not need sudo")
    return None


def main():
    bad, n = [], 0
    src = os.path.join(HERE, "docs")
    for f in sorted(os.listdir(src)):
        if not f.endswith(".md"):
            continue
        text = open(os.path.join(src, f), encoding="utf-8").read()
        for lang, body in re.findall(r"(?ms)^\s*```(board|computer)\n(.*?)^\s*```", text):
            for line in filter(None, (x.strip() for x in body.split("\n"))):
                n += 1
                if lang == "board":
                    # hwkit, tailnet and the like answer for themselves; `up` and `hey` are made on their page
                    why = None if line in ("up", "hey") else board(line, True)
                else:
                    m = re.match(r"(?:RPC_PASSWORD=\S+ )?rpc\s+(?:--(?:port|bridge-allow) \S+ |--no-bridge )?(\S+)", line)
                    why = "rpc has no %s" % m.group(1) if m and m.group(1) not in D["rpc"] else None
                    m = re.search(r'rpc (?:.*? )?exec (?:--timeout \d+ )?"([^"]+)"', line) or re.search(r"ssh .*'([^']+)'", line)
                    if m and not why and m.group(1) != "hi Sam":
                        why = board(m.group(1), True)
                if why:
                    bad.append("%s: %s   (%s)" % (f, line, why))
        for code in re.findall(r"`([^`\n]+)`", re.sub(r"(?ms)^\s*```.*?^\s*```", "", text)):
            w = code.replace("sudo ", "").split()
            if w and (w[0] in FIXED or w[0] == "rpc" and len(w) > 1):
                n += 1
                if w[0] == "rpc":
                    k = [x for i, x in enumerate(w[1:]) if not x.startswith("--") and not (i and w[i] == "--bridge-allow")]
                    why = "rpc has no %s" % k[0] if k and k[0] not in D["rpc"] else None
                else:
                    why = board(code, code.startswith("sudo ") or len(w) > 1 and f not in ("needs-sudo.md",))
                if why:
                    bad.append("%s: `%s`   (%s)" % (f, code, why))
    for b in bad:
        print("  ! " + b)
    print("%d commands in the guides, held against %s and Studio %s%s" % (n, D["release"], D["studio"], "" if not bad else ": %d to look at" % len(bad)))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
