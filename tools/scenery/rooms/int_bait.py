"""Bait & Tackle: dry, small, smells of chowder. Gus hides here from the people who took his switch house, in the shop of his brother.

The picture: a shop like the belly of a boat. Ribs and beams arch overhead, a fishing net hangs under them like a sky with glass floats for
stars. On the left the storm looks in through a half shuttered window, cold and blue; on the right the stove glows; between them one lamp
over the counter, and under the lamp the photograph.
The light: cold from the window, warm from the stove and the lamp over the counter.

Small stories
* The photograph: two brothers on a red boat. One is Gus, laughing. The other holds the fish of his life in front of his own face.
* What is left of that boat: her name board over the stove, RED LADY, and one oar in the corner.
* WALTER. NOT BAIT. He has a tank of his own.
* The hull paint on its shelf: SALT LAUGHS AT THE OTHER STUFF.
* RATS, scrubbed off the boards by the door, and still to be read. The back door has three bolts.
* The shutters: half closed while Greyline's patrols go by. shutters_open: "First night all year I've left the shutters open." """
import math
import random

from PIL import Image, ImageDraw

from kit import art2d
from kit import inside as ins
from kit import shopfit as sf
from kit import works as wk
from kit.arch import *
from scn import geo, sprites
from scn.all import *

FOOT = 196.
PREVIEW = ['nico', 'gus', 'kiki', 'townb', 'grays_heavy']
LOOK = dict(ins.LOOKS['warm'], exposure=1.24, shadow_tint='#16384a', light_tint='#ffcc88', tint=.13, bloom=.55)
META = dict(rim=dict(color='#ffd8a8', dir=[.4, .8], strength=.42), cast_shadow=dict(dir=[-.20, .28], alpha=.16),
            grade=dict(lift='#080f12', gain='#fbfaf0', saturation=1.0, contrast=1.02, vignette=.22))
LIGHTMAP = dict(level=.88, floor=.62, tint=(1.01, 1., .97))
STATES = dict(shutters_open=dict(region=(0, 170, 22, 160), requires='boss_sabine'))
MARK, BEBAS, SLAB, RYE = 'PermanentMarker-Regular.ttf', 'BebasNeue-Regular.ttf', 'AlfaSlabOne-Regular.ttf', 'Rye-Regular.ttf'
INK, CREAM, RED = '#241c1a', '#efe4c8', '#b8322a'


def light(K):
    ins.light(K, 'warm', floor=1.12, wall=1.0, high=2.6, pools=[(70, .35), (205, .75), (330, .8), (470, .8), (590, .9)])
    geo.light('AREA', (X(84), -1.5, 3.3), 170, '#a8d8ec', 2.4, (math.radians(-24), 0, 0), 1.4)                        # the storm comes in as light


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
    """hangs a picture `out` metres in front of the wall"""
    return geo.card(path, X(u), Z(y, -out), w, h, y=-out, rot=rot, glow=glow, name=name, **k)


# ================================================================================================= pictures
@art2d.cached
def paper_png(lines, bg='#f4ecd8', w=200, h=150, border=None):
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    for t, f, s, y, c in lines:
        d.text((w / 2, y), t, font=art2d.fit(d, t, f, w * .90, s), fill=c, anchor='mm')
    if border:
        d.rectangle((3, 3, w - 4, h - 4), outline=border, width=5)
    return im


