"""Rosa's Pharmacy: white light at three in the morning.

The picture: a wall of white drawers climbs out of the picture, hundreds of them, one for everything that can hurt; in its middle a sign of milk glass
with the green cross shines like a refrigerator somebody left open. Outside the side window it rains magenta.
The light: cold clean white from the sign and three strip lights; pink seeps in from the right with the rain, red and green from the show globes on
the left. The hatch behind Rosa is the only warm spot.

Small stories
* The drawers at eye level: COUGHS, KNEES, COURAGE, CANDY, NOT CANDY. One will not shut any more: PAY LATER, stuffed with bills nobody was
  ever asked for.
* NOW SERVING 43. The skeleton on the waiting chair holds number 42. He has his hat on, he is still hopeful.
* The iron scale prints YOUR WEIGHT & FORTUNE; IT LIES (KINDLY). Wet shoes went to it first and to the counter afterwards.
* Ines's corner: MILE NIGHT CREW, stretcher, and a cradle without a radio. radio_back: it hangs on its hook again.
* The MISSING poster of Eli. eli_gone_a: HE'S HOME. SYRUP IS ON ME. - ROSA"""
import math
import random

from PIL import Image, ImageDraw

from kit import art2d
from kit import inside as ins
from kit import shopfit as sf
from kit.arch import *
from scn import geo
from scn.all import *

FOOT = 196.
PREVIEW = ['nico', 'tess', 'townb', 'grays_heavy']
LOOK = dict(ins.LOOKS['cool'], exposure=1.12, bloom=.48, shadow_tint='#34408a', light_tint='#f0fff4', sat=1.12)
META = dict(rim=dict(color='#ff9ad8', dir=[.6, .7], strength=.36), cast_shadow=dict(dir=[-.05, .28], alpha=.14),
            grade=dict(lift='#0c1024', gain='#f8fffc', saturation=1.05, contrast=1.03, vignette=.18))
LIGHTMAP = dict(level=.95, floor=.70, tint=(.99, 1.01, 1.02))
STATES = dict(
    eli_gone_a=dict(region=(214, 246, 80, 118), requires='boss_rook'),
    radio_back=dict(region=(186, 236, 140, 190), requires='quest:radio=done'),
)
BUN, BEBAS, SLAB, MARK, PAC = 'Bungee-Regular.ttf', 'BebasNeue-Regular.ttf', 'AlfaSlabOne-Regular.ttf', 'PermanentMarker-Regular.ttf', 'Pacifico-Regular.ttf'
WHITE, MINT, GREEN = '#f2f3ea', '#cfe4d8', '#2f5f50'
DF = -.36                                                            # front of the wall of drawers


def light(K):
    ins.light(K, 'cool', floor=.92, wall=.62, high=.9, pools=[(70, .55), (190, .75), (300, .5), (480, .45), (600, .3)])


class own:
    """a part with its own dice, so that a story state cannot shift what is built after it"""
    def __init__(s, K, seed):
        s.K, s.seed = K, seed

    def __enter__(s):
        s.old, s.K.rng = s.K.rng, random.Random(s.seed)
        return s.K.rng

    def __exit__(s, *a):
        s.K.rng = s.old


def put(path, u, y, w, h, out=.03, rot=0., glow=.12, name='card sharp', **k):
    return geo.card(path, X(u), Z(y, -out), w, h, y=-out, rot=rot, glow=glow, name=name, **k)


@art2d.cached
def words_png(lines, bg='#f4ecd8', w=240, h=150, border=None):
    """lines = ((text, font, size, middle line, colour), ..)"""
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    for t, f, s, y, c in lines:
        d.text((w / 2, y), t, font=art2d.fit(d, t, f, w * .88, s), fill=c, anchor='mm')
    if border:
        d.rectangle((3, 3, w - 4, h - 4), outline=border, width=5)
    return im


