"""Seagate Steps: where the city simply stops.

PICTURE  Kettle Street runs out from behind the last panel of its fence, and there is nothing left: 640 units of sky and water behind a white balustrade.
         One shape: the path of the sun, over the sea, through the balusters and on across the wet stones to our feet. Beside it the whole wheel, a dark drawing.
LIGHT    Main picture: the last quarter of an hour of the sun, low from the left; the stones are wet and give the sky back (a mirror that only the wet floor
         sees: `sky_mirror`). Mood `open`: violet night, the arch a crown of bulbs, the ticket house a lantern, the far wheel turns and lies upside down in the water.
STORIES  Left to right: the gate, CLOSED FOR THE SEASON; four flagpoles, the town, the pier, a bathing suit somebody ran up instead, and an empty line that ticks;
         a broken baluster replaced by a broom handle and a jam jar with a flower; the wet stair TO THE BEACH; a seal that comes up to look who is there; nine
         posts, nine single gloves, one for every winter; Arthur's brass plate and the jar that is still filled; the ticket house that has been gone for five minutes for
         nine years, with nine years of newspapers and one bottle of milk at its foot; the arch with CRANE'S under LAMPLIGHT, a landing behind it, MIND THE SEA; the shelter
         and its timetable; the back of the fence with nine rows of marks; the blind gable of Kettle Street, where somebody knocked one window through for the view;
         on the ground the end of the road (road_end): the last kerb, two bollards, the rubber of everybody who turned round, SEA. SORRY.; two sawn posts of the fence.
STATES   `bunting` (dusk): four ladders, new flags, boxes of bulbs. `tuck_back` (open): blind up, two white gloves on the counter, the card says BACK."""
import math
import random

TAU = 2 * math.pi

from district.boardwalk import HOURS, night, pick
from kit import life
from kit import pier as pr
from kit import seagate as sg
from kit import skysea as ss
from kit import street as st
from kit import water as wt
from kit.arch import *
from scn import core, geo
from scn.all import *
from scn.shade import Sh, cached

PREVIEW = ['tess', 'nico', 'dogs_heavy', 'townb', 'dogs_brawler']
LAYERS = pick('dusk', 'sea', 'wheel')
STATES = dict(
    bunting=dict(region=(856, 1084, 96, 304), requires='a4_crew_done', moods=(None,)),          # four men on ladders: crew.gd puts them at LADDERS
    tuck_back=dict(region=(680, 750, 140, 284), requires='act4_done', moods=('open',)),
    # A Hundred Lamps
    sandwich=dict(region=(352, 396, 176, 250), requires='gate:bigtop', moods=('open',)),
    lid=dict(region=(534, 626, 212, 250), requires='gate:line & sx_sea_open', moods=('open',)),
    plaque=dict(region=(536, 578, 188, 211), requires='act4_done & ah:plaque', moods=('open',)),
    bench_two=dict(region=(543, 570, 156, 200), requires='act4_done & ah:bench', moods=('open',), over='plaque'))
MOODS = dict(open=dict(requires='a4_lights_done', **dict(HOURS['night'], light=lambda K: night(K, key=.66, wash=('#ffc070', '#ffb45c', '#ffb050', '#ff9c78')), LAYERS=pick('night', 'sea', 'wheel', still=False))))

TAU = 2 * math.pi
SUN_X, MOON_X = 236., 158.
LADDERS = (896, 930, 1012, 1046)
POLES = (86, 132, 178, 224)
RAIL = (356, 604)


def lit(K):
    return K.mood == 'open'


# ================================================================================================= the ground
@cached
def wet_stone(c='#877a82', path=None, wet=.80):
    """old promenade slabs after a high tide: every slab its own tone, damp hollows that mirror, and the strip in line with the sun always wet"""
    s = Sh('wet stone')
    p, base = s.xyz(s.pos()), lin(c)
    x, y, r = p[0], p[1], s.island()
    big = s.noise(s.vec(s.mul(x, .30), s.mul(y, .13)), 1., 4, .55)
    fine = s.noise(s.vec(s.mul(x, 5.), s.mul(y, 1.8)), 1., 4, .6)
    k = lambda v: tuple(min(1., q * v) for q in base[:3])
    col = s.mix(s.smooth(big, .3, .7), k(.80), k(1.12))
    col = s.mix(.30, col, s.times(col, s.mix(r, (.62, .60, .68), (1.38, 1.34, 1.26))))
    col = s.mix(.22, col, s.times(col, s.mix(fine, (.5,) * 3, (1.5,) * 3)))
    col = s.mix(s.smooth(y, -2.5, -15.), col, s.times(col, (.66, .62, .80)))
    pud = s.smooth(s.noise(s.vec(s.mul(x, .34), s.mul(y, .15), 7.), 1., 5, .55), .62 - .28 * wet, .74 - .22 * wet)
    if path is not None:
        pud = s.mx(pud, s.mul(s.smooth(s.absv(s.sub(x, X(path))), 2.9, .9), s.smooth(s.noise(s.vec(s.mul(x, .95), s.mul(y, 1.15), 2.), 1., 3, .55), .42, .54)))
    col = s.mix(s.mul(pud, .55), col, s.times(col, (.46, .44, .56)))
    rough = s.mixf(pud, .52, .10)
    return s.pbr(s.hue(col, .06, .35), rough, normal=s.bump(s.mul(fine, .5), .30, .008), spec=.75)


@cached
def clear():
    s = Sh('clear')
    s.t.links.new(s.n('ShaderNodeBsdfTransparent').outputs[0], s.out.inputs[0])
    return s.m


def slabs_(K, x0, x1, fade, seed=11):
    """the city's slabs, whole from the right, fewer and fewer towards the gate, where the planks take over"""
    r, a, b, m = random.Random(seed), X(x0), X(x1), wet_stone(path=MOON_X if lit(K) else SUN_X)
    g, far, bed = G('paving flat noink'), D(208), stone('#75646c', .9, .4)
    while far > D(402):
        dp, x = r.choice((3.0, 3.5, 4.0)), a - r.uniform(0, 1.6)
        while x < b:
            w = r.choice((1.15, 1.5, 1.5, 1.9, 2.2))
            if r.random() < (x - a) / (fade / 28) * 1.15 + .02:
                q = r.uniform(-.03, .03)
                g.poly([(x + .018, far - dp + .055 + q, .014), (x + w - .018, far - dp + .055 - q, .014), (x + w - .018, far - .055 - q, .014), (x + .018, far - .055 + q, .014)], m)
                g.quadz(x - .004, x + w + .004, far - dp - .02, far + .02, .008 + .0003 * r.randrange(9), bed)
            x += w
        far -= dp
    return g.build()


