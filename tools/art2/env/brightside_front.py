#!/usr/bin/env python3
"""BACKSTREET OATH -- Brightside Grill on Brickrow Lane (side-quest chain "The Diner War"). Deterministic;
Pillow + numpy only.

Brickrow Lane's base art shows the old BELL MART block boarded up (oq.closed_shop). During the Diner War
(docs/SIDE_CHAINS.md) the Brightside Grill chain opens there, then the city shuts it. This renders oq_brickrow
three times: once as rooms.json has it, once with the block drawn as the open Brightside (lit windows, sunburst
neon, awning, GRAND OPENING banner) and once shut (lights off, plywood, the City Health notice on the door). It
crops each to the box where it differs from the base and registers two layers in oq_brickrow/room.json right after
"base" (docs/visual/ASSET_CONTRACT_V2.md section 2):
  brightside_open   "requires": "brightside_open", "unless": "brightside_closed"
  brightside_shut   "requires": "brightside_closed"

gen_env2.py runs this again whenever it regenerates oq_brickrow (that rewrites room.json and clears the PNGs).
Afterwards let Godot import the PNGs and run tools/art2/optimize_textures.py as usual.

Usage: python3 tools/art2/env/brightside_front.py [--preview DIR]
"""
import argparse
import copy
import json
import os
import sys

if os.environ.get('PYTHONHASHSEED') != '0':
    os.environ['PYTHONHASHSEED'] = '0'
    os.execv(sys.executable, [sys.executable] + sys.argv)

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import gen_env2   # noqa: E402
import kit        # noqa: E402
from kit import M, MAJOR, DETAIL, window, door, cornice, parapet, brick_wall, neon_text, painted_text, poster, \
    awning, plywood, stucco, tag   # noqa: E402
from raster import C, mix, shade, rng_of   # noqa: E402
from room import FACADE_BOTTOM as FB, light_pool, sun_rim   # noqa: E402
from common import facade   # noqa: E402

ROOM = 'oq_brickrow'
ROOM_DIR = os.path.join(gen_env2.OUT_BG, ROOM)
D = gen_env2.D
PAD = 2   # texels around the changed box
LAYERS = [('brightside_open', {"requires": "brightside_open", "unless": "brightside_closed"}),
          ('brightside_shut', {"requires": "brightside_closed"})]

RED = '#d8402c'
YELLOW = '#f4c430'
CREAM = '#efe4c8'


def _sunburst(cv, cx, cy, r, lit):
    rays = []
    import math
    for k in range(12):
        a0 = k * math.pi / 6
        rays += [(cx + math.cos(a0) * r, cy + math.sin(a0) * r),
                 (cx + math.cos(a0 + math.pi / 12) * r * 0.62, cy + math.sin(a0 + math.pi / 12) * r * 0.62)]
    cv.fill_poly(rays, C('#ff8a2a' if lit else '#a8603a'), em=1.0 if lit else None)
    cv.ellipse(cx, cy, r * 0.5, r * 0.5, C('#ffd23a' if lit else '#b89040'), ink=C('#6a2a14'), iw=DETAIL,
               em=1.0 if lit else None)
    if lit:
        cv.radial(cx, cy, r * 1.8, r * 1.8, C('#ffb040'), a=0.35, mode='add')


def _bunting(cv, x0, x1, y, sag, rs, torn=False):
    n = int((x1 - x0) / 7)
    pts = []
    for k in range(n + 1):
        t = k / n
        pts.append((x0 + (x1 - x0) * t, y + sag * 4 * t * (1 - t)))
    cv.line(pts, 0.5, C('#2a2230'), a=0.9)
    cols = [C(RED), C(YELLOW), C('#f8f4ea')]
    for k in range(n):
        if torn and k % 3 == 1:
            continue
        (ax, ay), (bx, by) = pts[k], pts[k + 1]
        mx, my = (ax + bx) / 2, (ay + by) / 2
        c = cols[k % 3] if not torn else shade(cols[k % 3], 1.35)
        cv.fill_poly([(ax + 0.6, ay), (bx - 0.6, by), (mx, my + (6 if not torn else 4.5))], c, ink=shade(c, 2.0),
                     iw=0.35)


