"""The rooms one walks into, seen from inside: shell, windows with the city behind them, lit rooms behind openings, doors,
stairs, the high dark zone above the picture rail, lamps, and plain furniture for the strip under the wall.

    from kit import inside as ins                          # do not import * : light, floor, table .. have the same names elsewhere
    FOOT = 196.                                            # (int_ rooms have it by themselves; rw_office 214)
    LOOK = ins.LOOKS['warm']
    def light(K): ins.light(K, 'warm')                     # warm, cool or night
    def build(K):
        r = ins.Room(K, wall=ins.paper('#9cc4a8'), dado='panel', dado_c='#8a2c30', rail='shelf')
        r.window(88, 40, 92, 66, 'street_dusk', blind=.3, label="DOT'S")
        r.opening(400, 520, 66, 126, 'kitchen')
        r.door(620, style='swing', color='#8a2c30', sign='KITCHEN')
        r.truss(30)                                        # one or two builders for the zone above y 110
        r.done()                                           # cuts the holes: always last
        ins.floor(K, ins.boards())
        ins.pendant(K, 250, 84); ins.sofa(K, 160, 222)

Everything is placed in screen units: u = middle, y = top line of things on the wall, front foot line of things on the floor
(230 or less where the wall meets the floor at 196; 216 where it does at 214). Sizes named w, h, r are metres except for holes
in the wall (window, opening, door hatches), which are cut in units. Every function builds its own object, so it can stand
inside `with grab() as objs:`. name = 'lamp1' makes a thing move or blink in the game."""
import inspect
import math
import random

import bpy
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from kit import art2d
from kit.arch import R, Face, Shop, curtain, pot, pottery, rubber
from kit.street import ends
from scn import core, geo, post, rig
from scn.all import *
from scn.shade import Sh, _v, cached, image
from scn.skypaint import Sky, fractal

rad = math.radians


def _m(c, rough=.45, wear=.25, grime=.5, **k):
    """colour or material -> material"""
    return paint(c, rough, wear, grime, **k) if isinstance(c, str) else c


def front(K=None):
    """lowest screen line for the front foot of things under the wall: 230 in int_ rooms, 216 where the wall stands at 214"""
    return 230. if core.P.foot < 205 else 216.


# ================================================================================================= surfaces
@cached
def paper(c='#9cc4a8', c2=None, kind='stripe', size=.36, grime=.6, rough=.8):
    """old wallpaper: stripe, damask (leaf medallions), dots, trellis; c2 None = a shade of c. Faded, with darker seams"""
    s = Sh('paper')
    uv, base = s.uv(), lin(c)
    b = lin(c2) if c2 else _v(base, .80)
    u = s.xyz(uv)
    a, v = s.ma('DIVIDE', u[0], size), s.ma('DIVIDE', u[1], size * 1.3)
    if kind == 'stripe':
        f = s.fract(a)
        k = s.mx(s.lt(f, .34), s.mul(s.gt(f, .42), s.lt(f, .47)))
        k = s.mx(k, s.mul(s.gt(f, .87), s.lt(f, .92)))
    elif kind == 'dots':
        row = s.floor(v)
        x = s.sub(s.fract(s.add(a, s.mul(s.ma('MODULO', row, 2.), .5))), .5)
        y = s.mul(s.sub(s.fract(v), .5), 1.3)
        k = s.lt(s.ma('SQRT', s.add(s.mul(x, x), s.mul(y, y))), .13)
    elif kind == 'trellis':
        p, q = s.absv(s.sub(s.fract(s.add(a, v)), .5)), s.absv(s.sub(s.fract(s.sub(a, v)), .5))
        k = s.mx(s.lt(p, .035), s.lt(q, .035))
        k = s.mx(k, s.mul(s.gt(p, .43), s.gt(q, .43)))
    else:
        row = s.floor(v)
        x = s.sub(s.fract(s.add(a, s.mul(s.ma('MODULO', row, 2.), .5))), .5)
        y = s.sub(s.fract(v), .5)
        w = s.mul(s.ma('COSINE', s.mul(y, 3.1416)), .40)                          # a pointed leaf with a lighter heart and ribs
        leaf_ = s.lt(s.absv(x), w)
        rib = s.lt(s.absv(s.sub(s.fract(s.add(s.mul(s.absv(x), 5.), s.mul(y, 7.))), .5)), .16)
        k = s.sub(leaf_, s.mul(s.mul(leaf_, rib), .55))
        k = s.mx(k, s.mul(s.lt(s.absv(x), .012), s.inv(leaf_)))
    col = s.mix(s.mul(k, .85), base, b)
    seam = s.fract(s.ma('DIVIDE', u[0], .53))
    col = s.mix(s.mul(s.lt(seam, .012), .35), col, _v(b, .5))
    n = s.noise(uv, 1.1, 5, .6)
    col = s.mix(.35, col, s.times(col, s.mix(n, (.62,) * 3, (1.28,) * 3)))
    return s.pbr(s.grime(s.hue(col, .07), grime, streak=.55, ground=.3), rough, normal=s.bump(s.add(n, s.mul(k, .3)), .15, .006), spec=.2)


@cached
def blocks(c='#a8a49c', w=.42, h=.21, grime=.7, lower=None, y=1.5, stripe=None):
    """painted concrete blocks; lower = colour below y metres, stripe = colour of a band just above it"""
    s = Sh('blocks')
    uv = s.uv()
    r, j = s.bricks(uv, w, h, .009, .5, .35)
    z = s.xyz(s.pos())[2]
    col = lin(c)
    if lower:
        col = s.mix(s.lt(z, y), col, lin(lower))
    if stripe:
        col = s.mix(s.mul(s.gt(z, y), s.lt(z, y + .16)), col, lin(stripe))
    n, f = s.noise(uv, 1.5, 5, .6), s.noise(uv, 26., 4, .7)
    col = s.times(col, s.mix(r, (.86,) * 3, (1.1,) * 3))
    col = s.mix(.4, col, s.times(col, s.mix(n, (.6,) * 3, (1.25,) * 3)))
    chip = s.smooth(s.add(s.mul(n, .5), s.mul(f, .6)), .70, .74)
    col = s.mix(s.mul(chip, .75), col, lin('#8f8a86'))
    col = s.mix(s.mul(j, .55), col, s.times(col, .45))
    h_ = s.add(s.mul(s.inv(j), 1.), s.mul(f, .35))
    return s.pbr(s.grime(s.hue(col, .07), grime, streak=.6), .7, normal=s.bump(h_, .55, .012), spec=.25)


@cached
def boards(c='#8a5a3a', w=.52, l=3.4, worn=.5, gloss=.42, dark=.6, tone=.5):
    """floor boards that run along the wall, varnished once; every board has its own tone. gloss = roughness (low = shiny)"""
    s = Sh('boards')
    uv, base = s.uv(), lin(c)
    r, j = s.bricks(uv, l, w, .010, .37, .2)
    u = s.xyz(uv)
    g = s.noise(s.vec(s.mul(u[0], 1.1), s.mul(u[1], 13.), s.mul(r, 37.)), 1., 5, .62, .7)
    col = s.mix(s.smooth(g, .28, .74), _v(base, dark), _v(base, 1.14))
    col = s.mix(tone, col, s.times(col, s.mix(r, (.52,) * 3, (1.45,) * 3)))
    n = s.noise(uv, .55, 5, .6)
    bare = s.smooth(n, .50, .72)
    col = s.mix(s.mul(bare, worn * .7), col, _v(hexlin_(c, '#c8b098', .45), 1.))
    col = s.mix(j, col, _v(base, .16))
    dirt = s.smooth(s.noise(uv, 2.1, 6, .66), .60, .80)
    col = s.mix(s.mul(dirt, .35), col, _v(base, .35))
    return s.pbr(s.hue(col, .08), s.add(gloss, s.mul(bare, .30)), normal=s.bump(s.add(s.mul(s.inv(j), .8), s.mul(g, .15)), .35, .008), spec=.45)


def hexlin_(a, b, t):
    return lin(hexmix(a, b, t))


@cached
def lino(c='#c0ac8c', c2='#96503f', w=.56, d=1.36, gloss=.28, grime=.6, diag=False):
    """floor in two colours. The squares are laid 2.4 times as deep as wide, so they look square on the screen; c2 None = one colour"""
    s = Sh('lino')
    p = s.xyz(s.uv())
    a, b = s.ma('DIVIDE', p[0], w), s.ma('DIVIDE', p[1], d)
    if diag:
        a, b = s.mul(s.add(a, b), .7071), s.mul(s.sub(a, b), .7071)
    uv = s.vec(a, b)
    r, j = s.bricks(uv, 1., 1., .014, 0., .2)
    k = s.lt(s.fract(s.mul(s.add(s.floor(a), s.floor(b)), .5)), .25)
    A, B = lin(c), lin(c2 or shade(c, -.08))
    col = s.mix(k, A, B)
    col = s.mix(.30, col, s.times(col, s.mix(r, (.72,) * 3, (1.22,) * 3)))
    n, f = s.noise(s.uv(), .7, 5, .62), s.noise(s.uv(), 9., 4, .7)
    col = s.mix(.30, col, s.times(col, s.mix(f, (.68,) * 3, (1.25,) * 3)))
    col = s.mix(s.mul(s.smooth(n, .50, .74), grime * .55), col, lin('#4a3c40'))
    crack = s.mul(s.gt(r, .93), s.smooth(s.voronoi(s.uv(), 1.7, 'DISTANCE_TO_EDGE'), .03, .008))
    col = s.mix(s.mx(s.mul(j, .75), s.mul(crack, .8)), col, lin('#3a3034'))
    return s.pbr(s.hue(col, .05), s.add(gloss, s.mul(n, .25)), normal=s.bump(s.inv(j), .3, .006), spec=.5)


@cached
def terrazzo(c='#a8a49a', chips='#5a6a68', joint=2.2, gloss=.2):
    """polished stone floor with chips and brass strips"""
    s = Sh('terrazzo')
    uv, base = s.uv(), lin(c)
    p = s.xyz(uv)
    v = s.voronoi(s.vec(s.mul(p[0], 13.), s.mul(p[1], 4.4)), 1., out=1)
    k = s.xyz(v)
    col = s.mix(s.gt(k[0], .62), base, s.mix(k[1], lin(chips), _v(base, 1.35)))
    n = s.noise(uv, .6, 5, .6)
    col = s.mix(.4, col, s.times(col, s.mix(n, (.7,) * 3, (1.2,) * 3)))
    r, j = s.bricks(uv, joint, joint * 2.6, .014, 0., .05)
    col = s.mix(j, col, lin('#b89a58'))
    return s.pbr(col, s.add(gloss, s.mul(n, .2)), normal=None, spec=.5)


@cached
def carpet(c='#6a2430', c2='#a8683a', size=.62, kind='diamond', worn=.4, colors=('#e85aa8', '#4ac8e8', '#e8c040', '#7ae07a')):
    """fitted carpet, its pattern drawn out in depth so that it looks right from above: diamond, rosette, confetti (night colours)"""
    s = Sh('carpet')
    uv, base = s.uv(), lin(c)
    p = s.xyz(uv)
    col = s.mix(s.noise(uv, .9, 5), _v(base, .78), _v(base, 1.14))
    a, b = s.ma('DIVIDE', p[0], size), s.ma('DIVIDE', p[1], size * 2.7)
    if kind == 'confetti':
        for f, off, ring in ((1.0, 0., 0), (.82, 7.3, 1)):                        # squares, then rings
            nd = s.n('ShaderNodeTexVoronoi', {'Vector': s.vec(s.add(s.mul(a, f), off), s.mul(b, f)), 'Scale': 1., 'Randomness': .85}, feature='F1', distance='EUCLIDEAN' if ring else 'CHEBYCHEV')
            k = s.xyz(nd.outputs[1])
            on = s.lt(s.absv(s.sub(nd.outputs[0], .21)), .045) if ring else s.lt(nd.outputs[0], s.mixf(k[2], .06, .17))
            pick = s.mix(s.gt(k[1], .5), s.mix(s.gt(k[1], .25), lin(colors[0]), lin(colors[1])), s.mix(s.gt(k[1], .75), lin(colors[2]), lin(colors[3])))
            col = s.mix(s.mul(s.mul(on, s.gt(k[0], .30 if not ring else .5)), .62), col, pick)
    elif kind == 'rosette':
        x = s.sub(s.fract(s.add(a, s.mul(s.ma('MODULO', s.floor(b), 2.), .5))), .5)
        y = s.sub(s.fract(b), .5)
        d = s.ma('SQRT', s.add(s.mul(x, x), s.mul(y, y)))
        t = s.ma('ARCTAN2', y, x)
        e = s.add(.22, s.mul(s.ma('COSINE', s.mul(t, 6.)), .07))
        col = s.mix(s.mul(s.lt(d, e), .8), col, lin(c2))
        col = s.mix(s.mul(s.lt(d, .085), .9), col, _v(base, .55))
        col = s.mix(s.mul(s.mul(s.gt(d, .40), s.lt(d, .43)), .6), col, lin(c2))
    else:
        k = s.add(s.absv(s.sub(s.fract(a), .5)), s.absv(s.sub(s.fract(b), .5)))
        col = s.mix(s.mul(s.mx(s.mul(s.gt(k, .40), s.lt(k, .46)), s.lt(k, .10)), .8), col, lin(c2))
    n = s.smooth(s.noise(s.vec(p[0], s.mul(p[1], .5)), 1.7, 6, .66), .50, .74)
    col = s.mix(s.mul(n, worn * .22), col, hexlin_(c, '#b09a90', .45))
    f = s.noise(uv, 90., 2, .8)
    col = s.mix(.28, col, s.times(col, s.mix(f, (.55,) * 3, (1.45,) * 3)))
    return s.pbr(col, .97, spec=.05, normal=s.bump(f, .25, .008))


@cached
def tin(c='#b8a88c', size=.62, rough=.42, grime=.55, m=.35):
    """pressed-tin panels: square fields with a boss in the middle, painted many times"""
    s = Sh('tin')
    p = s.xyz(s.uv())
    a, b = s.sub(s.fract(s.ma('DIVIDE', p[0], size)), .5), s.sub(s.fract(s.ma('DIVIDE', p[1], size)), .5)
    d = s.ma('SQRT', s.add(s.mul(a, a), s.mul(b, b)))
    q = s.mx(s.absv(a), s.absv(b))
    h = s.smooth(q, .47, .43)
    h = s.sub(h, s.mul(s.smooth(q, .40, .37), .55))
    pet = s.add(.24, s.mul(s.ma('COSINE', s.mul(s.ma('ARCTAN2', b, a), 8.)), .035))
    h = s.add(h, s.smooth(d, pet, s.sub(pet, .06)))
    h = s.sub(h, s.mul(s.smooth(d, .13, .10), .6))
    h = s.add(h, s.smooth(d, .07, .02))
    base = lin(c)
    n = s.noise(s.uv(), 1.6, 5, .62)
    col = s.mix(n, _v(base, .74), _v(base, 1.14))
    col = s.mix(s.mul(s.inv(s.smooth(h, .0, .7)), .6), col, _v(base, .30))
    rust = s.smooth(n, .70, .78)
    col = s.mix(s.mul(rust, .7), col, lin('#7a4428'))
    return s.pbr(s.grime(col, grime, ground=0., streak=.5), rough, m, normal=s.bump(h, .9, .03), spec=.5)


@cached
def quilt(c='#8a2c34', size=.30, rough=.35):
    """buttoned upholstery: padded diamonds"""
    s = Sh('quilt')
    p = s.xyz(s.uv())
    a, b = s.ma('DIVIDE', p[0], size), s.ma('DIVIDE', p[1], size * 1.2)
    u, v = s.sub(s.fract(s.add(a, b)), .5), s.sub(s.fract(s.sub(a, b)), .5)
    h = s.mul(s.sub(.25, s.mul(u, u)), s.sub(.25, s.mul(v, v)))
    h = s.ma('POWER', s.mul(h, 16.), .45)
    base = lin(c)
    col = s.mix(s.smooth(h, .1, .7), _v(base, .35), _v(base, 1.1))
    return s.pbr(s.hue(col, .06), rough, normal=s.bump(h, .8, .04), spec=.45)


# ================================================================================================= the world outside the windows
PANO = 360, 150, 6                              # a painted view: width and height in units, texels per unit
VIEWS = dict(                                   # g = how bright the picture is, c = colour of the light that falls in, k = its strength, sun = low sun or street lamp, hz = where the ground line sits in the window
    street_dusk=dict(g=1.7, c='#ffb890', k=1.0, sun='#ff9a58', s=1.0, hz=.80),
    canal_day=dict(g=2.0, c='#e4eeff', k=1.5, sun='#fff0d0', s=1.25, hz=.66),
    yard_dusk=dict(g=1.6, c='#f0b490', k=.8, sun='#ff9048', s=.8, hz=.80),
    neon_night=dict(g=1.9, c='#a878ff', k=.55, sun='#ff70b8', s=.30, hz=.84),
    storm=dict(g=1.35, c='#9ec0cc', k=.7, sun='#c0d8e0', s=.0, hz=.66),
    airshaft=dict(g=1.1, c='#8c98d0', k=.45, sun='#a0b0e8', s=.0, hz=.95),
)
ACROSS = dict(kettle_rosie=.857, kettle_spoon=.80, brickrow=.85)            # the same evening, but what really stands across the street from Rosie's, the Lucky Spoon, Quinn Garage: see _across
for _k, _q in ACROSS.items():
    VIEWS[_k] = dict(VIEWS['street_dusk'], hz=_q)


class _Pano:
    """canvas for a view from a window; everything in units. `hot` collects light, which is blurred and added at the end"""

    def __init__(s, seed, stops):
        W, H, s.n = PANO
        s.r, s.sky = random.Random(seed), Sky(W, 0, H, s.n, seed)
        s.sky.grade(stops, 5.)

    def start(s):
        s.im = Image.fromarray(post.to8(s.sky.a))
        s.hot = Image.new('RGB', s.im.size)
        s.d, s.h = ImageDraw.Draw(s.im), ImageDraw.Draw(s.hot)
        return s

    def box(s, x0, y0, x1, y1, c, glow=0.):
        q = [round(v * s.n) for v in (min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))]
        s.d.rectangle(q, fill=c)
        if glow:
            s.h.rectangle(q, fill=hexmix('#000000', c, glow))

    def poly(s, pts, c, glow=0.):
        q = [(x * s.n, y * s.n) for x, y in pts]
        s.d.polygon(q, fill=c)
        if glow:
            s.h.polygon(q, fill=hexmix('#000000', c, glow))

    def line(s, pts, c, w=.5, glow=0.):
        q = [(x * s.n, y * s.n) for x, y in pts]
        s.d.line(q, fill=c, width=max(1, round(w * s.n)), joint='curve')
        if glow:
            s.h.line(q, fill=hexmix('#000000', c, glow), width=max(1, round(w * s.n)))

    def disc(s, x, y, r, c, glow=0., ry=None):
        q = [round(v * s.n) for v in (x - r, y - (ry or r), x + r, y + (ry or r))]
        s.d.ellipse(q, fill=c)
        if glow:
            s.h.ellipse(q, fill=hexmix('#000000', c, glow))

    def word(s, t, x, y, h, c, font_='BebasNeue-Regular.ttf', glow=0., up=False):
        f = art2d.font(font_, h * s.n * 1.2)
        for i, q in enumerate(t if up else [t]):
            for d in ([s.d, s.h] if glow else [s.d]):
                d.text((x * s.n, (y + i * h * .98) * s.n), q, font=f, fill=c if d is s.d else hexmix('#000000', c, glow), anchor='mm')

    def panes(s, x0, x1, y0, y1, on, dark, lit=('#ffc870', '#ffe0a0', '#f0a050'), cw=5., ch=8.4, w=2.5, h=4.6, sill=None):
        """rows of windows on a front, some of them lit, some with a blind"""
        n, m = max(1, int((x1 - x0 - 1.5) / cw)), max(1, int((y1 - y0) / ch))
        ox = (x1 - x0 - n * cw) / 2
        for j in range(m):
            for i in range(n):
                x, y = x0 + ox + i * cw + (cw - w) / 2, y0 + j * ch + (ch - h) / 2
                k = s.r.random() < on
                c = s.r.choice(lit) if k else dark
                s.box(x, y, x + w, y + h, c, .5 if k else 0)
                if s.r.random() < .5:
                    s.box(x, y, x + w, y + h * s.r.choice([.3, .45, .6]), hexmix(c, '#2a2030', .35) if k else hexmix(dark, '#c8b8a8', .22))
                if w > 1.8:
                    s.box(x + w / 2 - .12, y, x + w / 2 + .12, y + h, hexmix(dark, '#000000', .3))
                    s.box(x, y + h / 2 - .12, x + w, y + h / 2 + .12, hexmix(dark, '#000000', .3))
                if sill:
                    s.box(x - .5, y + h, x + w + .5, y + h + .6, sill)

    def roofs(s, x0, x1, top, c, kind=None):
        """what stands on a flat roof"""
        r = s.r
        k = kind or r.choice(['tank', 'aerial', 'stack', 'aerial', None])
        x = r.uniform(x0 + 3, max(x0 + 3.1, x1 - 5))
        if k == 'tank':
            s.box(x, top - 7, x + 5, top - 2, c)
            s.poly([(x - .4, top - 7), (x + 5.4, top - 7), (x + 2.5, top - 9.6)], c)
            for q in (.4, 2.4, 4.4):
                s.line([(x + q, top - 2), (x + q, top)], c, .5)
        elif k == 'aerial':
            s.line([(x, top), (x, top - 8)], c, .35)
            for q in (0, 1.6, 3.2):
                s.line([(x - 2.4 + q * .4, top - 7.6 + q), (x + 2.4 - q * .4, top - 7.6 + q)], c, .3)
        elif k == 'stack':
            s.box(x, top - 3.6, x + 2.4, top, c)
            s.box(x - .4, top - 4.2, x + 2.8, top - 3.4, c)

    def skyline(s, y, rise, w, c, base, on=0., lit='#ffc070', cell=(2.4, 3.2)):
        """a hazy row of far houses"""
        x = -4.
        while x < PANO[0]:
            q, t = s.r.uniform(*w), y - s.r.uniform(*rise)
            s.box(x, t, x + q, base, c)
            if s.r.random() < .5:
                s.box(x + q * .25, t - s.r.uniform(1, 4), x + q * .7, t, c)
            s.roofs(x, x + q, t, c)
            for i in range(int(q / cell[0])):
                for j in range(int((base - t) / cell[1])):
                    if s.r.random() < on:
                        s.box(x + .8 + i * cell[0], t + 1.4 + j * cell[1], x + 1.7 + i * cell[0], t + 2.8 + j * cell[1], lit, .35)
            x += q + s.r.choice([0, 0, 0, .6, 3.])

    def lamp(s, x, y, h, c='#ffd890', post_='#1e1a2a', arm=3.):
        """street lamp with its halo"""
        s.line([(x, y), (x, y - h), (x + arm, y - h - 1.2)], post_, .7)
        s.disc(x + arm + .6, y - h - .5, 1.3, '#fff2d0', 1.)
        s.disc(x + arm + .6, y - h - .5, 1., '#fffaf0', 1.)
        s.halo.append((x + arm + .6, y - h - .5, c)) if hasattr(s, 'halo') else setattr(s, 'halo', [(x + arm + .6, y - h - .5, c)])

    def car(s, x, y, c, L=24, f=1, tail=True):
        """parked car seen from across the street"""
        t = lambda *p: [(x + f * a, y - b) for a, b in p]
        s.poly(t((-L * .5, 1.5), (-L * .5, 5), (-L * .47, 6), (-L * .26, 6.4), (-L * .17, 9.8), (L * .15, 9.8), (L * .27, 6.2), (L * .47, 5.4), (L * .5, 4), (L * .5, 1.5)), c)
        s.poly(t((-L * .235, 6.4), (-L * .155, 9.1), (-L * .02, 9.1), (-L * .02, 6.4)), '#3a3850')
        s.poly(t((0, 6.4), (0, 9.1), (L * .135, 9.1), (L * .225, 6.4)), '#46445e')
        s.box(x - L * .5, y - 4.4, x + L * .5, y - 4., hexmix(c, '#ffffff', .25))
        for q in (-.31, .31):
            s.disc(x + q * L, y - 1.5, 2., '#14121c')
            s.disc(x + q * L, y - 1.5, .9, '#8a8894')
        if tail:
            s.box(x - f * L * .5, y - 5, x - f * L * .47, y - 3.4, '#ff4030', .9)

    def reflect(s, y, h, k=.6, blur=.8, wave=1.2, tint='#2a3040', a=.35):
        """still or wet ground below line y mirrors what stands above it"""
        n, W = s.n, s.im.width
        up = s.im.crop((0, max(0, round((y - h) * n)), W, round(y * n))).transpose(Image.Transpose.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur(blur * n / 2))
        q = np.asarray(up, np.float32)
        rows = np.arange(q.shape[0])
        dx = (np.sin(rows / n * 3.1) + .6 * np.sin(rows / n * 7.7 + 1.)) * wave * n * (rows / len(rows) + .15)
        q = np.stack([np.roll(q[i], int(dx[i]), 0) for i in rows])
        q = q * (1 - a) + post.rgbf(tint) * 255 * a
        old = np.asarray(s.im.crop((0, round(y * n), W, round(y * n) + q.shape[0])), np.float32)
        q = q[:old.shape[0]]
        s.im.paste(Image.fromarray((old * (1 - k) + q * k).clip(0, 255).astype('uint8')), (0, round(y * n)))
        s.d = ImageDraw.Draw(s.im)

    def done(s, bloom=1., rain=0):
        a = np.asarray(s.im, np.float32) / 255
        for x, y, c in getattr(s, 'halo', []):
            yy, xx = np.ogrid[:a.shape[0], :a.shape[1]]
            d = np.hypot(xx / s.n - x, yy / s.n - y)
            a = a + (1 - a) * post.rgbf(c) * (.55 * np.clip(1 - d / 17, 0, 1) ** 2.4)[..., None]
        for b, k in ((.8, .5), (2.4, .55), (7., .6)):
            g = np.asarray(s.hot.filter(ImageFilter.GaussianBlur(b * s.n)), np.float32) / 255
            a = a + (1 - a) * np.clip(g * k * bloom, 0, 1)
        im = Image.fromarray(post.to8(a))
        if rain:
            d = ImageDraw.Draw(im, 'RGBA')
            for _ in range(rain):
                x, y, q = s.r.uniform(-20, PANO[0]), s.r.uniform(-10, PANO[1]), s.r.uniform(5, 16)
                d.line([(x * s.n, y * s.n), ((x + q * .32) * s.n, (y + q) * s.n)], fill=(214, 232, 244, s.r.randint(26, 80)), width=s.r.choice([1, 1, 2]))
        return im


@art2d.cached
def _view(kind, seed=3):
    """the panoramas behind the windows (see VIEWS); the ground line lies at 118 of 150"""
    if kind == 'street_dusk':                                                    # shops across the street close, lamps come on
        p = _Pano(seed, [(0, '#5866b4'), (26, '#9a86c4'), (52, '#e89aa4'), (78, '#ffb884'), (150, '#ffcf98')])
        p.sky.streaks(4, 60, '#ffd4c4', .5, (3, 14), .5, .25)
        p.sky.glow(250, 84, 190, 60, '#ffc070', .5)
        p.start()
        r = p.r
        p.skyline(66, (4, 34), (9, 26), '#b08cb4', 120, .03)
        p.skyline(74, (0, 24), (12, 30), '#8a6a98', 120, .08)
        x, i = -14., 0
        fronts = ['#9a4c44', '#c08a5e', '#7a5a78', '#b0604a', '#8a6a5a', '#a87a78', '#6a5070']
        shops = [('DELI', '#2f6a5a'), ('HATS', '#8a3040'), ('BAKERY', '#c88a3a'), ('SHOES', '#3a4a8a'), ('RADIO', '#7a3a5a'), ('FLOWERS', '#3a7a4a'), ('TAILOR', '#4a3a5a'), ('KEYS', '#c05a30')]
        while x < 380:
            w, top = r.uniform(34, 58), r.uniform(34, 62)
            c = fronts[i % len(fronts)]
            p.box(x, top, x + w, 118, c)
            p.box(x, top, x + w * .10, 118, hexmix(c, '#ffb070', .25))            # the last sun on the corner
            p.box(x - .8, top - 2.4, x + w + .8, top, hexmix(c, '#f0d8b8', .45))
            p.box(x - .3, top, x + w + .3, top + 1., hexmix(c, '#1a1026', .45))
            p.roofs(x, x + w, top - 2.4, '#5a4058')
            p.panes(x + 1, x + w - 1, top + 3, 97, .38, '#3c3048', cw=7.6, ch=11.6, w=3.7, h=6.6, sill=hexmix(c, '#f0d8b8', .4))
            t, a = shops[i % len(shops)]
            p.box(x, 97, x + w, 118, hexmix(a, '#1a1026', .25))
            p.box(x + 1, 97.6, x + w - 1, 102.4, a)
            p.word(t, x + w / 2, 100.3, 4.4, '#ffe8c0', glow=.25)
            on = r.random() < .8
            p.box(x + 2, 104.6, x + w - 11, 115, '#ffd08a' if on else '#4a3c58', .55 if on else 0)
            for q in range(int((w - 15) / 3.4)):                                  # goods in the window
                p.box(x + 3 + q * 3.4, 115 - r.uniform(2, 6), x + 5.4 + q * 3.4, 115, hexmix(r.choice(['#8a3a30', '#3a5a6a', '#a8843a', '#6a4a7a']), '#3a2030', .3))
            p.box(x + w - 9, 103.6, x + w - 3, 118, hexmix(a, '#1a1026', .5))
            p.box(x + w - 8, 105, x + w - 4, 112, '#ffc878' if on else '#4a4058', .4 if on else 0)
            if r.random() < .6:                                                   # awning
                n = int((w - 11) / 3)
                for q in range(n):
                    p.poly([(x + 1.5 + q * 3, 102.4), (x + 4.5 + q * 3, 102.4), (x + 4.9 + q * 3, 107), (x + 1.9 + q * 3, 107)], '#f0dcc0' if q % 2 else a)
            i += 1
            x += w
        p.box(0, 118, 360, 122, '#8a7484')
        p.box(0, 122, 360, 150, '#5c4e68')
        for y, c in ((122, '#40364c'), (134, '#6a5a72')):
            p.box(0, y, 360, y + .7, c)
        for q in range(14):                                                       # shop light on the pavement
            p.poly([(q * 27 + 3, 118), (q * 27 + 17, 118), (q * 27 + 22, 122), (q * 27 - 1, 122)], '#c89a80')
        for x, c, f in ((52, '#b8433a', 1), (128, '#3a6a8a', -1), (214, '#d0a040', 1), (300, '#4a7a62', -1)):
            p.car(x + r.uniform(-8, 8), 131, c, f=f)
        for x in (20, 98, 176, 254, 332):
            p.lamp(x, 122, 34)
        for x in (74, 232):                                                       # a street tree
            p.line([(x, 122), (x, 100)], '#3a2a34', 1.1)
            for c, k in (('#3a5a48', 0), ('#4a6a4a', -1), ('#6a7a44', -2.4)):
                for _ in range(34):
                    a, q = r.uniform(0, 6.283), 8 * r.random() ** .6
                    p.disc(x + k * .5 + q * math.cos(a), 93 + k + q * .8 * math.sin(a), r.uniform(1.2, 2.6), c)
        return p.done()
    if kind == 'canal_day':                                                       # painted canal houses in the morning sun
        p = _Pano(seed, [(0, '#8cc0e8'), (40, '#bfe0f0'), (80, '#fbf0dc'), (150, '#fbf0dc')])
        p.sky.cloud(70, 40, 90, 24, '#ffffff', '#c8d4e8')
        p.sky.cloud(250, 34, 120, 28, '#ffffff', '#c8d4e8')
        p.start()
        r = p.r
        p.skyline(64, (0, 20), (12, 26), '#b4cfe0', 100)
        x, i = -8., 0
        fronts = ['#e8a05a', '#5aa8a0', '#e8d8b4', '#d87a64', '#7a9ac0', '#e8c060', '#b8889c', '#8ab48a']
        while x < 370:
            w, top = r.uniform(22, 34), r.uniform(30, 52)
            c, m = fronts[i % len(fronts)], x + w / 2
            dark = hexmix(c, '#4a5a78', .55)
            g = r.choice(['step', 'peak', 'bell', 'flat'])
            p.box(x, top, x + w, 100, c)
            if g == 'peak':
                p.poly([(x - .6, top), (x + w + .6, top), (m, top - w * .42)], c)
                p.line([(x - 1, top + .4), (m, top - w * .42), (x + w + 1, top + .4)], '#fff6e6', 1.)
            elif g == 'step':
                for q in range(4):
                    p.box(x + q * w * .12, top - (q + 1) * 3, x + w - q * w * .12, top - q * 3, c)
                    p.box(x + q * w * .12, top - (q + 1) * 3 - .7, x + w - q * w * .12, top - (q + 1) * 3, '#fff6e6')
            elif g == 'bell':
                p.poly([(x, top), (x + w * .16, top - 3), (x + w * .26, top - 9), (m, top - 12), (x + w * .74, top - 9), (x + w * .84, top - 3), (x + w, top)], c)
                p.disc(m, top - 5, 1.7, dark)
            else:
                p.box(x - .7, top - 2, x + w + .7, top, '#fff6e6')
            p.box(x + w * .9, top, x + w, 100, hexmix(c, '#4a5a90', .25))
            p.panes(x + 1, x + w - 2, top + 3, 86, 0, '#4a6078', cw=7.6, ch=11.5, w=3.4, h=6.2, sill='#fff6e6')
            p.box(m - 2.6, 88, m + 2.6, 100, hexmix(r.choice(['#a83a34', '#2a5a5a', '#3a4a7a']), '#101010', .1))
            p.box(x + 2, 89, m - 5, 96, '#4a6078')
            if r.random() < .5:                                                   # washing between two houses
                y = r.uniform(58, 74)
                p.line([(m, y), (m + 14, y + 2.4), (m + 27, y)], '#6a6a78', .3)
                for q in range(5):
                    p.box(m + 4 + q * 4.2, y + 1.6, m + 7 + q * 4.2, y + r.uniform(5, 8), r.choice(['#ffffff', '#e86a5a', '#f0c850', '#6a9ad0']))
            i += 1
            x += w + r.choice([0, 0, 0, 2.])
        p.box(0, 98, 360, 104, '#b8a890')
        for q in range(60):
            p.box(q * 6 + (q % 2) * 2, 100.6, q * 6 + 5.4, 103.6, '#a49482')
        p.box(0, 104, 360, 150, '#5a9aa8')
        p.reflect(104, 60, .62, 1.0, 1.5, '#4a8c9c', .42)
        for q in range(130):
            y = 105 + 45 * r.random() ** 1.3
            x, w = r.uniform(0, 360), (y - 100) * r.uniform(.1, .5)
            p.box(x, y, x + w, y + .35, r.choice(['#e8fbff', '#a8d8dc', '#3a7a8c']))
        for x, c, a in ((60, '#a8433a', '#f0e4cc'), (190, '#2f6a6a', '#e8b84a'), (308, '#d8d0c0', '#c85a4a')):      # market boats
            p.poly([(x - 24, 112), (x + 25, 112), (x + 19, 120), (x - 18, 120)], c)
            p.box(x - 24.6, 111, x + 25.6, 112.4, '#fff2d8')
            for q in (-14, 0, 14):
                p.line([(x + q, 112), (x + q, 100)], '#6a4a38', .6)
            for q in range(10):
                p.poly([(x - 17 + q * 3.4, 98.4), (x - 13.6 + q * 3.4, 98.4), (x - 13 + q * 3.7, 101.6), (x - 17.2 + q * 3.7, 101.6)], a if q % 2 else '#fffaf0')
            for q in range(9):
                p.disc(x - 15 + q * 3.6, 110.4, 1.7, r.choice(['#e85a3a', '#f0b030', '#6aa04a', '#e88ab0']))
        for x in (24, 128, 246, 340):
            p.line([(x, 118), (x, 92)], '#5a4038', 1.2)
            p.line([(x, 97), (x, 92)], '#e8e0d0', 1.3)
        for _ in range(7):
            x, y = r.uniform(0, 360), r.uniform(8, 50)
            p.line([(x - 2.4, y - .9), (x, y), (x + 2.4, y - .9)], '#ffffff', .5)
        return p.done(.5)
    if kind == 'yard_dusk':                                                       # the freight yard and the ironworks behind it
        p = _Pano(seed, [(0, '#6a6a98'), (34, '#a8808c'), (62, '#e89a6a'), (88, '#ffbe78'), (150, '#c8906a')])
        p.sky.streaks(6, 70, '#e8b8a0', .55, (2, 10), .55, .3)
        p.sky.glow(110, 92, 200, 50, '#ffa040', .55)
        p.start()
        r = p.r
        for x, h in ((66, 50), (82, 40), (98, 56), (262, 46), (282, 60)):         # smokestacks and their plumes
            for q in range(46):
                t = q / 45
                p.disc(x + 1.6 + t * 52 + r.gauss(0, 2 + t * 4), 104 - h - 2 - t * 26 + r.gauss(0, 1 + t * 3), 1.6 + t * 6.5, hexmix('#5a4a5c', '#c08a7c', min(1, t * 1.1 + r.uniform(0, .15))))
            p.poly([(x, 112), (x + .7, 104 - h), (x + 3.3, 104 - h), (x + 4, 112)], '#4a3a4a')
            for q in (.0, .1):
                p.box(x + .4, 104 - h + 3 + q * 40, x + 3.6, 104 - h + 5 + q * 40, '#b8584a')
        p.skyline(96, (0, 12), (12, 30), '#7a5a68', 116, .05)
        for x in range(120, 252, 16):                                             # saw-tooth roof of the foundry, furnace light inside
            p.poly([(x, 92), (x, 80), (x + 16, 92)], '#54404e')
            p.poly([(x + .8, 91), (x + .8, 82.4), (x + 3.4, 84.4), (x + 3.4, 91)], '#ff9a48', .8)
        p.box(120, 92, 248, 116, '#4a3846')
        for x in range(124, 246, 9):
            p.box(x, 96, x + 5.6, 104, r.choice(['#ffb050', '#ff8a3a', '#ffc870', '#5a4450']), .5)
            p.box(x + 2.6, 96, x + 3., 104, '#4a3846')
            p.box(x, 99.6, x + 5.6, 100., '#4a3846')
        p.box(30, 62, 33, 116, '#3a3044')                                         # gantry crane
        p.box(4, 58, 60, 61.4, '#3a3044')
        p.line([(4, 58), (32, 48), (60, 58)], '#3a3044', .8)
        for q in range(9):
            p.line([(4 + q * 6.2, 61), (7 + q * 6.2, 58)], '#3a3044', .5)
        p.line([(14, 61), (14, 84)], '#3a3044', .4)
        p.box(11.4, 84, 16.6, 88, '#3a3044')
        p.box(0, 116, 360, 150, '#5a4854')
        for x, c in ((74, '#8a4038'), (112, '#54685a'), (150, '#8a4038'), (188, '#6a5a78'), (300, '#54685a'), (338, '#8a4038')):      # freight cars
            p.box(x - 17, 101, x + 17, 118, c)
            p.box(x - 17, 101, x + 17, 102.4, hexmix(c, '#ffc890', .4))
            for q in range(9):
                p.box(x - 15.6 + q * 3.9, 103, x - 15.1 + q * 3.9, 117, hexmix(c, '#1a1020', .35))
            p.box(x - 5, 103, x + 5, 117.4, hexmix(c, '#1a1020', .25))
            p.word(r.choice(['B&H', 'BHC', '1931', 'IRON', 'CANAL']), x - 11, 109, 3.6, hexmix(c, '#fff0d8', .55))
            for q in (-12, -7, 7, 12):
                p.disc(x + q, 119.4, 1.7, '#241c28')
        for y0, y1 in ((126, 128.4), (136, 140.4)):                               # rails catch the last light
            for q in range(74):
                p.box(q * 5, y0 - .6, q * 5 + 2.6, y1 + 1.4, '#40333e')
            for y in (y0, y1):
                p.box(0, y, 360, y + .55, '#ffc890')
        for x, c in ((44, '#ff4838'), (214, '#58e088'), (256, '#ff4838')):        # signals
            p.line([(x, 126), (x, 96)], '#241c28', .9)
            p.box(x - 1.8, 92, x + 1.8, 100, '#241c28')
            p.disc(x, 97.6 if c != '#ff4838' else 94.4, 1.2, c, 1.)
        for x in (20, 134, 230, 322):
            p.lamp(x, 124, 48, '#ffb060')
        return p.done()
    if kind == 'neon_night':                                                      # wet street under the signs
        p = _Pano(seed, [(0, '#0c1030'), (40, '#1a1a4c'), (86, '#4a2a68'), (150, '#5a3070')])
        p.sky.stars(120, 60)
        p.sky.glow(120, 100, 180, 60, '#ff4a9a', .38)
        p.sky.glow(280, 96, 160, 60, '#3aa8ff', .34)
        p.start()
        r = p.r
        p.skyline(60, (0, 44), (12, 28), '#2a2458', 120, .26, '#e8c890')
        x, i = -10., 0
        signs = [('HOTEL', '#ff4a78', 1), ('BOWL', '#4ae0ff', 0), ('JAZZ', '#ffb040', 0), ('LOANS', '#5aff9a', 1), ('CHOP SUEY', '#ff5a4a', 0), ('24 HRS', '#ffe050', 0), ('BAR', '#ff60c0', 1), ('TAXI', '#ffd040', 0)]
        while x < 380:
            w, top = r.uniform(36, 56), r.uniform(34, 64)
            c = r.choice(['#2a2040', '#241c3a', '#322448', '#1e2040'])
            p.box(x, top, x + w, 118, c)
            p.box(x - .6, top - 2, x + w + .6, top, hexmix(c, '#8a70b0', .3))
            p.roofs(x, x + w, top - 2, '#181430')
            p.panes(x + 1, x + w - 1, top + 3, 94, .30, '#141228', ('#ffc870', '#ffe0a0', '#8ab8ff', '#ff9ac0'), 7.4, 11., 3.4, 5.8)
            t, a, up = signs[i % len(signs)]
            p.box(x, 100, x + w, 118, '#1a1430')
            p.box(x + 2, 104, x + w - 10, 116, hexmix(a, '#fff0e0', .45), .7)
            for q in range(int((w - 14) / 4)):
                p.box(x + 3 + q * 4, 116 - r.uniform(3, 8), x + 5.6 + q * 4, 116, '#2a1a38')
            p.box(x + w - 8, 104, x + w - 3, 118, hexmix(a, '#1a1430', .7), .2)
            p.box(x, 100.6, x + w, 101.4, a, 1.)
            if up:                                                                # a blade sign with letters one below the other
                h = len(t) * 6.2 + 4
                p.box(x + w * .72 - 4, 94 - h, x + w * .72 + 4, 94, '#140f26')
                for q0, q1 in (((-4, 0), (-4, h)), ((4, 0), (4, h)), ((-4, 0), (4, 0)), ((-4, h), (4, h))):
                    p.line([(x + w * .72 + q0[0], 94 - q0[1]), (x + w * .72 + q1[0], 94 - q1[1])], a, .5, 1.)
                p.word(t, x + w * .72, 94 - h + 5, 6.2, hexmix(a, '#ffffff', .45), 'BebasNeue-Regular.ttf', 1., True)
            else:
                p.word(t, x + w / 2, 91.6, min(9.5, w * 1.15 / len(t)), hexmix(a, '#ffffff', .4), r.choice(['Righteous-Regular.ttf', 'Bungee-Regular.ttf', 'BowlbyOne-Regular.ttf']), 1.)
                p.line([(x + w * .2, 98.4), (x + w * .8, 98.4)], a, .5, 1.)
            i += 1
            x += w
        p.box(0, 118, 360, 122, '#3a2c50')
        for x, c, f in ((88, '#5a2a48', 1), (246, '#2a3a68', -1)):
            p.car(x, 131, c, f=f)
        p.box(0, 122, 360, 150, '#1c1834')
        for x in (30, 160, 300):
            p.lamp(x, 122, 38, '#ffd8a0', '#0e0c1c')
        p.reflect(122, 70, .78, 2.2, 1.0, '#141028', .28)
        for x, c, f in ((88, '#6a3050', 1), (246, '#30427a', -1)):
            p.car(x, 131, c, f=f)
        g = p.hot.crop((0, round(52 * p.n), p.im.width, round(122 * p.n))).transpose(Image.Transpose.FLIP_TOP_BOTTOM).resize((p.im.width, round(28 * p.n)))
        p.hot.paste(ImageChops.add(p.hot.crop((0, round(122 * p.n), p.im.width, round(150 * p.n))), g.filter(ImageFilter.GaussianBlur(p.n)).point(lambda v: int(v * .5))), (0, round(122 * p.n)))
        return p.done(1.1, 260)
    if kind == 'storm':                                                           # the harbour in a gale
        p = _Pano(seed, [(0, '#3c4c5c'), (40, '#5c7480'), (76, '#93aaa8'), (100, '#a8b8b0'), (150, '#6a8488')])
        for x, y, w, h in ((40, 34, 130, 36), (160, 24, 150, 34), (290, 38, 140, 40), (100, 58, 150, 26), (240, 62, 140, 22)):
            p.sky.cloud(x, y, w, h, '#8a9ea6', '#3a4654', rim='#b8c8c8', deep='#2c3644', alpha=.95)
        p.start()
        r = p.r
        p.box(0, 96, 360, 150, '#4c6c74')
        p.skyline(97, (0, 9), (16, 40), '#728a90', 98)
        p.poly([(286, 98), (292, 54), (298, 54), (304, 98)], '#c8ccc4')           # lighthouse on the mole
        for y in (62, 74, 86):
            p.poly([(290.8 - (y - 62) * .12, y), (299.2 + (y - 62) * .12, y), (299.9 + (y - 62) * .12, y + 6), (290.1 - (y - 62) * .12, y + 6)], '#a84a42')
        p.box(290.6, 47, 299.4, 54, '#384450')
        p.box(292, 48.4, 298, 53, '#fff0b8', 1.)
        p.poly([(289, 47), (301, 47), (295, 41)], '#a84a42')
        p.halo = [(295, 50.6, '#fff0c0')]
        for sd, q in ((-1, 300), (1, 70)):
            for k in range(6):                                                    # its beam, weaker with every step
                p.h.polygon([(295 * p.n, 50 * p.n), ((295 + sd * q * (6 - k) / 6) * p.n, (50 - q * .07 * (6 - k) / 6) * p.n), ((295 + sd * q * (6 - k) / 6) * p.n, (50 + q * .035 * (6 - k) / 6) * p.n)], fill=hexmix('#0e0e0c', '#50503c', k / 5))
        p.box(250, 97, 360, 102, '#5a666a')
        for _ in range(420):                                                      # broken water, bigger towards us
            t = r.random() ** 1.2
            x, y = r.uniform(0, 360), 98 + 52 * t
            w = 2 + 12 * t
            p.line([(x, y + .7 * t), (x + w * .4, y - .8 * t), (x + w, y + .9 * t)], r.choice(['#e8f2ee', '#8fb0b2', '#38565f', '#2e4a54']), .3 + .6 * t)
        for x, k, c in ((54, 1., '#a8433a'), (106, .8, '#2f5a78'), (168, 1.1, '#d0c8b4'), (222, .85, '#3f6a56')):         # fishing boats at their moorings
            a = r.uniform(-.09, .09)
            t = lambda *q: [(x + k * (u * math.cos(a) - v * math.sin(a)), 112 + k * (u * math.sin(a) + v * math.cos(a))) for u, v in q]
            p.poly(t((-19, -5), (20, -8), (14, 5), (-15, 5)), c)
            p.poly(t((-19, -5.4), (20, -8.4), (20, -7), (-19, -4)), '#f0ece0')
            p.poly(t((-9, -6), (-9, -15), (3, -15), (3, -7)), '#e0dccc')
            p.poly(t((-10, -15), (4, -15), (4, -16.4), (-10, -16.4)), c)
            p.poly(t((-7, -13), (-7, -9), (1, -9), (1, -13)), '#ffd890', .5)
            p.line(t((7, -7), (7, -44)), '#3a3034', .9)
            p.line(t((7, -40), (18, -14)), '#3a3034', .6)
            p.line(t((7, -44), (20, -8)), '#4a4448', .25)
            p.line(t((7, -44), (-18, -6)), '#4a4448', .25)
        for x in range(-4, 364, 21):                                              # the pier
            p.box(x, 118, x + 2.6, 150, '#3a3236')
        p.box(0, 116, 360, 121, '#5a4c48')
        for q in range(72):
            p.box(q * 5, 116, q * 5 + .5, 121, '#3a3034')
        return p.done(.9, 700)
    if kind == 'airshaft':                                                        # the wall across the yard, an arm's length away
        p = _Pano(seed, [(0, '#5a4a62'), (150, '#4a3c56')])
        p.start()
        r = p.r
        for j in range(60):
            for i in range(-1, 62):
                c = hexmix(r.choice(['#7a4a50', '#6c4250', '#84545a', '#5e3c4c']), '#3a3258', .28 + .3 * j / 60)
                p.box(i * 6 + (j % 2) * 3 + .25, j * 2.5 + .2, i * 6 + 5.8 + (j % 2) * 3, j * 2.5 + 2.35, c)
        for k, (x, y) in enumerate([(x, y) for y in (8, 62, 116) for x in range(14, 350, 46)]):
            x += r.uniform(-4, 4)
            on = r.random() < .34
            p.box(x - 2, y - 2.6, x + 20, y, '#8a7a88')
            p.box(x - 2, y + 32, x + 20, y + 35, '#8a7a88')
            p.box(x, y, x + 18, y + 32, '#c8b8b0')
            p.box(x + 1.4, y + 1.4, x + 16.6, y + 30.6, '#ffc870' if on else '#2a2440', .5 if on else 0)
            if on:                                                                # somebody is at home
                for q in range(4):
                    p.poly([(x + 1.4, y + 1.4), (x + 6 - q * .4, y + 1.4), (x + 3, y + 30.6), (x + 1.4, y + 30.6)], '#c86a5a')
                    p.poly([(x + 16.6, y + 1.4), (x + 12 + q * .4, y + 1.4), (x + 15, y + 30.6), (x + 16.6, y + 30.6)], '#c86a5a')
                q = r.choice(['man', 'cat', 'lamp', 'none', 'plant'])
                if q == 'man':
                    p.disc(x + 9, y + 20, 2.6, '#5a3a3a')
                    p.poly([(x + 5, y + 30.6), (x + 6.4, y + 23.4), (x + 11.6, y + 23.4), (x + 13, y + 30.6)], '#5a3a3a')
                elif q == 'cat':
                    p.disc(x + 6, y + 27.6, 2.4, '#3a2a34', ry=3.2)
                    p.disc(x + 6, y + 22.8, 1.7, '#3a2a34')
                    p.poly([(x + 4.4, y + 22.4), (x + 4.7, y + 19.8), (x + 6, y + 21.4), (x + 7.3, y + 19.8), (x + 7.6, y + 22.4)], '#3a2a34')
                elif q == 'lamp':
                    p.poly([(x + 7.4, y + 18), (x + 11.6, y + 18), (x + 13.4, y + 23), (x + 5.6, y + 23)], '#fff4d0', 1.)
                    p.box(x + 9, y + 23, x + 10, y + 30.6, '#5a3a3a')
                elif q == 'plant':
                    for _ in range(26):
                        p.disc(x + r.gauss(9, 2.4), y + 24 + r.gauss(0, 2), r.uniform(.6, 1.3), r.choice(['#3a5a3a', '#4a6a3a']))
                    p.poly([(x + 6.6, y + 27), (x + 11.4, y + 27), (x + 10.6, y + 30.6), (x + 7.4, y + 30.6)], '#8a4a3a')
            p.box(x + 8.6, y + 1.4, x + 9.4, y + 30.6, '#c8b8b0')
            p.box(x + 1.4, y + 15, x + 16.6, y + 16.4, '#c8b8b0')
        for y in (52, 106):                                                       # washing lines
            sag = lambda x: y + 6 * (1 - ((x % 120) / 60 - 1) ** 2)
            p.line([(q * 4, sag(q * 4)) for q in range(91)], '#241c30', .35)
            for q in range(26):
                x = 10 + q * 13.4
                if r.random() < .55:
                    c = hexmix(r.choice(['#e8e0d8', '#8aa8d0', '#d07a6a', '#d8c070']), '#4a3c68', .3)
                    w, t = r.uniform(4, 8), sag(x + 3) + .2
                    if r.random() < .4:                                           # a shirt
                        p.poly([(x, t), (x + 9, t), (x + 11, t + 5), (x + 9, t + 6), (x + 8, t + 4), (x + 8, t + 12), (x + 1, t + 12), (x + 1, t + 4), (x, t + 6), (x - 2, t + 5)], c)
                    else:
                        p.box(x, t, x + w, t + r.uniform(8, 15), c)
        for x in (44, 228):
            p.box(x, 0, x + 3, 150, '#4a4258')
            for y in range(6, 150, 26):
                p.box(x - .7, y, x + 3.7, y + 2, '#5c5470')
        return p.done()
    raise KeyError(kind)


@art2d.cached
def _across(kind, v=1):
    """what really stands across the street; the title picture and the foreground of both streets know it. kettle_rosie: No. 50 with its sign ROOMS, the
    wagon with the suitcases. kettle_spoon: No. 36, where they sleep in the light of the diner's sign. brickrow: the odd side of the lane, Mara's tow truck,
    a hen from the roof next door. x = the screen units of the window (brickrow: minus 360), the ground is line 118 as in _view"""
    p = _Pano(11, [(0, '#5866b4'), (30, '#9a86c4'), (54, '#e89aa4'), (76, '#ffb884'), (150, '#ffcf98')])
    p.sky.streaks(20, 74, '#ffe0cc', .55, (3, 14), .5, .25)
    p.sky.glow(150, 84, 190, 60, '#ffc070', .45)
    p.start()
    r, SOOT, DUSK = p.r, '#17101f', '#2a2146'
    p.skyline(72, (2, 22), (9, 26), '#c096b0', 120, .04)
    p.skyline(78, (0, 16), (12, 30), '#93709a', 120, .10)

    def shade_(c, y, top, k=.40):
        """warm where the last light still reaches a front, blue at its foot"""
        t = min(max((y - top) / (118 - top), 0), 1)
        return hexmix(hexmix(c, '#ffb070', .22 * (1 - t) ** 2), DUSK, .04 + k * t)

    def bricks(x0, y0, x1, y1, c, top):
        n = max(2, round((y1 - y0) / 1.17))
        for j in range(n):
            a, b = y0 + (y1 - y0) * j / n, y0 + (y1 - y0) * (j + 1) / n
            q = shade_(c, a, top)
            p.box(x0, a, x1, b, q)
            for _ in range(round((x1 - x0) / 8)):
                u = r.uniform(x0, x1 - 2.)
                p.box(u, a, u + 2., b, hexmix(q, r.choice(('#ffcf9c', SOOT, SOOT)), .13))
            p.box(x0, b - .17, x1, b, hexmix(q, SOOT, .30))

    def sash(x, y, w, h, lit=None, trim='#c8b498', who='', top=60.):
        """window: x = middle, y = upper edge of the glass"""
        x0, x1, tr = x - w / 2, x + w / 2, shade_(trim, y, top, .34)
        p.box(x0 - .8, y - 1.6, x1 + .8, y - .2, tr)
        p.box(x0 - .9, y + h, x1 + .9, y + h + .9, tr)
        p.box(x0 - .35, y - .2, x1 + .35, y + h, hexmix(tr, SOOT, .62))
        if lit:
            p.box(x0, y, x1, y + h, lit, .55)
            p.box(x0, y, x0 + w * .20, y + h, hexmix(lit, '#b0503c', .45))                    # drawn curtains
            p.box(x1 - w * .20, y, x1, y + h, hexmix(lit, '#b0503c', .45))
        else:
            p.box(x0, y, x1, y + h, '#2b2742')
            p.poly([(x0, y + h * .5), (x1, y + h * .06), (x1, y + h * .40), (x0, y + h * .84)], '#524c70')
            if r.random() < .5:
                p.box(x0, y, x1, y + h * r.choice((.3, .45)), hexmix('#c8b8a8', DUSK, .45))
        if who == 'person':
            p.disc(x + .3, y + h * .60, 1.05, '#3a2230')
            p.poly([(x - 1.5, y + h), (x - 1.1, y + h * .76), (x + 1.7, y + h * .76), (x + 2.1, y + h)], '#3a2230')
        elif who == 'plant':
            for _ in range(16):
                p.disc(x + r.gauss(0, 1.0), y + h - 1.6 + r.gauss(0, .8), .6, r.choice(('#3f5a34', '#56743c')))
        elif who == 'cat':
            p.disc(x, y + h - 1.1, 1.2, '#1c1420', ry=1.4)
            p.disc(x + .5, y + h - 2.9, .8, '#1c1420')
            p.poly([(x - .25, y + h - 3.2), (x - .1, y + h - 4.3), (x + .5, y + h - 3.6), (x + 1.1, y + h - 4.3), (x + 1.25, y + h - 3.2)], '#1c1420')
        p.box(x0, y + h * .5 - .2, x1, y + h * .5 + .2, hexmix(tr, SOOT, .5))
        p.box(x - .12, y, x + .12, y + h * .5, hexmix(tr, SOOT, .5))

    def door(x, y, c, no, top, steps=5, w=4.6):
        """a house door, its light, its steps with two rails; y = the upper edge of the frame"""
        foot = 118 - steps
        p.box(x - w / 2 - 1, y, x + w / 2 + 1, foot, shade_('#c8b498', y, top, .30))
        p.box(x - w / 2, y + 1.2, x + w / 2, y + 3., '#ffd488', .8)
        p.box(x - w / 2, y + 3.4, x + w / 2, foot, c)
        for a in (y + 4.4, y + 4.4 + (foot - y - 4.4) * .52):
            for q in (-1, 1):
                p.box(x + q * w * .25 - .75, a, x + q * w * .25 + .75, a + (foot - y - 5) * .36, hexmix(c, SOOT, .34))
        p.disc(x + w * .38, y + 9.2, .32, '#f0c060')
        for k in range(steps):
            q = shade_('#cdbba2', foot + k, top, .30)
            p.box(x - 3.9, foot + k, x + 3.9, foot + k + 1, q)
            p.box(x - 3.9, foot + k, x + 3.9, foot + k + .28, hexmix(q, '#ffffff', .22))
        for q in (-1, 1) if steps > 3 else ():
            p.line([(x + q * 4.1, 118.4), (x + q * 4.1, 112.8), (x + q * 3.3, foot - 5.2), (x + q * 3.3, foot)], SOOT, .42)
        if no:
            p.word(no, x, y - 1.5, 2.9, '#ffe0a0')

    def cornice(x, w, top, trim):
        p.box(x - .9, top - 3.4, x + w + .9, top - 1.2, shade_(trim, top, top))
        p.box(x - .9, top - 3.4, x + w + .9, top - 2.9, hexmix(trim, '#ffd0a0', .5))
        p.box(x - .3, top - 1.2, x + w + .3, top + .5, hexmix(trim, SOOT, .55))
        for q in range(int(w / 4.2)):
            p.box(x + 1.6 + q * 4.2, top - 1.2, x + 2.7 + q * 4.2, top + 1.7, shade_(trim, top + 4, top))

    def stack(x, y, n=3, c='#8a5048'):
        p.box(x, y - 5, x + n * 1.7 + .8, y, c)
        p.box(x, y - 5, x + .8, y, hexmix(c, '#ffb070', .5))
        p.box(x - .4, y - 5.8, x + n * 1.7 + 1.2, y - 4.9, hexmix(c, SOOT, .3))
        for k in range(n):
            p.box(x + .7 + k * 1.7, y - 8, x + 1.8 + k * 1.7, y - 5.8, '#c07850')

    def house(x, w, top, c, n, at, no, lits=(), who={}, trim='#c8b498', dc='#3a4a5a', up=13.4):
        """a brownstone of Kettle Street: cellar, parlour floor behind a stoop, one floor on the other, cornice"""
        cell = w / n
        bricks(x, top, x + w, 118, c, top)
        p.box(x, 112.6, x + w, 118, shade_(hexmix(c, SOOT, .30), 114, top))
        for y in (95., 112.):
            p.box(x, y, x + w, y + 1.1, shade_(trim, y, top, .34))
        for i in range(n):
            m, j = x + cell * (i + .5), 0
            if i == at:
                door(m, 98.4, dc, no, top)
            else:
                sash(m, 99.4, 5., 10.6, ('#ffcf80' if (i, 0) in lits else None), trim, who.get((i, 0), ''), top)
                p.box(m - 2.2, 114., m + 2.2, 116.8, '#e8a855' if (i, -1) in lits else '#1d1728', .4 if (i, -1) in lits else 0)
            y = 95. - up + 2.2
            while y > top + 1.8:
                j += 1
                sash(m, y, 4.4, 8.2, (r.choice(('#ffd488', '#ffc070', '#ffe2ae')) if (i, j) in lits else None), trim, who.get((i, j), ''), top)
                y -= up
        p.box(x, top, x + .9, 112, hexmix(shade_(c, top, top), '#ffb468', .45))                 # the last sun on the corner
        cornice(x, w, top, trim)

    def lantern(x, y=121.):
        p.line([(x, y), (x, y - 19)], SOOT, .8)
        p.box(x - .9, y - 2.4, x + .9, y, SOOT)
        p.poly([(x - 1.1, y - 19), (x + 1.1, y - 19), (x + 1.7, y - 23), (x - 1.7, y - 23)], '#fff0c0', 1.)
        p.poly([(x - 2.1, y - 23), (x + 2.1, y - 23), (x, y - 25)], SOOT)
        s_ = getattr(p, 'halo', [])
        p.halo = s_ + [(x, y - 21, '#ffc870')]

    def tree(x, y, k=9.):
        p.line([(x, 121), (x + .3, y + 4)], '#35242c', 1.3)
        for q in (-1, 1):
            p.line([(x + .2, y + 8), (x + q * k * .5, y)], '#35242c', .7)
        for c, dy, m in (('#4a4a34', 1.6, 70), ('#6e6638', 0, 60), ('#a8843e', -1.8, 34)):
            for _ in range(m):
                a, q = r.uniform(0, 6.283), k * r.random() ** .55
                p.disc(x + q * math.cos(a), y + dy + q * .74 * math.sin(a), r.uniform(.7, 1.6), c)

    def street(y=118.):
        p.box(0, y, 360, y + 3.2, '#7c6880')
        p.box(0, y, 360, y + .4, '#54465e')
        p.box(0, y + 3.2, 360, y + 4., '#3c3248')
        p.box(0, y + 4., 360, 150, '#54475f')

    def car(x, y, c, L=27, f=1, wagon=False):
        """parked at the other kerb: body, roof, glass that mirrors the sky, chrome"""
        t = lambda *q: [(x + f * a * L, y - b) for a, b in q]
        p.poly([(x - L * .52, y + .5), (x + L * .52, y + .5), (x + L * .47, y - 1.2), (x - L * .47, y - 1.2)], '#2a2236')
        p.poly(t((-.5, 1.6), (-.5, 5.6), (-.47, 6.6), (.24, 6.8), (.46, 6.), (.5, 4.8), (.5, 1.6)), c)
        rear = -.47 if wagon else -.27
        p.poly(t((rear - .02, 6.5), (rear + .06, 10.6), (.11, 10.6), (.25, 6.6)), c)
        p.poly(t((rear + .05, 6.9), (rear + .10, 9.8), (-.09, 9.8), (-.09, 6.9)), '#8a7a9c')
        p.poly(t((-.07, 6.9), (-.07, 9.8), (.095, 9.8), (.205, 6.9)), '#a48ca4')
        if wagon:
            p.poly(t((-.21, 6.9), (-.21, 10.), (-.19, 10.), (-.19, 6.9)), c)
            p.poly(t((-.49, 3.), (-.49, 5.2), (.44, 5.), (.44, 3.)), '#8a5c3a')
        p.poly(t((-.5, 6.3), (-.47, 6.8), (.24, 7.), (.46, 6.2), (.46, 5.8), (.24, 6.5), (-.47, 6.3)), hexmix(c, '#ffc8a0', .45))
        p.poly(t((-.52, 2.3), (-.52, 3.1), (.52, 3.1), (.52, 2.3)), '#c8bcc4')
        for q in (-.30, .30):
            p.disc(x + f * q * L, y - 1.7, 2.25, '#15111c')
            p.disc(x + f * q * L, y - 1.7, 1.05, '#a8a2b0')
        p.poly(t((-.5, 4.2), (-.5, 5.6), (-.475, 5.6), (-.475, 4.2)), '#ff4a34', .8)

    if kind == 'kettle_rosie':                                                     # looking south from No. 41: east is on the left
        house(-30, 42, 76, '#7a5a48', 3, 1, '52', ((0, 1),))
        house(12.4, 39, 63, '#8c4c40', 3, 0, '50', ((1, 1), (2, 0), (2, 2), (1, -1)), {(1, 1): 'person', (2, 2): 'plant'}, dc='#5a2a30')
        house(51.8, 35, 77, '#7c5450', 3, 1, '48', ((0, 0), (2, 1)), {(0, 0): 'cat'}, trim='#b49c86', dc='#2f5a4c')
        house(87.2, 44, 63, '#90584a', 4, 0, '46', ((1, 1), (2, 0), (3, 2)), {(2, 0): 'person'}, dc='#3a4a6a')
        house(131.6, 40, 72, '#74483a', 3, 1, '44', ((0, 1),))
        x, y = 63, 73.6                                                            # a water tower and an aerial over the low house
        p.poly([(x - 5, y - 9.4), (x + 5, y - 9.4), (x, y - 13.4)], '#6e4450')
        p.box(x - 4.4, y - 9.6, x + 4.4, y - 2.6, '#8a5650')
        p.box(x - 4.4, y - 9.6, x - 2.8, y - 2.6, '#d08a62')
        for q in (-3.4, 0, 3.4):
            p.line([(x + q, y - 2.6), (x + q, y)], SOOT, .6)
        stack(77, 73.6)
        for q in range(3):                                                         # iron stairs of No. 46
            a = 94.8 - q * 13.4
            p.box(97, a - .5, 121, a + .4, SOOT)
            for u in range(9):
                p.line([(97 + u * 3, a - 4.4), (97 + u * 3, a)], SOOT, .28)
            p.line([(97, a - 4.4), (121, a - 4.4)], SOOT, .4)
            p.line([(103 + 10 * (q % 2), a), (113 - 10 * (q % 2), a + 13)], SOOT, .8)
        # the sign of No. 50, as in the title picture
        p.line([(39.5, 77.4), (46, 77.4)], SOOT, .6)                               # under the sash bar of the window, so that one can read it
        p.box(39.4, 78.2, 46.2, 102.8, '#2c1a28')
        p.word('ROOMS', 42.8, 81., 4.9, '#ff6a56', glow=1., up=True)
        street()
        lantern(20)
        car(33, 124.6, '#4a5a72', 29, 1, True)
        for a, w, h, c in ((26, 6.4, 3.2, '#a8703e'), (33, 5.2, 2.6, '#7a3a3a'), (27, 5., 2.4, '#d0a860')):
            q = 114. if c != '#d0a860' else 110.8
            p.box(a, q - h, a + w, q, c)
            p.box(a + w * .2, q - h, a + w * .28, q, SOOT)
            p.box(a + w * .72, q - h, a + w * .8, q, SOOT)
            p.box(a + w * .4, q - h - .7, a + w * .6, q - h, SOOT)
        car(76, 124.8, '#a08848', 27, -1)
        tree(110, 88, 10)
    elif kind == 'kettle_spoon':                                                   # looking south from No. 37
        house(4, 37, 70, '#74483a', 3, 1, '38', ((0, 1), (2, 0)), trim='#b49c86')
        house(41.4, 45, 62, '#a8584e', 4, 3, '36', ((0, 0), (1, 0), (2, 2)), {(0, 0): 'person', (2, 2): 'person'}, dc='#2e4a5a')
        house(86.8, 39, 78, '#7a5c50', 3, 0, '34', ((1, 1), (2, 0)), {(1, 1): 'plant', (2, 0): 'cat'}, trim='#b8a088', dc='#7a3034')
        house(126.2, 44, 63, '#8a4c44', 4, 2, '32', ((0, 0), (1, 1), (3, 1)), {(1, 1): 'person'}, dc='#3a5a4a')
        x, y = 114, 74.8
        p.poly([(x - 5, y - 9.4), (x + 5, y - 9.4), (x, y - 13.4)], '#6e4450')
        p.box(x - 4.4, y - 9.6, x + 4.4, y - 2.6, '#8a5650')
        p.box(x - 4.4, y - 9.6, x - 2.8, y - 2.6, '#d08a62')
        for q in (-3.4, 0, 3.4):
            p.line([(x + q, y - 2.6), (x + q, y)], SOOT, .6)
        stack(91, 74.8, 2)
        # the big sign shines on No. 36 all night: a bed sheet, and what is written on it
        p.h.rectangle([round(q * p.n) for q in (41.4, 62, 86.4, 92)], fill='#38140f')
        p.poly([(55.4, 78.6), (79.2, 78.2), (79.6, 92.), (67, 92.7), (55.8, 91.8)], '#f2e8dc')
        for q in (61, 67.4, 73.6):
            p.line([(q, 78.6), (q + .3, 92)], '#d8c8bc', .35)
        for q in (55.8, 78.8):
            p.disc(q, 78.7, .5, SOOT)
        p.word('WE SLEEP', 67.4, 82.4, 5.4, '#7a2430')
        p.word('HERE, DOT', 67.4, 88.2, 5.4, '#7a2430')
        street()
        lantern(126.4)
        p.line([(112.9, 121), (112.9, 98)], '#3a3550', .8)                         # the stop for the way back
        p.box(109.3, 96, 116.5, 101.6, '#2f5aa0')
        p.word('BUS', 112.9, 99., 4.8, '#f4efe4')
        car(68, 124.8, '#b0403a', 28, 1)
        car(144, 124.8, '#4f7a62', 26, -1)
    else:                                                                          # the odd side of Brickrow Lane
        def cottage(x, w, eave, ridge, c, no, dc, at, lits, who='', bill=''):
            bricks(x, eave, x + w, 118, c, eave - 12)
            n = max(4, round((eave - ridge) / 1.3))
            for j in range(n):                                                     # slates: the only thing the sun still finds
                a = ridge + (eave - ridge) * j / n
                q = hexmix('#8a7a94', '#ffae70', .52 * (1 - j / n) ** 1.4)
                p.box(x - .7, a, x + w + .7, a + (eave - ridge) / n, q)
                p.box(x - .7, a + (eave - ridge) / n - .25, x + w + .7, a + (eave - ridge) / n, hexmix(q, SOOT, .35))
            p.box(x - .9, ridge - .6, x + w + .9, ridge + .3, '#ffc890')
            p.box(x - .9, eave - .3, x + w + .9, eave + .9, '#2e2438')
            m, o = x + w * at, x + w * (1.08 - at)
            for q in (.27, .73):
                sash(x + w * q, eave + 3., 4.6, 7.6, '#ffd488' if (q > .5) == lits else None, '#d8c8a8', '', eave - 12)
            p.box(x, 102.2, x + w, 103., shade_('#d8c8a8', 102, eave - 12))
            door(m, 104.2, dc, no, eave - 12, 2, 4.8)
            sash(o, 105.4, 7.4, 8., '#ffc870', '#d8c8a8', who, eave - 12)
            p.box(m + 3.8, 106.4, m + 7.6, 109.4, '#f4f2ee')                       # the company's offer, and the answer
            p.box(m + 4.3, 107., m + 7.1, 107.4, '#8a94a4')
            p.line([(m + 3.9, 109.2), (m + 7.5, 106.7)], '#d03028', .7)
        cottage(50, 36, 83, 68, '#a85842', '3', '#3a7a4a', .28, True)
        cottage(86.4, 35, 87, 72, '#c8b088', '5', '#a83a34', .72, False, 'plant')
        cottage(121.8, 37, 82, 66, '#5f8a88', '7', '#5a3050', .28, True, 'cat')
        cottage(159.2, 37, 87, 72, '#a05048', '9', '#4a5a9a', .72, False, 'person')
        cottage(196.6, 36, 83, 68, '#b8683e', '11', '#2f6a5a', .28, True)
        cottage(233, 38, 88, 73, '#8a5a68', '13', '#d09a3a', .72, False)
        for x, y, n in ((82, 72, 3), (118.4, 71, 2), (155, 70, 4), (193, 72, 2), (229, 71, 3)):
            stack(x, y, n, '#96564a')
        x, y = 138, 65.6                                                           # Mrs. Alvarez has seven hens, and one of them travels
        p.disc(x, y - 2.3, 2.5, '#c8743a', ry=1.9)
        p.poly([(x - 1.6, y - 3), (x - 4.2, y - 5.8), (x - 2.4, y - 1.4)], '#a85a2c')
        p.poly([(x + 1., y - 3), (x + 2.2, y - 6.2), (x + 3.4, y - 5.2), (x + 2.6, y - 2)], '#c8743a')
        p.disc(x + 2.8, y - 6., .5, '#e03a30')
        p.poly([(x + 3.3, y - 5.6), (x + 4.5, y - 5.1), (x + 3.3, y - 4.8)], '#f0b840')
        for q in (-.5, .7):
            p.line([(x + q, y - .8), (x + q, y + .4)], '#f0b840', .4)
        street()
        lantern(104)
        for k in range(9):                                                         # Miss Tuttle has been across with her wool
            p.box(103.1, 120. - k * 1.5, 104.9, 121.5 - k * 1.5, ('#c8485a', '#e8b84a', '#4a8a9a', '#e8dcc8')[k % 4])
        # the tow truck, home between two jobs
        X0, Y0, C, O = 166, 125.4, '#3f8a92', '#d8a03c'
        t = lambda *q: [(X0 + a, Y0 - b) for a, b in q]
        p.poly(t((-20, -.6), (21, -.6), (19, 1.4), (-18, 1.4)), '#2a2236')
        p.poly(t((-18, 3.4), (-18, 6.6), (3, 6.6), (3, 3.4)), '#33424c')
        p.poly(t((2, 2.6), (2, 14.4), (3.6, 15.6), (9.6, 15.6), (12.6, 9.8), (18.4, 8.8), (19.6, 7.2), (19.6, 2.6)), C)
        p.poly(t((3.4, 9.8), (3.4, 13.8), (9., 13.8), (11., 9.8)), '#a48ca4')
        p.poly(t((2, 14.4), (3.6, 15.6), (9.6, 15.6), (10., 14.8), (3.6, 14.8)), hexmix(C, '#ffd0a0', .5))
        p.poly(t((-18.4, 6.4), (-17, 8.4), (-7, 8.4), (-6, 6.4)), O)
        p.line(t((-3, 6.4), (-13, 19.6)), O, 1.3)
        p.line(t((-3, 14), (-9.4, 14.6), (-13, 19.6)), SOOT, .5)
        p.line(t((-13, 19.4), (-13, 11.6)), SOOT, .35)
        p.disc(X0 - 13, Y0 - 11., .8, SOOT)
        p.box(X0 + 5., Y0 - 17., X0 + 7.6, Y0 - 15.6, '#ffb040', .7)
        p.word('QUINN', X0 + 7.4, Y0 - 6.4, 3.8, '#f4e6c4')
        for q in (-12, 14):
            p.disc(X0 + q, Y0 - 2.5, 3.2, '#15111c')
            p.disc(X0 + q, Y0 - 2.5, 1.5, '#b8b2bc')
        # the washing comes across from over there: the nearer, the larger
        a, b = (232, 83), (196, 40)
        p.line([(a[0] + (b[0] - a[0]) * q / 12, a[1] + (b[1] - a[1]) * q / 12 + 9 * q / 12 * (1 - q / 12)) for q in range(13)], SOOT, .4)
        for k, (what, c) in enumerate((('sock', '#c8485a'), ('sock', '#e8b84a'), ('sock', '#4a8a9a'), ('shirt', '#8ab08a'), ('towel', '#ece6ee'), ('shirt', '#c86a8a'))):
            q = .10 + k * .145
            x, y, m = a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q + 9 * q * (1 - q), .62 + .75 * q
            f = lambda *z: [(x + u * m, y + w_ * m) for u, w_ in z]
            if what == 'sock':
                p.poly(f((-1, 0), (1, 0), (1.1, 4), (3, 5), (2.6, 6.4), (-.6, 6), (-1, 4)), c)
                p.poly(f((-1, .8), (1, .8), (1, 1.8), (-1, 1.8)), '#f4ead8')
            elif what == 'shirt':
                p.poly(f((-2.6, 0), (2.6, 0), (4.4, 3), (3, 4), (2.4, 3), (2.4, 8.4), (-2.4, 8.4), (-2.4, 3), (-3, 4), (-4.4, 3)), c)
            else:
                p.poly(f((-2.6, 0), (2.6, 0), (2.6, 7.6), (-2.6, 7.6)), c)
                p.poly(f((-2.6, 5.6), (2.6, 5.6), (2.6, 6.4), (-2.6, 6.4)), '#a888b8')
    return p.done()


# ================================================================================================= windows
_KEYS = dict(zip(VIEWS, range(9)), **dict.fromkeys(ACROSS, 0))


def view(kind, xa, xb, z0, z1, d=2.2, horizon=None, glow=None, shift=0., name='view noink flat'):
    """the painted city (one of VIEWS) behind an opening of the wall (metres), hung d metres behind it so that exactly the
    opening is filled. horizon = screen line of the street outside. Continues from window to window"""
    p = _across(kind) if kind in ACROSS else _view(kind)
    W, H, n = PANO
    ya, yb = SY(z1, 0) - 6, SY(z0, 0) + 4                                         # the screen lines that can be seen through the hole
    hz = SY(z0, 0) - (SY(z0, 0) - SY(z1, 0)) * (1 - VIEWS[kind]['hz']) if horizon is None else horizon
    ua, ub = U(xa) - 6, U(xb) + 6
    top = min(max(118 - (hz - ya), 0), H - (yb - ya)) if yb - ya < H else 0
    left = (ua + shift + 37 * _KEYS[kind]) % W
    left = min(left, W - (ub - ua)) if ub - ua < W else 0
    q = lambda v, a: min(max(v / a, 0), 1)
    uv = q(left, W), q(left + ub - ua, W), 1 - q(top + yb - ya, H), 1 - q(top, H)
    return _pane(p, X(ua), X(ub), Z(yb, d), Z(ya, d), d, uv, glow or VIEWS[kind]['g'], name=name)


@art2d.cached
def _drops(i, w, h, seed):
    """rain on a pane: beads that sit still and tracks that run down; four phases"""
    r = random.Random(seed)
    im = Image.new('RGBA', (w, h))
    d = ImageDraw.Draw(im)
    for _ in range(int(w * h / 420)):
        x, y, q = r.uniform(0, w), r.uniform(0, h), r.uniform(.8, 2.4)
        d.ellipse((x - q, y - q, x + q, y + q * 1.2), fill=(20, 30, 44, 90))
        d.ellipse((x - q * .8, y - q, x + q * .5, y + q * .3), fill=(236, 246, 255, 150))
    for k in range(int(w / 22)):
        x, y0, v = r.uniform(0, w), r.uniform(-h * .4, h), h * r.uniform(.25, .5)
        y1 = (y0 + v * i / 4 + h * .2) % (h * 1.4) - h * .2
        pts = [(x + 2.4 * math.sin(t * 1.9 + k), y1 - v * .8 + v * .8 * t / 8) for t in range(9)]
        d.line(pts, fill=(220, 236, 248, 70), width=2)
        d.ellipse((pts[-1][0] - 2.4, pts[-1][1] - 2.6, pts[-1][0] + 2.4, pts[-1][1] + 3.4), fill=(240, 250, 255, 190))
    return im


def _glazing(g, x0, x1, z0, z1, y, style, cols, rows, fm, t=.05):
    """sash bars of one window; y = depth of their front"""
    for a, b, c, e in ((x0, x0 + t, z0, z1), (x1 - t, x1, z0, z1), (x0, x1, z1 - t, z1), (x0, x1, z0, z0 + t * 1.3)):
        g.box(a, b, y, y + .05, c, e, fm)
    w, h = x1 - x0, z1 - z0
    if style == 'sash':                                                           # two sashes, the lower one in front
        m = z0 + h * .5
        g.box(x0, x1, y - .02, y + .05, m - .035, m + .035, fm)
        for i in range(1, cols):
            x = x0 + w * i / cols
            g.box(x - .014, x + .014, y + .01, y + .04, m, z1, fm)
        if cols > 2:
            for i in range(1, cols):
                x = x0 + w * i / cols
                g.box(x - .014, x + .014, y + .01, y + .04, z0, m, fm)
    elif style == 'shop':                                                         # large panes below, narrow lights above
        m = z1 - min(.55, h * .24)
        g.box(x0, x1, y - .015, y + .05, m - .03, m + .03, fm)
        for i in range(1, cols):
            x = x0 + w * i / cols
            g.box(x - .032, x + .032, y - .015, y + .05, z0, z1, fm)
        for i in range(1, cols * 2):
            x = x0 + w * i / cols / 2
            g.box(x - .014, x + .014, y + .01, y + .04, m, z1, fm)
    else:                                                                         # steel or wooden grid
        k = .016 if style == 'steel' else .022
        for i in range(1, cols):
            x = x0 + w * i / cols
            g.box(x - k, x + k, y + .005, y + .045, z0, z1, fm)
        for j in range(1, rows):
            z = z0 + h * j / rows
            g.box(x0, x1, y + .005, y + .045, z - k, z + k, fm)


def _wetpane(K, name, x0, x1, z0, z1, y):
    """rain that runs down a window (four pictures in turn)"""
    k = 150
    w, h, sd = int((x1 - x0) * k), int((z1 - z0) * k), R().randrange(99)
    cards = [card(_drops(i, w, h, sd), (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0, y=y + i * .001, rough=.2, glow=.5, name='rain noink') for i in range(4)]

    def show(i):
        for j, o in enumerate(cards):
            o.hide_render = j != i
    K.anim('rain_' + name, (U(x0), U(x1), SY(z1, y), SY(z0, y)), 4, 5, show)


def _eye(h, y):
    """how high one can see into the room behind an opening at depth y (the upper edge of the hole cuts off the rest)"""
    return h.z1 - .4 - TT * (y - h.y0 + .3)


def _junk(q, x, y, z, yb, r):
    """one piece of clutter for a gallery, its left side at x; returns its width"""
    g = G('junk ' + q)
    w = 1.
    if q == 'crates':
        w = r.uniform(.6, .8)
        zz = z
        for k in range(r.randint(2, 3)):
            h, e = r.uniform(.34, .46), r.uniform(0, .08)
            g.box(x + e, x + w - e, y, y + .5, zz, zz + h, wood(r.choice(['#a8804e', '#8a6a48', '#987048']), .5, .8, .6))
            for t in (.14, .5, .86):
                g.box(x + e - .01, x + w - e + .01, y - .02, y, zz + h * t - .04, zz + h * t + .04, wood('#b08a58', .5, .8, .6))
            for t in (x + e + .04, x + w - e - .04):
                g.box(t - .035, t + .035, y - .035, y - .02, zz, zz + h, wood('#a07a4c', .5, .8, .6, along='z'))
            zz += h + .005
    elif q == 'trunk':
        w, c = .95, r.choice(['#3a5a6a', '#6a3a30', '#4a5a3a'])
        g.box(x, x + w, y, y + .5, z, z + .42, flat(c, .6))
        g.prism([(y, z + .42), (y + .5, z + .42), (y + .46, z + .52), (y + .25, z + .57), (y + .04, z + .52)], x, x + w, flat(shade(c, .04), .6))
        for t in (0, w / 2 - .03, w - .06):
            g.box(x + t, x + t + .06, y - .012, y, z, z + .44, flat('#a8824a', .5))
        for t in (0, .36):
            g.box(x, x + w, y - .014, y, z + t, z + t + .05, flat('#a8824a', .5))
        g.box(x + w / 2 - .06, x + w / 2 + .06, y - .03, y, z + .34, z + .46, brass())
    elif q == 'dummy':                                                            # a tailor's dummy in somebody's hat
        w = .55
        c = x + w / 2
        m = cloth(r.choice(['#c8a878', '#a86a6a', '#8a98a8']))
        g.lathe([(.02, .5), (.13, .52), (.165, .68), (.125, .92), (.17, 1.14), (.15, 1.24), (.05, 1.30), (.05, 1.40), (0, 1.41)], c, y + .1, z, m, 16)
        g.rod((c, y + .1, z), (c, y + .1, z + .55), .02, wood('#5a3a28', along='z'), 6)
        for t in range(3):
            g.rod((c, y + .1, z + .12), (c + .22 * math.cos(t * 2.1 + .5), y + .1 + .2 * math.sin(t * 2.1 + .5), z + .01), .014, wood('#5a3a28'), 5)
        g.lathe([(.17, 1.40), (.18, 1.41), (.10, 1.43), (.10, 1.54), (.07, 1.56), (0, 1.55)], c, y + .1, z, flat('#3a3038', .8), 16)
        g.tube([(c - .12, y - .04, z + 1.18), (c - .05, y - .10, z + .95), (c + .04, y - .08, z + .75)], .010, flat('#e8d060', .6), 4)
    elif q == 'bike':
        w = 1.55
        c = r.choice(['#3a7a9a', '#b8433a', '#4a7a4a'])
        for e in (x + .32, x + 1.22):
            g.ring(e, 0, z + .32, .285, .32, y - .015, y + .015, rubber(), 22)
            for k in range(8):
                g.rod((e, y, z + .32), (e + .29 * math.cos(k * .785), y, z + .32 + .29 * math.sin(k * .785)), .004, steel(), 3)
        m = _m(c, .35, .2, .3)
        for p in (((.32, .32), (.52, .72)), ((.52, .72), (1.05, .76)), ((1.05, .76), (1.22, .32)), ((.52, .72), (.72, .30)), ((.72, .30), (1.05, .72)), ((.72, .30), (.32, .32))):
            g.rod((x + p[0][0], y, z + p[0][1]), (x + p[1][0], y, z + p[1][1]), .017, m, 6)
        g.box(x + .42, x + .62, y - .05, y + .05, z + .80, z + .85, flat('#3a2a28'))
        g.rod((x + .52, y, z + .70), (x + .50, y, z + .82), .014, chrome(), 5)
        g.tube([(x + 1.05, y, z + .74), (x + 1.03, y, z + .92), (x + 1.02, y - .2, z + .94), (x + .92, y - .22, z + .90)], .013, chrome(), 5)
    elif q == 'letters':                                                          # letters of a sign that came down long ago
        t = r.choice(['ROXY', 'CLUB', 'EAT', 'HOTEL', 'BAR'])
        w = .34 * len(t) + .1
        for i, k in enumerate(t):
            text(k, x + .2 + i * .34, z + .28 + r.uniform(-.01, .01), .50, _m(r.choice(['#c8433a', '#d8a83a', '#3a7a8a']), .4, .4, .5), 'AlfaSlabOne-Regular.ttf', y=y + i % 2 * .05, ext=.05, bev=.006, rot=r.uniform(-.14, .14), name='letter')
    elif q == 'carpets':
        w = .85
        for k in range(4):
            c, h = r.choice(['#8a3a44', '#4a5a7a', '#a87a40', '#4a6a5a', '#c8b08a']), r.uniform(1.0, 1.45)
            e = x + .12 + k * .19
            g.rod((e, y + .1, z), (e + r.uniform(-.06, .1), y + .4, z + h), .095, cloth(c, shade(c, .08), .03), 12)
    elif q == 'chairs':
        w, m = .62, wood('#7a4a30', .6, .5, .5)
        for k in range(2):
            zz, f = z + k * .52, 1 - 2 * k
            zs = lambda h: zz + (h if f > 0 else .92 - h)
            for a in (.06, .50):
                for e in (.05, .42):
                    g.rod((x + a, y + e, zs(0)), (x + a, y + e, zs(.44 if e < .3 else .92)), .02, m, 6)
            g.box(x + .03, x + .53, y + .02, y + .45, min(zs(.43), zs(.48)), max(zs(.43), zs(.48)), m)
            for h in (.64, .82):
                g.box(x + .06, x + .50, y + .40, y + .44, min(zs(h), zs(h + .07)), max(zs(h), zs(h + .07)), m)
    elif q == 'horse':                                                            # the rocking horse of the merry-go-round years
        w = 1.05
        m, k = _m('#e0d4c0', .5, .5, .5), _m('#b83a34', .4)
        c = x + .5
        g.lathe([(.05, -.30), (.15, -.24), (.17, 0), (.15, .20), (.06, .27)], c, y + .1, z + .62, m, 14, 'x')
        g.tube([(c + .22, y + .1, z + .68), (c + .34, y + .1, z + .90), (c + .38, y + .1, z + 1.02)], [.11, .08, .07], m, 10)
        g.tube([(c + .36, y + .1, z + 1.04), (c + .54, y + .1, z + .94)], [.075, .045], m, 10)
        for a, b in ((-.2, -.36), (.18, .34)):
            for e in (.02, .18):
                g.rod((c + a, y + e, z + .55), (c + b, y + e, z + .16), .035, m, 7)
        for e in (.0, .2):
            g.tube([(c + .56 * math.sin(t), y + e, z + .62 - .52 * math.cos(t)) for t in (-1.05 + .21 * j for j in range(11))], .025, k, 6)
        g.box(c - .10, c + .10, y - .08, y + .28, z + .76, z + .80, k)
        g.tube([(c - .27, y + .1, z + .68), (c - .40, y + .1, z + .60), (c - .42, y + .1, z + .42)], [.03, .04, .015], flat('#5a3a28'), 7)
        g.tube([(c + .26, y + .02, z + .84), (c + .32, y + .02, z + 1.08)], .03, flat('#5a3a28'), 6)
    elif q == 'globe':
        w = .6
        c = x + .3
        g.lathe([(.18, 0), (.17, .03), (.03, .06), (.03, .22), (.05, .26)], c, y + .1, z, wood('#6a4028'), 14)
        g.ball(c, y + .1, z + .50, .22, _m('#4a7a94', .4, .1, .3), 18)
        for k in range(9):
            a, b = r.uniform(-1.2, 1.2), r.uniform(-.7, .9)
            g.ball(c + .215 * math.sin(a) * math.cos(b), y + .1 - .215 * math.cos(a) * math.cos(b), z + .50 + .215 * math.sin(b), r.uniform(.03, .07), flat('#a89a5a', .6), 7, None, .016)
        g.ring(c, 0, z + .50, .235, .255, y + .09, y + .11, brass(), 24)
    elif q == 'suitcases':
        w = .8
        zz = z
        for k in range(r.randint(3, 4)):
            c, e, h = r.choice(['#7a4a30', '#4a5a4a', '#8a3a34', '#a88a58', '#3a4a64']), r.uniform(0, .10), r.uniform(.17, .24)
            g.box(x + e, x + w - e, y, y + .42, zz, zz + h, flat(c, .55))
            for t in (.18, .82):
                g.box(x + e + (w - 2 * e) * t - .025, x + e + (w - 2 * e) * t + .025, y - .01, y, zz, zz + h, flat('#c8a868', .5))
            g.box(x + w / 2 - .07, x + w / 2 + .07, y - .03, y - .01, zz + h * .55, zz + h * .72, flat('#2a2028'))
            zz += h + .004
    elif q == 'wheel':                                                            # a wheel of a handcart
        w = .95
        c, m = x + .46, wood('#8a5a38', .6, .7, .6)
        g.ring(c, 0, z + .45, .36, .45, y, y + .07, m, 26)
        for k in range(10):
            a = k * math.pi / 5
            g.rod((c, y + .035, z + .45), (c + .38 * math.cos(a), y + .035, z + .45 + .38 * math.sin(a)), .022, m, 6)
        g.lathe([(.09, -.03), (.09, .10), (0, .10)], c, y, z + .45, m, 12, 'y')
        g.lathe([(.09, -.03), (0, -.035)], c, y, z + .45, m, 12, 'y')
    elif q == 'moose':                                                            # a stuffed head nobody wants downstairs
        w = 1.1
        c, m = x + .55, flat('#6a4a38', .9)
        g.slab([(c - .24, z + .30), (c + .24, z + .30), (c + .28, z + .85), (c, z + 1.05), (c - .28, z + .85)], y + .30, y + .36, wood('#7a4a2c'))
        g.tube([(c, y + .30, z + .62), (c, y + .02, z + .66), (c, y - .24, z + .52), (c, y - .34, z + .44)], [.19, .16, .115, .10], m, 12)
        for sd in (-1, 1):
            g.tube([(c + sd * .10, y + .08, z + .80), (c + sd * .32, y + .06, z + .88), (c + sd * .50, y + .02, z + 1.10)], [.035, .05, .02], flat('#d8c4a0', .7), 7)
            for k in range(3):
                g.rod((c + sd * (.26 + k * .10), y + .05, z + .88 + k * .06), (c + sd * (.25 + k * .13), y + .02, z + 1.10 + k * .08), .018, flat('#d8c4a0', .7), 5)
            g.ball(c + sd * .10, y - .10, z + .70, .022, flat('#1a1418', .1), 7)
            g.poly([(c + sd * .14, y + .06, z + .74), (c + sd * .30, y + .04, z + .70), (c + sd * .16, y + .02, z + .64)][::sd], m)
        g.lathe([(.045, -.012), (0, -.02)], c, y - .43, z + .47, flat('#2a1c1c', .4), 9, 'y')
    elif q == 'tree':                                                             # the artificial Christmas tree
        w = .8
        c = x + .4
        for k in range(4):
            g.lathe([(.36 - k * .075, .28 + k * .24), (.10, .56 + k * .24), (0, .58 + k * .24)], c, y + .15, z, flat('#3a6a4a', .9), 11)
        g.rod((c, y + .15, z), (c, y + .15, z + .4), .03, wood('#5a3a28', along='z'), 6)
        for k in range(16):
            t, h = r.uniform(-1.4, 1.4), r.random()
            e = .33 * (1 - h) + .04
            g.ball(c + e * math.sin(t), y + .15 - e * math.cos(t), z + .34 + h * .85, .035, flat(r.choice(['#d8483a', '#e8c050', '#4a8ac8', '#e8e0e8']), .2), 7)
    elif q == 'boat':                                                             # a dinghy turned over
        w = 2.3
        def hull(p, v):
            t = 2 * p - 1
            a = math.pi * v
            k = (1 - abs(t) ** 2.6)
            return x + 1.15 + t * 1.15, y + .35 - .36 * k * math.cos(a), z + .05 + .42 * k ** .6 * math.sin(a)
        g.sheet(hull, 18, 10, wood('#a8543c', .6, .5, .6))
        g.tube([hull(p / 12, .5)[:2] + (hull(p / 12, .5)[2] + .01,) for p in range(13)], .022, wood('#e0d0b0'), 5)
    g.build()
    return w


# ================================================================================================= the shell
def _pane(path, x0, x1, z0, z1, y, uv, glow=1., tint=None, name='view noink flat'):
    """part uv = (u0, u1, v0, v1) of a picture on an upright card that lights itself"""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [], [(0, 1, 2, 3)])
    q = me.uv_layers.new(name='UVMap')
    for i, (a, b) in enumerate(((uv[0], uv[2]), (uv[1], uv[2]), (uv[1], uv[3]), (uv[0], uv[3]))):
        q.data[i].uv = a, b
    me.materials.append(_glowing(path, glow, tint))
    return link(bpy.data.objects.new(name, me))


@cached
def _glowing(path, k=1., tint=None):
    """a picture that is its own light and nothing else"""
    s = Sh('glowing')
    im = s.n('ShaderNodeTexImage', interpolation='Cubic', extension='EXTEND')
    im.image = image(path)
    s.t.links.new(s.n('ShaderNodeUVMap').outputs[0], im.inputs[0])
    col = s.mix(1., im.outputs[0], lin(tint), 'MULTIPLY') if tint else im.outputs[0]
    e = s.n('ShaderNodeEmission', {'Color': col, 'Strength': k})
    s.t.links.new(e.outputs[0], s.out.inputs[0])
    s.m.cycles.emission_sampling = 'NONE'
    return s.m


class Room(Face):
    """The shell: a wall in zones (skirting, dado, wall, a rail near y 110, the upper zone) that runs past both ends of the
    room, with something solid at x 0 and at x W where the picture ends. Openings are holes: call done() last.
    wall, upper = materials; dado = panel, bead, planks, paint, tile, a material or None; dado_y = its top line;
    rail = wood, shelf, beam, steel, plaster, pipe or None; post = pilaster, column, timber, pipes or None"""

    def __init__(s, K, wall=None, upper=None, dado='panel', dado_c='#7a3a34', dado_y=160, trim='#7a4c30', rail='wood', rail_y=110, post='pilaster', top=-44, skirt=.17, u0=None, u1=None, d=0.):
        a, b = ends(K, 24)
        super().__init__(a if u0 is None else u0, b if u1 is None else u1, top, wall or paper(), d, .30, trim=_m(trim, .5, .3, .5), name='wall')
        s.K, s.upper, s.dado, s.dado_c, s.dado_y, s.rail, s.rail_y, s.post, s.skirt = K, upper or s.mat, dado, dado_c, dado_y, rail, rail_y, post, skirt
        s.gaps = []                                                               # parts of the wall the woodwork keeps clear of: (x0, x1, z0, z1)

    def hole(s, u0, u1, y0, y1=None, casing=.12):
        """opening in the wall between the screen lines y0 and y1 (None = down to the floor). Returns (x0, x1, z0, z1) in metres"""
        h = super().hole(u0, u1, y0, y1)
        s.gaps.append((h[0] - casing, h[1] + casing, h[2] - (casing if y1 is not None else 0), h[3] + casing))
        return h

    def clear(s, u0, u1, y0, y1):
        """keeps rails, panels and boards away from this rectangle"""
        s.gaps.append((X(u0), X(u1), s.z(y1), s.z(y0)))

    def free(s, z0, z1, a=None, b=None):
        """the stretches [(x0, x1)] of the wall that no opening interrupts between the heights z0 and z1"""
        a, b = X(s.u0) if a is None else a, X(s.u1) if b is None else b
        cut = sorted((q[0], q[1]) for q in s.gaps if q[2] < z1 - .01 and q[3] > z0 + .01)
        out, x = [], a
        for c, e in cut:
            if c > x:
                out.append((x, min(c, b)))
            x = max(x, e)
            if x >= b:
                break
        if x < b:
            out.append((x, b))
        return [(p, q) for p, q in out if q - p > .03]

    def strip(s, z0, z1, out, mat=None, g=None):
        """a horizontal moulding with gaps where openings are"""
        for a, b in s.free(z0, z1):
            (g or s.g).box(a, b, s.d - out, s.d + .01, z0, z1, mat or s.trim)

    # ---- zones
    def _dado(s, z1):
        g, d, T = G('dado'), s.d, _m(s.dado_c, .42, .3, .55)
        z0 = s.skirt
        if s.dado == 'panel':
            s.strip(z0, z0 + .10, .035, T, g)
            s.strip(z1 - .14, z1, .035, T, g)
            for a, b in s.free(z0 + .1, z1 - .14):
                n = max(1, round((b - a) / .74))
                w = (b - a) / n
                for i in range(n + 1):
                    x = a + i * w
                    g.box(max(a, x - .055), min(b, x + .055), d - .035, d + .01, z0 + .1, z1 - .14, T)
                for i in range(n):
                    p, q = a + i * w + .055, a + (i + 1) * w - .055
                    if q - p > .16:
                        g.box(p + .05, q - .05, d - .018, d, z0 + .15, z1 - .19, T)
        elif s.dado == 'bead':
            for a, b in s.free(z0, z1):
                n = max(1, round((b - a) / .145))
                w = (b - a) / n
                for i in range(n):
                    g.box(a + i * w + .006, a + (i + 1) * w - .006, d - .022, d + .01, z0, z1, T)
        elif s.dado == 'planks':
            m, z, r = wood(s.dado_c, .5, .6, .7, along='x', tone=.5) if isinstance(s.dado_c, str) else s.dado_c, z0, R()
            while z < z1 - .03:
                for a, b in s.free(z, min(z + .19, z1)):
                    x = a
                    while x < b - .02:
                        e = min(b, x + r.uniform(2.2, 4.2))
                        g.box(x + .004, e - .004, d - .025, d + .01, z + .005, min(z + .19, z1) - .005, m)
                        x = e
                z += .19
        elif s.dado == 'tile':
            s.strip(z1 - .10, z1, .03, tiles(shade(s.dado_c, -.35), .16, .10, rough=.15, offset=0.), g)
        g.build()

    def _rail(s):
        k, z, d, g = s.rail, s.z(s.rail_y), s.d, G('rail')
        if k == 'wood':
            s.strip(z - .10, z + .06, .05, None, g)
            s.strip(z + .06, z + .12, .10, None, g)
        elif k == 'plaster':
            m = stucco('#d8ccb4', .6, .2)
            s.strip(z - .12, z + .02, .06, m, g)
            s.strip(z + .14, z + .24, .20, m, g)
            for a, b in s.free(z, z + .2):
                n = int((b - a) / .20)
                for i in range(n):
                    g.box(a + .05 + i * .20, a + .15 + i * .20, d - .14, d + .01, z + .02, z + .14, m)
        elif k == 'shelf':                                                        # plate rail: something to look at all along the wall
            s.strip(z - .04, z, .24, None, g)
            s.strip(z - .20, z - .04, .03, None, g)
            r = R()
            for a, b in s.free(z - .2, z + .3):
                x = a + .3
                while x < b - .1:
                    g.prism([(d - .20, z - .04), (d - .02, z - .22), (d - .02, z - .04)], x - .025, x + .025, s.trim)
                    x += 1.1
                x = a + r.uniform(.2, .6)
                while x < b - .3:
                    q = r.random()
                    if q < .38:                                                   # a plate leaning on the wall
                        c = r.choice(['#e8e0d0', '#7a9ab8', '#c8785a', '#8aa88a', '#e0c070'])
                        w = r.uniform(.15, .23)
                        g.lathe([(0, -.03), (w * .62, -.025), (w, -.045), (w, -.03), (0, -.01)], x, d - .05, z + w, flat(c, .25, .5), 18, 'y')
                        g.ring(x, 0, z + w, w * .66, w * .74, d - .083, d - .07, flat(shade(c, -.3), .4), 18)
                    elif q < .62:
                        c, h = r.choice(['#5a9a86', '#b05a42', '#d8aa52', '#6a80b8', '#e8e0d0']), r.uniform(.24, .46)
                        g.lathe([(h * .22, 0), (h * .36, h * .4), (h * .25, h * .75), (h * .12, h * .82), (h * .18, h), (0, h)], x, d - .13, z, flat(c, .3, .5), 14)
                    elif q < .8:
                        for j in range(r.randint(3, 6)):
                            w = r.uniform(.04, .075)
                            g.box(x, x + w, d - .20, d - .06, z, z + r.uniform(.22, .33), flat(r.choice(['#b0483a', '#4a7488', '#c89a44', '#6a5484', '#e0d2b0']), .7))
                            x += w + .003
                    x += r.uniform(.16, .62)
        elif k == 'beam':
            m = wood('#5a3c28', .5, .75, .7, 1.4, tone=.2)
            s.strip(z - .20, z + .20, .24, m, g)
            for a, b in s.free(z - .2, z + .2):
                x = a + 1.2
                while x < b - .4:                                                 # iron straps with two bolts
                    g.box(x - .06, x + .06, d - .255, d, z - .215, z + .215, iron())
                    for q in (-.1, .1):
                        g.lathe([(.026, 0), (.026, -.03), (0, -.035)], x, d - .255, z + q, steel(), 8, 'y')
                    x += 3.1
        elif k == 'steel':                                                        # I-beam with stiffeners
            m = _m('#7a4a3a' if not isinstance(s.trim, str) else s.trim, .5, .5, .8, under='#6a4030')
            s.strip(z - .20, z - .15, .26, m, g)
            s.strip(z + .15, z + .20, .26, m, g)
            s.strip(z - .15, z + .15, .13, m, g)
            for a, b in s.free(z - .2, z + .2):
                x = a + .5
                while x < b - .1:
                    g.box(x - .015, x + .015, d - .25, d - .12, z - .15, z + .15, m)
                    x += 1.35
        elif k == 'pipe':
            m = galv()
            for a, b in s.free(z - .1, z + .1):
                g.tube([(a, d - .13, z), (b, d - .13, z)], .075, m, 12)
                g.tube([(a, d - .10, z - .16), (b, d - .10, z - .16)], .030, copper(), 8)
                x = a + .6
                while x < b:
                    g.box(x - .03, x + .03, d - .215, d, z - .20, z + .088, iron())
                    x += 1.9
        g.build()

    def _posts(s):
        for u in (0., s.K.W) if s.post else ():
            s.pillar(u)

    def pillar(s, u, kind=None):
        """one more pilaster, column, timber post or bunch of pipes from the floor up out of the picture (the shell sets one at each end)"""
        k, d, zr, zt, g, x = kind or s.post, s.d, s.z(s.rail_y), s.z(s.top), G('post'), X(u)
        if k == 'pilaster':
            w = .30
            g.box(x - w, x + w, d - .14, d, 0, zt, s.trim)
            g.box(x - w + .09, x + w - .09, d - .155, d - .13, .5, zr - .45, s.trim)
            for z0, z1, o in ((0, .30, .06), (.30, .36, .03), (zr - .24, zr - .16, .03), (zr - .16, zr + .10, .07), (zr + .10, zr + .17, .12)):
                g.box(x - w - o, x + w + o, d - .14 - o, d, z0, z1, s.trim)
        elif k == 'column':                                                   # cast-iron column a step in front of the wall
            m = _m(s.dado_c, .4, .35, .6)
            g.lathe([(.26, 0), (.26, .12), (.19, .18), (.19, .46), (.14, .52), (.115, 1.2), (.105, zr - .55), (.13, zr - .50), (.13, zr - .44), (.11, zr - .40), (.20, zr - .12), (.26, zr - .1), (.26, zr)], x, d - .55, 0, m, 18)
            g.lathe([(.12, zr), (.105, zt)], x, d - .55, 0, m, 16)
            for sd in (-1, 1):
                g.ring(x + sd * .52, 0, zr - .04 - .40, .34, .40, d - .58, d - .52, m, 9, math.pi / 2 if sd > 0 else 0, math.pi if sd > 0 else math.pi / 2)
            g.box(x - .6, x + .6, d - .62, d - .48, zr - .04, zr + .06, m)
        elif k == 'timber':
            m = wood('#5a3c28', .5, .75, .7, 1.4, 'z', .2)
            g.box(x - .17, x + .17, d - .34, d, 0, zt, m)
            g.box(x - .24, x + .24, d - .40, d, 0, .22, stone('#8a8078'))
            for sd in (-1, 1):
                g.slab([(x + sd * .15, zr - 1.15), (x + sd * .15, zr - .87), (x + sd * 1.0, zr - .02), (x + sd * 1.0, zr - .3)][::-sd], d - .27, d - .13, wood('#5a3c28', .5, .75, .7, 1.4, 'x', .2))
            for z in (zr - 1.02, zr - .16, 1.1):
                g.lathe([(.03, 0), (.03, -.03), (0, -.04)], x, d - .34, z, iron(), 8, 'y')
        else:
            for a, r, m in ((-.30, .10, _m('#8a8f90', .5, .4, .7)), (-.05, .055, copper()), (.12, .055, galv()), (.32, .08, _m('#7a3a30', .5, .4, .7))):
                g.tube([(x + a, d - .16, 0), (x + a, d - .16, zt)], r, m, 12)
                for z in (.35, 1.7, 3.05, 4.6, 6.2):
                    g.lathe([(r + .025, -.045), (r + .025, .045)], x + a, d - .16, z, m, 12)
                    g.box(x + a - .02, x + a + .02, d - .1, d, z - .02, z + .02, iron())
            g.lathe([(.11, -.03), (.11, .03)], x - .05, d - .30, 1.25, _m('#c23a30', .4, .3, .4), 12, 'y')
            g.tube([(x - .05, d - .18, 1.25), (x - .05, d - .30, 1.25)], .015, steel(), 6)
        g.build()

    # ---- windows
    def window(s, u, y, w=66, h=58, view_='street_dusk', style='sash', cols=2, rows=3, frame='#e6dcc8', blind=0., curtains=None, cc='#a8433c', label=None, lc='#d8b060',
                sill='plant', radiator_=False, beam=1., power=1., horizon=None, crooked=0., name=None, wire=False, lf='Rye-Regular.ttf'):
        """window to the street: u = middle, y = top line, w and h in units. view_ = one of VIEWS (street_dusk, canal_day, yard_dusk, neon_night, storm, airshaft).
        style: sash, shop (big panes), grid, steel, arch, round; blind = part that is covered (0..1), crooked = metres one end hangs lower;
        curtains: long, short, cafe (half height); label = lettering on the glass, seen from behind ('|' = next line); sill: plant, flowers, cactus, fern, cat,
        bottle, radio, pie or a list; radiator_ = one below; beam = the window on the floor; wire = wire glass; name = light shaft or running rain in the game.
        Returns (x, z of the sill, z of the top) in metres"""
        g, d, r, V = G('window'), s.d, R(), VIEWS[view_]
        fm = _m(frame, .5, .3, .5, under='#8c8478') if style != 'steel' else _m(frame if frame != '#e6dcc8' else '#46525a', .5, .4, .6)
        x0, x1, z0, z1 = s.hole(u - w / 2, u + w / 2, y, y + h)
        x, W, H = (x0 + x1) / 2, x1 - x0, z1 - z0
        round_, arch = style == 'round', style == 'arch'
        # ---- frame, reveal, sill
        if round_:
            R0 = min(W, H) / 2
            zc = (z0 + z1) / 2
            n = 32
            for sx in (-1, 1):
                for sz in (-1, 1):                                                    # the wall around the circle
                    a = [(x + sx * R0 * math.cos(t), zc + sz * R0 * math.sin(t)) for t in (math.pi / 2 * k / 8 for k in range(9))]
                    pts = a + [(x, z1 + .001 if sz > 0 else z0 - .001), (x + sx * (W / 2 + .001), z1 + .001 if sz > 0 else z0 - .001), (x + sx * (W / 2 + .001), zc)]
                    if sx * sz < 0:
                        pts = pts[::-1]
                    g.poly([(p, d + .002, q) for p, q in pts], s.mat)
            g.ring(x, 0, zc, R0 - .02, R0 + .13, d - .07, d + .25, fm, n)
            g.ring(x, 0, zc, R0 - .07, R0 - .02, d + .06, d + .14, fm, n)
            for a, b in ((0, 1), (1, 0)):
                g.box(x - (R0 if a else .02), x + (R0 if a else .02), d + .08, d + .12, zc - (R0 if b else .02), zc + (R0 if b else .02), fm)
            g.ring(x, 0, zc, R0 * .42, R0 * .46, d + .08, d + .12, fm, 24)
        else:
            for a, b, c, e in ((x0, x0 + .02, z0, z1), (x1 - .02, x1, z0, z1), (x0, x1, z1 - .02, z1)):
                g.box(a, b, d - .01, d + .27, c, e, fm)
            ca = .11
            g.box(x0 - ca, x0, d - .045, d + .01, z0 - .02, z1, fm)
            g.box(x1, x1 + ca, d - .045, d + .01, z0 - .02, z1, fm)
            g.box(x0 - ca - .03, x1 + ca + .03, d - .06, d + .01, z1, z1 + .14, fm)
            g.box(x0 - ca - .07, x1 + ca + .07, d - .10, d + .01, z1 + .14, z1 + .19, fm)
            g.box(x0 - ca - .08, x1 + ca + .08, d - .17, d + .27, z0 - .05, z0 + .006, fm)
            g.box(x0 - ca, x1 + ca, d - .035, d + .01, z0 - .17, z0 - .05, fm)
            _glazing(g, x0 + .02, x1 - .02, z0, z1 - .02, d + .13, style, cols, rows, fm)
            if arch:                                                                  # round head: corners filled in
                q = min(W / 2, H * .42)
                for sd in (-1, 1):
                    pts = [(x + sd * W / 2, z1 - q), (x + sd * W / 2, z1), (x, z1)] + [(x + sd * W / 2 * math.sin(t), z1 - q + q * math.cos(t)) for t in (math.pi / 2 * k / 10 for k in range(1, 10))]
                    g.poly([(a, d + .105, b) for a, b in (pts if sd < 0 else pts[::-1])], s.mat)
                    for k in range(3):
                        t = math.pi / 2 * (k + .5) / 3
                        g.rod((x, d + .14, z1 - q), (x + sd * W / 2 * math.sin(t), d + .14, z1 - q + q * math.cos(t)), .014, fm, 4)
        g.build()
        p = G('pane noink flat')
        p.quad(x0, x1, z0, z1, d + .16, glass(refl=.05, dirt=.10, tint='#e4ecec' if not wire else '#c8d8d4'))
        if wire:                                                                      # wire glass
            m = flat('#6a7478', .5)
            k = x0 - H
            while k < x1:
                for sd in (0, 1):
                    a, b = ((k, z0), (k + H, z1)) if not sd else ((k, z1), (k + H, z0))
                    t0, t1 = max(0, (x0 - a[0]) / H), min(1, (x1 - a[0]) / H)
                    if t1 > t0:
                        q = lambda t: (a[0] + H * t, d + .155, a[1] + (b[1] - a[1]) * t)
                        p.rod(q(t0), q(t1), .0035, m, 3)
                k += .13
        p.build()
        view(view_, x0, x1, z0, z1, 1.6, horizon)
        # ---- blinds, curtains
        if blind:
            b, n0 = G('blind'), z1 - .06
            n = max(3, int((H * blind) / .062))
            c = paint('#d8ccb0', .5, .1, .6)
            b.box(x0 + .03, x1 - .03, d + .03, d + .10, z1 - .07, z1 - .02, c)
            for i in range(n):
                q = n0 - .05 - i * .062
                t = crooked * i / n
                v = len(b.v)
                b.prism([(d + .04, q - .018), (d + .045, q - .024), (d + .095, q + .012), (d + .09, q + .018)], x0 + .05, x1 - .05, c)
                if t:
                    b.v[v:] = [(a, e, f + t * (a - x) / W) for a, e, f in b.v[v:]]
            q = n0 - .05 - n * .062
            b.box(x0 + .05, x1 - .05, d + .035, d + .10, q - .02 - abs(crooked) * .5, q + .012 - abs(crooked) * .5, c)
            for a in (.18, .82):
                b.rod((x0 + W * a, d + .035, z1 - .05), (x0 + W * a, d + .035, q), .004, flat('#e8dcc0'), 4)
            b.rod((x1 - .16, d + .02, z1 - .05), (x1 - .16, d + .02, q - .25), .005, flat('#e8dcc0'), 4)
            b.build()
        if curtains:
            b, m = G('curtain'), cloth(cc, shade(cc, .06), .05)
            if curtains == 'cafe':                                                    # half curtain on a brass rod
                zz = z0 + H * .46
                b.tube([(x0 - .02, d - .02, zz), (x1 + .02, d - .02, zz)], .012, brass(), 6)
                n = 2
                for i in range(n):
                    a, e = x0 + W * i / n + .01, x0 + W * (i + 1) / n - .01
                    curtain(b, a, e, z0 + .04, zz - .02, d + .02, m, max(4, int((e - a) / .11)), .022)
                for i in range(int(W / .11)):
                    b.ring(x0 + .05 + i * .11, 0, zz - .012, .012, .018, d - .03, d - .01, brass(), 7)
            else:
                zt, zb = z1 + .20, (z0 - .22 if curtains == 'short' else .06)
                b.tube([(x0 - .42, d - .15, zt), (x1 + .42, d - .15, zt)], .02, brass(), 8)
                for sd in (-1, 1):
                    b.ball(x + sd * (W / 2 + .44), d - .15, zt, .045, brass(), 8)
                    o = x + sd * (W / 2 + .34)

                    def drape(uu, v, o=o, sd=sd):                                     # gathered by a cord two thirds down
                        tie = zb + (zt - zb) * (.42 if curtains != 'short' else .36)
                        q = zb + (zt - zb) * v
                        k = (q - tie) / (zt - tie) if q > tie else (tie - q) / (tie - zb) * .55
                        ww = .20 + (.62 if q > tie else .30) * k ** 1.3
                        e = o - sd * ww * uu
                        return e, d - .13 + .035 * math.sin(uu * 31) * (.4 + .6 * min(1, k + .3)), q
                    b.sheet(drape, 26, 14, m)
                    tie = zb + (zt - zb) * (.42 if curtains != 'short' else .36)
                    b.tube([(o + sd * .06, d - .02, tie + .03), (o - sd * .02, d - .19, tie), (o - sd * .22, d - .17, tie - .01), (o - sd * .23, d - .06, tie + .02)], .018, _m('#d8b060', .5, .1, .2), 6)
            b.build()
        if label:                                                                     # what the street reads, seen from behind
            zz = z0 + H * .60
            hh = min(.30, H * .20)
            for q, t in enumerate(label.split('|')):
                o = text(t, x, zz - q * hh * 1.35, hh * (1 if q == 0 else .6), emit(lc, 1.1, 1.0), lf if q == 0 else 'BebasNeue-Regular.ttf', y=d + .175, ext=.001, bev=0., name='back sharp flat')
                k = min(1., W * .82 / max(o.dimensions.x, .01))
                o.scale = (-k, k, 1)
        # ---- what stands on the sill
        if sill and not round_:
            b = G('sill')
            for q in ([sill] if isinstance(sill, str) else sill):
                a = x + r.choice([-1, 1]) * W * r.uniform(.24, .34) if isinstance(sill, str) else x0 + W * (([*sill].index(q) + .6) / (len(sill) + .2))
                if q in ('plant', 'flowers', 'cactus', 'fern', 'dead'):
                    pottery(b, a, d - .04, z0, .075, 'bush' if q == 'plant' else q)
                elif q == 'cat':
                    _cat(b, a, d - .03, z0)
                elif q == 'bottle':
                    for i, c in enumerate(('#4a7a4a', '#8a5a2a', '#5a7a9a')):
                        b.lathe([(.035, 0), (.038, .13), (.013, .18), (.013, .25), (0, .25)], a + (i - 1) * .11, d - .02, z0, flat(c, .12, .6), 9)
                elif q == 'radio':
                    b.box(a - .16, a + .16, d - .10, d + .03, z0, z0 + .20, wood('#8a5232', .6, .4, .3))
                    b.lathe([(.07, 0), (.07, -.012), (0, -.012)], a - .06, d - .10, z0 + .10, flat('#d8c090', .8), 14, 'y')
                    for e in (.05, .11):
                        b.lathe([(.02, 0), (.018, -.02), (0, -.02)], a + e, d - .10, z0 + .06, brass(), 9, 'y')
                    b.box(a + .03, a + .13, d - .107, d - .10, z0 + .11, z0 + .15, emit('#ffd080', 3, 1.8))
                elif q == 'pie':
                    b.lathe([(.10, 0), (.14, .035), (.13, .05), (.06, .075), (0, .08)], a, d - .05, z0, flat('#c8843a', .7), 16)
            b.build()
        # ---- its light
        k = W * H
        geo.light('AREA', (x, d - .03, (z0 + z1) / 2), 13 * k * V['k'] * power, V['c'], W * .95, (rad(-68), 0, 0), H * .95)
        if beam and V['s']:                                                           # a low sun or a street lamp lays the window on the floor
            o = geo.light('SPOT', (x + 5.2, d + 13., (z0 + z1) / 2 + 6.6), 5200 * V['s'] * beam * max(k, 1.5) / 4, V['sun'], .10)
            o.data.spot_size, o.data.spot_blend = 2 * math.atan((math.hypot(W, H) / 2 + .15) / 15.5), .06
            geo.aim(o, (x, d, (z0 + z1) / 2))
        if name:
            if view_ in ('storm', 'neon_night'):
                _wetpane(s.K, name, x0, x1, z0, z1, d + .15)
            else:
                s.K.add_life('shaft', x=round(U(x), 1), y=round(y + h * .3, 1), w=round(w * .95, 1), h=round(core.P.foot + 74 - y - h * .3, 1), angle=9, color=V['sun'], energy=.12)
        if radiator_:
            radiator(s.K, u, w=min(max(W * .8, .9), 1.5), top=min(z0 - .22, .86), d=d)
        return x, z0, z1

    # ---- rooms behind openings
    def opening(s, u0, u1, y0, y1=None, kind='kitchen', depth=2.8, frame=None, power=1., glazed=0, sign=None, name=None, who=None, ledge=True, wall=None):
        """hole with a lit room behind, 2 to 3 m deep and full of things. y1 = lower edge of a hatch (its ledge) or None = down to the floor.
        kind: kitchen, workshop, stock, stairs (going up into the picture), corridor, office, booth (radio studio), bare (empty: fill it yourself);
        glazed = number of panes in front; who = towna..townd standing inside; name = steam, a swinging bulb or a blinking light in the game.
        Returns the Shop (see kit.arch): x0 x1 y0 y1 z0 z1, lamps(), shelf(), goods() .."""
        x0, x1, z0, z1 = s.hole(u0, u1, y0, y1)
        g, d, K = G('opening'), s.d, s.K
        fm = _m(frame, .45, .3, .5) if frame else s.trim
        zf = .008 if y1 is None else z0 - 1.05                                     # the floor of the other room: people inside show from the belt up
        c = .11
        for a, b in ((x0 - c, x0), (x1, x1 + c)):
            g.box(a, b, d - .05, d + s.thick + .01, z0 - (.02 if y1 is not None else 0), z1, fm)
        g.box(x0 - c - .03, x1 + c + .03, d - .07, d + s.thick + .01, z1, z1 + .13, fm)
        g.box(x0 - c - .07, x1 + c + .07, d - .11, d + .01, z1 + .13, z1 + .18, fm)
        if y1 is not None and ledge:
            g.box(x0 - c - .07, x1 + c + .07, d - .26, d + s.thick + .12, z0 - .05, z0 + .012, _m('#b8bcc0', .3, .2, .4) if kind == 'kitchen' else fm)
            x = x0 + .15
            while x < x1:                                                         # brackets
                g.prism([(d - .22, z0 - .05), (d - .01, z0 - .28), (d - .01, z0 - .05)], x - .02, x + .02, fm)
                x += 1.05
        if glazed:
            for i in range(1, glazed):
                x = x0 + (x1 - x0) * i / glazed
                g.box(x - .03, x + .03, d + .08, d + .16, z0, z1, fm)
            p = G('pane noink flat')
            p.quad(x0, x1, z0, z1, d + .12, glass(refl=.05, dirt=.06))
            p.build()
        g.build()
        g = G('room behind')
        sh = Shop(g, x0, x1, z1 + .4, depth, wall or dict(kitchen='#d8d0bc', workshop='#a88a68', stock='#9a8878', stairs='#b89a78', corridor='#b8a488', office='#a8a890', booth='#5a3a48').get(kind, '#c8b090'),
                  floor=lino('#d8ccb0', '#8a8478', .4, .5) if kind in ('kitchen', 'corridor') else wood('#6a4a34'), y0=d + s.thick, z0=zf,
                  back=tiles('#e4ddcc', .20, .10, rough=.15, band=(zf + 1.25, zf + 1.36, '#b8433a')) if kind == 'kitchen' else None)
        getattr(s, '_in_' + kind)(sh, g, power, name)
        g.build()
        if sign:
            text(sign, (x0 + x1) / 2, z1 + .065, .085, flat('#f0dca8', .4), 'BebasNeue-Regular.ttf', y=d - .078, ext=.004, bev=0., name='sign sharp')
        if who:
            person(who, (x0 + x1) / 2 + .2 * (x1 - x0) * R().choice([-1, 1]), d + s.thick + depth * .42, zf)
        return sh

    def _in_bare(s, h, g, k, name):
        h.lamps(120 * k)

    def _in_kitchen(s, h, g, k, name):
        r, f, W, yb = R(), h.z0, h.w, h.y1
        ST_, dk = _m('#b4b8bc', .3, .2, .5, metal=.6), flat('#26222c', .5)
        h.lamps(105 * k, '#fff0d0', size=.9)
        h.fill(26 * k, '#ffe8c8')
        n = max(1, int(W / 1.15))
        cw = (W - .1) / n
        for i in range(n):                                                        # the line along the back wall
            a, b = h.x0 + .05 + i * cw, h.x0 + .05 + (i + 1) * cw - .02
            m = (a + b) / 2
            if i % 3 == 1 or n == 1:                                              # range with pots and flames
                g.box(a, b, yb - .66, yb, f, f + .90, ST_)
                g.box(a + .08, b - .08, yb - .68, yb - .66, f + .18, f + .66, dk)
                g.box(a + .12, b - .12, yb - .72, yb - .70, f + .70, f + .73, chrome())
                g.box(a, b, yb - .06, yb, f + .9, f + 1.25, ST_)
                for q, c, hh in ((-.27, '#8a8c92', .26), (.24, '#b8543a', .19)):
                    g.lathe([(.05, 0), (.10, .02), (.02, .04)], m + q, yb - .34, f + .90, emit('#58a8ff', 6, 2.6), 10)
                    g.lathe([(.16, .05), (.17, .05 + hh), (.155, .05 + hh), (.15, .08)], m + q, yb - .34, f + .90, _m(c, .3, .2, .5, metal=.5), 16)
                    g.rod((m + q + .16, yb - .36, f + 1.05), (m + q + .36, yb - .46, f + 1.08), .014, dk, 5)
                g.slab([(a - .02, f + 2.0), (b + .02, f + 2.0), (b - .22, f + 2.62), (a + .22, f + 2.62)], yb - .8, yb, ST_)       # hood
                g.box(a - .02, b + .02, yb - .82, yb, f + 1.93, f + 2.0, ST_)
                g.box(m - .22, m + .22, yb - .56, yb - .36, f + 1.915, f + 1.93, emit('#ffe8b0', 9, 3.2))
                geo.light('AREA', (m, yb - .46, f + 1.9), 22 * k, '#ffe0a8', .5)
                if name:
                    s.K.add_ambient('steam', U(m - .27), SY(f + 1.25, yb - .34), rate=.3)
            else:
                g.box(a, b, yb - .62, yb, f, f + .86, _m('#d8d2c4', .4, .2, .5) if i % 3 else ST_)
                for q in range(2):
                    g.box(a + .04 + q * (cw - .1) / 2, a + (q + 1) * (cw - .1) / 2, yb - .635, yb - .62, f + .12, f + .78, _m('#d8d2c4', .4, .2, .5) if i % 3 else ST_)
                    g.box(a + .10 + q * (cw - .1) / 2, a + .24 + q * (cw - .1) / 2, yb - .66, yb - .64, f + .68, f + .70, chrome())
                g.box(a, b, yb - .66, yb, f + .86, f + .90, ST_)
                for q in range(r.randint(2, 3)):
                    x, hh = r.uniform(a + .12, b - .12), r.uniform(.14, .3)
                    g.lathe([(.07, 0), (.08, hh * .7), (.05, hh), (0, hh)], x, yb - .3, f + .90, flat(r.choice(['#c8583a', '#e0c080', '#5a7a5a', '#d8d4cc']), .35, .5), 12)
                for zz in (f + 1.55, f + 1.95):                                   # shelves with plates and cups
                    h.shelf(a + .05, b - .05, zz, .28, ST_)
                    x = a + .16
                    while x < b - .16:
                        if r.random() < .5:
                            for j in range(r.randint(3, 6)):
                                g.lathe([(.05, 0), (.11, .015), (.0, .012)], x, yb - .15, zz + j * .02, flat('#ece6d8', .3), 12)
                        else:
                            g.lathe([(.035, 0), (.045, .10), (.038, .10)], x, yb - .16, zz, flat(r.choice(['#e8e0d0', '#c8584a', '#5a8a9a']), .3), 10)
                        x += r.uniform(.15, .26)
        g.tube([(h.x0 + .1, h.y0 + 1.0, f + 2.30), (h.x1 - .1, h.y0 + 1.0, f + 2.30)], .014, chrome(), 6)       # rail with ladles and pans
        x = h.x0 + .3
        while x < h.x1 - .25:
            q, yy, ln = r.random(), h.y0 + 1.0, r.uniform(.22, .34)
            if q < .5:
                g.rod((x, yy, f + 2.30), (x, yy, f + 2.30 - ln), .008, chrome(), 5)
                g.ball(x, yy, f + 2.27 - ln, .05, chrome(), 9, .035)
            else:
                g.box(x - .012, x + .012, yy - .01, yy + .01, f + 2.12, f + 2.30, dk)
                g.lathe([(0, 0), (.12, -.01), (.14, -.05), (.13, -.05), (.115, -.02)], x, yy, f + 2.0, _m('#4a4650', .4, .3, .5, metal=.6), 14, 'y')
            x += r.uniform(.24, .5)
        z1 = h.z1 - .4
        w = G('tickets flat')                                                     # orders on a wire
        w.rod((h.x0 + .1, h.y0 - .02, z1 - .10), (h.x1 - .1, h.y0 - .02, z1 - .10), .006, dk, 4)
        x = h.x0 + .3
        while x < h.x1 - .3:
            a = r.uniform(-.04, .04)
            w.poly([(x, h.y0 - .03, z1 - .10), (x + .10, h.y0 - .03, z1 - .10), (x + .10 + a, h.y0 - .04, z1 - .30), (x + a, h.y0 - .04, z1 - .30)][::-1], flat(r.choice(['#f0ead8', '#f0ead8', '#d8e8c8', '#f0d8c8']), .9))
            x += r.uniform(.16, .55)
        w.build()

    def _in_workshop(s, h, g, k, name):
        r, f, W, yb = R(), h.z0, h.w, h.y1
        w, dk = wood('#8a6040', .5, .7, .7), iron()
        h.lamps(70 * k, '#ffd8a0', size=.9)
        h.fill(20 * k, '#ffd0a0')
        g.box(h.x0 + .1, h.x1 - .1, yb - .7, yb, f + .80, f + .88, w)             # bench
        g.box(h.x0 + .15, h.x1 - .15, yb - .6, yb, f + .25, f + .29, w)
        for a in (h.x0 + .18, (h.x0 + h.x1) / 2, h.x1 - .18):
            g.box(a - .05, a + .05, yb - .66, yb - .56, f, f + .8, w)
        h.goods(h.x0 + .3, h.x1 - .3, f + .29, colors=('#8a4a3a', '#5a6a7a', '#c8a04a', '#6a5a4a'), kind='box', h=(.2, .42))
        g.box(h.x0 + .2, h.x1 - .2, yb - .03, yb, f + 1.15, f + 2.1, wood('#b8905c', .8, .8, .5, .3))      # board with tools
        x = h.x0 + .36
        while x < h.x1 - .3:
            q, c = r.random(), r.choice(['#b83a30', '#3a5a8a', '#d8a03a', '#4a7a4a'])
            y = yb - .06
            if q < .35:                                                           # hammer
                g.rod((x, y, f + 1.35), (x, y, f + 1.82), .014, wood('#b08050', along='z'), 5)
                g.box(x - .09, x + .09, y - .03, y + .03, f + 1.80, f + 1.88, dk)
            elif q < .7:                                                          # saw
                g.slab([(x - .05, f + 1.32), (x + .02, f + 1.30), (x + .07, f + 1.86), (x - .05, f + 1.86)], y - .008, y + .004, steel())
                g.box(x - .07, x + .09, y - .02, y + .02, f + 1.86, f + 2.0, _m(c, .4))
            else:                                                                 # spanners
                for j in range(3):
                    g.rod((x + j * .07 - .07, y, f + 1.45 + j * .05), (x + j * .07 - .07, y, f + 1.85), .012, steel(), 5)
                    g.ring(x + j * .07 - .07, 0, f + 1.88, .014, .032, y - .012, y + .012, steel(), 8)
            x += r.uniform(.22, .34)
        x = h.x0 + W * r.uniform(.25, .4)                                         # vice
        g.box(x - .10, x + .10, yb - .72, yb - .45, f + .88, f + 1.02, _m('#3a5a7a', .4))
        g.box(x - .11, x + .11, yb - .84, yb - .76, f + .90, f + 1.05, _m('#3a5a7a', .4))
        g.rod((x - .13, yb - .90, f + .95), (x + .13, yb - .90, f + .95), .012, steel(), 5)
        h.goods(h.x0 + W * .5, h.x1 - .3, f + .88, yb - .32, ('#b83a30', '#d8c8a0', '#5a6a7a'), 'jar', (.12, .2))
        lx = h.x0 + W * .55                                                       # working lamp on its chain
        with grab() as o:
            b = G('shade')
            b.rod((lx, yb - .55, _eye(h, yb - .55)), (lx, yb - .55, f + 2.30), .010, rubber(), 5)
            b.lathe([(.03, .20), (.07, .18), (.21, .02), (.22, 0), (.19, 0)], lx, yb - .55, f + 2.12, _m('#2f6a4c', .3, .1, .2), 18)
            b.ball(lx, yb - .55, f + 2.14, .065, emit('#ffe0a8', 26, 5), 10)
            b.build()
        geo.light('SPOT', (lx, yb - .60, f + 2.06), 75 * k, '#ffd090', .07, spot=140)
        if name:
            s.K.sprite(name, 'sway', U(lx), SY(_eye(h, yb - .55), yb - .55), o, amp=1.6, speed=.9)

    def _in_stock(s, h, g, k, name):
        r, f, W, yb = R(), h.z0, h.w, h.y1
        h.fill(20 * k, '#ffd0a0')
        P = _m('#5a6a70', .5, .4, .7)
        n = max(1, round(W / 1.6))
        for i in range(n):
            a, b = h.x0 + .06 + i * W / n, h.x0 + (i + 1) * W / n - .06
            for x in (a, b):
                for y in (yb - .55, yb - .06):
                    g.box(x - .025, x + .025, y - .025, y + .025, f, h.z1 - .1, P)
            z = f + .16
            while z < h.z1 - .3:
                g.box(a, b, yb - .56, yb - .04, z - .035, z, P)
                x, t = a + .06, min(.6, h.z1 - z - .1)
                while x < b - .2:
                    w = min(r.uniform(.24, .5), b - x - .03)
                    q = r.random()
                    if q < .16:
                        pass
                    elif q < .82:
                        c, hh = r.choice(['#b08a58', '#a87a4a', '#c09a68', '#8a6a4a', '#5a7a8a', '#a84a3a']), r.uniform(.2, .44)
                        g.box(x, x + w, yb - .52, yb - .1, z, z + hh, flat(c, .85))
                        g.box(x + w * .42, x + w * .58, yb - .524, yb - .1, z, z + hh + .003, flat(shade(c, .12), .6))
                        if r.random() < .5:
                            g.box(x + w * .1, x + w * .36, yb - .527, yb - .52, z + hh * .5, z + hh * .85, flat('#e8e0d0', .8))
                    else:
                        g.lathe([(w * .36, 0), (w * .38, .3), (w * .34, .3)], x + w / 2, yb - .3, z, flat(r.choice(['#8a8f94', '#c8a04a', '#3a6a5a']), .4), 14)
                    x += w + r.uniform(.02, .08)
                z += .62
        lx = h.x0 + W * r.uniform(.35, .65)
        yy = h.y0 + h.depth * .42
        z = _eye(h, yy) - .30
        with grab() as o:
            b = G('bulb')
            b.rod((lx, yy, _eye(h, yy)), (lx, yy, z), .008, rubber(), 5)
            b.lathe([(.022, .07), (.026, 0), (.02, 0)], lx, yy, z - .05, brass(), 9)
            b.ball(lx, yy, z - .09, .055, emit('#ffe0a0', 26, 5), 11, .068)
            b.build()
        geo.light('POINT', (lx, yy, z - .22), 90 * k, '#ffc880', .07)
        if name:
            s.K.sprite(name, 'sway', U(lx), SY(_eye(h, yy), yy), o, amp=2.4, speed=1.1)

    def _in_stairs(s, h, g, k, name):
        f, yb, T = h.z0, h.y1, wood('#8a5a3a', .55, .5, .7)
        n = max(5, int((h.z1 - f) / .19))
        rn = .24
        for i in range(n):                                                        # treads with a worn middle
            y, z = h.y0 + .18 + i * rn, f + (i + 1) * .19
            g.box(h.x0, h.x1, y, y + rn + .02, z - .19, z - .03, _m('#a89478', .6, .4, .8))
            g.box(h.x0, h.x1, y - .03, y + rn + .02, z - .03, z, T)
        b = h.y0 + .18 + n * rn
        W = flat('#b89a78', .85)
        for a, e in ((h.x0 - .1, h.x0), (h.x1, h.x1 + .1)):
            g.box(a, e, yb, b, f, h.z1 + 3., W)
        for sd in (0, 1):                                                         # handrails follow the flight
            x = h.x0 + .07 if sd == 0 else h.x1 - .07
            g.rod((x, h.y0 + .1, f + .95), (x, b, f + .95 + n * .19), .025, wood('#5a3420', .6, .35, .3), 7)
        geo.light('POINT', ((h.x0 + h.x1) / 2, h.y0 + 1.0, f + 2.7), 55 * k, '#ffc890', .10)
        geo.light('AREA', ((h.x0 + h.x1) / 2, b - .4, h.z1 + 1.2), 60 * k, '#c8b0ff', .8, (rad(-40), 0, 0))

    def _in_corridor(s, h, g, k, name):
        f, yb, T = h.z0, h.y1, _m('#7a5a40', .45, .3, .6)
        m = (h.x0 + h.x1) / 2
        g.box(m - .52, m + .52, yb - .05, yb, f, f + 2.2, T)                      # a door at its end with frosted light
        g.box(m - .43, m + .43, yb - .08, yb - .05, f, f + 2.1, _m('#9a6a44', .45, .3, .6))
        g.box(m - .30, m + .30, yb - .095, yb - .08, f + 1.05, f + 1.95, emit('#ffe2a8', 3, 1.9))
        g.ball(m + .34, yb - .12, f + 1.0, .035, brass(), 9)
        for x, sd in ((h.x0, 1), (h.x1, -1)):                                     # dado and picture on the side walls
            g.box(x, x + sd * .03, h.y0, yb, f, f + 1.05, _m('#6a7a68', .5, .3, .7))
        g.box(m - .4, m + .4, h.y0, yb, f + .002, f + .012, cloth('#8a3438'))
        z = min(h.z1 - .15, f + 2.75)
        y = h.y0 + h.depth * .5
        g.box(m - .5, m + .5, y - .08, y + .08, z + .03, z + .10, flat('#d8d8d8'))
        g.tube([(m - .45, y, z), (m + .45, y, z)], .025, emit('#eafff0', 18, 5), 8)
        geo.light('AREA', (m, y, z - .05), 95 * k, '#e4fff0', .9, (0, 0, 0), .3)
        h.fill(22 * k, '#d8f0e0')

    def _in_office(s, h, g, k, name):
        r, f, W, yb = R(), h.z0, h.w, h.y1
        h.lamps(38 * k, '#d8e8d0', size=1.)
        h.fill(18 * k, '#ffe0b0')
        w = wood('#6a4028', .55, .4, .5)
        a, b = h.x0 + W * .16, h.x0 + min(W * .72, W - .5)
        g.box(a, b, yb - 1.25, yb - .5, f + .70, f + .76, w)                      # desk
        for q in (a + .22, b - .22):
            g.box(q - .22, q + .22, yb - 1.18, yb - .55, f, f + .7, w)
            for j in range(3):
                g.box(q - .18, q + .18, yb - 1.20, yb - 1.18, f + .08 + j * .20, f + .25 + j * .20, w)
                g.box(q - .05, q + .05, yb - 1.22, yb - 1.20, f + .16 + j * .20, f + .18 + j * .20, brass())
        for j in range(6):
            x = r.uniform(a + .1, b - .3)
            g.rbox(x + .12, yb - .9 + r.uniform(-.15, .15), f + .76 + j * .004, .22, .3, .004, r.uniform(-.3, .3), flat(r.choice(['#efe8d8', '#e8dcc0', '#d8e0d8']), .9))
        g.box(h.x1 - .62, h.x1 - .08, yb - .62, yb - .02, f, f + 1.35, _m('#6a7a70', .4, .3, .6))        # files
        for j in range(4):
            g.box(h.x1 - .59, h.x1 - .11, yb - .635, yb - .62, f + .06 + j * .32, f + .34 + j * .32, _m('#6a7a70', .4, .3, .6))
            g.box(h.x1 - .42, h.x1 - .28, yb - .66, yb - .635, f + .22 + j * .32, f + .24 + j * .32, chrome())
        h.shelf(h.x0 + .1, h.x1 - .8, f + 1.75, .26)
        h.goods(h.x0 + .15, h.x1 - .9, f + 1.75, kind='book', colors=('#5a3a34', '#3a4a5a', '#8a7a4a', '#4a5a44', '#a89878'), h=(.2, .28))
        desk_lamp(s.K, 0, 0, at=(a + (b - a) * .28, yb - .95, f + .76), power=26 * k)

    def _in_booth(s, h, g, k, name):
        r, f, W, yb = R(), h.z0, h.w, h.y1
        dk = flat('#221c28', .4)
        g.box(h.x0, h.x1, yb - .05, yb - .001, f, h.z1, quilt('#6a3448', .26))    # padded wall
        h.lamps(78 * k, '#ffc09a', size=.8)
        h.fill(34 * k, '#ffc8a0')
        yd = h.y0 + .85
        g.box(h.x0 + .05, h.x1 - .05, yd - .35, yd + .35, f + .74, f + .80, wood('#7a4a30'))
        g.prism([(yd - .30, f + .80), (yd + .18, f + .80), (yd + .18, f + 1.06)], h.x0 + W * .22, h.x0 + W * .78, dk)     # mixing desk, tilted to the speaker
        for i in range(int(W * .56 / .07)):
            x = h.x0 + W * .22 + .05 + i * .07
            t = r.uniform(.2, .8)
            g.box(x - .012, x + .012, yd - .30 + .48 * t - .02, yd - .30 + .48 * t + .02, f + .80 + .26 * t, f + .84 + .26 * t, _m(r.choice(['#e8e0d0', '#d8483a', '#e8c040', '#4a8ac8']), .3, 0., .1))
        for i in range(2):                                                        # turntables on both sides
            x = h.x0 + W * (.11 if i == 0 else .89)
            g.box(x - .2, x + .2, yd - .22, yd + .2, f + .80, f + .92, flat('#a8a49c', .4))
            g.lathe([(.16, 0), (.16, .015), (0, .015)], x, yd, f + .92, dk, 20)
            g.lathe([(.05, 0), (.05, .004), (0, .004)], x, yd, f + .935, flat('#d8583a', .5), 12)
        x = h.x0 + W * .56
        g.tube([(x + .5, yd + .1, f + .8), (x + .55, yd, f + 1.45), (x, yd - .1, f + 1.62), (x - .02, yd - .1, f + 1.5)], .012, steel(), 6)        # microphone on its arm
        g.lathe([(.045, -.09), (.055, 0), (.045, .09), (0, .10)], x - .02, yd - .1, f + 1.42, _m('#b8bcc4', .25, 0., .2, metal=.8), 12)
        for i in range(3):                                                        # needles in lit dials on the rack behind
            a = h.x0 + W * .5 + (i - 1) * .42
            g.box(a - .17, a + .17, yb - .16, yb - .04, f + 1.55, f + 1.80, dk)
            g.box(a - .14, a + .14, yb - .17, yb - .16, f + 1.59, f + 1.76, emit('#ffd890', 3, 1.7))
            t = r.uniform(-.8, .8)
            g.rod((a, yb - .18, f + 1.60), (a + .09 * math.sin(t), yb - .18, f + 1.60 + .13 * math.cos(t)), .005, dk, 4)
        with grab() as o:
            b = G('on air')
            b.box(h.x0 + W * .5 - .34, h.x0 + W * .5 + .34, yb - .14, yb - .04, f + 2.02, f + 2.24, flat('#3a1418', .4))
            b.box(h.x0 + W * .5 - .30, h.x0 + W * .5 + .30, yb - .15, yb - .14, f + 2.05, f + 2.21, emit('#ff4a3a', 7, 2.4))
            b.build()
            text('ON AIR', h.x0 + W * .5, f + 2.13, .11, flat('#fff0e0', .5), 'BebasNeue-Regular.ttf', y=yb - .155, ext=.001, bev=0., name='sign sharp flat')
            geo.light('POINT', (h.x0 + W * .5, yb - .5, f + 2.1), 12 * k, '#ff5040', .1)
        if name:
            a = h.x0 + W * .5
            s.K.flicker(name, (U(a - .8), U(a + .8), SY(f + 2.6, yb), SY(f + 1.3, yb)), o, 'slow')

    # ---- doors
    def door(s, u, w=.95, h=2.1, style='panel', color='#7a3a2c', frame=None, sign=None, lit='#ffd890', view_='street_dusk', label=None, gap=0., name=None, plate='#e8e0c8'):
        """style: swing (round porthole, kick plate), double (two of them), panel (transom above), glass (street door seen from inside: view_, label, shop bell),
        steel (fire door with wired pane and push bar), bolted (planks, bars, bolts), restroom (louvre and figure), sliding (steel-clad, on a rail),
        roller (w, h of a garage), barn. lit = colour of the light behind panes and under the door (None = dark); gap = height of that strip of light;
        sign = plate above or on the door; name = bell or lamp in the game. w, h in metres. Returns x"""
        x, d, r = X(u), s.d, R()
        hw = w / 2
        T = _m(frame, .45, .3, .5) if frame else s.trim
        m = _m(color, .42, .3, .55, under='#6a5a4c')
        tr = .42 if style in ('panel', 'glass') else 0.
        g = G('door')
        if style in ('sliding', 'barn'):
            return s._sliding(x, w, h, style, m, sign, lit)
        u0, u1 = U(x - hw), U(x + hw)
        s.hole(u0, u1, SY(h + tr, d))
        c = .11
        if style == 'roller':
            return s._roller(x, hw, h, color, sign, lit)
        for sd in (-1, 1):
            a, b = sorted((x + sd * hw, x + sd * (hw + c)))
            g.box(a, b, d - .05, d + .20, 0, h + tr, T)
            a, b = sorted((x + sd * (hw - .01), x + sd * (hw + c + .02)))
            g.box(a, b, d - .065, d, 0, .24, T)
        g.box(x - hw - c - .03, x + hw + c + .03, d - .07, d + .20, h + tr, h + tr + .13, T)
        g.box(x - hw - c - .07, x + hw + c + .07, d - .11, d + .01, h + tr + .13, h + tr + .18, T)
        g.quad(x - hw, x + hw, 0, h + tr, d + .29, flat('#1c1826', .9))
        g.quadz(x - hw, x + hw, d - .02, d + .3, .012, _m('#5a4438', .5, .4, .8))
        y = d + .10
        if gap and lit:
            g.quad(x - hw, x + hw, 0, gap, y + .02, emit(lit, 9, 3.0))
            geo.light('AREA', (x, d - .03, .06), 7, lit, w * .9, (rad(-50), 0, 0), .08)
        if tr:                                                                    # light over the door
            g.box(x - hw, x + hw, d + .04, d + .16, h, h + .05, T)
            g.box(x - .014, x + .014, d + .08, d + .12, h, h + tr, T)
            if style == 'panel':
                g.quad(x - hw, x + hw, h + .05, h + tr, d + .12, emit(lit, 2.6, 1.5) if lit else flat('#2a2838', .2))
        def leaf(a, b, hinge):
            """one door leaf between a and b"""
            z0, z1, W, k = gap, h, b - a, (a + b) / 2
            hx = b - .11 if hinge < 0 else a + .11                                # the handle side
            if style in ('swing', 'double'):
                g.box(a + .006, b - .006, y, y + .05, z0, z1, m)
                g.box(a + .03, b - .03, y - .012, y, z0 + .02, .34, chrome())
                g.box(hx - .05, hx + .05, y - .012, y, 1.0, 1.36, chrome())
                zc, R0 = h * .74, min(.17, W * .27)
                g.lathe([(0, -.004), (R0, -.004)], k, y - .001, zc, emit(lit, 3, 1.9) if lit else flat('#2a2838', .15), 24, 'y')
                g.ring(k, 0, zc, R0 - .01, R0 + .05, y - .035, y + .01, chrome(), 24)
                for q in range(8):
                    t = q * math.pi / 4
                    g.ball(k + (R0 + .02) * math.cos(t), y - .036, zc + (R0 + .02) * math.sin(t), .010, steel(), 5)
            elif style in ('panel', 'restroom', 'glass'):
                st = .105
                for p in ((a, a + st, z0, z1), (b - st, b, z0, z1), (a, b, z0, z0 + .22), (a, b, z1 - .12, z1), (a, b, .92, 1.06)):
                    g.box(p[0], p[1], y, y + .05, p[2], p[3], m)
                if style == 'glass':
                    g.box(a + st, b - st, y + .015, y + .035, z0 + .2, .92, m)
                    g.box(a + st + .05, b - st - .05, y, y + .016, z0 + .3, .84, m)
                elif style == 'restroom':
                    for q in range(9):                                            # louvre below
                        z = z0 + .27 + q * .07
                        g.prism([(y + .005, z), (y + .045, z + .035), (y + .045, z + .05), (y + .005, z + .015)], a + st, b - st, m)
                    g.box(a + st, b - st, y + .046, y + .05, z0 + .2, .92, flat('#2a2230'))
                    g.box(a + st, b - st, y + .015, y + .035, 1.06, z1 - .12, m)
                else:
                    n = 2
                    for q0, q1 in ((z0 + .22, .92), (1.06, z1 - .12)):
                        for q in range(n):
                            e, f = a + st + q * (W - 2 * st) / n, a + st + (q + 1) * (W - 2 * st) / n
                            if q:
                                g.box(e - .035, e + .035, y, y + .05, q0, q1, m)
                            g.box(e, f, y + .025, y + .04, q0, q1, m)
                            g.box(e + .07, f - .07, y + .008, y + .03, q0 + .07, q1 - .07, m)
                g.ball(hx, y - .055, .99, .034, brass(), 10)
                g.box(hx - .03, hx + .03, y - .012, y, .88, 1.10, brass())
            elif style == 'steel':
                g.box(a + .006, b - .006, y, y + .06, z0, z1, m)
                for q0, q1 in ((.10, .80), (1.12, z1 - .12)):
                    g.box(a + .08, b - .08, y - .010, y, q0, q1, m)
                for q in range(9):
                    for e in (a + .04, b - .04):
                        g.lathe([(.014, 0), (.010, -.010), (0, -.012)], e, y, .1 + q * (z1 - .2) / 8, steel(), 6, 'y')
                g.box(a + .10, b - .10, y - .09, y - .055, .97, 1.03, chrome())   # push bar
                for e in (a + .12, b - .12):
                    g.box(e - .03, e + .03, y - .09, y, .95, 1.05, steel())
                q0, q1 = k - .15, k + .15
                g.box(q0 - .03, q1 + .03, y - .025, y, 1.42, 1.82, steel())
                g.box(q0, q1, y - .03, y - .024, 1.45, 1.79, emit(lit, 2.4, 1.3) if lit else flat('#2a2838', .15))
                for q in range(5):
                    g.box(q0 + q * .066 - .003, q0 + q * .066 + .003, y - .034, y - .03, 1.45, 1.79, flat('#5a6064'))
                    g.box(q0, q1, y - .034, y - .03, 1.47 + q * .075, 1.476 + q * .075, flat('#5a6064'))
                n = 7
                for q in range(n):                                                # striped foot
                    e = a + .02 + q * (W - .04) / n
                    g.slab([(e, z0 + .02), (e + W / n * .5, z0 + .02), (e + W / n * .5 + .05, z0 + .11), (e + .05, z0 + .11)], y - .014, y - .008, flat('#e0b030', .6))
            else:                                                                 # bolted
                P = wood(color, .5, .7, .8, 1.3, 'z', .5) if isinstance(color, str) else color
                n = max(4, round(W / .17))
                for q in range(n):
                    g.box(a + q * W / n + .004, a + (q + 1) * W / n - .004, y, y + .06, z0, z1, P)
                for z in (.38, 1.05, z1 - .34):
                    g.box(a + .01, b - .01, y - .035, y, z - .06, z + .06, iron())
                    for q in range(n):
                        g.lathe([(.018, 0), (.012, -.014), (0, -.016)], a + (q + .5) * W / n, y - .035, z, steel(), 6, 'y')
                for z in (.72, 1.48):                                             # big sliding bolts, a bar across, a padlock
                    g.box(b - .40, b - .04, y - .05, y - .01, z - .05, z + .05, iron())
                    g.rod((b - .46, y - .055, z), (b + .10, y - .055, z), .022, steel(), 8)
                    g.ball(b - .42, y - .075, z, .03, steel(), 8)
                g.box(x - hw - .22, x + hw + .22, d - .13, d - .06, 1.16, 1.29, wood('#7a5a3a', .6, .8, .6, 1.4))
                for sd in (-1, 1):
                    e = x + sd * (hw + .06)
                    g.box(e - .035, e + .035, d - .15, d - .02, 1.10, 1.16, iron())
                    g.box(e - .035, e + .035, d - .15, d - .13, 1.10, 1.33, iron())
        if style == 'double':
            leaf(x - hw, x - .004, -1)
            leaf(x + .004, x + hw, 1)
        else:
            leaf(x - hw, x + hw, -1)
        if style != 'bolted':
            for z in (.25, h - .3):                                               # hinges
                g.box(x - hw - .015, x - hw + .025, y - .02, y + .02, z - .06, z + .06, brass())
        if style == 'glass':
            q0, q1, z0, z1 = x - hw + .105, x + hw - .105, 1.06, h - .12
            p = G('pane noink flat')
            p.quad(q0, q1, z0, z1, y + .03, glass(refl=.05, dirt=.08))
            p.quad(x - hw, x + hw, h + .05, h + tr, d + .13, glass(refl=.05, dirt=.1))
            p.build()
            view(view_, x - hw, x + hw, z0, h + tr, 1.2)
            geo.light('AREA', (x, d - .02, 1.5), 16 * VIEWS[view_]['k'], VIEWS[view_]['c'], .7, (rad(-60), 0, 0), .9)
            if label:
                for i, t in enumerate(label.split('|')):
                    o = text(t, x, 1.62 - i * .16, .12 if i == 0 else .08, flat('#e8c870', .5), 'BebasNeue-Regular.ttf', y=y + .045, ext=.001, bev=0., name='back sharp flat')
                    k = min(1., (w - .3) / max(o.dimensions.x, .01))
                    o.scale = (-k, k, 1)
            with grab() as o:                                                     # the bell that announces everybody
                b = G('bell')
                bx = x + hw - .16
                b.tube([(bx, d - .02, h + tr + .05), (bx - .02, d - .20, h + tr + .07), (bx - .10, d - .24, h + tr + .02), (bx - .13, d - .24, h + tr - .06)], .009, brass(), 5)
                b.lathe([(.062, -.10), (.052, -.05), (.034, -.015), (0, 0)], bx - .13, d - .24, h + tr - .05, brass(), 14)
                b.ball(bx - .13, d - .24, h + tr - .155, .016, iron(), 6)
                b.build()
            if name:
                s.K.sprite(name, 'sway', U(bx - .02), SY(h + tr + .07, d - .2), o, amp=2.5, speed=2.6)
        elif style == 'steel':
            zz = h + tr + .40                                                     # caged lamp over the door
            with grab() as o:
                b = G('lamp')
                b.box(x - .13, x + .13, d - .06, d, zz - .10, zz + .10, iron())
                b.ball(x, d - .12, zz, .085, emit(lit if lit else '#ff5040', 10, 3.2), 12)
                for q in range(4):
                    t = q * math.pi / 4
                    b.tube([(x + .10 * math.cos(t) * e, d - .12 - .10 * math.sqrt(max(0, 1 - e * e)), zz + .10 * math.sin(t) * e) for e in (-1, -.7, 0, .7, 1)], .007, iron(), 4)
                b.build()
                geo.light('POINT', (x, d - .42, zz - .05), 26, lit or '#ff5040', .08)
            if name:
                s.K.flicker(name, (u - 34, u + 34, SY(zz + 1., d), 230), o, 'blink', period=2.6, duty=.6)
        g.build()
        if sign:
            if style == 'restroom':
                zz = 1.66
                b = G('figures')
                b.box(x - .21, x + .21, y - .012, y - .002, zz - .16, zz + .16, _m(plate, .4, .1, .3))
                for e, sk in ((-.10, 0), (.10, 1)):
                    q = flat('#2a3444', .5)
                    b.lathe([(.030, -.004), (0, -.005)], x + e, y - .012, zz + .095, q, 12, 'y')
                    b.slab([(x + e - (.055 if sk else .032), zz - .06), (x + e + (.055 if sk else .032), zz - .06), (x + e + .034, zz + .055), (x + e - .034, zz + .055)], y - .017, y - .012, q)
                    for t in (-.016, .016):
                        b.box(x + e + t - .011, x + e + t + .011, y - .017, y - .012, zz - .125, zz - .05, q)
                b.build()
                text(sign, x, h + tr + .30, .15, flat('#f0e0b8', .4), 'BebasNeue-Regular.ttf', y=d - .03, ext=.01, bev=.002, name='sign sharp')
            else:
                zz, ln = (h + tr + .36, max(.6, len(sign) * .115)) if style != 'steel' else (h + tr + .78, max(.7, len(sign) * .125))
                b = G('plate')
                b.box(x - ln / 2, x + ln / 2, d - .035, d, zz - .125, zz + .125, _m(plate, .4, .2, .5))
                b.box(x - ln / 2 + .025, x + ln / 2 - .025, d - .04, d - .034, zz - .10, zz + .10, _m(plate, .4, .1, .3))
                b.build()
                text(sign, x, zz, .13, flat('#a83028' if plate == '#e8e0c8' else '#f4ecd8', .5), 'BebasNeue-Regular.ttf', y=d - .045, ext=.002, bev=0., width=min(ln - .14, len(sign) * .085), name='sign sharp')
        return x

    def _roller(s, x, hw, h, color, sign, lit):
        """garage door rolled down, with a strip of panes that shows the street"""
        g, d = G('roller'), s.d
        m, T = corrugated(color, .12, .35, .8, 'z') if isinstance(color, str) else color, steel()
        for sd in (-1, 1):
            a, b = sorted((x + sd * hw, x + sd * (hw - .10)))
            g.box(a, b, d - .08, d + .16, 0, h, T)
        za, zb = h * .60, h * .74
        z = .10
        while z < h - .02:
            t = min(z + .22, h)
            if not (z < zb and t > za):
                g.box(x - hw + .08, x + hw - .08, d + .06, d + .10, z + .008, t - .004, m)
                g.box(x - hw + .08, x + hw - .08, d + .045, d + .06, z + .06, t - .06, m)
            z = t
        g.box(x - hw + .08, x + hw - .08, d + .04, d + .11, .02, .11, flat('#d8a830', .5))
        g.box(x - hw + .08, x + hw - .08, d + .03, d + .10, 0, .03, rubber())
        n = max(2, round(2 * hw / .8))
        for i in range(n + 1):
            e = x - hw + .10 + i * (2 * hw - .2) / n
            g.box(e - .05, e + .05, d + .045, d + .10, za - .02, zb + .02, T)
        g.box(x - hw, x + hw, d + .045, d + .10, za - .05, za, T)
        g.box(x - hw, x + hw, d + .045, d + .10, zb, zb + .05, T)
        g.lathe([(.24, -hw - .1), (.24, hw + .1)], x, d - .16, h + .22, m, 18, 'x')                # the drum with its chain
        for sd in (-1, 1):
            g.box(x + sd * (hw + .1) - .03, x + sd * (hw + .1) + .03, d - .44, d, h - .06, h + .5, T)
        for q in (.0, .05):
            g.rod((x + hw + .18 + q, d - .16, h + .2), (x + hw + .18 + q, d - .10, .7), .008, T, 4)
        g.box(x - .22, x + .22, d + .02, d + .06, .30, .34, chrome())
        g.build()
        p = G('pane noink flat')
        p.quad(x - hw + .1, x + hw - .1, za, zb, d + .08, glass(refl=.05, dirt=.3))
        p.build()
        view('street_dusk', x - hw, x + hw, za, zb, 1.2, horizon=SY(za, d) + 4)
        o = geo.light('SPOT', (x + 5.2, d + 13., h * .7 + 6.6), 2600, '#ff9a58', .08)               # the strip of panes on the floor
        o.data.spot_size, o.data.spot_blend = 2 * math.atan((hw + .1) / 15.5), .06
        geo.aim(o, (x, d, (za + zb) / 2))
        geo.light('AREA', (x, d - .03, (za + zb) / 2), 40, '#ffb890', hw * 1.8, (rad(-60), 0, 0), zb - za)
        if sign:
            text(sign, x, h * .32, .34, flat('#e8d8b0', .7), 'StardosStencil-Bold.ttf', y=d + .040, ext=.001, bev=0., width=min(len(sign) * .24, hw * 1.6), name='sign sharp flat')
        return x

    def _sliding(s, x, w, h, style, m, sign, lit):
        """a warehouse door on rollers, half a step in front of the wall, open by a hand's breadth"""
        g, d, hw = G('sliding'), s.d, w / 2
        s.hole(U(x - hw + .06), U(x + hw - .06), SY(h - .05, d), casing=.02)
        s.clear(U(x - hw - .1), U(x + hw + .1), SY(h + .12, d), 400)
        T = steel()
        g.quad(x - hw, x + hw, 0, h, d + .29, flat('#1a1724', .9))
        a, b = x - hw + (.10 if lit else 0), x + hw + (.10 if lit else 0)
        if lit:
            g.quad(x - hw + .02, x - hw + .16, 0, h - .05, d + .20, emit(lit, 5, 2.4))
            geo.light('AREA', (x - hw + .08, d - .05, h * .5), 14, lit, .12, (rad(-90), 0, rad(-20)), h * .9)
        y = d - .16
        if style == 'barn':
            n = max(4, round(w / .22))
            P = wood('#8a4a3a', .5, .75, .8, 1.3, 'z', .5)
            for i in range(n):
                g.box(a + i * w / n + .004, a + (i + 1) * w / n - .004, y, y + .05, .04, h, P)
        else:
            g.box(a, b, y, y + .05, .04, h, m)
            for i in range(1, max(2, round(w / .9))):
                e = a + i * w / max(2, round(w / .9))
                g.box(e - .012, e + .012, y - .008, y, .04, h, m)
        F = m if style != 'barn' else wood('#6a382c', .5, .75, .8, 1.3)
        for p in ((a, a + .13, .04, h), (b - .13, b, .04, h), (a, b, .04, .20), (a, b, h - .16, h), (a, b, h * .5 - .07, h * .5 + .07)):
            g.box(p[0], p[1], y - .035, y, p[2], p[3], F)
        for z0, z1 in ((.20, h * .5 - .07), (h * .5 + .07, h - .16)):              # braces
            for q0, q1 in (((a + .13, z0), (b - .13, z1)), ((a + .13, z1), (b - .13, z0))):
                n = math.hypot(q1[0] - q0[0], q1[1] - q0[1])
                nx, nz = -(q1[1] - q0[1]) / n * .05, (q1[0] - q0[0]) / n * .05
                p = [(q0[0] - nx, q0[1] - nz), (q1[0] - nx, q1[1] - nz), (q1[0] + nx, q1[1] + nz), (q0[0] + nx, q0[1] + nz)]
                g.slab(p, y - .025, y - .002, F)
        g.box(x - hw * 1.25, x + w * 1.05, d - .20, d - .13, h + .12, h + .20, iron())                  # rail, rollers, stops
        for e in (a + w * .16, b - w * .16):
            g.box(e - .035, e + .035, y - .03, y + .03, h - .10, h + .14, T)
            g.lathe([(.09, -.03), (.09, .03), (0, .03)], e, y + .0, h + .24, T, 14, 'y')
            g.lathe([(.09, -.03), (0, -.035)], e, y, h + .24, T, 14, 'y')
        for e in (x - hw * 1.2, x + w * .3, x + w):
            g.box(e - .04, e + .04, d - .13, d, h + .10, h + .30, iron())
        g.tube([(a + .30, y - .02, 1.0), (a + .30, y - .10, 1.0), (a + .30, y - .10, 1.4), (a + .30, y - .02, 1.4)], .018, T, 6)
        g.build()
        if sign:
            text(sign, (a + b) / 2, h * .73, .30, flat('#e8dcc0', .7), 'StardosStencil-Bold.ttf', y=y - .04, ext=.001, bev=0., width=min(w * .7, len(sign) * .22), name='sign sharp flat')
        return x

    # ---- ways up
    def stairs(s, u0, u1, y=104, up='right', deep=1.0, mat=None, wall_c=None, runner='#8a3038', under='door', open_=True, sign=None, name=None):
        """flight along the wall, from the floor at u0 up to the screen line y at u1 (up='right') or the other way round ('left'),
        with a landing and an opening at the top (open_), newel, balusters, runner; under = door (cupboard), boxes or None"""
        g, d, K, r = G('stairs'), s.d, s.K, R()
        T = _m(mat, .45, .3, .6) if mat else s.trim
        W = _m(wall_c or s.dado_c, .45, .3, .6)
        zt = Z(y, d)
        n = max(6, round(zt / .20))
        a, b = X(u0), X(u1)
        land = 1.05
        sd = 1 if up == 'right' else -1
        x0 = a if sd > 0 else b                                                   # foot of the flight, its direction is sd
        L = abs(b - a) - land
        run, rise = L / (n - 1), zt / n
        yf = d - deep
        for i in range(n):
            e0, e1 = x0 + sd * i * run, x0 + sd * ((i + 1) * run if i < n - 1 else (n - 1) * run + land)
            z = (i + 1) * rise
            p, q = min(e0, e1), max(e0, e1)
            g.box(p, q, yf + .05, d, 0 if i == 0 else z - rise * 1.2, z - .04, W)
            g.box(p - (.03 if sd > 0 else 0), q + (0 if sd > 0 else .03), yf - .02, d, z - .04, z, wood('#8a5a38', .55, .45, .6))
            if runner and i < n - 1:
                g.box(p - (.035 if sd > 0 else 0), q + (0 if sd > 0 else .035), yf + .24, d - .2, z - .045, z + .012, cloth(runner))
        # the side towards us: string board, panels below
        lo, hi = x0 + sd * .02, x0 + sd * (n - 1) * run
        prof = [(x0, 0), (x0 + sd * (abs(b - a)), 0), (x0 + sd * abs(b - a), zt - .04), (hi, zt - .04), (x0, rise - .04)]
        g.slab(prof if sd > 0 else prof[::-1], yf, yf + .05, W)
        st = [(x0, .0), (x0 + sd * .0, rise - .04), (hi, zt - .04), (x0 + sd * abs(b - a), zt - .04), (x0 + sd * abs(b - a), zt - .30), (hi + sd * .05, zt - .30), (x0 + sd * .30, .0)]
        g.slab(st[::-1] if sd > 0 else st, yf - .035, yf + .01, T)
        e = x0 + sd * 1.0
        while abs(e - x0) < abs(b - a) - .5:                                      # raised fields that follow the slope
            w = min(.72, abs(b - a) - abs(e - x0) - .1)
            top = lambda q: min(zt - .42, (abs(q - x0) / run) * rise - .24)
            t0, t1 = top(e + sd * .06), top(e + sd * (w - .06))
            if min(t0, t1) > .34:
                g.slab([(p, q) for p, q in ([(e + sd * .06, .16), (e + sd * (w - .06), .16), (e + sd * (w - .06), t1), (e + sd * .06, t0)][::sd])], yf - .02, yf, W)
            e += sd * .78
        if under == 'door':                                                       # the cupboard everybody's junk ends in
            q = x0 + sd * (abs(b - a) - .62)
            hh = min(1.75, zt - .5)
            g.box(q - .42, q + .42, yf - .045, yf, 0, hh + .08, T)
            g.box(q - .35, q + .35, yf - .065, yf - .04, .02, hh, W)
            g.box(q - .26, q + .26, yf - .08, yf - .06, .14, hh * .46, W)
            g.box(q - .26, q + .26, yf - .08, yf - .06, hh * .54, hh - .12, W)
            g.ball(q - sd * .28, yf - .11, .95, .03, brass(), 8)
        # rail
        zz = lambda q: rise + abs(q - x0) / run * rise if abs(q - x0) < (n - 1) * run else zt
        H = .92
        for i in range(n):
            for f in (.25, .75):
                q = x0 + sd * (i + f) * run
                if i < n - 1 or f < .5:
                    g.lathe([(.014, 0), (.024, .10), (.014, .22), (.018, .5), (.014, H)], q, yf + .06, (i + 1) * rise, T, 6)
        q = x0 + sd * ((n - 1) * run + .30)
        while abs(q - x0) < abs(b - a) - .06:
            g.lathe([(.014, 0), (.024, .10), (.014, .22), (.018, .5), (.014, H)], q, yf + .06, zt, T, 6)
            q += sd * .16
        rail = wood('#5a3420', .6, .35, .3)
        g.tube([(x0 - sd * .02, yf + .06, rise + H), (hi, yf + .06, zt + H), (x0 + sd * abs(b - a), yf + .06, zt + H)], .038, rail, 8)
        for q, z in ((x0 - sd * .06, 0), (hi + sd * .02, zt - .3), (x0 + sd * (abs(b - a) - .06), zt - .3)):         # newel posts
            t = H + (rise if z == 0 else .3) + .12
            g.box(q - .065, q + .065, yf - .02, yf + .13, z, z + t, T)
            g.box(q - .085, q + .085, yf - .04, yf + .15, z + t, z + t + .04, T)
            g.ball(q, yf + .055, z + t + .11, .075, T, 12)
        if open_:                                                                 # where it leads: a lit landing round the corner
            c0, c1 = sorted((hi + sd * .06, x0 + sd * (abs(b - a) - .04)))
            s.holes.append((c0, c1, zt - .001, zt + 2.05))
            s.gaps.append((c0 - .12, c1 + .12, zt - .1, zt + 2.17))
            for p, q, z0, z1 in ((c0 - .10, c0, zt, zt + 2.05), (c1, c1 + .10, zt, zt + 2.05), (c0 - .14, c1 + .14, zt + 2.05, zt + 2.17)):
                g.box(p, q, d - .05, d + .31, z0, z1, T)
            h = G('landing')
            h.box(c0 - .4, c1 + .4, d + .3, d + 1.7, zt - .1, zt, wood('#6a4a34'))
            h.box(c0 - .4, c1 + .4, d + 1.6, d + 1.7, zt, zt + 2.6, roomwall('#c89a70', '#ffb868', .7, zt, zt + 2.2))
            h.box(c0 - .5, c0 - .4, d + .3, d + 1.7, zt, zt + 2.6, flat('#a88060'))
            h.box(c1 + .4, c1 + .5, d + .3, d + 1.7, zt, zt + 2.6, flat('#a88060'))
            m = (c0 + c1) / 2
            h.box(m - .17, m + .17, d + 1.57, d + 1.6, zt + .95, zt + 1.4, brass())
            h.box(m - .13, m + .13, d + 1.56, d + 1.57, zt + .99, zt + 1.36, flat('#5a7a8a', .6))
            h.build()
            geo.light('POINT', (m, d + .8, zt + 1.75), 42, '#ffc07a', .1)
        if sign:
            text(sign, (hi + x0 + sd * abs(b - a)) / 2, zt + 2.30, .14, flat('#f0dca8', .4), 'BebasNeue-Regular.ttf', y=d - .02, ext=.01, bev=.002, name='sign sharp')
        g.build()
        if under == 'boxes':
            q = x0 + sd * (abs(b - a) - .8)
            stack(K, U(q), SY(0, yf - .1), 3)
        return zt

    def ladder(s, u, y=70, hatch=True, w=.46, out=.16, mat=None, lit='#ffd090', cage=False, name=None):
        """iron (or, with mat, wooden) ladder on the wall from the floor to a hatch at screen line y, light falling through it"""
        g, d, x, m = G('ladder'), s.d, X(u), mat or _m('#c8a040', .5, .5, .6)
        zt = Z(y, d)
        top = zt + (.0 if hatch else .7)
        for sd in (-1, 1):
            g.box(x + sd * w / 2 - .022, x + sd * w / 2 + .022, d - out - .03, d - out + .03, 0, top, m)
            z = .5
            while z < top - .2:
                g.box(x + sd * w / 2 - .015, x + sd * w / 2 + .015, d - out, d, z - .02, z + .02, m)
                z += 1.35
        z = .28
        while z < top - .1:
            g.rod((x - w / 2, d - out, z), (x + w / 2, d - out, z), .017, m, 6)
            z += .30
        if cage:
            z = 2.3
            while z < top:
                g.tube([(x + .36 * math.cos(t), d - out - .02 - .5 * math.sin(t), z) for t in (math.pi * k / 8 for k in range(9))], .014, m, 5)
                z += .75
            for k in (2, 4, 6):
                t = math.pi * k / 8
                g.rod((x + .36 * math.cos(t), d - out - .02 - .5 * math.sin(t), 2.3), (x + .36 * math.cos(t), d - out - .02 - .5 * math.sin(t), top - .1), .012, m, 5)
        if hatch:                                                                 # a square of light in the wall, its two flaps open
            W, H = .92, 1.0
            s.holes.append((x - W / 2, x + W / 2, zt, zt + H))
            s.gaps.append((x - W / 2 - .15, x + W / 2 + .15, zt - .12, zt + H + .12))
            P = wood('#6a4a34', .5, .7, .7, 1.2, 'z')
            for a, b, z0, z1 in ((x - W / 2 - .09, x - W / 2, zt - .09, zt + H + .09), (x + W / 2, x + W / 2 + .09, zt - .09, zt + H + .09), (x - W / 2, x + W / 2, zt + H, zt + H + .09), (x - W / 2, x + W / 2, zt - .09, zt)):
                g.box(a, b, d - .06, d + .30, z0, z1, P)
            for sd in (-1, 1):
                v = len(g.v)
                g.box(0, .44, -.03, .02, zt + .02, zt + H - .02, P)
                for q in (.2, H - .2):
                    g.box(.02, .42, -.055, -.03, zt + q - .04, zt + q + .04, iron())
                if sd < 0:
                    g.v[v:] = [(-a, b, c) for a, b, c in g.v[v:]]
                    for i in range(len(g.f)):
                        if min(g.f[i]) >= v:
                            g.f[i] = tuple(reversed(g.f[i]))
                g.turn(sd * -.35, 0, 0, v)
                g.shift(x + sd * (W / 2 + .02), d - .06, 0, v)
            g.box(x - 1., x + 1., d + 1.5, d + 1.6, zt - .6, zt + H + .4, roomwall('#a87a50', lit, 1.0, zt - .4, zt + H))
            for i in range(3):
                g.box(x - .4 + i * .3, x - .16 + i * .3, d + 1.1, d + 1.4, zt - .5, zt - .12 + .13 * (i % 2), flat(['#8a6a4a', '#5a6a6a', '#a07a4a'][i]))
            geo.light('POINT', (x + .1, d + .8, zt + H - .2), 30, lit, .1)
            o = geo.light('SPOT', (x, d - .05, zt + H * .8), 70, lit, .12, spot=100)
            geo.aim(o, (x, d - 1.6, 0))
        g.build()
        return zt

    # ---- the zone above the rail
    def truss(s, y=58, kind='steel', shape='flat', h=1.35, d=-1.0, u0=None, u1=None, bay=None, mat=None, hoist=None, stuff=True):
        """roof truss in front of the upper wall; y = its lower chord. kind: steel (riveted angles), timber (king posts, straps, braces);
        shape: flat, or gable (the roof slopes down to both ends of the room, dark boards above it); hoist = u of a chain hoist or pulley block
        (timber); stuff = things people have stored up there"""
        a, b, r = X(s.u0 if u0 is None else u0), X(s.u1 if u1 is None else u1), R()
        g, z0 = G('truss'), Z(y, d)
        x0, x1 = X(0), X(s.K.W)
        mid = (x0 + x1) / 2
        if shape == 'gable':                                                      # height of the upper chord along the room
            peak, eave = z0 + (Z(-16, d) - z0), z0 + .25
            up = lambda x: eave + (peak - eave) * max(0., 1 - abs(x - mid) / (mid - x0))
        else:
            up = lambda x: z0 + h
        if kind == 'steel':
            m = _m(mat or '#6a4a44', .55, .55, .8, under='#8a5a3a')
            t = .075
            n = max(2, round((b - a) / (bay or 1.5)))
            w = (b - a) / n
            g.box(a, b, d - t, d - .02, z0 - .07, z0 + .07, m)                     # lower chord: two angles back to back
            g.box(a, b, d - t - .10, d - t, z0 - .07, z0 - .05, m)
            xs = [a + i * w for i in range(n + 1)]
            for i in range(n):
                p, q = xs[i], xs[i + 1]
                if shape == 'gable' and p < mid < q:                               # the ridge
                    g.slab([(p, up(p) - .07), (mid, peak - .07), (mid, peak + .07), (p, up(p) + .07)], d - t, d - .02, m)
                    g.slab([(mid, peak - .07), (q, up(q) - .07), (q, up(q) + .07), (mid, peak + .07)], d - t, d - .02, m)
                else:
                    g.slab([(p, up(p) - .07), (q, up(q) - .07), (q, up(q) + .07), (p, up(p) + .07)], d - t, d - .02, m)
                if min(up(p), up(q)) - z0 > .3:
                    e, f = ((p, z0), (q, up(q))) if (i % 2 == 0) == (shape == 'flat' or p < mid) else ((p, up(p)), (q, z0))
                    k = math.hypot(f[0] - e[0], f[1] - e[1])
                    nx, nz = -(f[1] - e[1]) / k * .045, (f[0] - e[0]) / k * .045
                    g.slab([(e[0] - nx, e[1] - nz), (f[0] - nx, f[1] - nz), (f[0] + nx, f[1] + nz), (e[0] + nx, e[1] + nz)], d - .05, d - .025, m)
            for i, x in enumerate(xs):
                if up(x) - z0 > .3:
                    g.box(x - .04, x + .04, d - .055, d - .03, z0, up(x), m)
                for z in {z0, up(x)}:                                             # gusset plates with rivets
                    g.slab([(x - .20, z - .10), (x + .20, z - .10), (x + .24, z), (x + .12, z + .17), (x - .12, z + .17), (x - .24, z)] if z == z0 else
                           [(x - .12, z - .17), (x + .12, z - .17), (x + .24, z), (x + .20, z + .10), (x - .20, z + .10), (x - .24, z)], d - t - .015, d - t, m)
                    for q in (-.13, 0, .13):
                        g.lathe([(.020, 0), (.013, -.014), (0, -.016)], x + q, d - t - .015, z, m, 6, 'y')
        else:
            m, mz = wood(mat or '#5e4230', .5, .75, .6, 1.4, tone=.25), wood(mat or '#5e4230', .5, .75, .6, 1.4, 'z', .25)
            g.box(a, b, d - .28, d, z0 - .15, z0 + .15, m)                         # tie beam
            n = max(2, round((b - a) / (bay or 4.6)))
            w = (b - a) / n
            for i in range(n):
                p, q = a + i * w, a + (i + 1) * w
                c = (p + q) / 2
                H = min(2.4, h * 1.5) if shape == 'flat' else max(.5, up(c) - z0)
                g.box(c - .13, c + .13, d - .24, d - .02, z0 + .15, z0 + H + .2, mz)                          # king post
                for sd in (-1, 1):
                    e = c + sd * w / 2
                    if shape == 'flat':
                        pr = [(e - sd * .10, z0 + .15), (e - sd * .50, z0 + .15), (c + sd * .12, z0 + H - .18), (c + sd * .12, z0 + H + .10)]          # rafters
                        g.slab(pr if sd < 0 else pr[::-1], d - .22, d - .04, m)
                    k = min(H * .62, 1.05)
                    pr = [(c + sd * .13, z0 + .15), (c + sd * .13, z0 + .42), (c + sd * (.13 + k), z0 + .15 + k), (c + sd * (.33 + k), z0 + .02 + k)]
                    if shape == 'flat':
                        g.slab(pr[::-1] if sd > 0 else pr, d - .19, d - .07, m)
                g.box(c - .16, c + .16, d - .30, d - .27, z0 - .16, z0 + .55, iron())                          # stirrup
                for q0 in (-.02, .28, .45):
                    g.lathe([(.028, 0), (.028, -.03), (0, -.035)], c, d - .30, z0 + q0, steel(), 8, 'y')
                g.box(p - .22, p + .22, d - .30, d, z0 - .34, z0 - .15, m)                                     # corbel
            if shape == 'gable':
                for p, q in (((x0 - 1.5, eave - .3), (mid, peak)), ((mid, peak), (x1 + 1.5, eave - .3))):
                    g.slab([(p[0], p[1] - .14), (q[0], q[1] - .14), (q[0], q[1] + .14), (p[0], p[1] + .14)], d - .26, d - .02, m)
        g.build()
        if shape == 'gable':                                                      # the underside of the roof seen on edge: dark boards that follow the slope
            q = G('roof boards')
            k = _m('#3a2c30', .8, .2, .3)
            for sd in (-1, 1):
                e0, e1 = mid, x0 - 5 if sd < 0 else x1 + 5
                zz = lambda x: eave + (peak - eave) * (1 - abs(x - mid) / (mid - x0))
                for j in range(9):
                    lo, hi = .16 + j * .42, .16 + (j + 1) * .42 - .02
                    p = [(e0, peak + lo), (e0, peak + hi), (e1, zz(e1) + hi), (e1, zz(e1) + lo)]
                    q.slab(p if sd > 0 else p[::-1], d - .45 - j * .02, d + .0, k)
            q.build()
        if stuff:
            s._stored(kind, a, b, z0 + (.07 if kind == 'steel' else .15), d, r)
        if hoist is not None:
            x = X(hoist)
            with grab() as o:
                q = G('hoist')
                if kind == 'timber':
                    q.rod((x, d - .33, z0), (x, d - .33, z0 - .45), .018, flat('#b89a68', .9), 6)
                    q.box(x - .06, x + .06, d - .38, d - .28, z0 - .80, z0 - .42, wood('#7a4a30', along='z'))
                    q.lathe([(.12, -.02), (.12, .02), (0, .02)], x, d - .33, z0 - .60, iron(), 14, 'y')
                    q.rod((x - .11, d - .33, z0 - .60), (x - .15, d - .33, z0 - 1.9), .014, flat('#b89a68', .9), 6)
                    zz = z0 - 1.25
                    q.rod((x + .11, d - .33, z0 - .60), (x + .11, d - .33, zz), .014, flat('#b89a68', .9), 6)
                    q.tube([(x + .11 + .09 * math.sin(t), d - .33, zz - .16 + .09 * math.cos(t)) for t in (k * .5 for k in range(1, 9))] , .018, iron(), 6)
                else:
                    q.box(x - .20, x + .20, d - .30, d - .04, z0 - .46, z0 - .10, _m('#d8a030', .4, .4, .5))
                    q.lathe([(.14, -.16), (.14, .16), (0, .16)], x, d - .17, z0 - .28, _m('#d8a030', .4, .4, .5), 14, 'x')
                    zz = z0 - 1.55
                    for k in range(int((z0 - .46 - zz) / .055)):                  # links
                        z = z0 - .48 - k * .055
                        q.ring(x, 0, z, .012, .024, d - .185 if k % 2 else d - .172, d - .165 if k % 2 else d - .16, steel(), 6)
                    q.box(x - .06, x + .06, d - .23, d - .11, zz - .14, zz, _m('#d8a030', .4))
                    q.tube([(x + .10 * math.sin(t), d - .17, zz - .26 + .10 * math.cos(t)) for t in (k * .55 for k in range(9))], .022, steel(), 6)
                q.build()
            s.K.sprite(f'hoist{int(hoist)}', 'sway', hoist, SY(z0 - .1, d - .2), o, amp=1.4, speed=.7)
        return z0

    def _stored(s, kind, a, b, z, d, r):
        """what has been lying up there for years"""
        g, x = G('stored'), X(0) + r.uniform(1., 2.5)
        while x < X(s.K.W) - 1.6:
            q = r.choice(['planks', 'crate', 'ladder', 'carpet', 'ball', 'suitcase', 'paint', 'oars'])
            y = d - .14
            if q == 'planks':
                for k in range(4):
                    g.box(x + r.uniform(-.1, .1), x + 2.2 + r.uniform(-.2, .3), y - .08, y + .08, z + k * .05, z + k * .05 + .04, wood('#8a6a48', tone=.6))
                x += 2.6
            elif q == 'crate':
                w = r.uniform(.4, .6)
                g.box(x, x + w, y - .2, y + .1, z, z + w * .7, wood('#8a6a48', .5, .8, .7))
                for k in (.12, .5, .88):
                    g.box(x - .01, x + w + .01, y - .215, y - .19, z + w * .7 * k - .035, z + w * .7 * k + .035, wood('#a08058', .5, .8, .6))
                x += w + .3
            elif q == 'ladder':
                for k in (0, .32):
                    g.box(x, x + 2.6, y - .03, y + .02, z + k, z + k + .06, wood('#b08a58', .7, .7, .5))
                for k in range(9):
                    g.rod((x + .15 + k * .29, y, z + .04), (x + .15 + k * .29, y, z + .34), .014, wood('#b08a58', .7, .7, .5, along='z'), 5)
                x += 3.
            elif q == 'carpet':
                c = r.choice(['#7a3a40', '#4a5a6a', '#8a6a40'])
                for k in range(2):
                    g.tube([(x, y - .05 + k * .02, z + .13 + k * .2), (x + 1.9, y - .05 + k * .02, z + .13 + k * .2)], .12, cloth(shade(c, k * .05)), 12)
                x += 2.3
            elif q == 'ball':
                g.ball(x + .12, y, z + .12, .12, flat(r.choice(['#c86a3a', '#d8d0c0', '#b83a40']), .7), 12)
                x += .7
            elif q == 'suitcase':
                for k in range(r.randint(1, 3)):
                    c, w = r.choice(['#7a4a30', '#4a5a4a', '#8a3a34', '#a88a58']), r.uniform(.5, .7)
                    g.box(x + k * .03, x + k * .03 + w, y - .18, y + .06, z + k * .20, z + k * .20 + .19, flat(c, .6))
                    for e in (.2, .8):
                        g.box(x + k * .03 + w * e - .02, x + k * .03 + w * e + .02, y - .19, y - .18, z + k * .20, z + k * .20 + .19, flat('#c8a868', .5))
                x += 1.1
            elif q == 'paint':
                for k in range(r.randint(2, 4)):
                    c = r.choice(['#c84a3a', '#3a6a9a', '#d8a83a', '#e8e0d0'])
                    g.lathe([(.075, 0), (.075, .17), (.08, .175), (0, .175)], x + k * .18, y - .05, z, flat('#a8aab0', .4), 12)
                    g.box(x + k * .18 - .05, x + k * .18 + .05, y - .13, y - .115, z + .02, z + .10, flat(c, .5))
                x += .9
            else:
                for k in range(2):
                    g.tube([(x, y - .06 * k, z + .06 + k * .07), (x + 2.0, y - .06 * k, z + .06 + k * .07)], .022, wood('#c09a60', .7, .5, .4), 6)
                    g.box(x + 1.9, x + 2.5, y - .06 * k - .01, y - .06 * k + .01, z + k * .07, z + .13 + k * .07, wood('#c09a60', .7, .5, .4))
                x += 2.8
            x += r.uniform(.4, 2.4)
        g.build()

    def ducts(s, y=62, d=-.55, r=.30, c='#8a9298', u0=None, u1=None, drops=None, lagged=True, stars=False, tray=True, name=None):
        """round ventilation duct with seams, hangers and grilles that hang down from it, wrapped heating pipes with valves below, a cable tray above.
        drops = [u, ..] outlets (None = by chance); stars = glow-in-the-dark stars stuck on it; name = steam at a leaking valve"""
        a, b, q, W = X(s.u0 if u0 is None else u0), X(s.u1 if u1 is None else u1), R(), s.K.W
        g, z = G('duct'), Z(y, d)
        m = _m(c, .42, .35, .7, under='#7a5a4a', metal=.5)
        g.tube([(a, d, z), (b, d, z)], r, m, 22)
        x = a + q.uniform(.2, .9)
        while x < b:
            g.lathe([(r + .022, -.028), (r + .022, .028)], x, d, z, m, 22, 'x')
            x += 1.22
        x = a + .7
        while x < b:                                                              # hangers
            g.box(x - .02, x + .02, d - r - .035, d - r - .022, z - .06, z + .1, iron())
            g.tube([(x, d + (r + .03) * math.cos(t), z + (r + .03) * math.sin(t)) for t in (math.pi * k / 12 for k in range(-12, 1))], .016, iron(), 4)
            for sd in (-1, 1):
                g.rod((x, d + sd * (r + .03), z), (x, d + sd * (r + .03), Z(-46, d)), .009, iron(), 4)
            x += 3.1
        if drops is None:
            drops = [W * (i + q.uniform(.3, .7)) / 3 for i in range(3)]
        for i, u in enumerate(drops):
            x = X(u)
            if i % 2 == 0:                                                        # a short branch that ends in a round grille facing us
                g.tube([(x, d, z), (x, d - .30, z - .32), (x, d - .52, z - .40)], r * .66, m, 16)
                g.lathe([(r * .66, 0), (r * .92, -.05), (r * .92, -.09), (r * .80, -.09)], x, d - .52, z - .40, m, 18, 'y')
                g.lathe([(r * .82, -.06), (0, -.06)], x, d - .52, z - .40, flat('#1a1820', .7), 18, 'y')
                for k in range(3):
                    g.ring(x, 0, z - .40, r * (.18 + k * .22), r * (.24 + k * .22), d - .605, d - .59, m, 16)
            else:                                                                 # a square box with louvres
                g.box(x - .34, x + .34, d - r - .22, d - .02, z - .30, z + .22, m)
                g.box(x - .28, x + .28, d - r - .235, d - r - .22, z - .24, z + .16, flat('#1a1820', .7))
                for k in range(6):
                    g.prism([(d - r - .27, z - .23 + k * .065), (d - r - .22, z - .19 + k * .065), (d - r - .22, z - .205 + k * .065)], x - .27, x + .27, m)
                for k in range(3):                                                # a paper streamer that shows it still blows
                    e = x - .18 + k * .17
                    g.sheet(lambda p, v, e=e, k=k: (e + .025 * p + .05 * math.sin(v * 5 + k), d - r - .30 - .16 * v, z - .24 - .36 * v), 1, 8, cloth(['#c8483a', '#e8c050', '#5a9ac0'][k]))
        if stars:
            for _ in range(int((b - a) * 2.2)):
                x, t = q.uniform(a, b), q.uniform(-1.2, .5)
                e, k = q.uniform(.03, .07), 5
                cx, cz = 0, 0
                g.poly([(x + e * (1 if i % 2 == 0 else .42) * math.sin(i * math.pi / k), d - (r + .012) * math.cos(t) - .004, z + (r + .012) * math.sin(t) + e * (1 if i % 2 == 0 else .42) * math.cos(i * math.pi / k)) for i in range(2 * k)][::-1], emit(q.choice(['#c8ff9a', '#fff0a0', '#a0ffd8']), 2, 1.3))
        g.build()
        if lagged:                                                                # two pipes in white bandage, stained where the joints weep
            g = G('lagged')
            w, zz = _m('#cfc6b2', .85, .3, .9, under='#8a6a50'), z - r - .42
            for k, (rr, yy) in enumerate(((.105, -.16), (.075, -.14))):
                zk = zz - k * .24
                g.tube([(a, yy, zk), (b, yy, zk)], rr, w, 12)
                x = a + q.uniform(0, 1.)
                while x < b:
                    g.lathe([(rr + .010, -.022), (rr + .010, .022)], x, yy, zk, steel() if q.random() < .6 else flat('#a89a80', .8), 12, 'x')
                    x += .62
            for u in (W * q.uniform(.12, .3), W * q.uniform(.6, .9)):             # valve with a red wheel
                x = X(u)
                g.lathe([(.14, -.12), (.14, .12)], x, -.16, zz, _m('#8a4a38', .5, .4, .6), 12, 'x')
                g.rod((x, -.16, zz), (x, -.42, zz), .025, steel(), 6)
                g.ring(x, 0, zz, .12, .15, -.44, -.41, _m('#c8382c', .4, .3, .4), 18)
                for t in range(3):
                    g.box(x - .135 if t == 0 else x - .012, x + .135 if t == 0 else x + .012, -.43, -.415, zz - .012 if t == 0 else zz - .135, zz + .012 if t == 0 else zz + .135, _m('#c8382c', .4, .3, .4))
                geo.card(art2d.stain(q.randrange(6), 'rust'), x + .1, zz - .95, .5, 1.2, y=-.02, name='stain noink flat')
                g.rod((x + .5, -.14, zz - .24), (x + .5, -.14, s.z(s.rail_y)), .05, w, 9)
            g.build()
            if name:
                s.K.add_ambient('steam', U(x), SY(zz + .1, -.4), rate=.25)
        if tray:
            g, zz = G('tray'), z + r + .30
            for k in (-.10, .10):
                g.box(a, b, -.24 + k - .01, -.24 + k + .01, zz, zz + .06, steel())
            x = a
            while x < b:
                g.box(x, x + .03, -.34, -.14, zz, zz + .012, steel())
                x += .4
            for k, e in enumerate(('#2a2630', '#8a3a30', '#2a2630', '#3a5a7a', '#c8a040')):
                n = 40
                f = q.uniform(0, 9)
                g.tube([(a + (b - a) * i / n, -.31 + k * .035, zz + .035 + .016 * math.sin(i * 1.7 + f)) for i in range(n + 1)], .014, flat(e, .6), 5)
            g.build()
        return z

    def transoms(s, y0=34, y1=98, n=None, w=None, view_='street_dusk', style='grid', cols=4, rows=3, frame=None, skip=(), odd=True, beam=1., power=1.6, **k):
        """a row of tall windows above the rail, evening light in them; skip = numbers left out; odd = one with cardboard for a pane, one tilted open"""
        n = n or max(2, round(s.K.W / 118))
        w = w or s.K.W / n * .62
        r, out = R(), []
        for i in range(n):
            if i in skip:
                continue
            u = s.K.W * (i + .5) / n
            x, z0, z1 = s.window(u, y0, w, y1 - y0, view_, style, cols, rows, frame or ('#4a565c' if style == 'steel' else '#d8ccb4'), sill=None, beam=beam if i % 2 == 0 else 0, power=power, **k)
            cw, rh = X(w) / cols, (z1 - z0) / rows
            if odd and i in (n // 2, n - 1):
                g = G('mended')
                a, b = x - X(w) / 2 + r.randrange(cols) * cw, z0 + r.randrange(rows) * rh
                if i == n // 2:
                    g.box(a + .03, a + cw - .02, .10, .125, b + .03, b + rh - .02, wood('#b08a58', .85, .9, .5, .2))
                    for t in (.1, .9):
                        g.box(a + .01, a + cw, .092, .10, b + rh * t - .03, b + rh * t + .03, flat('#c8b080', .5))
                else:                                                             # a wing that tilts into the room, with its chain
                    v = len(g.v)
                    _glazing(g, a + .02, a + cw - .02, b + .02, b + rh - .02, 0, 'plain', 1, 1, _m(frame or '#d8ccb4', .5), .03)
                    c, t = math.cos(.55), math.sin(.55)
                    g.v[v:] = [(e, .12 + f * c - (q - b) * t, b + (q - b) * c + f * t) for e, f, q in g.v[v:]]
                    g.rod((a + cw / 2, .12 - rh * t, b + rh * c), (a + cw / 2, .02, b + rh * 1.02), .008, steel(), 4)
                    g.rod((a + cw / 2, .12 - rh * t, b + rh * c), (a + cw / 2, .12 - rh * t, b - .8), .007, steel(), 4)
                g.build()
            out.append(u)
        return out

    def gallery(s, y=104, u0=None, u1=None, y0=22, depth=2.2, rail='iron', back=None, stuff=None, power=130, glow='#ffbe78', bulb=True, name=None, brackets=True):
        """a storage gallery let into the upper wall: floor at screen line y, opening up to y0, railing in front, clutter behind.
        rail: iron, wood, pipe; stuff = list out of crates, trunk, dummy, bike, tree, letters, carpets, chairs, horse, moose, globe, boat, suitcases, wheel (None = by chance)"""
        K, d, r = s.K, s.d, R()
        u0, u1 = 40 if u0 is None else u0, K.W - 40 if u1 is None else u1
        x0, x1, z0, z1 = s.hole(u0, u1, y0, y)
        g, T = G('gallery'), s.trim
        P = wood('#6a4a34', .5, .7, .8)
        B = back or wood('#5a4238', .55, .8, .8, 1., 'z', .4)
        yb = d + .3 + depth
        g.box(x0 - .3, x1 + .3, d, yb, z0 - .10, z0, P)
        n = max(2, int((x1 - x0 + .6) / .30))
        for i in range(n):                                                        # boarded back wall
            a = x0 - .3 + (x1 - x0 + .6) * i / n
            g.box(a + .004, a + (x1 - x0 + .6) / n - .004, yb, yb + .05, z0, z1 + .2, B)
        for a, b in ((x0 - .4, x0 - .3), (x1 + .3, x1 + .4)):
            g.box(a, b, d + .3, yb, z0, z1 + .2, B)
        g.box(x0 - .10, x1 + .10, d - .34, d + .31, z0 - .16, z0, T)              # edge beam, brackets below, lintel above
        g.box(x0 - .10, x1 + .10, d - .37, d - .30, z0 - .22, z0 + .03, T)
        g.box(x0 - .12, x1 + .12, d - .06, d + .31, z1, z1 + .22, T)
        for a in (x0 - .10, x1):
            g.box(a, a + .10, d - .05, d + .31, z0, z1, T)
        x = x0 + .25
        while brackets and x < x1:
            pr = [(d - .32, z0 - .20), (d - .32, z0 - .30), (d - .02, z0 - .72), (d - .02, z0 - .20)]
            g.prism(pr, x - .05, x + .05, T)
            x += 2.1
        g.build()
        # ---- railing
        g, yf, H = G('railing'), d - .33, .78
        m = iron() if rail != 'wood' else T
        g.box(x0 - .08, x1 + .08, yf - .03, yf + .03, z0 + H, z0 + H + .05, m if rail != 'iron' else wood('#5a3420', .6, .4))
        if rail == 'pipe':
            for q in (.38,):
                g.rod((x0 - .08, yf, z0 + q), (x1 + .08, yf, z0 + q), .02, m, 7)
        x, k = x0, 0
        step = .95 if rail == 'pipe' else .165
        while x < x1 + .05:
            if rail == 'pipe':
                g.rod((x, yf, z0), (x, yf, z0 + H), .025, m, 7)
            elif rail == 'wood':
                g.box(x - .022, x + .022, yf - .02, yf + .02, z0, z0 + H, m)
            else:
                g.rod((x, yf, z0), (x, yf, z0 + H), .010, m, 5)
                if k % 2 == 0:
                    g.ring(x + step / 2, 0, z0 + H - .12, .05, .068, yf - .008, yf + .008, m, 10)
            x += step
            k += 1
        g.build()
        # ---- clutter from left to right, each piece its own object
        have = list(stuff or r.sample(['crates', 'trunk', 'dummy', 'bike', 'letters', 'carpets', 'chairs', 'horse', 'globe', 'suitcases', 'wheel', 'moose', 'crates'], 9))
        x, i = x0 + .15, 0
        while x < x1 - .5 and i < 60:
            q = have[i % len(have)]
            x += _junk(q, x, d + .55 + r.uniform(0, .5), z0, yb, r) + r.uniform(.12, .5)
            i += 1
        for i in range(max(1, round((x1 - x0) / 5.))):
            geo.light('AREA', (x0 + (x1 - x0) * (i + .5) / max(1, round((x1 - x0) / 5.)), d + .35, z1 - .10), power * .55, glow, 1.8, (rad(38), 0, 0), .3)
        if bulb:
            a = x0 + (x1 - x0) * r.uniform(.3, .7)
            yy = d + 1.0
            zt = z1 - TT * (yy - d)
            with grab() as o:
                b = G('bulb')
                b.rod((a, yy, zt), (a, yy, zt - .28), .008, rubber(), 5)
                b.lathe([(.022, .06), (.026, 0), (.02, 0)], a, yy, zt - .33, brass(), 9)
                b.ball(a, yy, zt - .37, .05, emit(glow, 26, 5), 11, .062)
                b.build()
            geo.light('POINT', (a, yy, zt - .5), power * .6, glow, .06)
            if name:
                K.sprite(name, 'sway', U(a), SY(zt, yy), o, amp=2.2, speed=.9)
        return x0, x1, z0

    def attic(s, y=74, c='#8a644a', slope=44, lights=((.30, 2.6), (.68, 2.6)), view_='street_dusk', rows=3, beam=1., power=1., name=None):
        """instead of an upper wall: the underside of a sloping roof with rafters that rises from line y towards the viewer, and skylights in it.
        lights = [(place along the room 0..1, width in metres), ..]"""
        K, d, r, al = s.K, s.d, R(), rad(slope)
        ca, sa = math.cos(al), math.sin(al)
        zw = Z(y, d)
        a, b = X(s.u0), X(s.u1)
        P = lambda x, t, o=0.: (x, d - t * ca - o * sa, zw + t * sa - o * ca)      # t = way up the slope, o = out of it, into the room
        T = (SY(zw, d) + 46) / (26.63 * sa - 8.652 * ca)

        def slab(g, x0, x1, t0, t1, o0, o1, m):
            v = len(g.v)
            g.box(x0, x1, 0, 1, 0, 1, m)
            n = g.v[v:]
            g.v[v:] = [P(q[0], t1 if q[2] > .5 else t0, o1 if q[1] < .5 else o0) for q in n]
        holes = []
        for f, w in lights:
            m = X(K.W) * f
            holes.append((m - w / 2, m + w / 2, T * .14, T * .72))
        g, B = G('roof boards'), wood(c, .5, .75, .7, 1., 'x', .5)
        t = 0.
        while t < T:                                                              # boards, cut out where the skylights are
            e = min(t + .30, T)
            xs = [a] + sorted(q for h in holes if h[2] < (t + e) / 2 < h[3] for q in h[:2]) + [b]
            for x0, x1 in zip(xs[::2], xs[1::2]):
                slab(g, x0, x1, t + .006, e - .006, -.04, 0., B)
            t = e
        g.build()
        g, F = G('rafters'), wood(shade(c, -.03), .5, .75, .7, 1.4, 'z', .2)
        x = X(0) - 4 * 1.32 + .3
        while x < b:
            if not any(h[0] - .05 < x < h[1] + .05 for h in holes):
                slab(g, x - .075, x + .075, 0, T, 0., .20, F)
            x += 1.32
        for h in holes:                                                           # trimmers round the skylights
            for x0, x1, t0, t1 in ((h[0] - .13, h[0], h[2] - .1, h[3] + .1), (h[1], h[1] + .13, h[2] - .1, h[3] + .1), (h[0], h[1], h[2] - .13, h[2]), (h[0], h[1], h[3], h[3] + .13)):
                slab(g, x0, x1, t0, t1, -.10, .22, F)
        slab(g, a, b, T * .47, T * .47 + .16, .10, .28, F)                         # purlin
        g.box(a, b, d - .24, d, zw - .20, zw + .05, F)
        g.build()
        im = _view(view_)
        V = VIEWS[view_]
        for i, h in enumerate(holes):
            m, n = (h[0] + h[1]) / 2, max(2, round((h[1] - h[0]) / .62))
            g, I = G('skylight'), _m('#5a6468', .5, .5, .6)
            for q in range(n + 1):
                e = h[0] + (h[1] - h[0]) * q / n
                slab(g, e - .018, e + .018, h[2], h[3], -.06, .02, I)
            for q in range(1, rows):
                t = h[2] + (h[3] - h[2]) * q / rows
                slab(g, h[0], h[1], t - .018, t + .018, -.06, .01, I)
            g.build()
            me = bpy.data.meshes.new('sky')
            me.from_pydata([P(h[0], h[2], -.12), P(h[1], h[2], -.12), P(h[1], h[3], -.12), P(h[0], h[3], -.12)], [], [(0, 1, 2, 3)])
            uv = me.uv_layers.new(name='UVMap')
            u0 = (.08 + .43 * i) % .7
            for j, (p, q) in enumerate(((u0, .62), (u0 + .24, .62), (u0 + .24, 1.), (u0, 1.))):
                uv.data[j].uv = p, q
            me.materials.append(_glowing(im, V['g'] * 1.1))
            link(bpy.data.objects.new('view noink flat', me))
            g = G('pane noink flat')
            g.poly([P(h[0], h[2], -.05), P(h[1], h[2], -.05), P(h[1], h[3], -.05), P(h[0], h[3], -.05)], glass(refl=.02, dirt=.35, tint='#dce6ea'))
            g.build()
            c0 = P(m, (h[2] + h[3]) / 2, .30)
            geo.light('AREA', c0, 60 * V['k'] * power, V['c'], (h[1] - h[0]) * .9, (rad(-slope * .3), 0, 0), h[3] - h[2])
            if beam and V['s']:                                                   # the bars lie on the floor
                o = geo.light('SPOT', (m + 2.2, c0[1] + 5.6, c0[2] + 11.), 5200 * V['s'] * beam, V['sun'], .08)
                o.data.spot_size, o.data.spot_blend = 2 * math.atan((max(h[1] - h[0], h[3] - h[2]) / 2 + .2) / 12.4), .06
                geo.aim(o, c0)
            if name:
                K.add_life('shaft', x=round(U(m), 1), y=round(SY(c0[2], c0[1]), 1), w=round(X(1) ** -1 * (h[1] - h[0]) * 1.1, 1), h=230, angle=7, color=V['sun'], energy=.13)
        geo.light('AREA', (X(K.W / 2), d - 8., zw - 1.2), 420 * power, '#b89ac8', X(K.W) * .8, (rad(125), 0, 0), 1.5)
        s.top = y - 8

    def vault(s, y=44, c='#b8a486', cell=.92, ribs=5, r=None, power=1., rib_c=None):
        """pressed-tin ceiling that curves out of the wall at line y towards the viewer: coffers with bosses, a rib every few fields. It covers everything on the wall above y"""
        K, d = s.K, s.d
        z0 = Z(y, d)
        need = SY(z0, d) + 46
        Q = r or need / 19.0                                                      # radius that reaches the top of the picture
        a, b = X(s.u0), X(s.u1)
        P = lambda x, t, o=0.: (x, d - Q + (Q - o) * math.cos(t), z0 + (Q - o) * math.sin(t))
        n = max(4, round(Q * 1.29 / cell))
        dt = 1.29 / n
        g, m, dk = G('tin'), _m(c, .38, .35, .45, under='#7a4a34', metal=.25), _m(shade(c, -.10), .4, .3, .5, under='#7a4a34', metal=.25)
        k0 = math.floor((a - X(0)) / cell)
        x = X(0) + k0 * cell

        def ring(q0, q1, m_):
            """bevelled frame between two rectangles (x0, x1, t0, t1, o)"""
            A, B = [[P(q[0], q[2], q[4]), P(q[1], q[2], q[4]), P(q[1], q[3], q[4]), P(q[0], q[3], q[4])] for q in (q0, q1)]
            for i in range(4):
                j = (i + 1) % 4
                g.poly([A[i], A[j], B[j], B[i]], m_)
        i = k0
        while x < b:
            for j in range(n):
                t0, t1 = j * dt, (j + 1) * dt
                box = lambda f, o: (x + f * cell, x + (1 - f) * cell, t0 + f * dt, t1 - f * dt, o)
                ring(box(0, 0.), box(.05, .05), dk)
                ring(box(.05, .05), box(.12, .05), m)
                ring(box(.12, .05), box(.17, -.01), dk)
                ring(box(.17, -.01), box(.30, .02), m)
                ring(box(.30, .02), box(.36, .07), dk)
                ring(box(.36, .07), box(.46, .05), m)
                q = box(.46, .05)
                e = P((q[0] + q[1]) / 2, (q[2] + q[3]) / 2, .11)
                A = [P(q[0], q[2], .05), P(q[1], q[2], .05), P(q[1], q[3], .05), P(q[0], q[3], .05)]
                for h in range(4):
                    g.poly([A[h], A[(h + 1) % 4], e], m)
            x += cell
            i += 1
        g.build()
        g, M = G('ribs'), _m(rib_c or c, .45, .3, .5) if not isinstance(rib_c, bpy.types.Material) else rib_c
        x, i = X(0) + k0 * cell, k0
        while x < b:
            if ribs and i % ribs == 0:
                for j in range(n * 2):
                    t0, t1 = j * dt / 2, (j + 1) * dt / 2
                    for w, o0, o1 in ((.16, 0, .16), (.09, .16, .22)):
                        A, B = [[P(x - w, t, o0), P(x - w, t, o1), P(x + w, t, o1), P(x + w, t, o0)] for t in (t0, t1)]
                        for h in range(3):
                            g.poly([A[h], A[h + 1], B[h + 1], B[h]], M)
                g.box(x - .22, x + .22, d - .22, d, z0 - .34, z0 + .02, M)
                g.box(x - .27, x + .27, d - .27, d, z0 + .02, z0 + .10, M)
            x += cell
            i += 1
        g.box(a, b, d - .10, d, z0 - .14, z0 - .02, M)
        g.box(a, b, d - .15, d, z0 - .02, z0 + .05, M)
        g.build()
        geo.light('AREA', (X(K.W / 2), d - Q * .8, z0 + .4), 230 * power, '#c8a0b0', X(K.W) * .8, (rad(140), 0, 0), 1.5)
        s.top = y - 6
        return z0

    def done(s):
        """cuts the openings and builds wall, dado, rails, skirting and the solid ends"""
        zd, zr, zt, d = s.z(s.dado_y), s.z(s.rail_y), s.z(s.top), s.d
        x0, x1 = X(s.u0), X(s.u1)
        s.K.holes = [*getattr(s.K, 'holes', []), *s.holes]                        # (flecks of light keep clear of them)
        low = s.mat if s.dado is None else s.dado if not isinstance(s.dado, str) else \
            tiles(s.dado_c, .30, .15, rough=.18, grime=.6, offset=0.) if s.dado == 'tile' else _m(s.dado_c, .42, .3, .6)
        zones = [(0., zr, s.mat)] if s.dado is None else [(0., zd, low), (zd, zr, s.mat)]
        for a, b, m in zones + [(zr, zt, s.upper)]:
            g = G('wall')
            g.holes(x0, x1, a, b, s.holes, d, d + s.thick, m)
            g.build()
        if s.dado is not None:
            s._dado(zd)
            s.strip(zd - .03, zd + .03, .07 if s.dado != 'paint' else .012, None if s.dado != 'paint' else flat(shade(s.dado_c, -.4), .5))
            if s.dado in ('panel', 'planks', 'bead'):
                s.strip(zd - .07, zd - .03, .04)
        if s.skirt:
            s.strip(0, s.skirt, .05)
            s.strip(s.skirt, s.skirt + .03, .03)
        s._rail()
        s._posts()
        return s.g.build()


# ================================================================================================= floor
@art2d.cached
def _worn(pts, width, W, H, seed, v=2):
    """soft trail through pts (units): where everybody walks"""
    n, r = 3, np.random.default_rng(seed)
    im = Image.new('L', (int(W * n), int(H * n)))
    d = ImageDraw.Draw(im)
    q = [(x * n, y * n) for x, y in pts]
    d.line(q, fill=255, width=int(width * n), joint='curve')
    for x, y in q:
        d.ellipse((x - width * n / 2, y - width * n / 2, x + width * n / 2, y + width * n / 2), fill=255)
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(width * n * .38)), np.float32) / 255
    f = fractal(im.width, im.height, W / 46, H / 2.4, r, 4, .5)                   # rubbed in long thin streaks along the boards, never a cloud
    a = np.clip((np.clip(a * 1.2, 0, 1) - f * .95) * 4.2, 0, 1) * (.55 + .45 * a)
    out = np.full((im.height, im.width, 4), 255, np.uint8)
    out[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(out)


def floor(K, mat=None, border=None, path=((86, 372), (150, 312), (300, 284), (470, 292), (640, 280)), wear=.12, wear_c='#e8d0b0', y1=404.):
    """the floor from the wall to below the picture. border = material of an edging along the wall;
    path = worn trail through these points (u, y) or None; wear_c = lighter (bare wood) or darker (dirt) than the floor"""
    a, b = ends(K, 24)
    g = G('ground')
    g.quadz(X(a), X(b), D(y1), 7. if border is None else -.0, 0, mat or boards())
    if border is not None:
        g.quadz(X(a), X(b), -.62, 7., .003, _m(border, .4, .2, .5))
        g.quadz(X(a), X(b), -.70, -.62, .004, flat('#2a2028', .5))
    g.build()
    if path and wear:
        y0 = min(y for _, y in path) - 26
        H = y1 - y0
        p = _worn(tuple((u - a, y - y0) for u, y in path), 34., b - a, H, 5)
        floor_card(p, X((a + b) / 2), (D(y0) + D(y1)) / 2, X(b - a), D(y0) - D(y1), .006, .8, tint=wear_c, name='worn noink flat').data.materials[0] = _tinted(p, wear_c, wear)


@cached
def _tinted(path, c, k):
    """only the transparency of a picture, in one colour"""
    s = Sh('tinted')
    im = s.n('ShaderNodeTexImage', interpolation='Cubic', extension='CLIP')
    im.image = image(path)
    s.t.links.new(s.n('ShaderNodeUVMap').outputs[0], im.inputs[0])
    return s.pbr(lin(c), .85, alpha=s.mul(im.outputs[1], k), spec=.1)


def doormat(K, u=85, y=355.5, w=78, h=8, words='WELCOME', c='#b07a4c'):
    """door mat in front of the exit at the lower edge; w, h in units as they show on the screen"""
    g = G('mat')
    x0, x1, a, b = X(u - w / 2), X(u + w / 2), D(y + h / 2), D(y - h / 2)
    g.box(x0, x1, a, b, 0, .03, flat(shade(c, -.25), .95), top=cloth(c))
    n = int((x1 - x0) / .09)
    for i in range(n):                                                            # fringe of the coir
        for q in (a, b):
            g.box(x0 + (i + .2) * (x1 - x0) / n, x0 + (i + .7) * (x1 - x0) / n, q - .05, q + .05, 0, .02, flat(shade(c, .06), .95))
    g.build()
    if words:
        floor_card(_words(words, int(w * 8), int(h * 8), shade(c, -.55)), X(u), (a + b) / 2, (x1 - x0) * .96, (b - a) * .9, .034, .9)


@art2d.cached
def _words(t, w, h, c):
    im = Image.new('RGBA', (w, h))
    d = ImageDraw.Draw(im)
    d.rectangle((3, 3, w - 4, h - 4), outline=c, width=3)
    f = art2d.fit(d, t, 'BebasNeue-Regular.ttf', w * .8, h * .95)
    d.text((w / 2, h / 2), ' '.join(t) if len(t) < 9 else t, font=f, fill=c, anchor='mm')
    return im


@art2d.cached
def _rug(style, w, h, c, c2, c3, seed):
    """carpets as they lie on the floor, seen from above"""
    r = random.Random(seed)
    im = Image.new('RGBA', (w, h))
    d = ImageDraw.Draw(im)
    if style in ('round', 'record'):
        d.ellipse((2, 2, w - 3, h - 3), fill=c)
        if style == 'record':                                                     # a big single lying on the shop floor
            for k in range(26):
                q = 1 - k * .024
                d.ellipse((w / 2 * (1 - q) + 2, h / 2 * (1 - q) + 2, w - w / 2 * (1 - q) - 3, h - h / 2 * (1 - q) - 3), outline=shade(c, .07 if k % 3 else .16), width=2)
            for q, e in ((.36, c2), (.33, c3), (.31, c2), (.045, '#e8dcc8')):
                d.ellipse((w / 2 * (1 - q), h / 2 * (1 - q), w / 2 * (1 + q), h / 2 * (1 + q)), fill=e)
        else:
            for q, e in ((.94, c2), (.90, c), (.74, c3), (.70, c), (.46, c2), (.42, c), (.18, c3)):
                d.ellipse((w / 2 * (1 - q), h / 2 * (1 - q), w / 2 * (1 + q), h / 2 * (1 + q)), fill=e)
            for k in range(16):
                a = k * math.pi / 8
                x, y = w / 2 + w * .29 * math.cos(a), h / 2 + h * .29 * math.sin(a)
                d.ellipse((x - w * .025, y - h * .025, x + w * .025, y + h * .025), fill=c2)
        return im
    e = int(h * .04) if style != 'runner' else 0
    d.rectangle((e, 0, w - 1 - e, h - 1), fill=c)
    if e:                                                                         # fringe at both ends
        for y in range(0, h, 9):
            d.line([(0, y + 3), (e, y + 4)], fill='#d8ccb4', width=3)
            d.line([(w - 1, y + 3), (w - 1 - e, y + 4)], fill='#d8ccb4', width=3)
    m = min(w, h)
    if style == 'stripes':
        x, k = e, 0
        while x < w - e:
            q = r.uniform(.03, .09) * w
            d.rectangle((x, 0, min(w - 1 - e, x + q), h), fill=[c, c2, c3, shade(c, .08)][k % 4])
            x += q
            k += 1
    else:                                                                         # persian: borders, corners, a medallion
        for q, f in ((.05, c2), (.075, c), (.10, c3), (.165, c2), (.18, c)):
            d.rectangle((e + m * q, m * q, w - 1 - e - m * q, h - 1 - m * q), fill=f)
        k = int(w / (m * .13))
        for i in range(k):
            for y in (m * .1325, h - m * .1325):
                x = e + m * .16 + (w - 2 * e - m * .32) * (i + .5) / k
                d.polygon([(x, y - m * .026), (x + m * .03, y), (x, y + m * .026), (x - m * .03, y)], fill=c if i % 2 else c3)
        if style != 'runner':
            cx, cy = w / 2, h / 2
            for q, f in ((.46, c2), (.42, c), (.32, c3), (.27, c2), (.15, c)):
                d.polygon([(cx + (w * .36 * q * 2) * math.cos(t) * (1 if k_ % 2 else .86), cy + (h * .40 * q * 2) * math.sin(t) * (1 if k_ % 2 else .86)) for k_, t in enumerate(i * math.pi / 12 for i in range(24))], fill=f)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    x, y = cx + sx * (w / 2 - e - m * .18), cy + sy * (h / 2 - m * .18)
                    d.polygon([(x, y), (x - sx * m * .30, y), (x - sx * m * .16, y - sy * m * .07), (x - sx * m * .07, y - sy * m * .16), (x, y - sy * m * .30)], fill=c2)
        for _ in range(w * h // 900):
            x, y = r.randrange(w), r.randrange(h)
            if im.getpixel((x, y))[:3] == ImageDraw.ImageColor.getrgb(c):
                d.rectangle((x, y, x + 3, y + 3), fill=r.choice([c2, c3]))
    return im


def rug(K, u, y, w=120, h=44, style='persian', c='#7a2430', c2='#d8a860', c3='#28405a'):
    """carpet on the floor: persian, runner, stripes, round, record (a giant single). u, y = its middle, w, h = its size on the screen"""
    x, d = X(u), D(y)
    a, b = X(w), D(y - h / 2) - D(y + h / 2)
    g = G('rug')
    if style in ('round', 'record'):
        g.lathe([(0, .012), (.5, .012), (.5, 0)], 0, 0, 0, flat(shade(c, -.2), .95), 40)
        for i, (px, py, pz) in enumerate(g.v):
            g.v[i] = (x + px * a, d + py * b, pz)
    else:
        g.box(x - a / 2 + .06, x + a / 2 - .06, d - b / 2, d + b / 2, 0, .012, flat(shade(c, -.2), .95))
    g.build()
    k = min(1100 / w, 9)
    floor_card(_rug(style, int(w * k), int(h * k * 1.0), c, c2, c3, R().randrange(3)), x, d, a, b, .016, .95)


@cached
def _gymline(c):
    return paint(c, .4, .5, .3, under='#a87848')


def courtlines(K, y=(250, 330), c='#c8453a', c2='#e8e0d0', circle=(320, 292, 62)):
    """painted lines of a sports floor: two long lines at y, uprights, a circle (u, y, radius in units)"""
    g, (a, b) = G('lines noink'), ends(K, 24)
    m, t = _gymline(c), _gymline(c2)
    for q in y:
        g.quadz(X(a), X(b), D(q) - .13, D(q) + .13, .005, m)
    if circle:
        u, q, r = circle
        x, d, R0 = X(u), D(q), X(r)
        for i in range(48):
            p, e = i * math.pi / 24, (i + 1) * math.pi / 24
            g.poly([(x + (R0 + o) * math.cos(f), d + (R0 + o) * 1.02 * math.sin(f), .006) for o, f in ((-.05, p), (.05, p), (.05, e), (-.05, e))], t)
        g.quadz(x - .05, x + .05, D(y[1]), D(y[0]), .0055, t)
    g.build()


# ================================================================================================= light
LOOKS = dict(                                   # for LOOK = ins.LOOKS['warm'] in a room file
    warm=dict(exposure=1.18, white=6.0, sat=1.12, contrast=1.09, lift='#120a16', gain='#fffaf0', shadow_tint='#4a3470', light_tint='#ffc880', tint=.10, bloom=.42, ink='#1c0f1a'),
    cool=dict(exposure=1.16, white=6.0, sat=1.08, contrast=1.08, lift='#0a0e18', gain='#fbfffc', shadow_tint='#2c4a78', light_tint='#e8ffd8', tint=.10, bloom=.40, ink='#101420'),
    night=dict(exposure=1.30, white=6.0, sat=1.18, contrast=1.10, lift='#0c0820', gain='#fff8ff', shadow_tint='#44307c', light_tint='#ffc8d0', tint=.10, bloom=.55, ink='#120c24'),
)
MOODS = dict(                                   # sky = what little light comes from everywhere; floor, wall = unseen lamps over the people and along the wall; pool = colours of the washers; high = the zone above
    warm=dict(sky=('#5a4a70', '#6a5060', '#5a3c34'), k=.50, floor='#ffe2c2', fk=205, wall='#ffcf9a', wk=34, pool=('#ffd09a', '#ffc282', '#ffdcb4'), pk=330, high='#a878b0', hk=30),
    cool=dict(sky=('#4a5a78', '#586a78', '#40484c'), k=.52, floor='#e8f4ee', fk=195, wall='#d8f0e8', wk=34, pool=('#e4fff0', '#d4f0ff', '#f0ffe4'), pk=280, high='#6a88b8', hk=30),
    night=dict(sky=('#54427a', '#74486e', '#4a3850'), k=.50, floor='#ffd6ec', fk=170, wall='#ecb0f0', wk=30, pool=('#ff8ac4', '#7ac0ff', '#ffb478'), pk=430, high='#7a5ad0', hk=44),
)


def pool(K, u, y=150, power=300, color='#ffd09a', r=2.6, d=-1.2):
    """round pool of light on the wall around line y, from a lamp nobody sees; r = its radius in metres. For a picture, a counter, a dark corner"""
    z = Z(y, 0) + r * 1.02
    o = geo.light('SPOT', (X(u), d, z), power, color, .30)
    o.data.spot_size, o.data.spot_blend = 2 * math.atan(r / math.hypot(d, z - Z(y, 0))) * 1.25, 1.
    geo.aim(o, (X(u), 0, Z(y, 0)))
    return o


def light(K, mood='warm', floor=1., wall=1., high=1., sky=1., pools=None, z=3.35):
    """all the general light of an inside room: soft lamps nobody sees over the whole floor (people stand out anywhere between
    y 232 and 344), a weak wash and pools of uneven strength along the wall, almost nothing in the upper zone. Lamps, windows and lit rooms come on top.
    floor, wall, high, sky = factors; pools = [(u, strength), ..] instead of one every 130 units, [] = none"""
    m = MOODS[mood]
    t, h, b = m['sky']
    rig.sky(t, h, b, m['k'] * sky)
    a, e = ends(K, 0)
    n = max(3, round((e - a) / 210))
    f = core.P.foot
    y0, y1 = D(f + 40), D(384)
    for i in range(n):                                                            # over the floor: brighter in the middle of the room
        u = a + (e - a) * (i + .5) / n
        k = .82 + .36 * math.sin(math.pi * (i + .5) / n)
        geo.light('AREA', (X(u), (y0 + y1) / 2, z), m['fk'] * 1.22 * floor * k, m['floor'], (X(e - a)) / n * .9, (0, 0, 0), abs(y1 - y0) * .80)
    for i in range(2):                                                            # from the front, low on the wall and on the furniture
        u = a + (e - a) * (i + .5) / 2
        geo.light('AREA', (X(u), -7.5, 3.0), m['wk'] * 6. * wall, m['wall'], X(e - a) * .42, (rad(27), 0, 0), 1.2)
    if pools is None:
        q, pools = max(3, round((e - a) / 130)), []
        for i in range(q):
            pools.append((a + (e - a) * (i + .5) / q, (1.15, .62, .95, .5, 1.05, .75)[i % 6]))
    for i, (u, k) in enumerate(pools):
        pool(K, u, f - 46, m['pk'] * k * wall, m['pool'][i % len(m['pool'])])
    geo.light('AREA', (X((a + e) / 2), -5., 9.6), m['hk'] * 9 * high, m['high'], X(e - a) * .8, (rad(58), 0, 0), 2.)


# ================================================================================================= lamps
TOP = -46.                                                                        # lamps and signs hang from above the upper edge of the picture


def _swing(K, name, u, d, o, amp=1.1, speed=.8):
    """the objects of a hung lamp become a picture that sways; its light stays in the room"""
    if name:
        K.sprite(name, 'sway', round(u, 1), TOP, o, amp=amp, speed=speed)


def _hung(g, x, d, z, r=.009, m=None, chain=False):
    """cord, rod or chain from the lamp at height z up out of the picture"""
    zt = Z(TOP, d)
    if chain:
        k, m = 0, m or steel()
        while z + k * .062 < zt:
            q = z + k * .062
            g.ring(x, 0, q + .03, .013, .026, d - (.012 if k % 2 else .004), d + (.012 if k % 2 else .004), m, 6)
            k += 1
    else:
        g.rod((x, d, z), (x, d, zt), r, m or rubber(), 5)


@cached
def _shine(c, k=1.4, rib=0., z0=0., z1=1., hot=.5, dark=.55):
    """paper, silk or opal glass with a lamp inside: brightest at hot (0 = z0 .. 1 = z1), rib = metres between hoops"""
    s = Sh('shine')
    z = s.xyz(s.pos())[2]
    t = s.ma('DIVIDE', s.sub(z, z0), max(z1 - z0, .01), clamp=True)
    a = s.sub(1., s.mul(s.ma('POWER', s.absv(s.mul(s.sub(t, hot), 1.6)), 1.7), dark), )
    if rib:
        f = s.fract(s.ma('DIVIDE', s.sub(z, z0), rib))
        a = s.mul(a, s.sub(1., s.mul(s.lt(s.absv(s.sub(f, .5)), .12), .42)))
    base = lin(c)
    col = s.mix(s.mul(a, a), _v(base, .75), hexlin_(c, '#fff4d8', .38))
    return s.pbr(col, .6, emit=col, estr=s.mul(a, k), spec=.3)


def pendant(K, u, y, d=-1.5, style='enamel', c='#2f6a4c', r=.31, power=100, glow='#ffd9a0', name=None, chain=False):
    """hung lamp with its lower rim at line y, d metres in front of the wall; it throws a pool on wall and floor.
    style: enamel (tin shade), dome (opal glass, glows), drum (cloth, glows), cage (wire basket), stained (coloured glass), bell (small and deep); r = radius; name = it sways"""
    x, z = X(u), Z(y, d)
    m, w = _m(c, .28, .12, .25), flat('#f4ead8', .5)
    with grab() as o:
        g = G('pendant')
        bulb_ = emit(glow, 26, 4.2)
        if style == 'enamel':
            g.lathe([(r * .82, .008), (r, 0), (r * 1.02, .012), (r * .93, .05), (r * .62, .13), (r * .30, .185), (r * .26, .27), (r * .13, .30), (0, .31)], x, d, z, m, 26)
            g.lathe([(r * .24, .17), (r * .60, .115), (r * .96, .012)], x, d, z, w, 26)
            g.lathe([(r * 1.015, .004), (r * 1.03, .012), (r * 1.015, .020)], x, d, z, flat('#e8dcc4', .4), 26)
            g.ball(x, d, z + .005, .068, bulb_, 12, .078)
            top = .31
        elif style == 'dome':
            g.lathe([(0, -.012), (r * .5, -.006), (r * .93, .02), (r, .06), (r * .94, .13), (r * .62, .22), (r * .24, .27)], x, d, z, _shine(glow, 1.9, 0, z, z + .27, .25), 26)
            g.lathe([(r * .25, .255), (r * .27, .30), (r * .12, .35), (0, .36)], x, d, z, brass(), 14)
            top = .35
        elif style == 'drum':
            h = r * 1.05
            g.lathe([(r, 0), (r, h)], x, d, z, _shine(c, 1.35, 0, z, z + h, .35), 30)
            g.lathe([(r * 1.012, -.004), (r * 1.012, .022)], x, d, z, _m('#d8b060', .5, .1), 30)
            g.lathe([(r * 1.012, h - .022), (r * 1.012, h + .004)], x, d, z, _m('#d8b060', .5, .1), 30)
            g.lathe([(0, h - .02), (r * .98, h - .01)], x, d, z, _shine(glow, 1.7, 0, z, z + h, 1.), 24)
            top = h - .02
        elif style == 'cage':
            g.lathe([(r * .30, 0), (r * .92, -.02), (r * .95, 0), (r * .5, .07), (r * .22, .10), (r * .2, .22), (0, .23)], x, d, z, m, 20)
            g.ball(x, d, z - .10, .062, bulb_, 12, .085)
            for k in range(8):
                t = k * math.pi / 4
                g.tube([(x + r * q * math.cos(t), d + r * q * math.sin(t), z + zz) for q, zz in ((.45, 0), (.50, -.09), (.36, -.19), (0, -.235))], .006, steel(), 4)
            for q, zz in ((.50, -.09), (.36, -.19)):
                g.tube([(x + r * q * math.cos(t), d + r * q * math.sin(t), z + zz) for t in (k * math.pi / 8 for k in range(17))], .006, steel(), 4)
            top = .23
        elif style == 'stained':                                                  # a shade of coloured glass: petals above, a band, small pendants below
            cols = ('#d8583a', '#e8b04a', '#4a9a6a', '#e8c878') if c == '#2f6a4c' else (c, '#e8c878', shade(c, .2), '#e8b04a')
            n = 16
            prof = [(r * .16, .27), (r * .52, .22), (r * .84, .12), (r, .03), (r, -.04)]
            for k in range(n):
                a, b = 2 * math.pi * k / n, 2 * math.pi * (k + .93) / n
                for j in range(4):
                    (q0, z0), (q1, z1) = prof[j], prof[j + 1]
                    e = cols[(k + j) % 2] if j == 1 else cols[3] if j in (0, 2) else cols[2 if k % 2 else 0]
                    g.poly([(x + q0 * math.cos(a), d + q0 * math.sin(a), z + z0), (x + q1 * math.cos(a), d + q1 * math.sin(a), z + z1), (x + q1 * math.cos(b), d + q1 * math.sin(b), z + z1), (x + q0 * math.cos(b), d + q0 * math.sin(b), z + z0)], emit(e, 3, 1.25))
            for q, zz in prof[1:]:
                g.tube([(x + (q + .004) * math.cos(t), d + (q + .004) * math.sin(t), z + zz) for t in (k * math.pi / 14 for k in range(29))], .008, flat('#2a2226', .4), 4)
            g.lathe([(r * .17, .26), (r * .18, .29), (0, .32)], x, d, z, brass(), 12)
            g.ball(x, d, z - .02, .06, bulb_, 10)
            top = .31
        else:
            g.lathe([(r * .60, 0), (r * .62, .01), (r * .56, .10), (r * .40, .26), (r * .16, .34), (0, .35)], x, d, z, m, 22)
            g.ball(x, d, z - .005, .06, bulb_, 12, .07)
            top = .35
        _hung(g, x, d, z + top, chain=chain)
        g.build()
    if style in ('dome', 'drum', 'stained'):
        geo.light('POINT', (x, d - .02, z - .14), power * .95, glow, .12)
    else:
        geo.light('SPOT', (x, d, z - .10), power * 1.9, glow, .10, spot=152)
    K.glow(u, y + 8, 48, glow, .11)
    _swing(K, name, u, d, o)


def globe(K, u, y, d=-1.5, r=.20, c='#ffe6b8', n=1, power=50, name=None):
    """opal glass ball on a brass rod, middle at line y; n = 2 or 3 balls at different heights on cords"""
    q = R()
    with grab() as o:
        g = G('globe')
        for i in range(n):
            x = X(u) + (i - (n - 1) / 2) * r * 2.5
            z = Z(y, d) + (0 if n == 1 else [.0, .42, .18][i % 3])
            dd = d - .1 * (i % 2)
            g.ball(x, dd, z, r, _shine(c, 1.5, 0, z - r, z + r, .42, .5), 22)
            g.lathe([(r * .36, r * .90), (r * .40, r * 1.0), (r * .34, r * 1.12), (.012, r * 1.20)], x, dd, z, brass(), 14)
            _hung(g, x, dd, z + r * 1.15, .011 if n == 1 else .007, brass() if n == 1 else None)
        g.build()
    geo.light('POINT', (X(u), d - r - .1, Z(y, d) - .06), power * (1 + .4 * (n - 1)), c, .14)
    K.glow(u, y, 44, c, .11)
    _swing(K, name, u, d, o, .8 if n == 1 else 1.3)


def lantern(K, u, y, d=-1.6, r=.30, c='#e0402c', shape='round', power=36, band=True, name=None, k=1.25):
    """paper lantern with ribs, gilt caps and a tassel, middle at line y. shape: round, long, flat, box; it sways when it has a name"""
    x, z = X(u), Z(y, d)
    h = dict(round=.86, long=1.75, flat=.52, box=1.3)[shape] * r
    with grab() as o:
        g = G('lantern')
        m, gilt = _shine(c, k, .042, z - h, z + h, .45, .62), _m('#d8a840', .35, .1, .2)
        if shape == 'box':
            for sx, sy in ((-1, 0), (1, 0), (0, -1)):
                pts = [(x - r * .7, d - r * .7), (x + r * .7, d - r * .7)] if sy else [(x + sx * r * .7, d - r * .7), (x + sx * r * .7, d + r * .7)]
                (a, b), (e, f) = pts if (sy or sx > 0) else pts[::-1]
                g.poly([(a, b, z - h), (e, f, z - h), (e, f, z + h), (a, b, z + h)], m)
            for a in (-1, 1):
                for b in (-1, 1):
                    g.box(x + a * r * .7 - .014, x + a * r * .7 + .014, d + b * r * .7 - .014, d + b * r * .7 + .014, z - h - .05, z + h + .05, wood('#4a2a20', along='z'))
                for t in (-.33, .33):
                    g.box(x - r * .7, x + r * .7, d + a * r * .7 - .008, d + a * r * .7 + .008, z + h * t * 2 - .006, z + h * t * 2 + .006, wood('#4a2a20'))
        else:
            n = 10
            prof = [((r * math.sin(math.pi * (.13 + .74 * i / n)) ** (.75 if shape == 'long' else .9)), -h + 2 * h * i / n) for i in range(n + 1)]
            g.lathe(prof, x, d, z, m, 22)
        rr = r * (.42 if shape != 'box' else .74)
        for sd in (-1, 1):
            if shape == 'box':
                g.box(x - r * .78, x + r * .78, d - r * .78, d + r * .78, z + sd * h - .02, z + sd * h + .02, wood('#4a2a20'))
            else:
                g.lathe([(0, sd * h - .02), (rr, sd * h - .02), (rr, sd * h + .025), (0, sd * h + .025)], x, d, z, gilt, 16)
        if band and shape != 'box':                                               # a gilt fish chasing its tail: two curved strokes and an eye
            f, q = emit('#ffd070', 2, 1.5), r * 1.012
            for a0 in (-.75, .55):
                pts = [(x + (q + .002) * math.sin(a0 + t * .5) * (1 - .10 * abs(math.sin(t * 2))), d - (q + .002) * math.cos(a0 + t * .5), z + r * .34 * math.sin(t * 3.0)) for t in (i * .11 for i in range(9))]
                g.tube(pts, .012, f, 4)
        g.tube([(x, d, z - h - .02), (x, d, z - h - .10)], .006, gilt, 4)
        g.ball(x, d, z - h - .12, .022, gilt, 7)
        g.lathe([(.012, 0), (.026, -.04), (.034, -.19), (0, -.19)], x, d, z - h - .13, flat(shade(c, -.05), .9), 9)
        _hung(g, x, d, z + h + .02, .006)
        g.build()
    geo.light('POINT', (x, d - r - .10, z - h * .4), power, hexmix(c, '#ffb870', .62), .14)
    K.glow(u, y, 40, hexmix(c, '#ffb870', .4), .13)
    _swing(K, name, u, d, o, 1.8, .9)


def bulb(K, u, y, d=-1.4, power=60, glow='#ffc880', pull=True, name=None):
    """bare bulb at line y on a twisted cord, with a pull string that has a button on its end"""
    x, z = X(u), Z(y, d)
    with grab() as o:
        g = G('bulb')
        g.ball(x, d, z, .058, emit(glow, 26, 4.2), 13, .072)
        g.lathe([(.026, 0), (.030, .02), (.030, .085), (.012, .11)], x, d, z + .055, brass(), 11)
        n = 26
        zt = Z(TOP, d)
        for sd in (0, math.pi):                                                   # two strands
            g.tube([(x + .009 * math.cos(i * 1.7 + sd), d + .009 * math.sin(i * 1.7 + sd), z + .16 + (zt - z - .16) * i / (n * 3)) for i in range(n * 3 + 1)], .006, flat('#7a5a40', .9), 3)
        if pull:
            g.rod((x + .035, d - .02, z + .12), (x + .035, d - .02, z - .42), .0035, flat('#d8ccb0'), 3)
            g.lathe([(.022, -.006), (.022, .006), (0, .006)], x + .035, d - .02, z - .43, flat('#c8433a', .3), 9, 'y')
        g.build()
    geo.light('POINT', (x, d - .06, z - .12), power, glow, .07)
    K.glow(u, y, 42, glow, .13)
    _swing(K, name, u, d, o, 1.7, 1.0)


def tubelight(K, u, y, w=1.35, d=-1.3, n=2, power=120, c='#ecffee', drop=1.1, dead=False, name=None, shade_='#e4e4dc'):
    """strip light on two chains, its n tubes at line y, w metres long. dead = one tube has given up; name = it buzzes and goes out now and then"""
    x, z = X(u), Z(y, d)
    g = G('batten')
    m = _m(shade_, .35, .2, .5)
    g.box(x - w / 2 - .02, x + w / 2 + .02, d - .05, d + .05, z + .005, z + .075, m)
    ys = [d - .085] if n == 1 else [d - .09, d + .09]
    for a in (-1, 1):
        g.box(x + a * (w / 2 + .005) - .022, x + a * (w / 2 + .005) + .022, min(ys) - .035, d + .125, z - .04, z + .08, m)
        q, zt, k = x + a * w * .36, min(z + .10 + drop, Z(TOP, d)), 0
        while z + .10 + k * .055 < zt:
            g.ring(q, 0, z + .10 + k * .055, .010, .020, d - (.010 if k % 2 else .003), d + (.010 if k % 2 else .003), steel(), 5)
            k += 1
        g.box(q - .05, q + .05, d - .05, d + .05, zt, zt + .03, m)
    g.rod((x + w * .1, d, z + .07), (x + w * .1 + .04, d + .02, min(z + 2.8, Z(TOP, d))), .009, rubber(), 4)
    if dead:
        g.rod((x - w / 2 + .02, ys[0], z), (x + w / 2 - .02, ys[0], z), .027, flat('#8a8a94', .3), 9)
        for a in (-1, 1):
            g.rod((x + a * (w / 2 - .02), ys[0], z), (x + a * (w / 2 - .14), ys[0], z), .0275, emit('#ff8a50', 3, 1.1), 9)
    g.build()
    with grab() as o:
        b = G('tubes')
        for i, q in enumerate(ys):
            if not (dead and i == 0):
                b.rod((x - w / 2 + .02, q, z), (x + w / 2 - .02, q, z), .028, emit(c, 16, 3.2), 9)
        b.build()
        geo.light('AREA', (x, d, z - .05), power, c, w, (0, 0, 0), .22)
        geo.light('AREA', (x, d + .06, z + .10), power * .22, c, w, (rad(98), 0, 0), .12)
    K.glow(u, y + 6, 26 + w * 26, c, .10, **(dict(link=name) if name else {}))
    if name:
        K.flicker(name, (u - w * 28 - 30, u + w * 28 + 30, y - 14, 232), o, 'buzz')


def sconce(K, u, y, style='tulip', c='#ffd8a0', power=24, d=0., name=None):
    """wall lamp, its glass at line y. style: tulip (two glass flowers on brass arms), shell (half bowl that shines up), candle (two candles, little shades),
    bulkhead (oval ship's lamp with a grid), swan (enamel shade on a bent pipe)"""
    x, z, B = X(u), Z(y, d), brass()
    with grab() as o:
        g = G('sconce')
        if style == 'shell':
            r = .19
            g.sheet(lambda p, v: (x + r * math.cos(math.pi * p) * (.35 + .65 * v ** .6), d - .012 - r * .8 * math.sin(math.pi * p) * (.25 + .75 * v ** .6), z - .13 + .22 * v), 18, 6, _shine(c, 1.45, 0, z - .13, z + .10, .9))
            for k in range(1, 7):
                p = k / 7
                g.tube([(x + (r + .003) * math.cos(math.pi * p) * (.35 + .65 * v ** .6), d - .014 - (r + .003) * .8 * math.sin(math.pi * p) * (.25 + .75 * v ** .6), z - .13 + .22 * v) for v in (0, .2, .5, .8, 1)], .005, B, 4)
            g.lathe([(.05, -.02), (.055, -.05), (0, -.06)], x, d, z - .13, B, 12, 'y')
        elif style in ('tulip', 'candle'):
            g.lathe([(.055, 0), (.05, -.02), (.02, -.03), (0, -.035)], x, d, z - .16, B, 14, 'y')
            g.box(x - .022, x + .022, d - .018, d, z - .34, z - .04, B)
            for sd in (-1, 1):
                a = x + sd * .16
                g.tube([(x, d - .02, z - .17), (x + sd * .06, d - .09, z - .24), (a, d - .13, z - .22), (a, d - .13, z - .13)], .010, B, 6)
                if style == 'tulip':
                    g.lathe([(.020, -.13), (.045, -.10), (.062, -.03), (.055, .03), (.078, .085), (.066, .08), (0, .02)], a, d - .13, z, _shine(c, 1.5, 0, z - .13, z + .08, .45), 16)
                else:
                    g.lathe([(.04, -.135), (.045, -.12), (.018, -.12), (.018, .0), (0, .0)], a, d - .13, z, flat('#efe4cc', .6), 10)
                    g.ball(a, d - .13, z + .035, .015, emit('#ffd080', 20, 4), 7, .032)
                    g.lathe([(.075, .01), (.042, .10)], a, d - .13, z + .01, _shine('#d8543a' if c == '#ffd8a0' else c, 1.2, 0, z, z + .12, .2), 14)
        elif style == 'swan':
            g.tube([(x, d, z + .20), (x, d - .16, z + .30), (x, d - .30, z + .28), (x, d - .34, z + .16)], .016, iron(), 7)
            g.lathe([(.06, 0), (.055, -.02), (0, -.025)], x, d, z + .20, iron(), 12, 'y')
            g.lathe([(.03, .17), (.07, .14), (.17, .03), (.18, .01), (.15, .01)], x, d - .34, z, _m('#2f6a4c' if c == '#ffd8a0' else c, .3, .15, .3), 20)
            g.ball(x, d - .34, z + .02, .052, emit('#ffd9a0', 26, 4.2), 11)
        else:
            g.lathe([(.12, 0), (.13, -.03), (.11, -.05)], x, d, z, iron(), 18, 'y')
            g.ball(x, d - .045, z, .095, emit(c, 8, 2.6), 14, .12, .075)
            for q in (-.05, 0, .05):
                g.tube([(x + q, d - .045 - .09 * math.sqrt(1 - e * e), z + .125 * e) for e in (-1, -.6, 0, .6, 1)], .006, iron(), 4)
            g.tube([(x + .10 * e, d - .045 - .09 * math.sqrt(1 - e * e), z) for e in (-1, -.6, 0, .6, 1)], .006, iron(), 4)
            g.tube([(x, d - .03, z + .12), (x, d - .03, z + .9)], .012, galv(), 6)
        g.build()
        if style == 'shell':
            geo.light('SPOT', (x, d - .16, z + .02), power * 2.2, c, .07, (rad(168), 0, 0), spot=125)
        elif style == 'swan':
            geo.light('SPOT', (x, d - .36, z - .04), power * 2.4, '#ffd9a0', .07, spot=140)
        else:
            geo.light('POINT', (x, d - .30, z + (.04 if style != 'bulkhead' else 0)), power, c if style != 'candle' else '#ffb870', .10)
    K.glow(u, y, 34, c, .14, **(dict(link=name) if name else {}))
    if name:
        K.flicker(name, (u - 46, u + 46, y - 50, y + 60), o, 'buzz' if style == 'bulkhead' else 'slow')


def desk_lamp(K, u, y=None, z=.78, d=-.5, style='banker', c='#2f8a5a', power=26, flip=False, at=None):
    """lamp on a table z metres high, d metres in front of the wall (or at = (x, y, z) metres). style: banker (green glass), arm (jointed, on a spring), mushroom (glows)"""
    x, d, z = at or (X(u), d, z)
    f, B = -1 if flip else 1, brass()
    g = G('desk lamp')
    if style == 'banker':
        g.lathe([(.085, 0), (.085, .015), (.03, .03), (.014, .06), (.012, .30)], x, d, z, B, 16)
        g.tube([(x, d, z + .28), (x, d - .02, z + .37)], .010, B, 6)
        G_ = _shine(c, 1.25, 0, z + .28, z + .41, .35)
        g.prism([(d - .11, z + .29), (d - .085, z + .35), (d - .03, z + .385), (d + .04, z + .38), (d + .04, z + .37), (d - .03, z + .372), (d - .078, z + .34), (d - .10, z + .29)], x - .19, x + .19, G_, smooth=True)
        g.rod((x - .13, d - .04, z + .315), (x + .13, d - .04, z + .315), .016, emit('#fff0c8', 20, 3.4), 7)
        geo.light('AREA', (x, d - .05, z + .28), power, '#ffe0a8', .32, (rad(-8), 0, 0), .10)
    elif style == 'arm':
        m = _m(c, .35, .2, .3)
        g.lathe([(.08, 0), (.08, .025), (.02, .035), (0, .035)], x, d, z, m, 16)
        a, b, e = (x, d, z + .03), (x - f * .13, d, z + .31), (x + f * .12, d - .05, z + .52)
        for p, q in ((a, b), (b, e)):
            for t in (-.012, .012):
                g.rod((p[0], p[1] + t, p[2]), (q[0], q[1] + t, q[2]), .006, steel(), 5)
            g.ball(*q, .018, steel(), 7)
        v = len(g.v)
        g.lathe([(.02, .14), (.045, .12), (.05, .07), (.095, 0), (.085, 0)], 0, 0, 0, m, 16)
        g.ball(0, 0, .02, .042, emit('#ffe0a8', 26, 4), 9)
        ca, sa = math.cos(.5 * f), math.sin(.5 * f)
        g.v[v:] = [(e[0] + f * .03 + p * ca - q * sa * -1, e[1] + r_, e[2] - .11 + q * ca - p * sa) for p, r_, q in g.v[v:]]
        geo.light('SPOT', (e[0] + f * .02, e[1], e[2] - .12), power * 1.8, '#ffdca0', .05, spot=110)
    else:
        g.lathe([(.075, 0), (.08, .02), (.035, .05), (.028, .16), (.04, .20)], x, d, z, _m(c, .25, .1, .2), 16)
        g.lathe([(.15, .19), (.165, .21), (.145, .28), (.08, .335), (0, .345)], x, d, z, _shine('#ffd9a0', 1.5, 0, z + .19, z + .35, .2), 20)
        geo.light('POINT', (x, d - .20, z + .16), power * .8, '#ffc880', .10)
    g.build()


def floor_lamp(K, u, y=None, style='fringe', c='#e0a860', h=1.62, power=50, flip=False, name=None):
    """lamp standing on the floor, foot at line y (None = near the wall). style: fringe (silk shade with tassels), arc (chrome bow with a ball), tripod (big drum shade), reading (small shade, bent neck)"""
    x, d, f = X(u), D(y) if y is not None else -.42, -1 if flip else 1
    with grab() as o:
        g = G('floor lamp')
        if style == 'arc':
            g.lathe([(.17, 0), (.17, .07), (.02, .08)], x, d, 0, marble(), 22)
            pts = [(x + f * (.95 - .95 * math.cos(t)), d, .08 + (h + .25) * math.sin(t) ** .8 if t < 1.571 else .33 + h - .62 * (1 - math.sin(t))) for t in (i * .19 for i in range(13))]
            g.tube(pts, .014, chrome(), 7)
            a = pts[-1]
            g.lathe([(.05, .16), (.15, .10), (.19, 0), (.18, 0)], a[0], a[1], a[2] - .20, chrome(), 20)
            g.ball(a[0], a[1], a[2] - .22, .12, _shine('#ffdca8', 1.6, 0, a[2] - .34, a[2] - .1, .3), 16)
            geo.light('POINT', (a[0], a[1] - .05, a[2] - .42), power, '#ffcf98', .10)
        else:
            m = brass() if style != 'tripod' else wood('#7a4a2c', .55, .3, .2, along='z')
            if style == 'tripod':
                for t in (.6, 2.55, 4.6):
                    g.rod((x + .30 * math.cos(t), d - .30 * math.sin(t) * .8, 0), (x, d, h - .36), .018, m, 6)
            else:
                g.lathe([(.14, 0), (.145, .02), (.05, .05), (.018, .08), (.018, .5), (.032, .54), (.018, .58), (.014, h - .1)], x, d, 0, m, 14)
            if style == 'reading':
                a = (x + f * .30, d - .10, h - .28)
                g.tube([(x, d, h - .12), (x + f * .04, d - .02, h + .04), (x + f * .20, d - .07, h + .06), a], .012, m, 6)
                g.lathe([(.03, .15), (.06, .14), (.13, 0), (.12, 0)], a[0], a[1], a[2] - .14, _m('#2f6a4c' if c == '#e0a860' else c, .35, .1, .2), 18)
                g.ball(a[0], a[1], a[2] - .13, .05, emit('#ffdca0', 26, 4), 10)
                geo.light('SPOT', (a[0], a[1], a[2] - .20), power * 1.8, '#ffd9a0', .07, spot=118)
            else:
                rr, hh = (.25, .30) if style == 'fringe' else (.27, .34)
                z = h - .30
                k = _shine(c, 1.4, 0, z, z + hh, .30, .55)
                if style == 'fringe':
                    n = 8
                    for i in range(n * 3):                                        # panels pull in between the wires
                        t0, t1 = 2 * math.pi * i / n / 3, 2 * math.pi * (i + 1) / n / 3
                        q = lambda t: 1 - .055 * abs(math.sin(t * n / 2))
                        for (r0, z0), (r1, z1) in zip([(rr, 0), (rr * .82, .11), (rr * .56, .22)], [(rr * .82, .11), (rr * .56, .22), (rr * .34, hh)]):
                            g.poly([(x + r0 * q(t0) * math.cos(t0), d + r0 * q(t0) * math.sin(t0), z + z0), (x + r0 * q(t1) * math.cos(t1), d + r0 * q(t1) * math.sin(t1), z + z0),
                                    (x + r1 * q(t1) * math.cos(t1), d + r1 * q(t1) * math.sin(t1), z + z1), (x + r1 * q(t0) * math.cos(t0), d + r1 * q(t0) * math.sin(t0), z + z1)], k)
                    fr = flat(shade(c, -.08), .9)
                    for i in range(46):
                        t = 2 * math.pi * i / 46
                        g.rod((x + rr * .97 * math.cos(t), d + rr * .97 * math.sin(t), z + .01), (x + rr * .985 * math.cos(t), d + rr * .985 * math.sin(t), z - .10), .006, fr, 3)
                    g.tube([(x + rr * .985 * math.cos(t), d + rr * .985 * math.sin(t), z + .004) for t in (i * math.pi / 12 for i in range(25))], .010, _m('#d8b060', .4, .1), 4)
                    g.rod((x + .05, d - .10, z), (x + .05, d - .10, z - .20), .004, brass(), 3)
                    g.ball(x + .05, d - .10, z - .21, .014, brass(), 6)
                else:
                    g.lathe([(rr, 0), (rr * .82, hh)], x, d, z, k, 26)
                g.lathe([(0, hh - .05), (rr * (.33 if style == 'fringe' else .80), hh - .02)], x, d, z, _shine('#ffe0b0', 1.8, 0, z, z + hh, 1.), 16)
                geo.light('POINT', (x, d - .12, z - .10), power * .8, '#ffc27a', .11)
                geo.light('SPOT', (x, d, z + hh + .02), power * .55, '#ffc27a', .08, (math.pi, 0, 0), spot=110)
        g.build()
    K.glow(u, SY(h - .1, d), 46, '#ffc27a', .16, **(dict(link=name) if name else {}))
    if name:
        K.flicker(name, (u - 60, u + 60, SY(h + .9, d), SY(0, d) + 24), o, 'slow')


def string_lights(K, pts, d=-.30, n=None, colors=('#ffd070', '#ff6a4a', '#5ac8e8', '#8ae07a', '#ff8ac8'), sag=.35, power=16, name=None, kind='bulb'):
    """string of small lamps drooping between the points [(u, y), ..]; kind bulb or lantern (little paper lamps); one hangs dead; name = every second one blinks"""
    r = R()
    W = [(X(u), d, Z(y, d)) for u, y in pts]
    g, sets = G('string'), ([], [])
    for j, (a, b) in enumerate(zip(W, W[1:])):
        ln = math.dist(a, b)
        m = n or max(4, round(ln / .34))
        f = lambda t: (a[0] + (b[0] - a[0]) * t, d, a[2] + (b[2] - a[2]) * t - sag * 4 * t * (1 - t))
        g.tube([f(i / 18) for i in range(19)], .008, flat('#2a3a30', .6), 4)
        for i in range(m):
            sets[(i + j) % 2].append((f((i + .5) / m), colors[(i + j) % len(colors)]))
    for x, y, z in W:
        g.lathe([(.02, 0), (.02, -.03), (0, -.035)], x, y + .03, z + .01, brass(), 6, 'y')
    dead = r.randrange(len(sets[0]))
    objs = []
    for s, group in enumerate(sets):
        with grab() as o:
            b = G('bulbs noink')
            for i, ((x, y, z), c) in enumerate(group):
                g.lathe([(.016, 0), (.018, .035), (.010, .05)], x, y, z - .035, flat('#2a3a30', .5), 7)
                m = flat('#6a6470', .3) if s == 0 and i == dead else emit(c, 9, 2.0)
                if kind == 'bulb':
                    b.lathe([(0, -.085), (.022, -.07), (.030, -.04), (.018, 0)], x, y, z - .035, m, 9)
                else:
                    b.lathe([(.02, -.13), (.055, -.10), (.062, -.065), (.050, -.03), (.02, 0)], x, y, z - .035, m if s == 0 and i == dead else emit(c, 4, 1.35), 12)
            b.build()
        objs.append(o)
    g.build()
    a, b = min(u for u, _ in pts), max(u for u, _ in pts)
    for i in range(max(1, min(2, round((b - a) / 160)))):
        u = a + (b - a) * (i + .5) / max(1, min(2, round((b - a) / 160)))
        geo.light('AREA', (X(u), d - .25, sum(z for _, _, z in W) / len(W) - sag - .1), power * 2, '#ffb890', (X(b) - X(a)) * .4, (rad(35), 0, 0), .2)
    if name:
        ys = [y for _, y in pts]
        K.flicker(name, (a - 6, b + 6, min(ys) - 6, max(ys) + sag * 30 + 10), objs[1], 'blink', period=2.2, duty=.55)


def lightbox(K, u, y, words='EXIT', c='#ff4a3a', w=None, h=.26, d=0., bg=None, name=None, pattern='slow', power=16, hang=False, arrow=None, **more):
    """small lit sign (EXIT, ON AIR, OPEN, BATHS): glass in colour c with pale letters, middle at line y. bg = colour of the glass instead (dark letters light up in c);
    hang = on two chains from above; arrow = 'left' or 'right'; name + pattern (slow, blink, buzz) = it goes out and on"""
    n = len(words) + (1.6 if arrow else 0)
    x, z, w = X(u), Z(y, d), w or max(.42, n * h * .42 + .16)
    dp = .10 if not hang else .12
    g = G('box')
    M = _m('#4a4a50', .4, .3, .4)
    g.box(x - w / 2, x + w / 2, d - dp, d if not hang else d + .02, z - h / 2, z + h / 2, M)
    if hang:
        for a in (-.38, .38):
            _hung(g, x + a * w, d - dp / 2, z + h / 2, chain=True)
    else:
        g.tube([(x, d - .04, z + h / 2), (x, d - .04, z + h / 2 + .5)], .012, galv(), 6)
    g.build()
    with grab() as o:
        b = G('glass')
        b.box(x - w / 2 + .02, x + w / 2 - .02, d - dp - .006, d - dp, z - h / 2 + .02, z + h / 2 - .02, emit(bg or c, 6, 1.5) if not bg else flat(bg, .3))
        k = h * .62
        off = 0 if not arrow else (.42 if arrow == 'left' else -.42) * k
        if arrow:
            a, sd = x + (-1 if arrow == 'left' else 1) * (w / 2 - .06 - k * .3), -1 if arrow == 'left' else 1
            pr = [(a + sd * k * .36, z), (a, z + k * .36), (a, z + k * .13), (a - sd * k * .36, z + k * .13), (a - sd * k * .36, z - k * .13), (a, z - k * .13), (a, z - k * .36)]
            b.slab(pr if sd < 0 else pr[::-1], d - dp - .012, d - dp - .006, emit('#fff2e0', 5, 2.6) if not bg else emit(c, 5, 2.2))
        b.build()
        text(words, x + off, z, k, emit('#fff2e0', 5, 2.6) if not bg else emit(c, 5, 2.2), 'BebasNeue-Regular.ttf', y=d - dp - .010, ext=.001, bev=0., width=min(w - .12 - (k if arrow else 0), len(words) * k * .47), name='sign sharp flat')
        geo.light('POINT', (x, d - dp - .30, z - .05), power, c, .12)
    if name:
        K.flicker(name, (u - w * 14 - 34, u + w * 14 + 34, y - 34, y + 46), o, pattern, **more)


def fan(K, u, y, d=-2.4, r=.80, blades=4, c='#6a4028', lamp=True, power=70, speed=110, name='fan', a0=.42):
    """ceiling fan on a long rod, blades at line y; they turn in the game (speed in degrees a second). lamp = three glass tulips below"""
    x, z = X(u), Z(y, d)
    g, B = G('fan body'), brass()
    _hung(g, x, d, z + .10, .018, B)
    g.lathe([(.03, .22), (.07, .20), (.10, .13), (.12, .05), (.12, -.02), (.09, -.07), (.03, -.09)], x, d, z, B, 20)
    if lamp:
        G_ = _shine('#ffdca8', 1.6, 0, z - .30, z - .12, .4)
        for k in range(3):
            t = 2.2 + k * 2.094
            a, b = x + .15 * math.cos(t), d + .15 * math.sin(t)
            g.tube([(x, d, z - .07), (a, b, z - .13)], .010, B, 5)
            g.lathe([(.02, -.10), (.045, -.13), (.055, -.19), (.075, -.25), (0, -.20)], a, b, z, G_, 13)
        g.rod((x, d - .04, z - .09), (x, d - .04, z - .62), .0035, B, 3)
        g.ball(x, d - .04, z - .63, .014, B, 6)
        geo.light('POINT', (x, d, z - .42), power, '#ffd2a0', .13)
    g.build()
    with grab() as o:
        b, W_ = G('fan blades'), _m(c, .4, .25, .35) if not isinstance(c, str) else wood(c, .55, .35, .3, tone=.1)
        for k in range(blades):
            t = a0 + 2 * math.pi * k / blades
            v = len(b.v)
            b.box(.10, .24, -.018, .018, .0, .014, B)
            b.poly([(.20, -.055, .006), (r, -.085, .006), (r + .025, 0, .006), (r, .085, .006), (.20, .055, .006)], W_)
            b.poly([(.20, .055, -.004), (r, .085, -.004), (r + .025, 0, -.004), (r, -.085, -.004), (.20, -.055, -.004)], W_)
            b.turn(t, 0, 0, v)
            b.shift(x, d, z + .045, v)
        b.build()
    if name:
        K.sprite(name, 'spin', u, round(SY(z + .045, d), 1), o, speed=speed, squash=.309)


@art2d.cached
def _fleck(c, n=40):
    """soft spot of light"""
    y, x = np.mgrid[0:n, 0:n] / (n - 1.) * 2 - 1
    a = np.clip((1 - np.sqrt(x * x + y * y)) * 2.1, 0, 1) ** 1.2
    out = np.zeros((n, n, 4), np.uint8)
    out[..., :3] = ImageDraw.ImageColor.getrgb(c)
    out[..., 3] = (a * 235).astype(np.uint8)
    return Image.fromarray(out)


def mirrorball(K, u, y, d=-2.0, r=.40, power=60, colors=('#fff0ff', '#ff9ad8', '#8ad8ff', '#ffe08a'), spots=60, name=None):
    """ball of small mirrors on a chain; its facets glitter in turn (name) and a few light flecks lie on the wall"""
    x, z, q = X(u), Z(y, d), R()
    n, m = 22, 11
    cols = [emit(c, 1., q_) for c, q_ in (('#8a90b8', .42), ('#565080', .40), ('#c0a8d8', .55), ('#4a6aa0', .45), ('#d8d0e8', .75))]
    lit = [emit(c, 9, 2.6) for c in colors]
    frames = []
    for f in range(4 if name else 1):
        with grab() as o:
            g, rr = G('mirrorball'), random.Random(f * 7 + 3)
            for j in range(m):
                a, b = -math.pi / 2 + math.pi * j / m, -math.pi / 2 + math.pi * (j + .9) / m
                k = max(5, int(n * math.cos((a + b) / 2)))
                for i in range(k):
                    s, t = 2 * math.pi * (i + (.5 if j % 2 else 0) + f / 4) / k, 2 * math.pi * (i + .9 + (.5 if j % 2 else 0) + f / 4) / k
                    if math.sin((s + t) / 2) > .35:                                # the far side is never seen
                        continue
                    p = lambda e, h: (x + r * math.cos(h) * math.cos(e), d + r * math.cos(h) * math.sin(e), z + r * math.sin(h))
                    g.poly([p(s, a), p(t, a), p(t, b), p(s, b)], rr.choice(lit) if rr.random() < .16 + .22 * max(0, math.sin((a + b) / 2)) else rr.choice(cols))
            g.ball(x, d, z, r * .985, flat('#1a1824', .4), 14)
            if f == 0:
                g.lathe([(.05, r * .98), (.05, r * 1.12), (.012, r * 1.16)], x, d, z, chrome(), 10)
            g.build()
        frames.append(o)
    g = G('chain')
    _hung(g, x, d, z + r * 1.1, chain=True)
    g.build()
    pics = [_fleck(c) for c in colors]                                            # soft flecks, thrown over wall and floor in rows around the ball
    for i in range(spots):
        t, row = q.uniform(-1.25, 1.25), q.choice([-.55, -.25, .1, .42, .8])
        a, zz = x + 6.5 * math.tan(t * .75), z - .3 - row * 3.4 / math.cos(t * .75) + q.uniform(-.2, .2)
        e = q.uniform(.08, .13) * (1 + abs(t) * .5)
        if any(h[0] - .15 < a < h[1] + .15 and h[2] - .15 < zz < h[3] + .15 for h in getattr(K, 'holes', [])):
            continue
        if .1 < zz < Z(2, 0):
            card(pics[i % len(pics)], a, zz, e * (1 + abs(t)), e, y=-.050, rough=1., glow=q.uniform(.5, 1.0), rot=t * row * .5, name='fleck noink')
        else:
            floor_card(pics[i % len(pics)], a * .8, -q.uniform(1.5, 14.), e * 1.3, e * 2.6, .02 + i * .0004, 1., q.uniform(.4, .8), name='fleck noink flat')
    geo.aim(geo.light('SPOT', (x - 2.2, d - 1.6, z + 1.6), power * 3, '#fff0ff', .05, spot=26), (x, d, z))
    if name:
        def show(i):
            for j, os_ in enumerate(frames):
                for e in os_:
                    e.hide_render = j != max(i, 0)
        K.anim(name, (u - r * 28 - 3, u + r * 28 + 3, y - r * 28 - 3, y + r * 28 + 3), 4, 6, show)


# ================================================================================================= pictures for walls and screens
def _canvas(w, h, bg, k=3):
    im = Image.new('RGB', (w * k, h * k), bg)
    return im, ImageDraw.Draw(im), lambda *p: [q * k for q in p]


def _body(d, s, x, y, h, coat, hair='#3a2a28', skin='#d8a888', legs='#3a3848', skirt=False, arm=0):
    """little painted person, feet at y, h high; arm = 1 raises one"""
    d.rectangle(s(x - h * .085, y - h * .42, x + h * .085, y), fill=legs if not skirt else coat)
    d.line(s(x, y - h * .36, x, y), fill='#1c1820' if not skirt else coat, width=max(1, int(s(h * .02)[0])))
    if skirt:
        d.polygon(s(x - h * .10, y - h * .5, x + h * .10, y - h * .5, x + h * .19, y - h * .12, x - h * .19, y - h * .12), fill=coat)
    d.rounded_rectangle(s(x - h * .135, y - h * .76, x + h * .135, y - h * .36), s(h * .05)[0], fill=coat)
    for sd in (-1, 1):
        e = (x + sd * h * .17, y - h * .40) if not (arm and sd > 0) else (x + sd * h * .24, y - h * .98)
        d.line(s(x + sd * h * .11, y - h * .70, *e), fill=coat, width=max(2, int(s(h * .075)[0])))
        d.ellipse(s(e[0] - h * .035, e[1] - h * .035, e[0] + h * .035, e[1] + h * .035), fill=skin)
    d.ellipse(s(x - h * .085, y - h * .97, x + h * .085, y - h * .77), fill=skin)
    d.pieslice(s(x - h * .095, y - h * 1.0, x + h * .095, y - h * .80), 175, 365, fill=hair)


PHOTOS = ('family', 'wedding', 'crew', 'dog', 'team', 'band', 'opening', 'tram', 'sailor', 'fish', 'baby', 'bridge', 'dancers', 'cook')


@art2d.cached
def _photo(kind, tone='sepia', w=150, h=110):
    """old photographs of people nobody remembers and everybody greets"""
    im, d, s = _canvas(w, h, '#c8b898')
    r = random.Random(kind)
    sky = lambda c0, c1, y: [d.line(s(0, i, w, i), fill=hexmix(c0, c1, i / y), width=4) for i in range(int(y) + 1)]
    cols = ['#8a3a3a', '#3a5a7a', '#c89a4a', '#4a6a4a', '#6a4a7a', '#d8d0c0', '#a85a3a']
    if kind in ('family', 'baby'):
        sky('#a8988a', '#d8c8a8', h)
        d.rectangle(s(0, h * .80, w, h), fill='#7a5a44')
        d.rectangle(s(w * .06, 0, w * .20, h * .82), fill='#7a4a4a')
        for i, (x, q, k) in enumerate(((.30, .72, 0), (.47, .80, 1), (.64, .62, 0), (.77, .46, 1), (.88, .36, 0)) if kind == 'family' else ((.38, .80, 1), (.62, .84, 0))):
            _body(d, s, w * x, h * .96, h * q, cols[i], ['#3a2a28', '#8a4a2a', '#2a2028'][i % 3], skirt=bool(k))
        if kind == 'baby':
            d.ellipse(s(w * .42, h * .44, w * .60, h * .60), fill='#f0e8d8')
            d.ellipse(s(w * .55, h * .44, w * .62, h * .53), fill='#e0b090')
    elif kind == 'wedding':
        sky('#b8c8d0', '#e8dcc0', h)
        d.rectangle(s(w * .22, h * .1, w * .78, h * .9), fill='#9a8a80')
        d.pieslice(s(w * .34, h * .16, w * .66, h * .9), 180, 360, fill='#4a3438')
        d.rectangle(s(w * .34, h * .52, w * .66, h * .92), fill='#4a3438')
        d.rectangle(s(0, h * .88, w, h), fill='#8a9a6a')
        _body(d, s, w * .42, h * .96, h * .70, '#2a2a34')
        _body(d, s, w * .57, h * .96, h * .66, '#f4eee4', '#8a4a2a', skirt=True)
        for _ in range(40):
            x, y = r.uniform(.2, .8) * w, r.uniform(.1, .8) * h
            d.ellipse(s(x, y, x + 1.6, y + 1.6), fill='#fff8f0')
    elif kind in ('crew', 'sailor', 'fish'):
        sky('#8aa8b8', '#e0d0b0', h * .7)
        d.rectangle(s(0, h * .62, w, h), fill='#4a7080')
        for i in range(12):
            y = r.uniform(.64, .98) * h
            d.line(s(r.uniform(0, w), y, r.uniform(0, w), y), fill='#6a90a0', width=3)
        if kind == 'crew':
            d.polygon(s(w * .05, h * .52, w * .95, h * .46, w * .86, h * .80, w * .14, h * .80), fill='#8a3a30')
            d.polygon(s(w * .05, h * .52, w * .95, h * .46, w * .94, h * .54, w * .07, h * .59), fill='#e8e0d0')
            d.rectangle(s(w * .56, h * .16, w * .74, h * .48), fill='#e8e0d0')
            d.rectangle(s(w * .60, h * .04, w * .68, h * .18), fill='#c84a3a')
            for i in range(5):
                _body(d, s, w * (.14 + .09 * i), h * .56, h * .36, cols[i])
        else:
            d.rectangle(s(0, h * .84, w, h), fill='#8a6a4a')
            _body(d, s, w * .45, h * .98, h * .84, '#e8e4dc' if kind == 'sailor' else '#d8b03a', legs='#2a3a5a', arm=1)
            if kind == 'fish':                                                    # the fish that got bigger every year
                d.ellipse(s(w * .60, h * .16, w * .74, h * .80), fill='#8a98a0')
                d.polygon(s(w * .67, h * .72, w * .58, h * .94, w * .77, h * .94), fill='#8a98a0')
                d.ellipse(s(w * .64, h * .22, w * .67, h * .26), fill='#1c1820')
    elif kind == 'dog':
        sky('#a8b898', '#c8c0a0', h)
        d.ellipse(s(w * .20, h * .46, w * .62, h * 1.2), fill='#a86a3a')
        d.ellipse(s(w * .42, h * .14, w * .74, h * .62), fill='#b87a48')
        d.polygon(s(w * .44, h * .24, w * .34, h * .58, w * .50, h * .46), fill='#7a4a28')
        d.polygon(s(w * .71, h * .22, w * .82, h * .56, w * .68, h * .46), fill='#7a4a28')
        d.ellipse(s(w * .50, h * .30, w * .55, h * .37), fill='#1c1418')
        d.ellipse(s(w * .62, h * .30, w * .67, h * .37), fill='#1c1418')
        d.ellipse(s(w * .55, h * .44, w * .63, h * .52), fill='#1c1418')
        d.polygon(s(w * .57, h * .54, w * .63, h * .54, w * .62, h * .68, w * .58, h * .68), fill='#e07a7a')
        d.arc(s(w * .44, h * .48, w * .74, h * .74), 20, 160, fill='#c8342e', width=9)
    elif kind == 'team':
        sky('#98b0c0', '#d8d0b0', h * .6)
        d.rectangle(s(0, h * .60, w, h), fill='#7a8a4a')
        for i in range(6):
            _body(d, s, w * (.12 + .152 * i), h * .84, h * .52, '#b8383a', legs='#e8e0d0')
        for i in range(5):
            _body(d, s, w * (.20 + .152 * i), h * 1.06, h * .52, '#b8383a', ['#3a2a28', '#8a4a2a'][i % 2], legs='#e8e0d0')
        d.ellipse(s(w * .46, h * .82, w * .54, h * .93), fill='#e8e0d0')
    elif kind == 'band':
        sky('#2a1c3a', '#6a2a4a', h)
        d.polygon(s(w * .3, 0, w * .45, 0, w * .7, h, w * .1, h), fill='#7a3a5a')
        d.rectangle(s(0, h * .84, w, h), fill='#3a2028')
        for i in range(4):
            _body(d, s, w * (.18 + .21 * i), h * .94, h * .66, ['#e0b050', '#3a7a9a', '#e8e0d0', '#c84a3a'][i], arm=i == 1)
        d.ellipse(s(w * .40, h * .64, w * .60, h * .98), fill='#d8d0c8', outline='#c84a3a', width=6)
        d.line(s(w * .08, h * .60, w * .32, h * .52), fill='#c87a3a', width=14)
    elif kind == 'opening':
        sky('#a8c0d0', '#e8dcc0', h * .3)
        d.rectangle(s(w * .08, h * .12, w * .92, h * .86), fill='#a85a44')
        d.rectangle(s(w * .08, h * .20, w * .92, h * .36), fill='#2f5a4a')
        art2d.line(d, 'GRAND OPENING', 'BebasNeue-Regular.ttf', h * .15 * 3, h * .20 * 3, '#f0e0b0', w * 3)
        d.rectangle(s(w * .14, h * .42, w * .42, h * .74), fill='#e8d8a0')
        d.rectangle(s(w * .66, h * .42, w * .86, h * .74), fill='#e8d8a0')
        d.rectangle(s(w * .48, h * .42, w * .60, h * .86), fill='#5a2a24')
        d.rectangle(s(0, h * .86, w, h), fill='#a8a098')
        for i, x in enumerate((.36, .50, .64)):
            _body(d, s, w * x, h * .96, h * .50, cols[i + 1], skirt=i == 1)
        d.line(s(w * .1, h * .72, w * .9, h * .72), fill='#d8343a', width=7)
    elif kind == 'tram':
        sky('#b0b8b8', '#e0d4b8', h * .7)
        for i, x in enumerate((0, .2, .42, .66, .84)):
            d.rectangle(s(w * x, h * (.12 + .08 * (i % 3)), w * (x + .24), h * .74), fill=['#8a6a5a', '#a87a5a', '#7a7068'][i % 3])
            for j in range(6):
                d.rectangle(s(w * (x + .03 + .06 * (j % 3)), h * (.30 + .16 * (j // 3)), w * (x + .06 + .06 * (j % 3)), h * (.38 + .16 * (j // 3))), fill='#4a4448')
        d.rectangle(s(0, h * .74, w, h), fill='#8a8078')
        d.rounded_rectangle(s(w * .26, h * .38, w * .70, h * .82), 18, fill='#3a6a5a')
        d.rectangle(s(w * .29, h * .46, w * .67, h * .60), fill='#e8e0c0')
        for i in range(5):
            d.rectangle(s(w * (.285 + .078 * i), h * .44, w * (.297 + .078 * i), h * .62), fill='#3a6a5a')
        d.line(s(w * .48, h * .38, w * .56, h * .16, w, h * .10), fill='#2a2428', width=3)
        d.line(s(0, h * .88, w, h * .88), fill='#4a4448', width=4)
    elif kind == 'bridge':
        sky('#8a9ab8', '#f0c890', h * .75)
        d.ellipse(s(w * .62, h * .44, w * .76, h * .62), fill='#ffe8b0')
        d.rectangle(s(0, h * .70, w, h), fill='#5a6a88')
        for x in (.28, .72):
            d.rectangle(s(w * x - 3, h * .14, w * x + 3, h * .84), fill='#4a3a48')
        d.arc(s(w * .28, -h * .42, w * .72, h * .56), 0, 180, fill='#4a3a48', width=5)
        for sd in (0, 1):
            d.line(s(0 if not sd else w, h * .54, w * (.28 if not sd else .72), h * .14), fill='#4a3a48', width=5)
        d.rectangle(s(0, h * .56, w, h * .62), fill='#4a3a48')
        for i in range(9):
            d.line(s(w * (.30 + .05 * i), h * .56, w * (.30 + .05 * i), h * (.14 + .42 * (1 - abs(i - 4) / 4 * .9) * .92)), fill='#4a3a48', width=2)
    elif kind == 'dancers':
        sky('#6a3a4a', '#a85a4a', h)
        for i in range(14):
            x, y = r.uniform(0, w), r.uniform(0, h * .3)
            d.ellipse(s(x, y, x + 5, y + 5), fill=r.choice(['#f0d080', '#f0a0a0', '#a0d0e0']))
        d.ellipse(s(w * .1, h * .80, w * .9, h * 1.1), fill='#c89a6a')
        _body(d, s, w * .41, h * .94, h * .70, '#2a2a38', arm=1)
        _body(d, s, w * .60, h * .94, h * .66, '#d8434a', '#3a2a28', skirt=True)
    else:
        sky('#d8d0b8', '#c8b898', h)
        for i in range(9):
            for j in range(5):
                d.rectangle(s(i * w / 9 + 1, j * h / 7 + 1, (i + 1) * w / 9 - 1, (j + 1) * h / 7 - 1), fill='#e8e4d4')
        d.rectangle(s(0, h * .74, w, h), fill='#8a8c90')
        _body(d, s, w * .46, h * 1.02, h * .80, '#f0ece4', arm=1)
        d.rounded_rectangle(s(w * .40, h * .06, w * .52, h * .26), 12, fill='#f4f0e8')
        d.ellipse(s(w * .54, h * .12, w * .78, h * .22), fill='#c8843a')
    im = im.resize((w, h), Image.LANCZOS)
    if tone in ('sepia', 'grey'):
        g = im.convert('L')
        a = np.asarray(g, np.float32)[..., None] / 255
        lo, hi = (np.array(q, np.float32) for q in (((52, 34, 30), (240, 220, 180)) if tone == 'sepia' else ((38, 38, 48), (232, 230, 224))))
        im = Image.fromarray((lo + (hi - lo) * np.clip(a * 1.1 - .06, 0, 1)).astype(np.uint8))
    else:
        im = Image.blend(im, Image.new('RGB', im.size, '#e8b880'), .12)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, h - 1), outline='#f0e8d8', width=4)
    return im.convert('RGBA')


@art2d.cached
def _chart(w=260, h=190):
    """old harbour map of Bellwether"""
    im, d, s = _canvas(w, h, '#dcc89a', 2)
    r = random.Random(4)
    coast = [(0, 60), (30, 72), (52, 60), (80, 88), (96, 128), (130, 120), (150, 150), (176, 136), (204, 158), (w, 146), (w, h), (0, h)]
    d.polygon(s(*[q for p in coast for q in p]), fill='#8ab0a8')
    for k in (5, 11, 18):
        d.line(s(*[q for x, y in coast[:-2] for q in (x, y + k)]), fill='#6a948e', width=1)
    d.line(s(0, 20, 60, 34, 110, 30, 128, 60, 140, 118), fill='#7aa8a4', width=9)
    for _ in range(130):
        x, y = r.uniform(4, w - 20), r.uniform(6, 60 + r.uniform(0, 70))
        if im.getpixel((int(x * 2), int(y * 2))) == (220, 200, 154):
            d.rectangle(s(x, y, x + r.uniform(4, 11), y + r.uniform(3, 8)), fill=r.choice(['#b8906a', '#a87858', '#c8a878']))
    d.line(s(20, 0, 70, 100), fill='#a8483a', width=3)
    d.line(s(0, 44, w, 70), fill='#a8483a', width=3)
    d.ellipse(s(208, 158, 248, 186), outline='#4a3428', width=2)
    d.polygon(s(228, 154, 232, 172, 228, 190, 224, 172), fill='#a8342e')
    d.polygon(s(210, 172, 228, 168, 246, 172, 228, 176), fill='#4a3428')
    art2d.line(d, 'BELLWETHER HARBOR', 'Rye-Regular.ttf', 30, 326, '#4a3428', 420)
    d.rectangle(s(2, 2, w - 3, h - 3), outline='#4a3428', width=4)
    return im.resize((w, h), Image.LANCZOS).convert('RGBA')


NOTES = (                                       # (paper, ink, lines, kind): kind strips = tear-off telephone numbers
    ('#f4eedc', '#2a2433', ('DRUMMER', 'WANTED', 'OWN VAN'), 'strips'), ('#f0dc6a', '#8a2a2a', ('PIANO', 'FOR SALE', 'ONE KEY SHORT'), ''),
    ('#cfe4ea', '#26406a', ('LOST:', 'ONE TUBA', 'NO HURRY'), ''), ('#f4eedc', '#2a2433', ('ROOM FREE', 'NO TUBAS', 'KETTLE ST'), 'strips'),
    ('#f0c8c0', '#7a2a3a', ('KITTENS', 'FREE', 'BRING BOX'), 'cat'), ('#d8ecc8', '#2a5a3a', ('SOFTBALL', 'SUNDAY 10', 'BRING BASES'), ''),
    ('#f4eedc', '#a8322e', ('WHO TOOK', 'MY SOUP?', '- HAL'), ''), ('#e8e4f0', '#3a2a5a', ('CHOIR', 'THURSDAYS', 'BASS NEEDED'), 'strips'),
    ('#f4eedc', '#2a2433', ('FOUND:', '1 TOOTH', 'ASK AT DESK'), ''), ('#f0dc6a', '#2a2433', ('DANCE', 'SAT. 8 PM', 'UPSTAIRS'), ''),
    ('#fffaf0', '#c83a3a', ('', '', ''), 'child'), ('#cfe4ea', '#2a2433', ('SEWING', 'MENDING', 'ZIPS'), 'strips'),
)


@art2d.cached
def _note(i, w=120, h=150):
    """a piece of paper for a notice board"""
    bg, c, words, kind = NOTES[i % len(NOTES)]
    im, d, s = _canvas(w, h, bg, 2)
    if kind == 'child':
        d.rectangle(s(8, 96, w - 8, 128), fill='#7ac06a')
        d.polygon(s(20, 62, 48, 36, 76, 62), fill='#d8483a')
        d.rectangle(s(24, 62, 72, 104), fill='#f0c050')
        d.rectangle(s(42, 80, 56, 104), fill='#5a7ac0')
        d.ellipse(s(84, 14, 110, 40), fill='#f8c020')
        for k in range(8):
            a = k * .785
            d.line(s(97 + 17 * math.cos(a), 27 + 17 * math.sin(a), 97 + 25 * math.cos(a), 27 + 25 * math.sin(a)), fill='#f8c020', width=5)
        _body(d, s, 92, 112, 44, '#c84a9a', skirt=True)
        d.text(s(10, 126), 'FOR MOM', font=art2d.font('PermanentMarker-Regular.ttf', 38), fill='#3a4ab0')
    else:
        low = 34 if kind == 'strips' else 46 if kind == 'cat' else 8
        hh = (h - low - 10) / 3
        for k, t in enumerate(words):
            art2d.line(d, t, 'AlfaSlabOne-Regular.ttf' if k == 0 else 'BebasNeue-Regular.ttf', hh * 1.5 if k == 0 else hh * 1.75, (6 + k * hh) * 2, c if k != 1 else shade(c, .12), w * 2)
        if kind == 'strips':
            d.line(s(0, h - 34, w, h - 34), fill=c, width=2)
            for k in range(8):
                x = k * w / 8
                if k in (2, 5, 6):
                    d.rectangle(s(x + 1, h - 33, x + w / 8 - 1, h), fill='#7a5a3c')
                else:
                    d.line(s(x, h - 34, x, h), fill=c, width=2)
                    for q in range(4):
                        d.line(s(x + 4, h - 28 + q * 6, x + w / 8 - 4, h - 28 + q * 6), fill=c, width=2)
        elif kind == 'cat':
            art2d._pic(d, 'cat', w * .6, (h - 50) * 2, w * 1.4, h * 2 - 6, c, bg)
    return im.resize((w, h), Image.LANCZOS).convert('RGBA')


@art2d.cached
def _monthly(pic='boat', month='AUGUST', ring=21, word='PIE!', w=150, h=210, first=0):
    """calendar sheet: a picture, a month, days crossed out, one day that matters. The story plays in August 1988, which began on a Monday (first = 0)"""
    im, d, s = _canvas(w, h, '#f2ecdc', 2)
    bg = dict(boat=('#7ab8d0', '#f0e0b8'), wheel=('#f0a860', '#f8e0a0'), house=('#a8c8a0', '#f0e8c0'), cat=('#d8a0a8', '#f8e8d0'), pie=('#e8c890', '#fff0d0'), cup=('#c88a5a', '#f8e0c0')).get(pic, ('#8ab0c8', '#f0e0c0'))
    for i in range(int(h * .52) * 2):
        d.line((0, i, w * 2, i), fill=hexmix(*bg, i / h), width=1)
    art2d._pic(d, pic, w * .30, h * .10, w * 1.70, h * .94, '#4a3038', '#f4ecd8')
    d.rectangle(s(0, h * .52, w, h * .64), fill='#b8342e')
    art2d.line(d, month, 'BebasNeue-Regular.ttf', h * .24, h * 1.03, '#fff4e0', w * 2)
    cw, ch = w / 7.6, h * .062
    for k in range(31):
        x, y = w * .04 + cw * ((k + first) % 7 + .5), h * .68 + ch * ((k + first) // 7 + .1)
        d.text(s(x, y), str(k + 1), font=art2d.font('BebasNeue-Regular.ttf', 21), fill='#b8342e' if (k + first) % 7 == 6 else '#3a3040', anchor='mm')
        if k + 1 < ring - 4:
            d.line(s(x - 4, y - 4, x + 4, y + 4), fill='#6a6070', width=2)
        if k + 1 == ring:
            d.ellipse(s(x - 8, y - 7, x + 8, y + 7), outline='#d82a2a', width=5)
            d.text(s(min(x + 12, w - 30), y - 2), word, font=art2d.font('PermanentMarker-Regular.ttf', 26), fill='#d82a2a', anchor='lm' if x < w * .62 else 'mm')
    return im.resize((w, h), Image.LANCZOS).convert('RGBA')


CHANNELS = ('boxing', 'news', 'race', 'soap', 'test', 'weather', 'snow', 'cartoon')


@art2d.cached
def _channel(kind, i=0, w=160, h=120):
    """four pictures (i) of a television programme"""
    im, d, s = _canvas(w, h, '#3a4a6a', 2)
    r = random.Random(i * 7 + 1)
    if kind == 'boxing':
        d.rectangle(s(0, 0, w, h * .55), fill='#28283c')
        for k in range(60):
            x, y = r.uniform(0, w), r.uniform(0, h * .5)
            d.ellipse(s(x, y, x + 5, y + 6), fill=r.choice(['#4a4458', '#5a5068', '#3a3850']))
        d.rectangle(s(0, h * .72, w, h), fill='#a8c8d0')
        for y, c in ((.40, '#e84a4a'), (.50, '#f0f0f0'), (.60, '#4a7ae8')):
            d.line(s(0, h * y, w, h * y), fill=c, width=4)
        x = [0, 4, 9, 3][i % 4]
        _body(d, s, w * .36 + x, h * .92, h * .62, '#c89070', legs='#e8d040')
        _body(d, s, w * .62 + x * .6, h * .92, h * .62, '#8a5a44', legs='#d83a3a')
        d.line(s(w * .40 + x, h * .50, w * (.44, .55, .50, .46)[i % 4] + x, h * (.46, .40, .44, .52)[i % 4]), fill='#c89070', width=11)
        q = w * (.44, .55, .50, .46)[i % 4] + x
        d.ellipse(s(q - 5, h * .38, q + 6, h * .49), fill='#d82a2a')
        if i % 4 == 1:
            art2d._pic(d, 'star', w * 1.16, h * .5, w * 1.44, h * .9, '#ffe860', '#fff')
    elif kind == 'news':
        d.rectangle(s(0, 0, w, h), fill='#4a6a9a')
        d.rectangle(s(w * .60, h * .12, w * .94, h * .46), fill='#d8e4f0')
        art2d._pic(d, 'skyline', w * 1.22, h * .3, w * 1.86, h * .9, '#5a7090', '#7a90b0')
        d.ellipse(s(w * .26, h * .16, w * .46, h * .48), fill='#e0b090')
        d.pieslice(s(w * .24, h * .10, w * .48, h * .42), 170, 370, fill='#6a4a34')
        d.rounded_rectangle(s(w * .16, h * .50, w * .56, h), 20, fill='#5a3a4a')
        d.polygon(s(w * .31, h * .49, w * .41, h * .49, w * .36, h * .70), fill='#f0f0f0')
        d.ellipse(s(w * .335, h * .39, w * .385, h * (.42 + .02 * (i % 2))), fill='#8a3a3a')
        d.rectangle(s(0, h * .80, w, h * .93), fill='#c83a34')
        art2d.line(d, 'BELLWETHER 6 NEWS', 'BebasNeue-Regular.ttf', 30, h * 1.61, '#fff', w * 2)
    elif kind == 'race':
        d.rectangle(s(0, 0, w, h * .4), fill='#8ac0e0')
        d.rectangle(s(0, h * .4, w, h), fill='#7aa84a')
        d.rectangle(s(0, h * .62, w, h * .94), fill='#c8a070')
        for k in range(5):
            x, y = w * (.12 + .19 * k) + ((i * (k + 2)) % 5) * 3, h * (.70 + .05 * (k % 3))
            c = ['#5a3420', '#2a2028', '#a8683a', '#e0d8d0', '#7a4a2a'][k]
            d.ellipse(s(x - 12, y - 7, x + 10, y + 6), fill=c)
            d.polygon(s(x + 6, y - 4, x + 18, y - 16, x + 23, y - 12, x + 10, y + 3), fill=c)
            for q in (-9, -4, 5, 9):
                d.line(s(x + q, y + 3, x + q + (6 if (i + k + q) % 2 else -6), y + 15), fill=c, width=4)
            d.ellipse(s(x - 5, y - 16, x + 4, y - 5), fill=['#e8d040', '#d83a3a', '#4a7ae0', '#e88ac0', '#f0f0f0'][k])
        for k in range(7):
            x = (k * 26 - i * 9) % (w + 20) - 10
            d.line(s(x, h * .5, x, h * .62), fill='#f4f4f4', width=5)
        d.line(s(0, h * .52, w, h * .52), fill='#f4f4f4', width=5)
    elif kind == 'soap':
        d.rectangle(s(0, 0, w, h), fill='#c87a6a')
        d.rectangle(s(w * .62, 0, w, h * .7), fill='#e8b090')
        for sd, x, c, hc in ((-1, .33, '#e8b898', '#8a3a24'), (1, .68, '#d8a080', '#2a2024')):
            x += [0, .01, .02, .01][i % 4] * -sd
            d.pieslice(s(w * x - 30, h * .06, w * x + 30, h * .90), 150, 390, fill=hc)
            d.ellipse(s(w * x - 21, h * .16, w * x + 21, h * .78), fill=c)
            d.ellipse(s(w * x - sd * 4 - 11, h * .40, w * x - sd * 4 - 4, h * .46), fill='#2a2028')
            d.ellipse(s(w * x - sd * 4 + 4, h * .40, w * x - sd * 4 + 11, h * .46), fill='#2a2028')
            d.ellipse(s(w * x - sd * 6 - 6, h * .60, w * x - sd * 6 + 6, h * (.64 + .02 * (i % 2))), fill='#c83a4a')
        if i % 4 == 2:
            d.ellipse(s(w * .36, h * .50, w * .385, h * .57), fill='#c8e8ff')
    elif kind == 'test':
        for k, c in enumerate(('#e8e8e8', '#e8e040', '#40d8e0', '#50d050', '#d850c8', '#e04040', '#4048d0')):
            d.rectangle(s(w * k / 7, 0, w * (k + 1) / 7, h), fill=c)
        d.ellipse(s(w * .18, h * .06, w * .82, h * .94), fill='#28283a', outline='#f0f0f0', width=5)
        d.rectangle(s(w * .20, h * .42, w * .80, h * .60), fill='#f0f0f0')
        art2d.line(d, 'PLEASE STAND BY', 'BebasNeue-Regular.ttf', 30, h * .87, '#28283a', w * 2 * .62, x=w * .46, align='l')
    elif kind == 'weather':
        d.rectangle(s(0, 0, w, h), fill='#5a9ad0')
        d.polygon(s(w * .1, h * .2, w * .5, h * .1, w * .66, h * .5, w * .5, h * .9, w * .2, h * .8), fill='#8ac070')
        d.ellipse(s(w * .18, h * .24, w * .34, h * .45), fill='#ffe040')
        for q in (0, 1, 2):
            d.ellipse(s(w * (.34 + .05 * q), h * .50, w * (.46 + .05 * q), h * .64), fill='#f4f4f8')
            d.line(s(w * (.38 + .05 * q), h * .67, w * (.36 + .05 * q), h * (.76 + .02 * (i % 2))), fill='#3a5ad0', width=5)
        _body(d, s, w * .80, h * 1.05, h * .86, '#d8a03a', arm=i % 2)
    elif kind == 'cartoon':
        d.rectangle(s(0, 0, w, h * .74), fill='#ffd86a')
        d.rectangle(s(0, h * .74, w, h), fill='#6ac08a')
        x, y = w * (.2 + .2 * (i % 4)), h * (.62 if i % 2 else .54)
        d.ellipse(s(x - 14, y - 14, x + 14, y + 14), fill='#e85a9a')
        for q in (-6, 6):
            d.ellipse(s(x + q - 4, y - 9, x + q + 4, y + 1), fill='#fff')
            d.ellipse(s(x + q - 1, y - 6, x + q + 2.5, y - 2), fill='#1c1420')
        d.line(s(x - 6, y + 14, x - 9, h * .76), fill='#1c1420', width=5)
        d.line(s(x + 6, y + 14, x + 9, h * .76), fill='#1c1420', width=5)
        d.polygon(s(w * .82, h * .76, w * .90, h * .50, w * .98, h * .76), fill='#8a5ad0')
    else:
        q = np.random.default_rng(i).integers(60, 210, (h, w), np.uint8)
        im = Image.merge('RGB', [Image.fromarray(q)] * 3).resize((w * 2, h * 2), Image.NEAREST)
    im = im.resize((w, h), Image.LANCZOS)
    a = np.asarray(im, np.float32)
    a[::3] *= .80                                                                 # scan lines
    return Image.fromarray(a.astype(np.uint8)).convert('RGBA')


# ================================================================================================= small things on shelves
def _at(y, dp, gap=.05):
    """depth of the front of a thing that is dp metres deep: y = line of its front foot, None = pushed against the wall"""
    return -(dp + gap) if y is None else D(y)


def _pad(g, x0, x1, y0, y1, z0, z1, m, e=.38, n=9):
    """cushion: a box with full round edges"""
    a, b, c, p, q, h = (x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
    f = lambda t: math.copysign(abs(t) ** e, t)

    def fn(u, v):
        s, t = 2 * math.pi * u, math.pi * (v - .5)
        return p + a * f(math.cos(t)) * f(math.cos(s)), q + b * f(math.cos(t)) * f(math.sin(s)), h + c * f(math.sin(t))
    g.sheet(fn, n * 2, n, m)


def _item(g, q, x, y, z, r, hm=.4):
    """one small thing with its left side at x, middle depth y, standing on z; returns its width"""
    c = r.choice(['#c8503a', '#e0b050', '#4a8a7a', '#5a78b0', '#e8dcc0', '#a86a9a', '#d8804a'])
    F = lambda k, rough=.45: flat(k, rough)
    w = .14
    if q == 'jar':
        w, h = r.uniform(.11, .15), min(hm * .9, r.uniform(.16, .26))
        g.lathe([(w * .44, 0), (w * .46, h * .8), (w * .38, h * .86), (0, h * .86)], x + w / 2, y, z, F(r.choice(['#c8503a', '#d8a040', '#7a9a4a', '#a83a48', '#e0c890', '#6a4a34']), .2), 12)
        g.lathe([(w * .40, h * .86), (w * .40, h), (0, h)], x + w / 2, y, z, F(r.choice(['#c83a34', '#d8d0c0', '#c8a050', '#3a6a8a'])), 12)
        g.box(x + w * .2, x + w * .8, y - w * .47, y - w * .44, z + h * .22, z + h * .58, F('#f0e8d0', .8))
    elif q == 'tin':
        w, h = r.uniform(.11, .15), min(hm * .9, r.uniform(.14, .2))
        k = r.choice(['#d8433a', '#3a7a8a', '#e0a83a', '#4a8a4a', '#e8e0d0'])
        for i in range(2 if hm > .42 and r.random() < .45 else 1):
            zz = z + i * (h + .004)
            g.lathe([(w * .47, 0), (w * .47, h * .12)], x + w / 2, y, zz, F('#b8bcc4', .25), 14)
            g.lathe([(w * .465, h * .12), (w * .465, h * .88)], x + w / 2, y, zz, F(k), 14)
            g.lathe([(w * .47, h * .42), (w * .47, h * .64)], x + w / 2, y, zz, F('#f0e8d0' if k != '#e8e0d0' else '#c83a34'), 14)
            g.lathe([(w * .47, h * .88), (w * .47, h), (w * .42, h * .97), (0, h * .97)], x + w / 2, y, zz, F('#b8bcc4', .25), 14)
    elif q == 'bottle':
        w, h = r.uniform(.08, .11), min(hm * .95, r.uniform(.24, .34))
        g.lathe([(w * .42, 0), (w * .45, h * .55), (w * .16, h * .74), (w * .15, h * .94), (w * .2, h * .95), (w * .2, h), (0, h)], x + w / 2, y, z, F(r.choice(['#3a7a4a', '#7a4a24', '#a8c8c8', '#c89a3a', '#5a3a6a', '#b83a34']), .12), 11)
        g.box(x + w * .2, x + w * .8, y - w * .47, y - w * .43, z + h * .16, z + h * .42, F(r.choice(['#f0e4c8', '#e0b850', '#d8e0e0']), .8))
    elif q == 'book':
        w = 0
        for i in range(r.randint(4, 9)):
            t, h = r.uniform(.022, .05), min(hm * .95, r.uniform(.18, .27))
            k = F(r.choice(['#a83a34', '#2f5a7a', '#c89a44', '#4a6a4a', '#6a4a7a', '#d8ccb0', '#8a5a3a', '#2a3a4a']), .7)
            g.box(x + w, x + w + t, y - .09, y + .08, z, z + h, k)
            if r.random() < .6:
                g.box(x + w + t * .15, x + w + t * .85, y - .092, y - .09, z + h * .70, z + h * .80, F('#e8d490', .5))
            w += t + .002
        if r.random() < .4:                                                       # the last one leans
            h = .21
            g.slab([(x + w + .05, z), (x + w + .085, z), (x + w + .037, z + h), (x + w + .002, z + h)], y - .09, y + .08, F(c, .7))
            w += .09
    elif q == 'box':
        w, h = r.uniform(.16, .30), min(hm * .9, r.uniform(.12, .26))
        k = r.choice(['#c8a068', '#b88a54', '#d8d0c0', '#5a7a8a', '#b84a3c'])
        g.box(x, x + w, y - .10, y + .09, z, z + h, F(k, .8))
        g.box(x + w * .15, x + w * .6, y - .102, y - .10, z + h * .3, z + h * .7, F('#f0e8d4', .8))
    elif q == 'mug':
        w = 0
        for i in range(r.randint(2, 4)):
            k = r.choice(['#e8e0d0', '#c84a3a', '#4a7a9a', '#e0b050', '#5a9a7a'])
            g.lathe([(.036, 0), (.040, .09), (.034, .09), (.034, .02)], x + w + .045, y - .02, z, F(k, .25), 12)
            g.ring(x + w + .094, 0, z + .045, .018, .028, y - .028, y - .014, F(k, .25), 9)
            w += .125
    elif q == 'plate':
        w, k = r.uniform(.20, .28), r.choice(['#e8e4d8', '#8ab0c8', '#d88a6a', '#a8c0a0'])
        g.lathe([(0, -.02), (w * .30, -.015), (w * .48, -.035), (w * .48, -.02), (0, 0)], x + w / 2, y + .06, z + w * .48, F(k, .2), 20, 'y')
        g.ring(x + w / 2, 0, z + w * .48, w * .34, w * .38, y + .024, y + .032, F(shade(k, -.25), .3), 20)
    elif q == 'teapot':
        w, k = .30, F(r.choice(['#4a7ab0', '#c84a3a', '#e8dcc0', '#5a9a7a']), .2)
        g.ball(x + .15, y, z + .085, .085, k, 14, .08)
        g.lathe([(.045, .16), (.03, .175), (.012, .18), (.016, .195), (0, .20)], x + .15, y, z, k, 10)
        g.tube([(x + .22, y, z + .07), (x + .27, y, z + .10), (x + .29, y, z + .15)], [.022, .016, .011], k, 7)
        g.ring(x + .06, 0, z + .09, .035, .05, y - .008, y + .008, k, 12)
    elif q == 'cup':                                                              # a trophy
        w, h = r.uniform(.13, .20), min(hm * .95, r.uniform(.20, .40))
        k = _m(r.choice(['#e0b048', '#e0b048', '#c8ccd4', '#c08050']), .22, .05, .15, metal=.7)
        g.box(x + w * .22, x + w * .78, y - w * .28, y + w * .28, z, z + h * .18, F('#3a2a28', .3))
        g.box(x + w * .34, x + w * .66, y - w * .285, y - w * .28, z + h * .05, z + h * .13, brass())
        g.lathe([(w * .20, h * .18), (w * .05, h * .28), (w * .05, h * .40), (w * .22, h * .52), (w * .36, h * .80), (w * .38, h), (w * .32, h)], x + w / 2, y, z, k, 16)
        for sd in (-1, 1):
            g.tube([(x + w / 2 + sd * w * .32, y, z + h * .92), (x + w / 2 + sd * w * .52, y, z + h * .84), (x + w / 2 + sd * w * .46, y, z + h * .66), (x + w / 2 + sd * w * .26, y, z + h * .60)], .007, k, 5)
    elif q == 'linen':
        w, zz = r.uniform(.28, .36), z
        k = r.choice(['#e8e0d0', '#8ab0b8', '#d8a0a0', '#c8c890'])
        for i in range(r.randint(3, 6)):
            _pad(g, x, x + w, y - .11, y + .09, zz, zz + .055, cloth(shade(k, r.uniform(-.06, .06))), .3, 5)
            zz += .05
    elif q == 'plant':
        w = .22
        pottery(g, x + .11, y, z, r.uniform(.055, .075), r.choice(['bush', 'fern', 'cactus', 'flowers']))
    elif q == 'trail':                                                            # ivy that hangs down over the edge
        w = .30
        pottery(g, x + .15, y, z, .075, 'bush')
        for i in range(5):
            e = x + r.uniform(.04, .26)
            ln = r.uniform(.25, .75)
            pts = [(e + .03 * math.sin(t * 5 + i), y - .10 - .03 * math.sin(t * 3), z + .12 - t * ln) for t in (k / 7 for k in range(8))]
            g.tube(pts, .005, flat('#4a6a3a'), 3)
            for p in pts[1:]:
                g.leaves(p[0], p[1], p[2], .04, .04, leaf(), 4, .05)
    elif q == 'duck':
        w, k = .15, F('#f0c030', .3)
        g.ball(x + .07, y, z + .045, .055, k, 11, .045)
        g.ball(x + .10, y - .01, z + .105, .034, k, 10)
        g.box(x + .125, x + .155, y - .022, y + .002, z + .095, z + .105, F('#e8742a'))
        g.ball(x + .115, y - .038, z + .115, .006, F('#1a1418'), 5)
    elif q == 'robot':
        w, k = .16, _m(r.choice(['#c8483a', '#4a8ab0', '#b8bcc0']), .3, .2, .2)
        g.box(x + .03, x + .13, y - .04, y + .04, z + .06, z + .18, k)
        g.box(x + .045, x + .115, y - .035, y + .035, z + .19, z + .25, k)
        for e in (.06, .10):
            g.ball(x + e, y - .038, z + .222, .011, emit('#ffe070', 6, 2.4), 6)
            g.box(x + e - .016, x + e + .016, y - .03, y + .03, z, z + .06, F('#5a5a64'))
        for e in (.012, .148):
            g.box(x + e - .012, x + e + .012, y - .02, y + .02, z + .08, z + .17, F('#5a5a64'))
        g.rod((x + .08, y, z + .25), (x + .08, y, z + .30), .004, steel(), 4)
        g.ball(x + .08, y, z + .30, .010, F('#e83a34'), 5)
    elif q == 'truck':
        w, k = .30, _m(r.choice(['#d8433a', '#3a7ab8', '#e0a83a']), .3, .25, .2)
        g.box(x, x + .19, y - .05, y + .05, z + .035, z + .13, k)
        g.box(x + .20, x + .28, y - .05, y + .05, z + .035, z + .11, F('#e8dcc0'))
        g.box(x + .235, x + .282, y - .052, y + .05, z + .068, z + .10, F('#5a8aa8', .1))
        for e in (.05, .23):
            g.lathe([(.030, -.012), (.030, .012), (0, .012)], x + e, y - .05, z + .030, F('#2a2428'), 11, 'y')
            g.lathe([(.030, -.012), (0, -.014)], x + e, y - .05, z + .030, F('#2a2428'), 11, 'y')
            g.lathe([(.012, -.018), (0, -.02)], x + e, y - .05, z + .030, F('#d8d0c0'), 7, 'y')
    elif q == 'radio':
        w = .38
        g.box(x, x + w, y - .09, y + .09, z, z + .22, wood(r.choice(['#8a5232', '#a86a3c', '#6a3a2a']), .6, .35, .3))
        g.lathe([(.075, 0), (.075, -.006), (0, -.006)], x + .11, y - .09, z + .11, F('#d8c498', .9), 18, 'y')
        for i in range(5):
            g.box(x + .045, x + .175, y - .10, y - .096, z + .065 + i * .022, z + .071 + i * .022, F('#8a6a44'))
        g.box(x + .21, x + .35, y - .097, y - .09, z + .13, z + .185, emit('#ffd488', 4, 1.7))
        for e in (.24, .32):
            g.lathe([(.020, 0), (.018, -.022), (0, -.024)], x + e, y - .09, z + .065, brass(), 10, 'y')
        g.tube([(x + w - .04, y + .05, z + .22), (x + w + .08, y + .06, z + .62)], .0045, chrome(), 4)
    elif q == 'globe':
        w = .24
        g.lathe([(.07, 0), (.06, .015), (.012, .03), (.012, .06)], x + .12, y, z, wood('#6a4028'), 12)
        g.ball(x + .12, y, z + .16, .10, _m('#4a86a8', .3, .1, .2), 15)
        for k in range(6):
            a, b = r.uniform(-1.1, 1.1), r.uniform(-.7, .9)
            g.ball(x + .12 + .097 * math.sin(a) * math.cos(b), y - .097 * math.cos(a) * math.cos(b), z + .16 + .097 * math.sin(b), r.uniform(.018, .034), F('#b8a860', .6), 6, None, .008)
        g.tube([(x + .12 + .112 * math.sin(t), y, z + .16 + .112 * math.cos(t)) for t in (.4 + i * .27 for i in range(11))], .006, brass(), 5)
    elif q == 'ship':                                                             # a model of the ferry with matchstick masts
        w = .42
        g.slab([(x + .02, z + .10), (x + .06, z + .05), (x + .34, z + .05), (x + .41, z + .115), (x + .33, z + .10)], y - .035, y + .035, _m('#8a3a30', .4, .2, .3))
        g.box(x + .10, x + .16, y - .03, y + .03, z, z + .05, F('#5a3a28'))
        g.box(x + .25, x + .31, y - .03, y + .03, z, z + .05, F('#5a3a28'))
        for e, h in ((.12, .30), (.23, .36)):
            g.rod((x + e, y, z + .09), (x + e, y, z + h), .005, F('#c8a070'), 4)
            g.sheet(lambda p, v, e=e, h=h: (x + e + (p - .5) * .13 * (1 - .4 * v), y - .035 * math.sin(p * math.pi), z + .13 + (h - .16) * v), 5, 4, cloth('#ece2cc'))
        g.rod((x + .40, y, z + .11), (x + .23, y, z + .36), .002, F('#e8dcc0'), 3)
        g.rod((x + .02, y, z + .10), (x + .12, y, z + .30), .002, F('#e8dcc0'), 3)
    elif q == 'photo':
        w, h = r.choice([(.16, .21), (.21, .16)])
        g.box(x, x + w, y - .01, y + .01, z, z + h, r.choice([brass(), wood('#6a4028'), F('#d8d0c0')]))
        g.box(x + .018, x + w - .018, y - .013, y - .01, z + .018, z + h - .018, F('#e8dcc0', .8))
        g.ball(x + w * .4, y - .013, z + h * .58, w * .13, F('#a87a5a', .8), 8, None, .004)
        g.slab([(x + w * .2, z + .02), (x + w * .62, z + .02), (x + w * .52, z + h * .45), (x + w * .30, z + h * .45)], y - .017, y - .013, F(c, .8))
    elif q == 'helmet':
        w, k = .27, _m(r.choice(['#e8b83a', '#e8e0d0', '#c8483a']), .35, .35, .4)
        g.lathe([(.125, .0), (.130, .008), (.108, .02), (.10, .07), (.07, .12), (.03, .143), (0, .147)], x + .135, y, z, k, 18)
        g.box(x + .12, x + .15, y - .10, y + .08, z + .10, z + .15, k)
    elif q == 'vase':
        w, h = r.uniform(.12, .17), min(hm * .9, r.uniform(.20, .34))
        g.lathe([(w * .28, 0), (w * .48, h * .38), (w * .32, h * .74), (w * .18, h * .85), (w * .26, h), (w * .2, h)], x + w / 2, y, z, F(r.choice(['#3a7a9a', '#c86a4a', '#e0c890', '#7a4a7a', '#4a8a6a']), .2), 15)
        if r.random() < .5:
            for i in range(4):
                e, t = x + w / 2 + r.uniform(-.08, .08), z + h + r.uniform(.08, .2)
                g.rod((x + w / 2, y, z + h * .9), (e, y, t), .004, flat('#5a7a3a'), 3)
                g.ball(e, y, t, .025, F(r.choice(['#e85a6a', '#f0c040', '#f0e8f0'])), 6)
    elif q == 'camera':
        w = .17
        g.box(x, x + .16, y - .035, y + .03, z, z + .10, F('#2a2830', .5))
        g.box(x, x + .16, y - .037, y + .03, z + .075, z + .105, F('#c0c4cc', .25))
        g.lathe([(.036, 0), (.034, -.045), (.026, -.045), (0, -.03)], x + .08, y - .035, z + .045, F('#3a3840', .2), 13, 'y')
    elif q == 'basket':
        w = .30
        k = wood('#b8884c', .6, .8, .4)
        for i in range(5):
            g.lathe([(.115 + i * .006, i * .032), (.122 + i * .006, i * .032 + .016), (.118 + i * .006, i * .032 + .032)], x + .15, y, z, k, 16)
        for i in range(6):
            g.ball(x + .15 + .07 * math.cos(i), y + .06 * math.sin(i), z + .17, .042, F(r.choice(['#d8483a', '#e8a03a', '#a8c04a']), .3), 8)
    elif q == 'candle':
        w = .10
        g.lathe([(.04, 0), (.045, .012), (.015, .014), (.015, .11), (0, .11)], x + .05, y, z, F('#efe4cc', .6), 9)
        g.ball(x + .05, y, z + .135, .009, emit('#ffd080', 18, 4), 6, .022)
    elif q == 'typewriter':
        w = .40
        g.prism([(y - .15, z), (y + .12, z), (y + .12, z + .15), (y - .02, z + .15), (y - .15, z + .05)], x + .02, x + .38, F('#2f5a6a', .35))
        g.lathe([(.022, 0), (.022, .42)], x - .01, y + .06, z + .17, F('#2a2830', .5), 10, 'x')
        for j in range(3):
            for i in range(9):
                g.lathe([(.011, .002), (0, .003)], x + .07 + i * .033 + j * .01, y - .125 + j * .035, z + .062 + j * .027, F('#f0e8d8', .3), 6)
        g.box(x + .10, x + .30, y + .055, y + .062, z + .17, z + .34, F('#f0e8d8', .9))
    elif q == 'fishbowl':
        w = .26
        g.ball(x + .13, y, z + .11, .115, _shine('#8ac0d0', .55, 0, z, z + .22, .3, .3), 16, .105)
        g.lathe([(.06, .205), (.075, .22)], x + .13, y, z, F('#d0e8f0', .1), 16)
        g.ball(x + .12, y - .112, z + .11, .030, F('#f07a2a', .3), 8, .017, .008)
        g.poly([(x + .095, y - .114, z + .11), (x + .070, y - .114, z + .135), (x + .070, y - .114, z + .088)], F('#f07a2a', .3))
    elif q == 'cat':
        w = .30
        _cat(g, x + .15, y, z, r.choice(['#3a3038', '#c87a3a', '#d8d0c8']))
    return w


KINDS = dict(                                   # what stands on a shelf, by its trade; mix = a household
    mix=('jar', 'book', 'vase', 'photo', 'tin', 'mug', 'plant', 'box', 'plate', 'radio', 'candle', 'ship', 'basket', 'teapot'),
    pantry=('jar', 'tin', 'tin', 'jar', 'box', 'bottle', 'basket'), books=('book', 'book', 'book', 'photo', 'book', 'globe', 'book'), bottles=('bottle', 'bottle', 'bottle', 'mug'),
    china=('plate', 'mug', 'teapot', 'plate', 'vase'), trophies=('cup', 'cup', 'photo', 'cup'), toys=('duck', 'robot', 'truck', 'box', 'ship'), linen=('linen',),
    boxes=('box', 'box', 'tin', 'box'), plants=('plant', 'trail', 'plant'), works=('helmet', 'box', 'tin', 'mug', 'radio', 'jar'), office=('book', 'box', 'photo', 'book', 'camera', 'plant', 'typewriter'),
    curios=('ship', 'globe', 'vase', 'camera', 'photo', 'candle', 'book', 'robot'),
)


def _row(g, kind, x0, x1, y, z, r, hm=.4, gap=(.02, .10), dense=1.):
    """fills a board from x0 to x1 (metres) with things of KINDS[kind] (or of a list), middle depth y; no thing twice in a row"""
    have, x, last = KINDS[kind] if isinstance(kind, str) else kind, x0 + r.uniform(.01, .05), None
    while x < x1 - .10:
        q = r.choice([k for k in have if k != last] or have)
        need = dict(radio=.40, typewriter=.42, ship=.44, truck=.32, book=.30, basket=.32, linen=.36, teapot=.32, plate=.28).get(q, .24)
        if x + need > x1:
            q = r.choice(['jar', 'candle', 'bottle', 'tin'] if kind not in ('linen', 'books', 'trophies') else dict(linen=['linen'], books=['vase'], trophies=['cup'])[kind])
            if x + .16 > x1 or kind == 'linen':
                break
        if r.random() < dense:
            x += _item(g, q, x, y, z, r, hm)
        else:
            x += .15
        x += r.uniform(*gap)
        last = q


# ================================================================================================= plain furniture: storage
def shelf(K, u, y, w=1.3, kind='mix', n=1, dp=.26, step=.44, mat=None, d=0., dense=.94, name='shelf'):
    """n wall boards on brackets, the lowest one at line y, w metres wide, full of things. kind = one of KINDS: mix, pantry, books, bottles, china, trophies,
    toys, linen, boxes, plants, works, office, curios, or a list of single things ('radio', 'cat', 'fishbowl', 'duck' ..)"""
    r, g, x, z = R(), G(name), X(u), Z(y, d - dp)
    m = _m(mat, .5, .3, .5) if mat else wood('#8a5a38', .55, .45, .5)
    for i in range(n):
        zz = z + i * step
        g.box(x - w / 2, x + w / 2, d - dp, d, zz - .035, zz, m)
        for a in ([-.38, .38] if w < 1.9 else [-.44, 0, .44]):
            g.prism([(d - dp * .85, zz - .035), (d - .015, zz - .035 - dp * .8), (d, zz - .035 - dp * .8), (d, zz - .035)], x + a * w - .014, x + a * w + .014, m)
        _row(g, kind, x - w / 2, x + w / 2, d - dp * .5, zz, r, step if n > 1 else .42, dense=dense)
    g.build()
    return z


def rack(K, u, y=None, w=1.6, h=2.0, kind='boxes', n=None, dp=.42, style='wood', mat=None, side=True):
    """open shelves standing on the floor, things of `kind` (see shelf) on every board, something large on top. style: wood, steel, bookcase (closed sides, cornice);
    kind may be a list with one entry per board, lowest first"""
    r, g, x, d = R(), G('rack'), X(u), _at(y, dp)
    n = n or max(3, round(h / .46))
    M = _m(mat, .5, .4, .6) if mat else dict(wood=wood('#8a6240', .55, .6, .6), steel=_m('#6a7a80', .45, .45, .7), bookcase=wood('#6a3e28', .5, .4, .5))[style]
    st = h / n
    a, b = x - w / 2, x + w / 2
    if style == 'bookcase':
        for q in (a, b - .035):
            g.box(q, q + .035, d, d + dp, 0, h, M)
        g.box(a, b, d + dp - .015, d + dp, .08, h, wood('#4a2a20', .5, .5, .4))
        g.box(a - .04, b + .04, d - .04, d + dp, h - .02, h + .05, M)
        g.box(a - .02, b + .02, d - .02, d + dp, h + .05, h + .08, M)
        g.box(a, b, d - .015, d, 0, .09, M)
    else:
        t = .028 if style == 'steel' else .035
        for q in (a + t, b - t):
            for e in (d + t, d + dp - t):
                g.box(q - t, q + t, e - t * .7, e + t * .7, 0, h, M)
        if side:                                                                  # crossed braces behind
            for q0, q1 in ((a, b), (b, a)):
                g.rod((q0, d + dp - .01, .12), (q1, d + dp - .01, h - .1), .010, M, 4)
    for i in range(n):
        z = .10 + i * st
        g.box(a + .01, b - .01, d + .01, d + dp - .01, z - .03, z, M)
        _row(g, kind[i % len(kind)] if isinstance(kind, (list, tuple)) else kind, a + .05, b - .05, d + min(dp * .42, .16), z, r, st - .06, (.01, .05))
    if style != 'bookcase':
        g.box(a, b, d, d + dp, h - .03, h, M)
    q = r.choice(['suit', 'box', 'plant', 'roll'])
    if q == 'suit':
        g.box(x - w * .3, x + w * .12, d + .06, d + dp - .04, h + .08, h + .28, _m('#7a4a34', .6, .4, .4))
        g.box(x - w * .28, x - w * .25, d + .05, d + .06, h + .08, h + .28, brass())
        g.box(x + w * .07, x + w * .10, d + .05, d + .06, h + .08, h + .28, brass())
        g.tube([(x - w * .14, d + .05, h + .24), (x - w * .14, d + .02, h + .30), (x - w * .04, d + .02, h + .30), (x - w * .04, d + .05, h + .24)], .010, flat('#3a2420'), 5)
    elif q == 'box':
        for i in range(2):
            e = x - w * .3 + i * w * .32
            g.box(e, e + w * .28, d + .05, d + dp - .03, h + .08, h + .08 + r.uniform(.2, .34), wood('#b08a58', .85, .9, .4, .1))
    elif q == 'plant':
        pottery(g, x + w * .22, d + dp * .5, h + .08, .09, 'fern')
    else:
        for i in range(3):
            g.tube([(a + .1, d + .1 + i * .1, h + .13 + (i == 1) * .08), (b - .2, d + .1 + i * .1, h + .13 + (i == 1) * .08)], .045, flat(r.choice(['#e8dcc0', '#c8d0c8', '#d8b888']), .8), 9)
    g.build()


def cabinet(K, u, y=None, w=1.0, h=.95, style='sideboard', c='#7a4a30', dp=.48, things='mix', open_=True):
    """furniture with doors: sideboard (two doors, two drawers), dresser (plates on boards above), drawers (chest, one drawer never shuts), cupboard (tall, two doors);
    open_ = a door or a drawer stands open with a sleeve or a tie hanging out; things = what stands on top (see shelf)"""
    r, g, x, d = R(), G('cabinet'), X(u), _at(y, dp)
    M, T, B = _m(c, .42, .35, .5), _m(shade(c, -.10), .42, .35, .5), brass()
    if style == 'cupboard':
        h = max(h, 1.75)
    a, b = x - w / 2, x + w / 2
    g.box(a, b, d + .02, d + dp, .08, h, M)
    g.box(a + .03, b - .03, d + .05, d + dp, 0, .08, T)
    g.box(a - .03, b + .03, d - .01, d + dp, h, h + .035, T)

    def front_(x0, x1, z0, z1, kind):
        """door or drawer front with a raised field and a knob"""
        g.box(x0 + .008, x1 - .008, d, d + .02, z0 + .008, z1 - .008, M)
        g.box(x0 + .05, x1 - .05, d - .010, d, z0 + .05, z1 - .05, T if kind == 'door' else M)
        if kind == 'door':
            g.ball(x1 - .03 if x0 < x - .01 else x0 + .03, d - .022, (z0 + z1) / 2 + .05, .016, B, 7)
        else:
            for e in ((.28, .72) if x1 - x0 > .5 else (.5,)):
                g.ball(x0 + (x1 - x0) * e, d - .022, (z0 + z1) / 2, .015, B, 7)
    if style == 'drawers':
        n = max(3, round(h / .24))
        s = (h - .10) / n
        k = r.randrange(1, n) if open_ else -1
        for i in range(n):
            z0, z1 = .10 + i * s, .10 + (i + 1) * s
            if i == k:                                                            # pulled out, a sock over the edge
                g.box(a + .03, b - .03, d - .17, d + .02, z0 + .02, z0 + .04, M)
                g.box(a + .02, b - .02, d - .19, d - .17, z0 + .008, z1 - .008, M)
                g.box(a + .06, b - .06, d - .16, d, z1 - .10, z1 - .05, cloth('#d8ccb8'))
                for e in (.28, .72):
                    g.ball(a + w * e, d - .21, (z0 + z1) / 2, .015, B, 7)
                e = a + w * r.uniform(.3, .6)
                q = cloth(r.choice(['#c8483a', '#4a7aa8', '#e0b050']))
                g.box(e, e + .07, d - .205, d - .16, z1 - .02, z1 + .006, q)
                g.slab([(e - .01, z1 - .20), (e + .075, z1 - .16), (e + .07, z1), (e, z1)], d - .206, d - .196, q)
            else:
                front_(a + .02, b - .02, z0, z1, 'drawer')
    else:
        zd = h - .22 if style != 'cupboard' else h - .02
        if style != 'cupboard':
            for i in range(2):
                front_(a + .02 + i * (w - .04) / 2, a + .02 + (i + 1) * (w - .04) / 2, zd, h - .01, 'drawer')
        for i in range(2):
            p, q = a + .02 + i * (w - .04) / 2, a + .02 + (i + 1) * (w - .04) / 2
            if i == 1 and open_:                                                  # ajar: dark inside, the door turned towards us
                g.box(p + .01, q - .01, d - .002, d, .11, zd - .01, flat('#241a22'))
                if style == 'cupboard':
                    g.sheet(lambda u_, v: (p + .06 + .16 * u_ + .02 * math.sin(v * 9), d - .03 - .02 * math.sin(u_ * 9), .30 + 1.0 * v), 6, 8, cloth(r.choice(['#a83a4a', '#4a6a8a', '#c8a05a'])))
                v = len(g.v)
                ww = q - p - .016
                g.box(-ww, 0, -.02, 0, .108, zd - .008, M)
                g.box(-ww + .05, -.05, -.03, -.02, .158, zd - .058, T)
                g.turn(1.0, 0, 0, v)
                g.shift(q - .008, d, 0, v)
            else:
                front_(p, q, .10, zd, 'door')
    top = h + .035
    if style == 'dresser':
        for i in range(3):
            z = top + .36 * (i + 1)
            g.box(a + .02, b - .02, d + dp - .20, d + dp, z - .025, z, M)
        for q in (a, b - .03):
            g.box(q, q + .03, d + dp - .22, d + dp, top, top + 1.12, M)
        g.box(a - .03, b + .03, d + dp - .24, d + dp, top + 1.10, top + 1.15, T)
        g.box(a, b, d + dp - .015, d + dp, top, top + 1.1, T)
        for i in range(3):
            _row(g, 'china', a + .05, b - .05, d + dp - .11, top + .36 * i, r, .34, (.02, .06))
        for i in range(6):                                                        # mugs on hooks
            q = a + .1 + i * (w - .2) / 5
            g.lathe([(.03, 0), (.036, .075), (.03, .07)], q, d + dp - .19, top + .23, flat(r.choice(['#e8e0d0', '#c84a3a', '#4a7a9a']), .25), 9)
    elif things:
        _row(g, things, a + .03, b - .03, d + dp * .5, top, r, .42)
    g.build()
    return top


def glasscase(K, u, y=None, w=1.1, h=1.75, kind='china', c='#6a3e28', dp=.42, n=None, lit='#ffe2b0', power=16, sign=None, foot=.45):
    """lit show case with glass doors: kind as in shelf (china, trophies, curios, toys ..); sign = little brass plate"""
    r, g, x, d = R(), G('glass case'), X(u), _at(y, dp)
    M = _m(c, .42, .3, .5)
    a, b = x - w / 2, x + w / 2
    g.box(a, b, d + .02, d + dp, .06, foot, M)
    for i in range(2):
        g.box(a + .03 + i * w / 2, a - .03 + (i + 1) * w / 2, d + .005, d + .02, .11, foot - .04, M)
    g.box(a + .03, b - .03, d + .05, d + dp, 0, .06, flat('#2a1c20'))
    g.box(a - .02, b + .02, d, d + dp, foot, foot + .03, M)
    g.box(a - .03, b + .03, d - .01, d + dp, h - .05, h + .02, M)
    g.box(a, b, d + dp - .02, d + dp, foot, h, _m('#d8c8a0' if lit else shade(c, -.1), .8, .1, .3))
    for q in (a, b - .035, x - .02):
        g.box(q, q + (.035 if q != x - .02 else .04), d + .01, d + .035, foot, h, M)
    for q in (a, b - .02):
        g.box(q, q + .02, d + .03, d + dp, foot, h, M)
    n = n or max(2, round((h - foot) / .42))
    s = (h - foot - .06) / n
    for i in range(n):
        z = foot + .03 + i * s
        if i:
            g.box(a + .02, b - .02, d + .06, d + dp - .02, z - .012, z, flat('#c8e0dc', .1))
        _row(g, kind, a + .05, b - .05, d + dp * .55, z, r, s - .05, (.02, .07))
    for e in (-.05, .05):
        g.ball(x + e, d - .005, (foot + h) / 2, .013, brass(), 6)
    g.build()
    p = G('pane noink flat')
    p.quad(a + .035, b - .035, foot + .03, h - .05, d + .022, glass(refl=.05, dirt=.03))
    p.build()
    if lit:
        geo.light('AREA', (x, d + .10, h - .07), power, lit, w * .8, (rad(12), 0, 0), .08)
    if sign:
        text(sign, x, h - .015, .05, brass(), 'BebasNeue-Regular.ttf', y=d - .016, ext=.002, bev=0., width=w * .8, name='sign sharp')


def lockers(K, u, y=None, n=5, h=1.85, c='#4a7a8a', open_=None, names=('MILO', 'ROSA', 'BIG AL', 'TINY', 'JUNE', 'OTTO', 'PEG', 'SAM'), top=True):
    """row of n steel lockers with names on tape; open_ = number of the one that stands open (None = by chance, -1 = none): a coat, a mirror and a photograph inside"""
    r, g, x, dp, w = R(), G('lockers'), X(u), .45, .34
    d = _at(y, dp)
    k = r.randrange(n) if open_ is None else open_
    a = x - n * w / 2
    F = _m(shade(c, -.12), .45, .4, .6)
    g.box(a, a + n * w, d + .03, d + dp, .10, h, F)
    g.box(a, a + n * w, d + .05, d + dp, 0, .10, flat('#2a2630'))
    g.prism([(d - .01, h), (d + dp, h), (d + dp, h + .16)], a - .01, a + n * w + .01, F)
    words = r.sample(list(names), min(n, len(names)))

    def door(M):
        """one door around x 0..w, front at 0"""
        g.box(.008, w - .008, -.018, 0, .115, h - .012, M)
        for i in range(4):
            for z in (h - .16 - i * .045, .22 + i * .045):
                g.prism([(-.030, z), (-.018, z + .022), (-.018, z + .002)], .07, w - .07, M)
        g.box(w - .075, w - .045, -.036, -.018, .92, 1.08, steel())
    for i in range(n):
        M = _m(shade(c, r.uniform(-.05, .06)), .42, .45, .6, under='#7a6a60')
        x0, v = a + i * w, len(g.v)
        if i == k:                                                                # somebody's whole life in 34 centimetres
            g.box(x0 + .012, x0 + w - .012, d + .02, d + .03, .12, h - .02, flat('#2a2430'))
            q = cloth(r.choice(['#c8743a', '#3a5a8a', '#8a3a4a']))
            g.sheet(lambda u_, t: (x0 + .05 + (w - .10) * (u_ if t < .9 else .25 + u_ * .5), d + .005 - .03 * math.sin(u_ * 14) * (1 - t * .5), .72 + .82 * t), 9, 7, q)
            g.box(x0 + .03, x0 + w - .03, d - .02, d + .02, .13, .20, flat('#e8e0d0', .7))
            for e in (.06, .18):
                g.box(x0 + e, x0 + e + .09, d - .05, d + .02, .20, .27, flat('#d8483a' if e < .1 else '#d8d4cc', .5))
            v = len(g.v)
            door(M)
            g.box(.07, w - .07, .001, .006, 1.15, 1.42, flat('#c8dce8', .06, .9))
            g.box(.10, w - .13, .001, .006, .72, .98, flat('#e8d8b0', .8))
            g.turn(1.95, 0, 0, v)
            g.shift(x0, d + .02, 0, v)
        else:
            door(M)
            g.shift(x0, d + .02, 0, v)
            if r.random() < .55:
                g.box(x0 + w - .085, x0 + w - .035, d - .045, d - .02, .86, .92, brass())
                g.ring(x0 + w - .06, 0, .92, .014, .022, d - .038, d - .028, steel(), 8, 0, math.pi)
            if i < len(words):
                g.box(x0 + .05, x0 + w - .09, d - .003, d + .001, 1.40, 1.48, flat('#ece4d0', .8))
                text(words[i], x0 + w / 2 - .02, 1.44, .055, flat('#2a2028'), 'PermanentMarker-Regular.ttf', y=d - .005, ext=.001, bev=0., width=w - .17, rot=r.uniform(-.06, .06), name='sign sharp flat')
            if r.random() < .4:                                                   # a dent
                e, z = x0 + r.uniform(.10, .22), r.uniform(.4, .75)
                g.lathe([(.05, .004), (.02, .010), (0, .011)], e, d - .003, z, flat(shade(c, -.35), .5), 9, 'y')
    if top:
        e = a + w * r.uniform(.4, n - 2.4)
        q = cloth(r.choice(['#b83a3a', '#2a4a7a', '#4a6a4a']))
        g.tube([(e, d + .22, h + .24), (e + .06, d + .22, h + .245), (e + .56, d + .22, h + .245), (e + .62, d + .22, h + .24)], [.05, .13, .13, .05], q, 12)
        g.tube([(e + .16, d + .10, h + .30), (e + .22, d + .04, h + .44), (e + .40, d + .04, h + .44), (e + .46, d + .10, h + .30)], .012, flat('#e8dcc0'), 5)
        g.ball(a + n * w - .22, d + .24, h + .22, .115, flat('#d87a3a', .7), 13)
    g.build()


def crates(K, u, y=None, n=3, words=('BELL COLA', 'ORANGES', 'FRAGILE', 'PIER 9', 'TEA', 'THIS WAY UP', 'EMPTIES'), c='#a87e4c', fill=None):
    """wooden crates with stencilled words, one stands on edge; fill = bottles, oranges or straw in the top one"""
    r, g, x, d, z = R(), G('crates'), X(u), _at(y, .42, .08), 0.
    ws = r.sample(list(words), min(n, len(words)))
    fill = fill or r.choice(['bottles', 'oranges', 'straw'])
    for i in range(n):
        w, h, dp = r.uniform(.54, .72), r.uniform(.30, .40), .42
        a = x + r.uniform(-.07, .07)
        M, e = wood(shade(c, r.uniform(-.05, .05)), .5, .8, .6, 1.1), .014
        top = i == n - 1
        k = 3
        for j in range(k):
            z0, z1 = z + .012 + j * h / k, z + (j + 1) * h / k - .008
            g.box(a - w / 2, a + w / 2, d, d + e, z0, z1, M)
            for q in (a - w / 2, a + w / 2 - e):
                g.box(q, q + e, d, d + dp, z0, z1, M)
        g.box(a - w / 2, a + w / 2, d + dp - e, d + dp, z, z + h, M)
        for q in (a - w / 2 + .03, a + w / 2 - .03):
            g.box(q - .035, q + .035, d - .016, d, z, z + h, M)
        g.box(a - w / 2 + e, a + w / 2 - e, d + e, d + dp, z, z + (h - .10 if top else h - .01), flat('#3a2a24'))
        if i < len(ws):
            text(ws[i], a, z + h / 2, .105, flat('#4a2420', .8), 'StardosStencil-Bold.ttf', y=d - .002, ext=.001, bev=0., width=min(w - .20, len(ws[i]) * .066), name='sign sharp flat')
        if top:
            for q in range(26 if fill == 'straw' else 12):
                p, t = a + r.uniform(-.42, .42) * w, d + r.uniform(.08, dp - .08)
                if fill == 'oranges':
                    g.ball(p, t, z + h - .06 + r.uniform(0, .05), .048, flat('#f08a2a', .5), 9)
                elif fill == 'straw':
                    g.rod((p, t, z + h - .10), (p + r.uniform(-.14, .14), t + r.uniform(-.1, .05), z + h + r.uniform(.0, .09)), .006, flat('#e0c070'), 3)
                else:
                    p, t = a - w * .36 + (q % 6) * w * .144, d + .11 + (q // 6) * .15
                    g.lathe([(.033, 0), (.034, .16), (.013, .22), (.013, .28), (.016, .28), (.016, .30), (0, .30)], p, t, z + h - .20, flat(r.choice(['#3a7a4a', '#7a4a24', '#3a7a4a']), .12), 8)
        z += h
    g.build()
    return z


def sacks(K, u, y=None, n=3, words='RICE|50 LB', c='#d8c49a', cat_=False):
    """full sacks leaning on each other, tied at the neck; cat_ = one is occupied"""
    r, x, d0 = R(), X(u), _at(y, .52, .10)
    pos = [(0, 0, 0), (.46, .10, 0), (.22, .16, .50), (-.44, .16, 0), (.90, .18, 0)][:n]
    for i, (a, b, z) in enumerate(pos):
        g, h, w = G('sack'), r.uniform(.60, .72), .25
        M = cloth(shade(c, r.uniform(-.08, .06)))
        t0 = r.uniform(-.06, .06)
        lie = z > 0
        if lie:                                                                   # lies across the others
            _pad(g, x + a - .36, x + a + .36, d0 + b - .02, d0 + b + .40, z + .02, z + .27, M, .55, 10)
        else:
            def fn(p, v, a=a, b=b, h=h, t0=t0, i=i):
                k = math.sin(math.pi * min(1, .10 + v * .90) ** .72) ** .42 if v < .86 else .30 + (.98 - v) * 1.4
                q = 2 * math.pi * p
                f = lambda t: math.copysign(abs(t) ** .72, t)
                bump = 1 + .035 * math.sin(q * 3 + v * 7 + i)
                return x + a + (w * k * f(math.cos(q))) * bump + t0 * v, d0 + b + .20 + .19 * k * f(math.sin(q)) * bump, h * v
            g.sheet(fn, 20, 12, M)
            g.lathe([(.085, 0), (.09, .025), (.085, .05)], x + a + t0 * .88, d0 + b + .20, h * .86, flat('#8a5a34'), 11)
            for k in range(7):                                                    # frilled mouth
                q = k * .9
                g.poly([(x + a + t0 + .07 * math.cos(q), d0 + b + .2 + .07 * math.sin(q), h * .92), (x + a + t0 + .07 * math.cos(q + .9), d0 + b + .2 + .07 * math.sin(q + .9), h * .92),
                        (x + a + t0 + .13 * math.cos(q + .7), d0 + b + .2 + .12 * math.sin(q + .7), h * 1.05), (x + a + t0 + .13 * math.cos(q + .2), d0 + b + .2 + .12 * math.sin(q + .2), h * 1.03)], M)
            for j, t in enumerate(words.split('|')[:2]):
                text(t, x + a + t0 * .4, h * (.52 - j * .17), .13 if j == 0 else .065, flat('#a83a30' if j == 0 else '#3a3a50', .9), 'StardosStencil-Bold.ttf', y=d0 + b - .004, ext=.001, bev=0., width=min(.30, len(t) * .085), name='sign sharp flat')
        g.build()
    if cat_:
        g = G('cat')
        a, b, z = pos[min(2, n - 1)]
        _catnap(g, x + a, d0 + b + .16, z + (.27 if z else .66), '#c87a3a')
        g.build()


def barrel(K, u, y=None, r=.27, h=.78, c='#7a5236', top='lid', words=None, tap=False):
    """oak barrel with hoops; top: lid, apples, brollies (umbrellas), checkers (a board game somebody has left)"""
    q, g, x, d = R(), G('barrel'), X(u), _at(y, 2 * r, .06) + r
    n = 20
    k = lambda t: r * (.80 + .20 * math.sin(math.pi * t))
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + .94) / n
        M = wood(shade(c, [.0, .05, -.04, .02][i % 4]), .55, .6, .6, 1.3, 'z', .4)
        for j in range(6):
            t0, t1 = j / 6, (j + 1) / 6
            g.poly([(x + k(t0) * math.cos(a), d + k(t0) * math.sin(a), h * t0), (x + k(t0) * math.cos(b), d + k(t0) * math.sin(b), h * t0), (x + k(t1) * math.cos(b), d + k(t1) * math.sin(b), h * t1), (x + k(t1) * math.cos(a), d + k(t1) * math.sin(a), h * t1)], M)
    g.lathe([(k(0) - .012, 0), (k(.5) - .014, h * .5), (k(1) - .012, h - .03), (0, h - .03)], x, d, 0, flat('#2a1c1c'), 20)
    for t in (.05, .24, .76, .95):
        g.lathe([(k(t) + .004, -.022), (k(t) + .010, 0), (k(t) + .004, .022)], x, d, h * t, iron(), 22)
    if top == 'apples':
        for i in range(16):
            a, e = q.uniform(0, 6.28), q.uniform(0, r * .62)
            g.ball(x + e * math.cos(a), d + e * math.sin(a), h - .01 + q.uniform(0, .05), .042, flat(q.choice(['#c8342e', '#d8583a', '#a8b83a']), .3), 9)
    elif top == 'brollies':
        for i in range(5):
            a = i * 1.26
            e = (x + .22 * math.cos(a), d + .16 * math.sin(a), h + q.uniform(.24, .38))
            g.rod((x + .08 * math.cos(a), d + .06 * math.sin(a), .3), e, .022, flat(q.choice(['#2a2a38', '#a83a3a', '#3a5a4a', '#c8a03a']), .7), 6)
            g.tube([e, (e[0], e[1], e[2] + .05), (e[0] + .035, e[1], e[2] + .08), (e[0] + .065, e[1], e[2] + .05)], .010, wood('#8a5a34'), 5)
    else:
        g.lathe([(k(1) - .02, 0), (0, .001)], x, d, h - .015, wood('#8a6240', .55, .6, .6), 20)
        if top == 'checkers':
            v = len(g.v)
            g.box(-.19, .19, -.19, .19, 0, .025, flat('#7a3a2a', .4))
            for i in range(8):
                for j in range(8):
                    if (i + j) % 2:
                        g.quadz(-.176 + i * .044, -.132 + i * .044, -.176 + j * .044, -.132 + j * .044, .027, flat('#e8d8b0', .5))
            for i in range(11):
                a, b = q.randrange(8), q.randrange(8)
                g.lathe([(.017, .028), (.017, .040), (0, .040)], -.154 + a * .044, -.154 + b * .044, 0, flat('#c8342e' if i % 2 else '#2a2428', .4), 9)
            g.turn(.3, 0, 0, v)
            g.shift(x, d, h, v)
    if tap:
        g.rod((x, d - r, .22), (x, d - r - .11, .22), .018, brass(), 7)
        g.box(x - .03, x + .03, d - r - .09, d - r - .075, .235, .27, brass())
    g.build()
    if words:
        text(words, x, h * .5, .13, flat('#e0c890', .9), 'StardosStencil-Bold.ttf', y=d - r - .008, ext=.001, bev=0., width=min(r * 1.1, len(words) * .08), name='sign sharp flat')


def stack(K, u, y=None, n=3, c='#b08a58', words=('FRAGILE', 'KITCHEN', 'MISC.', 'DO NOT OPEN', 'XMAS', 'BOOKS', "GRANDMA'S", 'CABLES ?')):
    """cardboard boxes on top of each other, somebody has written on them; the top one is open"""
    r = R()
    g, x, d, z = G('boxes'), X(u), _at(y, .42, .06), 0.
    ws = r.sample(list(words), min(n, len(words)))
    for i in range(n):
        w, h, dp = r.uniform(.46, .64), r.uniform(.28, .42), .42
        a = r.uniform(-.10, .10)
        m = wood(shade(c, r.uniform(-.06, .06)), .85, .9, .4, .08)
        g.box(x + a - w / 2, x + a + w / 2, d, d + dp, z, z + h, m)
        g.box(x + a - w / 2 - .002, x + a + w / 2 + .002, d + dp * .4, d + dp * .6, z, z + h + .002, flat('#d8c090', .4))
        g.box(x + a - .035, x + a + .035, d - .002, d, z + h * .55, z + h, flat('#d8c090', .4))
        if i < len(ws):
            text(ws[i], x + a + r.uniform(-.05, .05), z + h * .36, .10, flat('#2a2024'), 'PermanentMarker-Regular.ttf', y=d - .004, ext=.001, bev=0., width=min(w * .8, len(ws[i]) * .062), rot=r.uniform(-.05, .05), name='sign sharp flat')
        if i == n - 1:
            for sd in (-1, 1):
                e = x + a + sd * w / 2
                g.poly([(e, d, z + h), (e, d + dp, z + h), (e + sd * .16, d + dp, z + h + .06), (e + sd * .16, d, z + h + .06)][::sd], m)
            g.poly([(x + a - w / 2, d, z + h), (x + a + w / 2, d, z + h), (x + a + w / 2, d - .10, z + h - .12), (x + a - w / 2, d - .10, z + h - .12)], m)
        z += h
    g.build()
    return z


# ================================================================================================= seats and tables
def chair(K, u, y=None, style='bentwood', c=None, flip=False, turn=0., z=0., back=False):
    """style: bentwood, kitchen (tube and vinyl), school (plywood and steel), stool, folded (six folding chairs leaning on the wall); flip = mirrored, turn in degrees, back = seen from behind"""
    r = R()
    if style == 'folded':
        g, x, d = G('folded chairs'), X(u), -.10
        for i in range(6):
            a, v, m = i * .10, len(g.v), _m(c or '#8a7a6a', .4, .4, .5)
            for q in (-.21, .21):
                g.rod((q, 0, 0), (q, .0, .94), .014, m, 6)
            g.box(-.20, .20, -.02, .0, .66, .88, m)
            g.box(-.19, .19, -.035, -.012, .24, .56, m)
            g.v[v:] = [(x + p + a * .5, d - i * .055 - .30 + q + t * .24, t) for p, q, t in g.v[v:]]
        g.build()
        return
    g, w = G('chair'), .40
    v = len(g.v)
    if style == 'bentwood':
        m = _m(c or '#7a4428', .4, .35, .4)
        g.lathe([(.20, .44), (.205, .455), (.20, .47), (0, .468)], 0, 0, 0, m, 20)
        g.lathe([(.17, .472), (0, .474)], 0, 0, 0, cloth('#d8a860'), 18)
        for a, b in ((-.15, -.14), (.15, -.14)):
            g.tube([(a * 1.25, b * 1.25, 0), (a, b, .45)], [.014, .018], m, 7)
        for sd in (-1, 1):
            g.tube([(sd * .19, .20, 0), (sd * .165, .15, .45), (sd * .17, .19, .72), (sd * .12, .215, .88), (0, .225, .93)], .016, m, 7)
            g.tube([(sd * .10, .16, .47), (sd * .11, .195, .68), (sd * .05, .21, .80), (0, .215, .82)], .011, m, 6)
        g.tube([(.155 * math.cos(t), .155 * math.sin(t), .22) for t in (i * math.pi / 8 for i in range(17))], .009, m, 5)
    elif style == 'stool':
        m = wood(c or '#8a5a38', .55, .5, .5)
        g.lathe([(.17, .60), (.175, .62), (.17, .645), (0, .64)], 0, 0, 0, m, 18)
        for i in range(4):
            t = .785 + i * 1.571
            g.rod((.20 * math.cos(t), .20 * math.sin(t), 0), (.12 * math.cos(t), .12 * math.sin(t), .61), .017, wood(c or '#8a5a38', .55, .5, .5, along='z'), 6)
        g.tube([(.165 * math.cos(t), .165 * math.sin(t), .25) for t in (.785 + i * 1.571 for i in range(5))], .011, m, 5)
    else:
        m, t = (_m(c or '#c8453a', .35, .25, .3), chrome()) if style == 'kitchen' else (wood(c or '#c08a50', .7, .4, .3), _m('#4a5a5a', .4, .4, .4))
        if style == 'kitchen':
            _pad(g, -.20, .20, -.20, .20, .43, .51, m, .3, 6)
            _pad(g, -.19, .19, .19, .24, .62, .90, m, .3, 6)
        else:
            g.box(-.19, .19, -.19, .18, .44, .455, m)
            g.sheet(lambda p, q: (-.18 + .36 * p, .215 - .025 * math.sin(p * math.pi), .64 + .22 * q), 6, 1, m)
        for a in (-.185, .185):
            g.tube([(a, -.19, 0), (a, -.18, .43), (a, .17, .43), (a, .22, .90)], .013, t, 6)
            g.tube([(a, .20, 0), (a, .10, .43)], .013, t, 6)
    d = D(y, z) if y is not None else -.45
    g.turn(math.radians((180 if back else 0) + (-turn if flip else turn)), 0, 0, v)
    g.shift(X(u), d + .20, z, v)
    g.build()


def bench(K, u, y=None, w=1.8, style='slat', c='#8a5a38', things=True, words=None):
    """style: slat (park bench with back), gym (low, no back), pew (carved sides); things = a hat, a newspaper or a lunch box left on it; words = burnt or carved into the back"""
    r, dp = R(), .48 if style != 'gym' else .32
    g, x, d = G('bench'), X(u), _at(y, dp)
    M, a, b, h = wood(c, .55, .5, .5), x - w / 2, x + w / 2, .45
    if style == 'pew':
        for q in (a, b - .05):
            g.slab([(q, 0), (q + .05, 0), (q + .05, .98), (q, .98)], d, d + dp, M)
            g.lathe([(.06, 0), (.06, .05), (0, .05)], q + .025, d + dp * .5, .98, M, 10)
        g.box(a, b, d + .02, d + dp - .04, h - .04, h, M)
        g.box(a, b, d + dp - .06, d + dp, .10, .92, M)
        n = round(w / .42)
        for i in range(n):
            g.box(a + .07 + i * (w - .1) / n, a + .02 + (i + 1) * (w - .1) / n, d + dp - .075, d + dp - .06, .54, .84, M)
        g.box(a - .01, b + .01, d + dp - .08, d + dp + .01, .90, .95, M)
    else:
        n = 4 if style == 'slat' else 3
        for i in range(n):
            g.box(a, b, d + .02 + i * (dp - .10) / n, d + (i + 1) * (dp - .10) / n, h - .035, h, M)
        for q in ([a + .18, b - .18] if w < 2.4 else [a + .18, x, b - .18]):
            m = iron()
            if style == 'slat':
                g.tube([(q, d + .02, 0), (q, d + .05, .22), (q, d + .02, h - .04), (q, d + dp - .08, h - .04), (q, d + dp - .02, .88)], .020, m, 6)
                g.tube([(q, d + dp - .02, 0), (q, d + dp - .12, .22), (q, d + dp - .10, h - .04)], .020, m, 6)
            else:
                g.box(q - .03, q + .03, d + .02, d + dp - .10, 0, h - .035, wood(c, .55, .5, .5, along='z'))
        if style == 'slat':
            for i in range(3):
                g.box(a, b, d + dp - .06 + i * .014, d + dp - .035 + i * .014, .56 + i * .125, .65 + i * .125, M)
    if things:
        for q in r.sample(['hat', 'paper', 'lunch', 'glove', 'book'], 2):
            e, t = r.uniform(a + .25, b - .35), d + dp * .42
            if q == 'hat':
                g.lathe([(.15, 0), (.155, .008), (.095, .012), (.09, .09), (.07, .105), (0, .095)], e, t, h, flat('#5a4a40', .9), 18)
                g.lathe([(.096, .014), (.094, .035)], e, t, h, flat('#a83a34'), 18)
            elif q == 'paper':
                floor_card(art2d.newspaper(), e, t, .28, .36, h + .012, rot=.5)
                g.box(e - .12, e + .12, t - .13, t + .13, h, h + .009, flat('#d8d0c0'))
            elif q == 'lunch':
                g.box(e - .13, e + .13, t - .06, t + .06, h, h + .15, _m('#c8453a', .35, .4, .3))
                g.tube([(e - .05, t, h + .15), (e - .05, t, h + .19), (e + .05, t, h + .19), (e + .05, t, h + .15)], .007, steel(), 5)
            elif q == 'glove':
                _pad(g, e - .08, e + .08, t - .06, t + .06, h, h + .10, _m('#a8342e', .4, .3, .3), .7, 7)
            else:
                g.box(e - .08, e + .08, t - .11, t + .11, h, h + .03, flat(r.choice(['#3a5a7a', '#c89a3a']), .7))
    g.build()
    if words:
        text(words, x, .70 if style == 'pew' else .72, .09, flat('#3a2018'), 'BebasNeue-Regular.ttf', y=d + dp - (.080 if style == 'pew' else .052), ext=.001, bev=0., width=min(w * .7, len(words) * .06), name='sign sharp flat')


def _setting(g, kind, x, y, z, r, w=.4):
    """what has been left on a table around (x, y)"""
    F = lambda c, q=.4: flat(c, q)
    if kind == 'coffee':
        for sd in (-1, 1):
            a, b = x + sd * w * .55, y + r.uniform(-.08, .08)
            g.lathe([(.065, .004), (.07, .012), (0, .008)], a, b, z, F('#ece4d4', .2), 14)
            g.lathe([(.030, .012), (.038, .07), (.032, .07), (.03, .055), (0, .055)], a, b, z, F('#ece4d4' if sd < 0 else '#c84a3a', .2), 12)
        g.lathe([(.03, 0), (.032, .10), (.018, .12), (0, .125)], x, y + .05, z, F('#e8e0d8', .15), 10)
        g.lathe([(.022, 0), (.024, .08), (.012, .11), (.012, .13), (0, .13)], x + .07, y + .08, z, F('#c8342e', .3), 9)
    elif kind == 'dinner':
        for sd in (-1, 1):
            a = x + sd * w * .5
            g.lathe([(.06, .002), (.12, .014), (.115, .017), (0, .008)], a, y, z, F('#ece6da', .2), 18)
            g.ball(a - .03, y, z + .018, .035, F('#c8783a'), 8, .015)
            g.ball(a + .035, y + .02, z + .018, .03, F('#6a9a4a'), 8, .015)
            g.rod((a - .15, y - .05, z + .004), (a - .15, y + .06, z + .004), .005, chrome(), 4)
            g.rod((a + .15, y - .05, z + .004), (a + .15, y + .06, z + .004), .005, chrome(), 4)
        g.lathe([(.032, 0), (.034, .16), (.013, .22), (.013, .28), (0, .28)], x, y + .06, z, F('#3a7a4a', .1), 10)
        g.lathe([(.03, 0), (.03, .02), (.012, .02), (.012, .09), (0, .09)], x + .02, y - .06, z, F('#e8dcc0'), 9)
        g.ball(x + .02, y - .06, z + .11, .007, emit('#ffd080', 18, 4), 6, .018)
    elif kind == 'cards':                                                         # a hand of poker nobody finished; one ace too many
        for i in range(9):
            a, b = x + r.uniform(-1, 1) * w * .8, y + r.uniform(-.16, .16)
            g.rbox(a, b, z + .001 + i * .0006, .058, .085, .002, r.uniform(-1.2, 1.2), F('#f0ebe0', .5))
            if i % 2:
                g.rbox(a, b, z + .0035 + i * .0006, .018, .022, .001, .7, F('#d8322e' if i % 4 == 1 else '#2a2028'))
        for i in range(4):
            a, b = x + r.uniform(-.14, .14), y + r.uniform(-.10, .10)
            g.lathe([(.020, 0), (.020, r.uniform(.02, .07)), (0, .03)], a, b, z, F(r.choice(['#c8342e', '#2f5a8a', '#e8e0d0', '#3a7a4a'])), 10)
        for sd in (-1, 1):
            g.lathe([(.032, 0), (.036, .09), (.031, .09), (.029, .05), (0, .05)], x + sd * w * .7, y + .14, z, F('#c89a50', .08), 10)
    elif kind == 'chess':
        g.box(x - .20, x + .20, y - .19, y + .19, z, z + .02, F('#6a3a26'))
        for i in range(8):
            for j in range(8):
                if (i + j) % 2 == 0:
                    g.quadz(x - .184 + i * .046, x - .138 + i * .046, y - .184 + j * .046, y - .138 + j * .046, z + .0215, F('#e8d8b0'))
        for i in range(17):
            a, b, k = r.randrange(8), r.choice([0, 1, 2, 5, 6, 7]), r.uniform(.045, .085)
            g.lathe([(.015, 0), (.008, k * .5), (.012, k * .8), (0, k)], x - .161 + a * .046, y - .161 + b * .046, z + .02, F('#2a2028' if b > 3 else '#f0e6d0'), 7)
    elif kind == 'paper':
        floor_card(art2d.newspaper(), x - .10, y, .34, .44, z + .006, rot=.25)
        g.lathe([(.034, 0), (.040, .08), (.034, .08), (0, .06)], x + w * .6, y + .05, z, F('#e8e0d0', .25), 12)
        g.lathe([(.055, 0), (.06, .02), (.045, .018), (0, .01)], x + w * .5, y - .12, z, F('#8a4a3a', .3), 12)
        g.rod((x + w * .5 - .05, y - .12, z + .025), (x + w * .5 + .01, y - .12, z + .025), .006, F('#f0ead8'), 5)
    elif kind == 'flowers':
        g.lathe([(.04, 0), (.05, .08), (.03, .15), (.036, .17), (0, .17)], x, y, z, F('#4a8ab0', .15), 12)
        for i in range(8):
            t, q = i * .8, r.uniform(.03, .11)
            e = (x + q * math.cos(t), y + q * math.sin(t), z + r.uniform(.24, .34))
            g.rod((x, y, z + .15), e, .004, F('#5a8a3a'), 3)
            g.ball(*e, .026, F(r.choice(['#e85a6a', '#f0c040', '#f0e8f0', '#e88a3a'])), 7)


def table(K, u, y=None, w=.95, style='wood', c=None, set_='coffee', chairs='both', seat='bentwood', cc=None, cloth_=None, z=.74):
    """table with what was left on it. style: wood, round (one iron foot), diner (steel edge), trestle; set_: coffee, dinner, cards, chess, paper, flowers, None;
    chairs: both, left, right, none; seat = style of chair; cloth_ = colour of a tablecloth"""
    r, dp = R(), .62
    g, x, d = G('table'), X(u), _at(y, dp, .35)
    M = wood(c or '#8a5432', .55, .4, .5) if style in ('wood', 'trestle', 'round') else _m(c or '#d8d0bc', .25, .15, .25)
    a, b, m = x - w / 2, x + w / 2, d + dp / 2
    if style == 'round':
        g.lathe([(w / 2, 0), (w / 2 + .01, .015), (w / 2, .032), (0, .032)], x, m, z - .032, M, 28)
        g.lathe([(.05, z - .04), (.028, z - .12), (.024, .28), (.045, .20), (.03, .10)], x, m, 0, iron(), 12)
        for i in range(3):
            t = -1.57 + i * 2.094
            g.tube([(x, m, .14), (x + .18 * math.cos(t), m + .18 * math.sin(t), .10), (x + .27 * math.cos(t), m + .27 * math.sin(t), .015)], .02, iron(), 6)
    else:
        g.box(a, b, d, d + dp, z - .04, z, M)
        if style == 'diner':
            g.box(a - .006, b + .006, d - .008, d + dp, z - .035, z - .008, chrome())
            g.lathe([(.05, z - .04), (.035, z - .12), (.035, .10), (.24, .03), (.25, 0)], x, m, 0, chrome(), 18)
        elif style == 'trestle':
            for q in (a + .16, b - .16):
                for sd in (-1, 1):
                    g.rod((q, m + sd * .26, 0), (q, m + sd * .05, z - .04), .024, wood(c or '#8a5432', .55, .5, .5, along='z'), 6)
            g.box(a + .16, b - .16, m - .02, m + .02, .30, .36, M)
        else:
            g.box(a + .05, b - .05, d + .04, d + .06, z - .13, z - .04, M)
            for q in (a + .07, b - .07):
                for e in (d + .06, d + dp - .06):
                    g.lathe([(.022, 0), (.032, .06), (.026, .30), (.034, .52), (.030, z - .04)], q, e, 0, M, 9)
    if cloth_:
        k = cloth(cloth_, '#f0e8d8', .085)
        g.box(a - .012, b + .012, d - .012, d + dp + .01, z, z + .006, k)
        n = max(6, int(w / .10))
        g.sheet(lambda p, v: (a - .012 + (w + .024) * p, d - .014 - .018 * math.sin(p * n * 3.1) * (1 - v), z + .006 - .22 * (1 - v)), n * 3, 2, k)
    if set_:
        _setting(g, set_, x, m, z + (.007 if cloth_ else .001), r, min(w * .52, .5))
    g.build()
    s = (w * 28 / 2 + 7)
    yy = SY(0, m - .20)
    if chairs in ('both', 'left'):
        chair(K, u - s, yy, seat, cc, turn=-62 + r.uniform(-12, 12))
    if chairs in ('both', 'right'):
        chair(K, u + s, yy, seat, cc, turn=62 + r.uniform(-12, 12))


def sofa(K, u, y=None, w=2.0, c='#8a3438', style='plush', things=True):
    """sofa, front feet at line y (None = against the wall). style: plush (round arms, fringe), leather (deep buttons), modern (low, on steel legs); a cushion with the wrong pattern, a mended corner and a cat"""
    r, dp = R(), .85
    g, x, d = G('sofa'), X(u), _at(y, dp)
    M = cloth(c) if style != 'leather' else _m(c, .42, .45, .3, under=shade(c, .25))
    k, a, b = _m(shade(c, -.12), .8, .1, .3), x - w / 2, x + w / 2
    arm = .24 if style != 'modern' else .12
    zs, zb = .44, .88 if style != 'modern' else .76
    _pad(g, a + arm * .6, b - arm * .6, d + .46, d + dp, .22, zb, M, .30, 10)
    if style == 'modern':
        for q in (a + .14, b - .14):
            for e in (d + .10, d + dp - .10):
                g.rod((q, e, 0), (q, e, .2), .016, chrome(), 6)
        g.box(a, b, d + .04, d + dp, .18, .25, k)
    else:
        g.box(a + .04, b - .04, d + .03, d + dp, .06, .26, M)
        for q in (a + .10, b - .10):
            g.lathe([(.035, 0), (.045, .05), (.03, .07)], q, d + .08, 0, wood('#4a2a1c'), 9)
    n = 3 if w > 1.7 else 2 if w > 1.1 else 1
    s = (w - 2 * arm) / n
    for i in range(n):                                                            # seat and back cushions
        _pad(g, a + arm + i * s, a + arm + (i + 1) * s, d + .0, d + .60, .24, zs + .03, M, .32, 9)
        q = a + arm + (i + .5) * s
        if style == 'leather':
            for j in range(3):
                for e in (-.28, .0, .28):
                    g.lathe([(.016, .0), (.010, -.014), (0, -.016)], q + e * s * 1.15 + (.07 if j % 2 else 0), d + .47, zs + .13 + j * .12, flat(shade(c, -.4)), 7, 'y')
        else:
            _pad(g, a + arm + i * s + .01, a + arm + (i + 1) * s - .01, d + .40, d + .56, zs + .02, zb - .02, M, .36, 8)
    for q in (a, b - arm):                                                        # rolled arms
        if style == 'modern':
            _pad(g, q, q + arm, d + .02, d + dp - .04, .24, .62, M, .28, 7)
        else:
            g.box(q + .02, q + arm - .02, d + .04, d + dp - .06, .08, .56, M)
            g.lathe([(0, 0), (.10, .005), (.135, .03), (.135, dp - .10)], q + arm / 2, d + .02, .56, M, 16, 'y')
            g.lathe([(.05, -.004), (0, -.008)], q + arm / 2, d + .02, .56, k, 10, 'y')
    if style == 'plush':
        for i in range(int(w / .05)):
            g.rod((a + .05 + i * .05, d + .02, .10), (a + .05 + i * .05, d + .015, .015), .010, flat(shade(c, .12), .9), 3)
    if things:
        q = a + arm + .16
        v = len(g.v)
        _pad(g, -.19, .19, -.07, .07, -.18, .18, cloth('#e0b050' if c != '#e0b050' else '#4a7a9a', '#c8483a', .06), .45, 7)
        ca, sa = math.cos(.35), math.sin(.35)
        g.v[v:] = [(q + .06 + p * ca - t * sa, d + .40 + e, zs + .20 + p * sa + t * ca) for p, e, t in g.v[v:]]
        q = b - arm - s * .45                                                     # the mended place
        g.box(q - .07, q + .07, d - .012, d + .01, .29, .40, cloth(shade(c, .35)))
        for i in range(5):
            g.rod((q - .06 + i * .03, d - .016, .285), (q - .06 + i * .03, d - .016, .30), .004, flat('#e8dcc0'), 3)
        if style != 'modern':
            _catnap(g, b - arm - s * .5, d + .28, zs + .02, r.choice(['#3a3038', '#c87a3a', '#8a8484']))
        else:                                                                     # a blanket over the arm
            m = cloth('#4a8a9a', '#e8e0d0', .10)
            g.sheet(lambda p, t: (b - arm - .02 + (arm + .04) * (t if t < .5 else .5 + (t - .5) * .5), d + .12 + .44 * p + .01 * math.sin(t * 7), .63 + .03 * math.sin(t * math.pi) if t < .6 else .63 - (t - .6) * .9), 6, 10, m)
    g.build()


def armchair(K, u, y=None, c='#4a6a5a', style='wing', flip=False, things=True):
    """style: wing (reading chair with ears and a foot stool), club (round), rocking (it rocks a little if somebody passes K.sprite around it: build it inside grab)"""
    r = R()
    g, x, d = G('armchair'), X(u), _at(y, .80)
    M, W, w, f = cloth(c), wood('#5a3422'), .80, -1 if flip else 1
    if style == 'rocking':
        for q in (-.25, .25):
            g.tube([(x + q, d + .36 + .44 * math.sin(t), .60 - .56 * math.cos(t)) for t in (-.95 + i * .19 for i in range(11))], .018, W, 6)
            for e, t in ((.14, .42), (.55, .42)):
                g.rod((x + q, d + e, .07), (x + q, d + e, t), .017, W, 6)
            g.box(x + q - .03, x + q + .03, d + .08, d + .60, .66, .69, W)
            g.rod((x + q, d + .14, .42), (x + q, d + .14, .66), .015, W, 6)
        g.box(x - .26, x + .26, d + .08, d + .60, .40, .44, W)
        for i in range(6):
            q = -.21 + i * .084
            g.rod((x + q, d + .58, .44), (x + q * 1.06, d + .74, 1.14), .012, W, 5)
        g.box(x - .28, x + .28, d + .72, d + .76, 1.10, 1.22, W)
        _pad(g, x - .22, x + .22, d + .10, d + .55, .43, .52, cloth('#c8543a', '#e8d8b0', .07), .35, 7)
        g.build()
        return
    zb = 1.12 if style == 'wing' else .84
    _pad(g, x - w / 2 + .08, x + w / 2 - .08, d + .50, d + .74, .20, zb, M, .32, 9)
    _pad(g, x - w / 2 + .14, x + w / 2 - .14, d + .02, d + .56, .24, .47, M, .32, 9)
    g.box(x - w / 2 + .05, x + w / 2 - .05, d + .04, d + .72, .12, .27, M)
    for sd in (-1, 1):
        q = x + sd * (w / 2 - .08)
        g.box(q - .06, q + .06, d + .06, d + .66, .12, .56, M)
        g.lathe([(0, 0), (.07, .004), (.092, .02), (.092, .60)], q, d + .04, .57, M, 14, 'y')
        if style == 'wing':
            _pad(g, q - .055, q + .055, d + .34, d + .68, .56, zb - .02, M, .40, 7)
        g.lathe([(.022, 0), (.03, .08), (.036, .12)], q, d + .09, 0, W, 8)
    if things:
        if style == 'wing':
            _pad(g, x + f * .10 - .24, x + f * .10 + .24, d - .50, d - .16, .22, .36, M, .3, 7)
            for a in (-.18, .18):
                g.lathe([(.018, 0), (.026, .22)], x + f * .10 + a, d - .34, 0, W, 7)
        v = len(g.v)                                                              # an open book on the arm
        q = x + f * (w / 2 - .08)
        for sd in (-1, 1):
            g.poly([(q, d + .18, .672), (q + sd * .11, d + .18, .655), (q + sd * .11, d + .38, .655), (q, d + .38, .672)][::sd], flat('#f0e8d4', .8))
        g.poly([(x - .16, d + .02, .478), (x + .02, d + .02, .478), (x + .06, d + .50, .478), (x - .20, d + .50, .478)], cloth('#c8a058', '#8a3a34', .04))
    g.build()


# ================================================================================================= on the wall
def _coat(g, x, y, z, c, kind='coat', r=None):
    """coat, jacket, oilskin, apron or scarf on a hook at (x, y, z)"""
    m = cloth(c) if kind != 'oilskin' else _m(c, .25, .1, .3)
    ln, w = dict(coat=(1.05, .25), jacket=(.62, .24), oilskin=(1.10, .27), apron=(.80, .19), scarf=(.85, .06))[kind]
    q = (r or random).uniform(0, 6)
    if kind == 'scarf':
        k = cloth(c, '#f0e4c8', .05)
        for sd in (-1, 1):
            g.sheet(lambda u, v: (x + sd * .045 + (u - .5) * .085 + .012 * math.sin(v * 6 + q), y - .05 - .02 * sd, z - (ln if sd < 0 else ln * .72) * (1 - v)), 3, 9, k)
        return
    body = lambda u, v: (x + (u - .5) * 2 * w * (.42 + .58 * min(1, (1 - v) * 3.2) ** .5 + .16 * (1 - v)), y - .07 - .055 * math.sin(u * math.pi) - .022 * math.sin(u * 17 + q) * (1.1 - v), z - .02 - ln * (1 - v))
    g.sheet(body, 18, 9, m)
    if kind != 'apron':
        for sd in (-1, 1):                                                        # sleeves hang in front
            s = .62 if kind != 'jacket' else .56
            g.tube([(x + sd * w * .62, y - .09, z - .12), (x + sd * w * 1.05, y - .13, z - .34), (x + sd * w * 1.0, y - .13, z - .12 - s)], [.052, .062, .052], m, 9)
            g.poly([(x + sd * .012, y - .135, z - .02), (x + sd * .10, y - .11, z - .05), (x + sd * .035, y - .142, z - .24)][::sd], _m(shade(c, -.10), .8))
        for i in range(3):
            g.ball(x + .02, y - .142, z - .32 - i * .15, .012, flat('#e8d8b0' if kind != 'oilskin' else '#3a3a40'), 6)
        if kind == 'oilskin':
            g.lathe([(.17, -.06), (.13, -.02), (.09, .01), (.075, .09), (0, .11)], x, y - .10, z + .03, m, 14)
    else:
        g.tube([(x - w * .42, y - .07, z - .03), (x, y - .03, z + .02), (x + w * .42, y - .07, z - .03)], .007, m, 4)
        g.box(x - .10, x + .10, y - .14, y - .125, z - .52, z - .38, _m(shade(c, -.08), .8))


def coats(K, u, y=138, w=1.5, things=('coat', 'scarf', 'hat', 'oilskin', 'jacket', 'apron', 'brolly', 'bag'), n=None, label=None, d=0., free=1):
    """board with pegs at line y and what people have hung there: coat, jacket, oilskin, apron, scarf, hat, brolly, bag, helmet; free = pegs left empty; label = name over one of them"""
    r, g, x, z = R(), G('coats'), X(u), Z(y, d)
    M = wood('#7a4a30', .55, .45, .5)
    g.box(x - w / 2, x + w / 2, d - .025, d, z - .06, z + .06, M)
    g.box(x - w / 2 - .02, x + w / 2 + .02, d - .05, d, z + .06, z + .08, M)
    n = n or max(3, round(w / .30))
    have = list(things)
    r.shuffle(have)
    empty = set(r.sample(range(n), min(free, n)))
    for i in range(n):
        a = x - w / 2 + (i + .5) * w / n
        g.tube([(a, d - .02, z - .02), (a, d - .08, z - .03), (a, d - .10, z + .02)], .008, brass(), 5)
        if i in empty:
            continue
        q = have[i % len(have)]
        c = r.choice(['#4a5a7a', '#8a3a3a', '#5a6a4a', '#7a5a3a', '#3a3a48', '#c8944a'])
        zz = z - .03
        if q in ('coat', 'jacket', 'apron', 'scarf', 'oilskin'):
            _coat(g, a, d - .02, zz, dict(oilskin='#f0c030', apron='#e8dcc8', scarf=r.choice(['#c8403a', '#3a7a9a', '#e0a83a'])).get(q, c), q, r)
        elif q == 'hat':
            g.lathe([(.145, 0), (.15, -.008), (.092, -.012), (.085, -.09), (.06, -.105), (0, -.095)], a, d - .075, zz, flat(c, .9), 18, 'y')
            g.lathe([(.094, -.014), (.092, -.034)], a, d - .075, zz, flat('#e0b050'), 18, 'y')
        elif q == 'helmet':
            g.lathe([(.13, 0), (.135, -.01), (.11, -.02), (.10, -.07), (.06, -.12), (0, -.135)], a, d - .06, zz - .02, _m(r.choice(['#e8b83a', '#e8e0d0', '#c8483a']), .35, .35, .4), 18, 'y')
        elif q == 'brolly':
            g.tube([(a, d - .10, zz + .02), (a + .04, d - .10, zz + .05), (a + .07, d - .10, zz), (a + .07, d - .10, zz - .10)], .010, wood('#8a5a34'), 6)
            g.lathe([(.012, 0), (.038, -.12), (.030, -.55), (.006, -.62), (.005, -.70)], a + .07, d - .10, zz - .10, cloth(c), 9)
        else:
            g.tube([(a - .10, d - .08, zz - .42), (a, d - .06, zz), (a + .10, d - .08, zz - .42)], .010, flat('#5a3a28'), 5)
            _pad(g, a - .17, a + .17, d - .17, d - .03, zz - .70, zz - .40, _m('#8a5a38', .6, .3, .3), .32, 7)
    g.build()
    if label:
        ln = min(w, len(label) * .078 + .14)
        b = G('label')
        b.box(x - ln / 2, x + ln / 2, d - .03, d, z + .12, z + .30, M)
        b.build()
        text(label, x, z + .21, .115, flat('#f0dca8', .5), 'BebasNeue-Regular.ttf', y=d - .034, ext=.002, bev=0., width=ln - .10, name='sign sharp')


def umbrellas(K, u, y=None, frog=True):
    """umbrella stand; one of them belongs to a child and has eyes"""
    r, g, x = R(), G('umbrellas'), X(u)
    d = D(y) + .15 if y is not None else -.24
    g.lathe([(.12, 0), (.13, .02), (.14, .52), (.13, .52), (.115, .05), (0, .05)], x, d, 0, _m('#3a6a6a', .3, .3, .4), 18)
    for z in (.12, .42):
        g.lathe([(.137, 0), (.142, .015), (.137, .03)], x, d, z, brass(), 18)
    cols = ['#2a2a38', '#a8343a', '#c8a03a', '#4a5a8a']
    for i in range(4):
        t = .5 + i * 1.7
        a, b, h = x + .07 * math.cos(t), d + .06 * math.sin(t), r.uniform(.74, .92)
        e = (a + .10 * math.cos(t), b + .05 * math.sin(t), h)
        g.tube([(a, b, .06), (a + .05 * math.cos(t), b, h * .55), (a + .08 * math.cos(t), b, h - .16)], [.012, .036, .016], cloth(cols[i]), 8)
        g.tube([(a + .08 * math.cos(t), b, h - .16), e, (e[0] + .03, e[1], e[2] + .05), (e[0] + .07, e[1], e[2] + .04), (e[0] + .08, e[1], e[2])], .010, wood('#9a6a3a'), 6)
    if frog:
        k = _m('#7ac84a', .4, .1, .1)
        g.tube([(x - .02, d - .06, .06), (x - .02, d - .10, .50), (x - .02, d - .11, .64)], [.012, .05, .03], k, 9)
        for sd in (-1, 1):
            g.ball(x - .02 + sd * .035, d - .13, .69, .034, k, 9)
            g.ball(x - .02 + sd * .035, d - .162, .695, .014, flat('#1a1418', .2), 6)
        g.tube([(x - .06, d - .15, .645), (x - .02, d - .165, .63), (x + .02, d - .15, .645)], .005, flat('#2a4a1c'), 4)
    g.build()


# ================================================================================================= things on the wall
def _frame(g, x, z, w, h, m, d=0., t=.035, rot=0., deep=.035):
    """picture frame around (x, z), inner size w x h metres"""
    v = len(g.v)
    for a, b, c, e in ((-w / 2 - t, -w / 2, -h / 2 - t, h / 2 + t), (w / 2, w / 2 + t, -h / 2 - t, h / 2 + t), (-w / 2, w / 2, h / 2, h / 2 + t), (-w / 2, w / 2, -h / 2 - t, -h / 2)):
        g.box(a, b, d - deep, d - .002, c, e, m)
    ca, sa = math.cos(rot), math.sin(rot)
    g.v[v:] = [(x + p * ca - q * sa, y, z + p * sa + q * ca) for p, y, q in g.v[v:]]


def frames(K, u0, u1, y0, y1, kinds=PHOTOS, size=(.34, .56), gap=.07, missing=True, crooked=True, tones=('sepia', 'grey', 'colour'), d=0., lamp=False):
    """framed photographs hung close together between x u0..u1 and lines y0..y1 (kinds = names of PHOTOS). One hangs crooked, and one is gone: a pale patch and its nail; lamp = brass picture light"""
    r, g, a, b = R(), G('frames'), X(u0), X(u1)
    zt, zb = Z(y0, d), Z(y1, d)
    have = list(kinds)
    r.shuffle(have)
    x, i, spots = a, 0, []
    while x < b - .2:                                                             # columns of one, two or three pictures
        w = r.uniform(*size)
        w = min(w, b - x)
        z = zt - r.uniform(0, .10)
        while z > zb + .18:
            h = w * r.choice([.73, .73, 1.25])
            h = min(h, z - zb)
            if h < .16:
                break
            spots.append((x + w / 2, z - h / 2, w, h))
            z -= h + gap + .06
        x += w + gap + .06
    gone = r.randrange(len(spots)) if missing and len(spots) > 3 else -1
    tilt = r.choice([k for k in range(len(spots)) if k != gone] or [0]) if crooked and spots else -1
    for i, (x, z, w, h) in enumerate(spots):
        if i == gone:
            q = G('patch noink flat')
            q.quad(x - w / 2 - .03, x + w / 2 + .03, z - h / 2 - .03, z + h / 2 + .03, d - .004, _pale())
            q.build()
            g.rod((x, d, z + h / 2 - .05), (x, d - .03, z + h / 2 - .04), .006, steel(), 5)
            continue
        m = r.choice([brass(), wood('#5a3420', .5, .4, .3), _m('#2a2228', .4, .3, .2), wood('#9a6a3a', .5, .4, .3), _m('#e0d4bc', .5, .4, .3)])
        rot = r.choice([-1, 1]) * r.uniform(.07, .12) if i == tilt else r.uniform(-.012, .012)
        _frame(g, x, z, w - .06, h - .06, m, d, .030, rot)
        k = have[i % len(have)]
        W, H = (150, 110) if w >= h else (110, 150)
        card(_photo(k, tones[i % len(tones)], W, H), x, z, w - .055, h - .055, y=d - .012, rough=.35, glow=.10, rot=rot, name='photo sharp')
    if lamp:
        x = (a + b) / 2
        g.tube([(x, d, zt + .10), (x, d - .10, zt + .20), (x, d - .20, zt + .18)], .009, brass(), 5)
        g.lathe([(.028, -.20), (.028, .20)], x, d - .20, zt + .17, brass(), 10, 'x')
        geo.light('AREA', (x, d - .20, zt + .13), 16, '#ffd8a0', .5, (rad(28), 0, 0), .06)
    g.build()


@cached
def _pale():
    s = Sh('pale')
    return s.pbr(lin('#f0e6d0'), .9, alpha=.30, spec=.1)


def picture(K, u, y, w=.8, path=None, kind='map', frame='#5a3420', rot=0., d=0., lamp=True):
    """one large framed picture, its middle at line y: kind map (harbour of Bellwether) or a name of PHOTOS, or path = any picture; lamp = brass picture light"""
    path = path or (_chart() if kind == 'map' else _photo(kind, 'colour', 300, 220))
    im = Image.open(path)
    h, g, x, z = w * im.height / im.width, G('picture'), X(u), Z(y, d)
    M = wood(frame, .5, .4, .4) if isinstance(frame, str) else frame
    _frame(g, x, z, w, h, M, d, .06, rot, .05)
    _frame(g, x, z, w - .03, h - .03, brass(), d, .015, rot, .03)
    if lamp:
        zz = z + h / 2 + .12
        g.tube([(x, d, zz), (x, d - .14, zz + .12), (x, d - .24, zz + .09)], .010, brass(), 5)
        g.lathe([(.032, -.16), (.032, .16)], x, d - .24, zz + .08, brass(), 12, 'x')
        geo.light('AREA', (x, d - .24, zz + .04), 18, '#ffd8a0', .5, (rad(30), 0, 0), .06)
    g.build()
    card(path, x, z, w + .01, h + .01, y=d - .012, rough=.4, glow=.12, rot=rot, name='picture sharp')


def noticeboard(K, u, y, w=1.5, h=.95, title=None, n=None, posters=('lostcat', 'dance', 'union', 'rooms', 'karate', 'fair'), frame='#8a5a34', d=0.):
    """cork board with pinned notes that can nearly be read, two posters, a ribbon and one sheet that hangs by a single pin; middle at line y; title = lettering above"""
    r, g, x, z = R(), G('noticeboard'), X(u), Z(y, d)
    g.box(x - w / 2, x + w / 2, d - .02, d, z - h / 2, z + h / 2, _m('#b8844c', .95, .3, .3, bump=.3))
    _frame(g, x, z, w, h, wood(frame, .5, .5, .5), d, .05, 0, .045)
    pins = ['#d8342e', '#3a7ad8', '#e8c030', '#3aa85a', '#f0f0f0']
    todo = [('p', q) for q in r.sample(list(posters), min(2 if w > 1. else 1, len(posters)))] + [('n', i) for i in r.sample(range(len(NOTES)), n or min(len(NOTES), max(3, int(w * h * 7))))]
    r.shuffle(todo)
    a, row, k = x - w / 2 + .05, 0, 0
    top = z + h / 2 - .04
    hh = (h - .06) / max(1, round(h / .36))
    while todo and row < max(1, round(h / .36)):
        q, i = todo.pop()
        ww = min(r.uniform(.22, .30), hh * .82) if q == 'n' else min(.28, hh * .78)
        ph = ww * (1.25 if q == 'n' else 1.4)
        if a + ww > x + w / 2 - .03:
            row += 1
            a = x - w / 2 + .05 + r.uniform(0, .08)
            if row >= max(1, round(h / .36)):
                break
        rot = r.uniform(-.09, .09) if k != 2 else .42
        cz = top - row * hh - ph / 2 - r.uniform(0, max(.001, hh - ph)) if ph < hh else top - row * hh - hh / 2
        card(art2d.poster(i) if q == 'p' else _note(i), a + ww / 2, cz, ww, ph, y=d - .024 - .0015 * (k % 4), glow=.10, rot=rot, name='note sharp flat')
        px, pz = (a + ww / 2 + math.sin(rot) * -ph * .44, cz + math.cos(rot) * ph * .44) if k != 2 else (a + ww * .28, cz + ph * .44)
        g.ball(px, d - .036, pz, .013, flat(r.choice(pins), .2), 7)
        a += ww + r.uniform(.015, .06)
        k += 1
    e = x + w / 2 - .12                                                           # second prize for something
    m = _m('#3a6ad0', .4, .1, .1)
    g.lathe([(.05, 0), (.05, -.008), (.028, -.012), (0, -.012)], e, d - .03, z - h * .22, m, 12, 'y')
    for sd in (-1, 1):
        g.slab([(e + sd * .02 - .016, z - h * .22 - .17), (e + sd * .02 + .016, z - h * .22 - .17), (e + sd * .008 + .014, z - h * .22), (e + sd * .008 - .014, z - h * .22)], d - .034, d - .030, m)
    g.build()
    if title:
        b = G('board title')
        ln = min(w, len(title) * .105 + .15)
        b.box(x - ln / 2, x + ln / 2, d - .03, d, z + h / 2 + .06, z + h / 2 + .26, _m('#2f5a4a', .4, .3, .3))
        b.build()
        text(title, x, z + h / 2 + .16, .13, flat('#f0e4c0', .5), 'BebasNeue-Regular.ttf', y=d - .036, ext=.002, bev=0., width=ln - .10, name='sign sharp')


def clock(K, u, y, r=.24, time=(10, 9), style='school', label=None, c=None, d=0., name=None):
    """wall clock. style: school (wooden rim), station (black iron, two-sided look), sunburst (brass rays), pendulum (long case, it swings with a name), cuckoo; label = small plate below ('RAILWAY TIME')"""
    g, x, z = G('clock'), X(u), Z(y, d)
    face, ink, R0 = flat('#f4eedc', .4), flat('#241c26', .5), r
    M = _m(c, .4, .3, .3) if c else dict(school=wood('#7a4428', .5, .35, .3), station=iron(), sunburst=brass(), pendulum=wood('#6a3824', .5, .35, .3), cuckoo=wood('#6a4026', .55, .4, .4))[style]
    if style == 'sunburst':
        for i in range(24):
            a, e = i * math.pi / 12, R0 * (1.95 if i % 2 == 0 else 1.55)
            v = len(g.v)
            g.slab([(-.016, R0 * .9), (.016, R0 * .9), (.004, e), (-.004, e)], d - .025, d - .012, M)
            g.v[v:] = [(x + p * math.cos(a) + q * math.sin(a), y_, z - p * math.sin(a) + q * math.cos(a)) for p, y_, q in g.v[v:]]
    elif style in ('pendulum', 'cuckoo'):
        if style == 'pendulum':
            g.box(x - R0 * 1.15, x + R0 * 1.15, d - .13, d, z - R0 * 3.4, z + R0 * 1.2, M)
            g.box(x - R0 * .82, x + R0 * .82, d - .135, d - .13, z - R0 * 3.1, z - R0 * 1.25, flat('#2a1820', .3))
            g.prism([(d - .16, z + R0 * 1.2), (d, z + R0 * 1.2), (d, z + R0 * 1.42), (d - .16, z + R0 * 1.42)], x - R0 * 1.35, x + R0 * 1.35, M)
            g.slab([(x - R0 * 1.2, z + R0 * 1.42), (x + R0 * 1.2, z + R0 * 1.42), (x, z + R0 * 1.95)], d - .14, d - .02, M)
            g.box(x - R0 * 1.25, x + R0 * 1.25, d - .15, d, z - R0 * 3.55, z - R0 * 3.38, M)
        else:
            g.box(x - R0 * 1.0, x + R0 * 1.0, d - .16, d, z - R0 * 1.2, z + R0 * 1.0, M)
            for sd in (-1, 1):
                pr = [(x, z + R0 * 1.75), (x + sd * R0 * 1.45, z + R0 * .75), (x + sd * R0 * 1.45, z + R0 * .95), (x, z + R0 * 1.98)]
                g.slab(pr if sd < 0 else pr[::-1], d - .22, d, M)
                g.lathe([(.012, 0), (.026, -.03), (.030, -.12), (.012, -.15), (0, -.155)], x + sd * R0 * .45, d - .10, z - R0 * (2.6 if sd > 0 else 3.5), flat('#5a3a24', .6), 8)
                g.rod((x + sd * R0 * .45, d - .10, z - R0 * 1.2), (x + sd * R0 * .45, d - .10, z - R0 * (2.6 if sd > 0 else 3.5)), .004, brass(), 3)
            g.slab([(x - R0, z + R0 * 1.0), (x + R0, z + R0 * 1.0), (x, z + R0 * 1.75)], d - .15, d - .02, M)
            g.box(x - .045, x + .045, d - .165, d - .15, z + R0 * 1.08, z + R0 * 1.45, flat('#2a1820'))
            g.ball(x + .005, d - .20, z + R0 * 1.24, .030, flat('#e8c040', .5), 8)          # the bird is out: it is always out
            g.poly([(x - .012, d - .225, z + R0 * 1.24), (x + .012, d - .225, z + R0 * 1.24), (x, d - .26, z + R0 * 1.22)], flat('#d8542a'))
        d -= .13 if style == 'pendulum' else .16
        R0 *= .86 if style == 'pendulum' else .74
    g.lathe([(R0, 0), (R0 * 1.16, -.02), (R0 * 1.16, -.05), (R0 * 1.0, -.065), (R0 * .98, -.03)], x, d, z, M, 34, 'y')
    g.lathe([(R0 * .99, -.03), (0, -.0301)], x, d, z, face, 30, 'y')
    for i in range(12):
        a, big = i * math.pi / 6, i % 3 == 0
        v = len(g.v)
        g.box(-R0 * (.035 if big else .02), R0 * (.035 if big else .02), -.036, -.031, R0 * (.70 if big else .78), R0 * .90, ink)
        g.v[v:] = [(x + p * math.cos(a) + q * math.sin(a), d + y_, z - p * math.sin(a) + q * math.cos(a)) for p, y_, q in g.v[v:]]
    hh, mm = time
    for a, ln, w in ((math.pi / 6 * (hh % 12 + mm / 60), .52, .050), (math.pi / 30 * mm, .80, .034)):
        v = len(g.v)
        g.slab([(-R0 * w, -R0 * .14), (R0 * w, -R0 * .14), (R0 * w * .5, R0 * ln), (-R0 * w * .5, R0 * ln)], -.046, -.040, ink)
        g.v[v:] = [(x + p * math.cos(a) + q * math.sin(a), d + y_, z - p * math.sin(a) + q * math.cos(a)) for p, y_, q in g.v[v:]]
    g.lathe([(R0 * .06, -.05), (0, -.052)], x, d, z, brass(), 10, 'y')
    if label:
        ln = len(label) * .062 + .10
        zz = z - R0 * 1.16 - .13
        g.box(x - ln / 2, x + ln / 2, d - .02, d, zz - .065, zz + .065, _m('#e8dcc0', .4, .2, .3))
        text(label, x, zz, .085, flat('#3a2430', .5), 'BebasNeue-Regular.ttf', y=d - .024, ext=.001, bev=0., width=ln - .07, name='sign sharp flat')
    g.build()
    if style == 'pendulum':
        with grab() as o:
            b = G('pendulum')
            zz = z - R0 * 1.2
            b.rod((x, d - .02, zz), (x, d - .02, zz - r * 1.55), .008, brass(), 5)
            b.lathe([(r * .30, 0), (r * .28, -.018), (0, -.025)], x, d - .02, zz - r * 1.62, brass(), 18, 'y')
            b.build()
        if name:
            K.sprite(name, 'sway', u, round(SY(zz, d), 1), o, amp=7, speed=3.1)


def tallclock(K, u, y=None, c='#6a3624', time=(4, 25), name=None):
    """grandfather clock on the floor with moon dial and pendulum behind glass (it swings with a name). Somebody keeps a bottle in it"""
    g, x, w, dp = G('tall clock'), X(u), .46, .28
    d = _at(y, dp)
    M, B, H = _m(c, .4, .35, .5), brass(), 2.25
    g.box(x - w * .56, x + w * .56, d - .02, d + dp, 0, .14, M)
    g.box(x - w * .5, x + w * .5, d, d + dp, .14, .52, M)
    g.box(x - w * .38, x + w * .38, d - .012, d, .20, .46, M)
    g.box(x - w * .54, x + w * .54, d - .015, d + dp, .52, .57, M)
    for sd in (-1, 1):
        g.box(x + sd * w * .345 - w * .055, x + sd * w * .345 + w * .055, d + .02, d + dp, .57, 1.55, M)
        g.lathe([(.022, 1.62), (.018, 1.70), (.018, 2.02), (.022, 2.08)], x + sd * w * .47, d + .01, 0, B, 9)
    g.box(x - w * .3, x + w * .3, d + dp - .03, d + dp, .57, 1.55, flat('#3a2024', .7))
    g.box(x - w * .4, x + w * .4, d + .02, d + dp, .57, .64, M)
    g.box(x - w * .4, x + w * .4, d + .02, d + dp, 1.49, 1.58, M)
    g.lathe([(.032, .64), (.034, .78), (.012, .85), (.012, .92), (0, .92)], x + .08, d + dp - .09, 0, flat('#3a7a4a', .1), 9)
    for sd, z in ((-1, 1.02), (1, 1.18)):                                         # weights
        g.rod((x + sd * .07, d + .13, 1.5), (x + sd * .07, d + .13, z), .003, B, 3)
        g.lathe([(.022, 0), (.024, -.02), (.022, -.16), (0, -.16)], x + sd * .07, d + .13, z, B, 10)
    g.box(x - w * .56, x + w * .56, d - .03, d + dp, 1.56, 1.62, M)
    g.box(x - w * .52, x + w * .52, d + .0, d + dp, 1.62, 2.08, M)
    g.box(x - w * .60, x + w * .60, d - .04, d + dp, 2.08, 2.13, M)
    g.slab([(x - w * .56, 2.13), (x + w * .56, 2.13), (x + w * .30, 2.24), (x + .05, 2.30), (x - .05, 2.30), (x - w * .30, 2.24)], d, d + dp - .04, M)
    g.ball(x, d + .10, 2.35, .045, B, 10)
    z, R0, ink = 1.84, .165, flat('#241c26', .5)
    g.box(x - .19, x + .19, d - .008, d, 1.65, 2.05, B)
    g.lathe([(R0, -.010), (0, -.011)], x, d, z, flat('#f4eedc', .4), 26, 'y')
    for i in range(12):
        a = i * math.pi / 6
        g.rod((x + R0 * .74 * math.sin(a), d - .014, z + R0 * .74 * math.cos(a)), (x + R0 * .92 * math.sin(a), d - .014, z + R0 * .92 * math.cos(a)), .006, ink, 4)
    for a, ln, t in ((math.pi / 6 * (time[0] % 12 + time[1] / 60), .5, .010), (math.pi / 30 * time[1], .80, .007)):
        g.rod((x - .02 * math.sin(a), d - .020, z - .02 * math.cos(a)), (x + R0 * ln * math.sin(a), d - .020, z + R0 * ln * math.cos(a)), t, ink, 5)
    g.build()
    with grab() as o:
        b = G('pendulum')
        b.rod((x, d + .10, 1.50), (x, d + .10, .86), .007, B, 5)
        b.lathe([(.062, 0), (.058, -.016), (0, -.022)], x, d + .10, .80, B, 18, 'y')
        b.build()
    if name:
        K.sprite(name, 'sway', u, round(SY(1.50, d + .1), 1), o, amp=5, speed=2.4)
    p = G('pane noink flat')
    p.quad(x - w * .30, x + w * .30, .64, 1.49, d + .03, glass(refl=.06, dirt=.04))
    p.build()


def calendar(K, u, y, w=.36, pic='boat', month='AUGUST', ring=17, word='PIE!', d=0., rot=.03):
    """picture calendar on a nail, days crossed out and one day ringed in red. pic = boat, wheel, house, cat, pie, cup"""
    x, z, h = X(u), Z(y, d), w * 1.4
    g = G('calendar')
    g.box(x - w / 2, x + w / 2, d - .012, d - .002, z - h / 2, z + h / 2, flat('#d8d0c0'))
    g.rod((x, d, z + h / 2 + .05), (x, d - .03, z + h / 2 + .055), .007, steel(), 5)
    for sd in (-1, 1):
        g.rod((x, d - .02, z + h / 2 + .05), (x + sd * w * .22, d - .012, z + h / 2), .004, flat('#d8d0c0'), 3)
    g.build()
    card(_monthly(pic, month, ring, word), x, z, w, h, y=d - .016, glow=.08, rot=rot, name='calendar sharp')


def telephone(K, u, y=140, c='#c23a30', scribble=True, d=0., name=None):
    """wall telephone with a curly cord that has been pulled too often and numbers scribbled around it"""
    r, g, x, z = R(), G('telephone'), X(u), Z(y, d)
    m = _m(c, .25, .15, .2)
    g.box(x - .13, x + .13, d - .02, d, z - .22, z + .20, wood('#7a5236', .6, .5, .4))
    g.prism([(d - .11, z - .17), (d - .02, z - .17), (d - .02, z + .15), (d - .07, z + .15)], x - .10, x + .10, m)
    g.lathe([(.062, -.0), (.060, -.012), (.03, -.014)], x, d - .100, z - .04, chrome(), 18, 'y')
    for i in range(10):
        a = .5 + i * .53
        g.lathe([(.010, -.016), (0, -.017)], x + .042 * math.sin(a), d - .100, z - .04 + .042 * math.cos(a), flat('#1a1820'), 6, 'y')
    g.lathe([(.022, -.017), (0, -.018)], x, d - .100, z - .04, flat('#f0e8d8'), 9, 'y')
    for sd in (-1, 1):
        g.box(x + sd * .06 - .012, x + sd * .06 + .012, d - .12, d - .06, z + .12, z + .17, m)
    g.tube([(x - .13, d - .12, z + .15), (x - .09, d - .12, z + .185), (x + .09, d - .12, z + .185), (x + .13, d - .12, z + .15)], [.034, .022, .022, .034], m, 9)
    n = 90
    g.tube([(x - .13 - .10 * math.sin(t * math.pi) + .017 * math.cos(t * n), d - .10 + .017 * math.sin(t * n), z + .13 - .62 * math.sin(t * math.pi * .56) + .26 * t * t) for t in (i / 200 for i in range(201))], .0065, m, 4)
    g.build()
    if scribble:
        for i, t in enumerate(r.sample(['4-1188', 'CAB 7070', 'MOM!!', 'PIZZA 332', '5-0142', 'NOT TONY', 'VET 919'], 4)):
            text(t, x + (-.36 if i % 2 else .42) + r.uniform(-.06, .06), z + .26 - i * .15, .085, flat(r.choice(['#3a4a8a', '#5a2a2a', '#3a3038'])), 'RockSalt-Regular.ttf', y=d - .004, ext=.001, bev=0., rot=r.uniform(-.22, .22), name='sign sharp flat')


def fusebox(K, u, y=128, w=.62, h=.78, open_=True, label="DON'T TOUCH", c='#8a9298', d=0., top=None, name=None):
    """fuse box with cables running up to line `top`, its door open; one fuse has been replaced by a spoon; name = its pilot lamp blinks"""
    r, g, x, z = R(), G('fuse box'), X(u), Z(y, d)
    M = _m(c, .45, .45, .6)
    g.box(x - w / 2, x + w / 2, d - .14, d, z - h / 2, z + h / 2, M)
    g.box(x - w / 2 + .03, x + w / 2 - .03, d - .142, d - .14, z - h / 2 + .03, z + h / 2 - .03, flat('#2a2c34'))
    for j in range(3):
        for i in range(4):
            a, b = x - w * .30 + i * w * .20, z + h * .26 - j * h * .22
            g.box(a - .032, a + .032, d - .16, d - .14, b - .055, b + .055, flat('#e8e0d0', .4))
            if (i, j) == (2, 1):
                g.tube([(a, d - .165, b - .07), (a, d - .175, b), (a, d - .165, b + .05)], .006, steel(), 5)
                g.ball(a, d - .172, b + .075, .020, steel(), 8, .028, .008)
            else:
                g.lathe([(.020, 0), (.018, -.02), (0, -.022)], a, d - .16, b, flat(r.choice(['#c8433a', '#3a7a5a', '#e0b050', '#c8433a']), .3), 9, 'y')
    g.box(x - w * .30, x + w * .02, d - .17, d - .14, z - h * .42, z - h * .30, flat('#c8342e', .4))
    g.box(x - w * .20, x - w * .12, d - .23, d - .16, z - h * .40, z - h * .32, flat('#e8e0d0', .4))
    if open_:
        v = len(g.v)
        g.box(0, w, -.02, 0, z - h / 2, z + h / 2, M)
        g.box(.10, w - .10, -.026, -.02, z - .02, z + h * .32, flat('#e8d8a8', .8))
        g.turn(-1.05, 0, 0, v)
        g.shift(x + w / 2, d - .14, 0, v)
    for i, a in enumerate((-.18, -.05, .10)):
        zt = Z(top if top is not None else (y - 60), d)
        g.tube([(x + a, d - .06, z + h / 2), (x + a, d - .06, zt)], .020 if i else .030, galv(), 7)
        g.box(x + a - .05, x + a + .05, d - .10, d, z + h / 2 + .30, z + h / 2 + .34, steel())
    g.build()
    if label:
        text(label, x, z - h / 2 - .12, .10, flat('#c8342e', .7), 'StardosStencil-Bold.ttf', y=d - .004, ext=.001, bev=0., width=len(label) * .062, name='sign sharp flat')
    with grab() as o:
        b = G('pilot')
        b.ball(x + w * .20, d - .15, z - h * .36, .020, emit('#ff5a30', 14, 3.2), 8)
        b.build()
    if name:
        K.flicker(name, (u + w * 5.6 - 4, u + w * 5.6 + 4, SY(z - h * .36, d) - 4, SY(z - h * .36, d) + 4), o, 'blink', period=1.4, duty=.5)


def extinguisher(K, u, y=158, sign=True, d=0., bucket_=False):
    """fire extinguisher on its hook with an enamel sign; bucket_ = a red sand bucket beside it, full of cigarette ends"""
    r, g, x, z, m = R(), G('extinguisher'), X(u), Z(y, d), _m('#d02a24', .25, .25, .25)
    g.lathe([(.08, -.30), (.085, -.28), (.085, .12), (.06, .19), (.028, .22), (.028, .26), (0, .26)], x, d - .11, z, m, 18)
    g.box(x - .05, x + .05, d - .197, d - .193, z - .14, z + .04, flat('#f0e8d0', .6))
    g.box(x - .012, x + .055, d - .13, d - .09, z + .27, z + .29, iron())
    g.tube([(x - .02, d - .11, z + .25), (x - .12, d - .13, z + .20), (x - .115, d - .14, z - .02), (x - .10, d - .15, z - .16)], .012, rubber(), 6)
    g.box(x - .10, x + .10, d - .03, d, z + .05, z + .08, steel())
    if bucket_:
        a = x + .42
        g.lathe([(.10, -.26), (.145, .0), (.15, .012), (.13, .0), (0, -.02)], a, d - .17, z, m, 16)
        g.tube([(a - .145, d - .17, z), (a, d - .12, z + .20), (a + .145, d - .17, z)], .008, steel(), 5)
        g.lathe([(.14, -.01), (0, .015)], a, d - .17, z - .012, flat('#d8b880', .9), 14)
        for i in range(7):
            q = i * .9
            g.rod((a + .08 * math.cos(q), d - .17 + .07 * math.sin(q), z + .0), (a + .085 * math.cos(q), d - .17 + .07 * math.sin(q), z + .045), .007, flat('#f0ead8'), 4)
    g.build()
    if sign:
        b = G('fire sign')
        b.box(x - .12, x + .12, d - .012, d - .002, z + .42, z + .66, _m('#d02a24', .3, .2, .2))
        b.build()
        text('FIRE', x, z + .54, .10, flat('#fff0e0', .4), 'BebasNeue-Regular.ttf', y=d - .016, ext=.001, bev=0., width=.20, name='sign sharp flat')


def firstaid(K, u, y=136, w=.44, h=.40, open_=False, d=0.):
    """white cabinet with a red cross; open_ = its door is ajar and it holds a sandwich"""
    g, x, z = G('first aid'), X(u), Z(y, d)
    m, red = _m('#f0ece2', .3, .3, .5), flat('#d02a24', .4)
    if not open_:
        g.box(x - w / 2, x + w / 2, d - .15, d, z - h / 2, z + h / 2, m)
        g.box(x - .03, x + .03, d - .156, d - .15, z - .11, z + .11, red)
        for sd in (-1, 1):
            a, b = sorted((x + sd * .03, x + sd * .11))
            g.box(a, b, d - .156, d - .15, z - .03, z + .03, red)
        g.box(x + w / 2 - .06, x + w / 2 - .03, d - .17, d - .15, z - .03, z + .03, chrome())
    else:
        for p in ((x - w / 2, x - w / 2 + .015, z - h / 2, z + h / 2), (x + w / 2 - .015, x + w / 2, z - h / 2, z + h / 2), (x - w / 2, x + w / 2, z - h / 2, z - h / 2 + .015), (x - w / 2, x + w / 2, z + h / 2 - .015, z + h / 2), (x - w / 2, x + w / 2, z - .01, z)):
            g.box(p[0], p[1], d - .15, d, p[2], p[3], m)
        g.box(x - w / 2, x + w / 2, d - .012, d, z - h / 2, z + h / 2, flat('#d8dcd8'))
        _row(g, ('bottle', 'jar', 'box'), x - w * .42, x + w * .42, d - .075, z, R(), h * .42)
        g.prism([(d - .13, z - h / 2 + .016), (d - .03, z - h / 2 + .016), (d - .03, z - h / 2 + .07)], x - .10, x + .06, flat('#e8c890', .8))
        g.box(x - .11, x + .07, d - .128, d - .05, z - h / 2 + .03, z - h / 2 + .04, flat('#7ab04a'))
        v = len(g.v)
        g.box(-w, 0, -.016, 0, z - h / 2, z + h / 2, m)
        g.turn(1.9, 0, 0, v)
        g.shift(x + w / 2, d - .15, 0, v)
    g.build()


def television(K, u, y=104, w=.72, show='boxing', d=-.05, stand='bracket', name=None, power=16, lean=.22):
    """tube television. stand: bracket (steel arm, tilted down to the room), trolley (on wheels, y = line of its feet), shelf (stands on whatever ends at line y).
    show = one of CHANNELS (boxing, news, race, soap, test, weather, snow, cartoon); with a name the picture moves"""
    x, h, dp = X(u), w * .80, w * .72
    g = G('television')
    if stand == 'trolley':
        z, f = .74, D(y)
        for q in (-.30, .30):
            for e in (.06, .42):
                g.rod((x + q, f + e, .06), (x + q, f + e, z), .014, chrome(), 6)
                g.lathe([(.035, -.012), (.035, .012), (0, .012)], x + q, f + e, .035, rubber(), 9, 'x')
        for t in (.22, z - .02):
            g.box(x - .34, x + .34, f, f + .48, t, t + .02, wood('#7a4a30'))
        _row(g, ('book', 'box', 'tin'), x - .30, x + .30, f + .22, .24, R(), .3)
        cy, lean = f + .02, 0.
    else:
        z = Z(y, d - dp if stand == 'shelf' else d) if stand == 'shelf' else Z(y, d - .30) - h / 2
        cy = d - dp - (.02 if stand == 'shelf' else .16)
        if stand == 'shelf':
            lean = 0.
        else:
            g.box(x - .10, x + .10, d - .02, d, z + h * .2, z + h * .8, iron())
            g.tube([(x, d, z + h * .5), (x, d - .20, z + h * .5)], .030, iron(), 8)
            g.box(x - w * .46, x + w * .46, cy + .02, d - .14, z - .035, z - .010, iron())
    v = len(g.v)
    M = _m('#5a3a28' if stand != 'bracket' else '#3a3a44', .4, .25, .3)
    g.box(-w / 2, w / 2, 0, dp * .55, 0, h, M)
    g.prism([(dp * .55, h * .08), (dp, h * .22), (dp, h * .72), (dp * .55, h * .92)], -w * .42, w * .42, M)
    g.box(-w * .455, w * .27, -.012, 0, h * .09, h * .92, flat('#1c1a22', .3))
    for q in (.24, .42):
        g.lathe([(.034 * w / .6, 0), (.030 * w / .6, -.022), (0, -.024)], w * .385, 0, h * (.95 - q), chrome(), 11, 'y')
    for i in range(6):
        g.box(w * .30, w * .47, -.006, 0, h * (.12 + i * .045), h * (.135 + i * .045), flat('#1c1a22'))
    for sd in (-1, 1):
        g.tube([(0, dp * .3, h), (sd * w * .42, dp * .3, h + w * .62)], .006, chrome(), 4)
    g.ball(-w * .42, dp * .3, h + w * .62, .035, flat('#d8dce0', .3), 7)            # foil helps
    ca, sa = math.cos(lean), math.sin(lean)
    tr = lambda a, b, c: (x + a, cy + b * ca - c * sa, z + c * ca + b * sa)          # tilted down to the room
    g.v[v:] = [tr(*q) for q in g.v[v:]]
    g.build()
    pics = []
    for i in range(4 if name else 1):
        me = bpy.data.meshes.new('screen')
        me.from_pydata([tr(a, -.016, c) for a, c in ((-w * .44, h * .11), (w * .255, h * .11), (w * .255, h * .90), (-w * .44, h * .90))], [], [(0, 1, 2, 3)])
        q = me.uv_layers.new(name='UVMap')
        for j, e in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
            q.data[j].uv = e
        me.materials.append(_glowing(_channel(show, i), 1.75))
        pics.append(link(bpy.data.objects.new('screen sharp', me)))
    c = dict(boxing='#a8c0ff', news='#8ab0ff', race='#c8f0a0', soap='#ffb0a0', test='#f0f0ff', weather='#9ad0ff', snow='#d8d8ff', cartoon='#fff0a0')[show]
    geo.light('AREA', (x - w * .1, cy - .06, z + h * .5), power, c, w * .7, (rad(-90 + 25), 0, 0), h * .8)
    zz = z + h / 2
    K.glow(u, SY(zz, cy), 46, c, .12)
    if name:
        def show_(i):
            for j, o in enumerate(pics):
                o.hide_render = j != max(i, 0)
        K.anim(name, (u - w * 14 - 2, u + w * 14 + 2, SY(z + h, cy) - 5, SY(z, cy) + 7), 4, 4, show_)


# ================================================================================================= hung up
def hangsign(K, u, y, words='OFFICE', w=None, h=.42, c='#2f5a4a', fg='#f0e0b0', d=-1.1, arrow=None, sub=None, name=None, font_='BebasNeue-Regular.ttf', chains=True):
    """painted board on two chains from above, middle at line y; sub = small second line, arrow = left, right, up, down; it sways with a name"""
    k = .56 if not sub else .44
    w = w or max(.7, len(words) * h * k * .50 + .24 + (h * .8 if arrow else 0))
    x, z = X(u), Z(y, d)
    with grab() as o:
        g = G('hanging sign')
        g.box(x - w / 2, x + w / 2, d - .025, d + .025, z - h / 2, z + h / 2, _m(c, .4, .35, .5))
        _frame(g, x, z, w - .05, h - .05, _m(shade(c, -.25), .4, .3, .4), d - .02, .028, 0, .016)
        for a in (-.40, .40):
            if chains:
                _hung(g, x + a * w, d, z + h / 2, chain=True)
            else:
                _hung(g, x + a * w, d, z + h / 2, .012, steel())
        off = 0
        if arrow:
            sd = -1 if arrow in ('left',) else 1
            a, q = x + sd * (w / 2 - h * .42), h * .26
            off = -sd * h * .34
            pr = [(q, 0), (0, q), (0, q * .36), (-q, q * .36), (-q, -q * .36), (0, -q * .36), (0, -q)]
            t = dict(left=math.pi, right=0, up=math.pi / 2, down=-math.pi / 2)[arrow]
            pr = [(a + p * math.cos(t) - s_ * math.sin(t), z + p * math.sin(t) + s_ * math.cos(t)) for p, s_ in pr]
            g.slab(pr[::-1], d - .030, d - .025, flat(fg, .5))
        g.build()
        text(words, x + off, z + (h * .15 if sub else 0), h * k, flat(fg, .5), font_, y=d - .030, ext=.002, bev=0., width=min(w - .14 - (h * .8 if arrow else 0), 99), name='sign sharp')
        if sub:
            text(sub, x + off, z - h * .25, h * .24, flat(fg, .5), 'BebasNeue-Regular.ttf', y=d - .030, ext=.002, bev=0., width=min(w - .14, len(sub) * h * .12), name='sign sharp')
    _swing(K, name, u, d, o, 1.0, .9)


def pennant(K, u, y0, y1, words='CITY|CHAMPIONS|1954', c='#a8342e', fg='#f0d890', w=1.1, d=-.5, tail='swallow', name=None):
    """tall cloth banner hung from line y0 down to y1 in the upper zone, a word per line; tail: swallow, point, straight"""
    x, za, zb = X(u), Z(y0, d), Z(y1, d)
    h = za - zb
    with grab() as o:
        g = G('pennant')
        m, e = cloth(c), cloth(shade(c, -.25))
        cut = .16 * w * 2

        def low(p):
            return cut * (1 - abs(2 * p - 1)) if tail == 'swallow' else cut * abs(2 * p - 1) if tail == 'point' else 0
        f = lambda p, v: (x + (p - .5) * w, d - .025 * math.sin(p * 7 + v * 3) - .03 * (1 - v), zb + low(p) + (za - zb - low(p)) * v)
        g.sheet(f, 14, 8, m)
        for sd in (0, 1):
            g.sheet(lambda p, v, sd=sd: (lambda q: (q[0], q[1] - .008, q[2]))(f((p * .05) if sd == 0 else 1 - .05 + p * .05, v)), 1, 8, flat(fg, .8))
        g.rod((x - w / 2 - .10, d, za + .02), (x + w / 2 + .10, d, za + .02), .022, wood('#c89a50'), 8)
        for sd in (-1, 1):
            g.ball(x + sd * (w / 2 + .12), d, za + .02, .035, brass(), 7)
            g.rod((x + sd * w * .4, d, za + .02), (x, d + .02, za + .42), .006, flat('#e8d8b0'), 3)
        g.build()
        L = words.split('|')
        sz = [min(.34, w * .86 / max(len(t), 2) * 1.9) for t in L]
        z = za - .16
        room = h - cut - .25
        k = min(1., room / (sum(sz) * 1.35))
        for i, t in enumerate(L):
            q = sz[i] * k
            text(t, x, z - q * .55, q, flat(fg, .8), 'AlfaSlabOne-Regular.ttf' if i != 1 else 'BebasNeue-Regular.ttf', y=d - .075, ext=.002, bev=0., width=min(w * .84, len(t) * q * (.78 if i != 1 else .5)), name='sign sharp flat')
            z -= q * 1.35
    if name:
        K.sprite(name, 'sway', u, round(SY(za + .4, d), 1), o, amp=.9, speed=.7)


def bunting(K, pts, d=-.6, cols=('#d8443a', '#f0e4c8', '#3a7ab0', '#e8b03a', '#4a9a6a'), sag=.32, size=.24, lost=2, name=None):
    """string of little flags between the points [(u, y), ..], a few are missing; every length sways with a name"""
    r = R()
    W = [(X(u), d, Z(y, d)) for u, y in pts]
    for j, (a, b) in enumerate(zip(W, W[1:])):
        with grab() as o:
            g = G('bunting')
            f = lambda t: (a[0] + (b[0] - a[0]) * t, d, a[2] + (b[2] - a[2]) * t - sag * 4 * t * (1 - t))
            g.tube([f(i / 16) for i in range(17)], .007, flat('#e8dcc0'), 4)
            n = max(3, int(math.dist(a, b) / (size * 1.22)))
            gone = set(r.sample(range(n), min(lost, n - 2)))
            for i in range(n):
                if i in gone:
                    continue
                p, q = f((i + .12) / n), f((i + .88) / n)
                m = ((p[0] + q[0]) / 2, d - r.uniform(.02, .07), (p[2] + q[2]) / 2 - size * r.uniform(1.05, 1.25))
                g.poly([p, m, q], cloth(cols[(i + j) % len(cols)]))
            g.build()
        if name:
            K.sprite(f'{name}{j}', 'sway', round(U((a[0] + b[0]) / 2), 1), round(SY(max(a[2], b[2]), d), 1), o, amp=.8, speed=1.0 + .2 * j)


def beads(K, u0, u1, y0=100, y1=184, colors=('#c8483a', '#e0a83a', '#4a8a9a', '#8a5a34', '#e8d8b0'), d=-.08, style='beads', words=None, name=None):
    """curtain in a doorway: beads (strings of wooden pearls that form a zigzag), cloth (short halves with a slit, a letter on each, or words: 'TEA|BAR'); it stirs with a name"""
    r, x0, x1, za, zb = R(), X(u0), X(u1), Z(y0, d), Z(y1, d)
    g = G('rod')
    g.rod((x0 - .06, d, za), (x1 + .06, d, za), .018, wood('#8a5a34') if style == 'beads' else iron(), 8)
    g.build()
    if style == 'beads':
        n, st = max(5, int((x1 - x0) / .062)), .062
        halves = [range(0, n // 2), range(n // 2, n)]
    else:
        n = max(2, round((x1 - x0) / .55))
        halves = [[i] for i in range(n)]
    M = [flat(c, .35) for c in colors]
    for j, part in enumerate(halves):
        with grab() as o:
            b = G('curtain noink' if style == 'beads' else 'curtain')
            for i in part:
                if style == 'beads':
                    x, k = x0 + (i + .5) * (x1 - x0) / n, int((za - zb) / st)
                    if r.random() < .04:
                        k = int(k * .5)
                    b.rod((x, d, za), (x, d, za - k * st), .004, flat('#5a4030'), 3)
                    for q in range(k):
                        m = M[(q + int(3.2 * abs((i / 7) % 2 - 1) * 2)) // 4 % len(M)]
                        b.ball(x + .003 * math.sin(q + i), d, za - (q + .6) * st, .021, m, 6, .028)
                else:
                    a, e = x0 + i * (x1 - x0) / n + .008, x0 + (i + 1) * (x1 - x0) / n - .008
                    b.sheet(lambda p, v: (a + (e - a) * p, d - .03 * math.sin(p * 6 + i) * (1 - v * .8), zb + (za - zb) * v), 10, 6, cloth(colors[0]))
            b.build()
            if style == 'cloth' and words:
                t = (words.split('|') if '|' in words else words)[j % (words.count('|') + 1 if '|' in words else len(words))]
                a = x0 + (j + .5) * (x1 - x0) / n
                text(t, a, za - (za - zb) * .52, min((za - zb) * .5, (x1 - x0) / n * (1.0 if len(t) == 1 else 1.7 / len(t))), flat('#f4e8d0', .8), 'AlfaSlabOne-Regular.ttf', y=d - .045, ext=.001, bev=0., width=(x1 - x0) / n * (.5 if len(t) == 1 else .8), name='sign sharp flat')
        if name:
            K.sprite(f'{name}{j}', 'sway', round(U(x0 + (x1 - x0) * (j + .5) / len(halves)), 1), y0, o, amp=.9 if style == 'beads' else 1.6, speed=1.2 + .3 * j)


def blinds(K, u0, u1, y0, y1, drop=.6, d=-.03, c='#d8ccac', panes=1, bent=True, crooked=0.):
    """venetian blinds in front of a glass partition or an opening: one per pane, let down to different heights; bent = two slats are pushed apart where somebody peeps"""
    r, za, zb = R(), Z(y0, d), Z(y1, d)
    spy = r.randrange(panes) if bent else -1
    for j in range(panes):
        g, m = G('blinds'), _m(c, .5, .15, .5)
        a, b = X(u0) + (X(u1) - X(u0)) * j / panes + .03, X(u0) + (X(u1) - X(u0)) * (j + 1) / panes - .03
        ln = (za - zb) * min(1., drop * r.uniform(.72, 1.2) if panes > 1 else drop)
        n = int(ln / .060)
        g.box(a, b, d - .05, d + .02, za - .05, za, m)
        q = r.uniform(.3, .7)
        for i in range(n):
            z, t = za - .08 - i * .060, crooked * i / max(n, 1) * (1 if j % 2 else -1)
            v = len(g.v)
            k = 10 if j == spy and i in (n // 2, n // 2 + 1) else 1
            for s_ in range(k):
                e0, e1 = a + .02 + (b - a - .04) * s_ / k, a + .02 + (b - a - .04) * (s_ + 1) / k
                w0, w1 = ((max(0, .16 - abs((e - a) / (b - a) - q)) / .16) ** .8 * .042 * (1 if i == n // 2 else -1) if k > 1 else 0 for e in (e0, e1))
                g.poly([(e0, d - .045, z - .014 + w0), (e1, d - .045, z - .014 + w1), (e1, d + .010, z + .016 + w1), (e0, d + .010, z + .016 + w0)], m)
                g.poly([(e0, d - .046, z - .018 + w0), (e1, d - .046, z - .018 + w1), (e1, d - .045, z - .014 + w1), (e0, d - .045, z - .014 + w0)], m)
            if t:
                g.v[v:] = [(p, y_, zz + t * ((p - a) / (b - a) - .5)) for p, y_, zz in g.v[v:]]
        z = za - .08 - n * .060
        g.box(a + .02, b - .02, d - .045, d + .012, z - .014, z + .010, m)
        for q_ in (.15, .85):
            g.rod((a + (b - a) * q_, d - .048, za - .05), (a + (b - a) * q_, d - .048, z), .004, flat('#e8dcc0'), 3)
        g.build()


# ================================================================================================= stoves, water, music, plants, cats
def radiator(K, u, w=1.1, top=.78, d=0., c='#d8d0c0', valve=True):
    """cast-iron radiator on feet, close to the wall; w and top (upper edge) in metres"""
    g, m, x = G('radiator'), _m(c, .45, .25, .5, under='#7a5a4a'), X(u)
    n = max(4, round(w / .085))
    p = w / n
    for i in range(n):
        a = x - w / 2 + p * (i + .5)
        for y in (d - .19, d - .07):
            g.tube([(a, y, .13), (a, y, top - .06)], p * .34, m, 7)
        g.box(a - p * .42, a + p * .42, d - .235, d - .03, top - .09, top, m)
        g.box(a - p * .42, a + p * .42, d - .235, d - .03, .10, .17, m)
    for a in (-1, 1):
        g.box(x + a * (w / 2 - p * .5) - .025, x + a * (w / 2 - p * .5) + .025, d - .22, d - .05, 0, .12, m)
    if valve:
        g.tube([(x + w / 2, d - .13, .14), (x + w / 2 + .12, d - .13, .14), (x + w / 2 + .12, d - .13, 0)], .02, copper(), 7)
        g.lathe([(.04, 0), (.045, .03), (.03, .05), (0, .05)], x + w / 2 + .12, d - .13, .17, _m('#b83a30', .4), 9)
    g.build()


def _cat(g, x, y, z, c='#3a3038', k=1.):
    """a cat that sits and looks at you"""
    m, e = flat(c, .8), flat('#e8c84a', .3)
    g.lathe([(0, 0), (.105 * k, .01), (.10 * k, .10 * k), (.06 * k, .21 * k), (0, .23 * k)], x, y, z, m, 12)
    g.ball(x, y - .02, z + .27 * k, .065 * k, m, 11, .058 * k)
    for sd in (-1, 1):
        g.poly([(x + sd * .055 * k, y - .03, z + .295 * k), (x + sd * .052 * k, y - .02, z + .375 * k), (x + sd * .012 * k, y - .03, z + .325 * k)], m)
        g.ball(x + sd * .025 * k, y - .078 * k, z + .28 * k, .012 * k, e, 6)
    g.tube([(x + .08 * k, y - .04, z + .02), (x + .15 * k, y - .08, z + .02), (x + .13 * k, y - .14, z + .02), (x + .03 * k, y - .15, z + .02)], .018 * k, m, 6)
    for sd in (-1, 1):
        g.ball(x + sd * .035 * k, y - .10 * k, z + .02, .03 * k, flat(shade(c, .5), .8), 7, .02)


def _catnap(g, x, y, z, c='#c87a3a', k=1., f=1):
    """a cat asleep: a round loaf with ears, nose on its tail"""
    m, q = flat(c, .8), flat(shade(c, .5), .8)
    g.ball(x, y, z + .075 * k, .20 * k, m, 16, .085 * k, .13 * k)
    g.ball(x - f * .15 * k, y - .07 * k, z + .075 * k, .068 * k, m, 12, .058 * k)
    for sd in (-.6, 1.):
        g.poly([(x - f * (.15 - sd * .045) * k - .02 * k, y - .07 * k, z + .115 * k), (x - f * (.15 - sd * .045) * k + .02 * k, y - .07 * k, z + .115 * k), (x - f * (.15 - sd * .055) * k, y - .06 * k, z + .165 * k)], m)
    for sd in (-1, 1):
        g.tube([(x - f * .15 * k + sd * .03 * k - .013 * k, y - .135 * k, z + .083 * k), (x - f * .15 * k + sd * .03 * k, y - .138 * k, z + .077 * k), (x - f * .15 * k + sd * .03 * k + .013 * k, y - .135 * k, z + .083 * k)], .004 * k, flat('#1c1418'), 3)
    g.tube([(x + f * .18 * k, y - .02 * k, z + .05 * k), (x + f * .14 * k, y - .14 * k, z + .035 * k), (x, y - .17 * k, z + .035 * k), (x - f * .10 * k, y - .16 * k, z + .035 * k)], [.022 * k, .028 * k, .028 * k, .02 * k], q, 7)


def cat(K, u, z=0., d=-.4, c='#3a3038', pose='sit', flip=False, k=1.15, name=None):
    """cat on something z metres high and d metres in front of the wall. pose: sit (with a name its tail flicks), sleep (with a name it breathes)"""
    x, f = X(u), -1 if flip else 1
    n = 3 if name else 1
    pics = []
    for i in range(n):
        with grab() as o:
            g = G('cat')
            if pose == 'sleep':
                v = len(g.v)
                _catnap(g, 0, 0, 0, c, k, f)
                g.v[v:] = [(x + p, d + q, z + t * (1 + .05 * i)) for p, q, t in g.v[v:]]
            else:
                m = flat(c, .8)
                g.lathe([(0, 0), (.105 * k, .01), (.10 * k, .10 * k), (.06 * k, .21 * k), (0, .23 * k)], x, d, z, m, 14)
                g.ball(x - f * .01, d - .02, z + .27 * k, .068 * k, m, 12, .060 * k)
                for sd in (-1, 1):
                    g.poly([(x + sd * .058 * k, d - .03, z + .295 * k), (x + sd * .054 * k, d - .02, z + .38 * k), (x + sd * .012 * k, d - .03, z + .325 * k)], m)
                    g.ball(x + sd * .026 * k, d - .080 * k, z + .28 * k, .013 * k, flat('#e8c84a', .3), 7)
                    g.ball(x + sd * .035 * k, d - .10 * k, z + .02, .03 * k, flat(shade(c, .5), .8), 7, .02)
                t = [0, .10, .20][i]
                g.tube([(x + f * .08 * k, d + .02, z + .02), (x + f * .16 * k, d - .02, z + .02 + t * .2), (x + f * (.22 - t * .3) * k, d - .04, z + .05 + t), (x + f * (.24 - t * .9) * k, d - .04, z + .10 + t * 1.2)], .019 * k, m, 7)
            g.build()
        pics.append(o)
    if name:
        def show(i):
            for j, os_ in enumerate(pics):
                for e in os_:
                    e.hide_render = j != max(i, 0)
        y = SY(z, d)
        K.anim(name, (u - 9 * k, u + 9 * k, y - 14 * k, y + 4), 3, 2 if pose == 'sleep' else 7, show, mode='pingpong', wait=[.2, .6] if pose == 'sleep' else [2, 7])


def stove(K, u, y=None, pipe=(0, 46), kind='potbelly', c='#4a4650', kettle=True, wood_=True, power=30, name=None):
    """iron stove with a glowing door and its pipe. kind: potbelly, range (cooker with oven and a pot); pipe = (units to the side, screen line where it goes into the wall) or None = straight up out of the picture;
    kettle = it steams; wood_ = logs and a coal scuttle beside it"""
    r, x, dp = R(), X(u), .56 if kind == 'potbelly' else .62
    d = _at(y, dp, .30)
    g, m, m2 = G('stove'), _m(c, .45, .3, .5, under='#7a4a34', metal=.3), steel()
    cy = d + dp / 2
    F = emit('#ff8a3a', 9, 2.4)
    if kind == 'potbelly':
        g.box(x - .42, x + .42, d - .16, d + dp + .1, 0, .03, _m('#8a8480', .5, .5, .5))
        for t in (.6, 2.5, 3.8, 5.6):
            g.tube([(x + .20 * math.cos(t), cy + .20 * math.sin(t), .22), (x + .25 * math.cos(t), cy + .25 * math.sin(t), .12), (x + .22 * math.cos(t), cy + .22 * math.sin(t), .03)], .025, m, 6)
        g.lathe([(.20, .20), (.24, .22), (.24, .28), (.20, .30), (.255, .42), (.285, .56), (.26, .70), (.20, .82), (.20, .86), (.25, .88), (.255, .92), (.0, .925)], x, cy, 0, m, 26)
        for z in (.29, .85):
            g.lathe([(.215, -.012), (.225, 0), (.215, .012)], x, cy, z, m2, 24)
        q = d + dp / 2 - .285
        g.box(x - .11, x + .11, q - .035, q + .04, .44, .68, m)
        for i in range(4):
            g.box(x - .085 + i * .045, x - .058 + i * .045, q - .040, q - .034, .48, .64, F)
        g.box(x - .10, x + .10, q + .03, q + .05, .23, .27, F)
        g.rod((x + .12, q - .04, .56), (x + .17, q - .06, .56), .012, m2, 6)
        top, pr = .925, .085
    else:
        w = 1.02
        g.box(x - w / 2, x + w / 2, d, d + dp, .10, .84, _m('#e8e0d0' if c == '#4a4650' else c, .25, .35, .5, under='#3a3438'))
        g.box(x - w / 2 - .02, x + w / 2 + .02, d - .02, d + dp, .84, .89, m)
        g.box(x - w / 2 + .03, x + w / 2 - .03, d + .04, d + dp, 0, .10, m)
        g.box(x - .42, x + .06, d - .02, d, .18, .62, m)
        g.box(x - .34, x - .02, d - .028, d - .02, .30, .50, emit('#ff9a4a', 4, 1.5))
        g.rod((x - .40, d - .05, .66), (x + .04, d - .05, .66), .014, chrome(), 7)
        g.box(x + .13, x + .45, d - .02, d, .50, .74, m)
        for i in range(4):
            g.box(x + .17 + i * .068, x + .20 + i * .068, d - .026, d - .02, .54, .70, F)
        g.box(x + .13, x + .45, d - .02, d, .18, .42, m)
        for q in (-.38, -.22, -.06, .10, .30):
            g.lathe([(.030, 0), (.026, -.024), (0, -.026)], x + q, d - .02, .775, chrome(), 11, 'y')
        g.box(x - w / 2, x + w / 2, d + dp - .05, d + dp, .89, 1.22, m)
        for q, e in ((-.27, .13), (.25, .10)):
            g.lathe([(e, 0), (e, .006)], x + q, cy, .89, iron(), 18)
        g.lathe([(.14, 0), (.145, .20), (.15, .205), (.13, .20), (.12, .18), (0, .18)], x + .25, cy, .895, _m('#b8433a', .25, .2, .3), 20)      # soup
        g.lathe([(.12, .17), (0, .178)], x + .25, cy, .895, flat('#e0a050', .4), 16)
        g.tube([(x + .22, cy, 1.05), (x + .38, cy - .04, 1.22)], .010, wood('#a87848'), 5)
        top, pr = .89, .075
    kx = x - (.02 if kind == 'potbelly' else .27)
    if kettle:
        k = _m('#4a7ab0', .25, .35, .4)
        a, b = kx + (.05 if kind == 'potbelly' else 0), cy - (.07 if kind == 'potbelly' else 0)
        g.lathe([(.10, 0), (.115, .03), (.10, .11), (.05, .15), (.045, .155), (.02, .165), (.018, .185), (0, .19)], a, b, top, k, 18)
        g.tube([(a + .09, b, top + .06), (a + .15, b, top + .10), (a + .175, b, top + .15)], [.024, .017, .013], k, 7)
        g.tube([(a - .07, b, top + .11), (a - .06, b, top + .22), (a + .04, b, top + .23), (a + .06, b, top + .13)], .009, wood('#5a3422'), 5)
        K.add_ambient('steam', U(a + .18), SY(top + .20, b), rate=.35)
    ya = cy + (.10 if kind == 'potbelly' else .18)
    if pipe is None:
        zt = Z(TOP, ya)
        pts = [(x, ya, top), (x, ya, zt)]
    else:
        a, zt = x + pipe[0] / 28, Z(pipe[1], 0)
        pts = [(x, ya, top), (x, ya, zt - .45 - abs(pipe[0]) / 28 * .4), (a, ya, zt - .22), (a, ya, zt - .06), (a, ya + .10, zt), (a, .02, zt)] if pipe[0] else [(x, ya, top), (x, ya, zt - .12), (x, ya + .12, zt), (x, .02, zt)]
        g.lathe([(pr * 1.9, 0), (pr * 1.9, -.03), (pr * 1.1, -.05)], a, 0, zt, m2, 18, 'y')
    P = _m('#3e3c46', .4, .4, .5, under='#8a5a3a', metal=.4)
    g.tube(pts, pr, P, 14)
    z = top + .55
    while z < zt - .5:
        g.lathe([(pr + .010, -.025), (pr + .016, 0), (pr + .010, .025)], x, ya, z, P, 16)
        z += .75
    if kind == 'potbelly':                                                        # damper
        g.rod((x - pr - .05, ya, top + .32), (x + pr + .05, ya, top + .32), .008, m2, 5)
        g.ball(x + pr + .06, ya, top + .32, .020, m2, 7)
    if wood_:
        a = x + .62 if kind == 'potbelly' else x + .78
        for i, (p, q) in enumerate(((0, 0), (.15, 0), (.30, 0), (.075, .125), (.225, .125), (.15, .25))):
            g.lathe([(0, 0), (.066, .002), (.068, .42), (0, .42)], a + p, d + .06, .068 + q, wood('#8a6a48', .5, .85, .4), 11, 'y')
            g.lathe([(.056, -.002), (0, -.003)], a + p, d + .06, .068 + q, flat('#d8b078', .8), 11, 'y')
        b = x - .58
        g.lathe([(.10, 0), (.14, .28), (.15, .285), (.13, .27), (0, .26)], b, d + .16, 0, _m('#3a3a42', .4, .4, .3), 15)
        for i in range(9):
            g.ball(b + .08 * math.cos(i * 2.4), d + .16 + .07 * math.sin(i * 2.4), .29, .045, flat('#1c1a20', .5), 5)
        g.rod((b + .04, d + .12, .27), (b + .16, d + .04, .52), .012, m2, 5)
    g.build()
    q = d - .30
    geo.light('AREA', (x - (.18 if kind != 'potbelly' else 0), q, .55), power * .7, '#ff8a3a', .30, (rad(-75), 0, 0), .25)
    K.glow(u, SY(.5, d), 46, '#ff8a3a', .16, flicker='flame', rim=.5)
    return top


def sink(K, u, y=None, style='basin', mirror=True, towel=True, drip=True, c='#ece8de'):
    """style: basin (with cabinet mirror, tooth glass and towel), trough (long zinc sink with three taps for a works), kitchen (tiles, crockery drying, soap)"""
    r, g, x, m, t = R(), G('sink'), X(u), _m(c, .15, .15, .4), chrome()
    w, dp = dict(basin=(.56, .44), trough=(1.9, .46), kitchen=(1.3, .56))[style]
    d = _at(y, dp, .02)
    if style == 'basin':
        g.lathe([(.10, 0), (.085, .06), (.065, .55), (.09, .66)], x, d + dp * .55, 0, m, 18)
        v = len(g.v)
        g.lathe([(.05, .66), (.22, .72), (.29, .82), (.30, .86), (.27, .86), (.24, .80), (0, .74)], 0, 0, 0, m, 28)
        g.v[v:] = [(x + p, d + dp * .52 + q * .76, z) for p, q, z in g.v[v:]]
        g.box(x - .28, x + .28, d + dp - .10, d + dp, .80, .92, m)
        taps, zt = (-.12, .12), .92
        g.tube([(x, d + dp * .6, .68), (x, d + dp * .6, .50), (x, d + dp * .9, .45)], .02, t, 7)
    else:
        z0, z1, M = .58, .88, m if style == 'kitchen' else galv()
        a, b = x - w / 2, x + w / 2
        for p in ((a, b, d, d + .04, z0, z1), (a, b, d + dp - .04, d + dp, z0, z1), (a, a + .04, d, d + dp, z0, z1), (b - .04, b, d, d + dp, z0, z1), (a, b, d, d + dp, z0, z0 + .04)):
            g.box(*p, M)
        g.rod((a, d + .01, z1), (b, d + .01, z1), .020, M, 8)
        for q in (a + .12, b - .12):
            g.box(q - .03, q + .03, d + .05, d + dp, 0, z0, _m('#6a7a80', .5, .4, .6) if style == 'trough' else m)
        g.tube([(x, d + dp * .5, z0), (x, d + dp * .5, .22), (x, d + dp, .16)], .032, galv(), 8)
        taps, zt = ((-.62, 0, .62) if style == 'trough' else (-.14, .14)), 1.12
        g.box(a, b, -.012, -.002, z1, z1 + .55, tiles('#d8dcd0' if style == 'kitchen' else '#a8c0b0', .15, .15, offset=0.))
        if style == 'trough':
            g.rod((a, -.05, zt), (b, -.05, zt), .020, copper(), 7)
        else:                                                                     # crockery in a wire rack
            for i in range(5):
                g.lathe([(.10, 0), (.11, .008), (0, .012)], b - .42 + i * .055, d + .20, z1 + .13, flat(r.choice(['#ece6da', '#8ab0c8', '#d88a6a']), .2), 14, 'x')
            g.tube([(b - .48, d + .10, z1 + .06), (b - .14, d + .10, z1 + .06), (b - .14, d + .30, z1 + .06), (b - .48, d + .30, z1 + .06), (b - .48, d + .10, z1 + .06)], .007, t, 4)
            g.lathe([(.035, 0), (.037, .12), (.014, .16), (.014, .19), (0, .19)], a + .12, d + dp - .10, z1, flat('#7ac04a', .1), 10)
    for i, q in enumerate(taps):
        if style == 'basin' or style == 'kitchen':
            g.tube([(x + q, d + dp - .05, zt), (x + q, d + dp - .05, zt + .07), (x + q * .7, d + dp - .14, zt + .07), (x + q * .7, d + dp - .15, zt + .03)], .012, t, 6)
        else:
            g.tube([(x + q, -.05, zt), (x + q, -.14, zt + .02), (x + q, -.24, zt), (x + q, -.25, zt - .07)], .016, brass(), 7)
        g.box(x + q - .035, x + q + .035, (d + dp - .06) if style != 'trough' else -.16, (d + dp - .04) if style != 'trough' else -.14, zt + .08, zt + .10, flat(['#d8342e', '#3a7ad8', '#d8342e'][i]) if style != 'trough' else brass())
    if mirror and style != 'kitchen':
        n = 1 if style == 'basin' else 3
        for i in range(n):
            a = x + (i - (n - 1) / 2) * .62
            g.box(a - .23, a + .23, -.12 if n == 1 else -.03, 0, 1.28, 1.80, _m('#e0dccf' if n == 1 else '#8a9298', .35, .3, .4))
            g.box(a - .195, a + .195, -.126 if n == 1 else -.036, -.12 if n == 1 else -.03, 1.33, 1.77, flat('#b8ccd8', .06, .9))
            g.slab([(a - .16, 1.36), (a - .10, 1.36), (a + .06, 1.74), (a - .0, 1.74)], (-.129 if n == 1 else -.039), (-.127 if n == 1 else -.037), flat('#e8f4fa', .1))
        if n == 1:
            g.box(x - .20, x + .20, -.13, 0, 1.17, 1.19, flat('#c8dce0', .1))
            g.lathe([(.025, 0), (.03, .08), (.026, .08), (0, .01)], x - .10, -.08, 1.19, flat('#8ac0d0', .1), 10)
            for sd, c_ in ((-1, '#d8433a'), (1, '#3a8ad8')):
                g.rod((x - .10, -.08, 1.21), (x - .10 + sd * .03, -.08, 1.36), .006, flat(c_), 4)
    if towel:
        q = x + w / 2 + .20
        g.tube([(q - .14, 0, 1.12), (q - .14, -.07, 1.12), (q + .14, -.07, 1.12), (q + .14, 0, 1.12)], .009, t, 5)
        k = cloth(r.choice(['#d8a0a8', '#8ac0c8', '#e8d8a0']), '#f4ece0', .06)
        g.sheet(lambda p, v: (q - .11 + .22 * p, -.082 - .012 * math.sin(p * 9), .72 + .41 * v), 8, 2, k)
        if style == 'trough':
            g.box(x + .30, x + .40, d + .05, d + .11, .88, .905, flat('#e8c860', .5))
    g.build()
    if drip:
        K.add_ambient('drip', u + (taps[0] * .7 if style != 'trough' else taps[0]) * 28, SY(zt - .02, d + dp - .16), fall=7, rate=.22)


def watercooler(K, u, y=None, fish=False, cups=True, name=None):
    """office water cooler with a paper cup dispenser; now and then a bubble rises (name); fish = somebody has put a goldfish into the bottle"""
    g, x, dp = G('water cooler'), X(u), .34
    d = _at(y, dp)
    cy, m = d + dp / 2, _m('#d8d4c4', .35, .25, .4)
    g.box(x - .16, x + .16, d, d + dp, .03, .98, m)
    g.box(x - .13, x + .13, d - .006, d, .10, .62, _m('#c0bcac', .35, .25, .4))
    g.box(x - .11, x + .11, d - .005, d, .72, .90, flat('#3a3c44'))
    for sd, c in ((-1, '#3a7ad8'), (1, '#d8433a')):
        g.lathe([(.016, 0), (.014, -.05), (0, -.05)], x + sd * .05, d - .002, .85, flat(c, .3), 8, 'y')
    g.box(x - .10, x + .10, d - .07, d, .70, .72, steel())
    B = _shine('#8ac8e0', .62, 0, .98, 1.50, .55, .35)
    g.lathe([(.07, .98), (.07, 1.03), (.135, 1.10), (.14, 1.16), (.133, 1.20), (.14, 1.25), (.14, 1.38), (.133, 1.41), (.14, 1.44), (.13, 1.50), (0, 1.51)], x, cy, 0, B, 24)
    if cups:
        g.lathe([(.042, 0), (.042, .30), (0, .30)], x + .20, d + .12, .62, flat('#e8ecf0', .3), 12)
        g.lathe([(.022, -.06), (.034, .0)], x + .20, d + .12, .62, flat('#f8f4ea', .8), 11)
        for a, b in ((-.26, -.06), (-.33, .02)):                                  # two that missed the basket
            g.lathe([(.022, 0), (.036, .07), (.030, .07)], x + a, d + b, 0, flat('#f0ece0', .8), 9)
    if fish:
        k = flat('#ff7a2a', .3)
        g.ball(x - .02, cy - .142, 1.27, .042, k, 9, .022, .010)
        g.poly([(x + .018, cy - .143, 1.27), (x + .055, cy - .143, 1.298), (x + .055, cy - .143, 1.242)], k)
        g.ball(x - .045, cy - .152, 1.275, .006, flat('#1c1418'), 5)
    g.build()
    if name:
        pics = []
        for i in range(4):
            with grab() as o:
                b = G('bubble noink')
                for q, z in ((0, .0), (.02, .04), (-.012, .07)):
                    b.ball(x + q, cy - .14, 1.10 + (i * .11 + z) % .36, .010 + .004 * i, flat('#e8f8ff', .1), 7, None, .006)
                b.build()
            pics.append(o)

        def show(i):
            for j, os_ in enumerate(pics):
                for e in os_:
                    e.hide_render = j != i
        K.anim(name, (u - 5, u + 5, SY(1.52, cy) - 1, SY(1.0, cy)), 4, 6, show, extra=True, wait=[5, 14], runs=2)


def piano(K, u, y=None, c='#5a2f24', name=None, stool=True, things=True):
    """upright piano with candle arms, music, a wreath of glass rings, one missing key and a jar for tips; its metronome ticks with a name"""
    r, g, x, w, dp = R(), G('piano'), X(u), 1.50, .60
    d = _at(y, dp)
    M, k, B = _m(c, .28, .3, .35), _m(shade(c, -.10), .28, .3, .35), brass()
    a, b, H = x - w / 2, x + w / 2, 1.24
    g.box(a, b, d + .24, d + dp, .10, H, M)
    g.box(a - .03, b + .03, d + .20, d + dp, H, H + .04, M)
    for q in (a, b - .07):
        g.box(q, q + .07, d + .02, d + dp, 0, .74, M)
        g.lathe([(.035, .10), (.028, .3), (.042, .55), (.03, .60)], q + .035, d + .02, 0, M, 10)
        g.box(q - .01, q + .08, d - .02, d + .26, .74, .86, M)
    g.box(a + .07, b - .07, d + .0, d + .26, .64, .70, M)
    g.box(a + .08, b - .08, d + .225, d + .24, .14, .62, k)                        # lower panel
    for i in range(2):
        q = a + .14 + i * (w / 2 - .06)
        g.box(q, q + w / 2 - .22, d + .212, d + .225, .20, .56, M)
        g.box(q + .02, q + w / 2 - .24, d + .228, d + .240, .92, 1.18, k)
    n = 36
    kw = (w - .18) / n
    gone = r.randrange(6, 30)
    for i in range(n):
        q = a + .09 + i * kw
        if i != gone:
            g.box(q + .0015, q + kw - .0015, d + .02, d + .17, .70, .735, flat('#f0e8d4', .25))
        if i % 7 not in (2, 6):
            g.box(q + kw * .68, q + kw * 1.30, d + .07, d + .17, .735, .755, flat('#1c1820', .2))
    g.box(a + .07, b - .07, d + .17, d + .24, .70, .88, M)
    g.box(x - .28, x + .28, d + .19, d + .215, .90, .93, M)                        # music
    for sd in (-1, 1):
        v = len(g.v)
        g.box(-.0, .19, 0, .004, 0, .25, flat('#f0e8d4', .8))
        for j in range(4):
            g.box(.02, .17, -.002, 0, .04 + j * .05, .056 + j * .05, flat('#6a6068'))
        g.turn(sd * .16 if sd > 0 else math.pi - .16, 0, 0, v)
        g.shift(x, d + .18, .93, v)
    for sd in (-1, 1):                                                            # candle arms
        q = x + sd * .52
        g.tube([(q, d + .23, 1.06), (q, d + .13, 1.03), (q, d + .10, 1.08)], .008, B, 5)
        g.lathe([(.04, 0), (.045, .01), (.014, .012), (.014, .10), (0, .10)], q, d + .10, 1.08, flat('#efe4cc', .6), 9)
        g.ball(q, d + .10, 1.20, .010, emit('#ffd080', 18, 4), 6, .024)
    for i in (-1, 1):
        g.box(x + i * .06 - .02, x + i * .06 + .02, d + .12, d + .24, .06, .08, B)
    top = H + .04
    if things:
        _item(g, 'photo', a + .10, d + .42, top, r)
        g.lathe([(.055, 0), (.058, .15), (.05, .15), (.05, .02), (0, .02)], b - .30, d + .36, top, flat('#a8c8c8', .08, .6), 13)
        for i in range(5):
            g.rbox(b - .30 + r.uniform(-.03, .03), d + .33, top + .02 + i * .02, .06, .002, .05, r.uniform(-.5, .5), flat('#8ab07a', .8))
        text('TIPS', b - .30, top + .08, .05, flat('#2a2028'), 'PermanentMarker-Regular.ttf', y=d + .30, ext=.001, bev=0., name='sign sharp flat')
        q = a + .50                                                               # metronome
        g.poly([(q - .06, d + .34, top), (q + .06, d + .34, top), (q + .028, d + .36, top + .22), (q - .028, d + .36, top + .22)], M)
        g.box(q - .06, q + .06, d + .35, d + .44, top, top + .10, M)
        g.poly([(q - .042, d + .335, top + .03), (q + .042, d + .335, top + .03), (q + .022, d + .352, top + .20), (q - .022, d + .352, top + .20)], flat('#e8d8a8', .6))
        with grab() as o:
            e = G('metronome')
            e.rod((q, d + .325, top + .04), (q, d + .34, top + .235), .0045, steel(), 4)
            e.box(q - .012, q + .012, d + .32, d + .335, top + .14, top + .165, B)
            e.build()
        if name:
            K.sprite(name, 'sway', round(U(q), 1), round(SY(top + .04, d + .33), 1), o, amp=16, speed=6.2)
        _item(g, r.choice(['vase', 'plant', 'radio']), x + .05, d + .42, top, r)
    g.build()
    for sd in (-1, 1):
        geo.light('POINT', (x + sd * .52, d - .02, 1.24), 5, '#ffb860', .05)
    if stool:
        g, y1 = G('piano stool'), d - .42
        g.lathe([(.17, .50), (.185, .52), (.18, .56), (.10, .575), (0, .57)], x - .1, y1, 0, _m('#8a2f34', .5, .3, .3), 20)
        g.lathe([(.03, .10), (.022, .30), (.03, .50)], x - .1, y1, 0, M, 9)
        for i in range(3):
            t = -1.2 + i * 2.094
            g.tube([(x - .1, y1, .20), (x - .1 + .16 * math.cos(t), y1 + .16 * math.sin(t), .12), (x - .1 + .21 * math.cos(t), y1 + .21 * math.sin(t), .015)], .018, M, 6)
        g.build()


def plant(K, u, y=None, kind='rubber', h=1.5, pot_=None, z=0., sign=None):
    """large plant in a pot on the floor. kind: rubber (big dark leaves), palm, fern, monstera, cactus (in a hat), dead (with a card: GET WELL SOON); sign = words on a little stick"""
    r, g, x = R(), G('plant'), X(u)
    d = (D(y) + .20) if y is not None else -.34
    if pot_ == 'tin':
        g.box(x - .17, x + .17, d - .17, d + .17, z, z + .36, _m('#c8a83a', .4, .5, .5))
        g.box(x - .12, x + .12, d - .176, d - .17, z + .10, z + .28, _m('#a8342e', .4, .4, .4))
        t = z + .34
    else:
        g.lathe([(.13, 0), (.17, .24), (.19, .245), (.195, .31), (.165, .31), (0, .28)], x, d, z, _m(pot_, .5, .3, .5) if pot_ else pot(), 18)
        g.lathe([(.19, 0), (.21, .025), (0, .02)], x, d, z, _m(pot_, .5, .3, .5) if pot_ else pot(), 18)
        t = z + .28
    g.lathe([(.16, 0), (0, .01)], x, d, t, flat('#3a2a24', .95), 12)

    def blade(p, q, w, m, droop=0., n=5):
        """leaf from p to q (points), w wide"""
        ax = np.array(q) - np.array(p)
        ln = float(np.linalg.norm(ax)) or .01
        side = np.cross(ax / ln, (0, -1, .25))
        side = side / (np.linalg.norm(side) or 1)
        for i in range(n):
            a, b = i / n, (i + 1) / n
            wa, wb = w * math.sin(math.pi * (.06 + .94 * a)) ** .8, w * max(0, math.sin(math.pi * (.06 + .94 * b))) ** .8
            pa, pb = np.array(p) + ax * a + (0, 0, -droop * a * a), np.array(p) + ax * b + (0, 0, -droop * b * b)
            g.poly([tuple(pa - side * wa), tuple(pa + side * wa), tuple(pb + side * wb), tuple(pb - side * wb)], m)
    if kind in ('rubber', 'monstera'):
        L = [leaf('#2f6a40', '#3f8a4a'), leaf('#3a7a44', '#58a050')]
        for k in range(3):
            a = -.10 + k * .10
            tip = (x + a * 2.2 + r.uniform(-.05, .05), d - .04, z + h * r.uniform(.72, 1.0))
            g.tube([(x + a * .4, d, t), (x + a * 1.3, d, (t + tip[2]) / 2), tip], [.018, .015, .010], wood('#6a5a3a', along='z'), 6)
            n = 7 if kind == 'rubber' else 5
            for i in range(n):
                q = (i + 1) / n
                p = (x + a * .4 + (tip[0] - x - a * .4) * q, d - .01, t + (tip[2] - t) * q)
                an = i * 2.4 + k + r.uniform(-.4, .4)
                ln = r.uniform(.24, .34) * (1.15 if kind == 'monstera' else 1)
                e = (p[0] + ln * math.cos(an), p[1] - abs(ln * .6 * math.sin(an)), p[2] + ln * r.uniform(.05, .55))
                blade(p, e, .070 if kind == 'rubber' else .12, r.choice(L), .06)
    elif kind == 'palm':
        g.tube([(x, d, t), (x + .03, d, t + h * .28), (x, d, t + h * .5)], [.045, .035, .03], wood('#8a6a44', .5, .9, .5), 8)
        L = leaf('#3f8a4a', '#7ab050')
        for k in range(11):
            an = k * .571 + r.uniform(-.1, .1)
            ln, up = r.uniform(.55, .80), r.uniform(.25, .75)
            c = (x, d, t + h * .5)
            f = lambda q: (c[0] + ln * q * math.cos(an), c[1] + ln * .7 * q * math.sin(an), c[2] + up * q - .75 * q * q * ln)
            g.tube([f(i / 6) for i in range(7)], .006, flat('#5a7a3a'), 4)
            for i in range(2, 13):
                q = i / 13
                p = f(q)
                for sd in (-1, 1):
                    s_ = .20 * math.sin(math.pi * min(1, q + .12)) + .04
                    e = (p[0] + s_ * (.6 * math.cos(an) - sd * .7 * math.sin(an)), p[1] + s_ * .6 * (.6 * math.sin(an) + sd * .7 * math.cos(an)), p[2] - .10 * s_ / .2)
                    g.poly([p, (p[0] + .018, p[1], p[2] - .012), e], L)
    elif kind == 'fern':
        L = leaf('#4a9a4a', '#8ac060')
        for k in range(22):
            an, ln = r.uniform(0, 6.28), r.uniform(.28, .50) * h / 1.2
            e = (x + ln * math.cos(an), d + ln * .6 * math.sin(an), t + r.uniform(.05, .35))
            blade((x, d, t), e, .035, L, r.uniform(.05, .28), 6)
    elif kind == 'cactus':
        m = _m('#4a8a56', .7, .1, .3)
        for pts, q in (([(x, d, t), (x, d, t + h * .75)], .085), ([(x + .06, d, t + h * .28), (x + .22, d, t + h * .32), (x + .24, d, t + h * .56)], .05), ([(x - .06, d, t + h * .40), (x - .20, d, t + h * .43), (x - .21, d, t + h * .60)], .045)):
            g.tube(pts, q, m, 12)
            g.ball(*pts[-1], q * 1.01, m, 11)
        zz = t + h * .75 + .06
        g.lathe([(.20, -.01), (.21, .0), (.10, .012), (.095, .10), (.06, .12), (0, .11)], x, d, zz, flat('#e0c080', .9), 18)
        g.lathe([(.101, .014), (.099, .036)], x, d, zz, flat('#c8342e'), 18)
        g.ball(x, d, t + h * .75, .03, flat('#e85a8a'), 6)
    else:
        for k in range(6):
            an = k * 1.05
            pts = [(x, d, t)] + [(x + q * .28 * math.cos(an) + r.uniform(-.03, .03), d + q * .12 * math.sin(an), t + q * h * .55 - max(0, q - .6) * .5) for q in (.35, .7, 1.)]
            g.tube(pts, [.010, .008, .006, .004], flat('#7a5a3c', .9), 4)
            blade(pts[-1], (pts[-1][0] + .05, pts[-1][1], pts[-1][2] - .14), .025, flat('#a87a3a', .9), 0)
        for k in range(5):
            floor_ = (x + r.uniform(-.35, .35), d - r.uniform(.15, .3), z + .006)
            g.poly([floor_, (floor_[0] + .09, floor_[1] + .02, z + .012), (floor_[0] + .05, floor_[1] + .08, z + .007)], flat('#a87a3a', .9))
        sign = sign or 'GET WELL|SOON'
    if sign:
        q, L = x + .10, sign.split('|')
        g.rod((q, d - .10, t - .02), (q, d - .13, t + .22), .008, wood('#c8a070', along='z'), 4)
        ww = max(.26, max(len(k) for k in L) * .042 + .06)
        g.box(q - ww / 2, q + ww / 2, d - .145, d - .135, t + .16, t + .20 + .085 * len(L), flat('#f4ecd8', .8))
        for i, k in enumerate(L):
            text(k, q, t + .16 + .085 * (len(L) - i) - .02, .065, flat('#a8342e'), 'PermanentMarker-Regular.ttf', y=d - .148, ext=.001, bev=0., width=min(ww - .05, len(k) * .045), name='sign sharp flat')
    g.build()


def bucket(K, u, y=None, c='#8a98a0', drip=True, top=30, ring=True):
    """bucket under a leak in the roof: water falls from screen line `top` and lands in it (drops in the game); ring = the puddle that proves it was moved"""
    g, x, d = G('bucket'), X(u), _at(y, .32, .5) + .16
    m = _m(c, .35, .4, .5, metal=.4)
    g.lathe([(.11, 0), (.155, .28), (.16, .29), (.145, .28), (.11, .03), (0, .03)], x, d, 0, m, 20)
    g.lathe([(.133, .20), (0, .201)], x, d, 0, flat('#5a8aa0', .05, .8), 18)
    g.tube([(x - .155, d, .27), (x - .12, d - .16, .16), (x + .08, d - .19, .13), (x + .155, d, .27)], .008, steel(), 5)
    g.build()
    if ring:
        p = G('puddle noink flat')
        p.lathe([(.30, .003), (0, .004)], x + .22, d - .16, 0, _damp(), 22)
        p.v[:] = [(x + .22 + (a - x - .22) * 1.3, d - .16 + (b - d + .16) * 1.1, q) for a, b, q in p.v]
        p.build()
    if drip:
        K.add_ambient('drip', u, top, fall=round(SY(.22, d) - top, 1), rate=.7)


@cached
def _damp():
    s = Sh('damp')
    return s.pbr(lin('#2a2c38'), .06, alpha=.42, spec=.7)


def mop(K, u, y=None, words='WET FLOOR', c='#e0b030'):
    """mop in its wringer bucket on wheels, with a folding sign that has been run over"""
    g, x, dp = G('mop bucket'), X(u), .36
    d = _at(y, dp, .12)
    m = _m(c, .4, .4, .5)
    g.prism([(d, .06), (d + dp, .06), (d + dp + .03, .40), (d - .03, .40)], x - .22, x + .20, m)
    g.box(x - .20, x + .18, d + .0, d + dp, .34, .345, flat('#7a8a8a', .1))
    g.box(x + .02, x + .20, d - .02, d + dp + .02, .40, .54, _m(shade(c, -.15), .4, .4, .5))
    for a in (-.17, .15):
        g.lathe([(.034, -.012), (.034, .012), (0, .012)], x + a, d + .03, .034, rubber(), 9, 'x')
    e = (x + .16, -.03, 1.52)
    g.rod((x - .06, d + .16, .36), e, .014, wood('#c89a60', .7, .5, .4, along='z'), 7)
    for i in range(16):
        t = i * .4
        g.tube([(x - .06, d + .16, .50), (x - .06 + .07 * math.cos(t), d + .16 + .06 * math.sin(t), .44), (x - .06 + .10 * math.cos(t), d + .16 + .09 * math.sin(t), .30)], .012, flat('#c8c0b0', .95), 4)
    if words:
        a, b, s_ = x + .62, d + .06, .02
        for f in (0, 1):
            g.poly([(a - .16, b + f * .24, 0), (a + .16 - f * .02, b + f * .24, 0), (a + .13, b + .12, .58), (a - .11, b + .12, .58)] if not f else [(a + .16, b + .24, 0), (a - .16, b + .24, 0), (a - .11, b + .125, .58), (a + .13, b + .125, .58)], _m('#f0c020', .4, .3, .5))
        for i, t in enumerate(words.split(' ')[:2]):
            o = text(t, a + .01, .36 - i * .13, .10, flat('#2a2028'), 'BebasNeue-Regular.ttf', y=b + .07 - i * .028, ext=.001, bev=0., width=.21, name='sign sharp flat')
            o.rotation_euler[0] -= .20
    g.build()


def stepladder(K, u, y=None, h=1.7, c='#c89a5a', paint_='#4a9aa8'):
    """step ladder with a paint tin on top and a brush across it; the job has been waiting for a while"""
    g, x, d = G('step ladder'), X(u), _at(y, .80)
    M = wood(c, .6, .7, .5, along='z')
    for sd in (-1, 1):
        g.slab([(x + sd * .24 - .025, 0), (x + sd * .24 + .025, 0), (x + sd * .16 + .025, h), (x + sd * .16 - .025, h)], d, d + .03, M)
        g.rod((x + sd * .22, d + .78, 0), (x + sd * .15, d + .10, h - .06), .018, M, 5)
    n = int(h / .28)
    for i in range(1, n + 1):
        z = i * h / (n + .4)
        k = .24 - .08 * z / h
        g.box(x - k, x + k, d - .02, d + .11, z - .025, z, wood(c, .6, .7, .5))
    g.box(x - .20, x + .20, d - .04, d + .22, h - .03, h, wood(c, .6, .7, .5))
    for i in range(7):                                                            # drips
        g.ball(x - .1 + .05 * i, d - .022, (i % n + 1) * h / (n + .4) - .005, .014, flat(paint_, .3), 6, .008)
    g.lathe([(.085, 0), (.085, .18), (.09, .185), (.078, .18), (0, .16)], x - .04, d + .10, h, flat('#b0b4bc', .3), 16)
    g.lathe([(.087, .11), (.088, .185)], x - .04, d + .10, h, flat(paint_, .3), 16)
    g.slab([(x - .10, h + .10), (x - .075, h + .06), (x - .06, h + .185), (x - .09, h + .185)], d + .008, d + .013, flat(paint_, .3))
    g.box(x - .13, x + .12, d + .08, d + .105, h + .188, h + .20, wood('#a86a3a'))
    g.box(x + .08, x + .15, d + .07, d + .115, h + .185, h + .205, steel())
    g.build()


def spiral(K, u, y=None, r=.78, d=-1.0, c='#37505a', tread=None, start=-1.2, flip=False, power=50, lit='#ffd9a0'):
    """iron spiral stair (r = its radius, d = depth of the pole in metres): wedge treads, a ribbon under them, balusters and a turning rail;
    from the floor to line y, where a gallery or a landing begins, or with None up out of the picture"""
    g, x, s_ = G('spiral stair'), X(u), -1 if flip else 1
    m, T = _m(c, .4, .45, .5, under='#8a5a3a'), _m(tread, .5, .4, .5) if tread else wood('#9a683e', .55, .5, .5)
    zt = Z(TOP, d) + .5 if y is None else Z(y, d)
    n = max(5, round(zt / .21))
    rise, da = zt / n, rad(25)
    P = lambda q, t, z: (x + s_ * q * math.cos(t), d + q * math.sin(t), z)
    g.rod((x, d, 0), (x, d, zt + (.95 if y is not None else 0)), .055, m, 12)
    g.lathe([(.16, 0), (.16, .03), (.06, .06)], x, d, 0, m, 18)
    if y is not None:
        g.ball(x, d, zt + 1.02, .085, brass(), 12)
    for i in range(n):
        t0, t1, z = start + i * da, start + (i + 1.12) * da, (i + 1) * rise
        ang = [t0 + (t1 - t0) * k / 4 for k in range(5)]
        top = [P(.05, ang[0], z)] + [P(r, a, z) for a in ang] + [P(.05, ang[4], z)]
        low = [(p, q, w - .035) for p, q, w in top]
        g.poly(top[::s_], T)
        g.poly(low[::-s_], m)
        for a, b, e, f in zip(top, top[1:] + top[:1], low, low[1:] + low[:1]):
            g.poly([e, f, b, a][::s_], T)
        g.lathe([(.075, z - .06), (.085, z - .03), (.075, z)], x, d, 0, m, 10)
        for k in (.12, .62):
            t = t0 + k * da
            g.rod(P(r - .025, t, z), P(r - .025, t, z + .90 + k * rise), .010, m, 5)
    k = n * 4
    A = lambda v: start + v * n * da
    g.sheet(lambda p, v: P(r + .004, A(p), p * zt + rise * .55 - .17 + .15 * v), k, 1, m)          # the ribbon that carries the treads
    g.tube([P(r - .025, A(i / k), i / k * zt + rise + .90) for i in range(k + 1)], .022, wood('#5a3420', .6, .35, .3), 7)
    e = P(r - .025, start, 0)
    g.lathe([(.05, 0), (.03, .08), (.03, 1.0), (.045, 1.04)], e[0], e[1], 0, m, 10)
    g.ball(e[0], e[1], rise + .98, .055, brass(), 10)
    g.build()
    if power:
        geo.aim(geo.light('SPOT', (x + .3, d - 1.6, min(zt, 6.) + .8), power * 3, lit, .15, spot=70), (x, d, 1.5))
    return zt


# ================================================================================================= contact sheets
def _unhide(K):
    """things that move are separate pictures in the game: show them on the sheet"""
    for q in K.sprites:
        for o in q['objects']:
            o.hide_render = False


def _sheet(mood, foot=196., **k):
    """marks a function as contact sheet with its own light"""
    def deco(fn):
        def run(K):
            fn(K)
            _unhide(K)
        run.__name__, run.__doc__, run.foot, run.look = fn.__name__, fn.__doc__, foot, LOOKS[mood]
        run.light = lambda K: light(K, mood, **k)
        return run
    return deco


@_sheet('warm')
def sheet_parlour(K):
    """warm: a small restaurant in the evening"""
    r = Room(K, wall=paper('#a4ccb0', '#8cb898', 'damask'), dado='panel', dado_c='#8a2c30', rail='shelf')
    r.window(82, 56, 104, 64, 'street_dusk', style='shop', cols=2, blind=.22, label="DOT'S|OPEN ALL NIGHT", radiator_=True, sill='cat', name='w1')
    r.opening(196, 310, 70, 126, 'kitchen', name='pass', who='townc')
    r.door(404, style='swing', color='#8a2c30', sign='KITCHEN')
    r.vault(44)
    r.done()
    floor(K, lino(), border='#6a3a34')
    doormat(K)
    rug(K, 470, 268, 150, 34)
    telephone(K, 158, 138)
    frames(K, 326, 382, 118, 156, size=(.30, .46), lamp=True)
    clock(K, 404, 86, .26, label='EAT NOW')
    noticeboard(K, 478, 137, 1.5, .95)
    cabinet(K, 574, w=1.3, style='dresser', c='#7a4228')
    calendar(K, 440, 142, .34)
    pendant(K, 196, 88, style='dome')
    pendant(K, 330, 88, style='dome', name='p2')
    globe(K, 474, 78, n=3)
    fan(K, 262, 26)
    sconce(K, 620, 128)
    table(K, 474, 228, cloth_='#c8453a', set_='dinner')
    table(K, 540, 226, .8, 'diner', set_='coffee', seat='kitchen')
    bench(K, 252, None, 2.6, 'pew', words='WAIT TO BE SAT AT')
    plant(K, 28, None, 'rubber')
    umbrellas(K, 356)
    chair(K, 132, 214, 'kitchen', turn=30)
    person('towna', X(150), D(240))
    person('townb', X(390), D(300))


@_sheet('warm', wall=1.35, high=1.4)
def sheet_hall(K):
    """warm: the hall of a boxing club that is also a ballroom and a polling station"""
    r = Room(K, wall=brick('#a85a44', '#8a4a3a'), dado='paint', dado_c='#3a6a62', rail='steel', rail_y=106, post='column', trim='#7a4a3a')
    r.transoms(30, 92, 4, view_='yard_dusk', name='tr')
    r.door(268, style='double', w=1.7, color='#3a6a62', sign='BATHS')
    r.stairs(516, 636, 104, runner='#a8342e', sign='OFFICE')
    r.truss(18, hoist=None)
    r.pillar(200)
    r.done()
    floor(K, boards('#b07c48', gloss=.22, worn=.12), path=None)
    courtlines(K)
    lockers(K, 72, n=6, open_=2)
    glasscase(K, 156, kind='trophies', sign='OUR LOSSES ARE LONGER')
    piano(K, 374, name='tick')
    frames(K, 318, 430, 114, 144, ('team', 'band', 'opening', 'wedding', 'crew', 'dog'), lamp=True)
    clock(K, 319, 74, .34, (7, 52), 'station')
    lightbox(K, 268, 118, 'EXIT', arrow='left')
    chair(K, 462, style='folded')
    firstaid(K, 472, 126, open_=True)
    extinguisher(K, 306, 160)
    pennant(K, 118, 27, 97, 'CITY|CHAMPIONS|1954')
    pennant(K, 452, 27, 97, 'NOBODY|FIGHTS|ALONE', '#2f5a7a', tail='point', name='pen')
    pendant(K, 374, 84, style='cage', d=-2.4)
    pendant(K, 90, 62, style='cage', d=-2.4)
    bench(K, 120, 228, 2.2, 'gym', things=True)
    person('towna', X(214), D(240))
    person('townb', X(430), D(300))


@_sheet('cool')
def sheet_works(K):
    """cool: canteen and workshop of a yard, strip lights and a stove"""
    r = Room(K, wall=blocks(lower='#5a8078', stripe='#e0c87a'), dado=None, rail='pipe', rail_y=108, post='pipes', trim='#4a565c')
    r.window(74, 40, 84, 58, 'yard_dusk', style='steel', cols=4, rows=3, wire=True, radiator_=True, sill=None, name='sun')
    r.opening(300, 392, 92, None, 'workshop', name='wl')
    r.door(556, w=2.3, h=2.5, style='roller', color='#8a8e94', sign='BAY 9')
    r.truss(12, hoist=352)
    r.ducts(64, u0=146, drops=[186, 440, 560], name='leak')
    r.done()
    floor(K, terrazzo(), border='#5a6a68', path=((86, 372), (200, 300), (346, 214)), wear_c='#d8e0d0')
    stove(K, 216, 214, pipe=(0, 40), name='st')
    coats(K, 150, 138, 1.4, ('helmet', 'jacket', 'helmet', 'coat', 'brolly', 'scarf'), label='ORDINARY HEROES')
    fusebox(K, 424, 134, name='fuse')
    sink(K, 470, None, 'trough')
    rack(K, 624, w=1.2, style='steel', kind=('boxes', 'works', 'works', 'boxes'))
    noticeboard(K, 258, 138, 1.2, .9, 'LOCAL 9')
    tubelight(K, 120, 92, name='t1')
    tubelight(K, 330, 84, dead=True)
    tubelight(K, 500, 92)
    table(K, 116, 230, 2.1, 'trestle', set_='cards', chairs='none')
    bench(K, 116, 246, 2.1, 'gym', things=False)
    crates(K, 424, 216, 2)
    bucket(K, 268, 230)
    mop(K, 512, 226)
    person('towna', X(330), D(246))
    person('townb', X(600), D(290))


@_sheet('night')
def sheet_night(K):
    """night: a radio station above an arcade"""
    r = Room(K, wall=paper('#7a4e9a', '#9a68b4', 'trellis'), dado='panel', dado_c='#4a3a7a', rail='wood', rail_y=110, post='pilaster', trim='#54387a')
    r.window(70, 36, 92, 68, 'neon_night', style='shop', name='rain', curtains='short', cc='#c84a8a')
    r.opening(248, 356, 74, 126, 'booth', glazed=3, name='air', who='townd')
    r.door(404, style='restroom', color='#6a4a9a', sign='RESTROOM', gap=.03)
    r.ducts(20, c='#2a2440', stars=True, drops=[150, 300, 560], lagged=False)
    r.done()
    floor(K, carpet('#34205c', kind='confetti'), path=None)
    rug(K, 296, 282, 124, 62, 'record', '#1c1824', '#e85a6a', '#f0c850')
    sofa(K, 168, None, 2.1, '#d8584a', 'modern')
    floor_lamp(K, 112, None, 'arc', flip=False)
    television(K, 214, 100, .74, 'boxing', name='tv')
    spiral(K, 480, None)
    mirrorball(K, 196, 54, name='mb')
    string_lights(K, [(372, 92), (440, 86), (520, 94), (600, 84), (640, 92)], name='sl')
    beads(K, 536, 580, 104, 186, name='bd')
    lightbox(K, 302, 60, 'ON AIR', name='oa', pattern='slow')
    pendant(K, 390, 92, style='stained')
    shelf(K, 608, 150, 1.1, 'curios', 2)
    plant(K, 606, None, 'monstera')
    person('towna', X(250), D(240))
    person('townb', X(420), D(300))


@_sheet('warm', high=1.2)
def sheet_loft(K):
    """warm, storm outside: a second-hand bookshop in a boat shed"""
    r = Room(K, wall=boards('#8a6248', w=.2), dado='planks', dado_c='#6a4632', rail='beam', rail_y=112, post='timber', trim='#6a4630')
    r.window(80, 40, 92, 56, 'storm', style='grid', cols=3, rows=2, blind=.3, crooked=.2, name='w', sill=['bottle', 'radio'])
    r.door(176, style='bolted', color='#8a7058')
    r.gallery(98, 230, 610, 34, name='gal')
    r.opening(506, 596, 98, None, 'stock', name='stock')
    r.truss(14, 'timber')
    r.done()
    floor(K, boards('#8a6a52', worn=.6))
    rug(K, 330, 262, 190, 50, 'persian')
    rack(K, 262, w=1.7, h=2.3, style='bookcase', kind='books')
    rack(K, 326, w=1.7, h=2.3, style='bookcase', kind=('books', 'books', 'curios', 'books'))
    tallclock(K, 380, name='tc')
    picture(K, 440, 142, 1.7)
    armchair(K, 440, 222, '#4a7a5a', 'wing')
    floor_lamp(K, 474, 222, 'reading', name='fl')
    umbrellas(K, 140)
    sacks(K, 46, None, 3, 'SALT|50 LB', cat_=True)
    lantern(K, 212, 66, d=-1.6, name='l1')
    pendant(K, 330, 116, d=-2.6, style='cage')
    pendant(K, 476, 112, d=-2.6, style='bell')
    sconce(K, 484, 134, 'bulkhead')
    barrel(K, 560, 226, top='checkers')
    stack(K, 624)
    person('towna', X(300), D(240))
    person('townb', X(520), D(300))


@_sheet('warm')
def sheet_teahouse(K):
    """warm, daylight on the canal: a noodle kitchen under a roof"""
    r = Room(K, wall=paper('#e0b878', '#d0a060', 'dots'), dado='bead', dado_c='#a83a30', rail='wood', rail_y=72, post='timber', trim='#7a3a2c')
    r.window(80, 74, 76, 76, 'canal_day', style='round', name='sun')
    r.opening(200, 300, 80, 134, 'kitchen', name='k')
    r.door(430, style='sliding', w=1.8, color='#8a4a34', sign='No. 4')
    r.opening(500, 548, 100, None, 'corridor')
    r.attic(62, view_='canal_day', lights=((.30, 2.6), (.76, 2.6)), name='roof')
    r.done()
    floor(K, boards('#6a4030', gloss=.3))
    beads(K, 500, 548, 100, 186, colors=('#2f4a7a',), style='cloth', words='TEA', name='cl')
    for i, (u, y, s_, c) in enumerate(((150, 92, 'round', '#e0402c'), (184, 110, 'long', '#e8a83a'), (330, 88, 'round', '#e0402c'), (364, 104, 'flat', '#e8a83a'))):
        lantern(K, u, y, shape=s_, c=c, name=f'l{i}')
    stove(K, 354, None, None, 'range', name='r')
    sink(K, 598, None, 'kitchen')
    cabinet(K, 158, w=.9, style='drawers', things='china')
    barrel(K, 40, None, top='apples')
    sacks(K, 86, None, 4)
    plant(K, 480, None, 'palm')
    bunting(K, [(372, 78), (470, 72), (560, 80), (640, 70)], name='bu')
    table(K, 250, 228, .8, 'round', set_='coffee', seat='stool')
    rug(K, 250, 262, 130, 30, 'runner', '#7a3a2c', '#d8a860', '#3a4a5a')
    person('towna', X(404), D(240))
    person('townb', X(120), D(300))


@_sheet('cool', foot=214.)
def sheet_office(K):
    """cool: the site office of people who should not be there (wall foot at 214)"""
    r = Room(K, wall=paint('#b8bfa6', .7, .35, .8), dado='paint', dado_c='#6a7a64', dado_y=176, rail='plaster', rail_y=112, post='pilaster', trim='#7a7058')
    r.opening(86, 252, 96, 160, 'office', glazed=4, sign='HOLDING', name='o', ledge=False)
    r.door(330, style='steel', color='#5f7078', sign='MAIN FLOOR', name='md')
    r.door(566, style='panel', color='#7a5a3a', sign='SITE MANAGER')
    r.window(462, 120, 70, 48, 'airshaft', style='sash', blind=.5, sill='dead')
    r.transoms(38, 84, 5, view_='airshaft', style='steel')
    r.ducts(18, c='#8a9080', drops=[260, 420])
    r.done()
    floor(K, lino('#b0b096', '#8a8c78', diag=True))
    blinds(K, 88, 250, 98, 158, .5, panes=4)
    tubelight(K, 170, 84, name='t1')
    tubelight(K, 440, 84)
    watercooler(K, 292, name='wc', fish=True)
    fusebox(K, 394, 150)
    clock(K, 330, 98, .22, (5, 1), 'sunburst')
    noticeboard(K, 526, 148, .7, .9)
    cabinet(K, 626, w=.9, style='cupboard', c='#6a7a70')
    radiator(K, 470, 1.2, .62)
    bench(K, 126, None, 1.9, 'pew')
    armchair(K, 206, None, '#a86a3a', 'club')
    hangsign(K, 610, 74, 'STAIRS', arrow='right', name='hs')
    plant(K, 420, None, 'dead')
    person('towna', X(250), D(240))
    person('townb', X(520), D(300))
