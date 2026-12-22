"""Rail Spur, the longest yard of the works.

THE PICTURE: rails, and one warm window. A long blue evening full of steel that has stopped rolling: an old engine at her shed, a cut of
wagons, the signal gantry, the wheel shop, the tunnel. In the middle of it the Yard Canteen, a low brick house under a teapot made of
boiler plate, and its spout really steams.

THE LIGHT: cold blue-grey from the left, the last ember of the sun from the right on whatever stands high (teapot, gantry, cabin roof, gable).
Warm places from left to right, none like the other: a lamp-lit shed behind the engine, the canteen, a reading lamp in a boxcar, the cabin
on its brick legs, a wheel tyre at red heat on its crane, the string of bulbs that goes into the tunnel.

THE STORIES
* AGNES, the oldest engine, is being made ready again by people who are not paid for it. A birch has grown out of her chimney:
  SHE CAN GO. THE TREE STAYS.
* The bench of sleepers under the canteen window: a game of chess with nuts and bolts for pieces, left standing. RAY TO MOVE. HANDS OFF.
  Ray Dukes was the foreman; nobody has touched it since. In the wheel shop's wall his locker stands open and empty, with fresh flowers.
* A boxcar that will never leave again is a lending library: BRING THEM BACK DRY.
* Switch House 4 has a letter slot that is only used on Fridays. While Gus is held there its cabin is dark and one window is boarded up,
  with light in the cracks.
* The wheel shop has been SOLD for weeks. It goes on making wheels.
"""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from kit import art2d
from kit import life
from kit import street as st
from kit import vehicles as vh
from kit import works as wk
from kit.arch import *
from scn import geo
from scn.all import *

PREVIEW = ['nico', 'yard_brawler', 'townb', 'yard_heavy', 'tess', 'yard_brawler']
STATES = dict(
    tunnel_chained=dict(region=(1744, 1876, 92, 262), requires='!boss_otto'),            # "Otto's crew chained the tunnel."
    switch_dark=dict(region=(1036, 1264, 18, 270), requires='!rescued_gus'),             # they hold Gus here: cabin dark, window boarded
    foundry_bolted=dict(region=(1878, 1920, 100, 250), requires='!rescued_gus'),         # "The foundry doors are bolted."
    eli_gone_a=dict(region=(599, 618, 142, 167), requires='boss_rook'),               # Eli is home
)
SUNLIT = [(716, 1010, 262, 300), (1262, 1300, 256, 330), (330, 396, 268, 318)]


def SHADE(K):
    """the ember reaches only what stands above this line"""
    return [(-140, 74), (400, 74), (401, 96), (700, 96), (701, 108), (1040, 108), (1041, 70), (1300, 70), (1301, 60), (1400, 60), (1500, 48), (1600, 60),
            (1700, 60), (1701, 72), (2060, 72)]


def own(K, seed):
    """a part that changes with the story throws its own dice"""
    old, K.rng = K.rng, random.Random(seed)
    return old


