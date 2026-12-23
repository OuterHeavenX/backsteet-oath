"""What is only drawn and not photographed for the nights of A Hundred Lamps: words on walls, chalk, small cards, the cat, the ducks, the dog's hat.
Run by itself:  python things/calls2_ink.py [names] [--final]       (docs/after_hours/7_names.md, group calls; the solid things are in calls2.py)

wall_letters   A C D E F H I K L N O P R S T U V Y, white wet paint: the game tints it. Lower left corner. Every word below begins with one of them
word_*         the eight words of 1_calls.md 8.4. The first letter is the gang's, at its place and in its size; the rest is by somebody one knows
shutter_dent   four times worse; laid over the shutter the script draws, so it is only light, shade and scratches
chalk_line, chalk_cross, hop_more    chalk on the ground
cards_small    WIDE AWAKE; AT WORK; FREE. PLEASE DON'T SING.; YES (Harold's, yellow, framed)
cat_sit, cat_walk, cat_lie   Funk of Rosie's Records. He looks to the right
duck_walk      waddles to the right;  major_seat   Major on duty, behind a sill"""
import contextlib
import fcntl
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (HERE, os.path.join(HERE, '..', 'art2', 'ui'), os.path.join(HERE, '..', 'art2', 'chars')):
    if p not in sys.path:
        sys.path.append(p)

import numpy as np
from PIL import Image
from scipy import ndimage

import raster
import vec
from raster import Canvas, Mat, catmull, ellipse_pts, ribbon, seg_quad
from rig import ik2

THINGS = {}
FONTS = os.path.join(HERE, 'fonts')
INK, WHITE = '#1c1226', '#ffffff'
font = lambda n: os.path.join(FONTS, n)
MARK, SLAB, BEB, YELLOW, SEDG, ROCK = [font(n) for n in ('PermanentMarker-Regular.ttf', 'AlfaSlabOne-Regular.ttf', 'BebasNeue-Regular.ttf', 'Yellowtail-Regular.ttf',
                                                         'SedgwickAveDisplay-Regular.ttf', 'RockSalt-Regular.ttf')]


class Pen:
    """a drawing in screen units, y down, the anchor at 0, 0"""

    def __init__(s, x0, x1, y0, y1, den=4, ss=3):
        s.x0, s.y0, s.den, s.L = x0, y0, den, vec.Layer(int(round((x1 - x0) * den)), int(round((y1 - y0) * den)), ss)
        s.k = den * ss                                                    # samples in a unit
        s.shape = s.L.a.shape

    def t(s, pts):
        return [((x - s.x0) * s.den, (y - s.y0) * s.den) for x, y in pts]

    def poly(s, pts):
        return s.L.poly(s.t(pts))

    def line(s, pts, w):
        return s.L.stroke(s.t(pts), w * s.den)

    def ball(s, x, y, rx, ry=None, rot=0.):
        return s.poly(vec.ell_pts(x, y, rx, ry or rx, rot))

    def box(s, x0, y0, x1, y1, r=0.):
        a, b = s.t([(x0, y0), (x1, y1)])
        return s.L.rect(a[0], a[1], b[0], b[1], r * s.den)

    def text(s, t, f, h, x, y, anchor='ls', gap=0.):
        (a, b), = s.t([(x, y)])
        return s.L.text(t, f, h * s.den, a, b, anchor, gap * s.den)

    def fill(s, m, c, a=1.):
        s.L.fill(m, c, a)
        return m

    def rgb(s, m, c, k, a=1.):
        """a color that changes from place to place: k = picture of factors"""
        s.L.fill_rgb(m, np.clip(np.array(vec.C(c), np.float32) / 255. * k[..., None], 0, 1), a)
        return m

    def wide(s, m, r):
        return s.L.dil(m, r * s.den)

    def ink(s, m, w=.55, a=1., c=INK):
        s.L.fill(np.clip(s.wide(m, w) - m, 0, 1), c, a)

    def grid(s):
        h, w = s.shape
        return np.mgrid[0:h, 0:w][::-1].astype(np.float32) / s.k + np.array([s.x0, s.y0], np.float32)[:, None, None]

    def noise(s, size, seed=0, stretch=(1., 1.)):
        """0..1, size = of its spots in units"""
        h, w = s.shape
        r = np.random.RandomState(seed)
        n = r.rand(max(2, int(h / s.k / size / stretch[1]) + 3), max(2, int(w / s.k / size / stretch[0]) + 3)).astype(np.float32)
        z = ndimage.zoom(n, (h / (n.shape[0] - 2) * 1., w / (n.shape[1] - 2) * 1.), order=1)[:h, :w]
        out = np.zeros((h, w), np.float32)
        out[:z.shape[0], :z.shape[1]] = z
        return out

    def rough(s, m, amt=.22, size=1.1, seed=0):
        """the edge of a brush is never a line"""
        h, w = s.shape
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        a, b = (ndimage.gaussian_filter(np.random.RandomState(seed + q).randn(h, w).astype(np.float32), size * s.k * .5) for q in (0, 1))
        a, b = a / (a.std() + 1e-6) * amt * s.k * .6, b / (b.std() + 1e-6) * amt * s.k * .6
        return np.clip(ndimage.map_coordinates(m, [yy + a, xx + b], order=1), 0, 1)

    def image(s):
        return s.L.image()


