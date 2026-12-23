"""EVERYBODY. One long table on Kettle Street, in front of Rosie's, in the last light of a Sunday, every lamp lit. Thirty people look at somebody;
whoever follows the looks ends at the two in the middle or at an empty chair. Only one of them looks at us: he has been startled by the flash.
In front: Frank on his crate, Little Ed on his knees so that he fits in, Pip, Biscuit and the cushion without rings, Dot, SITTING, and a chair for
somebody who takes her time. Behind the table the two, behind them the street, behind the street the window with the lamp.
Who is who, and how each of them is dressed and looks: cards/wedding_guests.py. AT is the seating plan.
For who looks twice: the four kinds of plates, the pie with a six, the photograph of 1959, the little tape recorder (it is all on tape), eight
kinds of lamps on one string, one from every quarter; a man in the middle of a backflip nobody looks at; and the shadow of the photographer."""
import math
import random

import bpy
from PIL import Image, ImageDraw, ImageFilter

from cards.wedding_guests import paint as draw_guests
from cards.wedding_guests import picture as guest_picture
from kit import art2d, under
from kit import inside as ins
from kit.fair import lum
from kit.props_a4 import _walrus
from kit.street import chair as vinyl_chair
from scn import core, geo, photo, rig, sprites
from scn.all import *

ROOM, STATE, PROPS = 'oq_kettle@evening', 'rosie_open', False
VIEW = (870., 1190., 62., 262.)
LOOK = dict(exposure=1.10, sat=1.12, contrast=1.16, lift='#140c1e', shadow_tint='#3a3480', light_tint='#ffd498', tint=.09, bloom=.65)
PRINT = dict(warm=.015, fade=.030, vignette=.38, sat=1.05)
LIGHT = [(985.5, 1004.5, 65.5, 97.5)]                                           # the window with the lamp, and nothing of the wall
SHARP = set('nico tess frank little_ed dot pip benny otis alvarez clerk eli mara price arthur duke otto rhea lou gus gus_brother hank'.split())
DEN = lambda name: 6 if name in SHARP else 4                                   # who stands in front is drawn sharper than he is shown
BEBAS, SLAB, MARK, RYE, BUNGEE = 'BebasNeue-Regular.ttf', 'AlfaSlabOne-Regular.ttf', 'PermanentMarker-Regular.ttf', 'Rye-Regular.ttf', 'Bungee-Regular.ttf'
CREAM, ROSE, RED, NAVY = '#f6ead0', '#e86a8c', '#c8302e', '#2a3560'
T0, T1, TY, TB, TZ = 905., 1165., 236., 225.4, .76                              # the table: its ends, the lines of its front and its back, its height
MIDDLE = 1035.

# name: (u, foot line, metres up, left?, size, own light, tint)
WARM, NEAR = '#ffeedb', '#fff8f0'
AT = dict(
    nico=(1024, 224.6, .22, 0, 1.08, .42, None), tess=(1046.5, 224.6, .22, 1, 1.08, .42, None),
    frank=(887, 241, 0, 0, 1.04, .20, NEAR), little_ed=(909, 224.4, -.42, 0, 1., .20, NEAR), dot=(1001, 243, 0, 0, 1.08, .34, None),
    pip=(976, 241, 0, 1, 1.04, .26, NEAR), biscuit=(934, 243, 0, 0, 1., .28, NEAR),
    benny=(933, 224.0, .10, 0, 1.02, .24, NEAR), otis=(966, 224.0, .04, 0, 1.02, .26, NEAR), alvarez=(1000, 224.8, .22, 1, 1.02, .28, NEAR),
    clerk=(1035.5, 219.5, 1.06, 1, 1.0, .30, None),
    eli=(1076, 224.6, 0, 1, 1.03, .28, NEAR), mara=(1094, 224.2, 0, 1, 1.03, .26, NEAR), price=(1115, 224.6, 0, 1, 1.03, .26, NEAR),
    arthur=(1134, 224.2, .06, 1, 1.0, .24, NEAR), duke=(1157, 223.6, 0, 1, .98, .20, NEAR),
    # the back rows, two of them: those farthest from the two stand highest
    gus=(884, 217.5, .34, 0, .88, .14, WARM), gus_brother=(899, 216.5, .48, 0, .88, .14, WARM), otto=(917, 215.6, .74, 0, .88, .14, WARM),
    hank=(946, 217, .56, 0, .88, .14, WARM), rhea=(933, 215.0, 1.10, 0, .86, .14, WARM), lou=(958, 215.2, 1.04, 0, .88, .16, WARM),
    sal=(980, 215.8, .78, 0, .88, .16, WARM), kiki=(991, 217.6, .56, 0, .92, .20, WARM), mae=(1007, 216.8, .42, 0, .94, .20, WARM),
    mags=(1061, 217, .50, 1, .88, .20, WARM), rosa=(1073, 215.6, .92, 1, .86, .18, WARM), hollis=(1085, 217, .62, 1, .90, .18, WARM), hollis_sister=(1096, 215.6, 1.0, 1, .92, .18, WARM),
    tuck=(1117, 216.0, .74, 1, .90, .18, WARM),
    insp_a=(1125.5, 214.6, 1.00, 1, .74, .16, WARM), insp_b=(1133, 214.4, 1.24, 1, .74, .16, WARM), insp_c=(1140, 214.2, 1.20, 1, .74, .16, WARM), insp_d=(1148, 214.0, 1.06, 1, .74, .16, WARM),
    birdie=(1173, 221.5, .26, 1, .98, .20, WARM), walter=(1179.5, 219.5, 2.16, 1, .88, .24, WARM),
)
ZB = 2.16                                                                      # the board on Birdie's hands
rad = math.radians
whole = sprites.sharp                                                          # the people of the street, who will not be there, are not drawn anew
sprites.sharp = lambda cid, anim='idle', i=0, pose=None: (*sprites.frame(cid, anim, i), 2)


# ------------------------------------------------------------------------------------------------ people
def guest(name, u, y, z=0., left=0, k=1., glow=.3, tint=None, rot=0.):
    """one of cards/wedding_guests.py, feet at (u, y), z metres up; left = looks to the left; rot turns the picture round its middle"""
    from cards import wedding_guests as wg
    im, ox, oy, den = guest_picture(name, DEN(name))
    q = k / (den * core.S)
    w, h = im.width * q, im.height * q / core.CT
    dx = (im.width / 2 - ox) * q * (-1 if left else 1)
    o = card(wg._path(name, DEN(name)), X(u) + (0 if rot else dx), z + (0 if rot else (oy - im.height / 2) * q / core.CT), w, h, y=D(y), glow=glow, flip=bool(left), rough=.9, tint=tint, rot=rot,
             name='person ' + name)
    return o


