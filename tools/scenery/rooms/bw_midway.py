"""The Midway: a street of ghosts, and then a street of sweets. Two complete pictures of the same buildings.

PICTURE  Shut: nine years under dust sheets, every one of them ironed, hemmed, pegged and labelled; nobody is there, and somebody comes every day.
         Open: the sheets are gone, stripes, mirrors and gold scrolls in the light of five hundred bulbs, and the far wheel turns over the roofs.
LIGHT    Main picture: the last quarter of an hour of the sun, low from the left; the sheets are rose where it finds them and violet where it does not. A dead
         string of bulbs runs along the whole street at line 126 (a bulb every 16 units, a hook every 120: crew.gd draws the same bulbs when they come on).
         States lamps_w, lamps_e, lamps_m light it stretch by stretch over the sheets. Mood `open`: violet night, the bulbs are the light, gold on wet planks.
STORIES  Left to right: a horse behind the porch glass; WAFFLES; the milk bottles with the mark of an iron; Birdie's deck chair with an alarm clock and nine years of
         knitting; the high striker under three sheets (THE BELL. DO NOT WAKE), as tall as it will be; nine striped tops on the line; the ironing board (THE IRON IS OFF. I CHECKED. TWICE.) and a basket of folded
         sheets; the taffy kitchen, where a light is on; a painted board to put your head through: Birdie lifts a piano, and the pianist; Harold; a lemon one can
         guess; ducks nose to tail; a sign she has begun to paint (OPEN TOMORR), her white footprints; eight little ghosts of dodgems and a cat asleep on the
         sign; nine brooms, one for every year, each worn shorter than the last.
         Open: the paint has dried (OPEN, and TOMORROW struck out), the brooms are RETIRED, two faces look out of the painted board, toffee apples, LOST? FOUND!
         with somebody's upper teeth, a coat on the pole over the third breaker. At four in the morning (state asleep_*) twenty patrons sleep under blankets on
         the counters and in the dodgems; one of them is still steering."""
import math
import os
import random

from PIL import Image, ImageDraw

from district.boardwalk import HOURS, SUN, pick, to_us
from kit import art2d
from kit import fair as fa
from kit import life as lf
from kit import pier as pr
from kit import skysea as ss
from kit import street as st
from kit.arch import *
from scn import core, geo, rig
from scn.all import *
from scn.sprites import frame, redress

PREVIEW = ['tess', 'nico', 'dogs_heavy', 'townb', 'dogs_brawler']
RED, CREAM, GOLD, NAVY, MINT, ROSE, SUNNY, SKY, PLUM = fa.RED, fa.CREAM, fa.GOLD, fa.NAVY, fa.MINT, fa.ROSE, fa.SUN, fa.SKY, fa.PLUM

LAYERS = pick('dusk', 'sea', 'wheel', place='midway')
STATES = dict(
    lamps_w=dict(region=(0, 500, 40, 352), requires='boss_birdie'),
    lamps_e=dict(region=(1424, 1920, 40, 352), requires='a4_brk1'),
    lamps_m=dict(region=(940, 1448, 40, 352), requires='a4_brk2', over='lamps_e'),
    hat_tree=dict(region=(682, 730, 148, 250), requires='gate:prizes', moods=('open',)))            # A Hundred Lamps
FOUR = 'stage==a4_sunrise'


LOW = (1.45, .48, -.70)                                        # the sun of this street stands lower than the district's: it draws every fold of the sheets
META = dict(cast_shadow=dict(dir=to_us(LOW), alpha=.24))


def light(K):
    rig.sky('#6460d0', '#cc88b0', '#5c4470', .80)
    rig.sun(LOW, 7.4, '#ff9c5c', 1.2)


def night(K):
    HOURS['night']['light'](K, k=.90, key=.50)
    cols = ('#ffbc62', '#ffb45c', '#ff9c84', '#ffc26c', '#ffb860', '#c8e8b0', '#ffbe66')
    for i in range(17):                                       # the string of bulbs over the boards, as pools of light
        q = geo.light('SPOT', (X(i * 120 + 6), -2.6, 3.9), 950, cols[i % 7], .5, (math.radians(-8), 0, 0), spot=74)
        q.visible_glossy = False


MOODS = dict(open=dict(requires='a4_lights_done', **dict(
    HOURS['night'], light=night, LOOK=dict(HOURS['night']['LOOK'], exposure=1.20), LAYERS=pick('night', 'sea', 'wheel', place='midway', still=False),
    STATES=dict(asleep_w=dict(region=(60, 432, 150, 226), requires=FOUR),
                asleep_m=dict(region=(1030, 1344, 150, 226), requires=FOUR),
                asleep_e=dict(region=(1466, 1744, 150, 226), requires=FOUR)))))

EVERY, POST, TOP = 16., 120., 126.                              # the lamps as crew_things.gd (Lamps) draws them


def is_open(K):
    return K.mood == 'open'


def asleep(K):
    return (K.state or '').startswith('asleep')


# ================================================================================================= the string of bulbs along the street
POLES = (480, 600, 960, 1440)                                  # here a pole carries the string, everywhere else a hook that grows out of a stall
DS = -1.12                                                      # its depth: in front of every canopy


def bulb_line(u, o):
    """screen line of the string over x = u"""
    s = (u % POST) / POST
    if not o and 1200 <= u < 1320:                            # drawn tight here: otherwise a bulb hangs before the C of MR. DUCKS
        return TOP + 6. * s * (1 - s)
    return TOP + 34. * s * (1 - s) if not o else TOP - 4.5 + 18. * s * (1 - s)


def lamps(K, o):
    lit = {'lamps_w': 'w', 'lamps_e': 'we', 'lamps_m': 'wem'}.get(K.state, '')
    iron_ = paint('#3a5a58', .5, .5, .5, under='#8a5a40')
    g = G('lamp hooks')
    for i in range(17):
        u = i * POST
        x, z = X(u), Z(bulb_line(u, o), DS)
        if u in POLES:
            d = .55 if u == 1440 else -.40
            top = z + .42
            g.lathe([(.10, 0), (.10, .05), (.07, .08), (.07, .30), (.045, .34), (.036, top - .1)], x, d, 0, iron_, 10)
            g.ball(x, d, top + .02, .06, brass(), 10)
            y0, z0 = d, top - .16
        else:
            y0, z0 = -.18, z + .10
            g.lathe([(.075, 0), (.085, -.02), (.0, -.03)], x, y0 - .02, z0 - .02, flat('#a03038') if not o else brass(), 12, 'y')      # a buttonhole, hemmed in red
        g.tube([(x, y0, z0), (x, y0 + (DS - y0) * .35, z0 + .24), (x, y0 + (DS - y0) * .8, z0 + .22), (x, DS, z + .12), (x, DS, z + .02)], .022, iron_, 7)
    g.build()
    g = G('string noink')
    for i in range(16):
        g.tube([(X(i * POST + POST * j / 10), DS, Z(bulb_line(min(i * POST + POST * j / 10, i * POST + POST - .01), o), DS) + .02) for j in range(11)], .010, flat('#241e2c'), 4)
    g.build()
    for k, (a, b) in enumerate(((0, 480), (480, 960), (960, 1440), (1440, 1920))):
        on = o or 'w.me'[k] in lit
        gb = G('street bulbs noink')
        u = a + EVERY / 2
        i = 0
        while u < b:
            z = Z(bulb_line(u, o), DS)
            c = ('#ffc874', '#ffdca0', '#ffc874', '#ffb0a0', '#ffc874', '#c8f0d0')[i % 6] if o else '#ffce80'
            gb.lathe([(.020, .04), (.022, .0)], X(u), DS, z, flat('#2a2630'), 6)
            f = 1.0 if o or not on else 1.35                  # against the last sun they need a little help
            gb.lathe([(.022, 0), (.044 * f, -.035 * f), (.052 * f, -.075 * f), (.036 * f, -.118 * f), (0, -.130 * f)], X(u), DS, z, emit(c, 9, 3.0 if o else 4.6) if on else glass('#cfc4c8', .3, .1, .3) if i % 7 else flat('#5a4c58', .3), 8)
            u, i = u + EVERY, i + 1
        gb.build()
        if on and not o:
            for j in range(4):
                u = a + 60 + 120 * j
                q = geo.light('POINT', (X(u), -2.0, Z(150, -2.)), 250 if 60 < u - a < 420 else 200, '#ff9a40', .30)
                q.visible_glossy = False
                q = geo.light('POINT', (X(u), -1.35, Z(128, -1.35)), 84, '#ffa84a', .10)
            if K.state == 'lamps_' + 'w.me'[k] or (K.state == 'lamps_m' and k == 3):
                for j in range(4):
                    K.glow(a + 60 + 120 * j, 146, 80, '#ffb85c', .22, rim=.5)


