"""Starlight Arcade: the universe turns around a bear.

The picture: somebody (Marv, on a ladder, a long time ago) painted a solar system over the whole wall. Where the sun belongs sits the giant plush
bear for 50,000 tickets, in the only warm light of the room; all orbits run around it, planets of plaster stand on them and turn their lit side
to the bear. Below, the machines glow, each with a game of its own.
The light: honey from the bear's shelf in the middle, violet and cyan from screens and glass everywhere else, a dark soft carpet.

Small stories
* The high scores hang right over cabinet 3, where the quarrel is; LACEY WAS ROBBED. Beside them Marv's service log: STICK, STICK, STICK.
  log_framed: somebody has read it, now it hangs in gold.
* GLOW GOLF: the windmill of the closed blacklight course still turns for nobody. One ball is still in there.
* EMPLOYEES ONLY: a steel door with green light under it. backroom: it stands open, and behind the counting table are SPARKY'S boxes; the
  shelf of ledgers has a gap.
* The fifth planet has a plaster and a card: HIT BY A POPCORN. The tin rocket for small children goes TO THE MOON (ALMOST)."""
import math
import random

from PIL import Image, ImageDraw

from kit import art2d
from kit import inside as ins
from kit import neon as ne
from kit import shopfit as sf
from kit.arch import *
from scn import geo
from scn.all import *

FOOT = 196.
PREVIEW = ['nico', 'tess', 'townb', 'grays_heavy']
LOOK = dict(ins.LOOKS['night'], exposure=1.34, bloom=.50, lift='#0e0a26')
META = dict(rim=dict(color='#ff8ad0', dir=[.3, .9], strength=.46), cast_shadow=dict(dir=[0, .28], alpha=.12),
            grade=dict(lift='#0c0820', gain='#fbf6ff', saturation=1.05, contrast=1.03, vignette=.22))
LIGHTMAP = dict(level=.86, floor=.62, tint=(1.02, .98, 1.05))
STATES = dict(
    backroom=dict(region=(626, 700, 112, 226), requires='arcade_backroom'),
    log_framed=dict(region=(290, 336, 120, 176), requires='quest:score=done'),
)
BUN, BEBAS, SLAB, MARK = 'Bungee-Regular.ttf', 'BebasNeue-Regular.ttf', 'AlfaSlabOne-Regular.ttf', 'PermanentMarker-Regular.ttf'
SUN_U, SUN_Y = 500, 100                                              # where the bear sits
ORBITS = ((3.5, 1.95), (5.5, 2.75), (8.3, 3.75), (11.9, 4.9), (16.0, 6.2))        # half axes in metres


def light(K):
    ins.light(K, 'night', floor=1.0, wall=.62, high=1.0, pools=[(60, .5), (190, .35), (360, .45), (660, .45), (770, .5)])


class own:
    """a part with its own dice, so that a story state cannot shift what is built after it"""
    def __init__(s, K, seed):
        s.K, s.seed = K, seed

    def __enter__(s):
        s.old, s.K.rng = s.K.rng, random.Random(s.seed)
        return s.K.rng

    def __exit__(s, *a):
        s.K.rng = s.old


def put(path, u, y, w, h, out=.03, rot=0., glow=.12, name='card sharp', **k):
    return geo.card(path, X(u), Z(y, -out), w, h, y=-out, rot=rot, glow=glow, name=name, **k)


@art2d.cached
def words_png(lines, bg='#f4ecd8', w=240, h=150, border=None):
    """lines = ((text, font, size, middle line, colour), ..)"""
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    for t, f, s, y, c in lines:
        d.text((w / 2, y), t, font=art2d.fit(d, t, f, w * .88, s), fill=c, anchor='mm')
    if border:
        d.rectangle((3, 3, w - 4, h - 4), outline=border, width=5)
    return im


