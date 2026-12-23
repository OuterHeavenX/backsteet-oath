"""Single things of the nights of A Hundred Lamps, second half (make.py thing calls2 [names]). What is only drawn, words, chalk, cards, the cat, is in calls2_ink.py.

tin_dollar     a peach tin that wants 1 DOLLAR;  laid_table  for two, and somebody has been stood up by a candle;  bulb_heap  what a man carries who hopes for the best
gate_lever     0 up, 1 down;  star_switch  0 up, 1 down: STARS;  tin_lantern  holes punched with a nail, hangs by its wire (upper middle)
gloves_nine    the nine of bw_steps (the colors of kit.pier.GLOVES), number 4 is cream: two buttons, one missing;  gloves_two  a pair again
umbrella_card  on a railing, TAKE IT (upper middle);  folding_seat  with somebody's cup;  radio_hanger  the reception is a coat hanger"""
import contextlib
import math
import os
import random

import bpy
from mathutils import Matrix

from kit import marble as ms
from kit.arch import *
from scn import core, geo
from scn.all import *

MARK, SLAB, BEB = 'PermanentMarker-Regular.ttf', 'AlfaSlabOne-Regular.ttf', 'BebasNeue-Regular.ttf'
INK = '#241a2c'
ux, uz = (lambda n: n / 28.), (lambda n: n / 26.63)
GLOVES = ['#d04838', '#3f74b8', '#f0ca48', '#8a5a3c', '#f6ecd4', '#459a72', '#f088aa', '#6c6488', '#ee8238']


def words(t, x, y, z, h, c=INK, font=MARK, w=None, rot=0.):
    o = text(t, x, z, h, flat(c, .6), font, y=y, ext=.0012, bev=0., name='words sharp flat noink', rot=rot)
    if w:
        bpy.context.view_layer.update()
        o.scale = (w / max(o.dimensions.x, 1e-3), 1, 1)
    return o


def loop(cx, cz, rx, rz, y, a0=0., a1=360., n=20):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), y, cz + rz * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


# ================================================================================================= tins
def tin_dollar(K, i):
    x, g, m = X(K.u), G('tin'), metal('#d4dbe4', .28, .05, .2, .5)
    r, h = ux(6.9), uz(14.6)
    g.lathe([(0, 0), (r, 0), (r * 1.03, .015), (r, .03), (r, h * .12), (r * .985, h * .14), (r, h * .16), (r, h * .84), (r * .985, h * .86), (r, h * .88), (r, h), (r * 1.04, h + .008), (r * 1.04, h + .024),
             (r * .97, h + .024), (r * .95, h - .10), (0, h - .10)], x, 0, 0, m, 30)
    g.lathe([(r * 1.012, h * .17), (r * 1.014, h * .83)], x, 0, 0, flat('#f3e6c4', .8), 30)                    # what it was before it had a job
    for a, b, c in ((.17, .25, '#e8703a'), (.75, .83, '#e8703a')):
        g.lathe([(r * 1.022, h * a), (r * 1.022, h * b)], x, 0, 0, flat(c, .8), 30)
    lid = [(x + .03 + r * .82 * math.cos(t * math.pi / 14), h + .015 + r * .24 + r * .30 * math.sin(t * math.pi / 14)) for t in range(28)]      # bent back, saw teeth and all
    g.slab(lid, r * .92, r * .92 + .012, m)
    g.slab([(x + .03 + (a - x - .03) * .72, h + .015 + r * .24 + (b - h - .015 - r * .24) * .72) for a, b in lid], r * .92 - .006, r * .92, metal('#a8b2c0', .3, .05, .2, .5))
    for q, (a, z, c) in enumerate(((.05, .05, '#7fae78'), (-.10, .085, '#7fae78'), (.11, .10, '#8cba84'))):       # it has earned something already
        g.box(x + a - .10, x + a + .06, -.10 + q * .05, -.085 + q * .05, h - .05, h + z, flat(c, .85))
    g.ball(x + .16, -.03, h + .03, .045, flat('#f0c040', .3, .8), 12, ry=.012)
    g.build()
    words('1', x, -r - .03, h * .60, h * .30, '#b02c28', SLAB)
    words('DOLLAR', x, -r - .03, h * .33, h * .20, INK, BEB, w=r * 1.62)