# ================================================================================================= small things
def horn(g, u, y, d, f=1):
    """grey tin loudspeaker"""
    x, z = X(u), Z(y, d)
    m = paint('#8a9498', .5, .3, .5)
    g.lathe([(.05, 0), (.06, .08), (.10, .20), (.20, .32), (.21, .33), (.17, .32), (.05, .14)], x + f * .05, d, z, m, 16, 'x' if f > 0 else 'y') if f > 0 else \
        g.lathe([(.05, 0), (.06, -.08), (.10, -.20), (.20, -.32), (.21, -.33), (.17, -.32), (.05, -.14)], x + f * .05, d, z, m, 16, 'x')
    g.box(x - .05, x + .05, d - .05, d + .05, z - .05, z + .05, iron())


def rail(K):
    pr.rail(K, 0, 1462, y=191)
    pr.rail(K, 1748, 1920, y=191)


def ground(K, o):
    pr.deck(K, 0, K.W, y0=188, wet=.62 if o else .10, c='#8c7770' if o else '#7e6a72', mends=[(742, 262, 'new'), (1180, 238, 'lid')], mirror=o)
    if not o:
        g = G('prints noink flat')                             # whitewash: she stepped in it, went to look at Harold, and it wore off on the way
        c = '#c0b4bc'
        for i in range(9):
            u, y = 1338 - i * 15.5, 225.5 + (2.2 if i % 2 else 0)
            m = flat(hexmix('#d8d0d8', '#8c7078', min(1, i / 9 + .15)), .9)
            for a, b, w, q in ((-3.6, 1.4, 1.5, 0), (2.4, 5.0, 1.3, 0)):
                n = 10
                g.poly([(X(u - (a + b) / 2 - (b - a) / 2 * math.cos(t)), D(y) + w * .10 * math.sin(t), .006) for t in (math.tau * k / n for k in range(n))], m)
        g.build()
    # tickets, popcorn and paper under the feet of the stalls; by day there is one ticket: she sweeps
    r = random.Random(11)
    g = G('floor bits noink flat')
    for i in range(110 if o else 1):
        u, y = r.uniform(10, 1910), 219.5 + abs(r.gauss(0, 3.2))
        x, d, a = X(u), D(y), r.uniform(0, 3)
        k = r.random()
        w, h, c = (.075, .12, r.choice(('#e8a0a0', '#f0dca0', '#a8d0c0'))) if k < .5 else (.03, .07, '#fff2d0')
        q = [(-w, -h), (w, -h), (w, h), (-w, h)]
        g.poly([(x + p * math.cos(a) * .6 - s * math.sin(a) * .3, d + p * math.sin(a) + s * math.cos(a), .005 + .0004 * i) for p, s in q], flat(c, .8))
    g.build()


