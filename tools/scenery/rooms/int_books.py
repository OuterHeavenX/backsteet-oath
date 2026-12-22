"""Hollis Books: a canyon of books.

The picture: towers of shelves climb out of the picture on both sides, each standing a step further back than the one before; books over the
window, books over the passage, books over the map. Into this brown and green gorge falls one beam of daylight, full of dust, and it falls on a
framed notice: THE MILL CLOSED. WE DID NOT.
The light: the late sun of the canal through a tall window; everywhere else small lamps with green glass.

Small stories
* The notice, and under it the mill clock from the day the looms stopped. In here it still goes, on mill time.
* The passage at the back: shelf behind shelf until one lamp far away. POETRY (KEEP WALKING).
* The gap behind the till where Mr. Hollis keeps his courage: a tin helmet, a whistle, BRAVERY, VOL. 2 (somebody has borrowed volume 1),
  a packed suitcase and a postcard from his sister at Pier Square. escort_on: he has gone at last, suitcase and all. escort_done: their photograph.
* The clippings about the fish hall fire by the till.
* The MISSING poster of Eli, and the book put aside for him on the sill (KEPT FOR ELI). eli_gone_a: HE CAME!"""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from kit import art2d
from kit import inside as ins
from kit import shopfit as sf
from kit.arch import *
from scn import geo
from scn.all import *

FOOT = 196.
PREVIEW = ['nico', 'tess', 'dogs_brawler', 'townb', 'grays_heavy']
LOOK = dict(ins.LOOKS['warm'], exposure=1.24, shadow_tint='#1c3040', light_tint='#ffcc84', tint=.12, bloom=.55)
META = dict(rim=dict(color='#ffdca4', dir=[-.4, .8], strength=.42), cast_shadow=dict(dir=[.30, .30], alpha=.16),
            grade=dict(lift='#080c10', gain='#fffaf0', saturation=1.02, contrast=1.02, vignette=.22))
LIGHTMAP = dict(level=.88, floor=.62, tint=(1.02, 1., .95))
STATES = dict(
    eli_gone_a=dict(region=(262, 298, 118, 152), requires='boss_rook'),
    escort_on=dict(region=(362, 414, 116, 178), requires='quest:escort=active'),
    escort_done=dict(region=(362, 414, 116, 178), requires='quest:escort=done'),
)

MARK, BEBAS, SLAB, RYE, PAC = 'PermanentMarker-Regular.ttf', 'BebasNeue-Regular.ttf', 'AlfaSlabOne-Regular.ttf', 'Rye-Regular.ttf', 'Pacifico-Regular.ttf'
OAK, INK, GREEN = '#6e4628', '#241a14', '#2f7a52'
BOOKS = ('#8a3a2c', '#b8783a', '#c8a860', '#3f5a44', '#5a7a5a', '#2f4a5a', '#6a3a2a', '#d8c8a0', '#7a5a34', '#a85a34', '#4a3a30', '#8a8a5a', '#5a2a34', '#c89048')
TOP = 9.6                                                            # where the towers leave the picture


def light(K):
    ins.light(K, 'warm', floor=1.15, wall=.7, high=1.0, pools=[(60, .7), (224, .5), (390, .45), (590, .7)])


class own:
    """a part with its own dice, so that a story state cannot shift what is built after it"""
    def __init__(s, K, seed):
        s.K, s.seed = K, seed

    def __enter__(s):
        s.old, s.K.rng = s.K.rng, random.Random(s.seed)
        return s.K.rng

    def __exit__(s, *a):
        s.K.rng = s.old


def gilt():
    return flat('#d8a850', .32, .5, .55)


def put(path, u, y, w, h, out=.03, rot=0., glow=.12, name='card sharp', **k):
    """hangs a picture `out` metres in front of the wall"""
    return geo.card(path, X(u), Z(y, -out), w, h, y=-out, rot=rot, glow=glow, name=name, **k)


# ================================================================================================= pictures
@art2d.cached
def paper_png(lines, bg='#f4ecd8', w=200, h=150, border=None):
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    for t, f, s, y, c in lines:
        q = art2d.fit(d, t, f, w * .90, s)
        b = d.textbbox((0, 0), t, font=q)
        d.text(((w - b[2] - b[0]) / 2, y), t, font=q, fill=c)
    if border:
        d.rectangle((3, 3, w - 4, h - 4), outline=border, width=4)
    return im


@art2d.cached
def notice_png(w=760, h=270):
    im = Image.new('RGBA', (w, h), '#183a2e')
    d = ImageDraw.Draw(im)
    d.rectangle((12, 12, w - 13, h - 13), outline='#d8a850', width=5)
    for t, y, s in (('THE MILL CLOSED.', 88, 104), ('WE DID NOT.', 186, 104)):
        d.text((w / 2, y), t, font=art2d.fit(d, t, SLAB, w * .86, s), fill='#ffdc8c', anchor='mm')
    return im


