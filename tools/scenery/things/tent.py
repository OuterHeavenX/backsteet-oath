"""The things of the Big Top (make.py thing tent [names]). Sizes and anchors: docs/after_hours/7_names.md. Built in screen units round the anchor (a right, b into the
picture, c up), U() turns them into metres at the end.

pancake       middle. 0 the good side with its butter, 1 on edge, 2 the brown side, which has a face
pan           the END OF THE HANDLE is the anchor, the pan lies to the right of it
tuna          middle. 0 flying, nose to the right, 1 lying, one eye on whoever comes
tuna_crate    foot. 0 on its side, 1 on its edge (an eighth of a turn); tail and head look out
pie_splash    middle of the face. 0 the tin arrives, 1 spreads, 2 slides, 3 drops
peanuts, coin_hat, corner_stool, bouquet (3 kinds)       foot
molehill      foot. 0 grows, 1 stands, 2 has fallen in
trampoline    foot. 0 at rest, 1 pressed, 2 overshooting
trapeze       middle of the bar; the ropes end 96 units over it at a = -17.5 and +17.5 and can be drawn on from there
harold_box    foot. 0 asleep, 1 awake"""
import math
import random

import bpy
from mathutils import Matrix, Vector

from kit import fair as fa
from kit import props_a4 as a4
from kit.arch import *
from scn import geo
from scn.all import *
from things import fair as tf

BUNGEE, SLAB, NARROW, MARK, RYE = tf.BUNGEE, tf.SLAB, tf.NARROW, tf.MARKER, 'Rye-Regular.ttf'
TAU, PI, UP = 2 * math.pi, math.pi, 26.63
C = fa.lum


def U(K, g, build=True):
    x, y = X(K.u), D(K.y)
    g.v[:] = [(x + a / 28, y + b / 28, c / UP) for a, b, c in g.v]
    return g.build() if build else None


def rot(g, start, deg, axis='y', at=(0, 0, 0)):
    """axis y: in the plane of the picture, positive = its top goes to the right; x: positive = its top comes towards us; z: round its upright axis"""
    m, p = Matrix.Rotation(math.radians(deg), 3, axis.upper()), Vector(at)
    g.v[start:] = [tuple(m @ (Vector(q) - p) + p) for q in g.v[start:]]


def say(K, t, a, c, h, col, b, font=BUNGEE, w=None, r=0., k=.3):
    """words h units high, their middle at (a, c), b units deep"""
    tf.words(t, X(K.u) + a / 28, c / UP, h / UP, col, D(K.y) + b / 28, font, math.radians(r), w / 28 if w else None, k=k)


def lamp(K, c=0., p=14, col='#ffe6c0', s=.7, dx=-1.0, dy=-2.0, dz=1.35):
    tf.key(X(K.u), D(K.y), c / UP, p, col, s, dx, dy, dz)


def disc(g, a, b, c, r, m, n=14, t=.25, axis='z'):
    g.lathe([(0, t), (r * .9, t), (r, 0)] if axis == 'z' else [(0, -t), (r * .9, -t), (r, 0)], a, b, c, m, n, axis)


def loft(g, rings, mat, n=20):
    """a body out of ellipses: rings = [(a, c, half height, half depth)], mat(share of the way round, 0 = top, .5 = bottom; ring)"""
    s = len(g.v)
    for i, (a, c, rz, ry) in enumerate(rings):
        p, q = rings[max(0, i - 1)], rings[min(len(rings) - 1, i + 1)]
        L = math.hypot(q[0] - p[0], q[1] - p[1]) or 1.
        nx, nz = -(q[1] - p[1]) / L, (q[0] - p[0]) / L
        for j in range(n):
            t = TAU * j / n
            g.v.append((a + nx * rz * math.cos(t), -ry * math.sin(t), c + nz * rz * math.cos(t)))
    for i in range(len(rings) - 1):
        for j in range(n):
            k = (j + 1) % n
            g.face([s + i * n + j, s + i * n + k, s + (i + 1) * n + k, s + (i + 1) * n + j], mat((j + .5) / n, i), True)
    for i in (0, len(rings) - 1):
        g.face([s + i * n + j for j in range(n)], mat(.25, i), False)


# ================================================================================================ Duke's kitchen
def pancake(K, i):
    g = G('pancake')
    gold, rim, brown, dark, pale = C('#f2b04a', .16), C('#ffe2a0', .20), C('#b0602a', .13), C('#8a4218', .10), C('#ffe9b4', .24)
    r = random.Random(3)
    edge = [(8.0 + .28 * math.sin(3 * t + 1) + .18 * math.sin(5 * t)) for t in (TAU * k / 30 for k in range(30))]
    bend = lambda a, b: .030 * (a * a if i == 1 else .35 * b * b)
    s = len(g.v)
    for z, q in ((-1.0, .90), (-.2, 1.), (.9, .95)):
        g.v += [(q * e * math.cos(TAU * k / 30), q * e * math.sin(TAU * k / 30), z) for k, e in enumerate(edge)]
    for j in range(2):
        for k in range(30):
            q = (k + 1) % 30
            g.face([s + j * 30 + k, s + j * 30 + q, s + j * 30 + 30 + q, s + j * 30 + 30 + k], rim, True)
    g.face([s + 60 + k for k in range(30)], gold)
    g.face([s + k for k in reversed(range(30))], brown)
    if i != 2:                                                   # the butter flies with it
        g.box(-2.2, 1.6, -1.8, 2.0, 1.0, 2.3, C('#fff08a', .34))
        for q, w in ((.3, 1.5), (2.2, 1.1), (3.9, 1.3)):
            g.lathe([(0, .5), (w, .4), (w, 0)], 3.4 * math.cos(q), 3.4 * math.sin(q), .95, C('#ffe880', .34), 12)
    else:
        for k in range(26):
            t, q = r.uniform(0, TAU), 7. * r.random() ** .5
            g.lathe([(0, -.10), (r.uniform(.5, 1.1), -.05), (0, 0)], q * math.cos(t), q * math.sin(t), -1.02, dark if k % 3 else C('#c87a38', .12), 8)
        for sd in (-1, 1):                                       # where the batter stayed pale
            g.lathe([(0, -.35), (1.25, -.30), (1.3, 0)], sd * 2.6, -2.0, -1.1, pale, 12)
        g.tube([(4.1 * math.cos(t), 4.3 * math.sin(t) - .3, -1.25) for t in (PI * .08 + PI * .84 * k / 12 for k in range(13))], .72, pale, 6)
    g.v[:] = [(a, b, c + bend(a, b)) for a, b, c in g.v]
    if i == 0:
        rot(g, 0, 38, 'x'), rot(g, 0, -9)
    elif i == 1:
        rot(g, 0, 7, 'x'), rot(g, 0, -62)
    else:
        rot(g, 0, -128, 'x'), rot(g, 0, 10)
    U(K, g)
    lamp(K, 0, 9)


