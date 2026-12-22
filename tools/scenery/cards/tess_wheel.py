"""KETTLE STREET AFTER DARK, live from the top of the wheel. Midnight: the bulbs of the rim warm everything from below, the town lies far down.
Tess at her desk in the highest gondola, a home-made aerial on the crown of the rim, rings of sound going out from its red lamp towards the hill:
there the white tower stands dark but for one window at its top, and that window is open.
For those who look twice: the forged deed hangs on the line, VOID; the aerial is plumbing, a broom handle, a coat hanger and a kitchen sieve;
a gull listens; on the dark hill three small lamps have come on."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from kit import art2d
from kit import life as lf
from kit import pier as pr
from kit import skysea as ss
from kit.arch import *
from rooms import bw_gondola as bg
from scn import geo, rig
from scn.all import *

DISTRICT, WIDTH, MOOD = 'boardwalk', 160, 'night'
VIEW = (0., 160., 0., 100.)
LOOK = dict(exposure=1.12)
TOWER, TIP, AX = (138., 13., 50.), 12., 101.                     # x, top, foot of the tower; line of the lamp; x of the aerial
S_, HOR = .38, 43.                                               # size of the painted town here, line of its horizon
RX, RY, RR = 95., 72., 150.                                      # crown of the rim, its radius
AMBER, PALE = '#ffc460', '#ffe2a0'


def light(K):
    rig.sky('#2c3078', '#5a4486', '#4a3044', .55)
    geo.light('AREA', (X(96), -6., Z(96, -6.)), 330, '#ffb768', 4., (math.radians(118), 0, math.radians(24)), 1.6)      # the bulbs of the rim, from below right
    geo.light('AREA', (X(60), -14., Z(20, -14.)), 520, '#ffd9b0', 5., (math.radians(84), 0, 0), 4.)                     # soft, from the front
    geo.light('AREA', (X(-40), -4., Z(0, -4.)), 150, '#7a90ff', 3., (math.radians(70), 0, math.radians(-70)), 3.)       # the night, from the left


@art2d.cached
def view_png(v=3, k=10):
    """town, hill, tower and the rings, painted flat"""
    W, H = 160 * k, 100 * k
    px0, py0 = 617 - TOWER[0] / S_, 66 - HOR / S_                                            # what part of the big painting is seen
    im = None
    for i in (0, 1, 2, 3, 4, 5, 7, 8):                                                       # without 6: the lights of the hill are out
        p = Image.open(bg.piece(i)).convert('RGBA')
        den = 3
        q = p.crop((round((px0 - bg.MX0) * den), round((py0 - bg.MY0) * den), round((px0 + 160 / S_ - bg.MX0) * den), round((py0 + 100 / S_ - bg.MY0) * den))).resize((W, H), Image.LANCZOS)
        if im is None:
            im = q
        else:
            im.alpha_composite(q)
    im = im.convert('RGB')
    S = 2                                                                                    # drawn twice as large
    im = im.resize((W * S, H * S), Image.BICUBIC)
    u = lambda *p: [(x * k * S, y * k * S) for x, y in p]
    # ---- cold light behind the tower
    a = np.asarray(im, np.float32) / 255
    yy, xx = np.mgrid[0:H * S, 0:W * S].astype(np.float32) / (k * S)
    x, t, f = TOWER
    glow = np.exp(-((xx - x) / 11) ** 2 - ((yy - (t + f) / 2) / 21) ** 2)[..., None]
    a = a + glow * np.array([.16, .22, .36]) * (1 - a)
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    # ---- the tower: set back three times, a crown like a cut stone
    def block(x0, x1, y0, y1, face='#c4d2ea', shade_='#7c8cb8'):
        d.polygon(u((x0, y0), (x1, y0), (x1, y1), (x0, y1)), fill=face)
        m = x0 + (x1 - x0) * .66
        d.polygon(u((m, y0), (x1, y0), (x1, y1), (m, y1)), fill=shade_)
        n = max(3, round((x1 - x0) / 1.15))
        w = (x1 - x0) / n
        for i in range(n):
            q = x0 + w * (i + .5)
            for j in range(int((y1 - y0 - .8) / 1.5)):
                y = y0 + 1. + 1.5 * j
                d.rectangle(u((q - w * .22, y), (q + w * .22, y + .85)), fill='#39466e' if q < m else '#2c3560')
        d.line(u((x0, y0), (x1, y0)), fill='#f2f6ff', width=5)
    block(x - 7.2, x + 7.2, f - 9, f + 1), block(x - 5.4, x + 5.4, f - 19, f - 9), block(x - 4.2, x + 4.2, t + 8.4, f - 19)
    d.polygon(u((x - 3.6, t + 8.4), (x + 3.6, t + 8.4), (x + 3.6, t + 1.6), (x + 2.2, t), (x - 2.2, t), (x - 3.6, t + 1.6)), fill='#d4e0f4')
    d.polygon(u((x + 1.9, t + 8.4), (x + 3.6, t + 8.4), (x + 3.6, t + 1.6), (x + 2.2, t), (x + 1.9, t)), fill='#8c9cc6')
    d.line(u((x, t), (x, t - 5)), fill='#aebcdc', width=6)
    # ---- the one window: lit, both wings open, somebody's curtain and somebody's elbows
    wx, wy = x - .3, t + 4.9
    d.rectangle(u((wx - 1.75, wy - 2.4), (wx + 1.75, wy + 2.3)), fill='#ffc55e')
    d.rectangle(u((wx - 1.35, wy - 2.05), (wx + 1.35, wy + 1.9)), fill='#ffe9a8')
    for sd in (-1, 1):
        d.polygon(u((wx + sd * 1.75, wy - 2.4), (wx + sd * 3.6, wy - 3.), (wx + sd * 3.6, wy + 2.5), (wx + sd * 1.75, wy + 2.3)), fill='#f4f8ff', outline='#5a6a98')
        d.polygon(u((wx + sd * 2.1, wy - 1.95), (wx + sd * 3.25, wy - 2.3), (wx + sd * 3.25, wy + 1.95), (wx + sd * 2.1, wy + 1.85)), fill='#8ea4d4')
    d.ellipse(u((wx - .7, wy - 1.1), (wx + .6, wy + .25)), fill='#4a2c48')
    d.polygon(u((wx - 1.35, wy + 2.3), (wx - .85, wy + .35), (wx + .75, wy + .35), (wx + 1.25, wy + 2.3)), fill='#4a2c48')
    # ---- somebody on the hill has put a lamp on again
    for q, y, c in ((124.5, 53.6, '#ffcf80'), (148.8, 55.4, '#ffb860'), (131., 57.4, '#ffd890')):
        d.rectangle(u((q - .45, y - .5), (q + .45, y + .5)), fill=c)
    b = im.filter(ImageFilter.GaussianBlur(1.3 * k * S))
    m = Image.new('L', im.size, 0)
    md = ImageDraw.Draw(m)
    for q, y, r in ((wx, wy, 5), (124.5, 53.6, 2.2), (148.8, 55.4, 2.2), (131., 57.4, 2.2)):
        md.ellipse(u((q - r, y - r), (q + r, y + r)), fill=150)
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(1.2 * k * S)), np.float32)[..., None] / 255
    a, b = np.asarray(im, np.float32) / 255, np.asarray(b, np.float32) / 255
    a = 1 - (1 - a) * (1 - b * m * .55)
    # ---- the rings: a pencil's idea of sound, stronger towards the hill
    dx, dy = xx - AX, yy - TIP
    r, th = np.hypot(dx, dy), np.arctan2(dy, dx)
    for i, (q, s) in enumerate(((7.5, .75), (14, .62), (21.5, .5), (30, .40), (39.5, .30), (50, .2))):
        wob = q + .22 * np.sin(th * 3 + i) + .12 * np.sin(th * 7 + 2 * i)
        line_ = np.clip(1.25 - np.abs(r - wob) / .28, 0, 1) + .22 * np.exp(-((r - wob) / 1.3) ** 2)
        gap = np.clip((np.cos(th * 2) + .45) * 2.4, 0, 1)                                    # open above and below: two brackets
        a = a + ((line_ * gap * s)[..., None]) * (np.array([1., .70, .62]) - a) * .8
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)


@art2d.cached
def deed_png(v=1):
    im = Image.new('RGBA', (300, 390), '#f2e6c6')
    d = ImageDraw.Draw(im)
    d.rectangle((14, 14, 285, 375), outline='#7a6a5a', width=5)
    d.text((150, 62), 'DEED', font=art2d.font('AbrilFatface-Regular.ttf', 78), fill='#2c2434', anchor='mm')
    for i, w in enumerate((210, 226, 190, 218, 150)):
        d.line((38, 122 + 26 * i, 38 + w, 122 + 26 * i), fill='#8a7c74', width=7)
    d.line((120, 336, 262, 336), fill='#5a4c50', width=4)
    d.text((190, 312), 'Rosie', font=art2d.font('Yellowtail-Regular.ttf', 58), fill='#3a4a8a', anchor='mm')
    s = Image.new('RGBA', im.size)
    e = ImageDraw.Draw(s)
    e.rounded_rectangle((28, 140, 272, 254), 14, outline='#d02c30', width=13)
    e.text((150, 200), 'VOID', font=art2d.font('BowlbyOne-Regular.ttf', 82), fill='#d02c30', anchor='mm')
    im.alpha_composite(s.rotate(14, Image.BICUBIC))
    return im


@art2d.cached
def sign_png(v=2):
    """house paint on the side of a box"""
    im = Image.new('RGBA', (980, 250), '#c89a62')
    d, r = ImageDraw.Draw(im), random.Random(5)
    for i in range(70):
        x = r.uniform(0, 980)
        d.line((x, 0, x + r.uniform(-3, 3), 250), fill=r.choice(('#bf9059', '#d0a46c')), width=3)
    d.text((490, 82), 'KETTLE STREET', font=art2d.fit(d, 'KETTLE STREET', 'BowlbyOne-Regular.ttf', 850, 112), fill='#5a1c34', anchor='mm')
    d.text((490, 182), 'AFTER DARK', font=art2d.fit(d, 'AFTER DARK', 'BowlbyOne-Regular.ttf', 760, 104), fill='#a8283a', anchor='mm')
    return im


@art2d.cached
def onair_png(v=2):
    im = Image.new('RGBA', (380, 150), '#7a1018')
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, 371, 141), 16, fill='#e83428')
    d.text((190, 78), 'ON AIR', font=art2d.fit(d, 'ON AIR', 'BowlbyOne-Regular.ttf', 330, 110), fill='#fff2d0', anchor='mm')
    return im


def far(K):
    c = geo.card(view_png(), X(80), Z(50, 60.), 160 / 28, 100 / 26.63, 60., name='view noink flat')
    c.data.materials[0] = ss.shown(K, view_png())


def bulb(g, x, y, d, r, c, k=3., cam=2.4):
    g.ball(X(x), d, Z(y, d), r, emit(c, k, cam), 8)


def rim(K):
    iron_, dk = paint('#b88c7c', .5, .5, .5, under='#6a4038'), paint('#74506a', .6, .4, .5)
    g, gb = G('rim'), G('rim bulbs noink')
    P = lambda r, t, d=.5, dy=0.: (X(RX + r * math.sin(t)), d, Z(RY + RR + dy - r * math.cos(t), d))
    ts = np.linspace(-.72, .52, 50)
    for r, th in ((RR, .065), (RR - 15, .052)):
        g.tube([P(r, t, 1.5, -4.5) for t in ts], th * .8, dk, 7)                              # the far ring
        g.tube([P(r, t) for t in ts], th, iron_, 9)
    n = 30
    for i in range(n):
        a, b = ts[0] + (ts[-1] - ts[0]) * i / n, ts[0] + (ts[-1] - ts[0]) * (i + 1) / n
        p, q = ((RR, RR - 15), (RR - 15, RR))[i % 2]
        g.tube([P(p, a), P(q, b)], .028, dk, 5)
        if i % 2 == 0:
            g.tube([P(RR, a), P(RR, a, 1.5, -4.5)], .03, dk, 5)
            g.lathe([(.075, 0), (.075, .05), (0, .07)], *P(RR - 15, b)[:2], P(RR - 15, b)[2], dk, 10, 'y')
    for t in (-.12, .10, .33):                                                               # spokes with coloured bulbs
        for o in (-.012, .012):
            g.tube([P(RR - 15, t + o), P(60, t + o * 2.4)], .036, dk, 6)
        for i in range(6):
            x, d, z = P(RR - 21 - 7 * i, t, .36)
            gb.ball(x, d, z, .055, emit(('#ff8a9a', '#ffc060', '#8ae0c8')[i % 3], 2.6, 2.2), 8)
    for i, t in enumerate(np.arange(-.70, .50, .0335)):
        x, d, z = P(RR + .4, t, .38)
        gb.ball(x, d, z, .062, emit(('#ffb040', '#ffd070')[i % 2], 2.6, 1.75), 9)
    g.build(), gb.build()
    for x in (84, 104, 124, 144):
        y = RY + RR - math.sqrt(RR ** 2 - (x - RX) ** 2)
        K.glow(x, y, 15, AMBER, .15)
        geo.light('POINT', (X(x), -.1, Z(y - 2, -.1)), 9, '#ffb858', .15)


def aerial(K):
    d = .42
    g = G('aerial')
    at = lambda x, y, dd=0.: (X(x), d + dd, Z(y, d + dd))
    cu, gv, br, tape = copper(), metal('#b4bcc8', .35, .3, .3), brass(), flat('#d6dce4', .45, .6)
    top = RY + .3
    # ---- three pipes that were never meant for each other
    g.tube([at(AX, top), at(AX, 52)], .062, gv, 12)
    g.tube([at(AX, 53), at(AX, 34)], .048, cu, 12)
    g.tube([at(AX, 35.5), at(AX, TIP + 3)], .040, wood('#d8a860', along='z'), 10)
    for y, r, h in ((54, .085, .17), (35.8, .072, .15)):
        g.lathe([(0, 0), (r, 0), (r, h), (0, h)], X(AX), d, Z(y, d), tape, 14)
    g.lathe([(.16, 0), (.16, .05), (.09, .09), (.075, .2), (0, .2)], X(AX), d, Z(top + .6, d), gv, 14)
    for sd in (-1, 1):                                                                       # bolted to the rim with two hose clamps and good will
        g.tube([at(AX + sd * 5, top + 1, -.02), at(AX, 65, -.02)], .026, gv, 6)
        g.tube([at(AX + sd * 1.2, 48), at(AX + sd * 17, top + (1.6 if sd > 0 else -.3))], .011, gv, 4)
    # ---- the dipole
    y = 25.
    g.box(X(AX - 1.8), X(AX + 1.8), d - .10, d + .04, Z(y + 1.4, d), Z(y - 1.4, d), wood('#a8703c'))
    loop = [(AX - 1, y + 1.7), (AX - 14, y + 1.7), (AX - 15.4, y + .9), (AX - 15.4, y - .9), (AX - 14, y - 1.7), (AX + 14, y - 1.7), (AX + 15.4, y - .9), (AX + 15.4, y + .9), (AX + 14, y + 1.7), (AX + 1, y + 1.7)]
    g.tube([at(*p, -.12) for p in loop], .017, gv, 7)
    for sd in ():
        g.ball(*at(AX + sd * 8.8, 43, -.09), .045, paint('#c8483c', .4, 0, 0), 8)                 # corks, against eyes
    # ---- coat hanger
    hx, hy, wh = AX - 9.5, 26.7, flat('#f4ece0', .4)
    g.tube([at(hx - 1.1, hy + 1.2, -.14), at(hx - 1.2, hy - .2, -.14), at(hx - .3, hy - 1.1, -.14), at(hx + .9, hy - .4, -.14), at(hx + .8, hy + 1., -.14), at(hx, hy + 2.2, -.14), at(hx, hy + 4.2, -.14)], .017, wh, 6)
    g.tube([at(hx, hy + 4.2, -.14), at(hx - 7., hy + 8.3, -.14), at(hx - 7.2, hy + 9.3, -.14), at(hx - 6.4, hy + 9.8, -.14), at(hx + 6.4, hy + 9.8, -.14), at(hx + 7.2, hy + 9.3, -.14), at(hx + 7., hy + 8.3, -.14), at(hx, hy + 4.2, -.14)], .019, wh, 6)
    # ---- a kitchen sieve looks at the hill
    s = len(g.v)
    x0, z0 = X(AX + 5.4), Z(57, d - .15)
    prof = [(math.sin(a) * .21, -math.cos(a) * .16) for a in np.linspace(0, math.pi / 2, 7)]
    g.lathe(prof, x0, d - .15, z0, metal('#c8d0dc', .3, .05, .2), 20, 'y')
    g.ring(x0, d - .15, z0, .20, .225, -.02, .02, gv, 22)
    for i in range(3):
        for j in range(5 + i * 3):
            a = j * 2 * math.pi / (5 + i * 3) + i
            q = .05 + .055 * i
            g.ball(x0 + q * math.cos(a), d - .15 - .162 * math.sqrt(max(0, 1 - (q / .21) ** 2)), z0 + q * math.sin(a), .011, flat('#3a3448'), 5)
    g.tube([at(AX, 58), (x0 - .2, d - .12, z0)], .024, paint('#3f8f90', .4, .2, .2), 7)
    # ---- the cable to the desk, pegged to the guy
    g.wire(at(AX - .6, 62, -.1), (X(64), -1.9, Z(74, -1.9)), .32, .017, flat('#1e1a2c', .5), 20)
    for i in range(5):
        g.tube([at(AX + .0 + 1.6 * math.cos(t) * .9, 60.5 + .5 * i + .35 * math.sin(t), -.07 - .02 * math.sin(t)) for t in np.linspace(0, 6.28, 14)], .014, flat('#1e1a2c', .5), 5)
    # ---- the lamp
    g.lathe([(.075, 0), (.09, .03), (.09, .06), (.05, .07)], X(AX), d, Z(TIP + 3.3, d), gv, 14)
    g.build()
    g = G('aerial lamp noink')
    g.lathe([(0, .0), (.075, .01), (.088, .09), (.075, .17), (.035, .21), (0, .22)], X(AX), d, Z(TIP + 2, d), emit('#ff3a28', 6., 3.), 16)
    g.build()
    geo.light('POINT', (X(AX), d - .35, Z(TIP - 1, d)), 16, '#ff4030', .08)
    K.glow(AX, TIP - 1, 13, '#ff3a28', .6), K.glow(AX, TIP - 1, 4.5, '#ffb090', .5)
    lf.bird(K, 'gull', 127, RY + 2.6, 'look', -1, d=.42, k=.62, name='gull')


CX_, HW = 36., 43.                                                                           # middle and half width of the canopy


def canopy(K):
    ce, cd, br, gold = cloth('#f2e4c4', rough=.8), cloth('#c23a3c', rough=.8), brass(), cloth('#d8a24a')
    n = 11
    def pt(a, v):
        k = math.cos(v * math.pi / 2) ** .8 * .92 + .08
        d = -2.5 + 1.6 * v + .4 * a * a
        return X(CX_ + HW * a * k), d, Z(24 - 30 * math.sin(v * math.pi / 2) ** .8 + 2.6 * (1 - a * a) * (1 - v), d)
    g, t = G('canopy'), G('canopy trim')
    for i in range(n):
        a0, a1, c = -1 + 2 * i / n, -1 + 2 * (i + 1) / n, cd if i % 2 else ce
        g.sheet(lambda u, v: (lambda p: (p[0], p[1] - .05 * math.sin(math.pi * u) * (1 - v), p[2] - .02 * math.sin(math.pi * u)))(pt(a0 + (a1 - a0) * u, v)), 8, 12, c)
        m = 9
        up = [pt(a0 + (a1 - a0) * j / m, 0) for j in range(m + 1)]
        lo = [(p[0], p[1] - .01, p[2] - .10 - .085 * math.sin(math.pi * j / m) ** .7) for j, p in enumerate(up)]
        for j in range(m):
            g.poly([lo[j], lo[j + 1], (up[j + 1][0], up[j + 1][1] - .01, up[j + 1][2]), (up[j][0], up[j][1] - .01, up[j][2])], c)
        t.tube([(p[0], p[1] - .02, p[2] - .01) for p in lo], .013, gold, 5)
        t.ball((lo[4][0] + lo[5][0]) / 2, lo[4][1] - .02, lo[4][2] - .035, .024, gold, 7)
    g.build()
    t.tube([(p[0], p[1] - .03, p[2]) for p in (pt(-1 + i / 20, 0) for i in range(41))], .030, br, 9)
    t.build()
    b = G('canopy bulbs noink')
    for i in range(20):
        p = pt(-1 + 2 * (i + .5) / 20, 0)
        b.ball(p[0], p[1] - .07, p[2], .032, emit((AMBER, PALE)[i % 2], 2.2, 2.2), 8)
    b.build()


def gondola(K):
    br, cr, red, lea = brass(), paint('#f0e2c2', .35, .35, .35, under='#a88a6a'), paint('#a8303a', .35, .3, .35, under='#f0e2c2'), paint('#8a2440', .32, .1, .25, bump=.05)
    x0, x1, F_ = 3., 70., -2.3
    # ---- hull: a round-bellied tub that hangs free
    g = G('hull')
    side = lambda y: 11. * max(0., (y - 81) / 17.) ** 2.6
    ys = [80, 82, 85, 87.5, 90, 92, 94, 95.5, 97, 98]
    bel = lambda y: -.10 * math.sin(min(1., (y - 80) / 12) * math.pi / 2) + .42 * max(0., (y - 91) / 7) ** 2
    p_ = lambda t, y: (X(x0 + side(y) + (x1 - x0 - 2 * side(y)) * t), F_ + bel(y) + .30 * abs(2 * t - 1) ** 6, Z(y, F_ + bel(y)))
    for ya, yb in zip(ys, ys[1:]):
        for i in range(12):
            c = br if yb <= 82 else cr if yb <= 87.5 else red
            g.poly([p_(i / 12, yb), p_((i + 1) / 12, yb), p_((i + 1) / 12, ya), p_(i / 12, ya)], c, True)
    for y, r in ((80, .045), (87.5, .026), (98, .040)):
        g.tube([(p_(i / 24, y)[0], p_(i / 24, y)[1] - .02, p_(i / 24, y)[2]) for i in range(25)], r, br, 9)
    # ---- the pin it swings on: a brass boss at the side, an arm from the rim
    yk = 74.
    for dd, r, m in ((-.02, .19, metal('#7a6470', .4, .3, .3)), (-.08, .13, br), (-.13, .05, paint('#a8303a', .3, 0, 0))):
        g.lathe([(0, dd - .05), (r * .8, dd - .05), (r, dd), (r, dd + .05)], X(x1 + 2.6), F_, Z(yk, F_), m, 20, 'y')
    for sd in (-1, 1):
        g.tube([(X(x1 + 2.6), F_ + .08, Z(yk, F_ + .08) + sd * .07), (X(x1 + 13.5), .42, Z(72.6 + (0 if sd > 0 else 14.8), .42))], .045, metal('#8a7078', .4, .4, .4), 8)
    # ---- bench: buttoned leather
    d, k = -.42, 7
    a, b = X(8), X(65)
    crest = lambda t: Z(60 - 5.5 * math.sin(math.pi * t) ** .8, d)
    g.box(a, b, d + .10, d + .16, Z(96, d), Z(62, d), wood('#6a3e30', rough=.4))
    for i in range(k):
        p, q = a + (b - a) * i / k, a + (b - a) * (i + 1) / k
        zb = Z(84, d)
        for v0, v1 in ((0., .52), (.52, 1.)):
            g.sheet(lambda u, v: (p + .004 + (q - p - .008) * u, d + .08 - .09 * (max(0, math.sin(math.pi * u)) * max(0, math.sin(math.pi * v))) ** .55, zb + (crest((i + u) / k) - zb) * (v0 + (v1 - v0) * v)), 8, 6, lea)
        if i:
            g.ball(p, d + .05, zb + (crest(i / k) - zb) * .52, .022, br, 8)
    g.tube([(a + (b - a) * t, d + .08, crest(t) + .02) for t in np.linspace(0, 1, 25)], .035, br, 9)
    # ---- posts
    for x, dd, y, w in ((x0 + 1.5, F_ + .08, 80, .042), (x1 - 1.5, F_ + .08, 80, .042), (9, -.3, 62, .026), (64, -.3, 62, .026)):
        zb, zt = Z(y, dd), Z(27, dd)
        g.tube([(X(x), dd, zb), (X(x), dd, zt)], w, br, 10)
        g.tube([(X(x) + w * .8 * math.cos(i * .8), dd + w * .8 * math.sin(i * .8), zb + (zt - zb) * i / 70) for i in range(71)], w * .42, br, 5)
        g.lathe([(w * 2.2, 0), (w * 2.2, .03), (w * 1.3, .09), (0, .1)], X(x), dd, zb, br, 12)
    g.build()
    geo.card(sign_png(), X(37), Z(89.6, F_ - .16), 49 / 28, 12.5 / 26.63, F_ - .16, .85, rot=-.018, name='sign sharp')
    g = G('sign strings')
    for x in ():
        g.tube([(X(x), F_ - .17, Z(85.6, F_ - .17)), (X(x), F_ - .08, Z(80, F_ - .08) + .05)], .012, flat('#e8dcc0'), 5)
    for x, y, r in ((13.2, 83.6, .5), (60.6, 84.2, -.45)):                                     # silver tape
        q = len(g.v)
        g.quad(X(x - 2.3), X(x + 2.3), Z(y + .9, F_ - .18), Z(y - .9, F_ - .18), F_ - .18, flat('#c8ccd4', .4, .6))
    g.build()


def desk(K):
    """a board across the tub, and on it the whole station"""
    d = -2.12
    top = 77.6
    at = lambda x, y, dd=0.: (X(x), d + dd, Z(y, d + dd))
    zt = Z(top, d)
    r = random.Random(3)
    g = G('desk')
    g.box(X(5), X(69), d - .08, d + .34, zt - .05, zt, wood('#a8784a', rough=.6))
    # ---- milk crate with singles
    x0, x1 = X(8), X(23)
    pl = paint('#3f8f90', .5, .2, .3)
    h = .27
    for dd in (-.03, .27):
        for z in (0., .09, .18, h - .03):
            g.box(x0, x1, d + dd - .012, d + dd + .012, zt + z, zt + z + .035, pl)
        for i in range(7):
            q = x0 + (x1 - x0) * i / 6
            g.box(q - .014, q + .014, d + dd - .013, d + dd + .013, zt, zt + h, pl)
    for i, (q, h_) in enumerate(((-.15, .22), (.05, .20), (.17, .235), (-.05, .285), (.10, .32), (-.16, .33))):     # singles, their sleeves to the front
        geo.card(art2d.sleeve(i + 3), (x0 + x1) / 2 + q, zt + h_, .20, .20, d + .01 + .04 * i, .6, rot=r.uniform(-.10, .10), glow=.08, name='single')
    # ---- thermos with its cup
    x = X(27.4)
    g.lathe([(.062, 0), (.066, .01), (.066, .24), (.05, .28), (.04, .29)], x, d + .10, zt, cloth('#b83a3c', '#3a5a4a', .035), 16)
    g.lathe([(.046, .285), (.05, .29), (.048, .36), (0, .365)], x, d + .10, zt, paint('#e8dcc0', .3, .1, .1), 16)
    g.lathe([(.028, 0), (.040, .075), (.034, .075), (.026, .02), (0, .02)], X(31.2), d - .02, zt, paint('#e8dcc0', .3, .1, .1), 14)
    # ---- mixing box: a biscuit tin's ambition
    x0, x1 = X(33), X(50)
    g.prism([(d - .06, zt), (d + .26, zt), (d + .26, zt + .17), (d - .06, zt + .11)][::1], x0, x1, metal('#3c4058', .4, .05, .2, .5))
    for i in range(6):
        q = x0 + (x1 - x0) * (i + .7) / 8.6
        g.box(q - .006, q + .006, d - .068, d - .060, zt + .015, zt + .10, flat('#12101c'))
        z = zt + (.02 + .055 * r.random())
        g.box(q - .020, q + .020, d - .085, d - .062, z, z + .022, flat(('#f0e8d8', '#e84a3c', '#f0c040')[i % 3]))
        g.lathe([(.022, 0), (.02, -.03), (0, -.03)], q, d + .07, zt + .145, flat(('#e84a3c', '#f0e8d8', '#3ac8c0')[i % 3]), 9, 'y')
    # ---- turntable
    x0, x1 = X(51.5), X(66.5)
    g.box(x0, x1, d - .06, d + .30, zt, zt + .10, wood('#7a4a34', rough=.35))
    c = (x0 + x1) / 2 - .05
    g.lathe([(0, .10), (.20, .10), (.20, .13), (0, .13)], c, d + .12, zt, flat('#16121e', .25, .5), 30)
    g.lathe([(0, .131), (.075, .131), (.075, .136), (0, .136)], c, d + .12, zt, flat('#f0c040', .6), 20)
    g.tube([(x1 - .05, d + .22, zt + .1), (x1 - .05, d + .22, zt + .2), (x1 - .13, d + .02, zt + .17)], .013, metal('#d8dce4', .3, 0, 0), 7)
    # ---- microphone on a bent lamp arm
    g.tube([at(51, top, .14), at(56, 68, .1), at(54, 61.5, .06), at(51.4, 60, .04)], .017, metal('#b8c0cc', .3, 0, 0), 8)
    m = at(50, 59.6, .04)
    g.lathe([(0, -.0), (.03, .0), (.034, .06), (0, .06)], m[0], m[1] + .0, m[2] - .06, flat('#2c2838'), 10)
    g.ball(m[0], m[1], m[2] + .015, .050, metal('#c8ccd8', .4, 0, .2), 12)
    # ---- line with the deed
    g.wire((X(4.5), F_LINE, Z(31.5, F_LINE)), (X(27), F_LINE, Z(30, F_LINE)), .05, .009, flat('#e8dcc0'), 14)
    for q in (9.5, 18.5):
        g.box(X(q) - .017, X(q) + .017, F_LINE - .03, F_LINE + .03, Z(35.4, F_LINE), Z(31.6, F_LINE), wood('#e0b878'))
    g.build()
    geo.card(deed_png(), X(14), Z(42.6, F_LINE), 14.2 / 28, 18.6 / 26.63, F_LINE - .012, .85, glow=.12, rot=.03, name='deed sharp')
    # ---- needles and lamps of the mixing box
    g = G('meters noink')
    for i in range(5):
        for j in range(4):
            q = X(44.6) + .034 * i
            on = j < (3, 4, 2, 3, 1)[i]
            z = zt + .025 + .024 * j
            g.box(q - .013, q + .013, d - .067, d - .061, z, z + .017, emit(('#5aff8a', '#5aff8a', '#ffd040', '#ff4a30')[j], 3., 2.4) if on else flat('#1c2430'))
    g.build()
    # ---- ON AIR, hung from the canopy
    x, y, dd = 57.5, 38., -2.2
    g = G('on air box')
    g.box(X(x - 9), X(x + 9), dd, dd + .14, Z(y + 3.9, dd), Z(y - 3.9, dd), paint('#2c2434', .5, .2, .2))
    for q in (x - 7, x + 7):
        g.tube([(X(q), dd + .07, Z(y - 3.9, dd)), (X(q), dd + .07, Z(22, dd))], .009, br_(), 5)
    g.build()
    c = geo.card(onair_png(), X(x), Z(y, dd - .012), 17 / 28, 7 / 26.63, dd - .012, .6, glow=1., name='on air sharp')
    K.glow(x, y, 15, '#ff4030', .22)
    geo.light('POINT', (X(x), dd - .35, Z(y + 4, dd)), 5, '#ff5a40', .1)


F_LINE = -2.0
br_ = brass


def build(K):
    far(K), rim(K), aerial(K), gondola(K), canopy(K), desk(K)
    person('tess', X(38.5), -1.25, Z(97.5, -1.25), 'headphones', 0, glow=.38, k=1.12)
