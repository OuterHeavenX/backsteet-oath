"""The solid things of the game (rooms.json "props"), modelled once and lit by every room they stand in.

p_<type>(g, x, d, p): x = middle in metres, d = depth of the FRONT foot (the anchor line), p = the entry in rooms.json.
The body goes back from d. Footprints (game/assets/props/props.json) are game rules: models keep to them.
Breakable and liftable types (SHARED) are one neutral picture for all rooms; all others are rendered in place.
"""
import json
import math
import os

from PIL import Image, ImageDraw

from scn import core, geo
from scn.all import *
from . import art2d, arch
from .arch import R, pottery

SHARED = {'crate', 'barrel', 'fish_crate', 'trash_can'}
HIT_HEIGHT = {'crate': 25, 'barrel': 26, 'fish_crate': 18, 'trash_can': 26}     # canvas height decides which blows reach them


def dark():
    return flat('#1c1a20', .8)


# ================================================================================================= street
def p_lamp_post(g, x, d, p, lit=True):
    m = paint('#2f4a44', .4, .4, .45, under='#5a4a3c')
    y = d + .11
    g.lathe([(.12, 0), (.12, .10), (.095, .13), (.095, .42), (.075, .46), (.05, .50), (.045, 1.2), (.06, 1.22), (.06, 1.28), (.042, 1.30), (.036, 2.44), (.07, 2.47), (.07, 2.51), (.03, 2.54)], x, y, 0, m, 14)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        g.tube([(x + .075 * math.cos(a), y + .075 * math.sin(a), 2.52), (x + .13 * math.cos(a), y + .13 * math.sin(a), 2.86)], .009, m, 5)
    g.lathe([(.16, 0), (.17, .02), (.10, .10), (.03, .15), (.018, .20), (0, .21)], x, y, 2.86, m, 4)
    g.lathe([(.068, 0), (.118, .32), (0, .32)], x, y, 2.53, emit('#ffd9a0', 7, 3.4) if lit else flat('#d8d8c8', .2), 4)
    if lit:
        geo.light('POINT', (x, y - .22, 2.62), 150, '#ffcf88', .12)


def p_lamp_sodium(g, x, d, p, lit=True):
    m, y = galv(), d + .1
    g.box(x - .13, x + .13, y - .1, y + .1, 0, .24, concrete('#8a868a', forms=0))
    g.tube([(x, y, .2), (x, y, 2.98), (x + .10, y, 3.16), (x + .30, y - .02, 3.22)], [.045, .036, .034, .03], m, 9)
    g.slab([(x + .22, 3.12), (x + .52, 3.12), (x + .50, 3.24), (x + .26, 3.26)], y - .10, y + .08, paint('#3a4048', .5, .3, .5))
    g.box(x + .27, x + .49, y - .09, y + .07, 3.085, 3.125, emit('#ffb04a', 8, 3.6) if lit else flat('#b8a080'))
    if lit:
        geo.light('POINT', (x + .38, y - .1, 2.98), 170, '#ffa040', .12)


def p_floodlight(g, x, d, p, lit=True):
    m, y = steel(), d + .1
    g.box(x - .13, x + .13, y - .09, y + .09, 0, .12, m)
    for k in range(3):
        a = k * 2.094 + .5
        g.tube([(x, y, .55), (x + .24 * math.cos(a), y + .10 * math.sin(a), .02)], .016, m, 6)
    g.tube([(x, y, 0), (x, y, 3.02)], .03, m, 9)
    g.box(x - .34, x + .34, y - .03, y + .03, 2.98, 3.04, m)
    for sd in (-1, 1):
        a = x + sd * .2
        g.box(a - .11, a + .11, y - .10, y + .05, 3.03, 3.22, paint('#3a4048', .5, .3, .5))
        g.box(a - .09, a + .09, y - .108, y - .10, 3.05, 3.20, emit('#f4f8ff', 10, 4.2) if lit else flat('#c8ccd0', .2))
        g.tube([(a, y, 3.04), (x + sd * .03, y, 2.7)], .008, dark(), 4)
    if lit:
        geo.light('SPOT', (x, y - .25, 3.1), 420, '#eaf2ff', .12, (math.radians(48), 0, 0), spot=105)


def p_neon_post(g, x, d, p, lit=True):
    m, y = paint('#2a2832', .45, .3, .5), d + .1
    g.box(x - .13, x + .13, y - .1, y + .1, 0, .2, m)
    g.tube([(x, y, 0), (x, y, 2.3)], .04, m, 9)
    g.box(x - .36, x + .36, y - .10, y + .06, 2.26, 3.0, m)
    g.box(x - .38, x + .38, y - .12, y - .10, 2.24, 2.27, chrome())
    g.box(x - .38, x + .38, y - .12, y - .10, 2.99, 3.02, chrome())
    text('OPEN', x, 2.77, .21, emit('#ff6ab8', 2.6, 1.35), 'BebasNeue-Regular.ttf', y=y - .115, ext=.003, bev=0, name='t sharp', width=.50)
    text('24H', x, 2.48, .21, emit('#62e6ff', 2.6, 1.25), 'BebasNeue-Regular.ttf', y=y - .115, ext=.003, bev=0, name='t sharp', width=.40)
    for zz, c in ((2.955, '#ff6ab8'), (2.30, '#62e6ff')):
        g.tube([(x - .32, y - .115, zz), (x + .32, y - .115, zz)], .009, emit(c, 6, 2.4), 6)
    geo.light('AREA', (x, y - .35, 2.62), 26, '#c878ff', .7, (math.radians(-90), 0, 0), .6)


def p_bus_stop(g, x, d, p):
    m, y = paint('#2f6a55', .4, .35, .55, under='#6a5a4c'), d + .08
    # the sign: on the left, or on the right where somebody sits on the left ("sign": "right" in rooms.json)
    a = x + 1.30 if p.get('sign') == 'right' else x - .86
    g.tube([(a, y, 0), (a, y, 2.75)], .028, m, 8)
    g.lathe([(.20, -.03), (.20, .03)], a, y, 2.58, chrome(), 22, 'y')
    g.lathe([(0, -.032), (.19, -.032)], a, y, 2.58, flat('#2a5ab0', .35), 22, 'y')
    text('BUS', a, 2.58, .15, flat('#f4efe4'), 'BebasNeue-Regular.ttf', y=y - .038, ext=.002, bev=0, name='t sharp')
    geo.card(art2d.board(('TIMES', '6:15', '7:40', '9:05'), '#e8e4d8', '#28406a', '#1c1420', 100, 150), a, 2.12, .17, .26, y=y - .04, name='card sharp')
    # shelter
    x0, x1 = x - .60, x + 1.02
    yb = d + .60
    for u in (x0, x1):
        for yy in (d + .05, yb):
            g.box(u - .03, u + .03, yy - .03, yy + .03, 0, 2.02, m)
    g.box(x0 - .05, x1 + .05, d, yb + .04, 2.0, 2.13, m)
    g.box(x0 - .03, x1 + .03, d + .02, yb + .02, 2.13, 2.145, galv())
    text('RIVER LINE', (x0 + x1) / 2, 2.066, .085, flat('#f0ead8'), 'BebasNeue-Regular.ttf', y=d - .006, ext=.002, bev=0, name='t sharp')
    g.quad(x0 + .03, x1 - .03, .34, 1.98, yb, glass(refl=.12, dirt=.25))
    for u in (x0, x1):
        g.poly([(u, d + .08, .34), (u, yb, .34), (u, yb, 1.98), (u, d + .08, 1.98)], glass(refl=.1, dirt=.25))
    g.box(x0, x1, yb - .015, yb + .015, .30, .34, m)
    geo.card(art2d.poster('canal'), x1 - .42, 1.32, .54, .80, y=yb - .02, glow=.35, name='card sharp')
    g.box(x1 - .71, x1 - .13, yb - .015, yb + .01, .9, 1.74, chrome())
    w = wood('#a8703e')
    for k in range(3):
        g.box(x0 + .06, x1 - .06, d + .18 + k * .10, d + .26 + k * .10, .43, .46, w)
    for u in (x0 + .16, x1 - .16):
        g.box(u - .02, u + .02, d + .2, d + .44, 0, .43, m)
    geo.light('AREA', ((x0 + x1) / 2, d + .3, 1.97), 14, '#ffe8c0', 1.2, (0, 0, 0), .2)


def p_newsbox(g, x, d, p):
    m = paint('#b8302c', .35, .35, .5, under='#7a6a60')
    for a in (-.15, .15):
        for b in (.05, .34):
            g.box(x + a - .02, x + a + .02, d + b - .02, d + b + .02, 0, .16, dark())
    g.box(x - .20, x + .20, d, d + .40, .14, .82, m)
    g.prism([(d - .02, .82), (d + .42, .82), (d + .42, .92), (d + .14, .92)], x - .215, x + .215, paint('#8a2024', .4, .3, .5))
    g.box(x - .15, x + .15, d - .012, d, .40, .76, chrome())
    geo.card(art2d.newspaper('RATS TAKE THE TOWN'), x, .58, .25, .31, y=d - .02, glow=.1, name='card sharp')
    g.box(x - .16, x + .16, d - .035, d - .015, .37, .40, chrome())
    text('25c', x + .1, .28, .1, flat('#ffe9a0'), 'BebasNeue-Regular.ttf', y=d - .004, ext=.002, bev=0, name='t sharp')
    text('POST', x - .07, .28, .1, flat('#f4efe4'), 'BebasNeue-Regular.ttf', y=d - .004, ext=.002, bev=0, name='t sharp')
    g.box(x + .06, x + .16, d - .03, d + .02, .82, .90, steel())


def p_hydrant(g, x, d, p):
    m, y = paint('#c8322a', .35, .4, .45, under='#8a8078'), d + .15
    g.lathe([(.15, 0), (.15, .06), (.10, .09), (.10, .42), (.12, .44), (.12, .48), (.115, .50), (.09, .60), (.045, .66), (.04, .72), (0, .73)], x, y, 0, m, 16)
    for sd in (-1, 1):
        g.lathe([(.055, 0), (.055, sd * .07), (.07, sd * .07), (.07, sd * .11), (.03, sd * .13), (.03, sd * .16), (0, sd * .16)], x + sd * .09, y, .36, m, 10, 'x')
    g.lathe([(.07, 0), (.07, -.05), (.085, -.05), (.085, -.09), (.035, -.10), (.035, -.13), (0, -.13)], x, y - .08, .33, m, 12, 'y')
    g.tube([(x + .06, y - .13, .30), (x + .13, y - .12, .22), (x + .17, y - .06, .27)], .006, steel(), 4)


def p_trash_can(g, x, d, p):
    m, y = metal('#8c949a', .42, .12, .4), d + .26
    g.lathe([(0, .02), (.19, .02), (.20, 0), (.225, .3), (.245, .60), (.255, .62), (.235, .62), (.21, .1), (0, .1)], x, y, 0, m, 24)
    for z in (.14, .33, .50):
        r = .20 + .045 * z / .6
        g.lathe([(r + .002, z - .018), (r + .014, z), (r + .002, z + .018)], x, y, 0, m, 24)
    g.lathe([(.268, .60), (.272, .64), (.24, .67), (.12, .715), (0, .725)], x, y, 0, m, 24)
    g.tube([(x - .06, y, .71), (x - .055, y, .765), (x + .055, y, .765), (x + .06, y, .71)], .012, dark(), 6)
    for sd in (-1, 1):
        g.tube([(x + sd * .235, y - .04, .50), (x + sd * .285, y - .04, .49), (x + sd * .285, y - .04, .42), (x + sd * .225, y - .04, .40)], .010, dark(), 5)


def p_mailbox(g, x, d, p):
    m = paint('#2a6a52', .35, .35, .5, under='#7a6a58')
    y0, y1, w = d + .02, d + .48, .28
    for a in (-.2, .2):
        for b in (.04, .4):
            g.box(x + a - .035, x + a + .035, y0 + b, y0 + b + .05, 0, .18, m)
    n, pts = 12, []
    for k in range(n + 1):
        t = math.pi * k / n
        pts.append((x - w * math.cos(math.pi - t) * 1., .72 + w * .92 * math.sin(t)))
    g.slab([(x - w, .15), (x + w, .15)] + [(x + w * math.cos(math.pi * k / n), .70 + w * .95 * math.sin(math.pi * k / n)) for k in range(n + 1)], y0, y1, m, True)
    g.box(x - .19, x + .19, y0 - .02, y0, .70, .77, flat('#101418', .5))
    g.box(x - .21, x + .21, y0 - .045, y0 - .015, .765, .79, m)
    geo.card(art2d.label('MAIL', '#f0ead8', '#28406a'), x, .47, .30, .15, y=y0 - .008, name='card sharp')
    g.box(x - w, x + w, y0 - .01, y1 + .01, .13, .17, dark())


def p_bench(g, x, d, p):
    m, I = wood('#a8703e'), paint('#2c3438', .45, .4, .5)
    for a in (-.52, .52):
        g.box(x + a - .03, x + a + .03, d + .02, d + .08, 0, .43, I)
        g.box(x + a - .03, x + a + .03, d + .44, d + .50, 0, .43, I)
        g.box(x + a - .03, x + a + .03, d + .02, d + .50, .39, .43, I)
        g.tube([(x + a, d + .47, .42), (x + a, d + .56, .84)], .028, I, 6)
        g.tube([(x + a, d + .06, .42), (x + a, d + .05, .62), (x + a, d + .48, .64)], .02, I, 6)
        g.box(x + a - .06, x + a + .06, d, d + .12, 0, .03, I)
    for k in range(4):
        g.box(x - .68, x + .68, d + .02 + k * .12, d + .12 + k * .12, .43, .465, m)
    for k in range(3):
        g.box(x - .68, x + .68, d + .49 + k * .025, d + .515 + k * .025, .53 + k * .12, .62 + k * .12, m)