@art2d.cached
def streak(cold=False, seed=4):
    """the light path a wet floor sees: narrow and white at the horizon (lower edge), broad, broken and red towards the top"""
    import numpy as np
    from PIL import Image
    from scn.skypaint import fractal, smooth
    w, h, g = 240, 340, np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t = 1 - yy / h                                               # 0 at the horizon, 1 far up = near us
    s = (.07 + .17 * t) * w
    k = np.exp(-((xx - w / 2) / s) ** 2)
    n = fractal(w, h, 10, 34, g, 3)
    k *= smooth(.30, .62, n + .34 * (1 - t) + .10) * (1 - .55 * t) * smooth(1., .88, t)
    hot, warm = ((214, 226, 255), (120, 130, 210)) if cold else ((255, 232, 178), (255, 142, 84))
    c = np.array(hot, np.float32) * k[..., None] ** .6 + np.array(warm, np.float32) * (1 - k[..., None] ** .6)
    return Image.fromarray(np.concatenate([c, np.clip(k, 0, 1)[..., None] * 255], -1).astype(np.uint8), 'RGBA')


def _mirror_only(o):
    o.visible_camera = o.visible_diffuse = o.visible_shadow = o.visible_transmission = False


def sky_mirror(K):
    """the painted sky once more, 3.4 m behind the balustrade, seen by nothing but the wet ground"""
    P, h = 3.4, 'night' if lit(K) else 'dusk'
    z = lambda y: Z(y, P)
    f = ss.view(h, 0, 1280, 0, names=('sea', 'wheel') if lit(K) else ('sea',))
    c = geo.card(f, X(640), (z(-28) + z(388)) / 2, X(1280), z(-28) - z(388), y=P, name='mirror sky noink flat')
    c.data.materials[0] = backdrop(f, 3.4 if lit(K) else 3.0)
    _mirror_only(c)
    f, x = streak(lit(K)), MOON_X if lit(K) else SUN_X
    c = geo.card(f, X(x), (z(-16) + z(156)) / 2, X(104), z(-16) - z(156), y=P - .1, name='mirror path noink flat')
    c.data.materials[0] = backdrop(f, 9. if lit(K) else 38.)
    _mirror_only(c)


EDGE = 1188.                                                    # the last kerb of Kettle Street: right of it asphalt, left of it the promenade


@art2d.cached
def turning(v=1, w=1040, h=920):
    """rubber on the road: everybody who drives to the end of Kettle Street comes in on the far side, sees the sea and turns round. 10 texels = 1 unit, drawn as the screen
    shows it (a circle on the ground is a flat ellipse); the picture covers x EDGE + 6 to + 110, y 251 to 343"""
    import numpy as np
    from PIL import Image
    from scn.skypaint import fractal, smooth
    g = np.random.default_rng(6)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) / 10
    a = np.zeros((h, w), np.float32)
    n = fractal(w, h, 26, 9, g, 4)
    for cx, cy, r, half, k in ((133, 46, 4.55, .15, .52), (133, 46, 3.05, .13, .26), (150, 43, 4.75, .13, .24), (150, 43, 3.30, .11, .13)):
        d = np.hypot((xx - cx) / 28, (yy - cy) / 8.652)          # metres
        rim = smooth(half + .07, half - .04, np.abs(d - r)) * (1 - .35 * smooth(.09, .02, np.abs(d - r)))
        a = np.maximum(a, rim * k * smooth(.22, .52, n + .10))
    a *= smooth(0, 5, xx)                                        # sand and feet have taken the last metre
    return Image.fromarray(np.concatenate([np.full((h, w, 3), (30, 22, 34), np.float32), a[..., None] * 255], -1).astype(np.uint8), 'RGBA')


def bollard(g, x, d):
    """cast iron, a white band against bumpers, one old dent"""
    m = pr._iron('#3f5c66')
    g.lathe([(.15, 0), (.15, .05), (.12, .09), (.10, .14), (.088, .56)], x, d, 0, m, 14)
    g.lathe([(.091, .0), (.093, .14)], x, d, .42, paint('#d8d0c0', .5, .7, .6, under='#7a6a68'), 14)
    g.lathe([(.088, 0), (.125, .03), (.125, .08), (.07, .12), (.075, .15), (.11, .20), (.10, .28), (.05, .33), (0, .34)], x, d, .56, m, 14)


def road_end(K):
    """here the city stops: the last kerb with sand over it, a bollard at each end, rubber of everybody who had to turn round, and a road painter who was sorry. Behind the kerb,
    on the pavement, two sawn-off posts in a pale strip: the fence stood here for nine years"""
    g, x1 = G('road end flat'), 1345
    g.poly([(X(EDGE), D(251), .020), (X(EDGE), D(344), .020), (X(x1), D(344), .020), (X(x1), D(251), .020)], asphalt('#5e5662', wet=.16))
    r = random.Random(8)
    for ya, yb in ((244.8, 251), (343, 349.2)):                  # the two kerbs of the street, in its own dull stone
        u = EDGE + 4
        while u < x1:
            w = r.uniform(24, 38)
            g.box(X(u) + .012, X(u + w) - .012, D(yb), D(ya), .008, .045, stone(r.choice(('#8c8088', '#847a84', '#968a8e')), .85, .4))
            u += w
        g.quadz(X(EDGE + 5), X(x1), D(yb + .9 if yb < 300 else ya), D(yb if yb < 300 else ya - .9), .023, flat('#3a303c', .9))
    y = 221.                                                     # the last kerb runs across, from the wall to our feet: worn stones, two of them sunk
    while y < 349:
        h, low = r.uniform(9, 15), r.random() < .22
        g.box(X(EDGE - 4.4), X(EDGE + 4.2), D(min(y + h, 349.5)) + .05, D(y), .008, .030 if low else .065, stone(r.choice(('#b4a4a2', '#a89a9e', '#beaea6')), .85, .4))
        y += h
    g.quadz(X(EDGE + 4.2), X(EDGE + 6.0), D(343), D(251), .023, flat('#352b38', .9))
    g.build()
    geo.floor_card(turning(), X(EDGE + 58), D(297), X(104), 92 / 8.652, .025, .85, name='tyre marks noink flat')
    for t, u, y, w, h in (('SEA.', 1238, 281.5, 42, 14.5), ('SORRY.', 1239, 300.5, 62, 14.5)):
        geo.floor_card(art2d.roadword(t, '#d4c2a0'), X(u), D(y), X(w), h / 8.652, .023, .9, name='word noink flat')
    for i, (x, y, w, h) in enumerate(((1206, 258, 62, 11), (1199, 320, 50, 12), (1218, 337, 80, 9), (1185, 286, 26, 9), (1262, 253, 44, 6))):
        geo.floor_card(sg.drift((i + 1) % 4, '#d2ae8a'), X(x), D(y), X(w), h / 8.652, .070 + .001 * i, rough=.95)
    g = G('fence line')
    g.quadz(X(1221), X(1229), D(244), D(219), .019, stone('#a89a98', .9, .3))
    for y, h in ((227.5, .05), (239, .09)):
        g.box(X(1225) - .075, X(1225) + .075, D(y) - .11, D(y) + .11, .019, h, wood('#4a3a3a', along='z'), top=wood('#c89a68', along='x', grime=.2))
    g.build()
    g = G('bollard')
    bollard(g, X(EDGE + 1), D(220) + .1)
    g.build()


