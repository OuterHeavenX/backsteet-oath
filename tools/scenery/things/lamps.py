"""The eight lamps of A Hundred Lamps (make.py thing lamps [names]): what goes on when a night call is won. 0 = has not burnt for years, 1 = burns.
They are the ten small drawings of ui2/lamps.png (tools/art2/ui/gen_lamps.py) as things of glass, tin, paper and brass, with what they hang from.

The foot of every picture is the MIDDLE OF THE GLASS. The arm comes out of the wall on the left (its plate is 15 units left of the glass), so the same
lamp can hang on a wall or on a post of its own (lamp_own_post: 0 canal, 1 bridge, 2 plaza; its foot is on the ground, its middle under the plate).
The small white plate or tag is empty: the game writes the lamp's number on it (call_lamp.gd, Bulb.TAG has its middle).

lamp_old_quarter   a bare bulb under a tin saucer, iron gooseneck, a cobweb;   lamp_canal_market  red paper, patched, on a pulley
lamp_ironworks     a works lamp in its cage, on a pipe with a clamp;           lamp_neon_mile     a star of two tubes on two chains
lamp_underline     a miner's lantern on a chain;                               lamp_floodgate     a ship's lantern of green glass, on a davit with a rope
lamp_uptown        a globe with a moon, a brass scroll, a sticking plaster;    lamp_boardwalk     a white bulb of the fair on a striped cord, with a shell

Three small things besides: harold_bits  what falls out of a walrus (0 button, 1 four dimes, 2 a tooth, 3 a card);
lost_tag  the label of the lost property, as big as it hangs over the picture (its foot = the middle of its upper edge; the game writes on it);
worn_label  the same on his jacket"""
import math
import os
import tempfile

import bpy
import numpy as np
from PIL import Image

from kit.arch import *
from scn import core, geo
from scn.all import *

INK = '#241a2c'
TILT = .325                          # what stands a metre nearer shows this much lower: lift it by that and it lies where it is meant to


class At:
    """screen units around the middle of the glass"""
    def __init__(s, K):
        s.x0, s.z0 = X(K.u), Z(K.y)

    def x(s, a):
        return s.x0 + a / 28.

    def z(s, b, y=0.):
        return s.z0 + b / 26.63 - y * TILT

    def p(s, a, b, y=0.):
        return (s.x(a), y, s.z(b, y))

    def line(s, pts, y=0.):
        return [s.p(q[0], q[1], q[2] if len(q) > 2 else y) for q in pts]


u = lambda n: n / 28.


def curve(pts, n=5):
    """a smooth way through the points (Catmull-Rom)"""
    q = [np.array(p, float) for p in pts]
    q = [2 * q[0] - q[1]] + q + [2 * q[-1] - q[-2]]
    out = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]
        for k in range(n):
            t = k / n
            out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return out + [tuple(q[-2])]


def shine(o, name, a, b, w, h, y, stops, glow, core_at=(0., 0.), form='round', gamma=1.):
    """a picture of light: stops = [(0..1 from the middle, color)], its rim fades. In front of the glass, so that the glass is white in the middle and has its color at the rim"""
    n = 160
    v, k = np.mgrid[0:n, 0:n] / (n - 1.) * 2 - 1
    d = np.sqrt((k - core_at[0]) ** 2 + (v - core_at[1]) ** 2) ** gamma
    e = np.sqrt(k ** 2 + v ** 2) if form == 'round' else np.maximum(np.abs(k), np.abs(v) ** 1.0)
    c = [tuple(int(s[1][i:i + 2], 16) for i in (1, 3, 5)) for s in stops]
    rgb = np.stack([np.interp(d, [s[0] for s in stops], [q[i] for q in c]) for i in range(3)], -1)
    al = np.clip((1 - e) / .22, 0, 1)
    al = al * al * (3 - 2 * al) * 255
    path = os.path.join(tempfile.gettempdir(), 'lamps_%s_%d.png' % (name, os.getpid()))
    Image.fromarray(np.dstack([rgb, al]).astype('uint8'), 'RGBA').save(path)
    card(path, o.x(a), o.z(b, y), u(w), h / 26.63, y=y, glow=glow, name='shine noink ' + name)


def blob(g, o, a, b, rx, rz, mat, y=0., ry=None, n=24):
    g.ball(o.x(a), y, o.z(b, y), u(rx), mat, n, rz=rz / 26.63, ry=u(ry if ry else rx))


def turned(g, o, a, prof, mat, y=0., n=26):
    """profile [(radius, height)] in units"""
    g.lathe([(u(r), h / 26.63) for r, h in prof], o.x(a), y, o.z(0, y), mat, n)


def ring(g, o, a, b, r, t, mat, y=0., flat_=False, n=22):
    if flat_:                        # lies: a hoop round the lamp
        g.tube([(o.x(a) + u(r) * math.cos(k * math.tau / n), y + u(r) * math.sin(k * math.tau / n), o.z(b, y)) for k in range(n + 1)], u(t), mat, 6)
    else:
        g.tube([(o.x(a) + u(r) * math.cos(k * math.tau / n), y, o.z(b, y) + r / 26.63 * math.sin(k * math.tau / n)) for k in range(n + 1)], u(t), mat, 6)


def front_hoop(o, name, b, r, y, t, mat):
    """the near half of a hoop that lies round the lamp, drawn in front of its light"""
    g = G(name + ' noink')
    g.tube(o.line([(r * math.sin(a), b - r * .335 * math.cos(a)) for a in [(-1.32 + 2.64 * j / 18) for j in range(19)]], y), u(t), mat, 6)
    g.build()


def smooth(prof, n=4):
    return [(max(0., a), b) for a, b in curve(prof, n)]


def chain(g, o, a0, b0, a1, b1, mat, y=0., size=1.5):
    L = math.hypot(a1 - a0, b1 - b0)
    n = max(1, round(L / (size * 1.5)))
    dx, dz = (a1 - a0) / L, (b1 - b0) / L
    for k in range(n):
        t = (k + .5) / n
        cx, cz, w = a0 + (a1 - a0) * t, b0 + (b1 - b0) * t, size * (.55 if k % 2 == 0 else .18)
        g.tube([o.p(cx + dx * size * math.cos(q) - dz * w * math.sin(q), cz + dz * size * math.cos(q) + dx * w * math.sin(q), y) for q in [i * math.tau / 10 for i in range(11)]], u(.36), mat, 5)