@art2d.cached
def brothers_png(w=560, h=400):
    """two brothers on a red boat. We only ever get to see one of them"""
    im = Image.new('RGBA', (w, h), '#e8c890')
    d = ImageDraw.Draw(im)
    for y in range(220):                                                             # an evening long ago
        t = y / 220
        d.line((0, y, w, y), fill=(int(150 + 98 * t), int(196 + 20 * t), int(196 - 50 * t)))
    d.ellipse((420, 120, 500, 200), fill='#fff0c0')
    d.rectangle((0, 200, w, h), fill='#4f97a0')
    r = random.Random(6)
    for _ in range(60):
        x, y = r.uniform(0, w), r.uniform(206, h)
        d.line((x, y, x + r.uniform(16, 50), y), fill='#8ac4bc' if r.random() < .7 else '#fbe8b0', width=4)
    d.rectangle((286, 30, 296, 300), fill='#7a4a30')                                  # mast and a scrap of sail
    d.polygon([(286, 40), (286, 200), (232, 200)], fill='#f0e2c4')

    def man(anim, i, x, flip):
        f, ox, oy = sprites.frame('gus', anim, i)
        f = f.crop(f.getbbox())
        q = 250 / f.height
        f = f.resize((int(f.width * q), 250), Image.LANCZOS)
        if flip:
            f = f.transpose(Image.FLIP_LEFT_RIGHT)
        im.alpha_composite(f, (int(x - f.width / 2), 78))
    man('talk', 0, 176, False)
    x = 392                                                                          # the other one: blue jersey, two hands, one fish
    d.rounded_rectangle((x - 48, 172, x + 48, 330), 26, fill='#33567a')
    for sd in (-1, 1):
        d.line((x + sd * 42, 196, x + sd * 74, 152), fill='#2c4c6e', width=26)
        d.ellipse((x + sd * 78 - 16, 122, x + sd * 78 + 16, 156), fill='#e0a880')
    d.ellipse((x - 34, 84, x + 34, 164), fill='#e0a880')
    d.pieslice((x - 36, 52, x + 36, 140), 180, 360, fill='#e8b83c')                   # his hat, over the fish
    d.ellipse((x - 60, 88, x + 60, 106), fill='#d8a02c')
    d.polygon([(x - 24, 164), (x + 24, 164), (x + 14, 196), (x - 14, 196)], fill='#e0a880')
    d.polygon([(x + 96, 132), (x + 146, 96), (x + 134, 134), (x + 148, 176)], fill='#5a8a7a')
    d.ellipse((x - 118, 98, x + 112, 172), fill='#5a9a84')
    d.chord((x - 118, 98, x + 112, 172), 10, 170, fill='#e8dcb0')
    d.polygon([(x - 20, 102), (x + 10, 78), (x + 40, 104)], fill='#d8803a')
    d.ellipse((x - 92, 112, x - 68, 136), fill='#fff8e8')
    d.ellipse((x - 84, 118, x - 74, 128), fill='#1c1a1c')
    d.arc((x - 122, 128, x - 84, 156), 300, 80, fill='#2a4a40', width=5)
    for sd in (-1, 1):                                                               # his hands around it
        for j in range(4):
            d.ellipse((x + sd * 66 - 20 + j * 10, 142 - (j % 2) * 3, x + sd * 66 - 8 + j * 10, 168), fill='#e8b48c', outline='#8a5a44', width=2)
    d.polygon([(20, 292), (w - 6, 268), (w - 60, 382), (84, 382)], fill='#c8382c')    # the boat
    d.polygon([(20, 292), (w - 6, 268), (w - 10, 284), (26, 308)], fill='#f0e0c0')
    d.text((292, 342), 'RED LADY', font=art2d.font(SLAB, 46), fill='#f8ead0', anchor='mm')
    a = Image.new('RGBA', (w, h), (232, 180, 110, 34))
    im.alpha_composite(a)
    return im


@art2d.cached
def rats_png(w=240, h=130):
    """a tag that somebody has scrubbed for an hour"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d, r = ImageDraw.Draw(im), random.Random(9)
    for k in range(26):
        x, y = r.uniform(0, w), r.uniform(10, h - 10)
        d.line((x - 40, y + 12, x + 40, y - 12), fill=(196, 204, 186, 34), width=16)
    d.text((w / 2, h / 2), 'RATS', font=art2d.font(MARK, 92), fill=(116, 44, 40, 190), anchor='mm')
    for k in range(20):
        x, y = r.uniform(10, w - 10), r.uniform(20, h - 20)
        d.line((x - 26, y + 9, x + 26, y - 9), fill=(150, 160, 142, 90), width=7)
    return im


@art2d.cached
def outline_png(kind, name, w=360, h=150):
    """the shop's custom: a big one is laid on the boards and drawn round in chalk"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d, r = ImageDraw.Draw(im), random.Random(len(name))
    c = (236, 232, 214, 225)
    n = 60
    up = lambda t: math.sin(math.pi * t) ** .7 * (1 - .35 * t)
    k = (.36, .46, .30)[kind]
    x = lambda t: 10 + t * (w - 78)
    top = [(x(i / n), h * .56 - h * k * up(i / n) + r.uniform(-1, 1)) for i in range(n + 1)]
    bot = [(x(i / n), h * .56 + h * k * .8 * up(i / n) + r.uniform(-1, 1)) for i in range(n + 1)]
    tail = [top[-1], (w - 14, h * .20), (w - 34, h * .56), (w - 14, h * .92), bot[-1]]
    for q in (top, bot, tail):
        for j in range(2):
            d.line([(a + j, b + j) for a, b in q], fill=c, width=5, joint='curve')
    d.ellipse((42, h * .44, 54, h * .44 + 12), outline=c, width=4)
    d.text((w * .47, h * .57), name, font=art2d.fit(d, name, MARK, w * .56, 44), fill=c, anchor='mm')
    return im