def leaning(name, u, left, k, sill=95.5, show=27.):
    """somebody in an open window: only what is above the sill, `show` units of the person"""
    from cards import wedding_guests as wg
    im, ox, oy, den = guest_picture(name, DEN(name))
    im = im.crop((0, 0, im.width, round(oy - (48 - show) * den + 5 * den)))
    p = wg._path(name, DEN(name))[:-4] + '_bust%d.png' % show
    im.save(p)
    q = k / (den * core.S)
    w, h = im.width * q, im.height * q / core.CT
    return card(p, X(u) + (im.width / 2 - ox) * q * (-1 if left else 1), Z(sill, -.05) + h / 2, w, h, y=-.05 - .01 * left, glow=.30, flip=bool(left), rough=.9, tint=WARM, name='person ' + name)


def people():
    from cards import wedding_guests as wg
    all_ = [n for n in AT if n in wg.WHO] + ['jett', 'abel', 'lind']
    for den in (6, 4):
        draw_guests([n for n in all_ if DEN(n) == den], den)
    for n, (u, y, z, left, k, glow, tint) in AT.items():
        q = 1. - .20 * min(1., abs(u - MIDDLE) / 150) ** 1.6 - (.13 if y < 219 else 0.)
        tint = '#%02x%02x%02x' % tuple(round(int((tint or '#ffffff')[i:i + 2], 16) * q) for i in (1, 3, 5))
        if n == 'biscuit':
            person('biscuit', X(u), D(y), z, 'sit', 0, flip=bool(left), glow=glow, k=k, tint=tint)
        else:
            guest(n, u, y, z, left, k, glow, tint)
    # Occupied. By BOTH of them: Mr. Abel sees everything out of a window, and tonight he has company there
    leaning('abel', 1131.2, 0, .68)
    leaning('lind', 1138.6, 1, .68)
    g = G('window cushion')
    g.box(X(1125.5), X(1145), -.20, .02, Z(96) - .02, Z(96) + .05, lum('#c86a8a', .12, .9))
    g.build()
    # nobody looks
    guest('jett', 1101, 219, Z(106, D(219)), 1, .98, .34, NEAR, rot=math.pi - .30)


# ------------------------------------------------------------------------------------------------ small pictures
@art2d.cached
def photo_1959(w=220, h=270, v=2):
    """the first time the lamps burned: a pier, a big wheel of lights, two girls in satin jackets"""
    im = Image.new('RGB', (w, h), '#f4e8cc')
    d = ImageDraw.Draw(im)
    d.rectangle((12, 12, w - 13, h - 44), fill='#a8805a')
    d.rectangle((12, 120, w - 13, h - 44), fill='#7a5a44')
    for k in range(20):
        a = k * math.pi / 10
        d.line((110, 86, 110 + 58 * math.cos(a), 86 + 58 * math.sin(a)), fill='#d8b888', width=2)
        d.ellipse((106 + 58 * math.cos(a), 82 + 58 * math.sin(a), 114 + 58 * math.cos(a), 90 + 58 * math.sin(a)), fill='#fff6dc')
    for x, c, hc in ((78, '#f0a8a0', '#5a3020'), (128, '#f0a8a0', '#8a4a28')):
        d.rounded_rectangle((x - 22, 142, x + 22, h - 44), 12, fill=c)
        d.rectangle((x - 3, 146, x + 3, h - 44), fill='#fff0dc')
        d.ellipse((x - 19, 98, x + 19, 142), fill=hc)
        d.ellipse((x - 13, 108, x + 13, 142), fill='#f0c8a0')
        d.arc((x - 7, 120, x + 7, 136), 20, 160, fill='#6a3020', width=4)
        for q in (-6, 6):
            d.ellipse((x + q - 2.5, 118, x + q + 2.5, 125), fill='#3a2028')
    d.text((w / 2, h - 23), 'SEPT 1959', font=art2d.font(MARK, 30), fill='#4a3040', anchor='mm')
    return im


