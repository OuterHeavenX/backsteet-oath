"""Building fronts: walls, windows with rooms behind them, doors, shop fronts, signs, awnings, fire escapes, roofs, pipes.

    f = Face(620, 840, 54, brick())            # x 620..840, roof line at screen y 54, standing on the pavement line
    f.windows([649, 703, 757], 72, 17, 27)     # a row: centres, top line, width, height (units)
    f.door(790, style='panel', color='#7a2a30')
    s = f.shop(640, 760, 134, 206)             # glass front; s is the room behind it (see Shop)
    f.cornice(); f.pipe(622); f.ac(672, 104)
    f.done()

x and y are screen units on that wall; sizes named in metres say so. Everything random uses K.rng, so a room always
comes out the same.
"""
import math
import random

import bpy

from scn import core, geo
from scn import shade as _shade
from scn.all import *
from . import art2d

BLACK = '#1c1a22'


def R():
    return core.K.rng


class aside:
    """for new pieces in the middle of an old set: they get dice, material numbers and materials of their own, so that whatever is built after them stays
    exactly as it was and `--redo auto` draws only the new pieces (seed 1..99)"""
    def __init__(s, seed):
        s.seed = seed

    def __enter__(s):
        s.old, s.idx, s.made = core.K.rng, _shade.Sh.idx, dict(_shade._cache)
        core.K.rng, _shade.Sh.idx = random.Random(s.seed), 20000 + s.seed * 100
        return core.K.rng

    def __exit__(s, *a):
        core.K.rng, _shade.Sh.idx = s.old, s.idx
        _shade._cache.clear()
        _shade._cache.update(s.made)


def pot():
    return paint('#a85a3c', .7, .3, .5)


def rubber():
    return flat('#1c1a20', .8)


def curtain(g, x0, x1, z0, z1, y, mat, folds=7, amp=.035):
    """hanging cloth with folds, flat towards the viewer"""
    n = folds * 4
    g.sheet(lambda u, v: (x0 + (x1 - x0) * u, y + amp * math.sin(u * folds * 6.283) * (.5 + .5 * (1 - v)), z0 + (z1 - z0) * v), n, 1, mat)


def pottery(g, x, y, z, size=.1, plant='bush', mat=None):
    """flower pot; plant = bush, fern, cactus, flowers, dead"""
    r = R()
    g.lathe([(0, 0), (size * .7, 0), (size, size * 1.5), (size * 1.1, size * 1.5), (size * 1.1, size * 1.8), (size * .9, size * 1.8), (0, size * 1.6)], x, y, z, mat or pot(), 12)
    t = z + size * 1.7
    if plant == 'cactus':
        m = flat('#4a8a56')
        g.tube([(x, y, t), (x, y, t + size * 3)], size * .45, m, 8)
        g.tube([(x, y, t + size * 1.2), (x + size * .9, y, t + size * 1.4), (x + size * .9, y, t + size * 2.4)], size * .28, m, 6)
    elif plant == 'dead':
        for _ in range(5):
            g.tube([(x, y, t), (x + r.uniform(-1, 1) * size, y, t + size * r.uniform(1.5, 3))], .006, flat('#6a5040'), 4)
    else:
        big = 14 if plant == 'fern' else 22
        g.leaves(x, y, t, size * (1.9 if plant == 'fern' else 1.4), size * (1.4 if plant == 'fern' else 2.6), leaf(), big, size * (1.2 if plant == 'fern' else .8))
        if plant == 'flowers':
            c = flat(r.choice(['#e85a6a', '#f0c040', '#e8e0f0', '#d868b0', '#f08040']))
            for _ in range(7):
                g.ball(x + r.uniform(-1.3, 1.3) * size, y - size * .6, t + size * r.uniform(1., 2.8), size * .28, c, 6)


# ================================================================================================= rooms behind glass
class Shop:
    """the room behind a glass front: x0..x1, z0 (floor) .. z1 (ceiling), y0 (glass) .. y1 (back wall), all in metres"""

    def __init__(s, g, x0, x1, z1, depth, wall='#d8c0a0', floor=None, ceil=None, side=.12, y0=.3, z0=0., back=None):
        s.g, s.x0, s.x1, s.z0, s.z1, s.y0, s.y1 = g, x0 - side, x1 + side, z0, z1, y0, y0 + depth
        w = wall if not isinstance(wall, str) else flat(wall, .85)
        g.box(s.x0, s.x1, y0, s.y1, z0 - .1, z0, floor or wood('#7a5236'))
        g.box(s.x0 - .1, s.x1 + .1, s.y1, s.y1 + .1, z0, z1, back or w)
        g.box(s.x0 - .1, s.x0, y0, s.y1, z0, z1, w)
        g.box(s.x1, s.x1 + .1, y0, s.y1, z0, z1, w)
        g.box(s.x0 - .1, s.x1 + .1, y0, s.y1 + .1, z1, z1 + .1, ceil or flat('#d8ccb8', .9))
        s.w, s.depth = s.x1 - s.x0, depth

    def lamps(s, power=170, color='#ffd09a', n=None, size=1.1, y=None):
        """invisible ceiling panels that light the room"""
        n, power = n or max(1, round(s.w / 2.2)), power * (.03 if core.K.asleep else 1)
        for i in range(n):
            geo.light('AREA', (s.x0 + s.w * (i + .5) / n, y if y is not None else s.y0 + s.depth * .45, s.z1 - .06), power, color, size, (0, 0, 0))
        return s

    def fill(s, power=70, color='#fff0dc', tilt=62):
        """unseen soft light from just behind the glass: shows the fronts of machines, counters and people"""
        n, power = max(1, round(s.w / 3.)), power * (.05 if core.K.asleep else 1)
        for i in range(n):
            geo.light('AREA', (s.x0 + s.w * (i + .5) / n, s.y0 + .12, s.z1 - .30), power, color, s.w / n * .9, (math.radians(tilt), 0, 0), .35)
        return s

    def tubes(s, n=3, power=190, color='#d8f2ff', y=None, length=1.2):
        """visible fluorescent tubes"""
        yy = y if y is not None else s.y0 + s.depth * .4
        for i in range(n):
            x = s.x0 + s.w * (i + .5) / n
            s.g.box(x - length / 2 - .05, x + length / 2 + .05, yy - .07, yy + .07, s.z1 - .10, s.z1 - .02, flat('#d8d8d8'))
            s.g.tube([(x - length / 2, yy, s.z1 - .13), (x + length / 2, yy, s.z1 - .13)], .025, emit(color, 18, 5), 8)
            geo.light('AREA', (x, yy, s.z1 - .18), power, color, length, (0, 0, 0), .3)
        return s

    def pendants(s, xs, y, drop=.6, power=60, color='#ffc680', shade_='#c5302c'):
        for x in xs:
            s.g.tube([(x, y, s.z1), (x, y, s.z1 - drop)], .01, rubber(), 5)
            s.g.lathe([(.03, .22), (.06, .2), (.2, .02), (.21, 0), (.18, 0)], x, y, s.z1 - drop - .2, paint(shade_, .3, .1, .2), 18)
            s.g.ball(x, y, s.z1 - drop - .17, .07, emit('#ffdca0', 26, 5) if not core.K.asleep else flat('#b8a888', .3), 10)
            if not core.K.asleep:
                geo.light('POINT', (x, y, s.z1 - drop - .3), power, color, .08)
        return s

    def shelf(s, x0, x1, z, depth=.3, mat=None):
        s.g.box(x0, x1, s.y1 - depth, s.y1 - .01, z - .035, z, mat or wood('#8a6040'))

    def goods(s, x0, x1, z, y=None, colors=('#c84a3a', '#e8d8b0', '#4a7a6a', '#d89a3a', '#5a6aa8'), kind='jar', h=(.14, .26), gap=.03):
        """a row of small things on a shelf: jar, box, book, bottle"""
        r, x = R(), x0 + .05
        y = s.y1 - .17 if y is None else y
        while x < x1 - .05:
            hh = r.uniform(*h)
            m = flat(r.choice(colors), .5)
            if kind == 'book':
                w = r.uniform(.025, .06)
                s.g.box(x, x + w, y - .09, y + .09, z, z + hh, m)
            elif kind == 'box':
                w = r.uniform(.12, .24)
                s.g.box(x, x + w, y - .1, y + .1, z, z + hh, m)
            elif kind == 'bottle':
                w = .08
                s.g.lathe([(.035, 0), (.04, hh * .6), (.014, hh * .75), (.014, hh), (0, hh)], x + .04, y, z, m, 8)
            else:
                w = .11
                s.g.lathe([(.05, 0), (.052, hh * .8), (.045, hh * .85), (.045, hh), (0, hh)], x + .055, y, z, m, 10)
            x += w + (gap * r.uniform(.3, 1.6) if kind != 'book' else r.choice([0, 0, 0, .004, .05]))


