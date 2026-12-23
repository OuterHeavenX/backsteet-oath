"""The Atrium: a cathedral for waiting.

The picture: a nave of blue glass, as high as the evening. In it three round glass lifts climb like lanterns, and in the polished floor their
reflections sink. In front of it stand marble screens and four columns that go up out of the picture; over the desk, which is the altar, hangs a
chandelier like frozen rain. Everything is perfect, nobody is in a hurry, everybody waits.
The light: the last blue of the sky from the left and through the nave, cold white slots nobody can find the lamp of; warm is only what carries people (the
lifts) and one hole in the wall at the far right.
`late` (Tess has the switchboard): the chandelier is off, forty red lamps blink behind the desk, the marble is pink and black. Two lifts hang between
floors, the third stands open and lit: that way. The hatch is still warm: and that way.

Small stories
* Revolving doors: KINDLY PUSH, and on the next one KINDLY PUSH AGAIN. The company's name is on the glass for those outside; from in here it reads backwards.
* Brass soles in the floor, one pair a person: number 1 is polished by forty years of shoes, the last one, number 4118, is as good as new. WAIT HERE TO WAIT.
* The umbrella stand: eleven black umbrellas, all the same, and a small yellow one.
* THE FOUNDERS: MR. GREY, MR. LYNE, THEIR LAWYER and an empty oval, G.C. Its lamp is lit all the same. The lawyer is the only one who looks at it.
  Mr. Lyne's nose is golden: people rub it for luck before they ask for something. Under the oval stands the chair she never sat in.
* The clocks: BELLWETHER, MONEY (its hand is in a hurry) and LUNCH, which is always five past one. Late, BELLWETHER says five past one too: for once LUNCH is right.
* COMPLAINTS is a brass slot; right under it stands the waste-paper basket.
* NOW SERVING 3. The gentleman on the sofa behind his newspaper holds number 4117. His paper says WAITING TIMES IMPROVE. Late: NOW SERVING 4. After Act IV: 5.
* PLEASE DO. NOT. Four orchids, one orchid.
* Behind the third column: a mop bucket, and in it a paperback with a spoon as a bookmark.
* A golden spade: USED ONCE.
* The hatch: a printed plate says THIS HATCH IS NOT HERE. Under it, in pencil: SOUP'S ON. A geranium in a soup tin.
* Up in the gallery all doors are the same; somebody leans on the rail and lets a paper plane go."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from district import uptown
from kit import art2d
from kit import inside as ins
from kit import marble as ms
from kit.arch import *
from scn import geo, rig
from scn.all import *

PREVIEW = ['nico', 'tess', 'dogs_brawler', 'townb', 'grays_heavy']
LOOK = dict(uptown.LOOK, exposure=1.12, light_tint='#ffdcb0', bloom=.58)
META = dict(uptown.META, cast_shadow=dict(dir=[.16, .28], alpha=.14))
LIGHTMAP = dict(level=.86, floor=.62, tint=(1., 1., 1.02))
LAYERS = uptown.pick('blue', 'sky', 'city_below')

FIRM, CAPS, HAND, WIDE = ms.FIRM, ms.CAPS, ms.HAND, 'BebasNeue-Regular.ttf'
KITCHEN, RED = '#ffc890', '#ff3a34'
LIFTS = (900, 1040, 1180)
NEVER = 'act4_done & !act4_done'                                     # pictures that only travel on a winch (see lifts)
BACK = 5.2                                                           # how far away the back wall of the nave is
TOPZ = 10.8                                                          # higher than any picture shows


def late(K):
    return K.mood == 'late'


def light(K):
    rig.sky('#3c5cac', '#9aa8d0', '#4c4e66', .44)
    for i in range(4):                                               # over the floor: people stand out everywhere
        geo.light('AREA', (X(K.W * (i + .5) / 4), D(286), 7.5), 255, '#fbeee6', 9., (0, 0, 0), 5.)
    for i in range(3):                                               # soft and cool from the front
        geo.light('AREA', (X(K.W * (i + .5) / 3), -12., 5.), 250, '#fff2e2', 7., (math.radians(76), 0, 0), 4.)
    o = geo.light('AREA', (X(-150), 3.5, 6.), 1500, '#8cb0ff', 3.)     # the evening comes in at the glass front
    geo.aim(o, (X(300), -4., 0.))
    geo.light('AREA', (X(1020), BACK + .6, 7.), 520, '#7ea2ff', 13., (math.radians(-80), 0, 0), 8.)     # and through the nave


def light_late(K):
    rig.sky('#201e50', '#4a3a72', '#2c2438', .42)
    for i in range(4):
        geo.light('AREA', (X(K.W * (i + .5) / 4), D(286), 7.5), 140, '#b0a4e8', 9., (0, 0, 0), 5.)
    for i in range(3):
        geo.light('AREA', (X(K.W * (i + .5) / 3), -12., 5.), (100, 90, 80)[i], '#d0b0d8', 7., (math.radians(76), 0, 0), 4.)
    o = geo.light('AREA', (X(670), -1.4, 1.9), 170, '#ff4a44', 4.4, (math.radians(35), 0, 0), .8)       # what forty lamps do to white marble
    o.visible_glossy = False
    for u, w in ((380, 170), (960, 150)):
        q = geo.light('AREA', (X(670) + (u - 670) * .010, -2.6, 2.2), w * 3.2, '#ff4440', 1.4)
        q.visible_glossy = False
        geo.aim(q, (X(u), .2, 2.0))
    geo.light('AREA', (X(1020), BACK + .6, 7.), 170, '#6a5cd0', 13., (math.radians(-80), 0, 0), 8.)


STATES = dict(serving5=dict(region=(942, 998, 133, 162), requires='act4_done', moods=(None,)))      # there is progress
MOODS = dict(late=dict(uptown.HOURS['late'], requires='a4_bell_out & !act4_done', light=light_late,
                       LOOK=dict(uptown.LATE_LOOK, exposure=1.16, light_tint='#ff9a90', bloom=.62),
                       META=dict(uptown.LATE_META, cast_shadow=dict(dir=[.0, .28], alpha=.14)),
                       LIGHTMAP=dict(level=.78, floor=.64, tint=(1.06, .97, 1.)), LAYERS=uptown.pick('late', 'sky', 'city_below')))


class own:
    """a part with its own dice: both hours get the same marble"""
    def __init__(s, K, seed):
        s.K, s.seed = K, seed

    def __enter__(s):
        s.old, s.K.rng = s.K.rng, random.Random(s.seed)
        return s.K.rng

    def __exit__(s, *a):
        s.K.rng = s.old


# ================================================================================================= stuff
def gold():
    return flat('#e6ad52', .30, .5, .42)


def white1():
    return marble('#efe8dc', '#8d8698', .42, .16, tile=(1.62, 1.16))


def white2():
    return marble('#b4bcc8', '#66708c', .55, .18, tile=(.81, .58))


def bronze(c='#c8843e'):
    return metal(c, .34, 0., .10, .38)


def put(path, x, z, w, h, y=-.03, rot=0., glow=.12, name='card sharp', **k):
    return geo.card(path, x, z, w, h, y=y, rot=rot, glow=glow, name=name, **k)


def words(t, x, z, h, c, y=-.02, font=CAPS, width=None, ext=.004):
    return geo.text(t, x, z, h, c if not isinstance(c, str) else flat(c, .5), font, y=y, ext=ext, bev=0, name='t sharp', width=width)


def frames(K, name, region, obs, fps, **more):
    """obs = one list of objects per frame"""
    def pose(i):
        for j, fr in enumerate(obs):
            for o in fr:
                o.hide_render = j != i
    K.anim(name, region, len(obs), fps, pose, **more)


# ================================================================================================= pictures
@art2d.cached
def paper_png(lines, bg='#f4f0e4', w=200, h=150, border=None):
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    for t, f, s, y, c in lines:
        d.text((w / 2, y), t, font=art2d.fit(d, t, f, w * .90, s), fill=c, anchor='mm')
    if border:
        d.rectangle((3, 3, w - 4, h - 4), outline=border, width=4)
    return im


@art2d.cached
def face_png(h, m, kind='', s=300):
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c, r = s / 2, s / 2 - 2
    d.ellipse((c - r, c - r, c + r, c + r), fill='#f4f1e6')
    P = lambda a, q: (c + math.sin(math.radians(a)) * q * r, c - math.cos(math.radians(a)) * q * r)
    if kind == 'lunch':                                              # the only hour that counts
        d.pieslice((c - r * .9, c - r * .9, c + r * .9, c + r * .9), -90 + 30, -90 + 60, fill='#f0b860')
    for i in range(12):
        if kind == 'money':
            d.text(P(i * 30, .80), '$', font=art2d.font(FIRM, 50), fill='#2f6a4a', anchor='mm')
        else:
            d.line((*P(i * 30, .74), *P(i * 30, .92)), fill='#23222e', width=14 if i % 3 == 0 else 7)
    d.line((*P(h * 30 + m / 2 + 180, .12), *P(h * 30 + m / 2, .48)), fill='#1a1a24', width=20)
    d.line((*P(m * 6 + 180, .14), *P(m * 6, .74)), fill='#1a1a24', width=12)
    d.ellipse((c - 14, c - 14, c + 14, c + 14), fill='#1a1a24')
    return im


@art2d.cached
def mirror_png(t='greyline', w=620, h=150, c='#eaf0fc'):
    """the name on the glass, seen from the wrong side"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((w / 2, h * .46), t, font=art2d.fit(d, t, FIRM, w * .96, 140), fill=c, anchor='mm')
    return im.transpose(Image.FLIP_LEFT_RIGHT)


@art2d.cached
def sink_png(w=112, h=200):
    """the reflection of a lift in polished stone: soft, upside down"""
    im = Image.new('RGBA', (w, h), (255, 214, 150, 0))
    a = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(a)
    d.rounded_rectangle((26, 26, w - 27, 128), 16, fill=120)
    d.rectangle((30, 28, w - 31, 40), fill=190)
    d.rectangle((26, 112, w - 27, 126), fill=190)
    d.ellipse((34, 112, w - 35, 160), fill=90)
    a = a.filter(ImageFilter.GaussianBlur(7))
    im.putalpha(a)
    return im


