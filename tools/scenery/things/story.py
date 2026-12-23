"""The things of the story scenes of version 1.9 (make.py thing story [names]): story.gd, callers.gd, opening.gd, day_guest.gd, train_nine.gd.
Sizes and anchors: docs/after_hours/7_names.md. Built in screen units round the anchor (a right, b into the picture, c up), U() turns them into metres.

record_case   foot. The suitcase that has stood on the hatch for twenty years, full of records
arthur_trunk  foot. Packed since 1939
hand_flowers, hand_lantern (2), cable_coil     the hand that holds them is the anchor
record_box    foot. 0 the red one, A to M; 1 the blue one, N to Z
drum_stool    foot. 4 pictures of one turn, a quarter each
long_lever    foot; its hub is 15 up. lever_arm: anchor in the hub, upright, the script turns it
aid_tin       foot. First aid, open, beside whoever is being bandaged
broom         upright; the middle of the bristles on the floor
mic_stand     the foot of the stand is 17 to the left of the anchor
canvas_roll   middle. 0 between two people, 1 over one shoulder
curb_lamp     foot. 0 dark, 1 burning
air_lamp      foot. 0 off, 1 on
request_card  middle. 0 a card, 1 its back, 2 a telegram, 3 the pad
arrived_plate laid over the board of the sea station: the same letters at the same place as in rooms/sx_sea.py"""
import math
import random

from PIL import Image, ImageDraw

from kit import art2d, under
from kit.arch import *
from scn import geo
from scn.all import *
from things.pier import leaf_
from things.tent import C, PI, TAU, U, UP, disc, lamp, rot, say

MARK, BEBAS, SLAB, FED = 'PermanentMarker-Regular.ttf', 'BebasNeue-Regular.ttf', 'AlfaSlabOne-Regular.ttf', 'Federo-Regular.ttf'
CREAM, RED = '#f4e8cc', '#c8343a'
SIN, COS = math.sin, math.cos


def pic(K, path, a, c, w, h, b=0., turn=0., glow=.15, name='card sharp noink'):
    """a picture w x h units, its middle at (a, c); turn in degrees, positive = its top goes to the right"""
    return card(path, X(K.u) + a / 28, c / UP, w / 28, h / UP, y=D(K.y) + b / 28, glow=glow, rot=-math.radians(turn), name=name)


def rounded(x0, x1, z0, z1, r, n=5):
    out = []
    for cx, cz, q in ((x1 - r, z0 + r, -.5), (x1 - r, z1 - r, 0), (x0 + r, z1 - r, .5), (x0 + r, z0 + r, 1.)):
        out += [(cx + r * COS(PI * (q + .5 * k / n)), cz + r * SIN(PI * (q + .5 * k / n))) for k in range(n + 1)]
    return out


def soft(pts, n=5):
    """a cable lies in curves: more points through the given ones"""
    out = []
    for k in range(len(pts) - 1):
        a, b, c, d = pts[max(k - 1, 0)], pts[k], pts[k + 1], pts[min(k + 2, len(pts) - 1)]
        for q in range(n):
            t = q / n
            out.append(tuple(.5 * (2 * y + (z - x) * t + (2 * x - 5 * y + 4 * z - w) * t * t + (3 * y - x - 3 * z + w) * t ** 3) for x, y, z, w in zip(a, b, c, d)))
    return out + [pts[-1]]


def buckle(g, a, c, b, w, m):
    for x0, x1, z0, z1 in ((-w, w, 1.0, 1.5), (-w, w, -1.5, -1.0), (-w, -w + .5, -1.5, 1.5), (w - .5, w, -1.5, 1.5)):
        g.box(a + x0, a + x1, b - .5, b, c + z0, c + z1, m)
    g.box(a - .2, a + w, b - .7, b - .4, c - .22, c + .22, m)


# ================================================================================================ Rosie's
def record_case(K, i):
    g = G('record case')
    hide, dark, edge, br = C('#a8643a', .07), C('#6a3a22', .05), C('#7e4628', .06), C('#ecc060', .13, .3)
    worn = C('#cf9460', .08)
    for q, (a, col, dot) in enumerate(((-6.6, '#e8705c', '#f6e8c8'), (-2.4, '#3f8a92', '#f0c860'))):         # one more than fits
        s = len(g.v)
        g.box(a - 4.4, a + 4.4, 2.0 + q * .5, 2.3 + q * .5, 9.5, 19.4 - 1.9 * q, C(col, .13))
        g.box(a - 4.5, a + 4.5, 1.97 + q * .5, 2.0 + q * .5, 19.0 - 1.9 * q, 19.5 - 1.9 * q, C(CREAM, .2))
        if not q:
            g.lathe([(0, -.08), (2.3, -.08), (2.3, 0)], a, 2.0, 15.6, C(dot, .16), 18, 'y')
            g.lathe([(0, -.12), (.6, -.12), (.6, 0)], a, 2.0, 15.6, C('#5a2a34', .1), 10, 'y')
        rot(g, s, -9 + 6 * q, 'y', (a, 2, 10))
    g.slab(rounded(-13.4, 13.4, 0, 16.2, 2.2), 0, 2.6, hide)
    g.slab(rounded(-13.4, 13.4, 0, 16.2, 2.2), 2.9, 5.6, edge)
    g.slab(rounded(-13.1, 13.1, .3, 15.9, 2.1), 2.6, 2.9, dark)
    rim = rounded(-13.0, 13.0, .45, 15.75, 2.0)
    g.tube([(x, -.05, z) for x, z in rim + rim[:1]], .42, dark, 6)
    r = random.Random(4)
    for sx, sz in ((-1, 0), (1, 0), (-1, 1), (1, 1)):                          # brass corners with two nails each, one dented
        cx, cz = sx * 13.7, -.3 if not sz else 16.5
        k = 1 if not sz else -1
        g.slab([(cx, cz + 1.0 * k), (cx - sx * 1.1, cz), (cx - sx * 4.4, cz), (cx - sx * 3.4, cz + 2.4 * k), (cx - sx * 2.3, cz + 3.4 * k), (cx, cz + 4.4 * k)][::1 if sx * k < 0 else -1], -.55, 3.0, br)
        for q in ((1.4, 3.2), (3.3, 1.2)):
            g.ball(cx - sx * q[0], -.6, cz + k * q[1], .32, C('#fff0b0', .2), 7)
    for a in (-7.6, 7.6):                                                       # two straps right round it
        g.box(a - 1.15, a + 1.15, -.35, 5.9, -.1, 16.5, dark)
        for z in range(9):
            for e in (-.85, .85):
                g.box(a + e - .1, a + e + .1, -.42, -.35, 1.2 + z * 1.75, 2.0 + z * 1.75, C('#d8a870', .1))
        buckle(g, a, 11.8, -.35, 1.7, br)
        g.box(a - .8, a + .8, -.75, -.4, 8.2, 11.0, edge)
    g.tube([(-3.4, 1.6, 16.2), (-3.2, 1.6, 18.4), (-1.6, 1.6, 19.5), (1.6, 1.6, 19.5), (3.2, 1.6, 18.4), (3.4, 1.6, 16.2)], [.6, .8, 1.0, 1.0, .8, .6], dark, 8)
    for a in (-3.4, 3.4):
        g.lathe([(0, -.4), (.9, -.3), (1.0, .5)], a, 1.4, 16.0, br, 10, 'y')
    g.box(-1.5, 1.5, -.5, 0, 13.0, 15.6, br)                                    # its lock, open since 1971
    g.box(-.3, .3, -.6, -.5, 13.7, 14.6, C('#2a1a20', .05))
    s = len(g.v)
    g.box(-5.2, 5.0, -.25, -.02, 3.4, 9.6, C(CREAM, .2))
    g.box(-5.2, 5.0, -.30, -.25, 8.5, 9.6, C(RED, .16))
    rot(g, s, -3, 'y', (0, 0, 6.5))
    for a, c, w, q in ((-10.8, 5.6, 1.1, 20), (10.6, 9.0, 1.3, -30), (11, 4.2, .8, 10), (-10.6, 11.4, .8, -40)):   # where it has been carried against door posts
        s = len(g.v)
        g.box(a - w, a + w, -.06, 0, c - .18, c + .18, worn)
        rot(g, s, q, 'y', (a, 0, c))
    U(K, g)
    say(K, 'RECORDS', -.1, 6.1, 2.5, '#3a2030', -.32, MARK, 8.4, -3 * -1)
    lamp(K, 10, 9)


