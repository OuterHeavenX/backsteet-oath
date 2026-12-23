"""The luggage and the people of Line 4 (make.py thing line [names]): what rolls, hangs, sleeps and is left behind in the tunnels. Light of ul_station.
scripts/after/line_props.gd, stop_*.gd, landing.gd and the scene of the hatch move them about. Foot in the middle of the lower edge, unless a line says otherwise.

trunk_a, _b, _c    brown with a domed lid, green, red: other labels on each. trunk_cart: five of them and a hatbox on a trolley
hatbox             0 rose, 1 mint, 2 sky, 3 cream. hatbox_open: lid up, sides out, flat
mail_sack, tea_urn (4: steam), barrier_wait, turnstile (4: the cross goes round by a quarter of its way), bucket (2: stands, tipped), cloth
sleeper_*          a bench 46 wide and an inspector: 0 asleep, 1 bolt upright. The people are drawn anew by the character generator (sprites.sharp), sharp as in the photographs
signal_lamp        0 red, 1 amber, 2 green, all three lit. lever_*: 0 upright, 1 half, 2 pulled (to the right)
ticket_up          (middle) 0 a ticket with a red stub, 1 a dark slip with a question mark
rope_ladder        let down along the wall
hatch_lid          light of int_records. Anchor: middle of the NEAR edge of the hole, (440, 243) in that room, its hinges are at y 221: 0 shut, 1 half, 2 against the shelf;
                   the last one lies exactly over the lid that the state "hatch" of the room paints
find_*             (middle) ten things of ten people
line_phone         (lower middle of the shelf with its brackets) 0 hangs, 1, 2 rings, 3 the receiver is off
notice_paper       (middle), triangle (upper end of the string; 0 still, 1 struck), pier_stone (middle of the upper face)
mole_hole, earth_heap, deck_chair (0 behind her, 1 before her; 4 above the lower edge), blanket_lap, party_cake (the wick ends 48 above the ground)"""
import contextlib
import math
import os
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector, noise
from PIL import Image, ImageDraw, ImageFilter

from kit import art2d
from kit import under as ul
from kit.arch import *
from scn import geo, sprites
from scn.all import *
from things.pier import leaf_, mid, rough_paper

M, H = 1 / 28., 1 / 26.63                                               # a screen unit in metres: across, upwards
INK, CREAM, RED = '#241a2c', '#f6ecd2', '#c8342c'


# ================================================================================================ tools
class At:
    """the place of a thing in metres: x(u) across, z(h) up from its foot, y(d) d metres behind it"""
    def __init__(s, K, up=False, d=-.4):
        s.X, s.Y = X(K.u), d if up else D(K.y)
        s.Z = Z(K.y, d) if up else 0.

    def x(s, u):
        return s.X + u * M

    def z(s, h):
        return s.Z + h * H

    def y(s, d):
        return s.Y + d

    def p(s, u, h, d=0.):
        return s.x(u), s.y(d), s.z(h)


def lamp(a, h=10., power=20, c='#ffe6c4', size=.6, dx=-1., dy=-2.2, dz=1.5):
    """a soft lamp for something small, from the left in front of it"""
    q = light('AREA', (a.X + dx, a.Y + dy, a.z(h) + dz), power, c, size, (math.radians(52), 0, math.radians(-24 if dx < 0 else 24)), size)
    q.visible_glossy = False


def dry(c, rough=.6):
    """plain paint with a breath of its own light: it keeps its color down here"""
    s = mats.Sh('dry')
    return s.pbr(s.hue(lin(c), .07, 2.5), rough, emit=lin(c), estr=.10)


dry = mats.cached(dry)
gold = lambda: dry('#e8b450', .35)
iron_ = lambda: dry('#3a3c4a', .5)
steel_ = lambda: dry('#aab2c0', .35)


def pic(path, a, u, h, w, t, d=-.01, rot=0., glow=.12, name='card sharp noink'):
    return card(path, a.x(u), a.z(h), w * M, t * H, y=a.y(d), glow=glow, rot=rot, name=name)


@ul.drawn
def words(lines, c=CREAM, w=300, h=100, bg=None, font='BebasNeue', edge=None, rnd=0):
    """lines = ((text, middle x, middle y, size, color or None, width or None, rot) ..) on nothing or on a plate"""
    p = ul.Pen(w, h)
    if bg:
        p.rect(2, 2, w - 2, h - 2, bg, rnd, edge, 6 if edge else 0)
    for l in lines:
        t, x, y, s, k, m, r = (tuple(l) + (None,) * 7)[:7]
        p.text(t, font, s, x, y, k or c, m, rot=r or 0)
    return p.done()


def loop(g, c, r, t, mat, ax='y', n=20, ry=None):
    """a ring of round wire: c its middle, r its radius, t the wire; ax = the axis it goes round"""
    q = []
    for k in range(n + 1):
        p, s = r * math.cos(k * 2 * math.pi / n), (ry or r) * math.sin(k * 2 * math.pi / n)
        q.append({'y': (c[0] + p, c[1], c[2] + s), 'z': (c[0] + p, c[1] + s, c[2]), 'x': (c[0], c[1] + p, c[2] + s)}[ax])
    g.tube(q, t, mat, 6, caps=False)


def wheel(g, x, y, r, tyre, disc, w=.05):
    g.lathe([(r * .74, -w), (r, -w), (r, 0), (r * .74, 0)], x, y, r, tyre, 24, 'y')
    g.lathe([(0, -w * .7), (r * .76, -w * .7), (r * .76, 0)], x, y, r, disc, 24, 'y')
    g.lathe([(0, -w * 1.5), (r * .24, -w * 1.5), (r * .24, 0)], x, y, r, gold(), 12, 'y')


# ================================================================================================ luggage
TRUNKS = dict(a=('#9a5a30', '#d8a060', '#6a3820'), b=('#4c9a68', '#e8c888', '#2c5c42'), c=('#c43c34', '#e8c070', '#7a2024'))


def trunk(a, u, h, w, t, dp, kind='a', d=0., small=False, plain=False, name='trunk'):
    """a trunk w x t units, dp metres deep, its front d metres behind the foot, h units over the ground"""
    c, trim, dark = TRUNKS[kind] if kind in TRUNKS else kind
    g = G(name)
    x0, x1, y0, z0, zt = a.x(u - w / 2), a.x(u + w / 2), a.y(d), a.z(h), a.z(h + t)
    body, tr, dk, br = dry(c, .55), dry(trim, .5), dry(dark, .6), gold()
    dome = kind == 'a'
    zl = z0 + (zt - z0) * (.60 if dome else .70)
    g.box(x0, x1, y0, y0 + dp, z0, zl - .012, body)
    g.box(x0 + .015, x1 - .015, y0 + .02, y0 + dp - .01, zl - .02, zl + .01, flat('#1c1018', .8))
    if dome:
        n, q = 9, []
        for k in range(n + 1):
            f = math.pi * k / n
            q.append((y0 + dp / 2 - math.cos(f) * dp / 2, zl + .01 + math.sin(f) ** .8 * (zt - zl - .01)))
        prof = q[::-1]
        g.prism(prof, x0, x1, body, True)
        for s in (.16, .5, .84):                                        # ribs of wood over the lid
            xm = x0 + (x1 - x0) * s
            g.prism([(y0 + dp / 2 + (y - y0 - dp / 2) * 1.045, zl + .01 + (z - zl - .01) * 1.07) for y, z in prof], xm - .036, xm + .036, tr if s != .5 else dk, True)
    else:
        g.box(x0, x1, y0, y0 + dp, zl + .01, zt, body)
        for z in (zl + .035, zt - .035):
            g.box(x0 - .006, x1 + .006, y0 - .014, y0 + .02, z - .026, z + .026, tr)
        g.box(x0 - .008, x1 + .008, y0 + .02, y0 + dp * .5, zt - .01, zt + .012, tr)
    g.box(x0 - .006, x1 + .006, y0 - .014, y0 + .02, z0, z0 + .055, tr)
    g.box(x0 - .006, x1 + .006, y0 - .014, y0 + .02, zl - .062, zl - .014, tr)
    for s in ((.16, .84) if not small else (.2, .8)):                   # straps or slats on the front
        xm = x0 + (x1 - x0) * s
        g.box(xm - .036, xm + .036, y0 - .024, y0 + .01, z0 + .004, (zl - .012) if dome else zt + .016, tr if dome else dk)
        if not dome:
            g.box(xm - .036, xm + .036, y0 - .02, y0 + dp + .01, zt, zt + .022, dk)
            g.box(xm - .044, xm + .044, y0 - .036, y0 - .02, zl - .10, zl - .03, br)
    for x in (x0, x1):                                                  # brass on every corner
        for z in (z0 + .036, zl - .05 if dome else zt - .032):
            g.box(x - .03, x + .03, y0 - .032, y0 + .05, z - .036, z + .036, br)
    xm = (x0 + x1) / 2
    g.box(xm - .055, xm + .055, y0 - .034, y0 + .01, zl - .115, zl + .075, br)
    g.ball(xm, y0 - .036, zl - .045, .018, dk, 8)
    g.tube([(x1 + .004, y0 + dp * .28, zl - .10), (x1 + .045, y0 + dp * .28, zl - .15), (x1 + .045, y0 + dp * .72, zl - .15), (x1 + .004, y0 + dp * .72, zl - .10)], .020, dk, 7)
    g.build()


def trunk_a(K, i, a=None):
    """brown: it has been everywhere"""
    a = a or At(K)
    trunk(a, 0, 0, 25, 18.5, .46, 'a')
    pic(words((('ROOM 4', 100, 38, 58, '#f8f0dc', 180), ('SEA VIEW', 100, 80, 28, '#f0c850', 170)), w=200, h=104, bg='#28508c', edge='#f0e4c0', rnd=10), a, -4.0, 5.2, 9.6, 5.8, -.03, .09)
    pic(ul.ul_plate('4', bg='#f0c850', fg='#a02c24', w=120, h=120, round_=True), a, 5.2, 5.3, 6.0, 6.0, -.031, -.1)
    lamp(a, 8, 17)


def trunk_b(K, i):
    """green: it knows its manners"""
    a = At(K)
    trunk(a, 0, 0, 25.4, 17.6, .46, 'b')
    pic(words((('THIS SIDE UP', 180, 42, 62, None, 344),), '#28503a', 360, 84, '#f4e8c4', edge='#28503a'), a, 0, 5.3, 13.6, 4.8, -.03, math.pi + .05)
    lamp(a, 8, 17)


def trunk_c(K, i):
    """red: somebody has looked inside"""
    a = At(K)
    trunk(a, 0, 0, 25.4, 17.6, .46, 'c')
    pic(words((('FRAGILE', 150, 52, 92, RED, 280),), RED, 300, 100, '#fdf6e4', edge=RED), a, .4, 5.4, 13.4, 5.6, -.030, -.04)
    g = G('string sharp')                                               # and a sock that did not want to stay in
    g.sheet(lambda u, v: (a.x(5.6 + 3.0 * u + .5 * math.sin(v * 5)), a.y(-.05 - .03 * math.sin(u * 3.1)), a.z(13.2 - 5.4 * v)), 6, 8, dry('#f4e8d0', .9))
    g.sheet(lambda u, v: (a.x(5.55 + 3.1 * u + .5 * math.sin((.55 + v * .22) * 5)), a.y(-.058 - .03 * math.sin(u * 3.1)), a.z(13.2 - 5.4 * (.55 + v * .22))), 6, 3, dry('#3a78b8', .9))
    g.build()
    lamp(a, 8, 17)


def drum(g, x, y, z0, z1, r, mats_, n=32, top=None, ry=None):
    """an upright box of cardboard, one material after the other round its side"""
    ry = ry or r
    q = [(x + r * math.cos(k * 2 * math.pi / n), y + ry * math.sin(k * 2 * math.pi / n)) for k in range(n)]
    for k in range(n):
        a, b = q[k], q[(k + 1) % n]
        g.poly([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], mats_[k % len(mats_)], True)
    if top:
        g.poly([(*p, z1) for p in q], top)


PASTEL = (('#f08aa4', '#ffe4e4', '#b83058'), ('#6ed0a8', '#e8fbe8', '#207a60'), ('#6cb4ec', '#eaf6ff', '#2860a8'), ('#f2dca0', '#fff8e0', '#c83c34'))


def hatbox_(a, i, u=0., h=0., k=1., d=0., tag=True):
    c, pale, rib = PASTEL[i % 4]
    g, r = G('hatbox'), 8.3 * M * k
    x, y, z = a.x(u), a.y(d) + r, a.z(h)
    A, B, R_ = dry(c, .7), dry(pale, .7), dry(rib, .5)
    side = ([A, A, B, B], [A], [A, A, A, B], [A, A, A, A])[i % 4]
    drum(g, x, y, z, z + 7.6 * H * k, r * .94, side, 32)
    if i % 4 == 1:                                                      # dots
        for row in range(2):
            for s in range(9):
                t = math.pi + (s + .5 * row + .25) * math.pi / 9
                g.ball(x + r * .95 * math.cos(t), y + r * .95 * math.sin(t), z + (2.2 + 3.2 * row) * H * k, 1.0 * M * k, B, 10)
    if i % 4 == 3:
        drum(g, x, y, z + 1.0 * H * k, z + 2.4 * H * k, r * .955, [R_], 32)
        drum(g, x, y, z + 5.2 * H * k, z + 6.6 * H * k, r * .955, [R_], 32)
    zt = z + 10.6 * H * k
    drum(g, x, y, z + 7.2 * H * k, zt, r * 1.03, [B], 32, B)
    drum(g, x, y, z + 7.2 * H * k, z + 8.1 * H * k, r * 1.045, [R_], 32)
    for t in (0, math.pi / 2):                                          # the ribbon over the lid, and its bow
        g.poly([(x + r * 1.04 * math.cos(t + q) * s, y + r * 1.04 * math.sin(t + q) * s, zt + .004 + .002 * t) for s in (1, -1) for q in (-.13, .13)], R_)
    b = zt + .05
    for s in (-1, 1):
        n = 12
        g.tube([(x + s * (.012 + .125 * k * math.sin(math.pi * q / n)), y - .02 * math.sin(2 * math.pi * q / n), b + .085 * k * math.sin(2 * math.pi * q / n) + .06 * k * math.sin(math.pi * q / n))
                for q in range(n + 1)], .020 * k, R_, 6)
        g.tube([(x, y - .02, b), (x + s * .07 * k, y - .10 * k, b - .02), (x + s * .12 * k, y - r * .9, zt + .01)], [.020 * k, .022 * k, .012 * k], R_, 6)
    g.ball(x, y - .02, b, .036 * k, R_, 10)
    g.build()
    if tag:
        pic(words((('HATS', 100, 42, 76, rib, 180),), rib, 200, 84, '#fffaf0', edge=rib, rnd=36), a, u, h + 3.9 * k, 9.4 * k, 4.6 * k, d - .03, 0)