# ================================================================================================= the shell
def shell(K):
    r = ins.Room(K, wall=paint('#a9c0ba', .7, .1, .4), upper=paint('#7f9ca4', .8, .1, .4), dado='tile', dado_c='#8fb4a8', dado_y=160,
                 trim='#3c6a5c', rail=None, post='pilaster')
    r.window(571, 28, 90, 88, 'neon_night', style='shop', cols=2, rows=1, frame='#dfe4da', sill='cactus', beam=1.8, power=2.4, name='rain')
    r.done()
    ins.floor(K, ins.lino('#cfdad6', '#a9bfbd', w=.56, d=1.36, gloss=.20, grime=.35), border=None,
              path=((86, 372), (152, 300), (300, 288), (400, 284), (520, 270)), wear=.07, wear_c='#8a94a0')
    ins.doormat(K, c='#3f7a68')
    prints(K)
    K.puddle(0, 236, 640, 124, .12)


def prints(K):
    """somebody came in from the rain: first to the scale, then to the counter"""
    g = G('prints noink flat')
    m = flat('#8ea3aa', .12)
    way = ((92, 344), (118, 312), (146, 276), (158, 252), (196, 262), (258, 282), (318, 288), (372, 280))
    pts = []
    for (a, b), (c, e) in zip(way, way[1:]):
        n = max(1, int(math.hypot((c - a) / 28, (e - b) / 8.65) / .52))
        pts += [(a + (c - a) * i / n, b + (e - b) * i / n, math.atan2(-(e - b) / 8.65, (c - a) / 28)) for i in range(n)]
    for i, (u, y, t) in enumerate(pts):
        k = 1. - .6 * i / len(pts)
        s = .13 if i % 2 else -.13
        x, z = X(u) - s * math.sin(t), D(y) + s * math.cos(t)
        for off, rx, ry in ((.0, .13 * k + .03, .055), (-.19, .06, .045)):
            p = []
            for j in range(10):
                a, b = rx * math.cos(j * math.pi / 5), ry * 1.5 * math.sin(j * math.pi / 5)
                p.append((x + (off + a) * math.cos(t) - b * math.sin(t), z + (off + a) * math.sin(t) + b * math.cos(t), .005))
            g.poly(p, m)
    g.build()


# ================================================================================================= x 0..246
def left(K):
    sf.apothecary(K, 14, 128, h=4.0, rows=4, cat_=None, power=34)
    sf.show_globe(K, 32, 4.0, power=20)
    sf.show_globe(K, 110, 4.0, c='#20c878', name='globe_green', power=16)
    sf.salts_pyramid(K, 71, 4.0)
    K.glow(32, 80, 26, '#ff4a60', .16)
    K.glow(110, 80, 26, '#30e090', .14)
    sf.penny_scale(K, 156, y=226)
    geo.light('SPOT', (X(156), -3.4, 3.3), 130, '#fff0d8', .12, (math.radians(38), 0, 0), spot=.62)
    put(words_png((('YOUR WEIGHT', SLAB, 60, 40, '#fff2d0'), ('AND FORTUNE', SLAB, 60, 100, '#fff2d0')), '#a82a38', 340, 142, '#fff2d0'), 158, 147, 1.42, .59, .03, glow=.22)
    sf.eye_chart(K, 158, 92, w=.86, power=8)
    ins.clock(K, 205, 62, r=.36, style='school', time=(3, 0))
    with grab() as o:
        g = G('second hand flat')
        x, y, z = X(205), -.16, Z(62)
        g.poly([(x - .008, y, z - .06), (x + .008, y, z - .06), (x + .004, y, z + .25), (x - .004, y, z + .25)], flat('#c8302a', .5))
        g.build()
    K.sprite('second', 'spin', 205, SY(Z(62), -.16), o, speed=6)
    sf.remedy_sign(K, 199, 104, 0, .88)
    with own(K, 31):
        sf.medic_corner(K, 214, radio=K.state == 'radio_back')
        back = K.state == 'radio_back'
        x = X(214) - .46
        if back:                                                      # in front of the bag, where one sees it from the door
            g = G('radio')
            m, dk = paint('#f0b428', .35, .15, .2), flat('#22242c', .5)
            g.box(x - .13, x + .13, -.44, -.33, 1.0, 1.40, m)
            g.box(x - .10, x + .10, -.446, -.44, 1.05, 1.17, dk)
            g.box(x - .09, x + .05, -.446, -.44, 1.27, 1.35, flat('#5ad890', .3))
            g.lathe([(.03, 0), (.03, .05), (0, .05)], x - .07, -.385, 1.40, dk, 10)
            g.tube([(x + .08, -.385, 1.40), (x + .08, -.385, 1.74)], [.016, .009], dk, 7)
            g.box(x - .18, x + .18, -.46, -.30, .975, 1.0, dk)
            g.build()
            put(words_png((('IT TALKS AGAIN!', MARK, 46, 34, '#1a7a4a'), ('- INES', MARK, 40, 82, '#28508a')), '#fff6d8', 250, 110), 222, 181, .74, .33, .03, rot=.03, glow=.1)
        else:
            put(words_png((('WHO HAS', MARK, 46, 30, '#b02a34'), ('MY RADIO?', MARK, 50, 80, '#b02a34')), '#f0e8d0', 250, 110), 222, 181, .74, .33, .03, rot=-.04, glow=.06)
    if K.state == 'eli_gone_a':
        put(words_png((("HE'S HOME!", MARK, 60, 44, '#b02a34'), ('SYRUP IS', MARK, 50, 106, '#28508a'), ('ON ME.', MARK, 50, 156, '#28508a'), ('- ROSA', MARK, 44, 214, '#2a2434')), '#fff6d8', 220, 250, '#2f9a6a'), 230, 100, .68, .77, .03, rot=-.03, glow=.25)
    else:
        put(art2d.poster('missing'), 230, 100, .60, .84, .03, rot=.02, glow=.16)