@art2d.cached
def compass_png(w=900, h=900):
    """painted on the deck long ago, walked on ever since: every point of it leads to the stove"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d, c = ImageDraw.Draw(im), w / 2
    a, b = (226, 204, 156, 120), (60, 40, 32, 120)
    d.ellipse((30, 30, w - 30, h - 30), outline=a, width=16)
    d.ellipse((110, 110, w - 110, h - 110), outline=b, width=8)
    for i in range(16):
        t = math.pi * i / 8
        L, q = ((400, 60) if i % 4 == 0 else (290, 44) if i % 2 == 0 else (0, 0))
        if not L:
            continue
        tip = (c + L * math.sin(t), c - L * math.cos(t))
        for sd in (-1, 1):
            e = (c + q * 1.3 * math.sin(t + sd * math.pi / 4), c - q * 1.3 * math.cos(t + sd * math.pi / 4))
            d.polygon([(c, c), e, tip], fill=a if sd > 0 else b)
    r, m = random.Random(4), Image.new('L', (w, h), 255)
    e = ImageDraw.Draw(m)
    for _ in range(420):                                                             # soles
        x, y, s = r.uniform(0, w), r.uniform(0, h), r.uniform(8, 60)
        e.ellipse((x - s * 1.8, y - s * .5, x + s * 1.8, y + s * .5), fill=r.randrange(60, 220))
    m = m.filter(__import__('PIL.ImageFilter', fromlist=['x']).GaussianBlur(9))
    im.putalpha(Image.composite(im.getchannel('A'), Image.new('L', (w, h), 0), m))
    return im


# ================================================================================================= the shell
def shell(K):
    r = ins.Room(K, wall=wood('#74867c', .5, .6, .6, along='z'), upper=wood('#66705f', .5, .6, .6, along='z'), dado='planks', dado_c='#6a5640', dado_y=160,
                 trim='#4e3c2c', rail='wood', rail_y=30, post='post')
    r.door(618, w=.86, h=2.1, style='bolted', color='#6a4a34', lit=None)
    r.done()
    ins.floor(K, ins.boards('#7e6248', w=.50, worn=.6, dark=.68, tone=.35), wear=.12, wear_c='#e0cca0')
    ins.doormat(K)
    geo.floor_card(compass_png(), X(300), D(300), X(170), 5.6, z=.004, rough=.7, fade=.15, name='floor noink flat')
    for u, y, w, h in ((86, 334, 60, 10), (118, 322, 40, 7)):                          # sand from many soles
        geo.floor_card(art2d.splat(1, '#c8ae7c'), X(u), D(y), X(w), h / 8.65, z=.005, fade=.55, name='sand noink flat')
    g, r = G('dropped noink'), random.Random(31)
    for _ in range(26):                                                                # corks, split shot, a bent hook: nobody sweeps under a net
        u, y = r.uniform(150, 620), r.choice((r.uniform(228, 236), r.uniform(300, 344)))
        g.ball(X(u), D(y), .02, r.uniform(.018, .035), flat(r.choice(('#a87848', '#8a8a84', '#b04a34', '#c8b088')), .8), 7)
    g.build()
    # ribs of the hull and the beams they carry
    g = G('ribs')
    W, W2 = wood('#5e4630', .55, .6, .7, along='z'), wood('#543e2c', .55, .6, .7, along='x')
    for u in (266, 541):
        x = X(u)
        pts = [(-.10, 1.9), (-.13, 3.6), (-.24, 4.6), (-.55, 5.5), (-1.1, 6.3), (-1.9, 6.9)]
        for (a, za), (b, zb) in zip(pts, pts[1:]):
            g.poly([(x - .09, a, za), (x + .09, a, za), (x + .09, b, zb), (x - .09, b, zb)], W)
            for sx in (-.09, .09):
                g.poly([(x + sx, a, za), (x + sx, b, zb), (x + sx, b + .16, zb), (x + sx, a + .10, za)], W)
        g.box(x - .11, x + .11, -.16, -.001, 1.80, 1.92, W)
    for d, y in ((-1.3, -4), (-.62, 18)):
        g.box(X(-10), X(650), d - .1, d + .1, Z(y, d), Z(y, d) + .2, W2)
    g.build()


# ================================================================================================= x 0..150: the window on the storm
def window(K):
    op = K.state == 'shutters_open'
    with own(K, 21):
        sf.storm_window(K, 30, 130, 41, 106, name='storm_open' if op else 'storm', power=50)
    g, P, I = G('shutters'), paint('#3f6a66', .55, .6, .7, under='#8a7a5c'), iron()
    z0, z1, L = Z(107.5), Z(39), .84
    for sd, xh in ((-1, X(30) - .13), (1, X(130) + .13)):
        n0 = len(g.v)
        a, b = (xh - L, xh) if sd < 0 else (xh, xh + L)                                # built folded back flat on the wall
        for k in range(4):
            p = a + (b - a) * k / 4
            g.box(p + .006, p + (b - a) / 4 - .006, -.155, -.12, z0, z1, P)
        for z in (z0 + .30, z1 - .38):
            g.box(a + .03, b - .03, -.185, -.155, z, z + .10, P)
            g.box(min(xh, xh + sd * .30), max(xh, xh + sd * .30), -.20, -.185, z + .03, z + .07, I)
        c = (a + b) / 2                                                               # a heart sawn into each: the brother is a soft man
        g.slab([(c + .085 * math.sin(t) ** 3 * 1.05, (z0 + z1) / 2 + .16 + .075 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 13) for t in (2 * math.pi - k * math.pi / 10 for k in range(20))],
               -.160, -.156, flat('#9cc4c8' if not op else '#20302e', .8))
        if not op:
            g.turn(-math.radians(138) * sd, xh, -.13, n0)
    if op:                                                                            # the bar that kept them shut stands in the corner
        g.box(X(137), X(137) + .08, -.10, -.03, 1.72, 2.05, wood('#8a6a44'))
    g.build()
    K.glow(80, 74, 70 if op else 54, '#a8d0dc', .20 if op else .12, **({'requires': 'boss_sabine'} if op else {'unless': 'boss_sabine'}))


def left(K):
    # one oar of the Red Lady and a boat hook in the corner
    g, W = G('oar'), wood('#a87a4a', .5, .5, .5, along='z')
    x, y = X(17), -.32
    g.tube([(x, y, .72), (x + .04, -.06, 3.95)], .034, W, 8)
    g.box(x - .10, x + .10, y - .03, y + .02, .02, .78, paint('#b8382c', .45, .6, .6, under='#a87a4a'))
    g.tube([(X(9), -.26, .02), (X(8), -.06, 3.4)], .022, W, 6)
    g.tube([(X(8), -.06, 3.4), (X(8) + .10, -.06, 3.62), (X(8) + .18, -.06, 3.45)], .018, iron(), 6)
    g.build()
    put(rats_png(), 41, 156, .92, .50, .012, .02, 0., name='tag noink')
    # the paint that does not peel
    g, z, WD = G('paint shelf'), Z(141), wood('#8a7450', .5, .5, .6)
    x0, x1 = X(62), X(130)
    g.box(x0, x1, -.34, 0, z - .04, z, WD)
    for a in (x0 + .15, x1 - .18):
        g.prism([(-.28, z - .04), (0, z - .24), (0, z - .04)], a, a + .03, iron())
    for i, (c, k) in enumerate((('#b8322a', 1.), ('#b8322a', 1.), ('#2f6a8a', .8), ('#e8dcc0', 1.), ('#3f7a5c', .8), ('#d8a038', .9))):
        a = x0 + .20 + i * .39
        g.lathe([(.145 * k, 0), (.145 * k, .29 * k), (.152 * k, .30 * k), (.13 * k, .31 * k), (0, .305 * k)], a, -.18, z, galv(), 18)
        g.lathe([(.149 * k, .04), (.149 * k, .23 * k)], a, -.18, z, flat(c, .5), 18)
    g.build()
    put(paper_png((('HULL PAINT', SLAB, 60, 40, RED), ('SALT LAUGHS AT THE OTHER STUFF', BEBAS, 44, 96, INK)), '#efe4c8', 430, 132), 96, 150.5, 1.50, .43, .05)
    wk.lightpool(118, 258, 92, 30, '#b8e0ee', .20, 26, 3)
    sf.outboard(K, 62)
    sf.oilskins(K, 156)


# ================================================================================================= x 150..310: rods, worms, weather
def rods(K):
    sf.rod_rack(K, 158, 236, 38, 136)
    sf.worm_fridge(K, 188)
    sf.barometer(K, 247, 96)
    sf.lure_board(K, 278, 356, 98, 138)
    g, z = G('jar shelf'), 1.18
    g.box(X(278), X(358), -.40, 0, z - .04, z, wood('#8a7450', .5, .5, .6))
    for a in (286, 346):
        g.prism([(-.30, z - .04), (0, z - .24), (0, z - .04)], X(a), X(a) + .04, iron())
    g.build()
    sf.tackle_jars(K, 280, 340, z)
    sf.note(K, 248, 150, 'IT WAS|THIS BIG', .62, rot=.05)
    ins.crates(K, 294, 226, 3, words=('PIER 9', 'EMPTIES', 'SQUID (OLD)'))
    # rods for sale that have a past
    g, x, y = G('used rods'), X(212), -.45
    g.lathe([(.17, 0), (.20, .42), (.21, .43), (.18, .42), (.15, .03), (0, .03)], x, y, 0, galv(), 20)
    for i, (dx, h, c) in enumerate(((-.36, 1.55, '#b8703a'), (-.16, 1.9, '#3a5a6a'), (.05, 1.7, '#8a3a2c'), (.22, 1.4, '#4a6a4a'), (.40, 1.2, '#c8a050'))):
        g.tube([(x + dx * .25, y, .1), (x + dx, y + .12, h)], [.022, .007], flat(c, .4), 6)
        g.lathe([(.05, -.03), (.05, .03), (0, .03)], x + dx * .55 - .05, y - .02, h * .42, metal('#a8a49c', .3, .2, .3), 12, 'y')
    g.build()
    sf.note(K, 212, 218, 'BROKEN ONLY|ONCE  2.00', .50, d=-.66, pin=None)


# ================================================================================================= x 310..530: the counter and what hangs over it
def counter(K):
    # the photograph, under its own lamp, on the one bare piece of wall
    x, z, w, h = X(400), Z(127), 1.40, 1.0
    g = G('photo frame')
    for a, b, c, e in ((x - w / 2 - .07, x + w / 2 + .07, z + h / 2, z + h / 2 + .07), (x - w / 2 - .07, x + w / 2 + .07, z - h / 2 - .07, z - h / 2), (x - w / 2 - .07, x - w / 2, z - h / 2, z + h / 2), (x + w / 2, x + w / 2 + .07, z - h / 2, z + h / 2)):
        g.box(a, b, -.06, 0, c, e, wood('#8a5a34', rough=.35))
    g.box(x - w / 2, x + w / 2, -.02, 0, z - h / 2, z + h / 2, flat('#efe6d0'))
    g.box(x - .20, x + .20, -.075, -.06, z - h / 2 - .055, z - h / 2 - .015, brass())
    g.tube([(x, 0, z + h / 2 + .20), (x, -.26, z + h / 2 + .24), (x, -.30, z + h / 2 + .16)], .014, brass(), 6)
    g.tube([(x - .22, -.31, z + h / 2 + .15), (x + .22, -.31, z + h / 2 + .15)], .035, brass(), 10)
    g.build()
    put(brothers_png(), 400, 127, w, h, .024, 0., .32)
    geo.light('AREA', (x, -.42, z + h / 2 + .12), 7, '#ffdca8', .5, (math.radians(28), 0, 0), .06)
    K.glow(400, 126, 26, '#ffdca8', .12)
    # the sign: it was cut for outside, then it rained
    g = G('shop sign')
    g.box(X(394), X(516), -.09, -.01, Z(99), Z(80), paint('#2f5a5e', .5, .5, .6, under='#8a7450'))
    g.box(X(393), X(517), -.10, -.008, Z(80) - .01, Z(80) + .05, wood('#8a5a34'))
    g.box(X(393), X(517), -.10, -.008, Z(99) - .05, Z(99) + .01, wood('#8a5a34'))
    g.build()
    text('BAIT & TACKLE', X(455), Z(89.5), .44, flat('#f0dca8', .5), RYE, y=-.10, ext=.02, width=3.9, name='text sharp')
    sf.surprised_fish(K, 474, 50)
    pipe(K)
    sf.bait_tanks(K, 438, 526)
    # one lamp over the counter, and a small one by the till
    ins.pendant(K, 372, 72, d=-1.6, c='#b8402e', r=.36, power=150, name='shoplamp')
    K.glow(372, 78, 44, '#ffd8a0', .18)
    ins.pendant(K, 206, 34, d=-1.5, c='#3f6a66', power=110)
    K.glow(206, 40, 34, '#ffd8a0', .12)
    # the big ones, drawn round in chalk
    for kind, name, u, y, w, rot in ((0, 'EMIL 14 LB', 458, 111, 1.5, .03), (1, 'ROSA 22 LB', 492, 127, 1.6, -.04), (2, 'GUS 3 OZ', 451, 130, .95, -.02)):
        put(outline_png(kind, name), u, y, w, w * 150 / 360, .012, rot, .25, name='chalk noink sharp')


def pipe(K):
    """the fish on the wall smokes a pipe, somebody thought it would calm him down"""
    x, y, z = X(505), -.34, Z(53.5, -.3)
    g = G('pipe')
    g.tube([(x - .06, y + .08, z + .03), (x + .06, y - .02, z - .02), (x + .17, y - .05, z - .11)], .018, flat('#2a2020', .3), 7)
    g.lathe([(.040, 0), (.062, .04), (.066, .14), (.050, .14), (.044, .05), (0, .05)], x + .20, y - .05, z - .15, wood('#8a4a28', rough=.3), 14)
    g.lathe([(.046, .115), (0, .12)], x + .20, y - .05, z - .15, emit('#ff8a3a', 4, 1.6), 12)
    g.build()
    K.add_ambient('smoke', U(x + .20), SY(z + .06, y), rate=.12)


# ================================================================================================= x 530..640: the stove and the back door
def wood_pile(K):
    """driftwood for the stove, and one chair leg"""
    g, r = G('driftwood'), random.Random(5)
    for i, (u, z) in enumerate(((584, .09), (590, .09), (596, .09), (587, .25), (593, .25), (590, .41))):
        g.lathe([(0, -.25), (r.uniform(.075, .095), -.25), (r.uniform(.075, .095), .2), (0, .2)], X(u), -.40, z, wood(('#a8957a', '#8a7a64', '#b8a488')[i % 3], along='y'), 9, 'y')
    g.build()


def warm(K):
    sf.chowder_corner(K, 556)
    sf.tide_table(K, 527, 116, .66, 'STAY IN. - G.')
    # her name board
    g = G('name board')
    x0, x1, z = X(548), X(626), Z(63)
    R1 = paint('#b8342a', .5, .7, .6, under='#c8a878')
    g.slab([(x0, z - .20), (x1 - .10, z - .24), (x1, z - .02), (x1 - .06, z + .20), (x0 + .05, z + .18), (x0 - .04, z + .02)], -.10, -.02, R1)
    for a in (x0 + .12, x1 - .22):
        g.lathe([(.028, 0), (.022, -.014), (0, -.018)], a, -.10, z + .02, iron(), 10, 'y')
    g.build()
    text('RED LADY', (x0 + x1) / 2 - .03, z - .01, .30, flat('#f4e2bc', .6), RYE, y=-.106, ext=.008, width=2.0, name='text sharp')
    ins.pendant(K, 596, 40, d=-1.4, c='#c89a40', r=.26, power=80, glow='#ffc88a')
    wood_pile(K)
    ins.cat(K, 531, 0., -1.75, '#c8783a', 'sleep', k=1.6, name='shopcat')
    K.glow(556, 200, 50, '#ff9a50', .20, 'flame')
    # life ring at the back door
    g = G('ring')
    x, z = X(618), Z(92)
    n = 24
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        c = paint('#c8402c' if (k // 3) % 2 else '#efe6d0', .5, .4, .5)
        g.tube([(x + .30 * math.cos(a0), -.11, z + .30 * math.sin(a0)), (x + .30 * math.cos(a1), -.11, z + .30 * math.sin(a1))], .085, c, 12, False)
    g.build()


# ================================================================================================= overhead
def dinghy(K):
    """the shop's own boat lives under the roof, full of what does not fit anywhere else: x 176..404"""
    g, d, z0, n = G('dinghy'), -1.05, Z(26, -1.05), 26
    xa, L = X(172), X(404) - X(172)
    keel = lambda t: z0 + .34 * abs(2 * t - 1) ** 3.2
    rim = lambda t: z0 + .92 + .30 * abs(2 * t - 1) ** 2.4
    half = lambda t: .50 * (1 - abs(2 * t - 1.) ** 3.0) + (.16 if t < .5 else 0.) * (1 - t)
    C, C2 = flat('#cfc6a8', .6), flat('#2f646c', .55)
    for k in range(6):                                                                 # strakes, each a little proud of the one below
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            q = []
            for t, v in ((t0, k / 6), (t1, k / 6), (t1, (k + 1) / 6), (t0, (k + 1) / 6)):
                b = half(t) * math.sin(math.pi / 2 * min(1., .25 + v * .85))
                q.append((xa + L * t + (.12 * v if t > .97 else 0), d - b, keel(t) + (rim(t) - keel(t)) * v))
            g.poly(q, C2 if k > 2 else C, True)
    for v in (.5, .22):                                                                # rubbing strakes
        g.tube([(xa + L * t, d - half(t) * math.sin(math.pi / 2 * min(1., .25 + v * .85)) - .01, keel(t) + (rim(t) - keel(t)) * v) for t in (i / 24 for i in range(25))], .022, wood('#8a5a34', rough=.4), 6)
    for sd in (-1, 1):
        g.tube([(xa + L * t, d + sd * half(t), rim(t)) for t in (i / 24 for i in range(25))], .035, wood('#8a5a34', rough=.4), 8)
    for t in (.24, .74):                                                               # what carries it
        x = xa + L * t
        g.tube([(x, d - half(t) - .03, rim(t) + 2.4), (x, d - half(t) - .03, rim(t)), (x, d - half(t) * .9, keel(t) + .1), (x, d, keel(t) - .02)], .028, flat('#c8b080', .9), 7)
    r = random.Random(12)
    for i, (t, a, c) in enumerate(((.20, .3, '#c8402c'), (.30, -.2, '#d8a040'), (.42, .15, '#5a8a9a'), (.53, -.25, '#c8b080'), (.62, .25, '#3f7a5c'), (.83, -.1, '#e8dcc0'))):
        x, z = xa + L * t, rim(t)
        if i % 3 == 0:
            g.ball(x, d, z + .10, .24, paint(c, .35, .3, .4), 16)                       # fenders and buoys
            g.tube([(x, d, z + .3), (x + .05, d, z + .48)], .03, flat('#2a2420'), 6)
        elif i % 3 == 1:
            g.box(x - .28, x + .28, d - .2, d + .2, z - .1, z + .28, wood(c, .5, .6, .6))
        else:
            for k in range(3):
                g.lathe([(.20, 0), (.25, .03), (.20, .06), (.15, .03), (.20, 0)], x, d, z + .02 + k * .06, flat(c, .9), 18)
    W = wood('#b08a58', .5, .5, .5)
    g.tube([(xa + L * .34, d + .1, rim(.4) + .12), (xa + L * 1.04, d - .1, rim(.9) + .34)], .03, W, 7)
    g.box(xa + L * 1.02, xa + L * 1.02 + .62, d - .12, d - .09, rim(.9) + .24, rim(.9) + .44, paint('#d8d0b8', .5, .5, .5))
    g.build()
    text('SECOND THOUGHT', xa + L * .50, z0 + .74, .23, flat('#efe2bc', .6), RYE, y=d - .64, ext=.006, width=3.0, name='text sharp')
    geo.light('AREA', (xa + L * .5, -3.4, z0 - .6), 70, '#ffd8a8', 5., (math.radians(112), 0, 0), .8)


