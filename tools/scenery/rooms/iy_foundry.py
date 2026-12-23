"""iy_foundry - Foundry Floor. THE MOUTH.

Picture: a furnace as wide as a house fills the middle of the hall. She is called LITTLE IDA, somebody has welded teeth to her mouth (one of them is gold), and
everything else is cut out of the dark by her light. Left the old brick bay with two arches into a second, darker casting hall; right the
foreman's cabin on its legs, then Bay 2: one clean wall of ribbed steel (Kiki's, later) and the back gate to the Neon Mile.
Light: the fire, low and orange, from the middle to both sides. Against it cold dusk: through the high windows, the west door, the fan.

Stories on the walls
* The thermocouple dial, as big as a cartwheel, does not know degrees. It is lettered HER MOOD: SWEET, CROSS, HUNGRY, RUN.
* The slate beside her is headed WEATHER: MON HOT, TUE HOT, WED HOT, THU HOT. Under it the night shift dries its socks and fries two eggs on a shovel.
* A ginger cat sleeps in an upturned helmet on the pattern rack, under the poster SHE BITES.
* Hardly a brass tally left on the board of the night shift, and Greyline has nailed HOURS SUSPENDED across it.
* Otto's cabin: KNOCK. WAIT. LEAVE. Behind the glass the red payroll book, a safe and one geranium he waters with an oil can. Hank wants his plates back.
* Chalk on the floor where the boss likes to fight: OTTO 3, NEW GUY 0.

* Bay 2: LOCAL 9 BUILT THIS comes back through a coat of company grey. The roller and the bucket were left where the man gave up. WET PAINT, says the
  company; IT SHOWS, says somebody else.

The wall x 1175 to 1355, y 50 to 198 carries nothing but that until Kiki has painted IRON HEARTS on it (quest paint1, state mural_paint1, kit/murals.py)."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from kit import art2d
from kit import life
from kit import murals as mu
from kit import street as st
from kit import works as wk
from kit.arch import *
from scn import geo, rig
from scn.all import *
from scn.shade import Sh
from scn.skypaint import fractal

PREVIEW = ['nico', 'yard_heavy', 'otto', 'yard_brawler', 'kiki']
STATES = dict(
    booth_free=dict(region=(906, 1006, 92, 176), requires='boss_otto'),             # the payroll book is gone, the safe stands open, GATE shows green
    gate_open=dict(region=(1391, 1452, 92, 316), requires='boss_otto'),             # the shutter is up: wet street, pink light
    night_shift=dict(region=(100, 131, 170, 196), requires='boss_otto', entry=True),        # nobody's hours are suspended any more: all the tags of the night shift can be seen
    kiki_kit=dict(region=(1354, 1383, 176, 226), requires='quest:paint1=step1'),    # Hank's orange, rollers, a radio
    mural_paint1=dict(region=(1167, 1354, 42, 238), requires='quest:paint1=done'),  # IRON HEARTS
)
LAYERS = []                                                                         # one hall, no sky
LOOK = dict(exposure=1.16, white=5.8, sat=1.12, contrast=1.09, lift='#0a0c1a', gain='#fdf6ee', shadow_tint='#28407a', light_tint='#ffb068', tint=.13, bloom=.55, bloom_at=1.15,
            ink='#0e0d18', haze=.62, haze_color='#4a3a4c', haze_from=1.4, haze_to=13.)
META = dict(rim=dict(color='#ff9a50', dir=[-.2, .6], strength=.52), cast_shadow=dict(dir=[.10, .24], alpha=.14), ambient='#d8dcf0',
            grade=dict(lift='#0a0c18', gain='#ffeeda', saturation=1.0, contrast=1.04, vignette=.24), clouds=None)
LIGHTMAP = dict(level=.88, floor=.60, tint=(1.03, .99, .99))
MURAL = (1175, 1355)
FIRE = '#ff8a3c'
COLD = '#a4c2ec'
MARK = 'PermanentMarker-Regular.ttf'
SLAB = 'AlfaSlabOne-Regular.ttf'


def light(K):
    """cold dusk from everywhere, weak; then the fire, which is the lamp of this room"""
    wk.hall_light(K, '#6480b8', '#56628a', '#4a3e4c', 1.0, '#a8c0f0', 1.2, (.45, .9, -1.2))
    geo.light('AREA', (X(720), -1.2, 2.2), 1350, FIRE, 3.6, (math.radians(-66), 0, 0), 2.2)      # what falls out of the mouth onto the floor
    for sd in (-1, 1):                                                                           # and what it does to both sides of the hall
        geo.light('POINT', (X(720 + sd * 70), -3.4, 2.1), 520, '#ff8440', .7)
    geo.light('AREA', (X(1262), -4.2, 5.6), 330, '#ffe6cc', 6., (math.radians(48), 0, 0), 1.6)   # Bay 2 has honest working light
    geo.light('AREA', (X(180), -4.0, 6.2), 230, '#b4ccf6', 9., (math.radians(46), 0, 0), 1.6)


# ================================================================================================= pictures
F = art2d.font


@art2d.cached
def bites(w=240, h=300, v=1):
    """safety poster: a ladle with teeth"""
    im = Image.new('RGBA', (w, h), '#e8b838')
    d = ImageDraw.Draw(im)
    d.rectangle((8, 8, w - 9, h - 9), outline='#2a2028', width=5)
    d.polygon([(52, 74), (188, 74), (166, 176), (74, 176)], fill='#2f2a38')
    d.ellipse((46, 58, 194, 92), fill='#ff7a28', outline='#2a2028', width=5)
    d.arc((60, 20, 180, 130), 180, 360, fill='#2a2028', width=7)
    d.ellipse((82, 96, 108, 122), fill='#f6efe0')
    d.ellipse((132, 96, 158, 122), fill='#f6efe0')
    d.ellipse((94, 104, 105, 116), fill='#1c1a22')
    d.ellipse((144, 104, 155, 116), fill='#1c1a22')
    d.polygon([(78, 132), (162, 132), (152, 164), (88, 164)], fill='#b8302a')
    for i in range(5):
        x = 81 + i * 16.4
        d.polygon([(x, 132), (x + 14, 132), (x + 7, 146)], fill='#f6efe0')
        d.polygon([(x + 5, 164), (x + 15, 164), (x + 10, 151)], fill='#f6efe0')
    d.text((w / 2, 208), 'SHE BITES', font=art2d.fit(d, 'SHE BITES', SLAB, 210, 60), fill='#b8302a', anchor='mm')
    d.text((w / 2, 256), 'STAND BACK', font=art2d.fit(d, 'STAND BACK', 'BebasNeue-Regular.ttf', 200, 56), fill='#2a2028', anchor='mm')
    return im


@art2d.cached
def weather(w=400, h=300, v=2):
    """the slate next to a furnace"""
    im = Image.new('RGBA', (w, h), '#26302f')
    d, r = ImageDraw.Draw(im), random.Random(4)
    for _ in range(26):
        x, y = r.randrange(w), r.randrange(h)
        d.line((x, y, x + r.randrange(30, 120), y + r.randrange(-8, 8)), fill='#2d3837', width=r.randrange(4, 14))
    d.text((w / 2, 34), 'WEATHER', font=F(MARK, 52), fill='#f2e6c4', anchor='mm')
    d.line((60, 64, 338, 60), fill='#f2e6c4', width=5)
    for i, (a, b) in enumerate((('MON', 'HOT'), ('TUE', 'HOT'), ('WED', 'HOT'), ('THU', 'HOT'))):
        d.text((56, 98 + i * 53), a, font=F(MARK, 46), fill='#dfe6e2', anchor='lm')
        d.text((214 + r.randrange(-6, 7), 98 + i * 53), b, font=F(MARK, 50), fill='#ffb27a', anchor='lm')
    return im


@art2d.cached
def paper(rows, w=260, h=180, bg='#f0ede4', fg='#3a4458', head=True, v=1):
    """typed notice: rows = ((words, font, size, y), ..)"""
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    if head:
        d.rectangle((0, 0, w, 26), fill='#5a6680')
        d.text((14, 13), 'greyline', font=F('BarlowCondensed-Bold.ttf', 24), fill='#f4f2ea', anchor='lm')
    for t, f, s, y in rows:
        d.text((w / 2, y), t, font=art2d.fit(d, t, f, w - 22, s), fill=fg, anchor='mm')
    return im


@art2d.cached
def score(w=460, h=250, v=1):
    """chalk on the floor: the ring, and who has won in it so far"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d, r = ImageDraw.Draw(im), random.Random(8)
    for k in range(3):
        d.arc((12 + k * 3, 8 + k * 2, w - 14 + k, h - 10 - k), 6 + k * 40, 342 + k * 6, fill=(232, 226, 236, 150), width=5)
    d.text((w / 2, 84), 'OTTO 3', font=F(MARK, 78), fill=(240, 234, 240, 225), anchor='mm')
    d.text((w / 2, 164), 'NEW GUY 0', font=F(MARK, 60), fill=(240, 234, 240, 215), anchor='mm')
    px = im.load()
    for _ in range(26000):                                                          # boots have been over it
        x, y = r.randrange(w), r.randrange(h)
        if px[x, y][3]:
            px[x, y] = px[x, y][:3] + (r.randrange(20, 120),)
    return im


