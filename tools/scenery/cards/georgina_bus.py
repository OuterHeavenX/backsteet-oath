"""THE MONDAY BUS. Dot takes a plate to Georgina Crane.
Inside a town bus, seen across the aisle: worn green benches, low warm sun through the windows on our side, lying in stripes over everything.
Dot sits alone, both hands on the plate under the checked napkin, and holds it level. Outside a long high grey wall goes by.
Who looks twice: two forks in the napkin; the rules over the window (NO HOT FOOD); in the one small barred window somebody with white hair,
who knows when the bus comes; the heart scratched into the paint (N + T); the paper (DAY 9)."""
import math
import random

from PIL import Image, ImageDraw

from cards.quill_plate import BEBAS, MARK, SERIF, Turn, beam, words
from kit import art2d
from kit import water as wt
from scn import core, geo, rig, sprites
from scn.all import *

DISTRICT, MOOD, FOOT, WIDTH, LAYERS = 'old_quarter', None, 196., 300., []
VIEW = (86., 218., 126., 208.5)
LOOK = dict(exposure=1.14, white=6., sat=1.12, contrast=1.08, lift='#140c14', gain='#fffaf0', shadow_tint='#3a4a7a', light_tint='#ffca78', tint=.13, bloom=.42, ink='#1a1220')
PRINT = dict(warm=.05)
GREEN = '#3f8460'


@art2d.cached
def pier(v=2):
    im = Image.new('RGBA', (560, 130), '#f0a848')
    d = ImageDraw.Draw(im)
    d.rectangle((0, 96, 560, 130), fill='#2f8a9a')
    d.ellipse((24, 8, 124, 108), outline='#a8302c', width=6)
    for i in range(8):
        a = i * math.pi / 4
        x, y = 74 + 50 * math.cos(a), 58 + 50 * math.sin(a)
        d.line((74, 58, x, y), fill='#a8302c', width=3)
        d.ellipse((x - 8, y - 6, x + 8, y + 10), fill=('#f8ecd0', '#2f8a9a')[i % 2])
    d.line((74, 58, 44, 112), fill='#7a2420', width=6)
    d.line((74, 58, 104, 112), fill='#7a2420', width=6)
    art2d.line(d, 'THE PIER', 'Lobster-Regular.ttf', 84, 2, '#7a1c24', 420, x=150, align='l')
    art2d.line(d, 'IS OPEN AGAIN', BEBAS, 44, 88, '#fff4d8', 420, x=156, align='l')
    return im


@art2d.cached
def behind_bars(den=0):
    """white hair, waiting"""
    im, ox, oy, dn = sprites.sharp('georgina', 'talk', 0)
    b = im.getchannel('A').getbbox()
    im = im.crop((b[0], b[1], b[2], b[1] + round(20 * dn)))
    return im.transpose(Image.FLIP_LEFT_RIGHT)