def ground(K):
    pr.deck(K, wet=.62, mends=[(40, 300, 'tray'), (92, 268, 'new'), (70, 330, 'lid')])
    slabs_(K, 34, 1345, 190)
    sky_mirror(K)
    road_end(K)
    # the wind's work: flat drifts in the corners, a few tongues over the stones
    for i, (x, y, w, h) in enumerate(((258, 219, 40, 9), (346, 220, 52, 10), (612, 220, 46, 10), (806, 220, 58, 11), (1086, 220, 40, 9), (1188, 221, 60, 11), (72, 221, 44, 9),
                                      (420, 236, 96, 9), (980, 224, 90, 8), (170, 246, 80, 8))):
        geo.floor_card(sg.drift(i % 4, '#d2ae8a'), X(x), D(y), X(w), h / 8.652, .024 + .001 * i, rough=.95)
    for x, h, w in ((344, .11, 1.3), (614, .13, 1.4), (1186, .12, 1.3), (808, .10, 1.2)):
        pr.dune(K, x, 217, w, h, .8, lean=.4, c='#cda884')


# ================================================================================================= the end of the pier, x 0 to 340
def west_end(K):
    on = lit(K)
    pr.gate(K, 4, 52, open=on, turnstiles=0)
    g = G('turnstile')
    pr.turnstile(g, X(67), D(217) + .1)
    g.build()
    if on:
        light('POINT', (X(28), D(217) - .5, 3.0), 60, '#ffc070', .12).visible_glossy = False
    # flags stand behind the balustrade, in the sea wind
    for i, (x, f, w) in enumerate(zip(POLES, ('town', 'pier', 'suit', None), (1.36, 1.28, 1.42, 1.5))):
        pr.flagpole(K, x, f, y=210, h=(5.9, 5.3, 5.65, 5.45)[i], name=f'flag{i}', w=w)
    pr.balustrade(K, 80, 250, bay=56.7, urns=('grass', 'none', 'dead', 'none'), broken=(0,))
    life.alive(K, 'gull', 'gull', X_u(1), SY(1.015, D(217) + .17), d=D(217) + .17, face=1, poses=('stand', 'look', 'cry', 'stand'), wait=(2., 7.))
    pr.beach_stair(K, 300)
    if on:
        for i in range(3):
            pr.lamp_string(K, POLES[i], POLES[i + 1], 104, sag=8, lit=True, colors=pr.FAIR, d=D(210), power=70)


def X_u(i):
    return 80 + 170 * i / 3