def record_box(K, i):
    g = G('record box')
    main, dk, lt = [(C('#c8503c', .09), C('#7e2c26', .06), C('#e47a5c', .11)), (C('#3f7f92', .09), C('#214c5c', .06), C('#64a8b8', .11))][i]
    r = random.Random(5 + i)
    cols = [('#e8bd78', '#8a3a2c'), ('#7fae52', '#f6efd8'), ('#c78ad8', '#4a2a5c'), ('#e8705c', '#ffe08a'), ('#8fb8d8', '#22406a')]
    if i:
        cols = cols[2:] + cols[:2]
    for n, (col, two) in enumerate(cols):                                       # five colors, everybody knows where hers is
        a, b, top = -7.0 + 3.5 * n, (4.9, 7.6, 3.6, 7.0, 2.3)[n], (17.0, 20.0, 16.0, 19.6, 16.4)[n]
        s = len(g.v)
        g.box(a - 4.6, a + 4.6, b, b + .35, 4, top, C(col, .13))
        g.box(a - 4.65, a + 4.65, b - .03, b + .38, top - .3, top + .05, C(CREAM, .24))
        kind = (n + 2 * i) % 5
        if kind == 0:
            g.lathe([(0, -.06), (2.2, -.06), (2.2, 0)], a, b, top - 3.4, C(two, .15), 16, 'y')
        elif kind == 1:
            for q in range(3):
                g.box(a - 4.2, a + 4.2, b - .06, b, top - 2.0 - 1.4 * q, top - 1.4 - 1.4 * q, C(two, .15))
        elif kind == 2:
            g.slab([(a - 3.4, top - 6), (a + 3.4, top - 6), (a, top - 1.3)], b - .06, b, C(two, .15))
        elif kind == 3:
            g.box(a - 3.8, a + 3.8, b - .06, b, top - 2.4, top - 1.1, C(two, .15))
            g.ball(a + 1.6, b, top - 4.6, 1.3, C(two, .15), 12, ry=.1)
        else:
            for q in range(4):
                g.box(a - 3.4 + 1.9 * q, a - 2.5 + 1.9 * q, b - .06, b, top - 6, top - 1.6 - (q * 7 % 3) * .7, C(two, .15))
        rot(g, s, (-7, 4, -3, 6, 9)[n], 'y', (a, b, 5))
        rot(g, s, -5, 'x', (a, b, 5))
    W = 12.5
    g.box(-W, W, 8.8, 9.6, 0, 12.4, dk)                                         # a wooden box, painted, with a hole for the hand
    g.box(-W, -W + .8, 0, 9.4, 0, 12.4, main), g.box(W - .8, W, 0, 9.4, 0, 12.4, main)
    for z0, z1 in ((0, 3.9), (4.15, 8.1), (8.35, 12.4)):
        g.box(-W, W, 0, .8, z0, z1, main)
        g.box(-W, W, -.03, .8, z1 - .3, z1, lt)
    for sd in (-1, 1):
        g.box(sd * 11.2 - 1.2, sd * 11.2 + 1.2, -.7, 0, 0, 12.6, lt)
        for z in (2, 6.1, 10.3):
            g.ball(sd * 11.2, -.75, z, .36, C('#e8e0d0', .14, .3), 7)
    g.slab(rounded(-2.8, 2.8, 9.3, 11.1, .85), -.05, .1, C('#241420', .03))
    for a, c, w in ((-7, 3.2, 1.8), (5.5, 7.4, 1.2), (7.4, 1.2, 1.5)):          # scuffs down to the wood
        g.box(a - w, a + w, -.06, 0, c, c + .28, C('#dcb080', .1))
    s = len(g.v)
    g.box(-5.6, 5.6, -.25, 0, 2.4, 8.2, C(CREAM, .22))
    rot(g, s, 2 - 4 * i, 'y', (0, 0, 5))
    U(K, g)
    say(K, ('A - M', 'N - Z')[i], 0, 5.3, 3.6, '#3a2030', -.28, MARK, 9.2, -(2 - 4 * i))
    lamp(K, 10, 9)


def ribs(g, a, b, c, r, h, m, n=9):
    for k in range(n):
        x = -r + 2 * r * (k + .5) / n
        w = (r * r - x * x) ** .5 / r * h
        g.box(a + x - .16, a + x + .16, b - r * .86 * (1 - (x / r) ** 2) ** .5 - .25, b, c - w, c + w, m)


def mic_stand(K, i):
    """Rosie's old microphone. The plug at the end of its cable is the one of rooms/int_records.py, mic_plug"""
    g = G('mic stand')
    ch, dk, bk, gold = C('#c4cad6', .10, .22), C('#3a3644', .06, .35), C('#2a2734', .05, .35), C('#e2b85a', .12, .3)
    f = -17.
    g.lathe([(0, 1.9), (2.0, 1.9), (2.6, 1.5), (6.4, 1.1), (7.0, .5), (7.0, 0)], f, 0, 0, dk, 30)
    g.lathe([(6.5, 1.12), (6.9, .8), (6.6, 1.2)], f, 0, 0, ch, 30)
    g.lathe([(0, 24), (.85, 24), (.85, 1.6)], f, 0, 0, ch, 12)
    g.lathe([(0, 35), (.6, 35), (.6, 23)], f, 0, 0, ch, 12)
    g.lathe([(.9, 25.4), (1.45, 25.1), (1.45, 22.6), (.9, 22.2)], f, 0, 0, gold, 14)
    # the head: a big round shouldered thing of 1955
    s = len(g.v)
    prof = [(0, -5.4), (2.0, -5.2), (3.6, -3.8), (4.3, -1.2), (4.4, 1.2), (3.8, 3.6), (2.3, 5.2), (0, 5.7)]
    g.lathe([(q, z) for q, z in reversed(prof)], f, 0, 40.6, dk, 22)
    for k in range(9):
        t = PI + PI * (k + .5) / 9
        g.tube([(f + (q + .3) * COS(t), (q + .3) * SIN(t), 40.6 + z) for q, z in prof[1:-1]], .30, ch, 5)
    for z, q in ((0.1, 4.6), (-4.4, 3.0)):
        g.lathe([(q, 1.0), (q + .35, .6), (q + .35, -.6), (q, -1.0)], f, 0, 40.6 + z, ch, 24)
    g.lathe([(0, 1.0), (1.6, .7), (1.5, 0)], f, 0, 45.8, ch, 14)
    g.box(f - 1.6, f + 1.6, -5.3, -4.9, 40.0, 41.4, gold)
    g.lathe([(0, 1.6), (1.6, 1.6), (1.9, 0)], f, 0, 34.0, ch, 14)
    rot(g, s, 9, 'y', (f, 0, 35))
    P = lambda x, y, z=.55: (x, -y / .309, z)
    # its cable: down the pole, a turn round the foot, over the floor to the right, and there it ends
    g.tube(soft([(f + 1.8, -1.2, 36.4), (f + 2.6, -1.4, 31), (f + 1.3, -1.4, 26), (f - 1.4, -1.4, 20), (f + 1.4, -1.5, 13), (f + 1.6, -2.4, 6), (f + 4.2, -6.4, 2.4), P(-9, 3.2), P(-3, 5.4), P(3.5, 6.6), P(10, 6.2),
            P(15, 4.2), P(20, 2.6), P(26, 2.8), P(31, 5.2), P(36, 7.6), P(41, 7.9), P(45, 7.2)]), .62, bk, 7)
    s = len(g.v)                                                                # built upright, laid down afterwards: its tip points to the right
    red, si = C('#d8382e', .13, .35), C('#e8ecf2', .16, .2)
    x, b, z = 45, -7.1 / .309, 1.7
    g.lathe([(0, 0), (.8, 0), (1.65, .7), (1.8, 1.2), (1.8, 5.2), (1.3, 5.7), (0, 5.7)], x, b, z, red, 16)
    for q in (1.8, 2.8, 3.8):
        g.lathe([(1.8, 0), (2.0, .25), (1.8, .5)], x, b, z + q, C('#8a1e22', .08), 16)
    g.lathe([(.95, 5.6), (.95, 8.4), (1.05, 8.6), (.6, 9.2), (.95, 9.8), (0, 10.8)], x, b, z, si, 14)
    g.lathe([(1.0, 7.2), (1.0, 7.6)], x, b, z, bk, 14)
    rot(g, s, 84, 'y', (x, b, z))
    U(K, g)
    lamp(K, 34, 16)


@art2d.cached
def photo_png(v=1):
    """1959, colored by hand: Rosie in red, five men in white jackets. Four look at the camera, the drummer looks at her feet"""
    p = under.Pen(384, 288, '#f6ecd4')
    p.rect(20, 18, 364, 238, '#5a4038')
    for k in range(12):                                                         # the curtain of the hall
        p.rect(20 + k * 29, 18, 32 + k * 29, 206, '#6e4a40')
    p.rect(20, 200, 364, 238, '#a07a54')
    p.ell(192, 212, 120, 16, '#c8a070')
    skin = ('#e0b088', '#c89068', '#e6b890', '#d8a478', '#8a5a3c')
    for k, x in enumerate((64, 122, 262, 320, 192)):                            # the fifth stands behind her
        dy = -14 if k == 4 else (6, 0, 0, 6)[k]
        down = k == 3
        y = 92 + dy
        p.poly([(x - 30, 226 + dy), (x - 28, y + 44), (x - 17, y + 30), (x + 17, y + 30), (x + 28, y + 44), (x + 30, 226 + dy)], '#fbf4e2')
        p.rect(x - 24, 170 + dy, x + 24, 228, '#2a2430')
        p.poly([(x - 29, 176 + dy), (x - 28, y + 44), (x - 17, y + 30), (x + 17, y + 30), (x + 28, y + 44), (x + 29, 176 + dy)], '#fbf4e2')
        p.poly([(x - 8, y + 30), (x + 8, y + 30), (x, y + 56)], '#d8d0c8')
        p.poly([(x - 10, y + 30), (x + 10, y + 38), (x + 10, y + 30), (x - 10, y + 38)], '#241c28')
        p.line([(x, y + 56), (x, 174 + dy)], '#c0b4a8', 3)
        hy = y + (9 if down else 0)
        p.ell(x, hy + 6, 18, 22, skin[k])
        p.pie(x, hy - 1, 20, 21, 180, 360, ('#2a1c1c', '#4a2c1c', '#1c181c', '#5a3a22', '#181418')[k])
        if down:
            p.pie(x, hy + 4, 20, 22, 190, 350, '#5a3a22')
            p.line([(x - 11, hy + 14), (x - 4, hy + 15)], '#3a2420', 3), p.line([(x + 3, hy + 15), (x + 10, hy + 14)], '#3a2420', 3)
        else:
            p.ell(x - 7, hy + 7, 2.8, 3.4, '#2a1c20'), p.ell(x + 7, hy + 7, 2.8, 3.4, '#2a1c20')
            p.arc(x, hy + 13, 7, 6, 20, 160, '#8a3a34', 3)
    x = 192                                                                     # and she, nineteen
    p.poly([(x - 24, 150), (x + 24, 150), (x + 17, 178), (x + 46, 236), (x - 46, 236), (x - 17, 178)], '#d0283a')
    p.poly([(x - 17, 178), (x - 46, 236), (x - 22, 236)], '#a41c32')
    p.poly([(x + 8, 180), (x + 26, 236), (x + 12, 236)], '#ea5a5a')
    p.line([(x - 23, 154), (x - 34, 178), (x - 12, 186)], '#ecc098', 9), p.line([(x + 23, 154), (x + 36, 172), (x + 26, 144)], '#ecc098', 9)
    p.ell(x, 116, 27, 28, '#2a1618'), p.ell(x - 19, 134, 13, 15, '#2a1618'), p.ell(x + 19, 134, 13, 15, '#2a1618')
    p.ell(x, 122, 18, 21, '#f0c8a0')
    p.pie(x, 114, 22, 18, 180, 360, '#2a1618')
    p.ell(x - 7, 122, 3, 4, '#241418'), p.ell(x + 7, 122, 3, 4, '#241418')
    p.pie(x, 130, 9, 7, 0, 180, '#c01c34')
    p.ell(x + 27, 142, 6, 7, '#c8ccd4')
    p.text("SEPT '59", MARK, 27, 300, 262, '#5a3a4a')
    return p.done()