@art2d.cached
def heart(v=1):
    """scratched with a key, some time ago"""
    im = Image.new('RGBA', (300, 260), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    p = [(150 + 7.6 * 16 * math.sin(t) ** 3, 118 - 7.4 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in (2 * math.pi * i / 60 for i in range(63))]
    d.line(p, fill='#e8dfc0', width=9, joint='curve')
    art2d.line(d, 'N+T', MARK, 82, 58, '#e8dfc0', 300)
    return im


def light(K):
    rig.sky('#6a86b8', '#c8b8a8', '#5a4a48', .50)
    geo.light('AREA', (X(150), -8., 4.4), 105, '#dfe4f4', 5., (math.radians(66), 0, 0), 3.)
    q = [[(u, 128), (u + 25, 128), (u + 47, 214), (u + 22, 214)] for u in (74, 121, 168)]
    beam((.50, .80, -.40), 9.5, '#ffbe62', q, y=-.7)
    geo.light('AREA', (X(150), 1.0, 4.2), 240, '#ffe0b0', 5., (math.radians(35), 0, 0), .8)       # morning on the wall outside


def outside(K):
    """a wall that takes a whole minute to go by"""
    d = 2.2
    g = G('sky noink')
    g.quad(X(60), X(250), Z(200, 6.), Z(120, 6.), 6., emit('#f2b48a', 1.5, .85))
    g.build()
    g = G('prison')
    zt = Z(161.5, d)
    c = concrete('#9a9aa2', .7, 1.9, .3)
    bx, bz = X(186.8), Z(168.3, d)
    g.holes(X(60), X(250), zt - 4., zt, [(bx - .23, bx + .23, bz - .17, bz + .17)], d, d + .3, c)
    g.box(X(60), X(250), d - .10, d + .4, zt, zt + .10, stone('#b4b2b4', .8, .5))
    for u in (104, 140, 176 + 30):
        g.box(X(u) - .10, X(u) + .10, d - .08, d, zt - 4., zt, stone('#8a8a94', .8, .7))
    g.box(bx - .23, bx + .23, d + .28, d + .3, bz - .2, bz + .2, flat('#4a3a30'))
    g.box(bx - .27, bx + .27, d - .06, d + .02, bz - .21, bz - .17, stone('#b4b2b4', .8, .5))
    g.build()
    p = behind_bars(sprites.SHARP)
    w, h = Image.open(p).size
    geo.card(p, bx + .01, bz - .015, .345 * w / h, .345, y=d + .10, glow=.55, name='person georgina')
    g = G('bars')
    for i in range(4):
        g.rod((bx - .165 + i * .11, d + .02, bz - .18), (bx - .165 + i * .11, d + .02, bz + .18), .011, flat('#3a3a44'), 6)
    g.build()
    g = G('gull')
    wt.gull(g, X(159), d - .02, zt + .10, False, 'stand', 1.15)
    g.build()


def bench(x, name, c=GREEN, front=True):
    """a bench for two that looks to the right, seen from its end: x = the hinge of seat and back (metres)"""
    g, m, mt, wn = G(name), paint(c, .55, .35, .45, under='#c8b890'), paint('#c8bca4', .35, .3, .3), paint(shade(c, -0.28), .6, .3, .5)
    y0, y1 = -.98, -.10
    seat = [(x + .02, .40), (x + .56, .43), (x + .60, .49), (x + .56, .545), (x + .04, .50)]
    back = [(x - .10, .36), (x + .04, .42), (x - .06, 1.00), (x - .11, 1.05), (x - .17, 1.03), (x - .18, .98)]
    g.slab(seat, y0, y1, m)
    g.slab(back, y0, y1, m)
    g.slab([(p, q) for p, q in ((x - .135, .40), (x - .10, .40), (x - .185, 1.0), (x - .215, 1.0))], y0 - .012, y1, wn)
    g.tube([(x + .05, y0 - .01, .47), (x + .55, y0 - .01, .488)], .013, wn, 6)
    g.box(x - .02, x + .06, y0 + .12, y0 + .18, 0., .42, mt)
    g.box(x + .40, x + .46, y0 + .12, y0 + .18, 0., .42, mt)
    g.box(x - .08, x + .52, y0 + .10, y0 + .20, 0., .035, mt)
    g.tube([(x - .15, y0 + .06, .98), (x - .18, y0 + .05, 1.10), (x - .17, y0 + .12, 1.14), (x - .17, y1 - .12, 1.14), (x - .18, y1 - .05, 1.10), (x - .15, y1 - .06, .98)], .021, chrome(), 9)
    g.build()


def build(K):
    outside(K)
    # ---- side of the bus
    g = G('side')
    cream, gr, rub = paint('#ecdcb4', .45, .2, .4), paint('#5f9478', .5, .35, .5), flat('#2c2830', .7)
    zs, zt = Z(172.5), Z(146)
    wins = [(X(u), X(u + 43)) for u in (57.5, 104.5, 151.5, 198.5)]
    g.holes(X(50), X(260), zs, zt, [(a, b, zs + .02, zt - .02) for a, b in wins], 0., .07, cream)
    g.box(X(50), X(260), 0., .07, 0., zs, gr)
    g.box(X(50), X(260), -.05, .02, zs - .03, zs + .025, metal('#c8ccd0', .3, .05, .2, 1., True))
    g.box(X(50), X(260), 0., .07, zt, 3.2, cream)
    for a, b in wins:
        for p, q, r_, s_ in ((a, a + .035, zs, zt), (b - .035, b, zs, zt), (a, b, zs + .02, zs + .05), (a, b, zt - .05, zt - .02)):
            g.box(p, q, -.012, .0, r_, s_, rub)
        g.box(a, b, .02, .04, zt - .30, zt - .275, metal('#c8ccd0', .3, .05, .2))
    for i in range(16):
        g.lathe([(0., -.012), (.012, -.01), (.014, 0.)], X(60 + i * 11.75), 0., zs - .10, metal('#c8ccd0', .3, .05, .2), 8, 'y')
    g.quadz(X(50), X(260), -4., 0., 0., paint('#6a5a52', .6, .5, .6))
    for i in range(14):                                                        # ribbed floor
        g.box(X(50), X(260), -1.12 - i * .16, -1.08 - i * .16, 0., .008, flat('#4e4240'))
    g.build()
    geo.card(heart(), X(163.5), Z(178.8), .30, .27, y=-.006, rot=.06, name='card sharp')
    # ---- what hangs over the windows
    zc = Z(137.5)
    g = G('frieze')
    g.box(X(50), X(260), -.03, 0., zc - .235, zc - .205, metal('#c8ccd0', .3, .05, .2))
    g.box(X(50), X(260), -.03, 0., zc + .205, zc + .235, metal('#c8ccd0', .3, .05, .2))
    g.build()
    geo.card(pier(), X(122.5), zc, 1.70, .395, y=-.016, glow=.10, name='card sharp')
    geo.card(words(('NO SMOKING', 'NO SINGING', 'NO HOT FOOD'), 330, 150, bg='#f4eedc', fg='#a8281e', f=BEBAS), X(166), zc, .90, .395, y=-.016, glow=.10, name='card sharp')
    geo.card(words(('BELL COLA', 'WAKES THE DEAD'), 330, 150, bg='#b8302c', fg='#fff0d0', f='Lobster-Regular.ttf'), X(196), zc, .90, .395, y=-.016, glow=.10, name='card sharp')
    g = G('cord')
    pts = []
    for u0, u1 in ((60, 105), (105, 151), (151, 198), (198, 245)):
        pts += [(X(u0 + (u1 - u0) * t), -.07, Z(147) - .07 * math.sin(math.pi * t)) for t in (0., .25, .5, .75)]
    g.tube(pts, .010, flat('#d8c8a0'), 6)
    for u in (105, 151, 198):
        g.lathe([(0., -.09), (.028, -.085), (.028, 0.)], X(u), 0., Z(147), brass(), 10, 'y')
    g.build()
    # ---- rail and straps: the bus leans into a bend, all of them agree about it
    g = G('straps')
    yr, zr = -1.05, Z(131, -1.05)
    g.tube([(X(50), yr, zr), (X(260), yr, zr)], .022, chrome(), 10)
    lean = -.13
    for u in (91, 152, 182):
        x = X(u)
        g.poly([(x - .022, yr - .025, zr + .02), (x + .022, yr - .025, zr + .02), (x + .022 + lean, yr - .03, zr - .27), (x - .022 + lean, yr - .03, zr - .27)][::-1], flat('#8a5a38', .8))
        cx, cz = x + lean * 1.3, zr - .355
        g.tube([(cx + .085 * math.sin(t), yr - .03, cz + .085 * math.cos(t)) for t in (2 * math.pi * i / 18 for i in range(19))], .015, flat('#f0e8d4', .4), 7)
    px, py = X(211), -1.12
    g.tube([(px, py, 0.), (px, py, 3.2)], .026, chrome(), 12)
    g.lathe([(.07, 0.), (.06, .03), (.03, .05)], px, py, 0., steel(), 14)
    g.build()

    # ---- benches
    bench(X(133.5), 'bench own')
    bench(X(177.5), 'bench next', shade(GREEN, 0.06))
    bench(X(89.5), 'bench left', shade(GREEN, -0.05))
    # the seat has been mended, and carved
    g = G('patch')
    g.box(X(181), X(186), -1.004, -.99, .425, .47, flat('#b0aca4', .5))
    g.build()
    geo.card(words(('DAY 9',), 220, 90, bg='#ece4d0', fg='#241a1c', f=SERIF), X(97), .70, .36, .15, y=-.80, rot=.0, name='card sharp')
    g = G('paper')
    g.box(X(97) - .20, X(97) + .20, -.795, -.785, .53, .80, flat('#e4dcc6', .9))
    for i in range(3):
        g.box(X(97) - .17, X(97) + .17 - (i == 2) * .12, -.799, -.795, .60 - i * .03, .612 - i * .03, flat('#8a8278', .9))
    g.build()

    # ---- Dot and the plate
    dy = -.62
    person('dot', X(138.5), dy, .02, 'sit', 0, glow=.12, tint='#f6ece4')
    plate(X(148.6), dy + .05, .585)                                          # just behind her card: her hand lies on the rim
    # ---- the umbrella somebody will miss on Tuesday
    g = G('umbrella')
    ux, uy = X(177.5) - .235, -1.05
    c = cloth('#c83a4a')
    g.tube([(ux + .10, uy + .10, 1.10), (ux + .06, uy + .04, 1.18), (ux + .0, uy, 1.17), (ux - .02, uy, 1.08), (ux - .02, uy, .96)], .019, wood('#a86a3a', .3, .2, .1), 9)
    g.lathe([(.012, .22), (.045, .34), (.062, .60), (.050, .86), (.020, .94)], ux - .02, uy, .02, c, 12)
    g.tube([(ux - .02, uy, .14), (ux - .02, uy, .26)], .008, steel(), 6)
    g.box(ux - .078, ux + .038, uy - .062, uy + .05, .60, .635, paint('#f0d060', .5, 0., 0.))
    g.build()
    # ---- in front, cut off: the bench on our side of the aisle
    g = G('near')
    m = paint(shade(GREEN, -0.2), .55, .35, .45)
    y = D(222)
    g.slab([(X(80), 0.), (X(101), 0.), (X(99), .80), (X(96.5), .86), (X(80), .86)], y, y + .06, m)
    g.tube([(X(80), y + .02, .93), (X(94.5), y + .02, .93), (X(97), y + .02, .84)], .024, chrome(), 9)
    g.build()


def plate(x, y, z):
    """Monday's plate: china, a checked napkin, two forks"""
    g = G('plate')
    R = .285
    g.lathe([(0., 0.), (.15, 0.), (.19, .012), (R, .050), (R, .064), (.18, .032), (0., .032)], x, y, z, paint('#f8f4ec', .2, 0., .02, coat=.4), 34)
    for k, w in ((.985, .010), (.90, .005)):
        g.tube([(x + R * k * math.cos(t), y + R * k * math.sin(t), z + .062 - (1 - k) * .10) for t in (2 * math.pi * i / 34 for i in range(35))], w, flat('#2f5fb0', .4), 6)
    g.build()
    g = G('napkin')
    ck = checker('#d23a34', '#fbf3e6', .066, .9, '#e88a80', 0.)

    def fn(a, b):                                                              # a square cloth over a good helping, its corners hang over the rim
        p, q = (a - .5) * .46, (b - .5) * .46
        r = math.hypot(p, q)
        h = .050 + .150 * max(0., 1 - (r / .215) ** 2.4) ** .75 if r < .215 else .050 - .22 * (r - .215)
        return x + p, y + q, z + .020 + h + .006 * math.sin(p * 40) * math.cos(q * 34)
    g.sheet(fn, 26, 26, ck)
    g.build()
    g, sv = G('forks'), metal('#d8dce4', .22, 0., .05)
    for i, (dz, a) in enumerate(((0., .16), (.028, .34))):
        p0, p1 = (x + .10, y - .16 + i * .06, z + .110 + dz), (x + .43, y - .20 + i * .07, z + .110 + dz + a * .33)
        g.tube([p0, tuple((q + r) / 2 for q, r in zip(p0, p1)), p1], [.010, .011, .018], sv, 8)
    g.build()