@art2d.cached
def news_png(w=360, h=250):
    im = Image.new('RGBA', (w, h), '#e8e4d6')
    d = ImageDraw.Draw(im)
    d.text((w * .25, 24), 'BELLWETHER POST', font=art2d.fit(d, 'BELLWETHER POST', 'AbrilFatface-Regular.ttf', w * .44, 30), fill='#1c1c24', anchor='mm')
    for i, t in enumerate(('WAITING', 'TIMES', 'IMPROVE')):
        d.text((w * .25, 70 + i * 42), t, font=art2d.fit(d, t, CAPS, w * .42, 50), fill='#1c1c24', anchor='mm')
    d.rectangle((w * .56, 20, w * .95, 120), fill='#8a8a90')
    d.ellipse((w * .66, 34, w * .84, 106), fill='#c8c4bc')
    for y in list(range(200, 244, 9)):
        d.line((14, y, w * .46, y), fill='#8c8a84', width=4)
    for y in range(134, 244, 9):
        d.line((w * .56, y, w * .95, y), fill='#8c8a84', width=4)
    d.line((w / 2, 0, w / 2, h), fill='#b0ac9e', width=5)
    return im


# ================================================================================================= the great shapes
def floor(K):
    g = G('floor')
    stone_ = marble('#7d8194' if not late(K) else '#8c869c', '#6d7490', .30, .17, tile=(2.6, 6.4))
    g.box(X(-120), X(K.W + 120), D(404), BACK + .4, -.3, 0, stone_)
    g.build()
    g = G('floor inlay noink flat')
    blk = ms.black('#23263a', .12)
    for y, w in ((224.6, 1.5),):                                       # one dark line along the walls, one of brass
        g.quadz(X(-120), X(K.W + 120), D(y + w), D(y - w), .004, blk)
        g.quadz(X(-120), X(K.W + 120), D(y + w + 1.0), D(y + w + .5), .006, gold())
    for u in LIFTS:                                                  # each lift stands in a round dark step
        g.lathe([(1.34, .0), (1.34, .012), (0, .012)], X(u), 1.2, 0, blk, 48)
        g.lathe([(1.22, .012), (1.22, .018), (1.17, .018)], X(u), 1.2, 0, gold(), 48)
    g.build()
    ms.mirror_sky(K, BACK + .6, ('sky', 'city_below'), .50)
    K.puddle(0, 216, K.W, 128, .17)


def queue(K):
    """where one may stand: seven pairs of brass soles let into the marble, from the doors to the rope"""
    g = G('queue noink flat')

    def sole(u, y, m, z=.0045):                                        # one shoe that points to the right: the ball of the foot and a heel
        ball = [(2.4 + 4.6 * math.cos(t), 1.95 * math.sin(t) * (.80 + .20 * min(1., max(0., (math.cos(t) + 1.) * .9)))) for t in (2 * math.pi * i / 26 for i in range(26))]
        heel = [(-4.0, -1.42), (-3.6, 0.), (-4.0, 1.42)] + [(-4.9 - 1.7 * math.sin(t), 1.42 * math.cos(t)) for t in (math.pi * i / 10 for i in range(11))]
        for pts in (ball, heel):
            q = [(X(u + a), D(y - b), z) for a, b in pts]
            s = sum(p[0] * r[1] - r[0] * p[1] for p, r in zip(q, q[1:] + q[:1]))
            g.poly(q if s > 0 else q[::-1], m)                         # its face looks up
    n = 7
    for i in range(n):                                                 # 0 = at the door, n - 1 = first in line
        u, k = 62 + 28 * i, i / (n - 1)
        m = flat(('#8a7350', '#927852', '#9a7e54', '#a48656', '#b0905a', '#c29c5e', '#f0cd88')[i], (.46, .44, .42, .38, .34, .28, .16)[i], .5, .34 if i < n - 1 else .5)
        sole(u - 1.8, 257.2, m), sole(u + 1.8, 263.6, m)
        t, c = ('4118', '6', '5', '4', '3', '2', '1')[i], '#d2b27a' if i < n - 1 else '#ffdc98'
        geo.floor_card(paper_png(((t, CAPS, 92, 46, c),), (0, 0, 0, 0), 56 * len(t), 92), X(u + 1), D(271.6), X(4.5 * len(t)), D(267.9) - D(275.3), z=.005, glow=.2, name='number noink flat')
    x0, x1 = 40, 96                                                    # and a plate for whoever does not understand
    g.quadz(X(x0), X(x1), D(284.6), D(276.8), .0040, flat('#5e4a2e', .5, .3, .3))
    g.quadz(X(x0 + .7), X(x1 - .7), D(284.0), D(277.4), .0046, flat('#c8a464', .34, .5, .5))
    g.build()
    geo.floor_card(paper_png((('WAIT HERE TO WAIT', CAPS, 76, 42, '#241c30'),), (0, 0, 0, 0), 680, 84), X((x0 + x1) / 2), D(280.7), X(53), D(277.4) - D(284.), z=.0056, name='plate words noink flat')
    geo.floor_card(scuff_png(), X(62 + 28 * (n - 1)), D(262), X(30), D(254) - D(270), z=.003, name='scuffs noink flat')


@art2d.cached
def scuff_png(w=300, h=300):
    """the marble round number 1 has lost its shine"""
    im, r = Image.new('L', (w, h), 0), random.Random(8)
    d = ImageDraw.Draw(im)
    d.ellipse((40, 50, w - 40, h - 50), fill=70)
    im = im.filter(ImageFilter.GaussianBlur(26))
    d = ImageDraw.Draw(im)
    for _ in range(16):
        x, y, q = r.uniform(50, w - 80), r.uniform(60, h - 60), r.uniform(20, 60)
        d.line((x, y, x + q, y + r.uniform(-7, 7)), fill=r.randrange(60, 120), width=2)
    im = im.filter(ImageFilter.GaussianBlur(1.2))
    out = Image.new('RGBA', (w, h), '#c4c8d6')
    out.putalpha(im)
    return out


def column(K, u, d=.12, r=.46, far=False):
    g = G('column')
    m = marble('#f0eae0' if not far else '#a4acc6', '#7c84a6', .5, .16, tile=(9., 2.4))
    x = X(u)
    g.lathe([(r + .16, 0), (r + .16, .16), (r + .08, .20), (r + .08, .28), (r + .02, .34), (r, .42)], x, d, 0, ms.black('#262a3c'), 40)
    g.lathe([(r + .03, .42), (r + .03, .50), (r, .52)], x, d, 0, gold(), 40)
    g.lathe([(r, .52), (r, TOPZ + 1.5)], x, d, 0, m, 40)
    for z in (5.3,):
        g.lathe([(r + .015, z), (r + .03, z + .02), (r + .03, z + .10), (r + .015, z + .12)], x, d, 0, gold(), 40)
    g.build()


def screen(K, u0, u1, mat, holes=(), top=101, y0=.0, thick=.8, name='screen'):
    """a marble wall that stands free in the nave"""
    g = G(name)
    a, b, z = X(u0), X(u1), Z(top)
    g.holes(a, b, 0, z, list(holes), 0, thick, mat)
    g.box(a - .04, b + .04, -.05, -.004, 0, .22, ms.black('#262a3c'))
    g.box(a - .06, b + .06, -.09, thick + .06, z, z + .16, white2())
    g.box(a - .02, b + .02, -.03, -.004, z - .13, z - .08, gold())
    g.build()
    return a, b, z


def nave(K):
    """the back: a window as high as the evening between two galleries"""
    L = late(K)
    t, g = ms.tin('#8894b4'), G('nave')
    a, b = X(806), X(1236)
    n = 9
    for i in range(n + 1):
        x = a + (b - a) * i / n
        w = .11 if i % 3 else .24
        g.box(x - w / 2, x + w / 2, BACK - .34, BACK + .05, .3, TOPZ + 3.5, t if i % 3 else white2())
    for k in range(1, 9):
        z = k * 1.62
        g.box(a, b, BACK - .16, BACK, z - .035, z + .035, t)
    g.box(a - .3, b + .3, BACK - .42, BACK + .1, 0, .42, ms.black('#262a3c'))
    g.box(a - .3, b + .3, BACK - .44, BACK - .10, .42, .47, gold())
    g.build()
    for u, s_ in ((800, -1), (1242, 1)):                             # the ends of the screens seen past the columns
        w = G('return')
        w.box(X(u) - .3, X(u) + .3, .8, BACK, 0, TOPZ + 3, white2())
        w.build()


def gallery(K, u0, u1, seed, people=()):
    """floor above floor of the same corridor with the same door"""
    L, r = late(K), random.Random(seed)
    g, a, b = G('gallery'), X(u0), X(u1)
    d0, d1 = 3.7, BACK + .5
    rail, pale = gold(), white2()
    for k, z in enumerate((3.4, 7.0)):
        g.box(a, b, d0, d1, z - .30, z, white1())
        g.box(a, b, d0 - .03, d0, z - .20, z - .13, rail)
        lit = emit('#e8ecff', 4, 1.9) if not L else flat('#241c34', .5)
        g.box(a, b, d0 + .5, d0 + .62, z - .33, z - .302, lit)
        g.quad(a, b, z, z + 3.3, d1, marble('#8f98b8', '#5c668a', .5, .3, tile=(1.7, 1.1)))
        g.tube([(a, d0 + .06, z + 1.04), (b, d0 + .06, z + 1.04)], .035, rail, 8)
        for i in range(int((b - a) / .30)):
            g.box(a + i * .30 - .011, a + i * .30 + .011, d0 + .05, d0 + .07, z, z + 1.02, rail, skip='kbt')
        n = max(2, round((b - a) / 2.9))
        for i in range(n):
            x = a + (b - a) * (i + .5) / n
            for e in (-1.3, 1.3):
                g.tube([(x + e, d0 + .06, z), (x + e, d0 + .06, z + 1.06)], .022, rail, 6)
            g.box(x - .55, x + .55, d1 - .05, d1 - .01, z, z + 2.35, pale)
            g.box(x - .44, x + .44, d1 - .07, d1 - .05, z, z + 2.22, wood('#4a2c2c', rough=.3, along='z'))
            g.ball(x + .34, d1 - .10, z + 1.05, .035, rail, 8)
            g.box(x - .10, x + .10, d1 - .085, d1 - .07, z + 1.62, z + 1.72, rail)
            on = not L
            g.lathe([(.07, 0), (.13, .22), (.12, .22), (.06, .0)], x + .98, d1 - .16, z + 1.62, emit('#fff0d0', 4, 1.8) if on else flat('#4a3a50', .5), 14)
            if on and k == 0:
                ms.bulb(x + .98, d1 - .5, z + 2.0, 26, '#ffe6c0', .1)
    n = max(1, round((b - a) / 3.6))
    for i in range(n + 1):                                           # ribs, up and out of the picture
        x = a + (b - a) * i / n
        g.box(x - .17, x + .17, d0 - .22, d0 + .02, 0, TOPZ + 3, white1())
    g.build()
    if not L:
        geo.light('AREA', ((a + b) / 2, d0 + .9, 6.55), 34 * (b - a) / 3, '#e6ecff', b - a, (0, 0, 0), .5)
        geo.light('AREA', ((a + b) / 2, d0 - 1.4, 9.5), 60 * (b - a) / 3, '#8ea8f0', b - a, (math.radians(35), 0, 0), .8)