def _block(R, x0, w, f, shut):
    """The old Bell Mart block after Brightside's corporate makeover: cream cladding, red and yellow everything."""
    cv = R.cv
    rs = rng_of('brightside', 1 if shut else 0)
    top = 54
    # the brick parapet and cornice survive; everything under them is clad in cream panels
    brick_wall(cv, x0, top, w, FB - top, C('#8c4c40'), seed=1401, soot=0.45, accent=0.1)
    stucco(cv, x0 + 2, top + 5, w - 4, FB - top - 5, C(CREAM), seed=2207, soot=0.5 if shut else 0.12, cracks=0,
           peel=False)
    for k in range(1, 4):   # panel seams
        cv.rect(x0 + 2 + k * (w - 4) / 4, top + 5, 0.5, 40, shade(C(CREAM), 1.25), a=0.7)
    cornice(cv, x0, top, w, C('#b8ac98'), h=4.5)
    parapet(cv, x0 - 1, top - 5, w + 2, C('#5a3430'), h=5)
    cv.rect(x0 + 2, top + 6, w - 4, 3, C(YELLOW), ink=shade(C(YELLOW), 2.0), iw=0.4)
    cv.rect(x0 + 2, top + 9, w - 4, 1.2, C(RED))
    sun_rim(R, x0, top - 5, FB - 60, a=0.4)
    # upper floor: new aluminium frames; the regional office is lit while the place is open
    for k in range(4):
        wx = x0 + 18 + k * (w - 36 - 14) / 3
        window(cv, wx, top + 14, 14, 22, lit=(k in (0, 3)) and not shut, seed=k + 2210, frame='#dcdce4',
               life=False)
        if k == 1:
            card = M(C('#f8f4ea'))
            cv.rect(wx + 2, top + 22, 10, 7, card.b, ink=card.i, iw=0.35)   # a NOW HIRING / FOR LEASE card
            cv.rect(wx + 2.5, top + 22.5, 9, 2.2, C('#2a6ab8') if shut else C(RED))
            for j in range(2):
                cv.rect(wx + 3.5, top + 25.6 + j * 1.6, 7 - j * 2, 0.7, C('#2a2230'), a=0.8)
    # GRAND OPENING banner across the upper windows (sagging off one tie once the place is shut)
    bx0, bx1, by = x0 + 36, x0 + w - 36, top + 38
    bm = M(C(RED) if not shut else shade(C(RED), 1.3))
    if not shut:
        cv.rect(bx0, by, bx1 - bx0, 10, bm.b, ink=bm.i, iw=DETAIL)
        cv.rect(bx0, by, bx1 - bx0, 1.0, bm.l, mode='atop')
        painted_text(cv, 'GRAND OPENING!', (bx0 + bx1) / 2, by + 5.3, 7, C('#fff8e0'), tracking=0.8)
        for gx in (bx0 + 2, bx1 - 2):
            cv.ellipse(gx, by + 2, 0.8, 0.8, C('#c8ccd8'))
            cv.line([(gx, by + 2), (gx + (-4 if gx < x0 + w / 2 else 4), by - 3)], 0.4, C('#e8e4dc'))
    else:
        cv.fill_poly([(bx0, by), (bx0 + 60, by + 2), (bx0 + 62, by + 12), (bx0, by + 10)], bm.b, ink=bm.i, iw=DETAIL)
        cv.fill_poly([(bx0 + 60, by + 2), (bx0 + 74, by + 26), (bx0 + 66, by + 30), (bx0 + 56, by + 10)], bm.s,
                     ink=bm.i, iw=DETAIL)
        painted_text(cv, 'GRAND', bx0 + 30, by + 6.5, 6, C('#d8ccb8'), tracking=0.6, fade=0.4, seed=3)
        cv.ellipse(bx0 + 2, by + 2, 0.8, 0.8, C('#c8ccd8'))
    # the sign board: sunburst + BRIGHTSIDE GRILL in neon (dead and missing a letter once shut)
    sy = 100
    sb = M(C(RED) if not shut else shade(C(RED), 1.45))
    cv.rect(x0 + 8, sy, w - 16, 20, sb.b, ink=sb.i, iw=MAJOR)
    cv.rect(x0 + 9.5, sy + 1.5, w - 19, 17, C(YELLOW) if not shut else shade(C(YELLOW), 1.6), a=0.0)
    cv.rect(x0 + 8, sy, w - 16, 1.4, sb.l, mode='atop')
    cv.rect(x0 + 8, sy + 18, w - 16, 2, C(YELLOW) if not shut else shade(C(YELLOW), 1.5))
    _sunburst(cv, x0 + 24, sy + 9.5, 8, not shut)
    _sunburst(cv, x0 + w - 24, sy + 9.5, 8, not shut)
    if not shut:
        neon_text(cv, 'BRIGHTSIDE GRILL', x0 + w / 2, sy + 9.5, 10, C('#ffe060'), tracking=0.7, glow=0.6)
    else:
        painted_text(cv, 'BRIGHTSIDE GRIL', x0 + w / 2 - 3, sy + 9.5, 10, C('#a8946a'), tracking=0.7, fade=0.3,
                     seed=5)
    # the awning, then the storefront
    gy0, gy1 = sy + 24, FB - 4
    cv.rect(x0 + 8, gy0 - 2, w - 16, gy1 - gy0 + 4, C('#3a3036'), ink=C('#1a1220'), iw=MAJOR)
    gtop = awning(cv, x0 + 10, gy0 - 1, w - 20, 7, C(RED) if not shut else shade(C(RED), 1.4),
                  C(YELLOW) if not shut else shade(C(YELLOW), 1.5), stripe=7, seed=2211)
    door_w = 24
    dl = x0 + w / 2 - door_w / 2
    for side, (wx0, wx1) in enumerate(((x0 + 12, dl - 4), (dl + door_w + 4, x0 + w - 12))):
        ww = wx1 - wx0
        wy0, wy1 = gtop + 1, gy1 - 12
        if not shut:
            cv.vgrad(wx0, wy0, ww, wy1 - wy0, [C('#fffaf0'), C('#fff0c8'), C('#f0c888')], em=0.95)
            # menu board along the back wall
            mb = M(C('#2a2230'))
            cv.rect(wx0 + 6, wy0 + 4, ww - 12, 14, mb.b, ink=mb.i, iw=DETAIL)
            for j in range(3):
                for i in range(int((ww - 16) / 18)):
                    cv.rect(wx0 + 8 + i * 18, wy0 + 6.5 + j * 4, 10, 1.2, C(YELLOW), em=1.0, a=0.9)
                    cv.rect(wx0 + 19.5 + i * 18, wy0 + 6.5 + j * 4, 3, 1.2, C('#f8f4ea'), em=1.0, a=0.9)
            # pendant lamps and red booth backs
            for i in range(3):
                px = wx0 + 10 + i * (ww - 20) / 2
                cv.line([(px, wy0), (px, wy0 + 22)], 0.4, C('#2a2230'))
                cv.ellipse(px, wy0 + 24, 3.4, 1.8, C(RED), ink=C('#5a1a10'), iw=0.35)
                cv.radial(px, wy0 + 27, 6, 4, C('#fff0b0'), a=0.5, mode='add')
            for i in range(int(ww / 16)):
                bx = wx0 + 2 + i * 16
                cv.rect(bx, wy1 - 16, 12, 16, C('#c8302a'), ink=C('#5a1410'), iw=0.4)
                cv.rect(bx, wy1 - 16, 12, 1.4, C('#f06a5a'))
                cv.ellipse(bx + 14, wy1 - 9, 3, 1.2, C('#e8e4dc'))   # table top between booths
            # a customer or two, seen from behind
            for i in (0, 2):
                hx_ = wx0 + 12 + i * (ww - 24) / 2 + side * 5
                cv.ellipse(hx_, wy1 - 20, 3, 3.4, C(rs.choice(['#3a2a24', '#c8a060', '#1a1418'])))
                cv.rect(hx_ - 4, wy1 - 17, 8, 4, C(rs.choice(['#4a6aa8', '#6a8a4a', '#a84a6a'])))
            cv.fill_poly([(wx0 + 4, wy0), (wx0 + 14, wy0), (wx0 + 2, wy1), (wx0 - 2 + 2, wy1)], C('#ffffff'), a=0.1)
        else:
            cv.vgrad(wx0, wy0, ww, wy1 - wy0, [C('#3a4258'), C('#262a3c'), C('#1a1c2a')])
            # chairs stacked on tables in the dark
            for i in range(int(ww / 20)):
                tx_ = wx0 + 6 + i * 20
                cv.rect(tx_, wy1 - 12, 12, 1.4, C('#4a4a5a'))
                cv.rect(tx_ + 5.5, wy1 - 11, 1, 11, C('#3a3a48'))
                cv.fill_poly([(tx_ + 1, wy1 - 12), (tx_ + 4, wy1 - 20), (tx_ + 5, wy1 - 20), (tx_ + 2.5, wy1 - 12)],
                             C('#3a3a48'))
            cv.fill_poly([(wx0 + 6, wy0), (wx0 + 18, wy0), (wx0 + 4, wy1), (wx0 - 4 + 4, wy1)], C('#a8b8d8'), a=0.12)
            if side == 1:
                plywood(cv, wx0 + 2, wy0 + 2, ww - 4, wy1 - wy0 - 2, seed=2212)
                tag(cv, wx0 + 8, wy0 + 24, 'BRIGHTSIDE CLOSED', C('#f0ece0'), size=4.2, seed=22, a=0.8)   # chalk
                tag(cv, wx0 + 8, wy0 + 34, 'SPOON OPEN 6AM', C('#f0ece0'), size=4.2, seed=23, a=0.8)
        cv.rect(wx0, wy1, ww, 8, C('#d8402c') if not shut else C('#6a3a34'), ink=C('#1a1220'), iw=DETAIL)
        cv.rect(wx0, wy1, ww, 1, C(YELLOW) if not shut else C('#8a7a50'))
        kit.log(cv, {'type': 'window', 'rect': [round(wx0, 1), round(wy0, 1), round(ww, 1), round(wy1 - wy0, 1)],
                     'lit': not shut, 'kind': 'shop'})
    # the door: lit glass and OPEN 24 HRS, or chained with the City Health notice
    door(cv, dl, gy1 + 4, door_w, gy1 - gtop, C(RED) if not shut else shade(C(RED), 1.5), glass=True,
         lit=not shut, seed=2213, frame='#2a2026', step=False, transom=False)
    if not shut:
        cv.text('OPEN 24 HRS', 'cond', 3.4, dl + door_w / 2, gtop + 18, C('#ff5a4a'), 'mm', em=1.0)
        cv.radial(dl + door_w / 2, gtop + 18, 9, 4, C('#ff4a3a'), a=0.35, mode='add')
        poster(cv, x0 + w - 26, gy0 - 30, 12, 16, seed=2214, kind='sale', tilt=0.8)
        _bunting(cv, x0 + 4, x0 + w - 4, top + 12, 6, rs)
        light_pool(R, x0 + w / 2, FB + 10, w * 0.6, 16, '#fff0c0', a=0.28)
        light_pool(R, x0 + w / 2, FB + 8, 26, 10, '#ffe0a0', a=0.25)
    else:
        nt = M(C('#f8f4ea'))
        cv.rect(dl + 3, gtop + 10, door_w - 6, 15, nt.b, ink=nt.i, iw=0.4)
        cv.text('CLOSED', 'cond', 3.6, dl + door_w / 2, gtop + 13.5, C('#c8302e'), 'mm')
        cv.text('BY ORDER OF', 'cond', 1.9, dl + door_w / 2, gtop + 17.2, C('#2a2230'), 'mm')
        cv.text('CITY HEALTH', 'cond', 2.4, dl + door_w / 2, gtop + 20.5, C('#2a2230'), 'mm')
        cv.ellipse(dl + door_w - 5, gtop + 23, 1.6, 1.6, C('#c8302e'))
        cv.line([(dl - 1, gy1 - 16), (dl + door_w + 1, gy1 - 13)], 0.9, C('#8a8e9a'))
        cv.line([(dl - 1, gy1 - 13), (dl + door_w + 1, gy1 - 16)], 0.9, C('#8a8e9a'))
        cv.rect(dl + door_w / 2 - 2, gy1 - 16, 4, 3, C('#c8a040'), ink=C('#3a2a10'), iw=DETAIL)
        _bunting(cv, x0 + 4, x0 + w - 4, top + 12, 9, rs, torn=True)
        R.light(x0 + w / 2, FB + 10, w * 0.6, 26, '#2a2040', -0.10)