def pan(K, i):
    g = G('pan')
    iron_, lip, red, wd = C('#3a3444', .10, .35), C('#a8a0b8', .16, .3), C('#d23a2e', .16, .35), C('#c8864a', .14)
    a, r = 18.6, 7.2
    g.lathe([(0, -3.3), (5.6, -3.3), (r - .3, -.4), (r, .1)], a, 0, 0, red, 34)
    g.lathe([(r, .1), (r + .15, .45), (r - .55, .45)], a, 0, 0, lip, 34)
    g.lathe([(r - .55, .45), (5.3, -2.3), (0, -2.3)], a, 0, 0, iron_, 34)
    g.lathe([(3.6, -2.25), (0, -2.2)], a - .6, .8, 0, C('#5a5266', .12, .2), 20)                     # where thirty years of pancakes have polished it
    g.tube([(a - r + .5, 0, -.6), (a - r - 1.6, 0, .4), (9.3, 0, .7)], [1.2, .8, .9], C('#8a8498', .14, .3), 8)
    g.tube([(9.6, 0, .7), (7, 0, .85), (3.5, 0, .5), (.6, 0, 0)], [1.05, 1.45, 1.35, 1.25], wd, 12)
    g.tube([(8.9, 0, .75), (8.3, 0, .78)], 1.6, C('#f0c040', .2), 12)
    g.ring(.2, 0, 0, .55, 1.15, -1.5, -1.2, C('#8a8498', .14), 14)
    rot(g, 0, 20, 'x')
    U(K, g)
    lamp(K, 0, 8)


# ================================================================================================ the Pikes' fish
def tuna(K, i, g=None, own=True):
    g = g or G('tuna')
    back, mid, belly, yel, dark, fin = C('#2f5f9e', .15, .25), C('#7fb0d4', .18, .22), C('#eaf2f4', .22, .22), C('#ffc83a', .24), C('#22355e', .12, .3), C('#3a6cac', .15, .3)
    #        a, half height
    prof = [(-17.5, .7), (-15, 1.1), (-11, 2.7), (-6, 4.9), (0, 6.4), (6, 6.7), (11, 6.0), (15, 4.6), (18.2, 2.9), (20.2, 1.3)]
    fine = []
    for k in range(len(prof) - 1):
        for j in range(3):
            t = j / 3
            u = t * t * (3 - 2 * t) * .4 + t * .6
            fine.append((prof[k][0] + (prof[k + 1][0] - prof[k][0]) * t, prof[k][1] + (prof[k + 1][1] - prof[k][1]) * u))
    fine.append(prof[-1])
    cz = (lambda a: .0115 * a * a - 1.6 + (.0002 * -(a ** 3) if a < 0 else 0)) if i == 0 else (lambda a: -.6 - .3 * math.cos(a / 9) + (.02 * (a + 10) * 1. if a < -10 else 0))
    q = 1. if i == 0 else .92
    loft(g, [(a, cz(a), h * q, h * .62) for a, h in fine], lambda s, j: (back if (s < .175 or s > .825) else mid if (s < .26 or s > .74) else belly), 24)
    P = lambda a, h, b: (a, b, cz(a) + h)
    S = lambda pts, b, m, t=.35: g.slab([(a, cz(max(-17.5, min(20, a))) + h) for a, h in pts], b - t, b + t, m)
    z0 = cz(-17)
    up, dn = ((6.0, 5.0), (6.0, -5.4)) if i == 0 else ((6.4, 3.0), (2.4, -4.4))                       # the tail: a sickle; lying it is tired
    g.slab([(-15.8, z0 + .9), (-18.0, z0 + up[0] * .55), (-20.4 - (i == 0), z0 + up[0]), (-19.9, z0 + up[1] * .3), (-18.8, z0), (-20.0, z0 + dn[1] * .35), (-20.8, z0 + dn[1]),
            (-17.9, z0 + dn[1] * .5), (-15.8, z0 - .9)], -.4, .4, dark)
    S([(-1.5, 6.0), (-4.5, 9.0 if i == 0 else 7.6), (-6.2, 9.8 if i == 0 else 7.7), (-5.2, 6.8), (-5.4, 4.6)], .1, yel)              # second fin, yellow and proud
    S([(7.5, 6.2), (3.4, 9.6 if i == 0 else 7.6), (2.0, 9.3 if i == 0 else 7.3), (2.2, 6.0)], .1, dark)
    if i == 0:
        S([(-3.0, -5.4), (-6.3, -8.2), (-7.6, -8.4), (-6.4, -4.4)], .1, yel)
    for k in range(5):                                           # the little yellow teeth of a saw
        a = -8.0 - 1.75 * k
        h = max(1.0, 4.0 - .66 * k)
        S([(a + .7, h - .4), (a - 1.0, h + 1.4), (a - .6, h - .7)], .05, yel)
        S([(a + .7, -h + .4), (a - .6, -h + .7), (a - 1.0, -h - 1.4)], .05, yel)
    w = -4.5
    pf = [(9.0, .2), (4.5, 3.4 if i == 0 else -2.0), (.2, 4.4 if i == 0 else -4.0), (4.0, .2 if i == 0 else -3.2), (8.4, -1.6)]
    g.slab([(a, cz(a) + h) for a, h in (pf if i == 0 else pf[:1] + pf[1:][::-1][:0] + pf[1:])], w - .3, w + .25, fin)
    g.tube([P(11.6, 4.3, -2.7), P(10.7, 1.4, -4.1), P(11.2, -2.2, -4.0), P(12.4, -4.3, -2.6)], .32, dark, 5)                       # gill
    ex, eh = 14.6, 1.0
    g.lathe([(0, -.9), (1.8, -.7), (2.35, 0)], ex, -2.75, cz(ex) + eh, flat('#ffffff', .15), 18, 'y')
    look = (.5, -.1) if i == 0 else (-.2, .1)
    g.lathe([(0, -1.15), (.9, -1.0), (1.05, -.5)], ex + look[0], -2.75, cz(ex) + eh + look[1], flat('#14101c', .1), 14, 'y')
    g.lathe([(0, -1.3), (.32, -1.2), (.34, -.9)], ex + look[0] - .35, -2.75, cz(ex) + eh + look[1] + .4, flat('#ffffff', .1), 8, 'y')
    if i == 0:                                                   # it did not ask for this
        g.tube([(ex - 1.9, -3.6, cz(ex) + eh + 2.9), (ex + .5, -3.7, cz(ex) + eh + 3.2), (ex + 2.0, -3.2, cz(ex) + eh + 2.2)], .42, dark, 6)
        g.lathe([(0, -.4), (1.35, -.3), (1.5, .3)], 19.4, -.7, cz(19.4) - .55, C('#7a2436', .1), 14, 'y')
        g.tube([(19.4 + 1.6 * math.cos(t), -1.0, cz(19.4) - .55 + 1.7 * math.sin(t)) for t in (TAU * k / 14 for k in range(15))], .34, belly, 5)
    else:                                                        # half a lid, and the corner of a mouth
        g.slab([(ex + 2.15 * math.cos(t), cz(ex) + eh + .75 + 1.75 * math.sin(t)) for t in (PI * k / 10 for k in range(11))], -4.2, -2.7, back)
        g.tube([(ex - 2.5, -4.2, cz(ex) + eh + 1.1), (ex + 2.4, -4.2, cz(ex) + eh + .5)], .28, dark, 5)
        g.tube([(20.2, -.7, cz(20) - .3), (18.4, -2.0, cz(18) - 1.2), (16.6, -2.6, cz(16) - 2.3)], .30, dark, 5)
    for a, h, l in ((-2, 1.6, 4.), (3.5, 2.3, 3.2), (-7, 1.1, 2.4)):                                    # wet
        g.tube([P(a, h, -3.9 if a > -5 else -2.7), P(a + l, h + .5, -4.1 if a > -5 else -3.1)], .22, flat('#ffffff', .1), 4)
    if own:
        if i == 1:
            g.v[:] = [(a, b, c - .5) for a, b, c in g.v]
        U(K, g)
        lamp(K, 0, 13, '#fff0dc', .9)
    return g