def screw(g, o, a, b, y):
    g.lathe([(u(.8), 0), (u(.7), -.012), (0, -.018)], o.x(a), y, o.z(b, y), metal('#b8b0a8', .4, .2, .3), 10, 'y')


def plate(g, o, a, b, w, h, mat, y=.03, round_=1.2):
    x0, x1, z0, z1, r = a - w / 2, a + w / 2, b - h / 2, b + h / 2, round_
    c = [(x0 + r, z0), (x1 - r, z0), (x1, z0 + r), (x1, z1 - r), (x1 - r, z1), (x0 + r, z1), (x0, z1 - r), (x0, z0 + r)]
    g.slab([(o.x(p), o.z(q, y)) for p, q in c], y - .03, y + .02, mat)


def tag(o, a, b, w, h, y, paper=False, string=None):
    """empty: the game writes the number on it"""
    g = G('tag of the list')
    rim, face = (flat('#8a6a48', .9), flat('#f0e2bc', .9)) if paper else (flat('#2c4a86', .3), flat('#f6f2e6', .25))
    plate(g, o, a, b, w, h, rim, y, 1.)
    plate(g, o, a, b, w - 1.2, h - 1.2, face, y - .012, .7)
    if string:
        g.tube(o.line([(a, b + h / 2 - .4), string], y - .02), u(.28), flat('#c8b48a', .9), 5)
    g.build()


def lamp_light(o, c, power=5., a=0., b=0., y=-.62):
    light('POINT', o.p(a, b, y), power, c, .12)
    light('POINT', o.p(a, b + 11, -.30), power * .5, c, .08)


def dead(c='#7c7f94', grime=.75):
    return paint(c, .16, .0, grime, under='#5a5460', bump=.02)


# ================================================================================================= eight of a hundred
def lamp_old_quarter(K, i):
    o, on, g = At(K), i == 1, G('gooseneck')
    I = metal('#4a4450', .5, .45, .4, .7)
    plate(g, o, -15, 8, 6, 13, I, .05)
    for b in (3.6, 12.4):
        screw(g, o, -15, b, .0)
    g.tube(o.line(curve([(-15, 6, .0), (-14.4, 12, -.06), (-10.5, 17.4, -.08), (-4.6, 18.8, -.08), (-.8, 16.4, -.08), (0, 11.5, -.08)])), u(1.25), I, 10)
    tape = flat('#3f78b4', .7)
    for q in range(3):                                                                        # where it had come apart
        g.tube(o.line([(-9.6 + q * 1.1, 17.9 + q * .2, -.08), (-8.7 + q * 1.1, 18.2 + q * .2, -.08)]), u(1.75 - .12 * (q % 2)), tape, 10)
    en, wh = paint('#2f7a62', .3, .5, .55, under='#8a4a30'), paint('#f0ead8', .35, .2, .5, under='#8a4a30')
    turned(g, o, 0, [(1.9, 12.2), (2.6, 11.6), (3.0, 9.6), (7.2, 7.4), (10.2, 5.0), (10.6, 4.4), (10.0, 4.4), (3, 6.6), (0, 6.6)], en, -.08, 34)
    turned(g, o, 0, [(10.62, 4.9), (10.9, 4.3), (10.4, 4.0)], wh, -.08, 34)
    tin = metal('#b0a894', .35, .2, .4, .7)
    turned(g, o, 0, [(0, 6.6), (2.9, 6.4), (2.9, 5.4), (2.5, 5.1), (2.9, 4.8), (2.9, 3.9), (2.5, 3.6), (0, 3.6)], tin, -.08, 20)
    g.build()
    b = G('the bulb')
    pear = [(2.5, 3.9), (2.8, 2.6), (4.4, .9), (6.3, -1.4), (7.1, -4.0), (6.7, -6.8), (4.8, -9.3), (2.2, -10.7), (0, -11.)]
    turned(b, o, 0, smooth(pear), emit('#ffb648', 2.4, 1.55) if on else dead('#8a8c9c'), -.08, 44)
    b.build()
    f = G('filament noink')
    fil = [(-1.6, 2.4), (-2.0, -1.6), (-3.0, -4.4), (-1.5, -2.6), (0, -5.0), (1.5, -2.6), (3.0, -4.4), (2.0, -1.6), (1.6, 2.4)]
    f.tube(o.line(fil, -.40), u(.78 if on else .42), emit('#fffbe8', 6., 4.2) if on else flat('#40343c', .6), 6)
    f.build()
    if on:
        shine(o, 'oq', 0, -4, 13.6, 13.6, -.36, [(0, '#fff2b8'), (.45, '#ffe08a'), (.8, '#ffc050'), (1.1, '#ffa634')], 1.35)
        lamp_light(o, '#ffc468', 5.5, 0, -5)
    else:
        blob(gl := G('glint noink'), o, -3.4, -2.4, .8, 2.2, flat('#e4e8f4', .3), -.33, .3, 10)
        gl.build()
    w = G('cobweb noink')                                                                     # nobody has been up here
    s = flat('#d8d4e0', .9)
    hub, ends = (-7.2, 11.4), [(-12.6, 14.6), (-9.6, 16.6), (-4.6, 17.6), (-2.6, 13.2), (-3.4, 9.4), (-7.0, 7.4), (-13.0, 6.6)]
    for e in ends:
        w.tube(o.line([hub, e], -.02), u(.13), s, 4)
    for r in (.36, .62, .86):
        w.tube(o.line([(hub[0] + (e[0] - hub[0]) * r, hub[1] + (e[1] - hub[1]) * r) for e in ends], -.02), u(.12), s, 4)
    w.build()
    tag(o, -15, -3.4, 10.5, 7., .02)


