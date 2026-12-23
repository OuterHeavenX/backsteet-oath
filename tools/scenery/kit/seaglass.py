"""The sea behind the seven windows of Lamplight Pier: everything that is glass, iron and water there.

    from kit import seaglass as sg
    sg.window(g, u, d)                    # brass ring with twelve bolts, 140 units across; the wall must have the hole: sg.wall_holes
    sg.shutter(g, u, d, n=4, bent=True)   # five slats that hang from the ring's top; bent: the lowest one stands off by a hand
    sg.sea('gold', 'a')                   # the sea from below the surface: a painted picture (hour day, gold or night; layer a far, b near)
    sg.paint_all(folder)                  # writes every picture of the sea and of what lives in it, and returns their entries

The sea is PAINTED (numpy), not built: it brings its own light, and nothing of the hall falls on it. Layer a stands at parallax .82 (brightness from above, shafts,
the far legs of the pier, the bottom), layer b at .93 (piles, kelp, lamps, the things on the sand), what lives there at .94, so that it swims in front of all three hours.
A thing that shall be seen in the window at x = u is painted at at(u, parallax): the engine shifts a layer by (1 - parallax) of the camera's way."""
import hashlib
import json
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as nd

TAU = 2 * math.pi
WINS = {7: 520, 6: 680, 5: 840, 4: 1000, 3: 1160, 2: 1320, 1: 1480}
CY, R = 116., 70.                                                  # middle line and half width of a window, screen units
Y0, Y1 = 38, 198                                                   # screen lines the sea is painted between
PA, PB, PL = .82, .93, .94                                         # parallax of the far layer, the near one and of everything that lives
XA, XB = (200, 1600), (320, 1600)                                  # what the two layers cover, in their own units
FONTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'fonts')

HOURS = dict(
    day=dict(grad=((0, '#f0ffd8'), (.10, '#b8f2c0'), (.28, '#62cea4'), (.54, '#309a8a'), (.76, '#186a6c'), (1, '#0d464e')), ray='#e6ffd4', rays=.62, line='#fbffe6', dark='#0e4448', sand='#5a9c86',
             mist='#4bb49c', glow='#f4ffd8', near='#123f44', sun=.40),
    gold=dict(grad=((0, '#fff8cc'), (.10, '#ffe08c'), (.26, '#f8bc62'), (.46, '#a8b46c'), (.66, '#3f9078'), (.84, '#1a5e5e'), (1, '#0f4148')), ray='#fff2b0', rays=.80, line='#fffbe0', dark='#1c4a40', sand='#a89a5c',
              mist='#a8bc78', glow='#fff2b0', near='#1b3f3a', sun=.62),
    night=dict(grad=((0, '#90d0dc'), (.10, '#4a9cb8'), (.30, '#2a7096'), (.56, '#1c4c78'), (.78, '#12315a'), (1, '#0b1e3c')), ray='#a8f0ec', rays=.38, line='#c8f0f4', dark='#0a2038', sand='#3a6884',
               mist='#2a648a', glow='#b8e4f0', near='#0b1f36', sun=.14))


def at(u, par):
    """where a thing has to be painted on a layer of this parallax, so that it stands at x = u while the camera looks there"""
    return u - min(max(u - 320, 0), 1280) * (1 - par)


