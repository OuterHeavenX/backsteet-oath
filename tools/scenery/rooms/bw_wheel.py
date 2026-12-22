"""Wheel Pier: planks running out into the sea, and a wheel too big for the screen.

PICTURE  Left half: nothing but rail, lamps and black water, and a bandstand like a lit bird cage. Right half: the lowest third of a wheel whose hub is six
         metres above the top of the picture, a cathedral window made of bulbs.
LIGHT    Main picture: the fair at night. Violet air, amber from bulbs, gold cuts on the sea, wet planks. Mood `dark`: four in the morning, power cut; starlight from above,
         mist, the wheel a drawing in dark blue; the only lamp is the cab of the barge. The twelve strings along the rail come back one by one (lamp1 to
         lamp12, first the ones nearest home) and with the last one the whole wheel. Mood `sunrise`: the first sun of this game that comes from the RIGHT, over the roofs of the
         town; long blue shadows to the left, everything washed and tired.
STORIES  Left to right: END OF THE PIER. WELL DONE.; somebody's rod is still fishing (bucket: BAIT. NOT LUNCH.); a lifebuoy that has worked twice; the forecast (TODAY: SEA.
         TOMORROW: SEA.); mooring posts in knitted hats; the brass strip HIGH WATER, 1953, AND WE DANCED and under it, in the planks, the ring they wore, with nails and letters (after the date N+T too); five pairs of shoes left under the rail, because people dance barefoot;
         the rail mended with the old street sign of Kettle Street; the bandstand of THE HIGH WATERS, LAST WALTZ 11.55, a cardigan over a chair; the programme (WALTZ, WALTZ, SOMETHING FAST,
         WALTZ); the service pole with Otto's extension lead and one loudspeaker; ISLAND DEPARTURES (LOST HAT: STILL LOOKING. HOME: ALWAYS.); the iron ladder to the hub, 164 rungs; the hut with the ONE
         lever; HATS FROM ABOVE; the wind gauge that goes from HAT over WIG and PRAM to SHUT, and next to it a pram with a plush walrus in it; the glass hall: HORSES. THEY KNOW.
         Dawn adds what the night left: the iron ball caught in the spokes like a moon, the chain wound round them, the bent arm over the crushed rail, the barge listing on its ropes with its hold full of
         other people's front doors; Tess's bat, leaned against the bandstand, carefully; the foil of a meatloaf; a wrench; one shoe.

PARTS FOR THE GAME (only built for --final; previews show one still wheel)
  behind the base picture, back to front: gleam (.9995), barge_hull, barge_cab, barge_arm (.9997), legs (.9998), wheel (.9999, type spin, name "wheel", one 30 degree piece used twelve
  times, twelve gondolas hanging on it). So platform, hut, rail, lamps and bandstand need no sprites of their own: they stand in the base picture, in front of all that.
  The barge entries carry `requires='only_for_the_crane'`, a flag that does not exist: boss_crane.gd takes file, x, y, pivot and density from room.json and moves them itself."""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from district.boardwalk import HOURS, dark, dawn, night, pick
from kit import art2d
from kit import life
from kit import pier as pr
from kit import skysea as ss
from kit import street as st
from kit import water as wt
from kit.arch import *
from scn import core, geo, rig
from scn.all import *
from scn.shade import Sh, cached

FINAL = any(q in sys.argv for q in ('--final', '--post', '--redo')) or bool(os.environ.get('WHEEL_PARTS'))      # then wheel, legs and barge are pictures of their own
DEN = 3.                                                        # texels per unit of the final pictures (make.py: 3, or --d)
if '--d' in sys.argv and float(sys.argv[sys.argv.index('--d') + 1]) != 1:
    DEN = float(sys.argv[sys.argv.index('--d') + 1])
PREVIEW = ['nico', 'tess', 'townb', 'dogs_heavy', 'towna']
TAU = 2 * math.pi


def light_fair(K):
    night(K, .92, .40)


def light_dark(K):
    dark(K, .80)


def light_dawn(K):
    """the district's dawn, a little lower and with something to shine through: the iron of the glass hall, which goes on towards us just outside the
    picture, draws its window on the planks, and the lamps and the rail of the near edge lay long shadows to the left (casters the camera does not see)"""
    rig.sky('#9ac4d8', '#f0d4cc', '#7c88a8', .92)
    rig.sun((-1.50, .50, -.52), 9.2, '#ffd29a', .9)
    for u, w in ((1980, 5200), (1500, 1500)):                    # and it is brighter the nearer you come to it
        q = geo.light('AREA', (X(u), -9., 5.5), w, '#ffc890', 5.)
        geo.aim(q, (X(u - 420), -8.5, 0.))
        q.visible_glossy = False
    with grab() as o:
        pr.rail(K, 60, 2700, y=380, mends=None)
        for i in range(17):
            pr.lamp(K, 130 + i * 158 + (i % 3) * 9, y=379)
        g, x, m = G('window of the hall'), X(1932), flat('#222222')
        for i in range(10):
            g.box(x - .05, x + .05, D(222 + i * 19) - .10, D(222 + i * 19) + .10, 0, 5.6, m)
        for z in (1.0, 2.15, 3.05, 4.3, 5.6):
            g.box(x - .05, x + .05, D(400), D(222), z - .045, z + .045, m)
        g.box(x - .05, x + .05, D(400), D(222), 0, .95, m)
        g.build()
    for q in o:
        q.visible_camera = q.visible_diffuse = q.visible_glossy = False


def _strips(mood):
    """lamp1 .. lamp12: one string of bulbs, its planks, its piece of rail; each is painted with all earlier ones lit"""
    d = {}
    for n in range(1, 13):
        x0, x1 = pr.string_x(n)
        r = (x0 - 80, x1 + 80, 84, 356)
        if n == 12 and mood == 'dark':                          # with the last one the wheel comes on: its light lies on everything to the right
            r = (1000, 1920, -28, 388)
        d[f'lamp{n}'] = dict(region=r, requires=f'a4_lamp{n}', **(dict(over=f'lamp{n - 1}') if n > 1 else {}))
    return d


light = light_fair
LOOK = dict(HOURS['night']['LOOK'], exposure=1.12)
META = HOURS['night']['META']
LIGHTMAP = dict(level=.88, floor=.66, tint=(1.04, 1., .97))
LAYERS = pick('night', 'sea', 'coast')
STATES = dict(n_and_t=dict(region=(478, 522, 286, 312), requires='a4_dance_done', entry=True, moods=(None,)))      # two new letters in the ring of 1953 (ring_1953)
MOODS = dict(
    dark=dict(requires='a4_dark & !boss_georgina', light=light_dark, LOOK=dict(HOURS['dark']['LOOK'], exposure=1.16), META=HOURS['dark']['META'],
              LIGHTMAP=HOURS['dark']['LIGHTMAP'], LAYERS=pick('dark', 'sea', 'coast', 'mist'), STATES=_strips('dark')),
    sunrise=dict(requires='boss_georgina & !act4_done', light=light_dawn, LOOK=HOURS['dawn']['LOOK'], META=HOURS['dawn']['META'],
                 LIGHTMAP=HOURS['dawn']['LIGHTMAP'], LAYERS=pick('dawn', 'sea', 'coast'), STATES=_strips('sunrise')))

WX, WY, WR, SQ = 1500., -190., 400., .951                       # the wheel: hub, radius, flattening of the camera
WD, Q = pr.WHEEL_D, 400 / 28 / 14.29                            # its depth, its scale in the kit
k_ = lambda n: 1880 - pr.STRING * n                             # the grid of posts, lamps and strings
HP = 4.1                                                        # height of the tall lamps that carry the strings


def fair(K): return K.mood is None
def upto(K): return 12 if fair(K) else int(K.state[4:]) if K.state and K.state.startswith('lamp') else 0
def wheel_on(K): return upto(K) == 12


# ================================================================================================= helpers
def board(rows, u, y, w, h, d=None, legs=(), bg='#efe4cc', fg='#7a2c34', head=None, font_='BebasNeue-Regular.ttf', frame='#6a4a3a', rot=0., foot=214, border=False, wear=.4, glow=0., pad=.07, name='sign sharp'):
    """painted board, middle (u, y), w x h units, on wooden legs at u + legs"""
    d = D(213) - .10 if d is None else d
    z, W, H = Z(y, d), w / 28, h / 26.63
    g = G('board')
    n0 = len(g.v)
    fr = wood(frame)
    g.box(X(u) - W / 2 - .04, X(u) + W / 2 + .04, d, d + .04, z - H / 2 - .04, z + H / 2 + .04, fr)
    for q in legs:
        g.box(X(u + q) - .035, X(u + q) + .035, d + .045, d + .10, 0, z + H / 2 + .02, fr)
    g.build()
    return geo.card(pr.placard(tuple(rows), int(w * 6), int(h * 6), bg, fg, head=head, font_=font_, border=border, wear=wear, pad=pad), X(u), z, W, H, d - .006, .8, glow=glow, rot=rot, name=name)


def bend(g, f, n0=0):
    """sends every point of g through f(x, y, z)"""
    g.v[n0:] = [f(*p) for p in g.v[n0:]]


def links(g, pts, r=.055, m=None):
    """iron chain along points in metres"""
    m, last = m or metal('#4a4650', .5, .5, .6), None
    for i, p in enumerate(pr._along(pts, r * 2.3)):
        if last:
            v = [b - a for a, b in zip(last, p)]
            q = [tuple(last[j] + v[j] * t for j in range(3)) for t in (-.15, 1.15)]
            if i % 2:
                g.tube(q, r * .62, m, 5)
            else:
                g.tube(q, r * .36, m, 4)
        last = p


def pennants(K, a, b, sag=9, d=None, seed=0):
    """a line of small flags between two screen points"""
    d = D(213) if d is None else d
    r = random.Random(seed)
    cs = ['#c8483c', '#efe4cc', '#3f7f90', '#d8a03c', '#c86a80']
    n = max(4, round(abs(b[0] - a[0]) / 11))
    at = lambda t: (X(a[0] + (b[0] - a[0]) * t), d, Z(a[1] + (b[1] - a[1]) * t + sag * 4 * t * (1 - t), d))
    g = G('pennants noink')
    g.tube([at(i / 16) for i in range(17)], .010, flat('#1c1a22'), 4)
    for i in range(n):
        p, q = at((i + .18) / n), at((i + .82) / n)
        m = ((p[0] + q[0]) / 2 + r.uniform(-.03, .03), d - r.uniform(.02, .10), (p[2] + q[2]) / 2 - .30)
        g.poly([p, q, m], cloth(cs[(i + seed) % 5]))
    g.build()


