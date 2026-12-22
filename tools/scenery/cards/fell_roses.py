"""HE WAS PRUNING. Ambrose Fell's back garden, late gold afternoon.
Rose trees as straight as a row of figures, a lawn mown in stripes, and across the stripes two long shadows of people who stand outside the
picture and have caps on. He has just cut the best rose of them all down to a stump; the shears lie where they fell.
Who looks twice: the cap on the gatepost, the blue lamp of a car behind the wall, the label of the stump (PRIDE OF AMBROSE), the packed bag
behind the rose trees."""
import math
import random

from PIL import Image

from cards.quill_plate import BEBAS, MARK, SERIF, Turn, words
from kit import art2d
from kit.arch import *
from scn import core, geo, rig
from scn.all import *

DISTRICT, MOOD, FOOT, WIDTH, LAYERS = 'old_quarter', None, 196., 320., []
VIEW = (92., 236., 142., 232.)
LOOK = dict(exposure=1.10, white=6., sat=1.12, contrast=1.09, lift='#160c12', gain='#fffaf0', shadow_tint='#3a4a80', light_tint='#ffc87a', tint=.09, bloom=.42, ink='#1c1220')
PRINT = dict(warm=.025)
SUN = (-.18, .85, -.34)
SOIL = '#5a3c30'


def light(K):
    rig.sky('#7a94d0', '#d8c4b8', '#6a6a58', .50)
    geo.light('AREA', (X(150), -11., 5.), 95, '#ffeedd', 6., (math.radians(68), 0, 0), 4.)
    geo.sun(SUN, 7.0, '#ffcf98', .7)


def rose(g, x, y, z, R, a, b):
    """a full rose, seen from the front"""
    g.ball(x, y, z, R * .74, b, 9)
    for k in range(5):
        t = math.pi / 2 + k * 2 * math.pi / 5
        g.ball(x + math.cos(t) * R * .52, y - R * .30, z + math.sin(t) * R * .50, R * .56, a, 9, ry=R * .34)
    for k in range(3):
        t = .5 + k * 2 * math.pi / 3
        g.ball(x + math.cos(t) * R * .24, y - R * .62, z + math.sin(t) * R * .24, R * .36, (b, a)[k % 2], 8, ry=R * .22)
    g.ball(x, y - R * .86, z, R * .16, b, 7)


REDS = (('#e0485a', '#b02840'), ('#f4a0a8', '#d86a80'), ('#fbe9c8', '#e8c088'), ('#e0485a', '#b02840'))


def standard(name, u, y, kind, r, h=1.36, R=.30):
    """a rose tree: a straight stem, a perfect ball, nine roses in their places"""
    x, d = X(u), D(y)
    g = G(name + ' noink')
    g.tube([(x, d, 0.), (x, d, h - R * .7)], .024, wood('#6a4a30', .6, .4, .2), 8)
    g.ball(x, d, h, R * .84, flat('#2c5a34', .9), 16)
    lf = leaf('#3a7a3c', '#6aa04a')
    for _ in range(330):
        a, b = r.uniform(0, 2 * math.pi), math.asin(r.uniform(-1, 1))
        rr = R * r.uniform(.86, 1.02)
        c = (x + rr * math.cos(a) * math.cos(b), d + rr * math.sin(a) * math.cos(b), h + rr * math.sin(b))
        t, s = r.uniform(0, 6.3), r.uniform(.032, .05)
        e = (math.cos(t) * s, -abs(r.uniform(.2, .7)) * s, math.sin(t) * s)
        f_ = (-math.sin(t) * s * .55, r.uniform(-.3, .3) * s, math.cos(t) * s * .55)
        g.poly([tuple(p - q for p, q in zip(c, e)), tuple(p - q for p, q in zip(c, f_)), tuple(p + q for p, q in zip(c, e)), tuple(p + q for p, q in zip(c, f_))], lf)
    g.build()
    g = G(name + ' roses')
    a, b = (paint(c, .7, 0., .05) for c in REDS[kind])
    for i, (p, q) in enumerate(((0, 0), (-.62, .1), (.62, .08), (-.32, .62), (.34, .60), (-.34, -.56), (.33, -.55), (0., -.92 + .0), (0., .95))):
        k = math.sqrt(max(0., 1 - p * p - q * q))
        rose(g, x + p * R, d - k * R * .96 - .02, h + q * R * .94, .072, a, b)
    g.build()
    g = G(name + ' foot')
    g.lathe([(.16, 0.), (.12, .05), (.03, .07)], x, d, .0, flat('#4a3028', .9), 14)
    g.build()