@art2d.cached
def dusk(w=300, h=420, v=2):
    """what the west door shows: the rails to the Spur, the last line of light, a signal"""
    im = Image.new('RGB', (w, h))
    d = ImageDraw.Draw(im)
    top, mid, low = (52, 78, 128), (128, 112, 142), (236, 146, 96)
    for y in range(h):
        t = y / h
        a, b, q = (top, mid, t / .55) if t < .55 else (mid, low, min(1, (t - .55) / .25))
        d.line((0, y, w, y), fill=tuple(int(a[i] + (b[i] - a[i]) * q) for i in range(3)))
    for x, y, q in ((20, 150, 14), (64, 196, 10), (196, 120, 16), (250, 210, 9)):
        d.rectangle((x, y, x + q, h), fill='#2e3a5c')
        im2 = Image.new('L', (w, h), 0)
        e = ImageDraw.Draw(im2)
        for k in range(16):
            e.ellipse((x - 10 + k * 7, y - 14 - k * 5, x + 22 + k * 11, y + 6 - k * 4), fill=110 - k * 5)
        im.paste(Image.new('RGB', (w, h), '#5a628a'), (0, 0), im2.filter(ImageFilter.GaussianBlur(5)))
    d = ImageDraw.Draw(im)
    d.polygon([(0, 330), (0, 290), (60, 262), (120, 290), (120, 270), (176, 270), (176, 300), (w, 286), (w, h), (0, h)], fill='#26304e')
    for x, y in ((34, 300), (84, 306), (140, 288), (158, 288), (236, 310)):
        d.rectangle((x, y, x + 9, y + 11), fill='#ffc468')
    d.rectangle((0, 352, w, h), fill='#20283e')
    return im


@art2d.cached
def mile(w=300, h=460, v=4):
    """what the back gate shows: the first lamps of the Neon Mile, in the wet"""
    im = Image.new('RGB', (w, h), '#1c1236')
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / h
        d.line((0, y, w, y), fill=(int(34 + 70 * t), int(20 + 18 * t), int(64 + 50 * t)))
    for x0, x1, y, c in ((0, 86, 40, '#261a44'), (86, 170, 110, '#30204e'), (170, 238, 20, '#221640'), (238, 300, 84, '#2c1c48')):
        d.rectangle((x0, y, x1, h), fill=c)
        for k in range(40):
            a, b = x0 + 10 + (k % 5) * 17, y + 16 + (k // 5) * 30
            if a + 8 < x1 and b < 222 and (k * 7 + x0) % 5 < 2:
                d.rectangle((a, b, a + 8, b + 13), fill=('#ffb868', '#6ad0e0', '#d86aa8')[(k + x0) % 3])
    glow = Image.new('RGB', (w, h), 0)
    e = ImageDraw.Draw(glow)
    e.rounded_rectangle((38, 262, 102, 312), 8, outline='#ff4aa8', width=7)
    e.text((70, 287), 'BAR', font=F('Righteous-Regular.ttf', 30), fill='#ffd0ea', anchor='mm')
    e.rounded_rectangle((114, 296, 188, 342), 10, outline='#3adcf0', width=7)
    e.text((151, 319), 'EATS', font=F('Righteous-Regular.ttf', 30), fill='#fff0b0', anchor='mm')
    e.ellipse((246, 180, 292, 226), outline='#ffd040', width=9)
    from PIL import ImageChops
    im = ImageChops.add(im, glow.filter(ImageFilter.GaussianBlur(12)))
    im = ImageChops.add(im, glow)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 366, w, h), fill='#1c1430')
    for x, c in ((71, (150, 40, 100)), (148, (40, 120, 140)), (269, (140, 110, 40))):
        for k in range(12):
            q = 26 - k * 1.6
            d.line((x - q, 372 + k * 7, x + q, 372 + k * 7), fill=tuple(int(v * (1 - k / 13)) for v in c), width=3)
    return im


@art2d.cached
def mood(label, value, red, words, face, needle, v=4):
    """a dial that knows four words"""
    n = 520
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    d, c = ImageDraw.Draw(im), n / 2
    d.ellipse((6, 6, n - 7, n - 7), fill='#efe6cc')
    P = lambda a, q: (c + q * math.sin(a), c - q * math.cos(a))
    A = lambda t: math.radians(-135 + 270 * t)
    d.arc((34, 34, n - 35, n - 35), -90 + math.degrees(A(red)), 45, fill='#c8302e', width=34)
    for k in range(21):
        a, big = A(k / 20), k % 5 == 0
        d.line((*P(a, 178 if big else 196), *P(a, 224)), fill='#1c1a22', width=13 if big else 6)
    for t, x, y, col in (('SWEET', 146, 292, '#1e5a44'), ('CROSS', 164, 172, '#1c1a22'), ('HUNGRY', 358, 172, '#8a3208'), ('RUN', 374, 292, '#c8302e')):
        d.text((x, y), t, font=art2d.fit(d, t, 'BarlowCondensed-Bold.ttf', 116, 72), fill=col, anchor='mm')
    d.text((c, 402), 'LITTLE IDA', font=F('BarlowCondensed-Bold.ttf', 44), fill='#1c1a22', anchor='mm')
    d.ellipse((c - 24, c - 24, c + 24, c + 24), fill='#1c1a22')
    return im


def lamp(g, x, y, z, c, r=.05, e=9, cam=3.2):
    g.lathe([(r * 1.5, 0), (r * 1.5, -.03), (r, -.035)], x, y, z, iron(), 12, 'y')
    g.ball(x, y - .04, z, r, emit(c, e, cam), 10)


# ================================================================================================= left: the brick bay, x 0..548
ARCH = ((186, 72), (284, 72))
COLS = (134, 235, 335, 418)


def arch_open(f, u, y, w, depth=.36):
    """an arch one can look through"""
    g, d, x, hw = f.g, f.d, X(u), X(w) / 2
    zc = f.z(y) - hw
    f.holes.append((x - hw, x + hw, 0., zc + hw))
    for sd in (-1, 1):
        pts = [(x + sd * hw, zc), (x + sd * hw, zc + hw), (x, zc + hw)] + [(x + sd * hw * math.sin(t), zc + hw * math.cos(t)) for t in (math.pi / 2 * k / 14 for k in range(1, 14))]
        g.poly([(a, d, b) for a, b in (pts if sd < 0 else pts[::-1])], f.mat)
    for k in range(2):
        wk._voussoirs(g, x, zc, hw + .20 * k, .19, d, f.trim if k == 0 else None, out=.03 + .02 * (1 - k))
    yb = d + f.thick + depth
    g.sheet(lambda q, v: (x - hw * math.cos(math.pi * q), d + (yb - d) * v, zc + hw * math.sin(math.pi * q)), 16, 1, f.mat)
    for sd in (-1, 1):
        a, b = sorted((x + sd * hw, x + sd * (hw + .06)))
        g.box(a, b, d + f.thick - .01, yb, 0, zc, f.mat)
        a, b = sorted((x + sd * (hw - .03), x + sd * (hw + .24)))
        g.box(a, b, d - .07, d + .1, zc - .14, zc, f.trim)