@art2d.cached
def clip_png(head, seed, pic=True, w=150, h=200):
    r = random.Random(seed)
    im = Image.new('RGBA', (w, h), '#e4d8b4')
    d = ImageDraw.Draw(im)
    ls = head.split('|')
    for i, t in enumerate(ls):
        d.text((w / 2, 22 + i * 32), t, font=art2d.fit(d, t, SLAB, w * .92, 34), fill='#1c1414', anchor='mm')
    y = 22 + len(ls) * 32
    if pic:
        d.rectangle((10, y, w - 11, y + 62), fill='#4a4038')
        for k in range(6):
            d.polygon([(14 + k * 20, y + 60), (26 + k * 20, y + 10 + r.randrange(22)), (38 + k * 20, y + 60)], fill='#d0c098' if k % 2 else '#9a8a70')
        y += 72
    while y < h - 10:
        d.line((10, y, w - 10 - r.randrange(30), y), fill='#8a7e68', width=4)
        y += 11
    return im


@art2d.cached
def pier_card_png(w=200, h=130):
    """from his sister: her window over the fish hall, a basket on a rope"""
    im = Image.new('RGBA', (w, h), '#f4ecd8')
    d = ImageDraw.Draw(im)
    d.rectangle((8, 8, w - 9, h - 9), fill='#8ac8d0')
    d.rectangle((8, 88, w - 9, h - 9), fill='#3a8a98')
    d.rectangle((96, 30, 160, 96), fill='#b8664c')
    d.polygon([(90, 32), (128, 12), (166, 32)], fill='#6a3a34')
    d.rectangle((116, 44, 140, 66), fill='#ffe0a0')
    d.line((128, 66, 128, 88), fill='#3a2a20', width=3)
    d.rectangle((120, 86, 136, 98), fill='#d8a860')
    d.text((50, 36), 'COME', font=art2d.font(PAC, 30), fill='#a8302a', anchor='mm')
    d.text((50, 66), 'SOON', font=art2d.font(PAC, 30), fill='#a8302a', anchor='mm')
    return im


@art2d.cached
def siblings_png(w=220, h=180):
    """Mr. Hollis and his sister, both laughing, with the basket between them"""
    im = Image.new('RGBA', (w, h), '#a8ccd0')
    d = ImageDraw.Draw(im)
    d.rectangle((0, 116, w, h), fill='#c8a070')
    d.rectangle((0, 100, w, 118), fill='#4a8a98')
    for x, coat, hair, k in ((72, '#4a5a44', '#d8d4cc', 0), (148, '#a84a5a', '#e4e0d8', 1)):
        d.pieslice((x - 40, 96, x + 40, 220), 180, 360, fill=coat)
        d.ellipse((x - 27, 38, x + 27, 98), fill='#f0c8a0')
        d.pieslice((x - 31, 30, x + 31, 86), 180, 360, fill=hair)
        if k:
            d.ellipse((x - 14, 18, x + 14, 44), fill=hair)
        for e in (-11, 11):
            d.ellipse((x + e - 9, 62, x + e + 9, 80), outline='#3a2a24', width=3)
        d.chord((x - 11, 78, x + 11, 94), 0, 180, fill='#8a2a24')
    d.rectangle((94, 130, 128, 156), fill='#d8a860')
    d.arc((96, 108, 126, 150), 180, 360, fill='#8a5a2c', width=5)
    return im


# ================================================================================================= the towers
def plaque(g, t, x, z, w, h, d, bg='#1f4636', fg='#f4d890'):
    g.box(x - w / 2 - .02, x + w / 2 + .02, d - .016, d, z - h / 2 - .02, z + h / 2 + .02, gilt())
    geo.card(art2d.label(t, bg, fg, BEBAS, 300, max(40, int(300 * h / w)), False), x, z, w, h, y=d - .022, glow=.22, name='card sharp')


