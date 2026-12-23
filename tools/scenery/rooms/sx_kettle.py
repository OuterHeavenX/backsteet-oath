"""Kettle Street, lower level: a whole train in brown paper with a red bow, in the only clean room of the city.

The picture: a stage. Two white pavilions stand forward on the left and on the right; between them, 750 units long, the train of 1939 waits on the far
track as it was delivered, in brown paper, fourteen loops of string and a satin bow. In front of it an empty track, raked and polished: a train could come in
at any moment. Above it the name of the street, in stones, as tall as a man.
The light: milk-glass globes under a brass-edged girder, warm, one every 198 units, and nothing dark anywhere. Oak, brass, cobalt and brown paper keep the cream
tiles from being a bathroom. The floor shows everything once more, upside down and softer. The only dirt in this room is the player.
`lit`: seven small globes under the name, paper flowers in the ticket window. `one_stain`: the stain she has left. `open1..3`: the present is unwrapped, from the tail to the nose.

Small stories
* S1  PRIVATE. A. CRANE.: the A has been polished so often that only its shadow is left.
* S2  Nine of the 41 steps. On the seventh lies a child's glass marble; around it, it has been dusted.
* S3  A pyramid of empty polish tins, the top one open and half full. Seven pairs of white gloves, Monday to Sunday. Seven brushes by size, the last a toothbrush.
* S4  Behind one window under the paper a lamp is on. It has been on since 1939.
* S5  A three cent stamp on the last corner: TOO LONG. RETURNED.
* S6  Only the horn of No. 41 is worn at the rim, and under it stands a footstool with a cushion: somebody listens to the program every night, sitting.
* S7  The clock is right (the hands belong to the game: stills clock_hour, clock_minute).
* S8  Four oak drawers: WET, DRY, VERY DRY, MONDAY.
* S9  Under a glass dome one brown leaf: FOUND 1971.
* Days without a footprint: 17,898. Miss Crisp keeps count.
* S10 One tile in four thousand is upside down; beside it, in pencil, a date for every year it was allowed to stay.
And: one gold stone over the second T, where none belongs. One hook too many, with a cap on it. The gravel between the rails is raked. DRY."""
import contextlib
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from district import sea_line
from district.sea_line import hour
from kit import art2d, parcel
from kit import under as ul
from kit.arch import *
from scn import core, geo, rig
from scn.all import *
from scn.shade import Sh, cached

DISTRICT = 'sea_line'
FOOT = 214
PREVIEW = ['nico', 'insp_brawler', 'crisp', 'insp_heavy', 'tess']
LOOK, META, LIGHTMAP = hour('sx_kettle')
META = dict(META, grade=dict(META['grade'], lift='#0c0a08', saturation=1.14, contrast=1.10))
LAYERS = []

CREAM, PEARL, COBALT, NAVY, GOLD = '#f5eedd', '#e6dcc6', '#2f5fb0', '#1d3a78', '#e2a63c'
OAK, OAKD = '#a9682f', '#7a441e'
FED, CAPS, HAND, SEMI = 'Federo-Regular.ttf', 'BebasNeue-Regular.ttf', 'PermanentMarker-Regular.ttf', 'BarlowCondensed-Bold.ttf'
GLOBES = (300, 498, 702, 894, 1092, 1290)
BACK = 8.4                                                              # the far wall
L0, L1, R0 = -60, 430, 1204                                             # the pavilions
OPEN = ('open1', 'open2', 'open3')
CUT = dict(open1=1000, open2=640, open3=430)

FACES = ((560, 'townc', 3), (615, 'crisp', 0), (510, 'towna', 4), (670, 'townd', 1), (728, 'townb', 5), (765, 'towna', 2),
         (845, 'townb', 1), (940, 'townc', 2), (995, 'townd', 4), (1050, 'towna', 1, dict(flip=True)), (1145, 'townb', 2))
ON = dict(open1=(1050, 1145), open2=(765, 845, 940, 1050, 1145), open3=(560, 615, 670, 728, 765, 845, 940, 995, 1050, 1145))

STATES = dict(
    lit=dict(region=(532, 888, 2, 92), requires='sx_kettle_open'),
    one_stain=dict(region=(746, 814, 286, 314), requires='sx_kettle_open'),
    open1=dict(region=(936, 1188, 62, 262), requires='sx_day', over='lit'),
    open2=dict(region=(626, 1188, 62, 262), requires='sx_day & lamps>=75', over='open1'),
    open3=dict(region=(422, 1188, 62, 262), requires='sx_day & lamps>=100', over='open2'))


@contextlib.contextmanager
def own(K, seed):
    """a part with its own dice, so that everything after it comes out the same whether it is built or not"""
    s = K.rng.getstate()
    K.rng.seed(seed)
    try:
        yield
    finally:
        K.rng.setstate(s)


def light(K):
    rig.sky('#f4f2ff', '#e4e6f2', '#c8bcae', .58)
    for i in range(3):                                                  # soft and wide from the front: nobody stands in the dark here
        o = geo.light('AREA', (X(K.W * (i + .5) / 3), -15., 11.), 860, '#fff6ea', 15., size_y=5.)
        o.visible_glossy = False
        geo.aim(o, (X(K.W * (i + .5) / 3), 1., 1.6))
    for i in range(4):                                                  # over the floor
        o = geo.light('AREA', (X(K.W * (i + .5) / 4), D(290), 8.), 210, '#fff2dc', 9., (0, 0, 0), 5.)
        o.visible_glossy = False
    o = geo.light('AREA', (X(805), 3.4, 7.4), 470, '#ffe8c4', 27., size_y=1.4)     # what the row of globes gives the parcel
    o.visible_glossy = False
    geo.aim(o, (X(805), 5.6, 1.2))
    o = geo.light('AREA', (X(720), 5.0, 4.2), 560, '#fff2dc', 46., size_y=1.)      # and the ceiling behind it
    o.visible_glossy = False
    geo.aim(o, (X(720), 7.4, 7.))


# ================================================================================================= materials
@cached
def tile(c=CREAM, w=.40, h=.20, rough=.16, vary=.05, grout='#cdbf9f', soft=.07):
    """glazed tile that somebody has polished every day for forty-nine years"""
    s = Sh('tile')
    uv, base = s.uv(), lin(c)
    r, j = s.bricks(uv, w, h, .007, .5, .3)
    n = s.noise(uv, .55, 3, .5)
    col = s.mix(r, [q * (1 - vary) for q in base], [min(1., q * (1 + vary)) for q in base])
    col = s.mix(s.mul(s.smooth(n, .35, .7), soft), col, lin('#e8c890'))
    col = s.mix(j, col, lin(grout))
    return s.pbr(col, s.mixf(j, rough, .6), normal=s.bump(s.inv(j), .45, .008), spec=.5, coat=.12)


@cached
def shine_floor():
    """squares of 56 units, cream and pearl, four percent apart; a mirror for whoever does not lift his feet"""
    s = Sh('floor')
    x, y, _ = s.xyz(s.pos())
    a, b = s.ma('DIVIDE', x, 2.), s.ma('DIVIDE', y, 4.2)
    ch = s.absv(s.sub(s.fract(s.mul(s.add(s.floor(a), s.floor(b)), .5)), 0.))
    fx, fy = s.fract(a), s.fract(b)
    ex, ey = s.mn(fx, s.sub(1., fx)), s.mn(fy, s.sub(1., fy))
    j = s.mx(s.lt(ex, .0045), s.lt(ey, .0075))
    v = s.vec(x, s.mul(y, .45), 0.)
    n, m = s.noise(v, .35, 4, .55), s.noise(s.warp(v, .8, .8), 1.6, 5, .62)
    col = s.mix(s.gt(ch, .25), lin('#d6cfc0'), lin('#c6c3c0'))
    col = s.mix(s.mul(s.smooth(n, .3, .75), .22), col, lin('#b9b2a8'))
    col = s.mix(s.mul(s.smooth(s.absv(s.sub(m, .5)), .030, .0), .14), col, lin('#a99c88'))    # the vein of the stone
    col = s.mix(s.mul(j, .55), col, lin('#9c8a6c'))
    rough = s.mixf(s.smooth(s.noise(v, .7, 3), .35, .7), .13, .19)
    return s.pbr(col, rough, spec=1., coat=.55)


@cached
def raked():
    """gravel, washed, sorted by size and combed: the lines run along the track"""
    s = Sh('raked')
    x, y, _ = s.xyz(s.pos())
    w = s.add(y, s.mul(s.sub(s.noise(s.vec(s.mul(x, .4), y), 1.2, 2), .5), .05))
    l = s.ma('SINE', s.mul(w, 44.))
    f = s.noise(s.pos(), 26., 3, .7)
    col = s.mix(s.smooth(l, -1., 1.), lin('#c9bfae'), lin('#d3cab9'))
    col = s.mix(.25, col, s.times(col, s.mix(f, (.7,) * 3, (1.3,) * 3)))
    return s.pbr(col, .9, normal=s.bump(l, .3, .03))


def oak(c=OAK, along='x'):
    return wood(c, .35, .32, .12, along=along)


def gold():
    return flat(GOLD, .28, .5, .55)


def cob(c=COBALT):
    return tile(c, .20, .20, .12, .10, '#27437e', .0)


def white():
    return flat('#fbf3df', .30, .5)


def opal(k=1.):
    """milk glass with a lamp in it: never quite white"""
    return emit('#fff0cc', 3.4 * k, 2.1 * k)


# ================================================================================================= pictures
@art2d.cached
def sign_png(lines, bg='#f7eed8', fg='#1f3f86', w=300, h=100, font='Federo-Regular.ttf', edge='#1f3f86', rule='#d8a040', k=.98, clear=False):
    """enamel without a scratch"""
    q = 2
    im = Image.new('RGBA', (w * q, h * q), (0, 0, 0, 0) if clear else bg)
    d = ImageDraw.Draw(im)
    if edge:
        d.rectangle((0, 0, w * q - 1, h * q - 1), outline=edge, width=int(h * q * .045) + 2)
        if rule:
            m = int(h * q * .085) + 3
            d.rectangle((m, m, w * q - m, h * q - m), outline=rule, width=max(2, int(h * q * .02)))
    m = (h * .12 if edge else 0) * q
    r = (h * q - 2 * m) / len(lines)
    for i, t in enumerate(lines):
        d.text((w * q / 2, m + r * (i + .5)), t, font=art2d.fit(d, t, font, w * q * .97 - 2 * m, r * k), fill=fg, anchor='mm')
    return im