# ================================================================================================= x 0..290: the glass front
def front_glass(K):
    L = late(K)
    t, au = ms.tin('#9aa6c0'), gold()
    g = G('curtain')
    xs = (-40, 16, 30, 120, 140, 230, 262)
    for i, u in enumerate((-60, 22, 240)):                      # posts that go up and out
        g.box(X(u) - .10, X(u) + .10, -.02, .34, 0, TOPZ + 1.5, t)
        g.box(X(u) - .03, X(u) + .03, -.05, -.02, 0, TOPZ + 1.5, au)
    for z in (2.52, 5.0, 7.4, 9.8):
        g.box(X(-60), X(268), .02, .26, z - .06, z + .06, t)
    for u in (76.5, 185.5, 131, -19):
        g.box(X(u) - .035, X(u) + .035, .06, .22, 5.06 if u == 131 else 2.58, TOPZ + 1.5, t)
    g.box(X(-60), X(262), .0, .30, 2.40, 2.52, t)
    g.box(X(262), X(268), -.02, .4, 0, TOPZ + 1, white2())
    # a long streak of the room on the big panes
    g.build()
    s = G('streak noink flat')
    for u, w, z0, z1 in ((36, .5, 5.2, 7.2), (150, .7, 2.7, 4.8), (196, .35, 5.2, 7.2), (92, .3, 2.8, 4.8)):
        x = X(u)
        s.poly([(x, .10, z0), (x + w, .10, z0), (x + w + .7, .10, z1), (x + .7, .10, z1)], glass('#ffffff', .5, .02, .5, '#c8d8ff'))
    s.build()
    # the Plaza outside: wet black stone, the fountain, the rail at the edge of the hill
    g = G('plaza')
    g.box(X(-120), X(290), .42, 6.0, -.2, .012, ms.wetstone('#191b2a'))
    g.box(X(-120), X(290), 5.7, 6.0, 0, .30, ms.black('#262a3c'))
    g.tube([(X(-120), 5.8, 1.05), (X(290), 5.8, 1.05)], .035, t, 8)
    for i in range(16):
        x = X(-100) + i * 1.0
        g.tube([(x, 5.8, .3), (x, 5.8, 1.05)], .015, t, 5)
    g.box(X(108), X(156), 3.2, 4.0, 0, .34, ms.black('#2a2e44'))
    g.build()
    if not L:
        obs = []
        for f in range(4):
            with grab() as o:
                j, r = G('jets noink flat'), random.Random(40 + f)
                for i in range(7):
                    x, h = X(112) + i * .24, (1.5, 2.0, 2.5, 2.9, 2.5, 2.0, 1.5)[i] + r.uniform(-.14, .14)
                    j.tube([(x, 3.6, .3), (x + r.uniform(-.02, .02), 3.6, h * .6), (x, 3.6, h)], [.040, .030, .012], emit('#cfe0ff', 1.4, .95), 6)
                    for q in range(5):
                        j.ball(x + r.uniform(-.08, .08), 3.55, h - r.uniform(0, .7), r.uniform(.018, .034), emit('#e4eeff', 1.6, 1.2), 5)
                j.build()
            obs.append(o)
        frames(K, 'fountain', (104, 162, 100, 200), obs, 6)
        geo.light('POINT', (X(131), 3.2, .9), 40, '#b4ccff', .4)
    # two revolving doors
    for i, u in enumerate((76.5, 185.5)):
        revolve(K, u, i)
    # the name, for those outside
    put(mirror_png(), X(131), Z(135, .0) + .02, 3.5, .84, y=-.06, glow=.55 if not L else .10)
    brollies(K, 252)
    trolley(K, 131)
    q = geo.light('AREA', (X(131), -3.6, 3.6), 210 if not L else 80, '#eef0ff' if not L else '#8f88f0', 6., (math.radians(60), 0, 0), .8)
    q.visible_glossy = False
    K.glow(131, 176, 70, '#a8c4ff' if not L else '#7a6ad0', .12)


def revolve(K, u, i):
    L = late(K)
    au, x, y, r, z = gold(), X(u), .46, .94, 2.26
    g = G('drum')
    g.lathe([(r + .08, 0), (r + .08, .03), (0, .03)], x, y, 0, ms.tin('#7a86a4'), 48)
    g.lathe([(0, z), (r + .08, z), (r + .10, z + .04), (r + .10, z + .24), (r + .02, z + .28), (0, z + .28)], x, y, 0, ms.tin('#b4bed2'), 48)
    g.lathe([(r * .55, z - .012), (r * .75, z - .012)], x, y, 0, emit('#eef2ff', 5, 2.4) if not L else flat('#2a2440'), 32)
    for s_ in (-1, 1):
        pts = [(x + s_ * r * math.cos(v), y - r * math.sin(v)) for v in (k * .16 - .5 for k in range(8))]
        for (p, q), (p2, q2) in zip(pts, pts[1:]):
            g.poly([(p, q, .04), (p2, q2, .04), (p2, q2, z), (p, q, z)], glass('#c8dcff', .16, .02, .02))
        g.tube([(*pts[-1], .03), (*pts[-1], z)], .032, au, 8)
        g.tube([(*pts[0], .03), (*pts[0], z)], .025, au, 8)
    g.build()
    if not L:
        ms.bulb(x, y - .3, z - .25, 60, '#fff0dc', .25)
        ms.bulb(x, y - 1.5, z + 1.1, 26, '#dce6ff', .3)
    n, obs = (6 if i == 0 and not L else 1), []
    for f in range(n):
        with grab() as o:
            w, a0 = G('wings'), .42 + f * math.pi / 2 / n + i * .7
            w.tube([(x, y, .04), (x, y, z)], .035, au, 8)
            for k in range(4):
                v = a0 + k * math.pi / 2
                c, s_ = math.cos(v), math.sin(v)
                p = (x + r * .93 * c, y + r * .93 * s_)
                w.poly([(x, y, .06), (*p, .06), (*p, z - .03), (x, y, z - .03)], glass('#d8e6ff', .10, .02, .02))
                w.tube([(*p, .05), (*p, z - .02)], .020, au, 6)
                for h in (.06, z - .04):
                    w.tube([(x, y, h), (*p, h)], .022, au, 6)
                w.tube([(x + .12 * c, y + .12 * s_, 1.0), (*p, 1.0)], .020, au, 6)
            w.build()
        obs.append(o)
    if n > 1:                                                        # it sticks: a few turns, then a rest
        frames(K, 'revolve', (u - 31, u + 31, 146, 217), obs, 5, wait=[5, 12], runs=4)
    p = paper_png((('KINDLY', CAPS, 62, 34, '#2a2838'), ('PUSH', CAPS, 92, 100, '#2a2838')) if i == 0 else
                  (('KINDLY PUSH', CAPS, 56, 38, '#2a2838'), ('AGAIN', CAPS, 92, 102, '#2a2838')), '#f4f1e6', 210, 150, '#b08a48')
    put(p, x, 1.52, .62, .44, y=y - r - .03, glow=.22)


def trolley(K, u):
    """a brass birdcage full of luggage: five of a set, and a carpet bag tied with string that has been waiting longest"""
    g, x, d, au = G('birdcage'), X(u), D(216.5) + .30, gold()
    g.box(x - .62, x + .62, d - .24, d + .24, .17, .22, cloth('#7a2a3c'))
    g.box(x - .64, x + .64, d - .26, d + .26, .13, .17, au)
    for s_ in (-1, 1):
        for q in (-.2, .2):
            g.ball(x + s_ * .52, d + q, .065, .065, flat('#1c1c26', .4), 10, rz=.065)
            g.tube([(x + s_ * .60, d + q, .2), (x + s_ * .60, d + q, 1.30), (x + s_ * .50, d + q * .8, 1.58), (x + s_ * .24, d + q * .4, 1.78), (x, d, 1.86)], .022, au, 8)
    g.ball(x, d, 1.90, .05, au, 10)
    g.tube([(x - .60, d - .2, 1.28), (x + .60, d - .2, 1.28)], .014, au, 6)
    for a, b, z0, z1, c in ((-.52, .40, .22, .58, '#c8b48c'), (-.46, .30, .59, .88, '#c8b48c'), (-.30, .26, .89, 1.12, '#c8b48c')):
        g.box(x + a, x + b, d - .18, d + .18, z0, z1, flat(c, .5))
        for q in (a + .10, b - .15):
            g.box(x + q, x + q + .05, d - .19, d - .18, z0, z1, flat('#8a4a34', .5))
        g.box(x + (a + b) / 2 - .07, x + (a + b) / 2 + .07, d - .20, d - .18, z1 - .09, z1 - .05, au)
    g.sheet(lambda p, v: (x - .24 + .42 * p, d - .16 + .02 * math.sin(p * 9), 1.13 + (.26 + .05 * math.sin(math.pi * p)) * v), 12, 4, carpet('#8a3a4a', '#e0a850', .12))
    g.tube([(x - .12, d - .16, 1.40), (x - .10, d - .16, 1.50), (x + .04, d - .16, 1.50), (x + .06, d - .16, 1.40)], .014, flat('#5a3420'), 6)
    g.tube([(x - .03, d - .19, 1.13), (x - .03, d - .19, 1.42)], .010, flat('#f0e0b8'), 5)
    g.build()


def brollies(K, u):
    g, x, d = G('umbrellas'), X(u), D(216) + .22
    g.lathe([(.25, 0), (.27, .03), (.25, .05), (.25, .50), (.27, .52), (.24, .52), (.24, .06), (0, .06)], x, d, 0, gold(), 28)
    for k in range(11):
        v = k * 2.4
        q = .06 + .14 * (k % 3) / 2
        a, b = x + q * math.cos(v), d + q * math.sin(v)
        e = (a - x) * .35
        g.tube([(a, b, .1), (a + e * .8, b, .62), (a + e, b, .74)], [.04, .045, .012], flat('#1c1c28', .6), 8)
        g.tube([(a + e, b, .74), (a + e * 1.2, b, .90), (a + e * 1.2 + .03, b, .95), (a + e * 1.2 + .08, b, .94), (a + e * 1.2 + .09, b, .90)], .013, flat('#2c2a38', .3), 6)
    a, b = x + .13, d - .17                                          # somebody's child is in this building
    g.tube([(a, b, .1), (a + .05, b, .50), (a + .06, b, .60)], [.04, .06, .014], flat('#ffc83a', .5), 8)
    g.tube([(a + .06, b, .60), (a + .07, b, .70), (a + .11, b, .73), (a + .14, b, .69)], .015, flat('#d8483a', .4), 6)
    g.build()