def tin_lantern(K, i):
    """upper middle: it hangs"""
    x, top = X(K.u), Z(K.y)
    g, r, h = G('lantern'), ux(4.1), uz(10.)
    z0 = top - uz(13.4)
    m = metal('#8a7f86', .45, .35, .4, .5)
    g.lathe([(0, 0), (r, 0), (r * 1.05, .012), (r, .03), (r, h - .02), (r * 1.06, h), (r * 1.06, h + .015), (r * .93, h + .015), (r * .92, .05), (0, .05)], x, 0, z0, m, 26)
    g.tube(loop(x, z0 + h - .02, r * 1.0, uz(3.2), 0., 0, 180, 16), .010, steel(), 6)
    hot, halo = emit('#ffdc80', 6., 3.4), emit('#ff9a3a', 2., 1.5)
    sp = [(0, .72), (-.42, .62), (.42, .62), (-.24, .44), (.24, .44), (0, .30), (-.46, .28), (.46, .28), (0, .52)]           # a star, more or less
    for a, b in sp:
        px, py = x + r * a, -r * math.sqrt(1 - a * a)
        g.ball(px, py - .002, z0 + h * b, .021, halo, 10, rz=.024, ry=.008)
        g.ball(px, py - .009, z0 + h * b, .013, hot, 8, rz=.015, ry=.006)
    for a in range(16):                                                                                                       # a crown snipped into the rim
        t = a * math.pi / 8
        g.ball(x + r * 1.03 * math.cos(t), r * 1.03 * math.sin(t), z0 + h + .02, .013, hot if a % 2 else m, 6)
    g.lathe([(.018, 0), (.030, .05), (.022, .11), (0, .17)], x, 0, z0 + h - .02, emit('#ffd060', 7., 3.6), 10)
    g.build()
    light('POINT', (x, -.0, z0 + h + .12), 3, '#ffb060', .04)
    light('POINT', (x, -.42, z0 + h * .5), 2.2, '#ffb060', .10)


# ================================================================================================= a table for two
def chair(g, x, y, f, c='#8a4a34'):
    """bentwood; f = which way it looks"""
    m, rd = wood(c, .4, .35, .15, along='z'), cloth('#c23a4a')
    for a, b in ((-.17, -.15), (.17, -.15), (-.16, .17), (.16, .17)):
        g.tube([(x + a * 1.18, y + b, 0), (x + a, y + b, .45)], [.017, .024], m, 8)
    g.lathe([(0, .44), (.215, .44), (.225, .465), (.21, .49), (0, .49)], x, y, 0, m, 22)
    g.lathe([(.18, .485), (.17, .515), (0, .525)], x, y, 0, rd, 22)
    b = x - f * .19
    g.tube([(b, y - .17, .46), (b - f * .05, y - .18, .82), (b - f * .06, y - .10, 1.0), (b - f * .06, y + .02, 1.05), (b - f * .06, y + .14, 1.0), (b - f * .05, y + .20, .82), (b, y + .18, .46)], .022, m, 8)
    g.tube([(b, y - .07, .48), (b - f * .05, y - .08, .84), (b - f * .055, y + .01, .92), (b - f * .05, y + .10, .84), (b, y + .10, .48)], .014, m, 7)