@art2d.cached
def woven_png(kind, w=420, h=300):
    """what is woven into the carpet: a comet, a planet with a ring, a star"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    a, b, c = '#5c3f86', '#3c5a8c', '#7a3f74'
    if kind == 0:
        for k, (y, c_) in enumerate(((110, a), (150, b), (190, c))):
            d.line((30 + k * 24, y + 40, 300, y - 10 + k * 4), fill=c_, width=16)
        p = [(330 + (70 if i % 2 == 0 else 30) * math.sin(i * math.pi / 5), 140 - (70 if i % 2 == 0 else 30) * math.cos(i * math.pi / 5)) for i in range(10)]
        d.polygon(p, fill='#7c6a56')
    elif kind == 1:
        d.ellipse((130, 70, 290, 230), fill=c)
        for y in (112, 150, 186):
            d.line((146, y, 274, y), fill=a, width=12)
        d.arc((50, 110, 370, 190), -20, 200, fill='#3f7088', width=16)
    else:
        p = [(210 + (110 if i % 2 == 0 else 44) * math.sin(i * math.pi / 4), 150 - (110 if i % 2 == 0 else 44) * math.cos(i * math.pi / 4)) for i in range(8)]
        d.polygon(p, fill=b)
    return im


# ================================================================================================= the shell and the solar system
def shell(K):
    r = ins.Room(K, wall=paint('#33235f', .75, .1, .35), upper=paint('#221848', .8, .1, .3), dado='panel', dado_c='#2a1c50', dado_y=160,
                 trim='#1e1440', rail=None, post='pilaster')
    s = r.opening(642, 683, 135, None, 'bare', depth=2.7, wall='#4a5a50', frame='#3a3458', power=0. if K.state != 'backroom' else .5)
    r.done()
    ins.floor(K, ins.carpet('#263058', '#4a3478', kind='confetti', worn=.7, size=.8, colors=('#4c3a6c', '#30507a', '#50506a', '#34586a')),
              path=((86, 372), (150, 312), (286, 262), (420, 286), (500, 284), (660, 262)), wear=.13, wear_c='#b0a8b8')
    ins.doormat(K, c='#8a5a78')
    for i, (u, y, k, w, rot, fl) in enumerate(((168, 330, 1, 2.6, .1, 0), (402, 322, 0, 3.0, 0, 0), (604, 336, 1, 2.8, -.1, 1), (738, 312, 0, 2.6, 0, 0), (330, 262, 2, 1.2, 0, 0),
                                               (610, 262, 2, 1.1, 0, 0), (506, 350, 2, 1.3, .2, 0), (60, 278, 2, 1.1, 0, 0))):
        geo.floor_card(woven_png(k), X(u), D(y), w, w * 2.0, z=.005 + i * .0004, rough=.98, fade=.42, rot=rot, name='woven noink flat')
    return s


def orbit(a, b, t):
    """a point of an orbit, in metres on the wall; the whole system leans a little"""
    x, z, q = a * math.cos(t), b * math.sin(t), math.radians(-5)
    return X(SUN_U) + x * math.cos(q) - z * math.sin(q), Z(SUN_Y) + x * math.sin(q) + z * math.cos(q)


def planet(K, u, y, r, c, c2, bands=3, ring=None, moon=None, tilt=.35):
    """half a ball of plaster on the wall"""
    g, x, z = G('planet'), X(u), Z(y)
    g.ball(x, 0, z, r, paint(c, .6, .15, .3), 30, ry=r * .55)
    for k in range(bands):                                            # painted belts, a shade in front of the ball
        a = (k + .5) / bands * 1.5 - .75
        rr = r * math.cos(a) * 1.006
        g.sheet(lambda p, q: (x + rr * math.cos(math.pi * (1 + p)), rr * .56 * math.sin(math.pi * (1 + p)), z + r * 1.006 * math.sin(a + (q - .5) * .20)), 26, 2, paint(c2, .6, .1, .2))
    if ring:
        n = 40
        for q, e in ((1.45, .035), (1.68, .055), (1.90, .025)):
            pts = [(x + r * q * math.cos(t) * math.cos(tilt) - r * q * .30 * math.sin(t) * math.sin(tilt), -.10 - r * .62 * max(0., -math.sin(t)) * 1.05,
                    z + r * q * math.cos(t) * math.sin(tilt) + r * q * .30 * math.sin(t) * math.cos(tilt)) for t in (math.pi * (1.02 + .96 * i / n) for i in range(n + 1))]
            g.tube(pts, e * r * 1.6, paint(ring, .4, .1, .2), 6)
            back = [(x + r * q * math.cos(t) * math.cos(tilt) - r * q * .30 * math.sin(t) * math.sin(tilt), -.03,
                     z + r * q * math.cos(t) * math.sin(tilt) + r * q * .30 * math.sin(t) * math.cos(tilt)) for t in (math.pi * (.98 * i / n) for i in range(n + 1))]
            g.tube([p for p in back if math.hypot(p[0] - x, p[2] - z) > r * 1.0] or back[:2], e * r * 1.6, paint(ring, .4, .1, .2), 6)
    if moon:
        g.ball(x + moon[0], -.02, z + moon[1], r * .22, paint('#c8c0e0', .6, .1, .2), 14)
    g.build()


def heavens(K):
    g = G('orbits noink flat')
    for k, (a, b) in enumerate(ORBITS):
        m = emit(('#ffcf80', '#e0a0c8', '#a488f0', '#7c7ce0', '#6a70c8')[k], .6, (1.0, .72, .60, .48, .42)[k])
        n = int(a * 26)
        for i in range(n):                                            # a dashed line, painted by hand
            if i % 3 == 2:
                continue
            p, q = orbit(a, b, 2 * math.pi * i / n), orbit(a, b, 2 * math.pi * (i + .92) / n)
            if min(p[1], q[1]) < 1.36 or max(p[1], q[1]) > 8.4 or p[0] < .3 or p[0] > X(K.W) - .3:
                continue
            g.tube([(p[0], -.006, p[1]), (q[0], -.006, q[1])], .016, m, 5, caps=False)
    g.build()
    # the second orbit carries lamps, and the light runs round the bear
    for s in range(3):
        with grab() as o:
            g = G('orbit lamps noink')
            for i in range(s, 42, 3):
                x, z = orbit(*ORBITS[1], 2 * math.pi * i / 42)
                if z > 1.75 and not (abs(U(x) - 500) < 84 and 28 < SY(z) < 52):
                    g.ball(x, -.05, z, .036, emit('#ffd890', 6., 3.2), 9)
            g.build()
        K.flicker(f'orbit{s}', (340, 660, 16, 152), o, 'chase', step=s, steps=3, period=1.5)
    sf.starfield(K, 8, 792, -6, 128, n=170, planets=0, name='twinkle')
    planet(K, 352, 74, .84, '#d8604a', '#f0a060', 3, ring='#f0d8a0', tilt=.30)
    planet(K, 262, 34, .46, '#3aa0a8', '#8ae0c8', 2, moon=(.75, .34))
    planet(K, 652, 58, .62, '#5a7ae8', '#a8c8ff', 2)
    planet(K, 744, 92, .50, '#b858c0', '#f09ad8', 3, ring='#8ad8e8', tilt=-.35)
    planet(K, 100, 62, .56, '#d8a83a', '#a86a2a', 4)
    planet(K, 596, 24, .28, '#e87a9a', '#ffc0c8', 1)
    g = G('plaster')                                                  # the blue one has been hit
    x, z, d = X(655), Z(55), -.36
    for q in (.5, -.6):
        c, s = math.cos(q), math.sin(q)
        g.slab([(x - .22 * c + .05 * s, z - .22 * s - .05 * c), (x + .22 * c + .05 * s, z + .22 * s - .05 * c), (x + .22 * c - .05 * s, z + .22 * s + .05 * c), (x - .22 * c - .05 * s, z - .22 * s + .05 * c)], d - .01 - q * .01, d, flat('#f0c8a0', .8))
    g.build()
    put(words_png((('HIT BY A', MARK, 60, 42, '#2a3a6a'), ('POPCORN', MARK, 60, 104, '#b02a4a')), '#f4ecd8', 240, 144), 656, 84, .86, .52, .04, rot=-.05, glow=.2)
    ins.mirrorball(K, 312, 12, d=-1.6, r=.34, power=36, spots=26, name='glitter')
    sf.mobile(K, 176, 30, 'rocket', 1.5, name='mobile')


def moonscape(K):
    """the ground of the painted sky: two ranges of moon hills, with craters, a flag and a very small dog"""
    r = random.Random(3)

    def crest(u, k):
        return (138, 151)[k] - (9, 6)[k] * math.sin(u * (.021, .034)[k] + (1.2, 4.)[k]) - (4, 3)[k] * math.sin(u * (.057, .083)[k] + k)
    for k, (c, d) in enumerate((('#6a5cc0', -.004), ('#3f8aa8', -.010))):
        g = G('hills flat')
        m = paint(c, .75, .1, .3)
        for a, b in ((8, 638), (687, 792)):
            pts = [(X(a), Z(161)), (X(b), Z(161))] + [(X(b - (b - a) * i / 90), Z(crest(b - (b - a) * i / 90, k))) for i in range(91)]
            g.slab(pts, d - .002, d, m)
        for i in range((12, 16)[k]):                                  # craters: a dark bowl with a lit lip
            u = 20 + 755 * (i + r.uniform(.2, .8)) / (12, 16)[k]
            if 626 < u < 700:
                continue
            y, w = crest(u, k) + r.uniform(4, 7), r.uniform(.14, .32)
            for q, dz, col in ((1.18, .012, shade(c, .22)), (1., 0., shade(c, -.30))):
                g.poly([(X(u) + w * q * math.cos(t * math.pi / 9), d - .004 - (.002 if q == 1. else 0), Z(y) + dz + w * .30 * q * math.sin(t * math.pi / 9)) for t in range(18)], flat(col, .85))
        g.build()
    g = G('flag')
    x, z = X(184), Z(crest(184, 0))
    g.box(x - .012, x + .012, -.03, -.01, z - .05, z + .52, flat('#d8d0e8'))
    g.slab([(x, z + .30), (x + .36, z + .33), (x + .34, z + .52), (x, z + .50)], -.03, -.02, flat('#e85a8a'))
    g.build()


# ================================================================================================= x 0..200: Glow Golf, photographs, tokens
def golf(K):
    uv = lambda c, k=1.: emit(c, 1.1 * k, 1.05 * k)                   # paint that answers the black light
    x, d = X(48), D(214)
    g = G('windmill')
    m, m2 = paint('#5a3aa8', .5, .3, .4), paint('#3a2478', .5, .2, .4)
    g.lathe([(.74, 0), (.74, .12), (.70, .14), (.46, 2.10), (.52, 2.14), (.52, 2.24)], x, d, 0, m, 8, smooth=False)
    g.lathe([(.56, 0), (.30, .40), (0, .52)], x, d, 2.24, paint('#d83a8a', .5, .2, .4), 8, smooth=False)
    for z, r in ((.62, .655), (1.15, .59), (1.68, .525)):             # glowing hoops
        g.lathe([(r, 0), (r + .02, .01), (r + .02, .07), (r, .08)], x, d, z, uv(('#40ffb0', '#ffb040', '#ff60c0')[int(z * 1.5) % 3], .75), 8, smooth=False)
    f = d - .73
    g.slab([(x - .24, .02), (x + .24, .02)] + [(x + .24 * math.cos(t * math.pi / 8), .42 + .24 * math.sin(t * math.pi / 8)) for t in range(9)], f, f + .10, flat('#0a0616'))
    g.ring(x, 0, .42, .24, .29, f - .03, f + .05, uv('#40ffb0'), 20, 0, math.pi)
    for s in (-1, 1):
        g.box(x + s * .265 - .025, x + s * .265 + .025, f - .03, f + .05, .02, .42, uv('#40ffb0'))
    g.ball(x + .08, f - .02, .085, .055, uv('#ffffff', 1.1), 10)
    for k, (a, b) in enumerate(((-.16, 1.40), (.16, 1.40))):          # two windows, the mill looks a little worried
        g.box(x + a - .09, x + a + .09, d - .60, d - .50, b, b + .20, uv('#ffe070', .9))
        g.box(x + a - .03 + (.03 if k else -.0), x + a + .03 + (.03 if k else 0), d - .612, d - .60, b + .02, b + .11, flat('#1a1030'))
    y0 = D(229)
    g.box(x - .34, x + .34, y0, f, 0, .025, uv('#208a58', .42))       # the last metre of green
    for s in (-1, 1):
        g.box(x + s * .36 - .03, x + s * .36 + .03, y0, f, 0, .09, m2)
    g.build()
    zz = 2.34
    with grab() as o:
        q = G('sails')
        yy = d - .72
        for k in range(4):
            a = k * math.pi / 2 + .5
            c, s = math.cos(a), math.sin(a)
            P = lambda e, n: (x + e * c - n * s, yy, zz + e * s + n * c)
            q.tube([P(.0, 0), P(1.16, 0)], .022, uv('#f0e8ff', .7), 6)
            col = uv(('#ff60c0', '#40e0ff', '#ffb040', '#60ffa0')[k], .8)
            for i in range(5):
                e = .26 + i * .18
                q.poly([P(e, .02), P(e + .145, .02), P(e + .145, .27), P(e, .27)], col)
            q.tube([P(.24, .28), P(1.14, .28)], .012, uv('#f0e8ff', .6), 5)
        q.ball(x, yy - .03, zz, .08, uv('#ffe070', 1.), 12)
        q.build()
    K.sprite('sails', 'spin', 48, SY(zz, d - .72), o, speed=16)
    with grab() as o:                                                 # one of the old ultraviolet tubes
        q = G('uv lamp')
        q.tube([(x - .62, -.42, 5.02), (x + .62, -.42, 5.02)], .035, emit('#9a50ff', 8, 2.6), 8)
        q.build()
        geo.light('AREA', (x, -.75, 4.8), 70, '#7a3cff', 1.3, (math.radians(-12), 0, 0), .2)
    K.flicker('uvlamp', (8, 96, 60, 226), o, 'buzz', every=[9, 26])
    q = G('uv holder')
    q.box(x - .70, x + .70, -.50, -.36, 5.08, 5.16, paint('#1a1434', .5, .2, .3))
    for s in (-1, 1):
        q.box(x + s * .64 - .02, x + s * .64 + .02, -.40, 0, 5.0, 5.10, paint('#1a1434', .5, .2, .3))
    q.build()
    put(words_png((('GLOW GOLF', BUN, 60, 42, '#7affc0'), ('9 HOLES. 8 FOUND.', BEBAS, 44, 98, '#ff9ae0')), '#1a1040', 330, 126, '#7a50e0'), 49, 86, 2.05, .78, .05, glow=.95)
    sf.note(K, 82, 178, 'HOLE 7:|BALL STILL|IN THERE', .56, bg='#d8c8f0', rot=.06, d=-.03, glow=.1)
    K.glow(48, 150, 44, '#8a50ff', .16, link='uvlamp')


def left(K):
    golf(K)
    sf.photo_booth(K, 122, c='#3a7a94', words='FOUR PHOTOS|ONE FACE EACH')
    sf.token_changer(K, 170)
    sf.neon_shape(K, 'coin', 170, 122, .72, name='coin')
    K.glow(170, 150, 24, '#ffd070', .10)


# ================================================================================================= x 200..420: scores, cabinet 3, old machines
def scores(K):
    sf.score_board(K, 200, 296, 74, 128, sticker=None)
    put(words_png((('LACEY', MARK, 62, 40, '#b0263a'), ('WAS ROBBED', MARK, 60, 100, '#b0263a')), '#ffe070', 300, 136), 224, 142, 1.12, .51, .06, rot=.05, glow=.3)
    K.glow(248, 100, 46, '#c89aff', .14)
    st = K.state == 'log_framed'
    with own(K, 41):
        if st:
            g = G('gold frame')
            x, z = X(313), Z(146, -.05)
            w, h = .62, .74
            for a, b, c, e in ((-w - .07, w + .07, h, h + .08), (-w - .07, w + .07, -h - .08, -h), (-w - .08, -w, -h, h), (w, w + .08, -h, h)):
                g.box(x + a, x + b, -.09, 0, z + c * .8, z + e * .8, flat('#e0b048', .3, .5, .6))
            g.build()
            put(words_png((('SERVICE LOG', BEBAS, 54, 34, '#b0263a'), ('3: STICK', MARK, 44, 84, '#28386a'), ('3: STICK', MARK, 44, 128, '#28386a'), ('FIXED!', MARK, 48, 178, '#1a7a4a')), '#f8f0d8', 230, 220), 313, 146, 1.22, 1.16, .05, glow=.42)
            with grab():
                geo.light('SPOT', (X(313), -.9, Z(108)), 30, '#ffd890', .1, (math.radians(38), 0, 0), spot=1.1)
        else:
            put(words_png((('SERVICE LOG', BEBAS, 54, 34, '#b0263a'), ('3: STICK', MARK, 44, 82, '#28386a'), ('3: STICK', MARK, 44, 126, '#28386a'), ('3: STICK!!', MARK, 50, 176, '#28386a')), '#eee6cc', 230, 220), 313, 146, 1.16, 1.10, .04, rot=.03, glow=.24)
            g = G('clip')
            g.box(X(313) - .12, X(313) + .12, -.07, -.03, Z(130), Z(130) + .10, steel())
            g.tube([(X(313) + .46, -.06, Z(132)), (X(313) + .52, -.07, Z(146)), (X(313) + .47, -.07, Z(154))], .008, flat('#d8d0e8'), 5)
            g.rod((X(313) + .47, -.07, Z(154)), (X(313) + .50, -.07, Z(162)), .016, flat('#e8c040'), 6)
            g.build()


def machines(K):
    sf.screen_wall(K, 334, 424, games=(0, 4, 5), name='games')
    for u, c, p in ((250, '#ff5ab0', 90), (380, '#58c8ff', 80), (715, '#60d0ff', 90), (60, '#50ffb0', 40)):        # what the screens throw on the carpet
        geo.light('AREA', (X(u), D(268), 1.5), p, c, 2.4, (math.radians(-14), 0, 0), 1.)


def dropped(K):
    """on the carpet: popcorn from the bar to the rocket, a strip of tickets that is 49,994 short, one token"""
    r = random.Random(12)
    g = G('dropped noink')
    for k in range(34):
        t = r.random()
        u, y = 575 + 150 * t + r.uniform(-9, 9), 268 + 18 * math.sin(t * 5) + r.uniform(-5, 5)
        for q in range(2):
            g.ball(X(u) + r.uniform(-.03, .03), D(y) + r.uniform(-.03, .03), .03, r.uniform(.022, .036), flat('#b8a88a', .9), 6)
    x, d = X(392), D(300)
    for k in range(6):
        a = .10 * math.sin(k * 1.1)
        g.poly([(x + k * .17, d + a, .006), (x + k * .17 + .155, d + a + .04, .006), (x + k * .17 + .155, d + a + .26, .006), (x + k * .17, d + a + .22, .006)], flat('#a8705a', .9))
    g.lathe([(.05, 0), (.05, .012), (0, .012)], X(196), D(262), .003, flat('#c8a040', .3, .5, .6), 12)
    g.build()
    geo.light('AREA', (X(500), D(300), 3.3), 170, '#ffb060', 5.0, (0, 0, 0), 5.)                      # the bear shines as far as this


# ================================================================================================= x 420..590: the bear, the bar
def bear(K):
    x, z = X(SUN_U), Z(SUN_Y)
    sf.prize_shelves(K, 425, 471, 72, 126, bear=None, sign='PRIZES', name='lava')
    sf.prize_shelves(K, 529, 575, 72, 126, bear=None, sign='WISHES', won='WON BY MO', name='lava2')
    g = G('big bear')
    zb = Z(126, -.6)
    sf._bear(g, x, -.12, zb, 2.12, '#c8823c', words='STILL HERE')
    g.box(x - .98, x + .98, -1.12, 0, zb - .10, zb, paint('#6a2a80', .4, .2, .3))
    g.box(x - .92, x + .92, -1.06, 0, zb - .34, zb - .10, paint('#4a1c62', .4, .2, .3))
    g.build()
    geo.card(words_png((('50,000 TICKETS', BUN, 60, 30, '#5a1040'),), '#ffd45a', 420, 60), x, zb - .22, 1.80, .24, y=-1.07, glow=.75, name='card sharp')
    g = G('sun flat')
    g.lathe([(0, -.03), (1.28, -.03), (1.34, 0)], x, 0, z, paint('#f0a83a', .7, .1, .3), 44, 'y')
    g.build()
    g = G('halo noink flat')                                          # painted rays behind the shelf
    for i in range(28):
        a = 2 * math.pi * (i + .5) / 28
        r0, r1 = 1.2, 3.15 if i % 2 else 2.75
        p = lambda r, t: (x + r * 1.12 * math.cos(t), -.004, z + r * .70 * math.sin(t))
        g.poly([p(r0, a - .065), p(r1, a - .045), p(r1, a + .045), p(r0, a + .065)][::-1], paint('#e8963a' if i % 2 else '#d86a4a', .7, .1, .3))
    g.build()
    geo.light('SPOT', (x, -2.9, z + 1.7), 430, '#ffc46a', .25, (math.radians(52), 0, 0), spot=1.15)
    geo.light('POINT', (x, -1.9, z + .2), 85, '#ffb860', .35)        # the sun of this system
    ne.word(K, 'STARLIGHT', 500, 24, .66, '#ff4ab0', BUN, face='#3a1040', out=.40, width=6.0, power=55, name='starlight')
    ne.word(K, 'ARCADE', 500, 44, .36, '#4ae0ff', BUN, face='#10304a', out=.40, width=3.6, power=26, name='arcade')
    K.glow(500, 98, 74, '#ffc878', .20)
    K.glow(500, 30, 80, '#ff5ab4', .14, link='starlight')


def snackbar(K):
    d = -.62
    x0, x1, zt = X(434), X(566), .94
    g = G('snack bar')
    g.box(x0, x1, d, 0, .08, zt - .05, paint('#5a2a7a', .4, .2, .4))
    g.box(x0 + .03, x1 - .03, d + .05, 0, 0, .08, flat('#100a20'))
    g.box(x0 - .04, x1 + .04, d - .05, 0, zt - .05, zt, steel())
    n = 6
    for k in range(n):
        a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
        g.box(a + .04, b - .04, d - .018, d, .14, zt - .12, paint('#44206a', .4, .2, .3))
        g.box(b - .14, b - .09, d - .04, d - .018, .52, .66, chrome())
    # soda tower with three taps
    a = X(487)
    g.box(a - .46, a + .46, -.44, -.10, zt, zt + .10, steel())
    g.box(a - .40, a + .40, -.36, -.12, zt + .10, zt + .80, paint('#d8306a', .3, .1, .2, coat=.4))
    for k, c in enumerate(('#ff9a30', '#8a4a2a', '#60d870')):
        q = a - .25 + k * .25
        g.box(q - .035, q + .035, -.44, -.36, zt + .32, zt + .40, chrome())
        g.tube([(q, -.42, zt + .40), (q, -.44, zt + .50)], .018, flat(c, .3), 7)
        if k != 1:
            g.lathe([(.05, 0), (.062, .15), (.052, .15), (.042, .01), (0, .01)], q, -.40, zt + .10, flat('#f4ece0', .5), 12)
    # rollers with hot dogs under glass
    a = X(520)
    g.box(a - .42, a + .42, -.50, -.10, zt, zt + .15, steel())
    for k in range(4):
        y = -.44 + k * .08
        g.tube([(a - .38, y, zt + .18), (a + .38, y, zt + .18)], .022, chrome(), 8)
        for j in (0, 1):
            if (k, j) != (1, 1):
                b = a - .19 + j * .36
                g.tube([(b - .15, y + .04, zt + .225), (b - .12, y + .04, zt + .23), (b + .12, y + .04, zt + .23), (b + .15, y + .04, zt + .225)], [.018, .034, .034, .018], paint('#b84a2a', .25, .1, .2), 8)
    for s in (-1, 1):
        g.box(a + s * .41 - .012, a + s * .41 + .012, -.50, -.10, zt + .15, zt + .52, chrome())
    g.box(a - .43, a + .43, -.50, -.10, zt + .52, zt + .56, paint('#d8306a', .3, .1, .2))
    g.box(a - .36, a + .36, -.32, -.28, zt + .49, zt + .52, emit('#ff9a40', 5, 2.6))
    # nachos, cups, a jar of pickles nobody ordered
    a = X(549)
    for k in range(3):
        g.lathe([(.055, 0), (.075, .16), (.065, .16), (.045, .01), (0, .01)], a - .20 + k * .0, -.26, zt + k * .05, flat('#f4f0e8', .5), 12)
    g.lathe([(.13, 0), (.14, .05), (.14, .24), (.09, .30), (.09, .33), (0, .33)], a + .18, -.28, zt, paint('#5a8a3a', .15, 0., .1, coat=.6), 16)
    g.lathe([(.10, 0), (.10, .05), (0, .05)], a + .18, -.28, zt + .33, flat('#e8c040', .4), 16)
    g.build()
    geo.light('AREA', (X(520), -.30, zt + .46), 10, '#ffa050', .6, (0, 0, 0), .2)
    sf.popcorn(K, 451, z=zt, name='popcorn')
    geo.card(words_png((('FIZZ', BUN, 90, 50, '#fff4d0'),), '#d8306a', 230, 100), X(487), zt + .62, .66, .28, y=-.372, glow=.5, name='card sharp')
    geo.card(words_png((('PICKLES', BEBAS, 46, 28, '#2a5a2a'), ('(WHY)', BEBAS, 40, 66, '#2a5a2a')), '#f4ecd0', 120, 90), X(549) + .18, zt + .14, .22, .16, y=-.425, glow=.3, name='card sharp')
    with grab() as o:                                                 # the menu is one long strip of light
        geo.card(words_png((('SODA * POPCORN * HOT DOGS * NACHOS', BUN, 60, 33, '#5a1040'),), '#ffe6a8', 1000, 66), X(500), Z(141, -.20), 4.5, .33, y=-.20, glow=1.0, name='card sharp')
        geo.light('AREA', (X(500), -.62, Z(138)), 60, '#ffd8a0', 4.2, (math.radians(-6), 0, 0), .25)
    g = G('menu box')
    g.box(X(434), X(566), -.19, 0, Z(141, -.19) - .20, Z(141, -.19) + .20, paint('#3a1a5a', .4, .1, .3))
    g.build()
    K.glow(500, 150, 54, '#ffd8a0', .13)


# ================================================================================================= x 590..800
def backroom(K, s):
    """the steel door, shut or ajar, and the room where the Mile's money is counted"""
    x0, x1 = X(642), X(683)
    W, H = x1 - x0, s.z1 if hasattr(s, 'z1') else 2.3
    H = Z(135)
    op = K.state == 'backroom'
    st = paint('#5c6480', .45, .45, .6, under='#8a90a0', metal=.3)
    g = G('steel door')
    h0 = len(g.v)
    d = .10
    g.box(x0 + .01, x1 - .01, d, d + .06, .02 if op else .05, H - .01, st)
    for z0, z1 in ((.12, .30), (H - .30, H - .12)):
        g.box(x0 + .07, x1 - .07, d - .012, d, z0, z1, paint('#4a5270', .45, .4, .6))
    g.box(x0 + .05, x1 - .05, d - .016, d, .32, .62, paint('#8a92a8', .4, .4, .5))         # kick plate, and it has been kicked
    r = random.Random(4)
    for k in range(7):
        a, z = r.uniform(x0 + .15, x1 - .3), r.uniform(.36, .56)
        g.box(a, a + r.uniform(.05, .16), d - .019, d - .016, z, z + .018, flat('#2a2438'))
    g.box(x1 - .24, x1 - .10, d - .05, d, .98, 1.18, chrome())
    g.tube([(x1 - .17, d - .05, 1.12), (x1 - .17, d - .11, 1.12), (x1 - .34, d - .11, 1.12)], .018, chrome(), 7)
    g.lathe([(.05, 0), (.05, -.02), (0, -.025)], x1 - .17, d, 1.36, brass(), 12, 'y')
    g.ring((x0 + x1) / 2, 0, 1.88, 0, .035, d - .012, d, brass(), 12)
    if op:                                                            # swung into the room on its left hinge
        g.turn(math.radians(74), x0 + .02, d + .05, h0)
    g.build()
    if not op:
        geo.card(words_png((('EMPLOYEES', BUN, 60, 38, '#fff4e0'), ('ONLY', BUN, 66, 100, '#fff4e0')), '#b8263a', 300, 138, '#fff4e0'), (x0 + x1) / 2, 1.58, 1.16, .53, y=d - .02, glow=.32, name='card sharp')
        with grab() as o:                                             # somebody is in there
            g = G('strip flat noink')
            g.box(x0 + .03, x1 - .03, d + .03, d + .05, .004, .05, emit('#7affa0', 6, 3.))
            g.build()
            geo.light('AREA', ((x0 + x1) / 2, d - .10, .06), 9, '#60ff98', W * .9, (math.radians(70), 0, 0), .05)
        K.flicker('underdoor', (636, 690, 188, 212), o, 'slow', every=[6, 15])
        return
    b = s.y1 if hasattr(s, 'y1') else 2.8
    xm = (x0 + x1) / 2
    geo.light('AREA', (xm + .2, 1.2, 2.5), 34, '#a8ffb8', .8, (0, 0, 0), .8)
    g = G('counting room')
    t = 1.15                                                          # table with money
    g.box(x0 + .1, x1 + 1.2, t, t + .75, .70, .76, wood('#8a5a3a'))
    for a in (x0 + .35, x1 - .10):
        g.box(a, a + .06, t + .04, t + .10, 0, .70, iron())
    g.box(x0 + .1, x1 + 1.2, t + .05, t + .70, .755, .762, flat('#2f7a52', .9))
    for k, (a, n) in enumerate(((.46, 5), (.60, 8), (.74, 3), (.88, 6))):             # towers of coins
        g.lathe([(.045, 0), (.045, n * .026), (0, n * .026)], x0 + a, t + .16, .762, flat('#e8bc50', .3, .5, .6), 12)
    for k in range(3):
        g.box(x0 + 1.02, x0 + 1.24, t + .12, t + .28, .765 + k * .05, .81 + k * .05, flat(('#7ab07a', '#8ac088')[k % 2], .8))
        g.box(x0 + 1.10, x0 + 1.15, t + .115, t + .12, .765 + k * .05, .81 + k * .05, flat('#f0e8d0', .8))
    g.box(x0 + .55, x0 + .85, t + .34, t + .62, .762, .92, paint('#c8c0a8', .4, .2, .4))                    # adding machine and its paper tongue
    for p in ([(.64, .33, .86), (.76, .33, .86), (.76, .02, .77), (.64, .02, .77)], [(.64, -.004, .77), (.76, -.004, .77), (.76, -.004, .40), (.64, -.004, .40)]):
        g.poly([(x0 + a, t + q, z) for a, q, z in p][::-1], flat('#fff8e8', .8))
    for k, (a, z, w, h) in enumerate(((x0 + .30, .0, .95, .98), (x0 + .34, .98, .92, .80))):                 # Sparky's boxes
        g.box(a, a + w, b - .75, b - .15, z, z + h - .01, flat('#c89858', .8))
        g.box(a + w * .46, a + w * .54, b - .756, b - .75, z, z + h - .01, flat('#e8d8a8', .5))
    g.box(x1 - .22, x1 + .4, b - .28, b - .02, 1.50, 1.54, wood('#6a4a34'))                                  # ledgers, and the gap where one stood
    for k, c in enumerate(('#7a2a34', '#2a4a6a', None, '#7a2a34')):
        if c:
            g.box(x1 - .20 + k * .085, x1 - .13 + k * .085, b - .26, b - .06, 1.54, 1.84, flat(c, .7))
    g.build()
    geo.card(words_png((("SPARKY'S", SLAB, 60, 36, '#b0262e'), ('RADIO TUBES', BEBAS, 46, 88, '#2a2434')), '#f4e8c8', 260, 118), x0 + .80, 1.385, .80, .36, y=b - .765, glow=.12, name='card sharp')
    geo.card(words_png((('HOLD FOR', MARK, 50, 30, '#1a2a6a'), ('NAVARRO', MARK, 56, 84, '#1a2a6a')), '#ffe070', 220, 116), x0 + .82, 1.055, .56, .27, y=b - .77, rot=.05, glow=.12, name='card sharp')
    geo.light('AREA', (xm, -.25, 1.5), 24, '#90ffb0', 1.2, (math.radians(-55), 0, 0), .8)                    # green light on the carpet
    K.glow(664, 176, 26, '#90ffb0', .18, requires='arcade_backroom')


