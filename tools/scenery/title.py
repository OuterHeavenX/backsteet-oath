"""The title picture: Kettle Street through a real lens. The camera stands in the road, low, and looks west.
    python title.py [shut|sea] [--d 1] [--spp 4] [--sky] [--box x0 x1 y0 y1 ..]      a look
    python title.py [shut|sea] --final [street,hero,sky,wheel,neon]                  the pictures for the game (all, or only some)
shut = before the last act: the tarred fence closes the street, the sun burns behind it, the dead wheel looks over the top.
sea  = once the story has been played: the fence is gone, the pier is lit and turning, and he is not alone.
The street is the one from rooms/oq_kettle.py; here it only gets houses on the other side, a west end and its own light.
Everything is laid out in units of the title screen: 900 wide, 480 high, bottom edge = bottom of the screen, middle = middle."""
import argparse
import json
import math
import os
import random
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(HERE)

import make                                                      # noqa: E402
from scn import core, geo, out, post, rig                        # noqa: E402
from scn.all import *                                            # noqa: E402
from mathutils import Matrix                                     # noqa: E402

W, H = 900, 480
HORIZON = 150                       # units above the lower edge
VP = 545                            # where the street runs to, from the left
FOCAL = 600.                        # units: a thing one metre wide and FOCAL metres away is one unit wide
CAM = (61.5, -8.2, 1.02)            # 1.15 m above the road
SUNDISC = (520, 268)                # where the sun stands in the picture
SUN = {'shut': (1.9, .079, -.25), 'sea': (1.9, .079, -.19)}
WHEEL = (575, 283, 42)              # hub and radius
OUT = os.path.join(core.GAME, 'assets', 'title')
FAR = -17.6                         # line of the house fronts on the south side
SPOT = {'shut': (CAM[0] - 6., -9.15), 'sea': (CAM[0] - 6., -9.42)}
FRAMES = 8


def at(x, y, z):
    """canvas point (from the upper left corner) of a point in the street"""
    d = CAM[0] - x
    return VP + (y - CAM[1]) / d * FOCAL, H - HORIZON - (z - CAM[2]) / d * FOCAL


def lens(box, den, spp):
    """frames a rectangle of the canvas (x0, x1, y0, y1)"""
    x0, x1, y0, y1 = box
    sc = core.camera(x0, x1, y0, y1, den, spp)
    c, w, h = sc.camera, x1 - x0, y1 - y0
    m = max(w, h)
    c.data.type, c.data.sensor_width, c.data.sensor_fit = 'PERSP', 36, 'AUTO'
    c.data.lens = 36 * FOCAL / m
    c.data.shift_x = ((x0 + x1) / 2 - VP) / m
    c.data.shift_y = -((y0 + y1) / 2 - (H - HORIZON)) / m
    c.data.clip_start, c.data.clip_end = .05, 1500
    c.location = CAM
    c.rotation_euler = (math.radians(90), 0, math.radians(90))
    return sc


# ---------------------------------------------------------------------------------------------- light
def light_shut(K):
    rig.sky('#3f4fae', '#c06a86', '#3a3058', .95)
    geo.sun(SUN['shut'], 62., '#ff9440', .7)
    light('AREA', (X(-160), -8.5, 5.), 2300, '#ff9a4a', 6., (0, math.radians(-90), 0), 5.)


def light_sea(K):
    rig.sky('#4658b8', '#d88a98', '#443a68', 1.1)
    geo.sun(SUN['sea'], 74., '#ff9c48', .7)
    light('AREA', (X(-160), -8.5, 3.), 3200, '#ffa850', 6., (0, math.radians(-90), 0), 5.)


LOOK = dict(exposure=1.0, sat=1.10, contrast=1.15, lift='#0e0a1e', shadow_tint='#34388a', light_tint='#ffbe70', tint=.13, bloom=.34, bloom_at=1.5,
            haze=.55, haze_from=16., haze_to=75., haze_color='#e88a5c', ink='#170f22', ink_a=.72, paint=.62)


# ---------------------------------------------------------------------------------------------- what the room does not have
def turned(objs, ang, x, y):
    """swings finished objects around the upright axis through 0, 0 and moves them to x, y"""
    m = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(ang, 4, 'Z')
    for o in objs:
        o.matrix_world = m @ o.matrix_world
    return objs