def far_hall(K):
    """the second casting hall behind the arches: two small furnaces, iron running through the sand, a man with a rod"""
    g, r = G('far hall'), random.Random(3)
    soot, I = brick('#5a3c40', '#46303a', soot=.6, grime=1.), struct_()
    x0, x1 = X(44), X(540)
    g.box(X(-60), X(1500), .72, 13.2, 7.0, 7.2, flat('#14121c', 1.))
    g.box(x0, x1, 12.2, 12.4, 0, 7., soot)
    g.box(x0 - .1, x0, .7, 12.2, 0, 7., soot)
    for k, (u, y, w) in enumerate(((166, 7.4, 3.0), (296, 7.0, 2.7), (238, 9.6, 1.7))):
        x = X(u)
        g.box(x - w / 2, x + w / 2, y, y + 2.4, 0, 6.6, wk.plate('#4c4850', 1.2, .9, .12, .6, .9, heat=(round(x, 2), 1., 1.3)))
        for sd in (-1, 1):
            g.box(x + sd * w * .36 - .09, x + sd * w * .36 + .09, y - .12, y, 0, 6.4, I)
        a, zc = w * .19, .95
        arc = [(x + a * math.cos(t), zc + a * math.sin(t)) for t in (math.pi * j / 12 for j in range(13))]
        with grab() as o:
            q = G(f'far mouth {k}')
            q.poly([(x - a, y - .02, .42), (x + a, y - .02, .42)] + [(p, y - .02, s) for p, s in arc], wk.hot((.78, .70, .62)[k], .5, k, 13.))
            q.build()
            geo.light('POINT', (x, y - .8, .9), (260, 200, 90)[k], '#ff7a34', .3)
        if k < 2:
            K.flicker(f'farfire{k}', (u - 34, u + 34, 104, 178), o, 'slow', every=[7 + 6 * k, 15 + 5 * k])
    for a, b, y in ((60, 330, 4.7), (196, 330, 5.9)):                                            # channels in the sand
        g.box(X(a), X(b), y - .20, y - .10, 0, .07, flat('#241c22', .9))
        g.box(X(a), X(b), y + .10, y + .20, 0, .07, flat('#241c22', .9))
        g.quadz(X(a), X(b), y - .10, y + .10, .03, wk.hot(.86, .3, y, 3.))
        for u in (90, 180, 270):
            geo.light('POINT', (X(u), y, .35), 16, '#ff8a3c', .2)
    for u in (158, 262, 310):
        wk.column(g, u, 60, 'plate', d=2.6 if u % 4 else 3.4, w=.30, dp=.24, color='#343c4c', guard=0)
    x, y = X(190), 3.9                                                                           # his rod reaches into the channel
    g.tube([(x - .12, y - .1, 1.16), (x - 1.35, y + .7, .10)], .022, iron(), 6)
    for i in range(5):
        g.box(X(250 + i * 16), X(262 + i * 16), 3.7, 4.2, 0, .34, wk.struct('#3c3640', .7))
        g.lathe([(.07, 0), (0, .005)], X(256 + i * 16), 3.95, .345, wk.hot((.9, .74, .6, .45, .3)[i], .2, i), 10)
    g.build()
    living('rodman', 'townc', x, y, 0, anim='idle', n=4, fps=3, clip=(150, 221, 120, 186), tint='#c8a898', glow=.34, dress=4, flip=True)
    K.add_ambient('embers', 230, 150, w=130, rate=.35)


def struct_():
    return wk.struct('#3c4452', .5)


def west_door(K, f):
    """the way back to the Rail Spur: a door as high as a wagon, dusk in it"""
    f.hole(-14, 37, 92)
    g = G('west door')
    g.box(X(37), X(39.5), .02, 7.2, 0, 6., brick('#4a3438', '#3a2a30', soot=.6))
    card(dusk(), X(12), 2.9, 3.0, 4.9, y=7.0, glow=1.0, name='card dusk')
    for u in (4, 27):                                                                            # the track ends here, and a wagon has been left on it
        g.box(X(u) - .035, X(u) + .035, -.05, 1.6, .004, .05, metal('#a8acb8', .25, .2, .3))
    W, xw = wood('#7e4436', .6, .8, .9, along='z'), (X(-22), X(28))
    for k in range(9):
        q = xw[0] + (xw[1] - xw[0]) * k / 9
        g.box(q + .006, q + (xw[1] - xw[0]) / 9 - .006, 1.30, 1.36, .82, 2.62, W)
    g.box(xw[0], xw[1], 1.36, 4.4, .80, 2.60, flat('#241c24', 1.))
    I = wk.struct('#3c4452', .6)
    for z in (.80, 1.66, 2.58):
        g.box(xw[0] - .03, xw[1] + .03, 1.22, 1.30, z, z + .09, I)
    g.box(xw[0] - .03, xw[1] + .03, 1.14, 1.40, .58, .80, I)
    g.lathe([(.20, -.05), (.20, 0), (.07, .02), (.07, .34)], X(17), .80, .69, steel(), 20, 'y')
    geo.text('BIW 14', X(12), 2.10, .27, paint('#e8dcc0', .7, .5, .5, under='#7e4436'), 'BebasNeue-Regular.ttf', y=1.294, ext=.002, bev=0, name='text sharp')
    geo.text('RETURN EMPTY', X(14.5), 1.36, .15, paint('#e8dcc0', .7, .5, .5, under='#7e4436'), 'BebasNeue-Regular.ttf', y=1.294, ext=.002, bev=0, name='text sharp', width=.76)
    g.box(X(-14), X(39), -.10, .02, Z(92), Z(92) + .16, wk.struct('#4c5a68'))
    g.box(X(-14), X(96), -.20, -.10, Z(90) + .16, Z(90) + .26, steel())
    wk.leaf_door(g, X(40), X(90), Z(95), -.16, '#3c6a68', 'rib', '1', 0)
    with grab() as o:                                                                            # its tail lamp
        q = G('signal')
        q.box(X(25) - .08, X(25) + .08, 1.10, 1.22, 1.70, 1.98, iron())
        q.ball(X(25), 1.09, 1.86, .062, emit('#ff4a38', 12, 3.6), 10)
        geo.light('POINT', (X(25), .8, 1.86), 10, '#ff4a38', .06)
        q.build()
    g.build()
    geo.light('AREA', (X(12), .9, 2.0), 210, '#8ab0f4', 1.5, (math.radians(-74), 0, 0), 2.6)     # cold evening on the floor
    K.flicker('signal', (6, 38, 138, 172), o, 'blink', period=3.2, duty=.6)
    K.glow(14, 176, 54, '#9ab8f0', .12)


def left(K, f):
    west_door(K, f)
    for u, w in ARCH:
        arch_open(f, u, 96, w)
    far_hall(K)
    g = G('left steel')
    for i, u in enumerate(COLS):
        wk.column(g, u, 20, ('plate', 'lattice', 'plate', 'plate')[i], no='A' + str(i + 1))
    wk.runway(g, -10, 552, 24, posts=COLS, label='SWL 20 T')
    wk.truss(g, -10, 552, -22, 1.05, -.2, 'warren')
    for i, (u, w) in enumerate(((92, 26), (185, 30), (285, 27))):
        wk.skylight(K, g, u - w, u + w, 45, 67, shaft=(.05, 0, 0)[i], power=(70, 60, 70)[i], bake=(.05, .03, .06)[i], broken=.16)
    wk.pipe(g, [(92, 126), (92, 77), (346, 77), (346, 118)], .115, -.30, color='#5e7266', band='#c8302e')
    wk.valve(g, 92, 131, .17, -.50, tag=('DRIPS', 'SINCE 79'))
    wk.leak(K, g, 92, 104, -.30, 'drip', r=.115)
    wk.gauge(g, 346, 128, .17, 'BAR', .7, d=-.2, K=K, name='bar')
    # the night shift
    wk.tally(g, 112, 172, rows=5, n=6, w=1.06)
    f.lamp(112, 142, 'bulkhead', '#ffd8a0', 46)
    g.box(X(112) - .42, X(112) + .42, -.05, -.036, Z(172) + .62, Z(172) + .86, wood('#5a4030'))
    geo.text('NIGHT SHIFT', X(112), Z(172) + .74, .17, paint('#f0d48a', .5, .2, .3), 'BebasNeue-Regular.ttf', y=-.056, ext=.002, bev=0, name='text sharp')
    if K.state != 'night_shift':
        f.picture(paper((('HOURS', SLAB, 60, 66), ('SUSPENDED', SLAB, 60, 122), ('until further notice', 'BarlowCondensed-Bold.ttf', 24, 162))), 115, 183, .80, .50, -.10, out=.075)
    # between the arches and the moulds: patterns, the poster, the fan
    wk.patterns(g, 345, 405, 184, 214.5, letters='BIW')
    # a helmet, upside down, and who has moved into it: near enough to the moulds to be warm
    z = Z(184, -.4) + .03
    g.box(X(343.5), X(406.5), -.44, 0, z - .04, z, wood('#6a5038', .7, .8, .8))
    x, y = X(357), -.42
    g.lathe([(.10, 0), (.17, .05), (.205, .16), (.25, .165), (.25, .18), (.195, .18), (.15, .07), (0, .05)], x, y + .22, z, paint('#e0b030', .3, .3, .5), 22)
    fur = flat('#c8783a', .95)
    g.ball(x, y + .22, z + .19, .165, fur, 16, rz=.10)
    hx, hy, hz = x - .12, y + .06, z + .30                                                       # asleep, chin on the rim
    g.ball(hx, hy, hz, .098, fur, 14, rz=.085)
    for sd in (-1, 1):
        g.poly([(hx + sd * .095, hy - .03, hz + .03), (hx + sd * .015, hy - .03, hz + .075), (hx + sd * .085, hy - .03, hz + .165)][::-sd], fur)
        g.box(hx + sd * .045 - .022, hx + sd * .045 + .022, hy - .104, hy - .09, hz + .004, hz + .016, flat('#2a1a18'))
    g.ball(hx, hy - .075, hz - .03, .040, flat('#f4e6d0', .95), 10, rz=.028)
    for k in range(3):
        g.tube([(x + .02 + k * .05, y + .10, z + .285 - k * .012), (x + .03 + k * .05, y + .055, z + .23 - k * .01)], .012, flat('#8a4420', .95), 5)
    g.tube([(x + .13, y + .10, z + .22), (x + .20, y + .04, z + .14), (x + .19, y + .02, z + .02), (x + .14, y + .02, z - .06)], [.034, .032, .028, .02], fur, 8)
    g.lathe([(.06, 0), (.06, .13), (.045, .13)], X(398), -.2, z, paint('#c84a3a', .3, .3, .3), 12)
    f.picture(bites(), 379, 155, .80, 1.0, .03)
    f.lamp(379, 131, 'gooseneck', '#ffd8a0', 60)
    # moulds, tools
    wk.moulds(g, 470, 216.5, 3, (.62, .97, .88), w=.86)
    wk.aprons(g, 516, 148, 3, 13)
    wk.notice(g, 'load', 440, 150, .60)
    wk.tools(g, 442, 214, 4, 6)
    g.build()
    wk.fan(K, 'fan', 379, 74, .72, lit='#8fb4e4', power=80, speed=50)
    wk.runner(K, 'iron', [(552, 1.30), (526, 1.16), (500, 1.05)], d=-.08, fall=.50)
    for q in K.anims:                                                                            # the kit measures a runner that flows to the left backwards
        if q['name'].startswith('iron'):
            a, b, c, e = q['region']
            q['region'] = (min(a, b) - 6, max(a, b) + 2, c, e)
    wk.ladle(K, 'ladle', 499, 88, 30, tip=56, side=-1, pour=201, d=-.30, power=120)
    wk.chain(K, 'chainleft', 160, 40, 108, d=-.6, n=2)
    life.alive(K, 'pigeon', 'pigeon', 256, 24, d=-.3)
    life.bird(K, 'pigeon', 270, 24, d=-.3)
    wk.lightpool(214, 262, 58, 14, a=.06)
    K.add_ambient('drip', 92, 140, rate=.5)