def hatbox(K, i):
    a = At(K)
    hatbox_(a, i)
    lamp(a, 8, 16)


def hatbox_open(K, i):
    """0 the lid goes up, 1 the sides fall out, 2 flat, with its tissue paper"""
    a = At(K)
    c, pale, rib = PASTEL[0]
    A, B, R_ = dry(c, .7), dry(pale, .7), dry(rib, .5)
    g, r, y0 = G('burst box'), 8. * M, .30
    x, y = a.x(0), a.y(y0)
    n, lean = 8, (.18, .85, 1.48)[i]
    g.lathe([(0, 0), (r * .94, 0), (r * .94, .02), (0, .02)], x, y, .004, B, 28)
    for k in range(n):                                                  # eight staves
        t0, t1 = 2 * math.pi * (k + .04) / n, 2 * math.pi * (k + .96) / n
        l = 7.6 * H * (1. - .10 * (k % 3) * (i > 0)) * (1, .95, .72)[i]
        f = lean + .10 * math.sin(k * 2.4) * (i > 0)
        q = []
        for t in (t0, (t0 + t1) / 2, t1):
            q.append(((x + r * .94 * math.cos(t), y + r * .94 * math.sin(t), .018),
                      (x + (r * .94 + l * math.sin(f)) * math.cos(t), y + (r * .94 + l * math.sin(f)) * math.sin(t), .018 + l * math.cos(f))))
        for (p0, p1), (p2, p3) in zip(q, q[1:]):
            g.poly([p0, p2, p3, p1], (A, B)[k % 2], True)
    w = dry('#fffdf4', .9)                                              # tissue paper
    rr = random.Random(5)
    for k in range(7 + 2 * i):
        t, s = rr.uniform(0, 6.28), rr.uniform(.05, .20) * (1, 1.2, 1.3)[i]
        cx, cy, z, e = x + s * math.cos(t), y + s * .8 * math.sin(t), (.20, .12, .05)[i] + rr.uniform(0, .05), rr.uniform(.05, .08)
        g.poly([(cx - e, cy - .02, z), (cx + e * .3, cy - .05, z - .02), (cx + e, cy + .02, z + .05), (cx - e * .1, cy + .03, z + e * 1.3)], w)
    g.build()
    g = G('lid')
    lx, lz, ly, tl = ((1.0, 13.6, .1, .32), (6.6, 11.8, -.05, 1.05), (7.4, .35, -.16, .10))[i]
    o = Vector((a.x(lx), a.y(ly) + (.15 if i < 2 else .05), a.z(lz)))
    m, v = 26, []
    ax, ay = Vector((math.cos(tl), 0, -math.sin(tl))), Vector((0, 1, 0)) if i == 2 else Vector((math.sin(tl) * .35, .94, .2)).normalized()
    nn = ax.cross(ay).normalized()
    nn = nn if nn.z > 0 else -nn
    ring = lambda s, z: [tuple(o + (ax * math.cos(q * 2 * math.pi / m) + ay * math.sin(q * 2 * math.pi / m)) * r * s + nn * z) for q in range(m)]
    lo, up = ring(1.03, 0), ring(1.03, 2.7 * H)
    for q in range(m):
        g.poly([lo[q], lo[(q + 1) % m], up[(q + 1) % m], up[q]], R_ if q % 13 == 0 else B, True)
    g.poly(up, B)
    g.poly([tuple(Vector(p) - nn * .004) for p in lo][::-1], A)
    top = o + nn * (2.7 * H + .006)
    for e, f in ((ax, ay), (ay, ax)):
        g.poly([tuple(top + e * r * s1 + f * r * .13 * s2) for s1, s2 in ((-1, -1), (1, -1), (1, 1), (-1, 1))], R_)
    for s in (-1, 1):
        g.ball(*(top + ax * .06 * s + nn * .03), .05, R_, 10, rz=.035)
    if i:                                                               # a ribbon that has let go
        g.tube([(a.x(-9 - i), a.y(-.12), .03), (a.x(-7), a.y(-.16), .09), (a.x(-5), a.y(-.12), .04), (a.x(-2.5), a.y(-.18), .10)], .018, R_, 6)
    g.build()
    lamp(a, 8, 16)


def trunk_cart(K, i):
    """a trolley of the lost property office: five trunks, one hatbox, and nobody can reach the second one"""
    a = At(K)
    g = G('cart')
    wd, ir = dry('#b8804a', .6), dry('#2f6a5a', .5)
    g.box(a.x(-27), a.x(27), a.y(.02), a.y(.72), a.z(6.6), a.z(9.), wd)
    g.box(a.x(-27.6), a.x(27.6), a.y(-.01), a.y(.04), a.z(6.0), a.z(8.0), ir)
    for u in (-19, 19):
        g.box(a.x(u - 2), a.x(u + 2), a.y(.10), a.y(.6), a.z(3.5), a.z(6.4), ir)
        wheel(g, a.x(u), a.y(.55), 3.9 * H, iron_(), dry('#e0a838', .5))
        wheel(g, a.x(u), a.y(.06), 4.0 * H, iron_(), dry('#e0a838', .5))
    for d in (.06, .66):                                                # the handle at its left end
        g.tube([a.p(-26.4, 8, d), a.p(-27.4, 28, d), a.p(-28.6, 31, d)], .034, ir, 8)
    g.tube([a.p(-28.6, 31, .06), a.p(-28.6, 31, .66)], .040, dry(RED), 8)
    g.tube([a.p(-27, 19, .06), a.p(-27, 19, .66)], .028, ir, 8)
    g.build()
    trunk(a, -11.6, 9.0, 25, 14.5, .52, 'b', .10, True, name='trunk one')
    trunk(a, 13.6, 9.0, 24, 13.0, .52, ('#3f6ca8', '#e8c88a', '#243f70'), .10, True, name='trunk two')
    trunk(a, -8.0, 23.8, 21, 12.6, .46, 'c', .12, True, name='trunk three')
    trunk(a, 13.4, 22.2, 19, 11.2, .44, 'a', .12, True, name='trunk four')
    trunk(a, -10.4, 36.6, 13, 6.6, .36, ('#e0a44a', '#8a4a2c', '#6a3420'), .16, True, name='trunk five')
    hatbox_(a, 0, 13.6, 33.6, .66, .14, False)
    pic(words((('LOST', 90, 38, 62, None, 160), ('PROPERTY', 90, 80, 34, None, 160)), '#f8f0dc', 180, 104, '#a82c28', edge='#f8f0dc'), a, -11.6, 14.0, 8.6, 5.2, .06)
    pic(words((('FOUND', 90, 38, 62, None, 160), ('PROPERTY', 90, 80, 34, None, 160)), '#28503a', 180, 104, '#f4e8c4', edge='#28503a'), a, 13.6, 13.4, 8.4, 5.0, .06, .05)
    lamp(a, 26, 44, size=1.)


def mail_sack(K, i):
    """CITY MAIL: a full canvas sack, tied, lying on its fat side"""
    a = At(K)
    can, rope = dry('#d6c296', .95), dry('#8a5a34', .9)

    def body(u, v, k=1.):
        t = 2 * math.pi * u
        f = math.sin(math.pi * min(v * 1.08, 1.) ** .74) ** .52 if v < .92 else 0
        w = [1.02, 1.08, 1.0, .82, .52, .24, .15, .24][min(int(v * 7), 7)]
        w0, w1 = [.80, 1.04, 1.06, .97, .80, .52, .22, .16, .30][int(min(v, .999) * 8)], [.80, 1.04, 1.06, .97, .80, .52, .22, .16, .30][int(min(v, .999) * 8) + 1]
        w = w0 + (w1 - w0) * (min(v, .999) * 8 % 1)
        r = 11.2 * M * w * (1 + .035 * math.sin(5 * t + 9 * v) + .02 * math.sin(11 * t))
        return a.x(-.3 + 2.2 * v ** 2) + k * r * math.cos(t), a.y(.24) + k * r * .72 * math.sin(t), a.z(18.6 * v ** .92)
    g = G('sack')
    g.sheet(lambda u, v: body(u, v), 48, 26, can)
    for q in range(3):
        g.tube([body(k / 20, .855 + .013 * q, 1.18) for k in range(21)], .019, rope, 6)
    g.tube([body(.72, .87, 1.2), a.p(4.4, 13.4, -.06), a.p(8.0, 11.6, -.16)], .015, rope, 6)
    g.box(a.x(7.0), a.x(9.4), a.y(-.18), a.y(-.17), a.z(8.4), a.z(11.8), dry(CREAM, .8))
    g.build()
    p = words((('CITY', 200, 74, 118, None, 330), ('MAIL', 200, 176, 118, None, 330)), '#2a4a86', 400, 250)
    leaf_(p, lambda u, v: body(.545 + .41 * u, .10 + .50 * v, 1.018), 20, 14, name='leaf sharp noink', glow=.08)
    lamp(a, 8, 17)


@ul.drawn
def steam_png(i, w=200, h=260):
    im = Image.new('RGBA', (w, h), (244, 246, 250, 0))
    al = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(al)
    for k in range(4):
        t = (k + i / 4.) / 4.
        x, y, r = w * (.5 + .16 * math.sin(t * 7.5) * (.4 + t)), h * (.93 - .80 * t), 17 + 30 * t
        lay = Image.new('L', (w, h), 0)
        ImageDraw.Draw(lay).ellipse((x - r, y - r * .9, x + r, y + r * .9), fill=int(215 * (1 - t) ** .7))
        al = Image.fromarray(np.maximum(np.asarray(al), np.asarray(lay)))
    im.putalpha(al.filter(ImageFilter.GaussianBlur(5)))
    return im