def photo_1959(K, i):
    pic(K, photo_png(), 0, 0, 16, 12, 0, -3, .20, 'photograph sharp')
    g = G('pin')
    s = len(g.v)
    g.lathe([(0, -1.0), (.7, -.8), (.8, -.3), (.4, 0)], .1, -.2, 5.2, C('#ecc040', .2, .3), 12, 'y')
    U(K, g)


def white_feather(K, i):
    """a gull was in the kitchen"""
    g = G('feather')
    w, sh, tip_, q = C('#fffaf0', .20), C('#dcd8dc', .14), C('#b0acb8', .10), C('#e8d8b0', .16)
    z = lambda a: .018 * a * a - .7
    N = 22
    for sd in (1, -1):
        for k in range(N):
            a = -6.6 + 16.0 * k / N
            t = k / (N - 1)
            h = (2.55 if sd > 0 else 1.9) * SIN(PI * min(1, .12 + t * .93)) ** .62
            if (sd, k) in ((1, 6), (1, 14), (-1, 10)):                          # torn a little, by the wind or by the cook
                h *= .45
            m = tip_ if k > N - 5 and sd > 0 else (w if k % 4 else sh)
            g.poly([(a, .02 * k, z(a)), (a + .95, .02 * k, z(a + .95)), (a + .95 - 1.4, .02 * k - .15, z(a) + sd * h), (a - 1.5, .02 * k - .15, z(a) + sd * h * .92)][::sd], m)
    for a, d in ((-7.2, 1.0), (-7.9, -.9), (-6.6, 1.6)):                        # down
        g.tube([(a + 1, -.1, z(a)), (a, -.1, z(a) + d * .8), (a - .9, -.1, z(a) + d * 1.5)], .16, w, 4)
    g.tube([(a, -.2, z(a)) for a in (-10, -8, -6, -3, 0, 3, 6, 9)], [.22, .3, .3, .26, .22, .18, .14, .08], q, 6)
    U(K, g)
    lamp(K, 0, 5)


@art2d.cached
def note_png(v=1):
    p = under.Pen(520, 360, '#fbf3da')
    for k in range(9):
        p.line([(0, 44 + k * 38), (520, 44 + k * 38)], '#c4d4e0', 2)
    p.line([(46, 0), (46, 360)], '#e8a8a0', 2)
    c = '#7a2450'
    p.text('FOR N.', MARK, 66, 66, 52, c, None, 'l', )
    p.text('ROOF.', MARK, 118, 262, 146, c, 400)
    p.line([(130, 200), (260, 208), (398, 196)], c, 7)
    p.text('BRING THE', MARK, 72, 268, 254, c, 440)
    p.text('CLIPBOARD.', MARK, 72, 268, 318, c, 440)
    return p.done()


def roof_note(K, i):
    x, y = X(K.u), D(K.y)
    r = math.radians(-3)

    def at(u, v):                                                               # the lower right corner does not stick
        a, c = (u - .5) * 26, (v - .5) * 18
        lift = 2.4 * max(0, u + (1 - v) - 1.45) ** 2 * 4
        return x + (a * COS(r) - c * SIN(r)) / 28, y - lift / 28, (a * SIN(r) + c * COS(r)) / UP
    leaf_(note_png(), at, 26, 18, '#e8dcc0', 'note sharp', glow=.18)
    g = G('tape noink')
    for a, c, q in ((-10.6, 8.2, -38), (10.4, 9.2, 34)):
        s = len(g.v)
        g.box(a - 3.0, a + 3.0, -.5, -.4, c - 1.1, c + 1.1, C('#e6d39a', .16))
        rot(g, s, q, 'y', (a, 0, c))
    U(K, g)


@art2d.cached
def card_png(kind, v=1):
    w, h = ((360, 280), (360, 280), (320, 400), (360, 440))[kind]
    p = under.Pen(w, h, ('#f8eed2', '#efe3c4', '#f2d98a', '#fbf4e0')[kind])
    ink, r = '#4a3a6a', random.Random(kind)

    def scrawl(x, y, L, c=ink, t=9, a=10):
        n = max(3, int(L / 9))
        p.line([(x + L * k / n, y + a * SIN(k * 2.3) * (.5 + .5 * r.random())) for k in range(n + 1)], c, t)
    if kind == 0:                                                               # a request
        p.rect(0, 0, w, 52, '#c8453c')
        p.rect(24, 22, 200, 32, '#f8e0c0')
        for y, L in ((96, 270), (146, 210), (196, 250)):
            p.line([(26, y + 18), (w - 26, y + 18)], '#c8b896', 3)
            scrawl(34, y, L)
        p.pie(292, 238, 13, 13, 180, 360, '#c8343a'), p.pie(314, 238, 13, 13, 180, 360, '#c8343a'), p.poly([(279, 237), (327, 237), (303, 262)], '#c8343a')
    elif kind == 1:                                                             # nobody has written on this side
        p.rect(10, 10, w - 10, h - 10, None, 6, '#dccba4', 4)
        p.ell(296, 214, 34, 30, None, '#d8b88c', 6)
    elif kind == 2:                                                             # a telegram: strips glued on a form
        p.rect(0, 0, w, 66, '#8a5a2c')
        p.text('TELEGRAM', BEBAS, 60, w / 2, 34, '#fff0c0', 280)
        for k, L in enumerate((250, 220, 262, 150)):
            y = 108 + k * 56
            p.rect(26, y, 26 + L, y + 34, '#fffaf0')
            for q in range(int(L / 20) - 1):
                if r.random() < .82:
                    p.rect(36 + q * 20, y + 9, 48 + q * 20, y + 25, '#3a2c38')
        p.ell(262, 350, 30, 30, None, '#a83a44', 6)
    else:                                                                       # a pad from the kitchen
        p.rect(0, 0, w, 44, '#6a4a7a')
        for k in range(9):
            p.ell(30 + k * 38, 22, 8, 8, '#d8c8dc')
        for k in range(7):
            y = 92 + k * 48
            p.line([(20, y + 18), (w - 20, y + 18)], '#b8cadc', 3)
            if k < 5:
                scrawl(34, y, (280, 230, 296, 180, 250)[k])
    return p.done()


def request_card(K, i):
    w, h = ((9, 7), (9, 7), (8, 10), (9, 11))[i]
    x, y = X(K.u), D(K.y)
    leaf_(card_png(i), lambda u, v: (x + (u - .5) * w / 28, y - 1.1 * SIN(PI * u) / 28 - .8 * (v - .5) ** 2 / 28, (v - .5) * h / UP), 10, 8, '#e0d0b0', 'request sharp', glow=.20)


# ================================================================================================ the big top
def drum_stool(K, i):
    g = G('drum stool')
    red, dk, seam, ch, patch = C('#a83a42', .08, .55), C('#5a1c28', .05), C('#d8707a', .1), C('#b8bcc8', .10, .3), C('#e4cc98', .14)
    for q in (-PI / 2 - .2, PI / 6 - .1, 5 * PI / 6 + .1):                       # three feet
        x, y = COS(q), SIN(q)
        g.tube([(0, 0, 4.6), (2.6 * x, 2.6 * y, 4.0), (5.0 * x, 5.0 * y, 1.6), (6.4 * x, 6.4 * y, .5)], [.7, .75, .7, .6], ch, 8)
        g.lathe([(0, 1.0), (.95, .9), (1.05, 0)], 6.5 * x, 6.5 * y, 0, C('#2a2430', .05), 10)
    g.lathe([(0, 9.6), (.7, 9.6), (.7, 2.2), (0, 2.2)], 0, 0, 0, ch, 12)
    for k in range(9):                                                          # the screw goes with the turn
        z = 3.0 + .72 * k
        g.tube([(.95 * COS(TAU * q / 10 - i * PI / 2), .95 * SIN(TAU * q / 10 - i * PI / 2), z + .72 * q / 10) for q in range(11)], .22, C('#e8ecf4', .13, .25), 5)
    g.lathe([(.7, 5.0), (1.5, 4.8), (1.5, 3.4), (.7, 3.2)], 0, 0, 0, C('#6a6676', .07), 12)
    s = len(g.v)
    g.lathe([(0, 9.2), (3.0, 9.2), (7.4, 9.7), (7.9, 10.2)], 0, 0, 0, dk, 34)
    g.lathe([(7.0, 12.4), (7.9, 11.6), (8.05, 10.8), (7.7, 10.0)], 0, 0, 0, red, 34)
    g.lathe([(0, 12.7), (3.0, 12.75), (5.6, 12.7), (7.0, 12.4)], 0, 0, 0, red, 34)
    for z, q in ((12.35, 7.15), (10.1, 7.85)):
        g.tube([(q * COS(TAU * k / 34), q * SIN(TAU * k / 34), z) for k in range(35)], .22, seam if z > 12 else C('#e2b85a', .12, .3), 5)
    g.lathe([(0, .5), (.7, .3), (.9, 0)], 0, 0, 12.7, dk, 12)
    s = len(g.v)                                                                # the patch, sewn on by somebody who drums better than he sews
    P = [(1.9, -2.3), (6.1, -1.9), (6.3, 1.5), (2.2, 2.4)]
    g.v += [(a, b, 12.86) for a, b in P]
    g.face([s, s + 1, s + 2, s + 3], patch)
    for k in range(4):
        (a, b), (c, d) = P[k], P[(k + 1) % 4]
        for q in (.2, .5, .8):
            x, y = a + (c - a) * q, b + (d - b) * q
            nx, ny = (x - 4.1) * .16, y * .16
            g.tube([(x - nx, y - ny, 12.95), (x + nx, y + ny, 12.95)], .17, dk, 4)
    rot(g, s, -20 + 90 * i, 'z')
    U(K, g)
    lamp(K, 10, 8)