# ================================================================================================= the middle: LITTLE IDA
def ida(K, f):
    u0, u1, yf = 548, 892, -.51
    wk.furnace(K, 'fire', u0, u1, 30, wall=f, label=None, mood=False, warn=False, power=640)
    g, r, I = G('ida'), random.Random(11), struct_()
    z = Z(97, yf - .20)
    g.box(X(720) - .92, X(720) + .92, yf - .215, yf - .19, z - .27, z + .27, paint('#241f28', .5, .3, .4, under='#8a7a70'))
    geo.text('LITTLE IDA', X(720), z + .08, .25, paint('#f2dcb0', .5, .15, .2), SLAB, y=yf - .22, ext=.004, bev=0, name='text sharp', width=1.62)
    geo.text('SAY GOOD MORNING TO HER', X(720), z - .15, .13, paint('#f2dcb0', .5, .1, .2), 'BebasNeue-Regular.ttf', y=yf - .22, ext=.002, bev=0, name='text sharp', width=1.5)
    # teeth: plate offcuts, white paint and somebody's lunch break, welded under the lifting door
    zt = 4.35
    zd, y, xm = zt + .04 - .10 * (zt - .42), yf - .19, X(720)
    tooth = paint('#f0e8d6', .5, .35, .6, under='#6a5a56')
    gold = paint('#ffc22e', .25, .05, .1, coat=.6)
    px = xm - 2.06
    for i, (w, h) in enumerate(((.40, .30), (.50, .56), (.42, .40), (.54, .50), (.44, .38), (.50, .46), (.42, .42), (.50, .60), (.40, .32))):     # one of them is gold
        t = px + w * (.5 + r.uniform(-.08, .08))
        g.slab([(px + .012, zd + .10), (px + .03, zd - h * .42), (t - .05, zd - h), (t + .04, zd - h), (px + w - .03, zd - h * .42), (px + w - .012, zd + .10)], y - .02, y, gold if i == 6 else tooth)
        px += w
    px = xm - 1.94                                                                               # and the lower jaw, on the sill
    for i, (w, h) in enumerate(((.40, .40), (.46, .26), (.42, .30), (.46, .24), (.40, .28), (.46, .25), (.42, .29), (.44, .27), (.42, .42))):
        t = px + w * (.5 + r.uniform(-.08, .08))
        g.slab([(px + .012, .40), (px + w - .012, .40), (px + w - .03, .42 + h * .5), (t + .04, .42 + h), (t - .05, .42 + h), (px + .03, .42 + h * .5)], yf - .145, yf - .125, tooth)
        px += w
    g.box(xm - 2.1, xm + 2.1, y - .035, y, zd + .08, zd + .17, I)
    # HER MOOD
    x = X(600)
    g.box(x - 1.0, x + 1.0, yf - .05, yf, Z(159, yf), Z(97, yf), wk.plate('#4a4650', 2., 1.6, .16, .5, .6))
    keep, wk._gauge = wk._gauge, mood
    try:
        wk.gauge(g, 600, 126, .84, '', .66, d=yf - .05, red=.8, stub=False)
    finally:
        wk._gauge = keep
    needles, zm, ym = [], Z(126, yf - .05), yf - .165                                             # it wanders, and now and then she loses her temper
    for v in (.64, .655, .63, .67, .70, .78, .86, .80, .72):
        t = math.radians(-135 + 270 * v)
        dx, dz = math.sin(t), math.cos(t)
        with grab() as o:
            q = G('needle')
            q.poly([(x - dx * .12 - dz * .045, ym, zm - dz * .12 + dx * .045), (x - dx * .12 + dz * .045, ym, zm - dz * .12 - dx * .045), (x + dx * .36, ym, zm + dz * .36)][::-1], flat('#b0221c', .5))
            q.lathe([(.075, -.012), (.075, 0), (0, -.02)], x, ym, zm, steel(), 14, 'y')
            q.build()
        needles.append(o)

    def pose(i):
        for j, o in enumerate(needles):
            for t in o:
                t.hide_render = j != i
    K.anim('mood', (575, 625, 101, 151), len(needles), 7, pose, wait=[.5, 3.5])
    z = Z(166, yf)
    g.box(x - .98, x + .98, yf - .055, yf, z - .19, z + .19, paint('#7a2420', .4, .35, .5, under='#b0a090'))
    geo.text('HER MOOD', x, z, .25, paint('#f6e6bc', .4, .1, .2), 'Bungee-Regular.ttf', y=yf - .06, ext=.004, bev=0, name='text sharp', width=1.76)
    g.tube([(x, yf - .03, z - .19), (x, yf - .03, 1.0), (x + .4, yf - .03, .7), (x + 1.1, yf - .03, .7)], .022, copper(), 7)
    f2 = Face(560, 880, 30, d=yf, name='shell')
    f2.lamp(600, 95, 'bulkhead', '#ffd8a0', 50)
    # the weather, the socks, breakfast
    x = X(840)
    zw = Z(126, yf)
    g.box(x - .99, x + .99, yf - .045, yf, zw - .76, zw + .76, wood('#7a5638'))
    card(weather(), x, zw, 1.86, 1.40, y=yf - .052, rough=.9, glow=.10, name='card sharp')
    f2.lamp(840, 98, 'bulkhead', '#ffd8a0', 50)
    a, b = (X(813), yf - .20, Z(157, yf)), (X(867), yf - .20, Z(155, yf))
    for p in (a, b):
        g.tube([(p[0], yf, p[2]), p], .02, iron(), 6)
    g.wire(a, b, .10, .008)
    for i, c in enumerate(('#c85a4a', '#d8d0bc', '#5a7a9a', '#d0a03c')):
        t = (i + .7) / 4.4
        px, pz = a[0] + (b[0] - a[0]) * t, a[2] + (b[2] - a[2]) * t - .10 * 4 * t * (1 - t)
        with grab() as o:
            q = G(f'sock noink {i}')
            garment(q, px, a[1], pz, 'sock', c)
            q.build()
        K.sprite(f'sock{i}', 'sway', U(px), SY(pz, a[1]), o, amp=(3.2, 4.2, 3.6, 4.6)[i], speed=.8 + .17 * i)
    # two eggs on a shovel, on the bracket where she is warmest
    z = Z(199, yf - .2)
    for u in (826, 850):
        g.prism([(yf, z - .03), (yf, z - .30), (yf - .32, z - .03)][::-1], X(u) - .025, X(u) + .025, I)
    g.box(X(818), X(860), yf - .34, yf, z - .03, z, I)
    sh = metal('#8a8c96', .3, .3, .4)
    g.box(X(819), X(838), yf - .32, yf - .02, z + .005, z + .03, sh)
    g.box(X(819), X(838), yf - .04, yf - .015, z + .03, z + .10, sh)
    g.tube([(X(838), yf - .17, z + .03), (X(846), yf - .17, z + .07), (X(872), yf - .17, z + .10)], .024, wood('#a07848'), 8)
    for u, dd in ((824, .2), (832, .13)):
        g.lathe([(.10, 0), (.115, .012), (.06, .022), (0, .024)], X(u), yf - dd, z + .03, flat('#fbf6ec', .4), 14)
        g.ball(X(u), yf - dd - .01, z + .055, .042, flat('#ffb21e', .2), 10, rz=.03)
    geo.light('POINT', (X(838), yf - .75, z + .55), 34, '#ffd0a0', .08)
    g.lathe([(.055, 0), (.055, .10), (.04, .10)], X(855), yf - .2, z, paint('#3a6aa8', .3, .3, .3), 12)       # and coffee
    K.add_ambient('steam', 829, 192, rate=.7)
    # sill things: a rake, slag on the plates before her
    g.tube([(X(655), yf - .16, .10), (X(640), yf - .20, 2.3)], .022, iron(), 6)
    for k in range(9):
        g.ball(X(r.uniform(664, 778)), D(r.uniform(217, 219)), .02, r.uniform(.03, .07), wk.hot(round(r.uniform(.2, .5), 2), .5, k % 3), 7, rz=.03)
    g.build()
    f2.g.build()
    wk.heat(K, 720, 168, r=150, power=0, energy=.20, embers=.9)
    K.glow(720, 176, 230, '#ff7a20', .10, flicker='flame', front=True)
    for u, q in ((672, .5), (722, .7), (770, .5)):
        K.add_ambient('sparks', u, 190, rate=q)
    K.add_ambient('smoke', 640, 30, rate=.35)
    K.add_ambient('smoke', 806, 28, rate=.3)


