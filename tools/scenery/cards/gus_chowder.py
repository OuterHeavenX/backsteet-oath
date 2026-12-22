"""GUS PEREIRA, RETIRED. The counter of his brother's bait shop on a wet evening: a pot that is far too big, and behind him two rows of
identical jars, CHOWDER and BAIT. The board under them says ASK FIRST.
Light: lantern orange from the upper left, a grey-teal harbour in the rain behind the window, a switchman's red lantern in front of it.
For who looks twice: a cork float swims in one of the bowls; a gull waits outside; one jar of the upper row looks back."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from kit import art2d
from kit import inside as ins
from kit import skyport
from kit import water as wt
from kit.arch import R
from kit.life import bird
from scn import geo, rig
from scn.all import *

DISTRICT, WIDTH, FOOT = 'canal_market', 136., 214.
VIEW = (0., 136., 136., 221.)
LOOK = dict(ins.LOOKS['warm'], exposure=1.1, shadow_tint='#2c3f5c', light_tint='#ffc070', tint=.09, bloom=.42)
LAYERS = []
rad = math.radians
MARK, BEBAS, SLAB = 'PermanentMarker-Regular.ttf', 'BebasNeue-Regular.ttf', 'AlfaSlabOne-Regular.ttf'


@art2d.cached
def _words(rows, w, h, bg, fgs, name, border=None, strike=-1, pad=.06):
    """a plain sign: every row as large as it fits"""
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=5)
    H = h * (1 - 2 * pad) / len(rows)
    for i, t in enumerate(rows):
        s = int(H * 1.3)
        while s > 8:
            f = art2d.font(name, s)
            b = d.textbbox((0, 0), t, font=f)
            if b[2] - b[0] <= w * (1 - 2 * pad) - 8 and b[3] - b[1] <= H * .86:
                break
            s -= 1
        x, y = (w - b[2] - b[0]) / 2, h * pad + H * (i + .5) - (b[1] + b[3]) / 2
        d.text((x, y), t, font=f, fill=fgs[i % len(fgs)])
        if i == strike:
            d.line((x - 4, y + b[3] * .72, x + b[2] + 4, y + b[3] * .5), fill='#b02a28', width=9)
    return im


@art2d.cached
def _harbour(v=3):
    """rain over the harbour an hour after sunset: cranes, a moored cutter, lamps and what they do to the water"""
    W, H, r = 720, 760, random.Random(4)
    im = Image.new('RGB', (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = min(y / 430, 1)
        a, b = (74, 104, 116), (146, 172, 170)
        c = tuple(int(p + (q - p) * t) for p, q in zip(a, b)) if y < 430 else tuple(int(p * (1 - (y - 430) / 700)) for p in (86, 124, 128))
        d.line((0, y, W, y), fill=c)
    im = im.filter(ImageFilter.GaussianBlur(2))
    d = ImageDraw.Draw(im)
    for i in range(16):                                                            # far shore
        x = i * 50 + r.uniform(-10, 10)
        d.rectangle((x, 430 - r.uniform(26, 90), x + r.uniform(36, 60), 432), fill=(104, 134, 138))
    for x, k in ((90, 1.), (560, .8)):                                             # cranes in the haze
        c = (88, 116, 124)
        d.polygon([(x, 430), (x + 10, 430 - 210 * k), (x + 30, 430 - 210 * k), (x + 46, 430)], fill=c)
        d.line((x - 60 * k, 430 - 170 * k, x + 190 * k, 430 - 290 * k), fill=c, width=9)
        d.line((x + 190 * k, 430 - 290 * k, x + 190 * k, 430 - 170 * k), fill=c, width=3)
    d.polygon([(300, 500), (330, 556), (610, 556), (668, 484), (600, 506)], fill=(44, 66, 82))        # cutter
    d.rectangle((400, 444, 500, 508), fill=(196, 190, 168))
    for x in (412, 442, 472):
        d.rectangle((x, 456, x + 19, 478), fill=(255, 206, 120))
    d.line((372, 508, 372, 300), fill=(44, 60, 76), width=7)
    d.line((372, 318, 600, 500), fill=(44, 60, 76), width=2)
    d.line((372, 318, 306, 500), fill=(44, 60, 76), width=2)
    hot = Image.new('RGB', (W, H))
    e = ImageDraw.Draw(hot)
    for x, y, q, c in ((60, 404, 8, (255, 190, 90)), (186, 398, 8, (255, 200, 110)), (262, 408, 7, (255, 170, 80)), (372, 298, 8, (255, 90, 70)), (650, 392, 8, (255, 200, 110)),
                       (540, 402, 7, (140, 240, 190)), (452, 466, 24, (255, 180, 80)), (700, 408, 7, (255, 180, 90))):
        e.ellipse((x - q, y - q, x + q, y + q), fill=c)
        for k in range(18):                                                        # broken reflections
            yy = 566 + k * 11 if 300 < x < 640 else 446 + k * 13
            s = (3 + k * .7) * r.uniform(.6, 1.5)
            a = max(0, 1 - k / 18)
            e.rectangle((x - s + r.uniform(-4, 4), yy, x + s, yy + 4), fill=tuple(int(p * a * .8) for p in c))
    from PIL import ImageChops
    im = ImageChops.add(im, ImageChops.add(hot, hot.filter(ImageFilter.GaussianBlur(16))))
    rain = Image.new('RGBA', (W, H))
    e = ImageDraw.Draw(rain)
    for _ in range(330):
        x, y, L = r.uniform(-40, W), r.uniform(-40, H), r.uniform(24, 74)
        e.line((x, y, x - L * .22, y + L), fill=(226, 240, 240, r.randint(40, 110)), width=2)
    im = im.convert('RGBA')
    im.alpha_composite(rain)
    e = ImageDraw.Draw(im)
    for _ in range(90):                                                            # beads and runs on the pane
        x, y, q = r.uniform(0, W), r.uniform(0, H), r.uniform(3, 7)
        e.ellipse((x - q, y - q, x + q, y + q * 1.3), fill=(60, 90, 100))
        e.ellipse((x - q * .8, y - q * .7, x + q * .4, y + q * .5), fill=(232, 244, 240))
    return im


def light(K):
    rig.sky('#5a4a58', '#6a5050', '#3a2c30', .30)
    geo.light('AREA', (X(30), -2.6, 3.6), 210, '#ffb566', 1.5, (rad(28), rad(-12), 0), 1.0)          # the lamp over the counter, out of the picture
    geo.light('AREA', (X(70), -6.5, 2.6), 90, '#ffc890', 3.0, (rad(74), 0, 0), 1.4)                  # soft, from the room in front
    geo.light('AREA', (X(114), -.35, 1.9), 34, '#9ed4dc', 1.2, (rad(-70), 0, 0), 1.3)                # the wet evening comes in


def sign(rows, u, y, w, h, d, bg, fgs, font, name='words card sharp', px=900, **k):
    ex = {a: k.pop(a) for a in ('border', 'strike', 'pad') if a in k}
    return card(_words(tuple(rows), px, int(px * h / w), bg, tuple(fgs), font, **ex), X(u), Z(y, d), w, h, y=d, name=name, **k)


@art2d.cached
def _tag(t, c):
    """label of a jar: the word fills it, however long it is"""
    im = Image.new('RGBA', (400, 230), '#f6eed8')
    f = art2d.font(BEBAS, 200)
    b = f.getbbox(t)
    w = Image.new('RGBA', (b[2] - b[0], b[3] - b[1]))
    ImageDraw.Draw(w).text((-b[0], -b[1]), t, font=f, fill=c)
    im.alpha_composite(w.resize((min(366, int(w.width * 1.05)), 158), Image.LANCZOS), ((400 - min(366, int(w.width * 1.05))) // 2, 36))
    d = ImageDraw.Draw(im)
    for y in (12, 212):
        d.line((8, y, 392, y), fill=c, width=6)
    return im


def jar(g, u, z, d, kind, lid, peep=False):
    x, r = X(u), .172
    body = paint('#e6d3a4', .16, 0., .1, coat=.8)
    g.lathe([(.02, 0), (r * .94, 0), (r, .03), (r, .33), (r * .8, .39), (r * .76, .42)], x, d, z, body, 24)
    g.lathe([(r * .84, .40), (r * .86, .40), (r * .86, .475), (r * .8, .49), (0, .49)], x, d, z, lid, 20)
    rr = R()
    for _ in range(9):                                                             # potato, carrot, or something else
        a, q = rr.uniform(-1.1, 1.1), rr.uniform(.012, .022)
        zz = rr.choice([rr.uniform(.03, .07), rr.uniform(.30, .335)])
        g.ball(x + math.sin(a) * (r - .006), d - math.cos(a) * (r - .006), z + zz, q, flat(rr.choice(['#d8843a', '#f6ecd0', '#a89468', '#7f9a50']), .5), 7)
    if peep:                                                                       # it looks back
        for s in (-1, 1):
            g.ball(x + s * .045, d - r - .002, z + .345, .036, flat('#fffdf2', .3), 10)
            g.ball(x + s * .045 + .012, d - r - .034, z + .345, .015, flat('#1a1418', .3), 8)
    card(_tag(kind, '#9a2a20' if kind == 'BAIT' else '#1c3a5e'), x, z + .175, .35, .205, y=d - r - .012, name='tag card sharp')


def shelves(K):
    g, wd, lid = G('shelf'), wood('#8a5a34', .5, .6, .4), metal('#c8a050', .3, .15, .2, .7)
    for i, (y, kind) in enumerate(((153.4, 'CHOWDER'), (169.6, 'BAIT'))):
        z = Z(y, -.42)
        g.box(X(5), X(68), -.42, -.004, z - .055, z, wd)
        for u in (9, 64):
            g.box(X(u) - .025, X(u) + .025, -.32, -.004, z - .2, z - .055, iron())
        for k in range(5):
            jar(g, 13.4 + 11.6 * k, z + .002, -.225, kind, lid, peep=i == 0 and k == 3)
    g.build()
    b = G('ask')
    x, z = X(26), Z(178.6, -.05)
    b.slab([(x - .66, z - .18), (x + .64, z - .165), (x + .67, z + .17), (x - .65, z + .185)], -.05, -.01, wood('#d8b27a', .3, .7, .2))
    for s in (-1, 1):
        b.wire((x + s * .5, -.055, z + .15), (x + s * .46, -.3, Z(170.6, -.3)), .0, .008, manila())
    b.build()
    text('ASK FIRST', x, z, .245, flat('#a8241e', .6), MARK, y=-.054, ext=.003, bev=0., width=1.18, name='text sharp', rot=.012)


def manila():
    return wt.manila()


def pot(K):
    g, x, d, r = G('pot'), X(50), -1.02, .60
    st = metal('#a9b4bc', .28, .05, .35, .75)
    g.lathe([(0, .3), (r * .97, .3), (r, .34), (r, 1.18), (r * 1.045, 1.19), (r * 1.045, 1.225), (r * .98, 1.225), (r * .97, 1.10)], x, d, 0, st, 48)
    g.lathe([(r * 1.004, 1.02), (r * 1.012, 1.03), (r * 1.004, 1.04)], x, d, 0, st, 48)
    g.build()
    s = G('soup')
    s.lathe([(r * .975, 1.125), (r * .6, 1.14), (0, 1.15)], x, d, 0, paint('#ecd9a8', .25, 0., .05, coat=.6), 40)
    rr = R()
    for _ in range(26):
        a, q = rr.uniform(0, 6.28), r * .85 * math.sqrt(rr.uniform(.02, 1))
        s.ball(x + math.cos(a) * q, d + math.sin(a) * q, 1.145, rr.uniform(.02, .042), flat(rr.choice(['#d8843a', '#fbf2d8', '#c8b088', '#7f9a50']), .5), 8, rz=.02)
    s.build()
    h = G('handles')
    for sd in (-1, 1):
        h.tube([(x + sd * r, d - .1, 1.0), (x + sd * (r + .1), d - .14, 1.0), (x + sd * (r + .1), d - .14, .88), (x + sd * r, d - .1, .88)], .024, st, 8)
    h.build()
    for u, k, a in ((52, 1, .42), (60, 5, .32)):
        skyport.smoke(X(u), 1.2, 1.55, y=d + .16 - k * .01, light='#fff0d8', dark='#e0b890', lean=.22, a=a, seed=k, w=1.1)


def gus(K):
    x, d, z = X(80), -1.12, .40
    person('gus', x, d, z, 'talk', 0, flip=True, glow=.34, k=1.06)
    g = G('ladle')
    st = metal('#d4dade', .25, 0., .1, .7)
    hx, hz = x + HAND[0] / 28., z + HAND[1] / 26.63
    cx, cz = X(61), 1.50
    y = d - .02
    g.tube([(hx + .07, y, hz - .06), (hx, y, hz), (hx - .2, y, hz + .22), (cx + .16, y, cz + .16), (cx + .11, y, cz + .10)], .018, st, 8)
    g.lathe([(0, -.10), (.075, -.085), (.118, -.03), (.125, .035), (.112, .035), (.105, -.01)], cx, y - .02, cz + .03, st, 20)
    g.lathe([(.11, .02), (0, .035)], cx, y - .02, cz + .03, paint('#ecd9a8', .25, 0., 0., coat=.6), 16)
    g.lathe([(0, 0), (.028, .02), (.018, .06), (.006, .16)], cx - .10, y - .08, cz - .20, paint('#ecd9a8', .25, 0., 0., coat=.6), 10)
    g.build()


HAND = (-6.7, 20.9)                                                                # where the fist is, in units from the feet


def counter(K):
    g = G('counter')
    top, fr = wood('#9a6438', .5, .32, .35), paint('#2f6a68', .5, .5, .6, under='#8a6a48')
    g.box(X(-6), X(142), -2.05, -1.55, .87, .93, top)
    n = 15
    for i in range(n):
        a = X(-6) + (X(142) - X(-6)) * i / n
        g.box(a + .004, a + (X(142) - X(-6)) / n - .004, -1.98, -1.95, 0, .87, fr)
    g.build()
    sign(['PEREIRA BAIT & CHOWDER'], 62.5, 213.2, 2.3, .20, -1.995, (0, 0, 0, 0), ['#f0dcae'], SLAB, pad=.02, px=1100)
    b = G('bowls')
    cer, blue = paint('#f0e8d8', .2, 0., .1, coat=.6), flat('#2c62a0', .3)
    for i, u in enumerate((38, 49.5, 61, 72.5, 84)):
        x, d, r = X(u), -1.80 + (.02 if i % 2 else 0), .165
        b.lathe([(0, 0), (.07, 0), (.08, .02), (r * .86, .08), (r, .145), (r * .93, .145), (r * .82, .10)], x, d, .932, cer, 28)
        b.lathe([(r * .93, .105), (r * .955, .115), (r * .93, .118)], x, d, .932, blue, 28)
        b.lathe([(r * .94, .124), (0, .13)], x, d, .932, paint('#ecd9a8', .25, 0., 0., coat=.6), 20)
        rr = R()
        for _ in range(6):
            a, q = rr.uniform(0, 6.28), rr.uniform(.02, .11)
            b.ball(x + math.cos(a) * q, d + math.sin(a) * q, 1.062, .016, flat(rr.choice(['#d8843a', '#fbf2d8', '#7f9a50']), .5), 7)
        if i == 3:                                                                 # that one was meant for the other jar
            b.ball(x - .02, d - .02, 1.09, .048, flat('#d8302a', .25), 12)
            b.lathe([(.049, 0), (.045, .02), (0, .047)], x - .02, d - .02, 1.09, flat('#f8f4ea', .25), 12)
            b.rod((x - .02, d - .02, 1.12), (x + .005, d - .02, 1.21), .009, flat('#2a2024'), 6)
        elif i % 2 == 0:
            b.rod((x + .03, d, 1.07), (x + .17, d + .02, 1.20), .011, steel(), 6)
    b.build()
    c = G('crackers')                                                              # what belongs into it, and the bowls for tomorrow
    c.lathe([(0, 0), (.2, 0), (.2, .36), (.21, .365), (.21, .42), (.03, .45), (.03, .48), (0, .48)], X(13), -1.42, .8, paint('#c8402e', .3, .2, .3), 28)
    for i in range(6):
        c.lathe([(.07, 0), (.15, .08), (.175, .115), (.16, .115), (.1, .06)], X(28.5) + (.008 if i % 2 else -.006), -1.62, .87 + i * .042, cer, 24)
    c.build()
    sign(['OYSTER', 'CRACKERS', 'ONE EACH. GUS'], 13, SY(1.0, -1.64), .30, .24, -1.635, '#f4ead0', ['#22384e', '#22384e', '#a8241e'], BEBAS, px=420)


def lantern(K):
    """it stopped trains for thirty years; now it holds the menu"""
    g, u, d = G('lantern'), 116, -1.7
    x, z, blk = X(u), Z(181, d), paint('#a8281e', .35, .45, .4, under='#3a3036')
    g.lathe([(.15, 0), (.16, .02), (.16, .09), (.12, .11), (0, .11)], x, d, z, blk, 24)
    g.lathe([(.12, .33), (.135, .35), (.10, .42), (.06, .45), (.06, .49), (.085, .50), (.04, .54), (0, .54)], x, d, z, blk, 24)
    for a in range(6):
        c, s = math.cos(a * math.pi / 3 + .3), math.sin(a * math.pi / 3 + .3)
        g.rod((x + c * .135, d + s * .135, z + .09), (x + c * .125, d + s * .125, z + .35), .009, iron(), 6)
    for h in (.17, .26):
        g.tube([(x + math.cos(t * .4) * .137, d + math.sin(t * .4) * .137, z + h) for t in range(17)], .007, iron(), 6)
    g.tube([(x + math.cos(t) * .2, d, z + .36 + math.sin(t) * .30) for t in [math.pi * i / 14 for i in range(15)]], .011, iron(), 6)
    g.rod((x, d, z + .66), (x, d, z + 2.), .008, iron(), 6)
    g.build()
    q = G('glass noink')
    q.lathe([(.085, .11), (.112, .16), (.115, .25), (.09, .33)], x, d, z, emit('#ff3a22', 6, 2.6), 20)
    q.build()
    geo.light('POINT', (x, d - .22, z + .2), 20, '#ff4a2a', .1)
    sign(['CHOWDER 1.50', 'SECONDS .50', 'THIRDS: SHAME'], u, 190.8, .76, .50, d - .06, '#f4ead0', ['#a8241e', '#22384e', '#22384e'], BEBAS, rot=-.03, px=760, pad=.07)
    w = G('hook')
    for s in (-1, 1):
        w.wire((x + s * .15, d, z + .02), (x + s * .3, d - .07, z - .10), 0, .007, iron())
    w.build()


def window(K):
    x0, x1, z0, z1 = X(95), X(133), Z(187), Z(141)
    g, fr = G('window'), paint('#e4dcc4', .45, .5, .5, under='#8a6a50')
    for a, b, c, e in ((x0 - .11, x0, z0 - .06, z1 + .1), (x1, x1 + .11, z0 - .06, z1 + .1), (x0 - .11, x1 + .11, z1, z1 + .11)):
        g.box(a, b, -.05, .12, c, e, fr)
    g.box(x0 - .16, x1 + .16, -.17, .12, z0 - .07, z0, fr)
    xm, zm = x0 + (x1 - x0) * .5, (z0 + z1) / 2 + .1
    g.box(xm - .025, xm + .025, .01, .06, z0, z1, fr)
    g.box(x0, x1, .012, .058, zm - .022, zm + .022, fr)
    g.build()
    card(_harbour(), (x0 + x1) / 2, (z0 + z1) / 2 - .06, (x1 - x0) * 1.12, (z1 - z0) * 1.15, y=.5, glow=.95, name='view noink flat')
    bird(K, 'gull', 103.5, SY(z0 + .0, .22), pose='look', d=.22, k=.72, face=-1)
    return x0, x1, z0, z1


def wall(K):
    x0, x1, z0, z1 = window(K)
    g = G('wall')
    mats = [paint(c, .7, .35, .5, under='#6a4a34') for c in ('#7f9a86', '#87a08a', '#78937f')]
    a, i = X(-8), 0
    while a < X(146):
        w = .30
        b = a + w - .006
        m = mats[(i * 7) % 3]
        if b > x0 - .06 and a < x1 + .06:
            g.box(a, b, 0, .03, 0, z0 - .03, m)
            g.box(a, b, 0, .03, z1 + .05, 4.2, m)
        else:
            g.box(a, b, 0, .03, 0, 4.2, m)
        a, i = a + w, i + 1
    g.quad(X(-8), x0 - .05, 0, 4.2, .035, flat('#2a2024'))
    g.box(X(-8), X(146), -3.5, 0, -.05, 0, wood('#5a3c28'))
    g.box(X(-8), X(146), -.62, -.44, Z(140.4, -.62), Z(134, -.62), wood('#6a4228', .6, .7, .4))      # beam
    wt.float_bunch(g, X(86), -.52, Z(146, -.5), 5, .8)
    g.build()
    r = G('rod noink')                                                             # rods in the corner, a hook without a cap
    for k, u in enumerate((89, 91.5)):
        r.rod((X(u), -.12, 0), (X(u - 1.6 + k), -.05, 3.2), .012, wood('#b8863c'), 6)
    r.build()
    card(_words(('NO', 'CREDIT', 'NO WORMS', 'INSIDE'), 300, 380, '#f0e2b8', ('#8a2a22', '#8a2a22', '#22384e', '#22384e'), MARK), X(72.5), Z(150), .36, .46, rot=.05, name='note sharp')


def regular(K, u, d, zc, hat, coat):
    """one of those who are here every evening, seen from behind"""
    g, x = G('regular'), X(u)
    co = cloth(coat, None) if hat == 'knit' else paint(coat, .35, 0., .25, coat=.3)
    g.ball(x, d, zc - .62, .46, co, 28, rz=.44, ry=.24)
    g.lathe([(.17, -.27), (.20, -.22), (.185, -.15), (.15, -.13)], x, d, zc, co, 24)
    skin = flat('#c88a62' if hat == 'knit' else '#e0a884', .7)
    g.ball(x, d, zc, .24, skin, 24, rz=.25)
    for s in (-1, 1):
        g.ball(x + s * .245, d, zc - .03, .052, skin, 12)
    if hat == 'knit':
        m = cloth('#b8342c', None)
        g.lathe([(.262, -.02), (.272, .02), (.272, .09), (.262, .11), (.25, .12), (.22, .22), (.14, .30), (0, .335)], x, d, zc, m, 28)
        for i in range(18):
            a = i * math.pi / 9
            g.rod((x + math.cos(a) * .272, d + math.sin(a) * .272, zc - .015), (x + math.cos(a) * .272, d + math.sin(a) * .272, zc + .105), .014, flat('#e8dcc0', .9), 5)
        g.ball(x, d, zc + .37, .075, flat('#e8dcc0', .95), 14)
        g.ball(x, d - .02, zc - .10, .235, flat('#8a8480', .9), 18, rz=.13)
    else:
        m = paint('#e8b428', .3, 0., .15, coat=.4)
        g.lathe([(.40, -.09), (.41, -.08), (.27, .06), (.25, .10), (.225, .20), (.14, .28), (0, .31)], x, d - .03, zc, m, 32)
        for a in (-.8, 0, .8):
            g.tube([(x + math.sin(a) * .27, d - .03 - math.cos(a) * .27, zc + .06), (x + math.sin(a) * .19, d - .03 - math.cos(a) * .19, zc + .245), (x, d - .03, zc + .312)], .007, m, 6)
    g.build()


def build(K):
    wall(K)
    shelves(K)
    pot(K)
    gus(K)
    counter(K)
    lantern(K)
    regular(K, 17, -2.95, 1.17, 'rain', '#e0a820')
    regular(K, 105, -3.0, 1.10, 'knit', '#33507a')