# ================================================================================================= x 246..508: the wall of drawers
BIG = ('COUGHS', 'KNEES', 'SNEEZES', 'HICCUPS', 'NERVES', 'FEET', 'COURAGE', 'CANDY', 'BUTTONS', 'BURNS', 'SLEEP', 'TEETH', 'NOT CANDY', 'PATIENCE', 'STAMPS', 'ITCHES',
       'BACKS', 'LUCK', 'EARS', 'TEA', 'HOPE', 'STRING')


def block(g, x0, x1, z0, z1, W, H, r, tone=0., big=None, skip=(), words=None):
    """drawers in the plane DF: painted fronts with a brass frame, a paper label and a knob"""
    n, k = max(1, round((x1 - x0) / W)), max(1, round((z1 - z0) / H))
    W, H, go = (x1 - x0) / n, (z1 - z0) / k, flat('#c8a050', .3, .5, .7)
    papers = [flat(c, .8) for c in ('#f2ead2', '#e8dcb8', '#f6f2e4', '#d8e4d0')]
    fr = [paint(shade(c, tone + t), .4, .2, .35) for c, t in ((WHITE, 0.), (WHITE, -.03), (WHITE, -.06), (MINT, 0.), (MINT, -.04))]
    for j in range(k):
        for i in range(n):
            if (i, j) in skip:
                continue
            a, b, c, e = x0 + W * i + .012, x0 + W * (i + 1) - .012, z0 + H * j + .012, z0 + H * (j + 1) - .012
            o = r.choice((0, 0, 0, 0, 0, 0, 0, .02, .05, .16)) if not big else r.choice((0, 0, 0, .03))
            m = fr[(0, 0, 1, 0, 2, 3, 0, 1, 4)[r.randrange(9)]]
            g.box(a, b, DF - .022 - o, DF + .01, c, e, m)
            xm, y = (a + b) / 2, DF - .022 - o
            w, h = (W * .40, H * .32) if big else (W * .27, H * .22)
            zl = e - H * (.40 if big else .36)
            g.box(xm - w - .012, xm + w + .012, y - .006, y, zl - h / 1.6 - .012, zl + h / 1.6 + .012, go)
            if big:
                geo.card(words_png(((big.pop(0), BEBAS, 78, 42, '#24443c'),), '#f4ecd2', 260, 80), xm, zl, w * 2, h * 1.25, y=y - .010, glow=.16, name='card sharp')
            else:
                g.box(xm - w, xm + w, y - .008, y - .006, zl - h / 1.6, zl + h / 1.6, r.choice(papers))
            g.lathe([(.010, 0), (.021, -.020), (.014, -.032), (0, -.034)], xm, y, c + H * .16, go, 8, 'y')


