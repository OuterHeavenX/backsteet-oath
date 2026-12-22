"""WE ARE EARLY. Rail Street on an orange evening: number 7 has curtains and smoke, the next house has a scaffold, the one after that is a frame
of new wood with a green bush nailed to its ridge, as is right. Otto brings a beam. The crew's tea rides on it, and although the evening
train goes by behind the gardens, not a drop is spilt.
Light: a low orange sun from the right, violet shade; cranes far away, swallows."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from cards.gus_chowder import BEBAS, MARK, SLAB, _words, rad
from kit import art2d
from kit import skyport
from kit import street as st
from kit.arch import R
from scn import geo, rig
from scn.all import *

DISTRICT, WIDTH, FOOT = 'old_quarter', 180., 214.
VIEW = (-5., 185., 108.5, 227.25)
LAYERS = []
LOOK = dict(exposure=1.0, white=5., contrast=1.09, sat=1.02, light_tint='#ffcf94', shadow_tint='#34408c', tint=.13, bloom=.45, ink='#1c1424')
DOOR, CREAM = '#1f7f80', '#f6ead0'
KH, BASE = .56, 1.7                                                                # the houses stand across the yard: their size, their depth
NEW = '#e2ac62'


def light(K):
    rig.sky('#6c86d8', '#dcb8b4', '#5a5878', 1.05)
    rig.sun((-1.15, .80, -.62), 9.5, '#ffb473', 1.4)
    geo.light('AREA', (X(100), -7., 2.8), 75, '#e8d8dc', 4.0, (rad(74), 0, 0), 1.6)


@art2d.cached
def _evening(v=3):
    """sky over the goods harbour an hour before dark"""
    W, H, r = 2000, 900, random.Random(6)
    im = Image.new('RGB', (W, H))
    d = ImageDraw.Draw(im)
    stops = [(0, (84, 96, 164)), (260, (196, 128, 150)), (470, (246, 158, 104)), (650, (255, 200, 118)), (900, (255, 214, 140))]
    for y in range(H):
        for (a, c), (b, e) in zip(stops, stops[1:]):
            if a <= y <= b:
                t = (y - a) / (b - a)
                d.line((0, y, W, y), fill=tuple(int(p + (q - p) * t) for p, q in zip(c, e)))
    cl = Image.new('RGBA', (W, H))
    e = ImageDraw.Draw(cl)
    for _ in range(26):
        x, y, L = r.uniform(-100, W), r.uniform(60, 480), r.uniform(160, 520)
        for k in range(7):
            q = r.uniform(8, 20)
            xx = x + L * r.random()
            e.ellipse((xx - q * 5, y - q + k * 2, xx + q * 5, y + q + k * 2), fill=(255, 190, 150, 90) if y > 200 else (228, 150, 160, 80))
    im = im.convert('RGBA')
    im.alpha_composite(cl.filter(ImageFilter.GaussianBlur(9)))
    d = ImageDraw.Draw(im)
    for x, k, f in ((300, 1.2, 1), (860, 1.36, 1), (1300, 1.18, -1), (1800, 1.4, -1)):    # harbour cranes
        c, y0 = (150, 88, 122), 700
        d.polygon([(x - 26 * k, y0), (x - 9 * k, y0 - 270 * k), (x + 9 * k, y0 - 270 * k), (x + 26 * k, y0)], fill=c)
        d.rectangle((x - 30 * k, y0 - 300 * k, x + 30 * k, y0 - 262 * k), fill=c)
        d.line((x - f * 70 * k, y0 - 285 * k, x + f * 230 * k, y0 - 430 * k), fill=c, width=int(13 * k))
        d.line((x, y0 - 300 * k, x + f * 20 * k, y0 - 420 * k, x + f * 226 * k, y0 - 428 * k), fill=c, width=4)
        d.line((x + f * 226 * k, y0 - 430 * k, x + f * 226 * k, y0 - 250 * k), fill=c, width=3)
    x = 0
    while x < W:                                                                   # roofs of the town in the haze
        w, h = r.uniform(60, 130), r.uniform(30, 90)
        d.rectangle((x, 640 - h, x + w, H), fill=(206, 130, 116))
        x += w
    for x, y, s, a in ((640, 250, 26, .2), (720, 190, 20, -.3), (800, 285, 17, .1), (1010, 160, 23, .35), (1100, 235, 15, -.1), (1420, 175, 24, -.25), (1520, 250, 17, .3), (560, 330, 14, -.2)):
        c, n = math.cos(a), math.sin(a)                                            # swallows
        P = lambda p, q: (x + s * (p * c - q * n), y + s * (p * n + q * c))
        d.polygon([P(-1.5, -.75), P(-.7, -.45), P(0, -.12), P(.8, -.5), P(1.5, -.9), P(.75, -.1), P(.2, .22), P(.35, 1.1), P(.05, .5), P(-.25, 1.1), P(-.15, .2), P(-.75, -.1)], fill=(52, 40, 70))
    return im


def words(rows, u, z, w, h, d, bg, fgs, font, px=700, name='words card sharp', rot=0., **k):
    return card(_words(tuple(rows), px, int(px * h / w), bg, tuple(fgs), font, **k), X(u), z, w, h, y=d, name=name, rot=rot)


def brick_():
    return brick('#a85a46', '#93503f', '#cdb8a4', w=.34 * KH, h=.118 * KH, grime=.15, bump=.5)


def behind(K):
    """sky, the line and its train"""
    card(_evening(), X(90), Z(150, 11.), X(230), X(230) * .45, y=11., glow=1., name='view noink flat')
    g = G('bank')
    g.prism([(3.9, -.1), (5.6, .22), (6.6, .22), (6.6, -.1)], X(-30), X(215), leaf('#7f7a44', '#a08a4c'))
    g.box(X(-30), X(215), 5.1, 5.14, .32, .37, steel())
    for i in range(46):
        g.box(X(-30) + i * .19, X(-30) + i * .19 + .09, 4.95, 5.4, .24, .30, wood('#5a4238'))
    g.build()
    t, zt = G('train'), .42
    red, crm, dk = paint('#b03a34', .3, .15, .25), paint('#f2dcb0', .3, .15, .25), flat('#2a2430')
    for i in range(5):
        a = X(-34) + i * 2.14
        b = a + 2.08
        t.box(a, b, 5.0, 5.7, zt, zt + .42, red)
        t.box(a, b, 5.0, 5.7, zt + .42, zt + .86, crm)
        t.prism([(4.97, zt + .86), (5.73, zt + .86), (5.6, zt + .98), (5.1, zt + .98)], a - .01, b + .01, paint('#8a8690', .5, .2, .4))
        for k in range(6):
            x = a + .15 + k * .32
            t.box(x, x + .22, 4.985, 5.0, zt + .50, zt + .78, emit('#ffd68a', 3, 1.9))
            if (i * 6 + k) % 3 == 0:
                t.ball(x + .10, 4.982, zt + .60, .055, dk, 8, ry=.01)
        for k in (.3, .5, 1.58, 1.78):
            t.lathe([(0, 0), (.085, 0), (.085, .05), (0, .05)], a + k, 5.0, zt - .02, dk, 12, 'y')
    t.build()


class House:
    """a little gabled house, everything in its own metres (a door is 2 m high), KH times as large in the set"""
    W, EAVE, RIDGE = 3.05, 2.75, 4.45

    def __init__(s, u):
        s.u, s.g = u, G('house')

    def x(s, a):
        return X(s.u) + a * KH

    def box(s, a, b, z0, z1, d0, d1, m):
        s.g.box(s.x(a), s.x(b), BASE + d0 * KH, BASE + d1 * KH, z0 * KH, z1 * KH, m)

    def slab(s, p, d0, d1, m):
        s.g.slab([(s.x(a), z * KH) for a, z in p], BASE + d0 * KH, BASE + d1 * KH, m)

    def roof(s, m, deep=3., trim=None):
        w, e, r, h = s.W / 2 + .22, s.EAVE - .22, s.RIDGE + .06, .16
        for sd in (-1, 1):
            q = [(sd * w, e), (0, r), (0, r + h), (sd * w, e + h)]
            s.slab(q if sd < 0 else q[::-1], -.24, deep, m)
            q = [(sd * w, e - .10), (0, r - .10), (0, r + h - .02), (sd * w, e + h - .02)]
            s.slab(q if sd < 0 else q[::-1], -.30, -.24, trim or paint(CREAM, .4, .1, .1))

    def wall(s, m, deep=2.8):
        w = s.W / 2
        s.slab([(-w, 0), (w, 0), (w, s.EAVE), (0, s.RIDGE), (-w, s.EAVE)], 0, deep, m)

    def window(s, a, z, w=.86, h=1.05, lit=True, cc='#c84a4a'):
        c = paint(CREAM, .4, .1, .1)
        s.box(a - w / 2 - .08, a + w / 2 + .08, z - .08, z + h + .08, -.05, .0, c)
        s.box(a - w / 2, a + w / 2, z, z + h, -.06, -.05, emit('#ffcf7a', 4, 2.1) if lit else flat('#3a3448'))
        if lit:
            for sd in (-1, 1):
                p = [(a + sd * w / 2, z + h), (a + sd * .03, z + h), (a + sd * w * .26, z + h * .45), (a + sd * w * .40, z), (a + sd * w / 2, z)]
                s.slab(p[::-1] if sd > 0 else p, -.075, -.06, cloth(cc))
        s.box(a - .02, a + .02, z, z + h, -.09, -.07, c)
        s.box(a - w / 2, a + w / 2, z + h * .55, z + h * .55 + .04, -.09, -.07, c)
        s.box(a - w / 2 - .14, a + w / 2 + .14, z - .16, z - .08, -.16, 0, c)


def finished(K, no='7'):
    h = House(34)
    h.wall(brick_())
    h.roof(paint('#5a5a74', .6, .2, .3))
    c = paint(CREAM, .4, .1, .1)
    h.window(.62, .95, .95, 1.10)
    h.window(0, 2.85, .62, .72, cc='#e8b040')
    a = -.72
    h.box(a - .55, a + .55, 0, 2.22, -.05, 0, c)
    h.box(a - .45, a + .45, .12, 2.12, -.07, -.05, paint(DOOR, .3, .05, .1, coat=.3))
    for z0, z1 in ((.32, .95), (1.15, 1.95)):
        for sd in (-1, 1):
            h.box(a + sd * .2 - .13, a + sd * .2 + .13, z0, z1, -.085, -.07, paint(shade(DOOR, .12), .3, .05, .1))
    h.box(a - .66, a + .66, 0, .12, -.42, 0, stone('#d8ccb8'))
    h.box(a - .72, a + .72, 2.24, 2.34, -.34, 0, c)
    h.g.ball(h.x(a + .34), BASE - .09 * KH, 1.08 * KH, .05 * KH, brass(), 8)
    h.box(.75, 1.15, 3.6, 5.05, 1.2, 1.7, brick_())
    h.box(.70, 1.20, 5.05, 5.15, 1.15, 1.75, stone('#d8ccb8'))
    h.g.build()
    n = G('number')
    n.box(X(33.8) - .19 * KH, X(33.8) + .19 * KH, BASE - .05, BASE - .002, 1.52 * KH, 2.06 * KH, c)
    n.build()
    text(no, X(33.8), 1.79 * KH, .38 * KH, flat('#1c3f58'), SLAB, y=BASE - .056, ext=.003, bev=0., name='text sharp')
    f = G('flowers noink')
    for k in range(16):
        f.ball(h.x(.12 + k * .066), BASE - .17 * KH + (k % 3) * .015, (.86 + .05 * (k % 2)) * KH, .055 * KH, flat(('#e84a5a', '#f8e0e8', '#f0b83a')[k % 3], .7), 7)
    f.box(h.x(.08), h.x(1.16), BASE - .22 * KH, BASE - .10 * KH, .66 * KH, .82 * KH, wood('#7a5238'))
    r = random.Random(3)
    for k in range(34):                                                            # a hedge that still has everything before it
        f.ball(X(r.uniform(38, 58)), BASE - .5 + r.uniform(-.05, .05), r.uniform(.03, .16), r.uniform(.035, .06), leaf('#4f8a48', '#86b058'), 6)
    f.build()
    skyport.smoke(h.x(.95), 5.15 * KH, 1.0, y=BASE + .8, light='#ffe8d0', dark='#d09a90', lean=.4, a=.7, seed=4, w=.8)


def scaffolded(K):
    h, b = House(92), brick_()
    w, e = h.W / 2, h.EAVE
    n = 7
    h.box(-w, w, 0, e, 0, 2.6, b)
    for i in range(n):                                                             # the gable is on its way up
        a, q = -w + i * 2 * w / n, .20 * min(i, 5 - (i > 4)) if i < 5 else .1
        h.box(a, a + 2 * w / n, e, e + max(.02, q), .0, .25, b)
    for a, z, ww, hh in ((-.72, .10, .9, 2.0), (.62, .95, .95, 1.10)):
        h.box(a - ww / 2, a + ww / 2, z, z + hh, -.012, 0, flat('#3a2c3c'))
        h.box(a - ww / 2 - .05, a + ww / 2 + .05, z + hh, z + hh + .14, -.05, 0, wood(NEW, .3, .6, .1))
        for sd in (-1, 1):
            h.box(a + sd * ww / 2 - .04, a + sd * ww / 2 + .04, z, z + hh, -.05, 0, wood(NEW, .3, .6, .1))
    p, pl = galv(), wood('#d8a868', .4, .7, .2)
    P = lambda a, d, z: (h.x(a), BASE + d * KH, z * KH)
    for a in (-1.95, -.65, .65, 1.95):
        for d in (-1.25, -.35):
            h.g.rod(P(a, d, 0), P(a, d, 5.3 if d < -1 else 4.2), .022, p, 7)
        h.g.rod(P(a, -1.3, DECK), P(a, -.3, DECK), .018, p, 6)
    for z in (DECK - .06, DECK + .62, DECK + 1.15):
        h.g.rod(P(-2.1, -1.27 if z < DECK else -.35, z), P(2.1, -1.27 if z < DECK else -.35, z), .018, p, 6)
    h.g.rod(P(-1.95, -1.27, .1), P(-.65, -1.27, DECK), .016, p, 6)
    h.g.rod(P(1.95, -1.27, .1), P(.65, -1.27, DECK), .016, p, 6)
    for k in range(3):
        h.box(-2.15, 2.15, DECK, DECK + .07, -1.22 + k * .30, -.95 + k * .30, pl)
    for k in range(3):                                                             # bricks waiting on the boards
        h.box(-1.75 + .04 * k, -1.15 - .03 * k, DECK + .07 + .13 * k, DECK + .19 + .13 * k, -.75, -.45, b)
    h.g.build()
    d = BASE - .80 * KH
    z = (DECK + .07) * KH
    person('yard_brawler', h.x(-.35), d, z, 'talk', 0, glow=.28, k=KH * 1.12, flip=True)
    person('yard_flanker', h.x(1.2), d, z, 'victory', 0, glow=.28, k=KH * 1.12, flip=True)


DECK = 2.85


def frame(K):
    h, n = House(150), wood(NEW, .35, .8, .05)
    w, e, r = h.W / 2, h.EAVE, h.RIDGE
    for d0 in (0, 1.3, 2.6):
        for i in range(7):
            a = -w + i * (2 * w - .1) / 6
            if d0 and i % 2:
                continue
            h.box(a, a + .10, 0, e, d0, d0 + .10, n)
        h.box(-w, w, e, e + .11, d0, d0 + .10, n)
        for sd in (-1, 1):
            q = [(sd * (w + .2), e - .05), (0, r), (0, r + .13), (sd * (w + .2), e + .08)]
            h.slab(q if sd < 0 else q[::-1], d0, d0 + .10, n)
        h.box(-.75, .75, 3.55, 3.65, d0, d0 + .1, n)
    h.box(-w, w, 0, .10, 0, 2.7, n)
    h.box(-.05, .05, r, r + .14, -.15, 2.8, n)
    for sd in (-1, 1):
        q = [(sd * w, .1), (sd * (w - .1), .1), (sd * .55, e), (sd * .67, e)]
        h.slab(q if sd > 0 else q[::-1], -.05, 0, n)
        h.g.box(h.x(sd * w) - .02, h.x(sd * w) + .02, BASE, BASE + 2.7 * KH, e * KH, (e + .11) * KH, n)
    h.g.build()
    t = G('green bush noink')                                                      # the topping-out bush with its ribbons
    x, z, y = h.x(0), (r + .14) * KH, BASE - .05
    t.rod((x, y, z - .02), (x, y, z + .12), .012, wood('#6a4a34'), 5)
    rr = random.Random(5)
    for k in range(26):
        v = rr.random()
        t.ball(x + rr.uniform(-1, 1) * .12 * (1.1 - v), y + rr.uniform(-.03, .03), z + .07 + .26 * v, .042 * (1.2 - .5 * v), flat(rr.choice(['#3f7a40', '#56944a', '#2f6a3c']), .8), 7)
    for k, c in enumerate(('#e8402e', '#f8e8c0', '#2f7ac0')):
        t.tube([(x, y - .06, z + .10), (x + .10 + .05 * k, y - .06, z + .02 + .03 * k), (x + .20 + .03 * k, y - .06, z + .05 - .05 * k)], .012, flat(c), 5)
    t.build()


def yard(K):
    st.floor(K, cinder_(), y1=300, back=6., name='yard')
    g = G('yard things')
    pl = wood('#c89a62', .5, .8, .5)
    for i in range(9):                                                             # a way of boards from door to door
        a = X(4) + i * .70
        g.box(a, a + .67, 1.02 + .02 * (i % 2), 1.36, .0, .035, pl)
    b = [brick_(), paint('#a05644', .85, .2, .3), paint('#8e4a3c', .85, .2, .3), paint('#ae6650', .85, .2, .3)]
    r = random.Random(2)
    for lv in range(6):                                                            # bricks, cut off by the edge
        for k in range(6 if lv < 5 else 3):
            a = X(-10) + k * .235 + (lv % 2) * .05
            for y in (-1.75, -1.62):
                g.box(a, a + .222, y, y + .12, .115 * lv, .115 * lv + .106, r.choice(b[1:]))
    g.build()
    f = G('grass noink')
    for u0, u1, d0, d1, n in ((2, 62, .9, 1.55, 60),):
        for _ in range(n):
            f.leaves(X(r.uniform(u0, u1)), r.uniform(d0, d1), 0, .05, .10, leaf('#6a8a44', '#a8a854'), 6, .05)
    f.build()


def cinder_():
    from kit.works import cinder
    return cinder('#b08a70', (), .05, .6)


def board(K):
    g, u, d = G('board'), 150, -.62
    z = Z(199, d)
    for s in (-1, 1):
        g.box(X(u) + s * .62 - .045, X(u) + s * .62 + .045, d + .03, d + .10, 0, z + .58, wood('#8a6244'))
    g.box(X(u) - .79, X(u) + .79, d, d + .035, z - .48, z + .50, paint('#1f5a6a', .4, .2, .2))
    g.box(X(u) - .83, X(u) + .83, d - .02, d + .04, z + .50, z + .56, wood('#c89a62'))
    g.build()
    words(['RAIL STREET HOMES'], u, z + .335, 1.46, .22, d - .008, (0, 0, 0, 0), [CREAM], SLAB, px=900, pad=.02)
    words(['DAY 41 OF 60'], u, z + .06, 1.40, .29, d - .008, CREAM, ['#1f3a50'], BEBAS, px=800, pad=.03)
    words(['WE ARE EARLY'], u, z - .27, 1.46, .29, d - .008, (0, 0, 0, 0), ['#ffc84a'], MARK, px=900, pad=.01, rot=.02)


def otto(K):
    x, d, k = X(86), -1.05, 1.0
    person('otto', x, d, 0., 'carry', 0, glow=.26, k=k)
    z, hx = 62.3 / 26.63 * k, x + 3. / 28
    g = G('beam')
    L0, L1, t = hx - 1.62, hx + 1.78, .012                                         # a finger's breadth out of true, no more
    g.slab([(L0, z - 1.62 * t), (L1, z + 1.78 * t), (L1, z + .20 + 1.78 * t), (L0, z + .20 - 1.62 * t)], d - .02, d + .16, wood(NEW, .4, .7, .1))
    g.build()
    c = G('mugs')
    for i, (dx, col) in enumerate(((-1.25, '#f4ead4'), (-.62, '#2f7ac0'), (.72, '#d8402e'), (1.36, '#f0b83a'))):
        zz, xx, m = z + .20 + dx * t, hx + dx, paint(col, .2, 0., 0., coat=.5)
        c.lathe([(0, 0), (.075, 0), (.085, .02), (.088, .17), (.076, .17), (.074, .14), (0, .14)], xx, d + .05, zz, m, 20)
        c.lathe([(.074, .145), (0, .15)], xx, d + .05, zz, flat('#8a4a28', .3), 14)
        c.tube([(xx + .08, d + .04, zz + .14), (xx + .145, d + .04, zz + .13), (xx + .145, d + .04, zz + .06), (xx + .08, d + .04, zz + .04)], .014, m, 6)
    c.build()
    for i, dx in enumerate((-1.25, -.62, .72, 1.36)):
        skyport.smoke(hx + dx - .02, z + .37 + dx * t, .42, y=d - .05, light='#fff4e4', dark='#e8c0a8', lean=.3, a=.55, seed=i + 2, w=.28)


def build(K):
    behind(K)
    yard(K)
    finished(K)
    scaffolded(K)
    frame(K)
    board(K)
    otto(K)
