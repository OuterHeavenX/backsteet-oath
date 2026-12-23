"""Single things of the Lower Landing (make.py thing sx_landing [names]): what a script lays over the wall while the home fills up, and the car of the ride.

tally5       one bundle of the tally, x 476-520, y 58-84: 1, 2, 3, 4 strokes, 4 strokes and the cross stroke. Its upper left corner is the anchor
more         the second field of the tally, ROOM FOR MORE.; upper left corner
mugs         ten mugs for the hooks of x 126-230, y 122-142; upper left corner
board_train  the brass train on the gold line; middle
glass_amber, glass_green   a station's glass, lit; middle
armchair     wine red, turned to the fire, a darning mushroom on its arm; foot at (440, 242)
handcar      the car of the ride from the side, nose left, nobody on it: handle once down and up, wheels on by an eighth. The same car() as in the room, on a longer deck"""
import math
import random

import numpy as np
from PIL import Image

from kit import under as ul
from kit.arch import *
from rooms import sx_landing as sx
from scn import geo
from scn.all import *

LIT = 'sx_landing@lit'
WALL = sx.WD + .28                                                              # the back of the arch
PX = 24


@ul.drawn
def bundle(n, seed=1, w=14, h=8):
    """chalk on brick: every stroke starts thick, leans a little its own way and breaks up where the mortar is"""
    p = ul.Pen(w * PX, h * PX)
    r = random.Random(seed)
    st = [(2.3 + i * 2.05 + r.uniform(-.18, .18), r.uniform(-.35, .30), r.uniform(.5, 1.0), r.uniform(6.7, 7.4)) for i in range(4)]
    for x, lean, y0, y1 in st[:min(n, 4)]:
        for k in range(14):
            t0, t1 = k / 14, (k + 1.2) / 14
            f = lambda t: ((x + lean * t + .10 * math.sin(t * 5 + x)) * PX, (y0 + (y1 - y0) * t) * PX)
            p.line([f(t0), f(t1)], '#f2ecdc', PX * (.86 - .26 * t0))
    if n == 5:
        for k in range(16):
            t0, t1 = k / 16, (k + 1.2) / 16
            f = lambda t: ((.7 + 10.6 * t) * PX, (6.1 - 4.3 * t + .25 * math.sin(t * 4)) * PX)
            p.line([f(t0), f(t1)], '#f6f0e0', PX * (.90 - .30 * t0))
    im = p.done()
    a = np.asarray(im, np.float32).copy()
    g = ul._field(im.width, im.height, 4, seed) * .6 + ul._field(im.width, im.height, 9, seed + 1) * .4
    a[..., 3] *= np.clip((g - .22) * 5, .25, 1)
    return Image.fromarray(a.astype(np.uint8))


@ul.drawn
def roomformore(w=44 * PX, h=22 * PX):
    p = ul.Pen(w, h)
    p.text('ROOM', 'PermanentMarker', 158, w * .27, h * .22, '#f2ecdc', w * .48)
    p.text('FOR MORE.', 'PermanentMarker', 158, w * .5, h * .62, '#f2ecdc', w * .94)
    p.line([(w * .04, h * .90), (w * .40, h * .87), (w * .95, h * .90)], '#f2ecdc', 13)
    im = p.done()
    a = np.asarray(im, np.float32).copy()
    a[..., 3] *= np.clip((ul._field(w, h, 5, 3) * .6 + ul._field(w, h, 11, 4) * .4 - .20) * 5, .3, 1)
    return Image.fromarray(a.astype(np.uint8))


def on_wall(path, u0, u1, y0, y1, d, **k):
    return sx.pic(path, u0, u1, y0, y1, d, **k)


def tally5(K, i):
    on_wall(bundle(i + 1, 3), K.u, K.u + 14, K.y, K.y + 8, WALL, name='tally noink sharp flat', glow=.22)


def more(K, i):
    on_wall(roomformore(), K.u, K.u + 44, K.y, K.y + 22, WALL, name='more noink sharp flat', glow=.22)


MUGS = (('KOWAL', '#d8a83a'), ('TUCK', '#5a7a4a'), ('B.', '#e8e0cc'), ('R.', '#3a6a8a'), ('C.', '#e8c8c0'), ('MOLE', '#6a5244'), ('OTHER MOLE', '#7c6250'), ('GUEST', '#f0ead8'), ('LATE', '#8a3a34'), ('NICO', '#e8b83a'))