def figure(x, y, wide, hips):
    """somebody with a cap, square to the sun; only the shadow is wanted"""
    g, m = G('law'), flat('#000000')
    c, n = -SUN[1], SUN[0]                                                     # along the shoulder line: at right angles to the light on the ground
    L = math.hypot(c, n)
    P = lambda a, z: (x - a * c / L, y + a * n / L, z)
    f = lambda pts: g.poly([P(a * wide, z) for a, z in pts], m)
    f([(-.21, 0.), (-.05, 0.), (0., .82), (-.20, .86)])
    f([(.05, 0.), (.21, 0.), (.20, .86), (0., .82)])
    f([(-.21, .80), (.21, .80), (.27, 1.36), (.12, 1.46), (-.12, 1.46), (-.27, 1.36)])
    if hips:
        for s in (-1, 1):
            f([(s * .24, 1.38), (s * .52, 1.10), (s * .46, 1.04), (s * .20, 1.24)])
            f([(s * .52, 1.12), (s * .20, .90), (s * .18, .98), (s * .44, 1.14)])
    else:
        for s in (-1, 1):
            f([(s * .25, 1.38), (s * .34, 1.0), (s * .33, .70), (s * .24, .70), (s * .22, 1.2)])
    g.poly([P(.165 * math.cos(t), 1.63 + .18 * math.sin(t)) for t in (2 * math.pi * i / 18 for i in range(18))], m)
    g.poly([P(a, z) for a, z in ((-.20, 1.72), (.20, 1.72), (.27, 1.90), (.12, 1.97), (-.12, 1.97), (-.27, 1.90))], m)
    o = g.build()
    shadow_only([o])


