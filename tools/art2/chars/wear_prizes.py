"""Hats that Nico can win, find or be given (hats.py makes a picture of each). Units: head radius; the hat sits on the line of T, y = 0 its lower edge."""
import math

import wear
from draw import GOLD, Mat, catmull, cloth, ellipse_pts, ribbon

from rig import add
from raster import rot

PRIZE_HATS = {}
SIDE = {'left': False, 'written': False}      # a hat with something written on it gets a second picture for whoever looks to the left (hats.py)
ROOM = {'p_feathers': (2.5, 5.6, 2.0), 'p_towel': (2.5, 3.6, 3.6), 'p_towel_neck': (2.5, 3.6, 3.6)}       # see hats.py


def on_head(f, cx, cy, k=1.0, ang=0.0):
    a = math.radians(ang)
    return lambda pts: [f.H(add((cx, cy), rot((x * k, y * k), a))) for x, y in pts]


def arc(x0, y0, x1, y1, sag, n=9):
    return [(x0 + (x1 - x0) * i / (n - 1.0), y0 + (y1 - y0) * i / (n - 1.0) + sag * math.sin(math.pi * i / (n - 1.0))) for i in range(n)]


def written(x0, x1):
    """The x of a letter between x0 and x1. The game turns the picture of a man who looks to the left; there the letters stand the wrong
    way round in it, so that they can be read on his head."""
    SIDE['written'] = True
    return (lambda x: x0 + x1 - x) if SIDE['left'] else (lambda x: x)


def prize(name, col, kind=None):
    """Registers the function below as the hat `name` in this colour."""
    def reg(fn):
        wear.HATS[kind or 'p_' + name] = fn
        PRIZE_HATS[name] = (kind or 'p_' + name, col)
        return fn
    return reg


@prize('cone', '#f2672a')
def cone(f, mat):
    """A traffic cone. It was a long night."""
    T, R = on_head(f, -0.02, -0.50, 1.0, -4.0), f.R
    g = f.cv.group()
    body = [(-0.86, -0.06), (-0.20, -2.20), (0.0, -2.30), (0.20, -2.20), (0.86, -0.06)]
    g.fill(g.mask(polys=[T(body + arc(0.86, -0.06, -0.86, -0.06, 0.14))]), mat, shade=0.30 * R, hi=0.16 * R)
    white = Mat((246, 244, 238), (190, 194, 206), (255, 255, 255))
    for lo, hi in ((-0.62, -1.02), (-1.36, -1.70)):
        w = lambda y: 0.86 + (0.20 - 0.86) * (-0.06 - y) / 2.14
        g.fill(g.mask(polys=[T(arc(-w(lo), lo, w(lo), lo, 0.12) + arc(w(hi), hi, -w(hi), hi, 0.10))]) * (g.img_a > 0.5), white, shade=0.30 * R, hi=0.0)
    g.commit()
    g = f.cv.group()
    foot = catmull([(-1.34, -0.10), (-0.6, -0.20), (0.6, -0.20), (1.36, -0.12), (1.40, 0.06), (0.6, 0.22), (-0.6, 0.22), (-1.38, 0.08)], True, 4)
    ring = g.mask(polys=[T(foot)]) * (1 - g.mask(polys=[T(ellipse_pts(0.0, -0.16, 0.88, 0.14, 0, 24))]))
    g.fill(ring, mat.darker(0.12), shade=0.08 * R, hi=0.06 * R)
    g.commit()


@prize('propeller', '#3f8fd8')
def propeller(f, mat):
    """The beanie with a propeller: four colours, and it does nothing at all."""
    T, R = on_head(f, -0.04, -0.46, 1.0, -5.0), f.R
    g = f.cv.group(line_tx=0.8)
    g.line(T([(0.02, -0.84), (0.02, -1.14)]), 1.6, (110, 104, 120), clip_to_group=False)
    for sg, c in ((-1, '#e2453a'), (1, '#f4c430')):
        blade = catmull([(0.02, -1.16), (0.02 + sg * 0.45, -1.36), (0.02 + sg * 0.98, -1.26), (0.02 + sg * 0.90, -1.06), (0.02 + sg * 0.4, -1.06)], True, 4)
        g.fill(g.mask(polys=[T(blade)]), cloth(c), shade=0.08 * R, hi=0.06 * R)
    g.fill(g.mask(polys=[T(ellipse_pts(0.02, -1.18, 0.11, 0.11, 0, 12))]), GOLD, shade=0.03 * R, hi=0.03 * R)
    g.commit()
    g = f.cv.group()
    dome = catmull([(-1.06, 0.02), (-1.06, -0.40), (-0.70, -0.80), (0.0, -0.94), (0.72, -0.80), (1.06, -0.42), (1.04, 0.0)], True, 6)
    m = g.fill(g.mask(polys=[T(dome)]), mat, shade=0.24 * R, hi=0.12 * R)
    for lo, hi, c in ((-0.62, -0.16, '#e2453a'), (0.42, 0.86, '#f4c430')):
        g.fill(g.mask(polys=[T([(0.0, -0.96), (lo * 1.1, -0.50), (lo * 1.36, 0.10), (hi * 1.36, 0.10), (hi * 1.1, -0.50)])]) * (m > 0.5), cloth(c),
               shade=0.20 * R, hi=0.08 * R)
    g.commit()
    g = f.cv.group()
    rim = arc(-1.10, -0.10, 1.08, -0.14, 0.12) + arc(1.10, 0.10, -1.12, 0.12, 0.12)
    g.fill(g.mask(polys=[T(rim)]), cloth('#35a86b'), shade=0.07 * R, hi=0.05 * R)
    g.commit()


@prize('crown', '#f0bd3a')
def crown(f, mat):
    """Cardboard, gold paint, five points, one of them bent."""
    T, R = on_head(f, 0.02, -0.52, 1.0, -8.0), f.R
    g = f.cv.group()
    pts = [(-1.02, 0.0), (-1.18, -0.98), (-0.72, -0.50), (-0.56, -1.22), (-0.16, -0.56), (0.10, -1.30), (0.36, -0.56), (0.78, -1.10), (0.80, -0.50),
           (1.10, -0.78), (1.02, -0.04)]
    g.fill(g.mask(polys=[T(pts + arc(1.02, -0.04, -1.02, 0.0, 0.13))]), mat, shade=0.16 * R, hi=0.12 * R)
    g.line(T(arc(-1.03, -0.14, 1.04, -0.18, 0.13)), 1.0, mat.shadow)
    for x, y, c in ((-0.62, -0.10, '#e2453a'), (0.02, -0.03, '#3f8fd8'), (0.64, -0.10, '#35a86b')):
        g.fill(g.mask(polys=[T(ellipse_pts(x, y - 0.12, 0.13, 0.15, 0, 14))]), cloth(c), shade=0.04 * R, hi=0.05 * R)
    g.commit()