@ul.drawn
def mugname(t, dark):
    p = ul.Pen(168, 116)
    c = '#241c1c' if dark else '#f8f0dc'
    if t == 'NICO':                                                             # NIKO, crossed out
        p.text('NIKO', 'BebasNeue', 50, 84, 32, c, 130)
        p.line([(20, 38), (148, 26)], '#c8281c', 11)
        p.text('NICO', 'BebasNeue', 62, 84, 84, c, 150)
    elif t == 'OTHER MOLE':
        p.text('OTHER', 'BebasNeue', 48, 84, 32, c, 150)
        p.text('MOLE', 'BebasNeue', 52, 84, 82, c, 150)
    else:
        p.text(t, 'BebasNeue', 74, 84, 58, c, 152)
    return p.done()


def mugs(K, i):
    d = sx.WD - .30
    r = random.Random(4)
    for n, (t, c) in enumerate(MUGS):
        u = K.u + 5.2 + n * 10.4
        x, lean = X(u), r.uniform(-.05, .05)
        g = G('mug%d' % n)
        big = {'KOWAL': 1.12, 'LATE': .9, 'B.': 1.05}.get(t, 1.)
        z = Z(K.y + 5.2, d) - .36 * big
        m = paint(c, .2, .12, .25, under='#3a3436')
        x -= .045
        g.lathe([(.100 * big, 0), (.118 * big, .015), (.122 * big, .30 * big), (.130 * big, .315 * big), (.114 * big, .315 * big), (.108 * big, .03), (0, .03)], x, d, z + .02, m, 22)
        # hung up by the handle
        g.tube([(x + (.115 + .10 * math.sin(a * .45)) * big, d, z + (.18 + .10 * math.cos(a * .45)) * big) for a in range(8)], .019, m, 7)
        g.tube([(x + .20 * big, d + .05, z + .24 * big), (x + .19 * big, d + .02, z + .36), (x + .12, d + .10, z + .40)], .009, flat('#c8a050', .3, .6, .6), 5)
        if t == 'LATE':                                                         # it has lost a piece of its rim
            g.ball(x - .07, d - .09, z + .33 * big, .040, flat('#2a1816', .9), 8)
        g.build()
        light_ = sum(int(c[q:q + 2], 16) for q in (1, 3, 5)) > 380
        geo.card(mugname(t, light_), x, z + .17 * big, .225 * big, .18 * big, y=d - .128 * big, name='mug name%d noink sharp flat' % n)


def board_train(K, i):
    """14 x 6 units: engine and one car, cut from a sheet of brass and polished every evening"""
    d = sx.WD - .16 - .10
    x, z, br = X(K.u), Z(K.y, d), flat('#f0c050', .2, .7, .5)
    dk = flat('#5a3a14', .5)
    g = G('board train')
    for a, b in ((-.245, -.015), (.015, .245)):
        g.slab([(x + a, z - .055), (x + b, z - .055), (x + b, z + .075), (x + b - .02, z + .10), (x + a + .02, z + .10), (x + a, z + .075)], d, d + .04, br)
        for k in range(4):
            q = x + a + .032 + k * .046
            g.box(q, q + .030, d - .004, d, z + .005, z + .055, dk if k else emit('#fff0b0', 2, 2.0))
        for q in (a + .05, b - .05):
            g.lathe([(.026, -.006), (.026, .03)][::-1], x + q, d, z - .068, dk, 12, 'y'), g.lathe([(0, -.007), (.026, -.006)], x + q, d, z - .068, br, 12, 'y')
    g.box(x - .02, x + .02, d + .01, d + .03, z - .04, z - .02, dk)
    g.build()


def _glass(kind):
    return lambda K, i: sx.glass(X(K.u), sx.WD - .16, Z(K.y, sx.WD - .16), kind)


