"""Over the fryer of the Lucky Spoon hangs a letter from Greyline in a golden frame with its own little lamp, like an old master.
The fryer has signed it, too. Dot has customers and does not look up; the man at the counter does."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from cards.eli_pancakes import BEB, MARK, hand, steam
from kit import shopfit as sf
from kit import street as st
from kit.arch import *
from scn import rig
from scn.all import *

DISTRICT = 'old_quarter'
WIDTH = 260
VIEW = (50., 190., 128., 215.5)
LOOK = dict(exposure=1.0, sat=1.12, contrast=1.1, lift='#120c22', shadow_tint='#3c3a80', light_tint='#ffd070', tint=.12, bloom=.4)
PRINT = dict(warm=.05, vignette=.17)
FX = 104                                                                       # middle of the fryer and of the frame


def light(K):
    rig.sky('#3a4a90', '#4a4a80', '#6a5040', .42)


@art2d.cached
def letter_pic(v=5):
    """thin letterhead, thick promises, and what thirty baskets of chips a day have added"""
    W, H = 760, 640
    im = Image.new('RGBA', (W, H), '#fdfaf0')
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 16), fill='#7a8290')
    art2d.line(d, 'GREYLINE', 'Federo-Regular.ttf', 80, 30, '#3a4458', 460)
    d.line((60, 126, W - 60, 126), fill='#8a92a0', width=3)
    art2d.line(d, 'A GENEROUS', 'AbrilFatface-Regular.ttf', 118, 134, '#1e2434', 690)
    art2d.line(d, 'OFFER', 'AbrilFatface-Regular.ttf', 118, 246, '#1e2434', 690)
    r = random.Random(3)
    y = 400
    d.text((60, y - 18), 'DEAR DOT,', font=art2d.font('Federo-Regular.ttf', 34), fill='#3a4252')
    for k in range(4):
        x = 60
        y += 32
        while x < (W - 90 if k < 3 else 330):
            w = r.randint(26, 90)
            d.rounded_rectangle((x, y, min(x + w, W - 60), y + 9), 4, fill='#8a90a0')
            x += w + 14
    d.line([(470 + 4 * i, 592 + 16 * math.sin(i * .9) - i * .5) for i in range(46)], fill='#2a3a8a', width=5)
    t = Image.new('RGBA', im.size, (0, 0, 0, 0))                               # fat makes paper see-through and gold
    e = ImageDraw.Draw(t)
    for x, y, a in ((640, 380, 54), (690, 450, 24), (96, 560, 40), (150, 606, 20), (690, 200, 26), (60, 300, 18), (400, 600, 22), (556, 474, 15), (240, 130, 13), (610, 70, 32)):
        e.ellipse((x - a, y - a * .92, x + a, y + a * .92), fill=(222, 164, 60, 112), outline=(190, 126, 36, 150), width=4)
    im.alpha_composite(t.filter(ImageFilter.GaussianBlur(1.6)))
    return im


@art2d.cached
def night_pic(v=2):
    """Kettle Street outside, after closing time everywhere else"""
    W, H = 400, 640
    a = np.linspace(0, 1, H)[:, None, None]
    im = Image.fromarray(np.repeat(np.array((28, 46, 122), np.float32) + a * np.array((56, 84, 92), np.float32), W, 1).astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(im)
    d.ellipse((90, 60, 156, 126), fill='#eef4ff')
    d.ellipse((74, 50, 136, 112), fill='#22387c')
    for x, y in ((230, 70), (300, 130), (40, 180), (340, 50), (200, 190)):
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill='#dfe8ff')
    for x, y, w in ((-10, 330, 130), (128, 270, 150), (286, 350, 130)):
        d.rectangle((x, y, x + w, H), fill='#1c2a60')
        for i in range(3):
            for j in range(4):
                d.rectangle((x + 16 + i * w * .3, y + 30 + j * 66, x + 16 + i * w * .3 + 22, y + 66 + j * 66), fill='#ffc860' if (i * 3 + j * 5 + x) % 4 == 0 else '#26367a')
    return im


@art2d.cached
def calendar_pic(v=3):
    """only the Sundays matter"""
    im = Image.new('RGBA', (300, 400), '#fbf4e2')
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 300, 150), fill='#e88a4a')
    d.ellipse((90, 26, 210, 146), fill='#ffe08a')
    d.rectangle((0, 112, 300, 150), fill='#2f7a88')
    art2d.line(d, 'OCTOBER', BEB, 60, 152, '#c8302e', 260)
    for j in range(5):
        for i in range(7):
            x, y = 30 + i * 40, 236 + j * 36
            d.rounded_rectangle((x - 13, y - 11, x + 13, y + 11), 4, fill='#e4d8bc')
            if i == 6:
                d.ellipse((x - 19, y - 17, x + 19, y + 17), outline='#c8302e', width=6)
    return im


@art2d.cached
def pier_pic(v=2):
    """GREETINGS from Lamplight Pier"""
    im = Image.new('RGBA', (360, 240), '#fff8e8')
    d = ImageDraw.Draw(im)
    d.rectangle((12, 12, 348, 228), fill='#6a5ab0')
    d.rectangle((12, 110, 348, 170), fill='#f08a6a')
    d.rectangle((12, 158, 348, 228), fill='#2a5a8a')
    d.ellipse((206, 34, 318, 146), outline='#ffe08a', width=9)
    for k in range(8):
        a = k * math.pi / 4
        d.line((262, 90, 262 + 54 * math.cos(a), 90 + 54 * math.sin(a)), fill='#ffe08a', width=4)
        d.ellipse((262 + 56 * math.cos(a) - 9, 90 + 56 * math.sin(a) - 9, 262 + 56 * math.cos(a) + 9, 90 + 56 * math.sin(a) + 9), fill='#ff6a5a')
    d.rectangle((60, 146, 348, 160), fill='#4a2a3a')
    for x in range(80, 348, 34):
        d.rectangle((x, 158, x + 8, 206), fill='#4a2a3a')
    art2d.line(d, 'THE PIER', 'Pacifico-Regular.ttf', 60, 28, '#fff4d0', 180, x=106)
    return im


def gold_frame(g, x, z, w, h, d, b=.17):
    """carved, gilded, much too good: three steps of moulding, leaves at the corners and in the middles"""
    G1, G2, G3 = metal('#f0b63c', .28, 0., .15, .75), metal('#c8862a', .38, 0., .3, .7), metal('#ffd878', .22, 0., 0., .7)
    for o, i, y, m in ((b, b * .62, -.05, G2), (b * .72, b * .22, -.09, G1), (b * .26, 0, -.05, G3)):
        for p in ((x - w / 2 - o, x + w / 2 + o, z + h / 2 + i, z + h / 2 + o), (x - w / 2 - o, x + w / 2 + o, z - h / 2 - o, z - h / 2 - i),
                  (x - w / 2 - o, x - w / 2 - i, z - h / 2 - i, z + h / 2 + i), (x + w / 2 + i, x + w / 2 + o, z - h / 2 - i, z + h / 2 + i)):
            g.box(p[0], p[1], d + y, d, p[2], p[3], m)
    n = round((w + b) / .10)
    for k in range(n + 1):                                                     # a row of pearls
        for s in (-1, 1):
            g.ball(x - (w + b) / 2 + (w + b) * k / n, d - .10, z + s * (h / 2 + b * .47), .024, G3, 8)
    n = round((h + b) / .10)
    for k in range(1, n):
        for s in (-1, 1):
            g.ball(x + s * (w / 2 + b * .47), d - .10, z - (h + b) / 2 + (h + b) * k / n, .024, G3, 8)
    for sx in (-1, 0, 1):
        for sz in (-1, 0, 1):
            if (sx, sz) == (0, 0):
                continue
            cx, cz, q = x + sx * (w / 2 + b * .6), z + sz * (h / 2 + b * .6), .105 if sx and sz else .08
            for k in range(7):
                a = math.atan2(sz, sx) + (k - 3) * .62
                g.ball(cx + q * math.cos(a), d - .12, cz + q * math.sin(a), q * .42, G1, 8)
            g.ball(cx, d - .15, cz, q * .55, G3, 10)


def fryer(K):
    r = random.Random(11)
    SS, DKS = sf.ss('#c4c9d0', .3), sf.ss('#8a9098', .35)
    xa, xb, da, db, zt = X(FX - 26), X(FX + 26), -.72, -.04, .90
    g = G('fryer')
    g.box(xa, xb, da, db, 0, zt - .16, SS)
    for k in range(2):                                                         # two wells in one steel top
        a = xa + .05 + k * (xb - xa) / 2
        b = a + (xb - xa) / 2 - .10
        g.quadz(a, b, da + .07, db - .16, zt - .09, emit('#e89a20', 1.6, 1.15))
        for p in ((a - .05, b + .05, da, da + .07), (a - .05, b + .05, db - .16, db), (a - .05, a, da + .07, db - .16), (b, b + .05, da + .07, db - .16)):
            g.box(p[0], p[1], p[2], p[3], zt - .16, zt, SS)
    g.box(xa, xb, db - .10, db, zt, zt + .34, DKS)                             # the back of it: thermostats and a rail
    g.tube([(xa + .03, db - .20, zt + .30), (xb - .03, db - .20, zt + .30)], .016, chrome(), 8)
    for k, c in enumerate(('#ff5a3a', '#ffb030', '#58e07a')):
        g.lathe([(.022, 0), (.02, -.02), (0, -.025)], X(FX) - .10 + .10 * k, db - .10, zt + .20, emit(c, 6, 2.6), 10, 'y')
    g.build()
    WIRE = metal('#d8dce4', .3, 0., .1, .5)
    for k, (u, lift, name) in enumerate(((FX - 13, .16, 'basket up'), (FX + 13, -.02, 'basket down'))):
        g = G(name + ' noink')
        x, w, y0, y1, z0, z1 = X(u), .30, da + .10, db - .22, zt + lift - .02, zt + lift + .17
        for j in range(7):
            q = x - w + 2 * w * j / 6
            g.tube([(q, y0, z1), (q, y0 + .02, z0), (q, y1, z0), (q, y1, z1)], .007, WIRE, 4)
        for z in (z0, (z0 + z1) / 2, z1):
            g.tube([(x - w, y0, z), (x + w, y0, z), (x + w, y1, z), (x - w, y1, z), (x - w, y0, z)], .012 if z == z1 else .007, WIRE, 5)
        g.tube([(x, y0, z1), (x + .02, y0 - .12, z1 + .07), (x + .03, y0 - .36, z1 + .11)], .018, WIRE, 7)
        g.tube([(x + .024, y0 - .20, z1 + .085), (x + .03, y0 - .40, z1 + .115)], .032, flat(('#c8302e', '#2a62b0')[k], .5), 9)
        g.build()
        g = G('chips')
        cols = [flat(c, .55) for c in ('#f6c648', '#f0b030', '#ffd870', '#dc9428')]
        for j in range(60 if k == 0 else 34):
            cx, cy = x + r.uniform(-w + .05, w - .05), r.uniform(y0 + .05, y1 - .05)
            top = z0 + .04 + (.24 if k == 0 else .10) * (1 - ((cx - x) / w) ** 2) * r.uniform(.3, 1.2)
            a, t, l = r.uniform(0, 6.28), r.uniform(-.7, .7), r.uniform(.07, .12)
            dx, dy, dz = l * math.cos(a) * math.cos(t), l * math.sin(a) * math.cos(t) * .5, l * math.sin(t)
            g.tube([(cx - dx, cy - dy, top - dz), (cx + dx, cy + dy, top + dz)], .021, cols[j % 4], 4)
        g.build()
    g = G('bubbles noink')
    for j in range(80):
        k = j % 5 == 0
        u = r.uniform(FX - 24, FX - 2) if k else r.uniform(FX + 2, FX + 24)
        g.ball(X(u), r.uniform(da + .09, db - .2), zt - .08, r.uniform(.014, .036), emit('#ffd888', 2., 1.5), 7)
    g.build()
    # the front, with what a front of a fryer looks like by evening
    g = G('drips noink')
    for u, l in ((82, .2), (99, .34), (103.4, .16), (121, .27), (127, .12)):
        g.tube([(X(u), da - .006, zt - .02), (X(u), da - .006, zt - .02 - l)], .012, flat('#d8942a', .2), 6)
    g.build()


def build(K):
    st.floor(K, checker('#2a2630', '#d8cdb8', .42, .25), -20, 300, y0=214)
    W = G('kitchen wall')
    T, GRN = tiles('#efe2b4', .30, .15, '#b8a884', .2, .5, .5, 0.), tiles('#2f8a80', .30, .15, '#1f5a58', .2, .4, .5, 0.)
    wx0, wx1, wz0, wz1 = X(50), X(74), Z(174), Z(136)
    W.holes(X(-20), X(300), 0, 4.2, [(wx0, wx1, wz0, wz1)], 0, .3, T)
    W.box(X(-20), wx0 - .05, -.012, .0, Z(181), Z(177.4), GRN)
    W.box(wx0 - .05, X(300), -.012, .0, Z(181), Z(177.4), GRN)
    W.build()
    # ---- the window: blue night
    g = G('window')
    o = card(night_pic(), (wx0 + wx1) / 2, (wz0 + wz1) / 2, wx1 - wx0, wz1 - wz0, y=.20, name='card noink')
    o.data.materials[0] = backdrop(night_pic(), 1.25)
    FR = paint('#c8302e', .4, .3, .5)
    for p in ((wx0 - .05, wx1 + .05, wz1 - .04, wz1 + .05), (wx0 - .05, wx1 + .05, wz0 - .05, wz0 + .04), (wx1 - .04, wx1 + .05, wz0, wz1), (wx0 - .05, wx0 + .04, wz0, wz1),
              ((wx0 + wx1) / 2 - .02, (wx0 + wx1) / 2 + .02, wz0, wz1), (wx0, wx1, (wz0 + wz1) / 2 - .02, (wz0 + wz1) / 2 + .02)):
        g.box(p[0], p[1], -.03, .12, p[2], p[3], FR)
    g.box(wx0 - .1, wx1 + .08, -.24, .02, wz0 - .10, wz0 - .05, FR)
    g.quad(wx0, wx1, wz0, wz1, .09, glass(refl=.05, dirt=.08))
    for u, c, h in ((57, '#c0281e', .24), (61.5, '#e0b030', .22)):             # the red one and the yellow one
        g.lathe([(0, 0), (.05, 0), (.055, h * .7), (.02, h * .85), (.012, h), (0, h)], X(u), -.13, wz0 - .05, flat(c, .3), 14)
    g.build()
    pottery(q := G('basil'), X(69), -.12, wz0 - .05, .09, 'bush')
    q.build()
    geo.light('AREA', ((wx0 + wx1) / 2, -.06, (wz0 + wz1) / 2), 9, '#5a8aff', .8, (math.radians(-90), 0, 0), 1.2)
    # ---- the frame and its lamp
    zc, fw, fh = Z(154.5), 1.24, 1.04
    g = G('gold frame')
    gold_frame(g, X(FX), zc, fw, fh, -.03)
    BR = brass()
    g.tube([(X(FX), -.03, zc + fh / 2 + .16), (X(FX), -.16, zc + fh / 2 + .30), (X(FX), -.34, zc + fh / 2 + .26)], .018, BR, 8)
    g.tube([(X(FX) - .30, -.36, zc + fh / 2 + .24), (X(FX) + .30, -.36, zc + fh / 2 + .24)], .05, BR, 12)
    g.build()
    card(letter_pic(), X(FX), zc, fw, fh, y=-.055, glow=.22, name='card sharp')
    geo.light('AREA', (X(FX), -.42, zc + fh / 2 + .18), 9, '#ffe2a0', .6, (math.radians(38), 0, 0), .08)
    card(pier_pic(), X(FX) + fw / 2 + .02, zc - fh / 2 + .10, .40, .27, y=-.20, rot=-.12, glow=.1, name='card sharp')
    # ---- what else a kitchen wall collects
    fryer(K)
    sf_x = [(140, 'TWO|EGGS'), (149, 'HASH|X 3'), (158, 'PIE.|PIE.'), (167, 'CHIPS|AGAIN'), (176, 'SOUP|NO SPN')]
    g = G('order rail')
    g.box(X(134), X(200), -.09, -.02, Z(137), Z(134.6), chrome())
    g.build()
    for k, (u, t) in enumerate(sf_x):
        card(hand(tuple(t.split('|')), ('#fffbe8', '#fff0b0', '#ffffff')[k % 3], '#2a3a7a', 180, 230), X(u), Z(142.5), .27, .36, y=-.10, rot=(-.06, .04, -.02, .07, -.04)[k], glow=.06, name='card sharp')
    card(calendar_pic(), X(139), Z(159.5), .40, .54, y=-.02, rot=.02, name='card sharp')
    # a clock like a cup
    g = G('cup clock')
    cx, cz = X(163), Z(159)
    CU = paint('#f8f0e0', .25, 0., .1, coat=.5)
    g.slab([(cx - .25, cz + .23), (cx - .22, cz - .12), (cx - .13, cz - .25), (cx + .13, cz - .25), (cx + .22, cz - .12), (cx + .25, cz + .23)], -.10, -.01, CU)
    g.ring(cx + .27, 0, cz + .02, .07, .13, -.08, -.02, CU, 18, -1.9, 1.7)
    g.slab([(cx - .32, cz - .27), (cx + .32, cz - .27), (cx + .26, cz - .32), (cx - .26, cz - .32)], -.12, -.01, paint('#c8302e', .3, 0., .1))
    g.lathe([(.175, 0), (.175, -.012), (0, -.012)], cx, -.10, cz, flat('#fffaf0', .4), 26, 'y')
    g.ring(cx, 0, cz, .165, .19, -.125, -.10, flat('#c8302e', .4), 26)
    for a, l, w in ((-.9, .10, .014), (2.2, .14, .010)):
        g.tube([(cx, -.13, cz), (cx + l * math.sin(a), -.13, cz + l * math.cos(a))], w, flat('#2a2430'), 5)
    for k in range(3):                                                         # steam of wire
        g.tube([(cx - .12 + .12 * k + .025 * math.sin(i * 1.3), -.05, cz + .25 + .022 * i) for i in range(7)], .010, flat('#c8302e', .4), 5)
    g.build()
    # ---- the shelf next to the fryer: plates, a tin of lard with a flower in it
    g = G('side table')
    SS = sf.ss('#b9bec6', .3)
    g.box(X(132.5), X(230), -.62, -.02, .84, .90, SS)
    g.box(X(132.5), X(230), -.60, -.04, 0, .84, SS)
    for k in range(9):
        g.lathe([(0, 0), (.10, .004), (.15, .022), (.10, .016), (0, .012)], X(164), -.34, .90 + k * .022, flat('#f4f0e8' if k % 3 else '#e8b8b0', .25), 22)
    g.build()
    # ---- Dot and her customer
    dd = -.86
    person('dot', X(141), dd, .0, 'write', 2, glow=.34, tint='#fff8f4')
    person('townb', X(177), -1.35, -.06, 'talk', 0, flip=True, dress=2, glow=.34)
    geo.light('AREA', (X(125), -4.2, 2.4), 46, '#fff0dc', 2.2, (math.radians(66), 0, 0), .8)      # so that one can see who works here
    # ---- the counter in front, cut off by the edge
    g = G('counter')
    da, CT_ = -1.62, .80
    g.box(X(-20), X(300), da, da + .42, CT_ - .066, CT_ - .006, chrome())
    g.box(X(-20), X(300), da + .012, da + .41, CT_ - .006, CT_, flat('#c8403a', .3))
    g.box(X(-20), X(300), da + .03, da + .40, 0, CT_ - .066, paint('#b8262e', .35, .1, .3))
    CH = chrome()
    g.box(X(61), X(68), da + .10, da + .26, CT_, CT_ + .20, CH)                   # napkins
    g.box(X(62), X(67), da + .09, da + .10, CT_ + .03, CT_ + .17, flat('#ffffff', .8))
    for u, c in ((73, '#f4f0e8'), (76.4, '#3a3440')):
        g.lathe([(.035, 0), (.04, .10), (.03, .13), (0, .14)], X(u), da + .18, CT_, flat(c, .3), 12)
    g.lathe([(0, 0), (.10, .005), (.15, .03), (.10, .018), (0, .014)], X(163), da + .2, CT_, flat('#f4f0e8', .25), 24)      # his plate: already empty again
    for k in range(3):
        g.tube([(X(162) + .05 * k - .05, da + .16, CT_ + .03 + .005 * k), (X(162) + .05 * k + .04, da + .19, CT_ + .035 + .01 * k)], .014, flat('#f6c648', .5), 4)
    g.lathe([(.04, 0), (.055, .13), (.047, .13), (.035, .02)], X(154), da + .2, CT_, flat('#f8f4ec', .25), 18)
    g.build()
    # ---- light: two yellow lamps, one seen; nothing over the frame but its own
    g = G('lamp')
    for u in (150,):
        g.tube([(X(u), -.9, Z(100)), (X(u), -.9, Z(121, -.9))], .01, flat('#1c1a20'), 5)
    g.build()
    for u, p in ((80, 48), (125, 50), (170, 54)):
        geo.light('AREA', (X(u), -1.5, 3.5), p, '#ffc860', .9, (math.radians(16), 0, 0))
    geo.light('AREA', (X(FX), -.40, 1.02), 4, '#ffb040', .9, (math.radians(180), 0, 0), .3)
    geo.light('AREA', (X(FX), -.95, 2.05), 13, '#ffe0a0', .9, (math.radians(24), 0, 0), .3)       # over the baskets
    # ---- fat in the air
    for i, (u, dp, w, h, k) in enumerate(((FX - 14, -.45, .44, .55, .15), (FX + 14, -.45, .5, .62, .0))):
        steam(u, 187, dp, w, h, i + 5, glow=.5, fade=k)