@prize('tophat', '#3a3350')
def tophat(f, mat):
    """The top hat of the Big Top: tall, a red band, slightly dented by its last owner."""
    T, R = on_head(f, -0.02, -0.52, 1.0, -7.0), f.R
    g = f.cv.group()
    body = catmull([(-0.86, 0.0), (-0.84, -0.7), (-1.00, -1.66), (-0.94, -1.76)], False, 4) + arc(-0.94, -1.76, 0.98, -1.80, -0.10) + \
        catmull([(1.02, -1.70), (0.86, -0.7), (0.88, 0.0)], False, 4)
    g.fill(g.mask(polys=[T(body + arc(0.88, 0.0, -0.86, 0.0, 0.14))]), mat, shade=0.30 * R, hi=0.10 * R)
    g.line(T([(-0.52, -1.52), (-0.46, -0.66)]), 2.0, mat.light, 0.9)
    g.fill(g.mask(polys=[T(arc(-0.90, -0.04, 0.92, -0.08, 0.14) + arc(0.92, -0.42, -0.90, -0.38, 0.14))]) * (g.img_a > 0.5), cloth('#d8323c'), shade=0.10 * R, hi=0.05 * R)
    g.commit()
    g = f.cv.group()
    brim = catmull([(-1.50, -0.24), (-1.20, 0.0), (-0.4, 0.14), (0.5, 0.12), (1.22, -0.06), (1.54, -0.32), (1.56, -0.16), (1.24, 0.10), (0.5, 0.28),
                    (-0.4, 0.28), (-1.24, 0.14), (-1.54, -0.10)], True, 4)
    g.fill(g.mask(polys=[T(brim)]), mat, shade=0.07 * R, hi=0.06 * R)
    g.commit()


# ---------------------------------------------------------------- Harold's counter, the Big Top, the Sea Extension

WHITE = Mat((244, 243, 240), (186, 192, 210), (255, 255, 255))
CREAM = Mat((250, 236, 200), (206, 176, 136), (255, 250, 232))
STRAW = Mat((240, 208, 122), (196, 148, 70), (255, 236, 172))
DARK = (44, 32, 46)


def put(f, g, T, pts, mat, sh=0.12, hi=0.06, within=None):
    """One shape (or several) in the light of the figures; sh and hi in head radii. `within`: a mask it stays inside."""
    polys = pts if isinstance(pts[0][0], (tuple, list)) else [pts]
    m = g.mask(polys=[T(q) for q in polys])
    return g.fill(m if within is None else m * (within > 0.5), mat, shade=sh * f.R, hi=hi * f.R)


def smooth(pts, n=4):
    return catmull(pts, True, n)


def ell(x, y, rx, ry=None, ang=0.0, n=24):
    return ellipse_pts(x, y, rx, rx if ry is None else ry, math.radians(ang), n)


def band(w0, y0, w1, y1, sag, x=0.0):
    """A strip round something round: half as wide as w0 at its lower edge y0, w1 at its upper edge y1."""
    return arc(x - w0, y0, x + w0, y0, sag, 13) + arc(x + w1, y1, x - w1, y1, sag, 13)


@prize('colander', '#f1f2f3')
def colander(f, mat):
    """White enamel with a blue rim. Three thoughts have got out."""
    T, R = on_head(f, -0.03, -0.46, 1.0, -5.0), f.R
    mat = WHITE
    blue = cloth('#2f62c0')
    g = f.cv.group()
    for sg in (-1, 1):
        loop = smooth([(sg * 1.10, -0.40), (sg * 1.52, -0.50), (sg * 1.74, -0.26), (sg * 1.58, 0.02), (sg * 1.12, 0.02)])
        hole = smooth([(sg * 1.20, -0.25), (sg * 1.44, -0.31), (sg * 1.54, -0.21), (sg * 1.44, -0.12), (sg * 1.20, -0.12)])
        g.fill(g.mask(polys=[T(loop)]) * (1 - g.mask(polys=[T(hole)])), blue, shade=0.07 * R, hi=0.05 * R)
    g.commit()
    g = f.cv.group()
    dome = catmull([(-1.24, 0.0), (-1.18, -0.56), (-0.86, -1.02), (-0.36, -1.25), (0.36, -1.25), (0.88, -1.02), (1.20, -0.56), (1.24, 0.0)], False, 5)
    m = put(f, g, T, dome + arc(1.24, 0.0, -1.24, 0.0, 0.14), mat, 0.26, 0.10)
    for y, xs, sag in ((-0.98, (-0.42, 0.0, 0.42), 0.02), (-0.66, (-0.82, -0.42, 0.0, 0.42, 0.82), 0.06), (-0.34, (-1.0, -0.62, -0.21, 0.21, 0.62, 1.0), 0.10)):
        for x in xs:
            g.fill(g.mask(polys=[T(ell(x, y + sag * (1 - x * x), 0.085 * (1 - 0.25 * x * x), 0.095, 0, 12))]), Mat(DARK), flat=True)
    g.commit()
    g = f.cv.group()
    put(f, g, T, band(1.30, 0.08, 1.30, -0.14, 0.14), blue, 0.07, 0.05)
    g.commit()
    g = f.cv.group(line_tx=0.6)
    for x, y, tufts in ((-0.42, -0.98, ((-0.52, -0.44), (-0.22, -0.60))), (0.0, -0.96, ((-0.10, -0.62), (0.20, -0.74), (0.34, -0.46))), (0.42, -0.98, ((0.34, -0.62), (0.62, -0.36)))):
        for dx, dy in tufts:
            put(f, g, T, ribbon(catmull([(x, y), (x + dx * 0.25, y + dy * 0.6), (x + dx, y + dy)], False, 4), [0.085, 0.085, 0.08, 0.075, 0.07, 0.06, 0.05, 0.035, 0.015]),
                Mat((62, 46, 58)), 0.0, 0.0)
    g.commit()


@prize('paper', '#f6f4ee')
def paper(f, mat):
    """The folded cap of the man behind the soda counter."""
    T, R = on_head(f, 0.0, -0.46, 1.0, -6.0), f.R
    mat, red = WHITE, cloth('#d8303a')
    g = f.cv.group()
    put(f, g, T, [(-1.12, -0.60), (-0.86, -1.14), (0.0, -1.30), (0.92, -1.16), (1.20, -0.60)], mat.darker(0.04), 0.10, 0.06)
    g.line(T([(-0.80, -1.02), (0.02, -1.16), (0.86, -1.04)]), 0.9, mat.shadow)
    g.commit()
    g = f.cv.group()
    side = [(-1.16, 0.02), (-1.38, -0.92)] + arc(-1.38, -0.92, 1.44, -0.94, 0.24) + [(1.20, 0.0)] + arc(1.20, 0.0, -1.16, 0.02, 0.15)
    m = put(f, g, T, side, mat, 0.22, 0.08)
    put(f, g, T, band(1.40, -0.09, 1.42, -0.27, 0.15), red, 0.0, 0.0, m)
    g.line(T([(-0.86, 0.06), (-0.98, -0.80)]), 0.8, mat.shadow)
    # the spoon
    put(f, g, T, smooth([(0.66, -0.68), (0.88, -0.75), (1.06, -0.66), (0.98, -0.50), (0.76, -0.48)]), red, 0.0, 0.0)
    g.line(T([(0.06, -0.36), (0.74, -0.58)]), 1.9, red.base)
    g.commit()