def lamp_canal_market(K, i):
    o, on, g = At(K), i == 1, G('bracket')
    W, I = wood('#7a4a34', .5, .6, .5, along='x'), metal('#4c4650', .5, .4, .4, .7)
    plate(g, o, -15, 11, 5, 17, wood('#6a4030', .5, .6, .5, along='z'), .05, .6)
    g.box(o.x(-15), o.x(3), -.13, -.04, o.z(17, -.08), o.z(19.6, -.08), W)
    g.tube(o.line([(-14.4, 7.4), (-5.4, 17.2)], -.085), u(1.0), I, 8)
    for b in (5.0, 18.4):
        screw(g, o, -15, b, .0)
    g.tube(o.line([(0, 17.2), (0, 14.6)], -.09), u(.55), I, 6)
    for y in (-.135, -.05):
        g.lathe([(u(2.7), 0), (u(2.7), .016), (0, .016)], o.x(0), y, o.z(13.6, y), brass(), 20, 'y')
    g.lathe([(u(.8), 0), (u(.8), -.02), (0, -.03)], o.x(0), -.135, o.z(13.6, -.135), I, 10, 'y')
    rope = flat('#d8c08c', .95)
    g.tube(o.line(curve([(1.9, 10.2), (1.9, 14.6), (0, 15.9), (-1.9, 14.8), (-4.0, 11.6), (-9.6, 5.4), (-13.6, 2.4)]), -.10), u(.48), rope, 6)
    g.tube(o.line([(1.9, 10.6), (.1, 9.2)], -.10), u(.48), rope, 6)
    g.box(o.x(-16.6), o.x(-11.8), -.09, -.03, o.z(1.7, -.06), o.z(3.0, -.06), brass())         # the cleat, and what is left of the cord
    g.tube(o.line(curve([(-16.2, 3.4), (-12.2, 1.2), (-16.4, 1.2), (-12.4, 3.4), (-13.4, -1.0), (-15.6, -4.4), (-13.6, -5.4), (-13.0, -2.2)]), -.105), u(.48), rope, 6)
    cap, gold = flat('#33202c', .5), metal('#d8a848', .3, .1, .25, .6)
    turned(g, o, 0, [(0, 9.8), (3.8, 9.6), (4.2, 8.2), (4.2, 7.4), (0, 7.4)], cap, -.10, 24)
    turned(g, o, 0, [(4.35, 8.1), (4.45, 7.5)], gold, -.10, 24)
    turned(g, o, 0, [(0, -7.4), (4.1, -7.4), (4.1, -8.4), (3.6, -9.6), (0, -9.8)], cap, -.10, 24)
    turned(g, o, 0, [(4.2, -7.6), (4.3, -8.2)], gold, -.10, 24)
    g.ball(o.x(0), -.10, o.z(-10.8, -.10), u(1.3), gold, 12)
    red = flat('#d83a34', .8) if not on else emit('#ff5a34', 1.6, 1.5)
    for q in range(5):
        a = (q - 2) * .55
        g.tube(o.line([(a * .5, -11.4), (a, -14.), (a * 1.35, -18.2 + abs(q - 2) * .5)], -.11), u(.42), flat('#c83430', .8), 5)
    g.build()
    b = G('paper')
    n, prof = 7, []
    for k in range(n * 4 + 1):                                                                # paper between its hoops
        t = -1 + 2 * k / (n * 4.)
        prof.append((3.9 + 6.7 * math.sqrt(max(0, 1 - abs(t) ** 2.3)) + .34 * abs(math.sin(k * math.pi / 4.)), t * 7.6))
    turned(b, o, 0, prof[::-1], red if on else paint('#a8403c', .8, .0, .75, under='#6a3030', bump=.02), -.10, 40)
    b.build()
    h = G('hoops noink')
    for k in range(1, n):
        t = -1 + 2 * k / n
        ring(h, o, 0, t * 7.6, 3.9 + 6.7 * math.sqrt(1 - abs(t) ** 2.3) + .1, .24, flat('#8a2426', .8) if not on else emit('#c02c1c', 1., .9), -.10, True, 36)
    h.build()
    if on:
        shine(o, 'cm', 0, -.4, 19.4, 14.6, -.53, [(0, '#fff6c8'), (.3, '#ffe088'), (.65, '#ff9c48'), (1., '#ff5a34')], 1.35)
        for k in range(1, n):                                                                 # its hoops show through
            t = -1 + 2 * k / n
            front_hoop(o, 'hoop before the light %d' % k, t * 7.6, 3.9 + 6.7 * math.sqrt(1 - abs(t) ** 2.3), -.56, .22, emit('#ec5c28', 1., 1.15))
        lamp_light(o, '#ff7a48', 5.5)
    p = G('patch')                                                                             # somebody was fond of it
    c = [(3.0, -3.8), (8.0, -3.0), (7.4, 2.0), (2.6, 1.4)]
    p.slab([(o.x(a), o.z(z, -.59)) for a, z in c], -.595, -.582, flat('#f0b46a', .9) if not on else emit('#ffd890', 1.6, 1.7))
    p.build()
    s = G('stitches noink')
    for (a0, b0), (a1, b1) in zip(c, c[1:] + c[:1]):
        for t in (.2, .5, .8):
            a, z, nx, nz = a0 + (a1 - a0) * t, b0 + (b1 - b0) * t, b1 - b0, a0 - a1
            L = math.hypot(nx, nz) or 1
            s.tube(o.line([(a - nx / L * .9, z - nz / L * .9), (a + nx / L * .9, z + nz / L * .9)], -.605), u(.24), flat('#5a2028', .9), 4)
    s.build()
    tag(o, -12.4, -10.2, 9.6, 6.6, -.06, True, (-13.3, -4.6))


