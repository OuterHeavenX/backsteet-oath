"""Noon at QUINN & MERCER REPAIRS. Eli has repaired something. It smokes, one wheel has left for the harbour, and there is a screw over.
Mara says nothing. The board on the back wall is set to 0 again; nobody has ever needed the second digit."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from cards.eli_pancakes import BEB, MARK, hand
from kit import life
from kit import shopfit as sf
from kit import street as st
from kit import vehicles as vh
from kit.arch import *
from scn import rig
from scn.all import *

DISTRICT = 'old_quarter'
WIDTH = 260
VIEW = (40., 208., 125., 230.)
LOOK = dict(exposure=.98, sat=1.12, contrast=1.1, lift='#101426', shadow_tint='#3c5c94', light_tint='#fff0c8', tint=.10, bloom=.3)
PRINT = dict(warm=.02, vignette=.13)
CAR = dict(u=100, y=219.5, tilt=-2.6, pivot=(-1.1, 0.))


def light(K):
    rig.sky('#6a9ae0', '#e0e4e8', '#a89884', 1.15)
    rig.sun((-.30, .52, -1.), 12., '#fff0cc', .8)


@art2d.cached
def smoke_pic(v=3):
    """black smoke the way it looks when somebody was sure"""
    s = 2
    W, H = 420, 620
    ink, body, rim = (Image.new('L', (W * s, H * s), 0) for _ in range(3))
    r = random.Random(8)
    puffs = [(120, 560, 34), (140, 510, 46), (118, 455, 52), (165, 430, 50), (130, 385, 58), (185, 360, 60), (150, 305, 64), (215, 290, 62), (190, 230, 74), (262, 225, 62),
             (235, 160, 78), (305, 165, 64), (180, 150, 50), (285, 95, 70), (345, 105, 52), (230, 80, 48)]
    di, db, dr = (ImageDraw.Draw(q) for q in (ink, body, rim))
    for x, y, a in puffs:
        di.ellipse(((x - a - 6) * s, (y - a - 6) * s, (x + a + 6) * s, (y + a + 6) * s), fill=255)
        db.ellipse(((x - a) * s, (y - a) * s, (x + a) * s, (y + a) * s), fill=255)
    for x, y, a in puffs:
        dr.ellipse(((x - a * .35) * s, (y - a * .95) * s, (x + a * .95) * s, (y + a * .35) * s), fill=150)
        dr.ellipse(((x - a * .55) * s, (y - a * .72) * s, (x + a * .72) * s, (y + a * .55) * s), fill=40)
    rim = rim.filter(ImageFilter.GaussianBlur(5))
    a = [np.asarray(q.resize((W, H), Image.LANCZOS), np.float32) / 255 for q in (ink, body, rim)]
    out_ = np.zeros((H, W, 4), np.float32)
    c0, c1, c2 = (np.array(c, np.float32) for c in ((14, 10, 20), (44, 38, 50), (112, 100, 110)))
    col = c0 + (c1 - c0) * a[1][..., None]
    out_[..., :3] = col + (c2 - col) * (a[2] * a[1])[..., None]
    out_[..., 3] = 255 * a[0] * np.linspace(.72, 1, H)[:, None]
    return Image.fromarray(np.clip(out_, 0, 255).astype(np.uint8))


@art2d.cached
def tally_pic(v=2):
    im = Image.new('RGBA', (560, 400), '#f0e4c0')
    d = ImageDraw.Draw(im)
    d.rectangle((8, 8, 551, 391), outline='#2a2430', width=8)
    d.rectangle((8, 8, 551, 180), fill='#c8302e')
    art2d.line(d, 'DAYS SINCE', BEB, 96, 10, '#fff4dc', 520)
    art2d.line(d, 'ELI HELPED', BEB, 96, 92, '#fff4dc', 520)
    for x, t in ((178, ''), (382, '0')):                              # two hooks for number cards; the left one still has its price tag
        d.rounded_rectangle((x - 78, 204, x + 78, 376), 10, fill='#fffaf0' if t else '#dccfa8', outline='#2a2430', width=6)
        d.ellipse((x - 8, 210, x + 8, 226), fill='#2a2430')
        if t:
            d.text((x, 298), t, font=art2d.font(MARK, 170), fill='#c8302e', anchor='mm')
    return im


@art2d.cached
def puff_pic(v=2):
    """dust that a wheel throws up"""
    im = Image.new('RGBA', (400, 250), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    P = ((90, 170, 66), (180, 130, 88), (280, 160, 70), (340, 196, 44), (130, 200, 50), (230, 196, 54))
    for g_, c in ((0, '#d8c8a8'), (12, '#fbf2dc')):
        for x, y, a in P:
            d.ellipse((x - a + g_ * 1.6, y - a + g_ * .4, x + a - g_ * .4, y + a - g_ * 2), fill=c)
    d.rectangle((0, 244, 400, 250), fill=(0, 0, 0, 0))
    return im


@art2d.cached
def soot_pic(v=2):
    im = Image.new('L', (200, 160), 0)
    d = ImageDraw.Draw(im)
    for x, y, a, b in ((80, 80, 52, 34), (118, 66, 46, 26), (104, 104, 38, 22), (150, 84, 22, 14), (40, 60, 14, 9)):
        d.ellipse((x - a, y - b, x + a, y + b), fill=235)
    im = im.filter(ImageFilter.GaussianBlur(4))
    q = Image.new('RGBA', im.size, '#241c28')
    q.putalpha(im)
    return q


def tilted(a, z):
    """a point of the car (metres along it, height) -> world x, z"""
    t, (pa, pz) = math.radians(CAR['tilt']), CAR['pivot']
    return X(CAR['u']) + pa + (a - pa) * math.cos(t) - (z - pz) * math.sin(t), pz + (a - pa) * math.sin(t) + (z - pz) * math.cos(t)


def the_car(K):
    whole = vh.Veh.wheel
    vh.Veh.wheel = lambda s, a, *k, **q: None if a > 0 else whole(s, a, *k, **q)       # the front one has gone its own way
    try:
        vh.car(K, CAR['u'], CAR['y'], 'hatch', '#d8583a', 1, .25, wheels='steel', tilt=CAR['tilt'], pivot=CAR['pivot'])
    finally:
        vh.Veh.wheel = whole
    d0 = D(CAR['y'])
    P = paint('#d8583a', .3, .15, .3)
    BK = flat('#1e1822', .6)
    g = G('engine')
    q = [tilted(a, z) for a, z in ((1.02, .80), (1.64, .66), (1.62, .815), (1.02, .945))]
    g.slab(q, d0 + .12, d0 + 1.45, BK)
    for a, b, w in ((1.16, .30, .22), (1.18, .80, .24)):
        x, z = tilted(a, .92)
        g.box(x, x + w, d0 + b, d0 + b + .32, z - .1, z + .10, paint(('#3a78b8', '#c8ccd4')[b > .5], .4, .3, .5))
    x, z = tilted(1.46, .85)
    g.lathe([(0, 0), (.09, 0), (.09, .11), (.05, .13), (0, .13)], x, d0 + .42, z - .02, chrome(), 14)
    g.build()
    g = G('bonnet')
    (xa, za), (xb, zb) = tilted(1.0, .93), tilted(1.40, 1.62)
    g.slab([(xa, za), (xa + .045, za - .01), (xb + .045, zb - .01), (xb, zb)], d0 + .08, d0 + 1.5, P)
    g.tube([tilted(1.5, .84)[:1] + (d0 + .14,) + tilted(1.5, .84)[1:], (xb - .03, d0 + .14, zb - .16)], .012, steel(), 5)
    g.build()
    g = G('jack')                                                              # what holds the corner up: a jack, a phone book, another phone book
    x, z = tilted(1.10, .20)
    g.box(x - .20, x + .20, d0 + .12, d0 + .44, 0, .065, flat('#e8c23a', .8))
    g.box(x - .18, x + .19, d0 + .13, d0 + .45, .07, .13, flat('#d8d0c0', .8))
    g.lathe([(.10, 0), (.07, .02), (.05, z - .16), (.08, z - .13), (0, z - .13)], x, d0 + .28, .13, paint('#3a5a8a', .4, .4, .5), 14)
    g.lathe([(0, -.03), (.12, -.03), (.14, 0), (.12, .04)], x, d0 + .16, .30, steel(), 20, 'y')
    g.build()


def build(K):
    st.floor(K, slabs('#c4b8a4', wet=0., crack=.8), -20, 300, y0=214, name='yard')
    CR = brick('#e4d6b4', '#cfbd94', '#a89c84', whitewash=.35, grime=.7)
    TE = paint('#2f6f78', .45, .35, .6, under='#8a6a50')
    f = Face(-40, 300, 40, CR, trim=stone('#b8a890'), name='garage')
    g = f.g
    x0, x1, zt = X(50), X(196), Z(145.5)
    f.hole(50, 196, 145.5)
    for a, b in ((x0 - .09, x0), (x1, x1 + .09)):                              # door frame, guide rails, the rolled-up door in its box
        g.box(a, b, -.06, .32, 0, zt, TE)
    g.box(x0 - .1, x1 + .1, -.09, .06, zt - .02, zt + .10, TE)
    g.tube([(x0, .22, zt - .06), (x1, .22, zt - .06)], .13, corrugated('#8aa4a2', .06, .2, .5, 'z'), 14)
    for a, b in ((-40, 46.5), (199.5, 300)):
        g.box(X(a), X(b), -.03, .01, 0, 1.05, brick('#3a7078', '#2f5f68', '#5a7a7a', grime=.9))
        g.box(X(a), X(b), -.035, .01, 1.05, 1.11, paint('#e0a828', .5, .4, .6))
    f.sign(46, 202, 128, 143, 'QUINN & MERCER REPAIRS', bg='#1f6a5c', fg='#fff0cc', depth=.18, fit=.70)
    # ---- inside
    dp = 3.3
    g.box(x0 - 1, x1 + 1, .3, dp, -.05, .003, concrete('#8a868c', .5, 0))
    g.box(x0 - 1, x1 + 1, dp, dp + .1, 0, 4, brick('#b8b0a4', '#a49a90', '#8a8480', whitewash=.7, grime=.5))
    g.box(x0 - 1, x1 + 1, dp - .02, dp, 0, 1.0, paint('#3a7078', .5, .3, .6))
    for a, b in ((x0 - 1, x0 - .9), (x1 + .9, x1 + 1)):
        g.box(a, b, .3, dp, 0, 4, flat('#9a948c'))
    g.box(x0 - 1, x1 + 1, .3, dp, 3.6, 3.7, flat('#8a8480'))
    f.done()
    for u in (80, 125, 170):
        geo.light('AREA', (X(u), 1.5, 3.5), 46, '#c8dcff', 1.4, (0, 0, 0))
        geo.light('AREA', (X(u), .5, 2.3), 17, '#d0e0ff', 1.2, (math.radians(70), 0, 0), .4)
    q = G('back wall')                                                         # everything here hangs 3.3 m deep
    zz = lambda y: Z(y, dp)
    q.box(X(56), X(112), dp - .05, dp - .01, zz(172), zz(149), flat('#e0cda0', .8))
    STL = metal('#d8dce4', .3, .1, .2, .5)
    r = random.Random(4)
    for k in range(9):                                                         # tools on their painted shapes; the third is out, with its owner's name
        x, z1 = X(60 + k * 6), zz(152)
        h = r.uniform(.34, .60)
        m = flat('#b02a28', .8) if k == 2 else (STL if k % 3 else paint(('#d8a83a', '#3a78b8', '#c8302e')[k // 3], .4, .1, .2))
        q.box(x - .025, x + .025, dp - .075, dp - .055, z1 - h, z1 - .08, m)
        q.ring(x, 0, z1 - .05, .03, .07, dp - .078, dp - .055, m, 14, .6, 5.7)
        if k % 2:
            q.box(x - .07, x + .07, dp - .08, dp - .055, z1 - h - .02, z1 - h + .09, m)
    q.build()
    card(hand(('ELI', 'HAS IT'), '#f4ecd4', '#2a2430', 200, 130), X(72), zz(165.5), .40, .27, y=dp - .10, rot=-.05, name='card sharp')
    card(tally_pic(), X(170), zz(161.3), 1.20, .855, y=dp - .04, glow=.10, name='card sharp')
    card(hand(('NO', 'SMOKING'), '#fff6e0', '#c8302e', 260, 190, f=BEB, rim='#c8302e'), X(144.5), zz(158.5), .54, .40, y=dp - .04, glow=.08, name='card sharp')
    the_car(K)
    # ---- the smoke
    d0 = D(CAR['y'])
    o = card(smoke_pic(), X(121), Z(163.5, d0 + .5), 1.50, 2.15, y=d0 + .5, glow=.12, flip=True, name='smoke flat')
    o.visible_shadow = False
    # ---- the wheel that has left, and where it has been
    g = G('track noink')
    pts = [(128, 221), (118, 225.5), (104, 227), (88, 224.5), (74, 224.5), (60, 226.5)]
    MUD = flat('#8a7c6c', .95)
    n = 60
    path_ = []
    for i in range(n + 1):
        t = i / n * (len(pts) - 1)
        k = min(int(t), len(pts) - 2)
        w = (1 - math.cos((t - k) * math.pi)) / 2
        path_.append((pts[k][0] + (pts[k + 1][0] - pts[k][0]) * (t - k), pts[k][1] + (pts[k + 1][1] - pts[k][1]) * w))
    for i in range(n):
        if i % 3 != 2:
            (a, b), (c, e) = path_[i], path_[i + 1]
            g.poly([(X(a), D(b + .55), .004), (X(c), D(e + .55), .004), (X(c), D(e - .55), .004), (X(a), D(b - .55), .004)], MUD)
    g.build()
    g = G('runaway wheel')
    x, dw, R1 = X(57), D(226.5), .285
    s0 = len(g.v)
    g.lathe([(R1 * .62, .05), (R1 * .64, .0), (R1 * .78, -.014), (R1 * .94, -.008), (R1, .02), (R1, .17), (R1 * .94, .19), (R1 * .5, .19)], x, dw, R1 + .05, rubber(), 28, 'y')
    g.lathe([(R1 * .64, 0), (R1 * .60, .04), (R1 * .44, .02), (R1 * .36, .045), (R1 * .2, .04), (R1 * .18, -.0), (0, -.005)], x, dw, R1 + .05, paint('#d8583a', .4, .2, .3), 28, 'y')
    for k in range(4):
        a = k * math.pi / 2 + .4
        g.lathe([(.016, 0), (.016, -.012), (0, -.012)], x + .075 * math.cos(a), dw + .035, R1 + .05 + .075 * math.sin(a), flat('#2a2430'), 8, 'y')
    g.turn(.30, x, dw, s0)
    g.build()
    for u, w, a in ((71, .46, 1.), (81, .32, .9), (89, .20, .8)):
        o = card(puff_pic(), X(u), .02 + w * .30, w, w * .62, y=dw + .04, glow=.3, fade=1 - a, name='card noink flat')
        o.visible_shadow = False
    # ---- the partners
    dE, dM = D(224), D(224.5)
    person('eli', X(154), dE, 0, 'cheer', 0, glow=.18)
    card(soot_pic(), X(156.6), Z(190.6, dE), .17, .14, y=dE - .012, name='card noink flat')
    card(soot_pic(), X(161.4), Z(182.6, dE), .15, .09, y=dE - .012, rot=.6, name='card noink flat')
    g = G('the spanner')                                                       # number three from the wall
    hx, hz, ds = X(164.6), Z(196, dE), dE - .03
    q = (math.sin(.16), math.cos(.16))
    RD = paint('#d8382e', .35, .1, .2)
    g.slab([(hx - .030 - .12 * q[0], hz - .20), (hx + .030 - .12 * q[0], hz - .20), (hx + .030 + .60 * q[0], hz + .60), (hx - .030 + .60 * q[0], hz + .60)], ds - .02, ds + .015, RD)
    a0 = math.pi / 2 - .16
    g.ring(hx + .69 * q[0], 0, hz + .69, .055, .125, ds - .03, ds + .02, RD, 20, a0 + .55, a0 + 2 * math.pi - .55)
    g.build()
    g = G('fingers')                                                           # his hand closes in front of it
    for k in range(3):
        g.ball(hx - .005 + .012 * k, ds - .035, hz - .05 + .048 * k, .034, flat('#f4c49a', .8), 10, rz=.027)
    g.build()
    person('mara', X(189), dM, 0, 'stand', 0, flip=True, glow=.18)
    # ---- between them a drum, and on it the evidence
    dd = D(219.5)
    g = G('drum')
    ux = X(172)
    g.lathe([(0, 0), (.24, 0), (.25, .02), (.24, .04), (.24, .24), (.255, .26), (.24, .28), (.24, .50), (.255, .52), (.24, .54), (.24, .72), (.25, .74), (.22, .74), (0, .72)], ux, dd, 0, paint('#3a68a8', .45, .4, .6), 28)
    g.build()
    g = G('jar')
    g.lathe([(0, .0), (.18, .0), (.20, .03), (.20, .38), (.17, .43), (.17, .46)], ux, dd, .74, glass(refl=.10, dirt=.0), 26)
    g.lathe([(.18, .45), (.18, .51), (0, .515)], ux, dd, .74, paint('#d8a83a', .4, .2, .3), 26)
    for k in range(24):                                                        # one more every day
        a, q_ = r.uniform(0, 6.3), r.uniform(0, .15)
        g.rod((ux + q_ * math.cos(a), dd + q_ * math.sin(a), .77 + r.uniform(0, .12)), (ux + q_ * math.cos(a) + r.uniform(-.06, .06), dd + q_ * math.sin(a), .80 + r.uniform(0, .13)), .013, STL, 6)
    g.build()
    card(hand(('SPARE?',), '#fff6dc', '#c8302e', 300, 120), ux, .74 + .27, .42, .17, y=dd - .215, rot=.04, name='card sharp')
    # ---- the ground: oil, a rag, and a hen's idea of a safe distance
    st.splat(K, 131, 222.5, 26, 5, '#2a2430', 1, z=.003)
    st.splat(K, 100, 226, 12, 2.6, '#3a3040', 2, z=.003)
    life.bird(K, 'pigeon', 84, 220.5, 'look', -1, d=D(222))
    # ---- in front, cut off by the edge
    g = G('front tyres')
    dt = D(237)
    for k in range(2):
        g.lathe([(.17, 0), (.29, .02), (.30, .10), (.29, .18), (.17, .20), (.16, .10)], X(204) + .02 * k, dt, k * .2, flat('#2a2830', .8), 26)
    g.build()


def silver_():
    return metal('#c8ccd4', .3, .1, .3, .5)
