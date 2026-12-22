"""Single things of the uptown scenes (make.py thing uptown [names]): what velvet.gd moves about.

tram         car two on its way down the hill: five waiters at attention, five silver cloches, GUESTS ONLY where a number would be. It passes behind the
             posts and the rail of Nico's own car (room up_incline)
garden_wall  a neighbour's garden at arm's length: a wall, washing, and the dog who cannot believe it. Frames: 0 he looks left, 1 he looks right"""
import math

from kit import marble as ms
from kit.arch import *
from scn import geo
from scn.all import *

CAPS, HAND = ms.CAPS, ms.HAND


def tram(K, i):
    x, br = X(K.u), ms.gilt()
    y = D(K.y)
    bl, cr = paint('#2c4a94', .35, .12, .25, under='#8a9ab8'), paint('#efe6d2', .4, .12, .25, under='#8a7a68')
    H, dn, df = 4.7, y - 1.0, y + 1.0                             # half its length, its side towards us, the far side
    ze, zf = 3.30, 2.78
    g = G('tram')
    g.box(x - H, x + H, dn, df, -.10, .02, wood('#6a4e3c'))
    for d in (df,):                                               # the far side: boards, rail
        g.box(x - H, x + H, d - .05, d, .02, .60, bl)
        g.box(x - H, x + H, d - .08, d, .56, .68, cr)
    # the side towards us
    for k in range(38):
        a = x - H + k * 2 * H / 38
        g.box(a, a + 2 * H / 38 - .012, dn, dn + .05, .10, .66, bl)
    g.box(x - H - .03, x + H + .03, dn - .04, dn + .08, -.06, .12, cr)
    g.box(x - H - .03, x + H + .03, dn - .05, dn + .08, .62, .72, cr)
    g.box(x - H, x + H, dn - .056, dn - .046, .655, .675, br)
    g.tube([(x - H, dn, .98), (x + H, dn, .98)], .032, br, 10)
    ps = [x - H + .12 + (2 * H - .24) * k / 5 for k in range(6)]
    for px in ps:
        g.lathe([(.10, 0), (.105, .03), (.06, .10), (.045, .30), (.06, .36), (.036, .42), (.036, 2.9), (.055, 2.95), (.075, 3.02), (.036, 3.1), (.036, ze + .05)], px, dn, .02, br, 14)
        g.tube([(px, df, 0), (px, df, ze)], .03, br, 8)
        for sd in (-1, 1):
            g.tube([(px + sd * (.03 + .42 * math.sin(k * .157)), dn, ze - .72 + .62 * (1 - math.cos(k * .157))) for k in range(11)], .014, br, 6)
    # under the floor: frame, two pairs of wheels, the cable
    g.box(x - H + .3, x + H - .3, dn + .10, dn + .22, -.34, -.08, iron())
    for wx in (x - 3.2, x - 2.3, x + 2.3, x + 3.2):
        g.lathe([(.27, 0), (.27, .05), (.22, .06), (.06, .05), (.06, .10), (0, .10)], wx, dn + .10, -.36, iron(), 22, 'y')
    # the roof: striped canvas over ribs, a fringe that the ride blows back
    cv = ms._canvas(130)
    c = G('tramroof flat')
    c.sheet(lambda s_, t: (x - H - .15 + (2 * H + .3) * s_, dn - .16 + (df - dn + .3) * t, ze + .05 + .46 * math.sin(math.pi * t) ** .8), 60, 14, cloth('#3a62b4', '#f0e8d4', .30))
    c.build()
    g.box(x - H - .12, x + H + .12, dn - .10, dn + .02, ze - .04, ze + .08, wood('#8a5a3a'))
    v, n = G('tramfringe noink'), 32
    for k in range(n):
        x0, x1 = x - H - .1 + (2 * H + .2) * k / n, x - H - .1 + (2 * H + .2) * (k + 1) / n
        o, dr = .05 * math.sin(k * .9), .10
        mt = flat('#3a62b0' if k % 2 else '#f2ead6', .9)
        d = dn - .13
        v.poly([(x0, d, ze + .03), (x0 + dr * .6, d - o, zf + .20)] + [((x0 + x1) / 2 + dr * .8 - math.cos(t * .628) * (x1 - x0) / 2, d - o * 1.4, zf + .20 - .15 * math.sin(t * .628)) for t in range(1, 5)] + [(x1 + dr * .6, d - o, zf + .20), (x1, d, ze + .03)], mt)
        v.tube([((x0 + x1) / 2 + dr, d - o - .01, zf + .05), ((x0 + x1) / 2 + dr * 1.3, d - o - .01, zf - .03)], .018, flat('#e8b84a', .6), 5)
    v.build()
    # lanterns, one between every two posts
    for k in range(5):
        lx, zt = (ps[k] + ps[k + 1]) / 2, zf - .04
        g.tube([(lx, dn + .12, ze), (lx, dn + .12, zt)], .008, br, 5)
        g.lathe([(0, .10), (.05, .06), (.13, 0), (.13, -.02)], lx, dn + .12, zt - .10, br, 14)
        g.lathe([(.095, 0), (.11, .10), (.095, .20)], lx, dn + .12, zt - .32, emit('#ffd08a', 5, 2.3), 14)
        g.lathe([(0, -.04), (.11, -.02), (.12, .01), (.09, .02)], lx, dn + .12, zt - .33, br, 14)
        if k % 2 == 0:
            ms.bulb(lx, y - .2, 2.5, 70, '#ffce90', .4)
    # lamps in front and behind, the plate, the line's name along the side
    for sd in (-1, 1):
        g.lathe([(.05, 0), (.15, .04), (.18, .20), (.16, .22), (0, .22)] if sd > 0 else [(0, 0), (.16, 0), (.18, .02), (.15, .18), (.05, .22)], x + sd * (H + .04) - (.22 if sd < 0 else 0), y, .40, br, 18, 'x')
        g.ball(x + sd * (H + .24), y, .40, .13, emit('#ffe0a0', 7, 3.), 14)
    g.build()
    text('HILL INCLINE', x - 1.835, .37, .30, flat('#f4e6c0', .5), CAPS, dn - .012, .0, width=1.5)
    pr_plate(x + 1.835, .37, 1.5, .34, 'GUESTS ONLY', dn - .02)
    pr_plate(x, .37, .34, .34, '2', dn - .02)
    # five waiters at attention, a cloche on every hand; the third one would like to be somewhere else
    for k in range(5):
        wx = x + X(-92 + k * 46)
        person('desk_thrower', wx, y, .02, 'offer' if k != 2 else 'look_up', 0, flip=k % 2 == 1, glow=.30, tint='#fff2dc')
        if k != 2:
            f = -1 if k % 2 else 1
            h = G('cloche')
            h.lathe([(.27, 0), (.28, .015), (.16, .03), (0, .03)], wx + f * .36, y - .10, .80, ms.gilt(), 24)
            h.lathe([(.21, 0), (.205, .06), (.17, .14), (.10, .195), (0, .21)], wx + f * .36, y - .10, .83, chrome(), 24)
            h.ball(wx + f * .36, y - .10, 1.07, .03, ms.gilt(), 10)
            h.build()