def tower(K, u0, u1, y, labels=(), lo=0., top=TOP, frieze=2.95, base=.66, step=.385, tone=0., holes=(), power=30, dim=0.):
    """bookcase from the floor (or from lo) out of the picture, front foot at line y. The frieze with the names of the bays is at `frieze` metres.
    holes = [(bay, z0, z1)] stay empty for other things. Returns the depth of its front and [(x0, x1)] of the bays"""
    r, d, dp = K.rng, D(y), .36
    g, x0, x1 = G('tower'), X(u0), X(u1)
    c = shade(OAK, tone)
    wd, wd2, dk = wood(c, rough=.45, along='z'), wood(shade(c, .08), rough=.45), flat(shade(c, -.62), .9)
    n = max(1, round((x1 - x0) / 1.22))
    W = (x1 - x0) / n
    g.box(x0, x1, d + dp - .02, d + dp, lo, top, dk)
    zs, z = [], lo
    if lo < .5:
        g.box(x0 - .02, x1 + .02, d - .06, d + dp, 0, .10, wd)
        g.box(x0, x1, d + .02, d + dp - .02, .10, base - .04, dk)
        g.box(x0 - .03, x1 + .03, d - .07, d + dp, base - .045, base, wd2)
        z = base
    if frieze:
        k = round((frieze - z) / step)
        zs += [(z + (frieze - z) * i / k, (frieze - z) / k) for i in range(k)]
        g.box(x0 - .02, x1 + .02, d - .03, d + dp, frieze, frieze + .27, wd)
        g.box(x0 - .07, x1 + .07, d - .10, d + dp, frieze + .27, frieze + .33, wd2)
        g.box(x0 - .04, x1 + .04, d - .055, d, frieze - .03, frieze + .015, wd2)
        z = frieze + .33
    k = max(1, round((top - z) / (step * 1.08)))
    zs += [(z + (top - z) * i / k, (top - z) / k) for i in range(k)]
    bays = []
    for i in range(n + 1):
        a = x0 + W * i
        g.box(max(x0 - .01, a - .04), min(x1 + .01, a + .04), d - .015, d + dp - .02, lo, top, wd)
    for i in range(n):
        a, b = x0 + W * i + .04, x0 + W * (i + 1) - .04
        bays.append((a, b))
        if lo < .5:
            for q in range(2):
                p, e = a + (b - a) * q / 2 + .01, a + (b - a) * (q + 1) / 2 - .01
                g.box(p, e, d - .012, d + .02, .12, base - .06, wd2)
                g.box(p + .07, e - .07, d - .022, d - .012, .19, base - .13, wd)
                g.ball(e - .04 if q == 0 else p + .04, d - .035, base * .55, .018, gilt(), 7)
        if frieze and labels:
            plaque(g, labels[i % len(labels)], (a + b) / 2, frieze + .135, min(1.02, W * .86), .20, d - .032)
        for j, (z, H) in enumerate(zs):
            if any(h[0] == i and z + H > h[1] + .02 and z < h[2] - .02 for h in holes):
                continue
            g.box(a, b, d + .005, d + dp - .02, z - .026, z, wd2)
            sf._books(g, a + .004, b - .004, z, d + .035, H - .035, dp - .07, cols=BOOKS, full=.94 if (i * 3 + j) % 5 else .78)
    g.build()
    if power:
        zf = (frieze or lo) + .1
        geo.light('AREA', ((x0 + x1) / 2, d - 1.35, zf + .6), power * (x1 - x0) / 2.4, '#ffd8a0', x1 - x0, (math.radians(30), 0, 0), .25)
    return d, bays


def shell(K):
    r = ins.Room(K, wall=ins.paper('#5c7050', '#526648', 'damask'), upper=wood('#4a3020', rough=.6), dado='panel', dado_c='#5a3a24', dado_y=158, trim='#4a2e1c', rail='wood', rail_y=4, post='post')
    r.window(224, 20, 92, 94, 'canal_day', style='arch', cols=4, rows=4, sill=None, frame='#5a4028', beam=2.2, power=1.7, name='day')
    s = r.opening(484, 542, 112, None, 'bare', depth=2.9, wall='#4a3826', frame='#4a2e1c')
    r.done()
    ins.floor(K, ins.carpet('#55432e', '#665234', kind='diamond', worn=.55, size=.8), border=None, wear=.10, wear_c='#d8c09a')
    ins.doormat(K)
    return s


# ================================================================================================= x 0..150: the left wall of the canyon
def left(K):
    with own(K, 21):
        d, b = tower(K, -8, 98, 213, ('CRIME', 'THE SEA', 'LOVE, USED'), holes=((1, 1.4, 2.2),))
    with own(K, 22):
        d, b = tower(K, 98, 150, 205, ('GHOSTS', 'ALLEGED'), tone=-.08, holes=((0, 2.15, 2.6),))
    a = sum(b[0]) / 2                                             # nobody has ever seen all of it
    g = G('gap')
    g.box(b[0][0], b[0][1], d, d + .33, 2.12, 2.15, wood(shade(OAK, -.02)))
    g.build()
    with grab() as o:
        g = G('eyes noink')
        for q in (-.10, .10):
            g.ball(a + q, d + .24, 2.34, .052, emit('#d8f07a', 3., 2.2), 12, rz=.064)
            g.ball(a + q + .012, d + .19, 2.335, .024, flat('#141014'), 8, rz=.045)
        g.build()
    K.flicker('eyes', (100, 122, 134, 152), o, 'buzz', every=[3, 8])
    sf.rolling_ladder(K, 62, 219, 3.02, D(213) - .16, rail=(-6, 98))


def niche_left(K):
    """a shelf of the sea that has no books: a ship"""
    d = D(213)
    sf.model_ship(K, 45, 1.44, y=212.2, w=.74, name='ship')


