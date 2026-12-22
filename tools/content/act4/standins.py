#!/usr/bin/env python3
"""Stand-in pictures for Act IV, so that the act can be walked, tested and played before its art is finished.

    python3 tools/content/act4/standins.py            makes what is missing (rooms, people, props, icons, music)
    python3 tools/content/act4/standins.py --list     says what is still a stand-in
    python3 tools/content/act4/standins.py --clean    removes them all
    python3 tools/content/act4/standins.py --exclude  tells git (.git/info/exclude) to leave the present stand-ins alone

Rooms are grey boxes with the plan's own words on them ("What stands there" in docs/ACT_FOUR.md); people are tinted
copies of others. Everything made here is noted in game/assets/standins.json. A file that real art has replaced is no
stand-in any more (its content differs from the note). Nothing here may be left in a release.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
A = os.path.join(ROOT, 'game', 'assets')
NOTE = os.path.join(A, 'standins.json')
FONT = os.path.join(A, 'fonts')


def sha(p):
    return hashlib.sha1(open(p, 'rb').read()).hexdigest()[:12]


def note():
    try:
        return json.load(open(NOTE))
    except OSError:
        return {}


MADE = note()


def mine(rel):
    """True while the file is missing or still the stand-in."""
    p = os.path.join(A, rel)
    return not os.path.exists(p) or MADE.get(rel) == sha(p)


def put(rel, make):
    p = os.path.join(A, rel)
    if os.path.exists(p):
        return
    os.makedirs(os.path.dirname(p), exist_ok=True)
    make(p)
    MADE[rel] = sha(p)


def speckle(im):
    """Faint noise. Without it such a picture has fewer than 256 colours, and Godot's import then takes minutes for each one
    (the lossless packer goes looking for the best palette)."""
    a = np.asarray(im.convert('RGBA')).astype(np.int16).copy()
    n = np.random.default_rng(4).integers(-3, 4, a.shape[:2] + (3,), dtype=np.int16)
    a[..., :3] = np.where(a[..., 3:] > 0, np.clip(a[..., :3] + n, 0, 255), a[..., :3])
    return Image.fromarray(a.astype(np.uint8), 'RGBA')


def tint(src, col, k=.6):
    im = Image.open(src).convert('RGBA')
    r, g, b, a = im.split()
    grey = Image.merge('RGB', (r, g, b)).convert('L')
    flat = Image.merge('RGB', [grey.point(lambda v, c=c: min(255, int(v * c / 150))) for c in col])
    out = Image.blend(Image.merge('RGB', (r, g, b)), flat, k)
    out.putalpha(a)
    return speckle(out)


PEOPLE = {      # id: (copied from, colour, strength)
    **{'desk_' + a: ('grays_' + a, (150, 44, 62), .7) for a in ('brawler', 'flanker', 'blocker', 'heavy', 'weapon', 'thrower')},
    **{'strands_' + a: ('saints_' + a, (226, 206, 160), .6) for a in ('brawler', 'flanker', 'blocker', 'heavy', 'weapon', 'thrower')},
    'birdie': ('otto', (210, 120, 90), .5), 'quill': ('fell', (70, 80, 110), .5), 'twins': ('grays_heavy', (60, 70, 100), .7),
    'tuck': ('rook', (150, 44, 62), .6), 'tess_fair': ('tess', (230, 130, 150), .35), 'ball': ('grays_heavy', (60, 60, 64), .95),
    'georgina': ('mae', (180, 180, 196), .6), 'odette': ('dot', (120, 70, 130), .55), 'pepper': ('kiki', (226, 206, 160), .5),
    'mags': ('dot', (90, 120, 110), .5), 'walter': ('hollis', (80, 80, 120), .5), 'clerk': ('pell', (120, 120, 90), .5),
    'porter': ('grays_flanker', (150, 44, 62), .6),
}
FACES = {'desk': ('grays', (150, 44, 62)), 'strands': ('saints', (226, 206, 160)), 'birdie': ('otto', (210, 120, 90)), 'quill': ('fell', (70, 80, 110)),
         'twins': ('grays', (60, 70, 100)), 'tuck': ('rook', (150, 44, 62)), 'tess_fair': ('tess', (230, 130, 150)), 'georgina': ('mae', (180, 180, 196)),
         'odette': ('dot', (120, 70, 130)), 'pepper': ('kiki', (226, 206, 160)), 'mags': ('dot', (90, 120, 110)), 'walter': ('hollis', (80, 80, 120)),
         'harold': ('lou', (120, 90, 70)), 'tape': ('pip', (150, 150, 120))}
PROPS = {       # id: (width, height, footprint x, footprint y)
    'telescope': (16, 30, 10, 6), 'bottle_bucket': (14, 12, 12, 6), 'breaker_box': (14, 34, 10, 4), 'harold': (34, 60, 26, 10),
    'velvet_bench': (44, 18, 38, 6), 'velvet_rope': (28, 24, 24, 4), 'planter_tall': (26, 40, 24, 8), 'sign_stand': (16, 34, 8, 4),
    'champagne_cart': (28, 32, 16, 8), 'counter_taffy': (164, 36, 160, 14), 'counter_desk': (164, 36, 160, 14), 'lift_piano': (64, 40, 60, 16),
    'shelf_crank': (12, 30, 8, 4), 'shredder': (34, 36, 30, 10), 'horse_12': (36, 48, 30, 10), 'column': (24, 110, 20, 8), 'coffee_urn': (16, 30, 10, 6),
    'look_spot': (2, 2, 0, 0), 'desk_phone': (14, 12, 0, 0), 'phone_receiver': (12, 8, 0, 0), 'desk_bell': (10, 8, 0, 0), 'striker_pad': (24, 6, 0, 0),
    'photo_booth': (40, 62, 0, 0), 'medal_wall': (60, 40, 0, 0), 'photo_wall': (60, 40, 0, 0), 'brass_line': (6, 6, 0, 0), 'lift_button': (10, 12, 0, 0),
    'shelf_missing': (60, 64, 0, 0), 'wall_phone': (12, 20, 0, 0)}
ICONS = {'salt_taffy': 'pretzel', 'lemon_ice': 'milkshake', 'funnel_cake': 'pancakes', 'fried_clams': 'fish_taco', 'strongwoman_stew': 'clam_chowder',
         'staff_soup': 'thermos_soup', 'wedding_cake': 'cherry_pie', 'night_coffee': 'coffee', 'beef_ends': 'meatloaf', 'one_olive': 'coffee'}
ARMS = {'umbrella': 'pipe', 'golf_club': 'pipe', 'mallet': 'shovel', 'cloche': 'tire', 'milk_bottle': 'bottle', 'baseball': 'brick', 'trunk': 'tire',
        'cake_box': 'tire'}
MUSIC = {'boardwalk': 'canal_market', 'fair': 'canal_market', 'uptown': 'neon_mile', 'crane': 'rook', 'walk_me_west': 'ending'}
LOOK = {'boardwalk': ((236, 170, 120), (120, 150, 170), (150, 120, 92)), 'uptown': ((44, 58, 104), (92, 100, 140), (74, 78, 98))}


def places():
    """The tables "What stands there" of the plan: room -> [(x0, x1, words)]."""
    t = open(os.path.join(ROOT, 'docs', 'ACT_FOUR.md')).read()
    out = {}
    for m in re.finditer(r'^#### `(\w+)` [^\n]*\n(.*?)(?=^#### |^### |^## )', t, flags=re.S | re.M):
        rows = []
        for a, b in re.findall(r'^\|([^|\n]+)\|([^\n]*)\|$', m.group(2), flags=re.M):
            n = re.fullmatch(r'\s*(\d+)(?:-(\d+))?\s*', a)
            if n:
                x = int(n.group(1))
                rows.append((x, int(n.group(2) or x + 40), re.sub(r'[*`]', '', b)))
        out[m.group(1)] = rows
    return out


def font(px):
    for n in sorted(os.listdir(FONT)) if os.path.isdir(FONT) else []:
        if n.lower().endswith('.ttf') and 'barlow' in n.lower():
            return ImageFont.truetype(os.path.join(FONT, n), px)
    return ImageFont.load_default()


def room(rid, r, rows):
    folder = os.path.join(A, 'bg2', rid)
    if os.path.exists(os.path.join(folder, 'room.json')):
        return
    W, D = r['width'], 2
    sky, wall, floor = LOOK[r['district']]
    foot = 196 if r['kind'] == 'interior' else 214
    sea = r['district'] == 'boardwalk' and r['kind'] == 'exterior'
    im = Image.new('RGB', (W * D, 416 * D), sky)
    d = ImageDraw.Draw(im)
    Y = lambda y: int((y + 28) * D)
    if sea:
        d.rectangle([0, Y(150), W * D, Y(foot)], fill=(70, 110, 130))
    elif r['kind'] == 'interior' or rid in ('up_lobby', 'up_lift', 'up_archive', 'bw_carousel'):
        d.rectangle([0, 0, W * D, Y(foot)], fill=wall)
    f, big = font(9 * D), font(16 * D)
    for i, (a, b, words) in enumerate(rows):
        c = tuple(int(v * (.82 + .12 * (i % 3))) for v in wall)
        d.rectangle([a * D, Y(96 + 9 * (i % 3)), b * D, Y(foot)], fill=c, outline=(20, 20, 26))
        line, y, wide = '', 100 + 9 * (i % 3), max(70, b - a) * D
        for w in words.split():
            if d.textlength(line + ' ' + w, font=f) > wide - 8 and line:
                d.text((a * D + 4, Y(y)), line, font=f, fill=(12, 12, 18))
                line, y = w, y + 10
            else:
                line = (line + ' ' + w).strip()
        d.text((a * D + 4, Y(y)), line, font=f, fill=(12, 12, 18))
    d.rectangle([0, Y(foot), W * D, Y(388)], fill=floor)
    for x in range(0, W, 80):
        d.line([x * D, Y(foot), x * D, Y(388)], fill=tuple(int(v * .9) for v in floor))
        d.text((x * D + 3, Y(372)), str(x), font=f, fill=(20, 20, 24))
    for dr in r['doors']:
        d.rectangle([(dr['x'] - 17) * D, Y(foot - 56), (dr['x'] + 17) * D, Y(foot)], fill=(40, 34, 40), outline=(250, 220, 120), width=D)
        d.text(((dr['x'] - 15) * D, Y(foot - 54)), dr['id'], font=f, fill=(250, 220, 120))
    d.text((8 * D, Y(4)), '%s   %s   (stand-in)' % (rid, r['name']), font=big, fill=(20, 20, 30))
    os.makedirs(folder, exist_ok=True)
    files = []
    for i, x in enumerate(range(0, W * D, 1920)):
        n = 'base_%d.webp' % i
        im.crop((x, 0, min(W * D, x + 1920), im.height)).save(os.path.join(folder, n), quality=80)
        MADE['bg2/%s/%s' % (rid, n)] = sha(os.path.join(folder, n))
        files.append(n)
    json.dump({'room': rid, 'width': W, 'art': 3, 'density': D, 'standin': True,
               'layers': [{'name': 'base', 'files': files, 'parallax': 1.0, 'x': 0, 'y': -28, 'density': D, 'repeat': False}],
               'fg': [], 'glows': [], 'ambient': [], 'life': []}, open(os.path.join(folder, 'room.json'), 'w'), indent=1)
    MADE['bg2/%s/room.json' % rid] = sha(os.path.join(folder, 'room.json'))


def exclude():
    d = subprocess.run(['git', 'rev-parse', '--git-common-dir'], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    p = os.path.join(ROOT, d, 'info', 'exclude') if not os.path.isabs(d) else os.path.join(d, 'info', 'exclude')
    old = open(p).read() if os.path.exists(p) else ''
    old = re.sub(r'# stand-ins of Act IV.*?# end of stand-ins\n', '', old, flags=re.S)
    rows = []
    for rel in sorted(MADE):
        if os.path.exists(os.path.join(A, rel)) and mine(rel):
            rows += ['/game/assets/' + rel, '/game/assets/' + rel + '.import']
    with open(p, 'w') as f:
        f.write(old + '# stand-ins of Act IV, written by tools/content/act4/standins.py --exclude\n' + '\n'.join(rows + ['/game/assets/standins.json']) + '\n# end of stand-ins\n')
    print('%d stand-ins are left out of git' % (len(rows) // 2))


def main():
    if '--exclude' in sys.argv:
        return exclude()
    if '--list' in sys.argv or '--clean' in sys.argv:
        left = [r for r in sorted(MADE) if os.path.exists(os.path.join(A, r)) and mine(r)]
        print('%d stand-ins left' % len(left))
        for r in left:
            print('  ' + r)
            if '--clean' in sys.argv:
                for q in (r, r + '.import'):
                    if os.path.exists(os.path.join(A, q)):
                        os.remove(os.path.join(A, q))
        if '--clean' in sys.argv and os.path.exists(NOTE):
            os.remove(NOTE)
        sys.exit(1 if left and '--list' in sys.argv else 0)
    rooms = json.load(open(os.path.join(os.path.dirname(__file__), 'data', 'rooms.json')))['rooms']
    pl = places()
    for rid, r in rooms.items():
        room(rid, r, pl.get(rid, []))
    for who, (src, col, k) in PEOPLE.items():
        s = os.path.join(A, 'sprites', 'chars', src)
        put('sprites/chars/%s.png' % who, lambda p: tint(s + '.png', col, k).save(p))

        def meta(p):
            j = json.load(open(s + '.json'))
            j['id'] = who
            json.dump(j, open(p, 'w'))
        put('sprites/chars/%s.json' % who, meta)
    for who, (src, col) in FACES.items():
        s = os.path.join(A, 'portraits2', src + '.png')
        put('portraits2/%s.png' % who, lambda p: tint(s, col).save(p))
    items = json.load(open(os.path.join(os.path.dirname(__file__), 'data', 'items_shops_quests.json')))['items']
    for i, v in items.items():
        src = ICONS.get(i, 'dukes_letter' if v['kind'] == 'key' else 'rosie_mixtape')
        s = next((q for q in (os.path.join(A, 'icons2', src + '.png'), os.path.join(A, 'icons', src + '.png')) if os.path.exists(q)), None)
        put('icons2/%s.png' % v['icon'], lambda p: shutil.copy(s or os.path.join(A, 'icons2', 'coffee.png'), p))
    wj = os.path.join(A, 'weapons2', 'weapons.json')
    W = json.load(open(wj))
    for w, src in ARMS.items():
        put('weapons2/%s.png' % w, lambda p: shutil.copy(os.path.join(A, 'weapons2', src + '.png'), p))
        put('icons2/w_%s.png' % w, lambda p: shutil.copy(next(q for q in (os.path.join(A, 'icons2', 'w_%s.png' % src), os.path.join(A, 'icons', 'w_%s.png' % src)) if os.path.exists(q)), p))
        t = W.get('weapons', W)
        if w not in t and src in t:
            t[w] = dict(t[src], file='res://assets/weapons2/%s.png' % w)
    json.dump(W, open(wj, 'w'), indent=1)
    for m, src in MUSIC.items():
        put('audio/music/%s.ogg' % m, lambda p: shutil.copy(os.path.join(A, 'audio', 'music', src + '.ogg'), p))
    f = font(8)
    for n, (w, h, fx, fy) in PROPS.items():
        def draw(p, k=1):
            im = Image.new('RGBA', (max(2, w * k), max(2, h * k)), (0, 0, 0, 0))
            if n != 'look_spot':
                d = ImageDraw.Draw(im)
                d.rectangle([0, 0, w * k - 1, h * k - 1], fill=(176, 160, 130, 255), outline=(24, 20, 26, 255), width=k)
                if k > 1:
                    d.text((3, 2), n[:9], font=font(8 * k // 2), fill=(20, 16, 20, 255))
            im.save(p)
        put('props/%s.png' % n, draw)
        put('props2/%s.png' % n, lambda p: draw(p, 3))
        for folder, extra in (('props', {}), ('props2', {'density': 3})):
            q = os.path.join(A, folder, 'props.json')
            t = json.load(open(q))
            if n not in t:
                t[n] = {'anchor': [w // 2, h], 'file': 'res://assets/%s/%s.png' % (folder, n), 'footprint': [fx, fy], **extra}
                json.dump(t, open(q, 'w'), indent=1, sort_keys=True)
    json.dump(MADE, open(NOTE, 'w'), indent=0, sort_keys=True)
    print('%d stand-in files' % len(MADE))


if __name__ == '__main__':
    main()