def facing(fn, x, y):
    """something built with its front to the south, standing at 0, 0, is turned to look at the camera"""
    with grab() as o:
        fn()
    return turned(o, math.pi / 2, x, y)


def south(K):
    """the houses on the other side: in their own shade, a few people at home, iron stairs, trees, signs"""
    import rooms.oq_kettle as kr
    from kit import arch as ar
    from kit import props as kp
    from kit import street as st
    from kit import vehicles as ve
    r = random.Random(15)
    walls = [('#6a4436', '#54302c'), ('#7a5a48', '#5e443a'), ('#58424a', '#46343c'), ('#74483a', '#5c3630'), ('#5e4c48', '#4a3a3a')]
    trims = ['#b09a80', '#a88e74', '#c0ac90', '#9a8a7c']
    local = lambda d: 214 + d * 8.652                                  # metres in front of these houses -> room line
    with grab() as objs:
        u, k = -10., 0
        while u < 1560:                                                # u runs from the camera to the sea, 28 to a metre
            w = r.uniform(92, 128)
            n = 3 if w < 108 else 4
            c = [u + w * (i + .5) / n for i in range(n)]
            door = c[r.randrange(n)]
            top = (-8, 26, -22, 8, -40, 14, -14, 30, 4)[k % 9]
            f = kr.brownstone(u, u + w, top, brick(*walls[k % 5], grime=1.), door, [x for x in c if x != door], c, trim=trims[k % 4], number=str(58 - 2 * k),
                              lit=[i for i in range(n) if r.random() < .38], ground_lit=[i for i in range(n - 1) if r.random() < .5],
                              cloths=r.choice((('#a8483c', '#8a7a4a'), ('#5a6a8a', '#a87a4a'))), door_c=r.choice(('#3a4a5a', '#5a2a2a', '#2e4a3a')),
                              brackets=0 if u > 620 else 4, arch=k % 3 == 1)
            if k in (1, 4, 7):
                f.escape(c[-2] - 11, c[-1] + 11, (92,), clutter=.9)
            if k in (0, 2, 3, 5):
                f.ac(c[0], 90)
            if k in (0, 3, 6):
                f.planter(c[1], 90)
            if k % 2:
                f.lamp(door + 17, 132, 'globe')
            f.pipe(u + 2.5, top + 8)
            f.done()
            g = G('south roof')
            kr.chimney(g, u + w * .24, top, 1.1, .8, 1.1, 3)
            kr.chimney(g, u + w * .80, top, 1.4, .6, 1.4, 2)
            kr.aerial(g, u + w * .5, top, 1.0, r.uniform(1.4, 2.2), style=('yagi', 'v')[k % 2])
            kr.aerial(g, u + w * .62, top, .9, 1.5, bend=.6)
            if k in (3, 8):
                ar.tank(g, u + w * .5, top, 2.2, .95, 1.9, 1.4)
            g.build()
            u += w + (r.uniform(18, 26) if k in (3, 8) else .5)
            k += 1
        for a in (300, 640, 960, 1290):
            kp.build('lamp_post', X(a), -1.60, {})
            light('POINT', (X(a), -1.60, 2.4), 90, '#ffcf80', .10)
        for a, h, q in ((372, 5.8, 1.6), (800, 5.0, 1.5), (1120, 5.4, 1.6)):      # the first one leaves the sign ROOMS free
            st.tree(K, a, local(1.25), h, q, ('#4a5a3a', '#8a7a34'), name=f'tree noink {a}')
        for a, kind, c, fc in ((385, 'classic', '#7a3236', 1), (560, 'wagon', '#4a5a72', -1), (745, 'sedan', '#8a7440', 1), (1010, 'hatch', '#3c5a50', -1), (1190, 'sedan', '#6a4a5a', 1)):
            ve.car(K, a, local(4.45), kind, c, fc, z=st.ROAD, wood_=kind == 'wagon', rack='suitcases' if kind == 'wagon' else None)
        g = G('south things')
        st.bags(g, 236, local(1.6), 4)
        st.boxes(g, 262, local(1.5), 3)
        st.cat(g, 389, -3.5, 1.28)
        g.build()
    turned(objs, math.pi, CAM[0] + 1.5, FAR)
    return objs