# ================================================================================================= the cabin on its legs, x 905..1070
def cabin(K):
    """Otto's office and the control booth in one"""
    free = K.state == 'booth_free'
    u0, u1, yf, d = 912, 998, -1.02, -.05
    g, r = G('cabin'), random.Random(21)
    x0, x1, z0, z1 = X(u0), X(u1), Z(167, yf), Z(104, yf)
    m, fr = paint('#b89038', .5, .5, .7, under=wk.RUSTY), wk.struct('#3b4650', .4)
    zs, zt, lean = z0 + .72, z1 - .22, .14
    g.box(x0 - .04, x1 + .04, yf - .02, d, z0 - .12, z0, fr)
    g.box(x0 - .05, x1 + .05, yf - .035, yf - .02, z0 - .12, z0 - .02, wk.hazard(pitch=.26))
    g.box(x0, x1, yf, yf + .05, z0, zs, m)
    geo.text('KNOCK. WAIT. LEAVE.', (x0 + x1) / 2, (z0 + zs) / 2 + .02, .27, paint('#241c22', .6, .3, .3), 'BebasNeue-Regular.ttf', y=yf - .004, ext=.002, bev=0, name='text sharp', width=2.62)
    g.box(x0 - .05, x1 + .05, yf - .06, yf + .12, zs, zs + .05, fr)
    for i in (0, 1.35, 2.7, 4):
        x = x0 + .03 + (x1 - x0 - .06) * i / 4
        g.tube([(x, yf + .01, zs + .04), (x, yf - lean, zt)], .028, fr, 6)
    g.box(x0 - .16, x1 + .16, yf - lean - .20, d, zt, zt + .07, fr)
    g.box(x0 - .12, x1 + .12, yf - lean - .16, d, zt + .07, z1, m)
    for x in (x0, x1):
        g.box(x - .02, x + .02, yf, d, z0, zt, m)
    g.box(x0, x1, d - .05, d, z0, zt, roomwall('#b8a070', '#ffd08a', 1.5, z0 + .3, zt))
    # the room: safe, coat, papers, desk
    b = d - .06
    sx, sz = x0 + .52, zs + .52
    if free:
        g.box(sx - .27, sx + .27, b - .03, b, sz - .25, sz + .25, flat('#15131b', 1.))
        g.box(sx - .33, sx - .27, b - .34, b, sz - .27, sz + .27, paint('#4a5a56', .4, .3, .4))
        g.box(sx + .27, sx + .31, b - .06, b, sz - .27, sz + .27, paint('#4a5a56', .4, .3, .4))
    else:
        g.box(sx - .30, sx + .30, b - .16, b, sz - .27, sz + .27, paint('#4a5a56', .4, .3, .4))
        g.lathe([(.09, -.03), (.09, 0), (0, -.035)], sx - .06, b - .17, sz, brass(), 16, 'y')
        g.box(sx + .12, sx + .15, b - .20, b - .16, sz - .08, sz + .08, steel())
    cx = x0 + 1.05
    if not free:
        g.sheet(lambda p, q: (cx + (p - .5) * (.18 + .30 * min(1., (1 - q) * 4)), b - .08 + .03 * math.sin(p * 11), zt - .30 - .95 * (1 - q)), 8, 6, cloth('#3a4660'))
    g.ball(cx, b - .06, zt - .28, .035, brass(), 8)
    for i in range(5):
        px, pz = x1 - 1.0 + .19 * i, zs + .50 + r.uniform(-.12, .22)
        g.box(px, px + .14, b - .014 - .004 * i, b, pz, pz + .18, flat(r.choice(['#f0e8d4', '#e8d8a8', '#d8e0e0', '#e8b8a0'])))
    g.box(x0 + .05, x1 - .05, yf + .10, yf + .46, zs - .08, zs - .01, wood('#6a4630', .6, .4, .3))
    # on the sill, readable from the floor: the book, the lamp, the geranium and its oil can
    if not free:
        bx = x0 + 1.52
        g.box(bx - .20, bx + .20, yf + .16, yf + .24, zs - .01, zs + .44, paint('#a8241e', .4, .15, .2))
        geo.text('PAY', bx, zs + .29, .15, paint('#f2d688', .4, 0, 0), 'BebasNeue-Regular.ttf', y=yf + .155, ext=.002, bev=0, name='text sharp')
        geo.text('ROLL', bx, zs + .13, .13, paint('#f2d688', .4, 0, 0), 'BebasNeue-Regular.ttf', y=yf + .155, ext=.002, bev=0, name='text sharp')
    lx = x1 - .34
    pottery(g, lx, yf + .24, zs - .01, .12, 'flowers')
    g.lathe([(.09, 0), (.02, .12), (.02, .14)], lx - .36, yf + .26, zs - .01, paint('#3a7a5a', .3, .3, .3), 12)
    g.tube([(lx - .36, yf + .26, zs + .10), (lx - .14, yf + .22, zs + .24)], .008, steel(), 5)
    for i in range(4):
        g.ball(x0 + .16 + .13 * i, yf + .13, zs + .02, .024, emit(('#ff5a40', '#ffc040', '#60e080', '#ffe8c0')[i], 5, 2.8), 7)
    # roof: name, the lamp that belongs to the gate
    q = X((u0 + u1) / 2) - .28
    g.box(q - .62, q + .62, yf - lean - .19, yf - lean - .16, zt + .02, z1 + .13, paint('#2a3a44', .5, .3, .5))
    geo.text('O. KRAGG', q, (zt + z1) / 2 + .075, .20, paint('#f0e4c4', .5, .1, .2), 'BebasNeue-Regular.ttf', y=yf - lean - .196, ext=.002, bev=0, name='text sharp')
    x, y = x1 - .42, yf - lean - .18
    g.box(x - .36, x + .36, y - .03, y + .02, zt + .02, z1 + .13, paint('#1f2028', .4, .2, .3))
    geo.text('GATE', x - .09, (zt + z1) / 2 + .075, .18, paint('#e8e0d0', .5, 0, .1), 'BebasNeue-Regular.ttf', y=y - .036, ext=.002, bev=0, name='text sharp')
    with grab() as o:
        q = G('gate lamp')
        lamp(q, x + .24, y - .03, (zt + z1) / 2 + .075, '#46f08a' if free else '#ff4030', .055)
        q.build()
    if not free:
        K.flicker('gatelamp', (U(x + .24) - 9, U(x + .24) + 9, 98, 114), o, 'blink', period=1.9, duty=.62)
    Sh.idx += 4                                                                                  # (a man sat here once; the materials after his keep their numbers, which --redo auto compares)
    geo.light('POINT', (x0 + 1.9, yf + .42, zt - .20), 46, '#ffd08a', .14)
    # legs under the wall side, braces to the front
    for x in (x0 + .14, x1 - .14):
        for yy in (-.46, d - .10):
            g.box(x - .055, x + .055, yy - .055, yy + .055, .04, z0 - .12, fr)
            g.box(x - .13, x + .13, yy - .12, yy + .12, 0, .04, fr)
        g.box(x - .062, x + .062, -.53, -.518, .04, 1.1, wk.hazard())
        g.tube([(x, -.50, z0 - .62), (x, yf + .06, z0 - .14)], .045, fr, 6)
    # under it: coats, and the plates that belong to the canteen
    wk.aprons(g, 940, 184, 3, 13)
    px, py = X(976), D(217.5)
    g.box(px - .42, px + .42, py, py + .40, 0, .30, wood('#7e6248', .7, .8, .9))
    for sx, n in ((-.20, 13), (.19, 9)):
        for i in range(n):
            g.lathe([(.06, 0), (.17, .016), (.18, .030), (0, .016)], px + sx + r.uniform(-.015, .015), py + .2, .30 + i * .032, flat('#ece6da' if i % 4 else '#8ab0c8', .35), 18)
    g.tube([(px + .19, py + .15, .62), (px + .30, py + .06, .70)], .010, steel(), 5)
    card(paper((('HANK WANTS', SLAB, 50, 40), ('HIS PLATES', SLAB, 50, 92), ('BACK', SLAB, 58, 146)), bg='#f2dc8a', fg='#8a2420', head=False), X(976), Z(187), .74, .51, y=-.02, rot=.05, name='card sharp')
    geo.light('POINT', (X(958), -.7, z0 - .3), 30, '#ffcf98', .1)
    lamp(g, X(958), -.66, z0 - .16, '#ffd8a0', .05)
    # platform and stair to the right
    g.box(x1, X(1012), yf + .10, d, z0 - .06, z0, wk.struct('#4c5a68'))
    wk.stair(g, 1011, SY(z0, 0) + .5, 1, d=-.10, w=.42, slope=1.18)
    wk.whistle(K, g, 1056, 112, -.25, steam=.3)
    wk.notice(g, 'hat', 1031, 121, .74)
    wk.buckets(g, 1056, 160, 2)
    g.build()
    K.glow(955, 134, 60, '#ffd08a', .13)