def lamp_ironworks(K, i):
    o, on, g = At(K), i == 1, G('pipe and clamp')
    P, I = metal('#8c8a90', .4, .5, .5, .7), metal('#4c4650', .5, .4, .4, .7)
    plate(g, o, -15, 11, 6, 13, I, .05)
    for b in (6.6, 15.4):
        screw(g, o, -15, b, .0)
    g.tube(o.line(curve([(-15, 13.4, .0), (-13.6, 13.4, -.06), (-10, 13.4, -.08), (-3.4, 13.4, -.08), (-.6, 12.9, -.08), (0, 10.4, -.08), (0, 8, -.08)])), u(1.55), P, 12)
    for a in (-9.6, -7.0):                                                                    # the clamp
        g.tube(o.line([(a, 13.4), (a + .9, 13.4)], -.08), u(2.3), I, 12)
    g.box(o.x(-9.8), o.x(-5.9), -.13, -.03, o.z(15.4, -.08), o.z(17.4, -.08), I)
    for a in (-9, -6.7):
        screw(g, o, a, 16.4, -.13)
    g.tube(o.line([(-3.6, 13.4), (-2.4, 13.4)], -.08), u(2.1), P, 12)
    Y = paint('#d89a34', .4, .6, .6, under='#5a3a30')
    turned(g, o, 0, [(0, 9.8), (2.7, 9.6), (3.2, 8.2), (6.4, 6.6), (8.2, 4.4), (8.6, 3.0), (8.0, 2.6), (0, 2.8)], Y, -.08, 32)
    g.build()
    b = G('jar')
    turned(b, o, 0, [(4.9, 2.9), (5.3, 1.6), (5.4, -5.0), (4.7, -7.8), (2.6, -9.6), (0, -10.1)], emit('#ffa030', 2., 1.6) if on else dead('#7e8088', .9), -.08, 28)
    b.build()
    if on:
        shine(o, 'iw', 0, -2.8, 11.8, 14.2, -.295, [(0, '#fffbe2'), (.4, '#ffeaa0'), (.8, '#ffb83c'), (1.1, '#ff9424')], 1.6)
        lamp_light(o, '#ffae50', 5.5, 0, -3)
    else:
        f = G('burnt wire noink')
        f.tube(o.line([(-1.4, 2.0), (-1.8, -2.4), (-.7, -4.0)], -.30), u(.36), flat('#3a3038', .6), 5)
        f.tube(o.line([(1.4, 2.0), (1.8, -2.4), (1.2, -5.4)], -.30), u(.36), flat('#3a3038', .6), 5)
        blob(f, o, -3.2, -1.6, .55, 2.6, flat('#d8dce8', .3), -.262, .3, 10)
        f.build()
    c = G('cage')
    cm = metal('#6a5a5c', .45, .5, .4, .7) if not on else metal('#6a4a40', .45, .3, .3, .7)
    for k in range(8):
        a = (k + .5) * math.tau / 8
        x, y = math.cos(a), math.sin(a)
        c.tube([(o.x(r * x), -.08 + u(r) * y, o.z(h, -.08)) for r, h in ((7.0, 3.0), (7.3, -1), (7.1, -5.4), (5.4, -9.2), (2.4, -11.6), (.4, -12.2))], u(.52), cm, 6)
    for r, h in ((7.4, -1.6), (6.9, -6.4)):
        ring(c, o, 0, h, r, .5, cm, -.08, True, 30)
    c.ball(o.x(0), -.08, o.z(-12.4, -.08), u(1.1), cm, 10)
    c.build()
    m = G('mended with wire noink')
    for k in range(4):
        m.tube(o.line([(1.6, -3.0 - k * .55), (3.9, -3.3 - k * .55)], -.355), u(.26), flat('#e88a5a', .5), 5)
    m.build()
    tag(o, -15, -1.2, 10.5, 7., .02)


def star(r0, r1, a0=90., n=5):
    return [((r0 if k % 2 == 0 else r1) * math.cos(math.radians(a0 + k * 180. / n)), (r0 if k % 2 == 0 else r1) * math.sin(math.radians(a0 + k * 180. / n))) for k in range(2 * n)]


def lamp_neon_mile(K, i):
    o, on, g = At(K), i == 1, G('star of tin')
    back, I = paint('#4a3a6c' if not on else '#5a3a74', .45, .5, .55, under='#2c2030'), metal('#8a8490', .4, .3, .4, .7)
    g.slab([(o.x(a), o.z(b, 0)) for a, b in star(14.2, 7.6)], -.03, .06, back)
    for a in (-6.6, 6.6):
        chain(g, o, a, 4.8, a * .12, 19.6, I, -.02, 1.45)
    g.lathe([(u(2.6), 0), (u(2.6), -.03), (u(1.2), -.05), (0, -.05)], o.x(0), .05, o.z(20.6, .05), I, 18, 'y')
    ring(g, o, 0, 19.4, 1.5, .5, I, -.04)
    g.box(o.x(-2.4), o.x(2.4), -.12, -.03, o.z(-3.1, -.08), o.z(1.5, -.08), flat('#2c2438', .5))    # its little transformer
    g.tube(o.line(curve([(0, 1.6), (1.6, 6.2), (4.6, 11.4), (3.2, 16.6), (.8, 20.2)]), .02), u(.5), flat('#2a2030', .6), 6)
    g.build()
    for name, r0, r1, w, off, lit, cam, deadc in (('outer tube', 11.6, 5.7, 1.12, 0, '#ff4cb8', 2.3, '#9c8ca8'), ('inner tube', 7.4, 3.6, .86, 0, '#7af0ff', 2.3, '#8ca0b0')):
        t = G(name)
        q = star(r0, r1)
        pts = []
        for k in range(10):                                                                   # glass is bent, not folded
            p, a, b = np.array(q[k]), np.array(q[k - 1]), np.array(q[(k + 1) % 10])
            pts += [tuple(p + (a - p) * .16), tuple(p + (a + b - 2 * p) * .035), tuple(p + (b - p) * .16)]
        pts = pts[1:] + pts[:1] if name == 'outer tube' else pts + pts[:1]
        t.tube(o.line(pts, -.085), u(w), emit(lit, 5., cam) if on else paint(deadc, .15, .0, .7, bump=.0), 8)
        t.build()
        if on:
            c = G(name + ' heart noink')
            c.tube(o.line(pts, -.085 - u(w)), u(w * .34), emit('#fff2fb' if w > 1 else '#f2ffff', 6., 4.), 6)
            c.build()
    s = G('holders')
    for a, b in star(11.6, 5.7)[1::2]:
        s.box(o.x(a - .7), o.x(a + .7), -.135, -.03, o.z(b - .9, -.08), o.z(b + .9, -.08), flat('#e8e0ec', .4))
    s.build()
    e = G('sticking tape')                                                                     # the point that somebody walked into
    e.slab([(o.x(a), o.z(b, -.14)) for a, b in ((7.4, -9.6), (9.8, -7.0), (8.4, -5.8), (6.0, -8.4))], -.145, -.135, flat('#f0e0a8', .8))
    e.build()
    if on:
        lamp_light(o, '#ff78c8', 5.)
    tag(o, -13.4, -9.4, 9.6, 6.6, -.05, True, (-6.9, -5.6))