def signs(K):
    """signs that stick out over the pavement: from here they are the street's own alphabet"""
    from kit import props as kp                                      # noqa: F401
    I = iron()

    def arm(x, z, w):
        g = G('sign arm')
        g.tube([(x, 0, z), (x + w, 0, z)], .022, I, 6)
        g.tube([(x, 0, z + .45), (x + w * .9, 0, z + .02)], .012, I, 5)
        g.build()

    def rooms():
        arm(-.75, 7.05, .9)
        g = G('sign rooms')
        g.box(-.36, .36, -.10, .10, 4.1, 6.95, paint('#3a2430', .4, .5, .4))
        g.build()
        for i, ch in enumerate('ROOMS'):
            geo.text(ch, 0, 6.62 - i * .53, .44, emit('#ff5a4a', 9, 4.), font='BebasNeue-Regular.ttf', y=-.12, ext=.012, bev=.004, name='text')
        light('POINT', (0, -.7, 5.5), 60, '#ff5a4a', .3)

    def eat():
        g = G('sign eat')
        g.box(-1.0, 1.0, -.10, .10, 5.5, 6.9, paint('#b8302c', .35, .3, .4))
        g.slab([(-1.0, 5.5), (-.2, 4.7), (.2, 5.5)], -.10, .10, paint('#b8302c', .35, .3, .4))
        for a in range(17):
            t = a / 16
            for x, z in ((-1.0 + 2 * t, 5.56), (-1.0 + 2 * t, 6.84)):
                g.ball(x, -.13, z, .055, emit('#ffe2a0', 10, 4.), 8)
        for a in range(1, 9):
            for x in (-.95, .95):
                g.ball(x, -.13, 5.5 + a * .155, .055, emit('#ffe2a0', 10, 4.), 8)
        for x in (-.7, .7):
            g.tube([(x, 0, 3.6), (x, 0, 5.5)], .05, I, 8)
        g.build()
        geo.text('EAT', 0, 6.2, .86, emit('#5ae8f0', 9, 4.), font='Bungee-Regular.ttf', y=-.13, ext=.02, bev=0, name='text')

    def vinyl():
        arm(-1.0, 5.55, 1.1)
        g = G('sign vinyl')
        g.lathe([(0, -.05), (.62, -.05), (.66, 0), (.62, .05), (0, .05)], -.45, 0, 4.78, paint('#1c1822', .25, .1, .3), 40, 'y')
        for q in (.30, .39, .48, .57):
            g.lathe([(q, -.053), (q + .012, -.058), (q + .024, -.053)], -.45, 0, 4.78, flat('#5a5264', .3), 40, 'y')
        g.lathe([(0, -.062), (.22, -.062), (.22, -.05)], -.45, 0, 4.78, emit('#ff8a3a', 4, 2.4), 30, 'y')
        g.lathe([(0, -.075), (.03, -.075), (.03, -.06)], -.45, 0, 4.78, flat('#1c1822'), 12, 'y')
        g.build()

    def pawn():
        arm(-.9, 4.45, 1.0)
        g = G('sign pawn')
        for x, z in ((-.72, 3.86), (-.20, 3.86), (-.46, 3.42)):
            g.ball(x, 0, z, .20, brass(), 20)
            g.tube([(x, 0, z + .18), (-.46 if z < 3.6 else x, 0, 4.45)], .010, I, 5)
        g.build()
    out_ = facing(rooms, 43.2, FAR + .62)
    K.neon = [o for o in out_ if o.type == 'LIGHT' or o.name.startswith('text')]          # what goes dark when the sign has one of its moments
    out_ += facing(eat, 19.6, -1.1)
    out_ += facing(vinyl, 40.6, -.10)
    out_ += facing(pawn, 47.2, -.08)
    return out_


