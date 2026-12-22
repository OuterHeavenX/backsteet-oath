"""Single things of the Crane tower (make.py thing tower [names]): what records.gd, lobby.gd and tell.gd move about.

shelf_a, shelf_h, shelf_q   the three shelves that roll out of the wall of Floor 31, seen from their steel ends: brothers of the painted ones. Frames: 0 at
             rest, 1 / 2 everything on them leans to the left / to the right. Their hand wheel (shelf_wheel) is turned by the script; shelf_rail lies in the floor
filed_arm    what is to be seen of a lawyer who has been filed. Frames: 0 help, 1 a point of order
file_box     six cartons, one for every name the tower keeps, each with something of its owner under the lid; file_box_open = one of them on the floor
writ, hand_envelope, hand_licence, hand_slip, paper_scrap   paper: what Quill serves, pays, loses, keeps, and what is left when the shredder has had it
desk_phone, phone_floor, twin_jackets, quill_mess, quill_shoe   the clerk's telephone and the morning after
lift_leaf    the two brass leaves of the lift: a crane each, and one C between them; lift_hall = what stands behind them, floor by floor
cage_door    the glass gate of the round lifts in the Atrium, by day (shut) and after hours (cage_door_late, eight steps from shut to open)
dial_needle, dial_digit, lamp_red   the brass dial above the piano, the exchange behind the desk
door_marks   the door frame at Rosie's with one's nose on the wood: the pencil marks of int_records.py, line for line, with every year at its line (tell.gd, Close)
tuck_umbrella   it was carried at the seaside, too. One rib is mended with tape"""
import math
import random

import bpy
from PIL import Image, ImageDraw

from kit import art2d
from kit import marble as ms
from kit import props_a4 as pa
from kit.arch import *
from rooms import int_records as rec
from rooms import up_archive as ar
from scn import geo
from scn.all import *
from scn.shade import picture

BEBAS, HANDS, OLEO, PEN = ar.BEBAS, ar.HANDS, ar.OLEO, ar.MARK
INK, CREAM, RED = '#1a1226', '#f4ead0', '#b3261e'


# ================================================================================================= helpers
def lit(K, key=1., fill=1.):
    """the enamel lamps of Floor 31 where the room has them; and because whatever a scene moves stands in front of them, one more light from the front"""
    x, y = X(K.u), D(K.y)
    for i, u in enumerate(ar.LAMPS):
        if abs(u - K.u) < 230:
            z = Z(121 if u == 1041 else (107, 105, 108, 106, 106, 108, 105, 107)[i], -1.25)
            geo.light('SPOT', (X(u), -1.25, z - .10), 2.1 * (130 if u in (560, 690) else 150), '#ffe6ae', .14, spot=150)
            geo.light('POINT', (X(u), -1.10, z + .55), 8, '#58e09a', .15)
    if key:
        geo.light('POINT', (x - 1.7, y - 2.5, 3.3), 165 * key, '#ffeec8', .35)
        geo.light('POINT', (x + 2.1, y - 2.0, 1.5), 48 * fill, '#eaf4dc', .4)


def gold(c='#e2ac52'):
    return flat(c, .30, .5, .42)


def tin(c='#98a29e'):
    return flat(c, .32, .6, .30)


