#!/usr/bin/env python3
"""Exports the web version in several files (see game/scripts/autoload/packs.gd).

Usage: python3 tools/export_web.py <outdir> [--debug] [--one-file] [--tests]
       python3 tools/export_web.py --list <file.json>      only writes down what would go into which file (for tests/autoplay.gd)
--tests puts game/tests into it, for tools/webtest/scene_test.js (never to be published).

index.pck    the game, the rooms of the districts that are in no other file, their music, everybody who can be met there
later1.pck   the pictures and the music of the next districts, fetched by the game after the title screen, one after the other
later2.pck   ..
later3.pck   Act IV: its rooms, its people, its songs, the photographs of the ending
Nothing in the project changes: the export presets and data/web_packs.json are put back afterwards.
No file may be larger than 100 MB (GitHub refuses it); the export says so.
"""
import fnmatch, hashlib, json, os, re, shutil, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "content"))
import tables  # noqa: E402
GAME = os.path.join(ROOT, "game")
GODOT = shutil.which("godot") or "godot"
PRESETS = os.path.join(GAME, "export_presets.cfg")
LIST = os.path.join(GAME, "data", "web_packs.json")
LIMIT = 100e6
# What comes later. `districts` and `rooms`: whose pictures it holds; `also`: files under game/assets that nobody sees or hears before
# (the campaign bot checks it, see tests/autoplay.gd); `moods`: pictures of rooms that are in another file, which the game can do
# without until this one is there (it shows the main picture instead); `stage`: from this stage on every room needs the file;
# `need`: so it does as soon as this condition holds; `fetch`: it is not worth fetching before this stage.
PACKS = [
    dict(file="later1.pck", districts=["ironworks", "neon_mile"], also=["audio/music/ironworks.ogg", "audio/music/neon_mile.ogg"],
         moods=["cm_*/night"]),
    dict(file="later2.pck", districts=["floodgate", "warehouse", "underline"],
         also=["audio/music/%s.ogg" % m for m in ("floodgate", "warehouse", "underline", "rook")]),
    # The telephone rings in the third act already ("underline"): from then on everybody and everything of the evenings after the ending has
    # to be there. It is fetched some chapters earlier, or the first call would begin with a wait for 70 MB. In New Game+ the hats, the strings
    # of lights and the lamp map are there from the first minute
    dict(file="later3.pck", districts=["boardwalk", "uptown"], stage="a4_west", need="calls_told | act4_done | ng", fetch="neon", also=[
        "audio/music/%s.ogg" % m for m in ("boardwalk", "fair", "uptown", "crane", "walk_me_west", "walk_me_west_piano", "late_piano", "polka")] + [
        "sprites/chars/%s.png" % c for c in ("arthur", "arthur_hat", "crisp", "frank", "georgina_coat", "pair_nico_georgina")] + [
        "portraits2/%s.png" % c for c in ("arthur", "crisp", "frank", "lost", "phone")] + [
        "sprites/chars/%s.png" % c for c in ("desk_*", "strands_*", "ball", "birdie", "clerk", "georgina", "mags", "odette", "pepper",
                                             "porter", "quill", "tess_fair", "pair_nico_tess_fair", "pair_town*", "tuck", "twins", "walter")] + [
        "portraits2/%s.png" % c for c in ("birdie", "desk", "georgina", "harold", "mags", "odette", "pepper", "quill", "strands",
                                          "tape", "tess_fair", "tuck", "twins", "walter")] + ["cards/*.webp", "bg2/_things/*.webp"] + [
        "sprites/chars/nico_hat.png", "sprites/chars/dot_coat.png", "sprites/hats/*.png", "lamps/*.png", "papers/*.webp", "fx2/stars.webp",
        "ui2/lamps.png", "ui2/map_lit.png", "ui2/map_night.png"]),
    # the seven places below the sea and under canvas; nothing outside them asks for anything of this file
    dict(file="later4.pck", rooms=["sx_landing", "sx_bore", "sx_salt", "sx_canal", "sx_kettle", "sx_sea", "bw_bigtop"], districts=["sea_line"], fetch="a4_tower", also=[
        "audio/music/%s.ogg" % m for m in ("line", "timetable", "bigtop", "bigtop_drums")] + [
        "sprites/chars/%s.png" % c for c in ("insp_*", "boggs", "reed", "finch")] + [
        "portraits2/%s.png" % c for c in ("inspector", "boggs", "reed", "finch")]),
]

def early():
    """Painted things that a script outside Act IV and the evenings after it knows by name: a scene of the first three acts may need
    them, so they stay in index.pck."""
    code = "".join(open(os.path.join(d, f)).read() for d, _, fs in os.walk(os.path.join(GAME, "scripts")) if os.path.basename(d) not in ("act4", "after") for f in fs if f.endswith(".gd"))
    things = json.load(open(os.path.join(GAME, "assets", "bg2", "_things", "things.json")))
    return {"bg2/_things/%s.webp" % n for n in things if '"%s"' % n in code}