# ================================================================================================= flat pictures of this room
@art2d.cached
def words_png(lines, bg='#e9e2d0', fg='#23222c', font_='BebasNeue-Regular.ttf', w=360, h=140, edge=None, v=2):
    """a plate or a board: lines = words, or (words, colour, share of the height[, font])"""
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    if edge:
        d.rectangle((3, 3, w - 4, h - 4), outline=edge, width=max(4, h // 28))
    rows = [(q, fg, 1.) if isinstance(q, str) else q for q in lines]
    m = h * .10
    tot, y = sum(r[2] for r in rows), m
    for t, c, k, *fo in rows:
        hh = (h - 2 * m) * k / tot
        f = art2d.fit(d, t, fo[0] if fo else font_, w * .88, int(hh * 1.02))
        d.text((w / 2, y + hh / 2), t, font=f, fill=c, anchor='mm')
        y += hh
    return im


@art2d.cached
def sheet_png(v=2):
    """a bed sheet with one painted word; the question mark came later and from somebody else"""
    im = Image.new('RGBA', (380, 200), '#d9d6cc')
    d = ImageDraw.Draw(im)
    for x in (92, 190, 286):
        d.line((x, 0, x + 6, 200), fill='#c4c2ba', width=5)
    f = art2d.font('PermanentMarker-Regular.ttf', 96)
    d.text((160, 100), 'STRIKE', font=art2d.fit(d, 'STRIKE', 'PermanentMarker-Regular.ttf', 288, 110), fill='#b02a26', anchor='mm')
    d.text((342, 92), '?', font=art2d.font('PermanentMarker-Regular.ttf', 170), fill='#2a3a6a', anchor='mm')
    for x in (60, 178, 250):
        d.line((x, 140, x + 2, 140 + 26), fill='#b02a26', width=5)
    return im


@art2d.cached
def steam_png(v=2):
    """a wet pane: grey breath, denser at the bottom, one place wiped clear by a sleeve"""
    w, h = 360, 220
    im = Image.new('L', (w, h), 0)
    p = im.load()
    for y in range(h):
        for x in range(w):
            p[x, y] = int(26 + 84 * (y / h) ** 1.6 + 40 * max(0, abs(x / w - .5) * 2 - .7))
    d = ImageDraw.Draw(im)
    d.ellipse((60, 50, 196, 168), fill=6)
    d.ellipse((120, 40, 224, 140), fill=6)
    im = im.filter(ImageFilter.GaussianBlur(7))
    o = Image.new('RGBA', (w, h), '#e8e2d6')
    o.putalpha(im)
    return o


@art2d.cached
def panel_png(v=3):
    """track diagram over the lever frame"""
    w, h = 900, 230
    im = Image.new('RGB', (w, h), '#1d3a3a')
    d = ImageDraw.Draw(im)
    c = '#c8d6c0'
    for y in (60, 120, 180):
        d.line((30, y, w - 30, y), fill=c, width=7)
    for a, b, s, e in ((150, 60, 230, 120), (330, 120, 410, 180), (520, 120, 600, 60), (690, 180, 770, 120)):
        d.line((a, b, s, e), fill=c, width=7)
    r = random.Random(8)
    for i in range(22):
        x, y = 60 + r.random() * (w - 120), r.choice((60, 120, 180))
        d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=r.choice(('#ff4a34', '#4ae07a', '#4ae07a', '#ffc848')))
    d.rectangle((0, 0, w - 1, h - 1), outline='#8a7a4a', width=9)
    return im


@art2d.cached
def mist_png(v=2):
    im = Image.new('L', (300, 160), 0)
    d = ImageDraw.Draw(im)
    r = random.Random(3)
    for _ in range(26):
        x, y, q = r.gauss(150, 48), r.gauss(96, 18), r.uniform(18, 40)
        d.ellipse((x - q * 1.5, y - q * .6, x + q * 1.5, y + q * .6), fill=r.randint(20, 58))
    o = Image.new('RGBA', im.size, '#aeb9cc')
    o.putalpha(im.filter(ImageFilter.GaussianBlur(17)))
    return o


@art2d.cached
def paws_png(v=2):
    im = Image.new('RGBA', (420, 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i in range(9):
        x, y = 24 + i * 45, 110 + 44 * math.sin(i * .7) + (16 if i % 2 else -16)
        d.ellipse((x - 8, y - 8, x + 8, y + 8), fill='#3c3840c8')
        for a in (-.9, -.3, .3, .9):
            d.ellipse((x + 13 * math.cos(a) - 4, y + 13 * math.sin(a) - 4, x + 13 * math.cos(a) + 4, y + 13 * math.sin(a) + 4), fill='#3c3840c8')
    return im


@art2d.cached
def glove_png(v=2):
    """one left glove"""
    im = Image.new('RGBA', (220, 180), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c, k = '#c89a4a', '#8a6430'
    for x, y, a, b in ((92, 26, 118, 96), (118, 16, 144, 96), (144, 24, 170, 96), (170, 44, 192, 100)):
        d.rounded_rectangle((x, y, a, b), 12, fill=c, outline=k, width=4)
    d.line((94, 116, 52, 76), fill=k, width=34)
    d.line((94, 116, 54, 78), fill=c, width=26)
    d.rounded_rectangle((88, 78, 194, 136), 14, fill=c)
    d.rectangle((94, 134, 188, 166), fill='#b8402e', outline=k, width=4)
    return im


def plate(lines, u, y, w, h, d=-.02, rot=0., **k):
    """an enamel plate or a hand-painted board: centre on screen, size in units"""
    return geo.card(words_png(lines, w=int(w * 9), h=int(h * 9), **k), X(u), Z(y, d), X(w), X(h) / core_ct(), y=d, rot=rot, name='card sharp')


def core_ct():
    return math.cos(math.radians(18.))


# ================================================================================================= ground
def ribbon(g, pts, off, w, z, mat):
    """flat strip along pts = [(x, y, half gauge)], off = -1 / 1 which rail; wider where it runs along the picture, or it would vanish"""
    q = []
    for i, (x, y, hg) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        l = math.hypot(tx, ty) or 1.
        nx, ny = -ty / l, tx / l
        ww = w * (.5 + 1.1 * abs(tx / l))
        cx, cy = x + nx * hg * off, y + ny * hg * off
        q.append(((cx - nx * ww, cy - ny * ww, z), (cx + nx * ww, cy + ny * ww, z)))
    for a, b in zip(q, q[1:]):
        g.poly([a[0], b[0], b[1], a[1]], mat)


def sunk_track(g, pts, r, step=.58):
    """rails and sleepers trodden into the ash: nothing stands up, people fight on it"""
    rail, flange = metal('#8f929c', .50, .25, .4), flat('#4b474e', .95)
    slp = [flat(c, .95) for c in ('#66606a', '#6b656c', '#625c66', '#6f6a70')]
    run = 0.
    for a, b in zip(pts, pts[1:]):
        l = math.hypot(b[0] - a[0], b[1] - a[1])
        while run < l:
            t = run / l
            x, y, hg = (a[i] + (b[i] - a[i]) * t for i in range(3))
            tx, ty = (b[0] - a[0]) / l, (b[1] - a[1]) / l
            nx, ny, e = -ty, tx, hg + .22 + r.uniform(-.25, .12)
            h = r.uniform(.07, .11)
            if r.random() < .16:                                          # this one has gone under
                run += step
                continue
            g.poly([(x - nx * e - tx * h, y - ny * e - ty * h, .004), (x - nx * e + tx * h, y - ny * e + ty * h, .004),
                    (x + nx * e + tx * h, y + ny * e + ty * h, .004), (x + nx * e - tx * h, y + ny * e - ty * h, .004)], r.choice(slp))
            run += step * r.uniform(.94, 1.06)
        run -= l
    for s in (-1, 1):
        ribbon(g, pts, s, .13, .008, flange)
        ribbon(g, pts, s, .055, .013, rail)


def ground(K):
    st.floor(K, wk.cinder('#77747c', (D(299), D(286), D(312)), wet=.34), back=9., name='ground')
    r = random.Random(12)
    main = D(299)
    g = G('main track noink flat')
    sunk_track(g, [(X(-60), main, 1.5), (X(K.W + 60), main, 1.5)], r)
    g.build()
    g = G('branch noink flat')                                           # out of the tunnel and round into the main line
    p = []
    a, b, c = (X(1810), -.2), (X(1810), main), (X(1520), main)
    for i in range(29):
        t = i / 28
        x = a[0] * (1 - t) ** 2 + 2 * b[0] * t * (1 - t) + c[0] * t * t
        y = a[1] * (1 - t) ** 2 + 2 * b[1] * t * (1 - t) + c[1] * t * t
        p.append((x, y, .72 + .78 * t ** 2))
    n0 = len(g.v)
    sunk_track(g, p, r)
    g.shift(dz=.003, start=n0)
    g.build()
    # edge of the yard towards the viewer: old sleepers, then the dark
    g = G('near edge')
    u = -40
    while u < K.W + 40:
        w = r.uniform(62, 88)
        g.box(X(u) + .02, X(u + w) - .02, D(351), D(346), -.1, .05 + r.uniform(0, .02), wood(r.choice(('#4a4248', '#524648', '#443e46')), .8, .95, .8))
        u += w
    g.build()
    for u, y, w, h in ((640, 262, 46, 8), (1206, 334, 54, 9), (1672, 330, 38, 7), (930, 330, 30, 6)):
        st.puddle(K, u, y, w, h, z=0., alpha=.18, tint='#2c3448')
    for i, (u, y, w) in enumerate(((180, 236, 40), (226, 262, 22), (1330, 262, 30), (1470, 330, 34), (800, 268, 26), (1096, 262, 24))):
        st.splat(K, u, y, w, w * .24, color='#35323c', i=i, z=.002)
    # old ash, old spills: large and quiet
    for i, (u, y, w, h, c) in enumerate(((110, 246, 150, 15, '#6c6872'), (520, 322, 220, 17, '#6a6670'), (590, 246, 170, 12, '#868088'), (900, 252, 200, 14, '#6a6670'), (1150, 244, 130, 10, '#847e84'),
                                         (1360, 326, 230, 18, '#6c6872'), (1700, 262, 150, 15, '#6a6670'), (300, 270, 190, 13, '#847e86'), (1010, 324, 160, 14, '#868088'), (1830, 330, 180, 14, '#6c6872'))):
        st.splat(K, u, y, w, h, color=c, i=i % 5, z=.001, rough=.95)
    # what the lit windows lay on the ash
    for u, p in ((455, 46), (550, 70), (651, 46)):
        light('SPOT', (X(u), -.5, 3.1), p * 7., '#ffb868', .25, (math.radians(-28), 0, 0), spot=74)
    # the glove the canteen's notice board is asking for
    geo.floor_card(glove_png(), X(1236), D(299), .50, 1.55, .02, name='floor noink flat')
    # dog prints and a chewed ball: somebody waits for trains here
    geo.floor_card(paws_png(), X(1588), D(247), 2.3, 1.7, .005, name='floor noink flat')
    g = G('ball')
    g.ball(X(1622), D(233), .06, .06, flat('#a8643a', .8), 10)
    g.build()
    g = G('coal fan noink')                                              # what falls off the shovel between bunker and kitchen door
    for _ in range(130):
        q = abs(r.gauss(0, .42))
        g.ball(X(684) + r.gauss(0, .35) - q * .6, -.10 - q * 1.3, .01, r.uniform(.012, .04), flat('#24222a', .6), 5)
    g.build()
    st.litter(K, 0, K.W, 46, ('wall',))
    for u in (268, 394, 704, 796, 1046, 1064, 1238, 1262, 1290, 1452, 1556, 1700, 1756, 1868):
        st.weeds(K, u, 9, 9, h=r.uniform(.14, .30))


# ================================================================================================= 0..400: AGNES at Shed 5
def engine_shed(K):
    d = 4.1
    f = wk.Shed(-40, 404, 62, '#66758a', rust=.5, d=d, other='#7b8494', name='shed five')
    wk.bay(K, f, 84, 246, 86, open=.9, fill='lamps', color='#6a4a44', number='5', name='shedbay', power=260, wicket=False, who=0)
    wk.panes(f, 34, 98, 56, 44, broken=.2, e=.9)
    wk.panes(f, 306, 100, 58, 40, e=1.25)
    wk.panes(f, 374, 100, 50, 40, broken=.25, e=.5)
    wk.wallname(f, 'SHED 5', 360, 84, .44, wear=.15, w=2.2)
    f.pitched(36, drops=(-10, 262))
    wk.lantern(K, f.g, 92, 236, 18, 35, d=d + 1.6, smoke=2)
    wk.flue(K, f.g, 344, 48, d=d + 1.1, h=1.9, smoke=.5)
    f.done()
    vh.track(K, -60, 400, 203, wall=None, ballast='#5c5a60', weeds=9)
    vh.steam_engine(K, 168, 203, color='#3f6a50', rust=.34, wall=None)
    g = G('service road')
    wk.bufferstop(g, 340, 1, 203)
    # ladder against the engine, oil cans, a rag bucket, paint: she is looked after
    st.crates(g, 262, 217.5, 1, ('#3a6aa8',), fill='bottles')
    for i, (u, c) in enumerate(((246, '#3f6a50'), (252, '#b8402e'))):
        g.lathe([(0, 0), (.09, 0), (.09, .2), (.08, .2), (.08, .18), (0, .18)], X(u), -.12 - i * .05, 0, paint('#8a8c90', .4, .4, .5), 14)
        g.lathe([(0, .185), (.078, .185)], X(u), -.12 - i * .05, 0, flat(c, .3), 14)
        g.lathe([(.092, .10), (.092, .16)], X(u), -.12 - i * .05, 0, flat(c, .5), 14)
    for u in (18, 30, 40):                                               # firewood of old sleepers for lighting up
        g.box(X(u) - .2, X(u) + .24, -.42, -.05, .0 if u != 30 else .17, .16 if u != 30 else .33, wood('#6a5548', .8, .9, .8))
    # the board: two sleepers' ends and a door panel
    for u in (208, 258):
        g.box(X(u) - .03, X(u) + .03, -.03, .03, 0, 1.12, wood('#6a5444', .8, .8, .7))
    g.box(X(205), X(261), -.06, -.032, .42, 1.12, wood('#3a4450', .5, .5, .4))
    g.build()
    plate((('SHE CAN GO.', '#f0e8d4', 1.), ('THE TREE STAYS.', '#a8dca0', 1.)), 233, SY(.77, -.07), 53, 17, d=-.068, bg='#2c3844', font_='PermanentMarker-Regular.ttf')
    wk.watercrane(K, 'watercrane', 44, 216.5, h=3.2)
    # somebody who tells her about the day; stands behind the rail, not in the yard
    living('fitter', 'townc', X(284), 1.9, .05, 'talk', 4, 3, wait=[2, 7], dress=1, flip=True, glow=.5)
    with grab() as o:
        light('POINT', (X(272), 1.0, 2.6), 46, '#ffc27a', .15)
        q = G('road bulb')
        q.ball(X(272), 1.0, 3.06, .06, emit('#ffd9a0', 8, 3.2), 10)
        q.build()
    K.flicker('road_lamp', (222, 322, 134, 224), o, 'buzz', every=[8, 19])
    g = G('road lamp')
    x = X(272)
    g.tube([(x, 3.6, 3.5), (x, 1.0, 3.5), (x, 1.0, 3.2)], .025, iron(), 6)
    g.lathe([(.05, .12), (.21, 0), (.19, 0), (.04, .10)], x, 1.0, 3.08, paint('#3e5a56', .4, .4, .4), 18)
    g.build()
    K.glow(272, 156, 46, '#ffc27a', .14, link='road_lamp')
    K.glow(166, 140, 74, '#ffb060', .14)


# ================================================================================================= 400..700: the canteen
def teapot(K):
    """the sign everybody can see from the ore bridge: a teapot of boiler plate, made in the dinner hours"""
    g, d, u = G('teapot'), 1.15, 628
    x, z0 = X(u), Z(82, d)
    m, br = paint('#c9583c', .42, .35, .55, under='#6a4a40'), brass()
    prof = [(0, .0), (.50, .0), (.56, .06), (.80, .34), (.88, .62), (.80, .92), (.56, 1.14), (.40, 1.20)]
    g.lathe(prof, x, d, z0 + .30, m, 36)
    g.lathe([(.42, 1.20), (.40, 1.26), (.20, 1.36), (0, 1.40)], x, d, z0 + .30, m, 30)
    g.lathe([(.43, 1.18), (.45, 1.20), (.43, 1.23)], x, d, z0 + .30, br, 30)
    g.ball(x, d, z0 + 1.80, .09, br, 14)
    for zz, rr in ((.34, .805), (.92, .805)):                              # seams and rivets
        g.lathe([(rr, zz - .025), (rr + .015, zz), (rr, zz + .025)], x, d, z0 + .30, paint('#a84430', .5, .4, .5), 36)
        for k in range(15):
            a = math.pi + math.pi * (k + .5) / 15
            g.ball(x + (rr + .01) * math.cos(a), d + (rr + .01) * math.sin(a), z0 + .30 + zz + .06, .018, br, 6)
    g.tube([(x - .70, d, z0 + .62), (x - 1.05, d, z0 + .74), (x - 1.18, d, z0 + 1.10), (x - 1.36, d, z0 + 1.34)], [.20, .15, .11, .085], m, 16)
    g.tube([(x + .62, d, z0 + 1.30), (x + 1.02, d, z0 + 1.36), (x + 1.22, d, z0 + 1.10), (x + 1.10, d, z0 + .78), (x + .80, d, z0 + .62)], .06, m, 12)
    ir = iron()
    for q in (-.55, .55):                                                 # it stands on a frame of angle iron
        g.tube([(x + q, d - .4, z0 - .25), (x + q * .8, d, z0 + .32)], .03, ir, 6)
        g.tube([(x + q, d + .5, z0 - .25), (x + q * .8, d, z0 + .32)], .03, ir, 6)
    g.box(x - .7, x + .7, d - .05, d + .05, z0 + .26, z0 + .32, ir)
    g.build()
    text('TEA', x, z0 + .93, .40, flat('#f4e8cc', .6), 'AlfaSlabOne-Regular.ttf', y=d - .915, ext=.01, name='text sharp', width=1.0)
    for q in (-1, 1):
        light('SPOT', (x + q * .9, d - 1.7, z0 + .2), 70, '#ffd7a0', .12, (math.radians(105), 0, math.radians(q * 25)), spot=70)
    K.add_ambient('steam', U(x - 1.38), SY(z0 + 1.38, d), w=3, h=3, rate=1.1)
    K.glow(u, SY(z0 + .9, d), 40, '#ffce90', .10)


def canteen(K):
    f = Face(400, 700, 110, brick('#8a4e40', '#6e3e38', grime=.8), trim=stone('#a89a8c'), name='canteen')
    f.plinth(.34)
    s1 = f.shop(424, 486, 141, 181, mull=(455,), frame='#3f6a56', depth=2.7, wall='#d8b07a')
    s2 = f.shop(620, 682, 141, 181, mull=(651,), frame='#3f6a56', depth=2.7, wall='#d8b07a')
    r = random.Random(4)
    for i, s in enumerate((s1, s2)):
        s.fill(62, '#ffd8a0')
        s.pendants((s.x0 + .55, s.x1 - .55), 1.1, .5, 62, shade_='#3f7a5c')
        zt = s.z0 + .78 if s.z0 > .3 else .78
        g = f.g
        g.box(s.x0 + .15, s.x1 - .15, .75, 1.35, 1.24, 1.29, paint('#c8b890', .4))                     # table at the window, laid
        for k in range(5):
            x = s.x0 + .3 + k * .36
            g.lathe([(0, 0), (.035, 0), (.035, .13), (.012, .17), (.012, .21), (0, .21)], x, .85 + .1 * (k % 2), 1.29, flat(('#b8342a', '#d8a030', '#efe6d0', '#7a4a2a', '#e8e0d0')[(k + i) % 5], .4), 10)
        s.shelf(s.x0 + .1, s.x1 - .1, 2.25, .25)
        s.goods(s.x0 + .15, s.x1 - .15, 2.27, kind=('jar', 'bottle')[i], h=(.12, .22))
    living('eats_a', 'towna', X(440), 1.75, .32, 'talk', 4, 3, clip=(425, 454, 142, 180), wait=[2, 6], dress=2, glow=.6)
    living('eats_b', 'townb', X(636), 1.7, .30, 'talk', 4, 3, clip=(621, 650, 142, 180), wait=[3, 8], dress=4, glow=.6)
    person('townd', X(667), 1.8, .30, 'idle', 1, flip=True, dress=5, glow=.6)
    person('townc', X(471), 1.9, .30, 'idle', 0, flip=True, dress=6, glow=.6)
    for u in (455, 651):
        geo.card(steam_png(), X(u), Z(161, .02), X(61), 1.48, y=.02, flip=u > 500, name='card noink')
    for u in (455, 651):                                                  # sills
        f.g.box(X(u - 34), X(u + 34), -.09, .02, Z(184), Z(181.3), stone('#a89a8c'))
    f.door(550, w=.98, h=2.05, style='glass', color='#2f7050', frame='#285e46', lit=True, transom=.0, glow='#ffcf90')
    wk.canopy(f, 530, 570, 150, out=.62, drop=.14, color='#3f6a56', lamps=1, power=60)
    f.g.box(X(421), X(679), -.12, .0, Z(132), Z(114.5), paint('#1f5a42', .35, .2, .4))
    for a, b, c, e in ((421, 679, 132.8, 131.4), (421, 679, 115.2, 113.8), (420, 422, 132.8, 113.8), (678, 680, 132.8, 113.8)):
        f.g.box(X(a), X(b), -.15, .0, Z(c), Z(e), brass())
    text('YARD CANTEEN', X(550), Z(123.2), .36, emit('#ffe9b8', 2., 1.45), 'Bungee-Regular.ttf', y=-.135, ext=.012, bev=0, name='text sharp', width=5.6)
    for sd in (-1, 1):                                                    # a cup at each end
        x, z = X(550 + sd * 104), Z(127.6)
        f.g.slab([(x - .10, z), (x + .10, z), (x + .14, z + .26), (x - .14, z + .26)], -.14, -.125, emit('#ffe9b8', 2., 1.3))
        f.g.ring(x + sd * .16, 0, z + .14, .05, .085, -.14, -.125, emit('#ffe9b8', 2., 1.3), 14)
    for u in (440, 550, 660):
        gooseneck(f.g, X(u), 0., Z(110), power=24, cap='#2f6a4c')
    for sd in (-1, 1):                                                    # door stones
        f.g.box(*sorted((X(550) + sd * .47, X(550) + sd * .70)), -.075, .05, 0, .40, stone('#a89a8c'))
    f.g.box(X(550) - .62, X(550) + .62, -.30, .10, 0, .09, stone('#9a9088'))
    plate((('OPEN', '#f4ead0', 1.), ('ALL SHIFTS', '#ffd76a', .7)), 550, 176, 17, 11, d=-.004, bg='#285a48')
    # low slate roof
    ys, zs, yb, zb = -.34, Z(110, -.34) - .02, 2.6, Z(80, 2.6)
    f.g.prism([(ys, zs), (yb, zb), (yb, zb - .2), (ys, zs - .10)], X(394), X(706), tiles('#4d596c', .30, .24, '#343a4a', .5, .7, .5, .25))
    f.g.box(X(394), X(706), yb - .1, yb + .1, zb - .02, zb + .10, stone('#6a6a78'))
    f.g.box(X(400), X(700), 2.5, 2.7, 0, zb, brick('#6e3e38', '#5a3434'))
    for a, b in ((X(400), X(400) + .3), (X(700) - .3, X(700))):
        f.g.poly([(a if a < 15 else b, 0, 0), (a if a < 15 else b, 2.6, 0), (a if a < 15 else b, 2.6, zb - .2), (a if a < 15 else b, 0, zs - .1)], brick('#6e3e38', '#5a3434'))
    wk.gutter(f, 110.5, 396, 704, drops=(406, 694), out=.36)
    chimney(f.g, 452, 90, 1.5, .85, 1.35, 3, smoke=True)
    roofvent(f.g, 520, 96, 1.2, 'turbine')
    # notices
    f.g.box(X(580), X(617), -.05, .0, Z(166), Z(137), wood('#7a5a42', .6, .6, .5))
    plate((('IRONWORKERS LOCAL 9', '#f4ead0', 1.),), 598.5, 140.4, 35, 6, d=-.056, bg='#7a2a26')
    f.picture(art2d.label('MEETING', '#e8dcb0', '#23222c'), 590, 149, .56, .24, .03, out=.058)
    f.picture(words_png(('LOST: ONE', 'LEFT GLOVE', 'SENTIMENTAL'), bg='#d8e0e4', w=180, h=130, font_='PermanentMarker-Regular.ttf'), 590, 158.5, .52, .34, -.04, out=.058)
    if K.state != 'eli_gone_a':
        f.picture(art2d.poster('missing'), 608.5, 154, .50, .70, -.02, out=.06, fade=.05)
    f.done()
    plate((('TEA', '#f8eed0', 1.3), ('20c', '#ffd76a', 1.)), 521, 160, 18, 18, bg='#285a48', edge='#e8d8a0')
    o = geo.card(sheet_png(), X(596), Z(184, -.05), 1.24, .70, y=-.05, rot=-.02, name='card sharp')
    g = G('sheet string')
    for q in (-.58, .56):
        g.ball(X(596) + q, -.06, Z(170), .022, iron(), 8)
    # the bench of sleepers and the game that nobody clears away
    tw = wood('#6b5648', .7, .8, .75)
    for u in (430, 478):
        g.box(X(u) - .14, X(u) + .14, -.42, -.06, 0, .30, tw)
    g.box(X(422), X(486), -.46, -.24, .30, .44, tw)
    g.box(X(422), X(486), -.22, -.03, .30, .44, tw)
    bx, bz = X(446), .44
    g.box(bx - .52, bx + .52, -.46, -.04, bz, bz + .05, wood('#4a3024', .5))
    lt, dk = flat('#d8c8a0', .6), flat('#5a3a2c', .6)
    for i in range(8):
        for j in range(4):
            g.quadz(bx - .48 + i * .12, bx - .36 + i * .12, -.43 + j * .09, -.34 + j * .09, bz + .054, lt if (i + j) % 2 else dk)
    st_, rs = flat('#e4e8ec', .3, .8), flat('#d8662e', .5, .5)
    for i, (a, b, h) in enumerate(((0, 0, .15), (0, 2, .24), (1, 1, .13), (2, 3, .13), (2, 0, .20), (3, 1, .13), (4, 2, .13), (5, 0, .19), (5, 3, .13), (6, 1, .14), (7, 2, .25), (7, 0, .15))):
        m = st_ if a < 3.5 else rs
        x, y, h = bx - .42 + a * .12, -.385 + b * .09, h * 1.45
        g.lathe([(0, 0), (.052, 0), (.052, .05), (.026, .06), (.026, h - .06), (.048, h - .06), (.048, h), (0, h)], x, y, bz + .055, m, 6)
    for u in (426, 466):                                                  # two mugs, cold for a long time
        g.lathe([(0, 0), (.05, 0), (.05, .11), (.043, .11), (.043, .09), (0, .09)], X(u), -.28, .44, paint(('#e8e4d8', '#4a78a0')[u > 450], .3), 14)
    st.cat(g, 477, -.24, .44, '#c8783a', flip=True)                       # the only one who is still thinking about it
    g.build()
    light('SPOT', (X(447), -.9, Z(168)), 34, '#ffd9a0', .1, (math.radians(35), 0, 0), spot=62)
    plate((('RAY TO MOVE.', '#f4ead0', 1.), ('HANDS OFF.', '#ffb09a', .8)), 508, 194, 36, 14, d=-.03, bg='#33404a', font_='PermanentMarker-Regular.ttf')
    f2 = Face(400, 700, 110, name='canteen lamps')
    # stores at the kitchen end
    g = f2.g
    st.crates(g, 690, 217.5, 3, ('#4a8a5a', '#c84a3a', '#3a6aa8'), fill='bottles')

    g.lathe([(0, 0), (.13, 0), (.16, .34), (.15, .34), (.12, .03), (0, .03)], X(524), -.16, 0, paint('#c8b030', .5, .6, .5), 16)
    g.build()
    teapot(K)
    light('AREA', (X(455), -.35, Z(150)), 36, '#ffc27a', 1.6, (math.radians(-25), 0, 0), .2)
    light('AREA', (X(651), -.35, Z(150)), 36, '#ffc27a', 1.6, (math.radians(-25), 0, 0), .2)
    K.glow(550, 172, 60, '#ffd090', .20, rim=.5)
    K.glow(455, 164, 52, '#ffc880', .16, rim=.4)
    K.glow(651, 164, 52, '#ffc880', .16, rim=.4)


# ================================================================================================= 700..1080: wagons and the gantry
def hopper(K, u, y, color='#4f5d6e', number='2207', load='coal', L=5.7, chalk='cat', word='B&W', name='hopper', **at):
    """hopper wagon: sides that stand on ribs, ends that slope to the chutes, a heap on top"""
    v = vh._rail(name, u, y, 1, at)
    v.L = L
    g, W, r = v.g, v.W, R()
    a0, a1, z0, z1 = -L / 2, L / 2, 1.05, 2.75
    m, ir = paint(color, .6, .6, .85, under='#7a4a34'), metal('#504850', .6, .7, .7, .3)
    dk = paint(core.shade(color, -.25), .7, .6, .9, under='#7a4a34')
    for a in (a0 + .95, a1 - .95):
        vh._bogie(v, a)
    vh._frame(v, a0, a1)
    e = 1.05
    for b0, b1 in ((.0, .05), (W - .05, W)):
        g.slab([(a0 + e, z0), (a1 - e, z0), (a1, z0 + .95), (a1, z1), (a0, z1), (a0, z0 + .95)], b0, b1, m)
    for s in (-1, 1):                                                     # sloping end sheets and the open frame below them
        a, b = s * (L / 2), s * (L / 2 - e)
        g.poly([(a, .0, z0 + .95), (b, .0, z0), (b, W, z0), (a, W, z0 + .95)], dk)
        g.box(*sorted((a, a - s * .05)), .0, W, z0 + .95, z1, dk)
        g.box(*sorted((a, a - s * .08)), .0, .08, z0, z0 + .98, ir)
        g.rod((a - s * .06, .05, z0 + .05), (a - s * .75, .05, z0 + .62), .03, ir, 6)
        for k in range(5):
            g.box(*sorted((a - s * .12, a - s * .46)), -.06, -.035, z0 + .22 + k * .32, z0 + .25 + k * .32, ir)
    n = 9
    for k in range(n):
        a = a0 + .06 + k * (L - .12) / (n - 1)
        lo = z0 + .02 + max(0, (abs(a) - (L / 2 - e)) / e * .95)
        g.box(a - .035, a + .035, -.07, .0, lo, z1, dk)
    g.box(a0 - .03, a1 + .03, -.09, .03, z1 - .06, z1 + .06, ir)
    g.box(a0, a1, -.085, .0, z0 + .93, z0 + 1.0, dk)
    for a in (-.85, .85):                                                 # chutes with their hand wheels
        g.slab([(a - .55, 1.0), (a - .22, .52), (a + .22, .52), (a + .55, 1.0)], .22, W - .3, dk)
        g.ring(a, 0, .74, .10, .13, .14, .17, paint('#c8a030', .5, .5, .5), 16)
        g.box(a - .1, a + .1, .145, .165, .73, .75, ir)
    # the heap
    c = {'coal': ('#23222a', '#2e2d38', '#1c1b22'), 'ore': ('#7a3e2e', '#8a4a34', '#6a3428')}[load]
    ms = [flat(core.shade(q, -.35), .8, .3) for q in c]
    hh = lambda a, b: z1 - .04 + .52 * max(0, 1 - (a / (L / 2)) ** 2) * max(0, 1 - ((b - W / 2) / (W / 2)) ** 2) ** .5 * (1 + .18 * math.sin(a * 3.1))
    g.sheet(lambda q, t: ((q - .5) * (L - .1), .05 + t * (W - .1), hh((q - .5) * L, t * W)), 26, 10, ms[0])
    for _ in range(330):
        a, b = r.uniform(a0 + .15, a1 - .15), r.uniform(.12, W * .8)
        g.ball(a, b, hh(a, b) + .01, r.uniform(.025, .075), r.choice(ms), 4)
    ob = v.done()
    sx = lambda a, b, z: v.scr(a, b, z)
    for t, a, z, h, w in ((word, -L * .30, 2.42, .26, .62), (number, L * .30, 2.42, .22, .60)):
        p = v.at(a, -.02, z)
        text(t, p[0], p[2], h, flat('#d8d2c4', .9), 'BebasNeue-Regular.ttf', y=p[1] - .0, ext=.001, bev=0, name='text sharp flat', width=w)
    if chalk:
        p = v.at(-L * .05, -.02, 2.36)
        geo.card(vh.veh_chalk(chalk), p[0], p[2], .5, .5, y=p[1], name='card sharp')
    return v


def gantry(K):
    """the signal gantry over the wagon roads: three posts with arms, one of them drops while you look"""
    d, u0, u1, yb = 5.2, 716, 1030, 74
    g, m, wh = G('gantry'), metal('#4b5866', .55, .5, .6, .4), paint('#d8d4c8', .5, .4, .6)
    zb = Z(yb, d)
    for u in (u0, u1):                                                    # lattice legs
        x = X(u)
        for q in (-.26, .26):
            g.box(x + q - .04, x + q + .04, d - .04, d + .04, 0, zb, m)
        z, k = .2, 0
        while z < zb - .5:
            s = 1 if k % 2 else -1
            g.rod((x - .26 * s, d - .05, z), (x + .26 * s, d - .05, z + .5), .018, m, 5)
            z, k = z + .5, k + 1
    x0, x1 = X(u0) - .5, X(u1) + .5
    for z in (zb, zb + .62):
        g.box(x0, x1, d - .06, d + .06, z - .05, z + .05, m)
    n = 18
    for k in range(n):
        a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
        g.rod((a, d - .07, zb if k % 2 else zb + .62), (b, d - .07, zb + .62 if k % 2 else zb), .024, m, 5)
    g.box(x0, x1, d - .1, d + .6, zb + .66, zb + .70, m)                  # walkway with a rail
    for k in range(13):
        x = x0 + (x1 - x0) * k / 12
        g.box(x - .013, x + .013, d + .56, d + .59, zb + .7, zb + 1.4, m)
    g.box(x0, x1, d + .56, d + .59, zb + 1.38, zb + 1.42, m)
    zt = zb + .7
    dolls = ((780, 1.55, 'red', 0), (872, 2.05, 'red', 1), (892, 1.35, 'yellow', 0), (968, 1.7, 'red', 0))
    moving = None
    for i, (u, h, kind, clear) in enumerate(dolls):
        x = X(u)
        g.box(x - .045, x + .045, d - .045, d + .045, zt, zt + h, wh)
        g.lathe([(.07, 0), (.05, .06), (.02, .10), (.0, .20)], x, d, zt + h, paint('#b8342a', .4), 10)
        c = '#c83a2c' if kind == 'red' else '#dca02c'
        with grab() as o:
            q = G('arm %d' % i)
            for a, b, cc in ((-.98, -.72, c), (-.72, -.58, '#f0e8d8'), (-.58, .12, c)):
                q.box(a, b, -.03, .0, -.095, .095, paint(cc, .4, .3, .4))
            q.ring(.20, 0, 0, .055, .10, -.03, .0, iron(), 14)
            ob = q.build(at=[(x, d - .08, zt + h - .20)])
        a0 = math.radians(48) if clear else 0.
        for w in o:
            w.rotation_euler = (0, -a0, 0)
        if i == 1:
            moving = o, x, zt + h - .20, u
        col = '#4ae07a' if clear else ('#ff4a34' if kind == 'red' else '#ffc04a')
        with grab() as lampo:
            q = G('gantry lamp %d' % i)
            q.lathe([(.075, 0), (.06, -.03), (0, -.04)], x + .20, d - .06, zt + h - .20, emit(col, 7, 3.), 14, 'y')
            q.build()
        K.glow(U(x + .2), SY(zt + h - .2, d), 11, col, .16)
    g.build()
    if moving:                                                            # clank: the arm goes up, waits, and falls back
        o, x, z, u = moving
        ang = [math.radians(48), math.radians(30), math.radians(8), 0., 0., 0., math.radians(22)]

        def pose(i):
            for w in o:
                w.rotation_euler = (0, -ang[i], 0)
        pose(0)
        sy = SY(z, d)
        K.anim('gantry_arm', (u - 32, u + 10, sy - 12, sy + 30), 7, 5, pose, wait=[7, 16])
    life.alive(K, 'gantry_crow', 'crow', 824, SY(zb + 1.42, d + .57), d=d + .57, face=-1)
    life.flock(K, 'pigeon', 914, 956, SY(zb + 1.42, d + .57), n=3, d=d + .57)


def wagons(K):
    y = 192
    vh.track(K, 690, 1320, y, wall=None, ballast='#5a5860', weeds=16)
    hopper(K, 797, y, '#4d6076', '2207', 'coal', name='hopper a', wall=None)
    v = vh.boxcar(K, 996, y, color='#8a4634', face=-1, door='open', inside='library', L=7.6, number='54046', wall=None, power=60)
    hopper(K, 1204, y, '#7a4438', '2231', 'ore', chalk='fish', name='hopper b', wall=None)
    p = v.at(.33, .38, 1.24)                                              # the librarian, in the chair
    living('librarian', 'townd', p[0], p[1], p[2], 'sit', 4, 2.4, clip=(971, 1023, 112, 188), wait=[3, 9], dress=4, glow=.5)
    g = G('yard things')
    # steps of a crate and a plank to the library, a lamp, the rules
    st.crates(g, 1022, 214.5, 1, ('#7a5a3a',))
    wk.wheelsets(g, 742, 217, 3, .44, chalk=('SINGS FLAT', None, 'OK'))
    wk.railstack(g, 905, 217, 3.0, 3, 3)
    for u in (1002, 1038):
        g.box(X(u) - .03, X(u) + .03, .28, .33, 0, 1.36, wood('#7a6048', .7, .8, .6))
    g.build()
    plate((('LENDING LIBRARY', '#f4ead0', 1.), ('BRING THEM BACK DRY', '#ffd890', .72)), 1020, SY(1.10, .26), 48, 15, d=.26, bg='#2f4a5c')
    g = G('scrap sign')
    g.box(X(700) - .02, X(700) + .03, .02, .06, 0, 2.3, metal('#6a7078', .5, .5, .5))
    g.build()
    plate((('DANGER', '#c02a22', 1.), ('SCRAP YARD', '#26242e', .9)), 718, 158, 34, 17, d=.0, bg='#e8e2d2', edge='#c02a22')
    light('POINT', (X(872), 4.9, 3.4), 60, '#c8dcff', .3)
    K.glow(996, 158, 36, '#ffcf90', .15, rim=.3)
    # evening light between the wagons, so that their upper halves stand out
    light('AREA', (X(880), .2, 5.4), 90, '#9ab4e8', 5., (math.radians(35), 0, 0), .6)


# ================================================================================================= 1048..1252: Switch House 4
def switch_house(K):
    dark_ = K.state == 'switch_dark'
    old = own(K, 44)
    bk = brick('#7e4c42', '#643c38', grime=.8)
    f = Face(1080, 1220, 104, bk, trim=stone('#a89a8a'), name='switch base')
    g = f.g
    f.plinth(.45)
    f.door(1150, w=.96, h=2.05, style='panel', color='#2f5a8c', frame='#d8d2c0', transom=.0, lit=False, steps=1)
    if not dark_:
        f.lamp(1150, 145, 'cage', power=50)
    # the window: Gus's
    if dark_:
        f.win(1108, 140, 25, 25, 'steel', fill='bare', lit=True, color='#ffb45c', power=30)
        for k in range(5):
            z = Z(165) + .02 + k * .195
            t = (.03, -.02, .015, -.035, .02)[k]
            g.slab([(X(1092), z), (X(1124), z + t), (X(1124), z + t + .165), (X(1092), z + .165)], -.09, -.055, wood(('#a8825a', '#b08a5e', '#987450')[k % 3], .5, .6, .5))
            for u in (1094.5, 1121.5):
                g.ball(X(u), -.095, z + .08, .014, iron(), 6)
        crack = emit('#ffbe60', 6, 2.6)
        for k in range(1, 5):
            g.box(X(1097), X(1119), -.054, -.05, Z(165) + .02 + k * .195 - .032, Z(165) + .02 + k * .195 + .002, crack)
        light('AREA', (X(1108), -.25, Z(152)), 9, '#ffb860', .8, (math.radians(-20), 0, 0), .5)
        plate((('NOBODY HERE', '#26242e', 1.), ('GO AWAY', '#b02a22', .9)), 1190, 164, 32, 15, bg='#d8d0bc', font_='PermanentMarker-Regular.ttf', rot=.04)
    else:
        f.win(1108, 140, 25, 25, 'steel', fill='plant', lit=True, color='#ffc070', power=60)
        for k in range(4):                                                # the boards came off; they lean below
            g.slab([(X(1094) + k * .1, .02), (X(1094) + k * .1 + .16, .02), (X(1100) + k * .12 + .16, 1.0), (X(1100) + k * .12, 1.0)], -.16 - k * .035, -.13 - k * .035, wood(('#a8825a', '#b08a5e', '#987450')[k % 3], .5, .6, .5))
        plate((('GUS WAS HERE', '#26242e', 1.), ('TWO DAYS', '#b02a22', .8)), 1190, 164, 32, 15, bg='#d8d0bc', font_='PermanentMarker-Regular.ttf', rot=.04)
    # a slot for letters, used once a week
    g.box(X(1171), X(1187), -.03, .0, Z(188.5), Z(183.5), brass())
    g.box(X(1173.5), X(1184.5), -.034, -.028, Z(186.8), Z(185.2), flat('#14121a'))
    plate((('FRIDAYS', '#f4ead0', 1.),), 1179, 178.5, 20, 7, bg='#5a2a2a')
    wk.buckets(g, 1203, 184, 2)
    for sd in (-1, 1):
        g.box(*sorted((X(1150) + sd * .47, X(1150) + sd * .72)), -.075, .05, 0, .50, stone('#a89a8a'))
    g.box(X(1150) - .62, X(1150) + .62, -.30, .10, 0, .09, stone('#9a9088'))
    wk.tannoy(g, 1210, 142, n=1)
    f.band(119.5, .08, .05)
    g.box(X(1098), X(1202), -.07, .0, Z(119.0), Z(106.5), paint('#efe9da', .4, .2, .5))
    text('SWITCH HOUSE 4', X(1150), Z(112.8), .29, flat('#1c1e28', .7), 'BebasNeue-Regular.ttf', y=-.085, ext=.006, bev=0, name='text sharp', width=3.35)
    wk.pointrods(g, 1082, 1130, 213)
    f.pipe(1216, 104)
    f.done()
    # brick legs with arches between; the wagon road runs underneath
    c0, c1 = 1050, 1250
    zc = Z(100)
    q = G('legs')
    for u0, u1 in ((c0, c0 + 13), (c1 - 13, c1)):
        q.box(X(u0), X(u1), -.02, .55, 0, zc, bk)
        q.box(X(u0) - .04, X(u1) + .04, -.06, .59, 0, .35, stone('#8a8088'))
        q.box(X(u0) - .04, X(u1) + .04, -.06, .59, zc - .75, zc - .62, stone('#a89a8a'))
    for a, b in ((c0 + 13, 1080), (1220, c1 - 13)):
        n, hw, x = 12, X(b - a) / 2, X((a + b) / 2)
        pts = [(x - hw * math.cos(math.pi * i / n), zc - .62 + .42 * math.sin(math.pi * i / n)) for i in range(n + 1)]
        q.slab([(x + hw, zc), (x - hw, zc)] + pts, .0, .5, bk)
    # the cabin
    q.box(X(c0 - 3), X(c1 + 3), -.16, 2.7, zc, zc + .16, paint('#40505c', .5, .4, .6))
    q.build()
    zf = zc + .16
    c = Face(c0, c1, 52, wood('#b9b49e', .7, .6, .6, tone=.2), base=zf, trim=paint('#5a3034', .5), name='cabin')
    s = c.shop(c0 + 7, c1 - 7, 59, 91, mull=[c0 + 7 + i * 31 for i in range(1, 6)], frame='#e4dcc6', depth=1.15, wall='#b89a6a' if not dark_ else '#3a444c', zf=zf, headroom=.10)
    if not dark_:
        s.fill(95, '#ffdca8')
        s.lamps(120, '#ffc880')
        for u in (1088, 1150, 1212):
            c.g.lathe([(.03, .13), (.17, .0), (.15, .0), (.02, .11)], X(u), .75, zf + 1.24, paint('#2f6a4c', .4), 16)
            c.g.ball(X(u), .75, zf + 1.23, .055, emit('#ffe2a8', 6, 3.), 10)
    else:
        light('AREA', (X(1150), .8, s.z1 - .06), 9, '#7ab8b0', 3.2, (0, 0, 0), .4)
    g = c.g
    geo.card(panel_png(), X(1150), zf + .66, 5.4, .72, y=s.y1 - .04, glow=.55 if dark_ else .5, name='card sharp')
    for j, (u, zz, cc, per) in enumerate(((1102, .80, '#ff4a34', 2.3), (1171, .62, '#ffc848', 3.1), (1206, .80, '#4ae07a', 4.3))):       # lamps of the diagram that change
        with grab() as o:
            q = G('panel lamp %d' % j)
            q.lathe([(0, -.03), (.055, 0)], X(u), s.y1 - .06, zf + zz, emit(cc, 9, 4.), 12, 'y')
            q.build()
        K.flicker('panel%d%s' % (j, '_dark' if dark_ else ''), (u - 5, u + 5, 58, 92), o, 'blink', period=per, duty=.6, phase=j * .3)
    cols = ('#c83a2c', '#2f5a9c', '#c83a2c', '#e0b040', '#2a2a32', '#c83a2c', '#e8e4d8', '#2f5a9c')
    g.box(X(1072), X(1228), .48, .72, zf, zf + .16, metal('#3a4048', .5, .3, .5))
    for i in range(24):                                                   # the levers: red signals, blue locks, black points; three are pulled
        x, pull = X(1076 + i * 6.4), i in (4, 11, 17)
        a, b = (x, .6, zf + .14), (x, .6 - (.26 if pull else 0), zf + (.70 if pull else .86))
        g.tube([a, tuple(a[k] + (b[k] - a[k]) * .72 for k in range(3))], .024, flat(cols[i % 8], .5), 7)
        g.tube([tuple(a[k] + (b[k] - a[k]) * .72 for k in range(3)), b], .024, metal('#dfe4ea', .2, 0., .1), 7)
    c.band(91, .12, .07, u0=c0 - 2, u1=c1 + 2)
    c.done()
    # box of dead flowers and two gongs
    q = G('cabin roof')
    for u in (1074, 1224):
        q.box(X(u) - .42, X(u) + .42, -.26, -.06, Z(97), Z(97) + .17, wood('#6a4a3a', .6, .7, .6))
        pottery(q, X(u) - .2, -.17, Z(97) + .1, .08, 'dead')
        pottery(q, X(u) + .18, -.17, Z(97) + .1, .08, 'dead')
    # hipped slate roof
    ez, e0, e1, f0, f1 = Z(53, -.4), X(c0 - 9), X(c1 + 9), -.42, 2.9
    ry, rz = 1.2, Z(28, 1.2)
    r0, r1 = e0 + 1.35, e1 - 1.35
    sl = tiles('#4c586c', .28, .2, '#30384a', .5, .7, .5, .25)
    q.poly([(e0, f0, ez), (e1, f0, ez), (r1, ry, rz), (r0, ry, rz)], sl)
    q.poly([(e0, f1, ez), (e0, f0, ez), (r0, ry, rz)], sl)
    q.poly([(e1, f0, ez), (e1, f1, ez), (r1, ry, rz)], sl)
    q.poly([(e1, f1, ez), (e0, f1, ez), (r0, ry, rz), (r1, ry, rz)], sl)
    q.box(e0, e1, f0, f0 + .06, ez - .12, ez + .02, paint('#e4dcc6', .5, .4, .5))
    q.box(e0, e1, f0, f1, ez - .10, ez - .04, wood('#6a6058'))
    q.box(r0 - .08, r1 + .08, ry - .07, ry + .07, rz - .02, rz + .09, stone('#6a6a78'))
    for x in (r0, r1):
        q.lathe([(.09, 0), (.05, .1), (.08, .2), (.03, .32), (0, .55)], x, ry, rz + .05, iron(), 10)
    x = X(1196)                                                           # stove pipe
    q.lathe([(.10, -.5), (.10, .75), (.16, .78), (.16, .82), (0, .95)], x, .8, Z(36, .8), metal('#4a464e', .6, .6, .7), 14)
    q.build()
    if not dark_:
        K.add_ambient('smoke', U(x), SY(Z(36, .8) + .95, .8), w=3, h=3, rate=.4)
    q = G('cabin ladder')
    wk.ladder(q, 1257, 98, None, d=.1, cage=False, color='#66707a')
    q.build()
    K.rng = old
    if not dark_:
        K.glow(1150, 76, 74, '#ffe0a0', .14)
        K.glow(1150, 168, 40, '#ffd090', .14, rim=.4)
    else:
        K.glow(1108, 156, 24, '#ffb860', .12)
        K.glow(1150, 78, 40, '#7ab8b0', .08)


def small_life(K):
    """things that sway, blink and buzz, spread over the whole yard"""
    # a lantern under the gantry
    d, x = 5.0, X(836)
    with grab() as o:
        q = G('gantry lantern')
        q.tube([(x, d, Z(74, d)), (x, d, Z(84, d))], .012, iron(), 5)
        q.lathe([(0, .30), (.05, .28), (.11, .2), (.11, .18), (.02, .18)], x, d, Z(94, d), iron(), 12)
        q.lathe([(0, .0), (.075, .0), (.085, .18), (0, .18)], x, d, Z(94, d), emit('#ffc070', 8, 3.), 12)
        q.build()
    K.sprite('gantry_lantern', 'sway', 836, 74, o, amp=5, speed=.7)
    K.glow(836, 92, 26, '#ffc070', .14)
    # red lamp over the wheel shop's door while iron hangs on the hook
    wk.beacon(K, 'hot_beacon', 1556, 100, d=-.12, color='#ff8a30', mode='steady', power=16, r=.06)


def beside_switch(K):
    """what the levers move"""
    g = G('rods')
    wk.pointrods(g, 1254, 1300, 214, crank=False)
    wk.pointslever(g, 1272, 217.5, number='4')
    g.build()
    wk.semaphore(K, 'home', 1284, 216, 44, arms=(0,), side=-1, number='BW 4', post='lattice')


# ================================================================================================= 1300..1700: the wheel shop
def wheel_shop(K):
    bk = brick('#71443e', '#583634', grime=.95, soot=.35)
    f = Face(1300, 1700, 62, bk, trim=stone('#9a8c84'), name='wheel shop')
    g = f.g
    # gable with the wheel window
    zg, y0 = Z(62), 0.
    pts = [(1388, 0), (1388, 11), (1424, 11), (1424, 29), (1462, 29), (1462, 52), (1538, 52), (1538, 29), (1576, 29), (1576, 11), (1612, 11), (1612, 0)]
    prof = [(X(u), zg + h / 26.63) for u, h in pts][::-1]
    g.slab(prof, y0, .3, bk)
    cap = stone('#9a8c84')
    for (a, h), (b, h2) in zip(pts, pts[1:]):
        if h == h2 and h > 0:
            g.box(X(a) - .06, X(b) + .06, -.07, .36, zg + h / 26.63, zg + h / 26.63 + .10, cap)
    x, z, r = X(1500), Z(36.5), .84
    g.ring(x, 0, z, r, r + .16, -.07, .0, cap, 40)
    g.lathe([(0, 0), (r, 0)], x, -.012, z, emit('#ff9c46', 1.5, 1.25), 40, 'y')
    ir = metal('#3a3f4a', .5, .4, .5)
    g.ring(x, 0, z, r - .15, r + .01, -.09, -.02, ir, 40)
    g.ring(x, 0, z, 0.02, .20, -.10, -.02, ir, 24)
    with grab() as o:                                                     # the cast wheel in the window turns a little when the shafts run
        q = G('gable wheel')
        for k in range(10):
            a = k * math.pi / 5
            q.tube([(x + .16 * math.cos(a), -.06, z + .16 * math.sin(a)), (x + .73 * math.cos(a), -.06, z + .73 * math.sin(a))], [.05, .032], ir, 6)
        q.build()
    K.sprite('gable_wheel', 'spin', 1500, SY(z, -.06), o, speed=7, squash=.951)
    wk.wallname(f, 'BELLWETHER IRON & STEEL CO.', 1500, 72.5, .40, wear=.22, w=11.2)
    wk.wallname(f, 'WHEEL SHOP', 1500, 88, .42, color='#d8b070', wear=.35)
    # high windows, no two alike
    wk.niche(f, 1325, 90, 28, 'window', base=1.95, power=0, e=1.25)
    wk.niche(f, 1374, 90, 28, 'window', base=1.95, power=0, e=.55, lit='#c86a3a')
    wk.niche(f, 1423, 90, 28, 'brick', base=1.95)
    wk.niche(f, 1583, 104, 28, 'window', base=2.45, power=0, e=.8, lit='#e08a4a')
    wk.niche(f, 1636, 92, 28, 'window', base=2.45, power=0, e=1.35)
    # the open bay: a tyre at red heat on its way to the wheel
    a, b, zt = X(1454), X(1546), Z(102)
    g.box(a - .12, b + .12, -.10, .0, zt, zt + .20, struct_())
    f.holes.append((a, b, 0, zt))
    wk.hall(g, a, b, zt, depth=3.2, fill='machines', color='#ffae66', power=70, who=0)
    for sd, u in ((-1, 1449), (1, 1551)):
        g.box(X(u) - .12, X(u) + .12, -.12, .0, 0, .95, wk.hazard())
    hx, hz, hr = X(1500), Z(143, .9), .80
    with grab() as o:
        q = G('hot tyre')
        q.lathe([(hr, -.07), (hr, .07), (hr - .17, .07), (hr - .17, -.07), (hr, -.07)], hx, .9, hz, wk.hot(.50, .18, 2., k=.85), 48, 'y')
        q.lathe([(hr + .05, .03), (hr + .05, .08), (hr, .08), (hr, .03)], hx, .9, hz, wk.hot(.42, .2, 3., k=.8), 48, 'y')
        for sd in (-1, 1):
            q.tube([(hx, .9, hz + hr + .52), (hx + sd * .46, .9, hz + .66)], .018, iron(), 6)
            q.box(hx + sd * .46 - .05, hx + sd * .46 + .05, .80, 1.0, hz + .55, hz + .72, iron())
        q.tube([(hx, .9, hz + hr + .5), (hx, .9, zt + .3)], .022, iron(), 6)
        q.ball(hx, .9, hz + hr + .52, .07, paint('#d8a02c', .4), 10)
        q.build()
    K.sprite('hot_tyre', 'sway', 1500, 104, o, amp=1.6, speed=.55)
    light('AREA', (hx, .62, hz), 170, '#ff7a34', 1.1, (math.radians(-90), 0, 0), 1.1)
    light('POINT', (hx, 1.5, hz - .3), 120, '#ff8a40', .5)
    light('AREA', (hx, -.5, 1.7), 60, '#ff7a34', 1.6, (math.radians(-35), 0, 0), .8)
    living('smith', 'townc', X(1532), 1.55, .02, 'talk', 4, 3, clip=(1508, 1546, 150, 212), wait=[3, 8], dress=2, flip=True, glow=.35)
    wk.sparks(K, 1500, 172, r=16, n=14, rate=.35, d=.7, live=True)
    K.glow(1500, 150, 80, '#ff8038', .24, flicker='flame', rim=.8)
    for i, u in enumerate((1470, 1487)):                                  # finished ones, cold and in a row
        wk.wheelset(g, u, r=.40, d=2.75 - i * .12, z=0., spoked=i == 1)
    # pipes with their lagging, a leak
    wk.pipe(g, [(1296, 176), (1398, 176), (1398, 160), (1446, 160)], .11, d=-.16, color='#6a7a80', lagged=True)
    wk.pipe(g, [(1296, 187), (1440, 187), (1440, 214)], .07, d=-.14, color='#7a4a3a')
    wk.leak(K, g, 1352, 176, d=-.16, r=.11, rag=True)
    wk.gauge(g, 1318, 166, .15, label='WHY', value=.9)
    plate((('CAUTION', '#26242e', 1.), ('HOT WHEELS', '#26242e', 1.), ('NOT A BENCH', '#a82a22', .9)), 1420, 199, 34, 19, d=-.03, bg='#e0b040', edge='#26242e')
    # the company has bought it. The shop has not noticed.
    g.box(X(1562), X(1610), -.10, -.02, Z(188), Z(152), wood('#8a7a68', .5, .5, .5))
    plate((('greyline', '#e8e6ea', .75, 'Barlow-SemiBold.ttf'), ('SOLD', '#ffffff', 1.5), ('ALL WHEELS MUST STOP', '#c8ccd8', .5)), 1586, 170, 46, 34, d=-.105, bg='#56607a')
    plate((('NOT TONIGHT', '#b02a22', 1.),), 1594, 185.5, 34, 8, d=-.112, bg='#e6dcc4', font_='PermanentMarker-Regular.ttf', rot=.07)
    # lockers of the old crew; one is open and empty
    lk = ('#5a7280', '#647a72', '#5a7280')
    w = .40
    for i in range(4):
        x0 = X(1622) + i * w
        z1 = 1.86
        op = i == 2
        g.box(x0, x0 + w - .012, -.05 if op else -.32, .0, .05, z1, paint('#40525e' if op else lk[i % 3], .5, .5, .7))
        if op:
            for p in (x0, x0 + w - .036):
                g.box(p, p + .024, -.32, -.05, .05, z1, paint('#5a7280', .5, .5, .7))
            for zz in (.05, 1.45, z1 - .02):
                g.box(x0 + .024, x0 + w - .036, -.32, -.05, zz, zz + .02, paint('#5a7280', .5, .5, .7))
            g.poly([(x0 + w - .012, -.32, .07), (x0 + w + .22, -.62, .07), (x0 + w + .22, -.62, z1 - .03), (x0 + w - .012, -.32, z1 - .03)], paint('#647a86', .5, .4, .6))
            g.tube([(x0 + w / 2, -.07, 1.36), (x0 + w / 2, -.16, 1.32), (x0 + w / 2, -.18, 1.37)], .010, brass(), 5)
            pottery(g, x0 + w * .46, -.20, .07, .085, 'flowers', None)
        else:
            for k in range(4):
                g.box(x0 + .09, x0 + w - .10, -.326, -.318, z1 - .18 - k * .05, z1 - .165 - k * .05, flat('#26303a'))
            g.box(x0 + w - .08, x0 + w - .05, -.35, -.32, .92, 1.06, steel())
    for t, i in (('LOU', 0), ('HANK', 1), ('RAY', 2), ('DOT', 3)):
        if i == 2:
            geo.card(words_png((t,), bg='#efe6d0', w=140, h=80), X(1622) + w * 2.47, 2.02, .42, .24, y=-.10, name='card sharp')
        else:
            geo.card(words_png((t,), bg='#d8d0bc', w=140, h=70, font_='PermanentMarker-Regular.ttf'), X(1622) + w * (i + .47), 1.36, .35, .20, y=-.327, name='card sharp')
    light('SPOT', (X(1648), -1.3, 3.2), 90, '#ffdca8', .15, (math.radians(32), 0, 0), spot=50)
    f.vent(1676, 128, .6, .5)
    f.coping(62)
    f.roof(1.9)
    f.done()
    q = G('stack')                                                        # the chimney of the furnaces
    sx, sd = X(1662), 1.3
    q.lathe([(.55, 0), (.55, .5), (.46, .6), (.40, 6.)], sx, sd, Z(58, sd), brick('#6a423c', '#503432', soot=.6), 26)
    for zz in (1.4, 2.6):
        q.lathe([(.47, zz), (.49, zz + .05), (.47, zz + .10)], sx, sd, Z(58, sd), iron(), 26)
    q.build()
    g2 = G('shop vents')
    roofvent(g2, 1340, 60, 1.2, 'turbine')
    roofvent(g2, 1366, 60, 1.0, 'hood')
    g2.build()
    K.add_ambient('smoke', 1662, -34, w=8, h=4, rate=.7)
    K.glow(1642, 180, 34, '#ffd090', .10, rim=.3)


def struct_():
    return wk.struct('#4a5662')


# ================================================================================================= 1700..1920: the tunnel
def tunnel(K):
    f = Face(1700, 1980, 70, stone('#8b8680', blocks=(.95, .48), grime=1.), trim=stone('#a39c92'), name='tunnel wall')
    g = f.g
    wk.niche(f, 1810, 102, 84, 'tunnel', power=0, rings=2)
    g.box(X(1772), X(1848), .5, 4.3, .0, .032, wk.cinder('#6e686c', (), .5))                 # ash up to the rails, or the sleepers read as a stair
    for sd in (-1, 1):
        q = G('tunnel rail noink')
        q.box(X(1810) + sd * .72 - .055, X(1810) + sd * .72 + .055, -.06, 4.2, .0, .105, flat('#a3a0aa', .7, .3))
        q.build()
    # soot over the arch, moss on the shady side
    f.picture(art2d.stain(3, 'soot'), 1810, 92, 3.2, 1.5, fade=.25)
    f.picture(art2d.stain(1, 'moss'), 1744, 196, 1.5, 1.2, fade=.2)
    f.picture(art2d.stain(2, 'drip'), 1874, 150, .9, 2.2, fade=.3)
    f.band(74, .20, .16)
    for u in (1722, 1874):                                                # buttresses give the long wall a rhythm
        g.box(X(u) - .26, X(u) + .26, -.16, .0, 0, Z(82), stone('#7f7a76', blocks=(.6, .48), grime=1.))
        g.prism([(-.17, Z(82)), (.0, Z(82)), (.0, Z(82) + .22)], X(u) - .28, X(u) + .28, stone('#a39c92'))
    f.done()
    # plate girder that carries the ore road over the portal
    q, m = G('girder'), metal('#46566a', .5, .45, .6, .4)
    z0, z1 = Z(70) + .02, Z(46)
    q.box(X(1700), X(1980), -.06, .0, z0, z1, m)
    for z in (z0, z1):
        q.box(X(1698), X(1980), -.17, .10, z - .03, z + .03, m)
    for k in range(20):
        x = X(1706 + k * 14.4)
        q.box(x - .02, x + .02, -.15, -.06, z0, z1, m)
        for j in range(4):
            q.ball(x + .06, -.065, z0 + .14 + j * .2, .015, m, 5)
    q.box(X(1700), X(1980), .0, 2.4, z1 - .5, z1 - .42, m)
    q.build()
    q = G('bank noink')                                                   # the embankment behind it
    q.prism([(.3, z1 - .4), (3.2, z1 - .4), (3.2, z1 + .20), (1.6, z1 + .10)], X(1700), X(1980), flat('#38483e', 1.))
    r = random.Random(16)
    for i in range(60):                                                   # brambles along the ore road
        q.leaves(X(1700 + (i * 37 % 280)), r.uniform(.4, 2.5), z1 - .05, r.uniform(.35, .65), r.uniform(.15, .5), leaf(*r.choice((('#3f5e4c', '#5f7a54'), ('#445c4a', '#7a8050'), ('#38544a', '#56704e')))), 46, .10)
    q.build()
    q = G('ore road')                                                     # its fence, a telegraph pole, a lamp at danger
    fw = wood('#5a5058', .7, .8, .7)
    for i in range(9):
        x = X(1706 + i * 30)
        q.box(x - .04, x + .04, 2.7, 2.78, z1, z1 + 1.05 + r.uniform(-.06, .06), fw)
    for h in (.45, .85):
        q.box(X(1700), X(1980), 2.68, 2.71, z1 + h, z1 + h + .10, fw)
    x = X(1752)
    q.tube([(x, 2.2, z1), (x + .06, 2.2, z1 + 3.4)], .055, fw, 8)
    for h in (2.6, 3.0):
        q.box(x - .45, x + .5, 2.16, 2.24, z1 + h, z1 + h + .07, fw)
        for k in (-.38, -.12, .18, .42):
            q.lathe([(.03, 0), (.035, .05), (.02, .10), (0, .10)], x + k, 2.2, z1 + h + .07, flat('#7ab0a8', .2), 8)
            q.wire((x + k, 2.2, z1 + h + .15), (X(1995), 2.2, z1 + h + .3), .35, .006)
    q.build()
    q = G('ivy noink')
    st.ivy(q, 1880, 1930, 40, 128, d=-.05, n=230, c=('#3a5a46', '#5a7a52'))
    st.ivy(q, 1700, 1716, 66, 104, d=-.05, n=60, c=('#3a5a46', '#5a7a52'))
    r = random.Random(6)
    bark = flat('#cfc8c0', .8)                                            # a birch leans out from the ledge
    bx, bz = X(1880), z1 - .1
    q.tube([(bx, .6, bz), (bx - .18, .5, bz + .8), (bx - .62, .4, bz + 1.7), (bx - .8, .4, bz + 2.5)], [.07, .06, .04, .02], bark, 8)
    for i in range(7):
        k = r.uniform(.3, 1.)
        q.leaves(bx - .62 * k + r.uniform(-.5, .5), .45, bz + 1. + k * 1.3 + r.uniform(-.2, .2), .5, .42, leaf('#5a7a4e', '#93a052'), 46, .075)
    q.build()
    # name plate and the rules
    g = G('tunnel plates')
    g.box(X(1772), X(1848), -.17, -.10, Z(95.5), Z(83), paint('#24323a', .4, .3, .5))
    g.build()
    text('RAIL TUNNEL', X(1810), Z(89.2, -.18), .30, flat('#f2e8cc', .6), 'BebasNeue-Regular.ttf', y=-.185, ext=.006, bev=0, name='text sharp', width=2.35)
    plate((('GAUGE', '#26242e', 1.), ('12 FT 6', '#26242e', 1.)), 1745, 146, 24, 14, bg='#e4dcc8', edge='#26242e')
    plate((('NO WALKING', '#f4ead0', 1.), ('ON THE TRACK', '#f4ead0', 1.), ('SEE OVER', '#ffd070', .8)), 1745, 165, 30, 18, bg='#8a2c28', edge='#f0e0c0')
    geo.card(art2d.graffiti('DOGS', 'tag', ('#e8dcd0', '#e84a7a', '#1c1420'), 3), X(1722), Z(190, -.17), .85, .46, y=-.17, name='card sharp')
    # work lamps on a string: they go in with you, every third one lit
    zc = Z(102)
    g = G('lamp string')
    pts = [(X(1776), .35, zc - .95), (X(1790), .5, zc - .55), (X(1806), 1.0, zc - .62), (X(1822), 1.7, zc - .72), (X(1826), 2.6, zc - .95), (X(1828), 3.6, zc - 1.2)]
    for a, b in zip(pts, pts[1:]):
        g.wire(a, b, .10, .010)
    for i, p in enumerate(pts[1:]):
        on = i % 2 == 0
        g.lathe([(.03, .08), (.045, 0), (0, 0)], p[0], p[1], p[2] - .12, iron(), 8)
        if not on:
            g.ball(p[0], p[1], p[2] - .17, .04, flat('#6a6460', .3), 8)
        else:
            with grab() as o:
                q = G('tunnel bulb %d' % i)
                q.ball(p[0], p[1], p[2] - .17, .045, emit('#ffcf88', 9, 3.4), 8)
                q.build()
                light('POINT', (p[0], p[1] - .05, p[2] - .3), 34, '#ffb868', .06)
            if i == 2:
                K.flicker('tunnel_bulb' + ('_shut' if K.state == 'tunnel_chained' else ''), (1770, 1850, 106, 226), o, 'buzz', every=[5, 13])
    g.build()
    # the tunnel breathes
    c = geo.card(mist_png(), X(1810), Z(198, -.1), 2.8, 1.25, y=-.10, glow=.35, name='card noink flat mist')
    K.sprite('breath', 'drift', 1810, 198, [c], to=[-9, 7], period=8, bob=[2, 5, 0])
    K.add_ambient('drip', 1790, 114, rate=.4)
    K.add_ambient('steam', 1800, 206, w=50, h=6, rate=.35)
    K.glow(1810, 160, 44, '#ffb868', .14, rim=.35)
    # the gate: open, folded back against the sides, its chain on a hook
    g = G('tunnel gate')
    if K.state == 'tunnel_chained':
        old = own(K, 9)
        for sd in (-1, 1):
            wk.barleaf(g, X(1810) + sd * 1.49, -.06, 1.47, 2.95, 0., side=-sd)
        for a, b in (((-.62, 1.55), (.62, 1.05)), ((-.62, 1.02), (.62, 1.52)), ((-1.2, 1.28), (1.2, 1.24))):
            n = 9
            wk.links(g, [(X(1810) + a[0] + (b[0] - a[0]) * i / n, -.15, a[1] + (b[1] - a[1]) * i / n - .12 * math.sin(math.pi * i / n)) for i in range(n + 1)], .05, metal('#b4b8c0', .3, .2, .3))
        x, z = X(1810), 1.02
        g.box(x - .13, x + .13, -.27, -.18, z - .14, z + .08, brass())
        g.ring(x, 0, z + .09, .07, .10, -.24, -.21, steel(), 16, 0, math.pi)
        g.lathe([(0, 0), (.025, 0)], x, -.275, z - .02, flat('#1a1820'), 8, 'y')
        plate((('CLOSED', '#b82a22', 1.1), ('ASK OTTO', '#26242e', .9), ('(DON\'T)', '#5a5660', .6)), 1810, 158, 38, 21, d=-.20, bg='#e6dcc4', font_='PermanentMarker-Regular.ttf', rot=-.03)
        K.rng = old
    else:
        old = own(K, 9)
        for sd in (-1, 1):
            wk.barleaf(g, X(1810) + sd * 1.44, .14, 1.45, 2.4, 84., side=-sd)
        wk.links(g, [(X(1762), -.08, 1.5 - i * .1) for i in range(9)], .045, metal('#b4b8c0', .3, .2, .3))
        K.rng = old
    g.build()


def foundry_end(K):
    """the last yard before the foundry: its door, and the heat behind it"""
    old = own(K, 31)
    bolted = K.state == 'foundry_bolted'
    g = G('foundry door')
    m = wk.plate('#5a4a4c', .8, .7, rust=.5)
    x0, x1, z1 = X(1890), X(1960), Z(120)
    g.box(x0 - .16, x1, -.30, -.17, 0, z1 + .2, wk.struct('#3c4652'))
    g.box(x0 - .16, x1, -.42, -.17, z1 + .06, z1 + .24, wk.struct('#4a5662'))
    if bolted:
        g.box(x0, x1, -.36, -.30, .04, z1, m)
        for z in (.95, 1.75):
            g.box(x0 - .2, x1, -.46, -.38, z, z + .13, paint('#c8a030', .5, .5, .6))
            g.box(x0 + .1, x0 + .24, -.49, -.36, z - .06, z + .19, iron())
        g.ring(x0 + .55, 0, 1.55, .06, .085, -.50, -.47, steel(), 14, 0, math.pi)
        g.box(x0 + .44, x0 + .66, -.52, -.44, 1.34, 1.56, brass())
    else:
        g.box(x0, x1, -.32, -.305, .04, z1, wk.hallglow('#d2602e', 1.25, 0., z1 * 1.3))
        dk = flat('#2a1c24', .9)
        g.box(x0, x1, -.33, -.322, .02, .32, dk)                         # against the glow: a ladle on its hook, a man's helmet on a post
        g.slab([(X(1903), 1.05), (X(1919), 1.05), (X(1922), 1.85), (X(1900), 1.85)], -.34, -.332, dk)
        g.tube([(X(1901), -.34, 1.8), (X(1911), -.34, 2.5), (X(1921), -.34, 1.8)], .025, dk, 5)
        g.tube([(X(1911), -.34, 2.5), (X(1911), -.34, z1)], .03, dk, 5)
        g.box(x0 - .16, x0 + .14, -.38, -.33, .04, z1, m)
        light('AREA', (X(1908), -.5, 1.4), 40, '#ff7a34', 1., (math.radians(-60), 0, 0), 1.6)
        K.glow(1908, 170, 44, '#ff8038', .16, rim=.5)
    g.build()
    plate((('FOUNDRY', '#f4ead0', 1.),), 1903, 111, 32, 9, d=-.44, bg='#7a2a26')
    K.rng = old


# ================================================================================================= overhead, foreground
def overhead(K):
    g = G('cables')
    for a, b, sag in (((262, 60, 4.), (400, 96, 2.4), .3), ((700, 92, 2.4), (1048, 60, 1.6), .55), ((1252, 58, 1.), (1300, 68, .1), .15), ((1700, 72, .1), (1724, 62, .0), .05)):
        g.wire((X(a[0]), a[2], Z(a[1], a[2])), (X(b[0]), b[2], Z(b[1], b[2])), sag, .012)
    g.build()


def front(K):
    with grab() as o:                                                     # a pair of wheels waiting for their wagon
        g = G('fg wheels')
        wk.wheelset(g, 218, 400, r=1.25, d=D(400), spoked=True)
        wk.wheelset(g, 304, 400, r=1.15, d=D(400) + .2, spoked=False)
        g.build()
    K.front('wheels', [(260, 384), (1420, 384)], o, parallax=1.25)
    with grab() as o:                                                     # heads of a stack of rails
        g = G('fg rails')
        r = random.Random(2)
        for j in range(6):
            for i in range(9 - j):
                x, z = X(716 + i * 11 + j * 5.5), j * .30
                g.box(x - .15, x + .15, D(392), D(392) + .45, z, z + .05, flat('#8a5238', .9))
                g.box(x - .025, x + .025, D(392), D(392) + .45, z + .05, z + .20, flat('#8a5238', .9))
                g.box(x - .075, x + .075, D(392), D(392) + .45, z + .20, z + .27, flat('#d8c8a4', .8))
        g.build()
    K.front('railheads', [(760, 384), (1660, 384)], o, parallax=1.25)
    with grab() as o:                                                     # a ground frame of levers with a lantern hung on it
        g = G('fg levers')
        d = D(396)
        g.box(X(1066), X(1134), d - .1, d + .2, .0, 1.05, metal('#46505c', .5, .5, .6))
        for i in range(6):
            x, t = X(1072 + i * 11), (.0, .25, .0, .0, .25, .0)[i]
            g.tube([(x, d, .95), (x + t, d, 1.75)], .04, flat(('#b83a2c', '#2f5a9c', '#b83a2c', '#d8a83a', '#2a2a32', '#b83a2c')[i], .5), 8)
            g.tube([(x + t, d, 1.75), (x + t * 1.35, d, 2.15)], .036, metal('#c8ced6', .25, .05, .2), 8)
        g.lathe([(0, 0), (.13, 0), (.13, .05), (.10, .07), (.10, .26), (.13, .28), (.06, .38), (0, .40)], X(1150), d, 1.2, metal('#7a5a3a', .4, .4, .5), 16)
        g.lathe([(.104, .08), (.104, .25)], X(1150), d, 1.2, emit('#ffb860', 4, 2.2), 16)
        g.box(X(1140), X(1160), d - .2, d + .2, 0, 1.2, wood('#5a4a40'))
        g.build()
    K.front('levers', [(1110, 384)], o, parallax=1.3)
    with grab() as o:                                                     # a buffer beam
        g = G('fg buffer')
        d = D(400)
        g.box(X(480), X(572), d, d + .3, 1.25, 1.85, paint('#a83a2c', .5, .5, .7))
        for u in (492, 560):
            g.box(X(u) - .16, X(u) + .16, d + .3, d + .6, 0, 1.95, wood('#5a4a42', .8, .8, .8))
            g.lathe([(.12, 0), (.12, -.3), (.34, -.32), (.35, -.38), (0, -.42)], X(u) + (.25 if u < 520 else -.25), d, 1.55, iron(), 26, 'y')
        g.box(X(521), X(531), d - .1, d, 1.35, 1.72, iron())
        g.build()
    K.front('buffer', [(526, 384), (1880, 384)], o, parallax=1.25)


def build(K):
    ground(K)
    engine_shed(K)
    canteen(K)
    wagons(K)
    gantry(K)
    switch_house(K)
    beside_switch(K)
    small_life(K)
    wheel_shop(K)
    tunnel(K)
    foundry_end(K)
    overhead(K)
    front(K)
    K.add_life('birds', y=[8, 54], rate=.06)
    K.add_life('pigeons', x=191, y=232, count=4)
    K.add_life('pigeons', x=1745, y=231, count=4)
    K.add_ambient('dust_motes', 960, 180, w=1900, h=80, rate=.7)
    K.add_ambient('paper', 1100, 300, w=600)
