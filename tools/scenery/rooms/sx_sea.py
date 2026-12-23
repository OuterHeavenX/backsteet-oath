"""Lamplight Pier, the platform under the sea: seven iron eyelids at the end of the line and one man who keeps them dusted; then they open.

PICTURE  A long wall with seven rounds in it, each wider than two men are tall, and nothing behind the rounds: they are HOLES in this picture. The shutters are seven small
         layers behind it, the sea two layers per hour behind those (kit/seaglass.py paints it). Far in the west one warm box of glass with a whole life in it, folded.
LIGHT    Base `shut`: a hall as dark as a ship at night. A desk lamp in the office, one hand of green light under the bent shutter at x 1000, one lamp over the lever, the shell
         lamps at a quarter; the brass of the rings catches a little of everything, so that all seven can be counted in the first second.
         sun1 to sun7 (states, requires='never', shown one by one by the scene): a window is open. The sleeve of its ring is gold, the pilasters beside it have an edge of light, the
         rails flash, and on the floor lies a disc of green gold with slow ripples, 34 units east of its window, because the sun stands low in the west.
         Mood `open` (sx_day): the evening after, for ever. Seven windows full of blue water, the shell lamps lit, the hall green: it was never black.
STORIES  West to east: a buffer nobody has ever touched, its leather patched; the map of the extension, YOU ARE HERE. AT LAST.; WAY OUT, and that the stairs have been counted; a handrail that shines on
         one side only; nine pairs of rubber boots by size, the last pair a child's (S3: with socks in it); the office: 49 calendars, not one cross crooked, two cups (S1: one is worn, the other
         has a paper napkin in it and says VISITOR), a bed like an envelope, 49 bundles of paper, WEATHER TODAY: NONE., FIRST TRAIN: DELAYED (S2: the D is as thick as a finger); shutter 6 with
         a clean oval at the height of an ear (S4); two squeegees, INSIDE worn to the wood, OUTSIDE still in its paper (S5); under the crack a saucer, licked clean, and FISH with forty ticks
         (S6); NOT YET. on the lever; a life belt, dry since it was painted; 1st DOOR in brass; thirteen bolts at window 2; one of the seven shells is a real one; tickets from No. 2 on (S7); a
         second counter for elbows of twelve years; the bench, RESERVED, brushed, and before it a footstool (S8); a white ribbon across the arch for the first train; a red carpet, 12 FT, ASK
         MR. DAY; PLEASE DO NOT MENTION THE TIME.; a crack in the vault, mended with 41 staples of brass. S9, the street lamp on the bottom of the sea, stands in window 1.
         `open`: ARRIVED, WEATHER TODAY: SEA., no rope and a paper flower, RESERVED. MISS G. CRANE., the second cup washed on the rack (S10), OUTSIDE unwrapped and wet boot prints up the
         stairs, three pairs of boots gone, a plate with a corner of pie, the ribbon in two halves, YES. on the lever, the footstool at window 4, a hat on the rails.
PARTS    Layers back to front: sea_day_a, sea_day_b, sea_gold_a, sea_gold_b (never; mix), shutter1..7 (.9995; rise by -150), base, sun3 sun5 sun6 sun7 sun4 sun1 sun2.
         The booth is a still of its own (`booth`, z 2), because Number 9 stops behind it; so is its second sign, `both_ways` (ah:reply>=2, z 3). `sea_lamp` (lamps>=100) lights the lamp of window 1."""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from district import sea_line
from district.sea_line import HOURS
from kit import art2d
from kit import inside as ins
from kit import seaglass as sg
from kit import street as st
from kit import under as ul
from kit.arch import *
from scn import core, geo
from scn.all import *
from scn.shade import Sh, cached

DISTRICT = 'sea_line'
FINAL = any(q in sys.argv for q in ('--final', '--post', '--redo'))
TAU = 2 * math.pi
WD, TZ = 4.0, -.62                                               # depth of the window wall, height of the track bed (metres)
WW = .6                                                          # depth of the walls in the west and in the east, right behind the platform
Y_V = 24                                                         # here the wall ends and the vault begins
WINS, PIL = sg.WINS, (600, 760, 920, 1080, 1240, 1400, 1560)
ORDER = (3, 5, 6, 7, 4, 1, 2)                                    # the suns, each painted with all before it
NEVER = 'never'
GREEN, GOLD, WHITE, INKC = '#173f38', '#c8a24c', '#f2eee0', '#1c2a30'
BRASS = '#b08a48'

LOOK, META, LIGHTMAP = (HOURS['sx_sea']['shut'][q] for q in ('LOOK', 'META', 'LIGHTMAP'))


def is_open(K): return K.mood == 'open'


def suns(K):
    """the windows whose shutter is up in this picture"""
    if is_open(K):
        return tuple(WINS)
    if K.state and K.state.startswith('sun'):
        return ORDER[:ORDER.index(int(K.state[3:])) + 1]
    return ()


def light(K):
    sea_line.light(K, .80, .60)
    wash(K, 46, '#9ad8d0')


def wash(K, power, c):
    """a little air on the wall and its vault, so that one can count the windows in the first second"""
    for u in range(120, 1920, 240):
        o = geo.light('AREA', (X(u), -1.2, 6.4), power, c, X(230), size_y=1.4)
        o.visible_glossy = False
        geo.aim(o, (X(u), 4., 3.4))


def light_open(K):
    sea_line.light(K, 1.05, .74)
    wash(K, 70, '#8ad0c8')


LAYERS = [sg.layer('sea_day_a'), sg.layer('sea_day_b'), sg.layer('sea_gold_a', requires=NEVER), sg.layer('sea_gold_b', requires=NEVER)] + \
         [dict(name=f'shutter{n}', file=f'../sx_sea/sp_shutter{n}.webp', files=[f'sp_shutter{n}.webp'], parallax=.9995, x=WINS[n] - 76, y=40, density=3, repeat=False) for n in range(1, 8)]
KEEP = sg.KEEP
STATES = {f'sun{n}': dict(region=(WINS[n] - 104, WINS[n] + 134, 22, 322), requires=NEVER, moods=(None,), **(dict(over=f'sun{ORDER[i - 1]}') if i else {})) for i, n in enumerate(ORDER)}
MOODS = dict(open=dict(requires='sx_day', light=light_open, LAYERS=[sg.layer('sea_night_a', '../sx_sea/'), sg.layer('sea_night_b', '../sx_sea/')], **HOURS['sx_sea']['open']))
PREVIEW = ['arthur', 'nico', 'tess', 'pip', 'townb']


# ------------------------------------------------------------------------------------------------------------------ small tools
def box(g, u0, u1, y0, y1, d0, d1, m, **k):
    g.ubox(u0, u1, y0, y1, d0, d1, m, **k)


def pic(path, u, y, w, h, d=WW - .02, name='card sharp', **k):
    """picture w x h units large, its middle at (u, y) on a wall at depth d"""
    return geo.card(path, X(u), Z(y, d), X(w), h / 26.63, y=d, name=name, **k)


def lamp(kind, at, power, c, size=.1, **k):
    o = geo.light(kind, at, power, c, size, **k)
    o.visible_glossy = False
    return o


def enamel(lines, w, h, bg=GREEN, fg=WHITE, font='Federo', rule=GOLD, k=8, sizes=None, chips=0, r=5):
    """the sign of the line: white enamel capitals on bottle green with a thin gold rule; w, h in units"""
    return _enamel(tuple(lines) if not isinstance(lines, str) else (lines,), w, h, bg, fg, font, rule, k, sizes, chips, r)


@ul.drawn
def _enamel(lines, w, h, bg, fg, font, rule, k, sizes, chips, r):
    p = ul.Pen(int(w * k), int(h * k), (0, 0, 0, 0))
    W, H = w * k, h * k
    p.rect(0, 0, W, H, shade(bg, -.16), r + 2)
    p.rect(2, 2, W - 2, H - 3, bg, r)
    if rule:
        p.rect(.7 * k, .7 * k, W - .7 * k, H - .7 * k, None, r, rule, max(2, .26 * k))
    sizes = sizes or (1.,) * len(lines)
    room, y = H - 2.6 * k, 1.3 * k
    for t, s in zip(lines, sizes):
        q = room * s / sum(sizes)
        p.text(t, font, q * .98, W / 2, y + q / 2, fg, W - 3.4 * k)
        y += q
    return p.done()


def words(lines, w, h, bg, fg, font='PermanentMarker', k=8, sizes=None):
    return enamel(lines, w, h, bg, fg, font, None, k, sizes, 0, 1)


@cached
def petrol(c, bands=(), sh=None, w=.19, h=.095, grout='#17363a', vary=.16, mend=.22):
    """glazed tiles in petrol, washed every spring: a slow drift of tone, here and there one that was replaced by the nearest color he had"""
    s = Sh('petrol')
    uv, base = ul._arc(s, sh), lin(c)
    u = s.xyz(uv)
    r, j = s.bricks(uv, w, h, .006, .5, .1)
    col = s.mix(r, [x * (1 - vary) for x in base], [min(1, x * (1 + vary)) for x in base])
    col = s.mix(s.mul(s.gt(r, .965), mend), col, lin('#a8c4a8'))
    col = s.mix(s.mul(s.lt(r, .045), .45), col, lin('#123c4c'))
    for a, b, q in bands:
        m = s.mul(s.gt(u[1], a), s.lt(u[1], b))
        col = s.mix(m, col, s.times(lin(q), s.mix(r, (.85,) * 3, (1.12,) * 3)))
    big = s.noise(uv, .55, 4, .6)
    col = s.mix(s.smooth(big, .30, .75), s.times(col, (.74, .80, .84)), s.times(col, (1.16, 1.12, 1.02)))
    col = s.mix(s.mul(j, .8), col, lin(grout))
    col = s.mix(s.mul(s.inv(s.ao(.7)), .75), col, lin('#081416'))
    return s.pbr(s.hue(col, .10), s.mixf(r, .16, .34), normal=s.bump(s.inv(j), .30, .006), spec=.55)


# ------------------------------------------------------------------------------------------------------------------ the hall
def waves(g, x0, x1, y, d, m, step=20.):
    """a row of curling waves in relief along the frieze"""
    u = x0
    while u < x1 - step * .6:
        c = [(u + step * t, y + 3.4 - 5.2 * math.sin(math.pi * t * .94) ** 1.5 * t ** .4) for t in np.linspace(0, .74, 12)]
        cx, cy = c[-1][0] + .6, c[-1][1] + 2.6
        c += [(cx + 3.2 * (1 - .75 * t) * math.sin(-.3 + 5.4 * t), cy - 3.0 * (1 - .75 * t) * math.cos(-.3 + 5.4 * t)) for t in np.linspace(0, 1, 16)]
        g.tube([(X(a), d, Z(b, d)) for a, b in c], [.045] * 12 + [.045 - .0018 * i for i in range(16)], m, 6)
        u += step


def relief_gull(g, u, y, d, m, s=1., f=1):
    for sd, up in ((-1, 1.), (1, .7)):
        pts = [(u + f * sd * 9 * s * t, y - s * up * (5.2 * math.sin(math.pi * min(1, t * .9 + .02)) - 1.2 * t)) for t in np.linspace(0, 1, 9)]
        g.tube([(X(a), d - .02, Z(b, d)) for a, b in pts], [.07 * s * (1 - .75 * t) for t in np.linspace(0, 1, 9)], m, 6)
    g.ball(X(u), d - .03, Z(y + .4, d), .085 * s, m, 8, rz=.055 * s)


def shell_lamp(K, u, k, real=False, y=133):
    """a scallop of brass that throws its light up the pilaster; k = 1 burns, .25 only glows. real: one of the seven was a real one"""
    d = WD - .36
    g, x, z0 = G('shell lamp'), X(u), Z(y + 7, d)
    c = ('#ffe0c0', '#f0b8a0') if real else ('#e8c078', '#a87c3c')
    n, r = 9, .50
    m = [emit(c[i % 2], 1.2 * k + .1, (1.7 if k > .5 else .55) * (1.15 if real else 1.)) for i in (0, 1)]
    for i in range(n):
        a, b = math.pi * (.10 + .80 * i / n), math.pi * (.10 + .80 * (i + 1) / n)
        rr = r * (1 + (.05 * math.sin(i * 2.3) if real else 0.))
        p = [(x + rr * math.cos(t), d - .14 - .02 * (q % 2), z0 + rr * math.sin(t)) for q, t in enumerate((a, (a + b) / 2, b))]
        g.poly([(x, d - .02, z0), *p], m[i % 2], True)
        g.tube([(x, d - .05, z0), (x + rr * .99 * math.cos((a + b) / 2), d - .165, z0 + rr * .99 * math.sin((a + b) / 2))], .012, flat('#8a5a40' if real else '#6a4a24'), 4)
    g.box(x - .13, x + .13, d - .10, d + .02, z0 - .10, z0 + .03, ul.gold(.05, BRASS))
    g.build()
    lamp('POINT', (x, d - .36, z0 + .62), (170 if k > .5 else 90) * k, '#ffc878', .16)
    K.glow(u, y - 4, 30, '#ffc878', .05 + .13 * k, **({'rim': .3} if k > .5 else {}))