def laid_table(K, i):
    x, g = X(K.u), G('chairs')
    chair(g, x - ux(21.5), .16, 1)
    chair(g, x + ux(21.5), .16, -1)
    g.build()
    g, R_, H = G('table'), ux(15.6), .74
    g.lathe([(.20, 0), (.19, .03), (.05, .07), (.04, .14), (.045, .60), (.12, H - .02)], x, .10, 0, iron(), 18)
    white = cloth('#fbf4ea')

    def fold(u, v):
        t = 2 * math.pi * u
        k = max(0., v - .52) / .48
        w = .5 + .5 * math.sin(t * 9 + .7 * math.sin(t * 2))
        corner = abs(math.sin(2 * t)) ** 3                                                                 # a square cloth on a round table
        q = R_ * (min(v / .52, 1.) + .13 * k * w + .06 * k)
        return x + q * math.cos(t), .10 + q * .92 * math.sin(t), H + .01 - (.21 + .20 * corner) * k
    g.sheet(fold, 110, 22, white)
    g.build()
    s = G('service')
    for sd in (-1, 1):                                                                                     # plates, forks, glasses, a napkin each
        a = x + sd * ux(9.4)
        s.lathe([(0, 0), (.075, .004), (.125, .02), (.13, .024), (.12, .026), (.07, .012), (0, .012)], a, -.02, H + .012, flat('#ffffff', .2), 26)
        s.lathe([(.100, .0225), (.106, .0232)], a, -.02, H + .018, flat('#c23a4a', .3), 26)
        s.slab([(a - .055, H + .03), (a + .055, H + .03), (a + .01, H + .17), (a - .01, H + .17)], -.035, -.02, cloth('#e8485a'))
        c = x + sd * ux(4.6)
        s.lathe([(.034, 0), (.032, .006), (.006, .012), (.006, .085), (.030, .10), (.042, .14), (.034, .185)], c, .20, H + .012, flat('#dff0f8', .08, .8), 16)
        s.lathe([(0, .105), (.029, .105), (.038, .135), (0, .136)], c, .20, H + .013, flat('#a81e3c', .15), 14)
        for q in (-1, 1):
            s.box(a + q * .155 - .007, a + q * .155 + .007, -.08, .06, H + .013, H + .02, steel())
    s.lathe([(.055, 0), (.052, .012), (.018, .022), (.014, .06), (.026, .075), (.026, .095)], x, .08, H + .012, brass(), 16)
    s.lathe([(.017, .09), (.016, .30), (0, .305)], x, .08, H + .012, flat('#fff2d2', .5), 12)
    s.tube([(x + .017, .066, H + .30), (x + .021, .064, H + .22)], .006, flat('#fff2d2', .4), 6)
    s.lathe([(0, 0), (.020, .035), (.015, .075), (0, .135)], x, .08, H + .315, emit('#ffcf5a', 9, 3.4), 12)
    s.ball(x, .06, H + .355, .010, emit('#fff6d8', 12, 5.), 8, rz=.026)
    s.tube([(x - .20, .22, H + .01), (x - .20, .22, H + .15), (x - .17, .21, H + .22)], [.006, .005, .004], flat('#3f8a4a', .7), 6)     # a rose in an egg cup
    s.lathe([(.035, 0), (.02, .02), (.032, .07)], x - .20, .22, H + .012, flat('#8ac0d8', .3), 12)
    for q in range(7):
        t = q * 2.4
        s.ball(x - .17 + .017 * math.cos(t) * (q > 0), .21 + .014 * math.sin(t), H + .235 + .006 * (q % 3), .024, flat('#ff5a6a', .7), 8, rz=.020)
    s.build()
    light('POINT', (x, .0, H + .44), 16, '#ffbe6a', .05)
    light('POINT', (x, -.65, H + .25), 5, '#ffbe6a', .2)


