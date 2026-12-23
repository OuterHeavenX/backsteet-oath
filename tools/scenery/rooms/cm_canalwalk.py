"""Canal Walk: water from end to end, and the footbridge that crosses the old mill cut.

The one picture: a wide green canal that holds the whole town upside down. Painted gables stand along the left bank and the right bank;
between them the water opens and the red iron arch of MILL CUT BRIDGE jumps across the gap, with nothing behind it but light and the
far old town. The boardwalk is a pier: there is water in front of it, too.
The light: a high warm sun from the upper left in clean air, the brightest room of the game. Cream timber, red iron, teal water.

Left to right, and what the pictures tell:
* Boats by the hour; the bailing cup is free. A house barge with a garden on its roof, and a plank to it.
* The mill the bridge is named after. Its wheel was going to be mended, then a duck moved in: DO NOT START. DUCKS.
  Below it NO SWIMMING, and a swan family that ignores everybody.
* Under the arch the floating barber: HAIRCUTS 2.00, CALM DAYS ONLY. A kite has been hanging in the arch since spring.
* The bridge keeper's hut, with rules (PROPOSALS: MIDDLE ONLY), and what his magnet brought up: FOUND IN CANAL. YOURS?
* Canal Court: greyline has emptied one house and boarded it up. The neighbours dry their washing on it, and somebody has painted
  a window with a cat and flowers on the plywood.
* The yard where BOATS ARE MENDED; one of them since 1979.

Quarter past one at night (mood `night`): every lamp of the town hangs upside down in the canal, and three stripes come from closer by: the
houseboat's window, the trawler's red lamp, the barber's red one. The barber has gone home; a heron sits in his chair and waits to be served."""
import random

from PIL import Image, ImageDraw

from district import canal_market
from kit import art2d
from kit import street as st
from kit import water as wt
from kit.arch import *
from scn.all import *

PREVIEW = ['nico', 'dogs_brawler', 'townb', 'dogs_heavy', 'jett', 'sal']
LAYERS = canal_market.pick('sky', 'far', 'mid2')
MOODS = dict(night=dict(requires='night', LAYERS=canal_market.pick('sky', 'far', 'mid2', hour='night')))
STATES = dict(
    eli_gone_a=dict(region=(36, 62, 170, 200), requires='boss_rook'),            # Eli is home: nobody needs the posters any more
    eli_gone_b=dict(region=(1216, 1264, 168, 216), requires='boss_rook'),
)
CREAM, INK, RED, TEAL, SLATE = '#f4ead4', '#1c1a22', '#b04432', '#1f6a68', '#3c4650'
BOLD, SLAB, RYE, HAND, CAPS = 'BowlbyOne-Regular.ttf', 'AlfaSlabOne-Regular.ttf', 'Rye-Regular.ttf', 'PermanentMarker-Regular.ttf', 'BebasNeue-Regular.ttf'
E_ = .36                                                                         # size of things on the far bank
WL = 150                                                                         # waterline over there