def _crate(g, x, d, w, h, dp, z=0., tone='#c08a50', stamp=None, diag=1):
    m, e = wood(tone, tone=.25), wood('#d8a868', tone=.2)
    x0, x1, n = x - w / 2, x + w / 2, 4
    for k in range(n):
        a = z + .02 + (h - .04) * k / n
        g.box(x0 + .015, x1 - .015, d + .015, d + .03, a + .006, a + (h - .04) / n - .006, m)
    g.box(x0 + .02, x1 - .02, d + .03, d + dp - .02, z, z + h - .02, m)
    t = .085
    for a, b, c, f in ((x0, x0 + t, z, z + h), (x1 - t, x1, z, z + h), (x0 + t, x1 - t, z, z + t), (x0 + t, x1 - t, z + h - t, z + h)):
        g.box(a, b, d, d + .03, c, f, e)
    a, b = (x0 + t, x1 - t) if diag > 0 else (x1 - t, x0 + t)
    s_ = .055 * diag
    g.slab([(a, z + t), (a + s_ * 1.4, z + t), (b, z + h - t - .05), (b, z + h - t), (b - s_ * 1.4, z + h - t), (a, z + t + .05)] if diag > 0 else
           [(a, z + t), (a, z + t + .05), (b - s_ * 1.4, z + h - t), (b, z + h - t), (b, z + h - t - .05), (a + s_ * 1.4, z + t)][::-1][::-1], d + .002, d + .03, e)
    k, q = 5, dp / 5
    for i in range(k):                                                      # lid boards
        g.box(x0, x1, d + q * i + .005, d + q * (i + 1) - .005, z + h - .02, z + h, e if i in (0, k - 1) else m)
    for u in (x0 + .04, x1 - .04):
        for zz in (z + .04, z + h - .04):
            g.lathe([(.012, 0), (.008, -.008), (0, -.009)], u, d, zz, iron(), 7, 'y')
    if stamp:
        text(stamp, x - .04, z + h * .36, .085, flat('#7a3a28'), 'StardosStencil-Bold.ttf', y=d + .012, ext=.001, bev=0, name='t sharp')


def p_crate(g, x, d, p):
    _crate(g, x, d, .78, .665, .78, stamp='FRAGILE')


def p_crate_stack(g, x, d, p):
    _crate(g, x - .395, d, .77, .70, .78, tone='#b8824a')
    _crate(g, x + .39, d + .02, .77, .70, .78, tone='#a87440', diag=-1, stamp='G.C.')
    _crate(g, x - .02, d + .06, .76, .70, .70, .70, stamp='FRAGILE')


def p_dumpster(g, x, d, p):
    m, lid = paint('#2f6a50', .5, .45, .85, under='#7a4a30'), paint('#23503f', .5, .4, .8, under='#6a4030')
    w, dp = .80, 1.02
    g.slab([(x - w + .06, .16), (x + w - .06, .16), (x + w, .98), (x - w, .98)], d + .02, d + dp, m)
    for k in range(6):
        a = x - w + .16 + k * (2 * w - .32) / 5
        g.box(a - .025, a + .025, d - .01, d + .03, .22, .92, m)
    g.box(x - w - .03, x + w + .03, d - .02, d + .04, .95, 1.01, m)
    for sd in (-1, 1):
        a, b = sorted((x + sd * .02, x + sd * (w + .03)))
        tilt = .0 if sd < 0 else .10
        g.poly([(a, d - .04, 1.02), (b, d - .04, 1.02), (b, d + dp, 1.12 + tilt), (a, d + dp, 1.12 + tilt)], lid)
        for q in (.2, .5, .8):                                              # ribs across the lid
            u = a + (b - a) * q
            g.poly([(u - .02, d - .03, 1.035), (u + .02, d - .03, 1.035), (u + .02, d + dp - .04, 1.135 + tilt), (u - .02, d + dp - .04, 1.135 + tilt)], m)
        g.poly([(a, d - .04, 1.02), (b, d - .04, 1.02), (b, d - .04, .97), (a, d - .04, .97)], lid)
        g.box((a + b) / 2 - .14, (a + b) / 2 + .14, d - .07, d - .03, 1.0, 1.03, dark())
        g.box(x + sd * (w + .02) - .05, x + sd * (w + .02) + .05, d + .25, d + .75, .62, .74, m)
    for a in (-.62, .62):
        for b in (.18, .85):
            g.lathe([(.075, -.03), (.085, 0), (.075, .03)], x + a, d + b, .085, dark(), 12, 'x')
            g.lathe([(0, -.035), (.075, -.03)], x + a, d + b, .085, steel(), 12, 'x')
    geo.card(art2d.label('CITY SANITATION', '#e8e0cc', '#3a3440', w=360), x, .64, .60, .15, y=d - .015, fade=.22, name='card sharp')
    r = R()
    for k in range(4):                                                      # rubbish pushing up the right lid
        g.ball(x + .25 + r.uniform(-.1, .4), d + .12 + .1 * k, 1.03, .12, flat(r.choice(['#2a2430', '#1c2628', '#d8ccb0']), .4), 9)


def p_traffic_cone(g, x, d, p):
    o, w, y = paint('#e8622a', .45, .1, .4), flat('#f0ece4', .5), d + .2
    g.box(x - .22, x + .22, d, d + .40, 0, .035, dark())
    prof = [(.15, .035), (.12, .18), (.105, .25), (.08, .36), (.068, .42), (.035, .57), (0, .58)]
    for (r0, z0), (r1, z1), m in ((prof[0], prof[1], o), (prof[1], prof[2], w), (prof[2], prof[3], o), (prof[3], prof[4], w), (prof[4], prof[5], o), (prof[5], prof[6], o)):
        g.lathe([(r0, z0), (r1, z1)], x, y, 0, m, 18)


def p_barrier(g, x, d, p):
    I = steel()
    for a in (-.55, .55):
        g.slab([(x + a - .12, 0), (x + a + .12, 0), (x + a + .03, .10), (x + a + .03, .92), (x + a - .03, .92), (x + a - .03, .10)], d + .15, d + .20, I)
        g.box(x + a - .03, x + a + .03, d, d + .38, 0, .05, I)
    for z in (.32, .66):
        n, w = 9, 1.50 / 9
        for k in range(n):
            a = x - .75 + k * w
            s_ = .06
            g.slab([(max(a - s_, x - .75) if k else a, z), (min(a + w - s_, x + .75), z), (min(a + w + s_, x + .75) if k < n - 1 else a + w, z + .19), (a + s_ if k else a, z + .19)], d + .11, d + .15, paint('#d8402a' if k % 2 == 0 else '#efe8dc', .45, .25, .4))
    g.lathe([(.05, 0), (.06, .02), (.06, .08), (.03, .12), (0, .13)], x - .58, d + .13, .86, emit('#ffb040', 6, 3.2), 12)
    geo.light('POINT', (x - .58, d - .05, .96), 14, '#ffa030', .05)


def _wheel(g, x, y, r=.30, w=.18, hub=None):
    g.lathe([(r * .7, -w / 2), (r * .97, -w / 2), (r, -w * .3), (r, w * .3), (r * .97, w / 2), (r * .7, w / 2)], x, y, r, dark(), 22, 'y')
    h = hub or chrome()
    g.lathe([(0, -w * .40), (r * .28, -w * .44), (r * .55, -w * .30), (r * .70, -w * .48)], x, y, r, h, 22, 'y')


def car(g, x, d, c='#2f55a0', L=3.35, W=1.62, blocks=False, flip=1, lit=False, kind='sedan'):
    """boxy 1980s car seen from the side; front to the right (flip=-1: to the left); d = depth of the near wheels"""
    m = paint(c, .22, .12 if not blocks else .8, .4 if not blocks else .9, under='#7a4a30' if blocks else '#8a8a90', coat=.6 if not blocks else 0.)
    f = lambda a: x + flip * a
    h = L / 2
    zb = .24 if not blocks else .27
    y0, y1 = d + .02, d + W
    prof = [(-h, zb + .12), (-h, .72), (-h * .97, .80), (-h * .58, .86), (h * .42, .86), (h * .95, .76), (h, .68), (h, zb + .12), (h * .96, zb), (-h * .96, zb)]
    if kind == 'wagon':
        prof[2:4] = [(-h * .98, .86), (-h * .9, .86)]
    if kind == 'van':
        prof = [(-h, zb), (-h, 1.72), (-h * .97, 1.78), (h * .50, 1.78), (h * .72, 1.12), (h * .98, 1.0), (h, .9), (h, zb)]
    pts = [(f(a), z) for a, z in prof]
    pts = pts[::-1] if flip > 0 else pts
    arches = [(-h * .60, .33), (h * .60, .33)]
    g.slab(pts, y0, y1, m, False)
    if kind != 'van':
        top = [(-h * .50, .86), (-h * .30, 1.26), (h * .10, 1.26), (h * .40, .86)] if kind == 'sedan' else [(-h * .92, .86), (-h * .84, 1.27), (h * .10, 1.27), (h * .40, .86)]
        tp = [(f(a), z) for a, z in top]
        g.slab(tp[::-1] if flip > 0 else tp, y0 + .10, y1 - .10, m, False)
        gl = flat('#23303c', .06, .9)
        a0, a1 = top[0][0], top[3][0]
        for (p0, p1, q0, q1) in (((a0 + .16, .89), (-.10, .89), (top[1][0] + .05, 1.21), (-.10, 1.21)), ((-.02, .89), (a1 - .16, .89), (-.02, 1.21), (h * .10 - .05, 1.21))):
            q = [(f(p0[0]), p0[1]), (f(p1[0]), p1[1]), (f(q1[0]), q1[1]), (f(q0[0]), q0[1])]
            q = q if flip > 0 else q[::-1]
            g.poly([(a, y0 + .09, z) for a, z in q], gl)
        # windscreen, rear window seen from above
        for i, j in ((0, 1), (3, 2)):
            (xa, za), (xb, zb_) = top[i], top[j]
            k = .12
            xa2, za2, xb2, zb2 = xa + (xb - xa) * k, za + (zb_ - za) * k, xb - (xb - xa) * k, zb_ - (zb_ - za) * k
            n_ = -.012 if i == 0 else .012
            q = [(f(xa2 + n_), y0 + .2, za2 + .012), (f(xa2 + n_), y1 - .2, za2 + .012), (f(xb2 + n_), y1 - .2, zb2 + .012), (f(xb2 + n_), y0 + .2, zb2 + .012)]
            g.poly(q, gl)
    else:
        gl = flat('#23303c', .06, .9)
        for a, b in ((h * .30, h * .60),):
            q = [(f(a), 1.14), (f(b + .1), 1.14), (f(b - .08), 1.62), (f(a), 1.62)]
            g.poly([(u, y0 - .006, z) for u, z in (q if flip > 0 else q[::-1])], gl)
    g.box(f(-h - .05), f(h + .05), y0 - .02, y1 + .02, .40, .47, chrome() if not blocks else metal('#8a7a68', .6, .8, .8))
    g.box(f(-.06), f(-.05), y0 - .003, y0, .32, .84, dark())
    g.box(f(.02), f(.16), y0 - .02, y0, .70, .73, chrome())
    g.box(f(-h * .5), f(-h * .5 + .14), y0 - .02, y0, .70, .73, chrome())
    for yy in (y0 + .16, y1 - .30):
        g.box(f(h - .02), f(h + .02), yy, yy + .22, .56, .70, emit('#ffe8b0', 8, 3) if lit else flat('#e8e4d0', .1, .8))
        g.box(f(-h - .02), f(-h + .02), yy, yy + .22, .60, .72, emit('#ff3020', 4, 2) if lit else flat('#a82028', .2))
    for a, _ in arches:
        n_ = 20
        rr, zc = (.34, .40) if blocks else (.36, .33)
        arc = [(f(a) + rr * math.cos(math.pi * 2 * k / 40), zc + rr * math.sin(math.pi * 2 * k / 40)) for k in range(41)]
        arc = [(u, max(z, zb)) for u, z in arc[:-1]]
        g.poly([(u, y0 - .006, z) for u, z in arc], flat('#16121a'))
        if blocks:
            g.box(f(a) - .20, f(a) + .20, y0 + .0, y0 + .30, 0, .27, concrete('#9a9490', forms=0))
            for q in (-.09, .09):
                g.box(f(a) + q - .05, f(a) + q + .05, y0 - .006, y0 + .01, .07, .19, dark())
            g.box(f(a) - .20, f(a) + .20, y1 - .30, y1 - .04, 0, .26, concrete('#9a9490', forms=0))
        else:
            _wheel(g, f(a), y0 + .05, .30)
            _wheel(g, f(a), y1 - .1, .30)


def p_car_parked(g, x, d, p):
    car(g, x, d, p.get('color', '#2f55a0'))


@art2d.cached
def _score(v=1):
    """chalk on two doors: the number big, the name beside it"""
    im = Image.new('L', (528, 144), 0)
    d = ImageDraw.Draw(im)
    for x, who, n in ((8, 'KIDS', '21'), (288, 'DUKE', '4')):
        d.text((x, 40), who, font=art2d.font('PermanentMarker-Regular.ttf', 60), fill=245)
        d.text((x + (146 if n == '21' else 164), -26), n, font=art2d.font('PermanentMarker-Regular.ttf', 136), fill=255)
    im = art2d._rough(im, 'score', 3, 14, 100)
    out = Image.new('RGBA', im.size, '#f6f0e4')
    out.putalpha(im)
    return out