def tuna_crate(K, i):
    g = G('crate')
    wd = [wood(c, grime=.35) for c in ('#d8a45c', '#c08a48', '#e0b06a')]
    dk, tin = wood('#7a4a2a', grime=.4), C('#c8c4d0', .14, .3)
    r, h, dp = random.Random(4), 12.4, 8.5
    g.box(-h + .6, h - .6, 1.0, 2 * dp, -h + .6, h - .6, C('#2a1c26', .02))
    for k in range(5):                                           # boards with a gap, two posts, one brace
        a = -h + (2 * h) * k / 5
        g.box(-h, h, .4 + .12 * (k % 2), 1.4, a + .35, a + 2 * h / 5 - .35, wd[(k * 2) % 3])
    for sd in (-1, 1):
        g.box(sd * (h - 2.2) - 2.1, sd * (h - 2.2) + 2.1, -.6, .4, -h, h, wd[1])
        for c in (-h + 1.6, h - 1.6):
            for e in (-1, 1):
                g.lathe([(0, -.35), (.45, -.3), (.5, 0)], sd * (h - 2.2) + e * .9, -.6, c, tin, 8, 'y')
    for a in range(5):                                           # the four sides, seen when it stands on its edge
        b0, b1 = .5 + a * 3.3, .5 + a * 3.3 + 2.8
        for lo in (-h - .2, h - 1.0):
            g.box(-h, h, b0, b1, lo, lo + 1.2, wd[(a + 1) % 3])
            g.box(lo, lo + 1.2, b0, b1, -h, h, wd[a % 3])
    s = len(g.v)
    t = G('x')                                                   # who is in there: a tail on one side, a face between the boards
    dark, back, bel = C('#22355e', .12, .3), C('#2f5f9e', .16, .25), C('#eaf2f4', .22, .22)
    g.tube([(5.0, 9, h - 1), (5.8, 9, h + 1.6)], [2.0, 1.2], back, 12)
    g.slab([(5.0, h + 1.0), (1.6, h + 3.4), (1.0, h + 5.4), (3.6, h + 4.2), (6.0, h + 2.8), (9.0, h + 3.6), (11.4, h + 4.4), (10.0, h + 2.2), (6.8, h + .8)], 8.6, 9.4, dark)
    ez = -h + 2 * h / 5 * 3
    g.box(-5.4, 5.8, .1, 1.2, ez - 1.7, ez + 1.7, C('#1c2c50', .1))
    for sd in (-1, 1):
        g.lathe([(0, -.9), (1.35, -.7), (1.6, 0)], .2 + sd * 2.6, .2, ez, flat('#ffffff', .15), 14, 'y')
        g.lathe([(0, -1.1), (.72, -1.0), (.8, -.5)], .6 + sd * 2.6 - .5, .2, ez - .25, flat('#14101c', .1), 10, 'y')
    if i:
        rot(g, 0, 45, 'y')
        lo = math.sqrt(2) * h
    else:
        lo = h
    g.v[:] = [(a, b, c + lo) for a, b, c in g.v]
    U(K, g)
    e = math.radians(-45 * i)
    f = lambda a, c: (a * math.cos(e) - c * math.sin(e), a * math.sin(e) + c * math.cos(e) + lo)
    say(K, 'FRESH', *f(0, -h + 2 * h / 5 * 1.5), 4.6, '#a8262a', -.2, BUNGEE, 15.4, r=45 * i, k=.12)
    say(K, 'PIKE & PIKE', *f(0, -h + 2 * h / 5 * .55), 3.0, '#3a2030', .1, NARROW, 13.6, r=45 * i, k=.05)
    lamp(K, 15, 24, '#ffe6c0', .9)


# ================================================================================================ a pie, in four moments
def cream(g, prof, bulge, m, at=(0, 0), b=0., lump=.0, seed=0):
    """one soft skin over an outline given as radius over angle"""
    r = random.Random(seed)
    ph = [r.uniform(0, TAU) for _ in range(4)]

    def fn(u, v):
        t, q = TAU * u, v ** .8
        rr = prof(t) * q
        k = 1 + lump * (math.sin(3 * t + ph[0] + 3 * q) + .7 * math.sin(5 * t + ph[1] - 4 * q))
        return at[0] + rr * math.cos(t), b - bulge * max(0., 1 - q ** 2.4) ** .6 * k, at[1] + rr * math.sin(t)
    g.sheet(fn, 84, 12, m)


def lobes(seed, r0, amp, n, down=0., squash=.76):
    r = random.Random(seed)
    L = [(TAU * k / n + r.uniform(-.13, .13), amp * r.uniform(.55, 1.), r.uniform(.17, .26)) for k in range(n)]

    def prof(t):
        v = r0 + sum(a * math.exp(-(math.atan2(math.sin(t - c), math.cos(t - c)) / w) ** 2) for c, a, w in L)
        s, c = math.sin(t), math.cos(t)
        v *= 1 / math.sqrt(c * c + (s / squash) ** 2)
        return v
    return prof