def nobody_in(K):
    """the boss is out on the floor. His chair, and the lamp he never switches off: it shines on the payroll book"""
    x0, yf, zs, g = X(912), -1.02, Z(167, -1.02) + .72, G('otto desk')
    hx, hy, W = x0 + 2.36, yf + .62, wood('#6a4028', .5, .4, .3)
    for i in range(5):
        g.box(hx - .235 + i * .10, hx - .185 + i * .10, hy, hy + .03, zs - .3, zs + .42, W)
    g.box(hx - .29, hx + .27, hy - .015, hy + .045, zs + .40, zs + .52, W)
    qx, qy, E = x0 + 1.90, yf + .28, paint('#4a9a74', .35, .1, .1)
    g.lathe([(.11, 0), (.11, .03), (.02, .05), (0, .05)], qx, qy, zs - .01, E, 16)
    g.tube([(qx, qy, zs + .02), (qx + .05, qy + .01, zs + .50), (qx - .22, qy, zs + .86)], .017, brass(), 6)
    g.lathe([(.03, .22), (.06, .20), (.07, .13), (.185, 0), (.172, 0), (.06, .12)], qx - .25, qy, zs + .62, E, 22)
    g.ball(qx - .25, qy - .01, zs + .615, .075, emit('#ffe2a0', 16, 3.4), 10)
    g.build()


# ================================================================================================= Bay 2, x 1078..1440
def bay_sheet():
    return wk.tin('#7c8a9c', .06, .28, 7., v0=.50, rough=.6, tone=.16)


def bay2(K):
    g, r = G('bay two'), random.Random(31)
    x0, x1, zt, up = X(1078), X(1454), Z(-40), .50
    hole = [(X(1396), X(1456), 0., Z(110))]
    # the wall: long clean sheets from the upstand to the roof, one joint above the mural, nothing else
    g.holes(x0, x1, up - .02, zt, hole, .03, .14, wk.liner())
    g.holes(x0 - .02, x1, 0, up, hole, -.06, .16, concrete('#837e84', .8, 0))
    g.holes(x0 - .02, x1, up, up + .035, hole, -.085, .02, wk.struct('#39434f'))
    clean = bay_sheet()
    zj = Z(44)
    wk.skin(g, x0, x1, (-.002, up + .03), (-.002, zj), clean, .16, .042, holes=hole)
    wk.skin(g, x0, x1, (-.012, zj - .05), (-.012, zt), wk.tin('#5e6c80', .4, .7, 2.3, v0=zj), .16, .042)
    if K.state == 'mural_paint1':
        iron_hearts(clean)
    # the crane: Hank's furnace orange on the hook
    keep = wk.hook
    wk.hook = lambda *a, **k: keep(*a, **dict(k, color='#f0641c'))
    try:
        wk.crane(K, 'crane', 1092, 1450, 0, trolley=1126, hook_y=152, d=-.9, pendant=False)
    finally:
        wk.hook = keep
    wk.runway(g, 1078, 1452, 28, posts=(1078, 1162, 1378))
    for u in (1078, 1162, 1378):
        wk.column(g, u, 24, 'plate', w=.40)
    # finished goods with their labels, x 1088..1150
    I, C = wk.struct('#4a4650', .6), metal('#5c5a64', .5, .45, .5)
    a, b, y = X(1090), X(1152), -.44
    for x in (a, b):
        g.box(x - .04, x + .04, y, y + .06, 0, 1.55, I)
        g.box(x - .04, x + .04, -.10, -.05, 0, 1.55, I)
    for z in (.12, .82, 1.5):
        g.box(a, b, y, -.05, z - .05, z, I)
    for i in range(3):                                                                           # manhole covers
        x = a + .42 + i * .70
        g.lathe([(.31, 0), (.31, .06), (0, .06)], x, y + .16, .44, C, 28, 'y')
        g.ring(x, 0, .44, .23, .29, y + .085, y + .10, wk.struct('#6a6670', .4), 28)
        geo.text('BIW', x, .44, .19, wk.struct('#8a8690', .2), SLAB, y=y + .09, ext=.006, bev=0, name='text sharp')
    for i in range(2):                                                                           # stove doors
        x = a + .34 + i * .62
        g.box(x - .25, x + .25, y + .10, y + .16, .83, 1.30, C)
        for k in range(4):
            g.box(x - .18 + k * .10, x - .12 + k * .10, y + .092, y + .10, .95, 1.18, flat('#17131a', 1.))
    for i in range(3):                                                                           # the foot of a street lamp, twice a bollard
        x = a + 1.45 + i * .27
        g.lathe([(.11, 0), (.11, .06), (.07, .10), (.06, .38), (.09, .42), (.05, .50), (0, .52)], x, y + .2, .82, C, 14)
    for i, (x, z) in enumerate(((a + .3, .62), (a + 1.05, .62), (a + .40, 1.24), (a + 1.72, 1.20))):
        g.box(x, x + .15, y - .012, y - .006, z - .10, z, wk.manila_())
    wk.links(g, [(a + .2, y + .3, 1.55), (a + .9, y + .2, 1.62), (a + 1.7, y + .3, 1.55)], .06)
    geo.text('BAY 2', X(1121), Z(98), .62, paint('#e8dcc0', .6, .5, .5, under='#7c8a9c'), 'Bungee-Regular.ttf', y=-.052, ext=.001, bev=0, name='text sharp', width=2.0)
    # the same words on the column by the gate: the wall between belongs to nobody yet
    x, z = X(1376), Z(128, -.42)
    g.box(x - .56, x + .56, -.46, -.41, z - .42, z + .42, paint('#e0b030', .4, .35, .5, under=wk.RUSTY))
    g.box(x - .51, x + .51, -.466, -.46, z - .37, z + .37, paint('#241f28', .5, .2, .3))
    geo.text('BAY 2', x, z, .40, paint('#ffd050', .5, .1, .2), 'BebasNeue-Regular.ttf', y=-.472, ext=.003, bev=0, name='text sharp', width=.90)
    for sd in (-1, 1):
        wk.links(g, [(x + sd * .4, -.43, z + .42), (x + sd * .4, -.43, z + 1.1)], .04)
    g.build()
    gate(K)


@art2d.cached
def slogan(q=8, v=1):
    """180 x 148 units: LOCAL 9 BUILT THIS, lettered by the men who had put the hall up, and over it the coat of company grey that was meant to end it. The man
    with the roller stopped before the last letters: by then the first ones were coming back"""
    w, h, r, n = 180 * q, 148 * q, random.Random(19), np.random.default_rng(19)
    old = Image.new('RGBA', (w, h), (232, 214, 168, 0))
    d = ImageDraw.Draw(old)
    for t, y, wide in (('LOCAL 9', 33, 158), ('BUILT THIS', 73, 160)):
        f = art2d.fit(d, t, SLAB, wide * q, 60 * q)
        d.text(((90 + 1.3) * q, (y + 1.5) * q), t, font=f, fill=(126, 44, 34, 255), anchor='mm')
        d.text((90 * q, y * q), t, font=f, fill=(236, 216, 168, 255), anchor='mm')
    d.rectangle((11 * q, 91 * q, 169 * q, 93.2 * q), fill=(126, 44, 34, 255))
    a = np.asarray(old, np.float32).copy()
    flake = fractal(w, h, 60, 9, n, 5, .6)                                          # sun, soot and sixty years: it has come off along the ribs
    a[..., 3] *= np.clip(1.75 - flake * 1.5, .30, 1.)
    # the coat: one lane of the roller beside the other, no two of them ending at the same height
    lane = Image.new('L', (w, h))
    x = 4.
    while x < 137:
        b, y0, y1 = r.uniform(6.8, 8.2), r.uniform(6, 12), r.uniform(98, 111)
        one = Image.new('L', (w, h))
        ImageDraw.Draw(one).rounded_rectangle((x * q, y0 * q, (x + b) * q, y1 * q), 2 * q, fill=r.randrange(168, 214))
        lane = Image.fromarray(np.maximum(np.asarray(lane), np.asarray(one)))
        x += b * r.uniform(.86, .97)
    c = np.asarray(lane.filter(ImageFilter.GaussianBlur(q * .35)), np.float32) / 255
    dry = fractal(w, h, 90, 5, n, 5, .6)                                            # where the roller ran dry
    c *= np.clip(1.62 - dry * 1.25, .42, 1.)
    c = c[..., None]
    grey = np.array([146, 150, 158], np.float32)
    la = a[..., 3:] / 255
    al = c + la * (1 - c)
    rgb_ = np.where(al > 0, (grey * c + a[..., :3] * la * (1 - c)) / np.maximum(al, 1e-4), grey)
    return Image.fromarray(np.concatenate([np.clip(rgb_, 0, 255), al * 255], -1).astype(np.uint8))


