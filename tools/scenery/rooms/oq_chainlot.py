"""Chain Lot. One picture: number 12 was torn down and its party wall still wears the wallpaper, a staircase of brick that steps down
into the biggest evening sky of the game. Behind the fence the bare lot with a front door that nobody demolished, on the right the
Dog House, a clubhouse made of car parts, and the locked underpass to Canal Market.

Light: the low sun comes from the left over the roofs of Brickrow. It paints the upper half of every wall gold, the yard lies in blue shade
with a few long tongues of sun; behind the fence the whole lot is lit and the wire throws its net on the dust.

Stories: 1. three storeys of somebody's life on a wall (a child's stars, roses, a cat on the mantelpiece where no floor is left, half a
staircase, a bathroom with the paper still waving); 2. BRICKROW HOOPS 1974 under the gang's DOGS, and the ball court that comes back;
3. Mrs. A. hangs her washing in the gang's lot and nobody dares to touch it; 4. RIVERVIEW LOFTS, coming soon for the fourth year;
5. BEWARE OF DUKE (the dog is fine): PRINCESS sleeps on a satin cushion."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from district import old_quarter as dq
from kit import life as lf
from kit import street as st
from kit import works as wk
from kit.arch import *
from scn.all import *

PREVIEW = ['nico', 'dogs_brawler', 'townb', 'dogs_heavy', 'duke', 'townc', 'dogs_brawler', 'townd']
STATES = dict(
    ball_court=dict(region=(178, 760, 86, 300), requires='boss_duke', entry=True),             # "It is a ball court again": net, lines, jackets, a stand
    eli_gone_lot=dict(region=(241, 263, 148, 186), requires='boss_rook'),                      # after ball_court: its place on the wall lies inside that one
    gate_open=dict(region=(1298, 1440, 100, 300), requires='boss_duke'),           # the leaves folded back, Market Gate behind the tunnel
)
# the skyline stands low here: no tenements close by, only roofs far off, and above them nothing but evening
def _low(**down):
    """the district's layers named here, each moved down by so many units"""
    return [dict(k, y=k['y'] + down[k['name']], to=k['to'] + down[k['name']]) for k in dq.LAYERS if k['name'] in down]


LAYERS = _low(sky=0, far=52, mid2=70)


def AWAY(K):
    """the wreck (prop 2) stood in the middle of the court; the children have it at the edge now, as their stand (prop 8)"""
    return (2,) if K.state == 'ball_court' else (8,)


SUNLIT = [(470, 640, 252, 300), (700, 800, 262, 326), (905, 1090, 246, 296), (60, 190, 286, 330), (1180, 1290, 300, 336)]
RED, CREAM, BLUE = '#b8382e', '#efe4cc', '#3a5a86'


def SHADE(K):
    """the gable across the street on the party wall; no houses in front of the lot; a roof line across the Dog House"""
    return [(-140, 118), (24, 122), (70, 100), (116, 124), (250, 140), (330, 168), (378, 214), (930, 214), (985, 166), (1090, 160), (1130, 146), (1180, 160), (1300, 164),
            (1301, 122), (1500, 112)]


