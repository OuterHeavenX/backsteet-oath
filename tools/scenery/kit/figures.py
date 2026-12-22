"""Nico and Tess as small sculptures, seen from behind: for pictures in which the camera stands in the street itself (the title).
    nico((50., -8.9), turn=90)          # feet at x, y in metres; turn in degrees: 0 looks north, 90 west
    tess((50., -8.3), turn=90, phase=.4)
Their own space: x to their right, y the way they look, z up; 1.8 m from the soles to the tips of the hair, the big heads of the
game. phase 0..1 = one round of the wind in the headband, the hair and the jacket. Both return their objects."""
import math
import random

import numpy as np

from scn.all import *
from scn.shade import Sh, cached


# ---------------------------------------------------------------------------------------------- stuffs
RIM = dict(color='#ffb060', k=1.5, side=.45)                  # the low sun behind them: a burning edge, stronger on their right


def rim(s, k=1.):
    """(colour, strength) of the edge light for a material: only where the surface turns away from the camera"""
    f = s.n('ShaderNodeLayerWeight', {'Blend': .5}).outputs[1]
    n = s.xyz(s.geo().outputs['Normal'])
    side = s.add(.55, s.add(s.mul(n[1], RIM['side']), s.mul(n[2], .25)))
    return dict(emit=lin(RIM['color']), estr=s.mul(s.mul(s.smooth(f, .66, .97), side), RIM['k'] * k))


@cached
def weave(c='#d8a030', dark=.72, rough=.9, scale=1.):
    """cotton and denim close up: threads, wear on what stands out, darker in the folds"""
    s = Sh('weave')
    p = s.pos()
    big, fine = s.noise(p, 7. * scale, 4), s.noise(p, 90. * scale, 2)
    col = s.times(lin(c), s.mix(s.smooth(big, .30, .70), (dark,) * 3, (1.16,) * 3))
    col = s.times(col, s.mix(fine, (.90,) * 3, (1.10,) * 3))
    col = s.times(col, s.mix(s.ao(.10), (.45, .42, .5), (1.,) * 3))
    return s.pbr(col, rough, normal=s.bump(s.add(s.mul(big, .8), s.mul(fine, .25)), .35, .012), spec=.12, **rim(s))


@cached
def ribbed(c='#b87a20', n=70.):
    """knitted hem and cuffs: ribs that run up and down"""
    s = Sh('ribbed')
    p = s.xyz(s.pos())
    w = s.ma('SINE', s.mul(s.add(p[0], p[1]), n * 2.))
    col = s.times(lin(c), s.mix(s.smooth(w, -.6, .6), (.62,) * 3, (1.12,) * 3))
    return s.pbr(col, .95, spec=.1)


@cached
def strands(c='#1c1620', c2='#342a3a', rough=.5):
    """hair: long soft streaks and a dull shine"""
    s = Sh('strands')
    p = s.xyz(s.pos())
    n = s.noise(s.vec(s.mul(p[0], 34.), s.mul(p[1], 34.), s.mul(p[2], 9.)), 1., 3)
    return s.pbr(s.mix(s.smooth(n, .42, .72), lin(c), lin(c2)), rough, spec=.35, **rim(s, 1.25))


@cached
def curls(c='#9c3c14', c2='#c85a20'):
    """every curl its own copper"""
    s = Sh('curls')
    col = s.times(s.mix(s.island(), lin(c), lin(c2)), s.mix(s.noise(s.pos(), 30., 2), (.7,) * 3, (1.2,) * 3))
    return s.pbr(s.times(col, s.mix(s.ao(.06), (.40, .30, .40), (1.,) * 3)), .6, spec=.3, **rim(s, .75))


@cached
def skin(c='#c48a5c'):
    s = Sh('skin')
    col = s.times(lin(c), s.mix(s.noise(s.pos(), 5., 2), (.92,) * 3, (1.06,) * 3))
    return s.pbr(col, .62, spec=.25, **rim(s))