def _grandstand(g, x, d):
    """the wreck when the children have it: the score in chalk on its doors, a cushion on the roof and one on the boot, a pennant"""
    geo.card(_score(), x + .02, .652, 1.30, .355, y=d + .004, glow=.12, name='card sharp')
    for cx, cy, z, w, l, m in ((x + .16, d + .62, 1.262, .60, .66, cloth('#c23c38', '#f2e6cc', .13)), (x + 1.16, d + .40, .862, .50, .46, cloth('#3a6aa8', '#dfe6ee', .11))):
        g.sheet(lambda u, v: (cx + (u - .5) * w, cy + (v - .5) * l, z + .125 * ((1 - (2 * u - 1) ** 4) * (1 - (2 * v - 1) ** 4)) ** .5), 14, 14, m)
    g.tube([(x - .10, d + 1.30, 1.2), (x - .15, d + 1.30, 2.10)], .013, wood('#a87a4a'), 6)
    g.poly([(x - .15, d + 1.29, 2.09), (x - .66, d + 1.24, 1.91), (x - .13, d + 1.29, 1.77)], cloth('#e0b23a'))


def p_car_wreck(g, x, d, p):
    car(g, x, d, '#9a6a44', blocks=True, flip=-1 if p.get('stand') else 1)
    if p.get('stand'):
        _grandstand(g, x, d)
    r = R()
    for a, b, c in ((-.62, .98, .12), (.34, 1.02, .10)) if not p.get('stand') else ((.52, .98, .12), (-.40, 1.02, .10)):
        for k in range(7):
            t = k * .9
            g.poly([(x + a, d + .105, b), (x + a + c * 2 * math.cos(t), d + .105, b + c * math.sin(t)), (x + a + c * 1.6 * math.cos(t + .06), d + .105, b + c * math.sin(t + .06))], flat('#c8d4d8', .3))
    pottery(g, x + 1.25, d + .9, .84, .1, 'bush')


def p_phone_booth(g, x, d, p):
    m = paint('#b8302c', .35, .35, .5, under='#7a6a60')
    w, dp, h = .38, .82, 2.15
    for a in (-w, w):
        for b in (0, dp - .06):
            g.box(x + a - .035, x + a + .035, d + b, d + b + .06, 0, h, m)
    g.box(x - w - .05, x + w + .05, d - .03, d + dp + .03, h, h + .20, m)
    g.box(x - w - .02, x + w + .02, d, d + dp, h + .20, h + .24, m)
    g.box(x - w + .05, x + w - .05, d - .04, d - .03, h + .03, h + .17, emit('#fff0d0', 3, 2.2))
    text('PHONE', x, h + .10, .12, flat('#2a2030'), 'BebasNeue-Regular.ttf', y=d - .045, ext=.001, bev=0, name='t sharp')
    g.box(x - w, x + w, d - .006, d + .05, 0, .42, m)
    g.box(x - w + .07, x + w - .07, d - .016, d - .006, .07, .36, m)
    g.box(x - w, x + w, d + dp - .05, d + dp, 0, .9, m)
    for k in range(7):
        z = .42 + k * (h - .42) / 6
        g.box(x - w, x + w, d + .01, d + .04, z - .015, z + .015, m)
    g.box(x - .012, x + .012, d + .01, d + .04, .42, h, m)
    g.quad(x - w, x + w, .42, h, d + .025, glass(refl=.10, dirt=.04))
    for a in (-w, w):
        g.poly([(x + a, d + .05, .42), (x + a, d + dp - .05, .42), (x + a, d + dp - .05, h), (x + a, d + .05, h)], glass(refl=.1, dirt=.25))
    g.box(x - w, x + w, d + dp - .06, d + dp - .04, .9, h, roomwall('#c8c8b0', '#ffe0a8', 1.0, .4, h))
    g.box(x - .13, x + .13, d + dp - .24, d + dp - .06, 1.08, 1.62, paint('#22222a', .35, .2, .3))
    g.tube([(x - .19, d + dp - .22, 1.2), (x - .20, d + dp - .25, 1.36), (x - .19, d + dp - .22, 1.52)], .028, dark(), 7)
    g.box(x - .3, x + .3, d + dp - .3, d + dp - .06, .95, .98, steel())
    geo.light('POINT', (x, d + .4, h - .15), 45, '#ffe6b8', .08)


def p_planter(g, x, d, p):
    c = stone('#a89a90', blocks=(.4, .3))
    g.box(x - .43, x + .43, d, d + .55, 0, .46, c)
    g.box(x - .46, x + .46, d - .03, d + .58, .42, .50, c)
    g.box(x - .38, x + .38, d + .05, d + .50, .48, .505, flat('#3a2a24', .95))
    g.leaves(x, d + .26, .48, .40, .50, leaf(), 150, .13)
    r = R()
    fl = [flat(q) for q in ('#e85a6a', '#f0a8c0', '#f0c040')]
    for _ in range(16):
        g.ball(x + r.uniform(-.38, .38), d + r.uniform(.02, .4), .56 + r.uniform(0, .34), .032, r.choice(fl), 7)


def p_market_stall(g, x, d, p, c1, c2, sign, goods):
    if core.K.asleep:
        return _stall_asleep(g, x, d, c1, c2, sign)
    w, W_ = 1.36, wood('#8a6040')
    for k in range(6):
        g.box(x - w + .02, x + w - .02, d, d + .03, .02 + k * .135, .145 + k * .135, W_)
    g.box(x - w + .02, x + w - .02, d + .03, d + 1.1, 0, .82, W_)
    g.prism([(d - .04, .80), (d + 1.12, 1.02), (d + 1.12, 1.06), (d - .04, .86)][::-1][::-1], x - w - .02, x + w + .02, wood('#a87a4c'))
    for a in (-w + .05, w - .05):
        for b, h in ((.05, 1.9), (1.05, 2.1)):
            g.box(x + a - .035, x + a + .035, d + b, d + b + .07, 0, h, W_)
    n = 13
    q = (2 * w + .16) / n
    for i in range(n):
        m = cloth(c1 if i % 2 == 0 else c2)
        a, b = x - w - .08 + i * q, x - w - .08 + (i + 1) * q
        g.poly([(a, d - .14, 1.86), (b, d - .14, 1.86), (b, d + 1.16, 2.16), (a, d + 1.16, 2.16)], m)
        k = 5
        g.poly([(a, d - .145, 1.86)] + [(a + q * j / k, d - .145, 1.86 - .20 * (.6 + .4 * math.sin(math.pi * j / k))) for j in range(k + 1)] + [(b, d - .145, 1.86)], m)
    goods(g, x, d, w)
    g.box(x - .34, x + .34, d - .03, d, .30, .62, flat('#22222a', .8))
    text(sign, x, .46, .17, flat('#f0ead8'), 'PermanentMarker-Regular.ttf', y=d - .034, ext=.001, bev=0, name='t sharp', width=.52)
    for a in (-.6, .6):
        g.tube([(x + a, d + .4, 2.0), (x + a, d + .4, 1.72)], .007, dark(), 4)
        g.ball(x + a, d + .4, 1.68, .045, emit('#ffd090', 20, 4.5), 10)
        geo.light('POINT', (x + a, d + .3, 1.6), 42, '#ffc078', .06)



def _stall_asleep(g, x, d, c1, c2, sign):
    """the same stall at night: the striped roof is let down over the goods and roped to the counter"""
    w, W_ = 1.36, wood('#8a6040')
    for k in range(6):
        g.box(x - w + .02, x + w - .02, d, d + .03, .02 + k * .135, .145 + k * .135, W_)
    g.box(x - w + .02, x + w - .02, d + .03, d + 1.1, 0, .82, W_)
    for a in (-w + .05, w - .05):
        for b, h in ((.05, 1.9), (1.05, 2.1)):
            g.box(x + a - .035, x + a + .035, d + b, d + b + .07, 0, h, W_)
    n, hump = 13, lambda s: .12 * math.sin(s * 8 + x) + .07 * math.sin(s * 19)
    q = (2 * w + .10) / n
    for i in range(n):
        m = cloth(c1 if i % 2 == 0 else c2)
        g.sheet(lambda s, t, i=i: (x - w - .05 + (i + s) * q, d - .05 + 1.16 * max(0., (t - .4) / .6), .58 + (.42 + hump((i + s) / n)) * min(1., t / .4) + .16 * max(0., (t - .4) / .6)), 3, 8, m)
    for i in range(5):
        a = x - w + .2 + (2 * w - .4) * i / 4
        g.tube([(a, d + .9, 1.24), (a, d + .3, 1.17), (a, d - .07, .98), (a, d - .075, .60), (a, d - .03, .16)], .012, wood('#c8a868'), 4)
    g.box(x - .34, x + .34, d - .03, d, .26, .54, flat('#22222a', .8))
    text(sign, x, .40, .15, flat('#f0ead8'), 'PermanentMarker-Regular.ttf', y=d - .034, ext=.001, bev=0, name='t sharp', width=.52)


def _fruit(g, x, d, w):
    r = R()
    sorts = ['#e8452a', '#f0a030', '#f0d040', '#6ab04a', '#c82a3a', '#8a4a9a', '#e87a30']
    n = 6
    for i in range(n):
        a = x - w + .06 + i * (2 * w - .12) / n
        q = (2 * w - .12) / n - .04
        g.box(a, a + q, d + .02, d + 1.04, .84, .86, wood('#c89a5c'))
        for u in (a, a + q - .02):
            g.prism([(d + .0, .84), (d + 1.06, 1.04), (d + 1.06, 1.16), (d + .0, .96)], u, u + .02, wood('#c89a5c'))
        g.box(a, a + q, d - .02, d + .0, .84, .96, wood('#c89a5c'))
        m = flat(sorts[(i * 3) % len(sorts)], .35)
        for b in range(8):
            for c in range(3):
                g.ball(a + q * (c + .5) / 3 + r.uniform(-.02, .02), d + .08 + b * .125, .93 + b * .0235 + r.uniform(-.01, .02), .066, m, 9)


def _fish(g, x, d, w):
    r = R()
    ice = flat('#dcecf4', .2, .6)
    g.prism([(d - .02, .84), (d + 1.08, 1.04), (d + 1.08, 1.10), (d - .02, .92)], x - w + .04, x + w - .04, ice)
    for _ in range(120):
        t = r.random()
        g.ball(x + r.uniform(-w + .08, w - .08), d + t * 1.04, .925 + t * .18, r.uniform(.02, .045), ice, 6)
    for b in range(4):
        for i in range(8):
            m = flat(r.choice(['#8aa8b8', '#c89a90', '#a8b8c0', '#d8a090', '#7a94a8']), .22, .7)
            a, yy = x - w + .2 + i * (2 * w - .3) / 7.4 + r.uniform(-.04, .04), d + .12 + b * .25
            z = .96 + (b * .25 + .12) * .18
            g.sheet(lambda u, v: (a + (u - .5) * .30, yy + math.sin(v * math.pi - 1.57) * .055 * math.sin(math.pi * min(1, u * 1.12)) ** .7, z + math.cos(v * math.pi - 1.57) * .04 * math.sin(math.pi * min(1, u * 1.12)) ** .7), 8, 5, m)
            g.poly([(a + .10, yy, z), (a + .20, yy - .05, z + .02), (a + .17, yy, z + .01), (a + .20, yy + .05, z + .02)], m)


def p_market_stall_fruit(g, x, d, p):
    p_market_stall(g, x, d, p, '#c8302e', '#efe6d4', '3 / $1', _fruit)


def p_market_stall_fish(g, x, d, p):
    p_market_stall(g, x, d, p, '#24508c', '#d8e0e4', 'FRESH', _fish)


# ================================================================================================= works and docks
def p_oil_drum(g, x, d, p):
    c = p.get('color', '#34589a')
    m, y, r = paint(c, .4, .5, .7, under='#8a4a24'), d + .25, .245
    g.lathe([(r, 0), (r, .26), (r + .014, .28), (r, .30), (r, .52), (r + .014, .54), (r, .56), (r, .80), (r + .012, .81), (r + .012, .83), (r - .02, .83), (r - .02, .81), (0, .81)], x, y, 0, m, 26)
    g.lathe([(.035, 0), (.035, .02), (0, .02)], x + .1, y - .06, .81, steel(), 9)


def p_barrel(g, x, d, p):
    y, W_, I = d + .29, wood('#9a6236', along='z', tone=.4), iron()
    n = 18
    prof = [(.225, 0), (.265, .22), (.275, .37), (.262, .54), (.225, .745)]
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n + .012, 2 * math.pi * (k + 1) / n - .012
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            g.poly([(x + r0 * math.cos(a0), y + r0 * math.sin(a0), z0), (x + r0 * math.cos(a1), y + r0 * math.sin(a1), z0), (x + r1 * math.cos(a1), y + r1 * math.sin(a1), z1), (x + r1 * math.cos(a0), y + r1 * math.sin(a0), z1)], W_, True)
    g.lathe([(p_[0] - .012, p_[1]) for p_ in prof], x, y, 0, flat('#2a1a18'), 18)
    g.lathe([(.21, .72), (0, .72)], x, y, 0, wood('#b07a48'), 18)
    for r, z in ((.245, .10), (.268, .24), (.270, .50), (.243, .66)):
        g.lathe([(r + .004, z - .025), (r + .012, z), (r + .004, z + .025)], x, y, 0, I, 22)


def p_crate_side(g, *a):
    pass


def p_pallet(g, x, d, p):
    m = wood('#b8905c')
    for i in range(3):
        for b in (0, .38, .78):
            a = x - .5 + i * .44
            g.box(a, a + .12, d + b, d + b + .12, .03, .13, m)
    for b in (0, .39, .78):
        g.box(x - .54, x + .54, d + b, d + b + .11, 0, .03, m)
    n = 7
    for k in range(n):
        g.box(x - .54, x + .54, d + .9 * k / n, d + .9 * k / n + .10, .13, .155, m)
    for k in range(n):                                                      # a second one askew on top
        v0 = len(g.v)
        g.box(x - .52, x + .52, d + .02 + .88 * k / n, d + .12 + .88 * k / n, .29, .315, wood('#a87e4e'))
        g.turn(.07, x, d + .45, v0)
    for i in range(3):
        for b in (.02, .4, .76):
            a = x - .48 + i * .42
            v0 = len(g.v)
            g.box(a, a + .12, d + b, d + b + .12, .155, .29, wood('#a87e4e'))
            g.turn(.07, x, d + .45, v0)