# ================================================================================================= bulbs
def bulb_heap(K, i):
    """forty of them and one that still tries"""
    x, r = X(K.u), random.Random(6)
    g, shells = G('bulbs'), [flat('#eef0e2', .12, .8), flat('#d8dfe6', .10, .8), flat('#f4e2b0', .12, .8), flat('#b9bcc6', .15, .7)]
    odd = [flat('#e85a50', .15, .7), flat('#58a8d8', .15, .7), flat('#f0b83a', .15, .7), flat('#6cc070', .15, .7)]
    cap, black = brass(), flat('#2c2836', .6)
    from mathutils import Vector

    def bulb(px, py, pz, s, yaw, pitch, m):
        d = Vector((math.cos(yaw) * math.cos(pitch), math.sin(yaw) * math.cos(pitch), math.sin(pitch)))
        c = Vector((px, py, pz))
        P = lambda t: tuple(c + d * t * s)
        g.ball(px, py, pz, .098 * s, m, 16)
        g.tube([P(.05), P(.10), P(.14), P(.165)], [.090 * s, .066 * s, .046 * s, .040 * s], m, 14, False)
        for q in range(3):
            g.tube([P(.165 + q * .026), P(.187 + q * .026)], (.044 - .001 * q) * s, cap, 12)
        g.tube([P(.24), P(.262)], [.03 * s, .012 * s], black, 10)
        g.ball(px - .035 * s, py - .072 * s, pz + .048 * s, .017 * s, flat('#ffffff', .2), 8, ry=.006)
    k = 0
    for row, (n, w, y, z) in enumerate(((8, .74, .16, .10), (8, .78, -.03, .095), (6, .56, .10, .245), (5, .44, -.04, .235), (4, .30, .05, .385), (2, .12, .03, .51))):
        for j in range(n):
            t = (j / (n - 1) - .5) * 2
            m = odd[k % 4] if k % 5 == 2 else shells[(k * 7) % 4]
            bulb(x + t * w + r.uniform(-.02, .02), y + r.uniform(-.03, .03), z + r.uniform(-.01, .01), r.uniform(.92, 1.08), r.uniform(0, 6.28), r.uniform(-.25, .7) if z > .2 else r.uniform(0, .25),
                 emit('#ffd878', 3.4, 2.1) if k == 24 else m)
            k += 1
    for q in ((-.80, -.16), (.72, -.18)):                                                                    # one rolled away, one did not survive
        bulb(x + q[0], q[1], .085, .85, 2.6 if q[0] < 0 else .4, .0, shells[0])
    for j in range(9):
        a, b = x + .46 + r.uniform(-.09, .09), -.20 + r.uniform(-.06, .05)
        g.poly([(a, b, .012), (a + r.uniform(.02, .05), b - .01, .012), (a + .01, b + .03, .03)], shells[1])
    g.build()
    light('POINT', (x + .1, -.35, .55), 4, '#ffd070', .1)


# ================================================================================================= things one pulls
def gate_lever(K, i):
    """it takes both hands. 0 up, 1 down, toward the viewer's right"""
    x, g = X(K.u), G('lever')
    gr, red = _iron2(), paint('#d8402e', .35, .35, .3, under='#8a8f9a')
    g.box(x - ux(6), x + ux(6), -.15, .15, 0, .07, gr)
    g.slab([(x - ux(4.6), .07), (x + ux(4.6), .07), (x + ux(3.4), .34), (x + ux(1.2), .46), (x - ux(1.2), .46), (x - ux(3.4), .34)], -.11, .11, paint('#e8b23c', .4, .4, .4, under='#5a5058'))
    for sx in (-1, 1):
        g.ball(x + sx * ux(4.9), -.13, .085, .022, steel(), 8)
    g.tube([(x, -.17, .30), (x, .17, .30)], .055, steel(), 14)
    t = math.radians(9 if i == 0 else -63)                                                                       # from the upright, to the left
    dx, dz = -math.sin(t), math.cos(t)
    L = .92 if i == 0 else .74
    P = lambda q, y=-.17: (x + dx * q, y, .30 + dz * q)
    g.tube([P(0), P(L * .80)], [.034, .026], steel(), 10)
    g.tube([P(L * .62), P(L)], .046, red, 14)
    g.ball(*P(L + .01), .062, red, 14)
    a, b = P(L * .30), P(L * .72)
    n = (dz * .075, -dx * .075)
    g.tube([(a[0] + n[0] * .5, -.17, a[2] + n[1] * .5), (b[0] + n[0], -.17, b[2] + n[1])], .012, steel(), 6)                      # the catch
    g.build()
    words('GATE', x, -.113, .165, .115, INK, BEB)


def _iron2():
    return paint('#4a5a68', .5, .5, .6, under='#8a4a30')