# ---------------------------------------------------------------------------------------------- shapes
def curve(pts, m=7):
    """a smooth line through points of any length ((x, y, z) or (x, y, z, r)): Catmull-Rom"""
    p = [np.array(q, float) for q in pts]
    p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    out = []
    for i in range(1, len(p) - 2):
        for k in range(m):
            t = k / m
            out.append(.5 * (2 * p[i] + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t * t
                             + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3))
    out.append(p[-2])
    return out


def limb(g, pts, mat, n=16, m=8, folds=0., at=.5, seed=1):
    """a leg or a sleeve through (x, y, z, radius); folds = how deep the cloth creases, most of all around `at` (0..1 along it)"""
    c = curve(pts, m)
    r = random.Random(seed)
    ph, rr = r.uniform(0, 6), []
    for i, q in enumerate(c):
        t = i / (len(c) - 1)
        k = math.exp(-((t - at) / .16) ** 2) + .8 * math.exp(-((t - 1) / .10) ** 2)
        rr.append(q[3] * (1 + folds * k * math.sin(t * 58 + ph)))
    g.tube([tuple(q[:3]) for q in c], rr, mat, n)


def shell(g, rings, mat, n=40, p=2.4, ripple=None, open_=0.):
    """a body from cross-sections [(z, half width, half depth, y)], bottom to top, like a barrel with a rounded square plan;
    ripple(angle, z) -> metres outwards; open_ = share of the circle left open at the front"""
    c = curve(rings, 5)

    def fn(u, v):
        q = c[min(len(c) - 1, int(round(v * (len(c) - 1))))]
        a = math.pi / 2 + math.pi * open_ + u * 2 * math.pi * (1 - open_)
        ca, sa = math.cos(a), math.sin(a)
        k = 1 + (ripple(a, q[0]) / max(q[1], .05) if ripple else 0.)
        return (q[1] * k * math.copysign(abs(ca) ** (2 / p), ca), q[3] + q[2] * k * math.copysign(abs(sa) ** (2 / p), sa), q[0])
    g.sheet(fn, n, len(c) - 1, mat)


def oval(g, x, y, rx, ry, z0, z1, mat, n=22, top=None):
    """an oval slice standing on the floor: soles"""
    b = len(g.v)
    ring = [(x + rx * math.cos(t), y + ry * math.sin(t)) for t in (2 * math.pi * k / n for k in range(n))]
    g.v += [(a, c, z0) for a, c in ring] + [(a, c, z1) for a, c in ring]
    for k in range(n):
        k2 = (k + 1) % n
        g.face((b + k, b + k2, b + n + k2, b + n + k), mat, True)
    g.face([b + n + k for k in range(n)], top or mat)


def corkscrew(g, p, d, length, r, w, mat, turns=2.3, ph=0., drop=.4, sway=0., n=17):
    """one curl: starts at p, leaves along d, falls by drop of its length; r = radius of the winding, w = of the strand itself"""
    d = np.array(d, float)
    u = np.cross(d, (0, 0, 1.)) if abs(d[2]) < .9 else np.cross(d, (1., 0, 0))
    u /= np.linalg.norm(u)
    v = np.cross(d, u)
    P, R = [], []
    for i in range(n + 1):
        t = i / n
        c = np.array(p) + d * length * t + np.array((0, 0, -1.)) * length * drop * t * t + np.array(sway) * t
        a, k = 2 * math.pi * turns * t + ph, r * min(1., 3.5 * t + .1) * (1 - .30 * t)
        P.append(tuple(c + (u * math.cos(a) + v * math.sin(a)) * k))
        R.append(w * (1 - .55 * t ** 3))
    g.tube(P, R, mat, 5)


