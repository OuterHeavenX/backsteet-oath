"""Pier Square: the end of the land.

The one picture: a fish hall of white iron and glass on the left, a raised drawbridge like an open jaw on the right, and between them nothing:
the open sea, with a horizon you can walk along. The old pier runs out to the last lamp and stops.
The light: the high warm sun of the market from the upper left, but cooler here, sea air, pale granite instead of golden boards.

Left to right, and what the pictures tell:
* The hall has three gables. Two are glazed; the third burnt out one night, forty stalls with it. Its black ribs still stand against the
  sky, but under them there is new timber and a plaque: REBUILT AFTER THE FIRE. FORTY STALLS, ONE ROOF.
* A brick house is wedged into the hall and has never moved out: HOLLIS. A basket on a rope hangs from the window: her fish comes up, her money goes down.
* A gull makes off with a whole fish from the kipper stall while the seller looks the other way. The lobster tank says HE BITES. SO DOES BERT.
* The Pike sisters' heap of bicycles: BIKES. DON'T ASK. After they have changed sides: BIKES. ASK. SORRY. And they get their own stall.
* The clock in the big gable has a herring for its long hand. BAIT is sold out on the pier, and at the end of it somebody fishes under the last lamp.
* Out there the freighter Alder Star, the lighthouse, the ironworks over the harbour mouth, and very small a big wheel that has not turned
  for years (`wheel_lit`). A seal waits below the fisherman's line. The boards before the bridge still say WALK YOUR HORSE.

Quarter past one at night (mood `night`): the sea lies still under the moon, its road runs up to the jetty. The hall has let its shutters down; behind
the last one the kippers get their second smoke, a gull asleep in front of it. Number 7 cannot sleep. The man at the end of the jetty is still there: he
has brought a lamp, the last one of the land, and the seal has seen it."""
import math
import random

from PIL import Image, ImageDraw

from district import canal_market
from kit import art2d
from kit import skyline as sk
from kit import skyport as sp
from kit import street as st
from kit import water as wt
from kit.arch import *
from scn import shade as mats
from scn.all import *