# ================================================================================================= the open view, x 340 to 620
def view_rail(K):
    on, (a, b) = lit(K), RAIL
    step = (b - a) / 8
    pr.rail(K, a, b, step=step, mends={1: 'oar'})
    xs = pr.rail_posts(a, b, step)
    pr.gloves(K, xs)
    pr.lamp(K, 346, lit=on, power=130)
    # a lifebuoy on the lamp post
    d = D(213)
    g = G('lifebuoy')
    c, z = X(346), 1.72
    n = 28
    for i in range(n):
        t0, t1 = TAU * i / n, TAU * (i + 1) / n
        g.tube([(c + .27 * math.cos(t), d - .17, z + .27 * math.sin(t)) for t in (t0, t1)], .072, paint('#d8483c' if (i // 4) % 2 else '#f0e8d8', .5, .4, .4), 8, False)
    g.build()
    geo.card(pr.placard(('THROW FIRST.', 'SHOUT LATER.'), 250, 96, '#efe6d2', '#a83c38', font_='BowlbyOne-Regular.ttf', pad=.07), c, 2.30, .98, .38, d - .10, .85, name='throw sharp')
    # Arthur's plate, on the rail over his bench; somebody still fills the jar
    g = G('arthur')
    x0, x1, z0, z1 = X(489), X(551), Z(196, d - .1), Z(184.5, d - .1)
    g.box(x0 - .03, x1 + .03, d - .085, d - .05, z0 - .03, z1 + .03, wood('#5a3a30', along='x'))
    g.lathe([(.05, 0), (.055, .02), (.055, .14), (.045, .16), (.05, .18)], X(557), d - .06, 1.10, glass('#cfe8e0', .3), 10)
    kinds = ((-.07, .20, '#e87a9a'), (.02, .26, '#f0d060'), (.08, .18, '#e87a9a'))
    if K.state == 'bench_two':                                   # two people bring flowers, and now they know it
        kinds = ((-.13, .17, '#e87a9a'), (-.05, .30, '#f0d060'), (.0, .19, '#e87a9a'))
        for k, (p, q) in enumerate(((.09, .40), (.17, .30), (.15, .16))):
            c = X(557) + p, d - .09, 1.24 + q
            g.tube([(X(557) + .01, d - .06, 1.14), (X(557) + p * .5, d - .08, 1.24 + q * .35), c], .010, leaf(), 4)
            for e in range(6):
                t = e * TAU / 6 + k
                g.ball(c[0] + .052 * math.cos(t), c[1], c[2] + .052 * math.sin(t), .034, flat('#4a8af0', .8), 7)
            g.ball(c[0], c[1] - .03, c[2], .030, flat('#fff6d8', .8), 7)
    for i, (p, q, cc) in enumerate(kinds):
        g.tube([(X(557), d - .06, 1.14), (X(557) + p * .5, d - .07, 1.24 + q * .3), (X(557) + p, d - .08, 1.22 + q)], .008, leaf(), 4)
        g.ball(X(557) + p, d - .08, 1.24 + q, .042, flat(cc), 7)
    g.build()
    geo.card(plate(), (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0, d - .092, .45, glow=.08, name='arthur sharp')
    # the tenth winter has only just begun: a scarf
    sets = []
    for f in range(6):
        ph = f * TAU / 6
        with grab() as o:
            g = G('scarf noink')
            for k in range(8):                                   # knitted in stripes, limp, its end lifted by the wind
                fn = lambda u, v, k=k: (lambda t: (X(589) + .125 * v + .10 * t * t * (1.2 + math.sin(ph + t * 2)), d - .07 - .04 * math.sin(t * 5 - ph + v) * t, 1.12 - .74 * t + .05 * t * t * math.sin(ph)))((k + u) / 8)
                g.sheet(fn, 3, 2, cloth(('#c8443c', '#f0dcb0')[k % 2]))
            g.build()
        sets.append(o)
    wt._frames(K, 'scarf', sets, 7, 2)
    if on:                                                       # somebody has wound bulbs along the rail
        pts = []
        for p, q in zip(xs, xs[1:]):
            pts += [(X(p + (q - p) * t), d - .10, 1.17 - .10 * 4 * t * (1 - t)) for t in (.1, .3, .5, .7, .9)]
        g = G('rail bulbs')
        pr._bulbs(g, pts, True, (pr.AMBER, pr.WHITE))
        g.build()
        for x in (410, 480, 550):
            light('POINT', (X(x), d - .55, 1.35), 46, '#ffc070', .2).visible_glossy = False
        K.glow(480, 184, 90, '#ffc070', .10)


@art2d.cached
def plate():
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGB', (700, 120), '#b89658')
    d = ImageDraw.Draw(im)
    for i in range(120):
        d.line((0, i, 700, i), fill=tuple(int(v * (1.12 - .34 * i / 120)) for v in (184, 150, 96)))
    d.rectangle((5, 5, 694, 114), outline='#7a5424', width=4)
    f = ImageFont.truetype(geo.font_path('BebasNeue-Regular.ttf'), 54)
    for y, t in ((34, 'FOR ARTHUR, WHO HATED THE SEA'), (86, 'AND CAME EVERY DAY')):
        d.text((350, y), t, fill='#2e1c18', font=f, anchor='mm')
    return im.convert('RGBA')


# ================================================================================================= A Hundred Lamps
@art2d.cached
def panel(v=4):
    """BIG TOP, and which way: Birdie's brush, in a hurry"""
    from PIL import Image, ImageDraw
    W, H = 460, 620
    im = Image.new('RGBA', (W, H), '#fbeccb')
    d = ImageDraw.Draw(im)
    for i in range(0, W, 92):
        d.rectangle((i, 0, i + 45, 40), fill='#d8343c'), d.rectangle((i + 46, H - 30, i + 92, H), fill='#d8343c')
    f = lambda n, q: art2d.font(n, q)
    for t, y, q in (('BIG', 118, 172), ('TOP', 262, 172)):
        g = f('Rye-Regular.ttf', q)
        d.text((W / 2 + 7, y + 7), t, font=g, fill='#f0b440', anchor='mm', stroke_width=4, stroke_fill='#f0b440')
        d.text((W / 2, y), t, font=g, fill='#b41f30', anchor='mm', stroke_width=4, stroke_fill='#b41f30')
    d.line([(400, 382), (250, 372), (110, 384)], fill='#25538a', width=30, joint='curve')
    d.polygon([(46, 386), (140, 330), (134, 440)], fill='#25538a')
    d.line([(300, 398), (322, 440)], fill='#25538a', width=7)                                     # it ran
    for t, y, q in (('DOWN THE STAIRS.', 478, 74), ('MIND THE WEED.', 550, 74)):
        d.text((W / 2, y), t, font=f('BebasNeue-Regular.ttf', q), fill='#3a2030', anchor='mm', stroke_width=1, stroke_fill='#3a2030')
    d.rectangle((3, 3, W - 4, H - 4), outline='#7a2a30', width=10)
    return im


def sandwich(K):
    x, d, w, h, a = X(369), D(223.5), .41, 1.17, .16
    wd = wood('#b8784a', along='z')
    g = G('sandwich')
    for f, y0 in ((1, 0.), (-1, .62)):                           # two boards that lean on each other
        for s in (-1, 1):
            g.tube([(x + s * w, d + y0, .0), (x + s * w, d + y0 + f * a, h + .02)], .026, wd, 6)
    g.poly([(x + w, d + .62, .10), (x - w, d + .62, .10), (x - w, d + .62 - a, h), (x + w, d + .62 - a, h)], wood('#8a5838'))
    g.tube([(x + w + .01, d + .06, .42), (x + w + .03, d + .30, .36), (x + w + .01, d + .56, .42)], .012, wt.manila('#d8b880'), 5)
    g.tube([(x - w - .02, d + a - .02, h + .02), (x + w + .02, d + a - .02, h + .02)], .035, wd, 7)
    for k, (p, l) in enumerate(((.30, .20), (.35, .32), (.41, .16))):                              # weed: whoever carried it up had not minded it
        g.tube([(x + p, d + a - .06, h + .04), (x + p + .02, d + a - .10, h - l * .5), (x + p - .01 * k, d + a - .10, h - l)], [.030, .026, .008], flat('#3f7a4a', .5), 5)
    g.build()
    from scn.shade import picture
    ob = geo.card(panel(), x, h / 2 + .04, w * 2, h - .06, d, .85, glow=.16, name='sandwich sharp')
    for v in ob.data.vertices:                                   # it leans back a little
        v.co.y += (v.co.z / h) * a - .012
    q = light('POINT', (x - .3, d - 1.0, 1.3), 7, '#ffd8a0', .2)
    q.visible_glossy = False


@art2d.cached
def lid_art(v=5):
    """an iron lid that nobody has looked at since 1939, because the bench stands so close"""
    from PIL import Image, ImageDraw
    n = 720
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = n / 2
    E = lambda r, **k: d.ellipse((c - r, c - r, c + r, c + r), **k)
    E(356, fill='#2a2638'), E(334, fill='#6e6680'), E(306, fill='#423c54')
    for i in range(-8, 9):
        for j in range(-8, 9):
            x, y = c + i * 40 + 20 * (j % 2), c + j * 36
            if math.hypot(x - c, y - c) < 280:
                d.polygon([(x - 13, y), (x, y - 8), (x + 13, y), (x, y + 8)], fill='#5c556e')
    E(298, outline='#8a829c', width=6)
    for t, y, q in (('LINE 4.', 236, 212), ('STAFF', 502, 212)):
        f = art2d.font('BebasNeue-Regular.ttf', q)
        L = Image.new('RGBA', (int(f.getlength(t)) + 20, 200), (0, 0, 0, 0))
        e = ImageDraw.Draw(L)
        e.text((14, 108), t, font=f, fill='#1c1828', anchor='lm', stroke_width=3, stroke_fill='#1c1828')
        e.text((8, 98), t, font=f, fill='#e2d6da', anchor='lm', stroke_width=2, stroke_fill='#e2d6da')
        L = L.resize((470 if t[0] == 'L' else 440, 188), Image.LANCZOS)
        im.alpha_composite(L, (int(c - L.width / 2), int(y - 94)))
    return im


@art2d.cached
def soles(v=2):
    """two prints of a rubber boot, wet"""
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.new('RGBA', (300, 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for x, y in ((20, 24), (150, 112)):
        d.ellipse((x, y, x + 92, y + 58), fill=(24, 14, 46, 235)), d.ellipse((x + 92, y + 8, x + 134, y + 50), fill=(24, 14, 46, 235))
        for k in range(4):
            d.line((x + 18 + k * 17, y + 8, x + 18 + k * 17, y + 50), fill=(150, 120, 160, 120), width=5)
    return im.filter(ImageFilter.GaussianBlur(2))


def lid(K):
    x, y, r = X(586), D(230), .93
    g = G('lid frame')
    ir = metal('#6a6278', .5, .6, .5)
    g.lathe([(r + .09, .0), (r + .08, .035), (r + .01, .040), (r, .02)], x, y, 0, metal('#4a4458', .6, .6, .5), 48)
    g.lathe([(r - .02, 0), (r - .01, .05), (r - .06, .062)], x, y, 0, ir, 48)
    for s in (-1, 1):                                            # the ring lies on its side, polished by gloves
        g.ball(x + s * .11, y - .02, .075, .035, ir, 8)
    g.tube([(x + .17 * math.cos(t), y - .02 - .30 * abs(math.sin(t)) * (1 if math.sin(t) > 0 else .15), .095 + .16 * max(0, math.sin(t))) for t in (TAU * i / 26 for i in range(27))], .032, flat('#f0b860', .35), 7)
    g.build()
    geo.floor_card(lid_art(), x, y, (r - .03) * 2, (r - .03) * 2, .064, rough=.5, glow=.10)
    for u, v, a in ((552.5, 227.5, .1), (543, 224.8, -.05)):
        geo.floor_card(soles(), X(u), D(v), .40, .72, .030, rough=.6, rot=a)
    # somebody is at home: a thread of light where the lid does not quite close
    g = G('crack noink')
    m = emit('#ffbe60', 5, 2.4)
    pts = [(x + (r + .015) * math.cos(t), y + (r + .015) * math.sin(t), .052) for t in (math.pi * (1.02 + .36 * i / 14) for i in range(15))]
    g.tube(pts, [.006 + .020 * math.sin(math.pi * i / 14) for i in range(15)], m, 5)
    g.build()
    q = light('POINT', (x - .95, y - .85, .22), 2.2, '#ffb858', .1)
    q.visible_glossy = False


@art2d.cached
def still_does(v=2):
    from PIL import Image, ImageDraw
    im = Image.new('RGBA', (640, 180), '#f2c864')
    d = ImageDraw.Draw(im)
    for i in range(180):
        d.line((0, i, 640, i), fill=tuple(int(v_ * (1.10 - .26 * i / 180)) for v_ in (244, 204, 108)))
    d.polygon([(420, 0), (500, 0), (400, 180), (320, 180)], fill='#ffe9a4')
    d.rectangle((5, 5, 634, 174), outline='#9a6420', width=6)
    d.text((320, 96), 'STILL DOES.', fill='#2e1c18', font=art2d.font('BebasNeue-Regular.ttf', 150), anchor='mm', stroke_width=2, stroke_fill='#2e1c18')
    for x in (32, 608):
        for y in (32, 148):
            d.ellipse((x - 13, y - 13, x + 13, y + 13), fill='#fff4cc', outline='#7a5424', width=3)
            d.line((x - 8, y, x + 8, y), fill='#7a5424', width=4)
    return im


def plaque(K):
    d = D(213) - .10
    x0, x1, z0, z1 = X(540.5), X(572.5), Z(206.4, d), Z(197.6, d)                                    # beside the bench: behind its back nobody could read it
    g = G('plaque')
    g.box(x0, x1, d + .002, d + .03, z0, z1, brass())
    for s in (.2, .8):
        x = x0 + (x1 - x0) * s
        g.box(x - .02, x + .02, d + .01, d + .025, z1 - .02, z1 + .08, brass())
    g.build()
    geo.card(still_does(), (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0, d, .4, glow=.22, name='still does sharp')


def bench_things(K):
    """what a scene lays on Arthur's bench or under it; the bench itself is a prop and stands before the picture"""
    on = 'act4_done & ah:bench'
    sets = [life.bird(K, 'gull', 478, 219, p, 1, D(219) - .02) for p in ('stand', 'look', 'stand', 'look')]

    def patient(i):
        for j, obs in enumerate(sets):
            for o in obs:
                o.hide_render = j != i
    if K.mood == 'open':
        K.anim('bench_gull', geo.bounds([o for q in sets for o in q], 2.), 4, 1.2, patient, extra=True, wait=[2., 7.], requires=on)
    else:
        patient(-1)
    with grab() as o:                                            # his half: a cushion with an anchor. He will not say who made it
        g = G('cushion')
        x, d, z = X(508), D(225) + .30, .475
        c, n = cloth('#e8dcc0'), flat('#234a86', .8)
        g.slab([(x + .19 * math.copysign(abs(math.cos(t)) ** .5, math.cos(t)), z + .13 + .13 * math.copysign(abs(math.sin(t)) ** .55, math.sin(t))) for t in (TAU * e / 28 for e in range(28))], d - .05, d + .05, c)
        y = d - .06
        g.tube([(x, y, z + .21), (x, y, z + .06)], .014, n, 6)
        g.tube([(x - .045, y, z + .175), (x + .045, y, z + .175)], .012, n, 6)
        g.tube([(x + .085 * math.cos(t), y, z + .125 + .075 * math.sin(t)) for t in (math.pi * (1.08 + .84 * i / 10) for i in range(11))], .014, n, 6)
        g.ring(x, 0, z + .222, .010, .024, y - .01, y + .01, n, 12)
        g.build()
    K.sprite('bench_cushion', 'still', 508, 212, o, z=21, requires='never')
    with grab() as o:                                            # side by side, in the order in which they were taken off
        g = G('boots')
        rub, lea = paint('#3a7a52', .3, .25, .3), paint('#7a2c3a', .25, .3, .3)
        for i, u in enumerate((498.5, 503.0)):
            x, d = X(u), D(224.5)
            g.lathe([(.055, 0), (.060, .10), (.066, .30), (.074, .31), (.068, .33), (.05, .32)], x, d + .06, .03, rub, 14)
            g.ball(x + .045, d + .02, .055, .085, rub, 12, rz=.055, ry=.075)
            g.box(x - .07, x + .13, d - .06, d + .13, 0, .022, flat('#f0dcb0', .8))
        for i, u in enumerate((512.0, 516.4)):
            x, d = X(u), D(224.5)
            g.lathe([(.040, 0), (.043, .08), (.050, .19), (.046, .20)], x, d + .05, .03, lea, 12)
            g.ball(x + .040, d + .02, .045, .070, lea, 12, rz=.040, ry=.055)
            g.box(x - .055, x - .015, d - .01, d + .09, 0, .035, flat('#2a1820', .6))
            for k in range(3):
                g.ball(x + .028, d + .0, .09 + .05 * k, .013, flat('#fff0c8', .3), 6)
        g.build()
    K.sprite('bench_shoes', 'still', 508, 226, o, requires='never')


def P(u, y, d):
    return X(u), d, Z(y, d)


def on_the_water(K):
    """near water: an old breakwater that walks out into the light, a seal, a sail, and the barge nobody has asked about yet"""
    on = lit(K)
    g, f = G('groyne'), G('groyne foam noink flat')
    tar = wood('#4a343c', along='z', grime=.3)
    for i in range(10):
        t = i / 9
        u, y, h, w, d = 604 - 60 * t ** .7, 204 - 38 * t ** .7, 15 * (1 - t) ** 1.2 + 2.6 + (i * 7 % 5) * .8 * (1 - t), 3.4 * (1 - t) + .8, 1.6 + i * .45
        c = P(u, y, d)
        g.tube([c, P(u + .4, y - h, d)], w / 56, tar, 8)
        for k, e in ((1.5, .5), (-1.2, .9)):
            f.poly([P(u - w * 1.5, y + e, d - .1), P(u + w * 1.8 * k, y + e + .3, d - .1), P(u, y + e + .9 * (1.1 - t), d - .1)], flat('#5a62b0' if on else '#ffd2a0', .5))
        if i == 3:
            life.alive(K, 'gull_far', 'gull', u, y - h, face=-1, d=d, k=.5, poses=('stand', 'look', 'look', 'stand'), wait=(3., 9.))
    g.build(), f.build()
    # the seal
    sets, u, y, d = [], 300., 172., 5.
    skin, rim, muzzle = flat('#3a3664' if on else '#6a4a62', .5), flat('#8a78c0' if on else '#ffb888', .5), flat('#5a5490' if on else '#a47a84', .6)
    wave = emit('#9a90e0' if on else '#ffdca8', 1., .9)
    for up, look in ((0, 0), (3, 0), (7, 0), (9, 0), (9, 1), (9, 1), (9, 0), (6, 0), (2, 0)):
        with grab() as o:
            g = G('seal noink')
            if up:
                dome = lambda rx, h, cx=0., n=16: [(cx * math.sin(math.pi * k / n) + rx * math.copysign(abs(math.cos(math.pi * k / n)) ** .8, math.cos(math.pi * k / n)), h * math.sin(math.pi * k / n) ** .75) for k in range(n + 1)]
                g.poly([P(u + a, y - b, d) for a, b in dome(4.3, up, look * .9)], skin)
                g.poly([P(u + a - .1, y - b, d + .02) for a, b in dome(4.9, up + .5, look * .9 - .2)], rim)
                if up > 5:
                    e = lambda cx, cy, rx, ry, dd, m: g.poly([P(u + cx + rx * math.cos(TAU * k / 14), y - cy + ry * math.sin(TAU * k / 14), d - dd) for k in range(14)][::-1], m)
                    e(look * 1.7, up * .40, 2.1, 1.5, .02, muzzle)
                    e(look * 2.0, up * .50, .75, .5, .04, flat('#140e18', .3))
                    for sd in (-1, 1):
                        e(sd * 1.95 + look * 1.3, up * .66, .72, .82, .03, flat('#0e0a14', .1))
                        e(sd * 1.95 + look * 1.3 - .2, up * .66 + .3, .24, .24, .05, flat('#fff0dc'))
                        for q in (-.4, .3):
                            g.tube([P(u + look * 1.7 + sd * 1.2, y - up * .38, d - .05), P(u + look * 1.7 + sd * 3.6, y - up * .38 - q, d - .05)], .005, flat('#f0d8d0'), 3)
            r = 7. + up * .35
            for a, b, e in ((-r, r, .5), (-r * .6, r * 1.3, 1.9)):
                g.poly([P(u + a, y + e, d - .05), P(u + (a + b) / 2, y + e + .7, d - .05), P(u + b, y + e, d - .05), P(u + (a + b) / 2, y + e - .15, d - .05)], wave)
            g.build()
        sets.append(o)
    wt._frames(K, 'seal', sets, 3, 2, wait=[9., 20.])
    if not on:
        ss.afloat(K, 'sails', 112, 156.5, 'dusk', size=13, to=(40, 0), period=120)
    ss.afloat(K, 'barge', 384, 157.5, 'night' if on else 'dusk', size=26, to=(5, 0), period=70, requires='stage>=a4_fair', unless='act4_done')
    if on:
        ss.turn(K, 'night', 'steps', speed=4)
    wt.live_water(K, 80, 616, 153, 181, 'night' if on else 'evening', shimmer=False, behind=True)


# ================================================================================================= the ticket house, x 620 to 800
def tickets(K):
    on, back = lit(K), K.state == 'tuck_back'
    pr.ticket_house(K, 710, open=back, lit=on, card='BACK' if back else 'BACK IN 5 MINUTES', power=80)
    d = D(217)
    if on:
        g = G('lantern')
        if not back:
            g.quad(X(689), X(741), 1.12, 2.16, d + .062, emit('#ffb85c', 1.6, 1.35))
        g.lathe([(.37, 1.21), (.415, 1.27), (.30, 1.36)], X(710), d + 1.49, 2.95, emit('#ffc468', 3, 2.2), 12)
        g.build()
        light('POINT', (X(710), d - 1.3, 1.5), 70, '#ffb860', .3).visible_glossy = False
    if back:                                                     # his gloves are off: he is staying
        g = G('gloves on the sill')
        for i in range(2):
            g.lathe([(.035, 0), (.05, .02), (.045, .09), (.02, .11)], X(705 + i * 5), d - .13, 1.02, cloth('#f4efe6'), 9)
        g.build()
    # nine years of newspapers, and today's milk
    r = random.Random(5)
    g = G('papers')
    for i in range(9):
        a = r.uniform(-.09, .09)
        g.rbox(X(676) + r.uniform(-.02, .02), d - .20, .042 * i, .46, .30, .040, a, flat(hexmix('#c89c5c', '#f0e8d8', i / 8), .9))
    g.lathe([(.05, 0), (.055, .02), (.055, .15), (.03, .21), (.03, .26)], X(757), d - .14, 0, flat('#f0ece0', .25), 12)
    g.lathe([(.034, 0), (.034, .02), (0, .025)], X(757), d - .14, .26, flat('#c84a3a', .4), 10)
    g.build()
    geo.card(pr.placard(('NONE TODAY', 'THANK YOU'), 150, 90, '#f4ecd8', '#3a4a8a', font_='PermanentMarker-Regular.ttf', border=False, pad=.06), X(757) + .30, .13, .34, .21, d - .15, .85, rot=.06, name='milk note sharp')


# ================================================================================================= the arch, x 860 to 1080
def entrance(K):
    on, bunt = lit(K), K.state == 'bunting'
    pr.arch(K, 860, 1080, lit=on, bunting=on or bunt, power=150)
    if not on:                                                   # one bulb out of three hundred never gave up
        dd = D(217) + .55
        with grab() as o:
            g = G('last bulb')
            g.ball(X(970), dd - .70, Z(158.6, dd - .70), .062, emit('#ffd27a', 9, 4.), 10)
            g.build()
            light('POINT', (X(970), dd - .95, Z(158.6, dd - .70)), 9, '#ffc060', .05)
        K.flicker('last_bulb', (961, 979, 150, 168), o, 'buzz', every=[4, 11])
        K.glow(970, 158.6, 15, '#ffc868', .16, link='last_bulb')
    # behind it a landing on piles; the rail is a rope
    pr.deck(K, 884, 1056, 187, 208.3, wet=.4, mirror=False)
    y, d = 189, D(189)
    m, rope = wood('#8a6a54', along='z'), wt.manila()
    g, xs = G('landing'), [891, 930, 970, 1010, 1049]
    for x in xs:
        g.lathe([(.085, 0), (.08, .85), (.10, .87), (.10, .93), (.03, .99)], X(x), d, 0, m, 10)
    for a, b in zip(xs, xs[1:]):
        for z in (.78, .42):
            g.wire((X(a), d - .09, z), (X(b), d - .09, z), .13, .022, rope)
    g.build()
    dm = D(203.5)                                                # MIND THE SEA stands on the landing, low enough for new flags to hang above it
    g = G('mind legs')
    for q in (-.36, .36):
        g.tube([(X(1031) + q, dm, 0), (X(1031) + q * .97, dm + .10, .74)], .022, m, 6)
        g.tube([(X(1031) + q, dm + .42, 0), (X(1031) + q * .97, dm + .12, .72)], .018, m, 5)
    g.build()
    geo.card(pr.placard(('MIND', 'THE SEA'), 170, 110, '#efe4cc', '#1f3a52', font_='BowlbyOne-Regular.ttf', pad=.08), X(1031), .43, .98, .62, dm - .03, .85, rot=.03, name='mind sharp')
    if on:                                                       # gold on the stones before the arch
        for x, w in ((970, 230), (712, 110)):
            q = light('AREA', (X(x), -3.2, 5.2), w, '#ffae48', 1.6)
            geo.aim(q, (X(x), -4.6, 0))
            q.visible_glossy = False
    if bunt:
        ladders(K)


def ladders(K):
    d, y0 = D(219), 219
    w = wood('#c89a5e', along='z', grime=.25)
    H = 78 / 26.63
    for i, x in enumerate(LADDERS):
        g, c, lean = G('ladder'), X(x), .045
        q = lambda s, t: (c + s * (.25 - .054 * t), d + lean * t, H * t)
        for s in (-1, 1):
            g.tube([q(s, 0), q(s, 1)], .032, w, 6)
        for k in range(9):
            t = (5 + 9 * k) / 78
            a, b = q(-1, t), q(1, t)
            g.tube([a, b], .022, wood('#dcb478', along='x', grime=.15), 6)
        if i in (1, 2):                                          # a pot of paint, a bag of bulbs on a hook
            p = q(1 if i == 2 else -1, .30)
            g.lathe([(.075, 0), (.085, .16), (.09, .16)], p[0], d - .11, p[2] - .20, paint('#e0d8c8', .5, .4, .4) if i == 1 else cloth('#d8c8a0'), 12)
            g.tube([(p[0] - .08, d - .11, p[2] - .05), (p[0], d - .09, p[2] + .03), (p[0] + .08, d - .11, p[2] - .05)], .007, steel(), 4)
        g.build()
    g, a, b, r = G('bulb crate'), X(956), X(985), random.Random(2)         # new bulbs, bedded in straw
    m = wood('#c09a68', along='x', grime=.2)
    g.box(a, b, d, d + .42, 0, .10, m)
    for z in (.13, .26):
        g.box(a, b, d - .012, d + .02, z, z + .11, m)
        g.box(a, b, d + .40, d + .43, z, z + .11, m)
    for x in (a, b - .05):
        g.box(x, x + .05, d - .025, d + .44, 0, .40, m)
    g.box(a + .05, b - .05, d + .03, d + .39, .10, .30, cloth('#d8b868'))
    for i in range(13):
        g.ball(a + .12 + .066 * i + r.uniform(-.01, .01), d + .08 + .10 * (i % 3), .34 + .03 * (i % 2), .052, flat(('#f4e8c8', '#f0a0a8', '#a8d0e0', '#f4d070')[i % 4], .2), 8)
    g.build()
    geo.card(pr.placard(('NEW',), 110, 60, '#f0e2b8', '#a83c38', font_='BowlbyOne-Regular.ttf', pad=.07), (a + b) / 2, .20, .42, .23, d - .03, .85, rot=-.04, name='bulbs sharp')


# ================================================================================================= the end of Kettle Street, x 1090 to 1280
def east_end(K):
    on = lit(K)
    o = pr.shelter(K, 1135, h=2.8, lit=on, bench=False, timetable=False)
    old = {glass('#a8ccc8', .35, dirt=.55): paint('#7fa8a4', .35, .5, .6, under='#5a7a78'), glass('#c0dcd8', .35, dirt=.30): clear()}
    for q in o:                                                  # whitewashed roof, clean panes with a glint: dusty glass is all grain in this light
        for sl in getattr(q, 'material_slots', ()):
            sl.material = old.get(sl.material, sl.material)
    g = G('glints noink flat')
    for u, y, h in ((1097, 150, 7), (1100, 149, 11), (1117, 146, 6), (1121, 147, 9), (1147, 145, 8)):
        g.poly([P(u, y + h, 1.05), P(u + 1.1, y + h, 1.05), P(u + 1.1 + h * .45, y, 1.05), P(u + h * .45, y, 1.05)], emit('#7a80c0' if on else '#ffe8c8', 1., .8))
    g.build()
    d, x, z = D(217) - .04, X(1170), Z(170, D(217))              # the timetable stands clear of the new bus stop
    g = G('timetable frame')
    g.box(x - .35, x + .35, d - .02, d + .03, z - .52, z + .52, pr._iron('#457c78'))
    g.build()
    geo.card(pr.placard(('1979', 'KETTLE ST|7.10', 'HARBOR|8.40', 'EVERY DAY', 'EXCEPT DAYS'), 210, 310, '#efe6cc', '#3a4a6a', head='#b04038', wear=.5), x, z, .62, .94, d - .035, .8, name='times sharp')
    geo.card(art2d.graffiti('ha', 'tag', ('#2f50b0', '#2f50b0', '#2f50b0')), x + .21, z + .345, .22, .19, d - .042, .8, name='ha sharp')
    f = Face(1203, 1350, 34, brick('#9a5444', '#7a4038', grime=.9, soot=.3), trim=stone('#c0a890'), name='gable')
    f.quoins()
    f.win(1261, 76, 16, 27, lit=True, fill='person', who='townc', head='hood', cloth_='#e0b85a')
    f.planter(1261, 104.5)
    f.pipe(1207, 40)
    f.cornice(h=.34, proj=.28, teeth=False)
    f.roof(1.8)
    f.done()
    w = Face(1203, 1350, 34, name='gable bills')
    w.picture(ghost_ad(), 1230, 73, 1.02, 1.36, 0, fade=.42)
    w.picture(art2d.label('KETTLE STREET', '#1e4a6a', '#f0e8d8'), 1246, 119, 1.95, .36)
    g = G('gable roof')
    chimney(g, 1236, 34, 1.0, .9, 1.2, 3, smoke=True)
    aerial(g, 1262, 34, .9, 1.5, bend=.7)
    g.build()
    pr.tally_panel(K, 1190, 1280)
    geo.card(still(), X(1235), Z(133.6, D(217)), X(74), .31, D(217) - .012, .9, name='still sharp')
    if on:
        light('POINT', (X(1238), -1.3, 3.6), 60, '#ffb868', .2).visible_glossy = False


@art2d.cached
def still():
    """white brush on tar: somebody looked through the gap every now and then and wrote down what there was to report"""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGBA', (780, 100), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((440, 50), 'SEA STILL THERE', fill=(248, 240, 224, 235), font=ImageFont.truetype(geo.font_path('PermanentMarker-Regular.ttf'), 72), anchor='mm')
    d.line([(108, 50), (18, 50)], fill=(248, 240, 224, 235), width=13)
    d.line([(50, 20), (14, 50), (50, 80)], fill=(248, 240, 224, 235), width=13)
    return im


@art2d.cached
def ghost_ad():
    """an old painted advertisement nobody could see from the street while the fence stood"""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGBA', (310, 405), (222, 196, 150, 235))
    d = ImageDraw.Draw(im)
    d.rectangle((9, 9, 300, 395), outline='#a83c38', width=9)
    for t, y, w, c, fn in (('THE SEA', 70, 250, '#2f5a6a', 'BowlbyOne-Regular.ttf'), ('END OF', 150, 170, '#a83c38', 'BowlbyOne-Regular.ttf'), ('THE STREET', 205, 250, '#a83c38', 'BowlbyOne-Regular.ttf'),
                           ('OPEN DAILY', 345, 230, '#2f5a6a', 'BowlbyOne-Regular.ttf')):
        s = 20
        while ImageFont.truetype(geo.font_path(fn), s + 1).getlength(t) < w:
            s += 1
        d.text((155, y), t, fill=c, font=ImageFont.truetype(geo.font_path(fn), s), anchor='mm')
    for i in range(3):                                           # three waves
        d.line([(50 + k * 5, 258 + i * 18 + 6 * math.sin(k * .55 + i)) for k in range(43)], fill='#2f5a6a', width=7)
    return im


# ================================================================================================= air, front pieces
def front(K):
    """dark pieces between us and the fight"""
    with grab() as o:
        g = G('fg rope rail')
        m, d = wood('#5a4640', along='z'), D(386)
        for x in (250, 330, 410):
            g.lathe([(.13, 0), (.12, .95), (.15, .98), (.15, 1.06), (.04, 1.14)], X(x), d, 0, m, 12)
        for a, b in ((250, 330), (330, 410)):
            g.wire((X(a), d - .13, .84), (X(b), d - .13, .84), .20, .035, wt.manila())
        g.build()
        life.bird(K, 'gull', 330, SY(1.14, d), d=d, pose='look', face=-1)
    K.front('ropes', [(330, 386)], o, parallax=1.22, dark=.42)
    with grab() as o:
        g, d = G('fg deckchair'), D(388)
        c, w = X(690), wood('#7a5a44', along='z')
        for s in (-.34, .34):
            g.tube([(c + s, d - .30, 0), (c + s, d + .42, 1.18)], .035, w, 6)
            g.tube([(c + s * .9, d + .42, 0), (c + s * .9, d - .36, .62)], .035, w, 6)
        g.sheet(lambda u, v: (c - .30 + .60 * u, d + .40 - .70 * v + .0, 1.14 - .80 * v - .16 * math.sin(math.pi * v)), 6, 10, cloth('#a83c44', '#e8d8b8', .12))
        g.build()
    K.front('deckchair', [(690, 388)], o, parallax=1.26, dark=.42)
    with grab() as o:
        g, d = G('fg urn'), D(392)
        m = pr._plaster('#b8a898')
        g.box(X(1090) - .30, X(1090) + .30, d - .3, d + .3, 0, .52, m)
        g.build()
        g = G('fg grass noink')
        pr.urn(g, X(1090), d, .52, 'grass', .7, m)
        g.build()
    K.front('urn', [(1090, 392)], o, parallax=1.28, dark=.42)
    with grab() as o:                                            # the other end of the last kerb: what stands here is in front of everybody
        g = G('fg bollard')
        bollard(g, X(EDGE + 1), D(357))
        g.build()
    K.front('bollard', [(EDGE + 1, 357)], o, parallax=1.0, dark=.62)


def air(K):
    on = lit(K)
    K.add_life('birds', y=[14, 74], rate=.08, tint='#6a5a9a' if on else '#ffd8c0')
    K.add_life('pigeons', x=664 if K.state == 'lid' else 560, y=236, count=3, file='../_life/gull2.webp')
    K.add_ambient('paper', 620, 300, w=520)
    if on:
        for x, y, r, c, e in ((155, 112, 80, '#ffb8d0', .10), (300, 200, 40, '#ffc070', .08), (346, 124, 44, '#ffd08a', .20), (28, 150, 44, '#ffc070', .10)):
            K.glow(x, y, r, c, e)

    else:
        K.glow(SUN_X, 196, 92, '#ffc070', .20)
        K.glow(SUN_X, 250, 70, '#ffb060', .13)
        K.glow(1261, 92, 24, '#ffc070', .10)
        K.add_ambient('dust_motes', 120, 150, w=360, h=120)


def build(K):
    ground(K)
    on_the_water(K)
    west_end(K)
    view_rail(K)
    tickets(K)
    entrance(K)
    east_end(K)
    for n, fn in (('sandwich', sandwich), ('lid', lid), ('plaque', plaque)):
        if K.state == n or (n == 'plaque' and K.state == 'bench_two'):
            fn(K)
    bench_things(K)
    front(K)
    air(K)