# ------------------------------------------------------------------------------------------------- x 430..520
def gap_bottles(K, o):
    if not o:
        g = G('birdies corner')
        x = X(492)
        fa.deck_chair(g, x, -.10, '#3a78a8', CREAM, -1)
        # the knitting of nine winters: a scarf that has left the chair and gone to see the bottles
        c = ('#c8483c', '#e8b84a', '#3f7f86', '#e8dcc8', '#7a4a7a')
        n = 26
        for i in range(n):
            a = lambda t: (x + .30 - 1.75 * t, -.16 - .13 * math.sin(t * 9), .47 * max(0., 1 - t * 3.4) ** 1.3 + .02 + .035 * abs(math.sin(t * 13)))
            p, q = a(i / n), a((i + 1) / n)
            g.poly([(p[0], p[1] - .12, p[2]), (q[0], q[1] - .12, q[2]), (q[0], q[1] + .12, q[2] + .012), (p[0], p[1] + .12, p[2] + .012)], cloth(c[(i // 2) % 5]))
        g.ball(x + .30, -.12, .56, .11, cloth('#c8483c'), 12)
        for f in (-1, 1):
            g.tube([(x + .30, -.14, .56), (x + .30 + f * .22, -.18, .80)], .010, wood('#d8b070'), 5)
        # an apple crate with an alarm clock and a cup
        q = X(467)
        g.box(q - .19, q + .19, -.28, .06, 0, .40, wood('#a87a4c', grime=.4))
        g.box(q - .20, q + .20, -.29, -.28, .10, .17, wood('#c08a54'))
        g.box(q - .20, q + .20, -.29, -.28, .23, .30, wood('#c08a54'))
        g.lathe([(0, -.03), (.10, -.03), (.115, -.01), (.115, .05), (0, .06)], q - .05, -.12, .53, paint(RED, .3), 18, 'y')
        g.lathe([(0, -.034), (.088, -.034), (.0, -.033)], q - .05, -.12, .53, flat('#f8f2e0'), 18, 'y')
        g.tube([(q - .05, -.158, .53), (q - .05, -.158, .60)], .007, flat('#1c1a20'), 4)
        g.tube([(q - .05, -.158, .53), (q - .10, -.158, .50)], .007, flat('#1c1a20'), 4)
        for f in (-1, 1):
            g.ball(q - .05 + f * .07, -.11, .655, .042, brass(), 10)
        g.lathe([(.035, 0), (.045, .09), (.04, .09), (0, .02)], q + .11, -.14, .40, flat('#f0ece0', .3), 12)
        g.build()
        fa.tops_line(K, 434, 520, 141, .62, 5, 'tops_w', .22)
        return
    # toffee apples: a barrow, a striped parasol, a keeper
    u, d = 496, -.05
    x = X(u)
    g = G('apple barrow')
    m = fa.lum('#2f7a6a', .14)
    g.box(x - .62, x + .62, d - .28, d + .30, .52, .86, m)
    g.box(x - .66, x + .66, d - .33, d + .34, .86, .92, fa.lum(CREAM, .2))
    for i in range(7):
        g.lathe([(0, 0), (.055, 0), (0, -.02)], x - .51 + i * .17, d - .285, .69, fa.gilt(.2), 10, 'y')
    for f in (-1, 1):
        for k in range(8):
            a = k * math.tau / 8
            g.tube([(x + f * .38, d - .34, .27), (x + f * .38 + .22 * math.cos(a), d - .34, .27 + .22 * math.sin(a))], .012, fa.lum(SUNNY, .15), 4)
        g.ring(x + f * .38, d - .34, .27, .21, .255, d - .36, d - .32, fa.lum(RED, .12), 22)
    g.tube([(x, d + .2, .9), (x, d + .2, 2.75)], .025, fa.lum(CREAM, .15), 7)
    n = 12
    for i in range(n):
        a, b = math.tau * i / n, math.tau * (i + 1) / n
        P = lambda t, r_, z: (x + r_ * math.cos(t), d + .2 + r_ * math.sin(t) * .9, z)
        g.poly([P(a, .92, 2.28), P(b, .92, 2.28), (x, d + .2, 2.80)], fa.lum((RED, CREAM)[i % 2], .16, .9))
        g.poly([P(a, .92, 2.28), P(a, .93, 2.16), P(b, .93, 2.16), P(b, .92, 2.28)], fa.lum((CREAM, RED)[i % 2], .16, .9))
    for j in range(2):
        for i in range(8):
            q, y, z = x - .53 + i * .15 + .07 * j, d - .18 + .26 * j, .92 + .0 * j
            g.tube([(q, y, z + .10), (q + .01, y, z + .33)], .009, fa.lum('#e8d0a0', .2), 4)
            g.ball(q, y, z + .085, .072, paint('#d01e28', .08, 0, 0, coat=.8) if (i * 3 + j) % 7 else fa.lum('#7ac04a', .2, .2), 12)
    g.build()
    fa.hand_sign(K, (('APPLES', 1.), ('ON STICKS!!', .8)), u, 186.5, .86, .30, d - .30, '#a8242e', glow=.4)
    fa.keeper(K, u + 12, .75, 'townc', 41, flip=True, name='keeper_apples', hat='#2f7a6a')
    geo.light('POINT', (x - .3, d - .5, 2.0), 26, '#ffd090', .1)
    person('townb', X(452), 1.55, 0, 'talk', 1, flip=False, dress=52, glow=.34)
    person('towna', X(466), 1.75, 0, 'idle', 2, flip=True, dress=53, glow=.34)


# ------------------------------------------------------------------------------------------------- x 600..690
def gap_pole(K, o):
    if not o:
        g = G('ironing')
        x, d, z = X(624), -.12, .84
        m = cloth('#d8dce4', '#8aa4c0', .05)
        prof = [(x - .60, d - .15), (x + .30, d - .17), (x + .56, d - .10), (x + .66, d), (x + .56, d + .10), (x + .30, d + .17), (x - .60, d + .15)]
        g.poly([(a, b, z) for a, b in prof], m)
        for (a, b), (a2, b2) in zip(prof, prof[1:] + prof[:1]):
            g.poly([(a, b, z - .045), (a2, b2, z - .045), (a2, b2, z), (a, b, z)], m)
        for y in (-.11, .11):
            g.tube([(x - .42, d + y, z - .05), (x + .40, d + y, .01)], .018, steel(), 6)
            g.tube([(x + .30, d + y, z - .05), (x - .44, d + y, .01)], .018, steel(), 6)
        # a sheet half done: smooth over the board, still creased where it hangs down
        s = lambda u, v: (x - .24 + .74 * u, d - .165 - .02 * math.sin(u * 30) * v, z + .012 - .62 * v)
        g.sheet(s, 40, 8, fa.linen())
        g.sheet(lambda u, v: (x - .24 + .74 * u, d - .165 + .33 * v, z + .012), 12, 2, fa.linen())
        q = x - .44                                            # the iron stands on its heel
        g.slab([(q - .05, z + .01), (q + .09, z + .01), (q + .07, z + .15), (q + .0, z + .27), (q - .03, z + .27)], d - .07, d + .07, chrome())
        g.tube([(q + .08, d, z + .05), (q + .14, d, z + .07), (q + .13, d, z + .20), (q + .05, d, z + .22)], .018, flat('#2a2228'), 7)
        g.tube([(q + .13, d, z + .2), (q + .30, d + .19, z + .25), (x + .2, d + .22, z - .1), (X(641), d + .05, .4), (X(646), .0, .02), (X(650), .05, .3)], .009, flat('#2a2228'), 5)
        # a basket of ironed sheets, folded to one size
        b, y = X(676), -.12
        for k in range(5):
            r0, r1 = .30 + .02 * k, .30 + .02 * (k + 1)
            g.box(b - r0, b + r0, y - .20 - .01 * k, y + .20, .07 * k, .07 * k + .062, wood('#b8864a' if k % 2 else '#a0703c', along='x'))
        for k in range(5):
            g.box(b - .29 + .01 * (k % 2), b + .29 - .012 * (k % 3), y - .19, y + .17, .35 + k * .075, .35 + k * .075 + .068, fa.linen())
        g.build()
        fa.hand_sign(K, (('THE IRON IS OFF.', 1.), ('I CHECKED. TWICE.', .9)), 623, 177.5, 1.50, .50, .50, '#f6eed8', '#7a2a24', '#7a2a24', glow=.42, frame=wood('#a87a4c'), drop=None)
        fa.tops_line(K, 602, 692, 141, .62, 4, 'tops_e', .22)
        return
    # LOST? FOUND!: what was left behind, with hooks
    b, d = X(678), .30
    g = G('lost board')
    g.box(b - .44, b + .44, d, d + .05, .70, 2.02, fa.lum('#7a5a86', .12))
    for f in (-1, 1):
        g.box(b + f * .40 - .03, b + f * .40 + .03, d + .05, d + .10, 0, 2.02, wood('#8a6a4a', along='z'))
    g.box(b - .47, b + .47, d - .16, d + .02, .88, .92, fa.lum(CREAM, .15))
    g.box(b - .46, b + .46, d - .012, d, 1.46, 1.50, fa.lum(CREAM, .15))
    # umbrella, a child's boot, a hat, a glass with somebody's upper teeth
    g.lathe([(.0, 0), (.05, .06), (.035, .42), (0, .45)], b - .34, d - .06, .96, fa.lum('#2a72b8', .1), 9)
    g.tube([(b - .34, d - .06, 1.4), (b - .34, d - .06, 1.50), (b - .30, d - .06, 1.53), (b - .27, d - .06, 1.49)], .012, wood('#8a5a30'), 5)
    g.lathe([(.075, 0), (.075, .22), (.06, .22), (0, .03)], b - .14, d - .08, .92, fa.lum('#d84038', .15, .3), 12)
    g.box(b - .20, b - .02, d - .15, d - .02, .92, .99, fa.lum('#d84038', .15, .3))
    g.lathe([(.055, 0), (.06, .18), (.056, .18), (.05, .02)], b + .10, d - .08, .92, glass('#d0f0ff', .3), 14)
    g.lathe([(0, .012), (.05, .012), (.055, .12), (0, .12)], b + .10, d - .08, .92, fa.lum('#a8dce8', .2, .2), 14)
    g.ring(b + .10, d - .142, 1.02, .018, .040, d - .150, d - .142, fa.lum('#f08a90', .4), 12, 0, math.pi)
    g.ring(b + .10, d - .142, 1.02, .010, .022, d - .154, d - .146, fa.lum('#fffaf0', .5), 12, 0, math.pi)
    g.lathe([(.16, 0), (.17, .012), (.09, .02), (.085, .13), (0, .15)], b + .31, d - .09, .92, fa.lum('#e8c86a', .12, .9), 14)
    g.lathe([(.092, .02), (.09, .05)], b + .31, d - .09, .92, fa.lum(NAVY, .1), 14)
    for i in range(3):
        g.tube([(b - .25 + .25 * i, d - .01, 1.47), (b - .25 + .25 * i, d - .07, 1.46), (b - .25 + .25 * i, d - .08, 1.50)], .010, brass(), 5)
    pr.knit_hat(g, b, d - .08, 1.26, .10, '#58b09a', '#f0e4c8', .8)
    g.build()
    fa.hand_sign(K, (('LOST?', 1.), ('FOUND!', 1.)), 678, SY(1.76, d), .80, .42, d - .01, '#2a72b8', glow=.42)
    # somebody has hung a coat on it already
    g = G('coat')
    x, d, z = X(652), -.12, 1.72
    c = fa.lum('#b08a50', .07, .9)
    g.tube([(x, .0, z + .06), (x, d + .03, z + .05), (x, d + .02, z + .10)], .012, steel(), 5)
    g.sheet(lambda u, v: (x + (u - .5) * (.16 + .34 * min(1, v * 3.2) ** .6), d - .03 - .05 * math.sin(u * math.pi) - .018 * math.sin(u * 26) * v, z + .02 - .92 * v), 34, 10, c)
    for f in (-1, 1):
        g.tube([(x + f * .20, d - .05, z - .12), (x + f * .25, d - .05, z - .40), (x + f * .24, d - .07, z - .62)], [.055, .06, .05], c, 9)
    g.box(x + .06, x + .16, d - .098, d - .085, z - .56, z - .54, fa.lum('#7a5a30', .05))
    g.build()
    person('townd', X(622), 1.7, 0, 'talk', 2, flip=False, dress=57, glow=.34)
    person('townc', X(636), 1.7, 0, 'idle', 1, flip=True, dress=58, glow=.34)


# ------------------------------------------------------------------------------------------------- x 848..898
BW, BH, BK = 50, 70, 12                                        # the painted board: units, texels per unit
HEADS = ((13.5, 31.), (38, 15.5))                             # holes for two heads, in units of the board


def strong_art():
    """BIRDIE LIFTS A PIANO. AND THE PIANIST: a board to put your head through"""
    p = os.path.join(geo.CACHE if hasattr(geo, 'CACHE') else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.cache'), 'midway_strong5.png')
    k = BK
    im = Image.new('RGBA', (BW * k, BH * k), '#e8c274')
    d = ImageDraw.Draw(im)
    # everything stands five units lower than it was drawn: the globe of the lamp post in front needs the top of the board
    low = lambda b: b + 5 if b < 43 else 48 + (b - 43) * 12.4 / 17.4 if b < 60.4 else b
    q = lambda pts: [(a * k, low(b) * k) for a, b in pts]
    ink = '#3a1a2a'

    def poly(pts, c, w=.55):
        d.polygon(q(pts), fill=c)
        d.line(q(list(pts) + [pts[0]]), fill=ink, width=int(w * k), joint='curve')

    def ell(x, y, rx, ry, c, w=.5, move=True):
        y = low(y) if move else y
        d.ellipse([(x - rx) * k, (y - ry) * k, (x + rx) * k, (y + ry) * k], fill=c, outline=ink, width=int(w * k))
    cx, cy = 13.5, 30
    for i in range(20):                                       # rays
        a, b = math.tau * i / 20, math.tau * (i + .5) / 20
        d.polygon(q([(cx, cy), (cx + 90 * math.cos(a), cy + 90 * math.sin(a)), (cx + 90 * math.cos(b), cy + 90 * math.sin(b))]), fill='#f2dca0')
    d.rectangle([0, 60 * k, BW * k, BH * k], fill='#7a2a34')
    # the piano: upright, on her two hands, a little askew
    poly([(4, 17.5), (47, 12.6), (47.8, 17.6), (4.6, 22.2)], '#4a2430')
    poly([(5, 13.4), (24, 11.2), (24.6, 17), (5.4, 19.2)], '#6a3240')
    d.line(q([(7, 15), (22, 13.2)]), fill='#e0a63c', width=int(.5 * k))
    poly([(3.4, 19.4), (30, 16.4), (30.3, 18.8), (3.8, 21.8)], '#f6ead0')
    for i in range(13):
        a = 5 + i * 1.95
        d.line(q([(a, 19.7 - i * .22), (a + .1, 20.9 - i * .22)]), fill=ink, width=int(.75 * k))
    # the pianist on top at the right end: tails, bow tie, one hand still playing
    poly([(34, 18), (33, 14), (35, 11.5), (41, 11.5), (44, 14), (46, 21), (41, 17.2)], '#23365e')
    poly([(36.2, 12), (39.8, 12), (39, 16.6), (37, 16.8)], '#f6ead0')
    poly([(36.2, 12.6), (38, 13.4), (39.8, 12.6), (39.8, 14.6), (38, 13.8), (36.2, 14.6)], '#c8302e', .3)
    poly([(34.6, 12.6), (33.4, 16.6), (28.4, 17.0), (28.4, 15.4), (31.8, 14.8), (33, 12)], '#23365e')
    ell(27.6, 16.1, 1.4, 1.2, '#f0c8a0')
    # Birdie: arms like bollards, a striped suit, small feet
    skin = '#e8b088'
    for f in (-1, 1):
        s = lambda x: 13.5 + f * x
        poly([(s(5), 34), (s(9.6), 32), (s(9), 24), (s(8.6), 21.6), (s(5.4), 22), (s(5.2), 26), (s(4), 30)], skin)
        ell(s(7), 21.2, 2.3, 1.8, skin)
        poly([(s(1.2), 47), (s(5.6), 46), (s(5.2), 57), (s(2), 57)], skin)
        poly([(s(1.4), 56.6), (s(5.4), 56.6), (s(6.6), 60.4), (s(1.4), 60.4)], '#3a5a9a')
    body = [(6.6, 32), (20.4, 32), (21.2, 38), (19, 43), (20, 49), (7, 49), (8, 43), (5.8, 38)]
    m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).polygon(q(body), fill=255)
    stripes = Image.new('RGBA', im.size, '#f6ead0')
    ds = ImageDraw.Draw(stripes)
    for i in range(8):
        ds.rectangle([0, (36.6 + i * 2.6) * k, BW * k, (37.9 + i * 2.6) * k], fill='#c8302e')
    im.paste(stripes, (0, 0), m)
    d = ImageDraw.Draw(im)
    d.line(q(body + [body[0]]), fill=ink, width=int(.55 * k), joint='curve')
    d.rectangle([7.8 * k, low(42) * k, 19.2 * k, low(44.4) * k], fill='#e0a63c', outline=ink, width=int(.4 * k))
    # words
    def word(t, x, y, h, c, w=None):
        f = art2d.font('Bungee-Regular.ttf', h * k)
        a = f.getbbox(t)
        s = Image.new('RGBA', (a[2] + 4, a[3] + 4), (0, 0, 0, 0))
        ImageDraw.Draw(s).text((0, 0), t, font=f, fill=c)
        s = s.crop(s.getbbox())
        if w:
            s = s.resize((int(w * k), int(s.height)))
        im.alpha_composite(s, (int(x * k - s.width / 2), int(y * k - s.height / 2)))
    for t, x, y, c, w in (('PUT', 10, 62.9, '#fff4dc', 11), ('YOUR HEAD', 37, 62.9, '#fff4dc', 23), ('IN', 10, 67.1, '#ffcf5a', 6), ('HISTORY!', 37, 67.1, '#ffcf5a', 22)):
        word(t, x, y, 3.6, c, w)                              # the lamp post stands before the gap
    word('SHE', 35.5, 35.5, 5.2, '#7a2a34', 12)
    word('LIFTS', 36.5, 41.2, 5.2, '#7a2a34', 18)
    word('BOTH!', 36.5, 47, 5.2, '#c8302e', 19)
    for (x, y), h in zip(HEADS, ('#8a4a2a', '#5a3a2a')):      # hair round the holes, then the holes
        ell(x, y - .8, 6.1, 6.5, h, move=False)
        d.ellipse([(x - 4.4) * k, (y - 4.7) * k, (x + 4.4) * k, (y + 4.7) * k], fill=ink)
        d.ellipse([(x - 4.0) * k, (y - 4.3) * k, (x + 4.0) * k, (y + 4.3) * k], fill=(0, 0, 0, 0))
    im.save(p + '.tmp', 'PNG')
    os.replace(p + '.tmp', p)
    return p


def gap_heads(K, o):
    u0, y0, d = 849., 143., -.10
    x0, x1 = X(u0), X(u0 + BW)
    zt, zb = Z(y0, d), Z(y0 + BH, d)
    card(strong_art(), (x0 + x1) / 2, (zt + zb) / 2, x1 - x0, zt - zb, y=d, glow=.30 if o else .05, name='card sharp head board')
    g = G('head board')
    m = fa.gilt(.2) if o else paint('#d8a848', .5, .5, .5)
    for a, b, c, e in ((x0 - .07, x0, zb - .04, zt + .07), (x1, x1 + .07, zb - .04, zt + .07), (x0 - .07, x1 + .07, zt, zt + .07), (x0 - .07, x1 + .07, zb - .05, zb)):
        g.box(a, b, d - .03, d + .05, c, e, m)
    for x in (x0 + .2, x1 - .2):
        g.tube([(x, d + .06, zt - .3), (x, d + 1.0, 0)], .03, wood('#8a6a4a'), 6)
    if not o:                                                 # nobody is at home behind the holes: one sees the rail and the evening
        g.build()
        return
    g.quad(x0 + .01, x1 - .01, zb, zt, d + .75, flat('#2a2040'))
    g.build()
    for (hx, hy), who, dr, nm, f in zip(HEADS, ('townb', 'townd'), (61, 63), ('head_a', 'head_b'), (False, True)):
        # the face stands behind the hole: heads of the town are about 41 units over their feet
        dd = d + .28
        z = Z(y0 + hy, dd) - 1.50
        living(nm, who, X(u0 + hx + (3.2 if f else -3.6)), dd, z, 'talk', clip=(u0 + hx - 5, u0 + hx + 5, y0 + hy - 5, y0 + hy + 5), wait=[2, 7], dress=dr, flip=f, glow=.5, k=1.)
    geo.light('POINT', ((x0 + x1) / 2, d - .9, Z(150, -.9)), 22, '#ffd8a0', .2)


# ------------------------------------------------------------------------------------------------- A Hundred Lamps: the prizes, x 690..722
HATS = ('crown', 'propeller', 'cone', 'tophat', 'popcorn', 'boater', 'colander', 'walrus', 'miner', 'bobble', 'lampshade', 'motorman', 'paper')
HOOKS = [(706, 157.5)] + [(u, y) for y, us in ((164, (697, 715)), (171.5, (692.5, 706, 719.5)), (179, (698.5, 713.5)), (186.5, (692, 706, 720)), (193, (698, 714))) for u in us]


@art2d.cached
def thanks(v=2):
    from PIL import Image, ImageDraw
    im = Image.new('RGBA', (180, 120), '#fff2d0')
    d = ImageDraw.Draw(im)
    d.rectangle((3, 3, 176, 116), outline='#b4283a', width=6)
    for y, t in ((36, 'THANK'), (84, 'YOU')):
        d.text((90, y), t, font=art2d.font('BebasNeue-Regular.ttf', 60), fill='#6a1c30', anchor='mm', stroke_width=1, stroke_fill='#6a1c30')
    return im


@art2d.cached
def prizes_art(v=3):
    from PIL import Image, ImageDraw
    im = Image.new('RGBA', (900, 340), '#8e1c30')
    d = ImageDraw.Draw(im)
    d.rectangle((10, 10, 889, 329), outline='#ffd070', width=12)
    d.text((450, 108), 'PRIZES.', font=art2d.font('Bungee-Regular.ttf', 170), fill='#ffe9a8', anchor='mm')
    d.text((450, 252), 'PAY THE WALRUS.', font=art2d.font('BebasNeue-Regular.ttf', 142), fill='#fff6e0', anchor='mm', stroke_width=2, stroke_fill='#fff6e0')
    return im


def hat_tree(K, there):
    """a tree of thirteen hats, and a walrus who takes the tickets. A hat that is paid for is gone from its hook (flag prize_<id>), and its tag says so"""
    import os
    import types
    from mathutils import Matrix
    from things import fair as tf
    x, d = X(706), D(224) + .20
    if there:
        g = G('hat tree')
        wd, gold = fa.lum('#2f7a78', .16), fa.lum('#ffc850', .26, .3)
        g.lathe([(.055, .30), (.050, .9), (.045, 2.42), (.02, 2.46)], x, d, 0, wd, 14)
        for z in (.52, .86, 1.12, 2.30):
            g.lathe([(.05, 0), (.085, .03), (.05, .06)], x, d, z, gold, 14)
        for k in range(10):                                      # a gold ribbon winds up the pole
            z = 1.16 + .12 * k
            g.tube([(x - .052, d - .03, z), (x, d - .058, z + .03), (x + .052, d - .03, z + .06)], .012, gold, 5)
        for t in (-2.45, -.70, 1.57):                            # it stands on three feet of a horse of the merry-go-round
            c, s_ = math.cos(t), math.sin(t)
            leg = [(x, d, .50), (x + .15 * c, d + .15 * s_, .52), (x + .29 * c, d + .29 * s_, .36), (x + .25 * c, d + .25 * s_, .17), (x + .33 * c, d + .33 * s_, .07)]
            g.tube(leg, [.07, .085, .062, .046, .05], fa.lum('#f4e4c8', .18), 10)
            g.lathe([(.085, 0), (.080, .05), (.055, .10), (0, .11)], x + .34 * c, d + .34 * s_, 0, fa.lum('#7a3a2a', .1), 12)
            g.lathe([(.060, 0), (.070, .03), (.060, .06)], x + .335 * c, d + .335 * s_, .10, gold, 12)
        for u, y in HOOKS:
            z = Z(y, d - .22)
            g.tube([(x, d, z - .02), (X(u), d - .16, z - .03), (X(u), d - .25, z - .02), (X(u), d - .25, z + .05)], .016, gold, 6)
            g.ball(X(u), d - .25, z + .06, .026, gold, 8)
        g.build()
        for i, (u, y) in enumerate(HOOKS):
            geo.card(thanks(), X(u), Z(y + 2.6, d - .27), 7.6 / 28, 5.2 / 26.63, d - .27, .85, glow=.30, rot=(.12, -.08, .05)[i % 3], name='thanks sharp')
        geo.card(prizes_art(), x, Z(202.4, d - .34), 33 / 28, 12.4 / 26.63, d - .34, .7, glow=.42, rot=-.02, name='prizes sharp')
        with grab() as o:
            ns = types.SimpleNamespace(u=0., y=214., rng=random.Random(3), W=K.W, mood=K.mood)
            tf.walrus(ns, 0)
            g, s, x0 = G('mouth'), .640, X(0)
            g.ball(x0, -.385 * s, .545 * s, .115 * s, flat('#3a1022', .6), 16, rz=.085 * s, ry=.05 * s)
            g.ball(x0, -.425 * s, .500 * s, .070 * s, flat('#e8607a', .6), 12, rz=.030 * s, ry=.03 * s)
            g.box(x0 - .16 * s, x0 + .16 * s, -.56 * s, -.50 * s, .20 * s, .34 * s, fa.lum('#ffd060', .4, .25))
            g.box(x0 - .10 * s, x0 + .10 * s, -.575 * s, -.555 * s, .255 * s, .285 * s, flat('#1c1018'))
            g.build()
        m = Matrix.Translation((X(695.5), D(228), 0)) @ Matrix.Rotation(math.radians(9), 4, 'Z') @ Matrix.Scale(.74, 4) @ Matrix.Translation((-X(0), 0, 0))
        for q in o:
            if q.type == 'LIGHT':
                bpy.data.objects.remove(q)
            else:
                q.matrix_world = m @ q.matrix_world
        for dx, p in ((-.9, 13), (.8, 6)):
            geo.light('POINT', (x + dx, d - 1.2, 1.9), p, '#ffd8a0', .2).visible_glossy = False
        K.glow(706, 176, 34, '#ffd8a0', .08)
    root = os.path.join(geo.GAME, 'assets', 'sprites', 'hats')
    from PIL import Image
    for i, (h, (u, y)) in enumerate(zip(HATS, HOOKS)):
        f = os.path.join(root, h + '.png')
        w, hh = Image.open(f).size
        k = .56 / 2                                              # a texel of theirs is half a unit; on the tree they are a little smaller than on a head
        with grab() as o:
            dd = d - .30 - .012 * i
            geo.card(f, X(u), Z(y + 1.2, dd), w * k / 28, hh * k / 26.63, dd, .85, glow=.34, rot=(.10, -.07, .04, -.12)[i % 4], name='hat sharp')
        K.sprite('hat_' + h, 'still', u, y, o, z=1, requires=f'gate:prizes & !prize_{h}')


# ------------------------------------------------------------------------------------------------- round Harold, x 905..958
def round_harold(K, o):
    g = G('harold things')
    # the cards nobody wanted to hear, on the floor and pinned to the rail
    r = random.Random(4)
    for i in range(7):
        x, d, a = X(912 + i * 6.5 + r.uniform(-2, 2)), D(217) - .02 - .10 * (i % 3), r.uniform(-.5, .5)
        c, s = math.cos(a), math.sin(a)
        g.poly([(x + p * c - q * s, d + p * s + q * c, .012 + .002 * i) for p, q in ((-.07, -.13), (.07, -.13), (.07, .13), (-.07, .13))], flat('#f0e8d0', .8))
    g.build()
    if o:
        fa.bunting(K, 902, 112, 960, 108, .25, .22)


# ------------------------------------------------------------------------------------------------- x 1340..1370 and x 1742..1790
def tomorrow(K, o):
    g = G('sign trestle')
    u, d = 1355.5, -.06
    x = X(u)
    zb = 1.42
    w = wood('#b08050', along='z')
    for f in (-1, 1):
        g.tube([(x + f * .30, d + .02, 0), (x + f * .24, d + .05, zb + .52)], .024, w, 6)
    g.tube([(x, d + .6, 0), (x, d + .08, zb + .4)], .022, w, 6)
    g.box(x - .36, x + .36, d - .05, d + .03, .68, .73, wood('#b08050'))
    if not o:
        fa.whitewash(g, X(1361), -.36)
        g.tube([(x + .33, d - .09, .73), (x + .33, d - .09, .50), (x + .34, d - .09, .44)], [.012, .010, .014], flat('#fbf4e6', .3), 5)       # it still runs
    g.build()
    if o:
        fa.hand_sign(K, (('OPEN!', 1.6), ('TOMORROW', .8)), u, SY(1.10, d), .80, .68, d - .04, '#2a72b8', '#fffaf0', '#fffaf0', glow=.45)
        g = G('strike')
        g.tube([(x - .37, d - .085, .90), (x - .1, d - .087, .95), (x + .1, d - .087, .925), (x + .38, d - .085, .99)], [.012, .026, .022, .010], fa.lum('#ff5a4a', .6), 6)
        g.build()
    else:
        fa.hand_sign(K, (('OPEN', 1.6), ('TOMORR', .8)), u, SY(1.10, d), .80, .68, d - .04, '#2a72b8', '#fffaf0', '#fffaf0', glow=.10, frame=wood('#a87a4c'))


def brooms(K, o):
    """nine brooms, one for every year, the oldest worn down to a stump"""
    g = G('nine brooms')
    d, r = .10, random.Random(8)
    x0 = X(1745)
    c = ('#c8302e', '#3a78a8', '#e0a23a', '#2f7a6a', '#7a4a7a', '#c8302e', '#3a78a8', '#e88a9c', '#58b09a')
    for i in range(9):
        x = x0 + i * .165
        l = .05 + .032 * i                                    # what is left of the bristles
        z = .02
        g.tube([(x, d, z + l), (x + .02, d + .16, z + l + 1.30 - .035 * (8 - i))], .015, fa.lum('#c88a50' if i % 2 else '#b07848', .12), 6)
        g.box(x - .055, x + .055, d - .035, d + .035, z + l, z + l + .055, fa.lum(c[i], .16))
        for k in range(6):
            t = (k - 2.5) / 2.5
            g.tube([(x + t * .046, d, z + l), (x + t * (.05 + .10 * l), d - .02 * (k % 2), z)], [.014, .015], fa.lum(hexmix('#e0b050', '#9a6a3c', .10 * (8 - i) * .7 + .1 * (k % 2)), .12, .9), 5)
    g.box(x0 - .10, x0 + 1.45, d + .17, d + .21, 1.12, 1.17, wood('#a07a50'))
    for q in (x0 - .08, x0 + 1.43):
        g.box(q - .03, q + .03, d + .21, d + .26, 0, 1.18, wood('#8a6a48', along='z'))
    if o:                                                     # a bow for the lot of them
        q = x0 + .66
        g.box(x0 - .06, x0 + 1.40, d - .03, d + .0, .80, .86, fa.lum(RED, .2))
        for f in (-1, 1):
            g.slab([(q, .83), (q + f * .20, .93), (q + f * .20, .73)][::f], d - .06, d - .035, fa.lum(RED, .25))
            g.slab([(q, .83), (q + f * .13, .60), (q + f * .05, .60)][::-f], d - .06, d - .035, fa.lum(RED, .2))
    g.build()
    fa.hand_sign(K, (('RETIRED!',) if o else ('ONE A YEAR',)), 1756, 173, .80, .27, .24, '#5c2a4e' if o else '#f6eed8', '#fff4dc' if o else '#7a2a24', '#fff4dc' if o else '#7a2a24',
                 glow=.45 if o else .38, frame=None if o else wood('#a87a4c'), drop=None)


def patron_board(K, o):
    """the law says a pier must have patrons: somebody at the gate counts them"""
    if not o:
        return
    d, u = 1.2, 1845.5
    fa.hand_sign(K, ('PATRONS',), u, SY(1.72, d), 1.10, .26, d, '#23365e', '#fff4dc', '#fff4dc', glow=.45, drop=None)
    g = G('patrons')
    x = X(u)
    g.box(x - .55, x + .55, d - .01, d + .03, .92, 1.56, flat('#2c2a34', .9))
    g.box(x - .59, x + .59, d + .0, d + .05, .88, 1.60, fa.gilt(.2))
    for f in (-1, 1):
        g.box(x + f * .45 - .03, x + f * .45 + .03, d + .05, d + .10, 0, 1.8, wood('#8a6a4a', along='z'))
    r, m = random.Random(2), fa.lum('#f4f0e6', .6)
    for j in range(3):
        for i in range(6 if j < 2 else 4):
            q, z = x - .46 + i * .165, 1.42 - j * .19
            for k in range(4):
                g.tube([(q + k * .027, d - .016, z - .06), (q + k * .027 + r.uniform(-.008, .008), d - .016, z + .06)], .0075, m, 4)
            g.tube([(q - .02, d - .018, z - .04), (q + .105, d - .018, z + .04)], .0075, m, 4)
    g.build()
    geo.light('AREA', (x, -1.2, 2.9), 70, '#ffd08a', 1.6, (math.radians(35), 0, 0), .4).visible_glossy = False
    geo.light('POINT', (X(1758), -.7, 1.9), 24, '#ffc88a', .2)
    fa.bunting(K, 1742, 118, 1792, 112, .10, .22)


# ------------------------------------------------------------------------------------------------- the patrons
def folk(K, o):
    """who is in the crowd: figures at the counters. They stand in front of the wall strip's edge, so nobody walks into them"""
    if not o:
        return
    P = [('townc', 156, -.44, 'idle', 0, False, 71), ('towna', 172, -.46, 'talk', 1, True, 72),
         ('townb', 262, -.46, 'victory', 1, False, 73), ('townd', 384, -.44, 'talk', 2, True, 74), ('townc', 398, -.46, 'idle', 3, True, 75),
         ('towna', 1096, -.46, 'talk', 2, True, 76),
         ('townd', 1162, -.45, 'idle', 1, False, 77), ('townb', 1182, -.47, 'cower', 0, False, 78), ('townc', 1300, -.46, 'talk', 0, True, 79),
         ('towna', 1502, -.34, 'victory', 2, False, 80), ('townd', 1722, -.36, 'talk', 1, True, 81)]
    P = [q for q in P if not asleep(K)]
    for i, (who, u, d, an, k, f, dr) in enumerate(P):
        if i in (1, 3, 6, 10):
            living(f'folk{i}', who, X(u), d, 0, 'talk', wait=[2, 8], dress=dr, flip=f, glow=.40)
        else:
            person(who, X(u), d, 0, an, k, flip=f, dress=dr, glow=.50)


def shut_eyes(im, rows=(17, 34)):
    """paints a lid and lashes over the whites of the eyes of one of the game's figures"""
    import numpy as np
    a = np.asarray(im).astype(int)
    f = a[rows[0]:rows[1]]
    rgb, al = f[..., :3], f[..., 3]
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    white = (al > 200) & (rgb.min(-1) > 205)
    skin = (al > 200) & (r > 120) & (r > g + 25) & (g > b + 10) & (r - b < 150)
    if not white.any() or not skin.any():
        return im
    near = np.zeros_like(white)                               # only whites with skin round them: no hair bands, no paper hats
    ys, xs = np.nonzero(white)
    for y, x in zip(ys, xs):
        near[y, x] = skin[max(0, y - 5):y + 6, max(0, x - 5):x + 6].sum() > 22
    if not near.any():
        return im
    ys, xs = np.nonzero(near)
    c = tuple(int(v) for v in np.median(rgb[skin], 0))
    out = im.copy()
    d = ImageDraw.Draw(out)
    x0, x1, y0, y1 = xs.min() - 1, xs.max() + 2, ys.min() + rows[0] - 2, ys.max() + rows[0] + 2
    d.ellipse([x0, y0, x1, y1], fill=c + (255,))
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=c + (255,))
    m = (y0 + y1) // 2
    for p, q in ((x0 + 1, x0 + 7), (x1 - 5, x1)):              # two lids, not one smile
        d.line([(p, m), (p + 1, m + 1), (q - 1, m + 1), (q, m)], fill=(40, 22, 30, 255), width=1)
    return out


def nap(who, dress, turn=80, top=38):
    """somebody's head, lying down: cut out of the game's own figure"""
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.cache', f'nap_{who}_{dress}_{turn}_{top}.png')
    im, ox, oy = frame(who, 'idle', 0)
    im = shut_eyes(redress(im, dress))
    im = im.crop((0, 0, im.width, top)).resize((im.width * 4, top * 4), Image.LANCZOS).rotate(turn, expand=True, resample=Image.BICUBIC)
    im = im.crop(im.getbbox())
    im.save(p + '.tmp', 'PNG')
    os.replace(p + '.tmp', p)
    return p, im.width / 4 / 2 / core.S, im.height / 4 / 2 / core.S / core.CT


def blanket(g, x, d, z, l=.95, h=.27, w=.26, c='#a84a3c', c2='#e8d0a0', f=1, seed=0):
    """a sleeper under a blanket: shoulders, hip, knees; f = 1: the head is at the left"""
    n = 30
    for i in range(n):
        for j, (a0, a1) in enumerate(((0., .22), (.22, .30), (.30, .62), (.62, .70), (.70, 1.))):
            m = cloth(c if (i % 6 < 4) and j % 2 == 0 else c2 if (i % 6 >= 4) and j % 2 else hexmix(c, c2, .5))

            def P(t, a):
                prof = h * (.62 + .38 * math.sin(2.2 + t * 9) * math.exp(-t * .6)) * min(1, (1 - t) * 6 + .25) * min(1, t * 9 + .55)
                q = math.pi * a
                return (x + f * l * (t - .0), d - w * math.cos(q) * (1.0 + .08 * math.sin(t * 17 + seed)), z + max(.004, prof * math.sin(q) ** .75))
            t0, t1 = i / n, (i + 1) / n
            g.sheet(lambda u, v: P(t0 + (t1 - t0) * u, a0 + (a1 - a0) * v), 1, 3, m)


def sleeper(K, u, d, z, who, dress, c, f=1, l=.95):
    """lies on a counter"""
    p, w, h = nap(who, dress, 78 * f)
    x = X(u)
    card(p, x - f * .10, z + h / 2 + .01, w, h, y=d - .12, glow=.42, name='person nap')
    g = G('blanket')
    blanket(g, x + f * .02, d, z, l, c=c, f=f, seed=u)
    g.box(x - f * .30, x + f * .06, d - .10, d + .16, z, z + .06, fa.lum(CREAM, .1))        # a rolled coat for a pillow
    g.build()


def patrons(K, o):
    """twenty patrons at four in the morning: on the counters, against each other, and one in every dodgem"""
    if not (o and asleep(K)):
        return
    B = ('#a84a3c', '#3a6a8a', '#7a4a7a', '#4a7a5a', '#b8863a', '#8a3a50')
    z = .945
    for i, (u, who, dr, f, l) in enumerate(((150, 'townc', 71, 1, .95), (236, 'townb', 73, 1, 1.0), (330, 'townd', 74, -1, .95), (392, 'townc', 75, -1, 1.0),
                                             (1100, 'towna', 76, -1, .8), (1152, 'townd', 77, 1, 1.0), (1218, 'townb', 78, 1, 1.0), (1318, 'townc', 79, -1, 1.0))):
        sleeper(K, u, -.02, z, who, dr, B[i % 6], f, l)
    # four who sit on the boards with their backs to the stalls and share a blanket
    for i, (u, a, b) in enumerate(((200, 'towna', 'townd'), (1268, 'townb', 'towna'))):
        g = G('blanket')
        x, d = X(u), -.52
        for f, who, dr in ((-1, a, 91 + i), (1, b, 95 + i)):
            tilt(who, x + f * .20, d + .05, -.42, -f * .22, dr, f > 0)
        c = cloth(B[(i * 2 + 1) % 6], '#e8d0a0', .11)
        g.sheet(lambda p, q: (x + (p - .5) * (.72 + .5 * q), d - .06 - .34 * q ** 1.2 - .06 * math.sin(p * math.pi * 2) ** 2 - .015 * math.sin(p * 40) * q, .74 * (1 - q) + .02 - .05 * math.sin(p * math.pi) * (1 - q)), 40, 10, c)
        g.build()
    # the dodgems: the cars stand where kit/fair.py puts them
    r = fa._seed(1470)
    a, w = X(1470), 270 / S
    row = w / 4
    for i in range(8):
        j, k = divmod(i, 4)
        f = 1 if (i * 5) % 3 else -1
        x = a + row * (k + (.42 if j == 0 else .66)) + r.uniform(-.06, .06)
        y = .80 + j * 1.45 + .12 * (k % 2)
        who = ('towna', 'townb', 'townc', 'townd')[(i * 3 + 1) % 4]
        steer = i == 2
        tilt(who, x - f * .12, y, -.32, 0 if steer else f * (-.55 if i % 3 else .40), 101 + i, f < 0, 'punch_a' if steer else 'idle')
        g = G('blanket')
        c = cloth(B[i % 6], '#e8d0a0', .10)
        xx = x - f * .14
        g.sheet(lambda p, q: (xx + (p - .5) * (.36 + .30 * q), y - .10 - .05 * math.sin(p * math.pi) - .02 * math.sin(p * 30) * q, .12 + .92 - .36 * q), 24, 6, c)
        g.build()


def tilt(who, x, y, z, rot, dress, flip, anim='idle'):
    """a figure that leans: like geo.person, turned round its hip"""
    im, ox, oy = frame(who, anim, 1)
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.cache', f'tilt_{who}_{anim}_{dress}.png')
    shut_eyes(redress(im, dress)).save(p + '.tmp', 'PNG')
    os.replace(p + '.tmp', p)
    u = 1 / (2 * core.S)
    w, h = im.width * u, im.height * u / core.CT
    dx, dz = (im.width / 2 - ox) * u * (-1 if flip else 1), (oy - im.height / 2) * u / core.CT
    hip = .85
    c, s = math.cos(rot), math.sin(rot)
    vx, vz = dx, dz - hip
    card(p, x + vx * c - vz * s, z + hip + vx * s + vz * c, w, h, y=y, glow=.40, flip=flip, rough=.9, rot=rot, name='person ' + who)


# ================================================================================================= in front of the fight
def fronts(K, o):
    d = D(356)
    y0 = 392.
    zf = 0.
    if o:
        st.fg_bunting(K, [(250, -25), (1010, -26), (1700, -24)], 10., 'bunting_a', (RED, CREAM, SKY, SUNNY, MINT))
        with grab() as q:                                     # a bunch of balloons somebody holds, just below the picture
            g = G('fg balloons')
            x, z = X(676), 0.
            r = random.Random(3)
            for i in range(6):
                a, b = x + (-.42, .05, .46, -.20, .26, .0)[i], z + (1.35, 1.62, 1.30, 1.02, .98, 1.22)[i]
                g.ball(a, d + .1 * (i % 3), b, .22, paint((RED, SUNNY, SKY, ROSE, MINT, CREAM)[i], .2, 0, 0, coat=.5), 16, rz=.27)
                g.tube([(a, d + .1 * (i % 3), b - .27), (x + .02, d, z - .7)], .006, flat('#e8dcc8'), 4)
            g.build()
        K.front('fg_balloons', [(676, 372), (1466, 380)], q, 1.2, dark=.62)
        with grab() as q:                                     # back of a board: whoever painted it was tired of the question
            board_back(X(1196), d, ('THIS IS', 'THE BACK!'))
        K.front('fg_board', [(1196, 372)], q, 1.2, dark=.6)
    else:
        with grab() as q:                                     # a stack of deck chairs, folded, under half a sheet
            g = G('fg chairs')
            x = X(372)
            for i in range(5):
                a = i * .10
                g.tube([(x - .55 + a, d + .05 * i, 0), (x - .25 + a, d + .05 * i, 1.25)], .032, wood('#a87848'), 6)
                g.tube([(x + .15 + a, d + .05 * i, 0), (x + .45 + a, d + .05 * i, 1.25)], .032, wood('#a87848'), 6)
                g.quad(x - .22 + a, x + .40 + a, .22, 1.10, d + .05 * i + .01, cloth(('#3a78a8', '#c8483c', '#2f7a6a', '#e0a23a', '#7a4a7a')[i], CREAM, .10))
            g.sheet(lambda u, v: (x - .42 + 1.30 * u, d - .06 - .03 * math.sin(u * 22) * v, 1.30 - .52 * v - .06 * math.sin(u * 5)), 40, 8, fa.linen())
            g.build()
        K.front('fg_chairs', [(372, 378)], q, 1.2, dark=.55)
        with grab() as q:
            board_back(X(1196), d, ('THIS IS', 'THE BACK.'))
        K.front('fg_board', [(1196, 372)], q, 1.2, dark=.55)
    with grab() as q:                                         # a pile that comes up through the deck, with a rope and a tin of nails
        g = G('fg pile')
        x = X(1000 if o else 786)
        g.lathe([(.24, 0), (.25, .62), (.21, .70), (0, .72)], x, d, 0, wood('#6a5040', along='z', grime=.8), 18)
        for i in range(4):
            g.lathe([(.25, 0), (.29, .03), (.29, .05), (.25, .08)], x, d, .24 + .075 * i, flat('#b89868', .9), 18)
        g.tube([(x + .26, d - .05, .30), (x + .55, d - .10, .10), (x + .95, d - .06, .03), (x + 1.4, d + .02, .02)], .035, flat('#b89868', .9), 7)
        g.build()
        pr.knit_hat(gg := G('fg hat'), x, d, .68, .22, '#c8483c', '#f0e4c8', 1.)
        gg.build()
    K.front('fg_pile', [(1000 if o else 786, 376), (1716, 384)], q, 1.2, dark=.5)


def board_back(x, d, words):
    g = G('fg board')
    m = wood('#a08058', along='x', grime=.4)
    for i in range(5):
        g.box(x - .75, x + .75, d, d + .04, .34 + i * .205, .53 + i * .205, m)
    for f in (-1, 1):
        g.box(x + f * .55 - .05, x + f * .55 + .05, d - .05, d, 0, 1.42, wood('#7a5a3c', along='z'))
    g.build()
    for i, t in enumerate(words):
        text(t, x, 1.12 - i * .30, .20, flat('#f0e6d0'), 'Bungee-Regular.ttf', y=d - .012, ext=.004, bev=0, width=.90 if i else .66)


# ================================================================================================= the street
def far(K, o):
    if o:
        ss.turn(K, 'night', 'midway', speed=4)
        ss.afloat(K, 'barge', 384, 157, 'night', 30, (22, 0), 80, name='barge', requires=FOUR)
    else:
        ss.afloat(K, 'sails', 470, 157, 'dusk', 13, (-60, 0), 140, name='sails')


def build(K):
    o, fair_person = is_open(K), fa.person
    if asleep(K):
        fa.person = lambda *a, **k: None                      # at four in the morning the drivers of the kit have gone to sleep (patrons)
    try:
        far(K, o)
        ground(K, o)
        rail(K)
        fa.porch(K, -10, 58, open=o)
        fa.waffles(K, 60, 190, open=o, power=120)
        fa.bottles(K, 200, 430, open=o, power=150)
        gap_bottles(K, o)
        fa.striker(K, 560, open=o, power=85)
        gap_pole(K, o)
        fa.service_pole(K, 650, open=o, to=((590, 84), (696, 100)))
        fa.taffy(K, 690, 850, door=760, open=o, chase=False, power=110)
        gap_heads(K, o)
        round_harold(K, o)
        if o:
            hat_tree(K, K.state == 'hat_tree')
        fa.beach_hut(K, 1000, open=o)
        fa.lemon(K, 1034, 1108, open=o, power=85)
        fa.ducks(K, 1130, 1340, open=o, power=140, chase=False)            # its rows of ducks are called ducks_0 and ducks_1: the chasing bulbs would take the same names
        tomorrow(K, o)
        fa.popcorn(K, 1438, open=o)
        fa.dodgems(K, 1470, 1740, open=o, power=170 if o else 120)
        brooms(K, o)
        fa.gate_inside(K, 1790, 1900, open=o)
        patron_board(K, o)
    finally:
        fa.person = fair_person
    lamps(K, o)
    folk(K, o)
    patrons(K, o)
    g = G('loudspeakers')
    for u in (480, 960):
        horn(g, u, 112, -.40, -1 if u == 480 else 1)
    g.build()
    if o:
        fa.bunting(K, 432, 88, 524, 92, .10, .45)
        fa.bunting(K, 690, 104, 602, 100, .20, .35)
        fa.balloons(K, 478, 160, 7, 1.5, -.46, 'balloons_a')
        fa.balloons(K, 1424, 176, 6, 1.4, -.3, 'balloons_b', seed=3)
        for u, c, e in ((125, '#ffc878', .14), (315, '#ffc070', .16), (560, '#ffb070', .15), (770, '#ffb8a0', .15), (1071, '#ffe08a', .14), (1235, '#ffd8a0', .15), (1605, '#ffc890', .17), (1845, '#ffd090', .10)):
            K.glow(u, 176, 92, c, e, rim=.4)
        K.add_ambient('sparks', 1605, 162, w=180, h=8, rate=.25)
        K.add_life('birds', y=[14, 60], rate=.02, tint='#8a80b8')
    else:
        lf.alive(K, 'gull_a', 'gull', 268, 79.5, -1, -.20)
        K.add_life('birds', y=[10, 70], rate=.07, tint='#ffd8c8')
        K.add_ambient('dust_motes', 960, 170, w=1900, h=90, rate=1.2)
    fronts(K, o)
