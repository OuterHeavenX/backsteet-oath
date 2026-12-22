"""THE PIKE SISTERS, LEGIT. MOSTLY. Their fish stand on the canal in the late gold of the afternoon: Lou does the talking, Mae carries the
catch, and the board says ALL OF IT PAID FOR. The word ALL is fresh paint over an older MOST.
Light: low gold from the left, teal from the water behind.
For who looks twice: the boat on the canal is called MOSTLY; one fish is a cousin; the cat puts down its own money."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from cards.gus_chowder import BEBAS, MARK, SLAB, _words, rad
from district import canal_market
from kit import art2d
from kit import street as st
from kit import water as wt
from kit.arch import R
from kit.life import bird
from scn import geo, rig
from scn.all import *

DISTRICT, WIDTH, FOOT = 'canal_market', 150., 214.
VIEW = (0., 150., 130., 223.75)
LAYERS = canal_market.pick('sky', 'far', 'mid2')
LOOK = dict(canal_market.LOOK, exposure=.86, white=5., contrast=1.14, sat=1.2, light_tint='#ffd694', shadow_tint='#06607c', tint=.12)
WL = 171.
A, B, DF, DB = 5., 101., -1.62, -.80                                                # the stand: left and right end, front and back of the ice
Z0, Z1 = .82, 1.16


def light(K):
    rig.sky('#5aa8d0', '#c4e0dc', '#4f9490', 1.05)
    rig.sun((1.15, 1.0, -.66), 9.5, '#ffe0b0', 1.4)
    geo.light('AREA', (X(56), .5, 1.2), 26, '#7fe0d4', 3.0, (rad(-120), 0, 0), .8)                    # the canal throws its light up under the awning
    geo.light('AREA', (X(60), -5.5, 2.4), 62, '#ffe4bc', 3.6, (rad(72), 0, 0), 1.6)


@art2d.cached
def _paid(v=5):
    """MOST OF IT PAID FOR; MOST is struck out in red and ALL written over it"""
    im = Image.new('RGBA', (1200, 210), '#efe4c4')
    d = ImageDraw.Draw(im)
    r = random.Random(2)
    for _ in range(74):
        y = r.uniform(0, 210)
        d.line((0, y, 1200, y + r.uniform(-6, 6)), fill=(222, 206, 168), width=1)
    d.text((40, 74), 'MOST', font=art2d.font(SLAB, 100), fill='#55798a')
    d.text((412, 78), 'OF IT PAID FOR', font=art2d.font(SLAB, 90), fill='#1c3f58')
    red = '#d02a20'
    d.line([(26, 154), (120, 143), (230, 148), (378, 132)], fill=red, width=17, joint='curve')      # one stroke of a broad brush, through all four letters
    for x, y in ((26, 154), (378, 132)):
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=red)
    g = art2d.font(MARK, 122)
    d.text((104, -36), 'ALL', font=g, fill=red)
    for x, y, h in ((120, 146, 30), (344, 134, 24)):                               # it was still wet when it was hung up
        d.line((x, y, x, y + h), fill=red, width=7)
        d.ellipse((x - 5, y + h - 5, x + 5, y + h + 5), fill=red)
    return im


def words(rows, u, z, w, h, d, bg, fgs, font, px=700, name='words card sharp', rot=0., **k):
    return card(_words(tuple(rows), px, int(px * h / w), bg, tuple(fgs), font, **k), X(u), z, w, h, y=d, name=name, rot=rot)


def tag(g, u, d, z, t, bg='#fff6da', c='#1c1a22', w=.30):
    g.rod((X(u), d + .02, z - .14), (X(u), d + .02, z + .05), .007, wood('#c8a068'), 4)
    words([t], u, z + .09, w, .165, d, bg, [c], MARK, px=260, pad=.04, name='tag card sharp', rot=.04 if int(u) % 2 else -.03)


def canal(K):
    wt.surface(K, -40, 190, WL, 214, 'canal', z=-.8, spark=.7, refl=.5, wave=.5, live=False, c='#23a098', deep='#06505c')
    wt.far_bank(K, -30, 180, WL, k=.30, top=(92, 118), shops=('NET & TWINE', 'TEA ROOM', 'KITES'), sofa=False, water=.2, boats=.4, trees=.6, lit=.1)
    wt.fishing_boat(K, 133.5, 188, 'MOSTLY', '#b83a2a', '#f0c050', k=.52, flip=True, nets=True)
    wt.flotsam(K, 0, 150, 172, 194, 8)
    g = G('deck')
    g.box(X(-30), X(180), D(260), .72, -.3, -.02, wood('#c0a078', .4, .7, .5))
    wt.coping(K, -20, 170, 205, 214, '#c4b498')
    g.build()
    wt.railing(K, 98, 180, 210)


def awning(K):
    n, x0, x1, yb, yf, zb, zf = 13, X(A - 3), X(B + 3), -.25, DF - .22, 3.32, 2.98
    g, c = G('awning'), (cloth('#1f7f86'), cloth('#f4ead2'))
    w = (x1 - x0) / n
    for i in range(n):
        a, b, m = x0 + i * w, x0 + (i + 1) * w, c[i % 2]
        g.sheet(lambda u, v, a=a: (a + u * w, yb + (yf - yb) * v, zb + (zf - zb) * v - .05 * math.sin(math.pi * v)), 2, 8, m)
        g.slab([(a, zf)] + [(a + w * (.5 - .5 * math.cos(math.pi * t / 8)), zf - .13 - .07 * math.sin(math.pi * t / 8)) for t in range(9)] + [(b, zf)], yf - .012, yf, m)
    st_ = paint('#e8e0c8', .4, .4, .4)
    for u in (A - 1.5, B + 1.5):
        g.box(X(u) - .045, X(u) + .045, DF - .1, DF - .01, 0, 3.0, st_)
        g.box(X(u) - .04, X(u) + .04, -.32, -.24, 0, 3.3, st_)
    g.build()
    b = G('fascia')
    zc, d = Z(140.3, yf), yf + .10
    b.box(X(A + 6), X(B - 6), d, d + .05, zc - .30, zc + .30, paint('#1d4a60', .4, .3, .3))
    b.box(X(A + 5), X(B - 5), d + .012, d + .06, zc - .335, zc + .335, paint('#f0c050', .4, .2, .2))
    b.build()
    text('PIKE SISTERS', X(53), zc + .075, .33, flat('#fff0c8', .5), SLAB, y=d - .012, ext=.012, bev=0., width=2.55, name='text sharp')
    text('FRESH FISH', X(53), zc - .20, .165, flat('#ffc84a', .5), BEBAS, y=d - .012, ext=.008, bev=0., width=1.1, name='text sharp')
    f = G('fascia fish')
    for sd in (-1, 1):                                                             # two pikes, nose to nose with the name
        x = X(53) + sd * 1.02
        f.slab([(x + p * .30, zc - .20 + q * .30) for p, q in ((-.9, 0), (-.45, -.17), (.35, -.15), (.62, -.04), (.95, -.24), (.85, 0), (.95, .24), (.62, .04), (.35, .15), (-.45, .17))], d - .012, d - .004, flat('#8fd0c8', .5))
        f.ball(x - .17, d - .016, zc - .185, .016, flat('#10202a'), 6)
    f.build()


def slab(K):
    g, x0, x1 = G('stand'), X(A), X(B)
    pl = [paint(c, .5, .5, .5, under='#7a5a3a') for c in ('#2f8a8c', '#2a8084', '#348f8e')]
    n = 12
    for i in range(n):
        a = x0 + (x1 - x0) * i / n
        g.box(a + .004, a + (x1 - x0) / n - .004, DF + .02, DF + .05, .06, Z0 - .06, pl[i * 5 % 3])
    st_ = metal('#b8c4c8', .3, .1, .3, .6)
    g.box(x0 - .03, x1 + .03, DF - .03, DF + .03, Z0 - .07, Z0 + .045, st_)
    for x in (x0, x1):
        g.poly([(x, DF, 0), (x, DB, 0), (x, DB, Z1 + .05), (x, DF, Z0 + .05)], st_)
    g.quad(x0, x1, 0, Z1, DB + .02, st_)
    g.build()
    i = G('ice noink')
    wt.ice(i, x0 + .02, x1 - .02, DF + .03, DB, Z0, 900, .040, Z1)
    i.build()
    at = lambda t: (DF + .03 + (DB - DF - .03) * t, Z0 + (Z1 - Z0) * t)
    r = random.Random(8)

    def row(u0, u1, t, n, L, cols, ang=0., fat=.24):
        f = G('fish')
        d, z = at(t)
        for k in range(n):
            u = u0 + (u1 - u0) * (k + .5) / n
            wt.fish_(f, X(u), d + r.uniform(-.01, .01), z + .02, L * r.uniform(.96, 1.04), ang + r.uniform(-.05, .05), cols[k % len(cols)], fat)
        f.build()
    sil, red, blu = ('#5f9cc0', '#4f8cb4', '#6aa8c4'), ('#e8583a', '#d84a30', '#ec6a44'), ('#2f6f9c', '#3a80a8')
    row(7, 41, .16, 5, .42, red, .95, .33)
    row(7, 41, .62, 5, .42, red, .95, .33)
    row(43, 74, .14, 2, .56, sil, 0., .27)
    row(43, 74, .42, 2, .56, sil[::-1], 0., .27)
    row(43, 74, .70, 2, .56, sil, 0., .27)
    row(76, 100, .20, 1, .80, ('#6f8f3a',), 0., .22)                               # the cousin
    row(76, 100, .72, 4, .34, blu, .95, .33)
    c = G('crabs')
    for k, u in enumerate((41.6, 75)):
        d, z = at(.35 + k * .2)
        wt.crab(c, X(u), d, z + .05, .10)
    for k in range(9):                                                             # lemons and green between the kinds
        u, t = (41.6, 75)[k % 2] + r.uniform(-.6, .6), r.uniform(.5, .82)
        d, z = at(t)
        c.ball(X(u), d, z + .04, .042, flat('#f4cc34', .35), 9, ry=.034)
    d, z = at(.97)
    tag(c, 15, d, z + .10, '1.20')
    tag(c, 33, d, z + .10, '.95')
    tag(c, 58, d, z + .10, '2.10')
    tag(c, 88, at(.44)[0], at(.44)[1] + .09, 'COUSIN', '#ffe27a', '#c02a20', .40)
    c.build()
    b = G('board')
    b.box(X(24), X(92), DF - .05, DF + .01, .25, .69, wood('#a87848', .4, .5, .3))
    b.build()
    card(_paid(), X(58), .47, X(92) - X(24) - .06, .39, y=DF - .056, name='paid card sharp')


def sisters(K):
    g = G('duckboard')
    g.box(X(A), X(B), -.75, -.1, 0, .2, wood('#8a6a48'))
    g.build()
    person('lou', X(31), -.48, .21, 'victory', 0, glow=.30, k=1.06)
    x, d, k = X(71), -.50, 1.06
    person('mae', x, d, .06, 'carry', 0, glow=.30, k=k)
    f = G('catch')                                                                 # the day's best rides on her hand
    n0 = len(f.v)
    L = 1.32
    top, bel = flat('#e2704e', .25, .6), flat('#fbe2c4', .3, .5)
    z = .06 + 48.6 / 26.63 * k
    xs = [i / 20 for i in range(21)]
    prof = lambda t: .20 * math.sin(math.pi * min(1, t * .985 + .012) ** .55) ** .7
    bend = lambda t: -.10 * (2 * t - 1) ** 2
    up = [((.5 - t) * L, bend(t) + .10 + prof(t) * .95) for t in xs]
    mid = [((.5 - t) * L, bend(t) + .085) for t in xs]
    lo = [((.5 - t) * L, bend(t) + .10 - prof(t) * .75) for t in xs]
    f.slab(mid[::-1] and [*mid[::-1], *up], -.06, .02, top)
    f.slab([*lo[::-1], *mid], -.06, .02, bel)
    e = -.5 * L
    f.slab([(e + .07, bend(1) + .06), (e - .17, bend(1) - .13), (e - .10, bend(1) + .09), (e - .17, bend(1) + .30), (e + .07, bend(1) + .14)], -.05, .01, top)
    fin = flat('#b8402e', .4)
    f.slab([(-.20, .16), (.24, .22), (.20, .40), (.10, .34), (.04, .39), (-.05, .32), (-.11, .35)], -.045, -.01, fin)     # spiny back
    f.slab([(-.24, -.02), (-.10, -.05), (-.16, -.16), (-.28, -.12)], -.045, -.01, fin)
    f.slab([(.20, .07), (.02, .13), (-.02, .02), (.10, .0)], -.075, -.06, fin)
    for i in range(16):                                                            # scales
        a, b = -.36 + .09 * (i % 7), .13 + .045 * (i // 7)
        f.tube([(a + .02 * math.cos(q), -.064, b + .02 * math.sin(q)) for q in (1.9, 2.6, 3.4, 4.2)], .004, fin, 4)
    f.ball(.5 * L - .13, -.062, .115, .030, flat('#fff6da', .2), 10)
    f.ball(.5 * L - .125, -.088, .115, .015, flat('#101418', .2), 8)
    f.tube([(.5 * L - .01, -.065, .055), (.5 * L - .07, -.066, .06), (.5 * L - .11, -.066, .045)], .006, flat('#20303a'), 5)
    f.tube([(.5 * L - .215 + .02 * math.cos(a), -.064, .10 + .075 * math.sin(a)) for a in [(-1.3 + i * .37) for i in range(8)]], .006, flat('#8a2a1c'), 5)
    f.shift(x + 5.5 / 28, d + .10, z, n0)
    f.build()
    s = G('scale')
    wt.scale_(s, X(14.5), -1.0, 2.98)
    s.build()


def cat_(K):
    """it has brought its own money"""
    x, d = X(12.5), -2.42
    b = G('cat crate')
    for i, c in enumerate(('#d8a048', '#6a9ab0', '#c8604a')):
        wt.fish_box(b, x + (0, .03, -.02)[i], d, .28 * i, .60, .42, .27, c, False)
    b.box(x - .32, x + .30, d - .01, d + .43, .83, .855, wood('#b89060'))
    b.build()
    c = G('cat')
    st.cat(c, 0, 0, 0, '#2c2a38')
    k, x0 = 1.45, X(0)
    c.v[:] = [(x - .08 + (a - x0) * k, d + .24 + b_ * k, .855 + e * k) for a, b_, e in c.v]
    c.build()
    m = G('coins')
    for i, (dx, y) in enumerate(((.14, .08), (.24, .14), (.20, .05), (.12, .16))):
        m.lathe([(0, 0), (.055, 0), (.055, .018), (0, .018)], x + dx, d + y, .856, paint('#f0c040', .25, 0., 0., metal=.3), 16)
    m.build()


def queue(K):
    person('townd', X(117), -2.6, 0., 'talk', 1, flip=True, glow=.26, dress=2, k=1.04)
    person('townb', X(141), -2.2, 0., 'look_up', 0, flip=True, glow=.26, dress=3, k=1.04)


def build(K):
    canal(K)
    awning(K)
    slab(K)
    sisters(K)
    cat_(K)
    queue(K)
    bird(K, 'gull', 143, SY(1.02, D(210)), pose='look', d=D(210), k=.8, face=-1)