@prize('popcorn', '#f6f4ee')
def popcorn(f, mat):
    """An empty bucket, upside down. Two kernels did not want to leave."""
    T, R = on_head(f, -0.03, -0.38, 1.0, -7.0), f.R
    mat, red = WHITE, cloth('#dc2f36')
    g = f.cv.group()
    w = lambda y: 1.34 - 0.40 * (-y / 1.95)
    m = put(f, g, T, [(-w(0), 0.0), (-w(-1.95), -1.95)] + arc(-w(-1.95), -1.95, w(-1.95), -1.95, -0.10) + arc(w(0), 0.0, -w(0), 0.0, 0.16), mat, 0.26, 0.10)
    for a, b in ((-0.90, -0.62), (-0.26, 0.10), (0.44, 0.72), (0.93, 1.1)):
        stripe = [(a * w(0.3), 0.3), (a * w(-2.2), -2.2), (b * w(-2.2), -2.2), (b * w(0.3), 0.3)]
        k = m * g.mask(polys=[T(stripe)])
        shaded = g.img_col.mean(axis=2) < 0.85
        g.fill(k, red, flat=True)
        g.shade_region(k * shaded, red.shadow)
    g.line(T(arc(-w(-1.80), -1.80, w(-1.80), -1.80, 0.05)), 0.9, (150, 60, 80), 0.8)
    g.commit()
    g = f.cv.group()
    put(f, g, T, band(1.42, 0.08, 1.40, -0.12, 0.17), mat, 0.07, 0.05)
    g.commit()
    for x, y, k in ((0.80, -0.03, 1.0), (-1.16, -0.05, 0.86)):
        g = f.cv.group()
        put(f, g, T, [ell(x - 0.17 * k, y - 0.04, 0.17 * k), ell(x + 0.14 * k, y - 0.14 * k, 0.19 * k), ell(x + 0.10 * k, y + 0.12 * k, 0.17 * k), ell(x - 0.06, y - 0.2 * k, 0.15 * k)],
            Mat((255, 238, 176), (230, 178, 84), (255, 252, 228)), 0.09, 0.05)
        g.dot(*T([(x + 0.02, y)])[0], 0.055 * R, (196, 128, 44))
        g.commit()


@prize('bobble', '#f0801e')
def bobble(f, mat):
    """Knitted by Mrs. Alvarez. The heel is still there."""
    T, R = on_head(f, -0.05, -0.44, 1.0, -7.0), f.R
    g = f.cv.group()
    pom = [(0.10 + (0.58 if i % 2 else 0.50) * math.cos(i * math.pi / 11), -1.42 + (0.55 if i % 2 else 0.47) * math.sin(i * math.pi / 11)) for i in range(22)]
    put(f, g, T, pom, CREAM, 0.20, 0.12)
    for a in (0.3, 1.3, 2.2, 3.4, 4.3, 5.3):
        g.line(T([(0.10 + 0.14 * math.cos(a), -1.42 + 0.14 * math.sin(a)), (0.10 + 0.34 * math.cos(a + 0.3), -1.42 + 0.34 * math.sin(a + 0.3))]), 0.9, CREAM.shadow)
    g.commit()
    g = f.cv.group()
    dome = catmull([(-1.10, 0.02), (-1.20, -0.44), (-1.02, -0.88), (-0.46, -1.10), (0.24, -1.12), (0.82, -0.84), (1.08, -0.40), (1.08, 0.0)], True, 5)
    m = put(f, g, T, dome, mat, 0.24, 0.12)
    put(f, g, T, smooth([(-1.4, -0.36), (-1.02, -0.50), (-0.70, -0.76), (-0.72, -1.2), (-1.3, -1.2)]), mat.darker(0.18), 0.0, 0.0, m)
    put(f, g, T, band(1.3, -0.40, 1.3, -0.66, 0.12), CREAM, 0.20, 0.0, m)
    for x in (-0.62, -0.20, 0.22, 0.64):
        g.line(T([(x * 1.1, -0.32), (x, -0.74), (x * 0.7, -1.06)]), 0.7, mat.shadow, 0.55)
    g.commit()
    g = f.cv.group()
    m = put(f, g, T, smooth(arc(-1.20, -0.32, 1.16, -0.34, 0.12, 7) + arc(1.18, 0.02, -1.20, 0.06, 0.14, 7), 3), mat, 0.12, 0.08)
    for i in range(9):
        x = -0.88 + i * 0.22
        g.line(T([(x, -0.36 + 0.12 * (1 - x * x)), (x, 0.06 + 0.12 * (1 - x * x))]), 0.9, mat.shadow, 0.8)
    g.commit()


@prize('boater', '#f0d07a')
def boater(f, mat):
    """Flat straw, a red band, and one straw that wants to go home."""
    T, R = on_head(f, -0.02, -0.50, 1.0, -4.0), f.R
    mat, red = STRAW, cloth('#cc2b35')
    g = f.cv.group()
    put(f, g, T, ell(0.0, 0.0, 1.62, 0.24, 0, 36), mat, 0.08, 0.05)
    g.line(T(ellipse_pts(0.0, -0.01, 1.42, 0.17, 0, 24, 0.1, math.pi - 0.1)), 0.8, mat.shadow, 0.9)
    g.commit()
    g = f.cv.group()
    crown_ = [(-0.98, 0.0), (-0.94, -0.86)] + arc(-0.94, -0.86, 0.94, -0.86, -0.15, 13) + [(0.98, 0.0)] + arc(0.98, 0.0, -0.98, 0.0, 0.14, 13)
    m = put(f, g, T, crown_, mat, 0.20, 0.10)
    g.line(T(arc(-0.93, -0.84, 0.93, -0.84, 0.13, 13)), 0.9, mat.shadow)
    for x in (-0.56, 0.0, 0.56):
        g.line(T([(x - 0.08, -0.62), (x + 0.08, -0.52)]), 0.8, mat.shadow, 0.8)
    m2 = put(f, g, T, band(1.0, -0.02, 1.0, -0.42, 0.13), red, 0.20, 0.0, m)
    put(f, g, T, [(-0.74, -0.42), (-0.42, -0.36), (-0.42, 0.10), (-0.74, 0.06)], red.darker(0.12), 0.0, 0.05, m)
    g.commit()
    g = f.cv.group(line_tx=0.6)
    put(f, g, T, ribbon([(1.24, -0.06), (1.46, -0.36), (1.54, -0.62), (1.80, -0.70)], [0.055, 0.05, 0.05, 0.04]), mat, 0.0, 0.0)
    g.commit()