def armchair(K, i):
    """turned to the fire: the viewer sees it from the front and a little from its left. 52 x 54"""
    x, f = X(K.u), D(K.y)
    m, dk, lt = cloth('#6c2238', '#74283e', .05), cloth('#481626', '#4e1a2a', .05), cloth('#843248', '#8c384e', .05)
    g, wd = G('armchair'), wood('#4a2e1e', .35, .3, .3)
    c = f + .55
    n0 = len(g.v)
    for a in (-.62, .62):
        for b in (-.42, .42):
            g.lathe([(.035, 0), (.05, .05), (.045, .14)], x + a, c + b, 0, wd, 10)
    g.box(x - .74, x + .74, c - .50, c + .50, .13, .36, dk)
    g.box(x - .75, x + .75, c - .52, c - .50, .13, .17, flat('#c8983c', .5))
    # the back: high, buttoned, with ears
    g.sheet(lambda s, t: (x + (-.62 + 1.24 * s) * (1 - .10 * t * t), c + .30 + .16 * t - .10 * math.sin(s * 3.14159) + .018 * math.cos(s * 31.4) * math.cos(t * 18.8), .36 + 1.26 * t + .16 * math.sin(s * 3.14159) * t ** 3), 40, 26, m)
    g.sheet(lambda s, t: (x + (-.66 + 1.32 * s) * (1 - .10 * t * t), c + .36 + .16 * t + .06, .30 + 1.32 * t + .17 * math.sin(s * 3.14159) * t ** 3), 20, 12, dk)
    g.tube([(x + (-.64 + 1.28 * s / 16) * .90, c + .48, 1.64 + .16 * math.sin(s / 16 * 3.14159)) for s in range(17)], .062, lt, 9)
    for q in range(3):
        for k in range(3 + q % 2):
            bx = x + (k - (2 + q % 2) / 2) * .34
            g.ball(bx, c + .24 + .12 * (q + 1) / 3, .84 + q * .24, .024, flat('#c8983c', .4), 7)
    for s in (-1, 1):                                                           # ears and arms
        a, b = sorted((x + s * .50, x + s * .645))
        g.prism([(c + .50, .60), (c - .06, .62), (c - .07, .84), (c - .04, 1.06), (c + .05, 1.28), (c + .20, 1.45), (c + .50, 1.60)][::-1], a, b, m)
        g.tube([(x + s * .572, c - .05, .70), (x + s * .572, c - .06, .90), (x + s * .572, c - .02, 1.10), (x + s * .572, c + .08, 1.31), (x + s * .572, c + .22, 1.47), (x + s * .572, c + .46, 1.60)], .078, lt, 9)
        g.box(x + s * .64 - .11, x + s * .64 + .11, c - .50, c + .40, .34, .60, dk)
        g.lathe([(0, 0), (.135, .0), (.145, .02), (.145, .88), (0, .90)], x + s * .64, c - .52, .63, m, 18, 'y')
        g.ring(x + s * .64, 0, .63, .035, .10, c - .528, c - .52, dk, 16)
        g.ball(x + s * .64, c - .525, .63, .028, flat('#c8983c', .4), 8)
    g.sheet(lambda s, t: (x - .52 + 1.04 * s, c - .53 + .82 * t, .50 + .075 * math.sin(s * 3.14159) ** .5 * math.sin(max(.02, t) * 3.14159) ** .5), 20, 12, lt)
    g.sheet(lambda s, t: (x - .52 + 1.04 * s, c - .53 - .035 * math.sin(t * 3.14159), .35 + .155 * t), 16, 6, m)
    g.tube([(x - .50, c - .52, .515), (x, c - .52, .53), (x + .50, c - .52, .515)], .05, lt, 9)
    g.ball(x - .20, c + .12, .74, .22, cloth('#c89a48', '#3f6a5c', .05), 14, rz=.18, ry=.10)      # a cushion
    g.poly([(x + .30, c - .536, .20), (x + .50, c - .536, .20), (x + .50, c - .536, .34), (x + .30, c - .536, .34)], cloth('#4a6a7a', '#3c5a6a', .04))   # somebody has darned it
    g.turn(.36, x, c, n0)
    g.build()
    ca, sa = math.cos(.36), math.sin(.36)
    q = G('darning')                                                            # the darning mushroom with a sock over it
    ax, ay = x + .64 * ca + .22 * sa, c + .64 * sa - .22 * ca
    q.lathe([(.022, 0), (.026, .13), (.03, .15)], ax, ay, .775, wood('#c89a60'), 10)
    q.lathe([(.03, .14), (.115, .16), (.105, .21), (.05, .245), (0, .25)], ax, ay, .775, cloth('#3a6a8a', '#d8d0b8', .03), 16)
    q.tube([(ax + .10, ay - .03, .95), (ax + .19, ay - .06, .88), (ax + .20, ay - .08, .76)], .05, cloth('#3a6a8a', '#d8d0b8', .03), 8)
    q.rod((ax - .06, ay - .08, 1.0), (ax + .10, ay - .13, 1.06), .007, flat('#e8ecf0', .2, .7, .8), 5)
    q.build()


CAR_L, SWING = 6.62, 32.                                                       # length of the ride's deck; the handle swings by so many degrees to each side


def handle(i):
    """angle of the handle at picture i: 0 = left grip up, 4 = left grip down"""
    return math.radians(SWING) * math.cos(i * math.pi / 4)