def pr_plate(x, z, w, h, words, y):
    g = G('plate')
    g.box(x - w / 2, x + w / 2, y, y + .02, z - h / 2, z + h / 2, ms.gilt())
    g.build()
    text(words, x, z, h * .62, flat('#2a1c10', .6), CAPS, y - .006, .0, width=w * .88)


def garden_wall(K, i):
    x, y = X(K.u), D(K.y)
    st_, cap = roomwall('#6f7fae', '#8ea0cc', .6, 0, 1.2), flat('#c8d0e6', .7)
    g = G('gwall')
    for r in range(5):                                            # ashlar, half a stone moved in every row
        for k in range(-1, 11):
            a = x - 3.9 + k * .78 + (.39 if r % 2 else 0)
            b = min(a + .76, x + 3.9)
            a = max(a, x - 3.9)
            if b - a > .06:
                t = .5 + .5 * math.sin(r * 7.1 + k * 3.7)
                g.box(a, b, y, y + .3, r * .22, r * .22 + .212, flat(shade_('#6a7aa8', t * .16 - .06), .8))
    g.box(x - 4.0, x + 4.0, y - .05, y + .35, 1.10, 1.19, cap)
    pole = wood('#8a6a4a')
    for px in (x - 3.4, x + 3.5):
        g.tube([(px, y + .12, 1.1), (px, y + .12, 3.05)], .045, pole, 8)
        g.box(px - .30, px + .30, y + .09, y + .15, 2.90, 2.98, pole)
    line = lambda t: (x - 3.4 + 6.9 * t, y + .12, 2.93 - .26 * math.sin(math.pi * t))
    g.tube([line(t / 20) for t in range(21)], .010, flat('#e8e4d8', .8), 4)
    g.build()
    # the washing: long johns, a striped shirt, one sock, a tablecloth with a stain that has been discussed
    def hang(t0, t1, drop, mat, name, waist=0.):
        w = G('wash ' + name)
        w.sheet(lambda u, v: (line(t0 + (t1 - t0) * u)[0] + waist * v * (u - .5), y + .12 - .05 * math.sin(u * 9 + v * 2.2) * v, line(t0 + (t1 - t0) * u)[2] - drop * v), 16, 12, mat)
        w.build()
    hang(.05, .19, .95, cloth('#f2ead8', '#c84a4a', .16), 'cloth')
    hang(.23, .33, .62, cloth('#dfe8f4', '#5a78b8', .09), 'shirt', .06)
    hang(.35, .375, .34, cloth('#e8b84a'), 'sock')
    hang(.77, .81, .92, cloth('#f0dcd8'), 'leg1'), hang(.825, .865, .92, cloth('#f0dcd8'), 'leg2')
    hang(.768, .867, .22, cloth('#e6cfcb'), 'seat')
    hang(.90, .97, .50, cloth('#8ac0a8', '#f2f0e0', .08), 'towel')
    pg = G('pegs')
    for t in (.05, .12, .19, .23, .33, .355, .77, .865, .90, .97):
        p = line(t)
        pg.box(p[0] - .018, p[0] + .018, p[1] - .03, p[1] + .03, p[2] - .06, p[2] + .05, wood('#c89a60'))
    pg.build()
    # the dog on the wall, his bowl, his opinion of guests
    person('biscuit', x + X(18), y + .10, 1.19, 'sit', 0, flip=(i == 0), glow=.35)
    b = G('bowl')
    b.lathe([(.16, 0), (.19, .10), (.17, .10), (.13, .03), (0, .03)], x + X(46), y + .12, 1.19, flat('#c8483c', .4), 18)
    b.build()


def shade_(c, k):
    c = c.lstrip('#')
    v = [int(c[i:i + 2], 16) for i in (0, 2, 4)]
    return '#%02x%02x%02x' % tuple(max(0, min(255, round(q * (1 + k)))) for q in v)


THINGS = dict(
    tram=dict(fn=tram, room='up_incline', u=480, y=214, cell=(-156, 156, -118, 36)),
    garden_wall=dict(fn=garden_wall, room='up_incline', u=480, y=214, cell=(-124, 124, -92, 8), frames=2))
