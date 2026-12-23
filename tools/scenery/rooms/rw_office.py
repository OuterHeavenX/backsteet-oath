"""Holding Office: the plan, the boy, the door. Three lights tell the room from left to right: a cold green tube over the plan that empties
Kettle Street, one warm bulb in a cage of wired glass where they kept Eli, and red light behind the door to Rook.

Light: strip lights gone sour, green white from above, weak along the wall; the cell glows like the only lived-in room of the whole
warehouse; the east end is almost dark so that the red pane draws the eye (and the player) on.

Stories, from left to right
* RIVERVIEW LOFTS, PHASE 2: five houses crossed out, the diner still has a question mark. Under it the white towers, and between them one small
  brick house that nobody dared to take off the model.
* Eli's poster hangs here too. It is the dart board. All darts but one have missed.
* The keys of every house they have bought; the hook of 37 is empty (WON'T SELL). The street signs of torn-down blocks hang on shields like antlers.
* The cell: three locks and a chair for one thin boy. He has kept count on the wall, drawn himself a window with a sun, and begun a letter in
  chalk: DEAR NICO, THE FOOD IS BAD. COME ANYWAY. Under the blanket sleeps a mop: he got as far as the guards' desk.
* TONIGHT: two men watch the kid, Otis watches the men, nobody watches the door. The safe wears its own combination.
* Over the bench by Rook's door the junior league of long ago, with its own little lamp. He never took that one down."""
import math
import random

from PIL import Image, ImageDraw

from district import warehouse
from kit import art2d
from kit import inside as ins
from kit import shopfit as sf
from kit import street as st
from kit import works as wk
from kit.arch import *
from scn import geo, rig
from scn.all import *
from scn.shade import Sh, cached

FOOT = 214.
PREVIEW = ['nico', 'grays_brawler', 'mara', 'eli', 'grays_heavy']
SAFE = (758, 826, 132, 240)
STATES = dict(
    after=dict(region=(372, 688, 114, 388), requires='found_eli'),                 # the cell stands open, the cot is empty, the mop is found out
    safe_open=dict(region=SAFE, requires='found_eli'),                             # "help me crack it"
    floor_open=dict(region=(842, 960, 84, 388), requires='found_eli'),             # the way to the main floor is free
    eli_gone_a=dict(region=(192, 223, 116, 160), requires='boss_rook'),            # Eli is home: only the darts are left
)
LAYERS = []
LOOK = dict(exposure=1.18, white=5.8, sat=1.10, contrast=1.10, lift='#060d10', gain='#f6fff8', shadow_tint='#16444c', light_tint='#e6ffd0', tint=.12, bloom=.48, ink='#0a1214')
META = dict(warehouse.META, cast_shadow=dict(dir=[0., .2], alpha=.10), rim=dict(color='#c8ffe0', dir=[.1, 1.], strength=.36), clouds=None, ambient='#dcf4e8',
            grade=dict(lift='#080f0e', gain='#f2fff4', saturation=1., contrast=1.04, vignette=.22))
LIGHTMAP = dict(level=.86, floor=.58, tint=(.98, 1.02, .99))
SLAB, CAPS, HAND = 'AlfaSlabOne-Regular.ttf', 'BebasNeue-Regular.ttf', 'PermanentMarker-Regular.ttf'
INK, RED, SLATE = '#1c1f24', '#b8322a', '#56616a'
WARM = '#ffc27a'
BAYS = ((372, 432), (494, 580), (586, 672))                                        # panes of the cell
DOOR = (442, 484)


class own:
    """a part with its own dice, so that a story state cannot shift what is built after it"""
    def __init__(s, K, seed):
        s.K, s.seed = K, seed

    def __enter__(s):
        s.old, s.K.rng = s.K.rng, random.Random(s.seed)
        return s.K.rng

    def __exit__(s, *a):
        s.K.rng = s.old


def light(K):
    ins.light(K, 'cool', floor=.86, wall=.55, high=.5, sky=.85, pools=[(110, .55), (290, .45), (560, .25), (790, .40)])
    geo.light('AREA', (X(936), -2.4, 2.6), 130, '#ff5a40', 1.6, (math.radians(20), 0, 0), 1.2)      # what the red room does to the last metres of floor