def drawers(K):
    r = K.rng
    body, side = paint('#e4eae0', .4, .2, .4), paint('#3c6a5c', .4, .2, .4)
    dk = flat('#7c908c', .9)
    g = G('drawer wall')
    a, b, c, e = X(248), X(344), X(456), X(506)
    top = 9.2
    zl = Z(75, DF)                                                    # the lintel over the hatch
    for x0, x1 in ((a, b), (c, e)):
        g.box(x0, x1, DF, 0, .12, top, dk)
        g.box(x0 - .02, x1 + .02, DF - .05, 0, 0, .12, side)
    g.box(b, c, DF, 0, zl, top, dk)
    g.box(b, c, -.30, 0, 0, 1.36, dk)
    for x in (a, b, c, e):                                            # posts with a small capital
        g.box(x - .055, x + .055, DF - .06, 0, 0, top, body)
        g.box(x - .035, x + .035, DF - .075, DF - .06, .2, 2.5, side)
    g.box(b, c, DF - .05, 0, zl - .07, zl, body)
    # left bay: small ones below, the large ones at the height of the eyes, small ones up to the ceiling
    zb0, zb1 = 1.62, 2.50
    big = list(BIG)
    block(g, a + .06, b - .06, .14, zb0 - .05, .47, .285, r, -.10)
    block(g, a + .06, b - .06, zb0, zb1, .64, .29, r, 0., big, skip=((2, 1),))
    g.box(a, b, DF - .09, DF, zb0 - .045, zb0 - .005, body)
    g.box(a, b, DF - .07, DF, zb1 + .005, zb1 + .045, body)
    block(g, a + .06, b - .06, zb1 + .05, 6.0, .47, .335, r)
    block(g, c + .06, e - .06, .14, zb0 - .05, .47, .285, r, -.10)
    block(g, c + .06, e - .06, zb0, zb1, .80, .29, r, 0., big)
    g.box(c, e, DF - .09, DF, zb0 - .045, zb0 - .005, body)
    g.box(c, e, DF - .07, DF, zb1 + .005, zb1 + .045, body)
    block(g, c + .06, e - .06, zb1 + .05, 6.0, .47, .335, r)
    block(g, a + .06, e - .06, 6.05, 8.9, .60, .44, r, -.04)
    block(g, b + .06, c - .06, zl + .02, 6.0, .47, .335, r)
    # PAY LATER does not shut any more
    n = 5
    W = (b - a - .12) / n
    x0, x1, z0, z1 = a + .06 + 2 * W + .012, a + .06 + 3 * W - .012, zb0 + .305, zb0 + .575
    m = paint('#d8604a', .4, .2, .3)
    y = DF - .40
    g.box(x0, x1, y, y + .02, z0, z1 - .02, m)
    for q in (x0, x1 - .015):
        g.box(q, q + .015, y, DF, z0, z1 - .06, m)
    g.box(x0, x1, y, DF, z0, z0 + .015, m)
    rr = random.Random(8)
    for k in range(15):
        q, w, h, t = rr.uniform(x0 + .10, x1 - .10), rr.uniform(.09, .15), rr.uniform(.20, .42), rr.uniform(-.35, .35)
        yy = y + .04 + k * .022
        s, co = math.sin(t), math.cos(t)
        P = lambda u, v: (q + u * co + v * s, yy, z1 - .14 + v * co - u * s)
        g.poly([P(-w / 2, 0), P(w / 2, 0), P(w / 2, h), P(-w / 2, h)], flat(rr.choice(('#f6f0dc', '#e8f0ec', '#f0dcc8', '#f4e8a8')), .85))
    g.build()
    geo.card(words_png((('PAY LATER', BEBAS, 80, 44, '#fff4dc'),), '#8a2a24', 260, 84), (x0 + x1) / 2, (z0 + z1) / 2 - .01, .54, .19, y=y - .008, glow=.3, name='card sharp')
    for q, z, t in ((x0 + .1, .06, .3), (x1 + .2, .06, -.5)):         # two have fallen out
        geo.floor_card(words_png((('$ ...', MARK, 60, 50, '#5a6a8a'),), '#f2ecd8', 110, 160), q, D(212) - t * .3, .17, .5, .006, rot=t, fade=.1, name='bill noink')