# ================================================================================================= x 150..296: the bay with the light
def bay(K):
    w = 2.86
    x, z = X(226), Z(137)
    g = G('notice')
    g.box(x - w / 2 - .09, x + w / 2 + .09, -.07, -.01, z - .60, z + .60, wood('#4a2a18', rough=.3))
    g.box(x - w / 2 - .02, x + w / 2 + .02, -.085, -.07, z - .53, z + .53, gilt())
    for s in (-.7, .7):                                           # two picture lamps
        g.tube([(x + s, -.05, z + .60), (x + s, -.12, z + .78), (x + s, -.34, z + .80)], .014, brass(), 7)
    g.tube([(x - .95, -.36, z + .78), (x + .95, -.36, z + .78)], .045, brass(), 10)
    g.build()
    put(notice_png(), 226, 137, w, 1.02, .092, glow=.35)
    geo.light('AREA', (x, -.42, z + .76), 26, '#ffdca0', 1.8, (math.radians(38), 0, 0), .06)
    K.glow(226, 137, 40, '#ffe0a0', .12)
    sf.reading_corner(K, 184, 222, c='#3f6a4a', lamp='#5aa878', name='reader')
    with own(K, 24):
        sf.magazines(K, 243, 288, None, 1.15, sign='10c EACH, 3 FOR 40c')
    # Eli, and the book that waits for him
    x, z = X(280), Z(146)
    g = G('kept')
    g.box(x - .42, x + .42, -.24, 0, z - .04, z, wood('#5a3a24'))
    if K.state != 'eli_gone_a':
        g.box(x - .28, x + .10, -.20, -.02, z, z + .09, flat('#2f5a7a', .6))
        g.box(x - .27, x + .11, -.19, -.03, z + .015, z + .075, flat('#f0e6cc', .8))
        g.box(x - .13, x - .08, -.206, -.015, z - .002, z + .094, flat('#c8302a', .6))
        g.build()
        geo.card(paper_png((('KEPT FOR', MARK, 40, 6, '#2a3a6a'), ('ELI', MARK, 60, 44, '#b02a24')), '#fff6d8', 150, 110), x + .24, z + .13, .34, .25, y=-.20, rot=-.05, glow=.25, name='card sharp')
        put(art2d.poster('missing'), 280, 129, .48, .66, .02, rot=-.03, fade=.05)
    else:
        g.build()
        geo.card(paper_png((('HE CAME!', MARK, 50, 8, '#1a5a2a'), ('- H.', MARK, 40, 60, '#1a2a5a')), '#fff6d8', 170, 110), x, z + .20, .60, .39, y=-.16, rot=.04, glow=.25, name='card sharp')


def camp(K):
    """an expedition is on its way to the top shelf. Nobody has heard from it since August"""
    d = D(207) - .05
    g, rope = G('camp'), flat('#d8c090', .9)
    x = X(424)
    pts = [(x + .05 * math.sin(k * 1.3), d - .06, 3.4 + k * .42) for k in range(18)]
    g.tube(pts, .020, rope, 6)
    for k in range(1, 18, 3):
        g.ring(pts[k][0], d - .05, pts[k][2], .035, .055, d - .07, d - .04, brass(), 12)
    b0, b1, z = X(407.5), X(441.5), 4.72                          # the tent, one shelf high
    g.box(b0, b1, d + .06, d + .36, z - .03, z, wood(OAK))
    c = X(415)
    tent = cloth('#e0782c')
    g.poly([(c - .24, d + .05, z), (c + .24, d + .05, z), (c, d + .08, z + .46)], tent)
    g.poly([(c - .08, d + .04, z), (c + .08, d + .04, z), (c, d + .06, z + .32)], flat('#6a3418'))
    g.poly([(c + .24, d + .05, z), (c + .42, d + .30, z), (c + .10, d + .30, z + .46), (c, d + .08, z + .46)], cloth('#b85a20'))
    for q, col in ((.62, '#3a6a9a'), (.76, '#c8402c')):           # two pairs of boots outside, drying
        g.box(X(415) + q, X(415) + q + .09, d + .04, d + .22, z, z + .06, flat(col, .6))
        g.box(X(415) + q, X(415) + q + .09, d + .13, d + .22, z, z + .17, flat(col, .6))
    g.build()
    with grab() as o:                                             # somebody is reading in there
        geo.light('POINT', (X(424), d - .02, z + .40), 7, '#ffc070', .08)
        g = G('tent light')
        g.poly([(c - .07, d + .03, z + .01), (c + .07, d + .03, z + .01), (c, d + .05, z + .30)], emit('#ffd890', 2., 1.6))
        g.build()
    K.flicker('tent', (404, 446, 40, 92), o, 'buzz', every=[5, 11])
    K.glow(415, SY(z + .2, d), 16, '#ffc070', .14, 'flame', link='tent')
    for u, y, t, c in ((430, 104, 'CAMP 1', '#c8402c'), (431, 62, 'CAMP 2', '#c8402c'), (430, 14, 'CAMP 3 (TEA)', '#2f7a9a')):
        g = G('flag')
        x, z = X(u), Z(y, d)
        g.tube([(x - .16, d - .10, z - .34), (x - .16, d - .10, z + .20)], .014, flat('#e8d8b0'), 6)
        g.build()
        w = .13 * len(t) * .72
        with grab() as o:
            geo.card(paper_png(((t, BEBAS, 60, 10, '#fff4dc'),), c, 44 * len(t), 80), x - .15 + w / 2, z + .07, w, .25, y=d - .11, rot=-.05, glow=.3, name='card sharp')
        if t != 'CAMP 2':
            K.sprite('flag' + t[5], 'sway', U(x - .15), SY(z + .10, d - .11), o, amp=3.0, speed=1.0 + .3 * int(t[5]))


