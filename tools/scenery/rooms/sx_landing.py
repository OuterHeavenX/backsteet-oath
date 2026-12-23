"""The Lower Landing: the end of the lift, the beginning of Line 4, and the home of this part of the game.

THE PICTURE: a lift sinks past forty feet of brick and stops in a kitchen that has a railway running into it. On the left a black round hole
with rails and one green lamp, on the right a stove with a red mouth, between them a gold line on green enamel that leads the eye from the
fire into the dark. West of x 480 everything is railroad, east of it is somebody's home; with every service the home moves a little west.

THE LIGHT: base = the stove is cold, a miner's lamp in the lift cage is all there is, blue and nearly empty. Mood `lit` (from the first service
on) = the fire door, amber, on every edge that looks at it, as far as x 420; the lift lamp loses against it. The tunnel's mouth stays black.
States of `lit`, each over the one before: salt_open canal_open kettle_open sea_open day.

THE STORIES
* S1 The lamp of the tunnel gets a knitted nightcap when somebody sleeps down here. By day it hangs from the lamp's bracket.
* S2 One grip of the handcar is worn to bare iron, the other still has its factory paint: he has always pumped alone.
* S3 On the gold line a sixth station has been painted over. The name shows through: TANNERY.
* S4 Six odd socks on the brace of the stove pipe, a number darned into each. None has a partner.
* S5 In the brick hearth, where it is warmest, a door the size of a matchbox with a brass plate: STAFF. Twice in a minute it opens by a nose.
* S6 Somebody has painted a window on the brick and hung real curtains in front of it. Gas works, and behind them a blue line.
* S7 Ten outlines in pencil for things that nobody has found yet; in sixth place a careful outline of nothing at all.
* S8 R. DOYLE's jacket, two tickets for a dance in the breast pocket: SATURDAY, 8 P.M.
* S9 Eleven pigeonholes have a street. The twelfth has a question mark, and it is the only one that has been dusted.
* S10 On the dial of the lift, between ABOVE and BELOW, scratched with a nail: HOME.
* The track turns the corner on a little turntable: one pushes the handcar round by hand. Things of the table that move or that a script lays
  over the wall are in things/sx_landing.py; it takes car(), glass() and strokes() from here, so that both are the same thing."""
import contextlib
import math
import random

import bpy
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from district.sea_line import HOURS, light as air
from kit import inside as ins
from kit import under as ul
from kit.arch import *
from scn import geo
from scn.all import *

DISTRICT = 'sea_line'
LOOK, META, LIGHTMAP = (HOURS['sx_landing']['cold'][q] for q in ('LOOK', 'META', 'LIGHTMAP'))
PREVIEW = ['nico', 'tess', 'kowal']
ORDER = ('salt_open', 'canal_open', 'kettle_open', 'sea_open', 'day')
REGION = dict(salt_open=(606, 656, 86, 230), canal_open=(506, 574, 84, 220), kettle_open=(228, 752, 56, 276), sea_open=(222, 712, 58, 220), day=(110, 712, 36, 232))
STATES = {}
LIT = {n: dict(region=REGION[n], requires='sx_day' if n == 'day' else 'sx_' + n, **(dict(over=ORDER[i - 1]) if i else {})) for i, n in enumerate(ORDER)}

WD = 1.4                                   # the wall stands so far behind the line of the shaft: room for a track in front of it
TILE_TOP = 128
GREEN, GOLD, CREAM = '#1c4034', '#d8a840', '#f2ecd8'
MARK, DECO = 'PermanentMarker', 'Federo'
STOPS = (('WINDING', 'HOUSE', 446), ('SALT', 'STREET', 402), ('CANAL', 'LOW LEVEL', 356), ('KETTLE', 'STREET', 310), ('LAMPLIGHT', 'PIER', 268))
MOUTH = (56, 159, 1.78, 2.05)              # middle on the screen, inner and outer radius in metres
TRACK = (.0, .92)                          # depths of the two rails


def light(K):
    air(K, .62, .40)


def light_lit(K):
    air(K, 1.05, .82)


MOODS = dict(lit=dict(requires='line:services>=1', light=light_lit, STATES=LIT, **HOURS['sx_landing']['lit']))


def has(K, name):
    """is this part of the home there already? The states come in a fixed order and lie over each other"""
    return K.state in ORDER and ORDER.index(K.state) >= ORDER.index(name)


def warm(K): return getattr(K, 'mood', None) == 'lit'


@contextlib.contextmanager
def own(K, seed):
    """a part with its own dice, so that everything after it comes out the same whether it is built or not"""
    s = K.rng.getstate()
    K.rng.seed(seed)
    try:
        yield
    finally:
        K.rng.setstate(s)


def lamp(kind, loc, power, color, size=.1, at=None, **k):
    o = geo.light(kind, loc, power, color, size, **k)
    o.visible_glossy = False
    if at:
        geo.aim(o, at)
    return o


def poses(K, name, region, frames, fps, build, **more):
    """build(i) makes the objects of frame i"""
    sets = []
    for i in range(frames):
        with grab() as o:
            build(i)
        sets.append(o)

    def pose(i):
        for j, o in enumerate(sets):
            for b in o:
                b.hide_render = j != i
    K.anim(name, region, frames, fps, pose, **more)


def pic(path, u0, u1, y0, y1, d, name='card sharp', **k):
    """a picture between screen lines, hanging at depth d"""
    return card(path, (X(u0) + X(u1)) / 2, (Z(y0, d) + Z(y1, d)) / 2, X(u1) - X(u0), Z(y0, d) - Z(y1, d), y=d, name=name, **k)


def tin(c='#2a2c30', r=.45, m=.6): return flat(c, r, .5, m)


def gilt(): return ul.gold(.10)


# ================================================================================================= pictures
@ul.drawn
def plate(lines, w=300, h=100, bg=GREEN, fg=CREAM, k=1., font=DECO, rule=GOLD, seed=0):
    """enamel of the line: white capitals on bottle green, a thin gold rule"""
    p = ul.Pen(w, h, bg)
    p.rect(5, 5, w - 5, h - 5, None, 6, rule, 2.5)
    q = (h - 20) / len(lines)
    for i, t in enumerate(lines):
        p.text(t, font, q * 1.05 * k, w / 2, 10 + q * (i + .5), fg, w - 26)
    for x in (11, w - 11):
        p.ell(x, h / 2, 3, 3, '#b8a070')
    return ul._enamel(p.done(), ul._seed(lines, seed), .16)


@ul.drawn
def hand(lines, w=300, h=100, c='#e8e2d0', size=.86, font=MARK, rot=0., soft=0):
    """chalk or paint straight on the wall, transparent around it"""
    p = ul.Pen(w, h)
    q = h / len(lines)
    for i, t in enumerate(lines):
        p.text(t, font, q * size, w / 2, q * (i + .5), c, w - 8, rot=rot)
    im = p.done()
    a = np.asarray(im, np.float32).copy()
    a[..., 3] *= np.clip(.55 + .75 * ul._field(w, h, 3, 5), 0, 1)
    return Image.fromarray(a.astype(np.uint8))


@ul.drawn
def lineboard(w=2200, h=920, v=1):
    """THE SEA EXTENSION: x 250-470, y 84-176, ten pixels a unit. The gold line runs from the fire into the dark"""
    X_, Y_ = lambda u: (u - 250) * 10, lambda y: (y - 84) * 10
    p = ul.Pen(w, h, GREEN, 2)
    p.fade(0, h, '#1f4a3c', '#163629')
    p.rect(16, 16, w - 16, h - 16, None, 26, GOLD, 9)
    p.rect(34, 34, w - 34, h - 34, None, 18, GOLD, 3)
    for sx in (0, 1):                                                          # a fan of brass rays in every corner
        for sy in (0, 1):
            cx, cy = (w - 34 if sx else 34), (h - 34 if sy else 34)
            for k in range(5):
                a = math.radians(9 + k * 18)
                p.line([(cx, cy), (cx + (-1 if sx else 1) * 88 * math.cos(a), cy + (-1 if sy else 1) * 88 * math.sin(a))], GOLD, 3)
    p.text('THE SEA EXTENSION', DECO, 100, w / 2, 100, CREAM, 1500)
    p.text('LINE 4   OPENING SEPTEMBER 2, 1939', DECO, 50, w / 2, 192, '#d8c48c', 1240)
    # the harbor in thin gold: what lies above the line
    G2 = '#7d8a54'
    for row, (y0, a) in enumerate(((744, 9), (778, 11), (816, 12))):
        p.line([(x, y0 + a * math.sin(x / (38. + 9 * row) + row * 2)) for x in range(80 + row * 40, 1500 - row * 90, 6)], G2, 4)
    for bx, s in ((520, 1.), (905, .7), (1240, .85)):                           # three boats
        p.poly([(bx - 62 * s, 712), (bx + 62 * s, 712), (bx + 44 * s, 742), (bx - 46 * s, 742)], G2)
        p.line([(bx, 712), (bx, 712 - 92 * s)], G2, 5)
        p.poly([(bx + 8, 712 - 88 * s), (bx + 8, 700), (bx + 54 * s, 700)], G2)
    for k, (bw, bh) in enumerate(((60, 70), (46, 120), (70, 52), (34, 150), (80, 84), (52, 60))):   # the city sits on the right
        bx = 1580 + k * 86
        p.rect(bx, 770 - bh, bx + bw, 770, None, 0, G2, 4)
        for q in range(int(bh / 32)):
            p.rect(bx + 12, 780 - bh + q * 30, bx + 24, 792 - bh + q * 30, G2)
    p.line([(1500, 770), (2110, 770)], G2, 5)
    # the line itself, with its shadow
    y = Y_(122)
    p.line([(X_(264), y + 9), (X_(462), y + 9)], '#0e261d', 34)
    p.line([(X_(264), y), (X_(462), y)], GOLD, 34)
    p.line([(X_(264), y - 9), (X_(462), y - 9)], '#f4d888', 7)
    p.poly([(X_(470), y - 17), (X_(455), y - 17), (X_(455), y + 17), (X_(470), y + 17)], GOLD)
    # S3: a sixth station. Whoever painted it over had almost the right green
    p.ell(X_(289), y, 62, 62, '#24503f')
    p.ell(X_(289), y, 60, 60, None, '#35604a', 8)
    p.line([(X_(281), y), (X_(297), y)], '#3f6a48', 26)
    p.rect(X_(277), Y_(104.4), X_(301.5), Y_(111.5), '#24503f', 12)
    p.text('TANNERY', DECO, 54, X_(289), Y_(108), '#7f977c', 220)
    for a, b, u in STOPS:
        p.ell(X_(u), y, 124, 124, '#0e261d')
        for i, t in enumerate((a, b)):
            p.text(t, DECO, 66, X_(u + (1.6 if u == 268 else 0)), Y_(140 + i * 7.6), CREAM, 330 if u == 268 else 402)
    p.text('NOT TO SCALE', MARK, 46, X_(452), Y_(169), '#e0c878', 300)
    p.text('THE SEA IS ON THE LEFT.', MARK, 46, X_(258), Y_(163.4), '#f0e4c0', 560, align='l')
    p.text('PLEASE LEAVE IT THERE.', MARK, 46, X_(258), Y_(169.6), '#f0e4c0', 560, align='l')
    return ul._enamel(p.done(), 77, .10)


TOOLS = ('spanner', 'hammer', 'saw', 'pick', 'level', 'can', 'pliers', 'bar', 'spanner2')


def _tool(p, kind, x, y, c, c2, e=0.):
    """one tool on the board, drawn hanging from (x, y); e = how much the painted outline stands out round it"""
    L = lambda pts, col, w: p.line(pts, col, w + 2 * e)
    if kind.startswith('spanner'):
        n = 112 if kind == 'spanner' else 82
        L([(x, y + 14), (x, y + n)], c, 11)
        for q in (y + 10, y + n + 6):
            p.ell(x, q, 17 + e, 17 + e, c)
            if not e:
                p.rect(x - 6, q - 20, x + 6, q + 3, '#d8c49a') if q < y + 50 else p.rect(x - 6, q - 2, x + 6, q + 20, '#d8c49a')
    elif kind == 'hammer':
        L([(x, y + 8), (x, y + 122)], c2, 11)
        p.rect(x - 32 - e, y - 2 - e, x + 26 + e, y + 22 + e, c, 4)
        p.poly([(x + 24, y), (x + 44 + e, y + 6 - e), (x + 44 + e, y + 14 + e), (x + 24, y + 20)], c)
    elif kind == 'saw':
        p.poly([(x - 62 - e, y + 34), (x + 34, y + 10 - e), (x + 40, y + 46 + e), (x - 62 - e, y + 48 + e)], c)
        p.ell(x + 56, y + 32, 25 + e, 25 + e, c2)
        if not e:
            p.ell(x + 58, y + 32, 11, 12, '#d8c49a')
    elif kind == 'pick':
        L([(x, y + 10), (x, y + 128)], c2, 11)
        p.arc(x, y + 62, 62 + e, 58 + e, 208, 332, c, 13 + 2 * e)
    elif kind == 'level':
        p.rect(x - 58 - e, y + 4 - e, x + 58 + e, y + 26 + e, c2, 3)
        if not e:
            p.rect(x - 16, y + 9, x + 16, y + 20, '#c8e070', 3)
            p.ell(x + 3, y + 14, 5, 4, '#f4ffd8')
    elif kind == 'can':
        p.rect(x - 22 - e, y + 32 - e, x + 22 + e, y + 78 + e, c, 6)
        p.poly([(x - 20, y + 32), (x + 20, y + 32), (x + 8, y + 14), (x - 6, y + 14)], c)
        L([(x + 2, y + 18), (x + 34, y - 8)], c, 6)
    elif kind == 'pliers':
        L([(x - 4, y + 34), (x - 16, y + 96)], c2, 9)
        L([(x + 4, y + 34), (x + 16, y + 96)], c2, 9)
        p.ell(x, y + 26, 15 + e, 17 + e, c)
        L([(x, y + 22), (x, y - 2)], c, 14)
    elif kind == 'bar':
        L([(x, y + 6), (x, y + 126)], c, 9)
        p.arc(x + 12, y + 8, 12 + e, 12 + e, 180, 330, c, 9 + 2 * e)
    elif kind == 'spoon':
        L([(x, y + 26), (x, y + 78)], c, 5)
        p.ell(x, y + 16, 9 + e, 14 + e, c)


SPOTS = (('spanner', 44), ('hammer', 122), ('saw', 246), ('pick', 384), ('can', 486), ('pliers', 556), ('level', 652), ('bar', 744), ('spanner2', 806))


@ul.drawn
def toolboard(w=960, h=310):
    """x 130-226, y 145-176: every tool on its painted shape; the last shape is a teaspoon"""
    p = ul.Pen(w, h, '#a88a5c')
    for y in range(0, h, 62):
        p.rect(0, y, w, y + 58, '#ab8d60' if y % 124 else '#a28457')
    r = random.Random(4)
    for _ in range(60):
        x, y = r.uniform(0, w), r.uniform(0, h)
        p.line([(x, y), (x + r.uniform(40, 160), y + r.uniform(-2, 2))], '#947648', 1.5)
    p.rect(3, 3, w - 3, h - 3, None, 4, '#5a4028', 9)
    for t, x in SPOTS:
        _tool(p, t, x, 78, '#e8dcb8', '#e8dcb8', 7)
    _tool(p, 'spoon', 890, 96, '#e8dcb8', '#e8dcb8', 5)
    p.text('SPOON', MARK, 26, 890, 216, '#4a3420', 100)
    p.text('PUT IT BACK', DECO, 44, 480, 32, '#4a3420', 400)
    return p.done()