PREVIEW = ['nico', 'dogs_brawler', 'townb', 'dogs_heavy', 'rhea', 'lou']
LAYERS = canal_market.pick('sky')                       # the horizon belongs to the room: its wheel must be able to light up
MOODS = dict(night=dict(requires='night', LAYERS=canal_market.pick('sky', hour='night')))
LEAF = (1146, 1440, -28, 262)
STATES = dict(
    bridge_up=dict(region=LEAF, unless='boss_pikes'),                              # (api) the way to the Ironworks is shut
    bridge_down=dict(region=LEAF, requires='boss_pikes'),                          # (api) the leaf lies level with the square
    wheel_lit=dict(region=(938, 1052, 78, 136), requires='a4_lights_done'),        # the boardwalk runs again
    pike_stall=dict(region=(240, 398, 134, 160), requires='boss_rook'),            # the sisters sell fish now
    bikes_sorry=dict(region=(436, 500, 140, 176), requires='boss_rook'),
    eli_gone_a=dict(region=(172, 188, 162, 190), requires='boss_rook'),            # Eli is home: nobody needs the posters any more
    eli_gone_b=dict(region=(534, 558, 164, 196), requires='boss_rook'),
)
CREAM, INK, NAVY, RED = '#f4ead4', '#1c1a22', '#21416a', '#b8402e'
SLAB, CAPS, HAND, BOLD = 'AlfaSlabOne-Regular.ttf', 'BebasNeue-Regular.ttf', 'PermanentMarker-Regular.ttf', 'BowlbyOne-Regular.ttf'
SEA = -.8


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
def pike(c='#e8ecdf', w=900, h=260):
    """a long pike drawn with a broad brush, for the paving of the square"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    m = h / 2
    top = [(40, m), (170, m - 34), (300, m - 58), (520, m - 66), (690, m - 44), (770, m - 22)]
    body = top + [(860, m - 78), (842, m), (860, m + 78), (770, m + 22), (690, m + 44), (520, m + 66), (300, m + 58), (170, m + 30), (60, m + 14)]
    d.line(body + [body[0]], fill=c, width=13, joint='curve')
    d.line([(600, m - 56), (650, m - 104), (712, m - 96), (706, m - 40)], fill=c, width=11, joint='curve')
    d.line([(600, m + 56), (640, m + 98), (700, m + 90), (700, m + 40)], fill=c, width=11, joint='curve')
    d.line([(48, m + 4), (190, m + 6)], fill=c, width=8)
    d.arc((220, m - 60, 300, m + 60), -80, 80, fill=c, width=9)
    d.ellipse((168, m - 28, 192, m - 6), fill=c)
    for i in range(7):
        x = 330 + i * 48
        d.line([(x, m - 30), (x + 22, m), (x, m + 30)], fill=c, width=7, joint='curve')
    return im


def setts(c='#a2988a', w=.46, d=.88):
    """big worn setts whose joints are filled with sand: soft enough to fight on"""
    s = mats.Sh('setts')
    uv, base = s.warp(s.uv(), 2.0, .07), lin(c)
    r, j = s.bricks(uv, w, d, .020, .5, .9)
    f, big = s.noise(uv, 22., 4, .7), s.noise(s.uv(), .35, 3, .55)
    col = s.mix(r, lin(shade(c, -.07)), lin(shade(c, .06)))
    col = s.mix(.25, col, s.times(col, s.mix(f, (.7,) * 3, (1.3,) * 3)))
    col = s.mix(s.smooth(big, .35, .7), s.times(col, (.86, .90, .96)), col)
    col = s.mix(s.mul(s.smooth(j, .2, .8), .55), col, lin(shade(c, -.42)))
    h = s.sub(s.mul(f, .2), s.mul(j, .9))
    return s.pbr(s.hue(col), .8, normal=s.bump(h, .5, .02), spec=.3)


def white(): return paint('#e4e6dc', .42, .35, .55, under='#7a6652')
def navy(): return paint(NAVY, .4, .3, .45, under='#7a4a34')
def char(): return wood('#2a2424', dark=.8, rough=.95, grime=.9)


# ================================================================================================= the sea and what lies on the horizon
def SHADE(K):
    """sheds and a crane stand behind us: their shadows lie on the near half of the square. A ground line y counts as 214 + 5.6 (y - 214)"""
    F = lambda y: 214 + 5.6 * (y - 214)
    L = [(-900, F(352)), (-160, F(352)), (-159, F(318)), (30, F(296)), (210, F(318)), (211, F(352)), (380, F(352)), (381, F(330)), (520, F(330)), (521, F(308)), (533, F(308)), (534, F(330)),
         (600, F(330)), (601, F(352)), (900, F(352)), (901, F(322)), (1010, F(302)), (1120, F(322)), (1121, F(352)), (1330, F(352)), (1331, F(312)), (1700, F(312)), (1701, F(352)), (2600, F(352))]
    return L


def far_out(K, name, objs, u, y, to, period, bob):
    """What passes behind the jetty lies on a layer behind the painted picture: posts, bulbs, the gull and the angler stay in front of it, and the sea (its
    edge is y 118) hides the keel. It has no mirror image, because the painted water could not follow it"""
    K.sprite(name, 'drift', u, y, objs, to=to, period=period, bob=bob, parallax=.9999)


def lights_on_water(K):
    """riding lights and lamps, each with its stripe. The moon stands over 800 in this room, whatever the camera does"""
    for i, (w, a) in enumerate(((46, .55), (24, .85))):
        wt.trail(800, 118.6, 204, w, '#a8dcd0', a=a, z=SEA, core_='#fdfbe0', seed=i)
    for u, y, y1, w, c in ((572, 129, 200, 11, '#ffcf78'), (884, 158, 206, 11, '#ffb450'), (942, 160, 200, 7, '#ff4634'), (1022, 184, 204, 9, '#ffc060'), (1352, 143, 180, 6, '#5cff9c'),
                           (1262, 122, 170, 9, '#ff8a3c'), (1306, 122, 186, 12, '#ff8a3c'), (1340, 122, 170, 9, '#ff9a4a'), (1388, 122, 182, 10, '#ff8a3c'), (1426, 122, 168, 9, '#ff9a4a'),
                           (1118, 120, 140, 5, '#ffcf80'), (1092, 120, 146, 5, '#ffcf80'), (1092, 206, 214, 8, '#ffb450')):
        wt.trail(u, y, y1, w, c, z=SEA)


def sea(K):
    if K.asleep:
        wt.surface(K, 470, None, 118, 214, 'night', live=[(500, 1180, 126, 146), (690, 1100, 166, 200)], c='#12505f', deep='#072433', glint='#8fd0c8', spark=.08, wave=.5, refl=.5)
        lights_on_water(K)
    else:
        wt.surface(K, 470, None, 118, 214, 'harbor', live=[(500, 1180, 126, 146), (690, 1100, 166, 200)], c='#1f8a92', deep='#0c5560', path=(840, 46))
    K.wz = SEA
    r, y = random.Random(4), 13.2
    g = G('far shore noink')
    sp.hillside(g, X(486), r, .2, y=y - .1, w=150, top=106, **(dict(green=('#2f5a50', '#48765a'), ground='#2f5a50', lit=.2) if K.asleep else dict(green=('#7ba08c', '#a8bf96'), ground='#94b094')))
    sp.arch_bridge(g, X(1126), r, .22, y=y, top=96, deck=108, span=62, n=2, c='#7fa6a8', pier='#b8b8a8', foot=SEA)
    g.build()
    g = G('works')
    sp.ironworks(g, X(1334), r, .34, y=y, w=250, top=54, c='#8a7a80', z=SEA, stacks=4, glow=1.4 if K.asleep else 1.)
    g.build()
    K.add_ambient('smoke', 1300, 60, w=8, h=4, rate=.6)
    at = wt.breakwater(K, 505, 596, 127, h=1.3, k=.42)
    wt.lighthouse(K, 572, at=at, h=6.2, k=.40, name='beacon')
    far_out(K, 'alder', wt.freighter(K, 800, 119.6, k=.13, c='#7a4048', lit=K.asleep), 800, 119.6, [46, 0], 90., [.4, 7., .4])
    if K.asleep:
        canal_market.moon(K, 800, 34, 11., .9999)
    else:
        far_out(K, 'sail1', wt.sailboat(K, 716, 119.8, k=.25), 716, 119.8, [-24, 0], 44., [.5, 4.4, .8])
        wt.sailboat(K, 1074, 137, k=.34, sail='#f0d8b0', stripe='#2c62a0', number='12', flip=True, name='sail2', to=(20, 0), period=52.)
    wheel(K, K.state == 'wheel_lit')
    wt.sea_mark(K, 942, 158, k=.58, no='7', name='mark')
    seal(K, 906, 193)
    wt.sea_mark(K, 1352, 141, c='#3a8a5a', lamp='#50ff90', kind='cone', no='8', k=.42, name='mark8')
    g = G('dolphin')                                                              # three piles with a collar: where ships wait for the bridge
    for x, y, h in ((1398, 158, 1.5), (1407, 154, 1.9), (1413, 159, 1.3)):
        wt.pile(g, X(x), D(y, SEA), SEA - .3, SEA + h, .13, True)
    wt.gull(g, X(1407), D(154, SEA), SEA + 1.98, pose='sleep')
    g.build()


def wheel(K, lit):
    """the boardwalk, miles away: dark and pale until its lights come back"""
    y = 13.0
    g = G('wheel noink' if not lit else 'wheel lit noink')
    c = '#8fa8ac' if not lit else '#e8d8c8'
    pal = ('#a08a88', '#a89c84', '#7f9ca0', '#94889c') if not lit else ('#e85a4a', '#f0b040', '#4ab0c0', '#c85ab0')
    sk.wheel_(g, X(992), random.Random(3), .26, y=y, top=84, hub=102, c=c, cars=pal, lit=lit, spokes=12)
    m, m2 = paint(c, .5, .2, .4), paint('#a07870' if not lit else '#d8584a', .5, .2, .4)
    x0, h = X(1012), lambda t: Z(111, y) + .30 * math.cos(t * 9.4) * (1 - .5 * t) + .12                      # the coaster beside it
    for i in range(27):
        t, t1 = i / 27, (i + 1) / 27
        g.tube([(x0 + t * 1.15, y, -1), (x0 + t * 1.15, y, h(t))], .008, m, 4)
        g.tube([(x0 + t * 1.15, y, h(t)), (x0 + t1 * 1.15, y, h(t1))], .016, m2, 5)
        if lit and i % 2 == 0:
            g.ball(x0 + t * 1.15, y - .04, h(t) + .03, .018, emit('#ffe0a0', 7, 3.2), 6)
    g.box(X(958), X(1046), y - .1, y + .1, -.62, -.52, wood('#a0988c'))                                       # the pier it stands on
    for i in range(16):
        g.box(X(960 + i * 5.7) - .012, X(960 + i * 5.7) + .012, y - .1, y - .06, -1., -.6, flat('#7a8484'))
        if lit:
            g.ball(X(961 + i * 5.7), y - .12, -.46, .022, emit(('#ffd890', '#ff9ad0', '#90e8f0')[i % 3], 7, 3.2), 6)
    for i, u in enumerate((962, 971, 1050 - 24, 1038)):
        g.box(X(u) - .11, X(u) + .11, y - .1, y + .1, -.55, -.32, paint(pal[i], .6, .2, .3))
        g.lathe([(.14, 0), (0, .13)], X(u), y - .02, -.32, paint(CREAM if lit else '#b8b8b0', .6, .2, .3), 8)
    g.build()
    if lit:
        K.glow(992, 102, 26, '#ffd0a0', .22, 'slow')


def seal(K, u, y):
    d = D(y, SEA)
    m, r = flat('#4a4a54', .25, .7), G('seal')
    r.lathe([(.27, -.30), (.27, 0), (.24, .20), (.17, .36), (.08, .44), (0, .46)], 0, 0, 0, m, 18)
    r.ball(.10, -.17, .22, .13, flat('#7a7880', .4, .5), 12, .10)
    r.ball(.13, -.29, .25, .035, flat('#14141a', .2, .8), 8)
    for x in (-.06, .20):
        r.ball(x, -.19, .34, .032, flat('#0c0c12', .1, 1.), 8)
    for s_ in (-1, 1):
        for q in (0, .05):
            r.tube([(.12 + s_ * .05, -.27, .21 - q), (.12 + s_ * .26, -.25, .19 - q * 1.8)], .005, flat('#e8e8e0'), 4)
    r.ring(0, 0, 0, .28, .46, -.01, .01, flat('#cfe8e4', .3), 24)
    with grab() as o:
        r.build(at=[(X(u), d, SEA)])
    base = [q.location.z for q in o]

    def fn(i):
        for q, z in zip(o, base):
            q.location.z = z + (0, .02, -.03, -.16, -.36, -.62)[max(0, i)]
    K.anim('seal', (u - 18, u + 18, y - 18, y + 8), 6, 5, fn, mode='pingpong', wait=[2.5, 7.])


# ================================================================================================= the fish hall, x 0..500
def bar(g, u0, y0, u1, y1, w, d0, d1, m):
    wt._bar(g, X(u0), Z(y0), X(u1), Z(y1), w, d0, d1, m)


def gable(g, u0, u1, ye, yp, d=.06, depth=2.3, burnt=False, lamp=.10, step=17.):
    """one iron gable of the hall between two eaves, glazed or (burnt) only its ribs"""
    x0, x1, ze, zp, m = X(u0), X(u1), Z(ye), Z(yp), char() if burnt else white()
    c = (u0 + u1) / 2
    n = max(4, int((u1 - u0) / step) // 2 * 2)
    top = lambda u: yp + (ye - yp) * abs(u - c) / (c - u0)
    if not burnt:
        gl = sp.panes(light='#d4eeec', dark='#5f9aa2', cw=.30, ch=.42, bar=.05, lamp=0. if core.K.asleep else lamp)
        g.poly([(x0, d, ze), (x1, d, ze), (X(c), d, zp)], gl)
        for xa in (x0, x1):
            g.poly([(xa, d, ze), (X(c), d, zp), (X(c), d + depth, zp), (xa, d + depth, ze)], sp.panes(light='#eaf8f4', dark='#8cc0c4', cw=.4, ch=.4, bar=.06))
        g.box(X(c) - .22, X(c) + .22, d + .1, d + depth, zp - .05, zp + .22, white())
        for i in range(9):                                                        # iron lace along the ridge of the lantern
            g.ball(X(c), d + .15 + i * .25, zp + .28, .05, navy(), 6)
    for dd in ((d,) if not burnt else (d, d + 1.2, d + depth)):
        w = .20 if not burnt else .15
        bar(g, u0, ye, c, yp, w, dd - .10, dd + .02, m)
        bar(g, u1, ye, c, yp, w, dd - .10, dd + .02, m)
        for i in range(1, n):
            u = u0 + (u1 - u0) * i / n
            if burnt and i in (2, 5):
                bar(g, u, ye, u + (3, -4)[i == 5], (ye + top(u)) / 2, .06, dd - .06, dd, m)
                continue
            bar(g, u, ye, u, top(u), .075, dd - .07, dd, m)
        if not burnt:
            k = int((ye - yp) / 15)
            for i in range(1, k):
                y = ye - (ye - yp) * i / k
                h = (c - u0) * (y - yp) / (ye - yp)
                bar(g, c - h, y, c + h, y, .05, dd - .06, dd, m)
        else:
            bar(g, c - 22, (ye + yp) / 2, c + 22, (ye + yp) / 2, .09, dd - .06, dd, m)
    if burnt:
        for u in (u0, c, u1):
            y = top(u)
            g.box(X(u) - .05, X(u) + .05, d, d + depth, Z(y) - .06, Z(y) + .04, m)


def pane_story(g, u0, u1, y0, y1, kind):
    """one pane of the glass wall with its own fate: board, vent (open), warm (somebody still up there), red (what the glazier had left)"""
    a, b, z0, z1 = X(u0) + .04, X(u1) - .04, Z(y1), Z(y0)
    if core.K.asleep and kind == 'warm' and u0 < 260:                              # of three lamps in the loft one is left: somebody still counts
        kind = 'vent'
    if kind == 'board':
        g.box(a, b, .0, .05, z0, z1, wood('#a88a60', along='z'))
        g.slab([(a, z0 + .1), (b, z1 - .22), (b, z1 - .10), (a, z0 + .22)], -.02, .0, wood('#c8a878'))
    elif kind == 'vent':
        g.quad(a, b, z0, z1, .045, flat('#2f4a54'))
        g.poly([(a, .0, z1), (b, .0, z1), (b, -.42, z0 + .12), (a, -.42, z0 + .12)], glass('#c8ece8', .3))
        for x in (a, b):
            g.tube([(x, .0, z1), (x, -.42, z0 + .12)], .022, white(), 5)
        g.tube([(a, -.42, z0 + .12), (b, -.42, z0 + .12)], .022, white(), 5)
    else:
        g.quad(a, b, z0, z1, .045, emit('#ffc470', 1.2, .8) if kind == 'warm' else flat('#4f9a72', .2, .6))
        zm, w = z0 + (z1 - z0) * .58, b - a
        if kind == 'warm':                                                        # the packing loft: boxes, a lamp, somebody counting
            dk = flat('#8a5a34')
            g.box(a, a + w * .45, .036, .044, z0, z0 + .30, dk)
            g.box(a + w * .10, a + w * .40, .036, .044, z0 + .30, z0 + .50, flat('#7a4e2e'))
            g.box(b - w * .34, b, .036, .044, z0, z0 + .22, flat('#7a4e2e'))
            g.box(a + w * .66, a + w * .69, .036, .044, zm, z1, dk)
            g.slab([(a + w * .52, zm + .10), (a + w * .83, zm + .10), (a + w * .72, zm + .22), (a + w * .63, zm + .22)], .036, .044, dk)
        g.box(a, b, .0, .04, zm - .02, zm + .02, white())
        g.box((a + b) / 2 - .015, (a + b) / 2 + .015, .0, .04, z0, zm, white())


def column(g, u, y=114, m=None):
    """cast-iron column with a capital like a scallop shell"""
    x, m, h = X(u), m or white(), Z(y)
    g.lathe([(.20, 0), (.20, .10), (.15, .16), (.15, .46), (.12, .52), (.095, .62), (.08, h - .42), (.11, h - .40), (.11, h - .34), (.085, h - .32), (.17, h - .08), (.21, h - .06), (.21, h)], x, -.10, 0, m, 16)
    g.box(x - .22, x + .22, -.30, .0, 0, .06, stone('#8a8c88'))
    for s_ in (-1, 1):                                                            # brackets with a curl
        g.tube([(x + s_ * .07, -.06, h - .62), (x + s_ * .22, -.06, h - .36), (x + s_ * .48, -.06, h - .05)], .028, m, 6)
        g.ring(x + s_ * .20, -.06, h - .17, .045, .075, -.02, .02, m, 14)


def counter(g, a, b, seed, kinds='fish', front='#e8ece8', edge='#2c62a0'):
    """tiled counter with a slope of crushed ice. a, b in metres"""
    r = random.Random(seed)
    g.box(a, b, .12, .95, 0, .74, tiles(front, .14, .14, '#8a9894', .15, .4, 0.))
    g.box(a - .01, b + .01, .10, .97, .60, .67, tiles(edge, .14, .07, '#c8d4d0', .15, .3))
    g.box(a - .02, b + .02, .06, .14, .74, .82, steel())
    g.slab([(a, .74), (b, .74), (b, .80), (a, .80)], .14, 1.0, paint('#e8f0f0', .4, .1, .2))
    wt.ice(g, a, b, .16, .98, .80, int(70 * (b - a)), .05, 1.04)
    z = lambda y: .84 + .24 * (y - .16) / .82
    if kinds == 'fish':
        for j, y in enumerate((.28, .48, .68, .88)):
            x, c, L = a + .16, r.choice(wt.FISH), r.uniform(.30, .40)
            while x < b - .14:
                if r.random() < .12:
                    c, L = r.choice(wt.FISH), r.uniform(.28, .44)
                    x += .06
                wt.fish_(g, x, y, z(y) + .02, L, r.uniform(.9, 1.15) + (math.pi if j % 2 else 0), c, .24)
                x += .125
    elif kinds == 'shell':
        x = a + .14
        while x < b - .10:
            for y in (.30, .55, .80):
                q = r.random()
                if q < .30:
                    wt.crab(g, x, y, z(y) + .05, .11, r.choice(('#d8602e', '#c84a2a', '#a86a3a')), r.uniform(-.5, .5))
                elif q < .80:
                    for _ in range(5):
                        g.ball(x + r.uniform(-.08, .08), y + r.uniform(-.06, .06), z(y) + .03, .035, flat(r.choice(('#2a2c3c', '#8a8678', '#c8b8a0', '#3a3444')), .3, .5), 8, .02)
                else:
                    wt.lobster(g, x, y, z(y) + .04, .30, r.uniform(.8, 2.2))
            x += .22


def stall_room(f, u0, u1, y=138, depth=2.7, wall='#dfe8e4', band='#2c62a0', warm='#ffcf90', lamps=2, power=70):
    """the opening of one bay and the white-tiled room behind it"""
    x0, x1, z0, z1 = f.hole(u0, u1, y)
    s = Shop(f.g, x0, x1, z1 + .55, depth, wall=tiles(wall, .15, .15, '#a8b4b0', .2, .4, 0.), floor=concrete('#7f8a88', wet=.6), y0=.30, back=tiles(wall, .15, .15, '#a8b4b0', .2, .4, 0., .22, ))
    f.g.box(s.x0, s.x1, s.y1 - .012, s.y1 - .002, .95, 1.10, tiles(band, .15, .15, '#a8b4b0', .2, .3))
    s.lamps(110, '#ffe0b0')
    s.fill(46, '#fff2dc')
    if lamps:
        s.pendants([x0 + (x1 - x0) * (i + .5) / lamps for i in range(lamps)], .95, .62, power, warm, '#2f5f7a')
    return s


def hung(g, x, y, z, L=.4, ang=0., c='#8fb0c0', belly='#e4ece8'):
    """a fish seen from its side, upright in the picture plane: middle at (x, y, z), nose to the left, ang turns it (radians)"""
    co, si = math.cos(ang), math.sin(ang)
    P = lambda ps: [(x + (a * co - b * si) * L, z + (a * si + b * co) * L) for a, b in ps]
    up = ((-.50, .0), (-.40, .09), (-.20, .16), (.05, .14), (.30, .04))
    g.slab(P(((-.50, .0),) + tuple((a, -b) for a, b in up[1:]) + ((.30, .04),) + tuple(up[3:0:-1])), y, y + .03, flat(c, .3, .5))
    g.slab(P(((-.46, -.03), (-.20, -.15), (.05, -.13), (.28, -.04), (.0, -.03))), y - .004, y, flat(belly, .3, .5))
    g.slab(P(((.27, .0), (.50, .17), (.43, .0), (.50, -.17))), y, y + .02, flat(shade(c, -.2), .3, .5))
    g.slab(P(((-.40, .015), (-.36, .05), (-.32, .015), (-.36, -.02))), y - .008, y - .004, flat('#14141a'))


NIGHT_HAND = 0.                                                                   # turns the herring so that it points at the three


def thief(K, u, z):
    """the gull that has been here before"""
    g = G('thief noink')
    wt.gull(g, 0, 0, 0, True, 'stand', 1.35)
    with grab() as o:
        g.build(at=[(X(u), .16, z)])
        f = G('loot')
        hung(f, -.40, -.10, .30, .56, .75 + math.pi, '#9cc4dc')
        f.build(at=[(X(u), .16, z)])
    base = [(q.location.x, q.location.z, q.rotation_euler.y) for q in o]

    def fn(i):
        k = (0, .35, 1., .55, .15, .8)[max(0, i)]
        for q, (x, zz, a) in zip(o, base):
            q.location.x = x - .10 * k
            q.location.z = zz + .02 * k
            q.rotation_euler.y = a - .16 * k
    if not K.asleep:
        K.anim('thief', (u - 28, u + 20, SY(z) - 26, SY(z) + 8), 6, 7, fn, wait=[1.2, 4.])


def shutter(g, u0, u1, y1=214., c='#3a7a86', y0=138.):
    """the roller shutter of a stall; y1 = how far it is down"""
    a, b, z0, z1 = X(u0) - .04, X(u1) + .04, Z(y1), Z(y0)
    M, n = paint(c, .55, .45, .6, under='#6a5a50'), int((z1 - z0) / .118)
    for i in range(n):
        q = z0 + (z1 - z0) * i / n
        g.prism([(-.03, q), (-.03, q + .014), (-.075, q + .055), (-.03, q + .11)], a, b, M)
    g.box(a, b, -.08, -.02, z0 - .07, z0, iron())
    for i in (-1, 1):
        g.box((a + b) / 2 + i * .5 - .07, (a + b) / 2 + i * .5 + .07, -.10, -.08, z0 + .02, z0 + .05, brass())


def hall_left(K):
    f = Face(0, 172, 112, paint('#d2dcd4', .5, .4, .5), trim=white(), name='hall')
    g = f.g
    for u0, u1, k in ((9, 82, 'shell'), (92, 166, 'fish')):
        if K.asleep:
            shutter(g, u0, u1, c='#3a8272' if k == 'shell' else '#a84a3c')
            continue
        s = stall_room(f, u0, u1)
        counter(g, X(u0) + .04, X(u1) - .04, u0, k, edge='#2f7a6a' if k == 'shell' else '#2c62a0')
        if k == 'shell':                                                          # tanks on the back shelf, Bert in the big one
            for i, (a, w) in enumerate(((12, 26), (42, 34))):
                xa, xb = X(a), X(a + w)
                g.box(xa, xb, 1.5, 2.0, .55, .98, steel())
                g.box(xa, xb, 1.55, 1.95, .98, 1.52, emit('#3fb8b8', .8, .9))
                g.quad(xa, xb, .98, 1.52, 1.50, glass('#a8e8e0', .12))
                for q in (xa, xb):
                    g.box(q - .02, q + .02, 1.48, 1.52, .96, 1.56, steel())
                g.box(xa - .02, xb + .02, 1.46, 2.0, 1.52, 1.57, steel())
                for j in range(3 if i == 0 else 1):
                    wt.lobster(g, xa + .2 + j * .26, 1.44, 1.12 + .10 * (j % 2), .30 if i == 0 else .62, 1.2 + j, '#7a4a3a' if i else '#a83a28')
        for j in range(5):                                                        # price cards
            wt.price(g, X(u0) + .35 + j * .5, .20, .92, ('$2', '90c', '$1.25', '60c', '$3')[(j + u0) % 5], .24)
    f.done()
    if K.asleep:                                                                   # painted on the shutter in white, by the same hand
        card(pike('#e8ecdf'), X(129), 1.2, 2.1, .62, y=-.085, name='card sharp')
        card(note((('NO CREDIT.', CAPS, 54, 40, CREAM), ('NO LEANING.', CAPS, 54, 92, CREAM)), '#2f7a6a', 250, 130, CREAM), X(45), 1.3, 1.0, .52, y=-.085, name='card sharp')
    card(pike('#2c62a0'), X(129), .33, 1.75, .46, y=.108, name='card sharp')                                 # painted on the tiles by hand
    card(note((('NO CREDIT.', CAPS, 54, 40, CREAM), ('NO LEANING.', CAPS, 54, 92, CREAM)), '#2f7a6a', 250, 130, CREAM), X(45), .34, .84, .42, y=.108, name='card sharp')
    g = G('hall iron')
    gable(g, 0, 172, 84, 40)
    g.quad(X(0), X(172), Z(112), Z(84), .06, sp.panes(light='#d4eeec', dark='#5f9aa2', cw=.30, ch=.50, bar=.05, lamp=.12))
    for u in range(0, 173, 17):
        bar(g, u, 112, u, 84, .06, -.02, .05, white())
    for u, y0, y1, k in ((34, 87, 111, 'vent'), (51, 87, 111, 'vent'), (119, 87, 111, 'board'), (136, 87, 111, 'warm')):
        pane_story(g, u, u + 17, y0, y1, k)
    for u, y in ((30, 69), (128, 61)):
        wt.gull(g, X(u), .3, Z(y) + .12, u > 50)
    for u in (4, 87, 169):
        column(g, u)
    g.box(X(0), X(172), -.14, .0, Z(86) - .05, Z(83), white())
    g.box(X(0), X(172), -.20, .0, Z(114), Z(111), white())
    g.box(X(0), X(172), -.08, .0, Z(136), Z(114), navy())
    for i in range(14):                                                           # cast shells along the beam
        g.lathe([(0, -.03), (.055, -.01), (.07, .01)], X(6 + i * 12.6), -.20, Z(113), white(), 8, 'y')
    g.build()
    f = Face(0, 172, 112, name='hall signs')
    f.sign(12, 80, 117, 132, 'SHELLFISH', SLAB, bg='#2f7a6a', fg=CREAM, rim='chrome', depth=.10, fit=.80)
    f.sign(95, 163, 117, 132, 'WET FISH', SLAB, bg='#c8503c', fg=CREAM, rim='chrome', depth=.10, fit=.80)
    f.g.build()
    card(note((('COLD HANDS', CAPS, 52, 40, INK), ('WARM HEARTS', CAPS, 52, 92, RED)), '#e8e4d4', 220, 130, INK), X(152), Z(151, 2.9), .74, .44, y=2.93, name='card sharp')
    card(note((('HE BITES.', HAND, 46, 40, INK), ('SO DOES BERT.', HAND, 40, 92, RED)), '#f6eccc', 220, 130), X(59), 1.86, .92, .50, y=1.42, name='card sharp')
    if K.asleep:
        return
    living('oyster', 'townc', X(30), 1.15, 0, 'talk', 4, 4., wait=[2., 6.], clip=(16, 46, 148, 190), dress=2)
    living('monger', 'towna', X(112), 1.2, 0, 'talk', 4, 4., wait=[1., 5.], clip=(98, 128, 148, 190), dress=4, flip=True)
    g = G('hall scale')
    wt.scale_(g, X(126), .75, 2.55)
    for i, u in enumerate((130, 134, 138)):                                  # eels on hooks
        g.tube([(X(u), 2.4, 2.75), (X(u), 2.4, 2.65)], .008, iron(), 4)
        g.tube([(X(u), 2.4, 2.66), (X(u) + .03, 2.38, 2.35), (X(u) - .02, 2.4, 1.95 + .1 * (i % 2)), (X(u) + .04, 2.4, 1.75)], [.035, .04, .03, .008], flat('#4a5a5c', .3, .6), 7)
    wt.wall_net(g, 94, 128, 141, 160, d=2.94, swags=2)
    for i in range(3):
        wt.fish_box(g, X(104), 2.1, .28 * i, stamp=i == 1)
        wt.fish_box(g, X(152), 2.2, .28 * i, fish=i == 2)
    g.build()


def hollis(K):
    f = Face(172, 230, 60, brick('#b8664c', '#9a4e3c', grime=.8), trim=stone('#d8ccb4'), name='hollis')
    f.quoins()
    f.door(200, style='panel', color='#2c62a0', w=.98, h=2.05, transom=.34, lit=True, number=7, steps=1)
    f.win(200, 74, 20, 30, 'sash', fill='person', who='townd', lit=True, head='stone', cloth_='#d8a04a')
    f.planter(200, 105)
    f.band(120, .11, .07)
    f.cornice(h=.36, proj=.3, brackets=3)
    f.roof(2.0)
    f.pipe(227, 66)
    f.lamp(222, 158, 'lantern', '#ffcf80', 50)
    f.done()
    text('HOLLIS', X(200), Z(140), .30, flat('#f4e8c8', .4), SLAB, y=-.062, ext=.01, bev=.002, name='t sharp')
    g = G('hollis things')
    g.box(X(181), X(219), -.06, .0, Z(147), Z(133), navy())
    g.box(X(218), X(224), -.05, .0, Z(183), Z(174), brass())
    g.ball(X(221), -.07, Z(180), .03, flat('#f4f0e0'), 8)
    chimney(g, 184, 60, 1.2, .7, 1.1, 2, smoke=True)
    aerial(g, 218, 60, 1.3, 1.4, style='v')
    pottery(g, X(180.5), -.16, 0, .15, 'flowers')
    pottery(g, X(176), -.12, 0, .11, 'bush')
    g.build()
    if K.state != 'eli_gone_a':
        card(art2d.poster('missing'), X(179.6), Z(176), .36, .50, y=-.075, rot=.03, fade=.1)
    # her basket: fish up, money down
    x, d, y = X(212.5), -.34, 107
    g = G('pulley')
    g.tube([(x, .0, Z(y)), (x, d, Z(y))], .02, iron(), 6)
    g.lathe([(.05, -.02), (.05, .02)], x, d, Z(y), brass(), 12, 'y')
    g.build()
    with grab() as o:
        g = G('basket noink')
        z = Z(120, d)
        g.tube([(x, d, z + .16), (x, d, Z(y, d))], .010, wt.manila(), 5)
        for s_ in (-1, 1):
            g.tube([(x + s_ * .13, d, z - .05), (x, d, z + .16)], .009, wt.manila(), 4)
        wt.basket(g, x, d, z - .22, .15, .17)
        hung(g, x + .02, d + .02, z + .02, .40, 2.0, '#6fa4c4')
        g.build()
    K.sprite('basket', 'sway', 212.5, SY(Z(y, d), d), o, amp=3.2, speed=1.0)


def hall_right(K):
    f = Face(230, 404, 112, paint('#d2dcd4', .5, .4, .5), trim=white(), name='hall')
    g = f.g
    s = stall_room(f, 240, 316, lamps=2)
    if K.asleep:
        shutter(g, 240, 316, c='#2c5a8a')
        shutter(g, 326, 397, 186, '#8a5a3a')                                      # up a hand's breadth: smoke has to go somewhere
        light('AREA', (X(361), .60, 1.02), 80, '#ff9a48', 2., (0, 0, 0), .5)
        light('POINT', (X(361), -.5, .5), 30, '#ff9a48', .3)
    counter(g, X(240) + .04, X(316) - .04, 7, 'fish')
    for j in range(5):
        wt.price(g, X(240) + .3 + j * .52, .20, .92, ('$1.50', '80c', '$2', '50c', '$1')[j], .24)
    card(note((('CAUGHT AT FIVE.', CAPS, 50, 38, NAVY), ('ARGUED OVER AT SIX.', CAPS, 50, 90, NAVY)), '#e8d8a8', 330, 124, NAVY), X(278), .34, 1.22, .44, y=.108, name='card sharp')
    # the smoke stall: kippers in rows, amber light
    s = stall_room(f, 326, 397, wall='#c8a078', band='#7a4a34', warm='#ffa850', lamps=2, power=80)
    a, b = X(326), X(397)
    g.box(a + .04, b - .04, .15, .90, 0, .86, wood('#9a6a42', along='z'))
    g.box(a, b, .08, .96, .86, .93, wood('#c89a64'))
    r = random.Random(5)
    for z, y, n in ((2.02, .9, 11), (2.30, 1.7, 17), (1.95, 2.3, 17)):
        g.tube([(a - .1, y, z), (b + .1, y, z)], .02, iron(), 6)
        for i in range(n):
            x = a + .08 + i * (b - a - .16) / 16
            hung(g, x, y, z - .21, .40, math.pi / 2, r.choice(('#d8903a', '#c87a2c', '#e0a448', '#b86a28')), '#e8b860')
    for i in range(4):
        wt.fruit_crate(g, a + .38 + i * .62, .52, .93, .50, .34, .14, fill=None)
        for j in range(5):
            wt.fish_(g, a + .20 + i * .62 + j * .09, .50, 1.06, .32, 1.3 + .1 * j, r.choice(('#d8903a', '#c87a2c')), .24)
    f.done()
    g = G('hall iron 2')
    gable(g, 230, 404, 72, 6, step=17.4, lamp=.14)
    g.quad(X(230), X(404), Z(112), Z(72), .06, sp.panes(light='#d4eeec', dark='#5f9aa2', cw=.30, ch=.50, bar=.05, lamp=.12))
    for i in range(11):
        bar(g, 230 + i * 17.4, 112, 230 + i * 17.4, 72, .06, -.02, .05, white())
    for i, k in ((1, 'warm'), (2, 'warm'), (6, 'red'), (8, 'vent')):
        pane_story(g, 230 + i * 17.4, 247.4 + i * 17.4, 76, 111, k)
    for u in (234, 321, 401):
        column(g, u, 135 if u == 321 else 114)
    g.box(X(230), X(404), -.14, .0, Z(74) - .05, Z(71), white())
    g.box(X(230), X(404), -.22, .0, Z(114), Z(111), white())
    # the clock: a herring is the long hand
    x, z = X(317), Z(50)
    g.lathe([(.60, .0), (.60, -.14), (.52, -.16)], x, -.02, z, navy(), 36, 'y')
    g.lathe([(.53, -.10), (0, -.10)], x, -.02, z, emit('#fff2d0', .5, .95), 36, 'y')
    for i in range(12):
        q = i * math.pi / 6
        g.rod((x + .47 * math.sin(q), -.135, z + .47 * math.cos(q)), (x + (.38 if i % 3 == 0 else .42) * math.sin(q), -.135, z + (.38 if i % 3 == 0 else .42) * math.cos(q)), .014, flat(INK), 5)
    hr = .654 if K.asleep else 4.2                                                 # quarter past one, or eight
    g.rod((x, -.14, z), (x + .24 * math.sin(hr), -.14, z + .24 * math.cos(hr)), .022, flat(INK), 6)
    g.build()
    with grab() as o:                                                             # it ticks with its tail
        h = G('herring')
        hung(h, .16, -.02, 0, .62, math.pi, '#4f7fa8')
        h.build(at=[(x, -.16, z)])
        a0 = NIGHT_HAND if K.asleep else -.5
        o[0].rotation_euler.y = a0
    K.anim('clock', (299, 335, 34, 66), 3, 2, lambda i: setattr(o[0].rotation_euler, 'y', a0 + (0, .05, .11)[max(0, i)]), mode='pingpong', wait=[1., 3.])
    f = Face(230, 404, 112, name='hall signs')
    f.sign(233, 402, 115, 134, 'BELLWETHER FISH HALL', SLAB, bg=NAVY, fg='#f8ecc8', rim='chrome', depth=.16, fit=.86)
    f.g.build()
    if K.state == 'pike_stall':                                                   # they paint like they fight
        card(note((('PIKE & PIKE', BOLD, 74, 46, '#f8ecc8'), ('FAIR PRICES. WE MEAN IT.', CAPS, 44, 106, '#ffd868')), '#a83a4a', 420, 140, '#f8ecc8'), X(278), Z(145), 2.3, .60, y=-.10, name='card sharp')
        card(note((('HOT', BOLD, 60, 40, '#f8ecc8'), ('KIPPERS', BOLD, 60, 96, '#f8ecc8')), '#a8602a', 260, 140), X(361), Z(145), 1.1, .50, y=-.10, name='card sharp')
    else:
        card(note((('KIPPERS', BOLD, 66, 44, '#f8ecc8'), ('SMOKED TWICE', CAPS, 44, 100, '#ffd868')), '#8a4a2a', 300, 140, '#f8ecc8'), X(361), Z(145), 1.35, .56, y=-.10, name='card sharp')
    if not K.asleep:
        living('seller', 'townb', X(262), 1.2, 0, 'talk', 4, 4., wait=[2., 7.], clip=(247, 277, 150, 190), dress=3)
        living('smoker', 'towna', X(379), 1.2, 0, 'talk', 4, 4., wait=[3., 8.], clip=(364, 394, 150, 190), dress=6)
        thief(K, 342, .93)
    g = G('hall scale 2')
    if K.asleep:
        wt.gull(g, X(387), -.36, 0, True, 'sleep', 1.2)                           # waits for the shutter
    wt.scale_(g, X(303), .75, 2.55)
    for i in range(4):
        wt.fish_box(g, X(306), 2.1, .28 * i, fish=i == 3)
    g.build()
    card(art2d.board(('TODAY', 'COD 1.20', 'HAKE 1.50', 'EEL ASK')), X(284), 1.56, .95, .66, y=2.92, name='card sharp')
    for i, (u, w) in enumerate(((246, .34), (254, .30), (313, .30))):               # the staff outings, framed
        card(art2d.poster(('gig', 'lostcat')[i % 2]) if i == 2 else note((('1961', CAPS, 40, 116, '#5a4a3a'), ('oo o oo', SLAB, 44, 64, '#6a5a4a')), '#d8c8a0', 160, 140, '#4a3a2a'), X(u), Z(151 - i, 2.9), w, w * (.86 if i < 2 else 1.3), y=2.93, name='card sharp')
    st.sandwich(K, 324, 216.5, art2d.board(('EARLY FISH', 'COFFEE 30c', 'FROM 4 AM')), .56, .86)


def hall_new(K):
    """the bay that burnt: black ribs above, honest new timber below"""
    f = Face(404, 500, 90, wood('#c99e68', dark=.35, grime=.25, along='z', tone=.5), trim=wood('#d8b080', grime=.2), name='new bay')
    g = f.g
    x0, x1, z0, z1 = f.hole(412, 440, 150)
    s = Shop(g, x0, x1, z1 + .5, 2.6, wall=brick('#a8604a', '#7a463a', soot=.5), floor=concrete('#7a7a78', wet=.4), y0=.30)
    s.lamps(70, '#ffd09a'); s.fill(34)
    for i in range(3):
        wt.fish_box(g, X(420), 1.3, .27 * i, fish=i == 2)
        wt.fish_box(g, X(434), 1.8, .27 * i, fish=False)
    m = metal('#8aa0a4', .5, .1, .3)
    for i in range(int((z1 - z0) / .09) if K.asleep else 8):                      # roller door, half up, brand new
        g.box(x0, x1, .06, .12, z1 - .09 * (i + 1), z1 - .09 * i - .012, m)
    for u in (411, 441):
        g.box(X(u) - .05, X(u) + .05, -.06, .02, 0, z1 + .1, wood('#e0bc88', along='z'))
    f.done()
    g = G('burnt ribs')
    gable(g, 404, 500, 88, 46, d=.25, depth=2.0, burnt=True, step=15)
    g.box(X(404), X(500), -.16, .02, Z(116), Z(104), char())                      # the old beam stays: scorched, and good for another hundred years
    for i in range(24):
        r = random.Random(i)
        x = X(406 + i * 3.9)
        g.box(x, x + r.uniform(.05, .13), -.168, -.155, Z(116) + r.uniform(0, .1), Z(104) - r.uniform(0, .25), flat(r.choice(('#1a1618', '#3a3230', '#4a3c34')), .95))
    g.prism([(-.24, Z(90)), (.10, Z(90) + .05), (2.1, Z(90) + .30), (2.1, Z(90) + .22), (-.24, Z(90) - .08)], X(402), X(502), corrugated('#b4c0c0', .09, .05, .3))
    for u in (408, 496):
        column(g, u, 116, char() if u == 408 else white())
    g.build()
    card(note((('REBUILT AFTER THE FIRE', SLAB, 40, 36, '#3a2a1a'), ('FORTY STALLS, ONE ROOF', CAPS, 44, 88, '#3a2a1a')), '#d8b060', 420, 122, '#7a5424'), X(452), Z(128), 2.35, .66, y=-.03, name='card sharp')
    # the bicycles
    g = G('bikes')
    for i, (u, c, fl) in enumerate(((452, '#c84a3a', False), (462, '#3a8a9a', True), (468, '#d8a83a', False), (478, '#6a5a9a', True), (484, '#4a8a5a', False))):
        st.bike(g, u, 217.4 - i * .35, .10 + .02 * i, c, flip=fl, basket=i in (1, 4))
    g.build()
    t = (('BIKES.', HAND, 62, 42, INK), ("DON'T ASK.", HAND, 56, 104, RED)) if K.state != 'bikes_sorry' else (('BIKES. ASK.', HAND, 54, 42, INK), ('SORRY.', HAND, 66, 104, '#2c62a0'))
    card(note(t, '#ecdcb4', 260, 146, nails=True), X(470), Z(158), 1.50, .84, rot=-.04, y=-.04, name='card sharp')
    # a fish on a hook for a sign, and a flap of tarpaulin on the ribs
    with grab() as o:
        q = G('fish sign')
        x, d, z = X(500), -.30, Z(120, -.30)
        q.tube([(x, d, z), (x, d, z - .16)], .012, iron(), 5)
        q.slab([(x + a, z - .40 + b) for a, b in ((-.48, 0), (-.30, .16), (.05, .20), (.30, .06), (.46, .19), (.42, 0), (.46, -.19), (.30, -.06), (.05, -.20), (-.30, -.16))], d - .03, d + .03, paint('#d8a030', .35, .3, .4))
        q.lathe([(.035, 0), (0, 0)], x - .32, d - .035, z - .36, flat(INK), 8, 'y')
        q.build()
    K.sprite('fishsign', 'sway', 500, 120, o, amp=2.6, speed=1.1)
    g = G('fish arm')
    g.box(X(500) - .03, X(500) + .03, -.36, .05, Z(120, -.3) - .01, Z(120, -.3) + .05, iron())
    wt.gull(g, X(452), .25, Z(46) + .06, True, 'cry')
    g.build()


# ================================================================================================= the pier and the boats
def pier(K):
    y0, y1 = 146, 157
    wt.pier(K, 566, 900, y0, y1, c='#9a7c5c', tyres=3)
    d = D(151)
    wt.bait_shed(K, 640, d=D(149), k=.80, label='BAIT', c='#4f8f9a', name='bait')
    g = G('pier things')
    posts = [(584, 112), (700, 112), (800, 112), (892, 108)]
    for u, y in posts:
        g.tube([(X(u), d, 0), (X(u), d, Z(y, d) + .15)], .05, wood('#8a6a4c', along='z'), 7)
    wt.gull(g, X(700), d, Z(112, d) + .15, False, 'cry')
    wt.pot_stack(g, 726, 155, 3)
    wt.rope_coil(g, X(764), d - .2)
    g.box(X(823), X(845), d - .25, d + .15, .40, .46, wood('#3f8a6a'))            # the bench at the end of the land
    for u in (825, 843):
        g.box(X(u) - .04, X(u) + .04, d - .2, d + .1, 0, .40, iron())
    g.box(X(823), X(845), d + .14, d + .18, .58, .84, wood('#3f8a6a'))
    g.tube([(X(872), d - .1, 1.0), (X(886), d - .3, 1.8), (X(904), d - .5, 2.35)], .014, wood('#6a4a2a'), 5)  # his rod and his line
    g.wire((X(904), d - .5, 2.35), (X(916), d - .7, SEA), .1, .005, flat('#e8f0f0'))
    g.lathe([(.12, 0), (.14, .24)], X(856), d - .2, 0, metal('#5a8a9a', .4, .2, .3), 12)
    g.build()
    wt.bulb_string(K, [(u, y) for u, y in posts], 8, d=d, power=16, name='loose')
    if K.asleep:                                                                   # his own lamp, on the last post
        q = G('last lamp')
        x, y, z = X(886), d - .16, Z(112, d) + .02
        q.tube([(X(892), d, z + .12), (x, y, z + .10)], .016, iron(), 5)
        q.lathe([(.10, 0), (.03, .09), (0, .10)], x, y, z, iron(), 12)
        q.lathe([(.055, 0), (.075, -.06), (.055, -.17), (0, -.17)], x, y, z, emit('#ffd488', 9, 3.8), 12)
        q.build()
        light('POINT', (x - .10, y - .25, z - .12), 95, '#ffc070', .10)
        K.glow(886, 114, 34, '#ffce88', .20, 'flame')
    living('angler', 'townb', X(870), d, 0, 'idle', 4, 3., clip=(854, 886, 100, 156), dress=5, k=.92)
    with grab() as o:
        wt.fishing_boat(K, 590, 190, "LOU'S LUCK", '#2c62a0', k=.72, crew=False)
    wt.rock(K, 'luck', 590, 190, o, tilt=.9, frames=6, fps=4)
    wt.tug(K, 1022, 181, 'ROSALIND', k=.62, name='rosalind', lit=K.asleep, to=(10, 0), period=40.)
    wt.rowboat(K, 706, 199, '#c85a4a', label='SAL', k=.86, name='row', to=(5, 0), period=19.)


def quay(K):
    wt.coping(K, 500, 1192, 203, 214, '#a8a8a0', rings=(560, 668, 860, 1068))
    g = G('quay things')
    # notice post by the lamp
    for u in (535, 557):
        g.box(X(u) - .05, X(u) + .05, .02, .10, 0, 1.80, wood('#7a5a40', along='z'))
    g.box(X(533), X(559), -.02, .02, .74, 1.72, wood('#a87e52'))
    g.prism([(-.14, 1.78), (.18, 1.78), (.02, 1.95)], X(530), X(562), tiles('#4a6a78', .12, .09, '#2a3a42', .7, .4))
    a = wt.bollard(g, 610, 213.5, 'iron')
    wt.rope(g, a, (X(622), D(190, SEA), SEA + .5), .1)
    wt.bollard(g, 846, 213.5, 'iron')
    wt.bollard(g, 1044, 213.5, 'bitts')
    b = wt.bollard(g, 726, 213.5, 'stone')
    wt.rope(g, b, (X(722), D(199, SEA), SEA + .35), .1)
    wt.pot_stack(g, 660, 216, 6)
    wt.rope_coil(g, X(636), -.06)
    wt.fish_boxes(g, 790, 216.5, 4)
    wt.ice_heap(g, 818, 216.5, 1.1, .5)
    wt.ladder(g, 900, D(203), .1, 1.2)
    wt.glass_float(g, X(1008), -.08, .13)
    wt.glass_float(g, X(1015), -.05, .10, .10, '#4a7ac0')
    wt.anchor(g, 1086, 216)
    wt.gull(g, X(846), -.06, .47, False, 'sleep')
    g.build()
    if K.state != 'eli_gone_b':
        card(art2d.poster('missing'), X(546), 1.33, .42, .58, y=-.034, rot=-.03, fade=.1)
    card(note((('LAST LAND', SLAB, 60, 40, CREAM), ('BEFORE LUNCH', CAPS, 50, 96, '#ffd868')), '#21416a', 280, 130, CREAM), X(546), .88, .80, .28, y=-.032, name='card sharp')
    wt.net_rack(K, 962, 56, 215.5, 1.7, name='nets')
    wt.quay_lamp(K, 1092, 215, name='quaylamp', power=60)


# ================================================================================================= the bridge, x 1100..1440
def bridge(K):
    down = K.state == 'bridge_down'
    wt.bridge_house(K, 1142, 72, name='keeper')
    wt.bascule(K, 1192, 'down' if down else 'up')
    g = G('house things')
    wt.gull(g, X(1118), .6, 6.12, True, 'stand')
    pottery(g, X(1112), -.14, 0, .14, 'flowers')
    g.build()


def ground(K):
    st.floor(K, setts('#8d928c', .42, .92), y0=214)
    st.floor(K, slabs('#a5a698', 1.3, 1.9, wet=.4, grime=.6, crack=.7), None, 1192, y0=214, y1=231, z=.006, name='flags')      # flagstones along the hall and the quay
    st.floor(K, stone('#7f857f', grime=.6), None, 1192, y0=231, y1=232.6, z=.008, name='gutter')
    # the cart rails from the hall to the quay
    m = metal('#8a908e', .35, .25, .4)
    g = G('rails noink flat')
    for k in (0, .62):
        for i in range(24):
            f = lambda t: (X(150 + 620 * t) + k * .3, D(262 - 30 * t ** 2 * (3 - 2 * t)) - k * 1.1)
            (xa, ya), (xb, yb) = f(i / 24), f((i + 1) / 24)
            g.poly([(xa, ya - .06, .005), (xb, yb - .06, .005), (xb, yb + .06, .005), (xa, ya + .06, .005)], m)
    g.build()
    floor_card(pike('#c2c6b8'), X(790), D(286), 7.4, 6.4, fade=.46)
    # the approach: the same boards as the bridge, so that the leaf is a part of the square when it is down
    g = G('approach noink')
    wt.timbering(g, X(1194), X(1500), D(400), D(214.2), -.05, .012, 'y', '#94826a', .34, tones=3)
    g.build()
    st.words(K, 'WALK YOUR HORSE', 1322, 304, 150, 11, '#e0cfa0', z=.013)
    g = G('approach edge noink flat')
    g.box(X(1192), X(1194.5), D(400), D(214), 0, .016, steel())
    g.build()
    for u, y, w, h in ((96, 232, 44, 7), (290, 236, 56, 8), (610, 240, 40, 6), (1030, 326, 46, 7), (430, 322, 38, 6)):
        st.puddle(K, u, y, w, h, z=0., tint='#7fb0b8')
    st.litter(K, 0, 500, 9, ('wall',), low=False)
    st.litter(K, 520, 1100, 8, ('wall',), low=False)


def front(K):
    d = D(384)

    def piece(name, at, fn, **k):
        with grab() as o:
            g = G('fg ' + name)
            fn(g)
            g.build()
        K.front(name, at, o, **k)

    def bollard(g):
        a = wt.bollard(g, 300, 384, 'iron', h=1.0, rope_=True)
        wt.rope_coil(g, X(326), d - .1, 0, .5, 4)
        wt.gull(g, X(300), d, 1.05, pose='look', s=1.7)

    def crates(g):
        for i in range(3):
            wt.fish_box(g, X(920) + .1 * (i % 2), d, .42 * i, 1.35, .8, .40, fish=i == 2)
        wt.fish_box(g, X(966), d + .1, 0, 1.2, .8, .40, fish=True)

    def chain(g):
        for u in (1290, 1360):
            g.lathe([(.20, 0), (.20, .1), (.10, .2), (.09, .95), (.16, 1.0), (.15, 1.1), (0, 1.22)], X(u), d, 0, iron(), 14)
        wt.rope(g, (X(1290), d, .85), (X(1360), d, .85), .35, .05)

    def net(g):
        z = Z(-20, d)
        a, b = X(560), X(730)
        dip = lambda t: .80 + .95 * math.sin(math.pi * t) + .2 * math.sin(3 * math.pi * t)
        g.sheet(lambda s_, t: (a + (b - a) * s_, d + .05 * math.sin(9 * s_), z - t * dip(s_)), 24, 6, wt.netting('#2f6f68', .16))
        for i in range(12):
            t = (i + .5) / 12
            g.ball(a + (b - a) * t, d - .05, z - dip(t), .10, flat(('#e8602c', '#f0c040', '#e8e0d0')[i % 3]), 10)

    def pots(g):
        for x, z in ((0, 0), (.95, 0), (.48, .56)):
            wt.lobster_pot(g, X(74) + x, d, z, .92, .6, .55)

    def floats(g):
        for x, z, r, c in ((0, .30, .30, '#2f8a78'), (.62, .24, .24, '#4a7ac0'), (.32, .70, .22, '#2f8a78')):
            wt.glass_float(g, X(690) + x, d, z, r, c)
        wt.ringbuoy(g, X(742), d, .42, .42)

    piece('pots', [(88, 384)], pots, parallax=1.22)
    piece('floats', [(712, 384)], floats, parallax=1.28)
    piece('bollard', [(300, 384)], bollard, parallax=1.25)
    piece('net', [(645, 10)], net, parallax=1.12, fade=False)
    piece('crates', [(930, 384)], crates, parallax=1.3)
    piece('chain', [(1325, 384)], chain, parallax=1.2)


def build(K):
    if canal_market.fall(K, awake=(200,)):
        canal_market.pool(1092, 246, 1500, wide=84)                                # the quay lamp
        canal_market.pool(222, 240, 700, wide=70)                                  # the lantern at number 7
        canal_market.pool(1330, 262, 500, '#9fd0e8', 110)                          # moonlight between the girders
    sea(K)
    ground(K)
    hall_left(K)
    hollis(K)
    hall_right(K)
    hall_new(K)
    pier(K)
    quay(K)
    bridge(K)
    front(K)
    if not K.asleep:
        K.glow(45, 160, 40, '#ffd8a0', .10)
        K.glow(278, 160, 40, '#ffd8a0', .10)
    K.glow(361, 160, 40, '#ffb060', .18, rim=.4)
    K.glow(520, 150, 30, '#ffe2a0', .10)
    K.glow(222, 164, 20, '#ffd080', .14)
    if not K.asleep:
        K.add_life('birds', y=[14, 70], rate=.10)
        K.add_life('pigeons', x=1042, y=227, count=4)
        K.add_life('pigeons', x=413, y=228, count=4)
    K.add_ambient('smoke', 361, 60, w=10, h=4, rate=.4)
