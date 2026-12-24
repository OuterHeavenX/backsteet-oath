#!/usr/bin/env python3
"""Hats that come off: one small picture each, put on in the game (game/scripts/core/actor.gd, wear_hat).

Whoever always wears the same hat has it in their own sheet (hat=(kind, colour) in the specs). These here are for Nico, who can change:
his hair pressed flat is a sheet of its own (`nico_hat`), and the hat is a sprite on top of it that follows the head.

  python3 hats.py                    draws every hat of HATS below into game/assets/sprites/hats/<id>.png and hats.json
  python3 hats.py --only cone,crown  only these
  python3 hats.py --sheet out.png    all of them on Nico's head, large, to look at

hats.json: id -> [ox, oy], the texel of the picture's upper left corner seen from the middle of the head, "_r" the head radius in texels
they were drawn for, "_l" the hats with something written on them: of these there is a second picture, <id>_l.png, for whoever looks to
the left (his picture is turned round, the letters are not). A hat is drawn by the function of its kind (wear.HATS, draw.py), in the ink and light of the figures.
"""
import argparse
import json
import os
from multiprocessing import Pool

import numpy as np
from PIL import Image

import gen_chars2 as G
import wear
import wear_prizes
from draw import Frame, Look
from poses import Rx
from raster import SS, Canvas
from rig import body_for, solve

OUT = os.path.join(G.ROOT, 'game', 'assets', 'sprites', 'hats')

# id -> (kind, colour)
HATS = {}
ROOM, LOOSE, EXTRA = {}, {}, {}      # what the files may add: space for a very big hat, pictures that sit on no head, more facts for hats.json
for m in wear.load():
    HATS.update(getattr(m, 'PRIZE_HATS', {}))
    ROOM.update(getattr(m, 'ROOM', {}))
    LOOSE.update(getattr(m, 'LOOSE', {}))
    EXTRA.update(getattr(m, 'EXTRA', {}))


class Tracking(Canvas):
    """Remembers which part of the picture the hat's own groups cover."""
    hat = None

    def own(self, ga):
        if self.hat is not None:
            self.hat = np.maximum(self.hat, ga)


def head(kind, col, den=G.DEN, body=False, room=None, bald=False):
    """Nico's head with a hat of this kind (None = without): (picture, coverage of the hat or None, head centre in texels)."""
    spec = dict(G.spec_for('nico_hat'), id='nico_hat')
    if bald:
        spec.update(hair='bald', band=None)
    if kind:
        spec['hat'] = (kind, col)
    b = body_for(spec)
    s = solve(Rx(lean=0.0, tilt=0.0, hn=(4.0, -16.0), hf=(-2.0, -16.0)), b)
    R, (hx, hy) = b['R'], s.head_c
    k = 1.0 / den
    side, up, down = room or ROOM.get(kind, (2.5, 3.6, 2.0))
    x0, y0 = np.floor((hx - R * side) / k) * k, np.floor((hy - R * up) / k) * k
    cv = Tracking(x0, y0, x0 + np.ceil(R * 2 * side / k) * k, y0 + np.ceil(R * (up + down) / k) * k, den=den)
    if den != G.DEN:
        cv.line_scale = den / G.DEN
    f = Frame(cv, Look(spec), s, {})
    if body:
        f.back_hair(); f.tails(True); f.neck(); f.torso(); f.outerwear()
    else:
        f.back_hair()
    whole = f.hat
    def hat():
        cv.hat = np.zeros_like(cv.a)
        whole()
        f_hat = cv.hat
        cv.hat = None
        cv.cover = f_hat
    f.hat = hat
    f.head()
    cover = getattr(cv, 'cover', None)
    cv.finish(outline_tx=2.0 * den / G.DEN, rim_tx=1.0 * den / G.DEN)
    img = np.asarray(cv.downsample()).astype(np.float32)
    if cover is not None:
        H, W = cover.shape[0] // SS, cover.shape[1] // SS
        cover = cover[:H * SS, :W * SS].reshape(H, SS, W, SS).mean(axis=(1, 3))[:img.shape[0], :img.shape[1]]
    ox, oy = cv.origin_tx()
    return img, cover, (ox + hx * den, oy + hy * den), R * den