def handcar(K, i):
    x, d = X(K.u), D(K.y) + .60
    z = 0.
    g = G('ride car')
    with_ = sx.car(g, x, d, z, CAR_L, handle(i), roll=-i * math.pi / 4)          # it runs to the left
    # what a long ride needs: a box to sit on, a folded blanket, a coil of rope
    bx, top = x + 2.35, z + .625
    g.box(bx - .55, bx + .55, d - .32, d + .34, top, top + .40, wood('#7a5636', .5, .4, .6))
    g.box(bx - .58, bx + .58, d - .35, d + .37, top + .40, top + .45, wood('#94683e', .4, .3, .5))
    for a in (-.42, .42):
        g.box(bx + a - .03, bx + a + .03, d - .335, d - .32, top, top + .42, flat('#5a5450', .5, .5, .5))
    for k in range(3):
        g.box(bx - .36, bx + .10, d - .22, d + .2, top + .455 + k * .045, top + .495 + k * .045, cloth('#4a6a7a', '#c8a468', .14))
    for k in range(4):
        g.tube([(x - 1.95 + (.27 - .02 * (k % 2)) * math.cos(a * .2618), d + (.27 - .02 * (k % 2)) * math.sin(a * .2618), top + .035 + .06 * k) for a in range(25)], .034, flat('#b8986a', .95), 7)
    g.build()
    sx.pic(sx.plate(('PERMANENT WAY No. 4',), 520, 72, '#a87a34', '#2a1c12', 1., 'BebasNeue', '#6a4a1c'), K.u - 21, K.u + 21, SY(z + .555, d - .66), SY(z + .425, d - .66), d - .67, name='car plate sharp', rough=.35)
    lx, lz = x - 3.02, top                                                      # the lantern on the nose
    b, m = G('ride lantern'), paint('#3a3432', .4, .4, .5)
    b.lathe([(.10, 0), (.11, .02), (.08, .07)], lx, d - .25, lz, m, 14), b.lathe([(.09, .27), (.10, .29), (.05, .36), (.03, .40), (0, .41)], lx, d - .25, lz, m, 14)
    b.tube([(lx + .10 * math.cos(a * .35), d - .27, lz + .33 + .15 * math.sin(a * .35)) for a in range(10)], .009, m, 5)
    for a in range(4):
        t = a * 1.571 + .4
        b.rod((lx + .085 * math.cos(t), d - .25 + .085 * math.sin(t), lz + .05), (lx + .085 * math.cos(t), d - .25 + .085 * math.sin(t), lz + .29), .009, m, 5)
    b.build()
    q = G('ride lantern glass noink')
    for a0, c in ((math.pi / 2, '#ff5040'), (-math.pi / 2, '#50e090')):          # red to the left, green to the right, like its sister in the landing
        for (ra, za), (rb, zb) in zip(((.05, .07), (.075, .12), (.075, .22)), ((.075, .12), (.075, .22), (.05, .27))):
            for k in range(6):
                t0, t1 = a0 + k * math.pi / 6, a0 + (k + 1) * math.pi / 6
                q.poly([(lx + r_ * math.cos(t), d - .25 + r_ * math.sin(t), lz + h_) for r_, t, h_ in ((ra, t0, za), (ra, t1, za), (rb, t1, zb), (rb, t0, zb))], emit(c, 4, 2.0))
    q.build()
    lamp = geo.light('AREA', (x, d - 3.5, 4.), 620, '#ffe0c0', 5.)
    geo.aim(lamp, (x, d, .8))


def grips():
    """the two grips at every picture, in units from the lower middle of the thing"""
    out = []
    for i in range(8):
        t = handle(i)
        zp = 1.58
        out.append(tuple((round(s * math.cos(t) * 28, 1), round(-(26.63 * (zp - s * math.sin(t)) + 8.652 * .60), 1)) for s in (-1, 1)))
    return out


def in_the_room(f):
    """with the lamps of the landing, which stand in its build(): a thing is photographed without the room"""
    def g(K, i):
        K.stove_ = []
        sx.lamps(K)
        f(K, i)
    return g


THINGS = dict(
    tally5=dict(fn=tally5, room=LIT, u=476, y=58, cell=(-2, 17, -2, 11), frames=5, cut=True, den=4),
    more=dict(fn=more, room=LIT, u=476, y=34, cell=(-2, 48, -2, 25), cut=True, den=4),
    mugs=dict(fn=mugs, room=LIT, u=126, y=122, cell=(-3, 108, -4, 24), cut=True, den=4),
    board_train=dict(fn=board_train, room=LIT, u=402, y=122, cell=(-10, 10, -6, 6), den=4),
    glass_amber=dict(fn=_glass('amber'), room=LIT, u=402, y=122, cell=(-13, 13, -13, 13)),
    glass_green=dict(fn=_glass('green'), room=LIT, u=402, y=122, cell=(-13, 13, -13, 13)),
    armchair=dict(fn=armchair, room=LIT, u=440, y=242, cell=(-34, 34, -64, 8)),
    handcar=dict(fn=handcar, room=LIT, u=400, y=260, cell=(-102, 102, -78, 8), frames=8))
for q in THINGS.values():
    if q['fn'] is not handcar:
        q['fn'] = in_the_room(q['fn'])

if __name__ == '__main__':
    print(grips())