# ================================================================================================= pictures
@art2d.cached
def note(rows, bg='#f4efe4', w=200, h=140, border=None, nails=False):
    """a plain sign: rows = (text, font, size, line, colour)"""
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=max(3, w // 60))
    if nails:
        for x, y in ((12, 12), (w - 13, 12), (12, h - 13), (w - 13, h - 13)):
            d.ellipse((x - 4, y - 4, x + 4, y + 4), fill='#6a5a50')
    for t, f, s, y, c in rows:
        d.text((w / 2, y), t, font=art2d.fit(d, t, f, w - 28, s), fill=c, anchor='mm')
    return im


@art2d.cached
def court(w=1040, h=250):
    """the banner on the emptied house"""
    im = Image.new('RGBA', (w, h), '#465360')
    d = ImageDraw.Draw(im)
    d.rectangle((0, h - 16, w, h), fill='#c8d0d4')
    d.text((34, 60), 'FUTURE HOME OF', font=art2d.fit(d, 'FUTURE HOME OF', CAPS, 560, 92), fill='#dfe6e8', anchor='lm')
    d.text((w - 34, 54), 'greyline', font=art2d.fit(d, 'greyline', 'Righteous-Regular.ttf', 330, 88), fill='#aab6bc', anchor='rm')
    d.text((w / 2, 162), 'CANAL COURT', font=art2d.fit(d, 'CANAL COURT', SLAB, w - 70, 130), fill='#f6f8f6', anchor='mm')
    return im


@art2d.cached
def false_window(w=240, h=300):
    """what somebody painted on the plywood: a window, a cat, geraniums"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((16, 12, w - 16, h - 60), 8, fill='#f6f0e0')
    d.rectangle((32, 28, w - 32, h - 76), fill='#7cc4d8')
    d.ellipse((130, 44, 176, 90), fill='#ffe070')
    d.polygon([(32, 28), (88, 28), (60, 130), (32, 190)], fill='#e8604a')
    d.polygon([(w - 32, 28), (w - 88, 28), (w - 60, 130), (w - 32, 190)], fill='#e8604a')
    d.rectangle((w / 2 - 5, 28, w / 2 + 5, h - 76), fill='#f6f0e0')
    d.ellipse((74, 150, 134, 226), fill='#2a2430'); d.ellipse((82, 116, 126, 160), fill='#2a2430')
    d.polygon([(84, 126), (86, 102), (102, 118)], fill='#2a2430'); d.polygon([(124, 126), (122, 102), (106, 118)], fill='#2a2430')
    d.ellipse((92, 132, 99, 140), fill='#ffe070'); d.ellipse((108, 132, 115, 140), fill='#ffe070')
    d.rectangle((12, h - 66, w - 12, h - 24), fill='#8a5a3a')
    for i in range(9):
        x = 26 + i * 23
        d.ellipse((x - 15, h - 92, x + 15, h - 60), fill='#4a9a50')
    for i in range(9):
        x, y = 26 + i * 23, h - 92 + (i % 3) * 8
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=('#f04a5a', '#ffd040', '#f8f0f4')[i % 3])
    return im


@art2d.cached
def bikelane(w=300, h=300):
    """worn arrow and two wheels on the boards"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = (246, 240, 224, 210)
    d.ellipse((20, 150, 110, 240), outline=c, width=13); d.ellipse((150, 150, 240, 240), outline=c, width=13)
    d.line([(65, 195), (100, 120), (175, 120), (195, 195)], fill=c, width=13); d.line([(100, 120), (125, 195), (175, 120)], fill=c, width=13)
    d.line([(90, 104), (118, 104)], fill=c, width=13); d.line([(172, 122), (164, 92), (196, 92)], fill=c, width=13)
    r = random.Random(3)
    for _ in range(420):
        x, y, q = r.uniform(0, w), r.uniform(0, h), r.uniform(1.5, 6)
        d.ellipse((x - q * 2, y - q * .6, x + q * 2, y + q * .6), fill=(0, 0, 0, 0))
    return im


# ================================================================================================= small helpers
def far(y=WL):
    """depth of the far waterline, depth of the house fronts, height of the street there"""
    d = D(y, wt._wz(core.K))
    return d, d + 3.4 * E_, wt._wz(core.K) + 1.35 * E_


def board(path, u, z, w, h, d, rot=0., c='#8a6a4c'):
    """a sign on a thin plate, facing the viewer (metres)"""
    g = G('board')
    g.box(X(u) - w / 2, X(u) + w / 2, d, d + .03, z - h / 2, z + h / 2, wood(c))
    if rot:
        g.v[:] = [(X(u) + (a - X(u)) * math.cos(rot) - (e - z) * math.sin(rot), b, z + (a - X(u)) * math.sin(rot) + (e - z) * math.cos(rot)) for a, b, e in g.v]
    g.build()
    card(path, X(u), z, w - .03, h - .03, y=d - .008, rot=rot, name='card sharp')


def duck(g, x, y, z, s=1., flip=False, c='#8a6a48', head='#2f7a50', sit=False):
    f, n0 = -1 if flip else 1, len(g.v)
    m = flat(c, .8)
    g.tube([(-.24, 0, .13), (-.16, 0, .09), (.02, 0, .08), (.15, 0, .11)], [.015, .07, .10, .06], m, 9)
    g.tube([(-.20, -.06, .12), (-.06, -.09, .11), (.08, -.07, .10)], [.012, .035, .02], flat(shade(c, -.22), .8), 6)
    if not sit:
        g.tube([(.13, 0, .11), (.17, 0, .20), (.18, 0, .25)], [.055, .038, .04], flat(head, .5), 8)
    g.lathe([(.040, 0), (.040, .014)], .172, 0, .175, flat('#f4f0e4', .6), 8)
    g.ball(.185, 0, .27, .052, flat(head, .5), 9)
    g.tube([(.225, 0, .265), (.30, 0, .25)], [.022, .014], flat('#e8a030', .5), 6)
    g.ball(.215, -.04, .285, .011, flat('#141018', .4), 5)
    g.v[n0:] = [(x + f * a * s, y + b * s, z + e * s) for a, b, e in g.v[n0:]]


def heron(g, x, d, z, s=1., flip=False):
    """a grey heron on one leg: the most patient angler of the canal"""
    f, n0 = -1 if flip else 1, len(g.v)
    gr, dk, wh, og = flat('#93a2b0', .8), flat('#33404e', .7), flat('#eef0ee', .8), flat('#d89a3a', .6)
    g.tube([(0, 0, 0), (.01, 0, .30), (-.01, 0, .52)], .013, og, 5)
    g.tube([(.02, 0, .52), (.12, .02, .42), (.03, .02, .36)], .011, og, 5)
    g.tube([(-.34, 0, .50), (-.20, 0, .56), (.0, 0, .64), (.13, 0, .74)], [.012, .07, .105, .06], gr, 9)
    g.tube([(-.38, -.05, .47), (-.18, -.09, .57), (.02, -.09, .66)], [.01, .045, .03], dk, 7)
    g.tube([(.12, 0, .73), (.20, 0, .84), (.13, 0, .95), (.12, 0, 1.06), (.18, 0, 1.13)], [.055, .036, .028, .026, .034], wh, 8)
    g.tube([(.18, 0, 1.13), (.25, 0, 1.12), (.46, 0, 1.08)], [.036, .022, .006], og, 6)
    g.tube([(.18, -.01, 1.155), (.02, -.01, 1.12)], [.018, .004], dk, 5)
    g.ball(.205, -.034, 1.14, .010, flat('#141018'), 5)
    g.v[n0:] = [(x + f * a * s, d + b * s, z + e * s) for a, b, e in g.v[n0:]]


# ================================================================================================= water and the two banks
def quay(K, u0, u1, tree=None):
    """a bare piece of the far quay: here the houses are built by hand"""
    d, df, zq = far()
    a, b, g = X(u0), X(u1 if u1 < K.W else K.W + 60), G('bare quay')
    wt.quay_wall(K, u0, u1, WL, 1.35 * E_, E_, rings=(u0 + 24, u0 + 70), ladders=(u0 + 45,))
    g.quadz(a, b, d + .02, df + 1.6, zq, cobble('#b0a494', .12, .085, .15, .3))
    g.quadz(a, b, df - .55, df + 1.6, zq + .015, slabs('#c0b4a2', .35, .5, .1))
    g.build()
    if tree:
        h = G('far tree noink')
        wt._tree(h, random.Random(3), X(tree), d + .62, zq, 2.1, E_)
        h.build()


def FEW(K):
    """share of the windows with a light in them"""
    return .07 if K.asleep else .12


def lights_on_water(K):
    """what has no lamp of its own in the far bank: the town behind the bridge, the boats, the lamps of our own quay"""
    z = -.8
    for u, l, w in ((792, 70, 8), (838, 92, 10), (884, 78, 8), (936, 100, 11), (1012, 96, 10), (1060, 74, 8), (1104, 88, 9)):      # the old town, seen through the arch
        wt.trail(u, WL + 1.5, WL + l, w, '#ffb450', z=z)
    wt.trail(972, 200, 251, 11, '#ff4a34', z=z, core_='#ffc0a0')                  # the barber's red lamp
    wt.trail(1408, 186, 202, 8, '#ff4a34', z=z, core_='#ffc0a0')                  # the trawler's
    wt.trail(212, 180, 202, 9, '#ffd078', z=z)                                    # the houseboat: somebody is up
    for u in (150, 1250, 1820):                                                    # the lamps of this quay, on the near water under the boards
        wt.trail(u, 356, 402, 13, '#ffb450', z=z)
    with grab() as o:                                                              # under the stone bridge the water sees no sky, only the dark houses behind it
        g = G('mirror dark')
        g.box(X(330), X(456), D(WL, z) + .9, D(WL, z) + 1., z, z + 6., flat('#1a3a48'))
        g.build()
    for q in o:
        q.visible_camera = q.visible_shadow = q.visible_diffuse = False
    wt.trail(396, 160, 200, 9, '#ffb450', z=z)
    wt.trail(960, 322, 402, 26, '#bfe8dc', a=.55, z=z, core_='#f4fff4')            # and the moon, under the bridge


def canal(K):
    if K.asleep:
        wt.surface(K, None, None, WL, 402, 'night', z=-.8, c='#12505c', deep='#07222f', glint='#8fd0c8', spark=.10, refl=.62, wave=.34, dull=((749, 34), (1148, 34)),
                   live=[(0, 1920, 153, 246), (0, 1920, 358, 388)])
        lights_on_water(K)
    else:
        wt.surface(K, None, None, WL, 402, 'canal', z=-.8, spark=.62, refl=.60, wave=.46, dull=((749, 34), (1148, 34)),       # at the mill and at the quay's end
                   live=[(0, 1920, 153, 246), (0, 1920, 358, 388)])
    wt.far_bank(K, 0, 338, WL, gaps=[(320, 460)], top=(8, 44), shops=('SAIL LOFT', 'TEA ROOM', 'ROOMS'), sofa=False, lit=FEW(K), water=.18, boats=.7)
    wt.far_bank(K, 448, 640, WL, gaps=[(380, 446)], top=(10, 40), shops=('BUTTONS',), sofa=False, lit=FEW(K), water=.3, boats=.7, trees=.5)
    # the old town behind the bridge is a picture layer: these shapes stand in for it in the mirror of the water
    with grab() as o:
        g, r, u = G('mirror houses'), random.Random(9), 736
        g.box(X(736), X(1160), D(WL, -.8) + .44, D(WL, -.8) + .47, -.8, -.8 + 1.35 * E_, stone('#8f877c', grime=.4))          # its quay goes on from bank to bank
        while u < 1175:
            w, h = r.uniform(24, 42), r.uniform(1.9, 3.3)
            g.box(X(u), X(u + w), D(WL, -.8) + .5, D(WL, -.8) + .7, -.8, h, flat(hexmix(r.choice(['#d89a80', '#e2be7c', '#92b4a4', '#c88078', '#e6d6b0', '#8aa6b4']), '#a8c4bc', .42), .8))
            for i in range(2):
                for j in range(3):
                    g.box(X(u + w * (.2 + .3 * j)), X(u + w * (.2 + .3 * j)) + .16, D(WL, -.8) + .48, D(WL, -.8) + .5, .1 + i * .9, .5 + i * .9, flat('#7a9098'))
            c = X(u + w / 2)
            g.slab([(X(u), h), (X(u + w), h), (c + .15, h + .55), (c - .15, h + .55)], D(WL, -.8) + .5, D(WL, -.8) + .7, flat('#b89a90', .8))
            u += w + (r.uniform(6, 14) if r.random() < .3 else 0)
        g.build()
    for q in o:
        q.visible_camera = q.visible_shadow = q.visible_diffuse = False
    wt.far_bank(K, 1150, 1474, WL, top=(20, 54), shops=('NET & TWINE', 'KITES'), sofa=False, lit=FEW(K), water=.18, boats=.7)
    dice = K.rng.getstate()                                                          # everything after this keeps its own
    h = G('quay end noink')                                                          # green hangs over the end of the quay, or it looks cut off
    d, _, zq = far()
    wt._tree(h, random.Random(6), X(1155), d + .62, zq, 1.7, E_)
    r = random.Random(8)
    for i in range(26):
        u = 1153 + 24 * r.random() ** 1.5
        h.leaves(X(u), d - .04, Z(134 + r.uniform(0, 13) * (1 - (u - 1153) / 30), d), .07, .07, leaf('#4a7a3c', '#86a850'), 7, .05)
    h.build()
    K.rng.setstate(dice)
    quay(K, 1474, 1564)
    quay(K, 1800, 1920, tree=1796)
    wt.far_bank(K, 1564, 1800, WL, gaps=[(1772, 2000)], top=(16, 54), shops=('SOUP', 'CLOGS'), sofa=False, lit=FEW(K), water=.18, boats=.7)
    wt.stone_bridge(K, 338, 448, WL, people=3)
    wt.flotsam(K, 0, 1920, 158, 186, 46)
    r, g, z = random.Random(5), G('lilies noink flat'), -.79
    for i in range(20):
        x, d, q, a = X(r.uniform(1226, 1330)), D(r.uniform(172, 192), z), r.uniform(.12, .24), r.uniform(0, 6.283)
        g.poly([(x, d, z + i * .0006)] + [(x + q * math.cos(a + t * .56), d + q * 1.3 * math.sin(a + t * .56), z + i * .0006) for t in range(11)], leaf('#4f9a58', '#8ab85a'))
        if i % 5 == 0:
            for t in range(7):
                g.ball(x + .05 * math.cos(t * .9), d + .05 * math.sin(t * .9), z + .06, .035, flat('#f8e4ec', .6), 6, rz=.055)
            g.ball(x, d - .02, z + .10, .025, flat('#f0c040'), 6)
    g.build()


def mill(K):
    """the mill whose wheel belongs to the ducks"""
    d, _, zq = far()
    wz = wt._wz(K)
    a, b, y, r = X(640), X(748), d - .10, random.Random(12)
    z = lambda l: Z(l, y)
    BR, WB, TR = brick('#a85a42', '#8a463a', '#cbb49a', w=.13, h=.05, grime=.5, bump=.4), paint('#efe2c4', .6, .4, .5, under='#8a7458'), stone('#dccfb4', grime=.4)
    g = G('mill')
    g.box(a - .05, b + .05, y - .05, y + .3, wz - .3, z(136), stone('#8f877c', blocks=(.34, .17)))
    g.box(a, b, y, y + .3, z(136), z(88), BR)
    for l in (136, 112, 88.5):
        g.box(a - .03, b + .03, y - .04, y, z(l) - .03, z(l) + .03, TR)
    n = 13                                                                        # weatherboards, stepping out a little
    for i in range(n):
        z0, z1 = z(88) + (z(54) - z(88)) * i / n, z(88) + (z(54) - z(88)) * (i + 1) / n
        g.box(a - .10, b + .10, y - .13 - .02, y + .3, z0, z1 - .008, WB, skip='k')
    ev, rd, rh = z(54) - .02, 1.35, 1.75                                           # roof: a long tiled slope towards us
    T = tiles('#b4583c', .11, .085, '#4a2a2a', .75, .4)
    P = lambda s, t: (a - .16 + (b - a + .32) * s, y - .30 + rd * t, ev + rh * t ** .82)
    g.sheet(lambda s, t: P(s, t), 8, 7, T, smooth=False)
    g.box(a - .18, b + .18, y - .34, y - .28, ev - .05, ev + .02, TR)
    g.tube([P(0, 1), P(1, 1)], .035, stone('#a8553c'), 6)
    for i in range(7):
        g.lathe([(.05, 0), (.02, .03), (.02, .05), (0, .06)], a + (b - a) * i / 6, y - .30 + rd, ev + rh + .02, stone('#a8553c'), 8)
    for sd, x in ((-1, a - .165), (1, b + .165)):
        g.tube([P(0 if sd < 0 else 1, t / 6) for t in range(7)], .028, TR, 5)
    # the hoist house in the middle of the roof
    c, w, y1 = X(686), .36, y - .52
    g.box(c - w, c + w, y1, y + .8, ev - .02, ev + .78, WB, skip='kb')
    g.slab([(c - w - .07, ev + .74), (c + w + .07, ev + .74), (c, ev + 1.22)], y1 - .05, y + 1.0, T)
    g.quad(c - .22, c + .22, ev + .08, ev + .64, y1 - .006, flat('#2a2028'))
    for sd in (-1, 1):
        g.box(c + sd * .33 - .11, c + sd * .33 + .11, y1 - .05, y1 - .02, ev + .06, ev + .66, paint('#2f6a64', .5, .4, .4))
    g.box(c - .03, c + .03, y1 - .42, y1 + .1, ev + .80, ev + .86, wood('#6a4a34'))
    # windows
    fr, col = paint('#f4eee0', .5, .3, .3), [X(u) for u in (660, 686)]
    for i, x in enumerate(col):
        for j, l in enumerate((131, 108)):
            wt._window(g, r, E_, x, z(l), .30, .44, y, fr, TR, (i + j) % 2 and not K.asleep)
            for t in range(5):
                q = math.pi * (t + .5) / 5
                g.box(x + .21 * math.cos(q) - .035, x + .21 * math.cos(q) + .035, y - .02, y, z(l) + .47 + .06 * math.sin(q), z(l) + .53 + .06 * math.sin(q), TR)
    for x in (X(652), X(722)):
        wt._window(g, r, E_, x, z(63), .26, .24, y - .15, fr, TR, 0)
    g.box(X(712), X(742), y - .012, y, z(110), z(92), flat('#3a2a2a'))               # the bricked-up shaft door above the wheel
    g.build()
    text('MILL CUT FLOUR', (a + b) / 2, z(76), .40, flat('#a83c2c', .8), SLAB, y=y - .155, ext=.004, bev=0, width=(b - a) * .90, name='t sharp')
    with grab() as o:                                                             # a sack that nobody lets down any more
        g = G('sack')
        g.tube([(c, y1 - .36, ev + .80), (c, y1 - .36, ev + .30)], .008, wt.manila(), 4)
        g.tube([(c, y1 - .36, ev + .32), (c, y1 - .36, ev + .22), (c, y1 - .36, ev + .02), (c, y1 - .36, ev - .10)], [.03, .11, .13, .09], cloth('#d8c49a'), 9)
        g.build()
    K.sprite('sack', 'sway', U(c), SY(ev + .80, y1 - .36), o, amp=2.6, speed=.7)
    # the wheel, stopped, green, inhabited
    foam, wt.foam = wt.foam, lambda *a, **k: None                                   # it stands still: no foam at its foot
    wt.mill_wheel(K, 727, 127, .96, .40, d=y - .42)
    wt.foam = foam
    for q in bpy.data.objects:                                                     # and no splashing
        if q.name.startswith('mill water'):
            q.hide_render = True
    g, h, yy = G('ducks'), G('mill green noink'), y - .42
    hz = Z(127, yy)
    top = hz + .96
    g.lathe([(.10, .0), (.20, .05), (.22, .12), (.17, .09), (0, .06)], X(727), yy, top - .02, wt.straw() if hasattr(wt, 'straw') else flat('#c8a860'), 12)
    duck(g, X(727) + .02, yy, top + .05, .95, c='#8a6a48', head='#8a6a48')
    for i, (q, zz) in enumerate(((-.36, .87), (.33, .885))):
        duck(g, X(727) + q, yy - .1, hz + zz, .5, i == 1, c='#e8c850', head='#e8c850')
    for i in range(3):
        duck(g, X(686) + .32 * i, d - .75 + .06 * i, wz - .02, .5 if i else .95, True, c='#e8c850' if i else '#8f8478', head='#e8c850' if i else '#2f7a50')
    for q in range(16):
        t = q * .393 + .2
        h.leaves(X(727) + .84 * math.cos(t), yy - .22, hz + .84 * math.sin(t) - .06, .08, .12, leaf('#4a7a3c', '#86a850'), 7, .05)
    st.ivy(h, 639, 651, 96, 148, d=y - .01, n=120)
    g.build()
    h.build()
    board(note((('DO NOT START', CAPS, 78, 46, '#f8f0dc'), ('DUCKS', BOLD, 96, 122, '#ffe070')), '#a8382e', 330, 180, CREAM), 678, Z(146.0, y - .1) + .34, 1.28, .66, y - .14)


def canal_court(K):
    """the house greyline has emptied, and what the street does with it"""
    d, df, zq = far()
    u0, u1, top, r = 1479, 1559, 26, random.Random(41)
    x, W, H = X((u0 + u1) / 2), (u1 - u0) / 28., Z(26, df) - zq
    g = G('canal court')
    wt.canal_house(g, x, random.Random(8), E_, df, u1 - u0, top, zq, 'cornice', '#b8b4aa', lit=0., shutters=None, door=False, mat=stone('#b9b5ac', grime=1.), balcony=False, roof=tar())
    body = H - min(H * .42, W * .16)
    n = max(1, round((body - 1.12) / .96))
    fh = (body - 1.12) / n
    ply = [wood(c, rough=.8, grime=.2) for c in ('#e0c494', '#d6b684', '#e6cc9e')]
    for i in range(n):
        for j in range(4):
            xx, z0 = x - W * .45 + W * .9 / 4 * (j + .5), zq + 1.12 + i * fh + fh * .20
            q = r.uniform(-.03, .03)
            g.box(xx - .24 + q, xx + .24 + q, df - .09, df - .06, z0 - .05, z0 + fh * .66, ply[(i + j) % 3])
            for sx in (-.2, .2):
                g.ball(xx + q + sx, df - .092, z0 + fh * .58, .010, flat('#5a5048'), 5)
            if (i, j) == (n - 1, 2):
                spot = (xx + q, z0 + fh * .30, .42, fh * .66)
    g.box(x - W * .46, x + W * .46, df - .08, df - .05, zq, zq + .80, wood('#dcbf8e', rough=.8, grime=.25, along='z'))      # hoarding over the ground floor
    for i in range(9):
        q = x - W * .46 + W * .92 * i / 8
        g.box(q - .012, q + .012, df - .085, df - .08, zq, zq + .80, flat('#8a7450'))
    g.build()
    card(false_window(), spot[0], spot[1], spot[2], spot[3], y=df - .098, name='card sharp')
    zb = zq + 1.05
    g = G('banner frame')
    g.box(x - 1.36, x + 1.36, df - .13, df - .10, zb - .33, zb + .33, flat('#c8d0d4'))
    g.build()
    card(court(), x, zb, 2.66, .62, y=df - .138, name='card sharp')
    for i, xx in enumerate((-.85, .15, .95)):
        card(note((('NOTICE', CAPS, 60, 34, '#5a6670'), ('------', CAPS, 50, 80, '#98a4aa'), ('------', CAPS, 50, 110, '#98a4aa')), '#fbfbf6', 130, 160), x + xx, zq + .52, .20, .26, y=df - .092, rot=(-.03, .05, -.02)[i])
    text('NOT YET', x - .36, zq + .47, .22, flat('#c8302e', .8), HAND, y=df - .095, ext=.002, bev=0, rot=.06, name='t sharp noink')
    # survey posts on the quay
    g = G('survey')
    for i, u in enumerate((1486, 1519, 1552)):
        g.box(X(u) - .022, X(u) + .022, d + .30, d + .34, zq, zq + .62, paint('#f4f2ea', .5, .2, .2))
        g.box(X(u) - .024, X(u) + .024, d + .295, d + .345, zq + .46, zq + .54, flat('#e8602c'))
    for p, q in ((1486, 1519), (1519, 1552)):
        g.wire((X(p), d + .29, zq + .50), (X(q), d + .29, zq + .50), .05, .012, flat('#8a949c'))
    g.build()
    # the neighbour's washing goes right across it
    zl, y = Z(60, df - .42), df - .42
    a_, b_ = X(1566), X(1476)
    g = G('line2 noink')
    g.wire((a_, y, zl), (b_, y, zl), .10, .009, flat('#e8e0d0'))
    for q in (a_, b_):
        g.tube([(q, df, zl + .04), (q, y, zl)], .012, iron(), 5)
    g.build()
    for i, (k, c) in enumerate((('sheet', '#f6f0e2'), ('shirt', '#d8503c'), ('trousers', '#3a6a9a'), ('sock', '#e8b83a'), ('dress', '#4a9a7a'), ('towel', '#f0a04a'))):
        t = (i + .7) / 6.4
        xx, zz = a_ + (b_ - a_) * t, zl - .40 * t * (1 - t)
        with grab() as o:
            g = G('garment noink')
            garment(g, 0, 0, 0, k, c)
            g.v[:] = [(xx + p * .56, y + q * .56, zz + s * .56) for p, q, s in g.v]
            g.build()
        K.sprite(f'court_wash{i}', 'sway', U(xx), SY(zz, y), o, amp=[2.6, 4.6, 4, 6.4, 3.6, 4.4][i], speed=.85 + .12 * (i % 4))


def boatyard(K):
    """BOATS MENDED. The one on the trestles has been waiting since 1979"""
    d, df, zq = far()
    x0, x1, zt = X(1812), X(1886), zq + 1.62
    g = G('boat shed')
    T = paint('#4f8a94', .6, .5, .5, under='#8a7a60')
    g.holes(x0, x1, zq, zt, [(x0 + .30, x0 + 1.62, zq, zq + 1.05)], df, df + .10, T)
    for i in range(12):
        q = x0 + (x1 - x0) * i / 11
        if not x0 + .25 < q < x0 + 1.67:
            g.box(q - .015, q + .015, df - .012, df, zq, zt, paint('#437a84', .6, .4, .4))
    g.box(x0 + .1, x1 - .1, df + 1.0, df + 1.05, zq, zt, flat('#6a5040'))
    g.box(x0 + .1, x1 - .1, df + .1, df + 1.0, zq + .0, zq + .01, wood('#8a6a4a'))
    g.poly([(x0 - .12, df - .16, zt - .04), (x1 + .12, df - .16, zt - .04), (x1 + .12, df + 1.1, zt + .80), (x0 - .12, df + 1.1, zt + .80)], corrugated('#b05a44', .10, .6, .6))
    for i in range(3):
        g.box(x0 + .42 + i * .40, x0 + .46 + i * .40, df + .94, df + .99, zq + .35, zq + .95, flat(('#d8a83a', '#c8503c', '#3a7a8a')[i]))
    g.box(x0 + 1.9, x0 + 2.35, df - .02, df, zq + .62, zq + .98, emit('#ffd890', 1.2, .8) if not K.asleep else flat('#26394a', .2, .5))
    g.box(x0 + 2.11, x0 + 2.14, df - .03, df - .02, zq + .62, zq + .98, flat(CREAM))
    g.build()
    light('POINT', (x0 + .95, df + .5, zq + .9), 2 if K.asleep else 14, '#ffd090', .12).visible_glossy = False
    board(note((('BOATS MENDED', SLAB, 62, 48, '#1f4a58'),), CREAM, 420, 96, '#1f4a58'), 1846, zq + 1.33, 1.9, .40, df - .06)
    g = G('trestles')
    xb, yb = X(1888), d + .95
    for sd in (-1, 1):
        for q in (-.10, .10):
            g.tube([(xb + sd * .5 + q, yb, zq), (xb + sd * .5, yb, zq + .34)], .022, wood('#b08a58'), 5)
    g.build()
    wt.rowboat(K, 1888, SY(zq + .34, yb - .35), '#e0a03c', '#c8503c', None, oars=False, k=.46, z=zq + .34)
    board(note((('SINCE 1979', HAND, 70, 50, '#2a2430'),), '#f0e2bc', 260, 96), 1888, zq + .22, .66, .24, yb - .5, -.04)


# ================================================================================================= boats
def boats(K):
    """without wind (at night) only the trawler and the barber move"""
    wt.houseboat(K, 236, 178, '#4a8a80', k=.48, name=None if K.asleep else 'home', lit=.3 if K.asleep else .5)
    wt.swans(K, 634, 184, 3, .86, name='swans', to=(24, 1), period=40.)
    wt.fishing_boat(K, 1394, 184, 'TWO SISTERS', '#2c6a90', '#e8b040', k=.60, name='sisters', how='rock', lit=K.asleep)
    wt.barge(K, 1676, 184, 'cloth', 'PLAIN JANE', '#3a5a8a', '#e09a38', k=.60, name=None if K.asleep else 'jane', how='rock', seller=not K.asleep)
    wt.rowboat(K, 120, 199, '#3a7a8a', label='No 4', k=.84, name=None if K.asleep else 'row4', how='rock')
    wt.rowboat(K, 496, 197, '#c8885a', CREAM, 'PATIENCE', cover=True, k=.80)
    barber(K)


def guest():
    """after midnight the chair is taken by the only customer who can sit still; the red lantern on the canopy was left on for him"""
    g = G('heron in the chair')
    heron(g, -.02, .04, .52, 1.25)
    g.tube([(.62, -.60, 2.34), (.62, -.60, 2.16)], .010, iron(), 4)
    g.lathe([(.05, .15), (.12, .10), (.15, 0), (.12, -.10), (.05, -.15)], .62, -.60, 2.02, emit('#ff4a2c', 4, 2.4), 16)
    for z in (.16, -.16):
        g.lathe([(.055, .02), (.055, -.02), (0, -.02)], .62, -.60, 2.02 + z, brass(), 12)
    g.build()
    light('POINT', (.50, -.75, 1.85), 40, '#ff7a50', .12)


def barber(K):
    """the floating barber: shaves on calm days only"""
    k, u, y, wz = .84, 969, 209, wt._wz(K)
    o = list(wt.rowboat(K, u, y, '#2f6a80', '#e8b040', 'CLOSE SHAVE', L=3.9, oars=False, k=k))
    with grab() as q:
        g = G('barber')
        P, S = paint('#e8e0cc', .4, .2, .3), metal('#c8d0d4', .2, 0, .2)
        for x in (-1.25, 1.05):
            for yy in (-.36, .40):
                g.tube([(x, yy, .25), (x, yy, 2.42)], .026, P, 7)
        n = 10
        for i in range(n):                                                        # striped canopy with a scalloped edge
            a, b = -1.42 + 2.64 * i / n, -1.42 + 2.64 * (i + 1) / n
            m = cloth('#c8362e' if i % 2 else '#f6efe0')
            g.poly([(a, -.62, 2.36), (b, -.62, 2.36), (b, .0, 2.60), (a, .0, 2.60)], m)
            g.poly([(a, .0, 2.60), (b, .0, 2.60), (b, .60, 2.36), (a, .60, 2.36)], m)
            g.poly([(a, -.625, 2.36), (a + .02, -.625, 2.24), ((a + b) / 2, -.625, 2.19), (b - .02, -.625, 2.24), (b, -.625, 2.36)][::1], m)
        g.lathe([(.20, 0), (.05, .05), (.05, .30)], -.05, .05, .16, S, 12)             # the chair
        R_ = paint('#8a2430', .35, .1, .3)
        g.box(-.30, .20, -.16, .26, .44, .54, R_); g.box(-.36, -.26, -.14, .24, .50, 1.02, R_)
        for i in range(5):                                                        # the pole, on the bow
            g.lathe([(.062, 0), (.062, .10)], 1.30, -.1, .62 + i * .10, flat(('#f6f0e4', '#c8302e', '#f6f0e4', '#2c5aa0', '#f6f0e4')[i], .4), 12)
        g.lathe([(.05, -.30), (.05, 0), (.08, .0), (.08, .03)], 1.30, -.1, .60, brass(), 12)
        g.lathe([(.08, 0), (.08, .03), (.05, .08), (0, .10)], 1.30, -.1, 1.13, brass(), 12)
        g.box(.72, .76, -.30, .10, .55, .60, S)
        g.lathe([(.15, 0), (.15, .02), (0, .02)], -1.05, -.40, 1.30, S, 18, 'y')           # mirror
        g.build()
        if K.asleep:
            guest()
        else:
            person('townc', -.06, .02, .02, 'idle', 0, False, .35, dress=4)
            person('towna', .56, .06, .22, 'talk', 1, True, .35, dress=2)
        g = G('cape')                                                             # white cape, only the head looks out
        g.sheet(lambda s, t: (-.06 + (.10 + .24 * t ** .7) * math.cos(math.pi * (1 + s)) + .10 * t, .0 + (.10 + .20 * t) * math.sin(math.pi * (1 + s)) - .05, 1.40 - .78 * t + .02 * math.sin(s * 22) * t), 22, 7, cloth('#f4f2ec'))
        if not K.asleep:
            g.build()
        g = G('barber sign')
        g.box(-1.16, .96, -.66, -.62, 2.50, 3.06, paint('#1f3a4a', .4, .2, .3))
        g.build()
        card(note((('FLOATING BARBER', SLAB, 70, 54, '#ffe6a0'), ('CALM DAYS ONLY', CAPS, 62, 118, '#f8f2e2')), '#1f3a4a', 580, 160, None), -.10, 2.78, 2.08, .54, y=-.668, name='card sharp')
    wt._put(q, X(u), D(y, wz) + .58 * k, wz, k)
    wt.rock(K, 'barber', u, y, o + list(q), tilt=1.5, frames=6, fps=4, low=8)


# ================================================================================================= Mill Cut Bridge
def bridge(K):
    wt.iron_bridge(K, 760, 1160, 252, 316, c=RED, deck='#c0a078')
    d = D(252) + .04
    g = G('locks')
    wt.padlocks(g, 934, 986, 1.0, d - .06, 16)
    g.build()
    # a kite, lost in spring
    x, y, z = X(1052), D(252) - .12, Z(111, D(252) - .12)
    g = G('kite string noink')
    g.wire((X(1046), y, z + .25), (X(1078), y, Z(133, y)), .18, .008, flat('#f4f0e4'))
    g.build()
    with grab() as o:
        g = G('kite')
        for i, (p, q, c) in enumerate((((0, .46), (.32, .10), '#f0c040'), ((.32, .10), (0, -.52), '#3a9a8a'), ((0, -.52), (-.32, .10), '#f0c040'), ((-.32, .10), (0, .46), '#3a9a8a'))):
            g.poly([(x, y, z), (x + p[0], y, z + p[1]), (x + q[0], y, z + q[1])][::-1], cloth(c))
        g.tube([(x, y - .01, z + .46), (x, y - .01, z - .52)], .012, wood('#8a6a4a'), 5); g.tube([(x - .32, y - .01, z + .10), (x + .32, y - .01, z + .10)], .012, wood('#8a6a4a'), 5)
        g.tube([(x, y, z - .52), (x + .10, y, z - .75), (x - .04, y, z - .98), (x + .08, y, z - 1.2)], .008, flat('#f4f0e4'), 4)
        for i, (dx, dz) in enumerate(((.09, -.72), (-.01, -.92), (.05, -1.14))):
            for sd in (-1, 1):
                g.poly([(x + dx, y - .01, z + dz), (x + dx + sd * .10, y - .01, z + dz + .05), (x + dx + sd * .10, y - .01, z + dz - .05)][::sd], cloth('#e8503c'))
        g.build()
    K.sprite('kite', 'sway', U(x), SY(z + .46, y), o, amp=7, speed=.8)


# ================================================================================================= the quay and the boardwalk
def sails(K):
    """boats lie at our side of the pier, below the picture: only the shadows of their masts and sails are seen, long and soft on the boards"""
    if K.asleep:                                                                   # no sun, no shadows
        return
    d, m = D(374), cloth('#b8b0a0')
    with grab() as o:
        g = G('sail shadows noink')
        for u, h, w in ((40, 11.5, 3.6), (400, 9., 0), (600, 12.5, 3.0), (1105, 10., 0), (1240, 12., 3.8), (1560, 9.5, 0), (1700, 11., 3.2)):
            x = X(u)
            g.tube([(x, d, -.6), (x, d, h + .6)], .10, m, 6)
            if w:
                g.sheet(lambda s, t, x=x, h=h, w=w: (x + .15 + (w * (1 - t) ** .85) * s, d, .8 + (h - .8) * t), 6, 10, m)
                g.sheet(lambda s, t, x=x, h=h, w=w: (x - .3 - (w * .6 * (1 - t)) * s, d + .02, .7 + (h * .82 - .7) * t), 6, 10, m)
            else:
                g.tube([(x - 1.1, d, h * .72), (x + 1.1, d, h * .72)], .07, m, 6)
        g.build()
    for q in o:
        q.visible_camera = q.visible_glossy = q.visible_diffuse = False


def boardwalk(u0, u1):
    """long planks, each seven units deep on the screen: soft enough to fight on. The light ones have been replaced"""
    r = random.Random(int(u0) + 5)
    a, b = X(-70 if u0 <= 0 else u0), X(1990 if u1 >= 1920 else u1)
    ms = [wood(c, rough=.75, grime=.35, tone=.12) for c in ('#b49a7a', '#ae9476', '#ba9f7e', '#ab9274')]
    new = wood('#ceb488', rough=.75, grime=.2, tone=.1)
    g, d0, n = G('boardwalk'), D(345), 16
    g.box(a, b, d0, 0, -.12, -.045, flat('#6e5844', .9))
    w = -d0 / n
    for i in range(n):
        x = a - r.uniform(0, 4)
        while x < b:
            L = r.uniform(3.4, 6.4)
            p, q = max(a, x), min(b, x + L)
            if q - p > .3:
                m = new if r.random() < .04 else r.choice(ms)
                g.box(p + .007, q - .007, d0 + w * i + .022, d0 + w * (i + 1) - .022, -.07, r.uniform(-.003, .003), m, skip='kb')
            x += L
    g.build()


def ground(K):
    for u0, u1, sd in ((0, 760, 1), (1160, 1920, -1)):
        boardwalk(u0, u1)
        wt.pier(K, u0, u1, 344.6, 346, 0., '#a88a68', piles=2.3, along='x', heads=False)
        wt.coping(K, u0, u1, 202, 214, '#b8ac98', rings=[u for u in (118, 402, 620, 1300, 1580, 1760) if u0 < u < u1])
        wt.quay_side(K, 760 if sd > 0 else 1160, 202, 252, side=sd)
        wt.quay_side(K, 760 if sd > 0 else 1160, 316, 346, side=sd)
    wt.railing(K, 0, 760, 214, gaps=((262, 316),), buoy=(404,))
    wt.railing(K, 1160, 1920, 214, gaps=((1164, 1222), (1296, 1346), (1696, 1744)))
    g = G('hatches noink')                                                         # wet boards where somebody has poured out a bucket
    g.build()
    floor_card(bikelane(), X(1492), D(322), 1.5, 4.4, fade=.35)
    st.chalk(K, 'hopscotch', 1398, 268, 66, 20, '#f4ecd8')
    for u, y, w, h in ((612, 232, 40, 7), (1452, 234, 34, 6), (226, 318, 40, 8)):
        st.puddle(K, u, y, w, h, z=0., tint='#7fb0b0')
    st.litter(K, 0, 750, 10, ('wall',), low=False)
    st.litter(K, 1170, 1920, 10, ('wall',), low=False)


def walk_left(K):
    # notice board of the boat hire
    g = G('hire')
    for u in (22, 88):
        g.box(X(u) - .05, X(u) + .05, .02, .12, 0, 1.92, wood('#7a5a40', along='z'))
    g.box(X(18), X(92), .0, .03, .72, 1.78, wood('#a87e52'))
    g.box(X(16), X(94), -.10, .16, 1.90, 1.95, wood('#7a5a40'))
    g.prism([(-.14, 1.95), (.20, 1.95), (.03, 2.12)], X(15), X(95), tiles('#a8553c', .12, .09, '#4a2a2a', .7, .4))
    g.build()
    card(note((('BOATS BY', SLAB, 60, 40, '#f8f0dc'), ('THE HOUR', SLAB, 60, 96, '#f8f0dc'), ('BAILING CUP FREE', CAPS, 40, 146, '#ffe070')), '#1f6a68', 270, 180, CREAM), X(74), 1.27, 1.10, .84, y=-.012, name='card sharp')
    if K.state != 'eli_gone_a':
        card(art2d.poster('missing'), X(49), 1.24, .40, .56, y=-.014, rot=.03, fade=.1)
    card(note((('LOST', CAPS, 60, 34, '#a83a2c'), ('ONE OAR', CAPS, 44, 82, INK), ('ASK No 4', CAPS, 40, 122, INK)), '#f6eccc', 150, 150), X(29), 1.22, .36, .40, y=-.013, rot=-.05)
    g = G('left things')
    for i, (u, a) in enumerate(((96, .1), (101, .16), (107, .05))):                      # oars against the rail
        wt.oar(g, X(u), -.06, .0, X(u) + a, 1.95, ('#c8503c', '#e8b040', '#3a7a8a')[i], .06)
    wt.lifebuoy(K, 196)
    a = wt.bollard(g, 254, 213, 'iron')
    wt.rope(g, a, (X(246), D(186, -.5), -.45), .1)
    wt.rope_coil(g, X(330), -.10)
    pottery(g, X(268), -.10, 0, .17, 'flowers'); pottery(g, X(259), -.12, 0, .13, 'bush')
    card(note((('HOUSE BARGE', CAPS, 50, 34, INK), ('NO BELL. SHOUT', CAPS, 60, 86, '#a83a2c')), '#f6eccc', 250, 124), X(268), 1.06, .84, .42, y=-.012)
    g.box(X(268) - .02, X(268) + .02, .0, .03, 0, 1.2, wood('#7a5a40'))
    wt.net_rack(K, 440, 60, 216, 1.9, name=None if K.asleep else 'nets')
    wt.pot_stack(g, 368, 217, 3)
    # Sal's place: bench, rods, bucket; a heron fishes there, too
    W = wood('#8a6440')
    for x in (X(490), X(528)):
        g.box(x - .04, x + .04, -.36, .0, 0, .44, iron())
        g.box(x - .03, x + .03, -.02, .03, .44, .92, iron())
    for i in range(3):
        g.box(X(484), X(534), -.38 + i * .13, -.27 + i * .13, .44, .475, W)
        g.box(X(484), X(534), -.03, .0, .56 + i * .13, .66 + i * .13, W)
    g.lathe([(.05, 0), (.05, .22), (.035, .24), (.035, .28), (0, .28)], X(490), -.24, .475, paint('#2f7a5a', .3, .2, .3), 12)
    st.cat(g, 520, -.20, .475, '#e8a04a')
    wt.fishing_rods(K, 552, 214, 2, name='rods', stool=True)
    st.bike(g, 706, 217, .12, '#3a8a9a')
    wt.basket(g, X(738), -.10, 0, .17, .20, 'apples')
    g.build()


def hut(K):
    """where the bridge keeper keeps the rules"""
    u0, u1, z0, z1, dp = 1174, 1216, 0., 2.42, 1.3
    x0, x1 = X(u0), X(u1)
    B, T, C = paint('#f0e4c8', .5, .4, .5, under='#8a7a60'), paint('#2f6a78', .45, .4, .4), '#f0e4c8'
    g = G('hut')
    win = (X(1181), X(1209), .98, 1.86)
    g.holes(x0, x1, z0, z1, [win], 0, .08, B)
    for i in range(1, 9):                                                         # upright boards
        x = x0 + (x1 - x0) * i / 9
        for a, b in ((z0, win[2] - .08), (win[3] + .06, z1)):
            g.box(x - .012, x + .012, -.012, .0, a, b, paint(shade(C, -.12), .5, .3, .4))
    g.box(x0 + .06, x1 - .06, -.024, .0, 0, .22, T)
    for x in (x0, x1):
        g.box(x - .05, x + .05, -.03, .05, 0, z1, T)
    a, b, c, e = win
    for p in ((a - .06, b + .06, c - .06, c), (a - .06, b + .06, e, e + .06), (a - .06, a, c, e), (b, b + .06, c, e), ((a + b) / 2 - .02, (a + b) / 2 + .02, c, e)):
        g.box(p[0], p[1], -.03, .05, p[2], p[3], T)
    g.box(a - .10, b + .10, -.16, .02, c - .11, c - .06, wood('#a87e52'))
    g.box(x0 + .02, x1 - .02, dp - .03, dp, 0, z1, paint('#c89a68', .7, .2, .4))
    for x in (x0 + .01, x1 - .04):
        g.box(x, x + .03, .09, dp, 0, z1, paint('#b88a5c', .7, .2, .4))
    g.box(x0 - .01, x1 + .01, .1, dp, z1 - .02, z1, flat('#7a5a44'))
    for i in range(4):                                                            # keys on the back wall
        g.box(X(1184 + i * 4), X(1184 + i * 4) + .03, dp - .05, dp - .03, 1.86, 2.0, brass())
    wt.clock_(g, X(1204), dp - .05, 1.98, .11)
    g.slab([(x0 - .16, z1), (x1 + .16, z1), (x1 - .25, z1 + .56), (x0 + .25, z1 + .56)], -.16, .9, tiles('#a8553c', .13, .10, '#4a2a2a', .7, .4))
    g.lathe([(.055, 0), (.055, .5), (.10, .52), (0, .62)], x1 - .35, .4, z1 + .35, flat('#2a2630', .5, .5), 10)
    # the wheel that closes the gates
    xw, zw = X(1167), .82
    g.build()
    light('POINT', ((x0 + x1) / 2, .5, 2.2), 6 if K.asleep else 26, '#ffd090', .1)
    if not K.asleep:
        living('keeper', 'townb', X(1191), .62, -.02, 'talk', 4, 3.5, clip=(1181, 1209, 164, 189), wait=[5, 12], dress=7)
    board(note((('NO JUMPING IN', CAPS, 62, 46, CREAM), ('PROPOSALS:', CAPS, 70, 104, '#ffd070'), ('MIDDLE ONLY', CAPS, 70, 162, '#ffd070')), '#1f3a4a', 290, 196), 1195, .435, 1.20, .81, -.06)
    if K.state != 'eli_gone_b':
        board(art2d.poster('missing'), 1228, 1.12, .43, .59, .02, .02)
    g = G('hut post')
    g.box(X(1228) - .03, X(1228) + .03, .05, .10, 0, 1.5, wood('#7a5a40', along='z'))
    pottery(g, X(1188), -.10, c - .06, .09, 'flowers'); pottery(g, X(1203), -.10, c - .06, .08, 'flowers')
    g.build()
    wt.flag(K, 1213, 118, .72, .44, '#e8b040', '#2f6a78', 'stripes', name='hut_flag', d=.4)
    g = G('flag pole')
    g.tube([(X(1213), .42, z1 + .2), (X(1213), .42, Z(114, .42))], .018, P_WHITE(), 6)
    g.build()


def P_WHITE():
    return paint('#f4f0e4', .4, .2, .3)


def walk_right(K):
    g = G('right things')
    # what the keeper's magnet has brought up
    n0 = len(g.v)
    st.bike(g, 1420, 217, .16, '#8a5a3a', basket=False)
    st.tvset(g, X(1456), -.12, 0, .46)
    g.lathe([(.05, 0), (.03, .05), (.022, .5), (.06, .62), (.16, .72), (.165, .73), (.14, .72), (0, .62)], X(1472), -.08, .02, brass(), 14)       # half a trumpet
    g.box(X(1440) - .05, X(1440) + .05, -.26, -.06, 0, .10, rubber()); g.lathe([(.055, 0), (.06, .26), (.04, .26)], X(1440), -.08, .08, rubber(), 10)
    h = G('weed noink')
    for u, z in ((1410, .55), (1428, .62), (1452, .5), (1460, .44), (1471, .5)):
        for i in range(5):
            x = X(u) + (i - 2) * .035
            h.tube([(x, -.20, z), (x + .01, -.22, z - .16), (x - .015, -.21, z - .30 - .05 * (i % 2))], .009, flat('#3f7a48' if i % 2 else '#5a8a3c'), 4)
    h.build()
    board(note((('FOUND IN CANAL', CAPS, 60, 40, INK), ('YOURS?', HAND, 78, 104, '#a83a2c')), '#f6eccc', 270, 150), 1434, 1.16, .96, .52, -.02, -.02)
    g.box(X(1434) - .03, X(1434) + .03, .02, .07, 0, .95, wood('#7a5a40', along='z'))
    d, wz = D(198, -.8), wt._wz(K)
    wt.pile(g, X(1302), d, wz - .3, -.10, .13, 'white', wl=wz)
    heron(g, X(1302), d, -.02, 1.02)
    for u, y in ((1306, 213), (1706, 213)):
        wt.ladder(g, u, D(202, .1) + .02, 0, 1.2)
    wt.rope_coil(g, X(1340), -.12)
    wt.pot_stack(g, 1510, 217, 6)
    wt.anchor(g, 1572, 217)
    wt.float_bunch(g, X(1536), -.03, .98, 7)
    st.crates(g, 1636, 218, 2, ('#3a6aa8', '#d8a83a'), fill='bottles')
    pottery(g, X(1658), -.10, 0, .16, 'flowers'); pottery(g, X(1668), -.10, 0, .12, 'fern')
    wt.winch(g, 1868, 217)
    # way to the pier
    g.box(X(1898) - .04, X(1898) + .04, .02, .09, 0, 1.75, wood('#7a5a40', along='z'))
    g.build()
    wt.tide_board(K, 1775, 218)
    card_ = note((('TO THE PIER', SLAB, 58, 50, '#f8f0dc'),), TEAL, 330, 100, CREAM)
    board(card_, 1892, 1.50, 1.36, .40, .0, 0.)
    g = G('gulls')
    wt.gull(g, X(1884), .02, 1.70, pose='look')
    wt.gull(g, X(1262), .02, 1.02, flip=True, pose='sleep')
    wt.gull(g, X(330), .02, 1.02)
    g.build()


# ================================================================================================= between us and the fight
def front(K):
    d = D(384)

    def piece(name, at, fn, **k):
        with grab() as o:
            g = G('fg ' + name)
            fn(g)
            g.build()
        K.front(name, at, o, **k)

    def piles(us, hs, bird=None):
        def f(g):
            for i, (u, h) in enumerate(zip(us, hs)):
                wt.pile(g, X(u), d + .1 * i, -.8, h, .17, 'white')
            for p, q, a, b in zip(us, us[1:], hs, hs[1:]):
                wt.rope(g, (X(p), d - .1, a - .3), (X(q), d, b - .3), .28, .04)
            if bird is not None:
                wt.gull(g, X(us[bird]), d + .1 * bird, hs[bird] + .06, pose='look', s=1.5)
        return f

    def reed(g):
        r = random.Random(6)
        for i in range(34):
            x, h, l = X(596) + r.uniform(0, 2.4), r.uniform(.8, 1.6), r.uniform(-.25, .3)
            g.tube([(x, d, -.3), (x + l * .3, d, h * .6), (x + l, d + .02, h)], [.022, .018, .004], leaf('#4a7a44', '#8aa050'), 4)
            if i % 5 == 0:
                g.lathe([(.0, 0), (.045, .03), (.045, .26), (0, .30)], x + l * .8, d - .02, h - .05, flat('#6a4630'), 8)

    def pots(g):
        for i, (u, z) in enumerate(((1356, 0), (1378, 0), (1366, .40))):
            wt.lobster_pot(g, X(u), d + .02 * i, z + .42, .78, .5, .44)
        wt.float_bunch(g, X(1398), d - .2, 1.25, 6, 1.5)
        g.box(X(1336), X(1412), d - .35, d + .5, -.8, .40, paint('#2f5a4a', .5, .5, .5))        # they ride on a work boat
        g.box(X(1334), X(1414), d - .42, d + .55, .34, .42, wood('#c8a070'))

    def stern(g):                                                                 # the bow of a boat that is tied up on our side
        P, Q = paint('#2f5a6a', .5, .4, .5), paint('#e8b040', .5, .3, .4)
        for i in range(5):
            t0, t1 = i / 5, (i + 1) / 5
            f = lambda s, t: (X(1540) + 3.1 * s ** .9 - .35 * (1 - t) * s, d - .5 + .5 * s, -.35 + 1.0 * t * (.72 + .28 * s * s) + .62 * t + .1)
            g.sheet(lambda s, t, t0=t0: f(s, t0 + .2 * t), 48, 3, Q if i == 4 else P)
        g.tube([f(s / 14, 1.0) for s in range(15)], .05, wood('#c8a070'), 6)

    def plants(g):
        for i, u in enumerate((1812, 1832, 1851)):
            wt.flower_bucket(g, X(u), d + .03 * i, .28, (0, 4, 7)[i], 1.5, 14)
        g.box(X(1796), X(1872), d - .4, d + .6, -.8, .22, paint('#8a3a34', .5, .4, .5))          # the roof of a barge
        g.box(X(1792), X(1876), d - .5, d + .7, .21, .28, paint('#e8dcc4', .5, .4, .5))

    piece('piles_a', [(116, 384)], piles((96, 138), (.75, .5), 0), parallax=1.22)
    piece('reeds', [(630, 384)], reed, parallax=1.25)
    piece('piles_b', [(1010, 386)], piles((990, 1030), (.42, .72), None), parallax=1.2)
    piece('pots', [(1372, 384)], pots, parallax=1.24)
    piece('bow', [(1584, 386)], stern, parallax=1.2)
    piece('plants', [(1832, 384)], plants, parallax=1.22)
    st.fg_bunting(K, [(470, 22)], 8.5, 'bunting_a', parallax=1.12)


def neighbours(K):
    """two pairs who have been talking since lunch"""
    if K.asleep:
        return
    d, df, zq = far()
    for name, who, u, dr, fl in (('chat_a', 'townc', 470, 3, False), ('chat_b', 'towna', 482, 6, True), ('chat_c', 'townb', 1866, 9, False)):
        living(name, who, X(u), d + .62, zq + .015, 'talk', 4, 3.2, wait=[2, 8], k=E_, dress=dr, flip=fl)


def build(K):
    canal_market.fall(K)
    canal(K)
    mill(K)
    canal_court(K)
    boatyard(K)
    neighbours(K)
    boats(K)
    ground(K)
    sails(K)
    bridge(K)
    walk_left(K)
    hut(K)
    walk_right(K)
    front(K)
    for u in (150, 1250, 1820):                                                    # the lamps are props; by day they only shimmer
        K.glow(u, 150, 26, '#ffe2a0', .10)
    K.glow(1195, 176, 26, '#ffc880', .14, rim=.4)
    K.glow(960, 168, 60, '#d8fff0', .08)
    if K.asleep:
        canal_market.moon(K, 560, 8)
        return
    # nobody walks on air: there is no quay from the houseboat's water gate to the far side of the stone bridge, at the mill and in its cut, and before the three other houses with a water gate
    K.add_life('pedestrians', y=138.5, parallax=1., scale=.36, rate=.22, gap=[[227, 448], [640, 1150], [1267, 1322], [1421, 1480], [1676, 1741]])
    K.add_life('birds', y=[14, 64], rate=.08)
    K.add_life('pigeons', x=462, y=231, count=4)
    K.add_life('pigeons', x=1690, y=232, count=4)
