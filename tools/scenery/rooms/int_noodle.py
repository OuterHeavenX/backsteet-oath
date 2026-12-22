"""Fong's Noodles: red and gold steam.

The picture: a small theatre. Under a roof of green glazed tiles the kitchen glows like a stage, fire, ducks and noodle curtains and all; the wall
around it is dark red and gold. Above everybody's head hangs the parade dragon of 1988, the Year of the Long Noodle: it is made of
noodles, and it is looking down at the cart.
The light: the kitchen itself, red lanterns, and on the left the last cool daylight from the canal in the round window.

Small stories
* The old noodle cart, black on one side since the night the fish hall burned in '68, kept like a relic behind a red rope. It gets fresh
  oranges and a light every evening. The framed photograph shows it across the water from the hall: at the edge stands a gray car without lights.
* BOWLS AT ONE SITTING, the house record on a blackboard: ELI 7. His MISSING poster hangs beside it. When he is home (eli_gone_a), a new
  ticket hangs there: ELI EATS FREE.
* Two charred wheel tracks in the lacquer, from the door to the rope, and a brass plate where they start: SHE ROLLED IN HERE.
* The order tickets on the wire: 40 coffees for the police, one soup for a duck.
* The tea cabinet with a tea against everything; the lucky radish; the cat on the flour, who is not for sale either."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from kit import art2d
from kit import inside as ins
from kit import shopfit as sf
from kit.arch import *
from scn import geo
from scn.all import *
from scn.skypaint import fractal

FOOT = 196.
PREVIEW = ['nico', 'tess', 'dogs_brawler', 'townb', 'grays_heavy']
LOOK = dict(ins.LOOKS['warm'], exposure=1.22, shadow_tint='#3a1a3c', light_tint='#ffbe68', tint=.12, bloom=.6)
META = dict(rim=dict(color='#ffc27a', dir=[.4, .8], strength=.42), cast_shadow=dict(dir=[.30, .30], alpha=.16),
            grade=dict(lift='#0e0810', gain='#fff8ec', saturation=1.03, contrast=1.02, vignette=.20))
LIGHTMAP = dict(level=.88, floor=.62, tint=(1.05, 1., .93))
STATES = dict(eli_gone_a=dict(region=(113, 135, 118, 146), requires='boss_rook'))

MARK, BEBAS, SLAB, RYE, PAC = 'PermanentMarker-Regular.ttf', 'BebasNeue-Regular.ttf', 'AlfaSlabOne-Regular.ttf', 'Rye-Regular.ttf', 'Pacifico-Regular.ttf'
LACK, GOLD, INK = '#9a241e', '#e8b84a', '#2a1c1a'
KU0, KU1, KY = 190, 436, 80                                          # the kitchen: opening in the wall


def light(K):
    ins.light(K, 'warm', floor=1.12, wall=.9, high=1.2, pools=[(60, .4), (150, .8), (508, .9), (600, .6)])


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
    return flat(GOLD, .32, .5, .55)


def put(path, u, y, w, h, out=.03, rot=0., glow=.12, name='card sharp', **k):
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
def board_png(w=420, h=300):
    """the house record, in chalk"""
    im = Image.new('RGBA', (w, h), '#26342e')
    d = ImageDraw.Draw(im)
    for i in range(14):
        d.line((0, 20 * i + 7, w, 20 * i - 9), fill='#2a3a33', width=9)
    d.text((w / 2, 32), 'BOWLS AT ONE SITTING', font=art2d.fit(d, 'BOWLS AT ONE SITTING', BEBAS, w * .9, 60), fill='#f4d878', anchor='mm')
    d.line((24, 58, w - 24, 56), fill='#c8d0c0', width=4)
    for i, (n, k, c) in enumerate((('ELI', '7', '#ffb0a0'), ('BENNY', '6', '#f0ecdc'), ('GUS', '5½', '#f0ecdc'), ('NICO', '5', '#f0ecdc'))):
        y = 92 + i * 54
        d.text((28, y), n, font=art2d.font(MARK, 46), fill=c, anchor='lm')
        d.text((232, y), k, font=art2d.font(MARK, 48), fill=c, anchor='mm')
    d.ellipse((196, 62, 268, 120), outline='#ffb0a0', width=5)
    # a bowl with too many noodles, and what happened to number 6
    d.pieslice((296, 120, 396, 220), 0, 180, fill='#e8e4d4')
    for k in range(5):
        d.arc((304 + k * 14, 126, 336 + k * 14, 170), 180, 360, fill='#f4d878', width=6)
    d.line((318, 96, 366, 160), fill='#ffb0a0', width=5)
    d.line((334, 92, 372, 160), fill='#ffb0a0', width=5)
    d.text((346, 262), 'WHO PAYS?', font=art2d.fit(d, 'WHO PAYS?', MARK, 120, 40), fill='#c8d0c0', anchor='mm')
    return im


@art2d.cached
def fire_photo_png(w=420, h=270):
    """1968: the cart on its side of the canal, the hall on the other, and a car that has its lights off"""
    im = Image.new('RGBA', (w, h), '#c8a878')
    d = ImageDraw.Draw(im)
    for y in range(120):
        d.line((0, y, w, y), fill=hexmix('#6a5440', '#d8b888', y / 120))
    d.rectangle((86, 52, 330, 124), fill='#4a382c')                                     # the fish hall
    for k in range(5):
        d.pieslice((86 + k * 49, 30, 135 + k * 49, 76), 180, 360, fill='#55412f')
        d.rectangle((98 + k * 49, 76, 122 + k * 49, 100), fill='#2c201a' if k != 3 else '#1c1410')
    d.rectangle((0, 120, w, 134), fill='#6a5240')
    d.text((208, 111), 'FISH HALL', font=art2d.font(BEBAS, 24), fill='#d8b888', anchor='mm')
    d.rounded_rectangle((338, 98, 406, 122), 7, fill='#7c7c80')                          # the car
    d.polygon([(350, 98), (360, 84), (386, 84), (396, 98)], fill='#6c6c72')
    d.rectangle((363, 88, 383, 97), fill='#2c2a30')
    for x in (354, 392):
        d.ellipse((x - 8, 114, x + 8, 130), fill='#201c20')
    d.rectangle((0, 134, w, 200), fill='#8a7050')                                       # water
    for k in range(40):
        a, y = (k * 97) % w, 138 + (k * 31) % 58
        d.line((a, y, a + 34, y), fill='#a88a64' if k % 2 else '#6a5440', width=3)
    d.rectangle((0, 200, w, h), fill='#b89468')
    d.rectangle((62, 176, 190, 226), fill='#5a2a20')                                    # the cart, new
    d.polygon([(46, 146), (206, 146), (190, 124), (62, 124)], fill='#a84a30')
    for k in range(4):
        d.rectangle((62 + k * 36, 124, 80 + k * 36, 146), fill='#e8d0a0')
    for x in (70, 180):
        d.line((x, 146, x, 178), fill='#3a241c', width=6)
    for x in (92, 160):
        d.ellipse((x - 22, 206, x + 22, 250), outline='#2c1c18', width=6)
    d.ellipse((112, 148, 132, 172), fill='#ffe8b0')
    d.ellipse((216, 148, 244, 178), fill='#d8a880')                                     # and a young man who has hair
    d.pieslice((214, 142, 246, 174), 180, 360, fill='#241a18')
    d.rectangle((212, 178, 248, 232), fill='#f0e4c8')
    d.text((330, 252), 'OCT. 1968', font=art2d.font(MARK, 26), fill='#4a382c', anchor='mm')
    return im


@art2d.cached
def clipping_png(w=220, h=300):
    im = Image.new('RGBA', (w, h), '#e8dcb8')
    d = ImageDraw.Draw(im)
    d.text((w / 2, 20), 'THE HARBOR CALL', font=art2d.fit(d, 'THE HARBOR CALL', RYE, w * .92, 40), fill=INK, anchor='mm')
    d.line((10, 36, w - 10, 36), fill=INK, width=3)
    for i, t in enumerate(('FISH HALL', 'BURNS')):
        d.text((w / 2, 64 + i * 46), t, font=art2d.fit(d, t, SLAB, w * .92, 48), fill='#1c1414', anchor='mm')
    d.rectangle((14, 138, w - 14, 216), fill='#4a4038')
    for k in range(9):
        x = 24 + k * 20
        d.polygon([(x, 212), (x + 12, 150 + (k * 37) % 30), (x + 24, 212)], fill='#d8c8a0' if k % 2 else '#a89878')
    for k in range(7):
        d.line((14, 230 + k * 9, w - 14 - (k * 53) % 40, 230 + k * 9), fill='#8a7e68', width=4)
    return im


@art2d.cached
def cartsign_png(w=640, h=130):
    """the name on the cart; the fire took the end of it"""
    r = random.Random(4)
    im = Image.new('RGBA', (w, h), '#a82a20')
    d = ImageDraw.Draw(im)
    d.rectangle((8, 8, w - 9, h - 9), outline='#e8b84a', width=6)
    d.text((26, h / 2 + 2), "FONG'S NOODLES", font=art2d.fit(d, "FONG'S NOODLES", SLAB, w * .92, 84), fill='#f6cc5a', anchor='lm')
    m = Image.new('L', (w, h), 0)
    q = ImageDraw.Draw(m)
    q.polygon([(w * .70, 0), (w * .64, h * .3), (w * .71, h * .55), (w * .62, h * .8), (w * .68, h), (w, h), (w, 0)], fill=235)
    for k in range(60):
        a, b, s = w * .62 + r.gauss(0, 34), r.uniform(0, h), r.uniform(5, 18)
        q.ellipse((a - s, b - s, a + s, b + s), fill=180)
    im.paste(Image.new('RGBA', (w, h), '#1c1416'), (0, 0), m.filter(ImageFilter.GaussianBlur(5)))
    return im


@art2d.cached
def ticket_png(t, w=90, h=150):
    im = Image.new('RGBA', (w, h), '#fbf4e0')
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 20), fill='#8ac0a8')
    for i, s in enumerate(t.split('|')):
        d.text((w / 2, 46 + i * 34), s, font=art2d.fit(d, s, MARK, w * .90, 40), fill='#26305a' if i else '#b02a24', anchor='mm')
    return im


# ================================================================================================= the shell
@art2d.cached
def tracks_png(lines, w, h, q=6, v=1):
    """two charred lines in the lacquer: lines = polygons in units inside a w x h field"""
    im = Image.new('L', (int(w * q), int(h * q)))
    d = ImageDraw.Draw(im)
    for p in lines:
        d.polygon([(x * q, y * q) for x, y in p], fill=255)
    core = np.asarray(im.filter(ImageFilter.GaussianBlur(1.6)), np.float32) / 255
    heat = np.asarray(im.filter(ImageFilter.GaussianBlur(9)), np.float32) / 255
    r = np.random.default_rng(68)
    rub = fractal(im.width, im.height, w / 30, h / 2.2, r, 4, .55)                 # twenty years of guests have walked over them
    a = np.clip(core * np.clip(1.22 - rub * .78, .22, 1.) + heat * .34, 0, 1)
    out = np.zeros((im.height, im.width, 4), np.uint8)
    out[..., :3] = (34, 15, 12)
    out[..., 3] = (a * 255 * .74).astype(np.uint8)
    return Image.fromarray(out)


@art2d.cached
def plate_png(w=720, h=120, v=2):
    im = Image.new('RGBA', (w, h), '#c39a48')
    d = ImageDraw.Draw(im)
    for i in range(h):                                                             # brass that is wiped every morning
        c = hexmix('#a8863e', '#765420', abs(i / h - .32) * 1.35)
        d.line((0, i, w, i), fill=c)
    r = random.Random(12)
    for _ in range(46):                                                            # and walked on all day
        x, y = r.randrange(w), r.randrange(h)
        d.line((x, y, x + r.randrange(30, 150), y + r.randrange(-3, 4)), fill=r.choice(['#8a6a2c', '#b4934a', '#6e4e1e']), width=r.randrange(1, 4))
    d.rectangle((9, 8, w - 10, h - 9), outline='#4e3614', width=5)
    for x in (30, w - 31):
        d.ellipse((x - 10, h / 2 - 10, x + 10, h / 2 + 10), fill='#6e4e1e', outline='#3a2610', width=3)
        d.line((x - 6, h / 2 - 5, x + 6, h / 2 + 5), fill='#3a2610', width=4)
    d.text((w / 2, h / 2 + 3), 'SHE ROLLED IN HERE', font=art2d.fit(d, 'SHE ROLLED IN HERE', BEBAS, w - 120, 98), fill='#22130a', anchor='mm')
    return im


def shell(K):
    r = ins.Room(K, wall=ins.paper('#c8842c', '#b87224', 'damask'), upper=wood('#4a261e', rough=.6), dado='bead', dado_c='#7a1e1c', dado_y=160, trim='#5a2a1e', rail='wood', rail_y=62, post='post')
    r.window(66, 62, 84, 84, 'canal_day', style='round', sill=None, frame='#8a2a20', beam=1.1, name='day')
    s = r.opening(KU0, KU1, KY, None, 'bare', depth=2.7, wall='#e0c08a', frame=LACK)
    r.done()
    ins.floor(K, ins.boards('#6e3a26', worn=.5, gloss=.34), wear=.07)
    ins.doormat(K)
    K.puddle(0, 236, 640, 124, .08)
    return s


def came_in(K):
    """the night of the fire the wheels were still smoking: their two lines run from the door, round where the counter stands today, to the rope"""
    way = [(X(u), D(y)) for u, y in ((86, 430), (86, 398), (87, 350), (93, 325), (113, 306), (160, 295), (240, 291.5), (330, 291), (410, 289), (452, 279), (472, 260), (479, 240), (483, 222), (490, 205), (505, 196))]
    mid = []
    for i in range(1, len(way) - 2):                                               # a smooth line through these points, in metres on the floor
        a, b, c, e = way[i - 1:i + 3]
        for k in range(10):
            s = k / 10
            mid.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * s + (2 * a[j] - 5 * b[j] + 4 * c[j] - e[j]) * s * s + (3 * b[j] - a[j] - 3 * c[j] + e[j]) * s ** 3) for j in (0, 1)))
    u0, u1, y0, y1 = 60, 530, 200, 400
    lines = []
    for sd in (-.40, .40):                                                         # as far apart as the wheels of the cart
        L, R_ = [], []
        for i in range(1, len(mid) - 1):
            dx, dy = mid[i + 1][0] - mid[i - 1][0], mid[i + 1][1] - mid[i - 1][1]
            n = math.hypot(dx, dy)
            for side, o in ((L, sd - .075), (R_, sd + .075)):
                side.append((round(U(mid[i][0] - dy / n * o) - u0, 2), round(SY(0, mid[i][1] + dx / n * o) - y0, 2)))
        lines.append(tuple(L + R_[::-1]))
    geo.floor_card(tracks_png(tuple(lines), u1 - u0, y1 - y0), X((u0 + u1) / 2), (D(y0) + D(y1)) / 2, X(u1 - u0), D(y0) - D(y1), .008, rough=.95, name='tracks noink flat')
    u, y, w, h = 137, 338, 54, 9.4
    g = G('brass plate flat')
    g.box(X(u - w / 2), X(u + w / 2), D(y + h / 2), D(y - h / 2), 0, .008, brass())
    g.build()
    geo.floor_card(plate_png(), X(u), D(y), X(w), D(y - h / 2) - D(y + h / 2), .012, rough=.5, name='plate noink flat')


# ================================================================================================= x 0..186: window, tank, record
def left(K):
    ins.umbrellas(K, 20)
    g, r = G('greens'), K.rng                                     # what came from the market this morning
    for u, z, kind in ((101, 0, 'greens'), (103, .34, 'roots')):
        x, d = X(u), -.52
        for k in range(3):
            g.box(x - .36, x + .36, d, d + .02, z + .02 + k * .105, z + .105 + k * .105, wood('#b8844a', rough=.7))
        for a in (x - .37, x + .33):
            g.box(a, a + .04, d - .01, d + .42, z, z + .34, wood('#8a5a34', along='z'))
        g.box(x - .34, x + .34, d + .02, d + .40, z + .04, z + .26, flat('#3a2418'))
        for k in range(16):
            a, b = x - .28 + (k % 8) * .08, d + .10 + (k // 8) * .16
            if kind == 'greens':
                g.ball(a, b, z + .34, .062, flat(('#5a9a3a', '#7ab84a', '#4a8a3a')[k % 3], .6), 8, rz=.08)
            else:
                g.tube([(a, b, z + .26), (a + r.uniform(-.03, .03), b, z + .44)], [.05, .025], flat('#f0e8d8' if k % 3 else '#e8803a', .5), 8)
                if k % 2:
                    g.tube([(a, b, z + .43), (a + r.uniform(-.10, .10), b, z + .62)], [.015, .035], flat('#5a9a3a'), 5)
    g.build()
    sf.rice_sacks(K, 60, labels=(('RICE', 'MOON BRAND'), ('FLOUR', 'NO. 1'), ('COFFEE', 'DARK ROAST')))
    sf.fish_tank(K, 150, .72, w=1.75, h=.80, stand='#6a2a20', words='NOT DINNER')
    sf.menu_strips(K, 117, 181, 76, 104, items=(('NOODLES', '2.75', 'bowl'), ('DUMPLING', '1.50', 'bun'), ('BROTH', '1.25', 'broth'), ('TEA', '.50', 'cup')), name='tablet')
    # the record
    g = G('board frame')
    x, z = X(160), Z(130)
    g.box(x - .80, x + .80, -.05, -.01, z - .57, z + .57, wood('#5a3422', rough=.5))
    g.box(x - .70, x + .70, -.10, -.02, z - .60, z - .57, wood('#5a3422', rough=.5))
    g.box(x + .2, x + .3, -.09, -.05, z - .57, z - .545, flat('#f4f0e4'))
    g.build()
    put(board_png(), 160, 130, 1.48, 1.04, .055)
    # Eli
    if K.state != 'eli_gone_a':
        put(art2d.poster('missing'), 124, 132, .50, .70, .02, rot=.04, fade=.05)
    else:
        put(paper_png((('ELI', SLAB, 74, 14, '#b02a24'), ('EATS', MARK, 60, 88, '#1a2450'), ('FREE', MARK, 60, 146, '#1a2450')), '#fbf4e0', 190, 220, '#e0a83a'), 124, 132, .58, .67, .02, rot=-.05, glow=.2)


# ================================================================================================= x 186..440: the kitchen
def kitchen(K, s):
    r = K.rng
    x0, x1, ST = X(KU0), X(KU1), metal('#b4bac2', .30, .1, .3, .5)
    B = 2.62
    g = G('kitchen')
    g.quad(x0 - .4, x1 + .4, 0, 5., B, tiles('#eedcb4', .30, .15, rough=.2, band=(1.9, 2.05, '#b8362a')))
    # shelves with bowls: every guest who comes three times gets one of his own
    cols = ('#e8e0cc', '#3a7a9a', '#c8483a', '#e8b84a', '#5a9a7a', '#f4ecd8')
    for j, z in enumerate((2.35, 2.95, 3.55)):
        g.box(x0, x1, B - .42, B, z - .05, z, wood('#8a4a2a'))
        x = x0 + .25
        while x < X(343):
            k = r.random()
            if k < .60:
                c = r.choice(cols)
                for q in range(r.randint(2, 5)):
                    g.lathe([(.05, 0), (.13, .07), (.145, .10), (.12, .09), (0, .03)], x, B - .22, z + q * .062, flat(c if q % 2 else shade(c, .15), .25), 16)
                x += .34
            elif k < .82:
                c = r.choice(('#8a2a22', '#c89a3a', '#3a5a4a', '#d87a30'))
                h = r.uniform(.24, .34)
                g.lathe([(.10, 0), (.11, .02), (.11, h), (.08, h + .03), (0, h + .03)], x, B - .22, z, flat(c, .3), 14)
                g.lathe([(.112, h * .3), (.112, h * .7)], x, B - .22, z, flat('#f4e8c8'), 14)
                x += .29
            else:
                g.lathe([(.07, 0), (.075, .02), (.075, .26), (.03, .34), (.03, .42), (0, .42)], x, B - .2, z, flat(r.choice(('#2a1a18', '#7a3a1a', '#d8a83a')), .15), 12)
                x += .22
    # hood over the fire, its pipe
    hx = X(292)
    g.prism([(.85, 2.62), (2.2, 2.62), (2.2, 3.5), (1.7, 3.5), (.85, 2.95)], hx - 1.45, hx + 1.45, ST)
    g.box(hx - 1.48, hx + 1.48, .82, .86, 2.58, 2.72, metal('#d8dce2', .2, 0, .2))
    g.box(hx - .4, hx + .4, 1.5, 2.1, 3.5, 5.2, ST)
    for k in range(9):                                            # what a cook reaches for
        a, l = hx - 1.25 + k * .31, r.uniform(.22, .34)
        g.tube([(a, .86, 2.60), (a, .86, 2.60 - l)], .012, ST, 6)
        g.lathe([(0, 0), (.055, .01), (.07, .05), (0, .04)], a, .86, 2.60 - l - .04, iron() if k % 3 else brass(), 10)
    text('the soup decides', hx, 2.98, .30, flat('#a82a20', .5), PAC, y=.835, ext=.006, bev=0., width=2.3, name='sign sharp')
    # the back work bench: cleaver block, pots
    g.box(X(352), x1, 1.5, B, 0, .92, wood('#8a5a34'))
    for u, c in ((362, '#b86a3a'), (424, '#5a7a8a')):              # stock pots, a cleaver in its block
        g.lathe([(.20, 0), (.22, .02), (.22, .30), (.24, .32), (.20, .34), (.05, .38), (.05, .42), (0, .42)], X(u), 2.0, .92, metal(c, .35, .2, .3), 22)
    g.box(X(384), X(398), 1.7, 2.1, .92, 1.06, wood('#c89058'))
    g.box(X(388), X(393), 1.84, 1.86, 1.03, 1.22, ST)
    g.box(X(393), X(398), 1.835, 1.865, 1.14, 1.20, wood('#3a2018'))
    g.build()
    sf.wok_range(K, 252, 332, SY(0, .80), woks=2, hood=False, words='', name='wok')
    living('cook', 'townb', X(292), 1.95, .22, clip=(272, 312, 116, 176), dress=2, wait=[2, 5])
    # noodle curtains, drying in three rows
    g = G('noodles noink')
    for j, (d, z, a, b) in enumerate(((1.9, 3.42, 352, 432), (1.35, 3.18, 346, 424), (.8, 2.98, 354, 432))):
        g.tube([(X(a), d, z), (X(b), d, z)], .022, wood('#a8743c'), 7)
        for e in (a, b):
            g.tube([(X(e), d, z), (X(e), d, 5.2)], .010, iron(), 5)
        x = X(a) + .06
        while x < X(b) - .05:
            if r.random() < .94:
                l = r.uniform(.70, .80) - .04 * j
                m = flat(r.choice(('#d8b468', '#c89c50', '#e4c680')), .6)
                for q in (-.022, .022):
                    g.tube([(x + r.uniform(-.006, .006), d + q, z + .02), (x + r.uniform(-.012, .012), d + q * 1.6, z - l)], .011, m, 4)
            x += .045
    g.build()
    # the counter to the room: red lacquer, calm
    g = G('house counter')
    LQ = paint(LACK, .25, .15, .45, coat=.4)
    g.box(x0 + .02, x1 - .02, -.50, 0, .06, .94, LQ)
    g.box(x0 - .10, x1 + .10, -.60, .10, .94, 1.0, wood('#b8743c', rough=.3))
    g.box(x0, x1, -.47, 0, 0, .06, flat('#1c1014'))
    for k in range(6):                                            # panels with a gilt line
        a = x0 + .10 + k * (x1 - x0 - .2) / 6
        b = a + (x1 - x0 - .2) / 6 - .12
        for q in ((a, b, .18, .20), (a, b, .80, .82), (a, a + .02, .18, .82), (b - .02, b, .18, .82)):
            g.box(q[0], q[1], -.512, -.50, q[2], q[3], flat('#b8842e', .4, .4, .4))
    g.build()
    sf.steamers(K, 218, 1.0, stacks=(5, 7, 4), name='buns')
    sf.coffee_urn(K, 418, 1.0, sign='COFFEE .40|NO ADVICE', name='urn')
    sf.lucky(K, 397, 1.0, 'dumpling', h=.34, name='lucky2')
    g = G('counter things')
    for k, (u, c) in enumerate(((340, '#3a7a9a'), (350, '#e8e0cc'), (360, '#c8483a'))):     # bowls to go out, spoons, a chopstick jar
        for q in range(3 + k % 2):
            g.lathe([(.06, 0), (.15, .07), (.165, .11), (.14, .10), (0, .03)], X(u), -.34, 1.0 + q * .062, flat(c if q % 2 else shade(c, .15), .25), 18)
    g.lathe([(.07, 0), (.08, .02), (.08, .20), (.07, .20), (.06, .05), (0, .05)], X(372), -.3, 1.0, flat('#3a6a5a', .3), 14)
    for q in range(9):
        a = q * .7
        g.tube([(X(372) + .03 * math.cos(a), -.3 + .03 * math.sin(a), 1.05), (X(372) + .075 * math.cos(a), -.3 + .06 * math.sin(a), 1.40)], .009, flat('#d8a860' if q % 3 else '#b8302a'), 5)
    g.lathe([(.07, 0), (.075, .01), (.06, .05), (.012, .08), (.012, .10), (0, .10)], X(384), -.42, 1.0, brass(), 16)          # the bell
    g.build()
    sf.hanging_ducks(K, 196, 246, 96, n=4, d=-.12, rubber_=False, name='ducks')
    # the wire with the orders
    g = G('wire')
    a, b = (X(326), -.10, Z(129, -.10)), (X(434), -.10, Z(128, -.10))
    g.wire(a, b, .07, .008)
    g.build()
    for i, t in enumerate(('NO. 7|2 SOUP|HOT', 'GUS|USUAL|x2', 'POLICE|40|COFFEE', 'DOT|1 SACK|BEANS', 'NO. 4|NO|ONION', '?|SOUP|FOR CAT')):
        f = (i + .6) / 6.3
        x, z = a[0] + (b[0] - a[0]) * f, a[2] - .07 * 4 * f * (1 - f)
        with grab() as o:
            geo.card(ticket_png(t), x, z - .20, .27, .43, y=-.115, glow=.2, name='card sharp')
            q = G('peg')
            q.box(x - .012, x + .012, -.13, -.09, z - .03, z + .04, wood('#c89050'))
            q.build()
        if i in (1, 4):
            K.sprite(f'ticket{i}', 'sway', U(x), SY(z, -.1), o, amp=[4.0, 3.2][i // 4], speed=1.1 + .2 * i)
    # light: a bright, warm stage
    geo.light('AREA', ((x0 + x1) / 2, .5, 4.6), 235, '#ffd08a', 6.5, (math.radians(24), 0, 0), .8)
    geo.light('AREA', (X(292), 1.5, 2.55), 70, '#ffdca0', 2.2, (0, 0, 0), .6)
    geo.light('POINT', (X(292), .7, 1.25), 26, '#ff8a3a', .3)
    geo.light('AREA', (X(385), .2, 3.6), 24, '#ffe0a0', 2.6, (math.radians(35), 0, 0), .6)
    K.glow(292, 150, 60, '#ffb45a', .20, 'flame', rim=.4)
    K.glow(385, 128, 66, '#ffd890', .13)
    for u, y in ((272, 146), (314, 146), (218, 146), (418, 146)):
        K.add_ambient('steam', u, y, w=20, h=8, rate=2.2 if u in (272, 314) else 1.2)


def canopy(K):
    """the roof over the stage: glazed tiles, corners that turn up, the name"""
    a, b, n = X(KU0 - 14), X(KU1 + 14), 46
    GL, GL2 = paint('#2f7a5c', .18, .1, .4, coat=.6), paint('#256a52', .18, .1, .4, coat=.6)
    up = lambda x: .42 * abs(2 * (x - a) / (b - a) - 1) ** 7
    R0, E0 = (-.02, 5.62), (-1.12, 4.72)                         # ridge and eave: (depth, height)
    g = G('canopy')
    for i in range(n + 1):
        x = a + (b - a) * i / n
        k = up(x)
        pts = [(x, R0[0] + (E0[0] - R0[0]) * t, R0[1] + (E0[1] - R0[1]) * t - .10 * math.sin(math.pi * t) + k * t) for t in (0, .25, .5, .75, 1.)]
        g.tube(pts, .062, GL if i % 2 else GL2, 8)
        g.lathe([(0, -.012), (.066, -.012), (.066, .012), (0, .012)], x, E0[0] - .015, E0[1] + k, gilt(), 12, 'y')
    m = 30
    g.sheet(lambda u, v: (a + (b - a) * u, R0[0] + (E0[0] - R0[0]) * v, R0[1] + (E0[1] - R0[1]) * v - .10 * math.sin(math.pi * v) + up(a + (b - a) * u) * v - .03), m, 6, GL2)
    red = paint(LACK, .3, .1, .4, coat=.3)
    for q in range(m):                                            # the beam under the eave
        p, e = a + (b - a) * q / m, a + (b - a) * (q + 1) / m
        k = (up(p) + up(e)) / 2
        g.box(p, e, E0[0] + .06, E0[0] + .16, E0[1] - .28 + k, E0[1] - .05 + k, red)
        if q % 2:
            g.box(p + .06, e - .06, E0[0] + .045, E0[0] + .06, E0[1] - .20 + k, E0[1] - .13 + k, gilt())
    g.tube([(a - .02, -.05, 5.66), (b + .02, -.05, 5.66)], .10, GL2, 10)
    for x, f in ((a, -1), (b, 1)):                                # ridge ends: two small fish that stand on their heads against fire
        g.ball(x, -.10, 5.80, .15, gilt(), 12, rz=.20)
        g.tube([(x, -.10, 5.9), (x + f * .08, -.10, 6.0), (x + f * .02, -.10, 6.12)], [.10, .06, .02], gilt(), 8)
        for t in (-.12, .12):
            g.tube([(x + f * .02, -.10, 6.08), (x + f * .02 + t, -.10, 6.22)], [.03, .008], gilt(), 6)
    x, w = X(313), 2.55                                           # the board with the name
    g.box(x - w, x + w, -.36, -.22, 5.62, 6.32, paint('#241418', .25, .1, .3, coat=.4))
    for q in ((x - w, x + w, 5.62, 5.67), (x - w, x + w, 6.27, 6.32), (x - w, x - w + .05, 5.62, 6.32), (x + w - .05, x + w, 5.62, 6.32)):
        g.box(q[0], q[1], -.39, -.35, q[2], q[3], gilt())
    g.build()
    text("FONG'S NOODLES", x, 5.97, .40, emit('#ffc24a', 1.5, 1.3), SLAB, y=-.38, ext=.02, width=4.5, name='sign sharp')
    geo.light('AREA', (x, -1.7, 6.9), 26, '#ffc880', 4.5, (math.radians(50), 0, 0), .4)
    # lanterns under the eave, no two on the same cord
    for i, (u, y, rr, sh) in enumerate(((186, 104, .24, 'round'), (258, 98, .19, 'flat'), (334, 98, .19, 'flat'), (441, 104, .24, 'round'))):
        ins.lantern(K, u, y, d=-1.0, r=rr, shape=sh, power=16, name=f'eave{i}')
    K.glow(186, 104, 26, '#ff8a4a', .16, 'flame')
    K.glow(441, 104, 26, '#ff8a4a', .16, 'flame')


# ================================================================================================= x 440..640: the relic
def cart(K):
    """two wheels, a roof, eleven winters. The right side was the one that faced the fire"""
    r = K.rng
    cx = X(508)
    x0, x1, d0, d1 = cx - 1.32, cx + 1.32, -1.02, -.22
    burn = lambda x: max(0., min(1., (x - cx + .50) / .85))
    g = G('cart')
    CH = flat('#2c2320', .9)
    n = 15
    for i in range(n):                                            # the box, plank by plank
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        t = min(1., max(0., burn((a + b) / 2) + r.uniform(-.12, .12)))
        m = wood(hexmix('#9a3a28', '#1c1618', t), rough=.5 + .4 * t, along='z') if t < .9 else CH
        top = .98 - (r.uniform(0, .16) if t > .8 else 0)
        g.box(a + .005, b - .005, d0, d0 + .035, .42, top, m)
        g.box(a, b, d0, d1, .40, .44, m)
    g.box(x0, cx + .3, d0 - .08, d1, .98, 1.03, wood('#b8743c', rough=.45))
    g.box(cx + .3, x1, d0 - .06, d1, .97, 1.01, CH)
    g.box(x0, x1, d1, d1 + .03, .42, 1.0, CH)
    for u, h, t in ((x0 + .06, 2.40, 0), (x1 - .10, 2.24, 1)):    # posts: one still straight
        for y in (d0 + .05, d1 - .05):
            g.tube([(u, y, 1.0), (u - (.09 if t else 0), y, h)], .032, CH if t else wood('#8a3a28', along='z'), 7)
    # the roof: striped canvas on the left, bare ribs on the right
    N = 12
    for i in range(N):
        a, b = x0 - .16 + (x1 - x0 + .28) * i / N, x0 - .16 + (x1 - x0 + .28) * (i + 1) / N
        t = burn((a + b) / 2)
        za, zb = 2.68 - .20 * (i / N) ** 2, 2.68 - .20 * ((i + 1) / N) ** 2
        g.tube([(a, d0 - .14, za - .24), (a, (d0 + d1) / 2, za), (a, d1 + .05, za - .24)], .016, CH if t > .3 else wood('#7a4a2c'), 5)
        if i < N * .66:
            c = '#d8483a' if i % 2 else '#f2dca8'
            c = hexmix(c, '#2a1c18', min(.85, t * .9))
            m = cloth(c)
            full = 1. if i < N * .55 else .55
            g.poly([(a, d0 - .16, za - .25), (b, d0 - .16, zb - .25), (b, (d0 + d1) / 2, zb + .015), (a, (d0 + d1) / 2, za + .015)][:4], m)
            z = za - .25
            drop = .20 * full
            g.poly([(a, d0 - .165, z), (b, d0 - .165, z), (b, d0 - .17, z - drop * .7), ((a + b) / 2, d0 - .17, z - drop), (a, d0 - .17, z - drop * .7)][::-1], m)
        else:                                                     # rags that the wind and the water left
            q = r.uniform(.08, .30)
            g.poly([(a + .02, d0 - .15, za - .24), (a + .13, d0 - .15, za - .25), (a + .10, d0 - .15, za - .25 - q), (a + .05, d0 - .15, za - .25 - q * .7)][::-1], cloth(('#4a2a22', '#3a2e28', '#5a4a3a')[i % 3]))
            g.tube([(a, d0 - .14, za - .24), (b, d0 - .14, zb - .24)], .014, CH, 5)
    # wheels, one lost two spokes
    for w, u in enumerate((cx - .78, cx + .74)):
        m = wood('#6a3a26') if w == 0 else CH
        y = d0 - .10
        g.lathe([(.36, -.025), (.42, -.025), (.42, .025), (.36, .025), (.36, -.025)], u, y, .42, m, 30, 'y')
        g.lathe([(0, -.05), (.07, -.05), (.07, .05), (0, .05)], u, y, .42, iron(), 14, 'y')
        for k in range(10):
            if w and k in (2, 3):
                continue
            e = k * math.pi / 5 + .2
            g.tube([(u, y, .42), (u + .37 * math.cos(e), y, .42 + .37 * math.sin(e))], .018, m, 5)
    g.tube([(x0 + .1, d0 + .1, .86), (x0 - .28, d0 + .02, .92)], .028, wood('#8a5a34'), 7)       # the handle, worn thin by one pair of hands
    g.tube([(x0 - .28, d0 - .06, .92), (x0 - .28, d1, .92)], .026, wood('#a8743c'), 7)
    # what stands on it now
    for q, (a, y, z) in enumerate(((-.10, 0, 0), (.02, 0, 0), (-.04, -.09, 0), (-.04, -.03, .10))):
        g.ball(cx - .70 + a, -.62 + y, 1.12 + z, .062, flat('#f08a2a', .5), 12)
    g.lathe([(.05, 0), (.14, .03), (.17, .05), (0, .04)], cx - .74, -.64, 1.03, flat('#e8e0cc', .2), 18)
    g.lathe([(.20, 0), (.26, .02), (.27, .26), (.24, .26), (.22, .04), (0, .04)], cx + .02, -.62, 1.03, metal('#8a7a6a', .5, .5, .8), 20)   # the first pot
    g.lathe([(.06, 0), (.07, .08), (.05, .08), (0, .05)], cx - .36, -.80, 1.03, brass(), 14)
    for q in (-.02, 0., .02):
        g.tube([(cx - .36 + q, -.80, 1.08), (cx - .36 + q * 1.6, -.80, 1.36)], .006, flat('#a8302a'), 4)
    g.build()
    g = G('cart board')
    g.box(cx - 1.24, cx + 1.18, d0 + .02, d0 + .05, 1.62, 2.12, CH)
    g.build()
    geo.card(cartsign_png(), cx - .03, 1.87, 2.36, .47, y=d0 + .012, glow=.16, name='card sharp')
    # the little oil lamp that is never let go out
    with grab() as o:
        q = G('flame')
        q.ball(cx - 1.08, -.66, 1.40, .035, emit('#ffd070', 9., 5.), 10, rz=.075)
        q.build()
        geo.light('POINT', (cx - 1.08, -.70, 1.45), 9, '#ffb050', .05)
    g = G('oil lamp')
    g.lathe([(.09, 0), (.10, .02), (.05, .08), (.09, .14), (.09, .24), (.02, .28), (0, .28)], cx - 1.08, -.66, 1.03, brass(), 16)
    p = G('chimney noink flat')
    p.lathe([(.05, .26), (.075, .36), (.05, .52)], cx - 1.08, -.66, 1.03, glass(refl=.12, dirt=.05), 14)
    p.build()
    # posts and a red rope: a relic is a relic
    for u in (452, 508, 564):
        x, y = X(u), -1.55
        g.lathe([(.15, 0), (.15, .02), (.03, .05), (.022, .09), (.022, .80), (.04, .82), (.05, .87), (0, .92)], x, y, 0, brass(), 16)
    for a, b in ((452, 508), (508, 564)):
        g.wire((X(a), -1.55, .80), (X(b), -1.55, .80), .20, .026, cloth('#b0242c'), 16)
    g.build()
    K.flicker('oil', (462, 494, 130, 184), o, 'buzz', every=[2.5, 7])
    K.glow(U(cx - 1.08), 166, 26, '#ffb050', .16, link='oil')
    K.add_ambient('smoke', U(cx - .36), 164, w=3, h=3, rate=.5)
    # its history on the wall
    g = G('frames')
    for u, y, w, h in ((494, 92, 1.52, 1.02), (537, 91, .74, .98)):
        x, z = X(u), Z(y)
        g.box(x - w / 2 - .06, x + w / 2 + .06, -.045, -.01, z - h / 2 - .06, z + h / 2 + .06, wood('#3a1e18', rough=.35))
        g.box(x - w / 2 - .015, x + w / 2 + .015, -.05, -.045, z - h / 2 - .015, z + h / 2 + .015, gilt())
    g.build()
    put(fire_photo_png(), 494, 92, 1.50, 1.0, .056, glow=.2)
    put(clipping_png(), 537, 91, .72, .96, .056, rot=0, glow=.15)
    put(paper_png((('SHE STILL SMELLS OF SMOKE.', BEBAS, 60, 12, '#3a2410'), ('SO DO I.', BEBAS, 60, 74, '#3a2410')), '#e0b050', 420, 140, '#8a5a1c'), 508, 116, 1.42, .40, .03, glow=.2)
    geo.light('SPOT', (cx - .3, -2.6, 4.6), 210, '#ffdca8', .25, aim_at((cx - .3, -2.6, 4.6), (cx, -.6, .95)), spot=52)


def aim_at(a, b):
    from mathutils import Vector
    return tuple((Vector(b) - Vector(a)).to_track_quat('-Z', 'Y').to_euler())


def right(K):
    ins.calendar(K, 569, 128, pic='cup', month='AUGUST', ring=17, word='DUCK!')
    ins.telephone(K, 460, 140, c='#2a2428')
    put(paper_png((('TAKE-OUT?', BEBAS, 60, 10, '#b02a24'), ('WALK.', BEBAS, 60, 68, '#b02a24')), '#fff2d0', 200, 130), 461, 120, .52, .34, .03, rot=.04, glow=.15)
    sf.rice_sacks(K, 440, y=211, n=1, labels=(('COFFEE', 'FOR DOT'),), pet=None, name='dotsack')
    sf.tea_cabinet(K, 604, w=1.72, h=2.2)
    sf.lucky_shelf(K, 603, 122)
    K.glow(604, 160, 26, '#ffc880', .15)


# ================================================================================================= above the heads: the dragon
def dragon(K):
    r = K.rng
    D0 = -1.5
    P = lambda t: (20 + 548 * t, 16 - 11 * math.cos((20 + 548 * t - 313) / 160 * math.pi) + (9 * (t - .85) / .15 if t > .85 else 0))           # its back, in units
    n = 62
    g = G('dragon')
    for i in range(n):
        t = i / (n - 1)
        u, y = P(t)
        k = min(1., .55 + t * 3) * (1 if t < .93 else 1 - (t - .93) * 2)
        x, z, q = X(u), Z(y, D0), .27 * k
        g.ball(x, D0, z, q * .98, paint('#d8402c' if i % 2 else '#e86a2c', .45, .1, .3), 16)
        g.tube([(x, D0 - .02, z + q * .8), (x - .10, D0 - .02, z + q * 1.55)], [.07 * k, .012], gilt(), 6)               # comb
        if i % 3 == 0:
            g.lathe([(q * 1.03, -.02), (q * 1.05, 0), (q * 1.03, .02)], x, D0, z, gilt(), 20, 'x')
    for i in range(5, n, 11):                                     # the strings it hangs on
        u, y = P(i / (n - 1))
        g.tube([(X(u), D0, Z(y, D0) + .2), (X(u), D0, Z(-60, D0))], .010, flat('#2a1a18'), 5)
    for j in range(9):                                            # a tail of noodles
        g.tube([(X(20), D0, Z(P(0)[1], D0)), (X(13) - .03 * j, D0 + .03 * (j - 4), Z(P(0)[1] + 3 + j, D0)), (X(6 + j * 1.3), D0, Z(P(0)[1] + 18 + (j * 5) % 9, D0))], .018, flat('#f4dc9a'), 5)
    for t in (.30, .72):                                          # four short legs with oven gloves
        u, y = P(t)
        for s in (-6, 7):
            g.tube([(X(u + s), D0 - .1, Z(y + 4, D0)), (X(u + s + 3), D0 - .15, Z(y + 15, D0))], .07, paint('#e86a2c'), 8)
            g.ball(X(u + s + 4), D0 - .15, Z(y + 18, D0), .12, cloth('#f2dca8'), 10)
    g.build()
    # the head: it sways a little and looks at the cart
    with grab() as o:
        g = G('dragon head')
        hx, hz, hy = X(577), Z(33, D0), D0 - .12
        red, hot = paint('#d8402c', .4, .1, .3), paint('#dc5a28', .4, .1, .3)
        cream, dark = flat('#fff0cc', .5), flat('#241418', .3)
        g.ball(hx, hy, hz, .43, red, 22, rz=.40)
        g.ball(hx - .36, hy - .10, hz - .13, .32, hot, 20, rz=.20)                    # muzzle, looks to the left and down
        g.ball(hx - .30, hy - .08, hz - .36, .26, red, 18, rz=.11)                    # lower jaw
        g.box(hx - .56, hx - .12, hy - .30, hy - .20, hz - .29, hz - .245, dark)
        for k in range(5):
            g.tube([(hx - .54 + k * .095, hy - .33, hz - .235), (hx - .54 + k * .095, hy - .33, hz - .31)], [.028, .004], cream, 6)
        for q in (-.52, -.40):
            g.ball(hx + q, hy - .36, hz - .05, .032, dark, 8)
        for q, s in ((-.24, .125), (.06, .14)):                                      # eyes: one a tea bowl, one a soup bowl
            g.ball(hx + q, hy - .34, hz + .17, s, cream, 16)
            g.ball(hx + q - .035, hy - .34 - s * .82, hz + .13, s * .45, dark, 12)
            g.tube([(hx + q - .13, hy - .42, hz + .30), (hx + q + .13, hy - .40, hz + .35)], .030, gilt(), 7)
        for q, e in ((-.10, -.10), (.20, .20)):                                      # horns: chopsticks
            g.tube([(hx + q, hy, hz + .32), (hx + q + e + .12, hy, hz + .86)], [.035, .018], flat('#d8a860'), 7)
        for k in range(16):                                                          # beard and mane are noodles
            a = hx - .50 + k * .036
            l = .42 + .16 * math.sin(k * 1.9)
            g.tube([(a, hy - .16, hz - .42), (a + .05 * math.sin(k), hy - .18, hz - .42 - l * .6), (a + .10 * math.sin(k * 1.3), hy - .16, hz - .42 - l)], .017, flat('#f8e2a4' if k % 3 else '#e8c878'), 5)
        for k in range(14):
            e = -.5 + k * .19
            g.tube([(hx + .20 * math.cos(e) + .12, hy + .05, hz + .36 * math.sin(e)), (hx + .48 * math.cos(e) + .16, hy + .02, hz + .44 * math.sin(e) - .06), (hx + .60 * math.cos(e) + .12, hy, hz + .40 * math.sin(e) - .30)], .020, flat('#f8e2a4' if k % 3 else '#e8c878'), 5)
        for s, k in ((-1, 1.), (1, .8)):                              # a moustache of the long kind
            g.tube([(hx - .50, hy - .34, hz - .16), (hx - .66 * k - .08, hy - .40, hz - .12), (hx - .84 * k, hy - .40, hz - .34 - .10 * s), (hx - .78 * k, hy - .40, hz - .62 - .10 * s), (hx - .92 * k, hy - .40, hz - .80 - .10 * s)], [.034, .032, .028, .022, .008], flat('#f8e2a4'), 7)
        for q in (-.02, .30):
            g.tube([(hx + q, hy, hz + .3), (hx + q, hy, Z(-60, D0))], .010, flat('#2a1a18'), 5)
        g.build()
    K.sprite('dragon', 'sway', 577, -30, o, amp=1.1, speed=.45)
    geo.light('AREA', (X(570), -3.4, Z(20)), 70, '#ffc890', 1.2, (math.radians(80), 0, 0), 1.2)
    geo.light('AREA', (X(250), -3.6, Z(10)), 90, '#ffb878', 8., (math.radians(80), 0, 0), 1.)


def lamps(K):
    ins.lantern(K, 130, 56, d=-1.9, r=.30, power=36, name='lant0')
    ins.lantern(K, 454, 66, d=-2.0, r=.27, shape='long', c='#e8a02c', power=30, name='lant1')
    ins.lantern(K, 562, 78, d=-1.2, r=.18, shape='round', power=14, name='lant2')
    K.glow(130, 56, 30, '#ff8a4a', .18, 'flame')
    K.glow(454, 66, 28, '#ffb04a', .16, 'flame')


# ================================================================================================= nearer than everybody
def grow(g, u, d, k):
    """a foreground piece is nearer than the room: k times as large, its foot stays where it is"""
    g.v[:] = [(X(u) + (p[0] - X(u)) * k, d + (p[1] - d) * k, p[2] * k) for p in g.v]


def front(K):
    d = D(392)
    with grab() as o:                                             # a jar of chopsticks and a sauce bottle on the nearest table
        g = G('fg jar')
        x = X(560)
        g.lathe([(.20, 0), (.23, .04), (.23, .46), (.21, .50), (.18, .46), (.18, .05), (0, .05)], x, d, 0, flat('#8a2a22', .3), 24)
        for k in range(13):
            a = k * 1.9
            g.tube([(x + .08 * math.cos(a), d + .08 * math.sin(a), .1), (x + .20 * math.cos(a), d + .15 * math.sin(a), .92 + .05 * math.sin(k * 3.1))], .016, flat('#d8a860' if k % 4 else '#c8483a'), 6)
        g.lathe([(.12, 0), (.13, .03), (.13, .36), (.05, .48), (.05, .58), (.065, .58), (.065, .66), (0, .66)], x + .52, d, 0, flat('#4a1c14', .2), 18)
        grow(g, 560, d, 1.5)
        g.build()
    K.front('jar', [(564, 396)], o, parallax=1.2, soft=.4)
    with grab() as o:                                             # the lantern over the door, so near that one could knock on it
        g = G('fg lantern')
        x, z = X(206), Z(4, d)
        prof = [(.10 + .42 * math.sin(math.pi * k / 14) ** .7, -.36 + .72 * k / 14) for k in range(15)]
        g.lathe(prof, x, d, z, flat('#a82a20', .7), 26)
        for s in (-.40, .36):
            g.lathe([(0, 0), (.17, 0), (.17, .05), (0, .05)], x, d, z + s, gilt(), 18)
        for k in range(9):
            g.tube([(x - .06 + k * .015, d, z - .40), (x - .08 + k * .02, d, z - .95)], .012, flat('#d8a03a'), 5)
        g.build()
    K.front('lantern', [(206, 20)], o, parallax=1.15, soft=.5)


def build(K):
    s = shell(K)
    with own(K, 5):
        left(K)
    with own(K, 6):
        kitchen(K, s)
    canopy(K)
    with own(K, 7):
        cart(K)
    with own(K, 8):
        right(K)
    with own(K, 9):
        dragon(K)
        lamps(K)
        front(K)
    came_in(K)
    K.glow(66, 104, 46, '#e8f0dc', .14)
    K.add_ambient('water_shimmer', 66, 124, w=60, h=24, rate=1.6)
    K.add_ambient('dust_motes', 60, 170, w=110, h=110, rate=1.0)