def star_switch(K, i):
    x, g = X(K.u), G('switch')
    w, h = ux(5.4), uz(17.4)
    g.box(x - w, x + w, -.09, 0, 0, h, paint('#4a5cc0', .35, .25, .2, under='#8a90b8'))
    g.box(x - w + .02, x + w - .02, -.10, -.09, .02, h - .02, paint('#6f86f0', .3, .15, .15, under='#a8b0d8'))
    y0 = h * .36
    g.box(x - .055, x + .055, -.112, -.10, y0 - .11, y0 + .13, brass())
    g.box(x - .022, x + .022, -.115, -.111, y0 - .07, y0 + .09, flat('#181226', .6))
    s = 1 if i == 0 else -1
    g.tube([(x, -.11, y0 + .01), (x, -.17, y0 + .01 + s * .035), (x, -.235, y0 + .01 + s * .115)], [.022, .026, .036], flat('#fff2d8', .2), 12)
    g.ball(x, -.24, y0 + .01 + s * .12, .043, flat('#fff2d8', .2), 12)
    for a, b in ((-1, .06), (1, .06), (-1, h - .06), (1, h - .06)):
        g.ball(x + a * (w - .045), -.103, b, .013, brass(), 8, ry=.006)
    star = emit('#ffe27a', 6, 3.) if i else flat('#c4ccff', .3)
    for sx, q in ((-.118, .036), (.118, .036)):
        pts = []
        for j in range(10):
            t = math.pi / 2 + j * math.pi / 5
            rr = q if j % 2 == 0 else q * .42
            pts.append((x + sx + math.cos(t) * rr, y0 + .02 + math.sin(t) * rr))
        g.slab(pts, -.112, -.10, star)
    g.build()
    words('STARS', x, -.108, h * .80, h * .235, '#fff0b0', BEB, w=w * 1.8)
    light('POINT', (x - .25, -.8, h), 4, '#fff0dc', .2)
    if i:
        light('POINT', (x, -.35, y0 + .1), 1.6, '#ffe08a', .08)


# ================================================================================================= gloves
def one(g, x, y, z, c, s=1., left=False, mitten=False, lean=0., cuff=True):
    """fingers up, the size of a hand and a bit; y = depth"""
    m, f, n0 = cloth(c), -1 if left else 1, len(g.v)
    dark = cloth(shade(c, -.22))
    E = lambda a, b, c_, rx, ry, rz, mm: g.ball(x + a * f * s, y + b * s, z + c_ * s, rx * s, mm, 14, rz=rz * s, ry=ry * s)
    g.lathe([(.052 * s, 0), (.066 * s, .006 * s), (.064 * s, .075 * s), (.050 * s, .10 * s)], x, y, z, dark if cuff else m, 14)
    E(0, 0, .185, .088, .050, .105, m)
    if mitten:
        E(.004, 0, .30, .080, .046, .125, m)
    else:
        for a, h, b in ((-.062, .355, -.02), (-.022, .405, -.006), (.020, .400, .008), (.060, .345, .022)):
            g.tube([(x + a * f * s, y, z + .20 * s), (x + (a + b * .6) * f * s, y - .008, z + (h - .05) * s), (x + (a + b) * f * s, y - .004, z + h * s)], [.024 * s, .0235 * s, .020 * s], m, 10)
            g.ball(x + (a + b) * f * s, y - .004, z + h * s, .0205 * s, m, 10)
    g.tube([(x - .060 * f * s, y - .01, z + .13 * s), (x - .118 * f * s, y - .02, z + .20 * s), (x - .128 * f * s, y - .02, z + .265 * s)], [.030 * s, .027 * s, .022 * s], m, 10)
    g.ball(x - .128 * f * s, y - .02, z + .268 * s, .0225 * s, m, 10)
    for q in ((-.03, .0), (.0, .0), (.03, .0)):                                                                     # the three seams on the back
        g.tube([(x + q[0] * f * s, y - .050 * s, z + .14 * s), (x + q[0] * 1.2 * f * s, y - .046 * s, z + .225 * s)], .0045 * s, dark, 5)
    if lean:
        for k in range(n0, len(g.v)):
            a, b, d = g.v[k]
            a, d = a - x, d - z
            g.v[k] = (x + a * math.cos(lean) + d * math.sin(lean), b, z - a * math.sin(lean) + d * math.cos(lean))


def buttons(g, x, y, z, s, left, lean=0.):
    f = -1 if left else 1
    for q, there in ((-.022, True), (.026, False)):
        a = x + q * f * s + lean * .04
        if there:
            g.ball(a, y - .070 * s, z + .042 * s, .021 * s, flat('#c89030', .25, .6), 12, ry=.010)
            g.ball(a, y - .080 * s, z + .042 * s, .007 * s, flat('#4a2a18', .6), 6, ry=.004)
        else:                                                                                                        # its thread is still there
            for t in ((.012, .016), (-.012, .014), (.004, -.018)):
                g.tube([(a, y - .066 * s, z + .042 * s), (a + t[0] * s, y - .078 * s, z + (.042 + t[1]) * s)], .0045 * s, flat('#6a4a2a', .8), 4)


