"""ELEVEN ENVELOPES. The captain's desk, eight in the morning, hard sun from high windows, dust in the air.
Eleven brown envelopes stand in one tidy row, each behind its number, as evidence does. Number twelve is the fruit basket, and it is not being
handed over. Price has her notebook out and all the time in the world.
Who looks twice: the sign on the wall (NO GIFTS), envelope 7 that cannot be closed, envelope 11 (SORRY), the cap somebody left on the chair."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from cards.fell_roses import cap
from cards.quill_plate import BEBAS, MARK, SERIF, Turn, beam, words
from kit import art2d
from kit import inside as ins
from scn import core, geo, rig
from scn.all import *

DISTRICT, MOOD, FOOT, WIDTH, LAYERS = 'old_quarter', None, 196., 300., []
VIEW = (85., 209., 152., 229.5)
LOOK = dict(ins.LOOKS['cool'], exposure=1.12, sat=1.10, contrast=1.10, shadow_tint='#2f5a80', light_tint='#fff0c0', tint=.10, bloom=.40, ink='#141826')
PRINT = dict(warm=.03)
ZT = .95                                                                       # top of the desk
NAVY = '#2b3f78'


@art2d.cached
def shaft(v=2):
    """sunbeam full of dust: three panes wide, brighter at the top"""
    r, W, H = random.Random(4), 700, 700
    im = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(im)
    for i in range(3):
        a = 10 + i * 128
        d.polygon([(a, 0), (a + 104, 0), (a + 104 + 300, H), (a + 300, H)], fill=80)
    im = im.filter(ImageFilter.GaussianBlur(9))
    im = Image.composite(im, Image.new('L', (W, H), 0), Image.linear_gradient('L').resize((W, H)).point(lambda q: 255 - int(q * .85)))
    d = ImageDraw.Draw(im)
    for _ in range(150):
        y = r.uniform(0, H * .92)
        x = r.uniform(10, 380) + y * 300 / H
        q = r.choice((1.2, 1.6, 2.4))
        d.ellipse((x - q, y - q, x + q, y + q), fill=r.randint(110, 230))
    o = Image.new('RGBA', (W, H), '#fff2cc')
    o.putalpha(im)
    return o


def light(K):
    rig.sky('#8fa8c4', '#a8b4bc', '#6a6a66', .55)
    geo.light('AREA', (X(146), -9., 4.8), 225, '#dce8f4', 6., (math.radians(66), 0, 0), 4.)
    geo.light('POINT', (X(198), D(232), 2.5), 42, '#ffe8cc', .5)                 # a little of it comes back from the desk to the captain
    beam((.62, .62, -.55), 11., '#ffe6b0', [[(u, 110), (u + 24, 110), (u + 98, 240), (u + 74, 240)] for u in (32, 60, 88, 136)], y=-1.4)


def build(K):
    g = G('wall')
    up, dado, tr = stucco('#7f9c92', .45, .15, '#98aea2'), wood('#6a4632', .5, .5, .4), wood('#7e5238', .4, .4, .3)
    g.box(X(60), X(240), 0., .2, 0., 4., up)
    g.box(X(60), X(240), -.04, 0., 0., Z(183), dado)
    g.box(X(60), X(240), -.08, 0., Z(183), Z(180), tr)
    g.quadz(X(60), X(240), -8., .0, 0., ins.carpet('#7a2c34', '#a85a3a', .5))
    g.build()
    # NO GIFTS, the captains before him, all of them empty-handed
    g = G('sign')
    x, z = X(143), Z(167)
    g.box(x - .62, x + .62, -.035, 0., z - .22, z + .22, paint('#f0ead8', .3, .2, .3))
    g.box(x - .58, x + .58, -.037, -.03, z - .18, z + .18, paint('#b8342c', .3, .1, .2))
    g.build()
    text('NO GIFTS', x, z, .24, paint('#f6f0e0', .4, 0., .05), BEBAS, y=-.042, ext=.002, bev=0., width=.98, name='text sharp')
    for u, t in ((114.5, -.03), (171, .02)):
        q = Turn(X(u), Z(163.5), t)
        g = G('frame')
        q.plate(g, -.23, .23, -.30, .30, -.05, 0., wood('#5a3420', .4, .3, .2))
        q.plate(g, -.18, .18, -.25, .25, -.055, -.05, flat('#d8ccaa', .8))
        q.plate(g, -.13, .13, -.25, -.08, -.057, -.055, flat('#3a4668', .8))
        g.ball(q.x, -.05, q.z + .0, .085, flat('#c09070', .8), 14, rz=.105, ry=.012)
        q.plate(g, -.10, .10, .07, .13, -.066, -.064, flat('#26304c', .8))
        g.build()
    geo.card(shaft(), X(136), Z(192, -.62), 5.0, 5.0, y=-.62, glow=.75, name='shaft noink')

    person('price', X(99), D(207), -.10, 'notebook', 0, glow=.28)
    chair(X(93), D(204))
    desk()
    row()
    late_chair(X(107), D(240))
    captain(X(190), D(207.4))
    basket(X(186.5), D(214.5))


def chair(x, y):
    """the back of the visitor's chair she has been given: she sits in it as if it were hers"""
    g, m = G('chair'), wood('#7a4a2e', .45, .4, .3)
    for s in (-1, 1):
        g.tube([(x + s * .25, y, 0.), (x + s * .27, y, 1.18)], .03, m, 8)
    g.box(x - .28, x + .28, y - .02, y + .02, 1.06, 1.18, m)
    g.box(x - .26, x + .26, y - .015, y + .015, .86, .94, m)
    g.build()