def bridge(K):
    """a rope bridge over the gorge, from GHOSTS to TRAINS: two library ladders, forty yards of twine and nobody's permission"""
    d, d2, r = -1.95, -1.45, K.rng
    a, b = X(146), X(300)
    f = lambda t: Z(12, d) - .55 * 4 * t * (1 - t)
    g = G('bridge')
    rope, n = flat('#b8945c', .9), 22
    at = lambda t, dz=0.: (a + (b - a) * t, f(t) + dz)
    for y in (d, d2):
        g.tube([(at(k / 24)[0], y, at(k / 24)[1]) for k in range(25)], .026, rope, 6)
        g.tube([(at(k / 24)[0], y, at(k / 24, .80 - .10 * math.sin(math.pi * k / 24))[1]) for k in range(25)], .020, rope, 6)
        for k in range(1, 12):
            x, z = at(k / 12)
            g.tube([(x, y, z), (x + r.uniform(-.04, .04), y, z + .74)], .010, rope, 5)
    for k in range(n):
        if k == 14:                                               # one plank is a book
            x, z = at((k + .5) / n)
            g.box(x - .10, x + .10, d - .06, d2 + .02, z, z + .05, flat('#c8482c', .5))
            continue
        x, z = at((k + .5) / n)
        g.box(x - .095, x + .095, d - .08 + r.uniform(-.03, .03), d2 + .08, z, z + .035, wood(shade('#dca868', r.uniform(-.14, .10)), dark=.3, rough=.7))
    x, z = at(.30)                                                # somebody stopped in the middle, where the light is best
    for k, (c, w) in enumerate((('#3f6a5a', .24), ('#a8382c', .20), ('#e0b050', .22), ('#2f4a6a', .17))):
        g.box(x - w, x + w * .9, d + .06, d2 - .06, z + .04 + k * .085, z + .115 + k * .085, flat(c, .6))
    g.lathe([(.06, 0), (.075, .02), (.075, .13), (.06, .13), (.055, .03), (0, .03)], x + .02, d + .2, z + .38, flat('#f0e6d0', .3), 14)
    g.build()
    x, z = at(.60, .50)
    with grab() as o:
        geo.card(paper_png((('ONE READER', BEBAS, 60, 8, INK), ('AT A TIME', BEBAS, 60, 66, INK)), '#f0dca8', 260, 130, '#8a5a2c'), x, z, .82, .41, y=d - .03, rot=-.05, glow=.35, name='card sharp')
    K.sprite('onereader', 'sway', U(x), SY(z + .24, d), o, amp=2.4, speed=.8)
    geo.light('AREA', (X(224), -3.4, Z(26)), 95, '#ffe0b0', 4., (math.radians(84), 0, 0), .8)
    # the basket: orders go up, books come down
    with grab() as o:
        g = G('basket')
        dd, (x, z) = (d + d2) / 2 - .35, at(.80)
        zb = Z(72, dd)
        g.tube([(x, dd, zb + .42), (x, dd, z)], .014, rope, 6)
        for q in (-1, 1):
            g.tube([(x + q * .24, dd, zb + .05), (x, dd, zb + .44)], .012, rope, 5)
        g.lathe([(.18, -.22), (.26, .02), (.27, .05), (.24, .04), (0, -.10)], x, dd, zb, cloth('#c89450', '#8a5a2c', .03), 20)
        for k, c in enumerate(('#c8402c', '#3f7a5a', '#e0b050', '#2f5a8a')):
            q = x - .15 + k * .09
            g.box(q, q + .07, dd - .12, dd + .10, zb - .06, zb + .20 + .05 * (k % 2), flat(c, .6))
        g.build()
    K.sprite('basket', 'sway', U(x), SY(z, dd), o, amp=2.6, speed=.6)