def overhead(K):
    """a net for a sky"""
    dinghy(K)
    sf.net_drape(K, 256, 352, 34, 74)
    for i, (u, y, c, r) in enumerate(((143, 26, '#5ab0a0', .19), (416, 40, '#d89a40', .13), (430, 16, '#5a9ac0', .17), (548, 18, '#6ab078', .19), (596, 30, '#d8803a', .14), (20, 14, '#c8d8c0', .17))):
        d = -.9 - .1 * (i % 3)
        x, z = X(u), Z(y, d)
        with grab() as o:
            g = G('float noink' if i % 2 else 'float')
            g.ball(x, d, z, r, paint(c, .08, 0., .1), 20)
            for k in range(3):                                                        # its net
                a = k * math.pi / 3
                g.tube([(x + (r + .006) * math.cos(t) * math.cos(a), d + (r + .006) * math.cos(t) * math.sin(a), z + (r + .006) * math.sin(t)) for t in (j * math.pi / 10 for j in range(21))], .008, flat('#c8b080', .9), 4, False)
            g.tube([(x, d, z + r), (x, d, z + 3.)], .010, flat('#c8b080', .9), 4)
            g.ball(x - r * .4, d - r * .8, z + r * .4, r * .15, emit('#fff4dc', 3, 1.8), 8)
            g.build()
        K.sprite(f'float{i}', 'sway', u, -28, o, amp=(1.6, 2.2, 1.4, 1.8, 2.4, 2.)[i], speed=.5 + .09 * i)


