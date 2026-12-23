#!/usr/bin/env python3
"""Hats that come off: one small picture each, put on in the game (game/scripts/core/actor.gd, wear_hat).

Whoever always wears the same hat has it in their own sheet (hat=(kind, colour) in the specs). These here are for Nico, who can change:
his hair pressed flat is a sheet of its own (`nico_hat`), and the hat is a sprite on top of it that follows the head.

  python3 hats.py                    draws every hat of HATS below into game/assets/sprites/hats/<id>.png and hats.json
  python3 hats.py --only cone,crown  only these
  python3 hats.py --sheet out.png    all of them on Nico's head, large, to look at

hats.json: id -> [ox, oy], the texel of the picture's upper left corner seen from the middle of the head, "_r" the head radius in texels
they were drawn for. A hat is drawn by the function of its kind (wear.HATS, draw.py), in the ink and light of the figures.
"""
import argparse
import json
import os
from multiprocessing import Pool

import numpy as np
from PIL import Image

import gen_chars2 as G
import wear
from draw import Frame, Look
from poses import Rx
from raster import SS, Canvas
from rig import body_for, solve

OUT = os.path.join(G.ROOT, 'game', 'assets', 'sprites', 'hats')

# id -> (kind, colour)
HATS = {}
for m in wear.load():
    HATS.update(getattr(m, 'PRIZE_HATS', {}))


# kind -> how far the picture must reach over and under the middle of the head, in head radii, where 3.6 and 2.0 are not enough
TALL = {}
for m in wear.load():
    TALL.update(getattr(m, 'PRIZE_TALL', {}))


class Tracking(Canvas):
    """Remembers which part of the picture the hat's own groups cover."""
    hat = None

    def own(self, ga):
        if self.hat is not None:
            self.hat = np.maximum(self.hat, ga)


def head(kind, col, den=G.DEN, body=False, reach=(3.6, 2.0), bald=False):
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
    up, down = reach
    x0, y0 = np.floor((hx - R * 2.5) / k) * k, np.floor((hy - R * up) / k) * k
    cv = Tracking(x0, y0, x0 + np.ceil(R * 5.0 / k) * k, y0 + np.ceil(R * (up + down) / k) * k, den=den)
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
    reach = TALL.get(kind, (3.6, 2.0))
    # on a bald head: his hair would cut gaps into the outline, and other people wear these hats too
    bare, _, c, r = head(None, None, reach=reach, bald=True)
    img, cover, _, _ = head(kind, col, reach=reach, bald=True)
    beyond = np.where(bare[..., 3] > 0, 0.0, img[..., 3] / 255.0)
    # an outline of the bare head's that now lies beside the hat stays what it is; one that the hat pushed outwards belongs to it
    a = np.maximum(cover, beyond)
    out = np.dstack([img[..., :3], np.round(a * 255)]).astype(np.uint8)
    out[out[..., 3] == 0] = 0
    ys, xs = np.nonzero(out[..., 3])
    x0, x1, y0, y1 = xs.min() - 1, xs.max() + 2, ys.min() - 1, ys.max() + 2
    return Image.fromarray(out[y0:y1, x0:x1], 'RGBA'), [round(float(x0 - c[0]), 1), round(float(y0 - c[1]), 1)], r


def _large(job):
    i, reach = job
    return head(*HATS[i], den=5, body=True, reach=reach)[0]


def _hat(i):
    return hat(*HATS[i])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--only')
    ap.add_argument('--sheet')
    a = ap.parse_args()
    ids = a.only.split(',') if a.only else list(HATS)
    if a.sheet:
        reach = tuple(max(TALL.get(HATS[i][0], (3.6, 2.0))[k] for i in ids) for k in (0, 1))
        with Pool(4) as pool:
            cells = [Image.fromarray(np.round(img).astype(np.uint8), 'RGBA') for img in pool.map(_large, [(i, reach) for i in ids], chunksize=1)]
        n = min(6, len(cells))
        w, h = cells[0].size
        W = Image.new('RGBA', (w * n, h * ((len(cells) + n - 1) // n)), (104, 112, 128, 255))
        for k, c in enumerate(cells):
            W.alpha_composite(c, (w * (k % n), h * (k // n)))
        W.save(a.sheet)
        print(a.sheet, W.size)
        return
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, 'hats.json')
    js = json.load(open(p)) if os.path.exists(p) else {}
    with Pool(4) as pool:
        done = pool.map(_hat, ids, chunksize=1)
    for i, (im, at, r) in zip(ids, done):
        im.save(os.path.join(OUT, i + '.png'), optimize=True)
        js[i], js['_r'] = at, round(r, 2)
        print(i, im.size, at)
    js = {k: v for k, v in js.items() if k == '_r' or k in HATS}
    with open(p, 'w') as fh:
        json.dump(js, fh, separators=(',', ':'), sort_keys=True)


if __name__ == '__main__':
    main()