def build(K):
    r = random.Random(12)
    # ---- beyond the wall: gold air, a roof or two, and a car that has stopped very quietly
    g = G('air noink')
    g.quad(X(60), X(270), Z(210, 9.), Z(120, 9.), 9., emit('#ffd6a0', 1.3, 1.0))
    g.build()
    g = G('far noink')
    for u, w, y, c in ((133, 26, 151, '#c89a86'), (196, 30, 149, '#c09282')):
        a, b, zz = X(u - w / 2), X(u + w / 2), Z(y, 7.)
        g.quad(a, b, zz - 3., zz, 7.2, emit(c, 1., .92))                       # far off in the gold air: painted, not lit
        ro = emit(shade(c, -.28), 1., .92)
        g.poly([(a - .2, 7.0, zz), (b + .2, 7.0, zz), (b - .9, 7.0, zz + .85), (a + .9, 7.0, zz + .85)], ro)
        g.quad(b - 1.5, b - 1.2, zz + .3, zz + 1.2, 7.1, emit(shade(c, -.40), 1., .92))
    lf = leaf('#7a8a50', '#a8a45c')
    for u, y, R in ((113, 160, .50), (121, 163, .45), (154, 161, .5), (163, 156, .62), (173, 161, .5), (219, 158, .6), (229, 152, .75), (240, 158, .6)):
        zz = Z(y, 6.)
        g.ball(X(u), 6., zz, R * .9, flat('#74804a', .9), 14)
        for _ in range(230):
            a, b, s = r.uniform(0, 6.283), math.sqrt(r.random()) * R * 1.08, .085
            px, pz, t = X(u) + b * math.cos(a), zz + b * math.sin(a), r.uniform(0, 6.283)
            c, n = math.cos(t) * s, math.sin(t) * s
            g.poly([(px - c, 5.2, pz - n), (px + n * .5, 5.2, pz - c * .5), (px + c, 5.1, pz + n), (px - n * .5, 5.1, pz + c * .5)], lf)
    g.build()
    g, zc = G('car'), Z(158.6, .7)
    g.box(X(188) - .55, X(188) + .55, .5, .9, zc - .10, zc - .045, paint('#e8e8ec', .3, .05, .1))
    g.box(X(188) - .22, X(188) + .22, .62, .76, zc - .045, zc - .02, chrome())
    dome = [(X(188) + .20 * math.cos(t), zc - .02 + .19 * math.sin(t) ** .6) for t in (math.pi * i / 12 for i in range(13))]
    g.slab(dome, .62, .76, emit('#2a62ff', 3., 1.5))
    g.slab([(X(188) + (a - X(188)) * .34 - .05, zc + (b - zc) * .62) for a, b in dome], .60, .615, emit('#cfe4ff', 3., 1.6))
    g.build()
    K.glow(188, 156, 15, '#4a80ff', .30)
    # ---- the wall, its coping, the corner of the house
    zw = Z(164)
    g = G('wall')
    g.box(X(80), X(204), 0., .22, 0., zw, brick('#b0644a', '#94503e', '#c8a890', grime=.4))
    g.box(X(80), X(204), -.05, .27, zw, zw + .09, stone('#d8c8a8', .8, .4))
    g.build()
    g = G('house')
    wh, tr = paint('#f2e6cc', .6, .08, .2), paint('#3f6a5a', .4, .1, .2)
    hx = X(108)
    for i in range(24):
        g.prism([(-.62, i * .135), (-.60, i * .135 + .135), (-.4, i * .135 + .135), (-.4, i * .135)], X(70), hx, wh)
    g.box(hx - .10, hx + .02, -.65, .4, 0., 3.3, paint('#fbf2dc', .5, .05, .15))
    g.box(X(70), hx + .03, -.66, .4, 0., .22, stone('#b8a890', .8, .4))
    g.box(X(80), X(99), -.66, -.6, Z(177, -.62), Z(146, -.62), paint('#fbf2dc', .5, .05, .15))
    g.box(X(80), X(97), -.672, -.655, Z(175, -.62), Z(148, -.62), emit('#ffd890', 1.1, .9))
    g.box(X(97.8), X(103), -.68, -.62, Z(177, -.62), Z(146, -.62), tr)
    g.build()
    # ---- the gate: stone post, open leaf, the cap
    px, py = X(216), D(201)
    st = stone('#d4c4a4', .8, .45, .25)
    g = G('post')
    g.box(px - .24, px + .24, py - .22, py + .22, 0., 1.20, st)
    g.box(px - .30, px + .30, py - .28, py + .28, 0., .16, st)
    g.box(px - .30, px + .30, py - .28, py + .28, 1.20, 1.29, st)
    g.box(X(240), X(262), py - .22, py + .22, 0., 1.29, st)
    w = paint('#f6ecd4', .5, .1, .2)
    for i in range(6):
        x = X(223) + i * .135
        g.slab([(x - .04, .10), (x + .04, .10), (x + .04, .92 + .03 * i), (x, .99 + .03 * i), (x - .04, .92 + .03 * i)], py - .02, py + .02, w)
    for z in (.30, .74):
        g.box(X(221), X(223) + .78, py + .02, py + .05, z - .035, z + .035, w)
    g.build()
    cap(px - .01, py - .06, 1.29)

    # ---- lawn in stripes, the bed, the edge drawn with a ruler
    g = G('lawn noink flat')
    la, lb = carpet('#7aa648', None, .5, .98, .15), carpet('#6b9a45', None, .5, .98, .15)
    ye, y0 = D(207.5), D(250)
    for i in range(-6, 16):
        a, sk = X(92) + i * .74, -1.9
        g.poly([(a - sk, y0, 0.), (a + .74 - sk, y0, 0.), (a + .74, ye, 0.), (a, ye, 0.)], (la, lb)[i % 2])
    g.build()
    g = G('path noink')
    g.box(X(205), X(262), D(207.4), .6, -.05, .004, gravel('#d8b888', 9.))
    g.build()
    g = G('bed noink')
    g.box(X(80), X(203), ye, 0., -.05, .035, gravel(SOIL, 14., .5))
    g.build()
    g = G('edge')
    g.box(X(80), X(262), ye - .10, ye, -.02, .06, stone('#efe4cc', .7, .2))
    g.build()

    # ---- the row
    for i, (u, k) in enumerate(((118.5, 0), (134.5, 1), (150.5, 2), (182.5, 0), (198.5, 1))):
        standard('rose tree%d' % i, u, 203.5, k, r)
    stump(X(166.5), D(203.5))
    label(X(166.5) + .02, D(207.0), ('PRIDE OF', 'AMBROSE'), .62)
    label(X(134.5), D(207.0), ('LADY', 'DIVIDEND'), .56)
    label(X(198.5), D(207.0), ('OLD', 'MONEY'), .50)
    # the bag that has been packed since Tuesday
    g = G('bag')
    bx, by, le = X(126.5), D(201.2), paint('#8a5230', .5, .2, .2)
    g.box(bx - .30, bx + .30, by - .10, by + .10, .035, .46, le)
    for s in (-.18, .18):
        g.box(bx + s - .025, bx + s + .025, by - .108, by, .035, .465, paint('#5a3220', .5, .2, .2))
    g.tube([(bx - .09, by, .46), (bx - .08, by, .53), (bx + .08, by, .53), (bx + .09, by, .46)], .017, paint('#5a3220', .5, .2, .2), 7)
    g.build()

    # ---- he, and what he has let go of
    person('fell', X(152), D(215), 0., 'carry', 0, glow=.08, tint='#f2e6dc')
    shears(X(149), D(224.5))
    g = G('cut')
    a, b = (paint(c, .7, 0., .05) for c in ('#ffd23a', '#e89a20'))
    x, y = X(165), D(226)
    rose(g, x, y, .10, .125, a, b)
    g.tube([(x + .05, y, .07), (x + .30, y + .10, .03), (x + .48, y + .16, .02)], .012, flat('#4a7a3a', .8), 6)
    g.build()
    g = G('leaf noink')
    g.leaves(x + .28, y + .08, .02, .10, .05, leaf('#3a7a3c', '#6aa04a'), 5, .07)
    for i in range(7):
        g.ball(x + r.uniform(-.5, .4), y + r.uniform(-.5, .4), .012, .030, a, 6, rz=.010, ry=.05)
    g.build()
    can(X(111), D(216.5))

    figure(X(200), D(247), 1.18, True)
    figure(X(224), D(245), .96, False)

    # ---- in front, cut off by the edge: more of the same, but nearer
    g, d = G('front noink'), D(240)
    for dx, z, R in ((-.35, .42, .36), (.12, .20, .34), (.45, -.02, .28)):
        g.ball(X(95) + dx, d, z, R * .86, flat('#2c5a34', .9), 14)
        g.leaves(X(95) + dx, d - .16, z - R * .8, R * .95, R * 1.7, leaf('#3a7a3c', '#6aa04a'), 90, .085)
    g.build()
    g = G('front roses')
    a, b = (paint(c, .7, 0., .05) for c in REDS[0])
    for u, z in ((92, .74), (101, .50), (109, .25), (95, .36)):
        rose(g, X(u), d - .42, z, .135, a, b)
    g.build()


