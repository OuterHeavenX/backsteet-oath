#!/usr/bin/env python3
"""What the data of the evenings after the story promises and no script keeps (and the other way round). From the root of the project:

    python3 tools/content/after_promises.py

  silent    something one can look at or press (a look_spot, "talk") that has neither a text nor a scene
  missing   a text, a bubble, a caption that a script asks for by name and the data do not have
  unplayed  a text, a bubble, a caption, a look, a message in data/after that nothing names
  unread    a field in data/after ("own") that no script reads
  unset     a flag that is asked for and set by nobody

EXPLAINED says which of them are meant so, and why. What is left is a fault: the tool ends with 1. That a way exists here does not say
that a player can go it: that is what game/tests/after_ways_tests.gd is for.
"""
import collections, glob, json, os, re, sys

EXPLAINED = {
    "unplayed": {
        "short call dots": "the row of points under a call was drawn instead", "short lamp pick": "the map asks on the button itself",
        "short lamp all": "the scene on the roof says it", "short call others": "the heading over the other lines went when they became cards",
    },
    "unread": {
        "tess_man": "a number of the last evening that is written out in bt_company.gd", "ours_r": "the same",
        "star_tickets": "the lamp of the star pays the three tickets (lamps.json, tickets)", "gap_b": "the second gap of clear is in its waves",
        "cracks": "a carried thing counts its cracks in its picture", "rows2": "the second half of the 6:15 takes its rows from the minutes",
        "sec2": "the crews of a section are written out in line.gd, crew()", "sec5": "the same", "heat4": "the same",
        "usual": "how long a stop takes, for whoever plans one", "counts": "says in words what line_wishes.gd counts",
    },
    "unset": {},
    "missing": {"lines bt_lost_air": "the say() of bt_applause.gd takes it from its own list (own.air)"},
}

H = "game/"


def bare(s):
    """A script without its remarks."""
    out = []
    for line in s.split("\n"):
        quoted, i = False, 0
        while i < len(line):
            if line[i] == "\\" and quoted:
                i += 2
                continue
            if line[i] == '"':
                quoted = not quoted
            if line[i] == "#" and not quoted:
                line = line[:i]
                break
            i += 1
        out.append(line)
    return "\n".join(out)


src = {f: bare(open(f, encoding="utf-8").read()) for f in glob.glob(H + "scripts/**/*.gd", recursive=True)}
code = "\n".join(src.values())
data = {os.path.relpath(f, H + "data"): json.load(open(f, encoding="utf-8")) for f in glob.glob(H + "data/*.json") + glob.glob(H + "data/after/*.json")}
after = {f: d for f, d in data.items() if f.startswith("after/") and "ahead" not in f}
words = set(re.findall(r'"((?:[^"\\\n]|\\.)*)"', code))
props = set(re.findall(r"\.([A-Za-z_]\w*)", code))
made = set()                                    # names that are put together: "ah_off%d", "sx_" + where
for l in words:
    if "%" in l and re.search(r"%0?\d?[sd]", l) and len(re.sub(r"%0?\d?[sd]|\W", "", l)) > 1:
        made.add(re.sub(r"%0?\d?[sd]", ".+", re.escape(l).replace(r"\%", "%")))
for m in re.finditer(r'"([A-Za-z_]\w*[_ ])"\s*\+', code):
    made.add(re.escape(m.group(1)) + ".+")
for m in re.finditer(r'\+\s*(?:str\([^)]*\)\s*\+\s*)?"([_ ]\w+)"', code):
    made.add(".+" + re.escape(m.group(1)))
made = [re.compile(p) for p in made if len(re.sub(r"\.\+|\\", "", p)) >= 4]
said = collections.Counter()


def values(o):
    if isinstance(o, dict):
        for v in o.values():
            values(v)
    elif isinstance(o, list):
        for v in o:
            values(v)
    elif isinstance(o, str):
        for t in re.split(r"[&| ]+", o) if len(o) < 200 else []:
            said[re.split(r"[>=]", t.lstrip("!"))[0]] += 1
        said[o] += 1


for d in data.values():
    values(d)


heads = tuple(w for w in words if w.endswith(" ") and len(w) > 3)


def named(i):
    if i in words or i in props or i in said or any(p.fullmatch(i) for p in made):
        return True
    rest = i.partition(" ")[2]                  # a message "call kind walk" is asked for as short("kind " + kind) by the part that owns "call "
    return bool(rest) and (rest in words or i.startswith(heads) or rest.startswith(heads))


def ids(section):
    res = set()
    for d in data.values():
        if isinstance(d, dict) and isinstance(d.get(section), dict):
            res |= {k.rstrip("<+~") for k in d[section]}
    return res