def fence(K):
    """the west end, shut: boards across the whole road; the evening stands behind them"""
    r = random.Random(79)
    T, Hh = '#3c2c2a', 4.5
    gaps = {5: .06, 11: .045, 17: .075, 24: .05, 30: .06, 36: .09, 43: .05, 50: .065, 57: .05, 64: .07, 71: .05, 78: .06, 85: .05}
    with grab() as objs:
        g = G('west fence')
        x, i, end = 0., 0, -FAR + 1.2
        while x < end:
            w, h = r.uniform(.17, .24), Hh + r.uniform(-.16, .12)
            m = wood('#7a5c42' if i in (13, 39, 58) else T, .6, .85, .9, 1.1, 'z')
            y = -.035 if i % 2 else -.008
            g.slab([(x, 0), (x + w, 0), (x + w, h - r.uniform(0, .05)), (x + w * .5, h - (.35 if i % 9 == 4 else 0)), (x, h)], y - .03, y, m)
            x += w - .012 + gaps.get(i, 0.)
            i += 1
        for z in (.62, 2.3, 3.8):
            g.box(0, end, -.115, -.045, z - .06, z + .06, wood('#4a3834', .6, .85, .9, 1., 'x'))
        for k in range(int(end / 1.1)):
            g.tube([(.3 + k * 1.1, -.05, Hh - .1), (.3 + k * 1.1, -.20, Hh + .24)], .014, iron(), 5)
        for dy, dz in ((-.12, .12), (-.20, .23)):
            g.wire((0, dy, Hh + dz), (end, dy, Hh + dz - .02), .05, .008)
        g.build()
        g = G('evening behind noink')
        g.quad(-.2, end, .05, Hh - .25, .3, emit('#ffb04a', 9, 5.))
        g.build()
        text('NO THROUGH ROAD', end * .5 + .4, 2.98, 1.05, emit('#ffe6c0', .8, .85), font='BebasNeue-Regular.ttf', y=-.12, ext=.002, bev=0, name='text noink')
    turned(objs, math.pi / 2, 0., FAR - .6)
    return objs


def west_open(K):
    """the west end once the boards are gone: a low sea wall with a gap, two posts, steps, an arch with its name in bulbs"""
    ST, I = stone('#b8a48c', blocks=(.6, .3)), paint('#2c3a44', .45, .5, .4, '#8a5a3c', .5)
    with grab() as objs:
        g = G('sea wall')
        end, a, b = -FAR + 1.2, 6.2, 12.6
        for x0, x1 in ((0, a), (b, end)):
            g.box(x0, x1, 0, .45, 0, .85, ST)
            g.box(x0 - .05, x1 + .05, -.06, .51, .85, .98, stone('#cdbba0'))
        for x in (a, b):
            g.box(x - .30, x + .30, -.08, .52, 0, 3.1, ST)
            g.box(x - .38, x + .38, -.16, .60, 3.1, 3.28, stone('#d8c8ac'))
            g.ball(x, .22, 3.62, .30, emit('#ffe2a8', 16, 4.5), 18)
        xm, hw = (a + b) / 2, (b - a) / 2 - .1
        bow = lambda t, up: (xm - hw * math.cos(t), .20, 3.3 + up + 1.5 * math.sin(t))
        for up in (0., .82):
            g.tube([bow(math.pi * i / 28, up) for i in range(29)], .045, I, 8)
        for i in range(0, 29, 2):
            g.rod(bow(math.pi * i / 28, 0.), bow(math.pi * i / 28, .82), .016, I, 5)
        for i in range(1, 28):
            p = bow(math.pi * i / 28, .82)
            g.ball(p[0], p[1] - .06, p[2] + .02, .052, emit('#ffe0a0', 12, 4.), 8)
        g.build()
        for i, ch in enumerate('SEAGATE'):
            t = math.pi * (.5 + (i - 3) * .088)
            p = bow(t, .41)
            geo.text(ch, p[0], p[2], .56, emit('#ffd98a', 9, 4.2), font='Bungee-Regular.ttf', y=p[1] - .05, ext=.03, rot=(math.pi / 2 - t) * .5, name='text')
        for x in (a, b):
            light('POINT', (x, -.4, 3.6), 260, '#ffd08a', .3)
    turned(objs, math.pi / 2, 0., FAR - .6)
    return objs


def feast(K):
    """afterwards: bulbs and flags over the road, all the way down"""
    r = random.Random(9)
    cols = ['#e8463c', '#f4e4c4', '#3a86c0', '#f0b83a', '#4aa678']
    g = G('feast lines noink')
    for j, (x, z0, z1) in enumerate(((31., 5.8, 6.2), (38.5, 6.2, 5.8), (46.5, 6.0, 7.3))):      # the last one passes above the sign ROOMS
        a, b = (x, -.1, z0), (x + r.uniform(-.8, .8), FAR + .1, z1)
        n, sag = 22, 1.15
        P = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t - sag * 4 * t * (1 - t)) for t in (i / n for i in range(n + 1))]
        g.tube(P, .012, iron(), 4)
        for i in range(1, n):
            p = P[i]
            if j % 2:
                g.ball(p[0], p[1], p[2] - .09, .075, emit(['#ffe2a0', '#ffb0a0', '#ffe2a0', '#a8e8f0'][i % 4], 10, 4.2), 8)
            else:
                g.poly([(p[0], p[1] - .26, p[2]), (p[0], p[1] + .26, p[2] - .01), (p[0] + .05, p[1] + r.uniform(-.06, .06), p[2] - .55)], cloth(cols[i % 5]))
    g.build()