def stump(x, y):
    """the best of them all"""
    g, m = G('stump'), wood('#6a4a30', .6, .4, .2)
    g.lathe([(.16, 0.), (.12, .05), (.03, .07)], x, y, .0, flat('#4a3028', .9), 14)
    g.tube([(x, y, 0.), (x, y, .60)], .030, m, 10)
    g.tube([(x - .0, y - .002, .60), (x + .0, y - .002, .612)], .031, flat('#f0dca8', .8), 10)
    g.tube([(x, y, .42), (x + .09, y - .01, .52)], .012, flat('#4a7a3a', .8), 6)
    g.poly([(x + .09, y - .02, .52), (x + .13, y - .02, .50), (x + .19, y - .02, .56), (x + .13, y - .02, .58)], flat('#6aa04a', .8))
    g.build()


def label(x, y, rows, w):
    g = G('label')
    g.box(x - .015, x + .015, y, y + .02, 0., .20, wood('#c8a068', .4, .2, .2))
    g.box(x - w / 2, x + w / 2, y - .02, y, .12, .40, paint('#fbf4e0', .4, .05, .1))
    g.build()
    geo.card(words(rows, 300, 140, fg='#2a3a2c', f=SERIF), x, .26, w * .98, .27, y=y - .024, name='card sharp')


