#!/usr/bin/env python3
"""The wrecking ball of the last fight (docs/ACT_FOUR.md 6.3): game/assets/sprites/chars/ball.png and .json.

    python3 tools/art2/chars/ball.py [--look out.png]      builds the sheet (about 15 s); --look also writes all pictures side by side

Cast iron, 38 u across, with a lug and a shackle on top (the game draws the chain itself, from 36 u above the ground upwards). A band of
yellow paint, chipped, and in it what is left of CRANE & DAUGHTER; below that somebody's chalk heart. World units as everywhere, the anchor
is the ground point under the middle, so the same sheet serves in the air and on the planks.

Its own animations: idle (hangs, turns a little), fall, slam (comes down: dust and splinters), stuck (sits in the broken boards),
stuck_hit (the same, struck: sparks, a crack that runs), hurt (struck, without the boards), lift (tears loose, splinters fall off it),
sweep (crosses at knee height), broken. Every other name a boss may be asked for points to one of these."""
import json
import math
import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from raster import INK, Canvas, Mat, catmull, ellipse_pts, lerp_c, ribbon, rot, seg_quad       # noqa: E402

R, CY = 19.0, -16.8
IRON = Mat((82, 92, 142), (46, 48, 92), (142, 160, 214))
PAINT = Mat((248, 192, 44), (190, 116, 40), (255, 232, 130))
GHOST = (170, 98, 38)
STEEL = Mat((150, 166, 206), (88, 98, 150), (226, 238, 255))
WOOD = Mat((214, 140, 88), (146, 80, 66), (250, 196, 140))
CHALK = (255, 214, 226)
SPARK, HOT = Mat((255, 226, 92), (255, 150, 40), (255, 255, 226)), (255, 250, 220)
LETTER = {'C': [[(0.95, 0.15), (0.55, 0), (0.1, 0.2), (0.05, 0.75), (0.5, 1), (0.95, 0.85)]], 'R': [[(0.08, 1), (0.08, 0), (0.7, 0), (0.9, 0.25), (0.7, 0.5), (0.08, 0.5)], [(0.45, 0.5), (0.95, 1)]],
          'A': [[(0.02, 1), (0.5, 0), (0.98, 1)], [(0.22, 0.66), (0.78, 0.66)]], 'N': [[(0.06, 1), (0.06, 0), (0.94, 1), (0.94, 0)]],
          'E': [[(0.92, 0), (0.08, 0), (0.08, 1), (0.92, 1)], [(0.08, 0.5), (0.75, 0.5)]], 'D': [[(0.08, 0), (0.08, 1), (0.55, 1), (0.95, 0.7), (0.95, 0.3), (0.55, 0), (0.08, 0)]],
          'U': [[(0.06, 0), (0.06, 0.75), (0.5, 1), (0.94, 0.75), (0.94, 0)]], 'G': [[(0.95, 0.15), (0.55, 0), (0.08, 0.2), (0.05, 0.75), (0.5, 1), (0.95, 0.85), (0.95, 0.55), (0.6, 0.55)]],
          'H': [[(0.06, 0), (0.06, 1)], [(0.94, 0), (0.94, 1)], [(0.06, 0.5), (0.94, 0.5)]], 'T': [[(0, 0), (1, 0)], [(0.5, 0), (0.5, 1)]],
          '&': [[(0.95, 1), (0.25, 0.25), (0.4, 0), (0.65, 0.2), (0.1, 0.7), (0.4, 1), (0.95, 0.6)]], ' ': []}


def pose(turn=0.0, roll=0.0, dx=0.0, boards=0.0, splinters=0.0, dust=0.0, spark=0.0, crack=0.0, speed=None, squash=0.0, side=-1):
    return dict(turn=turn, roll=roll, dx=dx, boards=boards, splinters=splinters, dust=dust, spark=spark, crack=crack, speed=speed, squash=squash, side=side)