def passers(K, kind):
    """small and far away: whoever is out at this hour. Cards that face the camera"""
    few = (('dot', 24.5, -2.3, False), ('towna', 13.5, -1.7, True), ('townb', 14.4, -1.9, False), ('townd', 7.5, -2.6, False), ('kiki', 34.6, -3.0, True), ('townc', 31.0, -16.6, True))
    more = few + (('gil', 29.5, -2.0, False), ('biscuit', 25.4, -3.0, True), ('townc', 9.0, -8.6, True), ('towna', 8.2, -9.3, False), ('benny', 18.2, -3.2, False), ('townb', 5.0, -7.4, True),
                  ('otis', 21.0, -16.5, False), ('townd', 4.4, -10.4, False))
    for i, (cid, x, y, flip) in enumerate(few if kind == 'shut' else more):
        facing(lambda: geo.person(cid, 0, 0, -.13 if -15. < y < -4. else 0., flip=flip, glow=.15, dress=i % 5 if cid.startswith('town') else 0), x, y)


def street_things(K):
    """what the room has no use for: a manhole that steams, cables over the road with a pair of shoes, puddles, chalk, birds"""
    from kit import street as st
    st.manhole(K, 1344, 271, r=.42)
    for u, y, w, h in ((1512, 275, 50, 13), (1232, 295, 58, 11), (1406, 316, 40, 9)):
        st.puddle(K, u, y, w, h, seed=u)
    st.dashes(K, 299.5, mat=st.line_paint('#f0dcae', .22), z=st.ROAD + .004)
    st.chalk(K, 'hopscotch', 1402, 235, 58, 9)
    st.chalk(K, 'sun', 1452, 236, 22, 8, '#ffe08a')
    for u, y in ((1500, 246), (1440, 246), (1330, 246), (1180, 246)):
        st.leaves_(K, u, y, 16, 22, z=st.ROAD)
    g = G('birds')
    for u, y, fl in ((1478, 258, False), (1489, 262, True), (1466, 266, False), (1452, 255, True), (1497, 268, True)):
        st.pigeon(g, u, D(y, st.ROAD), st.ROAD, fl)
    g.build()
    g = G('cables over the road')
    for x, z0, z1, sag in ((12., 6.1, 7.2, .5), (27., 6.4, 6.6, .55), (30.5, 6.2, 7.4, .5), (45.2, 6.6, 7.2, .6)):
        g.wire((x, -.2, z0), (x + .8, FAR + .1, z1), sag, .014)
    zz = lambda y: 6.6 + (7.2 - 6.6) * (-y / -FAR) - .6 * 4 * (y / FAR) * (1 - y / FAR)
    for y, dz in ((-5.6, .55), (-5.42, .72)):                        # somebody's shoes
        z = zz(y)
        g.tube([(45.5, y, z), (45.5, y + .02, z - dz)], .006, flat('#e8e0d0'), 4)
        g.ball(45.5, y - .05, z - dz - .05, .13, flat('#c23028'), 10, .075, .06)
        g.ball(45.5, y - .05, z - dz - .10, .135, flat('#f0e8dc'), 10, .078, .025)
    g.build()
    for x, z in ((27., 5.75), (45.2, 5.95)):                       # street lamps hung over the middle, the way old towns have them
        g = G('hung lamp')
        g.tube([(x + .4, -8.8, z + .24), (x + .4, -8.8, z + .02)], .014, iron(), 6)
        g.lathe([(.04, .10), (.10, .07), (.30, -.06), (.31, -.08), (.05, -.05)], x + .4, -8.8, z, paint('#2c3a34', .5, .4, .4), 20)
        g.ball(x + .4, -8.8, z - .10, .085, emit('#ffd890', 26, 5.), 12)
        g.build()
        light('POINT', (x + .4, -8.8, z - .25), 160, '#ffc878', .12)