def den(g, x, hw, z0, z1, d, fill, lit, color, tone=None, power=70):
    """the shallow room behind an upstairs window"""
    r = R()
    dp = 1.15
    ya, yb = d + .16, d + dp
    if not lit and fill not in ('person',):
        g.quad(x - hw - .05, x + hw + .05, z0 - .05, z1 + .05, d + .42, flat('#241f33', .9))
    else:
        c = tone or r.choice(['#e0b078', '#d8a088', '#d8c090', '#b8c0c0', '#e0a890', '#d8b878', '#c8a8a0'])
        w = roomwall(c, color, 2.6 if lit else .5, z0, z1)
        g.box(x - hw - .3, x + hw + .3, yb, yb + .05, z0 - .4, z1 + .2, w)
        g.box(x - hw - .35, x - hw - .3, ya, yb, z0 - .4, z1 + .2, w)
        g.box(x + hw + .3, x + hw + .35, ya, yb, z0 - .4, z1 + .2, w)
        g.box(x - hw - .3, x + hw + .3, ya, yb, z1 + .2, z1 + .25, flat('#c8b8a0', .9))
        if r.random() < .5:                                           # a picture on the wall
            px = x + r.uniform(-.5, .5) * hw
            g.box(px - .13, px + .13, yb - .02, yb, z0 + (z1 - z0) * .45, z0 + (z1 - z0) * .75, flat(r.choice(['#4a6a8a', '#8a4a3a', '#5a7a4a']), .6))
        if lit:
            geo.light('POINT', (x + r.uniform(-.1, .1), d + .75, z1 - .35), power, color, .12)