def right(K, s):
    sf.claw_machine(K, 608)
    K.glow(608, 170, 26, '#a080ff', .14)
    with own(K, 51):
        backroom(K, s)
    g = G('camera')                                                   # it looks at the till, not at the door
    x, z = X(700), Z(126)
    g.box(x - .05, x + .05, -.30, 0, z + .12, z + .16, iron())
    g.box(x - .30, x + .12, -.42, -.24, z - .02, z + .14, paint('#c8ccd8', .4, .2, .4))
    g.lathe([(.05, 0), (.05, .01), (0, .01)], x - .31, -.33, z + .06, flat('#101018', .1), 10)
    g.build()
    with grab() as o:
        g = G('camera lamp')
        g.ball(x - .22, -.43, z + .10, .022, emit('#ff3030', 6, 3.5), 8)
        g.build()
    K.flicker('reclamp', (688, 700, 118, 128), o, 'blink', period=1.6, duty=.5)
    sf.neon_shape(K, 'joystick', 716, 146, .84, name='stick')
    put(words_png((("DON'T KICK IT.", MARK, 60, 44, '#b0263a'), ('IT KICKS BACK.', MARK, 60, 106, '#28386a')), '#f0e6c8', 340, 150), 744, 140, 1.25, .55, .03, rot=-.04, glow=.2)
    rocket(K)