def late_chair(x, y):
    """in front, cut off by the edge: the chair they sat on one after the other. The eleventh left without his cap"""
    g, m = G('front chair'), wood('#8a5a38', .45, .4, .3)
    for s in (-1, 1):
        g.tube([(x + s * .36, y, 0.), (x + s * .38, y, 1.02)], .040, m, 9)
        g.ball(x + s * .38, y, 1.05, .055, m, 12)
    for z in (.94, .70):
        g.box(x - .38, x + .38, y - .025, y + .025, z - .065, z + .065, m)
    for i in range(4):
        g.box(x - .22 + i * .14, x - .18 + i * .14, y - .015, y + .015, .3, .9, m)
    g.build()
    cap(x + .36, y - .02, 1.00)


def desk():
    g = G('desk')
    top, m, dk = wood('#8a5434', .5, .3, .3), wood('#74442c', .5, .4, .4), wood('#5e3624', .5, .4, .4)
    y0, y1 = D(228), D(209.5)
    a, b = X(84), X(232)
    g.box(a, b, y0 - .05, y1, ZT - .07, ZT, top)
    g.box(a + .05, b, y0, y1 - .05, .06, ZT - .07, m)
    g.box(a + .02, b, y0 - .02, y1 - .05, 0., .07, dk)
    for u0, u1 in ((87, 117), (120, 168), (171, 201), (204, 232)):
        for (p, q, r_, s_) in ((X(u0), X(u1), .80, .83), (X(u0), X(u1), .13, .16), (X(u0), X(u0) + .03, .16, .80), (X(u1) - .03, X(u1), .16, .80)):
            g.box(p, q, y0 - .02, y0, r_, s_, top)
    g.box(X(146) - 1.60, X(146) + 1.62, D(225.5), D(215.5), ZT, ZT + .006, paint('#2f5a48', .7, .1, .1))       # the leather the evidence stands on
    g.build()
    # the seal of the house in the middle panel
    x, z = X(144), .48
    g = G('seal')
    gold = paint('#d8a440', .3, .1, .15, metal=.45)
    out = [(0, -.29), (.17, -.20), (.23, -.05), (.21, .15), (.24, .21), (.12, .245), (0, .30)]
    pt = lambda k, d=0.: [(x + p * k, z + q * k) for p, q in out] + [(x - p * k, z + q * k) for p, q in out[-2:0:-1]]
    g.slab(pt(1.), y0 - .03, y0, paint('#a87428', .35, .1, .2, metal=.4))
    g.slab(pt(.88), y0 - .045, y0 - .03, gold)
    g.build()
    text('BPD', x, z + .02, .15, flat('#3a2614'), SERIF, y=y0 - .049, ext=.002, bev=0., width=.30, name='text sharp')
    # his things have been pushed to the edge
    g = G('things')
    nx, ny = X(196), D(226)
    g.prism([(ny - .08, ZT), (ny + .08, ZT), (ny + .03, ZT + .15), (ny - .03, ZT + .15)], nx - .40, nx + .40, paint('#4a2a1e', .3, .1, .1))
    g.build()
    text('CAPTAIN', nx, ZT + .075, .085, paint('#f0d080', .3, 0., 0.), BEBAS, y=ny - .088, ext=.002, bev=0., width=.56, name='text sharp')