def sign(K):
    """the light box of milk glass"""
    x0, x1 = X(298), X(504)
    d = -.72
    z0, z1 = Z(70, d), Z(25, d)
    g = G('sign box')
    g.box(x0 - .06, x1 + .06, d + .02, DF, z0 - .06, z1 + .06, paint('#3c6a5c', .35, .2, .3))
    for q in (z0 - .06, z1 + .02):
        g.box(x0 - .10, x1 + .10, d - .05, d + .04, q, q + .04, chrome())
    for q in (x0 - .10, x1 + .06):
        g.box(q, q + .04, d - .05, d + .04, z0 - .02, z1 + .02, chrome())
    g.build()
    with grab() as o:
        g = G('milk glass')
        g.box(x0, x1, d, d + .02, z0, z1, emit('#e8fff2', 1.25, 1.02))
        g.build()
    text("ROSA'S", X(420), Z(36.5, d), .46, flat('#a80f22', .8, .05), SLAB, y=d - .03, ext=.02, bev=0, name='sign letters sharp')
    text('PHARMACY', X(420), Z(57, d), .52, flat('#04281e', .9, .05), SLAB, y=d - .03, ext=.02, bev=0, name='sign letters sharp', width=5.2)
    g = G('cross plate')
    g.box(x0 + .02, X(341), d - .03, d, z0, z1, paint('#16342e', .3, .1, .2))
    g.build()
    # the cross: three outlines of glass that light up one after the other, and a small white mortar inside
    xc, zc = X(319.5), Z(47.5, d)
    for k, q in enumerate((.60, .46, .32)):
        a = q * .36
        p = [(-a, q), (a, q), (a, a), (q, a), (q, -a), (a, -a), (a, -q), (-a, -q), (-a, -a), (-q, -a), (-q, a), (-a, a), (-a, q)]
        with grab() as o:
            g = G('cross glass')
            g.tube([(xc + e, d - .08, zc + n) for e, n in p], .030, emit('#2aff86', 9., 2.6), 7)
            g.build()
            geo.light('AREA', (xc, d - .5, zc), 9, '#2aff86', .8, (math.radians(90), 0, 0), .8)
        K.flicker(f'cross{k}', (296, 344, 22, 74), o, 'blink', period=4.8, duty=(.94, .84, .74)[k], phase=(.0, .05, .10)[k])
    g = G('mortar')
    g.lathe([(.05, 0), (.03, .03), (.09, .08), (.10, .15), (.08, .15), (0, .08)], xc, d - .10, zc - .13, emit('#f4fff8', 2., 1.5), 16)
    g.tube([(xc + .02, d - .10, zc), (xc + .11, d - .10, zc + .16)], .016, emit('#f4fff8', 2., 1.5), 6)
    g.build()
    geo.light('AREA', ((x0 + x1) / 2, d - .5, z0 + .5), 230, '#ecfff4', x1 - x0, (math.radians(38), 0, 0), .8)
    K.glow(320, 46, 40, '#3aff8a', .22, 'neon')
    for u, y, k in ((296, 30, 190), (482, 30, 130), (296, 130, 60)):     # nobody sees these lamps; the drawers do
        geo.light('AREA', (X(u), -3.2, Z(y) + .6), k, '#f0fff8', 2.6, (math.radians(72), 0, 0), 2.)
    K.glow(420, 48, 84, '#eafff4', .14)


def hatch(K):
    sf.dispensary(K, 349, 451, 84, 146, power=26)
    g = G('low drawers')
    global DF
    old, DF = DF, -.30
    block(g, X(344) + .06, X(456) - .06, .14, 1.36, .48, .30, random.Random(6), -.14)
    DF = old
    g.build()


def ladder(K):
    """on its rail; it goes as far as VITAMINS, for the rest one has to be Rosa"""
    zr = Z(80, DF - .12)
    g = G('ladder rail')
    g.tube([(X(248), DF - .12, zr), (X(344), DF - .12, zr)], .022, brass(), 9)
    for u in (252, 298, 340):
        g.box(X(u) - .02, X(u) + .02, DF - .12, DF, zr - .02, zr + .02, brass())
    x = X(258)
    wd = wood('#a8683a', rough=.4, along='z')
    for s in (-1, 1):
        g.tube([(x + s * .23, DF - .75, .02), (x + s * .20, DF - .14, zr + .10)], .030, wd, 8)
    for k in range(11):
        t = (k + .7) / 11.5
        g.box(x - .22, x + .22, DF - .75 + .61 * t - .05, DF - .75 + .61 * t + .05, zr * t - .015, zr * t + .015, wd)
    g.build()