def local_nine():
    """what the wall says until Kiki comes: the same sheets once more, like her mural, and the tools of the man who gave up"""
    g, x = G('slogan flat'), X(1078) + 21 * .16
    wk.skin(g, x, x + 41 * .16, (-.006, Z(199)), (-.006, Z(49)), mu.coat(bay_sheet(), slogan(), (MURAL[0], MURAL[1], 50, 198), 0., .35, '#66738a', .7), .16, .042)
    g.build()
    g, d, grey = G('old roller'), D(217), flat('#9da1a9', .85)
    x, tin = X(1286), paint('#c9c6bc', .5, .3, .5)
    g.lathe([(.155, 0), (.165, .34), (.172, .35), (.150, .35), (.146, .30), (0, .30)], x, d, 0, tin, 22)
    g.lathe([(.145, 0), (0, .004)], x, d, .295, grey, 18)
    for a_, l, w in ((-2.2, .15, .022), (-1.75, .27, .030), (-1.42, .20, .024), (-1.0, .11, .020)):       # it ran down the side and dried there
        g.tube([(x + .168 * math.cos(a_), d + .168 * math.sin(a_), .345), (x + .166 * math.cos(a_), d + .166 * math.sin(a_), .345 - l)], w, grey, 6)
    x = X(1303)
    g.tube([(x + .20, d + .06, .02), (x, -.11, 1.62)], .023, wood('#c09a66'), 7)
    g.tube([(x, -.11, 1.60), (x - .01, -.12, 1.74), (x - .24, -.12, 1.76), (x - .24, -.12, 1.90), (x - .20, -.12, 1.90)], .014, steel(), 5)
    g.tube([(x - .21, -.125, 1.90), (x + .21, -.125, 1.90)], .070, grey, 14)
    g.build()
    card(wet(), X(1254), Z(172), .80, .94, y=-.05, rot=-.05, name='card sharp')


@art2d.cached
def wet(w=300, h=352, v=3):
    """the company's sign, and what Local 9 has to say about it"""
    im = Image.new('RGBA', (w, h), '#f0ede4')
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 40), fill='#5a6680')
    d.text((14, 20), 'greyline', font=F('BarlowCondensed-Bold.ttf', 36), fill='#f4f2ea', anchor='lm')
    for t, y in (('WET', 90), ('PAINT', 172)):
        d.text((w / 2, y), t, font=art2d.fit(d, t, 'BebasNeue-Regular.ttf', w - 40, 106), fill='#3a4458', anchor='mm')
    for t, x, y in (('IT', 60, 244), ('SHOWS', 168, 300)):
        d.text((x, y), t, font=F(MARK, 70 if t == 'IT' else 60), fill='#b8302a', anchor='mm')
    return im


def iron_hearts(sheet):
    """Kiki's mural, rolled over the ribs: the same sheets once more, 4 mm in front, from the 21st rib on"""
    g, x = G('mural sharp flat'), X(1078) + 21 * .16
    paint_ = mu.coat(sheet, mu.iron_hearts(), (MURAL[0], MURAL[1], 50, 198), 0., .35, '#66738a', .5)
    wk.skin(g, x, x + 41 * .16, (-.006, Z(199)), (-.006, Z(49)), paint_, .16, .042)
    g.build()


def gate(K):
    """the back gate: shut until somebody throws the switch in the cabin"""
    is_open = K.state == 'gate_open'
    K.glow(1424, 176, 60, '#ff5ab0', .22, requires='boss_otto')
    g = G('back gate')
    a, b, zt = X(1396), X(1456), Z(110)
    fr = wk.struct('#46525f', .4)
    g.box(a - .10, a + .03, -.16, .10, 0, zt + .1, fr)
    g.box(a - .17, a - .09, -.18, -.16, .02, 1.1, wk.hazard())
    g.box(a - .14, b, -.34, .02, zt - .06, zt + .44, paint('#5a6472', .5, .5, .7, under=wk.RUSTY))       # the box it rolls into
    geo.text('BACK GATE', X(1419), zt + .20, .22, paint('#f0e4c4', .5, .2, .3), 'BebasNeue-Regular.ttf', y=-.346, ext=.002, bev=0, name='text sharp', width=1.18)
    slat = paint('#5f7080', .5, .5, .7, under=wk.RUSTY)
    zb = zt - .42 if is_open else .02
    z = zb + .14
    while z < zt:
        z2 = min(z + .15, zt)
        g.prism([(-.04, z), (.02, z), (.02, z2), (-.04, z2), (-.075, (z + z2) / 2)], a, b, slat)
        z = z2 + .004
    g.box(a, b, -.085, .02, zb, zb + .14, wk.hazard(pitch=.3))
    if is_open:
        g.box(a, a + .05, .10, 5.2, 0, 4.4, brick('#4a3450', '#3a2a44', soot=.4))
        card(mile(), (a + b) / 2 + .1, 1.9, 2.9, 4.45, y=5.0, glow=1.1, name='card mile')
        st.splat(K, 1422, 200, 60, 20, '#241a3c', 3, z=0., rough=.06)
        g.tube([(X(1406), -.10, zt - .42), (X(1406), -.10, .9)], .012, steel(), 5)
        geo.light('AREA', ((a + b) / 2, .6, 1.8), 190, '#ff5ab0', 1.4, (math.radians(-70), 0, 0), 2.2)
        geo.light('POINT', ((a + b) / 2, 3.0, 1.6), 90, '#46d8f0', .4)
    else:
        g.box(X(1416) - .11, X(1416) + .11, -.14, -.09, .22, .44, brass())
        g.tube([(X(1416) - .07, -.115, .44), (X(1416) - .07, -.115, .56), (X(1416) + .07, -.115, .56), (X(1416) + .07, -.115, .44)], .018, steel(), 6)
        ch = paint('#efe8f0', .9, .5, .3, under='#5f7080')
        geo.text('NEON', X(1418), 2.36, .36, ch, MARK, y=-.080, ext=.001, bev=0, name='text sharp')
        geo.text('MILE', X(1417), 1.94, .36, ch, MARK, y=-.080, ext=.001, bev=0, name='text sharp')
        g.tube([(X(1404), -.082, 1.62), (X(1434), -.082, 1.66)], .024, ch, 5)
        g.tube([(X(1426), -.084, 1.84), (X(1435), -.084, 1.66), (X(1425), -.084, 1.50)], .024, ch, 5)
    x, z = X(1385), Z(152)                                                                       # its lamp
    with grab() as o:
        q = G('gate cage')
        lamp(q, X(1405), -.36, zt + .62, '#58f08a' if is_open else '#ff4a34', .07)
        q.build()
        geo.light('POINT', (X(1405), -.60, zt + .55), 16, '#58f08a' if is_open else '#ff4a34', .06)
    if not is_open:
        K.flicker('cage', (1394, 1420, 84, 110), o, 'blink', period=2.6, duty=.5)
    g.build()


def kiki(K):
    """she has brought the rollers; Hank's orange stands ready"""
    g, d = G('kiki kit'), D(217)
    for u, dd in ((1359, 0.), (1364, .22)):
        g.lathe([(.10, 0), (.10, .24), (.105, .25), (.085, .25), (.085, .22), (0, .22)], X(u), d + dd, 0, galv(), 18)
        g.lathe([(.088, .0), (0, .0)], X(u), d + dd, .235, emit('#ff6a1c', 2, 1.1), 16)
        g.lathe([(.103, .05), (.103, .18)], X(u), d + dd, 0, paint('#f0641c', .4, .1, .1), 18)
    g.tube([(X(1368), -.30, .03), (X(1370), -.08, 1.12)], .016, wood('#c8a068'), 6)
    g.tube([(X(1370) - .13, -.08, 1.20), (X(1370) + .13, -.08, 1.20)], .05, flat('#ff7a28', .9), 10)
    g.tube([(X(1370), -.08, 1.10), (X(1370) + .16, -.08, 1.12), (X(1370) + .16, -.08, 1.20), (X(1370) + .12, -.08, 1.20)], .010, steel(), 5)
    g.build()