# ---------------------------------------------------------------------------------------------- the set
def build(kind):
    import rooms.oq_kettle as kr
    from kit import props as kp
    kr.west_end = lambda K: None
    kr.front = lambda K: None
    kr.SUNLIT = []
    kr.MOODS['evening'] = dict(kr.MOODS['evening'], light=light_shut if kind == 'shut' else light_sea)
    K = make.load_room('oq_kettle', None, False, 'evening')
    K.look = dict(LOOK)
    if kind == 'sea':
        K.look.update(haze_color='#ffa066', bloom=.40)
    K.data = dict(K.data, props=[p for p in K.data['props'] if p['y'] < 240])
    kp.place(K)
    south(K)
    signs(K)
    if kind == 'shut':
        fence(K)
    else:
        west_open(K)
        feast(K)
    passers(K, kind)
    street_things(K)
    K.hero = hero(kind, 0.)
    return K


def hero(kind, phase):
    from kit import figures as fg
    from kit import street as st
    x, y = SPOT[kind]
    o = fg.nico((x, y, st.ROAD), 90, phase, 'hold' if kind == 'sea' else None)
    if kind == 'sea':
        o = o + fg.tess((x, y + .56, st.ROAD), 90, phase, .09, (-.215, .035, .700))
    return o


CARS = ('#e85a4a', '#f0b040', '#4ab0c0', '#c85ab0')


def behind(kind, den):
    """sky, and in the open version the sea and the pier"""
    from PIL import Image
    from kit import titlesky
    a = titlesky.sky(W, H, den, H - HORIZON, VP, SUNDISC, kind, FOCAL)
    return titlesky.beyond(Image.fromarray((a * 255).astype(np.uint8)), den, H - HORIZON, SUNDISC, WHEEL, kind).convert('RGBA')


def shoot(K, box, den, spp, look=None):
    p = os.path.join(core.CACHE, f'title_{os.getpid()}.exr')
    lens(box, den, spp)
    core.render(p)
    q = post.passes(p)
    os.remove(p)
    return post.process(q, den, dict(K.look, **(look or {})), facade=0.)


def seen(objs, on):
    for o in objs:
        o.visible_camera = on


NEON = (222, 294, 120, 246)                                       # round the sign ROOMS
CREST = {'shut': (346, 534, 248, 462), 'sea': (318, 544, 248, 462)}  # round the figures