# ================================================================================================= pictures
@art2d.cached
def note(rows, bg='#f0ead8', w=200, h=140, border=None):
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=max(3, w // 60))
    for t, f, s, y, c in rows:
        d.text((w / 2, y), t, font=art2d.fit(d, t, f, w - 24, s), fill=c, anchor='mm')
    return im


@art2d.cached
def chalk_wall(w=560, h=300, seed=4):
    """the letter he could not post"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d, r = ImageDraw.Draw(im), random.Random(seed)
    for t, s, x, y in (('DEAR NICO,', 74, 20, 50), ('THE FOOD IS BAD.', 58, 34, 132), ('COME ANYWAY.', 66, 34, 214)):
        for _ in range(2):
            d.text((x + r.uniform(-1, 1), y + r.uniform(-1, 1)), t, font=art2d.font(HAND, s), fill=(255, 252, 238, 255), anchor='lm')
    d.line((36, 262, 250, 256), fill=(248, 244, 226, 150), width=6)
    px = im.load()
    for _ in range(w * h // 60):
        x, y = r.randrange(w), r.randrange(h)
        if px[x, y][3]:
            px[x, y] = px[x, y][:3] + (120,)
    return im


@art2d.cached
def tallies(w=260, h=150, seed=9):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d, r = ImageDraw.Draw(im), random.Random(seed)
    c = (246, 240, 220, 235)
    for g_, n in ((0, 5), (1, 5), (2, 3)):
        x = 16 + g_ * 84
        for i in range(min(n, 4)):
            q = x + i * 16 + r.uniform(-2, 2)
            d.line((q, 30 + r.uniform(-6, 6), q + r.uniform(-4, 4), 112 + r.uniform(-6, 6)), fill=c, width=7)
        if n == 5:
            d.line((x - 10, 100, x + 60, 42), fill=c, width=7)
    return im


@art2d.cached
def sunwindow(w=360, h=380, seed=6):
    """a window, drawn: sash, curtains, a sun with a face, the roofs of Kettle Street and the spoon on the diner"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d, r = ImageDraw.Draw(im), random.Random(seed)
    W, Y, B, R_ = (250, 246, 232, 255), (255, 206, 84, 255), (132, 196, 224, 255), (226, 110, 88, 255)

    def ln(p, c, k=9):
        for _ in range(2):
            d.line([(x + r.uniform(-2, 2), y + r.uniform(-2, 2)) for x, y in p], fill=c, width=k, joint='curve')
    for i in range(20):                                                             # sky, scribbled
        y = 50 + i * 11
        ln([(50, y + r.uniform(-6, 6)), (310, y - 16 + r.uniform(-6, 6))], B[:3] + (150,), 7)
    d.ellipse((186, 62, 270, 146), fill=Y)
    for i in range(12):
        a = i * math.tau / 12
        ln([(228 + 52 * math.cos(a), 104 + 52 * math.sin(a)), (228 + 74 * math.cos(a), 104 + 74 * math.sin(a))], Y, 8)
    d.ellipse((208, 90, 218, 102), fill=(90, 60, 30, 255)), d.ellipse((238, 90, 248, 102), fill=(90, 60, 30, 255))
    d.arc((206, 92, 250, 128), 15, 165, fill=(90, 60, 30, 255), width=6)
    x = 46
    for i, (hw, top) in enumerate(((56, 214), (48, 236), (72, 252), (54, 206), (38, 230))):    # the street
        ln([(x, 318), (x, top), (x + hw, top), (x + hw, 318)], R_ if i != 2 else W, 8)
        for q in range(2):
            d.rectangle((x + 10 + q * hw * .45, top + 18, x + 20 + q * hw * .45, top + 34), fill=Y)
        x += hw
    ln([(20, 30), (340, 24), (336, 330), (24, 334), (20, 30)], W, 12)
    ln([(181, 28), (181, 330)], W, 9)
    ln([(22, 176), (338, 172)], W, 9)
    ln([(6, 346), (354, 342)], W, 14)
    ln([(26, 34), (70, 60), (52, 130), (28, 172)], R_, 10), ln([(334, 30), (292, 58), (310, 128), (334, 170)], R_, 10)
    return im


@art2d.cached
def darted(src, w=200, h=280):
    im = Image.open(src).convert('RGBA').resize((w, h))
    d, r = ImageDraw.Draw(im), random.Random(3)
    for _ in range(11):
        x, y = r.uniform(20, 180), r.uniform(20, 262)
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill='#3a3430')
    return im


