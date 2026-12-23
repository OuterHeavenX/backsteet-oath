"""Loading Dock: seven doors, seven stories. One long dock with a hazard edge runs through three buildings that have grown together (a green
tin shed, the old ice house of brick, Greyline's new slate hall), and in its dark front stand seven doors. Whatever Greyline took from
somebody waits behind them for the lorry to uptown.

Light: night, a greenish floodlight from the upper left catches the roofs and the upper walls; below that the front lies in cool shade, and
the open doors glow, every one in the colour of the lamp its owner used to have.

Stories, from left to right: the gate (DELIVERIES ONLY; later Mara's tow truck wears that sign on its bonnet) | 1 the barber's three chairs,
the pole still turns, the cat is next | 2 a shutter dented from the inside, LATE x3 | the dock office, where somebody has to sign for all of
it | 3 MARLO'S SHOES, sign, giant shoe and all | 4 a shutter half way up: a night guard plays the piano he should be loading | 5 the
nursery: pram, rocking horse, small chairs, a moon that is still plugged in | 6 three gangs' names under Greyline's gray paint, NICE TRY |
the board TONIGHT that lists all seven | 7 the boat LATE LUNCH and a crate for ROOK, FLOOR ONLY | the strip curtain to the storage floor.

After Act IV (bound_home) the neon greyline is off, TONIGHT is crossed out, and seven hands have chalked HOME behind the seven lines. The chairs
and the piano have gone already (barber_home, piano_home): bare floors, the marks they left, a LOT tag nobody needs. THE REST: FRIDAY."""
import random

import bpy
from mathutils import Matrix
from PIL import Image, ImageDraw

from district import warehouse
from kit import inside as ins
from kit import life
from kit import street as st
from kit import vehicles as vh
from kit import works as wk
from kit.arch import *
from scn.all import *
from scn.shade import Sh

PREVIEW = ['mara', 'grays_brawler', 'nico', 'grays_heavy', 'grays_flanker', 'grays_thrower']
META = dict(warehouse.META, cast_shadow=dict(dir=[0., .2], alpha=0.))
GATE = (0, 200, -28, 388)
STATES = dict(
    gate_whole=dict(region=GATE, unless='mara_arrived'),                            # chained, DELIVERIES ONLY
    gate_smashed=dict(region=GATE, requires='mara_arrived'),                        # "Mara's patched-up tow truck smashes straight through"
    eli_gone_a=dict(region=(1022, 1054, 122, 164), requires='boss_rook'),           # Eli is home: nobody needs the poster any more
    bound_home=dict(region=(1234, 1390, 58, 212), requires='act4_done'),            # the neon is off, and everything on the board goes home
    barber_home=dict(region=(158, 262, 94, 188), requires='act4_done', over='gate_smashed'),        # the first two loads are gone: three chairs ..
    piano_home=dict(region=(708, 814, 94, 188), requires='act4_done'),              # .. and a piano
)
SUNLIT = [(636, 860, 286, 330), (1150, 1300, 276, 318)]
SLAB, CAPS, HAND = 'AlfaSlabOne-Regular.ttf', 'BebasNeue-Regular.ttf', 'PermanentMarker-Regular.ttf'
CREAM, INK, RED, SLATE = '#efe6d0', '#1c1f24', '#b8322a', '#56616a'
ZL, DW = 1.05, .90                                                                  # height of the dock, depth of the wall behind its edge
H = 2.55                                                                            # the doors are this high
DOCKS = {1: (164, 256), 2: (286, 370), 3: (492, 592), 4: (716, 806), 5: (912, 1018), 6: (1148, 1240), 7: (1370, 1472)}
STEPS = ((456, 484), (1070, 1098))


def SHADE(K):
    """the floodlight stands low: only the roofs and the upper walls get some of it"""
    return [(-140, 200), (112, 200), (113, 92), (250, 84), (251, 100), (420, 96), (421, 80), (690, 88), (691, 70), (860, 82), (861, 98), (1062, 92),
            (1063, 104), (1260, 96), (1261, 84), (1482, 92), (1483, 116), (1760, 110)]


class own:
    """a part with its own dice, so that a story state cannot shift what is built after it"""
    def __init__(s, K, seed):
        s.K, s.seed = K, seed

    def __enter__(s):
        s.old, s.K.rng = s.K.rng, random.Random(s.seed)
        return s.K.rng

    def __exit__(s, *a):
        s.K.rng = s.old


def moved(objs, dx=0., dy=0., dz=0.):
    for o in objs:
        o.matrix_world = Matrix.Translation((dx, dy, dz)) @ o.matrix_world
    return objs


def swap(sets):
    """pose function for K.anim: shows one of several groups of objects"""
    def fn(i):
        for j, q in enumerate(sets):
            for o in q:
                o.hide_render = j != i
    return fn