# ================================================================================================= pictures
def _fbm(w, h, seed, cells=(5, 11, 26)):
    r, out = np.random.default_rng(seed), np.zeros((h, w), np.float32)
    for k, c in enumerate(cells):
        a = r.random((max(2, c * h // max(w, h) + 2), max(2, c * w // max(w, h) + 2))).astype(np.float32)
        out += np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255 * .5 ** k
    return out / sum(.5 ** k for k in range(len(cells)))


@art2d.cached
def remnant(kind, w, h, seed=0, sides='lrtb', torn=.5):
    """what is left of a room on its party wall: paper over plaster over bricks (clear). sides = edges where it frays"""
    r = random.Random(seed)
    base = {'stars': '#33406e', 'rose': '#d8a49a', 'hall': '#5f7a5c', 'bath': '#a9cdd0', 'lime': '#b9a693', 'kitchen': '#e0bf6a'}[kind]
    im = Image.new('RGB', (w, h), base)
    d = ImageDraw.Draw(im)
    if kind == 'stars':
        for _ in range(w * h // 1900):
            x, y, q = r.uniform(0, w), r.uniform(0, h), r.choice((3, 4, 7))
            d.polygon([(x + (q if k % 2 else q * .4) * math.cos(k * math.pi / 5 + .3), y + (q if k % 2 else q * .4) * math.sin(k * math.pi / 5 + .3)) for k in range(10)], fill=r.choice(('#f0dc90', '#e8e0d0', '#f0b860')))
        d.ellipse((w * .70, h * .12, w * .70 + 62, h * .12 + 62), fill='#f0dc9a')
        d.ellipse((w * .70 + 18, h * .12 - 5, w * .70 + 74, h * .12 + 50), fill=base)
        for x, y in ((w * .30, h * .42), (w * .88, h * .64)):          # rockets
            d.polygon([(x - 11, y + 24), (x - 11, y - 8), (x, y - 32), (x + 11, y - 8), (x + 11, y + 24)], fill='#d85a48')
            d.ellipse((x - 5, y - 9, x + 5, y + 1), fill='#cfe6ee')
            d.polygon([(x - 11, y + 8), (x - 21, y + 28), (x - 11, y + 22)], fill='#e8e0d0')
            d.polygon([(x + 11, y + 8), (x + 21, y + 28), (x + 11, y + 22)], fill='#e8e0d0')
            d.polygon([(x - 7, y + 26), (x + 7, y + 26), (x, y + 48)], fill='#f0b040')
    elif kind == 'rose':
        for x in range(0, w, 52):
            d.rectangle((x, 0, x + 25, h), fill='#e6bcae')
            d.line((x + 25, 0, x + 25, h), fill='#c07a72', width=2)
        for i, x in enumerate(range(12, w, 26)):
            for y in range(14 + (i % 2) * 26, h, 52):
                d.line((x, y + 4, x + 6, y + 18), fill='#6a8a5a', width=3)
                d.ellipse((x - 7, y - 7, x + 7, y + 7), fill='#b84a56')
                d.ellipse((x - 3, y - 4, x + 4, y + 2), fill='#e08a8a')
        d.rectangle((0, 0, w, 16), fill='#a8565a')
    elif kind == 'hall':
        for x in range(0, w, 30):
            for y in range(0, h, 40):
                q = 15 * (y // 40 % 2)
                d.polygon([(x + q, y), (x + q + 10, y + 18), (x + q, y + 36), (x + q - 10, y + 18)], fill='#7d9670')
    elif kind in ('bath', 'kitchen'):
        lo = 0 if kind == 'bath' else int(h * .45)
        for x in range(0, w, 17):
            for y in range(lo, h, 17):
                k = r.uniform(-14, 10)
                c = (206, 224, 222) if kind == 'bath' else ((224, 216, 196) if (x // 17 + y // 17) % 2 else (92, 138, 132))
                d.rectangle((x, y, x + 15, y + 15), fill=tuple(int(v + k) for v in c))
        d.rectangle((0, lo, w, lo + 10), fill='#3f7a8c' if kind == 'bath' else '#8a3a30')
    for _ in range(3 if kind in ('rose', 'hall', 'stars') else 0):                # cleaner patches where pictures hung, with the nail
        x, y, a, b = r.uniform(.1, .8) * w, r.uniform(.18, .45) * h, r.uniform(28, 50), r.uniform(34, 56)
        q = im.crop((int(x), int(y), int(x + a), int(y + b)))
        im.paste(Image.blend(q, Image.new('RGB', q.size, '#fff4e0'), .28), (int(x), int(y)))
        ImageDraw.Draw(im).ellipse((x + a / 2 - 2, y - 8, x + a / 2 + 2, y - 4), fill='#2a2028')
    n, n2 = _fbm(w, h, seed), _fbm(w, h, seed + 50, (3, 40))
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    e = np.full((h, w), 9e3, np.float32)
    for s, q in dict(l=xx, r=w - xx, t=yy, b=h - yy).items():
        if s in sides:
            e = np.minimum(e, q)
    v = n + np.clip(e / 60, 0, 1) * .5 - .32
    a = np.asarray(im, np.float32)
    a = a * (.80 + .4 * n2[..., None])                                              # damp and years
    a *= (1 - .30 * np.clip((yy / h - .6) / .4, 0, 1) * n)[..., None]
    paper = np.clip((v - torn) * 60, 0, 1)
    rim = np.clip((v - torn + .022) * 90, 0, 1)
    plaster = np.clip((v - torn + .13) * 60, 0, 1)
    pl = np.array([196, 178, 160], np.float32) * (.72 + .5 * n2[..., None])
    a = a * paper[..., None] + (1 - paper[..., None]) * (np.array([236, 226, 206]) * rim[..., None] + pl * (1 - rim[..., None]))
    out = Image.fromarray(np.dstack([np.clip(a, 0, 255), plaster * 255]).astype(np.uint8), 'RGBA')
    return out


@art2d.cached
def lofts(w=900, h=390):
    """RIVERVIEW LOFTS: happy people, a river that is not there, four years of Coming Soon, and what the neighbours think"""
    im = Image.new('RGB', (w, h), '#e9edf0')
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / h
        d.line((0, y, w * .56, y), fill=(int(150 + 90 * t), int(196 + 30 * t), int(226 - 10 * t)))
    r = random.Random(4)
    for i in range(6):                                                                      # glass towers on a glass river
        x0, t = 20 + i * 82, (150, 90, 40, 74, 130, 170)[i]
        d.rectangle((x0, t, x0 + 72, 292), fill=('#7f96ac', '#93a9bc')[i % 2])
        for y in range(t + 8, 286, 13):
            d.line((x0 + 5, y, x0 + 67, y), fill='#cfe0ea', width=5)
    d.rectangle((0, 292, int(w * .56), h), fill='#5aa0c0')
    for _ in range(40):
        x, y = r.uniform(0, w * .5), r.uniform(298, h)
        d.line((x, y, x + r.uniform(14, 50), y), fill='#bfe4ee', width=3)
    for x, c, hr, s in ((330, '#e8e0d4', '#5a3a28', 1.), (418, '#e0a04a', '#d8a850', .94)):   # the happy couple
        d.ellipse((x - 58 * s, 262, x + 58 * s, 480), fill=c)
        d.rectangle((x - 13, 232, x + 13, 272), fill='#d89a7a')
        d.ellipse((x - 38 * s, 152, x + 38 * s, 246), fill='#e8b090')
        d.pieslice((x - 42 * s, 138, x + 42 * s, 238), 180, 360, fill=hr)
        for q in (-14, 14):
            d.ellipse((x + q - 5, 190, x + q + 5, 201), fill='#241c2a')
        d.chord((x - 20, 202, x + 20, 232), 0, 180, fill='#ffffff')
    d.polygon([(int(w * .56), 0), (w, 0), (w, h), (int(w * .52), h)], fill='#2f3e54')
    f = art2d.font
    d.text((735, 30), 'RIVERVIEW', font=f('BebasNeue-Regular.ttf', 104), fill='#f4f4ee', anchor='mt')
    d.text((735, 122), 'LOFTS', font=f('BebasNeue-Regular.ttf', 124), fill='#f4f4ee', anchor='mt')
    d.text((735, 238), 'COMING SOON', font=f('BebasNeue-Regular.ttf', 62), fill='#f0c25a', anchor='mt')
    for i, y in enumerate(('85', '86', '87', '88')):
        x = 588 + i * 74
        d.text((x, 306), y, font=f('BebasNeue-Regular.ttf', 52), fill='#c8d2da', anchor='lt')
        if i < 3:
            d.line((x - 6, 338, x + 48, 316), fill='#d84a3a', width=8)
    d.text((868, 352), 'greyline', font=f('PoiretOne-Regular.ttf', 40), fill='#e8ecee', anchor='rt', stroke_width=1)
    for x, s in ((330, 1), (418, -1)):                                                       # somebody had a marker and a ladder
        d.arc((x - 30, 196, x, 220), 200, 20, fill='#1c1420', width=7)
        d.arc((x, 196, x + 30, 220), 160, 340, fill='#1c1420', width=7)
    d.ellipse((400 - 15, 182, 400 + 12, 208), outline='#1c1420', width=6)
    d.ellipse((434 - 12, 182, 434 + 15, 208), outline='#1c1420', width=6)
    d.text((28, 316), 'WHAT RIVER?', font=f('PermanentMarker-Regular.ttf', 62), fill='#c02838', stroke_width=2, stroke_fill='#c02838')
    return im.convert('RGBA')


@art2d.cached
def hoops(w=560, h=230):
    """the club's old mural, almost gone"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, h), fill='#c6b48f')
    d.rectangle((0, 0, w, 20), fill='#3d6f78')
    d.rectangle((0, h - 20, w, h), fill='#3d6f78')
    d.ellipse((w - 168, 30, w - 16, 182), fill='#c8733a', outline='#4a3028', width=6)
    d.line((w - 92, 30, w - 92, 182), fill='#4a3028', width=5)
    d.line((w - 168, 106, w - 16, 106), fill='#4a3028', width=5)
    d.arc((w - 232, 26, w - 112, 186), -62, 62, fill='#4a3028', width=5)
    d.arc((w - 72, 26, w + 48, 186), 118, 242, fill='#4a3028', width=5)
    f = art2d.font
    d.text((22, 30), 'BRICKROW', font=f('AlfaSlabOne-Regular.ttf', 58), fill='#3d6f78')
    d.text((22, 98), 'HOOPS', font=f('AlfaSlabOne-Regular.ttf', 72), fill='#a8483a')
    d.text((250, 172), 'SINCE 1974', font=f('BebasNeue-Regular.ttf', 36), fill='#4a3028')
    n = _fbm(w, h, 31, (9, 24, 60))
    a = np.array(im)
    a[..., 3] = np.clip((n - .33) * 6, 0, 1) * 205
    return Image.fromarray(a, 'RGBA')


@art2d.cached
def market_view(w=840, h=420):
    """what the tunnel frames when the gate is open: the iron arch of the market, water, awnings"""
    im = Image.new('RGB', (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = min(1, y / (h * .62))
        d.line((0, y, w, y), fill=(int(120 + 135 * t), int(176 + 34 * t), int(200 - 60 * t)))
    r = random.Random(3)
    for i, x in enumerate(range(-20, w, 74)):                                             # gables
        t, c = 130 + (i * 37) % 60, ('#c87a56', '#e0b070', '#7fa89a', '#d89a8a')[i % 4]
        d.polygon([(x, 330), (x, t + 34), (x + 18, t + 14), (x + 35, t), (x + 52, t + 14), (x + 70, t + 34), (x + 70, 330)], fill=c)
        for yy in range(t + 44, 300, 40):
            for q in (12, 42):
                d.rectangle((x + q, yy, x + q + 15, yy + 22), fill='#ffe2a0' if r.random() < .5 else '#4a5a70')
    d.rectangle((0, 318, w, h), fill='#4fa59c')
    for _ in range(70):
        x, y = r.uniform(0, w), r.uniform(322, h)
        d.line((x, y, x + r.uniform(10, 46), y), fill=r.choice(('#ffd890', '#a8e0d0', '#3a8a88')), width=3)
    c0, cy = w / 2, 330                                                                     # the arch
    for q, t in ((262, 18), (226, 8)):
        d.arc((c0 - q, cy - q, c0 + q, cy + q), 180, 360, fill='#1f4346', width=t)
    for k in range(21):
        a, b = math.pi + math.pi * k / 20, math.pi + math.pi * (k + .5) / 20
        d.line((c0 + 250 * math.cos(a), cy + 250 * math.sin(a), c0 + 222 * math.cos(b), cy + 222 * math.sin(b)), fill='#1f4346', width=5)
    for q in (-253, 253):
        d.rectangle((c0 + q - 11, 316, c0 + q + 11, h), fill='#1f4346')
    d.rectangle((c0 - 178, 150, c0 + 178, 216), fill='#1f4346')
    d.text((c0, 184), 'CANAL MARKET', font=art2d.font('BebasNeue-Regular.ttf', 66), fill='#ffd88a', anchor='mm')
    for x, c in ((30, '#d8503c'), (232, '#f0c050'), (356, '#3a8a8a'), (484, '#e88a5a'), (716, '#d8503c')):
        d.polygon([(x, 296), (x + 90, 296), (x + 102, 326), (x - 12, 326)], fill=c)
        for q in range(0, 100, 24):
            d.polygon([(x + q, 296), (x + q + 11, 296), (x + q + 10, 326), (x + q - 4, 326)], fill='#f8ecd4')
        d.rectangle((x - 4, 326, x + 94, 372), fill='#7a5236')
        for q in range(8):
            d.ellipse((x + q * 11, 322, x + q * 11 + 12, 336), fill=r.choice(('#e8603a', '#f0c040', '#7ab050', '#c83a4a')))
    return im.filter(ImageFilter.GaussianBlur(1.2)).convert('RGBA')


@art2d.cached
def tunnel_end(w=360, h=340):
    """the far mouth at night: one sodium lamp, wet cobbles, somebody's cat waiting"""
    im = Image.new('RGB', (w, h), '#1c141c')
    d = ImageDraw.Draw(im)
    for k in range(40):                                                                       # light creeping along the vault
        t = k / 39
        c = tuple(int(a + (b - a) * t ** 2) for a, b in ((28, 170), (20, 92), (28, 40)))
        q = 150 - 82 * t
        d.pieslice((w / 2 - q, 60 + 50 * t, w / 2 + q, 60 + 50 * t + 2 * q), 180, 360, fill=c)
        d.rectangle((w / 2 - q, 60 + 50 * t + q, w / 2 + q, h), fill=c)
    for y in range(118, h):
        t = (y - 118) / (h - 118)
        half = 62 if y > 172 else 62 * math.sqrt(max(0, 1 - ((172 - y) / 54) ** 2))
        d.line((w / 2 - half, y, w / 2 + half, y), fill=(int(255 - 120 * t), int(180 - 110 * t), int(90 - 50 * t)))
    d.rectangle((w / 2 + 30, 150, w / 2 + 34, 290), fill='#3a2028')
    d.rectangle((w / 2 + 8, 148, w / 2 + 34, 152), fill='#3a2028')
    d.ellipse((w / 2 - 2, 146, w / 2 + 18, 164), fill='#fff0c0')
    for y in range(290, h, 9):
        d.line((w / 2 - 60, y, w / 2 + 60, y), fill='#6a3a30', width=2)
    x, y = w / 2 - 30, 290                                                                     # the cat
    d.ellipse((x - 11, y - 26, x + 11, y + 2), fill='#24161e')
    d.ellipse((x - 9, y - 41, x + 9, y - 23), fill='#24161e')
    d.polygon([(x - 9, y - 32), (x - 7, y - 47), (x - 1, y - 38)], fill='#24161e')
    d.polygon([(x + 9, y - 32), (x + 7, y - 47), (x + 1, y - 38)], fill='#24161e')
    d.line((x + 9, y, x + 24, y - 4), fill='#24161e', width=5)
    return im.filter(ImageFilter.GaussianBlur(1.)).convert('RGBA')


def pic(path, u0, u1, y0, y1, d=-.014, **k):
    """picture between screen lines on a plane at depth d"""
    k.setdefault('name', 'card noink')
    card(path, X((u0 + u1) / 2), (Z(y0, d) + Z(y1, d)) / 2, X(u1 - u0), Z(y0, d) - Z(y1, d), y=d, **k)


# ================================================================================================= the party wall, x 0..388
TOP = [(388, 214), (386, 186), (380, 182), (379, 160), (368, 156), (367, 138), (354, 136), (353, 120), (342, 118), (341, 104), (322, 102), (320, 88), (304, 84), (302, 74),
       (280, 70), (278, 58), (262, 54), (246, 52), (244, 40), (228, 38), (226, 28), (196, 24), (194, 14), (160, 12), (158, 2), (92, 0), (-22, -2), (-22, 214)]


def party_wall(K):
    r, W = random.Random(12), -.012
    g = G('party wall')
    g.slab([(X(u), Z(y)) for u, y in TOP], 0, .36, brick('#a4553f', '#84402f', grime=.8, tone=.4))
    st_ = stone('#b8a690', .9, 1.)
    dark_ = flat('#241a22')
    # loose bricks along the broken edge, and sooty flue up to the chimney
    for (u0, y0), (u1, y1) in zip(TOP[1:-3], TOP[2:-2]):
        if abs(y1 - y0) < 6:
            for u in np.arange(min(u0, u1) + 3, max(u0, u1) - 2, 9.6):
                if r.random() < .62:
                    h = r.choice((.08, .08, .17))
                    g.rbox(X(u), .16, Z(y0), .22, .12, h, r.uniform(-.35, .35), brick('#a85a44', '#8a4636'))
        else:
            g.box(X(u0) - .05, X(u0) + r.uniform(.05, .13), .05, .28, Z(max(y0, y1)) - .02, Z(max(y0, y1)) + .09, brick('#a85a44', '#8a4636'))
    g.box(X(52), X(104), -.13, .05, Z(137), Z(3), brick('#97503e', '#7a3c30', soot=.35))                     # chimney breast
    g.build()
    c = G('stack')
    chimney(c, 78, 0, .5, 1.5, .55, 4, smoke=False)
    c.build()
    # rooms, from the attic down
    pic(remnant('stars', 560, 210, 5, 'rt', .50), -8, 162, 4, 60)
    pic(remnant('rose', 540, 250, 8, 'rt', .44), -8, 158, 66, 134)
    pic(remnant('hall', 330, 330, 11, 'rt', .46), 158, 236, 32, 134)
    pic(remnant('bath', 320, 190, 16, 'rt', .47), 236, 330, 88, 135)
    pic(remnant('lime', 1100, 260, 21, 'rt', .42), -8, 384, 141, 214.4)
    q = G('traces')
    # the floors are gone: a ledge of plaster, joist holes, stumps of joists
    for u0, u1, y in ((-20, 156, 63), (-20, 322, 137.5)):
        q.box(X(u0), X(u1), -.05, .02, Z(y + 2.6), Z(y), st_)
        for u in np.arange(u0 + 8, u1 - 4, 11.2):
            if r.random() < .3:
                q.box(X(u) - .05, X(u) + .05, -r.uniform(.12, .34), .02, Z(y + 9), Z(y + 3.4), wood('#6a4630', .6, .9, .8, 1., 'y'))
            else:
                q.quad(X(u) - .055, X(u) + .055, Z(y + 9.4), Z(y + 3.2), -.02, dark_)
    for u, y0, y1 in ((158, 8, 137), (236, 56, 137), (158, 141, 214)):                                           # where partitions met the wall
        q.box(X(u) - .06, X(u) + .06, -.045, .02, Z(y1), Z(y0), st_)
    # fireplace on the first floor, still ready for the winter; the clock stopped when the floor went
    M = paint('#d8cbb4', .6, .5, .7)
    x0, x1, zf = X(58), X(98), Z(137)
    for a, b in ((x0, x0 + .26), (x1 - .26, x1)):
        q.box(a, b, -.24, -.10, zf, Z(105), M)
        q.box(a - .03, b + .03, -.27, -.10, zf, zf + .14, M)
    q.box(x0, x1, -.24, -.10, Z(112), Z(103.5), M)
    q.box(x0 - .12, x1 + .12, -.42, -.10, Z(103.5), Z(101.2), M)
    q.quad(x0 + .26, x1 - .26, zf, Z(112), -.135, flat('#17121a'))
    q.box(x0 + .26, x1 - .26, -.20, -.13, zf, zf + .10, iron())
    for k in range(7):
        q.box(x0 + .32 + k * .125, x0 + .345 + k * .125, -.22, -.20, zf + .04, zf + .36, iron())
    q.box(x0 + .30, x1 - .30, -.22, -.20, zf + .33, zf + .37, brass())
    zm = Z(101.2) + .003
    q.slab([(X(78) - .12, zm), (X(78) + .12, zm), (X(78) + .09, zm + .22), (X(78), zm + .32), (X(78) - .09, zm + .22)], -.32, -.18, wood('#7a4628', .4, .3))
    q.lathe([(.075, -.005), (0, -.006)], X(78), -.325, zm + .16, flat('#f0e6d0', .4), 16, 'y')
    for a, l in ((2.0, .055), (.4, .04)):
        q.tube([(X(78), -.335, zm + .16), (X(78) + l * math.cos(a), -.335, zm + .16 + l * math.sin(a))], .006, flat('#201820'), 4)
    pottery(q, X(61), -.30, zm, .07, 'dead')
    st.cat(q, 91, -.30, zm, '#d8843a')
    # half a staircase: the shadow of the rest goes on up the wall without it
    zz, u, y = [], 160., 137.
    for k in range(11):
        zz += [(u, y), (u, y - 6.7)]
        u, y = u + 5.6, y - 6.7
    for a, b in zip(zz, zz[1:]):
        q.tube([(X(a[0]), -.02, Z(a[1])), (X(b[0]), -.02, Z(b[1]))], .035, paint('#5a3426', .7, .8, .9), 4)
    for k in range(6):
        a, z0 = X(160 + 5.6 * k), Z(137 - 6.7 * k)
        dp = .62 - (.22 if k == 5 else 0)
        q.box(a - .03, a + .2, -dp, .0, z0 + .19, z0 + .25, wood('#8a5a38', .5, .7, .7, 1., 'y'))
        q.box(a, a + .03, -dp + .03, .0, z0 - .01, z0 + .2, paint('#d0c0a4', .6, .8, .8))
        q.box(a - .036, a + .16, -dp + .12, -.12, z0 + .25, z0 + .262, cloth('#a83a3a', '#c8983a', .3))
        q.tube([(a + .08, -dp + .05, z0 + .25), (a + .08, -dp + .05, z0 + 1.02)], .022, paint('#e0d6c0', .5, .6), 6)
    q.tube([(X(160) - .02, -.57, Z(137) + 1.0), (X(160) + .2 * 5 + .06, -.57, Z(137 - 33.5) + 1.0)], .035, wood('#5a3020', .35, .3), 8)
    # a door on the first floor, open onto nothing
    dx, dz = X(222), Z(137)
    q.box(dx - .44, dx + .44, -.03, .0, dz, dz + 2.02, flat('#1c1620'))
    for a, b, zz0, zz1 in ((-.52, -.42, 0, 2.1), (.42, .52, 0, 2.1), (-.52, .52, 2.0, 2.12)):
        q.box(dx + a, dx + b, -.08, .02, dz + zz0, dz + zz1, paint('#e0d4bc', .6, .7, .8))
    n0 = len(q.v)
    q.box(dx - .42, dx + .40, -.07, -.03, dz + .02, dz + 1.99, paint('#6f8f86', .5, .5, .6))
    for za, zb in ((.18, .82), (.98, 1.84)):
        for xa in (-.33, .06):
            q.box(dx + xa, dx + xa + .28, -.085, -.07, dz + za, dz + zb, paint('#5f7f78', .5, .5, .6))
    q.ball(dx - .34, -.11, dz + .94, .04, brass(), 10)
    q.turn(-.62, dx + .41, -.05, n0)
    # the bathroom: washbasin, mirror, and the throne on its own little shelf of floor
    P = paint('#eef0ec', .15, .1, .3)
    wx = X(262)
    q.lathe([(.05, -.34), (.20, -.08), (.25, 0), (.21, .01), (.16, -.06)], wx, -.24, Z(137) + .84, P, 18)
    q.tube([(wx, -.14, Z(137) + .5), (wx, -.14, Z(137) + .2), (wx + .1, -.03, Z(137) + .12)], .022, chrome(), 6)
    q.box(wx - .22, wx + .22, -.05, -.015, Z(137) + 1.12, Z(137) + 1.66, wood('#c8a878', .4, .4))
    q.quad(wx - .18, wx + .18, Z(137) + 1.16, Z(137) + 1.62, -.055, metal('#c8dcea', .06, 0, .1))
    tx, tz = X(294), Z(137) + .03
    q.box(tx - .42, tx + .52, -.62, 0, tz - .14, tz, wood('#6a4a38', .6, .9, .9, 1., 'x'))
    q.lathe([(.12, 0), (.11, .14), (.19, .33), (.215, .38), (.0, .385)], tx, -.33, tz, P, 18)
    q.lathe([(.22, .385), (.225, .41), (0, .42)], tx, -.33, tz, wood('#8a5030', .3, .3), 18)
    q.box(tx - .20, tx + .20, -.17, -.015, tz + .46, tz + .82, P)
    q.tube([(tx + .12, -.1, tz + .82), (tx + .12, -.1, tz + 1.5), (X(330), -.1, tz + 1.5)], .02, copper(), 6)
    q.lathe([(.055, -.06), (.055, .06)], tx + .40, -.10, tz + .62, flat('#f4f0e8'), 12, 'y')
    q.tube([(X(338), -.07, 0), (X(338), -.07, Z(121))], .05, iron(), 8)                                           # soil pipe
    q.build()
    with grab() as o:
        p = G('paper strip noink')
        px, pz = tx + .40, tz + .60
        p.sheet(lambda a, b: (px + .05 + a * .1 + .06 * math.sin(b * 7), -.17 - .05 * math.sin(b * 5), pz - b * 1.0), 1, 14, flat('#f6f2ea', .9))
        p.build()
    K.sprite('paper', 'sway', U(px), SY(pz, -.17), o, amp=9, speed=1.5)
    # a tongue of wallpaper that has come loose
    with grab() as o:
        p = G('loose noink')
        p.sheet(lambda a, b: (X(136) + a * .34, -.03 - .22 * b * b, Z(70) - b * (.75 + .12 * a)), 2, 8, cloth('#d8a49a', '#e6bcae', .26))
        p.build()
    K.sprite('loose', 'sway', 142, 70, o, amp=3, speed=.8)
    lf.flock(K, 'pigeon', 205, 236, 24, n=2, d=.16)
    lf.bird(K, 'pigeon', 312, 84, d=.16)
    t = G('gable green noink')
    for u, y in ((330, 102), (252, 52), (372, 156)):
        t.leaves(X(u), .12, Z(y), .22, .5, leaf('#5a7a3a', '#8aa04a'), 34, .09)
    t.build()


def tags(K):
    """the ground floor: the club's mural, and the gang on top of it"""
    pic(hoops(), 6, 152, 140, 200, -.018, name='card noink')
    pic(art2d.graffiti('DOGS', 'throw', ('#d8382e', '#f4b43a', '#1c1420'), 3), 64, 148, 158, 188, -.022)
    pic(art2d.graffiti('RULE', 'throw', ('#3f7fc0', '#a8d8e8', '#1c1420'), 5), 164, 236, 142, 172, -.022)
    pic(art2d.graffiti('K-ST', 'throw', ('#e0802e', '#f8d060', '#1c1420'), 8), 272, 350, 156, 190, -.022)
    pic(art2d.graffiti('NO. 12', 'tag', ('#efe4cc', '#000', '#000'), 40), 170, 206, 176, 190, -.02)
    pic(art2d.graffiti('WE LIVED HERE', 'tag', ('#efe4cc', '#000', '#000'), 41), 168, 232, 192, 203, -.02)
    w = Face(0, 380, 100, name='wall bills')
    w.picture(art2d.label('NO TRESPASSING', '#ece8dc', '#a83028', w=300, h=90), 316, 147, .86, .26, -.05, fade=.25)
    if K.state != 'eli_gone_lot':
        w.picture(art2d.poster('missing'), 252, 167, .46, .64, .04, fade=.10, out=.03)
    w.picture(art2d.poster('notice'), 363, 184, .36, .5, -.06, fade=.4)
    for u, i, k in ((60, 2, 'soot'), (205, 4, 'rust'), (300, 6, 'moss')):
        w.picture(art2d.stain(i, k), u, 196, 1.3, 1.1, out=.008, name='card noink')
    w.g.build()
    # the burning barrel where the look-outs warm their hands
    x, d = X(52), -.36
    g = G('barrel')
    R_ = metal('#7a4a34', .7, .9, .8, .5)
    g.lathe([(.27, 0), (.28, .02), (.27, .28), (.285, .30), (.27, .32), (.27, .60), (.285, .62), (.27, .64), (.27, .86), (.25, .86), (.24, .5)], x, d, 0, R_, 22)
    for k in range(5):
        a = -2.5 + k * .45
        g.ball(x + .262 * math.cos(a), d + .262 * math.sin(a), .19 + .07 * (k % 2), .034, emit('#ff8a30', 12, 4.5), 8)
    st.crates(g, 77, 217.5, 1, ('#3a6aa8',))
    g.build()
    fl = []
    for i in range(5):
        r = random.Random(60 + i)
        with grab() as o:
            f = G('flame noink flat')
            for k in range(6):
                a, h = -.18 + k * .072, r.uniform(.22, .62) * (1.25 - abs(k - 2.5) * .22)
                f.poly([(x + a - .07, d - .02 * k, .78), (x + a + .07, d - .02 * k, .78), (x + a + .045, d - .02 * k, .78 + h * .5), (x + a + r.uniform(-.06, .06), d - .02 * k, .78 + h)],
                       emit(('#ff7a20', '#ffb040', '#ffe08a')[k % 3], 7, (3.2, 4., 4.6)[k % 3]))
            f.build()
        fl.append(o)

    def pose(i):
        for k, o in enumerate(fl):
            for ob in o:
                ob.hide_render = k != i % 5
    pose(0)
    K.anim('fire', (38, 68, 164, 202), 5, 9, pose)
    light('POINT', (x, d - .1, 1.25), 46, '#ff8a3a', .2)
    K.glow(52, 190, 46, '#ff8a3a', .22, 'flame', rim=.6)
    K.add_ambient('embers', 52, 190, rate=.6)
    K.add_ambient('smoke', 52, 182, rate=.5)


# ================================================================================================= the lot behind the wire
def heap(g, u, y, w, h, r, n=70):
    """broken bricks and laths; y = screen line of its middle on the ground"""
    x, d = X(u), D(y)
    g.lathe([(w, -.02), (w * .7, h * .42), (w * .34, h * .80), (0, h * .92)], x, d, 0, gravel('#8a6658', 5.), 18)
    ms = [brick('#b0604a', '#8f4a3a'), stone('#b8a894'), wood('#7a5638', .6, .9)]
    for _ in range(n):
        a, q = r.uniform(0, 6.28), r.random() ** .6
        z = h * (1 - q) * .92
        m = r.choice((0, 0, 0, 1, 2))
        s = (.22, .11, .08) if m == 0 else (.34, .22, .10) if m == 1 else (r.uniform(.6, 1.2), .05, .05)
        g.rbox(x + w * q * math.cos(a), d + w * q * math.sin(a), z, *s, r.uniform(0, 3), ms[m])


def lot(K):
    r = random.Random(31)
    g = G('lot')
    DUST = stucco('#c9a686', .55, .25, '#a5846a', .55)
    g.quadz(X(-60), X(1500), 0.02, 6.7, .002, DUST)
    # where walls were: rows of footings, and a square of somebody's kitchen floor
    for u0, u1, y0, y1 in ((400, 530, 205, 203.5), (640, 860, 199, 197.5), (400, 402, 203, 168), (640, 642, 199, 170), (858, 860, 199, 166)):
        g.quadz(X(u0), X(u1), D(y0), D(y1), .03, brick('#9a5a48', '#80483c'))
    g.quadz(X(410), X(500), D(200), D(180), .008, checker('#4f8a80', '#dcd2bc', .3, grime=1.))
    # garden walls of the next street close the lot; they were never straight
    u = 380
    while u < 1012:
        w, h = r.uniform(34, 74), r.uniform(.62, 1.15)
        m = [brick('#9c5644', '#7e4236', grime=.9), stucco('#c8a890'), brick('#a8705a', '#8a5444'), paint('#6f8a84', .7, .9, .9, under='#8a6a58')][r.randrange(4)]
        if not (598 < u < 640):
            g.box(X(u), X(u + w), 6.6, 6.85, 0, h, m)
            g.box(X(u) - .02, X(u + w) + .02, 6.55, 6.9, h, h + .07, stone('#b0a090'))
        u += w
    heap(g, 436, 186, 1.5, .85, r, 80)
    heap(g, 640, 180, 1.9, 1.1, r, 110)
    heap(g, 905, 178, 1.6, .8, r, 80)
    heap(g, 552, 201, .9, .42, r, 40)
    # greyline's survey posts
    for u, y in ((424, 208), (610, 196), (842, 207), (986, 188)):
        x, d = X(u), D(y)
        g.box(x - .025, x + .025, d - .02, d + .02, 0, .92, paint('#e8e8e4', .6, .4))
        g.box(x - .027, x + .027, d - .022, d + .022, .80, .92, paint('#8a96a4', .6, .3))
        g.poly([(x, d - .03, .78), (x + .34, d - .06, .70), (x + .30, d - .05, .62), (x, d - .03, .70)], cloth('#9aa4b0'))
    # the front door of number 14: frame, step, brass and all. The milk still comes
    x, d = X(712), 3.0
    F = paint('#e8dcc4', .55, .5, .7)
    g.box(x - .75, x + .75, d - .62, d + .2, 0, .16, stone('#c8b8a0'))
    for a, b in ((-.62, -.48), (.48, .62)):
        g.box(x + a, x + b, d - .08, d + .12, .16, 2.5, F)
    g.box(x - .70, x + .70, d - .12, d + .14, 2.42, 2.62, F)
    g.box(x - .48, x + .48, d - .06, d + .1, 2.12, 2.2, F)
    g.quad(x - .48, x + .48, 2.2, 2.42, d, emit('#ffb860', 2, 1.3))
    g.box(x - .48, x + .48, d - .02, d + .04, .17, 2.12, paint('#a83430', .3, .25, .3))
    for za, zb in ((.32, .92), (1.10, 1.98)):
        for a in (-.38, .06):
            g.box(x + a, x + a + .32, d - .035, d - .02, za, zb, paint('#8f2a28', .3, .25, .3))
    g.box(x - .13, x + .13, d - .05, d - .02, 1.0, 1.05, brass())
    g.ball(x + .38, d - .07, 1.06, .04, brass(), 10)
    for k in range(2):
        g.lathe([(.045, 0), (.047, .16), (.026, .22), (.03, .25), (0, .25)], x + .50 + k * .12 - .08, d - .45, .16, flat('#f4f2ea', .2), 10)
    pottery(g, x - .62, d - .4, .16, .12, 'flowers')
    text('14', x, 1.54, .34, paint('#f0c860', .3, .2, .2), font='AbrilFatface-Regular.ttf', y=d - .06)
    # bathtub with sunflowers
    bx, bd = X(806), D(199)
    P = paint('#e8ecea', .25, .3, .6, under='#8a5a40')
    g.sheet(lambda a, b: (bx + (.78 + .10 * b) * math.cos(a * 6.283), bd + (.32 + .08 * b) * math.sin(a * 6.283), .14 + .50 * b), 26, 3, P)
    g.sheet(lambda a, b: (bx + (.88 - .06 * b) * math.cos(a * 6.283), bd + (.40 - .05 * b) * math.sin(a * 6.283), .66), 26, 1, P)
    g.quadz(bx - .74, bx + .74, bd - .24, bd + .24, .60, flat('#4a3428'))
    for a in (-.5, .5):
        g.ball(bx + a, bd - .25, .07, .08, iron(), 8)
    g.build()
    f = G('sunflowers noink')
    for k in range(6):
        a, h = bx - .6 + k * .24, .62 + .34 + .13 * ((k * 5) % 4)
        f.tube([(a, bd, .6), (a + .03, bd - .02, h)], .014, flat('#5a7a3a'), 5)
        f.leaves(a, bd, .66, .12, h - .8, leaf('#5a8a3a', '#7aa04a'), 9, .10)
        n0 = len(f.v)
        for q in range(12):
            t = q * math.pi / 6
            f.poly([(a + .03 + .05 * math.cos(t - .25), bd - .06, h + .05 * math.sin(t - .25)), (a + .03 + .13 * math.cos(t), bd - .07, h + .13 * math.sin(t)), (a + .03 + .05 * math.cos(t + .25), bd - .06, h + .05 * math.sin(t + .25))], flat('#f0b428'))
        f.lathe([(.06, -.01), (0, -.03)], a + .03, bd - .07, h, flat('#4a2a1c'), 10, 'y')
    f.build()
    # weeds that took over
    w = G('lot weeds noink')
    for _ in range(46):
        u, y = r.uniform(388, 996), r.uniform(164, 210)
        w.leaves(X(u), D(y), 0, .14, r.uniform(.14, .42), leaf(r.choice(('#6a7a3a', '#8a8a42', '#5a7a44')), '#a8a050'), 9, .06)
    w.build()
    # the billboard on its own legs
    b = G('lofts')
    bd, u0, u1, y0, y1 = 3.7, 536, 692, 38, 106
    billboard(b, u0, u1, y0, y1, lofts(), d=bd, legs=Z(y1, bd), lamps=3)
    for a in (u0 + 12, u1 - 12):
        b.tube([(X(a), bd + .15, .02), (X(a + (30 if a < 600 else -30)), bd + .15, Z(y1, bd) - .1)], .035, iron(), 5)
    b.build()
    with grab() as o:
        q = G('lofts lamps noink')
        for i in range(3):
            q.box(X(u0) + (X(u1 - u0)) * (i + .5) / 3 - .12, X(u0) + X(u1 - u0) * (i + .5) / 3 + .12, bd - .76, bd - .74, Z(y1, bd) + .03, Z(y1, bd) + .10, emit('#fff0c8', 12, 4))
        q.build()
        light('AREA', (X(614), bd - 1.0, Z(y1, bd) - .1), 90, '#ffe8b8', 4., (math.radians(150), 0, 0), .3)
    K.flicker('lofts', (528, 700, 34, 116), o, 'buzz', every=[8, 20])
    # Mrs. A.'s washing line, from the door frame of number 14 to a pole of her own
    a_, b_ = (X(712) + .58, 3.0, 2.44), (X(884), 3.0, 2.60)
    g = G('mrs a')
    g.box(b_[0] - .05, b_[0] + .05, 2.95, 3.05, 0, 2.72, wood('#8a6a4a', .6, .8, .8, 1., 'z'))
    g.box(b_[0] - .35, b_[0] + .35, 2.97, 3.03, 2.52, 2.60, wood('#8a6a4a', .6, .8))
    g.wire(a_, b_, .26, .010)
    g.build()
    for i, (kind, col) in enumerate((('sock', '#e0a03a'), ('dress', '#4fb0a8'), ('towel', '#f8f0e0'), ('trousers', '#7a8ad0'), ('shirt', '#d8584a'), ('sock', '#e0a03a'))):
        t = (i + .9) / 7
        px, pz = a_[0] + (b_[0] - a_[0]) * t, a_[2] + (b_[2] - a_[2]) * t - .26 * 4 * t * (1 - t)
        with grab() as o:
            q = G('garment noink')
            garment(q, px, 3.0, pz, kind, col)
            q.build()
        K.sprite(f'wash{i}', 'sway', U(px), SY(pz, 3.0), o, amp=[6, 3.6, 3, 4, 3.4, 6][i], speed=.85 + .12 * (i % 3))


def wire(K):
    """the fence and what is tied, hung and written on it"""
    court = K.state == 'ball_court'
    g = G('fence noink')
    wk.fence(g, 392, 1000, 126, 214, holes=((660, 196, 26, 30, 'flap'), (930, 170, 16, 14, 'tied')), barb=3, sheet_=((948, 1000),))
    g.build()
    w = Face(380, 1000, 100, d=-.09, name='fence signs')
    w.picture(art2d.label('KEEP OUT', '#e8dcc0', '#b03028', 'StardosStencil-Bold.ttf', 260, 110), 412, 160, .80, .34, .05, fade=.2)
    w.picture(art2d.label('greyline', '#eceeee', '#5a6876', 'PoiretOne-Regular.ttf', 260, 90), 412, 173, .62, .22, 0., fade=.05)
    w.picture(art2d.board(('TOUCH MY WASHING', 'AND I CALL', 'YOUR MOTHER', 'MRS. A.'), '#f0e8d0', '#b03028', '#3a2a34', 260, 170), 856, 170, 1.0, .64, .04, fade=.08)
    if court:
        w.picture(art2d.board(('TODAY', 'KIDS', 'VS. DUKE'), '#b08a58', '#fff4dc', '#2a2024', 220, 160, 'PermanentMarker-Regular.ttf'), 532, 166, .80, .58, -.05, fade=.05)     # the score is on the car
    w.g.build()
    wk.caught(K, 'kite', 868, 118, 'kite', -.12, 1.)
    wk.caught(K, 'bag', 590, 119, 'bag', -.12, 1.)
    wk.caught(K, 'scarf', 760, 122, 'scarf', -.12, 1.)
    # hoop: bent pole, board with one corner gone
    x, d = X(470), -.10
    g = G('hoop')
    S_ = metal('#5f6a78', .5, .5, .7)
    g.tube([(x, d + .02, 0), (x, d + .02, Z(108))], .065, S_, 10)
    g.lathe([(.16, 0), (.16, .03), (.07, .06)], x, d + .02, 0, S_, 14)
    yb = d - .22
    for z in (Z(116), Z(102)):
        g.box(x - .03, x + .03, yb, d, z - .03, z + .03, S_)
    B, zb, zt = paint('#e8e0cc', .5, .7 if not court else .35, .7 if not court else .3, under='#8a7050'), Z(124, yb), Z(92, yb)
    pts = [(x - .92, zb), (x + .92, zb), (x + .92, zt), (x - .92, zt)] if court else [(x - .92, zb), (x + .92, zb), (x + .92, zt - .30), (x + .74, zt - .08), (x + .60, zt), (x - .92, zt)]
    g.slab(pts, yb - .04, yb, B)
    O = paint('#c8502e', .5, .5 if not court else .2, .5)
    for a, b, z0, z1 in ((-.30, .30, .32, .36), (-.30, .30, .68, .72), (-.30, -.26, .32, .72), (.26, .30, .32, .72)):
        g.box(x + a, x + b, yb - .046, yb - .04, zb + z0, zb + z1, O)
    zr, yr = zb + .26, yb - .30
    if court:
        g.box(x - .1, x + .1, yb - .1, yb - .04, zr - .05, zr + .05, O)
    ring = [(x + .24 * math.cos(k * math.pi / 12), yr + .24 * math.sin(k * math.pi / 12), zr + (0 if court else -.05 * math.cos(k * math.pi / 12) - .03)) for k in range(25)]
    g.tube(ring, .017, O, 6)
    g.build()
    if court:
        with grab() as o:
            n = G('net noink')
            N = flat('#f8f4ea', .8)
            for k in range(12):
                for s in (-1, 1):
                    p = []
                    for q in range(5):
                        a, rr = (k + s * q * .5) * math.pi / 6, .24 - .10 * q / 4
                        p.append((x + rr * math.cos(a), yr + rr * math.sin(a), zr - .12 * q))
                    n.tube(p, .008, N, 4)
            n.build()
        K.sprite('net', 'sway', 470, SY(zr, yr), o, amp=2.4, speed=.9)
    if court:                                                                    # jackets for goal posts, the ball that started it
        g = G('jackets')
        for u, c, c2 in ((672, '#3f78b8', '#e8e0d0'), (714, '#d8a030', '#8a3a30')):
            jx, jd = X(u), D(219)
            g.sheet(lambda a, b: (jx + (a - .5) * .62 * (1 - .25 * b), jd + .02 + b * .30, .02 + .20 * math.sin(math.pi * b) * (1 - .5 * abs(a - .5)) + .035 * math.sin(a * 13 + b * 6)), 14, 8, cloth(c, c2, .5))
            g.tube([(jx - .22, jd + .06, .06), (jx - .48, jd - .02, .05)], .055, cloth(c), 7)
            g.tube([(jx + .22, jd + .06, .06), (jx + .44, jd + .10, .05)], .055, cloth(c), 7)
        g.build()
    # a car seat on beer crates: the best view of the yard
    g = G('dukes seat')
    st.crates(g, 966, 217, 1, ('#c84a3a',), fill='bottles')
    sx, sd = X(938), D(216.5)
    V = cloth('#5a3a4a')
    g.box(sx - .30, sx + .30, sd, sd + .30, 0, .22, wood('#7a5a3a'))
    g.box(sx - .32, sx + .32, sd - .02, sd + .34, .22, .42, V)
    g.slab([(sx - .30, .40), (sx + .30, .40), (sx + .27, 1.02), (sx - .27, 1.02)], sd + .24, sd + .36, V)
    g.box(sx - .13, sx + .13, sd + .24, sd + .34, 1.02, 1.20, V)
    g.build()
    text('DUKE', sx, .72, .17, paint(CREAM, .6, .5), font='PermanentMarker-Regular.ttf', y=sd + .235, ext=.002, bev=0, name='t noink')


# ================================================================================================= the Dog House, x 1000..1300
def hubcap(g, u, y, d, r=.18, c=None):
    x, z = X(u), Z(y, d)
    g.lathe([(r, 0), (r * .96, -.03), (r * .72, -.025), (r * .68, -.045), (r * .3, -.05), (r * .24, -.075), (0, -.085)], x, d, z, c or chrome(), 22, 'y')
    for k in range(8):
        a = k * math.pi / 4
        g.ball(x + r * .52 * math.cos(a), d - .045, z + r * .52 * math.sin(a), r * .07, flat('#2a2630'), 6)


def cardoor(g, u, y0, c, flip=1):
    """a car door riveted to the wall: its window is somebody's peep-hole"""
    x, z, d = X(u), Z(y0), -.03
    C = paint(c, .28, .45, .6, under='#8a7468', coat=.4)
    f = lambda pts: [(x + flip * a, z - b) for a, b in (pts if flip > 0 else pts[::-1])]
    g.slab(f([(-.52, 1.18), (.46, 1.18), (.52, .55), (.52, .46), (-.52, .46)]), d - .07, d, C)
    for a, b in (((-.52, .47), (-.50, .02)), ((-.51, .03), (.22, .03)), ((.21, .02), (.50, .47))):
        g.tube([(x + flip * a[0], d - .035, z - a[1]), (x + flip * b[0], d - .035, z - b[1])], .032, C, 6)
    g.poly([(x + flip * p, d - .02, z - q) for p, q in ((-.49, .46), (.47, .46), (.20, .05), (-.49, .05))][::flip], metal('#5a7088', .08, 0, .2))
    g.box(x - .5, x + .5, d - .085, d - .07, z - .74, z - .70, chrome())
    q = x - flip * .36
    g.box(q - .09, q + .09, d - .11, d - .07, z - .60, z - .56, chrome())


def dog_house(K):
    r = random.Random(77)
    f = Face(1000, 1300, 112, corrugated('#a8382e', .1, .5, .8), trim=wood('#6a4630'), name='dog house')
    f.door(1048, w=.76, h=1.95, style='steel', color='#4a5a50', transom=0, lit=False)
    f.win(1105, 150, 34, 25, 'sash', fill='tv', lit=True, head='none', sill='none', frame='#c8c0b0')
    f.roof(1.8, mat=corrugated('#7a5448', .1, .8, .9, 'x'))
    f.done()
    living('card player', 'townb', X(1098), .62, Z(177) - 1.02, clip=(1089, 1121, 150, 175), wait=[2, 6], dress=4)
    g = G('dog trim')
    # corner posts and the fascia of number plates, no two from the same car
    for u in (1002, 1297):
        g.box(X(u) - .07, X(u) + .07, -.1, .02, 0, Z(112), wood('#6a4630', .6, .8, .9, 1., 'z'))
    g.box(X(1000), X(1300), -.07, .02, Z(120), Z(110.5), wood('#5a3a2a', .6, .8))
    PL = [('#e8e4d4', '#2a4a7a'), ('#d8a83a', '#2a2024'), ('#3a6a5a', '#f0ece0'), ('#c8d8e0', '#a83028'), ('#2f4a7a', '#f0c84a')]
    u, i = 1008, 0
    while u < 1290:
        bg, fg = PL[(i * 3 + i // 5) % 5]
        w = r.choice((.36, .40, .44))
        pic(art2d.label(''.join(r.choice('BCDKLMRTW') for _ in range(3)) + ' ' + str(r.randrange(100, 999)), bg, fg, w=200, h=86), u, u + w * 28, 112.4 + r.uniform(0, 1), 119.2, -.078 - .004 * (i % 2), name='card sharp', rot=r.uniform(-.05, .05))
        u, i = u + w * 28 + r.uniform(1.5, 5), i + 1
    # over the door: a bumper, two headlights, a grille. The house looks at you
    bz = Z(149)
    g.tube([(X(1031), -.10, bz - .05), (X(1034), -.17, bz), (X(1062), -.17, bz), (X(1065), -.10, bz - .05)], .06, chrome(), 10)
    for u in (1035, 1061):
        g.lathe([(.15, .02), (.16, -.10), (.13, -.12)], X(u), -.03, Z(139), chrome(), 20, 'y')
    for k in range(9):
        g.box(X(1041.5) + k * .058, X(1041.5) + k * .058 + .028, -.07, -.03, Z(144), Z(133), chrome())
    g.box(X(1040), X(1057), -.05, -.02, Z(145), Z(132), flat('#1c1820'))
    cardoor(g, 1154, 147, '#d8a02e')
    cardoor(g, 1194, 149, '#2f7f80', -1)
    pic(art2d.graffiti('NO CATS', 'tag', ('#efe4cc', '#000', '#000'), 9), 1141, 1168, 164.5, 172, -.112)
    for u, y, q in ((1083, 131, .17), (1128, 128, .13), (1222, 140, .20), (1240, 133, .15), (1236, 149, .13)):
        hubcap(g, u, y, -.02, q)
    # window frame from a windscreen rubber and a shelf of trophies: a wrench, a cup
    for a, b, c, e in ((1086, 1124, 148, 150.4), (1086, 1124, 175, 177.4), (1086, 1088, 148, 177), (1122, 1124, 148, 177)):
        g.box(X(a), X(b), -.06, .02, Z(e), Z(c), rubber())
    g.build()
    with grab() as o:
        q = G('headlights noink')
        for u in (1035, 1061):
            q.lathe([(.125, -.10), (.08, -.125), (0, -.135)], X(u), -.03, Z(139), emit('#fff0c0', 14, 4.2), 18, 'y')
        q.build()
        for u in (1035, 1061):
            light('SPOT', (X(u), -.3, Z(139)), 70, '#ffe6b0', .08, (math.radians(38), 0, 0), spot=85)
    K.flicker('headlights', (1016, 1080, 124, 232), o, 'buzz', every=[6, 15])
    K.glow(1048, 139, 40, '#ffe6b0', .16, link='headlights')
    w = Face(1000, 1300, 112, name='dog bills')
    w.picture(art2d.board(('BEWARE OF DUKE', '(THE DOG IS FINE)'), '#e8b638', '#1c1a22', '#a83028', 260, 130), 1074.5, 164, .66, .40, -.04, fade=.12, out=.02)
    w.picture(art2d.board(('HOUSE RULES', '1. DUKE RULES', '2. FEED PRINCESS', '3. SEE RULE ONE'), '#efe6d0', '#a83028', '#3a2a34', 240, 190), 1226, 171, .74, .60, .03, fade=.15, out=.02)
    w.picture(art2d.poster('fight'), 1015, 163, .42, .58, -.03, fade=.2, out=.02)
    w.picture(art2d.graffiti('DUKE', 'tag', ('#f4b43a', '#000', '#000'), 14), 1016, 188, .86, .34, .05, out=.02, name='card noink')
    w.g.build()
    # sofa: springs, patches, the best seat in the yard, and a bowl of crisps
    g = G('sofa')
    sx, sd = X(1166), D(217.5)
    V = cloth('#7a3f7a')
    g.box(sx - .92, sx + .92, sd + .05, sd + .42, .06, .36, V)
    for a in (-.86, 0.02):
        g.box(sx + a, sx + a + .84, sd, sd + .34, .36, .48, cloth('#8a4a88'))
    g.box(sx - .92, sx + .92, sd + .30, sd + .44, .36, .92, V)
    for a in (-1.04, .90):
        g.box(sx + a, sx + a + .16, sd - .01, sd + .44, .05, .62, V)
    g.quad(sx + .30, sx + .52, .62, .80, sd + .296, cloth('#d8a83a', '#3a6a8a', .06))
    g.quad(sx - .60, sx - .44, .14, .26, sd + .046, cloth('#5a8a6a', '#e8e0d0', .05))
    g.box(sx - .66, sx - .26, sd + .20, sd + .30, .48, .78, cloth('#d85a48', '#f0e0c0', .09))
    st.boombox(g, X(1140) - .02, sd + .16, .62, '#3a3a48')
    g.build()
    # roof: sign, fan that turns in the wind, bonnet as a patch, exhaust as a chimney
    g = G('roof things')
    d = .55
    z = lambda y: Z(y, d)
    for u in (1104, 1150, 1196):
        g.box(X(u) - .045, X(u) + .045, d + .06, d + .14, Z(112) - .4, z(70), wood('#6a4630', .6, .8, .8, 1., 'z'))
    g.slab([(X(1092), z(107)), (X(1208), z(105)), (X(1207), z(70)), (X(1093), z(72))], d, d + .06, paint('#3a2430', .6, .5, .6))
    for u in (1094, 1206):
        hubcap(g, u, 88 if u < 1150 else 87, d - .02, .30)
    text('DOG HOUSE', X(1150), z(94), .60, paint('#f4b43a', .5, .5, .4), font='AlfaSlabOne-Regular.ttf', y=d - .03, ext=.03, width=X(94), name='dog sign')
    # a bone cut from a bumper
    g.tube([(X(1128), d - .06, z(78)), (X(1172), d - .06, z(77.5))], .05, paint(CREAM, .5, .5), 8)
    for u in (1127, 1173):
        for e in (-.05, .05):
            g.ball(X(u), d - .06, z(77.7) + e * 1.3, .075, paint(CREAM, .5, .5), 10)
    B = paint('#4a78a0', .25, .5, .5, coat=.4)
    zz = Z(112) - .35
    g.poly([(X(1030), .10, zz + .10), (X(1082), .10, zz + .10), (X(1078), 1.3, zz + .16), (X(1034), 1.3, zz + .16)], B)
    for u in (1048, 1064):
        g.box(X(u) - .02, X(u) + .02, .12, 1.25, zz + .13, zz + .18, B)
    g.tube([(X(1014), .9, zz), (X(1014), .9, zz + 1.0), (X(1016), .9, zz + 1.15), (X(1022), .9, zz + 1.35)], .075, metal('#8a7a70', .5, .8, .6), 10)     # exhaust pipe
    g.lathe([(.11, 0), (.12, .06), (.12, .42), (.11, .48)], X(1014), .9, zz + .42, metal('#9a8a7a', .4, .6, .6), 14)
    for u, y in ((1088, 1.2), (1280, .5)):                                         # tyres hold the tin down
        n0 = len(g.v)
        g.lathe([(.20, 0), (.33, .02), (.35, .10), (.33, .18), (.20, .20)], X(u), y, zz + .02, rubber(), 20)
    fx, fz, fd = X(1262), Z(70), .5
    g.tube([(fx, fd, zz), (fx, fd, fz)], .035, iron(), 6)
    g.box(fx + .05, fx + .62, fd - .01, fd + .02, fz - .02, fz + .02, iron())
    g.slab([(fx + .5, fz - .16), (fx + .82, fz - .22), (fx + .82, fz + .22), (fx + .5, fz + .16)], fd - .01, fd + .02, paint('#a8382e', .5, .5))
    aerial(g, 1236, 112, 1.1, 1.3, bend=.5)
    g.build()
    K.add_ambient('smoke', 1022, SY(zz + 1.4, .9), rate=.6)
    with grab() as o:
        q = G('fan')
        for k in range(5):
            a = k * 2 * math.pi / 5
            c, s = math.cos(a), math.sin(a)
            q.poly([(fx + .05 * c, fd - .08, fz + .05 * s), (fx + .40 * c + .13 * s, fd - .12, fz + .40 * s - .13 * c), (fx + .46 * c - .02 * s, fd - .09, fz + .46 * s + .02 * c), (fx + .36 * c - .13 * s, fd - .05, fz + .36 * s + .13 * c)], metal('#d8b848', .4, .3, .4))
        q.lathe([(.09, 0), (.08, -.06), (0, -.08)], fx, fd - .07, fz, steel(), 14, 'y')
        q.build()
    K.sprite('fan', 'spin', U(fx), SY(fz, fd - .08), o, speed=1.7, squash=.951)
    # string of lights, two circuits
    pts = []
    g = G('string')
    for a, b in ((1004, 1080), (1080, 1140), (1140, 1218), (1218, 1296)):
        p, q = (X(a), -.16, Z(123)), (X(b), -.16, Z(123))
        g.wire(p, q, .24, .008)
        n = int((b - a) / 11)
        for k in range(1, n):
            t = k / n
            pts.append((p[0] + (q[0] - p[0]) * t, -.17, p[2] - .24 * 4 * t * (1 - t) - .05))
    g.build()
    cols = ('#ff5a4a', '#ffc040', '#5ad0c0', '#ff8ac0', '#a0d860')
    for s in (0, 1):
        with grab() as o:
            q = G('bulbs noink')
            for k, p in enumerate(pts):
                if k % 2 == s:
                    q.ball(*p, .05, emit(cols[k % 5], 9, 3.4), 10)
            q.build()
            for u in (1040, 1110, 1190, 1260):
                light('POINT', (X(u + 14 * s), -.5, Z(130)), 9, '#ffb080', .25)
        K.flicker(f'string{s}', (1000, 1300, 119, 142), o, 'blink', period=2.6, duty=.62, phase=.5 * s)
    K.glow(1105, 162, 34, '#a8c0ff', .14)
    # PRINCESS
    kx, kd, H = X(1270), D(217.5), 1.02
    g = G('kennel')
    P = paint('#e88aa4', .45, .35, .4, under='#e8dcc8')
    W_ = paint('#f4ecdc', .45, .3, .4)
    y0, y1 = kd, -.02
    hw = .56
    for a, b in ((-hw, -.34), (.34, hw)):
        g.box(kx + a, kx + b, y0, y0 + .04, .05, .74, P)
    g.slab([(kx - .34, .56), (kx + .34, .56), (kx + .34, .74), (kx - .34, .74)], y0, y0 + .04, P)
    g.slab([(kx - hw, .74), (kx + hw, .74), (kx, H + .20)], y0, y0 + .04, P)
    g.box(kx - hw, kx + hw, y1 - .03, y1, .05, .74, flat('#3a2028'))
    g.box(kx - hw, kx - hw + .04, y0, y1, .05, .74, P)
    g.box(kx + hw - .04, kx + hw, y0, y1, .05, .74, P)
    g.quadz(kx - hw, kx + hw, y0, y1, .05, cloth('#8a3a5a'))
    g.poly([(kx - hw - .09, y0 - .07, .70), (kx, y0 - .07, H + .30), (kx, y1, H + .30), (kx - hw - .09, y1, .70)], paint('#5a3a6a', .5, .4, .4))
    g.poly([(kx, y0 - .07, H + .30), (kx + hw + .09, y0 - .07, .70), (kx + hw + .09, y1, .70), (kx, y1, H + .30)], paint('#5a3a6a', .5, .4, .4))
    for s in (-1, 1):                                                              # scalloped eaves
        g.tube([(kx + s * (hw + .09), y0 - .08, .69), (kx, y0 - .08, H + .29)], .026, W_, 6)
    zc = H + .30                                                                    # a crown cut from a hubcap
    g.slab([(kx - .15, zc), (kx + .15, zc), (kx + .19, zc + .22), (kx + .08, zc + .11), (kx, zc + .25), (kx - .08, zc + .11), (kx - .19, zc + .22)], y0 - .02, y0 + .02, brass())
    g.lathe([(.15, 0), (.17, .10), (.14, .10), (.12, .03), (0, .03)], X(1294), kd + .10, 0, paint('#d8584a', .3, .2), 16)
    g.build()
    text('PRINCESS', kx, .655, .13, flat('#5a2246'), font='AlfaSlabOne-Regular.ttf', y=y0 - .012, ext=.008, bev=0, width=.62, name='t sharp noink')
    q = G('cushion')
    q.sheet(lambda a, b: (kx + (a - .5) * .70, y0 - .02 + b * .30, .06 + .10 * math.sin(math.pi * a) ** .4 * math.sin(math.pi * b) ** .4), 14, 6, cloth('#e8b0c4'))
    q.build()
    F, F2, dog, tail = flat('#d8c0a0', .9), flat('#8a5a3c', .9), G('princess'), []
    hx, hy = kx - .06, y0 - .02
    dog.ball(kx + .06, y0 + .20, .30, .25, F, 16, rz=.17)
    dog.ball(hx, hy, .28, .155, F, 14, rz=.12)
    dog.ball(hx, hy - .11, .235, .10, F, 12, rz=.065)
    dog.ball(hx, hy - .20, .262, .034, flat('#201820', .3), 8)
    for s in (-1, 1):
        dog.ball(hx + s * .15, hy - .01, .30, .07, F2, 10, rz=.10)
        dog.ball(hx + s * .11, hy - .17, .165, .055, F, 8)
        dog.tube([(hx + s * .085, hy - .115, .315), (hx + s * .035, hy - .125, .305)], .010, flat('#201820'), 5)
        dog.ball(hx + s * .05 + .09, hy + .0, .41 - .01, .042, flat('#e85a8a'), 8)
    ob = dog.build()

    def breathe(i):
        ob.scale = (1, 1, 1 + .055 * math.sin(i * math.pi / 5))
    K.anim('princess', (1253, 1287, 194, 220), 10, 5, breathe)


# ================================================================================================= the underpass of the River Line, x 1300..1440
def underpass(K):
    opened = K.state == 'gate_open'
    r = random.Random(5)
    x0, x1, xe = X(1318), X(1480), X(1500)
    C = concrete('#8f8a8a', 1.)
    BL = paint('#3f6488', .5, .55, .8, under='#7a4a34')
    g = G('underpass')
    g.box(X(1300), x0, -.12, 5.2, 0, Z(94), stone('#a08c84', blocks=(.7, .38), grime=1.))
    g.box(X(1300) - .06, x0 + .06, -.20, .3, Z(116), Z(109), stone('#b8a898'))
    g.box(x0, xe, 5.0, 5.2, 0, Z(94), stone('#6a5c62', grime=1.))
    g.quadz(x0, xe, -.0, 5.1, .003, asphalt('#5a525c', .5))
    g.box(X(1298), xe, .02, 5.2, 3.86, 4.1, C)                                   # ceiling
    g.box(X(1296), xe, -.10, 1.9, Z(94), Z(57), C)
    g.box(X(1294), xe, -.18, 1.98, Z(57), Z(53), stone('#b0a498'))
    g.box(X(1296), xe, -.24, -.10, Z(112), Z(93), BL)                             # girder
    for zz in (Z(93), Z(112) + .09):
        g.box(X(1296), xe, -.33, -.10, zz - .09, zz, BL)
    for u in (1300, 1318, 1426, 1443, 1460):
        g.box(X(u) - .025, X(u) + .025, -.31, -.24, Z(111), Z(94), BL)
        for y in (97, 108):
            for a in (-.10, .10):
                g.ball(X(u) + a, -.245, Z(y), .02, BL, 6)
    # track, railing and a signal on top
    for u in range(1300, 1500, 12):
        g.box(X(u) - .1, X(u) + .1, .5, 1.8, Z(53), Z(53) + .09, wood('#5a4238'))
    for q in (.75, 1.55):
        g.box(X(1296), xe, q - .03, q + .03, Z(53) + .09, Z(53) + .19, steel())
    for u in range(1300, 1500, 22):
        g.tube([(X(u), -.05, Z(53)), (X(u), -.05, Z(53) + .72)], .02, iron(), 5)
    for q in (.38, .72):
        g.tube([(X(1296), -.05, Z(53) + q), (xe, -.05, Z(53) + q)], .016, iron(), 5)
    sx = X(1408)
    g.box(sx - .04, sx + .04, 1.7, 1.78, Z(53), Z(53) + 1.9, iron())
    g.box(sx - .13, sx + .13, 1.6, 1.72, Z(53) + 1.25, Z(53) + 1.95, flat('#1c1a22'))
    g.build()
    for k, (c, on) in enumerate((('#ff4a38', 1), ('#3a5a44', 0))):
        with grab() as o:
            q = G('signal noink')
            q.lathe([(.07, 0), (0, -.02)], sx, 1.59, Z(53) + (1.76, 1.44)[k], emit(c, 10, 4) if on else flat(c), 14, 'y')
            q.build()
        if on:
            K.flicker('signal', (1396, 1420, -26, 24), o, 'blink', period=5.2, duty=.7)
    text('RIVER LINE', X(1372), Z(103.0), .30, paint('#f0e8d4', .5, .5), font='BebasNeue-Regular.ttf', y=-.25, ext=.004, bev=0, width=X(54), name='river line sharp')       # clear of both flanges
    w = Face(1300, 1440, 56, name='pass bills')
    w.picture(art2d.label('CLEARANCE 10 FT', '#d8a83a', '#1c1a22', w=300, h=70), 1376, 116.5, 1.1, .20, 0, out=.30)
    w.picture(art2d.stain(3, 'rust'), 1340, 76, 1.2, 1.1, out=.105, name='card noink')
    w.picture(art2d.stain(5, 'drip'), 1420, 74, 1.4, 1.1, out=.105, name='card noink')
    w.picture(art2d.graffiti('MIND YOUR HEAD', 'tag', ('#e8e4f0', '#000', '#000'), 4), 1392, 76, 1.9, .42, .02, out=.11, name='card noink')
    w.picture(art2d.poster('vote'), 1309, 168, .40, .56, .04, fade=.35, out=.135)
    w.g.build()
    lf.flock(K, 'pigeon', 1330, 1372, 53, n=4, d=-.12)
    # the caged lamp by the pier
    with grab() as o:
        q = G('caged noink')
        q.ball(X(1309), -.34, Z(127), .075, emit('#ffc070', 16, 4.4), 12)
        q.build()
        light('POINT', (X(1309), -.6, Z(130)), 60, '#ffb060', .1)
    q = G('cage')
    q.lathe([(.12, .10), (.05, .16), (0, .17)], X(1309), -.34, Z(127), iron(), 14)
    for a in range(6):
        t = a * math.pi / 3
        q.tube([(X(1309) + .1 * math.cos(t), -.34 + .1 * math.sin(t), Z(127) + .1), (X(1309) + .1 * math.cos(t), -.34 + .1 * math.sin(t), Z(127) - .08), (X(1309), -.34, Z(127) - .13)], .008, iron(), 4)
    q.box(X(1309) - .02, X(1309) + .02, -.34, -.1, Z(127) + .14, Z(127) + .18, iron())
    q.build()
    K.flicker('caged', (1296, 1334, 112, 176), o, 'buzz', every=[5, 13])
    K.glow(1309, 127, 26, '#ffc070', .2, link='caged')
    # the way through
    vx0, vx1 = X(1330), X(1462)
    if opened:
        q = G('view noink flat')
        q.box(vx0 - .10, vx1 + .1, 4.86, 5.02, 0, 3.75, stone('#a8988c', grime=.8))
        q.build()
        v = G('market view noink flat')
        cx, zt = (vx0 + vx1) / 2, 2.38
        card(market_view(), X(1384), zt / 2 + .02, vx1 - vx0, zt - .02, y=4.84, glow=1., name='card noink flat')
        light('AREA', (cx, 4.4, 1.9), 420, '#ffdc98', 3.2, (math.radians(-90), 0, 0), 2.6)
        light('AREA', (cx, 1.2, 3.4), 70, '#9adccc', 3., (0, 0, 0), 2.)
    else:
        q = G('dark end noink')
        q.box(vx0 - .3, vx1, 4.86, 5.0, 0, 3.75, flat('#1a1218'))
        q.build()
        card(tunnel_end(), X(1386), 1.72, 3.6, 3.4, y=4.84, glow=1., name='card noink flat')
        light('POINT', (X(1390), 3.6, 2.4), 90, '#ff9a40', .15)
    g = G('gate noink')
    wk.fencegate(g, 1322, 1437, 128, 214, open=(76, 76) if opened else (0, 0), chain=not opened, sign='clear' if not opened else None, barb=2 if not opened else 0)
    g.build()
    if not opened:
        w = Face(1300, 1440, 56, d=-.12, name='gate bills')
        w.picture(art2d.label('ASK DUKE. NICELY.', '#c8a878', '#2a1a20', 'PermanentMarker-Regular.ttf', 300, 90), 1408, 168, .92, .28, .06, fade=.05, out=.03)
        w.g.build()
    else:
        g = G('chain on the floor')
        for k in range(16):
            a = k * .8
            g.ring(X(1331) + .16 * math.cos(a), D(216) + .02, .03 + .004 * k, .012, .03, D(216) + .05 * math.sin(a) - .008, D(216) + .05 * math.sin(a) + .008, steel(), 10)
        g.build()


# ================================================================================================= ground, front, all of it
def strip(g, pts, w, m, z=.005):
    """painted line through screen points, w = width in metres across"""
    p = [(X(u), D(y)) for u, y in pts]
    for a, b in zip(p, p[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        l = math.hypot(dx, dy) or 1
        nx, ny = -dy / l * w / 2, dx / l * w / 2
        g.poly([(a[0] - nx, a[1] - ny, z), (b[0] - nx, b[1] - ny, z), (b[0] + nx, b[1] + ny, z), (a[0] + nx, a[1] + ny, z)], m)


@art2d.cached
def lava(v=1):
    """the oil the wreck has left behind, and what it is in the game"""
    im = Image.new('L', (560, 300), 0)
    d = ImageDraw.Draw(im)
    for k in range(2):
        d.ellipse((40 + k * 5, 12 + k * 4, 500 - k * 6, 170 - k * 3), outline=255, width=5)
    d.text((176, 232), 'LAVA', font=art2d.font('PermanentMarker-Regular.ttf', 100), fill=255, anchor='mm')
    out = Image.new('RGBA', im.size, '#f2c8ac')                 # pale: nobody may take it for a warning of the game
    out.putalpha(art2d._rough(im, 'lava', 3, 40, 150).point(lambda v: int(v * .56)))
    return out


def court_lines(K, u=470.):
    fresh = K.state == 'ball_court'
    m = paint('#f4efe4', .9, .28, .2, under='#8a7c78') if fresh else paint('#a89a90', .9, .95, .6, under='#83766f')
    g = G('court lines noink flat')
    W = .12 if fresh else .09
    e = 1.7                                                           # the camera flattens the ground: lines going away need help
    y0, yf = 221, 257
    strip(g, [(u - 58, y0), (u - 58, yf)], W * .7, m)
    strip(g, [(u + 58, y0), (u + 58, yf)], W * .7, m)
    strip(g, [(u - 58, yf), (u + 58, yf)], W * e, m)
    strip(g, [(u - 172, y0), (u + 172, y0)], W * e, m)
    strip(g, [(u + 50 * math.cos(a), yf + 15.5 * math.sin(a)) for a in np.linspace(0, math.pi, 25)], W * 1.2, m)
    strip(g, [(u + 168 * math.cos(a), y0 + 66 * math.sin(a)) for a in np.linspace(0, math.pi, 49)], W * 1.2, m)
    g.build()
    if fresh:
        geo.floor_card(art2d.chalk('sun', '#ffd27a'), X(u - 96), D(236), X(26), D(229) - D(243), .006, name='chalk noink flat')
        q = G('brick marks noink flat')                              # four dry places where its bricks stood
        for a in (-1.0, 1.0):
            for y in (225.5, 236.5):
                q.quadz(X(600) + a - .22, X(600) + a + .22, D(y) - .17, D(y) + .17, .003, flat('#a3968f', .95))
        q.build()
        geo.floor_card(lava(), X(602), D(247), X(92), D(236) - D(258), .007, name='chalk noink flat')


def ground(K):
    st.floor(K, slabs('#8d807c', 3.6, 7.5, .22, .7, .7), y0=214.5)
    g = G('wall foot')
    g.box(X(-60), X(1500), -.06, .02, -.02, .035, concrete('#80767a', 1.))
    g.build()
    court_lines(K)
    st.puddle(K, 540, 326, 52, 9, z=0.)
    st.puddle(K, 1122, 330, 38, 7, z=0.)
    st.puddle(K, 838, 248, 26, 5, z=0.)
    for i, (u, y, w, h) in enumerate(((602, 243, 74, 10), (1064, 300, 34, 9), (246, 312, 30, 8))):
        st.splat(K, u, y, w, h, '#3a3038', i + 3, z=0.)
    st.crack(K, [(700, 222), (724, 248), (716, 276), (752, 306), (744, 344)], .03, 0.)
    st.crack(K, [(1010, 238), (1052, 262), (1118, 268), (1160, 296)], .03, 0.)
    st.crack(K, [(120, 240), (170, 262), (166, 300), (214, 330)], .03, 0.)
    for u in (8, 98, 168, 238, 290, 352, 392, 444, 512, 560, 640, 700, 786, 852, 992, 1028, 1086, 1130, 1246, 1302):
        st.weeds(K, u, 9, 9, -.10)
    st.litter(K, 0, 1440, 90, ('wall', 'low'))
    st.shards(K, 1196, 221, 16, 26)
    st.shards(K, 98, 222, 14, 20)
    t = G('tyre marks noink flat')                                                   # somebody turned a car in here more than once
    m = paint('#74686b', .9, .95, .6, under='#83766f')
    for q in (0, 7):
        strip(t, [(880 + 150 * math.cos(a) , 300 + q + 38 * math.sin(a)) for a in np.linspace(-1.5, -.14, 20)], .11, m, .004)
    t.build()


def front(K):
    with grab() as o:                                                                 # end of a fence, pulled down
        g = G('fg post')
        x, d = X(250), D(384)
        g.tube([(x, d, 0), (x + .10, d, 2.0)], .07, iron(), 8)
        g.tube([(x + .10, d, 1.9), (x + 1.7, d - .2, .25)], .04, iron(), 6)
        for z in (.7, 1.2, 1.8):
            g.wire((x + .05, d, z), (x - 2.2, d - .1, z - .5), .16, .014)
        for k in range(12):
            a = x - .1 - k * .17
            g.tube([(a - .05, d - .02, 1.72 - k * .046), (a + .05, d - .02, 1.80 - k * .046)], .010, iron(), 3)
        g.leaves(x + .2, d, 0, .4, .5, leaf('#4a6a3a', '#7a8a4a'), 40, .12)
        g.build()
    K.front('post', [(250, 388)], o, parallax=1.3)
    with grab() as o:
        g = G('fg rubble')
        heap(g, 720, 392, 1.7, .72, random.Random(8), 60)
        g.tube([(X(690), D(390), .2), (X(756), D(386), 1.05)], .03, iron(), 6)
        g.build()
    K.front('rubble', [(720, 392)], o, parallax=1.25)
    with grab() as o:                                                                 # a shopping trolley that came a long way
        g = G('fg trolley')
        x, d, M = X(1180), D(386), steel()
        P = lambda a, b, z: (x + a, d + b, z)
        for a0, a1, z in ((-.40, .46, .48), (-.44, .52, .72), (-.48, .56, .96)):
            for b in (0, .5):
                g.tube([P(a0, b, z), P(a1, b, z + .06)], .018, M, 5)
            g.tube([P(a1, 0, z + .06), P(a1, .5, z + .06)], .018, M, 5)
        for k in range(9):
            g.tube([P(-.40 + k * .107, 0, .48 + k * .007), P(-.48 + k * .13, 0, .96 + k * .007)], .010, M, 4)
        g.tube([P(-.62, 0, 1.10), P(-.62, .5, 1.10)], .035, paint('#c84a3a', .4, .2), 8)
        g.tube([P(-.48, 0, .96), P(-.62, 0, 1.10)], .02, M, 5)
        g.tube([P(-.40, 0, .48), P(-.30, 0, .12), P(.44, 0, .16)], .022, M, 5)
        for a in (-.26, .42):
            g.lathe([(.08, -.02), (.08, .02)], x + a, d, .08, rubber(), 12, 'y')
        g.leaves(x + .0, d + .2, .5, .3, .7, leaf('#4a6a3a', '#7a8a4a'), 40, .12)
        g.build()
    K.front('trolley', [(1180, 388)], o, parallax=1.25)
    st.fg_plants(K, [(1010, 396)], 2., parallax=1.3)
    g = G('cables')                                                                  # over the lot, with a pair of shoes
    for a, b, sag in (((160, 8, .1), (800, -70, 1.), .8), ((243, 46, .1), (538, 62, 3.8), .7), ((690, 60, 3.8), (1014, 100, .9), 1.2)):
        g.wire((X(a[0]), a[2], Z(a[1], a[2])), (X(b[0]), b[2], Z(b[1], b[2])), sag, .011)
    g.build()


def build(K):
    for i, part in enumerate((ground, lot, party_wall, tags, wire, dog_house, underpass, front)):
        K.rng.seed(4100 + i)                                      # a story state in one part never reshuffles the others
        part(K)
    K.add_life('birds', y=[8, 70], rate=.1)
    K.add_life('train', y=141, file='../_life/train2_el.webp', density=3, interval=[26, 48], parallax=.6, scale=.8)
    K.add_life('pigeons', x=376, y=233, count=4)
    K.add_life('pigeons', x=1052, y=232.4, count=3)
    K.add_ambient('paper', 720, 290, w=460)
    K.add_ambient('leaves', 500, 240, w=360)
    K.add_ambient('dust_motes', 640, 170, w=420, h=60)
    K.add_ambient('drip', 1372, 114)