def rocket(K):
    """a tin rocket for children, one coin a flight"""
    u, d = 775, D(222) + .45
    x = X(u)
    g = G('rocket stand')
    g.box(x - .62, x + .62, d - .36, d + .36, 0, .16, paint('#e0a030', .4, .4, .5))
    g.box(x - .58, x + .58, d - .372, d - .36, .03, .13, paint('#b02a4a', .4, .3, .4))
    g.lathe([(.10, 0), (.10, .10), (.05, .12), (.05, .55)], x, d, .16, steel(), 12)
    g.box(x - .66, x - .44, d + .02, d + .30, .16, 1.12, paint('#3a5ab8', .4, .3, .4))
    g.box(x - .60, x - .50, d + .005, d + .02, .84, .98, chrome())
    g.build()
    geo.card(words_png((('TO THE MOON', BUN, 60, 34, '#fff0c0'), ('(ALMOST)', BUN, 46, 88, '#8af0ff')), '#2a1a68', 330, 118, '#ff8ad0'), X(771), Z(119, -.05), 1.42, .51, y=-.05, glow=.8, name='card sharp')
    with grab() as o:
        q = G('rocket')
        a = math.radians(38)
        c, s = math.cos(a), math.sin(a)
        P = lambda e, n, y=0.: (x + e * c - n * s, d + y, .95 + e * s + n * c)
        red, cr = paint('#e04038', .3, .3, .3, coat=.4), paint('#f4e6c8', .3, .3, .3, coat=.4)
        q.tube([P(-.62, 0), P(-.50, 0), P(-.20, 0), P(.22, 0), P(.50, 0)], [.15, .22, .285, .285, .22], cr, 22)
        q.tube([P(.50, 0), P(.68, 0), P(.82, 0), P(.92, 0)], [.222, .15, .08, .012], red, 22)
        q.tube([P(-.04, 0), P(.06, 0)], .292, red, 22)
        q.tube([P(-.74, 0), P(-.62, 0)], [.17, .12], steel(), 16)
        for n in (-1, 1):
            f = [P(-.30, n * .24), P(-.58, n * .16), P(-.84, n * .46), P(-.66, n * .50)]
            q.slab([(p[0], p[2]) for p in (f if n < 0 else f[::-1])], d - .03, d + .03, red)
        q.ball(*P(.28, .0, -.265), .10, flat('#6ad8ff', .15), 14, ry=.04)
        k = P(-.16, .30)                                              # its pilot: a small bear who could not pay 50,000 either
        fur = cloth('#c88a4a')
        q.ball(k[0], k[1], k[2] + .06, .15, fur, 12)
        q.ball(k[0] + .03, k[1] - .02, k[2] + .27, .13, fur, 14)
        for n in (-1, 1):
            q.ball(k[0] + .03 + n * .10, k[1], k[2] + .38, .045, fur, 9)
            q.ball(k[0] + .03 + n * .045, k[1] - .14, k[2] + .30, .016, flat('#1a1020'), 7)
        q.ball(k[0] + .03, k[1] - .14, k[2] + .245, .04, flat('#f0d0a0'), 9)
        q.build()
    K.sprite('rocketride', 'sway', u, SY(.62, d), o, amp=3.2, speed=1.5)
    geo.light('AREA', (x - .3, d - 1.3, 2.4), 46, '#ffb8d8', .7, (math.radians(38), 0, 0), .5)
    K.glow(775, 160, 30, '#ff9ad0', .12)