def lamp_underline(K, i):
    o, on, g = At(K), i == 1, G('brass of the lantern')
    B, I = metal('#b88a48', .32, .3, .5, .75), metal('#6c6870', .45, .4, .4, .7)
    turned(g, o, 0, [(0, -13.2), (6.6, -13.2), (7.0, -12.4), (6.8, -11.2), (6.0, -10.6), (6.0, -8.2), (6.5, -7.6), (6.3, -6.8), (0, -6.8)], B, -.08, 30)
    turned(g, o, 0, [(0, 5.4), (6.2, 5.4), (6.6, 6.2), (6.0, 7.0), (5.0, 7.6), (4.6, 10.2), (5.2, 10.8), (4.4, 11.8), (1.8, 13.2), (0, 13.4)], B, -.08, 30)
    for k in range(6):
        a = (k + .5) * math.tau / 6
        g.tube([(o.x(6.1 * math.cos(a)), -.08 + u(6.1) * math.sin(a), o.z(h, -.08)) for h in (-7, 5.6)], u(.55), B, 7)
    for k in range(9):                                                                        # air holes
        a = -math.pi / 2 + (k - 4) * .42
        g.ball(o.x(4.85 * math.cos(a)), -.08 + u(4.85) * math.sin(a), o.z(9.0, -.08), u(.5), flat('#241a20', .8) if not on else emit('#e8f2ff', 2., 2.2), 8)
    ring(g, o, 0, 15.2, 2.3, .55, I, -.08)
    chain(g, o, 0, 17.0, 0, 25.5, I, -.08, 1.6)
    g.tube(o.line(curve([(0, 26, -.08), (.9, 28.2, -.08), (0, 29.4, -.02), (0, 29.4, .04)])), u(.75), I, 8)
    plate(g, o, 0, 29.4, 5., 4.4, I, .06)
    g.box(o.x(-2.2), o.x(2.2), -.345, -.30, o.z(-10.4, -.32), o.z(-8.9, -.32), flat('#e8e4e0', .5))
    g.lathe([(u(1.1), 0), (u(1.1), -.05), (0, -.06)], o.x(5.0), -.27, o.z(-9.6, -.27), I, 12, 'y')
    g.build()
    b = G('chimney')
    turned(b, o, 0, [(5.0, -7), (5.3, -4), (5.3, 3), (4.8, 5.5)], emit('#a8ccff', 1.8, 1.35) if on else dead('#767a86', .95), -.08, 28)
    b.build()
    if on:
        shine(o, 'ul', 0, -.8, 11.2, 15.6, -.285, [(0, '#ffffff'), (.35, '#f4f8ff'), (.8, '#c4dcff'), (1.1, '#98c0ff')], 1.4)
        f = G('flame noink')
        f.slab([(o.x(a), o.z(z, -.32)) for a, z in ((-.0, 4.0), (-1.2, .6), (-1.9, -2.2), (-1.5, -4.6), (0, -5.6), (1.5, -4.6), (1.9, -2.2), (1.0, .8))], -.325, -.315, emit('#ffe8a8', 5., 3.4))
        f.slab([(o.x(a), o.z(z, -.33)) for a, z in ((0, -.4), (-1.0, -3.2), (0, -5.0), (1.0, -3.2))], -.335, -.328, emit('#fffdf0', 7., 4.6))
        f.build()
        lamp_light(o, '#d4e6ff', 5.)
    else:
        f = G('wick and soot noink')
        f.box(o.x(-.8), o.x(.8), -.30, -.28, o.z(-6.6, -.29), o.z(-4.4, -.29), flat('#2a2228', .9))
        blob(f, o, -3.0, -.2, .5, 3.0, flat('#dce0ec', .3), -.255, .3, 10)
        f.build()
        s = G('crack noink')
        s.tube(o.line([(1.0, 4.4), (2.2, 2.2), (1.4, .8), (3.0, -1.2)], -.275), u(.16), flat('#e8ecf4', .5), 4)
        s.build()
    tag(o, 9.4, -4.4, 8.4, 6.2, -.12, True, (3.6, 6.0))


def lamp_floodgate(K, i):
    o, on, g = At(K), i == 1, G('davit')
    I, B = paint('#3c4c58', .45, .6, .6, under='#8a4a30'), metal('#b8904c', .32, .35, .5, .75)
    plate(g, o, -15, 11, 6, 15, I, .05)
    for b in (5.4, 16.6):
        screw(g, o, -15, b, .0)
    g.tube(o.line(curve([(-15, 9, .0), (-14.4, 14.6, -.06), (-11.4, 19.4, -.08), (-6, 21.4, -.08), (-1.6, 20.8, -.08), (0, 18.6, -.08)])), [u(1.7)] * 8 + [u(1.35)] * 18, I, 10)
    rope = flat('#d8c490', .95)
    for q in range(5):                                                                        # lashed: the weld went in '81
        g.tube(o.line([(-13.9 + q * .52, 15.0 + q * .84, -.08), (-13.6 + q * .52, 15.5 + q * .84, -.08)]), u(2.15), rope, 10)
    g.tube(o.line(curve([(-13.4, 14.4), (-11.6, 11.2), (-12.8, 8.2), (-11.4, 5.8)]), -.10), u(.5), rope, 6)
    ring(g, o, 0, 15.4, 2.9, .65, B, -.08)
    turned(g, o, 0, [(0, 13.2), (2.0, 13.0), (2.4, 11.2), (4.0, 10.6), (4.2, 9.6), (7.0, 7.6), (7.4, 6.6), (0, 6.6)], B, -.08, 32)
    turned(g, o, 0, [(0, -7.0), (7.2, -7.0), (7.6, -7.8), (7.2, -9.8), (5.8, -10.8), (0, -10.8)], B, -.08, 32)
    g.build()
    b = G('green glass')
    turned(b, o, 0, smooth([(6.2, 6.8), (7.4, 4.0), (7.9, 0), (7.4, -4.0), (6.4, -7.2)]), emit('#4cd8b4', 1.8, 1.35) if on else dead('#4a7a6c', .8), -.08, 32)
    b.build()
    if on:
        shine(o, 'fl', 0, 0, 15.6, 14.4, -.37, [(0, '#fbfff2'), (.35, '#dcffec'), (.75, '#84f0d0'), (1.1, '#40d0ac')], 1.45)
        lamp_light(o, '#a4f4dc', 5.5)
    else:
        f = G('salt and glint noink')
        blob(f, o, -4.6, 1.0, .75, 3.0, flat('#cfeadf', .3), -.33, .3, 10)
        blob(f, o, 1.0, -1.6, 1.2, 2.6, flat('#35564e', .6), -.365, .2, 10)
        f.build()
    c = G('guard')
    for k in range(6):
        a = (k + .5) * math.tau / 6
        c.tube([(o.x(r * math.cos(a)), -.08 + u(r) * math.sin(a), o.z(h, -.08)) for r, h in ((7.0, 7.0), (8.4, 3.6), (8.8, 0), (8.4, -3.8), (7.2, -7.4))], u(.52), B, 6)
    ring(c, o, 0, 2.6, 8.7, .48, B, -.08, True, 32)
    ring(c, o, 0, -2.8, 8.7, .48, B, -.08, True, 32)
    c.build()
    if on:
        for q, h in enumerate((2.6, -2.8)):
            front_hoop(o, 'guard before the light %d' % q, h, 8.7, -.42, .5, B)
    tag(o, -15, -1.4, 10.5, 7., .02)


