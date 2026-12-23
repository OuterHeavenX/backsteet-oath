#!/usr/bin/env python3
"""Stand-in pictures for the evenings after the story, so that they can be walked, tested and played before their art is finished.

    python3 tools/content/after/stand_ins.py            makes what is missing (seven rooms, four people of salt, four weapons)
    python3 tools/content/after/stand_ins.py --list     says what is still a stand-in
    python3 tools/content/after/stand_ins.py --clean    removes them all

Rooms are grey boxes with the art book's own words on them (the tables "x, y, What" in docs/after_hours/6_art.md). Everything made
here is noted in game/assets/standins_after.json. A file that real art has replaced is no stand-in any more. Nothing here may be left in a
release: --list must say 0 before a build.
"""
import json
import os
import re
import shutil
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'act4'))
import standins as old            # noqa: E402  (the same tool for Act IV: note, put, font, sha)

A, ROOT = old.A, old.ROOT
old.NOTE = os.path.join(A, 'standins_after.json')
old.MADE = MADE = old.note()
LOOK = {'sx_landing': ((96, 72, 60), (120, 96, 80)), 'sx_bore': ((92, 78, 62), (112, 106, 98)), 'sx_salt': ((214, 206, 212), (226, 220, 226)),
        'sx_canal': ((44, 84, 78), (128, 118, 104)), 'sx_kettle': ((222, 212, 190), (232, 226, 212)), 'sx_sea': ((38, 60, 66), (70, 80, 84)),
        'bw_bigtop': ((170, 80, 66), (217, 164, 92))}
PROPS = {'salt_lady': (30, 52), 'salt_boy': (22, 36), 'salt_gentleman': (28, 54), 'salt_nurse': (26, 50)}
ARMS = {'signal_pole': 'pipe', 'hatbox': 'cake_box', 'cream_pie': 'cloche', 'sausages': 'chain'}
ICONS = {'white_bottle': 'aspirin', 'mailbag': 'courier_bag', 'p_tuna': 'fish', 'p_whistle': 'whistle'}


def places():
    """room -> [(x0, x1, y0, y1, words)] out of the first table below its heading in the art book."""
    t = open(os.path.join(ROOT, 'docs', 'after_hours', '6_art.md')).read()
    out = {}
    for m in re.finditer(r'^### 6\.\d `(\w+)`[^\n]*\n(.*?)(?=^### |^## )', t, flags=re.S | re.M):
        rows = []
        body = re.search(r'^\|x\|y\|What[^\n]*\n((?:\|[^\n]*\n)+)', m.group(2), flags=re.M)
        for r in (body.group(1) if body else '').split('\n'):
            c = [q.strip() for q in r.strip().strip('|').split('|')]
            if r.startswith('|') and len(c) >= 3 and re.match(r'\d', c[0]):
                y = re.match(r'(-?\d+)(?:-(\d+))?', c[1])
                for a, b in re.findall(r'(\d+)(?:-(\d+))?', re.split(r'[^\d ,-]', c[0])[0]):
                    y0 = int(y.group(1)) if y else 100
                    y1 = int(y.group(2)) if y and y.group(2) else max(214, y0 + 14)
                    rows.append((int(a), int(b or int(a) + 26), y0, y1, re.sub(r'[*`]', '', c[2])))
        out[m.group(1)] = rows
    return out