def pie_splash(K, i):
    g = G('pie')
    wh, sh, crust, tin, red = C('#fffaf0', .62, .35), C('#ffe2a8', .5, .35), C('#d8903c', .16), C('#c6c8d8', .16, .22), C('#e0283a', .22, .2)
    drop = lambda a, c, r, tail=0., ang=0., m=None: g.lathe([(0, -r), (r * .75, -r * .7), (r, 0), (r * .7, r * .6), (r * .28, r * 1.2 + tail * .5), (0, r * 1.3 + tail)], a, -1., c, m or wh, 14)
    if i == 0:                                                   # the tin has arrived; what was in it leaves on all sides
        cream(g, lobes(2, 8.6, 5.0, 9), 2.2, wh)
        g.lathe([(9.2, -2.0), (8.9, -2.6), (6.7, -5.2), (0, -5.4)], 0, 0, .4, tin, 36, 'y')
        g.lathe([(9.9, -1.7), (9.9, -2.3), (9.0, -2.5)], 0, 0, .4, C('#f0f0f8', .2, .2), 36, 'y')
        for k in range(18):
            t = TAU * k / 18
            g.ball(9.3 * math.cos(t), -1.3, .4 + 9.3 * math.sin(t), 1.1, crust, 8)
        g.lathe([(3.4, -5.45), (3.1, -5.75), (2.8, -5.45)], 0, 0, .4, C('#9a9cb0', .1, .3), 24, 'y')
    elif i == 1:
        cream(g, lobes(5, 9.6, 6.4, 10), 4.2, wh, lump=.16, seed=3)
        cream(g, lobes(7, 5.6, 2.2, 7), 2.4, sh, (-.6, .8), -3.4, .1, 5)
        for a, c, r in ((-15.4, 6.6, 1.2), (15.2, 7.8, 1.4), (13.6, -9.0, 1.2), (-12.6, -9.8, 1.0), (4.8, 11.9, .9), (-6.4, 11.4, .8)):
            g.ball(a, -1, c, r, wh, 12)
        g.ball(1.4, -8.0, 4.4, 2.5, red, 16)
        g.tube([(1.6, -8, 6.6), (2.6, -8.2, 8.4), (4.6, -8, 9.3)], .32, C('#3a7a3a', .2), 5)
        g.ball(.6, -10.2, 5.3, .6, flat('#ffffff', .1), 8)
        for a, c, q in ((-6.4, 3.0, 25), (6.6, -3.2, -30), (-3.6, -5.0, 70)):
            s = len(g.v)
            g.box(a - 1.5, a + 1.5, -5.2, -3.6, c - .8, c + .8, crust)
            rot(g, s, q, 'y', (a, 0, c))
    elif i == 2:                                                 # it slides; two eyes have been found again
        def prof(t):
            v = lobes(9, 8.2, 2.0, 8, squash=.95)(t)
            for c, l, w in ((-1.57, 5.2, .20), (-2.25, 4.4, .16), (-.95, 3.6, .15), (-2.75, 2.4, .16), (-.35, 1.8, .15)):
                v += l * math.exp(-(math.atan2(math.sin(t - c), math.cos(t - c)) / w) ** 2)
            return v
        cream(g, prof, 3.8, wh, (0, .8), 0, .14, 4)
        for sd in (-1, 1):
            a = sd * 3.7
            g.lathe([(0, -4.9), (2.15, -4.8), (2.5, -3.2)], a, 0, 3.0, C('#c07a52', .10), 18, 'y')
            g.lathe([(0, -5.4), (1.45, -5.3), (1.7, -4.8)], a, 0, 3.0, flat('#ffffff', .15), 16, 'y')
            g.lathe([(0, -5.7), (.62, -5.6), (.7, -5.2)], a - sd * .3, 0, 2.8, flat('#14101c', .1), 10, 'y')
        s = len(g.v)
        g.ball(-6.6, -5.6, -4.4, 2.2, red, 16)                   # the cherry goes its own way
        g.ball(-7.3, -7.5, -3.6, .5, flat('#ffffff', .1), 8)
        g.tube([(-6.6, -5.6, -2.4), (-5.8, -5.9, -.9), (-4.2, -5.8, -.4)], .30, C('#3a7a3a', .2), 5)
        for a, c in ((0, -12.6),):
            g.ball(a, -1, c, 1.0, wh, 12)
    else:                                                        # the last of it lets go
        cream(g, lobes(11, 4.2, 1.2, 6, squash=.6), 2.2, wh, (-5.6, 7.0), 0, .1, 2)
        cream(g, lobes(12, 2.6, .9, 5, squash=.8), 1.6, wh, (7.4, 4.0), 0, .1, 3)
        for a, c, r, l in ((-8.2, -1.8, 1.7, 3.4), (-1.4, -4.8, 2.5, 5.0), (5.6, -7.4, 1.9, 4.0), (9.8, -2.2, 1.1, 2.4), (2.4, 1.6, 1.1, 2.2)):
            drop(a, c, r, l)
        g.ball(-6.0, -1.4, -9.2, 2.0, red, 16)
        g.ball(-6.7, -3.2, -8.4, .45, flat('#ffffff', .1), 8)
        g.tube([(-6.0, -1.4, -7.4), (-5.2, -1.6, -5.8), (-6.2, -1.5, -4.6)], .30, C('#3a7a3a', .2), 5)
    U(K, g)
    lamp(K, 0, 12, '#ffeeda', .8)


# ================================================================================================ what row A throws
def peanut(g, a, b, c, q, m, k=1.):
    s = len(g.v)
    g.lathe([(0, -2.0), (.85, -1.75), (1.15, -1.0), (.80, -.05), (.98, .85), (.72, 1.55), (0, 1.8)], a, b, c, m, 12)
    g.v[s:] = [((x - a) * k + a, (y - b) * k + b, (z - c) * k + c) for x, y, z in g.v[s:]]
    rot(g, s, q, 'y', (a, b, c))


def peanuts(K, i):
    g = G('bag')
    red, cr, nut, nut2 = C('#d8322c', .17), C('#fff2d4', .20), C('#d89a4e', .15), C('#e8b466', .17)
    n, w0, w1, h = 8, 4.6, 5.5, 11.
    for k in range(n):                                           # paper with a zigzag edge, a little fatter in the middle
        a0, a1 = -1 + 2 * k / n, -1 + 2 * (k + 1) / n
        f = lambda e: 3.0 * math.sqrt(max(0, 1 - e * e))
        for lo, hi in ((0, .5), (.5, 1)):
            wa, wb = w0 + (w1 - w0) * lo, w0 + (w1 - w0) * hi
            g.poly([(a0 * wa, 3 - f(a0), h * lo), (a1 * wa, 3 - f(a1), h * lo), (a1 * wb, 3 - f(a1), h * hi), (a0 * wb, 3 - f(a0), h * hi)], (red, cr)[k % 2])
        m_ = (a0 + a1) / 2
        g.poly([(a0 * w1, 3 - f(a0), h), (a1 * w1, 3 - f(a1), h), (m_ * w1, 3 - f(m_), h + 1.5)], (red, cr)[k % 2])
    g.box(-4.9, 4.9, 3, 5, 0, h, cr)
    for a, b, c, q, m in ((-3.3, 3.2, h + 1.2, 40, nut), (.2, 2.8, h + 1.9, -62, nut2), (3.4, 3.2, h + 1.0, -20, nut), (-1.2, 3.8, h + 2.9, 80, nut), (1.9, 4, h + 2.6, 28, nut2)):
        peanut(g, a, b, c, q, m, 1.05)
    s = len(g.v)
    g.lathe([(0, -.35), (3.7, -.3), (3.9, 0)], 0, 0, 5.4, C('#ffd23c', .24), 24, 'y')
    peanut(g, 0, -.6, 5.4, 32, C('#a8622a', .12), 1.35)
    peanut(g, 5.6, 1.0, 1.0, 82, nut2, .9)                        # one got out
    rot(g, 0, -4, 'y')
    U(K, g)
    lamp(K, 8, 9)