def gloves_nine(K, i):
    x, g, s = X(K.u), G('glove'), 1.06
    one(g, x, 0, 0, GLOVES[i], s, i % 3 == 1, i % 4 == 2, (0, .06, -.05, .04, 0, -.06, .07, -.04, .05)[i])
    if i == 4:
        buttons(g, x, 0, 0, s, True)
    if i == 2:                                                                                                       # knitted by somebody with two balls of wool
        for z in (.18, .25, .32):
            g.lathe([(.089 * s, z * s), (.090 * s, (z + .022) * s)], x, 0, 0, cloth('#d8583a'), 14)
    if i == 6:
        g.ball(x, -.066, .045, .030, flat('#ffffff', .9), 8)                                                              # a child's, with a pompom
        g.tube([(x + .06, -.03, .04), (x + .11, -.03, -.03), (x + .10, -.03, -.09)], .007, flat('#ffffff', .8), 5)
    if i == 3:                                                                                                       # work: the thumb has been mended
        g.box(x - .055, x - .005, -.062, -.050, .16, .21, cloth('#c89a5a'))
    g.build()
    light('POINT', (x - .3, -.9, .55), 7, '#fff0dc', .2)


def gloves_two(K, i):
    """one in the other"""
    x, g, s = X(K.u), G('gloves'), 1.04
    one(g, x + .075, .055, .0, '#efe0c0', s, False, False, .17)
    one(g, x - .055, -.045, .0, '#fbf3de', s, True, False, .12)
    buttons(g, x - .055, -.045, .0, s, True)
    g.tube([(x + .13, -.07, .20), (x + .05, -.115, .215), (x - .02, -.115, .20)], [.027, .026, .021], cloth('#efe0c0'), 10)            # its thumb holds on
    g.ball(x - .02, -.115, .20, .0215, cloth('#efe0c0'), 10)
    g.build()
    light('POINT', (x - .3, -.9, .55), 9, '#fff0dc', .2)


# ================================================================================================= an umbrella, a seat, a radio
def umbrella_card(K, i):
    """hangs by its hook: 0 is the rail"""
    x, top = X(K.u), Z(K.y)
    g, blue = G('umbrella'), cloth('#5078e8')
    cane = wood('#b8743c', .4, .35, .1, along='z')
    g.tube([(x + ux(5.8), 0, top - uz(6.6)), (x + ux(5.8), 0, top - uz(3.6)), (x + ux(4.9), 0, top - uz(1.7)), (x + ux(2.9), 0, top - uz(.8)), (x + ux(.9), 0, top - uz(1.7)), (x, 0, top - uz(3.6)), (x, 0, top - uz(11))],
           .033, cane, 12)
    g.ball(x + ux(5.8), 0, top - uz(6.8), .038, brass(), 10)
    g.tube([(x, 0, top - uz(9.0)), (x, 0, top - uz(10.4))], .046, brass(), 12)

    def furled(u, v):
        t = 2 * math.pi * u
        q = (.050 + .075 * math.sin(math.pi * min(1., v * 1.15) ** .8)) * (1 - .78 * v ** 3)
        w = 1 + .22 * abs(math.sin(4 * t + v * 5.0))
        return x + q * w * math.cos(t), q * w * math.sin(t), top - uz(10.2) - uz(27.0) * v
    g.sheet(furled, 64, 26, blue)
    g.tube([(x, 0, top - uz(36.6)), (x, 0, top - uz(40.2))], [.020, .009], steel(), 8)
    z = top - uz(17.5)
    g.tube(loop(x, z, .128, .026, -.0, 180, 360, 12), .014, flat('#f0c040', .5), 6)
    g.build()
    g = G('peg')                                                            # somebody has put up a hook for it
    g.ball(x + ux(2.9), -.02, top - uz(2.9), .034, brass(), 10)
    g.build()
    c = G('card')
    w, h, z1 = ux(7.0), uz(11.2), top - uz(18.6)
    c.box(x - w, x + w, -.165, -.150, z1 - h, z1, flat('#fff3d2', .8))
    c.box(x - w, x + w, -.168, -.165, z1 - .022, z1, flat('#e8483c', .8))
    c.tube([(x - .06, -.158, z1 - .02), (x + .02, -.13, z + .02), (x + .06, -.158, z1 - .02)], .006, flat('#fff3d2', .8), 5)
    c.build()
    words('TAKE', x, -.170, z1 - h * .30, h * .43, INK, BEB, w=w * 1.7)
    words('IT.', x, -.170, z1 - h * .75, h * .43, '#b01c20', BEB, w=w * .95)
    light('POINT', (x - .3, -1.0, top - uz(18)), 7, '#fff0dc', .2)