def hall(K):
    op, lit = is_open(K), suns(K)
    x0, x1, zv, zf = X(446), X(1706), Z(Y_V, WD), Z(45, WD)
    tile = petrol('#2f6f6c', ((-9., .12, '#1c4048'), (.12, .18, GOLD), (5.02, 5.08, GOLD)))
    g = G('window wall')
    us = [WINS[n] for n in (7, 6, 5, 4, 3, 2, 1)]
    sg.wall_holes(g, us, x0, X(1580), TZ - .3, zf, WD, tile)
    g.box(X(1580), x1, WD, WD + .3, TZ - .3, zf, tile)
    g.build()
    # frieze: waves and gulls in relief, unlit
    g = G('frieze')
    st_, hi = stone('#2c5a60', .7, .5, blocks=(2.4, 3.)), paint('#5a9088', .6, .15, .35)
    g.box(x0, x1, WD - .06, WD + .3, zf, zv + .05, st_)
    for yy, h, o in ((45.4, .075, .15), (43.0, .035, .10), (25.6, .09, .18)):
        g.box(x0, x1, WD - o, WD, Z(yy, WD), Z(yy, WD) + h, ul.gold(.03, '#9a7c44') if h < .05 else hi)
    waves(g, 450, 1700, 37.4, WD - .07, hi)
    for i, u in enumerate((560, 800, 868, 1120, 1190, 1440, 1520, 1636)):
        relief_gull(g, u, 31 - (i % 3), WD - .07, hi, .8 + .12 * (i % 2), 1 if i % 2 else -1)
    g.build()
    # pilasters with brass foot and capital
    g = G('pilasters')
    pm, br = marble('#24505a', '#4a8a88', 1.1, .16), ul.gold(.04, BRASS)
    for u in PIL + (1697,):
        a, b = X(u - 8.4), X(u + 8.4)
        g.box(a, b, WD - .24, WD, TZ, Z(48, WD), pm)
        g.box(a + .12, b - .12, WD - .27, WD - .24, .35, Z(56, WD), pm)
        g.box(a - .05, b + .05, WD - .32, WD, TZ, TZ + .55, pm)
        for z in (TZ + .55, .22, Z(56, WD), Z(48.6, WD)):
            g.box(a - .04, b + .04, WD - .33, WD, z, z + .07, br)
        g.box(a - .10, b + .10, WD - .40, WD, Z(48, WD), Z(44.5, WD), pm)
    g.build()
    # the windows
    for n, u in WINS.items():
        g = G('window ring')
        on = n in lit
        sg.window(g, u, WD, n, 13 if n == 2 else 12, brass=ul.gold(.10 if not op else .16, '#b8904a') if not on or op else ul.gold(.34, '#d8b45c'),
                  lit=None if not on else sleeve('#5ab8c8' if op else '#f0e08a', op))
        g.build()
        s = G('pane noink flat')
        sg.shine_(s, u, WD, a=.16)
        s.build()
        pic(enamel(str(n), 15, 7.4, '#22363c' if not op else GREEN, '#c8bc98', rule='#8a7444'), u, 189.4, 15, 7.4, WD - .22, 'number sharp flat')
        g = G('ledge')
        g.box(X(u - 17), X(u + 17), WD - .20, WD, Z(194, WD), Z(185, WD), pm)
        g.build()
    # the vault: petrol tiles, ribs, a crack from window 4 to the arch with 41 staples of brass
    sh = ul.Shell(WD, zv, 5.5)
    vt = petrol('#2f7264', (), sh.sh, .30, .15, '#143230')
    for a, b, d in ((446, 1706, WD), (-8, 446, WW), (1706, 1928, WW)):
        s = ul.Shell(d, Z(Y_V, d), 5.5)
        g = G('vault')
        s.skin(g, X(a), X(b), vt)
        for u in (PIL + (1697,) if d == WD else (119, 263, 442) if a < 0 else (1704.5,)):
            s.rib(g, X(u), .56, .16, pm, y1=25.)
        g.build()
    g, r = G('crack noink flat'), random.Random(9)
    pts = [(1000 + 12 * i, 11 + 5 * math.sin(i * .37) + r.uniform(-2.6, 2.6)) for i in range(59)]
    on = lambda u, y, o: (X(u), *sh.at(y, o))
    for (a, b), (c, e) in zip(pts, pts[1:]):
        g.tube([on(a, b, .012), on((a + c) / 2, (b + e) / 2 + r.uniform(-1, 1), .012), on(c, e, .012)], .026, flat('#0c1a1c', .95), 4)
    g.build()
    g = G('staples')
    for i in range(41):
        q = i * 57.4 / 40
        j = int(q)
        (a, b), (c, e) = pts[j], pts[min(58, j + 1)]
        u, y = a + (c - a) * (q - j), b + (e - b) * (q - j)
        g.tube([on(u - .8, y - 3.0, .0), on(u - .8, y - 3.0, .05), on(u + .8, y + 3.0, .05), on(u + .8, y + 3.0, .0)], .030, ul.gold(.12, '#c89c50'), 5)
    g.build()


@cached
def sleeve(c, op):
    """the inside of a ring when the sea shines through it: brightest where the sun falls on it, below"""
    s = Sh('sleeve')
    z = s.xyz(s.pos())[2]
    n = s.noise(s.pos(), 2.4, 3, .6)
    k = s.mul(s.smooth(z, 5.2, .1, .35 if op else .5, 1.0 if op else 1.7), s.add(.75, s.mul(n, .5)))
    e = s.n('ShaderNodeEmission', {'Color': lin(c)})
    s.set(e.inputs[1], k)
    s.t.links.new(e.outputs[0], s.out.inputs[0])
    s.m.cycles.emission_sampling = 'NONE'
    return s.m


@ul.drawn
def ripples(op, v=3):
    """what the sea lets through one window: a round of light, ring and bolts at its edge, slow lines of brightness in it"""
    n = 512
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / (n - 1) * 2 - 1
    r = np.hypot(xx, yy)
    a = 1 / (1 + np.exp(np.clip((r - .955) * 80, -30, 30)))
    t = np.arctan2(yy, xx)
    q = sg.net(n, n, 86, 120, 5 if op else 2, 7.)
    k = (.50 + .62 * q) * a * (1 - .22 * r ** 2)
    c0, c1 = (np.array([.50, .86, .92]), np.array([1., .80, .50])) if op else (np.array([.80, 1., .50]), np.array([1., .80, .40]))
    w = np.clip((yy + .9) / 1.8 if not op else r ** 5, 0, 1)[..., None]
    im = (c0 * (1 - w) + c1 * w) * k[..., None]
    return Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8), 'RGB')


@cached
def gobo(path):
    """a slide before a lamp: light passes where the picture is bright, in its color"""
    s = Sh('gobo')
    im = s.n('ShaderNodeTexImage', interpolation='Cubic', extension='CLIP')
    im.image = geo_image(path)
    s.t.links.new(s.n('ShaderNodeUVMap').outputs[0], im.inputs[0])
    t = s.n('ShaderNodeBsdfTransparent')
    s.t.links.new(im.outputs[0], t.inputs[0])
    s.t.links.new(t.outputs[0], s.out.inputs[0])
    return s.m


def geo_image(path):
    from scn.shade import image
    return image(path)


def sun_in(K, n):
    """the sea shines in at window n"""
    op, u = is_open(K), WINS[n]
    k = .34 if op else 1.
    T, h = Vector((X(u + 34), D(268), 0)), 4.2                                               # middle of the disc on the floor
    way = Vector((.20, -.42, -1.))
    at = T - way * h
    e = X(156) / 2 / .965                                                                    # (no wider: the beams of the neighbors pass close by)
    f = ripples(op)
    c = geo.card(f, 0, 0, 2 * e, 2 * e, name='slide solid noink')
    c.data.materials[0] = gobo(f)
    c.location, c.rotation_euler = at + way * 1.7, (math.radians(-90), 0, 0)
    fr, m = G('slide frame noink'), flat('#000000')                                          # nothing passes beside the slide
    q = at + way * 1.7
    for a, b, y0, y1 in ((-e, e, e - .02, e + 1.4), (-e, e, -e - 1.4, -e + .02)):
        fr.quadz(q.x + a, q.x + b, q.y + y0, q.y + y1, q.z - .01, m)
    fr = fr.build()
    for o in (c, fr):
        for q in ('visible_camera', 'visible_diffuse', 'visible_glossy', 'visible_transmission'):
            setattr(o, q, False)
    o = lamp('AREA', tuple(at), 1900 * k * .785, '#ffffff', 1.95 * e, size_y=1.95 * e)
    o.data.shape = 'ELLIPSE'                                                                 # a square one shines past the slide with its corners
    geo.aim(o, tuple(T))
    o.data.spread = math.radians(2.4)
    # light that fills the sleeve, the track and the near edge of the platform
    o = lamp('AREA', (X(u), WD + .30, Z(112, WD)), 150 * k, '#7fd8e0' if op else '#d8f0a0', 3.4, size_y=3.4)
    geo.aim(o, (X(u + 26), D(236), 0))
    o.data.spread = math.radians(76)
    # and what the wall gives back: its tiles are green after all
    o = lamp('AREA', (X(u), WD - 2.4, Z(120, WD) + .4), 34 * k, '#a8e0d0' if op else '#d8e8a0', 3.2, size_y=3.)
    o.rotation_euler = (math.radians(90), 0, 0)
    o.data.spread = math.radians(90)
    g = G('edge of light noink flat')
    m = emit('#ffe08a' if not op else '#6ac8d8', 1., .95 if not op else .5)
    for sd in (-1, 1):
        a = X(u + sd * 80 - sd * 8.4)
        for ya, yb in ((52, 84), (148, 186)):
            g.box(*sorted((a, a + sd * .05)), WD - .262, WD - .245, Z(yb, WD), Z(ya, WD), m)
    for d in (.95, 2.37):                                                                     # the rails flash
        g.box(X(u - 34), X(u + 78), d - .018, d + .018, TZ + .204, TZ + .212, m)
    g.build()
    K.glow(u, 118, 92, '#58b8c8' if op else '#d8f0a0', .10 if op else .20, name=f'sun{n}')
    K.puddle(u - 44, 236, 156, 64, .20 if op else .16)


# ------------------------------------------------------------------------------------------------------------------ platform and track
def ground(K):
    op = is_open(K)
    fl = ul.slabfloor('#5c6c70' if not op else '#66767a', 80 / 28., 3.4, wet=.30, age=.7, joint='#3a4a4e')
    ul.platform(K, line='#e0b040', floor=fl, coping='#7c8a8a', d=1.66, back=WD + .2, junk=0., third=False, wet=.2)
    r = random.Random(12)
    q = G('small things noink flat')                                                          # what forty-nine years of sweeping have missed: almost nothing
    for _ in range(26):
        x, y = X(r.uniform(300, 1900)), D(r.uniform(232, 350))
        q.rbox(x, y, .003, r.uniform(.03, .07), r.uniform(.05, .12), .004, r.uniform(0, 3), flat(r.choice(('#8a9a98', '#48585c', '#a89a70')), .9))
    q.build()
    x = lambda u: X(u)
    # 1st DOOR: brass letters in the platform's edge, polished every week
    geo.floor_card(lettering('1st DOOR', '#ffd888' if op else '#e0b45c', 40, 8), x(1240), D(224.5), X(40), 8 / 8.652, z=.006, glow=.42, name='brass floor sharp noink flat')
    # four pairs of soles: here you stand when the first train comes
    for i in range(4):
        geo.floor_card(soles(i), x(1286 + i * 25), D(240 + (i % 2) * 3), X(12), 9 / 8.652, z=.006, fade=.25, glow=.10, name='soles floor noink flat')
    geo.floor_card(chalk(), x(1006), D(231), X(74), 12 / 8.652, z=.005, fade=.12, glow=.22, name='chalk floor sharp noink flat')


@ul.drawn
def lettering(t, c, w, h, font='Limelight', k=10):
    p = ul.Pen(int(w * k), int(h * k), (0, 0, 0, 0))
    p.text(t, font, h * k * .95, w * k / 2, h * k / 2, c, w * k * .98)
    return p.done()


@ul.drawn
def soles(i):
    p = ul.Pen(180, 200, (0, 0, 0, 0))
    c = '#e8e2c8'
    for sd in (-1, 1):
        a = 90 + sd * 42
        p.ell(a, 62, 27, 50, c)
        p.ell(a - sd * 3, 158, 20, 27, c)
    return p.done()


@ul.drawn
def chalk():
    p, r = ul.Pen(74 * 9, 12 * 14, (0, 0, 0, 0)), random.Random(4)
    p.text('FISH', 'PermanentMarker', 100, 92, 84, '#eef0e4', 160)
    x = 196.
    for i in range(40):                                                                       # forty small ticks, each at the same height
        if i % 5 == 4:
            p.line([(x - 40, 106), (x + 2, 62)], '#eef0e4', 6)
        else:
            p.line([(x, 60), (x + r.uniform(-2, 2), 108)], '#eef0e4', 6)
        x += 11.4
    return p.done()


