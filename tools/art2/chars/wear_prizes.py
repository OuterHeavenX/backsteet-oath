"""Hats that Nico can win, find or be given (hats.py makes a picture of each). Units: head radius; the hat sits on the line of T, y = 0 its lower edge."""
import math

import wear
from draw import GOLD, Mat, catmull, cloth, ellipse_pts, ribbon

from rig import add
from raster import rot

PRIZE_HATS = {}


def on_head(f, cx, cy, k=1.0, ang=0.0):
    a = math.radians(ang)
    return lambda pts: [f.H(add((cx, cy), rot((x * k, y * k), a))) for x, y in pts]


def arc(x0, y0, x1, y1, sag, n=9):
    return [(x0 + (x1 - x0) * i / (n - 1.0), y0 + (y1 - y0) * i / (n - 1.0) + sag * math.sin(math.pi * i / (n - 1.0))) for i in range(n)]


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


wear.ANIMS['nico_hat'] = lambda A: wear.ANIMS['nico'](A)            # his poses are the same with a hat on