@prize('miner', '#f2bf22')
def miner(f, mat):
    """The lamp works. It is not on the list."""
    T, R = on_head(f, -0.02, -0.48, 1.0, -5.0), f.R
    g = f.cv.group()
    dome = catmull([(-1.14, 0.04), (-1.12, -0.52), (-0.74, -1.00), (0.0, -1.18), (0.72, -1.00), (1.10, -0.52), (1.12, 0.0)], False, 5)
    m = put(f, g, T, dome + arc(1.12, 0.0, -1.14, 0.04, 0.12), mat, 0.26, 0.12)
    put(f, g, T, [(-0.30, -1.3), (0.02, -1.3), (0.00, 0.2), (-0.38, 0.2)], Mat(mat.light), 0.0, 0.0, m)
    for a, b in (((-0.86, -0.36), (-0.60, -0.62)), ((-0.72, -0.28), (-0.56, -0.44)), ((0.16, -0.88), (0.38, -0.72))):
        g.line(T([a, b]), 1.0, (128, 92, 60))
    g.commit()
    g = f.cv.group()
    put(f, g, T, smooth([(-1.32, -0.12), (-0.6, 0.02), (0.6, 0.0), (1.24, -0.14), (1.58, -0.08), (1.50, 0.10), (0.6, 0.20), (-0.6, 0.20), (-1.34, 0.06)]), mat.darker(0.08), 0.07, 0.06)
    g.commit()
    g = f.cv.group()
    put(f, g, T, smooth([(0.56, -0.84), (0.92, -0.98), (1.18, -0.92), (1.22, -0.30), (0.94, -0.22), (0.62, -0.32)]), Mat((104, 104, 120)), 0.10, 0.08)
    put(f, g, T, ell(1.18, -0.61, 0.32, 0.46, -5), Mat((104, 104, 120)), 0.08, 0.05)
    g.commit()
    g = f.cv.group(line_tx=0.6)
    put(f, g, T, ell(1.24, -0.61, 0.25, 0.38, -5), Mat((255, 226, 110), (255, 200, 70), (255, 255, 246)), 0.08, 0.10)
    star = [(1.30 + (0.56 if i % 2 == 0 else 0.13) * math.cos(i * math.pi / 4), -0.62 + (0.62 if i % 2 == 0 else 0.13) * math.sin(i * math.pi / 4)) for i in range(8)]
    put(f, g, T, star, Mat((255, 255, 236)), 0.0, 0.0)
    g.commit()


@prize('motorman', '#2c3a66')
def motorman(f, mat):
    """Otis's cap. It has to sit straight."""
    T, R = on_head(f, 0.02, -0.48, 1.0, -2.0), f.R
    g = f.cv.group()
    top = smooth([(-1.12, -0.44), (-1.46, -0.90), (-1.30, -1.14), (-0.3, -1.28), (0.8, -1.42), (1.38, -1.32), (1.44, -1.06), (1.10, -0.42)])
    put(f, g, T, top, mat, 0.20, 0.10)
    g.line(T([(-1.36, -0.92), (-0.3, -1.02), (0.8, -1.12), (1.38, -1.12)]), 0.9, mat.light, 0.8)
    g.commit()
    g = f.cv.group()
    put(f, g, T, band(1.12, 0.02, 1.16, -0.56, 0.12), mat.darker(0.12), 0.18, 0.06)
    g.line(T(arc(-1.13, -0.08, 1.13, -0.10, 0.12)), 1.3, GOLD.base)
    g.commit()
    g = f.cv.group()
    pat = Mat((38, 34, 48), (22, 18, 30), (120, 124, 150))
    put(f, g, T, smooth([(0.10, 0.02), (0.66, -0.06), (1.14, -0.10), (1.60, 0.10), (1.66, 0.24), (1.20, 0.20), (0.60, 0.20), (0.16, 0.18)]), pat, 0.05, 0.07)
    g.commit()
    g = f.cv.group(line_tx=0.8)
    four = [[(0.70, -1.16), (0.90, -1.16), (0.90, -0.24), (0.70, -0.24)], [(0.24, -0.62), (1.08, -0.62), (1.08, -0.44), (0.24, -0.44)],
            [(0.70, -1.16), (0.86, -1.10), (0.46, -0.56), (0.24, -0.46), (0.24, -0.62)]]
    X = written(0.24, 1.08)
    four = [[(X(x), y) for x, y in q] for q in four]
    put(f, g, T, four, Mat((252, 208, 86), (214, 152, 48), (255, 244, 180)), 0.05, 0.05)
    g.commit()


@prize('lampshade', '#dca22c')
def lampshade(f, mat):
    """Number 101. Somebody left it on."""
    T, R = on_head(f, -0.03, -0.44, 1.0, -11.0), f.R
    warm = Mat((255, 222, 116))
    trim = Mat((150, 74, 40))
    g = f.cv.group()                    # the fringe
    gold = Mat((250, 206, 98), (206, 146, 52), (255, 236, 160))
    n = 13
    zig = []
    for i in range(n):
        x0, d = 1.40 - 2.80 * i / n, 2.80 / n
        for q, y in ((0.0, 0.10), (0.18, 0.27), (0.5, 0.32), (0.82, 0.27)):
            x = x0 - d * q
            zig.append((x, y + 0.17 * (1 - (x / 1.4) ** 2)))
    put(f, g, T, arc(-1.40, -0.10, 1.40, -0.10, 0.17) + zig + [(-1.40, 0.10)], gold, 0.06, 0.04)
    for i in range(1, n):
        x = -1.40 + 2.80 * i / n
        y = 0.17 * (1 - (x / 1.4) ** 2)
        g.line(T([(x, y), (x, y + 0.20)]), 0.7, (150, 84, 36))
    g.commit()
    g = f.cv.group()
    lo, hi = 1.42, 0.70
    m = put(f, g, T, [(-lo, 0.0)] + catmull([(-lo, 0.0), (-1.02, -0.66), (-hi, -1.56)], False, 5) + arc(-hi, -1.56, hi, -1.56, -0.09)
            + catmull([(hi, -1.56), (1.02, -0.66), (lo, 0.0)], False, 5) + arc(lo, 0.0, -lo, 0.0, 0.17), mat, 0.24, 0.10)
    put(f, g, T, band(1.6, 0.05, 1.6, -0.46, 0.20), Mat((252, 204, 84)), 0.0, 0.0, m)
    put(f, g, T, ell(0.16, 0.0, 1.02, 0.76, 0, 28), warm, 0.0, 0.0, m)
    put(f, g, T, ell(0.16, 0.0, 0.58, 0.50, 0, 28), Mat((255, 244, 186)), 0.0, 0.0, m)
    for i in range(1, 9):
        u = -1 + 2 * i / 9.0
        g.line(T([(u * lo, 0.17 * (1 - u * u)), (u * 1.02, -0.66), (u * hi, -1.6)]), 0.9, (178, 112, 34), 0.75)
    g.commit()
    g = f.cv.group()
    put(f, g, T, [band(lo + 0.03, 0.05, lo, -0.10, 0.17), band(hi + 0.04, -1.48, hi + 0.02, -1.62, 0.04)], trim, 0.05, 0.05)
    g.commit()