# ================================================================================================= x 300..520: the founders
OV = (335, 384, 437, 487)


def oval_wall(g, cx, cz, a, b, w, h, mat, dark, n=40, dp=.34):
    """fills the hole w x h of a wall with a plate that has an oval niche"""
    P = [(math.cos(2 * math.pi * k / n), math.sin(2 * math.pi * k / n)) for k in range(n + 1)]

    def edge(c, s):
        q = 1 / max(abs(c) / (w / 2), abs(s) / (h / 2), 1e-6)
        return c * q, s * q
    for (c, s), (c2, s2) in zip(P, P[1:]):
        e, f = edge(c, s), edge(c2, s2)
        pts = [(cx + a * c, 0, cz + b * s), (cx + e[0], 0, cz + e[1])]
        if abs(e[0] - f[0]) > 1e-4 and abs(e[1] - f[1]) > 1e-4:      # round the corner
            pts.append((cx + math.copysign(w / 2, c + c2), 0, cz + math.copysign(h / 2, s + s2)))
        pts += [(cx + f[0], 0, cz + f[1]), (cx + a * c2, 0, cz + b * s2)]
        g.poly(pts[::-1], mat)
    g.sheet(lambda u, v: (cx + a * math.sin(v * math.pi / 2) * math.cos(-2 * math.pi * u), dp * math.cos(v * math.pi / 2), cz + b * math.sin(v * math.pi / 2) * math.sin(-2 * math.pi * u)), 32, 8, dark)
    g.sheet(lambda u, v: (cx + (a + .05 + .045 * math.cos(2 * math.pi * v)) * math.cos(-2 * math.pi * u), -.015 - .045 * math.sin(2 * math.pi * v),
                          cz + (b + .05 + .045 * math.cos(2 * math.pi * v)) * math.sin(-2 * math.pi * u)), 40, 8, gold())


def head(x, z, kind):
    """a founder in bronze, larger than life"""
    m, dk, pale, black_, y = bronze(), bronze('#5e3218'), bronze('#f2c68a'), flat('#22120c', .4), .08
    g = G('bust sharp')
    g.lathe([(0, -.56), (.36, -.56), (.385, -.50), (.33, -.40), (.15, -.31), (.115, -.24), (.115, -.10)], x, y + .02, z, m, 28)
    for s_ in (-1, 1):                                               # a bow tie, two buttons
        g.slab([(x, z - .335), (x + s_ * .10, z - .385), (x + s_ * .10, z - .275)][::s_], y - .235, y - .19, dk)
    g.ball(x, y - .24, z - .33, .026, dk, 8)
    for q in (-.44, -.51):
        g.ball(x, y - .36, z + q, .020, pale, 8)
    g.ball(x, y - .02, z + .11, .215, m, 20, rz=.27, ry=.23)
    g.ball(x, y - .05, z - .06, .170, m, 18, rz=.18, ry=.18)
    look = .022 if kind == 'lawyer' else 0
    for s_ in (-1, 1):
        g.ball(x + s_ * .215, y, z + .05, .050, m, 10, rz=.075)
        e = x + s_ * .088
        g.ball(e, y - .215, z + .085, .048, pale, 12, ry=.040)
        g.ball(e + look, y - .250, z + .085, .021, black_, 10, ry=.015)
        g.tube([(x + s_ * .030, y - .245, z + .155), (x + s_ * .09, y - .250, z + .185), (x + s_ * .155, y - .215, z + .150)], .026, dk if kind != 'grey' else pale, 6)
    nose = flat('#ffc84a', .15, .8, .4) if kind == 'lyne' else bronze('#d89450')
    g.tube([(x, y - .235, z + .09), (x, y - .30, z + .0)], [.022, .040], nose, 10)
    g.ball(x, y - .295, z + .0, .056, nose, 12)
    if kind == 'grey':                                               # side whiskers, bald as an egg
        for s_ in (-1, 1):
            for k in range(6):
                g.ball(x + s_ * (.200 - .012 * k), y - .07 - .020 * k, z + .05 - .052 * k, .060, pale, 9)
        g.tube([(x - .075, y - .225, z - .115), (x, y - .235, z - .100), (x + .075, y - .225, z - .115)], .016, black_, 6)
    elif kind == 'lyne':                                             # a bowler and a moustache like a pair of handlebars
        g.lathe([(.335, .235), (.345, .25), (.33, .265), (.232, .265), (.235, .36), (.20, .44), (.10, .48), (0, .49)], x, y - .02, z, dk, 28)
        g.lathe([(.237, .268), (.240, .30), (.237, .33)], x, y - .02, z, black_, 28)
        for s_ in (-1, 1):
            g.tube([(x, y - .26, z - .070), (x + s_ * .08, y - .26, z - .095), (x + s_ * .16, y - .22, z - .055), (x + s_ * .19, y - .20, z + .010)], [.036, .040, .024, .008], dk, 8)
    else:                                                            # hair like a lid, spectacles, a mouth like a ruled line
        g.lathe([(.232, .20), (.236, .24), (.20, .34), (.10, .405), (0, .42)], x, y - .0, z, dk, 26)
        for s_ in (-1, 1):
            g.lathe([(.066, -.012), (.088, -.012), (.088, .012), (.066, .012)], x + s_ * .096, y - .275, z + .085, black_, 22, 'y')
        g.tube([(x - .02, y - .28, z + .10), (x + .02, y - .28, z + .10)], .012, black_, 5)
        g.tube([(x - .07, y - .222, z - .100), (x + .07, y - .222, z - .100)], .014, black_, 6)
    k = 1.13
    g.v[:] = [(x + (p[0] - x) * k, p[1], z + .02 + (p[2] - z) * k) for p in g.v]
    g.build()


def founders(K):
    L = late(K)
    a, b, cz = .47, .66, Z(157)
    hs = [(X(u) - .60, X(u) + .60, cz - .78, cz + .78) for u in OV]
    m = white1()
    screen(K, 306, 522, m, hs)
    g = G('founders')
    for i, u in enumerate(OV):
        oval_wall(g, X(u), cz, a, b, 1.2, 1.56, m, ms.black('#3a4260', .3))
        if i < 3:
            head(X(u), cz - .02, ('grey', 'lyne', 'lawyer')[i])
    g.build()
    g = G('plates')
    for i, (u, t) in enumerate(zip(OV, ('MR. GREY', 'MR. LYNE', 'THEIR LAWYER', 'G.C.'))):
        x, z = X(u), Z(183.5)
        g.box(x - .62, x + .62, -.035, -.004, z - .125, z + .125, gold())
        words(t, x, z, .19, '#241a14', -.040, FIRM if i == 3 else CAPS, 1.10 if i == 2 else None)
        # a picture lamp over every head, and over nobody
        zt = cz + b + .20
        g.tube([(x, -.0, zt), (x, -.20, zt + .10), (x, -.34, zt + .04)], .016, gold(), 6)
        g.tube([(x - .20, -.36, zt + .02), (x + .20, -.36, zt + .02)], .045, gold(), 10)
        on = (i == 3) if L else True
        g.box(x - .17, x + .17, -.375, -.345, zt - .032, zt - .024, emit('#fff0d4', 6, 2.6) if on else flat('#382c40'))
        if on:
            ms.bulb(x, -.62, cz + .55, 30 if i == 3 else 34, '#ffdcae', .12)
    g.build()
    g = G('empty oval')                                              # the hook is there. The nail too
    x = X(OV[3])
    g.tube([(x, .33, cz + .30), (x, .22, cz + .30), (x, .20, cz + .34)], .016, gold(), 6)
    g.build()
    words('THE FOUNDERS', X(411), Z(122), .42, emit('#f2c06a', .9, .92 if not L else .55), -.05, FIRM, 4.6, .035)
    K.glow(OV[3], 156, 24, '#ffe6bc', .12)
    # the chair she never sat in
    g, d = G('sitter chair'), D(217)
    x = X(487)
    gd, pl = gold(), cloth('#6a2a5a')
    for s_ in (-1, 1):
        g.tube([(x + s_ * .25, d + .02, 0), (x + s_ * .22, d + .03, .42)], [.018, .028], gd, 8)
        g.tube([(x + s_ * .22, d + .40, 0), (x + s_ * .21, d + .40, .44), (x + s_ * .20, d + .46, .98)], .022, gd, 8)
    g.box(x - .27, x + .27, d, d + .44, .40, .45, gd)
    g.sheet(lambda u, v: (x - .25 + .5 * u, d + .02 + .40 * v, .45 + .07 * math.sin(math.pi * u) ** .5 * math.sin(math.pi * v) ** .5), 12, 8, pl)
    g.lathe([(0, -.03), (.20, -.03), (.21, .02), (0, .02)], x, d + .44, .78, pl, 24, 'y')
    g.lathe([(.20, -.035), (.245, -.035), (.245, .02), (.20, .02)], x, d + .44, .78, gd, 24, 'y')
    g.tube([(x - .20, d + .46, .96), (x - .10, d + .47, 1.04), (x + .10, d + .47, 1.04), (x + .20, d + .46, .96)], .026, gd, 8)
    g.build()
    ribbon = G('ribbon')                                             # tied off with a ribbon, with a card
    ribbon.tube([(x - .23, d - .02, .60), (x, d - .05, .50), (x + .23, d - .02, .60)], .014, flat('#c8a0d0', .6), 6)
    ribbon.build()
    put(paper_png((('RESERVED', CAPS, 60, 32, '#2a2438'),), '#f8f4ea', 200, 64), x, .40, .42, .135, y=d - .07, rot=.05, glow=.2)
    ms.slots(K, (335, 384, 437), 219.2, 30, power=15)