def lamp_uptown(K, i):
    o, on, g = At(K), i == 1, G('scroll')
    B = metal('#c09a54', .28, .25, .45, .8)
    plate(g, o, -15, 9, 5.4, 16, B, .05, 2.2)
    for b in (3.4, 14.6):
        screw(g, o, -15, b, .0)
    g.tube(o.line(curve([(-15, 5, .0), (-13.6, 11.6, -.06), (-10, 17.0, -.08), (-4.4, 19.4, -.08), (-.6, 17.6, -.08), (0, 14.4, -.08), (0, 11.4, -.08)])), u(1.15), B, 10)
    sp = [(-8.6 + (4.6 - q * .34) * math.cos(math.radians(150 + q * 42)), 10.6 + (4.6 - q * .34) * math.sin(math.radians(150 + q * 42))) for q in range(12)]
    g.tube(o.line(curve(sp, 3), -.08), u(.75), B, 8)                                          # it cost more than the lamp
    g.ball(o.x(sp[-1][0]), -.08, o.z(sp[-1][1], -.08), u(1.3), B, 12)
    turned(g, o, 0, [(0, 13.0), (2.4, 12.6), (2.0, 11.2), (4.4, 10.0), (5.0, 8.4), (4.8, 7.4), (0, 7.4)], B, -.08, 28)
    turned(g, o, 0, [(0, -9.0), (1.6, -9.2), (1.2, -10.4), (.7, -11.4), (0, -12.2)], B, -.08, 16)
    g.build()
    b = G('globe')
    blob(b, o, 0, -.6, 9.6, 9.3, emit('#ffe2b4', 2., 1.35) if on else dead('#8c90a8', .7), -.08, None, 48)
    b.build()
    if on:
        shine(o, 'up', 0, -.6, 19.4, 18.8, -.435, [(0, '#fffdf4'), (.5, '#fff2d8'), (.85, '#ffdca4'), (1.1, '#ffca84')], 1.35)
        lamp_light(o, '#ffe6be', 5.5)
    m = G('the moon noink')                                                                    # etched
    out = [(1.4 + 5.2 * math.cos(math.radians(a)), -.8 + 5.2 * math.sin(math.radians(a))) for a in range(48, 313, 12)]
    inn = [(3.2 + 4.05 * math.cos(math.radians(a)), -.8 + 4.05 * math.sin(math.radians(a))) for a in range(290, 69, -11)]
    m.slab([(o.x(a), o.z(z, -.45)) for a, z in out + inn], -.455, -.447, flat('#c8cce0', .5) if not on else emit('#f0a044', 1.6, 1.35))
    m.build()
    if not on:
        gl = G('glint noink')
        blob(gl, o, -5.8, 3.6, .9, 2.0, flat('#eef0fa', .3), -.36, .3, 10)
        gl.build()
    p = G('sticking plaster')
    for a0 in (0, 1):                                                                          # Uptown says it is a design
        L, w, an = 3.0, 1.0, math.radians(38 if a0 == 0 else -40)
        ca, sa = math.cos(an), math.sin(an)
        p.slab([(o.x(5.6 + a * ca - z * sa), o.z(-5.0 + a * sa + z * ca, -.47)) for a, z in ((-L, -w), (L, -w), (L, w), (-L, w))], -.475 - .012 * a0, -.465 - .012 * a0, flat('#eab894', .8))
    p.build()
    tag(o, -15, -3.8, 10.5, 7., .02)


def lamp_boardwalk(K, i):
    o, on, g = At(K), i == 1, G('cord and socket')
    I = metal('#8c8890', .4, .4, .4, .7)
    red, cr = flat('#d0443c', .5), flat('#f4ead2', .6)
    for q in range(13):                                                                       # striped cord
        g.tube(o.line([(0, 11.6 + q * .95), (0, 12.6 + q * .95)], -.08), u(.75), red if q % 2 else cr, 8)
    g.tube(o.line(curve([(-1.6, 18.4), (.4, 19.8), (1.8, 18.6), (0, 17.2), (-1.8, 18.6), (1.2, 20.0)]), -.085), u(.7), cr, 7)      # shortened with a knot
    g.tube(o.line(curve([(-.2, 23.4), (1.6, 25.2), (.4, 27.0), (-1.4, 26.4)]), -.08), u(.65), I, 7)
    plate(g, o, 0, 26.8, 6, 3.4, I, .03)
    turned(g, o, 0, [(0, 12.2), (1.6, 12.0), (3.6, 10.6), (3.9, 8.6), (3.9, 6.8), (0, 6.8)], red, -.08, 26)
    turned(g, o, 0, [(4.05, 9.8), (4.1, 8.4)], cr, -.08, 26)
    turned(g, o, 0, [(0, 7), (3.4, 6.9), (3.0, 6.2), (3.4, 5.6), (3.0, 5.0), (0, 5.0)], metal('#c0b8a8', .3, .2, .3, .7), -.08, 22)
    g.build()
    b = G('white bulb')
    turned(b, o, 0, smooth([(3.0, 6.0), (3.4, 5.0), (5.6, 3.6), (7.8, 1.2), (8.7, -1.8), (8.2, -5.0), (6.2, -7.9), (3.2, -9.6), (0, -10.1)]), emit('#fff0d8', 2., 1.35) if on else dead('#a4a2ac', .8), -.08, 48)
    b.build()
    if on:
        shine(o, 'bw', 0, -1.8, 17.2, 16.6, -.41, [(0, '#ffffff'), (.5, '#fffdf2'), (.85, '#fff0d4'), (1.1, '#ffe2b8')], 1.45)
        lamp_light(o, '#fff0da', 5.5)
    else:
        f = G('gull and glint noink')
        blob(f, o, -4.6, .6, .95, 2.4, flat('#f2f2f8', .3), -.34, .3, 10)
        for a, z, r in ((3.0, 3.4, 1.3), (4.0, 2.0, .9), (3.6, .4, .5)):                      # a gull has been
            blob(f, o, a, z, r, r * 1.3, flat('#eeeae0', .8), -.29, .4, 8)
        f.build()
    s = G('shell on a thread')
    s.tube(o.line([(3.0, 10.8), (9.4, 6.8), (10.4, 3.2)], -.09), u(.26), flat('#c8b48a', .9), 5)
    hub = (10.4, 2.8)
    fan = [(hub[0] + 3.4 * math.sin(math.radians(a)) * (1.0 if k % 2 else .9), hub[1] - 4.6 * math.cos(math.radians(a)) * (1.0 if k % 2 else .9)) for k, a in enumerate(range(-64, 65, 16))]
    s.slab([(o.x(a), o.z(z, -.10)) for a, z in [hub] + fan], -.12, -.09, flat('#f4b8a4', .5))
    for a, z in fan[::2]:
        s.tube(o.line([hub, (hub[0] + (a - hub[0]) * .94, hub[1] + (z - hub[1]) * .94)], -.122), u(.2), flat('#c87870', .6), 4)
    s.build()
    tag(o, -12.4, .8, 9.4, 6.6, -.08, True, (-3.0, 9.8))