def coin(g, a, b, c, r, m, tx=0, ty=0):
    s = len(g.v)
    g.lathe([(0, .30), (r * .74, .30), (r * .78, .42), (r, .38), (r, -.1), (0, -.1)], a, b, c, m, 16)
    rot(g, s, tx, 'x', (a, b, c)), rot(g, s, ty, 'y', (a, b, c))


def coin_hat(K, i):
    g = G('hat')
    felt, dk, band = C('#b0703c', .20, .8), C('#7a4826', .16, .9), C('#c8302c', .18)
    gold, gold2, sil = C('#ffd448', .46, .3), C('#f0b030', .38, .3), C('#dfe4f0', .24, .22)
    y = 9.
    g.lathe([(0, 0), (3.6, .1), (5.6, .9), (6.7, 2.8), (6.9, 5.0), (7.0, 7.0), (8.4, 7.4), (9.7, 8.3), (10.0, 9.0), (9.4, 8.9), (8.2, 8.1), (6.6, 7.7)], 0, y, 0, felt, 40)
    g.lathe([(6.95, 4.6), (7.18, 4.7), (7.24, 6.6), (7.05, 6.8)], 0, y, 0, band, 40)
    g.lathe([(6.6, 7.7), (6.2, 6.4), (0, 6.2)], 0, y, 0, dk, 34)
    r = random.Random(8)
    for k in range(46):
        t, q = r.uniform(0, TAU), 6.0 * r.random() ** .5
        coin(g, q * math.cos(t), y + q * math.sin(t), 7.0 + 3.6 * (1 - q / 6.4) + .25 * (k % 3), r.uniform(1.6, 2.1), (gold, gold2, gold, sil)[k % 4], r.uniform(5, 40), r.uniform(-28, 28))
    s = len(g.v)                                                 # a five from somebody who had no change, and a button from somebody who had none either
    g.box(-4.8, -.6, y - 2.0, y - 1.7, 10.2, 13.4, C('#8ac06a', .26))
    g.lathe([(0, -.2), (.8, -.2), (.8, 0)], -2.7, y - 2.0, 11.8, C('#e8f4c8', .25), 12, 'y')
    rot(g, s, -24, 'y', (-2.7, y, 10))
    g.lathe([(0, -.5), (1.3, -.5), (1.6, -.7), (1.7, 0)], 3.4, y - 4.6, 9.2, C('#3a7ac0', .22), 16, 'y')
    for e in (-1, 1):
        g.ball(3.4 + e * .5, y - 5.2, 9.2, .28, flat('#101020', .3), 6)
    coin(g, 9.2, 2.2, .2, 1.7, gold)
    U(K, g)
    lamp(K, 8, 10)


def bouquet(K, i):
    g = G('bouquet')
    pal = [('#ff5a86', '#ffb0c4', '#ffe26a'), ('#ffc62e', '#fff0a8', '#b0501c'), ('#4a92ea', '#c6e2ff', '#fff2b0')][i]
    a_, b_, eye = (C(c, .24) for c in pal)
    leaf_, paper, rib = C('#3f9a50', .18), C(('#f4ead0', '#8ed0d8', '#f6b8a0')[i], .2), C(('#3a78c8', '#d8322c', '#f0a028')[i], .22)
    y = 3.
    for k in range(7):                                           # a cone of paper, three stalks
        t0, t1 = PI + PI * k / 7, PI + PI * (k + 1) / 7
        g.poly([(.8 * math.cos(t0), y + .8 * math.sin(t0), .0), (.8 * math.cos(t1), y + .8 * math.sin(t1), .0), (4.6 * math.cos(t1), y + 3. * math.sin(t1), 7.2 + (k % 2)), (4.6 * math.cos(t0), y + 3. * math.sin(t0), 7.2 + ((k + 1) % 2) * 0 + .8)], paper)
    for a, c, q in ((-4.4, 8.4, -40), (4.6, 8.2, 38), (0.4, 14.2, 8)):
        s = len(g.v)
        g.slab([(a - 1.1, c - 1.6), (a + 1.1, c - 1.6), (a + 1.3, c + .6), (a, c + 2.6), (a - 1.3, c + .6)], y + .6, y + .9, leaf_)
        rot(g, s, q, 'y', (a, y, c))
    for n, (a, c, r, q) in enumerate(((-3.5, 9.6, 2.9, -14), (3.5, 9.4, 2.9, 14), (0, 12.4, 3.1, 0))):
        b = y - 1.2 - .4 * n
        m, m2 = (a_, b_) if n != 1 else (b_, a_)
        s = len(g.v)
        if i == 1:                                               # a daisy cut with scissors
            for k in range(9):
                t = TAU * k / 9 + n
                g.slab([(a + r * f * math.cos(t + e), c + r * f * math.sin(t + e)) for f, e in ((.25, -.3), (.95, -.24), (1.12, 0), (.95, .24), (.25, .3))], b - .2 - .1 * (k % 2), b + .1, m)
            g.lathe([(0, -1.1), (r * .30, -.9), (r * .40, 0)], a, b, c, eye, 14, 'y')
        else:                                                    # crepe paper, rolled and pulled
            for j, (f, z) in enumerate(((1., 0.), (.72, -.7), (.44, -1.4))):
                g.lathe([(0, z - .5), (r * f * .8, z - .3), (r * f, z + .25 + .1 * (i == 2))], a, b, c, (m, m2, m)[j], 9 if i == 0 else 7, 'y', False)
                rot(g, s, 14 * j, 'y', (a, b, c))
            g.ball(a, b - 1.8, c, r * .22, eye, 10)
        rot(g, s, q, 'y', (a, y, c))
    g.lathe([(2.0, 2.6), (2.25, 2.9), (2.55, 4.0), (2.3, 4.3)], 0, y, 0, rib, 18)
    for e in (-1, 1):
        g.lathe([(0, -.4), (1.0, -.3), (1.2, 0)], e * 1.5, y - 2.6, 3.7, rib, 10, 'y')
        g.poly([(0, y - 2.5, 3.5), (e * 2.2, y - 2.6, .8), (e * 1.0, y - 2.6, .4)], rib)
    U(K, g)
    lamp(K, 8, 10)