def p_tire_stack(g, x, d, p):
    r = R()
    m = flat('#2a2830', .8)
    for k in range(4):
        cx, cy, z = x + r.uniform(-.025, .025), d + .38, k * .215
        g.lathe([(.20, .02), (.30, 0), (.355, .04), (.365, .105), (.355, .17), (.30, .21), (.20, .19), (.185, .105), (.20, .02)], cx, cy, z, m, 26)
        for q in range(26):
            a = q * 2 * math.pi / 26
            g.box(cx + .362 * math.cos(a) - .012, cx + .362 * math.cos(a) + .012, cy + .362 * math.sin(a) - .012, cy + .362 * math.sin(a) + .012, z + .05, z + .16, flat('#1a181e', .9))


def p_pipe_stack(g, x, d, p):
    m, dk = metal('#8c949c', .4, .35, .5), flat('#15121a')
    L, r = 1.3, .165
    g.box(x - 1.0, x + 1.0, d + .1, d + .22, 0, .08, wood('#7a5236'))
    g.box(x - 1.0, x + 1.0, d + .9, d + 1.02, 0, .08, wood('#7a5236'))
    for row, n in enumerate((5, 4, 3)):
        for i in range(n):
            cx, cz = x + (i - (n - 1) / 2) * (2 * r + .01), .08 + r + row * r * 1.74
            off = R().uniform(0, .06)
            g.lathe([(r, off), (r, L)], cx, d, cz, m, 20, 'y')
            g.lathe([(r * .80, off), (r, off)], cx, d, cz, metal('#a8b0b8', .4, .3, .3), 20, 'y')
            g.lathe([(0, off + .18), (r * .80, off + .16), (r * .80, off)], cx, d, cz, dk, 20, 'y')
    for sd in (-1, 1):
        g.box(x + sd * .96 - .03, x + sd * .96 + .03, d + .12, d + .2, .06, .5, wood('#7a5236'))


def p_rail_cart(g, x, d, p):
    m = metal('#8a5a3c', .6, .9, .8, .5)
    I = iron()
    for z, h, a0, a1 in ((.42, .62, .60, .80),):
        g.slab([(x - a0, z), (x + a0, z), (x + a1, z + h), (x - a1, z + h)], d + .04, d + .08, m)
        g.slab([(x - a0, z), (x + a0, z), (x + a1, z + h), (x - a1, z + h)], d + 1.10, d + 1.14, m)
        for sd in (-1, 1):
            q = [(x + sd * a0, d + .08, z), (x + sd * a0, d + 1.1, z), (x + sd * a1, d + 1.1, z + h), (x + sd * a1, d + .08, z + h)]
            g.poly(q, m)
        g.box(x - a1 - .02, x + a1 + .02, d + .02, d + .10, z + h - .03, z + h + .03, m)
        g.box(x - a1 - .02, x + a1 + .02, d + 1.08, d + 1.16, z + h - .03, z + h + .03, m)
        for sd in (-1, 1):
            g.box(x + sd * a1 - .03, x + sd * a1 + .03, d + .04, d + 1.14, z + h - .03, z + h + .03, m)
        for u in (-.3, 0, .3):
            g.box(x + u - .02, x + u + .02, d + .015, d + .04, z + .02, z + h - .02, m)
        r = R()
        for _ in range(46):
            g.ball(x + r.uniform(-.70, .70), d + r.uniform(.16, 1.0), z + h - .06 + r.uniform(0, .10), r.uniform(.06, .12), flat(r.choice(['#4a4450', '#5a4a48', '#3a3440']), .9), 6)
    g.box(x - .68, x + .68, d + .06, d + 1.1, .30, .42, I)
    for a in (-.40, .40):
        for b in (.0, 1.02):
            g.lathe([(0, -.03), (.05, -.035), (.06, -.01), (.13, -.01), (.15, -.03), (.165, -.03), (.165, .05)], x + a, d + b + .05, .165, I, 18, 'y')


def p_shelf(g, x, d, p):
    r, bl, o = R(), paint('#2c5a92', .4, .4, .5), paint('#d8762a', .45, .4, .5)
    w, dp = 1.10, .55
    for a in (-w, w):
        for b in (0, dp - .05):
            g.box(x + a - .03, x + a + .03, d + b, d + b + .05, 0, 2.52, bl)
        for k in range(5):
            g.tube([(x + a, d + .02, .2 + k * .45), (x + a, d + dp - .02, .45 + k * .45)], .012, bl, 4)
    for z in (.10, .90, 1.70):
        g.box(x - w - .03, x + w + .03, d - .01, d + .03, z, z + .09, o)
        g.box(x - w - .03, x + w + .03, d + dp - .03, d + dp, z, z + .09, o)
        g.box(x - w, x + w, d + .03, d + dp - .03, z + .06, z + .085, wood('#b08a58'))
        a = x - w + .06
        while a < x + w - .3:
            q, h = r.uniform(.36, .62), r.uniform(.30, .56)
            if a + q > x + w - .04:
                break
            c = r.choice(['#b08a58', '#9a7444', '#c09a68', '#8a9080'])
            m = wood(c, .85, .9, .4, .1)
            g.box(a, a + q, d + .04 + r.uniform(0, .08), d + dp - .05, z + .085, z + .085 + h, m)
            g.box(a + q * .25, a + q * .75, d + .03, d + .04, z + .085 + h * .72, z + .085 + h * .86, flat('#e8dcc0'))
            a += q + r.uniform(.02, .10)


def p_forklift(g, x, d, p):
    m = paint('#d89a2a', .35, .35, .6, under='#6a5040')
    dk = paint('#2a2a32', .4, .4, .5)
    y0, y1 = d + .10, d + 1.12
    g.slab([(x - .36, .30), (x + .72, .30), (x + .78, .62), (x + .72, .82), (x + .60, 1.0), (x - .20, 1.0), (x - .36, .88)], y0, y1, m)
    g.box(x - .02, x + .38, y0 - .012, y0, .52, .92, dk)
    g.box(x + .02, x + .42, y0 + .2, y1 - .2, 1.0, 1.08, dk)
    g.box(x + .36, x + .44, y0 + .2, y1 - .2, 1.05, 1.42, dk)
    g.tube([(x - .16, (y0 + y1) / 2, .98), (x - .06, (y0 + y1) / 2, 1.28)], .02, dk, 6)
    g.lathe([(.12, 0), (.13, .015), (.12, .03)], x - .05, (y0 + y1) / 2, 1.28, dk, 14)
    for yy in (y0 + .02, y1 - .07):
        g.tube([(x - .22, yy, .95), (x - .16, yy, 1.78), (x + .62, yy, 1.78), (x + .66, yy, .9)], .028, dk, 6)
    for k in range(5):
        a = x - .14 + k * .185
        g.box(a, a + .03, y0, y1 - .04, 1.77, 1.80, dk)
    for yy in (y0 + .14, y1 - .26):
        g.box(x - .50, x - .42, yy, yy + .09, .10, 1.86, dk)
        g.box(x - .60, x - .54, yy, yy + .09, .10, 1.80, dk)
        g.box(x - 1.10, x - .54, yy, yy + .10, .08, .13, steel())
    for z in (.35, .9, 1.7):
        g.box(x - .52, x - .44, y0 + .14, y1 - .17, z, z + .07, dk)
    for a, r in ((-.14, .24), (.56, .20)):
        for yy in (y0 + .02, y1 - .1):
            _wheel(g, x + a, yy, r, .16, m)
    text('GL', x + .56, .70, .16, dark(), 'BowlbyOne-Regular.ttf', y=y0 - .012, ext=.003, bev=0, name='t sharp')
    g.lathe([(.05, 0), (.05, .06), (.02, .09), (0, .09)], x + .5, (y0 + y1) / 2, 1.8, emit('#ffb030', 5, 3), 10)


def p_guard_booth(g, x, d, p):
    m, dk = paint('#c8c8bc', .5, .35, .75, under='#7a6a58'), paint('#2c3440', .45, .3, .5)
    w, dp, h = .68, 1.35, 1.72
    g.box(x - w - .004, x + w + .004, d - .006, d + .06, 0, .82, m)
    g.box(x - w, x + w, d + dp - .06, d + dp, 0, h, roomwall('#c8d0c4', '#d8fff0', .9, 0, h))
    for a in (-w, w - .06):
        g.box(x + a, x + a + .06, d + .06, d + dp, 0, h, m)
    for a in (-w, w - .08):                                    # the posts end under the top rail: two faces in one plane turn black
        g.box(x + a, x + a + .08, d - .01, d + .06, .82, h - .12, m)
    g.box(x - w, x + w, d - .01, d + .06, h - .12, h, m)
    g.quad(x - w + .08, x + w - .08, .82, h - .12, d + .03, glass(refl=.08, dirt=.02))
    g.box(x - w - .09, x + w + .09, d - .12, d + dp + .06, h, h + .15, dk)
    g.box(x - w - .02, x + w + .02, d - .015, d, .50, .57, flat('#e0b030', .5))
    geo.card(art2d.label('SECURITY', '#efe8da', '#2a3440'), x, .68, .46, .13, y=d - .012, name='card sharp')
    if p.get('empty'):                                       # the night he went home: his jacket over the chair, a word on the glass
        wd, gr = wood('#6a4a30'), cloth('#8a94a4')
        for a in (-.20, .18):
            g.box(x + a, x + a + .035, d + .62, d + .655, .45, 1.16, wd)
        g.box(x - .22, x + .235, d + .30, d + .64, .45, .49, wd)
        g.slab([(x - .27, .74), (x - .30, 1.12), (x - .16, 1.21), (x + .17, 1.21), (x + .31, 1.12), (x + .28, .74), (x + .20, .70), (x - .19, .70)], d + .56, d + .62, gr)
        g.slab([(x - .05, 1.20), (x + .06, 1.20), (x + .005, .98)], d + .55, d + .56, flat('#e8e4d8'))
        for z in (.80, .90, 1.0):
            g.ball(x + .005, d + .55, z, .013, metal('#d8dce0', .3), 6)
        g.lathe([(.045, .82), (.045, .98), (.03, 1.0), (.03, 1.05), (0, 1.05)], x - .40, d + .25, 0, paint('#3a6a5a', .4, .2, .3), 12)      # his flask
        geo.card(art2d.label('I QUIT.', '#f4ecd4', '#2a2430', 'PermanentMarker-Regular.ttf', 260, 120), x + .30, 1.36, .44, .20, y=d + .012, rot=-.07, name='card sharp')
    else:
        person('grays_blocker', x + .05, d + .6, -.10, tint='#c0c8d8')
    g.box(x - w + .06, x + w - .06, d + .1, d + .4, .78, .82, wood('#7a5236'))
    geo.light('POINT', (x, d + .5, h - .15), 60, '#d8fff0', .1)


def p_mooring_post(g, x, d, p):
    m, y = metal('#3a3a44', .5, .5, .5), d + .17
    g.lathe([(.16, 0), (.13, .06), (.12, .44), (.19, .50), (.19, .56), (.15, .60), (0, .60)], x, y, 0, m, 20)
    rope = flat('#c8a868', .95)
    for k in range(4):
        g.lathe([(.128, .0), (.158, .02), (.158, .035), (.128, .055)], x, y, .16 + k * .055, rope, 18)
    g.tube([(x - .15, y - .02, .2), (x - .34, y - .06, .05), (x - .5, y - .04, .02)], .024, rope, 6)


def p_fish_crate(g, x, d, p):
    m = paint('#5a8a98', .5, .4, .6, under='#b0a890')
    w, h, dp = .39, .40, .55
    for k in range(4):
        a = .015 + k * .098
        g.box(x - w, x + w, d, d + .02, a, a + .084, m)
    g.box(x - w, x + w, d + dp - .02, d + dp, 0, h, m)
    for sd in (-1, 1):
        g.box(x + sd * w - .012, x + sd * w + .012, d, d + dp, 0, h, m)
    g.box(x - w, x + w, d + .02, d + dp - .02, .24, .26, flat('#dcecf4', .2, .6))
    r = R()
    for _ in range(26):
        g.ball(x + r.uniform(-w + .04, w - .04), d + r.uniform(.06, dp - .06), .33 + r.uniform(0, .05), .035, flat('#dcecf4', .2, .6), 6)
    for i in range(6):
        c = flat(r.choice(['#8aa8b8', '#c89a90', '#a8b8c0']), .22, .7)
        a, yy = x - w + .1 + i * .12, d + .13 + (i % 2) * .2
        g.ball(a, yy, .40, .12, c, 10, rz=.035, ry=.045)
        g.poly([(a + .1, yy, .40), (a + .19, yy - .04, .42), (a + .19, yy + .04, .42)], c)


def p_ingot_stack(g, x, d, p):
    m = metal('#a8b0b8', .3, .1, .3)
    L = .55
    for row, n in enumerate((4, 3, 2)):
        for i in range(n):
            cx, z = x + (i - (n - 1) / 2) * .30, row * .20
            g.slab([(cx - .14, z), (cx + .14, z), (cx + .10, z + .19), (cx - .10, z + .19)], d + .02 * row, d + L, m)
    text('GL', x - .15, .10, .08, flat('#5a6068'), 'StardosStencil-Bold.ttf', y=d - .004, ext=.001, bev=0, name='t sharp')