# ================================================================================================= a front
class Face:
    def __init__(s, u0, u1, top, mat=None, d=0., thick=.30, base=0., trim=None, frame='#e9e4da', name='face'):
        """d = metres behind the pavement line; base = height in metres where the wall starts"""
        s.u0, s.u1, s.top, s.d, s.thick, s.base = u0, u1, top, d, thick, base
        s.mat = mat or brick()
        s.trim = trim or stone('#d2c2a8')
        s.frame = frame
        s.holes = []
        s.g = G(name)
        s.name = name

    def z(s, y):
        return Z(y, s.d)

    # ---- windows
    def win(s, u, y, w=17, h=27, style='sash', fill=None, lit=False, color='#ffb45c', cloth_='#a8483c', frame=None, head='stone', sill='stone', tone=None, power=70, who=None):
        """one window; u = centre, y = top line, w and h in units.
        style: sash, casement, steel (factory grid), arch, round, plain, boarded, bricked, shutters, broken
        fill: curtain, nets, blind, plant, lamp, tv, cat, person (who=id), fan, bare, shelf, laundry, candles or None = chance"""
        if core.K.asleep and u not in core.K.awake:                      # they sleep behind drawn curtains
            lit, fill = False, 'curtain' if fill in ('person', 'tv', 'lamp', 'candles') else fill
        g, r, d = s.g, R(), s.d
        x, hw, z1, z0 = X(u), X(w) / 2, s.z(y), s.z(y + h)
        fm = paint(frame or s.frame, .5, .3, .6, under='#8c8478')
        T = s.trim
        arch = style == 'arch'
        s.holes.append((x - hw, x + hw, z0, z1 + (hw if arch else 0)))
        if arch:                                                      # spandrels: the wall around the round head
            n = 10
            for sd in (-1, 1):
                pts = [(x + sd * hw, z1), (x + sd * hw, z1 + hw), (x, z1 + hw)] + [(x + sd * hw * math.sin(t), z1 + hw * math.cos(t)) for t in (math.pi / 2 * k / n for k in range(1, n))]
                pts = pts if sd < 0 else pts[::-1]
                g.poly([(px, d, pz) for px, pz in pts], s.mat)
            g.ring(x, 0, z1, hw, hw + .13, d - .05, d + .1, T if head == 'stone' else s.mat, 16, 0, math.pi)
            g.box(x - .07, x + .07, d - .09, d, z1 + hw - .02, z1 + hw + .20, T)
        # sill and head
        if sill == 'stone':
            g.box(x - hw - .10, x + hw + .10, d - .10, d + .10, z0 - .10, z0, T)
        elif sill == 'slim':
            g.box(x - hw - .04, x + hw + .04, d - .05, d + .10, z0 - .05, z0, T)
        if head == 'stone' and not arch:
            g.box(x - hw - .13, x + hw + .13, d - .055, d + .10, z1, z1 + .20, T)
            g.box(x - .10, x + .10, d - .085, d, z1 - .01, z1 + .23, T)
        elif head == 'soldier' and not arch:
            n = max(5, int(hw * 2 / .085))
            for i in range(n):
                a = x - hw - .06 + (2 * hw + .12) * i / n
                g.box(a + .006, a + (2 * hw + .12) / n - .006, d - .025, d + .05, z1, z1 + .26, s.mat)
        elif head == 'hood' and not arch:
            g.box(x - hw - .16, x + hw + .16, d - .20, d + .05, z1 + .16, z1 + .24, T)
            g.box(x - hw - .10, x + hw + .10, d - .06, d + .05, z1, z1 + .16, T)
            for sd in (-1, 1):
                g.box(x + sd * (hw + .07) - .05, x + sd * (hw + .07) + .05, d - .16, d, z1 - .12, z1 + .16, T)
        if style == 'bricked':
            g.box(x - hw, x + hw, d + .10, d + .2, z0, z1, brick('#8a4a40', '#74403a', grime=.9))
            s.holes[-1] = s.holes[-1]
            return
        if style == 'boarded':
            g.quad(x - hw, x + hw, z0, z1, d + .2, flat('#1c1826'))
            n = max(3, int((z1 - z0) / .24))
            for i in range(n):
                z = z0 + (z1 - z0) * (i + .5) / n
                g.slab([(x - hw - .06, z - .10 + r.uniform(-.03, .03)), (x + hw + .06, z - .10 + r.uniform(-.03, .03)), (x + hw + .06, z + .10), (x - hw - .06, z + .10)], d - .035, d + .01, wood('#9a7a56'))
            return
        zt = z1 + (hw if arch else 0)
        t = .05
        if arch:
            g.ring(x, 0, z1, hw - t, hw, d + .07, d + .15, fm, 16, 0, math.pi)
        # frame
        for a, b, c, e in ((x - hw, x - hw + t, z0, z1), (x + hw - t, x + hw, z0, z1), (x - hw, x + hw, z0, z0 + t)):
            g.box(a, b, d + .07, d + .15, c, e, fm)
        if not arch:
            g.box(x - hw, x + hw, d + .07, d + .15, z1 - t, z1, fm)
        zm = (z0 + z1) / 2
        out_ = fill == 'person' and style in ('sash', 'arch', 'shutters')      # the lower sash is up and somebody looks out
        if out_:
            zm = z0 + (z1 - z0) * .64
            g.box(x - hw, x + hw, d + .11, d + .16, z1 - .10, z1 - .06, fm)
        if style in ('sash', 'arch', 'broken', 'shutters'):
            g.box(x - hw, x + hw, d + .09, d + .14, zm - .025, zm + .025, fm)
            g.box(x - .012, x + .012, d + .10, d + .13, zm if out_ else z0, zt, fm)
        elif style == 'casement':
            g.box(x - .03, x + .03, d + .08, d + .14, z0, z1, fm)
            for q in (.33, .66):
                g.box(x - hw, x + hw, d + .10, d + .13, z0 + (z1 - z0) * q - .012, z0 + (z1 - z0) * q + .012, fm)
        elif style == 'steel':
            nx, nz = max(2, round(hw * 2 / .32)), max(2, round((z1 - z0) / .34))
            for i in range(1, nx):
                a = x - hw + 2 * hw * i / nx
                g.box(a - .012, a + .012, d + .09, d + .13, z0, z1, fm)
            for i in range(1, nz):
                a = z0 + (z1 - z0) * i / nz
                g.box(x - hw, x + hw, d + .09, d + .13, a - .012, a + .012, fm)
        gm = glass(refl=.07, dirt=.05) if lit else glass(refl=.26, dirt=.22)
        if style == 'broken':
            pts = [(x - hw, z0)] + [(x - hw + 2 * hw * k / 8, z0 + (z1 - z0) * r.uniform(.12, .55)) for k in range(9)] + [(x + hw, z0)]
            for a, b in zip(pts[1:-1], pts[2:-1]):
                g.poly([(a[0], d + .115, z0), (b[0], d + .115, z0), (b[0], d + .115, b[1]), (a[0], d + .115, a[1])], gm)
        else:
            g.quad(x - hw + .02, x + hw - .02, zm if out_ else z0, z1, d + .115, gm)
            if arch:
                g.poly([(x + (hw - .02) * math.cos(a), d + .115, z1 + (hw - .02) * math.sin(a)) for a in (math.pi * k / 14 for k in range(15))], gm)
        if style == 'steel' and lit:                                    # frosted factory panes just glow
            g.quad(x - hw, x + hw, z0, z1, d + .35, emit(color, 3.2, 1.15))
            geo.light('AREA', (x, d - .05, zm), power * .5, color, hw * 2, (math.radians(-90), 0, 0), z1 - z0)
            return
        if style == 'shutters':
            sh = paint(cloth_, .6, .4, .6, under='#8a7a60')
            for sd in (-1, 1):
                a, b = sorted((x + sd * (hw + .03), x + sd * (hw * 2 + .0)))
                g.box(a, b, d - .05, d, z0 - .02, z1 + .02, sh)
                k = z0 + .06
                while k < z1 - .06:
                    g.box(a + .04, b - .04, d - .065, d - .045, k, k + .025, sh)
                    k += .05
        if fill is None:
            fill = r.choice(['curtain'] * 4 + ['blind'] * 3 + ['nets', 'plant', 'plant', 'lamp', 'shelf', 'bare']) if lit else r.choice(['curtain'] * 4 + ['blind'] * 3 + ['nets', 'bare', 'plant'])
        den(g, x, hw, z0, zt, d, fill, lit, '#7aa4ff' if fill == 'tv' else color, tone, power * (.6 if fill == 'tv' else 1))
        s.inside(x, hw, z0, z1, fill, lit, cloth_, who)

    def inside(s, x, hw, z0, z1, fill, lit, cloth_, who=None):
        g, r, d = s.g, R(), s.d
        hh = z1 - z0
        if fill in ('curtain', 'lamp', 'plant', 'cat', 'person', 'tv', 'candles'):
            m = cloth(cloth_)
            for sd in (-1, 1):
                w = hw * (r.uniform(.35, .7) if fill == 'curtain' else r.uniform(.22, .36))
                a, b = sorted((x + sd * hw, x + sd * (hw - w)))
                curtain(g, a, b, z0, z1, d + .21, m, 3)
            g.box(x - hw, x + hw, d + .18, d + .23, z1 - .10, z1, m)
        elif fill == 'nets':
            curtain(g, x - hw, x + hw, z0, z1, d + .2, cloth('#d8d0c8'), 6, .02)
        elif fill == 'blind':
            cut = z0 + hh * r.uniform(.0, .6)
            z, m = z1 - .06, flat(r.choice(['#d8ccb0', '#c8c4c0', '#c8a878']), .7)
            while z > cut:
                g.box(x - hw + .05, x + hw - .05, d + .17, d + .185, z - .035, z - .008, m)
                z -= .05
            g.box(x - hw + .05, x + hw - .05, d + .165, d + .19, max(cut - .04, z0), max(cut - .01, z0 + .02), m)
        elif fill == 'shelf':
            m = wood('#7a5236')
            for q in (.3, .62):
                g.box(x - hw, x + hw, d + .5, d + .72, z0 + hh * q - .02, z0 + hh * q, m)
                a = x - hw + .03
                while a < x + hw - .05:
                    w = r.uniform(.03, .07)
                    g.box(a, a + w, d + .53, d + .68, z0 + hh * q, z0 + hh * q + r.uniform(.14, .24), flat(r.choice(['#c84a3a', '#d8b060', '#4a7a8a', '#e0d8c8', '#5a4a6a'])))
                    a += w + .006
        if fill == 'lamp' or (fill == 'curtain' and lit and r.random() < .35):
            a = x + hw * r.uniform(-.3, .3)
            g.lathe([(0, 0), (.05, .02), (.02, .05), (.02, .25), (0, .25)], a, d + .5, z0, brass(), 10)
            g.lathe([(.11, .22), (.06, .38)], a, d + .5, z0, emit(r.choice(['#ffcf90', '#ffb870', '#ffe0a8']), 6, 3.2), 14)
        if fill in ('plant',) or (fill == 'curtain' and r.random() < .3):
            pottery(g, x + hw * r.uniform(-.4, .4), d + .3, z0 + .03, .075, r.choice(['bush', 'fern', 'flowers', 'cactus']))
        if fill == 'cat':
            m, a = flat(r.choice(['#2a2430', '#c8803a', '#8a8490', '#e8e0d8']), .9), x + hw * .2
            g.lathe([(0, 0), (.09, .01), (.10, .08), (.07, .19), (.045, .25), (0, .26)], a, d + .28, z0, m, 12)
            g.ball(a, d + .26, z0 + .30, .062, m, 10)
            for sd in (-1, 1):
                g.poly([(a + sd * .055, d + .25, z0 + .33), (a + sd * .015, d + .25, z0 + .35), (a + sd * .045, d + .25, z0 + .40)], m)
            g.tube([(a + .09, d + .28, z0 + .03), (a + .17, d + .27, z0 - .02), (a + .15, d + .2, z0 - .12)], .016, m, 6)
        if fill == 'fan':
            g.ring(x, 0, z0 + .22, .15, .17, d + .3, d + .34, chrome(), 20)
            g.lathe([(.05, 0), (.05, .03), (0, .03)], x, d + .28, z0 + .22, chrome(), 10, 'y')
            for k in range(8):
                a = k * math.pi / 4
                g.rod((x, d + .3, z0 + .22), (x + .16 * math.cos(a), d + .3, z0 + .22 + .16 * math.sin(a)), .004, chrome(), 4)
        if fill == 'candles':
            for k in range(3):
                a = x + (k - 1) * hw * .4
                g.lathe([(.02, 0), (.02, .1 + .03 * k), (0, .1 + .03 * k)], a, d + .28, z0 + .02, flat('#efe6d4'), 8)
                g.ball(a, d + .28, z0 + .16 + .03 * k, .014, emit('#ffc060', 20, 5), 6, rz=.028)
        if fill == 'person':
            person(who or r.choice(['towna', 'townb', 'townc', 'townd']), x + hw * r.uniform(-.15, .15), d + .17, z0 + hh * .64 - .04 - 1.40, flip=r.random() < .5, k=.8, dress=0 if who else r.randrange(1, 9))

    def windows(s, us, y, w=17, h=27, lit=.35, cloths=('#a8483c', '#4a6a8a', '#8a7a4a', '#7a4a6a', '#5a7a5a', '#c89a50'), **k):
        """a row of windows; lit = share, or a list of indices"""
        r = R()
        for i, u in enumerate(us):
            on = (i in lit) if isinstance(lit, (list, tuple, set)) else r.random() < lit
            kk = dict(k)
            for q, v in k.items():
                if isinstance(v, dict):                                  # per-window settings: fill={2: 'cat'}
                    kk[q] = v.get(i)
                    if kk[q] is None:
                        kk.pop(q)
            s.win(u, y, w, h, lit=on, cloth_=r.choice(cloths), **kk)

    def rows(s, us, ys, w=17, h=27, **k):
        for y in ys:
            s.windows(us, y, w, h, **k)

    # ---- openings and doors
    def hole(s, u0, u1, y0, y1=None):
        """opening in the wall; y1 None = down to the ground. Returns (x0, x1, z0, z1)"""
        h = (X(u0), X(u1), s.base if y1 is None else s.z(y1), s.z(y0))
        s.holes.append(h)
        return h

    def door(s, u, w=1.0, h=2.1, style='panel', color='#7a2a30', frame=None, transom=.35, lit=True, glow='#ffc070', number=None, z=0., steps=0, sign=None):
        """style: panel, glass, shop, steel, double, roller, plank, garage. w, h in metres; z = height of the step it stands on"""
        lit = lit and not core.K.asleep
        g, d, x = s.g, s.d, X(u)
        hw = w / 2
        top = z + h + (transom or 0)
        s.holes.append((x - hw, x + hw, z if z else s.base, top))
        m = paint(color, .4, .35, .55, under='#6a5a4c')
        fm = paint(frame, .45, .3, .5) if frame else s.trim
        t = .07
        g.box(x - hw - .10, x - hw, d - .05, d + .22, z, top + .10, fm)
        g.box(x + hw, x + hw + .10, d - .05, d + .22, z, top + .10, fm)
        g.box(x - hw - .10, x + hw + .10, d - .07, d + .22, top, top + .13, fm)
        yy = d + .13
        if transom:
            g.box(x - hw, x + hw, d + .06, d + .16, z + h, z + h + .06, fm)
            g.quad(x - hw, x + hw, z + h + .06, top, d + .12, glass(refl=.1, dirt=.03))
            g.quad(x - hw, x + hw, z + h - .2, top + .1, d + .5, emit(glow, 2.4, 1.6) if lit else paint('#1a1622', .9, .1, 0.))
        zt = z + h
        if style in ('panel', 'plank'):
            g.box(x - hw, x + hw, yy, yy + .05, z, zt, m)
            if style == 'panel':
                for a, b in ((.10, .42), (.50, .92)):
                    for sd in (-1, 1):
                        cx = x + sd * hw * .47
                        g.box(cx - hw * .34, cx + hw * .34, yy - .018, yy, z + h * a, z + h * b, m)
                        g.box(cx - hw * .27, cx + hw * .27, yy - .03, yy - .01, z + h * a + .05, z + h * b - .05, m)
            else:
                n = 6
                for i in range(n):
                    g.box(x - hw + w * i / n + .006, x - hw + w * (i + 1) / n - .006, yy - .02, yy, z, zt, m)
                for q in (.2, .78):
                    g.box(x - hw, x + hw, yy - .04, yy - .018, z + h * q - .07, z + h * q + .07, m)
            g.ball(x + hw * .8, yy - .05, z + 1.0, .035, brass(), 10)
            g.box(x - .10, x + .10, yy - .025, yy, z + .98, z + 1.03, brass())
        elif style in ('glass', 'shop'):
            low = .75 if style == 'shop' else .22
            for a, b, c, e in ((x - hw, x - hw + t, z, zt), (x + hw - t, x + hw, z, zt), (x - hw, x + hw, z, z + low), (x - hw, x + hw, zt - .10, zt)):
                g.box(a, b, yy, yy + .05, c, e, m)
            g.quad(x - hw + t, x + hw - t, z + low, zt - .1, yy + .02, glass(refl=.1, dirt=.04))
            g.box(x - hw + .05, x + hw - .05, yy - .015, yy, z + .05, z + .22, chrome())
            g.tube([(x + hw * .72, yy - .06, z + .92), (x + hw * .72, yy - .06, z + 1.4)], .018, brass(), 8)
            if lit:
                g.quad(x - hw - .05, x + hw + .05, z, zt + .05, d + 1.6, roomwall('#d8a870', glow, 1.6, z, zt))
                geo.light('POINT', (x, d + .9, zt - .3), 45, glow, .1)
            else:
                g.quad(x - hw - .05, x + hw + .05, z, zt + .05, d + .6, flat('#241f33'))
        elif style in ('steel', 'double'):
            n = 2 if style == 'double' else 1
            for i in range(n):
                a, b = x - hw + w * i / n, x - hw + w * (i + 1) / n
                g.box(a + .01, b - .01, yy, yy + .05, z, zt, m)
                g.box(a + .08, b - .08, yy - .012, yy, z + .15, z + .35, steel())
                g.box((a + b) / 2 - .16, (a + b) / 2 + .16, yy - .02, yy + .01, z + 1.45, z + 1.75, flat('#2a2838', .15))
                q = b - .14 if i == 0 else a + .14
                g.box(q - .02, q + .02, yy - .07, yy, z + .9, z + 1.15, steel())
            for k in (.25, .75):
                g.box(x - hw - .02, x - hw + .02, yy - .03, yy + .02, z + h * k - .08, z + h * k + .08, steel())
        elif style in ('roller', 'garage'):
            z2 = z
            m2 = corrugated(color, .10, .35, .8, 'z')
            g.box(x - hw, x + hw, yy, yy + .04, z2, zt, m2)
            k = z2 + .10
            while k < zt:
                g.box(x - hw, x + hw, yy - .016, yy, k - .012, k + .012, m2)
                k += .10
            for sd in (-1, 1):
                a, b = sorted((x + sd * hw, x + sd * (hw - .05)))
                g.box(a, b, yy - .06, yy + .05, z, zt, steel())
            g.box(x - hw - .04, x + hw + .04, d - .20, d + .1, zt, zt + .26, steel())
            g.box(x - .18, x + .18, yy - .05, yy, z2 + .06, z2 + .10, steel())
        if steps:
            steps_(g, x, d, z, w + .7, steps, s.trim)
        if number:
            text(str(number), x, top + .31, .2, flat('#f0d28a', .3), 'AbrilFatface-Regular.ttf', y=d - .03, ext=.01, name='num sharp')
        if sign:
            geo.card(art2d.label(sign), x, z + 1.5, .34, .14, y=yy - .03, name='card sharp')
        return x

    def stoop(s, u, w=1.5, rise=.72, n=4, rail=True, mat=None, run=.135, land=.15, **k):
        """house door on top of steps that come towards the viewer; other arguments go to door().
        n risers; the foot must stay within .6 m of the wall (people walk from screen line 218 on)"""
        s.door(u, z=rise, **k)
        g, d, x, m = s.g, s.d, X(u), mat or s.trim
        g.box(x - w / 2, x + w / 2, d - land, d + .25, 0, rise, m)
        for i in range(n - 1):
            z = rise * (n - 1 - i) / n
            g.box(x - w / 2, x + w / 2, d - land - run * (i + 1), d - land - run * i, 0, z, m)
        end = d - land - run * (n - 1)
        if rail:
            I = iron()
            for sd in (-1, 1):
                a = x + sd * (w / 2 - .06)
                g.tube([(a, d - .02, rise + .85), (a, d - land, rise + .85), (a, end, .95), (a, end, 0)], .02, I, 6)
                for q in range(4):
                    t = q / 4
                    yy = d - land - (land * .0) - run * (n - 1) * t
                    zz = rise * (1 - t)
                    g.tube([(a, yy, zz), (a, yy, zz + .87)], .009, I, 5)
                g.ball(a, end, .98, .04, I, 8)
        return end

    # ---- shop fronts
    def shop(s, u0, u1, y0, y1, mull=(), frame='chrome', depth=3.4, wall='#d8c0a0', floor=None, base_mat=None, ceil=None, back=None, headroom=.35, zf=0., grid=0):
        """a sheet of glass with a room behind; mull = x positions of the uprights; y0 top line, y1 bottom line.
        Returns the Shop (room). zf = floor height in metres"""
        g, d = s.g, s.d
        xa, xb, zb, zt = X(u0), X(u1), s.z(y1), s.z(y0)
        s.holes.append((xa, xb, zb, zt))
        fm = chrome() if frame == 'chrome' else brass() if frame == 'brass' else paint(frame, .45, .3, .5) if isinstance(frame, str) else frame
        t = .055
        for a, b, c, e in ((xa, xa + t, zb, zt), (xb - t, xb, zb, zt), (xa, xb, zt - .06, zt), (xa, xb, zb, zb + t)):
            g.box(a, b, d - .03, d + .1, c, e, fm)
        for u in mull:
            g.box(X(u) - .028, X(u) + .028, d - .03, d + .1, zb, zt, fm)
        if grid:
            g.box(xa, xb, d - .02, d + .08, zt - grid - .02, zt - grid + .02, fm)
        if zb > zf + .05 and base_mat is not None:
            g.box(xa, xb, d - .05, d + .02, zf, zb - .02, base_mat)
        g.quad(xa, xb, zb, zt, d + .035, glass())
        return Shop(g, xa, xb, zt + headroom, depth, wall, floor, ceil, y0=d + s.thick, z0=zf, back=back)

    # ---- trim
    def band(s, y, h=.10, proj=.05, mat=None, u0=None, u1=None):
        z = s.z(y)
        s.g.box(X(s.u0 if u0 is None else u0), X(s.u1 if u1 is None else u1), s.d - proj, s.d + .02, z - h / 2, z + h / 2, mat or s.trim)

    def plinth(s, h=.45, proj=.05, mat=None):
        s.g.box(X(s.u0), X(s.u1), s.d - proj, s.d + .02, 0, h, mat or s.trim)

    def quoins(s, h=.32, w=(.42, .28), mat=None, y=None):
        z, top, i = s.base, s.z(s.top if y is None else y), 0
        while z < top - .02:
            k = w[i % 2]
            for sd, u in ((1, s.u0), (-1, s.u1)):
                a, b = sorted((X(u), X(u) + sd * k))
                s.g.box(a, b, s.d - .035, s.d + .01, z + .012, min(z + h, top) - .012, mat or s.trim)
            z += h
            i += 1

    def pilasters(s, us, y0, y1=None, w=.34, mat=None, cap=True):
        for u in us:
            x, zt, zb = X(u), s.z(y0), 0 if y1 is None else s.z(y1)
            m = mat or s.trim
            s.g.box(x - w / 2, x + w / 2, s.d - .09, s.d + .01, zb, zt, m)
            if cap:
                s.g.box(x - w / 2 - .05, x + w / 2 + .05, s.d - .13, s.d + .01, zt - .16, zt, m)
                s.g.box(x - w / 2 - .05, x + w / 2 + .05, s.d - .13, s.d + .01, zb, zb + .28, m)

    def cornice(s, y=None, mat=None, h=.45, proj=.38, teeth=True, brackets=0, u0=None, u1=None):
        """moulded top edge with teeth; brackets = number of big scrolls"""
        g, d, m = s.g, s.d, mat or s.trim
        x0, x1, z = X(s.u0 if u0 is None else u0), X(s.u1 if u1 is None else u1), s.z(s.top if y is None else y)
        g.prism([(d + .05, z - h), (d - .06, z - h), (d - .08, z - h * .7), (d - proj * .55, z - h * .55), (d - proj * .6, z - h * .3), (d - proj, z - h * .22), (d - proj, z), (d + .25, z), (d + .25, z - h)][::-1], x0 - .05, x1 + .05, m)
        if teeth:
            x = x0 + .1
            while x < x1 - .1:
                g.box(x, x + .11, d - proj * .52, d, z - h * .82, z - h * .52, m)
                x += .24
        for i in range(brackets):
            x = x0 + .2 + (x1 - x0 - .4) * i / max(1, brackets - 1)
            g.prism([(d, z - h * 1.9), (d - .08, z - h * 1.85), (d - .12, z - h * 1.4), (d - proj * .8, z - h * .8), (d - proj * .8, z - h * .3), (d, z - h * .3)][::-1], x - .09, x + .09, m)

    def coping(s, y=None, h=.14, mat=None):
        z = s.z(s.top if y is None else y)
        s.g.box(X(s.u0) - .06, X(s.u1) + .06, s.d - .08, s.d + s.thick + .08, z, z + h, mat or s.trim)

    # ---- signs
    def sign(s, u0, u1, y0, y1, label, font='Bungee-Regular.ttf', bg='#2c62c0', fg='#f4efe4', rim='chrome', depth=.26, fit=.62, h=None, lamps=0, style='raised', glow=None, face=None):
        """sign box over a shop. style: raised letters, painted, neon (glow = tube colour), lightbox (the box itself shines)"""
        g, d = s.g, s.d
        za, zb = s.z(y1), s.z(y0)
        xa, xb = X(u0), X(u1)
        bm = emit(bg, 2.4, 1.5) if style == 'lightbox' else paint(bg, .35, .3, .55, under='#3a3a44')
        g.box(xa, xb, d - depth, d, za, zb, bm)
        if rim:
            rm = chrome() if rim == 'chrome' else brass() if rim == 'brass' else paint(rim, .4, .3, .5)
            t = .05
            for a, b, c, e in ((xa - t, xb + t, zb, zb + t), (xa - t, xb + t, za - t, za), (xa - t, xa, za, zb), (xb, xb + t, za, zb)):
                g.box(a, b, d - depth - .04, d, c, e, rm)
        zc, hh = (za + zb) / 2, h or (zb - za) * .62
        fr = d - depth - .012
        if label:
            wid = (xb - xa) * fit
            if style == 'neon':
                text(label, (xa + xb) / 2, zc, hh, emit(glow or '#ff5a50', 14, 3.4), font, y=fr - .06, neon=max(.011, hh * .034), width=wid)
                text(label, (xa + xb) / 2, zc, hh, paint(shade(glow or '#ff5a50', -.45)), font, y=fr, ext=.008, width=wid)
                geo.light('AREA', ((xa + xb) / 2, d - depth - .5, zc), 40, glow or '#ff5a50', wid, (math.radians(-90), 0, 0), hh * 1.4)
            elif style in ('painted', 'lightbox'):
                text(label, (xa + xb) / 2, zc, hh, paint(fg, .5, .4 if style == 'painted' else 0, .3), font, y=fr, ext=.003, bev=0, width=wid, name='text sharp')
            else:
                text(label, (xa + xb) / 2, zc, hh, paint(fg, .4, .25, .4), font, y=fr, ext=.03, bev=.006, width=wid)
        for i in range(lamps):
            gooseneck(g, xa + (xb - xa) * (i + .5) / lamps, d, zb + .22)
        if style == 'lightbox':
            geo.light('AREA', ((xa + xb) / 2, d - depth - .1, zc), 45, bg, xb - xa, (math.radians(-90), 0, 0), zb - za)
        return (xa + xb) / 2, zc

    def neon(s, label, u, y, h=.2, color='#ff5fa0', font='Righteous-Regular.ttf', out=.03, width=None, power=14, back=False, r=None):
        """glass tube lettering; y = middle line, h = letter height in metres, out = metres in front of the wall (minus = behind the glass)"""
        zc = s.z(y)
        ob = text(label, X(u), zc, h, emit(color, 13, 3.5), font, y=s.d - out, neon=r or max(.010, h * .06), width=width)
        w = max(ob.dimensions.x, .2)
        if back:
            s.g.box(X(u) - w / 2 - .06, X(u) + w / 2 + .06, s.d - out + .02, s.d - out + .035, zc - h * .75, zc + h * .75, flat('#201a28', .4))
        if power:
            geo.light('AREA', (X(u), s.d - out - .25, zc), power, color, w, (math.radians(-90), 0, 0), h * 1.3)
        return ob

    def blade(s, u, y, w, h, label, bg='#c5302c', fg='#f6efe0', font='BebasNeue-Regular.ttf', rows=None, glow=None, bracket=True, vertical=False, rim='chrome'):
        """hanging sign board facing the street; u centre, y top line, w h in units. rows = lines of text"""
        g = s.g
        x, hw, z1, z0, d = X(u), X(w) / 2, s.z(y), s.z(y + h), s.d - .55
        z1, z0 = z1 - 0., z0
        g.box(x - hw, x + hw, d, d + .12, z0, z1, paint(bg, .4, .35, .5, under='#4a4048') if not glow else emit(bg, 2.2, 1.5))
        rm = chrome() if rim == 'chrome' else brass() if rim == 'brass' else paint(rim)
        for a, b, c, e in ((x - hw - .03, x + hw + .03, z1, z1 + .04), (x - hw - .03, x + hw + .03, z0 - .04, z0), (x - hw - .03, x - hw, z0, z1), (x + hw, x + hw + .03, z0, z1)):
            g.box(a, b, d - .02, d + .14, c, e, rm)
        if bracket:
            for a in (x - hw * .6, x + hw * .6):
                g.tube([(a, d + .06, z1 + .04), (a, d + .06, z1 + .22)], .012, iron(), 5)
            g.tube([(x - hw * .6, d + .06, z1 + .22), (x + hw * .6, d + .06, z1 + .22), (x + hw * .6, s.d, z1 + .22)], .018, iron(), 6)
        rows = rows or (list(label) if vertical else [label])
        k = (z1 - z0) / len(rows)
        for i, t in enumerate(rows):
            text(t, x, z1 - k * (i + .5), min(k * .72, (hw * 2) * (.8 if vertical else .5)), paint(fg, .4, .2, .3), font, y=d - .008, ext=.006, bev=0, name='text sharp', width=None if (vertical or len(t) < 3) else hw * 1.7)

    def bulbs(s, pts, r=.035, c='#ffd890', cam=3.4):
        bulbs(s.g, pts, r, c, cam)

    # ---- hung on the wall
    def awning(s, u0, u1, y, depth=.95, drop=.62, c1='#c8302e', c2='#efe6d4', stripe=.22, val=.20, label=None, font='BebasNeue-Regular.ttf', frame=True, vc=None):
        """sloping cloth roof; stripe width in metres, c2 None = plain; val = height of the hanging edge, vc = its own colour"""
        g, d = s.g, s.d
        x0, x1, z = X(u0), X(u1), s.z(y)
        n = max(2, round((x1 - x0) / stripe))
        if n % 2 == 0:
            n += 1
        w = (x1 - x0) / n
        for i in range(n):
            m = cloth(c1 if i % 2 == 0 or not c2 else c2)
            a, b = x0 + i * w, x0 + (i + 1) * w
            g.sheet(lambda p, q: (a + (b - a) * p, d - depth * (1 - q) - .0, z - drop * (1 - q) - .05 * math.sin(math.pi * q)), 1, 5, m)
            k = 5
            g.poly([(a, d - depth - .005, z - drop)] + [(a + w * j / k, d - depth - .005, z - drop - val * (.72 + .28 * math.sin(math.pi * j / k))) for j in range(k + 1)] + [(b, d - depth - .005, z - drop)], cloth(vc) if vc else m)
        m = cloth(c1)
        for x in (x0, x1):
            g.poly([(x, d - .02, z), (x, d - .02, z - drop), (x, d - depth, z - drop)], m)
        if frame:
            g.tube([(x0, d - depth, z - drop), (x1, d - depth, z - drop)], .018, iron(), 6)
            for x in (x0, x1):
                g.tube([(x, d - depth, z - drop), (x, d, z - drop - .02)], .014, iron(), 5)
        if label:
            text(label, (x0 + x1) / 2, z - drop - val * .42, val * .62, flat('#f6efe0' if vc or not c2 else '#2a2030'), font, y=d - depth - .012, ext=.001, bev=0, name='text sharp')

    def ac(s, u, y, w=.62, drip=True):
        g, d, x, z = s.g, s.d, X(u), s.z(y)
        g.box(x - w / 2, x + w / 2, d - .42, d + .1, z, z + .38, paint('#cfc8b8', .5, .3, .9, under='#8a5a3a'))
        for i in range(7):
            g.box(x - w / 2 + .05, x + w / 2 - .05, d - .435, d - .41, z + .06 + i * .042, z + .075 + i * .042, iron())
        for sd in (-1, 1):
            g.tube([(x + sd * w * .4, d - .36, z), (x + sd * w * .4, d, z - .32)], .015, iron(), 6)
        if drip:
            geo.card(art2d.stain(R().randrange(6)), x, z - .75, .5, 1.3, y=d - .012, fade=0, name='stain noink')

    def pipe(s, u, y=None, mat=None, out=.09, r=.055, foot=True, box=True):
        """downpipe from the roof line to the pavement"""
        g, d, x, m = s.g, s.d, X(u), mat or galv()
        z1 = s.z((s.top if y is None else y) + 4)
        g.tube([(x, d - out, z1), (x, d - out, .35 + s.base)] + ([(x, d - out - .10, .12 + s.base), (x, d - out - .22, .05 + s.base)] if foot else [(x, d - out, s.base)]), r, m, 10)
        z = s.base + .7
        while z < z1:
            g.box(x - r - .025, x + r + .025, d - out - r, d, z, z + .05, m)
            z += 1.1
        if box:
            g.box(x - .13, x + .13, d - out - .10, d + .02, z1 - .12, z1 + .16, m)

    def conduit(s, pts, r=.02, mat=None):
        """thin pipe along the wall through [(u, y), ...]"""
        s.g.tube([(X(u), s.d - .03, s.z(y)) for u, y in pts], r, mat or galv(), 6)

    def meter(s, u, z=1.2, w=.32, h=.7, mat=None):
        g, d, x, m = s.g, s.d, X(u), mat or galv()
        g.box(x - w / 2, x + w / 2, d - .18, d, z, z + h, m)
        g.box(x - w / 2 + .03, x + w / 2 - .03, d - .20, d - .18, z + .04, z + h - .04, m)
        g.lathe([(.07, 0), (.07, -.02), (0, -.03)], x, d - .20, z + h * .7, flat('#cfe0e0', .1), 12, 'y')
        g.tube([(x, d - .08, z + h), (x, d - .08, z + h + 1.2)], .022, m, 6)

    def lamp(s, u, y, style='cage', color='#ffc878', power=70):
        """wall lamp: cage, gooseneck, globe, bulkhead, lantern"""
        g, d, x, z = s.g, s.d, X(u), s.z(y)
        if style == 'gooseneck':
            gooseneck(g, x, d, z, color, power)
            return
        if style == 'globe':
            g.box(x - .06, x + .06, d - .05, d, z - .1, z + .1, brass())
            g.tube([(x, d, z), (x, d - .16, z + .02)], .018, brass(), 6)
            g.ball(x, d - .2, z + .12, .11, emit(color, 9, 3.6), 14)
        elif style == 'lantern':
            g.tube([(x, d, z + .1), (x, d - .25, z + .16), (x, d - .25, z + .06)], .015, iron(), 6)
            for a in (-.08, .08):
                for b in (-.08, .08):
                    g.box(x + a - .008, x + a + .008, d - .25 + b - .008, d - .25 + b + .008, z - .22, z + .04, iron())
            g.lathe([(.14, 0), (.03, .1), (0, .12)], x, d - .25, z + .03, iron(), 4)
            g.box(x - .06, x + .06, d - .31, d - .19, z - .2, z + .02, emit(color, 9, 3.6))
        else:
            g.box(x - .07, x + .07, d - .08, d, z - .05, z + .12, iron())
            g.lathe([(.12, 0), (.05, .1), (0, .1)], x, d - .14, z, paint('#2f6a4c', .5, .3, .5), 12)
            g.ball(x, d - .14, z - .04, .055, emit(color, 26, 5), 10)
        geo.light('POINT', (x, d - .38, z - .12), power, color, .07)

    def vent(s, u, y, w=.5, h=.34):
        g, d, x, z = s.g, s.d, X(u), s.z(y)
        g.box(x - w / 2, x + w / 2, d - .05, d + .02, z - h, z, steel())
        k = z - .05
        while k > z - h + .02:
            g.prism([(d - .10, k - .035), (d - .05, k), (d - .05, k - .02)], x - w / 2 + .04, x + w / 2 - .04, steel())
            k -= .055

    def star(s, u, y, r=.17):
        """iron wall anchor"""
        g, d, x, z = s.g, s.d, X(u), s.z(y)
        g.slab([(x + (r if k % 2 == 0 else r * .42) * math.sin(k * math.pi / 5), z + (r if k % 2 == 0 else r * .42) * math.cos(k * math.pi / 5)) for k in range(10)][::-1], d - .05, d, iron())

    def planter(s, u, y, w=.7, flowers=True):
        """flower box under a window (y = its top line)"""
        g, d, x, z = s.g, s.d, X(u), s.z(y)
        g.box(x - w / 2, x + w / 2, d - .26, d - .02, z - .18, z, wood('#7a5236'))
        r = R()
        g.leaves(x, d - .15, z - .03, w * .5, .24, leaf(), 46, .09)
        if flowers:
            c = [flat(q) for q in r.sample(['#e85a6a', '#f0c040', '#e8e0f0', '#d868b0', '#f08040'], 2)]
            for _ in range(16):
                g.ball(x + r.uniform(-.48, .48) * w, d - .26 + r.uniform(-.03, .08), z + r.uniform(.02, .24), .028, r.choice(c), 6)

    def picture(s, path, u, y, w, h, rot=0., out=.014, rough=.8, fade=0., glow=0., tint=None, name='card sharp'):
        """poster, notice, painted advert: centre x, middle line, size in metres"""
        return geo.card(path, X(u), s.z(y), w, h, y=s.d - out, rot=rot, rough=rough, fade=fade, glow=glow, tint=tint, name=name)

    def escape(s, u0, u1, ys, side=1, ladder=True, clutter=.5, mat=None):
        """fire escape: platforms at the screen lines ys (floor lines), stairs between them, a drop ladder below"""
        g, d, I, r = s.g, s.d, mat or iron(), R()
        x0, x1 = X(u0), X(u1)
        dp = .95
        zs = sorted((s.z(y) for y in ys), reverse=True)
        for j, z in enumerate(zs):
            k = x0
            while k < x1:                                                 # slatted floor
                g.box(k, k + .05, d - dp, d, z, z + .03, I)
                k += .085
            g.box(x0, x1, d - dp - .02, d - dp + .02, z - .05, z + .05, I)
            for q in (.45, .92):
                g.box(x0, x1, d - dp - .012, d - dp + .012, z + q - .015, z + q + .015, I)
                for a in (x0, x1):
                    g.box(a - .012, a + .012, d - dp, d, z + q - .015, z + q + .015, I)
            n = max(3, int((x1 - x0) / .16))
            for i in range(n + 1):
                a = x0 + (x1 - x0) * i / n
                g.box(a - .007, a + .007, d - dp - .008, d - dp + .008, z, z + .92, I)
            for a in (x0 + .1, x1 - .1):                                  # brackets
                g.tube([(a, d - dp + .05, z), (a, d, z - .6)], .02, I, 5)
            if j + 1 < len(zs):
                z2 = zs[j + 1]
                sd = side if j % 2 == 0 else -side
                a, b = (x0 + .3, x1 - .3) if sd > 0 else (x1 - .3, x0 + .3)
                for q in (.28, .62):
                    g.tube([(a, d - q, z), (b, d - q, z2)], .022, I, 5)
                m = max(6, int((z - z2) / .22))
                for i in range(1, m):
                    t = i / m
                    xx, zz = a + (b - a) * t, z + (z2 - z) * t
                    g.box(xx - .10, xx + .10, d - .62, d - .28, zz - .01, zz + .01, I)
            if r.random() < clutter:
                pottery(g, r.uniform(x0 + .2, x1 - .2), d - dp + .2, z + .03, .1, r.choice(['bush', 'flowers', 'dead', 'fern']))
            if r.random() < clutter * .5:
                a = r.uniform(x0 + .3, x1 - .6)
                g.box(a, a + .4, d - .4, d - .15, z + .03, z + .3, wood('#9a7a50'))
        if ladder and zs:
            a, z = x1 - .35 if side > 0 else x0 + .35, zs[-1]
            for q in (-.17, .17):
                g.tube([(a + q, d - dp - .04, z + .5), (a + q, d - dp - .04, max(z - 1.6, 1.9))], .016, I, 5)
            k = max(z - 1.5, 2.0)
            while k < z + .4:
                g.tube([(a - .17, d - dp - .04, k), (a + .17, d - dp - .04, k)], .011, I, 5)
                k += .24

    def balcony(s, u0, u1, y, dp=.9, mat=None, plants=2):
        g, d, I, r = s.g, s.d, iron(), R()
        x0, x1, z = X(u0), X(u1), s.z(y)
        g.box(x0, x1, d - dp, d, z - .12, z, mat or s.trim)
        g.box(x0, x1, d - dp - .015, d - dp + .015, z + .9, z + .94, I)
        n = int((x1 - x0) / .13)
        for i in range(n + 1):
            a = x0 + (x1 - x0) * i / n
            g.box(a - .008, a + .008, d - dp - .008, d - dp + .008, z, z + .9, I)
        for _ in range(plants):
            pottery(g, r.uniform(x0 + .15, x1 - .15), d - dp + .2, z, .11, r.choice(['bush', 'flowers', 'fern']))

    def roof(s, depth=1.9, drop=.35, mat=None, sides=True):
        """flat roof behind the parapet with side walls. The camera looks down on it: every metre of depth shows 8.7 units of roof
        above the front edge and hides that much sky, so keep it shallow. Put chimneys and such at d < depth"""
        z = s.z(s.top)
        x0, x1 = X(s.u0), X(s.u1)
        s.g.box(x0, x1, s.d + s.thick, s.d + depth, z - drop - .1, z - drop, mat or tar())
        if sides:
            for a, b in ((x0, x0 + .25), (x1 - .25, x1)):
                s.g.box(a, b, s.d + s.thick, s.d + depth, s.base, z, s.mat)
            s.g.box(x0, x1, s.d + depth - .25, s.d + depth, z - 1.5, z + .1, s.mat)

    def done(s, back=False):
        """builds the wall around all openings; call it last"""
        s.g.holes(X(s.u0), X(s.u1), s.base, s.z(s.top), s.holes, s.d, s.d + s.thick, s.mat)
        if back:
            s.g.box(X(s.u0), X(s.u1), s.d + 5, s.d + 5.2, 0, s.z(s.top) - .3, flat('#2a2433'))
        return s.g.build()