# ------------------------------------------------------------------------------------------------------------------ west: buffer, map, stairs
@ul.drawn
def line_map(v=2):
    """the extension on one enamel board: six stations and where you are"""
    k = 9
    p = ul.Pen(58 * k, 44 * k, (0, 0, 0, 0))
    W, H = 58 * k, 44 * k
    p.rect(0, 0, W, H, shade(GREEN, -.2), 8)
    p.rect(3, 3, W - 3, H - 3, '#efe6cc', 7)
    p.rect(3, 3, W - 3, 78, GREEN, 7)
    p.text('SEA EXTENSION', 'Federo', 56, W / 2, 42, WHITE, W - 40)
    p.line([(40, 120), (40, 330)], '#2f5fb0', 13)
    for i, t in enumerate(('KITCHEN LANDING', 'THE BORE', 'SALT STREET', 'CANAL', 'KETTLE STREET', 'LAMPLIGHT PIER')):
        y, last = 118 + i * 42, i == 5
        p.ell(40, y, 14 if not last else 20, None, '#efe6cc', '#2f5fb0' if not last else '#c83a30', 6)
        p.text(t, 'Federo', 36, 74, y, INKC if not last else '#b02c28', 330, 'l')
    p.text('YOU ARE HERE. AT LAST.', 'PermanentMarker', 27, W - 18, H - 22, '#b02c28', 380, 'r')
    return p.done()


def boots(K):
    """nine pairs in a row by size; in the smallest a pair of socks. After Opening Day three pairs are on somebody's feet"""
    r = random.Random(3)
    cols = ('#2c3634', '#34463a', '#c8a23a', '#2f4a5c', '#5a3a30', '#3a4a3a', '#c89a3c', '#3a5a6a', '#c8403a')
    g = G('boots')
    for i in range(9):
        if is_open(K) and i in (1, 4, 8):
            continue
        s, u, c = 1.06 - .062 * i, 226 + i * 6.3, paint(cols[i], .35, .1, .4)
        for j in (0, 1):
            x, d = X(u + j * 2.7 * s), -.04 - .03 * j
            g.lathe([(.062 * s, .03), (.060 * s, .16 * s), (.072 * s, .40 * s), (.078 * s, .41 * s), (.066 * s, .405 * s)], x, d, 0, c, 10)
            g.ball(x + .012, d - .10 * s, .055 * s, .066 * s, c, 8, rz=.055 * s, ry=.13 * s)
            g.box(x - .066 * s, x + .072 * s, d - .22 * s, d + .07 * s, 0, .022, flat('#1c2022'))
            if i == 8:
                g.ball(x, d, .43 * s, .062 * s, cloth('#f0e8d4', '#d84a40', .03), 8)
    g.build()


def west(K):
    op = is_open(K)
    zv, d = Z(Y_V, WW), WW
    xm, hm, xs, hsx = X(48), X(39), X(200), X(46)
    zt = Z(99, d)
    tile = petrol('#356e6e', ((-9., .72, '#1f4850'), (.72, .79, GOLD), (4.62, 4.70, GOLD)))
    g = G('west wall')
    ul.arches(g, X(-8), X(283), 0, zv, [(xm, hm, 0, zt - hm, hm), (xs, hsx, 0, zt - 1.1, 1.1)], d, d + .4, tile)
    g.box(X(283), X(446), d, d + .4, Z(91, d), zv, tile)
    br, pm = ul.gold(.06, BRASS), marble('#24505a', '#4a8a88', 1.1, .16)
    g.box(X(-8), X(446), d - .09, d, Z(45, d), Z(41, d), pm)
    g.box(X(-8), X(446), d - .12, d, Z(26, d), zv + .02, pm)
    waves(g, 2, 440, 36.6, d - .03, paint('#5a9088', .6, .15, .35))
    g.box(X(434), X(450), d - .07, d, Z(78, d), zv, pm)
    g.box(X(433), X(451), d - .12, d, Z(48, d), Z(41, d), pm)
    for u in (4, 119, 263):                                                                   # flat strips between the openings
        g.box(X(u - 5), X(u + 5), d - .07, d, 0, Z(45, d), pm)
        g.box(X(u - 6), X(u + 6), d - .10, d, 0, .5, pm)
        g.box(X(u - 6), X(u + 6), d - .10, d, .5, .56, br)
    ul.voussoirs(g, xm, zt - hm, hm, hm, .30, d - .10, d + .02, stone('#5a7674', .6, .6), foot=0.)
    ul.voussoirs(g, xs, zt - 1.1, hsx, 1.1, .26, d - .10, d + .02, stone('#6a8682', .6, .6), foot=0.)
    g.quad(X(-8), X(446), -5., zv, 9., flat('#05080a', .95, 0.))
    g.build()
    ul.bore(K, 48, 206, hw=hm - .02, hs=2.35, rise=1.42, d=d + .4, dx=-4, dy=46, s=.24, kind='iron', lamp='#ffb060' if op else None, power=90, deep=5.)
    # ---- the buffer nobody has ever touched. After Opening Day the line goes on, and it is gone
    if not op:
        g, w = G('buffer'), wood('#7a5a3c', .5, .6, .7)
        z = lambda y: Z(y, .2)
        for u in (30, 66):
            g.box(X(u) - .11, X(u) + .11, .12, .34, 0, z(158), steel())
            g.rod((X(u), .3, z(166)), (X(u + (6 if u < 48 else -6)), 1.5, .1), .07, steel(), 8)
        g.box(X(20), X(76), .02, .22, z(184), z(166), w)
        for i in range(6):
            a = X(20) + i * X(56) / 6
            g.box(a + .01, a + X(56) / 6 - .01, .0, .02, z(183), z(167), paint(('#c03a30', '#efe6d2')[i % 2], .45, .2, .5))
        for u in (34, 62):
            g.lathe([(.27, .0), (.27, -.10), (.21, -.26), (.10, -.30), (0, -.30)], X(u), -.02, z(175), paint('#7a4a30', .8, .5, .5), 18, 'y')
            g.lathe([(.275, -.04), (.285, -.06), (.275, -.08)], X(u), -.02, z(175), br, 18, 'y')
        g.quad(X(36), X(40), z(175), z(170.6), -.335, cloth('#4a6a8a', '#c8b070', .02))        # a patch
        for a, b in ((-.02, -.02), (.12, .02), (-.02, .14), (.12, .14)):
            g.box(X(36) + a, X(36) + a + .012, -.345, -.336, z(175) + b, z(175) + b + .03, flat('#f0e8d0'))
        g.box(X(48) - .05, X(48) + .05, .06, .16, z(166), z(156), iron())
        g.lathe([(.12, .0), (.15, .02), (.15, .28), (.10, .34), (0, .38)], X(48), .1, z(156), paint('#8a2c28', .4, .3, .5), 16)
        g.lathe([(.11, -.052), (.08, -.10), (0, -.12)], X(48), 0, z(151.6), emit('#ff3a28', 4, 2.0), 16, 'y')
        g.build()
        lamp('POINT', (X(48), -.35, z(151)), 16, '#ff4030', .08)
        K.glow(48, 151, 26, '#ff4030', .16)
    else:
        lamp('POINT', (X(48), WW + .9, 2.6), 60, '#ffc070', .2)
    # ---- the map of the line, and the cold tube beside it (the only lamp here that Arthur calls modern)
    pic(line_map(), 119, 144, 56, 42.5, d - .10, 'map solid sharp')
    ul.tube(K, 'tube1', 119, 84, w=1.3, d=.30, power=110 if not op else 150, color='#d2f0e4', top=64, glow=.09)
    # ---- the stairs to Seagate Steps
    g, T, E = G('stairs'), stone('#4a5e64', .6, .7, speck=.3), stone('#9ab0ae', .5, .4)
    ri, ru, d0, n = .17, .285, d + .14, 11
    worn = stone('#5e747a', .45, .5, speck=.3)
    for i in range(n):
        g.box(xs - hsx - .1, xs + hsx + .1, d0 + i * ru, d0 + (i + 1) * ru + .02, 0, (i + 1) * ri, T)
        w = .46 - .05 * math.sin(i * 1.7)                                                     # one man's way up, a little to the right
        g.box(xs + .55 - w, xs + .55 + w, d0 + i * ru - .018, d0 + (i + 1) * ru, (i + 1) * ri - .05, (i + 1) * ri + .010, worn)
        g.box(xs - hsx - .1, xs + hsx + .1, d0 + i * ru - .014, d0 + i * ru + .05, (i + 1) * ri - .014, (i + 1) * ri + .006, E)
    zl, dl = n * ri, d0 + n * ru
    g.box(xs - hsx - .1, xs + hsx + .1, dl, dl + 1.4, 0, zl, T)
    g.box(xs - 4, xs + 4, dl + 1.4, dl + 1.5, zl - 1, zl + 5, petrol('#4a8480'))
    for k in (-1, 1):                                                                         # he goes up on the right and comes down on the same side
        q, m = xs + k * (hsx - .16), ul.gold(.42, '#f0c468') if k > 0 else metal('#5a5444', .6, .3, .7)
        a, b = (d0 - .05, 0.), (dl + .1, zl)
        for t in (0., .25, .5, .75, 1.):
            g.rod((q, a[0] + (b[0] - a[0]) * t, b[1] * t), (q, a[0] + (b[0] - a[0]) * t, b[1] * t + .88), .022, iron(), 6)
        g.tube([(q, a[0] - .24, .74), (q, a[0] - .05, .88), (q, b[0], zl + .88), (q, b[0] + .3, zl + .88)], .034, m, 9)
    q = xs - hsx + .42                                                                        # the broom, and the bucket that goes with it
    g.rod((q, d0 + .5, .40), (q + .20, d0 + 1.05, 1.95), .020, wood('#b8844c', .4, .5, .4), 7)
    g.slab([(q - .20, .34), (q + .16, .34), (q + .10, .56), (q - .12, .56)], d0 + .42, d0 + .54, wood('#d8b060', .5, .8, .5, along='z'))
    g.lathe([(.12, 0), (.16, .26), (.15, .26), (.11, .02), (0, .02)], xs - .62, d0 + 1.0, 4 * ri, galv(), 18)
    g.tube([(xs - .62 + .155 * math.cos(a), d0 + 1.0, 4 * ri + .25 + .14 * math.sin(a)) for a in np.linspace(0, math.pi, 9)], .008, iron(), 5)
    g.box(xs - hsx - .1, xs + hsx + .1, dl + 1.36, dl + 1.42, zl, zl + .10, pm)
    g.build()
    pic(enamel(('SEAGATE STEPS',), 52, 11, '#28406a'), 196, SY(zl + .30, dl + 1.36), 50, 10, dl + 1.36, 'steps solid sharp', glow=.35)
    o = lamp('AREA', (xs + 1.3, dl + .7, zl + 2.0), 150 if not op else 230, '#ffd8a0' if op else '#d4e6f4', 1.4, size_y=1.2)
    geo.aim(o, (xs - .3, dl + .6, zl))
    o = lamp('AREA', (xs + .4, dl + .2, zl + 2.7), 170 if not op else 280, '#ffd8a0' if op else '#cfe2f4', 1.6, size_y=.5)
    geo.aim(o, (xs + .1, -1.6, 0))
    o.data.spread = math.radians(60)
    K.add_life('shaft', x=200, y=128, w=52, h=86, angle=7, color='#ffe0b0' if op else '#cfe4ff', energy=.10)
    K.add_ambient('dust_motes', 200, 170, w=70, h=60, rate=2)
    pic(enamel(('WAY OUT',), 62, 13), 200, 84, 62, 13, d - .11, 'way out solid sharp')
    pic(enamel(('WAY OUT.', 'THE STAIRS ARE', 'THE RIGHT LENGTH.', 'WE COUNTED.'), 34, 27, sizes=(1.5, 1, 1, 1)), 264, 138, 34, 27, d - .12, 'counted solid sharp')
    boots(K)
    if op:                                                                                    # OUTSIDE has been used: wet prints lead up the stairs
        for i in range(7):
            geo.floor_card(soles(0), X(206 + 5 * (i % 2)), D(256 - i * 6), .16, .34, z=.005, tint='#22343c', rough=.05, name='prints floor noink flat')