def p_sandbags(g, x, d, p):
    r = R()
    for row, n in enumerate((5, 4, 3)):
        for b in range(3 - (row > 1)):
            for i in range(n):
                cx = x + (i - (n - 1) / 2) * .325 + r.uniform(-.015, .015)
                m = cloth(r.choice(['#b89c66', '#a88c58', '#c0a674', '#b09460']))
                g.ball(cx, d + .15 + b * .26, .11 + row * .185, .185, m, 14, rz=.115, ry=.15)
                if b == 0:
                    g.tube([(cx + .10, d + .02, .11 + row * .185 - .05), (cx + .12, d + .01, .11 + row * .185), (cx + .10, d + .02, .11 + row * .185 + .05)], .005, flat('#6a4a30'), 4)


def p_lever_panel(g, x, d, p):
    m, dk = paint('#4c5e64', .45, .4, .6, under='#8a8078'), flat('#1c2628', .5)
    w, dp = 1.02, .75
    g.box(x - w, x + w, d + .03, d + dp, 0, .98, m)
    g.box(x - w - .03, x + w + .03, d, d + dp + .02, .98, 1.05, paint('#34464c', .45, .4, .5))
    g.box(x - .82, x + .82, d + .015, d + .03, .40, .72, dk)
    cols = ['#ff5040', '#50ff80', '#ffc840']
    for i in range(6):
        a = x - .68 + i * .27
        g.lathe([(.035, 0), (.035, -.02), (.02, -.035), (0, -.038)], a, d + .015, .56, emit(cols[i % 3], 5, 3), 12, 'y')
    for i in range(8):
        a = x - .86 + i * .245
        g.box(a - .07, a + .07, d + .015, d + .03, .84, .91, flat('#efe8da'))
        g.box(a - .02, a + .02, d + .12, d + dp - .12, 1.045, 1.055, dark())
        lean = (-.10 if i % 3 != 1 else .06)
        c = ['#c83a30', '#3060b0', '#d8a830'][i % 3]
        yy = d + (.26 if i % 3 != 1 else .46)
        g.tube([(a, d + .36, 1.03), (a + lean * .3, yy, 1.52 + .06 * (i % 3))], .017, chrome(), 7)
        g.lathe([(.03, 0), (.04, .02), (.04, .11), (.03, .13), (0, .13)], a + lean * .3, yy, 1.50 + .06 * (i % 3), paint(c, .35, .2, .3), 10)


def p_workbench(g, x, d, p):
    W_, r = wood('#b08050'), R()
    w, dp = 2.05, .75
    g.box(x - w, x + w, d, d + dp, .80, .88, W_)
    for a in (-w + .14, 0, w - .14):
        for b in (.03, dp - .13):
            g.box(x + a - .05, x + a + .05, d + b, d + b + .10, 0, .80, wood('#8a6040'))
    g.box(x - w + .1, x + w - .1, d + .08, d + dp - .08, .24, .27, wood('#8a6040'))
    g.box(x - 1.45, x - .95, d + .12, d + .55, .27, .62, steel())
    g.box(x + .3, x + .9, d + .12, d + .5, .27, .50, wood('#b08a58', .85, .9, .4, .1))
    for i in range(4):
        g.lathe([(.055, 0), (.055, .16), (.05, .17), (0, .17)], x + 1.15 + i * .15, d + .25, .27, paint(r.choice(['#c84a3a', '#3a6aa8', '#d8a83a']), .4, .2, .5), 12)
    # vice, toolbox, parts, lamp
    g.box(x - 1.70, x - 1.38, d + .12, d + .42, .88, 1.02, paint('#2f5a90', .4, .4, .5))
    g.box(x - 1.66, x - 1.42, d + .02, d + .10, .96, 1.10, steel())
    g.box(x - 1.66, x - 1.42, d + .16, d + .24, .96, 1.10, steel())
    g.tube([(x - 1.54, d - .12, .98), (x - 1.54, d + .1, .98)], .02, steel(), 7)
    g.box(x - .72, x + .08, d + .18, d + .52, .88, 1.14, paint('#c0342c', .35, .3, .5))
    g.box(x - .74, x + .10, d + .16, d + .54, 1.10, 1.15, paint('#a02a26', .35, .3, .5))
    g.tube([(x - .50, d + .35, 1.15), (x - .48, d + .35, 1.23), (x - .16, d + .35, 1.23), (x - .14, d + .35, 1.15)], .016, dark(), 6)
    for i in range(9):
        a, b = x + .34 + r.uniform(0, .7), d + r.uniform(.12, .55)
        g.lathe([(.026, 0), (.038, 0), (.038, .016), (.026, .016)], a, b, .88, metal(r.choice(['#d8a850', '#a8b0b8']), .3, 0, .2), 9)
    g.tube([(x + .5, d + .3, .89), (x + .92, d + .22, .89)], .014, steel(), 6)
    g.tube([(x + 1.42, d + .5, .88), (x + 1.52, d + .46, 1.28), (x + 1.70, d + .3, 1.38)], .014, dark(), 6)
    g.lathe([(.12, 0), (.05, .10), (.03, .13)], x + 1.74, d + .26, 1.27, paint('#2f6a4c', .4, .3, .4), 14)
    g.ball(x + 1.74, d + .26, 1.27, .04, emit('#ffd890', 22, 5), 9)
    geo.light('SPOT', (x + 1.74, d + .26, 1.24), 40, '#ffd090', .05, (0, 0, 0), spot=120)


def p_vent(g, x, d, p):
    m, y = galv(), d + .25
    g.lathe([(.18, 0), (.18, .10), (.155, .12), (.155, .66)], x, y, 0, m, 18)
    g.lathe([(.17, .62), (.29, .72), (.31, .82), (.25, .93), (.10, .99), (0, 1.0)], x, y, 0, m, 20)
    for k in range(12):
        a = k * math.pi / 6
        g.tube([(x + .22 * math.cos(a), y + .22 * math.sin(a), .68), (x + .315 * math.cos(a + .25), y + .315 * math.sin(a + .25), .82), (x + .19 * math.cos(a + .5), y + .19 * math.sin(a + .5), .95)], .012, dark(), 4)


def p_chimney(g, x, d, p):
    m = brick('#8a4438', '#6e3430')
    g.box(x - .36, x + .36, d, d + .74, 0, 1.22, m)
    g.box(x - .43, x + .43, d - .07, d + .81, 1.20, 1.38, stone('#a89a88'))
    for a in (-.17, .17):
        g.lathe([(.11, 0), (.09, .05), (.095, .26), (.115, .28), (.115, .32), (.075, .32), (.075, .15), (0, .15)], x + a, d + .37, 1.38, paint('#a85a3c', .7, .3, .6), 16)


def p_ac_unit(g, x, d, p):
    m = paint('#a8a89e', .5, .35, .7, under='#7a6a58')
    w, dp = .56, .8
    g.box(x - w, x + w, d, d + dp, .06, .86, m)
    for a in (-.4, .4):
        g.box(x + a - .06, x + a + .06, d + .05, d + dp - .05, 0, .06, dark())
    for k in range(9):
        g.box(x - w + .07, x - .04, d - .012, d, .20 + k * .065, .225 + k * .065, dark())
    g.lathe([(.225, 0), (.225, -.02), (.205, -.02)], x + .27, d, .47, m, 24, 'y')
    g.lathe([(0, .004), (.21, .004)], x + .27, d - .012, .47, flat('#16141a'), 24, 'y')
    for k in range(5):
        a = k * 2 * math.pi / 5
        g.poly([(x + .27, d - .016, .47), (x + .27 + .19 * math.cos(a), d - .016, .47 + .19 * math.sin(a)), (x + .27 + .19 * math.cos(a + .6), d - .016, .47 + .19 * math.sin(a + .6))], steel())
    for q in (.07, .14, .20):
        g.lathe([(q, -.024), (q + .006, -.026)], x + .27, d, .47, steel(), 22, 'y')
    g.lathe([(.26, 0), (.26, .03), (.23, .03)], x, d + dp / 2, .86, m, 22)
    g.tube([(x - w, d + .5, .3), (x - w - .12, d + .5, .3), (x - w - .14, d + .55, .0)], .03, copper(), 7)


# ================================================================================================= indoors
def p_stool(g, x, d, p):
    y, c = d + .17, chrome()
    g.lathe([(.165, 0), (.165, .015), (.05, .045), (.032, .06), (.032, .58)], x, y, 0, c, 20)
    g.lathe([(.12, .22), (.13, .235), (.12, .25)], x, y, 0, c, 20)
    g.lathe([(.03, .56), (.18, .60), (.19, .64), (.19, .655)], x, y, 0, c, 22)
    g.lathe([(.195, .655), (.205, .69), (.18, .725), (0, .735)], x, y, 0, paint(p.get('color', '#b8242c'), .25, .05, .15, coat=.5), 22)


def _counter(g, x, d, w, body, top, trim, dp=.69, h=.93):
    g.box(x - w + .04, x + w - .04, d + .06, d + dp - .02, 0, .11, dark())
    g.box(x - w + .03, x + w - .03, d + .03, d + dp, .10, h - .08, body)
    g.box(x - w, x + w, d, d + dp, h - .045, h, top)
    g.box(x - w, x + w, d - .008, d + .01, h - .10, h - .045, trim)


def _register(g, x, y, z, c='#4a4a54'):
    g.box(x - .17, x + .17, y, y + .28, z, z + .10, paint(c, .35, .2, .3))
    g.prism([(y + .06, z + .10), (y + .28, z + .10), (y + .28, z + .30), (y + .18, z + .30)], x - .15, x + .15, paint(c, .35, .2, .3))
    g.box(x - .11, x + .11, y + .155, y + .165, z + .21, z + .27, emit('#7affa0', 3, 2.4))
    for i in range(4):
        for j in range(2):
            g.box(x - .11 + i * .06, x - .07 + i * .06, y + .08 + j * .05, y + .10 + j * .05, z + .14 + j * .05, z + .155 + j * .05, flat('#e8e0d0'))


def _jar(g, x, y, z, c, r=.07, h=.17):
    g.lathe([(r, 0), (r, h), (r * .8, h + .02)], x, y, z, glass(refl=.2, dirt=0.), 14)
    g.lathe([(0, .0), (r * .9, .005), (r * .9, h * .62), (0, h * .70)], x, y, z, flat(c, .4), 12)
    g.lathe([(r * .85, h + .02), (r * .85, h + .05), (0, h + .055)], x, y, z, chrome(), 12)


def _panels(g, x, d, w, n, mat, h0=.18, h1=.76):
    for i in range(n):
        a = x - w + .10 + i * (2 * w - .2) / n
        q = (2 * w - .2) / n - .08
        g.box(a, a + q, d + .012, d + .03, h0, h1, mat)
        g.box(a + .05, a + q - .05, d + .004, d + .02, h0 + .05, h1 - .05, mat)


def p_counter_diner(g, x, d, p):
    w, v = 2.86, paint('#b0242c', .28, .08, .2, coat=.5)
    _counter(g, x, d, w, v, paint('#efe8dc', .15, .1, .25, coat=.4), chrome())
    for i in range(16):
        a = x - w + .16 + i * (2 * w - .3) / 15
        g.box(a - .018, a + .018, d + .008, d + .03, .12, .82, chrome())
    z = .93
    g.box(x - 2.18, x - 2.02, d + .28, d + .40, z, z + .20, chrome())
    for a, c in ((-1.86, '#c0281e'), (-1.76, '#e0b030')):
        g.lathe([(.035, 0), (.04, .13), (.013, .17), (.011, .21), (0, .21)], x + a, d + .32, z, flat(c, .3), 11)
    for a in (-.45, 1.75):
        g.lathe([(.05, 0), (.15, .018), (.155, .024), (0, .02)], x + a, d + .3, z, flat('#efe8da', .25), 22)
        g.lathe([(.11, 0), (.115, .035), (.09, .05), (0, .06)], x + a, d + .3, z + .02, flat('#b8702e', .6), 18)
    g.lathe([(.045, 0), (.05, .09), (.044, .09), (.0, .03)], x + .75, d + .28, z, flat('#f0ead8', .25), 14)
    g.lathe([(.19, 0), (.20, .02), (0, .02)], x + 1.15, d + .36, z, chrome(), 24)
    g.lathe([(.18, 0), (.18, .16), (.13, .26), (0, .30)], x + 1.15, d + .36, z + .02, glass(refl=.2, dirt=0.), 22)
    for k in range(5):
        g.lathe([(.02, 0), (.055, .005), (.055, .03), (.02, .035)], x + 1.15 + .09 * math.cos(k * 1.26), d + .36 + .09 * math.sin(k * 1.26), z + .025, flat(['#c87a4a', '#e8a0b0'][k % 2], .5), 12)
    _register(g, x + 2.35, d + .22, z)


def p_counter_canteen(g, x, d, p):
    w, m = 2.86, paint('#5a7a58', .45, .35, .6, under='#8a8070')
    _counter(g, x, d, w, m, steel(), chrome())
    _panels(g, x, d, w, 7, paint('#3f5e48', .45, .3, .5))
    z, r = .93, R()
    for a in (-1.6, -.55):
        g.box(x + a - .27, x + a + .27, d + .12, d + .50, z, z + .03, steel())
        for k in range(4):
            g.ball(x + a - .17 + k * .115, d + .30 + .06 * (k % 2), z + .06, .06, flat(['#a8622e', '#d8a850'][k % 2], .7), 10, rz=.045)
    g.lathe([(.16, 0), (.17, .30), (.15, .32), (0, .33)], x + .5, d + .38, z, steel(), 20)
    g.tube([(x + .5, d + .2, z + .05), (x + .5, d + .12, z + .06), (x + .5, d + .12, z + .02)], .014, steel(), 6)
    for k in range(4):
        g.lathe([(.04, 0), (.045, .08), (.04, .08), (0, .03)], x + .82 + k * .11, d + .26, z, flat('#e8e4d8', .3), 11)
    _register(g, x + 1.55, d + .2, z)
    _jar(g, x + 2.2, d + .3, z, '#5ab08a')