def anims():
    T = [2 * math.pi * i / 6 for i in range(6)]
    A = {'idle': dict(frames=[pose(turn=7.0 * math.sin(t), roll=2.2 * math.sin(t - 0.6)) for t in T], fps=6, loop=True),
         'fall': dict(frames=[pose(speed='down'), pose(turn=3, speed='down', squash=-0.03)], fps=12, loop=True),
         'slam': dict(frames=[pose(speed='down', squash=-0.03), pose(boards=0.7, splinters=0.45, dust=1.0, squash=0.05, roll=2), pose(boards=1.0, splinters=1.0, dust=0.6, roll=5), pose(boards=1.0, roll=6)],
                      fps=12, loop=False, contact=1),
         'stuck': dict(frames=[pose(boards=1.0, roll=6), pose(boards=1.0, roll=6.8, turn=1.2)], fps=3, loop=True),
         'stuck_hit': dict(frames=[pose(boards=1.0, roll=8.5, dx=0.8, spark=1.0, crack=0.55), pose(boards=1.0, roll=4.5, dx=-0.6, spark=0.55, crack=1.0), pose(boards=1.0, roll=6.8, dx=0.3, crack=1.0),
                                   pose(boards=1.0, roll=6, crack=0.8)], fps=16, loop=False),
         'hurt': dict(frames=[pose(roll=3.5, dx=0.8, spark=1.0, crack=0.55), pose(roll=-2.5, dx=-0.6, spark=0.55, crack=1.0), pose(roll=1.0, crack=0.9)], fps=16, loop=False),
         'lift': dict(frames=[pose(roll=2, boards=0.5, splinters=0.35, dust=0.35), pose(roll=-2, splinters=0.8, turn=-4), pose(roll=1.0, splinters=1.15, turn=4)], fps=6, loop=False),
         'sweep': dict(frames=[pose(turn=-60 + 30 * i, roll=9, speed='flat', squash=-0.02) for i in range(4)], fps=14, loop=True),
         'broken': dict(frames=[pose(boards=1.0, roll=9, crack=1.5, turn=4)], fps=2, loop=False)}
    return A


ALIAS = {'walk': 'sweep', 'run': 'sweep', 'jump': 'fall', 'land': 'stuck', 'guard': 'idle', 'hurt_high': 'hurt', 'hurt_low': 'hurt', 'hurt_back': 'hurt', 'knockdown': 'broken', 'getup': 'lift', 'dizzy': 'stuck',
         'pickup': 'idle', 'carry': 'idle', 'carry_walk': 'idle', 'throw': 'slam', 'swing': 'sweep', 'rising_kick': 'lift', 'victory': 'idle', 'talk': 'idle', 'cower': 'stuck', 'stand': 'idle', 'punch_a': 'slam',
         'punch_b': 'slam', 'punch_c': 'slam', 'kick': 'slam', 'kick_c': 'slam', 'jump_kick': 'fall', 'jump_punch': 'fall', 'run_punch': 'sweep', 'dropkick': 'sweep'}


def star(c, r, n=8, k=0.36, a0=0.2):
    return [(c[0] + (r if i % 2 == 0 else r * k) * math.cos(a0 + math.pi * i / n), c[1] + (r if i % 2 == 0 else r * k) * math.sin(a0 + math.pi * i / n)) for i in range(2 * n)]