# ================================================================================================= in front of the room
def front(K):
    d = D(374)
    W, R_ = wood('#7a5a3c', .5, .6, .6), flat('#b89a68', .9)
    with grab() as o:                                                                 # lobster pots and a coil of rope
        g, x = G('fg pots'), X(602)
        for i, (dx, z0) in enumerate(((-.5, 0.), (.72, 0.), (.14, .66))):
            a, r = x + dx, .56
            g.box(a - r, a + r, d, d + .8, z0, z0 + .07, W)
            for k in range(4):
                y = d + .02 + k * .25
                g.tube([(a + r * .94 * math.cos(t), y, z0 + .06 + .58 * math.sin(t)) for t in (j * math.pi / 10 for j in range(11))], .026, W, 6)
            for j in range(1, 10):
                t = j * math.pi / 10
                g.box(a + r * .94 * math.cos(t) - .018, a + r * .94 * math.cos(t) + .018, d, d + .8, z0 + .05 + .60 * math.sin(t), z0 + .08 + .60 * math.sin(t), W)
            for j in range(-4, 5):
                g.tube([(a + j * .11, d + .01, z0 + .07), (a + j * .11 + .06, d + .01, z0 + .06 + .56 * math.sqrt(max(0., 1 - ((j * .11 + .06) / r) ** 2)))], .008, R_, 4)
        for i in range(4):
            g.lathe([(.26, 0), (.31, .035), (.26, .07), (.21, .035), (.26, 0)], x - 1.36, d, i * .065, R_, 22)
        g.build()
    K.front('pots', [(600, 378)], o, parallax=1.2, soft=.4)
    with grab() as o:                                                                 # hooks and corks at the upper edge
        g, z = G('fg hooks'), Z(14, d)
        g.box(X(120), X(230), d, d + .12, z + .30, z + .46, W)
        for i, u in enumerate((132, 152, 176, 198, 220)):
            a, L = X(u), (.5, .2, .75, .35, .1)[i]
            g.tube([(a, d - .02, z + .32), (a, d - .02, z - L + .12)], .014, R_, 5)
            if i % 2:
                g.tube([(a + .07 * math.sin(t) - .0, d - .02, z - L + .05 - .07 * (1 - math.cos(t))) for t in (j * .42 for j in range(10))], .016, iron(), 6)
            else:
                g.ball(a, d - .02, z - L, .13, paint(('#b8442c', '#d8a040', '#3f7a74')[i // 2], .3, .2, .3), 14, rz=.17)
        g.build()
    K.front('hooks', [(176, 6)], o, parallax=1.18, soft=.5)


def build(K):
    shell(K)
    window(K)
    with own(K, 5):
        left(K)
    with own(K, 6):
        rods(K)
    with own(K, 7):
        counter(K)
    with own(K, 8):
        warm(K)
    with own(K, 9):
        overhead(K)
        front(K)
    K.add_ambient('dust_motes', 380, 170, w=220, h=100, rate=.8)
