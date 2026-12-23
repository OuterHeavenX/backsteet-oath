"""Top of the Wheel: a small warm cabin, and the whole game lying below it like a thing you could pick up.

PICTURE  `cabin`: one brass and cream gondola in the middle of the night, red leather, striped canopy, cut open towards us. Behind and below it Bellwether,
         painted in true perspective from 110 metres up: every district the size of a hand. `wide` (a4_wide): the postcard. A ring of light over the
         sea, centre (480, 235), radius 100, and its other half in the water; one gondola at the very top, lit, with nobody in it (the game draws the two).
LIGHT    The little lamp in the cabin is off, so that one can see out. What warms cream paint and leather is the rim of the wheel overhead, a bow of amber bulbs;
         the cold comes from the sea. The town brings its own colours.
STORIES  From left to right on the map: the sea and nothing on it; Lamplight Pier from above, a string of gold beads with the carousel, the stalls, the bandstand and
         people as large as crumbs; Kettle Street running away from its gate, the Lucky Spoon's red sign, Rosie's roof with the red lamp and one yellow window ("The one
         that's on."); the canal with three bridges and the market on its quay; the pink smear of the Neon Mile with a cocktail glass on a roof and two searchlights;
         the train of the Underline on its arches; the Ironworks with one glowing chimney; the green floodlights of the port; the sheds of the wharf; and above
         all of it, looking down, the hill with its cold white crown. Rosie's lamp stands below the hill: uptown has never heard her.
         In the cabin: the door with the initials of forty summers (I SAW MY HOUSE. / DAD WAS SICK. / low down, in a child's hand, GEORGIE); the rules (REMAIN SEATED. HOLD HATS. HOLD HANDS.);
         the lamp with its label (OFF = STARS); a gull that has not flown anywhere since 1953 and simply takes the wheel; a balloon somebody let go of,
         caught in the canopy; popcorn and two ticket stubs on the boards; the name on the bow: HOME.
STATES   Districts light up one by one, but not as regions: the town sinks 60 units while the wheel turns (`rise(["city"], 60)`), so its lights hang on the same
         parallax (.12) as pictures of their own with `requires` (DISTRICTS below). Previews: LIT=old,neon make.py room bw_gondola shows only these; LIT= shows a dark town, RISE=60 the town as it lies when the cabin is at the top.
         `top_stop` (act4_done): only then can somebody walk about up here. An iron gallery on both sides of the cabin, duckboards, a gate at door `off` (x 60).
FOR THE GAME  layer `city` = sp_city_0 and _1.webp (parallax .12). In `wide` the star of bulbs in the middle is the spin sprite "wheel" (set_spin); rim and gondolas stand still.
         Previews show the town where a normal screen shows it with the camera at x 480 (layer x + 141)."""
import hashlib
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from district.boardwalk import HOURS
from kit import art2d
from kit import life as lf
from kit import pier as pr
from kit import skysea as ss
from kit.arch import *
from scn import geo, post, rig
from scn.all import *

FINAL = any(q in sys.argv for q in ('--final', '--post', '--redo'))
DEN = 3.
if '--d' in sys.argv and float(sys.argv[sys.argv.index('--d') + 1]) != 1:
    DEN = float(sys.argv[sys.argv.index('--d') + 1])
PREVIEW = ['nico', 'tess_fair']
PAR = .12
SHIFT = 0. if FINAL else 160 * (1 - PAR)                         # previews: camera in the middle of the room
NEVER = 'act4_done & !act4_done'
CX, CY, CR = 480., 235., 100.                                    # the wheel of the postcard

# id in the painting, name, condition, unless
DISTRICTS = [(2, 'old', 'boss_duke', None), (3, 'canal', 'boss_pikes', None), (4, 'neon', 'boss_jett', None), (5, 'iron', 'boss_otto', None),
             (6, 'port', 'boss_sabine', None), (7, 'crown', None, 'act4_done'), (8, 'underline', 'boss_kowal', None), (9, 'wharf', 'boss_rook', None)]
LIT = os.environ.get('LIT')
is_lit = lambda n: FINAL or LIT is None or n in LIT.split(',')


def light(K):
    rig.sky('#2c3078', '#6a4a86', '#3a2c52', .62)
    geo.light('AREA', (X(480), -10., 14.), 640, '#ffc27c', 12., (math.radians(20), 0, 0), 2.)            # the bow of bulbs overhead
    geo.light('AREA', (X(400), -24., 5.), 2500, '#ffd8a8', 8., (math.radians(78), 0, math.radians(-8)), 5.)     # soft, from the front: faces and paint
    geo.light('AREA', (X(800), -6., 3.), 420, '#6a7cff', 5., (math.radians(80), 0, math.radians(75)), 5.)  # the night, from the right


def light_wide(K):
    rig.sky('#1c2058', '#4a3a70', '#1a1834', .4)


LOOK = dict(HOURS['night']['LOOK'], exposure=1.12)
META = dict(HOURS['night']['META'], rim=dict(color='#ffcf90', dir=[-.1, .95], strength=.46))
LIGHTMAP = dict(level=.90, floor=.74, tint=(1.05, 1., .95))
LAYERS = [dict(name='city', file='../bw_gondola/sp_city_0.webp', files=['../bw_gondola/sp_city_0.webp', '../bw_gondola/sp_city_1.webp'], parallax=PAR, x=-14, y=-94, density=DEN, repeat=False)]
STATES = dict(top_stop=dict(region=(0, 960, 130, 388), requires='act4_done', moods=(None,)))
MOODS = dict(wide=dict(requires='a4_wide', light=light_wide, LOOK=dict(HOURS['night']['LOOK'], exposure=1.0, bloom=.35), META=HOURS['night']['META'],
                       LIGHTMAP=dict(level=.8, floor=.7), LAYERS=[], STATES={}))


# ================================================================================================= the map of the game
# (pictures are cached by the lines of their own function: V makes the map new when anything in this chapter changes)
V = hashlib.md5(open(__file__).read().split('# ====')[1].encode()).hexdigest()[:8]
HZ, EYE, F, XC = 66., 110., 520., 340.                           # horizon (layer line), height of the eye, focal length, vanishing point
MX0, MX1, MY0, MY1 = -150, 890, -112, 372                         # what the painting covers
Q = 6                                                            # it is drawn at 6 texels a unit and halved
rgb = lambda c, k=1.: tuple(int(max(0, min(255, int(c[i:i + 2], 16) * k))) for i in (1, 3, 5))
mixc = lambda a, b, t: tuple(int(p + (q - p) * max(0, min(1, t))) for p, q in zip(a, b))
SHORE = [(-150, 66.4), (-40, 67), (-10, 70), (10, 76), (30, 88), (50, 104), (70, 122), (88, 133), (120, 136), (230, 137), (300, 136), (400, 137.5), (470, 137), (500, 134), (560, 137),
         (640, 133), (700, 126), (760, 122), (820, 112), (860, 98), (890, 84)]
WARM = ('#ffb860', '#ffd090', '#ff9a50', '#ffe2b0')


def shore(x):
    return float(np.interp(x, [p[0] for p in SHORE], [p[1] for p in SHORE])) + 1.1 * math.sin(x * .11) * (1 if x > 85 else .3)


def zone(x, y):
    x = XC + (x - XC) * (1 + .10 * (136 - y) / 70) + 4 * math.sin(y * .23)
    return 2 if x < 222 else 3 if x < 268 else 4 if x < 386 else 5 if x < 474 else 6 if x < 548 else 9 if x < 606 else 1


class Map:
    """three pictures at once: the houses, the light, and whose light it is"""
    def __init__(s):
        s.w, s.h = (MX1 - MX0) * Q, (MY1 - MY0) * Q
        s.base, s.glow, s.id = None, Image.new('RGB', (s.w, s.h)), Image.new('L', (s.w, s.h))
        s.e, s.i = ImageDraw.Draw(s.glow), ImageDraw.Draw(s.id)

    def P(s, x, y):
        return (x - MX0) * Q, (y - MY0) * Q

    def poly(s, pts, c):
        p = [s.P(*q) for q in pts]
        s.d.polygon(p, fill=rgb(c) if isinstance(c, str) else c)
        s.e.polygon(p, fill=0)

    def line(s, pts, w, c):
        s.d.line([s.P(*q) for q in pts], fill=rgb(c) if isinstance(c, str) else c, width=max(1, round(w * Q)), joint='curve')

    def lamp(s, x, y, r, c, who=1, k=1.):
        a, b = s.P(x, y)
        r = max(.6, r * Q)
        s.e.ellipse((a - r, b - r, a + r, b + r), fill=rgb(c, k))
        s.i.ellipse((a - r, b - r, a + r, b + r), fill=who)

    def rect(s, x0, y0, x1, y1, c, who=1, k=1.):
        a, b = (*s.P(x0, y0), *s.P(x1, y1)), rgb(c, k)
        s.e.rectangle(a, fill=b)
        s.i.rectangle(a, fill=who)

    def glowline(s, pts, w, c, who=1, k=1.):
        p = [s.P(*q) for q in pts]
        s.e.line(p, fill=rgb(c, k), width=max(1, round(w * Q)), joint='curve')
        s.i.line(p, fill=who, width=max(1, round(w * Q)))

    def back(s, x, y, dz):
        """the point dz metres further away on the same ground"""
        g = F * EYE / (y - HZ)
        t = g / (g + dz)
        return XC + (x - XC) * t, HZ + (y - HZ) * t

    def box(s, x, y, w, h, dz, front, top, side):
        """house: front foot line y, w and h in units, dz metres deep; seen from above, the side towards the vanishing point shows"""
        a, b = x - w / 2, x + w / 2
        (a1, y1), (b1, _) = s.back(a, y, dz), s.back(b, y, dz)
        t = (y1 - HZ) / (y - HZ)
        h1 = h * t
        if a > XC:
            s.poly([(a, y), (a, y - h), (a1, y1 - h1), (a1, y1)], side)
        elif b < XC:
            s.poly([(b, y), (b, y - h), (b1, y1 - h1), (b1, y1)], side)
        s.poly([(a, y - h), (b, y - h), (b1, y1 - h1), (a1, y1 - h1)], top)
        s.poly([(a, y), (b, y), (b, y - h), (a, y - h)], front)


def _town(m, r):
    fog = lambda y: 1 - smooth_(70, 122, y)
    air = rgb('#644878')
    ev = []                                                      # (foot line, what to draw)
    # ---- ordinary houses, row behind row
    g = 800.
    while g < 6400:
        y = HZ + F * EYE / g
        s = F / g
        x = MX0 - r.uniform(0, 9)
        while x < MX1:
            z = zone(x, y)
            w = r.uniform(9, 17) * s * (1.5 if g > 2600 else 1.)
            if y < shore(x + w / 2) - .4 and r.random() < (.93 if z < 5 else .72):
                ev.append((y, 'house', x + w / 2, w * .92, z, s))
            x += w + (r.uniform(4, 9) * s if r.random() < .22 else .3 * s)
        g += 27 + g * .012
    for y, n in ((78.5, 'hill'), (118, 'hill2'), (95, 'arches'), (137.6, 'quay')):
        ev.append((y, n))
    ev += [(134.5, 'rosie'), (131.8, 'spoon'), (112, 'neon'), (124, 'neon2'), (118, 'iron'), (133.6, 'gate'), (128, 'cranes'), (135.2, 'sheds')]
    ev.sort(key=lambda v: v[0])
    for v in ev:
        if v[1] != 'house':
            globals()['_' + v[1]](m, r, fog, air)
            continue
        y, _, x, w, z, s = v
        if abs(x - canal(y)[0]) < canal(y)[1] + w * .55 or street(x, y, w):
            continue
        f = fog(y)
        tone = r.uniform(.78, 1.18)
        c = {2: '#4a2f48', 3: '#3c3658', 4: '#3a2a5c', 5: '#352c40', 6: '#2c3450', 9: '#33304a'}.get(z, '#33305c')
        top = {2: '#5a4468', 3: '#4e5080', 4: '#4c3e80', 5: '#40384e', 6: '#3a4668', 9: '#423f60'}.get(z, '#454278')
        fl = r.choice((2, 3, 3, 4)) if z != 4 else r.choice((3, 4, 5, 7))
        h = fl * 3.3 * s * (1.12 if z in (2, 3) else 1.)
        if z in (5, 6, 9):
            h *= .8
        cf, ct, cs = mixc(rgb(c, tone), air, f), mixc(rgb(top, tone), air, f), mixc(rgb(c, tone * .72), air, f)
        m.box(x, y, w, h, r.uniform(9, 14), cf, ct, cs)
        if z in (2, 3) and y > 92 and r.random() < .55:           # chimney pots
            q = x + r.uniform(-.3, .3) * w
            m.poly([(q - .5 * s, y - h - .3), (q + .9 * s, y - h - .3), (q + .9 * s, y - h - 3.4 * s), (q - .5 * s, y - h - 3.4 * s)], cs)
        n = max(1, int(w / (3.0 * s)))
        near = y > 100
        for lv in range(fl if near else min(fl, 2)):
            for i in range(n):
                p = r.random()
                if p > (.56 if z in (2, 3, 4) else .30):
                    continue
                k = r.uniform(.45, 1.) * (1 - .25 * f)
                col = r.choice(WARM) if z != 4 or r.random() < .45 else r.choice(('#ff62b4', '#62d8ff', '#ffc868', '#b48cff'))
                wx, wy = x - w / 2 + w * (i + .5) / n, y - h * (lv + .55) / fl
                ww = max(.22, .62 * s)
                who = 1 if p < .075 else z
                m.rect(wx - ww / 2, wy - ww * .7, wx + ww / 2, wy + ww * .7, col, who, k * (.7 if who == 1 else 1.))
        if r.random() < (.5 if z in (2, 3, 4) else .28):          # a street lamp in front of it
            m.lamp(x + w * .5, y + .2, max(.18, .42 * s), '#ffb050' if z not in (6,) else '#c8ffb0', z if r.random() < .8 else 1, .95 * (1 - .4 * f))