# ================================================================================================ the ring's furniture
def mound(g, r, h, m, at=(0, 0), seed=0, hole=0., rough=.10, dp=.62):
    q = random.Random(seed)
    ph = [q.uniform(0, TAU) for _ in range(5)]

    def fn(u, v):
        t = TAU * u
        k = 1 + rough * (math.sin(3 * t + ph[0]) + .6 * math.sin(7 * t + ph[1] + 5 * v))
        z = h * (math.cos(PI * v) * .5 + .5) ** .85 * (1 + .5 * rough * math.sin(5 * t + ph[2] + 7 * v))
        if hole:
            z = h * math.exp(-((v - .60) / .24) ** 2) * (1 + rough * math.sin(4 * t + ph[3])) - (hole * (1 - v / .45) if v < .45 else 0)
        return at[0] + r * v * k * math.cos(t), at[1] + r * dp * v * k * math.sin(t), max(z, -hole)
    g.sheet(fn, 60, 16, m)


def molehill(K, i):
    g = G('molehill')
    dust, soil, dk, hl = C('#e0a860', .14, .95), C('#8a5432', .10, .95), C('#3a2020', .02, 1.), C('#f6cc88', .2, .9)
    r = random.Random(20 + i)
    y = 12.
    if i == 0:
        mound(g, 13.5, 6.6, dust, (0, y), 3, rough=.13)
        mound(g, 7.0, 7.6, soil, (.4, y - 1), 5, rough=.15)
        for t in (.3, 1.2, 2.3, 3.4, 4.3, 5.4):                  # it cracks open
            g.tube([(2.0 * math.cos(t), y - 1 + 1.4 * math.sin(t), 7.7), (4.6 * math.cos(t + .2), y - 1 + 3. * math.sin(t + .2), 5.6), (7.2 * math.cos(t), y - 1 + 4.6 * math.sin(t), 3.4)], [.6, .45, .1], dk, 5)
        n, spread, top = 9, 11., (6, 12.5)
    elif i == 1:
        mound(g, 18, 8.4, dust, (0, y), 6, rough=.12)
        mound(g, 13.2, 14.2, soil, (.3, y - .5), 7, rough=.13)
        g.tube([(1.8, y - 1.5, 12.0), (3.2, y - 2.0, 17.2)], .75, C('#c8864a', .15), 8)               # a spade looks round the corner
        s = len(g.v)
        g.tube([(1.6, y - 2.0, 17.4), (5.0, y - 2.0, 17.4)], .8, C('#d8322c', .2), 8)
        rot(g, s, 14, 'y', (3.3, y, 17.4))
        for a, c in ((-8.8, 6.0), (7.8, 6.6), (-3.8, 10.6)):
            g.ball(a, y - 7 + c * .25, c, 1.1, C('#6a3c24', .08), 7)
        n, spread, top = 12, 16., (8, 16)
    else:
        mound(g, 18.4, 5.6, dust, (0, y), 8, 2.0, .11)
        g.lathe([(12.6, 4.6), (10.6, 5.9), (8.6, 5.6)], 0, y, 0, soil, 34)      # the rim that is left
        g.v[-102:] = [(a, y + (b - y) * .62, c + .8 * math.sin(a * 1.3)) for a, b, c in g.v[-102:]]
        g.lathe([(9.4, 5.75), (0, 5.8)], 0, y, 0, dk, 30)
        g.v[-60:] = [(a, y + (b - y) * .62, c) for a, b, c in g.v[-60:]]
        g.tube([(-3.4, y - 1, 6.0), (4.6, y - 2.0, 7.0)], .75, C('#c8864a', .15), 8)                  # and the spade that stayed up here
        g.tube([(-3.6, y - 2.6, 6.2), (-3.4, y + .8, 6.2)], .85, C('#d8322c', .2), 8)
        n, spread, top = 12, 16., (1.4, 4.0)
    for k in range(n):
        a = r.uniform(-spread, spread)
        g.ball(a, y - r.uniform(3, 9), r.uniform(*top) * (1 - .35 * abs(a) / spread), r.uniform(.45, 1.0), (dust, soil, hl)[k % 3], 6)
    for k in range(16):                                          # sawdust curls round it
        t, q = r.uniform(PI, TAU), (13.6, 20., 19.2)[i] * r.uniform(.72, .98)
        g.box(q * math.cos(t) - .7, q * math.cos(t) + .7, y + q * .60 * math.sin(t) - .3, y + q * .60 * math.sin(t) + .3, .2, 1.0, hl)
    U(K, g)
    lamp(K, 8, 14, dx=-1.4, dz=1.0)


def trampoline(K, i):
    """a round one: 44 wide on both sides, its bed 9.6 units over the floor"""
    g = G('trampoline')
    R, Ry, H, y = 44., 21., 9.6, 21.
    bed, bed2, star = C('#2a3f86', .14, .6), C('#1f2f68', .12, .6), C('#ffd24a', .28)
    red, cr, st_, leg = C('#e03a30', .2), C('#fff0d0', .22), C('#c8ccdc', .2, .25), C('#8a8ea6', .13, .3)
    dz = (0., -8.6, 9.0)[i]
    sag = lambda q: dz * (1 - q * q) ** (1.35 if i == 1 else 1.0)
    P = lambda t, q, z=0.: (R * q * math.cos(t), y + Ry * q * math.sin(t), H + z)
    ring = 0.80                                                  # the bed ends there, springs from there to the frame

    def fn(u, v):
        q = ring * v
        a, b, c = P(TAU * u, q)
        return a, b, c + sag(v)
    s = len(g.v)
    n, m = 150, 40
    pts = [[fn(k / n, j / m) for k in range(n)] for j in range(m + 1)]
    for row in pts:
        g.v += row

    def ink(k, j):                                               # a star of five points, painted on the cloth
        t, q = TAU * (k + .5) / n - PI / 2, (j + .5) / m
        w = abs(((t / TAU * 5) % 1) - .5) * 2
        edge = .22 + .40 * w ** 1.5
        return star if q < edge else (cr if .86 < q < .94 else (bed if q < .86 else bed2))
    for j in range(m):
        for k in range(n):
            e = (k + 1) % n
            g.face([s + j * n + k, s + j * n + e, s + (j + 1) * n + e, s + (j + 1) * n + k], ink(k, j), True)
    for k in range(32):                                          # springs
        t = TAU * (k + .5) / 32
        a, b = P(t, ring, .1), P(t, .93, .3)
        g.tube([a, b], .42, st_, 5)
    seg = 20
    for k in range(seg):                                         # the padded rim, red and cream
        t0, t1 = TAU * k / seg, TAU * (k + 1) / seg
        g.tube([P(t0 + (t1 - t0) * j / 4, .965, .35) for j in range(5)], 1.75, (red, cr)[k % 2], 10)
    for t in (PI * 1.13, PI * 1.38, PI * 1.62, PI * 1.87, .12 * PI, .88 * PI):
        a, b, c = P(t, .95)
        g.tube([(a, b, H - .6), (a * 1.02, b, .4)], .85, leg, 8)
        g.lathe([(0, 0), (1.6, 0), (1.5, 1.0), (.9, 1.3)], a * 1.02, b, 0, C('#2a2430', .06), 10)
    for t0, t1 in ((PI * 1.13, PI * 1.38), (PI * 1.62, PI * 1.87)):
        a, b = P(t0, .95), P(t1, .95)
        g.tube([(a[0], a[1], 1.8), (b[0], b[1], 1.8)], .55, leg, 6)
    U(K, g)
    # the insurance has been told
    x, yb = X(K.u), D(K.y)
    p = G('tag')
    p.box(-7.6, 7.6, -.9, -.4, 1.6, 6.8, C('#fff0d0', .24))
    U(K, p)
    say(K, 'ONE AT A TIME', 0, 4.2, 3.4, '#a8262a', -1.1, NARROW, 13.2, k=.1)
    lamp(K, 10, 34, '#ffe6c0', 1.6, -1.6, -2.4, 1.6)