# ================================================================================================= posts of their own
def lamp_own_post(K, i):
    x, g = X(K.u), G('post')
    if i == 0:                       # a barge pole in a paint tin of concrete, more or less
        g.tube([(x, 0, .1), (x + .015, 0, 2.3), (x, 0, 4.62)], [.062, .056, .046], wood('#8a5a3c', .5, .6, .5, along='z'), 10)
        for z, c in ((4.40, '#d8463c'), (4.24, '#f0e6cc'), (4.08, '#d8463c')):
            g.tube([(x, 0, z), (x, 0, z + .15)], .052, flat(c, .7), 10)
        g.lathe([(0, 0), (.25, 0), (.26, .02), (.25, .04), (.25, .46), (.265, .48), (.25, .50), (0, .47)], x, 0, 0, paint('#3c7a8a', .5, .6, .7, under='#8a4a30'), 24)
        g.lathe([(.255, .15), (.257, .33)], x, 0, 0, flat('#f0e6cc', .7), 24)
        g.lathe([(0, .50), (.23, .48)], x, 0, 0, concrete('#9a9698', forms=0), 20)
        g.tube([(x - .05, -.05, 1.5), (x + .06, -.05, 1.56), (x + .05, .05, 1.6), (x - .06, -.04, 1.64), (x + .06, -.05, 1.70)], .018, flat('#d8c490', .9), 6)
    elif i == 1:                     # tarred timber, wedged and roped, two sandbags
        w = wood('#54423c', .5, .7, .6, along='z')
        g.box(x - .065, x + .065, -.06, .06, 0, 4.66, w)
        for s in (-1, 1):
            g.slab([(x + s * .06, .62), (x + s * .06, .78), (x + s * .46, .06), (x + s * .36, .0)][::s], -.03, .03, w)
        g.box(x - .55, x + .55, -.08, .08, 0, .08, w)
        for z in (1.2, 2.9):
            for q in range(4):
                g.box(x - .078, x + .078, -.075, .075, z + q * .036, z + q * .036 + .028, flat('#cdb88a', .95))
        for a, y in ((-.36, -.16), (.34, -.13)):
            g.ball(x + a, y, .15, .23, cloth('#a89468'), 16, rz=.13, ry=.15)
            g.tube([(x + a + .17, y - .06, .2), (x + a + .25, y - .08, .27)], .035, cloth('#a89468'), 6)
    else:                            # cast iron, fluted; it has been waiting for this in a cellar
        m, b = paint('#3c4450', .35, .35, .45, under='#7a4a38', metal=.3), brass()
        g.lathe([(0, 0), (.24, 0), (.24, .06), (.19, .10), (.16, .30), (.10, .42), (.115, .46), (.075, .50), (.055, .9), (.07, .92), (.07, .97), (.045, 1.0), (.036, 4.5), (.06, 4.54), (.06, 4.60), (0, 4.62)], x, 0, 0, m, 20)
        for k in range(8):
            a = k * math.tau / 8
            g.tube([(x + .046 * math.cos(a), .046 * math.sin(a), 1.02), (x + .038 * math.cos(a), .038 * math.sin(a), 4.48)], .009, m, 4)
        g.lathe([(.062, 0), (.068, .02), (.062, .04)], x, 0, 2.1, b, 16)
        g.ball(x, 0, 4.70, .085, b, 16)
        g.lathe([(.246, .02), (.25, .045)], x, 0, 0, b, 20)
    g.build()


# ================================================================================================= three small things
def harold_bits(K, i):
    """the foot is the middle of the thing, a little low; seen for two seconds in a tray"""
    o, g = At(K), G('bit %d' % i)
    if i == 0:                       # blue, two holes, somebody is still missing it
        m = paint('#4a80d0', .2, .1, .2)
        g.lathe([(u(3.5), .02), (u(3.5), -.03), (u(3.0), -.05), (u(2.5), -.03), (0, -.03)], o.x(0), 0, o.z(0), m, 28, 'y')
        for a in (-1.05, 1.05):
            g.lathe([(u(.62), -.036), (0, -.036)], o.x(a), 0, o.z(0), flat('#1c1c34', .9), 12, 'y')
        g.tube(o.line([(-1.05, 0), (.2, .5), (1.05, 0), (2.4, -1.6), (3.6, -1.2), (4.2, -2.6)], -.05), u(.3), flat('#f0e6d0', .9), 5)
    elif i == 1:                     # four dimes in a leaning pile
        m, e = metal('#dfe4ee', .22, .0, .1, .6), metal('#8c92a4', .4, .0, .3, .6)
        for q, a in enumerate((0, .7, -.4, .5)):
            g.lathe([(0, 0), (u(3.3), 0), (u(3.3), u(1.35)), (0, u(1.35))], o.x(a), 0, o.z(-2.2 + q * 1.75), e if q % 2 else m, 22)
    elif i == 2:                     # a milk tooth, well kept
        m = flat('#fffaf0', .25, .6)
        g.sheet(lambda a, b: (o.x((2.7 + .35 * math.sin(b * math.pi)) * math.cos(a * math.tau) * (1 - .1 * b)), .06 * math.sin(a * math.tau), o.z(-.6 + b * 3.6)), 20, 6, m)
        for a in (-1.6, 0, 1.6):
            g.ball(o.x(a), 0, o.z(3.0), u(1.35), m, 14, rz=u(1.0))
        for a in (-1, 1):
            g.tube(o.line([(a * 1.3, .2), (a * 1.75, -2.2), (a * 1.35, -4.4)]), [u(1.35), u(1.05), u(.4)], m, 10)
        g.ball(o.x(-1.2), -.06, o.z(1.6, -.06), u(.5), flat('#ffffff', .1), 8, ry=.01)
    else:                            # it has waited nine years: yellow, a corner folded, a moon and a line of writing
        g.slab([(o.x(a), o.z(b)) for a, b in ((-3.6, -4.4), (7.6, -4.0), (7.4, 2.6), (5.2, 4.6), (-3.4, 4.2))], -.02, .0, paint('#f2d888', .6, .1, .35))
        g.slab([(o.x(a), o.z(b)) for a, b in ((5.2, 4.6), (5.4, 2.3), (7.4, 2.6))], -.035, -.02, flat('#c8a050', .7))
        for b, w in ((1.9, 2.6), (.0, 4.2), (-1.8, 3.2)):
            g.box(o.x(-2.4), o.x(-2.4 + w * 1.7), -.03, -.02, o.z(b - .32), o.z(b + .32), flat('#7a4a34', .9))
        g.lathe([(u(1.5), -.03), (0, -.03)], o.x(5.6), 0, o.z(-1.8), flat('#c84a3c', .8), 16, 'y')
    g.build()