def hat(kind, col):
    """The hat alone: what it covers, and its outline where it stands out beyond the head."""
    # on a bald head: his hair would cut gaps into the outline, and other people wear these hats too
    bare, _, c, r = head(None, None, room=ROOM.get(kind), bald=True)
    img, cover, _, _ = head(kind, col, bald=True)
    beyond = np.where(bare[..., 3] > 0, 0.0, img[..., 3] / 255.0)
    # an outline of the bare head's that now lies beside the hat stays what it is; one that the hat pushed outwards belongs to it
    a = np.maximum(cover, beyond)
    out = np.dstack([img[..., :3], np.round(a * 255)]).astype(np.uint8)
    out[out[..., 3] == 0] = 0
    ys, xs = np.nonzero(out[..., 3])
    x0, x1, y0, y1 = xs.min() - 1, xs.max() + 2, ys.min() - 1, ys.max() + 2
    return Image.fromarray(out[y0:y1, x0:x1], 'RGBA'), [round(float(x0 - c[0]), 1), round(float(y0 - c[1]), 1)], r


class Alone:
    """In place of a figure's Frame, for a picture without a head: the origin is its middle, the unit still a head radius."""
    def __init__(self, cv, R):
        self.cv, self.R = cv, R

    def H(self, p):
        return p[0] * self.R, p[1] * self.R


def alone(i, den=G.DEN):
    fn, w, h = LOOSE[i]
    cv = Canvas(-w / 2.0 - 2, -h / 2.0 - 2, w / 2.0 + 2, h / 2.0 + 2, den=den)
    cv.line_scale = den / G.DEN
    fn(Alone(cv, body_for(G.spec_for('nico_hat'))['R']))
    cv.finish(outline_tx=2.0 * den / G.DEN, rim_tx=1.0 * den / G.DEN)
    return cv.downsample(), [round(float(-(w / 2.0 + 2) * den), 1), round(float(-(h / 2.0 + 2) * den), 1)]


def _large(i):
    if i in LOOSE:
        return np.asarray(alone(i, 5)[0]).astype(np.float32)
    return head(*HATS[i], den=5, body=True)[0]


def _hat(i):
    if i in LOOSE:
        return alone(i) + (None, None)
    side = wear_prizes.SIDE
    side.update(left=False, written=False)
    one = hat(*HATS[i])
    two = None
    if side['written']:
        side['left'] = True
        two = hat(*HATS[i])[0]
        side['left'] = False
    return one + (two,)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--only')
    ap.add_argument('--sheet')
    a = ap.parse_args()
    ids = a.only.split(',') if a.only else list(HATS) + list(LOOSE)
    if a.sheet:
        with Pool(4) as pool:
            cells = [Image.fromarray(np.round(img).astype(np.uint8), 'RGBA') for img in pool.map(_large, ids, chunksize=1)]
        n = min(6, len(cells))
        w, h = max(c.width for c in cells), max(c.height for c in cells)
        W = Image.new('RGBA', (w * n, h * ((len(cells) + n - 1) // n)), (104, 112, 128, 255))
        for k, c in enumerate(cells):
            W.alpha_composite(c, (w * (k % n) + (w - c.width) // 2, h * (k // n) + h - c.height))
        W.save(a.sheet)
        print(a.sheet, W.size)
        return
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, 'hats.json')
    js = json.load(open(p)) if os.path.exists(p) else {}
    with Pool(4) as pool:
        done = pool.map(_hat, ids, chunksize=1)
    left = set(js.get('_l', []))
    for i, (im, at, r, two) in zip(ids, done):
        im.save(os.path.join(OUT, i + '.png'), optimize=True)
        js[i] = at
        left.discard(i)
        if two is not None:
            two.save(os.path.join(OUT, i + '_l.png'), optimize=True)
            left.add(i)
        if r:
            js['_r'] = round(r, 2)
        print(i, im.size, at)
    js.update(EXTRA)
    js['_l'] = sorted(left)
    js = {k: v for k, v in js.items() if k in ('_r', '_l') or k in HATS or k in LOOSE or k in EXTRA}
    with open(p, 'w') as fh:
        json.dump(js, fh, separators=(',', ':'), sort_keys=True)


if __name__ == '__main__':
    main()