def trapeze(K, i):
    g = G('trapeze')
    rope, tape, gold, bar, red = C('#ecd6a4', .17, .9), C('#fff4dc', .24), C('#ffc83a', .26, .25), C('#c8783a', .18, .4), C('#e03a30', .2)
    A, top = 17.5, 96.
    g.tube([(-A - 2.4, 0, 0), (A + 2.4, 0, 0)], 1.25, bar, 14)
    for sd in (-1, 1):
        for k in range(8):                                       # tape where the hands go
            g.lathe([(1.4, 0), (1.55, .3), (1.55, 1.0), (1.4, 1.3)], 0, 0, 0, tape, 14) if False else g.tube([(sd * (6.2 + 1.1 * k), 0, 0), (sd * (6.2 + 1.1 * k + .95), 0, 0)], 1.5, tape if k not in (0, 7) else red, 12)
        g.ball(sd * (A + 3.0), 0, 0, 1.9, gold, 14)
        g.tube([(sd * A, 0, .8), (sd * A, 0, top)], .62, rope, 7)
        for k in range(47):                                      # the lay of the rope
            c = 4.0 + 2.0 * k
            if c < top - 1:
                g.tube([(sd * A - .62, -.42, c), (sd * A + .62, -.42, c + .95)], .17, C('#a8844e', .1), 4)
        for k in range(4):                                       # its splice
            g.tube([(sd * A + .5 * math.sin(k * 2), 0, 2.0 + k * .9), (sd * A - .5 * math.sin(k * 2), 0, 2.8 + k * .9)], 1.0, rope, 8)
        g.tube([(sd * A + 1.5 * math.cos(t), 0, 1.7 * math.sin(t)) for t in (TAU * k / 14 for k in range(15))], .55, rope, 7)
    g.lathe([(0, 0), (1.3, .1), (1.5, 1.5), (1.2, 2.9), (.5, 3.4), (0, 3.4)], -A, 0, 33, red, 12)     # a rag from the evening when it slipped
    g.poly([(-A, -1., 34), (-A - 4.4, -1., 30.4), (-A - 3.4, -1., 28.8), (-A + .4, -1., 33)], red)
    g.poly([(-A, -1.1, 34), (-A + 2.8, -1.1, 29.4), (-A + 1.2, -1.1, 28.4), (-A - .8, -1.1, 33)], C('#b8262a', .16))
    U(K, g)
    lamp(K, 4, 12, dz=1.0)
    lamp(K, 60, 16, dz=1.0)


def corner_stool(K, i):
    g = G('corner stool')
    red, cr, wd, dk = C('#d8322c', .18), C('#fff0d0', .22), C('#c8864a', .15), C('#7a4a2a', .1)
    tin, tin2, sp, wat = C('#b4bccc', .15, .25), C('#8088a0', .12, .3), C('#ffd04a', .24, .9), C('#7ac0e0', .2, .1)
    a0, y = -4.2, 8.4
    g.lathe([(0, 15.4), (7.6, 15.4), (8.3, 16.0), (8.4, 17.2), (7.6, 18.2), (0, 18.5)], a0, y, 0, red, 30)
    g.lathe([(8.42, 15.6), (8.62, 16.2), (8.42, 16.9)], a0, y, 0, cr, 30)
    for k in range(10):
        t = PI + PI * (k + .5) / 10
        g.ball(a0 + 8.5 * math.cos(t), y + 8.5 * math.sin(t), 16.2, .42, C('#ffc83a', .24, .25), 6)
    for t in (PI * 1.25, PI * 1.75, PI * .5):
        g.tube([(a0 + 5.4 * math.cos(t), y + 5.4 * math.sin(t), 15.6), (a0 + 8.6 * math.cos(t), y + 8.0 * math.sin(t), .5)], [1.1, .95], wd, 9)
        g.ball(a0 + 8.6 * math.cos(t), y + 8.0 * math.sin(t), .7, 1.15, C('#2a2430', .06), 8)
    g.tube([(a0 + 6.6 * math.cos(t), y + 6.4 * math.sin(t), 7.4) for t in (PI * 1.25, PI * 1.75, PI * 2.5, PI * 3.25)], .7, dk, 7)
    # a towel that has seen every bout
    g.sheet(lambda u, v: (a0 - 7.4 + 5.6 * u, y - 7.0 + 1.4 * math.sin(u * 7) * v - 1.6 * v, 18.8 - 9.4 * v - .5 * math.sin(u * 5) * v), 12, 8, cr)
    for v in (.70, .82):
        g.sheet(lambda u, w, v=v: (a0 - 7.45 + 5.7 * u, y - 7.25 + 1.4 * math.sin(u * 7) * v - 1.6 * v, 18.8 - 9.4 * (v + .07 * w) - .5 * math.sin(u * 5) * v), 12, 1, C('#3a78c8', .2))
    b, by = 8.0, 4.6                                             # the bucket stands before the stool, the sponge hangs over its edge
    g.lathe([(0, 0), (3.6, 0), (4.0, 3.0), (4.9, 9.0), (5.2, 9.3), (4.9, 9.6), (4.5, 9.0)], b, by, 0, tin, 26)
    g.lathe([(3.86, 2.2), (4.08, 2.5), (3.98, 2.9)], b, by, 0, tin2, 26)
    g.lathe([(4.46, 6.6), (4.70, 6.9), (4.60, 7.3)], b, by, 0, tin2, 26)
    g.lathe([(4.6, 8.4), (0, 8.5)], b, by, 0, wat, 24)
    g.tube([(b + 5.2 * math.cos(t), by - .6 - 1.0 * math.sin(t), 9.2 + 6.0 * math.sin(t)) for t in (PI * k / 14 for k in range(15))], .38, tin2, 6)
    g.tube([(b - 1.4, by - .8 - 1.2, 15.2), (b + 1.4, by - .8 - 1.2, 15.2)], .85, wd, 8)
    s = len(g.v)
    g.slab([(b - 3.0 + 2.7 * math.copysign(abs(math.cos(t)) ** .6, math.cos(t)), 9.7 + 1.9 * math.copysign(abs(math.sin(t)) ** .6, math.sin(t))) for t in (TAU * k / 18 for k in range(18))], by - 5.6, by - 1.6, sp)
    for a, c in ((-4.4, 10.2), (-3.0, 9.0), (-1.8, 10.4), (-3.6, 11.0)):
        g.lathe([(0, -.1), (.42, -.1), (.42, 0)], b + a, by - 5.62, c, C('#d89a28', .15), 8, 'y')
    rot(g, s, -14, 'y', (b - 3, by, 9.7))
    for a, c in ((-3.4, 6.2), (-2.6, 4.2)):                       # and drips
        g.lathe([(0, -.7), (.5, -.3), (.45, .3), (0, 1.3)], b + a, by - 5.4, c, wat, 8)
    U(K, g)
    lamp(K, 14, 17)