def broom(K, i):
    g = G('broom')
    wd, lt, br, red, tie = C('#b98a54', .10), C('#dcb47c', .13), [C(c, .11) for c in ('#e2be66', '#cf9f44', '#efd07c', '#b8863a')], C('#c8343a', .12), C('#7a4a2a', .07)
    r = random.Random(8)
    g.lathe([(0, 46), (.7, 45.6), (.95, 44.6), (.85, 30), (.95, 12), (.95, 8.6)], 0, 0, 0, wd, 10)
    g.lathe([(.9, 25.6), (1.02, 25), (1.02, 19), (.9, 18.4)], 0, 0, 0, lt, 10)       # where two hands have held it for years
    g.lathe([(0, 46.4), (1.05, 46), (1.1, 44.2), (.95, 44)], 0, 0, 0, red, 10)
    g.lathe([(0, 11.4), (1.2, 11.2), (2.4, 9.4), (3.1, 7.4), (3.0, 6.4)], 0, 0, 0, tie, 14)
    for k in range(74):
        a = -1 + 2 * ((k * .618) % 1)
        b = r.uniform(-1, 1)
        x1, x0 = a * (6.8 + r.uniform(-.5, .4)), a * 2.7
        z1 = r.uniform(-.1, .7)
        g.tube([(x0, b * 1.5, 7.8), (x0 + (x1 - x0) * .5, b * 1.9, 4.2), (x1 + r.uniform(-.3, .3), b * 2.3, z1)], [.42, .40, .24], br[k % 4], 5, False)
    for z, w in ((6.7, 3.35), (5.2, 4.2)):
        g.tube([(w * COS(t), 2.2 * SIN(t), z + .2 * SIN(3 * t)) for t in (TAU * k / 18 for k in range(19))], .32, red, 5)
    U(K, g)
    lamp(K, 20, 9)


def aid_tin(K, i):
    """the first aid tin of the shop, open: a roll, scissors, a strip of plaster over the rim"""
    g = G('aid tin')
    en, in_, rim, lid = C('#3f8f86', .08), C('#2a4a50', .04), C('#8fd0c0', .14), C('#fff4e0', .20)
    gr, wh, sh, st = C('#1f7a58', .10), C('#fff8ea', .16), C('#d8ccb4', .1), C('#aab4c0', .13, .4)
    g.box(-9, 9, 0, .5, 0, 7.0, en)
    g.box(-9, 9, 9, 9.5, 0, 7.0, en)
    for a in (-9, 8.5):
        g.box(a, a + .5, 0, 9.5, 0, 7.0, en)
    g.box(-8.6, 8.6, .4, 9.1, .4, 3.0, in_)
    g.tube([(-9, 0, 7), (9, 0, 7), (9, 9.5, 7), (-9, 9.5, 7), (-9, 0, 7)], .34, rim, 6)
    # its lid stands open at the back
    g.slab(rounded(-9, 9, 6.6, 17.4, 1.4), 9.5, 10.1, en)
    g.slab(rounded(-7.9, 7.9, 7.4, 16.3, .9), 9.3, 9.5, lid)
    for x0, x1, z0, z1 in ((1.6, 3.4, 10.0, 15.4), (-.2, 1.6, 11.8, 13.6), (3.4, 5.2, 11.8, 13.6)):
        g.box(x0, x1, 9.0, 9.3, z0, z1, gr)
    g.box(-7.4, 7.4, -.14, 0, 1.4, 4.4, lid)
    g.box(-1.6, 1.6, -.5, 0, 5.2, 7.3, st)
    g.lathe([(0, -2.5), (2.5, -2.5), (2.5, 2.5), (0, 2.5)], -4.6, 4.2, 7.4, wh, 20, 'y')       # the roll, half out
    g.lathe([(0, -2.62), (1.5, -2.62), (1.5, -2.5)], -4.6, 4.2, 7.4, sh, 16, 'y')
    g.lathe([(0, -2.74), (.6, -2.74), (.6, -2.6)], -4.6, 4.2, 7.4, C('#8a7a68', .06), 12, 'y')
    g.box(1.6, 3.8, -.45, -.1, 2.6, 7.4, wh)                                     # its end hangs over the rim
    g.box(1.6, 3.8, -.45, 5, 7.2, 7.6, wh)
    for a, e in ((5.6, 7.6), (7.4, 5.4)):
        g.tube([(a, 6, 6.6), ((a + e) / 2, 6, 8.6), (e, 6, 11.0)], .34, st, 6)
    U(K, g)
    lamp(K, 14, 9)


def cable_coil(K, i):
    g = G('cable coil')
    bk, hi = C('#3a3646', .06, .30), C('#4a4658', .08, .30)
    r = random.Random(3)
    for k in range(6):                                                          # six turns, none like the other
        ra, rc = 6.6 + r.uniform(-.7, .7), 7.6 + r.uniform(-.8, .9)
        da, tilt = r.uniform(-.7, .7), r.uniform(-.12, .12)
        pts = [(da + ra * SIN(t) + tilt * rc * COS(t), -1.8 + .75 * k + .5 * SIN(2 * t), -rc + .6 + rc * COS(t)) for t in (TAU * q / 26 for q in range(27))]
        g.tube(pts, .62, hi if k % 2 else bk, 6)
    g.tube([(-.4, -2.6, .9), (.4, -3.1, .2), (.9, -3.0, -1.4), (.5, -2.4, -2.4)], 1.0, C('#c8a04a', .1), 7)             # what ties it
    end = [(5.6, 0, -9.5), (7.6, -1, -13), (8.6, -2, -18), (9.2, -3, -23), (11.0, -4, -27.0), (14, -6, -28.4), (19, -8, -28.5), (24, -5, -28.5), (29, -2, -28.5), (32.6, -3, -28.5)]
    g.tube(soft(end), .62, bk, 6)
    s = len(g.v)
    g.lathe([(0, 0), (.9, 0), (1.25, .5), (1.25, 3.0), (.7, 3.3), (.6, 4.8), (0, 5.4)], 32.4, -3, -28.3, C('#d8dce4', .13, .25), 12)
    g.lathe([(1.3, 1.0), (1.4, 1.2), (1.3, 1.5)], 32.4, -3, -28.3, C('#c8343a', .13), 12)
    rot(g, s, 82, 'y', (32.4, -3, -28.3))
    U(K, g)
    lamp(K, -8, 9)


