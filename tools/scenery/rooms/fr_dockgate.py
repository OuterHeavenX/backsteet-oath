"""Dockside Gate: the promise and the fence. In the pouring rain a hoarding as long as a warehouse shows blue sky, white towers and a
calm sea; left of it stand the rusty containers of a port that still works, right of it wire, a slate steel gate and a horn.

Light: grey-teal from the ceiling of cloud; the hoarding is lit cold and even; warm are only the places of people: the container
somebody lives in, the watch window in the brick tower, the lamp over the warehouse door. A search light sweeps from the tower.

Stories, from left to right: the container that is somebody's home (WIPE YOUR FEET), Eli's poster beside it; the dockers' goal chalked on
the tower, US 3 FENCE 0; the hoarding (ARTIST HAS NOT SEEN BELLWETHER) with the potted rose somebody prunes at its foot; the old name of the
fishermen's co-op that keeps coming back through Greyline's paint; BEWARE OF THE DOG and the dog; the patrol rota on which every night
is HOLT; the gate, and what stands behind it once it is open.

The hoarding x 640 to 1000, y 85 to 195 is flat and evenly lit: Kiki paints her answer over it (quest paint3, state mural_paint3, kit/murals.py).
Nothing solid stands in front of these lines."""
import random

from PIL import Image, ImageDraw

from district import floodgate
from kit import life
from kit import murals as mu
from kit import skyworks as sw
from kit import street as st
from kit import vehicles as vh
from kit import works as wk
from kit.arch import *
from scn import shade as mats
from scn.all import *

PREVIEW = ['nico', 'grays_brawler', 'sabine', 'grays_blocker', 'kiki', 'fell']
META = dict(floodgate.META, cast_shadow=dict(dir=[0., .2], alpha=0.))
GATE = (1330, 1440, 60, 268)
STATES = dict(
    eli_gone_a=dict(region=(230, 262, 170, 212), requires='boss_rook'),             # Eli is home: nobody needs the poster any more
    fells_car=dict(region=(446, 632, 160, 246), requires='quest:case4=active', entry=True),     # "His driver can't be far." (and he does not vanish while Fell looks on)
    kiki_kit=dict(region=(996, 1052, 160, 234), requires='quest:paint3=step1'),    # Gus's hull paint, a roller, his brush
    mural_paint3=dict(region=(632, 996, 77, 330), requires='quest:paint3=done'),    # BELLWETHER ISN'T FOR SALE
    gate_open=dict(region=GATE, requires='boss_sabine'),                            # Captain Holt no longer carries the key
)
SLAB, CAPS, HAND = 'AlfaSlabOne-Regular.ttf', 'BebasNeue-Regular.ttf', 'PermanentMarker-Regular.ttf'
CREAM, INK, RED, SLATE = '#efe6d0', '#1c1f24', '#b8322a', '#56616a'
WD = 1.9                                                                            # the warehouse stands this far behind the fence


class own:
    """a part with its own dice, so that a story state cannot shift what is built after it"""
    def __init__(s, K, seed):
        s.K, s.seed = K, seed

    def __enter__(s):
        s.old, s.K.rng = s.K.rng, random.Random(s.seed)
        return s.K.rng

    def __exit__(s, *a):
        s.K.rng = s.old