# ================================================================================================ Harold travels
def harold_box(K, i):
    x, y = X(K.u), D(K.y)
    lift = .115
    dull, was = a4.flat('#b89a68', .4), (a4.emit, geo.light)
    try:
        if not i:                                                # asleep: his bulbs are out, one small night light stays
            a4.emit = lambda *a, **k: dull
            geo.light = lambda kind, loc, power, *a, **k: was[1](kind, loc, power * .16, *a, **k)
        with grab() as o:
            g = G('harold')
            a4.p_harold(g, x, y + .05, {})
            g.build()
    finally:
        a4.emit, geo.light = was
    for q in o:
        q.location.z += lift
    g = G('casters')
    for a in (-.47, .47):
        for d, r in ((.10, .058), (.60, .05)):
            g.lathe([(0, -.03), (r, -.03), (r, .03), (0, .03)], x + a, y + d, r, flat('#2a2430', .4), 16, 'y')
            g.lathe([(0, -.04), (.02, -.04), (.02, -.03)], x + a, y + d, r, brass(), 8, 'y')
            g.box(x + a - .03, x + a + .03, y + d - .045, y + d + .045, r + .02, lift, steel())
    g.box(x - .64, x + .64, y + .02, y + .72, lift - .035, lift + .005, wood('#b07a44'))
    # a strap for the road, FRAGILE upside down
    g.box(x - .60, x + .60, y + .035, y + .045, .74 + lift, .80 + lift, C('#e0a43a', .2))
    g.box(x - .05, x + .05, y + .025, y + .035, .725 + lift, .815 + lift, C('#c8ccdc', .2, .25))
    d, z = y + .05 + .34, .87 + lift
    if i:                                                        # awake
        for sd in (-1, 1):
            g.ball(x + sd * .092, d - .190, z + .80, .040, emit('#fff0a0', 6, 3.4), 14, ry=.022)
            g.ball(x + sd * .088 + .004, d - .212, z + .797, .017, flat('#1c1022', .2), 10, ry=.008)
            g.tube([(x + sd * .15, d - .205, z + .875), (x + sd * .055, d - .215, z + .905)], .013, flat('#4a5474'), 5)
        g.ring(x + .092, 0, z + .80, .047, .066, d - .245, d - .226, brass(), 26)
    else:
        for sd in (-1, 1):
            g.ball(x + sd * .092, d - .190, z + .80, .042, C('#a9bcde', .10), 14, ry=.034)
            g.tube([(x + sd * .092 + .038 * math.cos(t), d - .226 + .012 * abs(math.cos(t)), z + .797 + .016 * math.sin(t)) for t in (PI + PI * k / 8 for k in range(9))], .008, flat('#2a2438'), 5)
        g.box(x - .36, x - .09, d - .265, d - .255, z + .97, z + 1.13, C('#f8f0d8', .16))              # his card for the night
    g.build()
    if not i:
        text('zzz', x - .225, z + 1.05, .10, flat('#2a3a7a', .7), MARK, d - .27, .003, .0, name='text sharp noink')
    lamp(K, 26, 34 if i else 24, '#ffe0b8', 1.0, -1.5, -2.6, 1.2)
    lamp(K, 52, 12 if i else 9, '#ffe0b8', .8, 1.2, -2.2, .8)
    if i:
        light('POINT', (x, d - .9, z + .45), 2.2, '#ffe89a', .2)


SMALL, SOFT = dict(ink_w=1.0, ink_a=.92), dict(ink_w=.85, ink_a=.90)
TENT = dict(room='bw_midway@open', u=640, y=270, den=4, look=SOFT)
THINGS = dict(
    pancake=dict(TENT, fn=pancake, cell=(-14, 14, -13, 13), frames=3, den=6, look=SMALL),
    pan=dict(TENT, fn=pan, cell=(-6, 32, -12, 12), den=6, look=SMALL),
    tuna=dict(TENT, fn=tuna, cell=(-28, 28, -16, 16), frames=2, den=5, look=SMALL),
    tuna_crate=dict(TENT, fn=tuna_crate, cell=(-28, 28, -50, 8), frames=2),
    pie_splash=dict(TENT, fn=pie_splash, cell=(-24, 24, -20, 22), frames=4, den=5),
    peanuts=dict(TENT, fn=peanuts, cell=(-12, 12, -24, 6), den=6, look=SMALL),
    coin_hat=dict(TENT, fn=coin_hat, cell=(-16, 16, -24, 6), den=6, look=SMALL),
    molehill=dict(TENT, fn=molehill, cell=(-28, 28, -30, 8), frames=3),
    trampoline=dict(TENT, fn=trampoline, cell=(-54, 54, -42, 8), frames=3),
    trapeze=dict(TENT, fn=trapeze, cell=(-30, 30, -104, 8), den=4),
    corner_stool=dict(TENT, fn=corner_stool, cell=(-20, 22, -34, 6), den=5),
    harold_box=dict(TENT, fn=harold_box, cell=(-28, 28, -84, 8), frames=2),
    bouquet=dict(TENT, fn=bouquet, cell=(-14, 14, -26, 6), frames=3, den=6, look=SMALL))