def p_counter_noodle(g, x, d, p):
    w = 2.86
    _counter(g, x, d, w, wood('#7a3a2c', rough=.45), wood('#d09a5c', rough=.35), wood('#4a2a20'))
    for k in range(5):
        g.box(x - w + .03, x + w - .03, d + .012, d + .03, .12 + k * .142, .25 + k * .142, wood('#8a4632', rough=.45))
    z = .93
    for a in (-1.85, -1.05, 2.1):
        g.lathe([(.06, 0), (.07, .02), (.15, .10), (.155, .105), (.14, .10), (0, .07)], x + a, d + .30, z, paint('#efe8da', .2, 0., .1), 24)
        g.lathe([(.135, .088), (0, .098)], x + a, d + .30, z, flat('#d8882a', .2), 20)
        for sd in (0, .03):
            g.tube([(x + a - .02 + sd, d + .14, z + .115), (x + a + .16 + sd, d + .42, z + .15)], .006, flat('#c8302e'), 5)
        g.ball(x + a - .04, d + .27, z + .10, .04, flat('#f4e0b0'), 9, rz=.02)
    core.K.add_ambient('steam', core.U(x - 1.85), core.SY(z + .2, d + .3)) if core.K else None
    g.lathe([(.04, 0), (.05, .10), (.03, .13), (0, .14)], x - .2, d + .34, z, brass(), 14)
    g.lathe([(.05, 0), (.045, .16), (.05, .16)], x + .3, d + .34, z, wood('#8a5a34'), 14)
    for k in range(6):
        g.tube([(x + .3 + .02 * math.cos(k), d + .34 + .02 * math.sin(k), z + .05), (x + .3 + .05 * math.cos(k * 1.7), d + .34 + .04 * math.sin(k * 1.7), z + .30)], .005, flat('#c89a5c'), 4)
    _jar(g, x + 1.15, d + .32, z, '#5ab08a')
    g.lathe([(.05, 0), (.055, .04), (.03, .05), (.03, .14), (.04, .15), (0, .15)], x + .75, d + .30, z, flat('#7a2a1c', .3), 12)


def p_counter_shop(g, x, d, p):
    w = 2.5
    _counter(g, x, d, w, wood('#7a5638'), wood('#c08a50', rough=.35), wood('#3c2820'))
    _panels(g, x, d, w, 6, wood('#5e2c26', rough=.45))
    z = .93
    for k in range(4):
        v0 = len(g.v)
        g.box(x - 1.95, x - 1.55, d + .2, d + .48, z + k * .045, z + .04 + k * .045, flat(['#2f6a4c', '#a8302e', '#2f5a90', '#d8a83a'][k], .5))
        g.turn(.08 * (k - 1), x - 1.75, d + .34, v0)
    _register(g, x + .25, d + .2, z)
    g.lathe([(.07, 0), (.07, .012), (.045, .03), (.03, .06), (0, .07)], x + 1.35, d + .3, z, brass(), 16)
    _jar(g, x + 1.75, d + .33, z, '#d84a5a')
    _jar(g, x + 1.95, d + .36, z, '#e8c040', .06, .15)


def p_counter_arcade(g, x, d, p):
    w = 2.5
    _counter(g, x, d, w, paint('#221a34', .35, .15, .3), paint('#3a2e56', .2, .1, .2, coat=.5), emit('#ff4fb0', 5, 2.8))
    for z, c in ((.72, '#ff4fb0'), (.60, '#4ae0ff'), (.48, '#ffe040')):
        g.tube([(x - w + .06, d + .015, z), (x + w - .06, d + .015, z)], .014, emit(c, 8, 3.2), 7)
    geo.light('AREA', (x, d - .25, .6), 26, '#c060ff', 2 * w, (math.radians(-90), 0, 0), .4)
    z, r = .93, R()
    g.box(x - 1.85, x - 1.45, d + .2, d + .45, z, z + .24, paint('#d8a82a', .3, .1, .2))
    text('$', x - 1.65, z + .12, .17, dark(), 'BowlbyOne-Regular.ttf', y=d + .19, ext=.002, bev=0)
    _register(g, x - .15, d + .2, z)
    _jar(g, x + 1.2, d + .32, z, '#e84a5a')
    for k in range(3):                                                      # prizes
        c = ['#e8a0c0', '#8ac8e8', '#c8a060'][k]
        a = x + 1.6 + k * .24
        g.ball(a, d + .34, z + .09, .085, cloth(c), 12)
        g.ball(a, d + .32, z + .22, .065, cloth(c), 12)
        for sd in (-1, 1):
            g.ball(a + sd * .05, d + .32, z + .275, .025, cloth(c), 8)


def p_counter_pharmacy(g, x, d, p):
    w = 2.86
    _counter(g, x, d, w, paint('#c8d4d0', .3, .15, .4), paint('#f0ece0', .15, .05, .2, coat=.4), paint('#2a7058', .4, .2, .3))
    g.box(x - w + .10, x + w - .10, d + .02, d + .032, .18, .78, roomwall('#c4dcdc', '#e8fffa', .75, 0, .9))
    r = R()
    for z in (.20, .49):
        a = x - w + .16
        g.box(x - w + .1, x + w - .1, d - .01, d + .02, z - .02, z, chrome())
        while a < x + w - .22:
            q, h = r.uniform(.07, .16), r.uniform(.12, .24)
            g.box(a, a + q, d - .008, d + .018, z, z + h, flat(r.choice(['#efe8da', '#e8b830', '#4ab07a', '#3a80d0', '#d83a4a', '#e8e0f0']), .35))
            a += q + r.uniform(.01, .05)
    z = .93
    for k, c in enumerate(('#efe8da', '#d83a4a', '#3a80d0')):
        g.lathe([(.04, 0), (.04, .13), (.03, .14), (.03, .17), (0, .17)], x - 1.95 + k * .11, d + .3, z, flat(c, .3), 11)
    _register(g, x - .15, d + .2, z)
    _jar(g, x + 1.3, d + .32, z, '#5ab08a')
    g.lathe([(.07, 0), (.075, .015), (.03, .03), (.03, .10), (.09, .16), (.08, .16), (0, .10)], x + 1.75, d + .3, z, flat('#e8e4da', .25), 16)
    g.tube([(x + 1.75, d + .3, z + .12), (x + 1.86, d + .28, z + .26)], .014, flat('#e8e4da', .25), 7)


def p_counter_bait(g, x, d, p):
    w = 2.86
    _counter(g, x, d, w, wood('#6e6048'), wood('#a89670', rough=.5), wood('#3a3a2c'))
    for k in range(5):
        g.box(x - w + .03, x + w - .03, d + .012, d + .03, .12 + k * .142, .25 + k * .142, wood('#7a6a4c'))
    z = .93
    g.box(x - 2.0, x - 1.5, d + .16, d + .48, z, z + .26, glass(refl=.2, dirt=.1))
    g.box(x - 1.98, x - 1.52, d + .18, d + .46, z + .01, z + .20, flat('#3a9aa0', .1, .8))
    for k in range(5):
        g.ball(x - 1.9 + k * .08, d + .155, z + .08 + .03 * (k % 3), .022, flat('#c8d8d8', .2, .7), 7, rz=.012)
    _register(g, x + .25, d + .2, z)
    _jar(g, x + 1.7, d + .3, z, '#d8604a')
    _jar(g, x + 1.95, d + .34, z, '#e8a040', .06, .14)
    g.lathe([(.05, 0), (.12, .02), (.12, .05), (.05, .07)], x + 1.15, d + .32, z, flat('#d8c89a', .8), 16)
    for k in range(4):
        g.ball(x - .9 + k * .12, d + .28, z + .025, .024, paint(['#c8302e', '#e8c040'][k % 2], .3, 0., .1), 9)


def p_booth_seat(g, x, d, p):
    v = paint('#b0242c', .28, .1, .2, coat=.5)
    for sd in (-1, 1):
        a = x + sd * .86
        g.box(a - .25, a + .25, d + .06, d + 1.10, .08, .40, v)
        g.box(a - .26, a + .26, d + .05, d + 1.12, .02, .09, chrome())
        b0, b1 = sorted((x + sd * 1.10, x + sd * .90))
        g.box(b0, b1, d + .05, d + 1.12, .30, 1.08, v)
        g.tube([((b0 + b1) / 2, d + .055, 1.08), ((b0 + b1) / 2, d + 1.12, 1.08)], .10, v, 14)
        g.lathe([(0, 0), (.10, 0)], (b0 + b1) / 2, d + .053, 1.08, v, 16, 'y')
        for k in range(4):
            g.box(b0 + .03 + k * .045, b0 + .04 + k * .045, d + .042, d + .05, .34, 1.02, flat('#6a1420'))
        g.box(a - .25, a + .25, d + .04, d + .06, .10, .38, v)
    g.box(x - .42, x + .42, d + .12, d + 1.06, .72, .77, flat('#efe8da', .2))
    g.box(x - .43, x + .43, d + .11, d + 1.07, .70, .755, chrome())
    g.lathe([(.19, 0), (.19, .02), (.05, .05), (.035, .08), (.035, .70)], x, d + .6, 0, chrome(), 20)
    z = .77
    g.lathe([(.045, 0), (.05, .09), (.044, .09), (0, .03)], x - .18, d + .3, z, flat('#f4efe4', .25), 13)
    for a, c in ((.10, '#c0281e'), (.18, '#e0b030')):
        g.lathe([(.03, 0), (.035, .11), (.012, .15), (.01, .18), (0, .18)], x + a, d + .7, z, flat(c, .3), 10)
    g.box(x + .24, x + .32, d + .66, d + .76, z, z + .13, chrome())


def p_jukebox(g, x, d, p):
    m = wood('#7a3a28', rough=.35)
    w, zc, dp = .46, .98, .62
    arch_ = [(x + w * math.cos(math.pi * k / 16), zc + w * math.sin(math.pi * k / 16)) for k in range(17)]
    g.slab([(x - w, 0), (x + w, 0)] + arch_, d + .02, d + dp, m, False)
    for i, c in enumerate(('#ff5a70', '#ffa040', '#ffe050', '#60e080', '#50b0ff')):
        r1 = w - .03 - i * .055
        g.ring(x, 0, zc, r1 - .045, r1, d - .01, d + .02, emit(c, 5, 2.6), 20, 0, math.pi)
    g.lathe([(0, 0), (.13, 0)], x, d + .005, zc + .02, flat('#201428', .2), 18, 'y')
    for sd in (-1, 1):
        g.tube([(x + sd * (w - .05), d, .08), (x + sd * (w - .05), d, zc)], .034, emit('#ff80c0', 5, 2.5), 9)
    g.box(x - .30, x + .30, d - .01, d + .02, .62, .92, emit('#ffe8b0', 3, 2.))
    for k in range(6):
        g.box(x - .28 + k * .095, x - .20 + k * .095, d - .016, d - .01, .65, .89, flat('#d8b870'))
    g.box(x - .30, x + .30, d - .03, d + .02, .44, .57, chrome())
    for k in range(8):
        g.box(x - .28 + k * .072, x - .225 + k * .072, d - .04, d - .03, .46, .55, flat('#efe8da', .3))
    g.box(x - .27, x + .27, d - .005, d + .02, .10, .36, dark())
    for k in range(5):
        g.box(x - .25, x + .25, d - .015, d - .005, .13 + k * .046, .15 + k * .046, brass())
    geo.light('AREA', (x, d - .3, .9), 28, '#ff9ab0', .7, (math.radians(-90), 0, 0), .7)