def lost_tag(K, i):
    """270 x 84 units of stiff brown paper"""
    o, g = At(K), G('label')
    sun((.15, 1., -.55), 5.2, '#ffe6d2')                                                        # it hangs before the picture, not in its evening
    w, h = 135., 84.
    e = [(-w + 18, 0), (-w, -16), (-w, -h), (w, -h), (w, -16), (w - 18, 0)]
    pts = []
    rnd = np.random.RandomState(4)
    for (a0, b0), (a1, b1) in zip(e, e[1:] + e[:1]):                                           # handled by many hands
        n = max(2, int(math.hypot(a1 - a0, b1 - b0) / 9))
        for q in range(n):
            t = q / n
            j = 0 if q == 0 else rnd.uniform(-.5, .35)
            nx, nz = (b1 - b0), -(a1 - a0)
            L = math.hypot(nx, nz)
            pts.append((a0 + (a1 - a0) * t + nx / L * j, b0 + (b1 - b0) * t + nz / L * j))
    g.slab([(o.x(a), o.z(b)) for a, b in pts], -.05, .0, paint('#f0dcaa', .85, .25, .30, under='#d0b480', bump=.10))
    inner = [(-w + 20, -3.6), (-w + 3.8, -17.6), (-w + 3.8, -h + 3.8), (w - 3.8, -h + 3.8), (w - 3.8, -17.6), (w - 20, -3.6)]
    red = flat('#b0483a', .9)
    for (a0, b0), (a1, b1) in zip(inner, inner[1:]):                                           # a printed line
        g.tube(o.line([(a0, b0), (a1, b1)], -.05), u(.55), red, 5)
    g.lathe([(u(7.4), -.05), (u(7.4), -.075), (u(3.6), -.075), (u(3.2), -.05)], o.x(0), 0, o.z(-9), paint('#c0503c', .6, .3, .3), 32, 'y')
    g.lathe([(u(4.2), -.075), (u(4.0), -.11), (u(3.0), -.11), (u(2.6), -.07)], o.x(0), 0, o.z(-9), brass(), 28, 'y')
    g.lathe([(u(2.8), -.076), (0, -.076)], o.x(0), 0, o.z(-9), flat('#1c1420', .9), 20, 'y')
    s = flat('#dcc89c', .95)
    for q in (-1, 1):
        g.tube(o.line(curve([(q * .6, -9.5, -.09), (q * 2.6, -4, -.12), (q * 1.6, 6, -.08), (q * .5, 14, -.06), (-q * .6, 22, -.06), (q * .5, 30, -.06), (-q * .4, 38, -.06)])), u(.95), s, 7)
    g.build()
    st = G('stamps noink')
    c = flat('#c89a7c', .95)
    for r in (13.5, 11.8):                                                                      # Line 4 has stamped it, crooked, twice
        ring(st, o, 116, -h + 17, r, .34, c, -.052, n=40)
    ring(st, o, -118, -h + 13, 9.5, .7, flat('#d8b888', .95), -.052, n=40)                       # and somebody has put a cup on it
    st.build()
    text('LINE 4', o.x(116), o.z(-h + 17), 5.4 / 26.63, c, 'BebasNeue-Regular.ttf', y=-.053, ext=.001, bev=0., name='stamp words noink sharp', rot=.22)


def worn_label(K, i):
    o, g = At(K), G('small label')
    sun((.15, 1., -.55), 4.6, '#ffe6d2')
    g.slab([(o.x(a), o.z(b)) for a, b in ((-2.4, 0), (-3.6, -1.6), (-3.4, -9.4), (3.5, -9.2), (3.6, -1.6), (2.4, 0))], -.02, .0, paint('#f0dcaa', .85, .2, .25))
    g.lathe([(u(.8), -.02), (u(.8), -.04), (0, -.04)], o.x(0), 0, o.z(-1.8), flat('#b0402c', .7), 14, 'y')
    g.tube(o.line([(0, -1.8), (-.9, .8), (.2, 2.6), (.9, .8), (0, -1.6)], -.04), u(.3), flat('#d8c8a0', .9), 5)
    for b, w, c in ((-4.1, 2.3, '#9c2c22'), (-6.0, 2.0, '#6a5444'), (-7.6, 1.4, '#6a5444')):
        g.box(o.x(-w), o.x(w), -.03, -.02, o.z(b - .42), o.z(b + .42), flat(c, .9))
    g.build()


R_ = 'oq_kettle'
S_ = dict(room=R_, u=700, y=130, den=5, frames=2, cell=(-24, 18, -34, 24))
THINGS = dict(
    lamp_old_quarter=dict(S_, fn=lamp_old_quarter),
    lamp_canal_market=dict(S_, fn=lamp_canal_market),
    lamp_ironworks=dict(S_, fn=lamp_ironworks),
    lamp_neon_mile=dict(S_, fn=lamp_neon_mile),
    lamp_underline=dict(S_, fn=lamp_underline),
    lamp_floodgate=dict(S_, fn=lamp_floodgate),
    lamp_uptown=dict(S_, fn=lamp_uptown),
    lamp_boardwalk=dict(S_, fn=lamp_boardwalk),
    lamp_own_post=dict(room=R_, fn=lamp_own_post, u=700, y=214, den=3, frames=3, cell=(-24, 24, -136, 10)),
    harold_bits=dict(room=R_, fn=harold_bits, u=700, y=150, den=8, frames=4, cell=(-10, 11, -10, 9)),
    lost_tag=dict(room='sx_landing', fn=lost_tag, u=700, y=90, den=3, cell=(-142, 142, -44, 92)),
    worn_label=dict(room='sx_landing', fn=worn_label, u=700, y=150, den=8, cell=(-6, 6, -6, 13)))