def room(rid, r, rows):
    folder = os.path.join(A, 'bg2', rid)
    if os.path.exists(os.path.join(folder, 'room.json')):
        return
    W, D, foot = r['width'], 2, 214
    wall, floor = LOOK[rid]
    im = Image.new('RGB', (W * D, 416 * D), wall)
    d = ImageDraw.Draw(im)
    Y = lambda y: int((y + 28) * D)
    dark = sum(wall) < 330
    ink = (236, 232, 220) if dark else (14, 12, 18)
    f, big = old.font(8 * D), old.font(15 * D)
    d.rectangle([0, Y(foot), W * D, Y(388)], fill=floor)
    for i, (a, b, y0, y1, words) in enumerate(sorted(rows, key=lambda q: (q[1] - q[0]) * (q[3] - q[2]), reverse=True)):
        c = tuple(int(v * (.80 + .10 * (i % 4))) for v in wall)
        d.rectangle([a * D, Y(max(y0, -20)), b * D, Y(min(y1, 388))], fill=c, outline=ink)
        line, y, wide = '', max(y0, -20) + 2, max(56, b - a) * D
        for w in words.split()[:26]:
            if d.textlength(line + ' ' + w, font=f) > wide - 6 and line:
                d.text((a * D + 4, Y(y)), line, font=f, fill=ink)
                line, y = w, y + 9
            else:
                line = (line + ' ' + w).strip()
        d.text((a * D + 4, Y(y)), line, font=f, fill=ink)
    for x in range(0, W, 80):
        d.line([x * D, Y(foot), x * D, Y(388)], fill=tuple(int(v * .9) for v in floor))
        d.text((x * D + 3, Y(372)), str(x), font=f, fill=(20, 20, 24) if sum(floor) > 330 else (230, 230, 230))
    for dr in r['doors']:
        d.rectangle([(dr['x'] - 17) * D, Y(foot - 56), (dr['x'] + 17) * D, Y(foot)], fill=(40, 34, 40), outline=(250, 220, 120), width=D)
        d.text(((dr['x'] - 15) * D, Y(foot - 54)), dr['id'], font=f, fill=(250, 220, 120))
    d.text((8 * D, Y(4)), '%s   %s   (stand-in)' % (rid, r['name']), font=big, fill=ink)
    im = old.speckle(im).convert('RGB')
    os.makedirs(folder, exist_ok=True)
    files = []
    for i, x in enumerate(range(0, W * D, 1920)):
        n = 'base_%d.webp' % i
        im.crop((x, 0, min(W * D, x + 1920), im.height)).save(os.path.join(folder, n), quality=80)
        MADE['bg2/%s/%s' % (rid, n)] = old.sha(os.path.join(folder, n))
        files.append(n)
    json.dump({'room': rid, 'width': W, 'art': 3, 'density': D, 'standin': True,
               'layers': [{'name': 'base', 'files': files, 'parallax': 1.0, 'x': 0, 'y': -28, 'density': D, 'repeat': False}],
               'fg': [], 'glows': [], 'ambient': [], 'life': []}, open(os.path.join(folder, 'room.json'), 'w'), indent=1)
    MADE['bg2/%s/room.json' % rid] = old.sha(os.path.join(folder, 'room.json'))


def data():
    out = {}
    for n in ('line', 'bigtop'):
        for rid, r in json.load(open(os.path.join(ROOT, 'game', 'data', 'after', n + '.json')))['rooms'].items():
            if 'width' in r:
                out[rid] = r
    return out


def main():
    if '--list' in sys.argv or '--clean' in sys.argv:
        return old.main()
    pl = places()
    for rid, r in data().items():
        room(rid, r, pl.get(rid, []))
    for n, (w, h) in PROPS.items():
        def draw(p, k=1):
            im = Image.new('RGBA', (w * k, h * k), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            d.ellipse([w * k * .28, 0, w * k * .72, h * k * .3], fill=(244, 238, 240, 255), outline=(120, 100, 130, 255), width=k)
            d.rounded_rectangle([w * k * .12, h * k * .27, w * k * .88, h * k - 1], 4 * k, fill=(236, 230, 234, 255), outline=(120, 100, 130, 255), width=k)
            im.save(p)
        old.put('props/%s.png' % n, draw)
        old.put('props2/%s.png' % n, lambda p: draw(p, 3))
        for folder, extra in (('props', {}), ('props2', {'density': 3})):
            q = os.path.join(A, folder, 'props.json')
            t = json.load(open(q))
            if n not in t:
                t[n] = {'anchor': [w // 2, h], 'file': 'res://assets/%s/%s.png' % (folder, n), 'footprint': [w - 4, 10], **extra}
                json.dump(t, open(q, 'w'), indent=1, sort_keys=True)
    wj = os.path.join(A, 'weapons2', 'weapons.json')
    raw = open(wj).read()
    W = json.loads(raw)
    t = W.get('weapons', W)
    for w, src in ARMS.items():
        old.put('weapons2/%s.png' % w, lambda p: shutil.copy(os.path.join(A, 'weapons2', src + '.png'), p))
        old.put('icons2/w_%s.png' % w, lambda p: shutil.copy(next(q for q in (os.path.join(A, 'icons2', 'w_%s.png' % src), os.path.join(A, 'icons', 'w_%s.png' % src)) if os.path.exists(q)), p))
        if w not in t:
            t[w] = dict(t[src], file='res://assets/weapons2/%s.png' % w)
    for w, src in ICONS.items():
        old.put('icons2/%s.png' % w, lambda p: shutil.copy(next(q for q in [os.path.join(A, 'icons2', n + '.png') for n in (src, 'parcel', 'ticket')] if os.path.exists(q)), p))
    json.dump(W, open(wj, 'w'), indent=1)
    json.dump(MADE, open(old.NOTE, 'w'), indent=0, sort_keys=True)
    print('%d stand-in files' % len(MADE))


if __name__ == '__main__':
    main()