# ================================================================================================= pictures
@art2d.cached
def note(rows, bg='#f0ead8', w=200, h=140, border=None, nails=False):
    """a plain sign: rows = (text, font, size, line, colour)"""
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=max(3, w // 60))
    if nails:
        for x, y in ((12, 12), (w - 13, 12), (12, h - 13), (w - 13, h - 13)):
            d.ellipse((x - 4, y - 4, x + 4, y + 4), fill='#6a5a50')
    for t, f, s, y, c in rows:
        d.text((w / 2, y), t, font=art2d.fit(d, t, f, w - 24, s), fill=c, anchor='mm')
    return im


@art2d.cached
def promise(q=5):
    """the hoarding, 360 x 129 units: Bellwether as Greyline would like it"""
    w, h = 360 * q, 129 * q
    im = Image.new('RGBA', (w, h), '#d8e4e4')
    d, r = ImageDraw.Draw(im), random.Random(4)
    S_ = lambda *a: tuple(int(v * q) for v in a)
    mix = lambda a, b, t: tuple(int(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t) for i in (1, 3, 5))
    for i in range(52 * q):                                                         # a sky this town has not seen since May
        d.line((0, i, w, i), fill=mix('#6fb0cc', '#f2e8cc', min(1., i / (50. * q)) ** 1.2))
    for x, y, a in ((40, 12, 26), (152, 27, 20), (232, 8, 24), (338, 19, 22)):      # small obedient clouds
        for k in range(4):
            d.ellipse(S_(x - a + k * a * .45, y - 3 - (k % 2) * 2.4, x - a + k * a * .45 + a * .7, y + 3), fill='#f8f4e8')
    d.polygon([S_(0, 47), S_(60, 40), S_(130, 45), S_(210, 38), S_(300, 44), S_(360, 39), S_(360, 53), S_(0, 53)], fill='#9cbcaa')
    d.rectangle(S_(0, 51, 360, 66), fill='#7cb8c4')                                 # the bay, ironed
    for i in range(44):
        x, y = r.uniform(0, 350), r.uniform(52, 64)
        d.line(S_(x, y, x + r.uniform(4, 14), y), fill='#a8d4d4', width=max(1, q // 3))
    for x, tw, top in ((226, 15, 20), (246, 12, 10), (263, 17, 16), (285, 13, 4), (303, 16, 22), (324, 13, 13), (341, 15, 25)):          # towers: white, whiter
        d.rectangle(S_(x, top, x + tw, 57), fill='#f6f4ec')
        d.rectangle(S_(x + tw * .68, top, x + tw, 57), fill='#bccdd2')
        for yy in range(int(top) + 3, 55, 3):
            d.line(S_(x + 1.4, yy, x + tw * .62, yy), fill='#94b4c0', width=max(1, int(q * .7)))
        d.rectangle(S_(x + tw * .3, top - 2.4, x + tw * .55, top), fill='#dfe6e2')
        d.rectangle(S_(x + 1, 58, x + tw - 1, 58 + (57 - top) * .16), fill='#b0d4d6')
    d.polygon([S_(0, 57), S_(120, 60), S_(214, 57), S_(360, 57), S_(360, 66), S_(0, 66)], fill='#8cb47c')     # a lawn. Keep off.
    for x in (12, 34, 60, 88, 118, 212, 222, 260, 281, 300, 320, 338, 356):
        d.rectangle(S_(x - .5, 54, x + .5, 60), fill='#7a6248')
        d.ellipse(S_(x - 3.6, 47, x + 3.6, 55.4), fill='#5a9a66')
        d.ellipse(S_(x - 2.6, 47.4, x + 1.0, 51.4), fill='#7ab87c')
    d.polygon([S_(160, 55), S_(160, 36), S_(173, 55)], fill='#f8f4ea')              # one boat, white
    d.polygon([S_(158, 55), S_(158, 40), S_(150, 55)], fill='#e4e8e4')
    d.polygon([S_(147, 56), S_(176, 56), S_(172, 60), S_(151, 60)], fill='#f8f6ee')
    for x, c, k in ((46, '#e8eef0', 1.), (50.5, '#dce4ea', .92), (54, '#f0f0ea', .6), (101, '#e4eaee', 1.), (106, '#eef0ec', .95), (195, '#e8ecf0', 1.), (199, '#f0eee8', .55)):   # people without faces
        d.ellipse(S_(x - 1.3 * k, 63 - 11 * k, x + 1.3 * k, 63 - 8.4 * k), fill='#d8b89c')
        d.rounded_rectangle(S_(x - 1.7 * k, 63 - 8.2 * k, x + 1.7 * k, 63), int(1.4 * q * k), fill=c)
    d.polygon([S_(16, 23 - 9), S_(24, 23 + 6), S_(8, 23 + 6)], fill='#33454f')       # mark and name on the sky
    d.polygon([S_(16, 23 - 2), S_(20, 23 + 6), S_(12, 23 + 6)], fill='#dfe8dc')
    f = art2d.fit(d, 'GREYLINE DEVELOPMENT', CAPS, 176 * q, 27 * q)
    d.text(S_(29, 23), 'GREYLINE DEVELOPMENT', font=f, fill='#33454f', anchor='lm')
    d.rectangle(S_(0, 66, 360, 93), fill='#e9e4d4')                                  # the only sentence that matters
    f = art2d.font(SLAB, 25 * q)
    t = 'PRIVATE PROPERTY'
    tw = sum(d.textlength(c, font=f) for c in t)
    gap = (338 * q - tw) / (len(t) - 1)
    x = 11 * q
    for c in t:
        d.text((x, 79.6 * q), c, font=f, fill=RED, anchor='lm')
        x += d.textlength(c, font=f) + gap
    d.rectangle(S_(0, 93, 360, 129), fill='#40515a')
    d.rectangle(S_(0, 93, 360, 94), fill='#2f3d46')
    for x, t in ((62, 'NO FISHING'), (180, 'NO SITTING'), (298, 'NO LOOKING AT THE SEA')):
        d.text(S_(x, 102), t, font=art2d.font(CAPS, int(9.5 * q)), fill='#a4b4b8', anchor='mm')
    d.text(S_(356, 63.4), 'ARTIST HAS NOT SEEN BELLWETHER', font=art2d.font(CAPS, int(7.6 * q)), fill='#1f3a36', anchor='rm')
    d.line(S_(289, 3, 289.6, 9), fill='#fbfbf4', width=q)                            # a gull's opinion
    a = Image.new('RGBA', (w, h), (0, 0, 0, 0))                                      # the joints of the sheets and a little rain
    e = ImageDraw.Draw(a)
    for i in range(1, 8):
        e.line(S_(i * 45, 0, i * 45, 129), fill=(20, 40, 46, 105), width=max(2, q // 2))
        for y in range(6, 129, 14):
            for sx in (-1.6, 1.6):
                e.ellipse(S_(i * 45 + sx - .35, y - .35, i * 45 + sx + .35, y + .35), fill=(50, 66, 70, 130))
    for _ in range(90):
        x, y = r.uniform(0, 360), r.uniform(0, 40)
        e.line(S_(x, y, x, y + r.uniform(20, 80)), fill=(70, 96, 100, 16), width=int(q * r.uniform(.6, 2.4)))
    im.alpha_composite(a)
    return im


@art2d.cached
def goal(w=300, h=440):
    """a goal in chalk, and the score"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d, r = ImageDraw.Draw(im), random.Random(2)
    c = (232, 230, 216, 235)

    def ln(a, b, wd=9):
        for k in range(3):
            j = lambda: r.uniform(-3, 3)
            d.line((a[0] + j(), a[1] + j(), b[0] + j(), b[1] + j()), fill=c[:3] + (150,), width=wd - k * 2)
    ln((22, 432), (22, 200), 12)
    ln((22, 200), (278, 200), 12)
    ln((278, 200), (278, 432), 12)
    for i in range(1, 6):
        ln((22 + i * 43, 206), (22 + i * 43, 428), 3)
    for i in range(1, 5):
        ln((26, 200 + i * 46), (274, 200 + i * 46), 3)
    d.text((150, 52), 'US 3', font=art2d.font(HAND, 88), fill=c, anchor='mm')
    d.text((150, 138), 'FENCE 0', font=art2d.fit(d, 'FENCE 0', HAND, 284, 84), fill=c, anchor='mm')
    return im


@art2d.cached
def rota(w=220, h=300):
    im = Image.new('RGBA', (w, h), '#ece6d2')
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 52), fill='#40515a')
    d.text((w / 2, 27), 'PATROL', font=art2d.font(CAPS, 54), fill='#f0ead8', anchor='mm')
    for i, t in enumerate(('MON', 'TUE', 'WED', 'THU', 'FRI')):
        y = 80 + i * 47
        d.text((14, y), t, font=art2d.font(CAPS, 46), fill='#33404a', anchor='lm')
        d.text((w - 12, y), 'HOLT', font=art2d.font(HAND, 38), fill='#a83028', anchor='rm')
        d.line((10, y + 24, w - 10, y + 24), fill='#a8a494', width=3)
    return im


def hang(path, u, y, w, h, d, rot=0., name='card sharp', **k):
    return card(path, X(u), Z(y, d), w, h, y=d, rot=rot, name=name, **k)


# ================================================================================================= x 0..110: a crane behind the stacks
def crane(K):
    """one leg of the old dock crane, close behind the containers; the rest of it is lost in the cloud"""
    g, d, c = G('crane leg'), 5.2, wk.struct('#8a4a3c', .55)
    z0, z1 = 0., Z(-34, d)
    for a in (34, 96):
        x = X(a)
        g.box(x - .20, x + .20, d - .2, d + .2, z0, z1, c)
        for z in range(1, int(z1), 2):
            g.box(x - .24, x + .24, d - .23, d - .2, z, z + .14, c)
    n = 6
    for i in range(n):
        a, b = Z(110 - i * 26, d), Z(110 - (i + 1) * 26, d)
        p, q = (X(34), X(96)) if i % 2 else (X(96), X(34))
        g.tube([(p, d, a), (q, d, b)], .06, c, 6)
        g.box(X(34), X(96), d - .08, d + .08, b - .07, b + .07, c)
    x = X(96) + .34                                                                  # ladder, and a cabin that nobody has switched off
    for a in (-.16, .16):
        g.tube([(x + a, d - .1, 3.), (x + a, d - .1, z1)], .022, wk.struct('#c0a050', .5), 5)
    for k in range(30):
        g.tube([(x - .16, d - .1, 3.2 + k * .3), (x + .16, d - .1, 3.2 + k * .3)], .014, wk.struct('#c0a050', .5), 4)
    zc = Z(34, d)
    g.box(X(44), X(88), d - .9, d - .25, zc, zc + 1.6, paint('#c09a48', .5, .5, .8), skip='')
    g.quad(X(48), X(66), zc + .55, zc + 1.4, d - .915, emit('#ffcf86', 5., 2.0))
    g.quad(X(69), X(85), zc + .55, zc + 1.4, d - .915, emit('#e8b870', 3., 1.2))
    g.box(X(43), X(89), d - 1.0, d - .2, zc + 1.6, zc + 1.7, c)
    g.box(X(43), X(89), d - 1.0, d - .2, zc - .1, zc, c)
    g.build()
    hang(note((('No. 3', SLAB, 90, 52, '#f0e4c8'),), '#8a4a3c', 240, 100), 65, 53, 1.3, .54, d - .27)
    wk.beacon(K, 'craneeye', 34, -8, d - .2, '#ff4a34', 'blink', 2.6, 10, .1)


# ================================================================================================= x 0..600: the containers
def home(K):
    """somebody has made a room of it: x 162..230"""
    g = G('home box')
    wk.container(g, 196, .02, 0., 'BELLWETHER', 'end', ajar=112, fill='home', lit=46, rust=.8)
    g.box(X(182), X(210), D(218.4), D(215.2), .0, .025, flat('#6a4a34', 1.))         # mat
    g.build()
    floor_card(note((('WIPE YOUR FEET', CAPS, 70, 40, '#e8d8b0'),), '#6a4a34', 300, 80), X(196), (D(218.3) + D(215.3)) / 2, 1.0, .36, z=.028, name='floor sharp noink flat')
    with grab() as o:
        q = G('home lamp')
        x, d, z = X(222), -.16, 1.95
        q.tube([(x + .1, .0, z + .30), (x, d, z + .32), (x, d, z + .2)], .012, iron(), 5)
        q.lathe([(.075, 0), (.085, .02), (.085, .17), (.05, .22), (0, .23)], x, d, z - .02, emit('#ffc060', 14, 3.2), 12)
        q.lathe([(.10, .20), (.05, .26), (0, .27)], x, d, z - .02, iron(), 12)
        q.build()
        light('POINT', (x, d - .15, z), 30, '#ffb860', .08)
    K.flicker('homelamp', (196, 246, 146, 226), o, 'buzz', every=[5, 14])
    K.glow(222, 164, 34, '#ffb860', .18, link='homelamp')


def boxes(K):
    g = G('containers')
    c = lambda u, z, line, view='side', d=.0, **k: wk.container(g, u, d, z * 2.595, line, view, **k)
    c(74, 0, 'PELICAN & SON', rust=.6)
    c(70, 1, 'ORRIN BAY', d=.04, rust=.5)
    c(268, 0, 'RIVERLINE', 'end', rust=.7)
    c(337, 0, 'BRINE BROS.', 'end', d=.03, rust=.6)
    c(288, 1, 'MARIGOLD', d=.05, rust=.7, dents=1)
    c(492, 0, 'SALT & STERN', d=.02, rust=.8, at=(.50, None, .92))                   # the boom of the gate stands left of both names
    c(499, 1, 'BRINE BROS.', d=.05, rust=.5, at=(.36, None, 1.))
    c(447, 2, 'PELICAN & SON', 'end', d=.05, rust=.7)
    c(398, 0, 'GREYLINE', d=3.1, rust=.3)                                            # one more in the passage, further back
    c(596, 0, 'BELLWETHER', 'end', d=2.6, rust=.8)
    g.build()
    home(K)
    if K.state != 'eli_gone_a':
        hang(art2d.poster('missing'), 246, 191, .44, .60, -.055, -.03)
    # weather vane with a bent arrow on the third row, and who sits up there
    g = G('vane')
    x, d, z = X(536), .8, 2 * 2.595
    g.tube([(x, d, z), (x, d, z + .95)], .022, iron(), 6)
    for a in (-.22, .22):
        g.tube([(x, d, z + .55), (x + a, d, z + .55)], .012, iron(), 4)
    g.build()
    with grab() as o:
        q = G('vane arrow')
        q.box(x - .42, x + .42, d - .012, d + .012, z + .94, z + .97, iron())
        q.poly([(x + .42, d - .015, z + .86), (x + .62, d - .015, z + .90), (x + .42, d - .015, z + 1.05)], iron())
        q.poly([(x - .42, d - .015, z + .955), (x - .60, d - .015, z + 1.10), (x - .60, d - .015, z + .90)], iron())
        q.build()
    K.sprite('vane', 'sway', 536, SY(z + .95, d), o, amp=9, speed=1.6)
    life.alive(K, 'gull roof', 'gull', 428, SY(3 * 2.595, .7) + 1, -1, .7)
    life.bird(K, 'gull', 316, SY(2 * 2.595, .8), 'stand', 1, .8)
    life.bird(K, 'gull', 254, SY(2 * 2.595, 1.0), 'look', -1, 1.0)
    # hook of a yard crane coming down between the stacks
    wk.hook(K, 'yardhook', 182, -28, 104, d=1.2, load='sling', amp=1.6, speed=.5)
    # what leans, lies and drips at the foot
    g = G('foot of stacks')
    wk.tarp(g, 52, 217.4, 2.5, .95, 'boat', '#2f6a78', deep=.42)
    st.crates(g, 104, 217.4, 3, ('#3a6aa8', '#c8702e', '#4a8a5a'))
    wk.load(g, 372, 217, 'reel', 1.0, .95, deep=.5)
    for i, (u, c_) in enumerate(((142, '#3f6a72'), (153, '#a8542e'))):
        g.lathe([(.27, 0), (.29, .02), (.27, .04), (.27, .29), (.29, .31), (.27, .33), (.27, .58), (.29, .60), (.27, .62), (.27, .84), (.24, .85), (0, .84)], X(u), D(216.5) + .22 + i * .1, 0, paint(c_, .4, .5, .8, under='#7a4426'), 20)
    g.build()
    hang(note((('RAIN', HAND, 62, 42, INK), ('FREE. TAKE SOME', HAND, 40, 96, INK)), '#e8dcb8', 230, 130), 141, 203, .50, .29, D(216.5) - .075, .05)
    for u, y in ((157, 78), (312, 145), (578, 78)):
        K.add_ambient('drip', u, y, rate=.4)
    g = G('chain')
    wk.links(g, [(X(404), .0, 2.5), (X(404), -.03, 1.9), (X(404), .0, 1.2)], .05)
    g.build()
    # cable to the booth, with its loop
    g = G('cable noink')
    d = D(230) + .6
    g.wire((X(412), .1, 2.59 * 2), (X(420), d, Z(171, d)), .35, .014, rubber())
    g.wire((X(585), .1, 2.59 * 2), (X(612), .0, Z(98)), .3, .014, rubber())
    g.build()


def boom(K):
    """the arm by the booth is up: whoever should let it down has gone. x 448"""
    g, d, x = G('boom'), D(218.2) + .1, X(452)
    g.box(x - .17, x + .17, d - .02, d + .3, 0, .92, paint('#c8a038', .45, .6, .7))
    g.box(x - .19, x + .19, d - .04, d + .32, .92, .96, iron())
    a, L, n = math.radians(82), 3.5, 9
    v = (math.cos(a), math.sin(a))
    p = lambda t, s: (x + v[0] * t - v[1] * s, .80 + v[1] * t + v[0] * s)
    for i in range(n):
        t0, t1 = -.35 + (L + .35) * i / n, -.35 + (L + .35) * (i + 1) / n
        q = [p(t0, -.055), p(t0, .055), p(t1, .055), p(t1, -.055)]
        g.slab([(b[0], b[1]) for b in q][::-1], d - .10, d - .06, paint(('#e8e2d0', '#b8382c')[i % 2], .4, .4, .6))
    g.box(*sorted((p(-.62, 0)[0], p(-.62, 0)[0] + .30)), d - .13, d - .03, .16, .42, iron())
    g.lathe([(.09, -.01), (.09, .01)], x, d - .11, .80, steel(), 14, 'y')
    g.build()
    hang(note((('UP', SLAB, 90, 48, INK), ('UNTIL FURTHER NOTICE', CAPS, 30, 104, INK)), '#e8c860', 180, 130), 452, 206, .30, .22, d - .03)


# ================================================================================================= x 600..640: the brick tower
def tower(K):
    f = Face(600, 638, 24, brick('#8a5444', '#6a4038', grime=.95, soot=.4), trim=stone('#a8a898'), name='tower')
    f.plinth(.5, .05)
    h = f.hole(610, 629, 66, 92)
    g = f.g
    g.box(h[0], h[1], 1.3, 1.34, h[2] - .6, h[3] + .1, roomwall('#c89a62', '#ffb860', 1.5, h[2], h[3]))
    g.box(h[0] - .1, h[1] + .1, .3, 1.34, h[2] - .62, h[2] - .6, flat('#6a5a4a'))
    g.box(h[0] - .08, h[1] + .08, -.10, .02, h[2] - .10, h[2], stone('#a8a898'))
    for a in ((h[0] + h[1]) / 2,):
        g.box(a - .018, a + .018, .06, .10, h[2], h[3], iron())
    g.lathe([(.05, 0), (.05, .12), (0, .12)], h[1] - .12, .2, h[2], flat('#d8d0b8'), 12)       # the watchman's cup
    light('POINT', ((h[0] + h[1]) / 2, .6, h[3] - .15), 26, '#ffc070', .08)
    living('watch', 'townd', X(618), .8, h[2] - .80, 'talk', 4, 2.4, clip=(609, 630, 65, 93), wait=[4, 11], dress=5, gate=dict(unless='boss_sabine'))
    K.glow(619, 80, 26, '#ffc070', .14)
    f.cornice(24, h=.3, proj=.16, teeth=True)
    f.lamp(608, 112, 'cage', '#ffb050', 46)
    f.pipe(635, 30)
    # the bell for fire, and its rope
    x, z = X(620), Z(124)
    g.lathe([(.21, -.10), (.20, -.13), (.13, -.17), (0, -.18)], x, 0, z, paint('#b8322a', .3, .3, .5), 24, 'y')
    g.lathe([(.04, -.18), (.03, -.2), (0, -.2)], x, 0, z, brass(), 10, 'y')
    f.roof(2.0)
    f.done()
    hang(note((('FIRE', SLAB, 60, 34, CREAM),), RED, 160, 66), 620, 135, .50, .21, -.02)
    hang(goal(), 618.5, 181, .98, 1.72, -.012, name='chalk noink sharp')
    # the search light
    g = G('searchlight')
    x, d, z = X(620), .5, Z(24) + .1
    g.box(x - .24, x + .24, d - .2, d + .2, z - .1, z + .08, iron())
    for sd in (-.30, .30):
        g.box(x - .03, x + .03, d + sd * .8 - .02, d + sd * .8 + .02, z, z + .62, iron())
    g.lathe([(.27, -.24), (.28, -.2), (.28, .14), (.18, .24), (0, .26)], x, d, z + .58, metal('#5a666c', .4, .3, .5), 20, 'x')
    g.build()
    zl = z + .58
    with grab() as o:                                                                 # it feels its way over the stacks and the cloud
        q, h, y = -1.30, 6.6, d - .45
        a, b, w = math.sin(q), math.cos(q), h * .11
        sw._quad('searchbeam noink flat', [(x + a * h + b * w, y, zl + b * h - a * w), (x + a * h - b * w, y, zl + b * h + a * w), (x - b * w, y, zl + a * w), (x + b * w, y, zl - a * w)],
                 sw._film(sw._beampic('#e6f4f4', .07, .92, .85), .42))
    K.sprite('searchbeam', 'sway', 620, SY(zl, d - .5), o, amp=11, speed=.24)
    K.glow(612, SY(zl, d), 30, '#e4f4f4', .20)


# ================================================================================================= x 640..1000: the promise
def promise_wall(K):
    g = G('hoarding')
    x0, x1, z1 = X(640), X(1000), Z(85)
    W = wood('#7c6650', .6, .8, .9)
    g.box(x0, x1, .004, .05, .0, z1, flat('#40515a'))
    g.box(x0 - .04, x1 + .06, -.10, .08, z1 + .01, z1 + .09, W)
    g.box(x0, x1, -.055, .0, .0, .20, W)
    for i in range(9):                                                                # timber legs behind, struts to the ground
        x = x0 + (x1 - x0) * i / 8
        g.box(x - .06, x + .06, .05, .17, 0, z1, W)
        g.tube([(x, .15, z1 * .7), (x, 1.5, 0)], .04, W, 5)
    g.box(x1 - .02, x1 + .07, -.05, .14, 0, z1, W)
    g.build()
    card(mu.not_for_sale(promise()) if K.state == 'mural_paint3' else promise(), (x0 + x1) / 2, z1 / 2, x1 - x0, z1, y=-.004, rough=.7, glow=.30, name='card sharp')
    # even light: two long soft lamps that nobody sees
    light('AREA', ((x0 + x1) / 2, -3.4, 5.6), 250, '#e4f0f2', x1 - x0, (math.radians(56), 0, 0), 1.2)
    # gulls like it: something to sit on
    life.alive(K, 'gull sign', 'gull', 772, 81.5, 1, 0.)
    life.bird(K, 'gull', 806, 81.5, 'stand', -1, 0.)
    life.bird(K, 'gull', 934, 81.5, 'look', 1, 0.)
    rose(K)
    g = G('blown against it')
    st.bags(g, 958, 218, 2)
    g.rbox(X(706), D(217.4), 0, .34, .2, .22, .3, wood('#a88858', .5, .6, .7))
    g.build()
    for u, n in ((664, 10), (700, 7), (752, 12), (806, 8), (914, 13), (984, 12)):
        st.weeds(K, u, n, 11, h=.17)


def rose(K):
    """the one thing at this fence that somebody looks after: x 868"""
    x, d = X(868), D(218)
    g = G('rose pot')
    T = paint('#b8623c', .7, .3, .6, under='#8a4a30')
    g.lathe([(.12, 0), (.165, .25), (.185, .25), (.185, .32), (.155, .32), (.15, .27), (0, .27)], x, d + .16, 0, T, 22)
    g.lathe([(.20, 0), (.22, .035), (.13, .03)], x, d + .16, 0, T, 22)
    r = random.Random(3)
    for k in range(5):                                                               # the dead heads, in a row, as if counted
        g.ball(x + .32 + k * .10, d + .05, .035, .035, flat('#7a4a34', .9), 8, rz=.028)
        g.tube([(x + .32 + k * .10, d + .05, .03), (x + .34 + k * .10, d + .12, .012)], .007, flat('#5a6a3a'), 4)
    g.build()
    hang(note((('NOT YOURS', HAND, 50, 40, INK),), '#f0e8d0', 210, 80), 868, SY(.17, d) + .4, .28, .10, d - .035, -.05)
    with grab() as o:
        q = G('rose noink')
        base = (x, d + .16, .28)
        P = flat('#4a6a3a', .7)
        for dx, h, big in ((-.17, .46, .075), (.03, .66, .092), (.19, .50, .080), (.11, .34, .05)):
            tip = (x + dx, d + .14, .28 + h)
            q.tube([base, (x + dx * .7, d + .15, .28 + h * .6), tip], .011, P, 5)
            for k in range(5):
                t = .25 + .14 * k
                a, b = x + dx * t * 1.1, .28 + h * t
                sd = 1 if k % 2 else -1
                q.poly([(a, d + .12, b), (a + sd * .05, d + .10, b + .045), (a + sd * .11, d + .11, b + .02), (a + sd * .05, d + .10, b - .015)], leaf('#3f6e40', '#5a8a4a'))
            c = ('#c03040', '#d84858', '#e0707a')
            q.ball(*tip, big, flat(c[0], .6), 12, rz=big * .9)
            for k in range(6):                                                       # petals
                a = k * 1.05
                q.ball(tip[0] + big * .55 * math.cos(a), tip[1] - big * .62, tip[2] + big * .45 * math.sin(a), big * .48, flat(c[1 + k % 2], .6), 8)
            q.ball(tip[0], tip[1] - big * .95, tip[2] + big * .05, big * .36, flat('#a82434', .6), 8)
        q.build()
    K.sprite('rose', 'sway', 868, SY(.28, d), o, amp=3.0, speed=1.15)


# ================================================================================================= the warehouse, from behind the hoarding to the gate
def warehouse(K):
    f = wk.Shed(640, 1334, 60, '#6d7c80', rust=.6, d=WD, other='#7d8a88', name='warehouse')
    lit = (0, 1, 3, 4, 6, 7)
    r = K.rng
    for i, u in enumerate((676, 746, 816, 886, 956)):                                # clerestory above the hoarding
        if i == 3:
            continue
        wk.panes(f, u, 66, 48, 15, lit=('#ffc882', '#ffb868', '#e8d8a8')[i % 3], e=1.3, sill=False, behind=True)
    with grab() as o:
        wk.panes(f, 886, 66, 48, 15, lit='#ffd898', e=1.5, sill=False, behind=True)
    K.flicker('clere', (858, 914, 62, 85), o, 'buzz', every=[4, 12])
    for i, u in enumerate((1040, 1122, 1204, 1290)):
        wk.panes(f, u, 68, 52, 17, lit=('#ffc882', None, '#ffb868', '#e8d8a8')[i] or '#8fb0b0', e=(1.3, .5, 1.2, 1.1)[i], sill=True)
    # the roller door: open a hand's breadth, a lorry waits behind it
    h = f.hole(1010, 1086, 112)
    g = f.g
    zg = .55
    g.box(h[0], h[1], WD + 1.6, WD + 1.65, 0, 2., flat('#1c2226'))
    g.box(h[0] - .2, h[1] + .2, WD + .1, WD + 1.65, -.01, .0, concrete('#4a5456', .8, 0, wet=.4))
    S1 = paint('#7f8c8c', .45, .4, .8, under=wk.RUSTY)
    n = 13
    for i in range(n):
        za, zb = zg + (h[3] - zg) * i / n, zg + (h[3] - zg) * (i + 1) / n
        g.prism([(WD + .10, za + .02), (WD + .06, (za + zb) / 2), (WD + .10, zb - .005), (WD + .16, zb - .005), (WD + .16, za + .02)], h[0], h[1], S1)
    g.box(h[0], h[1], WD + .03, WD + .15, zg - .09, zg + .03, wk.hazard())
    for a in (h[0] - .12, h[1]):
        g.box(a, a + .12, WD - .10, WD + .05, 0, h[3] + .1, wk.struct('#54626a', .5))
        g.lathe([(.12, 0), (.12, .8), (.09, .86), (0, .88)], a + .06, WD - .30, 0, wk.hazard(), 14)
    g.box(h[0] - .16, h[1] + .16, WD - .24, WD + .04, h[3], h[3] + .34, wk.struct('#54626a', .5))
    for a in (h[0] + .55, h[1] - .55):                                               # wheels of the lorry, its lamps, its breath
        g.lathe([(.36, -.10), (.38, 0), (.36, .1), (0, .1)], a, WD + 1.3, .36, rubber(), 20, 'y')
    g.box(h[0] + .30, h[1] - .30, WD + 1.1, WD + 1.4, .42, .60, flat('#3a3034'))
    with grab() as o:
        q = G('tail lamps')
        for a in (h[0] + .48, h[1] - .48):
            q.box(a - .13, a + .13, WD + 1.04, WD + 1.09, .43, .54, emit('#ff3a24', 9, 3.0))
        q.build()
        light('AREA', ((h[0] + h[1]) / 2, WD + .55, .42), 26, '#ff4a30', 2.2, (math.radians(70), 0, 0), .2)
    K.flicker('taillamps', (1004, 1092, 180, 214), o, 'slow', every=[5, 13])
    K.add_ambient('smoke', 1070, 192, rate=.4)
    hang(note((('7', SLAB, 150, 78, '#e4e0ce'),), '#7f8c8c', 170, 150), 1048, 146, 1.15, 1.0, WD + .045, rough=.8)
    # what was here before: the paint does not hold
    g.box(X(1104), X(1326), WD - .052, WD - .046, Z(132, WD), Z(98, WD), paint('#8b969a', .6, .5, .8, under='#6d7c80'))
    wk.wallname(f, "FISHERMEN'S CO-OP", 1215, 113, h=.62, color='#5f6f76', wear=.40, sub='', out=.062, w=7.4)
    hang(note((('EST. 1911', CAPS, 60, 34, '#5f6f76'),), '#8b969a', 200, 64), 1215, 126, .85, .27, WD - .066)
    # small door, lamp, papers
    f.door(1136, w=.95, h=2.05, style='steel', color='#4e6066', transom=0, lit=False)
    f.lamp(1096, 104, 'gooseneck', '#ffb45c', 210)
    f.lamp(1136, 134, 'cage', '#ffb050', 90)
    q1 = light('POINT', (X(1118), .35, 2.7), 190, '#ffab4c', .25)                          # sodium: the one warm place behind the wire
    q2 = light('AREA', (X(1118), -.9, 2.6), 60, '#ffab4c', 1.6, (0, 0, 0), 1.2)
    for q in (q1, q2):                                                               # (no hard glint of it in the puddles)
        q.visible_glossy = False
    K.glow(1096, 112, 36, '#ffbe70', .16)
    K.glow(1136, 140, 24, '#ffb050', .16)
    f.ac(1172, 150)
    f.conduit([(1112, 92), (1112, 178), (1100, 178)])
    f.meter(1106, 1.1)
    wk.fan(K, 'vent7', 1262, 142, .42, d=WD - .06, lit='#c8b080', speed=46, power=0, e=.7)
    f.pitched(34, 2.0, '#5c6a70', drops=(1330, 1094))
    f.done()
    g = G('roof things')
    for u, k in ((716, 'turbine'), (1168, 'hood')):
        roofvent(g, u, 34, WD + 1.5, k)
    wk.flue(K, g, 1010, 42, WD + 1.2, 1.7, .15, .5)
    for i in range(3):                                                               # aerial farm of the guards
        aerial(g, 1290 + i * 12, 34, WD + 1.9, 1.3 + .3 * i, bend=.2 * i, style=('yagi', 'v', 'yagi')[i])
    g.build()
    life.bird(K, 'crow', 1236, SY(Z(34, WD + 2.) + .08, WD + 2.), 'look', -1, WD + 2.)


def dog(K):
    """BEWARE OF THE DOG. The dog: x 1186"""
    g, x, d = G('kennel'), X(1190), .55
    W = paint('#8a5a40', .6, .6, .8, under='#a88a64')
    w, h = .58, .72
    for a, b in ((x - w, x - .30), (x + .30, x + w)):
        g.box(a, b, d, d + .05, 0, h, W)
    g.box(x - .30, x + .30, d, d + .05, .55, h, W)
    g.poly([(x - w, d, h), (x + w, d, h), (x, d, h + .46)], W)
    g.box(x - w, x - w + .05, d, d + 1.1, 0, h, W)
    g.box(x + w - .05, x + w, d, d + 1.1, 0, h, W)
    g.box(x - w, x + w, d + 1.0, d + 1.05, 0, h, flat('#2a2422'))
    R1 = paint('#4e6a6a', .5, .5, .8)
    for sd in (-1, 1):
        a, b = (x + sd * (w + .12), h - .09), (x, h + .50)
        g.slab([a, b, (b[0], b[1] + .05), (a[0], a[1] + .05)] if sd < 0 else [b, a, (a[0], a[1] + .05), (b[0], b[1] + .05)], d - .12, d + 1.1, R1)
    g.lathe([(.14, 0), (.17, .10), (.15, .10), (.12, .03), (0, .03)], x - .92, d - .1, 0, paint('#b8382c', .4, .4, .5), 18)
    g.build()
    hang(note((('BISCUIT', SLAB, 60, 40, CREAM),), '#4e6066', 230, 76), 1190, SY(h + .02, d), .62, .19, d - .02)
    F, N = flat('#c89a60', .95), flat('#241c1c', .4)
    poses = []
    for i in range(4):                                                               # asleep; now and then an eye
        k = (0., .018, .032, .014)[i]
        with grab() as o:
            q = G('biscuit')
            q.ball(x + .02, d + .16, .15 + k, .25, F, 16, rz=.15 + k, ry=.2)         # body
            q.ball(x - .10, d - .03, .17 + k * .5, .135, F, 14, rz=.115)             # head on its paws
            q.ball(x - .13, d - .13, .135 + k * .5, .07, flat('#e4cba0', .95), 12, rz=.055)
            q.ball(x - .135, d - .19, .155 + k * .5, .024, N, 8)
            for sd in (-1, 1):
                q.ball(x - .10 + sd * .125, d - .05, .20 + k * .5, .055, flat('#8a5c38', .95), 10, rz=.10)
                q.ball(x - .08 + sd * .12, d - .15, .035, .05, F, 9, rz=.035)
                a = x - .115 + sd * .055
                if i == 3 and sd > 0:
                    q.ball(a, d - .145, .205, .020, N, 8)
                else:
                    q.box(a - .022, a + .022, d - .152, d - .146, .198 + k * .5, .206 + k * .5, N)
            q.build()
        poses.append(o)

    def pose(i):
        for j, o in enumerate(poses):
            for b in o:
                b.hide_render = j != i
    pose(0)
    K.anim('biscuit', (1176, 1204, SY(.50, d), SY(-.02, d) + 1), 4, 1.6, pose, mode='pingpong')
    light('POINT', (x - .5, d - .5, .9), 9, '#ffd8a0', .2)


def fence(K):
    g = G('fence')
    with own(K, 31):
        wk.fence(g, 1002, 1346, 130, 214, post=57, holes=[(1130, 188, 24, 30, 'tied')], barb=3, mesh=.17, color='#93a2a6')
    g.build()
    g = G('fence signs')
    with own(K, 32):
        wk.notice(g, '', 1190, 160, 1.15, -.03, .02, 'danger', ('BEWARE', 'OF THE DOG'))
        wk.notice(g, '', 1262, 163, 1.25, -.03, -.03, 'danger', ('NO ENTRY', 'SECURITY PATROLS'))
        wk.camera(K, 'eye', 1344, 118, -.05, -1)
    g.build()
    hang(rota(), 1308, 170, .74, 1.0, -.04, .06)
    with own(K, 33):
        wk.caught(K, 'bag', 1078, 150, 'bag')
        wk.caught(K, 'scarf', 1222, 131, 'scarf', k=.8)
        wk.caught(K, 'sheet', 1022, 196, 'paper')
    for u, n in ((1012, 8), (1060, 12), (1112, 9), (1160, 13), (1216, 8), (1282, 14), (1326, 9)):
        st.weeds(K, u, n, 12, h=.2)


# ================================================================================================= x 1340..1440: the gate
def yard(K):
    """what is behind the gate: a wet yard, the back of a lorry, the dock where everything ends up"""
    d = 8.6
    f = Face(1326, 1560, SY(4.6, d), concrete('#77857f', .9, 1.6, .3, wet=.3), d=d, name='dock')
    for u, n in ((1382, '1'), (1426, '2')):
        h = f.hole(u - 13, u + 13, SY(3.0, d), SY(.9, d))
        f.g.box(h[0], h[1], d + 1.4, d + 1.44, h[2] - .6, h[3], roomwall('#66745c', '#c8dca4', .85 if n == '1' else .4, .9, 3.))
        for j, (a, e, c) in enumerate(((.0, .8, '#6a5a44'), (.5, .5, '#8a4a3a'), (.1, 1.15, '#4a5a60'))):       # somebody's furniture
            f.g.box(h[0] + a, h[0] + a + .6, d + 1. + j * .1, d + 1.3 + j * .1, h[2] - .6, h[2] + e, flat(c, .9))
        f.g.box(h[0], h[1], d + .05, d + .1, h[3] - (.3 if n == '1' else 1.5), h[3], paint('#5a6a6c', .5, .4, .8))
        hang(note(((n, SLAB, 80, 50, INK),), '#d8b048', 100, 100), u, SY(3.45, d), .5, .5, d - .02)
    f.pipe(1348)
    hang(art2d.stain(2, 'rust'), 1366, SY(3.2, d), 1.0, 2.2, d - .02, name='stain noink')
    f.lamp(1404, SY(3.9, d), 'bulkhead', '#d4f0c0', 60)
    f.coping()
    f.done()
    vh.truck_back(K, 1424, d=4.2, load='chairs', doors='open', color='#b8bcb4', plate='BW 2207', power=70)


def gate(K):
    op = K.state == 'gate_open'
    with own(K, 41):
        yard(K)
    c = concrete('#8f9994', .9, 1.4, .3, wet=.4)
    g, x = G('gate post'), X(1360)
    g.box(x - .24, x + .24, -.06, .40, 0, Z(108), c)
    g.box(x - .28, x + .28, -.10, .44, Z(108), Z(108) + .10, c)
    g.box(x - .245, x + .245, -.065, -.055, .1, .75, wk.hazard())
    g.box(x - .12, x + .12, -.12, -.06, 1.18, 1.52, metal('#5a666c', .4, .2, .5))      # key box
    for i in range(9):
        g.box(x - .075 + (i % 3) * .055, x - .035 + (i % 3) * .055, -.128, -.12, 1.24 + i // 3 * .06, 1.28 + i // 3 * .06, flat('#d8d4c4'))
    wk.tannoy(g, 1360, 120, -.07, 1, 40, 12, k=.9)
    # rail across the entrance, and the ground it has worn
    g.box(X(1352), X(1500), D(217.4), D(216.2), .0, .02, steel())
    g.build()
    hang(note((('HONK ONCE.', CAPS, 52, 36, INK), ('WE HEARD YOU.', CAPS, 44, 88, INK)), '#e8dcc0', 200, 124), 1360, 149.5, .46, .29, -.07)
    # signal lamps: red, or green
    for i, (cc, on) in enumerate((('#ff3a28', not op), ('#48ff90', op))):
        z = Z(133 + i * 6.6)
        with grab() as o:
            q = G('gate lamp')
            q.lathe([(.085, 0), (.085, -.03), (.06, -.07), (0, -.085)], x, -.09, z, emit(cc, 12, 3.4) if on else flat(shade(cc, -.72), .3), 16, 'y')
            q.build()
            if on:
                light('POINT', (x, -.45, z), 14, cc, .05)
        q = G('lamp hood')
        q.lathe([(.11, 0), (.11, -.04), (.095, -.04), (.095, 0)], x, -.06, z, iron(), 16, 'y')
        q.build()
        if on:
            nm = 'gategreen' if op else 'gatered'
            if not op:
                K.flicker(nm, (1344, 1376, 122, 154), o, 'blink', period=1.8, duty=.6)
            K.glow(1360, 134 + i * 6.6, 28, cc, .20, **({'requires': 'boss_sabine'} if op else {'unless': 'boss_sabine', 'link': nm}))
    # the leaf: one sheet of slate steel on wheels
    g, L0 = G('gate leaf'), X(1369.5) + (X(1432) - X(1369.5) if op else 0.)
    w, z0, z1, d = 4.4, .16, Z(114), -.02
    P = wk.plate('#5a6a72', 1.1, 1.0, .14, .35, .8)
    g.box(L0, L0 + w, d, d + .07, z0, z1, P)
    for a in (0., 1.1, 2.2, 3.3):
        g.box(L0 + a, L0 + a + .10, d - .05, d, z0, z1, wk.struct('#4a5860', .4))
    for z in (z0, (z0 + z1) / 2 + .1, z1 - .10):
        g.box(L0, L0 + w, d - .06, d - .001, z, z + .10, wk.struct('#4a5860', .4))
    for a in (.35, 1.9, 3.6):
        g.lathe([(.12, -.03), (.12, .03), (0, .03)], L0 + a, d - .02, .13, steel(), 16, 'y')
    wk.barbs(g, U(L0), U(L0 + w), 114, d, 3, True, 1.1)
    if op:                                                                            # the chain hangs, the lock lies on the ground
        wk.links(g, [(x + .22, -.09, 1.55), (x + .25, -.10, 1.2), (x + .23, -.09, .8), (x + .27, -.12, .5)], .045)
        g.box(x + .42, x + .56, D(217.9), D(217.9) + .10, .0, .10, brass())
        q = [(x - .20, .1, Z(108) + .10)]                                             # and somebody has hung up his cap
        g.lathe([(.13, 0), (.14, .05), (.17, .10), (.15, .13), (0, .14)], x - .02, .05, Z(108) + .10, flat('#8a949a', .9), 18)
        g.box(x - .13, x + .10, -.16, -.05, Z(108) + .10, Z(108) + .12, flat('#2a3036', .4))
    else:
        wk.links(g, [(x + .18, -.09, 1.50), (x + .36, -.12, 1.34), (x + .60, -.09, 1.44)], .048)
        wk.links(g, [(x + .18, -.09, 1.24), (x + .34, -.13, 1.30), (x + .60, -.09, 1.20)], .048)
        g.box(x + .28, x + .46, -.20, -.12, .98, 1.18, brass())
        g.tube([(x + .32, -.16, 1.17), (x + .32, -.16, 1.29), (x + .42, -.16, 1.29), (x + .42, -.16, 1.17)], .016, chrome(), 6)
    g.build()
    if not op:
        hang(note((('GATE 3', SLAB, 78, 50, '#dfe2da'),), '#5a6a72', 300, 100), 1386, 141, .92, .31, d - .008, name='card sharp')
        hang(note((('KEY: CAPT. HOLT', CAPS, 48, 34, INK),), '#e8dcc0', 250, 68), 1386, 180, .90, .245, d - .008, -.02)


# ================================================================================================= story things
def fell(K):
    """a gray sedan, washed, in the one place where the rain keeps off the paint"""
    with own(K, 51):
        vh.company_car(K, 541, 219, face=1, window=True)


def kiki(K):
    """hull paint from Gus, and the brush he threw in"""
    g, d = G('kiki kit'), D(218)
    for u, dd, c in ((1010, 0., '#b8322a'), (1018, .16, '#2f6a8a'), (1025, .02, '#f0e8d0')):
        g.lathe([(.12, 0), (.12, .27), (.125, .28), (.10, .28), (.10, .25), (0, .25)], X(u), d + dd, 0, galv(), 18)
        g.lathe([(.102, 0), (0, .0)], X(u), d + dd, .262, flat(c, .3), 16)
        g.lathe([(.123, .05), (.123, .20)], X(u), d + dd, 0, flat(c, .5), 18)
    g.tube([(X(1034), d - .02, .03), (X(1031), -.09, 1.35)], .016, wood('#c8a068'), 6)
    g.tube([(X(1031) - .15, -.10, 1.42), (X(1031) + .15, -.10, 1.42)], .055, flat('#c84838', .9), 10)
    g.box(X(1016) - .05, X(1016) + .02, d - .14, d - .10, .30, .33, wood('#8a5a38'))
    g.box(X(1016) + .02, X(1016) + .16, d - .15, d - .09, .28, .35, flat('#4a4238', .9))
    g.build()


# ================================================================================================= the ground
ROAD = st.ROAD


def tracks(K):
    """lorries have turned in here for thirty years"""
    m = asphalt('#3f464a', wet=.9, crack=.1)
    for k, (off, w) in enumerate(((0, .20), (1.75, .20))):
        g = G(f'tyre{k} noink flat')
        P = []
        for i in range(25):
            t = i / 24
            a = t * math.pi / 2
            P.append((X(1130) + 9.6 * math.sin(a) - off * math.sin(a), D(322) + (D(222) - D(322)) * (1 - math.cos(a)) + off * math.cos(a) * 1.2))
        kerb = D(st.KERB)
        for a, b in zip(P, P[1:]):
            if a[1] < kerb + .7 and b[1] > kerb - .7:                                 # (the kerb itself stays clean)
                continue
            z = (.004 if a[1] > kerb else ROAD + .004) + .001 * k
            g.poly([(a[0], a[1] - w, z), (b[0] + w * .3, b[1] - w * .5, z), (b[0] - w * .3, b[1] + w * .5, z), (a[0], a[1] + w, z)], m)
        g.build()


def ground(K):
    st.pavement(K, pave=concrete('#7f8988', .7, 0, .25, wet=.62), road=asphalt('#474e52', wet=.46, crack=.40), kerb=stone('#8c9592', grime=.6), back=10.)
    st.dashes(K, 299.5, on=30, off=34, mat=st.line_paint('#c09a48', .6), u1=1160)
    st.words(K, 'STOP', 506, 322, 62, 13, '#a89a78')
    K.puddle(0, 218, K.W, 126, .14)
    for u, y, w, h in ((904, 321, 58, 7), (303, 263, 60, 9), (108, 311, 40, 7), (726, 295, 44, 6), (1098, 283, 46, 7), (1392, 293, 50, 7), (622, 334, 52, 6)):
        st.puddle(K, u, y, w, h, tint='#3f5a60', alpha=.2)
        K.add_life('water', rect=[u - w * .4, y - h * .3, w * .8, h * .6], tint='#a8d0d4', alpha=.2, speed=5)
    st.drain(K, 584)
    st.drain(K, 1180)
    st.manhole(K, 812, 272)
    st.patch(K, 214, 330, 70, 12, '#42494c')
    st.patch(K, 1010, 328, 62, 11, '#3c4246')
    st.crack(K, [(640, 262), (668, 270), (694, 268), (730, 280)])
    st.kerb_color(K, 1350, 1440, bands=11, c='#b8923c')
    st.litter(K, 0, K.W, 26, ('wall', 'gutter'), low=False)


# ================================================================================================= in front of the fight
def front(K):
    c = concrete('#8f9892', .8, 0, wet=.5)
    for nm, u, lab in (('jersey a', 268, 'GREYLINE'), ('jersey b', 1016, 'GREYLINE')):
        d, x = D(378), X(u)
        with grab() as o:
            g = G('fg ' + nm)
            g.prism([(d - .42, 0), (d + .42, 0), (d + .42, .19), (d + .17, .50), (d + .11, 1.30), (d - .11, 1.30), (d - .17, .50), (d - .42, .19)], x - 1.7, x + 1.7, c)
            for a in (-1.25, 1.25):                                                   # hooks to lift it by, a reflector, a gull's opinion
                g.tube([(x + a - .10, d, 1.29), (x + a - .10, d, 1.40), (x + a + .10, d, 1.40), (x + a + .10, d, 1.29)], .022, iron(), 6)
                g.box(x + a - .08, x + a + .08, d - .15, d - .12, .92, 1.06, flat('#e0a030', .3))
            g.build()
            hang(note(((lab, CAPS, 100, 54, '#33454f'),), '#8f9892', 400, 104), u, SY(.90, d - .14), 1.6, .41, d - .150)
        K.front(nm.replace(' ', '_'), [(u, 378)], o, parallax=1.25)
    with grab() as o:                                                                 # two drums, a coil of rope and a gull that owns them
        g, d = G('fg drums'), D(392)
        for u, k, cc in ((668, 0., '#7a4a34'), (690, .3, '#3f6068')):
            g.lathe([(.29, 0), (.31, .02), (.29, .04), (.29, .29), (.31, .31), (.29, .33), (.29, .58), (.31, .60), (.29, .62), (.29, .88), (.26, .89), (0, .88)], X(u), d + k, 0, paint(cc, .4, .5, .7, under=wk.RUSTY), 22)
        for i in range(4):
            g.lathe([(.22 - .01 * i, 0), (.27 - .01 * i, .03), (.22 - .01 * i, .06), (.17, .03), (.22 - .01 * i, 0)], X(668), d, .89 + i * .055, wk.rope_(), 20)
        x0 = X(678)
        g.v[:] = [(x0 + (p[0] - x0) * 1.35, d + (p[1] - d) * 1.35, p[2] * 1.35) for p in g.v]
        g.shift(0, D(380) - d, 0)
        g.build()
    K.front('drums', [(676, 380)], o, parallax=1.25)
    with grab() as o:                                                                 # barbed wire in a coil
        g, d = G('fg coil noink'), D(376)
        W = metal('#5a6468', .5, .4, .4)
        pts = [(X(1290) + i * .034, d + .36 * math.cos(i * .42), .56 + .58 * math.sin(i * .42)) for i in range(112)]
        g.tube(pts, .016, W, 5)
        for p in pts[::4]:
            g.tube([(p[0] - .06, p[1], p[2] - .05), (p[0] + .06, p[1], p[2] + .05)], .008, W, 4)
        g.build()
    K.front('coil', [(1340, 376)], o, parallax=1.22)
    for nm, u in (('cables a', 330), ('cables b', 1180)):                              # cables from pole to pole
        with grab() as o:
            g, d = G('fg cables noink'), D(300)
            for k, (s, y0, y1) in enumerate(((1.0, 6, -8), (1.35, 0, -2), (.75, -8, 4))):
                g.wire((X(u - 190), d, Z(y0, d)), (X(u + 190), d, Z(y1, d)), s, .028, rubber(), 24)
            g.box(X(u + 36) - .2, X(u + 36) + .2, d - .1, d + .1, Z(30, d), Z(20, d), flat('#2a3034'))
            g.build()
        K.front(nm.replace(' ', '_'), [(u, 0)], o, parallax=1.1, fade=False)


def build(K):
    ground(K)
    with own(K, 11):
        tracks(K)
    with own(K, 12):
        crane(K)
    with own(K, 13):
        boxes(K)
    with own(K, 14):
        boom(K)
    with own(K, 15):
        tower(K)
    with own(K, 16):
        promise_wall(K)
    with own(K, 17):
        warehouse(K)
    with own(K, 18):
        dog(K)
        fence(K)
    gate(K)
    if K.state == 'fells_car':
        fell(K)
    if K.state == 'kiki_kit':
        kiki(K)
    with own(K, 19):
        front(K)
    K.add_life('pigeons', x=1246, y=230, count=3, file='../_life/gull2.webp')
    K.add_life('birds', y=[10, 60], rate=.04)
