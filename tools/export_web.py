#!/usr/bin/env python3
"""Exports the web version in two files (see game/scripts/autoload/packs.gd).

Usage: python3 tools/export_web.py <outdir> [--debug] [--one-file]

index.pck   the game, all sounds and characters, the rooms of the districts in FIRST
later.pck   the pictures of all other rooms, fetched by the game after the title screen
Nothing in the project changes: the export presets and data/web_packs.json are put back afterwards.
"""
import json, os, re, shutil, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
GAME = os.path.join(ROOT, "game")
GODOT = shutil.which("godot") or "godot"
FIRST = ["old_quarter", "canal_market"]
PRESETS = os.path.join(GAME, "export_presets.cfg")
LIST = os.path.join(GAME, "data", "web_packs.json")

def split():
    """Which rooms, folders and shared layers go into the second file."""
    rooms = json.load(open(os.path.join(GAME, "data", "rooms.json")))["rooms"]
    base = os.path.join(GAME, "assets", "bg2")
    later = [r for r, d in rooms.items() if d["district"] not in FIRST and os.path.isdir(os.path.join(base, r))]
    first = [r for r in rooms if r not in later]
    used = lambda rs: set(re.findall(r'"\.\./(_district/[^"]+)"', "".join(
        open(os.path.join(d, f)).read() for r in rs for d, _, fs in os.walk(os.path.join(base, r)) for f in fs if f.endswith(".json"))))
    shared = sorted(used(later) - used(first))
    return later, shared

def godot(*args):
    r = subprocess.run([GODOT, "--headless", *args], cwd=GAME, capture_output=True, text=True, timeout=600)
    if r.returncode != 0:
        print(r.stdout[-2000:], r.stderr[-2000:])
        raise SystemExit("export failed: " + " ".join(args))

def export(out, debug=False, one_file=False):
    out = os.path.abspath(out)
    os.makedirs(out, exist_ok=True)
    kind = "--export-debug" if debug else "--export-release"
    later, shared = ([], []) if one_file else split()
    if not later:
        godot(kind, "Web", os.path.join(out, "index.html"))
        return
    keep = open(PRESETS).read()
    files = []
    for r in later:
        for d, _, fs in os.walk(os.path.join(GAME, "assets", "bg2", r)):
            files += [os.path.relpath(os.path.join(d, f), GAME) for f in fs if f.endswith((".png", ".webp"))]
    files += ["assets/bg2/" + s for s in shared]
    folders = ["assets/bg2/%s/*" % r for r in later]
    web = re.search(r'\[preset\.0\].*?(?=\n\[preset\.1\])', keep, re.S).group(0)
    n = len(re.findall(r'^\[preset\.\d+\]$', keep, re.M))
    pack = web.replace("[preset.0", "[preset.%d" % n).replace('name="Web"', 'name="WebLater"').replace("runnable=true", "runnable=false")
    pack = pack.replace('export_filter="all_resources"', 'export_filter="resources"\nexport_files=PackedStringArray(%s)' % ", ".join('"res://%s"' % f for f in files))
    pack = re.sub(r'(?m)^include_filter=.*$', 'include_filter="%s"' % ", ".join(f + ".json" for f in folders), pack)
    pack = re.sub(r'(?m)^exclude_filter=.*$', 'exclude_filter="tests/*, data/*"', pack)
    main = re.sub(r'(?m)^exclude_filter="(.*)"$', lambda m: 'exclude_filter="%s"' % ", ".join([m.group(1)] + folders + ["assets/bg2/" + s for s in shared]), web)
    try:
        open(PRESETS, "w").write(keep.replace(web, main) + "\n" + pack + "\n")
        godot("--export-pack", "WebLater", os.path.join(out, "later.pck"))
        size = os.path.getsize(os.path.join(out, "later.pck"))
        json.dump({"packs": [{"file": "later.pck", "size": size, "rooms": later}]}, open(LIST, "w"))
        godot(kind, "Web", os.path.join(out, "index.html"))
    finally:
        open(PRESETS, "w").write(keep)
        if os.path.exists(LIST):
            os.remove(LIST)
    for f in ("index.pck", "later.pck"):
        print("%s %.1f MB" % (f, os.path.getsize(os.path.join(out, f)) / 1e6))

if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if not a:
        raise SystemExit(__doc__)
    export(a[0], "--debug" in sys.argv, "--one-file" in sys.argv)