def render(p, den=2):
    from wear_strands import QuickGroup
    cv = Canvas(-38.0, -62.0, 38.0, 13.0, den=den)
    cv.group = lambda **kw: QuickGroup(cv, **kw)
    o = (p['dx'], CY)
    ra = math.radians(p['roll'])
    sx, sy = 1 + p['squash'], 1 - p['squash']

    def B(x, y):
        """On the picture of the ball, from its middle; it rolls and is squeezed with it."""
        q = rot((x, y), ra)
        return (o[0] + q[0] * sx, o[1] + 19.0 - 19.0 * sy + q[1] * sy)

    def M(lon, lat):
        """On the skin of the ball: degrees east and up. None behind the edge."""
        l_, a = math.radians(lon + p['turn']), math.radians(lat)
        if math.cos(l_) < 0.12:
            return None
        return B(R * math.cos(a) * math.sin(l_), -R * math.sin(a) + 1.2 * math.cos(a) * math.cos(l_))

    # ---- behind: speed, the hole, boards that stand up at the back
    if p['speed']:
        g = cv.group(line_tx=0.8)
        white = Mat((232, 240, 255), (176, 192, 240), (255, 255, 255))
        rows = ((-13.0, 20.0, 1.0), (-6.0, 27.0, 1.5), (2.5, 24.0, 1.2), (10.0, 28.0, 1.5), (15.5, 18.0, 0.9))
        for u, ln, w in rows:
            if p['speed'] == 'down':
                e = (o[0] + u, CY - math.sqrt(max(R * R - u * u, 1)) + 4.0)
                g.fill(g.mask(polys=[[(e[0] - w, e[1]), (e[0] + w, e[1]), (e[0], e[1] - ln * 0.62)]]), white, shade=0.4, hi=0.0)
            else:
                e = (o[0] - math.sqrt(max(R * R - u * u, 1)) + 4.0, CY + u)
                g.fill(g.mask(polys=[[(e[0], e[1] - w), (e[0], e[1] + w), (e[0] - ln * 0.72, e[1])]]), white, shade=0.4, hi=0.0)
        g.commit()
    k = p['boards']
    if k:
        g = cv.group()
        g.fill(g.mask(polys=[ellipse_pts(0, -0.4, 17.5 * k + 3.0, 3.6 * k, 0, 28)]), Mat((58, 36, 62), (36, 22, 44), (92, 60, 84)), shade=0.8, hi=0.0)
        g.commit()
        for x, w, h, a in ((-15.0, 2.4, 11.0, -24.0), (-8.5, 2.6, 7.0, -10.0), (13.0, 2.6, 12.5, 22.0), (18.0, 2.2, 7.0, 40.0)):
            plank(cv, (x, 0.5), w, h * k, a, True)

    # ---- lug, shackle, one link
    g = cv.group()
    g.fill(g.mask(polys=[catmull([B(-4.6, -17.4), B(-3.2, -20.2), B(3.2, -20.2), B(4.6, -17.4), B(0, -16.0)], True, 4)]), IRON, shade=0.8, hi=0.5)
    g.commit()
    g = cv.group()
    ring = [B(2.9 * math.cos(t), -21.6 + 3.2 * math.sin(t)) for t in np.linspace(-math.pi * 1.12, math.pi * 0.12, 22)]
    g.fill(g.mask(polys=[ribbon(ring, [0.95] * len(ring))]), STEEL, shade=0.5, hi=0.4)
    g.commit()
    g = cv.group(line_tx=0.9)
    g.fill(g.mask(polys=[seg_quad(B(-4.2, -20.6), B(4.2, -20.6), 0.85, 0.85), ellipse_pts(*B(-4.3, -20.6), 1.35, 1.35, 0, 14), ellipse_pts(*B(4.3, -20.6), 1.0, 1.0, 0, 12)]), STEEL, shade=0.4, hi=0.35)
    g.dot(*B(-4.6, -20.9), 0.35, (255, 255, 255))
    g.commit()

    # ---- the ball
    g = cv.group(occlude=0.3)
    disc = g.mask(polys=[[B(R * math.cos(t), R * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 73)[:-1]]])
    g.fill(disc, IRON, shade=6.0, hi=1.5)
    band = [M(l_, 27 + 2.2 * math.sin(l_ * 0.13) + (2.5 if int(l_ / 9) % 4 == 1 else 0)) for l_ in range(-80, 81, 4)] + [M(l_, -30 + 2.6 * math.sin(l_ * 0.11 + 1) - (3.0 if int(l_ / 11) % 3 == 1 else 0)) for l_ in range(80, -81, -4)]
    ext = [(-80, 1), (80, -1)]
    band = [q for q in band if q]
    left, right = B(-R - 1, -7), B(R + 1, -7)
    bm = g.mask(polys=[band])
    ys = [q[1] for q in band]
    # the paint reaches round the edge: everything of the disc between the two rims
    n = len(band) // 2
    top_l, bot_l, top_r, bot_r = band[0], band[-1], band[n - 1], band[n]
    bm = np.maximum(bm, g.mask(polys=[[top_l, bot_l, (bot_l[0] - 8, bot_l[1] - 1), (top_l[0] - 8, top_l[1] + 1)], [top_r, bot_r, (bot_r[0] + 8, bot_r[1] - 1), (top_r[0] + 8, top_r[1] + 1)]])) * disc
    shade_zone = np.zeros_like(disc)
    g.paint_flat(bm, PAINT.base)
    lit = g.mask(polys=[ellipse_pts(o[0] + 3.2, CY + 3.4, R + 0.2, R + 0.2, 0, 60)])
    g.paint_flat(bm * (1 - lit), PAINT.light)
    dark = 1 - g.mask(polys=[ellipse_pts(o[0] - 4.6, CY - 4.8, R + 0.4, R + 0.4, 0, 60)])
    g.paint_flat(bm * dark, PAINT.shadow)
    # rims of the paint, chips down to the iron
    for lat, c in ((27, PAINT.light), (-30, PAINT.shadow)):
        pts = [q for q in (M(l_, lat - (1.6 if lat > 0 else -1.6)) for l_ in range(-78, 79, 6)) if q]
        g.line(pts, 0.7, c, 0.8)
    chips = ((-52, 18, 5, 4), (-30, 25, 7, 3), (6, 24, 4, 4), (31, 19, 5, 3.5), (58, 10, 5, 6), (-62, -14, 6, 5), (-24, -27, 8, 4), (18, -28, 5, 3), (45, -24, 8, 5), (66, -20, 5, 5), (-44, 1.5, 3, 2), (37, 0.0, 3, 2),
             (-8, -1, 2.4, 1.6), (120, 5, 7, 6), (-120, 8, 7, 5), (150, -14, 9, 5), (-150, -18, 7, 6), (100, -22, 6, 4), (-95, 20, 6, 4))
    for i, (lo, la, a, b) in enumerate(chips):
        jag = [M(lo + a * math.cos(t) * (1.0 if j % 2 else 0.62), la + b * math.sin(t) * (0.7 if j % 3 else 1.05)) for j, t in enumerate(np.linspace(0, 2 * math.pi, 10)[:-1])]
        if None in jag:
            continue
        cm = g.mask(polys=[jag]) * disc
        g.paint_flat(cm, IRON.base)
        g.paint_flat(cm * dark, IRON.shadow)
        g.line(jag + [jag[0]], 0.7, PAINT.shadow, 0.9)
    # the ghost of a name
    for word, lat, h, step, l0 in (('CRANE &', 19.5, 14.0, 13.0, -40.0), ('DAUGHTER', -3.5, 14.5, 12.6, -48.0)):
        for i, ch in enumerate(word):
            for st in LETTER[ch]:
                pts = [M(l0 + step * i + x * step * 0.70, lat - y * h) for x, y in st]
                if None not in pts:
                    g.line([(a + 0.35, b + 0.35) for a, b in pts], 1.35, PAINT.light, 0.75)
                    g.line(pts, 1.75, GHOST, 0.92)
    # the seam of the casting, pits
    for la in (38, 41):
        pts = [q for q in (M(l_, la) for l_ in range(-80, 81, 8)) if q]
        g.line(pts, 0.8, IRON.shadow if la == 38 else IRON.light, 0.9)
    for lo, la in ((-34, 52), (12, 58), (44, 46), (-60, 45), (-10, -48), (30, -56), (56, -44), (-48, -42), (-28, -60)):
        q = M(lo, la)
        if q:
            g.dot(q[0], q[1], 0.55, IRON.shadow)
            g.dot(q[0] + 0.3, q[1] + 0.35, 0.28, IRON.light)
    # chalk: a heart with an arrow, drawn by somebody who had to be quick
    hc = (27, 47)
    heart = [(0, -5.5), (-5.5, 0.5), (-6.5, 4.5), (-3.6, 6.8), (0, 3.6), (3.8, 6.8), (6.6, 4.2), (5.2, 0.2), (0, -5.5)]
    pts = [M(hc[0] + x * 2.0, hc[1] + y * 1.15) for x, y in heart]
    if None not in pts:
        g.line(catmull(pts, False, 4), 1.5, CHALK, 1.0)
        ar = [M(hc[0] - 19, hc[1] - 4), M(hc[0] - 9, hc[1] - 1)], [M(hc[0] + 10, hc[1] + 4.5), M(hc[0] + 21, hc[1] + 8)]
        for s in ar:
            if None not in s:
                g.line(s, 1.2, CHALK, 0.95)
    # shine: a window of sky on wet iron
    for a0, a1, r_, w in ((198, 236, 0.80, 1.5), (242, 250, 0.80, 1.3)):
        arc = [B(R * r_ * math.cos(math.radians(t)), R * r_ * math.sin(math.radians(t))) for t in np.linspace(a0, a1, 9)]
        arc = [(x, y) for x, y in arc]
        g.fill(g.mask(polys=[ribbon(arc, [w * math.sin(math.pi * (i + 0.6) / 9.2) for i in range(9)])]), Mat((255, 252, 236)), shade=0.0, hi=0.0)
    # cracks run from where it was hit
    if p['crack']:
        s0 = p['side']
        src = (s0 * 11.0, -4.0)
        for ang, ln in ((20, 13), (75, 10), (-38, 11), (140, 6), (-95, 9), (178, 5)):
            ln = ln * min(p['crack'], 1.5)
            a = math.radians(ang)
            q, c = [src], src
            for j in range(4):
                a2 = a + (0.55 if j % 2 else -0.5)
                c = (c[0] - s0 * ln / 4 * math.cos(a2), c[1] + ln / 4 * math.sin(a2))
                q.append(c)
            q = [B(*z) for z in q]
            g.line([(x + 0.45, y + 0.45) for x, y in q], 0.9, HOT if p['spark'] else PAINT.light, 0.9)
            g.fill(g.mask(polys=[ribbon(q, [0.75, 0.6, 0.45, 0.3, 0.12])]) * disc, Mat(INK), shade=0.0, hi=0.0)
    g.commit()

    # ---- in front: boards, splinters, dust, sparks
    if k:
        for x, w, h, a in ((-19.0, 2.6, 8.5, -44.0), (-12.0, 3.0, 9.5, -20.0), (-4.0, 3.0, 6.0, 8.0), (4.0, 3.2, 7.4, -6.0), (11.0, 3.0, 8.8, 17.0), (19.0, 2.6, 7.6, 46.0)):
            plank(cv, (x, 3.4 - abs(x) * 0.06), w, h * k, a, False)
    if p['splinters']:
        t = p['splinters']
        for i, (vx, vy, r_) in enumerate(((-24, -22, 20), (-15, -34, 80), (-29, -10, 150), (17, -32, 40), (26, -20, 110), (30, -8, 200))):
            c = (vx * (0.55 + 0.45 * t), 2.0 + vy * t + 16.0 * t * t)
            a = math.radians(r_ + 160 * t)
            g = cv.group(line_tx=0.9)
            g.fill(g.mask(polys=[[add2(c, rot(q, a)) for q in ((-3.2, -0.7), (1.8, -1.1), (3.4, 0.2), (1.2, 0.9), (-2.8, 0.8))]]), WOOD, shade=0.3, hi=0.25)
            g.commit()
    if p['dust']:
        d = p['dust']
        puff = Mat((250, 232, 206), (206, 178, 180), (255, 250, 236))
        for sg in (-1, 1):
            g = cv.group(line_tx=0.8)
            z = 1.6 - 0.6 * d
            g.fill(g.mask(circles=[(sg * (19 + 4 * z), 1.0, 4.4 * d), (sg * (24 + 5 * z), 2.0, 3.4 * d), (sg * (21 + 4 * z), -3.0 * d, 3.0 * d), (sg * (15 + 3 * z), 3.0, 3.6 * d)]), puff, shade=1.0, hi=0.6)
            g.commit()
    if p['spark']:
        s0, m = p['side'], p['spark']
        c = B(s0 * 14.5, -5.0)
        c = (c[0], c[1])
        g = cv.group(line_tx=0.9)
        g.fill(g.mask(polys=[star(c, 9.5 * m + 1.5, 8, 0.38, 0.15)]), SPARK, shade=0.0, hi=0.0)
        g.paint_flat(g.mask(polys=[star(c, 5.6 * m + 0.8, 8, 0.45, 0.15)]), HOT)
        g.commit()
        for a, r0, r1 in ((200, 13, 19), (232, 12, 21), (262, 12, 17), (165, 12, 18), (130, 12, 16), (300, 13, 18)):
            t = math.radians(a)
            k2 = 1.35 - 0.35 * m
            q0, q1 = (c[0] + r0 * k2 * math.cos(t) * -s0 * -1, c[1] + r0 * k2 * math.sin(t)), (c[0] + r1 * k2 * math.cos(t) * -s0 * -1, c[1] + r1 * k2 * math.sin(t))
            g = cv.group(line_tx=0.8)
            g.fill(g.mask(polys=[seg_quad(q0, q1, 0.95, 0.2)]), SPARK, shade=0.0, hi=0.0)
            g.commit()
    cv.finish()
    return cv