# ================================================================================================= x 296..478: behind the counter
def middle(K):
    N = 1.44                                                     # the gap in the third bay, from here ..
    with own(K, 25):
        d, bays = tower(K, 296, 480, 207, ('TRAINS', 'MANUALS', 'COURAGE', 'COOKING', 'THE LAW'), frieze=3.05, holes=((2, 1.45, 3.04), (3, 4.75, 5.6)), power=36)
    g = G('gap')
    a, b = bays[2]
    g.box(a, b, d + .005, d + .34, N - .03, N, wood(shade(OAK, .1)))
    g.box(a, b, d + .30, d + .335, N, 3.05, flat('#4a7058', .8))
    # manuals: the whole second shelf, one series
    r = random.Random(3)
    p, q = bays[1]
    x = p + .02
    while x < q - .09:
        w = r.choice((.075, .085, .095))
        h = r.uniform(.27, .30)
        g.box(x, x + w - .006, d - .01, d + .05, 1.835, 1.835 + h, flat('#c8482c' if int(x * 37) % 4 else '#e8b04a', .5))
        g.box(x + .01, x + w - .016, d - .014, d - .01, 1.835 + h * .62, 1.835 + h * .80, flat('#f8ecd0'))
        x += w
    plaque(g, 'MANUALS  2ND SHELF', (p + q) / 2, 1.745, 1.04, .175, d - .03, '#8a2a20', '#ffe8b0')
    st = K.state
    zf = N
    # what gives a man courage
    g.lathe([(.17, 0), (.175, .015), (.13, .05), (.12, .12), (.07, .17), (0, .18)], a + .20, d + .14, zf, metal('#6a7a5a', .5, .3, .5), 20)      # the helmet
    for k, (t, c, h) in enumerate((('2', '#2f5a7a', .34), ('3', '#2f5a7a', .34), ('4', '#2f5a7a', .34))):
        g.box(a + .42 + k * .075, a + .488 + k * .075, d + .03, d + .24, zf, zf + h, flat(c, .5))
        g.box(a + .425 + k * .075, a + .483 + k * .075, d + .024, d + .03, zf + .22, zf + .27, gilt())
    if st in ('escort_on', 'escort_done'):
        pass
    else:                                                        # the suitcase, packed since spring
        g.box(b - .44, b - .02, d + .02, d + .22, zf + .01, zf + .31, paint('#a8683a', .5, .3, .3))
        for e in (b - .36, b - .12):
            g.box(e, e + .035, d + .012, d + .02, zf + .01, zf + .31, flat('#5a3420'))
        g.tube([(b - .30, d + .10, zf + .31), (b - .28, d + .10, zf + .36), (b - .18, d + .10, zf + .36), (b - .16, d + .10, zf + .31)], .014, flat('#3a2418'), 6)
    g.build()
    geo.card(paper_png((('VOL. 1 (BRAVERY)', BEBAS, 44, 6, '#8a2a20'), ('IS OUT', BEBAS, 44, 48, INK)), '#fff6d8', 170, 92), a + .36, zf + .56, .60, .32, y=d + .06, rot=.05, glow=.3, name='card sharp')
    if st == 'escort_on':
        geo.card(paper_png((('AT MY SISTER\'S', MARK, 40, 8, '#1a2a5a'), ('BACK BY TEA', MARK, 48, 50, '#a01a18'), ('(I HOPE)', MARK, 34, 104, '#1a2a5a')), '#fff6d8', 230, 160, '#c8302a'), b - .56, zf + 1.14, .98, .68, y=d - .03, rot=-.04, glow=.4, name='card sharp')
    elif st == 'escort_done':
        g = G('fruitcake')                                        # her regards
        c = b - .30
        g.lathe([(.20, 0), (.22, .02), (.21, .20), (.16, .25), (0, .25)], c, d + .14, zf, flat('#7a4426', .8), 20)
        for k in range(11):
            g.ball(c + .15 * math.cos(k * 2.4), d + .08 + .04 * math.sin(k * 2.4), zf + .23 + .012 * (k % 2), .030, flat(('#e8302a', '#6ac84a', '#ffd040')[k % 3], .3), 7)
        g.build()
        geo.card(paper_png((('FRUITCAKE', BEBAS, 44, 2, '#a01a18'), ('(ALSO A WEAPON)', BEBAS, 34, 44, '#a01a18')), '#fff6d8', 190, 84), b - .32, zf - .10, .56, .25, y=d - .03, rot=-.03, glow=.35, name='card sharp')
        g = G('frame')
        g.box(b - .66, b - .06, d + .25, d + .28, zf + .44, zf + .94, gilt())
        g.build()
        geo.card(siblings_png(), b - .36, zf + .69, .54, .44, y=d + .24, glow=.3, name='card sharp')
    if st != 'escort_on':
        geo.card(pier_card_png(), b - .36, zf + 1.18, .62, .40, y=d + .28, rot=.06, glow=.3, name='card sharp')
    # the clippings by the till, on the end of the next bay
    for k, (t, du, dz, rot) in enumerate((('FISH HALL|BURNS', .20, 0., .03), ('NO ONE|SAW IT', .58, .05, -.05), ('CASE|CLOSED?', .94, -.02, .04))):
        geo.card(clip_png(t, k, k == 0), bays[3][0] + du, 1.90 + dz, .40, .54, y=d - .03, rot=rot, glow=.2, name='card sharp')
    im = paper_png((('WE BUY STALLS', BEBAS, 34, 60, '#6a2434'), ('ANY PRICE', BEBAS, 30, 92, '#6a2434')), '#f6e4e0', 190, 124, '#b88a90')
    geo.card(im, bays[3][0] + .86, 1.46, .50, .33, y=d - .03, rot=-.07, glow=.25, name='card sharp')      # a visiting card without a name
    g = G('rose')
    x, z = bays[3][0] + .86, 1.55
    for q, k in ((0, .045), (-.03, .032), (.03, .032)):
        g.ball(x + q, d - .045, z + abs(q) * -.3, k, flat('#b8344a', .6), 9, ry=.015)
    g.tube([(x, d - .04, z - .03), (x + .05, d - .04, z - .09)], .007, flat('#4a7a3a'), 5)
    g.build()
    geo.light('AREA', ((a + b) / 2, d - .1, 2.55), 9, '#ffe0a8', .7, (math.radians(-10), 0, 0), .1)
    K.glow(U((a + b) / 2), 150, 22, '#ffdca0', .12)