def row():
    """1 to 11, dressed by the right"""
    r = random.Random(8)
    y = D(219)
    n = 11
    for i in range(n):
        u = 110.6 + i * 6.35
        x, h, w = X(u), .31 + r.uniform(-.012, .012), .195
        c = ('#b98a54', '#c2935c', '#ad7f4c')[i % 3]
        fat = (.05, .04, .06, .035, .05, .04, .11, .05, .04, .055, .02)[i]
        g, m = G('envelope'), paint(c, .9, .1, .2)
        g.box(x - w / 2, x + w / 2, y, y + fat, ZT, ZT + h, m)
        dk = paint(shade(c, -0.2), .9, .1, .2)
        g.slab([(x - w / 2, ZT + h), (x - .02, ZT + h * .66), (x + .02, ZT + h * .66), (x + w / 2, ZT + h)][::1], y - .008, y, dk)
        g.lathe([(0., -.006), (.017, -.005), (.017, 0.)], x, y - .008, ZT + h * .72, flat('#a8342c'), 10, 'y')
        if i == 6:                                                             # this one never did close
            for k in range(4):
                q = Turn(x + (k - 1.5) * .03, ZT + h, (1.5 - k) * .16)
                q.plate(g, -.065, .065, -.06, .10 + .01 * k, y + .02 + k * .014, y + .028 + k * .014, flat(('#9ab88a', '#a8c496')[k % 2], .9))
        g.build()
        # its number on a folded card
        g, ty = G('tent'), D(222.6)
        g.poly([(x - .083, ty - .035, ZT + .008), (x + .083, ty - .035, ZT + .008), (x + .083, ty, ZT + .165), (x - .083, ty, ZT + .165)], flat('#f8f2e2', .8))
        g.poly([(x + .083, ty + .035, ZT + .008), (x - .083, ty + .035, ZT + .008), (x - .083, ty, ZT + .165), (x + .083, ty, ZT + .165)], flat('#e0d8c4', .8))
        g.build()
        geo.card(words((str(i + 1),), 100, 100, fg='#b0281e', f='AlfaSlabOne-Regular.ttf'), x, ZT + .087, .15, .145, y=ty - .042, name='card sharp')
    geo.card(words(('SORRY',), 200, 70, bg='#f4ecd8', fg='#2a3a7a'), X(110.6 + 10 * 6.35), ZT + .245, .19, .07, y=y - .016, rot=.06, name='card sharp')
    tx, ty = X(184), D(222.6)
    g = G('tent')
    g.poly([(tx - .12, ty - .045, ZT + .004), (tx + .12, ty - .045, ZT + .004), (tx + .12, ty, ZT + .22), (tx - .12, ty, ZT + .22)], flat('#ffe24a', .8))
    g.build()
    geo.card(words(('12',), 120, 100, fg='#b0281e', f='AlfaSlabOne-Regular.ttf'), tx, ZT + .115, .21, .19, y=ty - .052, name='card sharp')