def folding_seat(K, i):
    """a garden chair turned to the fire, so that one can see who it is kept for"""
    x = X(K.u)
    with grab() as made:
        g, w = G('seat'), ux(8.8)
        m, st = paint('#58b896', .4, .35, .2, under='#e0c090'), steel()
        for y in (-.21, .21):
            g.tube([(-w, y, 0), (w * .84, y, .63)], .024, m, 8)
            g.tube([(w, y, 0), (-w * .60, y, .60), (-w * .98, y, uz(34.5))], .024, m, 8)
            g.ball(.0, y - .025, .315, .032, st, 8)
        for a, z in ((-w * .8, .12), (w * .8, .12)):
            g.tube([(a, -.21, z), (a, .21, z)], .016, m, 6)
        slat = [wood(c, .45, .3, .1, along='y') for c in ('#f6c65a', '#f6e8c4')]
        for j in range(6):
            a = -w * .66 + j * w * .262
            g.box(a, a + w * .225, -.27, .27, .615, .648, slat[j % 2])
        back = lambda z: -w * .60 - (z - .60) / (uz(34.5) - .60) * w * .38
        for j, z in enumerate((.80, .93, 1.06, 1.19)):
            g.slab([(back(z) + .02, z), (back(z) + .05, z), (back(z + .10) + .05, z + .10), (back(z + .10) + .02, z + .10)], -.265, .265, slat[j % 2])
        g.build()
        c, cx, cy = G('cup'), w * .22, -.05
        s = 1.25
        c.lathe([(.050 * s, 0), (.066 * s, .02), (.074 * s, .15), (.067 * s, .15), (.060 * s, .03), (0, .03)], cx, cy, .650, flat('#fff8ea', .25), 20)
        c.lathe([(0, .13), (.066 * s, .13)], cx, cy, .650, flat('#4a2818', .2), 18)
        c.lathe([(.0725 * s, .055), (.0755 * s, .10)], cx, cy, .650, flat('#e0483c', .3), 20)
        c.tube([(cx + .068 * s, cy - .03, .775), (cx + .12 * s, cy - .05, .77), (cx + .12 * s, cy - .05, .71), (cx + .064 * s, cy - .03, .69)], .015, flat('#fff8ea', .25), 8)
        for q in range(2):                                                                                                   # still warm
            c.tube([(cx - .025 + q * .05 + .022 * math.sin(t * 1.4 + q), cy, .83 + t * .04) for t in range(6)], [.004, .010, .013, .011, .007, .002], flat('#f8f4f8', .9), 6)
        c.build()
    bpy.context.view_layer.update()
    M = Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(math.radians(-38), 4, 'Z') @ Matrix.Scale(.87, 4)
    for o in made:
        o.matrix_world = M @ o.matrix_world
    light('POINT', (x + .5, -1.1, 1.1), 9, '#fff0dc', .25)