# ================================================================================================= loose parts
def steps_(g, x, d, z, w, n, mat, run=.27):
    """steps down from a door sill of height z towards the viewer"""
    for i in range(n):
        g.box(x - w / 2, x + w / 2, d - run * (i + 1), d - run * i, 0, z * (n - i) / (n + 1) + .001, mat)


def gooseneck(g, x, d, z, color='#ffe2b0', power=60, cap='#2f6a4c'):
    g.tube([(x, d, z), (x, d - .35, z + .12), (x, d - .62, z + .05), (x, d - .70, z - .06)], .016, iron(), 6)
    g.lathe([(.03, .10), (.05, .08), (.13, 0), (.12, 0)], x, d - .70, z - .16, paint(cap, .5, .3, .5), 14)
    g.ball(x, d - .70, z - .13, .04, emit(color, 20, 4.5), 8)
    geo.light('SPOT', (x, d - .70, z - .12), power, color, .06, (math.radians(-28), 0, 0), spot=100)


def bulbs(g, pts, r=.035, c='#ffd890', cam=3.4):
    """marquee bulbs at [(x, y, z)] metres"""
    m, out = emit(c, 12, cam), flat('#8a8474', .3)
    for i, p in enumerate(pts):                                                  # after midnight three of four are out
        g.lathe([(0, -r), (r * .7, -r * .7), (r, 0), (r * .7, r * .7), (0, r)], p[0], p[1], p[2], out if core.K.asleep and i % 4 != 1 else m, 8)