def shoe(g, x, y, turn, c='#c23028', white='#ece6da'):
    """a canvas sneaker seen from behind: heel strip, white rubber, the tongue of the lace"""
    a = len(g.v)
    W, C = flat(white, .55, .3), weave(c, .8, .8)
    oval(g, 0, .045, .070, .150, .002, .036, W)
    g.ball(0, .050, .058, .064, C, 16, .058, .138)
    g.tube([(0, -.030, .09), (0, -.045, .115), (0, -.040, .150)], [.060, .062, .056], C, 14)
    g.tube([(0, -.098, .034), (0, -.106, .075), (0, -.098, .135)], [.013, .014, .012], W, 8)
    g.ball(0, .150, .042, .052, W, 12, .032, .045)
    g.turn(turn, 0, 0, a)
    g.shift(x, y, 0, a)


def ribbon(g, p0, reach, w, mat, wave=.06, phase=0., k=1.3, twist=.5, n=26):
    """a flying band: from p0 along reach, waving across; its edge turns while it flies"""
    d = np.array(reach, float)
    L = np.linalg.norm(d)
    side = np.cross(d / L, (0, 0, 1))
    side /= np.linalg.norm(side)
    up = np.cross(side, d / L)

    def fn(u, v):
        t = u
        s_ = math.sin(2 * math.pi * (k * t - phase))
        c = np.array(p0) + d * t + up * (wave * t * s_) + side * (wave * .55 * t * math.sin(2 * math.pi * (k * .8 * t - phase + .3)))
        a = twist * math.sin(2 * math.pi * (k * .7 * t - phase + .15)) * t
        e = up * math.cos(a) + side * math.sin(a)
        return tuple(c + e * w * (v - .5) * (1. + .35 * t))
    g.sheet(fn, n, 2, mat)


def place(at, turn, objs):
    """from their own space into the street"""
    m = core.bpy and (Vector((at[0], at[1], at[2] if len(at) > 2 else 0.)))
    for o in objs:
        o.location = m
        o.rotation_euler = (0, 0, math.radians(turn))
    return objs