def captain(x, y):
    """from the chin down: a good uniform, well filled"""
    body, dark, gold = paint(NAVY, .85, 0., .1), paint('#1e2c58', .85, 0., .1), paint('#e8b848', .3, 0., .05, metal=.4)
    skin = paint('#e8ab88', .75, 0., .02)
    g = G('captain')
    prof = [(.40, .55), (.50, .80), (.545, 1.02), (.55, 1.22), (.52, 1.40), (.43, 1.54), (.26, 1.62), (.16, 1.66)]
    n0 = len(g.v)
    g.lathe([(0., .55)] + prof, 0., 0., 0., body, 30)
    g.v[n0:] = [(x + a, y + b * .60, c) for a, b, c in g.v[n0:]]
    n0 = len(g.v)                                                              # collar, neck, chin
    g.lathe([(.0, 1.58), (.215, 1.58), (.20, 1.71), (0., 1.71)], 0., 0., 0., paint('#dfe6f0', .7, 0., .05), 24)
    g.v[n0:] = [(x + a, y - .04 + b * .85, c) for a, b, c in g.v[n0:]]
    g.ball(x, y - .06, 1.92, .27, skin, 22, rz=.25, ry=.24)
    g.ball(x - .02, y - .20, 1.80, .13, skin, 18, rz=.09, ry=.12)
    dk = flat('#8a4a38', .8)
    g.tube([(x - .02 + .115 * math.sin(t), y - .315 - .02 * math.cos(t), 1.765 - .035 * math.cos(t)) for t in (-1.2, -.6, 0., .6, 1.2)], .009, dk, 6)
    g.tube([(x - .02 + .075 * math.sin(t), y - .335, 1.862 + .030 * math.cos(t)) for t in (-1.25, -.6, 0., .6, 1.25)], .013, dk, 6)
    yf = y - .345
    g.slab([(x - .05, 1.62), (x + .05, 1.62), (x + .065, 1.18), (x, 1.10), (x - .065, 1.18)], yf - .02, yf + .06, dark)
    for s in (-1, 1):
        g.box(x + s * .40 - .12, x + s * .40 + .12, y - .14, y + .12, 1.535, 1.565, gold)
    g.build()
    # ribbons: he has been here a long time
    g = G('ribbons sharp')
    cols = (('#d8443a', '#f0e4c8'), ('#3a7ab0', '#e8b03a'), ('#4a9a6a', '#f0e4c8'), ('#8a4a9a', '#e8b03a'), ('#e8b03a', '#d8443a'), ('#f0e4c8', '#3a7ab0'))
    for i, (a, b) in enumerate(cols):
        px, pz = x + .235 + (i % 3) * .085, 1.43 - (i // 3) * .058
        g.box(px - .04, px + .04, y - .36, y - .20, pz - .025, pz + .025, flat(a, .7))
        g.box(px - .012, px + .012, y - .364, y - .20, pz - .025, pz + .025, flat(b, .7))
    g.build()
    # both arms right round it
    bx, by = X(186.5), D(214.5)
    g = G('arms')
    for s in (-1, 1):
        sh, el, wr = (x + s * .47, y - .05, 1.44), (x + s * .66 - (.02 if s > 0 else -.02), y - .46, 1.13), (bx + s * .22, by - .47, ZT + .235)
        mid = tuple((a + b) / 2 for a, b in zip(el, wr))
        g.tube([sh, tuple((a + b) / 2 + (s * .05 if i == 0 else 0.) for i, (a, b) in enumerate(zip(sh, el))), el, (mid[0] + s * .06, mid[1] - .06, mid[2] - .01), wr],
               [.150, .150, .138, .122, .105], body, 16)
        for k, w in ((.72, .117), (.86, .112)):
            p = tuple(a + (b - a) * k for a, b in zip((mid[0] + s * .06, mid[1] - .06, mid[2] - .01), wr))
            q = tuple(a + (b - a) * (k + .07) for a, b in zip((mid[0] + s * .06, mid[1] - .06, mid[2] - .01), wr))
            g.tube([p, q], w, gold, 16)
        hx, hy, hz = bx + s * .115, by - .50, ZT + .235 + s * .012
        g.ball(hx, hy, hz, .098, skin, 16, rz=.092, ry=.07)
        for k in range(4):                                                     # fingers knitted together
            zz = hz + .062 - k * .040 + (.018 if s > 0 else 0.)
            g.tube([(hx - s * .03, hy - .055, zz), (hx - s * .11, hy - .080, zz - .003), (hx - s * .175, hy - .060, zz - .006)], [.024, .024, .020], skin, 8)
        g.tube([(hx, hy - .03, hz + .08), (hx - s * .08, hy - .05, hz + .115)], [.028, .022], skin, 8)
    g.build()


def basket(x, y):
    g = G('basket')
    wk, wd = paint('#c89a58', .8, .1, .3), paint('#a87840', .8, .1, .3)
    n = 26
    for j in range(7):                                                         # woven: every second row half a step further
        z0 = ZT + .01 + j * .058
        R = .33 + .012 * j
        for i in range(n):
            a0, a1 = 2 * math.pi * (i + (j % 2) * .5) / n, 2 * math.pi * (i + .9 + (j % 2) * .5) / n
            am = (a0 + a1) / 2
            g.tube([(x + R * math.cos(a0), y + R * math.sin(a0), z0 + .028), (x + (R + .022) * math.cos(am), y + (R + .022) * math.sin(am), z0 + .028), (x + R * math.cos(a1), y + R * math.sin(a1), z0 + .028)], .030, (wk, wd)[(i + j) % 2], 6)
    rim = [(x + .425 * math.cos(t), y + .425 * math.sin(t), ZT + .43) for t in (2 * math.pi * i / 28 for i in range(29))]
    g.tube(rim, .035, wk, 8)
    g.lathe([(0., .0), (.33, 0.), (.40, .40), (0., .38)], x, y, ZT, paint('#7a5430', .9, 0., .2), 20)
    g.build()
    g, r = G('fruit'), random.Random(2)
    red, ora, grn, yel, pur = (paint(c, .35, 0., .04, coat=.3) for c in ('#d23a2c', '#f0902a', '#8ab83a', '#f4cc3a', '#7a3a8a'))
    zf = ZT + .47
    for dx, dy, dz, R, m in ((-.26, -.22, .02, .11, red), (.02, -.29, .02, .115, ora), (.27, -.18, .02, .11, grn), (.13, -.06, .13, .115, red), (.30, .10, .06, .11, ora), (-.32, .06, .06, .10, grn)):
        g.ball(x + dx, y + dy, zf + dz, R, m, 16)
        g.tube([(x + dx, y + dy, zf + dz + R * .9), (x + dx + .02, y + dy, zf + dz + R * 1.3)], .010, flat('#5a3a20'), 5)
    for k in range(3):                                                         # bananas
        a = -.35 + k * .22
        g.tube([(x + .16 + k * .055, y - .30, zf + .16), (x + .24 + k * .06, y - .37, zf + .08), (x + .27 + k * .06, y - .40, zf - .05), (x + .22 + k * .065, y - .41, zf - .16)], [.018, .040, .042, .014], yel, 9)
    for i in range(16):                                                        # grapes over the rim
        q = i // 4
        g.ball(x - .20 + ((i % 4) - 1.5) * .052 * (1 - q * .16), y - .40 - .01 * q, zf + .02 - q * .055 + r.uniform(-.01, .01), .036, pur, 9)
    g.build()
    # the pineapple has seen everything
    g = G('pineapple')
    px, py, pz = x - .12, y + .02, zf + .02
    pa, pb = paint('#d89a30', .6, 0., .15), paint('#b87420', .6, 0., .15)
    g.lathe([(0., 0.), (.12, .02), (.155, .14), (.150, .27), (.10, .37), (0., .39)], px, py, pz, pb, 20)
    for j in range(5):
        for i in range(11):
            a = 2 * math.pi * (i + (j % 2) * .5) / 11
            R = (.142, .160, .160, .148, .116)[j]
            g.ball(px + R * math.cos(a), py + R * math.sin(a), pz + .06 + j * .07, .040, pa, 7)
    lf = leaf('#3f8a44', '#69b050')
    for i in range(17):
        a, q = i * 2.4, i / 17
        rr, h = .17 * (1 - q) + .03, .16 + .22 * q
        c, s = math.cos(a), math.sin(a)
        b = (px - s * .024, py + c * .024, pz + .36), (px + s * .024, py - c * .024, pz + .36)
        g.poly([b[0], b[1], (px + c * rr * .7 + s * .016, py + s * rr * .7 - c * .016, pz + .36 + h * .7), (px + c * rr, py + s * rr, pz + .36 + h)], lf)
    g.build()
    # bow and tag
    g, rd = G('bow'), cloth('#e03a4a')
    bx, bz, by = x - .34, ZT + .41, y - .36
    for s in (-1, 1):
        g.tube([(bx, by - .04, bz), (bx + s * .11, by - .06, bz + .075), (bx + s * .175, by - .05, bz + .01), (bx + s * .10, by - .06, bz - .055), (bx, by - .04, bz)], [.02, .042, .046, .042, .02], rd, 9)
        g.poly([(bx + s * .01, by - .03, bz), (bx + s * .05, by - .04, bz), (bx + s * .15, by - .05, bz - .22), (bx + s * .06, by - .05, bz - .20)], rd)
    g.ball(bx, by - .06, bz, .042, rd, 10)
    g.rod((bx - .02, by + .01, bz), (x - .45, by, ZT + .56), .010, flat('#c89a58'), 5)
    g.build()
    geo.card(words(('THANK', 'YOU'), 200, 150, bg='#fff6e0', fg='#a8281e', f=BEBAS), x - .47, ZT + .66, .40, .29, y=by - .02, rot=.10, name='card sharp')