# ================================================================================================= the floor, the roof, what stands in front
def ground(K):
    st.floor(K, wk.castfloor('#6f6a72', oil=.55, wet=.14), back=13.)
    wk.lane(K, -20, 1460, 239, w=2.4, color='#b48e34', wear=.62)
    g, r, I = G('floor things'), random.Random(17), metal('#6a6874', .35, .3, .4)
    ya, yb = D(231.6), D(226.4)
    for y in (ya, yb):                                                                           # the track of the ladle bogie
        g.box(X(590), X(1160), y - .11, y + .11, .001, .004, flat('#2c2830', .9))
        g.box(X(590), X(1160), y - .035, y + .035, .002, .010, I)
    for u, y, w, h in ((352, 290, 66, 15), (934, 318, 72, 16), (1206, 304, 78, 14), (70, 306, 60, 15)):        # tread plates
        g.box(X(u - w / 2), X(u + w / 2), D(y + h / 2), D(y - h / 2), .0, .006, paint('#68636c', .6, .5, .7, under='#7a7680'))
        for sx in (-1, 1):
            for sy in (-1, 1):
                g.lathe([(.05, 0), (0, .004)], X(u + sx * (w / 2 - 3)), D(y + sy * (h / 2 - 2)), .006, flat('#3a3640'), 8)
    for k in range(26):                                                                          # splash that has gone cold
        a = r.gauss(0, 1)
        g.ball(X(720 + a * 62), D(r.uniform(219, 236)), .012, r.uniform(.02, .055), flat(r.choice(['#3a323a', '#4c4048', '#2c262e'])), 6, rz=.02)
    g.build()
    for i, (u, y, w, h, c) in enumerate(((720, 229, 190, 22, '#8a6c50'), (700, 233, 120, 12, '#9a7a58'), (470, 224, 110, 11, '#7a6250'))):       # sand
        st.splat(K, u, y, w, h, c, i, z=0., rough=.95)
    for i, (u, y, w, h) in enumerate(((872, 292, 54, 12), (1010, 256, 38, 8), (612, 300, 66, 13), (1120, 288, 48, 10), (232, 330, 60, 11), (1330, 316, 56, 12), (470, 262, 40, 8))):   # burns, oil
        st.splat(K, u, y, w, h, '#5a525c', 3 + i, z=0., rough=.45)
    st.puddle(K, 100, 225, 40, 8, z=0., alpha=.2, tint='#3a4666')
    geo.floor_card(score(), X(930), D(276), X(74), D(264) - D(288), .008, rough=.95, name='score noink flat')
    st.words(K, 'KEEP CLEAR', 1262, 251, 84, 10, '#a08a50', z=0.)
    wk.lane(K, 1376, 1346, 239, w=2.2, color='#b48e34', wear=.7, y1=352)
    st.litter(K, 340, 1150, 18, ('wall',), low=False)


def roof(K, f):
    """above the light: girders, a duct, soot"""
    g = G('roof')
    wk.truss(g, 888, 1452, -24, 1.05, -.2, 'warren')
    wk.runway(g, 892, 1080, 28, posts=(905,), label='SWL 10 T')
    wk.column(g, 905, 24, 'lattice', no='B0', w=.40)
    wk.duct(g, 888, 1086, 62, .24, d=-.36, drops=((1062, 104),))
    wk.tannoy(g, 905, 118, -.36, 2)
    wk.tray(g, 906, 1078, 86, drops=((1020, 150),))
    g.build()
    wk.striplight(K, 'tube', 1040, 98, 1.3, -.7, 60, '#dcecff', .5, buzz=[3, 9])
    for q in K.flickers:                                                                         # keep its patch clear of the cabin, which has a state of its own
        if q['name'] == 'tube':
            q['region'] = (1016, *q['region'][1:])


def front(K):
    I, y = wk.struct('#4a4854', .5), 392
    shine = lambda x, d, k: geo.light('AREA', (x - 1., d - 2.1, 2.5), k, '#ffc8a0', 1.2, (math.radians(48), 0, math.radians(-24)), 1.1)     # so that they are more than dark shapes
    with grab() as o:                                                                            # half a cog that waits for its ship
        g, x, d = G('fg cog'), X(640), D(y)
        z = -.15
        g.ring(x, 0, z, .92, 1.16, d, d + .22, I, 40)
        for k in range(26):
            a = k * math.pi / 13
            wk._bar(g, (x + 1.12 * math.cos(a), z + 1.12 * math.sin(a)), (x + 1.32 * math.cos(a), z + 1.32 * math.sin(a)), d, d + .22, .15, I)
        for k in range(6):
            a = k * math.pi / 3 + .3
            wk._bar(g, (x, z), (x + .95 * math.cos(a), z + .95 * math.sin(a)), d + .05, d + .17, .14, I)
        g.lathe([(.24, -.04), (.24, .26), (0, .26)], x, d, z, I, 20, 'y')
        shine(x, d, 70)
        g.build()
    K.front('cog', [(640, y)], o, parallax=1.22, soft=.5, dark=.42)
    with grab() as o:                                                                            # moulding boxes and tongs
        g, x, d = G('fg mould'), X(226), D(y)
        wk.moulds(g, 226, y, 2, (.0, .0), w=1.3, h=.8, power=0)
        for sd in (-1, 1):
            g.tube([(x + sd * .10 + .3, d + .1, .80), (x - sd * .03 + .5, d + .1, 1.25), (x + sd * .22 + .75, d + .1, 1.95)], .03, iron(), 7)
        shine(x, d, 60)
        g.build()
    K.front('mould', [(226, y)], o, parallax=1.22, soft=.5, dark=.42)
    with grab() as o:                                                                            # a chain hoist under the roof
        g, x, d = G('fg hoist'), X(1040), D(352)
        z = Z(44, d)
        for k in range(12):
            g.ring(x, 0, z + .84 + k * .23, .06, .115, d - .02, d + .02, steel(), 10)
        g.box(x - .36, x + .36, d - .16, d + .16, z + .06, z + .76, paint('#d0a22c', .4, .4, .5))
        g.lathe([(.24, -.19), (.24, -.15)], x, d, z + .42, I, 20, 'y')
        g.lathe([(.24, -.19), (0, -.19)], x, d, z + .42, I, 20, 'y')
        g.tube([(x + a * 2.6, d, z + b * 2.6) for a, b in ((0, .04), (0, -.06), (.11, -.16), (.04, -.28), (-.10, -.24), (-.12, -.14))], .085, steel(), 8)
        g.build()
    K.front('hoist', [(1040, 44)], o, parallax=1.16, soft=.5, dark=.42)
    with grab() as o:                                                                            # a steam pipe that turns down and back up
        g, d = G('fg pipe'), D(352)
        m = paint('#5e6a72', .5, .5, .7, under=wk.RUSTY)
        P = [(X(q), d, Z(v, d)) for q, v in ((344, -60), (344, 0), (352, 10), (362, 14), (430, 14), (440, 10), (448, 0), (448, -60))]
        g.tube(P, .22, m, 14)
        for q in (372, 420):
            g.tube([(X(q) - .05, d, Z(14, d)), (X(q) + .05, d, Z(14, d))], .33, I, 14)
        g.build()
    K.front('pipe', [(396, 14)], o, parallax=1.14, soft=.5, dark=.42)
    with grab() as o:                                                                            # a barrow of coke
        g, x, d = G('fg coke'), X(1306), D(y)
        q = random.Random(5)
        g.prism([(d - .5, .62), (d + .5, .62), (d + .34, .16), (d - .34, .16)][::-1], x - .8, x + .8, I)
        for k in range(46):
            a = q.uniform(-.74, .74)
            g.rbox(x + a, d + q.uniform(-.4, .3), .56 + .30 * (1 - abs(a)) * q.random(), .24, .2, .18, q.uniform(0, 3), flat('#3a3640', .8))
        g.tube([(x + .7, d - .4, .5), (x + 1.7, d - .4, .84)], .04, wood('#8a6a48'), 8)
        shine(x, d, 60)
        g.build()
    K.front('coke', [(1306, y)], o, parallax=1.24, soft=.5, dark=.42)


def build(K):
    ground(K)
    f = Face(-14, 1078, -40, brick('#7c4640', '#643638', soot=.34, grime=.9), trim=stone('#8a7e7a'), name='foundry wall')
    left(K, f)
    ida(K, f)
    f.done()
    cabin(K)
    bay2(K)
    if K.state == 'kiki_kit':
        kiki(K)
    roof(K, f)
    front(K)
    nobody_in(K)
    if K.state != 'mural_paint1':
        local_nine()
    K.add_ambient('dust_motes', 230, 170, w=360, h=120, rate=.5)