def canvas_roll(K, i):
    """fifteen hundredweight of circus, or the first bundle of it: folded lengthwise, tied three times, its scalloped edge hangs out"""
    g = G('canvas')
    red, cream, dr, dc, rope = C('#c23a40', .08), C('#f2e2c0', .12), C('#8a2230', .05), C('#c0a880', .08), C('#a87a44', .08)
    N, M = 112, 34
    L = 37.

    def mid_(t):
        a = -L + 2 * L * t
        if i == 0:
            return a, 4.0 - 9.5 * SIN(PI * t) ** .9, 1.
        return a, 5.5 - 19 * abs(2 * t - 1) ** 2.1, 1.

    ties = (.13, .5, .87)

    def ring(t):
        a, c, _ = mid_(t)
        q = 1e-3
        (a0, c0, _), (a1, c1, _) = mid_(max(0, t - q)), mid_(min(1, t + q))
        n = math.hypot(a1 - a0, c1 - c0)
        nx, nz = -(c1 - c0) / n, (a1 - a0) / n
        k = 1. - .24 * max(math.exp(-((t - e) / .022) ** 2) for e in ties)
        k *= .86 + .14 * SIN(PI * t) ** .5
        out = []
        for j in range(M):
            h = TAU * j / M
            fold = 1 + .055 * SIN(5 * h + 3 * SIN(9 * t)) + .04 * SIN(11 * h + 14 * t) + .02 * SIN(40 * t + 2 * h)
            # flat rather than round: it is folded, not rolled
            r1, r2 = 9.6 * k * fold, 11. * k * fold
            cz, cy = COS(h), SIN(h)
            cz = math.copysign(abs(cz) ** .78, cz)
            out.append((a + nx * r1 * cz, -r2 * cy, c + nz * r1 * cz))
        return out
    s = len(g.v)
    for n in range(N + 1):
        g.v += ring(n / N)
    band = lambda n: int(n / N * 14) % 2
    for n in range(N):
        for j in range(M):
            k = (j + 1) % M
            m = red if band(n) == 0 else cream
            g.face([s + n * M + j, s + n * M + k, s + (n + 1) * M + k, s + (n + 1) * M + j], m, True)
    for q in range(5):                                                          # the creases of its folding, darker where they are deep
        for lo in range(14):
            pts = []
            for e in range(7):
                t = (lo + e / 6) / 14
                h = (-PI / 2 - 3 * SIN(9 * t) + TAU * q) / 5 % TAU
                v = ring(t)
                w = h / TAU * M
                j, f = int(w) % M, w % 1
                if .12 * PI < h < .92 * PI:
                    pts.append(tuple(v[j][x] + (v[(j + 1) % M][x] - v[j][x]) * f for x in range(3)))
            if len(pts) > 2:
                g.tube(pts, .30 + .16 * SIN(3 * lo + q), dr if lo % 2 == 0 else dc, 5)
    for n, sd in ((0, -1), (N, 1)):                                              # its ends show how often it is folded
        a, c, _ = mid_(n / N)
        g.face([s + n * M + j for j in range(M)][::sd], cream if sd < 0 else dr)
        for q in range(1, 4):                                                   # one layer in the other
            v = ring(n / N)
            cen = [sum(p[x] for p in v) / M for x in range(3)]
            g.tube([tuple(cen[x] + (p[x] - cen[x]) * q * .27 + (sd * (1.1 - .2 * q) if x == 0 else 0) for x in range(3)) for p in v + v[:1]], .55, (dc, red, cream)[q - 1], 5)
    for e in ties:
        for d in (-.008, .008):
            p = ring(e + d)
            cen = [sum(v[q] for v in p) / M for q in range(3)]
            g.tube([tuple(cen[q] + (v[q] - cen[q]) * 1.06 for q in range(3)) for v in p + p[:1]], .62, rope, 6)
        p = ring(e)[M // 4 + 1]
        g.ball(p[0], p[1] - .6, p[2], 1.2, rope, 8)
        for sd in (-1, 1):
            g.tube([(p[0], p[1] - .8, p[2]), (p[0] + sd * 1.8, p[1] - 1.2, p[2] - 1.4), (p[0] + sd * 2.2, p[1] - 1.0, p[2] - 4.2)], .42, rope, 5)
    U(K, g)
    lamp(K, 0, 26, s=1.1)


# ================================================================================================ streets, stations, roofs
def hand_flowers(K, i):
    """from Birdie's own garden, which is four tubs behind the carousel"""
    g = G('hand flowers')
    st_, leaf = C('#4c8a40', .08), C('#6aa850', .10)
    kinds = [(-5.6, 11.0, 2.7, '#f2c23c', '#8a4a1c', 9), (-1.8, 14.4, 2.9, '#e8604c', '#5a1c24', 11), (2.6, 12.8, 2.8, '#fbf4e4', '#f0b43a', 10), (6.2, 9.8, 2.6, '#c07ad4', '#f6dc6a', 12),
             (-3.0, 8.8, 2.3, '#fbf4e4', '#f0b43a', 9), (1.6, 8.6, 2.5, '#f2c23c', '#8a4a1c', 8)]
    for n, (a, c, r, col, eye, k_) in enumerate(kinds):
        b = -1.6 - .5 * n
        g.tube([(a * -.22, 0, -3.8 - (n % 3) * .5), (0, -.5, .6), (a * .45, -.6, c * .5), (a, b + 1.4, c)], .38, st_, 6)
        m, m2 = C(col, .15), C(col, .09)
        s = len(g.v)
        for k in range(k_):
            t = TAU * k / k_ + n
            g.slab([(a + r * f * COS(t + e), c + r * f * SIN(t + e)) for f, e in ((.2, -.35), (.85, -.27), (1.1, 0), (.85, .27), (.2, .35))], b - .25 - .22 * (k % 2), b, m if k % 2 else m2)
        g.ball(a, b - .4, c, r * .40, C(eye, .13), 10, ry=.7)
        rot(g, s, (-16, 4, 10, -18, -26, -24)[n], 'x', (a, b, c))
    for a, c, q, L in ((-6.6, 6.2, -58, 5.0), (6.4, 5.6, 56, 4.8), (-.2, 6.0, 6, 5.5), (4.4, 14.6, 30, 4.0), (-5.0, 14.6, -26, 4.0)):
        s = len(g.v)
        g.slab([(a, c - L / 2), (a + 1.1, c - L / 5), (a + .8, c + L / 4), (a, c + L / 2), (a - .8, c + L / 4), (a - 1.1, c - L / 5)], -.4, -.1, leaf)
        rot(g, s, q, 'y', (a, 0, c))
    g.lathe([(1.0, 2.0), (1.35, 1.7), (1.35, .6), (1.0, .3)], 0, -.4, 0, C('#e2c08a', .14), 12)                          # string
    for sd in (-1, 1):
        g.tube([(0, -1.8, 1.2), (sd * 1.6, -2.0, 2.0), (sd * 2.1, -2.0, .8), (sd * .5, -1.9, .9)], .24, C('#e2c08a', .14), 5)
    g.tube([(0, -1.8, 1.0), (.7, -2.1, -1.2), (.2, -2.1, -2.8)], .22, C('#e2c08a', .14), 5)
    U(K, g)
    lamp(K, 8, 8)


def hand_lantern(K, i):
    g = G('hand lantern')
    m, hi, br = C('#4a5068', .06, .35), C('#8088a4', .09, .3), C('#d8a848', .13, .3)
    g.tube([(-4.0, 0, -5.6), (-3.8, 0, -2.6), (-2.0, 0, -.6), (0, 0, 0), (2.0, 0, -.6), (3.8, 0, -2.6), (4.0, 0, -5.6)], .36, hi, 6)
    g.lathe([(0, -2.9), (.9, -3.0), (1.1, -4.0), (2.4, -4.4), (3.4, -5.6), (3.4, -6.0), (0, -6.0)], 0, 0, 0, m, 20)
    g.lathe([(0, -6.0), (2.5, -6.1), (3.3, -8.4), (3.2, -10.6), (2.5, -12.4), (0, -12.4)], 0, 0, 0, emit('#ffb648', 1.2, 1.25), 20)
    f = [[(0, 2.6), (.75, .9), (1.0, -.4), (.6, -1.5), (-.6, -1.5), (-1.0, -.4), (-.6, .7)], [(.9, 2.2), (.9, .8), (.9, -.5), (.55, -1.5), (-.6, -1.5), (-1.1, -.3), (-.4, .8)]][i]
    g.slab([(a * 1.1, c * 1.1 - 9.7) for a, c in f][::-1], -4.0, -3.7, emit('#fff2c0', 4, 3.4))
    for q in (-2.6, 2.6):                                                       # the wire in front of the glass
        g.tube([(q * .8, -3.0, -6.2), (q, -3.2, -9.2), (q * .8, -3.0, -12.4)], .24, m, 5)
    g.lathe([(3.3, -.3), (3.6, 0), (3.3, .3)], 0, 0, -7.6, m, 20)
    g.lathe([(2.4, -12.2), (3.9, -12.6), (4.2, -13.4), (4.2, -15.0), (3.8, -15.6), (0, -15.6)], 0, 0, 0, m, 20)
    g.lathe([(4.2, -13.6), (4.35, -13.9), (4.2, -14.2)], 0, 0, 0, br, 20)
    g.lathe([(0, -.6), (.8, -.5), (.8, .6)], 3.4, -2.8, -14.2, br, 10, 'y')
    U(K, g)
    lamp(K, -8, 7)


def long_lever(K, i):
    """what starts the winding engine of 1931: a cast foot, a post, a toothed quadrant. The bar is lever_arm, the script turns it"""
    g = G('long lever')
    ir, hi, br, dk = C('#4f7c80', .07, .3), C('#86b0ac', .11, .3), C('#e0ac48', .14, .3), C('#2c3c48', .04, .3)
    g.box(-7.4, 7.4, -3.4, 3.4, 0, 1.5, ir, top=hi)
    g.box(-5.4, 5.4, -2.6, 2.6, 1.5, 2.5, ir, top=hi)
    for a in (-6.3, 6.3):
        g.ball(a, -2.6, 1.7, .75, br, 8)
    g.slab([(-3.6, 2.4), (3.6, 2.4), (2.2, 7), (1.9, 12), (-1.9, 12), (-2.2, 7)], -1.6, 1.6, ir)
    g.slab([(-1.2, 3.8), (1.2, 3.8), (.7, 10), (-.7, 10)], -1.9, -1.6, dk)
    g.lathe([(0, -1.9), (4.2, -1.9), (4.9, -1.2), (4.9, 1.4), (0, 1.4)], 0, 0, 15, ir, 26, 'y')
    q = [(8.4 * COS(t), 15 + 8.4 * SIN(t)) for t in (math.radians(-22 + 100 * k / 14) for k in range(15))]      # the quadrant he pulls it along
    g.tube([(a, 1.2, c) for a, c in q], .8, hi, 6)
    for k in (0, 4, 9, 14):
        g.ball(q[k][0], .6, q[k][1], .95, br, 8)
    for t in (-.38, 1.36):
        g.rod((3.6 * COS(t), 1.2, 15 + 3.6 * SIN(t)), (8.4 * COS(t), 1.2, 15 + 8.4 * SIN(t)), .6, ir, 6)
    U(K, g)
    lamp(K, 14, 8)


def lever_arm(K, i):
    g = G('lever arm')
    st, red, br = C('#a9bcc0', .13, .4), C('#d0483a', .13), C('#e8b84a', .15, .3)
    g.lathe([(0, 14.4), (1.05, 14.2), (1.25, 8), (1.5, 0), (1.5, -1.6), (0, -2)], 0, 0, 0, st, 12)
    g.lathe([(0, 21.2), (1.3, 21), (1.75, 20), (1.55, 17.6), (1.75, 15.2), (1.3, 14.2), (0, 14)], 0, 0, 0, red, 14)
    g.lathe([(0, -2.9), (1.4, -2.8), (2.2, -2.2), (2.2, -1)], 0, 0, 0, br, 16, 'y')
    U(K, g)
    lamp(K, 10, 8)


def arthur_trunk(K, i):
    """canvas over wood. It has stood in the office since May 1939, and the label says where it wants to go"""
    g = G('trunk')
    can, cd, wd, lea, br = C('#6a8456', .07), C('#4a6040', .05), C('#c08a50', .09), C('#8a5430', .07), C('#e4b858', .13, .3)
    W, H, B = 16.6, 12.4, 8.4
    g.box(-W, W, 0, B, .5, 8.7, can)
    g.box(-W, W, -.25, B, 8.9, H, can, top=can)
    g.box(-W + .1, W - .1, .1, B, 8.6, 9.0, C('#2a2420', .03))
    for z0, z1 in ((.3, 1.7), (7.4, 8.6), (9.0, 10.0)):                          # beech laths
        g.box(-W - .2, W + .2, -.65, 0, z0, z1, wd)
    for b in (.2, 4, 7.4):
        g.box(-W - .1, W + .1, b, b + .9, H, H + .35, wd)
    for sx in (-1, 1):
        for z0, z1 in ((0, 3.0), (6.8, 8.7), (9.0, H + .4)):
            x0, x1 = sorted((sx * (W + .4), sx * (W - 2.4)))
            g.box(x0, x1, -.9, 1.2, z0, z1, br)
            g.ball(sx * (W - 1.0), -.95, (z0 + z1) / 2, .34, C('#fff0b4', .2), 7)
    for a in (-9.0, 9.0):
        g.box(a - 1.4, a + 1.4, -1.0, B + .1, H + .3, H + .75, lea)
        g.box(a - 1.4, a + 1.4, -1.05, -.65, .2, H + .75, lea)
        for z in range(6):
            for e in (-1.05, 1.05):
                g.box(a + e - .11, a + e + .11, -1.12, -1.05, 1.0 + z * 2.0, 1.9 + z * 2.0, C('#dcae78', .1))
        buckle(g, a, 6.4, -1.05, 1.9, br)
    g.box(-1.9, 1.9, -1.0, -.6, 6.9, 10.6, br)
    g.lathe([(0, -.3), (.5, -.3), (.5, 0)], 0, -1.0, 8.2, C('#2a2024', .03), 8, 'y')
    s = len(g.v)
    g.box(-5.9, 5.9, -.35, 0, 2.1, 6.4, C(CREAM, .2))
    g.box(-5.9, 5.9, -.4, -.35, 5.8, 6.4, C('#2f6f7e', .15)), g.box(-5.9, 5.9, -.4, -.35, 2.1, 2.6, C('#2f6f7e', .15))
    rot(g, s, 2, 'y', (0, 0, 4))
    for a, c, w in ((-13.4, 4.2, 1.2), (13.2, 5.2, 1.0), (4.2, 11.6, 1.6)):
        g.box(a - w, a + w, -.3, 0, c, c + .25, C('#a8bc88', .08))
    U(K, g)
    say(K, 'THE SEA', 0, 4.2, 2.4, '#5a2430', -.5, SLAB, 9.6, -2)
    lamp(K, 10, 12)


def curb_lamp(K, i):
    """the lamp at the kerb outside the diner, a little of the street's rust on it"""
    g = G('curb lamp')
    m, lt = C('#3a3450', .05, .45), C('#6a6488', .08, .4)
    g.lathe([(0, 6.2), (.95, 6.0), (1.25, 5.2), (1.9, 3.6), (2.0, 1.2), (2.8, .8), (2.9, 0)], 0, 0, 0, m, 14)
    g.lathe([(1.95, 1.5), (2.15, 1.25), (1.95, 1.0)], 0, 0, 0, lt, 14)
    g.lathe([(0, 45), (.62, 45), (.95, 6)], 0, 0, 0, m, 12)
    for z in (13, 31, 41):
        g.lathe([(.9, .5), (1.25, .2), (1.25, -.2), (.9, -.5)], 0, 0, z, lt, 12)
    g.box(-.95, .95, -1.25, -.9, 15.5, 19.5, C('#d8cfb8', .12))                  # its number
    g.box(-.55, .55, -1.35, -1.25, 16.4, 18.6, C('#3a3040', .05))
    g.tube([(0, 0, 44.6), (.2, 0, 46.6), (1.2, 0, 47.9)], [.7, .7, .8], m, 8)
    s = len(g.v)
    g.lathe([(0, 51.2), (.7, 51.0), (.9, 50.2), (2.4, 49.7), (4.3, 47.9), (4.5, 47.3), (0, 47.5)], 1.0, 0, 0, m, 20)
    g.lathe([(4.35, 47.7), (4.65, 47.4), (4.35, 47.1)], 1.0, 0, 0, lt, 20)
    g.lathe([(3.3, 47.3), (2.9, 45.6), (1.6, 44.7), (0, 44.4)], 1.0, 0, 0, emit('#ffe2a0', 3.2, 2.7) if i else C('#8a86a0', .10, .2), 18)
    U(K, g)


def gray_files(K, i):
    g = G('gray files')
    r = random.Random(12)
    z = 0.
    for k in range(5):
        c = C(('#767d90', '#9aa1b2', '#656c80', '#8b92a6', '#747b90')[k], .09)
        da, h = (-.6, .9, -.3, 1.1, -.2)[k], (2.4, 2.1, 2.7, 2.0, 2.3)[k]
        s = len(g.v)
        g.box(-11.2 + da, 11.2 + da, -.4, 14, z, z + .62, c)
        g.box(-11.2 + da, 11.2 + da, -.4, 14, z + h - .62, z + h, c)
        g.box(-11.2 + da, -10.8 + da, 0, 14, z, z + h, c)
        for q in range(3):
            e = r.uniform(0, .6)
            g.box(-10.6 + da, 10.4 + da + e, .3 + .2 * q, 13.6, z + .62 + q * (h - 1.24) / 3, z + .58 + (q + 1) * (h - 1.24) / 3, C(('#f2ead6', '#d8ccb0', '#fbf4e2')[q], .14))
        a = (-6.5, 5.0, -1.5, 7.5, -5.0)[k]
        g.box(a - 1.9 + da, a + 1.9 + da, -.75, .1, z + .5, z + h - .35, C(('#e8c860', '#d8705c', '#f4ecd8', '#7fae92', '#e8c860')[k], .13))      # tabs
        rot(g, s, (0, -2.5, 2, -3, 1.5)[k], 'z', (0, 7, 0))
        z += h + .08
    s = len(g.v)
    g.box(-5.6, 5.2, 3, 9.6, z, z + .06, C('#f6eeda', .17))                      # LAMPS, 1 TO 100
    for q in range(4):
        g.box(-4.4, 3.6 - (q % 2) * 2.4, 4.0 + q * 1.4, 4.35 + q * 1.4, z + .06, z + .10, C('#5a5468', .06))
    g.lathe([(0, z + .05), (2.6, z + .05), (2.4, z + .09), (0, z + .09)], 7.6, 10.4, 0, C('#8a6038', .08), 16)    # somebody's coffee
    s = len(g.v)
    y0, x = 5.0, -8.6
    g.lathe([(0, 0), (.62, 0), (.62, 1.0), (.5, 1.0)], x, y0, z + .7, C('#e8909a', .15), 8)
    g.lathe([(.66, 1.0), (.66, 1.9)], x, y0, z + .7, C('#d8dce4', .14, .3), 8)
    g.lathe([(.62, 1.9), (.62, 12.6)], x, y0, z + .7, C('#f0b83a', .16), 6, smooth=False)
    g.lathe([(.62, 12.6), (.22, 14.2)], x, y0, z + .7, C('#ecd0a0', .16), 8)
    g.lathe([(.22, 14.2), (0, 14.9)], x, y0, z + .7, C('#2a2430', .05), 8)
    rot(g, s, 90, 'y', (x, y0, z + .7))
    rot(g, s, 14, 'z', (-1, y0, 0))
    U(K, g)
    lamp(K, 8, 9)


def third_sandwich(K, i):
    """tuna, for two; it was cut into three so that nobody has to have the last piece"""
    g = G('sandwich')
    crust, crumb, tuna_, sal, tom = C('#c88a48', .10), C('#f6e2b0', .16), C('#dcae9a', .14), C('#86bc54', .13), C('#d8483a', .14)
    r = random.Random(20 + i)
    tri = [(-3.2, 0), (3.2, 0), (3.2 if i == 2 else 2.4, 5.2), (-2.6 if i == 2 else -2.4, 5.2)]

    def wedge(z0, z1, m, k=1., sk=0.):
        W = (3.3 + .15 * (i == 1)) * k
        front = [(-W, 0), (W, 0)]
        if i == 1:                                                              # somebody could not wait
            front = [(-W, 0), (-.2, 0), (.1, 1.1), (.9, 1.7), (1.5, 2.6), (2.5, 2.7), (W, 3.4)]
        pts = [(a + sk, b - (k - 1) * 1.5) for a, b in front] + [(W * .82 + sk, 5.4), (-W * .82 + sk, 5.4)]
        s = len(g.v)
        n = len(pts)
        g.v += [(a, b, z0) for a, b in pts] + [(a, b, z1) for a, b in pts]
        for q in range(n):
            e = (q + 1) % n
            g.face([s + q, s + e, s + n + e, s + n + q], m if q < n - 3 else crust)
        g.face([s + n + q for q in range(n)], crust if m == crumb else m)
        g.face([s + q for q in reversed(range(n))], crust if m == crumb else m)
    wedge(0, 1.6, crumb)
    wedge(1.6, 1.95, tom, 1.0, .1)
    wedge(1.95, 3.5, tuna_, 1.03)
    for k in range(9):                                                          # lettuce looks out
        a = -3.4 + .82 * k
        b = -.35 + (0 if i != 1 or a < -.2 else min(3.2, (a + .2) * 1.0))
        g.ball(a, b, 3.65 + .25 * (k % 2), .62, sal, 7, rz=.38, ry=.8)
    for k in range(5):
        g.ball(-2.6 + 1.3 * k + r.uniform(-.2, .2), .05 + (0 if i != 1 or k < 3 else 1.9), 2.5 + r.uniform(-.3, .5), .42, C('#f0cdb8', .15), 6)
    wedge(3.9, 5.6, crumb, 1., (-.2, .1, .25)[i])
    if i != 1:
        g.box(-3.1, 3.1, -.03, .02, 5.2, 5.6, crust)
    g.box(-3.1, .0 if i == 1 else 3.1, -.03, .02, 0, .35, crust)
    rot(g, 0, (6, -5, 9)[i], 'z', (0, 2, 0))
    U(K, g)
    lamp(K, 3, 5)


def plate_roof(K, i):
    g = G('plate roof')
    w, sh, bl = C('#f4eee2', .13, .3), C('#c8c4c8', .09), C('#3f78a8', .13, .3)
    g.lathe([(0, .9), (8.2, .9), (9.0, 1.3), (11.9, 2.4), (12.2, 2.4)], 0, 0, 0, w, 44)
    g.lathe([(12.2, 2.4), (12.35, 2.15), (11.9, 1.9), (8.8, .6), (7.4, 0), (0, 0)], 0, 0, 0, sh, 44)
    g.lathe([(11.3, 2.24), (11.9, 2.46)], 0, 0, 0, bl, 44), g.lathe([(9.6, 1.58), (9.9, 1.69)], 0, 0, 0, bl, 44)
    g.slab([(6.6, 1.65), (8.4, 1.95), (7.4, 2.4)][::1], -10.9, -10.7, C('#8a7a78', .05))                                  # chipped
    r = random.Random(2)
    for k in range(9):
        t = r.uniform(PI, TAU)
        g.ball(r.uniform(3, 9) * COS(t), r.uniform(5, 9) * SIN(t), 1.3, .34, C('#d8a860', .13), 5)
    U(K, g)
    lamp(K, 3, 7)


def air_lamp(K, i):
    """ON AIR, for one listener"""
    g = G('air lamp')
    dk, br = C('#3a3444', .05, .35), C('#d0a850', .12, .3)
    g.lathe([(0, 1.6), (2.9, 1.6), (3.3, 1.2), (3.3, 0)], 0, 0, 0, dk, 18)
    g.lathe([(0, 2.6), (2.5, 2.6), (2.7, 1.6)], 0, 0, 0, br, 18)
    g.lathe([(0, 8.0), (1.0, 7.7), (2.0, 6.6), (2.3, 5.2), (2.2, 2.6)], 0, 0, 0, emit('#ff4a34', 3.0, 2.3) if i else C('#7a2430', .06, .15), 20)
    if i:
        g.ball(-.2, -2.35, 5.0, .9, emit('#ffd0a8', 4, 3.6), 10, ry=.2, rz=1.3)
    else:
        g.ball(-.9, -2.0, 6.0, .42, C('#f0c0b8', .2), 8, ry=.2)
    for q in (-1.7, 0, 1.7):                                                    # a cage of three wires
        g.tube([(q, -(5.9 - q * q) ** .5 * .98, 2.4), (q * 1.05, -(6.4 - q * q) ** .5, 5.0), (q * .6, -1.6, 7.4), (0, 0, 8.4)], .17, dk, 5)
    g.lathe([(2.45, 5.5), (2.62, 5.3), (2.45, 5.1)], 0, 0, 0, dk, 20)
    U(K, g)


def letter_bundle(K, i):
    """forty-nine letters to one address, 1940 to 1988"""
    g = G('letters')
    r = random.Random(49)
    pal = [C(c, .13) for c in ('#f6ecd0', '#e8d4a4', '#d8bf88', '#f0e2bc', '#dcc698')]
    z = 0.
    for k in range(13):
        h = r.uniform(.34, .56)
        s = len(g.v)
        a = r.uniform(-.35, .35)
        g.box(-5.6 + a, 5.6 + a, r.uniform(-.3, .2), 7.6, z, z + h, pal[(k * 3) % 5])
        rot(g, s, r.uniform(-3, 3), 'z', (0, 4, 0))
        z += h + .09
    g.box(-5.7, 5.7, 0, 7.7, z, z + .4, pal[0])
    z += .42
    g.box(3.0, 5.0, 5.2, 7.2, z, z + .04, C('#b8404a', .14))                     # the stamp of 1988
    g.box(3.5, 4.5, 5.6, 6.8, z + .04, z + .06, C('#f4d8b0', .16))
    for q, L in enumerate((5.4, 6.2, 4.2)):
        g.box(-3.6, -3.6 + L, 4.7 - 1.4 * q, 5.1 - 1.4 * q, z, z + .05, C('#4a4468', .06))
    wire = C('#d8402e', .15, .3)
    for x in (-.7, .1):
        g.tube([(x, -.6, -.3), (x, -.75, z * .5), (x, -.6, z + .3), (x, 3.8, z + .35), (x, 8.0, z + .3), (x, 8.2, 0)], .32, wire, 6)
    g.tube([(-6.1, 3.4, -.2), (-6.2, 3.4, z * .5), (-5.9, 3.4, z + .3), (0, 3.4, z + .4), (5.9, 3.4, z + .3), (6.2, 3.4, z * .5), (6.1, 3.4, -.2)], .32, wire, 6)
    for sd in (-1, 1):                                                          # signal wire does not make a bow. He has tried
        g.tube([(-.3, 3.4, z + .6), (sd * 2.0, 2.8, z + 1.9), (sd * 3.4, 2.4, z + 1.2), (sd * 2.2, 2.0, z + .6), (-.3, 3.0, z + .7)], .30, wire, 6)
        g.tube([(-.3, 3.4, z + .6), (sd * 1.5, 1.0, z + .9), (sd * 2.4, -1.2, z + .6 - (sd > 0) * .7)], .28, wire, 6)
    rot(g, 0, 26, 'x', (0, 3.8, z / 2))
    rot(g, 0, -4)
    g.v[:] = [(a, b, c - z / 2) for a, b, c in g.v]
    U(K, g)
    lamp(K, 0, 6)


@art2d.cached
def arrived_png(v=1):
    """the right half of the board of rooms/sx_sea.py in its last state, on a plate of its own: he has had it ready since 1939"""
    from rooms import sx_sea
    im = Image.open(sx_sea.board(True)).convert('RGBA')
    k = im.width / 160.
    im = im.crop((int(86 * k), int(1.9 * k), int(157.6 * k), int(13.1 * k)))
    d = ImageDraw.Draw(im)
    w, h = im.size
    d.rectangle((0, 0, w - 1, h - 1), outline='#2c4a44', width=int(.34 * k))
    d.line((0, 0, w, 0), fill='#5a7a70', width=int(.3 * k))
    for x in (2.6, w / k - 2.6):
        q = [x * k - 5, h / 2 - 5, x * k + 5, h / 2 + 5]
        d.ellipse(q, fill='#d8a850')
        d.line((q[0] + 2, h / 2 + 2, q[2] - 2, h / 2 - 2), fill='#4a3420', width=2)
    return im


def arrived_plate(K, i):
    """middle of the plate = the anchor. In the room the board hangs at u 363, y 85"""
    pic(K, arrived_png(), 0, 0, 71.6, 11.2, 0, 0, .30, 'arrived solid sharp')


@art2d.cached
def spoon_png(v=1):
    p = under.Pen(300, 60)
    p.text('LUCKY SPOON', SLAB, 46, 150, 30, '#b8323a', 290)
    return p.done()


def spoon_plate(K, i):
    g = G('spoon plate')
    w, sh, red = C('#fffaf0', .15, .3), C('#d0c8c8', .10), C('#d23a3e', .15, .3)
    g.lathe([(0, .5), (3.8, .5), (4.3, .8), (6.1, 1.5), (6.3, 1.5)], 0, 0, 0, w, 36)
    g.lathe([(6.3, 1.5), (6.4, 1.3), (6.1, 1.1), (4.2, .2), (3.5, -.5), (0, -.5)], 0, 0, 0, sh, 36)
    g.lathe([(5.6, 1.38), (6.0, 1.56)], 0, 0, 0, red, 36)
    g.lathe([(6.42, 1.45), (6.46, 1.3), (6.40, 1.15)], 0, 0, 0, red, 36)
    if i:                                                                       # fried fish, as on every Saturday, peas and half a lemon
        g.ball(-.6, .4, 2.0, 3.3, C('#d98a34', .13), 14, rz=1.7, ry=2.0)
        g.ball(-2.6, -.2, 2.6, 1.5, C('#eeb04e', .15), 10, rz=1.0, ry=1.2), g.ball(1.0, .2, 2.9, 1.5, C('#f0b85a', .15), 10, rz=.9, ry=1.2)
        g.slab([(2.0, 1.4), (4.6, .8), (4.8, 2.8), (3.4, 2.2)], .2, .7, C('#c87428', .12))
        r = random.Random(1)
        for k in range(9):
            g.ball(3.0 + r.uniform(-.9, .9), -1.7 + r.uniform(-.7, .7), 1.4 + .4 * (k % 2), .48, C('#7cc04c', .16), 6)
        g.ball(-3.4, -2.0, 1.7, .95, C('#ffe04c', .2), 10, rz=.8)
        g.ball(-3.4, -2.7, 1.8, .6, C('#fff6b8', .24), 8, ry=.3)
    U(K, g)
    lamp(K, 2, 4)


def lamp_wreath(K, i):
    """nine paper flowers round the head lamp of Number Nine"""
    g = G('wreath')
    wire = C('#5a7a48', .08)
    g.tube([(8.5 * COS(TAU * k / 40), .6, 8.5 * SIN(TAU * k / 40)) for k in range(41)], .7, wire, 6)
    for k in range(18):                                                         # leaves between them
        t = TAU * (k + .25 + .5 * (k % 2)) / 18
        s = len(g.v)
        R = 8.5 + (2.4 if k % 2 else -2.0)
        a, c = R * COS(t), R * SIN(t)
        g.slab([(a - .2, c - 1.9), (a + .95, c - .3), (a + .1, c + 2.0), (a - .85, c - .2)], .1, .4, C('#6aa858', .10))
        rot(g, s, 90 - math.degrees(t) + (24 if k % 2 else 160), 'y', (a, .2, c))
    for k in range(9):
        t = TAU * k / 9 + .17
        a, c = 8.5 * COS(t), 8.5 * SIN(t)
        col, two, eye = (('#f2b83a', '#ffdc7c', '#9a4a24'), ('#e8647a', '#ffa8b4', '#f6d878'), ('#f8eed8', '#fffaf0', '#e08a3a'))[k % 3]
        r = 3.35 + .2 * (k % 2)
        s = len(g.v)
        for ring, (f, m, n, b) in enumerate(((1., C(col, .13), 8, -.4), (.68, C(two, .16), 7, -1.0))):
            for q in range(n):
                h = TAU * q / n + ring * .4 + k
                g.poly([(a + r * f * .2 * COS(h), b, c + r * f * .2 * SIN(h)), (a + r * f * .86 * COS(h - .36), b - .1, c + r * f * .86 * SIN(h - .36)), (a + r * f * 1.05 * COS(h), b - .8, c + r * f * 1.05 * SIN(h)),
                        (a + r * f * .86 * COS(h + .36), b - .1, c + r * f * .86 * SIN(h + .36))], m)
        g.ball(a, -1.3, c, r * .28, C(eye, .14), 9)
        rot(g, s, -14, 'x', (a, 0, c))
        rot(g, s, 8 * COS(t), 'z', (a, 0, c))
    for sd, L in ((-1, 5.2), (1, 6.4)):                                          # two ends of red ribbon
        g.tube([(sd * .6, -1.6, -9.4), (sd * 1.8, -1.6, -11.2), (sd * 1.4, -1.6, -9.0 - L * .55), (sd * 2.6, -1.6, -8.6 - L * .75)], .36, C('#d8303a', .14), 5)
    U(K, g)
    lamp(K, 0, 9)


def wet_sack(K, i):
    """CITY MAIL off its hook at Canal Street: dry above, black with water below"""
    g = G('wet sack')
    dry_, wet, line, rope = C('#cfb98a', .09), C('#6a5c4c', .04, .28), C('#938062', .06, .5), C('#a87848', .09)
    N, M = 90, 72
    prof = [(0, 0), (4.2, .1), (6.6, 1.2), (7.7, 3.4), (7.6, 6.2), (6.6, 9.0), (5.0, 11.4), (3.0, 13.2), (1.5, 14.2), (1.3, 14.8), (2.0, 16.0), (2.5, 17.2)]

    def at(v):
        q = v * (len(prof) - 1)
        k = min(int(q), len(prof) - 2)
        t = q - k
        return tuple(prof[k][e] + (prof[k + 1][e] - prof[k][e]) * t for e in (0, 1))
    s = len(g.v)
    for n in range(N + 1):
        r, z = at(n / N)
        for j in range(M):
            t = TAU * j / M
            f = 1 + (.035 + .10 * max(0, (z - 9) / 6)) * SIN(7 * t + .3 * z) + .03 * SIN(3 * t + z * .5)
            g.v.append((r * f * COS(t), r * f * .62 * SIN(t), z + .25 * SIN(4 * t) * (z > 15)))
    for n in range(N):
        for j in range(M):
            k = (j + 1) % M
            z, t = at((n + .5) / N)[1], TAU * (j + .5) / M
            edge = 4.3 + .9 * SIN(2 * t + 1) + .6 * SIN(5 * t)
            g.face([s + n * M + j, s + n * M + k, s + (n + 1) * M + k, s + (n + 1) * M + j], wet if z < edge else (line if z < edge + .8 else dry_), True)
    for q in range(3):
        g.tube([(1.75 * COS(TAU * k / 14), 1.2 * SIN(TAU * k / 14), 14.0 + .55 * q) for k in range(15)], .34, rope, 5)
    g.tube([(1.4, -.8, 14.6), (2.9, -1.2, 17.4), (1.6, -.8, 19.7), (0, -.5, 20.2), (-1.6, -.8, 19.5), (-2.7, -1.0, 17.4), (-1.4, -.8, 14.8)], .42, rope, 6)      # what the hook held
    for a, c, w in ((-3.4, 1.9, .5), (1.2, 2.6, .7), (4.4, 3.2, .4), (-5.4, 4.0, .5), (-.8, 4.6, .35)):                   # it shines where the water runs
        g.ball(a, -4.75 * (1 - (a / 8.4) ** 2) ** .5, c, w * .7, C('#8fa8b0', .08, .1), 7, ry=.2, rz=w * 1.6)
    U(K, g)
    x, y = X(K.u), D(K.y)
    p = mail_png()

    def on(u, v):
        z = 5.6 + 4.9 * v
        r = 7.75 - .16 * max(0, z - 6) ** 1.5
        t = PI * (1.23 + .47 * u)
        return x + r * 1.03 * COS(t) / 28, y + (r * .66 * SIN(t) - .25) / 28, z / UP
    leaf_(p, on, 20, 10, name='leaf sharp noink', glow=.06)
    lamp(K, 8, 9)


@art2d.cached
def mail_png(v=1):
    p = under.Pen(400, 220)
    p.text('CITY', 'StardosStencil-Bold.ttf', 104, 196, 56, '#2a4a86', 300)
    p.text('MAIL', 'StardosStencil-Bold.ttf', 104, 196, 160, '#2a4a86', 300)
    return p.done()


FINE, SOFT = dict(ink_w=1.0, ink_a=.94), dict(ink_w=.9, ink_a=.92)
SHOP, TOP, SEA = dict(room='int_records', den=4, look=SOFT), dict(room='bw_bigtop@show', den=4, look=SOFT), dict(room='sx_sea', den=4, look=SOFT)
ROOF, DINER = dict(room='oq_roof', den=5, look=FINE), dict(room='int_diner', den=4, look=SOFT)
THINGS = dict(
    record_case=dict(SHOP, fn=record_case, u=470, y=245, cell=(-18, 18, -26, 5)),
    record_box=dict(SHOP, fn=record_box, u=382, y=240, cell=(-18, 18, -30, 5), frames=2),
    mic_stand=dict(SHOP, fn=mic_stand, u=196, y=244, cell=(-30, 60, -52, 16)),
    photo_1959=dict(SHOP, fn=photo_1959, u=221, y=196, cell=(-11, 11, -9, 9), den=6, look=FINE),
    white_feather=dict(SHOP, fn=white_feather, u=549, y=262, cell=(-14, 14, -7, 7), den=6, look=dict(ink_w=.8, ink_a=.9)),
    roof_note=dict(SHOP, fn=roof_note, u=212, y=196, cell=(-17, 17, -14, 14), den=6, look=FINE),
    request_card=dict(SHOP, fn=request_card, u=196, y=238, cell=(-7, 7, -8, 8), den=6, frames=4, look=FINE),
    drum_stool=dict(TOP, fn=drum_stool, u=505, y=157, cell=(-12, 12, -20, 6), den=5, frames=4),
    aid_tin=dict(SHOP, fn=aid_tin, u=512, y=252, cell=(-15, 15, -24, 7), den=5),
    broom=dict(TOP, fn=broom, u=640, y=280, cell=(-11, 11, -51, 5)),
    cable_coil=dict(TOP, fn=cable_coil, u=640, y=280, cell=(-13, 43, -6, 36)),
    canvas_roll=dict(room='bw_carousel', look=SOFT, fn=canvas_roll, u=1010, y=250, cell=(-52, 52, -26, 36), den=4, frames=2),
    hand_flowers=dict(room='bw_steps', look=FINE, fn=hand_flowers, u=456, y=240, cell=(-13, 13, -22, 8), den=5),
    hand_lantern=dict(room='ul_vault', look=FINE, fn=hand_lantern, u=286, y=240, cell=(-8, 8, -4, 20), den=5, frames=2),
    long_lever=dict(room='ul_vault', look=FINE, fn=long_lever, u=226, y=236, cell=(-13, 14, -28, 7), den=5),
    lever_arm=dict(room='ul_vault', look=FINE, fn=lever_arm, u=226, y=236, cell=(-6, 6, -25, 6), den=5),
    arthur_trunk=dict(SEA, fn=arthur_trunk, u=438, y=235, cell=(-22, 22, -22, 6)),
    letter_bundle=dict(SEA, fn=letter_bundle, u=1172, y=250, cell=(-11, 11, -10, 10), den=6, look=FINE),
    arrived_plate=dict(SEA, fn=arrived_plate, u=404, y=214, cell=(-40, 40, -9, 9), look=dict(ink_w=.7)),
    spoon_plate=dict(room='oq_kettle@evening', fn=spoon_plate, u=700, y=252, cell=(-9, 9, -9, 5), den=6, frames=2, look=dict(ink_w=.85, ink_a=.9)),
    lamp_wreath=dict(SEA, fn=lamp_wreath, u=1240, y=250, cell=(-16, 16, -16, 20), den=4, look=FINE),
    curb_lamp=dict(DINER, fn=curb_lamp, u=131, y=200, cell=(-7, 9, -56, 5), den=5, frames=2),
    gray_files=dict(DINER, fn=gray_files, u=78, y=240, cell=(-18, 18, -23, 6), den=5),
    third_sandwich=dict(ROOF, fn=third_sandwich, u=346, y=215, cell=(-7, 7, -11, 4), den=6, frames=3),
    plate_roof=dict(ROOF, fn=plate_roof, u=346, y=215, cell=(-17, 17, -9, 9)),
    air_lamp=dict(ROOF, fn=air_lamp, u=425, y=232, cell=(-7, 7, -12, 4), den=6, frames=2),
    wet_sack=dict(room='sx_canal', look=FINE, fn=wet_sack, u=730, y=240, cell=(-12, 12, -26, 5), den=5))