def tank(g, u, y, d=2., r=.75, h=1.5, legs=1.1, mat=None):
    """water tank on legs; y = line of the roof it stands on"""
    x, z = X(u), Z(y, d)
    I, m = iron(), mat or wood('#6a4a38', along='z')
    for a in (-1, 1):
        for b in (-1, 1):
            g.tube([(x + a * r * .78, d + b * r * .7, z - .3), (x + a * r * .7, d + b * r * .62, z + legs)], .05, I, 6)
    for a in (-1, 1):
        g.tube([(x - a * r * .77, d - r * .7, z), (x + a * r * .7, d - r * .62, z + legs)], .02, I, 5)
    g.box(x - r, x + r, d - r, d + r, z + legs - .06, z + legs, wood('#5a4030'))
    n = 22
    for k in range(n):                                                     # staves
        a = 2 * math.pi * k / n
        if math.sin(a) > .35:
            continue
        a2 = 2 * math.pi * (k + .93) / n
        g.poly([(x + r * math.cos(a), d + r * math.sin(a), z + legs), (x + r * math.cos(a2), d + r * math.sin(a2), z + legs),
                (x + r * math.cos(a2), d + r * math.sin(a2), z + legs + h), (x + r * math.cos(a), d + r * math.sin(a), z + legs + h)], m)
    g.lathe([(r * .97, 0), (r * .97, h)], x, d, z + legs, flat('#2a1c1c'), 22)
    for q in (.12, .5, .88):
        g.lathe([(r + .012, h * q - .02), (r + .012, h * q + .02)], x, d, z + legs, I, 22)
    g.lathe([(r + .10, h), (r + .05, h + .06), (.05, h + .62), (0, h + .66)], x, d, z + legs, tar(), 18, smooth=False)
    g.tube([(x + r * .4, d - r * .95, z + legs), (x + r * .4, d - r * .95, z - .3)], .035, galv(), 6)