# ================================================================================================= x 478..548: the passage
def passage(K, s):
    x0, x1 = X(484), X(542)
    B = 2.9
    g = G('gorge')
    r = K.rng
    wd = wood(shade(OAK, -.15), rough=.5, along='z')
    for d, u0, u1, tone in ((2.75, 484, 542, .0), (1.75, 484, 503, -.1), (1.0, 524, 542, -.1), (.35, 484, 494, -.2)):
        a, b = X(u0) - (.4 if u0 == 484 else 0), X(u1) + (.4 if u1 == 542 else 0)
        g.box(a, b, d + .24, d + .27, 0, 5, flat('#1c1410'))
        for e in (a, b):
            g.box(e - .035, e + .035, d - .01, d + .26, 0, 5, wd)
        z = .10
        while z < 4.4:
            g.box(a, b, d, d + .25, z - .025, z, wd)
            sf._books(g, a + .03, b - .03, z, d + .03, .33, .2, cols=BOOKS, full=.95)
            z += .37
    g.build()
    with grab() as o:                                            # the lamp at the far end
        q = G('far lamp')
        q.lathe([(.02, .22), (.05, .18), (.20, .02), (.21, 0), (.18, .01), (.04, .16)], X(514), 2.1, 2.42, paint(GREEN, .3, .1, .3), 22)
        q.ball(X(514), 2.1, 2.44, .06, emit('#ffe0a0', 9., 4.), 12)
        q.tube([(X(514), 2.1, 2.62), (X(514), 2.1, 5)], .010, iron(), 5)
        q.build()
        geo.light('POINT', (X(514), 1.95, 2.30), 46, '#ffd48a', .08)
    K.flicker('farlamp', (486, 540, 112, 200), o, 'buzz', every=[4, 9])
    K.glow(514, 124, 24, '#ffd890', .16, link='farlamp')
    # somebody has been reading on these steps for a long time
    g = G('stool')
    for k in range(3):
        g.box(X(508) - .0, X(508) + .52, .9 + k * .22, 1.12 + k * .22, 0, .22 + k * .2, wood('#8a5a34'))
    g.box(X(508) + .1, X(508) + .36, .92, 1.10, .22, .26, flat('#a8382c'))
    g.lathe([(.05, 0), (.06, .10), (.05, .10), (0, .02)], X(508) + .42, 1.2, .42, flat('#e8e0cc', .3), 12)
    g.build()
    g = G('passage sign')
    x, z = X(513), Z(119, -.12)
    g.box(x - .98, x + .98, -.14, -.10, z - .17, z + .17, paint('#1f4636', .4, .1, .3))
    g.build()
    geo.card(paper_png((('POETRY (KEEP WALKING)', BEBAS, 60, 8, '#f4d890'),), '#1f4636', 480, 76), x, z, 1.88, .30, y=-.146, glow=.3, name='card sharp')