def p_arcade_cabinet(g, x, d, p):
    u = int(round(x * 28))                    # the five of the Starlight (x 220, 250, 280, 700, 730) all play something else
    name, c, s_ = [('STAR RUN', '#ff4fb0', 0), ('EEL PATROL', '#4ae0a0', 1), ('TIN KID', '#ffb030', 2), ('NIGHT CAB', '#5a9aff', 3), ('MOON DIG', '#c878ff', 4)][(u // 30 + 2 * (u // 500)) % 5]
    m = paint('#2a2142', .35, .15, .3)
    w, dp = .36, .72
    prof = [(d + dp, 0), (d + .05, 0), (d + .05, .80), (d - .06, .88), (d - .02, .96), (d + .20, 1.02), (d + .32, 1.44), (d + .10, 1.56), (d + .10, 1.80), (d + dp, 1.84)]
    for sd in (-1, 1):
        g.prism(prof[::-1], x + sd * w - .025, x + sd * w + .025, m)
        g.tube([(x + sd * w, d + .04, .02), (x + sd * w, d + .04, .80)], .014, emit(c, 4, 2.2), 6)
    g.box(x - w, x + w, d + .06, d + dp, 0, .80, paint('#1e1830', .4, .2, .3))
    g.prism([(d - .05, .87), (d + .20, .92), (d + .20, .99), (d - .03, .95)][::-1][::-1], x - w, x + w, paint('#3a2e58', .3, .1, .2))
    g.poly([(x - w, d + .20, 1.0), (x + w, d + .20, 1.0), (x + w, d + .32, 1.44), (x - w, d + .32, 1.44)], flat('#0e0c14', .3))
    g.box(x - w, x + w, d + .12, d + dp, 1.56, 1.80, m)
    g.box(x - w + .02, x + w - .02, d + .10, d + .12, 1.58, 1.78, emit(c, 4, 2.2))
    text(name, x, 1.68, .15, flat('#1c1030'), 'BowlbyOne-Regular.ttf', y=d + .094, ext=.002, bev=0, name='t sharp', width=.58)
    scr = geo.card(screen(s_), x, 1.21, .56, .40, y=d + .245, glow=2.2, name='card sharp')
    import mathutils
    piv = mathutils.Vector((x, d + .245, 1.21))
    scr.matrix_world = mathutils.Matrix.Translation(piv) @ mathutils.Matrix.Rotation(-.26, 4, 'X') @ mathutils.Matrix.Translation(-piv)
    g.tube([(x - .18, d + .05, .93), (x - .18, d + .04, 1.02)], .010, chrome(), 6)
    g.ball(x - .18, d + .04, 1.03, .028, flat('#d83a30', .2), 9)
    for k, q in enumerate(('#ffe040', '#4ae0ff', '#ff4fb0')):
        g.lathe([(.022, 0), (.022, .018), (0, .02)], x + .02 + k * .09, d + .05, .93, flat(q, .3), 9)
    g.box(x - .13, x + .13, d + .045, d + .06, .36, .58, steel())
    g.box(x - .05, x + .05, d + .035, d + .045, .48, .51, emit('#ffd040', 4, 2.6))
    geo.light('AREA', (x, d - .15, 1.2), 18, c, .5, (math.radians(-80), 0, 0), .4)


@art2d.cached
def screen(i=0):
    """a frame of an invented arcade game"""
    from PIL import Image, ImageDraw
    import random
    r = random.Random(i * 5 + 2)
    im = Image.new('RGBA', (64, 48), ['#141040', '#103048', '#201020', '#101828', '#1c0c30'][i % 5])
    dr = ImageDraw.Draw(im)
    for _ in range(26):
        dr.point((r.randrange(64), r.randrange(48)), '#ffffff')
    c = ['#ffe040', '#ff4fb0', '#4ae0ff', '#60e070', '#ff8040']
    if i % 5 in (0, 4):
        for a in range(4):
            for b in range(3):
                dr.rectangle((8 + a * 13, 6 + b * 8, 14 + a * 13, 10 + b * 8), fill=c[(a + b) % 5])
        dr.polygon([(28, 44), (36, 44), (32, 36)], fill='#ffffff')
        dr.line((32, 34, 32, 26), fill='#ffff80')
    elif i % 5 == 1:
        dr.polygon([(14, 0), (26, 0), (20, 48), (0, 48), (0, 0)], fill='#208040')
        dr.polygon([(64, 0), (44, 0), (50, 48), (64, 48)], fill='#208040')
        dr.rectangle((32, 34, 37, 41), fill='#ffe040')
        dr.rectangle((30, 12, 38, 15), fill='#ff5040')
    elif i % 5 == 2:
        for b in range(4):
            dr.rectangle((0, 11 + b * 11, 63, 13 + b * 11), fill='#c06030')
        dr.rectangle((10, 26, 16, 34), fill='#4ae0ff')
        dr.ellipse((40, 5, 47, 11), fill='#ffb030')
    else:
        dr.polygon([(26, 18), (38, 18), (64, 48), (0, 48)], fill='#404050')
        dr.rectangle((0, 0, 63, 17), fill='#301850')
        dr.ellipse((26, 4, 40, 18), fill='#ff8040')
        dr.rectangle((27, 36, 37, 43), fill='#ffe040')
    return im.resize((256, 192), Image.NEAREST)


@art2d.cached
def soda_face(w=480, h=440):
    """lit picture of the FIZZ machine: the board over the Neon Mile in small. Sunset rays, the green bottle, its name, and what it costs by now"""
    from PIL import Image, ImageDraw
    im = Image.new('RGBA', (w, h))
    d = ImageDraw.Draw(im)
    c = [tuple(int(q[i:i + 2], 16) for i in (1, 3, 5)) for q in ('#ffa544', '#f4602e', '#b8283a')]
    for y in range(h):
        k = y / h * 2
        a, b, k = (c[0], c[1], k) if k < 1 else (c[1], c[2], k - 1)
        d.line((0, y, w, y), fill=tuple(round(p + (q - p) * k) for p, q in zip(a, b)) + (255,))
    cx, cy = 128, 262
    ray = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    q = ImageDraw.Draw(ray)
    for k in range(0, 28, 2):
        a, b = math.pi * k / 14 + .1, math.pi * (k + 1) / 14 + .1
        q.polygon([(cx, cy), (cx + 900 * math.cos(a), cy + 900 * math.sin(a)), (cx + 900 * math.cos(b), cy + 900 * math.sin(b))], fill=(255, 214, 110, 60))
    im.alpha_composite(ray)
    d = ImageDraw.Draw(im)
    d.ellipse((cx - 112, cy - 112, cx + 112, cy + 112), fill='#f8e8c8', outline='#8a2438', width=9)
    b = Image.new('RGBA', (170, 420), (0, 0, 0, 0))                  # the bottle of the board
    q = ImageDraw.Draw(b)
    q.polygon([(58, 16), (112, 16), (114, 92), (154, 168), (156, 396), (140, 412), (30, 412), (14, 396), (16, 168), (56, 92)], fill='#1f7a58', outline='#12342e', width=8)
    q.polygon([(70, 26), (84, 26), (84, 96), (50, 172), (48, 388), (32, 382), (32, 174), (70, 94)], fill='#8ae0b0')
    q.rectangle((20, 210, 150, 312), fill='#f8e8c8')
    q.text((86, 262), 'FIZZ', font=art2d.font('Shrikhand-Regular.ttf', 54), fill='#c8203a', anchor='mm')
    q.rectangle((52, 6, 118, 30), fill='#e8d8a8', outline='#12342e', width=5)
    b = b.rotate(12, Image.BICUBIC, True)
    b = b.resize((int(b.width * .9), int(b.height * .9)), Image.LANCZOS)
    im.alpha_composite(b, (cx - b.width // 2, cy - b.height // 2 - 26))
    d = ImageDraw.Draw(im)
    for x, y, r in ((128, 36, 12), (156, 22, 8), (134, 14, 6)):           # what comes out of its neck
        d.ellipse((x - r, y - r, x + r, y + r), outline='#fff6dc', width=5)
    f = art2d.fit(d, 'FIZZ', 'Shrikhand-Regular.ttf', 252, 118)
    d.text((334, 112), 'FIZZ', font=f, fill='#fff2d0', anchor='mm', stroke_width=11, stroke_fill='#8a1f38')
    d.text((334, 112), 'FIZZ', font=f, fill='#fff2d0', anchor='mm')
    d.text((352, 218), 'ICE COLD', font=art2d.fit(d, 'ICE COLD', 'Righteous-Regular.ttf', 196, 52), fill='#ffe04a', anchor='mm', stroke_width=5, stroke_fill='#8a1f38')
    x, y, r = 366, 346, 66                                                # the cap: on the board it still says 5c
    d.polygon([(x + r * (1.12 if k % 2 else .94) * math.cos(k * math.pi / 16), y + r * (1.12 if k % 2 else .94) * math.sin(k * math.pi / 16)) for k in range(32)], fill='#f8e8c8', outline='#8a2438')
    d.ellipse((x - 52, y - 52, x + 52, y + 52), fill='#2a6aa8')
    d.text((x, y - 2), '50c', font=art2d.font('Bungee-Regular.ttf', 44), fill='#fff6dc', anchor='mm')
    d.rectangle((0, 0, w - 1, h - 1), outline='#5a1426', width=9)
    return im


@art2d.cached
def soda_kick(word='KICK', w=300, h=250):
    """what the customers have found out: a word in marker, an arrow, and the soles of those who tried"""
    from PIL import Image, ImageDraw
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    for x, y, a in ((206, 168, 24), (150, 196, -16)):
        q = Image.new('RGBA', (110, 110), (0, 0, 0, 0))
        k = ImageDraw.Draw(q)
        k.ellipse((36, 2, 74, 62), fill=(30, 12, 24, 150))
        k.ellipse((41, 72, 71, 104), fill=(30, 12, 24, 150))
        for j in range(4):
            k.line((36, 14 + j * 12, 74, 14 + j * 12), fill=(0, 0, 0, 0), width=4)
        q = q.rotate(a, Image.BICUBIC)
        im.alpha_composite(q, (x - 55, y - 55))
    d = ImageDraw.Draw(im)
    d.text((w * .44, 46), word, font=art2d.fit(d, word, 'PermanentMarker-Regular.ttf', w * .80, 96), fill='#fff4d8', anchor='mm', stroke_width=2, stroke_fill='#fff4d8')
    d.line([(262, 40), (276, 62), (274, 92), (252, 122)], fill='#fff4d8', width=13, joint='curve')
    d.polygon([(232, 142), (238, 104), (268, 126)], fill='#fff4d8')
    return im


SODA = dict(nm_arcade=(1, 'TILT'), ul_station=(1, 'KNOCK'))          # room: which row is sold out (0 = the lower one), what somebody has written beside the dent


def p_vending_machine(g, x, d, p):
    """the FIZZ machine: a warm lit front with the bottle of the billboard, a row of cans, a row SOLD OUT, a dent where people hit it, and a can that is stuck"""
    m, dk = paint('#b8322c', .35, .30, .45, coat=.3), paint('#5a1a26', .45, .3, .5)
    w, dp, h = .44, .76, 1.78
    out_, word = SODA.get(core.K.room, (0, 'KICK'))
    g.box(x - w, x + w, d + .14, d + dp, .03, h, m)
    g.box(x - w + .03, x + w - .03, d + .04, d + dp, 0, .04, dark())
    g.tube([(x - w + .02, d + .03, h - .01), (x + w - .02, d + .03, h - .01)], .030, m, 8)
    for a, b, e, f in ((x - w, x + w, .985, h), (x - w, x - w + .045, .50, .985), (x + .165, x + w, .50, .985), (x - w, x + w, .455, .50)):
        g.box(a, b, d, d + .15, e, f, m)
    # the picture, with a thin chrome frame
    geo.card(soda_face(), x, 1.375, .79, .70, y=d - .010, glow=.95, rough=.5, name='card sharp')
    for a, b, e, f in ((x - .41, x + .41, 1.725, 1.745), (x - .41, x + .41, 1.005, 1.025), (x - .41, x - .395, 1.005, 1.745), (x + .395, x + .41, 1.005, 1.745)):
        g.box(a, b, d - .022, d, e, f, chrome())
    # two shelves of cans behind glass
    g.quad(x - w + .045, x + .165, .50, .985, d + .138, emit('#ffb868', 1.1, .85))
    for _ in range(16):                                                 # the dice fall as often as for the machine that stood here before: everything built after it stays as it was
        R().choice(range(6))
    for j in range(2):
        z = .515 + j * .235
        g.box(x - w + .045, x + .165, d + .005, d + .138, z - .015, z, chrome())
        if j == out_:
            g.box(x - w + .05, x + .16, d + .10, d + .13, z, z + .215, flat('#2a1218', .8))
            geo.card(art2d.label('SOLD OUT', '#f4ead0', '#b81e2a', 'BebasNeue-Regular.ttf', 330, 84, False), x - .1175, z + .115, .53, .135, y=d + .004, rot=.03, glow=.22, name='card sharp')
            continue
        for i in range(5):
            a, c = x - w + .102 + i * .1105, ('#f08a28', '#f08a28', '#2f8a5c', '#f08a28', '#2f8a5c')[i]
            g.lathe([(.038, 0), (.047, .012), (.047, .172), (.036, .186), (0, .187)], a, d + .065, z, metal(shade(c, (-.03, .04, 0., .02, -.04)[i]), .3, 0., .1), 14)
            g.lathe([(.0482, .062), (.0482, .122)], a, d + .065, z, flat('#fbeed0', .4), 14)
    # where the money goes: slot, button, the button that has given up
    g.box(x + .195, x + .405, d - .016, d, .535, .955, steel())
    g.box(x + .285, x + .315, d - .022, d - .016, .84, .92, dark())
    g.box(x + .225, x + .375, d - .030, d - .016, .725, .795, emit('#ffd060', 3, 1.7) if out_ == 0 else flat('#4a2a28', .4))
    g.box(x + .225, x + .375, d - .030, d - .016, .620, .690, emit('#ffd060', 3, 1.7) if out_ else flat('#4a2a28', .4))
    g.box(x + .255, x + .345, d - .020, d - .016, .555, .590, dark())
    # the lower half has been hit so often that it has a waist
    cx, cz = x + .20, .205

    def fn(u, v):
        a, z = x - w + 2 * w * u, .045 + .42 * v
        q = math.exp(-((a - cx) ** 2 + (z - cz) ** 2) / .0100)
        return a - .055 * u ** 6 * math.exp(-((z - cz) / .095) ** 2), d + .115 * q + .012 * math.sin(a * 21) * q, z
    g.sheet(fn, 30, 16, m)
    g.box(x - .36, x - .03, d - .014, d, .15, .405, chrome())
    g.box(x - .335, x - .055, d - .017, d - .013, .175, .38, flat('#140c12', .5))
    n0 = len(g.v)                                                        # the can is stuck
    g.lathe([(0, 0), (.040, .001), (.047, .012), (.047, .165), (.036, .18), (0, .181)], x - .20, d - .02, .185, metal('#f08a28', .3, 0., .1), 14)
    g.lathe([(.0482, .058), (.0482, .115)], x - .20, d - .02, .185, flat('#fbeed0', .4), 14)
    g.v[n0:] = [(x - .20 + (a - x + .20) * .84 - (e - .185) * .54, b, .185 + (a - x + .20) * .54 + (e - .185) * .84) for a, b, e in g.v[n0:]]
    geo.card(soda_kick(word), x + .21, .288, .43, .358, y=d - .006, glow=.22, name='card sharp')
    geo.light('AREA', (x - .05, d - .28, 1.25), 17, '#ffc58c', .6, (math.radians(-90), 0, 0), .7)
    geo.light('AREA', (x - .12, d - .05, 1.0), 5, '#ffdca8', .5, (math.radians(24), 0, 0), .06)            # over the cans


def p_filing_cabinet(g, x, d, p):
    m = paint('#5c706c', .45, .35, .5, under='#9a9488')
    w, dp, h = .32, .62, 1.38
    g.box(x - w, x + w, d + .015, d + dp, 0, h, m)
    for k in range(4):
        z = .05 + k * .33
        out = .16 if (k == 2 and R().random() < .4) else 0.
        g.box(x - w + .03, x + w - .03, d - out, d + .02, z, z + .30, m)
        g.box(x - .10, x + .10, d - out - .012, d - out, z + .19, z + .25, flat('#efe8da'))
        g.box(x - .13, x + .13, d - out - .03, d - out, z + .10, z + .135, chrome())
    pottery(g, x + .1, d + .3, h, .08, 'fern')
    g.box(x - .24, x - .02, d + .12, d + .42, h, h + .07, flat('#c8b890'))


def p_desk(g, x, d, p):
    W_ = wood('#8a6040')
    w, dp = .96, .74
    g.box(x - w - .03, x + w + .03, d, d + dp, .74, .80, W_)
    g.box(x - w, x - w + .58, d + .03, d + dp - .03, 0, .74, W_)
    g.box(x + w - .58, x + w, d + .03, d + dp - .03, 0, .74, W_)
    g.box(x - w + .58, x + w - .58, d + .30, d + .34, .30, .74, wood('#5a3428'))
    for sd, n in ((-1, 3), (1, 1)):
        for k in range(n):
            a = x - w + .05 if sd < 0 else x + w - .53
            z0, z1 = (.05 + k * .23, .25 + k * .23) if n == 3 else (.05, .69)
            g.box(a, a + .48, d + .012, d + .03, z0, z1, wood('#6a3628', rough=.45))
            g.box(a + .17, a + .31, d - .008, d + .012, z1 - .09, z1 - .06, brass())
    z = .80
    g.box(x - .72, x - .42, d + .26, d + .50, z, z + .09, dark())
    g.tube([(x - .76, d + .38, z + .12), (x - .72, d + .38, z + .15), (x - .42, d + .38, z + .15), (x - .38, d + .38, z + .12)], .026, dark(), 7)
    r = R()
    for k in range(6):
        v0 = len(g.v)
        g.box(x - .16, x + .16, d + .16, d + .50, z + k * .012, z + .010 + k * .012, flat(r.choice(['#efe8da', '#e0d8c4', '#f4efe4'])))
        g.turn(r.uniform(-.16, .16), x, d + .33, v0)
    g.lathe([(.09, 0), (.09, .02), (.02, .035)], x + .56, d + .42, z, brass(), 14)
    g.tube([(x + .56, d + .42, z), (x + .56, d + .42, z + .30)], .012, brass(), 6)
    g.prism([(d + .30, z + .28), (d + .54, z + .28), (d + .50, z + .38), (d + .34, z + .38)][::-1][::-1], x + .36, x + .76, flat('#2f7a50', .15, .7))
    g.box(x + .38, x + .74, d + .33, d + .51, z + .27, z + .285, emit('#ffe8b0', 8, 3.5))
    geo.light('AREA', (x + .56, d + .4, z + .26), 26, '#ffe0a0', .3, (0, 0, 0), .15)


def p_ice_chest(g, x, d, p):
    m, w, dp = paint('#2f80a8', .35, .25, .4), .46, .56
    g.box(x - w + .02, x + w - .02, d + .02, d + dp, .02, .46, m)
    g.box(x - w, x + w, d, d + dp + .01, .46, .60, paint('#eef0ec', .35, .2, .4))
    g.box(x - .13, x + .13, d - .02, d, .44, .50, flat('#f0f0ec'))
    text('ICE', x, .25, .18, flat('#f4f4f0'), 'Bungee-Regular.ttf', y=d + .012, ext=.003, bev=0, name='t sharp')
    for sd in (-1, 1):
        g.tube([(x + sd * w, d + .18, .40), (x + sd * (w + .05), d + .18, .38), (x + sd * (w + .05), d + .38, .38), (x + sd * w, d + .38, .40)], .012, flat('#e8e8e4'), 6)


def p_book_pile(g, x, d, p):
    r, z = R(), 0.
    for k in range(10):
        w, h, dp = r.uniform(.26, .36) * 1.35, r.uniform(.045, .085), .28
        v0, m = len(g.v), flat(r.choice(['#6a3a6a', '#c89a3a', '#a8403a', '#3a5a8a', '#4a7a5a', '#8a5a3a']), .6)
        off = r.uniform(-.06, .06)
        g.box(x + off - w, x + off + w * .5, d, d + dp, z, z + .008, m)
        g.box(x + off - w, x + off + w * .5, d, d + dp, z + h - .008, z + h, m)
        g.box(x + off + w * .5 - .012, x + off + w * .5, d, d + dp, z, z + h, m)
        g.box(x + off - w + .02, x + off + w * .5 - .012, d + .012, d + dp - .012, z + .008, z + h - .008, flat('#efe6d0'))
        g.turn(r.uniform(-.14, .14), x, d + dp / 2, v0)
        z += h
    for k in range(5):
        v0 = len(g.v)
        h = .055
        g.box(x + .24, x + .52, d + .02, d + .26, k * h, k * h + h - .004, flat(r.choice(['#a8403a', '#3a5a8a', '#c89a3a']), .6))
        g.turn(r.uniform(-.1, .1), x + .38, d + .14, v0)


def p_punching_bag(g, x, d, p):
    m, y = paint('#a82a2c', .35, .3, .35, under='#6a3030'), d + .22
    g.tube([(x, y, 2.35), (x, y, 1.95)], .012, steel(), 6)
    for k in range(4):
        a = k * math.pi / 2 + .5
        g.tube([(x, y, 2.1), (x + .16 * math.cos(a), y + .16 * math.sin(a), 1.84)], .008, steel(), 5)
    g.lathe([(0, .46), (.15, .47), (.205, .54), (.215, .8), (.215, 1.6), (.205, 1.78), (.16, 1.85), (0, 1.86)], x, y, 0, m, 24)
    for z in (.92, 1.45):
        g.lathe([(.217, z - .03), (.223, z), (.217, z + .03)], x, y, 0, dark(), 24)
    g.box(x - .10, x + .10, y - .225, y - .20, 1.10, 1.22, flat('#d8d0c0'))
    g.box(x - .55, x + .55, y - .05, y + .05, 2.33, 2.40, steel())


def p_training_dummy(g, x, d, p):
    W_, y = wood('#c89a5c', tone=.2), d + .2
    g.lathe([(.26, 0), (.26, .05), (.10, .12), (.05, .13)], x, y, 0, dark(), 20)
    g.tube([(x, y, .1), (x, y, .9)], .05, wood('#7a5236', along='z'), 9)
    g.lathe([(0, .84), (.17, .85), (.20, 1.0), (.22, 1.30), (.19, 1.44), (.07, 1.48), (.06, 1.55)], x, y, 0, W_, 20)
    g.ball(x, y, 1.69, .155, W_, 16)
    for sd in (-1, 1):
        g.tube([(x + sd * .16, y, 1.32), (x + sd * .42, y - .04, 1.30)], .055, W_, 9)
    g.lathe([(0, -.012), (.10, -.010)], x, y - .215, 1.15, flat('#c0302a', .5), 18, 'y')
    for a in (.7, 2.4, 3.9, 5.5):
        g.tube([(x + .11 * math.cos(a), y - .22, 1.15 + .11 * math.sin(a)), (x + .19 * math.cos(a), y - .205, 1.15 + .19 * math.sin(a))], .006, flat('#5a2a28'), 4)


# ================================================================================================= placing and shared pictures
from .props_a4 import NEW, UNSEEN
from .props_a4 import *      # the solid things of Act IV: more p_<type> functions, and UNSEEN
from .salt import p_salt_boy, p_salt_gentleman, p_salt_lady, p_salt_nurse      # the passengers of Salt Street that can be broken


def build(kind, x, d, p=None):
    """models one prop; returns its objects"""
    fn = globals().get('p_' + kind)
    if fn is None:
        raise KeyError(f'no model for prop type {kind!r}: add p_{kind} to kit/props.py')
    with grab() as o:
        g = G('prop ' + kind)
        fn(g, x, d, p or {})
        g.build()
    return o


# engine glows that belong to lamps: (dx, height of the lamp in units above the foot, r, colour, energy, flicker). They tint the
# edges of people passing by; the light itself is already in the picture, so the discs stay faint
GLOWS = {'lamp_post': (0, 71, 30, '#ffd27a', .22, 'none'), 'lamp_sodium': (10, 84, 34, '#ffb050', .24, 'none'),
         'floodlight': (0, 84, 38, '#e8f4ff', .22, 'fluor'), 'neon_post': (0, 70, 24, '#ff4ab0', .22, 'neon')}


def place(K):
    """all props of the room, standing where rooms.json puts them. K.mod.FLOOR_Z(x, y) may lift them (road, steps); K.mod.AWAY(K) names the
    numbers of those that are not there in this state: each has its own picture all the same, but leaves no shadow in this one"""
    lift = getattr(K.mod, 'FLOOR_Z', None)
    away = K.mod.AWAY(K) if hasattr(K.mod, 'AWAY') else ()
    for i, p in enumerate(K.data.get('props', [])):
        if p['type'] in UNSEEN:
            continue
        if 'p_' + p['type'] not in globals():
            print(f'  WARNING no model for prop type {p["type"]!r} at x {p["x"]}: left out (add p_{p["type"]} to kit/props.py)', flush=True)
            continue
        z = lift(p['x'], p['y']) if lift else 0.
        o = build(p['type'], X(p['x']), D(p['y'], z), p)
        if z:
            for q in o:
                q.location.z += z
        K.props[i] = dict(objects=o, x=p['x'], y=p['y'], shared=p['type'] in SHARED, away=i in away)
        if p['type'] in GLOWS:
            dx, h, r, c, e, fl = GLOWS[p['type']]
            K.glow(p['x'] + dx, p['y'] - h, r, c, e, fl, rim=.6)


NEUTRAL = dict(exposure=1.0, white=6., sat=1.06, contrast=1.05, lift='#0e0c14', gain='#ffffff', shadow_tint='#54506a', light_tint='#fff4e4', tint=.08, bloom=.25, ink='#17121c', haze=0.)


def make(a, OUT, say, shoot, Slot):
    """neutral pictures of all types for game/assets/props2 (used for breakable things and in rooms with old art)"""
    from PIL import Image
    from scn import out, post, rig
    here = os.path.join(core.GAME, 'assets')
    with open(os.path.join(here, 'props', 'props.json')) as f:
        v1 = json.load(f)
    path2 = os.path.join(here, 'props2', 'props.json')
    with open(path2) as f:
        v2 = json.load(f)
    names = a.names or sorted(v1)
    den = 3 if a.final else (a.d if a.d != 1 else 2)
    cells = []
    for n in names:
        if n in UNSEEN:                      # nothing to see: a tiny empty picture
            if a.final:
                Image.new('RGBA', (6, 6)).save(os.path.join(here, 'props2', n + '.png'))
                Image.new('RGBA', (2, 2)).save(os.path.join(here, 'props', n + '.png'))
                v1[n]['anchor'] = [1, 2]
                v2[n] = dict(anchor=[1, 2], footprint=v1[n]['footprint'], density=3, file=f'res://assets/props2/{n}.png')
            continue
        K = core.begin('prop_' + n, 200, 100.)
        K.look, K.data = dict(NEUTRAL), {}
        rig.sky('#c8d4ea', '#e8e4e0', '#8a8490', 1.0)
        rig.sun((.55, .62, -1.), 3.4, '#fff2e0', 4.)
        o = build(n, 0., 0., {})
        x0, x1, y0, y1 = geo.bounds(o, 2.)
        x0, x1, y0, y1 = math.floor(x0), math.ceil(x1), math.floor(y0), math.ceil(max(y1, 101))
        if n in HIT_HEIGHT:
            y0, y1 = 100 - v1[n]['anchor'][1], 100 - v1[n]['anchor'][1] + HIT_HEIGHT[n]
        with Slot():
            img, _ = shoot(K, (x0, x1, y0, y1), den, max(a.spp, 16))
        im = Image.fromarray(post.to8(img))
        cells.append((n, im))
        if a.final:
            im.save(os.path.join(here, 'props2', n + '.png'), optimize=True)
            v2[n] = dict(anchor=[-x0, 100 - y0], footprint=v1[n]['footprint'], density=den, file=f'res://assets/props2/{n}.png') if n in v1 else v2.get(n)
            if n in NEW:                     # the old set of pictures (rooms with old art, the unit tests) gets a small copy
                im.resize((x1 - x0, y1 - y0), Image.LANCZOS).save(os.path.join(here, 'props', n + '.png'), optimize=True)
                v1[n]['anchor'] = [-x0, 100 - y0]
        say(n, im.size)
    if a.final:
        with open(os.path.join(here, 'props', 'props.json')) as f:
            old = f.read()
        ind = len(old.split('\n')[1]) - len(old.split('\n')[1].lstrip()) if '\n' in old.strip() else None
        with open(os.path.join(here, 'props', 'props.json'), 'w') as f:
            json.dump(v1, f, indent=ind, sort_keys=True)
            f.write('\n' if old.endswith('\n') else '')
        with open(path2, 'w') as f:
            json.dump(v2, f, indent=1, sort_keys=True)
            f.write('\n')
    w, x, y, row = 1500, 6, 6, 0
    sheet = Image.new('RGB', (w, 4000), '#77728a')
    for n, im in cells:
        if x + im.width > w - 6:
            x, y, row = 6, y + row + 8, 0
        sheet.paste(im, (x, y), im)
        x, row = x + im.width + 10, max(row, im.height)
    sheet = sheet.crop((0, 0, w, y + row + 6))
    f = os.path.join(OUT, a.o or 'props.png')
    sheet.save(f)
    say(f, sheet.size)