def page(path, fn, nu=10, nv=12, glow=.2, rough=.8, name='page sharp'):
    """a sheet of paper with a picture on it, bent as it likes: fn(u, v) -> (x, y, z), v = 0 is its upper edge"""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(fn(i / nu, j / nv)) for j in range(nv + 1) for i in range(nu + 1)], [],
                   [(q, q + nu + 1, q + nu + 2, q + 1) for q in (j * (nu + 1) + i for j in range(nv) for i in range(nu))])
    uv = me.uv_layers.new(name='UVMap')
    for k, l in enumerate(me.loops):
        q = l.vertex_index
        uv.data[k].uv = (q % (nu + 1) / nu, 1 - q // (nu + 1) / nv)
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.materials.append(picture(path, rough, glow))
    return geo.link(bpy.data.objects.new(name, me))


def tilt(g, ang, cx, cz, start=0, dx=0.):
    """turns everything added since `start` in the plane of the picture"""
    c, n = math.cos(ang), math.sin(ang)
    g.v[start:] = [(cx + (x - cx) * c - (z - cz) * n + dx, y, cz + (x - cx) * n + (z - cz) * c) for x, y, z in g.v[start:]]


def lying(x, y, w, d, rot, z=.006, curl=0.):
    """a page flat on the floor, one end of it curled up"""
    c, n = math.cos(rot), math.sin(rot)

    def fn(u, v):
        a, b = (u - .5) * w, (.5 - v) * d
        return x + a * c - b * n, y + a * n + b * c, z + abs(curl) * (max(0., (v if curl > 0 else 1 - v) - .5) * 2) ** 2
    return fn


@art2d.cached
def paper_png(kind, i=0, w=180, h=240):
    """kind: notice (Quill's sheets), licence, slip, form (typed lines), sum (a sum that grew), letter (answered on the back)"""
    r = random.Random(f'{kind}{i}')
    bg = {'licence': '#f6d268', 'slip': '#f0dca8', 'sum': '#f6f0da', 'form': ('#f6f1e2', '#efe8d2', '#e6ecea', '#f4e4c4')[i % 4]}.get(kind, '#fbf7ea')
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    lines = lambda y0, y1, s, c='#6a6674', m=18: [d.line((m, y, w - m - r.randrange(s, 70), y), fill=c, width=4) for y in range(y0, y1, 15)]
    big = lambda t, y, s, c, f=BEBAS: d.text((w / 2, y), t, font=art2d.fit(d, t, f, w * .84, s), fill=c, anchor='mm')
    if kind == 'notice':
        big(('NOTICE', 'OBJECTION', 'OVERRULED', 'SEE BELOW')[i % 4], 36, 60, INK)
        d.line((16, 64, w - 16, 64), fill=RED, width=7)
        lines(84, 170, 6)
        d.line([(24, 206), (40, 186), (50, 212), (66, 190), (80, 208), (104, 196)], fill='#1c2c6a', width=5, joint='curve')
        d.polygon([(w - 52, 200), (w - 60, 238), (w - 44, 228), (w - 30, 238), (w - 34, 200)], fill='#8a1c1c')
        d.ellipse((w - 70, 172, w - 20, 222), fill=RED)
        d.arc((w - 58, 184, w - 32, 210), 50, 310, fill='#f0b8a8', width=5)
    elif kind == 'licence':
        d.rectangle((7, 7, w - 8, h - 8), outline='#8a4a1c', width=5)
        big('LICENCE', 34, 56, '#5a1e30')
        x, y = 62, 98                                                      # a wheel, a lamp, some sea
        d.ellipse((x - 30, y - 30, x + 30, y + 30), outline=INK, width=5)
        for k in range(8):
            d.line((x, y, x + 30 * math.cos(k * .785), y + 30 * math.sin(k * .785)), fill=INK, width=3)
        d.line((x - 14, y + 40, x, y, x + 14, y + 40), fill=INK, width=5)
        d.line((126, 74, 126, 138), fill=INK, width=5)
        d.ellipse((113, 58, 139, 84), fill='#fffbe0', outline=INK, width=4)
        for k in range(3):
            d.arc((20 + k * 46, 134, 66 + k * 46, 158), 180, 360, fill='#2a5a8a', width=5)
        lines(170, 206, 20, '#7a5a30')
        d.ellipse((w - 62, h - 66, w - 18, h - 22), fill=RED)
        big('PIER', h - 26, 30, '#5a1e30') if False else None
    elif kind == 'slip':
        big('RECEIVED', 38, 48, '#8a2a30')
        big('$600', 104, 90, INK, PEN)
        lines(150, 178, 20, '#a08a60')
        d.line([(24, 212), (44, 190), (56, 220), (74, 192), (92, 216), (140, 200)], fill='#1c2c6a', width=6, joint='curve')
    elif kind == 'sum':
        for k, t in enumerate(('$ 4,000', '$ 9,000', '$ 31,000', '$ 88,000')):
            d.text((w / 2, 34 + k * 54), t, font=art2d.fit(d, t, PEN, w * .8, 40), fill=INK if k < 3 else RED, anchor='mm')
            if k < 3:
                d.line((20, 38 + k * 54, w - 20, 30 + k * 54), fill=RED, width=6)
    else:
        if i % 3 == 0:
            d.rectangle((16, 16, w - 60, 34), fill='#5a5666')
        lines(48 if i % 3 == 0 else 24, h - 22, 4)
        if i % 4 == 1:
            d.ellipse((w - 82, h - 92, w - 22, h - 32), outline='#a87a4a', width=7)                 # a cup stood here
        if i % 4 == 2:
            d.line((30, h - 60, w - 36, h - 96), fill=RED, width=8)
    return im


# ================================================================================================= the shelves on their rails
SHELVES = (('A - G', ('COMPLAINTS', 'A - F'), 'ANSWERED: 0', 'NOT A RIDE', '#a8303a', 0),
           ('H - P', ('THINGS WE', 'DID NOT DO'), 'SEE: NOT US', 'NO FEET', '#d89a28', 2),
           ('Q - Z', ('WIDOWS', 'WEATHER'), 'BOTH: FILED', 'NOT AN EXIT', '#3a78b0', 1))
HW, SH, WHEEL_Z = .62, 2.40, .94                                       # half its width, its height, the middle of the hand wheel (rolling_shelf.gd knows it too)


def shelf(n):
    head, words, small, sign, col, hand = SHELVES[n]

    def fn(K, i):
        r, s = random.Random(40 + n), (0, -1, 1)[i]
        x, y0, dp = X(K.u), D(K.y), 1.25
        m, m2, m3, br, dark = ar.green(.10), ar.green(-.14), ar.green(.24), gold(), flat('#12201c', .9)
        lit(K)
        g = G('shelf')
        # the carriage: wheels, buffers, a warning everybody has overlooked
        g.box(x - HW - .02, x + HW + .02, y0 + .05, y0 + dp, .13, .29, m2)
        for sd in (-1, 1):
            wx = x + sd * .40
            g.lathe([(0, -.03), (.10, -.03), (.105, -.01), (.14, 0), (.14, .035)], wx, y0 + .0, .14, tin(), 22, 'y')
            for k in range(3):
                t = k * 2.094 + i * .75
                g.lathe([(0, -.037), (.030, -.037), (.030, -.03)], wx + .062 * math.cos(t), y0, .14 + .062 * math.sin(t), dark, 9, 'y')
            g.tube([(x + sd * (HW + .02), y0 + .06, .21), (x + sd * (HW + .13), y0 + .06, .21)], .045, flat('#1c1a20', .6), 12)
            g.tube([(x + sd * (HW + .12), y0 + .06, .21), (x + sd * (HW + .16), y0 + .06, .21)], .070, flat('#2a262c', .7), 14)
        zb, zt, st = .20, .33, .165
        g.box(x - HW - .03, x + HW + .03, y0 - .055, y0 + .02, zb, zt, flat('#1e1a20', .6))
        for k in range(8):
            a = x - HW - .02 + k * st
            g.poly([(a, y0 - .058, zb + .008), (a + st * .46, y0 - .058, zb + .008), (a + st * .46 + .07, y0 - .058, zt - .008), (a + .07, y0 - .058, zt - .008)], paint('#e8b830', .5, .5, .3, under='#4a4038'))
        # the end: one sheet of steel with a dent in it as high as a man's shoulder
        ex, ez = ((-.33, .72), (.35, .66), (-.36, 1.02))[n]

        def skin(u, v):
            a, z = -HW + 2 * HW * u, .30 + (SH - .62) * v
            q = .105 * math.exp(-((a - ex) / .13) ** 2 - ((z - ez) / .19) ** 2) + .012 * math.sin(18 * math.hypot(a - ex, z - ez)) * math.exp(-((a - ex) / .24) ** 2 - ((z - ez) / .30) ** 2)
            return x + a, y0 + q, z
        g.sheet(skin, 44, 60, m)
        g.box(x - HW + .02, x + HW - .02, y0 + .12, y0 + dp, .29, SH, dark)
        # what it has been through: paint knocked off in the dent, creases around it, scratches from three sides, a patch with four rivets
        bare, old, sh_ = flat('#9fb0a4', .4, .5, .2), flat('#7a4a2c', .8), 1 if ex > 0 else -1
        for k, (q, m_) in enumerate(((.105, old), (.085, bare))):
            g.poly([(x + ex + q * (1.1 + .35 * math.sin(t * 2.3 + n)) * math.cos(t * .571) * .62, y0 + .070 - .004 * k + .02 * abs(math.sin(t * .571)), ez + .03 + q * (1.1 + .3 * math.sin(t * 1.7 + n)) * math.sin(t * .571)) for t in range(11)], m_)
        for t in (.5, 1.25, 2.2, 3.5, 4.4, 5.4):
            l0, l1 = .125, .22 + .05 * math.sin(t * 5)
            P0, P1 = (ex + l0 * math.cos(t) * .8, ez + l0 * math.sin(t)), (ex + l1 * math.cos(t) * .8, ez + l1 * math.sin(t))
            if abs(P1[0]) < HW - .05:
                g.tube([(x + P0[0], y0 + .022, P0[1]), (x + P1[0], y0 - .002, P1[1])], [.011, .004], ar.green(.42), 5)
                g.tube([(x + P0[0] + .012, y0 + .022, P0[1] - .012), (x + P1[0] + .008, y0 - .002, P1[1] - .010)], [.010, .003], ar.green(-.35), 5)
        for k in range(7):
            q, zz, l = r.uniform(-.55, .2), r.choice((.40, .44, .47, 1.24, 1.27, .50)), r.uniform(.12, .38)
            g.box(x + q, x + min(q + l, HW - .05), y0 - .003, y0 + .002, zz, zz + .008, bare)
        px = x - sh_ * .40
        g.box(px - .125, px + .125, y0 - .012, y0 + .01, .77, 1.09, ar.green(.34))
        g.box(px - .125, px + .125, y0 - .014, y0 - .012, .765, .785, ar.green(-.2))
        for q in (-.095, .095):
            for zz in (.81, 1.05):
                g.ball(px + q, y0 - .014, zz, .017, tin(), 8, ry=.010)
        for sd in (-1, 1):
            g.box(x + sd * HW - .035, x + sd * HW + .035, y0 - .03, y0 + .06, .18, SH, m3)
            for k in range(7):
                g.ball(x + sd * HW, y0 - .03, .42 + k * .285, .014, br, 7, ry=.008)
        for z in (.36, 1.33):
            g.box(x - HW, x + HW, y0 - .018, y0, z, z + .035, m3)
        # the name band, as on the walls
        g.box(x - HW - .02, x + HW + .02, y0 - .035, y0 + .10, SH - .34, SH, m2)
        for z in (SH - .35, SH - .022):
            g.box(x - HW - .03, x + HW + .03, y0 - .055, y0 - .03, z, z + .026, br)
        g.box(x - HW + .035, x + HW - .035, y0 - .022, y0, SH - .435, SH - .365, flat(col, .4))
        g.build()
        geo.card(ar.words_png(((head, BEBAS, '#1a2a24', 1.),), '#f0e2b4', 420, 130, '#b89040'), x, SH - .175, .80, .25, y=y0 - .058, glow=.24, name='card sharp')
        # what is filed here
        g, zc, w, h = G('holder'), 1.70, 1.00, .42
        for q in ((-w / 2 - .035, w / 2 + .035, h / 2, h / 2 + .035), (-w / 2 - .035, w / 2 + .035, -h / 2 - .05, -h / 2), (-w / 2 - .035, -w / 2, -h / 2, h / 2), (w / 2, w / 2 + .035, -h / 2, h / 2)):
            g.box(x + q[0], x + q[1], y0 - .05, y0, zc + q[2], zc + q[3], br)
        g.box(x - .10, x + .10, y0 - .045, y0, .30, WHEEL_Z, m2)         # the chain runs in here
        g.lathe([(0, -.075), (.075, -.075), (.13, -.05), (.17, -.045), (.18, 0)], x, y0, WHEEL_Z, tin('#5c6e66'), 26, 'y')
        for k in range(6):
            g.ball(x + .15 * math.cos(k * 1.047), y0 - .048, WHEEL_Z + .15 * math.sin(k * 1.047), .013, br, 6)
        # drips of the coffee that has stood on every shelf in turn
        cx = x + (-.40, .42, .36)[n]
        for k, (o, l) in enumerate(((-.035, .20), (.012, .30), (.055, .13))):
            g.box(cx + o - .015, cx + o + .015, y0 - .061, y0 - .059, SH - l, SH + .004, flat('#7a4420', .5))
            g.ball(cx + o, y0 - .060, SH - l, .025, flat('#7a4420', .4), 8, ry=.004)
        g.build()
        f, c = HANDS[hand]
        geo.card(ar.words_png(((words[0], f, c, 1.), (words[1], f, c, 1.)), '#f8f0da', 320, 150, None, .98), x, zc, w, h, y=y0 - .02, glow=.30, name='card sharp')
        geo.card(ar.words_png(((small, BEBAS, '#3a2430', 1.),), '#e8d8a8', 260, 60), x - .10, 1.335, .74, .135, y=y0 - .040, rot=.025, glow=.24, name='card sharp')
        sx = x - .37 if ex > 0 else x + .37
        geo.card(ar.words_png(((sign, BEBAS, '#f8f0dc', 1.),), '#a8242c', 200, 100, '#f8f0dc'), sx, .55, .37, .20, y=y0 - .022, rot=-.05, glow=.24, name='card sharp')
        # its long sides: nothing has ever been thrown away, so it comes out
        g = G('files')
        kinds = ['box', 'paper', 'rolls', 'binder', 'box', 'paper', 'box', 'folders']
        for sd in (-1, 1):
            for j, z in enumerate((.34, .84, 1.34, 1.84)):
                g.box(x + min(sd * (HW - .1), sd * (HW + .13)), x + max(sd * (HW - .1), sd * (HW + .13)), y0 + .08, y0 + dp, z - .035, z, m3)
                for q, yy in enumerate((y0 + .72, y0 + .12)):
                    kind, out, b0, sag = kinds[(j * 3 + q * 2 + n * 3 + (sd > 0)) % 8], r.uniform(.16, .30), len(g.v), r.uniform(-.02, .07)
                    lo, hi = (x + HW - .12, x + HW + out) if sd > 0 else (x - HW - out, x - HW + .12)
                    if kind == 'box':
                        ar.carton(g, lo, hi, z + .005, r.uniform(.30, .40), yy, .42, r.choice(ar.KRAFT), None)
                    elif kind == 'rolls':
                        for k in range(5):
                            e = out + r.uniform(-.06, .10)
                            zz = z + .06 + (k // 2) * .10 + (k % 2) * .02
                            g.tube([(x + sd * (HW - .1), yy + .05 + (k % 2) * .11, zz), (x + sd * (HW + e), yy + .05 + (k % 2) * .11, zz + r.uniform(-.02, .05))], .05, flat(r.choice(('#efe4c8', '#d8dedc', '#dcc494')), .85), 10)
                    elif kind == 'binder':
                        for k in range(2):
                            c_ = r.choice(('#3f5f86', '#8a3844', '#c8bc98', '#b88a44'))
                            g.box(lo + k * .02, hi - k * .05 * sd if sd > 0 else hi, yy + k * .16, yy + .13 + k * .16, z, z + .37, flat(c_, .5))
                            g.box(lo + .03, hi - .03, yy - .004 + k * .16, yy + k * .16, z + .20, z + .30, flat('#efe6cc', .8))
                    else:
                        zz = z
                        while zz < z + (.36 if kind == 'paper' else .30):
                            t, e = r.uniform(.014, .05), out + r.uniform(-.09, .09)
                            c_ = r.choice(('#f4ecd4', '#ece2c4', '#dfe4e2', '#f0dcae', '#c8a470') if kind == 'paper' else ('#d8b070', '#c89a5a', '#8fb0a8', '#e0c88c'))
                            g.box(x + min(sd * (HW - .1), sd * (HW + e)), x + max(sd * (HW - .1), sd * (HW + e)), yy + r.uniform(0, .04), yy + .40, zz, zz + t - .004, flat(c_, .9))
                            zz += t
                    push = .055 if s == sd else .02 if s else 0.
                    tilt(g, -sd * sag - s * (.10 if s == sd else .05), x + sd * HW, z, b0, s * push)
        # on top of it
        g.box(x - HW - .05, x + HW + .05, y0 - .05, y0 + dp, SH, SH + .035, m3)
        top = SH + .035

        def pile(a, w_, hs, yy, cs, deg=0.):
            b0, zz = len(g.v), top
            for h_, c_ in zip(hs, cs):
                e = r.uniform(-.03, .03)
                ar.carton(g, x + a - w_ / 2 + e, x + a + w_ / 2 + e, zz, h_, yy, .42, c_, r)
                zz += h_ + .004
            tilt(g, deg - s * .09, x + a, top, b0, s * .05)
        if n == 0:
            pile(.24, .54, (.32,), y0 + .30, ('#c8b080',), .02)
            pile(-.30, .46, (.24,), y0 + .55, ('#8fa4a8',), 0.)
        elif n == 1:
            pile(-.26, .50, (.28,), y0 + .35, ('#b89868',), -.03)
            for k in range(6):                                          # plans of things nobody is going to do either
                g.tube([(x + .05 + k * .10, y0 + .35 + (k % 2) * .2, top + .06), (x + .02 + k * .10 + s * .10, y0 + .42 + (k % 2) * .2, top + .42 + .05 * (k % 3))], .042, flat(('#efe4c8', '#d8dedc', '#dcc494')[k % 3], .85), 10)
        else:
            for k in range(26):                                        # it has snowed up here as well
                a = r.uniform(-.55, .30)
                g.ball(x + a, y0 + .25 + r.uniform(0, .6), top + .02, r.uniform(.07, .14), flat(r.choice(('#f4efe0', '#e8e2d0', '#dfe6e6')), .95), 8, rz=r.uniform(.05, .13))
            b0 = len(g.v)                                              # and a weathercock that has been told where the wind comes from
            g.tube([(x - .12, y0 + .3, top), (x - .12, y0 + .3, top + .46)], .014, br, 7)
            g.tube([(x - .38, y0 + .3, top + .30), (x + .14, y0 + .3, top + .30)], .011, br, 6)
            g.slab([(x + .14, top + .25), (x + .24, top + .30), (x + .14, top + .35)], y0 + .29, y0 + .31, br)
            g.slab([(x - .38, top + .24), (x - .28, top + .30), (x - .38, top + .37)], y0 + .29, y0 + .31, br)
            g.slab([(x - .26, top + .44), (x - .20, top + .62), (x - .12, top + .52), (x - .04, top + .58), (x + .02, top + .70), (x + .05, top + .60), (x + .10, top + .58), (x + .04, top + .55), (x - .02, top + .43)], y0 + .285, y0 + .315, flat('#c8482c', .5))
            tilt(g, -s * .22, x - .12, top, b0)
        b0, mw = len(g.v), flat('#f6f2e6', .25)                          # the cup
        g.lathe([(.07, 0), (.095, .02), (.10, .19), (.088, .19), (.084, .15), (0, .15)], cx, y0 + .06, top, mw, 20)
        g.lathe([(0, .155), (.085, .155)], cx, y0 + .06, top, flat('#3a1e10', .2), 18)
        hs = -1 if cx < x else 1
        g.tube([(cx + hs * (.095 + .055 * math.sin(t * .449)), y0 + .06, top + .04 + .11 * t / 7) for t in range(8)], .016, mw, 7)
        g.box(cx - .05, cx + .05, y0 - .042, y0 - .037, top + .07, top + .13, flat(col, .4))
        if s:
            tilt(g, -s * .20, cx, top, b0)
            for k in range(6):
                g.ball(cx + s * (.05 + .055 * k), y0 + .06, top + .20 + .16 * math.sin(k * .62) + .02 * (k % 2), .034 - .004 * k, flat('#7a4420', .2), 9)
        g.build()
        # sheets that hang out, and fly when it goes
        for k, (sd, z, yy) in enumerate(((-1, 1.30, .10), (1, .92, .08), (1, 2.02, .10), (-1, .62, .14))):
            if (k + n) % 4 == 3:
                continue
            lift = .30 if s == sd else .06 if s else 0.
            x0 = x + sd * (HW + .03)
            page(paper_png('form', k + n * 2), lambda u, v, sd=sd, z=z, yy=yy, lift=lift, x0=x0: (
                x0 + sd * (u * .16 + (.10 + lift * .7) * v + .05 * math.sin(v * 3.1)), y0 + yy - .03 * math.sin(u * 3.1) - .10 * v, z + .02 - (.30 - lift * .9) * v + .03 * math.sin(v * 5 + k)), 8, 10, .24)
        if s:
            for k in range(3):
                ox, oz, a = x + s * (HW + .34 + .10 * k), 2.52 - k * .62, .5 + k * 1.1
                page(paper_png('form', k + 5), lambda u, v, ox=ox, oz=oz, a=a: (
                    ox + (u - .5) * .28 * math.cos(a) - (v - .5) * .34 * math.sin(a), y0 - .1 + .08 * math.sin(v * 3.1), oz - (u - .5) * .28 * math.sin(a) - (v - .5) * .34 * math.cos(a) + .05 * math.sin(u * 4)), 8, 8, .26)
    return fn


def shelf_wheel(K, i):
    """its middle is one metre above the foot"""
    x, y, br = X(K.u), D(K.y), gold('#ecb858')
    lit(K)
    g = G('wheel')
    g.ring(x, y, 1., .248, .300, y - .03, y + .03, br, 44)
    for k in range(5):
        a = k * 2 * math.pi / 5 + .3
        g.tube([(x + .05 * math.cos(a), y, 1 + .05 * math.sin(a)), (x + .265 * math.cos(a), y, 1 + .265 * math.sin(a))], [.022, .016], flat('#c8342c', .4) if k == 0 else br, 9)
    g.lathe([(0, -.075), (.045, -.07), (.075, -.045), (.075, .03)], x, y, 1., br, 20, 'y')
    g.tube([(x + .28 * math.cos(1.0), y - .02, 1 + .28 * math.sin(1.0)), (x + .28 * math.cos(1.0), y - .17, 1 + .28 * math.sin(1.0))], .036, wood('#7a3424', rough=.3), 12)
    g.build()


def shelf_rail(K, i):
    """frame 0 with a word of warning between the rails, 1 without; runs to the right of the shelf's place, the script mirrors it"""
    x, y0, y1, yw = X(K.u), D(K.y), D(K.y) + 1.12, D(K.y - 23)
    a, b, z = x - 26 / 28, x + 176 / 28, .004
    g = G('rails noink flat')
    lit(K, .6)
    gr, st_ = flat('#4a5c53', .9), flat('#a9b8ab', .4, .4, .2)
    for y in (y0, y1):
        g.quadz(a, b, y - .11, y + .13, z, gr)
        g.quadz(a, b, y - .065, y + .030, z + .002, st_)
        for k in range(8):
            q = a + .5 + k * .94
            g.quadz(q - .10, q + .10, y - .20, y + .20, z + .001, flat('#5d7066', .7))
            for s in (-.05, .05):
                g.quadz(q + s - .014, q + s + .014, y - .18, y - .10, z + .003, flat('#c8d2ca', .4))
    for s in (-.40, .40):                                               # from the wall it comes out on these
        g.quadz(x + s - .045, x + s + .045, y0, yw, z, gr)
        g.quadz(x + s - .018, x + s + .018, y0, yw, z + .002, st_)
        for y in (y0, y1):
            g.poly([(x + s + .15 * math.cos(t * .449), y + .02 + .34 * math.sin(t * .449), z + .004) for t in range(14)], flat('#6d8075', .6))
            g.quadz(x + s - .15, x + s + .15, y - .065, y + .030, z + .006, st_)
    g.build()
    if i == 0:
        geo.floor_card(ar.words_png((('MIND THE SHELF', BEBAS, '#f0d070', 1.),), (0, 0, 0, 0), 620, 90), x + 88 / 28, (y0 + y1) / 2 + .02, 2.9, .74, z=.006, glow=.16, fade=.36)


def filed_arm(K, i):
    """the shoulder is its foot; the script turns it"""
    x, y = X(K.u), D(K.y)
    lit(K)
    g, sl, sk, wh = G('arm'), cloth('#2a6a52'), flat('#e0a880', .6), flat('#fbf8ee', .6)
    g.tube([(x, y, 0), (x + .012, y, .16), (x - .010, y, .34), (x, y, .53)], [.135, .128, .118, .125], sl, 16)
    for z in (.17, .31, .42):
        g.tube([(x - .115, y - .07, z + .02), (x, y - .128, z - .012), (x + .11, y - .07, z + .03)], .010, cloth('#1c4a3a'), 5)
    g.lathe([(.104, .52), (.112, .54), (.110, .615), (.090, .62)], x, y, 0, wh, 18)
    g.ball(x + .06, y - .10, .575, .020, gold(), 8)
    g.ball(x, y, .715, .098, sk, 16, rz=.115, ry=.07)
    if i == 0:
        for k, a in enumerate((-.52, -.17, .17, .50)):
            l = (.17, .20, .20, .165)[k]
            g.tube([(x + .070 * math.sin(a) * 1.3, y, .785), (x + .070 * math.sin(a) * 1.3 + l * math.sin(a), y, .785 + l * math.cos(a))], [.031, .025], sk, 9)
        g.tube([(x - .07, y, .69), (x - .15, y, .745), (x - .175, y, .82)], [.032, .030, .024], sk, 9)
    else:                                                              # objection
        g.tube([(x - .035, y, .79), (x - .045, y, 1.03)], [.032, .026], sk, 9)
        for k in range(3):
            g.ball(x + .012 + k * .040, y - .055, .80 - k * .012, .032, sk, 9)
        g.tube([(x - .085, y - .03, .70), (x - .03, y - .085, .765), (x + .03, y - .085, .765)], .029, sk, 9)
    g.build()


# ================================================================================================= six cartons
BOXES = (('HENDERSON', '#c8b080'), ('ODETTE V.', '#b89868'), ('STRAND', '#8fa4a8'), ('BENNY', '#c0a274'), ('LUCKY SPOON', '#d0c08c'), ('PRECINCT', '#7f98b0'))


def file_box(K, i):
    """carried over the head: its foot is where the hands are"""
    name, c = BOXES[i]
    x, y0, w, h, dp = X(K.u), D(K.y) - .2, .585, .47, .66
    r, g = random.Random(60 + i), G('filebox')
    lit(K, 1.1)
    g.box(x - w, x + w, y0, y0 + dp, 0, h, flat(c, .85))
    lid = flat(shade(c, .16), .85)
    z = h
    sl = .10 if i in (2, 3, 4, 5) else .0                               # the lid does not shut any more
    b0 = len(g.v)
    g.box(x - w - .025, x + w + .025, y0 - .025, y0 + dp + .02, z - .085, z + .02, lid)
    g.box(x - w - .025, x + w + .025, y0 - .029, y0 - .025, z - .088, z - .076, flat(shade(c, -.35)))
    tilt(g, sl * .7, x - w, z, b0)
    for q in (-1, 1):                                                  # corners that have been mended
        g.box(x + q * w - (.06 if q > 0 else 0), x + q * w + (0 if q > 0 else .06), y0 - .004, y0, .0, h - .09, flat(shade(c, -.18), .8))
    top = lambda a: z + .02 + (a + w) * sl * .7
    if i == 0:                                                         # one house, burned to order
        for k in range(9):
            q = x + w - .30 + k * .036
            g.poly([(q, y0 - .006, h - .10), (q + .04, y0 - .006, h - .10), (q + .04, y0 - .006, h - .16 - .05 * (k % 3) - .012 * k), (q, y0 - .006, h - .15 - .045 * ((k + 1) % 3) - .010 * k)][::-1], flat('#2a1c18', .95))
        a, zz, bk = x + .26, z + .02, flat('#2c2222', .95)              # what the assessor's model looks like now
        g.box(a - .17, a + .17, y0 + .08, y0 + .36, zz, zz + .19, bk)
        g.slab([(a - .22, zz + .18), (a + .22, zz + .18), (a + .15, zz + .27), (a + .09, zz + .25), (a + .02, zz + .37), (a - .04, zz + .30)], y0 + .06, y0 + .38, flat('#3c2a28', .95))
        g.box(a - .14, a - .07, y0 + .15, y0 + .25, zz + .2, zz + .42, flat('#7a3a30', .9))
        for q in (-.085, .075):
            g.box(a + q - .035, a + q + .035, y0 + .070, y0 + .080, zz + .055, zz + .135, emit('#ff8a3a', 3, 1.5))
    elif i == 1:                                                       # everybody's keys, with a label on each
        for a in (-.40, .40):
            g.box(x + a - .035, x + a + .035, y0 - .034, y0 + dp, z - .09, z + .028, flat('#7a3a8a', .4))
            g.box(x + a - .035, x + a + .035, y0 - .008, y0, 0, z - .09, flat('#7a3a8a', .4))
        for k, (a, l, cc) in enumerate(((-.20, .27, '#f4ead0'), (-.06, .19, '#f0a0b4'), (.09, .29, '#a8d8c4'), (.24, .21, '#f4d070'))):
            t, zz = -.16 + .11 * k, z + .035
            e = lambda q, o=0.: (x + a + q * math.sin(t) + o * math.cos(t), y0 - .05 - .004 * k, zz - q * math.cos(t) + o * math.sin(t))
            g.ring(e(0.)[0], y0 - .05, e(0.)[2], .030, .052, y0 - .058, y0 - .042, gold(), 14)
            g.tube([e(.04), e(.17)], .015, gold(), 6)
            g.tube([e(.165), e(.165, .045)], .013, gold(), 5), g.tube([e(.125), e(.125, .035)], .012, gold(), 5)
            g.tube([e(.0), (x + a, y0 - .03, z + .06)], .007, flat('#7a3a8a', .6), 4)
            g.poly([e(-.05, -.05), e(-.05, .05), e(-.05 - l * .42, .05), e(-.05 - l * .50, 0.), e(-.05 - l * .42, -.05)], flat(cc, .8))
    elif i == 2:                                                       # what the pier owes, and the sum goes on
        pts = [(0, .02), (.14, .10), (.30, .12), (.44, .02), (.50, -.14), (.46, -.30), (.52, -.44)]
        b = lambda t: pts[min(int(t), 5)][0] + (pts[min(int(t), 5) + 1][0] - pts[min(int(t), 5)][0]) * (t - min(int(t), 5))
        q = lambda t: pts[min(int(t), 5)][1] + (pts[min(int(t), 5) + 1][1] - pts[min(int(t), 5)][1]) * (t - min(int(t), 5))
        page(paper_png('sum', 0), lambda u, v: (x + .12 + b(v * 6) + (u - .5) * .26 * (1 - .3 * v), y0 - .04 - .03 * math.sin(v * 9), z + .06 + q(v * 6) + (u - .5) * .10), 6, 24, .26)
        for k in range(7):                                             # a string of the pier's pennants
            a = -.50 + k * .105
            g.poly([(x + a, y0 - .04, z + .03 + a * .06), (x + a + .045, y0 - .045, z - .10), (x + a + .09, y0 - .04, z + .03 + a * .06)], flat(('#c8342c', '#f4ead0', '#2f7a88')[k % 3], .8))
    elif i == 3:                                                       # the gym's own signature
        gl, gx = flat('#c02c2c', .35), x + .30
        g.ball(gx, y0 - .06, z - .02, .135, gl, 18, rz=.155, ry=.11)
        g.ball(gx - .115, y0 - .09, z + .02, .058, gl, 12, rz=.085)
        g.lathe([(.075, 0), (.10, .03), (.10, .12), (.085, .15)], gx, y0 - .04, z + .10, flat('#f4ead0', .7), 16)
        g.tube([(gx, y0 - .10, z + .24), (gx - .12, y0 - .10, z + .30), (gx - .22, y0 - .08, z + .18)], .010, flat('#f8f4e6', .8), 5)
        g.box(gx - .04, gx + .04, y0 - .145, y0 - .135, z + .13, z + .20, flat(RED, .6))
    elif i == 4:                                                       # polite letters, answered on the back, near the fryer
        for k in range(4):
            a = -.26 + k * .16
            page(paper_png('letter', k), lambda u, v, a=a, k=k: (x + a + u * .20 + (1 - v) * (k - 1.5) * .05, y0 + .12 + k * .03, z + .22 + .03 * (k % 2) - v * .24), 5, 6, .24)
        b0 = len(g.v)
        g.tube([(x + .34, y0 + .06, z - .1), (x + .34, y0 + .06, z + .22)], .020, tin('#d6dde2'), 8)
        g.ball(x + .34, y0 + .04, z + .32, .10, tin('#d6dde2'), 16, rz=.125, ry=.045)
        tilt(g, -.35, x + .34, z, b0)
        for a, b_, q in ((-.44, .10, .045), (.46, .30, .035), (.30, .08, .05)):
            g.ball(x + a, y0 - .001, b_, q, flat(shade(c, -.28), .5), 12, ry=.003)
    else:                                                              # eleven envelopes, one fruit basket
        pf = flat('#d8942c', .7)
        g.ball(x + .30, y0 + .20, z + .13, .115, pf, 16, rz=.165)
        for k in range(9):
            a = -1.2 + k * .3
            g.poly([(x + .30 - .03, y0 + .18 + .02 * (k % 2), z + .27), (x + .30 + .03, y0 + .18 + .02 * (k % 2), z + .27), (x + .30 + .20 * math.sin(a), y0 + .17, z + .30 + .20 * math.cos(a))], flat(('#3f8a4a', '#58a850')[k % 2], .7))
        for k in range(5):
            b0 = len(g.v)
            g.box(x - .46 + k * .11, x - .20 + k * .11, y0 + .10 + k * .02, y0 + .11 + k * .02, z - .05, z + .17, flat('#f8f2e0', .8))
            g.poly([(x - .46 + k * .11, y0 + .098 + k * .02, z + .17), (x - .33 + k * .11, y0 + .096 + k * .02, z + .07), (x - .20 + k * .11, y0 + .098 + k * .02, z + .17)][::-1], flat('#dcd2b8', .8))
            tilt(g, .10 - .06 * k, x - .33 + k * .11, z, b0)
        star = [(x - .47 + (.085 if k % 2 == 0 else .040) * math.sin(k * .628), .335 + (.085 if k % 2 == 0 else .040) * math.cos(k * .628)) for k in range(10)]
        g.slab(star[::-1], y0 - .012, y0 - .002, gold())
    g.build()
    lw = .90 if i == 5 else 1.04
    geo.card(ar.words_png(((name, BEBAS, '#221a26', 1.),), '#fbf4e0', 420, 128, '#a8342c'), x + (.09 if i == 5 else 0), .195, lw, .30, y=y0 - .014, rot=(.015, -.02, .01, -.012, .02, 0)[i], glow=.32, name='card sharp')


def file_box_open(K, i):
    """it has been dropped: on its side, and out of it comes somebody's life"""
    x, y = X(K.u), D(K.y)
    r, g, c = random.Random(9), G('burst'), '#c0a274'
    lit(K)
    m, inn = flat(c, .85), flat(shade(c, -.45), .9)
    g.box(x - .66, x - .08, y + .05, y + .70, 0, .02, m)
    g.box(x - .66, x - .62, y + .05, y + .70, 0, .52, m)
    g.box(x - .66, x - .08, y + .67, y + .70, 0, .52, inn)
    g.box(x - .66, x - .08, y + .05, y + .70, .50, .53, flat(shade(c, .12), .85))
    g.slab([(x - .66, 0), (x - .10, 0), (x - .24, .20), (x - .12, .34), (x - .22, .52), (x - .66, .52)], y + .02, y + .05, m)
    b0 = len(g.v)
    g.box(x + .30, x + .92, y + .55, y + .60, 0, .40, flat(shade(c, .18), .85))
    tilt(g, -.22, x + .3, 0, b0)
    for k in range(16):                                                # files, still nearly in order
        a, h = -.34 + k * .045, .012 * k
        b0 = len(g.v)
        g.box(x + a, x + a + .40, y + .10 + .008 * k, y + .56, .02 + h * .3, .03 + h * .3 + .006, flat(r.choice(('#f4ecd4', '#ece2c4', '#e0c08a', '#dfe4e2')), .9))
        tilt(g, -.030 * (16 - k) * .22, x + a, .02, b0)
    g.build()
    for k in range(9):
        a = r.uniform(-.1, .95)
        page(paper_png('form', k), lying(x + a, y - .25 + r.uniform(-.35, .5), .34, .50, r.uniform(-1.1, 1.1), .012 + .004 * k, r.choice((0, .05, -.08, .12))), 6, 8, .22)


# ================================================================================================= paper
def writ(K, i):
    """a sheet that is served, flying upright; its middle is one metre above the foot"""
    x, y, w, h, t = X(K.u), D(K.y), .56, .76, i * math.pi / 2
    lit(K, .8)
    page(paper_png('notice', 0), lambda u, v: (
        x + (u - .5) * w * (1 - .08 * abs(math.sin(t))) + .05 * math.sin(t + v * 2.6) * v, y - .13 * math.sin(v * 3.4 + t) * (.35 + v * .8) - .05 * math.cos(u * 3.1 + t),
        1 + (.5 - v) * h * (1 - .05 * abs(math.cos(t))) + .035 * math.sin(u * 3.1 + t) + (.09 * (max(0, u + v - 1.55) / .45) ** 2 if i % 2 else 0)), 16, 20, .42)


def hand_envelope(K, i):
    """the only white thing in the room, and what looks out of it is green"""
    x, y, w, h = X(K.u), D(K.y), .31, .205
    g, wh = G('envelope'), flat('#ffffff', .6)
    lit(K, 2.6, 2.)
    for k in range(3):
        b0 = len(g.v)
        g.box(x - .22 + k * .05, x + .16 + k * .03, y + .012 + k * .004, y + .014 + k * .004, 1 + h - .12, 1 + h + .085 - k * .018, flat(('#8fb878', '#a4c88c', '#7aa868')[k], .8))
        g.box(x - .19 + k * .05, x + .13 + k * .03, y + .010 + k * .004, y + .012 + k * .004, 1 + h + .040 - k * .018, 1 + h + .052 - k * .018, flat('#4a7a4a', .8))
        tilt(g, .06 - k * .07, x, 1 + h, b0)
    g.box(x - w, x + w, y - .006, y + .008, 1 - h, 1 + h, wh)
    g.slab([(x - w, 1 + h), (x - .02, 1 - .035), (x + .02, 1 - .035), (x + w, 1 + h)], y - .020, y - .008, flat('#f2f4f8', .6))
    for s in (-1, 1):
        g.tube([(x + s * w, y - .010, 1 - h), (x + s * .06, y - .010, 1 - .02)], .0035, flat('#b8bccc', .8), 4)
    g.lathe([(0, -.045), (.055, -.043), (.072, -.030), (.078, -.018)], x, y, 1 - .03, flat(RED, .3), 18, 'y')
    g.ring(x, y, 1 - .03, .026, .042, y - .056, y - .044, flat('#e05a48', .3), 18, .7, 5.6)
    g.build()


def hand_licence(K, i):
    x, y, w, h = X(K.u), D(K.y), .54, .72
    lit(K, .8)
    page(paper_png('licence'), lambda u, v: (x + (u - .5) * w, y - .05 * math.sin(v * 3.1) - .03 * math.cos(u * 3.1), 1 + (.5 - v) * h - .03 * math.sin(u * 3.1) + .07 * max(0, u + v - 1.7) ** 1.5), 12, 14, .42)
    g = G('clip')
    g.tube([(x - .16, y - .07, 1.30), (x - .16, y - .07, 1.42), (x - .10, y - .07, 1.42), (x - .10, y - .07, 1.27), (x - .19, y - .07, 1.27), (x - .19, y - .07, 1.40)], .008, tin('#d6dde2'), 5)
    for a, l in ((.13, .17), (.20, .14)):
        g.slab([(x + a - .03, 1 - .24), (x + a - .035, 1 - .24 - l), (x + a, 1 - .24 - l + .04), (x + a + .035, 1 - .24 - l), (x + a + .03, 1 - .24)], y - .075, y - .070, flat('#8a1c1c', .6))
    g.build()


def hand_slip(K, i):
    x, y, w, h = X(K.u), D(K.y), .36, .48
    lit(K, .8)
    page(paper_png('slip'), lambda u, v: (x + (u - .5) * w, y - .04 * math.sin(v * 3.1), 1 + (.5 - v) * h + .02 * math.sin(u * 3.1)), 8, 10, .38)


def paper_scrap(K, i):
    """what the shredder leaves: strips, curls, once in a while a corner with a word on it"""
    x, y = X(K.u), D(K.y)
    lit(K, 1.9, 2.6)
    if i in (0, 1, 2):
        w, h, c = ((.27, .055, 5.2), (.21, .050, 2.4), (.24, .050, -3.6))[i]
        g = G('strip')
        g.sheet(lambda u, v: (x + (u - .5) * w, y + .03 * math.cos(u * c), 1 + (v - .5) * h + .045 * math.sin(u * c)), 14, 3, flat(('#f8f2e0', '#dfe8e6', '#f2dca8')[i], .85))
        for k in range(5):
            a = .12 + k * .17
            g.poly([(x + (q - .5) * w, y - .008 + .03 * math.cos(q * c), 1 + (b - .5) * h + .045 * math.sin(q * c)) for q, b in ((a, .3), (a + .06, .3), (a + .06, .7), (a, .7))], flat('#5a5666', .9))
        g.build()
    else:
        w = (.17, .20, .15)[i - 3]
        page(paper_png('form', i), lambda u, v: (x + (u - .5) * w * (1 - .25 * v * (i == 4)), y - .03 * math.sin(v * 3.1), 1 + (.5 - v) * w * .8 + .02 * math.sin(u * 5)), 6, 6, .3)


# ================================================================================================= the telephone
def desk_phone(K, i):
    """the clerk's desk as the room has it. Frames: 0 quiet, 1 / 2 it rings, 3 somebody has the receiver"""
    x, d, old = X(K.u), D(K.y), pa._receiver
    lit(K, 0.)

    def receiver(g, a, y, z, ang=0., s=1.):
        if i < 3:
            old(g, a, y, z + (.022 if i else 0.), (0., .13, -.13)[i], s)
        else:
            for q in (-.075, .075):                                    # two empty hooks
                g.box(a + q - .018, a + q + .018, y - .03, y + .02, z - .04, z + .012, lacquer_())
            g.box(a - .03, a + .03, y - .02, y + .01, z - .04, z - .015, flat('#d8d2c0', .3))
    pa._receiver = receiver
    try:
        g = G('p_desk_phone')
        pa.p_desk_phone(g, x, d, {})
        g.build()
    finally:
        pa._receiver = old


def lacquer_():
    return pa.lacquer()


def phone_floor(K, i):
    """on its way to the shredder: 0 upright, 1 / 2 pulled over one edge or the other"""
    x, y = X(K.u), D(K.y)
    lit(K)
    g, m = G('phone'), flat('#2a2632', .20, .8)
    g.box(x - .25, x + .25, y - .20, y + .20, 0, .055, m)
    g.prism([(y - .19, .055), (y + .19, .055), (y + .17, .24), (y + .03, .27)], x - .21, x + .21, m)
    g.lathe([(0, -.03), (.115, -.03), (.12, .0), (.12, .03)], x, y - .115, .150, tin('#d6dde2'), 26, 'y')
    for k in range(10):
        a = .4 + k * .55
        g.lathe([(0, -.036), (.016, -.036), (.016, -.03)], x + .080 * math.cos(a), y - .115, .150 + .080 * math.sin(a), flat('#1a1620'), 8, 'y')
    g.lathe([(0, -.045), (.042, -.045), (.042, -.03)], x, y - .115, .150, flat('#f4ead0', .4), 14, 'y')
    for q in (-.13, .13):
        g.box(x + q - .025, x + q + .025, y + .0, y + .10, .25, .32, m)
    tilt(g, (0., .20, -.17)[i], x + (0, -.25, .25)[i], 0)
    b0 = len(g.v)
    pa._receiver(g, x - .58, y - .10, .075, .12, 2.0)
    pa._curl(g, (x - .24, y - .05, .06), (x - .42, y - .14, .06), .022, 7, -.03, .008)
    g.build()


# ================================================================================================= what the men leave behind
def twin_jackets(K, i):
    """folded over the crank as only a valet or a lawyer does it"""
    x, y = X(K.u), D(K.y) - .06
    lit(K)
    for k in (1, 0):
        cx, sh = x - .235 + k * .50, .10 * k
        gr, dk, li = cloth(shade('#1b5a3e', .02 + sh)), cloth('#0f3a29'), cloth('#d8a848', '#b8843a', .045)
        g, yy, w, zt, zb = G('jacket'), y - .05 + k * .05, .44, 1.20 + .03 * k, .46 + .05 * k

        def body(u, v, o=0.):
            a = (u - .5) * w * (1 + .10 * v)
            return cx + a, yy - .16 * math.sin(min(1., v * 5) * 1.57) - o - .018 * math.sin(u * 15 + k) * v, zt + .035 * math.sin(u * 3.1) - (zt - zb) * v
        g.sheet(lambda u, v: body(u, 1 - v), 22, 22, gr)
        # collar, lapels, the pocket with a white edge of handkerchief, two buttons
        P = lambda u, v, o=.012: body(u, v, o)
        for s in (-1, 1):
            q = lambda a, v: P(.5 + s * a, v)
            for pts, m in (([q(.04, .02), q(.24, .02), q(.30, .16), q(.18, .24), q(.22, .30), q(.02, .62)], dk), ([q(.02, .02), q(.045, .02), q(.012, .60)], flat('#f4f0e4', .8))):
                g.poly(pts if s < 0 else pts[::-1], m)
        for v in (.68, .82):
            p = P(.53, v)
            g.ball(p[0], p[1], p[2], .020, gold(), 9)
        p = P(.80, .34)
        g.box(p[0] - .055, p[0] + .055, p[1] - .010, p[1], p[2] - .008, p[2] + .012, dk)
        for o in (-.030, .0, .030):
            g.poly([(p[0] + o - .022, p[1] - .012, p[2] + .012), (p[0] + o + .022, p[1] - .012, p[2] + .012), (p[0] + o + .004, p[1] - .012, p[2] + .060)], flat('#fbf8ee', .8))
        # the lining at the fold, a sleeve that hangs down
        g.sheet(lambda u, v: (cx + (u - .5) * w * .98, yy + .02 + .05 * v, zt + .035 * math.sin(u * 3.1) - .01 + .035 * math.sin(v * 3.1)), 12, 4, li)
        s = -1 if k == 0 else 1
        g.tube([(cx + s * w * .46, yy - .06, zt - .08), (cx + s * w * .56, yy - .10, zt - .40), (cx + s * w * .54, yy - .10, zb - .10)], [.055, .060, .052], gr, 12)
        g.tube([(cx + s * w * .54, yy - .10, zb - .10), (cx + s * w * .538, yy - .10, zb - .125)], .046, flat('#fbf8ee', .7), 12)
        g.build()
    geo.card(ar.words_png((('HARROW', BEBAS, '#1f4a38', 1.), ('OR STONE', BEBAS, '#1f4a38', 1.)), '#f4e8c0', 150, 90), x + .04, .92, .22, .14, y=y - .26, rot=-.06, glow=.3, name='card sharp')


def shoe(g, x, y, s=1):
    """a patent leather shoe, 13 units long, no longer young: the nose points to s, the sole has a hole in it that one does not see"""
    m, k = flat('#221e2a', .16, .9), .48
    P = lambda a, z: (x + s * a * k, z * k)
    out = [P(-.46, .05), P(-.47, .20), P(-.40, .36), P(-.30, .34), P(-.08, .30), P(.06, .25), P(.24, .22), P(.42, .16), P(.50, .10), P(.50, .05)]
    g.slab(out[::-1] if s < 0 else out, y - .10, y + .10, m, True)
    g.slab([P(-.48, 0), P(.51, 0), P(.51, .05), P(-.48, .05)][::s], y - .115, y + .11, flat('#8a5a38', .6))
    g.slab([P(-.48, -.06), P(-.22, -.06), P(-.22, 0), P(-.48, 0)][::s], y - .11, y + .10, flat('#2a1c18', .6))
    g.slab([P(-.40, .345), P(-.12, .295), P(-.12, .325), P(-.36, .385)][::s], y - .07, y + .10, flat('#a02c38', .6))        # its lining is red
    for a, z in ((-.10, .30), (-.02, .27)):
        g.tube([(x + s * a * k - .03, y - .108, z * k - .005), (x + s * a * k + .03, y - .108, z * k + .02)], .009, flat('#5a5468', .5), 5)
    g.tube([(x + s * k * q, y - .106, k * z) for q, z in ((.22, .215), (.26, .14), (.25, .07))], .006, flat('#6a6478', .5), 5)
    g.ball(x + s * .16, y - .098, .085, .026, flat('#fdfbff', .1), 8, rz=.012, ry=.006)


def quill_shoe(K, i):
    lit(K)
    g = G('shoe')
    shoe(g, X(K.u), D(K.y) - .1, 1)
    g.build()


def quill_mess(K, i):
    """precedents, all of them. And one shoe"""
    x, y, r = X(K.u), D(K.y), random.Random(31)
    lit(K)
    g = G('mess')
    for k, (a, b, t) in enumerate(((.62, -.2, .3), (-.95, .5, -.5))):  # two folders that gave way
        c, n = math.cos(t), math.sin(t)
        g.poly([(x + a + p * c - q * n, y + b + p * n + q * c, .008) for p, q in ((-.34, -.36), (.34, -.36), (.34, .36), (-.34, .36))], flat(('#c89a58', '#8fb0a0')[k], .85))
    for k, (a, b) in enumerate(((-1.42, -.55), (1.30, .35), (.95, -.95), (-.30, -1.15))):      # drafts
        for q in range(4):
            g.ball(x + a + r.uniform(-.03, .03), y + b, .07 + r.uniform(-.01, .02), .070 + r.uniform(0, .015), flat(('#f6f1e2', '#ece4cc')[q % 2], .9), 7)
    g.tube([(x - .5 + .11 * t, y - .7 + .25 * math.sin(t * 1.1), .02 + .03 * abs(math.sin(t * .9))) for t in range(12)], .012, flat('#c8303a', .6), 5)
    shoe(g, x - 27 / 28, y - 1.05, 1)
    g.build()
    for k in range(19):
        a, b = r.uniform(-1.62, 1.48), r.uniform(-1.35, .75)
        if abs(a + .95) < .34 and b < -.55:
            b += .9
        page(paper_png('form', k) if k % 6 != 2 else paper_png('notice', k), lying(x + a, y + b, .38, .62, r.uniform(-1.2, 1.2), .012 + .005 * k, r.choice((0, 0, .06, -.09, .14))), 6, 8, .22)


# ================================================================================================= the lift
@art2d.cached
def marks_close(letter, first, last, n, c, w=130, h=600, lo=.30, hi=.92, c2=None):
    """the marks where the room has them (rec.marks_png, the same dice), three times as fine: every year at its line, pencil that has been gone over twice, and what a child
    adds to its own height. The old ones look out from under a coat of paint"""
    q, r, z = 3, random.Random(letter), random.Random(letter + 'close')
    im = Image.new('RGBA', (w * q, h * q), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    old = letter == 'G'
    c = '#5a3e30' if old else '#322c44'
    rows = []
    for i in range(n):
        y = h * (1 - (lo + (hi - lo) * (i / max(1, n - 1)) ** .92))
        long_ = i in (0, n - 1)
        a = y + r.uniform(-3, 3)
        e = 6 + (w - 12) * (1. if long_ else r.uniform(.34, .52))
        rows.append((a, e, y + r.uniform(-3, 3), long_))
    for i, (a, e, b, long_) in enumerate(rows):
        for k in range(3):                                                              # a pencil is not a pen: three passes, none on the other
            o = z.uniform(-1.1, 1.1)
            d.line([((6 + (e - 6) * t) * q, (a + (b - a) * t + o + z.uniform(-.5, .5)) * q) for t in (0, .25, .5, .75, 1)], fill=c + ('ff', 'c0', '90')[k], width=(9, 7, 5)[k], joint='curve')
        d.line((6 * q, (a - 5) * q, 6 * q, (a + 5) * q), fill=c, width=8)                # where the ruler lay on somebody's head
        t = str(first + i) if long_ else "'%d" % ((first + i) % 100)
        f = art2d.font(PEN, (40 if long_ else 21) * q)
        if long_:
            d.text(((w - 10) * q, (b - 3 if i else b + 3) * q), t, font=f, fill=c, anchor='rb' if i else 'rt')
        else:
            d.text(((e + 5 + (i % 2) * 24) * q, (b + 1) * q), t, font=f, fill=c, anchor='lm')
    y = h * (1 - lo)
    d.text((w * .40 * q, (y + 58) * q), letter + '.', font=art2d.font(PEN, 88 * q), fill=c, anchor='mt')
    x0, y0 = w * .80 * q, (y + 96) * q
    if old:                                                                              # a bird on one leg: she could draw her own name before she could write it
        p = lambda *v: [(x0 + a * q, y0 + b * q) for a, b in v]
        d.line(p((-9, 4), (-4, -7), (6, -8), (12, -1), (4, 4), (-9, 4)), fill=c, width=6, joint='curve')
        d.line(p((11, -2), (15, -12), (12, -22), (17, -26), (26, -23)), fill=c, width=6, joint='curve')
        d.line(p((0, 4), (0, 26), (5, 26)), fill=c, width=5)
        d.line(p((3, 4), (7, 13), (0, 15)), fill=c, width=5)
        wash = Image.new('RGBA', im.size, (0, 0, 0, 0))                                  # the paint over it, rubbed off where a thumb has been
        dw = ImageDraw.Draw(wash)
        for k in range(46):
            x, v, s = z.uniform(0, w), y + z.uniform(-170, 190), z.uniform(5, 17)
            dw.polygon([((x + s * z.uniform(.6, 1.) * math.cos(j * .9)) * q, (v + s * 1.5 * z.uniform(.6, 1.) * math.sin(j * .9)) * q) for j in range(7)], fill=(240, 218, 176, z.choice((70, 90, 120))))
        im.alpha_composite(wash)
        d, (a, e, b, _) = ImageDraw.Draw(im), rows[0]                                    # but the year it began one can still read
        d.text(((w - 10) * q, (b + 3) * q), str(first), font=art2d.font(PEN, 40 * q), fill=c, anchor='rt')
    else:                                                                                # a record, a star for the year she grew like a weed
        for s in (15, 10, 3):
            d.ellipse((x0 - s * q, y0 - s * q, x0 + s * q, y0 + s * q), outline=c, width=5 if s > 3 else 9)
        a, e, b, _ = rows[7]
        sx, sy = (e + 46) * q, (b - 7) * q
        d.line([(sx + 8 * q * math.sin(j * 2.513), sy - 8 * q * math.cos(j * 2.513)) for j in range(6)], fill=c, width=5, joint='curve')
    return im


def door_marks(K, i):
    """both posts and the stairs between them, as the room has them, by the light of a torch"""
    rec.shell(K)
    was, rec.marks_png = rec.marks_png, marks_close
    try:
        rec.stairs(K)
    finally:
        rec.marks_png = was
    geo.light('SPOT', (X(588), -2.4, 1.5), 260, '#ffe2ac', .22, spot=70)
    geo.light('POINT', (X(588), -1.6, 2.3), 34, '#ffc890', .4)


def lift_leaf(K, i):
    """the leaf that goes to the left (0) or to the right (1), standing exactly where the room has a plain one"""
    x, z = X(K.u), 2.338
    a, b = (x - 26 / 28, x - .004) if i == 0 else (x + .004, x + 26 / 28)
    s, o = (-1, x - .004) if i == 0 else (1, x + .004)                    # everything is measured from the gap: at(q) = q metres away from it
    at = lambda q: o + s * q
    bx = lambda g, q0, q1, y0, y1, z0, z1, m: g.box(min(at(q0), at(q1)), max(at(q0), at(q1)), y0, y1, z0, z1, m)
    base, sunk = paint('#c8984c', .28, .10, .12, under='#7a5a2c', metal=.35), paint('#8c6034', .34, .05, .12, metal=.3)
    hi, W = flat('#f0c468', .25, .6, .5), 26 / 28
    geo.light('POINT', (x - 1.5, -2.4, 2.7), 95, '#ffe2b0', .3), geo.light('POINT', (x + 1.5, -2.0, 1.0), 30, '#ffc890', .4)
    g, y = G('leaf'), .10
    g.box(a, b, y, y + .05, 0, z, base)
    bx(g, .075, W - .10, y - .004, y, .30, z - .10, sunk)                 # the field
    for q0, q1, z0, z1 in ((.060, W - .085, z - .115, z - .095), (.060, W - .085, .285, .305), (.060, .080, .29, z - .10), (W - .105, W - .085, .29, z - .10)):
        bx(g, q0, q1, y - .016, y, z0, z1, hi)
    for k in range(3):                                                  # flutes at the outer edge
        bx(g, W - .070 + k * .022, W - .058 + k * .022, y - .012, y, .05, z - .03, hi)
    # half a medallion; the C belongs to both leaves
    zm, arc = 1.52, (math.pi / 2, 3 * math.pi / 2) if i == 0 else (-math.pi / 2, math.pi / 2)
    n = 26
    half = lambda r_: [(x + r_ * math.cos(arc[0] + (arc[1] - arc[0]) * k / n) + s * .004, zm + r_ * math.sin(arc[0] + (arc[1] - arc[0]) * k / n)) for k in range(n + 1)]
    g.slab(half(.43), y - .020, y, flat('#3a2036', .4))
    g.ring(x + s * .004, y, zm, .405, .440, y - .034, y - .016, hi, n, *arc)
    g.ring(x + s * .004, y, zm, .335, .350, y - .028, y - .016, hi, n, *arc)
    c0, c1 = (.72, math.pi / 2) if i else (math.pi / 2, 3 * math.pi / 2)
    C = flat('#ffdf96', .3, .5, .3)
    g.ring(x + s * .004, y, zm, .175, .275, y - .046, y - .018, C, n, c0, c1)
    if i:
        g.ring(x + s * .004, y, zm, .175, .275, y - .046, y - .018, C, n, -math.pi / 2, -.72)
        for t in (.72, -.72):
            g.slab([(x + .10 + .13 * math.cos(t) + dx, zm + .225 * math.sin(t) + dz) for dx, dz in ((-.03, -.07), (.035, -.07), (.035, .07), (-.03, .07))], y - .048, y - .018, C)
    for k in range(5):                                                  # rays up from it
        q = .10 + k * .155
        for z0, z1 in ((zm + math.sqrt(max(.0, .46 ** 2 - min(q, .45) ** 2)) + .03, z - .13),):
            if z1 - z0 > .05:
                bx(g, q - .012, q + .012, y - .012, y, z0, z1, hi)
    # a crane in the reeds, looking at the other one
    e = lambda pts, r_, m=hi: g.tube([(at(q), y - .014, zz) for q, zz in pts], r_, m, 8)
    g.ball(at(.50), y - .004, .735, .150, hi, 18, rz=.075, ry=.035)
    g.slab([(at(q), zz) for q, zz in (((.52, .79), (.74, .66), (.79, .56), (.60, .67)) if i == 0 else ((.60, .67), (.79, .56), (.74, .66), (.52, .79)))], y - .03, y - .004, hi)
    e([(.38, .76), (.30, .84), (.32, .93), (.40, 1.00), (.36, 1.075), (.29, 1.07)], [.040, .032, .026, .024, .026, .018])
    e([(.29, 1.07), (.155, 1.035)], [.018, .005])
    e([(.33, 1.10), (.41, 1.125)], [.016, .005], flat('#c8342c', .4))
    e([(.50, .68), (.47, .50), (.50, .33)], .012)
    e([(.56, .68), (.62, .52), (.53, .47)], .012)
    for k, (q, zz, le) in enumerate(((.13, .86, .10), (.20, .74, .08), (.70, 1.02, .10), (.77, .88, .08), (.645, .90, .07))):
        e([(q, .31), (q + le * .3, zz * .7), (q + le * .7, zz)], [.010, .008, .012])
    # wear: a kick plate, scratches at the height of a trolley, the place where a thousand palms have helped
    bx(g, .02, W - .02, y - .010, y, .03, .235, tin('#a8a098'))
    for k in range(6):
        g.ball(at(.07 + k * .155), y - .010, .205, .010, hi, 6)
    for k, (q, l, zz) in enumerate(((.12, .34, .15), (.30, .50, .115), (.52, .25, .165))):
        bx(g, q, q + l, y - .0125, y - .010, zz, zz + .006, flat('#e8e4dc', .4))
    g.ball(at(.042), y - .002, 1.06, .030, flat('#ffe9b0', .15, .8, .4), 12, rz=.13, ry=.004)
    g.build()


def hall_shell(x, floor, wall, d1=2.1, low=None):
    g = G('hall')
    a, b = x - 1.03, x + 1.03
    g.quadz(a, b, .13, d1 + .02, .001, floor)
    g.box(a, b, d1, d1 + .05, 0, 3.4, wall)
    g.box(a - .05, a, .13, d1, 0, 3.4, wall)
    g.box(b, b + .05, .13, d1, 0, 3.4, wall)
    if low:
        g.box(a, b, d1 - .03, d1, 0, .62, low)
        g.box(a, b, d1 - .05, d1, .60, .65, ms.gilt())
    return g


def lift_hall(K, i):
    """what the doors open on: 0 the Atrium after hours, then the floors 4, 8, 12, 20, 27, 31 as Walter announces them"""
    x, br, r = X(K.u), ms.gilt(), random.Random(i)
    if i == 0:
        g = hall_shell(x, marble('#c8a8d0', '#6a4a80', .5, .06), flat('#1c1a48', .6))
        for k in range(4):                                             # the big window, the town in it
            g.box(x - 1. + k * .66, x - .96 + k * .66, 2.02, 2.1, 0, 3.2, flat('#5a5490', .4))
        for k in range(70):
            a, zz = r.uniform(-.95, .95), .42 + abs(r.gauss(0, .34))
            g.box(x + a, x + a + .028, 2.08, 2.09, zz, zz + .034, emit(r.choice(('#ffd890', '#ffe8c0', '#9ac0ff')), 3, 1.6))
        g.box(x - 1., x + 1., 1.98, 2.1, .30, .40, br)
        g.lathe([(.30, 0), (.30, .16), (.24, .20), (.22, .26), (.215, 3.)], x + .66, 1.2, 0, marble('#e8d8ec', '#8a70a0', .4, .1), 26)
        g.lathe([(.235, .22), (.245, .25), (.235, .28)], x + .66, 1.2, 0, br, 26)
        wh = flat('#f0ecf6', .6)
        g.box(x - .86, x + .06, 1.30, 1.80, .10, .34, wh), g.box(x - .86, x + .06, 1.72, 1.86, .10, .66, wh), g.box(x - .92, x - .80, 1.28, 1.84, .06, .48, wh), g.box(x + .0, x + .12, 1.28, 1.84, .06, .48, wh)
        g.build()
        geo.card(ar.words_png((('PLEASE', BEBAS, '#2a2438', 1.), ('DO NOT.', BEBAS, '#a02a2a', 1.)), '#f8f4ea', 180, 110, '#c8a050'), x - .40, .56, .42, .25, y=1.70, glow=.4, name='card sharp')
        geo.light('POINT', (x - .3, .9, 1.9), 30, '#ffb0b8', .3), geo.light('POINT', (x + .5, .5, 1.6), 16, '#8a90ff', .3)
    elif i == 1:                                                       # doors, and the men who hold them
        g = hall_shell(x, carpet('#8a2848', '#a83a58', .4), flat('#7a3048', .7), low=wood('#5a3020', rough=.35))
        for k in range(3):
            c, dr = x - .66 + k * .66, paint('#efe2c6', .4, .2, .2, under='#a08a68')
            g.box(c - .275, c + .275, 2.0, 2.09, 0, 1.64, br)
            g.box(c - .235, c + .235, 1.97, 2.05, 0, 1.60, dr)
            for z0, z1 in ((.16, .62), (.74, 1.12)):
                g.box(c - .17, c + .17, 1.955, 1.97, z0, z1, paint('#d8c49c', .4, .2, .2, under='#a08a68'))
            g.ball(c + .19, 1.93, .70, .036, br, 12)
            g.box(c - .15, c + .15, 1.945, 1.97, 1.22, 1.46, flat('#3a1a2c', .4))
            text('4' + 'ABC'[k], c, 1.34, .17, flat('#ffdf96', .4), BEBAS, 1.94, .002, 0, name='t sharp')
            if k < 2:
                g.lathe([(.02, 0), (.055, .05), (.065, .14), (.05, .15)], c + .33, 1.93, 1.36, emit('#ffe0a0', 5, 2.2), 12)
                g.box(c + .315, c + .345, 1.95, 2.1, 1.26, 1.37, br)
        g.build()
        geo.light('POINT', (x - .33, 1.6, 1.55), 18, '#ffcf90', .1), geo.light('POINT', (x + .33, 1.6, 1.55), 18, '#ffcf90', .1), geo.light('POINT', (x, .8, 2.2), 24, '#ffd8a8', .3)
    elif i == 2:                                                       # coats
        g = hall_shell(x, wood('#8a5a38', rough=.3), flat('#31566a', .7), low=wood('#3a2a30', rough=.4))
        g.tube([(x - 1., 1.35, 1.40), (x + 1., 1.35, 1.40)], .022, br, 8)
        g.box(x - 1., x + 1., 1.3, 1.75, 1.56, 1.585, wood('#5a3626'))
        cols = ('#c83a3a', '#d8b070', '#3a4a7a', '#e8dcc4', '#5a7a4a', '#7a4a80', '#2a2630', '#d88a3a')
        for k in range(8):
            c, ln, wd = x - .86 + k * .245, r.uniform(.86, 1.12), .27
            m = cloth(cols[k]) if k != 3 else cloth('#e8dcc4', '#b89a78', .05)
            g.tube([(c, 1.35, 1.43), (c, 1.35, 1.37)], .010, br, 5)
            g.sheet(lambda u, v, c=c, ln=ln, wd=wd, k=k: (c + (u - .5) * wd * (.72 + .5 * v if v > .10 else .35 + 3.7 * v), 1.33 - .05 * math.sin(u * 9.4 + k) * (.3 + v) - .05, 1.37 - ln * (1 - (1 - v))), 12, 12, m)
            g.box(c - .012, c + .012, 1.23, 1.26, 1.36 - ln * .9, 1.18, flat(shade(cols[k], -.4)))
            if k % 2 == 0:
                g.box(c + .05, c + .11, 1.22, 1.225, 1.04, 1.12, flat('#f4ead0', .8))
        for k, (a, c_) in enumerate(((-.72, '#2a2630'), (-.26, '#b84a3a'), (.24, '#e8d8b0'), (.70, '#3a4a7a'))):
            g.lathe([(.15, 0), (.155, .012), (.09, .02), (.085, .10), (.05, .135), (0, .14)], x + a, 1.45, 1.585, flat(c_, .7), 18)
        g.build()
        geo.light('POINT', (x, .8, 2.1), 40, '#ffe0b0', .3)
    elif i == 3:                                                       # umbrellas; it has never rained on twelve
        g = hall_shell(x, tiles('#c8d0dc', .3, .3), flat('#3c4478', .7), low=wood('#2c2438', rough=.4))
        g.box(x - .95, x + .95, 2.0, 2.09, 1.30, 1.38, wood('#6a4030', rough=.3))
        for k in range(8):
            c, ln = x - .84 + k * .24, .84
            m = flat(('#1e1a28', '#1e1a28', '#8a2438', '#1e1a28', '#22305a', '#1e1a28', '#1e1a28', '#2a5a48')[k], .3, .5)
            g.tube([(c + .05 * math.cos(t * .52) - .05, 1.93, 1.36 + .05 * math.sin(t * .52)) for t in range(7)] + [(c - .10, 1.93, 1.30)], .014, wood('#a86a3a', rough=.3), 7)
            g.tube([(c, 1.93, 1.36), (c, 1.93, 1.20)], .013, wood('#a86a3a', rough=.3), 7)
            g.lathe([(.012, 0), (.030, .12), (.058, .50), (.050, .62), (.02, .66)], c, 1.93, 1.20 - ln + .16, m, 10)
        n = 8
        def dome(u, v):
            t = 2 * math.pi * u
            bl = abs(math.sin(n * t / 2))
            q = .46 * math.sin(v * 1.5) * (1 - .06 * bl * v)
            return x - .46 + q * math.cos(t), 1.0 + q * math.sin(t), .10 + .36 * math.cos(v * 1.5) + .05 * bl * v ** 3
        g.sheet(dome, 64, 12, flat('#1c1826', .2, .8))
        g.tube([(x - .46, 1., .46), (x - .46, 1., .56)], .012, br, 6)
        g.lathe([(.14, 0), (.17, .30), (.165, .30), (.13, .02), (0, .02)], x + .52, .95, 0, flat('#b8c0cc', .3, .6, .4), 20)
        g.build()
        geo.card(ar.words_png((('RAIN SO FAR: 0', BEBAS, '#22305a', 1.),), '#f8f2dc', 330, 70, '#c8a050'), x + .02, 1.545, 1.24, .24, y=2.0, glow=.4, name='card sharp')
        geo.card(ar.words_png((('0 MM', BEBAS, '#a02a2a', 1.),), '#f8f2dc', 110, 60), x + .52, .17, .20, .11, y=.77, glow=.3, name='card sharp')
        geo.light('POINT', (x + .1, .7, 2.0), 62, '#e6eaff', .3)
    elif i == 4:                                                       # indoor golf
        g = hall_shell(x, carpet('#4aa050', '#5cb45c', .5), flat('#8accf0', .8))
        g.slab([(x - 1.03, 0), (x + 1.03, 0), (x + 1.03, .52), (x + .55, .66), (x + .1, .50), (x - .35, .74), (x - 1.03, .55)], 2.04, 2.1, flat('#3f8a4a', .9))
        g.slab([(x - 1.03, 0), (x + 1.03, 0), (x + 1.03, .30), (x + .3, .42), (x - .4, .28), (x - 1.03, .40)], 2.0, 2.04, flat('#62b05a', .9))
        for a, zz, q in ((-.62, 1.42, .16), (-.45, 1.46, .12), (-.78, 1.40, .11), (.10, 1.24, .10), (.22, 1.27, .13), (.36, 1.24, .09)):
            g.ball(x + a, 2.08, zz, q, flat('#fbfaf2', .9), 14, rz=q * .55, ry=.02)
        g.slab([(x + .60 + .17 * math.cos(k * .785 + .2) * (1 + .25 * (k % 2)), 1.36 + .15 * math.sin(k * .785 + .2) * (1 + .3 * (k % 2))) for k in range(8)], 2.075, 2.085, brick('#b0563c'))
        for k in range(5):                                             # a drive that went through the sky
            g.tube([(x + .60 + .17 * math.cos(k * 1.3), 2.07, 1.36 + .15 * math.sin(k * 1.3)), (x + .60 + .33 * math.cos(k * 1.3 + .1), 2.07, 1.36 + .28 * math.sin(k * 1.3 + .1))], .006, flat('#4a7a9a'), 4)
        g.lathe([(0, .02), (.34, .015), (.40, .0)], x - .52, .80, 0, flat('#f0dc9c', .95), 26)
        g.lathe([(0, .012), (.085, .012)], x + .30, .85, 0, flat('#14201c'), 18)
        g.tube([(x + .30, .85, 0), (x + .30, .85, 1.66)], .013, flat('#fbf8ee', .5), 8)
        g.sheet(lambda u, v: (x + .31 + .40 * u, .85 - .03 * math.sin(u * 6), 1.64 - .28 * v * (1 - .55 * u) - .12 * u), 12, 6, flat('#d8322c', .7))
        g.ball(x - .20, .60, .035, .036, flat('#ffffff', .4), 12)
        g.build()
        text('20', x + .42, 1.47, .15, flat('#fff4dc', .5), BEBAS, .80, .002, 0, name='t sharp')
        geo.light('POINT', (x, .8, 2.3), 52, '#fff2d0', .4)
    elif i == 5:                                                       # supper, from a distance
        g = hall_shell(x, wood('#5a3222', rough=.2), flat('#6a2238', .7), low=wood('#4a2620', rough=.35))
        g.box(x - .42, x + .42, 2.0, 2.09, .98, 1.62, br)
        g.box(x - .35, x + .35, 1.99, 2.0, 1.05, 1.55, flat('#2c2038', .5))
        g.ball(x, 1.985, 1.33, .085, flat('#e8b890', .7), 14, ry=.01), g.ball(x, 1.98, 1.10, .20, flat('#1a1622', .6), 16, rz=.14, ry=.01)
        g.poly([(x - .07, 1.965, 1.22), (x + .07, 1.965, 1.22), (x, 1.965, 1.06)][::-1], flat('#fbf8ee', .8))
        g.box(x - .82, x + .82, .95, 1.60, .0, .72, cloth('#f8f2e6')), g.box(x - .86, x + .86, .92, 1.64, .70, .735, cloth('#fffaf0'))
        for k in range(12):
            g.tube([(x - .78 + k * .142, .945, .02), (x - .78 + k * .142, .945, .68)], .010, cloth('#d8cdbc'), 5)
        for a in (-.56, .56, .0):
            g.lathe([(.20, 0), (.21, .01), (.16, .02), (.155, .07), (.12, .14), (.06, .185), (0, .195)], x + a, 1.15, .735, tin('#d6dde2'), 22)
            g.ball(x + a, 1.15, .95, .022, br, 9)
        for a in (-.28, .28):
            g.lathe([(.06, 0), (.03, .02), (.015, .06), (.015, .30)], x + a, 1.30, .735, br, 12)
            for q in (-.10, 0, .10):
                g.tube([(x + a, 1.30, .92), (x + a + q, 1.30, .98), (x + a + q, 1.30, 1.03 + .05 * (q == 0))], .010, br, 6)
                g.tube([(x + a + q, 1.30, 1.03 + .05 * (q == 0)), (x + a + q, 1.30, 1.13 + .05 * (q == 0))], .012, flat('#fbf4e0', .7), 7)
                g.ball(x + a + q, 1.30, 1.17 + .05 * (q == 0), .016, emit('#ffd070', 9, 3.2), 8, rz=.034)
        g.build()
        for a in (-.28, .28):
            geo.light('POINT', (x + a, 1.1, 1.35), 14, '#ffbe70', .08)
        geo.light('POINT', (x, .6, 2.0), 20, '#ffd0a0', .3)
    else:                                                              # Records
        g = hall_shell(x, stone('#7f968e', .5, .3, .2), flat('#24423a', .7), 2.3)
        g.build()
        K.rng = random.Random(4)
        ar.rack(K, K.u - 28, K.u + 28, 2, top=2.75, d=1.72, dp=.46)
        g = G('drift')
        for k in range(46):
            a, q = r.uniform(-1., 1.), r.uniform(0, .5)
            g.ball(x + a, 1.62 - q, 0, r.uniform(.10, .20), flat(r.choice(('#f6f0e0', '#e8e2d0', '#dfe8e6')), .95), 9, rz=(.24 - .36 * q) * (.7 + .5 * abs(a)))
        for k in range(60):
            a, q, t = r.uniform(-1., 1.), r.uniform(.05, 1.1), r.uniform(0, 3)
            g.tube([(x + a, 1.60 - q, .02 + max(0, .16 - q * .2)), (x + a + .07 * math.cos(t), 1.60 - q + .05 * math.sin(t), .03 + max(0, .17 - q * .2))], .008, flat(r.choice(('#fbf6e6', '#d8e0de')), .9), 4)
        g.build()
        geo.light('POINT', (x, .8, 2.1), 46, '#e8f0d0', .3)


def cage(late):
    """the glass gate of a round lift, bent like the car. Frame 0 is shut, the last one is open; it slides around the car"""
    def fn(K, i):
        x, d, R, z0, z1 = X(K.u), 1.22, .905, .115, 2.33
        t, br, span = i / 7., flat('#e6ad52', .28, .5, .42), 1.0
        P = lambda a, z, r_=R: (x + r_ * math.sin(a), d - r_ * math.cos(a), z)
        g = G('gate')
        k = 2.4 if late else 1.
        geo.light('POINT', (x - 1.3, -1.9, 2.8), 110 * k, '#ffeccc', .3), geo.light('POINT', (x + 1.4, -1.6, 1.2), 50 * k, '#ffe0b8', .3)
        for s in (-1, 1):
            a0 = .012 + t * .96
            A = lambda q: s * (a0 + span * q)
            for z, w in ((z0, .034), (z1, .034), (.86, .022)):
                g.tube([P(A(k / 12), z) for k in range(13)], w, br, 8)
            for q, w in ((0., .036), (1., .026)):
                g.tube([P(A(q), z0), P(A(q), z1)], w, br, 8)
            g.tube([P(A(.10), 1.00, R + .05), P(A(.10), 1.30, R + .05)], .024, flat('#fff0c0', .2, .7, .3), 9)
            for z in (1.02, 1.28):
                g.tube([P(A(.10), z), P(A(.10), z, R + .05)], .014, br, 6)
            for k in range(9):                                        # half of the C, etched
                u0, u1 = math.pi / 2 * (k / 9 * 2 - 1), math.pi / 2 * ((k + 1) / 9 * 2 - 1)
                if s > 0 and abs(u0 + u1) / 2 < .75:
                    continue
                q = lambda rr, u: P(s * (a0 + rr * math.cos(u) / R), 1.62 + rr * math.sin(u), R + .012)
                g.poly(([q(.17, u0), q(.25, u0), q(.25, u1), q(.17, u1)])[::s], emit('#fff2da', 1., .95))
        g.build()
    return fn


def dial_needle(K, i):
    """points to the right; its axle is one metre above the foot"""
    x, y, m = X(K.u), D(K.y), emit('#ffe6ae', 1., 1.0)
    L = 18.5 / 28
    g = G('needle')
    g.slab([(x - .13, 1 - .030), (x + L - .17, 1 - .012), (x + L - .17, 1 + .012), (x - .13, 1 + .030)], y - .05, y - .03, m)
    g.slab([(x + L - .20, 1), (x + L - .13, 1 - .050), (x + L, 1), (x + L - .13, 1 + .050)], y - .055, y - .03, emit('#ff5a3c', 1., .95))
    g.ring(x - .155, y, 1, .022, .050, y - .05, y - .03, m, 18)
    g.lathe([(0, -.09), (.045, -.085), (.075, -.06), (.080, -.03)], x, y, 1., gold(), 20, 'y')
    g.build()


def dial_digit(K, i):
    """one of the wheels that count the floors: a strip of a drum 6 units wide and 9 high, its middle one metre above the foot"""
    x, y = X(K.u), D(K.y)
    g = G('drum noink')
    g.sheet(lambda u, v: (x + (u - .5) * .24, y - .05 * math.sin(v * 3.1416), 1 + (v - .5) * .36), 2, 14, flat('#2c2034', .5))
    g.build()
    text(str(i), x, 1.0, .245, emit('#ffe2a0', 2, 1.15), BEBAS, y - .062, .002, 0, name='t sharp')


def lamp_red(K, i):
    """a lens of the exchange, lit or just gone out; its middle is one metre above the foot"""
    x, y = X(K.u), D(K.y)
    g = G('lamp')
    g.lathe([(.082, -.02), (.082, 0), (.056, 0)], x, y, 1., flat('#e6ad52', .3, .5, .42), 18, 'y')
    g.ball(x, y - .008, 1., .062, emit('#ff4a38', 7, 3.) if i == 0 else flat('#6a1a22', .15, .8), 16, ry=.045)
    g.ball(x - .018, y - .052, 1.022, .016, emit('#fff0dc', 5, 4.) if i == 0 else flat('#c88a90', .1), 8, ry=.008)
    g.build()


def tuck_umbrella(K, i):
    """big enough for two, black, polished by thirty summers. 0 and 1 on its way, 2 open. The stick is 6 units to the right of the foot"""
    k = (.34, .74, 1.)[i]
    x, y, n = X(K.u + 6), D(K.y), 8
    R, zr, za = 1.0 * k, 2.36 - (1 - k) * .55, 2.86
    m, rib = flat('#211f2c', .20, .9), flat('#787290', .35, .6)
    ph = .22

    def P(t, v, o=0., bl=None):
        bl = abs(math.sin(n * (t - ph) / 2)) if bl is None else bl
        q = R * math.sin(v * 1.52) * (1 - .06 * bl * v) + o * .3
        kink = -.075 * math.exp(-((t - ph - 2 * math.pi * 5 / n) / .16) ** 2) * v ** 4 * k
        return x + q * math.cos(t), y + q * math.sin(t), zr + (za - zr) * math.cos(v * 1.52) + .075 * bl * v ** 3 * k + o + kink
    g = G('umbrella')
    g.sheet(lambda u, v: P(ph + 2 * math.pi * u, 1 - v), 96, 16, m)
    for j in range(n):
        t = ph + 2 * math.pi * j / n
        g.tube([P(t, v / 12., .008, 0.) for v in range(13)], .0085, rib, 5)
        e = P(t, 1., 0., 0.)
        g.ball(e[0], e[1], e[2] - .012, .020, gold(), 8)
    t = ph + 2 * math.pi * 5 / n                                        # the rib that met a deck chair, once
    for v0, v1 in ((.66, .74), (.76, .84), (.86, .93)):
        a, b = P(t, v0, .012, 0.), P(t, v1, .012, 0.)
        g.tube([a, b], .030, flat('#efe2c0', .8), 9)
    g.tube([(x, y, za - .01), (x, y, za + .15)], [.024, .010], gold(), 9)
    g.lathe([(.055, -.02), (.035, .02), (.02, .03)], x, y, za, m, 14)
    g.tube([(x, y, za), (x, y, 1.02)], .017, tin('#d6dde2'), 8)
    g.tube([(x, y, 1.16), (x, y, .84)] + [(x + .075 - .075 * math.cos(q * .45), y, .84 - .085 * math.sin(q * .45)) for q in range(1, 8)], .026, wood('#a0582c', rough=.25), 10)
    g.lathe([(.032, 0), (.034, .05), (.032, .06)], x, y, 1.14, gold(), 12)
    g.build()
    geo.light('POINT', (x - 1.1, y - 1.7, 4.1), 150, '#cfdcff', .25), geo.light('POINT', (x + 1.7, y - .7, 3.6), 60, '#ffd2a0', .2), geo.light('POINT', (x + .2, y - 2.2, 1.2), 26, '#e8d8ff', .3)


# ================================================================================================= the list
A, L = dict(room='up_archive'), dict(room='up_lift')
MID = (-12, 12, -40, -14)
THINGS = dict(
    shelf_a=dict(A, fn=shelf(0), u=344, y=240, cell=(-48, 48, -106, 8), frames=3),
    shelf_h=dict(A, fn=shelf(1), u=604, y=240, cell=(-48, 48, -106, 8), frames=3),
    shelf_q=dict(A, fn=shelf(2), u=776, y=240, cell=(-48, 48, -106, 8), frames=3),
    shelf_wheel=dict(A, fn=shelf_wheel, u=344, y=240, cell=(-14, 14, -42, -12), den=4),
    shelf_rail=dict(A, fn=shelf_rail, u=344, y=250, cell=(-30, 180, -28, 6), frames=2),
    filed_arm=dict(A, fn=filed_arm, u=604, y=246, cell=(-12, 12, -34, 6), frames=2, den=4),
    file_box=dict(A, fn=file_box, u=690, y=250, cell=(-26, 26, -34, 8), frames=6, den=4),
    file_box_open=dict(A, fn=file_box_open, u=690, y=270, cell=(-32, 44, -30, 14), den=4),
    writ=dict(A, fn=writ, u=690, y=270, cell=(-14, 14, -44, -10), frames=4, den=4),
    hand_envelope=dict(A, fn=hand_envelope, u=690, y=270, cell=MID, den=6),
    hand_licence=dict(A, fn=hand_licence, u=836, y=250, cell=MID, den=6),
    hand_slip=dict(A, fn=hand_slip, u=780, y=264, cell=MID, den=6),
    paper_scrap=dict(A, fn=paper_scrap, u=690, y=262, cell=(-6, 6, -33, -21), frames=6, den=6),
    desk_phone=dict(A, fn=desk_phone, u=880, y=224, cell=(-24, 40, -40, 10), frames=4),
    phone_floor=dict(A, fn=phone_floor, u=900, y=240, cell=(-30, 16, -20, 8), frames=3, den=4),
    twin_jackets=dict(A, fn=twin_jackets, u=820, y=225, cell=(-20, 24, -42, 0), den=4),
    quill_shoe=dict(A, fn=quill_shoe, u=766, y=254, cell=(-10, 10, -10, 6), den=4),
    quill_mess=dict(A, fn=quill_mess, u=780, y=264, cell=(-56, 54, -18, 20)),
    lift_leaf=dict(L, fn=lift_leaf, u=870, y=214, cell=(-26, 26, -63, 0), frames=2, cut=True),
    lift_hall=dict(L, fn=lift_hall, u=870, y=214, cell=(-26, 26, -63, 0), frames=7, cut=True),
    dial_needle=dict(L, fn=dial_needle, u=465, y=214, cell=(-8, 22, -32, -21), den=6),
    dial_digit=dict(L, fn=dial_digit, u=465, y=214, cell=(-3, 3, -31, -22), frames=10, den=6, cut=True),
    door_marks=dict(fn=door_marks, room='int_records', u=588, y=196, cell=(-50, 50, -52, -4), den=9, cut=True),
    lamp_red=dict(fn=lamp_red, room='up_lobby', u=670, y=214, cell=(-5, 5, -32, -21), den=8),
    cage_door=dict(fn=cage(False), room='up_lobby', u=1180, y=214, cell=(-30, 30, -80, 0), frames=8),
    cage_door_late=dict(fn=cage(True), room='up_lobby@late', u=1180, y=214, cell=(-30, 30, -80, 0), frames=8),
    tuck_umbrella=dict(fn=tuck_umbrella, room='up_plaza@late', u=1400, y=270, cell=(-30, 44, -96, 0), frames=3))