@ul.drawn
def tools_(w=960, h=310):
    p = ul.Pen(w, h)
    for t, x in SPOTS:
        _tool(p, t, x, 78, '#59626a', {'saw': '#9a5a2c', 'level': '#8a5a2c', 'pliers': '#a83a2c'}.get(t, '#7a4c28'))
        _tool(p, t, x - 2.5, 76, '#7f8a92', {'saw': '#b8703a', 'level': '#a8743c', 'pliers': '#c24a36'}.get(t, '#96643a')) if t not in ('saw', 'can', 'spanner', 'spanner2') else None
        p.ell(x, 72, 4, 4, '#2a2420')
    return p.done()


@ul.drawn
def calendar_(year=1939, w=240, h=250):
    """x 528-552: the 2nd ringed in red pencil, a second ring round the first"""
    p = ul.Pen(w, h, '#ece2c8')
    p.rect(0, 0, w, 74, '#8c2c28' if year == 1939 else '#2c5a72')
    p.text('SEPTEMBER', 'BebasNeue', 46, w / 2, 24, '#f6ecd4', 210)
    p.text(str(year), 'BebasNeue', 34, w / 2, 56, '#f6ecd4', 120)
    first = 5 if year == 1939 else 4                                          # September 1, 1939 was a Friday, September 1, 1988 a Thursday
    for n in range(1, 31):
        c = first + n - 1
        x, y = 22 + (c % 7) * 31, 98 + (c // 7) * 34
        p.text(str(n), 'BebasNeue', 26, x, y, '#a83028' if c % 7 == 0 else '#3a3230', 30)
        if n == 2:
            for q, (a, b) in enumerate(((21, 18), (27, 24))):
                p.arc(x + q * 2, y, a, b, 20 + q * 60, 372 + q * 60, '#d8281c', 5)
    return p.done()


@ul.drawn
def painted_window(dot=False, w=500, h=420):
    """x 590-640, y 62-104: somebody's idea of a view. Gas works, and behind them a blue line"""
    r = random.Random(3)
    p = ul.Pen(w, h, '#e8d49a')
    p.fade(0, 230, '#f0c886', '#f6e8bc')
    for k in range(26):
        x, y = r.uniform(0, w), r.uniform(20, 200)
        p.line([(x, y), (x + r.uniform(50, 130), y + r.uniform(-4, 4))], r.choice(('#f8e0a8', '#f2cc90', '#fbf0cc')), 9)
    p.ell(392, 92, 36, 36, '#fdf4d0')
    p.rect(0, 206, w, 256, '#2f86d0')
    for k in range(12):
        x = r.uniform(0, w)
        p.line([(x, r.uniform(214, 248)), (x + 40, r.uniform(214, 248))], '#7cc0ee', 4)
    p.poly([(150, 212), (190, 212), (180, 226), (160, 226)], '#fbf4e4')
    p.poly([(168, 208), (168, 160), (196, 206)], '#fbf4e4')
    if dot:
        p.ell(306, 226, 24, 24, '#b8ffb0')
        p.ell(306, 226, 15, 15, '#12b050')
    p.rect(0, 256, w, h, '#a89468')
    for x, a, y0, c in ((186, 44, 300, '#c8643c'), (322, 46, 284, '#a85040')):       # two gasholders: a drum that rises between its posts
        for q in range(4):
            u = x - a - 5 + q * (2 * a + 10) / 3
            p.line([(u, 266), (u, 352)], '#4a3a3c', 5)
        p.line([(x - a - 8, 268), (x + a + 8, 268)], '#4a3a3c', 5)
        p.rect(x - a, y0, x + a, 352, c)
        p.rect(x + a * .35, y0, x + a, 352, shade(c, -.10))
        p.ell(x, y0, a, 15, shade(c, .22))
        p.line([(x - a, 326), (x + a, 326)], shade(c, -.2), 4)
    p.rect(414, 150, 434, 350, '#6a4a40')
    p.rect(409, 146, 439, 160, '#3a3034')
    for q in range(5):
        p.ell(420 - q * 21, 132 - q * 15, 13 + q * 3, 10 + q * 2, '#e8dcc4')
    p.rect(0, 346, w, h, '#6a6a48')
    for x in range(0, w, 34):
        p.ell(x + 8, 366, 20, 13, '#7c8c50' if x % 68 else '#8c9858')
    for a in ((0, 0, w, 22), (0, h - 24, w, h), (0, 0, 22, h), (w - 22, 0, w, h), (w / 2 - 9, 0, w / 2 + 9, h), (0, 128, w, 140)):   # frame, by hand
        p.rect(*a, '#efe4cc')
    for k in range(30):
        x, y = r.choice(((r.uniform(0, w), r.choice((10, h - 12, 134))), (r.choice((11, w - 11, w / 2)), r.uniform(0, h))))
        p.ell(x, y, 7, 3, '#d8c8a4')
    im = p.done()
    a = np.asarray(im, np.float32).copy()
    e = np.minimum.reduce([*np.meshgrid(np.minimum(np.arange(w), np.arange(w)[::-1]), np.minimum(np.arange(h), np.arange(h)[::-1]))])
    a[..., 3] *= np.clip((e + 9 * ul._field(w, h, 9, 2) - 3) / 3, 0, 1)
    return Image.fromarray(a.astype(np.uint8))


@ul.drawn
def curtain_(flip=False, w=150, h=470):
    """red checks, folded"""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    f = xx / w * 5.2 + .5 * np.sin(yy / 160)
    sx = (xx + 9 * np.sin(f * 6.28)) / 15
    a, b = (np.floor(sx) % 2), (np.floor(yy / 15) % 2)
    k = (a + b) / 2
    col = np.array([244, 232, 208.]) * (1 - k[..., None]) + np.array([196, 44, 38.]) * k[..., None]
    col *= (.80 + .22 * np.cos(f * 6.28))[..., None]
    lim = w * (1 - .34 * np.exp(-((yy / h - .62) / .16) ** 2)) * (.86 + .14 * yy / h)
    al = (xx < lim) & (yy < h - 7 - 5 * np.sin(f * 6.28))
    tie = np.abs(yy / h - .62) < .018
    col = np.where(tie[..., None], np.array([240, 214, 120.]), col)
    im = Image.fromarray(np.dstack([np.clip(col, 0, 255), al * 255.]).astype(np.uint8))
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im


@ul.drawn
def outlines(row, w=600, h=120):
    """S7: pencil outlines, five to a board. In sixth place a careful outline of nothing at all"""
    p = ul.Pen(w, h)
    c, lw = '#3c2c20', 6
    for i in range(5):
        x, y, n = 60 + i * 120, 62, row * 5 + i
        if n == 0:                                                             # number 88 on its pin
            p.ell(x, y + 4, 32, 32, None, c, lw), p.ell(x, y - 24, 7, 7, None, c, lw)
        elif n == 1:                                                           # a form: a square
            p.rect(x - 30, y - 34, x + 30, y + 36, None, 0, c, lw)
        elif n == 2:                                                           # a map, folded
            p.line([(x - 40, y - 22), (x - 14, y - 34), (x + 14, y - 22), (x + 40, y - 34), (x + 40, y + 26), (x + 14, y + 36), (x - 14, y + 26), (x - 40, y + 36), (x - 40, y - 22)], c, lw)
        elif n == 3:                                                           # a flower
            for q in range(6):
                p.ell(x + 19 * math.cos(q * 1.047), y - 12 + 19 * math.sin(q * 1.047), 11, 11, None, c, lw)
            p.line([(x, y + 12), (x + 3, y + 44)], c, lw)
        elif n == 4:                                                           # a bill
            p.rect(x - 22, y - 38, x + 24, y + 40, None, 0, c, lw), p.line([(x - 10, y - 16), (x + 12, y - 16)], c, lw), p.line([(x - 10, y), (x + 12, y)], c, lw)
        elif n == 5:                                                           # nothing, drawn with great care
            for q in range(16):
                a = q * math.pi / 8
                p.arc(x, y, 36, 36, math.degrees(a), math.degrees(a) + 13, c, lw)
        elif n == 6:
            p.rect(x - 26, y - 30, x + 26, y + 38, None, 0, c, lw), p.rect(x - 12, y - 40, x + 12, y - 26, None, 0, c, lw)
        elif n == 7:                                                           # a needle on cotton
            p.line([(x - 34, y + 20), (x + 30, y - 26)], c, lw + 2)
        elif n == 8:                                                           # a whistle
            p.ell(x - 10, y + 8, 24, 24, None, c, lw), p.rect(x - 10, y - 18, x + 40, y + 0, None, 3, c, lw)
        else:                                                                  # a badge
            p.poly([(x + (36 if q % 2 else 24) * math.cos(q * math.pi / 8), y + (36 if q % 2 else 24) * math.sin(q * math.pi / 8)) for q in range(16)], c)
            p.poly([(x + (30 if q % 2 else 19) * math.cos(q * math.pi / 8), y + (30 if q % 2 else 19) * math.sin(q * math.pi / 8)) for q in range(16)], '#b89a6a')
    return p.done()


@ul.drawn
def jacket(w=300, h=800):
    """R. DOYLE, SHIFT TWO. S8: two tickets for a dance in the breast pocket"""
    p = ul.Pen(w, h)
    A, B, C = '#46586a', '#33424f', '#5c7084'
    p.line([(150, 4), (150, 56)], '#c8b070', 9)
    p.poly([(112, 52), (188, 52), (252, 98), (286, 300), (292, 520), (250, 528), (234, 330), (240, 716), (62, 716), (68, 330), (50, 528), (8, 520), (14, 300), (48, 98)], A)
    p.poly([(68, 330), (50, 528), (8, 520), (14, 300), (48, 98), (74, 150)], B)
    p.poly([(234, 330), (250, 528), (292, 520), (286, 300), (252, 98), (228, 150)], C)
    p.poly([(150, 150), (112, 52), (94, 70), (120, 180)], C), p.poly([(150, 150), (188, 52), (206, 70), (180, 180)], C)
    p.poly([(116, 52), (184, 52), (150, 118)], '#1c242c')
    p.line([(150, 150), (150, 714)], '#26323c', 5)
    for y in (200, 300, 400, 500, 610):
        p.ell(164, y, 8, 8, '#d8b050')
    for x0 in (76, 172):
        p.rect(x0, 520, x0 + 56, 610, None, 4, '#26323c', 5)
    p.poly([(186, 206), (214, 194), (224, 256), (192, 262)], '#f4a8a0'), p.poly([(200, 200), (232, 200), (230, 262), (200, 262)], '#f8dcb0')
    p.text('SAT', 'BebasNeue', 20, 216, 214, '#8a2a28', 28), p.text('8 PM', 'BebasNeue', 16, 216, 232, '#8a2a28', 28)
    p.rect(180, 240, 238, 306, A, 4, '#26323c', 5)
    p.rect(66, 244, 142, 296, '#ece2c4', 3)
    p.text('R. DOYLE', 'BebasNeue', 27, 104, 258, '#28202c', 70), p.text('SHIFT TWO', 'BebasNeue', 22, 104, 282, '#28202c', 70)
    for y in (700,):
        p.line([(64, y), (238, y)], '#26323c', 6)
    return p.done()


@ul.drawn
def dial(w=840, h=140):
    """x 706-790, y 99-113. S10: between ABOVE and BELOW somebody has scratched a third word"""
    p = ul.Pen(w, h, '#b88c3e')
    p.fade(0, h, '#d0a450', '#94702e')
    p.rect(5, 5, w - 5, h - 5, None, 10, '#3a2a18', 6)
    p.rect(20, 18, w - 20, h - 18, '#f0e6c8', 8, '#3a2a18', 4)
    p.text('ABOVE', DECO, 58, 172, 74, '#28201c', 200)
    p.text('BELOW', DECO, 58, 706, 74, '#28201c', 200)
    for k in (0, 1, 7, 8):
        x = 280 + k * 35
        p.line([(x, 24), (x, 40 if k % 4 else 52)], '#28201c', 4)
    for q in range(2):
        p.text('HOME', MARK, 58, 420 + q * 3, 58 + q * 2, '#8a4a30' if q else '#d8c090', 150, rot=3)
    return p.done()


@ul.drawn
def tag(t, w=120, h=40, bg='#c89c48', fg='#2a1c10', font='BebasNeue'):
    p = ul.Pen(w, h, bg)
    p.rect(2, 2, w - 2, h - 2, None, 3, '#6a4a1c', 2.5)
    p.text(t, font, h * .72, w / 2, h / 2, fg, w - 12)
    return p.done()


@ul.drawn
def timetable(w=260, h=340):
    """the framed timetable. One line, because there is one train"""
    p = ul.Pen(w, h, '#f0e6ca')
    p.rect(0, 0, w, 62, GREEN)
    p.text('LINE 4', DECO, 38, w / 2, 32, CREAM, 200)
    p.text('EVERY SATURDAY', 'BebasNeue', 32, w / 2, 90, '#8a2a28', 220)
    p.ell(w / 2, 214, 92, 92, '#fbf6e6', '#3a2a20', 8)
    for k in range(12):
        a = k * math.pi / 6
        p.line([(w / 2 + 74 * math.sin(a), 214 - 74 * math.cos(a)), (w / 2 + 86 * math.sin(a), 214 - 86 * math.cos(a))], '#3a2a20', 7 if k % 3 == 0 else 4)
    p.line([(w / 2, 214), (w / 2 + 34, 214 + 36)], '#28201c', 11)               # ten past four: never mind, only the second hand is in a hurry
    p.line([(w / 2, 214), (w / 2 + 62, 214 - 22)], '#28201c', 8)
    return p.done()


def _cap(h=240, w=130):
    """S1: a nightcap for a lamp, knitted in three colors that were left over"""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t = yy / h
    half = np.where(t < .74, 8 + 46 * (t / .74) ** 1.25, 58)
    mid = w / 2 + 11 * np.sin(t * 4.) * (1 - t)
    inside_ = (np.abs(xx - mid) < half * .98) & (t > .10) & (t < .97)
    band = np.floor(t * 9).astype(int) % 3
    pal = np.array([[196, 62, 48], [236, 214, 160], [66, 116, 132]], np.float32)
    col = pal[band]
    col = np.where((t > .80)[..., None], np.array([236, 214, 160.]), col)
    st = .84 + .22 * np.sin(yy / 2.1) * np.sin((xx - mid) / 2.4)
    col = col * (st * (1.05 - .5 * ((xx - mid) / (half + 1)) ** 2))[..., None]
    pom = (xx - w / 2 - 2) ** 2 + (yy - 20) ** 2 < 19 ** 2 + 60 * np.sin(np.arctan2(yy - 20, xx - w / 2) * 9)
    col = np.where(pom[..., None], np.array([244, 226, 180.]) * (1.02 - yy[..., None] / 130), col)
    return Image.fromarray(np.dstack([np.clip(col, 0, 255), (inside_ | pom) * 255.]).astype(np.uint8))


nightcap = ul.drawn(_cap)


@ul.drawn
def sock(n, c, c2, w=70, h=130):
    p = ul.Pen(w, h)
    p.poly([(12, 4), (46, 4), (46, 78), (66, 100), (62, 122), (38, 124), (12, 96)], c)
    p.rect(12, 4, 46, 22, c2)
    p.poly([(48, 92), (66, 100), (62, 122), (46, 122)], c2)
    p.poly([(12, 80), (24, 80), (30, 104), (24, 110), (12, 96)], c2)
    p.text(str(n), 'BebasNeue', 34, 29, 50, '#fbf4e0', 32)
    return p.done()


# ================================================================================================= the floor
@ul.drawn
def herringbone(swept=False, px=4, u0=-40, u1=840, y0=200, y1=404):
    """brick laid in herringbone, sanded smooth, one picture for the whole floor in screen units: the pattern is stretched into the depth, or its rows would shimmer.
    One pair of boots has polished a path from the lift to the handcar; at the stove it bends toward the fire and stays for a cup of tea"""
    w, h = (u1 - u0) * px, (y1 - y0) * px
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u, y = xx / px + u0, yy / px + y0
    c = 6.4
    a, b = (u * .7071 + (y * 1.9) * .7071) / c, (-u * .7071 + (y * 1.9) * .7071) / c
    ia, ib = np.floor(a), np.floor(b)
    m = np.mod(ia - ib, 4)
    hor = m < 2
    ba, bb = np.where(hor, ia - m, ia), np.where(hor, ib, np.where(m == 3, ib, ib - 1))
    la, lb = np.where(hor, (a - ba) / 2, a - ba), np.where(hor, b - bb, (b - bb) / 2)
    ex = np.minimum(np.minimum(la, 1 - la) * np.where(hor, 2, 1), np.minimum(lb, 1 - lb) * np.where(hor, 1, 2))
    r = np.mod(np.sin(ba * 12.9898 + bb * 78.233 + hor * 3.1) * 43758.5453, 1)
    r2 = np.mod(np.sin(ba * 39.34 + bb * 11.13 + hor * 1.7) * 24634.63, 1)
    base = np.array([158, 134, 118], np.float32)
    col = base * (.93 + .14 * r)[..., None]
    col = np.where((r2 > .93)[..., None], np.array([138, 121, 115.]) * (.95 + .1 * r)[..., None], col)
    big, mid = ul._field(w, h, 260, 3), ul._field(w, h, 60, 9)
    col *= (.88 + .17 * big + .10 * mid)[..., None]
    pts = [(760, 221), (706, 232), (640, 238), (590, 233), (556, 226), (520, 234), (470, 246), (380, 246), (300, 236), (232, 226), (170, 222)]
    path = np.zeros((h, w), np.float32)
    im = Image.new('L', (w, h), 0)
    dr = ImageDraw.Draw(im)
    q = [((p - u0) * px, (v - y0) * px) for p, v in pts]
    dr.line(q, fill=255, width=int(7 * px), joint='curve')
    dr.ellipse([(536 - u0) * px, (221 - y0) * px, (580 - u0) * px, (233 - y0) * px], fill=255)
    path = np.asarray(im.filter(ImageFilter.GaussianBlur(3.2 * px)), np.float32) / 255 * (.75 + .5 * mid)
    joint = np.clip(1 - ex / .055, 0, 1) * (1 - .55 * path)
    col *= (1 - .20 * joint)[..., None]
    col = col * (1 + .15 * path)[..., None] + (np.array([14, 10, 4.]) * path[..., None])
    if not swept:                                                              # coal dust: round the scuttle, along the wall, and walked about
        dust = np.exp(-((u - 562) / 74) ** 2 - ((y - 218) / 19) ** 2) * .62 + np.exp(-((y - 201) / 8) ** 2) * .5 + .26 * np.clip(mid * 1.6 - .9, 0, 1)
        fine = ul._field(w, h, 5, 21)
        dust = np.clip(dust * (.55 + .9 * fine), 0, .7) * (1 - .4 * path)
        col = col * (1 - dust[..., None]) + np.array([40, 35, 36.]) * dust[..., None]
    else:                                                                      # the strokes of the broom
        col *= (1 + .035 * np.sin((u + .6 * y + 5 * big) / 1.9) * np.clip(mid * 2 - .7, 0, 1) * (np.abs(u - 480) < 250))[..., None]
    return Image.fromarray(np.dstack([np.clip(col, 0, 255), np.full((h, w), 255.)]).astype(np.uint8))


@ul.drawn
def littles(w=1400, h=260, seed=5):
    """what falls down in a tunnel station in forty-nine years: hardly anything. Punched ticket confetti, a bolt, one button"""
    r, p = random.Random(seed), ul.Pen(w, h, k=2)
    for _ in range(26):
        x, y, a = r.uniform(10, w - 20), r.uniform(6, h - 10), r.uniform(0, 3)
        p.ell(x, y, 5, 2.6, r.choice(('#d8ccb0', '#c8b48c', '#b8a898', '#c89a86')))
    for _ in range(4):
        x, y = r.uniform(40, w - 40), r.uniform(20, h - 20)
        p.poly([(x, y), (x + 26, y - 4), (x + 30, y + 5), (x + 4, y + 9)], '#cdbd96')
        p.line([(x + 8, y + 3), (x + 22, y)], '#8a7a5c', 1.5)
    return p.done()


def floor(K):
    g = G('floor base')
    g.quadz(X(-60), X(860), D(420), 12, -.02, flat('#4a3c34', .9))
    g.build()
    y0, y1 = 200, 404
    geo.floor_card(herringbone(has(K, 'kettle_open')), X(400), (D(y0) + D(y1)) / 2, X(880), D(y0) - D(y1), .002, rough=.62, name='floor noink flat')
    geo.floor_card(littles(), X(330), D(300), X(500), 8.5, .006, name='litter noink flat')
    # rails, and the turntable on which one pushes the car round
    g, ir, hd = G('rails'), tin('#4a3c36', .7, .4), flat('#b8b4ac', .28, .6, .7)
    for d in TRACK:
        for m, w_, z0, z1 in ((ir, .05, .0, .04), (hd, .028, .04, .062)):
            g.box(X(78), X(246), d - w_, d + w_, z0, z1, m)
        for k in range(9):
            g.box(X(92 + k * 18) - .10, X(92 + k * 18) + .10, d - .10, d + .10, .003, .016, ir)
    x, dd = X(56), .46
    pl = paint('#5a5048', .5, .4, .7, under='#7a6a5c')
    g.lathe([(1.02, .004), (1.02, .02), (.93, .02), (.93, .012), (.90, .012), (.90, .026), (0, .026)], x, dd, 0, pl, 44)
    for e in (-.46, .46):
        g.box(x + e - .05, x + e + .05, dd - .78, dd + .92, .027, .05, ir), g.box(x + e - .026, x + e + .026, dd - .78, dd + .92, .05, .066, hd)
    for a in range(8):
        q = a * math.pi / 4 + .39
        g.lathe([(.035, .03), (.02, .045), (0, .047)], x + .80 * math.cos(q), dd + .80 * math.sin(q), 0, hd, 8)
    g.build()


# ================================================================================================= walls
def sooty(): return brick('#8a5646', '#6a403a', '#5c4c46', grime=.7, tone=.3, soot=.62)


def rawbrick(): return brick('#a4644c', '#84483a', '#7c685c', grime=.55, tone=.28)


def mouth(K):
    """x 0-112: fourteen castings, black behind them, and far down a second lamp"""
    mu, my, r0, r1 = MOUTH
    xm, zm = X(mu), Z(my, WD)
    g, bm = G('west wall'), sooty()
    x0, x1, z0, z1 = X(-70), X(119), -.3, Z(-46, WD)
    ang = sorted([k * math.pi / 32 for k in range(64)] + [math.atan2(b - zm, a - xm) % (2 * math.pi) for a in (x0, x1) for b in (z0, z1)])

    def rim(t):
        c, s = math.cos(t), math.sin(t)
        q = min([(e - xm) / c for e in (x0, x1) if (e - xm) * c > 1e-9] + [(e - zm) / s for e in (z0, z1) if (e - zm) * s > 1e-9])
        return xm + q * c, zm + q * s
    for a, b in zip(ang, ang[1:] + [ang[0] + 2 * math.pi]):
        (ax, az), (bx, bz) = rim(a), rim(b)
        R_ = r1 - .06
        g.poly([(xm + R_ * math.cos(a), WD, zm + R_ * math.sin(a)), (ax, WD, az), (bx, WD, bz), (xm + R_ * math.cos(b), WD, zm + R_ * math.sin(b))], bm)
    g.build()
    # the castings
    g, ir, ed = G('castings'), paint('#6a5850', .5, .55, .6, under='#8a5034'), paint('#7a665a', .45, .5, .5, under='#9a5c3a')
    for k in range(14):
        c = math.pi / 2 + (k - .5) * 2 * math.pi / 14 + math.pi / 14
        a0, a1 = c - math.pi / 14 + .012, c + math.pi / 14 - .012
        key = k == 0
        n0 = len(g.v)
        g.ring(xm, 0, zm, r0, r1, WD - .10 - .04 * key, WD + .5, ed if key else ir, 6, a0, a1)
        g.ring(xm, 0, zm, r1 - .07, r1, WD - .16, WD - .08, ed, 6, a0, a1)
        g.ring(xm, 0, zm, r0, r0 + .05, WD - .16, WD - .08, ed, 6, a0, a1)
        for e in (a0 + .03, a1 - .03):
            for rr in (r0 + .10, r1 - .12):
                g.lathe([(.028, 0), (.028, -.03), (.012, -.045), (0, -.046)], xm + rr * math.cos(e), WD - .10, zm + rr * math.sin(e), ed, 6, 'y')
        e = (r0 + r1) / 2                                                       # the bolt hole of every ring, and what somebody has put in it
        if not key:
            g.lathe([(.034, -.108), (0, -.109)], xm + e * math.cos(c), WD, zm + e * math.sin(c), flat('#c8703a', .3, .5, .7), 10, 'y')
    g.build()
    geo.text('1939', xm, zm + (r0 + r1) / 2 - .005, .13, flat('#e8d8b0', .5), 'BebasNeue-Regular.ttf', WD - .15, .006, 0, name='date sharp', width=.34)
    # the bore: rings that close up with distance. The line bends to the left, toward the sea
    g, far, n = G('bore noink'), (31, 170), 11
    T = [i / n for i in range(n + 1)]
    ks = [1 / (1 + t * 7.) for t in T]
    fl = 43.
    def ringp(i, e=0.):
        k, d = ks[i], WD + .35 + 9. * T[i]
        s = (1 - k) / (1 - ks[-1])
        cu, cy = mu + (far[0] - mu) * s, my + (far[1] - my) * s
        out = []
        for j in range(29):
            t = -.42 + j * (math.pi + .84) / 28
            rr = (r0 + .02 - e) * k
            z = 26.63 * rr * math.sin(t)
            z = max(z, -fl * k)
            out.append((X(cu) + rr * math.cos(t), d, Z(cy - z, d)))
        return out, cu, cy + fl * k, d, k
    for i in range(n):
        p, cu, fy, d, k = ringp(i)
        q, cu2, fy2, d2, k2 = ringp(i + 1)
        mt = flat(hexmix('#54443c', '#070809', min(1, .80 + .8 * T[i])), .75)
        rb = flat(hexmix('#7a6456', '#090a0b', min(1, .55 + 1.2 * T[i])), .6)
        for a, b, c_, e in zip(p, p[1:], q[1:], q):
            g.poly([a, b, c_, e], mt)
        ri, *_ = ringp(i, .10)
        for a, b, c_, e in zip(p, p[1:], ri[1:], ri):
            g.poly([(v[0], v[1] - .02, v[2]) for v in (a, b, c_, e)], rb)
        ff = flat(hexmix('#7c6858', '#070809', min(1, .45 + 1.9 * T[i])), .9)
        w0, w1 = r0 * k * .75, r0 * k2 * .75
        for e_ in range(5 if i < 5 else 0):                                     # ties
            t_ = (e_ + .5) / 5
            kk, uu, yy_, dd_ = k + (k2 - k) * t_, cu + (cu2 - cu) * t_, fy + (fy2 - fy) * t_, d + (d2 - d) * t_
            g.poly([(X(uu) - .72 * kk, dd_ - .03, Z(yy_, dd_ - .03)), (X(uu) + .72 * kk, dd_ - .03, Z(yy_, dd_ - .03)), (X(uu) + .70 * kk, dd_ - .02, Z(yy_ - 1.5 * kk, dd_ - .02)), (X(uu) - .70 * kk, dd_ - .02, Z(yy_ - 1.5 * kk, dd_ - .02))],
                   flat(hexmix('#4c3a30', '#0c0c0c', min(1, 1.1 * T[i])), .9))
        g.poly([(X(cu) - w0, d, Z(fy, d)), (X(cu) + w0, d, Z(fy, d)), (X(cu2) + w1, d2, Z(fy2, d2)), (X(cu2) - w1, d2, Z(fy2, d2))], ff)
        for sd in (-1, 1):
            rl = flat(hexmix('#8c847a', '#141614', min(1, 1.2 * T[i])), .4)
            e0, e1, h0, h1 = X(cu) + sd * .46 * k, X(cu2) + sd * .46 * k2, .034 * k, .034 * k2
            g.poly([(e0 - h0, d - .05, Z(fy - 1.8 * k, d - .05)), (e0 + h0, d - .05, Z(fy - 1.8 * k, d - .05)), (e1 + h1, d2 - .05, Z(fy2 - 1.8 * k2, d2 - .05)), (e1 - h1, d2 - .05, Z(fy2 - 1.8 * k2, d2 - .05))], rl)
    p, *_ = ringp(n)
    g.poly(p, flat('#050607', .95, 0.))
    g.build()
    q = G('pinhead noink')
    q.ball(X(far[0] - 1), WD + .2, Z(far[1] - 3, WD + .2), .030, emit('#60e8a0', 8, 3.4), 8)
    q.build()
    K.glow(far[0] - 1, far[1] - 3, 7, '#70f0b0', .16)
    pic(plate(('WEST',), 400, 104, k=.94), 36, 76, 89.6, 100.2, WD - .05, name='west solid sharp', rough=.4)
    # the green lamp on its casting, its nightcap on the same bracket
    d, gx, gz = WD - .42, X(16), Z(128, WD - .42)
    g, ir = G('green lamp'), paint('#2c3a34', .4, .4, .5)
    g.tube([(gx, WD - .1, gz + .24), (gx, d, gz + .24), (gx + .46, d, gz + .24)], .018, ir, 6)
    g.lathe([(.17, .10), (.13, .16), (.05, .21), (.02, .24)], gx, d, gz, ir, 16)
    g.lathe([(.09, -.12), (.09, -.10), (.03, -.13), (0, -.13)], gx, d, gz, ir, 12)
    for a in range(5):
        t = a * 1.257 + .3
        g.tube([(gx + .115 * math.cos(t), d + .115 * math.sin(t), gz + .10), (gx + .125 * math.cos(t), d + .125 * math.sin(t), gz), (gx + .07 * math.cos(t), d + .07 * math.sin(t), gz - .11)], .008, ir, 5)
    g.build()
    b = G('green glass noink')
    b.lathe([(.05, .10), (.095, .05), (.10, -.02), (.07, -.09), (0, -.11)], gx, d, gz, emit('#4ce090', 7, 2.4), 14)
    b.build()
    lamp('POINT', (gx, d - .30, gz), 34 if warm(K) else 46, '#5ce8a0', .08)
    K.glow(16, 128, 34, '#6cf0a8', .20, flicker='flame', rim=.3)
    pic(nightcap(), 22, 35.5, 120, 143.5, d - .02, name='nightcap solid', rough=.95)
    # the drip has two painted lines to look forward to
    bx, bd = X(108), .72
    g = G('bucket')
    g.lathe([(.15, 0), (.16, .01), (.215, .44), (.225, .45), (.205, .44), (.16, .06), (0, .06)], bx, bd, 0, metal('#8a969c', .4, .25, .4), 20)
    g.lathe([(0, .30), (.185, .30)], bx, bd, 0, flat('#2a4a50', .08), 18)
    g.tube([(bx + .21 * math.cos(a * .35), bd - .06 * math.sin(a * .35), .44 - .13 * math.sin(a * .35)) for a in range(10)], .009, iron(), 5)
    g.build()
    pic(hand(('FULLER', 'FULL'), 160, 120, '#c8382c', .74, 'BebasNeue-Regular.ttf'), 104, 112.4, 201.0, 207.4, bd - .24, name='bucket sharp')
    K.add_ambient('drip', 108, 108, rate=.5)


ARCH = ((250, 122), (560, 88))


def wall(K):
    """x 118-640: oatmeal tile up to y 128, once the lamp men's washroom, sooty brick with two flat arches above"""
    z = lambda y, d=WD: Z(y, d)
    g, bk = G('upper wall'), sooty()
    hs = [(X(c), X(h), z(TILE_TOP), z(46), z(9) - z(46)) for c, h in ARCH]
    ul.arches(g, X(118), X(668), z(TILE_TOP), z(-46), hs, WD, WD + .32, bk, 26)
    g.build()
    g = G('arch backs')
    for c, h in ARCH:
        g.quad(X(c - h - 2), X(c + h + 2), z(TILE_TOP + 14), z(-10), WD + .30, brick('#7a4c40', '#603a36', '#544642', grime=.6, tone=.3, soot=.5))
    g.build()
    g = G('voussoirs')
    for xc, hw, _, zs, ri in hs:
        ul.voussoirs(g, xc, zs, hw, ri, .30, WD - .035, WD + .1, brick('#96604a', '#7a463a', '#584844', grime=.5, soot=.4, w=.5, h=.4), 31, key=stone('#a89680', grime=.7))
    g.build()
    g, tl = G('tiles'), tiles('#cdb890', .17, .085, '#8a7a62', .22, .40, .5, .12)
    g.box(X(118), X(668), WD - .06, WD + .2, z(214), z(TILE_TOP), tl)
    dk = tiles('#2f5a48', .17, .085, '#24382e', .2, .4, .5, .14)
    g.box(X(118), X(668), WD - .064, WD, z(134.6), z(131.6), dk)
    g.box(X(118), X(668), WD - .064, WD, z(214), z(195.5), dk)
    g.box(X(118), X(668), WD - .075, WD, z(195.8), z(194.4), flat('#b8924c', .35))
    g.box(X(118), X(668), WD - .15, WD + .02, z(129.4), z(126.6), stone('#b8a688', grime=.6))
    g.box(X(114), X(120), WD - .12, WD + .1, -.1, z(-46), stone('#8a7866', blocks=(1., .5)))        # the edge between station and tunnel
    g.build()
    # pipes and wires under the ceiling: from the lift into the tunnel
    g, r = G('pipes'), random.Random(2)
    for y, rad, c, d in ((22, .075, '#5c4c42', WD - .22), (28.5, .035, '#7a4a34', WD - .2), (33, .022, '#3c3634', WD - .18), (36, .022, '#3c3634', WD - .18)):
        g.tube([(X(-60), d, Z(y, d)), (X(650), d, Z(y, d))], rad, metal(c, .5, .5, .6), 10)
    for u in range(30, 640, 74):
        g.box(X(u) - .05, X(u) + .05, WD - .30, WD, Z(38, WD - .3), Z(18, WD - .3), tin('#3a3230', .6, .4))
    g.build()
    # what is left of the washroom: shower roses on a brass pipe. One is corked
    g, br = G('showers'), flat('#d8a850', .3, .6, .45)
    d = WD - .02
    g.tube([(X(292), d - .1, z(60, d)), (X(366), d - .1, z(60, d))], .028, br, 8)
    for i, u in enumerate((300, 329, 358)):
        g.tube([(X(u), d - .1, z(60)), (X(u), d - .34, z(60) + .02), (X(u), d - .40, z(64))], .022, br, 7)
        g.lathe([(.11, -.02), (.115, 0), (.03, .09), (.02, .12)], X(u), d - .40, z(66.5), br, 16)
        if i == 1:
            g.lathe([(.03, -.09), (.045, -.02), (0, -.02)], X(u), d - .40, z(66.5), wood('#c89a60'), 10)
        g.lathe([(.055, 0), (.055, -.03), (.02, -.05)], X(u + 9), d - .1, z(60), paint('#c23a30' if i % 2 else '#3a6a9a', .3), 10, 'y')
    g.build()
    pic(plate(('LAMP MEN:', 'WASH BEHIND', 'THE EARS'), 420, 270, '#ece2c4', '#23483a', .86, 'BebasNeue', '#23483a'), 166, 208, 58, 86, WD + .26, name='ears solid sharp', rough=.35)
    # rungs up to a trapdoor that has been bricked in
    g, ir = G('rungs'), paint('#5a4a40', .5, .7, .6, under='#8a4c30')
    for k in range(9):
        y = 46 + k * 11.4
        if 100 < y < 124:
            continue
        g.tube([(X(119.6), WD + .02, z(y)), (X(119.6), WD - .16, z(y)), (X(127), WD - .16, z(y)), (X(127), WD + .02, z(y))], .017, ir, 6)
    g.box(X(114), X(136), WD - .05, WD + .05, z(41), z(12), tin('#4a3e38', .7, .3))
    g.box(X(116.4), X(133.6), WD - .06, WD, z(38.6), z(14.4), brick('#b87a58', '#a0604a', '#a89480', grime=.2))
    g.build()
    pic(hand(('TRIED IT.',), 260, 70), 129, 161, 43.4, 52.4, WD - .008, name='chalk sharp flat')


@ul.drawn
def crown(w=200, h=400):
    """forty-nine years of lamp soot: the ceiling is dark on purpose"""
    t = np.linspace(0, 1, h)[:, None] * np.ones((1, w))
    a = 205 * np.clip(1 - t, 0, 1) ** 1.25
    return Image.fromarray(np.dstack([np.full((h, w), 12.), np.full((h, w), 9.), np.full((h, w), 11.), a]).astype(np.uint8))


def lampboard(K):
    """x 382-464: LAMPS IN, LAMPS OUT. One hook is empty: that lamp hangs in the lift"""
    d = WD - .06
    g, br = G('lamp hooks'), flat('#c09040', .3, .6, .55)
    g.box(X(380), X(466), d, WD, Z(57.6, d), Z(52.4, d), wood('#6a4630', .5, .4, .5))
    for i in range(6):
        u = 387.5 + i * 14.2
        x, z = X(u), Z(56, d)
        g.tube([(x, d, z), (x, d - .10, z - .02), (x, d - .11, z + .05)], .012, br, 5)
        if i == 4:
            continue
        k = (1., .86, 1.08, .94, 1., .9)[i]
        e, b = d - .12, z - .50 * k
        m = br if i % 2 else paint('#4a5a52', .4, .4, .5)
        g.lathe([(.08 * k, 0), (.09 * k, .02), (.09 * k, .09), (.07 * k, .10)], x, e, b, m, 12)
        g.lathe([(.05 * k, .10), (.062 * k, .17), (.05 * k, .26)], x, e, b, flat('#8a9890', .1, .6), 12)
        g.lathe([(.07 * k, .26), (.085 * k, .28), (.07 * k, .34), (.03 * k, .38), (0, .39)], x, e, b, m, 12)
        g.tube([(x + .055 * math.cos(a * .52), e, b + .36 + .12 * math.sin(a * .52)) for a in range(7)], .008, m, 5)
    g.build()
    pic(tag('LAMPS IN', 200, 40), 384, 402, 53.2, 56.8, d - .008, name='lamps in sharp')


def railroad(K):
    """x 118-250: signs, hooks, tools, the car, the buffer"""
    pic(plate(('NO WHISTLING.', 'IT COMES BACK.'), 760, 168), 139, 215, 105, 121.6, WD - .035, name='whistling solid sharp', rough=.35)
    g = G('mug rail')
    d = WD - .16
    g.box(X(126), X(230), d, WD - .05, Z(125.4, d), Z(121.6, d), wood('#7a4e30', .5, .4, .5))
    for i in range(10):
        x = X(131.2 + i * 10.4)
        g.tube([(x, d, Z(124, d)), (x, d - .07, Z(125, d)), (x, d - .09, Z(127, d)), (x, d - .06, Z(128, d))], .009, flat('#c8a050', .3, .6, .6), 5)
    g.build()
    d = WD - .11
    pic(toolboard(), 130, 226, 144.6, 176, d, name='tool board solid sharp', rough=.8)
    pic(tools_(), 130, 226, 144.6, 176, d - .06, name='tools solid sharp', rough=.4)
    # the look spot at x 236: whoever dusts the tally keeps the duster here
    pic(hand(('THE TALLY', '> > >'), 200, 110, '#4a3a30', .8), 228.6, 248.6, 155.4, 165.4, WD - .068, name='tally note sharp flat')
    g, f = G('duster noink'), random.Random(8)
    g.rod((X(243), WD - .12, Z(166.4, WD - .12)), (X(243), WD - .12, Z(175, WD - .12)), .016, wood('#8a5a34'), 6)
    for k in range(70):
        a, b = f.uniform(-1, 1), f.uniform(0, 1)
        x, z0 = X(243), Z(174, WD - .12)
        g.rod((x + a * .03, WD - .12, z0 - b * .1), (x + a * (.13 + .05 * b), WD - .13 - .05 * f.random(), z0 - .14 - b * .26), .013, flat(f.choice(('#c8b8a0', '#a8907a', '#e0d4bc', '#8a7468')), .9), 4)
    g.build()
    g = G('chalk box')
    g.box(X(229.4), X(238.4), WD - .26, WD - .07, Z(176, WD - .26), Z(171.5, WD - .26), wood('#8a6a44'))
    for k in range(4):
        g.rod((X(231 + k * 2), WD - .16, Z(172, WD - .16)), (X(231.4 + k * 2.1), WD - .16, Z(169.6 + k % 2, WD - .16)), .015, flat(('#f0ece0', '#e8b8a8', '#f0ece0', '#c8dce4')[k], .9), 6)
    g.build()
    # the car, the tray under it, the boat folded from a timetable
    with grab() as o:
        g = G('handcar')
        car(g, X(178), .46, .062, 3.57, math.radians(28), polished=has(K, 'day'))
        g.build()
        pic(plate(('PERMANENT WAY No. 4',), 520, 72, '#a87a34', '#2a1c12', 1., 'BebasNeue', '#6a4a1c'), 157, 199, 197.2, 203.2, -.20, name='car plate sharp', rough=.35)
    g = G('tray')
    g.box(X(169), X(189), -.02, .46, .02, .05, metal('#5a5c60', .4, .4, .7))
    g.box(X(170), X(188), .0, .44, .05, .053, flat('#141214', .05))
    x, d = X(180), .10
    bt = flat('#efe6cc', .8)
    g.poly([(x - .17, d, .15), (x - .09, d - .06, .055), (x + .09, d - .06, .055), (x + .17, d, .15)], bt)
    g.poly([(x - .08, d + .01, .12), (x + .08, d + .01, .12), (x, d + .01, .25)], flat('#dccfae', .8))
    g.build()
    lantern2(K)
    # the buffer of two ties and its velvet cushion
    g, tie = G('buffer'), wood('#6a4c38', .6, .8, .8, along='y')
    g.box(X(240), X(250), -.16, 1.1, 0, .30, tie), g.box(X(241), X(249), -.12, 1.06, .305, .58, tie)
    x = X(239)
    g.ball(x, .42, .42, .30, cloth('#7a2a3c', '#8c3446', .04), 16, rz=.14, ry=.40)
    for z in (.36, .48):
        g.tube([(X(250.4), -.18, z), (x - .10, .0, z + .01), (x - .19, .12, z), (x - .2, .42, z)], .010, flat('#d8c8a0', .9), 5)
    g.build()


def lantern2(K):
    """on the car's nose, its glass red on one side and green on the other"""
    d, u = .20, 212
    x, z = X(u), .75
    g, m = G('car lantern'), paint('#3a3432', .4, .4, .5)
    g.lathe([(.10, 0), (.11, .02), (.08, .07)], x, d, z, m, 14)
    g.lathe([(.09, .27), (.10, .29), (.05, .36), (.03, .40), (0, .41)], x, d, z, m, 14)
    for a in range(4):
        t = a * 1.571 + .4
        g.rod((x + .085 * math.cos(t), d + .085 * math.sin(t), z + .05), (x + .085 * math.cos(t), d + .085 * math.sin(t), z + .29), .009, m, 5)
    g.tube([(x + .10 * math.cos(a * .35), d - .02, z + .33 + .15 * math.sin(a * .35)) for a in range(10)], .009, m, 5)
    g.build()
    b = G('car lantern glass noink')
    prof = [(.05, .07), (.075, .12), (.075, .22), (.05, .27)]
    n = 12
    for (ra, za), (rb, zb) in zip(prof, prof[1:]):
        for k in range(n):
            t0, t1 = 2 * math.pi * k / n - math.pi / 2, 2 * math.pi * (k + 1) / n - math.pi / 2
            left = math.cos((t0 + t1) / 2) < 0
            b.poly([(x + ra * math.cos(t0), d + ra * math.sin(t0), z + za), (x + ra * math.cos(t1), d + ra * math.sin(t1), z + za), (x + rb * math.cos(t1), d + rb * math.sin(t1), z + zb),
                    (x + rb * math.cos(t0), d + rb * math.sin(t0), z + zb)], emit('#ff5040' if left else '#50e090', 3, 1.5 if warm(K) else .5))
    b.build()


def car(g, x, d, z, L, th, polished=False, roll=0., cush=None):
    """the handcar of the line. x = its middle, d = middle of the track, z = top of the rails, L = length of the deck in metres, th = angle of the handle (left end up),
    roll = turn of the wheels. The left grip is worn to bare iron, the right one still has its factory paint. Deck .69 m above the floor, pivot 1.64"""
    red = paint('#b03a2a' if not polished else '#b83c2c', .4 if not polished else .2, .35 if not polished else .05, .6 if not polished else .15, under='#6a4a3a')
    ir, wd = paint('#3a3634', .45, .5, .6, under='#7a4a34'), wood('#a87848' if not polished else '#b07c44', .5 if not polished else .28, .5 if not polished else .2, .7)
    br = flat('#c8983c', .3, .6, .7)
    a, f = .52, d - .60
    wx = [x - L / 2 + .55, x + L / 2 - .55] + ([x - .62, x + .62] if L > 5 else [])
    for w in wx:                                                                # spoked wheels
        for b in (d - .46, d + .46):
            g.lathe([(.265, -.035), (.265, .03), (.295, .03), (.295, .05), (.20, .05), (.20, -.035)][::-1], w, b, z + .265, ir, 26, 'y')
            g.lathe([(.065, -.07), (.065, .04)][::-1], w, b, z + .265, br, 12, 'y'), g.lathe([(0, -.071), (.066, -.07)], w, b, z + .265, br, 12, 'y')
            for k in range(5):
                t = roll + k * 2 * math.pi / 5
                c, s = math.cos(t), math.sin(t)
                g.poly([(w + q * c - e * s, b - .038, z + .265 + q * s + e * c) for q, e in ((.05, -.028), (.21, -.018), (.21, .018), (.05, .028))], red)
        g.rod((w, d - .5, z + .265), (w, d + .5, z + .265), .03, ir, 7)
    g.box(x - L / 2 + .04, x + L / 2 - .04, f, f + .09, z + .42, z + .56, red)   # frame
    g.box(x - L / 2 + .04, x + L / 2 - .04, d + .48, d + .57, z + .42, z + .56, red)
    for k in range(max(4, int(L / .8))):
        q = x - L / 2 + .3 + (L - .6) * k / (max(4, int(L / .8)) - 1)
        g.lathe([(.022, 0), (.014, -.014), (0, -.015)], q, f, z + .49, br, 7, 'y')
    n = round(L / .238)
    for k in range(n):
        q = x - L / 2 + k * L / n
        g.box(q, q + L / n - .012, f - .035, d + .60, z + .56, z + .625, wd)
    for s in (-1, 1):                                                           # bumpers
        g.box(x + s * (L / 2 + .005), x + s * (L / 2 + .06), d - .40, d + .40, z + .44, z + .54, ir) if s > 0 else g.box(x - L / 2 - .06, x - L / 2 - .005, d - .40, d + .40, z + .44, z + .54, ir)
    top, zp = z + .625, z + 1.58                                                # the tower
    for b in (d - .20, d + .20):
        for s in (-1, 1):
            g.tube([(x + s * .34, b, top), (x + s * .05, b, zp)], .032, red, 8)
        g.rod((x - .20, b, top + .42), (x + .20, b, top + .42), .02, red, 6)
        g.lathe([(.075, -.03), (.075, .03)][::-1], x, b, zp, br, 14, 'y'), g.lathe([(0, -.031), (.076, -.03)], x, b, zp, br, 14, 'y')
    g.rod((x, d, zp - .02), (x + .12 * math.sin(th), d, top + .02), .022, ir, 7)   # the rod that turns the axle
    A = 1.0
    ends = []
    for s in (-1, 1):
        ex, ez = x + s * A * math.cos(th), zp - s * A * math.sin(th)
        ends.append((ex, ez))
        g.tube([(x, d, zp), (x + s * .5 * math.cos(th), d, zp - s * .5 * math.sin(th) + .03), (ex, d, ez)], [.045, .036, .028], red, 8)
        m = flat('#c8ccd0', .18, .7, .8) if s < 0 else paint('#e0b430', .3, .05, .2)
        g.rod((ex, d - .36, ez), (ex, d + .36, ez), .036, m, 10)
        for e in (-.36, .36):
            g.ball(ex, d + e, ez, .045, m, 8)
    if cush:
        for s, c in zip((-1, 1), cush):
            g.ball(x + s * .92, d, top + .06, .26, cloth(c, shade(c, .12), .05), 14, rz=.075, ry=.28)
    return ends


def board(K):
    d = WD - .16
    g, br = G('board frame'), wood('#5a3a26', .4, .3, .4)
    g.box(X(248.6), X(471.4), d + .012, WD - .05, Z(177.4, d), Z(82.6, d), br)
    g.build()
    pic(lineboard(), 250, 470, 84, 176, d, name='line board sharp', rough=.28)
    for a, b, u in STOPS:
        glass(X(u), d, Z(122, d), 'green' if has(K, 'day') else 'dark')
    if has(K, 'day'):
        for *_, u in STOPS:
            K.glow(u, 122, 17, '#6cf0a0', .14)
    if not has(K, 'kettle_open'):                                               # somebody has wrapped the fourth name
        g, r = G('brown paper'), random.Random(6)
        x0, x1, z0, z1 = X(289.6), X(330.6), Z(152.6, d - .02), Z(135.4, d - .02)
        g.sheet(lambda s, t: (x0 + (x1 - x0) * s + .012 * math.sin(t * 9), d - .025 - .030 * math.sin(s * 3.14) - .010 * math.sin(s * 17 + t * 7), z0 + (z1 - z0) * t + .010 * math.sin(s * 8)), 26, 10, flat('#b88a54', .85))
        g.build()
        g = G('paper string')
        zc = (z0 + z1) / 2
        g.box(x0 - .02, x1 + .02, d - .070, d - .064, zc - .008, zc + .008, flat('#efe4c8', .9)), g.box((x0 + x1) / 2 - .008, (x0 + x1) / 2 + .008, d - .072, d - .066, z0 - .02, z1 + .02, flat('#efe4c8', .9))
        for s in (-1, 1):
            g.tube([((x0 + x1) / 2, d - .075, zc), ((x0 + x1) / 2 + s * .10, d - .08, zc + .07), ((x0 + x1) / 2 + s * .13, d - .08, zc + .0), ((x0 + x1) / 2, d - .075, zc)], .009, flat('#efe4c8', .9), 5)
        g.build()


def glass(x, d, z, kind='dark'):
    """a station's glass, 22 units across: brass ring with six screws, a dome of glass. dark, amber or green"""
    g, br = G('station ring'), flat('#c89a44', .28, .6, .7)
    g.lathe([(.265, -.004), (.265, -.05), (.30, -.075), (.345, -.075), (.375, -.045), (.38, -.004)][::-1], x, d, z, br, 34, 'y')
    for k in range(6):
        a = k * math.pi / 3 + .52
        g.lathe([(.020, -.074), (.012, -.088), (0, -.089)], x + .325 * math.cos(a), d, z + .325 * math.sin(a), flat('#7a5a24', .4, .5, .6), 6, 'y')
    g.build()
    b = G('station glass')
    if kind == 'dark':
        b.lathe([(0, -.085), (.10, -.080), (.20, -.058), (.27, -.02)], x, d, z, flat('#16241f', .10, .7), 26, 'y')
    else:
        c, hot, rim = dict(amber=('#ffa630', '#ffe0a0', '#c85a10'), green=('#3cd880', '#d0ffe0', '#12804a'))[kind]
        for (ra, ya), (rb, yb), m in (((.0, -.085), (.10, -.080), emit(hot, 4, 2.0)), ((.10, -.080), (.19, -.060), emit(c, 4, 1.7)), ((.19, -.060), (.27, -.02), emit(rim, 3, 1.15))):
            b.lathe([(ra, ya), (rb, yb)], x, d, z, m, 26, 'y')
    b.build()
    h = G('station shine noink')
    m = flat('#7a8c84', .3) if kind == 'dark' else emit('#ffffff', 2, 1.7)
    h.ring(x, 0, z, .165, .20, d - .072, d - .070, m, 6, 1.9, 2.7)
    h.build()


# ================================================================================================= the home
def tube(K):
    """x 480-516: the brass tube with its slate and its flap"""
    x, d, br = X(498), .95, flat('#b8883a', .24, .6, .75)
    g, dk = G('brass tube'), flat('#7a5a28', .4, .5, .6)
    zz = lambda y: Z(y, d)
    g.lathe([(.27, zz(209)), (.27, zz(205)), (.21, zz(203)), (.19, zz(196)), (.19, zz(101)), (.26, zz(98)), (.36, zz(91.5)), (.385, zz(89.5)), (.36, zz(88)), (.32, zz(90)), (.20, zz(97))], x, d, 0, br, 34)
    g.lathe([(0, zz(97)), (.21, zz(97))], x, d, 0, flat('#0c0a08', .9), 20)
    for y in (120, 159, 186):
        g.lathe([(.19, zz(y + 1.6)), (.225, zz(y + 1.2)), (.225, zz(y - 1.2)), (.19, zz(y - 1.6))], x, d, 0, dk, 28)
    for y in (108, 190):
        g.box(x - .30, x + .30, d + .1, WD, zz(y + 1.5), zz(y - 1.5), dk)
    # the flap
    f = d - .235
    g.box(x - .30, x + .30, f, d, zz(182), zz(160), br)
    g.box(x - .245, x + .245, f - .035, f, zz(180.4), zz(163.4), flat('#caa050', .22, .6, .75))
    g.rod((x - .27, f - .03, zz(162)), (x + .27, f - .03, zz(162)), .028, dk, 8)
    g.tube([(x - .09, f - .04, zz(176)), (x - .09, f - .10, zz(177)), (x + .09, f - .10, zz(177)), (x + .09, f - .04, zz(176))], .014, dk, 6)
    # leather strap and two empty cases on hooks
    g.lathe([(.205, zz(104.4)), (.212, zz(103.4)), (.205, zz(102.4))], x, d, 0, flat('#6a3a22', .7), 24)
    for s, q in ((-1, 0), (1, 3)):
        e = x + s * .50
        g.tube([(x + s * .2, d, zz(106)), (e, d - .02, zz(106)), (e, d - .02, zz(108 + q))], .012, dk, 5)
        g.lathe([(.075, 0), (.085, .02), (.085, .06), (.07, .07), (.07, .30), (.085, .31), (.085, .35), (.05, .37), (0, .37)], e, d - .02, zz(124 + q), flat('#c8a060', .3, .5, .5) if s < 0 else flat('#8a6a5a', .4), 14)
        g.lathe([(.088, .02), (.092, .04), (.088, .06)], e, d - .02, zz(124 + q), flat('#4a2a1c', .8), 14)
    g.build()
    pic(tag('SEND', 120, 44), 492, 504, 166.4, 171, f - .045, name='flap plate sharp')
    # the slate: the engine writes the number of services on it. Its frame is made of match ends
    sd = d - .34
    g, r = G('slate'), random.Random(9)
    g.box(X(484), X(512), sd, sd + .05, zz2(156, sd), zz2(126, sd), flat('#2c3436', .75))
    for i in range(24):
        u = 484 + 28 * (i + .5) / 24
        for y in (126.4, 155.6):
            g.box(X(u) - .020, X(u) + .020, sd - .03, sd + .02, zz2(y + 1.3, sd), zz2(y - 1.3, sd), flat(r.choice(('#c8a060', '#a87c44', '#d8b478')), .8), top=flat('#b83428'))
    for i in range(14):
        y = 128.6 + 25 * (i + .5) / 14
        for u in (484.4, 511.6):
            g.box(X(u) - .048, X(u) + .048, sd - .03, sd + .02, zz2(y + .55, sd), zz2(y - .55, sd), flat(r.choice(('#c8a060', '#a87c44', '#d8b478')), .8))
    g.tube([(X(486), sd, zz2(127, sd)), (x, d - .2, zz(119)), (X(510), sd, zz2(127, sd))], .010, flat('#d8c8a0', .9), 5)
    g.build()
    p = smear()
    pic(p, 485.4, 510.6, 128, 154, sd - .006, name='slate chalk flat')


def zz2(y, d): return Z(y, d)


@ul.drawn
def smear(w=250, h=260):
    """what stays of all the numbers that were wiped off"""
    r, im = random.Random(6), Image.new('L', (w, h), 0)
    dr = ImageDraw.Draw(im)
    for _ in range(7):
        x, y = r.uniform(40, w - 40), r.uniform(40, h - 40)
        dr.arc((x - 90, y - 60, x + 90, y + 60), 190, 350, fill=r.randint(30, 60), width=26)
    q = im.filter(ImageFilter.GaussianBlur(9))
    out = Image.new('RGBA', (w, h), (206, 204, 192, 0))
    out.putalpha(q)
    return out


def spare(lamps_, objs):
    """these lamps do not light these objects: iron in front of its own fire stays dark"""
    if not objs:
        return
    c = bpy.data.collections.new('spared')
    for o in objs:
        if o.type == 'MESH':
            c.objects.link(o)
    for q in c.collection_objects:
        q.light_linking.link_state = 'EXCLUDE'
    for l in lamps_:
        l.light_linking.receiver_collection = c


def stove(K):
    """x 526-566: everything looks at it"""
    with grab() as o:
        _stove(K)
    K.stove_ = o


def _stove(K):
    hot = warm(K)
    x, d = X(546), .56
    ir, lo, nk = paint('#262426', .35, .3, .4, under='#5a4c46', metal=.3), flat('#4c4642', .4, .5, .5), flat('#a8a49c', .25, .6, .8)
    g = G('hearth')
    g.box(X(523), X(571), -.04, 1.34, 0, .28, brick('#a86048', '#8a4838', '#9a8472', grime=.6, soot=0.), top=slabtop())
    g.build()
    g, b = G('stove'), .285
    for a in (.7, 2.44, 3.84, 5.58):
        g.tube([(x + .30 * math.cos(a), d + .26 * math.sin(a), b + .26), (x + .42 * math.cos(a), d + .36 * math.sin(a), b + .16), (x + .40 * math.cos(a), d + .34 * math.sin(a), b)], [.05, .04, .055], ir, 8)
    g.lathe([(.30, b + .15), (.40, b + .18), (.42, b + .24), (.36, b + .27), (.42, b + .34), (.52, b + .50), (.555, b + .66), (.53, b + .80), (.44, b + .92), (.40, b + .96), (.47, b + 1.0), (.50, b + 1.03), (.49, b + 1.06), (0, b + 1.06)],
            x, d, 0, ir, 44)
    for z, q in ((b + .27, .375), (b + .94, .425), (b + 1.03, .505)):
        g.lathe([(q, z - .018), (q + .022, z), (q, z + .018)], x, d, 0, nk, 44)
    g.ring(x, 0, b + .20, .50, .535, d - .02, d + .02, nk, 3, math.pi * 1.1, math.pi * 1.2)
    zc = .285 + .70                                                             # the fire door, middle (546, 186)
    f = d - .60
    g.box(x - .36, x + .36, f, d - .2, zc - .29, zc + .28, ir)
    g.box(x - .39, x + .39, f - .012, f + .02, zc + .27, zc + .31, nk), g.box(x - .39, x + .39, f - .012, f + .02, zc - .32, zc - .28, nk)
    for s in (-1, 1):
        g.rod((x + s * .36, f - .03, zc - .24), (x + s * .36, f - .03, zc + .23), .022, nk, 8)
    g.tube([(x + .32, f - .02, zc - .04), (x + .42, f - .12, zc - .02), (x + .42, f - .12, zc + .06)], .016, flat('#d0a048', .3, .6, .6), 6)
    g.ring(x, 0, b + 1.06, .10, .30, d - .02, d + .02, ir, 3, .1, .2)
    # pipe up to y 60, then into the wall
    pd, px = d + .28, X(559)
    zt = Z(62, pd)
    g.tube([(x + .2, d + .15, b + 1.0), (px, pd, b + 1.14), (px, pd, zt - .12), (px, pd + .10, zt), (px, WD + .35, zt)], .105, metal('#5a524e', .4, .3, .5), 20)
    for y in (168, 142, 118, 86, 70):
        zz = Z(y, pd)
        g.lathe([(.106, zz - .025), (.122, zz - .01), (.122, zz + .01), (.106, zz + .025)], px, pd, 0, nk if y == 168 else ir, 20)
    g.lathe([(.22, 0), (.22, -.03), (.105, -.05)], px, WD + .30, zt, metal('#8a7a5a', .4), 20, 'y')
    bz = Z(93, pd)                                                              # the brace: a towel rail for socks
    g.tube([(X(529), pd - .02, bz), (X(564), pd - .02, bz)], .014, nk, 7)
    g.tube([(X(530), pd - .02, bz), (X(530), WD + .3, bz + .03)], .012, nk, 6)
    g.build()
    # behind mica: coals, or a dark hole with the ash of 1939
    bars = G('stove bars')
    for k in range(4):
        u = x - .30 + .20 * k
        bars.box(u - .012, u + .012, f - .012, f + .0, zc - .25, zc + .24, ir)
    bars.build()
    if hot:
        def fire(i):
            q, r = G('fire%d noink' % i), random.Random(20 + i)
            q.box(x - .315, x + .315, f + .004, f + .012, zc - .25, zc + .24, emit('#f04a10', 6, 2.0))
            for k in range(9):
                u = x - .27 + k * .068 + r.uniform(-.02, .02)
                h = r.uniform(.16, .40) * (1 - .35 * abs(k - 4) / 4)
                for w, hh, c, cam in ((.066, h * 1.1, '#ff8020', 3.0), (.040, h * .76, '#ffb840', 3.8), (.020, h * .42, '#fff0b0', 4.6)):
                    y = f + .003 - .0008 * cam
                    q.poly([(u - w, y, zc - .24), (u + w, y, zc - .24), (u + w * .7, y, zc - .24 + hh * .5), (u + r.uniform(-.02, .02), y, zc - .24 + hh), (u - w * .7, y, zc - .24 + hh * .5)], emit(c, 7, cam))
            for k in range(10):
                q.ball(x - .28 + k * .062, f - .002, zc - .235, .036, emit(r.choice(('#ff5a18', '#ff8a28', '#e84410')), 5, 3.0), 7, ry=.004)
            q.build()
        poses(K, 'fire', (535, 557, 176, 196), 3, 6, fire, sync=False)
        K.glow(546, 186, 60, '#ff9a48', .22, flicker='flame', rim=.8)
        K.glow(540, 214, 110, '#ff9038', .10, flicker='flame', rim=.4)
    else:
        q = G('ash')
        q.box(x - .315, x + .315, f + .004, f + .012, zc - .25, zc + .24, flat('#171314', .9))
        for k in range(9):
            q.ball(x - .26 + k * .065, f, zc - .235, .04, flat('#5a5452' if k % 3 else '#7a706a', .95), 7, ry=.004)
        q.build()
    # the kettle; its hole is mended with a riveted penny
    g, kz, kd = G('kettle'), b + 1.062, d - .10
    en = paint('#3f7a88', .22, .25, .25, under='#2a2c30')
    kx = X(543)
    g.lathe([(.17, 0), (.205, .02), (.20, .14), (.14, .24), (.075, .265), (.08, .28), (.03, .30), (.035, .33), (0, .345)], kx, kd, kz, en, 26)
    g.tube([(kx + .17, kd, kz + .10), (kx + .27, kd, kz + .17), (kx + .33, kd, kz + .27)], [.045, .034, .024], en, 9)
    g.tube([(kx + .17 * math.cos(a * .35), kd, kz + .22 + .22 * math.sin(a * .35)) for a in range(10)], .016, lo, 7)
    g.lathe([(.040, -.004), (.040, -.014), (0, -.016)], kx - .06, kd - .20, kz + .10, flat('#d8804a', .25, .6, .7), 14, 'y')
    for q in (-1, 1):
        g.ball(kx - .06 + q * .024, kd - .217, kz + .10, .008, flat('#6a3820', .4), 5)
    # the tea tin with the spoon that belongs on the board
    sx = X(566.5)
    g.lathe([(.11, 0), (.115, .005), (.115, .26), (.105, .265), (.105, .22), (0, .22)], sx, 1.16, .282, paint('#c0503a', .35, .3, .3, under='#c8c0a8'), 18)
    g.build()
    g = G('tea shelf')
    td = WD - .30
    g.box(X(560), X(574), td, WD - .06, Z(173.4, td), Z(172, td), wood('#7a4e30'))
    tz = Z(172, td) + .002
    g.lathe([(.12, 0), (.125, .005), (.125, .26), (.11, .27), (.11, .22), (0, .22)], X(567), td + .14, tz, paint('#c8a03c', .35, .25, .3, under='#c8c0a8'), 18)
    g.rod((X(567), td + .13, tz + .2), (X(569.4), td + .10, tz + .42), .010, flat('#d8dce0', .2, .7, .8), 5)
    g.ball(X(569.6), td + .10, tz + .44, .032, flat('#d8dce0', .2, .7, .8), 8, rz=.045, ry=.01)
    g.build()
    pic(tag('TEA', 70, 40, '#efe4c8', '#5a2a20'), 564.4, 569.6, 165.4, 168.8, td - .003, name='tea sharp')
    if hot:
        K.add_ambient('steam', 552, 163, rate=1.0)
    # calendar
    y = 'day' if has(K, 'day') else ''
    g = G('nail')
    g.rod((X(538), WD - .05, Z(124.6, WD)), (X(538), WD - .20, Z(124.4, WD)), .012, iron(), 5)
    g.build()
    pic(calendar_(1988 if y else 1939), 526.4, 550.4, 125.6, 150.4, WD - .165, name='calendar solid sharp')
    # S5: a door in the warm bricks. STAFF
    md, mx, ZA = -.046, X(533), .245

    def door(i):
        q = G('mouse door%d' % i)
        q.ring(mx, 0, .125, .0, .098, md - .003, md, flat('#0c0808', .9), 10, 0, math.pi), q.box(mx - .098, mx + .098, md - .003, md, .012, .125, flat('#0c0808', .9))
        c = paint('#3a7a5a', .4, .2, .3)
        w = (.19, .16, .125)[i]
        q.slab([(mx - .095, .016), (mx - .095 + w, .016), (mx - .095 + w, .16)] + [(mx - .095 + w / 2 + w / 2 * math.cos(a * .52), .16 + .052 * math.sin(a * .52)) for a in range(1, 6)] + [(mx - .095, .16)], md - .02 - .02 * i, md - .006, c)
        q.ball(mx - .095 + w * .84, md - .03 - .02 * i, .10, .011, flat('#e0b050', .3, .6, .6), 6)
        if i == 2:
            q.ball(mx + .062, md - .035, .055, .030, flat('#8a7a72', .9), 8), q.ball(mx + .052, md - .068, .048, .012, flat('#f09a8c', .4), 6)
            q.ball(mx + .070, md - .058, .072, .007, flat('#080606', .1), 5)
        q.build()
    poses(K, 'mouse', (528, 538, 206, 216), 3, 6, door, mode='pingpong', wait=[22, 38], runs=1)
    pic(tag('STAFF', 96, 34), 537.4, 545, 207.4, 210.2, md - .006, name='staff sharp')
    g = G('coal')                                                               # the scuttle: a school's name scratched out
    sx, sd, r = X(577), .28, random.Random(3)
    g.lathe([(.16, 0), (.17, .02), (.24, .36), (.26, .44), (.245, .44), (.16, .05)], sx, sd, 0, paint('#50545a', .4, .4, .5, under='#8a7a6a'), 20)
    for k in range(22):
        a, q = r.uniform(0, 6.28), r.uniform(0, .17)
        g.ball(sx + q * math.cos(a), sd + q * math.sin(a), .40 + r.uniform(0, .10) * (1 - q * 4), r.uniform(.04, .07), flat('#1c1a1e', .3, .6), 5)
    g.rod((sx + .1, sd - .1, .4), (sx + .30, sd - .2, .72), .018, iron(), 6)
    g.build()
    pic(hand(('LINE 4',), 200, 80, '#f0e6cc', .9, 'BebasNeue-Regular.ttf'), 572, 582, 202.6, 207, sd - .235, name='scuttle sharp')


def slabtop(): return stone('#7c6a5e', grime=.5)


def shelf(K):
    """x 570-640: the painted window, LOST PROPERTY, two empty boards, the bench where he wakes up"""
    d = WD + .28
    pic(painted_window(has(K, 'sea_open')), 591, 639, 62, 104, d, name='window sharp flat', rough=.8, glow=.22)
    g = G('curtain rod')
    e = d - .16
    g.tube([(X(586), e, Z(60, e)), (X(644), e, Z(60, e))], .018, flat('#c89a48', .3, .6, .6), 8)
    for u in (586, 643):
        g.ball(X(u), e, Z(60, e), .035, flat('#c89a48', .3, .6, .6), 8)
    g.build()
    pic(curtain_(), 587, 603, 59.4, 108, e - .03, name='curtain solid', rough=.95)
    pic(curtain_(True), 628, 643, 59.4, 108, e - .03, name='curtain solid', rough=.95)
    # the shelf
    f, wd = WD - .36, wood('#7c5032', .45, .35, .5)
    g = G('lost shelf')
    x0, x1 = X(571), X(637)
    g.box(x0, x1, WD - .08, WD - .062, Z(152, WD - .08), Z(112, WD - .08), wood('#dcb884', .6, .1, .2))
    for y in (138, 152):
        g.box(x0, x1, f, WD - .06, Z(y, f), Z(y - 2, f), wd)
    for x in (x0, x1 - .05):
        g.box(x, x + .05, f + .03, WD - .06, Z(153, f), Z(111, f), wd)
    g.box(x0 - .05, x1 + .05, f - .04, WD - .06, Z(113.2, f), Z(111, f), wd)
    g.box(x0, x1, f + .0, f + .04, Z(123, f), Z(113, f), wd)
    g.build()
    pic(plate(('LOST PROPERTY',), 620, 96, k=1.05), 573, 635, 113.2, 122.8, f - .012, name='lost sharp', rough=.35)
    for row, y in enumerate((124.4, 138.4)):
        pic(outlines(row), 574, 634, y, y + 11.4, WD - .09, name='pencil sharp flat', glow=.10)
    # the bench
    g = G('bench')
    ul.bench(g, 604, 213, w=2.32, back='#7a4a30', name='LINE 4')
    bz, bd = .468, D(213) + .28
    x0, x1 = X(578), X(606)
    bl = cloth('#8a3a3a', '#c8a468', .16)
    for k in range(4):
        g.box(x0 + .01 * k, x1 - .012 * k, bd - .22 + .008 * k, bd + .20, bz + .005 + k * .062, bz + .060 + k * .062, bl)
    zt = bz + .256
    lx = flat('#a85048', .95)
    g.poly([(x0 + .03, bd - .20, zt), (x1 - .04, bd - .20, zt), ((x0 + x1) / 2, bd - .02, zt + .035)], lx)     # folded like an envelope
    g.poly([(x0 + .03, bd + .19, zt), (x0 + .03, bd - .20, zt), ((x0 + x1) / 2, bd - .02, zt + .035)], cloth('#94403c', '#b08a58', .16))
    g.poly([(x1 - .04, bd - .20, zt), (x1 - .04, bd + .19, zt), ((x0 + x1) / 2, bd - .02, zt + .035)], cloth('#7c3434', '#b08a58', .16))
    g.build()
    pic(tag('NIGHT SHIFT', 170, 36, '#f0e8d0', '#30282c'), 584, 600, 191.6, 195.2, bd - .232, name='tape sharp')
    # the jacket, and the shaft it hangs on
    pic(jacket(), 632.4, 650, 125, 172, -.10, name='jacket solid sharp', rough=.95)
    g = G('jacket hook')
    g.tube([(X(641.2), .0, Z(125, 0)), (X(641.2), -.12, Z(125.6, -.12)), (X(641.2), -.12, Z(127, -.12))], .016, flat('#c8a050', .3, .6, .6), 6)
    g.build()


def letters(K):
    """x 648-694: twelve pigeonholes. S9: the only one that has been dusted is the one that has no name"""
    g, x0, x1, z0, z1 = G('dead letters'), X(650), X(694), Z(178, -.3), Z(121, -.3)
    wd, bk = wood('#7a4c2e', .4, .35, .4), flat('#241812', .9)
    W, H = (x1 - x0) / 3, (z1 - z0) / 4
    g.box(x0, x1, -.03, 0, z0, z1, bk)
    for i in range(4):
        g.box(x0 + W * i - .016, x0 + W * i + .016, -.30, -.03, z0, z1, wd)
    for j in range(5):
        g.box(x0 - .03, x1 + .03, -.31, -.03, z0 + H * j - .016, z0 + H * j + .016, wd)
    g.box(x0 - .05, x1 + .05, -.34, 0, z1 + .016, z1 + .05, wd)
    names, r = ('MILL ST', 'ROPEWALK', 'TANNER ST', 'ELM COURT', 'WINCH LANE', 'SALT ST', 'FERRY RD', 'COAL ST', 'BRICKROW', 'MARSH ST', 'ANCHOR ST', '?'), random.Random(12)
    for n, t in enumerate(names):
        i, j = n % 3, 3 - n // 3
        a, b = x0 + W * i + .03, z0 + H * j + .018
        if t == '?':
            g.box(a, a + W - .06, -.29, -.04, b, b + .004, wood('#c08450', .15, .1, .1)), g.box(a, a + W - .06, -.045, -.036, b, b + H - .05, wood('#a87044', .2, .1, .1))
            K.glow(U(a + W / 2), SY(b + H / 2, -.2), 8, '#ffd8a0', .05)
            continue
        q = 0.
        for k in range(r.randint(3, 7)):
            h, t_ = r.uniform(.45, .84) * H, r.uniform(.03, .07)
            ln = r.uniform(-.03, .03)
            g.poly([(a + q, -.26 + .03 * (k % 3), b), (a + q + W * .36, -.26 + .03 * (k % 3), b), (a + q + W * .36 + ln, -.18, b + h), (a + q + ln, -.18, b + h)], flat(r.choice(('#e8dcbc', '#d8c8a0', '#c8b08a', '#dce0d4', '#e0b8a0')), .9))
            if r.random() < .5:
                g.box(a + q + W * .26, a + q + W * .33, -.265 + .03 * (k % 3), -.262 + .03 * (k % 3), b + h * .55, b + h * .75, flat(r.choice(('#b83a30', '#3a6a9a', '#4a7a4a'))))
            q = min(q + t_, W * .52)
    g.build()
    for n, t in enumerate(names):
        i, j = n % 3, 3 - n // 3
        cx, zb = x0 + W * (i + .5), z0 + H * j
        card(tag(t, 130, 34, '#d8a848' if t == '?' else '#a8843c'), cx, zb + .002, W * .80, .11, y=-.325, name='tag sharp', rough=.4)
    pic(plate(('DEAD LETTERS',), 480, 104, k=1.05), 648.4, 695.6, 107.6, 118, -.06, name='dead letters solid sharp', rough=.35)
    # the stand: a shell of pipe
    g, sx, sd = G('umbrella stand'), X(700), -.10
    g.lathe([(.17, 0), (.19, .02), (.19, .10), (.165, .12), (.165, .86), (.195, .88), (.195, .97), (.16, .97), (.15, .3), (0, .3)], sx, sd, 0, paint('#6a5248', .5, .6, .6, under='#9a5a38'), 22)
    for a in range(9):
        t = math.pi + a * math.pi / 8
        g.ball(sx + .195 * math.cos(t), sd + .195 * math.sin(t), .925, .016, flat('#8a7468', .5), 5)
    ul.closed_umbrella(g, sx - .06, sd + .02, 1.42, '#3a4a5a', 1.0, .05)
    if has(K, 'sea_open'):                                                      # the green flag, rolled
        g.rod((sx + .07, sd, .5), (sx + .13, sd, 1.40), .016, wood('#c89a60'), 6)
        g.tube([(sx + .085, sd - .01, .82), (sx + .105, sd - .01, 1.08), (sx + .125, sd - .01, 1.32)], [.03, .055, .035], cloth('#2fa05c', '#3cb86c', .03), 10)
        g.ball(sx + .132, sd, 1.42, .026, flat('#e0b050', .3, .6, .6), 7)
    g.build()


def shaft(K):
    """x 640-800: the raw brick of the shaft, the grille of the lift above, the cage below"""
    g, bk = G('shaft front'), rawbrick()
    zt, zb, zl, zm = Z(-46), Z(116, 0), Z(97, 0), .0
    for a, b in ((640, 702), (792, 880)):
        g.box(X(a), X(b), 0, 1.5, -.1, zt, bk)
    g.build()
    g, st_ = G('shaft edge'), stone('#8c7a6a', grime=.6)
    for k in range(20):                                                         # quoins at the free corner
        w = 6 if k % 2 else 4
        g.box(X(639.4), X(639.4 + w), -.02, .4, -.02 + k * .46, .43 + k * .46, st_)
    g.build()
    # the shaft behind: brick, guide rails, ropes, the counterweight
    g = G('shaft back')
    g.quad(X(698), X(796), -.2, zt, 2.2, brick('#6a4438', '#54342e', '#4a3e3a', grime=.6))
    gr = flat('#4a4642', .5, .5, .5)
    for u in (712, 783):
        g.box(X(u) - .05, X(u) + .05, 1.7, 1.8, 2., zt, gr)
    for u in (741, 745, 749):
        g.rod((X(u), 1.2, 3.3), (X(u), 1.2, zt), .014, flat('#8a8478', .4, .5, .6), 5)
    g.rod((X(772), 1.5, Z(28, 1.5)), (X(772), 1.5, zt), .014, flat('#8a8478', .4, .5, .6), 5)
    g.box(X(765), X(779), 1.42, 1.58, Z(66, 1.42), Z(28, 1.42), paint('#5a4a42', .5, .5, .6))
    for k in range(5):
        g.box(X(765.6), X(778.4), 1.40, 1.42, Z(64 - k * 7, 1.4), Z(59 - k * 7, 1.4), paint('#7a5c4c', .5, .5, .6))
    g.build()
    g, ir = G('grille'), paint('#3e4a44', .45, .5, .5, under='#7a4a34')         # the lattice above the door
    x0, x1, z0, z1 = X(702), X(792), Z(97, .04), zt
    for k in range(7):
        u = x0 + (x1 - x0) * k / 6
        g.box(u - .018, u + .018, .02, .06, z0, z1, ir)
    for k in range(6):
        z = z0 + .15 + k * .95
        g.box(x0, x1, .015, .065, z, z + .05, ir)
        for j in range(6):
            a, b = x0 + (x1 - x0) * j / 6, x0 + (x1 - x0) * (j + 1) / 6
            g.ring((a + b) / 2, 0, z + .50, .15, .172, .03, .05, ir, 18)
    g.box(x0 - .10, x1 + .06, -.10, .22, Z(114, -.1), Z(98, -.1), paint('#4a5a52', .4, .4, .5, under='#7a4a34'))
    for a in (x0 - .05, x1 - .01):
        g.box(a - .06, a + .06, -.08, .22, 0, Z(98, -.08), paint('#4a5a52', .4, .4, .5, under='#7a4a34'))
    ul.rivets(g, [(x0 - .05 + s * (x1 - x0 + .04), -.08, .2 + .5 * k) for k in range(7) for s in (0, 1)], .022, flat('#7a8a80', .5))
    g.build()
    pic(dial(), 706, 790, 99, 113.2, -.125, name='dial sharp', rough=.4)
    with grab() as o:
        q = G('pointer')
        q.slab([(X(748) - .022, Z(111.6, -.2)), (X(748) + .022, Z(111.6, -.2)), (X(748) + .004, Z(104.2, -.2)), (X(748) - .004, Z(104.2, -.2))], -.16, -.150, flat('#a82a20', .4))
        q.lathe([(.035, -.162), (.028, -.180), (0, -.182)], X(748), 0, Z(111.2, -.2), flat('#d8a848', .3, .6, .6), 10, 'y')
        q.build()
    K.sprite('pointer', 'sway', 748, 111.2, o, amp=2, speed=3.1)
    # the cage
    f0, f1, H = .22, 1.72, 3.05
    g, wd, dk = G('cage'), wood('#8a5a36', .4, .3, .4, along='z'), wood('#5a3822', .4, .3, .4)
    a, b = X(705), X(789)
    g.box(a, b, f0, f1, -.03, .035, wood('#6a4a34', .5, .6, .7, along='y'))
    n = 11
    for k in range(n):
        q = a + (b - a) * k / n
        g.box(q, q + (b - a) / n - .008, f1 - .04, f1, .035, 1.28, wd)
    g.box(a, b, f1 - .07, f1 - .03, 1.26, 1.36, dk), g.box(a, b, f1 - .06, f1 - .03, .035, .18, dk)
    g.box(a, b, f1 - .04, f1, 1.36, H, wood('#a87a4c', .45, .2, .3, along='z'))
    g.box(a, b, f1 - .06, f1 - .03, 2.36, 2.42, dk)
    for s in (a, b):
        g.box(s - .03, s + .03, f0, f1, .03, H, ir), g.box(s - .035, s + .035, f0 - .03, f0 + .03, .03, H, flat('#b08a40', .35, .6, .6))
    g.box(a, b, f0 - .03, f0 + .05, H - .10, H + .08, flat('#b08a40', .35, .6, .6))
    for k in range(9):
        q = a + (b - a) * (k + .5) / 9
        g.ring(q, 0, H - .10, .10, .13, f0 - .01, f0 + .02, flat('#b08a40', .35, .6, .6), 8, math.pi, 2 * math.pi)
    ul.scissor(g, X(706), X(788), .05, 2.35, f0 + .05, flat('#8c7444', .4, .6, .6), .98)
    # a ride of forty feet is long: a stool, a cushion, a shaving mirror
    sx, sd = X(772), 1.05
    g.lathe([(.20, .52), (.21, .54), (.21, .57), (0, .57)], sx, sd, 0, dk, 20)
    for t in (.6, 2.5, 4.4):
        g.rod((sx + .13 * math.cos(t), sd + .13 * math.sin(t), .53), (sx + .21 * math.cos(t), sd + .21 * math.sin(t), .03), .020, dk, 6)
    g.ball(sx, sd, .62, .20, cloth('#3a6a5a', '#c8a868', .06), 16, rz=.06)
    mx, md = X(771), f1 - .10
    g.lathe([(.17, 0), (.17, -.03), (.145, -.04)], mx, md, Z(160, md), flat('#c89a44', .3, .6, .6), 26, 'y'), g.lathe([(0, -.035), (.146, -.036)], mx, md, Z(160, md), flat('#aabcc0', .08, .8, .5), 26, 'y')
    g.box(mx - .16, mx + .16, md - .14, md + .04, Z(168.4, md), Z(167.4, md), dk)
    g.lathe([(.035, 0), (.04, .10), (.03, .10), (0, .09)], mx + .08, md - .07, Z(167.4, md), flat('#e8e4d8', .3), 10)
    g.rod((mx - .06, md - .07, Z(167.4, md)), (mx - .06, md - .07, Z(163.4, md)), .014, flat('#d8b070', .5), 6)
    # the speaking tube: a cork on a chain
    tx, br = X(735), flat('#c89a44', .28, .6, .7)
    g.tube([(tx, f1 - .08, Z(120, f1)), (tx, f1 - .08, Z(144, f1)), (tx, f1 - .16, Z(147, f1)), (tx, f1 - .26, Z(147, f1))], .030, br, 9)
    g.lathe([(.035, 0), (.085, -.09), (.09, -.10), (.02, -.02)], tx, f1 - .25, Z(147, f1 - .25), br, 16, 'y')
    g.ball(tx, f1 - .36, Z(147, f1 - .36), .05, wood('#c89a60'), 9)
    g.wire((tx + .04, f1 - .34, Z(147, f1 - .34)), (tx + .16, f1 - .1, Z(142, f1 - .1)), .10, .008, br, 8)
    g.build()
    pic(tag('UP', 90, 44, GREEN, CREAM, DECO), 729.6, 740.4, 152.6, 157.6, f1 - .075, name='up sharp')
    if has(K, 'kettle_open'):
        pic(plate(('WIPE YOUR FEET',), 420, 96, '#efe6cc', '#8a2a28', 1.0, 'BebasNeue', '#8a2a28'), 706.4, 744, 174.6, 184.4, f0 - .04, name='feet solid sharp', rough=.4)
    # the miner's lamp, first light of the place, and a moth
    lx, ld = X(712), -.42
    lz = Z(112, ld)
    g = G('miner lamp')
    g.tube([(X(709), -.06, Z(97, -.06)), (X(709.6), -.3, Z(96, -.3)), (lx, ld, Z(98, ld)), (lx, ld, lz + .2)], .016, ir, 6)
    bz = flat('#b89048', .3, .6, .6)
    g.lathe([(.08, -.17), (.09, -.15), (.09, -.08), (.07, -.07)], lx, ld, lz, bz, 14), g.lathe([(.07, .09), (.085, .11), (.075, .17), (.03, .21), (0, .22)], lx, ld, lz, bz, 14)
    for t in range(5):
        a_ = t * 1.257
        g.rod((lx + .075 * math.cos(a_), ld + .075 * math.sin(a_), lz - .08), (lx + .075 * math.cos(a_), ld + .075 * math.sin(a_), lz + .1), .008, bz, 5)
    g.build()
    q = G('miner glass noink')
    q.lathe([(.05, -.07), (.062, 0), (.05, .09)], lx, ld, lz, emit('#e4f0dc', 6, 2.0 if warm(K) else 3.0), 12)
    q.build()
    K.glow(712, 112, 40, '#d4ecd8', .10 if warm(K) else .26, rim=.4)

    def moth(i):
        q, a_ = G('moth%d noink' % i), i * math.pi / 3
        mx_, mz = lx + .27 * math.cos(a_), lz + .02 + .13 * math.sin(a_ * 2)
        w = .03 if i % 2 else .055
        for s in (-1, 1):
            q.poly([(mx_, ld - .1, mz - .02), (mx_ + s * w, ld - .1, mz + .045), (mx_ + s * w * .9, ld - .1, mz - .03)], flat('#e8dcc0', .9))
        q.build()
    poses(K, 'moth', (702, 722, 103, 121), 6, 9, moth, sync=False)
    # the depth in chalk, and under the forty a small smile
    for t, y in (('20', -8), ('30', 82), ('40', 172)):
        pic(hand((t,), 90, 70, size=.95), 794.2, 800.6, y - 3.2, y + 3.2, -.008, name='feet chalk sharp flat')
        pic(hand(('_',), 90, 30, size=2.2), 794.2, 800.6, y + 2, y + 5.4, -.008, name='feet line sharp flat')
    pic(smile(), 794.6, 800.2, 179.6, 185, -.008, name='smile sharp flat')
    pic(hand(('ONE PAIR OF', 'BOOTS AT', 'A TIME'), 260, 200, '#d8d0bc'), 660, 688, 62, 84, -.008, name='chalk boots sharp flat')


@ul.drawn
def smile(w=80, h=80):
    p = ul.Pen(w, h)
    p.arc(40, 34, 26, 26, 20, 160, '#f0ead8', 7)
    p.ell(28, 26, 4.5, 6, '#f0ead8'), p.ell(52, 26, 4.5, 6, '#f0ead8')
    return p.done()


def chairs(K):
    """the one chair stands in the lids of jam jars, so that it does not scratch the bricks"""
    def one(u, y, c, seat, flip=False):
        g, x, d, wd = G('chair%d' % u), X(u), D(y), wood(c, .5, .35, .5)
        s = -1 if flip else 1
        for a in (-.20, .20):
            for b in (-.16, .26):
                g.lathe([(.062, .003), (.062, .025), (.052, .026), (.05, .012), (0, .012)], x + a, d + b, 0, flat('#d0a850', .3, .6, .6), 14)
                g.rod((x + a, d + b, .012), (x + a * .92, d + b, .47), .021, wd, 7)
            g.rod((x + a * .95, d - .16, .22), (x + a * .95, d + .26, .22), .012, wd, 5)
        g.box(x - .22, x + .22, d - .20, d + .29, .46, .50, wd)
        g.ball(x, d + .04, .515, .20, cloth(seat, shade(seat, .15), .05), 14, rz=.035, ry=.21)
        for a in (-.19, .19):
            g.tube([(x + a, d + .27, .48), (x + a * 1.04, d + .30, .8), (x + a, d + .35, 1.12)], .021, wd, 7)
        g.sheet(lambda e, t: (x - .19 + .38 * e, d + .335 + .03 * math.sin(e * 3.14), 1.0 + .13 * t + .025 * math.sin(e * 3.14)), 8, 2, wd)
        for a in (-.10, 0, .10):
            g.rod((x + a, d + .28, .50), (x + a, d + .345, 1.02), .012, wd, 6)
        g.build()
    one(466, 228, '#7a4c30', '#8a3c34')
    if has(K, 'salt_open'):
        one(636, 220, '#4c6a5c', '#c09a50', True)
    # the lunch tin: R. DOYLE, SHIFT TWO. It stands in reach of the chair
    g, x, d = G('lunch tin'), X(485), D(219)
    m = paint('#4a6a7a', .35, .5, .45, under='#b0b0a4')
    g.box(x - .22, x + .22, d, d + .24, .0, .20, m)
    g.lathe([(0, x - .22), (.12, x - .22), (.12, x + .22), (0, x + .22)], d + .12, .20, 0, m, 18, 'z') if False else g.prism([(d + .12 + .12 * math.cos(a * .3927), .205 + .11 * math.sin(a * .3927)) for a in range(9)], x - .22, x + .22, m, True)
    g.tube([(x - .07, d + .12, .31), (x - .07, d + .12, .37), (x + .07, d + .12, .37), (x + .07, d + .12, .31)], .011, iron(), 5)
    for a in (-.13, .13):
        g.box(x + a - .02, x + a + .02, d - .012, d, .15, .24, flat('#d0b060', .3, .6, .6))
    g.build()
    pic(tag('R. DOYLE', 120, 40, '#efe4c8', '#28202c'), 481, 489, 214.4, 217.4, d - .008, name='lunch sharp')


# ================================================================================================= what comes with the stations
def cat(K):
    """salt: she sits on LOST PROPERTY, her back to us, and looks out of the painted window"""
    x, d, z = X(622), WD - .16, Z(111, WD - .36) + .01
    m = salt_()
    g = G('salt cat')
    g.lathe([(.0, 0), (.17, .0), (.19, .06), (.175, .18), (.13, .32), (.10, .42), (.085, .47)], x, d, z, m, 9, smooth=False)
    g.lathe([(0, -.115), (.07, -.10), (.115, -.03), (.115, .04), (.06, .10), (0, .11)], x + .01, d, z + .55, m, 9, smooth=False)
    for s in (-1, 1):
        g.poly([(x + .01 + s * .105, d - .02, z + .60), (x + .01 + s * .02, d - .02, z + .65), (x + .01 + s * .095, d - .01, z + .75)], m), g.poly([(x + .01 + s * .105, d + .03, z + .60), (x + .01 + s * .02, d + .03, z + .65), (x + .01 + s * .095, d - .005, z + .75)][::-1], m)
    g.tube([(x + .12, d - .12, z + .04), (x + .26, d - .18, z + .035), (x + .33, d - .19, z - .06), (x + .30, d - .20, z - .20), (x + .34, d - .20, z - .27)], [.045, .04, .036, .032, .02], m, 6)
    r = random.Random(4)
    for k in range(16):
        a, h = r.uniform(3.4, 6.1), r.uniform(.0, .3)
        q = r.uniform(.016, .034)
        cx, cy, cz = x + .19 * math.cos(a), d + .19 * math.sin(a), z + h
        g.box(cx - q, cx + q, cy - q, cy + q, cz, cz + 2 * q, m)
    g.build()


def salt_():
    from scn.shade import Sh, cached
    s = Sh('saltcat')
    n = s.noise(s.uv(), 9., 3, .5)
    return s.pbr(s.mix(n, lin('#cfc8ea'), lin('#fffaf2')), .35, spec=.5, emit=lin('#b8b0dc'), estr=.10)


def radio(K):
    d = WD - .34
    g, wd = G('radio shelf'), wood('#7a4e30')
    # on two brackets above the calendar, 1620 on a strip of tape
    x, z = X(541), Z(121.6, d)
    g.box(X(529), X(553), d - .02, WD - .05, z - .045, z, wd)
    for a in (-.32, .32):
        g.tube([(x + a, WD - .06, z - .30), (x + a, d + .04, z - .05)], .014, iron(), 5)
    c = wood('#a0643a', .3, .2, .3)
    g.slab([(x - .30, z), (x + .30, z), (x + .30, z + .30), (x + .22, z + .42), (x - .22, z + .42), (x - .30, z + .30)], d, d + .22, c, True)
    g.box(x - .25, x + .04, d - .008, d, z + .08, z + .32, cloth('#d0b070', '#a88a50', .012))
    g.box(x + .07, x + .26, d - .010, d, z + .19, z + .31, emit('#ffd070', 2, 1.8))
    g.box(x + .15, x + .16, d - .013, d - .010, z + .19, z + .31, flat('#a82a20'))
    for a in (.11, .22):
        g.lathe([(.032, 0), (.028, -.03), (0, -.032)], x + a, d - .002, z + .10, flat('#e8dcc0', .3), 10, 'y')
    g.tube([(x + .2, d + .1, z + .42), (x + .24, d + .1, z + .9), (x + .16, d + .12, z + 1.25)], .007, flat('#c8c8c0', .3), 4)
    g.build()
    pic(tag('1620', 90, 34, '#f4ecd4', '#28202c', MARK), 542.4, 549, 109, 111.4, d - .014, name='tape sharp')
    K.glow(546, 113, 15, '#ffd080', .12)
    # S4: six odd socks
    pd = .56 + .28 - .05
    bz = Z(93, pd)
    for i, (n, c, e) in enumerate(((3, '#b84034', '#e0b050'), (7, '#3a6a8a', '#d8d0b8'), (12, '#5a7a4a', '#c85a3a'), (14, '#c8923a', '#5a3a5a'), (21, '#6a4a7a', '#8ab0a0'), (40, '#4a4a50', '#d86a4a'))):
        u = 529.4 + i * 4.75
        pic(sock(n, c, e), u, u + 5.6, 92.2, 104.6 + (i % 3) * .9, pd - .012 * i, name='sock%d solid sharp' % n, rough=.95)
    # the fern in its fire bucket
    x, d = X(519), .55
    g = G('fire bucket')
    g.lathe([(.15, 0), (.16, .01), (.21, .33), (.22, .34), (.20, .34), (.18, .28), (0, .28)], x, d, 0, paint('#c0382c', .35, .4, .3, under='#8a8a80'), 20)
    g.build()
    g, r = G('fern noink'), random.Random(7)
    for k in range(17):
        a, l, h = r.uniform(0, 6.28), r.uniform(.22, .36), r.uniform(.22, .42)
        p0 = None
        for q in range(9):
            t = q / 8
            p1 = (x + math.cos(a) * l * t, d + math.sin(a) * l * .8 * t, .30 + h * math.sin(t * 2.3))
            if p0:
                w = .055 * (1 - t) + .008
                nx, ny = -math.sin(a), math.cos(a)
                for s in (-1, 1):
                    g.poly([p0, p1, (p1[0] + s * nx * w - math.cos(a) * .0, p1[1] + s * ny * w, p1[2] - .012), ], leaf('#4a8a48', '#79b05a'))
            p0 = p1
    g.build()


def bulbs(K):
    """a string of warm bulbs, a runner, a swept floor"""
    pts = [(240, 74), (340, 80), (440, 74), (540, 78), (634, 72)]
    ul.bulbstring(K, 'bulbs', pts, step=.98, sag=.24, d=.75, colors=('#ffc870',), power=15 if not has(K, 'day') else 15, dead=.0, buzz=True)
    ul.bulbstring(K, 'bulbs2', [(634, 72), (702, 80)], step=.9, sag=.14, d=-.45, colors=('#ffc870',), power=7, dead=.0, buzz=False)
    for u in (290, 390, 490, 587, 668):
        K.glow(u, 84, 34, '#ffcc80', .09)
    geo.floor_card(runner(), X(585), D(242), X(210), D(222) - D(262), .012, .95, name='floor runner flat')


@ul.drawn
def runner(w=2100, h=400):
    """x 480-690, y 222-262: made from the uniforms of men who grew out of them. Dark, wide stripes: people have to stand out on it"""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    col = np.full((h, w, 3), (88, 68, 63), np.float32)
    e = np.minimum(np.minimum(yy, h - yy) / 1., np.minimum(xx, w - xx) / 1.4)
    col[(e < 74)] = (70, 78, 74)
    col[(e < 60) & (e > 44)] = (122, 102, 76)
    d = np.abs(np.mod(xx, 300) - 150) / 150 + np.abs(yy - h / 2) / 118
    col[(d < .70) & (e > 74)] = (104, 72, 63)
    col[(d < .30) & (e > 74)] = (112, 82, 68)
    f = ul._field(w, h, 5, 3)
    col *= (.90 + .10 * f + .07 * ul._field(w, h, 90, 4))[..., None] * (1 + .03 * np.sign(np.sin(yy * 1.0)))[..., None]
    al = np.full((h, w), 255.)
    al[(xx < 34) | (xx > w - 34)] = np.where(np.mod(yy, 14) < 8, 255, 0)[(xx < 34) | (xx > w - 34)]
    return Image.fromarray(np.dstack([np.clip(col, 0, 255), al]).astype(np.uint8))


def frame_time(K):
    d = WD - .14
    g, br = G('timetable'), wood('#6a3f26', .3, .2, .3)
    g.box(X(228.4), X(249.6), d, WD - .05, Z(153, d), Z(125, d), br)
    g.build()
    pic(timetable(), 230, 248, 126.4, 151.6, d - .008, name='timetable sharp', rough=.35)
    with grab() as o:
        q = G('second hand')
        cz = Z(126.4 + 25.2 * 214 / 340, d)
        q.box(X(239) - .008, X(239) + .008, d - .03, d - .025, cz - .05, cz + .20, flat('#d02a20', .4))
        q.lathe([(.018, -.004), (0, -.006)], X(239), d - .03, cz, flat('#d02a20', .4), 8, 'y')
        q.build()
    K.sprite('second_hand', 'spin', 239, 126.4 + 25.2 * 214 / 340, o, speed=6, squash=.951)


def party(K):
    """Opening Day: garlands, and two inspectors who play cards on the deck of the car"""
    g, r = G('garland noink'), random.Random(11)
    cols = ('#e8b03a', '#d8443a', '#f0e4c8', '#3f9a78', '#5a8ac0')
    pts = [(240, 62), (322, 66), (400, 61), (476, 66), (556, 62), (636, 60)]
    d, n = .50, 0
    for (a, ya), (b, yb) in zip(pts, pts[1:]):
        m = round((b - a) / 3.4)
        for k in range(m):
            t = (k + .5) / m
            u, y = a + (b - a) * t, ya + (yb - ya) * t + 22 * 4 * t * (1 - t) * .62
            x, z, s = X(u), Z(y, d), .105
            c = flat(cols[n % 5], .9)
            n += 1
            g.ring(x, 0, z, s * .60, s, d - .05 + .05 * (k % 2), d - .02 + .05 * (k % 2), c, 12)
    g.build()
    zt = .69                                                                    # they sit on the deck, the cards between them
    pose_, low = 'sit', 0.

    def cards_(i):
        q = G('cards%d noink' % i)
        q.box(X(170), X(188), .22, .62, zt + .002, zt + .16, wood('#8a6238'))
        for u in (152, 206):                                                    # two crates of lamp oil make two chairs
            q.box(X(u - 7), X(u + 7), .64, 1.0, zt + .002, zt + .46, wood('#9a7044', .5, .4, .5))
            q.box(X(u - 7.6), X(u + 7.6), .63, 1.01, zt + .20, zt + .26, wood('#6a4a2c', .5, .4, .5))
        for k in range(5 + (i == 3)):
            x = X(173.4 + k * 2.6)
            q.poly([(x, .28 + .06 * (k % 3), zt + .165), (x + .075, .28 + .06 * (k % 3), zt + .165), (x + .075, .38 + .06 * (k % 3), zt + .167), (x, .38 + .06 * (k % 3), zt + .167)], flat('#fbf4e0', .6))
        if i in (1, 2):                                                         # one card is on its way
            x, z = X(168 + i * 5), zt + (.34 if i == 1 else .26)
            q.poly([(x, .2, z), (x + .10, .2, z + .02), (x + .09, .2, z + .13), (x - .01, .2, z + .11)], flat('#fbf4e0', .6))
        q.build()
    # the two of them are a picture of their own, so that a script can hang the mugs of the wall behind their heads (z below 2)
    with grab() as o:
        person('insp_brawler', X(152), .60, zt + low, pose_, 0, False, .5)
        person('insp_thrower', X(206), .60, zt + low, pose_, 0, True, .5)
    K.sprite('players', 'still', 179, 206, o, z=2)
    poses(K, 'card_game', (140, 218, 150, 200), 4, 7, cards_, wait=[4.6, 5.4], runs=1)


# ================================================================================================= lamps, front
def lamps(K):
    if warm(K):
        fire = '#ff9038'
        a = lamp('POINT', (X(546), -.75, 1.05), 330, fire, .22)                   # the fire door on everything that looks at it
        b = lamp('SPOT', (X(540), -1.2, 1.9), 900, '#ffa050', .5, at=(X(500), -4.2, 0), spot=128)
        spare((a, b), K.stove_)
        lamp('POINT', (X(546), .05, .52), 16, fire, .10)                          # on the hearth
        lamp('AREA', (X(560), -3.4, 3.4), 250, '#ffb878', 4.5, at=(X(545), 1.4, 2.0), size_y=2.)   # what tile and brick give back
        lamp('POINT', (X(712), -.80, Z(110, -.8)), 40, '#dfe4c8', .10)
        lamp('AREA', (X(747), .5, 2.98), 150, '#ffd8a0', 1.6, (0, 0, 0), size_y=.8)
        lamp('POINT', (X(752), .5, 1.7), 26, '#ffd8a0', .2)
        lamp('AREA', (X(230), -4.5, 5.2), 330, '#c8b8a0', 7., at=(X(230), 1.2, 1.0), size_y=2.)
    else:
        lamp('POINT', (X(712), -1.7, Z(110, -1.7)), 420, '#cfe4d4', .12)
        lamp('SPOT', (X(712), -.7, Z(112, -.7)), 700, '#cfe4d4', .2, at=(X(640), -4.5, 0), spot=130)
        lamp('AREA', (X(747), .5, 2.98), 110, '#d0e4dc', 1.6, (0, 0, 0), size_y=.8)
        lamp('POINT', (X(752), .5, 1.7), 20, '#d0e4dc', .2)
        lamp('AREA', (X(330), -4., 5.0), 190, '#6c90c0', 9., at=(X(330), 1.0, .8), size_y=2.)
    # daylight's poor cousin at the top of the shaft
    lamp('AREA', (X(747), 1.1, Z(-60, 1.1)), 46, '#a8c4d0', 1.8, (0, 0, 0), size_y=1.)


def front(K):
    with grab() as o:
        g, d, x, wd = G('fg chair'), -.6, X(315), wood('#5a3a28')
        for a in (-.42, .42):
            g.tube([(x + a, D(388), -1.6), (x + a * 1.02, D(388) + .02, 1.0), (x + a * .96, D(388) + .06, 2.0)], .055, wd, 9)
        g.sheet(lambda e, t: (x - .42 + .84 * e, D(388) + .05 + .08 * math.sin(e * 3.14), 1.55 + .42 * t + .08 * math.sin(e * 3.14)), 12, 3, wd)
        for a in (-.22, 0, .22):
            g.rod((x + a, D(388) + .05, .8), (x + a, D(388) + .10, 1.6), .035, wd, 7)
        g.build()
    K.front('chair', [(315, 388)], o, parallax=1.2, dark=.45)
    with grab() as o:
        g, x, d = G('fg rope'), X(48), D(388)
        rp = flat('#8a7048', .95)
        for k in range(-5, 5):
            g.tube([(x + (.80 - .03 * (k % 2)) * math.cos(a * .26), d + .9 + .8 * math.sin(a * .26), .09 + .16 * k) for a in range(26)], .085, rp, 8)
        m = paint('#4a3a34', .4)
        lx = X(66)
        g.lathe([(.20, 0), (.22, .03), (.16, .14)], lx, d + .3, .80, m, 16), g.lathe([(.17, .56), (.19, .60), (.09, .76), (0, .80)], lx, d + .3, .80, m, 16)
        g.lathe([(.12, .14), (.16, .26), (.16, .44), (.12, .56)], lx, d + .3, .80, emit('#c88a48', 1, .6), 16)
        g.tube([(lx + .22 * math.cos(a * .35), d + .28, 1.42 + .30 * math.sin(a * .35)) for a in range(10)], .02, m, 6)
        g.build()
    K.front('rope', [(48, 388)], o, parallax=1.2, dark=.45)
    with grab() as o:
        g, d, ir = G('fg bench'), D(388), paint('#2c3a34', .4, .5)
        x = X(672)
        g.box(x - 1.1, x + 1.2, d + .2, d + .34, .92, 1.06, wood('#6a4030'))
        g.tube([(x - .95, d, -1.6), (x - .95, d, .8), (x - .8, d, 1.02), (x + .3, d, 1.04)], .07, ir, 9)
        g.lathe([(.34, 0), (.36, .05), (.33, .10), (.36, .22), (.30, .30), (0, .33)], x + .45, d + .26, 1.06, cloth('#2c4a40', '#38584c', .04), 22)
        g.slab([(x + .12, 1.08), (x + .78, 1.08), (x + .70, 1.13), (x + .2, 1.13)], d - .16, d + .1, flat('#181a1c', .3))
        g.lathe([(.07, 0), (.05, -.02), (0, -.022)], x + .45, d - .09, 1.26, flat('#d8b050', .3, .6, .6), 10, 'y')
        g.build()
    K.front('bench', [(672, 388)], o, parallax=1.2, dark=.45)


def build(K):
    ul.dark(K)
    floor(K)
    mouth(K)
    wall(K)
    lampboard(K)
    railroad(K)
    board(K)
    tube(K)
    stove(K)
    shelf(K)
    shaft(K)
    letters(K)
    chairs(K)
    lamps(K)
    if has(K, 'salt_open'):
        with own(K, 41):
            cat(K)
    if has(K, 'canal_open'):
        with own(K, 42):
            radio(K)
    if has(K, 'kettle_open'):
        with own(K, 43):
            bulbs(K)
    if has(K, 'sea_open'):
        with own(K, 44):
            frame_time(K)
    if has(K, 'day'):
        with own(K, 45):
            party(K)
    pic(crown(), -60, 639.4, -46, 58, WD - .42, name='crown noink flat')
    pic(crown(), 639.6, 860, -46, 58, -.50, name='crown noink flat')
    front(K)
    K.add_ambient('dust_motes', 420, 90, w=330, h=130, rate=1.4)