# ================================================================================================= pictures
@art2d.cached
def note(rows, bg='#f0ead8', w=200, h=140, border=None, holes=False):
    """a plain sign: rows = (text, font, size, line, colour)"""
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=max(3, w // 60))
    if holes:
        for x, y in ((12, 12), (w - 13, 12), (12, h - 13), (w - 13, h - 13)):
            d.ellipse((x - 4, y - 4, x + 4, y + 4), fill='#6a5a50')
    for t, f, s, y, c in rows:
        d.text((w / 2, y), t, font=art2d.fit(d, t, f, w - 24, s), fill=c, anchor='mm')
    return im


@art2d.cached
def chalk_(rows, w=300, h=200, c=(236, 234, 222), seed=1):
    """words in chalk on nothing: rows = (text, size, x, y)"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d, r = ImageDraw.Draw(im), random.Random(seed)
    for t, s, x, y in rows:
        for _ in range(2):
            d.text((x + r.uniform(-1.5, 1.5), y + r.uniform(-1.5, 1.5)), t, font=art2d.font(HAND, s), fill=c + (235,), stroke_width=2, stroke_fill=c + (235,), anchor='mm')
    px = im.load()
    for _ in range(w * h // 22):
        x, y = r.randrange(w), r.randrange(h)
        if px[x, y][3]:
            px[x, y] = px[x, y][:3] + (110,)
    return im


@art2d.cached
def tonight(home=False, w=520, h=430):
    """what goes where: the seven docks on one blackboard. home = after the company: seven people have been here with chalk"""
    im = Image.new('RGBA', (w, h), '#22302c')
    d, r = ImageDraw.Draw(im), random.Random(5)
    for _ in range(26):                                                             # wiped a hundred times
        x, y = r.uniform(0, w), r.uniform(60, h)
        d.line((x, y, x + r.uniform(40, 160), y + r.uniform(-14, 14)), fill='#2a3a35', width=r.randrange(8, 26))
    d.text((w / 2, 36), 'TONIGHT', font=art2d.font(SLAB, 52), fill='#f2ecd8', anchor='mm')
    d.line((20, 68, w - 20, 66), fill='#d8d2c0', width=4)
    rows = (('1', 'CHAIRS', 'UPTOWN'), ('2', 'STUCK', '?'), ('3', 'SHOES', 'DUMP'), ('4', 'PIANO', 'IN A MINUTE'), ('5', 'NURSERY', 'UPTOWN'),
            ('6', 'PAINT', 'AGAIN'), ('7', 'BOAT', 'MR. ROOK'))
    pitch = 42 if home else 47                                                      # there was still room for a line under it
    for i, (a, b, c) in enumerate(rows):
        y = 95 + i * pitch
        d.text((36, y), a, font=art2d.font(SLAB, 42), fill='#f0c24a', anchor='mm')
        d.text((68, y), b, font=art2d.font(CAPS, 50), fill='#f2ecd8', anchor='lm')
        if not home:
            d.text((w - 18, y), c, font=art2d.fit(d, c, HAND, 230, 40), fill='#e88a6a' if c in ('DUMP', '?', 'IN A MINUTE', 'AGAIN') else '#a8d8c4', anchor='rm')
    if home:
        for i, (_, _, c) in enumerate(rows):                                        # wiped with a sleeve, still to be guessed
            y = 95 + i * pitch
            d.text((w - 18, y), c, font=art2d.fit(d, c, HAND, 230, 40), fill='#3c4c46', anchor='rm')
        for a, b in (((130, 50), (392, 20)), ((136, 20), (396, 54))):               # not tonight
            for k in (-2, 0, 2):
                d.line((a[0] + k, a[1] + k, b[0], b[1] - k), fill='#f0a08a', width=5)
        hands = ((HAND, 52, '#f4f0e4'), ('RockSalt-Regular.ttf', 36, '#f6dc7a'), (CAPS, 66, '#f4f0e4'), ('Yellowtail-Regular.ttf', 66, '#f2a8b8'),
                 (HAND, 48, '#a8dcf0'), ('SedgwickAveDisplay-Regular.ttf', 56, '#b8e8a0'), (SLAB, 46, '#f4f0e4'))
        for i, (f, s, c) in enumerate(hands):                                       # seven hands, one word
            t = Image.new('RGBA', (250, 100), (0, 0, 0, 0))
            ImageDraw.Draw(t).text((125, 50), 'HOME' if 'Yellow' not in f else 'Home', font=art2d.font(f, s), fill=c, anchor='mm')
            t = t.rotate((3, -2, 1, 4, -3, 2, -1)[i], resample=Image.BICUBIC)
            im.alpha_composite(t, ((262, 276, 254, 270, 264, 250, 266)[i], 95 + i * pitch - 50))
        for y, x1 in ((95, 200), (95 + 3 * pitch, 168)):                            # two of them are there already
            for k in (-2, 0, 2):
                d.line((56, y + 3 + k, x1, y - 4 + k), fill='#f4f0e4', width=3)
        d.text((w / 2, h - 34), 'THE REST: FRIDAY. - MARA', font=art2d.fit(d, 'THE REST: FRIDAY. - MARA', HAND, w - 60, 46), fill='#a8dcf0', anchor='mm')
    return im


@art2d.cached
def overpaint(w=520, h=300, seed=3, c=(176, 182, 176)):
    """gray paint from a roller, put on by somebody who is paid by the hour"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d, r = ImageDraw.Draw(im), random.Random(seed)
    for i in range(6):
        x = 30 + i * (w - 60) / 6
        y0, y1 = r.uniform(10, 60), h - r.uniform(20, 90)
        for k in range(5):
            o = r.uniform(-4, 4)
            d.line((x + k * 9 + o, y0 + r.uniform(0, 14), x + k * 9 + o + 6, y1 - r.uniform(0, 20)), fill=c + (r.randrange(150, 215),), width=13)
        d.line((x + 20, y1 - 12, x + 20, y1 + r.uniform(4, 60)), fill=c + (200,), width=4)
    return im


@art2d.cached
def papersun(s=260):
    """cut from yellow paper by somebody aged four"""
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d, m = ImageDraw.Draw(im), s / 2
    for i in range(11):
        a, k = i * math.tau / 11, .92 if i % 2 else .80
        d.polygon([(m + m * .5 * math.cos(a - .2), m + m * .5 * math.sin(a - .2)), (m + m * k * math.cos(a), m + m * k * math.sin(a)), (m + m * .5 * math.cos(a + .2), m + m * .5 * math.sin(a + .2))], fill='#f0a030')
    d.ellipse((m * .42, m * .44, m * 1.58, m * 1.56), fill='#f8d048')
    d.ellipse((m * .72, m * .78, m * .84, m * .94), fill=INK), d.ellipse((m * 1.14, m * .74, m * 1.26, m * .90), fill=INK)
    d.arc((m * .70, m * .78, m * 1.32, m * 1.36), 15, 165, fill=RED, width=9)
    return im


@art2d.cached
def notcoming(src, w=200, h=280):
    """Eli's poster (src) with the opinion of the management on it"""
    im = Image.open(src).convert('RGBA').resize((w, h))
    s = Image.new('RGBA', (170, 54), '#e8ece8')
    d = ImageDraw.Draw(s)
    d.rectangle((3, 3, 166, 50), outline=SLATE, width=4)
    d.text((85, 28), 'NOT HERE', font=art2d.fit(d, 'NOT HERE', CAPS, 148, 46), fill=SLATE, anchor='mm')
    s = s.rotate(8, expand=True)
    im.alpha_composite(s, (12, 196))
    return im


def hang(path, u, y, w, h, d, rot=0., name='card sharp', **k):
    return card(path, X(u), Z(y, d), w, h, y=d, rot=rot, name=name, **k)


def tag(g, u, y, d, n, rot=.06):
    """white inventory label: everything here has a number now"""
    hang(note((('LOT', CAPS, 44, 32, SLATE), (str(n), SLAB, 78, 92, SLATE)), '#eef0ea', 110, 140), u, y, .27, .34, d, rot)


# ================================================================================================= the dock and its doors
def platform(K):
    """the dock itself: concrete with a steel edge in black and yellow, two flights of steps cut into it"""
    g, c = G('dock'), concrete('#77827c', .95, 1.8, .3, wet=.15)
    top, x0 = concrete('#8a948c', .6, 0, .2), X(118)
    cuts = [(X(a), X(b)) for a, b in STEPS] + [(X(1484), X(1484))]
    for a, b in cuts:
        g.box(x0, a, 0, DW, 0, ZL - .16, c, skip='t')
        g.box(x0, a, .012, DW, ZL - .16, ZL, c, top=top, skip='b')
        g.box(x0, a, -.035, .012, ZL - .17, ZL + .004, wk.hazard('#c89c38', '#262a2c', .42, .55, .7), top=steel())
        if b > a:                                                                    # five steps into the depth of the dock
            for i in range(5):
                g.box(a, b, i * .18, DW, i * .21, (i + 1) * .21, c, top=top)
                g.box(a + .03, b - .03, i * .18 - .006, i * .18 + .03, (i + 1) * .21 - .025, (i + 1) * .21 + .004, paint('#c8a040', .6, .7, .8))
            for q in (a - .06, b + .06):                                             # rail
                I = paint('#c89c38', .5, .5, .7)
                g.tube([(q, .06, ZL), (q, .06, ZL + .95), (q, .82, ZL + .95), (q, .82, ZL)], .024, I, 7)
                g.tube([(q, .06, ZL + .5), (q, .82, ZL + .5)], .016, I, 6)
        x0 = b
    r = random.Random(8)
    for n, (a, b) in DOCKS.items():                                                  # rubber buffers, chewed by lorries, and the plate that bridges the gap
        for i, u in enumerate((a + 8, b - 8)):
            x, w = X(u), .15
            g.box(x - w, x + w, -.15, -.036, .34, ZL - .20, rubber())
            for k in range(3):
                g.box(x - w - .02, x + w + .02, -.158, -.036, .40 + k * .16, .43 + k * .16, metal('#4a5054', .5, .6, .6))
        g.box(X(a + 16), X(b - 16), .10, DW - .02, ZL + .002, ZL + .022, metal('#6a7472', .45, .4, .5))
        g.box(X(a + 16), X(b - 16), .02, .10, ZL + .002, ZL + .030, metal('#8a9490', .35, .3, .4))
    g.build()
    for n, (a, b) in DOCKS.items():
        hang(note(((str(n), SLAB, 150, 78, '#d8cfae'),), '#77827c00', 150, 150), (a + b) / 2, 204, .56, .56, -.006, fade=.32)


def door_(K, f, n, lamp='#ffc070', pads='#23282a'):
    """opening n in wall f: cushions, steel frame, number, signal lamps. Returns x0, x1, z0, z1 in metres"""
    g, (a, b) = f.g, DOCKS[n]
    x0, x1, z0, z1, d = X(a), X(b), ZL, ZL + H, f.d
    f.holes.append((x0, x1, z0, z1))
    p = flat(pads, .9, .1)
    for s0, s1 in ((x0 - .26, x0 - .02), (x1 + .02, x1 + .26)):
        g.box(s0, s1, d - .22, d - .05, z0 + .02, z1 + .02, p)
        for k in range(3):                                                           # yellow marks for drivers with a hangover
            g.box(s0 + .05, s1 - .05, d - .226, d - .22, z0 + .30 + k * .34, z0 + .42 + k * .34, paint('#c8a040', .6, .6, .8))
    g.box(x0 - .28, x1 + .28, d - .24, d - .05, z1 + .03, z1 + .27, p)
    g.box(x0 - .30, x1 + .30, d - .30, d - .04, z1 + .28, z1 + .33, galv())
    for s0, s1 in ((x0 - .02, x0 + .05), (x1 - .05, x1 + .02)):
        g.box(s0, s1, d - .04, d + .17, z0 + .001, z1, struct_())
    g.box(x0 - .02, x1 + .02, d - .04, d + .17, z1 - .06, z1 + .02, struct_())
    xm = (x0 + x1) / 2
    y = SY(z1 + .62, d)
    g.box(xm - .36, xm + .36, d - .13, d - .05, z1 + .38, z1 + .98, struct_())
    hang(note(((str(n), SLAB, 170, 82, '#20262a'),), '#d8b048', 170, 160, '#20262a'), U(xm), SY(z1 + .68, d - .136), .66, .56, d - .136)
    return x0, x1, z0, z1


def struct_():
    return wk.struct('#46545a', .5)


def signal(K, n, d=DW, on='red', **more):
    """the lamp beside the door: green = the lorry may leave"""
    a, b = DOCKS[n]
    x, z = X(b) + .14, ZL + H + .62
    g = G('signal')
    g.box(x - .10, x + .10, d - .14, d - .04, z - .24, z + .22, flat('#1c2224', .5))
    g.build()
    for i, (nm, c) in enumerate((('red', '#ff4030'), ('green', '#58f090'))):
        zz = z + .09 - i * .20
        lit = nm == on
        with grab() as o:
            q = G('signal lamp')
            q.lathe([(.070, 0), (.070, -.03), (.05, -.06), (0, -.07)], x, d - .14, zz, emit(c, 10, 3.0) if lit else flat(shade(c, -.74), .3), 14, 'y')
            q.build()
            if lit:
                light('POINT', (x, d - .42, zz), 7, c, .05)
        if lit and more:
            K.flicker(f'signal{n}', (U(x) - 13, U(x) + 13, SY(zz, d) - 13, SY(zz, d) + 13), o, 'blink', **more)


def den_(n, wall, power=150, color='#ffd09a', depth=2.7, floor=None, fill=.45, lamp='bulb'):
    """the room behind door n; returns x0, x1, depth of the back wall"""
    a, b = DOCKS[n]
    x0, x1, d0, d1, zt = X(a) - .22, X(b) + .22, DW + .001, DW + depth, ZL + H + .30
    g = G('den')
    g.box(x0, x1, d0, d1, ZL - .08, ZL - .001, floor or concrete('#8e8a80', .6, 0, .2))
    g.box(x0, x1, d1, d1 + .05, ZL - .08, zt, wall)
    g.box(x0 - .05, x0, d0 + .16, d1, ZL - .08, zt, wall)
    g.box(x1, x1 + .05, d0 + .16, d1, ZL - .08, zt, wall)
    g.box(x0, x1, d0 + .16, d1, zt, zt + .05, flat('#3a3e3c'))
    g.build()
    xm = (x0 + x1) / 2
    light('AREA', (xm, d0 + depth * .45, zt - .06), power, color, 1.5, (0, 0, 0))
    light('AREA', (xm, d0 + .25, zt - .42), power * fill, color, x1 - x0 - .6, (math.radians(62), 0, 0), .35)
    return x0, x1, d1


def shutter(n, z0, color, dents=(), wear=.5, d=DW + .08, nu=44):
    """roller shutter of door n, its lower edge z0 metres above the dock. dents = (x from the middle, height above the dock, radius, how far out)"""
    a, b = DOCKS[n]
    x0, x1, zt = X(a) + .05, X(b) - .05, ZL + H + .02
    xm, zb = (x0 + x1) / 2, ZL + z0
    k = round((zt - zb) / .105)

    def bulge(x, z):
        return sum(h * math.exp(-((x - xm - cx) ** 2 + (z - ZL - cz) ** 2) / r_ ** 2) for cx, cz, r_, h in dents)

    def fn(u, v):
        x, z = x0 + (x1 - x0) * u, zb + (zt - zb) * v
        t = v * k % 1.
        return x, d - .026 * math.sin(math.pi * t) ** .7 - bulge(x, z), z
    g = G('shutter')
    g.sheet(fn, nu, k * 5, paint(color, .5, wear, .8, under='#7a4a30', metal=.2), smooth=False)
    g.box(x0, x1, d - .035, d + .03, zb - .05, zb + .025, steel())
    g.box(xm - .16, xm + .16, d - .075, d - .035, zb + .03, zb + .06, steel())
    return g.build()


def shells(K):
    """the three buildings"""
    # the tin shed
    f = wk.Shed(118, 692, 62, '#5c7a6c', rust=.55, d=DW, up=ZL + .42, other='#7a8f84', low=concrete('#7c8680', .9, 0), name='shed')
    for n in (1, 2, 3):
        door_(K, f, n)
    h = (X(394), X(448), ZL + .95, ZL + 2.25)
    f.holes.append(h)
    office(K, f, h)
    f.pitched(38, drops=(276, 480))
    wk.lantern(K, f.g, 300, 470, 24, 36, smoke=1, lit='#d8ecb8')
    wk.wallname(f, 'BAY SHED', 431, 82, .55, '#c8d2bc', wear=.35, w=2.15)
    wk.fan(K, 'dockfan', 650, 92, .55, DW - .04, lit='#cfe8b0', speed=60, power=40)
    wk.flue(K, f.g, 540, 50, 1.6, 1.5, smoke=.5)
    for a, b in DOCKS.values():
        if b < 690:
            gooseneck(f.g, X(a) + .45, DW, Z(92, DW), '#ffe0a8', 130 if a == 286 else 40, '#3a5a4c')
    f.done()
    # the ice house, older than everybody's complaints
    f = Face(692, 1064, 26, brick('#85503f', '#69402f', grime=.95, soot=.45), d=DW, trim=stone('#a8a390'), name='icehouse')
    for n in (4, 5):
        door_(K, f, n)
    for a, b in ((692, DOCKS[4][0] - 8), (DOCKS[4][1] + 8, DOCKS[5][0] - 8), (DOCKS[5][1] + 8, 1064)):                # (not across the doors)
        f.g.box(X(a), X(b), DW - .05, DW + .01, ZL, ZL + .40, stone('#8a8a7e'))
    f.picture(art2d.mural('BELLWETHER ICE', 'WE KEEP WHAT YOU GIVE US', colors=('#e4dcc4', '#a8c8c8'), w=1000, h=230, wear=.45), 868, 66, 10.4, 2.1, name='card')
    for i, u in enumerate((858,)):
        f.win(u, 122, 24, 26, 'steel', lit=True, color='#8fc8e0', fill='shelf', power=30, sill='stone', head='soldier')
    f.pilasters((699, 1057), 30, 178, w=.42)
    f.cornice(h=.42, proj=.34, mat=stone('#9a9686'))
    f.star(712, 100), f.star(1040, 100)
    f.roof(2.0)
    tank(f.g, 760, SY(Z(26, DW) - .35, DW + 1.1), DW + 1.1, r=.95, h=1.55, legs=.8)
    chimney(f.g, 996, 26, DW + 1.2, .9, 1.2, 2)
    roofvent(f.g, 900, 26, DW + 1.4, 'turbine')
    aerial(f.g, 838, 26, DW + 1.1, 1.5, bend=.5)
    f.pipe(824)
    f.done()
    # Greyline's own hall
    f = wk.Shed(1064, 1484, 60, '#5b6b76', rust=.15, d=DW, up=ZL + .30, low=concrete('#8a9290', .6, 0), name='hall')
    for n in (6, 7):
        door_(K, f, n)
    wk.sawtooth(f, 30, 70, lit='#cfe8c4', roof='#46525a')
    for u, pw in ((1164, 130), (1386, 40)):
        gooseneck(f.g, X(u), DW, Z(92, DW), '#e8ffe0', pw, '#46525a')
    f.done()
    greyline(K)


def greyline(K):
    """lower case, cold, and one letter that has had enough"""
    word, x, z, d = 'greyline', X(1310), Z(92, DW), DW - .14
    off = K.state == 'bound_home'                                                   # nobody pays for the current any more
    lit = flat('#a9b6b4', .5) if off else emit('#dcefe6', 3.0, 1.9)
    g = G('greyline board')
    g.box(x - 1.95, x + 1.95, DW - .10, DW - .045, z - .42, z + .46, paint('#39464e', .4, .15, .4))
    g.build()
    at = -1.52
    wid = dict(g=.44, r=.34, e=.43, y=.42, l=.22, i=.22, n=.44)
    for i, c in enumerate(word):
        w = wid[c]
        with grab() as o:
            text(c, x + at + w / 2, z + (-.09 if c in 'gy' else .07 if c in 'li' else 0.), .62 if c in 'gyli' else .46, lit, 'Righteous-Regular.ttf', y=d, ext=.012, bev=0, name='text sharp')
        if c == 'y' and not off:
            K.flicker('letter_y', (U(x + at) - 5, U(x + at + w) + 5, 78, 108), o, 'buzz', every=[2, 7])
        at += w
    if not off:
        light('AREA', (x, d - .5, z), 16, '#dcefe6', 2.6, (math.radians(-90), 0, 0), .6)
    life.alive(K, 'gull dark sign' if off else 'gull sign', 'gull', 1344, SY(z + .46, DW - .08), -1, DW - .08)
    life.bird(K, 'gull', 1272, SY(z + .46, DW - .08), 'stand', 1, DW - .08)


# ================================================================================================= 1: the barber
def barber_chair(g, x, d, c, turn=0.):
    n0, L, ch, z = len(g.v), paint(c, .35, .35, .4), chrome(), ZL
    g.lathe([(0, .0), (.30, .0), (.30, .03), (.22, .06), (.07, .09), (.06, .42), (.12, .46), (0, .46)], x, d, z, ch, 20)
    g.box(x - .29, x + .29, d - .28, d + .24, z + .46, z + .60, L)
    g.box(x - .27, x + .27, d + .16, d + .28, z + .60, z + 1.14, L)
    for k in range(3):
        g.box(x - .25 + k * .175, x - .25 + k * .175 + .15, d + .145, d + .162, z + .66, z + 1.10, L)
    g.box(x - .13, x + .13, d + .17, d + .27, z + 1.18, z + 1.34, L)
    g.tube([(x, d + .22, z + 1.12), (x, d + .22, z + 1.2)], .02, ch, 6)
    for s in (-1, 1):
        g.tube([(x + s * .33, d + .2, z + .56), (x + s * .33, d + .2, z + .80), (x + s * .33, d - .22, z + .80), (x + s * .33, d - .24, z + .56)], .022, ch, 7)
        g.box(x + s * .33 - .045, x + s * .33 + .045, d - .2, d + .16, z + .80, z + .85, L)
        g.tube([(x + s * .16, d - .28, z + .50), (x + s * .16, d - .46, z + .20)], .016, ch, 6)
    g.box(x - .22, x + .22, d - .52, d - .42, z + .16, z + .20, ch)
    if turn:
        g.turn(turn, x, d, n0)


def emptied(K, n, d1, marks, drag, tag_at):
    """a room after the lorry has been: worn places where things stood (x, depth, radius), the tracks over which they left, and the number nobody needs any more"""
    g, dark, pale = G('marks noink flat'), flat('#5c564c', .95), flat('#aaa496', .9)
    for x, d, q in marks:
        g.lathe([(q, 0), (q + .035, 0)], x, d, ZL + .004, dark, 28)
        g.lathe([(0, 0), (q, 0)], x, d, ZL + .003, pale, 28)
    for a, d, b in drag:                                                             # from where it stood to the plate at the edge
        for s in (-.13, .13):
            q = [(a + s + (b - a) * t * t, d + (DW - .06 - d) * t) for t in (i / 10 for i in range(11))]
            for (xa, ya), (xb, yb) in zip(q, q[1:]):
                g.poly([(xb - .02, yb, ZL + .006), (xb + .02, yb, ZL + .006), (xa + .02, ya, ZL + .006), (xa - .02, ya, ZL + .006)], dark)
    g.build()
    u, dd, rot = tag_at                                                              # it has fallen, and leans at the foot of the wall
    hang(note((('LOT', CAPS, 44, 32, SLATE), (str(n), SLAB, 78, 92, SLATE)), '#eef0ea', 110, 140), u, SY(ZL + .23, dd), .32, .41, dd, rot)


def barber(K):
    x0, x1, d1 = den_(1, roomwall('#a8b8a0', '#ffd8a0', .55, ZL, ZL + 3.), 130, '#ffcf94')
    if K.state == 'barber_home':
        g = G('pale place noink flat')                                               # the mirror hung over the wall's dirt
        g.quad(X(210) - 1.30, X(210) + .50, ZL + .66, ZL + 1.58, d1 - .004, flat('#c8d2bc', .9))
        g.build()
        emptied(K, 1, d1, [(X(u), DW + dd, .27) for u, dd in ((180, .95), (208, 1.25), (237, .90))], [(X(180), DW + .95, X(192)), (X(208), DW + 1.25, X(206)), (X(237), DW + .90, X(224))], (226, d1 - .42, .32))
        g = G('broom')                                                               # he has swept before he went
        g.tube([(X(247), d1 - .55, ZL + .12), (X(251), d1 - .06, ZL + 1.55)], .020, wood('#c8a068'), 7)
        g.box(X(247) - .19, X(247) + .19, d1 - .62, d1 - .50, ZL + .09, ZL + .17, wood('#8a5a34'))
        g.box(X(247) - .18, X(247) + .18, d1 - .61, d1 - .51, ZL, ZL + .09, flat('#c8a858', .9))
        g.build()
        K.glow(210, 150, 58, '#ffcf94', .16)
        return
    g, x = G('barber'), X(210)
    for u, c, dd, t in ((180, '#a8342c', .95, .25), (208, '#2f7a78', 1.25, -.1), (237, '#d8c8a0', .90, -.3)):
        barber_chair(g, X(u), DW + dd, c, t)
    st.cat(g, 208, DW + 1.15, ZL + .60, '#d8924a')                                    # next, please
    # the mirror leans at the back, with a shelf of bottles still in their box
    g.box(x - 1.35, x + .55, d1 - .10, d1 - .06, ZL + .62, ZL + 1.62, wood('#7a4a34'))
    g.quad(x - 1.28, x + .48, ZL + .68, ZL + 1.56, d1 - .106, metal('#a8bcc0', .08, 0., .3))
    g.build()
    hang(note((('NEXT, PLEASE', SLAB, 60, 44, '#a8342c'),), '#f2e8d0', 340, 88, '#a8342c'), 238, 119.5, 1.05, .27, d1 - .115, -.03)
    tag(None, 180, 151, DW + .32, 1)
    # the pole still turns: somebody has plugged it in, just to see
    px, d, z0 = X(249), DW + .30, ZL + .50
    g = G('pole')
    g.box(px - .17, px + .17, d - .15, d + .15, ZL, ZL + .44, wood('#a88858', tone=.6))
    for z in (z0, z0 + .92):
        g.lathe([(.10, -.06), (.115, -.02), (.115, .03), (.09, .06), (0, .07)], px, d, z, chrome(), 18)
    g.lathe([(.078, .04), (.078, .90)], px, d, z0, emit('#fff2dc', 1.5, 1.1), 18)
    g.build()
    sets = []
    for i in range(6):
        with grab() as o:
            q = G('pole stripes')
            for k in range(-2, 7):
                za = z0 + (k + i / 6) * .20
                for c, o_ in (('#d83a30', 0.), ('#2f62b0', .10)):
                    def fn(u, v, za=za, o_=o_):
                        t = math.pi * u
                        z = za + o_ + .16 * u + .055 * v
                        return px - .083 * math.cos(t), d - .083 * math.sin(t), min(max(z, z0 + .05), z0 + .87)
                    q.sheet(fn, 8, 1, emit(c, 1.2, .9))
            q.build()
        sets.append(o)
    K.anim('pole', (244, 254, 130, 164), 6, 9, swap(sets))
    K.glow(210, 150, 58, '#ffcf94', .16)


# ================================================================================================= 2: stuck
def stuck(K):
    """what the forklift did from the inside, three times"""
    den_(2, flat('#20282a'), 26, '#ffd8a0', 1.2)
    with grab() as o:
        shutter(2, 0., '#7d8b86', ((-.66, 1.42, .20, .30), (.14, 1.46, .20, .34), (-.26, 1.60, .55, .12)))
        hang(chalk_((('LATE', 76, 92, 50), ('x3', 86, 246, 52), ('BRAKES x0', 50, 150, 130)), 300, 170), 330, 157, 2.0, 1.06, DW - .02, .05)
        hang(note((('KNOCK FIRST', CAPS, 60, 38, INK), ('IT KNOCKS BACK', HAND, 34, 88, RED)), '#e8dcb0', 230, 116), 353, 128, .62, .31, DW + .02, -.04)
    light('AREA', (X(286) - .1, DW - 1.0, ZL + 2.5), 42, '#ffe0a8', .3, aim_rot((X(286) - .1, DW - 1.0, ZL + 2.5), (X(336), DW, ZL + 1.0)))       # rakes across the dents
    K.anim('thump', (284, 372, 106, 182), 4, 12, lambda i: moved_to(o, (0., (0., -.05, .015, -.025)[max(i, 0)], (0., .02, 0., .01)[max(i, 0)])), wait=[6, 15], runs=2)
    g = G('stuck things')
    g.box(X(300), X(326), .30, .50, ZL, ZL + .10, wood('#8a6a4a'))
    g.build()


def moved_to(objs, v):
    """places objects at an offset from where they were built (cards keep their own origin)"""
    for o in objs:
        if 'home' not in o:
            o['home'] = tuple(o.location)
        h = o['home']
        o.location = (h[0] + v[0], h[1] + v[1], h[2] + v[2])


# ================================================================================================= the dock office
def office(K, f, h):
    g, (x0, x1, z0, z1), d = f.g, h, DW
    fr = paint('#4a5c58', .5, .4, .6)
    for a, b, c, e in ((x0 - .06, x0, z0, z1), (x1, x1 + .06, z0, z1), (x0 - .06, x1 + .06, z1, z1 + .07), (x0 - .06, x1 + .06, z0 - .07, z0)):
        g.box(a, b, d - .10, d + .14, c, e, fr)
    g.box((x0 + x1) / 2 - .02, (x0 + x1) / 2 + .02, d + .02, d + .06, z0, z1, fr)
    g.box(x0 - .16, x1 + .16, d - .34, d - .04, z0 - .11, z0 - .07, wood('#7a5a40'))                    # counter for those who sign
    q = G('office room')
    q.box(x0 - .3, x1 + .3, d + 1.7, d + 1.75, z0 - 1., z1 + .4, roomwall('#8f9a72', '#ffd890', .8, z0 - .6, z1 + .3))
    for a, b in ((x0 - .35, x0 - .3), (x1 + .3, x1 + .35)):
        q.box(a, b, d + .16, d + 1.7, z0 - 1., z1 + .4, flat('#7a8466'))
    q.box(x0 - .3, x1 + .3, d + .16, d + 1.7, z1 + .4, z1 + .45, flat('#5a6050'))
    q.box(x0 - .3, x1 + .3, d + .35, d + .95, z0 - .14, z0 - .08, wood('#7a5438'))                      # desk
    xl = x0 + .26                                                                                     # lamp, ledgers, spike of slips, mug
    q.tube([(xl, d + .6, z0 - .08), (xl, d + .6, z0 + .22), (xl + .16, d + .5, z0 + .34)], .014, brass(), 6)
    q.lathe([(.12, 0), (.05, .10), (0, .11)], xl + .17, d + .48, z0 + .27, paint('#2f7a5a', .3, .1, .2), 14)
    q.ball(xl + .17, d + .48, z0 + .27, .04, emit('#ffe0a0', 12, 3.2), 8)
    for i, c in enumerate(('#7a3a34', '#3a5a6a', '#8a7a4a', '#4a6a4a')):
        q.box(x1 - .62 + .02 * (i % 2), x1 - .20 + .02 * (i % 3), d + .45, d + .75, z0 - .08 + i * .07, z0 - .015 + i * .07, paint(c, .6, .3, .4))
    q.build()
    light('POINT', (xl + .2, d + .42, z0 + .20), 16, '#ffd890', .05)
    light('AREA', ((x0 + x1) / 2, d + .9, z1 + .3), 50, '#ffe0a8', 1.2, (0, 0, 0))
    hang(note((('ROTA', SLAB, 60, 34, INK), ('NIGHT  BERT', CAPS, 44, 86, INK), ('NIGHT  BERT', CAPS, 44, 128, INK), ('NIGHT  BERT ?', CAPS, 44, 170, RED)), '#eee8d4', 200, 200), 404, 121.5, .52, .50, d + 1.69, .02)
    living('clerk', 'townd', (x0 + x1) / 2 + .22, d + 1.15, z0 - 1.02, 'talk', clip=(395, 447, 100, 152), wait=[3, 9], dress=4, glow=.4)
    hang(note((('DOCK OFFICE', SLAB, 60, 38, '#f0ead8'),), '#3a5048', 380, 76), 421, 109.5, 1.45, .29, d - .055)
    hang(note((('SIGN HERE', CAPS, 60, 36, INK), ('FOR EVERYTHING', CAPS, 44, 84, INK)), '#e8dcb0', 230, 112), 384, 146, .52, .26, d - .055, .04)
    K.glow(421, 134, 34, '#ffd890', .14)


# ================================================================================================= 3: Marlo's Shoes
def shoes(K):
    x0, x1, d1 = den_(3, roomwall('#a07a70', '#ffb890', .5, ZL, ZL + 3.), 120, '#ffc09a')
    xm, d = X(544), d1 - .24
    # the shop sign, as long as the shop was wide
    g = G('marlo')
    zs = ZL + .84
    g.box(xm - 1.66, xm + 1.66, d - .10, d + .08, zs, zs + .86, paint('#8a2a38', .35, .3, .5), front=paint('#a83242', .3, .25, .45))
    for a, b, c, e in ((-1.70, 1.70, .86, .91), (-1.70, 1.70, -.05, 0.), (-1.71, -1.66, 0., .86), (1.66, 1.71, 0., .86)):
        g.box(xm + a, xm + b, d - .13, d + .08, zs + c, zs + e, brass())
    for a in (-1.2, 1.2):
        g.box(xm + a - .22, xm + a + .22, d - .1, d + .1, ZL, zs - .05, wood('#a88858', tone=.6))
    g.build()
    text("MARLO'S", xm, zs + .57, .36, paint('#f4e6c4', .4, .2, .3), SLAB, y=d - .105, ext=.02, width=2.2, name='text sharp')
    text('SHOES', xm, zs + .21, .25, paint('#f0c050', .4, .2, .3), SLAB, y=d - .105, ext=.02, width=1.35, name='text sharp')
    pts = [(xm - 1.55 + i * .31, zs + .80) for i in range(11)] + [(xm - 1.55 + i * .31, zs + .06) for i in range(11)]
    for k in range(3):
        with grab() as o:
            q = G('marlo bulbs')
            for i, (x, z) in enumerate(pts):
                if i % 3 == k and i not in (4, 9, 14, 15):
                    q.ball(x, d - .125, z, .036, emit('#ffd890', 9, 3.), 8)
            q.build()
        K.flicker(f'marlo{k}', (490, 594, 108, 152), o, 'chase', step=k, steps=3, period=1.8)
    g = G('dead bulbs')
    for i in (4, 9, 14, 15):
        g.ball(pts[i][0], d - .125, pts[i][1], .034, flat('#5a5448', .3), 8)
    # the giant shoe from the roof
    x, z, s, q = X(520), ZL, .92, DW + .78
    sole, up, lace = flat('#3a2620', .5), paint('#c8842e', .25, .2, .3, coat=.4), flat('#f0e6d0')
    g.slab([(x - .62, z + .02), (x - .30, z + .02), (x - .26, z + .10), (x + .10, z + .08), (x + .62, z + .02), (x + .70, z + .12), (x + .64, z + .20), (x - .62, z + .20)], q - .02, q + .46, sole)
    g.slab([(x - .60, z + .20), (x + .64, z + .20), (x + .62, z + .34), (x + .44, z + .46), (x + .16, z + .52), (x - .04, z + .74), (x - .14, z + .86), (x - .58, z + .92), (x - .64, z + .60)], q, q + .44, up)
    g.slab([(x + .36, z + .205), (x + .645, z + .205), (x + .625, z + .335), (x + .50, z + .42)], q - .012, q, paint('#8a4a22', .25, .2, .3))
    g.slab([(x - .62, z + .205), (x - .42, z + .205), (x - .46, z + .60), (x - .63, z + .62)], q - .012, q, paint('#8a4a22', .25, .2, .3))
    for i in range(4):
        a = (x + .20 - i * .085, z + .50 + i * .085)
        g.tube([(a[0], q - .02, a[1]), (a[0] - .12, q - .02, a[1] - .09)], .017, lace, 5)
        g.ball(a[0] - .12, q - .015, a[1] - .09, .022, brass(), 6)
    # boxes, sorted by size and by hope; a slanted stool for trying on
    r = random.Random(3)
    for c in range(3):
        for i in range((5, 7, 4)[c]):
            o = r.uniform(-.03, .03)
            g.box(X(556) + c * .36 + o, X(556) + c * .36 + .33 + o, DW + .72, DW + 1.0, ZL + i * .125, ZL + i * .125 + .118, paint(r.choice(('#d8ccb0', '#c86a4a', '#5a8a88', '#e0b860')), .8, .4, .3))
    g.build()
    hang(note((('SIZE 12', CAPS, 50, 32, INK), ('LEFT ONLY', CAPS, 38, 74, RED)), '#f2ecdc', 170, 100), 570, 154, .40, .235, DW + .70, .05)
    tag(None, 536, 160, DW + .74, 3, -.08)
    K.glow(542, 146, 60, '#ffb890', .15)


# ================================================================================================= 4: the piano
def piano(K):
    """the shutter is half way up: somebody in a Greyline jacket has been going to load it for an hour"""
    x0, x1, d1 = den_(4, roomwall('#8a7458', '#ffc870', .5, ZL, ZL + 3.), 100, '#ffc880', 2.0, wood('#7a5a40', along='y'))
    if K.state == 'piano_home':                                                      # and the guard has gone home as well
        shutter(4, 2.12, '#6d7f86', ((.7, 2.35, .3, .06),))
        g = G('pale place noink flat')
        g.quad(X(752) - .76, X(752) + .76, ZL, ZL + 1.28, d1 - .004, flat('#b49a74', .9))
        g.build()
        emptied(K, 4, d1, [(X(752), d1 - 1.02, .17)], [(X(752) - .55, d1 - .45, X(748) - .4), (X(752) + .55, d1 - .45, X(752) + .5)], (788, d1 - .42, -.30))
        K.glow(760, 160, 46, '#ffc470', .16)
        K.add_ambient('dust_motes', 760, 160, w=70, h=30, rate=.4)
        return
    shutter(4, 1.52, '#6d7f86', ((.7, 2.2, .3, .06),))
    with own(K, 44), grab() as o:
        ins.piano(K, 752, None, '#6a3626', name=None, stool=False)
    moved(o, 0., d1 - .02, ZL)
    x, d = X(752), d1 - 1.02
    g, C, T, B = G('player'), cloth('#5a6a74'), cloth('#2e3a44'), flat('#1e1a18', .4)
    g.lathe([(.03, 0), (.03, .40)], x, d, ZL, brass(), 10)
    for a in range(3):
        t = a * math.tau / 3 + .5
        g.tube([(x, d, ZL + .12), (x + .22 * math.cos(t), d + .16 * math.sin(t), ZL + .01)], .018, iron(), 6)
    g.lathe([(0, .0), (.19, .0), (.20, .05), (.18, .09), (0, .09)], x, d, ZL + .40, paint('#8a2f34', .5, .2, .3), 18)
    g.ball(x, d, ZL + .58, .21, T, 16, .12, .17)                                       # seat, back, shoulders, arms on the keys
    g.lathe([(.17, 0), (.19, .10), (.21, .30), (.235, .46), (.20, .56), (.08, .62), (0, .62)], x, d, ZL + .60, C, 18)
    for s in (-1, 1):
        g.tube([(x + s * .20, d + .02, ZL + 1.10), (x + s * .33, d + .12, ZL + .86), (x + s * .27, d + .36, ZL + .82)], [.075, .065, .05], C, 8)
    g.tube([(x - .10, d - .02, ZL + .56), (x - .20, d + .30, ZL + .50), (x - .20, d + .34, ZL + .10)], [.09, .08, .06], T, 8)
    g.box(x - .26, x - .14, d + .20, d + .46, ZL, ZL + .09, B)
    g.tube([(x + .10, d - .02, ZL + .56), (x + .22, d + .20, ZL + .50), (x + .24, d + .10, ZL + .12)], [.09, .08, .06], T, 8)
    g.build()
    hang(note((('GREYLINE', CAPS, 64, 34, '#e4ebe8'), ('SECURITY', CAPS, 44, 80, '#e4ebe8')), '#4c5a64', 220, 110), U(x), SY(ZL + .98, d - .235), .34, .17, d - .235)
    # the right foot keeps time
    sets = []
    for i in range(3):
        with grab() as o:
            q = G('foot')
            t = (0., .07, .14)[i]
            q.slab([(x + .17, ZL + .005), (x + .37, ZL + .005 + t * .4), (x + .47, ZL + .01 + t), (x + .46, ZL + .06 + t), (x + .32, ZL + .11 + t * .5), (x + .17, ZL + .13)], d - .02, d + .10, B)
            q.build()
        sets.append(o)
    K.anim('tapping', (752, 772, 164, 182), 3, 7, swap(sets), mode='pingpong')
    # his cap and his orders lie on the dock; a sandwich keeps them from blowing away
    g = G('orders')
    g.lathe([(.12, 0), (.13, .04), (.15, .08), (.13, .10), (0, .11)], X(792), DW + .26, ZL, cloth('#5a6a74'), 16)
    g.box(X(792) - .13, X(792) + .13, DW + .08, DW + .20, ZL, ZL + .02, flat('#22282c', .3))
    g.build()
    hang(note((('LOAD BY 9', SLAB, 60, 40, INK), ('(IT IS 11)', HAND, 44, 98, RED)), '#eee8d4', 210, 130), 779, 131, .62, .38, DW + .035, .05)
    tag(None, 779, 160, d1 - .70, 4, .1)
    K.glow(760, 160, 46, '#ffc470', .16)
    K.add_ambient('dust_motes', 760, 160, w=70, h=30, rate=.4)


# ================================================================================================= 5: the nursery
def pram(g, x, d, z, c, cr, flip=1):
    n0, ch = len(g.v), chrome()
    for sx in (-.36, .36):
        for q in (0, .42):
            g.ring(x + sx, 0, z + .21, .18, .21, d + q - .012, d + q + .012, flat('#2a2630'), 20)
            for i in range(4):
                t = i * math.pi / 4
                g.tube([(x + sx - .19 * math.cos(t), d + q, z + .21 - .19 * math.sin(t)), (x + sx + .19 * math.cos(t), d + q, z + .21 + .19 * math.sin(t))], .007, ch, 3)
        g.tube([(x + sx, d, z + .21), (x + sx * .4, d + .02, z + .50)], .014, ch, 5)
    g.slab([(x - .46, z + .52), (x - .22, z + .42), (x + .22, z + .42), (x + .48, z + .52), (x + .56, z + .84), (x - .56, z + .84)], d - .02, d + .44, paint(c, .3, .2, .3, coat=.4))
    g.box(x - .57, x + .57, d - .04, d + .46, z + .84, z + .88, cr)
    for i in range(6):
        a0, a1 = math.radians(100 + i * 17), math.radians(100 + (i + 1) * 17)
        if flip < 0:
            a0, a1 = math.pi - a1, math.pi - a0
        p = lambda a: (x - flip * .12 + .46 * math.cos(a), z + .87 + .46 * math.sin(a))
        (p0, z0), (p1, z1) = p(a0), p(a1)
        g.poly([(p1, d - .03, z1), (p0, d - .03, z0), (p0, d + .45, z0), (p1, d + .45, z1)], cloth(c))
        g.poly([(x - flip * .12, d - .03, z + .87), (p0, d - .03, z0), (p1, d - .03, z1)], cloth(shade(c, .10 if i % 2 else 0.)))
    g.tube([(x + flip * .50, d + .2, z + .80), (x + flip * .74, d + .2, z + 1.02), (x + flip * .84, d + .2, z + 1.0)], .018, ch, 6)


def rocking_horse(g, x, d, z, c='#d8cdb8'):
    m, s, red = paint(c, .5, .35, .4), flat('#6a4a34', .9), paint('#b8382e', .4, .3, .3)
    for q in (-.14, .14):
        g.ring(x, 0, z + 1.02, .96, 1.02, d + q - .02, d + q + .02, red, 14, math.radians(238), math.radians(302))
        for a, b in ((-.34, -.22), (.34, .24)):
            g.tube([(x + a, d + q, z + .10), (x + b, d + q * .7, z + .48)], .035, m, 7)
    g.ball(x, d, z + .56, .34, m, 16, .17, .15)
    g.tube([(x + .24, d, z + .60), (x + .40, d, z + .90)], [.13, .09], m, 10)
    g.slab([(x + .30, z + .88), (x + .56, z + .74), (x + .64, z + .82), (x + .50, z + .98), (x + .42, z + 1.06), (x + .32, z + 1.0)], d - .06, d + .06, m)
    for i in range(5):
        g.ball(x + .22 + i * .03, d, z + .70 + i * .075, .055, s, 8)
    g.ball(x + .47, d - .065, z + .92, .017, flat('#141218', .2), 6)
    g.tube([(x - .32, d, z + .60), (x - .46, d, z + .52), (x - .48, d, z + .32)], [.05, .05, .02], s, 7)
    g.box(x - .14, x + .12, d - .175, d + .175, z + .68, z + .75, red)


def nursery(K):
    x0, x1, d1 = den_(5, roomwall('#8088a8', '#e8c8d8', .42, ZL, ZL + 3.), 92, '#ffe4c4')
    g = G('nursery')
    pram(g, X(936), DW + .55, ZL, '#3a5a86', cloth('#efe4cc'))
    rocking_horse(g, X(972), DW + 1.05, ZL)
    # small chairs, stacked by somebody large, on the table where they ate their soup
    tx, td = X(1000), DW + .75
    g.box(tx - .48, tx + .40, td, td + .5, ZL + .44, ZL + .48, paint('#d8a83a', .4, .3, .3))
    for a in (-.42, .34):
        for b in (.05, .45):
            g.box(tx + a - .02, tx + a + .02, td + b - .02, td + b + .02, ZL, ZL + .44, wood('#a88858'))
    for a, c, zz in ((-.24, '#c84a3a', .48), (.16, '#3a8a6a', .48), (-.20, '#3a6aa8', .92)):
        m, z = paint(c, .4, .3, .3), ZL + zz
        g.box(tx + a - .14, tx + a + .14, td + .10, td + .36, z + .20, z + .23, m)
        g.box(tx + a - .14, tx + a + .14, td + .34, td + .37, z + .28, z + .46, m)
        for p in (-.12, .12):
            for q in (.11, .35):
                g.box(tx + a + p - .012, tx + a + p + .012, td + q - .012, td + q + .012, z, z + (.46 if q > .2 else .20), m)
    # pegs with names, five small coats' worth; one mitten
    zp = ZL + .92
    g.box(X(924), X(990), d1 - .05, d1 - .02, zp, zp + .09, wood('#c8a068'))
    for i in range(5):
        g.tube([(X(930) + i * .48, d1 - .05, zp + .03), (X(930) + i * .48, d1 - .12, zp + .05)], .016, paint(('#c84a3a', '#d8a83a', '#3a8a6a', '#3a6aa8', '#8a4a7a')[i], .4), 6)
    g.box(X(930) + .92, X(930) + 1.02, d1 - .13, d1 - .10, zp - .16, zp + .02, cloth('#c84a3a'))
    # the moon by which they slept is still plugged in
    g.build()
    for i, t in enumerate(('ADA', 'TOM', 'BEA', 'LEO', 'IDA')):
        hang(note(((t, HAND, 50, 30, INK),), '#f2ead4', 110, 60), U(X(930) + i * .48), SY(zp + .17, d1 - .03), .27, .147, d1 - .03, (-.05, .04, 0., -.03, .06)[i])
    hang(papersun(), 936, SY(ZL + 1.40, d1), .54, .54, d1 - .03)
    with grab() as o:
        q = G('moonlamp')
        q.slab([(X(1006) + .20 * math.cos(t), ZL + 1.36 + .20 * math.sin(t)) for t in [math.radians(60 + i * 24) for i in range(11)]]
               + [(X(1006) + .07 + .155 * math.cos(t), ZL + 1.36 + .155 * math.sin(t)) for t in [math.radians(290 - i * 22) for i in range(10)]], d1 - .10, d1 - .04, emit('#fff0b0', 7, 2.8))
        q.build()
        light('POINT', (X(1006), d1 - .4, ZL + 1.36), 12, '#ffeaa0', .08)
    K.flicker('moonlamp', (992, 1020, 112, 146), o, 'slow', every=[8, 20])
    hang(note((('LITTLE LANTERN', SLAB, 54, 36, '#f6ecd0'), ('NURSERY', SLAB, 44, 88, '#f0c050')), '#2f6a64', 420, 120, '#f0c050'), 965, 168.4, 1.75, .50, DW + .22, -.03)
    # paper birds on threads, turning in the draught
    with grab() as o:
        q, x, d, z = G('paper birds noink'), X(962), DW + .55, ZL + H - .16
        q.tube([(x - .42, d, z), (x + .42, d, z)], .012, wood('#c8a068'), 5)
        for i, c in enumerate(('#f0e8d8', '#e8785a', '#f0c050', '#7ab8b0')):
            a, h_ = x - .40 + i * .266, z - (.50, .68, .44, .60)[i]
            q.tube([(a, d, z), (a, d, h_)], .005, flat('#e8e0d0'), 3)
            q.poly([(a - .12, d - .01, h_ + .07), (a, d - .01, h_ - .03), (a + .02, d - .01, h_ + .03)], flat(c, .9))
            q.poly([(a, d - .012, h_ - .03), (a + .12, d - .012, h_ + .08), (a + .02, d - .012, h_ + .03)], flat(shade(c, -.15), .9))
        q.build()
    K.sprite('paperbirds', 'sway', 962, SY(z, d), o, amp=5, speed=.7)
    tag(None, 921, 158, DW + .50, 5)
    K.glow(964, 148, 62, '#ffe0b0', .15)


# ================================================================================================= 6: paint, again
def tags(K):
    den_(6, flat('#20282a'), 1, '#ffffff', 1.)
    shutter(6, 0., '#7e8a90', ((-1.1, 1.9, .3, .10),), .3)
    d = DW + .035
    for t, u, y, w, h_, rot, c, s in (('MOLES', 1174, 130, 1.8, .80, .08, ('#8ae05a', '#3a7a3a', '#141c14'), 1), ('DOGS', 1213, 142, 1.6, .74, -.06, ('#ff8a3a', '#b8382a', '#1c1420'), 2),
                                      ('RATS', 1174, 162, 1.7, .74, .03, ('#d878e8', '#7a3a9a', '#1c1420'), 3)):
        hang(art2d.graffiti(t, 'throw', c, s), u, y, w, h_, d - .002 * s, rot)
    for u, y, w, s in ((1174, 129, 1.45, 3), (1217, 141, 1.30, 5), (1176, 163, 1.4, 9)):
        hang(overpaint(seed=s), u, y, w, .52, d - .010 - .001 * s, 0., fade=0.)
    hang(chalk_((('NICE TRY', 66, 150, 60),), 300, 110, (250, 226, 110), 4), 1214, 163, 1.55, .57, DW - .02, .07)
    light('AREA', (X(1148) - .1, DW - 1.1, ZL + 2.6), 40, '#ecffe4', .3, aim_rot((X(1148) - .1, DW - 1.1, ZL + 2.6), (X(1200), DW, ZL + 1.0)))
    g = G('paint things')                                                             # the bucket is never put away
    for u, dd in ((1158, .40), (1168, .56), (1163, .62)):
        g.lathe([(.12, 0), (.13, .27), (.14, .28), (.11, .28), (.11, .24), (0, .24)], X(u), dd, ZL, galv(), 18)
        g.lathe([(.11, 0), (0, .0)], X(u), dd, ZL + .255, flat('#8a9294', .35), 16)
        g.lathe([(.129, .06), (.133, .20)], X(u), dd, ZL, flat('#eef0ea'), 18)
    g.tube([(X(1228), .5, ZL + .02), (X(1233), DW - .02, ZL + 1.45)], .016, wood('#c8a068'), 6)
    g.tube([(X(1233) - .15, DW - .03, ZL + 1.50), (X(1233) + .15, DW - .03, ZL + 1.50)], .055, flat('#8a9294', .9), 10)
    g.build()


# ================================================================================================= 7: the boat
def boat(K):
    x0, x1, d1 = den_(7, roomwall('#7f918c', '#d8f0c8', .45, ZL, ZL + 3.), 95, '#dcf2d0', 2.8)
    xm, d, L = X(1408), DW + 1.35, 1.52
    beam = lambda a: .46 * max(0., 1 - abs(a / L) ** 2.6) ** .7
    gun = lambda a: ZL + 1.02 + .13 * (a / L) ** 2 + (.06 if a > 1.2 else 0.)
    keel = lambda a: ZL + .46 + .34 * max(0., abs(a / L) - .72) ** 1.4 * 2.2

    def hull(s, v0, v1):
        def fn(u, v):
            a, t = -L + 2 * L * u, v0 + (v1 - v0) * v
            return xm + a, d + s * beam(a) * (.18 + .82 * t ** .55), keel(a) + (gun(a) - keel(a)) * t
        return fn
    g = G('boat')
    for s in (1, -1):
        g.sheet(hull(s, 0., .42), 30, 6, paint('#8a3a30', .5, .5, .6))
        g.sheet(hull(s, .42, .80), 30, 4, paint('#2f6f8a', .4, .35, .4))
        g.sheet(hull(s, .80, 1.), 30, 2, paint('#efe6d0', .4, .35, .4))
        g.tube([(xm - L + 2 * L * i / 24, d + s * (beam(-L + 2 * L * i / 24) + .012), gun(-L + 2 * L * i / 24) + .01) for i in range(25)], .024, wood('#a8703c'), 6)
    for a in (-.6, .3):
        g.box(xm + a - .12, xm + a + .12, d - .40, d + .40, ZL + .90, ZL + .93, wood('#b8885a'))
    for a in (-.8, .8):                                                                # trestles
        for q in (-.35, .35):
            g.tube([(xm + a - .22, d + q, ZL), (xm + a, d + q, ZL + .50)], .03, wood('#a88858'), 6)
            g.tube([(xm + a + .22, d + q, ZL), (xm + a, d + q, ZL + .50)], .03, wood('#a88858'), 6)
        g.box(xm + a - .06, xm + a + .06, d - .48, d + .48, ZL + .46, ZL + .53, wood('#a88858'))
    for q, z in ((.10, 0.), (.22, .03)):                                               # oars, and a rod with a sock on it
        g.tube([(xm - 1.7, d + q, ZL + 1.16 + z), (xm + 1.1, d + q, ZL + 1.26 + z)], .022, wood('#c8a068'), 6)
        g.box(xm + 1.05, xm + 1.55, d + q - .015, d + q + .015, ZL + 1.20 + z, ZL + 1.34 + z, wood('#c8a068'))
    g.build()
    text('LATE LUNCH', xm + .02, ZL + .80, .145, emit('#fff4d8', 1.2, .9), SLAB, y=d - .475, ext=.003, bev=0, width=1.15, name='text sharp')
    # one crate that nobody else may touch, with a crowned lid; its lamp blinks
    g, cx, q = G('rook crate'), X(1452), DW + .42
    W = wood('#8a6a48', tone=.5)
    g.box(cx - .44, cx + .40, q, q + .6, ZL + .08, ZL + .92, W)
    for z in (ZL + .08, ZL + .82):
        g.box(cx - .47, cx + .43, q - .03, q, z, z + .10, wood('#6a4e34'))
    for a in (-.47, .33):
        g.box(cx + a, cx + a + .10, q - .028, q, ZL + .18, ZL + .82, wood('#6a4e34'))
    for a in (-.3, .2):
        g.box(cx + a - .06, cx + a + .06, q, q + .6, ZL, ZL + .08, wood('#6a4e34'))
    # sheave and hook of a crane on top
    g.lathe([(.05, -.06), (.24, -.06), (.21, 0), (.24, .06), (.05, .06)], cx - .10, q + .28, ZL + 1.16, wk.struct('#c8963a', .5), 20, 'y')
    g.box(cx + .16, cx + .34, q + .1, q + .45, ZL + .92, ZL + 1.06, iron())
    g.build()
    hang(note((('ROOK', SLAB, 92, 52, INK), ('FLOOR ONLY', CAPS, 58, 122, RED)), '#d8c8a0', 210, 160), 1451, SY(ZL + .50, q), .60, .46, q - .004)
    tag(None, 1382, 147, d - .47, 7, -.08)
    wk.striplight(K, 'tube7', 1412, 117, 1.5, DW + .9, 60, '#dcf4d8', .4, buzz=[5, 13])
    wk.chain(K, 'dockchain', 1383, 104, 134, DW + .4, 'hook', .045, 2.4, .8)
    K.glow(1414, 146, 62, '#dcf2d0', .15)


# ================================================================================================= between the doors
def between(K):
    g, d = G('between'), DW - .05
    # x 120..160: what the gatekeeper thinks of drivers
    wk.notice(g, '', 141, 150, 1.0, DW - .05, .02, 'notice', ('SOUND HORN', 'WE ARE ASLEEP'))
    # x 372..392 and 452..490: the office's bell, fire buckets
    wk.buckets(g, 470, 140, 2, DW - .05)
    # x 598..690: hose reel, a coat hook, and the driver's supper on the edge
    x, z = X(630), ZL + 1.25
    g.box(x - .42, x + .42, DW - .10, DW - .05, z - .42, z + .42, paint('#a8322a', .4, .3, .5))
    g.lathe([(.34, -.06), (.34, -.20), (.08, -.20), (.08, -.06)], x, DW - .05, z, paint('#c83a30', .4, .3, .4), 24, 'y')
    for i in range(5):
        g.ring(x, 0, z, .12 + i * .042, .155 + i * .042, DW - .27, DW - .25 + .002 * i, flat(('#d8ccb0', '#c8bca0')[i % 2], .9), 24)
    g.tube([(x + .30, DW - .24, z), (x + .34, DW - .22, z - .6), (x + .30, DW - .3, z - .95), (x + .15, DW - .3, z - 1.05)], .03, flat('#d8ccb0', .9), 7)
    g.box(X(668), X(676), .10, .34, ZL, ZL + .16, paint('#2f6a8a', .4, .3, .3))
    g.lathe([(.05, 0), (.05, .22), (.035, .24), (.04, .30), (0, .30)], X(682), .24, ZL, paint('#b83a30', .3, .2, .2), 12)
    # x 1102..1144: the forklifts' supper: batteries on the rack, charging
    r = random.Random(4)
    I = wk.struct('#4a565e', .3)
    a0, a1 = X(1104), X(1138)
    for a in (a0, a1):
        for q in (DW - .55, DW - .10):
            g.box(a - .025, a + .025, q - .025, q + .025, ZL, ZL + 1.75, I)
    for k, zz in enumerate((.12, .72, 1.32)):
        g.box(a0, a1, DW - .57, DW - .08, ZL + zz - .04, ZL + zz, I)
        for i in range(2):
            b0 = a0 + .06 + i * .57
            c = ('#c89c38', '#3f6f64', '#a8422e', '#c89c38', '#4a5a68', '#3f6f64')[k * 2 + i]
            g.box(b0, b0 + .48, DW - .50, DW - .14, ZL + zz, ZL + zz + .30, paint(c, .5, .5, .6))
            for j, cc in ((.10, '#c83a30'), (.36, '#1c1e22')):
                g.lathe([(.03, 0), (.03, .05), (0, .05)], b0 + j, DW - .32, ZL + zz + .30, flat(cc, .4), 10)
                g.tube([(b0 + j, DW - .32, ZL + zz + .34), (b0 + j + .03, DW - .30, ZL + zz + .46), (a1 - .02, DW - .12, ZL + zz + .50)], .012, flat(cc, .5), 5)
    g.box(X(1108), X(1132), DW - .24, DW - .05, ZL + 1.86, ZL + 2.24, paint('#6a7a80', .4, .3, .5))
    g.tube([(X(1132), DW - .2, ZL + 1.9), (X(1143), DW - .2, ZL + 1.2), (X(1143), .1, ZL + .02), (X(1141), -.05, .5), (X(1140), D(216.5), .03)], .018, rubber(), 6)
    g.build()
    hang(note((('LET THEM EAT', CAPS, 60, 40, INK),), '#e0c050', 260, 76), 1120, SY(ZL + 2.4, DW - .06), .80, .235, DW - .06)
    for i, (c, per) in enumerate((('#58f090', 1.7), ('#ffb030', 2.3))):
        with grab() as o:
            q = G('charge lamp')
            q.ball(X(1115) + i * .34, DW - .25, ZL + 2.08, .035, emit(c, 10, 3.), 8)
            q.build()
            light('POINT', (X(1115) + i * .34, DW - .45, ZL + 2.06), 3, c, .04)
        K.flicker(f'charge{i}', (1104 + i * 16, 1120 + i * 16, 118, 142), o, 'blink', period=per, duty=.6)
    f = Face(806, 910, 60, d=DW, name='icehouse things')                                # only for its helpers
    f.meter(832, ZL + 1.0, .62, .95, paint('#5a6a68', .5, .4, .6))
    f.conduit([(832, 112), (832, 104), (890, 104), (890, 116)])
    f.lamp(890, 118, 'cage', '#ffd8a0', 34)
    g = f.g
    g.lathe([(.20, -.05), (.20, -.09), (.14, -.15), (0, -.17)], X(832), DW, ZL + 2.15, paint('#b8322a', .35, .3, .4), 20, 'y')
    g.build()
    hang(note((('IN CASE OF FIRE', CAPS, 50, 36, '#f0ead8'), ('SAVE THE PAPERWORK', CAPS, 46, 86, '#f0ead8')), '#a8322a', 300, 118), 886, 142, .92, .36, DW - .03, .02)
    hang(note((('HIGH VOLTAGE', CAPS, 60, 40, INK), ('AND BERT', HAND, 40, 90, INK)), '#e0c050', 230, 120), 832, 146, .50, .26, DW - .30)
    # x 1022..1064: Eli, and what the management has stuck on him
    if K.state != 'eli_gone_a':
        hang(notcoming(art2d.poster('missing')), 1038, 143, .52, .73, DW - .03, -.03)
    # x 1244..1366: the board
    g = G('board')
    x, z = X(1306), ZL + 1.38
    g.box(x - 1.32, x + 1.32, DW - .12, DW - .06, z - 1.10, z + 1.10, wood('#6a5440'))
    g.box(x - 1.32, x + 1.32, DW - .22, DW - .06, z - 1.14, z - 1.10, wood('#7a6450'))
    for a, c in ((-.8, '#f0ece0'), (-.6, '#f0c24a'), (.3, '#f0ece0')):
        g.tube([(x + a, DW - .17, z - 1.085), (x + a + .10, DW - .17, z - 1.085)], .014, flat(c), 6)
    g.build()
    hang(tonight(True) if K.state == 'bound_home' else tonight(), 1306, SY(z, DW - .125), 2.52, 2.08, DW - .125)
    light('AREA', (x, DW - .75, z + 1.5), 26, '#f0ffe0', 1.8, (math.radians(-28), 0, 0), .3)


def more(K):
    """cables, pipes and small things that make a wall of three buildings one place"""
    f = Face(118, 1484, 60, d=DW - .05, name='cables')
    f.conduit([(262, 178), (262, 97), (196, 97)], .018), f.conduit([(262, 101), (372, 101), (372, 112)], .014)
    f.conduit([(600, 178), (600, 104), (616, 104)], .018), f.conduit([(1100, 128), (1100, 98), (1182, 98)], .018), f.conduit([(1248, 178), (1248, 101)], .014)
    f.vent(1108, 86, .8, .5)
    for u, y, w, h, k, i in ((478, 128, .7, 1.9, 'rust', 1), (690, 150, .5, 1.6, 'damp', 2), (1084, 128, 1.0, 1.7, 'rust', 3), (820, 74, .6, 1.8, 'soot', 4), (270, 150, .7, 1.4, 'moss', 5)):
        hang(art2d.stain(i, k), u, y, w, h, DW - .052, name='card')
    g = f.g
    # the beam the ice blocks went up on, with a pulley and nobody's bucket
    x = X(761)
    g.box(x - .07, x + .07, DW - 1.0, DW, Z(44, DW), Z(44, DW) + .18, wk.struct('#4a4640', .7))
    g.lathe([(.05, -.03), (.15, -.03), (.12, 0), (.15, .03), (.05, .03)], x, DW - .86, Z(44, DW) - .18, iron(), 18, 'y')
    # five pairs of rubber boots in front of the nursery, still in order of size
    for i, c in enumerate(('#c83a30', '#d8a83a', '#3a8a6a', '#3a6aa8', '#d87aa0')):
        k = .7 + .07 * i
        for q in (0., .10):
            bx = X(1022) + i * .25 + q
            g.box(bx - .035 * k, bx + .035 * k, .52, .62, ZL + .001, ZL + .24 * k, paint(c, .25, .1, .2))
            g.box(bx - .035 * k, bx + .035 * k, .44, .52, ZL + .001, ZL + .08 * k, paint(c, .25, .1, .2))
    pottery(g, X(442), DW - .22, ZL + .88, .10, 'flowers')                            # Bert's geranium on the office counter
    g.build()
    light('AREA', (X(1036), -.5, ZL + 1.1), 9, '#ffe4c4', .5, (math.radians(50), 0, 0), .3)
    g = G('roof wires noink')
    for a, b, sag in (((X(540), DW + 1.5, Z(30, DW + 1.5)), (X(838), DW + 1.1, Z(16, DW + 1.1)), .5), ((X(996), DW + 1.2, Z(14, DW + 1.2)), (X(1494), 1.2, Z(22, 1.2)), .9), ((X(78), 6.4, Z(10, 6.4)), (X(384), DW + 1.7, Z(24, DW + 1.7)), .7)):
        g.wire(a, b, sag, .012, rubber(), 24)
    g.build()
    hang(note((('STAFF ONLY', CAPS, 60, 38, RED), ('ASK FOR BERT', CAPS, 38, 84, INK)), '#e8e4d4', 230, 112), 1084, 151, .72, .35, DW - .06, .02)


def foot(K):
    """the strip under the dock: calm, dark, a few things that were set down for a moment in spring"""
    g = G('foot of the dock')
    st.crates(g, 392, 217.6, 2, ('#3a6a78', '#8a4a3a'))
    wk.load(g, 846, 217, 'cartons', 1.1, .8, deep=.42)
    wk.load(g, 676, 217, 'tyres', .9, .6, deep=.42, pallet=False)
    st.bags(g, 1262, 217.6, 3)
    g.build()
    hang(note((('NO SMOKING', CAPS, 60, 40, RED),), '#e8e4d4', 260, 78), 430, 200, .92, .28, -.01, .02)
    hang(note((('2.5 MPH', CAPS, 60, 40, INK),), '#c8a848', 230, 78), 1340, 200, .80, .27, -.01)
    for u, n in ((276, 8), (606, 10), (900, 7), (1254, 9), (1356, 7)):
        st.weeds(K, u, n, 10, h=.16)
    g = G('ash can')                                                                  # under NO SMOKING, full
    g.lathe([(.13, 0), (.14, .42), (.12, .42), (.12, .36), (0, .36)], X(450), D(216.8), 0, paint('#8a7a4a', .5, .5, .7), 18)
    r = random.Random(2)
    for i in range(9):
        a = r.uniform(0, 6.3)
        g.tube([(X(450) + .05 * math.cos(a), D(216.8) + .05 * math.sin(a), .37), (X(450) + .11 * math.cos(a), D(216.8) + .09 * math.sin(a), .47)], .014, flat('#f0e8d8'), 5)
    g.build()


# ================================================================================================= x 1484..1600: to the storage floor
def film(k=.38, c='#ffd890', e=1.0):
    """yellowed plastic you can guess things through"""
    s = Sh(f'film {k} {c} {e}')
    em, tr, m = s.n('ShaderNodeEmission', {'Color': lin(c), 'Strength': e}), s.n('ShaderNodeBsdfTransparent'), s.n('ShaderNodeMixShader')
    m.inputs[0].default_value = k
    for i, q in ((1, tr), (2, em)):
        s.t.links.new(q.outputs[0], m.inputs[i])
    s.t.links.new(m.outputs[0], s.out.inputs[0])
    s.m.cycles.emission_sampling = 'NONE'
    return s.m


def storage(K):
    f = Face(1484, 1720, 34, concrete('#7d8984', .9, 2.4, .35), trim=stone('#8f9892'), name='tower')
    a, b = 1524, 1592
    x0, x1, z0, z1 = f.hole(a, b, SY(2.72))
    g = f.g
    for s0, s1 in ((x0 - .16, x0), (x1, x1 + .16)):
        g.box(s0, s1, -.07, .18, 0, z1 + .16, wk.hazard('#c89c38', '#262a2c', .42, .5, .7))
    g.box(x0 - .16, x1 + .16, -.09, .18, z1, z1 + .20, wk.struct('#46545a', .4))
    f.band(118, .14, .08)
    f.win(1572, 66, 24, 20, 'steel', lit=True, fill='tv', color='#9fd0e0', power=30, head='soldier')
    hang(note((('C', SLAB, 200, 100, '#c8d2bc'),), '#7d898400', 200, 200), 1514, 82, 1.9, 1.9, -.006, fade=.55, name='card')
    f.coping()
    f.roof(2.2)
    wk.flue(K, g, 1520, 34, 1.4, 1.3, smoke=0)
    roofvent(g, 1574, 34, 1.4, 'hood')
    wk.tannoy(g, 1504, 128, -.02, 1, 30, 12)
    f.done()
    # behind the curtain: racks to the ceiling, warm light, somebody who counts
    g = G('storage view noink')
    g.box(x0 - .3, x1 + .5, .2, 3.2, -.05, .0, concrete('#a09478', .4, 0))
    g.box(x0 - .3, x1 + .5, 3.2, 3.25, 0, z1 + .4, roomwall('#4a3626', '#c88038', .22, 0., 3.4))
    for s0 in (x0 - .35, x1 + .5):
        g.box(s0, s0 + .05, .2, 3.2, 0, z1 + .4, flat('#8a7a58'))
    r = random.Random(12)
    for z in (.1, 1.25):
        g.box(x0 - .2, x1 + .4, 2.2, 2.9, z - .04, z, wk.struct('#b8602c', .3))
        x = x0 - .15
        while x < x1 + .2:
            w, h_ = r.uniform(.5, .8), r.uniform(.5, .95)
            g.box(x, x + w, 2.25, 2.8, z, z + h_, paint(r.choice(('#8a6844', '#6a5038', '#3f6464', '#8a4030')), .8, .3, .3))
            x += w + r.uniform(.08, .3)
    xl = (x0 + x1) / 2 + .2                                                           # a tin lamp, and a trolley that was too tired to go on
    g.tube([(xl, 1.2, z1 + .4), (xl, 1.2, z1 - .34)], .012, iron(), 4)
    g.lathe([(.26, -.02), (.20, .08), (.06, .16), (0, .17)], xl, 1.2, z1 - .50, paint('#3a5a4c', .4, .3, .4), 18)
    g.ball(xl, 1.2, z1 - .52, .075, emit('#fff0c0', 16, 4.), 10)
    light('POINT', (xl, 1.15, z1 - .66), 60, '#ffd890', .08)
    g.box(x0 + .25, x0 + 1.15, .9, 1.5, .16, .20, wk.struct('#a8422e', .3))
    for a in (.32, 1.08):
        g.lathe([(0, -.03), (.08, -.03), (.08, .03), (0, .03)], x0 + a, .92, .08, rubber(), 12, 'y')
        g.tube([(x0 + a, 1.5, .2), (x0 + a, 1.5, 1.05)], .02, steel(), 6)
    g.box(x0 + .34, x0 + .80, .95, 1.4, .20, .62, wood('#a87c4c')), g.box(x0 + .50, x0 + 1.0, .98, 1.4, .62, .95, wood('#8a6440'))
    for x in (x0 + .55, x1 - .45):
        g.box(x - .04, x + .04, 2.16, 2.22, 0, z1 + .3, wk.struct('#3f6a78', .3))
    g.build()
    light('AREA', ((x0 + x1) / 2, 2.0, z1 + .3), 70, '#ffc870', 2., (0, 0, 0))
    light('AREA', ((x0 + x1) / 2, -.15, z1 - .5), 46, '#ffcf80', 2., (math.radians(-35), 0, 0), .4)
    n, w = 9, (x1 - x0) / 9
    for i in range(n):
        xa = x0 + i * w
        cut = (0., .06, 0., .50, .02, 0., .10, 0., .04)[i]
        with grab() as o:
            q = G('strip noink')
            q.quad(xa - .012, xa + w + .012, .06 + cut, z1, .02 + .02 * (i % 2), film(.13 + .07 * (i % 2), '#ffc870'))
            for s in (xa - .010, xa + w - .004):
                q.quad(s, s + .010, .06 + cut, z1, .015 + .02 * (i % 2), film(.42, '#ffe4a0', 1.2))
            q.build()
        if i in (2, 4, 7):
            K.sprite(f'strip{i}', 'sway', U(xa + w / 2), SY(z1), o, amp=(1.6, 2.4, 1.3)[(2, 4, 7).index(i)], speed=.5 + .11 * i)
    hang(note((('STORAGE', SLAB, 96, 56, '#f2ecd8'),), '#3a5048', 480, 112), 1558, 129, 2.05, .48, -.10, name='card sharp')
    hang(note((('COUNT', CAPS, 60, 36, INK), ('TWICE', CAPS, 60, 84, INK), ('SAY NOTHING', CAPS, 40, 128, RED)), '#e8dcb0', 170, 156), 1504, 158, .56, .51, -.02, -.04)
    K.glow(1558, 178, 60, '#ffcf80', .20)


# ================================================================================================= x 0..118: the gate
def yard(K):
    """what lies behind the gate: wet ground, boxes, a mast"""
    g = G('yard boxes')
    wk.container(g, 16, 8.2, 0., 'RIVERLINE', 'end', rust=.6)
    wk.container(g, 12, 8.3, 2.595, 'MARIGOLD', 'end', rust=.6)
    wk.container(g, 88, 8.0, 0., 'BRINE BROS.', 'end', rust=.7)
    g.build()
    wk.mast(K, 'yard', 72, 214, -4, 4, 6.6, power=36, aim_=(-10, 214), dead=1)


def pier(K):
    g, x, c = G('gate pier'), X(111), concrete('#8a948e', .9, 1.4, .3)
    g.box(x - .24, x + .24, -.10, .62, 0, Z(96), c)
    g.box(x - .30, x + .30, -.16, .68, Z(96), Z(96) + .12, c)
    g.box(x - .245, x + .245, -.108, -.10, .10, .95, wk.hazard('#c89c38', '#262a2c', .42, .6, .7))
    for z in (.5, 2.0, 3.3):
        g.box(x - .30, x - .22, -.02, .12, z, z + .16, iron())
    wk.flood(g, 111, 92, -.10, .4, 60, '#e8ffe0', .42)
    g.build()
    hang(note((('GATE', CAPS, 70, 40, '#f0ead8'), ('3', SLAB, 110, 124, '#f0ead8')), '#3a5048', 120, 190), 111, 143, .36, .57, -.115)


def leaf(g, x0, w, d, h=3.7, sd=1):
    """one leaf of the gate, 0 = at the hinge: sheet below, bars above"""
    P, F = wk.plate('#5f7168', .9, .9, .14, .4, .8), wk.struct('#4a5c56', .5)
    a, b = x0, x0 + w
    g.box(a, b, d, d + .04, .14, 2.05, P)
    for z in (.10, 2.02, h - .08):
        g.box(a, b, d - .035, d + .075, z, z + .09, F)
    for x in (a, b - .09):
        g.box(x, x + .09, d - .036, d + .076, .10, h, F)
    k = a + .2
    while k < b - .1:
        g.tube([(k, d + .02, 2.1), (k, d + .02, h + .12)], .016, F, 6)
        g.lathe([(.03, 0), (0, .10)], k, d + .02, h + .10, F, 6)
        k += .165
    p, q = ((a + .1, .2), (b - .1, 1.95)) if sd > 0 else ((b - .1, .2), (a + .1, 1.95))
    g.tube([(p[0], d - .02, p[1]), (q[0], d - .02, q[1])], .03, F, 6)


SIGN = (('DELIVERIES', SLAB, 74, 46, '#20262a'), ('ONLY', SLAB, 74, 116, '#a8322a'))


def gate_whole(K):
    g, xm = G('gate'), X(49)
    leaf(g, X(-3), xm - .02 - X(-3), .06, 3.7, 1)
    leaf(g, xm + .02, X(102) - xm - .02, .06, 3.7, -1)
    wk.links(g, [(xm - .20, -.02, 1.42), (xm, -.06, 1.24), (xm + .22, -.02, 1.44)], .05)
    wk.links(g, [(xm - .20, -.02, 1.16), (xm - .02, -.07, 1.28), (xm + .22, -.02, 1.14)], .05)
    g.box(xm - .09, xm + .09, -.14, -.07, .98, 1.18, brass())
    g.tube([(xm - .05, -.10, 1.17), (xm - .05, -.10, 1.29), (xm + .05, -.10, 1.29), (xm + .05, -.10, 1.17)], .016, chrome(), 6)
    g.build()
    hang(note(SIGN, '#d8b048', 420, 160, '#20262a'), 24, 163, 1.55, .59, .015, .01)
    hang(note((('NO VISITORS', CAPS, 52, 34, INK), ('NO EXCEPTIONS', CAPS, 46, 80, INK), ('NO SINGING', HAND, 38, 124, RED)), '#e8e4d4', 230, 150), 78, 165, .86, .56, .015, -.03)


def gate_smashed(K):
    r = random.Random(17)
    # the right leaf hangs from its lower hinge and has learnt a new shape
    F, P = wk.struct('#4a5c56', .5), wk.plate('#5f7168', .9, .9, .14, .4, .8)
    with grab() as o:
        g = G('leaf bent')
        w = 1.55
        dent = lambda u, v: -.30 * math.exp(-((u - .30) ** 2 + (v - .32) ** 2) / .07) + .05 * math.sin(u * 9 + v * 5)
        g.sheet(lambda u, v: (u * w, dent(u, v), .10 + 1.95 * v), 18, 18, P, smooth=False)
        rail = lambda v, z: g.tube([(i / 12 * w, dent(i / 12, v) - .02, z) for i in range(13)], .05, F, 6)
        rail(0., .10), rail(1., 2.06), rail(1.3, 3.55)
        for u in (0., 1.):
            g.tube([(u * w, dent(u, i / 10 * 1.3) - .02, .10 + 3.45 * i / 10) for i in range(11)], .05, F, 6)
        for i in range(1, 10):
            u, b = i / 10, r.uniform(-.10, .10)
            g.tube([(u * w, dent(u, 1.) - .02, 2.06), (u * w + b, dent(u, 1.1) - .08 * abs(b) * 10, 2.8), (u * w + b * .3, dent(u, 1.3) - .02, 3.55)], .016, F, 5)
        g.build()
    M = Matrix.Translation((X(119), -.30, .12)) @ Matrix.Rotation(math.radians(7), 4, 'Y') @ Matrix.Rotation(math.radians(-4), 4, 'X')
    for q in o:
        q.matrix_world = M @ q.matrix_world
    hang(note((('NO VISITORS', CAPS, 52, 34, INK), ('NO EXCEPTIONS', CAPS, 46, 80, INK), ('NO SINGING', HAND, 38, 124, RED)), '#e8e4d4', 230, 150), 143, 178, .80, .52, -.52, -.12)
    # the left one lies under the wheels
    g = G('leaf flat')
    g.poly([(X(0), D(219), .05), (X(92), D(218.6), .03), (X(88), D(218) + 1.5, .22), (X(4), D(218) + 1.6, .16)], wk.plate('#3f5a50', .6, .5, .14, .6, .5))
    for i in range(1, 8):                                                              # its ribs, pressed flat
        x = X(6 + i * 10.5)
        g.tube([(x + .1, D(218.6), .07), (x, D(218) + 1.5, .235)], .022, wk.struct('#7f9a8c', .4), 5)
    for a, b in (((X(0), D(219), .07), (X(92), D(218.6), .05)), ((X(92), D(218.6), .05), (X(88), D(218) + 1.5, .24))):
        g.tube([a, b], .045, F, 6)
    wk.links(g, [(X(88), D(217), .04), (X(94), D(218), .04), (X(101), D(216.5), .04)], .05)
    for i in range(16):                                                                # rivets, glass, a bar or two
        x, y = X(r.uniform(4, 150)), D(r.uniform(216.5, 219))
        g.tube([(x, y, .015), (x + r.uniform(-.12, .12), y + r.uniform(-.05, .05), .02)], .012, steel(), 5)
    g.build()
    # Mara's truck, nose first, with the gate's opinion on its bonnet
    with own(K, 71), grab() as o:
        vh.tow_truck(K, 0, d=0., wall=None, lit=True, one=True, beacon=None, hook=None, steam=False, power=0)
    ang = math.radians(-60)
    nose = (X(62), -.34)                                                       # where the middle of the bumper ends up
    c, s = math.cos(ang), math.sin(ang)
    M = Matrix.Translation((nose[0] - (2.86 * c - 1.0 * s), nose[1] - (2.86 * s + 1.0 * c), .05)) @ Matrix.Rotation(ang, 4, 'Z')
    for q in o:
        q.matrix_world = M @ q.matrix_world
    at = lambda a, b, z: M @ Matrix.Translation((a, b, z)) @ Matrix.Identity(4)
    P3 = lambda a, b, z: tuple(at(a, b, z).to_translation())
    with grab() as q:
        card(note(SIGN, '#d8b048', 420, 160, '#20262a'), 0, 0, 1.30, .50, y=0., name='card sharp')
    for k in q:
        k.matrix_world = at(2.70, .98, 1.02) @ Matrix.Rotation(math.radians(90), 4, 'Z') @ Matrix.Rotation(math.radians(9), 4, 'Y') @ k.matrix_world
    # one eye
    h = P3(2.52, 1.70, 1.06)
    light('SPOT', h, 420, '#ffe6b0', .10, aim_rot(h, (X(170), D(300), 0.)), spot=58)
    light('POINT', (h[0] + .12, h[1] - .25, h[2]), 9, '#ffe6b0', .08)
    K.glow(U(h[0]), SY(h[2], h[1]), 40, '#ffe6b0', .24)
    hx, hy = U(h[0]), SY(h[2], h[1])
    # amber lamp on the cab
    b = P3(.45, 1.0, 2.20)
    with grab() as q:
        g = G('beacon amber')
        g.lathe([(.10, 0), (.10, .05), (.085, .06), (.085, .17), (.05, .22), (0, .23)], b[0], b[1], b[2], emit('#ffa428', 10, 3.0), 14)
        g.build()
        light('POINT', (b[0], b[1] - .25, b[2] + .3), 60, '#ffa428', .1)
    bx, by = U(b[0]), SY(b[2], b[1])
    K.flicker('towlamp', (max(0, bx - 46), bx + 56, by - 40, by + 60), q, 'blink', period=1.3, duty=.55)
    s_ = P3(2.5, .9, 1.4)
    K.add_ambient('steam', U(s_[0]), SY(s_[2], s_[1]), w=16, h=8, rate=1.6)
    K.add_ambient('sparks', 122, 120, rate=.25)


def aim_rot(a, b):
    """turns a lamp at a towards b"""
    from mathutils import Vector
    return (Vector(b) - Vector(a)).to_track_quat('-Z', 'Y').to_euler()


# ================================================================================================= the ground
def ground(K):
    st.floor(K, wk.castfloor('#65716e', 4.2, 9.5, .45, .30, .35, .4), back=11.)
    wk.lane(K, 118, 1484, 233, 2.0, '#b08f3c', .72)
    wk.lane(K, 0, K.W, 337, 2.0, '#b08f3c', .75)
    for n, (a, b) in DOCKS.items():
        m = (a + b) / 2
        st.words(K, str(n), m, 254, 15, 13, '#a89a68', z=.002)
    m = flat('#4e5856', .55)                                                          # every lorry has turned the same way for thirty years
    for k, (n, tx) in enumerate(((1, 330), (3, 700), (5, 1120), (7, 1300))):
        g = G(f'tyre{k} noink flat')
        a, b = DOCKS[n]
        for off in (-.85, .75):
            p = []
            for i in range(27):
                t = i / 26
                y = 219 + 125 * t
                p.append((X((a + b) / 2 + (tx - (a + b) / 2) * t ** 2.2) + off, D(y), .003 + .0006 * k))
            for i, (u, v) in enumerate(zip(p, p[1:])):
                if (i * 7 + k) % 9 != 4:
                    g.poly([(u[0] - .09, u[1], u[2]), (v[0] - .09, v[1], v[2]), (v[0] + .09, v[1], v[2]), (u[0] + .09, u[1], u[2])][::-1], m)
        g.build()
    K.puddle(0, 230, K.W, 110, .08)
    for u, y, w, h in ((846, 312, 66, 9), (1238, 284, 54, 7), (1500, 322, 48, 7), (180, 330, 50, 7)):
        st.puddle(K, u, y, w, h, z=0., tint='#4c6c68', alpha=.18)
    for u, y, w, i in ((330, 300, 22, 0), (706, 262, 18, 1), (1080, 330, 24, 2), (1440, 268, 18, 3)):
        st.splat(K, u, y, w, 5, '#3c4644', i, z=.001, rough=.4)
    st.crack(K, [(560, 300), (586, 306), (610, 304), (650, 316)], z=0.)
    st.crack(K, [(980, 268), (1004, 276), (1040, 274)], z=0.)
    st.drain(K, 904, 246, 1.0)
    st.litter(K, 120, 1480, 18, ('wall',), low=False)
    g = G('dropped noink')                                                            # splinters of a pallet, and one glove
    r = random.Random(9)
    for i in range(7):
        x, y, a = X(560 + r.uniform(0, 110)), D(r.uniform(248, 266)), r.uniform(-.5, .5)
        g.rbox(x, y, .002, r.uniform(.2, .6), .07, .02, a, wood('#7a6a50'))
    g.build()


def spill(K):
    """what the open doors throw on the yard: each its own colour, soft, and gone before the middle of the ground"""
    for n, c, p in ((1, '#ffc27a', 230), (3, '#ff9a72', 230), (4, '#ffb050', 90), (5, '#ffd890', 210), (7, '#c8f0c0', 210)):
        x = X(sum(DOCKS[n]) / 2)
        a = (x, -.12, ZL + 1.9)
        light('SPOT', a, p, c, .5, aim_rot(a, (x + .3, D(262), 0.)), spot=74)


# ================================================================================================= in front of the fight
def front(K):
    for nm, u, kind in (('pallets_a', 304, 'wrapped'), ('pallets_b', 924, 'cartons')):
        with grab() as o:
            g, d = G('fg ' + nm), D(392)
            wk.goods(g, X(u) - 1.15, X(u) + .15, d, d + .8, 0., .95, kind)
            wk.goods(g, X(u) + .30, X(u) + 1.35, d + .1, d + .9, 0., .60, 'sacks')
            g.build()
        K.front(nm, [(u, 388)], o, parallax=1.25)
    for nm, u in (('hook_a', 560), ('hook_b', 1322)):                                  # crane hooks that hang into the picture from above
        with grab() as o:
            g, d = G('fg ' + nm), D(330)
            x, z = X(u), Z(34, d)
            for q in (-.16, .16):
                g.tube([(x + q, d, z + .4), (x + q, d, Z(-60, d))], .03, metal('#3a4044', .4, .3, .4), 6)
            g.slab([(x - .24, z), (x + .24, z), (x + .32, z + .16), (x + .32, z + .40), (x + .2, z + .52), (x - .2, z + .52), (x - .32, z + .40), (x - .32, z + .16)], d - .12, d + .12, paint('#a8842e', .5, .5, .6))
            g.tube([(x, d, z + .02), (x, d, z - .18), (x + .16, d, z - .30), (x + .15, d, z - .52), (x - .02, d, z - .60), (x - .18, d, z - .50), (x - .20, d, z - .40)], [.05, .05, .07, .075, .07, .05, .02], iron(), 8)
            g.build()
        K.front(nm, [(u, 0)], o, parallax=1.18)
    with grab() as o:                                                                  # a reel of cable
        g, d, x = G('fg reel'), D(394), X(1170)
        w, b = wood('#8a6a40', .5, .7, .6, along='z'), iron()
        for y in (d, d + .62):                                                         # two rounds of boards, each made of seven planks
            for i in range(7):
                a = -.62 + 1.24 * i / 7 + .012
                e = a + 1.24 / 7 - .024
                h = lambda q: math.sqrt(max(.64 ** 2 - q * q, .01))
                g.slab([(x + a, .64 - h(a)), (x + e, .64 - h(e)), (x + e, .64 + h(e)), (x + a, .64 + h(a))], y, y + .06, w)
        g.lathe([(.44, .06), (.44, .62)], x, d, .64, flat('#22303a', .5), 26, 'y')      # what is still on it
        g.ring(x, 0, .64, .10, .15, d - .022, d + .01, b, 20), g.lathe([(0, -.012), (.09, -.012)], x, d, .64, flat('#0a1012'), 18, 'y')
        for i in range(6):
            t = math.pi / 6 + i * math.pi / 3
            g.lathe([(0, -.03), (.026, -.026), (.030, 0)], x + .30 * math.cos(t), d, .64 + .30 * math.sin(t), steel(), 10, 'y')
        g.tube([(x + .30, d + .3, 1.02), (x + .62, d + .25, .80), (x + .86, d + .1, .22), (x + 1.10, d, .06), (x + 1.42, d + .05, .05)], .035, flat('#22303a', .4), 8)
        g.build()
        geo.light('AREA', (x - 1.0, d - 2.0, 2.4), 38, '#cdf4ff', 1.1, (math.radians(50), 0, math.radians(-24)), 1.1)
    K.front('reel', [(1170, 392)], o, parallax=1.25)
    with grab() as o:                                                                  # two posts and their chain
        g, d = G('fg posts'), D(392)
        for u in (1476, 1524):
            g.lathe([(.15, 0), (.15, .92), (.11, 1.0), (0, 1.02)], X(u), d, 0, wk.hazard('#b08a30', '#22262a', .5, .5, .6), 18)
        wk.links(g, [(X(1476) + .15, d, .80), (X(1500), d, .52), (X(1524) - .15, d, .80)], .07)
        g.build()
    K.front('posts', [(1500, 392)], o, parallax=1.25)
    with grab() as o:                                                                  # drums under a tarpaulin corner
        g, d = G('fg drums'), D(392)
        for u, k, cc in ((688, 0., '#5a4034'), (711, .3, '#3a5a5c')):
            g.lathe([(.29, 0), (.31, .02), (.29, .04), (.29, .29), (.31, .31), (.29, .33), (.29, .58), (.31, .60), (.29, .62), (.29, .88), (.26, .89), (0, .88)], X(u), d + k, 0, paint(cc, .4, .5, .7, under=wk.RUSTY), 22)
        g.build()
        geo.light('AREA', (X(698) - 1.0, d - 2.0, 2.4), 60, '#ffe2c0', 1.1, (math.radians(50), 0, math.radians(-24)), 1.1)
    K.front('drums', [(698, 392)], o, parallax=1.25)


def build(K):
    st_ = K.state
    with own(K, 1):
        ground(K)
    with own(K, 2):
        yard(K)
        pier(K)
    with own(K, 3):
        gate_smashed(K) if st_ in ('gate_smashed', 'barber_home') else gate_whole(K)
    with own(K, 4):
        platform(K)
    with own(K, 5):
        shells(K)
    spill(K)
    for i, fn in enumerate((barber, stuck, shoes, piano, nursery, tags, boat, between, more, foot, storage, front)):
        with own(K, 20 + i):
            fn(K)
    signal(K, 1, on='green')
    signal(K, 2, on='red')
    signal(K, 3, on='red')
    signal(K, 4, on='red')
    signal(K, 5, on='green')
    signal(K, 6, on='red')
    signal(K, 7, on='green')
    K.add_ambient('drip', 748, 60, rate=.3)
    K.add_life('birds', y=[6, 40], rate=.03)