# ================================================================================================= nearer than everybody
def front(K):
    d = D(396)
    with grab() as o:                                                 # the tops of two machines, seen from behind
        g = G('fg cabinet')
        for u, h, c in ((622, 1.18, '#1a1236'), (649, 1.34, '#20163e')):
            x = X(u)
            g.box(x - .46, x + .46, d, d + .7, 0, h, flat(c, .6))
            g.box(x - .48, x + .48, d + .62, d + .66, h, h + .03, emit('#ff5ab0' if u < 630 else '#4ad8ff', 2, 1.6))
            for k in range(4):
                g.box(x - .26, x + .26, d - .01, d, h - .32 + k * .05, h - .30 + k * .05, flat('#0a0618'))
        g.lathe([(.09, 0), (.12, .26), (.10, .26), (.08, .02), (0, .02)], X(626), d + .3, 1.18, flat('#d8d0e8', .5), 14)
        g.tube([(X(626), d + .3, 1.3), (X(628), d + .3, 1.62)], .014, flat('#ff6a8a', .5), 6)
        g.build()
    K.front('machines', [(636, 396)], o, parallax=1.2, soft=.4)


def build(K):
    with own(K, 1):
        s = shell(K)
    with own(K, 2):
        heavens(K)
        moonscape(K)
    with own(K, 3):
        left(K)
    with own(K, 4):
        scores(K)
        machines(K)
        dropped(K)
    with own(K, 5):
        bear(K)
        snackbar(K)
    with own(K, 6):
        right(K, s)
    with own(K, 7):
        front(K)
    K.add_ambient('dust_motes', 430, 120, w=150, h=120, rate=1.0)