@prize('walrus', '#8c93a4')
def walrus(f, mat):
    """Finally."""
    mat = Mat((120, 128, 150), (78, 82, 110), (166, 174, 194))
    T, R = on_head(f, -0.02, -0.42, 1.0, -4.0), f.R
    g = f.cv.group()
    dome = smooth([(-1.24, 0.06), (-1.36, -0.50), (-1.08, -1.14), (-0.40, -1.52), (0.36, -1.52), (0.98, -1.16), (1.24, -0.56), (1.18, 0.02), (0.0, 0.16)])
    m = put(f, g, T, dome, mat, 0.30, 0.14)
    g.line(T([(-0.94, 0.06), (-1.02, -0.50), (-0.80, -1.04), (-0.44, -1.34)]), 0.8, mat.shadow, 0.9)
    for y in (-1.38, -1.26):
        g.line(T(arc(0.16, y, 0.72, y + 0.05, -0.08, 5)), 0.9, mat.shadow, 0.9)
    g.commit()
    ivory = Mat((252, 246, 224), (208, 188, 150), (255, 255, 250))
    g = f.cv.group()
    for x in (0.18, 0.86):
        put(f, g, T, smooth([(x - 0.21, -0.30), (x + 0.21, -0.30), (x + 0.19, 0.22), (x + 0.03, 0.72), (x - 0.16, 0.22)]), ivory, 0.08, 0.05)
    g.commit()
    g = f.cv.group()
    snout = Mat((236, 224, 212), (184, 168, 170), (255, 250, 242))
    put(f, g, T, [ell(0.08, -0.32, 0.54, 0.40, 6), ell(0.94, -0.34, 0.50, 0.40, -6)], snout, 0.12, 0.08)
    g.line(T([(0.53, -0.52), (0.53, -0.06)]), 1.0, snout.shadow)
    for x, y in ((-0.06, -0.34), (0.12, -0.22), (0.86, -0.22), (1.06, -0.34)):
        g.dot(*T([(x, y)])[0], 0.045 * R, (96, 88, 104))
    g.commit()
    g = f.cv.group(line_tx=0.7)
    put(f, g, T, ell(0.52, -0.68, 0.30, 0.20), Mat((122, 70, 48), (84, 44, 36), (190, 130, 100)), 0.07, 0.06)
    for x in (0.02, 1.00):
        put(f, g, T, ell(x, -1.02, 0.15, 0.18), Mat((36, 28, 40)), 0.0, 0.0)
        g.dot(*T([(x + 0.04, -1.07)])[0], 0.045 * R, (255, 255, 255))
    for a, b in (((-0.40, -0.40), (-0.84, -0.54)), ((-0.42, -0.26), (-0.88, -0.24)), ((1.34, -0.42), (1.72, -0.62)), ((1.36, -0.28), (1.76, -0.30))):
        g.line(T([a, b]), 1.1, (245, 242, 236), clip_to_group=False)
    g.commit()


@prize('chef', '#f7f5f0')
def chef(f, mat):
    """Tall and puffed; his thumb was in the sauce."""
    T, R = on_head(f, -0.02, -0.46, 1.0, -5.0), f.R
    mat = WHITE
    g = f.cv.group()
    puff = smooth([(-1.10, -0.30), (-1.62, -0.20), (-1.78, -0.78), (-1.52, -1.18), (-1.72, -1.72), (-1.38, -2.26), (-0.82, -2.30), (-0.36, -2.68), (0.32, -2.66),
                   (0.70, -2.32), (1.24, -2.24), (1.52, -1.70), (1.26, -1.24), (1.14, -0.60), (0.90, -0.26)], 5)
    put(f, g, T, puff, mat, 0.30, 0.12)
    for q in ([(-0.72, -0.50), (-0.92, -1.10), (-0.84, -1.62)], [(-0.18, -0.50), (-0.24, -1.20), (-0.10, -1.92)], [(0.36, -0.50), (0.48, -1.10), (0.44, -1.56)],
              [(-1.52, -1.18), (-1.24, -1.24)], [(0.70, -2.32), (0.58, -2.10)], [(-0.82, -2.30), (-0.70, -2.06)]):
        g.line(T(catmull(q, False, 5)), 1.0, mat.shadow)
    g.commit()
    g = f.cv.group()
    put(f, g, T, band(1.12, 0.04, 1.16, -0.52, 0.14), mat, 0.22, 0.08)
    g.commit()
    g = f.cv.group(line_tx=0.0)
    sauce = (142, 66, 34)
    put(f, g, T, ell(0.62, -1.02, 0.25, 0.33, 18), Mat(sauce), 0.0, 0.0)
    for r in (0.09, 0.17):
        g.line(T([(0.62 + r * math.cos(t), -0.98 + 1.4 * r * math.sin(t)) for t in [math.pi * (1.0 + i / 7.0) for i in range(8)]]), 0.8, (226, 160, 116))
    g.commit()


@prize('rain', '#f6c81e')
def rain(f, mat):
    """Oilskin, straight from the boat, still wet."""
    T, R = on_head(f, -0.04, -0.46, 1.0, -5.0), f.R
    g = f.cv.group()
    dome = catmull([(-1.16, 0.0), (-1.12, -0.58), (-0.72, -1.06), (0.0, -1.24), (0.66, -1.06), (1.04, -0.58), (1.10, 0.0)], False, 5)
    m = put(f, g, T, dome + arc(1.10, 0.0, -1.16, 0.0, 0.10), mat, 0.26, 0.10)
    g.line(T(catmull([(0.02, -1.24), (-0.28, -0.70), (-0.34, 0.0)], False, 5)), 1.0, mat.shadow)
    g.line(T(catmull([(0.36, -0.94), (0.62, -0.72), (0.74, -0.42)], False, 5)), 2.0, (255, 252, 226))
    g.commit()
    g = f.cv.group()
    brim = smooth([(1.02, -0.22), (1.46, -0.34), (1.62, -0.22), (1.40, 0.02), (0.60, 0.16), (-0.20, 0.22), (-0.78, 0.56), (-1.30, 1.24), (-1.82, 1.52), (-2.10, 1.34),
                   (-1.86, 0.62), (-1.46, 0.02), (-1.08, -0.24), (-0.20, -0.04), (0.60, -0.08)])
    put(f, g, T, brim, mat, 0.16, 0.07)
    g.line(T(catmull([(-0.86, 0.32), (-1.34, 0.90), (-1.82, 1.32)], False, 5)), 0.9, mat.shadow)
    g.line(T(catmull([(-1.28, 0.04), (-1.60, 0.52), (-1.78, 0.94)], False, 5)), 1.6, (255, 252, 226))
    g.commit()
    water = Mat((150, 214, 246), (84, 150, 214), (240, 252, 255))
    g = f.cv.group(line_tx=0.6)
    put(f, g, T, smooth([(1.50, -0.02), (1.66, 0.30), (1.56, 0.48), (1.42, 0.46), (1.36, 0.28)]), water, 0.07, 0.06)
    g.commit()