def chimney(g, u, y, d=1.5, w=.7, h=1.1, pots=2, mat=None, smoke=False):
    x, z, m = X(u), Z(y, d), mat or brick('#8a4a40', '#6e3834', soot=.0)
    g.box(x - w / 2, x + w / 2, d - .25, d + .25, z - .4, z + h, m)
    g.box(x - w / 2 - .06, x + w / 2 + .06, d - .31, d + .31, z + h - .02, z + h + .09, stone('#b8a890'))
    for i in range(pots):
        a = x + (i - (pots - 1) / 2) * w / max(pots, 1)
        g.lathe([(.09, 0), (.075, .05), (.08, .32), (.10, .34), (.10, .38), (.06, .38), (.06, .2)], a, d, z + h + .09, pot(), 12)
    if smoke:
        core.K.add_ambient('smoke', u, SY(z + h + .6, d), rate=.5)


def aerial(g, u, y, d=1.2, h=1.6, bend=0., style='yagi'):
    x, z, I = X(u), Z(y, d), iron()
    b = bend * .4
    g.tube([(x, d, z - .3), (x, d, z + h * .6), (x + b, d, z + h)], .016, I, 5)
    if style == 'yagi':
        for q in range(5):
            w = .38 - q * .05
            t = z + h - .05 - q * .13
            g.tube([(x + b - w, d, t), (x + b + w, d, t)], .009, I, 4)
        g.tube([(x + b, d - .05, z + h), (x + b, d - .05, z + h - .6)], .009, I, 4)
    else:
        for sd in (-1, 1):
            g.tube([(x + b, d, z + h), (x + b + sd * .4, d, z + h + .5)], .010, I, 4)