# ================================================================================================= x 508..640: the waiting room
def skeleton(K, u, y=216):
    """number 42"""
    x, d, b = X(u), D(y) + .30, flat('#f2ecd6', .55)
    g = G('patient')
    zs = .52
    dk = flat('#2a2836', .8)
    for s in (-1, 1):                                                 # it sits half turned, one leg over the other
        up = .15 if s < 0 else 0.
        hip, knee = (x - .02, d + s * .08, zs + .05), (x - .42, d - .10 + s * .05, zs + .07 + up)
        foot = (x - .46, d - .10, .10) if s > 0 else (x - .74, d - .24, .30)
        g.tube([hip, knee], .034, b, 8)
        g.tube([knee, foot], [.030, .022], b, 8)
        g.ball(*knee, .052, b, 9)
        g.lathe([(.06, 0), (.07, .05), (.04, .10), (0, .10)], foot[0] - .05, foot[1], foot[2] - .07, flat('#c8404a', .6), 12)
        sh, el, ha = (x + s * .20, d - .02, 1.10), (x + s * .25 - .04, d - .14, .82), (x - .16 + s * .07, d - .32, .84)
        g.tube([sh, el], .024, b, 7)
        g.tube([el, ha], .020, b, 7)
        g.ball(*sh, .042, b, 8)
        g.ball(*el, .032, b, 8)
        g.ball(*ha, .040, b, 8)
    g.ball(x, d, zs + .06, .15, b, 12, rz=.07, ry=.09)                # hips
    g.tube([(x, d + .02, zs + .08), (x, d + .04, 1.18)], .028, b, 8)
    g.box(x - .13, x + .13, d - .02, d + .16, .62, 1.12, dk)          # dark behind the ribs, so that they can be counted
    for k in range(5):
        z, w = 1.09 - k * .085, .17 - abs(k - 1.5) * .016
        g.tube([(x + w * math.cos(math.pi * (1 + i / 10)), d + .03 + .14 * math.sin(math.pi * (1 + i / 10)), z - .03 * math.sin(math.pi * i / 10)) for i in range(11)], .017, b, 6)
    g.ball(x, d - .02, 1.40, .150, b, 18, rz=.155, ry=.15)            # skull and jaw
    g.box(x - .075, x + .075, d - .13, d + .02, 1.215, 1.30, b)
    for s in (-1, 1):
        g.ball(x + s * .058, d - .138, 1.405, .040, flat('#1c1a28', .9), 10, ry=.03)
        g.ball(x + s * .058 + .012, d - .166, 1.412, .010, flat('#ffffff', .4), 6)
    g.ball(x, d - .160, 1.345, .014, flat('#1c1a28', .9), 6)
    for k in range(5):
        g.box(x - .056 + k * .026, x - .049 + k * .026, d - .134, d - .13, 1.235, 1.285, flat('#5a5448'))
    sc = cloth('#d8503a')                                             # scarf and hat
    g.tube([(x + .12 * math.cos(t * math.pi / 8), d + .02 - .12 * math.sin(t * math.pi / 8), 1.17) for t in range(17)], .038, sc, 8)
    g.slab([(x + .04, .84), (x + .14, .82), (x + .12, 1.16), (x + .03, 1.16)], d - .16, d - .13, sc)
    hat = cloth('#4a5a8a')
    g.lathe([(.24, 0), (.24, .02), (.15, .03), (.14, .16), (.10, .19), (0, .18)], x, d + .01, 1.50, hat, 20)
    g.lathe([(.152, .03), (.152, .07)], x, d + .01, 1.50, flat('#e8c050', .7), 20)
    g.build()
    geo.card(words_png((('42', BUN, 120, 70, '#b8262e'),), '#fff8e0', 170, 140, '#b8262e'), x - .16, .98, .36, .30, y=d - .38, rot=-.08, glow=.35, name='card sharp')


