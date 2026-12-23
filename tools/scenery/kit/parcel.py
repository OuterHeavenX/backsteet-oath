"""A whole train as a present: two cars in brown paper, tied with string and sealed with red wax, with a satin bow on the nose. Under the paper
stands the train of 1939, cream above and sea blue below, which has never carried anybody.

    from kit import parcel
    t = parcel.train(K, 430, 1180, 78, 180, 'wrapped')      # x of the two ends, screen line of the crest of the roof and of the foot, state
    parcel.train(K, 430, 1180, 78, 180, 'open', cut=1000, faces=((1050, 'townb', 1),))     # the paper ends at x 1000, somebody sits behind the glass
    t.at(x, y, lift)                                        # the point of the paper that shows at screen (x, y): to hang something on it

state: wrapped (paper only), open (paper up to `cut`, bare from there), faces (no paper at all; the bow stays on). The cars stand on the far track with
their near side d metres behind the wall line. x and y are screen units, everything else metres."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw

from kit import art2d
from kit import under as ul
from kit.arch import *
from scn import core, geo
from scn.all import *
from scn.shade import Sh, cached

KRAFT, TWINE, WAX, RED = '#c88d4a', '#fbf3da', '#8a1c1a', '#ee1418'
CREAMY, SEABLUE = '#f3e6c4', '#2f86a6'
D0, WIDE = 5.2, 2.3                                                     # near side of the cars, their width
CARS = ((430, 800), (810, 1180))
DOORS = (80, 290)                                                       # inside a car, in units from its left end
WINDOWS = (35, 130, 185, 240, 335)
LOOPS = (14, 60, 108, 158, 212, 266, 318)                               # seven loops of string a car: fourteen


# ================================================================================================= materials
@cached
def kraft(c=KRAFT):
    """brown paper: fibers, the fine ribs of the mill, sharp pale lines where it has been folded once"""
    s = Sh('kraft')
    p = s.pos()
    x, y, z = s.xyz(p)
    q = s.vec(x, s.add(z, s.mul(y, .6)), 0.)
    n, f = s.noise(q, .9, 4, .6), s.noise(s.vec(s.mul(x, 1.), s.mul(z, 7.), y), 16., 3, .7)
    col = s.mix(s.smooth(n, .25, .75), lin(shade(c, -.10)), lin(shade(c, .12)))
    col = s.mix(.22, col, s.times(col, s.mix(f, (.55,) * 3, (1.5,) * 3)))
    cr = s.mul(s.smooth(s.voronoi(s.warp(q, 1.4, .30, 3), 1.7, 'DISTANCE_TO_EDGE'), .020, .004), s.smooth(s.noise(q, 1.3, 3), .42, .60))
    col = s.mix(s.mul(cr, .55), col, lin('#f0cf98'))
    col = s.mix(s.mul(s.smooth(s.voronoi(s.warp(q, 2.2, .24, 3), .62, 'DISTANCE_TO_EDGE'), .030, .006), .30), col, lin('#8c5a2c'))
    h = s.add(s.mul(s.noise(s.warp(q, 2., .3), 3.2, 5, .62), .6), s.mul(cr, .3))
    return s.pbr(col, .62, normal=s.bump(h, .55, .05), spec=.35)


@cached
def satin(c=RED, dark='#8c0612', hot='#ff6a58'):
    """ribbon: nearly black red in the folds, a soft bright stripe where it turns to the lamps"""
    s = Sh('satin')
    lw = s.n('ShaderNodeLayerWeight', {'Blend': .42}).outputs[1]
    col = s.mix(s.smooth(lw, .30, .92), lin(c), lin(dark))
    col = s.mix(s.mul(s.smooth(lw, .20, .05), .35), col, lin(hot))
    return s.pbr(col, .24, spec=.6, emit=col, estr=.13, coat=.3)


def twine():
    return flat(TWINE, .8)


def wax():
    return flat(WAX, .25, .6)


# ================================================================================================= the paper as a surface
def _outline(zb, ze, zt, d, w):
    """section of the parcel from the lower front edge over the roof: [(depth, height)], evenly spaced"""
    m = d + w / 2
    pts = [(d + .16, zb), (d + .02, zb + .08), (d, zb + .30), (d, ze - .30), (d + .02, ze - .08), (d + .13, ze + .08), (d + .38, ze + .26), (m - .3, zt - .02), (m, zt), (m + .4, zt - .06)]
    out, step = [pts[0]], .045
    for a, b in zip(pts, pts[1:]):
        n = max(1, round(math.dist(a, b) / step))
        out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(1, n + 1)]
    return np.array(out)


def soft(v, a, b):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Paper:
    """one car in its paper: a relief on the section above"""

    def __init__(s, u0, u1, sec, seed, cut=None):
        s.u0, s.u1, s.x0, s.x1 = u0, u1, X(u0), X(u1)
        s.sec, r = sec, np.random.default_rng(seed)
        nx, ns = int((u1 - u0) * 1.35), len(sec)
        s.xs = np.linspace(s.x0, s.x1, nx + 1)
        t = np.gradient(sec, axis=0)
        t /= np.linalg.norm(t, axis=1)[:, None]
        nrm = np.stack([-t[:, 1], t[:, 0]], 1)                          # outwards: towards the viewer and up
        s.nrm = nrm
        xx, zz = np.meshgrid(s.xs, sec[:, 1])
        dd = np.repeat(sec[:, :1], nx + 1, 1)
        arc = np.cumsum(np.r_[0, np.hypot(*np.diff(sec, axis=0).T)])
        aa = np.repeat(arc[:, None], nx + 1, 1)
        side = soft(zz, sec[0, 1], sec[0, 1] + .5) * (1 - soft(dd, D0 + .05, D0 + .4))
        roof = soft(dd, D0 + .10, D0 + .5)
        h = np.zeros_like(xx)
        loops = [X(u0 + q) for q in LOOPS]
        ed = [s.x0] + loops + [s.x1]
        for a, b in zip(ed, ed[1:]):                                    # between two strings the paper bellies out
            q = np.clip((xx - a) / (b - a), 0, 1)
            h += .055 * (1 - (2 * q - 1) ** 2) * ((xx >= a) & (xx < b)) * (1 - .4 * roof)
        for a in loops:
            h -= .040 * np.exp(-((xx - a) / .055) ** 2)
        for c, hw, z0, z1, k in [(X(u0 + q), .64, 1.16, 2.16, .13) for q in WINDOWS] + [(X(u0 + q), .62, .02, 2.20, .10) for q in DOORS]:      # what is under it shows as soft hollows
            m = soft(xx, c - hw - .05, c - hw + .06) * (1 - soft(xx, c + hw - .06, c + hw + .05)) * soft(zz, z0 - .05, z0 + .06) * (1 - soft(zz, z1 - .06, z1 + .05))
            h -= k * m * (1 - roof)
        n = 13
        q = (xx - s.x0) / (s.x1 - s.x0) * n                             # and it sags between the ribs of the roof
        h -= .150 * roof * np.sin(np.pi * q) ** 2
        for _ in range(26):                                             # slow crumple
            k, w, f = r.uniform(.6, 4.2), r.uniform(-3.5, 3.5), r.uniform(0, 6.3)
            h += .0042 * np.sin(k * xx + w * aa + f)
        for i in range(190):                                            # creases, more of them near the knots and the ends
            if i % 3 == 0:
                cx, ca, an = loops[r.integers(7)] + r.normal(0, .14), 1.22 + r.normal(0, .3), r.uniform(-1.2, 1.2)
            elif i % 3 == 1:
                cx, ca, an = (s.x0 if r.random() < .5 else s.x1) + r.normal(0, .5), r.uniform(0, arc[-1]), r.uniform(-1.4, 1.4)
            else:
                cx, ca, an = r.uniform(s.x0, s.x1), r.uniform(0, arc[-1]), r.uniform(-1.57, 1.57)
            le, wi, am = r.uniform(.18, .75), r.uniform(.022, .055), r.uniform(.007, .020) * (1 if r.random() < .6 else -1)
            i0, i1 = np.searchsorted(s.xs, [cx - le - .2, cx + le + .2])
            if i1 <= i0:
                continue
            px, pa = xx[:, i0:i1] - cx, aa[:, i0:i1] - ca
            al, ac = px * math.cos(an) + pa * math.sin(an), -px * math.sin(an) + pa * math.cos(an)
            h[:, i0:i1] += am * np.exp(-np.abs(ac / wi) ** 1.3) * (1 - soft(np.abs(al), le * .3, le))
        e = np.minimum(xx - s.x0, s.x1 - xx)                            # round corners at both ends
        r0 = .22
        inn = r0 - np.sqrt(np.clip(r0 ** 2 - np.clip(r0 - e, 0, r0) ** 2, 0, None))
        s.h, s.inn, s.arc = h, inn, arc
        s.py = dd + nrm[:, :1] * 0 + (nrm[:, 0][:, None] * h) + inn
        s.pz = zz + nrm[:, 1][:, None] * h - inn * .15 * roof
        s.r, s.cut, s.seed = r, cut, seed

    def p(s, x, i, lift=0.):
        """point on row i (a float) at x metres"""
        a = min(max((x - s.x0) / (s.x1 - s.x0), 0.), 1.) * (len(s.xs) - 1)
        i = min(max(i, 0.), len(s.sec) - 1.001)
        a = min(a, len(s.xs) - 1.001)
        j0, k0, f, g = int(i), int(a), i - int(i), a - int(a)
        q = lambda m: (m[j0, k0] * (1 - g) + m[j0, k0 + 1] * g) * (1 - f) + (m[j0 + 1, k0] * (1 - g) + m[j0 + 1, k0 + 1] * g) * f
        n = s.nrm[j0]
        return (x, q(s.py) + n[0] * lift, q(s.pz) + n[1] * lift)

    def row(s, y):
        """row of the surface that shows at screen line y"""
        sy = [core.P.foot - 8.652 * a - 26.63 * b for a, b in s.sec]
        for i in range(len(sy) - 1):
            if sy[i] >= y > sy[i + 1]:
                return i + (sy[i] - y) / (sy[i] - sy[i + 1])
        return len(sy) - 2.

    def ragged(s, i):
        """where the paper has been torn off, for each row"""
        if s.cut is None or s.cut >= s.u1:
            return s.x1
        return X(s.cut) + .16 * math.sin(i * .31 + s.seed) + .07 * math.sin(i * 1.13) + .05 * math.sin(i * 2.7)

    def build(s, name):
        g, nx, ns = G(name), len(s.xs) - 1, len(s.sec)
        ends = [s.ragged(i) for i in range(ns)]

        def fn(u, v):
            i, j = round(v * (ns - 1)), round(u * nx)
            x = min(s.xs[j], ends[i])
            return (x, float(s.py[i, j]), float(s.pz[i, j]))
        last = nx if max(ends) >= s.x1 else int(np.searchsorted(s.xs, max(ends))) + 1
        g.sheet(lambda u, v: fn(u * last / nx, v), last, ns - 1, kraft())
        if s.cut is not None and s.cut < s.u1:                          # the torn edge stands off and shows its pale inside
            q = random.Random(s.seed)
            wob = [q.uniform(.10, .30) for _ in range(ns)]

            def curl(u, v):
                i = round(v * (ns - 1))
                b = s.p(ends[i], i, .01)
                a = u * math.pi * .8
                w = (wob[i] + wob[max(i - 1, 0)] + wob[max(i - 2, 0)]) / 3
                return (b[0] + math.sin(a) * w * .55 - u * w * .35, b[1] - .02 - (1 - math.cos(a)) * w * .42, b[2])
            g.sheet(curl, 6, ns - 1, flat('#ecd0a0', .8))
        g.build()

    def patch(s, g, x0, x1, i0, i1, mat, lift=.012, n=8, m=8, skew=0.):
        g.sheet(lambda u, v: s.p(x0 + (x1 - x0) * u + skew * v, i0 + (i1 - i0) * v, lift), n, m, mat)

    def tri(s, g, a, b, c, mat, lift=.014, n=9):
        """triangle of folded paper lying on the surface; corners = (x metres, row)"""
        f = lambda u, v: s.p(a[0] + (b[0] - a[0]) * u * (1 - v) + (c[0] - a[0]) * v, a[1] + (b[1] - a[1]) * u * (1 - v) + (c[1] - a[1]) * v, lift + .012 * u)
        g.sheet(f, n, n, mat)

    def tie(s, k=0):
        """the string, the tape, the folds at both ends"""
        g, T, end = G('string'), twine(), X(s.cut) - .3 if s.cut is not None and s.cut < s.u1 else 1e9
        rows, mid = len(s.sec), s.row(149.)
        q = random.Random(s.seed + 5)
        xs = [X(s.u0 + c) for c in LOOPS]
        for x in xs:
            if x < end:
                le = q.uniform(-.05, .05)
                g.tube([s.p(x + le * math.sin(i / rows * 3), i, .034) for i in range(0, rows, 2)], .027, T, 6)
        st = [x for x in np.arange(s.x0 + .06, min(s.x1 - .05, end), .10)]
        if len(st) > 2:
            g.tube([s.p(x, mid + .9 * math.sin(x * 2.3), .038) for x in st], .027, T, 6)
        for j, x in enumerate(xs):                                      # a knot, two short ends, a drop of wax with a seal in it
            if x >= end:
                continue
            c = s.p(x, mid + .9 * math.sin(x * 2.3), .05)
            for sd in (-1, 1):
                a = q.uniform(.5, 1.1)
                g.tube([(c[0], c[1] - .02, c[2]), (c[0] + sd * .10, c[1] - .05, c[2] - .05), (c[0] + sd * (.13 + .05 * a), c[1] - .03, c[2] - .17 * a)], .015, T, 5)
            for n_ in range(5):
                a = n_ * 1.257 + j
                g.ball(c[0] + .052 * math.cos(a), c[1] - .015, c[2] + .052 * math.sin(a), .052, wax(), 8, ry=.03)
            g.lathe([(.082, 0), (.078, -.035), (.055, -.042), (.050, -.030), (0, -.030)], c[0], c[1] - .012, c[2], wax(), 16, 'y')
        g.build()
        f = G('folds')
        pale, tape = flat('#dcae72', .7), flat('#b27c3e', .35, .5)
        H = rows - 1
        lo, up, cy = s.row(172.), s.row(101.), s.row(138.)
        for x, sd in ((s.x0 + .10, 1), (s.x1 - .10, -1)):               # wrapped by somebody who had read how
            if sd < 0 and end < 1e8:
                continue
            s.tri(f, (x, up), (x + sd * .02, cy), (x + sd * .72, up - 1), pale)
            s.tri(f, (x, lo), (x + sd * .02, cy), (x + sd * .72, lo + 1), pale)
            a, b = sorted((x + sd * .02, x + sd * .30))
            s.patch(f, a, b, cy - 1.3, cy + 1.3, tape, .034)
        for u in ((s.u0 + 84, s.u0 + 262) if k == 0 else (s.u0 + 134, s.u0 + 292)):        # where one roll ended and the next began
            if X(u) < end:
                s.patch(f, X(u) - .10, X(u) + .10, 2, H, tape, .008, 4, H)
                s.patch(f, X(u) + .10, X(u) + .125, 2, H, flat('#e4bc80', .8), .012, 2, H)
        f.build()


# ================================================================================================= what is under it
def bare(K, u0, u1, zb, ze, zt, frm=None, faces=(), lamp=None, seed=0):
    """one car of 1939 from outside. frm = x from which it shows; faces = ((x, figure, dress), ..) behind its windows"""
    x0, x1, d, g = X(u0), X(u1), D0 + .05, G('car 1939')
    lo = x0 if frm is None else max(x0, X(frm) - .55)
    cr, bl = paint(CREAMY, .18, .02, .04, coat=.4), paint(SEABLUE, .16, .02, .04, coat=.5)
    au, br, oak = flat('#e2a63c', .28, .5, .55), brass(), wood('#a8693a', .35, .35, .1)
    dk, fl = flat('#2c2a30', .7), .02
    zs, zh = 1.20, 2.12                                                 # sill and head of the windows
    ws, ds = [X(u0 + c) for c in WINDOWS], [X(u0 + c) for c in DOORS]
    hw, dw = .60, .58
    out = lambda a, b: b > lo
    dz = [(c - dw, c + dw, fl, 2.18) for c in ds if out(0, c + dw)]
    wz = [(c - hw, c + hw, zs, zh) for c in ws if out(0, c + hw)]
    g.holes(lo, x1, zb + .10, 1.02, [(a, b, fl, 1.02) for a, b, _, _ in dz], d, d + .07, bl)
    g.holes(lo, x1, 1.02, ze, [(a, b, 1.02, e) for a, b, _, e in dz] + wz, d, d + .07, cr)
    ed = [lo] + [q for a, b, _, _ in dz for q in (a, b)] + [x1]
    if ed[1:2] and ed[0] > ed[1]:
        ed = ed[2:]
        ed[0] = max(lo, ed[0])
    for a, b in zip(ed[::2], ed[1::2]):
        g.box(a, b, d - .03, d, .985, 1.055, au)                        # one gold line, all the way to the sea
        g.box(a, b, d - .012, d, -.02, .03, au)
        g.box(a, b, d - .02, d, 1.09, 1.11, bl)
    g.box(lo, x1, d - .05, d + .02, ze - .10, ze - .03, au)
    g.box(lo, x1, d - .03, d + .02, 2.25, 2.275, bl)
    q = lo + .1                                                         # rivets, polished
    while q < x1 - .05:
        for z in (zb + .18, .93):
            if not any(a - .05 < q < b + .05 for a, b, _, _ in dz) or z < 0:
                g.lathe([(.020, 0), (.013, -.012), (0, -.016)], q, d, z, au, 6, 'y')
        q += .24
    roof = [(d - .04, ze - .03), (d + .10, ze + .10), (d + .36, ze + .27), (d + WIDE / 2 - .35, zt - .03), (d + WIDE / 2, zt), (d + WIDE, ze)]
    g.prism(roof + [(d + WIDE, ze - .06), (d - .04, ze - .06)], lo, x1, flat('#e8dcc0', .45))
    n = 13
    for i in range(n + 1):
        q = x0 + (x1 - x0) * i / n
        if q > lo:
            for a, b in zip(roof[:4], roof[1:5]):
                g.rod((min(q, x1 - .03), a[0], a[1] + .012), (min(q, x1 - .03), b[0], b[1] + .012), .022, flat('#cdbf9e', .5), 5)
    for i in range(6):                                                  # ventilators, seven of them in brass
        q = x0 + (x1 - x0) * (i + .5) / 6
        if q > lo + .2:
            g.lathe([(.10, 0), (.10, .10), (.17, .12), (.15, .19), (0, .22)], q, d + .72, zt - .10, br, 14)
    back = d + 1.9                                                      # inside: lamps on, cane seats, straps
    g.quad(lo, x1 - .06, fl, 2.5, back, roomwall('#e4c890', '#ffdc98', 1.0, fl, 2.5))
    g.quadz(lo, x1 - .06, d + .07, back, fl, flat('#7a5a3c', .6))
    g.box(x1 - .08, x1, d + .07, back, zb + .1, ze, cr)
    for c in ws:
        if c + hw > lo:
            g.box(max(lo, c - .62), min(c + .62, x1 - .1), back - .5, back - .02, .45, 1.30, cloth('#2a6f88', None, .12, .8))
            g.box(max(lo, c - .62), min(c + .62, x1 - .1), back - .52, back, 1.30, 1.36, oak)
            g.quad(c - .42, c + .42, 1.62, 2.02, back - .02, flat('#c9dfe0', .3))
            for k in (-.36, .36):
                g.tube([(c + k, d + 1.15, 2.4), (c + k, d + 1.15, 2.05)], .013, flat('#6a4026'), 5)
                g.tube([(c + k + .07 * math.sin(t), d + 1.15, 1.98 + .075 * math.cos(t)) for t in (j * math.pi / 5 for j in range(11))], .013, flat('#fff4dc', .3), 5, False)
            g.ball(c, d + 1.0, 2.12, .075, emit('#ffe6b0', 4, 2.2), 10)
    for a, b, z0, z1 in wz:                                             # window: oak frame, a small pane above that opens
        for p, q, e, f in ((a, a + .05, z0, z1), (b - .05, b, z0, z1), (a, b, z0, z0 + .05), (a, b, z1 - .05, z1), (a, b, z1 - .29, z1 - .255)):
            g.box(p, q, d + .012, d + .06, e, f, oak)
        g.box(a - .05, b + .05, d - .035, d, z0 - .035, z0, br)
        r_ = .03
        g.poly([(a + .10, d + .055, z0 + .08), (a + .24, d + .055, z0 + .08), (a + .52, d + .055, z1 - .32), (a + .38, d + .055, z1 - .32)], glint())
    for a, b, z0, z1 in dz:
        c = (a + b) / 2
        for p, q in ((a, c - .012), (c + .012, b)):
            g.holes(p, q, z0, 1.02, [], d + .035, d + .07, bl)
            g.holes(p, q, 1.02, z1, [(p + .09, q - .09, 1.18, z1 - .12)], d + .035, d + .07, cr)
            g.box(p + .05, q - .05, d + .022, d + .035, .06, .34, br)
        g.box(c - .012, c + .012, d + .045, d + .07, z0, z1, dk)
        for k in (-1, 1):
            g.tube([(c + k * (dw + .10), d - .01, .55), (c + k * (dw + .10), d - .07, .60), (c + k * (dw + .10), d - .07, 1.50), (c + k * (dw + .10), d - .01, 1.55)], .018, br, 7)
        g.box(a - .05, b + .05, d - .14, d + .02, -.06, -.015, oak)
    for q in np.arange(x0 + .9, x1, 2.05):                              # wheels in the shade
        if q > lo:
            g.lathe([(.32, .02), (.32, -.05), (.10, -.07), (0, -.07)], q, d + .30, zb + .22, dk, 20, 'y')
    g.box(lo, x1, d + .35, d + .6, zb, zb + .35, dk)
    g.build()
    # LINE 4 under the windows between two doors, THE SEA towards the nose or the tail
    for c, t, w in ((35, 'LINE 4', 1.2), (185 - 24 * (seed == 1), 'THE SEA', 1.75), (335, 'LINE 4', 1.2)):
        if X(u0 + c) - w / 2 > lo:
            geo.text(t, X(u0 + c), .50, .31, flat('#f3bd52', .3, .5, .3), 'AbrilFatface-Regular.ttf', y=d - .03, ext=.018, bev=.003, name='letters sharp', width=w)
    if frm is None or X(frm) < x1 - 1.5:
        for c in ((lo + x1) / 2,):
            o = geo.light('AREA', (c, d + .9, 2.42), 34 * (x1 - lo), '#ffdca0', x1 - lo - .4, (0, 0, 0), size_y=.8)
            o.visible_glossy = False
    for u, who, dress, *mo in faces:
        if u0 < u < u1 and X(u) > lo:
            m = mo[0] if mo else {}
            geo.person(who, X(u) + m.get('dx', 0.), d + .55, m.get('z', .16), m.get('anim', 'idle'), m.get('i', 0), m.get('flip', False), dress=dress, glow=.5)
    if lamp and X(lamp) > lo:
        cup(X(lamp), d)


@cached
def glint():
    s = Sh('glint')
    return s.pbr((1., 1., .95), .1, alpha=.16, emit=(1., 1., .95), estr=.35)


def cup(x, d):
    """the lamp that has been on since 1939 has company: a cup, and a pair of white gloves, folded"""
    g = G('cup')
    w = flat('#fffaf0', .25)
    g.lathe([(.045, 0), (.08, .02), (.088, .11), (.075, .11), (.05, .03), (0, .03)], x - .34, d + .16, 1.25, w, 14)
    g.lathe([(.12, .0), (.13, .015), (0, .012)], x - .34, d + .16, 1.243, w, 16)
    g.box(x + .22, x + .50, d + .10, d + .24, 1.25, 1.285, w)
    g.box(x + .25, x + .48, d + .11, d + .23, 1.288, 1.32, flat('#ece6da', .8))
    g.build()


# ================================================================================================= the bow
def bow(K, u, y, size=1., phase=0., tails=True, loops=True, pap=None):
    """satin, 58 units across, knot at (u, y). Its ends reach the track; one of them is ironed flatter than the other"""
    x, d = X(u), D0 - .20
    z, m, g = Z(y, d), satin(), G('bow')
    if loops:
        def loop(sd, L, H, up, bulge, tilt, back):
            ca, sa = math.cos(tilt), math.sin(tilt)

            def f(a, b):                                                # a along the ribbon: out in front, back behind; b across it
                t = math.pi * a
                r_ = L * math.sin(t) ** .72
                h = H * (.20 + .80 * math.sin(t) ** .55)
                pin = (1 - math.sin(t)) ** 2
                yy = -bulge * math.sin(2 * t) * (1.05 if a < .5 else .75) - .035 * pin * math.cos(b * 5 * math.pi)
                yy += .030 * math.cos(b * 3 * math.pi + 1.) * math.sin(t) ** .5
                zz = (b - .5) * h
                yy, zz = yy * ca - zz * sa, yy * sa + zz * ca           # leans towards the viewer, so that one looks into it from above
                rr = r_ * (1 - .10 * (2 * b - 1) ** 2)
                cu, su = math.cos(up), math.sin(up)
                return (x + sd * (rr * cu - zz * su), d + back + yy, z + rr * su + zz * cu)
            g.sheet(f, 44, 16, m)
        k = size
        loop(-1, .98 * k, .82 * k, .56, .24, .50, .10)
        loop(1, .94 * k, .80 * k, .60, .24, .50, .10)
        loop(-1, 1.16 * k, .92 * k, -.02, .30, .42, -.04)
        loop(1, 1.14 * k, .90 * k, .02, .30, .42, -.04)

        def knot(a, b):
            t, q = 2 * math.pi * a, (b - .5)
            r_ = .17 + .03 * math.cos(b * 6 * math.pi)
            return (x + q * .36 * (1 + .25 * math.cos(t)), d - .20 + r_ * -math.cos(t) * .9, z + .215 * math.sin(t))
        g.sheet(knot, 24, 14, m)
    if tails:
        for sd, L, amp, w in ((-1, 2.05, .012, .40), (1, 2.12, .055, .42)):       # the left one is the one that has been ironed
            def f(a, b, sd=sd, L=L, amp=amp, w=w):
                q = (b - .5) * w * (.45 + .55 * min(1., a * 3))
                cutv = .16 * (1 - abs(2 * b - 1)) if a > .93 else 0.    # swallow tail
                zz = z - .06 - a * (L - .0) + cutv * (a - .93) / .07
                xx = x + sd * (.10 + .62 * a ** .8 + (amp * 1.5) * math.sin(a * 6.5 + phase)) + q
                yy = d - .12 + .10 * a + amp * math.sin(a * 8 + b * 1.2 + phase) - amp * .8 * math.cos(b * 2 * math.pi)
                return (xx, yy, zz)
            g.sheet(f, 40, 10, m)
    return g.build()


def band(K, p, u, w=.34):
    """the ribbon under the bow, once around the car"""
    g = G('ribbon band')
    H = len(p.sec) - 1
    p.patch(g, X(u) - w / 2, X(u) + w / 2, 0, H, satin(), .030, 5, H)
    g.build()


def band_bare(K, u, zb, ze, zt, w=.34):
    """the same ribbon when there is no paper left under it"""
    g, d, m = G('ribbon band'), D0 + .0, satin()
    pts = [(d + .02, zb + .05), (d - .02, zb + .2), (d - .02, ze - .06), (d + .06, ze + .10), (d + .36, ze + .32), (d + WIDE / 2, zt + .05)]
    n = len(pts) - 1

    def f(a, b):
        i = min(int(b * n), n - 1)
        t = b * n - i
        return (X(u) + (a - .5) * w, pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t)
    g.sheet(f, 4, n * 4, m)
    g.build()


# ================================================================================================= the whole train
class Train:
    papers = ()

    def at(s, u, y, lift=.03):
        for p in s.papers:
            if p.u0 <= u <= p.u1:
                return p.p(X(u), p.row(y), lift)
        return (X(u), D0 + .02, Z(y, D0))


def train(K, u0=430, u1=1180, y0=78, y1=180, state='wrapped', cut=None, faces=(), lamp=None, bow_at=(468, 116)):
    """two cars in brown paper from u0 to u1; y0 = crest of the roof, y1 = foot. state wrapped, open (bare from x cut on) or faces (all bare). faces = who looks out:
    (x, figure, dress[, dict(anim, i, z, flip)]). lamp = x of the window with the cup. The ends of the bow are the caller's (bow(tails=True) in an animation)"""
    zb = Z(y1, D0) + .05
    zt = Z(y0, D0 + WIDE / 2)
    ze = zt - .46
    cut = u1 if state == 'wrapped' else u0 if state == 'faces' else (cut or u0 + 570)
    t, mid = Train(), (u0 + u1) / 2
    k, ps = (u1 - u0) / 750, []
    for i, (a, b) in enumerate(CARS):
        a, b = u0 + (a - 430) * k, u0 + (b - 430) * k
        if cut < b:
            bare(K, a, b, zb, ze, zt, None if cut <= a else cut, faces, lamp, i)
        if cut > a:
            p = Paper(a, b, _outline(zb, ze, zt, D0, WIDE), 11 + i, cut if cut < b else None)
            p.build(f'paper {i}')
            p.tie(i)
            ps.append(p)
    g = G('gangway')                                                    # between the cars, and the bed below
    g.box(X(u0 + 368), X(u0 + 382), D0 + .5, D0 + 1.7, zb + .3, ze - .1, flat('#5a4334', .9))
    if ps and cut > 700:
        g.tube([(X(u0 + 366), D0 + .25, .9), (X(u0 + 375), D0 + .2, .72), (X(u0 + 384), D0 + .25, .9)], .024, twine(), 6)
    g.build()
    t.papers = ps
    if bow_at:
        if ps and ps[0].u0 <= bow_at[0]:
            band(K, ps[0], bow_at[0])
        else:
            band_bare(K, bow_at[0], zb, ze, zt)
        bow(K, *bow_at, tails=False)
    return t


@art2d.cached
def label_png(lines=('DO NOT OPEN', 'UNTIL', 'SEPTEMBER 2'), w=420, h=230, bg='#fffaec', fg='#1c1a22', font='PermanentMarker-Regular.ttf', hole=True, seed=0):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = 34 if hole else 6
    d.polygon([(c, 3), (w - 4, 3), (w - 4, h - 4), (c, h - 4), (3, h - 4 - c), (3, c)], fill=bg, outline='#b89a6a', width=5)
    if hole:
        d.ellipse((16, h / 2 - 13, 42, h / 2 + 13), fill='#c03a2c')
        d.ellipse((23, h / 2 - 6, 35, h / 2 + 6), fill='#3a2a22')
    a = 46 if hole else 12
    k = (h - 22) / len(lines)
    for i, t in enumerate(lines):
        d.text(((a + w - 14) / 2, 11 + k * (i + .5)), t, font=art2d.fit(d, t, font, w - a - 22, k * 1.02), fill=fg, anchor='mm')
    return im


def sheet_parcel(K):
    """the train in its paper; the last third unwrapped"""
    train(K, 430, 1180, 78, 180, 'open', cut=900)
