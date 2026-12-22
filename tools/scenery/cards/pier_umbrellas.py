"""IT HAS NOT YET CLOSED FOR RAIN. The carousel in the open, in a downpour at the end of the day, and nobody has gone home: everybody rides under what he has.
Slate-green evening, one golden lamp of a roundabout in it. Birdie laughs on GUSTAV, the best horse; the clerk keeps his briefcase and borrows a child's
umbrella with ears; the jogger holds the evening paper over his head; the wind has turned the shopping lady's umbrella inside out and she keeps riding;
Biscuit has the sleigh and an umbrella of his own.
For those who look twice: OPEN hangs on CLOSED, so that the board says OPEN FOR RAIN; a rubber duck has found the puddle; every horse has its name."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from kit import art2d
from kit import fair as fa
from kit import pier as pr
from kit import skysea as ss
from kit import water as wt
from kit.arch import *
from rooms import bw_carousel as bc
from scn import core, geo, rig
from scn.all import *

DISTRICT, WIDTH, FOOT, MOOD = 'boardwalk', 180, 50., 'night'
VIEW = (0., 180., 0., 112.5)
LOOK = dict(wt.STORM, exposure=1.12, bloom=.6, sat=1.17, contrast=1.13, shadow_tint='#1e4450', light_tint='#ffcf90')
TAU = 2 * math.pi
CX, CY, ZP = 90., 74., .30                                       # middle of the ride, height of its floor
DC = (FOOT - 26.63 * ZP - CY) / 8.652                            # its depth
AMBER, PALE = '#ffc460', '#ffe2a0'


def light(K):
    rig.sky('#5a7c88', '#7f9ca0', '#3a4a50', .62)
    geo.light('AREA', (X(90), DC - .6, 3.6), 260, '#ffc070', 4.2, (0, 0, 0), 2.)                                   # what the roof throws down
    geo.light('AREA', (X(70), -15., 3.4), 620, '#ffdcae', 5., (math.radians(80), 0, math.radians(-6)), 3.)         # soft, from the front: faces and paint
    geo.light('AREA', (X(-70), -7., 4.), 260, '#8fd0dc', 4., (math.radians(70), 0, math.radians(-62)), 4.)         # the wet evening, from the left


@art2d.cached
def weather_png(v=3, k=8):
    """sea and sky, and the lamps of the pier swimming in the rain"""
    W, H = 180 * k, round(112.5 * k)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) / k
    c = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
    ys = [0, 14, 27, 35, 36, 46, 60, 113]
    cs = np.array([c(q) for q in ('#24383f', '#36545c', '#5c8084', '#8cacaa', '#4a6c70', '#38585e', '#2c484e', '#243c42')])
    a = np.stack([np.interp(yy, ys, cs[:, i]) for i in range(3)], -1)
    rn = np.random.default_rng(3)
    n = lambda w, h: np.asarray(Image.fromarray((rn.random((h, w)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255 - .5
    cl = n(9, 9) + .5 * n(20, 16)
    a += (cl * np.where(yy < 35, .15, 0))[..., None]                                          # low cloud
    a += (np.where(yy > 36, 1, 0) * np.clip(n(60, 130), -.2, .5) * .10)[..., None]            # chop
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    e = Image.new('RGB', (W, H))
    d = ImageDraw.Draw(e)
    r = random.Random(8)
    for i in range(34):                                                                       # the big wheel, out of focus, half drowned
        t = TAU * i / 34
        x, y = 171 + 27 * math.cos(t), 24 + 27 * math.sin(t)
        if y < 40:
            q = .85
            d.ellipse([(x - q) * k, (y - q) * k, (x + q) * k, (y + q) * k], fill=('#c89850', '#b87078', '#70a898')[i % 3])
    for i in range(7):
        t = TAU * i / 14
        d.line((171 * k, 24 * k, (171 + 26 * math.cos(t * 2)) * k, (24 + 26 * math.sin(t * 2)) * k), fill='#2c4448', width=4)
    for i in range(15):                                                                       # lamps along the far rail
        x, y, q = -2 + 11 * i + r.uniform(-1, 1), 30.5 + .6 * math.sin(i), .9
        d.ellipse([(x - q) * k, (y - q) * k, (x + q) * k, (y + q) * k], fill='#e0a858')
        d.line((x * k, 37 * k, x * k, 48 * k), fill='#5c5a40', width=6)
    s = lambda q: np.asarray(e.filter(ImageFilter.GaussianBlur(q * k)), np.float32) / 255
    a = np.asarray(im, np.float32) / 255
    for q, w in ((.35, .8), (2., .9), (6., .8)):
        a = 1 - (1 - a) * (1 - np.clip(s(q) * w, 0, 1))
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


FACES = ((13, 38), (42, 47), (72, 42), (105, 42), (138, 42), (160, 56))
UMB = []                                                         # (middle x, line of the tip, radius) of everything the rain drums on


@art2d.cached
def rain_png(tops, v=5, k=8):
    """the rain itself: long strokes from the upper right, short ones far away, and small crowns where it hits cloth"""
    W, H, S = 180 * k, round(112.5 * k), 2
    im = Image.new('RGBA', (W * S, H * S), (214, 234, 232, 0))
    d, r, u = ImageDraw.Draw(im), random.Random(12), k * S
    for i in range(620):
        near = r.random() ** 2.2
        x, y = r.uniform(-6, 200), r.uniform(-12, 112)
        if near > .12 and any(abs(x - .23 * 6 - fx) < 9 and fy - 17 < y < fy + 7 for fx, fy in FACES):
            continue
        L, a = 3. + 11 * near, int(34 + 92 * near * r.uniform(.6, 1))
        d.line((x * u, y * u, (x - .23 * L) * u, (y + L) * u), fill=(216, 236, 234, a), width=max(2, round((.10 + .16 * near) * u)))
    for x, y, q in tops:                                         # drops that jump off the umbrellas
        for i in range(int(20 * q / 14)):
            t = r.uniform(-1, 1)
            px, py = x + q * t * .96, y + (q * .52 + 1) * (1 - math.cos(t * 1.25)) / (1 - math.cos(1.25)) - r.uniform(.2, 1.7)
            z = r.uniform(.13, .30)
            d.ellipse([(px - z) * u, (py - z) * u, (px + z) * u, (py + z) * u], fill=(236, 250, 248, 215))
            if i % 3 == 0:
                d.arc([(px - 1.2) * u, (py - .9) * u, (px + 1.2) * u, (py + 1.5) * u], 200, 340, fill=(236, 250, 248, 170), width=3)
        for sd in (-1, 1):                                       # and run off at the hem
            for i in range(5):
                px, py = x + sd * q * (1 - .22 * i / 4), y + q * .52 + 2.5 + r.uniform(0, 7)
                d.line((px * u, py * u, (px - .2) * u, (py + 1.5) * u), fill=(236, 250, 248, 200), width=4)
    return im.resize((W, H), Image.LANCZOS)


@art2d.cached
def closed_png(v=4):
    im = Image.new('RGBA', (1040, 460), '#23384a')
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((14, 14, 1025, 445), 26, outline='#e8c878', width=9)
    d.text((520, 128), 'CLOSED', font=art2d.fit(d, 'CLOSED', 'BowlbyOne-Regular.ttf', 940, 250), fill='#a9c2c4', anchor='mm')
    d.text((520, 376), 'FOR RAIN', font=art2d.fit(d, 'FOR RAIN', 'BowlbyOne-Regular.ttf', 800, 140), fill='#fff0cc', anchor='mm')
    return im


@art2d.cached
def open_png(v=3):
    im = Image.new('RGBA', (900, 236), '#f8e4b0')
    d, r = ImageDraw.Draw(im), random.Random(2)
    d.rectangle((9, 9, 890, 226), outline='#a8242e', width=11)
    d.text((450, 122), 'OPEN', font=art2d.fit(d, 'OPEN', 'BowlbyOne-Regular.ttf', 700, 215), fill='#c8262e', anchor='mm')
    return im


# ================================================================================================= umbrellas
def turn_in_picture(g, start, x, z, ang):
    """leans everything since `start` over to the side"""
    c, s = math.cos(ang), math.sin(ang)
    for i in range(start, len(g.v)):
        a, b, h = g.v[i]
        g.v[i] = (x + (a - x) * c + (h - z) * s, b, z - (a - x) * s + (h - z) * c)


def umb(g, x, y, d, r=.5, cols=('#c8302e', '#f4e6c8'), n=12, lean=0., out=False, ears=False, shaft=1.15, hook=True):
    """an open umbrella, its tip at screen point (x, y); out = the wind has been at it; ears = for somebody small"""
    n0, xx, z, H = len(g.v), X(x), Z(y, d), r * .56
    m = [paint(c, .35, .02, .10, coat=.5) for c in cols]
    f = lambda t: (1 - math.cos(t * 1.25)) / (1 - math.cos(1.25))
    q = lambda t: math.sin(t * 1.25) / math.sin(1.25)
    k = -1 if out else 1
    P = lambda t, a: (xx + r * q(t) * math.cos(a), d + r * q(t) * math.sin(a), z - k * H * f(t) * (1.15 if out else 1))
    for i in range(n):
        a0, a1 = TAU * i / n + .13, TAU * (i + 1) / n + .13
        am = (a0 + a1) / 2
        w = lambda t: 1 - .07 * t ** 3
        for j in range(5):
            t0, t1 = j / 5, (j + 1) / 5
            for p in ([P(t0, a0), P(t1, a0), P(t1 * w(t1), am), P(t0 * w(t0), am)], [P(t0 * w(t0), am), P(t1 * w(t1), am), P(t1, a1), P(t0, a1)]):
                g.poly(p, m[i % len(m)], True)
        rib = metal('#c8ccd0', .3, 0, 0) if out else flat(shade(cols[0], -.35), .5)
        g.tube([P(t / 5, a0) for t in range(6)], .010 if out else .007, rib, 5)
        if out:                                                  # bent stays
            g.tube([(xx, d, z - .20), P(.55, a0)], .007, rib, 4)
    st_ = metal('#a8acb0', .3, 0, 0)
    g.rod((xx, d, z + .07), (xx, d, z - shaft), .013, st_, 7)
    if hook:
        g.tube([(xx - .05 * (1 - math.cos(a)), d, z - shaft - .05 * math.sin(a)) for a in np.linspace(0, 3.4, 10)], .019, wood('#8a5228'), 7)
    if ears:
        for sd in (-1, 1):
            ex, ez = xx + sd * r * .50, z - H * f(.52) + .05
            g.ball(ex, d - .06, ez + .05, .115, m[0], 14, ry=.05)
            g.ball(ex, d - .105, ez + .05, .062, paint('#f4a8b8', .4, 0, 0), 12, ry=.02)
        yq = P(.70, -math.pi / 2)
        for sd in (-1, 1):                                       # eyes and a nose on the front
            g.ball(xx + sd * .10, yq[1] - .015, yq[2] + .01, .030, flat('#2a1c28', .2), 10)
        g.ball(xx, yq[1] - .03, yq[2] - .045, .030, paint('#f4a8b8', .3, 0, 0), 10)
    if lean:
        turn_in_picture(g, n0, xx, z - shaft, lean)
        x, y = x + 28 * shaft * math.sin(lean), y + 26.6 * shaft * (1 - math.cos(lean))
    UMB.append((round(x, 1), round(y - (r * 14 if out else 0), 1), round(r * 28, 1)))


# ================================================================================================= horses with people
HORSE = {q[0]: q for q in bc.OUTER + bc.INNER if q}


def leg(g, x, y, d, c, boot, stripe=None, k=1.):
    """the leg on our side: the figure stands behind its horse, and this makes a rider of it"""
    m = cloth(c, rough=.8)
    p = lambda a, b, q=0.: (X(x + a * k), d + q, Z(y + b * k, d + q))
    g.tube([p(-1.5, -1.5, .10), p(2.2, 2.0, -.02), p(4.2, 6.5, -.05), p(3.0, 11, -.05), p(1.2, 15.4, -.05)], [.11 * k, .112 * k, .092 * k, .078 * k, .066 * k], m, 12)
    if stripe:
        g.tube([p(.6, .4, -.10), p(3.6, 4.4, -.14), p(3.2, 9.5, -.135), p(1.4, 14.6, -.12)], .017 * k, flat(stripe, .8), 6)
    b = paint(boot, .4, .1, .2)
    g.tube([p(1.2, 14.6, -.05), p(1.3, 17.2, -.05)], .078 * k, b, 10)
    g.tube([p(.2, 17.6, -.05), p(3., 17.9, -.05), p(5.4, 18.1, -.05)], [.070 * k, .072 * k, .050 * k], b, 10)
    gd = fa.gilt(.10)                                            # stirrup
    g.tube([p(1.6, 6, -.15), p(1.9, 14.6, -.16), p(2., 19.4, -.16), p(4., 19.4, -.16), p(2.6, 14.6, -.16)], .012, gd, 5)


def rider(g, who, x, y, deck, s, cid, anim, i=0, pants='#4a6a98', boot='#2a2430', stripe=None, k=1., yaw=.75, rise=17., gallop=1, dy=0., sit=False):
    """horse with its saddle at screen point (x, y) over the line `deck` of the floor, and somebody on it"""
    d = D(deck, ZP)
    z = Z(y, d) - .41 * s
    bc.steed(g, X(x), d, z, s, HORSE[who], 1, yaw, gallop, pole=(-.62, 1.2)) if False else bc.steed(g, X(x), d, z, s, HORSE[who], 1, yaw, gallop, pole=None)
    px = x + 6.4 * s
    bc.pole_to(g, X(px), d + .02, ZP, 4.4)
    dp = d + .13
    if sit:                                                      # side-saddle, in front of it all
        dp = d - .24 * s
        person(cid, X(x - 2.), dp, Z(y + 11.5, dp), anim, i, glow=.34, k=k)
        return d
    person(cid, X(x - 4.5), dp, Z(y + rise * k + dy, dp), anim, i, glow=.34, k=k)
    leg(g, x - 4., y, d - .17 * s, pants, boot, stripe, k)
    return d


def ride(K):
    bc.CX, bc.CY, bc.KD, bc.YC, bc.ZP = CX, CY, .22 * 28 / 8.652, DC, ZP
    bc.R_DECK, bc.R_ROOF, bc.R_DRUM = 103., 107., 30.
    front = DC - 107 / 28 * bc.KD
    bc.Z_EAVE = Z(19, front)
    bc.Z_BOARD, bc.Z_TIP = bc.Z_EAVE + 1.0, bc.Z_EAVE + 2.6
    bc.platform(K, True), bc.drum(K, True), bc.roof(K, True)
    # ---- the board
    d = front - .22
    geo.card(closed_png(), X(53), Z(13.4, d), 54 / 28, 23.6 / 26.63, d, .5, glow=.42, name='closed sharp')
    geo.card(open_png(), X(52.4), Z(11.6, d - .05), 43 / 28, 9.6 / 26.63, d - .05, .5, glow=.55, rot=-.055, name='open sharp')
    g = G('board frame')
    a, b, t, u = X(53 - 27.4), X(53 + 27.4), Z(1.2, d), Z(25.6, d)
    for p, q in (((a, t), (b, t)), ((b, t), (b, u)), ((b, u), (a, u)), ((a, u), (a, t))):
        g.tube([(p[0], d - .01, p[1]), (q[0], d - .01, q[1])], .035, fa.gilt(.2), 8)
    for x in (35, 70):
        g.tube([(X(x), d - .06, Z(1, d)), (X(x), d - .06, Z(6.2 + (x - 35) * .05, d))], .010, flat('#f0e6d0'), 5)
    g.build()


def people(K):
    g = G('back row')
    dd = rider(g, 'PICKLE', 16, 60, 84, 1.12, 'townc', 'victory', 0, '#46699c', '#e8e8ec', yaw=.5)
    umb(g, 10.5, 21., dd + .1, .52, ('#2a2a36', '#34343f'), lean=-.04)
    dd = rider(g, 'LIGHTNING II', 76, 62, 83, 1.12, 'towna', 'carry', 0, '#2f58b8', '#eceef0', '#f0f0f0', yaw=.4)
    # ---- the evening paper, open in the middle like a small roof
    hx, hy, pd = X(73.6), 30.6, dd + .05
    for sd in (-1, 1):
        p0, p1 = (hx, Z(hy - 1.2, pd)), (hx + sd * .46, Z(hy + 3.4, pd))
        bc.pic4(paper(sd), [(min(p0, p1)[0], pd - .30, min(p0, p1)[1] - .02), (max(p0, p1)[0], pd - .30, max(p0, p1)[1] - .02),
                            (max(p0, p1)[0], pd + .30, max(p0, p1)[1] + .02), (min(p0, p1)[0], pd + .30, min(p0, p1)[1] + .02)], .32, 'paper sharp')
    UMB.append((73.6, 29., 12.))
    dd = rider(g, 'DOLORES', 138, 62, 83, 1.10, 'townd', 'sit', 0, sit=True, yaw=.6)
    umb(g, 137.5, 34., dd + .06, .50, ('#d8407c', '#f080a8'), out=True, lean=.10, shaft=.95)
    g.build()
    g = G('front row')
    dd = rider(g, 'MRS. P.', 44, 68, 92, 1.20, 'townb', 'talk', 0, '#74747e', '#1e1c24', yaw=.9)
    umb(g, 38.5, 29.5, dd + .12, .50, ('#f2c234', '#f7d65c'), n=8, ears=True, lean=.03)
    dd = rider(g, 'GUSTAV', 109, 68, 92.5, 1.36, 'birdie', 'laugh', 0, '#2f7cd0', '#8a4a2a', '#f4eedc', k=1.06, yaw=1.0)
    umb(g, 114., 14.5, dd - 1.05, .60, ('#c8262e', '#f8ecd0'), n=14, lean=-.035, shaft=1.76)
    g.build()
    sleigh(K)


@art2d.cached
def paper(sd, v=2):
    im = Image.new('RGBA', (300, 330), '#ece6d4')
    d, r = ImageDraw.Draw(im), random.Random(sd + 4)
    if sd < 0:
        d.text((150, 38), 'COURIER', font=art2d.fit(d, 'COURIER', 'AbrilFatface-Regular.ttf', 270, 80), fill='#2a2830', anchor='mm')
        d.text((150, 108), 'NO RAIN', font=art2d.fit(d, 'NO RAIN', 'BebasNeue-Regular.ttf', 270, 90), fill='#2a2830', anchor='mm')
    else:
        d.rectangle((24, 22, 276, 130), fill='#8a8a92')
    for c in range(3):
        for i in range(9):
            d.line((22 + 90 * c, 170 + 17 * i, 22 + 90 * c + r.uniform(48, 74), 170 + 17 * i), fill='#a09c94', width=7)
    return im


def sleigh(K):
    """a shell on runners for those who cannot hold on"""
    g, d, sh = G('sleigh'), D(93, ZP), -5.
    p = lambda pts: [(X(a + sh if a < 184 else a), Z(b, d)) for a, b in pts]
    teal, gd, red = paint('#2c7a80', .3, .1, .15, coat=.6), fa.gilt(.14), paint('#8a2440', .4, .1, .2, bump=.05)
    top = [(147, 55), (146, 60), (147.5, 66), (151, 71), (157, 74), (165, 74.5), (173, 72), (179, 66), (184, 58)]
    low = [(184, 90), (156, 90), (150, 86), (146.6, 78), (144, 68), (143, 58), (144.5, 54)]
    g.slab(p(top + low)[::-1], d - .06, d, teal)
    g.tube([(q, d - .08, w) for q, w in p([(148.6, 57.6), (149.6, 54.8), (147, 52.4), (143.6, 53.6), (142.8, 58), (143.8, 68), (146.4, 78), (150, 86), (156, 90), (184, 90)])], .040, gd, 8)
    g.tube([(q, d - .08, w) for q, w in p(top)], .034, gd, 8)
    for i in range(7):                                           # the shell
        t = math.pi * (.12 + .76 * i / 6)
        g.tube([(X(162), d - .08, Z(88, d)), (X(162 + 13 * math.cos(t)), d - .10, Z(88 - 11 * math.sin(t), d))], [.02, .05], gd, 7)
    g.box(X(142), X(186), d + .5, d + .56, Z(88, d), Z(58, d), red)                          # the back of the seat, far side
    g.box(X(143), X(186), d, d + .5, Z(80, d) - .1, Z(76, d), red)
    g.build()
    dd = d + .22
    person('biscuit', X(155.5), dd, Z(75.6, dd), 'sit', 0, glow=.34, k=1.12)
    g = G('dogs umbrella')
    umb(g, 152., 36., dd + .15, .47, ('#3a9a92', '#f4e6c8'), n=10, shaft=1.55, hook=False, lean=.05)
    g.build()


# ================================================================================================= the pier in the wet
@art2d.cached
def gleam_png(v=1, k=8):
    """the bulbs of the roof, upside down and long, broken by the seams"""
    W, H = 180 * k, 15 * k
    im = Image.new('L', (W, H), 0)
    d, r = ImageDraw.Draw(im), random.Random(9)
    for i in range(38):
        x = 2 + 4.8 * i + r.uniform(-.7, .7)
        for j in range(7):
            y = r.uniform(-1, 14)
            q = r.uniform(.5, 1.5) * (1 - y / 26)
            d.ellipse([(x - q) * k, (y - .35) * k, (x + q) * k, (y + .55) * k], fill=int(r.uniform(90, 230) * (1 - y / 22)))
    m = np.asarray(im.filter(ImageFilter.GaussianBlur(.28 * k)), np.float32) * .55 + np.asarray(im.filter(ImageFilter.GaussianBlur(1.6 * k)), np.float32) * .8
    out = np.zeros((H, W, 4), np.uint8)
    out[..., :3] = (255, 190, 104)
    out[..., 3] = np.clip(m, 0, 210).astype(np.uint8)
    return Image.fromarray(out)


def ground(K):
    pr.deck(K, -20, 200, y0=50, y1=130, c='#6c6a6c', wet=.95, mirror=False)
    pr.rail(K, -10, 190, y=51)
    c = geo.floor_card(gleam_png(), X(90), D(105.5), 180 / 28, 15 / 8.652, z=.006, name='gleam noink flat')
    c.data.materials[0] = ss.shown(K, gleam_png())
    g = G('rings noink flat')
    c, r = emit('#b8d4d2', .5, .55), random.Random(6)
    spots = [(12, 107), (24, 103), (47, 109), (64, 105), (82, 109.4), (101, 106), (120, 109), (139, 104.6), (156, 108.5), (170, 104), (35, 111), (112, 111), (4, 101), (177, 109)]
    for x, y in spots:
        for q in ([.10, .22, .36], [.07, .17], [.12, .27])[r.randrange(3)]:
            g.tube([(X(x) + q * math.cos(a), D(y) + 1.15 * q * math.sin(a), .012) for a in np.linspace(0, TAU, 25)], .0075, c, 4)
        g.tube([(X(x), D(y), .01), (X(x), D(y), .07 + .05 * r.random())], [.016, .004], c, 5)
    g.build()
    g = G('duck')
    x, d, y_ = X(29), D(107.4), paint('#f6c826', .25, 0, 0, coat=.6)
    g.ball(x, d, .085, .150, y_, 16, rz=.095, ry=.11), g.ball(x - .13, d, .14, .06, y_, 10)
    g.ball(x + .09, d - .01, .225, .088, y_, 14)
    g.tube([(x + .16, d - .02, .215), (x + .235, d - .03, .205)], [.036, .020], paint('#e8702a', .3, 0, 0), 8)
    g.ball(x + .125, d - .085, .25, .016, flat('#1c1420', .1), 8)
    g.build()


def build(K):
    UMB.clear()
    c = geo.card(weather_png(), X(90), Z(56.25, 30.), 180 / 28, 112.5 / 26.63, 30., name='weather noink flat')
    c.data.materials[0] = ss.shown(K, weather_png())
    ground(K), ride(K), people(K)
    f = rain_png(tuple(UMB))
    c = geo.card(f, X(90), Z(56.25, -11.), 180 / 28, 112.5 / 26.63, -11., name='rain noink flat')
    c.data.materials[0] = ss.shown(K, f)
    for x, y in ((40, 14), (90, 20), (140, 14)):
        K.glow(x, y, 34, AMBER, .13)