@art2d.cached
def paper(kind, v=3):
    """the papers of the evening: sheet (the clipboard with his name on it), menu, tag, card, ledger, licence, six (the pie from above)"""
    if kind == 'sheet':
        im = Image.new('RGBA', (300, 400), '#8a5a34')
        d = ImageDraw.Draw(im)
        d.rectangle((16, 34, 284, 386), fill='#fffaf0')
        d.rounded_rectangle((104, 4, 196, 48), 8, fill='#c8ccd8', outline='#4a4a58', width=5)
        d.text((150, 84), 'SIGN HERE', font=art2d.font(BEBAS, 62), fill='#2a2838', anchor='mm')
        for k in range(4):
            d.line((40, 134 + k * 26, 260 - (k % 2) * 50, 134 + k * 26), fill='#b8b0a8', width=7)
        d.line((40, 334, 262, 334), fill='#4a4450', width=6)
        p = [(50, 320), (62, 236), (100, 322), (116, 238), (126, 306), (146, 284), (152, 312), (172, 282), (180, 312), (204, 280), (196, 312), (222, 292), (266, 268)]
        d.line(p, fill='#2348c8', width=11, joint='curve')
        return im
    if kind == 'menu':
        im = Image.new('RGBA', (300, 360), '#b8262c')
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((14, 14, 285, 345), 16, outline='#ffe2a8', width=7)
        d.text((150, 84), "DOT'S", font=art2d.font(SLAB, 82), fill='#fff2d4', anchor='mm')
        d.text((150, 166), 'MENU', font=art2d.font(BEBAS, 92), fill='#ffd060', anchor='mm')
        d.ellipse((92, 222, 208, 320), fill='#fff2d4')
        d.ellipse((112, 236, 188, 306), fill='#8a4a24')
        return im
    if kind == 'tag':
        im = Image.new('RGBA', (420, 190), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.polygon([(40, 6), (414, 6), (414, 184), (40, 184), (6, 95)], fill='#f0d8a0', outline='#7a5a34')
        d.ellipse((26, 78, 58, 110), fill='#c8302e')
        d.text((236, 62), 'MR. DUCKS', font=art2d.font(BEBAS, 92), fill='#2a2438', anchor='mm')
        d.text((236, 136), 'DO NOT DUST', font=art2d.font(MARK, 40), fill='#a83030', anchor='mm')
        return im
    if kind == 'pier':
        im = Image.new('RGBA', (1000, 120), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.text((500, 62), 'LAMPLIGHT PIER  No. 7', font=art2d.fit(d, 'LAMPLIGHT PIER  No. 7', BEBAS, 980, 118), fill=(74, 96, 150, 150), anchor='mm')
        return im
    if kind == 'card':
        im = Image.new('RGBA', (460, 300), '#fffaf0')
        d = ImageDraw.Draw(im)
        d.rectangle((10, 10, 449, 289), outline='#c8302e', width=8)
        for y, t, s, c in ((66, 'RESERVED', 88, '#c8302e'), (152, 'GEORGIE.', 100, '#1e2a5a'), (236, 'NO RUSH.', 76, '#1e2a5a')):
            d.text((230, y), t, font=art2d.fit(d, t, BEBAS, 410, s), fill=c, anchor='mm')
        return im
    if kind == 'ledger':
        im = Image.new('RGBA', (480, 260), '#f6eed8')
        d = ImageDraw.Draw(im)
        r = random.Random(3)
        for k in range(9):
            y = 26 + k * 25
            d.line((14, y + 9, 466, y + 9), fill='#a8c0d0', width=3)
            for a, b in ((22, 150), (264, 392)):
                d.line((a, y, a + r.uniform(60, b - a), y), fill='#3a4058', width=6)
            d.line((180, y, 212, y), fill='#c84a40', width=6)
            d.line((424, y, 456, y), fill='#c84a40', width=6)
        d.rectangle((236, 0, 244, 260), fill='#a89a80')
        return im
    if kind == 'licence':
        im = Image.new('RGBA', (300, 380), '#fff8e6')
        d = ImageDraw.Draw(im)
        d.rectangle((10, 10, 289, 369), outline='#3a4a8c', width=6)
        d.text((150, 60), 'CITY OF', font=art2d.font(RYE, 30), fill='#3a4a8c', anchor='mm')
        d.text((150, 104), 'BELLWETHER', font=art2d.fit(d, 'BELLWETHER', RYE, 250, 46), fill='#3a4a8c', anchor='mm')
        for k in range(5):
            d.line((40, 154 + k * 26, 250, 154 + k * 26), fill='#a8a0a0', width=6)
        d.ellipse((160, 266, 270, 360), outline='#c8302e', width=11)
        d.text((215, 313), 'WED', font=art2d.font(BEBAS, 46), fill='#c8302e', anchor='mm')
        return im
    im = Image.new('RGBA', (300, 300), (0, 0, 0, 0))                            # six
    d = ImageDraw.Draw(im)
    d.text((150, 156), '6', font=art2d.font(SLAB, 270), fill='#fffaf2', anchor='mm', stroke_width=8, stroke_fill='#ff9ab8')
    return im


@art2d.cached
def shadow_of_teddy(den, v=5):
    """a boy with a cap, a camera before his face, the other arm out: closer, closer"""
    W, H = 760, 900
    im = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(im)
    d.polygon([(300, 900), (282, 560), (320, 430), (460, 430), (500, 560), (490, 900)], fill=255)                      # coat
    d.ellipse((304, 232, 478, 420), fill=255)                                                                         # head
    d.pieslice((286, 190, 500, 380), 180, 360, fill=255)                                                              # the cap
    d.polygon([(290, 276), (232, 300), (240, 322), (320, 316)], fill=255)
    d.rounded_rectangle((420, 286, 556, 384), 12, fill=255)                                                           # the camera, its flash on top
    d.ellipse((520, 296, 590, 374), fill=255)
    d.rounded_rectangle((462, 230, 526, 292), 8, fill=255)
    d.line((470, 480, 560, 470, 520, 372), fill=255, width=52, joint='curve')
    d.line((330, 480, 190, 440, 74, 318), fill=255, width=52, joint='curve')                                           # come on, closer
    d.ellipse((34, 262, 112, 350), fill=255)
    for a, b in ((22, 226), (56, 204), (96, 212), (126, 262)):
        d.line((74, 306, a, b), fill=255, width=20)
    im = im.filter(ImageFilter.GaussianBlur(5))
    ramp = Image.linear_gradient('L').resize((W, H)).point(lambda q: 185 + int(q * .22))
    o = Image.new('RGBA', (W, H), '#1c1030')
    o.putalpha(Image.composite(ramp, Image.new('L', (W, H), 0), im))
    return o.crop((0, 175, W, 660))


@art2d.cached
def on_the_print(kind, v=4):
    """what has happened to the print and to the lens: a crease, a thumb"""
    if kind == 'thumb':
        im = Image.new('RGBA', (500, 300), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.polygon([(150, 420), (190, 210), (270, 110), (380, 80), (500, 90), (620, 160), (620, 420)], fill=(112, 52, 52, 215))
        d.polygon([(250, 420), (280, 240), (350, 150), (430, 130), (500, 170), (560, 420)], fill=(150, 76, 64, 200))
        return im.filter(ImageFilter.GaussianBlur(34))
    im = Image.new('RGBA', (600, 600), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(150, -20), (620, 420), (620, -20)], fill=(255, 236, 206, 26))
    p = [(150 + 470 * t / 12, -20 + 440 * t / 12 + random.Random(t).uniform(-5, 5)) for t in range(13)]
    d.line([(x + 5, y + 7) for x, y in p], fill=(40, 20, 40, 90), width=8)
    d.line(p, fill=(255, 246, 226, 205), width=5)
    return im.filter(ImageFilter.GaussianBlur(1.2))


# ------------------------------------------------------------------------------------------------ the table
def cloth_():
    """a dust sheet of the pier: it is not a tablecloth, and it has never looked better"""
    g, m, m2 = G('cloth'), lum('#f6e8d0', .05, .9), lum('#e8d8c0', .05, .9)
    x0, x1, y0, y1 = X(T0), X(T1), D(TY), D(TB)
    r = random.Random(5)
    ph = [(r.uniform(0, 6), w, a) for w, a in ((5.3, .8), (8.9, 1.), (14.7, .9), (23., .45))]
    fold = lambda x: sum(a * math.sin(x * w + p) for p, w, a in ph) / 3

    n_, ro, dep = 34, .05, y1 - y0

    def whole_(u, v):
        """over the table, round its edge and down, in one piece"""
        x, t = x0 - .04 + (x1 - x0 + .08) * u, v * (dep + .55)
        lift = math.exp(-((x - X(976)) / .30) ** 2)                              # one corner is lifted where a boy comes out from under it
        if t < dep - ro:
            return x, y1 - t, TZ + .012 + .003 * math.sin(x * 9 + t * 5)
        if t < dep + ro * .6:
            a = (t - dep + ro) / (ro * 1.6) * math.pi / 2
            return x, y0 + ro - .02 - ro * math.sin(a), TZ + .012 - ro * (1 - math.cos(a))
        q = (t - dep - ro * .6) / (.55 - ro * .6)
        deep = (.05 + .085 * fold(x)) * min(1., q * 1.6)
        return x + .03 * fold(x * 1.3) * q, y0 - .02 - deep - lift * .22 * q, TZ + .012 - ro - (.40 + .03 * fold(x * .7 + 2)) * q + lift * .30 * q
    g.sheet(whole_, 420, 40, m)
    for u, q in ((T0, -1), (T1, 1)):
        g.sheet(lambda a, b, u=u, q=q: (X(u) + q * (.04 + .02 * math.sin(a * 9)) * (1 + (1 - b)), y0 + .02 + (y1 - y0 - .02) * a, TZ + .005 - .42 * (1 - b)), 12, 4, m)
    wd = wood('#6a4632', .5, .5, .5)
    for u in (T0 + 7, 992, 1078, T1 - 7):
        for y in (y0 + .10, y1 - .10):
            g.box(X(u) - .03, X(u) + .03, y - .03, y + .03, 0, TZ - .03, wd)
    g.build()
    geo.card(paper('pier'), X(1046), TZ - .235, 2.05, .24, y=y0 - .20, glow=.0, fade=.35, name='stencil noink sharp')
    u, z = 1093., TZ - .24
    geo.card(paper('tag'), X(u), z, .62, .28, y=y0 - .22, glow=.22, rot=-.05, name='tag card sharp')
    g = G('pin')
    g.ball(X(u) - .235, y0 - .235, z + .014, .016, metal('#d8dce8', .2), 8)
    g.build()


def flower(g, x, y, z, s=1., c=ROSE, stem=0., lean=0.):
    """folded from paper: five round petals, a button in the middle; it looks at us"""
    m, a = lum(c, .22, .8), .034 * s
    for k in range(5):
        t = k * 2 * math.pi / 5 + .3
        g.ball(x + a * math.cos(t), y, z + a * math.sin(t), a * .80, m, 10, ry=.012 * s)
    g.ball(x, y - .012 * s, z, a * .5, lum('#ffd84a', .3), 8, ry=.012 * s)
    if stem:
        g.tube([(x, y + .012, z - a), (x + lean, y + .012, z - stem)], .006 * s, flat('#4a8a4a'), 5)


PETALS = (ROSE, '#ffd23c', '#58b8c8', '#f4f0e6', '#f08a3a', '#a880d0')


def on_table():
    y0, y1 = D(TY), D(TB)
    at = lambda q: y0 + (y1 - y0) * q                                           # 0 the front edge, 1 the back edge
    z = TZ + .018
    g = G('table things')
    white, blue, green, tin = lum('#fbf6ea', .12, .3), lum('#4a7ac0', .12, .3), lum('#7ac0a0', .12, .3), metal('#c0c8d0', .3)
    r = random.Random(9)

    def grow(n0, x, y, k):
        g.v[n0:] = [(x + (a - x) * k, y + (b - y) * k, z + (c - z) * k) for a, b, c in g.v[n0:]]

    def plate(u, q, m, m2, k=1., food=None):
        x, y, n0 = X(u), at(q), len(g.v)
        g.lathe([(0, .006), (.075 * k, .006), (.125 * k, .022), (.128 * k, .026), (.075 * k, .014), (0, .013)], x, y, z, m, 24)
        g.lathe([(.108 * k, .0245), (.122 * k, .0275)], x, y, z, m2, 24)
        if food == 'cake':
            g.box(x - .05, x + .04, y - .035, y + .035, z + .015, z + .085, lum('#fff2dc', .12))
            g.box(x - .052, x + .042, y - .037, y + .037, z + .045, z + .056, lum(ROSE, .15))
            g.ball(x, y, z + .10, .018, lum(RED, .15), 8)
        if food == 'waffle':
            g.box(x - .06, x + .06, y - .05, y + .05, z + .015, z + .045, lum('#d89840', .12))
            g.box(x - .02, x + .02, y - .02, y + .02, z + .045, z + .062, lum('#ffe88a', .15))
        if food == 'fish':
            g.ball(x, y, z + .03, .10, lum('#7a9ab8', .1, .3), 14, rz=.028, ry=.04)
            g.poly([(x + .09, y, z + .03), (x + .15, y, z + .075), (x + .15, y, z + .0)], lum('#7a9ab8', .1, .3))
            g.ball(x - .06, y - .04, z + .035, .009, flat('#1a1420'), 6)
        if food == 'donut':
            for k_ in range(3):
                g.ring(x - .05 + .05 * k_, y - .02 * k_, z + .055, .012, .042, y - .02 * k_ - .025, y - .02 * k_, lum((ROSE, '#8a4a2a', '#f8e8c8')[k_], .14), 16)
        grow(n0, x, y, 1.36)
    for u, q, m, m2, k, f in ((917, .35, white, blue, 1., 'fish'), (935, .30, green, white, .95, 'cake'), (983, .55, blue, white, .9, 'donut'), (1023, .25, white, lum(ROSE, .15), 1., 'cake'),
                              (1093, .20, white, lum('#e0a63c', .15), .95, 'waffle'), (1121, .24, green, white, 1., 'donut'), (1157, .40, blue, white, .95, 'cake')):
        plate(u, q, m, m2, k, f)

    # forks, napkins folded by several people, each in his own way
    for u, q, a in ((927, .22, .3), (944, .5, -.4), (1032, .2, .2), (1085, .2, -.3), (1101, .30, .5), (1129, .3, .2), (1148, .6, -.2), (973, .6, .3)):
        x, y = X(u), at(q)
        c_, s_ = math.cos(a) * .11, math.sin(a) * .11
        g.tube([(x - s_, y - c_, z + .012), (x + s_, y + c_, z + .012)], [.006, .016], tin, 5)
    for u, q, c in ((922, .72, RED), (948, .10, '#4a7ac0'), (1015, .35, '#ffd23c'), (1083, .10, ROSE), (1128, .72, '#58b09a'), (1165, .12, '#ffd23c')):
        x, y = X(u), at(q)
        g.poly([(x - .11, y - .07, z + .006), (x + .11, y - .05, z + .006), (x + .01, y + .13, z + .010)], lum(c, .10, .9))
        g.poly([(x - .07, y - .055, z + .012), (x + .09, y - .055, z + .012), (x + .01, y + .06, z + .016)], lum(c, .20, .9))
    # glasses, bottles, cups: nobody has two of the same
    gl = lum('#bfe4ee', .16, .15)
    for u, q, c in ((926, .60, '#ff9a5a'), (946, .18, '#ffd86a'), (1019, .62, '#ff7a9a'), (1055, .70, '#ffd86a'), (1117, .60, '#8ad8a0'), (1112, .22, '#ff9a5a'), (1163, .7, '#ffd86a')):
        x, y, n0 = X(u), at(q), len(g.v)
        g.lathe([(.024, 0), (.034, .105), (.030, .105), (0, .10)], x, y, z, gl, 14)
        g.lathe([(.0255, .010), (.0335, .080), (0, .080)], x, y - .002, z, lum(c, .25, .2), 14)
        g.tube([(x + .005, y, z + .03), (x + .03, y, z + .15)], .005, lum((RED, '#4a7ac0')[int(u) % 2], .2), 5)
        grow(n0, x, y, 1.35)
    for u, q, c, s in ((921, .85, '#3a8a5a', 1.), (938, .80, '#a85a2a', 1.05), (1089, .80, '#3a8a5a', 1.), (1146, .78, '#6a8ad0', .95)):
        x, y = X(u), at(q)
        g.lathe([(0, 0), (.036, 0), (.037, .13 * s), (.014, .19 * s), (.013, .24 * s), (.017, .245 * s), (0, .25 * s)], x, y, z, paint(c, .12, 0., .05), 14)
        g.lathe([(.0378, .045), (.0378, .105)], x, y, z, lum(CREAM, .15), 14)
    # candles in bottles, for later
    for u, q in ((927, .92), (1008, .90), (1069, .92), (1125, .88), (1152.5, .30)):
        x, y = X(u), at(q)
        g.lathe([(0, 0), (.034, 0), (.034, .07), (.012, .11), (.012, .13), (0, .13)], x, y, z, paint('#7a3a2a', .15, 0., .05), 12)
        g.tube([(x, y, z + .13), (x, y, z + .21)], .010, lum('#fff4dc', .2), 7)
    # the pie: a six in frosting
    x, y, n0 = X(962), at(.22), len(g.v)
    g.lathe([(.10, 0), (.165, .045), (.172, .050), (0, .046)], x, y, z, tin, 26)
    g.lathe([(.150, .046), (.158, .068), (.135, .076), (0, .080)], x, y, z, lum('#d8903c', .14), 26)
    grow(n0, x, y, 1.45)
    # a stamp pad, open
    x, y = X(1036.5), at(.16)
    g.box(x - .065, x + .065, y - .04, y + .04, z, z + .018, paint('#2a2a34', .3, .2, .1))
    g.box(x - .055, x + .055, y - .031, y + .031, z + .018, z + .022, lum('#c02a34', .12))
    g.prism([(y + .04, z + .018), (y + .048, z + .018), (y + .072, z + .10), (y + .064, z + .10)], x - .065, x + .065, paint('#c8302e', .3, .2, .1))
    # a tape recorder, its red light on, its microphone between the two
    x, y, n0 = X(1048.5), at(.42), len(g.v)
    g.box(x - .085, x + .085, y - .04, y + .04, z, z + .10, paint('#3a3a48', .35, .1, .1))
    for s in (-1, 1):
        g.lathe([(.024, 0), (.022, -.006), (0, -.004)], x + s * .036, y - .04, z + .062, lum('#e8e4dc', .2), 12, 'y')
    g.ball(x + .066, y - .044, z + .026, .011, emit('#ff3a2a', 6, 2.4), 8)
    grow(n0, x, y, 1.25)
    g.tube([(x - .08, y, z + .03), (x - .20, y - .06, z + .01), (X(1038), y - .03, z + .02)], .005, flat('#1c1824'), 5)
    # the flowers of the evening, in a coffee tin, and those that did not stay in it
    x, y = X(1002), at(.70)
    g.lathe([(0, 0), (.052, 0), (.052, .12), (.046, .12), (0, .11)], x, y, z, lum('#c83a34', .12, .3), 16)
    g.lathe([(.0526, .035), (.0526, .085)], x, y, z, lum(CREAM, .15), 16)
    for k, (a, b) in enumerate(((-.075, .19), (-.02, .235), (.045, .205), (.085, .165), (-.045, .14), (.02, .15))):
        flower(g, x + a, y - .05 - .004 * k, z + b, 1.15, PETALS[k], .08, -a * .4)
    for u, q, k in ((1014, .12, 1), (1076, .06, 0), (1048, .06, 2), (929, .05, 4), (1103, .03, 3), (1129, .06, 0), (973, .10, 5)):
        flower(g, X(u), at(q), z + .035, .95, PETALS[k])
    g.build()
    f = G('flames noink')
    for u, q in ((927, .92), (1008, .90), (1069, .92), (1125, .88), (1152.5, .30)):
        f.lathe([(0, 0), (.013, .014), (.015, .028), (.008, .052), (0, .075)], X(u), at(q), z + .212, emit('#ffc040', 9, 3.), 9)
    f.build()
    floor_card(paper('six'), X(962), at(.22), .34, .42, z=z + .119, glow=.35, name='six noink flat sharp')
    floor_card(paper('ledger'), X(1079.5), at(.56), .60, .56, z=z + .02, glow=.3, name='ledger flat sharp')
    floor_card(paper('licence'), X(1032), at(.62), .26, .36, z=z + .004, glow=.3, rot=.2, name='licence flat sharp')
    # 1959, in its frame, leaning against a glass
    x, y, w, h = X(1062), at(.36), .33, .41
    fr = G('frame')
    fr.box(x - w / 2 - .022, x + w / 2 + .022, y - .012, y + .012, z, z + h + .044, wood('#8a5a30', .3, .3, .1))
    fr.build()
    geo.card(photo_1959(), x, z + .022 + h / 2, w, h, y=y - .016, glow=.42, name='1959 card sharp')
    # GEORGIE. NO RUSH.: a plate under a napkin, a card, a chair (chairs())
    n = G('napkin')
    x, y = X(1141), at(.50)
    n.lathe([(0, .006), (.10, .008), (.145, .026), (.147, .030), (0, .012)], x, y, z, white, 26)
    n.sheet(lambda a, b: (x + (a - .5) * .25, y + (b - .5) * .22, z + .030 + .062 * math.sin(a * math.pi) * math.sin(b * math.pi) + .006 * math.sin(a * 14)), 14, 10, lum('#e8596a', .14, .9))
    n.build()
    geo.card(paper('card'), X(1141), z + .17, .52, .34, y=at(.02), glow=.42, name='reserved card sharp')


def cake():
    """Somebody finally ordered it and went through with it"""
    x, y, z = X(1105), (D(TY) * .42 + D(TB) * .58), TZ + .018
    g, fine = G('cake'), G('icing noink')
    ic, pk = lum('#fffaf0', .18, .6), lum('#ff9cb8', .20, .6)
    g.lathe([(0, 0), (.09, 0), (.03, .02), (.03, .07), (.20, .085), (.205, .095), (0, .095)], x, y, z, lum('#bfe0e8', .15, .2), 28)
    h = z + .095
    for r_, k in ((.17, .13), (.122, .115), (.076, .10)):
        g.lathe([(r_, 0), (r_, k - .012), (r_ - .014, k), (0, k)], x, y, h, ic, 30)
        n = round(r_ * 90)
        for i in range(n):
            a = 2 * math.pi * i / n
            fine.ball(x + r_ * math.cos(a), y + r_ * math.sin(a), h + .012, .014, pk, 7)
            fine.ball(x + r_ * math.cos(a), y + r_ * math.sin(a), h + k - .006, .009, ic, 6)
        for i in range(round(n / 2)):
            a = 2 * math.pi * (i + .5) / round(n / 2)
            fine.ball(x + (r_ + .004) * math.cos(a), y + (r_ + .004) * math.sin(a), h + k * .55, .011, lum(('#e0344a', '#ffc83c')[i % 2], .2), 6)
        h += k
    # the two on top: a yellow one and a rose one
    for s, c, hc in ((-1, '#f6bd2e', '#1c1822'), (1, ROSE, '#a8481e')):
        g.lathe([(.022, 0), (.026, .035), (.012, .062), (0, .064)], x + s * .023, y, h, lum(c, .2), 10)
        g.ball(x + s * .023, y, h + .080, .022, lum('#e8b088', .2), 10)
        g.ball(x + s * .023, y + .008, h + .088, .023, lum(hc, .1), 10)
    g.build()
    fine.build()


# ------------------------------------------------------------------------------------------------ what people sit on and hold
def seats():
    g = G('seats')
    # Dot has a chair out of the diner. It is the first time she finds out how it sits
    x, y = X(995.5), D(243)
    red, ch = paint('#d0342e', .25, .05, .1, coat=.4), chrome()
    zs = 11 * 1.08 / 26.63 - .02
    g.box(x - .21, x + .23, y + .03, y + .43, zs - .07, zs, red)
    g.box(x - .22, x + .24, y + .02, y + .44, zs - .085, zs - .07, ch)
    g.box(x - .25, x - .19, y + .05, y + .41, zs + .16, zs + .52, red)
    for d in (.04, .42):
        g.tube([(x - .22, y + d, 0), (x - .22, y + d, zs), (x - .24, y + d, zs + .54)], .014, ch, 6)
        g.tube([(x + .21, y + d, 0), (x + .21, y + d, zs - .07)], .014, ch, 6)
    # Frank's crate
    c = wood('#b88a54', .5, .6, .3)
    x, y = X(882), D(239.5)
    for k in range(3):
        g.box(x - .24, x + .20, y, y + .02, .02 + k * .135, .13 + k * .135, c)
    g.box(x - .24, x + .20, y, y + .36, .40, .42, c)
    g.box(x - .24, x - .21, y - .004, y + .36, 0, .42, c)
    g.box(x + .17, x + .20, y - .004, y + .36, 0, .42, c)
    # what the back rows and the clerk stand on: milk crates, a bench out of the laundromat
    x, y = X(1035.5), D(219.5)
    g.box(x - .26, x + .26, y - .02, y + .36, 0, 1.06, c)
    g.box(X(1012), X(1059), D(224.8), D(221.5), 0, .22, c)
    g.box(X(1164), X(1184), D(222), D(219), 0, .26, c)
    for u0, u1, z in ((876, 1012, .42), (1055, 1150, .50)):
        g.box(X(u0), X(u1), D(217.8), D(214.6), z - .05, z, c)
    g.build()
    # hers: pulled out a little, so that she can simply sit down
    g = G('her chair')
    n0, u, y = len(g.v), 1137., 245.
    st_chair(g, X(u), D(y), '#3f9a90')
    g.turn(-.45, X(u), D(y) + .22, n0)
    flower(g, X(u) + .02, D(y) + .18, .53, 1.5, ROSE)
    g.build()


def st_chair(g, x, d, c):
    """kitchen chair with its back to us, tube and vinyl"""
    t, v = chrome(), paint(c, .3, .08, .2)
    g.box(x - .21, x + .21, d + .02, d + .44, .43, .49, v)
    g.box(x - .20, x + .20, d + .0, d + .03, .64, .93, v)
    for a in (-.20, .20):
        g.tube([(x + a, d + .015, 0), (x + a, d + .015, .95)], .013, t, 6)
        g.tube([(x + a, d + .42, 0), (x + a, d + .42, .45), (x + a, d + .02, .45)], .013, t, 6)
    g.tube([(x - .20, d + .015, .95), (x + .20, d + .015, .95)], .013, t, 6)


def held():
    """in people's hands"""
    P_ = lambda n, a, b, f=.03: (X(AT[n][0] + a * AT[n][4]), D(AT[n][1]) - f, AT[n][2] + b * AT[n][4] / 26.63)
    g = G('held')
    # Otis: a hand bell
    x, y, z = P_('otis', -7.6, 43.4, .14)
    b = lum('#f0b838', .28, .25)
    g.tube([(x - .03, y, z - .03), (x + .03, y, z + .06)], .018, wood('#5a3420', .3, .2, .1), 8)
    n0 = len(g.v)
    g.lathe([(0, .19), (.055, .18), (.085, .10), (.105, .04), (.155, 0), (.14, 0), (0, .03)], x + .035, y, z + .06, b, 24)
    g.ball(x + .035, y - .02, z + .05, .03, lum('#8a5a20', .1), 8)
    c, s = math.cos(-.5), math.sin(-.5)
    g.v[n0:] = [(x + .035 + (p - x - .035) * c + (r_ - z - .06) * s, q, z + .06 - (p - x - .035) * s + (r_ - z - .06) * c) for p, q, r_ in g.v[n0:]]
    # his buttonhole
    x, y, z = P_('nico', 4.4, 31.0)
    flower(g, x, y, z, 1.35, ROSE)
    # Rhea's fish slice, Mags's ladle
    x, y, z = P_('rhea', 13.6, 39.)
    st_ = lum('#dfe6f0', .22, .25)
    g.tube([(x, y, z - .06), (x + .03, y, z + .20)], .011, wood('#5a3a28'), 6)
    g.slab([(x - .03, z + .19), (x + .09, z + .19), (x + .12, z + .40), (x - .02, z + .40)], y - .006, y, st_)
    for k in range(3):
        g.box(x + .005 + k * .032, x + .017 + k * .032, y - .010, y - .006, z + .23, z + .36, flat('#4a4452'))
    x, y, z = P_('mags', -3.6, 31.)
    g.tube([(x + .02, y, z - .06), (x - .20, y, z + .34)], .013, st_, 6)
    g.lathe([(0, -.075), (.06, -.05), (.085, .012), (.075, .012), (0, -.045)], x - .23, y, z + .40, st_, 16)
    # Kiki's brush, behind her ear
    x, y, z = P_('kiki', -4.5, 41.)
    g.tube([(x - .08, y, z + .06), (x + .08, y, z - .02)], .009, lum('#e8c070', .15), 5)
    g.tube([(x - .13, y, z + .085), (x - .08, y, z + .06)], [.006, .018], lum('#50c8d8', .3), 6)
    # the clerk's stamp
    x, y, z = P_('clerk', 0, 0)
    # Little Ed: the last two of a dozen
    x, y, z = P_('little_ed', 17.5, 34.)
    for a, b_, k in ((-.05, .10, 0), (.06, .13, 1)):
        flower(g, x + a, y - .02, z + b_, 1.4, PETALS[k], .14, -a)
    # Duke holds the flowers like a pan
    x, y, z = P_('duke', -18.2, 27.4)
    g.tube([(x + .10, y, z - .03), (x - .10, y, z + .02)], [.034, .05], lum('#fffaf0', .16), 9)
    for k in range(11):
        a = k * 2.4
        q = .026 * math.sqrt(k) * 1.3
        flower(g, x - .16 - (k % 3) * .012 + q * math.cos(a), y - .02 - .003 * k, z + .045 + q * math.sin(a), 1.05, PETALS[(k * 5 + k // 3) % 6])
    g.tube([(x + .02, y - .03, z), (x + .03, y - .03, z - .12), (x + .0, y - .03, z - .20)], .011, lum(ROSE, .2), 5)
    # Jett has put on a tie; it follows its own laws
    x, y, z = X(1098.5), D(219) - .05, Z(112, D(219))
    g.sheet(lambda a, b: (x + (a - .5) * (.05 + .05 * b) - .16 * b - .03 * math.sin(b * 5), y - .02, z - .52 * b), 3, 10, lum('#e83a4a', .2))
    # Dot's apron, folded on her knees
    x, y, z = P_('dot', 3.4, 14.6)
    ap = lum('#fffdf6', .42, .9)
    g.slab([(x - .17, z - .02), (x + .13, z - .05), (x + .15, z - .16), (x + .19, z - .15), (x + .20, z + .02), (x + .14, z + .055), (x - .17, z + .07)], y - .04, y - .01, ap)
    g.tube([(x - .16, y - .045, z + .025), (x + .14, y - .045, z + .005)], .006, lum('#e0506a', .3), 4)
    g.build()
    # her clipboard, turned so that he, and everybody, can see what is on it
    x, y, z = P_('tess', -11.6, 18.6, .06)
    geo.card(paper('sheet'), x, z, .30, .40, y=y, glow=.42, rot=.10, name='clipboard card sharp solid')
    # the menu, as high as it goes
    x, y, z = P_('price', -7.0, 30.9, .05)
    geo.card(paper('menu'), x, z, .37, .41, y=y, glow=.30, rot=-.04, name='menu card sharp solid')
    g = G('tears noink')
    for a, b_ in ((-5.2, 36.4), (-9.8, 36.6)):
        x, y, z = P_('price', a, b_, .06)
        g.lathe([(0, .028), (.008, .008), (.011, -.004), (0, -.014)], x, y, z, lum('#c8f0ff', .8, .1), 9)
    g.build()
    # over the cake, whatever the weather: an umbrella
    g = G('umbrella')
    x, y, z = P_('tuck', -10., 35.)
    under.umbrella(g, X(1105), y - .16, 2.96, .60, '#33429a', '#c8b8a8', crook=False)
    g.tube([(X(1105), y - .10, 1.75), (X(1105), y - .16, 2.9)], .018, lum('#e8c070', .2, .3), 7)
    g.build()


def walrus():
    """Wes, on a chair of his own"""
    g = G('wes')
    x, y = X(951), D(224.4)
    g.box(x - .22, x + .22, y - .1, y + .3, .40, .46, paint('#d0342e', .3, .1, .2))
    g.box(x - .24, x + .24, y + .30, y + .34, .50, 1.12, paint('#d0342e', .3, .1, .2))
    n0 = len(g.v)
    _walrus(g, x, y + .02, .46, .98, tusks=(0, 0), monocle=False)
    # a bow tie
    z = 1.02
    for s in (-1, 1):
        g.slab([(x, z), (x + s * .11, z - .055), (x + s * .11, z + .055)][::s], y - .27, y - .24, lum('#2a9a6a', .15))
    g.ball(x, y - .27, z, .022, lum('#2a9a6a', .15), 8)
    g.build()


def under_the_table():
    """a cushion that should have two rings on it"""
    g = G('cushion')
    x, y, z, n0 = X(957.5), D(243.4), .0, len(g.v)
    g.ball(x, y, z + .055, .17, lum('#c8406a', .16, .8), 20, rz=.060, ry=.13)
    for s in (-1, 1):
        for t in (-1, 1):
            g.ball(x + s * .155, y + t * .11, z + .05, .024, lum('#ffd060', .25), 8)
    for t in (-.045, .05):
        g.tube([(x + t, y - .10, z + .108), (x + t + .03, y - .125, z + .085), (x + t - .01, y - .14, z + .055)], .008, lum('#fff4e0', .3), 5)
    g.v[n0:] = [(x + (a - x) * 1.35, y + (b - y) * 1.35, c * 1.5) for a, b, c in g.v[n0:]]
    g.build()


def piano():
    """BIRDIE STRAND LIFTS A PIANO. AND THE PIANIST."""
    y = D(220.5)
    g = G('piano board')
    wd, pw, gold = wood('#c89a5c', .4, .4, .2), wood('#7a3a2a', .35, .3, .15), lum('#e8b84a', .15, .3)
    g.box(X(1146.5), X(1196), y - .30, y + .42, ZB - .07, ZB, wd)
    for u in (1154, 1172, 1190):
        g.box(X(u) - .03, X(u) + .03, y - .31, y - .29, ZB - .065, ZB - .005, gold)
    a, b = X(1149), X(1159.5)
    g.box(a, b, y - .24, y + .38, ZB, ZB + 1.18, pw)
    g.box(a - .02, b + .03, y - .27, y + .40, ZB + 1.18, ZB + 1.22, pw)
    g.box(b, b + .30, y - .24, y + .38, ZB + .60, ZB + .68, pw)
    g.box(b + .02, b + .27, y - .22, y + .36, ZB + .68, ZB + .70, lum('#fffaf0', .3, .3))
    g.box(b + .22, b + .28, y - .24, y - .19, ZB, ZB + .60, pw)
    g.slab([(a + .06, ZB + .10), (b - .06, ZB + .10), (b - .06, ZB + .52), (a + .06, ZB + .52)], y - .252, y - .24, wood('#8f4a34', .3, .3, .15))
    g.slab([(a + .06, ZB + .66), (b - .06, ZB + .66), (b - .06, ZB + 1.08), (a + .06, ZB + 1.08)], y - .252, y - .24, wood('#8f4a34', .3, .3, .15))
    g.build()
    geo.card(art2d.label('41', '#fff8e6', '#2a2838', w=130), b + .10, ZB + .90, .20, .26, y=y - .10, glow=.3, rot=-.05, name='music card')


# ------------------------------------------------------------------------------------------------ above, and on the ground
def lamps_of_the_town():
    """one string, eight lamps, one from every quarter: what is over a table like this has been brought along"""
    y = D(222) - .2
    pts = [(884, 96), (1035, 100), (1186, 94)]
    W = [(X(u), Z(v, y)) for u, v in pts]
    g = G('string')
    f = lambda j, t: (W[j][0] + (W[j + 1][0] - W[j][0]) * t, W[j][1] + (W[j + 1][1] - W[j][1]) * t - (1.10, .95)[j] * 4 * t * (1 - t))      # the left one hangs lower: clear of the I of ROSIE'S
    for j in (0, 1):
        g.tube([(*f(j, t / 24)[:1], y, f(j, t / 24)[1]) for t in range(25)], .011, flat('#3a2a3a'), 5)
    ink = flat('#2a2030', .4)
    k = 0
    for j, t, kind in ((0, .10, 'bulb'), (0, .30, 'paper'), (0, .41, 'star'), (0, .52, 'cage'), (1, .22, 'miner'), (1, .45, 'ship'), (1, .68, 'globe'), (1, .90, 'fair')):
        x, z = f(j, t)
        z -= .03
        g.tube([(x, y, z + .03), (x, y, z - .05)], .010, ink, 5)
        z -= .05
        c = '#ffd98a'
        if kind == 'bulb':
            g.lathe([(0, -.17), (.05, -.14), (.062, -.09), (.025, -.02), (.02, 0)], x, y, z, emit('#ffd98a', 8, 2.0), 14)
        elif kind == 'paper':
            c = '#ff6a4a'
            g.lathe([(.05, -.27), (.13, -.21), (.155, -.135), (.13, -.06), (.05, 0)], x, y, z, emit('#ff5a3a', 5, 1.35), 18)
            for q in (0, -.27):
                g.lathe([(.056, q - .012), (.056, q + .012)], x, y, z, ink, 14)
            g.tube([(x, y, z - .28), (x, y, z - .40)], [.012, .02], lum('#ffc83c', .3), 6)
        elif kind == 'cage':
            c = '#ffb347'
            g.lathe([(0, -.19), (.05, -.16), (.055, -.06), (.03, 0)], x, y, z, emit('#ffb347', 7, 1.9), 14)
            for a in range(6):
                q = a * math.pi / 3
                g.tube([(x + .08 * math.cos(q), y + .08 * math.sin(q), z), (x + .085 * math.cos(q), y + .085 * math.sin(q), z - .17), (x, y, z - .23)], .008, paint(RED, .4, .3, .2), 5)
            g.lathe([(.09, -.02), (.09, .02), (0, .03)], x, y, z, ink, 14)
        elif kind == 'star':
            c = '#ff5ac0'
            p = [(x + (.17 if i % 2 == 0 else .075) * math.sin(i * math.pi / 5), y, z - .16 + (.17 if i % 2 == 0 else .075) * math.cos(i * math.pi / 5)) for i in range(11)]
            g.tube(p, .018, emit('#ff6ac8', 8, 2.2), 7)
        elif kind == 'miner':
            c = '#cfe6ff'
            g.lathe([(.07, -.24), (.07, -.19), (.05, -.185), (.05, -.08), (.065, -.075), (.045, 0), (0, .01)], x, y, z, metal('#d8a850', .3), 14)
            g.lathe([(.054, -.18), (.054, -.085)], x, y, z, emit('#dcecff', 6, 1.9), 14)
        elif kind == 'ship':
            c = '#9fe8d8'
            cu = paint('#4a9a8a', .5, .4, .4)
            g.lathe([(.085, -.26), (.09, -.21), (.0, -.20)], x, y, z, cu, 14)
            g.lathe([(.075, -.205), (.082, -.14), (.07, -.07)], x, y, z, emit('#a8f0e0', 6, 1.7), 14)
            g.lathe([(.09, -.07), (.05, -.01), (0, .0)], x, y, z, cu, 14)
        elif kind == 'globe':
            c = '#fff1dc'
            g.ball(x, y, z - .13, .115, emit('#fff1dc', 5, 1.7), 20)
            g.lathe([(.05, -.03), (.03, 0), (0, .01)], x, y, z, brass(), 14)
        else:
            for i, cc in enumerate(('#ffe28a', '#ff7a8a', '#8ad8ff')):
                g.lathe([(0, -.13), (.03, -.11), (.04, -.07), (.018, 0)], x + (i - 1) * .13, y, z + .02 * abs(i - 1), emit(cc, 8, 2.0), 12)
        geo.light('POINT', (x, y - .05, z - .16), 26, c, .14)
        core.K.glow(X_(x), core.SY(z - .14, y), 15, c, .34)
        k += 1
    g.build()
    for u in (940, 990, 1070, 1130):                                            # the four over the sign
        geo.light('SPOT', (X(u), -.70, Z(99) - .16), 95, '#ffdca0', .06, (rad(-24), 0, 0), spot=112)
        bb = G('bulbs noink')
        bb.ball(X(u), -.72, Z(99) - .175, .062, emit('#ffe6b4', 9, 2.4), 12)
        bb.build()
        core.K.glow(u, 110.5, 17, '#ffdca0', .48)
    ins.string_lights(K_(), [(872, 74), (944, 84), (1035, 78), (1128, 86), (1192, 70)], d=-.75, colors=('#ffd98a', '#ffcf7a', '#ffe0a0'), sag=.42, power=10)


K_, X_ = (lambda: core.K), core.U


def ground():
    r = random.Random(12)
    g = G('petals noink')
    for _ in range(46):                                                         # somebody has thrown a dozen dozens
        u, y = r.uniform(874, 1188), r.choice((r.uniform(237, 246), r.uniform(247, 261)))
        x, d, s, c = X(u), D(y), r.uniform(.026, .045), lum(r.choice(PETALS), .12)
        for k in range(5):
            a = k * 1.2566 + u
            g.ball(x + s * math.cos(a), d + s * math.sin(a), .010, s * .72, c, 7, rz=.007)
        g.ball(x, d, .016, s * .5, lum('#ffd84a', .2), 6, rz=.008)
    g.build()
    floor_card(shadow_of_teddy(1), X(1082), D(249.8), 1.95, 2.95, z=.03, name='teddy noink flat')


def print_marks():
    y = -7.4
    q = lambda u, v: (X(u), Z(v, y))
    x, z = q(1172, 82)
    geo.card(on_the_print('crease'), x, z, X(44), 44 / 26.63, y=y, glow=1., name='crease noink sharp')
    x, z = q(1170, 254)
    geo.card(on_the_print('thumb'), x, z, X(52), 20 / 26.63, y=y, glow=.40, name='thumb noink')


# ------------------------------------------------------------------------------------------------ the hour
def last_light():
    """the sun of the room is taken away: it has just gone. What is left is the sky, and every lamp in the street"""
    for o in list(bpy.data.objects):
        if (o.type == 'LIGHT' and (o.data.type == 'SUN' or o.location.x < X(200))) or 'sun screen' in o.name or 'screen' == o.name:
            bpy.data.objects.remove(o)
    rig.sky('#3c4ab0', '#9a70b0', '#40346a', .52)

    def spot(u, y, z, to, w, c, deg, size=.8):
        geo.aim(geo.light('SPOT', (X(u), y, z), w, c, size, spot=deg), to)
    back = D(225)
    for u, t, w in ((975, 942, 900), (1035, 1035, 700), (1095, 1128, 900)):      # over the photographer: warm, on their faces, not on the house
        spot(u, back - 5.4, 3.7, (X(t), back, .95), w, '#ffeacc', 36)
    spot(1035, back - 4.6, 3.2, (X(1035), back, 1.15), 430, '#fff8ea', 17, .4)    # and a little more for the two
    spot(840, back - 1.8, 2.8, (X(935), back, 1.0), 560, '#ff9a4a', 60)           # the last of the sun, down the street
    spot(1192, back - 2.6, 4.6, (X(1168), back, 2.2), 420, '#ffbe78', 50)
    geo.aim(geo.light('AREA', (X(1080), D(262) - 3.2, 3.0), 260, '#ffd8a8', 1.2), (X(1080), D(249), 0))         # a street lamp behind him
    for u, p in ((950, 90), (985, 60), (1035, 110), (1080, 80), (1125, 90)):      # out of the shop, on their shoulders
        geo.aim(geo.light('AREA', (X(u), -.25, 2.9), p, '#ffc27a', 1.2), (X(u), back, 1.3))


def dress(K):
    sprites.sharp = whole
    photo.clear(840, 1230)
    for o in list(bpy.data.objects):                                            # the board on the pavement has gone in: there are chairs to be put out
        if o.type == 'MESH' and o.data.vertices and ('aboard' in o.name or 'card' in o.name):
            c = sum((o.matrix_world @ v.co for v in o.data.vertices), o.location * 0) / len(o.data.vertices)
            if X(1118) < c.x < X(1146) and c.y < -.05 and c.z < 1.2:
                bpy.data.objects.remove(o)
    last_light()
    ground()
    cloth_()
    on_table()
    cake()
    seats()
    walrus()
    under_the_table()
    piano()
    lamps_of_the_town()
    people()
    held()
    print_marks()