def add2(a, b):
    return (a[0] + b[0], a[1] + b[1])


def plank(cv, foot, w, h, ang, back):
    """A board of the pier, broken off short and pushed up."""
    a = math.radians(ang)
    mt = WOOD.darker(0.22) if back else WOOD

    def T(x, y):
        return add2(foot, rot((x, y), a))
    g = cv.group()
    g.fill(g.mask(polys=[[T(-w, 0.8), T(w, 0.8), T(w * 0.95, -h * 0.72), T(w * 0.45, -h * 0.60), T(w * 0.15, -h), T(-w * 0.35, -h * 0.66), T(-w * 0.62, -h * 0.90), T(-w * 0.95, -h * 0.62)]]), mt, shade=0.7, hi=0.4)
    for x in (-0.35, 0.3):
        g.line([T(w * x, 0.4), T(w * x * 0.9, -h * 0.5)], 0.7, mt.shadow, 0.95)
    if not back:
        g.dot(*T(0.0, -h * 0.18), 0.45, (96, 84, 120))
    g.commit()


def _frame(args):
    name, i = args
    cv = render(anims()[name]['frames'][i])
    im = cv.downsample()
    ox, oy = cv.origin_tx()
    a = np.asarray(im)[..., 3]
    ys, xs = np.nonzero(a > 0)
    if xs.min() <= 0 or ys.min() <= 0 or xs.max() >= im.width - 1 or ys.max() >= im.height - 1:
        print('WARNING clipped frame ball', name, i, file=sys.stderr)
    x0, x1, y0, y1 = max(xs.min() - 1, 0), min(xs.max() + 2, im.width), max(ys.min() - 1, 0), min(ys.max() + 2, im.height)
    c = im.crop((x0, y0, x1, y1))
    return name, i, c.tobytes(), c.size, (int(x0 - round(ox)), int(y0 - round(oy)))