@art2d.cached
def name_png(w=322, h=60, k=6):
    """KETTLE STREET in small stones, x 549 to 871, y 14 to 74: every stone in place, and a single gold one over the second T, where none belongs"""
    rng, st = np.random.default_rng(1939), 1.55                          # a stone is 1.55 units wide
    W, H, ss = w * k, h * k, 4
    im = Image.new('L', (w * ss, h * ss), 0)
    d = ImageDraw.Draw(im)
    spots = []
    for t, x0, x1 in (('KETTLE', 554 - 549, 692 - 549), ('STREET', 712 - 549, 865 - 549)):
        f = ImageFont_(FED, 100 * ss)
        ws = [d.textlength(c, font=f) for c in t]
        gap = 7 * ss
        q = Image.new('L', (int(sum(ws) + gap * (len(t) - 1)) + 8 * ss, 140 * ss), 0)
        e, x = ImageDraw.Draw(q), 0
        for c, n in zip(t, ws):
            e.text((x, 0), c, font=f, fill=255, stroke_width=int(3.2 * ss))
            spots.append((c, x0 + (x + n / 2) / q.width * (x1 - x0)))
            x += n + gap
        bb = q.getbbox()
        im.paste(q.crop(bb).resize(((x1 - x0) * ss, 43 * ss), Image.LANCZOS), (x0 * ss, 9 * ss))
    a = np.asarray(im, np.float32) / 255
    wide = np.asarray(im.filter(ImageFilter.MaxFilter(13)), np.float32) / 255
    thin = np.asarray(im.filter(ImageFilter.MinFilter(9)), np.float32) / 255
    out = Image.new('RGBA', (W, H), '#cdb98e')
    o = ImageDraw.Draw(out)
    tt = [x for c, x in spots if c == 'T'][1]
    rows, cols = int(h / st), int(w / st)
    done = False
    for j in range(rows):
        off = 0 if j % 2 else .0
        for i in range(cols):
            cx, cy = (i + .5 + off) * w / cols, (j + .5) * h / rows
            p = min(int(cy * ss), h * ss - 1), min(int(cx * ss), w * ss - 1)
            e = min(i, j, cols - 1 - i, rows - 1 - j)
            if e < 1:
                c = '#1d3a78'
            elif e < 2:
                c = '#e0a840' if (i + j) % 2 else '#f3d68c'
            elif e < 3:
                c = '#2f5fb0'
            elif a[p] > .5:
                g = cy / h
                c = core.hexmix('#2f66be', '#16387e', g) if thin[p] > .5 else '#0f2a66'
            elif wide[p] > .5:
                c = '#f3dca6'
            else:
                c = '#f6ead0'
            v = float(rng.uniform(-.09, .07))
            if not done and a[p] < .5 and abs(cx - tt) < .8 and 5.4 < cy < 6.9:
                c, v, done = '#f08c00', .0, True
            c = shade(c, v)
            x0, y0, x1, y1 = i * W / cols, j * H / rows, (i + 1) * W / cols, (j + 1) * H / rows
            z = [rng.uniform(-.5, .5) for _ in range(4)]
            if a[p] > .5:                                                # set close, blue on blue
                o.rectangle((x0 - .5, y0 - .5, x1 + .5, y1 + .5), fill='#122c62')
            o.rectangle((x0 + 1 + z[0], y0 + 1 + z[1], x1 - 1 + z[2], y1 - 1 + z[3]), fill=c)
    return out


def ImageFont_(name, size):
    from PIL import ImageFont
    return ImageFont.truetype(geo.font_path(name), int(size))


@art2d.cached
def kettle_png(w=122, h=33, k=8):
    """what the street is called after: the harbor at breakfast, in stones. Its steam is the smoke of a steamer"""
    ss, rng = 4, np.random.default_rng(41)
    im = Image.new('RGB', (w * ss, h * ss), '#f4d9a0')
    d = ImageDraw.Draw(im)
    S_ = lambda *q: [(x * ss, y * ss) for x, y in q]
    for y in range(h * ss):
        d.line((0, y, w * ss, y), fill=core.hexmix('#8fc0dc', '#ffe0a0', min(1, y / (22 * ss))))
    d.ellipse((50 * ss, 12 * ss, 72 * ss, 34 * ss), fill='#ffc64a')
    for i in range(9):
        a = math.pi * (i + .5) / 9
        c, s = math.cos(a), math.sin(a)
        d.polygon(S_((61 + 13 * c - 1.1 * s, 23 - 13 * s - 1.1 * c), (61 + 20 * c, 23 - 20 * s), (61 + 13 * c + 1.1 * s, 23 - 13 * s + 1.1 * c)), fill='#f8a838')
    d.rectangle((0, 23 * ss, w * ss, h * ss), fill='#2f6fb4')
    for j in range(3):
        for i in range(12):
            x = i * 11 + (j % 2) * 5
            d.arc(((x) * ss, (23.5 + j * 3) * ss, (x + 9) * ss, (28 + j * 3) * ss), 190, 350, fill='#a8d4ea', width=int(1.1 * ss))
    x = 27                                                               # the kettle
    d.arc(((x - 6.5) * ss, 3 * ss, (x + 6.5) * ss, 19 * ss), 180, 360, fill='#7a441e', width=int(1.8 * ss))
    d.polygon(S_((x + 7, 17), (x + 16, 10.5), (x + 17.5, 12.5), (x + 9, 24)), fill='#c2372c')
    d.ellipse(((x - 11) * ss, 11 * ss, (x + 11) * ss, 29 * ss), fill='#d8442f')
    d.rectangle(((x - 11) * ss, 25 * ss, (x + 11) * ss, 29.5 * ss), fill='#a82a24')
    d.ellipse(((x - 8) * ss, 13 * ss, (x - 3) * ss, 20 * ss), fill='#f48a64')
    d.ellipse(((x - 2) * ss, 8.5 * ss, (x + 2) * ss, 12 * ss), fill='#f0c040')
    for i, (a, b, r_) in enumerate(((46, 9, 2.6), (50, 6.5, 3.2), (56, 5, 3.6), (63, 5, 3.2), (70, 6, 2.8), (77, 8, 2.2))):      # which turns into
        d.ellipse(((a - r_) * ss, (b - r_ * .8) * ss, (a + r_) * ss, (b + r_ * .8) * ss), fill='#fffaf0')
    d.polygon(S_((74, 21), (110, 21), (105, 28), (79, 28)), fill='#1d3a78')      # a steamer
    d.rectangle((82 * ss, 16 * ss, 101 * ss, 21 * ss), fill='#fff4dc')
    d.rectangle((78.5 * ss, 10 * ss, 81.5 * ss, 21 * ss), fill='#c2372c')
    d.rectangle((88 * ss, 11 * ss, 92 * ss, 16 * ss), fill='#f0c040')
    d.rectangle((74 * ss, 23.4 * ss, 109 * ss, 24.6 * ss), fill='#f0c040')
    for i in range(4):
        d.ellipse(((84 + i * 4.4) * ss, 17.4 * ss, (86 + i * 4.4) * ss, 19.4 * ss), fill='#2f6fb4')
    st = 1.0
    out = Image.new('RGBA', (w * k, h * k), '#c4b08a')
    o, px = ImageDraw.Draw(out), np.asarray(im)
    cols, rows = int(w / st), int(h / st)
    for j in range(rows):
        for i in range(cols):
            c = px[int((j + .5) * h / rows * ss), int((i + .5) * w / cols * ss)]
            v = float(rng.uniform(.88, 1.07))
            if min(i, j, cols - 1 - i, rows - 1 - j) == 0:
                c = (29, 58, 120)
            o.rectangle((i * k * st + .7, j * k * st + .7, (i + 1) * k * st - .9, (j + 1) * k * st - .9), fill=tuple(int(min(255, q * v)) for q in c))
    return out


@art2d.cached
def board_png(w=1070, h=355):
    """the next departure"""
    im = Image.new('RGBA', (w, h), '#1f3f7c')
    d = ImageDraw.Draw(im)
    for y in (112, 196, 280):
        d.line((20, y, w - 20, y), fill='#4a70b8', width=4)
    d.text((w / 2, 58), 'NEXT TRAIN', font=art2d.font(FED, 86), fill='#f3cf7c', anchor='mm')
    for i, (a, b, c) in enumerate((('THE SEA', 'SEPT. 2', 'SOON'), ('THE SEA', 'SEPT. 3', 'ALSO SOON'), ('SALT STREET', 'SEPT. 3', 'CLEAN'))):
        y = 155 + i * 82
        for t, x, s in ((a, 40, 'lm'), (b, 560, 'mm'), (c, w - 40, 'rm')):
            d.text((x, y), t, font=art2d.font(CAPS, 70), fill='#fff6e0', anchor=s)
    return im


@art2d.cached
def looking_png(w=240, h=360):
    """what the mirror sees: the other half of a very tidy station"""
    im = Image.new('RGBA', (w, h), '#efe6d2')
    d = ImageDraw.Draw(im)
    for y in range(h):
        c = core.hexmix('#9fb8cc', '#e6cf9e', min(1, y / (h * .62)))
        d.line((0, y, w, y), fill=c)
    d.rectangle((0, h * .20, w, h * .235), fill='#5a80c4')
    d.rectangle((0, h * .245, w, h * .255), fill='#dca648')
    d.rectangle((0, h * .70, w, h), fill='#b8b0a4')
    d.rectangle((0, h * .69, w, h * .712), fill='#6d8cc6')
    for x, y, r in ((52, 60, 24), (172, 74, 17), (214, 84, 11)):
        d.line((x, 0, x, y), fill='#b88a3c', width=4)
        d.ellipse((x - r, y - r, x + r, y + r), fill='#fffbe8')
        d.ellipse((x - r * .7, h * .84 - r * 2, x + r * .7, h * .84 + r * 2), fill='#f3e8cc')
    im = im.filter(ImageFilter.GaussianBlur(4))
    g = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    e = ImageDraw.Draw(g)
    for a, b in ((30, 46), (92, 14)):
        e.polygon([(a, h), (a + b, h), (a + b + 150, 0), (a + 150, 0)], fill=(255, 255, 255, 70))
    return Image.alpha_composite(im, g)


@art2d.cached
def streak_png(w=80, h=260, c=(255, 244, 214)):
    """a globe in the polished floor: long and soft"""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = (x - w / 2 + .5) / (w / 2), (y + .5) / h
    a = np.exp(-(u / .36) ** 2) * np.clip(np.sin(np.pi * v), 0, 1) ** 1.3 * (1 - np.abs(u)) ** .3
    a = a + .7 * np.exp(-(u / .5) ** 2 - ((v - .42) / .10) ** 2)
    im = np.zeros((h, w, 4), np.uint8)
    im[..., :3] = c
    im[..., 3] = np.clip(a * 84, 0, 255)
    return Image.fromarray(im)


@art2d.cached
def band_png(w=770, h=90):
    """the parcel in the floor: a warm brown band that fades towards us"""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    a = np.clip(np.minimum(x, w - 1 - x) / 14, 0, 1) * np.clip(1 - y / h, 0, 1) ** 1.2 * np.clip((y + 3) / 8, 0, 1)
    a *= 1 - .7 * np.exp(-((x - 381) / 5) ** 2)
    im = np.zeros((h, w, 4), np.uint8)
    im[..., :3] = (190, 122, 62)
    r = np.exp(-((x - 48) / 26) ** 2)[..., None]
    im[..., :3] = im[..., :3] * (1 - r) + np.array((214, 40, 36)) * r
    im[..., 3] = np.clip(a * 105, 0, 255)
    return Image.fromarray(im)