# ------------------------------------------------------------------------------------------------------------------ the office
@ul.drawn
def calendars(v=2):
    """forty-nine years, seven by seven, every day crossed off, not one cross crooked"""
    k, w, h = 14, 58, 46
    p, r = ul.Pen(w * k, h * k, (0, 0, 0, 0)), random.Random(2)
    cw, ch = w * k / 7, h * k / 7
    pap = ('#efe6cc', '#e8dcc0', '#f2ead4', '#e4d8b8')
    for j in range(7):
        for i in range(7):
            x, y = i * cw + 5, j * ch + 5
            a, b = x + cw - 10, y + ch - 10
            c = art2d_mix('#d8c088', pap[(i * 3 + j) % 4], min(1, (j * 7 + i) / 34.))
            p.rect(x + 3, y + 4, a + 3, b + 4, '#1a1410')
            p.rect(x, y, a, b, c)
            p.rect(x, y, a, y + 20, ('#a83a30', '#2f5fb0', '#2f6a58', '#8a5a2c')[(i + j * 2) % 4])
            p.text(str(1939 + j * 7 + i), 'BebasNeue', 19, (x + a) / 2, y + 10, '#fbf4e0')
            for n in range(20):
                q, s = x + 9 + (n % 5) * (cw - 20) / 5 + 6, y + 30 + (n // 5) * 13
                p.line([(q - 4, s - 4), (q + 4, s + 4)], '#8a2a24', 2)
                p.line([(q - 4, s + 4), (q + 4, s - 4)], '#8a2a24', 2)
    return p.done()


def art2d_mix(a, b, t):
    return hexmix(a, b, t)


@ul.drawn
def board(op, v=2):
    """FIRST TRAIN: the D has been painted again every spring and stands out as thick as a finger"""
    k, w, h = 10, 160, 15
    p = ul.Pen(w * k, h * k, (0, 0, 0, 0))
    p.rect(0, 0, w * k, h * k, '#6a4a2c', 10)
    p.rect(10, 10, w * k - 10, h * k - 10, '#12211f', 6)
    p.rect(20, 20, w * k - 20, h * k - 20, None, 4, GOLD, 3)
    p.text('FIRST TRAIN:', 'Federo', 88, 44, h * k / 2 + 2, WHITE, 760, 'l')
    if op:
        p.text('ARRIVED', 'Federo', 96, 1530, h * k / 2 + 2, '#ffd23c', 620, 'r')
    else:
        x = 900
        p.text('DELAYED', 'Federo', 92, x, h * k / 2 + 2, '#cfc6a8', None, 'l')
        for a, b in ((-3, -3), (3, 2), (-4, 2), (3, -3), (0, 4), (5, 0), (0, 0)):
            p.text('D', 'Federo', 97, x - 1 + a, h * k / 2 + 2 + b, '#fffbe8', None, 'l')
    return p.done()


def office(K):
    op, d = is_open(K), WW
    B, F, u0, u1 = 2.9, .12, 283, 446                                                         # back wall, front of the glass
    z = lambda y, q=B: Z(y, q)
    oak, dk, br = wood('#7a4a2c', .4, .4, .4), wood('#4a2c1e', .5, .4, .5), ul.gold(.10, '#d8a850')
    g = G('office room')
    wall = ins.paper('#8a5a34', '#9c6a40', 'stripe', .30, .3)
    g.box(X(u0), X(u1), B, B + .1, 0, z(74), wall)
    g.box(X(u0), X(u1), B - .03, B, 0, .92, wood('#6a4028', .4, .5, .4, along='z'))
    g.box(X(u0), X(u1), B - .06, B, .92, .98, oak)
    g.box(X(u0), X(u1), F, B, -.02, .0, wood('#7a5030', .4, .35, .4, along='x'))
    g.box(X(u0), X(u1), F + .4, B, Z(91, .4), Z(91, .4) + .05, dk)
    for u in (u0, u1):
        g.box(X(u) - .03, X(u) + .03, F, B, 0, Z(91, .4), dk)
    g.build()
    geo.floor_card(ins_rug(), X(364), D(203), X(96), 1.5, z=.012, name='rug floor flat')
    pic(calendars(), 321, 129, 60, 47, B - .03, 'calendars solid sharp', glow=.12)
    # ---- desk: ink, a ruler, a ledger; the second drawer a finger open, in it an envelope and signal wire
    q = 1.35
    g = G('desk')
    a, b, zt, f = X(293), X(348), .78, q - .34
    g.box(a, b, f, q + .4, zt - .05, zt, oak)
    for s in (0, 1):
        x0 = a + .05 if not s else b - .60
        g.box(x0, x0 + .55, f + .05, q + .35, 0, zt - .05, dk)
        for j in range(3):
            out = .09 if (s == 1 and j == 1) else 0.
            zz = .10 + j * .21
            g.box(x0 + .03, x0 + .52, f + .03 - out, f + .05, zz, zz + .18, oak)
            g.ball(x0 + .275, f + .015 - out, zz + .09, .022, br, 8)
            if out:
                g.box(x0 + .10, x0 + .38, f - .03, f + .01, zz + .17, zz + .235, flat('#f4ecd4'))
                for w in range(4):
                    g.tube([(x0 + .42 + .03 * math.sin(t + w), f - .02, zz + .18 + .03 * math.cos(t)) for t in np.linspace(0, 5, 9)], .007, copper(), 4)
    g.box(a + .25, a + .85, q - .20, q + .15, zt, zt + .05, flat('#2f5f50', .7))                # ledger
    g.box(a + .27, a + .83, q - .18, q + .13, zt + .05, zt + .062, flat('#f4ecd4'))
    g.box(a + .20, a + 1.0, q - .28, q - .235, zt, zt + .012, flat('#e0b45c'))
    g.lathe([(.05, 0), (.05, .07), (.02, .09), (.02, .11)], a + 1.02, q - .10, zt, flat('#1c2a5a', .2), 10)
    g.rod((a + 1.02, q - .10, zt + .09), (a + 1.09, q - .10, zt + .27), .006, flat('#e8e0d0'), 5)
    g.build()
    ins.desk_lamp(K, 330, at=(X(330), q + .10, zt), style='banker', power=46)
    lamp('POINT', (X(330), q - .25, 1.45), 60, '#ffc070', .25)
    o = lamp('AREA', (X(364), 1.3, Z(93, 1.3)), 130 if not op else 150, '#ffc478', 4., size_y=1.2)
    o = lamp('AREA', (X(352), 1.6, 2.6), 520, '#ffbc6c', 1.0, size_y=.3)                      # and out through the panes onto the platform
    geo.aim(o, (X(372), -3.2, 0))
    o.data.spread = math.radians(100)
    K.glow(330, 160, 46, '#ffc070', .20, rim=.5)
    K.glow(364, 150, 96, '#ffb868', .13)
    # ---- two cups on hooks, a mirror, a comb, a clothes brush and how a tie is tied, flags, weather
    g = G('cups')
    g.box(X(355), X(379), B - .05, B, z(113.6), z(111.6), oak)
    for i, u in enumerate((361, 372)):
        if i and op:
            continue                                                                          # the second one stands washed on the rack
        c = ('#d8d0b8', '#f6f2e6')[i]
        g.tube([(X(u), B - .05, z(113)), (X(u), B - .13, z(114)), (X(u), B - .13, z(115.6))], .010, br, 5)
        zc = z(125)
        g.lathe([(.085, 0), (.125, .05), (.135, .20), (.125, .20), (.11, .05), (0, .03)], X(u), B - .17, zc, paint(c, .25, .5 if not i else 0., .4 if not i else .05, under='#8a7a5a'), 16)
        g.tube([(X(u) + .13 + .06 * math.sin(t), B - .17, zc + .11 + .06 * math.cos(t)) for t in np.linspace(0, math.pi, 8)], .014, flat(c, .3), 5)
        g.lathe([(.129, .13), (.134, .155)], X(u), B - .17, zc, flat('#2f5fb0' if not i else '#c8403a', .3), 16)
        if i:
            for t in range(6):
                g.poly([(X(u) + .11 * math.cos(t), B - .20, zc + .17), (X(u) + .11 * math.cos(t + 1), B - .17, zc + .17), (X(u) + .09 * math.cos(t + .5) + .02, B - .20, zc + .31)], flat('#ffffff', .9))
            g.wire((X(u) - .13, B - .19, zc + .1), (X(u) - .05, B - .24, zc - .16), .0, .005, flat('#e8e0d0'), 4)
    g.box(X(384), X(404), B - .05, B, z(146), z(108), oak)
    g.box(X(386), X(402), B - .056, B - .048, z(144), z(110), metal('#b8d0d4', .06, 0., .05))
    g.box(X(384), X(404), B - .16, B, z(148), z(146.4), oak)
    g.box(X(386), X(393), B - .14, B - .10, z(146.2), z(144.4), flat('#5a3420'))
    g.box(X(395), X(402), B - .14, B - .08, z(146.2), z(143.6), wood('#a87040'))
    for k in range(9):
        g.box(X(387 + k * .7), X(387.3 + k * .7), B - .14, B - .12, z(144.4), z(142.8), flat('#5a3420'))
    g.build()
    if not op:
        pic(words('VISITOR', 13, 5.4, '#f8f2de', '#7a2a24', 'Federo'), 373.5, 130.4, 13, 5.4, B - .30, 'visitor card sharp', rot=.05)
    pic(tie_art(), 411, 124, 11, 15, B - .02, 'tie card sharp')
    g = G('flags')
    for i, c in enumerate(('#c83a30', '#3a8a50', '#3a8a50')):
        x, a = X(418 + i * 7), (-.10, .02, .12)[i]
        g.rod((x, B - .08, z(140)), (x + a, B - .08, z(113)), .016, oak, 6)
        if i < 2:
            g.sheet(lambda u, v, x=x, a=a: (x + a * (.45 + .55 * v) + .24 * u, B - .10 - .03 * math.sin(6 * u + v), z(140) + (z(113) - z(140)) * (.50 + .48 * v) - .03 * u), 6, 3, cloth(c))
        else:
            g.rod((x + a * .4, B - .09, z(130)), (x + a, B - .09, z(113.6)), .05, cloth(c), 8)
            g.box(x + a * .7 - .06, x + a * .7 + .06, B - .15, B - .06, z(122), z(120.6), flat('#c83a30'))
    # ---- gas ring and kettle, always just before the boil
    zs = z(176, 2.4)
    g.box(X(409), X(436), 2.1, B, zs - .06, zs, metal('#8a9088', .4, .3, .5))
    for u in (411, 434):
        g.box(X(u) - .02, X(u) + .02, 2.12, 2.2, 0, zs, iron())
    g.box(X(411), X(434), 2.14, 2.2, .3, .34, iron())
    g.lathe([(.12, .0), (.12, .05), (.16, .06)], X(422), 2.45, zs, iron(), 14)
    g.lathe([(.12, .06), (.10, .10), (0, .10)], X(422), 2.45, zs, emit('#4a9aff', 3, 1.6), 14)
    g.lathe([(.14, .10), (.19, .14), (.20, .24), (.13, .36), (.05, .39), (.03, .43), (0, .44)], X(422), 2.45, zs, copper(), 18)
    g.tube([(X(422) - .17, 2.45, zs + .20), (X(422) - .28, 2.45, zs + .30), (X(422) - .31, 2.45, zs + .37)], [.045, .03, .022], copper(), 8)
    g.tube([(X(422) + .16 * math.cos(t), 2.45, zs + .36 + .17 * math.sin(t)) for t in np.linspace(.1, math.pi - .1, 10)], .016, iron(), 6)
    if op:                                                                                    # S10: the visitor's cup, washed, on the rack
        for k in range(4):
            g.rod((X(429 + k * 1.6), 2.2, zs), (X(429 + k * 1.6), 2.2, zs + .15), .007, br, 5)
        g.lathe([(.125, .0), (.135, .02), (.125, .17), (.08, .20), (0, .20)], X(431.6), 2.3, zs + .04, paint('#f6f2e6', .2, 0., .02), 16)
    g.build()
    K.add_ambient('steam', X_(413), 158, w=4, h=4, rate=3)
    pic(words(('WEATHER TODAY:', 'SEA.' if op else 'NONE.'), 36, 11, '#1c2a26', '#f0ead4', 'PermanentMarker', sizes=(1, 1.25)), 306, 161, 36, 11, B - .09, 'weather sharp')
    # ---- the bed: made like an envelope; under it, tied up, forty-nine bundles of paper
    q0, q1 = 1.1, 2.1
    g = G('bed')
    x0, x1, zb = X(353), X(407), .46
    for x in (x0 + .04, x1 - .04):
        for y in (q0 + .04, q1 - .04):
            g.box(x - .022, x + .022, y - .022, y + .022, 0, zb + (.20 if x < x0 + 1 else .10), iron())
    g.box(x0, x1, q0, q1, zb - .04, zb + .10, cloth('#e8e2d0', '#b8c4c8', .08))
    bl = cloth('#36566e')
    g.box(x0 + .42, x1 - .01, q0 - .012, q1, zb - .02, zb + .118, bl)
    g.box(x0 + .42, x0 + .60, q0 - .016, q1, zb - .02, zb + .126, cloth('#f4f0e2'))
    g.poly([(x0 + .60, q0 - .018, zb + .115), (x0 + 1.0, q0 - .018, zb - .02), (x1 - .02, q0 - .018, zb - .02), (x1 - .02, q0 - .018, zb + .115)], cloth('#2c4a62'))
    g.box(x0 + .06, x0 + .40, q0 + .12, q1 - .12, zb + .10, zb + .20, cloth('#fbf8ee'))
    r = random.Random(49)
    for i in range(49):                                                                       # forty-nine
        x, zz, y = x0 + .12 + (i % 17) * .104, .005 + (i // 17) * .115, q0 + .10 + r.uniform(0, .05)
        c = r.choice(('#d8c49a', '#c8b080', '#e4d4b0', '#b89c6c'))
        g.box(x, x + .096, y, y + .5, zz, zz + .108, flat(c, .9))
        g.box(x + .04, x + .053, y - .004, y + .5, zz, zz + .110, flat('#8a3a2c'))
    g.build()
    # ---- the box itself: oak, a pane every 40 units, brass sills
    g = G('office front')
    top = Z(93, F)
    for u in (u0 + 1, 326, 366, 406, u1 - 1):
        g.box(X(u) - .05, X(u) + .05, F - .05, F + .06, 0, top, oak)
        g.box(X(u) - .075, X(u) + .075, F - .08, F + .06, 0, .20, dk)
    g.box(X(u0), X(u1), F - .05, F + .06, 0, .18, dk)
    for y, h in ((131, .0), (107, .045)):
        if h:
            g.box(X(u0), X(u1), F - .03, F + .03, Z(y, F), Z(y, F) + h, oak)
    g.box(X(u0) - .10, X(u1) + .10, F - .22, WW, top, top + .16, oak)
    g.box(X(u0) - .16, X(u1) + .16, F - .30, WW, top + .16, top + .23, dk)
    for i in range(24):
        a = X(u0 + 3 + i * 6.8)
        g.box(a, a + .12, F - .25, F - .21, top + .02, top + .12, dk)
    # telephone hatch
    g.box(X(430), X(444), F - .10, F - .05, Z(171, F), Z(139, F), oak)
    g.box(X(431.4), X(442.6), F - .12, F - .10, Z(169, F), Z(141, F), wood('#5a3420', .4, .4, .4))
    for sd in (-1, 1):
        g.lathe([(.062, 0), (.05, -.03), (0, -.035)], X(437) + sd * .085, F - .12, Z(146, F), br, 12, 'y')
    g.box(X(434), X(440), F - .19, F - .12, Z(158, F), Z(152, F), flat('#1c1a1c', .3))
    g.lathe([(.035, 0), (.05, -.08), (.075, -.12)], X(437), F - .19, Z(155, F), flat('#1c1a1c', .3), 12, 'y')
    g.tube([(X(430.4), F - .16, Z(147, F)), (X(430.4), F - .16, Z(157, F))], .026, flat('#1c1a1c', .3), 8)
    g.lathe([(.05, 0), (.062, -.05), (.03, -.06)], X(430.4), F - .16, Z(145, F), flat('#1c1a1c', .3), 10)
    g.tube([(X(430.4), F - .14, Z(158, F)), (X(431), F - .14, Z(166, F)), (X(434), F - .14, Z(170, F)), (X(437), F - .14, Z(163, F))], .010, flat('#5a2c24'), 5)
    g.build()
    pic(board(op), 363, 85, 160, 15, F - .32, 'first train solid sharp', glow=.30)
    # slave clock on the roof: a small one, it always follows the big one
    g = G('slave clock')
    d_ = F - .10
    g.box(X(362) - .05, X(362) + .05, d_ - .03, d_ + .05, Z(78, d_), Z(68, d_), br)
    g.lathe([(.30, .06), (.30, -.05), (.26, -.07)], X(362), d_, Z(60, d_), br, 24, 'y')
    g.build()
    pic(dial(22), 362, 60, 15.4, 14.6, d_ - .055, 'dial sharp flat', glow=.55 if op else .25)


def X_(u): return u


@ul.drawn
def ins_rug():
    p = ul.Pen(480, 260, '#6a2c2c')
    p.rect(14, 14, 466, 246, None, 0, '#d8a850', 6)
    p.rect(34, 34, 446, 226, '#7c3430')
    for i in range(9):
        p.poly([(60 + i * 45, 100), (82 + i * 45, 130), (60 + i * 45, 160), (38 + i * 45, 130)], ('#d8a850', '#2f5a5c')[i % 2])
    return p.done()


@ul.drawn
def tie_art():
    p = ul.Pen(132, 180, '#f4ecd4')
    for i in range(4):
        x, y = 34 + (i % 2) * 64, 46 + (i // 2) * 84
        p.poly([(x - 20, y - 26), (x, y - 14), (x + 20, y - 26), (x + 14, y - 34), (x - 14, y - 34)], '#d8d0b8')
        p.poly([(x - 6, y - 14), (x + 6, y - 14), (x + 9 - 2 * i, y + 22 - 3 * i), (x, y + 32 - 3 * i), (x - 9 + 2 * i, y + 22 - 3 * i)], '#2f5fb0')
        p.text(str(i + 1), 'BebasNeue', 20, x + 22, y + 24, '#b02c28')
    return p.done()


@ul.drawn
def dial(hands=0):
    """a white face with black strokes; hands = minutes after four, None = no hands"""
    p = ul.Pen(400, 400, (0, 0, 0, 0))
    p.ell(200, 200, 196, None, '#e8e2cc')
    p.ell(200, 200, 186, None, '#fbf7e6')
    for i in range(60):
        a, r0 = TAU * i / 60, 150 if i % 5 == 0 else 170
        p.line([(200 + r0 * math.sin(a), 200 - r0 * math.cos(a)), (200 + 182 * math.sin(a), 200 - 182 * math.cos(a))], '#1a1c20', 10 if i % 5 == 0 else 3)
    if hands is not None:
        for a, r, w in ((TAU * (4 + hands / 60) / 12, 104, 17), (TAU * hands / 60, 160, 11)):
            p.line([(200 - 26 * math.sin(a), 200 + 26 * math.cos(a)), (200 + r * math.sin(a), 200 - r * math.cos(a))], '#15171b', w)
        p.ell(200, 200, 14, None, '#15171b')
    return p.done()


# ------------------------------------------------------------------------------------------------------------------ what stands along the edge
def clock(K):
    """the station clock over window 4: one hears it three meters away, and it is right"""
    op, d = is_open(K), WD - .9
    g, br = G('station clock'), ul.gold(.14, '#c89c50')
    x, z = X(1000), Z(30, d)
    g.rod((x, WD, Z(6, WD - .4)), (x, d, Z(8, d)), .05, br, 8)
    g.lathe([(.80, .20), (.86, .10), (.86, -.08), (.80, -.14), (.74, -.12)], x, d, z, br, 40, 'y')
    for a in (-1, 1):
        g.tube([(x + a * .70, d, z + .5), (x + a * 1.1, d, z + .62), (x + a * 1.35, d, z + .25), (x + a * 1.15, d, z + .02), (x + a * 1.0, d, z + .2)], .035, br, 7)
        relief_gull(g, 1000 + a * 33, 14, d, br, .9, a)
    g.build()
    pic(dial(22), 1000, 30, 42, 40, d - .13, 'dial sharp flat', glow=1.0 if op else .42)
    lamp('POINT', (x, d - .9, z), 60 if op else 14, '#ffe8c0', .3)
    K.glow(1000, 30, 40, '#fff0c8', .20 if op else .10)
    h = G('second hand')
    c = flat('#d8241c', .4)
    h.box(x - .014, x + .014, d - .16, d - .15, z - .16, z + .68, c)
    h.lathe([(.05, 0), (.05, -.02), (0, -.02)], x, d - .15, z, c, 14, 'y')
    h.lathe([(.055, 0), (.055, -.01), (.03, -.01)], x, d - .15, z + .46, c, 14, 'y')
    with grab() as o:
        h.build()
    K.sprite('second', 'spin', 1000, 30, o, speed=6.0, squash=.951)


def signs_on_wall(K):
    """squeegees, life belt, cloth, the clean oval, the label of the crack"""
    op, d = is_open(K), WD - .29
    g = G('squeegees')
    wd, rb, br = wood('#b8844c', .4, .5, .4), flat('#1a1c20', .6), ul.gold(.10, BRASS)
    for u, wrapped, new in ((915, False, False), (925.5, not op, op)):
        x = X(u)
        g.tube([(x, d, Z(141, d)), (x, d - .06, Z(141.6, d)), (x, d - .06, Z(143, d))], .014, br, 5)
        if wrapped:
            m = paint('#c8a070', .9, .1, .3)
            g.prism_ = None
            g.slab([(x - .06, Z(172, d)), (x + .06, Z(172, d)), (x + .06, Z(152, d)), (x + .17, Z(149, d)), (x + .17, Z(143, d)), (x - .17, Z(143, d)), (x - .17, Z(149, d)), (x - .06, Z(152, d))], d - .10, d - .02, m)
            for y in (148, 158, 167):
                g.box(x - .175 if y < 150 else x - .065, x + .175 if y < 150 else x + .065, d - .105, d - .10, Z(y, d), Z(y, d) + .02, flat('#8a3a2c'))
        else:
            g.rod((x, d - .06, Z(173, d)), (x, d - .06, Z(147, d)), .024 if new else .017, wd if new else wood('#e0c08c', .2, .3, .1), 7)
            g.box(x - .17, x + .17, d - .09, d - .03, Z(147, d), Z(145, d), br)
            g.box(x - .17, x + .17, d - .07, d - .05, Z(145, d), Z(143.4 if new else 144.3, d), rb)
    r = 10.5
    x, z = X(1240), Z(157, d)                                                                 # the life belt, dry since it was painted
    for i in range(8):
        a0, a1 = TAU * i / 8 + .4, TAU * (i + 1) / 8 + .4
        g.tube([(x + .30 * math.cos(a0 + (a1 - a0) * t), d - .09, z + .30 * math.sin(a0 + (a1 - a0) * t)) for t in np.linspace(0, 1, 6)], .078, paint(('#d84030', '#f4ecdc')[i % 2], .5, .05, .15), 10)
    for i in range(4):
        a = TAU * i / 4 + .8
        g.tube([(x + .385 * math.cos(a + t), d - .10 - .02 * math.sin(4 * t), z + .385 * math.sin(a + t)) for t in np.linspace(0, TAU / 4, 7)], .012, flat('#d8c89c'), 5)
    zc = Z(184.6, WD - .15)                                                                   # a cloth on the ledge of window 5, folded
    for i in range(3):
        g.box(X(846), X(856), WD - .22, WD - .06, zc + .04 * i, zc + .04 * i + .034, cloth(('#e8e4d4', '#d8e0dc', '#f0ece0')[i], '#5a8aa8', .06))
    g.build()
    pic(words('INSIDE', 11, 4.6, '#efe6cc', INKC, 'BebasNeue'), 914.6, 177.4, 11, 4.6, d - .03, 'inside sharp flat')
    pic(words('OUTSIDE', 11, 4.6, '#efe6cc', '#b02c28', 'BebasNeue'), 926, 177.4, 11, 4.6, d - .03, 'outside sharp flat')
    pic(words('LINE 4', 15, 5, '#2f5f50', '#f4ecdc', 'Federo'), 1240, 157, 13, 4.6, d - .12, 'line4 sharp flat')


def gear(K):
    """gong, lever, crank, switchboard, tea urn, trolley: the jobs of the timetable"""
    op = is_open(K)
    br, bk, oak = ul.gold(.12, '#c89c50'), iron(), wood('#7a4a2c', .4, .4, .4)
    z = lambda y, d: Z(y, d)
    # ---- gong
    g, d, x = G('gong'), -.10, X(974)
    for s in (-1, 1):
        g.tube([(x + s * .42, d, 0), (x + s * .42, d, z(158, d)), (x + s * .30, d, z(151, d)), (x, d, z(150, d))], .035, oak, 9)
        g.box(x + s * .42 - .10, x + s * .42 + .10, d - .22, d + .22, 0, .06, oak)
    g.box(x - .42, x + .42, d - .03, d + .03, .30, .36, oak)
    g.lathe([(0, -.03), (.10, -.035), (.12, -.02), (.32, -.015), (.36, .03), (.34, .04)], x, d - .02, z(172, d), ul.gold(.20, '#d8a850'), 32, 'y')
    for s in (-1, 1):
        g.rod((x + s * .2, d, z(150.6, d)), (x + s * .2, d, z(165, d)), .008, flat('#d8c89c'), 4)
    g.rod((x + .52, d - .06, z(196, d)), (x + .47, d - .06, z(168, d)), .014, oak, 6)
    g.ball(x + .52, d - .06, z(197, d), .06, cloth('#c83a30'), 10)
    # ---- the lever SHUTTERS. ALL.
    x, d = X(1080), -.12
    g.box(x - .36, x + .36, d - .24, d + .24, 0, .10, bk)
    g.box(x - .28, x + .28, d - .14, d + .14, .10, .62, paint('#1f4a42', .35, .25, .4, under='#8a6a3a'))
    g.lathe([(.40, .05), (.44, .05), (.44, -.05), (.40, -.05)], x, d, .62, br, 26, 'y')
    a = .45 if op else -.32
    g.rod((x, d - .10, .62), (x + 1.25 * math.sin(a), d - .10, .62 + 1.25 * math.cos(a)), .035, ul.gold(.30, '#e8b860'), 9)
    g.ball(x + 1.32 * math.sin(a), d - .10, .62 + 1.32 * math.cos(a), .085, flat('#c02c24', .25), 14)
    g.tube([(x + .5 * math.sin(a) + .05, d - .10, .62 + .5 * math.cos(a)), (x + 1.16 * math.sin(a) + .07, d - .10, .62 + 1.16 * math.cos(a))], .012, br, 5)
    # ---- crank of the shutters, a wheel on a post
    x, d = X(1160), -.08
    g.box(x - .20, x + .20, d - .18, d + .18, 0, .07, bk)
    g.lathe([(.09, .07), (.06, .20), (.05, .95), (.08, 1.0)], x, d, 0, paint('#1f4a42', .35, .25, .4), 14)
    g.lathe([(.32, .02), (.35, 0), (.32, -.02), (.30, 0), (.32, .02)], x, d - .14, z(184, d), ul.gold(.18, '#d8a850'), 28, 'y')
    for i in range(5):
        t = TAU * i / 5 + .3
        g.rod((x, d - .14, z(184, d)), (x + .32 * math.cos(t), d - .14, z(184, d) + .32 * math.sin(t)), .015, br, 6)
    g.rod((x + .24, d - .14, z(184, d) + .2), (x + .24, d - .30, z(184, d) + .2), .024, oak, 8)
    # ---- switchboard on its post
    x, d = X(840), -.10
    g.box(x - .22, x + .22, d - .16, d + .16, 0, .06, bk)
    g.box(x - .05, x + .05, d - .04, d + .06, .06, .8, bk)
    g.box(x - .42, x + .42, d - .07, d + .05, .72, z(163, d), oak)
    g.box(x - .37, x + .37, d - .085, d - .07, .77, z(165, d), flat('#20302c', .4))
    for i in range(4):
        for j in range(2):
            a, b = x - .27 + i * .18, .90 + j * .36
            g.lathe([(.045, 0), (.045, -.02), (0, -.025)], a, d - .085, b, br, 12, 'y')
            g.rod((a, d - .10, b), (a, d - .16, b + (.09 if (i + j) % 3 or op else -.09)), .014, flat('#f0ead8'), 6)
            g.lathe([(.022, 0), (.02, -.02), (0, -.028)], a, d - .085, b + .15, emit('#ffd070' if op or (i + j) % 4 == 0 else '#5a3020', 2, 1.6 if op or (i + j) % 4 == 0 else .3), 8, 'y')
    # ---- tea urn on its little table
    x, d = X(620), -.06
    g.box(x - .40, x + .40, d - .24, d + .22, .70, .75, oak)
    for a in (-.34, .34):
        for b in (-.18, .16):
            g.box(x + a - .025, x + a + .025, d + b - .025, d + b + .025, 0, .70, oak)
    g.box(x - .36, x + .36, d - .2, d + .18, .22, .25, oak)
    g.lathe([(.12, 0), (.15, .02), (.10, .06), (.19, .14), (.21, .40), (.16, .54), (.06, .58), (.05, .63), (.03, .66), (0, .67)], x - .08, d, .75, ul.gold(.16, '#d0a050'), 22)
    g.tube([(x - .08, d - .19, .90), (x - .08, d - .27, .90), (x - .08, d - .28, .86)], .018, br, 7)
    for i, c in enumerate(('#e8e4d4', '#e8e4d4', '#c8dcd8')):
        g.lathe([(.04, 0), (.055, .08), (.05, .08), (.03, .01)], x + .20 + .07 * (i % 2), d - .12 + .12 * i, .75, flat(c, .3), 12)
    for i in range(4):
        g.lathe([(.05, 0), (.075, .02), (.07, .02), (0, .008)], x + .1, d, .25 + .022 * i, flat('#e8e4d4', .3), 14)
    # ---- luggage trolley, loaded for one passenger
    x, d = X(1500), -.12
    dk = paint('#1f4a42', .4, .4, .5, under='#8a6a3a')
    g.box(x - .66, x + .60, d - .28, d + .24, .30, .36, dk)
    for a in (-.45, .40):
        ul.wheel(g, x + a, d - .30, .17, .17, bk, 6)
    g.tube([(x - .64, d, .36), (x - .72, d, .95), (x - .60, d, 1.0)], .024, br, 7)
    g.box(x - .45, x + .20, d - .20, d + .15, .36, .66, wood('#8a5a34', .4, .5, .5))
    for a in (-.32, .06):
        g.box(x + a, x + a + .05, d - .208, d + .158, .355, .668, flat('#5a3420'))
    g.box(x - .34, x + .06, d - .16, d + .12, .67, .87, paint('#2f5fb0', .6, .3, .4, under='#c8a070'))
    g.lathe([(.16, 0), (.17, .16), (.18, .17), (.0, .18)], x + .38, d - .02, .36, paint('#c83a30', .4, .2, .3), 20)
    g.build()
    pic(words(('SHUTTERS.', 'ALL.'), 20, 9.4, '#12302c', '#ffe0a0', 'Federo', sizes=(1, 1)), 1080, 205, 18, 8.6, -.27, 'shutters sharp flat', glow=.3)
    pic(words('YES.' if op else 'NOT YET.', 21, 8.4, '#f4ecd4', '#1c2f6a', 'PermanentMarker'), 1080 + (18 if op else -13), 156, 19, 7.8, -.30, 'label solid sharp', rot=-.06, glow=.25)
    pic(words(('MR. DAY',), 12, 4.6, '#f4ecd4', INKC, 'PermanentMarker'), 1497, 200, 11, 4.2, -.34, 'tag sharp flat', rot=.1)
    # ---- the lamp over the lever: when the hall goes black it is the only one
    g = G('lever lamp')
    x, d = X(1096), -.5
    zl = Z(96, d)
    g.rod((x, d, zl + .25), (x, d, Z(-30, d)), .012, flat('#14181a'), 5)
    g.lathe([(.05, .28), (.07, .20), (.22, .06), (.40, 0), (.38, -.01), (.20, .05), (.05, .17)], x, d, zl, paint('#1f4a42', .3, .15, .3), 26)
    g.ball(x, d, zl + .01, .085, emit('#ffe0a0', 6, 2.6), 12)
    g.build()
    o = lamp('SPOT', (x, d, zl - .02), 520, '#ffc880', .10, spot=92)
    o.rotation_euler = (0, 0, 0)
    ul.pool(K, 1096, 246, 52, 260, '#ffc880', h=5.)
    K.glow(1096, 97, 30, '#ffd090', .20, rim=.4)


def saucer(K):
    op = is_open(K)
    g, x, d = G('saucer'), X(1000), D(219)
    s = 2.1 if op else 1.5
    c = ul.gold(.16 if not op else .10, '#f8f4ea')
    g.lathe([(.06 * s, 0), (.08 * s, .015), (.155 * s, .035), (.16 * s, .04), (.08 * s, .022), (0, .02)], x, d, .0, c, 26)
    g.lathe([(.120 * s, .0335), (.132 * s, .036)], x, d, .002, flat('#2f5fb0', .3), 26)
    if op:                                                                                    # it has become a plate, and on it lies a corner of pie
        g.slab([(x - .13, .035), (x + .15, .035), (x + .13, .115), (x - .11, .115)], d - .06, d + .08, paint('#d89a4a', .7, .1, .2))
        g.slab([(x - .12, .055), (x + .14, .055), (x + .135, .08), (x - .115, .08)], d - .066, d - .058, flat('#8a2c3a', .3))
    g.build()


# ------------------------------------------------------------------------------------------------------------------ ticket window, bench
@ul.drawn
def booth_band(v=1):
    k = 10
    p = ul.Pen(46 * k, 12 * k, GREEN)
    p.rect(8, 8, 46 * k - 8, 12 * k - 8, None, 4, GOLD, 4)
    p.text('TICKETS', 'Federo', 78, 23 * k, 62, WHITE, 400)
    return p.done()


def booth(K):
    """ticket window No. 1: a round booth of oak. The first ticket one can see is No. 2; below the counter there is a second one, lower, with a cushion"""
    op = is_open(K)
    u, d, R_ = 1593, .32, .82
    x = X(u)
    oak, dk, br = wood('#8a5632', .35, .4, .35, along='z'), wood('#54321f', .4, .4, .4, along='z'), ul.gold(.14, '#d0a050')
    ztop, zc = Z(124, d - .5), .98
    P = lambda a, r=R_: (x + r * math.sin(a), d - r * math.cos(a))
    g = G('booth')
    wa = .62                                                                                  # half angle of the opening
    n = 22
    for i in range(n):                                                                        # staves all round, the opening left out above the counter
        a, b = -1.62 + 3.24 * i / n, -1.62 + 3.24 * (i + 1) / n
        mid = (a + b) / 2
        (xa, ya), (xb, yb) = P(a), P(b)
        for z0, z1 in ([(0, ztop)] if abs(mid) > wa else [(0, zc), (Z(133, d - .7), ztop)]):
            g.poly([(xa, ya, z0), (xb, yb, z0), (xb, yb, z1), (xa, ya, z1)], oak if i % 2 else wood('#7e4c2c', .35, .4, .35, along='z'))
        (xa, ya), (xb, yb) = P(a, R_ + .012), P(a + .02, R_ + .012)
        g.poly([(xa, ya, 0), (xb, yb, 0), (xb, yb, zc), (xa, ya, zc)], dk)
    for z0, h, o in ((0, .16, .05), (zc - .05, .06, .07), (ztop, .10, .10), (ztop + .10, .06, .16)):
        g.lathe([(R_ + o, 0), (R_ + o, h), (0, h)], x, d, z0, dk if h > .07 else br, 40)
    g.lathe([(R_ + .10, 0), (R_ - .10, .20), (R_ - .42, .33), (.10, .40), (.06, .46), (.09, .52), (0, .58)], x, d, ztop + .16, paint('#1f4a42', .35, .2, .35, under='#8a6a3a'), 36)
    g.ball(x, d, ztop + .80, .075, br, 14)
    # inside: warm, a chair, the roll on its spike
    g.quad(x - R_ * .9, x + R_ * .9, zc - .1, ztop, d + .25, roomwall('#c89a5a', '#ffc070', .85 if not op else 1.2, zc, ztop))
    g.lathe([(R_ + .10, 0), (R_ + .10, .045), (.2, .045)], x, d, zc, marble('#d8d8cc', '#8a9a98', 1.4), 40)      # the counter
    g.lathe([(.09, 0), (.09, .02), (.01, .025), (.008, .42), (0, .43)], x - .20, d - .52, zc + .045, br, 12)
    g.lathe([(.035, 0), (.15, 0), (.15, .10), (.035, .10)], x - .20, d - .52, zc + .10, flat('#e8a070', .8), 20)
    for a in (-.30, -.10, .10, .30):
        g.rod((x + a, d - .80 * math.cos(a / .8), zc + .3), (x + a, d - .80 * math.cos(a / .8), Z(133, d - .7)), .010, br, 6)
    # the lower counter, for elbows of twelve years, with its cushion
    zq = Z(190, -.62)
    g.lathe([(0, 0), (.44, 0), (.44, .035), (0, .035)], x, d - .74, zq - .04, oak, 28)
    g.tube([(x, d - .75, zq - .04), (x, d - .72, zq - .30), (x, d - .80, zq - .42)], .035, dk, 8)
    q = cloth('#a8302c')
    g.lathe([(0, .0), (.34, .0), (.385, .035), (.34, .075), (.12, .085), (0, .075)], x, d - .78, zq, q, 26)
    for a in range(12):
        t = TAU * a / 12
        g.ball(x + .37 * math.cos(t), d - .78 + .37 * math.sin(t), zq + .035, .016, ul.gold(.2, '#e0b85c'), 6)
    g.build()
    pic(booth_band(), u, 122, 47, 11, d - R_ - .20, 'tickets sharp solid', glow=.2)
    pic(words(('No. 1',), 12, 5.6, '#efe6cc', INKC, 'Federo'), u + 11, 171, 11, 5, d - R_ + .02, 'no1 sharp flat')
    pic(words('No. 2', 13, 7, '#f0b080', INKC, 'BebasNeue'), u - 5, 156, 16, 8.6, d - .92, 'number two sharp solid', rot=-.07, glow=.3)
    lamp('POINT', (x + .1, d - .35, ztop - .25), 16 if not op else 30, '#ffc070', .12)
    K.glow(u, 148, 28, '#ffc070', .10 if not op else .16)


def both_ways(K):
    """hangs there from the second reply on; it still smells of paint"""
    pic(words(('BOTH', 'WAYS.'), 26, 17, '#fff6dc', '#c02c24', 'Rye', sizes=(1, 1)), 1604, 144, 25, 16.4, -.66, 'both ways solid sharp', rot=-.07, glow=.25)
    g = G('string')
    g.wire((X(1595), -.655, Z(135, -.65)), (X(1604), -.66, Z(126, -.65)), 0, .008, flat('#d8c89c'), 3)
    g.wire((X(1613), -.655, Z(136, -.65)), (X(1604), -.66, Z(126, -.65)), 0, .008, flat('#d8c89c'), 3)
    g.build()


@ul.drawn
def velvet(op, v=2):
    """the nap of the cushion: a dent, and the last stroke of the brush"""
    p = ul.Pen(560, 90, '#8a2430')
    p.ell(300, 60, 110, 26, '#6e1a26')
    p.ell(300, 66, 74, 16, '#5c1420')
    for i in range(16):
        p.line([(20 + i * 12, 14 + (i % 3)), (110 + i * 12, 80)], '#a8384a' if i % 2 else '#9a2e3e', 5)
    return p.done()


def bench(K):
    op = is_open(K)
    x, d = X(1660), -.02
    oak, dk, br = wood('#7a4a2c', .35, .4, .35), wood('#54321f', .4, .4, .4), ul.gold(.14, '#d0a050')
    g = G('bench')
    w = X(29)
    for s in (-1, 1):
        g.slab([(x + s * w - .04, 0), (x + s * w + .04, 0), (x + s * w + .04, .62), (x + s * w - .04, .62)], d - .30, d + .24, dk)
        g.tube([(x + s * w, d - .30, .62), (x + s * w, d - .34, .68), (x + s * w, d + .20, .70)], .032, oak, 8)
        g.box(x + s * w - .04, x + s * w + .04, d + .16, d + .24, 0, 1.32, dk)
        g.ball(x + s * w, d + .20, 1.38, .05, br, 10)
    g.box(x - w, x + w, d - .28, d + .20, .40, .45, oak)
    for i in range(3):
        g.box(x - w, x + w, d + .17, d + .21, .62 + i * .235, .62 + i * .235 + .20, oak)
    g.box(x - w + .10, x + w - .10, d - .27, d + .12, .452, .54, cloth('#8a2430'))
    if not op:                                                                                # a rope says that somebody is meant
        for s in (-1, 1):
            q = x + s * (w + .14)
            g.lathe([(.12, 0), (.12, .03), (.03, .05), (.025, .78), (.05, .80), (.045, .86), (0, .89)], q, d - .52, 0, br, 16)
        g.wire((x - w - .14, d - .52, .78), (x + w + .14, d - .52, .78), .24, .030, cloth('#a82c38'), 20)
    else:                                                                                     # no rope any more; a paper flower on the cushion
        g.rod((x + .30, d - .12, .56), (x + .56, d - .20, .58), .010, flat('#3f8a4c'), 5)
        for i in range(7):
            t = TAU * i / 7
            g.ball(x + .27 + .055 * math.cos(t), d - .14, .59 + .05 * math.sin(t), .036, flat(('#ff8aa0', '#ffb0bc')[i % 2], .9), 8)
        g.ball(x + .27, d - .18, .59, .03, flat('#ffd050', .9), 8)
    # the footstool: he was told that a child would come, not how tall
    fx, fd = (x - .05, -.78) if not op else (X(1034), -.30)
    g.box(fx - .22, fx + .22, fd - .14, fd + .14, .20, .25, oak)
    for a in (-.17, .17):
        g.box(fx + a - .025, fx + a + .025, fd - .12, fd + .12, 0, .20, dk)
    if not op:
        g.box(fx - .20, fx + .20, fd - .13, fd + .13, .25, .28, cloth('#2f6a78'))
    else:
        for a in (-.08, .06):                                                                 # a child has stood on it
            g.box(fx + a - .035, fx + a + .035, fd - .09, fd + .07, .2505, .253, flat('#1c2c30'))
    g.build()
    f = geo.card(velvet(op), x, .497, 2 * w - .22, .086, y=d - .274, name='velvet flat')
    del f
    rows = ('RESERVED.', 'MISS G. CRANE.' if op else 'PASSENGER No. 1')
    pic(words(rows, 44, 12, '#12302c', '#ffe0a0', 'Federo', sizes=(1, 1)), 1660, 183, 43, 11.4, d + .155, 'reserved solid sharp', glow=.32)
    if not op:
        lamp('SPOT', (x, -1.6, 5.), 700, '#ffc880', .25, spot=36).rotation_euler = (math.radians(14), 0, 0)
        K.glow(1660, 190, 44, '#ffd090', .10)


# ------------------------------------------------------------------------------------------------------------------ east: the arch, the carpet, the iron door
def east(K):
    op, d = is_open(K), WW
    zv, xa, ha, zt = Z(Y_V, d), X(1770), X(62), Z(95, d)
    xd, hd = X(1884), X(27)
    tile = petrol('#356e6e', ((-9., .72, '#1f4850'), (.72, .79, GOLD), (4.62, 4.70, GOLD)))
    br, pm = ul.gold(.06, BRASS), marble('#24505a', '#4a8a88', 1.1, .16)
    g = G('east wall')
    ul.arches(g, X(1704), X(1928), 0, zv, [(xa, ha, 0, zt - ha * .9, ha * .9), (xd, hd, 0, Z(118, d), .22)], d, d + .4, tile)
    g.box(X(1704), X(1928), d - .09, d, Z(45, d), Z(41, d), pm)
    g.box(X(1704), X(1928), d - .12, d, Z(26, d), zv + .02, pm)
    waves(g, 1712, 1926, 36.6, d - .03, paint('#5a9088', .6, .15, .35))
    g.box(X(1697), X(1712), d - .07, d, Z(66, d), zv, pm)
    g.box(X(1696), X(1713), d - .12, d, Z(48, d), Z(41, d), pm)
    ul.voussoirs(g, xa, zt - ha * .9, ha, ha * .9, .36, d - .12, d + .02, stone('#5a7674', .6, .6), foot=0., key=br)
    g.quad(X(1706), X(1928), -5., zv, 9., flat('#05080a', .95, 0.))
    g.build()
    ul.bore(K, 1770, 207, hw=ha - .02, hs=zt - ha * .9, rise=ha * .9, d=d + .4, dx=10, dy=52, s=.22, kind='iron', lamp='#ffc070' if op else None, power=60, deep=5., c='#3c4a4c')
    # ---- LAMPLIGHT PIER, one shell too many as an accent on the I
    pic(enamel('LAMPLIGHT PIER', 138, 19, k=9), 1770, 75, 138, 19, d - .16, 'name solid sharp', glow=.42 if op else .22)
    g = G('name rail')
    for u in (1707, 1833):
        g.ball(X(u), d - .20, Z(75, d), .05, br, 10)
    y0 = 62.4
    for i in range(5):                                                                        # the shell over the second I
        a, b = math.pi * (.12 + .152 * i), math.pi * (.12 + .152 * (i + 1))
        q = (X(1784.5), Z(y0 + 3.6, d - .2))
        g.poly([(q[0], d - .19, q[1])] + [(q[0] + .19 * math.cos(t), d - .24, q[1] + .22 * math.sin(t)) for t in (a, (a + b) / 2, b)], emit(('#ffe8d0', '#f0b8a0')[i % 2], .6, .95 if op else .6))
    # ---- a strip of white cloth for the first train to tear (it has)
    wc = cloth('#f6f2e6')
    zr = Z(176, d - .1)
    if not op:
        g.sheet(lambda u, v: (xa - ha - .05 + (2 * ha + .1) * u, d - .16 - .02 * math.sin(9 * u), zr + .20 * v - .30 * math.sin(math.pi * u)), 24, 2, wc)
        for sd in (-1, 1):
            g.ball(xa, d - .22, zr - .24, .055, wc, 8)
            g.sheet(lambda u, v, sd=sd: (xa + sd * .30 * math.sin(math.pi * v) * (.8 + .2 * u), d - .20 - .05 * u, zr - .24 + .18 * math.sin(TAU * v) * .8 + .08 * u * sd), 2, 10, wc)
    else:
        for sd in (-1, 1):
            g.sheet(lambda u, v, sd=sd: (xa + sd * (ha + .02) - sd * (.13 + .05 * math.sin(5 * v)) * u - sd * .10 * v, d - .15 - .04 * math.sin(6 * u + 4 * v), zr + .2 - (1.12 + .10 * math.sin(7 * u)) * v), 4, 14, wc)
    # ---- a red carpet, rolled, on its hooks
    x, dd = X(1844.5), d - .16
    g.lathe([(.125, Z(171, dd)), (.135, Z(170, dd)), (.135, Z(131, dd)), (.125, Z(130, dd)), (.07, Z(130, dd) - .01), (.07, Z(130, dd)), (0, Z(130, dd))], x, dd, 0, cloth('#b02c30'), 20)
    for y in (138, 163):
        g.lathe([(.143, 0), (.143, .05)], x, dd, Z(y, dd), br, 20)
    g.build()
    pic(words(('12 FT.', 'ASK', 'MR. DAY'), 14, 13, '#f4ecd4', INKC, 'PermanentMarker'), 1845.5, 151, 13, 12, d - .33, 'tag solid sharp', rot=.06, glow=.12)
    # ---- the iron door through which one comes; it stands ajar
    g = G('iron door')
    m, dk = paint('#4a5f64', .5, .4, .7, under='#8a5a3a'), paint('#33454a', .5, .4, .7, under='#8a5a3a')
    z1 = Z(119.5, d)
    g.box(xd - hd - .10, xd - hd, d - .10, d + .02, 0, z1 + .22, dk)
    g.box(xd + hd, xd + hd + .10, d - .10, d + .02, 0, z1 + .22, dk)
    g.box(xd - hd, xd + hd, d + .9, d + 1., 0, z1 + .4, flat('#0d1618'))
    a, w = .20, 2 * hd - .30
    P = lambda t, z_, o=0.: (xd - hd + .30 + w * t, d + .25 - .22 * t - o, z_)
    g.poly([P(0, .02), P(1, .02), P(1, z1), P(0, z1)], m)
    for z_ in (.10, z1 * .5 - .08, z1 - .26):
        g.poly([P(.02, z_, .03), P(.98, z_, .03), P(.98, z_ + .16, .03), P(.02, z_ + .16, .03)], dk)
        ul.rivets(g, [(P(t, 0)[0], P(t, 0)[1] - .03, z_ + .08) for t in np.linspace(.06, .94, 9)], .026, m)
    c = P(.5, 1.85)
    ul.wheel(g, c[0], c[1] - .16, 1.95, .30, ul.gold(.16, '#c89c50'), 5)
    g.lathe([(.05, 0), (.05, -.16), (0, -.17)], c[0], c[1], 1.95, dk, 10, 'y')
    g.build()
    lamp('POINT', (xd - hd + .12, d + .55, 1.7), 40, '#ffb868', .1)
    pic(enamel(('PLEASE DO NOT', 'MENTION THE TIME.'), 66, 19, k=9), 1884, 100, 66, 19, d - .12, 'time solid sharp', glow=.25)
    g = G('door lamp')
    g.lathe([(.05, .20), (.16, .08), (.24, 0), (.22, 0), (.04, .15)], X(1884), d - .34, Z(87, d - .34), paint('#1f4a42', .3, .15, .3), 20)
    g.ball(X(1884), d - .34, Z(87.4, d - .34), .06, emit('#ffe0a0', 4, 1.9), 10)
    g.build()
    lamp('POINT', (X(1884), d - .55, Z(92, d)), 46 if not op else 60, '#ffc880', .12)
    K.glow(1884, 90, 26, '#ffd090', .14)


# ------------------------------------------------------------------------------------------------------------------ what moves, what is behind, what stands in front
def shutters(K):
    """seven layers of their own, between the sea and this picture"""
    if is_open(K):
        return
    d = WD + .42
    for n, u in WINS.items():
        with grab() as o:
            g = G('shutter')
            sg.shutter(g, u, d, n, bent=n == 4)
            g.build()
            c = pic(ul.ul_stencil((str(n),), '#d8dcd4', 200, 220, .34), u + (0 if n != 4 else 2), 118, 21, 23, d - .20, 'number noink sharp')
            pic(streaks(n), u, 116, 128, 128, d - .195, 'streaks noink')
            if n in (3, 7):                                                                   # a patch, riveted on in 1951
                b = G('patch')
                a, y = (u + 26, 98) if n == 3 else (u - 30, 150)
                box(b, a - 9, a + 9, y - 7, y + 7, d - .23, d - .18, paint('#7e8c90', .5, .3, .5, under='#9a5a38'))
                ul.rivets(b, [(X(a + i * 7.4), d - .23, Z(y + j * 5.2, d - .23)) for i in (-1, 0, 1) for j in (-1, 1)], .026, steel())
                b.build()
            if n == 6:                                                                        # S4: clean, at the height of an ear
                pic(clean(), 682, 139, 15, 19, d - .21, 'ear noink flat')
        K.sprite(f'shutter{n}', 'still', u, 116, o, requires=NEVER)
        q = geo.bounds(o, pad=2)
        L = next(q_ for q_ in LAYERS if q_['name'] == f'shutter{n}')
        L['x'], L['y'] = math.floor(q[0]), math.floor(q[2])


@ul.drawn
def streaks(n, v=1):
    """what runs down from rivets and seams in forty-nine years, and the wide arcs of one man's cloth"""
    r, w = random.Random(n * 7 + 1), 640
    im = Image.new('RGBA', (w, w), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    yy, xx = np.mgrid[0:w, 0:w].astype(np.float32) / w * 2 - 1
    for _ in range(34):
        x, y, h = r.uniform(60, 580), (r.randrange(5) + r.uniform(-.02, .05)) * 128 + r.uniform(0, 12), r.uniform(24, 120)
        c = r.choice(((150, 84, 48), (150, 84, 48), (44, 58, 64), (176, 196, 196)))
        for k in range(int(h)):
            d.line([(x - 2.4 * (1 - k / h), y + k), (x + 2.4 * (1 - k / h), y + k)], fill=c + (int(110 * (1 - k / h) ** 1.3),))
    im = im.filter(ImageFilter.GaussianBlur(1.6))
    a = Image.new('RGBA', (w, w), (0, 0, 0, 0))
    q = ImageDraw.Draw(a)
    for _ in range(9):                                                                        # the cloth
        x, y, s = r.uniform(120, 520), r.uniform(200, 620), r.uniform(70, 150)
        q.arc((x - s, y - s * .7, x + s, y + s * .7), r.uniform(180, 220), r.uniform(300, 350), fill=(196, 214, 214, 46), width=r.randint(12, 26))
    a = a.filter(ImageFilter.GaussianBlur(5))
    a.alpha_composite(im)
    v = np.asarray(a).copy()
    v[..., 3] = (v[..., 3] * (np.hypot(xx, yy) < .97)).astype(np.uint8)
    return Image.fromarray(v, 'RGBA')


@ul.drawn
def clean():
    im = Image.new('RGBA', (150, 190), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((18, 18, 132, 172), fill=(176, 192, 196, 190))
    return im.filter(ImageFilter.GaussianBlur(9))


def crack_light(K):
    """the hand of green light under the bent shutter: a glow in the glass, a thread on the edge of the platform, dust that floats in it like plankton"""
    if is_open(K) or K.state:
        return
    o = lamp('AREA', (X(1006), WD - .25, Z(182, WD)), 26, '#a8ffb0', 1.3, size_y=.12)
    geo.aim(o, (X(1010), 0., 0))
    geo.floor_card(thread(), X(1010), D(228), X(66), 30 / 8.652, z=.004, glow=1., name='thread floor noink flat').data.materials[0] = backdrop(thread(), .55)
    K.glow(1010, 182, 34, '#a8ffb0', .20)
    K.glow(1010, 222, 40, '#a8ffb0', .12)
    K.add_ambient('dust_motes', 1010, 196, w=46, h=40, rate=5)


@ul.drawn
def thread(v=2):
    n, m = 420, 200
    yy, xx = np.mgrid[0:m, 0:n].astype(np.float32)
    cx = 170 + yy * .34
    k = np.exp(-((xx - cx) / (70 + yy * .35)) ** 4) * np.clip(yy / 26, 0, 1) * np.clip((m - yy) / 150, 0, 1) ** 1.2
    k *= .6 + .5 * sg.net(m, n, 60, 80, 8, 7.)
    a = np.clip(k * .62, 0, 1)
    im = np.dstack([np.full_like(a, .62), np.full_like(a, 1.), np.full_like(a, .70), a])
    return Image.fromarray((im * 255).astype(np.uint8), 'RGBA')


def alive(K):
    """what lives behind the glass: small pictures on parallax .94, in front of all hours of the sea and behind the shutters"""
    if K.state:
        return
    op = is_open(K)
    if not FINAL:                                                                             # previews show the layers; the animals are seen in the game
        return
    note = sg.paint_all(os.path.join(core.GAME, 'assets', 'bg2', 'sx_sea'), say=lambda *a: print(*a, flush=True))
    P = lambda u: round(sg.at(u, sg.PL), 1)
    f = lambda n: ('../sx_sea/' if op else '') + n + '.webp'
    def reel(what, u, y, den=3, **k):
        e = note[what]
        w, h = (e['cell'][0] - 2) / den, (e['cell'][1] - 2) / den
        K.add_life('anim', name=k.pop('name', what), file=f(what), x=round(P(u) - w / 2, 2), y=round(y - h / 2, 2), density=den, cell=e['cell'], cols=e['cols'], frames=e['frames'], parallax=sg.PL, **k)
    def swim(what, u, y, to, **k):
        w, h = note[what]['size']
        K.add_life('drift', name=k.pop('name', what), file=f(what), x=P(u), y=y, pivot=[w / 2, h / 2], density=3, to=to, parallax=sg.PL, **k)
    if op:                                                                                    # light that walks over the floor; in the base it comes with its sun
        for n, u in WINS.items():
            ripple(K, note, n, '../sx_sea/sea_ripples_night.webp')
    else:
        for n, u in WINS.items():
            ripple(K, note, n, 'sea_ripples.webp', requires=NEVER)
    reel('sea_school', 1306, 112, fps=5, acts=dict(live=[0, 12, 4], swim=[0, 4, 5], turn=[4, 12, 8]))
    reel('sea_minnows', 1502, 98, fps=4, acts=dict(live=[0, 12, 3], swim=[0, 4, 5], turn=[4, 12, 8]))
    if op:
        swim('sea_gray_sleeps', 1000, 134, [0, 0], bob=[1.0, 7, 0], name='gray_fish')
        reel('sea_wheel', 1320, 96, 2, fps=5)
        swim('sea_bulbs', 520, 64, [0, 0], bob=[1.2, 5, 1])
        swim('sea_eyes', 682, 128, [16, 0], period=26, bob=[1, 6, 0])
    else:
        reel('sea_gray', 1000, 134, fps=2, name='gray_fish', acts=dict(wait=[5, 17, 2], far_west=[0, 1, 1], west=[1, 2, 1], ahead=[2, 3, 1], east=[3, 4, 1], far_east=[4, 5, 1]))
    reel('sea_jelly', 1452, 92, fps=4, mode='loop')
    swim('sea_eel', 880, 118, [-420, 0], mode='pass', speed=46, wait=[14, 30], bob=[2, 5, 1.2])
    swim('sea_fish1', 940, 88, [-250, 10], mode='pass', speed=13, wait=[3, 9], bob=[2, 5, 2])
    swim('sea_fish2', 1290, 150, [-300, -14], mode='pass', speed=19, wait=[2, 8], bob=[1.4, 3, 2])
    swim('sea_fish3', 610, 146, [-190, -22], mode='pass', speed=9, wait=[6, 16], bob=[2.4, 7, 2])
    if not op:                                                                                # every 25 seconds a shadow passes behind the crack
        swim('sea_fish3', 1050, 183, [-96, 0], mode='pass', speed=22, wait=[21, 27], bob=[.5, 3, 0], name='crack_shadow', phase=0.)
    swim('sea_bubbles', 806, 170, [0, -150], mode='pass', speed=15, wait=[4, 12])
    swim('sea_bubbles2', 1186, 176, [0, -140], mode='pass', speed=12, wait=[5, 14])
    swim('sea_keel', 1136, 63, [5, 0], period=11, bob=[1.6, 4.2, 2.2])
    w, h = note['sea_lamp']['size']
    K.add_life('still', name='lamp_deep', file=f('sea_lamp'), x=round(sg.at(1480, sg.PL), 1), y=176, pivot=[60 * 3, 94 * 3], density=3, parallax=sg.PL, requires='lamps>=100')


def ripple(K, note, n, file, **gate):
    e = note[file.split('/')[-1][:-5]]
    K.add_life('anim', name=f'sun{n}', file=file, x=WINS[n] + 34 - 81., y=268 - 27.5, density=2, cell=e['cell'], cols=e['cols'], frames=e['frames'], fps=3, **gate)


def garland(K):
    """paper, hung by somebody of twelve and somebody of sixty-one"""
    if not is_open(K):
        return
    cols = ('#ff8a70', '#ffd060', '#8ad8c0', '#f4ecdc', '#8ab8f0')
    for k, (a, b, ya, yb) in enumerate(((1108, 1236, 52, 50), (1244, 1396, 50, 53), (1404, 1556, 53, 50))):
        with grab() as o:
            g, d, n = G('garland'), -.4, 13
            pt = lambda t: (X(a + (b - a) * t), d, Z(ya + (yb - ya) * t + 15 * math.sin(math.pi * t), d))
            g.tube([pt(t) for t in np.linspace(0, 1, 20)], .012, flat('#e8e0c8'), 4)
            for i in range(n):
                x, _, z = pt((i + .5) / n)
                g.poly([(x - .13, d - .01, z), (x + .13, d - .01, z), (x + .13, d - .012, z - .20), (x, d - .02, z - .13 if i % 2 else z - .32), (x - .13, d - .012, z - .20)], cloth(cols[(i + k) % 5]))
            g.build()
        K.sprite(f'garland{k}', 'sway', (a + b) / 2, 48, o, amp=.5, speed=.7 + .1 * k)


def rails_hat(K):
    if not is_open(K):
        return
    g, x, d = G('hat on the rails'), X(1118), 1.0
    c = cloth('#5a4a3c')
    g.lathe([(.0, .30), (.13, .29), (.16, .22), (.17, .08), (.33, .05), (.35, .02), (.17, .03)], x, d, TZ + .20, c, 22)
    g.lathe([(.172, .08), (.170, .13)], x, d, TZ + .20, flat('#c83a30'), 22)
    g.build()


def front(K):
    with grab() as o:                                                                         # two pillars of the platform roof
        g, d = G('pillar'), D(372)
        x = X(480)
        z0, z1 = 0, Z(-34, d)
        m, br = paint('#2a4a50', .4, .3, .5), ul.gold(.05, BRASS)
        g.lathe([(.46, 0), (.46, .5), (.40, .6), (.34, .75), (.32, z1 - 1.6), (.38, z1 - 1.4), (.34, z1 - 1.2), (.46, z1 - .4), (.62, z1)], x, d, 0, m, 24)
        for z in (.62, z1 - 1.5):
            g.lathe([(.42, 0), (.43, .05), (.42, .10)], x, d, z, br, 24)
        g.build()
    K.front('pillar', [(480, 372), (1720, 372)], o, parallax=1.14, dark=.42)
    with grab() as o:                                                                         # a baggage cart, loaded since 1939 and dusted since
        g, d, x = G('cart'), D(386), X(735)
        w = wood('#6a4a34', .4, .5, .5)
        g.box(x - 1.2, x + 1.2, d - .3, d + .5, .42, .50, w)
        for a in (-.85, .85):
            ul.wheel(g, x + a, d - .36, .26, .26, iron(), 8)
        g.tube([(x + 1.15, d, .5), (x + 1.32, d, 1.25), (x + 1.05, d, 1.32)], .03, iron(), 7)
        g.box(x - 1.05, x - .2, d - .2, d + .35, .50, .98, paint('#7a5a3c', .6, .4, .5))
        g.box(x - .1, x + .75, d - .22, d + .3, .50, .80, paint('#3a5a6a', .5, .4, .5))
        g.lathe([(.24, 0), (.25, .22), (.27, .23), (0, .25)], x + .3, d, .80, paint('#8a3a34', .5, .3, .4), 22)
        g.box(x - .95, x - .45, d - .15, d + .2, .98, 1.18, paint('#9a7a4a', .6, .4, .5))
        g.build()
    K.front('cart', [(735, 386)], o, parallax=1.16, dark=.5, unless='ah:day>=5')
    with grab() as o:                                                                         # the edge of a hanging sign
        g, d, x = G('sign edge'), D(380), X(1380)
        z = Z(-6, d)
        g.box(x - 1.5, x + 1.5, d - .05, d + .05, z, z + 1.2, paint('#1f4a42', .4, .3, .4))
        g.box(x - 1.55, x + 1.55, d - .07, d + .07, z - .05, z + .02, ul.gold(.06, BRASS))
        g.build()
    K.front('sign', [(1380, -6)], o, parallax=1.14, dark=.45)


def build(K):
    op = is_open(K)
    ground(K)
    hall(K)
    west(K)
    office(K)
    clock(K)
    for u in PIL:
        shell_lamp(K, u, 1. if op else .24, u == 1400)
    signs_on_wall(K)
    gear(K)
    saucer(K)
    with grab() as o:
        booth(K)
    K.sprite('booth', 'still', 1593, 214, o, z=2)
    with grab() as o:
        both_ways(K)
    K.sprite('both_ways', 'still', 1604, 144, o, z=3, requires='ah:reply>=2')
    bench(K)
    east(K)
    for n in suns(K):
        sun_in(K, n)
    crack_light(K)
    shutters(K)
    garland(K)
    rails_hat(K)
    alive(K)
    front(K)