# ---------------------------------------------------------------------------------------------- Nico
def nico(at, turn=90, phase=0., hand=None):
    """yellow jacket, red headband, fists in tape. hand = 'hold': the right hand hangs open and a little out, for somebody else's"""
    Y, YD, RED = weave('#dda028', .74), ribbed('#b4771c'), weave('#c02c26', .78)
    J, SK, HAIR, TAPE = weave('#24509c', .58, .92, 1.3), skin('#c08656'), strands(), weave('#e6dfd0', .8, .85, 2.)
    blow = lambda q: math.sin(2 * math.pi * (phase + q))
    out = []
    with grab() as objs:
        g = G('nico legs')
        limb(g, [(-.090, 0, .76, .118), (-.112, .012, .58, .104), (-.135, .028, .40, .086), (-.146, .006, .22, .082), (-.150, -.010, .085, .080)], J, 18, 8, .045, .5, 3)
        limb(g, [(.090, 0, .76, .118), (.120, .020, .58, .104), (.158, .044, .40, .086), (.184, .022, .22, .082), (.196, .004, .085, .080)], J, 18, 8, .045, .5, 5)
        g.ball(0, -.012, .735, .196, J, 20, .115, .148)
        g.build()
        g = G('nico shoes')
        shoe(g, -.150, .0, .10)
        shoe(g, .200, .015, -.20)
        g.build()
        # the jacket: a blouson that bags over its knitted hem and lifts a little in the wind
        g = G('nico jacket')
        sway = lambda z: max(0., .95 - z) * (.05 + .03 * blow(.1))
        crease = lambda a, z: .0075 * math.sin(7 * a + 26 * z) * (1 if z > .74 else .2) + .009 * math.sin(3 * a - 11 * z + 1.) \
            + .012 * math.exp(-((z - .79) / .06) ** 2) * math.sin(11 * a + 2.2 * blow(0.))
        shell(g, [(.690, .206, .156, -.004), (.730, .226, .174, -.006), (.80, .232, .180, -.010), (.90, .226, .172, -.008), (.99, .238, .168, -.004),
                  (1.075, .236, .150, .000), (1.125, .186, .128, .002), (1.165, .112, .100, .006), (1.185, .092, .092, .008)], Y, 48, 2.5, crease)
        for i, (x, y, z) in enumerate(g.v):
            g.v[i] = (x - sway(z), y - sway(z) * .5, z)
        g.build()
        g = G('nico hem')
        shell(g, [(.640, .200, .150, -.004), (.655, .207, .157, -.004), (.690, .209, .159, -.004), (.705, .206, .156, -.004)], YD, 48, 2.5)
        for i, (x, y, z) in enumerate(g.v):
            g.v[i] = (x - sway(z) * .92, y - sway(z) * .46, z)
        g.build()
        g = G('nico seams')                                                 # yoke, back seam, collar
        dark = flat('#8a5c18', .9)
        g.tube([(-.226 + .452 * i / 16, -.152 - .010 * math.sin(math.pi * i / 16) + .06 * abs(i / 8 - 1) ** 4, 1.045 + .012 * math.sin(math.pi * i / 16)) for i in range(17)], .0035, dark, 5)
        g.build()
        g = G('nico collar')
        shell(g, [(1.150, .118, .108, .006), (1.185, .124, .116, .004), (1.225, .130, .124, .000), (1.236, .124, .118, .002), (1.190, .108, .100, .006)], YD, 40, 2.2, None, .16)
        g.build()
        for sd, name in ((-1, 'left'), (1, 'right')):
            o = hand if sd > 0 else None
            sh, el, wr = (.212 * sd, 0, 1.080), (.318 * sd, -.040, .880), (.344 * sd, .016, .705)
            if o == 'hold':
                el, wr = (.305 * sd, -.030, .880), (.372 * sd, .030, .700)
            g = G('nico sleeve ' + name)
            path = [(*sh, .088), (.275 * sd, -.022, .985, .080), (*el, .073), (.336 * sd if o is None else .342 * sd, -.014, .785, .066), (*wr, .056)]
            limb(g, path, Y, 18, 8, .05, .52, 7 + sd)
            g.ball(sh[0] * .93, 0, sh[2] - .004, .092, Y, 16, .086, .096)
            g.build()
            c = curve(path, 8)
            g = G('nico stripe ' + name)
            g.tube([tuple(q[:3]) for q in c[9:13]], [q[3] * 1.055 for q in c[9:13]], RED, 18, False)
            g.build()
            d = Vector(wr) - Vector(el)
            d.normalize()
            w = Vector(wr)
            g = G('nico cuff ' + name)
            g.tube([tuple(w - d * .035), tuple(w), tuple(w + d * .022)], [.060, .060, .055], YD, 16)
            g.build()
            g = G('nico hand ' + name)
            f = w + d * .072
            g.tube([tuple(w + d * .01), tuple(w + d * .045)], [.036, .040], TAPE, 14)
            g.ball(f.x, f.y, f.z, .046, TAPE, 14, .052, .052)
            for k in range(4):                                              # the fingers rolled in
                g.ball(f.x + sd * .012, f.y + .030 - k * .021, f.z - .042 - .004 * (k in (1, 2)), .0175, SK, 9, .022, .016)
            g.ball(f.x - sd * .038, f.y + .034, f.z - .006, .018, SK, 9, .030, .020)
            for q in (.028, .052, .078):
                a = w + d * q
                g.tube([tuple(a - d * .004), tuple(a + d * .004)], [.0475 if q > .03 else .042] * 2, flat('#b8ae9c', .9), 14, False)
            g.build()
        g = G('nico neck')
        g.tube([(0, .010, 1.13), (0, .012, 1.20), (0, .018, 1.28)], [.082, .070, .072], SK, 16)
        g.build()
        g = G('nico head')
        g.ball(0, .030, 1.400, .200, SK, 24, .205, .205)
        for sd in (-1, 1):
            g.ball(sd * .206, .010, 1.372, .026, SK, 12, .052, .040)
        g.build()
        # hair: a cap, and the spikes everybody on Kettle Street knows him by
        g = G('nico hair')
        g.ball(0, -.006, 1.424, .219, HAIR, 26, .208, .220)
        r = random.Random(4)
        spikes = [(a, .385 + r.uniform(-.02, .03), -.06, .088) for a in (12, 34, 57, 79, 101, 124, 147, 169)]
        spikes += [(a, .345 + r.uniform(-.02, .02), -.60, .082) for a in (24, 58, 90, 122, 156)]
        spikes += [(a, .310, -1.25, .078) for a in (48, 88, 130)]
        spikes += [(a, .360, .62, .085) for a in (40, 80, 120)]
        for a, L, back, w in spikes:
            t = math.radians(a + r.uniform(-4, 4))
            d = np.array((math.cos(t), back, math.sin(t) + .08))
            d /= np.linalg.norm(d)
            c0 = np.array((0, -.004, 1.452))
            bend = np.array((-.018 - .014 * blow(a / 400), -.01, .022))
            q = [c0 + d * .10, c0 + d * .19, c0 + d * (L * .80) + bend * .5, c0 + d * L + bend * 1.6]
            g.tube([tuple(v[:3]) for v in curve([(*v, 0) for v in q], 4)],
                   [v[0] for v in curve([(w,), (w * .86,), (w * .40,), (.004,)], 4)], HAIR, 9)
        for sd in (-1, 1):                                                  # tufts under the band, by the ears and in the neck
            for q0, q1, w in (((sd * .19, -.05, 1.372), (sd * .262, -.075, 1.302), .046), ((sd * .13, -.160, 1.310), (sd * .165, -.205, 1.232), .050),
                              ((sd * .045, -.185, 1.300), (sd * .060, -.225, 1.212), .050)):
                g.tube([q0, tuple(np.array(q0) * .45 + np.array(q1) * .55), q1], [w, w * .62, .004], HAIR, 8)
        g.build()
        g = G('nico band')
        shell(g, [(1.402, .2215, .222, -.006), (1.410, .2285, .229, -.006), (1.444, .2290, .2295, -.006), (1.452, .222, .2225, -.006)], RED, 48, 2.05)
        for i, (x, y, z) in enumerate(g.v):
            g.v[i] = (x, y, z + y * .10)
        g.ball(-.012, -.246, 1.404, .030, RED, 12, .027, .024)
        g.build()
        g = G('nico tails')
        ribbon(g, (-.020, -.250, 1.402), (-.46, -.13, .070), .052, RED, .075, phase, 1.25, .7)
        ribbon(g, (-.015, -.252, 1.396), (-.36, -.15, -.110), .050, RED, .070, phase + .32, 1.15, .8)
        g.build()
    out += objs
    return place(at, turn, out)