@prize('bowler', '#38323f')
def bowler(f, mat):
    """Small, round, black. The dent is honest. (The brim is as wide as the helmet that is painted into Otto's sheet.)"""
    T, R = on_head(f, 0.0, -0.46, 1.0, -4.0), f.R
    mat = Mat((62, 56, 72), (36, 30, 44), (132, 128, 152))
    g = f.cv.group()
    dome = catmull([(-1.16, 0.0), (-1.20, -0.54), (-0.96, -1.06), (-0.50, -1.33), (0.02, -1.44), (0.34, -1.39), (0.50, -1.16), (0.74, -1.14), (0.94, -1.04),
                    (1.18, -0.56), (1.16, 0.0)], False, 5)
    m = put(f, g, T, dome + arc(1.16, 0.0, -1.16, 0.0, 0.12), mat, 0.26, 0.10)
    put(f, g, T, smooth([(0.30, -1.42), (0.50, -1.16), (0.80, -1.14), (0.70, -0.92), (0.44, -0.86), (0.26, -1.02)]), Mat(mat.shadow), 0.0, 0.0, m)
    g.line(T(catmull([(-0.86, -0.58), (-0.70, -0.88), (-0.44, -1.04)], False, 5)), 2.0, (190, 188, 208))
    put(f, g, T, band(1.3, -0.04, 1.3, -0.30, 0.12), Mat((116, 40, 56), (84, 26, 44)), 0.16, 0.0, m)
    g.commit()
    g = f.cv.group()
    brim = smooth([(-1.58, -0.24), (-1.36, -0.08), (-0.6, 0.02), (0.6, 0.02), (1.36, -0.06), (1.62, -0.22), (1.78, -0.12), (1.66, 0.20), (0.9, 0.29), (-0.7, 0.27),
                   (-1.52, 0.16), (-1.70, -0.12)])
    put(f, g, T, brim, mat, 0.07, 0.07)
    g.commit()


@prize('goggles', '#8a5230')
def goggles(f, mat):
    """Leather, flaps, and one lens that saw it coming."""
    T, R = on_head(f, -0.03, -0.44, 1.0, -3.0), f.R
    g = f.cv.group()
    cap = smooth([(1.08, -0.02), (1.10, -0.60), (0.86, -1.10), (0.30, -1.30), (-0.54, -1.26), (-1.06, -0.94), (-1.24, -0.34), (-1.20, 0.30), (-0.86, 0.56),
                  (-0.62, 0.52), (-0.50, 1.16), (-0.24, 1.34), (0.00, 1.16), (0.04, 0.50), (0.12, 0.14), (0.60, 0.10)], 4)
    m = put(f, g, T, cap, mat, 0.24, 0.10)
    g.line(T(catmull([(-0.36, -1.28), (-0.52, -0.60), (-0.46, 0.0), (-0.52, 0.46)], False, 5)), 0.9, mat.shadow)
    g.line(T(catmull([(0.02, 0.98), (-0.20, 1.12), (-0.42, 0.98)], False, 5)), 0.8, mat.shadow)
    g.dot(*T([(-0.24, 0.84)])[0], 0.075 * R, GOLD.base)
    g.commit()
    g = f.cv.group()                    # the strap, and the two glasses pushed up on the brow
    put(f, g, T, ribbon(arc(-1.22, -0.46, 0.60, -0.62, 0.05), 0.13), Mat((58, 48, 60)), 0.06, 0.05)
    g.commit()
    rim = Mat((206, 210, 222), (128, 130, 150), (255, 255, 255))
    glass = Mat((126, 206, 226), (70, 142, 178), (222, 250, 255))
    for x, rx in ((1.06, 0.33), (0.42, 0.42)):
        g = f.cv.group()
        put(f, g, T, ell(x, -0.60, rx, 0.42, -4), rim, 0.08, 0.06)
        put(f, g, T, ell(x, -0.60, rx - 0.12, 0.29, -4), glass, 0.09, 0.08)
        if x < 1:
            for q in ([(0.56, -0.84), (0.42, -0.62), (0.20, -0.56)], [(0.42, -0.62), (0.52, -0.38)], [(0.42, -0.62), (0.28, -0.80)]):
                g.line(T(q), 0.9, (36, 44, 66))
        g.commit()


@prize('nightcap', '#3f74c8')
def nightcap(f, mat):
    """Whoever wears it was already in bed."""
    T, R = on_head(f, -0.03, -0.44, 1.0, -5.0), f.R
    white = WHITE
    # from the brow over the head to where it hangs: the inner and the outer edge, stripe by stripe
    edge = [((-1.16, 0.06), (1.16, 0.0)), ((-1.18, -0.22), (1.15, -0.40)), ((-1.20, -0.38), (1.04, -0.78)), ((-1.24, -0.48), (0.76, -1.14)), ((-1.30, -0.54), (0.32, -1.44)),
            ((-1.36, -0.56), (-0.24, -1.62)), ((-1.42, -0.54), (-0.86, -1.64)), ((-1.48, -0.45), (-1.40, -1.42)), ((-1.53, -0.29), (-1.78, -1.02)), ((-1.57, -0.06), (-1.97, -0.52)),
            ((-1.60, 0.22), (-2.05, -0.02)), ((-1.64, 0.52), (-2.04, 0.42)), ((-1.69, 0.82), (-1.97, 0.80)), ((-1.75, 1.06), (-1.90, 1.06))]
    inner, outer = catmull([a for a, b in edge], False, 4), catmull([b for a, b in edge], False, 4)
    g = f.cv.group()
    m = put(f, g, T, inner + outer[::-1], white, 0.22, 0.08)
    dark = g.img_col.mean(axis=2) < 0.84
    for i in range(1, len(edge) - 1, 2):
        a, b = i * 4, i * 4 + 4
        q = g.mask(polys=[T(inner[a:b + 1] + outer[a:b + 1][::-1])]) * (m > 0.5)
        g.fill(q, mat, flat=True)
        g.shade_region(q * dark, mat.shadow)
    g.commit()
    g = f.cv.group()                    # the tassel
    x, y = -1.82, 1.06
    put(f, g, T, smooth([(x - 0.12, y - 0.02), (x + 0.12, y - 0.02), (x + 0.26, y + 0.52), (x + 0.08, y + 0.46), (x, y + 0.60), (x - 0.10, y + 0.46), (x - 0.27, y + 0.52)], 3),
        Mat((250, 206, 80)), 0.08, 0.06)
    put(f, g, T, ell(x, y, 0.17, 0.14), Mat((250, 206, 80)), 0.05, 0.05)
    g.commit()
    g = f.cv.group()
    put(f, g, T, smooth(arc(-1.32, -0.30, 1.40, -0.34, 0.10, 7) + [(1.62, -0.10)] + arc(1.46, 0.16, -1.34, 0.10, 0.10, 7), 3), white, 0.12, 0.07)
    g.commit()


def plume(f, T, spine, wide, mat):
    """An ostrich feather along a line: soft barbs that hang over at the tip."""
    pts = catmull(spine, False, 5)
    n = len(pts)
    left, right = [], []
    for i in range(n):
        a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1e-6
        nx, ny = -(b[1] - a[1]) / d, (b[0] - a[0]) / d
        u = i / (n - 1.0)
        w = wide * min(1.0, 0.22 + 1.9 * u) * (1.0 if u < 0.80 else 1.0 - 2.6 * (u - 0.80)) * (1.0 if i % 3 else 0.80)
        left.append((pts[i][0] + nx * w, pts[i][1] + ny * w))
        right.append((pts[i][0] - nx * w, pts[i][1] - ny * w))
    g = f.cv.group()
    put(f, g, T, smooth(left + right[::-1], 3), mat, 0.18, 0.10)
    for i in range(4, n - 2, 3):
        x, y = pts[i]
        for q in (left[i], right[i]):
            g.line(T([(x, y), (x + (q[0] - x) * 0.66, y + (q[1] - y) * 0.66 + 0.16)]), 0.8, mat.shadow, 0.85)
    g.line(T(pts[:-2]), 1.2, mat.shadow)
    g.commit()