def split():
    """For every later file: its rooms, all its resources (paths under game/), the folders of its rooms."""
    rooms = tables.rooms()
    base = os.path.join(GAME, "assets", "bg2")
    where = {r: next((i for i, p in enumerate(PACKS) if r in p.get("rooms", [])), next((i for i, p in enumerate(PACKS) if d["district"] in p["districts"]), -1))
             for r, d in rooms.items() if os.path.isdir(os.path.join(base, r))}
    parts = {}                                                   # every folder with pictures of a room, and the file it goes into
    for r, i in where.items():
        for d, _, fs in os.walk(os.path.join(base, r)):
            f = os.path.relpath(d, base)
            parts[f] = next((k for k, p in enumerate(PACKS) if any(fnmatch.fnmatch(f, m) or fnmatch.fnmatch(f, m + "/*") for m in p.get("moods", []))), i)
    pics = lambda k: [f for f, i in sorted(parts.items()) if i == k]
    used = lambda k: set(re.findall(r'"(?:\.\./)+(_district/[^"]+)"', "".join(
        open(os.path.join(base, d, f)).read() for d in pics(k) for f in os.listdir(os.path.join(base, d)) if f.endswith(".json"))))
    seen = used(-1)                                              # shared layers go where they are needed first
    everything = [os.path.relpath(os.path.join(d, f), os.path.join(GAME, "assets")) for d, _, fs in os.walk(os.path.join(GAME, "assets")) for f in fs]
    out, first = [], early()
    for i, p in enumerate(PACKS):
        rs = [r for r, k in where.items() if k == i]
        files = ["assets/bg2/%s/%s" % (d, f) for d in pics(i) for f in sorted(os.listdir(os.path.join(base, d))) if f.endswith((".png", ".webp"))]
        files += ["assets/bg2/" + s for s in sorted(used(i) - seen)]
        seen |= used(i)
        for pat in p["also"]:
            hit = sorted(f for f in everything if fnmatch.fnmatch(f, pat) and not f.endswith(".import"))
            if not hit:
                raise SystemExit("nothing is called " + pat)
            files += ["assets/" + f for f in hit if f not in first]
        own = [d for d in pics(i) if where.get(d.split("/")[0]) != i]
        out.append(dict(file=p["file"], stage=p.get("stage", ""), need=p.get("need", ""), fetch=p.get("fetch", ""), rooms=rs, files=files,
                        folders=["assets/bg2/%s/*" % r for r in rs + own]))
    return out

def godot(*args):
    r = subprocess.run([GODOT, "--headless", *args], cwd=GAME, capture_output=True, text=True, timeout=600)
    if r.returncode != 0:
        print(r.stdout[-2000:], r.stderr[-2000:])
        raise SystemExit("export failed: " + " ".join(args))

def export(out, debug=False, one_file=False, tests=False):
    out = os.path.abspath(out)
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):      # a later file of an export before, perhaps under another name, would be packed with the rest
        if f.startswith("later") and f.endswith(".pck"):
            os.remove(os.path.join(out, f))
    kind = "--export-debug" if debug else "--export-release"
    packs = [] if one_file else split()
    keep = open(PRESETS).read()
    web = re.search(r'\[preset\.0\].*?(?=\n\[preset\.1\])', keep, re.S).group(0)
    if not packs:
        try:
            if tests:
                open(PRESETS, "w").write(keep.replace(web, web.replace('exclude_filter="tests/*, ', 'exclude_filter="')))
            godot(kind, "Web", os.path.join(out, "index.html"))
        finally:
            open(PRESETS, "w").write(keep)
        return
    n = len(re.findall(r'^\[preset\.\d+\]$', keep, re.M))
    extra = []
    for i, p in enumerate(packs):
        x = web.replace("[preset.0", "[preset.%d" % (n + i)).replace('name="Web"', 'name="WebLater%d"' % i).replace("runnable=true", "runnable=false")
        x = x.replace('export_filter="all_resources"', 'export_filter="resources"\nexport_files=PackedStringArray(%s)' % ", ".join('"res://%s"' % f for f in p["files"]))
        x = re.sub(r'(?m)^include_filter=.*$', 'include_filter="%s"' % ", ".join(f + ".json" for f in p["folders"]), x)
        extra.append(re.sub(r'(?m)^exclude_filter=.*$', 'exclude_filter="tests/*, data/*"', x))
    gone = [f for p in packs for f in p["folders"]] + [f for p in packs for f in p["files"] if not any(fnmatch.fnmatch(f, g) for g in p["folders"])]
    main = re.sub(r'(?m)^exclude_filter="(.*)"$', lambda m: 'exclude_filter="%s"' % ", ".join([m.group(1)] + gone), web)
    try:
        open(PRESETS, "w").write(keep.replace(web, main) + "\n" + "\n".join(extra) + "\n")
        rows = []
        for i, p in enumerate(packs):
            f = os.path.join(out, p["file"])
            godot("--export-pack", "WebLater%d" % i, f)
            rows.append(dict(file=p["file"], size=os.path.getsize(f), key=hashlib.md5(open(f, "rb").read()).hexdigest()[:10], rooms=p["rooms"], stage=p["stage"], need=p["need"], fetch=p["fetch"]))
        json.dump({"packs": rows}, open(LIST, "w"))
        godot(kind, "Web", os.path.join(out, "index.html"))
    finally:
        open(PRESETS, "w").write(keep)
        if os.path.exists(LIST):
            os.remove(LIST)
    for f in ["index.pck"] + [p["file"] for p in packs]:
        size = os.path.getsize(os.path.join(out, f))
        print("%s %.1f MB%s" % (f, size / 1e6, "   TOO BIG for GitHub" if size > LIMIT else ""))

if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if not a:
        raise SystemExit(__doc__)
    if "--list" in sys.argv:
        json.dump([{k: p[k] for k in ("file", "stage", "need", "rooms", "files", "folders")} for p in split()], open(a[0], "w"))
        raise SystemExit
    if "--tests" in sys.argv and "--one-file" not in sys.argv:
        raise SystemExit("--tests goes with --one-file")
    export(a[0], "--debug" in sys.argv, "--one-file" in sys.argv, "--tests" in sys.argv)