# ---------------------------------------------------------------------------------------------- Tess
def tess(at, turn=90, phase=0., lean=0., hand=None):
    """copper curls, denim jacket with the sleeves rolled, headphones round the neck. lean = metres her head comes over to her
    left (towards him); hand = where his right hand is, in her own space: hers goes there"""
    DN, DND, K_ = weave('#2c5a9e', .60, .92, 1.3), weave('#204a86', .62, .92, 1.3), weave('#26242c', .7, .85)
    SK, HAIR, W = skin('#b87c4c'), curls(), flat('#ece8e0', .5)
    blow = lambda q: math.sin(2 * math.pi * (phase + q))
    with grab() as objs:
        g = G('tess legs')
        limb(g, [(-.080, 0, .72, .106), (-.092, .012, .56, .092), (-.100, .030, .39, .070), (-.104, .004, .21, .062), (-.106, -.008, .085, .058)], K_, 18, 8, .03, .5, 13)
        limb(g, [(.080, 0, .72, .106), (.096, .006, .56, .092), (.112, .014, .39, .070), (.120, -.004, .21, .062), (.124, -.012, .085, .058)], K_, 18, 8, .03, .5, 15)
        g.ball(0, -.014, .705, .172, K_, 20, .110, .142)
        shell(g, [(.70, .160, .130, -.008), (.76, .148, .118, -.004), (.86, .146, .112, .0)], K_, 32, 2.2)
        g.build()
        g = G('tess shoes')
        shoe(g, -.106, .0, .06, '#e4ded2')
        shoe(g, .126, .0, -.18, '#e4ded2')
        g.build()
        g = G('tess jacket')
        crease = lambda a, z: .007 * math.sin(6 * a + 24 * z) + .008 * math.sin(3 * a - 13 * z + 2.) + .008 * math.exp(-((z - .81) / .05) ** 2) * math.sin(9 * a + 2 * blow(.2))
        shell(g, [(.775, .186, .146, -.004), (.80, .190, .150, -.004), (.88, .184, .142, -.004), (.98, .192, .142, -.002), (1.055, .190, .128, .0),
                  (1.100, .152, .110, .002), (1.135, .092, .086, .006), (1.150, .078, .078, .008)], DN, 44, 2.4, crease)
        g.build()
        g = G('tess seams')
        gold = flat('#c8903c', .8)
        for q in (-1, 1):
            g.tube([(q * (.055 + .05 * t), -.149 + .012 * t, .79 + .23 * t) for t in (0, .25, .5, .75, 1.)], .0028, gold, 5)
        g.tube([(-.182 + .364 * i / 14, -.128 - .012 * math.sin(math.pi * i / 14) + .05 * abs(i / 7 - 1) ** 4, 1.022) for i in range(15)], .0028, gold, 5)
        shell(g, [(.762, .180, .140, -.004), (.768, .191, .151, -.004), (.798, .193, .153, -.004), (.803, .186, .146, -.004)], DND, 44, 2.4)
        g.build()
        g = G('tess collar')
        shell(g, [(1.115, .104, .098, .006), (1.150, .112, .108, .002), (1.175, .118, .114, -.002), (1.160, .124, .122, -.004), (1.120, .130, .126, -.004)], DND, 36, 2.2, None, .18)
        g.build()
        for sd, name in ((-1, 'left'), (1, 'right')):
            sh, el, wr = (.172 * sd, 0, 1.055), (.262 * sd, -.040, .880), (.268 * sd, .030, .725)
            if hand and sd < 0:
                wr = tuple(hand)
                el = tuple((np.array(sh) + np.array(wr)) / 2 + np.array((-.02, -.050, -.01)))
            g = G('tess sleeve ' + name)
            a, b = np.array(el), np.array(wr)
            path = [(*sh, .074), (*((np.array(sh) + a) / 2 + np.array((sd * .012, 0, 0))), .066), (*el, .060), (*(a * .62 + b * .38), .056)]
            limb(g, path, DN, 16, 8, .05, .6, 17 + sd)
            g.ball(sh[0] * .94, 0, sh[2] - .004, .078, DN, 14, .074, .080)
            q = a * .62 + b * .38
            d = (b - a) / np.linalg.norm(b - a)
            g.tube([tuple(q - d * .035), tuple(q), tuple(q + d * .008)], [.064, .064, .058], DND, 16)
            g.build()
            g = G('tess arm ' + name)
            g.tube([tuple(q - d * .01), tuple(b - d * .02), tuple(b + d * .02)], [.043, .034, .033], SK, 14)
            f = b + d * .055
            g.ball(*f, .036, SK, 12, .046, .040)
            for k in range(4):
                g.ball(f[0] + sd * .006, f[1] + .026 - k * .017, f[2] - .042, .013, SK, 8, .024, .013)
            g.build()
        # everything above the shoulders leans over as one
        tilt = math.atan2(lean, .42)

        def over(g_):
            c, n = math.cos(-tilt), math.sin(-tilt)
            g_.v = [(x * c + (z - 1.10) * n, y, 1.10 - x * n + (z - 1.10) * c) if z > 1.10 else (x, y, z) for x, y, z in g_.v]
        g = G('tess neck')
        g.tube([(0, .010, 1.09), (0, .012, 1.16), (0, .018, 1.24)], [.066, .054, .056], SK, 14)
        over(g)
        g.build()
        g = G('tess phones')
        P = flat('#2c2a34', .35, .5)
        g.tube([(.128 * math.cos(t), .010 - .128 * math.sin(t), 1.178 + .018 * math.sin(t)) for t in (math.pi * k / 18 for k in range(-1, 20))], .011, P, 10)
        for sd in (-1, 1):
            g.lathe([(0, -.022), (.036, -.022), (.044, -.012), (.044, .012), (.030, .020), (0, .022)], sd * .128, .045, 1.165, P, 18, 'x')
            g.lathe([(.0, .0221), (.020, .0222), (.020, .026), (0, .026)], sd * .128, .045, 1.165, weave('#c02c26', .8), 14, 'x')
        g.build()
        g = G('tess head')
        g.ball(0, .030, 1.365, .185, SK, 22, .195, .190)
        for sd in (-1, 1):
            g.ball(sd * .190, .014, 1.335, .022, SK, 10, .044, .034)
        over(g)
        g.build()
        g = G('tess hair')
        r = random.Random(12)
        TONES = curls('#5e200a', '#7c2c10'), HAIR, curls('#b04a18', '#dc7830')
        g.ball(0, -.012, 1.375, .196, TONES[0], 24, .192, .190)
        shell(g, [(1.125, .120, .100, -.030), (1.20, .185, .150, -.030), (1.29, .205, .180, -.022), (1.38, .200, .190, -.014)], TONES[0], 32, 2.2)
        n = 165
        for k in range(n):                                                  # corkscrews, evenly strewn over the head (golden angle), none on the face
            z = 1 - 2 * (k + .5) / n
            t = k * 2.39996
            q = math.sqrt(1 - z * z)
            x, y = q * math.cos(t), q * math.sin(t)
            if y > .50 and z < .50 or z < -.92:
                continue
            low = max(0., .35 - z)                                          # the lower, the longer and the wider they fall
            d = np.array((x * (1.05 + .25 * low), y * .9, z * .75 + .10))
            d /= np.linalg.norm(d)
            p = np.array((x * .186, -.012 + y * .182, 1.375 + z * .182))
            sway = np.array((-.010 * blow(k * .013) * (1 + low), 0, 0))
            corkscrew(g, p, d, r.uniform(.085, .115) * (1 + .55 * low), r.uniform(.019, .027), r.uniform(.0115, .0155), TONES[r.choice((0, 1, 1, 1, 2, 2))],
                      r.uniform(1.5, 2.3), r.uniform(0, 6.28), .30 + .55 * low, sway)
        for k in range(30):                                                 # and some that fall into the neck and over the collar
            a = math.pi * (1.04 + .92 * k / 29)
            p = np.array((.165 * math.cos(a), -.022 + .150 * math.sin(a), r.uniform(1.20, 1.27)))
            corkscrew(g, p, np.array((math.cos(a) * .62, math.sin(a) * .5, -.60)), r.uniform(.09, .14), r.uniform(.018, .026), r.uniform(.011, .0145),
                      TONES[r.choice((0, 1, 1, 2))], r.uniform(1.7, 2.5), r.uniform(0, 6.28), .5, np.array((-.012 * blow(k * .03), 0, 0)))
        over(g)
        g.build()
    return place(at, turn, objs)