def tea_urn(K, i):
    """Mrs. Finch's urn: polished every day, and mugs for whoever comes"""
    a = At(K)
    g = G('urn')
    gr, cu, br = dry('#2f7a64', .5), mats.pbr_copper if hasattr(mats, 'pbr_copper') else dry('#e07a44', .3), gold()
    g.box(a.x(-10.6), a.x(10.6), a.y(.0), a.y(.46), a.z(5.0), a.z(6.6), gr)
    g.box(a.x(-10.9), a.x(10.9), a.y(-.02), a.y(.48), a.z(12.6), a.z(14.0), gr)
    for u in (-10, 10):
        for d in (.02, .42):
            g.tube([a.p(u, 3.4, d), a.p(u, 14, d)], .030, gr, 8)
    for u in (-7.6, 7.6):
        wheel(g, a.x(u), a.y(.42), 2.7 * H, iron_(), br, .04)
        wheel(g, a.x(u), a.y(.03), 2.8 * H, iron_(), br, .04)
    g.tube([a.p(10, 14, .04), a.p(11.7, 20, .04), a.p(11.7, 20, .40), a.p(10, 14, .40)], .026, gr, 8)
    x, y, R = a.x(-1.2), a.y(.23), 6.5 * M
    pr = [(0, 0), (R * .86, 0), (R * .86, 1.0 * H), (R * .72, 1.6 * H), (R * .98, 3.0 * H), (R, 12.6 * H), (R * .92, 13.6 * H)]
    g.lathe(pr, x, y, a.z(14.0), cu, 32)
    g.lathe([(R * 1.03, 0), (R * 1.03, .8 * H)], x, y, a.z(17.4), br, 32)
    g.lathe([(R * 1.06, 0), (R * 1.06, .7 * H), (R * .8, 1.9 * H), (R * .3, 2.6 * H), (0, 2.7 * H)], x, y, a.z(27.0), br, 32)
    g.ball(x, y, a.z(30.4), .038, dry(INK), 10)
    for s in (-1, 1):
        g.tube([(x + s * R * .98, y, a.z(25.4)), (x + s * R * 1.30, y, a.z(25.2)), (x + s * R * 1.30, y, a.z(21.6)), (x + s * R * .98, y, a.z(21.4))], .022, br, 7)
    f = y - R
    g.tube([(x, f + .02, a.z(18.6)), (x, f - .09, a.z(18.6)), (x, f - .09, a.z(17.0))], .026, br, 8)
    g.box(x - .012, x + .012, f - .10, f - .08, a.z(18.8), a.z(20.4), dry(INK))
    g.ball(x, f - .09, a.z(20.5), .028, dry(RED), 8)
    for u, c in ((7.0, '#f4ead4'), (9.4, '#e8665a')):                   # two mugs above, three below
        g.lathe([(.040, 0), (.046, .09), (.036, .09), (.034, .02)], a.x(u), a.y(.10), a.z(14.0), dry(c, .4), 14)
    for u, c in ((-7.6, '#6cb4ec'), (-4.4, '#f4ead4'), (-1.2, '#f0c050')):
        g.lathe([(.045, 0), (.050, .10), (.040, .10), (.036, .02)], a.x(u), a.y(.10), a.z(6.6), dry(c, .4), 14)
    g.lathe([(0, 0), (.11, 0), (.12, .02)], a.x(5.2), a.y(.14), a.z(6.6), dry('#fdf6e4', .4), 18)
    for k in range(3):
        g.ball(a.x(4.0 + 2.2 * (k % 2) + .6 * (k // 2)), a.y(.12 + .03 * k), a.z(7.9 + 1.5 * (k // 2)), .052, dry('#e0964a', .7), 10, rz=.040)
    g.build()
    p = words((('TEA', 100, 50, 96, None, 180),), '#a02c24', 200, 100, '#fdf6e4', edge='#a02c24')
    pic(p, a, -1.2, 23.6, 9.2, 4.9, -.075, glow=.15)
    q = pic(steam_png(i), a, -1.2, 36.4, 11, 13.5, .22, glow=.55, name='card steam noink')
    q.visible_shadow = False
    lamp(a, 18, 24)


def barrier_wait(K, i):
    """it stands by itself. It has done so for years"""
    a = At(K)
    g = G('barrier')
    w, r, b = dry('#f6eedc', .5), dry(RED, .5), dry('#4a5068', .5)
    for u in (-17, 17):
        for d in (-.02, .30):
            g.tube([a.p(u - 1.2, 0.6, d - (.12 if d < .1 else -.12)), a.p(u, 20.5, .10)], .040, b, 8)
        g.tube([a.p(u, 7, .0 - .06), a.p(u, 7, .30)], .024, b, 6)
        g.lathe([(.05, 0), (.075, .03), (.075, .09), (.05, .12), (0, .13)], a.x(u), a.y(.10), a.z(20.6), dry('#f0b030', .3), 14)
    n = 7
    for z0, z1 in ((13.0, 20.0), (5.4, 9.0)):
        sk = 3. if z1 > 12 else 1.6
        lo, hi = -21.6, 21.6
        for k in range(-1, n + 1):
            q0, q1 = lo + (hi - lo) * k / n, lo + (hi - lo) * (k + 1) / n
            c = [max(lo, min(hi, v)) for v in (q0 - sk, q1 - sk, q1 + sk, q0 + sk)]
            if c[1] - c[0] < .01 and c[2] - c[3] < .01:
                continue
            g.slab([(a.x(c[0]), a.z(z0)), (a.x(c[1]), a.z(z0)), (a.x(c[2]), a.z(z1)), (a.x(c[3]), a.z(z1))], a.y(-.06), a.y(-.01), (r, w)[k % 2])
    g.build()
    pic(words((('WAIT', 180, 76, 150, None, 330),), '#f6eedc', 360, 150, '#28304a', edge='#f6eedc', rnd=16), a, 0, 16.4, 22, 9.2, -.09, glow=.18)
    lamp(a, 14, 24, size=.9)


def turnstile(K, i):
    """a cross of four arms on a post; it goes round by itself if one asks it nicely"""
    a = At(K)
    a.X += 2.6 * M                                                      # the post with the sign stands clear of the arms
    g = G('turnstile')
    gn, dk, ok, br = dry('#2f7a64', .45), dry('#1f4a42', .5), dry('#b8783c', .5), gold()
    g.box(a.x(4.5), a.x(18.5), a.y(.12), a.y(.62), 0, a.z(31), gn)
    g.box(a.x(3.8), a.x(19.2), a.y(.08), a.y(.66), 0, a.z(2.6), dk)
    g.box(a.x(3.4), a.x(19.6), a.y(.06), a.y(.68), a.z(31), a.z(33.6), ok)
    for z0, z1 in ((4.4, 13.6),):
        g.box(a.x(6.4), a.x(16.6), a.y(.105), a.y(.12), a.z(z0), a.z(z1), dk)
        for k in range(4):
            g.box(a.x(7.6 + 2.2 * k), a.x(8.6 + 2.2 * k), a.y(.095), a.y(.106), a.z(z0 + .8), a.z(z1 - .8), gn)
    g.lathe([(0, -.05), (3.1 * M, -.05), (3.4 * M, 0)], a.x(11.5), a.y(.30), a.z(36.2), dry('#fdf6e4', .4), 20, 'y')
    g.lathe([(3.1 * M, -.055), (3.7 * M, -.055), (3.7 * M, .04), (0, .04)], a.x(11.5), a.y(.30), a.z(36.2), br, 20, 'y')
    cx, cy, z = -9.4, .32, 23.5
    g.lathe([(3.0 * M, 0), (3.0 * M, .04), (1.5 * M, .07), (1.5 * M, z * H)], a.x(cx), a.y(cy), 0, dk, 20)
    g.lathe([(0, -.075), (2.5 * M, -.075), (3.0 * M, -.03), (3.0 * M, .06), (2.0 * M, .10), (0, .11)], a.x(cx), a.y(cy), a.z(z), br, 22)
    for k in range(4):
        t = math.radians(-20 + 22.5 * i + 90 * k)
        l = 12.4 * M
        e = (a.x(cx) + l * math.cos(t), a.y(cy) + l * math.sin(t), a.z(z) + .01)
        g.tube([(a.x(cx), a.y(cy), a.z(z) + .01), e], .036, steel_(), 10)
        g.ball(*e, .066, dry(RED, .4), 12)
    g.build()
    pic(ul.ul_plate('4', bg='#fdf6e4', fg='#28304a', w=120, h=120, round_=True, chips=0.), a, 11.5, 36.2, 5.6, 5.6, .24)
    pic(words((('ONE AT', 130, 42, 66, None, 240), ('A TIME', 130, 104, 66, None, 240)), '#28304a', 260, 144, '#f4e8c4', edge='#28304a'), a, 11.5, 11.0, 12.4, 10.6, .09, glow=.15)
    lamp(a, 20, 26)


# ================================================================================================ the sleepers
def figure(cid, anim, pose, part='all', rot=0., den=6):
    """(png, foot x, foot y, w, h in units): a figure drawn anew; part = body or cap (taken off by lifting it far above the head), rot = degrees to the left"""
    pose = dict(pose)
    if part != 'all':
        pose.update(cap_at=(0., -5.2, 0.), bounds=(-34., -118., 36., 9.))
    old, sprites.SHARP = sprites.SHARP, den
    try:
        im, ox, oy, dn = sprites.sharp(cid, anim, 0, pose)
    finally:
        sprites.SHARP = old
    if part != 'all':
        al = np.asarray(im)[..., 3]
        rows = np.where(al.max(1) > 20)[0]
        gap = next((k for k in range(len(rows) - 1) if rows[k + 1] - rows[k] > 2), None)
        if gap is None:
            raise SystemExit(f'{cid}: the cap does not come off')
        cut = (rows[gap] + rows[gap + 1]) // 2
        if part == 'cap':
            im = im.crop((0, 0, im.width, cut))
            im = im.crop(im.getbbox())
            ox, oy = im.width / 2, im.height
        else:
            im, oy = im.crop((0, cut, im.width, im.height)), oy - cut
    if rot:
        c, s, w, h = math.cos(math.radians(rot)), math.sin(math.radians(rot)), im.width, im.height
        px, py = ox - w / 2, oy - h / 2
        im = im.rotate(rot, Image.BICUBIC, True)
        ox, oy = im.width / 2 + px * c + py * s, im.height / 2 - px * s + py * c
    p = os.path.join(sprites.HERE, 'cache', f'line_{cid}_{anim}_{part}_{rot:g}{sprites.changed(pose)}.png')
    from scn.core import CACHE
    p = os.path.join(CACHE, os.path.basename(p))
    im.save(f'{p}.{os.getpid()}', 'PNG')
    os.replace(f'{p}.{os.getpid()}', p)
    return p, ox / dn, oy / dn, im.width / dn, im.height / dn


KS = .93                                                                # they have shrunk a little in forty-nine years, and the bench is small


def show(a, f, u, h, d, flip=False, k=KS):
    """puts a figure() with its foot (or the lower middle of a cap) at u, h, d"""
    p, ox, oy, w, t = f
    dx = (w / 2 - ox) * (-1 if flip else 1) * k
    return card(p, a.x(u + dx), a.z(h + (oy - t / 2) * k), w * k * M, t * k * H, y=a.y(d), glow=.42, flip=flip, rough=.9, name='person sleeper')


SIT = dict(seat=12.2, lean=-3., tilt=-6., expr='surprised', look=(1., -.2), cap_at=(0., -.42, -5.))


def bench(a, arms=True):
    """iron and oak, 46 wide, with a plate"""
    g = G('bench')
    ok, ok2, ir = dry('#c08848', .55), dry('#a8703a', .55), dry('#2c5a50', .5)
    for k in range(3):
        g.box(a.x(-22), a.x(22), a.y(.04 + .13 * k), a.y(.15 + .13 * k), a.z(10.2), a.z(11.3), (ok, ok2)[k % 2])
    for z in (13.6, 17.4, 21.2):
        g.box(a.x(-22), a.x(22), a.y(.47), a.y(.50), a.z(z), a.z(z + 3.0), (ok, ok2)[int(z) % 2])
    for u in (-20.6, 20.6):
        g.tube([a.p(u, .4, .02), a.p(u * .97, 5, .10), a.p(u, 10, .05)], .034, ir, 8)
        g.tube([a.p(u, .4, .60), a.p(u, 10, .46), a.p(u, 24.4, .56)], .034, ir, 8)
        g.box(a.x(u) - .035, a.x(u) + .035, a.y(.03), a.y(.5), a.z(8.8), a.z(10.1), ir)
        if arms:
            g.tube([a.p(u, 10, .05), a.p(u, 15.4, .02), a.p(u, 16.4, .12), a.p(u, 16.4, .5)], .030, ir, 8)
    g.build()


def tin(a, u, h, d):
    """a lunch tin; it belongs to somebody who is awake"""
    g = G('tin')
    g.box(a.x(u - 3.6), a.x(u + 3.6), a.y(d), a.y(d + .16), a.z(h), a.z(h + 4.6), dry('#4a90c0', .4))
    g.box(a.x(u - 3.7), a.x(u + 3.7), a.y(d - .01), a.y(d + .17), a.z(h + 3.0), a.z(h + 3.5), dry('#f0e4c0', .4))
    g.tube([a.p(u - 1.6, h + 4.6, d + .08), a.p(u - 1.3, h + 6.2, d + .08), a.p(u + 1.3, h + 6.2, d + .08), a.p(u + 1.6, h + 4.6, d + .08)], .018, dry(INK), 6)
    g.build()


def mouse(a, u, h, d, up=False):
    """a mouse of the line, off duty; up = on its hind legs, both ears wide"""
    g = G('mouse')
    fur, pink, dk = dry('#a89aa8', .9), dry('#f4a8a8', .8), dry('#1c1420', .3)
    if up:
        g.ball(*a.p(u, h + 2.2, d), 1.8 * M, fur, 14, rz=2.6 * H)
        hd = (u + .7, h + 5.4)
    else:
        g.ball(*a.p(u, h + 1.7, d), 3.2 * M, fur, 16, rz=1.9 * H)
        hd = (u + 2.9, h + 1.9)
    g.ball(*a.p(hd[0], hd[1], d - .02), 1.75 * M, fur, 14)
    g.ball(*a.p(hd[0] + 1.5, hd[1] - .4, d - .02), 1.0 * M, fur, 10)
    g.ball(*a.p(hd[0] + 2.5, hd[1] - .3, d - .02), .55 * M, pink, 8)
    for s, dd in ((-1.1, -.05), (.5, .03)):
        g.ball(*a.p(hd[0] + s, hd[1] + 1.7, d + dd), 1.25 * M, fur, 12)
        g.ball(*a.p(hd[0] + s, hd[1] + 1.7, d + dd - .025), .80 * M, pink, 10)
    if up:
        g.ball(*a.p(hd[0] + .8, hd[1] + .3, d - .075), .5 * M, dk, 8)
        for s in (1.6, 2.2):
            g.tube([a.p(u + .6, h + 3.4, d - .05), a.p(u + s, h + 3.8, d - .07)], .4 * M, pink, 6)
    else:
        g.tube([a.p(hd[0] + .3, hd[1] + .15, d - .08), a.p(hd[0] + .8, hd[1] - .15, d - .085), a.p(hd[0] + 1.3, hd[1] + .15, d - .08)], .20 * M, dk, 5)
    g.tube([a.p(u - 1.6, h + .8, d - .02), a.p(u - 4.6, h + .5, d - .05), a.p(u - 6.0, h + 1.8, d - .05), a.p(u - 7.2, h + 1.0, d - .05)], [.45 * M, .4 * M, .32 * M, .15 * M], pink, 6)
    g.build()


def sleeper_mouse(K, i):
    """number 7, and somebody who trusts him"""
    a = At(K)
    bench(a)
    if i == 0:
        show(a, figure('insp_brawler', 'sleep', dict(seat=12.2)), -1, .4, -.05)
        mouse(a, .2, 47.6, -.08)
    else:
        show(a, figure('insp_brawler', 'sit', SIT), -1, .4, -.05)
        mouse(a, -1.6, 54.4, -.08, True)
    tin(a, -16.6, 11.4, .14)
    lamp(a, 24, 26, size=.9)


@ul.drawn
def paper_png(w=560, h=440):
    p = ul.Pen(w, h)
    p.rect(0, 0, w, h, '#ece4cc')
    p.text('THE BELLWETHER POST', 'AbrilFatface', 34, w / 2, 26, '#3a3038', 480)
    p.line([(14, 48), (w - 14, 48)], '#3a3038', 4)
    p.text('LINE 4 OPENS', 'AlfaSlabOne', 92, w / 2, 100, '#1c1620', w - 34)
    p.text('TOMORROW', 'AlfaSlabOne', 92, w / 2, 182, '#a82c28', w - 60)
    p.rect(22, 238, 262, 420, '#9a9088')
    p.poly([(60, 420), (60, 330), (90, 290), (190, 290), (224, 330), (224, 420)], '#4a444c')
    p.rect(84, 312, 200, 352, '#e8dcb4')
    for k in range(13):
        p.line([(286, 246 + 14 * k), (w - 24 - (k * 37) % 60, 246 + 14 * k)], '#8a8078', 5)
    return p.done()


LAID = dict(hip=(-3, -10.4), seat=None, lean=0., tilt=0., fn=(7.6, -.6), ff=(4.4, 0.), expr='bliss')


def sleeper_news(K, i):
    """the paper says LINE 4 OPENS TOMORROW. He wants to be there early"""
    a = At(K)
    bench(a, False)
    cap = figure('insp_flanker', 'sit', dict(LAID), 'cap')
    if i == 0:
        show(a, figure('insp_flanker', 'sit', dict(LAID, hn_at=('chest', 1., 1.), hf_at=('chest', 1., 0.)), 'body', 87), 21.5, 20.6, -.02)
        show(a, cap, 10.6, 30.2, -.10)

        def fn(u, v):                                                   # the paper lies over face and chest like a roof
            x = -24.5 + 27.5 * u
            top = 31.6 + 2.0 * math.sin(u * 5.2 + .5) - 3.4 * u ** 3
            q = 1 - v
            return a.x(x + 1.2 * q * (u - .4)), a.y(.12 - .32 * min(q * 2.4, 1.) - .03 * math.sin(u * 9 + q * 3)), a.z(top - max(0., q - .16) * 19. - .5 * math.sin(u * 7) * q)
        leaf_(paper_png(), fn, 24, 14, '#d8d0bc', glow=.16)
    else:
        show(a, figure('insp_flanker', 'sit', SIT), -2, .4, -.05)
        leaf_(paper_png(), lambda u, v: (a.x(-4 + 19 * u + 1.5 * (1 - v)), a.y(-.12 - .05 * math.sin(u * 8)), a.z(7.0 + 13.5 * v - 3.4 * u + .8 * math.sin(u * 7 + v * 2))), 20, 12, '#d8d0bc', glow=.16)
    lamp(a, 24, 26, size=.9)


def sleeper_mouth(K, i):
    """number 14 can be heard as far as the sea"""
    a = At(K)
    bench(a)
    if i == 0:
        show(a, figure('insp_heavy', 'sleep', dict(seat=12.2, lean=-15., tilt=-34., expr='talk_b', blink=True, cap_at=(-.22, .02, -10.))), 1.5, .4, -.05)
        q = G('mouth noink')                                            # as wide as it goes
        for k, (c, m) in enumerate(((INK, 1.32), ('#7a1c2c', 1.), ('#f07a80', .58))):
            q.ball(a.x(-3.5), a.y(-.075 - .02 * k), a.z(35.0 - .9 * (k == 2)), 1.75 * M * m, dry(c, .8), 20, rz=2.2 * H * m * (1 if k < 2 else .75), ry=.012)
        q.build()
    else:
        show(a, figure('insp_heavy', 'sit', SIT), -2, .4, -.05)
    g = G('flask')                                                      # what he has fallen asleep over
    g.lathe([(.075, 0), (.075, .27), (.045, .31), (.045, .34)], a.x(15.0), a.y(.22), a.z(11.4), dry('#c8453c', .4), 16)
    g.lathe([(.055, 0), (.060, .09), (0, .10)], a.x(15.0), a.y(.22), a.z(11.4) + .34, dry('#f4ead4', .4), 16)
    g.build()
    lamp(a, 24, 26, size=.9)


def sleeper_caps(K, i):
    """number 40 has the night shift and the early shift: one cap each"""
    a = At(K)
    bench(a)
    cap = figure('insp_brawler', 'sit', dict(LAID), 'cap', -4)
    if i == 0:
        show(a, figure('insp_thrower', 'sleep', dict(seat=12.2, lean=0., tilt=6., cap_at=(.34, .82, 14.))), 0, .4, -.05)
        show(a, figure('insp_brawler', 'sit', dict(LAID), 'cap', 8), -.4, 37.2, -.07)
    else:
        show(a, figure('insp_thrower', 'sit', SIT), -2, .4, -.05)
        show(a, cap, -4.0, 46.2, -.07, k=KS * .96)
    tin(a, 16.4, 11.4, .14)
    lamp(a, 24, 26, size=.9)


def case_(a, u, h, d, w=12., t=17., rot=0.):
    """a small brown suitcase, standing or lying"""
    g = G('suitcase')
    tan, dk, br = dry('#c07a40', .55), dry('#6a3820', .6), gold()
    x0, x1, z0, z1 = -w / 2 * M, w / 2 * M, 0, t * H
    g.box(x0, x1, 0, .24, z0, z1, tan)
    for z in (z0 + t * .24 * H, z0 + t * .76 * H):
        g.box(x0 - .012, x1 + .012, -.014, .25, z - .034, z + .034, dk)
        g.box(-.03, .03, -.026, 0, z - .045, z + .045, br)
    for x in (x0, x1):
        for z in (z0, z1):
            g.ball(x, .0, z, .045, br, 8)
    g.tube([(x1, .1, t * .40 * H), (x1 + .05, .1, t * .42 * H), (x1 + .05, .1, t * .58 * H), (x1, .1, t * .60 * H)], .020, dk, 6)
    o = g.build()
    m = Matrix.Translation(a.p(u, h, d)) @ Matrix.Rotation(rot, 4, 'Y')
    for q in (o if isinstance(o, (list, tuple)) else [o]):
        q.matrix_world = m @ q.matrix_world


def sleeper_case(K, i):
    """number 3 has packed. He only has to be told where to"""
    a = At(K)
    bench(a, False)
    if i == 0:
        case_(a, -18.6, 11.4, .02, 11., 21., .12)
        show(a, figure('insp_blocker', 'sit_wall', dict(hip=(-5.4, -4.2), lean=-30., tilt=-26., expr='bliss', cap_at=(.42, .30, 26.), hn_at=('thigh_n', .2, 2.), hf_at=('thigh_n', .3, 2.4))), 2.0, 11.2, -.06)
    else:
        show(a, figure('insp_blocker', 'sit', dict(SIT, hn=(12., -22.), hf=(13., -26.), hn_at=None, hf_at=None)), -5, .4, -.02)
        case_(a, 7.5, 15.0, -.36, 17., 12., .06)
    lamp(a, 24, 26, size=.9)


# ================================================================================================ the signal box and the wall
LAMPS = ('#ff3a2a', '#ffae1c', '#36e070')


def signal_lamp(K, i):
    a = At(K)
    g = G('signal')
    bk, c = iron_(), LAMPS[i]
    x, y = a.x(0), a.y(.0)
    g.tube([a.p(0, 0.4, .16), a.p(0, 8, .16)], .045, bk, 10)
    g.lathe([(0, 0), (3.2 * M, 0), (2.2 * M, .05), (0, .06)], x, a.y(.16), 0, bk, 18)
    g.box(a.x(-5.4), a.x(5.4), y, a.y(.30), a.z(7.4), a.z(22.6), dry('#4c5064', .45))
    g.slab([(a.x(-6), a.z(22.4)), (a.x(6), a.z(22.4)), (a.x(3.4), a.z(26.2)), (a.x(-3.4), a.z(26.2))], a.y(-.02), a.y(.32), bk)
    g.lathe([(2.4 * M, 0), (2.4 * M, .05), (1.2 * M, .08), (0, .09)], x, a.y(.15), a.z(26.2), gold(), 16)
    z = a.z(15.4)
    n = 24                                                              # the hood over the lens
    for k in range(n):
        t0, t1 = [math.radians(-20 + 220 * (k + q) / n) for q in (0, 1)]
        R, L = 5.0 * M, .22
        p = lambda t, d_: (x + R * math.cos(t), y - d_, z + R * math.sin(t) * M / M)
        g.poly([p(t0, 0), p(t1, 0), p(t1, L), p(t0, L)], bk, True)
    g.lathe([(4.3 * M, -.045), (5.0 * M, -.045), (5.0 * M, 0)], x, y, z, gold(), 28, 'y')
    g.lathe([(0, -.05), (2.2 * M, -.042), (4.4 * M, -.012)], x, y, z, emit(c, 1.6, 1.5), 28, 'y')
    g.lathe([(0, -.062), (1.3 * M, -.058), (2.1 * M, -.046)], x - .02, y, z + .02, emit(hexmix(c, '#fff4d8', .45), 1.6, 1.7), 20, 'y')
    g.build()
    light('POINT', (x, y - .3, z), 2.2, c, .12)
    lamp(a, 16, 13)


LEVER = dict(lever_red='#e03a30', lever_amber='#f4a820', lever_green='#2fb860')


def lever(name):
    def fn(K, i):
        a = At(K)
        g = G('lever')
        ir, st_, c = iron_(), steel_(), dry(LEVER[name], .35)
        g.box(a.x(-8.6), a.x(8.6), a.y(-.02), a.y(.26), 0, a.z(2.0), dry('#4c5064', .5))
        for u in (-7, 7):
            g.ball(*a.p(u, 1.0, -.03), .028, gold(), 8)
        n = 14                                                          # the notched quadrant
        for d in (.05, .19):
            q = [(a.x(9.0 * math.sin(math.radians(t))), a.z(1.5 + 9.0 * math.cos(math.radians(t)))) for t in [-46 + 92 * k / n for k in range(n + 1)]]
            r = [(a.x(6.4 * math.sin(math.radians(t))), a.z(1.5 + 6.4 * math.cos(math.radians(t)))) for t in [46 - 92 * k / n for k in range(n + 1)]]
            for k in range(n):
                g.slab([r[n - k], r[n - k - 1], q[k + 1], q[k]], a.y(d - .015), a.y(d + .015), ir)
            g.slab([(a.x(-7.6), a.z(1.6)), (a.x(-4.8), a.z(1.6)), (a.x(-4.4), a.z(6.4)), (a.x(-6.6), a.z(7.8))], a.y(d - .013), a.y(d + .013), ir)
            g.slab([(a.x(4.8), a.z(1.6)), (a.x(7.6), a.z(1.6)), (a.x(6.6), a.z(7.8)), (a.x(4.4), a.z(6.4))], a.y(d - .013), a.y(d + .013), ir)
        t = math.radians((-13, 9, 31)[i])
        P = lambda l, s=0.: a.p(l * math.sin(t) + s * math.cos(t), 1.6 + l * math.cos(t) - s * math.sin(t), .10)
        g.tube([P(0), P(24)], .042, st_, 10)
        g.tube([P(23.5), P(33.2)], [.060, .072], c, 14)
        g.ball(*P(33.4), .076, c, 14)
        g.tube([P(22.6), P(23.8)], .070, gold(), 12)
        g.tube([P(31.0, -1.8), P(24.5, -3.2), P(22.0, -1.6), P(11.5, -1.0)], .018, st_, 6)
        g.box(P(11)[0] - .05, P(11)[0] + .05, a.y(.03), a.y(.17), P(11)[2] - .04, P(11)[2] + .04, ir)
        g.build()
        lamp(a, 18, 18)
    return fn


@ul.drawn
def ticket_png(i, w=440, h=300):
    p = ul.Pen(w, h)
    p.rect(4, 4, w - 4, h - 4, '#f8edcc' if i == 0 else '#4a3c58', 14, INK, 8)
    if i == 0:
        p.rect(8, 8, 112, h - 8, '#d03a30')
        for y in range(24, h - 10, 26):
            p.ell(112, y, 6, 6, '#8a1c20')
        p.text('4', 'AlfaSlabOne', 110, 60, h / 2, '#fdf4dc', 90)
        p.text('LINE 4', 'AlfaSlabOne', 92, 276, 84, '#28304a', 300)
        p.line([(136, 142), (w - 26, 142)], '#d03a30', 7)
        p.text('ONE WAY', 'BebasNeue', 64, 276, 186, '#28304a', 280)
        p.text('AND BACK', 'BebasNeue', 64, 276, 246, '#28304a', 280)
    else:
        p.rect(20, 20, w - 20, h - 20, None, 8, '#6a5a7a', 5)
        p.text('?', 'AlfaSlabOne', 240, w / 2, h / 2, '#ff9a6a', 200)
    return p.done()


def ticket_up(K, i):
    a = At(K, True)
    t = .09 if i == 0 else -.07
    leaf_(ticket_png(i), lambda u, v: (a.x((u - .5) * 20.6 * math.cos(t) - (v - .5) * 13.4 * math.sin(t)), a.y(.05 * math.sin(u * 3.1) ** 2),
                                       a.z((v - .5) * 13.4 * math.cos(t) + (u - .5) * 20.6 * math.sin(t) + .5 * math.sin(u * 6.2))), 16, 8, name='leaf sharp', glow=.16)
    lamp(a, 0, 12)


def rope_ladder(K, i):
    """nine rungs, a yellow lantern's worth of light from above, and a tag for those who have been down here too long"""
    a = At(K)
    g = G('ropes')
    rp, rung = dry('#e6c88c', .95), dry('#a86a38', .6)
    X_ = lambda s, h: s * 6.6 + .7 * math.sin(h * .075 + .6)
    for s in (-1, 1):
        g.tube([a.p(X_(s, h) + .25 * math.sin(h * .8), h, -.03) for h in range(2, 80, 2)], .030, rp, 8)
        g.ball(*a.p(X_(s, 2), 2.0, -.03), .055, rp, 8, rz=.08)
        for f in (-1, 0, 1):
            g.tube([a.p(X_(s, 2), 1.6, -.03), a.p(X_(s, 2) + f * 1.2, -.0, -.04)], .013, rp, 5)
    for k in range(9):
        h = 7 + 8.3 * k
        t = .35 * math.sin(k * 2.1)
        g.tube([a.p(X_(-1, h) - 2.2, h - t, -.03), a.p(X_(1, h) + 2.2, h + t, -.03)], .046, rung, 10)
        for s in (-1, 1):
            g.ball(*a.p(X_(s, h), h + t * s, -.035), .058, rp, 8)
    for s in (-1, 1):
        g.tube([a.p(X_(s, 78), 77.5, -.03), a.p(X_(s, 78), 80.2, .0), a.p(X_(s, 78), 80.0, .08)], .034, iron_(), 7)
    g.build()
    pic(words((('UP', 80, 46, 78, None, 130),), RED, 160, 90, '#fdf6e4', edge=RED, rnd=12), a, X_(0, 15), 19.6, 7.4, 5.2, -.10, .08, glow=.2)
    lamp(a, 24, 26)
    lamp(a, 60, 26)


def bucket(K, i):
    """red, FIRE; there has never been one"""
    a = At(K)
    r, w, d = dry('#d8362c', .4), dry('#f4ead4', .5), dry('#5a1a1c', .7)
    g = G('bucket')
    R0, R1, h = 5.0 * M, 7.0 * M, 10.6 * H
    if i == 0:
        x, y = a.x(0), a.y(.25)
        g.lathe([(0, 0), (R0, 0), (R1, h), (R1 * 1.04, h), (R1 * 1.04, h - .025), (R1 * .97, h - .02), (R1 * .93, h - .06), (0, h - .07)], x, y, 0, r, 30)
        g.lathe([(0, 0), (R1 * .93, 0)], x, y, h - .055, dry('#e0c890', .95), 30)           # sand, raked
        for k in range(4):
            g.box(x - .15, x + .15, y - .13 + .08 * k, y - .115 + .08 * k, h - .054, h - .048, dry('#b89860', .9))
        g.tube([(x + R1 * 1.02 * math.cos(t), y - .02, h - .02 + .19 * math.sin(t)) for t in [math.pi * k / 14 for k in range(15)]], .016, steel_(), 6)
        g.build()
        p = words((('FIRE', 150, 52, 92, None, 270),), '#fdf6e4', 300, 104)
        leaf_(p, lambda u, v: (x + (R0 + (R1 - R0) * (.18 + .62 * v)) * 1.02 * math.sin((u - .5) * 2.3), y - (R0 + (R1 - R0) * (.18 + .62 * v)) * 1.02 * math.cos((u - .5) * 2.3), h * (.18 + .62 * v)), 14, 4,
              name='leaf sharp noink', glow=.15)
    else:                                                               # on its side, the mouth to the right, the sand out
        g.lathe([(0, 0), (R0, 0), (R1, h), (R1 * 1.04, h), (R1 * 1.04, h - .03), (R1 * .92, h - .03), (R0 * .9, .05), (0, .05)], 0, 0, 0, r, 30)
        g.lathe([(R1 * .90, h - .04), (R0 * .88, .06), (0, .06)], 0, 0, 0, d, 30)
        g.tube([(R1 * 1.02 * math.cos(t), -R1 * .3 * math.sin(t) - .02, h - .02 + .10 * math.sin(t)) for t in [math.pi * k / 14 for k in range(15)]], .016, steel_(), 6)
        o = g.build()
        m = Matrix.Translation((a.x(-7.4), a.y(.25), R1 * .92)) @ Matrix.Rotation(math.radians(-14), 4, 'Z') @ Matrix.Rotation(math.radians(98), 4, 'Y')
        o.matrix_world = m
        s = G('sand')
        s.sheet(lambda u, v: (a.x(6.4) + (.22 * v * (1 + .22 * math.sin(u * 19))) * math.cos(2 * math.pi * u) * 1.25, a.y(.02) + .30 * v * math.sin(2 * math.pi * u), .13 * (1 - v) ** 1.2 + .004), 26, 6, dry('#e0c890', .95))
        s.build()
    lamp(a, 8, 15)


def cloth_(K, i):
    """ironed, folded in four"""
    a = At(K)
    g = G('cloth')
    w, b = dry('#fbfaf4', .9), dry('#4a86c8', .9)
    for k in range(4):
        o = .25 * math.sin(k * 2.3)
        prof = [(a.y(.02), a.z(.2 + 1.25 * k)), (a.y(.40), a.z(.2 + 1.25 * k)), (a.y(.40), a.z(1.3 + 1.25 * k)), (a.y(.02), a.z(1.3 + 1.25 * k)), (a.y(-.012), a.z(.75 + 1.25 * k))]
        g.prism(prof, a.x(-7.2 + o), a.x(7.2 + o), w)
        for q in (3.6, 4.9):
            g.prism([(y - .006 if y < a.y(.1) else y, z + .001) for y, z in prof], a.x(q + o), a.x(q + .7 + o), b)
    g.build()
    lamp(a, 4, 11)


# ================================================================================================ behind the counter
def hatch_lid(K, i):
    """the same boards as in rooms/int_records.py hatch(): hinged at the foot of the shelf, its rings and battens on the underside"""
    from rooms import int_records as rec
    x0, x1, far, near = X(425), X(455), D(221), D(243)
    ln, wd = near - far, x1 - x0                                        # ln < 0
    if i:
        geo.floor_card(rec.under_png(), (x0 + x1) / 2, (near + far) / 2, wd, far - near, .010, glow=1.9, name='way down noink flat')
        light('AREA', ((x0 + x1) / 2, (near + far) / 2 + .35, .05), 34, '#ffb45a', .8, (math.radians(156), 0, 0), .8)
    f = G('frame')
    dk = wood('#4a2a1a', .5, .5, .5)
    for x in (x0, x1):
        f.box(x - .06, x + .06, near, far + .06, 0, .03, dk)
    f.box(x0 - .06, x1 + .06, far, far + .10, 0, .035, dk)
    f.build()
    # its own space: x across, s along the lid away from the hinge, n out of the upper side. The painted one is .92 tall when it stands
    ang = math.radians((0, 40, 90)[i])
    long_ = (far - near, 1.35, .92)[i]
    hy, hz = far + (.0 if i == 0 else .08), .035
    ey, ez = Vector((0, -math.cos(ang), math.sin(ang))), Vector((0, math.sin(ang), math.cos(ang)))
    P = lambda x, s, n: tuple(Vector((x, hy, hz)) + ey * s + ez * n)

    def slab(g, xa, xb, s0, s1, n0, n1, m):
        q = [P(x, s, n) for n in (n0, n1) for x, s in ((xa, s0), (xb, s0), (xb, s1), (xa, s1))]
        for idx in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            g.poly([q[k] for k in idx], m)
    g = G('lid')
    oak, br, n = wood('#96603a', .5, .5, .4, along='y' if i == 0 else 'z'), brass(), 6
    for k in range(n):
        slab(g, x0 + wd * k / n + .005, x0 + wd * (k + 1) / n - .005, .0, long_, 0, .05, oak)
    if i:
        for s in (.13 / .92 * long_, long_ - .16):
            slab(g, x0 + .03, x1 - .03, s - .05, s + .05, -.045, 0, dk)
    else:
        for x in (x0 + .16, x1 - .16):                                  # two hinges and a ring let into the wood
            slab(g, x - .04, x + .04, .0, .40, .05, .062, br)
        slab(g, (x0 + x1) / 2 - .09, (x0 + x1) / 2 + .09, long_ - .62, long_ - .16, .05, .058, dk)
        loop(g, ((x0 + x1) / 2, near + .38, hz + .075), .065, .014, br, 'z', 18, .15)
    if i:
        for x in (x0 + .16, x1 - .16):
            slab(g, x - .035, x + .035, .0, .22, -.06, -.03, br)
        c = P((x0 + x1) / 2, long_ - .05, -.05)
        loop(g, c, .06, .012, br, 'y')
    g.build()
    if i:                                                               # the cross piece of the underside
        g = G('brace')
        q = [(x0 + .06, .17), (x0 + .16, .17), (x1 - .06, long_ - .21), (x1 - .16, long_ - .21)]
        g.poly([P(x, s, -.036) for x, s in q], dk)
        g.poly([P(x, s, -.036) for x, s in q][::-1], dk)
        g.build()


# ================================================================================================ ten finds, twelve units each, anchor in the middle
def sheet_(a, path, w, t, u=0., h=0., d=0., rot=0., curl=.4, back='#cfc8c0', glow=.14, nu=12, nv=12):
    """a sheet of paper that hangs a little hollow"""
    c, s = math.cos(rot), math.sin(rot)

    def fn(p, q):
        x, z = (p - .5) * w, (q - .5) * t
        return a.x(u + x * c - z * s), a.y(d - .02 * curl * math.sin(p * 3.1) - .06 * curl * max(0., .3 - q) / .3 * p), a.z(h + x * s + z * c)
    return leaf_(path, fn, nu, nv, back, name='leaf sharp', glow=glow)


@ul.drawn
def find_png(kind, w=230, h=230):
    p = ul.Pen(w, h)
    q = lambda c, r=6, o='#6a5a58': p.rect(3, 3, w - 3, h - 3, c, r, o, 5)
    if kind == 'pin88':
        q('#fdfaf0', 4)
        p.rect(3, 3, w - 3, 42, '#d8342c')
        p.text('MARATHON', 'BebasNeue', 40, w / 2, 23, '#fff4dc', 200)
        p.text('88', 'AlfaSlabOne', 190, w / 2, 132, '#1c1a24', 206)
    elif kind.startswith('form'):
        c = dict(form0='#fbf8ee', form1='#f6d85c', form2='#f29ab0')[kind]
        q(c, 3)
        if kind == 'form0':
            p.text('FORM 7', 'AlfaSlabOne', 58, w / 2, 40, '#28304a', 190)
            for k in range(5):
                p.line([(22, 86 + 24 * k), (w - 24 - 40 * (k % 2), 86 + 24 * k)], '#8a8a98', 7)
            p.ell(158, 170, 44, 34, None, '#c8342c', 9)
            p.text('WAIT', 'BebasNeue', 46, 158, 170, '#c8342c', 70, rot=12)
    elif kind == 'map':
        q('#e6e8b8', 2)
        for c, pts in (('#a8cc7c', [(4, 4), (90, 4), (70, 70), (4, 90)]), ('#a8cc7c', [(150, 130), (226, 110), (226, 226), (130, 226)]), ('#f0c890', [(110, 14), (222, 8), (222, 84), (128, 80)])):
            p.poly(pts, c)
        for l in ([(4, 130), (226, 60)], [(60, 4), (150, 226)], [(4, 190), (226, 180)], [(180, 4), (190, 226)]):
            p.line(l, '#fffdf0', 9)
        r = [(118 + 62 * math.sin(k * .42), 4 + 222 * k / 22) for k in range(23)]
        p.line(r, '#2f8ad8', 26)
        p.line(r, '#7cc4f4', 8)
        for x in (77, 153):
            p.line([(x, 4), (x, 226)], '#a8a478', 4)
        p.ell(60, 168, 15, 15, '#d8342c', '#fff4dc', 5)
    elif kind == 'bill':
        q('#fdf4d8', 3)
        p.rect(6, 6, w - 6, 50, '#2f7a64')
        p.text('BILL', 'AlfaSlabOne', 40, w / 2, 28, '#fdf4d8', 150)
        p.text('LEAK,', 'PermanentMarker', 92, w / 2, 96, '#28408c', 190)
        p.text('LARGE', 'PermanentMarker', 92, w / 2, 174, '#28408c', 200)
        p.ell(204, 208, 11, 9, '#7ab4e0')
    elif kind == 'list':
        q('#fbf8ee', 3)
        p.text('OCCUPANTS', 'BebasNeue', 58, w / 2, 32, '#28304a', 200)
        p.line([(16, 58), (w - 16, 58)], '#d8342c', 6)
        p.text('NOBODY', 'PermanentMarker', 80, w / 2, 106, '#28408c', 206)
        p.text('(26)', 'AlfaSlabOne', 92, w / 2, 182, '#c8342c', 180)
    elif kind == 'badge':
        p.ell(w / 2, h / 2, 108, 108, '#f0b838', '#7a4a1c', 8)
        p.ell(w / 2, h / 2, 88, 88, '#28508c', '#fff0c0', 6)
        p.text('FIRST', 'AlfaSlabOne', 62, w / 2, 86, '#fff6dc', 146)
        p.text('DAY', 'AlfaSlabOne', 78, w / 2, 148, '#ffd850', 130)
    return p.done()


def find_pin88(K, i):
    a = At(K, True)
    sheet_(a, find_png('pin88'), 11.4, 10.6, 0, -.2, 0, -.05)
    g = G('pins')
    for u, h in ((-4.6, 4.8), (4.7, 4.4)):
        for s in (0, .7):
            g.tube([a.p(u - 1.1, h - s, -.05), a.p(u + 1.1, h + .2 - s, -.05)], .010, gold(), 6)
        g.ball(*a.p(u + 1.3, h - .3, -.05), .022, gold(), 8)
    g.build()
    lamp(a, 0, 9)


def find_form(K, i):
    a = At(K, True)
    sheet_(a, find_png('form2'), 8.6, 10., 1.6, -.4, .06, -.24, 0)
    sheet_(a, find_png('form1'), 8.6, 10., .5, -.1, .03, -.09, 0)
    sheet_(a, find_png('form0'), 8.6, 10., -1., .2, 0, .07)
    g = G('clip')
    g.box(a.x(-2.6), a.x(.6), a.y(-.05), a.y(.02), a.z(4.6), a.z(5.9), steel_())
    g.build()
    lamp(a, 0, 9)


def find_map(K, i):
    """folded twice, a river that is not ours"""
    a = At(K, True)
    path = find_png('map')

    def fn(p, q):
        z = [0, -.09, 0, -.09][min(int(p * 3), 3)]
        k = p * 3 % 1 if p < 1 else 1.
        n = min(int(p * 3), 2)
        d = (0., -.10, 0., -.10)[n] * (1 - k) + (0., -.10, 0., -.10)[n + 1] * k
        return a.x((p - .5) * 11.8 - .8 * (q - .5)), a.y(d), a.z((q - .5) * 10.8 + (.9 if n % 2 == 0 else -.0) * (k if n % 2 == 0 else 1) * .8 + (0 if n % 2 == 0 else (1 - k) * .7))
    leaf_(path, fn, 24, 8, '#e8e4c8', name='leaf sharp', glow=.12)
    lamp(a, 0, 9)


def find_flower(K, i):
    """a white flower in a cap of water; somebody changes the water"""
    a = At(K, True)
    g = G('flower')
    red, wt, gr = dry(RED, .4), dry('#fffdf6', .7), dry('#4a9a4c', .7)
    x, y = a.x(0), a.y(0)
    g.lathe([(0, 0), (3.6 * M, 0), (4.0 * M, .4 * H), (3.9 * M, 2.6 * H), (3.4 * M, 2.6 * H), (3.4 * M, 1.9 * H), (0, 1.9 * H)], x, y, a.z(-5.8), red, 24)
    for k in range(18):
        t = 2 * math.pi * k / 18
        g.ball(x + 4.0 * M * math.cos(t), y + 4.0 * M * math.sin(t), a.z(-4.6), .022, dry('#f06a5a', .4), 6, rz=.045)
    g.lathe([(0, 0), (3.4 * M, 0)], x, y, a.z(-3.5), dry('#8ad0f0', .1), 20)
    g.tube([(x + .02, y, a.z(-3.6)), (x - .02, y - .02, a.z(-1.5)), (x + .01, y - .03, a.z(1.0))], .018, gr, 7)
    g.poly([(x - .01, y - .03, a.z(-1.8)), (x - .10, y - .05, a.z(-1.3)), (x - .15, y - .06, a.z(-.1)), (x - .06, y - .05, a.z(-.6))], gr)
    c = Vector((x, y - .05, a.z(2.0)))
    for ring, (n, l, wd) in enumerate(((7, 3.8, .058), (6, 2.6, .046))):
        for k in range(n):
            t = 2 * math.pi * (k + .5 * ring) / n + .2
            e = c + Vector((math.cos(t) * l * .62 * M, -.03 - .03 * ring, math.sin(t) * l * .62 * H))
            g.ball(*e, l * .44 * M, wt if ring else dry('#ece8f4', .7), 10, rz=l * .34 * M)
    g.ball(*(c + Vector((0, -.12, 0))), .045, dry('#f8c83c', .6), 10)
    g.build()
    lamp(a, 0, 9)


def find_bill(K, i):
    a = At(K, True)
    sheet_(a, find_png('bill'), 10.8, 11.4, 0, 0, 0, .05)
    lamp(a, 0, 9)


def find_stand(K, i):
    """nothing, on a small stand. The mime was very exact about it"""
    a = At(K, True)
    g = G('stand')
    w, br = dry('#8a4a2c', .4), gold()
    x, y = a.x(-.6), a.y(0)
    g.lathe([(0, 0), (4.8 * M, 0), (4.8 * M, .9 * H), (3.6 * M, 1.6 * H), (1.4 * M, 2.4 * H), (.9 * M, 4.4 * H), (1.4 * M, 5.6 * H), (3.0 * M, 6.4 * H), (4.0 * M, 6.8 * H), (4.0 * M, 7.6 * H), (0, 7.6 * H)], x, y, a.z(-5.8), w, 26)
    g.lathe([(4.05 * M, 0), (4.2 * M, .3 * H), (4.05 * M, .6 * H)], x, y, a.z(1.1), br, 26)
    g.lathe([(0, 0), (3.5 * M, 0)], x, y, a.z(1.85), dry('#a82c3c', .9), 24)
    g.tube([(a.x(2.4), y - .10, a.z(1.4)), (a.x(3.0), y - .16, a.z(.2)), (a.x(3.4), y - .17, a.z(-.6))], .010, dry('#fdf6e4', .9), 5)
    g.build()
    for s in (-1, 1):                                                   # where it would be, if it were
        g2 = G('nothing noink')
        for k in range(3):
            t = math.radians(90 + s * (18 + 34 * k))
            g2.tube([(x + 3.4 * M * math.cos(t), y, a.z(1.9) + 3.6 * H * math.sin(t)), (x + 4.3 * M * math.cos(t), y, a.z(1.9) + 4.6 * H * math.sin(t))], .012, dry('#fff0c0', .8), 5)
        g2.build()
    pic(words((('1', 60, 46, 76, INK, 90),), INK, 120, 90, '#fdf6e4', edge='#6a5a58', rnd=14), a, 3.7, -2.3, 4.6, 3.6, -.18, -.12)
    lamp(a, 0, 9)


def find_list(K, i):
    a = At(K, True)
    g = G('board')
    g.box(a.x(-5.7), a.x(5.7), a.y(.01), a.y(.04), a.z(-5.9), a.z(5.6), dry('#a8703a', .6))
    g.box(a.x(-2), a.x(2), a.y(-.05), a.y(.03), a.z(4.6), a.z(6.2), steel_())
    g.build()
    sheet_(a, find_png('list'), 10.2, 10.2, 0, -.5, -.005, 0, .4)
    lamp(a, 0, 9)


def find_needle(K, i):
    """a phonograph needle on cotton, in its tin; she had waited for it"""
    a = At(K, True)
    g = G('needle tin')
    x, y, z = a.x(0), a.y(0), a.z(-3.8)
    R, B = dry('#2f7a64', .4), dry('#f0c050', .35)
    g.lathe([(0, 0), (5.4 * M, 0), (5.7 * M, .3 * H), (5.7 * M, 2.4 * H), (5.2 * M, 2.4 * H), (5.2 * M, 1. * H), (0, 1. * H)], x, y, z, R, 30)
    g.lathe([(5.75 * M, 0), (5.75 * M, .7 * H)], x, y, z + 1.0 * H, B, 30)
    r = random.Random(3)
    for k in range(26):
        t, s = r.uniform(0, 6.28), 4.4 * M * math.sqrt(r.random())
        g.ball(x + s * math.cos(t), y + s * math.sin(t), z + 2.1 * H + r.uniform(0, .03), r.uniform(.035, .055), dry('#fffdf8', .95), 8)
    p0, p1 = a.p(-3.6, .3, -.12), a.p(3.4, 4.6, -.10)
    v = Vector(p1) - Vector(p0)
    q = lambda t: tuple(Vector(p0) + v * t)
    g.tube([q(0), q(.42), q(.44), q(1)], [.004, .024, .036, .036], steel_(), 10)
    g.tube([q(.60), q(.70)], .040, B, 10)
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):                   # it has a gleam
        g.tube([a.p(4.0, 4.6, -.16), a.p(4.0 + 1.5 * dx, 4.6 + 1.5 * dz, -.16)], [.014, .002], emit('#fff6d0', 1.2, 1.3), 5)
    g.build()
    lamp(a, 0, 9)


def find_whistle(K, i):
    a = At(K, True)
    g = G('whistle')
    s, dk, c = dry('#dfe6ee', .22), dry('#2a2a38', .7), dry(RED, .8)
    x, y, z = a.x(-1.8), a.y(-.05), a.z(-1.8)
    g.lathe([(0, -.075), (3.3 * M, -.075), (3.6 * M, -.055), (3.6 * M, .055), (3.3 * M, .075), (0, .075)], x, y, z, s, 28, 'y')
    g.lathe([(0, -.079), (1.4 * M, -.079)], x, y, z, dk, 16, 'y')
    g.ball(x + .01, y - .078, z - .012, .030, dry('#e0a860', .6), 10)
    g.box(x, a.x(5.6), y - .07, y + .07, z + 1.2 * H, z + 3.6 * H, s)
    g.box(a.x(.2), a.x(1.4), y - .074, y + .074, z + 2.4 * H, z + 3.75 * H, dk)
    loop(g, (a.x(-5.2), y, z + 2.2 * H), .026, .010, s, 'y', 12)
    way = [a.p(-5.4, .8, -.05), a.p(-5.6, 3.6, -.06), a.p(-3.2, 5.4, -.05), a.p(.6, 4.4, -.06), a.p(3.6, 5.2, -.05), a.p(5.4, 3.6, -.06), a.p(4.6, 2.6, -.05)]
    g.tube(way, .024, c, 7)
    g.build()
    lamp(a, 0, 9)


def find_badge(K, i):
    a = At(K, True)
    g = G('badge')
    g.lathe([(0, .0), (5.5 * M, .0), (5.8 * M, .02), (5.8 * M, .04)], a.x(0), a.y(0), a.z(0), gold(), 32, 'y')
    g.build()
    pic(find_png('badge'), a, 0, 0, 11.4, 11.4 * M / H * H / M, -.02, .06, glow=.2)
    lamp(a, 0, 9)


# ================================================================================================ what the second half of the line asks for
def pier_stone(K, i):
    """a block of the old pier, one step above the water. The inspectors have marked where one stands"""
    X0, top = X(K.u), 10 * H
    P = lambda sx, sy, z=top: (X0 + sx * M, D(K.y + sy, z), z)
    out = [(-37, 9), (-35.5, -3), (-33, -14.4), (-12, -15), (12, -14.6), (31, -15), (34.5, -4), (37.4, 8), (34, 13.4), (12, 14.2), (-10, 13.6), (-34, 14)]
    rnd, rim = random.Random(8), []
    for k, (p, q) in enumerate(zip(out, out[1:] + out[:1])):
        for j in range(8):
            f = j / 8
            chip = rnd.choice((0, 0, 0, .5, .9)) if 0 < j < 7 else 0
            x, y = p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f
            rim.append((x * (1 - .012 * chip), y * (1 - .05 * chip)))
    n = len(rim)
    wob = lambda x, y: .012 * noise.noise(Vector((x * .12, y * .3, 4.))) + .006 * noise.noise(Vector((x * .5, y * 1., 1.)))
    g = G('stone')
    pale, body, dark, wet = stone('#c4b698', .8, .35, .3), stone('#b09f80', .85, .45, .4), stone('#857a66', .7, .6, .3), stone('#4c5850', .25, .5, .3)
    rows = []
    for s in (1., .955, .80, .60, .40, .20):
        rows.append([P(x * s, y * s - (1 - s) * .4, top + (wob(x * s, y * s) if s < 1 else -.02)) for x, y in rim])
    for a, b, m in zip(rows, rows[1:], (pale, body, body, body, body)):
        for k in range(n):
            g.poly([a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]][::-1], m, True)
    g.poly(rows[-1][::-1], body)
    prev = rows[0]
    for z, w, m in ((top * .62, 1.006, dark), (top * .30, 1.012, wet), (-.01, 1.02, wet)):
        cur = [(X0 + x * w * M, D(K.y + y, top) + (-.02 if y > 5 else 0), z + .01 * noise.noise(Vector((x * .3, 0, z * 9)))) for x, y in rim]
        for k in range(n):
            g.poly([cur[k], cur[(k + 1) % n], prev[(k + 1) % n], prev[k]][::-1], m, True)
        prev = cur
    g.build()
    a = At(K)
    g = G('weed')
    yf = D(K.y + 14.2, top) - .03
    for k in range(17):                                                 # weed and barnacles along the wet side
        x = X0 + (-33 + 4.1 * k + rnd.uniform(-1, 1)) * M
        l = rnd.uniform(.08, .22)
        g.sheet(lambda u, v, x=x, l=l: (x + (u - .5) * .06 * (1.1 - v) + .02 * math.sin(v * 5 + k), yf - .012 - .02 * v, top * .60 - l * v), 2, 5, dry(('#4c8a4a', '#6aa050', '#387050')[k % 3], .5))
    for k in range(26):
        g.ball(X0 + rnd.uniform(-34, 34) * M, yf - .01, rnd.uniform(.04, .20), rnd.uniform(.016, .030), dry('#e4dcc8', .8), 7)
    ir, x, y = dry('#7a4a34', .6), X0 - 25.5 * M, D(K.y - 7.0, top)      # the ring that ships used to hold on to
    g.lathe([(0, 0), (.13, 0), (.12, .03), (0, .04)], x, y, top - .004, dry('#4a3c3c', .6), 16)
    g.tube([(x - .05, y, top), (x - .05, y, top + .07), (x + .05, y, top + .07), (x + .05, y, top)], .022, ir, 7)
    loop(g, (x + .02, y - .34, top + .035), .16, .024, ir, 'z', 22, .36)
    g.build()
    p = stand_png()
    c = P(4, .4)
    geo.floor_card(p, c[0], c[1], 46 * M, D(K.y - 11.6, top) - D(K.y + 12.4, top), z=top + .016, rough=.9, glow=.10, name='chalk noink flat')
    q = light('AREA', (X0 - 1.4, D(K.y, 0) - 2.6, 2.6), 70, '#ffe8c8', 1.4, (math.radians(46), 0, math.radians(-24)), 1.4)
    q.visible_glossy = False


@ul.drawn
def stand_png(w=720, h=380):
    """chalk: STAND HERE, and two soles, exactly parallel"""
    p = ul.Pen(w, h)
    c = (250, 246, 232, 205)
    p.text('STAND', 'BebasNeue', 150, 150, 120, c, 280)
    p.text('HERE', 'BebasNeue', 150, 150, 268, c, 280)
    for x in (430, 560):
        p.ell(x, 130, 50, 84, None, c, 11)
        p.ell(x, 288, 38, 46, None, c, 11)
    p.line([(22, 346), (292, 340)], c, 9)
    im = p.done()
    r = np.random.default_rng(4)
    q = np.asarray(im).copy()
    n = np.asarray(Image.fromarray((r.random((h // 4, w // 4)) * 255).astype('uint8')).resize((w, h), Image.BICUBIC), np.float32) / 255
    q[..., 3] = (q[..., 3] * np.clip(.35 + n * 1.1, 0, 1)).astype('uint8')
    return Image.fromarray(q)


@ul.drawn
def den_png(w=740, h=860):
    """into the hole: earth, props every two steps, smaller and smaller, and a lamp a long way in, 34 units up"""
    p = ul.Pen(w, h, (12, 8, 8, 255), 2)
    cx, cy = w / 2 + 20, h - 340                                        # 10 texels a unit
    for k, s in enumerate((1.25, 1.0, .74, .54, .39, .28, .20)):
        W, T, F = 330 * s, 410 * s, 330 * s
        y0, y1 = cy - T, cy + F
        q = k / 6.
        e = lambda c: hexmix(c, '#0b0708', (.66, .74, .78, .74, .62, .40, .12)[k])
        p.poly([(cx - W, y1), (cx - W, y0 + T * .34), (cx - W * .60, y0), (cx + W * .60, y0), (cx + W, y0 + T * .34), (cx + W, y1)], e('#6a4428'))
        p.poly([(cx - W, y1), (cx + W, y1), (cx + W * .72, cy + F * .72), (cx - W * .72, cy + F * .72)], e('#8a6038'))
        b = 34 * s
        for sg in (-1, 1):
            p.poly([(cx + sg * W * .84, y1), (cx + sg * (W * .84 - b), y1), (cx + sg * (W * .70 - b), y0 + T * .20), (cx + sg * W * .70, y0 + T * .20)], e('#c08a50'))
        p.poly([(cx - W * .80, y0 + T * .13), (cx + W * .80, y0 + T * .10), (cx + W * .80, y0 + T * .10 + b), (cx - W * .80, y0 + T * .13 + b)], e('#d89c5a'))
    im = p.done().convert('RGB')
    gl = Image.new('L', (w, h), 0)
    ImageDraw.Draw(gl).ellipse((cx - 120, cy - 120, cx + 120, cy + 120), fill=120)
    gl = gl.filter(ImageFilter.GaussianBlur(56))
    a, m = np.asarray(im, np.float32), np.asarray(gl, np.float32)[..., None] / 255
    a = a * (1 + 1.2 * m) + np.array([255, 150, 60]) * m * .55
    im = Image.fromarray(np.clip(a, 0, 255).astype('uint8'))
    d = ImageDraw.Draw(im)
    d.line((cx, cy - 74, cx, cy - 20), fill='#4a2c1c', width=5)
    d.ellipse((cx - 24, cy - 26, cx + 24, cy + 26), fill='#ffb850')
    d.ellipse((cx - 14, cy - 16, cx + 14, cy + 16), fill='#fff0b8')
    al = Image.new('L', (w, h), 0)                                      # no larger than the hole itself, that nothing looks out beside the bricks
    d = ImageDraw.Draw(al)
    d.ellipse((w / 2 - 362, h - 798, w / 2 + 362, h + 318), fill=255)
    d.rectangle((0, h - 240, w, h), fill=255)
    im.putalpha(al)
    return im


def mole_hole(K, i):
    """somebody came through here with a pick and has tidied up afterwards. KNOCK FIRST, and something to knock with"""
    a = At(K)
    card(den_png(), a.x(0), a.z(38.2), 74 * M, 86 * H, y=a.y(.55), glow=.95, name='den noink')

    def rim(h, k=1.):
        """half the width of the hole at the height h, k times as large"""
        if h <= 24 * k:
            return 34.5 * k
        t = (h - 24 * k) / (50 * k)
        return 34.5 * k * math.sqrt(max(0., 1 - t * t)) if t < 1 else 0.
    r, g = random.Random(12), G('bricks')
    brs = [dry(c, .85) for c in ('#b4553c', '#a0452f', '#c46a48', '#8c3c30', '#b86048', '#d08a68')]
    mort = dry('#6a5048', .95)
    hh, row = 4.6, 0
    h = 0.
    while h < 96:
        hi, ho = rim(h + hh * .5), rim(h + hh * .5, 1.27 + .05 * math.sin(row * 1.7))
        off = (row % 2) * 4.6
        u = -52 + off
        while u < 52:
            u0, u1 = u, u + 8.6
            c = (u0 + u1) / 2 + .3
            if abs(c) + 1.0 > hi and abs(c) + 1.5 < ho + 2.5 * math.sin(row * 2.3 + (c > 0)):
                e0, e1 = u0, u1
                if hi:                                                  # those at the edge are broken off, each at another place
                    j = r.uniform(-1.6, .8)
                    if c < 0 and u1 > -hi:
                        e1 = -hi + j
                    if c > 0 and u0 < hi:
                        e0 = hi - j
                if e1 - e0 > 1.6:
                    f, sk = r.uniform(-.10, .0) - (.05 if abs(c) - hi < 6 else 0), r.uniform(-.7, .7) if abs(c) - hi < 5 and hi else 0
                    g.slab([(a.x(e0 + .25 + sk), a.z(h + .3)), (a.x(e1 - .25), a.z(h + .3)), (a.x(e1 - .25 - sk), a.z(h + hh - .3)), (a.x(e0 + .25), a.z(h + hh - .3))], a.y(f - .03), a.y(.16), r.choice(brs))
                    g.box(a.x(e0 - .1), a.x(e1 + .1), a.y(.05), a.y(.20), a.z(h - .05), a.z(h + hh + .05), mort)
            u += 9.0
        h += hh
        row += 1
    for k in range(15):                                                 # what fell out lies in front, swept to both sides
        u, s = r.choice((-1, 1)) * r.uniform(29, 41), r.uniform(1.2, 2.6)
        g.rbox(a.x(u), a.y(-.12 - .22 * r.random()), 0, s * 2 * M, .10, s * H, r.uniform(-.6, .6), r.choice(brs))
    g.build()
    g = G('props')
    w1, w2 = dry('#c89458', .7), dry('#a87440', .7)
    for s in (-1, 1):
        q = [(a.x(s * 29.6 - 2.3), 0), (a.x(s * 29.6 + 2.3), 0), (a.x(s * 27.6 + 2.2), a.z(63)), (a.x(s * 27.6 - 2.2), a.z(63))]
        g.slab(q, a.y(-.10), a.y(.06), w1)
        g.slab([(a.x(s * 28.6 - 1.6), a.z(47)), (a.x(s * 28.6 + 1.6), a.z(47)), (a.x(s * 15 + 1.6), a.z(63)), (a.x(s * 15 - 1.6), a.z(63))], a.y(-.06), a.y(.02), w2)
    g.slab([(a.x(-34), a.z(61.6)), (a.x(34), a.z(63.2)), (a.x(34), a.z(68.4)), (a.x(-34), a.z(66.8))], a.y(-.14), a.y(.06), w2)
    for u in (-28, 28):
        for d in (-1.2, 1.2):
            g.ball(*a.p(u + d, 65 + u * .02 + d, -.15), .022, iron_(), 7)
    g.slab([(a.x(-25), a.z(75.4)), (a.x(25.6), a.z(74.0)), (a.x(25), a.z(86.0)), (a.x(-25.4), a.z(87.0))], a.y(-.20), a.y(-.13), dry('#f0ddb0', .7))
    for u in (-22.6, 22.6):
        g.ball(*a.p(u, 80.6, -.21), .034, iron_(), 8)
    x, z = a.x(20.5), 56.5                                              # the knocker: brass, from a much better door
    z = 65.2
    g.lathe([(0, -.05), (2.3 * M, -.04), (2.7 * M, 0)], a.x(0), a.y(-.14), a.z(z), gold(), 18, 'y')
    loop(g, (a.x(0), a.y(-.21), a.z(z - 3.4)), 3.0 * M, .030, gold(), 'y', 20)
    g.ball(a.x(0), a.y(-.21), a.z(z - 6.4), .052, gold(), 10)
    g.build()
    pic(words((('KNOCK FIRST', 340, 62, 118, None, 640),), '#8a2420', 680, 124), a, 0, 80.6, 47, 9.6, -.206, -.026 + .012, glow=.16)
    lamp(a, 40, 60, size=1.2, dy=-3.)
    light('POINT', (a.x(2), a.y(.30), a.z(30)), 5, '#ff9a40', .3)


def earth_heap(K, i):
    a = At(K)
    g = G('heap')
    c1, c2, c3 = dry('#8a5c36', .95), dry('#6e4628', .95), dry('#a87848', .95)
    top = lambda u, v: max(0., 1 - (abs(u * 2 - 1.02) ** 1.7)) ** .95 * math.sin(math.pi * min(max(v, 0), 1)) ** 1.15

    def fn(u, v):
        x = -32 + 64 * u
        y = .12 + (v - .5) * 1.25 * math.sqrt(max(0., 1 - (u * 2 - 1) ** 2)) * (1 + .10 * math.sin(u * 23))
        z = 17.5 * top(u, v)
        z *= 1 + .30 * noise.noise(Vector((x * .13, y * 2.4, 2.)))
        return a.x(x), a.y(y), a.z(max(0., z) + .9 * abs(noise.noise(Vector((x * .5, y * 9, 0)))) * (z > .5))
    g.sheet(fn, 60, 22, c1)
    r = random.Random(3)
    for k in range(64):
        u, v = r.uniform(.05, .95), r.uniform(.06, .60)
        p, s = fn(u, v), r.uniform(.025, .075)
        g.ball(p[0], p[1], p[2] + s * .3, s, (c1, c2, c3, c2)[k % 4], 6, rz=s * .8)
    for k, u in enumerate((.24, .44, .70, .84)):                        # a few bricks that came along
        p = fn(u, .22)
        g.rbox(p[0], p[1], p[2] - .03, .22, .11, .09, (.5, -.4, .2, -.7)[k], dry('#b4553c', .85))
    g.build()
    g = G('shovel')
    A, B = Vector(a.p(6, 13, -.10)), Vector(a.p(13.5, 25.6, -.10))
    g.tube([tuple(A), tuple(B)], .038, dry('#d8a860', .6), 9)
    v = (B - A).normalized()
    s = Vector((v.z, 0, -v.x))
    g.tube([tuple(B - s * .11 + v * .10), tuple(B - s * .07), tuple(B + s * .07), tuple(B + s * .11 + v * .10), tuple(B - s * .11 + v * .10)], .024, dry(RED, .5), 7)
    for w, l0, l1 in ((.13, -.02, .16),):
        o = [A - s * w + v * l1, A + s * w + v * l1, A + s * w * 1.05 - v * .12, A - v * .24, A - s * w * 1.05 - v * .12]
        g.poly([tuple(p + Vector((0, -.02, 0))) for p in o], steel_())
        g.poly([tuple(p + Vector((0, -.02, 0))) for p in o][::-1], steel_())
    g.build()
    lamp(a, 10, 34, size=1.)


def deck_chair(K, i):
    """0 what is behind her, 1 what is before her. The lines are those of stop_moles.gd"""
    K.y += 4
    a = At(K)
    P = lambda u, h, d=0.: a.p(u, h + 4, d)                             # h over the script's own zero, which is 4 above the ground
    wd, wd2 = dry('#c08a4c', .55), dry('#a06c38', .55)
    g = G('chair')
    if i == 0:
        g.tube([P(-29, 41, .30), P(-4, 19, .30), P(20, -2.6, .30)], .058, wd, 9)
        g.tube([P(-20, 46, .62), P(4, 22, .62), P(24, 1, .62)], .054, wd2, 9)
        g.tube([P(-31, 43.6, .26), P(-17, 47.6, .66)], .066, wd, 10)
        g.tube([P(-18, -2.6, .34), P(10, 12, .34), P(27, 16, .34)], .050, wd2, 9)
        g.tube([P(-24, -2.8, .46), P(-12, 30, .46)], .044, wd2, 9)
        cur = [(-27.5, 43.5), (-18.5, 27.5), (-10, 13.5), (-3, 8.4), (8, 9.6), (20, 13.4), (27, 15.8)]
        n = 7                                                           # seven stripes of canvas that hangs through

        def fn(u, v, k):
            q = u * (len(cur) - 1)
            j = min(int(q), len(cur) - 2)
            f = q - j
            x, h = cur[j][0] + (cur[j + 1][0] - cur[j][0]) * f, cur[j][1] + (cur[j + 1][1] - cur[j][1]) * f
            s = (k + v) / n
            wx, wh = 11.5 * (1 - u) ** 1.4 + 1.2, 3.4 - 1.4 * u
            return P(x + wx * s - 2 * math.sin(math.pi * s) * (1 - u) * .3, h + wh * s - 1.1 * math.sin(math.pi * s), .30 + .34 * s)
        for k in range(n):
            g.sheet(lambda u, v, k=k: fn(u, v, k), 30, 2, (dry(RED, .9), dry('#f6e8cc', .9))[k % 2])
        g.sheet(lambda u, v: P(-28.4 + 11 * v - 4.4 * u * (.6 + v * .1) * -1, 43.0 + 3.6 * v - 9 * u + 1.4 * math.sin(3.1 * v), .22 + .3 * v), 6, 6, dry('#f0b848', .9))   # a cushion behind the head
    else:
        g.tube([P(28, 17, -.08), P(4, 7, -.08), P(-20, -2.8, -.08)], .056, wd, 9)
        g.tube([P(2, 14, -.12), P(12, 5.6, -.12), P(22, -2.8, -.12)], .056, wd2, 9)
        g.ball(*P(12, 10.2 - .2, -.14), .036, gold(), 8)
        g.build()
        sh = blanket_png(420, 300, 7, 5)
        way = [(-17, 8.4), (-6, 9.4), (6, 13.6), (17, 16.4), (27.5, 17.0)]

        def bl(u, v):
            q = u * 4
            j = min(int(q), 3)
            f = q - j
            x, h = way[j][0] + (way[j + 1][0] - way[j][0]) * f, way[j][1] + (way[j + 1][1] - way[j][1]) * f
            return P(x + 1.0 * math.sin(v * 5 + u * 3) * (1 - v), h + 7.4 - (18.0 + 5.0 * (1 - u)) * (1 - v) + 1.4 * math.sin(u * 13) * (1 - v) * .5, -.32 - .06 * math.sin(u * 15) * (1 - v) + .12 * v * v)
        leaf_(sh, bl, 36, 14, '#8a2a28', name='leaf blanket', glow=.10)
        g = G('arm')
        g.tube([P(-15, 20.0, -.44), P(3, 21.0, -.44)], .052, wd, 9)
        g.tube([P(-18, -1, -.10), P(-13, 20.2, -.42)], .040, wd2, 8)
        x, y = P(-37, 0)[0], P(0, 0, -.05)[1]                           # a thermos, a cup, and it steams for company
        z = lambda h: P(0, h)[2]
        g.lathe([(0, 0), (3.0 * M, 0), (3.0 * M, 11.4 * H), (2.0 * M, 13 * H), (2.0 * M, 13.6 * H)], x, y, z(-3.0), dry('#3f9a80', .4), 20)
        g.lathe([(3.05 * M, 0), (3.05 * M, 1.4 * H)], x, y, z(-1.2), gold(), 20)
        g.lathe([(3.05 * M, 0), (3.05 * M, 1.0 * H)], x, y, z(6.6), gold(), 20)
        g.lathe([(2.4 * M, 0), (2.4 * M, 3.4 * H), (0, 3.8 * H)], x, y, z(10.4), dry('#f4ead4', .4), 18)
        g.lathe([(1.3 * M, 0), (1.8 * M, 3.4 * H), (1.45 * M, 3.4 * H), (1.2 * M, .8 * H)], a.x(-30.4), y - .18, z(-3.0), dry('#f4ead4', .4), 16)
    g.build()
    lamp(a, 24, 32, size=1.)


@ul.drawn
def blanket_png(w=480, h=360, nx=8, ny=6, seed=1):
    """red and white checks, the way they are woven: where both threads cross the color is full; a fringe along the lower edge"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    a = np.zeros((h, w, 4), np.uint8)
    y, x = np.mgrid[0:h, 0:w]
    b = int(h * .91)
    cx, cy = (x * nx / w).astype(int) % 2, (y * ny / b).astype(int) % 2
    s = cx + cy
    cols = np.array([[250, 240, 220], [222, 116, 100], [186, 40, 40]])
    rgb = cols[s].astype(np.float32) * (1 - .06 * ((x + y) % 6 < 2))[..., None]
    a[..., :3] = np.clip(rgb, 0, 255)
    fr = (x % 15 < 9)
    a[..., 3] = np.where((y < b) | fr, 255, 0)
    a[b:, :, :3] = (250, 240, 220)
    a[b - 5:b, :, :3] = (150, 30, 34)
    del im
    return Image.fromarray(a)


def blanket_lap(K, i):
    """over the knees of somebody who sits and looks to the right"""
    a = At(K)
    ax = [(-12.5, 17.5), (-7, 20.0), (0, 20.6), (7, 20.2), (11.5, 18.6), (14.0, 15.6)]

    def fn(u, v):
        q = u * (len(ax) - 1)
        j = min(int(q), len(ax) - 2)
        f = q - j
        f = f * f * (3 - 2 * f) * .5 + f * .5
        x, h = ax[j][0] + (ax[j + 1][0] - ax[j][0]) * f, ax[j][1] + (ax[j + 1][1] - ax[j][1]) * f
        hem = 1.4 + 1.3 * math.sin(u * 9.4 + .4) + 2.2 * (1 - u) * .6
        if v > .82:                                                     # over the thigh, away from us
            t = (v - .82) / .18
            return a.x(x), a.y(-.08 + .34 * t), a.z(h - .8 + 1.0 * math.sin(t * 2.2))
        t = v / .82
        w = 1 - t
        return a.x(x + (.9 * math.sin(u * 17 + .6) + 1.2 * (u - .5)) * w), a.y(-.08 - (.05 + .055 * math.sin(u * 19)) * math.sin(min(w * 2.2, 1.57))), a.z(hem + (h - .8 - hem) * t)
    leaf_(blanket_png(480, 360, 8, 6), fn, 60, 24, '#8a2a28', name='leaf blanket', glow=.12)
    lamp(a, 10, 18)


def triangle(K, i):
    """on a red string from a finger: 0 still, 1 struck. Anchor: the finger"""
    a = At(K, True)
    t = 0. if i == 0 else math.radians(9)
    R = lambda u, h: (u * math.cos(t) + h * math.sin(-t) * -1, h * math.cos(t) - u * math.sin(t) * -1)
    P = lambda u, h, d=0.: a.p(*R(u, h), d)
    g = G('triangle')
    st_ = emit('#d8e6f6', .5, .80) if i == 0 else emit('#fff0a8', .9, 1.25)
    g.tube([P(0, 0), P(-.9, -3.2), P(0, -6.2), P(.9, -3.2), P(0, 0)], .020, dry('#e03a30', .8), 6)
    g.ball(*P(0, -.2), .034, dry('#e03a30', .8), 8)
    g.tube([P(1.0, -6.9), P(.2, -6.0), P(-.8, -6.8), P(-7.4, -17.8), P(-7.2, -19.2), P(-6.2, -19.6), P(6.2, -19.6), P(7.6, -19.0), P(7.4, -17.6), P(2.6, -9.4)], .052, st_, 9)
    if i:
        for u, h, s in ((-11.0, -11.5, -1), (11.0, -11.0, 1), (12.0, -17.0, 1), (-12.0, -17.0, -1)):
            dz = 1.6 if h > -14 else -.6
            g.tube([a.p(u - s * 1.2, h - dz * .5), a.p(u + s * 1.6, h + dz * .5)], [.030, .010], emit('#ffe070', .9, 1.2), 6)
    g.build()
    lamp(a, -10, 14)


def line_phone(K, i):
    """the telephone of Line 4: polished, and it has not rung since 1939 until lately. 0 hangs, 1, 2 rings, 3 the receiver is off"""
    a = At(K)
    y0 = .30                                                            # the wall behind it
    g = G('shelf')
    ok, ok2, br, bk = dry('#a8683a', .5), dry('#7a4526', .55), gold(), dry('#262836', .25)
    g.box(a.x(-20), a.x(20), a.y(0), a.y(y0), a.z(10.0), a.z(12.6), ok)
    g.box(a.x(-20.3), a.x(20.3), a.y(-.03), a.y(.0), a.z(10.2), a.z(12.9), br)
    for u in (-13, 13):
        g.slab([(a.x(u - 1.2), a.z(1.4)), (a.x(u + 1.2), a.z(1.4)), (a.x(u + 1.2), a.z(10)), (a.x(u - 1.2), a.z(10))], a.y(.20), a.y(.24), br)
        g.tube([a.p(u, 2.2, .20), a.p(u, 5.0, .08), a.p(u, 9.8, .05)], .030, br, 8)
    g.box(a.x(-15), a.x(15), a.y(y0 - .02), a.y(y0 + .03), a.z(12.6), a.z(42.0), ok2)
    g.slab([(a.x(-15), a.z(42)), (a.x(15), a.z(42)), (a.x(10), a.z(45.6)), (a.x(-10), a.z(45.6))], a.y(y0 - .02), a.y(y0 + .03), ok2)
    for s in (-1, 1):
        g.lathe([(0, -.09), (1.0 * M, -.09), (3.6 * M, -.04), (3.8 * M, 0)], a.x(s * 9.4), a.y(y0 - .03), a.z(37.6), br, 20, 'y')      # two bells
    if i in (1, 2):
        s = -1 if i == 1 else 1
        for k in range(2):                                              # and what they do
            q = [(s * (14.4 + 2.4 * k) + s * 1.1 * math.cos(t), 37.6 + (3.2 + k) * math.sin(t)) for t in [-1.1 + .22 * j for j in range(11)]]
            g.tube([a.p(u, h, .0) for u, h in q], .026, dry('#ffe48c', .5), 6)
        g.ball(*a.p(s * 4.6, 37.6, .22), .040, steel_(), 9)
    g.build()
    pic(ul.ul_plate('4', bg='#fdf6e4', fg='#a02c24', w=140, h=140, round_=True, chips=.1), a, 0, 38.4, 9.4, 9.4, y0 - .06, glow=.2)
    ln = math.radians((0, 9, -9, 0)[i])
    zb = 12.8 + (0, .5, .5, 0)[i]
    P = lambda u, h, d=0.: a.p(u * math.cos(ln) - h * math.sin(ln), zb + h * math.cos(ln) + u * math.sin(ln), d)
    g = G('telephone')
    d0, d1 = .02, .24
    body = [(-9.6, 0), (9.6, 0), (9.6, 2.4), (6.6, 6.6), (5.2, 11.0), (-5.2, 11.0), (-6.6, 6.6), (-9.6, 2.4)]
    f, b = [P(u, h, d0 - .02 * (h < 3)) for u, h in body], [P(u, h, d1) for u, h in body]
    g.poly(f, bk)
    for k in range(len(body)):
        g.poly([b[k], b[(k + 1) % 8], f[(k + 1) % 8], f[k]], bk)
    c = P(0, 5.6, d0 - .02)
    g.lathe([(0, -.03), (4.3 * M, -.03), (4.6 * M, 0)], *(c[0], c[1], c[2]), br, 24, 'y')
    g.lathe([(0, -.036), (3.8 * M, -.036)], *c, dry('#fdf6e4', .4), 24, 'y')
    for k in range(9):
        t = math.radians(60 + 32 * k) + ln
        g.lathe([(0, -.046), (.62 * M, -.046), (.62 * M, -.03)], c[0] + 2.75 * M * math.cos(t), c[1], c[2] + 2.75 * M * math.sin(t), bk, 8, 'y')
    g.lathe([(0, -.05), (1.3 * M, -.05), (1.4 * M, -.03)], *c, dry(RED, .4), 14, 'y')
    for s in (-1, 1):
        g.tube([P(s * 4.6, 10.6, .10), P(s * 5.2, 14.0, .10)], .036, br, 8)
    if i < 3:
        hop = (0, 1.6, 1.6, 0)[i]
        ex = math.radians((0, 9, -9, 0)[i])
        Q = lambda u, h: P(u * math.cos(ex) - h * math.sin(ex), 13.2 + hop + h * math.cos(ex) + u * math.sin(ex), .08)
        g.tube([Q(-9.6, .8), Q(-5, 2.2), Q(0, 2.6), Q(5, 2.2), Q(9.6, .8)], [.052, .048, .046, .048, .052], bk, 10)
        for s in (-1, 1):
            g.tube([Q(s * 9.4, 1.4), Q(s * 10.4, -2.2)], [.070, .110], bk, 14)
            g.tube([Q(s * 10.4, -2.2), Q(s * 10.55, -2.8)], .114, br, 14)
        cord = [P(-9.4, 2.0, .0), a.p(-13.6, 13.6, -.02), a.p(-16.4, 12.0, -.05), a.p(-17.4, 7.2, -.05), a.p(-14.4, 6.0, .0), a.p(-12.4, 9.0, .08)]
    else:                                                               # somebody is speaking: the cord runs down and out of the picture
        cord = [P(-9.4, 2.0, .0), a.p(-13.2, 13.8, -.02), a.p(-16.6, 12.6, -.06), a.p(-17.6, 8.0, -.07), a.p(-17.0, 3.0, -.07), a.p(-18.0, .2, -.07)]
    for p, q in zip(cord, cord[1:]):                                    # it curls
        p, q = Vector(p), Vector(q)
        m = max(int((q - p).length / .012), 3)
        g.tube([tuple(p.lerp(q, k / m) + Vector((math.cos(k * 1.05) * .028, -.02 + math.sin(k * 1.05) * .02, math.sin(k * 1.05) * .012))) for k in range(m + 1)], .013, dry('#34364a', .4), 5)
    g.build()
    lamp(a, 26, 30, size=.8)


@ul.drawn
def notice_png(w=480, h=600):
    p = ul.Pen(w, h)
    p.rect(3, 3, w - 3, h - 3, '#f4e8c8', 3, '#8a7a60', 5)
    p.text('NOTICE', 'AlfaSlabOne', 112, w / 2, 92, '#b82c24', w - 60)
    p.line([(36, 150), (w - 36, 150)], '#b82c24', 8)
    r = random.Random(4)
    y = 186
    for n in (3, 4, 2):
        for k in range(n):
            x, end = 40 + (24 if k == 0 else 0), w - 44 - (r.randint(80, 200) if k == n - 1 else r.randint(0, 24))
            while x < end:
                l = r.randint(18, 58)
                p.line([(x, y), (min(x + l, end), y)], '#6a6058', 11)
                x += l + 13
            y += 29
        y += 15
    p.ell(346, 494, 78, 56, None, '#3a62a8', 9)
    p.text('SEEN', 'BebasNeue', 66, 346, 494, '#3a62a8', 116, rot=9)
    p.line([(40, 540), (74, 506), (96, 544), (128, 510), (160, 540), (212, 520)], '#28304a', 8)
    return p.done()


def notice_paper(K, i):
    a = At(K, True)
    sheet_(a, notice_png(), 23, 28.6, 0, 0, 0, -.02, 1.3, nu=16, nv=20)
    g = G('nail')
    g.ball(*a.p(.2, 12.8, -.05), .034, iron_(), 10)
    g.ball(*a.p(.0, 13.1, -.075), .014, steel_(), 6)
    g.build()
    lamp(a, 0, 16)


def party_cake(K, i):
    """a trunk, a cloth, a lemon cake with one candle; the flame belongs to the script, 50 above the ground"""
    a = At(K)
    trunk(a, 0, 0, 39, 18.6, .50, 'b', .10, name='table trunk')
    g = G('cloth over it')
    w, ye, sp = dry('#fdfbf4', .9), dry('#ffe05a', .5), dry('#e0a858', .85)
    x0, z = 21.5, 19.8

    def fn(u, v):                                                       # over the top and down in front, in points
        x = (u - .5) * 2 * x0
        side = max(0., abs(x) - 20.2)
        if v < .5:
            return a.x(max(-20.4, min(20.4, x))), a.y(.62 - .56 * v * 2), a.z(z - side * 3.2)
        t = (v - .5) * 2
        drop = 4.2 + 3.6 * abs(math.sin(u * math.pi * 3.5))
        return a.x(max(-20.6, min(20.6, x)) * (1 + .03 * t)), a.y(.06 - .03 * math.sin(min(t * 4, 1.57)) - .03 * t * math.sin(u * 34)), a.z(z - .1 - drop * t - side * 3.2 * (1 - t))
    g.sheet(fn, 72, 14, w)
    x, y = a.x(0), a.y(.30)
    g.lathe([(0, 0), (4.4 * M, 0), (1.4 * M, .9 * H), (1.4 * M, 1.8 * H), (13.4 * M, 2.6 * H), (13.6 * M, 3.3 * H), (0, 3.2 * H)], x, y, a.z(z), dry('#8ac4e0', .2), 34)
    zc = z + 3.3
    R = 11.2 * M
    g.lathe([(R, 0), (R, 4.4 * H)], x, y, a.z(zc), sp, 34)
    g.lathe([(R * 1.02, 0), (R * 1.03, .8 * H), (R * 1.0, 1.5 * H)], x, y, a.z(zc + 4.0), dry('#fff6dc', .6), 34)
    g.lathe([(R, 0), (R, 4.6 * H)], x, y, a.z(zc + 5.3), sp, 34)
    g.lathe([(R * 1.05, 0), (R * 1.06, 1.6 * H), (R * .96, 2.4 * H), (0, 2.5 * H)], x, y, a.z(zc + 9.0), ye, 34)
    for k in range(15):                                                 # icing that has run down, lemon slices, a word in sugar
        t = 2 * math.pi * k / 15
        l = (3.0, 1.6, 4.2, 2.2)[k % 4]
        g.tube([(x + R * 1.05 * math.cos(t), y + R * 1.05 * math.sin(t), a.z(zc + 10.4)), (x + R * 1.06 * math.cos(t), y + R * 1.06 * math.sin(t), a.z(zc + 9.4 - l))], [.055, .046], ye, 8)
    for k in range(7):
        t = 2 * math.pi * k / 7 + .3
        g.ball(x + R * .78 * math.cos(t), y + R * .78 * math.sin(t), a.z(zc + 12.4), .062, dry('#fffbe8', .6), 10, rz=.050)
        g.ball(x + R * .78 * math.cos(t), y + R * .78 * math.sin(t), a.z(zc + 13.6), .026, dry('#e04848', .4), 8)
    cz = zc + 11.4
    g.tube([(x, y - .03, a.z(cz)), (x, y - .03, a.z(47.2))], .040, dry('#f46a6a', .5), 10)
    for k in range(4):
        h = cz + 1.2 + k * 2.6
        if h < 46:
            g.tube([(x - .042, y - .055, a.z(h)), (x + .042, y - .055, a.z(h + 1.1))], .014, dry('#fff6e4', .5), 5)
    g.tube([(x, y - .03, a.z(47.2)), (x + .006, y - .03, a.z(48.6))], .011, dry(INK, .9), 5)
    g.lathe([(0, 0), (.11, 0), (.125, .02)], a.x(16.6), a.y(.14), a.z(z + .1), dry('#fdf6e4', .4), 16)
    g.tube([a.p(-18.2, z + .7, .10), a.p(-13.8, z + .9, .10)], .018, steel_(), 6)
    g.build()
    lamp(a, 28, 32, size=1.)


# ================================================================================================ all of it
# the tunnels are lit warmer and brighter than ul_station, and what rolls between white caps has to be seen: a stop more light than the room
PLAIN, SOFT, FIND = dict(ink_w=.85, ink_a=.88), dict(ink_w=.85, ink_a=.88, exposure=1.46), dict(ink_w=1.15, ink_a=.95, paint=.2, exposure=1.42)
UL = dict(room='ul_station', u=320, y=262, den=4, look=SOFT)
WALL = dict(UL, y=150)
BED = dict(UL, cell=(-32, 32, -66, 5), frames=2)
ONE = dict(WALL, cell=(-9, 9, -9, 9), den=6, look=FIND)
T_ = lambda fn, cell, base=UL, **k: dict(base, fn=fn, cell=cell, **k)
THINGS = dict(
    trunk_a=T_(trunk_a, (-17, 17, -30, 5)), trunk_b=T_(trunk_b, (-17, 17, -30, 5)), trunk_c=T_(trunk_c, (-17, 17, -30, 5)),
    trunk_cart=T_(trunk_cart, (-36, 36, -58, 6)),
    hatbox=T_(hatbox, (-13, 13, -23, 5), frames=4), hatbox_open=T_(hatbox_open, (-22, 22, -28, 9), frames=3),
    mail_sack=T_(mail_sack, (-16, 16, -27, 6)), tea_urn=T_(tea_urn, (-16, 16, -52, 5), frames=4), barrier_wait=T_(barrier_wait, (-28, 28, -34, 6)),
    turnstile=T_(turnstile, (-25, 25, -48, 7), frames=4),
    sleeper_mouse=dict(BED, fn=sleeper_mouse), sleeper_news=dict(BED, fn=sleeper_news), sleeper_mouth=dict(BED, fn=sleeper_mouth),
    sleeper_caps=dict(BED, fn=sleeper_caps), sleeper_case=dict(BED, fn=sleeper_case),
    signal_lamp=T_(signal_lamp, (-10, 10, -36, 4), frames=3),
    lever_red=T_(lever('lever_red'), (-14, 24, -42, 5), frames=3), lever_amber=T_(lever('lever_amber'), (-14, 24, -42, 5), frames=3),
    lever_green=T_(lever('lever_green'), (-14, 24, -42, 5), frames=3),
    ticket_up=T_(ticket_up, (-15, 15, -12, 12), WALL, frames=2, den=5), rope_ladder=T_(rope_ladder, (-14, 14, -88, 5)),
    bucket=T_(bucket, (-17, 24, -24, 9), frames=2), cloth=T_(cloth_, (-12, 12, -14, 5)),
    hatch_lid=dict(room='int_records', fn=hatch_lid, u=440, y=243, cell=(-24, 24, -58, 8), frames=3, den=3),
    find_pin88=dict(ONE, fn=find_pin88), find_form=dict(ONE, fn=find_form), find_map=dict(ONE, fn=find_map), find_flower=dict(ONE, fn=find_flower),
    find_bill=dict(ONE, fn=find_bill), find_stand=dict(ONE, fn=find_stand), find_list=dict(ONE, fn=find_list), find_needle=dict(ONE, fn=find_needle),
    find_whistle=dict(ONE, fn=find_whistle), find_badge=dict(ONE, fn=find_badge),
    pier_stone=T_(pier_stone, (-44, 44, -21, 31), look=PLAIN, y=280), mole_hole=T_(mole_hole, (-54, 54, -104, 8), look=PLAIN, y=218, den=3), earth_heap=T_(earth_heap, (-38, 38, -40, 10), look=PLAIN, y=232),
    deck_chair=T_(deck_chair, (-46, 40, -66, 13), frames=2), triangle=T_(triangle, (-17, 17, -5, 27), WALL, frames=2, den=5),
    line_phone=T_(line_phone, (-26, 26, -54, 6), y=215, frames=4), notice_paper=T_(notice_paper, (-16, 16, -19, 19), WALL),
    blanket_lap=T_(blanket_lap, (-21, 21, -30, 5)), party_cake=T_(party_cake, (-28, 28, -60, 8)))