@facade("brightside_open")
def f_brightside_open(R, x0, w, f):
    _block(R, x0, w, f, False)


@facade("brightside_shut")
def f_brightside_shut(R, x0, w, f):
    _block(R, x0, w, f, True)


# gen_env2 copied the facade registry when it was imported
gen_env2.FACADES.update({'brightside_open': f_brightside_open, 'brightside_shut': f_brightside_shut})


def render(rooms, enc, meta, kind):
    rr = copy.deepcopy(rooms)
    if kind:
        for f in rr[ROOM]['facades']:
            if f['kind'] == 'closed_shop':
                f['kind'] = kind
    R, img = gen_env2.build_room(ROOM, rr, enc, meta)
    return np.asarray(img.convert('RGBA')).astype(np.int16)


def register(placed):
    path = os.path.join(ROOM_DIR, 'room.json')
    js = json.load(open(path))
    names = {n for n, _ in LAYERS}
    layers = [L for L in js['layers'] if L.get('name') not in names]
    at = [i for i, L in enumerate(layers) if L.get('name') == 'base'][0] + 1
    new = []
    for (name, cond), (x_tx, y_tx) in zip(LAYERS, placed):
        e = {"name": name, "files": [f'spacer_{x_tx}.png', f'{name}.png'], "parallax": 1.0, "y": y_tx / D,
             "repeat": False}
        e.update(cond)
        new.append(e)
    js['layers'] = layers[:at] + new + layers[at:]
    with open(path, 'w') as f:
        json.dump(js, f, indent=1)
    used = {fn for L in js['layers'] for fn in L.get('files', [])}
    for fn in os.listdir(ROOM_DIR):
        if fn.startswith('spacer_') and fn.endswith('.png') and fn not in used:
            os.remove(os.path.join(ROOM_DIR, fn))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--preview', default='')
    a = ap.parse_args()
    rooms, enc = gen_env2.load()
    meta = json.load(open(gen_env2.V1_PROPS))
    base = render(rooms, enc, meta, None)
    placed, shots = [], []
    for name, cond in LAYERS:
        img = render(rooms, enc, meta, name)
        diff = np.abs(base - img).max(axis=2) > 2
        ys, xs = np.nonzero(diff)
        if len(xs) == 0:
            raise SystemExit(f'{name} rendered the same as the base; nothing to do')
        x0 = max(int(xs.min()) - PAD, 0)
        x1 = min(int(xs.max()) + PAD + 1, img.shape[1])
        y0 = max(int(ys.min()) - PAD, 0)
        y1 = min(int(ys.max()) + PAD + 1, img.shape[0])
        crop = Image.fromarray(img[y0:y1, x0:x1].astype(np.uint8), 'RGBA')
        crop.save(os.path.join(ROOM_DIR, f'{name}.png'), optimize=True)
        Image.new('RGBA', (x0, 1), (0, 0, 0, 0)).save(os.path.join(ROOM_DIR, f'spacer_{x0}.png'))
        placed.append((x0, y0))
        shots.append((img, x0, x1))
        print(f"{ROOM}: {name}.png {crop.width}x{crop.height} tx at ({x0}, {y0}) tx = ({x0 / D}, {y0 / D}) u, {cond}")
    register(placed)
    if a.preview:
        os.makedirs(a.preview, exist_ok=True)
        pad = 40
        bx0 = max(min(s[1] for s in shots) - pad, 0)
        bx1 = min(max(s[2] for s in shots) + pad, base.shape[1])
        both = np.concatenate([base[:, bx0:bx1]] + [s[0][:, bx0:bx1] for s in shots], axis=1).astype(np.uint8)
        Image.fromarray(both, 'RGBA').save(os.path.join(a.preview, 'brightside_front_compare.png'))


if __name__ == '__main__':
    main()