def smooth_(a, b, x):
    t = max(0., min(1., (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


# ---- Kettle Street: from the gate of the pier into the town
STREETS = [((118, 136), (168, 92), 5.2, 2), ((60, 112), (222, 119), 2.6, 2), ((322, 137), (330, 84), 5.6, 4), ((268, 121), (386, 122), 3.4, 4), ((430, 137), (398, 88), 3.2, 5), ((602, 134), (560, 92), 3.4, 1)]


def street(x, y, w=0.):
    for (x0, y0), (x1, y1), wd, _ in STREETS:
        if abs(y0 - y1) > abs(x0 - x1) * .5:
            if y1 < y < y0:
                t = (y - y1) / (y0 - y1)
                if abs(x - (x1 + (x0 - x1) * t)) < wd * (.25 + .75 * t) / 2 + w * .5:
                    return True
        elif min(x0, x1) < x < max(x0, x1) and 0 < y - (y0 + (y1 - y0) * (x - x0) / (x1 - x0)) < wd:
            return True
    return False


CANAL = [(236, 138, 9.), (240, 128, 6.6), (254, 117, 4.6), (252, 106, 3.2), (240, 97, 2.1), (252, 88, 1.3), (262, 81, .8)]


def canal(y):
    ys = [p[1] for p in CANAL][::-1]
    if y < ys[0]:
        return -999, 0
    return float(np.interp(y, ys, [p[0] for p in CANAL][::-1])), float(np.interp(y, ys, [p[2] for p in CANAL][::-1]))


def _ground(m, r):
    pts = [(x, shore(x)) for x in range(MX0, MX1 + 1, 4)]
    m.poly([(MX0, HZ)] + pts + [(MX1, HZ)], '#2c2450')
    for i in range(48):                                          # far away it melts into the haze
        y = HZ + .4 * i
        x = next((q for q in range(MX0, MX1) if shore(q) > y + .4), MX1)
        t = smooth_(0, 19, .4 * i)
        m.poly([(x, y), (MX1 if y < 82 else 880, y), (MX1 if y < 82 else 880, y + .45), (x, y + .45)], mixc(rgb('#8a5684'), rgb('#3a2c5c'), t))
    for a, b in zip(pts, pts[1:]):                               # sand and foam
        m.line([a, b], 1.5, '#6a5474')
        m.line([(a[0], a[1] + 1.1), (b[0], b[1] + 1.1)], .35, '#8a86b8')
    for (x0, y0), (x1, y1), wd, who in STREETS:
        for i in range(24):
            t, u = i / 24, (i + 1) / 24
            a = (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)
            b = (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u)
            q = wd * (.25 + .75 * (1 - t)) if abs(y0 - y1) > 20 else wd * .7
            m.poly([(a[0] - q / 2, a[1]), (a[0] + q / 2, a[1]), (b[0] + q / 2, b[1]), (b[0] - q / 2, b[1])] if abs(y0 - y1) > 20 else [(a[0], a[1]), (b[0], b[1]), (b[0], b[1] + q), (a[0], a[1] + q)],
                   {2: '#7a5058', 4: '#7a3c74', 5: '#5a4448'}.get(who, '#54466a'))
    L, R_ = [], []
    for i in range(61):
        y = 138 - 57 * i / 60
        x, w = canal(y)
        L.append((x - w / 2, y)), R_.append((x + w / 2, y))
    m.poly(L + R_[::-1], '#4a62a8')
    for i in range(0, 60, 2):
        y = 138 - 57 * i / 60
        x, w = canal(y)
        m.line([(x - w * .3, y), (x + w * .25, y)], .22, '#8aa0dc')


def _streetlamps(m, r):
    for (x0, y0), (x1, y1), wd, who in STREETS:
        steep = abs(y0 - y1) > 20
        n = 20 if steep else 26
        for i in range(n):
            t = i / n
            if steep:
                t = 1 - 1 / (1 + 2.2 * t) * 1.0                   # closer together further away
                t *= 1.45
            if t > 1:
                break
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            q = wd * (.25 + .75 * (1 - t)) if steep else 0
            for sd in (-1, 1):
                m.lamp(x + sd * q * .5, y - .8, .62 * (1 - .6 * t) if steep else .34, '#ffbc60' if who != 4 else ('#ff7ac0', '#ffc868')[i % 2], who, .95)
    for i in range(46):                                          # the canal's lanterns, teal and amber, on both quays
        t = i / 45
        y = 137 - 55 * t ** .8
        x, w = canal(y)
        for sd in (-1, 1):
            m.lamp(x + sd * (w * .5 + .5), y - .3, .5 * (1 - .65 * t), ('#5ae0d0', '#ffc070')[(i + (sd > 0)) % 2], 3, .95)
            if i % 2 == 0:
                m.glowline([(x + sd * w * .32, y), (x + sd * w * .32, y + 2.4 * (1 - .7 * t))], .28, ('#3aa8a8', '#c08848')[(i + (sd > 0)) % 2], 3, .7)
    for y, k in ((130, 1.), (113.5, .62), (100.5, .4)):          # three bridges
        x, w = canal(y)
        a = [(x + (w * .5 + 1.6 * k) * math.cos(math.pi * i / 10), y - 2.6 * k * math.sin(math.pi * i / 10)) for i in range(11)]
        m.line(a, 1.1 * k, '#8a6a7c')
        for p in a[1:-1:2]:
            m.lamp(p[0], p[1] - .9 * k, .42 * k, '#ffd090', 3, .95)
    for i in range(130):                                         # the promenade along the shore
        x = 62 + i * 3.1
        m.lamp(x, shore(x) - .9, .42, '#ffd090', zone(x, 136) if x < 470 else 9, .9)


def _terrace(m, r, x0, x1, y, k, cols, who, lit=.5):
    """a row of tall brick houses, larger than life, so that a street can be recognised from here"""
    x = x0
    while x < x1 - 3:
        w = r.uniform(5.2, 7.2) * k
        h = r.uniform(9.5, 13) * k
        c = r.choice(cols)
        m.box(x + w / 2, y, w - .25, h, 22, rgb(c), rgb('#6a5474'), rgb(c, .6))
        for j in (0, 1):                                         # stacks
            q = x + w * (.25 + .5 * j)
            m.poly([(q - .5, y - h), (q + .5, y - h), (q + .5, y - h - 2.1), (q - .5, y - h - 2.1)], rgb(c, .8))
        for lv in range(3):
            for i in range(2):
                wx, wy = x + w * (.3 + .4 * i), y - h * (.36 + .25 * lv)
                on = r.random() < lit
                (m.rect(wx - .62, wy - .95, wx + .62, wy + .95, r.choice(WARM), who, r.uniform(.6, 1)) if on else
                 m.poly([(wx - .62, wy - .95), (wx + .62, wy - .95), (wx + .62, wy + .95), (wx - .62, wy + .95)], '#231a38'))
        m.rect(x + .6, y - h * .20, x + w - .9, y - .5, r.choice(('#ffc070', '#ffd9a0', '#ff9a60')), who, .85)       # a shop
        x += w


def _rosie(m, r, *_):
    r = random.Random(41)
    _terrace(m, r, 88, 114, 134.5, 1., ('#8a4a4c', '#7a4048', '#94584e'), 2)
    _terrace(m, r, 123, 146, 134.5, 1., ('#8a4a4c', '#9a5a4a', '#7a4048'), 2)
    x, y, w, h = 151., 134.5, 9., 14.5                           # No. 41
    m.box(x, y, w, h, 24, rgb('#9a5448'), rgb('#7a6080'), rgb('#5a3040'))
    for lv in range(3):
        for i in range(3):
            wx, wy = x - 2.7 + 2.7 * i, y - 5.4 - 3.6 * lv
            if (lv, i) == (2, 1):
                m.rect(wx - .95, wy - 1.35, wx + .95, wy + 1.35, '#fff0a0', 1, 1.)                     # the one that's on
            else:
                m.poly([(wx - .75, wy - 1.1), (wx + .75, wy - 1.1), (wx + .75, wy + 1.1), (wx - .75, wy + 1.1)], '#2c1c34')
    m.rect(x - 3.6, y - 3., x + 3.6, y - .5, '#ffb870', 2, .9)
    top = y - h - 1.6
    m.line([(x - 2.4, top + 1), (x, top - 20), (x + 2.4, top + 1)], .32, '#c88a90')                    # the mast
    for i in range(6):
        t = i / 6
        m.line([(x - 2.4 * (1 - t), top + 1 - 21 * t), (x + 2.4 * (1 - t - .16), top + 1 - 21 * (t + .16))], .2, '#c88a90')
    m.line([(x - 2.2, top - 13), (x + 2.2, top - 13)], .3, '#c88a90')
    m.lamp(x, top - 20.6, 1.35, '#ff3428', 1, 1.)
    _terrace(m, r, 157, 218, 134.8, 1., ('#7a4048', '#8a5050', '#6a4454', '#94584e'), 2)


def _spoon(m, r, *_):                                            # the diner: a low warm box, its spoon in red
    m.box(182, 126, 13, 5, 14, rgb('#4a6a78'), rgb('#6a7a94'), rgb('#30485c'))
    m.rect(176.5, 122.6, 187.5, 124.8, '#ffd9a0', 2, 1.)
    m.glowline([(178, 118.4), (184, 118.4)], .55, '#ff5048', 2)
    m.lamp(186, 118.4, 1.25, '#ff5048', 2)


def _neon(m, r, fog, air, y=112, who=4, n=11, x0=276, x1=382, k=.8):
    r = random.Random(7 + int(y))
    xs = sorted(r.uniform(x0, x1) for _ in range(n))
    for i, x in enumerate(xs):
        if street(x, y, 4):
            continue
        w, h = r.uniform(5, 8.5) * k, r.uniform(12, 27) * k
        c = r.choice(('#3c2a68', '#46306c', '#30306a'))
        m.box(x, y, w, h, 26, rgb(c), rgb('#5a4a8c'), rgb(c, .62))
        for lv in range(int(h / 1.7)):
            for q in range(3):
                if r.random() < .5:
                    wx, wy = x - w / 2 + w * (q + .5) / 3, y - .9 - 1.7 * lv
                    m.rect(wx - .42, wy - .42, wx + .42, wy + .42, r.choice(('#ffc868', '#ff9ad0', '#8ae0ff', '#ffe0a0')), who if r.random() < .85 else 1, r.uniform(.4, .9))
        c = ('#ff4aa8', '#4ad8ff', '#ff62b4', '#ffd050', '#b478ff')[i % 5]
        s = r.random()
        if s < .42:                                              # a sign down the corner
            m.rect(x + w * .5 - .2, y - h * .92, x + w * .5 + 1.2, y - h * .30, c, who)
        elif s < .75:                                            # or one on the roof
            m.rect(x - w * .45, y - h - 3.0, x + w * .45, y - h - 1.0, c, who)
            m.line([(x - w * .3, y - h), (x - w * .3, y - h - 1)], .25, '#2a2048')
        else:
            m.glowline([(x - w * .5, y), (x - w * .5, y - h), (x + w * .5, y - h), (x + w * .5, y)], .45, c, who)


def _neon2(m, r, fog, air):
    _neon(m, r, fog, air, 124, 4, 12, 272, 384, 1.)
    x, y = 352, 92                                               # the cocktail glass over the Mile
    m.line([(x, 124), (x, y + 8)], .7, '#2a2048')
    m.glowline([(x - 5, y - 5), (x + 5, y - 5), (x, y + 1), (x - 5, y - 5)], .7, '#ff5ab4', 4)
    m.glowline([(x, y + 1), (x, y + 6)], .7, '#ff5ab4', 4)
    m.glowline([(x - 3, y + 6.4), (x + 3, y + 6.4)], .7, '#ff5ab4', 4)
    m.lamp(x + 1.6, y - 3.2, .95, '#8aff9a', 4)
    x, y = 300, 104                                              # the picture house with its lit forehead
    m.box(x, 124, 13, 15, 30, rgb('#5a2c5c'), rgb('#6a4a8c'), rgb('#3a1c44'))
    m.rect(x - 7, 117.4, x + 7, 119.6, '#ffe0a0', 4)
    m.rect(x - 1.2, 101, x + 1.2, 116.6, '#ff4aa8', 4)
    for i in range(8):
        m.lamp(x - 6.4 + 1.83 * i, 121, .38, '#ffd050', 4)


def _arches(m, r, fog, air):                                     # the Underline comes up for air here
    y0, c = 94.5, mixc(rgb('#6a5674'), air, .3)
    m.poly([(228, y0 - 3.6), (478, y0 - 3.6), (478, y0 - 2.4), (228, y0 - 2.4)], c)
    for i in range(51):
        x = 228 + 5 * i
        m.poly([(x - .55, y0 - 2.5), (x + .55, y0 - 2.5), (x + .55, y0 + .4), (x - .55, y0 + .4)], c)
        m.lamp(x + 2.5, y0 - 4.2, .30, '#ffe6b8', 8, .85)
    m.rect(352, y0 - 6.2, 364, y0 - 4, '#ffd9a0', 8, .8)         # a station


def _iron(m, r, fog, air):
    r = random.Random(12)
    for x, y, w, h in ((398, 118, 17, 7), (420, 119, 22, 9), (449, 118, 20, 7.5)):         # saw-tooth halls
        n = 4
        m.box(x, y, w, h, 40, rgb('#4a3440'), rgb('#54424e'), rgb('#2c2030'))
        for i in range(n):
            a = x - w / 2 + w * i / n
            m.poly([(a, y - h), (a, y - h - 2.8), (a + w / n, y - h)], '#6a4a50')
            m.rect(a + .4, y - h - 1.5, a + 1.4, y - h - .3, '#ff9040', 5, .9)
        for i in range(n + 1):
            m.rect(x - w * .42 + w * .84 * i / n - .7, y - 3.6, x - w * .42 + w * .84 * i / n + .7, y - .4, ('#ff7a30', '#ffb050')[i % 2], 5, .95 if r.random() < .8 else .4)
    for x, y, h, hot in ((407, 113, 27, 0), (416, 114, 38, 1), (436, 114, 31, 0), (460, 113, 25, 0)):        # one of them glows
        m.poly([(x - 1.9, y), (x + 1.9, y), (x + 1.25, y - h), (x - 1.25, y - h)], '#5a3e48')
        m.poly([(x - 1.9, y), (x - .4, y), (x - .4, y - h), (x - 1.25, y - h)], '#76505a')
        for q in (.25, .5, .75):
            m.line([(x - 1.6, y - h * q), (x + 1.6, y - h * q)], .3, '#3a2632')
        if hot:
            m.rect(x - 1.7, y - h - .9, x + 1.7, y - h + .8, '#fff0b0', 5)
            m.rect(x - 1.3, y - h + .8, x + 1.3, y - h + 5, '#ff8030', 5, .9)
            m.rect(x - 1.5, y - h + 5, x + 1.5, y - h + 13, '#c83a18', 5, .7)
        else:
            m.lamp(x, y - h - .6, .5, '#ff3428', 5, .8)
    m.box(431, 127, 34, 4, 20, rgb('#40303c'), rgb('#4c3c4a'), rgb('#241a28'))
    m.glowline([(414, 129.4), (449, 129.4)], .8, '#ff8a38', 5, .8)                                     # the pour


def _crane_(m, x, y, h, a, c='#5a7a8a'):
    m.line([(x - 2.4, y), (x - 1, y - h * .62)], .6, c)
    m.line([(x + 2.4, y), (x + 1, y - h * .62)], .6, c)
    m.line([(x - 1.8, y - h * .3), (x + 1.8, y - h * .3)], .45, c)
    m.line([(x - a * 5, y - h * .62), (x + a * 13, y - h * .98)], .75, c)
    m.line([(x, y - h * .62), (x, y - h), (x + a * 13, y - h * .98)], .35, c)
    m.line([(x + a * 10.5, y - h * .92), (x + a * 10.5, y - h * .45)], .22, c)
    m.lamp(x + a * 13, y - h, .45, '#ff3428', 6, .9)


def _cranes(m, r, *_):
    r = random.Random(3)
    for i in range(30):                                          # containers
        x, y = 480 + (i % 10) * 6.1 + r.uniform(-.5, .5), 118 + (i // 10) * 3.4
        m.box(x, y + r.choice((0, 0, -1.9)), 5.4, 1.9 * r.choice((1, 1, 2)), 8, rgb(r.choice(('#7a3c3c', '#3c6a6a', '#8a6a3c', '#44508a'))), rgb('#5a6480'), rgb('#22263c'))
    for x, y, h, a in ((486, 127, 23, 1), (510, 128, 27, -1), (537, 127, 21, 1)):
        _crane_(m, x, y, h, a)
    for x, y in ((476, 121), (498, 118), (524, 119), (546, 122)):
        m.line([(x, y), (x, y - 16)], .4, '#46586a')
        m.rect(x - 1.5, y - 17.2, x + 1.5, y - 15.8, '#d8ffc0', 6)
        m.lamp(x, y - 16.4, 1.0, '#90ff90', 6)


def _gate(m, r, *_):                                             # the Floodgate: two towers, a beam, green eyes
    for x in (484, 508):
        m.box(x, 137.2, 5, 16, 14, rgb('#4c6070'), rgb('#6a8494'), rgb('#2a3848'))
        m.rect(x - 1.6, 123.2, x + 1.6, 125, '#90ff98', 6)
        m.lamp(x, 119.8, .7, '#90ff98', 6)
    m.poly([(486, 125.4), (506, 125.4), (506, 128.4), (486, 128.4)], '#54687a')
    for i in range(7):
        m.line([(487.5 + 2.8 * i, 128.4), (487.5 + 2.8 * i, 136.8)], .5, '#3c4c5c')
        m.lamp(487.5 + 2.8 * i, 126.8, .42, '#90ff98', 6)


def _sheds(m, r, *_):                                            # the wharf: long sheds side by side, their doors in sodium light
    for i in range(4):
        x, y, w, h = 528 + 19 * i, 136.6 - (i == 3) * 1.5, 17, 5.4
        c = ('#6a4a4c', '#5a4a5c', '#704e46', '#54485c')[i]
        m.box(x, y, w, h, 30, rgb(c), rgb(c, 1.2), rgb(c, .6))
        m.poly([(x - w / 2, y - h), (x, y - h - 3), (x + w / 2, y - h)], rgb(c, .92))
        for q in (-5, 0, 5):
            m.rect(x + q - 1.3, y - 3.4, x + q + 1.3, y - .3, '#ffb040', 9, .95)
        m.lamp(x, y - h - 1.1, .75, '#ffd070', 9)


def _hill(m, r, fog, air):
    """the hill: everybody's horizon. Towers on it, and the one with the cold crown"""
    e = lambda x: 116 - 50 * math.exp(-((x - 618) / 58) ** 2) - 9 * math.exp(-((x - 700) / 34) ** 2)
    m.hill = e
    R3 = random.Random(8)
    for x, w, h, c in ((590, 6, 17, '#4a5a94'), (602, 7, 25, '#52629c'), (633, 7, 29, '#4a5a94'), (645, 6, 20, '#52629c'), (657, 5, 13, '#46568c')):
        y = e(x) + 3
        m.poly([(x - w / 2, y), (x - w / 2, y - h), (x + w / 2, y - h), (x + w / 2, y)], c)
        m.poly([(x + w * .22, y), (x + w * .22, y - h), (x + w / 2, y - h), (x + w / 2, y)], '#34427a')
        for lv in range(int(h / 1.5)):
            for q in range(4):
                if R3.random() < .42:
                    m.rect(x - w / 2 + w * (q + .3) / 4, y - h + .7 + 1.5 * lv, x - w / 2 + w * (q + .75) / 4, y - h + 1.5 + 1.5 * lv, '#dcecff', 7, R3.uniform(.35, .85))
    x, y, w, h = 618, 70, 10, 58                                 # Greyline
    m.poly([(x - w / 2, y), (x - w / 2, y - h), (x + w / 2, y - h), (x + w / 2, y)], '#5a6eae')
    m.poly([(x + 1.5, y), (x + 1.5, y - h), (x + w / 2, y - h), (x + w / 2, y)], '#3c4c8a')
    m.poly([(x - 3.6, y - h), (x - 3.6, y - h - 4), (x + 3.6, y - h - 4), (x + 3.6, y - h)], '#6a7ebc')
    m.poly([(x - 2.2, y - h - 4), (x - 2.2, y - h - 7), (x + 2.2, y - h - 7), (x + 2.2, y - h - 4)], '#7a8ec8')
    for lv in range(34):
        for q in range(6):
            if R3.random() < .62:
                m.rect(x - w / 2 + .5 + 1.55 * q, y - h + 1.6 + 1.6 * lv, x - w / 2 + 1.55 * q + 1.5, y - h + 2.5 + 1.6 * lv, '#d4e6ff', 7, R3.uniform(.35, .8))
    for a, b, k in ((y - h - 1.2, 5.2, 1.), (y - h - 4.6, 3.8, 1.), (y - h - 7.6, 2.4, 1.)):
        m.rect(x - b, a, x + b, a + 1.15, '#f0f8ff', 7, k)
    m.line([(x, y - h - 7), (x, y - h - 14)], .4, '#8a9ed0')


def _hill2(m, r, fog, air):
    e, R3 = m.hill, random.Random(9)
    pts = [(x, e(x)) for x in range(500, 801, 4)]
    m.poly([(500, 119)] + pts + [(800, 119)], '#2a2c5c')
    m.poly([(x, y + 5 + 2 * math.sin(x * .2)) for x, y in pts] + [(800, 119), (500, 119)], '#232550')
    for lv in range(7):                                          # terraces, villas, hedges
        for i in range(40):
            x = 548 + i * 3.9 + R3.uniform(-1, 1)
            top = e(x)
            y = top + 4 + (117 - top) * lv / 7 + R3.uniform(-.6, .6)
            if y > 116 or R3.random() < .34:
                m.line([(x, y + .4), (x, y - 2.2)], .8, '#1a2044') if y < 115 else None
                continue
            w, h = R3.uniform(2.2, 4.0), R3.uniform(1.4, 2.4)
            m.box(x, y, w, h, 12, rgb('#6474ac'), rgb('#7a8cc4'), rgb('#3a4680'))
            for q in range(2):
                if R3.random() < .55:
                    m.rect(x - w * .3 + q * w * .45, y - h * .75, x - w * .3 + q * w * .45 + .7, y - h * .3, '#e4f0ff', 7, R3.uniform(.5, .95))
    a, b = (566, 117), (602, 74)                                 # the incline
    m.line([a, b], .8, '#6a78ac')
    for i in range(15):
        t = i / 14
        m.lamp(a[0] + (b[0] - a[0]) * t + 1, a[1] + (b[1] - a[1]) * t, .36, '#e4f0ff', 7, .9)
    m.rect(581, 97, 584.4, 98.8, '#ffe0a0', 7)


def _quay(m, r, *_):                                             # the market on the quay: awnings side by side
    for i in range(9):
        x = 221 + 3.6 * i + (7 if i > 3 else 0)
        c = ('#c8483c', '#3f8f90', '#d8a03c', '#7a5aa0')[i % 4]
        m.poly([(x - 1.7, 137.4), (x + 1.7, 137.4), (x + 1.3, 134.6), (x - 1.3, 134.6)], c)
        m.poly([(x - .5, 137.4), (x + .5, 137.4), (x + .4, 134.6), (x - .4, 134.6)], '#efe4cc')
        m.lamp(x, 138, .6, '#ffd090', 3)


# ---- the pier, from above
AX = ((123., 134.), (150., 388.))
ax = lambda y: AX[0][0] + (AX[1][0] - AX[0][0]) * (y - AX[0][1]) / (AX[1][1] - AX[0][1])
at_ = lambda g: HZ + F * EYE / g                                 # metres away -> line


def _pier(m, r):
    W = 34.                                                      # metres wide
    half = lambda y: W / 2 * (y - HZ) / EYE
    ys = np.linspace(134, 396, 90)
    for i in range(26):                                          # legs and the foam round them
        y = at_(800 - i * 24)
        s = (y - HZ) / EYE
        for sd in (-1, 1):
            x = ax(y) + sd * half(y) * .94
            m.line([(x, y), (x, y + 7 * s)], .9 * s, '#1a1838')
            m.line([(x - 1.6 * s, y + 7 * s), (x + 1.6 * s, y + 7 * s)], .35 * s, '#7a78b0')
    m.poly([(ax(y) - half(y), y) for y in ys] + [(ax(y) + half(y), y) for y in ys[::-1]], '#7a5260')
    m.poly([(ax(y) - half(y) * .42, y) for y in ys] + [(ax(y) + half(y) * .42, y) for y in ys[::-1]], '#94646a')
    g = 800.
    while g > 178:                                               # planks
        y = at_(g)
        m.line([(ax(y) - half(y), y), (ax(y) + half(y), y)], .10 * (y - HZ) / EYE, '#5c3c50')
        g -= 4.5
    for sd in (-1, 1):
        m.line([(ax(y) + sd * half(y), y) for y in ys], .5, '#d8b8a0')
    R4 = random.Random(5)
    S = lambda g: F / g

    def roof(gx, g, w, d, h, c, c2='#f0e2c8', n=7):
        """striped awning seen from above, its counter glowing towards the middle"""
        y, s = at_(g), S(g)
        x = ax(y) + gx * s
        m.box(x, y, w * s, h * s, d, rgb('#7a4048'), rgb(c), rgb('#4a2838'))
        (a1, y1) = m.back(x - w * s / 2, y, d)
        (b1, _) = m.back(x + w * s / 2, y, d)
        t = (y1 - HZ) / (y - HZ)
        for i in range(0, n, 2):
            p, q = i / n, (i + 1) / n
            L = lambda u: x - w * s / 2 + w * s * u
            U_ = lambda u: a1 + (b1 - a1) * u
            m.poly([(L(p), y - h * s), (L(q), y - h * s), (U_(q), y1 - h * s * t), (U_(p), y1 - h * s * t)], c2)
        m.rect(x - w * s * .42, y - h * s * .72, x + w * s * .42, y - h * s * .22, '#ffd080', 1)
        for i in range(6):
            m.lamp(x - w * s / 2 + w * s * i / 5, y - h * s, .26 * s, '#ffe0a0', 1)

    def tent(g, rad, h, cap, cols, gx=0., wall=4.):
        y, s = at_(g), S(g)
        x, tilt = ax(y) + gx * s, EYE / math.hypot(EYE, g)
        a, b = rad * s, rad * s * tilt
        m.d.ellipse([*m.P(x - a * 1.25, y - b * 1.25), *m.P(x + a * 1.25, y + b * 1.25)], fill=rgb('#c08860'))
        m.rect(x - a * .9, y - wall * s, x + a * .9, y + b * .35, '#ffc870', 1, .95)
        for i in range(7):
            q = x - a * .9 + a * 1.8 * i / 6
            m.line([(q, y + b * .45 * (1 - ((q - x) / a) ** 2) ** .5), (q, y - wall * s)], .35 * s, '#8a4048')
        yb, n = y - wall * s, 20
        pt = lambda i: (x + a * math.cos(2 * math.pi * i / n), yb + b * math.sin(2 * math.pi * i / n))
        for i in sorted(range(n), key=lambda i: math.sin(2 * math.pi * (i + .5) / n)):
            m.poly([(x, yb - h * s), pt(i), pt(i + 1)], rgb(cols[i % len(cols)], .72 + .28 * math.cos(2 * math.pi * (i + .5) / n - 2.2) * .8 + .1))
        for i in range(2 * n):
            t = math.pi * i / n
            if math.sin(t) > -.25:
                m.lamp(x + a * math.cos(t), yb + b * math.sin(t), .34 * s, ('#ffd070', '#fff0c0')[i % 2], 1)
        m.line([(x, yb - h * s), (x, yb - (h + 5) * s)], .3 * s, '#ffe0a0')
        m.poly([(x, yb - (h + 5) * s), (x + 3.4 * s, yb - (h + 4.2) * s), (x, yb - (h + 3.2) * s)], cap)

    y = 135.4                                                    # the arch at the landward end
    for sd in (-1, 1):
        x = ax(y) + sd * 7.4
        m.poly([(x - 1, y), (x + 1, y), (x + 1, y - 8), (x, y - 11), (x - 1, y - 8)], '#e8b0a0')
        m.lamp(x, y - 11, .7, '#ffe0a0', 1)
    m.poly([(ax(y) - 7.4, y - 7.6), (ax(y) + 7.4, y - 7.6), (ax(y) + 7.4, y - 4.6), (ax(y) - 7.4, y - 4.6)], '#d86a6a')
    m.rect(ax(y) - 6, y - 6.9, ax(y) + 6, y - 5.4, '#ffe2a0', 1)
    items = []
    cols = ('#c8443c', '#3f8f90', '#d89a3c', '#8a5aa0', '#c86a80', '#4a7ab0')
    for i, g in enumerate((770, 735, 700, 668, 636, 604, 574)):   # the Midway
        for sd in (-1, 1):
            items.append((g, lambda g=g, sd=sd, i=i: roof(sd * 10.6, g, 9., 14, 4.4, cols[(i * 2 + (sd > 0) * 3) % 6])))
    items.append((505, lambda: tent(505, 15.5, 10, '#ffd070', ('#c8443c', '#f0e2c8'))))
    items.append((330, lambda: tent(330, 8., 6, '#ffd070', ('#3f7f90', '#f0e2c8'), -5., 4.4)))
    items += [(g, lambda g=g, sd=sd: roof(sd * 12.4, g, 6., 7, 3.6, c)) for g, sd, c in ((440, 1, '#d89a3c'), (424, -1, '#c86a80'), (388, 1, '#3f8f90'), (285, 1, '#c8443c'))]
    for g, fn in sorted(items, key=lambda v: -v[0]):
        fn()
    for _ in range(330):                                         # people, as large as crumbs
        g = 190 + 600 * R4.random() ** .8
        if 485 < g < 530:
            continue
        y, s = at_(g), S(g)
        x = ax(y) + R4.uniform(-5.5, 5.5) * s
        c = R4.choice(('#ffd9b0', '#e86a5a', '#6ab0c0', '#f0e0c0', '#d88ab0', '#3a2a48', '#3a2a48'))
        m.line([(x, y), (x, y - 1.6 * s)], .75 * s, c)
        m.lamp(x, y - 1.75 * s, .30 * s, '#e8b890', 1, .45)
    g = 800.
    i = 0
    while g > 180:                                               # the gold beads
        y, s = at_(g), S(g)
        for sd in (-1, 1):
            m.lamp(ax(y) + sd * half(y), y - 3.2 * s, max(.34, .34 * s), ('#ffc860', '#ffd890')[i % 2], 1)
            m.glowline([(ax(y) + sd * (half(y) + 1.4 * s), y + 6 * s), (ax(y) + sd * (half(y) + 1.4 * s), y + 11 * s)], .5 * s, '#c88a48', 1, .55)
        g -= 7.5 if g > 400 else 5.
        i += 1


@art2d.cached
def atlas(v):
    """the painting, then one picture of light per owner (1 .. 9), below each other, density 3"""
    from scn.skypaint import Sky, fractal, smooth
    den, W = Q // 2, MX1 - MX0
    s = Sky(W, MY0, MY1, den, 31)
    s.grade([(-112, '#050822'), (-92, '#070a28'), (-50, '#0c123e'), (-5, '#1c1c5c'), (32, '#3a2a74'), (56, '#6a4486'), (HZ, '#9a5c86'), (HZ + 1, '#54407c'), (100, '#3a3476'), (150, '#262a68'), (240, '#161a4a'), (388, '#0b0f34')], 4.)
    s.stars(420, 40, '#eef0ff', .10)
    for x, c, k in ((325, '#ff5ab0', .50), (425, '#ff8a40', .36), (150, '#ffb060', .30), (512, '#70e0a0', .16), (618, '#b8d0ff', .34)):
        s.glow(x - MX0, 68, 90, 34, c, k)
    rn = np.random.default_rng(4)
    for y, h, a_, sd in ((-58, 8., .50, 3), (-20, 7., .62, 9), (14, 6., .72, 14), (34, 4.5, .75, 21), (48, 3., .7, 25)):         # long clouds, lit from below by the town
        n = fractal(s.w, s.h, 7, 40, np.random.default_rng(sd), 5) - .5
        q = (s.yy - y - 5 * np.sin(s.xx * .011 + sd) + n * 26) / h
        k = np.clip(1.15 - np.abs(q), 0, 1) ** 1.1 * a_ * smooth(.42, .60, fractal(s.w, s.h, 9, 6, np.random.default_rng(sd + 50), 4) + .06)
        low = smooth(-.2, .9, q)[..., None]
        near = np.exp(-((s.xx - (380 - MX0)) / 260.) ** 2)[..., None] * (.45 + .55 * smooth(-60, 40, np.float32(y)))
        c = np.array(post.rgbf('#2a2560'), np.float32) * (1 - low * near) + np.array(post.rgbf('#d07a90'), np.float32) * low * near
        s.a += (c - s.a) * k[..., None]
    # the sea: flat strokes that grow towards us. Noise in perspective: one cell is as wide and as deep in metres near and far
    dep = np.maximum(s.yy - HZ, .6)
    gz_, gx_ = F * EYE / dep, (s.xx + MX0 - XC) * EYE / dep
    tex = [np.asarray(Image.fromarray((rn.random((256, 256)) * 255).astype(np.uint8)), np.float32) / 255 - .5 for _ in range(3)]
    def look(t, cw, cd):                                         # smooth look-up in a repeating table
        u, v = np.broadcast_to(gx_ / cw, (s.h, s.w)), np.broadcast_to(gz_ / cd, (s.h, s.w))
        i, j = np.floor(u).astype(int), np.floor(v).astype(int)
        fu, fv = u - i, v - j
        fu, fv = fu * fu * (3 - 2 * fu), fv * fv * (3 - 2 * fv)
        g = lambda a, b: t[(j + b) % 256, (i + a) % 256]
        return (g(0, 0) * (1 - fu) + g(1, 0) * fu) * (1 - fv) + (g(0, 1) * (1 - fu) + g(1, 1) * fu) * fv
    wave = (look(tex[0], 15., 7.) + .7 * look(tex[1], 6., 3.) + .5 * look(tex[2], 48., 26.)) * np.clip(dep / 26, .35, 1)
    wave = wave.astype(np.float32)
    sea = smooth(HZ - .3, HZ + .5, s.yy)
    for c, q, k in (('#5a5cae', wave, .30), ('#080a2c', -wave, .34)):
        s.a += (np.array(post.rgbf(c), np.float32) - s.a) * (smooth(.16, .44, q) * k * sea * np.clip(1.15 - (s.yy - HZ) / 420, .4, 1))[..., None]
    pic = Image.fromarray((np.clip(s.done(1.2, .5), 0, 1) * 255).astype(np.uint8)).convert('RGB')
    m, r = Map(), random.Random(1953)
    m.base = pic.resize((m.w, m.h), Image.BICUBIC)
    m.d = ImageDraw.Draw(m.base)
    swell = lambda x: min(1., (x - 20) / 110) ** .8                                                         # to the left they run out into the sea
    hills = [(x, HZ + 1.4 - swell(x) * (3.6 + 3.2 * math.sin(x * .013 + 1) ** 2 + 1.6 * math.sin(x * .041) ** 2)) for x in range(20, MX1 + 1, 6)]
    m.poly([(20, HZ + 2)] + hills + [(MX1, HZ + 2)], '#4a3a70')                                          # the country behind
    _ground(m, r)
    for _ in range(2600):                                         # beyond, only dust of light
        x, y = r.uniform(30, 760), HZ + .8 + 13 * r.random() ** 1.3
        if y < shore(x):
            m.lamp(x, y, .17 + .012 * (y - HZ), r.choice(WARM + ('#d8e8ff',)), 1 if r.random() < .5 else zone(x, 80), r.uniform(.35, .9))
    _town(m, r)
    _streetlamps(m, r)
    for i in range(34):                                          # east of the hill it is country: a road, farms
        x = 700 + i * 5.6
        m.lamp(x, 112 - 8 * math.sin(i * .13), .28, '#ffc070', 1, .6 if i % 3 else .2)
    _pier(m, r)
    small = (m.w // 2, m.h // 2)
    base = m.base.resize(small, Image.LANCZOS)
    glow, who = np.asarray(m.glow), np.asarray(m.id)
    xs = np.arange(small[0]) / den + MX0
    sh = np.array([shore(x) for x in xs])
    yy = np.arange(small[1]) / den + MY0
    water = np.clip((yy[:, None] - sh[None, :] - 1.4) / 2, 0, 1)
    deck = np.array([[abs(x - ax(y)) < 17 * (y - HZ) / EYE + .5 and y > 134 for x in xs] for y in yy])
    lit_ = np.clip((wave + .16) / .34, 0, 1) * .85 + .15
    wob = np.clip(np.arange(small[0])[None, :] + (wave * (3. + (yy[:, None] - 130) * .07) * den), 0, small[0] - 1).astype(int)

    def soft(e, rad):                                            # wide blurs on a quarter of the picture
        if rad * den < 9:
            return np.asarray(e.filter(ImageFilter.GaussianBlur(rad * den)), np.float32) / 255
        q = e.resize((small[0] // 4, small[1] // 4), Image.BOX).filter(ImageFilter.GaussianBlur(rad * den / 4))
        return np.asarray(q.resize(small, Image.BICUBIC), np.float32) / 255
    out = [base.convert('RGBA')]
    for k in range(1, 10):
        e = Image.fromarray(np.where((who == k)[..., None], glow, 0).astype(np.uint8)).resize(small, Image.LANCZOS)
        L = np.asarray(e, np.float32) / 255
        tot = L.copy()
        for rad, q in (((.45, .8), (1.3, .85), (4., .9), (13., .85), (34., .55 if k != 4 else .95)) if k != 1 else ((.45, .7), (1.3, .75), (4., .65), (12., .45))):
            b = soft(e, rad)
            tot = 1 - (1 - np.clip(tot, 0, 1)) * (1 - np.clip(b * q, 0, 1))
        if k != 1:                                               # what the water makes of it: the shore upside down, drawn long and broken by the waves
            j = int((136.5 - MY0) * den)
            up = e.filter(ImageFilter.GaussianBlur(.8 * den)).crop((0, int((74 - MY0) * den), small[0], j)).transpose(Image.FLIP_TOP_BOTTOM)
            up = np.asarray(up.resize((small[0], int(118 * den))), np.float32) / 255
            cs = np.cumsum(np.concatenate([np.zeros((1, *up.shape[1:]), np.float32), up]), 0)
            v = np.zeros((small[1], small[0], 3), np.float32)
            for y in range(min(int(190 * den), small[1] - j)):    # every light becomes a long column
                a, b = max(0, min(up.shape[0], y - int((14 + .30 * y / den) * den))), min(up.shape[0], y + 1)
                if b > a:
                    v[j + y] = (cs[b] - cs[a]) / (b - a)
            v = np.take_along_axis(v, wob[..., None], 1)
            fall = np.clip(1 - (yy - 136) / 185, 0, 1)[:, None] ** 1.2
            v = np.clip(v * 5.2, 0, 1) * (water * lit_ * fall)[..., None] * (~deck)[..., None]
            tot = 1 - (1 - tot) * (1 - v)
        if k == 4:                                               # two searchlights
            bm = Image.new('L', small)
            bd = ImageDraw.Draw(bm)
            for x, a in ((318, -34), (372, 26)):
                p = lambda u, v: ((u - MX0) * den, (v - MY0) * den)
                bd.polygon([p(x, 112), p(x + a * 1.45 - 13, MY0), p(x + a * 1.45 + 13, MY0)], fill=74)
            bm = np.asarray(bm.filter(ImageFilter.GaussianBlur(den * 1.6)), np.float32) / 255 * np.clip((yy + 84) / 190, 0, 1)[:, None] ** 1.5
            tot = 1 - (1 - tot) * (1 - bm[..., None] * np.array([.86, .72, 1.]))
        if k == 1:
            out[0] = Image.fromarray(((1 - (1 - np.asarray(base, np.float32) / 255) * (1 - tot)) * 255).astype(np.uint8)).convert('RGBA')
            continue
        a = tot.max(-1)
        a = np.where(a < .02, 0, a)
        c = tot / np.maximum(a, 1e-3)[..., None]
        out.append(Image.fromarray((np.concatenate([np.clip(c, 0, 1), np.clip(a * 1.05, 0, 1)[..., None]], -1) * 255).astype(np.uint8)))
    im = Image.new('RGBA', (small[0], small[1] * 9))
    for i, p in enumerate(out):
        im.paste(p, (0, i * small[1]))
    return im


@art2d.cached
def piece(k, box=None, v=V):
    """picture k of the atlas: 0 the town as it sleeps, 1.. the lights of DISTRICTS[k - 1]; box in units"""
    im = Image.open(atlas(v))
    den, h = Q // 2, im.height // 9
    im = im.crop((0, k * h, im.width, (k + 1) * h))
    if box:
        im = im.crop(tuple(int(round(q * den)) for q in (box[0] - MX0, box[1] - MY0, box[2] - MX0, box[3] - MY0)))
    return im


@art2d.cached
def _thin(f):
    im = Image.open(f).convert('RGBA')
    im.putalpha(im.getchannel('A').point(lambda v: int(255 * (v / 255) ** 2.1 + .5)))
    return im


def seen(f):
    """the game lays a picture of light over the town in screen values, Cycles does it in linear light, where a faint halo weighs far more: previews get a thinner one"""
    return f if FINAL else _thin(f)


LY = 18. + (0 if FINAL else float(os.environ.get('RISE', 0)))                                                         # the painting hangs this much lower than it was drawn: under the edge of the canopy


def hang(K, f, box, d, name):
    """a painted picture at layer place box = (x0, y0, x1, y1), d metres away"""
    x0, y0, x1, y1 = box
    y0, y1, f = y0 + LY, y1 + LY, seen(f)
    c = geo.card(f, X((x0 + x1) / 2 + SHIFT), Z((y0 + y1) / 2, d), (x1 - x0) / 28, (y1 - y0) / 26.63, d, name=name + ' noink flat')
    c.data.materials[0] = ss.shown(K, f)
    return c


def far_sprite(K, name, kind, objs, x, y, **more):
    K.sprite(name, kind, x + SHIFT, y + LY, objs, parallax=PAR, **more)


def city(K):
    box = (-14 if FINAL else MX0, MY0, MX1, MY1)
    c = hang(K, piece(0, box, V), box, 90., 'city')               # (V has to be said: what is left out does not count for the cache)
    K.sprite('city', 'drift', 480, 0, [c], to=[0, 0], requires=NEVER)
    LAYERS[0]['x'], LAYERS[0]['y'] = box[0], box[1]
    q = geo.bounds([c], pad=2)
    LAYERS[0]['x'], LAYERS[0]['y'] = math.floor(q[0]), math.floor(q[2])
    for i, (_, n, req, unless) in enumerate(DISTRICTS):
        if not is_lit(n):
            continue
        a = Image.open(piece(i + 1)).getchannel('A').point(lambda v: 255 if v > 9 else 0).getbbox()
        b = [a[0] / 3 + MX0, a[1] / 3 + MY0, a[2] / 3 + MX0, a[3] / 3 + MY0]
        b = (max(-14, math.floor(b[0])), math.floor(b[1]), min(MX1, math.ceil(b[2])), min(MY1, math.ceil(b[3])))
        c = hang(K, piece(i + 1, b), b, 89. - i, 'lights ' + n)
        far_sprite(K, 'lights_' + n, 'drift', [c], (b[0] + b[2]) / 2, (b[1] + b[3]) / 2, to=[0, 0], **({'requires': req} if req else {}), **({'unless': unless} if unless else {}))


@art2d.cached
def spot_png(c='#ff3428', n=96, core_=.13):
    """a lamp with its halo"""
    y, x = np.mgrid[0:n, 0:n]
    q = np.hypot(x - n / 2 + .5, y - n / 2 + .5) / (n / 2)
    a = np.clip(1 - q, 0, 1) ** 2.4 * .75
    k = np.clip((core_ - q) / .05 + .5, 0, 1)
    col = np.array(rgb(c), np.float32) / 255
    out = col * (1 - k[..., None]) + (col * .35 + .65) * k[..., None]
    return Image.fromarray((np.concatenate([out, np.maximum(a, k)[..., None]], -1) * 255).astype(np.uint8))


@art2d.cached
def small_png(kind):
    """little things on the map, 12 texels a unit"""
    k = 12
    im = Image.new('RGBA', (60 * k, 14 * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    R_ = lambda x0, y0, x1, y1, c: d.rectangle((x0 * k, y0 * k, x1 * k, y1 * k), fill=c)
    if kind == 'train':
        for i in range(3):
            R_(1 + 7.4 * i, 5, 7.8 + 7.4 * i, 7.4, '#3a3a5a')
            for j in range(5):
                R_(1.5 + 7.4 * i + 1.25 * j, 5.4, 2.3 + 7.4 * i + 1.25 * j, 6.4, '#ffeab0')
        R_(22.6, 6.2, 23.4, 6.9, '#ffffff')
    elif kind == 'cars':
        for i, (x, c) in enumerate(((2, '#fff2d0'), (9, '#fff2d0'), (13, '#ff4a38'), (22, '#fff2d0'), (31, '#ff4a38'), (34, '#ff4a38'), (47, '#fff2d0'))):
            d.ellipse((x * k, 6 * k, (x + .8) * k, 6.8 * k), fill=c)
            d.ellipse(((x + 1.1) * k, 6 * k, (x + 1.9) * k, 6.8 * k), fill=c)
    elif kind == 'ferry':
        d.polygon([(6 * k, 8 * k), (40 * k, 8 * k), (37 * k, 11 * k), (9 * k, 11 * k)], fill='#2c2c58')
        R_(11, 5.2, 34, 8, '#8a86b0'), R_(14, 3, 28, 5.2, '#a09cc4'), R_(20, .6, 23, 3, '#c8544c')
        for i in range(10):
            R_(12 + 2.2 * i, 6, 13.3 + 2.2 * i, 7, '#ffe0a0')
        for i in range(6):
            R_(15 + 2.1 * i, 3.6, 16.2 + 2.1 * i, 4.5, '#ffe0a0')
        for i in range(9):
            d.line(((12 + 2.6 * i) * k, 11.4 * k, (12.8 + 2.6 * i) * k, 13.4 * k), fill=(255, 208, 130, 120), width=6)
        d.line((36 * k, 11.3 * k, 58 * k, 12.6 * k), fill=(180, 180, 230, 130), width=5)
        d.line((36 * k, 11.8 * k, 54 * k, 13.8 * k), fill=(180, 180, 230, 90), width=5)
    elif kind == 'smoke':
        im = Image.new('RGBA', (60 * k, 40 * k), (0, 0, 0, 0))
        a = np.zeros((40 * k, 60 * k), np.float32)
        yy, xx = np.mgrid[0:40 * k, 0:60 * k] / k
        r = random.Random(2)
        for i in range(26):
            t = i / 25
            x, y, q = 6 + 44 * t ** 1.2 + r.uniform(-1, 1), 36 - 26 * t ** .75 + r.uniform(-1.4, 1.4), 1.6 + 7 * t
            a = np.maximum(a, np.clip(1 - np.hypot(xx - x, (yy - y) * 1.3) / q, 0, 1) ** .7 * (1 - t) ** .8)
        hot = np.clip(1 - np.hypot(xx - 6, yy - 36) / 26, 0, 1)[..., None]
        c = np.array([.42, .32, .48]) * (1 - hot) + np.array([1., .55, .30]) * hot
        im = Image.fromarray((np.concatenate([np.clip(c, 0, 1), a[..., None] * .8], -1) * 255).astype(np.uint8))
    elif kind == 'gull':
        im = Image.new('RGBA', (14 * k, 8 * k), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.polygon([(0, 2 * k), (4 * k, 1.6 * k), (7 * k, 4 * k), (10 * k, 1.6 * k), (14 * k, 2.4 * k), (9.4 * k, 3.4 * k), (7.6 * k, 6.6 * k), (7 * k, 7.4 * k), (6.4 * k, 6.6 * k), (4.6 * k, 3.4 * k)], fill='#d8d8f0')
        d.polygon([(0, 2 * k), (4 * k, 1.6 * k), (4.4 * k, 2.5 * k)], fill='#6a6a90')
        d.polygon([(14 * k, 2.4 * k), (10 * k, 1.6 * k), (9.6 * k, 2.5 * k)], fill='#6a6a90')
    return im


def alive(K):
    """what moves down there"""
    put = lambda f, x, y, w, h, d, n: hang(K, f, (x - w / 2, y - h / 2, x + w / 2, y + h / 2), d, n)
    far_sprite(K, 'rosie_lamp', 'flicker', [put(spot_png(), 151, 97.6, 17, 17, 70, 'rosie lamp')], 151, 97.6, pattern='blink', period=2.6, duty=.45)
    far_sprite(K, 'crown_lamp', 'flicker', [put(spot_png('#e8f2ff', 96, .10), 618, -2.4, 12, 12, 70.2, 'crown lamp')], 618, -2.4, pattern='blink', period=5.2, duty=.5, unless='act4_done')
    if is_lit('iron'):
        far_sprite(K, 'smoke', 'sway', [put(small_png('smoke'), 440, 58, 60, 40, 70.4, 'smoke')], 416, 74, amp=2.2, speed=.35, requires='boss_otto')
    if is_lit('underline'):
        far_sprite(K, 'train', 'drift', [put(small_png('train'), 240, 90, 45, 10.5, 70.6, 'train')], 240, 90, to=[236, 0], mode='pass', speed=17, wait=[5, 14], requires='boss_kowal')
    far_sprite(K, 'cars_a', 'drift', [put(small_png('cars'), 168, 137.3, 50, 11, 70.8, 'cars a')], 168, 137.3, to=[60, .6], period=34)
    far_sprite(K, 'cars_b', 'drift', [put(small_png('cars'), 350, 136.4, 44, 10, 71, 'cars b')], 350, 136.4, to=[-56, .4], period=41)
    far_sprite(K, 'ferry', 'drift', [put(small_png('ferry'), 600, 236, 60, 14, 71.2, 'ferry')], 600, 236, to=[-46, 4], period=80, bob=[.6, 4, 0])
    for i, (x, y, k, to) in enumerate(((52, 176, .8, (46, -16)), (92, 238, 1.15, (-38, 22)), (560, 188, .7, (-50, -14)), (612, 300, 1.3, (30, -26)))):       # one looks at their backs from up here
        far_sprite(K, f'gull{i}', 'drift', [put(small_png('gull'), x, y, 11 * k, 6.3 * k, 69 - i * .2, f'gull {i}')], x, y, to=list(to), period=(19, 24, 21, 17)[i], bob=[2, 3.1 + i * .4, 9])


# ================================================================================================= the cabin
CREAM, LEATHER = '#f0e2c2', '#8c2436'
DB, DF = -2.45, -12.2                                            # back wall and front edge of the floor
BL, BR, FL, FR = 345., 615., 328., 632.                          # corners: back left, back right, front left, front right
br_ = lambda: paint('#d29a40', .22, .05, .22, under='#8a5a28', metal=.45, coat=.5)
RX, RY, RR = 480., 902., 892.                                    # the big wheel: hub and rim, in units
rim_y = lambda x, r=RR: RY - math.sqrt(max(0, r * r - (x - RX) ** 2))


def bulbs(g, pts, r, cols, k=2.4, cam=2.4):
    for i, p in enumerate(pts):
        g.ball(p[0], p[1], p[2], r, emit(cols[i % len(cols)], k, cam), 8)


def rim(K):
    """a bow of the wheel over the cabin, its spokes going down into the light of the fair"""
    d = 1.2
    P = lambda r, t, dd=0.: (X(RX + r * math.sin(math.radians(t))), d + dd, Z(RY - r * math.cos(math.radians(t)), d))
    iron_, dk = paint('#a8867a', .5, .5, .5, under='#6a4038'), paint('#6a4a5c', .6, .4, .5)
    g, gb = G('rim'), G('rim bulbs noink')
    for r, th, m_ in ((RR, .10, iron_), (RR - 30, .075, iron_), (RR - 15, .035, dk)):
        g.tube([P(r, t) for t in np.linspace(-36, 36, 73)], th, m_, 8)
    n = 48
    for i in range(n):
        a, b = -36 + 72 * i / n, -36 + 72 * (i + 1) / n
        p, q = ((RR, RR - 30), (RR - 30, RR))[i % 2]
        g.tube([P(p, a), P(q, b)], .035, dk, 5)
    for t in (-30, -15, 15, 30):
        for off in (-.45, .45):
            g.tube([P(RR - 30, t + off), P(400, t + off * 2.0)], .045, dk, 6)
        for i in range(16):
            r = RR - 40 - 28 * i
            s = -1 if i % 2 else 1
            g.tube([P(r, t - .45 * s), P(r - 28, t + .5 * s)], .022, dk, 4)
        bulbs(gb, [P(RR - 52 - 30 * i, t, -.12) for i in range(14)], .085, ('#ffc060', '#ff8a9a', '#ffc060', '#8ae0c8'), 2.6, 2.2)
    bulbs(gb, [P(RR + 1, t, -.14) for t in np.linspace(-35.6, 35.6, 84)], .10, ('#ffc460', '#ffe2a0'), 3., 2.4)
    g.build(), gb.build()
    K.glow(300, 44, 90, '#ffc068', .12), K.glow(660, 44, 90, '#ffc068', .12)


@art2d.cached
def door_png(w=520, h=290):
    """forty summers of initials, scratched through the cream paint"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    r = random.Random(40)
    items = [('I SAW MY HOUSE.', 26, 22, 50, .02, 1), ('B + O', 34, 86, 44, -.06, 0), ('DAD WAS', 312, 26, 38, .04, 2), ('SICK.', 336, 62, 38, .05, 2), ('J.K. & J.K.', 172, 88, 38, .05, 1),
             ('ANNA', 36, 144, 34, .08, 2), ('38 TIMES', 150, 142, 40, -.03, 0), ('NOT AFRAID', 330, 122, 34, -.04, 1), ('(AFRAID)', 352, 158, 28, .03, 1),
             ('E.S.', 40, 192, 36, -.1, 0), ('MOM SAYS HI', 128, 194, 32, .03, 2), ('GEORGIE', 306, 232, 38, -.03, 0), ('W + ?', 226, 240, 34, .06, 1), ('R.I.P. HAT', 38, 240, 32, .0, 1)]
    for t, x, y, s, rot, f in items:
        fnt = art2d.font(('PermanentMarker-Regular.ttf', 'BebasNeue-Regular.ttf', 'PermanentMarker-Regular.ttf')[f], s) if hasattr(art2d, 'font') else None
        q = Image.new('RGBA', (w, 70), (0, 0, 0, 0))
        dd = ImageDraw.Draw(q)
        fnt = fnt or art2d.fit(dd, t, 'PermanentMarker-Regular.ttf', 400, s)
        dd.text((7, 7), t, font=fnt, fill=(255, 250, 235, 210))                        # the bright edge of a scratch
        dd.text((5, 5), t, font=fnt, fill=(110, 58, 40, 255))
        q = q.rotate(math.degrees(rot), expand=False, resample=Image.BICUBIC, center=(0, 20))
        im.alpha_composite(q, (0, 0)) if False else im.paste(q, (x, y), q)
    d = ImageDraw.Draw(im)
    d.line([(128, 112), (118, 98), (104, 104), (108, 118), (130, 136), (150, 116), (152, 102), (138, 98), (128, 112)], fill=(110, 58, 40, 255), width=4)
    for _ in range(90):
        x, y, l, a = r.randrange(w), r.randrange(h), r.randrange(6, 40), r.uniform(-.5, .5)
        d.line((x, y, x + l * math.cos(a), y + l * math.sin(a)), fill=(130, 84, 60, 90), width=2)
    return im


def cabin(K):
    r = random.Random(12)
    cr, br, lea, dkb = paint(CREAM, .35, .35, .35, under='#a88a6a'), br_(), paint(LEATHER, .32, .10, .25, bump=.05), wood('#6a3e30', rough=.4)
    g = G('cabin')
    Xl = lambda d, k=0.: X(BL + (FL - BL) * (d - DB) / (DF - DB)) + k
    Xr = lambda d, k=0.: X(BR + (FR - BR) * (d - DB) / (DF - DB)) + k
    pl = [wood(shade('#8a5c44', q), rough=.45, along='y', grime=.4) for q in (-.12, 0., .08, -.05)]        # boards run towards us
    n = 26
    for i in range(n):
        a, b = i / n, (i + 1) / n
        p = lambda t, d: Xl(d) + (Xr(d) - Xl(d)) * t
        g.poly([(p(a, DF) + .012, DF, 0), (p(b, DF) - .012, DF, 0), (p(b, DB) - .010, DB, 0), (p(a, DB) + .010, DB, 0)], pl[r.randrange(4)])
    g.poly([(Xl(DF), DF, -.02), (Xr(DF), DF, -.02), (Xr(DB), DB, -.02), (Xl(DB), DB, -.02)], flat('#2a1820'))
    # ---- back wall: cream panels, brass beading, rail
    a, b = X(BL), X(BR)
    g.box(a, b, DB, DB + .10, 0, 1.06, cr)
    g.box(a, b, DB - .03, DB, 0, .13, dkb)
    for u0, u1 in ((349, 391), (394, 549)):
        for z in (.18, .96):
            g.box(X(u0), X(u1), DB - .022, DB, z, z + .022, br)
        for u in (u0, u1):
            g.box(X(u) - .011, X(u) + .011, DB - .022, DB, .18, .98, br)
    g.tube([(a - .04, DB + .05, 1.19), (b + .04, DB + .05, 1.19)], .052, br, 10)
    for i in range(24):
        x = a + (b - a) * i / 23
        g.lathe([(.03, 0), (.018, .03), (.026, .06), (.018, .09), (.018, .12)], x, DB + .05, 1.05, br, 8)
    # ---- the two sides, seen from inside, sweeping down towards us
    for sd, xx in ((1, Xl), (-1, Xr)):
        m_ = 14
        top = lambda t: 1.06 + .05 * math.sin(t * math.pi) - .42 * t ** 2.2
        for i in range(m_):
            d0, d1 = DB + (DF - DB) * i / m_, DB + (DF - DB) * (i + 1) / m_
            z0, z1 = top(i / m_), top((i + 1) / m_)
            q = [(xx(d1), d1, 0), (xx(d0), d0, 0), (xx(d0), d0, z0), (xx(d1), d1, z1)]
            g.poly(q if sd > 0 else q[::-1], cr)
            o_ = -.10 * sd
            q = [(xx(d1, o_), d1, z1), (xx(d1), d1, z1), (xx(d0), d0, z0), (xx(d0, o_), d0, z0)]
            g.poly(q if sd > 0 else q[::-1], dkb)
        g.tube([(xx(DB + (DF - DB) * t, -.05 * sd), DB + (DF - DB) * t, top(t) + .11) for t in np.linspace(0, 1, 15)] + [(xx(DF, -.05 * sd), DF - .10, top(1) - .05), (xx(DF, -.05 * sd), DF - .02, .30)], .05, br, 9)
        for t in np.linspace(.04, .96, 9):
            d = DB + (DF - DB) * t
            g.tube([(xx(d, -.05 * sd), d, top(t)), (xx(d, -.05 * sd), d, top(t) + .11)], .02, br, 6)
        for zz in (.16, .86):                                    # beading along the inside
            g.tube([(xx(DB + (DF - DB) * t, .012 * sd), DB + (DF - DB) * t, zz * top(t) / 1.06) for t in np.linspace(.02, .98, 9)], .014, br, 5)
    g.build()
    # ---- the bench
    g = G('bench')
    u0, u1 = 398., 546.
    df, ds = D(244), DB - .14
    k = 10
    crest = lambda t: 1.18 + .34 * math.sin(math.pi * t) ** .8
    g.box(X(u0), X(u1), df + .06, ds, .06, .40, dkb)
    g.box(X(u0) + .1, X(u1) - .1, df + .045, df + .06, .12, .34, paint(CREAM, .4, .4, .5))
    for i in range(k):
        p, q = X(u0) + (X(u1) - X(u0)) * i / k, X(u0) + (X(u1) - X(u0)) * (i + 1) / k
        bulge = lambda u, v, e=.5: (max(0., math.sin(math.pi * u)) ** e) * (max(0., math.sin(math.pi * v)) ** e)
        g.sheet(lambda u, v: (p + .006 + (q - p - .012) * u, df - .02 + (ds - df + .02) * v - .05 * (1 - v) ** 6, .40 + .07 * min(1, v * 8 + .1) + .05 * bulge(u, .08 + .84 * v)), 8, 8, lea)
        for lv, (z0, z1) in enumerate(((.0, .5), (.5, 1.))):
            zt = lambda t, u: .47 + (crest((i + u) / k) - .47) * t
            g.sheet(lambda u, v: (p + .006 + (q - p - .012) * u, ds + .02 - .02 * (1 - v) - .10 * bulge(u, v, .55), zt(z0 + (z1 - z0) * v, u)), 8, 6, lea)
            if i:
                g.ball(p, ds - .02, zt(z0 if lv else .03, 0), .026, br, 8)
    g.tube([(X(u0) + (X(u1) - X(u0)) * t, ds + .02, crest(t) + .03) for t in np.linspace(0, 1, 25)], .042, br, 9)
    for u in (u0, u1):                                           # scrolled ends
        x = X(u)
        g.box(x - .05, x + .05, df + .02, ds + .06, 0, .74, dkb)
        g.lathe([(0, -.07), (.13, -.07), (.13, .07), (0, .07)], x, df + .10, .74, dkb, 18, 'x') if False else g.tube([(x, df + .02, .76), (x, ds + .04, .82)], .075, lea, 10)
        g.ball(x, df, .76, .085, br, 12)
    g.build()
    # ---- door, right: initials
    g = G('cabin door')
    g.box(X(554), X(611), DB - .055, DB - .004, .06, 1.10, paint('#f4e8cc', .35, .45, .35, under='#a88a6a'), top=br)
    for z in (.26, .84):
        g.box(X(606), X(613), DB - .085, DB - .055, z, z + .08, br)
    for u in (554, 611):
        g.box(X(u) - .015, X(u) + .015, DB - .07, DB - .055, .06, 1.10, br)
    g.lathe([(.055, 0), (.055, .03), (.024, .06), (.038, .12), (0, .13)], X(559), DB - .055, .62, br, 12, 'y')
    g.build()
    geo.card(door_png(), X(584), .58, 1.68, .95, DB - .060, .6, name='initials sharp')
    # ---- the rules, left
    geo.card(pr.placard(('REMAIN SEATED.', 'HOLD HATS.', 'HOLD HANDS.'), 380, 230, '#f6ecd0', '#8a2430', font_='BebasNeue-Regular.ttf', border=True, wear=.25, pad=.08), X(370), .575, 1.36, .74, DB - .03, .4, name='rules sharp')
    # ---- posts: twisted brass
    g = G('posts')
    for u, d, z0, zt in ((BL - 1, DB + .05, 1.19, 5.3), (BR + 1, DB + .05, 1.19, 5.3), (FL - 2, DF, .30, 8.55), (FR + 2, DF, .30, 8.55)):
        x, near = X(u), d < -5
        w = .075 if near else .05
        g.lathe([(w * 2, 0), (w * 2, .06), (w * 1.2, .14), (w, .3), (w, zt - z0 - .3), (w * 2, zt - z0 - .1), (w * 2, zt - z0)], x, d, z0, br, 12)
        m_ = 60 if near else 34
        g.tube([(x + w * .9 * math.cos(i * .7), d + w * .9 * math.sin(i * .7), z0 + .4 + (zt - z0 - .9) * i / m_) for i in range(m_)], w * .45, br, 5)
    g.build()
    canopy(K, br, r)
    hull(K, br, cr)
    crumbs(K)


def canopy(K, br, r):
    """a striped bell: the edge at screen line 92, the crown under the pin of the wheel"""
    ce, cd = cloth('#f2e4c4', rough=.8), cloth('#c23a3c', rough=.8)
    d0, w, y0, y1 = -12.4, 163., 83., 19.
    n = 15
    xc = 480.
    def pt(a, v):
        """a -1..1 along the edge, v 0..1 up to the crown"""
        k = math.cos(v * math.pi / 2) ** .8 * .93 + .07
        y = y0 - (y0 - y1) * (math.sin(v * math.pi / 2) ** .75) * (1 - .05 * a * a) + 7 * (1 - a * a) * (1 - v)
        d = d0 + 4.8 * v
        return X(xc + w * a * k), d + 1.2 * a * a, Z(y, d + 1.2 * a * a)
    g, gt = G('canopy'), G('canopy trim')
    for i in range(n):
        a0, a1 = -1 + 2 * i / n, -1 + 2 * (i + 1) / n
        c = cd if i % 2 else ce
        g.sheet(lambda u, v: (lambda p: (p[0], p[1] - .16 * math.sin(math.pi * u) * (1 - v), p[2] - .05 * math.sin(math.pi * u)))(pt(a0 + (a1 - a0) * u, v)), 8, 12, c)
        m_ = 9                                                   # the scallops
        top = [pt(a0 + (a1 - a0) * j / m_, 0) for j in range(m_ + 1)]
        bot = [(p[0], p[1] - .02, p[2] - .34 - .24 * math.sin(math.pi * j / m_) ** .7) for j, p in enumerate(top)]
        for j in range(m_):
            g.poly([bot[j], bot[j + 1], (top[j + 1][0], top[j + 1][1] - .02, top[j + 1][2]), (top[j][0], top[j][1] - .02, top[j][2])], c)
        gt.tube([(p[0], p[1] - .05, p[2] - .03) for p in bot], .028, cloth('#d8a24a'), 5)
        gt.ball((bot[4][0] + bot[5][0]) / 2, bot[4][1] - .05, bot[4][2] - .10, .06, cloth('#d8a24a'), 8)
    g.build()
    gt.tube([(p[0], p[1] - .08, p[2]) for p in (pt(-1 + 2 * i / 40, 0) for i in range(41))], .07, br, 9)
    for i in range(1, n):
        a = -1 + 2 * i / n
        gt.tube([(p[0], p[1] - .03, p[2]) for p in (pt(a, v / 10) for v in range(11))], .022, br, 5)
    c = pt(0, 1)
    gt.lathe([(.75, -.10), (.80, .0), (.62, .12), (.30, .22), (.16, .40), (.22, .50), (.10, .62), (0, .64)], c[0], c[1] - .2, c[2] - .05, br, 22)
    x, dd = X(480), .9
    for sd in (-1, 1):                                           # the fork that holds it
        gt.tube([(X(480 + sd * 62), -8., Z(37, -8.)), (X(480 + sd * 50), -6., Z(20, -6.)), (X(480 + sd * 18), -4., Z(8, -4.)), (x, -3.5, Z(6, -3.5))], .10, metal('#5a5460', .4, .4, .4), 9)
    gt.lathe([(0, -.1), (.34, -.1), (.34, .25), (.18, .3), (.18, 1.2)], x, -4.2, Z(5, -4.2), br, 20, 'y')
    gt.build()
    gb = G('canopy bulbs noink')
    bulbs(gb, [(p[0], p[1] - .17, p[2]) for p in (pt(-1 + 2 * (i + .5) / 30, 0) for i in range(30))], .062, ('#ffc868', '#ffe6b0'), 2.2, 2.3)
    gb.build()
    # ---- the lamp that is off, with its label
    x, d = X(480), -6.
    with grab() as o:
        g = G('cabin lamp')
        yt, yb = 94., 127.
        g.tube([(x, d, Z(yt - 8, d)), (x, d, Z(yb - 9, d))], .018, br, 5)
        g.lathe([(.05, .42), (.07, .30), (.20, .20), (.24, .06), (.25, 0), (.22, .0)], x, d, Z(yb, d), br, 18)
        g.lathe([(0, -.16), (.10, -.14), (.15, -.05), (.15, .03)], x, d, Z(yb, d), flat('#e8e0d8', .15, .7), 14)
        g.tube([(x + .16, d - .1, Z(yb, d)), (x + .17, d - .12, Z(yb + 7, d))], .010, br, 4)
        g.build()
        geo.card(pr.placard(('OFF = STARS',), 240, 80, '#f6ecd0', '#3a2a4a', font_='BebasNeue-Regular.ttf', wear=.1, pad=.06), x + .17, Z(yb + 11, d), 1.02, .32, d - .13, .6, rot=.05, name='label sharp')
    K.sprite('lamp', 'sway', 480, 86, o, amp=2.6, speed=.7)


def hull(K, br, cr):
    """the belly below the floor, with the name of the island"""
    g = G('hull')
    red = paint('#a8303a', .35, .3, .35, under='#f0e2c2')
    prof = [(0, 0), (-.18, -.22), (-.26, -.62), (-.20, -1.05), (.10, -1.55), (.9, -2.1), (2.2, -2.5)]
    xl, xr = X(FL) - .10, X(FR) + .10
    shr = lambda p: max(0., p + .10) * .9
    for i, ((pa, za), (pb, zb)) in enumerate(zip(prof, prof[1:])):
        q = [(xl + shr(pb), DF + pb, zb), (xr - shr(pb), DF + pb, zb), (xr - shr(pa), DF + pa, za), (xl + shr(pa), DF + pa, za)]
        g.poly(q, (cr, cr, red, red, cr, cr)[i], True)
    for (p, z), rr in ((prof[0], .07), (prof[2], .04), (prof[4], .045)):
        g.tube([(xl + shr(p) - .02, DF + p - .02, z), (xr - shr(p) + .02, DF + p - .02, z)], rr, br, 8)
    g.build()
    geo.card(pr.placard(('HOME',), 420, 110, '#f6ecd0', '#8a2430', font_='Rye-Regular.ttf', border=True, wear=.25, pad=.10), X(480), -.72, 3.4, .84, DF - .32, .6, name='island sharp')
    for sd in (-1, 1):
        geo.card(pr.placard(('LAMPLIGHT PIER',), 420, 74, '#a8303a', '#f4dca0', font_='BebasNeue-Regular.ttf', wear=.35, pad=.06), X(480 + sd * 98), -.80, 2.6, .46, DF - .30, .6, name='pier sharp')


@art2d.cached
def stub_png():
    im = Image.new('RGBA', (120, 60), '#e8a890')
    d = ImageDraw.Draw(im)
    d.rectangle((6, 6, 113, 53), outline='#8a3440', width=3)
    d.text((60, 30), 'ONE RIDE', font=art2d.fit(d, 'ONE RIDE', 'BebasNeue-Regular.ttf', 96, 34), fill='#7a2430', anchor='mm')
    return im


def crumbs(K):
    """what forty summers leave on the boards; low in contrast"""
    r = random.Random(77)
    for u, y, a in ((372, 262, .3), (384, 266, -.5)):
        geo.floor_card(stub_png(), X(u), D(y), .34, .52, z=.012, rot=a, glow=.05, name='stub flat')
    g = G('popcorn noink')
    for _ in range(16):
        u, y = r.gauss(586, 9), r.gauss(276, 5)
        g.ball(X(u), D(y), .03, r.uniform(.022, .036), flat('#f0dca8'), 6)
    x, d = X(603), D(266)                                         # the bag they fell out of
    g.poly([(x - .16, d - .1, .01), (x + .18, d - .16, .01), (x + .24, d + .1, .24), (x - .10, d + .14, .26)], cloth('#e8d8c0', '#b8404a', .10))
    g.build()


def guests(K):
    """a gull and a balloon"""
    with grab() as o:
        lf.bird(K, 'gull', 566, SY(1.24, DB + .05), 'stand', -1, d=DB + .02, k=1.05, name='gull_rider')
    K.sprite('gull_rider', 'sway', 566, SY(1.24, DB), o, amp=1.4, speed=.9)
    with grab() as o:
        d = -12.6
        x, z = X(651), Z(150, d)
        g = G('balloon')
        g.lathe([(0, -.62), (.06, -.60), (.05, -.54), (.24, -.36), (.42, -.08), (.46, .12), (.40, .34), (.24, .50), (0, .56)], x, d, z, paint('#f0c050', .14, 0, 0, coat=1.), 22)
        g.tube([(x, d, z - .6), (x + .06, d, z - 1.6), (x - .08, d, z - 2.7), (X(634), d + .1, Z(238, d))], .010, flat('#e8dcd0'), 4)
        g.build()
    K.sprite('balloon', 'sway', 634, 238, o, amp=3.2, speed=.55)
    for i, (sd, u) in enumerate(((-1, 316), (1, 644))):          # a streamer at each corner of the canopy
        with grab() as o:
            d = -12.5
            g = G(f'streamer {i}')
            for j, c in enumerate(('#d8a03c', '#3f8f90', '#c86a80')):
                g.sheet(lambda a, b: (X(u) + (.10 * j - .10) + .05 * a + .16 * math.sin(b * 5 + j) * b, d - .03 * j, Z(90, d) - (1.5 + .35 * j) * b), 2, 14, cloth(c))
            g.build()
        K.sprite(f'streamer{i}', 'sway', u, 90, o, amp=6, speed=1.1 + .2 * i)


def gallery(K):
    """act4_done: the wheel stops at the top now, and one can get off"""
    ir, br, wd = paint('#4a4a68', .5, .5, .5, under='#7a5040'), br_(), [wood(shade('#7a5a50', q), rough=.6, along='x', grime=.5) for q in (-.1, 0, .1)]
    r = random.Random(3)
    yb, y0, y1, yf = 236., 252., 326., 350.
    for a, b in ((-30, 325), (635, 990)):
        g = G('gallery')
        for i in range(12):                                      # cross bars; between them one sees the sea
            u = a + (b - a) * i / 11
            g.box(X(u) - .06, X(u) + .06, D(yf), D(yb), -.16, -.03, ir)
        for y in (yb, 243.5, 333, 341.5, yf):
            g.box(X(a), X(b), D(y) - .05, D(y) + .05, -.05, .0, ir)
        n = 9
        for i in range(n):                                       # the duckboards
            d0, d1 = D(y1 - (y1 - y0) * i / n), D(y1 - (y1 - y0) * (i + 1) / n)
            u = a
            while u < b:
                w = r.uniform(70, 130)
                v = min(b, u + w)
                g.box(X(u) + .012, X(v) - .012, d0 + .03, d1 - .03, -.03, .025, r.choice(wd))
                u += w
        g.build()
        g = G('gallery rail')
        d = D(yb)
        for z, q in ((1.18, .05), (.62, .03)):
            for p0, p1 in (((a, 40), (80, b)) if a < 0 else ((a, b),)):
                g.tube([(X(p0), d, z), (X(p1), d, z)], q, br if z > 1 else ir, 8)
        for i in range(9):
            u = a + 8 + (b - a - 16) * i / 8
            if a < 0 and 34 < u < 86:
                continue
            g.lathe([(.07, 0), (.045, .08), (.04, 1.15), (.075, 1.2), (.05, 1.3), (0, 1.33)], X(u), d, 0, ir, 10)
        g.build()
    g, d = G('gate off'), D(yb)                                   # door `off`, x 60
    for u in (40, 80):
        g.lathe([(.12, 0), (.12, .1), (.07, .2), (.065, 3.0), (.12, 3.08), (.12, 3.16), (0, 3.4)], X(u), d, 0, ir, 14)
    g.tube([(X(60) + .72 * math.cos(math.pi * i / 16), d, 3.05 + .62 * math.sin(math.pi * i / 16)) for i in range(17)], .05, br, 8)
    for i in range(5):                                           # the first rungs of a ladder that goes down behind it
        g.tube([(X(49), d + .5, -.1 - .3 * i), (X(71), d + .5, -.1 - .3 * i)], .035, ir, 6)
    for u in (49, 71):
        g.tube([(X(u), d + .5, -1.6), (X(u), d + .5, .9), (X(u), d + .2, 1.05), (X(u), d, .95)], .045, br, 7)
    g.build()
    geo.card(pr.placard(('STEP OFF',), 300, 84, '#f6ecd0', '#8a2430', font_='BebasNeue-Regular.ttf', border=True, wear=.2, pad=.08), X(60), 3.02, 1.52, .42, d - .10, .6, name='step off sharp', glow=.12)
    g = G('top stop')
    u, d = 740, D(yb) + .15
    for q in (-20, 20):
        g.box(X(u + q) - .04, X(u + q) + .04, d, d + .07, 0, 2.5, wood('#6a4a3a'))
    g.build()
    geo.card(pr.placard(('IT STOPS HERE NOW.', 'I MEANT TO DO THAT.', 'ELI'), 460, 260, '#f6ecd0', '#3a2a4a', head='#a8303a', font_='BebasNeue-Regular.ttf', wear=.2, pad=.08), X(u), 2.05, 2.3, 1.3, d - .04, .6, name='top stop sharp', glow=.10)
    for u in (180, 850):                                         # a lamp over the boards
        g = G(f'gallery lamp {u}')
        g.lathe([(.08, 0), (.045, .1), (.04, 2.6), (.09, 2.66), (.05, 2.8)], X(u), D(yb) + .1, 0, ir, 10)
        g.ball(X(u), D(yb) + .1, 3.0, .20, emit('#ffd090', 5, 2.2), 14)
        g.build()
        geo.light('POINT', (X(u), D(yb) - .5, 2.9), 90, '#ffc070', .25)
        K.glow(u, SY(3.0, D(yb)), 60, '#ffc070', .16)


def front(K):
    """two dark pieces of the wheel, nearer than the cabin"""
    d, ink = D(396), flat('#241a34', .8)
    for i, (u, sd) in enumerate(((112, 1), (848, -1))):
        with grab() as o:
            g = G(f'fg girder {i}')
            P = lambda t, q: (X(u + sd * (-64 + 74 * t)) + q * .30, d, Z(330 + 70 * t, d) + q * .30 * sd)
            for q in (-1, 1):
                g.tube([P(-.5, q), P(1.3, q)], .085, ink, 7)
            for j in range(9):
                g.tube([P(-.5 + .2 * j, -1 if j % 2 else 1), P(-.3 + .2 * j, 1 if j % 2 else -1)], .045, ink, 5)
            g.build()
        K.front(f'girder{i}', [(u, 396)], o, parallax=1.25, soft=.7)


# ================================================================================================= the postcard
WL = 350.                                                        # the waterline


@art2d.cached
def postcard(v=2, den=6):
    from scn.skypaint import Sky, fractal, smooth
    s = Sky(960, -28, 388, 3, 5)
    s.grade([(-28, '#050822'), (40, '#0a1038'), (130, '#151a56'), (210, '#2c2670'), (270, '#573a80'), (304, '#94587e'), (318, '#c07a78'), (319, '#3c3470'), (350, '#1c2056'), (388, '#0b1036')], 5.)
    s.stars(520, 230, '#f0f0ff', .10)
    s.glow(480, 235, 330, 240, '#ff9a60', .40, 1.6)
    mx = 212                                                     # the camera shows x 160 to 800 here: the moon hangs well inside
    s.glow(mx, 88, 90, 70, '#8a98e8', .30, 1.6)
    s.disc(mx, 88, 10., '#fffbe8', .6)
    k = np.clip((9.6 - np.hypot(s.xx - mx - 5, s.yy - 85.5)) / .8, 0, 1)[..., None]
    s.a += (np.array(post.rgbf('#1c2260'), np.float32) - s.a) * k
    for y, h, a_, sd in ((60, 7., .45, 3), (128, 8., .6, 9), (196, 8., .7, 14), (248, 6., .75, 21), (284, 4., .7, 25)):
        n = fractal(s.w, s.h, 7, 40, np.random.default_rng(sd), 5) - .5
        q = (s.yy - y - 6 * np.sin(s.xx * .010 + sd) + n * 28) / h
        k = np.clip(1.15 - np.abs(q), 0, 1) ** 1.1 * a_ * smooth(.42, .60, fractal(s.w, s.h, 9, 6, np.random.default_rng(sd + 50), 4) + .05)
        low = smooth(-.2, .9, q)[..., None]
        near = np.exp(-((s.xx - 480) / 300.) ** 2)[..., None] * .9
        c = np.array(post.rgbf('#2a2866'), np.float32) * (1 - low * near) + np.array(post.rgbf('#e08a80'), np.float32) * low * near
        s.a += (c - s.a) * k[..., None]
    pic = Image.fromarray((np.clip(s.done(1.2, .5), 0, 1) * 255).astype(np.uint8)).convert('RGB').resize((960 * den, 416 * den), Image.BICUBIC)
    glow = Image.new('RGB', pic.size)
    d, e = ImageDraw.Draw(pic), ImageDraw.Draw(glow)
    P = lambda x, y: (x * den, (y + 28) * den)

    def poly(p, c):
        q = [P(*v) for v in p]
        d.polygon(q, fill=c), e.polygon(q, fill=0)

    def line(p, w, c):
        d.line([P(*v) for v in p], fill=c, width=max(1, round(w * den)), joint='curve')

    def lamp(x, y, r, c, k=1.):
        a, b = P(x, y)
        e.ellipse((a - r * den, b - r * den, a + r * den, b + r * den), fill=rgb(c, k))

    def rect(x0, y0, x1, y1, c, k=1.):
        e.rectangle((*P(x0, y0), *P(x1, y1)), fill=rgb(c, k))
    r = random.Random(23)
    # ---- the town on its bluff, right; far away it is a low dark line with everybody's windows
    top = lambda x: 322 - 27 * smooth_(640, 800, x) - 7 * math.sin(x * .03) * smooth_(700, 800, x)
    poly([(600, 324)] + [(x, top(x)) for x in range(600, 964, 6)] + [(960, 352), (600, 352)], '#1c1a48')
    x = 690
    while x < 960:
        w, h = r.uniform(8, 14), r.uniform(8, 19)
        y = top(x) + 2
        c = r.choice(('#2a2452', '#30285a', '#262250'))
        poly([(x, y), (x, y - h), (x + w - .5, y - h), (x + w - .5, y)], c)
        for q in (.2, .7):
            poly([(x + w * q, y - h), (x + w * q, y - h - 2.4), (x + w * q + 1.8, y - h - 2.4), (x + w * q + 1.8, y - h)], c)
        for lv in range(int(h / 4)):
            for i in range(int(w / 3.4)):
                if r.random() < .42:
                    wx, wy = x + 1.4 + 3.4 * i, y - h + 2 + 4 * lv
                    rect(wx, wy, wx + 1.3, wy + 1.9, r.choice(WARM), r.uniform(.5, .95))
        x += w
    x, y = 862, top(862) - 14                                    # Rosie's roof
    line([(x - 3, y), (x, y - 22), (x + 3, y)], .5, '#5a4478')
    line([(x - 1.6, y - 10), (x + 1.6, y - 10)], .4, '#5a4478')
    lamp(x, y - 23, 1.5, '#ff3428')
    rect(x - 1.1, y + 4, x + 1.1, y + 7, '#fff0a0')
    for i in range(44):
        x = 690 + 6.2 * i
        lamp(x, top(x) + 9 + 1.5 * math.sin(i), .55, '#ffc070', .85)
    # ---- the pier: from the town out to the wheel and a little further
    dk = '#17143a'
    for x in range(112, 962, 11):
        line([(x, 340), (x + (2 if x % 22 else -2), 353)], .9, dk)
    for x in range(112, 940, 44):
        line([(x, 344), (x + 11, 352)], .45, dk), line([(x + 11, 344), (x, 352)], .45, dk)
    poly([(104, 338), (960, 338), (960, 342), (104, 342)], '#2a2050')
    line([(104, 338), (960, 338)], .5, '#a87868')
    for x in range(108, 960, 6):                                 # rail and beads
        line([(x, 338), (x, 334.6)], .35, '#3a2c5c')
    line([(106, 334.6), (960, 334.6)], .4, '#4a3868')

    def tent(x, w, h, wall, c1, c2, n=8):
        rect(x - w / 2 + 1, 338 - wall, x + w / 2 - 1, 337, '#f09a48', .72)
        for i in range(5):
            line([(x - w / 2 + 1 + (w - 2) * i / 4, 338), (x - w / 2 + 1 + (w - 2) * i / 4, 338 - wall)], .6, '#4a2444')
            e.line([P(x - w / 2 + 1 + (w - 2) * i / 4, 338), P(x - w / 2 + 1 + (w - 2) * i / 4, 338 - wall)], fill=0, width=3)
        for i in range(n):
            a, b = -1 + 2 * i / n, -1 + 2 * (i + 1) / n
            poly([(x, 338 - wall - h), (x + a * w / 2, 338 - wall), (x + b * w / 2, 338 - wall)], (c1, c2)[i % 2])
        for i in range(int(w / 3) + 1):
            lamp(x - w / 2 + 3 * i, 338 - wall + .4, .62, ('#ffd070', '#fff0c0')[i % 2])
        line([(x, 338 - wall - h), (x, 338 - wall - h - 6)], .5, '#c89a70')
        poly([(x, 338 - wall - h - 6), (x + 6, 338 - wall - h - 4.6), (x, 338 - wall - h - 3)], '#c8503c')
    tent(186, 34, 11, 13, '#3f6f88', '#cdbfb4')                   # bandstand
    tent(652, 62, 17, 17, '#a83a40', '#dcc8b0', 10)               # the carousel
    for i, x in enumerate(range(716, 880, 23)):                   # the stalls
        tent(x, 18, 5, 9, ('#a83a40', '#3f7f80', '#c08838', '#7a4a90')[i % 4], '#dcc8b0', 6)
    for sd in (-1, 1):                                           # the arch
        poly([(910 + sd * 19 - 3, 338), (910 + sd * 19 - 3, 316), (910 + sd * 19, 308), (910 + sd * 19 + 3, 316), (910 + sd * 19 + 3, 338)], '#b8685c')
        lamp(910 + sd * 19, 308, 1.1, '#ffe0a0')
    poly([(891, 325), (891, 317), (929, 317), (929, 325)], '#a83a40')
    for i in range(12):
        lamp(894 + 2.9 * i, 321, .9, '#ffe2a0')
    a = 112
    while a < 888:                                               # strings of lamps from post to post
        if not (392 < a < 560):
            line([(a, 338), (a, 319)], .6, '#4a3868')
            for i in range(9):
                t = i / 8
                lamp(a + 24 * t, 320 + 5 * 4 * t * (1 - t), .62, ('#ffc468', '#ffe0a0', '#ff8aa0', '#8ae0c0')[i % 4], .95)
        a += 24
    for _ in range(150):                                         # everybody is out, and looking up
        x = r.choice((r.gauss(480, 60), r.uniform(120, 880)))
        h = r.uniform(4.6, 6.2)
        line([(x, 338), (x, 338 - h * .7)], 1.7, '#1c1434')
        d.ellipse([*P(x - .9, 338 - h - .3), *P(x + .9, 338 - h + 1.5)], fill='#1c1434')
    # ---- the barge, far out at the left
    poly([(36, 349), (90, 349), (86, 354), (42, 354)], '#141233')
    poly([(44, 349), (44, 342), (56, 342), (56, 349)], '#1c1a42')
    line([(66, 349), (72, 322), (94, 334)], .8, '#1c1a42'), line([(94, 334), (94, 341)], .3, '#1c1a42')
    d.ellipse([*P(92, 341), *P(96, 345)], fill='#1c1a42')
    # ---- legs, iron, rim
    for sd in (-1, 1):
        for q in (0, 9):
            line([(CX, CY), (CX + sd * (52 + q), 338)], 1.5 if not q else .8, '#4a3054' if q else '#7a4a5c')
        for i in range(8):
            t, u = .2 + .1 * i, .28 + .1 * i
            line([(CX + sd * 52 * t, CY + 103 * t), (CX + sd * 61 * u, CY + 103 * u)], .45, '#5a3a58')
    A = lambda R_, t: (CX + R_ * math.sin(t), CY - R_ * math.cos(t))
    circ = lambda R_, n=180: [A(R_, 2 * math.pi * i / n) for i in range(n + 1)]
    for i in range(24):
        t = 2 * math.pi * i / 24
        line([A(8, t), A(CR - 2, t)], .55 if i % 2 else .9, '#8a5a60')
        line([A(62, t), A(90, t + math.pi / 24)], .35, '#6a4458'), line([A(62, t), A(90, t - math.pi / 24)], .35, '#6a4458')
        a, b = A(76, t + math.pi / 24), 3.4
        d.ellipse([*P(a[0] - b, a[1] - b), *P(a[0] + b, a[1] + b)], outline='#7a4a58', width=3)
    for R_, w, c in ((CR, 1.7, '#c08a70'), (CR - 9, 1.0, '#a87464'), (62, .9, '#9a6a60'), (34, .7, '#8a5a5c')):
        line(circ(R_), w, c)
    for i in range(96):
        t = 2 * math.pi * i / 96
        line([A(CR, t), A(CR - 9, t + math.pi / 96 * (1 if i % 2 else -1))], .4, '#9a6a60')
    d.ellipse([*P(CX - 7, CY - 7), *P(CX + 7, CY + 7)], fill='#b8705c')
    for i in range(96):
        lamp(*A(CR, 2 * math.pi * i / 96), .95, ('#ffc060', '#ffe6b0')[i % 2])
    for i in range(48):
        lamp(*A(62, 2 * math.pi * i / 48), .6, '#ff9aa0', .9)
    for i in range(24):
        for j in range(3):
            lamp(*A(68 + 8 * j, 2 * math.pi * i / 24), .5, '#ffd080', .8)
    # ---- gondolas: eleven, and the one at the top
    tubs = ('#c8504a', '#4a9a98', '#d8a048', '#8a68a8', '#c87890', '#5a88b8')
    for i in (6, 5, 7, 4, 8, 3, 9, 2, 10, 1, 11, 0):
        x, y = A(CR, 2 * math.pi * i / 12)
        k = 1.32 if i == 0 else 1.
        c = tubs[i % 6] if i else '#b03440'
        y0 = y - .4 if i == 0 else y
        w, hh = 7.2 * k, 14.6 * k
        line([(x, y - 1), (x, y0 + 2.4)], .8, '#5a3a48')
        rect(x - w * .86, y0 + 3.6 * k, x + w * .86, y0 + 9 * k, '#ffcf80' if i == 0 else '#ffae58', .92 if i == 0 else .62)
        for q in (-1, 1):
            e.line([P(x + q * w * .88, y0 + 3 * k), P(x + q * w * .88, y0 + 10 * k)], fill=0, width=3)
            line([(x + q * w * .88, y0 + 3 * k), (x + q * w * .88, y0 + 10 * k)], .6, '#e0a860')
        poly([(x - w, y0 + 8.6 * k), (x + w, y0 + 8.6 * k), (x + w * .86, y0 + 12 * k), (x + w * .5, y0 + hh), (x - w * .5, y0 + hh), (x - w * .86, y0 + 12 * k)], c)
        poly([(x - w, y0 + 8.6 * k), (x + w, y0 + 8.6 * k), (x + w, y0 + 9.6 * k), (x - w, y0 + 9.6 * k)], '#f4e4c0')
        for j in range(6):                                       # canopy
            a, b = -1 + j / 3, -1 + (j + 1) / 3
            poly([(x + a * w * 1.12, y0 + 3.8 * k), (x + b * w * 1.12, y0 + 3.8 * k), (x + b * w * .3, y0 + .6 * k), (x + a * w * .3, y0 + .6 * k)], ('#c8443c', '#f0e4c8')[j % 2])
    for x in range(430, 531, 2):                                 # the pier again, in front of the lowest one, and the hut where one gets in
        pass
    poly([(440, 338), (520, 338), (520, 350), (440, 350)], '#2a2050'), poly([(440, 341), (520, 341), (520, 354), (440, 354)], '#1a1640')
    line([(440, 338), (520, 338)], .5, '#a87868')
    poly([(455, 338), (455, 325), (505, 325), (505, 338)], '#a83a40')
    rect(459, 328, 501, 336, '#ffb860', .8)
    for q in range(459, 505, 7):
        line([(q, 325), (q, 338)], .9, '#7a2c38'), e.line([P(q, 325), P(q, 338)], fill=0, width=5)
    for j in range(10):
        poly([(452 + 5.6 * j, 325.6), (457.6 + 5.6 * j, 325.6), (460.4 + 4.0 * j + .6, 319), (460.4 + 4.0 * j - 3.4, 319)], ('#c8443c', '#f0e4c8')[j % 2])
    for j in range(15):
        lamp(452 + 4 * j, 326, .6, ('#ffd070', '#fff0c0')[j % 2])
    for x in (446, 451, 509, 514, 519):
        line([(x, 338), (x, 334)], 1.7, '#1c1434'), d.ellipse([*P(x - .9, 332), *P(x + .9, 334)], fill='#1c1434')
    small = (960 * 3, 416 * 3)
    base = np.asarray(pic.resize(small, Image.LANCZOS), np.float32) / 255
    e_ = glow.resize(small, Image.LANCZOS)
    out = 1 - (1 - base) * (1 - np.asarray(e_, np.float32) / 255)
    for rad, k in ((.5, .8), (1.5, .85), (5., .75), (16., .6), (44., .35)):
        out = 1 - (1 - out) * (1 - np.clip(np.asarray(e_.filter(ImageFilter.GaussianBlur(rad * 3)), np.float32) / 255 * k, 0, 1))
    # ---- the water gives it all back, a little shorter and broken into strokes
    j = int((WL + 28) * 3)
    n = small[1] - j
    lights = 1 - (1 - np.asarray(e_, np.float32) / 255) * (1 - np.asarray(e_.filter(ImageFilter.GaussianBlur(4)), np.float32) / 255)
    def mirror(a, k, blur):
        q = Image.fromarray((np.clip(a[:j], 0, 1) * 255).astype(np.uint8)).transpose(Image.FLIP_TOP_BOTTOM)
        q = q.resize((small[0], int(j * k)), Image.LANCZOS).crop((0, 0, small[0], n + 60))
        a = np.asarray(q, np.float32) / 255
        c = np.cumsum(np.concatenate([np.zeros((1, *a.shape[1:]), np.float32), a]), 0)          # drawn long downwards
        return np.stack([(c[y + 1] - c[max(0, y + 1 - blur)]) / min(y + 1, blur) for y in range(n)])
    sky_, col = mirror(out, .40, 8), mirror(lights, .40, 42)
    yy, xx = np.mgrid[0:n, 0:small[0]].astype(np.float32) / 3
    rn = np.random.default_rng(12)
    nz = np.zeros((n, small[0]), np.float32)                     # flat strokes, small at the pier, longer towards us
    for q, (cx, cy) in enumerate(((190, 34), (110, 19), (420, 60))):
        g = np.asarray(Image.fromarray((rn.random((cy, cx)) * 255).astype(np.uint8)).resize((small[0], n), Image.BICUBIC), np.float32) / 255
        nz += (g - .5) * (.9, .7, .6)[q]
    wob = nz * (2.5 + yy * .12)
    ix, iy = np.clip(((xx + wob) * 3).astype(int), 0, small[0] - 1), (yy * 3).astype(int)
    lit_, calm = smooth(-.10, .22, nz)[..., None], smooth(-.35, .1, nz)[..., None]
    fade = (1 - yy / (n / 3) * .30)[..., None]
    out[j:] = np.array([.055, .062, .22], np.float32) + sky_[iy, ix] * (.30 + .32 * calm) * fade
    out[j:] = 1 - (1 - np.clip(out[j:], 0, 1)) * (1 - np.clip(col[iy, ix] * 2.6 * lit_ * fade, 0, 1))
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).convert('RGBA')


@art2d.cached
def star_png(k=8, v=1):
    """the star of bulbs that turns on the wheel: 24 rays in five colours, and a small rose round the hub"""
    n = 2 * 62 * k
    e = Image.new('RGB', (n, n))
    d = ImageDraw.Draw(e)
    cols = ('#ffd070', '#ff7a90', '#ffd070', '#70e0c0', '#ffd070', '#8ab0ff')
    for i in range(24):
        t = 2 * math.pi * i / 24
        for j in range(8 if i % 2 == 0 else 4):
            R_ = (12 + 6.1 * j) if i % 2 == 0 else 36 + 6.1 * j
            x, y, q = n / 2 + R_ * k * math.sin(t), n / 2 - R_ * k * math.cos(t), (.62 + .05 * j) * k
            d.ellipse((x - q, y - q, x + q, y + q), fill=rgb(cols[(i // 2) % 6]))
    for i in range(12):
        t = 2 * math.pi * i / 12
        x, y, q = n / 2 + 7 * k * math.sin(t), n / 2 - 7 * k * math.cos(t), .7 * k
        d.ellipse((x - q, y - q, x + q, y + q), fill=rgb('#fff0c0'))
    a = np.asarray(e, np.float32) / 255
    for rad, q in ((.6, .8), (1.8, .9), (4.5, .6)):
        a = 1 - (1 - a) * (1 - np.clip(np.asarray(e.filter(ImageFilter.GaussianBlur(rad * k)), np.float32) / 255 * q, 0, 1))
    m = a.max(-1)
    return Image.fromarray((np.concatenate([np.clip(a / np.maximum(m, 1e-3)[..., None], 0, 1), np.where(m < .02, 0, m)[..., None]], -1) * 255).astype(np.uint8))


@art2d.cached
def ring_png(step, k=6):
    """every third pair of bulbs on the rim, brighter: three of these run round"""
    n = int(2 * 110 * k)
    e = Image.new('RGB', (n, n))
    d = ImageDraw.Draw(e)
    for i in range(96):
        if (i // 2) % 3 == step:
            t = 2 * math.pi * i / 96
            x, y, q = n / 2 + CR * k * math.sin(t), n / 2 - CR * k * math.cos(t), 1.25 * k
            d.ellipse((x - q, y - q, x + q, y + q), fill=rgb('#fff0c0'))
    a = np.asarray(e, np.float32) / 255
    for rad, q in ((1., .8), (3., .8)):
        a = 1 - (1 - a) * (1 - np.clip(np.asarray(e.filter(ImageFilter.GaussianBlur(rad * k)), np.float32) / 255 * q * np.array([1., .8, .5]), 0, 1))
    m = a.max(-1)
    return Image.fromarray((np.concatenate([np.clip(a / np.maximum(m, 1e-3)[..., None], 0, 1), np.where(m < .02, 0, m)[..., None]], -1) * 255).astype(np.uint8))


@art2d.cached
def sliver_png(seed=1, w=150, h=34, k=6):
    r = random.Random(seed)
    im = Image.new('RGBA', (w * k, h * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i in range(70):
        t = r.random()
        x, y, l = r.gauss(w / 2, w * .17), 1.5 + t * (h - 3), (2.5 + 9 * t) * r.uniform(.5, 1.5)
        c = rgb(r.choice(('#ffd080', '#ffb860', '#fff0c0', '#ff9a90')))
        d.ellipse(((x - l / 2) * k, y * k - (.25 + .45 * t) * k, (x + l / 2) * k, y * k + (.25 + .45 * t) * k), fill=(*c, int(200 * (1 - .4 * t))))
    return im


def wide(K):
    def put(f, x, y, w, h, d, n):
        f = seen(f)
        c = geo.card(f, X(x), Z(y, d), w / 28, h / 26.63, d, name=n + ' noink flat')
        c.data.materials[0] = ss.shown(K, f)
        return c
    put(postcard(), 480, 180, 960, 416, 20., 'postcard')
    K.sprite('wheel', 'spin', CX, CY, [put(star_png(), CX, CY, 124, 124, 8., 'star')], speed=4.)
    for i in range(3):
        K.sprite(f'ring{i}', 'flicker', CX, CY, [put(ring_png(i), CX, CY, 220, 220, 7. - i * .2, f'ring {i}')], pattern='chase', step=i, steps=3, period=1.5)
    for i, (x, w) in enumerate(((452, 150), (508, 150), (652, 90), (190, 70), (800, 130))):
        K.sprite(f'sliver{i}', 'drift', x, WL, [put(sliver_png(i + 1), x, WL + 19, w, 34, 6. - i * .2, f'sliver {i}')], to=[(5, -5, 4, -4, 6)[i], 0], period=(6, 7, 8, 7.4, 9)[i], bob=[.8, 3 + .4 * i, 0])
    K.sprite('rosie_far', 'flicker', 862, 0, [put(spot_png(), 862, 250.6, 15, 15, 5., 'rosie far')], pattern='blink', period=2.6, duty=.45)
    K.sprite('buoy', 'flicker', 300, 0, [put(spot_png('#70ffb0'), 292, 346, 9, 9, 4.8, 'buoy')], pattern='blink', period=4.4, duty=.6)
    for i, (x, y, to) in enumerate(((330, 190, (60, -18)), (640, 150, (-70, 14)))):
        K.sprite(f'far_gull{i}', 'drift', x, y, [put(small_png('gull'), x, y, 7, 4, 4.6 - .1 * i, f'far gull {i}')], to=list(to), period=22 + 5 * i, bob=[2, 3, 8])
    for t in (-50, 50, 130, -130):
        K.glow(CX + 92 * math.sin(math.radians(t)), CY - 92 * math.cos(math.radians(t)), 60, '#ffc068', .10)


def build(K):
    if K.mood == 'wide':
        wide(K)
        return
    city(K)
    alive(K)
    rim(K)
    cabin(K)
    guests(K)
    front(K)
    if K.state == 'top_stop':
        gallery(K)
    K.glow(480, 96, 120, '#ffc478', .14)
    K.glow(420, 200, 70, '#ff8ab0', .08)
    K.add_ambient('dust_motes', 360, 110, w=240, h=120, rate=3)