def waiting(K):
    for u, st in ((530, 'bentwood'), (560, 'bentwood'), (590, 'bentwood')):
        ins.chair(K, u, 216, style=st, c=('#3c6a5c', '#a8503a', '#3c6a5c')[(u - 530) // 30])
    skeleton(K, 560, 217)
    g = G('magazines')                                                # on the left chair: old news
    x, d = X(530), D(216) + .28
    for k, c in enumerate(('#d86a8a', '#e8c050', '#5a9ac8')):
        g.rbox(x, d, .48 + k * .025, .26, .32, .022, (.2, -.15, .1)[k], flat(c, .6))
    g.build()
    g = G('umbrella')                                                 # on the right one: somebody has just been called
    x = X(604)
    g.tube([(x, D(216) - .02, .02), (x + .10, D(216) + .18, .85)], [.010, .055], cloth('#e8b83a'), 8)
    g.tube([(x + .10, D(216) + .18, .85), (x + .13, D(216) + .20, 1.0), (x + .19, D(216) + .20, 1.02), (x + .21, D(216) + .20, .95)], .012, wood('#7a4a2a'), 6)
    g.build()
    K.add_ambient('drip', 604, 208, w=6, h=6, rate=.4)
    x, z = X(560), Z(139)
    g = G('serving box')
    g.box(x - 1.05, x + 1.05, -.14, 0, z - .25, z + .25, paint('#22423a', .4, .2, .3))
    g.build()
    with grab() as o:
        geo.card(words_png((('NOW SERVING', BUN, 60, 44, '#ffe8b0'),), '#17302a', 330, 88), x - .27, z, 1.42, .38, y=-.145, glow=.8, name='card sharp')
        geo.card(words_png((('43', BUN, 100, 45, '#ff6a50'),), '#2a1418', 130, 88), x + .74, z, .54, .38, y=-.145, glow=1.4, name='card sharp')
    K.flicker('serving', (528, 592, 130, 148), o, 'buzz', every=[8, 22])
    K.glow(580, 139, 16, '#ff7a5a', .12, link='serving')
    sf.paper_spinner(K, 624, y=226)
    geo.light('AREA', (X(585), -1.2, 3.6), 120, '#ff5ab8', 2.4, (math.radians(20), 0, math.radians(20)), 1.2)            # the magenta that seeps in
    geo.light('AREA', (X(600), D(300), 3.4), 120, '#ff6ac0', 3.0, (0, 0, 0), 3.)
    K.glow(571, 74, 58, '#ff70c8', .16)


def tubes(K):
    ins.tubelight(K, 92, 16, w=1.5, d=-1.6, power=80, name='tube1')
    ins.tubelight(K, 224, 16, w=1.5, d=-1.6, power=80)
    ins.tubelight(K, 560, 12, w=1.5, d=-1.6, power=46, dead=True)
    K.glow(92, 16, 34, '#f0fffc', .16)
    K.glow(224, 16, 34, '#f0fffc', .16)


# ================================================================================================= nearer than everybody
def front(K):
    d = D(398)
    with grab() as o:                                                 # a gum-ball machine
        g = G('fg gum')
        x = X(606)
        g.lathe([(.30, 0), (.30, .62), (.36, .66), (.36, .74), (.20, .76)], x, d, 0, flat('#8a2434', .4), 26)
        g.ball(x, d, 1.10, .38, flat('#8ab0b8', .15), 26)
        r = random.Random(2)
        for k in range(46):
            t, q = r.uniform(3.3, 6.1), r.uniform(-.62, .25)
            c = math.sqrt(max(0., 1 - q * q))
            g.ball(x + .37 * c * math.cos(t), d + .37 * c * math.sin(t), 1.10 + .37 * q, .062, flat(r.choice(('#e8485a', '#f0c040', '#4ab0d8', '#5ac878', '#f0f0e0')), .3), 9)
        g.lathe([(.24, 0), (.26, .05), (.12, .14), (0, .15)], x, d, 1.44, flat('#8a2434', .4), 22)
        g.build()
    K.front('gum', [(606, 398)], o, parallax=1.2, soft=.35)


def build(K):
    with own(K, 1):
        shell(K)
    with own(K, 2):
        left(K)
    with own(K, 3):
        drawers(K)
        sign(K)
        hatch(K)
        ladder(K)
    with own(K, 4):
        waiting(K)
        tubes(K)
    with own(K, 5):
        front(K)