# ================================================================================================= x 548..640: rare books, the catalogue, the town
def right(K):
    with own(K, 27):
        tower(K, 480, 548, 196 + 3.2, lo=Z(106) + .2, frieze=None, power=0)           # books over the passage
        tower(K, 548, 648, 203, lo=Z(80, D(203)), frieze=None, power=16)                                # books over the map
    g = G('lintel')
    d = D(203)
    g.box(X(548) - .04, X(648), d - .06, d + .36, Z(80, d) - .10, Z(80, d) - .02, wood('#4a2e1c'))
    for u in (550, 640):
        g.box(X(u) - .06, X(u) + .06, d, d + .30, 0, Z(80, d), wood('#5a3a24', along='z'))
    g.build()
    sf.old_map(K, 555, 623, 90, 134, pins=((.42, .40),))
    put(paper_png((('THE MILL', MARK, 44, 8, '#a8302a'), ('(HERE IT WAS)', MARK, 30, 56, '#a8302a')), '#fff6d8', 180, 96), 577, 127, .56, .29, .09, rot=-.04, glow=.25)
    sf.rare_books(K, 569, w=1.25, h=1.85, note='NO FIGHTING|NEAR THESE.')
    sf.card_index(K, 591, 634, name='mouse')
    sf.earth_globe(K, 606, y=205, z=1.25, r=.17)
    K.glow(569, 168, 22, '#ffe0b0', .12)


def lamps(K):
    for i, (u, y, d) in enumerate(((122, 104, -2.6), (330, 96, -2.4), (452, 104, -2.2), (586, 84, -2.0))):
        ins.pendant(K, u, y, d=d, style='enamel', c='#46a870', r=.36, power=70, glow='#ffdc9c', name='tired' if i == 2 else None)
    # the clock of the mill
    ins.clock(K, 165, 118, r=.36, style='station', time=(4, 25), label='MILL TIME')
    with grab() as o:                                             # its second hand
        g = G('second hand flat')
        x, y, z = X(165), -.19, Z(118)
        g.poly([(x - .010, y, z - .07), (x + .010, y, z - .07), (x + .005, y, z + .25), (x - .005, y, z + .25)], flat('#c8302a', .5))
        g.lathe([(0, -.004), (.026, -.004), (.026, .004), (0, .004)], x, y, z, flat('#c8302a', .5), 12, 'y')
        g.build()
    K.sprite('second', 'spin', 165, SY(Z(118), -.19), o, speed=6)
    with grab() as o:                                             # a moth that reads only by lamplight
        g = G('moth noink flat')
        x, y, z = X(338), -2.8, Z(100, -2.8)
        for q in (-1, 1):
            g.poly([(x, y, z), (x + q * .07, y, z + .05), (x + q * .06, y, z - .04)][::q], flat('#f4e6c0', .8))
        g.build()
    K.sprite('moth', 'drift', 338, 100, o, to=[-15, 5], period=5.5, bob=[3.0, .9, 25])


# ================================================================================================= nearer than everybody
def front(K):
    d = D(392)
    r = random.Random(8)
    with grab() as o:
        g = G('fg books')
        x, z = X(598), 0.
        for k in range(8):
            w, h, e = r.uniform(.42, .62), r.uniform(.10, .17), r.uniform(-.07, .07)
            c = BOOKS[(k * 5) % len(BOOKS)]
            g.box(x - w + e, x + w + e, d, d + .5, z, z + h, flat(c, .7))
            g.box(x - w + e + .04, x + w + e + .012, d + .03, d + .47, z + .02, z + h - .02, flat('#e8dcbc', .9))
            z += h
        g.lathe([(.12, 0), (.15, .02), (.15, .20), (.13, .20), (.12, .03), (0, .03)], x + .1, d + .25, z, flat('#3a6a5a', .3), 18)
        g.v[:] = [(x + (p[0] - x) * 1.35, d + (p[1] - d) * 1.35, p[2] * 1.35) for p in g.v]
        g.build()
    K.front('pile', [(598, 396)], o, parallax=1.2, soft=.4)
    with grab() as o:                                             # the green lamp over the door
        g = G('fg shade')
        g.lathe([(.05, .50), (.10, .44), (.50, .06), (.52, 0), (.47, .02), (.05, .40)], X(196), d, Z(12, d), paint(GREEN, .4, .1), 28)
        g.tube([(X(196), d, Z(12, d) + .5), (X(196), d, Z(12, d) + 3)], .02, flat('#1c1a22'), 6)
        g.build()
    K.front('shade', [(196, 12)], o, parallax=1.2, soft=.5)


def build(K):
    s = shell(K)
    with own(K, 5):
        left(K)
        niche_left(K)
    with own(K, 6):
        bay(K)
    with own(K, 26):
        bridge(K)
    with own(K, 7):
        middle(K)
        camp(K)
    with own(K, 8):
        passage(K, s)
    with own(K, 9):
        right(K)
        lamps(K)
        front(K)
    K.glow(224, 70, 60, '#f4f0d8', .14)
    K.add_ambient('dust_motes', 176, 150, w=110, h=150, rate=3.0)
    K.add_ambient('dust_motes', 430, 200, w=180, h=100, rate=.8)