found = []


def tell(kind, what, where):
    if what not in EXPLAINED.get(kind, {}) and what.split(".")[-1] not in EXPLAINED.get(kind, {}):
        found.append("%-9s %-32s %s" % (kind, what, where))


texts = ids("looks") | ids("lines") | set(data["dialogue.json"]) - {"looks", "lines", "bubbles", "captions", "short", "npc", "encounters"}
for f, d in data.items():                       # silent
    rooms = d.get("rooms", d) if f == "rooms.json" else d.get("rooms", {}) if isinstance(d, dict) else {}
    for room, r in rooms.items():
        for p in (r.get("props", []) + r.get("props+", []) if isinstance(r, dict) else []):
            t = p.get("talk", "")
            for i in [str(x[1]) for x in t] if isinstance(t, list) else [str(t)]:
                if i and i not in texts and "func use_" + i + "(" not in code:
                    tell("silent", i, "%s, x %s, \"%s\"" % (room, p.get("x"), p.get("label", "")))
for kind, rx in [("short", r'\bshort\("([^"%]+)"'), ("bubbles", r'\bbubbles\(\w+, *"([^"%]+)"'), ("bubbles", r"Content\.bubbles\.(\w+)[\[.]"),       # missing
        ("captions", r'\bcaptions\(\w+, *"([^"%]+)"'), ("lines", r'(?:\bsay|_talk|Content\.lines)\((?:room, *)?"([a-z]\w+[a-z0-9])"')]:
    have = ids(kind) | (texts | ids("bubbles") | ids("captions") if kind == "lines" else set())
    for f, s in src.items():
        for i in re.findall(rx, s):
            if i not in have and i not in ("get", "has") and i[-1] not in "_ " and not (kind == "lines" and i + "_1" in have):
                tell("missing", kind + " " + i, f)
for f, d in after.items():                      # unplayed
    for section in ("lines", "bubbles", "captions", "looks", "short"):
        for i in d.get(section, {}):
            if not named(i.rstrip("<+~")):
                tell("unplayed", section + " " + i, f)


def fields(o, path, f):                         # unread
    if isinstance(o, dict):
        rows = [set(v) for v in o.values() if isinstance(v, dict)]
        table = len(rows) > 3 and len(rows) == len(o) and len(set.intersection(*rows)) > 1      # its keys are names, not fields
        for k, v in o.items():
            plain = not table and re.fullmatch(r"[a-z]\w*", k)         # (what begins with _ is a note)
            if plain and k not in words and k not in props and not named(k) and not any(isinstance(x, str) and k == x for x in said):
                tell("unread", path + k, f)
            else:
                fields(v, path + k + ".", f)
    elif isinstance(o, list):
        for v in o:
            fields(v, path, f)


for f, d in after.items():
    fields(d.get("own", {}), "", f)
sets = set(re.findall(r'(?:set_flag|(?<![\w.])flag|_flag)\("([^"%]+)"', code)) | set(re.findall(r'flags\["([^"]+)"\]', code))
putter = [re.compile(re.sub(r"%0?\d?[sd]", ".+", re.escape(x).replace(r"\%", "%"))) for x in re.findall(r'(?:set_flag|(?<![\w.])flag|_flag)\("([^"]*%[^"]*)"', code)]
putter += [re.compile(".+" + x) for x in re.findall(r'(?:set_flag|(?<![\w.])flag)\([^"\n]+\+ *"(\w+)"', code)]
putter += [re.compile(x + ".+") for x in re.findall(r'(?:set_flag|(?<![\w.])flag)\("(\w+)" *\+', code)]
asks = {}
for f, s in src.items():
    for i in re.findall(r'(?:has_flag|(?<![\w.])has)\("([^"%]+)"', s):
        asks[i] = f
for f, d in after.items():
    for t in re.findall(r'(?<![\w:])((?:sx|bt|nc|ah)_\w+)(?= *[&|"])', "\n".join(x for x in [json.dumps(d)] if x)):
        if re.search(r'"[^"]*!' + t + r'\b|(?:if|requires|req|hide_if|due)": "[^"]*\b' + t + r"\b", json.dumps(d)):
            asks.setdefault(t, f)
for i, f in sorted(asks.items()):
    if re.match(r"(sx|bt|nc|ah|lamp|prize)_", i) and i not in sets and i not in said - collections.Counter() and not any(p.fullmatch(i) for p in putter):
        tell("unset", i, f)

print("\n".join(sorted(set(found))) or "every promise in the data has somebody who keeps it (%d of them are explained)" % sum(len(x) for x in EXPLAINED.values()))
sys.exit(1 if found else 0)