# ================================================================================================= x 545..795: the altar
def clocks(K):
    L = late(K)
    z, r = Z(137.5), .42
    for u, t, tm in ((608, 'BELLWETHER', (1, 5) if L else (8, 40)), (670, 'MONEY', (10, 10)), (732, 'LUNCH', (1, 5))):
        x = X(u)
        g = G('clock')
        g.lathe([(0, -.05), (r, -.05), (r + .03, -.09), (r + .075, -.09), (r + .085, -.05), (r + .085, .0)], x, 0, z, gold(), 44, 'y')
        g.build()
        put(face_png(*tm, dict(MONEY='money', LUNCH='lunch').get(t, '')), x, z, r * 2, r * 2, y=-.056, glow=.62 if not L else .30, name='face sharp')
        words(t, x, Z(153.6), .23, emit('#ffe0a8', 1.4, 1.15) if not L else emit('#ff9a88', 1.2, .95), -.012, FIRM, None, .002)
        if t != 'LUNCH':
            with grab() as o:
                h = G('hand flat')
                y = -.075
                h.poly([(x - .010, y, z - .09), (x + .010, y, z - .09), (x + .006, y, z + .34), (x - .006, y, z + .34)], flat('#d8302a', .5))
                h.lathe([(0, -.004), (.030, -.004), (.030, .004), (0, .004)], x, y, z, flat('#d8302a', .5), 12, 'y')
                h.build()
            K.sprite('hand_' + t.lower(), 'spin', u, SY(z, -.075), o, speed=6 if t != 'MONEY' else 75)