# ------------------------------------------------------------------------------------------------------------------ painter's tools
def _c(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


def _hex(c):
    return '#%02x%02x%02x' % tuple(int(min(255, max(0, round(float(v) * 255)))) for v in c)


def mix(a, b, t):
    return _hex(_c(a) * (1 - t) + _c(b) * t)


def noise(h, w, sy, sx, seed, octaves=3):
    """soft clouds 0..1; sy, sx = size of the largest lump in pixels"""
    r, out, amp, tot = np.random.RandomState(seed), np.zeros((h, w), np.float32), 1., 0.
    for o in range(octaves):
        gh, gw = max(2, int(h / (sy / 2 ** o)) + 3), max(2, int(w / (sx / 2 ** o)) + 3)
        q = Image.fromarray(r.rand(gh, gw).astype(np.float32)).resize((w, h), Image.BICUBIC)
        out += np.asarray(q) * amp
        tot += amp
        amp *= .5
    return np.clip((out / tot - .5) * 1.5 + .5, 0, 1)


def net(h, w, sy, sx, seed, sharp=9.):
    """the net of light that water throws: bright thin lines round dark meshes"""
    a, b = noise(h, w, sy, sx, seed, 2), noise(h, w, sy, sx, seed + 7, 2)
    return np.clip(np.exp(-np.abs(a - .5) * sharp * 2.2) * .65 + np.exp(-np.abs(b - .5) * sharp * 2.2) * .65, 0, 1.3)


class Sheet:
    """a picture in screen units: x0..x1, y0..y1, drawn at k pixels a unit and delivered at `den`"""

    def __init__(s, x0, x1, y0, y1, den=3, ss=2):
        s.x0, s.y0, s.den, s.ss, s.k = x0, y0, den, ss, den * ss
        s.w, s.h = round((x1 - x0) * s.k), round((y1 - y0) * s.k)
        s.im = Image.new('RGBA', (s.w, s.h), (0, 0, 0, 0))
        s.d = ImageDraw.Draw(s.im)

    def p(s, pts):
        return [((x - s.x0) * s.k, (y - s.y0) * s.k) for x, y in pts]

    def layer(s):
        q = Sheet.__new__(Sheet)
        q.x0, q.y0, q.den, q.ss, q.k, q.w, q.h = s.x0, s.y0, s.den, s.ss, s.k, s.w, s.h
        q.im = Image.new('RGBA', (s.w, s.h), (0, 0, 0, 0))
        q.d = ImageDraw.Draw(q.im)
        return q

    def put(s, q, blur=0., a=1., add=False):
        im = q.im
        if blur:
            v = np.asarray(im).astype(np.float32) / 255
            v[..., :3] *= v[..., 3:]
            v = np.stack([nd.gaussian_filter(v[..., i], blur * s.k) for i in range(4)], -1)
            v[..., :3] /= np.maximum(v[..., 3:], 1e-4)
            im = Image.fromarray((np.clip(v, 0, 1) * 255).astype(np.uint8), 'RGBA')
        if a < 1:
            im = im.copy()
            im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
        s.im.alpha_composite(im)
        s.d = ImageDraw.Draw(s.im)

    @staticmethod
    def col(c, a=1.):
        return tuple(int(round(v * 255)) for v in _c(c)) + (int(round(a * 255)),)

    def _mark(s, pts, pad, a, fn):
        """draws with fn(draw, fill); what is see-through is laid over what is there (PIL alone would cut a hole into it)"""
        if a >= .995:
            fn(s.d, None, 0, 0)
            return
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        x0, y0, x1, y1 = max(0, int(min(xs) - pad)), max(0, int(min(ys) - pad)), min(s.w, int(max(xs) + pad) + 1), min(s.h, int(max(ys) + pad) + 1)
        if x1 <= x0 or y1 <= y0:
            return
        q = Image.new('L', (x1 - x0, y1 - y0), 0)
        fn(ImageDraw.Draw(q), int(round(255 * a)), x0, y0)
        return q, (x0, y0)

    def _lay(s, r, c):
        if r:
            q = Image.new('RGBA', r[0].size, s.col(c))
            q.putalpha(r[0])
            s.im.alpha_composite(q, r[1])

    def poly(s, pts, c, a=1.):
        P = s.p(pts)
        s._lay(s._mark(P, 2, a, lambda d, f, x, y: d.polygon([(p - x, q - y) for p, q in P], fill=s.col(c) if f is None else f)), c)

    def line(s, pts, c, w=1., a=1.):
        P, W = s.p(pts), max(1, round(w * s.k))
        s._lay(s._mark(P, W + 2, a, lambda d, f, x, y: d.line([(p - x, q - y) for p, q in P], fill=s.col(c) if f is None else f, width=W, joint='curve')), c)

    def ell(s, x, y, rx, ry=None, c='#ffffff', a=1.):
        ry = rx if ry is None else ry
        P = s.p([(x - rx, y - ry), (x + rx, y + ry)])
        s._lay(s._mark(P, 2, a, lambda d, f, x_, y_: d.ellipse((P[0][0] - x_, P[0][1] - y_, P[1][0] - x_, P[1][1] - y_), fill=s.col(c) if f is None else f)), c)

    def text(s, t, x, y, size, c, font='Federo-Regular.ttf', a=1.):
        f = ImageFont.truetype(os.path.join(FONTS, font), max(4, round(size * s.k * 1.36)))
        s.d.text(s.p([(x, y)])[0], t, font=f, fill=s.col(c, a), anchor='mm')

    def arr(s, down=True):
        im = s.im
        v = np.asarray(im).astype(np.float32) / 255
        if down and s.ss > 1:
            v = v.copy()
            v[..., :3] *= v[..., 3:]
            h, w = v.shape[0] // s.ss * s.ss, v.shape[1] // s.ss * s.ss
            v = v[:h, :w].reshape(h // s.ss, s.ss, w // s.ss, s.ss, 4).mean((1, 3))
            v[..., :3] /= np.maximum(v[..., 3:], 1e-4)
        return v


def wob(r, n, a, b, w):
    """a line from a to b that a brush might have drawn: n points with a slow wobble of w units"""
    ph, q = r.uniform(0, TAU), r.uniform(.8, 1.7)
    return [(a[0] + (b[0] - a[0]) * i / n + w * math.sin(ph + q * TAU * i / n), a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]


def band(pts, ws):
    """outline of a ribbon along pts with half widths ws"""
    L, Q = [], []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = math.hypot(dx, dy) or 1.
        w = ws[i] if isinstance(ws, (list, tuple)) else ws
        L.append((x - dy / n * w, y + dx / n * w))
        Q.append((x + dy / n * w, y - dx / n * w))
    return L + Q[::-1]


# ------------------------------------------------------------------------------------------------------------------ layer a: far
def dune(x, seed=0.):
    """the line where the far bottom begins"""
    return 160 + 5 * math.sin(x / 47. + seed) + 3 * math.sin(x / 19. + 1.3 + seed) - 6 * math.exp(-((x - 800) / 70.) ** 2)


def _far(hour):
    H, den, ss = HOURS[hour], 2, 2
    k = den * ss
    x0, x1 = XA
    w, h = (x1 - x0) * k, (Y1 - Y0) * k
    ys, xs = np.linspace(0, 1, h, dtype=np.float32)[:, None], np.linspace(x0, x1, w, dtype=np.float32)[None, :]
    y_u = Y0 + ys * (Y1 - Y0)
    # depth of the water: a brushy gradient that sags where the light is weaker
    big = noise(h, w, 90 * k, 170 * k, 3, 3)
    t = np.clip(ys + (big - .5) * .22 + .03 * np.sin(xs / 37.), 0, 1)
    img = np.stack([np.interp(t, [q for q, _ in H['grad']], [_c(c)[i] for _, c in H['grad']]) for i in range(3)], -1).astype(np.float32)
    # brush strokes across the water, long and nearly level
    st = noise(h, w, 5 * k, 60 * k, 11, 3)
    img *= (1 + (st - .5) * .16)[..., None]
    # the surface from below: lines that crowd together toward the distance (y 84), wide and lazy overhead
    v = np.clip((y_u - Y0) / 46., 0, 1)
    rows = np.zeros((h, w), np.float32)
    f = noise(h, w, 30 * k, 26 * k, 21, 2)
    for i, (n, a) in enumerate(((7., 1.), (12., .7), (19., .5))):
        ph = n * (1 - (1 - v) ** 1.9) * TAU + 7. * (f - .5) + 2.2 * np.sin(xs / (23. - 5 * i) + i) + 1.6 * np.sin(xs / (9.7 - 2 * i) + 2 * i)
        rows += a * np.clip(np.sin(ph), 0, 1) ** (7 + 4 * i)
    rows *= (1 - v) ** .75 * (.35 + .9 * noise(h, w, 24 * k, 40 * k, 31, 2))
    lc = _c(H['line'])
    s = np.clip(rows * (.75 if hour != 'night' else .42), 0, .92)[..., None]
    img = img * (1 - s) + lc * s
    # where the sun (the moon, the town) stands behind the water: one bright place over each second window, never twice alike
    for u, a, rr in ((520, .5, 54), (700, .9, 62), (1000, 1., 70), (1180, .55, 50), (1340, .85, 66), (1500, .5, 50)):
        x = at(u, PA)
        g = np.exp(-(((xs - x) / rr) ** 2 + ((y_u - 42) / (rr * .62)) ** 2)) * a * H['sun'] * 1.25
        img = img * (1 - np.clip(g, 0, .95)[..., None]) + _c(H['glow']) * np.clip(g, 0, .95)[..., None]
    # far silhouettes: reef and weed in two mists, legs of the pier that lose themselves
    r = random.Random(5)
    sh = Sheet(x0, x1, Y0, Y1, den, ss)
    for depth, tone in ((0, .34), (1, .62)):
        q = sh.layer()
        c = mix(H['mist'], H['dark'], tone * .75)
        base = 150 + 9 * depth
        pts, x = [(x0, Y1)], x0
        while x <= x1:
            u = x + 60 * (depth + 1)
            pts.append((x, base + 7 * math.sin(u / 31.) + 5 * math.sin(u / 13. + 2) - 15 * max(0., math.sin(u / 97. + 2.2 * depth)) ** 3))
            x += 4
        q.poly(pts + [(x1, Y1)], c, .75)
        for _ in range(46):                                                                   # weeds on the ridge
            x = r.uniform(x0, x1)
            hh = r.uniform(8, 26) * (.7 + .5 * depth)
            y = base + 7 * math.sin((x + 60 * (depth + 1)) / 31.) + 4
            q.poly(band(wob(r, 8, (x, y + 3), (x + r.uniform(-7, 7), y - hh), 1.6), [1.7 * (1 - i / 8.4) for i in range(9)]), c, .75)
        if depth == 0:
            for i, u in enumerate((452, 486, 528, 560, 604, 648, 702, 1068, 1098, 1238, 1268, 1408, 1560)):      # the pier walks out to sea on its legs
                x, hw = at(u, PA), 2.4 + .5 * (i % 3)
                q.poly([(x - hw, Y0), (x + hw, Y0), (x + hw + .6, 170), (x - hw - .6, 170)], mix(H['mist'], H['dark'], .50), .62)
            for a, b, ya, yb in ((452, 486, 66, 128), (528, 560, 62, 130), (560, 604, 120, 70), (648, 702, 74, 136), (1068, 1098, 64, 118), (1238, 1268, 120, 60)):
                q.line([(at(a, PA), ya), (at(b, PA), yb)], mix(H['mist'], H['dark'], .46), 1.5, .5)
                q.line([(at(a, PA), yb), (at(b, PA), ya)], mix(H['mist'], H['dark'], .46), 1.1, .4)
        sh.put(q, blur=1.5 - .8 * depth)
    q = sh.arr(False)
    a = q[..., 3:] * np.clip(.30 + .9 * ys, 0, 1)[..., None]
    img = img * (1 - a) + q[..., :3] * a
    # the bottom: sand in slow waves with the net of light on it
    line = np.array([dune(x) for x in xs[0]], np.float32)[None, :]
    sand = 1 / (1 + np.exp(np.clip(-(y_u - line) * 1.6, -40, 40)))
    rip = .5 + .5 * np.sin((y_u - line) * 1.35 + 2.2 * np.sin(xs / 15.) + 5 * noise(h, w, 40 * k, 60 * k, 41, 2))
    sc = _c(H['sand']) * (1.04 - .52 * np.clip((y_u - line) / 44., 0, 1)[..., None]) * (.90 + .16 * rip[..., None])
    ca = net(h, w, 5.5 * k, 15 * k, 51, 11.) * (.42 if hour != 'night' else .20) * np.clip((y_u - line) / 10., 0, 1)
    sc = sc + (lc - sc) * np.clip(ca, 0, .75)[..., None]
    fog = np.clip(1 - (y_u - line) / 22., 0, 1)[..., None] * .62
    sc = sc * (1 - fog) + _c(H['mist']) * fog
    img = img * (1 - sand[..., None]) + sc * sand[..., None]
    # shafts: they lean the way the sun stands (low in the west: down to the east), each a soft edge and a harder one
    lean = .42
    sx = xs - (y_u - Y0) * lean
    beam = np.zeros((h, w), np.float32)
    x = x0 - 80.
    while x < x1:
        ww, a = r.uniform(5, 19), r.uniform(.25, 1.)
        d = (sx - x) / (ww * (1 + .55 * ys))
        beam += a * np.clip(1 - np.abs(d - .35) * 1.0, 0, 1) ** 1.3 * np.clip(d * 5 + 1, 0, 1)
        x += r.uniform(13, 37)
    beam *= np.exp(-ys * 1.75) * (.70 + .6 * noise(h, w, 60 * k, 9 * k, 61, 2))
    b = np.clip(beam * H['rays'], 0, .8)[..., None]
    img = img + (_c(H['ray']) - img) * b
    # what floats in the water
    q = Sheet(x0, x1, Y0, Y1, den, ss)
    for i in range(1500):
        x, y = r.uniform(x0, x1), Y0 + r.random() ** .8 * 150
        z = r.choice((.16, .2, .28, .4))
        q.ell(x, y, z, z, H['line'], r.uniform(.12, .5))
    q = q.arr(False)
    img = img * (1 - q[..., 3:]) + q[..., :3] * q[..., 3:]
    img = np.clip(img, 0, 1)
    img = img[:h // ss * ss, :w // ss * ss].reshape(h // ss, ss, w // ss, ss, 3).mean((1, 3))
    return np.concatenate([img, np.ones_like(img[..., :1])], -1)


# ------------------------------------------------------------------------------------------------------------------ layer b: near
def _shade_col(H, c, k=.35):
    """what a colour is after some metres of water"""
    return mix(c, H['near'], k)


def _pile(s, H, r, u, w, tide=(), front=True, mussels=(150, 178), blur=0.):
    """leg of the pier at x u (window coordinates), w units wide; tide = [(y0, y1, colour), ...] coats of paint from the top down"""
    x, q = at(u, PB), s.layer()
    edge = lambda y: .35 * math.sin(y / 5.1 + u) + .22 * math.sin(y / 1.9)
    side = lambda q_, y0, y1, a, b, c, al=1.: q_.poly([(x + a + edge(y), y) for y in np.arange(y0, y1 + .1, 1.5)] + [(x + b + edge(y + 9), y) for y in np.arange(y1, y0 - .1, -1.5)], c, al)
    wd = _shade_col(H, '#6a5648', .45)
    side(q, Y0, Y1, -w / 2 - .5, w / 2 + .5, H['near'])
    side(q, Y0, Y1, -w / 2, w / 2, wd)
    for y0, y1, c in tide:
        c = _shade_col(H, c, .16 if H is not HOURS['night'] else .42)
        n = 26
        top = [(x - w / 2 + edge(y0) + w * i / n, y0 + r.uniform(-1.4, 1.4)) for i in range(n + 1)]
        bot = [(x - w / 2 + edge(y1) + w * i / n, y1 + r.uniform(-2.6, 2.2)) for i in range(n, -1, -1)]
        q.poly(top + bot, c)
        for _ in range(int((y1 - y0) * w / 60)):                                               # flakes
            fx, fy = x + r.uniform(-w / 2 + 1, w / 2 - 1), r.uniform(y0, y1)
            a = r.uniform(.6, 2.2)
            q.poly([(fx + a * math.cos(t) * r.uniform(.6, 1), fy + a * .7 * math.sin(t) * r.uniform(.6, 1)) for t in np.arange(0, TAU, .9)], mix(wd, c, r.uniform(0, .35)), .9)
    side(q, Y0, Y1, -w / 2, -w / 2 + w * .16, H['line'], .26)                                  # light on its west side, shade on the east
    side(q, Y0, Y1, w * .18, w / 2, H['near'], .30)
    side(q, Y0, Y1, w * .36, w / 2, H['near'], .34)
    for i in range(3):
        a = r.uniform(-w * .3, w * .3)
        q.line([(x + a + edge(y), y) for y in np.arange(Y0, Y1, 3)], H['near'], .3, .35)
    if mussels:
        y0, y1 = mussels
        for _ in range(int((y1 - y0) * w * .30)):                                             # like a sleeve
            y = y0 + (y1 - y0) * r.random() ** .75
            a, b, t = x + r.uniform(-w / 2 - 1.2, w / 2 + 1.2), r.uniform(1.0, 1.9), r.uniform(-.8, .8)
            sh = [(a + b * math.cos(v) * .55 * math.cos(t) - b * math.sin(v) * math.sin(t), y + b * math.sin(v) * math.cos(t) + b * .55 * math.cos(v) * math.sin(t)) for v in np.arange(0, TAU, .5)]
            c = _shade_col(H, r.choice(('#2c3a5a', '#3a3050', '#28344a', '#4a4468')), .25)
            q.poly(sh, H['near'])
            q.poly([(p[0] * .82 + a * .18, p[1] * .82 + y * .18) for p in sh], c)
            q.line([(a - b * .2, y - b * .4), (a, y + b * .2)], H['line'], .26, .5)
    s.put(q, blur)


def _kelp(s, H, r, u, foot, top, n=9, c='#6a7a2c', blur=0., size=1.):
    """one plant of kelp: stalk, floats, long torn leaves that all lean with the current"""
    x, q = at(u, PB), s.layer()
    c = _shade_col(H, c, .30)
    pts = [(x + 7 * size * math.sin((foot - y) / 26. + u) * (foot - y) / 90. + (foot - y) * .05, y) for y in np.linspace(foot, top, 22)]
    q.line(pts, H['near'], 1.7 * size)
    q.line(pts, mix(c, H['line'], .10), .9 * size)
    for i in range(1, 21):
        if r.random() < .12:
            continue
        (px, py), sd = pts[i], 1 if i % 2 else -1
        L, dr = r.uniform(12, 23) * size * (1 - .3 * i / 22), r.uniform(-.5, .25)
        lf = [(px + sd * L * t * .92 + 2.4 * math.sin(3.6 * t + i) * t, py + L * (dr * t - .32 * math.sin(math.pi * t)) + 1.1 * math.sin(9 * t + i)) for t in np.linspace(0, 1, 11)]
        ws = [size * 2.2 * math.sin(math.pi * min(1, .12 + t * .9)) ** .7 for t in np.linspace(0, 1, 11)]
        cc = mix(c, r.choice((H['line'], H['near'], '#c8a03c')), r.uniform(.02, .26))
        q.poly(band(lf, [v + .42 for v in ws]), H['near'], .9)
        q.poly(band(lf, ws), cc)
        q.line(lf[1:-1], mix(cc, H['line'], .30), .32, .7)
        q.ell(px + sd * 1.2, py, 1.15 * size, 1.5 * size, H['near'])
        q.ell(px + sd * 1.2, py, .8 * size, 1.1 * size, mix(cc, H['line'], .25))
    s.put(q, blur)


def _outlined(q, H, pts, c, o=.5):
    q.poly(pts, c)
    q.line(pts + [pts[0], pts[1]], H['near'], o)


def _sandline(x):
    return 171 + 2.4 * math.sin(x / 23.) + 1.6 * math.sin(x / 9. + 1)


def lamp_post(s, H, u, foot, lit=False):
    """the street lamp that stands on the bottom of the sea; nobody knows since when"""
    x, q = at(u, PB), s.layer()
    c, hi = _shade_col(H, '#3c5a50', .22), mix('#3c5a50', H['line'], .45)
    top = foot - 78
    for a, b, w0, w1 in ((foot, foot - 6, 6., 4.6), (foot - 6, foot - 20, 3.4, 2.4), (foot - 20, top + 14, 1.5, 1.2)):
        q.poly([(x - w0 - .5, a), (x + w0 + .5, a), (x + w1 + .5, b), (x - w1 - .5, b)], H['near'])
        q.poly([(x - w0, a), (x + w0, a), (x + w1, b), (x - w1, b)], c)
        q.poly([(x - w0, a), (x - w0 * .5, a), (x - w1 * .5, b), (x - w1, b)], hi, .7)
    for y, w in ((foot - 20, 3.2), (foot - 24, 2.4), (top + 24, 5.2), (top + 14, 3.0)):
        q.poly([(x - w - .4, y - 1.2), (x + w + .4, y - 1.2), (x + w + .4, y + 1.2), (x - w - .4, y + 1.2)], H['near'])
        q.poly([(x - w, y - .8), (x + w, y - .8), (x + w, y + .8), (x - w, y + .8)], mix(c, hi, .5))
    pane = '#ffd98a' if lit else _shade_col(H, '#8ab8a8', .30)
    q.poly([(x - 4.4, top + 13), (x + 4.4, top + 13), (x + 7.6, top - 2), (x - 7.6, top - 2)], H['near'])
    q.poly([(x - 3.6, top + 12.2), (x + 3.6, top + 12.2), (x + 6.6, top - 1.2), (x - 6.6, top - 1.2)], pane)
    if lit:
        q.ell(x, top + 5.5, 2.4, 3.4, '#fff6d8')
    else:
        q.poly([(x - 2.8, top + 12.2), (x - .8, top + 12.2), (x - 2.4, top - 1.2), (x - 5, top - 1.2)], H['line'], .35)
    q.line([(x, top + 12.5), (x, top - 1.5)], H['near'], .8)
    _outlined(q, H, [(x - 9, top - 2), (x + 9, top - 2), (x + 4, top - 8), (x + 1.5, top - 9), (x - 1.5, top - 9), (x - 4, top - 8)], c)
    q.line([(x - 7, top - 3), (x - 3.4, top - 7.4)], hi, .8, .8)
    q.ell(x, top - 10.4, 1.7, 1.9, H['near'])
    q.ell(x - .2, top - 10.6, 1.2, 1.4, hi)
    for i, (a, b) in enumerate(((-3, 4), (2.4, 9), (-1.6, 13), (1.5, 30), (-1.2, 47))):                 # barnacles, a sprig of weed
        q.ell(x + a, foot - b, 1.0, .8, _shade_col(H, '#d8d0b8', .3))
    q.line([(x - 5.2, top + 24), (x - 7, top + 32), (x - 5.6, top + 38), (x - 7.4, top + 44)], _shade_col(H, '#7a9a3c', .2), .9)
    s.put(q)


def _near(hour):
    H, night = HOURS[hour], hour == 'night'
    s, r = Sheet(*XB, Y0, Y1, 3, 2), random.Random(77)
    X = lambda u: at(u, PB)
    # ---- 7: the legs of the pier, painted four times, and at the very bottom the blue of the first year
    for u, w in ((468, 9), (585, 8)):
        _pile(s, H, r, u, w, ((Y0, 96, '#4f8a5c'), (96, 128, '#a84a3c')), mussels=(134, 172), blur=.35)
    q = s.layer()
    for a, b, ya, yb in ((468, 505, 88, 52), (548, 585, 60, 100)):
        q.line([(X(a), ya), (X(b), yb)], H['near'], 3.4)
        q.line([(X(a), ya), (X(b), yb)], _shade_col(H, '#6a5648', .5), 2.2)
    s.put(q, .3)
    coats = ((Y0, 82, '#3f9a5e'), (82, 116, '#c84a38'), (116, 143, '#f0e8d4'), (143, 166, '#2f6ac0'))
    _pile(s, H, r, 507, 22, coats, mussels=(158, 180))
    _pile(s, H, r, 549, 18, tuple((a + 5 if a > Y0 else a, b + 5, c) for a, b, c in coats), mussels=(163, 182))
    q = s.layer()                                                                             # an iron strap with its bolts
    for u, w in ((507, 23), (549, 19)):
        q.poly([(X(u) - w / 2 - .8, 99), (X(u) + w / 2 + .8, 99), (X(u) + w / 2 + .8, 103.4), (X(u) - w / 2 - .8, 103.4)], H['near'])
        q.poly([(X(u) - w / 2 - .3, 99.6), (X(u) + w / 2 + .3, 99.6), (X(u) + w / 2 + .3, 102.6), (X(u) - w / 2 - .3, 102.6)], _shade_col(H, '#9a6a48', .2))
        for a in (-.32, 0, .32):
            q.ell(X(u) + a * w, 101.1, .8, .8, H['line'], .7)
    # a very small message, at the height of a diver: whoever paints down here signs his work
    q.text('A. DAY', X(507), 150.5, 3.4, _shade_col(H, '#f4f0e0', .05), 'PermanentMarker-Regular.ttf', .85)
    s.put(q)
    # ---- 6: kelp
    for u, foot, top, sz, bl in ((632, 186, 74, .8, .5), (722, 188, 62, .85, .45), (656, 194, 44, 1.1, 0), (707, 195, 40, 1.15, 0), (738, 194, 92, 1.0, 0), (676, 192, 112, .8, 0)):
        _kelp(s, H, r, u, foot, top, size=sz, blur=bl)
    # ---- the near bottom, all along: sand, stones, grass, small belongings
    q = s.layer()
    x0, x1 = XB
    q.poly([(x0, Y1)] + [(x, _sandline(x) - .5) for x in range(x0, x1 + 1, 3)] + [(x1, Y1)], H['near'], .8)
    sd = _shade_col(H, H['sand'], .22)
    q.poly([(x0, Y1)] + [(x, _sandline(x)) for x in range(x0, x1 + 1, 3)] + [(x1, Y1)], sd)
    for i in range(420):
        x, y = r.uniform(x0, x1), 0
        y = _sandline(x) + r.uniform(1, 22)
        q.line([(x, y), (x + r.uniform(4, 15), y + r.uniform(-.8, .8))], r.choice((H['line'], H['near'])), .35, r.uniform(.15, .45))
    for i in range(150):
        x = r.uniform(x0, x1)
        y, a = _sandline(x) + r.uniform(0, 16), r.uniform(.8, 3.4)
        c = _shade_col(H, r.choice(('#8a8a90', '#a89a88', '#6a7a80', '#b8a0a0')), .3)
        q.ell(x, y, a + .35, a * .62 + .35, H['near'])
        q.ell(x, y, a, a * .62, c)
        q.ell(x - a * .25, y - a * .2, a * .5, a * .22, H['line'], .35)
    for i in range(90):
        x = r.uniform(x0, x1)
        y = _sandline(x) + r.uniform(1, 9)
        for j in range(r.randint(3, 7)):
            hh = r.uniform(4, 12)
            q.poly(band([(x + j * .9, y), (x + j * .9 + 1.4, y - hh * .5), (x + j * .9 + r.uniform(1, 4.5), y - hh)], [.7, .5, .08]), _shade_col(H, r.choice(('#5a9a4a', '#7aaa3c', '#3f8a5c')), .28))
    star = lambda x, y, a, c: _outlined(q, H, [(x + a * (1 if i % 2 == 0 else .42) * math.cos(i * math.pi / 5 + .3), y + a * .62 * (1 if i % 2 == 0 else .42) * math.sin(i * math.pi / 5 + .3)) for i in range(10)], _shade_col(H, c, .12), .4)
    star(X(1026), 178, 4.6, '#e8824a')
    star(X(702), 180, 3.6, '#d85a6a')
    star(X(1512), 179, 4., '#e8a040')
    s.put(q)
    # ---- 5: twelve lamps in a row, seen from below: twelve soft rounds, exactly even
    q, core = s.layer(), s.layer()
    lc = '#ffd070' if night or hour == 'gold' else '#fff4c0'
    for i in range(12):
        x = X(840) + (i - 5.5) * 10.4
        for a, al in ((6.2, .22), (4.6, .35), (3.2, .6)):
            q.ell(x, 69, a, a * .74, lc, al * (1. if night else .85))
        core.ell(x, 69, 2.2, 1.7, '#fffbe6', .95)
        if hour != 'day':                                                                     # each with a trembling tail
            for j in range(9 if night else 6):
                y = 75 + j * 5.2
                core.line([(x + 1.5 * math.sin(j * 1.9 + i), y), (x + 1.5 * math.sin(j * 1.9 + i + .8) + .5, y + 2.7)], lc, 1.7 - .13 * j, .72 - .072 * j)
    s.put(q, 1.3)
    s.put(core, .32)
    q = s.layer()                                                                             # a teapot; the crab in it has moved in for good
    x, y, pc = X(822), 174, _shade_col(H, '#e8e0cc', .16)
    q.line([(x + 6.5, y - 5), (x + 11, y - 8), (x + 12.4, y - 10.5)], H['near'], 3.2)
    q.line([(x + 6.5, y - 5), (x + 11, y - 8), (x + 12, y - 10)], pc, 2.)
    q.line([(x - 6, y - 8), (x - 11, y - 7), (x - 10.5, y - 2), (x - 6, y - 1.5)], H['near'], 1.9)
    q.line([(x - 6, y - 8), (x - 11, y - 7), (x - 10.5, y - 2), (x - 6, y - 1.5)], pc, 1.0)
    q.ell(x, y - 4.5, 8.4, 6.4, H['near'])
    q.ell(x, y - 4.5, 7.8, 5.8, pc)
    q.ell(x - 2.6, y - 6.6, 2.6, 1.8, H['line'], .6)
    q.ell(x, y - 10., 4.6, 1.5, H['near'])
    for a in (-1, 1):
        q.line([(x + a * 1.4, y - 10.4), (x + a * 1.9, y - 13.4)], _shade_col(H, '#e0603c', .1), .7)
        q.ell(x + a * 1.9, y - 13.8, .95, .95, '#fdfbf0')
        q.ell(x + a * 1.9 + .2, y - 13.8, .45, .45, '#14141c')
        q.ell(x + a * 5.2, y - 11.3, 2.0, 1.4, H['near'])
        q.ell(x + a * 5.2, y - 11.4, 1.6, 1.0, _shade_col(H, '#e0603c', .1))
    s.put(q)
    # ---- 4: the stage of the gray fish: a flat stone he has never been seen to leave
    q = s.layer()
    x = X(1000)
    q.ell(x, 173, 25, 5., H['near'])
    q.ell(x, 172.4, 24.3, 4.3, _shade_col(H, '#8a9298', .25))
    q.ell(x - 6, 171.2, 13, 1.7, H['line'], .28)
    s.put(q)
    # ---- 3: the shadow of a hat: somebody bends over the side and looks down (at night the lantern's light)
    q = s.layer()
    x = X(1190)
    if not night:
        c = mix(H['near'], H['mist'], .10)
        q.ell(x, 62, 15, 5.4, c, .92)                                                         # the brim
        q.ell(x, 62, 7.6, 4.0, mix(c, H['near'], .5), .95)
        q.poly([(x - 9.6, 70), (x - 5, 65), (x + 5, 65), (x + 9.6, 70), (x + 9, 75), (x - 9, 75)], c, .55)
        s.put(q, .55)
    else:
        for a, al in ((24, .16), (15, .28), (8, .55)):
            q.ell(x - 10, 60, a, a * .42, '#ffc860', al)
        s.put(q, 1.4)
        q = s.layer()
        for j in range(8):
            q.line([(x - 10 + 2.2 * math.sin(j * 2.1), 65 + j * 5.4), (x - 9 + 2.2 * math.sin(j * 2.1 + .9), 68 + j * 5.4)], '#ffd070', 2.6 - .24 * j, .7 - .07 * j)
        s.put(q, .3)
    q = s.layer()                                                                             # the mooring rope goes down to an iron ring in a stone; a bottle, corked, with its letter
    rp = [(X(1118) + 9 * math.sin(t * 3.1), 58 + 116 * t) for t in np.linspace(0, 1, 26)]
    q.line(rp, H['near'], 1.7)
    q.line(rp, _shade_col(H, '#d8c08a', .22), 1.0)
    _outlined(q, H, [(X(1118) - 9, 180), (X(1118) - 7, 172), (X(1118) + 5, 170.5), (X(1118) + 9, 176), (X(1118) + 9.6, 181)], _shade_col(H, '#8a8a8c', .3))
    bx, by = X(1178), 173
    bt = [(bx - 9, by + 2.6), (bx - 9.6, by - 1.6), (bx + 2, by - 5.4), (bx + 6, by - 5.2), (bx + 10.4, by - 6.6), (bx + 11, by - 4.8), (bx + 6.6, by - 3.2), (bx + 4, by - .8)]
    _outlined(q, H, bt, _shade_col(H, '#4a9a6a', .1), .6)
    _outlined(q, H, [(bx - 6.6, by + .6), (bx - 6.9, by - 1.4), (bx + .6, by - 3.9), (bx + 1.2, by - 2)], '#f4ecd0', .3)
    q.line([(bx + 10.6, by - 5.6), (bx + 12.4, by - 6.3)], _shade_col(H, '#b88a58', .1), 1.6)
    s.put(q)
    # ---- 2: open water; the wheel's lamps as colored coins on the surface; a deck chair that faces the window
    if not night:
        q = s.layer()
        for i, c in enumerate(('#ff6a5a', '#ffd050', '#6ae08a', '#5ab8ff', '#ff8ad0', '#ffd050', '#ff6a5a', '#7ae0e0', '#ffb040')):
            a = math.pi * (.06 + .88 * i / 8)
            x, y = X(1320) - 50 * math.cos(a), 74 - 17 * math.sin(a)
            q.ell(x, y, 3.4, 2.1, c, .85)
            q.ell(x - .6, y - .4, 1.4, .8, '#ffffff', .8)
        s.put(q, .35)
    q = s.layer()
    x, y = X(1346), 176
    wd, cl = _shade_col(H, '#b8864a', .15), (_shade_col(H, '#d8483c', .1), _shade_col(H, '#f4ecd4', .1))
    for a, b in (((x - 10, y), (x + 7, y - 21)), ((x + 9, y), (x - 9, y - 11))):
        for dx in (-3.2, 3.4):
            q.line([(a[0] + dx, a[1] + dx * .3), (b[0] + dx, b[1] + dx * .3)], H['near'], 1.9)
            q.line([(a[0] + dx, a[1] + dx * .3), (b[0] + dx, b[1] + dx * .3)], wd, 1.1)
    seat = lambda t, w: (x + 7.6 - 17 * t + w * 3.4, y - 20.6 + 13.5 * t + 6.5 * math.sin(math.pi * t) + w * 1.0)
    n = 5
    q.poly([seat(t, -1.3) for t in np.linspace(0, 1, 12)] + [seat(t, 1.3) for t in np.linspace(1, 0, 12)], H['near'])
    for i in range(n):
        a, b = -1.1 + 2.2 * i / n, -1.1 + 2.2 * (i + 1) / n
        q.poly([seat(t, a) for t in np.linspace(.02, .98, 12)] + [seat(t, b) for t in np.linspace(.98, .02, 12)], cl[i % 2])
    s.put(q)
    # ---- 1: on the sand stands a street lamp
    lamp_post(s, H, 1480, 176)
    q = s.layer()                                                                             # its kerb stone, and a small sign for those who swim by
    x = X(1452)
    q.line([(x, 180), (x, 163)], H['near'], 1.8)
    q.line([(x, 180), (x, 163)], _shade_col(H, '#9aa0a0', .2), 1.0)
    _outlined(q, H, [(x - 12, 153), (x + 12, 151.6), (x + 12.4, 162), (x - 11.6, 163.4)], _shade_col(H, '#2f5f9a', .12), .6)
    q.text('NO', x + .2, 154.9, 3.1, '#f4f0e0', 'BebasNeue-Regular.ttf')
    q.text('DIVING', x + .4, 159.3, 3.9, '#f4f0e0', 'BebasNeue-Regular.ttf')
    s.put(q)
    if hour != 'day':                                                                         # the evening reaches the near things too
        v = np.asarray(s.im).astype(np.float32) / 255
        yy = np.linspace(0, 1, v.shape[0], dtype=np.float32)[:, None]
        g = np.clip(1 - yy * 1.3, 0, 1)[..., None] * (.26 if hour == 'gold' else .14)
        v[..., :3] = v[..., :3] * (1 - g) + _c(H['glow']) * g
        s.im = Image.fromarray((v * 255).astype(np.uint8), 'RGBA')
    return s.arr()


def sea(hour, layer):
    """the sea from below the surface as float RGBA: hour day, gold or night; layer a (far, density 2) or b (near, density 3)"""
    return _far(hour) if layer == 'a' else _near(hour)


# ------------------------------------------------------------------------------------------------------------------ what lives there
INK = '#0e2a34'


def _fishlet(q, x, y, L, turn=1., wag=0., c='#d8e8d0', c2='#4a8a8c', stripe=None, a=1.):
    """a small fish seen from the side; turn 1 = to the left, -1 = to the right, near 0 = it turns; wag bends the tail"""
    t = turn if abs(turn) > .16 else math.copysign(.16, turn or 1)
    f = lambda px, py: (x + px * L * t, y + py * L)
    body = [f(-.5, .02), f(-.36, -.10), f(-.1, -.17), f(.18, -.10), f(.36, -.03 + wag * .05), f(.36, .05 + wag * .05), f(.18, .11), f(-.1, .17), f(-.36, .11)]
    tail = [f(.33, .01 + wag * .05), f(.56, -.16 + wag * .16), f(.50, .02 + wag * .16), f(.56, .19 + wag * .16)]
    q.poly(tail, c2, a)
    q.line(tail + tail[:1], INK, .28, .8 * a)
    q.poly([f(-.06, -.15), f(.10, -.28), f(.16, -.10)], c2, a)
    q.poly(body, c, a)
    q.poly([f(-.42, -.05), f(-.1, -.17), f(.18, -.10), f(.35, -.02 + wag * .05), f(0, -.03)], c2, .75 * a)
    if stripe:
        q.line([f(-.30, .02), f(.30, .03 + wag * .04)], stripe, L * .05, a)
    q.line(body + body[:1], INK, .30, .85 * a)
    if L > 5 and abs(t) > .4:
        q.ell(*f(-.35, -.02), L * .045 + .15, None, '#fbfdf4', a)
        q.ell(*f(-.355, -.02), L * .026 + .08, None, '#10181c', a)


def school(n=40, w=120, h=60, seed=3, L=9., colors=('#e4f0d4', '#4f9a94', '#ffd070')):
    """frames 0-3 swim on the spot, 4-11 the turn: all of them round at once, a flash of bellies, and back again"""
    r, cells = random.Random(seed), []
    at_ = []
    while len(at_) < n:
        a, q = r.uniform(0, TAU), math.sqrt(r.random())
        x, y = w / 2 + (w / 2 - 9) * q * math.cos(a), h / 2 + (h / 2 - 7) * q * math.sin(a)
        if all(math.hypot((x - p[0]) * .55, y - p[1]) > 3.4 for p in at_):
            at_.append((x, y, r.uniform(.78, 1.12), r.uniform(0, TAU)))
        elif r.random() < .02:
            at_.append((x, y, r.uniform(.7, .9), r.uniform(0, TAU)))
    at_.sort(key=lambda p: p[2])
    turns = [1, 1, 1, 1, .55, -.2, -.85, -1, -1, -.5, .25, .85]
    for i, t in enumerate(turns):
        s = Sheet(0, w, 0, h, 3, 2)
        for x, y, k, ph in at_:
            lag = (w / 2 - x) / w * .5
            tt = max(-1., min(1., t + (lag if 3 < i < 11 else 0)))
            dx = (0, .5, 0, -.5)[i % 4] + (0 if i < 4 else -4 * math.sin(math.pi * (i - 3) / 8.))
            c = mix(colors[0], '#ffffff', .5 if abs(tt) < .6 else .1 * k)
            _fishlet(s, x + dx + .5 * math.sin(ph), y + .7 * math.sin(ph + i * TAU / 4), L * k, tt, math.sin(ph + i * TAU / 4), mix(c, colors[1], .35 * (1.12 - k) / .4), colors[1], colors[2], .72 + .25 * k)
        cells.append(s.arr())
    return cells


def single(L, c, c2, stripe, fancy=False):
    s = Sheet(0, L * 1.3, 0, L * .8, 3, 3)
    _fishlet(s, L * .62, L * .40, L, 1., .3, c, c2, stripe)
    if fancy:
        f = lambda px, py: (L * .62 + px * L, L * .40 + py * L)
        for a in (-.18, .02, .20):
            s.poly(band([f(a, -.15), f(a + .03, 0), f(a, .14)], .035 * L), stripe, .85)
        s.poly([f(-.12, .05), f(.06, .15), f(.03, .02)], c2)
        s.line([f(-.12, .05), f(.06, .15), f(.03, .02)], INK, .25)
        s.line([f(-.50, .04), f(-.44, .045)], INK, .4)
    return s.arr()


def gray(look=0., lid=0., fin=0., shut=False, W=86, HH=58):
    """the fish of the saucer, wide as a tray, from in front: he has been waiting, he will not say for what. look -1..1 = where he looks, lid = eyelids"""
    s = Sheet(0, W, 0, HH, 3, 3)
    x, y = W / 2, HH / 2 + 3
    b, dk, lt, bl = '#8f9ca4', '#66757f', '#b9c6c8', '#d4dad2'
    sway = 1.2 * math.sin(fin)
    for sd in (-1, 1):                                                                       # side fins like elbows
        f = [(x + sd * 24, y + 1), (x + sd * 37, y - 6 + sway * sd), (x + sd * 41, y + 1 + sway), (x + sd * 37, y + 9 + sway), (x + sd * 25, y + 8)]
        s.poly([(px + (px - x) * .02, py) for px, py in f], INK)
        s.poly([(x + (px - x) * .965, y + (py - y) * .93) for px, py in f], dk)
        for k in range(3):
            s.line([(x + sd * 27, y + 3 + k * 1.4), (x + sd * 38, y - 2 + k * 3.8 + sway)], INK, .35, .6)
    sp = [(x - 17, y - 15)] + [(x - 15 + i * 5, y - (26 if i % 2 else 19) + abs(i - 3) * 1.4) for i in range(7)] + [(x + 17, y - 15)]
    s.poly(sp, INK)
    s.poly([(x + (px - x) * .95, py + 1) for px, py in sp], dk)
    egg = lambda k, dy=0.: [(x + 31 * k * math.copysign(abs(math.cos(t)) ** .86, math.cos(t)), y + dy + (19 if math.sin(t) > 0 else 17) * k * math.sin(t)) for t in np.linspace(0, TAU, 60)]
    s.poly(egg(1.02), INK)
    s.poly(egg(.985), b)
    s.poly([(px, py) for px, py in egg(.97) if py > y + 5.5], bl)                                 # his belly
    s.poly([(px, py) for px, py in egg(.97) if py < y - 9], mix(b, lt, .8), .8)
    r = random.Random(4)
    for _ in range(70):                                                                      # freckles of a serious person
        t, q = r.uniform(0, TAU), math.sqrt(r.random())
        px, py = x + 27 * q * math.cos(t), y - 4 + 12 * q * math.sin(t)
        s.ell(px, py, r.uniform(.3, .9), None, r.choice((dk, lt)), .7)
    m = [(x - 16, y + 11.5), (x - 12, y + 8.2), (x - 5, y + 6.4), (x, y + 6.0), (x + 5, y + 6.4), (x + 12, y + 8.2), (x + 16, y + 11.5)]        # the corners of the mouth
    s.line([(px, py + 1.2) for px, py in m], bl, 2.2)
    s.line(m, INK, 1.35)
    s.line([(x - 6, y + 11.4), (x, y + 10.6), (x + 6, y + 11.4)], dk, .7, .8)
    for sd in (-1, 1):
        ex, ey = x + sd * 16.5, y - 6.5
        s.ell(ex, ey, 7.4, 6.8, INK)
        s.ell(ex, ey, 6.6, 6.0, '#f6f6e6' if not shut else mix(b, dk, .35))
        if not shut:
            px = ex + look * 3.3
            s.ell(px, ey + .5, 2.9, 3.1, '#28343a')
            s.ell(px - .9, ey - .8, .95, None, '#ffffff')
        lid_ = 1. if shut else lid
        s.poly([(ex - 7, ey - 7)] + [(ex + 6.7 * math.cos(t), ey - 6.2 * math.sin(t)) for t in np.linspace(math.pi, 0, 20)][::1] + [(ex + 7, ey - 7)], mix(b, dk, .4), 0)
        yl = ey - 6. + 12. * (.30 + .62 * lid_)                                              # heavy lids: he is offended
        lidp = [(ex + 6.7 * math.cos(t), min(yl + sd * .10 * (6.7 * math.cos(t)) * (-1), ey - 6.1 * math.sin(t))) for t in np.linspace(math.pi, 0, 24)]
        s.poly(lidp + [(ex + 6.7, yl - sd * .6), (ex - 6.7, yl + sd * .6)], mix(b, dk, .4))
        s.line([(ex - 6.5, yl + sd * .65), (ex + 6.5, yl - sd * .65)], INK, .95)
    if shut:
        for sd in (-1, 1):
            for k in (-1, 0, 1):
                s.line([(x + sd * 16.5 + k * 3, y - 1.4), (x + sd * 16.5 + k * 3.8, y + .6)], INK, .6)
    return s.arr()


def gray_strip():
    """0-4 the five looks (far west, west, ahead, east, far east), 5-16 he waits: breathes, blinks once, looks at nobody else"""
    cells = [gray(q, 0, .8) for q in (-1, -.5, 0, .5, 1)]
    cells += [gray(0, 1. if i == 8 else .35 if i in (7, 9) else 0., i * TAU / 6) for i in range(12)]
    return cells


def jelly(i, W=40, HH=62):
    s, ph = Sheet(0, W, 0, HH, 3, 2), i * TAU / 6
    p = 1 + .10 * math.sin(ph)
    x, y = W / 2, 18
    q = s.layer()
    for k in range(7):
        a = -9 + k * 3
        q.line([(x + a * p + 1.8 * math.sin(ph + t * 5 + k), y + 4 + t * (34 - abs(a))) for t in np.linspace(0, 1, 12)], '#ffd8e8', .7, .62)
    for k in (-3, 0, 3):
        q.poly(band([(x + k + 1.5 * math.sin(ph + t * 4 + k), y + 3 + t * 24) for t in np.linspace(0, 1, 10)], [1.8 * (1 - v / 11) for v in range(10)]), '#ffb8d0', .5)
    dome = [(x + 13.5 * p * math.cos(t), y + 4 - 15 / p * math.sin(t)) for t in np.linspace(0, math.pi, 26)]
    hem = [(x - 13.5 * p + 27 * p * t, y + 4 + 1.8 * abs(math.sin(t * math.pi * 6))) for t in np.linspace(0, 1, 30)]
    q.poly(dome + hem, '#ffc8dc', .55)
    q.line(dome + hem + dome[:1], '#fff0f4', .55, .9)
    q.poly([(x - 9 * p + 5 * math.cos(t), y - 2 + 6 * math.sin(t)) for t in np.linspace(0, TAU, 16)], '#ffffff', .35)
    for k in (-1, 1):
        q.ell(x + k * 4, y - 1, 2.4, 3., '#ff9ac0', .5)
    s.put(q)
    return s.arr()


def eel(L=250, HH=34):
    """goes by from right to left; it takes nine seconds, and one never sees the head: it is always already in the dark"""
    s = Sheet(0, L, 0, HH, 3, 2)
    pts = [(x, HH / 2 + 5.5 * math.sin(x / 21.)) for x in np.linspace(6, L - 4, 90)]
    ws = [5.4 * min(1, .55 + i / 26.) * (1 - max(0, (i - 52) / 40.)) ** .8 + .4 for i in range(90)]
    fin = [(x, y - w - 2.4 + .8 * math.sin(i * .9)) for i, ((x, y), w) in enumerate(zip(pts, ws))]
    s.poly(fin[8:] + pts[:7:-1], '#4a5c3c')
    s.line(fin[8:], INK, .5)
    s.poly(band(pts, [w + .6 for w in ws]), INK)
    s.poly(band(pts, ws), '#6f7f4a')
    s.poly(band([(x, y + w * .5) for (x, y), w in zip(pts, ws)], [w * .42 for w in ws]), '#c4c08a', .85)
    r = random.Random(8)
    for i in range(120):
        j = r.randrange(6, 86)
        s.ell(pts[j][0] + r.uniform(-1.4, 1.4), pts[j][1] - ws[j] * r.uniform(.1, .7), r.uniform(.4, 1.1), None, '#46543a', .8)
    v = s.arr()
    v[..., 3] *= np.clip((np.linspace(0, L, v.shape[1]) - 6) / 46., 0, 1)[None, :] ** 1.4
    return v


def bubbles(n=11, W=14, HH=70, seed=1):
    s, r = Sheet(0, W, 0, HH, 3, 3), random.Random(seed)
    for i in range(n):
        x, y, a = W / 2 + 3.6 * math.sin(i * 1.7), HH - 4 - i * (HH - 10) / n, r.uniform(.8, 2.0)
        s.ell(x, y, a + .3, None, '#f4fff4', .85)
        s.ell(x, y, a - .15, None, '#8fd8c8', .75)
        s.ell(x - a * .35, y - a * .35, a * .32, None, '#ffffff')
    return s.arr()


def keel(W=84, HH=26):
    """the rowing boat from below, one oar in the water"""
    s = Sheet(0, W, 0, HH, 3, 2)
    hull = [(4 + 66 * t, 9 + (1 if sd else 0) * 9 * math.sin(math.pi * min(1, t * 1.02 + .02)) ** .7) for sd, rng in ((0, np.linspace(0, 1, 20)), (1, np.linspace(1, 0, 20))) for t in rng]
    s.poly([(x, y + .3) for x, y in hull], INK)
    s.poly([(37 + (x - 37) * .97, 13 + (y - 13) * .86) for x, y in hull], '#7a4a38')
    for k in (.36, .62, .86):
        s.line([(6 + 62 * t, 9 + 9 * k * math.sin(math.pi * t) ** .7) for t in np.linspace(.03, .97, 20)], '#4a2c28', .45, .8)
    s.line([(8 + 60 * t, 9.2 + 8.6 * math.sin(math.pi * t) ** .7) for t in np.linspace(.05, .95, 20)], '#2c1c20', 1.5)
    s.line([(12 + 30 * t, 11 + 3 * math.sin(math.pi * t)) for t in np.linspace(.05, .9, 12)], '#c88a5c', .8, .7)
    s.line([(48, 6), (72, 20)], INK, 2.0)
    s.line([(48, 6), (72, 20)], '#d0a464', 1.2)
    s.poly([(69, 16.6), (80, 22.4), (77.4, 25.4), (67.6, 20)], INK)
    s.poly([(69.4, 17.6), (78.6, 22.6), (77, 24.4), (68.6, 19.6)], '#d8483c')
    return s.arr()


def wheel(i, n=12, W=112, HH=92):
    """the big wheel far above, whole, broken into pieces by the waves, turning; n pictures are one eighth of a turn"""
    s = Sheet(0, W, 0, HH, 2, 2)
    cols = ('#ff5a50', '#ffd050', '#5ae08a', '#58b4ff', '#ff7ac8', '#ffb040', '#7ae8e0', '#fff0c0')
    cx, cy, a0 = W / 2, HH / 2, i / n * TAU / 8
    R_ = 40.
    q = s.layer()
    for k in range(48):
        a = a0 + k * TAU / 48
        c = cols[(k // 6) % 8 if k % 6 else (k // 6 + 3) % 8] if False else ('#ffd880' if k % 6 else '#ff6a5a')
        q.ell(cx + R_ * math.cos(a), cy + R_ * math.sin(a), 1.7 if k % 6 else 3.0, None, c, .95)
        q.ell(cx + R_ * .62 * math.cos(a), cy + R_ * .62 * math.sin(a), 1.1, None, '#8ad8ff', .7)
    for k in range(8):
        a = a0 + k * TAU / 8
        for t in np.linspace(.14, .94, 9):
            q.ell(cx + R_ * t * math.cos(a), cy + R_ * t * math.sin(a), 1.15, None, '#ffc860', .85)
    q.ell(cx, cy, 5, None, '#fff2c8')
    s.put(q, 1.5, .8)
    s.put(q)
    v = np.asarray(s.im).astype(np.float32) / 255
    h, w = v.shape[:2]
    ph = i / n * TAU
    out = np.zeros_like(v)
    for y in range(h):                                                                       # broken: every row of waves pushes its strip sideways
        u = y / s.k
        dx = (2.6 * math.sin(u * 1.25 + ph) + 1.5 * math.sin(u * 2.9 - ph * 2)) * s.k
        gap = .55 + .45 * math.sin(u * 2.5 + ph) + .25
        out[y] = np.roll(v[y], int(dx), 0)
        out[y, :, 3] *= min(1., max(.12, gap))
    s.im = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), 'RGBA')
    return s.arr()


def bulbs_down(W=110, HH=34):
    """window 7 at night: a string of small bulbs, upside down in the surface"""
    s = Sheet(0, W, 0, HH, 3, 2)
    q = s.layer()
    pts = [(6 + 98 * t, 24 - 17 * math.sin(math.pi * t) + 1.2 * math.sin(t * 19)) for t in np.linspace(0, 1, 14)]
    q.line(pts, '#20405a', .6, .8)
    for i, (x, y) in enumerate(pts):
        c = ('#ffd070', '#ff8a6a', '#ffd070', '#8ae0c8')[i % 4]
        q.ell(x, y - 2, 2.1, 2.6, c)
        q.ell(x - .3, y - 2.4, .9, 1.1, '#fffbe8')
    s.put(q, 1.6, .75)
    s.put(q, .15)
    return s.arr()


def eyes(W=70, HH=12):
    """window 6 at night: two eyes, far apart"""
    s = Sheet(0, W, 0, HH, 3, 3)
    for x in (7, W - 7):
        s.ell(x, HH / 2, 4.4, 3.4, '#0a1a28', .8)
        s.ell(x, HH / 2, 3.4, 2.5, '#ffe48a')
        s.ell(x, HH / 2, .9, 2.3, '#10181c')
        s.ell(x - 1.1, HH / 2 - .9, .6, None, '#ffffff')
    return s.arr()


def lit_lamp(W=120, HH=110):
    """the lamp on the bottom burns (a hundred lamps): glass, a round of light in the water, a pool on the sand. Its foot is at (60, 94)"""
    s = Sheet(0, W, 0, HH, 3, 2)
    q = s.layer()
    for a, al in ((44, .10), (32, .13), (22, .18), (13, .30)):
        q.ell(60, 21.5, a, a * .9, '#ffd070', al)
    s.put(q, 3.2)
    q = s.layer()
    q.ell(60, 96, 40, 7.5, '#ffd880', .55)
    s.put(q, 2.2)
    q = s.layer()
    q.poly([(56.6, 28), (63.4, 28), (66.4, 14.9), (53.6, 14.9)], '#ffe9a8')
    q.ell(60, 21.5, 2.7, 4, '#fffdf0')
    q.line([(60, 28.4), (60, 14.4)], '#5a4a30', .6)
    s.put(q)
    q = s.layer()
    r = random.Random(6)
    for i in range(12):
        a, d = r.uniform(0, TAU), r.uniform(10, 32)
        _fishlet(q, 60 + d * math.cos(a), 22 + d * .7 * math.sin(a), r.uniform(4, 6), r.choice((1, -1)), 0, '#ffe8b0', '#d88a3c', None, .95)
    s.put(q)
    return s.arr()


# ------------------------------------------------------------------------------------------------------------------ the files
def _pack(cells):
    """frames side by side, one empty texel round each; returns (picture, cell, cols)"""
    h, w = cells[0].shape[0] + 2, cells[0].shape[1] + 2
    cols = max(1, min(len(cells), 2046 // w))
    rows = -(-len(cells) // cols)
    out = np.zeros((rows * h, cols * w, 4), np.float32)
    for i, c in enumerate(cells):
        y, x = i // cols * h + 1, i % cols * w + 1
        out[y:y + h - 2, x:x + w - 2] = c
    return out, [int(w), int(h)], int(cols)


def ripple_strip(c, edge, n=8, W=160, HH=54, den=2):
    """the net of light walks over the disc on the floor: n pictures that close into a ring, laid over the painted disc"""
    yy, xx = np.mgrid[0:HH * den, 0:W * den].astype(np.float32) / den
    x, y = (xx - W / 2) / 78., (yy - HH / 2) / 24.
    r_, r, cells = np.hypot(x, y), random.Random(3), []
    w = [(r.uniform(-9, 9), r.uniform(-9, 9), r.uniform(0, TAU), r.choice((-1, 1)), r.uniform(.6, 1.)) for _ in range(9)]
    mask = 1 / (1 + np.exp(np.clip((r_ - .90) * 30, -30, 30)))
    for i in range(n):
        ph = TAU * i / n
        qx, qy = x + .10 * np.sin(5 * y + ph), y + .12 * np.sin(6 * x - ph)
        a = sum(k * np.sin(p * qx + q * qy + f + m * ph) for p, q, f, m, k in w[:5])
        b = sum(k * np.sin(p * qx + q * qy + f + m * ph) for p, q, f, m, k in w[4:])
        v = np.clip(np.exp(-np.abs(a) * 3.2) * .8 + np.exp(-np.abs(b) * 3.2) * .6, 0, 1) * mask
        t = np.clip(r_, 0, 1)[..., None] ** 4
        cells.append(np.dstack([_c(c) * (1 - t) + _c(edge) * t, v * .50]).astype(np.float32))
    return cells


def pictures():
    """name -> function that paints it (a list of frames, or one picture)"""
    d = {f'sea_{h}_{l}': (lambda h=h, l=l: sea(h, l)) for h in HOURS for l in 'ab'}
    d.update(sea_school=lambda: school(), sea_minnows=lambda: school(14, 62, 40, 9, 5.4, ('#ffe0b0', '#c8703c', '#fff0d0')),
             sea_fish1=lambda: single(19, '#f0c070', '#b85a34', '#fff0d0', True), sea_fish2=lambda: single(13, '#a8d8d0', '#3a7a8a', '#f4fff0'), sea_fish3=lambda: single(21, '#c8a8d0', '#6a4a8a', '#f4e4b0', True),
             sea_gray=gray_strip, sea_gray_sleeps=lambda: gray(shut=True), sea_jelly=lambda: [jelly(i) for i in range(6)], sea_eel=eel, sea_bubbles=lambda: bubbles(), sea_bubbles2=lambda: bubbles(8, 14, 56, 5),
             sea_keel=keel, sea_wheel=lambda: [wheel(i) for i in range(12)], sea_bulbs=bulbs_down, sea_eyes=eyes, sea_lamp=lit_lamp,
             sea_ripples=lambda: ripple_strip('#fffbd0', '#ffe08a'), sea_ripples_night=lambda: ripple_strip('#c8f8f4', '#ffe0a8'))
    return d


TILE = 2046


def files(name):
    """how the picture of a layer is cut (no graphics card of an old tablet loads more than 2,048 pixels)"""
    den, (a, b) = (2, XA) if name.endswith('_a') else (3, XB)
    return [f'{name}_{i}.webp' for i in range(-(-(b - a) * den // TILE))]


def layer(name, prefix='', **gate):
    """entry of a sea layer for LAYERS"""
    far = name.endswith('_a')
    f = [prefix + q for q in files(name)]
    return dict(name=name, file='../sx_sea/' + files(name)[0], files=f, parallax=PA if far else PB, x=(XA if far else XB)[0], y=Y0, density=2 if far else 3, repeat=False, **gate)


STRIPS = dict(sea_school=12, sea_minnows=12, sea_gray=17, sea_jelly=6, sea_wheel=12)
KEEP = tuple(f for h in HOURS for l in 'ab' for f in files(f'sea_{h}_{l}')) + tuple(n + '.webp' for n in pictures() if n[4:] not in [h + '_' + l for h in HOURS for l in 'ab']) + ('sea.json',)


def paint_all(folder, names=None, say=print):
    """writes what has changed since it was painted last (the code of this file is the key); sea.json keeps the sizes"""
    from scn import out
    os.makedirs(folder, exist_ok=True)
    note = os.path.join(folder, 'sea.json')
    old = json.load(open(note)) if os.path.exists(note) else {}
    src = open(__file__.replace('.pyc', '.py')).read()
    src = src[:src.index('-- the files\n')]
    key = hashlib.md5(src.encode()).hexdigest()[:10]
    new = dict(old, key=key)
    for n, fn in pictures().items():
        if names and n not in names or old.get('key') == key and os.path.exists(os.path.join(folder, files(n)[0] if n[-2:] in ('_a', '_b') else n + '.webp')):
            continue
        v = fn()
        if isinstance(v, list):
            pic, cell, cols = _pack(v)
            new[n] = dict(cell=cell, cols=cols, frames=len(v))
            out.save(pic, os.path.join(folder, n + '.webp'))
        elif n[4:].split('_')[0] in HOURS:
            for i, f in enumerate(files(n)):
                out.save(v[:, i * TILE:(i + 1) * TILE], os.path.join(folder, f))
        else:
            new[n] = dict(size=[v.shape[1], v.shape[0]])
            out.save(v, os.path.join(folder, n + '.webp'))
        say('painted', n)
    with open(note, 'w') as fh:
        json.dump(new, fh)
    return new


# ------------------------------------------------------------------------------------------------------------------ brass and iron (needs Blender)
def _b():
    from kit import under as ul
    from scn import core, geo, shade
    return ul, core, geo, shade


def round_(g, xc, zc, prof, mat, n=88, a0=0., a1=TAU):
    """turns a profile [(radius, depth)] round a window's middle. The picture is taken from 18 degrees above: to come out round, everything is a little higher than wide"""
    from scn.core import CT
    g.sheet(lambda u, v: (lambda p, a: (xc + p[0] * math.cos(a), p[1], zc + p[0] * math.sin(a) / CT))(prof[round(v * (len(prof) - 1))], a0 + (a1 - a0) * u), n, len(prof) - 1, mat)


def wall_holes(g, us, x0, x1, z0, z1, d, mat, thick=.5, r=2.60, y=CY):
    """wall with a round hole at every x of us (screen units); r = radius of the holes in metres"""
    from scn.core import CT, X, Z
    zc, edges = Z(y, d), [x0] + [(X(a) + X(b)) / 2 for a, b in zip(us, us[1:])] + [x1]
    for u, a, b in zip(us, edges, edges[1:]):
        xc = X(u)
        an = sorted([TAU * i / 72 for i in range(72)] + [math.atan2((z - zc) * CT, x - xc) % TAU for x in (a, b) for z in (z0, z1)])
        def rim(t):
            c, s_ = math.cos(t), math.sin(t) / CT
            k = min([(b - xc) / c if c > 1e-6 else (a - xc) / c if c < -1e-6 else 1e9, (z1 - zc) / s_ if s_ > 1e-6 else (z0 - zc) / s_ if s_ < -1e-6 else 1e9])
            return xc + k * c, d, zc + k * s_
        for t, w in zip(an, an[1:] + [an[0] + TAU]):
            if w - t > 1e-5:
                g.poly([(xc + r * math.cos(t), d, zc + r * math.sin(t) / CT), rim(t), rim(w), (xc + r * math.cos(w), d, zc + r * math.sin(w) / CT)], mat)


def window(g, u, d, n=0, bolts=12, brass=None, lit=None, y=CY):
    """brass ring of a window (its hole has 140 units), twelve bolts, the iron sleeve through the wall. lit = a glowing material for the sleeve when the sea shines in"""
    ul, core, geo, sh = _b()
    X, Z, CT = core.X, core.Z, core.CT
    xc, zc = X(u), Z(y, d)
    m = brass or ul.gold(.05, '#a8803c')
    round_(g, xc, zc, [(2.50, d + .55), (2.50, d + .02)], lit or sh.paint('#4a4a44', .5, .5, .6, under='#8a5a3a'))
    round_(g, xc, zc, [(2.50, d + .02), (2.49, d - .10), (2.53, d - .17), (2.585, d - .15), (2.60, d - .10), (2.66, d - .10), (2.70, d - .07), (2.71, d + .01)], m)
    for i in range(bolts):
        a = TAU * (i + .5) / 12 if i < 12 else TAU * (.5 + 9.45) / 12                          # one was left over
        x, z = xc + 2.635 * math.cos(a), zc + 2.635 * math.sin(a) / CT
        g.lathe([(.062, 0), (.060, -.035), (.036, -.055), (0, -.06)], x, d - .095, z, m, 6, 'y')


def shine_(g, u, d, y=CY, a=.20):
    """eight thin highlights on the glass"""
    ul, core, geo, sh = _b()
    s = sh.Sh('glass shine')
    e, t, m = s.n('ShaderNodeEmission', {'Color': core.lin('#dff4ec'), 'Strength': 1.}), s.n('ShaderNodeBsdfTransparent'), s.n('ShaderNodeMixShader', {0: a})
    s.t.links.new(t.outputs[0], m.inputs[1])
    s.t.links.new(e.outputs[0], m.inputs[2])
    s.t.links.new(m.outputs[0], s.out.inputs[0])
    s.m.cycles.emission_sampling = 'NONE'
    for r, w, p, q in ((2.36, .035, 2.05, 2.85), (2.27, .018, 2.2, 2.6), (2.36, .03, 5.3, 5.8), (2.25, .014, 5.4, 5.6), (2.40, .016, .5, .9), (2.40, .014, 3.6, 4.1), (1.95, .05, 2.25, 2.45), (2.05, .02, 2.1, 2.55)):
        round_(g, core.X(u), core.Z(y, d), [(r, d + .06), (r + w, d + .06)], s.m, 24, p, q)


def shutter(g, u, d, n=1, bent=False, y=CY, r=2.62):
    """five slats of gray iron that hang from the ring's top like an eyelid; bent: the lowest one stands off by a hand"""
    ul, core, geo, sh = _b()
    X, Z, CT = core.X, core.Z, core.CT
    xc, zc, H = X(u), Z(y, d), r / CT
    r_ = random.Random(n * 31)
    dk, st = sh.paint('#39434a', .5, .6, .7, under='#7a4a34'), sh.steel()
    for i in range(5):
        m = sh.paint(core.shade(('#66737a', '#6c787c', '#626f78', '#6a767a', '#64727a')[i], r_.uniform(-.03, .03)), .5, .38, .75, under='#9a5a38')
        t0, t1 = H - 2 * H * (i + 1) / 5, H - 2 * H * i / 5
        turn, lift = (-.055, .115) if bent and i == 4 else (0., 0.)
        half = lambda z: math.sqrt(max(0., 1 - (z / H) ** 2)) * r
        zs = [t0 + (t1 - t0) * k / 6 for k in range(7)]
        px = -half(t1) * .8
        def P(x, z, y_):
            a, b = x - px, z - t1
            return xc + px + a * math.cos(turn) - b * math.sin(turn), y_, zc + t1 + a * math.sin(-turn) + b * math.cos(turn) + lift * max(0., (t1 - z) / (t1 - t0)) + lift * .4
        bow = lambda k: d - .02 - .13 * (1 - k) ** 1.5 - (.10 if bent and i == 4 else 0.)       # every slat leans out at its foot
        for a, b in zip(zs, zs[1:]):
            ka, kb = (a - t0) / (t1 - t0), (b - t0) / (t1 - t0)
            g.poly([P(-half(a), a, bow(ka)), P(half(a), a, bow(ka)), P(half(b), b, bow(kb)), P(-half(b), b, bow(kb))], m, True)
        if i < 4:
            w = half(t0)
            for zz, h, dd, mm in ((t0, .05, .035, m), (t0 - .035, .035, .02, dk)):               # rolled lower edge and the shadow gap
                p = [P(-w, zz, bow(0) - dd), P(w, zz, bow(0) - dd), P(w, zz + h, bow(0) - dd), P(-w, zz + h, bow(0) - dd)]
                g.poly(p, mm)
                g.poly([p[3], p[2], P(w, zz + h, bow(0) + .02), P(-w, zz + h, bow(0) + .02)], mm)
            k = 9 if i in (1, 2) else 7
            for j in range(k):
                a = -w * .9 + 1.8 * w * j / (k - 1)
                g.lathe([(.030, 0), (.022, -.02), (0, -.026)], xc + a, bow(.1) - .012, zc + t0 + .13, m, 7, 'y')
        for q in (-.55, .55):                                                                   # two straps they hang on
            w = half((t0 + t1) / 2)
            if abs(q * r) < w - .15 and not (bent and i == 4):
                g.box(xc + q * r - .045, xc + q * r + .045, bow(.5) - .05, bow(.5) - .02, zc + t0 + .06, zc + t1 - .04, dk)
    return (lambda yy, out=.17: (d - out, Z(yy, d - out)))