def dish(g, u, y, d=1.2, r=.42):
    x, z = X(u), Z(y, d)
    g.tube([(x, d, z - .3), (x, d, z + .5)], .03, steel(), 6)
    n0 = len(g.v)
    g.lathe([(0, .16), (r * .5, .12), (r * .85, .04), (r, 0)], 0, 0, 0, paint('#d8d8d4', .5, .3, .7), 20, 'y')
    c, k = math.cos(.5), math.sin(.5)
    g.v[n0:] = [(x + vx, d + vy * c - vz * k, z + .75 + vy * k + vz * c) for vx, vy, vz in g.v[n0:]]
    g.tube([(x, d, z + .75), (x, d - .45, z + .95)], .012, steel(), 5)
    g.ball(x, d - .45, z + .95, .035, steel(), 8)


def roofvent(g, u, y, d=1.6, kind='turbine'):
    x, z = X(u), Z(y, d)
    if kind == 'turbine':
        g.lathe([(.12, 0), (.12, .32), (.21, .34), (.21, .38), (0, .38)], x, d, z - .1, galv(), 14)
        g.lathe([(.13, .38), (.20, .46), (.215, .55), (.18, .66), (0, .66)], x, d, z - .1, flat('#2a2630', .9), 16)   # dark inside
        g.lathe([(.16, .66), (.14, .71), (.03, .74), (0, .74)], x, d, z - .1, galv(), 14)
        for k in range(18):                                              # vanes, slightly twisted
            a = k * math.pi / 9
            pts = [(rr, zz, a + tw) for rr, zz, tw in ((.165, .38, 0.), (.225, .47, .10), (.235, .55, .20), (.20, .66, .32))]
            g.tube([(x + rr * math.cos(q), d + rr * math.sin(q), z - .1 + zz) for rr, zz, q in pts], .014, galv(), 4)
    elif kind == 'box':
        g.box(x - .5, x + .5, d - .4, d + .4, z - .2, z + .55, galv())
        g.box(x - .55, x + .55, d - .45, d + .45, z + .55, z + .62, galv())
        for k in range(5):
            g.box(x - .42, x + .42, d - .42, d - .40, z + .05 + k * .09, z + .08 + k * .09, iron())
    elif kind == 'hood':
        g.tube([(x, d, z - .2), (x, d, z + .6), (x, d - .1, z + .78), (x, d - .32, z + .8)], .11, galv(), 12)


def hut(g, u, y, d=3., w=2.2, h=2.3, door='#5a6a72', mat=None, lit=True):
    """stair hut on a roof; y = roof line at depth d"""
    x, z, m = X(u), Z(y, d), mat or brick('#8a4a40', '#6e3834')
    g.box(x - w / 2, x + w / 2, d, d + 2, z - .2, z + h, m)
    g.box(x - w / 2 - .12, x + w / 2 + .12, d - .15, d + 2, z + h, z + h + .12, tar())
    g.box(x - .45, x + .45, d - .05, d, z, z + 2., paint(door, .5, .4, .8))
    g.ball(x + .34, d - .08, z + 1., .03, brass(), 8)
    if lit:
        g.lathe([(.12, 0), (.05, .1), (0, .1)], x, d - .2, z + 2.12, paint('#2f6a4c'), 12)
        g.ball(x, d - .2, z + 2.09, .05, emit('#ffc878', 24, 5), 8)
        geo.light('POINT', (x, d - .4, z + 1.95), 50, '#ffb868', .06)