def exchange(K):
    """the house telephone exchange: forty small lamps, one for everybody who would like to speak to somebody"""
    L = late(K)
    g = G('exchange')
    x0, x1, z0, z1 = X(622), X(718), Z(206.5), Z(161)
    wd = wood('#4a2a24', rough=.3)
    g.box(x0 - .10, x1 + .10, -.30, -.005, 0, z0 + .02, wd)
    g.box(x0 - .10, x1 + .10, -.20, -.005, z0, z1 + .10, wd)
    g.box(x0, x1, -.212, -.20, z0 + .09, z1, flat('#1c2030' if not L else '#0c0a14', .5))
    g.box(x0 - .12, x1 + .12, -.42, -.20, z0 + .0, z0 + .05, wd)      # the shelf with the keys
    g.box(x0 - .12, x1 + .12, -.24, .0, z1 + .10, z1 + .14, gold())
    r = random.Random(12)
    lit = {3, 7, 12, 16, 21, 24, 30, 38}
    P = [(x0 + .19 + (x1 - x0 - .38) * (k % 10) / 9, z1 - .20 - (k // 10) * .345) for k in range(40)]
    groups = [[] for _ in range(5)]
    for k, (x, z) in enumerate(P):
        g.lathe([(.070, -.018), (.070, .0), (.052, .0)], x, -.212, z, gold(), 14, 'y')
        g.box(x - .035, x + .035, -.217, -.212, z - .185, z - .115, gold())
        g.lathe([(0, -.008), (.020, -.008), (.020, .0)], x, -.216, z - .15, flat('#0c0c14'), 8, 'y')
        if L:
            groups[(k * 3 + k // 10) % 5].append((x, z))
        elif k in lit:
            groups[k % 2].append((x, z))
        else:
            g.ball(x, -.215, z, .050, flat('#8a8aa0' if k % 7 else '#a89a90', .15), 10, ry=.03)
    for k in range(9):                                               # cords, most of them plugged in long ago
        a, b = P[20 + (k * 7) % 20], x0 + .3 + (x1 - x0 - .6) * k / 8
        c = flat(('#a83a3a', '#3a7a5a', '#c8a050')[k % 3], .5)
        g.tube([(a[0], -.24, a[1] - .15), (a[0] + (b - a[0]) * .2, -.36, a[1] - .34), (a[0] + (b - a[0]) * .7, -.37, z0 + .10), (b, -.34, z0 + .05)], .013, c, 5)
        g.lathe([(.022, 0), (.022, .10), (.010, .13)], x0 + .3 + (x1 - x0 - .6) * ((k + .5) % 9) / 8, -.35, z0 + .05, c, 8)
    g.build()
    for i, gr in enumerate(groups):
        if not gr:
            continue
        with grab() as o:
            q = G('lamps noink')
            for x, z in gr:
                q.ball(x, -.222, z, .062 if L else .052, emit('#ff4a3c', 7, 3.4) if L else emit('#ffe4a4', 6, 2.3), 12, ry=.04)
            q.build()
            geo.light('POINT', (X(646 + 12 * i) if L else X(670), -.75, Z(180)), 4 if L else 4, RED if L else '#ffe4a4', .3)
        K.flicker(f'lamps{i}', (604, 736, 148, 214), o, 'blink', period=(1.1, 1.3, .9, 1.6, 1.2)[i] if L else (2.6, 3.7)[i], duty=.62, phase=i * .27)
        if L:
            K.glow(634 + 18 * i, 184, 46, RED, .10, link=f'lamps{i}')


def altar(K):
    L = late(K)
    screen(K, 566, 774, ms.black('#2a3048', .16), top=97, name='altar')
    g = G('altar brass')
    for u in (574, 580, 760, 766):
        g.box(X(u) - .02, X(u) + .02, -.03, -.004, .24, Z(97) - .14, gold())
    g.build()
    clocks(K)
    exchange(K)
    # pigeon holes: the same envelope for everybody
    g = G('pigeonholes')
    x0, x1 = X(588), X(613)
    z0 = Z(196)
    g.box(x0, x1, -.16, -.005, z0, z0 + 1.30, wood('#4a2a24', rough=.3))
    for i in range(3):
        for j in range(4):
            a, c = x0 + .05 + i * (x1 - x0 - .06) / 3, z0 + .05 + j * .31
            w = (x1 - x0 - .06) / 3 - .05
            g.box(a, a + w, -.166, -.160, c, c + .25, flat('#120e18'))
            if (i, j) != (1, 1):
                g.poly([(a + .03, -.172, c), (a + .15, -.172, c), (a + .17, -.172, c + .19), (a + .05, -.172, c + .19)], flat('#f0eee6', .7))
    g.poly([(x0 + .39, -.176, z0 + .36), (x0 + .56, -.176, z0 + .37), (x0 + .55, -.176, z0 + .56), (x0 + .38, -.176, z0 + .55)], flat('#ff9ab8', .7))   # one is pink
    g.build()
    # COMPLAINTS
    g = G('complaints')
    x, z = X(745), Z(170)
    g.box(x - .62, x + .62, -.05, -.004, z - .26, z + .26, gold())
    g.box(x - .40, x + .40, -.056, -.05, z - .14, z - .06, flat('#0c0a10'))
    words('COMPLAINTS', x, z + .10, .19, '#241a14', -.056, CAPS, 1.08)
    d, zz = -.34, Z(196, -.34)
    g.poly([(x - .16, -.07, z - .14), (x + .18, -.07, z - .12), (x + .15, -.16, z - .30), (x - .14, -.16, z - .33)][::-1], flat('#f6f2e4', .7))
    g.build()
    g = G('basket')
    zb = .52
    g.box(x - .34, x + .34, -.34, -.02, zb - .07, zb, wood('#4a2a24', rough=.3))
    g.lathe([(.19, 0), (.27, .42), (.285, .43), (.26, .42), (.18, .02), (0, .02)], x, -.24, zb, ms.tin('#8894b0'), 22)
    r = random.Random(3)
    for k in range(13):
        q, v = r.uniform(.02, .19), k * 2.4
        g.ball(x + q * math.cos(v), -.24 + q * math.sin(v) * .8, zb + .42 + r.uniform(0, .13), r.uniform(.05, .08), flat(('#f4f0e4', '#e8e4f0', '#f8e8c8')[k % 3], .8), 6)
    g.build()
    if not L:
        ms.slots(K, (580, 760), 218.4, 16, power=30)
        geo.light('AREA', (X(670), -1.2, 3.9), 60, '#ffe8c8', 4., (math.radians(28), 0, 0), .3)
    K.glow(670, 168, 60, '#ffe8c8' if not L else RED, .14 if not L else .20, link=None if not L else 'lamps0')


def chandelier(K):
    """frozen rain"""
    L, r = late(K), random.Random(77)
    x0, d0 = X(670), -2.4
    ztop = Z(-52, d0)
    ice = [emit('#eef4ff', 3, 1.8), emit('#cfdcff', 2, 1.15), emit('#9ab4f0', 1.2, .72), emit('#ffe2b4', 3, 1.5)] if not L else \
          [flat('#4a4468', .15), flat('#34304e', .15), flat('#8a3a48', .2), flat('#5a5478', .1)]
    with grab() as o:
        g = G('chandelier noink')
        for k, (R_, z) in enumerate(((2.35, 1.0), (1.72, .72), (1.05, .45))):
            zz = ztop - 1.0 + z - .4
            g.lathe([(R_ - .04, 0), (R_, -.03), (R_ + .03, 0), (R_, .06), (R_ - .04, 0)], x0, d0, zz, gold(), 48)
        for ring, (R_, n, low) in enumerate(((2.32, 58, 82), (1.95, 46, 90), (1.55, 38, 97), (1.12, 28, 103), (.66, 16, 108), (.2, 6, 111))):
            for i in range(n):
                v = 2 * math.pi * (i + r.random() * .7) / n
                x, y = x0 + R_ * math.cos(v), d0 + R_ * math.sin(v)
                zb = Z(low - r.uniform(0, 26 + 10 * (i % 3 == 0)), d0)
                g.tube([(x, y, zb), (x, y, ztop + .4)], .006, flat('#8a98c0' if not L else '#3a3450', .3), 3, False)
                z, k = zb, 0
                while z < ztop - .1:
                    q = r.uniform(.026, .046) * (1.35 if k == 0 else 1.)
                    m = ice[3] if r.random() < .10 else ice[min(2, int(r.random() * 1.6 + (k > 2) * .8))]
                    g.lathe([(0, -q * 2.6), (q, 0), (0, q * 1.3)], x, y, z, m, 5, smooth=False)
                    z += r.uniform(.18, .55)
                    k += 1
        g.build()
    K.sprite('chandelier', 'sway', 670, -420, o, amp=.45, speed=.32)
    if not L:
        q = geo.light('AREA', (x0, d0, Z(60, d0)), 420, '#e8eeff', 3., (0, 0, 0), 3.)
        q.visible_glossy = False
        ms.bulb(x0, d0 + .4, Z(70, d0), 160, '#eef2ff', .8)
        K.glow(670, 58, 84, '#dce8ff', .16)


# ================================================================================================= x 800..1240: three lanterns
def car(x, d, z, lit=True, who=0, note=None):
    """a round glass lift, z = its floor"""
    au, r = gold(), .86
    g = G('car')
    g.lathe([(0, -.40), (.10, -.38), (.16, -.30), (.55, -.20), (r + .02, -.02), (r + .05, .0), (r + .05, .09), (r - .02, .10), (0, .10)], x, d, z, au, 36)
    g.lathe([(r + .055, .025), (r + .062, .025), (r + .062, .065), (r + .055, .065)], x, d, z, emit('#ffe8bc', 5, 2.2) if lit else flat('#3a2c40'), 36)
    wall = emit('#f0c88a', 1.2, .92) if lit else flat('#1e1a34', .4)
    low = flat('#8a4a3a', .4) if lit else flat('#241a2c', .4)
    lo2 = emit('#a85c3c', .8, .55) if lit else low
    for k in range(10):                                              # quilted back wall
        v, w = math.pi * k / 10, math.pi * (k + 1) / 10
        for z0, z1, m in ((.10, .86, lo2), (.90, 2.34, wall if k % 2 else (emit('#ffdca4', 1.4, 1.12) if lit else wall))):
            g.poly([(x + r * math.cos(v), d + r * math.sin(v), z + z0), (x + r * math.cos(w), d + r * math.sin(w), z + z0),
                    (x + r * math.cos(w), d + r * math.sin(w), z + z1), (x + r * math.cos(v), d + r * math.sin(v), z + z1)][::-1], m)
    P = lambda v, q=r, h=0.: (x + q * math.cos(v), d + q * math.sin(v), z + h)
    g.tube([P(math.pi * k / 14, r - .04, .92) for k in range(15)], .028, au, 6)
    for v in (0, math.pi, -.62, -math.pi + .62):
        g.tube([P(v, r, .08), P(v, r, 2.36)], .026, au, 6)
    g.lathe([(r + .04, 2.34), (r + .06, 2.36), (r + .06, 2.50), (r - .10, 2.62), (.46, 2.80), (.16, 2.88), (.10, 3.02), (.03, 3.10), (0, 3.22)], x, d, z, au, 36)
    g.lathe([(r + .065, 2.38), (r + .075, 2.38), (r + .075, 2.47), (r + .065, 2.47)], x, d, z, emit('#fff0cc', 5, 2.4) if lit else flat('#3a2c40'), 36)
    g.lathe([(0, 2.33), (.60, 2.33)], x, d, z, emit('#fff4dc', 5, 2.2) if lit else flat('#2a2238'), 28)
    g.build()
    s = G('car glass noink flat')                                    # two streaks: that is how one sees that it is glass
    for a, w in ((-.52, .10), (-.36, .035)):
        s.poly([(x + a, d - r - .01, z + .3), (x + a + w, d - r - .01, z + .3), (x + a + w + .16, d - r - .01, z + 2.2), (x + a + .16, d - r - .01, z + 2.2)], glass('#ffffff', .4, .02, .5, '#fff4e0'))
    s.build()
    kw = dict(glow=.55 if lit else .10)
    if who == 1:                                                     # with a hat box and all the time in the world
        person('townc', x + .05, d - .1, z + .10, dress=3, **kw)
        b = G('hatbox')
        b.lathe([(.19, 0), (.19, .24), (.20, .24), (.20, .30), (0, .31)], x - .48, d - .25, z + .10, flat('#d8b8d0', .6), 20)
        b.build()
    elif who == 2:                                                   # two who do not know each other and never will
        person('townb', x - .34, d, z + .10, flip=True, dress=4, **kw)
        person('townd', x + .36, d - .05, z + .10, dress=5, **kw)
    if note:
        put(note, x, z + 1.38, .74, .42, y=d - r - .04, rot=-.04, glow=.35)


def lifts(K):
    L = late(K)
    d = 1.22
    t, au = ms.tin('#8c98b8'), gold()
    for i, u in enumerate(LIFTS):
        x = X(u)
        g = G('shaft')
        g.box(x - .30, x + .30, d + 1.06, d + 1.40, 0, TOPZ + 3, t)
        for s_ in (-1, 1):
            c = emit('#d8e6ff', 5, 1.9) if not L else (emit('#ff5a50', 2, .8) if i < 2 else emit('#ffe2b0', 4, 1.6))
            g.box(x + s_ * .36 - .035, x + s_ * .36 + .035, d + 1.08, d + 1.12, .2, TOPZ + 3, c)
            g.tube([(x + s_ * 1.10, d - .10, 0), (x + s_ * 1.10, d - .10, TOPZ + 3)], .038, au, 8)
            g.tube([(x + s_ * .82, d + .72, 0), (x + s_ * .82, d + .72, TOPZ + 3)], .030, t, 6)
        g.tube([(x, d + .95, 0), (x, d + .95, TOPZ + 3)], .018, flat('#2a3048'), 5)
        for z in (3.4, 7.0, 10.6):
            g.tube([(x + 1.10 * math.cos(v), d - .10 + 1.10 * math.sin(v), z) for v in (math.pi * k / 16 for k in range(17))], .045, au, 8)
        # the call post
        q = x + 1.10
        g.box(q - .10, q + .10, d - .20, d - .15, 1.18, 1.62, au)
        g.lathe([(0, -.02), (.045, -.02), (.045, 0)], q, d - .205, 1.30, emit('#ffd890', 5, 2.4) if not L or i == 2 else emit(RED, 5, 2.2), 14, 'y')
        words(str(i + 1), q, 1.49, .20, '#241a14', d - .205, FIRM)
        g.build()
        if not L or i == 2:
            ms.bulb(x, d - .9, .35, 26, '#ffe4b8', .3)
        K.glow(u, 176, 48, '#ffe6bc' if not L or i == 2 else '#ff5a50', .16 if not L else (.20 if i == 2 else .08))
    if L:                                                            # two have stopped where they were, the third has made up its mind
        car(X(LIFTS[0]), d, 4.35, False, 1)
        car(X(LIFTS[1]), d, 1.75, False, 2, paper_png((('WE ARE FINE.', HAND, 40, 30, '#2a2438'), ('ANY SOUP?', HAND, 44, 82, '#a02a2a')), '#f8f4e6', 230, 112))
        car(X(LIFTS[2]), d, .03, True, 0)
        for u, z in ((LIFTS[0], 4.35), (LIFTS[1], 1.75)):
            with grab() as o:
                g = G('red eye noink')
                g.ball(X(u), d - .60, z + 2.10, .07, emit(RED, 8, 2.6), 12)
                g.build()
                geo.light('POINT', (X(u), d - .50, z + 1.9), 26, RED, .1)
            y = SY(z, d)
            K.flicker(f'stuck{u}', (u - 42, u + 42, y - 80, y + 30), o, 'blink', period=2.2, duty=.5, phase=.4 * (u == LIFTS[1]))
        ms.bulb(X(LIFTS[2]), d - 1.3, 1.9, 90, '#ffdca8', .4)
        return
    # The lifts hang on winches: an unseen wheel (spin) whose axle is stretched into a line (squash), so that what hangs on it runs straight up and down.
    # Car and reflection hang on two winches with the same speed and start: while one climbs, the other sinks.
    for i, (u, rise, period, z0) in enumerate(((900, 300., 52., 2.25), (1040, 236., 41., 4.55), (1180, 172., 64., .03))):
        x, A, r = X(u), rise / 2, .1
        with grab() as o:
            car(x, d, z0, True, (1, 0, 2)[i])
        top = geo.bounds(o, pad=2)[2]
        K.sprite(f'car{i}', 'drift', u, 0, o, to=[0, 0], requires=NEVER)
        mid = top + 26.63 * z0 - A               # the picture's upper edge, half way up
        a0 = math.degrees(math.asin(max(-1., min(1., (top - mid) / A))))
        if i == 1:
            a0 = 180 - a0                                            # this one is on its way down
        yf = SY(0, d - .86) - 13                                     # where a reflection begins
        with grab() as o:
            y1 = yf + 26.63 * z0
            c = geo.floor_card(sink_png(), x, D(y1 + 50), 2.0, 100 / 8.652, z=.0035, glow=1., name='sink noink flat')
            c.data.materials[0] = shine(sink_png(), 1.)
        t2 = geo.bounds(o, pad=2)[2]
        K.sprite(f'sink{i}', 'drift', u, 0, o, to=[0, 0], requires=NEVER)
        m2 = t2 - 26.63 * z0 + A
        for n, y, ph in (('car', mid, 0), ('sink', m2, 180)):
            with grab() as o:
                geo.card(paper_png((), (0, 0, 0, 0), 8, 8), x, Z(120, -.4), .15, .15, y=-.4, name='winch noink flat')
            K.sprite(f'winch_{n}{i}', 'spin', u, round(y, 2), o, speed=round(360 / period, 3), squash=round(A / r, 2), turn=round(a0, 2),
                     hang=[dict(files=[f'sp_{n}{i}.webp'], count=1, r=r, phase=ph, swing=0, density=3)])


def shine(path, k=1.):
    """a soft picture made of light alone. Emission plus a clear pane: its edge is exact, without the grain a half transparent surface has"""
    m = bpy.data.materials.new('shine')
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    n = {q: t.nodes.new(q) for q in ('ShaderNodeOutputMaterial', 'ShaderNodeAddShader', 'ShaderNodeEmission', 'ShaderNodeBsdfTransparent', 'ShaderNodeTexImage', 'ShaderNodeUVMap', 'ShaderNodeInvert')}
    im = n['ShaderNodeTexImage']
    im.image, im.extension = mats.image(path), 'CLIP'
    mul = t.nodes.new('ShaderNodeMath')
    mul.operation, mul.inputs[1].default_value = 'MULTIPLY', k
    t.links.new(n['ShaderNodeUVMap'].outputs[0], im.inputs[0])
    t.links.new(im.outputs[0], n['ShaderNodeEmission'].inputs[0])
    t.links.new(im.outputs[1], mul.inputs[0])
    t.links.new(mul.outputs[0], n['ShaderNodeEmission'].inputs[1])
    t.links.new(im.outputs[1], n['ShaderNodeInvert'].inputs[1])
    t.links.new(n['ShaderNodeInvert'].outputs[0], n['ShaderNodeBsdfTransparent'].inputs[0])
    t.links.new(n['ShaderNodeEmission'].outputs[0], n['ShaderNodeAddShader'].inputs[0])
    t.links.new(n['ShaderNodeBsdfTransparent'].outputs[0], n['ShaderNodeAddShader'].inputs[1])
    t.links.new(n['ShaderNodeAddShader'].outputs[0], n['ShaderNodeOutputMaterial'].inputs[0])
    m.cycles.emission_sampling = 'NONE'
    return m


def orchid(g, x, y, z, dark=False):
    g.lathe([(.07, 0), (.10, .14), (.075, .28), (.08, .30), (.06, .30), (0, .27)], x, y, z, paint('#f4f2ee', .12, 0., 0., coat=.8), 20)
    for q, h in ((-.12, .62), (.10, .74)):
        g.tube([(x, y, z + .28), (x + q * .4, y, z + h * .8), (x + q * 1.6, y - .02, z + h)], .008, flat('#4a8a4a'), 5)
        for k in range(4):
            a, b = x + q * (.7 + k * .32), z + h * (.84 + .05 * k)
            g.ball(a, y - .025, b, .072, emit('#fff4fa', 1., .92) if not dark else flat('#5a5c80', .8), 9, rz=.056, ry=.018)
            g.ball(a, y - .045, b, .020, flat('#d8488a', .4), 7)


def waiting(K):
    L = late(K)
    y = 215.5
    d = D(y)
    for u in (970, 1110):
        ins.sofa(K, u, y, w=1.75, c='#dfe2ee', style='modern', things=False)
        g = G('orchid table')
        x = X(u) + (1.14 if u > 1000 else -1.14)
        g.lathe([(.16, 0), (.17, .02), (.03, .05), (.025, .50), (.20, .53), (.20, .56), (0, .56)], x, d + .30, 0, gold(), 24)
        orchid(g, x, d + .30, .56)
        g.build()
    g = G('do not')                                                  # a card on a perfect cushion
    x = X(1110)
    put(paper_png((('PLEASE DO.', CAPS, 60, 38, '#2a2438'), ('NOT.', CAPS, 80, 98, '#8a2a3a')), '#f8f4ea', 220, 140, '#b08a48'), x, .70, .62, .40, y=d + .10, rot=.0, glow=.22)
    # the gentleman with number 4117: only his paper breathes
    x = X(966)
    g = G('gentleman')
    tw, shoe = cloth('#4a5a7a'), flat('#20202c', .3)
    g.tube([(x - .14, d + .40, .52), (x - .16, d - .02, .54), (x - .17, d - .06, .10)], [.085, .078, .058], tw, 10)
    g.tube([(x + .14, d + .40, .54), (x + .10, d - .08, .66), (x - .16, d - .16, .60), (x - .30, d - .20, .42)], [.085, .078, .065, .05], tw, 10)
    g.ball(x - .18, d - .13, .06, .07, shoe, 10, ry=.14, rz=.055)
    g.ball(x - .34, d - .27, .40, .07, shoe, 10, ry=.13, rz=.06)
    g.ball(x, d + .42, .86, .26, tw, 16, rz=.36, ry=.20)
    g.ball(x, d + .38, 1.32, .14, flat('#e0a888', .6), 14, rz=.16)
    g.lathe([(.235, .0), (.24, .015), (.15, .03), (.15, .15), (.10, .20), (0, .17)], x, d + .38, 1.40, cloth('#5a4a42'), 24)
    g.build()
    obs = []
    for f in range(3):
        with grab() as o:
            z = 1.03 + .018 * f
            put(news_png(), x, z, .96, .67, y=d + .02, rot=.02 - .012 * f, glow=.16, name='news sharp')
            h = G('hands')
            for s_ in (-1, 1):
                h.ball(x + s_ * .47, d + .0, z - .04, .055, flat('#e0a888', .6), 9)
            h.build()
            put(paper_png((('4117', FIRM, 84, 46, '#a02a2a'),), '#fff8e0', 170, 92), x + .52, z - .16, .34, .19, y=d - .06, rot=-.15, glow=.3, name='ticket sharp')
        obs.append(o)
    frames(K, 'snore', (U(x) - 22, U(x) + 26, 166, 202), obs, 1.6, mode='pingpong')
    # NOW SERVING
    x, dd = X(970), .9
    g = G('serving')
    zc = Z(147, dd)
    for s_ in (-1, 1):
        g.tube([(x + s_ * .62, dd, TOPZ + 3), (x + s_ * .62, dd, zc + .3)], .012, gold(), 6)
    g.box(x - .86, x + .86, dd - .06, dd + .06, zc - .42, zc + .42, ms.black('#1c2032'))
    g.box(x - .89, x + .89, dd - .03, dd + .07, zc - .45, zc + .45, gold())
    g.box(x - .20, x + .20, dd - .075, dd - .06, zc - .36, zc + .09, flat('#0c0e18', .3))
    g.build()
    words('NOW SERVING', x, zc + .24, .20, emit('#f4e4c0', 2, 1.4), dd - .07, CAPS, 1.40)
    words('5' if K.state == 'serving5' else '4' if L else '3', x, zc - .135, .40, emit('#ffd070', 3, 2.0), dd - .085, FIRM)


def bucket(K):
    """behind the third column: Friday's mop, and a book"""
    g, x, d = G('bucket'), X(824), .55
    g.lathe([(.20, 0), (.26, .36), (.275, .37), (.25, .36), (.19, .03), (0, .03)], x, d, .05, paint('#d8a83a', .5, .2, .2), 22)
    for s_ in (-1, 1):
        g.ball(x + s_ * .16, d - .14, .04, .04, flat('#1c1c24'), 8)
    g.tube([(x - .06, d + .10, .30), (x - .30, d + .14, 1.95)], .022, wood('#b8884c'), 6)
    for k in range(9):
        v = k * .7
        g.tube([(x - .06 + .04 * math.cos(v), d + .10, .44), (x - .05 + .13 * math.cos(v), d - .02 + .1 * math.sin(v), .37)], .022, flat('#d8d4c8', .9), 5)
    # the paperback, open on its face, with a spoon in it
    for s_ in (-1, 1):
        g.poly([(x + .10, d - .16, .56), (x + .10 + s_ * .17, d - .24, .42), (x + .10 + s_ * .17, d - .05, .42), (x + .10, d + .03, .56)][::s_], flat('#e85a4a' if s_ < 0 else '#e8704a', .6))
    g.tube([(x + .10, d - .26, .555), (x + .10, d - .14, .57)], .010, chrome(), 5)
    g.build()


# ================================================================================================= x 1250..1440: what is not here
def spade(K):
    g, x = G('spade'), X(1284)
    z0, z1 = Z(196), Z(136)
    g.box(x - .40, x + .40, -.16, -.004, z0, z1, wood('#4a2a24', rough=.3))
    g.box(x - .34, x + .34, -.166, -.16, z0 + .34, z1 - .06, cloth('#5a2446'))
    g.build()
    g, au = G('gold spade'), metal('#ffc850', .22, 0., 0., .9)
    zc = z0 + .86
    g.slab([(x - .15, zc + .10), (x - .15, zc - .12), (x, zc - .36), (x + .15, zc - .12), (x + .15, zc + .10)], -.21, -.18, au)
    g.tube([(x, -.20, zc + .08), (x, -.20, zc + .86)], .026, au, 8)
    g.tube([(x - .10, -.20, zc + .98), (x - .10, -.20, zc + .92), (x, -.20, zc + .84), (x + .10, -.20, zc + .92), (x + .10, -.20, zc + .98), (x - .10, -.20, zc + .98)], .020, au, 6)
    g.build()
    put(paper_png((('GOLDEN SPADE', CAPS, 54, 32, '#241a14'), ('USED ONCE.', CAPS, 60, 88, '#241a14')), '#d8b060', 230, 120), x, z0 + .17, .66, .30, y=-.170, glow=.15)
    if not late(K):
        ms.bulb(x, -.75, z1 - .5, 26, '#ffe6bc', .1)


def hatch(K):
    L, u, x = late(K), 1400, X(1400)
    a, b, z0, z1 = X(1375), X(1425), Z(177), Z(136)
    da, db, dz = X(1382), X(1418), Z(183)
    screen(K, 1252, 1500, white1(), [(a, b, z0, z1), (da, db, 0, dz)], name='east screen')
    # the kitchen passage behind it
    g = G('hatch room')
    lit = roomwall('#e09a5a', KITCHEN, 1.0, .4, 3.2)
    A, B = X(1352), X(1455)
    g.quad(A, B, 0, 3.08, 2.6, lit)
    g.box(A - .1, A, .8, 2.6, 0, 3.08, lit)
    g.box(B, B + .1, .8, 2.6, 0, 3.08, lit)
    g.box(A - .1, B + .1, .8, 2.7, 3.08, 3.14, flat('#5a3a2a'))
    g.quadz(A, B, .3, 2.6, .01, checker('#8a3a30', '#e0c8a0', .5))
    for k in range(6):                                               # copper on a rail
        q, zz = A + .5 + k * .52, 2.62
        rr = (.17, .22, .14, .20, .25, .15)[k]
        g.tube([(q, 2.42, zz), (q, 2.42, zz - .20)], .014, iron(), 5)
        g.lathe([(0, -.05), (rr, -.05), (rr + .01, 0), (rr - .01, .0)], q, 2.40, zz - .22 - rr, copper(), 22, 'y')
    g.tube([(A, 2.42, 2.64), (B, 2.42, 2.64)], .020, iron(), 6)
    g.box(A + .3, B - .2, 1.9, 2.5, 0, .92, metal('#b8c0c8', .3, 0., .2))
    for q, h in ((A + 1.0, .34), (A + 1.7, .44), (A + 2.6, .30)):
        g.lathe([(.22, 0), (.23, h), (.25, h + .01), (.22, h + .03), (.03, h + .05), (.03, h + .10), (0, h + .10)], q, 2.15, .92, copper(), 22)
    g.build()
    a1 = geo.light('POINT', (x - .2, 1.5, 2.55), 130, '#ffb468', .2)
    a2 = geo.light('AREA', (x, .42, 1.95), 46, '#ffb878', 1.2, (math.radians(-72), 0, 0), .8)      # falls out into the cold
    o = geo.light('SPOT', (x, .9, 2.6), 520, '#ffa858', .3)
    o.data.spot_size, o.data.spot_blend = 1.0, .8
    geo.aim(o, (x - .4, -2.6, 0))
    for q in (a1, a2, o):                                            # the floor mirrors the hatch, not its lamps
        q.visible_glossy = False
    # somebody has knocked it through one night: bricks where the marble came off
    r = random.Random(9)
    g = G('broken edge')
    P = []
    for k in range(26):
        v = 2 * math.pi * k / 26
        c, s = math.cos(v), math.sin(v)
        q = 1 / max(abs(c) / ((b - a) / 2 + .10), abs(s) / ((z1 - z0) / 2 + .10))
        f = r.uniform(1.02, 1.30)
        P.append((((a + b) / 2 + c * q, (z0 + z1) / 2 + s * q), ((a + b) / 2 + c * q * f, (z0 + z1) / 2 + s * q * f)))
    bk = brick('#b8604a', '#8a3f36', grime=.4)
    for (i0, o0), (i1, o1) in zip(P, P[1:] + P[:1]):
        g.poly([(i0[0], -.008, i0[1]), (o0[0], -.008, o0[1]), (o1[0], -.008, o1[1]), (i1[0], -.008, i1[1])], bk)
    g.build()
    q = geo.light('AREA', (X(1330), -3.4, 3.4), 150 if not L else 60, '#fff0dc' if not L else '#ffb890', 3.4, (math.radians(62), 0, 0), .6)      # the wall itself
    q.visible_glossy = False
    # a frame out of four boards, none of them level
    g, wd = G('hatch frame'), paint('#3f7a5a', .6, .6, .4, '#a8845a')
    c = lambda p, q, w: g.slab([(p[0] - w[0], p[1] - w[1]), (q[0] - w[0], q[1] - w[1]), (q[0] + w[0], q[1] + w[1]), (p[0] + w[0], p[1] + w[1])], -.10, -.014, wd)
    c((a - .02, z0 - .06), (a + .05, z1 + .02), (.09, 0))
    c((b + .06, z0 + .02), (b - .02, z1 + .12), (.09, 0))
    c((a - .12, z1 + .02), (b + .14, z1 + .14), (0, .09))
    g.box(a - .22, b + .24, -.46, -.0, z0 - .08, z0 - .02, wood('#b8844e'))
    g.build()
    # the shutter, propped up with a wooden spoon
    g = G('shutter')
    g.poly([(a - .05, -.10, z1 + .10), (b + .06, -.10, z1 + .21), (b + .10, -.86, z1 + .46), (a - .08, -.86, z1 + .32)], wood('#4a8a66', rough=.6))
    g.poly([(a - .05, -.11, z1 + .07), (b + .06, -.11, z1 + .18), (b + .10, -.87, z1 + .43), (a - .08, -.87, z1 + .29)][::-1], wood('#4a8a66', rough=.6))
    g.poly([(a - .08, -.87, z1 + .29), (b + .10, -.87, z1 + .43), (b + .10, -.86, z1 + .46), (a - .08, -.86, z1 + .32)], wood('#6aa880'))
    g.tube([(b + .03, -.38, z0), (b + .06, -.72, z1 + .37)], .018, wood('#d8a868'), 6)
    ms.soup_tin(g, a - .06, -.33, z0 - .02, 0)
    for k, q in enumerate((.52, .92, 1.32)):                         # three bowls, all chipped
        g.lathe([(.06, 0), (.10, .03), (.155, .11), (.145, .11), (.09, .04), (0, .035)], a + q, -.28, z0 - .02, flat(('#e8e0cc', '#c8d8dc', '#e8d0b0')[k], .3), 20)
        g.lathe([(0, .092), (.138, .095)], a + q, -.28, z0 - .02, flat('#e08a3a', .3), 18)
    g.build()
    # order slips on a string
    for k in range(3):
        q, zz = a + .42 + k * .42, z1 - .02 + k * .025
        with grab() as o:
            put(paper_png((('SOUP', HAND, 60, 36, '#2a2438'), (('x 2', 'x 1', 'x 40')[k], HAND, 60, 96, '#a02a2a')), ('#fff6d8', '#ffe6e0', '#e8f4e0')[k], 130, 132), q, zz - .20, .27, .28, y=-.13, rot=(-.06, .04, -.03)[k], glow=.3)
        K.sprite(f'slip{k}', 'sway', U(q), SY(zz - .04, -.13), o, amp=(4, 3, 5)[k], speed=(1.0, .8, 1.2)[k])
    g = G('string')
    g.tube([(a, -.12, z1 + .02), ((a + b) / 2, -.12, z1 - .02), (b, -.12, z1 + .10)], .010, flat('#e8d8b0'), 5)
    # half a door under it, for whoever has to run
    g.box(da + .02, db - .02, .03, .07, .06, dz - .05, paint('#3f7a5a', .6, .5, .5, '#a8845a'))
    g.box(da + .06, db - .06, .018, .03, .08, .40, metal('#c8a05a', .4, .1, .4))
    g.box(da - .06, da + .02, -.03, .05, 0, dz + .0, wood('#7a5234', along='z'))
    g.box(db - .02, db + .06, -.03, .05, 0, dz + .0, wood('#7a5234', along='z'))
    g.build()
    put(paper_png((('MIND YOUR', HAND, 40, 28, '#f4ecd8'), ('KNEES', HAND, 60, 82, '#f4ecd8')), (0, 0, 0, 0), 220, 120), x, .78, .84, .46, y=.02, glow=.2)
    words('THANK YOU FOR YOUR PATIENCE', X(1311), Z(122), .34, '#26304e', -.012, FIRM, 3.9)
    # the printed plate, and the pencil under it
    px, pz = X(1343), Z(146)
    put(paper_png((('THIS HATCH', FIRM, 54, 34, '#e8ecf6'), ('IS NOT HERE.', FIRM, 54, 92, '#e8ecf6')), '#2a3048', 300, 126, '#c8a05a'), px, pz, 1.42, .60, y=-.03, glow=.25)
    put(paper_png((("SOUP'S ON", HAND, 54, 36, '#4a4438'),), '#fff4d4', 240, 74), px + .10, pz - .52, 1.0, .31, y=-.035, rot=.05, glow=.25)
    if not L:
        living('cook', 'townd', x + .35, 1.1, .02, wait=[2, 6], dress=2, clip=(1378, 1423, 137, 178))
    K.add_ambient('steam', 1400, 170, w=34, h=10, rate=1.6)
    K.glow(1400, 162, 44, KITCHEN, .24, 'flame')
    K.glow(1396, 236, 50, KITCHEN, .10)


# ================================================================================================= up in the gallery, and nearer than everybody
def upstairs(K):
    if late(K):
        return
    z, d = 3.4, 4.35
    living('leaner', 'towna', X(462), d, z, wait=[5, 14], dress=4)
    living('tray', 'townb', X(1318), d, z, wait=[3, 9], dress=6, flip=True)
    with grab() as o:                                                # it takes a minute to come down, like everything here
        g = G('plane noink flat')
        x, y, q = X(480), -1., Z(62, -1.)
        g.poly([(x - .22, y, q + .05), (x + .24, y, q - .03), (x - .16, y, q - .03)], flat('#f4f6ff', .8))
        g.poly([(x - .22, y - .01, q + .05), (x + .24, y - .01, q - .03), (x - .26, y - .01, q + .10)], flat('#c8d0ea', .8))
        g.build()
    K.sprite('plane', 'drift', 480, 62, o, to=[330, 96], mode='pass', speed=17, wait=[9, 20], bob=[4., 2.6, 9])


def front(K):
    d = D(396)
    dk, au = flat('#1a1e34', .5), flat('#6a5a3c', .4)
    with grab() as o:                                                # two rope posts
        g = G('fg rope')
        for u in (1000, 1090):
            g.lathe([(.34, 0), (.35, .05), (.08, .14), (.05, .2), (.05, 1.4), (.11, 1.45), (.11, 1.6), (.06, 1.65), (.11, 1.76), (0, 1.88)], X(u), d, 0, au, 24)
        g.tube([(X(1000) + 3.21 * k / 16, d - .05, 1.52 - .62 * (1 - (k / 8 - 1) ** 2)) for k in range(17)], .085, flat('#4a2036', .8), 10)
        g.build()
    K.front('rope', [(1045, 396)], o, parallax=1.2, soft=.5)
    with grab() as o:                                                # a pile of very good luggage, and one that is not
        g = G('fg luggage')
        x, tan, strap, brs = X(118), flat('#8a5a3c', .7), flat('#3a2430', .7), flat('#d8a850', .4)

        def case(a, b, z0, z1, m, r=.10):                            # a suitcase with round corners
            pts = []
            for cx, cz, t0 in ((b - r, z1 - r, 0), (a + r, z1 - r, 1), (a + r, z0 + r, 2), (b - r, z0 + r, 3)):
                pts += [(cx + r * math.cos((t0 + k / 5) * math.pi / 2), cz + r * math.sin((t0 + k / 5) * math.pi / 2)) for k in range(6)]
            g.slab(pts, d, d + .5, m)
        case(x - 1.02, x + .98, .0, .62, flat('#3c4a78', .6), .12)    # flat, and very good
        for q in (-.62, .56):
            g.box(x + q - .05, x + q + .05, d - .015, d, .0, .625, strap)
            g.box(x + q - .07, x + q + .07, d - .03, d - .015, .28, .40, brs)
        case(x - .72, x + .60, .64, 1.42, tan, .15)                   # upright, with a handle, and with the number of whoever waits here
        for q in (-.66, .54):
            for z in (.70, 1.36):
                g.ball(x + q, d - .01, z, .075, brs, 10)
        for q in (-.40, .28):
            g.box(x + q - .035, x + q + .035, d - .015, d, .64, 1.42, strap)
        g.tube([(x - .28, d - .02, 1.42), (x - .24, d - .02, 1.60), (x + .12, d - .02, 1.60), (x + .16, d - .02, 1.42)], .042, strap, 8)
        g.tube([(x + .10, d - .03, 1.58), (x + .30, d - .04, 1.34)], .012, flat('#e8dcc0'), 5)
        g.build()
        geo.card(paper_png((('4117', CAPS, 78, 62, '#2a2438'),), '#fff6e0', 190, 118), x + .36, 1.17, .56, .35, y=d - .05, rot=-.10, glow=.55, name='card sharp')
    K.front('luggage', [(118, 396)], o, parallax=1.2, soft=.3)


def build(K):
    with own(K, 1):
        floor(K)
        nave(K)
        gallery(K, 262, 804, 3)
        gallery(K, 1238, 1560, 4)
    with own(K, 2):
        front_glass(K)
    with own(K, 3):
        founders(K)
    with own(K, 4):
        altar(K)
        chandelier(K)
    with own(K, 5):
        lifts(K)
        waiting(K)
        bucket(K)
    with own(K, 6):
        hatch(K)
        spade(K)
        upstairs(K)
    for u in (290, 545, 795, 1240):
        column(K, u)
    for u in (970, 1110):
        column(K, u, 4.3, .34, True)
    with own(K, 7):
        front(K)
    with own(K, 8):
        queue(K)
    uptown.pier_open(K)
    K.add_ambient('dust_motes', 1040, 130, w=420, h=160, rate=1.2)