def shears(x, y):
    """garden shears, open, on the grass"""
    g, sv, hd = G('shears'), metal('#dfe4ea', .22, 0., .05), paint('#d8402c', .35, .05, .1)
    z = .035
    for s in (-1, 1):
        a = s * .26
        c, n = math.cos(a), math.sin(a)
        P = lambda p, q: (x + p * c - q * n, y + (p * n + q * c) * 2.2, z + (.02 if s > 0 else 0.))
        g.poly([P(0., -.03), P(.44, -.012), P(.46, .010), P(.08, .055), P(0., .03)][::1], sv)
        g.poly([(p, q, w - .012) for p, q, w in (P(0., -.03), P(.44, -.012), P(.46, .010), P(.08, .055), P(0., .03))], flat('#5a6068'))
        g.tube([P(0., 0.), P(-.16, 0.)], .016, sv, 7)
        g.tube([P(-.16, 0.), P(-.46, 0.)], .034, hd, 10)
    g.ball(x, y - .02, z + .03, .028, brass(), 9)
    g.build()


def can(x, y):
    g, m = G('can'), paint('#4a8a8a', .4, .2, .25, metal=.1)
    g.lathe([(0., 0.), (.20, 0.), (.21, .02), (.19, .36), (.20, .38), (.17, .38), (.15, .32), (0., .32)], x, y, 0., m, 22)
    g.tube([(x + .17, y, .10), (x + .32, y, .26), (x + .45, y, .46)], [.040, .030, .022], m, 10)
    g.lathe([(.022, 0.), (.075, -.07), (.0, -.075)], x + .47, y - .0, .50, m, 14, 'y')
    g.tube([(x - .19, y, .30), (x - .36, y, .34), (x - .36, y, .14), (x - .20, y, .08)], .017, m, 8)
    g.tube([(x - .14, y, .37), (x - .05, y, .54), (x + .10, y, .52), (x + .17, y, .36)], .017, m, 8)
    g.build()


def cap(x, y, z):
    """a policeman's cap, hung where a gentleman would have a stone pineapple"""
    k, nv, dk = 1.45, paint('#2a3c86', .8, 0., .05), paint('#14182c', .2, 0., .02, coat=.5)
    g = G('cap')
    n0 = len(g.v)
    g.lathe([(.135, .0), (.14, .065), (.20, .125), (.205, .145), (.17, .165), (0., .175)], 0., 0., 0., nv, 28)
    g.lathe([(.142, .005), (.146, .055), (.13, .06)], 0., 0., 0., dk, 28)
    g.sheet(lambda a, b: ((.145 + .085 * b) * math.sin((a - .5) * 2.3), -(.135 + .115 * b) * math.cos((a - .5) * 2.3), .018 - .035 * b), 14, 3, dk)
    g.ball(0., -.172, .105, .034, paint('#f4c23a', .25, 0., 0., metal=.4), 12, ry=.014)
    c, n = math.cos(-.10), math.sin(-.10)
    g.v[n0:] = [(x + k * (a * c - e * n), y + k * b, z + .03 + k * (a * n + e * c)) for a, b, e in g.v[n0:]]
    g.build()