def build(jobs=2, look=None):
    from gen_chars2 import DEN, OUT_SPR, pack
    A = anims()
    todo = [(n, i) for n in A for i in range(len(A[n]['frames']))]
    with Pool(jobs) as pool:
        got = pool.map(_frame, todo)
    ims = [Image.frombytes('RGBA', s, d) for _, _, d, s, _ in got]
    pos, H = pack([m.size for m in ims], 1024)
    H = int(math.ceil(H / 8.0) * 8)
    atlas = Image.new('RGBA', (1024, H), (0, 0, 0, 0))
    for m, q in zip(ims, pos):
        atlas.alpha_composite(m, q)
    out = {}
    for n, a in A.items():
        out[n] = dict(frames=[k for k, (m, _) in enumerate(todo) if m == n], fps=a['fps'], loop=a['loop'], **({'contact': a['contact']} if 'contact' in a else {}))
    for n, src in ALIAS.items():
        out[n] = dict(out[src])
    out['sweep']['stride'] = out['walk']['stride'] = out['run']['stride'] = 60.0
    js = dict(id='ball', version=2, density=DEN, height=80, frames=[[q[0], q[1], m.width, m.height, o[0], o[1]] for m, q, (_, _, _, _, o) in zip(ims, pos, got)],
              hand=[[0, -34, 0, 1]] * len(ims), head=[[0, -70]] * len(ims), anims=out)
    atlas.save(os.path.join(OUT_SPR, 'ball.png'), optimize=True)
    with open(os.path.join(OUT_SPR, 'ball.json'), 'w') as fh:
        json.dump(js, fh, separators=(',', ':'))
    print('ball %d frames, atlas 1024x%d' % (len(ims), H))
    if look:
        W, HH, cols = 170, 160, 8
        sh = Image.new('RGB', (W * cols, HH * ((len(ims) + cols - 1) // cols)), (122, 116, 134))
        for k, (m, g) in enumerate(zip(ims, got)):
            cell = Image.new('RGBA', (W, HH), (122, 116, 134, 255))
            cell.paste((92, 88, 104, 255), (0, 128, W, HH))
            cell.alpha_composite(m, (max(0, W // 2 + g[4][0]), max(0, 128 + g[4][1])))
            sh.paste(cell.convert('RGB'), (W * (k % cols), HH * (k // cols)))
        sh.resize((sh.width * 3 // 2, sh.height * 3 // 2), Image.LANCZOS).save(look)


if __name__ == '__main__':
    build(look=sys.argv[sys.argv.index('--look') + 1] if '--look' in sys.argv else None)