@prize('feathers', '#7a3fae')
def feathers(f, mat):
    """Two ostriches gave their best."""
    T, R = on_head(f, -0.02, -0.46, 1.0, -6.0), f.R
    plume(f, T, [(0.10, -0.10), (0.40, -1.10), (0.58, -2.20), (0.92, -3.00), (1.46, -3.04), (1.76, -2.46)], 0.50, Mat((250, 248, 248), (194, 190, 218), (255, 255, 255)))
    plume(f, T, [(-0.10, -0.10), (-0.22, -1.20), (-0.34, -2.40), (-0.62, -3.50), (-1.14, -3.72), (-1.46, -3.10)], 0.52, Mat((248, 116, 172), (196, 62, 132), (255, 184, 214)))
    g = f.cv.group()
    m = put(f, g, T, band(1.10, 0.04, 1.10, -0.40, 0.13), mat, 0.18, 0.06)
    i = 0
    for row, y in enumerate((-0.27, -0.10)):
        for k in range(8):
            x = -0.96 + k * 0.27 + 0.13 * row
            c = ((255, 226, 130), (210, 170, 246), (255, 255, 255))[(k + row) % 3]
            g.dot(*T([(x, y + 0.12 * (1 - x * x))])[0], 0.060 * R, c, clip_to_group=True)
    g.commit()
    g = f.cv.group()
    put(f, g, T, ell(0.04, -0.12, 0.27, 0.30), GOLD, 0.07, 0.05)
    put(f, g, T, ell(0.04, -0.12, 0.15, 0.17), Mat((64, 200, 190), (30, 130, 140), (210, 255, 246)), 0.06, 0.06)
    g.commit()


STROKES = {'1': [[(0.2, 0.22), (0.55, 0.0), (0.55, 1.0)]], '9': [[(0.95, 0.42), (0.5, 0.55), (0.08, 0.32), (0.45, 0.0), (0.95, 0.2), (0.90, 0.7), (0.4, 1.0)]],
           '5': [[(0.9, 0.0), (0.2, 0.0), (0.15, 0.45), (0.65, 0.40), (0.92, 0.70), (0.6, 1.0), (0.1, 0.92)]]}


@prize('crown51', '#b6bdca')
def crown51(f, mat):
    """Cut out of a tin with tin snips, and worn with a straight back."""
    T, R = on_head(f, 0.0, -0.46, 1.0, -5.0), f.R
    tin = Mat((188, 196, 210), (120, 126, 150), (244, 248, 255))
    g = f.cv.group()                    # the points of the far side
    put(f, g, T, [(-1.10, -0.5), (-0.98, -1.16), (-0.86, -0.5), (-0.52, -0.5), (-0.36, -1.24), (-0.20, -0.5), (0.24, -0.5), (0.42, -1.24), (0.60, -0.5), (0.86, -0.5), (1.08, -1.06), (1.14, -0.4)], tin.darker(0.25), 0.0, 0.0)
    g.commit()
    g = f.cv.group()
    pts = [(-1.16, 0.0), (-1.38, -1.40), (-0.84, -0.78), (-0.68, -1.72), (-0.22, -0.80), (0.04, -1.94), (0.32, -0.80), (0.78, -1.70), (0.90, -0.78), (1.42, -1.36), (1.18, -0.02)]
    m = put(f, g, T, pts + arc(1.18, -0.02, -1.16, 0.0, 0.14), tin, 0.20, 0.10)
    for a, b in (((-1.06, -0.96), (-0.92, -0.72)), ((0.02, -1.46), (0.08, -1.10)), ((0.74, -1.26), (0.66, -0.98)), ((-0.66, -1.18), (-0.56, -0.98))):
        g.line(T([a, b]), 0.8, tin.shadow)
    g.commit()
    g = f.cv.group()
    m = put(f, g, T, band(1.22, 0.08, 1.22, -0.58, 0.14), tin, 0.12, 0.07)
    X = written(-0.62, 0.72)
    for i, c in enumerate('1951'):
        x0 = -0.62 + i * 0.36
        for st in STROKES[c]:
            g.line(T([(X(x0 + 0.26 * x), -0.32 + 0.38 * y + 0.04 * (1 - (x0 / 0.7) ** 2)) for x, y in st]), 1.3, (52, 50, 74))
    g.commit()
    g = f.cv.group(line_tx=0.6)
    blob = Mat((236, 240, 248), (150, 156, 178), (255, 255, 255))
    for x, y, r in ((-1.38, -1.42, 0.13), (-0.68, -1.74, 0.13), (0.04, -1.96, 0.15), (0.78, -1.72, 0.13), (1.42, -1.38, 0.13), (-0.94, -0.18, 0.10), (0.98, -0.20, 0.11), (0.94, -0.40, 0.07)):
        put(f, g, T, ell(x, y, r, r * 0.95), blob, 0.05, 0.04)
    g.commit()


@prize('towel', '#f6f4ee')
def towel(f, mat):
    """Over the head, as before a big evening. The stripe runs along it, over the head and down again."""
    T, R = on_head(f, 0.0, 0.0, 1.0, 0.0), f.R
    blue = Mat((58, 110, 200), (38, 72, 150))
    g = f.cv.group()                    # the far end, beyond the face
    m = put(f, g, T, catmull([(0.72, -0.62), (1.20, -0.52), (1.42, 0.10), (1.36, 0.90), (1.50, 1.60), (1.52, 2.30)], False, 4) + [(0.92, 2.36), (0.92, 1.60), (0.98, 1.0), (1.20, 0.40), (1.12, -0.10), (0.80, -0.40)],
            WHITE.darker(0.10), 0.12, 0.05)
    put(f, g, T, ribbon([(1.30, 0.50), (1.20, 1.10), (1.24, 1.70), (1.24, 2.6)], 0.11), blue, 0.0, 0.0, m)
    g.commit()
    g = f.cv.group()
    hood = catmull([(1.30, -0.40), (1.34, -0.84), (0.90, -1.28), (0.10, -1.48), (-0.74, -1.34), (-1.30, -0.84), (-1.50, -0.10), (-1.36, 0.56), (-1.02, 1.00),
                    (-0.86, 1.44), (-0.92, 2.10)], False, 5) + [(-0.96, 2.78), (0.16, 2.84)] + \
        catmull([(0.14, 2.84), (0.08, 2.00), (0.00, 1.20), (0.04, 0.60), (0.06, 0.10), (0.24, -0.26), (0.66, -0.38)], False, 5)
    m = put(f, g, T, hood, WHITE, 0.24, 0.10)
    put(f, g, T, ribbon(catmull([(1.50, -0.86), (0.86, -0.90), (0.18, -0.92), (-0.36, -0.46), (-0.52, 0.20), (-0.44, 1.00), (-0.40, 1.80), (-0.40, 3.0)], False, 5), 0.15), blue, 0.0, 0.0, m)
    for q in ([(-0.62, -1.20), (-1.00, -0.50), (-0.96, 0.30), (-0.74, 0.94)], [(-0.86, 1.10), (-0.40, 1.22), (-0.04, 1.10)]):
        g.line(T(catmull(q, False, 5)), 1.0, WHITE.shadow)
    for x in (-0.82, -0.68, -0.12, 0.02):
        g.line(T([(x, 2.62), (x, 2.9)]), 0.9, WHITE.shadow)
    g.commit()