def final(K, kind, what):
    """every picture title.gd needs, and title.json with the places"""
    from PIL import Image
    from kit import titlesky
    os.makedirs(OUT, exist_ok=True)
    f = os.path.join(OUT, 'title.json')
    J = json.load(open(f)) if os.path.exists(f) else {}
    J['_doc'] = 'written by tools/scenery/title.py; units of a canvas 900 x 480 that hangs on the lower edge of the screen'
    J.update(size=[W, H], sun=list(SUNDISC), wheel=list(WHEEL), frames=FRAMES, cols=4)
    d = J.setdefault(kind, {})
    keep = lambda im, name: out.save(im, os.path.join(OUT, f'{kind}_{name}.webp'))
    pic = lambda box, den, spp: Image.fromarray(post.to8(shoot(K, box, den, spp)), 'RGBA')
    others = [o for o in core.bpy.data.objects if K and o not in K.hero]
    if 'sky' in what:
        keep(behind(kind, 2.).convert('RGB'), 'sky')
        d['sky'] = 2
    if 'wheel' in what:
        lit, (x, y, r) = kind == 'sea', WHEEL
        keep(titlesky.wheel_rim(r, 3., lit), 'rim')
        keep(titlesky.wheel_legs(r, H - HORIZON - y + 2, 3., lit), 'legs')
        cars = [titlesky.gondola(c, 3., lit) for c in CARS]
        w, h = cars[0].size
        im = Image.new('RGBA', (w * len(cars), h))
        for i, c in enumerate(cars):
            im.paste(c, (i * w, 0))
        keep(im, 'cars')
        out.save(titlesky.rays(512), os.path.join(OUT, 'rays.webp'))
    if 'street' in what:
        seen(K.hero, False)
        keep(pic((0, W, 0, H), 3., 8), 'street')
        d['street'] = 3
        seen(K.hero, True)
        print('street', flush=True)
    if 'neon' in what:
        seen(K.hero, False)
        for o in K.neon:
            o.hide_render = True
        keep(pic(NEON, 3., 10), 'neon_off')
        d['neon'] = list(NEON)
        for o in K.neon:
            o.hide_render = False
        seen(K.hero, True)
    if 'hero' in what:
        seen(others, False)
        x0, x1, y0, y1 = CREST[kind]
        w, h = (x1 - x0) * 3, (y1 - y0) * 3
        im = Image.new('RGBA', (w * 4, h * 2))
        for i in range(FRAMES):
            for o in K.hero:
                core.bpy.data.objects.remove(o, do_unlink=True)
            K.hero = hero(kind, i / FRAMES)
            a = pic(CREST[kind], 3., 16)
            im.paste(a.crop((0, 0, w, h)), (i % 4 * w, i // 4 * h))
            print('hero', i, flush=True)
        keep(im, 'hero')
        d['hero'] = [x0, y0, x1 - x0, y1 - y0]
    p3 = lambda *a: [round(v, 1) for v in at(*a)]
    J['steam'] = p3(48., -6.6, -.13)
    J['lights'] = [p3(43.2, FAR + .5, 5.5) + [58, '#ff5a4a', 'rooms'], p3(19.6, -1.2, 6.1) + [34, '#5ae8f0', 'buzz'], p3(40.6, -.6, 4.78) + [22, '#ff8a3a', ''],
                   p3(27.4, -8.8, 5.65) + [26, '#ffd890', ''], p3(45.6, -8.8, 5.85) + [44, '#ffd890', '']]
    if kind == 'sea':
        a = -FAR - .6
        d['lights'] = [p3(0, -a + 6.2, 3.62) + [20, '#ffe2a8', ''], p3(0, -a + 12.6, 3.62) + [20, '#ffe2a8', ''], p3(0, -a + 9.4, 4.9) + [44, '#ffd08a', '']]
    with open(f, 'w') as fh:
        json.dump(J, fh, indent=1)


def main():
    from PIL import Image
    a = argparse.ArgumentParser()
    a.add_argument('kind', nargs='?', default='shut', choices=('shut', 'sea'))
    a.add_argument('--box', type=float, nargs=4, action='append', default=None)
    a.add_argument('--d', type=float, default=1.)
    a.add_argument('--spp', type=int, default=4)
    a.add_argument('--sky', action='store_true', help='put the painted sky and the wheel behind the preview')
    a.add_argument('--final', nargs='?', const='street,neon,hero,sky,wheel', default=None)
    a.add_argument('-o', default=None)
    a = a.parse_args()
    t = time.time()
    with make.Slot():
        what = (a.final or '').split(',')
        K = build(a.kind) if not a.final or {'street', 'neon', 'hero'} & set(what) else None
        if a.final:
            final(K, a.kind, what)
            print('done', round(time.time() - t), 's', flush=True)
            return
        print('built', len(core.bpy.data.objects), 'objects', round(time.time() - t), 's', flush=True)
        path = a.o or os.path.join(HERE, 'out', f'title_{a.kind}.png')
        for i, box in enumerate(a.box or [(0, W, 0, H)]):
            im = Image.fromarray(post.to8(shoot(K, box, a.d, a.spp)), 'RGBA')
            if a.sky:
                from kit import titlesky
                bg = behind(a.kind, a.d)
                x, y, rr = WHEEL
                rim, legs = titlesky.wheel_rim(rr, a.d, a.kind == 'sea'), titlesky.wheel_legs(rr, H - HORIZON - y + 2, a.d, a.kind == 'sea')
                bg.alpha_composite(legs, (round((x - rr - 5) * a.d), round((y - 5) * a.d)))
                bg.alpha_composite(rim, (round((x - rr - 5) * a.d), round((y - rr - 5) * a.d)))
                for j in range(16):
                    car = titlesky.gondola(CARS[j % 4], a.d, a.kind == 'sea')
                    t_ = 2 * math.pi * j / 16
                    bg.alpha_composite(car, (round((x + rr * math.cos(t_)) * a.d - car.width / 2), round((y + rr * math.sin(t_) - 1) * a.d)))
                bg = bg.crop([round(v * a.d) for v in (box[0], box[2], box[1], box[3])])
                bg.alpha_composite(im.crop((0, 0) + bg.size))
                im = bg
            im.save(path if i == 0 else path[:-4] + f'_{i}.png')
            print('done', im.size, round(time.time() - t), 's', flush=True)


if __name__ == '__main__':
    main()