@art2d.cached
def oldpatch(w=240, h=320):
    """where a poster hung for weeks: paler paint, four corners of tape, holes all around"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d, r = ImageDraw.Draw(im), random.Random(3)
    d.rectangle((20, 20, 220, 300), fill=(158, 172, 146, 255))
    for x, y in ((26, 26), (212, 26), (26, 294), (212, 294)):
        d.polygon([(x - 18, y - 6), (x + 14, y - 16), (x + 18, y + 4), (x - 14, y + 14)], fill=(232, 220, 170, 230))
    for _ in range(22):
        x, y = r.uniform(4, 236), r.uniform(4, 316)
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill='#2c302c')
    return im


def hang(path, u, y, w, h, d=-.02, rot=0., name='card sharp', **k):
    return card(path, X(u), Z(y, d), w, h, y=d, rot=rot, name=name, **k)


# ================================================================================================= the cell
def cell_room(K):
    """the room behind the panes: bare concrete, one bulb, and what a boy of nineteen makes of it"""
    g, x0, x1, B = G('cell'), X(364), X(682), 3.0
    top = Z(100) - .30
    g.box(x0, x1, B, B + .05, 0, top + .4, stucco('#b49a7c', .7, .5, '#96826a', .3))
    g.box(x0 - .05, x0, .16, B, 0, top + .4, flat('#7c7864')), g.box(x1, x1 + .05, .16, B, 0, top + .4, flat('#7c7864'))
    g.box(x0, x1, .16, B, -.05, .012, concrete('#7a7464', .6, 0))
    g.box(x0, x1, .16, B, top + .3, top + .35, flat('#5a584e'))
    g.tube([(x0, 2.9, 2.62), (X(568), 2.9, 2.62), (X(576), 2.9, 2.50), (X(576), 2.9, 0)], .05, paint('#7c8a80', .5, .5, .7), 10)
    # the guards' corner behind the blind: what they took from him, with tags on it
    x = X(402)
    g.box(X(372), X(432), 2.4, 2.95, 1.02, 1.06, wk.struct('#5a6a60', .3))
    for a in (374, 430):
        g.box(X(a) - .02, X(a) + .02, 2.42, 2.93, 0, 2.3, wk.struct('#5a6a60', .3))
    m, bl = paint('#c8402e', .35, .3, .3), rubber()
    for s in (-.50, .50):                                                           # his bicycle
        g.ring(x + s, 0, 1.44, .30, .34, 2.34, 2.38, bl, 26)
        for q in range(8):
            a = q * math.pi / 8
            g.rod((x + s - .3 * math.cos(a), 2.36, 1.44 - .3 * math.sin(a)), (x + s + .3 * math.cos(a), 2.36, 1.44 + .3 * math.sin(a)), .005, steel(), 4)
    P = dict(r=(x - .50, 2.36, 1.44), b=(x - .06, 2.36, 1.42), s=(x - .20, 2.36, 1.92), h=(x + .32, 2.36, 1.94), f=(x + .50, 2.36, 1.44))
    for a, b in ('rb', 'bs', 'rs', 'sh', 'bh', 'hf'):
        g.rod(P[a], P[b], .022, m, 7)
    g.rod(P['s'], (x - .23, 2.36, 2.02), .015, steel(), 6), g.box(x - .36, x - .10, 2.31, 2.41, 2.02, 2.06, bl)
    g.tube([(x + .32, 2.36, 1.94), (x + .30, 2.36, 2.08), (x + .44, 2.32, 2.10), (x + .50, 2.30, 2.00)], .015, steel(), 6)
    g.box(x - .55, x - .10, 2.45, 2.8, .30, .62, cloth('#6a5a3a')), g.box(x + .1, x + .5, 2.45, 2.8, .30, .55, wood('#8a6a44'))
    g.box(X(374), X(430), 2.42, 2.93, .26, .30, wk.struct('#5a6a60', .3))
    # a crate for a bedside table: tin plate, mug, letters
    c = X(566)
    g.box(c - .24, c + .24, 2.05, 2.5, 0, .50, wood('#9a7a4c', .6, .7, .7))
    g.lathe([(0, 0), (.12, .005), (.16, .03), (.15, .035), (0, .012)], c - .06, 2.2, .50, steel(), 18)
    g.lathe([(.05, 0), (.055, .10), (.045, .10), (.042, .02), (0, .02)], c + .14, 2.15, .50, paint('#e4e6da', .3, .6, .3), 14)
    for i in range(4):
        g.rbox(c - .02 + .01 * i, 2.40, .50 + .022 * i, .24, .15, .018, .1 * (i % 2) - .05, flat('#ece4cc'))
    g.lathe([(.13, 0), (.17, .30), (.155, .30), (.12, .02), (0, .02)], X(508), 2.5, 0, galv(), 18)       # the bucket. It is what you think
    g.build()
    hang(chalk_wall(), 530, 143, 2.45, 1.31, B - .012, .015, rough=.95, glow=.34)
    hang(tallies(), 604, 150, .92, .53, B - .012, -.03, rough=.95, glow=.2)
    hang(sunwindow(), 644, 141, 1.30, 1.37, B - .012, .02, rough=.95, glow=.10)
    # the light
    geo.light('AREA', (X(530), 1.5, top + .1), 170, '#ffc486', 5.5, (0, 0, 0), 1.4)
    geo.light('AREA', (X(550), .30, top - .2), 120, '#ffcf98', 5.5, (math.radians(62), 0, 0), .4)
    z = Z(122, 1.5)
    with grab() as o:
        q = G('cell bulb')
        q.rod((X(612), 1.5, top + .3), (X(612), 1.5, z + .10), .010, rubber(), 5)
        q.lathe([(.030, .02), (.036, .12), (0, .13)], X(612), 1.5, z, brass(), 10)
        q.ball(X(612), 1.5, z - .03, .062, emit('#fff0c0', 14, 4.), 12)
        q.build()
    K.sprite('cellbulb', 'sway', 612, SY(top + .3, 1.5), o, amp=2.6, speed=.55)
    geo.light('POINT', (X(612), 1.42, z - .10), 230, '#ffb264', .07)
    K.glow(612, 136, 74, WARM, .16)


def cot(K, slept):
    g, x0, x1, y0, y1, z = G('cot'), X(594), X(662), 1.75, 2.60, .50
    gray, sheet = cloth('#5f7480'), cloth('#ddd8c4')
    for x in (x0 + .05, (x0 + x1) / 2, x1 - .05):
        g.rod((x - .20, y0, 0), (x + .20, y0, z), .022, wood('#a88a5a'), 6), g.rod((x + .20, y0 + .02, 0), (x - .20, y0 + .02, z), .022, wood('#a88a5a'), 6)
    g.box(x0, x1, y0, y1, z, z + .05, cloth('#8a8a5c'))
    g.box(x1 - .46, x1 - .05, y0 + .16, y1 - .12, z + .05, z + .20, sheet)            # pillow
    r = random.Random(4)
    mop = lambda u, v: [g.tube([(X(u), v + .02 * k, z + .24), (X(u) + .10 + .03 * (k % 3), v - .10 + .05 * k, z + .26 - .02 * (k % 2)), (X(u) + .20 + .04 * (k % 2), v - .16 + .06 * k, z + .13)], .022, cloth('#cfc4a4'), 5) for k in range(7)]
    if slept:
        def f(u, v):                                                                # a sleeper, of sorts
            b = .27 * math.exp(-((v - .5) / .28) ** 2) * (.55 + .45 * math.sin(u * 7.5 + .6) ** 2) * min(1, u * 6) * min(1, (1 - u) * 9 + .5)
            hang_ = -.24 * (1 - min(1., v / .10))
            return (x0 + .02 + (x1 - x0 - .42) * u, y0 - .03 + (y1 - y0 - .02) * v, z + .07 + b + hang_)
        g.sheet(f, 40, 26, gray)
        for v in (.30, .36):
            g.sheet(lambda a, b, v=v: tuple(p + q for p, q in zip(f(v + .035 * a, b), (0, -.004, .007))), 2, 26, cloth('#c8a24a'))
        mop(651, 2.10)
    else:
        def f(u, v):                                                                # thrown back over the foot end, down to the floor
            a = x0 - .10 + .85 * u
            return (a, y0 - .06 + (y1 - y0) * v, z + .09 + .10 * abs(math.sin(u * 8 + v * 5)) - (.42 * max(0., 1 - v / .16)))
        g.sheet(f, 26, 22, gray)
        g.lathe([(0, 0), (.13, .02), (.15, .30), (.13, .58), (0, .60)], X(622), 2.15, z + .18, sheet, 14, 'x')      # a second pillow played the belly
        g.rod((X(612), 1.92, z + .20), (X(650), 2.04, z + .22), .018, wood('#b0905a'), 6)
        mop(649, 2.04)
        g.rbox(X(607), 2.02, z + .22, .3, .28, .03, .2, wood('#a87c4c'))
    g.build()


def leaf_steel(g, W, h, m):
    """a steel door leaf from its hinge at x 0, front at y 0"""
    g.box(0, W, 0, .06, .02, .30, m), g.box(0, W, 0, .06, .30, 1.18, m), g.box(0, W, 0, .06, h - .16, h, m)
    g.box(0, .22, 0, .06, 1.18, h - .16, m), g.box(W - .22, W, 0, .06, 1.18, h - .16, m)
    for a, b, c, e in ((.07, W - .07, .10, .52), (.07, W - .07, .62, 1.06)):
        g.box(a, b, -.010, 0, c, e, m)
    g.box(.22, W - .22, .02, .03, 1.18, h - .16, glass('#d8e8dc', .06, .05, .14))
    for k in range(1, 9):
        q = .22 + (W - .44) * k / 9
        g.box(q - .003, q + .003, .012, .016, 1.18, h - .16, flat('#66706c'))
    for k in range(1, 7):
        q = 1.18 + (h - 1.34) * k / 7
        g.box(.22, W - .22, .010, .014, q - .003, q + .003, flat('#66706c'))


def cell_door(K, open_):
    u0, u1 = DOOR
    x0, x1, h = X(u0), X(u1), Z(152)
    W, m = x1 - x0, paint('#6c7a5e', .45, .5, .6, under='#8a8070')
    g = G('cell door')
    if open_:
        leaf_steel(g, W - .02, h - .02, m)
        g.build([(x0 + .02, .20, 0, math.radians(72), 1.)])
    else:
        leaf_steel(g, W - .02, h - .02, m)
        g.build([(x0 + .01, .05, 0, 0., 1.)])
    g = G('locks')
    bz, bar = [1.74, 1.12, .56], steel()
    for i, z in enumerate(bz):                                                      # one for the boy, one for his friends, one because Rook said three
        c = brass() if i != 1 else paint('#b8322a', .3, .3, .3)
        lx = x1 + .02
        g.box(lx - .02, lx + .20, -.045, -.015, z - .045, z + .045, bar)
        if not open_:
            g.box(lx - .22, lx - .02, -.020, .045, z - .035, z + .035, bar)
        dz = -.12 if not open_ else -.16
        g.ring(lx + .08, 0, z + dz + .06, .042, .062, -.075, -.055, bar, 16)
        g.box(lx + .01, lx + .15, -.10, -.035, z + dz - .10, z + dz + .04, c)
        g.box(lx + .07, lx + .09, -.104, -.10, z + dz - .06, z + dz - .01, flat('#1c1a1c'))
    # the chair
    s0, cm, cs = len(g.v), paint('#7a4a30', .5, .4, .4), wood('#8a5c38')
    if not open_:
        cx, tilt = X(462), .26
        def P(x, y, z):                                                             # chair coordinates, leant back so that its rail sits under the handle
            return (cx + x, -.34 + y * math.cos(tilt) + z * math.sin(tilt) - .12, max(.012, .03 + z * math.cos(tilt) - y * math.sin(tilt)))
    else:
        cx = X(478)
        def P(x, y, z):                                                             # on its side
            return (cx - .30 + z * .98, -.30 + y * .8, .035 + (x + .20) * .98)
    for x in (-.19, .19):
        g.rod(P(x, .17, 0), P(x, .19, .95), .022, cm, 7), g.rod(P(x, -.18, 0), P(x, -.17, .46), .022, cm, 7)
        g.rod(P(x, -.17, .22), P(x, .17, .22), .014, cm, 6)
    for z in (.62, .78, .92):
        g.rod(P(-.19, .185, z), P(.19, .185, z), .026, cs, 7)
    v = [P(-.22, -.21, .46), P(.22, -.21, .46), P(.22, .20, .46), P(-.22, .20, .46)]
    w = [P(-.22, -.21, .50), P(.22, -.21, .50), P(.22, .20, .50), P(-.22, .20, .50)]
    g.poly(w, cs), g.poly(v[::-1], cs)
    for i in range(4):
        j = (i + 1) % 4
        g.poly([v[i], v[j], w[j], w[i]], cs)
    if not open_:
        g.rod((x0 + .16, -.09, 1.09), (x0 + .60, -.09, 1.09), .022, chrome(), 8)      # the handle it holds shut
        for q in (.18, .58):
            g.rod((x0 + q, -.09, 1.09), (x0 + q, .06, 1.09), .018, steel(), 6)
    g.build()
    if open_:
        a = (X(463), 1.2, 2.5)                                                       # the warm light gets out as well
        o = geo.light('SPOT', a, 190, WARM, .35, spot=80)
        geo.aim(o, (X(468), D(262), 0.))
        K.glow(464, 214, 60, WARM, .14)


def partition(K, r):
    """frame, panes and sign of the cell; the panes themselves are holes of the wall"""
    open_ = K.state == 'after'
    fr = wk.struct('#3e5250', .35)
    for u0, u1 in BAYS:
        r.hole(u0, u1, 104, 197, casing=.10)
    r.hole(DOOR[0], DOOR[1], 104, None, casing=.10)
    g = G('partition')
    x0, x1 = X(366), X(678)
    g.box(x0, x1, -.10, .10, Z(104), Z(104) + .13, fr), g.box(x0, X(436), -.12, .10, Z(197) - .10, Z(197), fr), g.box(X(490), x1, -.12, .10, Z(197) - .10, Z(197), fr)
    for u in (369, 436, 490, 583, 675):
        g.box(X(u) - .10, X(u) + .10, -.09, .10, 0, Z(104), fr)
    zt = Z(152)
    for (a, b), t in zip(BAYS + (DOOR,), (0, 1, 1, 1)):                              # transom bars, then the wired glass
        if t:
            y = 118 if b != DOOR[1] else 152
            g.box(X(a), X(b), -.06, .08, Z(y), Z(y) + .08, fr)
        xa, xb, za, zb = X(a), X(b), (Z(197) if b != DOOR[1] else zt + .08), Z(104)
        gl = G('wire noink')
        broken = a == 494
        if not broken:
            gl.quad(xa, xb, za, zb, .03, glass('#eef4ea', .05, .04, .06))
        else:                                                                       # somebody threw a boot
            hx, hz = X(520), Z(178)
            pts = [(hx + (.34 + .12 * (k % 2) + .05 * math.sin(k * 2.1)) * math.cos(k * math.tau / 11), hz + (.26 + .10 * (k % 2)) * math.sin(k * math.tau / 11)) for k in range(11)]
            m = glass('#eef4ea', .05, .04, .06)
            rim = [(xb, zb), (xa, zb), (xa, za), (xb, za)]
            ang = lambda p: math.atan2(p[1] - hz, p[0] - hx) % math.tau
            al = sorted([(ang(p), p, 0) for p in rim] + [(ang(p), p, 1) for p in pts])
            outer = lambda t: min(((xb - hx) / math.cos(t) if math.cos(t) > 1e-6 else (xa - hx) / math.cos(t) if math.cos(t) < -1e-6 else 99), ((zb - hz) / math.sin(t) if math.sin(t) > 1e-6 else (za - hz) / math.sin(t) if math.sin(t) < -1e-6 else 99))
            def inner(t):
                q = [(ang(p), p) for p in pts]
                q.sort()
                q = [(q[-1][0] - math.tau, q[-1][1])] + q + [(q[0][0] + math.tau, q[0][1])]
                for (a0, p0), (a1, p1) in zip(q, q[1:]):
                    if a0 <= t <= a1:
                        e = (t - a0) / max(1e-6, a1 - a0)
                        return (p0[0] + (p1[0] - p0[0]) * e, p0[1] + (p1[1] - p0[1]) * e)
                return pts[0]
            ts = [q[0] for q in al] + [al[0][0] + math.tau]
            for t0, t1 in zip(ts, ts[1:]):
                if t1 - t0 > 1e-4:
                    e0, e1 = outer(t0 % math.tau), outer(t1 % math.tau)
                    o0, o1 = (hx + e0 * math.cos(t0), hz + e0 * math.sin(t0)), (hx + e1 * math.cos(t1), hz + e1 * math.sin(t1))
                    i0, i1 = inner(t0 % math.tau), inner(t1 % math.tau)
                    gl.poly([(p[0], .03, p[1]) for p in (i0, i1, o1, o0)], m)
            for k in range(11):                                                     # cracks run from the hole
                a_ = k * math.tau / 11
                if k % 2:
                    e = min(outer(a_), .9)
                    gl.rod((pts[k][0], .024, pts[k][1]), (hx + e * math.cos(a_ + .1), .024, hz + e * math.sin(a_ + .1)), .005, flat('#eaf6ee'), 4)
        n = round((xb - xa) / .16)
        for i in range(1, n):
            q = xa + (xb - xa) * i / n
            gl.box(q - .0035, q + .0035, .012, .017, za, zb, flat('#5e6e68'))
        k = round((zb - za) / .16)
        for i in range(1, k):
            q = za + (zb - za) * i / k
            gl.box(xa, xb, .010, .015, q - .0035, q + .0035, flat('#5e6e68'))
        gl.build()
    # tape over the crack, and the boot, which nobody has dared to fetch
    g.box(X(535), X(547), .006, .010, Z(170), Z(170) + .07, flat('#d8cc9a')), g.rbox(X(541), .008, Z(176), .5, .004, .06, 0, flat('#d8cc9a'))
    g.build()
    ins.blinds(K, 372, 432, 104, 197, drop=.34, d=-.02, c='#b8bca4', panes=1, bent=True, crooked=.12)
    cell_room(K)
    cot(K, not open_)
    cell_door(K, open_)
    with grab() as o:
        q = G('holding tube')
        q.quad(X(588), X(676), Z(98), Z(83), -.115, emit('#fff0b8', 2.6, 1.15))
        q.build()
        geo.light('AREA', (X(632), -.34, Z(92)), 34, '#ffe69a', 2.8, (math.radians(70), 0, 0), .3)
    g = G('holding box')
    g.box(X(584), X(680), -.11, 0, Z(100), Z(81), wk.struct('#33443f', .3))
    for z in (Z(100), Z(81) - .05):
        g.box(X(584), X(680), -.15, -.10, z, z + .05, wk.struct('#33443f', .3))
    for u in (584, 678):
        g.box(X(u), X(u + 2), -.15, -.10, Z(100), Z(81), wk.struct('#33443f', .3))
    g.build()
    text('HOLDING', X(632), Z(90.5), .40, flat('#7a1410', .9, .1), SLAB, y=-.13, ext=.004, bev=0, name='text sharp', width=2.75)
    K.flicker('holding', (560, 704, 72, 104), o, 'buzz', every=[7, 19])
    K.glow(632, 91, 58, '#ffe69a', .13, link='holding')
    hang(note((('VISITING HOURS', CAPS, 60, 38, '#f0ead4'), ('NO', SLAB, 92, 104, '#f0ead4')), '#4a5a54', 280, 160, '#f0ead4'), 401, 91, 1.18, .66, -.03, .015)


# ================================================================================================= the wall, from left to right
def planning(K):
    sf.plan_wall(K, 40, 180, 41, 121, power=26)
    sf.tower_model(K, 112, power=20)
    # who works late
    g = G('darts')
    if K.state != 'eli_gone_a':
        hang(darted(art2d.poster('missing')), 207, 139, .50, .70, -.018, .03)
    else:
        hang(oldpatch(), 207, 139, .60, .80, -.018, .03)
    for i, (u, y, c) in enumerate(((198.4, 126, '#3a8a5a'), (217.2, 131, '#d8b23a'), (216.6, 149, '#3a6ab0')) + (((208, 134, '#c8302e'),) if K.state != 'eli_gone_a' else ())):
        a, b = X(u), Z(y, -.02)
        dx, dz = (-.03, .05, .02, .04)[i], (-.07, -.04, -.06, -.03)[i]
        g.rod((a, -.01, b), (a + dx, -.17, b + dz), .016, brass(), 6)
        for q in (0, 1):
            e = (.055, 0) if q else (0, .055)
            g.poly([(a + dx - e[0], -.17, b + dz - e[1]), (a + dx + e[0], -.17, b + dz + e[1]), (a + dx * 1.5 + e[0], -.25, b + dz * 1.5 + e[1]), (a + dx * 1.5 - e[0], -.25, b + dz * 1.5 - e[1])], flat(c, .6))
    g.build()


def company(K):
    """lower-case brass, and what it stands for"""
    g = G('logo')
    for u, h in ((236, .22), (241, .34), (246, .48)):                                # three towers, each taller than the last
        g.box(X(u), X(u + 3.6), -.07, 0, Z(56), Z(56) + h, paint('#d6a650', .3, .1, .1))
    g.build()
    text('greyline', X(296), Z(50.5), .42, paint('#d6a650', .3, .1, .1), 'Righteous-Regular.ttf', y=-.075, ext=.03, name='text brass', width=2.85)
    geo.aim(geo.light('SPOT', (X(292), -.9, Z(34)), 60, '#ffe2a8', .12, spot=120), (X(292), 0, Z(56)))
    sf.key_wall(K, 232, 348, 66, 122, name='keys')
    sf.suggestion_box(K, 250, 150, name='letter')
    sf.note(K, 293, 144, 'UPTOWN OFFICE|TOP FLOOR|ASK FOR G.C.', 1.45, tape=True, pin=None)
    ins.watercooler(K, 294, name='cooler')
    sf.dying_plant(K, 332, name='lastleaf')
    # behind the guards' desk
    sf.street_trophies(K, 384, 520, 62)
    sf.wall_clock(K, 551, 60, words='TIME IS RENT', time=(11, 52), name='clock')


def guards(K):
    sf.chart(K, 713, 140, ('TONIGHT', 'WATCH THE KID > 2 MEN', 'WATCH THE MEN > BERT', 'WATCH THE DOOR > ?', 'COFFEE > BERT'), 1.95, .98, accent='DOOR')
    ins.fusebox(K, 712, 88, label='SHUTTER', top=30, name='pilot')
    g = G('on the cabinets')
    r = random.Random(3)
    for u, n in ((690, 7), (720, 3)):                                               # paper that no longer fits
        for i in range(n):
            g.rbox(X(u) + r.uniform(-.05, .05), -.28 + r.uniform(-.02, .02), 1.30 + .028 * i, .40, .30, .024, r.uniform(-.14, .14), flat(r.choice(('#ece4cc', '#d8c890', '#e4e8e0', '#c8a878'))))
    g.build()


def safe(K):
    """green, square, proud; it wears its combination like a name tag"""
    op = K.state == 'safe_open'
    sf.floor_safe(K, 791, deg=62 if op else 0, power=16 if op else 0)
    if op:
        g = G('deeds on the floor noink')
        r = random.Random(4)
        for i in range(5):
            g.rbox(X(772 + 8 * i) + r.uniform(-.05, .05), D(219 + (i % 3) * 3), .004 + .003 * i, .26, .34, .004, r.uniform(-.6, .6), flat(('#f0e4c4', '#e8d8b0')[i % 2]))
        g.build()
        geo.light('POINT', (X(792), -1.0, .9), 14, '#ffe0a8', .10)


def treasures(K):
    sf.golden_shovel(K, 791, 96, power=30)


def crane_window(K):
    """a high pane towards the main floor: the crane is awake, its lamp goes to and fro"""
    g = G('high window')
    wk.skylight(K, g, 836, 888, 46, 84, lit='#5f9a96', e=.95, power=26, shaft=.10, bake=.07, angle=-9, rows=3, broken=0)
    for i in range(20):                                                             # wire mesh in front
        a = X(836) + (X(888) - X(836)) * i / 19
        g.box(a - .004, a + .004, -.15, -.146, Z(84), Z(46), flat('#33403e'))
    for i in range(13):
        b = Z(84) + (Z(46) - Z(84)) * i / 12
        g.box(X(836), X(888), -.146, -.142, b - .004, b + .004, flat('#33403e'))
    g.build()
    N, o = 14, []
    for i in range(N):
        q = G('crane lamp noink flat')
        u = 849 + 27 * i / (N - 1)
        q.lathe([(0, -.002), (.15, -.002)], X(u), -.115, Z(62 + 2 * math.sin(i * .5), -.115), emit('#fff0b0', 3.6, 2.4), 18, 'y')
        q.lathe([(0, 0), (.34, 0)], X(u), -.110, Z(62 + 2 * math.sin(i * .5), -.110), haze_('#f0e8a0', .34), 22, 'y')
        o.append(q.build())

    def pose(i):
        for j, q in enumerate(o):
            q.hide_render = j != i
    pose(0)
    K.anim('cranelamp', (832, 892, 42, 88), N, 5, pose, mode='pingpong', wait=[2, 6])


@cached
def haze_(c='#f0e8a0', a=.3):
    """thin light on nothing"""
    s = Sh('haze')
    e, t, m = s.n('ShaderNodeEmission', {'Color': lin(c), 'Strength': 1.2}), s.n('ShaderNodeBsdfTransparent'), s.n('ShaderNodeMixShader', {0: a})
    for i, q in ((1, t), (2, e)):
        s.t.links.new(q.outputs[0], m.inputs[i])
    s.t.links.new(m.outputs[0], s.out.inputs[0])
    s.m.cycles.emission_sampling = 'NONE'
    return s.m


def league(K):
    """the one picture he looks at"""
    ins.picture(K, 861, 128, w=1.30, kind='team', frame='#6a4424', lamp=True)
    sf.note(K, 861, 157, 'JUNIOR LEAGUE|WE WERE GOOD', 1.05, bg='#d8c08a', tape=False, pin=None, rot=0.)
    ins.bench(K, 861, w=1.55, style='gym', things=True)


def main_door(K, r):
    """the last thing in the room: red light behind wired glass"""
    if K.state != 'floor_open':
        r.door(930, w=1.25, h=2.35, style='steel', color='#4a5450', frame='#2c3436', sign=None, lit='#ff3420', gap=.05, name='doorlamp')
        geo.light('AREA', (X(930), -.35, 1.5), 30, '#ff4a30', .9, (math.radians(-60), 0, 0), .5)
        lamp, lit = '#ff3a28', 0
    else:
        x0, x1, z0, z1 = r.hole(912.5, 947.5, SY(2.35))
        g = G('to the main floor')
        fr = wk.struct('#2c3436', .3)
        for a, b in ((x0 - .11, x0), (x1, x1 + .11)):
            g.box(a, b, -.05, .20, 0, z1, fr)
        g.box(x0 - .14, x1 + .14, -.07, .20, z1, z1 + .13, fr)
        g.box(x0 - .5, x1 + 1.2, .2, 3.4, -.05, .012, concrete('#8a6a60', .5, 0))
        g.box(x0 - .5, x1 + 1.2, 3.4, 3.45, 0, 6, roomwall('#7a3a34', '#ff5a3a', 1.0, -.5, 3.4))
        g.box(x0 - .06, x0 - .01, .2, 3.4, 0, 5., flat('#4a2a2c'))
        a = x0 + .42                                                                # a column of the hall, and the hook that hangs behind it
        g.box(a - .13, a + .13, 2.7, 2.9, 0, 5, flat('#241418')), g.box(a - .135, a + .135, 2.68, 2.7, 0, 1., wk.hazard('#c08a30', '#201418'))
        a = x0 + .92
        g.rod((a, 2.4, 1.95), (a, 2.4, 5.), .022, flat('#201216'), 5), g.box(a - .11, a + .11, 2.32, 2.46, 1.70, 1.98, flat('#201216'))
        g.tube([(a, 2.4, 1.70), (a, 2.4, 1.60), (a + .09, 2.4, 1.52), (a + .06, 2.4, 1.40), (a - .05, 2.4, 1.38), (a - .10, 2.4, 1.47)], .030, flat('#201216'), 7)
        g.build()
        geo.light('POINT', ((x0 + x1) / 2 - .1, 2.6, 2.3), 420, '#ff5a38', .3)
        geo.light('AREA', ((x0 + x1) / 2, .3, 2.2), 60, '#ff6a48', .9, (math.radians(60), 0, 0), .4)
        o = geo.light('SPOT', ((x0 + x1) / 2, 1.0, 2.2), 120, '#ff4a2c', .3, spot=76)
        geo.aim(o, ((x0 + x1) / 2 - .4, D(262), 0))
        q = G('main leaf')
        W = x1 - x0
        q.box(0, W, 0, .06, .02, 2.33, paint('#4a5450', .45, .4, .5))
        q.box(.10, W - .10, -.09, -.055, .97, 1.03, chrome())
        q.box(W / 2 - .15, W / 2 + .15, -.03, -.004, 1.45, 1.79, emit('#ff3420', 2., 1.1))
        q.build([(x1 - .01, .16, 0, math.radians(180 - 78), 1.)])
        K.glow(930, 196, 54, '#ff5a3a', .22)
        lamp, lit = '#58f08a', 1
    g = G('door signs')
    g.box(X(904), X(956), -.05, 0, Z(131.5), Z(118.5), paint('#20282a', .5, .3, .3))
    g.build()
    text('MAIN FLOOR', X(930), Z(125, -.05), .27, flat('#f0ead4'), CAPS, y=-.056, ext=.002, bev=0, name='text sharp', width=1.62)
    if lit:                                                                         # the caged lamp over the door has changed its mind
        z = 2.75
        g = G('door lamp')
        g.box(X(930) - .10, X(930) + .10, -.05, 0, z - .16, z - .12, iron()), g.rod((X(930), 0, z), (X(930), -.12, z), .02, iron(), 6)
        g.ball(X(930), -.12, z, .085, emit(lamp, 7, 2.4), 12)
        for k in range(4):
            t = k * math.pi / 4
            g.tube([(X(930) + .10 * math.cos(t), -.12 + .10 * math.sin(t), z - .09), (X(930) + .11 * math.cos(t), -.12 + .11 * math.sin(t), z + .04), (X(930), -.12, z + .12)], .006, steel(), 4)
        g.build()
        geo.light('POINT', (X(930), -.42, z - .05), 20, lamp, .08)
        K.glow(930, 140, 34, lamp, .16)
    else:
        K.glow(930, 140, 34, lamp, .16, link='doorlamp')
        K.glow(930, 180, 46, '#ff4a30', .18)


def entrance(K):
    """the storage end: a sign for people who have been here too long, and the radio nobody listens to"""
    ins.hangsign(K, 24, 136, 'STORAGE', w=1.05, h=.34, c='#33443f', arrow='left', d=-.5, name='storage_sign')
    wk_ = G('buckets')
    wk.buckets(wk_, 20, 160, 2)
    wk_.build()
    ins.chair(K, 190, style='school', c='#8a6a44')
    g = G('radio')
    x, y, z = X(190), -.40, .47
    g.box(x - .21, x + .21, y - .06, y + .06, z, z + .25, paint('#b8452e', .35, .2, .3))
    g.box(x - .19, x + .03, y - .068, y - .06, z + .03, z + .20, flat('#d8ccaa', .6))
    for k in range(5):
        g.box(x - .18 + k * .04, x - .165 + k * .04, y - .072, y - .068, z + .04, z + .19, flat('#6a5a40'))
    g.lathe([(0, -.085), (.045, -.085), (.045, -.06)], x + .12, y, z + .13, flat('#e8dcc0', .3), 14, 'y')
    g.rod((x + .18, y, z + .25), (x + .36, y, z + .72), .007, steel(), 5)
    g.tube([(x - .17, y, z + .25), (x - .17, y, z + .31), (x + .14, y, z + .31), (x + .14, y, z + .25)], .010, flat('#2a2624'), 5)
    g.build()
    with grab() as o:
        q = G('radio eye')
        q.box(x + .06, x + .17, y - .072, y - .06, z + .20, z + .222, emit('#ffd060', 6, 2.6))
        q.build()
        geo.light('POINT', (x + .1, y - .2, z + .2), 1.2, '#ffd060', .05)
    K.flicker('radio', (178, 204, 186, 214), o, 'slow', every=[4, 9])


def ceiling(K, r):
    """what hangs up there: ducts, three tubes, one of them dead long enough to be a grave"""
    r.ducts(2, u0=-20, u1=980, r=.27, c='#6f8078', drops=[326, 676], lagged=False, name='leak')
    ins.tubelight(K, 108, 27, w=1.6, power=150, c='#dcffe6', name='tube_a', drop=.7)
    ins.tubelight(K, 330, 30, w=1.5, power=110, c='#d4ffe0', name='tube_b', drop=.7)
    ins.tubelight(K, 548, 30, w=1.5, power=0.01, c='#d4ffe0', dead=True, n=1, drop=.7)
    ins.tubelight(K, 742, 29, w=1.6, power=120, c='#dcffe6', drop=.7)
    g = G('loose noink')                                                            # a cable that never got its fourth lamp
    g.tube([(X(640), -.5, Z(4)), (X(641), -.5, Z(26)), (X(645), -.52, Z(40)), (X(643), -.5, Z(48))], .012, rubber(), 5)
    for c, dx in (('#c8402e', -.03), ('#3a7ab0', .02), ('#d8c040', .06)):
        g.tube([(X(643), -.5, Z(48)), (X(643) + dx, -.5, Z(48) - .10)], .006, flat(c), 4)
    g.build()
    g = G('horn')
    wk.tannoy(g, 652, 62, 0, 1, -28, 12)
    g.build()


def ground(K):
    ins.floor(K, ins.lino('#7c8676', '#737d6f', w=.62, d=1.5, gloss=.42, grime=.75), path=((-10, 300), (180, 292), (330, 280), (470, 258), (600, 276), (780, 284), (970, 272)), wear=.13, wear_c='#3c443c')
    st.splat(K, 428, 262, 15, 3.6, '#4c4234', 2, z=.002, rough=.35)                 # coffee
    st.splat(K, 214, 330, 26, 5, '#59614f', 1, z=.002, rough=.6)
    st.splat(K, 838, 334, 30, 5, '#59614f', 3, z=.002, rough=.6)
    g = G('scuffs noink flat')
    r, m = random.Random(8), flat('#5c6557', .6)
    for i in range(26):                                                             # heels that did not want to go this way
        u, y = (r.uniform(446, 640), r.uniform(226, 262)) if i < 12 else (r.uniform(20, 940), r.uniform(232, 340))
        x, d, a, q = X(u), D(y), r.uniform(-.5, .5), r.uniform(.2, .7)
        g.poly([(x, d, .0025), (x + q * math.cos(a), d + q * math.sin(a), .0025), (x + q * math.cos(a), d + q * math.sin(a) + .035, .0025), (x, d + .05, .0025)], m)
    g.build()
    g = G('paper noink')                                                            # torn deeds along the wall
    for i, (u, y) in enumerate(((744, 218), (752, 221), (828, 217), (838, 222), (362, 220), (700, 231), (262, 221))):
        g.rbox(X(u), D(y), .004, r.uniform(.14, .26), r.uniform(.2, .34), .004, r.uniform(-.8, .8), flat(('#e4dcc0', '#d0d4c8')[i % 2]))
    g.build()
    K.puddle(0, 226, K.W, 118, .06)


def mouse(K):
    """it lives behind the cabinets and is paid in crumbs"""
    o, N = [], 9
    for i in range(N):
        q = G('mouse')
        t = i / (N - 1)
        x, d, hop = X(735 + 8 * min(1, t * 1.6)), -.20, .01 * (i % 2)
        m = flat('#8a7a6c', .8)
        q.ball(x, d, .055 + hop, .058, m, 9, rz=.045), q.ball(x + .065, d, .068 + hop, .034, m, 8), q.ball(x + .06, d - .01, .105 + hop, .020, flat('#c89a8c'), 7)
        q.tube([(x - .05, d, .04), (x - .12, d, .03), (x - .18, d, .06 + .02 * (i % 3))], .007, flat('#c89a8c'), 4)
        o.append(q.build())

    def pose(i):
        for j, q in enumerate(o):
            q.hide_render = j != i
    pose(0)
    K.anim('mouse', (727, 749, 206, 220), N, 8, pose, mode='pingpong', wait=[5, 14])


def front(K):
    with grab() as o:                                                               # the other desk: a typewriter with a letter that is nearly polite
        g, d, u = G('fg desk'), D(392), X(180)
        g.box(u - 1.25, u + 1.15, d, d + .8, .62, .70, wood('#5a4632')), g.box(u - 1.2, u - .5, d + .04, d + .8, 0, .62, wood('#4e3c2c')), g.box(u + .5, u + 1.1, d + .04, d + .8, 0, .62, wood('#4e3c2c'))
        g.prism([(d + .10, .70), (d + .62, .70), (d + .62, .94), (d + .40, .96), (d + .12, .78)], u - .34, u + .30, paint('#4e6a62', .4, .3, .3))
        g.lathe([(.055, 0), (.055, .84), (.03, .84), (.03, .90), (0, .90)], u - .45, d + .52, 1.0, rubber(), 12, 'x')
        g.box(u - .22, u + .18, d + .50, d + .51, 1.0, 1.42, flat('#d8d4c0'))
        g.lathe([(.07, 0), (.075, .17), (.06, .17), (.055, .02), (0, .02)], u + .72, d + .3, .70, paint('#b04a34', .3, .2, .2), 14)
        for i in range(6):
            g.rbox(u - .82, d + .4, .70 + .035 * i, .42, .30, .03, .1 * (i % 3) - .1, flat(('#cfc7ac', '#b8b49c')[i % 2]))
        g.build()
        geo.light('AREA', (u - 1.0, d - 2.0, 2.6), 95, '#e6ffe4', 1.1, (math.radians(48), 0, math.radians(-24)), 1.1)      # out of the tubes' reach: a lamp of its own
    K.front('desk', [(180, 392)], o, parallax=1.22)
    with grab() as o:
        g, d, u = G('fg boxes'), D(392), X(742)
        for a, z, w, h, c in ((-.62, 0, 1.0, .56, '#7a6444'), (.46, 0, .95, .50, '#6c5a40'), (-.40, .56, .92, .46, '#86704c')):
            g.box(u + a - w / 2, u + a + w / 2, d, d + .7, z, z + h, flat(c, .9)), g.box(u + a - w / 2 - .03, u + a + w / 2 + .03, d - .03, d + .73, z + h - .12, z + h, flat(shade(c, .06), .9))
            g.box(u + a - .16, u + a + .16, d - .034, d - .03, z + .16, z + .30, flat('#d0c8ac'))
        g.build()
        geo.light('AREA', (u + 1.0, d - 2.0, 2.6), 95, '#ffe6d0', 1.1, (math.radians(48), 0, math.radians(24)), 1.1)
    K.front('boxes', [(742, 392)], o, parallax=1.22)


def build(K):
    r = ins.Room(K, wall=stucco('#8d9c84', .75, .45, '#75836f', .25), upper=paint('#4c5e58', .8, .3, .6), dado=paint('#526a5e', .55, .35, .65, under='#7c8878'), dado_y=163, trim='#33443f', rail='steel', rail_y=27,
                 post=None, skirt=.2)
    with own(K, 1):
        ground(K)
    with own(K, 2):
        partition(K, r)
    with own(K, 3):
        main_door(K, r)
    with own(K, 4):
        ceiling(K, r)
    with own(K, 5):
        r.pillar(0, 'pipes')
        r.done()
    for i, fn in enumerate((planning, entrance, company, guards, safe, treasures, crane_window, league, mouse, front)):
        with own(K, 20 + i):
            fn(K)
    K.add_ambient('dust_motes', 520, 150, w=300, h=90, rate=.5)
    K.add_ambient('dust_motes', 110, 90, w=160, h=80, rate=.3)