def coop(g, u, y, d=1.8, w=1.5):
    """pigeon coop"""
    x, z = X(u), Z(y, d)
    W_ = wood('#8a7a64')
    g.box(x - w / 2, x + w / 2, d, d + .7, z + .25, z + 1.15, W_)
    g.prism([(d - .1, z + 1.15), (d + .8, z + 1.4), (d + .8, z + 1.46), (d - .1, z + 1.21)][::-1], x - w / 2 - .08, x + w / 2 + .08, corrugated('#7a8488', rust=.7))
    for i in range(3):
        a = x - w / 2 + w * (i + .5) / 3
        g.box(a - .14, a + .14, d - .012, d, z + .42, z + .9, flat('#201a26'))
        for k in range(5):
            g.box(a - .12 + k * .058, a - .112 + k * .058, d - .02, d - .012, z + .42, z + .9, galv())
    for a in (x - w / 2 + .05, x + w / 2 - .05):
        g.box(a - .03, a + .03, d, d + .06, z - .3, z + .25, W_)
    g.box(x - w / 2 - .05, x + w / 2 + .05, d - .22, d, z + .3, z + .33, W_)
    for i in range(3):
        a = x + R().uniform(-.45, .45) * w
        g.ball(a, d - .12, z + .40, .06, flat(R().choice(['#8a8a98', '#b8b0b8', '#6a6a7a'])), 8, rz=.05)
        g.ball(a + .05, d - .12, z + .47, .03, flat('#6a7a8a'), 6)


def billboard(g, u0, u1, y0, y1, path, d=1.5, legs=1.2, lamps=3, frame='#5a4a40'):
    """roof billboard; y0..y1 screen lines of the picture"""
    x0, x1, z1, z0 = X(u0), X(u1), Z(y0, d), Z(y1, d)
    g.box(x0 - .08, x1 + .08, d, d + .1, z0 - .08, z1 + .08, paint(frame, .6, .4, .7))
    geo.card(path, (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0, y=d - .012, fade=.18, name='billboard')
    n = max(2, int((x1 - x0) / 1.6))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        g.box(x - .05, x + .05, d + .1, d + .2, z0 - legs, z1, iron())
        g.tube([(x, d + .15, z1 - .3), (x, d + 1.3, z0 - legs)], .03, iron(), 5)
    g.box(x0, x1, d - .5, d, z0 - .16, z0 - .12, wood('#6a5040'))
    for i in range(lamps):
        x = x0 + (x1 - x0) * (i + .5) / lamps
        g.tube([(x, d, z0 - .1), (x, d - .7, z0 - .05), (x, d - .75, z0 + .05)], .015, iron(), 5)
        g.box(x - .14, x + .14, d - .82, d - .68, z0 + .02, z0 + .1, iron())
        geo.light('SPOT', (x, d - .75, z0 + .12), 60, '#ffe0b0', .06, (math.radians(-152), 0, 0), spot=110)


def washing(g, a, b, n=7, sag=.35, skip=()):
    """washing line between two points (metres); baked in place (use K.sprite with type sway for pieces that move)"""
    r = R()
    g.wire(a, b, sag, .008)
    for k in range(n):
        if k in skip:
            continue
        t = (k + .7) / (n + .4)
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        z = a[2] + (b[2] - a[2]) * t - sag * 4 * t * (1 - t)
        garment(g, x, y, z, r.choice(['shirt', 'sheet', 'sock', 'trousers', 'towel', 'dress']), r.choice(['#d8d0c0', '#5a8ac8', '#c85a4a', '#e8c860', '#8ab08a', '#a87ab8', '#e8a0a8']))


def garment(g, x, y, z, kind='shirt', color='#e8e0d0'):
    m = cloth(color)
    w, h = dict(shirt=(.44, .5), sheet=(.7, .75), sock=(.10, .24), trousers=(.34, .68), towel=(.38, .58), dress=(.42, .78))[kind]
    f = lambda u, v, w_=w: (x - w_ / 2 + w_ * u, y + .02 * math.sin(u * 9 + x * 5), z - h * (1 - v))
    if kind == 'shirt':
        g.sheet(lambda u, v: f(u, v, w * .62), 6, 1, m)
        for sd in (-1, 1):
            g.poly([(x + sd * w * .3, y, z), (x + sd * w * .52, y, z - h * .38), (x + sd * w * .38, y, z - h * .44), (x + sd * w * .3, y, z - h * .22)], m)
    elif kind == 'trousers':
        for sd in (-1, 1):
            g.poly([(x + sd * .005, y, z), (x + sd * w / 2, y, z), (x + sd * w * .46, y, z - h), (x + sd * w * .12, y, z - h)], m)
    elif kind == 'dress':
        g.poly([(x - w * .2, y, z), (x + w * .2, y, z), (x + w * .16, y, z - h * .4), (x + w * .5, y, z - h), (x - w * .5, y, z - h), (x - w * .16, y, z - h * .4)], m)
    elif kind == 'sock':
        g.poly([(x - w / 2, y, z), (x + w / 2, y, z), (x + w / 2, y, z - h * .7), (x + w, y, z - h), (x - w * .1, y, z - h), (x - w / 2, y, z - h * .75)], m)
    else:
        g.sheet(f, 8, 1, m)
    for sd in (-1, 1):
        g.box(x + sd * w * .28 - .01, x + sd * w * .28 + .01, y - .03, y + .01, z - .03, z + .05, flat('#d8b070'))


# ================================================================================================= contact sheets
def sheet_windows(K):
    f = Face(0, 640, 20, brick())
    for i, st in enumerate(['sash', 'casement', 'steel', 'arch', 'plain', 'boarded', 'bricked', 'shutters', 'broken']):
        f.win(36 + i * 70, 50, 18, 28, st, lit=i % 2 == 0, head=['stone', 'soldier', 'hood'][i % 3])
    for i, fl in enumerate(['curtain', 'nets', 'blind', 'plant', 'lamp', 'tv', 'cat', 'person', 'fan', 'shelf', 'candles']):
        f.win(30 + i * 57, 112, 18, 30, 'sash', fl, lit=True, head='soldier')
    f.ac(66, 176)
    f.planter(30, 146)
    f.cornice(brackets=6)
    f.done()


sheet_windows.size = (640, 0, 214)


def sheet_doors(K):
    f = Face(0, 640, 40, stucco('#c8b090'))
    f.stoop(40, color='#2a5a6a', number=43)
    f.door(100, style='panel', number=12)
    f.door(150, style='glass', color='#2a2a34')
    f.door(200, style='shop', color='#c5302c', sign='OPEN')
    f.door(250, style='steel', color='#5a6a72')
    f.door(310, w=1.9, style='double', color='#4a5a4a')
    f.door(380, w=2.2, h=2.4, style='roller', color='#8a8e94', transom=0)
    f.door(450, style='plank', color='#7a5236')
    f.awning(478, 560, 130, label='DELI')
    f.lamp(480, 120, 'globe')
    f.lamp(500, 80, 'cage')
    f.lamp(530, 80, 'lantern')
    f.lamp(560, 80, 'gooseneck')
    f.sign(20, 120, 62, 80, 'RAISED')
    f.sign(140, 240, 62, 80, 'NEON', style='neon', bg='#241c30', glow='#5ae0ff')
    f.sign(260, 360, 62, 80, 'PAINTED', style='painted', bg='#2f6a4c', font='Rye-Regular.ttf')
    f.sign(380, 460, 62, 80, 'LIGHTBOX', style='lightbox', bg='#ffd890', fg='#a02028')
    f.blade(600, 90, 34, 46, 'HOTEL', rows=['HOTEL', 'ROOMS', '$12'])
    f.pipe(632)
    f.meter(590)
    f.vent(620, 160)
    f.star(12, 100)
    f.done()


sheet_doors.size = (640, 20, 240)


def sheet_roofs(K):
    f = Face(0, 640, 120, brick('#8f4a3c', '#6d3430'))
    f.cornice()
    f.roof()
    g = f.g
    tank(g, 60, 120)
    chimney(g, 130, 120, pots=3)
    aerial(g, 170, 120)
    aerial(g, 195, 120, style='v')
    dish(g, 230, 120)
    roofvent(g, 270, 120, kind='turbine')
    roofvent(g, 310, 120, kind='box')
    roofvent(g, 350, 120, kind='hood')
    hut(g, 410, 120, 3.)
    coop(g, 480, 120)
    washing(g, (X(500), 1.5, Z(80, 1.5)), (X(630), 1.5, Z(78, 1.5)))
    f.escape(520, 600, [150, 190])
    f.balcony(40, 140, 180)
    f.done()


sheet_roofs.size = (640, 30, 214)
