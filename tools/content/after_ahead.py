#!/usr/bin/env python3
"""Writes game/data/after/ahead.json: what every script of the evenings after the story shows and plays, so that it can be loaded while the
screen is black (scripts/core/ahead.gd says why). It reads the names out of the scripts themselves; MORE holds what they put together from
pieces, or take from the data. Run it after a script has got a new sound or picture:  python3 tools/content/after_ahead.py
HOT=1 before a suite of after_* (game/tests/hot.gd) shows what still comes too late."""
import glob, json, os, re

GAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "game")
A = GAME + "/scripts/after/"

def table(path, key=None):
    d = json.load(open(GAME + path))
    return set(d.get(key, d) if key else d)

SFX = {os.path.basename(f)[:-4] for f in glob.glob(GAME + "/assets/audio/sfx/*.ogg")}
THINGS = table("/assets/bg2/_things/things.json")
FX = table("/assets/fx2/fx.json")
WEAPONS = table("/assets/weapons2/weapons.json", "weapons")
HATS = table("/assets/sprites/hats/hats.json")
core = open(GAME + "/scripts/core/fx.gd").read()
FX_NAMES = dict(re.findall(r'"(\w+)": "(\w+)"', core[core.index("V2_NAME"):core.index("static func")]))
FIGHT = set(re.findall(r'"(\w+:\w+)"', open(GAME + "/scripts/core/ahead.gd").read().split("const FIGHT")[1].split("]")[0]))

# files whose names are needed by all pieces of one kind, and who has them
TOGETHER = {"calls": ["calls", "call_lamp"], "line": ["line", "line_bag", "line_doors", "line_manners", "line_things", "line_records"]}
PIECES = r"(call_(carry|chase|clear|dark|duel|hat|haul|paint|shutter|walk)|hat_..|odd_\w+|stop_\w+|platform_\w+|line_platform|boss_\w+|bigtop|bt_\w+)$"
LEAVE_OUT = {"odd_things", "bt_show"}
# words that are a thing's name by accident, and what is only seen in a scene of its own
NOT = {"thing:more", "thing:load", "thing:company", "thing:table", "thing:tuna", "thing:broom", "thing:hatbox", "thing:cloth"}
BURGER = ["hat:burger" + x for x in ["", "_1", "_2", "_3", "_bun", "_lettuce", "_patty"]]
SLEEPERS = ["thing:sleeper_" + x for x in ["caps", "case", "mouse", "mouth", "news"]]
MORE = {
    "calls": ["sfx:chain_rise", "sfx:desk_bell", "fx:scrap_paper"],
    "call_dark": ["sfx:neon_buzz_loop"], "call_duel": ["weapon:chain"],
    "call_shutter": ["sfx:bolt_drop", "sfx:splash", "sfx:tuna_slap"],
    "call_chase": ["weapon:tire", "weapon:trunk", "sfx:crate_fall"],
    "call_haul": ["sfx:creak"],
    "call_carry": ["sfx:splash", "sfx:surf"],
    "call_walk": ["sfx:surf", "sfx:splash"],
    "hat_oq": BURGER, "hat_bw": ["sfx:tuna_slap"], "hat_up": ["weapon:cloche"], "hat_cm": ["weapon:fish"],
    "odd_hopscotch": ["icon:w_umbrella"], "odd_ida": ["icon:w_shovel"], "odd_nothing": ["thing:cat_walk"], "odd_harold": ["face:tess"],
    "line": ["thing:paper_scrap", "hat:sailor", "sfx:clack", "sfx:gong_soft", "pickup:cash_stack"],
    "stop_phone": ["face:tess"] + ["icon:disc_" + c for c in "abcdefijklmnopqrstuw"], "stop_tea": ["face:finch"],
    "stop_lastcall": SLEEPERS, "stop_hush": SLEEPERS, "stop_tide": ["thing:pier_stone"],
    "stop_gate": ["who:townb", "who:townc", "who:townd"],
    "stop_mail": ["thing:mail_sack", "icon:mailbag", "icon:mk_letter"],
    "stop_dark": ["foe:insp_weapon"], "stop_trunks": ["foe:insp_thrower"],
    "platform_sx_sea": ["who:insp_heavy_free"],
    "boss_porter": ["foe:insp_thrower", "face:boggs", "sfx:boss_intro"], "boss_arthur": ["foe:insp_brawler", "foe:insp_flanker", "foe:insp_blocker"], "boss_signals": ["foe:insp_brawler", "foe:insp_flanker"],
    "bigtop": ["weapon:tuna", "fx:scrap_paper", "fx:target_shadow", "sfx:crate_fall", "sfx:ui_move"], "bt_open": ["pickup:cash_stack", "prop:barrel"],
    "bt_applause": ["thing:peanuts", "thing:coin_hat"],
    "bt_birdie": ["weapon:barrel"], "bt_duke": ["weapon:bottle"], "bt_pikes": ["thing:tuna", "weapon:fish", "weapon:crate"],
    "bt_rules": ["weapon:barrel"],
}

def names(file):
    """What a script names in so many words, without its comments."""
    found = set()
    for line in open(A + file + ".gd"):
        line = re.sub(r"(^|\s)#.*", "", line.rstrip("\n"))
        heard = re.search("sfx|sound|SOUND", line)
        for w in re.findall(r'"([a-z_0-9]+)"', line):
            if w in SFX and heard:
                found.add("sfx:" + w)
            elif w in THINGS:
                found.add("thing:" + w)
            if w in WEAPONS and "weapon" in line:
                found.add("weapon:" + w)
            if w in HATS and "hat" in line.lower():
                found.add("hat:" + w)
            if "spawn_fx" in line or "make_strip" in line or "debris" in line:
                w = FX_NAMES.get(w, w)
                if w in FX:
                    found.add("fx:" + w)
    return found - NOT

def lists():
    res = {}
    for f in sorted(os.listdir(A)):
        n = f[:-3]
        if f.endswith(".gd") and re.match(PIECES, n) and n not in LEAVE_OUT:
            res[n] = names(n)
    for k, files in TOGETHER.items():
        res[k] = set().union(*[names(n) for n in files])
    for k, more in MORE.items():
        res[k] = res.get(k, set()) | set(more)
    for k in list(res):
        res[k] -= FIGHT
        if re.match("call_", k):
            res[k] -= res["calls"]
        if re.match("stop_|platform_", k):
            res[k] -= res["line"]
    return {k: sorted(v) for k, v in sorted(res.items()) if v}

if __name__ == "__main__":
    out = ['{', ' "_about": "Written by tools/content/after_ahead.py: what each script of the evenings after the story shows and plays, loaded behind the curtain (scripts/core/ahead.gd).",']
    out += [" %s: %s," % (json.dumps(k), json.dumps(v)) for k, v in lists().items()]
    out[-1] = out[-1][:-1]
    open(GAME + "/data/after/ahead.json", "w").write("\n".join(out + ["}", ""]))