@contextlib.contextmanager
def window(P, pts, pad):
    """only this corner of the picture is worked on: a letter costs what a letter costs"""
    d, L, (h, w) = P.den, P.L, P.shape
    x0 = max(0, math.floor((min(p[0] for p in pts) - pad - P.x0) * d))
    y0 = max(0, math.floor((min(p[1] for p in pts) - pad - P.y0) * d))
    x1 = min(w // L.ss, math.ceil((max(p[0] for p in pts) + pad - P.x0) * d))
    y1 = min(h // L.ss, math.ceil((max(p[1] for p in pts) + pad - P.y0) * d))
    was = P.x0, P.y0, P.L, P.shape
    q = np.s_[y0 * L.ss:y1 * L.ss, x0 * L.ss:x1 * L.ss]
    N = vec.Layer(x1 - x0, y1 - y0, L.ss)
    N.c, N.a = L.c[q].copy(), L.a[q].copy()
    P.x0, P.y0, P.L, P.shape = P.x0 + x0 / d, P.y0 + y0 / d, N, N.a.shape
    try:
        yield
    finally:
        L.c[q], L.a[q] = N.c, N.a
        P.x0, P.y0, P.L, P.shape = was


# ================================================================================================= wet paint
def curve(pts, n=7):
    return catmull(pts, False, n) if len(pts) > 2 else pts


def paint(P, strokes, w=3.3, c=WHITE, seed=0, runs=(), a=.97, ink=.62, thick=1., dry=.5):
    with window(P, [p for q in strokes for p in q] + [(x, y + ln) for x, y, ln in runs], w * .5 + 2.6):
        _paint(P, strokes, w, c, seed, runs, a, ink, thick, dry)


def _paint(P, strokes, w=3.3, c=WHITE, seed=0, runs=(), a=.97, ink=.62, thick=1., dry=.5):
    """a brush: rough edge, a ridge of paint along it, streaks of the bristles, a place where it ran out of paint. strokes: lists of points"""
    r = random.Random(seed)
    m = np.zeros(P.shape, np.float32)
    streak = np.zeros(P.shape, np.float32)
    gaps = np.zeros(P.shape, np.float32)
    for q in strokes:
        q = [(x + r.uniform(-.12, .12), y + r.uniform(-.12, .12)) for x, y in curve(q)]
        m = np.maximum(m, P.line(q, w))
        L = len(q)
        nrm = []
        for i in range(L):
            ax, ay = q[max(0, i - 1)]
            bx, by = q[min(L - 1, i + 1)]
            d = math.hypot(bx - ax, by - ay) or 1.
            nrm.append((-(by - ay) / d, (bx - ax) / d))
        for k in range(5):
            o = (k - 2) * w * .19 + r.uniform(-.15, .15)
            t = P.line([(x + n[0] * o, y + n[1] * o) for (x, y), n in zip(q, nrm)], w * .06)
            streak = streak + t * r.choice((-1, -.6, .7, 1))
            if dry and k in (0, 2, 3) and r.random() < dry:                  # out of paint: the wall between the bristles
                e, b = q[-1], q[-2]
                d = math.hypot(e[0] - b[0], e[1] - b[1]) or 1.
                u = ((b[0] - e[0]) / d, (b[1] - e[1]) / d)
                ln = r.uniform(1.6, 4.2) * w / 3.3
                x, y, n = e[0] + nrm[-1][0] * o - u[0] * w * .5, e[1] + nrm[-1][1] * o - u[1] * w * .5, nrm[-1]
                gaps = np.maximum(gaps, P.line([(x, y), (x + u[0] * ln, y + u[1] * ln)], w * .075))
    m = P.rough(m, .17, .8, seed)
    for x, y, ln in runs:
        m = np.maximum(m, P.poly(ribbon([(x, y - 1.), (x, y), (x + .1, y + ln * .5), (x, y + ln)], [w * .30, w * .19, w * .13, w * .16])))
        m = np.maximum(m, P.ball(x, y + ln, w * .19, w * .24))
    cut = np.clip(m * (1 - gaps * .85), 0, 1)
    lay(P, cut, c, seed, a, ink, thick, streak)
    return cut


def lay(P, m, c=WHITE, seed=0, a=.97, ink=.62, thick=1., streak=None):
    """lays a shape down as paint that has not dried yet"""
    s = P.k
    P.ink(m, .5, ink)
    sh = P.L.shift(m, .32 * P.den, .5 * P.den)
    P.fill(np.clip(sh - m, 0, 1), INK, ink * .7)
    hgt = ndimage.gaussian_filter(m, s * .30) * .55 + ndimage.gaussian_filter(m, s * .75) * .45
    ridge = np.clip(m - ndimage.gaussian_filter(m, s * .6), 0, 1) * m * 2.
    gy, gx = np.gradient(hgt)
    lit = -(gx * .55 + gy * .83) * s * -1.
    k = .90 + ridge * .16 * thick + np.clip(lit, -1, 1) * .23 * thick + (0 if streak is None else ndimage.gaussian_filter(streak, s * .05) * .045)
    k = k + (P.noise(3., seed) - .5) * .05
    P.rgb(m, c, np.clip(k, .55, 1.04), a)


# the brush alphabet, 14 x 18: x 0 to 14, the line at 0, up is negative
LET = {
    'A': [[(1.8, -1.6), (4.2, -8.6), (6.5, -16.0)], [(6.7, -16.2), (9.4, -9), (12.1, -1.5)], [(3.7, -6.0), (10.2, -6.5)]],
    'C': [[(11.8, -13.2), (9.6, -15.7), (6.2, -15.9), (3.0, -13), (2.0, -8.4), (3.3, -3.6), (6.8, -1.6), (10, -2.2), (12, -4.4)]],
    'D': [[(2.6, -16), (2.6, -1.6)], [(2.2, -15.8), (6.8, -15.8), (10.8, -12.6), (11.9, -8.2), (10.2, -3.8), (6.6, -1.8), (2.4, -1.7)]],
    'E': [[(2.7, -16), (2.5, -1.6)], [(2.4, -15.8), (11.4, -16.1)], [(2.6, -9), (9.6, -9.4)], [(2.4, -1.8), (11.8, -2.1)]],
    'F': [[(2.7, -16), (2.5, -1.5)], [(2.4, -15.8), (11.8, -16.1)], [(2.6, -8.8), (9.6, -9.2)]],
    'H': [[(2.2, -16.2), (2.4, -1.5)], [(11.8, -16.1), (11.5, -1.6)], [(2.4, -8.5), (11.4, -9.1)]],
    'I': [[(3.4, -15.9), (10.4, -16.1)], [(7, -15.8), (6.9, -1.8)], [(3.2, -1.7), (10.6, -1.9)]],
    'K': [[(2.5, -16.2), (2.5, -1.5)], [(11.6, -16), (3.2, -7.6)], [(5.4, -9.4), (12.1, -1.6)]],
    'L': [[(2.7, -16.2), (2.6, -1.8)], [(2.6, -1.8), (11.9, -2.1)]],
    'N': [[(2.2, -1.5), (2.2, -16.1)], [(2.4, -16), (11.6, -1.8)], [(11.8, -1.6), (11.7, -16.2)]],
    'O': [[(7.4, -16), (3.4, -14), (1.9, -8.8), (3.4, -3.6), (7, -1.6), (10.8, -3.8), (12.1, -8.8), (10.6, -14), (6.4, -16.1)]],
    'P': [[(2.5, -16), (2.5, -1.5)], [(2.4, -15.8), (8, -16), (11.6, -13.6), (11.2, -9.6), (7.6, -7.6), (2.6, -7.6)]],
    'R': [[(2.5, -16), (2.5, -1.5)], [(2.4, -15.8), (8, -16), (11.4, -13.6), (10.8, -9.8), (7.4, -8.2), (2.6, -8.2)], [(6.6, -8.2), (12, -1.6)]],
    'S': [[(11.6, -13.8), (9.2, -16), (5.2, -15.9), (2.6, -13.4), (3.8, -10.4), (7.4, -9), (11, -7), (11.4, -3.8), (8.6, -1.6), (4.6, -1.7), (2, -3.8)]],
    'T': [[(1.5, -15.8), (12.5, -16.1)], [(7, -15.8), (6.9, -1.5)]],
    'U': [[(2.3, -16.2), (2.2, -6.6), (3.8, -2.6), (7, -1.6), (10.4, -2.8), (11.8, -6.8), (11.8, -16.2)]],
    'V': [[(1.8, -16.2), (6.9, -1.7)], [(6.9, -1.7), (12.3, -16.2)]],
    'Y': [[(1.9, -16.2), (6.9, -8.6)], [(12.2, -16.2), (6.9, -8.6)], [(7, -8.8), (6.8, -1.5)]],
    'G': [[(11.8, -13.2), (9.6, -15.7), (6.2, -15.9), (3.0, -13), (2.0, -8.4), (3.3, -3.6), (6.8, -1.6), (11.4, -2.6), (11.6, -7.8), (7.6, -7.8)]],
    'M': [[(2, -1.5), (2.5, -16)], [(2.6, -16), (7.2, -6.6), (11.8, -16)], [(11.9, -16), (12.5, -1.5)]]}
RUNS = {'A': [(1.9, -.6, 2.6)], 'C': [(6.6, -.5, 3.2)], 'D': [(5, -.6, 2.2)], 'E': [(4.4, -.6, 3.4), (9.8, -.8, 1.6)], 'F': [(9.4, -14.6, 3.2)], 'H': [(2.4, -.4, 3.2), (7, -7.4, 3.4)],
        'I': [(7.6, -.6, 2.8)], 'K': [(2.6, -.4, 2.8)], 'L': [(8.8, -.6, 3.2)], 'N': [(11.8, -.6, 2.8)], 'O': [(7.6, -.4, 3.0)], 'P': [(8.4, -6.4, 3.8)], 'R': [(2.6, -.4, 2.4)],
        'S': [(6.4, -.4, 3.2)], 'T': [(3.2, -14.6, 3.4), (7, -.4, 2.0)], 'U': [(7, -.4, 3.4)], 'V': [(6.9, -.4, 2.6)], 'Y': [(6.9, -.4, 3.0)]}
ORDER = 'ACDEFHIKLNOPRSTUVY'


def letter(P, t, x=0., y=0., k=1., c=WHITE, w=3.3, rot=0., seed=None, runs=True, wide=1., **kw):
    s, q = math.sin(rot), math.cos(rot)

    def f(p):
        a, b = p[0] * k * wide, p[1] * k
        return x + a * q - b * s, y + a * s + b * q
    return paint(P, [[f(p) for p in st] for st in LET[t]], w * k, c, ord(t) * 7 + 3 if seed is None else seed,
                 [(*f(r[:2]), r[2] * k) for r in RUNS.get(t, [])] if runs else (), **kw)


def wall_letters():
    pics = []
    for t in ORDER:
        P = Pen(-1.5, 15.5, -19.5, 5.5, 5)
        letter(P, t)
        pics.append(P.image())
    return pics, 5, 7.5, 97.5


# ================================================================================================= the eight words
LIGHT = dict(oq='#f0d4d6', cm='#fbf4e8', iy='#b9c3e0', nm='#f2dcf6', ul='#efe6c8', fr='#d8e6e8', bw='#f4d8dc', up='#ddd0ee')     # what the lamps of a street do to white


def lit(im, c):
    a = np.asarray(im).astype(np.float32)
    a[..., :3] *= np.array(vec.C(c), np.float32) / 255.
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


def whole(P, c):
    return [lit(P.image(), c)], P.den, -P.x0 * P.den, -P.y0 * P.den


def ground(P, m, c, seed=0, ink=.75, vary=.10, runs=()):
    """a coat of paint under the letters: uneven, rolled on"""
    for x, y, ln in runs:
        m = np.maximum(m, P.poly(ribbon([(x, y - 1.4), (x, y), (x, y + ln)], [1.5, .8, .55])))
        m = np.maximum(m, P.ball(x, y + ln, .62, .8))
    P.ink(m, .55, ink)
    k = 1. + (P.noise(9., seed) - .5) * vary * 1.4 + (P.noise(1.2, seed + 1, (6., 1.)) - .5) * vary * .8
    e = np.clip(m - ndimage.gaussian_filter(m, P.k * .8), 0, 1) * m
    P.rgb(m, c, k + e * .22, .97)
    return m


def patch(P, x0, y0, x1, y1, seed=0, wob=1.6):
    r = random.Random(seed)
    top = [(x0 + (x1 - x0) * i / 9, y0 + r.uniform(-wob, wob)) for i in range(10)]
    bot = [(x1 - (x1 - x0) * i / 9, y1 + r.uniform(-wob, wob)) for i in range(10)]
    return P.rough(P.poly(catmull(top + [(x1 + r.uniform(0, wob), (y0 + y1) / 2)] + bot + [(x0 - r.uniform(0, wob), (y0 + y1) / 2)], True, 5)), .3, .8, seed)


def hand(P, x, y, c, k=1., rot=0., a=.95):
    """a child's hand, dipped"""
    m = P.ball(x, y, 1.7 * k, 1.8 * k)
    for i, (g, ln) in enumerate(((-1.25, 2.6), (-.45, 3.5), (.05, 3.7), (.5, 3.5), (1.05, 3.0))):
        g += rot
        m = np.maximum(m, P.line([(x + math.sin(g) * 1.0 * k, y - math.cos(g) * 1.0 * k), (x + math.sin(g) * ln * k, y - math.cos(g) * ln * k)], .95 * k))
    return P.fill(m * np.clip(P.noise(.7, int(x * 7)) * 1.6 + .25, 0, 1), c, a)


def word_home():
    """the kids of the Chain Lot. The H has a roof now, the O is a ball"""
    P = Pen(-10, 120, -46, 12, 4)
    ground(P, patch(P, -5.5, -25, 110, 4.6, 5), '#5fa9cf', 1, runs=((9, 4, 3.5), (66, 4.4, 5), (101, 4, 2.6)))
    g = P.rough(P.poly([(-6, 4.4), (-6, 1.2)] + [(-6 + i * 4, .9 + math.sin(i * 1.7) * .7) for i in range(30)] + [(111, 1.4), (110.6, 4.6)]), .25, .7, 3)
    P.fill(g, '#5b9a48')
    r = random.Random(4)
    for i in range(70):
        x = r.uniform(-5, 110)
        P.fill(P.line([(x, 2.4), (x + r.uniform(-.8, .8), r.uniform(-1.4, .4))], .45), r.choice(('#4a8a3c', '#7cba58', '#3f7a3a')))
    letter(P, 'H')                                                       # theirs
    roof = [[(-2.6, -17.6), (7, -28.2)], [(7, -28.2), (16.6, -17.6)]]
    paint(P, [[(12.6, -28.4), (12.6, -24)]], 2.8, '#c8503a', 8, dry=0)
    paint(P, roof, 3.0, '#e2453a', 9, [(16.2, -16.6, 2.6)], dry=.3)
    P.fill(P.line(curve([(12.6, -31), (14.8, -33.4), (12.8, -36), (15.8, -38.4), (19.6, -37.6)]), 1.1), '#f4f0f4', .9)
    for x, y, c, k, t in ((4.8, -4.6, '#f2b63c', .62, -.2), (9.4, -12.6, '#e8534a', .62, .3), (11.6, -4.4, '#4a6ad8', .55, .1), (2.6, -12.8, '#4caf50', .5, -.4)):
        hand(P, x, y, c, k, t)
    # the O: a ball that has just come down
    x, y, q = 26.6, -9.6, 9.4
    m = P.rough(P.ball(x, y, q), .14, 1.2, 5)
    lay(P, m, '#ec8a35', 3, thick=.8)
    P.fill(P.L.shift(m, 1.6 * 4, 2.0 * 4) * 0 + np.clip(m - P.ball(x - 1.6, y - 1.8, q), 0, 1), '#c8622a', .75)
    for q_ in ([(x - 9.2, y + .4), (x, y - 1.2), (x + 9.2, y + .2)], [(x - .6, y - 9.2), (x + .8, y), (x - .4, y + 9.2)], [(x - 6, y - 7), (x - 2.8, y), (x - 6, y + 7)], [(x + 6, y - 7), (x + 2.9, y), (x + 6.2, y + 6.8)]):
        P.fill(P.line(curve(q_), .95) * m, '#4a2430', .95)
    P.fill(P.ball(x - 3.6, y - 5.2, 1.9, 1.1, -35), '#ffe0b0', .9)
    for i, h in enumerate((-23.8, -26.6, -25)):
        P.fill(P.line(curve([(x - 5 + i * 5, h + 2.4), (x - 4.4 + i * 4.4, h), (x - 3.6 + i * 3.8, h + 2.2)]), .7), WHITE, .85)
    letter(P, 'M', 37.6, .2, 1.05, '#f5c33a', 3.9, -.05, wide=1.25)
    letter(P, 'E', 57, -.4, 1.06, '#ef5a70', 3.9, .06)
    # everybody who lives here
    sun = P.ball(99, -23.4, 4.6)
    for i in range(9):
        t = math.pi * (.10 + i * .225)
        P.fill(P.line([(99 + math.cos(t) * 6.2, -23.4 + math.sin(t) * 6.2), (99 + math.cos(t) * 8.6, -23.4 + math.sin(t) * 8.6)], 1.), '#ffd84a')
    lay(P, sun, '#ffd23c', 2, thick=.6)
    for sx in (-1.5, 1.5):
        P.fill(P.ball(99 + sx, -24.2, .5, .7), INK)
    P.fill(P.line(curve([(97.0, -22.4), (99, -20.9), (101, -22.4)]), .6), INK)
    for i, (x, h, c, hair) in enumerate(((77.5, 13.5, '#e8534a', '#2a1a24'), (85, 10.4, '#6a4ab8', '#8a4a24'), (91.4, 15.6, '#2f8a78', '#2a1a24'), (99.2, 8.6, '#f08a2a', '#e8c04a'))):
        body = P.poly([(x - 1.1, -h * .62), (x + 1.1, -h * .62), (x + 2.7, -h * .2), (x - 2.7, -h * .2)])
        for a in ([(x - .9, -h * .2), (x - 1.2, .8)], [(x + .9, -h * .2), (x + 1.2, .8)], [(x - .8, -h * .55), (x - 3.6, -h * .46 - (i % 2) * 2.4)], [(x + .8, -h * .55), (x + 3.6, -h * .46 - (i % 2) * 2.4)]):
            P.fill(P.line(a, 1.7), INK, .8)
            P.fill(P.line(a, .85), '#f0c8a0')
        P.ink(body, .4, .8)
        P.fill(body, c)
        head = P.ball(x, -h * .78, 2.5)
        P.ink(head, .4, .8)
        P.fill(head, ('#e8b088', '#b87a50', '#f2caa2', '#8a5638')[i])
        P.fill(np.clip(P.ball(x, -h * .78 - .3, 2.7) - P.box(x - 4, -h * .78 - .7, x + 4, 4), 0, 1), hair)
        for sx in (-.9, .9):
            P.fill(P.ball(x + sx, -h * .78 + .1, .33), INK)
        P.fill(P.line(curve([(x - .8, -h * .78 + 1.0), (x, -h * .78 + 1.5), (x + .8, -h * .78 + 1.0)]), .32), INK)
    for x in (72.6, 105.6, 34.8):                                           # flowers
        P.fill(P.line([(x, 1.8), (x, -3.6)], .6), '#3f7a3a')
        for t in range(5):
            P.fill(P.ball(x + math.cos(t * 1.257) * 1.1, -4.4 + math.sin(t * 1.257) * 1.1, .85), '#ff9ab8' if x != 105.6 else '#ffffff')
        P.fill(P.ball(x, -4.4, .7), '#ffd23c')
    return whole(P, LIGHT['oq'])


def word_lamp():
    """Kiki: the T is the lamp in her mural now. It was a good T"""
    P = Pen(-27, 43, -34, 46, 4)
    # night, sprayed on
    r = random.Random(3)
    m = np.zeros(P.shape, np.float32)
    for i in range(46):
        t = i / 46 * 2 * math.pi
        m = np.maximum(m, P.ball(7 + math.cos(t) * r.uniform(17, 23), 9 + math.sin(t) * r.uniform(19, 25), r.uniform(5, 8.5)))
    m = np.maximum(m, P.box(-12, -12, 26, 32))
    m = ndimage.gaussian_filter(P.rough(m, .5, 1.4, 2), P.k * .45)
    m = m * (1 - P.box(-30, 40.4, 50, 50))
    X, Y = P.grid()
    up = np.clip((Y + 20) / 60, 0, 1)
    for c, a in (('#2b2a78', 1.), ('#7a3f9e', None), ('#e0608a', None)):
        P.fill(m * (1. if a else np.clip(up * 1.3 - (.15 if c == '#7a3f9e' else .75), 0, 1)), c, .97)
    P.fill(m * np.clip(P.noise(.5, 5) - .82, 0, 1) * 4, '#8a7ad0', .5)
    d = np.hypot(X - 7, (Y + 10) * 1.1)
    P.fill(m * np.clip(1 - d / 21, 0, 1) ** 1.4, '#ffc85a', .85)
    cone = P.poly([(-2, -9), (16, -9), (28, 40), (-14, 40)])
    P.fill(ndimage.gaussian_filter(cone, P.k * .6) * m * np.clip(1.1 - (Y + 9) / 60, .2, 1), '#ffd878', .42)
    for x, y, q in ((-11, -17, 1.5), (24, -18.5, 1.2), (30, -6, 1.6), (-16, -3, 1.1), (27, 7, 1.0), (-13, 12, 1.4)):
        P.fill(P.poly(vec.star_pts(x, y, q * 1.5, q * .55, 4)) * np.clip(m * 2, 0, 1), '#fff4c8')
    pave = P.poly([(-20, 38.2), (34, 37.4), (35, 41), (-20, 41)]) * np.clip(m * 3, 0, 1)
    P.fill(pave, '#3f2f6a')
    # the post goes on where the T stopped
    post = np.maximum(P.box(5.7, -3, 8.3, 36), P.poly([(4.2, 30), (9.8, 30), (11.4, 38.6), (2.6, 38.6)]))
    post = np.maximum(post, np.maximum(P.box(4.6, 26.4, 9.4, 28.4, .8), P.box(4.8, 3.4, 9.2, 5, .7)))
    lay(P, P.rough(post, .10, 1.2, 3), '#27c4c0', 4, thick=.9)
    P.fill(P.line([(6.5, 1), (6.4, 35)], .5), '#b4fff0', .9)
    letter(P, 'T')
    for x in (1.5, 12.5):                                                   # two lamps hang from its arms
        P.fill(P.line([(x, -14.4), (x, -11.6)], .9), INK)
        glow = P.ball(x, -8.2, 3.0, 3.4)
        P.fill(ndimage.gaussian_filter(P.ball(x, -8.2, 5.2), P.k * 1.1), '#fff0a8', .7)
        P.ink(glow, .5)
        P.fill(glow, '#ffe27a')
        P.fill(P.ball(x - .5, -8.6, 1.5, 1.9), '#fffbe0')
        cap = P.poly([(x - 2.8, -10.6), (x + 2.8, -10.6), (x + 1.2, -12.8), (x - 1.2, -12.8)])
        P.ink(cap, .45)
        P.fill(cap, '#27c4c0')
    for q in ([(7, -18), (7, -23)], [(4.4, -20.4), (7, -18), (9.6, -20.4)]):
        P.fill(P.line(curve(q), 1.9), INK)
        P.fill(P.line(curve(q), 1.0), '#27c4c0')
    star = P.poly(vec.star_pts(7, -25.4, 3.2, 1.4, 5, -90))
    P.ink(star, .5)
    P.fill(star, '#ff7ab0')
    # somebody who has time
    def part(p, c, w=.45):
        P.ink(p, w)
        P.fill(p, c)
        return p
    part(P.poly(catmull([(14.6, 22), (18.2, 22.6), (14.0, 31), (11.6, 38.2), (9.4, 38), (11.4, 30)], True, 4)), '#2a5ac8')
    part(P.poly(catmull([(13.4, 22), (17.6, 22), (18.6, 30), (15.4, 37.8), (13.2, 37.6), (14.6, 30)], True, 4)), '#3a78e8')
    part(P.poly([(9.0, 37.2), (12.4, 37.6), (12.6, 39.2), (7.6, 39.2)]), '#fff4e0')
    part(P.poly([(13.0, 37.2), (16.2, 37.4), (18.4, 39.2), (12.8, 39.2)]), '#fff4e0')
    coat = part(P.poly(catmull([(11.0, 10.2), (15.8, 9.6), (18.8, 13), (19.6, 24.4), (12.6, 24.8), (10.8, 18)], True, 4)), '#ff5a96')
    P.fill(np.clip(coat - P.L.shift(coat, -1.5 * 4, -.4 * 4), 0, 1), '#c02a78', .9)
    part(P.poly(catmull([(15.6, 11.4), (18.6, 13.2), (19.4, 18.4), (15.8, 21.2), (14.6, 19.6), (16.6, 17.6)], True, 4)), '#ff7ab0')
    head = part(P.ball(12.8, 5.8, 3.5, 3.8, -8), '#a8623c')
    P.fill(np.clip(head - P.ball(11.8, 5.2, 3.4, 3.8), 0, 1), '#7a3f34')
    part(P.poly(catmull([(7.4, 3.2), (9.8, 2.2), (10.2, -.8), (15.2, -1.8), (16.6, 1.4), (18.6, 2.0), (13, 4.0)], True, 4)), '#ffd23c')
    P.fill(P.line([(9.9, 2.2), (16.7, 1.2)], .9), '#e8486a')
    P.fill(P.line([(10.2, 6.0), (11.5, 5.8)], .5), INK)
    P.fill(P.line(curve([(10.0, 7.9), (11.2, 8.5), (12.2, 8.0)]), .45), INK)
    # a cat, because she always paints one
    cat = np.maximum(P.poly(catmull([(23.4, 39), (22.6, 35.6), (24.4, 33), (27.4, 34.6), (28.4, 39)], True, 4)), P.ball(24.2, 32, 2.1))
    cat = np.maximum(cat, np.maximum(P.poly([(22.4, 31), (22.6, 28.4), (24.2, 30.2)]), P.poly([(24.4, 30.2), (26.0, 28.6), (26.2, 31.2)])))
    cat = np.maximum(cat, P.line(curve([(28, 38.4), (31.4, 37.6), (31.0, 34.4)]), 1.2))
    part(cat, '#ffb03a')
    P.fill(P.ball(23.4, 31.9, .35) + P.ball(25.0, 31.9, .35), INK)
    P.fill(P.text('KIKI', MARK, 4.6, -14, 32.4), INK, .9)
    P.fill(P.text('KIKI', MARK, 4.6, -14.3, 32.0), '#7af0e4')
    P.fill(P.text('AGAIN', MARK, 4.0, -14.0, 36.9), INK, .9)
    P.fill(P.text('AGAIN', MARK, 4.0, -14.3, 36.5), '#ff9ac8')
    return whole(P, LIGHT['cm'])


def leaf(P, m, seed=0):
    """gold: sheets that overlap, a light that runs across"""
    X, Y = P.grid()
    k = .92 + .30 * np.exp(-((X * .8 + Y * 1.4 + 6) % 27 - 9) ** 2 / 16.) + (P.noise(3.4, seed) - .5) * .20
    q = ((X + 40) % 5.2 < .22) | ((Y + 40) % 5.6 < .2)
    P.rgb(m, '#e2a932', np.where(q, k * .80, k) - .0 * Y)
    P.fill(m * np.clip(-(Y + 11) / 9, 0, 1), '#fff0b0', .55)


def word_agnes():
    """the fitter, with a ruler, on the tender of the engine that carries the name"""
    P = Pen(-9, 117, -27, 9, 5)
    w = 110
    q = lambda e, n=2.6: [(-5 + e + n, -23 + e), (w - e - n, -23 + e), (w - e - n, -23 + e + n), (w - e, -23 + e + n), (w - e, 4.6 - e - n), (w - e - n, 4.6 - e - n), (w - e - n, 4.6 - e),
                          (-5 + e + n, 4.6 - e), (-5 + e + n, 4.6 - e - n), (-5 + e, 4.6 - e - n), (-5 + e, -23 + e + n), (-5 + e + n, -23 + e + n)]
    m = P.box(-6, -24, w + 1, 5.6, .8)
    P.ink(m, .7)
    X, Y = P.grid()
    P.rgb(m, '#1f5a50', 1.12 - (Y + 24) / 60 + (P.noise(8, 3) - .5) * .12)
    P.fill(P.box(-5.4, -23.6, w + .4, -23, .2), '#6aa898', .8)
    P.fill(P.L.stroke(P.t(q(1.4)), 1.15 * P.den, closed=True), '#14352f')
    P.fill(P.L.stroke(P.t(q(1.4)), .8 * P.den, closed=True), '#e8b23c')
    P.fill(P.L.stroke(P.t(q(2.7)), .32 * P.den, closed=True), '#c8423a')
    for y in (-17.0, .3):                                                    # his chalk lines. He forgot nothing else in forty years
        P.fill(P.line([(-1.6, y), (105.4, y)], .22) * (P.noise(.6, 2) > .35), '#e8f0e8', .75)
    letter(P, 'A', runs=False, a=1., ink=.8)                                 # theirs looks out from under the gold
    a = [[(1.9, -1.5), (6.7, -15.9)], [(6.7, -15.9), (12.0, -1.5)], [(4, -6.2), (10, -6.2)]]
    g = np.max([P.line(s, 2.7) for s in a], 0)
    for x in (1.9, 12.0):
        g = np.maximum(g, P.box(x - 2.0, -1.5, x + 2.0, 0))
    P.fill(np.clip(P.wide(g, .32) - g, 0, 1), '#3a1c18')
    leaf(P, g, 1)
    x = 15.4
    for i, t in enumerate('GNES'):
        size = 23.6
        a = P.text(t, SLAB, size, x, 0)
        box = np.where(a.max(0) > .5)[0]
        have, want = (box[-1] - box[0]) / P.k, (13.4, 14.6, 12.0, 11.6)[i]
        q = np.clip(box[0] + (np.arange(P.shape[1]) - box[0]) * have / want, 0, P.shape[1] - 1)       # a sign painter's letters are as wide as the board allows
        a, have = a[:, q.astype(int)], want
        P.fill(P.L.shift(a, .9 * P.den, .9 * P.den), '#0e2824')
        P.fill(P.wide(a, .42), '#3a1c18')
        leaf(P, a, i + 2)
        x += have + 1.05
    P.fill(P.ball(-1.8, -20.0, .7) + P.ball(107.8, -20, .7) + P.ball(-1.8, 1.7, .7) + P.ball(107.8, 1.7, .7), '#e8b23c')
    for t, y, h in (('NOT FOR', -10.2, 5.8), ('SALE', -.6, 9.6)):              # the bank had asked
        a = P.text(t, SLAB, h, 89.6, y, 'ms')
        P.fill(P.L.shift(a, .5 * P.den, .5 * P.den), '#0e2824')
        P.fill(a, '#f0c050')
    P.fill(P.box(73.4, -15.4, 73.9, -1.4), '#e8b23c')
    return whole(P, '#c6cce0')


def word_sorry():
    """Sal, on the glass of his own shop, from the left. There was more to say than window"""
    P = Pen(-4, 106, -25, 14, 5)
    red, cr = '#e8402e', '#fff4dc'

    def let(t, x, h, y=0., rot=0., c=cr):
        k = h / 17.6
        letter(P, t, x, y, k, c, 3.5 if h > 8 else 3.0, rot, seed=int(x * 13), runs=False, ink=.95, dry=.35 if h > 8 else 0, thick=.8 if h > 8 else .4, wide=.70)
        return x + k * {'I': 11.2, 'T': 13.8, 'L': 12.6}.get(t, 14.0) * .72 + .35
    x = 14.8
    r = random.Random(2)
    letter(P, 'S', ink=.95)
    y = .0
    for word, h0, h1 in (('ORRY', 14.2, 11.6), ('IT', 10.8, 10.2), ('TOOK', 9.6, 8.0), ('SO', 7.6, 7.2)):
        n = len(word)
        for i, t in enumerate(word):
            h = h0 + (h1 - h0) * i / max(1, n - 1)
            x = let(t, x, h * .98, y - (0 if h > 9 else .4), r.uniform(-.05, .05))
        x += 2.0 if h > 9 else 1.7
    e = x - .4
    for i, t in enumerate('LONG'):                                             # round the corner
        let(t, e + (0, 1.0, 1.0, .2)[i] + .3, (6.6, 6.2, 6.0, 5.8)[i], -12.4 + i * 7.0 + .4, (.08, .0, -.06, .05)[i], cr)
    # a tomato red line under it that starts proudly
    q = curve([(1, 3.6), (20, 2.7), (46, 2.9), (70, 2.0)], 8)
    m = P.rough(P.poly(ribbon(q, [1.0 - .72 * i / (len(q) - 1) for i in range(len(q))])), .14, .8, 2)
    P.ink(m, .45, .8)
    P.fill(m, red)
    # signed with a slice
    s = P.poly([(2.2, 5.6), (12.4, 5.0), (8.0, 12.2)])
    P.ink(s, .6)
    P.fill(s, '#ffcf5a')
    P.fill(P.line([(2.2, 5.8), (12.4, 5.2)], 1.6), '#c87a3a')
    for a, b in ((5.4, 7.7), (9.4, 7.3), (7.9, 9.7)):
        P.fill(P.ball(a, b, .85), red)
    return whole(P, LIGHT['nm'])


def word_kettle():
    """three Moles and one who held the string. Two boards out of Tunnel 12"""
    P = Pen(-7, 154, -47, 8, 4)
    r = random.Random(5)
    for x in (9, 137):                                                       # two chains
        for i in range(8):
            m = P.ball(x + (.0 if i % 2 else .0), -21.6 - i * 2.9, 1.0 if i % 2 else .5, 1.9)
            P.ink(m, .45)
            P.fill(m, '#8a8f92' if i % 2 else '#6a6f76')
    for i, (y0, y1) in enumerate(((-22.6, -8.6), (-8.2, 5.2))):
        m = P.rough(P.box(-4.6 + i * .6, y0, 146.6 - i * 1.1, y1, .7), .12, 1.4, i)
        P.ink(m, .7)
        k = 1 + (P.noise(1.0, 8 + i, (14., 1.)) - .5) * .30 + (P.noise(12, i) - .5) * .14
        P.rgb(m, '#2f5648', k)
        P.fill(np.clip(m - P.L.shift(m, 0, .7 * 4), 0, 1), '#7aa890', .8)
        P.fill(np.clip(m - P.L.shift(m, 0, -.9 * 4), 0, 1), '#152c28', .8)
        for j in range(16):
            x = r.uniform(-3, 144)
            P.fill(P.line([(x, r.uniform(y0 + 2, y1 - 2)), (x + r.uniform(2, 7), r.uniform(y0 + 2, y1 - 2))], .25), '#8a6a48', .5)
    for x in (9, 137):
        P.ink(P.ball(x, -19.8, 1.2), .4)
        P.fill(P.ball(x, -19.8, 1.2), '#c0b8a8')
    for y in (-17.8, .4):
        P.fill(P.line([(-2, y), (143.5, y)], .28) * (P.noise(.5, 3) > .3), '#c8dcd0', .7)
    for i in range(12):                                                       # one mark for every letter, with a square
        P.fill(P.line([(.2 + i * 12.95, -18.8), (.2 + i * 12.95, -16.8)], .25), '#c8dcd0', .7)
    letter(P, 'K', ink=.8)
    x = 13.6
    for i, t in enumerate("ETTLE'S ON"):
        if t == "'":
            paint(P, [[(x + 1.5, -16.2), (x + 1.1, -12.4)]], 2.6, '#fff0cc', 3, dry=0)
            x += 4.2
            continue
        if t == ' ':
            x += 6.8
            continue
        letter(P, t, x, 0, .995, '#fff0cc', 3.0, 0., seed=40 + i, runs=False, dry=0, wide=.90, ink=.8)
        x += 13.15
    # the kettle itself, at the end of the shelf
    kx, ky = 63.5, -23.2
    body = P.poly(catmull([(kx - 6.2, ky - .6), (kx - 5.6, ky - 5.6), (kx - 2.8, ky - 8.4), (kx + 2.8, ky - 8.4), (kx + 5.6, ky - 5.6), (kx + 6.2, ky - .6), (kx + 4.8, ky + .8), (kx - 4.8, ky + .8)], True, 4))
    spout = P.poly([(kx - 5.2, ky - 2.6), (kx - 10.4, ky - 7.6), (kx - 9.2, ky - 8.6), (kx - 4.6, ky - 5.8)])
    hdl = P.line(curve([(kx - 4.2, ky - 8), (kx - 3.4, ky - 12.4), (kx + 3.4, ky - 12.4), (kx + 4.2, ky - 8)]), 1.2)
    P.ink(hdl, .5)
    P.fill(hdl, '#3a2a28')
    both = np.maximum(body, spout)
    lay(P, both, '#d8452f', 6, 1., .95, .8)
    P.fill(np.clip(body - P.ball(kx - 1.6, ky - 5.2, 6.4, 6.0), 0, 1), '#9a2a2c', .8)
    P.fill(P.ball(kx - 2.6, ky - 5.8, 1.0, 1.9, 20), '#ffc8b0', .9)
    P.ink(P.ball(kx, ky - 9.1, 1.0), .4)
    P.fill(P.ball(kx, ky - 9.1, 1.0), '#ffd23c')
    st = curve([(kx - 10.6, ky - 9.6), (kx - 12.6, ky - 12.4), (kx - 10.2, ky - 15), (kx - 12.8, ky - 18.4), (kx - 10.8, ky - 21)])
    sm = P.poly(ribbon(st, [.6 + 1.0 * math.sin(math.pi * i / (len(st) - 1)) for i in range(len(st))]))
    P.fill(P.wide(sm, .4), INK, .35)
    P.fill(sm, '#f4f4ee', .92)
    return whole(P, LIGHT['ul'])


def chalk(P, pts, w, c, seed=0, a=.95, ink=0.):
    with window(P, pts, w * .5 + 1.6):
        _chalk(P, pts, w, c, seed, a, ink)


def _chalk(P, pts, w, c, seed=0, a=.95, ink=0.):
    """dust that holds on to the ground in some places and not in others"""
    m = P.rough(P.line(pts, w), .16, .5, seed)
    g = np.clip(P.noise(.30, seed + 3) * 1.5 + P.noise(1.1, seed + 9) * .8 - .42, 0, 1)
    if ink:
        P.fill(P.wide(m, .4), INK, ink)
    P.fill(m * g, c, a)
    return m


def word_nico():
    """Josie, chalk. The house is to scale"""
    P = Pen(-7, 92, -43, 9, 4)
    m = P.rough(P.poly([(-4, -40), (88.6, -39.4), (88, 5.4), (-4.4, 5)]), .14, 1.6, 2)
    P.ink(m, .6)
    P.rgb(m, '#26404a', 1 + (P.noise(7, 1) - .5) * .34 + (P.noise(1.4, 4, (8, 1)) - .5) * .2)
    P.fill(P.noise(11, 8) * m * np.clip(P.noise(3, 6, (3, 1)) - .35, 0, 1), '#b8d0d4', .45)          # wiped with a sleeve
    P.fill(np.clip(m - P.wide(1 - m, .0) * 0 - P.L.ero(m, .9 * 4), 0, 1), '#7a5a3c')
    P.ink(P.L.ero(m, .9 * 4), .3)
    letter(P, 'N')
    for i, (t, c) in enumerate(zip('ICO', ('#ffd84a', '#ff9ac0', '#8ae0ff'))):
        for st in LET[t]:
            f = [(15.2 + (0, 12.2, 26.4)[i] + x * .95 * (.92 if t == 'I' else 1), y * (1.0, 1.06, .96)[i] - (0, -.6, .8)[i]) for x, y in curve(st)]
            for q in range(2):
                chalk(P, [(x + q * .7, y + q * .4) for x, y in f], 2.0, c, i * 5 + q)
    # the house, with everybody in it, and him
    hx, hy, W = 70, 1.4, '#f4f6ee'
    for q in ([(hx, hy), (hx, hy - 13), (hx + 7.4, hy - 19.4), (hx + 14.6, hy - 13), (hx + 14.4, hy), (hx - .4, hy)], [(hx - 1.4, hy - 12.2), (hx + 7.4, hy - 20.2), (hx + 16, hy - 12.4)]):
        chalk(P, q, 1.15, W if len(q) > 3 else '#ff9a7a', 3)
    chalk(P, [(hx + 5.6, hy), (hx + 5.6, hy - 6), (hx + 9.4, hy - 6), (hx + 9.4, hy)], .9, '#ffd84a', 5)
    for a in (2.2, 10.6):
        chalk(P, [(hx + a, hy - 8.4), (hx + a, hy - 11), (hx + a + 2.4, hy - 11), (hx + a + 2.4, hy - 8.4), (hx + a, hy - 8.4)], .7, '#ffd84a', 6)
    x, top = 61.6, -36
    chalk(P, [(x, top + 5.8), (x + 1.2, top + 24)], 7.6, '#ffc02e', 7, .9)                                 # the yellow jacket
    chalk(P, [(x - 2.4, top + 24), (x - 2.8, top + 36.6), (x - 5.2, top + 36.8)], 1.8, '#5a9af0', 8)
    chalk(P, [(x + 3.6, top + 24), (x + 4.6, top + 36.6), (x + 7, top + 36.8)], 1.8, '#5a9af0', 9)
    chalk(P, [(x - 3.4, top + 8.6), (x - 10, top + 16.4), (x - 11, top + 12.4)], 1.9, '#ffc02e', 10)
    chalk(P, [(x + 3.6, top + 8.6), (x + 14, top + 13.0)], 1.9, '#ffc02e', 11)                              # his hand is on the roof
    head = [(x + math.cos(t * .4488) * 3.9, top + 1.6 + math.sin(t * .4488) * 3.8) for t in range(15)]
    P.fill(P.poly(head), '#26404a')
    chalk(P, [(x - 1.8, top + 1.8), (x + 1.8, top + 2.0)], 5.4, '#eeb48c', 12, 1.)
    chalk(P, head, .9, W, 13)
    for a in range(7):
        t = math.pi * (1.02 + a * .16)
        chalk(P, [(x + math.cos(t) * 3.4, top + 1.4 + math.sin(t) * 3.4), (x + math.cos(t) * (6.0 if a % 2 else 5.0), top + 1.2 + math.sin(t) * (6.0 if a % 2 else 5.0))], 1.5, '#b98cf0' if a % 2 else '#8f6ad8', a)
    chalk(P, [(x - 3.8, top + .2), (x + 3.8, top + .1)], 1.2, '#ff5a4a', 14)
    P.fill(P.ball(x - 1.3, top + 2, .5) + P.ball(x + 1.5, top + 2, .5), '#1c2a30')
    P.fill(P.line(curve([(x - 1.8, top + 3.6), (x, top + 4.6), (x + 2.0, top + 3.4)]), .55), '#1c2a30')
    # she signs with herself, at the size she has
    x = 88 - 5.6
    chalk(P, [(4, -26), (8, -30), (12, -26), (8, -29.8), (8, -22)], .0001, W)
    s = [(8 + math.cos(t * .785) * 4.2, -30 + math.sin(t * .785) * 4.2) for t in range(9)]
    chalk(P, s, 1.1, '#ffd84a', 21)
    for t in range(8):
        a = t * .785 + .2
        chalk(P, [(8 + math.cos(a) * 5.8, -30 + math.sin(a) * 5.8), (8 + math.cos(a) * 8.0, -30 + math.sin(a) * 8.0)], .9, '#ffd84a', 22 + t)
    for bx, by in ((24, -31), (34, -34), (43, -30)):
        chalk(P, curve([(bx - 3.4, by - 1.2), (bx - 1.6, by - 2.4), (bx, by), (bx + 1.8, by - 2.4), (bx + 3.4, by - 1)]), .8, W, int(bx))
    P.fill(P.text('by JOSIE', MARK, 5.4, 20, -20.6), '#ff9ac0', .85)
    return whole(P, LIGHT['fr'])


def word_come():
    """Birdie, who has painted signs for forty years and never owned a level"""
    P = Pen(-10, 100, -33, 18, 4)
    rot = -.075
    R = lambda pts: [(x * math.cos(rot) - (y + 9) * math.sin(rot), -9 + x * math.sin(rot) + (y + 9) * math.cos(rot)) for x, y in pts]
    b = P.rough(P.poly(R([(-6, -21.4), (80, -22), (93, -8.6), (80, 5), (-6.6, 4.4), (-4.6, -4), (-7.2, -11)])), .15, 1.2, 4)
    P.fill(P.L.shift(b, 1.4 * 4, 2.2 * 4), INK, .30)
    P.ink(b, .75)
    X, Y = P.grid()
    v = Y - X * rot
    gr = P.noise(1., 9, (16., .9))
    P.rgb(b, '#2c7f8c', 1 + (gr - .5) * .30 + (P.noise(9, 2) - .5) * .2)
    worn = np.clip(P.noise(2.0, 14, (5., .6)) - .74, 0, 1) * 5 * b
    P.fill(worn, '#b98a5c', .85)
    P.fill(P.line(R([(-6, -8.6), (90, -9.2)]), .45), '#123f4a', .9)
    P.fill(np.clip(b - P.L.shift(b, 0, .8 * 4), 0, 1), '#8ad0d0', .7)
    P.fill(np.clip(b - P.L.shift(b, 0, -1.0 * 4), 0, 1), '#123f4a', .8)
    letter(P, 'C')
    for t, x, y, k, a in (('O', 14.6, -.6, .94, .05), ('M', 28.0, -2.6, .98, -.12), ('E', 43.4, -3.0, 1.0, .07), ('I', 59.2, -4.2, 1.0, -.09), ('N', 69.6, -6.0, .93, .10)):
        letter(P, t, x, y, k, '#ffffff', 3.4, a, wide=.98 if t != 'M' else .95, dry=.6)
    for x, y in ((-2.6, -9), (56.6, -19.6), (84.6, -14.4)):
        n, = R([(x, y)])
        P.fill(P.ball(n[0] + .3, n[1] + .4, 1.1), INK)
        P.fill(P.ball(*n, .8), '#d8c8b0')
    return whole(P, LIGHT['bw'])


def word_chair():
    """the tailor of No. 2: copperplate, on a good dark cloth, with a yard of tape round it"""
    P = Pen(-9, 96, -29, 12, 5)
    X, Y = P.grid()
    x0, y0, x1, y1 = -5, -23.6, 88, 6.0
    z = [(x0 + (x1 - x0) * i / 46, y0 - (i % 2) * 1.1) for i in range(47)] + [(x1 + (i % 2) * 1.1, y0 + (y1 - y0) * i / 15) for i in range(16)]
    z += [(x1 - (x1 - x0) * i / 46, y1 + (i % 2) * 1.1) for i in range(47)] + [(x0 - (i % 2) * 1.1, y1 - (y1 - y0) * i / 15) for i in range(16)]
    m = P.poly(z)
    P.ink(m, .55)
    tw = ((X + Y) * 2.1 % 1. > .5) * .10
    P.rgb(m, '#3a2c5c', .95 + tw + (P.noise(12, 3) - .5) * .24)
    P.fill(m * ((X + 100) % 7.6 < .28), '#8a7ab0', .55)                       # pinstripe
    for q in ([(x0 + 1.6, y0 + 1.7), (x1 - 1.6, y0 + 1.7)], [(x0 + 1.6, y1 - 1.7), (x1 - 1.6, y1 - 1.7)]):      # the tape
        n = int(q[1][0] - q[0][0])
        P.fill(P.L.rect(*[v for p in P.t([(q[0][0], q[0][1] - 1.1), (q[1][0], q[1][1] + 1.1)]) for v in p]), '#f0c850')
        for i in range(n // 2 + 1):
            h = 1.5 if i % 5 == 0 else .8
            P.fill(P.line([(q[0][0] + i * 2 + .4, q[0][1] - 1.0), (q[0][0] + i * 2 + .4, q[0][1] - 1.0 + h)], .24), INK)
    letter(P, 'P', ink=.9)
    # thick and thin, one stroke up, one stroke down
    s = P.text('ull up a chair', YELLOW, 10., 14.0, -1.6)
    ln = np.where(s.max(0) > .5)[0]
    s = P.text('ull up a chair', YELLOW, 10. * 58.5 / ((ln[-1] - ln[0]) / P.k), 14.0, -1.6)
    ln = np.where(s.max(0) > .5)[0]
    end = ln[-1] / P.k + P.x0
    P.fill(P.L.shift(s, .5 * 5, .6 * 5), '#160e28', .9)
    P.ink(s, .35, .8)
    P.rgb(s, '#f6e6b4', 1.02 - np.clip((Y + 12) / 60, 0, .2))
    fl = curve([(end - 1, -2.2), (end + 2, -.2), (end - 14, 1.6), (40, .8), (16, 2.4), (13, .8), (18, .6)], 9)
    f = P.poly(ribbon(fl, [.18 + .42 * math.sin(math.pi * i / (len(fl) - 1)) ** 2 for i in range(len(fl))]))
    P.fill(f, '#f6e6b4')
    # and the chair, already pulled up
    cx, cy, c = end + 7.6, 2.6, '#e8a83c'
    ch = []
    ch.append(P.line([(cx + 4.4, cy), (cx + 3.4, cy - 8.4), (cx + 4.8, cy - 19.6)], 1.25))
    ch.append(P.line([(cx - 4.2, cy), (cx - 3.4, cy - 8.6)], 1.25))
    ch.append(P.line([(cx - 1.4, cy - 1.4), (cx - 1.2, cy - 8)], .9))
    ch.append(P.line([(cx + 1.8, cy - 1.4), (cx + 1.6, cy - 8)], .9))
    ch.append(P.line([(cx - .4, cy - 11.4), (cx - 0.0, cy - 18.6)], .9))
    ch.append(P.line([(cx - .8, cy - 18.8), (cx + 5.2, cy - 19.4)], 1.9))
    ch.append(P.line([(cx - .2, cy - 14.4), (cx + 4.4, cy - 14.8)], 1.1))
    m = np.max(ch, 0)
    seat = P.poly(catmull([(cx - 5.6, cy - 8.4), (cx - 2.6, cy - 11.2), (cx + 4.6, cy - 11.4), (cx + 4.6, cy - 8.2)], True, 4))
    P.ink(np.maximum(m, seat), .5)
    P.fill(m, c)
    P.fill(P.L.shift(m, .3 * 5, .2 * 5) * m, '#c07a28', .5)
    P.fill(seat, '#d8445a')
    P.fill(P.line([(cx - 4, cy - 9.8), (cx + 3.6, cy - 10.4)], .7), '#ff9aa0', .9)
    for x, y in ((x0 + 1.9, y0 + 5.2), (x1 - 1.9, y0 + 5.0)):                   # pins with glass heads
        P.fill(P.line([(x, y), (x + 1.4, y + 3.4)], .35), '#e8ecf4')
        P.ink(P.ball(x, y, .85), .3)
        P.fill(P.ball(x, y, .85), '#ff5a5a')
    return whole(P, LIGHT['up'])


# ================================================================================================= iron, chalk, cards
def shutter_dent():
    """light and shade of a sheet that has been hit; the slats are the script's"""
    pics = []
    r = random.Random(12)
    hits = []
    for k, n in enumerate((3, 3, 4, 5)):
        for j in range(n):
            hits.append((k, r.uniform(-15, 15), r.uniform(-50, -9), r.uniform(4.6, 7.6) + k * .7, r.uniform(3.6, 6.) + k * .5, r.uniform(.6, 1.) + .14 * k, r.uniform(-.5, .5)))
    hits[0] = (0, 5, -31, 8.4, 6.4, 1.0, .2)
    for i in range(4):
        P = Pen(-24, 24, -61, 1, 4)
        X, Y = P.grid()
        m = P.box(-22.6, -59.6, 22.6, -.4)
        h = np.zeros(P.shape, np.float32)
        for k, x, y, a, b, d, t in hits:
            if k <= i:
                u, v = (X - x) * math.cos(t) + (Y - y) * math.sin(t), -(X - x) * math.sin(t) + (Y - y) * math.cos(t)
                q = np.sqrt((u / a) ** 2 + (v / b) ** 2)
                h -= d * 2.3 * np.clip(1 - q ** 1.7, 0, 1) - d * .45 * np.exp(-((q - 1.12) / .16) ** 2)
        h -= (i * .8) * np.sin(np.pi * np.clip(-Y / 60, 0, 1)) * np.exp(-(X / 13) ** 2)
        h = ndimage.gaussian_filter(h, P.k * .22)
        slat = np.sin((Y + h * .9) * 2 * np.pi / 4.0) * .16                        # the ribs of the sheet bend with it
        flat = np.sin(Y * 2 * np.pi / 4.0) * .16
        gy, gx = np.gradient(h + slat - flat)
        s = np.clip((-(gx * .5 + gy * .86) * P.k) * -.55, -1, 1)
        P.fill(m * np.clip(-s, 0, 1) ** .8, '#150f22', .88)
        P.fill(m * np.clip(s, 0, 1), '#eef4ff', .62)
        P.fill(m * np.clip(-h / 5.5, 0, 1), '#150f22', .34)
        q = random.Random(4)
        for j in range(3 + i * 4):                                                   # paint that has come off
            x, y = q.uniform(-18, 16), q.uniform(-55, -6)
            e = (x + q.uniform(2, 7), y + q.uniform(-3, 3))
            P.fill(P.line([(x, y), e], .34), '#150f22', .5)
            P.fill(P.line([(x, y - .45), (e[0], e[1] - .45)], .24), '#ffffff', .5)
        if i >= 2:                                                                    # a slat has jumped out of its rail
            for x, y, sd in ((-22.6, -26, 1), (22.6, -39, -1))[:i - 1]:
                g = P.poly([(x, y + 2.0), (x + sd * 15, y + 3.4), (x + sd * 17, y + 4.4), (x, y + 5.6)])
                P.fill(g, '#0c0816', .95)
                sl = P.poly([(x + sd * .4, y + 5.0), (x + sd * 17, y + 3.6), (x + sd * 17, y + 5.4), (x + sd * .8, y + 7.6)])
                P.ink(sl, .45)
                P.fill(sl, '#8f98aa')
                P.fill(P.line([(x + sd * .8, y + 5.3), (x + sd * 16.6, y + 4.0)], .45), '#dfe8f4')
        if i == 3:
            c = P.poly([(-9, -.4), (-6, -6), (3, -7.6), (11, -5), (14, -.4)])
            P.ink(c, .5)
            P.fill(c, '#0c0816', .96)
            P.fill(P.line([(-9, -.8), (-6, -6.2), (3, -7.8), (11, -5.2), (14, -.8)], .7), '#c8d2e2', .9)
        pics.append(P.image())
    return pics, 4, 24 * 4, 61 * 4


def chalk_line():
    P = Pen(-8, 8, -2, 128, 3)
    q = curve([(0, 1), (.9, 12), (-.8, 27), (-.4, 41), (1.3, 58), (.2, 74), (-1.2, 90), (.6, 108), (0, 125)], 6)
    m = P.rough(P.poly(ribbon(q, [2.1 + .5 * math.sin(i * 1.3) for i in range(len(q))])), .30, .8, 3)
    g = np.clip(P.noise(.34, 2) * 1.6 + P.noise(1.6, 5) * .8 - .36, 0, 1)
    P.fill(P.wide(m, .3), INK, .16)
    P.fill(m * g, '#fbf8ee', .95)
    r = random.Random(1)
    for i in range(60):                                                                # he had to go over it twice, and it crumbles
        y = r.uniform(0, 125)
        P.fill(P.ball(r.gauss(0, 2.4), y, r.uniform(.15, .4)), '#fbf8ee', .7)
    P.fill(P.line([(2.2, 46), (1.6, 57), (2.4, 69)], .7) * g, '#fbf8ee', .7)
    return [P.image()], 3, 24, 6


def chalk_cross():
    P = Pen(-14, 14, -6, 6, 5)
    chalk(P, [(-9.6, -3.1), (-2, -.4), (9.8, 3.0)], 1.7, '#fbf8ee', 1)
    chalk(P, [(-9.8, 3.0), (1, .2), (9.4, -3.2)], 1.7, '#fbf8ee', 2)
    chalk(P, [(-9.0, -3.0), (9.0, 2.6)], .7, '#fbf8ee', 3)
    h = curve([(12, -2.6), (10.8, -3.9), (9.8, -3.0), (12.0, -.9), (13.2, -3.2), (12.6, -3.9), (12, -2.6)], 4)
    P.fill(P.line(h, .55), '#ffb0c0', .9)                                               # she could not leave it at that
    return [P.image()], 5, 70, 30


def hop_more():
    """somebody else has gone on, late, with better chalk and more optimism: straighter boxes, words instead of numbers"""
    P = Pen(-3, 266, -19, 5, 4)
    names = 'ELEVEN TWELVE THIRTEEN FOURTEEN FIFTEEN SIXTEEN SEVENTEEN EIGHTEEN NINETEEN TWENTY'.split()
    cols = ('#fff6e4', '#ffe28a', '#ffb0c8', '#a8e0ff', '#c4f0b0')
    r = random.Random(9)
    sk = lambda x, y: x - y * .42
    for i, n in enumerate(names):
        x, w, c = i * 26 + .4, 24.6, cols[i % 5]
        y0, y1 = -12.6 + r.uniform(-.4, .4), r.uniform(-.3, .3)
        q = [(sk(x, y0), y0), (sk(x + w, y0), y0 + r.uniform(-.3, .3)), (sk(x + w, y1), y1), (sk(x, y1), y1 + .2)]
        for a in range(4):
            e = q[(a + 1) % 4]
            chalk(P, [q[a], ((q[a][0] + e[0]) / 2, (q[a][1] + e[1]) / 2 + r.uniform(-.25, .25)), e], .95, c, i * 7 + a)
        k = vec.ImageFont.truetype(MARK, 100)
        L, T, R_, B = k.getbbox(n)
        # laid down on the street: as wide as it is, half as high, leaning with the box
        im = Image.new('L', ((R_ - L) + 8, (B - T) + 8), 0)
        vec.ImageDraw.Draw(im).text((4 - L, 4 - T), n, font=k, fill=255)
        h = 7.0
        wd = min(w - 3.4, 8.5 + len(n) * 1.55)
        A = np.asarray(im, np.float32) / 255.
        X, Y = P.grid()
        yy = (Y - (-6.3 - h / 2)) / h
        xx = (X - (sk(x + w / 2, Y) - wd / 2)) / wd
        t = ndimage.map_coordinates(A, [yy * A.shape[0], xx * A.shape[1]], order=1, cval=0.)
        P.fill(P.wide(t, .5), '#3a3458', .30)
        P.fill(t * np.clip(P.noise(.3, i) * .9 + .55, 0, 1), c, 1.)
    X0 = 262
    for t in range(5):                                                                    # there is no twenty-one. There is a star
        a = -math.pi / 2 + t * 4 * math.pi / 5
        b = -math.pi / 2 + (t + 1) * 4 * math.pi / 5
        chalk(P, [(X0 - 2 + math.cos(a) * 3.4 + 1, -15.6 + math.sin(a) * 2.2), (X0 - 2 + math.cos(b) * 3.4 + 1, -15.6 + math.sin(b) * 2.2)], .6, '#ffe28a', t)
    return [P.image()], 4, 12, 76


def cards_small():
    pics = []
    for i in range(4):
        P = Pen(-14, 14, -17, 3, 6)
        X, Y = P.grid()
        w, h = (10.6, 13.0) if i < 3 else (11.0, 13.6)
        rot = (-2., 1.6, -1.2, 0)[i]
        q = vec.rot_pts([(-w, -h), (w, -h), (w, 0), (-w, 0)], rot, 0, -h / 2)
        m = P.poly(q)
        P.ink(m, .7)
        P.fill(P.L.shift(m, .4 * 6, .8 * 6), INK, .35)
        P.rgb(m, ('#fbf2d8', '#e8eef2', '#fbf2d8', '#e8b440')[i], 1.02 + (P.noise(5, i) - .5) * .10)

        def put(t, f, size, y, c, width):
            a = P.text(t, f, size, 0, y, 'ms')
            b = np.where(a.max(0) > .5)[0]
            ln = (b[-1] - b[0]) / P.k
            if ln > width:
                a = P.text(t, f, size * width / ln, 0, y, 'ms')
            P.fill(a, c)
        if i == 0:
            put('WIDE', BEB, 7.8, -7.3, '#2b2140', 18)
            put('AWAKE', BEB, 7.8, -1.2, '#c03a34', 18.4)
            for sx in (-7.6, 7.6):
                P.fill(P.ball(sx, -10, 1.7, 1.7), '#2b2140')                                 # two eyes, both open
                P.fill(P.ball(sx, -10, 1.15), '#ffffff')
                P.fill(P.ball(sx + .2, -9.9, .55), '#2b2140')
        elif i == 1:
            P.fill(P.L.stroke(P.t(vec.rot_pts([(-w + 1, -h + 1), (w - 1, -h + 1), (w - 1, -1), (-w + 1, -1)], rot, 0, -h / 2)), .5 * 6, closed=True), '#2a4a7a')
            put('AT', BEB, 7.2, -7.3, '#2a4a7a', 17)
            put('WORK', BEB, 7.8, -1.5, '#2a4a7a', 17)
            for sx in (-6.4, 6.4):                                                              # a paw on either side
                P.fill(P.ball(sx, -8.6, 1.1, .9), '#8a5a34')
                for t in (-.9, 0, .9):
                    P.fill(P.ball(sx + t, -10.2 + abs(t) * .4, .42), '#8a5a34')
        elif i == 2:
            put('FREE.', BEB, 7.4, -7.0, '#2f7a4a', 18)
            put('PLEASE', BEB, 3.7, -4.15, '#2b2140', 18)
            put("DON'T SING.", BEB, 3.9, -1.0, '#2b2140', 18.8)
        else:
            f = P.poly(q)
            P.fill(f, '#a8702a')
            P.fill(P.box(-10.2, -12.8, 10.2, -.8), '#e8b84a')
            P.fill(P.box(-9.4, -12.0, 9.4, -1.6), '#5a3418')
            P.fill(P.box(-8.6, -11.2, 8.6, -2.4), '#ffe27a')
            put('YES.', SLAB, 8.8, -3.7, '#3a2030', 14.4)
            for a, b in ((-10.2, -12.8), (10.2, -12.8), (-10.2, -.8), (10.2, -.8)):
                P.fill(P.ball(a * .985, b if b < -5 else b, .8), '#fff0b0')
        if i < 3:                                                                              # a drawing pin
            for sx in (-w + 1.1, w - 1.1):
                P.fill(P.ball(sx + .1, -h + 1.5, .85), INK)
                P.fill(P.ball(sx, -h + 1.3, .66), '#e8483c')
        pics.append(P.image())
    return pics, 6, 84, 102


# ================================================================================================= the cat
h_ = lambda c: vec.C(c)
FUR = Mat(h_('#e08f3e'), h_('#a8572c'), h_('#ffc272'))
FAR = Mat(h_('#b56a30'), h_('#7f4226'), h_('#cf8a48'))
PALE = Mat(h_('#fbe3bc'), h_('#d8a878'), h_('#fff4dc'))
STRIPE, EYE_, NOSE = h_('#9a4a22'), h_('#f4d648'), h_('#d8606a')


def cat_head(cv, x, y, tilt=0., asleep=False, ear=0., look=0., k=1.):
    """seen a little from the front, as cats prefer"""
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    H = lambda a, b: (x + (a * c - b * s) * k, y + (a * s + b * c) * k)
    for sd, e in ((-1, 0.), (1, ear)):
        g = cv.group()
        ea = [H(sd * 4.1, -1.4), H(sd * (4.0 + e), -7.0 + e * .8), H(sd * .7, -3.6)]
        g.fill(g.mask(polys=[ea]), FUR, shade=.5, hi=.2)
        g.fill(g.mask(polys=[[H(sd * 3.5, -2.6), H(sd * (3.6 + e), -5.5 + e * .7), H(sd * 1.7, -3.6)]]), Mat(h_('#c86a5a')), shade=0, hi=0)
        g.commit()
    g = cv.group(occlude=.3)
    sk = catmull([H(0, -4.1), H(3.6, -2.8), H(4.7, .2), H(3.4, 2.9), H(0, 3.9), H(-3.4, 2.9), H(-4.7, .2), H(-3.6, -2.8)], True, 5)
    m = g.mask(polys=[sk])
    g.fill(m, FUR, shade=.9, hi=.35)
    g.fill(g.mask(polys=[ellipse_pts(*H(.7 + look * .4, 2.0), 2.5 * k, 1.7 * k, math.radians(tilt), n=20)]) * m, PALE, shade=.3, hi=0)
    for a in (-1.3, 0, 1.3):
        g.line([H(a, -3.9), H(a * .8, -2.0)], 1.7, STRIPE)
    for sd in (-1, 1):
        for q in (.5, 1.7):
            g.line([H(sd * 4.6, q - .3), H(sd * 3.2, q)], 1.3, STRIPE)
    for ex in (-1.55 + look * .5, 2.25 + look * .5):
        if asleep:
            g.line([H(ex - 1., .0), H(ex - .1, .75), H(ex + .95, .0)], 1.5, h_('#4a2018'))
        else:
            g.paint_flat(g.mask(polys=[ellipse_pts(*H(ex, -.1), 1.28 * k, 1.42 * k, 0, n=18)]), h_('#3a1a18'))
            g.paint_flat(g.mask(polys=[ellipse_pts(*H(ex, -.05), 1.0 * k, 1.12 * k, 0, n=18)]), EYE_)
            g.paint_flat(g.mask(polys=[ellipse_pts(*H(ex + look * .3 + .1, -.05), .42 * k, .95 * k, 0, n=12)]), h_('#1c1018'))
            g.dot(*H(ex - .25, -.5), .26 * k, (255, 255, 255))
    g.fill(g.mask(polys=[[H(.05 + look * .5, 1.05), H(1.25 + look * .5, 1.05), H(.65 + look * .5, 1.8)]]), Mat(NOSE), shade=0, hi=0)
    g.line([H(-.75, 2.2), H(-.1, 2.75), H(.65, 2.0), H(1.4, 2.75), H(2.05, 2.2)], 1.1, h_('#7a3424'))
    g.commit()
    for sd in (-1, 1):                                                                             # whiskers
        for q in (0, 1):
            a, b = H(sd * 2.6 + .6, 1.7 + q * .6), H(sd * 6.2 + .5, 1.2 + q * 1.5)
            g = cv.group(inner_line=False)
            g.line([a, b], .7, (255, 244, 224), .75, clip_to_group=False)
            g.commit()


def limb(cv, a, b, c, w, mat, paw=1.15, sock=True):
    g = cv.group()
    g.fill(g.mask(polys=[seg_quad(a, b, w[0], w[1]), seg_quad(b, c, w[1], w[2])], circles=[(b[0], b[1], w[1]), (c[0] + .45, c[1] + .05, paw)]), mat, shade=.5, hi=.2)
    g.line([((a[0] + b[0]) / 2 - 1.6, (a[1] + b[1]) / 2), ((a[0] + b[0]) / 2 + .2, (a[1] + b[1]) / 2 + .4)], 1.5, STRIPE, .9)
    if sock and mat is FUR:
        g.fill(g.mask(circles=[(c[0] + .6, c[1] + .25, paw)]), PALE, shade=.2, hi=0)
    g.commit()


def tail(cv, pts, w=1.45, mat=FUR):
    g = cv.group()
    q = catmull(pts, False, 6)
    n = len(q)
    m = g.mask(polys=[ribbon(q, [w * (1 - .12 * i / n) for i in range(n)])], circles=[(q[-1][0], q[-1][1], w * .88), (q[0][0], q[0][1], w)])
    g.fill(m, mat, shade=.5, hi=.25)
    for t in (.35, .52, .69):
        i = int(t * n)
        dx, dy = q[i + 1][0] - q[i][0], q[i + 1][1] - q[i][1]
        d = math.hypot(dx, dy) or 1
        g.line([(q[i][0] - dy / d * w, q[i][1] + dx / d * w), (q[i][0] + dy / d * w, q[i][1] - dx / d * w)], 2.4, STRIPE)
    g.fill(g.mask(polys=[ribbon(q[int(n * .84):], [w * .95] * (n - int(n * .84)))], circles=[(q[-1][0], q[-1][1], w * .88)]) * (g.img_a > .5), PALE, shade=.3, hi=0)
    g.commit()


CAT = (-17., -27., 18., 3.)


def finish(cv):
    cv.finish(2.6, rim=True)
    return cv.downsample()


def cat_sit():
    pics = []
    for i in range(2):
        cv = Canvas(*CAT, den=3.5)
        tail(cv, [(-5.2, -2.0), (-9.6, -1.4), (-12.6, -2.8), (-12.2, -6.2), (-10.6, -7.8)] if i else [(-5.2, -2.0), (-9.4, -1.0), (-12.8, -.9), (-14.6, -2.6), (-13.8, -4.6)])
        limb(cv, (3.6, -9), (4.4, -4.8), (4.6, -1.0), (1.7, 1.3, 1.1), FAR)
        g = cv.group(occlude=.3)
        body = catmull([(3.4, -13.4), (5.2, -9.6), (4.0, -4.4), (2.4, -.7), (-5.0, -.4), (-7.4, -3.2), (-6.4, -7.8), (-2.8, -12.4)], True, 6)
        m = g.mask(polys=[body])
        g.fill(m, FUR, shade=1.3, hi=.45)
        for a, b in (((-4.0, -11.4), (-2.0, -9.4)), ((-6.0, -9.0), (-3.4, -7.4)), ((-7.2, -6.2), (-4.4, -5.2))):
            g.line([a, b], 2.4, STRIPE)
        g.fill(g.mask(polys=[ellipse_pts(4.0, -9.2, 1.7, 3.6, .1, n=20)]) * (g.img_a > .5), PALE, shade=.3, hi=0)
        g.commit()
        g = cv.group()                                                                                  # haunch and hind foot
        g.fill(g.mask(polys=[ellipse_pts(-3.0, -3.7, 3.9, 3.5, .2, n=26), ellipse_pts(.3, -.9, 2.5, 1.0, 0, n=18)]), FUR, shade=.8, hi=.3)
        g.line([(-5.6, -5.4), (-3.4, -4.8)], 2.2, STRIPE)
        g.fill(g.mask(polys=[ellipse_pts(1.9, -.8, 1.2, .95, 0, n=16)]), PALE, shade=.2, hi=0)
        g.commit()
        limb(cv, (2.2, -9), (2.9, -4.8), (3.0, -1.0), (1.8, 1.35, 1.15), FUR)
        cat_head(cv, 3.0, -16.0 + (.0 if not i else -.15), -3 if i else 0, look=.7 if i else 0.)
        pics.append(finish(cv))
    return pics, 4, 17 * 3.5, 27 * 3.5                                       # drawn a little large: beside people she is an eighth smaller


def cat_walk():
    pics = []
    n = 6
    for i in range(n):
        cv = Canvas(*CAT, den=3.5)
        ph = i / n
        by = .35 * math.cos(ph * 4 * math.pi)
        sw = math.sin(ph * 2 * math.pi)
        rump, sh = (-6.4, -9.8 + by), (4.2, -9.8 - by * .6)

        def foot(p, x):
            p = p % 1.
            if p < .6:
                return x + 3.5 - 7.0 * p / .6, -1.0
            q = (p - .6) / .4
            return x - 3.5 + 7.0 * (q * q * (3 - 2 * q)), -1.0 - 2.5 * math.sin(math.pi * q)

        def hind(p, mat, dx):
            e = foot(p, -6.6 + dx)
            a = (rump[0] + dx, rump[1] + 1.4)
            kn, _ = ik2(a, (e[0] - .9, e[1] - 2.6), 4.4, 4.0, 'fwd')
            hock = (e[0] - 1.0, e[1] - 2.8)
            g = cv.group()
            g.fill(g.mask(polys=[seg_quad(a, kn, 2.7, 1.7), seg_quad(kn, hock, 1.6, 1.0), seg_quad(hock, e, 1.0, .95)], circles=[(a[0], a[1], 2.7), (kn[0], kn[1], 1.6), (hock[0], hock[1], 1.0),
                                                                                                                              (e[0] + .5, e[1] + .05, 1.15)]), mat, shade=.6, hi=.25)
            if mat is FUR:
                g.line([(a[0] - 2.4, a[1] + .6), (a[0], a[1] + 1.1)], 2.2, STRIPE)
                g.line([(kn[0] - 1.8, kn[1] - .1), (kn[0] + .2, kn[1] + .5)], 1.9, STRIPE)
                g.fill(g.mask(circles=[(e[0] + .65, e[1] + .25, 1.1)]), PALE, shade=.2, hi=0)
            g.commit()

        def fore(p, mat, dx):
            e = foot(p, 4.8 + dx)
            a = (sh[0] + dx, sh[1] + 1.8)
            kn, _ = ik2(a, e, 3.9, 3.9, 'back')
            limb(cv, a, kn, e, (1.9, 1.3, 1.05), mat)
        tail(cv, [(rump[0] - 2.2, rump[1] - .6), (-11.6, -11.4 + by), (-13.4, -15.4), (-12.6 + sw * .7, -19.4), (-10.4 + sw * 1.8, -21.4)])
        hind(ph + .5, FAR, .9)
        fore(ph + .75, FAR, .9)
        g = cv.group(occlude=.3)
        body = catmull([(sh[0] + 3.0, sh[1] - 2.2), (sh[0] + 3.6, sh[1] + 1.0), (sh[0] + 1.0, sh[1] + 3.4), (-1.4, -6.9), (rump[0] - 1.2, rump[1] + 2.8), (rump[0] - 2.8, rump[1] - .2),
                        (rump[0] - 1.2, rump[1] - 2.7), (-1.2, -12.2 - by * .3), (sh[0] - .4, sh[1] - 3.2)], True, 6)
        g.fill(g.mask(polys=[body]), FUR, shade=1.1, hi=.45)
        for x in (-5.4, -3.0, -.6, 1.8):
            g.line([(x, -13.2), (x + .5, -9.8 + abs(x + 1.8) * -.1)], 2.5, STRIPE)
        g.commit()
        hind(ph, FUR, 0.)
        fore(ph + .25, FUR, 0.)
        cat_head(cv, 9.6, -14.6 + by * .6, 2 + 2 * sw, k=.94, look=.9)
        pics.append(finish(cv))
    return pics, 4, 17 * 3.5, 27 * 3.5                                       # drawn a little large: beside people she is an eighth smaller


def cat_lie():
    pics = []
    for i in range(2):
        cv = Canvas(*CAT, den=3.5)
        b = .55 * i
        g = cv.group(occlude=.3)
        body = catmull([(8.6, -5.8), (6.4, -.6), (-8.0, -.5), (-11.6, -3.2), (-10.0, -7.6 - b * .6), (-4.0, -10.2 - b), (3.0, -9.6 - b)], True, 6)
        g.fill(g.mask(polys=[body]), FUR, shade=1.5, hi=.5)
        for x in (-7.2, -4.4, -1.6, 1.2):
            g.line([(x - .4, -9.8 - b - abs(x + 2.4) * -.12), (x + .4, -6.0 - b * .5)], 2.7, STRIPE)
        g.commit()
        g = cv.group()
        g.fill(g.mask(polys=[ellipse_pts(-6.2, -3.7 - b * .3, 4.3, 3.4, .1, n=26)]), FUR, shade=.9, hi=.3)
        g.line([(-9.0, -5.6), (-6.8, -4.6)], 2.4, STRIPE)
        g.line([(-9.6, -3.6), (-7.2, -3.0)], 2.2, STRIPE)
        g.commit()
        tail(cv, [(-10.4, -1.6), (-7.6, -.9), (-3.4, -1.0), (.2, -1.1 - .7 * i)], 1.4)
        g = cv.group()
        g.fill(g.mask(polys=[ellipse_pts(9.6, -1.2, 3.4, 1.25, 0, n=20)]), FUR, shade=.4, hi=.2)
        g.fill(g.mask(polys=[ellipse_pts(11.8, -1.15, 1.5, 1.2, 0, n=16)]), PALE, shade=.2, hi=0)
        g.commit()
        cat_head(cv, 8.6, -5.6 - b * .25, 7, asleep=True, ear=.9 * i)
        pics.append(finish(cv))
    return pics, 4, 17 * 3.5, 27 * 3.5                                       # drawn a little large: beside people she is an eighth smaller


# ================================================================================================= ducks, and the officer in charge
def duck_walk():
    W_ = Mat(h_('#fbf6e6'), h_('#c4b8c4'), h_('#ffffff'))
    O_ = Mat(h_('#f29a30'), h_('#c06420'), h_('#ffc868'))
    pics = []
    for i in range(4):
        cv = Canvas(-10., -16., 11., 2.5, den=5)
        rock = (5, 0, -5, 0)[i]
        up = (0, -.45, 0, -.45)[i]
        for far, p in ((True, (i + 2) % 4), (False, i)):
            fx, fy = ((2.0, 0), (.4, 0), (-1.4, 0), (.8, -1.5))[p]
            g = cv.group()
            a = (.2 + (.5 if far else 0), -3.6 + up)
            g.fill(g.mask(polys=[seg_quad(a, (fx, fy - .8), .5, .45), [(fx - .8, fy - .1), (fx + 1.9, fy - .1), (fx + .3, fy - 1.2)]]), O_ if not far else Mat(h_('#c0702a')), shade=.2, hi=0)
            g.commit()
        c, s = math.cos(math.radians(rock)), math.sin(math.radians(rock))
        H = lambda a, b: (a * c - b * s, -5.4 + up + a * s + b * c)
        g = cv.group(occlude=.3)
        body = catmull([H(4.4, -1.6), H(4.0, 1.4), H(.6, 2.8), H(-3.6, 1.6), H(-7.2, -2.8), H(-4.0, -2.3), H(0, -2.6)], True, 6)
        neck = [seg_quad(H(3.0, -.6), H(4.2, -5.2), 1.9, 1.5)]
        g.fill(g.mask(polys=[body] + neck), W_, shade=.8, hi=.3)
        g.fill(g.mask(polys=[ellipse_pts(*H(4.5, -6.0), 2.45, 2.3, 0, n=24)]), W_, shade=.6, hi=.3)
        g.commit()
        g = cv.group()
        g.fill(g.mask(polys=[catmull([H(2.0, -1.8), H(1.4, 1.2), H(-2.2, 1.0), H(-5.0, -1.4), H(-1.4, -2.0)], True, 5)]), Mat(h_('#efe6d8'), h_('#b8a8b8'), h_('#ffffff')), shade=.6, hi=.3)
        g.line([H(-3.6, -.8), H(-.6, .2)], 1., h_('#b8a8b8'))
        g.commit()
        g = cv.group()
        g.fill(g.mask(polys=[catmull([H(6.4, -6.9), H(9.4, -5.8), H(9.3, -4.9), H(6.4, -4.9)], True, 4)]), O_, shade=.3, hi=.15)
        g.line([H(6.6, -5.7), H(9.0, -5.4)], .9, h_('#a0501c'))
        g.commit()
        g = cv.group(inner_line=False)
        g.dot(*H(5.0, -6.6), .55, h_('#1c1018'))
        g.dot(*H(5.2, -6.85), .2, (255, 255, 255))
        g.commit()
        cv.finish(2.6, rim=False)
        pics.append(cv.downsample())
    return pics, 5, 50, 80


def major_seat():
    """what one sees of the night watch: two ears, a cap, eyes that miss nothing, and two paws on the sill"""
    import dog
    T, S = dog.TAN, dog.SADDLE
    navy, gold = Mat(h_('#34467a'), h_('#1e2850'), h_('#5a72b0')), Mat(h_('#f4c84a'), h_('#b07a24'), h_('#fff0a8'))
    pics = []
    for i in range(2):
        cv = Canvas(-16., -29., 16., 3., den=3.5)
        up, look = (-1.1, .7) if i else (0., -.35)                                                          # 1: he has heard something
        for sd in (-1, 1):                                                                                   # shoulders behind the sill
            pass
        g = cv.group(occlude=.3)
        g.fill(g.mask(polys=[catmull([(-8.4, .6), (-6.8, -5), (0, -7), (6.8, -5), (8.4, .6)], True, 5)]), T, shade=.8, hi=.3)
        g.commit()
        for sd in (-1, 1):
            e = 2.6 if i and sd > 0 else 0.
            g = cv.group()
            ear = [(sd * 5.4, -17.0 + up), (sd * 10.2, -19.0 - e + up), (sd * 12.2, -14.0 - e * 1.3 + up), (sd * 10.0, -9.6 - e * 1.5 + up), (sd * 7.0, -12.0 + up)]
            g.fill(g.mask(polys=[catmull(ear, True, 5)]), S, shade=.6, hi=.3)
            g.commit()
        g = cv.group(occlude=.3)
        m = g.mask(polys=[catmull([(0, -19.6 + up), (6.2, -18 + up), (8.0, -12.4 + up), (6.0, -6.4 + up), (0, -4.0 + up), (-6.0, -6.4 + up), (-8.0, -12.4 + up), (-6.2, -18 + up)], True, 6)])
        g.fill(m, T, shade=1.1, hi=.4)
        g.fill(g.mask(polys=[ellipse_pts(4.0 + look * .4, -12.6 + up, 2.9, 3.2, .2, n=24)]) * m, S, shade=.3, hi=0)          # the patch over one eye
        g.fill(g.mask(polys=[ellipse_pts(look, -7.6 + up, 4.3, 3.1, 0, n=26)]) * m, Mat(h_('#f2dcb4'), h_('#c8a070'), h_('#fff0d0')), shade=.5, hi=.2)
        for ex in (-3.3, 3.5):
            g.paint_flat(g.mask(polys=[ellipse_pts(ex + look * .5, -12.2 + up, 1.6, 1.85, 0, n=20)]), (250, 246, 236))
            g.paint_flat(g.mask(polys=[ellipse_pts(ex + look * 1.1, -12.0 + up, 1.12, 1.35, 0, n=20)]), dog.EYE)
            g.dot(ex + look * 1.1 + .4, -12.6 + up, .4, (255, 255, 255))
        g.line([(-5.0 + look * .3, -14.6 + up), (-2.0 + look * .3, -14.0 + up)], 2.2, S.shadow)
        g.line([(2.2 + look * .3, -14.1 + up), (5.2 + look * .3, -14.8 + up)], 2.2, (70, 40, 26))
        g.fill(g.mask(polys=[ellipse_pts(look * 1.3, -9.2 + up, 1.75, 1.25, 0, n=20)]), Mat(dog.NOSE, (10, 6, 10), (120, 110, 130)), shade=0, hi=.35)
        g.line([(look * 1.3, -8.2 + up), (look * 1.3, -6.8 + up)], 1.4, dog.MOUTH)
        g.line([(look - 2.4, -6.2 + up), (look * 1.2, -6.7 + up), (look + 2.4, -6.2 + up)], 1.5, dog.MOUTH)
        g.commit()
        g = cv.group()                                                                                              # the cap
        g.fill(g.mask(polys=[catmull([(-8.6, -20.4 + up), (-7.4, -24.0 + up), (0, -26.2 + up), (7.4, -24.0 + up), (8.6, -20.4 + up), (6.4, -18.6 + up), (-6.4, -18.6 + up)], True, 5)]), navy, shade=.7, hi=.35)
        g.fill(g.mask(polys=[[(-6.8, -19.8 + up), (6.8, -19.8 + up), (6.6, -17.6 + up), (-6.6, -17.6 + up)]]), Mat(h_('#1e2850'), h_('#141a3a')), shade=.3, hi=0)
        g.line([(-6.6, -18.1 + up), (6.6, -18.1 + up)], 2.0, (240, 196, 74))
        g.commit()
        g = cv.group()
        g.fill(g.mask(polys=[catmull([(-6.6, -17.8 + up), (6.6, -17.8 + up), (5.4, -15.7 + up), (0, -15.0 + up), (-5.4, -15.7 + up)], True, 5)]), Mat(h_('#2a2436'), h_('#16101e'), h_('#8a88a8')), shade=0, hi=.4)
        g.commit()
        g = cv.group()
        g.fill(g.mask(polys=[vec.star_pts(0, -21.6 + up, 2.0, .95, 5, -90)]), gold, shade=.2, hi=.2)
        g.commit()
        for sd in (-1, 1):                                                                                                # on duty with both hands
            g = cv.group()
            x, y = sd * 6.0, -1.7
            g.fill(g.mask(polys=[ellipse_pts(x, y, 2.8, 2.0, 0, n=24)]), T, shade=.5, hi=.25)
            for t in (-.9, .9):
                g.line([(x + t, y + .2), (x + t, y + 1.6)], 1.2, T.shadow)
            g.commit()
        cv.finish(2.6, rim=True)
        pics.append(cv.downsample())
    return pics, 4, 56, 101.5


NAMES = ('wall_letters word_home word_lamp word_agnes word_sorry word_kettle word_nico word_come word_chair shutter_dent chalk_line chalk_cross hop_more cards_small '
         'cat_sit cat_walk cat_lie duck_walk major_seat').split()


def main():
    final, names = '--final' in sys.argv, [a for a in sys.argv[1:] if not a.startswith('-')]
    from scn import out
    folder = os.path.join(out.BG, '_things')
    for name in names or NAMES:
        pics, den, ox, oy = globals()[name]()
        al = np.max([np.asarray(p.getchannel('A')) for p in pics], 0) > 2
        if al[0].any() or al[-1].any() or al[:, 0].any() or al[:, -1].any():
            print('CUT OFF:', name, [bool(q.any()) for q in (al[0], al[-1], al[:, 0], al[:, -1])])
        ys, xs = np.where(al)
        x0, x1, y0, y1 = max(xs.min() - 1, 0), min(xs.max() + 2, al.shape[1]), max(ys.min() - 1, 0), min(ys.max() + 2, al.shape[0])
        sheet = Image.new('RGBA', ((x1 - x0) * len(pics), y1 - y0), (0, 0, 0, 0))
        for i, p in enumerate(pics):
            sheet.paste(p.crop((x0, y0, x1, y1)), (i * (x1 - x0), 0))
        row = dict(w=int(x1 - x0), h=int(y1 - y0), ox=round(float(ox - x0), 2), oy=round(float(oy - y0), 2), den=den, frames=len(pics))
        if final:
            out.save(sheet, os.path.join(folder, name + '.webp'))
            with open(os.path.join(folder, 'things.json'), 'a+') as fh:
                fcntl.flock(fh, fcntl.LOCK_EX)
                fh.seek(0)
                every = json.loads(fh.read() or '{}')
                every[name] = row
                fh.seek(0)
                fh.truncate()
                fh.write('{\n' + ',\n'.join(f' {json.dumps(k)}: {json.dumps(every[k])}' for k in sorted(every)) + '\n}\n')
        sheet.save(os.path.join(HERE, 'out', f'a_calls2_{name}.png'))
        note = os.path.join(HERE, '..', '..', '..', 'tmp_a_calls2', 'anch.json')
        if os.path.isdir(os.path.dirname(note)):
            q = json.load(open(note)) if os.path.exists(note) else {}
            q[name] = row
            json.dump(q, open(note, 'w'))
        print(name, f'{(x1 - x0) / den:.0f} x {(y1 - y0) / den:.0f} u', len(pics), flush=True)


if __name__ == '__main__':
    main()