@prize('towel_neck', '#f6f4ee')
def towel_neck(f, mat):
    """The same towel, where a cornerman has it."""
    T, R = on_head(f, 0.0, 0.0, 1.0, 0.0), f.R
    blue = Mat((58, 110, 200), (38, 72, 150))
    g = f.cv.group()
    m = put(f, g, T, catmull([(0.40, 1.06), (0.86, 1.06), (1.08, 1.34), (1.18, 2.00), (1.18, 2.46)], False, 4) + [(0.70, 2.50), (0.72, 2.00), (0.60, 1.50)], WHITE.darker(0.10), 0.10, 0.05)
    put(f, g, T, ribbon([(0.74, 1.24), (0.90, 1.60), (0.95, 2.00), (0.95, 2.6)], 0.10), blue, 0.0, 0.0, m)
    g.commit()
    g = f.cv.group()
    near = catmull([(-1.24, 1.02), (-1.10, 0.76), (-0.78, 0.80), (-0.30, 1.04), (0.20, 1.12), (0.46, 1.04), (0.62, 1.20), (0.50, 1.44), (0.28, 1.60), (0.22, 2.10), (0.24, 3.00)], False, 4) + \
        catmull([(-0.42, 3.00), (-0.38, 2.10), (-0.40, 1.62), (-0.82, 1.40)], False, 4)
    m = put(f, g, T, near, WHITE, 0.14, 0.08)
    put(f, g, T, ribbon(catmull([(-1.30, 0.98), (-0.74, 1.12), (-0.24, 1.36), (-0.08, 1.80), (-0.08, 3.2)], False, 5), 0.115), blue, 0.0, 0.0, m)
    for x in (-0.32, 0.12):
        g.line(T([(x, 2.82), (x, 3.1)]), 0.8, WHITE.shadow)
    g.commit()


@prize('inspector', '#f7f6f2')
def inspector(f, mat):
    """The summer cap of the Harbor and Sea Line. In the dark one sees six of them, and then nobody."""
    T, R = on_head(f, 0.02, -0.44, 1.0, -4.0), f.R
    red = Mat((200, 48, 46), (140, 26, 44), (238, 100, 88))
    g = f.cv.group()
    top = smooth([(-1.14, -0.40), (-1.66, -0.78), (-1.72, -1.00), (-1.40, -1.18), (0.0, -1.30), (1.30, -1.34), (1.74, -1.20), (1.72, -0.96), (1.14, -0.42)])
    put(f, g, T, top, WHITE, 0.18, 0.08)
    g.line(T(catmull([(-1.66, -0.92), (-0.4, -0.88), (0.8, -0.94), (1.68, -1.08)], False, 5)), 0.9, WHITE.shadow)
    g.commit()
    g = f.cv.group()
    put(f, g, T, band(1.18, 0.02, 1.20, -0.50, 0.13), red, 0.18, 0.06)
    g.commit()
    g = f.cv.group()
    pat = Mat((38, 34, 48), (22, 18, 30), (120, 124, 150))
    put(f, g, T, smooth([(0.14, 0.04), (0.70, -0.04), (1.18, -0.08), (1.56, 0.12), (1.58, 0.26), (1.16, 0.20), (0.62, 0.22), (0.20, 0.20)]), pat, 0.05, 0.07)
    g.commit()
    g = f.cv.group(line_tx=0.8)
    cx, cy = 0.66, -0.24
    fan = [(cx - 0.10, cy + 0.26), (cx - 0.34, cy - 0.10), (cx - 0.22, cy - 0.30), (cx, cy - 0.38), (cx + 0.22, cy - 0.30), (cx + 0.34, cy - 0.10), (cx + 0.10, cy + 0.26)]
    put(f, g, T, smooth(fan, 3), GOLD, 0.07, 0.05)
    for a in (-0.18, 0.0, 0.18):
        g.line(T([(cx + a * 0.2, cy + 0.16), (cx + a, cy - 0.24)]), 0.8, GOLD.shadow)
    g.commit()


@prize('party', '#2fa85a')
def party(f, mat):
    """Yellow dots, a rubber string, and a blower for when somebody wins."""
    T, R = on_head(f, 0.0, -0.50, 1.0, -9.0), f.R
    H_ = on_head(f, 0.0, 0.0)
    yellow = Mat((255, 214, 62), (214, 156, 40), (255, 244, 170))
    g = f.cv.group(line_tx=0.0)
    g.line(H_(catmull([(-0.34, -0.40), (-0.30, 0.20), (-0.08, 0.74), (0.30, 1.04), (0.52, 1.05)], False, 6)), 1.2, (250, 246, 240), clip_to_group=False)
    g.commit()
    g = f.cv.group()
    m = put(f, g, T, [(-0.98, 0.0), (0.02, -2.26), (0.14, -2.26), (1.00, -0.02)] + arc(1.00, -0.02, -0.98, 0.0, 0.14), mat, 0.26, 0.12)
    for x, y, r in ((-0.44, -0.46, 0.17), (0.16, -0.34, 0.18), (-0.06, -0.92, 0.16), (0.44, -0.88, 0.15), (-0.72, -0.12, 0.14), (0.12, -1.40, 0.13), (0.24, -1.78, 0.08), (0.74, -0.40, 0.14)):
        put(f, g, T, ell(x, y, r), yellow, 0.0, 0.0, m)
    g.commit()
    g = f.cv.group()
    star = [(0.08 + (0.34 if i % 2 else 0.17) * math.cos(i * math.pi / 7), -2.30 + (0.34 if i % 2 else 0.17) * math.sin(i * math.pi / 7)) for i in range(14)]
    put(f, g, T, star, yellow, 0.08, 0.06)
    g.commit()
    g = f.cv.group()
    put(f, g, T, band(1.06, 0.08, 1.02, -0.14, 0.14), yellow, 0.06, 0.04)
    g.commit()
    violet = Mat((150, 92, 226), (100, 52, 170), (204, 164, 255))
    g = f.cv.group(line_tx=0.8)         # the blower: a mouthpiece, a striped paper tube, and its end curls up
    way = catmull([(0.74, 0.02), (1.12, -0.12), (1.46, -0.14)], False, 5) + [(1.44 + (0.44 - 0.0155 * i) * math.cos(1.45 - i * 0.50), -0.58 + (0.44 - 0.0155 * i) * math.sin(1.45 - i * 0.50)) for i in range(1, 22)]
    put(f, g, T, ribbon(way, [0.13] * 11 + [0.085] * 21), violet, 0.04, 0.05)
    for a in (2, 6, 10):
        put(f, g, T, ribbon(way[a:a + 2], 0.14), yellow, 0.0, 0.0, g.img_a)
    put(f, g, T, ribbon([(0.40, 0.08), (0.80, 0.01)], [0.11, 0.08]), WHITE, 0.05, 0.03)
    g.commit()



wear.ANIMS['nico_hat'] = lambda A: wear.ANIMS['nico'](A)            # his poses are the same with a hat on