@art2d.cached
def stain_png(w=300, h=100):
    """a footprint in tea, more or less, with a line of chalk around it, drawn by somebody who has had to sit down"""
    im = Image.new('RGBA', (w * 2, h * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    W, H, r = w * 2, h * 2, random.Random(4)
    pts = [(W / 2 + W * .37 * math.cos(t) * (1 + .05 * math.sin(3 * t + 1) + r.uniform(-.02, .02)), H / 2 + H * .31 * math.sin(t) * (1 + .08 * math.sin(4 * t))) for t in (i * math.pi / 24 for i in range(48))]
    d.polygon(pts, fill=(134, 112, 84, 215))
    q = [(W / 2 + (x - W / 2) * .84, H / 2 + (y - H / 2) * .78) for x, y in pts]
    d.polygon(q, fill=(152, 131, 100, 205))
    for x, y, s in ((.86, .30, 7), (.90, .62, 5), (.13, .70, 6)):
        d.ellipse((W * x - s, H * y - s * .6, W * x + s, H * y + s * .6), fill=(134, 112, 84, 200))
    im = im.filter(ImageFilter.GaussianBlur(1.2))
    d = ImageDraw.Draw(im)
    e = [(W / 2 + (x - W / 2) * 1.24, H / 2 + (y - H / 2) * 1.38) for x, y in pts]
    for i in range(len(e)):
        if i % 9:
            d.line((e[i], e[(i + 1) % len(e)]), fill=(255, 254, 246, 255), width=8)
    return im.resize((w, h), Image.LANCZOS)


@art2d.cached
def face_png(s=440):
    q = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(q)
    d.ellipse((2, 2, s - 3, s - 3), fill='#fffaea')
    c = s / 2
    for i in range(60):
        a = math.radians(i * 6)
        r0, w = (.80, 12) if i % 5 == 0 else (.88, 4)
        d.line((c + math.sin(a) * c * r0, c - math.cos(a) * c * r0, c + math.sin(a) * c * .94, c - math.cos(a) * c * .94), fill='#1d3a78', width=w)
    for i in (12, 3, 6, 9):
        a = math.radians(i * 30)
        d.text((c + math.sin(a) * c * .62, c - math.cos(a) * c * .62), str(i), font=art2d.font(FED, 84), fill='#1d3a78', anchor='mm')
    d.text((c, c * 1.30), 'RIGHT', font=art2d.font(CAPS, 32), fill='#b06a2a', anchor='mm')
    return q


@art2d.cached
def corner_png(w=280, h=280):
    """somebody has looked, once: cream, a stripe of blue, and then tape and shame"""
    k = 2
    im = Image.new('RGBA', (w * k, h * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    W, H = w * k, h * k
    tear = [(.10, .30), (.22, .16), (.40, .22), (.52, .08), (.70, .14), (.90, .10), (.93, .34), (.84, .48), (.92, .66), (.74, .72), (.66, .90), (.44, .80), (.30, .88), (.20, .66), (.06, .56)]
    big = [((x - .5) * 1.13 + .5, (y - .5) * 1.13 + .5) for x, y in tear]
    d.polygon([(x * W, y * H) for x, y in big], fill='#f3d9a8')
    m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).polygon([(x * W, y * H) for x, y in tear], fill=255)
    u = Image.new('RGBA', im.size, '#f4e8c8')
    e = ImageDraw.Draw(u)
    e.rectangle((0, H * .52, W, H), fill='#2f86a6')
    e.rectangle((0, H * .485, W, H * .53), fill='#e2a63c')
    e.polygon([(0, 0), (W, 0), (W, H * .2), (0, H * .34)], fill='#d8c8a0')
    im.paste(u, (0, 0), m)
    t = Image.new('RGBA', im.size, (0, 0, 0, 0))
    f = ImageDraw.Draw(t)
    for a in (.72, -.66):
        c, s = math.cos(a), math.sin(a)
        L, B = W * .56, W * .062
        f.polygon([(W * .5 + x * c - y * s, H * .5 + x * s + y * c) for x, y in ((-L, -B), (L, -B), (L, B), (-L, B))], fill=(236, 214, 150, 190), outline=(190, 150, 80, 230))
        t = Image.alpha_composite(t, Image.new('RGBA', im.size, (0, 0, 0, 0)))
        f = ImageDraw.Draw(t)
    return Image.alpha_composite(im, t)


@art2d.cached
def stamp_png(w=260, h=180):
    im = Image.new('RGBA', (w * 2, h * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 14, 8, 178, 196
    d.rectangle((x0, y0, x1, y1), fill='#fbf4e0')
    for i in range(9):
        for y in (y0, y1):
            d.ellipse((x0 + i * 20.5 - 6, y - 6, x0 + i * 20.5 + 6, y + 6), fill=(0, 0, 0, 0))
        for x in (x0, x1):
            d.ellipse((x - 6, y0 + i * 23.5 - 6, x + 6, y0 + i * 23.5 + 6), fill=(0, 0, 0, 0))
    d.rectangle((x0 + 16, y0 + 16, x1 - 16, y1 - 16), fill='#7a5aa0')
    d.text(((x0 + x1) / 2, 84), '3', font=art2d.font('AbrilFatface-Regular.ttf', 118), fill='#fbf4e0', anchor='mm')
    d.text(((x0 + x1) / 2, 160), 'CENTS', font=art2d.font(CAPS, 40), fill='#fbf4e0', anchor='mm')
    for i in range(4):
        d.arc((150 + i * 0, 20 + i * 26, 330, 60 + i * 26), 200, 340, fill='#3a3440', width=6)
    d.ellipse((168, 22, 292, 146), outline='#3a3440', width=6)
    d.text((230, 84), "'39", font=art2d.font(CAPS, 56), fill='#3a3440', anchor='mm')
    for i, t in enumerate(('TOO LONG.', 'RETURNED.')):
        d.text((300, 232 + i * 70), t, font=art2d.fit(d, t, HAND, 400, 74), fill='#173a9c', anchor='mm')
    return im


@art2d.cached
def gloves_png(w=560, h=170):
    """seven pairs of white gloves"""
    im = Image.new('RGBA', (w * 2, h * 2), '#29498f')
    d = ImageDraw.Draw(im)
    st = w * 2 / 7
    for i, t in enumerate(('MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN')):
        c = st * (i + .5)
        for s in (-1, 1):
            x = c + s * 30
            d.rounded_rectangle((x - 21, 92, x + 21, 196), 14, fill='#fffaf0')
            for q in range(4):
                d.rounded_rectangle((x - 21 + q * 10.6, 40 + abs(q - 1.4) * 9, x - 12 + q * 10.6, 120), 4, fill='#fffaf0')
            d.line((x - s * 20, 150, x - s * 38, 104), fill='#fffaf0', width=12)
            d.line((x - 20, 180, x + 20, 180), fill='#c8b890', width=5)
        d.rectangle((c - 50, 236, c + 50, 306), fill='#f4e4b8')
        d.text((c, 271), t, font=art2d.font(CAPS, 66), fill='#1d2f5c', anchor='mm')
    return im


@art2d.cached
def days_png(w=260, h=285):
    """Miss Crisp keeps count"""
    im = Image.new('RGBA', (w * 2, h * 2), '#a9682f')
    d = ImageDraw.Draw(im)
    d.rectangle((18, 18, w * 2 - 18, h * 2 - 18), fill='#fffaec', outline='#7a441e', width=5)
    for y, t, s in ((92, 'DAYS WITHOUT', 92), (176, 'A FOOTPRINT', 92)):
        d.text((w, y), t, font=art2d.fit(d, t, HAND, w * 2 - 64, s), fill='#1c1a22', anchor='mm')
    for i, c in enumerate('17898'):
        x = 44 + i * 87
        d.rounded_rectangle((x, 262, x + 80, 420), 8, fill='#2f5fb0', outline='#1d3a78', width=5)
        d.text((x + 40, 340), c, font=art2d.font(CAPS, 150), fill='#fff6e0', anchor='mm')
        d.line((x + 4, 340, x + 76, 340), fill='#1d3a78', width=4)
    d.text((w, 486), 'E. CRISP', font=art2d.fit(d, 'E. CRISP', HAND, 260, 64), fill='#5a5464', anchor='mm')
    return im


@art2d.cached
def years_png(w=200, h=220):
    """a cross, and a date for every year it was allowed to stay"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = art2d.font(HAND, 19)
    y = 1939
    for c in range(4):
        for r in range(12):
            if y <= 1988:
                d.text((30 + c * 46, 14 + r * 17), str(y)[2:], font=f, fill='#6a6470', anchor='mm')
                y += 1
    return im


# ================================================================================================= the hall
def put(path, x, z, w, h, y=-.03, rot=0., glow=.10, name='card sharp', **k):
    return geo.card(path, x, z, w, h, y=y, rot=rot, glow=glow, name=name, **k)


def at(path, x0, x1, y0, y1, d=-.03, **k):
    """a picture hung so that it fills screen x0..x1, y0..y1 on a wall at depth d"""
    return put(path, X((x0 + x1) / 2), Z((y0 + y1) / 2, d), X(x1) - X(x0), Z(y0, d) - Z(y1, d), y=d, **k)


def floor(K):
    g = G('floor')
    g.box(X(L0), X(K.W + 60), D(410), 0., -.62, 0, shine_floor(), front=flat('#cfc0a0'))
    g.build()
    g = G('floor lines noink flat')
    for y, w, m in ((219.6, 2.1, cob()), (222.4, .45, gold()), (216.9, .45, gold())):       # a ribbon of cobalt along the whole room, one line of brass on either side
        g.quadz(X(L0), X(K.W + 60), D(y + w), D(y - w), .004, m)
    g.build()
    at_floor = lambda p, u0, u1, y0, y1, **k: geo.floor_card(p, X((u0 + u1) / 2), D((y0 + y1) / 2), X(u1) - X(u0), D(y0) - D(y1), **k)
    for u in GLOBES:
        floor_streak(u, 300, 26, 78)
    at_floor(band_png(), 420, 1192, 217.5, 262, z=.006, name='warm band noink flat')
    at_floor(sign_png(('MIND THE GAP.', 'IT HAS BEEN CLEANED.'), bg='#2a55a4', fg='#fffbea', w=520, h=120, font=CAPS, edge='#e2a63c', rule=None, k=1.05), 1000, 1062, 217.4, 229.4, z=.012, glow=.12, name='gap words noink flat')
    for u, y, w, h, lines, bg, fg in ((1360, 236, 58, 15, ('WIPE YOUR FEET',), '#8a6238', '#f6e6be'), (1352, 251, 36, 9, ('AND THIS ONE.',), '#5e7cb6', '#f8efd8')):
        q = G('mat noink')
        q.box(X(u - w / 2), X(u + w / 2), D(y + h / 2), D(y - h / 2), 0, .022, flat(bg, .95), top=mat_cloth(bg))
        q.build()
        at_floor(sign_png(lines, fg=fg, w=int(w * 8), h=int(h * 8), font=CAPS, edge=fg, rule=None, clear=True, k=.92), u - w / 2 + .8, u + w / 2 - .8, y - h / 2 + .4 - .6, y + h / 2 - .4 - .6, z=.026, glow=.12, name='mat words noink flat')
    K.puddle(0, 214, K.W, 130, .22)


def mat_cloth(c):
    return cloth(c, None, .1, .98)


def floor_streak(u, y, w, h):
    from rooms.up_lobby import shine
    me = bpy.data.meshes.new('streak')
    x0, x1, a, b = X(u - w / 2), X(u + w / 2), D(y + h / 2), D(y - h / 2)
    me.from_pydata([(x0, a, .007), (x1, a, .007), (x1, b, .007), (x0, b, .007)], [], [(0, 1, 2, 3)])
    geo._uv(me, False)
    me.materials.append(shine(streak_png(), 1.))
    return link(bpy.data.objects.new('streak noink flat', me))


def beds(K):
    """the two tracks: the near one empty, raked and polished; a train could stop on it at any moment"""
    g, a, b = G('pit'), X(L1 - 12), X(R0 + 14)
    g.quadz(a, b, 0., BACK + .1, -.52, raked())
    g.box(a, b, 4.42, 4.60, -.52, -.36, white())                         # kerb between the two
    g.box(a, b, 4.40, 4.42, -.42, -.37, cob())
    sl, ir, br = oak('#c2a884', 'y'), flat('#8d9098', .4, .5, .4), flat('#eef4f6', .12, .8, .9)
    r = random.Random(3)
    for d in (2.55, 6.35):
        x = a + .2
        while x < b:
            g.box(x - .13, x + .13, d - 1.15, d + 1.15, -.56, -.475, sl)
            x += 1.0
        for k in (-1, 1):
            q = d + k * .71
            g.box(a, b, q - .06, q + .06, -.46, -.44, ir)
            g.box(a, b, q - .014, q + .014, -.44, -.36, ir)
            g.box(a, b, q - .040, q + .040, -.36, -.325, br)
    g.build()
    g = G('coping')
    g.box(X(L1), X(R0), -.02, .10, -.10, .012, white())
    g.build()


def far_wall(K):
    g, d = G('far wall'), BACK
    z = lambda y: Z(y, d)
    a, b = X(L0), X(K.W + 60)
    g.box(a, b, d, d + .2, -.6, z(8), tile(CREAM, .42, .21))
    for y0, y1, m, o in ((8, 11.4, cob(), .05), (11.4, 12.4, gold(), .07), (4, 8, white(), .16), (76, 78, gold(), .04), (78, 84, cob(), .03), (150, 214, cob(NAVY), .02)):
        g.box(a, b, d - o, d, z(y1), z(y0), m)
    for u in (447, 498, 928, 1010, 1092, 1174):                     # flat pilasters, cobalt lozenges between them
        g.box(X(u - 5), X(u + 5), d - .10, d, z(100), z(12.4), tile('#fbf6ea', .36, .18))
        g.box(X(u - 6.5), X(u + 6.5), d - .14, d, z(20), z(12.4), oak())
        g.box(X(u - 6), X(u + 6), d - .13, d, z(22), z(20.8), gold())
        g.box(X(u - 1.2), X(u + 1.2), d - .115, d - .10, z(70), z(28), cob())
    for u in (472.5, 969, 1051, 1133):
        cx, cz = X(u), z(46)
        for r_, m, o in ((.74, gold(), .02), (.68, cob(), .035), (.36, gold(), .05), (.30, tile('#fbf6ea', .2, .1), .06)):
            g.poly([(cx, d - o, cz + r_), (cx - r_ * 1.0, d - o, cz), (cx, d - o, cz - r_), (cx + r_ * 1.0, d - o, cz)][::1], m)
        geo.text('4', cx, cz, .30, cob(NAVY), FED, y=d - .07, ext=.004, bev=0, name='four sharp')
        for q in (28.5, 63.5):
            g.box(X(u - 19), X(u + 19), d - .012, d, z(q + .6), z(q - .6), cob())
    # the name of the street, as tall as a man
    g.box(X(544), X(876), d - .16, d, z(77.6), z(10.6), oak())
    g.box(X(546.5), X(873.5), d - .19, d - .15, z(75.6), z(12.6), gold())
    g.build()
    at(name_png(), 549, 871, 14, 74, d=d - .20, glow=.03, name='name sharp')
    if K.state == 'lit' or K.state in OPEN:                              # the day comes after the evening the station was opened
        g = G('small globes')
        for i in range(7):
            u = 570 + 47 * i
            x, zz, dd = X(u), Z(75.5, d - .42), d - .42
            g.ball(x, dd, zz, .15, opal(1.4), 16)
            g.lathe([(.05, .10), (.075, .13), (.03, .17), (0, .18)], x, dd, zz, brass(), 12)
            g.tube([(x, dd, zz + .17), (x, dd + .02, zz + .26), (x, d - .20, zz + .27)], .018, brass(), 6)
            o = geo.light('POINT', (x, dd - .12, zz + .10), 15, '#ffdc98', .12)
            o.visible_glossy = False
            K.glow(u, 77, 22, '#ffe2a8', .10)
        g.build()
        o = geo.light('AREA', (X(710), d - .8, Z(80, d - .8)), 46, '#ffd890', 11., size_y=.2)
        o.visible_glossy = False
        geo.aim(o, (X(710), d, Z(30, d)))


def vault(K):
    """a coffered ceiling, cream and gold; it rises towards us, or we should never see it"""
    g = G('vault')
    pts = [(BACK, Z(4.6, BACK))]
    for dy, dz in ((-.30, .55), (-1.35, 1.0), (-1.45, .92), (-1.5, .90), (-1.6, .95)):
        pts.append((pts[-1][0] + dy, pts[-1][1] + dz))
    n0, n1 = pts[1:], None
    a, b = X(L0), X(K.W + 60)
    cream, deep, rib = flat('#f3e6c8', .6), flat('#dcc9a0', .7), flat('#fbf1d8', .5)
    g.prism([pts[0], pts[1], (pts[1][0] + .2, pts[1][1] + .1), (pts[0][0] + .2, pts[0][1])], a, b, cream)

    def strip(p, q, x0, x1, o0, o1, m):
        ty, tz = q[0] - p[0], q[1] - p[1]
        l = math.hypot(ty, tz)
        ny, nz = tz / l * -1, ty / l                                     # towards us and down
        f = lambda c, o: (c[0] + ny * o, c[1] + nz * o)
        s = [f(p, o0), f(q, o0), f(q, o1), f(p, o1)]
        g.prism(s, x0, x1, m)
    us = list(range(-60, int(K.W) + 100, 33))
    for i, (p, q) in enumerate(zip(n0, n0[1:])):
        strip(p, q, a, b, -.12, -.10, deep)
        for k in range(len(us) - 1):
            x0, x1 = X(us[k]), X(us[k + 1])
            c = lambda t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
            strip(c(.24), c(.80), x0 + .22, x1 - .22, -.10, -.085, cob('#5f86c8') if (i + k) % 2 else flat('#e9d6a8', .5))
        strip(p, (p[0] + (q[0] - p[0]) * .12, p[1] + (q[1] - p[1]) * .12), a, b, -.10, .05, rib)
        strip((p[0] + (q[0] - p[0]) * .12, p[1] + (q[1] - p[1]) * .12), (p[0] + (q[0] - p[0]) * .145, p[1] + (q[1] - p[1]) * .145), a, b, -.10, .02, gold())
        for k, u in enumerate(us):
            w = .15 if k % 2 == 0 else .07
            strip(p, q, X(u) - w, X(u) + w, -.10, .09 if k % 2 == 0 else .04, rib)
    g.build()


def lamps(K):
    """six globes on a girder, a hook for each, and one hook too many: it has got a cap"""
    d, W_ = -.9, white()
    g = G('girder')
    z = lambda y: Z(y, d)
    a, b = X(L0), X(K.W + 60)
    g.box(a, b, d - .10, d + .10, z(5.0), z(-6.5), W_)
    g.box(a, b, d - .16, d + .16, z(-5.2), z(-7.4), W_)
    g.box(a, b, d - .16, d + .16, z(6.2), z(4.6), gold())
    g.box(a, b, d - .115, d - .10, z(1.6), z(-2.6), cob())
    for u in range(-40, int(K.W) + 50, 11):
        for y in (3.3, -4.2):
            g.lathe([(.040, 0), (.03, -.025), (0, -.035)], X(u), d - .10, z(y), W_, 8, 'y')
    br = brass()

    def hook(u):
        x, zz = X(u), z(6.2)
        g.lathe([(.09, 0), (.09, -.05), (.03, -.08), (.03, -.13), (0, -.13)], x, d, zz, br, 12)
        g.tube([(x + .085 * math.sin(t), d, zz - .21 + .085 * math.cos(t)) for t in (k * .42 for k in range(12))], .022, br, 7)
    for u in GLOBES + (990,):
        hook(u)
    for u in GLOBES:
        x, zz, r = X(u), z(88), .37
        with grab() as o:
            q = G('milk globe')
            q.ball(x, d, zz, r, opal(), 28)
            q.lathe([(r * .42, r * .86), (r * .52, r * .92), (r * .50, r * 1.06), (r * .24, r * 1.20), (r * .14, r * 1.5), (.02, r * 1.6)], x, d, zz, br, 20)
            q.lathe([(0, -r * 1.16), (r * .08, -r * 1.10), (r * .05, -r * 1.02), (r * .20, -r * .97)], x, d, zz, br, 12)
            q.tube([(x, d, zz + r * 1.5), (x, d, z(11.5))], .020, br, 8)
            q.ball(x, d, z(50), .045, br, 10)
            q.build()
        o = geo.light('POINT', (x, d - .42, zz - .10), 78, '#ffe4b0', .22)
        o.visible_glossy = False
        K.glow(u, 88, 48, '#fff0cc', .10)
    x, zz = X(990), z(6.2) - .21                                          # the cap: knitted, blue, with a bobble, so that it does not catch cold
    g.lathe([(.135, -.11), (.150, -.08), (.135, -.03), (.12, .03), (.07, .09), (0, .11)], x + .03, d - .06, zz - .02, cloth('#3f6fc0', '#f2e2b8', .05), 16)
    g.ball(x + .03, d - .06, zz + .12, .045, flat('#f6ead0', .9), 8)
    g.build()


# ================================================================================================= the west: tunnel, private stair, the front wall
def pavilion(K, u0, u1, y0, holes, name):
    """a white wall that stands forward: tiles, a ribbon of cobalt, an oak rail with a brass edge, a cornice"""
    g, T = G(name), tile()
    a, b, top = X(u0), X(u1), Z(y0)
    hs = [(X(p), X(q), Z(f), Z(e)) for p, q, e, f in holes]
    g.holes(a, b, 0, top - .06, hs, 0, .35, T)

    def run(z0, z1, o, m):
        cut = sorted((p, q) for p, q, e, f in hs if e < z1 and f > z0)
        x = a
        for p, q in cut + [(b, b)]:
            if p > x + .01:
                g.box(x, p, -o, 0, z0, z1, m)
            x = max(x, q)
    run(.0, Z(206), .035, cob(NAVY))
    run(Z(206), Z(205), .05, gold())
    run(Z(171.4), Z(168.6), .055, oak())
    run(Z(168.6), Z(167.8), .07, gold())
    run(top - .54, top - .20, .03, cob())
    run(top - .57, top - .54, .045, gold())
    g.box(a - .06, b + .06, -.16, .40, top - .20, top - .09, oak())
    g.box(a - .10, b + .10, -.22, .40, top - .09, top, oak(OAKD), top=flat('#e8ddc4', .5))
    g.box(a - .06, b + .06, -.17, -.155, top - .165, top - .125, gold())
    return g, T


def arch(g, u, hw, y, rise, m, ring=True):
    """round head in a rectangular opening, with a ring of cobalt and brass"""
    x, z = X(u), Z(y)
    ul._spandrels(g, x, hw, z, rise, -.002, m)
    if ring:
        for r0, r1, o, mm in ((1., 1. + .16 / hw, .05, cob()), (1. + .16 / hw, 1. + .20 / hw, .07, gold())):
            n = 22
            for i in range(n):
                t0, t1 = math.pi * i / n, math.pi * (i + 1) / n
                p = [(x + hw * k * math.cos(t), -o, z + rise * (1 + (k - 1) * hw / rise) * math.sin(t)) for k, t in ((r0, t0), (r1, t0), (r1, t1), (r0, t1))]
                g.poly(p, mm)
            for s in (-1, 1):
                p, q = sorted((x + s * hw * r0, x + s * hw * r1))
                g.box(p, q, -o, 0, 0, z, mm)


def west(K):
    g, T = pavilion(K, L0, L1, 40, [(8, 88, 100, 214), (186, 242, 138, 214)], 'west wall')
    arch(g, 48, (X(88) - X(8)) / 2, 134, Z(100) - Z(134), T)
    arch(g, 214, (X(242) - X(186)) / 2, 152, Z(138) - Z(152), T)
    for u in (290, 424):                                                 # tall panels between flat pilasters
        g.box(X(u - 5.5), X(u + 5.5), -.05, 0, Z(168), Z(57), tile('#fbf6ea', .36, .18))
        g.box(X(u - 7), X(u + 7), -.09, 0, Z(62), Z(55.5), oak())
        g.box(X(u - 6.5), X(u + 6.5), -.08, 0, Z(64), Z(63), gold())
    g.box(X(150.5), X(279.5), -.07, 0, Z(94), Z(55), oak())
    g.box(X(152.5), X(277.5), -.085, 0, Z(92.2), Z(56.8), gold())
    at(kettle_png(), 154, 276, 58, 91, d=-.09, glow=.14, name='kettle sharp')
    g.box(X(311.5), X(414), -.10, 0, Z(97.5), Z(57), oak())
    g.box(X(310), X(415.5), -.15, 0, Z(57), Z(54.5), oak(OAKD))
    at(board_png(), 314, 411.5, 59.5, 95, d=-.11, glow=.12, name='board sharp')
    at(sign_png(('TO LAMPLIGHT PIER',), bg='#24539e', fg='#fff8e4', w=880, h=130, font=FED, edge='#e6b050', rule=None, k=1.05), 4, 104, 62, 77, d=-.06, name='pier sharp solid')
    # ---- the tunnel: tiled for the first ten meters, then the iron begins; it bends away to the left
    n, za = 40, 4.7
    path = [(X(92) - (X(92) - X(-6)) * t, .35 + 5.6 * t ** 1.7) for t in (i / n for i in range(n + 1))]
    for z0, z1, m, o in ((0, .28, cob(NAVY), .0), (.28, 1.62, tile(), .0), (1.62, 1.86, cob(), .0), (1.86, za, tile(), .0)):
        for (x0, d0), (x1, d1) in zip(path, path[1:]):
            g.poly([(x1, d1 - o, z0), (x0, d0 - o, z0), (x0, d0 - o, z1), (x1, d1 - o, z1)], m)
    g.tube([(x - .03, d - .10, 1.02) for x, d in path], .028, brass(), 8)
    g.quadz(X(-10), X(94), .35, 7., .001, shine_floor())
    g.box(X(-14), X(8), .35, .5, 0, 4.6, T)
    iron, rib = flat('#8a6e5c', .55, .4, .3), flat('#5c463c', .5, .4, .3)       # where the iron begins; the dusters have not got further than this
    for i, ((x0, d0), (x1, d1)) in enumerate(zip(path, path[1:])):
        if i >= 27:
            g.poly([(x1, d1 - .03, 0), (x0, d0 - .03, 0), (x0, d0 - .03, za), (x1, d1 - .03, za)], iron)
            if i % 3 == 0:
                g.rod((x0, d0 - .08, 0), (x0, d0 - .08, za), .07, rib, 6)
            for z in (.7, 1.6, 2.5, 3.4):
                g.rod((x0, d0 - .06, z), (x1, d1 - .06, z), .035, rib, 5)
    g.lathe([(.12, 0), (.12, -.05), (0, -.06)], X(66), 2.0, 2.15, brass(), 14, 'y')
    g.ball(X(66), 1.86, 2.15, .10, opal(1.1), 14)
    o = geo.light('POINT', (X(52), 1.5, 2.7), 55, '#ffe2ae', .2)
    o.visible_glossy = False
    # ---- nine of the 41 steps
    x0, x1 = X(186), X(242)
    st, rs = .36, .2
    for i in range(9):
        g.box(x0 - .02, x1 + .02, .02 + i * st, .02 + (i + 1) * st + .02, 0 if i == 0 else i * rs - .02, (i + 1) * rs, tile('#d9ccb0', .5, .2), top=flat('#fbf4e4', .35))
        g.box(x0, x1, .005 + i * st, .03 + i * st, (i + 1) * rs - .035, (i + 1) * rs + .006, gold())
    g.quad(x0 - .05, x1 + .05, 1.6, 4.4, .05 + 9 * st, tile())
    zz = 7 * rs + .05
    g.ball(X(231), .02 + 6.45 * st, zz, .052, emit('#5fd0c0', .8, .9), 16)
    g.ball(X(231) - .018, .02 + 6.45 * st - .045, zz + .02, .012, emit('#ffffff', 3, 2.5), 6)
    o = geo.light('AREA', ((x0 + x1) / 2, 1.6, 4.0), 46, '#ffe2b0', 1.6, (0, 0, 0), size_y=2.4)
    o.visible_glossy = False
    # ---- in front of the gate, on brass: PRIVATE. A. CRANE. 41 STEPS.
    at(sign_png(('PRIVATE.       . CRANE.', '41 STEPS.'), bg='#24539e', fg='#fff8e4', w=640, h=150, font=FED, edge='#e6b050', rule=None, k=1.0), 166, 262, 116, 137, d=-.06, name='private sharp solid')
    at(sign_png(('A',), fg='#1a4080', w=60, h=74, font=FED, edge=None, clear=True, k=1.12), 210.2, 219.2, 117.6, 127.4, d=-.066, name='shadow of an A sharp noink')
    at(days_png(), 261, 287, 137.5, 166, d=-.08, name='days sharp solid')
    # ---- the tube, so polished that one is in it, long and thin
    br, x = brass(), X(128)
    pol = flat('#e8b45a', .10, .8, .92)
    g.lathe([(.20, Z(208, -.35)), (.20, Z(96, -.35))], x, -.35, 0, pol, 30)
    for y in (206, 178, 150, 122, 97):
        g.lathe([(.20, -.05), (.245, -.045), (.245, .045), (.20, .05)], x, -.35, Z(y, -.35), br, 26)
    g.lathe([(.20, 0), (.30, .10), (.31, .15), (.24, .16), (.18, .08)], x, -.35, Z(95, -.35), br, 26)
    g.lathe([(.30, 0), (.30, .06), (.20, .10)], x, -.35, 0, br, 26)
    g.box(x - .11, x + .11, -.57, -.54, Z(166, -.55), Z(156, -.55), oak())
    g.box(x - .25, x + .25, -.35, -.02, Z(110, -.2), Z(108, -.2), br)
    g.build()
    gate(K)


def gate(K):
    """the private stair is shut until the hatch above has been cleared; then one wing stands open"""
    for nm, kw in (('gate_shut', dict(unless='sx_hatch')), ('gate_ajar', dict(requires='sx_hatch'))):
        with grab() as o:
            g, m, au = G('gate'), flat('#2a55a4', .35, .5, .2), gold()
            for s in (-1, 1):
                x0, W = X(214 + s * 27.6), X(214) - X(187)
                if nm == 'gate_shut':
                    f = lambda t: (x0 - s * W * t, -.05)
                else:
                    ca, sa = math.cos(1.28), math.sin(1.28)              # folded towards us, seen nearly from the edge
                    f = lambda t: (x0 - s * W * t * ca, -.05 - W * t * sa * .45)
                bars, zt = 5, lambda t: Z(156) + .30 * math.sin(math.pi / 2 * t)
                for i in range(bars + 1):
                    t = i / bars
                    x, y = f(t)
                    g.rod((x, y, .06), (x, y, zt(t)), .016 if 0 < i < bars else .028, m, 6)
                    g.lathe([(.03, 0), (.045, .03), (0, .12)], x, y, zt(t), au, 8)
                for z in (.12, 1.02, 1.12):
                    g.rod((*f(0), z), (*f(1), z), .024, m, 6)
                for i in range(bars):                                    # a little wave in each field
                    a, b = f((i + .5) / bars), .11
                    g.tube([(a[0] + .055 * math.sin(k * math.pi / 5), a[1], 1.07 + .045 * math.cos(k * math.pi / 5)) for k in range(11)], .010, au, 5, False)
            if nm == 'gate_shut':
                g.box(X(214) - .10, X(214) + .10, -.12, -.06, .92, 1.22, au)
                g.lathe([(.022, -.01), (0, -.012)], X(214), -.12, 1.10, flat('#3a2a18'), 8, 'y')
            g.build()
        K.sprite(nm, 'still', 214, 214, o, **kw)


def front_wall(K):
    g, br, ok, dk = G('front wall things'), brass(), oak(), oak(OAKD)
    # ---- seven pairs of white gloves behind glass
    x0, x1, z0, z1 = X(301), X(363), Z(121.5), Z(101)
    g.box(x0 - .07, x1 + .07, -.16, 0, z0 - .07, z1 + .07, ok)
    g.box(x0 - .10, x1 + .10, -.20, 0, z1 + .07, z1 + .12, dk)
    g.box(x0 + .02, x1 - .02, -.175, -.16, z1 + .012, z1 + .04, gold())
    put(gloves_png(), (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0, y=-.17, glow=.16, name='gloves sharp')
    # ---- the shelf over the bench: a pyramid of polish, the last one open
    zs = Z(153.5, -.12)
    g.box(X(304), X(344), -.30, 0, zs - .05, zs, ok)
    for u in (309, 339):
        g.tube([(X(u), -.24, zs - .05), (X(u), -.04, zs - .28)], .018, br, 6)
    for r_ in range(4):
        for i in range(4 - r_):
            x, z, h = X(324) + (i - (3 - r_) / 2) * .30, zs + r_ * .17, .155
            top = r_ == 3
            g.lathe([(.135, 0), (.135, h), (.12, h + .004), (0, h + .004 if not top else h - .06)], x, -.16, z, flat('#c23a2e' if (i + r_) % 2 else '#1f5aa8', .25, .5), 18)
            g.lathe([(.1365, .035), (.1365, .115)], x, -.16, z, flat('#f7d98a', .3), 18)
            g.lathe([(.138, h - .02), (.138, h + .004)], x, -.16, z, br, 18)
            if top:
                g.lathe([(.115, h - .05), (0, h - .045)], x, -.16, z, flat('#5e3a20', .3), 14)
    g.lathe([(.135, 0), (.135, .025), (0, .03)], X(338), -.17, zs, br, 16)
    # ---- bench A: DRY.
    bench(g, 298, 356, ok, br)
    # ---- the mirror
    a, b, z0, z1 = X(376), X(409), Z(161), Z(118.5)
    for q, m, o in ((.13, dk, .05), (.10, ok, .08), (.02, gold(), .10)):
        g.box(a - q, b + q, -o, 0, z0 - q, z1 + q, m)
    put(looking_png(), (a + b) / 2, (z0 + z1) / 2, b - a, z1 - z0, y=-.11, glow=.04, name='mirror flat')
    # ---- brushes by size: seven, the smallest a toothbrush
    bx, W = X(423), .62
    g.box(bx - W / 2, bx + W / 2, -.34, -.04, 0, .06, dk)
    g.box(bx - W / 2, bx + W / 2, -.12, -.04, .06, 2.02, flat('#dbe6f0', .4))
    g.box(bx - W / 2 - .03, bx + W / 2 + .03, -.20, -.03, 1.98, 2.05, dk)
    for i in range(7):
        x, le, w = bx - W / 2 + .055 + i * .083, 1.42 - i * .165, .070 - i * .006
        zt = 1.86
        g.rod((x, -.18, zt), (x, -.18, zt - le), .013 if i < 6 else .009, flat('#e8c48a' if i < 6 else '#d8453a', .4), 6)
        g.box(x - w * .55, x + w * .55, -.22, -.14, zt - le - .13 + i * .010, zt - le, flat(('#7a4a26', '#f3e4bc')[i % 2], .8))
        g.lathe([(.018, 0), (.018, -.05)], x, -.18, zt + .02, br, 6)
    g.lathe([(.15, 0), (.19, .30), (.175, .30), (.14, .04)], bx, -.36, .05, flat('#2f66b8', .25), 20)
    g.tube([(bx + .185 * math.cos(t), -.36, .34 - .10 * math.sin(t) * 0 - .16 * math.sin(t)) for t in (math.pi * k / 10 for k in range(11))], .010, br, 5)
    g.build()
    at(sign_png(('YOU LOOK FINE.', 'MIND THE FLOOR.'), bg='#fffaec', fg='#1c1a22', w=360, h=120, font=HAND, edge='#b89a6a', rule=None, k=.92), 372, 413, 104, 117.5, d=-.10, rot=.02, name='fine sharp solid')
    at(parcel.label_png(('DRY.',), 150, 84, hole=False), 318, 336, 176, 186.5, d=-.40, rot=-.04, name='dry sharp solid')


def bench(g, u0, u1, m, br, d=-.10, k=1):
    """oak slats on brass ends"""
    a, b = X(u0), X(u1)
    for i in range(3):
        g.box(a, b, d - .50 + i * .15, d - .37 + i * .15, .44, .485, m)
    for i in range(3):
        g.box(a, b, d - .045 - .02 * (2 - i), d - .01 - .02 * (2 - i), .60 + i * .15, .72 + i * .15, m)
    for x in (a + .10, b - .10):
        g.tube([(x, d - .52, 0), (x, d - .48, .42), (x, d - .10, .40), (x, d - .02, 1.06)], .028, br, 8)
        g.tube([(x, d - .02, 0), (x, d - .10, .42)], .028, br, 8)
        g.tube([(x, d - .50, .46), (x, d - .52, .70), (x, d - .30, .74), (x, d - .06, .72)], .022, br, 8)


# ================================================================================================= the middle: pipes, bench B, the present
def pipes(K):
    """one has only to put an ear to them"""
    g, br, d = G('pipes'), brass(), -.16
    pol = flat('#e9b85e', .14, .7, .85)
    z = lambda y: Z(y, d)
    for u, t in ((540, 41), (760, 39), (1010, 37)):
        x = X(u)
        g.tube([(x, d, z(-30)), (x, d, z(150))], .062, pol, 12)
        for y in (12, 40, 72, 104, 128):
            g.lathe([(.062, -.03), (.088, -.025), (.088, .025), (.062, .03)], x, d, z(y), br, 14)
        zz = z(152)
        rim = br if t != 41 else flat('#fff0c0', .12, .9, .8)
        g.lathe([(.062, .06), (.075, .0), (.12, -.14), (.21, -.27), (.31, -.335)], x, d, zz, pol, 26)
        g.lathe([(.31, -.335), (.335, -.33), (.33, -.35), (.29, -.35)], x, d, zz, rim, 26)
        g.lathe([(.28, -.33), (0, -.20)], x, d, zz, flat('#7a4a20', .5), 20)
        if t == 39:                                                      # a wad of cotton on a string
            g.tube([(x + .30, d - .05, zz - .33), (x + .36, d - .08, zz - .42), (x + .34, d - .08, zz - .52)], .010, flat('#c23a2e', .8), 5)
            for k in range(6):
                g.ball(x + .34 + .04 * math.cos(k), d - .08 + .02 * math.sin(k * 2), zz - .56 + .035 * math.sin(k), .05, flat('#fffdf4', .95), 8)
        at(sign_png((f'No. {t}',), bg='#fff6e0', fg='#1f3f86', w=150, h=84, font=FED, edge='#1f3f86', k=1.0), u - 11, u + 11, 131, 144.5, d=d - .10, name='number sharp solid')
    g.build()
    with grab() as o:                                                    # somebody listens every night, sitting
        g = G('footstool')
        x, dd = X(541), D(221)
        for s in (-1, 1):
            for e in (-1, 1):
                g.tube([(x + s * .22, dd + e * .12, .30), (x + s * .27, dd + e * .15, 0)], .024, oak(OAKD), 6)
        g.box(x - .28, x + .28, dd - .17, dd + .17, .28, .33, oak())
        g.sheet(lambda a, b: (x + (a - .5) * .54, dd + (b - .5) * .34, .33 + .14 * (max(0., math.sin(math.pi * a)) ** .35 * max(0., math.sin(math.pi * b)) ** .35)), 14, 8, cloth('#2f5fb0', '#f0dcae', .07))
        g.build()
    K.sprite('footstool', 'still', 541, 221, o, unless='ah:day==3')


def bench_b(K, sat=False):
    g, br = G('bench B'), brass()
    bench(g, 948, 998, oak(), br, -.12)
    if sat:                                                              # his feet are on the floor and his hat is on his knees
        geo.person('townd', X(962), -.42, -.02, 'sit', 0, dress=2, glow=.35)
        g.box(X(980), X(993), -.50, -.30, .487, .60, oak('#6a3a20'))
        g.box(X(980), X(993), -.505, -.50, .54, .56, gold())
        g.tube([(X(984), -.40, .60), (X(984), -.40, .65), (X(989), -.40, .65), (X(989), -.40, .60)], .014, br, 5)
    g.build()
    if not sat:
        at(parcel.label_png(('$4.', 'DO NOT', 'SIT YET.'), 220, 180, hole=False), 960, 987, 168, 189, d=-.24, rot=.05, name='price sharp solid')


def present(K):
    s = K.state
    cut = CUT.get(s)
    on = [f for f in FACES if s in ON and f[0] in ON[s]]
    t = parcel.train(K, 430, 1180, 78, 180, 'wrapped' if not cut else 'faces' if cut <= 430 else 'open', cut=cut, faces=on, lamp=615 if s == 'open3' else None)

    def card(path, u, y, w, h, rot=0., lift=.10, name='label sharp solid', **k):
        c = t.at(u, y, lift)
        return put(path, c[0], c[2], w / 28., h / 26.63, y=c[1], rot=rot, name=name, **k)
    end = cut or 1180
    g = G('things on the paper')
    for u, r_ in ((575, -.05), (862, .04), (1128, -.03)):
        if u + 24 < end:
            card(parcel.label_png(), u, 124, 45, 25, r_, .24)
            c = t.at(u - 21, 124, .24)
            g.tube([(c[0], c[1] - .01, c[2]), (c[0] - .10, c[1] + .04, c[2] + .16), (c[0] - .03, c[1] + .08, c[2] + .42)], .013, parcel.twine(), 5)
    if end > 740:                                                        # an ear has been here, often
        c = t.at(703, 141, .03)
        put(ear_png(), c[0], c[2], .62, .74, y=c[1] - .02, name='wear flat noink', glow=0.)
    if end > 1110:
        card(corner_png(), 1090, 129, 33, 35, .0, .16, 'corner sharp')
        card(parcel.label_png(('SORRY',), 210, 110, hole=False), 1094, 142.5, 22, 11, -.08, .19)
    if end > 1175:
        card(stamp_png(), 1161, 157.5, 31, 22, .04, .14, 'stamp sharp noink')
    g.build()
    if end > 640:                                                        # S4: still drawing current
        c = t.at(615, 124, .02)
        with grab() as o:
            put(warm_png(), c[0], c[2], 1.42, 1.18, y=c[1] - .05, glow=0., name='lamp behind paper flat noink').data.materials[0] = shine_(warm_png(), .85)
        K.flicker('lamp1939', (588, 642, 104, 146), o, 'buzz', every=[45, 70])
        K.glow(615, 124, 26, '#ffc070', .08, link='lamp1939')
    elif s == 'open3':
        K.glow(615, 124, 30, '#ffc070', .10)
    ends(K)


def shine_(p, k):
    from rooms.up_lobby import shine
    return shine(p, k)


@art2d.cached
def warm_png(w=200, h=166):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = np.abs(x / w - .5) * 2, np.abs(y / h - .5) * 2
    box = np.clip((.86 - u) / .16, 0, 1) * np.clip((.86 - v) / .18, 0, 1)
    hot = np.exp(-((x / w - .46) / .16) ** 2 - ((y / h - .42) / .20) ** 2)
    im = np.zeros((h, w, 4), np.uint8)
    im[..., :3] = (255, 176, 78)
    im[..., 3] = np.clip(box * (70 + 150 * hot), 0, 255)
    return Image.fromarray(im)


@art2d.cached
def ear_png(w=160, h=190):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.hypot((x - w / 2) / (w * .42), (y - h / 2) / (h * .42))
    a = np.clip((1.05 - r) / .5, 0, 1) * 130 + 60 * np.exp(-((r - .86) / .10) ** 2)
    im = np.zeros((h, w, 4), np.uint8)
    im[..., :3] = np.where((r < .8)[..., None], (246, 214, 160), (150, 98, 48))
    im[..., 3] = np.clip(a, 0, 255) * (r < 1.05)
    return Image.fromarray(im)


def ends(K):
    """the two ends of the bow stir when a train goes by, far away"""
    n, obs = 4, []
    for i in range(n):
        with grab() as o:
            parcel.bow(K, 468, 116, phase=i * 2 * math.pi / n, loops=False)
        obs.append(o)

    def pose(i):
        for j, fr in enumerate(obs):
            for q in fr:
                q.hide_render = j != i
    K.anim('bow_ends' if K.state != 'open3' else 'bow_ends_open', (440, 500, 116, 182), n, 4, pose, runs=2, wait=[22, 48])


def opening(K):
    """what one needs to open a present of 750 units: a plank, somewhere to put the paper, and the string rolled up"""
    if K.state not in OPEN:
        return
    big = K.state != 'open1'
    g, ok, br = G('plank'), oak('#c08a4c', 'y'), brass()
    a, b = X(1062), X(1118)
    n_ = 19
    for i in range(n_):                                                  # boards laid across, a step apart
        y0, w = -.45, (D0_ + .42) / n_
        g.box(a, b, y0 + i * w + .012, y0 + (i + 1) * w - .012, .015, .07, flat(('#dcb478', '#cfa468', '#e4c08a')[i * 2 % 3], .6))
    for x in (a, b):
        g.box(x - .04, x + .04, -.47, D0_ - .02, .03, .11, ok)
    for q in (.0, 1.75, 3.5, 5.0):
        g.box(a - .04, b + .04, q - .06, q + .06, -.05, .02, oak(OAKD))
    for x in (a, b):
        ps = (-.35, 1.6, 3.4, 4.9)
        for d in ps:
            g.lathe([(.045, 0), (.03, .05), (.03, .86), (.05, .90), (.05, .95), (0, 1.0)], x, d, .05, br, 10)
        for d0, d1 in zip(ps, ps[1:]):
            g.tube([(x, d0 + (d1 - d0) * k / 8, .90 - .16 * (1 - (k / 4 - 1) ** 2)) for k in range(9)], .024, cloth('#c02a28', None, .1, .8), 6)
    n, h = (9, .42) if not big else (18, .86)                            # brown paper, folded edge to edge
    r = random.Random(8)
    for i in range(n):
        q, w = r.uniform(-.02, .02), h / n
        g.box(X(1012) + q, X(1050) + q, -.36, -.04, i * w, (i + 1) * w - .006, flat(('#c99456', '#d8a868', '#be8848')[i % 3], .8))
    for u in ((1021, 1041) if big else (1031,)):
        g.box(X(u) - .02, X(u) + .02, -.372, -.34, 0, h + .004, parcel.twine())
        g.box(X(u) - .02, X(u) + .02, -.372, -.03, h, h + .010, parcel.twine())
    x, z, R_ = X(1029), h + .21, .20                                     # the string, all of it
    g.ball(x, -.20, z, R_, flat('#e6d6ae', .9), 20)
    for k in range(13):
        ax, c = k * .75, k * .5
        ring = []
        for t in range(17):
            q = t * math.pi / 8
            v = Vector((math.cos(q), math.sin(q), 0)) * (R_ + .006)
            v.rotate(__import__('mathutils').Euler((ax, c, k * 1.3)))
            ring.append((x + v.x, -.20 + v.y, z + v.z))
        g.tube(ring, .013, parcel.twine(), 5, False)
    g.build()
    at(parcel.label_png(('STRING,', 'LONG.'), 230, 130), 1036, 1054, SY(h, -.4) - 11, SY(h, -.4) - 1, d=-.42, rot=.06, name='string sharp solid')


D0_ = parcel.D0


# ================================================================================================= the east: the clock, the ticket hall, the door
def clock(K):
    g, br, d, u, y = G('clock'), brass(), -.35, 1192, 130
    x, z = X(u), Z(y, d)
    r_ = .47
    g.lathe([(r_ - .06, .16), (r_, .13), (r_, -.10), (r_ + .03, -.13), (r_ - .02, -.15), (r_ - .05, -.12)], x, d, z, flat('#24509c', .22, .5, .2), 36, 'y')
    g.lathe([(r_ + .01, -.118), (r_ + .035, -.135), (r_ - .02, -.158)], x, d, z, br, 36, 'y')
    g.lathe([(r_ - .05, .18), (r_ + .02, .20), (r_ + .02, .14)], x, d, z, br, 36, 'y')
    for a, b in ((.50, .62), (-.62, -.50)):
        g.lathe([(.05, a), (.08, (a + b) / 2), (0, b)] if a > 0 else [(0, a), (.07, (a + b) / 2), (.05, b)], x, d, z, br, 12)
    zz = Z(108, d)
    g.tube([(X(1206), .0, zz), (X(1206), d, zz), (x, d, zz), (x, d, z + .55)], .034, br, 9)
    g.tube([(X(1206), d + .02, zz - .5), (X(1199), d + .02, zz - .10), (x + .08, d + .02, zz - .03)], .020, br, 7)
    g.lathe([(.08, .0), (.10, -.04), (0, -.05)], X(1206), 0, zz, br, 12, 'y')
    g.build()
    put(face_png(), x, z, 2 * (r_ - .035), 2 * (r_ - .035), y=d - .145, glow=.34, name='clock face sharp')
    for nm, le, w, y_ in (('clock_hour', .23, .030, -.160), ('clock_minute', .35, .020, -.172)):       # both stand at twelve; the game turns them
        with grab() as o:
            h = G(nm)
            h.slab([(x - w, z - .07), (x + w, z - .07), (x + w * .8, z + le * .8), (x, z + le), (x - w * .8, z + le * .8)], d + y_, d + y_ + .006, flat('#16264e', .3))
            h.lathe([(.035, 0), (.03, -.006), (0, -.008)], x, d + y_, z, gold(), 14, 'y')
            h.build()
        K.sprite(nm, 'still', u, y, o)


def east(K):
    g, T = pavilion(K, R0, K.W + 60, 60, [(1236, 1304, 146, 206)], 'east wall')
    br, ok, dk, au = brass(), oak(), oak(OAKD), gold()
    for u in (1210, 1345, 1446):
        g.box(X(u - 5), X(u + 5), -.05, 0, Z(168), Z(77), tile('#fbf6ea', .36, .18))
        g.box(X(u - 6.5), X(u + 6.5), -.09, 0, Z(82), Z(75.5), ok)
        g.box(X(u - 6), X(u + 6), -.08, 0, Z(84), Z(83), au)
    # ---- what the hall is
    at(sign_png(('TICKET HALL',), bg='#24539e', fg='#fff8e4', w=560, h=110, font=FED, edge='#e6b050', rule=None, k=1.05), 1226, 1314, 96, 113, d=-.10, name='hall sharp solid')
    # ---- the window: oak, a brass grille, a booth where everything lies at right angles
    a, b, xm = X(1236), X(1304), X(1270)
    zs, zt = Z(177), Z(151)                                              # the counter, the head of the opening
    for p, q in ((a - .10, X(1243)), (X(1297), b + .10)):
        g.box(p, q, -.10, .02, 0, Z(146), ok)
        g.box(p + .04, q - .04, -.13, -.10, .30, Z(150), dk)
    g.box(a - .16, b + .16, -.16, .02, Z(150.5), Z(146), ok)
    g.box(a - .20, b + .20, -.20, .02, Z(146), Z(144.6), dk)
    g.box(X(1243), X(1297), -.10, .02, 0, zs - .06, ok)                  # below: four drawers
    g.box(a - .06, b + .06, -.40, .30, zs - .06, zs, dk)
    g.box(a - .06, b + .06, -.41, -.395, zs - .045, zs - .015, au)
    for i, t in enumerate(('WET', 'DRY', 'VERY DRY', 'MONDAY')):
        x0, z0 = X(1245.5 + 25.3 * (i % 2)), (.72 if i < 2 else .28)
        g.box(x0, x0 + .86, -.13, -.10, z0, z0 + .38, oak('#b87838'))
        g.lathe([(.035, 0), (.05, -.03), (0, -.05)], x0 + .43, -.13, z0 + .09, br, 10, 'y')
        put(sign_png((t,), bg='#fffaec', fg='#1c1a22', w=170, h=62, font=HAND, edge='#b89a6a', rule=None, k=1.1), x0 + .43, z0 + .24, .66, .22, y=-.136, name='drawer sharp solid')
    bk = 1.5
    g.box(X(1230), X(1310), bk, bk + .1, 0, 3.2, roomwall('#d8b878', '#ffdf9c', .85, .8, 2.8))
    g.box(X(1230), X(1310), .3, bk, 0, .9, dk)
    for z in (1.62, 1.98):
        g.box(X(1238), X(1302), bk - .22, bk, z - .03, z, ok)
    cs = ('#d8b060', '#e8dcc0', '#5a88b8', '#c86a4a', '#7a9a6a')
    for j, z in enumerate((1.62, 1.98)):                                 # rolls of tickets, sorted by color
        for i in range(12):
            g.lathe([(.075, 0), (.075, .13), (0, .13)], X(1242) + i * .176, bk - .11, z, flat(cs[(i // 3 + 2 * j) % 5], .7), 12)
    for k in range(9):
        x = X(1244) + k * (X(1296) - X(1244)) / 8
        if k not in (3, 4, 5):
            g.rod((x, -.03, zs + .02), (x, -.03, Z(150.5)), .012, br, 6)
    g.rod((X(1243), -.03, Z(158)), (X(1297), -.03, Z(158)), .015, br, 6)
    g.ring(xm, 0, Z(158) - .02, .30, .325, -.045, -.015, br, 24, 0., math.pi)
    y_ = -.22                                                            # on the counter: tickets, squared with a ruler; a pen on its chain; the scissors
    for i in range(3):
        g.box(X(1246.5 + i * 5.4), X(1251 + i * 5.4), y_ - .09, y_ + .09, zs, zs + .16, flat(('#f0dca8', '#f6ecd4', '#a8c4dc')[i], .8))
        g.box(X(1246.5 + i * 5.4) - .002, X(1251 + i * 5.4) + .002, y_ - .092, y_ + .092, zs + .06, zs + .09, flat('#c23a2e', .7))
    g.box(X(1264), X(1267), y_ - .05, y_ + .05, zs, zs + .10, br)
    g.rod((X(1265.4), y_, zs + .08), (X(1268.6), y_ - .02, zs + .34), .014, flat('#1d2f5c', .3), 6)
    g.tube([(X(1268), y_, zs + .24), (X(1271.5), y_, zs + .10), (X(1274), y_, zs + .02)], .007, br, 4)
    cx = X(1285)
    g.sheet(lambda p, q: (cx + (p - .5) * .72, y_ + (q - .5) * .32, zs + .13 * max(0., math.sin(math.pi * p)) ** .3 * max(0., math.sin(math.pi * q)) ** .4), 14, 8, cloth('#7a2a5a', None, .1, .8))
    sc = au
    for s in (-1, 1):
        g.ring(cx - .15, 0, zs + .20 + s * .055, .035, .055, y_ - .15, y_ - .13, sc, 14)
        g.poly([(cx - .10, y_ - .145, zs + .20 + s * .03), (cx - .08, y_ - .145, zs + .20 - s * .0), (cx + .28, y_ - .145, zs + .20 - s * .055)][::s], flat('#dfe6ea', .2, .7, .7))
    o = geo.light('AREA', (xm, .75, 2.75), 42, '#ffdca0', 1.8, (0, 0, 0), size_y=.6)
    o.visible_glossy = False
    # ---- under a glass dome: one brown leaf
    x, z = X(1327), Z(149, -.14)
    g.box(X(1317), X(1337), -.28, 0, z - .05, z, ok)
    g.lathe([(.23, 0), (.23, .035), (.20, .05), (0, .05)], x, -.14, z, dk, 20)
    g.poly([(x - .02, -.15, z + .07), (x + .10, -.15, z + .15), (x + .13, -.15, z + .28), (x + .05, -.15, z + .42), (x - .02, -.15, z + .55), (x - .09, -.15, z + .40), (x - .14, -.15, z + .30), (x - .10, -.15, z + .16)], flat('#b06a2a', .6))
    g.rod((x - .02, -.158, z + .05), (x - .02, -.158, z + .50), .010, flat('#6a3a18'), 5)
    g.lathe([(.05, .70), (.03, .735), (.045, .76), (0, .79)], x, -.14, z, br, 10)
    dome = [(.19, .05), (.19, .48), (.17, .58), (.11, .67), (.03, .71)]
    g.lathe(dome, x, -.14, z, parcel.glint(), 22)
    # ---- turnstiles and the paper band
    for u in (1213, 1327):
        x, dd = X(u), -.42
        g.box(x - .16, x + .16, dd - .22, dd + .22, 0, .92, flat('#24509c', .3, .5))
        g.box(x - .20, x + .20, dd - .26, dd + .26, .92, 1.0, ok)
        g.box(x - .17, x + .17, dd - .235, dd - .22, .60, .64, au)
        g.lathe([(.09, 0), (.07, -.05), (0, -.07)], x, dd - .22, .78, br, 14, 'y')
        for k in range(3):
            t = k * 2.094 + .52
            g.rod((x, dd - .27, .78), (x + .36 * math.cos(t), dd - .30, .78 + .30 * math.sin(t)), .022, br, 7)
    g.sheet(lambda p, q: (X(1213) + (X(1327) - X(1213)) * p, -.74, Z(175.4, -.74) - (1 - q) * .42), 24, 2, flat('#fff9ea', .7))
    # ---- CORRECT CHANGE: empty, with thanks
    g.box(X(1205.6), X(1221), -.14, 0, Z(157), Z(143.5), au)
    g.box(X(1209), X(1217.6), -.145, -.14, Z(146.0), Z(145.0), flat('#3a2a18'))
    # ---- the one tile
    x0, x1, z0, z1 = X(1350.2), X(1357.2), Z(160.4), Z(156)
    g.build()
    at(sign_png(('CORRECT', 'CHANGE'), fg='#3a2412', w=150, h=84, font=CAPS, edge=None, clear=True, k=1.05), 1206.5, 1220, 146.4, 156.2, d=-.15, name='change sharp noink')
    at(parcel.label_png(('NONE', 'NEEDED.'), 150, 90, hole=False, seed=1), 1207, 1219, 158.5, 166, d=-.05, rot=.05, name='thanks sharp solid')
    at(sign_png(('KETTLE STREET',), bg='#24539e', fg='#fff8e4', w=680, h=120, font=FED, edge='#e6b050', rule=None, k=1.08), 1234, 1306, 129.5, 142.5, d=-.12, glow=.18, name='plate sharp solid')
    at(sign_png(('FOUND 1971.',), bg='#e6b050', fg='#3a2412', w=200, h=52, font=CAPS, edge=None, k=1.1), 1318, 1336, 151.6, 156.6, d=-.29, name='leaf sharp noink')
    at(sign_png(('TO BE OPENED BY THE MAYOR',), fg='#b02a24', w=1100, h=104, font=CAPS, edge=None, clear=True, k=1.12), 1220, 1320, 175.8, 186.0, d=-.775, glow=.2, name='mayor sharp noink')


def odd_tile(K):
    """S10: one tile in four thousand"""
    g = G('odd tile')
    x, z = X(1344.5), Z(156.4)
    g.box(x - .165, x + .165, -.062, -.052, z - .085, z + .085, flat('#dcc79a', .5))
    g.box(x - .165, x + .165, -.066, -.062, z - .085, z - .07, flat('#fff8e4', .3))
    g.build()
    at(years_png(), 1339.6, 1349.4, 131, 153.4, d=-.056, name='years sharp noink')
    at(sign_png(('x',), fg='#5a5464', w=60, h=60, font=HAND, edge=None, clear=True, k=1.2), 1347.6, 1351, 154.4, 158.4, d=-.056, name='cross sharp noink')


def door(K):
    """white iron, and a kick plate in which one meets one's own shoes"""
    g, br, ok, au = G('iron door'), brass(), oak(), gold()
    W_ = flat('#fbf4e2', .25, .5)
    a, b, zt = X(1375), X(1417), Z(146)
    g.box(a - .22, b + .22, -.08, 0, 0, zt + .22, cob())
    g.box(a - .10, b + .10, -.12, 0, 0, zt + .10, ok)
    g.box(a, b, -.15, -.02, .02, zt, W_)
    for z0, z1 in ((.98, 1.60), (1.70, zt - .12)):
        g.box(a + .14, b - .14, -.175, -.15, z0, z1, flat('#efe4c8', .3))
        g.box(a + .20, b - .20, -.19, -.175, z0 + .06, z1 - .06, W_)
    q = .1
    while q < b - a - .05:
        for z in (.90, 1.65, zt - .06):
            g.lathe([(.024, 0), (.018, -.016), (0, -.022)], a + q, -.15, z, W_, 8, 'y')
        q += .20
    g.box(a + .06, b - .06, -.165, -.15, Z(210), Z(187), flat('#dfe6ea', .06, .9, .95))
    g.box(a + .05, b - .05, -.170, -.165, Z(187.4), Z(186.6), au)
    g.lathe([(.07, 0), (.07, -.02), (.03, -.04), (.03, -.10), (.075, -.13), (.06, -.18), (0, -.20)], b - .17, -.15, 1.05, br, 18, 'y')
    g.lathe([(.18, 0), (.18, -.03), (.15, -.04)], (a + b) / 2, -.19, 1.98 - .02, br, 22, 'y')
    g.lathe([(.15, -.035), (0, -.036)], (a + b) / 2, -.19, 1.96, flat('#9fc4d4', .08, .8), 20, 'y')
    g.build()
    at(sign_png(('THANK YOU FOR', 'NOT TOUCHING', 'ANYTHING.'), bg='#fff8e6', fg='#1f3f86', w=620, h=220, font=FED, edge='#1f3f86', k=1.08), 1358, 1435, 94, 121.5, d=-.10, name='thanks sharp solid')
    # a small globe over the door
    at(sign_png(('4',), bg='#24539e', fg='#fff8e4', w=100, h=100, font=FED, edge='#e6b050', rule=None, k=1.1), 1389, 1403, 124.5, 138, d=-.10, name='four sharp solid')
    at(shoes_png(), 1386, 1406, 191, 209, d=-.18, name='shoes sharp', glow=.05)


@art2d.cached
def shoes_png(w=200, h=180):
    """the shoes of whoever stands there, blurred: canvas, red, not wiped"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for x, s in ((62, -1), (138, 1)):
        d.rounded_rectangle((x - 17, 12, x + 17, 116), 8, fill=(62, 88, 140, 130))
        d.ellipse((x - 26 + s * 6, 96, x + 26 + s * 6, 158), fill=(196, 58, 48, 170))
        d.rounded_rectangle((x - 28 + s * 6, 136, x + 28 + s * 6, 162), 10, fill=(250, 246, 234, 190))
    return im.filter(ImageFilter.GaussianBlur(4))


def ticket_flowers(K):
    """paper flowers in the ticket window, since the evening the station was opened"""
    with grab() as o:
        g, r = G('paper flowers'), random.Random(6)
        x, d, zs = X(1259), -.30, Z(177)
        g.lathe([(.06, 0), (.09, .10), (.06, .20), (.075, .23)], x, d, zs, flat('#2f66b8', .2), 14)
        for i in range(9):
            a, c = r.uniform(-.9, .9), ('#e85a7a', '#f6c23c', '#fff6e4', '#e87a3a', '#7ab0e0')[i % 5]
            p = (x + .24 * math.sin(a), d + r.uniform(-.06, .06), zs + .38 + .16 * math.cos(a) + r.uniform(-.06, .06))
            g.tube([(x, d, zs + .2), ((x + p[0]) / 2, d, zs + .30), p], .009, flat('#4a8a4a'), 4)
            for k in range(6):
                t = k * 1.047
                g.ball(p[0] + .045 * math.cos(t), p[1] - .02, p[2] + .045 * math.sin(t), .036, flat(c, .8), 7, ry=.02)
            g.ball(p[0], p[1] - .045, p[2], .024, flat('#f0a830', .7), 6)
        g.build()
    K.sprite('paper_flowers', 'still', 1259, 177, o, requires='sx_kettle_open')


def stain(K):
    if K.state == 'one_stain':
        geo.floor_card(stain_png(), X(780), D(300), X(42), D(293) - D(307), z=.009, name='stain noink flat')


# ================================================================================================= in front
def front(K):
    d = D(396)
    au, dk = flat('#c89038', .35, .5, .4), flat('#7a4a22', .6)
    with grab() as o:                                                    # a velvet rope that keeps nobody from anything
        g = G('fg rope')
        for u in (252, 328):
            g.lathe([(.34, 0), (.35, .05), (.08, .14), (.05, .2), (.05, 1.4), (.11, 1.45), (.11, 1.58), (.06, 1.63), (.12, 1.76), (0, 1.88)], X(u), d, 0, au, 24)
        w = X(328) - X(252)
        g.tube([(X(252) + w * k / 16, d - .05, 1.50 - .58 * (1 - (k / 8 - 1) ** 2)) for k in range(17)], .085, flat('#2a4c94', .8), 10)
        g.build()
    K.front('rope', [(290, 396)], o, parallax=1.2, soft=.4)
    with grab() as o:                                                    # the cleaning cart: bottles by size, and the feather duster
        g = G('fg cart')
        x0, x1 = X(1000), X(1058)
        for z in (.34, 1.10):
            g.box(x0, x1, d, d + .7, z, z + .06, flat('#a9682f', .4))
            g.box(x0 - .02, x1 + .02, d - .02, d, z + .02, z + .16, au)
        for x in (x0 + .05, x1 - .05):
            g.rod((x, d + .02, .18), (x, d + .02, 1.62), .035, au, 8)
            g.lathe([(.13, -.03), (.13, .03), (0, .03)], x, d + .05, .14, flat('#2a2a34'), 16, 'y')
        for i, (c, h) in enumerate((('#2f86a6', .52), ('#e2a63c', .46), ('#c24a3a', .40), ('#7aa86a', .34), ('#f3e6c4', .28))):
            x = x0 + .24 + i * .25
            g.lathe([(.10, 0), (.10, h * .62), (.035, h * .80), (.035, h), (.05, h), (.05, h + .06), (0, h + .06)], x, d + .25, 1.16, flat(c, .2, .5), 16)
        x = x1 - .30
        g.lathe([(.17, 0), (.21, .36), (.19, .36), (0, .03)], x, d + .28, 1.16, flat('#2f5fb0', .3), 18)
        g.rod((x, d + .28, 1.3), (x + .16, d + .2, 2.0), .024, dk, 6)
        r = random.Random(5)
        for i in range(26):
            a, l_ = r.uniform(-1.1, 1.1), r.uniform(.22, .40)
            p = (x + .16, d + .2, 2.0)
            g.tube([p, (p[0] + l_ * .5 * math.sin(a) + .04, p[1], p[2] + l_ * .6), (p[0] + l_ * math.sin(a) + .06, p[1], p[2] + l_ * .85 * math.cos(a * .8))], [.03, .045, .012], flat(('#8a5a34', '#b87a44', '#e6cfa0')[i % 3], .9), 5)
        for i in range(3):                                               # cloths, folded
            g.box(x0 + .25, x0 + .85, d + .1, d + .5, .40 + i * .09, .485 + i * .09, flat(('#fff6e4', '#dfe8f2')[i % 2], .8))
        g.build()
    K.front('cart', [(1029, 396)], o, parallax=1.2, soft=.3)


def build(K):
    with own(K, 1):
        floor(K)
        far_wall(K)
        vault(K)
        beds(K)
    with own(K, 2):
        west(K)
    with own(K, 3):
        front_wall(K)
    with own(K, 4):
        present(K)
        pipes(K)
        bench_b(K, K.state in OPEN)
        opening(K)
    with own(K, 5):
        clock(K)
        east(K)
        odd_tile(K)
        door(K)
        ticket_flowers(K)
    with own(K, 6):
        lamps(K)
        stain(K)
        front(K)