@art2d.cached
def slivers(kind='fair', w=600, h=58, seed=1):
    """what the lights do on the water: short level strokes, denser and shorter near the horizon"""
    r, k = random.Random(seed), 4
    im = Image.new('RGBA', (w * k, h * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if kind == 'fair':
        cols, n, spots = ['#ffc468', '#ffb04a', '#ffe0a0', '#ffc468', '#ff8aa0', '#8ae0c0'], 520, [(r.uniform(0, w), r.uniform(8, 26)) for _ in range(int(w / 42))]
    elif kind == 'dark':
        cols, n, spots = ['#7f9ad8', '#a8c0f0', '#5a74b8'], 150, [(r.uniform(0, w), 80) for _ in range(4)]
    else:
        cols, n, spots = ['#fff0c8', '#ffe0b0', '#ffffff', '#ffd8c0'], 300, [(w * (.55 + .45 * r.random()), r.uniform(40, 90)) for _ in range(6)]
    for i in range(n):
        t = r.random() ** 1.3
        x0, s = r.choice(spots)
        x, y, l = r.gauss(x0, s * (.5 + t)), 2 + t * (h - 6), (2 + 9 * t) * r.uniform(.5, 1.6)
        c, a = r.choice(cols), int((230 if kind != 'dark' else 120) * r.uniform(.35, 1) * (1 - .45 * t))
        th = (.5 + .9 * t) * k
        d.ellipse(((x - l / 2) * k, y * k - th / 2, (x + l / 2) * k, y * k + th / 2), fill=(*[int(c[j:j + 2], 16) for j in (1, 3, 5)], a))
    return im


def gleam(K):
    kind = 'fair' if fair(K) else K.mood
    for i, (u0, w) in enumerate(((0, 560), (560, 560), (1120, 760))):
        d, h = 14., 56
        f = slivers(kind, w, h, 3 + i)
        c = geo.card(f, X(u0 + w / 2), Z(151 + h / 2, d), w / 28, h / 26.63, d, name='gleam noink flat')
        c.data.materials[0] = ss.shown(K, f)
        K.sprite(f'gleam{i}', 'drift', u0 + w / 2, 151, [c], to=[(5, -6, 5)[i], 0], period=(7, 9, 8)[i], bob=[.8, 3.6 + i * .5, 0], parallax=.9995)


# ================================================================================================= the wheel
def recolour(objs, lit):
    """the kit's cream iron is so light that the bulbs drown in it: at night it is old bronze, and every second bulb of the rim and the spokes is a big one"""
    dark_ = {paint('#ddd0b6', .5, .5, .55, under='#8a5a40'): paint('#9a7c70', .5, .5, .55, under='#6a4038') if not K_().mood else paint('#8f94a8', .5, .5, .55, under='#6a5058') if K_().mood == 'dark' else None,
             paint('#b2473e', .5, .5, .55, under='#ddd0b6'): paint('#9c3440', .5, .5, .5, under='#6a4038') if K_().mood != 'sunrise' else None}
    for o in objs:
        if o.type == 'MESH':
            for i, m in enumerate(o.data.materials):
                if dark_.get(m):
                    o.data.materials[i] = dark_[m]


def K_():
    return core.K


def big_bulbs(t0, t1, lit):
    R_, g = WR / 28, G('big bulbs')
    P = lambda r, t: (X(WX) + r * R_ * math.sin(math.radians(t)), WD - .16, Z(WY, WD) - r * R_ * math.cos(math.radians(t)))
    n = round((t1 - t0) / 2.5)
    pr._bulbs(g, [P(1., t0 + 2.5 * (i + .5)) for i in range(n)], lit, (pr.AMBER, pr.WHITE), .105, 2.2)
    m = round((t1 - t0) / 15)
    for k in range(m):
        t = t0 + 15 * k + (0 if t0 == -15 else 0)
        pr._bulbs(g, [P(.45 + .075 * j, t) for j in range(7)], lit, (pr.WHITE, pr.AMBER), .085, 2.2)
        for q, rr in ((.838, .075), (.684, .06)):
            pr._bulbs(g, [P(q, t + 7.5)], lit, (pr.ROSE, pr.MINT) if k % 2 else (pr.MINT, pr.ROSE), rr, 2.2)
        pr._bulbs(g, [P(.62, t + 15 * (j + .5) / 4) for j in range(4)], lit, (pr.AMBER,), .07, 2.2)
    g.build()


def lamps_of_wheel(k=1.):
    R_ = WR / 28
    for t in (-44, 0, 44):
        light_('POINT', (X(WX) + .84 * R_ * math.sin(math.radians(t)), WD - 2.6, Z(WY, WD) - .84 * R_ * math.cos(math.radians(t))), 145 * k, '#ffc070', .9)


def light_(kind, at, power, c, size=.2):
    o = geo.light(kind, at, power, c, size)
    o.visible_glossy = False
    return o


def car(K, i, t, lit):
    """gondola number i of the wheel at t degrees from the lowest point"""
    R_, a = WR / 28, math.radians(t)
    rr, xc, zc = R_ - 1.36 * Q, X(WX), Z(WY, WD)
    x, z, dg = xc + rr * math.sin(a), zc - rr * math.cos(a), WD - .62 * Q
    with grab() as o:
        g = G('gondola pin')
        g.tube([(x, WD, z), (x, dg + .05, z)], .05, metal('#4a5058', .4, .4, .4), 7)
        if lit:                                                 # a glowing shade under the canopy; a sprite cannot bring a lamp
            g.lathe([(.05, 0), (.15, -.10), (.13, -.13), (0, -.13)], x, dg, z - .46, emit('#ffd08a', 60, 2.2, True), 10)
        g.build()
    return o + pr.gondola(K, U(x), SY(z, dg), pr.ISLANDS[i], pr.TUBS[i % 6], dg, Q, lit, None, 0)


def wheel_parts(K, lit, tag, speed, **gate):
    """the turning wheel for the engine: one 30 degree piece (12 copies) and what hangs on it"""
    if K.state:                                                 # a state takes the moving parts over from its mood: only their names count
        for n in [f'gon{tag}_{i}' for i in range(12)] + ['wheel' + tag]:
            K.sprite(n, 'still', WX, WY, [])
        return
    hang = []
    yb = WY + SQ * (WR - 1.36 * Q * 28)
    files, piv = [], None
    for j in range(12):
        i = (3 - j) % 12                                        # the engine counts clockwise from the right, the kit from the bottom to the right
        o = car(K, i, 0, lit)
        n = f'gon{tag}_{i}'
        K.sprite(n, 'still', WX, yb, o, requires='only_for_the_wheel')
        files.append(f'sp_{n}.webp')
        b = geo.bounds(o, pad=2)
        p = [round((WX - math.floor(b[0])) * DEN, 1), round((yb - math.floor(b[2])) * DEN, 1)]   # make.py cuts at whole units
        piv = piv or p
    hang.append(dict(files=files, pivot=piv, count=12, r=round(WR - 1.36 * Q * 28, 2), density=DEN, swing=.035, **gate))
    with grab() as o:
        g, gb = G('wheel segment'), G('wheel segment bulbs')
        pr._wheel(g, gb, X(WX), Z(WY, WD), WR / 28, WD, -15, 15, lit)
        g.build(), gb.build()
        big_bulbs(-15, 15, lit)
    recolour(o, lit)
    K.sprite('wheel' + tag, 'spin', WX, WY, o, speed=speed, copies=12, squash=SQ, parallax=.9999, hang=hang, **gate)
    K.sprites[-1]['more']['name'] = 'wheel'                     # the name the story knows it by (set_spin)


def big_wheel(K):
    lit = wheel_on(K)
    with grab() as legs:
        pr.wheel(K, WX, WY, WR, ring=False, gondolas=False, glow=False)
    if FINAL:
        K.sprite('legs', 'drift', WX, 214, legs, to=[0, 0], period=60, parallax=.9998)
        if fair(K):
            wheel_parts(K, True, '', 4.)
        else:
            on = 'a4_lamp12 & ' + ('a4_dark' if K.mood == 'dark' else 'boss_georgina')
            wheel_parts(K, False, '_off', 0., unless='a4_lamp12')
            wheel_parts(K, True, '', 0., requires=on)
    else:
        with grab() as o:
            g, gb = G('wheel'), G('wheel bulbs')
            pr._wheel(g, gb, X(WX), Z(WY, WD), WR / 28, WD, -75, 75, lit)
            g.build(), gb.build()
            big_bulbs(-75, 75, lit)
        recolour(o, lit)
        for i in (10, 11, 0, 1, 2):
            car(K, i, (i * 30 + 180) % 360 - 180, lit)
    if lit and K.mood != 'sunrise':
        lamps_of_wheel(1. if fair(K) else 1.25)
    if fair(K):
        for t in (-32, 0, 32):
            K.glow(WX + .86 * WR * math.sin(math.radians(t)), min(168, WY + .86 * WR * SQ * math.cos(math.radians(t))), 96, '#ffc068', .15)
    elif K.mood == 'dark' and K.state is None:
        for t in (-32, 0, 32):
            K.glow(WX + .86 * WR * math.sin(math.radians(t)), min(168, WY + .86 * WR * SQ * math.cos(math.radians(t))), 100, '#ffc068', .17, requires='a4_lamp12 & a4_dark')


def climb(K):
    """the iron ladder from the platform up to the hub, 164 rungs, with a cage of hoops; Tess runs up here"""
    x, d, m, y = X(1459), D(218) + .42, pr._iron('#c8a050'), pr._iron('#4d8480')
    g = G('ladder')
    for sd in (-1, 1):
        g.tube([(x + sd * .24, d, .30), (x + sd * .24, d, 10.4)], .035, y, 6)
    for i in range(40):
        g.tube([(x - .24, d, .55 + i * .25), (x + .24, d, .55 + i * .25)], .017, m if i % 5 else paint('#efe4cc'), 5)
    for i in range(9):                                          # the cage starts above a man's head
        z = 2.75 + i * .85
        g.tube([(x - .24, d, z), (x - .34, d - .28, z), (x - .18, d - .52, z), (x + .18, d - .52, z), (x + .34, d - .28, z), (x + .24, d, z)], .018, y, 4)
    for q, b in ((-.33, -.28), (0, -.53), (.33, -.28)):
        g.tube([(x + q, d + b, 2.75), (x + q, d + b, 10.4)], .013, y, 4)
    for z in (3.4, 6.6):                                        # held by a strut from the lamp beside it
        g.tube([(x - .24, d, z), (X(k_(7)), D(213), z - .15)], .028, y, 5)
    g.build()
    board(('TO THE TOP', '164 RUNGS', 'NO OVERTAKING'), 1459, 164, 34, 25, d - .56, bg='#efe4cc', fg='#2f5a6a', head='#b2473e')


def bow(K, lit):
    """iron arch over the platform between two of the tall lamps; it carries the strings where a pole would stand in the way"""
    a, b, d = X(k_(7)), X(k_(5)), D(213)
    c, y = (a + b) / 2, pr._iron('#3f6e72')
    z0 = HP - .9
    f = lambda t, k=1.: (a + (b - a) * t, d, z0 + .9 * k * math.sin(math.pi * t) ** .7)
    g = G('arch over the platform')
    g.tube([f(i / 24) for i in range(25)], .045, y, 7)
    g.tube([f(i / 24, .62) for i in range(25)], .030, y, 6)
    for i in range(1, 12):
        g.tube([f(i / 12, .62), f((i + (.5 if i % 2 else -.5)) / 12)], .015, y, 4)
    zt = z0 + .95
    st_ = [(c + r * math.sin(i * math.pi / 5), zt + .30 + r * math.cos(i * math.pi / 5)) for i in range(10) for r in ((.34, .15)[i % 2],)]
    g.slab(st_[::-1], d - .05, d + .02, paint(pr.GOLD, .35, .4, .3, metal=.3))
    g.tube([(c, d, z0 + .5), (c, d, HP - .52)], .02, y, 5)
    g.build()
    if fair(K):
        g = G('arch bulbs')
        pr._bulbs(g, [(p[0], d - .06, p[2]) for p in (f((i + .5) / 17) for i in range(17))], lit, (pr.WHITE, pr.AMBER), .045)
        g.build()


# ================================================================================================= the twelve strings
def strings(K):
    n = upto(K)
    y = pr.hook_y(213, HP)
    for k in (1, 3, 5, 7, 9, 11, 13):
        pr.lamp(K, k_(k), h=HP, lit=fair(K), power=70, glow=False)
    for k in (2, 8, 10):
        pr.hook_pole(K, k_(k), h=HP)
    g = G('mast on the hut')
    d = D(213)
    g.tube([(X(k_(4)), d, 2.7), (X(k_(4)), d, HP - .45)], .03, pr._iron('#3f6e72'), 6)
    g.ball(X(k_(4)), d, HP - .42, .06, paint(pr.GOLD), 8)
    g.build()
    bow(K, fair(K))
    for i in range(1, 13):
        a, b = pr.string_x(i)
        on = i <= n
        pr.lamp_string(K, a, b, y, 7, lit=on, colors=pr.FAIR, power=85 if fair(K) else 0, glow=False,
                       chase=f'run{i}' if fair(K) and i in (2, 9) else None)
        if on and not fair(K):                                  # a cone straight down: its light ends where the picture of its state ends
            o = geo.light('SPOT', (X((a + b) / 2), D(213) - .9, 3.9), 1500 if K.mood == 'dark' else 90, '#ffc476', .3, (math.radians(-4), 0, 0), spot=88)
            o.data.spot_blend, o.visible_glossy = .9, False
        if fair(K):
            if i % 2:
                K.glow((a + b) / 2, y + 26, 52, '#ffce88', .13)
        elif K.state is None:                                  # the condition is written longer than the state's own, so that no state switches it off
            K.glow((a + b) / 2, y + 30, 46, '#ffce88', .22 if K.mood == 'dark' else .08, requires=f'a4_lamp{i} & {"a4_dark" if K.mood == "dark" else "boss_georgina"}')


# ================================================================================================= the barge of Crane & Daughter
@art2d.cached
def hull_name(v=3):
    """CRANE is as old as the ship; & DAUGHTER was added in another year with another brush"""
    k = 6
    im = Image.new('RGBA', (176 * k, 25 * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = art2d.font('AlfaSlabOne-Regular.ttf', 22 * k // 1)
    f1 = art2d.fit(d, 'CRANE', 'AlfaSlabOne-Regular.ttf', 66 * k, 24 * k)
    f2 = art2d.fit(d, '& DAUGHTER', 'AlfaSlabOne-Regular.ttf', 104 * k, 24 * k)
    d.text((2 * k, 12.5 * k), 'CRANE', fill='#c4b69c', font=f1, anchor='lm')
    d.text((174 * k, 13 * k), '& DAUGHTER', fill='#e2d4b6', font=f2, anchor='rm')
    r, a = random.Random(4), im.getchannel('A')
    q = ImageDraw.Draw(a)
    for _ in range(420):                                       # thirty years of quays
        x, y, w = r.uniform(0, 176 * k), r.uniform(0, 25 * k), r.uniform(1, 11)
        q.ellipse((x, y, x + w * r.uniform(1, 3), y + w * .6), fill=0)
    for _ in range(26):
        x = r.uniform(0, 176 * k)
        q.line((x, r.uniform(0, 80), x + r.uniform(-60, 60), r.uniform(60, 150)), fill=0, width=r.choice((1, 2, 3)))
    im.putalpha(a.filter(ImageFilter.GaussianBlur(.8)))
    return im


DOORS = [('#c8483c', '14'), ('#3f7f90', '9'), ('#d8a03c', '22'), ('#4f8a5c', '3'), ('#7a5a90', '17'), ('#efe4cc', '5'), ('#c86a80', '30'), ('#3a5a8a', '11')]


@cached
def sheen(c='#dfe8ff', a=.05, band=.13):
    """the pane of a cut-out picture: even, with two slanting streaks of light. Real glass leaves grain in a picture that is see-through"""
    s = Sh('sheen')
    p = s.xyz(s.pos())
    u = s.sub(p[0], s.mul(p[2], .42))
    f = s.fract(s.mul(u, .62))
    k = s.add(s.mul(s.smooth(f, .30, .36), s.smooth(f, .58, .52)), s.mul(s.mul(s.smooth(f, .64, .67), s.smooth(f, .74, .71)), .7))
    e, t, m = s.n('ShaderNodeEmission', {'Color': lin(c), 'Strength': .8}), s.n('ShaderNodeBsdfTransparent'), s.n('ShaderNodeMixShader')
    s.set(m.inputs[0], s.add(a, s.mul(k, band)))
    for i, q in ((1, t), (2, e)):
        s.t.links.new(q.outputs[0], m.inputs[i])
    s.t.links.new(m.outputs[0], s.out.inputs[0])
    s.m.cycles.emission_sampling = 'NONE'
    return s.m


def barge(K, u, y=232, d0=3.2, lit=True, tilt=0., arm=True):
    """the salvage barge, middle of the glass cab at u, waterline at y: a hold full of front doors at the stern, the cab (y 125 to 200), the crane before it.
    returns (hull with the back of the cab, front of the cab, arm): she stands between the first two"""
    X_, z0, ct, sn = X(u), Z(y, d0), math.cos(tilt), math.sin(tilt)
    P = lambda a, b, h: (X_ + a * ct + h * sn, d0 + b, z0 + h * ct - a * sn)
    bl, rust, cr = paint('#2b2936', .5, .5, .5, under='#8a4e36'), metal('#8a5642', .6, .9, .6), paint('#d6c9aa', .5, .6, .7, under='#7a4632')
    H, S0, S1, T = 1.2, -8.7, 5.9, 2.72
    with grab() as hull:
        g = G('barge hull')
        g.slab([(S0 + .4, -.5), (S1 - 1.2, -.5), (S1 - .1, .7), (S1 + .1, H + .5), (S1 - .9, H), (S0, H), (S0, .5)], 0, 2.6, bl)
        g.box(S0 - .05, S1 - .8, -.07, 0, H - .09, H + .04, rust)
        g.box(S0 + .3, S1 - 1.3, -.012, 0, .0, .15, paint('#7a3230', .6, .6, .7))
        g.box(S0 + .15, -1.95, .06, .16, H + .04, T, bl), g.box(S0 + .10, -1.90, .0, .22, T, T + .10, rust)           # the hold
        for a in (S0 + .12, -2.02):
            g.box(a, a + .1, .16, 2.4, H + .04, T, bl)
        g.box(S0 + .2, -2.0, 2.4, 2.5, H, T - .1, bl)
        for i in range(8):
            a = S0 + 1.0 + i * 1.75
            g.ring(a, 0, .55, .17, .31, -.17, -.02, flat('#1f1c26', .95), 14)
        g.box(-1.62, 1.62, 1.86, 1.92, H, H + 2.66, roomwall('#a88a68', '#ffb45c', 2.3 if lit else .10, 0., 4.))
        g.box(-1.62, 1.62, .2, 1.92, H, H + .05, wood('#6a4a3a'))
        for a in (-1.66, 1.60):
            g.box(a, a + .06, .2, 1.92, H, H + .6, cr), g.box(a, a + .06, 1.0, 1.06, H, H + 2.62, cr)
        g.lathe([(.20, 0), (.22, .5)], -.95, 1.35, H + .05, wood('#7a4038'), 10)
        g.lathe([(.24, 0), (.24, .07), (0, .10)], -.95, 1.35, H + .55, cloth('#8a3038'), 12)
        for i in range(3):                                      # three levers, worn bright
            g.tube([(.55 + i * .24, 1.2, H + .05), (.50 + i * .26, 1.1, H + 1.15)], .028, chrome(), 5)
            g.ball(.50 + i * .26, 1.1, H + 1.19, .065, flat(('#d8382c', '#e8c040', '#3a3a44')[i], .3), 8)
        g.box(.42, 1.30, 1.35, 1.75, H + .05, H + .72, paint('#4a6a6a', .5, .6, .5))
        for i in range(3):
            g.lathe([(.11, 0), (.11, -.03), (0, -.03)], .58 + i * .28, 1.34, H + .52, flat('#efe4cc', .4), 12, 'y')
        g.box(-.42, -.14, 1.83, 1.855, H + 1.62, H + 1.98, brass())                                                  # a man and a girl of nine
        g.box(-.39, -.17, 1.822, 1.83, H + 1.65, H + 1.95, flat('#d8c8a4', .8))
        g.box(-.34, -.27, 1.816, 1.822, H + 1.65, H + 1.90, flat('#4a4044')), g.box(-.25, -.19, 1.816, 1.822, H + 1.65, H + 1.80, flat('#8a6a5a'))
        g.tube([(1.28, 1.80, H + 2.0), (1.28, 1.80, H + 1.45)], .012, flat('#1c1a22'), 4)
        # crane platform, winch, frame, rail, red mast lamp
        g.lathe([(.90, 0), (.90, .22), (.74, .30), (.74, .62), (0, .62)], 3.35, 1.1, H, rust, 18)
        g.lathe([(.36, -.55), (.36, .55)], 4.75, 1.1, H + .55, wt.manila('#8a7a68'), 14, 'y')
        for q in (-.6, .6):
            g.lathe([(.50, -.03), (.50, .03), (0, .03)], 4.75, 1.1 + q, H + .55, rust, 16, 'y')
        yel = paint('#d09c3c', .5, .8, .7, under='#7a4632')
        for b in (.75, 1.45):
            g.tube([(3.2, b, H + .5), (2.1, 1.1, 5.35)], .055, yel, 5), g.tube([(1.75, b, H + .1), (2.1, 1.1, 5.35)], .055, yel, 5)
        g.tube([(S0 + .3, .5, H), (S0 + .3, .5, 5.2)], .035, iron(), 5)
        for a in (4.3, 5.0, 5.6):
            g.tube([(a, .1, H + (.1 if a < 5.5 else .3)), (a, .1, H + 1.0)], .022, iron(), 4)
        g.tube([(3.9, .1, H + .98), (5.6, .1, H + 1.02)], .018, iron(), 4)
        r = random.Random(12)
        a = S0 + .55                                            # the doors, leaning on each other
        while a < -2.9:
            c, n = DOORS[int(a * 7) % 8]
            ln, hh, b = r.uniform(-.16, .10), r.uniform(1.05, 1.55), .7 + r.uniform(0, 1.1)
            zb = T - .35
            f = lambda p, q: (a + p + q * ln, zb + q)
            m, md = paint(c, .5, .5, .6, under='#d8c8a8'), paint(shade(c, -.28), .5, .5, .6)
            g.slab([f(0, -.4), f(.78, -.4), f(.78, hh), f(0, hh)], b, b + .06, m)
            for p in (.10, .43):
                g.slab([f(p, hh - .62), f(p + .25, hh - .62), f(p + .25, hh - .10), f(p, hh - .10)], b - .012, b - .002, md)
            g.ball(a + .70, b - .04, zb + hh - .95, .045, brass(), 7)
            nx, nz = f(.39, hh - .78)
            g.box(nx - .10, nx + .10, b - .02, b - .004, nz - .075, nz + .075, brass())
            a += r.uniform(.55, .95)
        bend(g, P)
        g.build()
        c = geo.card(hull_name(), *[P(-5.3, 0, 2.02)[i] for i in (0, 2)], 6.35, .98, d0 + .045, .85, glow=.16 if K.mood == 'dark' else .05, rot=-tilt, name='hull name sharp')
        g = G('barge lamps')
        if lit:
            g.lathe([(.04, .16), (.26, .02), (.27, 0), (0, -.02)], .1, 1.2, H + 2.42, emit('#ffd08a', 46, 2.3, True), 14)
        if lit:                                                 # a work lamp over the hold
            g.tube([(-2.0, .6, H + 2.9), (-2.5, .5, H + 3.3), (-3.1, .4, H + 3.2)], .025, iron(), 5)
            g.lathe([(.03, .14), (.16, .02), (.17, 0), (0, -.02)], -3.1, .4, H + 3.05, emit('#ffc880', 60, 2.2, True), 12)
        g.ball(S0 + .3, .5, 5.28, .09, emit('#ff5a48', 30, 2.4, True) if lit else flat('#8a3a34', .3), 9)
        bend(g, P)
        g.build()
    with grab() as cab:
        g = G('barge cab')
        z = H
        g.box(-1.66, 1.66, .10, .20, z, z + .60, cr), g.box(-1.72, 1.72, .04, .22, z + .58, z + .67, rust)
        g.box(-1.80, 1.80, .0, 2.05, z + 2.62, z + 2.80, cr)
        for i in range(5):
            a = -1.62 + 3.24 * i / 4
            g.box(a - .035, a + .035, .10, .17, z + .66, z + 2.63, cr)
        g.box(-1.62, 1.62, .105, .165, z + 2.10, z + 2.15, cr)
        g.box(-1.5, -.2, .085, .10, z + .16, z + .44, paint('#7a3230', .5, .6, .6))
        g.quad(-1.60, 1.60, z + .68, z + 2.60, .14, sheen())
        g.lathe([(.0, -.26), (.20, -.22), (.23, .20), (.20, .22)], -.95, .6, z + 3.04, iron(), 14, 'y')               # the searchlight on the roof
        g.tube([(-.95, .6, z + 2.8), (-.95, .6, z + 2.9)], .05, iron(), 6)
        g.lathe([(0, -.02), (.18, -.02), (.18, 0)], -.95, .36, z + 3.04, emit('#fff0c8', 10, 2.6) if lit else flat('#a8b0b8', .15), 14, 'y')
        g.lathe([(.10, 0), (.05, .10), (.05, .22), (.07, .24), (0, .24)], 1.0, .7, z + 2.8, brass(), 10)               # its horn
        bend(g, P)
        g.build()
    jib = []
    if arm:
        with grab() as jib:
            g = G('barge arm')
            yel = paint('#d09c3c', .5, .8, .7, under='#7a4632')
            p0, tip = P(3.35, 1.1, H + .55), P(6.3, -2.6, 11.6)
            pr._lattice(g, p0, tip, .95, .42, yel, 18, .05, .9)
            g.lathe([(0, -.42), (.20, -.42), (.20, .42), (0, .42)], *p0, rust, 12, 'y')
            g.lathe([(0, -.2), (.30, -.2), (.22, 0), (.30, .2), (0, .2)], *tip, rust, 14, 'y')
            g.build()
            if lit:                                             # three small lamps along the arm, so that it reads against the night
                g = G('arm lamps')
                for t in (.30, .55, .80):
                    q = [p0[j] + (tip[j] - p0[j]) * t for j in range(3)]
                    g.ball(q[0] + .30, q[1] - .3, q[2], .055, emit('#ff6a50' if t > .7 else '#ffd08a', 20, 2.3, True), 7)
                g.build()
    return hull, cab, jib


def the_barge(K):
    """near barge: her pictures for the crane fight. In previews she lies there in the dark, or with BARGE=x in the environment"""
    show = os.environ.get('BARGE')
    if K.mood == 'sunrise' or not (FINAL or show or K.mood == 'dark'):
        return
    u = float(show or (300 if fair(K) else 500)) if not FINAL else 300. if fair(K) else 500.
    if K.state and FINAL:
        for n in ('barge_hull', 'barge_cab', 'barge_arm'):
            K.sprite(n, 'still', u, 232, [])
        return
    hull, cab, jib = barge(K, u)
    pivot = (u + 3.35 * 28, SY(Z(232, 3.2) + 1.75, 4.3))
    tip = [round(2.95 * 28, 1), round(SY(Z(232, 3.2) + 11.6, .6) - pivot[1], 1)]                 # where the arm points in its picture: the game turns it (crane_rig.gd draws its ropes)
    for n, o, x, y in (('barge_hull', hull, u, 232), ('barge_cab', cab, u, 232), ('barge_arm', jib, *pivot)):
        K.sprite(n, 'still', x, y, o, parallax=.9997, requires='only_for_the_crane')
        K.sprites[-1]['more']['name'] = n
    K.sprites[-1]['more']['tip'] = tip


def wreck(K):
    """what the wheel has left of it: the barge lists on her ropes behind the bench, the arm lies over the crushed rail with its nose on the planks at x 1150, the ball hangs in the spokes"""
    barge(K, 1036, 214, 7.2, False, .055, False)
    yel, rust = paint('#d09c3c', .5, .8, .7, under='#7a4632'), metal('#8a5642', .6, .9, .6)
    g = G('fallen arm')
    a, b, c = (X(1108), 7.6, Z(176, 7.6)), (X(1141), .45, 1.12), (X(1172), D(250), .30)
    pr._lattice(g, a, b, .95, .75, yel, 9, .05, .9)
    pr._lattice(g, b, c, .75, .42, yel, 7, .05, .9)
    # its nose is an open wheel in a fork, in the yellow of the arm: one looks through the spokes at the planks (a closed one was taken for a second ball)
    px, pd, pz, pr_ = c[0] + .22, c[1] - .10, .45, .43
    for y0, y1, r0, r1, m in ((-.080, -.050, .31, .43, yel), (.050, .080, .31, .43, yel), (-.050, .050, .29, .365, rust), (-.095, .095, .045, .115, yel)):
        g.ring(px, pd, pz, r0, r1, pd + y0, pd + y1, m, 30)
    for i in range(5):
        t = .5 + i * TAU / 5
        g.tube([(px + .09 * math.cos(t), pd, pz + .09 * math.sin(t)), (px + .33 * math.cos(t), pd, pz + .33 * math.sin(t))], .034, yel, 6)
    for y0, y1 in ((-.150, -.115), (.115, .150)):               # the fork: two flat irons from the arm to the axle
        g.slab([(px - .56, pz + .30), (px - .02, pz - .085), (px + .085, pz - .02), (px + .06, pz + .085), (px - .46, pz + .46)], pd + y0, pd + y1, yel)
    g.tube([(px, pd - .19, pz), (px, pd + .17, pz)], .045, iron(), 10)
    g.ball(px, pd - .19, pz, .062, iron(), 8)
    g.build()
    R_ = WR / 28
    at = lambda r, t, o=0.: (X(WX) + r * R_ * math.sin(math.radians(t)), WD - .35 - o, Z(WY, WD) - r * R_ * math.cos(math.radians(t)))
    g = G('ball')
    e = at(.80, -22.5, .25)
    g.ball(*e, .66, metal('#4a4852', .5, .45, .6), 28)
    for q in (-.30, .0, .30):
        g.lathe([(math.sqrt(.66 ** 2 - q * q) + .006, -.02), (math.sqrt(.66 ** 2 - q * q) + .006, .02)], e[0], e[1], e[2] + q, rust, 26)
    g.lathe([(.14, 0), (.14, .16), (.08, .24), (0, .24)], e[0], e[1], e[2] + .62, rust, 12)
    g.ring(e[0], e[1], e[2] + .98, .09, .15, e[1] - .03, e[1] + .03, rust, 14)
    g.build()
    g = G('chain')
    ch = [(e[0], e[1], e[2] + 1.0), at(.72, -18), at(.66, -15.4), at(.70, -14.2, .1), at(.66, -29), at(.73, -31), at(.80, -30, .1), at(.86, -15.5, .1), at(.93, -14), at(.965, -22, .1), at(.95, -30.6), at(1.0, -31, .1)]
    links(g, ch, .072, metal('#8a6252', .5, .7, .5))
    f, h = ch[-1], (px + .33 * math.cos(.75), pd, pz + .33 * math.sin(.75) + .07)      # from the rim down to the wheel in the nose of the arm, slack
    links(g, [tuple(f[j] + (h[j] - f[j]) * t - (1.1 * math.sin(math.pi * t) * (1 - t * .75) if j == 2 else 0) for j in range(3)) for t in (i / 12 for i in range(13))], .072, metal('#8a6252', .5, .7, .5))
    over = [(px + .40 * math.cos(t), pd, pz + .40 * math.sin(t)) for t in (.75, 1.1, 1.5, 1.9, 2.3, 2.7, 3.1)]
    links(g, over + [(px - .44, pd - .03, pz - .22), (px - .50, pd - .10, .06), (px - .72, pd - .30, .05), (px - 1.05, pd - .22, .05)], .066, metal('#8a6252', .5, .7, .5))      # over it, and its end on the planks
    g.build()
    wt_ = wt.manila()
    g = G('ropes noink')
    for u0, u1 in ((986, 985), (1085, 1100)):
        g.tube([(X(u0), 7.2, Z(196, 7.2)), (X((u0 + u1) / 2), 3.2, Z(203, 3.2)), (X(u1), D(213), .9)], .03, wt_, 5)
    g.build()
    g = G('crushed rail')                                      # what stood under it
    m, d, r = pr._iron(), D(213), random.Random(5)
    for i in range(7):
        x = X(1128 + i * 8)
        g.tube([(x, d, .06), (x + r.uniform(-.1, .1), d - r.uniform(.1, .5), r.uniform(.3, .6)), (x + r.uniform(-.3, .3), d - r.uniform(.5, 1.6), r.uniform(.10, .8))], .014, m, 5)
    g.tube([(X(k_(12)), d, 1.09), (X(1136), d - .2, .85), (X(1150), d - .9, .22), (X(1168), d - .3, .7), (X(k_(11)), d, 1.09)], .032, m, 6)
    g.build()


# ================================================================================================= the seaward end
def west(K):
    on = fair(K)
    xs = [k_(k) for k in (27, 25, 23, 21, 19)]
    for i, x in enumerate(xs):
        pr.lamp(K, x, lit=on, power=105, name='loose' if on and i == 2 else None, glow=on and i % 2 == 0)
    pr.rail(K, 8, k_(29), step=40, mends=None)
    pr.rail(K, k_(29), k_(18), mends={3: 'ladder', 7: 'trays', 9: 'none'}, ends=True)
    pr.rail(K, k_(14), k_(7), mends={5: 'oar', **({2: 'none'} if K.mood == 'sunrise' else {})})
    pr.rail(K, 1647, k_(3), step=43, mends=None)
    pr.rail(K, k_(3), k_(0), mends={1: 'bed'})
    # the rail turns the corner and runs towards us along the end of the pier
    g, m = G('corner rail'), pr._iron()
    x, ds = X(8), [D(q) for q in (213, 247, 281, 315, 349, 383)]
    for d in ds[1:]:
        pr._post(g, x, d, m)
    for z, r in ((1.09, .032), (.86, .017), (.20, .017)):
        g.tube([(x, ds[0], z), (x, ds[-1] - 1, z)], r, m, 5)
    g.build()
    # panel mended with the old street sign
    a, b, d = X(k_(20)), X(k_(19)), D(213)
    g = G('rail mended with a street')
    g.tube([(a, d, 1.09), (b, d, 1.09)], .032, m, 6), g.tube([(a, d, .20), (b, d, .20)], .017, m, 4)
    for q in (.22, .78):
        g.tube([(a + (b - a) * q, d - .01, .20), (a + (b - a) * q, d - .01, 1.09)], .012, steel(), 4)
    g.box(a + .10, b - .10, d - .05, d - .03, .42, .92, metal('#1e5a48', .5, .3, .4))
    g.build()
    geo.card(art2d.street('KETTLE STREET'), (a + b) / 2, .67, b - a - .24, .45, d - .056, .5, glow=.06, name='street sign sharp')
    # brass strip
    u, y = (k_(22) + k_(21)) / 2, 197
    g = G('brass strip')
    dd = d - .06
    g.box(X(u) - 1.13, X(u) + 1.13, dd - .012, dd, Z(y, dd) - .33, Z(y, dd) + .33, metal('#b08840', .3, .1, .5))
    for q in (-1.07, 1.07):
        g.ball(X(u) + q, dd - .015, Z(y, dd), .03, iron(), 7)
    g.build()
    geo.card(pr.placard(('HIGH WATER, 1953,', 'AND WE DANCED'), 420, 130, '#a87c3a', '#2c1810', font_='BebasNeue-Regular.ttf', border=False, wear=.2, pad=.05), X(u), Z(y, dd), 2.06, .56, dd - .016, .45, glow=.05, name='strip sharp')
    # end of the pier
    board(('END OF THE PIER.', 'WELL DONE.'), 78, 146, 58, 25, legs=(-22, 22), fg='#2f5a6a', font_='BowlbyOne-Regular.ttf', bg='#f0e6d0')
    pr.flagpole(K, 30, flag='town', name='flag_end')
    wt.lifebuoy(K, 204, 215, sign='WORKED TWICE')
    board(('FORECAST', 'TODAY: SEA.', 'TOMORROW: SEA.', 'SUNDAY: MORE SEA.'), 357, 150, 50, 42, legs=(-18, 18), bg='#26333c', fg='#f0ead8', head='#ffcf7a', font_='PermanentMarker-Regular.ttf', frame='#8a6248', wear=.5)
    hats(K)
    rod(K)
    pr.mooring(K, 1240, 216, hat=3, rope=True)
    life.alive(K, 'gull', 'gull', 446, SY(1.13, D(213)), -1, D(213), .9, poses=('stand', 'look', 'stand', 'cry'), fps=1.6, wait=(3., 9.))
    spray(K)
    if on or K.mood == 'dark':
        shoes(K, [(588 + 0, 0), (603, 1), (619, 2), (634, 3), (650, 4)])
    else:
        shoes(K, [(612, 1)], one=True)
    if on:
        pennants(K, (k_(19) + 6, 124), (748, 112), 7, seed=1), pennants(K, (952, 112), (k_(13) - 6, 104), 9, seed=3)
        pennants(K, (k_(27) + 6, 137), (k_(25) - 6, 137), 11, seed=2)
    else:
        pennants(K, (k_(19) + 6, 124), (748, 112), 16, seed=1)


# ================================================================================================= the ring of 1953
RING = (446., 276.)                                             # its middle on the planks
PAIRS = ((14, 'A+M'), (48, 'J+R'), (84, 'B.'), (124, 'E+L'), (160, 'D+D'), (200, 'P+O'), (236, 'W+F'), (270, 'C+?'), (306, None), (341, 'H+S'))      # B. danced alone. C never asked for the name
NAIL, NAME = 2.62, 3.28                                         # how far from the middle, metres


@art2d.cached
def danced(new=False, pale=(214, 196, 180), k=.52, w=2240, h=780, v=3):
    """HIGH WATER, 1953, AND WE DANCED: a ring worn into the boards by one long night of shoes, paler where the wood was soft, not at all where a board is younger; round it the
    letters that people cut beside their nail. 10 texels = 1 unit as the screen shows it. new = two more letters, the cut still pale"""
    from scn.skypaint import fractal, smooth
    g, r = np.random.default_rng(53), random.Random(53)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) / 10
    u = xx - w / 20 + RING[0]
    mx, my = (xx - w / 20) / 28, (yy - h / 20) / 8.652
    q = np.hypot(mx, my) + (fractal(w, h, 9, 5, g, 3) - .5) * .30
    i = np.floor((u + .5) / 12).astype(int)                      # the boards are 12 units wide: each takes the wear in its own way
    board_ = np.array([r.choice((.35, .75, .9, 1., 1.05, 1.1)) for _ in range(400)], np.float32)[i % 400]
    seam = np.abs((u + .5) / 12 - np.round((u + .5) / 12)) * 12
    a = smooth(1.35, 1.75, q) * smooth(2.42, 2.08, q) * board_ * smooth(.5, 1.1, seam)
    a *= .55 + .75 * fractal(w, h, 46, 7, g, 4)
    a = np.clip(a * k * .96, 0, k)
    rgb = np.empty((h, w, 3), np.float32)
    rgb[:] = pale
    im = Image.fromarray(np.concatenate([rgb, a[..., None] * 255], -1).astype(np.uint8), 'RGBA')
    d = ImageDraw.Draw(im)
    P = lambda t, r_: (w / 2 + 280 * r_ * math.cos(t), h / 2 - 86.5 * r_ * math.sin(t))
    for _ in range(26):                                          # heels that turned on the spot
        x, y = P(r.uniform(0, TAU), r.uniform(1.5, 2.35))
        l, t0 = r.uniform(26, 60), r.uniform(0, 360)
        d.arc((x - l, y - l * .34, x + l, y + l * .34), t0, t0 + r.uniform(70, 150), fill=(74, 52, 62, 84), width=5)
    for t, s in PAIRS:
        fresh = s is None
        if fresh and not new:
            continue
        x, y = P(math.radians(t), NAME)
        f = art2d.font('PermanentMarker-Regular.ttf' if fresh else 'BebasNeue-Regular.ttf', 74 if fresh else 88)
        m = Image.new('L', (330, 130), 0)
        ImageDraw.Draw(m).text((165, 65), s or 'N+T', font=f, fill=255, anchor='mm')
        m = m.resize((330, 100)).rotate(r.uniform(-5, 5), Image.BICUBIC)
        for off, c, q_ in ((4, (226, 204, 184), .55), (0, (238, 214, 184) if fresh else (46, 28, 40), .95 if fresh else .80)):      # the lower lip of the cut catches the light
            lay = Image.new('RGBA', m.size, c + (255,))
            lay.putalpha(m.point(lambda v_, q_=q_: int(v_ * q_)))
            im.alpha_composite(lay, (int(x - 165), int(y - 50 + off)))
    return im


def ring_1953(K):
    """flat and dull, so that nobody takes it for a danger mark: a ring in the wood, ten brass nails, letters. The night Nico and Tess have danced here themselves, the free nail
    gets its letters too (the moods of the last night, and later the state `n_and_t`)"""
    new = K.mood in ('dark', 'sunrise') or K.state == 'n_and_t'
    geo.floor_card(danced(new, (255, 244, 226), .78) if K.mood == 'sunrise' else danced(new), X(RING[0]), D(RING[1]), 8., 78 / 8.652, .003, .9, name='ring of 1953 noink flat')
    g = G('brass nails noink')
    for t, s in PAIRS:
        x, d = X(RING[0]) + NAIL * math.cos(math.radians(t)), D(RING[1]) + NAIL * math.sin(math.radians(t))
        if K.mood == 'sunrise' and math.hypot((x - X(384)) / 1.1, (d - D(300)) / 2.2) < 1:      # the ball came down here
            continue
        g.ball(x, d, 0, .062, brass(), 10, rz=.035)
    g.build()


def hats(K):
    """knitted hats for the two mooring posts of rooms.json; the head of the post hides the brim, so they sit a little high"""
    for i, x in enumerate((120, 470)):
        g = G('knit hat')
        pr.knit_hat(g, X(x), D(222) + .17, .70, .19, *pr.HATS[(0, 1)[i]], 1.15)
        g.build()


def rod(K):
    """somebody's fishing rod over the rail, a stool, a bucket"""
    x, d = X(148), D(216)
    g = G('angler')
    g.lathe([(.14, 0), (.19, .32), (.20, .32), (.20, .34), (.17, .34), (.13, .03)], x + .34, d - .02, 0, galv(), 16)
    g.tube([(x + .34 - .19 * math.cos(q), d - .02, .33 + .17 * math.sin(q)) for q in (i * math.pi / 8 for i in range(9))], .010, iron(), 4)
    for sd in (-1, 1):
        g.tube([(x - .60, d + .05 * sd, 0), (x - .22, d + .05 * sd, .44)], .022, wood('#8a6248'), 5), g.tube([(x - .22, d + .05 * sd, 0), (x - .60, d + .05 * sd, .44)], .022, wood('#8a6248'), 5)
    g.box(x - .63, x - .19, d - .10, d + .22, .43, .46, cloth('#c8483c', '#efe4cc', .08))
    g.lathe([(.055, 0), (.055, .24), (.04, .27), (.05, .27), (.05, .34), (0, .34)], x - .44, d + .02, .46, paint('#3f7f90'), 10)
    g.build()
    geo.card(pr.placard(('BAIT.', 'NOT LUNCH.'), 180, 90, '#efe4cc', '#7a2c34', font_='PermanentMarker-Regular.ttf', border=False), x + .34, .18, .32, .17, d - .225, name='bait sharp')
    y, sets = wood('#a8763a'), []
    for i in range(4):
        b = (0., .10, .02, .16)[i]
        with grab() as q:
            g = G('rod noink')
            p = [(x + .02 + .30 * t, D(213) - .30 + 1.5 * t, .25 + 2.55 * t - b * 2.2 * t ** 4) for t in (j / 10 for j in range(11))]
            g.tube(p, [.026 - .002 * j for j in range(11)], y, 5)
            g.tube([p[-1], (p[-1][0] + .1, p[-1][1] + 2.4, p[-1][2] - 3.6)], .006, flat('#d8e0e8'), 3)
            g.ball(p[2][0], p[2][1] - .04, p[2][2], .06, chrome(), 8)
            g.build()
        sets.append(q)

    def pose(i):
        for j, q in enumerate(sets):
            for o in q:
                o.hide_render = j != max(0, i)
    K.anim('bite', geo.bounds([o for q in sets for o in q], 2), 4, 7, pose, wait=[5, 14], runs=2)


@art2d.cached
def splash(i, w=64, h=56):
    """one pose of a wave that breaks on the piles below: drops go up and fall"""
    k, r = 4, random.Random(8)
    im = Image.new('RGBA', (w * k, h * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    t = i / 7.
    for j in range(110):
        x0, v, s = r.gauss(0, .28), r.uniform(.45, 1.) * (1 - .5 * abs(r.gauss(0, .3))), r.uniform(.5, 2.2)
        q = t * 1.25
        x, y = w * (.5 + x0 * (.5 + q * .8)), h * (1 - (v * 3.3 * q - 2.9 * q * q))
        if y < h:
            a = int(230 * (1 - t) ** .6)
            d.ellipse(((x - s) * k, (y - s * 1.2) * k, (x + s) * k, (y + s * 1.2) * k), fill=(226, 236, 246, a))
    return im.filter(ImageFilter.GaussianBlur(1.2))


def spray(K):
    c, d = [], .6
    for i in range(1, 7):
        o = geo.card(splash(i), X(52), Z(186, d), 64 / 28, 56 / 26.63, d, .6, glow=.25 if K.mood != 'sunrise' else .1, name='spray noink flat')
        o.hide_render = True
        c.append(o)

    def pose(i):
        for j, o in enumerate(c):
            o.hide_render = j != i - 1
    K.anim('spray', (20, 84, 156, 214), 7, 9, pose, wait=[4, 10])


SHOES = [('#2a2630', 'man'), ('#c8483c', 'heel'), ('#efe4cc', 'heel'), ('#8a5a3a', 'man'), ('#3f7f90', 'child')]


def shoes(K, at, one=False):
    """pairs left under the rail: one dances barefoot on this pier"""
    g = G('shoes')
    for i, (u, n) in enumerate(at):
        c, kind = SHOES[n]
        s = dict(man=1.15, heel=1., child=.72)[kind]
        m, dk = paint(c, .25, .2, .3), flat('#2a2028')
        for sd in ((-1,) if one else (-1, 1)):
            x, d = X(u + sd * 3.0 * s), D(216.5 + (.6 if sd > 0 else 0))
            n0 = len(g.v)
            g.ball(x, d - .06 * s, .045 * s, .075 * s, m, 10, .050 * s, .11 * s)
            g.ball(x, d + .12 * s, .07 * s, .062 * s, m, 10, .075 * s, .08 * s)
            g.box(x - .035 * s, x + .035 * s, d + .13 * s, d + .19 * s, 0, .05 * s, dk)
            g.ball(x, d + .10 * s, .125 * s, .045 * s, dk, 8, .02 * s, .06 * s)
            if one:
                bend(g, lambda a, b, h: (x + (h - .02) * 1.0, b, .06 + (a - x) * .9), n0)
    g.build()


# ================================================================================================= bandstand and what belongs to it
def band(K):
    on = fair(K)
    pr.bandstand(K, 850, lit=on, w=228, power=230, name='eaves', chase=on)
    d0 = D(218)
    ry = (228 / 2 - 9) / 28 * .52
    # the big drum: the band has a name
    g = G('drum')
    x, d, z = X(872), d0 + ry * .9, .46 + .62
    g.lathe([(.56, -.18), (.60, -.18), (.60, -.12), (.56, -.12), (.56, .16), (0, .16)], x, d, z, paint('#b2473e', .4, .4, .4), 28, 'y')
    for i in range(12):
        t = i * TAU / 12
        g.ball(x + .585 * math.cos(t), d - .19, z + .585 * math.sin(t), .03, brass(), 6)
    g.lathe([(0, -.175), (.555, -.175), (.555, -.17)], x, d, z, flat('#efe4cc', .7), 28, 'y')
    g.build()
    geo.card(drumhead(), x, z, 1.06, 1.06, d - .185, .8, glow=.10 if on else 0., name='drum sharp')
    board(('PROGRAMME', '1. A WALTZ', '2. ANOTHER WALTZ', '3. SOMETHING FAST', '4. SORRY. A WALTZ'), 1006, 148, 56, 44, legs=(-20, 20), bg='#d8c6a4', fg='#3a2a34', head='#b2473e', font_='BebasNeue-Regular.ttf')
    # painted steps for those who need them
    geo.floor_card(steps_art(), X(806), D(236), 2.9, 2.6, .010, .9, name='dance steps noink flat')
    if K.mood == 'sunrise':
        g = G('bat')                                            # leaned there carefully
        bx, bd = X(748), d0 - .06
        g.tube([(bx, bd - .10, .05), (bx + .06, bd - .02, .42), (bx + .13, bd + .08, .92)], [.060, .054, .026], wood('#c89a5c', along='z'), 10)
        g.tube([(bx + .13, bd + .08, .90), (bx + .145, bd + .10, 1.02)], .030, cloth('#c8483c'), 8)
        for u in (931, 940, 958):
            wt_ = X(u)
            g.lathe([(.07, 0), (.07, .20), (.035, .28), (.035, .34), (.042, .35), (0, .35)], wt_, D(217), 0, glass('#e8f0ec', .2, dirt=.3), 10)
            g.lathe([(.064, .005), (.064, .05), (0, .05)], wt_, D(217), 0, flat('#f4f0e4'), 10)
        g.build()


@art2d.cached
def drumhead(v=2):
    im = Image.new('RGBA', (420, 420), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((4, 4, 416, 416), outline='#2f5a6a', width=9)
    for t, y, s in (('THE', 92, 46), ('HIGH', 160, 104), ('WATERS', 252, 84)):
        f = art2d.fit(d, t, 'Shrikhand-Regular.ttf', 330, s)
        d.text((210, y), t, fill='#b2473e', font=f, anchor='mm')
    for j in range(3):
        d.line([(110 + i * 5, 320 + j * 20 + 7 * math.sin(i * .55 + j)) for i in range(41)], fill='#2f7a88', width=7)
    return im


@art2d.cached
def steps_art(v=2):
    """the waltz in footprints, painted on the boards long ago"""
    im = Image.new('RGBA', (580, 420), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f, r = art2d.font('BebasNeue-Regular.ttf', 56), random.Random(3)
    for i, (x, y, a) in enumerate(((90, 300, 0), (180, 130, 12), (300, 120, 0), (330, 300, 0), (420, 130, -8), (510, 290, 0))):
        d.ellipse((x - 26, y - 62, x + 26, y + 18), fill=(236, 222, 190, 90)), d.ellipse((x - 19, y + 26, x + 19, y + 68), fill=(236, 222, 190, 90))
        d.text((x + 42, y - 44), str(i % 3 + 1), fill=(236, 200, 140, 90), font=f, anchor='mm')
    e = Image.new('L', im.size, 255)
    q = ImageDraw.Draw(e)
    for _ in range(500):
        x, y = r.uniform(0, 580), r.uniform(0, 420)
        q.ellipse((x, y, x + r.uniform(2, 16), y + r.uniform(4, 30)), fill=r.randrange(0, 120))
    im.putalpha(Image.composite(im.getchannel('A'), Image.new('L', im.size, 0), e))
    return im


# ================================================================================================= power, wheel things
def service(K):
    """the tarred service pole: everything on this pier that hums comes down here"""
    x, d = X(1120), D(213) - .02
    m, w = wood('#5a4038', along='z'), flat('#1c1a22')
    g = G('service pole')
    g.lathe([(.15, 0), (.13, 2.5), (.11, 5.6), (0, 5.62)], x, d, 0, m, 10)
    for z, l in ((5.1, .85), (4.55, .60)):
        g.box(x - l, x + l, d - .17, d - .10, z, z + .11, wood('#6a4a3c'))
        for q in (-l + .1, -l * .4, l * .4, l - .1):
            g.lathe([(.03, 0), (.07, .05), (.05, .10), (.07, .15), (0, .19)], x + q, d - .135, z + .11, flat('#8ac0b0', .15, .7), 9)
    for i in range(5):                                          # rungs, conduits
        g.tube([(x - .24, d - .12, 1.7 + i * .5), (x + .24, d - .12, 1.7 + i * .5)], .018, iron(), 5)
    for q in (-.06, .02, .08):
        g.tube([(x + q, d - .16, .9), (x + q, d - .15, 2.6 + q * 4), (x + q * .5, d - .13, 4.5)], .018, w, 5)
    g.box(x - .22, x + .22, d - .28, d - .14, 1.72, 2.30, paint('#6a7a7a', .5, .5, .6)), g.box(x - .17, x + .17, d - .295, d - .28, 1.78, 2.24, paint('#7f9090', .5, .5, .6))
    # Otto's lead, orange, comes from the east along the hooks and goes round the pole; the one loudspeaker
    o = flat('#e8742c', .6)
    g.tube([(X(1120 + 760 * t), D(213) + .06, HP - .42 - .22 * math.sin(math.pi * ((t * 6) % 1))) for t in (i / 90 for i in range(91))], .014, o, 4)
    for i in range(4):
        g.lathe([(.135, 0), (.165, .02), (.135, .04)], x, d, 3.05 + i * .06, o, 12)
    g.tube([(x + .1, d - .1, 3.1), (x + .24, d - .16, 2.8), (x + .20, d - .2, 2.3)], .016, o, 5)
    hx, hz = x - .34, 3.02
    g.lathe([(.34, -.34), (.30, -.32), (.14, -.10), (.07, .10), (.09, .22), (0, .24)], hx, d - .1, hz, paint('#7d8c94', .4, .4, .5), 18, 'y')
    g.lathe([(0, -.10), (.13, -.10)], hx, d - .1, hz, flat('#201c26'), 14, 'y')
    g.tube([(hx, d + .1, hz), (x, d, hz)], .03, iron(), 5)
    g.build()
    board(('IT HUMS.', "DON'T LEAN ON IT. M.Q."), 1120, 168, 30, 16, d - .32, bg='#e8c040', fg='#241c24', font_='BebasNeue-Regular.ttf', frame='#3a3a44')


def departures(K):
    u, y, w, h = k_(8), 156, 86, 48
    board(('ISLAND DEPARTURES', 'GULL ROCK|ON TIME', 'LITTLE MAY|ON TIME', 'LOST HAT|STILL LOOKING', 'FAR ENOUGH|NOT YET', 'HOME|ALWAYS'), u, y, w, h, D(213) - .16, legs=(-34, 34),
          bg='#1e3a48', fg='#f0e6cc', head='#ffcf6a', frame='#b2473e', wear=.2, glow=.10 if fair(K) else 0.)
    d = D(213) - .16
    g = G('departures crest')                                  # half a sun on top, going up or going down
    zt, red, gold = Z(y - h / 2, d) + .03, paint('#b2473e', .5, .5, .5, under='#e2d6bc'), paint('#e0ac48', .4, .4, .4)
    arc = lambda r_: [(X(u) + r_ * math.cos(i * math.pi / 14), zt + r_ * .8 * math.sin(i * math.pi / 14)) for i in range(15)]
    g.slab(arc(.62), d, d + .04, red), g.slab(arc(.34), d - .03, d - .002, gold)
    for i in range(7):
        t = math.pi * (i + .5) / 7
        g.slab([(X(u) + .40 * math.cos(t - .10), zt + .32 * math.sin(t - .10)), (X(u) + .57 * math.cos(t), zt + .456 * math.sin(t)), (X(u) + .40 * math.cos(t + .10), zt + .32 * math.sin(t + .10))], d - .02, d - .002, gold)
    g.build()
    g = G('departures lamp')
    for q in (-30, 0, 30):
        x, z = X(u + q), Z(y - h / 2, d)
        g.tube([(x, d, z), (x, d - .10, z + .22), (x, d - .34, z + .20)], .016, iron(), 5)
        g.lathe([(.03, .10), (.10, 0), (.09, 0)], x, d - .36, z + .12, paint('#2f6a4c'), 10)
        g.ball(x, d - .36, z + .11, .04, emit('#ffd08a', 6, 2.3) if fair(K) else flat('#b8b4b0', .2), 7)
    g.build()
    if fair(K):
        light_('POINT', (X(u), d - .9, Z(y - 22, d)), 12, '#ffd08a', .3)


def hut(K):
    pr.platform(K, WX, 120, open=False, lit=fair(K))
    pr.wheel_hut(K, 1610, w=60, lit=fair(K) or (K.mood == 'dark' and wheel_on(K)), glow=fair(K))
    climb(K)
    # hats from above
    d, y0 = D(214) - .02, 146
    board(('HATS', 'FROM ABOVE'), 1666, y0, 36, 19, d, legs=(-15, 15), fg='#2f5a6a', font_='BowlbyOne-Regular.ttf')
    g = G('hats from above')
    for z in (1.78, 1.22):
        g.box(X(1649), X(1683), d - .26, d + .02, z - .04, z, wood('#8a6248'))
    st_ = flat('#e0c078', .9)
    def hat_(u, z, c, r, h, band_, lathe=None):
        g.lathe(lathe or [(0, 0), (r * 1.7, 0), (r * 1.75, .015), (r, .03), (r * .94, h), (0, h + .015)], X(u), d - .13, z, cloth(c) if c != 'straw' else st_, 16)
        g.lathe([(r * 1.02, .03), (r * 1.01, .075), (r * .9, .075)], X(u), d - .13, z, cloth(band_), 16)
    hat_(1656, 1.78, 'straw', .13, .13, '#c8483c'), hat_(1669, 1.78, '#2a2832', .115, .24, '#7a5a90'), hat_(1679, 1.78, '#d87a9a', .085, .10, '#efe4cc')
    hat_(1656, 1.22, '#8a6a4a', .12, .14, '#2a2028')
    g.lathe([(.06, 0), (.07, .15), (.065, .15), (.055, .02)], X(1669), d - .14, 1.22, glass('#d8f0f0', .3, dirt=.05), 12)      # and somebody's teeth
    g.box(X(1669) - .04, X(1669) + .04, d - .16, d - .11, 1.27, 1.29, flat('#e88a90', .4)), g.box(X(1669) - .035, X(1669) + .035, d - .165, d - .12, 1.293, 1.315, flat('#fff8ec', .3))
    g.lathe([(0, 0), (.045, .13), (.05, .13)], X(1679), d - .14, 1.24, st_, 10), g.ball(X(1679), d - .14, 1.40, .055, flat('#f0a0b0', .5), 9)
    g.build()
    windgauge(K)
    pram(K, 1786)


@art2d.cached
def dial(v=3):
    """how much wind there is, in things it takes"""
    im = Image.new('RGBA', (480, 480), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((2, 2, 478, 478), fill='#f0e6d0', outline='#7a2c34', width=16)
    for i, (t, c) in enumerate((('HAT', '#8ab890'), ('WIG', '#e8c860'), ('PRAM', '#e89a50'), ('SHUT', '#c8483c'))):
        d.pieslice((44, 44, 436, 436), 180 + i * 45, 225 + i * 45, fill=c, outline='#5a3a34', width=5)
        a = math.radians(202.5 + i * 45)
        f = art2d.fit(d, t, 'BebasNeue-Regular.ttf', 92, 70)
        d.text((240 + 138 * math.cos(a), 240 + 138 * math.sin(a)), t, fill='#2a1c24', font=f, anchor='mm')
    f = art2d.fit(d, 'WIND', 'Rye-Regular.ttf', 220, 90)
    d.text((240, 340), 'WIND', fill='#7a2c34', font=f, anchor='mm')
    return im


def windgauge(K):
    x, d, y = X(1723), D(213) - .14, 150
    z, r = Z(y, d), .74
    g = G('wind gauge')
    g.box(x - .05, x + .05, d + .02, d + .10, 0, z + 1.45, pr._iron('#b2473e'))
    g.lathe([(0, .02), (r + .05, .02), (r + .07, -.02), (r + .02, -.03), (r, -.005), (0, -.005)], x, d, z, brass(), 30, 'y')
    g.build()
    geo.card(dial(), x, z, r * 2, r * 2, d - .012, .7, glow=.12 if fair(K) else 0., name='dial sharp')
    sets = []
    for i, a in enumerate((52, 34, 44, 18, 40)):
        with grab() as q:
            g, t = G('needle'), math.radians(a)
            v = (-math.sin(t), math.cos(t))
            g.slab([(x - v[1] * .035, z - .06 + v[0] * .035), (x + v[1] * .035, z - .06 - v[0] * .035), (x + v[0] * .56, z - .06 + v[1] * .56)], d - .05, d - .035, flat('#2a1c24'))
            g.lathe([(0, -.075), (.07, -.07), (.07, -.02)], x, d, z - .06, brass(), 12, 'y')
            for k in range(3):                                  # three cups on top go round
                p = i * .7 + k * TAU / 3
                g.tube([(x, d + .06, z + 1.45), (x + .36 * math.cos(p), d + .06 + .36 * math.sin(p), z + 1.47)], .012, iron(), 4)
                g.ball(x + .36 * math.cos(p), d + .06 + .36 * math.sin(p), z + 1.47, .085, paint('#efe4cc'), 8)
            g.build()
        sets.append(q)

    def pose(i):
        for j, q in enumerate(sets):
            for o in q:
                o.hide_render = j != max(0, i)
    K.anim('wind', geo.bounds([o for q in sets for o in q], 2), 5, 5, pose, mode='pingpong')


def pram(K, u):
    """somebody's pram, parked by the wind gauge with its brake on and tied to the rail; the passenger is a plush walrus"""
    x, d = X(u), D(216) + .1
    navy, cr, ch = cloth('#2f4a78'), cloth('#efe4cc'), chrome()
    g = G('pram')
    for sx in (-.36, .36):
        for q in (0, .42):
            g.ring(x + sx, 0, .21, .185, .21, d + q - .012, d + q + .012, flat('#2a2630'), 22)
            for i in range(5):
                t = i * math.pi / 5
                g.tube([(x + sx - .19 * math.cos(t), d + q, .21 - .19 * math.sin(t)), (x + sx + .19 * math.cos(t), d + q, .21 + .19 * math.sin(t))], .006, ch, 3)
        g.tube([(x + sx, d, .21), (x + sx * .4, d + .02, .50)], .014, ch, 5)
    g.slab([(x - .46, .52), (x - .22, .42), (x + .22, .42), (x + .48, .52), (x + .56, .84), (x - .56, .84)], d - .02, d + .44, paint('#2f4a78', .3, .2, .3, coat=.4))
    g.box(x - .57, x + .57, d - .04, d + .46, .83, .87, cr)
    for i in range(6):                                          # the hood, half up
        a0, a1 = math.radians(100 + i * 17), math.radians(100 + (i + 1) * 17)
        p = lambda a: (x - .12 + .46 * math.cos(a), .86 + .46 * math.sin(a))
        (p0, z0), (p1, z1) = p(a0), p(a1)
        g.poly([(p1, d - .03, z1), (p0, d - .03, z0), (p0, d + .45, z0), (p1, d + .45, z1)], navy)
        g.poly([(x - .12, d - .03, .86), (p0, d - .03, z0), (p1, d - .03, z1)], navy if i % 2 else cloth('#3a5a8c'))
    g.tube([(x + .50, d + .2, .80), (x + .74, d + .2, 1.02), (x + .84, d + .2, 1.0)], .018, ch, 6)
    w, k = cloth('#8a98ac'), cloth('#e8e4da')                   # won at the ducks
    g.ball(x + .16, d + .16, .96, .15, w, 14, .13), g.ball(x + .16, d + .06, .93, .075, k, 10, .05), g.ball(x + .13, d + .03, 1.01, .016, flat('#1c1a22', .2), 6), g.ball(x + .21, d + .03, 1.01, .016, flat('#1c1a22', .2), 6)
    g.lathe([(.10, 0), (.11, .05), (.07, .09), (0, .10)], x + .16, d + .16, 1.06, cr, 12), g.lathe([(.112, .0), (.112, .025)], x + .16, d + .16, 1.06, navy, 12)
    g.box(x + .05, x + .27, d + .03, d + .2, .85, .885, cloth('#c8483c'))
    g.tube([(x - .5, d + .1, .6), (x - .62, D(213) - .05, .5)], .012, wt.manila(), 4)
    g.build()


def balloons(K, u=1213, y=186):
    """tied to the rail by somebody who needed both hands"""
    cs = ['#e8584a', '#f0c050', '#58a8a0', '#efe4cc', '#e07a98', '#5a7ab8']
    r, n = random.Random(6), 6 if K.mood != 'sunrise' else 1
    d = D(213) - .1
    with grab() as o:
        g, s = G('balloons'), G('balloon strings noink')
        for i in range(n):
            q = (i - (n - 1) / 2) / max(1, n - 1) * 2 if n > 1 else .3
            bx, bz = X(u) + q * .55, Z(y, d) + (1.45 + .42 * (1 - abs(q)) + r.uniform(-.12, .12) if n > 1 else .75)
            m = paint(cs[i], .15, 0., .05)
            g.ball(bx, d - .05 * (i % 2) - .3 * (i % 3 == 1), bz, .22 if n > 1 else .15, m, 16, .26 if n > 1 else .17)
            g.lathe([(.03, -.04), (.01, 0)], bx, d - .05 * (i % 2) - .3 * (i % 3 == 1), bz - .26 if n > 1 else bz - .17, m, 6)
            s.tube([(bx, d - .05, bz - (.28 if n > 1 else .19)), (X(u) + q * .22, d, Z(y, d) + .55 * (1 if n > 1 else .4)), (X(u), d, Z(y, d))], .007, flat('#e8e0d0'), 3)
        g.build(), s.build()
    K.sprite('balloons', 'sway', u, y, o, amp=3.2 if n > 1 else 5., speed=.55)


# ================================================================================================= the back of the glass hall
def hall(K):
    on, up = fair(K), K.mood == 'sunrise'
    ir = paint('#2f5a58', .5, .6, .6, under='#8a4a30')
    a, b, d = X(1868), X(1968), .02
    g, p = G('hall'), G('hall panes noink')
    g.box(a, b, d, d + .12, 0, .92, paint('#6a3a40', .5, .5, .7))
    rows = (.92, 2.15, 3.0, 4.3, 5.7, 7.3)
    r = random.Random(4)
    for i in range(4):
        x0, x1 = a + i * .62, a + (i + 1) * .62
        for k in range(5):
            tint = ('#e86a4a', '#e8b43a', '#4aa0a8', '#c85a8a')[(i + k) % 4] if k == 1 else '#ffce86' if on else '#8aa0c8'
            e = (1.35 if k == 0 else 1.0 if k != 1 else .8) * r.uniform(.6, 1.15)
            e *= max(.25, 1.1 - .20 * k)
            p.quad(x0 + .03, x1 - .03, rows[k], rows[k + 1], d + .06, roomwall(hexmix(tint, '#5a5068', .55), hexmix(tint, '#e87a40', .35), e if on else .10 if up else .03, 0., 6.))
            for q in range(3 if k != 1 else 0):                 # small panes
                p.box(x0 + .04, x1 - .04, d + .02, d + .05, rows[k] + (rows[k + 1] - rows[k]) * (q + .5) / 3 - .012, rows[k] + (rows[k + 1] - rows[k]) * (q + .5) / 3 + .012, ir)
            p.box((x0 + x1) / 2 - .012, (x0 + x1) / 2 + .012, d + .018, d + .05, rows[k], rows[k + 1], ir)
    for i in range(6):
        g.box(a + i * .62 - .04, a + i * .62 + .04, d - .05, d + .08, 0, 7.3, ir)
    for z in rows:
        g.box(a - .06, b, d - .07, d + .06, z - .04, z + .04, ir)
    g.tube([(a - .02, d - .06, 0), (a - .02, d - .06, 7.4)], .06, galv(), 7)
    for i in range(3):                                          # ribs of the roof
        g.tube([(a - .1 + i * .1, d + .5 * i, 7.3 + i * .3), (b, d + .5 * i, 7.9 + i * .5)], .05, ir, 6)
    g.build(), p.build()
    if on:                                                      # the ride goes round behind the glass
        g = G('horse shadow noink')
        fa_ = flat('#6a3a30', .9)
        for x, z in ((a + .55, 1.55), (a + 1.7, 1.75)):
            g.ball(x, d + .045, z, .34, fa_, 12, .17, .01), g.ball(x + .34, d + .045, z + .26, .15, fa_, 10, .12, .01)
            g.tube([(x + .2, d + .045, z + .05), (x + .33, d + .045, z + .3)], .10, fa_, 6)
            for q, w in ((-.25, -.45), (-.15, .0), (.2, .5), (.28, .15)):
                g.tube([(x + q, d + .045, z - .1), (x + q + w * .4, d + .045, z - .32), (x + q + w * .3, d + .045, z - .48)], .035, fa_, 5)
            g.tube([(x + .05, d + .045, .95), (x + .05, d + .045, 3.)], .022, fa_, 4)
        g.build()
        light_('POINT', (a + .7, -1.2, 2.2), 60, '#ffb860', .5)
        K.glow(1900, 150, 46, '#ffc070', .14)
    board(('HORSES.', 'THEY KNOW.'), 1895, 124, 42, 17, d - .10, fg='#7a2c34', font_='BowlbyOne-Regular.ttf')


# ================================================================================================= what a night leaves on the boards
@art2d.cached
def confetti(v=1, w=600, h=300, n=130):
    r = random.Random(v)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for _ in range(n):
        x, y, s, c = r.gauss(w / 2, w * .2), r.gauss(h / 2, h * .2), r.uniform(3, 7), r.choice(('#d87a70', '#e0b860', '#80b0a8', '#e8dcc8', '#c890a0'))
        d.polygon([(x, y), (x + s, y + s * .4), (x + s * .6, y + s * 1.4), (x - s * .3, y + s)], fill=c)
    return im


def streamer(g, pts, c, d=.012, w=.045):
    """a paper streamer on the boards, one long curl"""
    m = cloth(c)
    v = []
    for i, (u, y) in enumerate(pts):
        v.append((X(u), D(y), .03 + .05 * abs(math.sin(i * 1.3))))
    g.tube(v, .022, m, 4)


@art2d.cached
def broken(i, w=640, h=400):
    """where the ball came down: three or four planks gone, pale splinters, cracks running along the grain, black water and one glint of morning below"""
    r = random.Random(40 + i)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pw, n = w * 12 / (60, 48, 66, 54)[i], 3 + (i % 2)
    x0 = w / 2 - n * pw / 2
    for j in range(-1, n + 1):                                  # bruised planks around it
        d.rectangle((x0 + j * pw + 3, h * r.uniform(.16, .26), x0 + (j + 1) * pw - 3, h * r.uniform(.76, .88)), fill=(58, 44, 52, 70))
    for j in range(n):
        a, b = x0 + j * pw + 2, x0 + (j + 1) * pw - 2
        e = 1 - abs(j - (n - 1) / 2) / n
        top, bot = h * (.5 - .34 * e) + r.uniform(-14, 14), h * (.5 + .36 * e) + r.uniform(-14, 14)
        edge = lambda y, s, k: [(a + (b - a) * q / 5, y + s * (r.uniform(8, 44) if q % 2 else r.uniform(0, 10)) * k) for q in range(6)]
        up, lo = edge(top, 1, 1.), edge(bot, -1, 1.)
        d.polygon([(a, top - 16), (b, top - 16)] + [(x, y + 9) for x, y in up[::-1]], fill='#d8b48c')
        d.polygon([(a, bot + 16), (b, bot + 16)] + [(x, y - 9) for x, y in lo[::-1]], fill='#c49c78')
        d.polygon(up + lo[::-1], fill='#1c2434')
        for q in range(3):
            y = r.uniform(top + 60, bot - 60) if bot - top > 130 else (top + bot) / 2
            d.line((a + 6, y, b - 6, y + r.uniform(-4, 4)), fill='#5f86a0' if q else '#b8d0d8', width=4)
        d.line((a, top, a, bot), fill='#120e18', width=4)
        for y0, y1 in ((top - 16, top - 16 - r.uniform(20, 70)), (bot + 16, bot + 16 + r.uniform(20, 60))):
            x = r.uniform(a + 10, b - 10)
            d.line((x, y0, x + r.uniform(-6, 6), (y0 + y1) / 2, x + r.uniform(-8, 8), y1), fill='#33262e', width=4)
    return im


def morning_after(K):
    r = random.Random(9)
    for i, (u, y) in enumerate(((760, 224), (1310, 221), (1660, 222))):
        geo.floor_card(confetti(i + 1), X(u), D(y), 3.6, 1.6, .010, .9, name='confetti noink flat')
    g = G('streamers noink')
    for u, y, c in ((560, 220, '#c8483c'), (905, 222, '#d8a03c'), (1300, 223, '#3f7f90'), (1712, 221, '#c86a80')):
        streamer(g, [(u + i * 4.5, y + 3.2 * math.sin(i * .9) + i * .1) for i in range(17)], c)
    for u, c in ((236, '#d8a03c'), (676, '#c86a80'), (1310, '#c8483c'), (1754, '#efe4cc')):         # hung over the rail
        d = D(213) - .05
        g.tube([(X(u) + .02 * i, d - .02 * (i % 2), 1.12 - i * .075 + (.03 if i % 2 else 0)) for i in range(12)], .020, cloth(c), 4)
    g.build()
    g = G('left over')
    d = D(213)
    g.lathe([(.05, 0), (.065, .10), (.06, .10), (.045, .01)], X(394), d, 1.125, flat('#f4ecdc', .3), 14)     # a cup on the rail
    g.ring(X(394) + .085, 0, 1.18, .022, .038, d - .01, d + .01, flat('#f4ecdc', .3), 10)
    x, e = X(1226), D(218)                                      # the foil of the meatloaf, a fork in it; a wrench that wants to go home
    g.box(x - .20, x + .20, e, e + .26, 0, .05, metal('#c8ccd4', .3, 0., .2)), g.box(x - .16, x + .15, e + .04, e + .2, .05, .056, flat('#6a4438', .7))
    g.tube([(x - .02, e + .1, .07), (x + .30, e + .02, .13)], .012, chrome(), 5)
    x = X(1206)
    g.tube([(x - .17, e + .05, .03), (x + .17, e + .14, .03)], .028, chrome(), 7)
    for sd in (-1, 1):
        g.ring(x + sd * .19, 0, .035, .02, .055, e + .05 + sd * .05, e + .10 + sd * .05, chrome(), 9)
    g.build()


# ================================================================================================= in front of the fight
def near(K):
    with grab() as o:                                           # the rail of the seaward edge, big and dark
        g, m = G('near rail'), pr._iron('#2f4a50')
        k = 1.5
        w = pr.STRING * k / 28
        pr._panel(g, 0, w / k, 0, m, m)
        pr._panel(g, w / k, 2 * w / k, 0, m, m)
        for q in (0, w / k, 2 * w / k):
            pr._post(g, q, 0, m)
        x, d = X(60), D(404)
        bend(g, lambda a, b, c: (x + a * k, d + b * k, c * k))
        g.build()
    K.front('rail', [(60, 404), (520, 406), (1010, 404), (1420, 406), (1800, 404)], o, dark=.42)
    with grab() as o:
        pr.mooring(K, 330, 402, hat=2)
        g = G('coil')
        wt.rope_coil(g, X(352), D(404), 0, .34, 4)
        g.build()
        for q in o:
            q.scale = (1, 1, 1)
    K.front('post', [(330, 402), (1262, 402)], o, dark=.5)


# ================================================================================================= the room
def build(K):
    up = K.mood == 'sunrise'
    pr.deck(K, 4, K.W + 30, c='#b3a094' if up else '#8c7770', wet=.55 if fair(K) else .48, mends=[(560, 322, 'new'), (1090, 300, 'lid')])
    gleam(K)
    west(K)
    band(K)
    service(K)
    balloons(K)
    departures(K)
    big_wheel(K)
    strings(K)
    hut(K)
    hall(K)
    the_barge(K)
    if up:
        for i, (u, y, w) in enumerate(((384, 300, 60), (640, 262, 48), (902, 318, 66), (1716, 312, 54))):
            geo.floor_card(broken(i), X(u), D(y), w / 28, w * .62 / 8.652, .006, .9, name='broken planks noink flat')
        wreck(K)
        morning_after(K)
    near(K)
    if fair(K):                                                 # far out, all day; when the near one comes, this one is gone
        ss.afloat(K, 'barge', 300, 157, 'night', size=24, to=(24, 0), period=120, name='far_barge', unless='stage==a4_sunrise | act4_done')
        K.add_ambient('paper', 1200, 290, w=700, rate=.25)
        wt.live_water(K, 40, 590, 154, 180, 'night', shimmer=False, behind=True)
    elif up:
        K.add_life('birds', y=[20, 110], rate=.16)
        K.add_ambient('paper', 900, 300, w=700, rate=.12)
        wt.live_water(K, 40, 590, 154, 180, 'evening', shimmer=False, behind=True)
    else:
        wt.live_water(K, 40, 590, 154, 180, 'night', shimmer=False, behind=True)
    ring_1953(K)                                                # last, so that everything else keeps its name in the list of the set (--redo auto)