def radio_hanger(K, i):
    x, g = X(K.u), G('radio')
    w, h, d = ux(10.4), uz(14.4), .11
    red, cr = paint('#d8493c', .28, .25, .15, under='#f0c8a0'), flat('#fbeed0', .4)
    g.slab([(x - w + .03, 0), (x + w - .03, 0), (x + w, .03), (x + w, h - .05), (x + w - .05, h), (x - w + .05, h), (x - w, h - .05), (x - w, .03)], -d, d, red)
    g.box(x - w + .03, x + w - .03, -d - .012, -d, .035, h - .04, cr)
    sx, sz, r = x - w * .42, h * .44, .165
    g.lathe([(r, 0), (r, -.018), (r - .02, -.022), (r - .022, -.006), (0, -.004)], sx, -d - .010, sz, flat('#8a5a3a', .6), 28, 'y')
    for q in range(5):
        a = (q - 2) * .058
        hh = math.sqrt(max(0, (r - .024) ** 2 - a * a))
        g.box(sx - hh, sx + hh, -d - .024, -d - .016, sz + a - .012, sz + a + .012, flat('#e8c890', .5))
    dx0, dx1 = x + w * .10, x + w * .88
    g.box(dx0, dx1, -d - .022, -d - .012, h * .56, h * .80, emit('#ffd98a', 2.2, 1.7))
    for q in range(8):
        a = dx0 + (dx1 - dx0) * (q + .7) / 8.4
        g.box(a - .003, a + .003, -d - .025, -d - .022, h * .60, h * (.72 if q % 2 else .67), flat('#5a3418', .8))
    g.box(dx0 + .155, dx0 + .167, -d - .028, -d - .022, h * .57, h * .79, flat('#e02a2a', .5))
    for a, r_ in ((.24, .048), (.70, .060)):
        g.lathe([(r_, 0), (r_, -.03), (r_ * .8, -.04), (0, -.04)], x + w * a, -d - .012, h * .30, flat('#3a2430', .35), 18, 'y')
        g.box(x + w * a - .006, x + w * a + .006, -d - .058, -d - .052, h * .30, h * .30 + r_ * .8, flat('#fbeed0', .5))
    g.tube([(x - w * .86, 0, h - .01), (x - w * .84, 0, h + .10), (x - w * .5, 0, h + .125), (x + w * .1, 0, h + .125), (x + w * .42, 0, h + .10), (x + w * .44, 0, h - .01)], .019, flat('#4a2a30', .5), 8)
    for a in (-.8, .8):
        g.box(x + w * a - .05, x + w * a + .05, -d + .02, d - .02, -.0, .012, flat('#241a2c', .8))
    g.box(x - w * .16, x - w * .02, -d - .016, -d + .02, h - .16, h + .002, flat('#e8d8a0', .5))                                # held by a strip of tape
    # the hanger, bent open, hook up
    wire, tz = metal('#e8edf4', .2, .0, .0, 1.), uz(28.6)
    bx, z0 = x + w * .66, h - .02
    q = [(bx, .02, z0), (bx, .02, z0 + .13), (x - w * .18, .02, z0 + .235), (x - w * .22, .02, z0 + .265), (x - w * .16, .02, z0 + .285), (bx + .015, .02, z0 + .40), (x + w * 1.04, .02, z0 + .275),
         (x + w * 1.06, .02, z0 + .245), (x + w * .99, .02, z0 + .235), (bx, .02, z0 + .14)]
    g.tube(q, .0135, wire, 7)
    g.tube([(bx + .015, .02, z0 + .40), (bx + .015, .02, tz - .06), (bx + .045, .02, tz - .012), (bx + .09, .02, tz - .005), (bx + .122, .02, tz - .045), (bx + .115, .02, tz - .085)], .0135, wire, 7)
    g.ball(bx, -.02, z0 + .03, .034, flat('#3a78c8', .6), 10)                                                                       # and a knob of tape so it stays
    g.build()


R_ = 'oq_kettle'
S_ = dict(room=R_, u=700, y=214, den=4)
THINGS = dict(
    tin_dollar=dict(S_, fn=tin_dollar, cell=(-13, 13, -28, 5), den=5),
    laid_table=dict(S_, fn=laid_table, cell=(-38, 38, -46, 8)),
    bulb_heap=dict(S_, fn=bulb_heap, cell=(-34, 34, -26, 8)),
    gate_lever=dict(S_, fn=gate_lever, cell=(-13, 30, -42, 6), frames=2),
    tin_lantern=dict(S_, fn=tin_lantern, y=140, cell=(-11, 11, -5, 19), den=5),
    gloves_nine=dict(S_, fn=gloves_nine, y=182 + 32, cell=(-9, 9, -17, 5), frames=9, den=6),
    gloves_two=dict(S_, fn=gloves_two, cell=(-12, 12, -18, 5), den=6),
    umbrella_card=dict(S_, fn=umbrella_card, y=150, cell=(-13, 13, -4, 45)),
    star_switch=dict(S_, fn=star_switch, cell=(-10, 10, -23, 5), frames=2, den=5),
    folding_seat=dict(S_, fn=folding_seat, cell=(-19, 19, -42, 8)),
    radio_hanger=dict(S_, fn=radio_hanger, cell=(-16, 18, -36, 6)))
