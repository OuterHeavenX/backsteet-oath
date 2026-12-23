"""Floodgate Bridge: a steel cage in the storm, and in its middle the one place where the cage is open: the lifting leaf of the
dock road stands on end against the sky, red lamps blinking, and nobody but the bridge tender remembers who ordered it up.

Light: grey-teal from the whole ceiling of cloud, no cast shadows, everything wet. Warm are only the sodium lamps, the hatch
from the Underline and the tender's window.

Stories, from left to right: the service hatch with light from below; the fair poster at the bus stop, SUMMER '79, still in its case (after the fair: a new one that promises every lamp lit); the
brass plate; the painter's cradle, where the new green paint stops in the middle of a girder (WET PAINT SINCE MARCH); rods, stool and a
bucket full of rain (BACK WHEN DRY); the tender's cabin (BRIDGE UP, KETTLE ON); the pickup that has waited so long for the leaf that a gull
is breeding on its roof (EGGS. PLEASE WAIT); the height bar with the tally of the roofs it has taken."""
import random

from PIL import Image, ImageDraw

from district import floodgate
from kit import life
from kit import skyport as sp
from kit import street as st
from kit import vehicles as vh
from kit import water as wt
from kit.arch import *
from scn import shade as mats
from scn.all import *

PREVIEW = ['nico', 'grays_brawler', 'jett', 'grays_blocker', 'lou', 'rhea']
LAYERS = floodgate.pick('sky', 'far', 'mid2')           # open river; the viaduct belongs to the room
META = dict(floodgate.META, cast_shadow=dict(dir=[0., .2], alpha=0.))
LEAF = (1070, 1394, -28, 350)                            # down to the kerb: the wet road mirrors the leaf
STATES = dict(
    bridge_up=dict(region=LEAF, unless='boss_sabine'),            # the dock road is shut as long as Greyline holds the dock gate
    bridge_down=dict(region=LEAF, requires='boss_sabine'),        # and open again afterwards; both cover the same rectangle
    eli_gone_a=dict(region=(1034, 1062, 182, 212), requires='boss_rook'),      # Eli is home: nobody needs the posters any more
    eli_gone_b=dict(region=(602, 630, 184, 216), requires='boss_rook'),
    fair_on=dict(region=(152, 208, 150, 226), requires='a4_lights_done'),       # a new poster in the case: every lamp lit
)
CREAM, INK, RED, SLATE = '#efe6d0', '#1c1f24', '#b03a2c', '#56616a'
SLAB, CAPS, HAND = 'AlfaSlabOne-Regular.ttf', 'BebasNeue-Regular.ttf', 'PermanentMarker-Regular.ttf'
OPEN0, CAGE, BRUSH, HINGE, LAND = 930, 800, 588, 1140, 1384                    # the cage ends, the leaf turns, the leaf lands
WZ = -3.5                                               # the river lies this far below the road
NEWP, OLDP = '#3c6a66', '#8a6450'                       # fresh paint, and what thirty winters left of the last one
Dz = lambda y: D(y)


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
def fair(old=False):
    """the boardwalk fair: a wheel of lamps over a dark sea. old = the poster of the last summer, which nobody has taken out of its case"""
    w, h = 300, 440
    im = Image.new('RGBA', (w, h), '#23365c')
    d = ImageDraw.Draw(im)
    for i in range(150):
        d.line((0, 150 + i, w, 150 + i), fill=(35 + i // 2, 54 + i // 5, 92 - i // 6))
    cx, cy, R0 = 150, 205, 92
    for i in range(12):
        a = math.pi * i / 6
        x, y = cx + R0 * math.cos(a), cy + R0 * math.sin(a)
        d.line((cx, cy, x, y), fill='#e8dcc0', width=3)
        d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=('#ffd060', '#ff7a5a', '#8ae0d0')[i % 3])
    d.ellipse((cx - R0, cy - R0, cx + R0, cy + R0), outline='#e8dcc0', width=5)
    d.ellipse((cx - 13, cy - 13, cx + 13, cy + 13), fill='#ffd060')
    d.polygon([(cx - 8, cy), (cx + 8, cy), (cx + 58, 320), (cx + 42, 320)], fill='#e8dcc0')
    d.polygon([(cx - 8, cy), (cx + 8, cy), (cx - 42, 320), (cx - 58, 320)], fill='#e8dcc0')
    d.rectangle((0, 316, w, h), fill='#c8402e')
    for t, f, s, y, c in (('BOARDWALK', SLAB, 60, 36, '#ffe0a0'), ('FAIR', SLAB, 66, 82, '#ffe0a0'), ("SUMMER '79" if old else 'EVERY LAMP LIT', CAPS, 54, 352, '#fff2d8'), ('RIDE THE 6', CAPS, 46, 404, '#ffd060')):
        d.text((w / 2, y), t, font=art2d.fit(d, t, f, w - 26, s), fill=c, anchor='mm')
    return im


@art2d.cached
def tally(n=17):
    """how many roofs the bar has taken"""
    im = Image.new('RGBA', (300, 190), '#26343a')
    d = ImageDraw.Draw(im)
    d.rectangle((4, 4, 295, 185), outline='#8a7a5a', width=7)
    t = 'ROOFS SO FAR'
    d.text((150, 42), t, font=art2d.fit(d, t, CAPS, 262, 60), fill='#f4ecd8', anchor='mm')
    x, r = 30, random.Random(3)
    for i in range(n):
        if i % 5 == 4:
            d.line((x - 58, 158, x - 4, 92), fill='#f0e8d0', width=6)
            x += 12
        else:
            d.line((x + r.uniform(-2, 2), 90, x + r.uniform(-2, 2), 160), fill='#f0e8d0', width=6)
            x += 14
    return im


def lookup():
    """'up', 'down' or None: the picture without the leaf, which both states cover"""
    return {'bridge_up': 'up', 'bridge_down': 'down'}.get(core.K.state)


def bolt_lamp(g, u, y, d, c='#ffb050', w=24, drop=.5):
    """bulkhead lamp in a cage"""
    x, z = X(u), Z(y, d)
    g.lathe([(.10, 0), (.10, .05), (.05, .08)], x, d, z, iron(), 12)
    g.lathe([(.07, 0), (.075, -.10), (0, -.15)], x, d, z, emit(c, 6, 3.), 12)
    light('POINT', (x, d - .25, z - .25), w, c, .08)


# ================================================================================================= river
def river(K):
    wt.surface(K, 0, K.W, 157, 216, 'storm', z=WZ, live=[(0, 925, 160, 182)], c='#2f6068', deep='#12343c', foam=.62)
    # the old viaduct: iron plate girders on stone piers, low over the water; the elevated runs on it
    r, d = random.Random(4), D(157, WZ) - .5
    zd, ir, sn = Z(141, d), paint('#66787a', .6, .4, .5, under='#8a6a58'), stone('#87918c', grime=.8, blocks=(.9, .4))
    g = G('viaduct')
    a, n = X(-60), 30
    L = 64 / core.S
    g.box(a, a + n * L, d, d + .55, zd - .05, zd, ir)
    g.box(a, a + n * L, d - .06, d - .02, zd - .02, zd + .06, ir, skip='kb')
    for i in range(n):
        x = a + i * L
        N = 6
        for k in range(N):                               # girder with a slightly arched lower edge
            t0, t1 = k / N, (k + 1) / N
            h = lambda t: zd - .34 + .13 * math.sin(math.pi * t)
            g.slab([(x + L * t0, h(t0)), (x + L * t1, h(t1)), (x + L * t1, zd - .055), (x + L * t0, zd - .055)], d, d + .1, ir)
        g.box(x - .26, x + .26, d - .12, d + .6, WZ - .3, zd - .30, sn)
        g.box(x - .34, x + .34, d - .18, d + .6, zd - .36, zd - .30, sn)
        if i % 5 == 2:
            g.tube([(x, d, zd), (x, d, zd + .55)], .022, iron(), 5)
            g.ball(x, d - .03, zd + .60, .06, emit(r.choice(['#ff5040', '#58ff90']), 5, 3.), 8)
    g.build()
    wt.foam(K, 0, K.W, 158.5, .10)
    # the tug holds its place against the current and never gets anywhere
    wt.tug(K, 866, 181, label='BIG LOU', k=.68, lit=True, name='tug', how='rock', tilt=1.6, dz=.05)
    wt.foam(K, 812, 838, 184, .14)


# ================================================================================================= steel
def further(K, u0, u1, d=3.0, c='#6f8a8a'):
    """the second girder of the cage: paler, its uprights between those of the first, tied to it overhead"""
    m, m2 = paint(c, .6, .5, .5, under='#7a6a5c'), paint(shade(c, .14), .6, .4, .4, under='#7a6a5c')
    zt, zb, a, b = 6.62, .97, X(u0), X(u1)
    g = G('further girder')
    for z, h in ((zt, .30), (zb, .34)):
        g.box(a, b, d, d + .12, z - h / 2, z + h / 2, m, skip='kb')
        g.box(a, b, d - .1, d + .16, z + h / 2, z + h / 2 + .03, m2)
    u, i = u0 + 40, 0
    bar = wt._bar
    while u < u1 - 10:
        x = X(u)
        g.box(x - .09, x + .09, d - .04, d + .06, zb, zt, m2, skip='kbt')
        if u + 160 < u1:
            p, q = (zb, zt) if i % 2 else (zt, zb)
            bar(g, x, p, X(u + 160), q, .13, d + .02, d + .07, m)
        for z in (zt, zb):
            g.box(x - .28, x + .28, d - .03, d, z - .34, z + .34, m)
        u, i = u + 160, i + 1
    u = u0
    while u <= u1:                                       # ties from girder to girder, crossed, over the water and under it
        x = X(u)
        g.box(x - .07, x + .07, .75, d, zt - .02, zt + .12, m2)
        if u + 80 <= u1:
            x1 = X(u + 80)
            for p, q in ((x, x1), (x1, x)):
                g.poly([(p - .05, .75, zt + .05), (p + .05, .75, zt + .05), (q + .05, d, zt + .05), (q - .05, d, zt + .05)], m)
        u += 80
    g.build()


def cut(objs, u0=None, u1=None):
    """trims finished steel with a clean edge: nothing left of u0, nothing right of u1"""
    import bmesh
    from mathutils import Vector
    for o in objs:
        if o.type != 'MESH':
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        for u, sd in ((u0, -1), (u1, 1)):
            if u is not None:
                q = o.matrix_world.inverted() @ Vector((X(u), 0, 0))
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=q, plane_no=(sd, 0, 0), clear_outer=True)
        bm.to_mesh(o.data)
        bm.free()


def cage(K):
    further(K, 0, CAGE)
    with grab() as o:
        wt.truss(K, 0, CAGE, y0=30, y1=184, d=.6, c=NEWP, dirt=.25)
    cut(o, u1=BRUSH)
    with grab() as o:
        wt.truss(K, 560, CAGE, y0=30, y1=184, d=.6, c=OLDP, dirt=1.)
    cut(o, BRUSH, CAGE + 7)
    # where the brush stopped: runs of new paint on old steel
    g = G('paint edge noink flat')
    r, m = random.Random(8), paint(NEWP, .35, .1, .2)
    for z in (Z(184, .6), Z(30, .6)):
        for i in range(9):
            q = X(BRUSH - 1 + i * 3.6)
            h = .22 * r.uniform(.3, 1.) * (1 - i / 11)
            g.quad(q, q + .12, z - h, z + h, .575, m)
    g.build()
    # rust weeps from the joints
    g = G('weeping rust noink flat')
    for i in range(1, 10):
        for k in range(3):
            q, h = X(i * 80) + r.uniform(-.34, .34), r.uniform(.12, .34)
            z = Z(184, .6) - .02
            g.poly([(q - .02, .572, z + .1), (q + .02, .572, z + .1), (q + .006, .572, z - h), (q - .006, .572, z - h)], flat('#8a4a2c', .9))
    g.build()


def parapet(K, u0, u1, d=.06, z=.76, seed=2, tones=('#8c8c84', '#807f79', '#96958b')):
    """concrete parapet in panels of unequal age, a steel rail on its coping"""
    r = random.Random(seed)
    g, u = G('parapet'), u0
    cop = concrete('#939b96', .6, 0, wet=.5)
    while u < u1 - 1:
        w = min(u1 - u, r.choice([72, 84, 96]))
        if u1 - u - w < 40:
            w = u1 - u
        m = concrete(r.choice(tones), .9, 1.2, .4, wet=.55)
        g.box(X(u) + .012, X(u + w) - .012, d, d + .24, 0, z, m, skip='kb')
        g.box(X(u) + .012, X(u + w) - .012, d - .06, d + .30, z, z + .09, cop, skip='kb')
        g.box(X(u) + .16, X(u + w) - .16, d - .012, d, .20, z - .16, concrete(shade(m.name and '#7b8583', -.10), .9, 0, .4, wet=.5), skip='kb')
        for q in (.24, w / core.S - .40):                # weep holes
            g.box(X(u) + q, X(u) + q + .13, d - .016, d - .013, .05, .12, flat('#1a2024'), skip='kblrt')
        u += w
    g.build()
    wt.railing(K, u0 + 2, u1 - 2, SY(z + .09, d + .04), 'pipe', h=.38, z=z + .09, c='#4f6e6c', step=1.43)


# ================================================================================================= x 0..320: hatch, bus stop, plate
def hatch(K):
    g = G('hatch')
    c, y = concrete('#8b9490', .8, 1.2, wet=.5), paint('#d8a030', .45, .5, .5)
    a, b = X(3), X(45)
    g.box(a, b, .0, .14, 0, .46, c)
    g.box(a, a + .12, .14, 1.0, 0, .46, c)
    g.box(b - .12, b, .14, 1.0, 0, .46, c)
    g.box(a, b, 1.0, 1.12, 0, .46, c)
    g.quadz(a + .12, b - .12, .14, 1.0, .20, emit('#ffb45c', 2.2, 1.7))
    lid = paint('#4b6a6a', .45, .5, .6, under='#8a4a30')
    g.box(a + .06, b - .06, 1.06, 1.14, .46, 2.16, lid)
    for i in range(3):
        g.box(a + .06, b - .06, 1.02, 1.06, .60 + i * .5, .66 + i * .5, lid)
    for sd in (.42, .92):                                 # hoops of the ladder
        g.tube([(a + sd, .62, .1), (a + sd, .62, 1.30), (a + sd, .72, 1.42), (a + sd, .94, 1.42), (a + sd, 1.0, 1.25), (a + sd, 1.0, .3)], .032, y, 8)
    for z in (.3, .58):
        g.tube([(a + .42, .62, z), (a + .92, .62, z)], .022, y, 6)
    g.tube([(b - .22, 1.02, 1.6), (b - .22, .75, .46)], .018, steel(), 6)
    g.build()
    card(note((('UNDERLINE', SLAB, 60, 42, '#f4ecd8'), ('SERVICE LADDER', CAPS, 44, 98, '#ffd070')), '#1f4a52', 300, 130, '#e8dcc0', True), X(25), 1.98, 1.36, .59, .40, name='card sharp')
    card(note((('MIND YOUR HEAD', CAPS, 40, 24, INK), ('AND THE RATS', CAPS, 40, 62, INK)), '#e8b83a', 210, 86, INK), (a + b) / 2, .25, .86, .34, -.012, name='card sharp')
    g = G('hatch sign hooks')
    for u in (12, 38):
        g.tube([(X(u), .41, 2.2), (X(u), .41, 2.62)], .014, iron(), 5)
    g.box(X(6), X(44), .40, .46, 2.60, 2.66, iron())
    g.build()
    light('POINT', ((a + b) / 2, .5, .75), 46, '#ffb060', .15)
    K.glow(24, 184, 40, '#ffb45c', .2)
    K.add_ambient('steam', 24, 186, rate=.5)


def bus_corner(K):
    # lit case for one poster; what it says about the fair is not true yet
    x, d = X(180), -.02
    g = G('poster case')
    fr = paint('#38474c', .4, .35, .4)
    g.box(x - .56, x + .56, d - .10, d + .02, .42, 2.06, fr)
    for sd in (-1, 1):
        g.box(x + sd * .44 - .05, x + sd * .44 + .05, d - .06, d, 0, .42, fr)
    g.box(x - .62, x + .62, d - .16, d + .04, 2.06, 2.13, fr)
    g.build()
    new = K.state == 'fair_on'
    card(fair(not new), x, 1.24, .98, 1.50, d - .108, glow=0., fade=0. if new else .16, tint=None if new else '#d8ccc0', name='card sharp')
    with grab() as o:
        g = G('case tube')
        g.box(x - .46, x + .46, d - .20, d - .15, 2.02, 2.055, emit('#fff0d0', 6, 3.))
        g.build()
        light('AREA', (x, d - .42, 2.0), 17, '#ffe8c0', .9, aim_rot(.55), .08)
    K.flicker('case', (150, 210, 146, 236), o, 'buzz', every=[3., 9.])
    K.glow(180, 176, 34, '#ffe8c0', .12, link='case')
    # brass plate and tide staff on the parapet
    card(note((('FLOODGATE BRIDGE', SLAB, 50, 38, '#3a2a18'), ('BUILT BY THE PEOPLE WHO CROSS IT', CAPS, 38, 92, '#3a2a18')), '#c89a48', 460, 124, '#6a4a20', True), X(268), .40, 2.14, .58, .035, rough=.35, name='card sharp')
    # wreath of ribbons and one glove somebody found
    g = G('glove')
    g.box(X(322) - .05, X(322) + .05, .10, .16, .85, .99, cloth('#c8503c'))
    for i in range(4):
        g.box(X(322) - .05 + i * .027, X(322) - .03 + i * .027, .10, .15, .99, 1.08 + .02 * (i in (1, 2)), cloth('#c8503c'))
    g.build()


@art2d.cached
def fish(i, c, c2):
    """a fish the way a nine-year-old paints one with house paint"""
    r = random.Random(40 + i)
    im = Image.new('RGBA', (260, 130), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    h = r.uniform(34, 50)
    d.polygon([(178, 65), (246, 65 - h), (232, 65), (246, 65 + h * .8)], fill=c2)
    d.ellipse((22, 65 - h, 200, 65 + h), fill=c)
    if i % 4 == 0:
        for x in (84, 116, 148):
            d.line((x, 65 - h * .8, x + r.uniform(-9, 9), 65 + h * .8), fill=c2, width=11)
    elif i % 4 == 1:
        for k in range(9):
            x, y = r.uniform(80, 170), r.uniform(65 - h * .6, 65 + h * .6)
            d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=c2)
    elif i % 4 == 2:                                      # this one wears a hat
        d.rectangle((62, 6, 104, 34), fill=c2)
        d.rectangle((48, 30, 118, 38), fill=c2)
    else:
        d.arc((90, 40, 150, 92), 100, 260, fill=c2, width=9)
    d.ellipse((46, 46, 70, 70), fill='#d8d4c4')
    d.ellipse((52, 53, 63, 64), fill=INK)
    d.arc((26, 58, 62, 92), 10, 110 if i % 3 else 60, fill=INK, width=5)
    return im


def shoal(K):
    """class 4B was allowed to paint one length of the parapet; low in contrast, because people stand in front of it"""
    cols = [('#8a6a58', '#a8936a'), ('#5a7f82', '#a8936a'), ('#94885c', '#5f7a70'), ('#7a6a80', '#9a8f7a'), ('#5f8068', '#96805c'), ('#8a7058', '#5a7a82'), ('#6a7890', '#a08a68')]
    r = random.Random(5)
    for i, (c, c2) in enumerate(cols):
        k = (.86, .62, 1., .56, .80, .94, .48)[i]
        card(fish(i, c, c2), X(352 + i * 27.5), .37 + r.uniform(-.05, .05), .88 * k, .46 * k, .036, rot=r.uniform(-.14, .14), fade=.28, flip=i in (3, 5), name='card sharp')
    card(note((('FISH BY CLASS 4B', CAPS, 50, 31, '#c8c4b4'),), '#4c5a5c', 330, 60), X(556), .38, 1.24, .24, .034, name='card sharp')


@art2d.cached
def cormorant():
    """black, soaked and patient: wings hung out like washing"""
    im = Image.new('RGBA', (300, 258), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    b, e, k = '#23282c', '#39454a', '#15181b'
    for sd in (-1, 1):
        q = lambda pts: [(150 + sd * x, y) for x, y in pts]
        d.polygon(q([(8, 84), (60, 52), (118, 66), (142, 118), (126, 176), (112, 142), (98, 184), (84, 146), (66, 180), (54, 140), (30, 160), (10, 130)]), fill=b, outline=k)
        for x0, y0, x1, y1 in ((60, 62, 66, 168), (88, 66, 96, 170), (112, 76, 124, 160)):
            d.line(q([(x0, y0), (x1, y1)]), fill=e, width=5)
        d.line(q([(10, 218), (12, 252), (28, 254)]), fill='#4a443c', width=8)
    d.ellipse((118, 76, 182, 226), fill=b, outline=k, width=4)
    d.polygon([(132, 212), (168, 212), (160, 246), (140, 246)], fill=k)
    d.line([(150, 92), (156, 60), (148, 34)], fill=b, width=26, joint='curve')
    d.ellipse((128, 12, 168, 46), fill=b)
    d.polygon([(134, 22), (92, 26), (90, 36), (136, 38)], fill='#c8a050')
    d.ellipse((134, 22, 143, 31), fill='#5ad0b0')
    return im


def aim_rot(t):
    return (t, 0, 0)


# ================================================================================================= x 500..900: locks, paint, rods
def locks(K):
    g = G('locks')
    wt.padlocks(g, 692, 758, 1.22, .10, 22)
    g.build()
    if K.state != 'eli_gone_b':
        card(art2d.poster('missing'), X(616), .38, .40, .54, .036, rot=.03, fade=.18, name='card sharp')


def painter(K):
    """the cradle hangs where the green ends"""
    y0, d = SY(6.5, .2), .05
    with grab() as o:
        g = G('cradle')
        z, a, b = Z(112, d), X(BRUSH - 37), X(BRUSH + 33)
        w = wood('#a08a68', .6, .7, .5)
        g.box(a, b, d - .28, d + .28, z, z + .07, w)
        for q in (a + .16, b - .16):
            g.tube([(q, d, z), (q, d, 6.45)], .014, wt.manila('#b8a078'), 5)
            g.tube([(q, d - .26, z + .05), (q, d - .26, z + .95), (q, d + .26, z + .95), (q, d + .26, z + .05)], .018, iron(), 5)
        g.tube([(a + .16, d - .26, z + .9), (b - .16, d - .26, z + .9)], .016, iron(), 5)
        for i, (q, c) in enumerate(((a + .55, NEWP), (a + .92, '#c8b070'), (b - .5, NEWP))):
            g.lathe([(.12, 0), (.12, .24), (.105, .24), (.105, .21), (0, .21)], q, d - .08, z + .07, galv(), 14)
            g.lathe([(.124, .10), (.124, .245)], q, d - .08, z + .07, paint(c, .3, .1, .1), 14)
        g.box(a + 1.2, a + 1.52, d - .1, d + .02, z + .07, z + .115, w)
        g.box(a + 1.5, a + 1.66, d - .12, d + .04, z + .07, z + .12, flat(NEWP, .5))
        g.box(a + 1.32, a + 1.56, d - .3, d - .28, z + .30, z + .86, cloth('#d8c8a0'))              # his jacket, still on the rail
        g.build()
        card(note((('WET PAINT', SLAB, 56, 38, RED), ('SINCE MARCH', CAPS, 60, 94, INK)), CREAM, 270, 130, None, True), (a + b) / 2 - .02, z - .30, 1.36, .62, d - .29, name='card sharp')
        g = G('cradle cords')
        for sd in (-1, 1):
            g.tube([((a + b) / 2 + sd * .55, d - .28, z), ((a + b) / 2 + sd * .55, d - .28, z - .03)], .01, iron(), 4)
        g.build()
    K.sprite('cradle', 'sway', BRUSH - 2, y0, o, amp=1.1, speed=.55)
    # board of the bridge works with its lamp
    x, d = X(664), -.05
    g = G('works board')
    for sd in (-1, 1):
        g.box(x + sd * .42 - .04, x + sd * .42 + .04, d, d + .06, 0, 1.45, wood('#8a7458', along='z'))
    g.build()
    card(note((('BRIDGE WORKS', CAPS, 62, 38, INK), ('1 MAN  1 BRUSH', CAPS, 50, 92, INK), ('greyline', 'Righteous-Regular.ttf', 36, 134, SLATE)), '#d8a030', 280, 160, INK), x, 1.02, 1.14, .66, d - .012, name='card sharp')
    with grab() as o:
        g = G('works lamp')
        g.lathe([(.09, 0), (.10, .16), (.05, .22), (0, .23)], x + .42, d + .03, 1.46, emit('#ffa030', 6, 3.2), 12)
        g.build()
        light('POINT', (x + .42, d - .3, 1.62), 14, '#ffa030', .08)
    K.flicker('workslamp', (650, 702, 146, 212), o, 'blink', period=1.5, duty=.45)
    K.glow(676, 171, 26, '#ffa030', .14, link='workslamp')


def rods(K):
    wt.fishing_rods(K, 846, 214, 2, rail=1.16, d=.10)        # still: the tug moves behind them
    card(note((('BACK', SLAB, 60, 38, INK), ('WHEN DRY', CAPS, 58, 92, INK)), '#d8ccb0', 200, 126), X(800), .42, .82, .50, .034, rot=-.04, name='card sharp')
    # one more bucket, long full, and the rain rings in it
    g = G('rain bucket')
    x, y = X(874), -.16
    g.lathe([(.13, 0), (.18, .32), (.19, .32), (.175, .30), (0, .30)], x, y, 0, paint('#b8483a', .4, .4, .5), 18)
    g.lathe([(0, .306), (.17, .306)], x, y, 0, flat('#a8c8cc', .08, .9), 18)
    for q in (.05, .11):
        wt._torus(g, x, y, .311, q, .006, flat('#eef8f6'), 16, 3, .5, 'z')
    g.build()


# ================================================================================================= x 930..1140: the tender's yard
def yard_floor(K, u0, u1, y0=180):
    g = G('yard boards noink')
    wt.timbering(g, X(u0), X(u1), 0.01, D(y0), -.06, .008, 'x', '#7d776a', .40, tones=3)
    g.build()
    g = G('yard edge')
    g.box(X(u0), X(u1), D(y0), D(y0) + .22, -.3, .16, metal('#5f6a6c', .5, .5, .5))
    g.build()


def cabin(K):
    """a room and a half on a brick foot: the tender, his stove, his levers"""
    a, b, d, e = X(964), X(1058), .95, 2.9
    zf, zs, zt, zr = 1.02, 1.92, 3.02, 3.36
    wall, tr = paint('#a8483a', .55, .55, .6, under='#cdb890'), paint('#e4d8bc', .5, .5, .5)
    g = G('cabin')
    g.box(a, b, d, e, 0, zf, brick('#8a5a4c', '#74483e', whitewash=.2))
    g.box(a - .06, b + .06, d - .07, e, zf, zf + .09, stone('#9aa09a', .85))
    dx0, dx1 = a + .12, a + .92                           # the door is on the left, at the top of three steps
    n, z0 = 7, zf + .09
    for i in range(n):                                    # weatherboards below and above the windows
        p, q = z0 + (zs - z0) * i / n, z0 + (zs - z0) * (i + 1) / n
        g.box(dx1 + .06, b, d - .012 * (i % 2), d + .05, p + .004, q, wall, skip='k')
    g.box(a, b, d, d + .06, zt, zr, wall)
    g.box(a, dx0, d, d + .06, z0, zt, wall)
    g.box(dx1, dx1 + .06, d - .02, d + .06, z0, zt, tr)
    g.box(b - .07, b, d - .02, e, z0, zr, tr)
    g.box(dx1 + .06, b - .07, d - .08, d + .08, zs - .05, zs + .03, tr)
    g.box(a, b, d - .035, d + .02, zt, zt + .07, tr)
    xs = [dx1 + .06 + (b - .07 - dx1 - .06) * i / 4 for i in range(5)]
    for q in xs[1:-1]:
        g.box(q - .028, q + .028, d - .01, d + .05, zs, zt, tr)
    g.box(dx1, b - .07, d - .008, d + .04, zs + .74, zs + .78, tr)
    # room behind the glass
    g.quad(a + .05, b - .05, z0, zr, e - .05, roomwall('#c89a5e', '#ffbe6c', 1.1, zs - .4, zr))
    g.quadz(a, b, d + .1, e, z0 + .02, wood('#7a5638'))
    g.box(xs[0] + .1, xs[-1] - .1, d + .9, d + 1.2, zs - .5, zs + .04, wood('#7a5638'))
    for i in range(4):                                    # levers on the bench
        q = xs[2] + .2 + i * .22
        g.tube([(q, d + .95, zs), (q + .05 * (i - 1), d + .85, zs + .52)], .017, steel(), 5)
        g.ball(q + .05 * (i - 1), d + .85, zs + .55, .04, flat(('#d8382c', '#3a8a5a', '#e8b83a', '#f0e8d8')[i], .3), 8)
    kx = xs[0] + .30                                      # stove and kettle
    g.box(kx - .20, kx + .20, d + .55, d + .95, z0, zs + .12, iron())
    g.lathe([(.12, 0), (.13, .10), (.07, .18), (.02, .20), (.02, .23), (0, .23)], kx, d + .7, zs + .12, paint('#3a7ab0', .3, .2, .2), 14)
    g.tube([(kx + .11, d + .7, zs + .18), (kx + .20, d + .7, zs + .28)], .018, paint('#3a7ab0', .3, .2, .2), 6)
    for i, c in enumerate(('#c8503c', '#e8dcc0', '#3a7a6a', '#d8a83a', '#6a4a7a')):                 # mugs on nails
        g.lathe([(.045, 0), (.045, .09), (0, .09)], xs[1] + .1 + i * .15, e - .12, zt - .66, flat(c), 9)
    g.quad(xs[0], xs[-1], zs + .03, zt, d + .02, glass(refl=.05, dirt=.08))
    # door
    g.box(dx0, dx1, d + .03, d + .08, z0, zt, paint('#2f5f62', .45, .45, .5))
    g.quad(dx0 + .14, dx1 - .14, z0 + 1.02, zt - .16, d + .026, emit('#ffc070', 1.7, 1.5))
    g.box((dx0 + dx1) / 2 - .015, (dx0 + dx1) / 2 + .015, d + .01, d + .03, z0 + 1.0, zt - .14, tr)
    g.ball(dx1 - .1, d - .01, z0 + .86, .035, brass(), 8)
    for i in range(4):
        g.box(dx0 - .04, dx1 + .04, d - .28 * (4 - i), d, 0, zf * (i + 1) / 4.0 - .02 + .06 * (i == 3), wood('#84705a'), skip='kb')
    for q in (dx0 - .02, dx1 + .02):
        g.tube([(q, d - 1.08, .2), (q, d - 1.08, 1.12), (q, d - .06, 2.0)], .022, paint('#d8a030', .45, .4, .4), 6)
    # barrel roof of tarred tin, stove pipe, fog horn
    m, k = corrugated('#59686c', rust=.7), 9
    for i in range(k):
        t0, t1 = i / k, (i + 1) / k
        f = lambda t: (d - .32 + (e - d + .5) * t, zr + .50 * math.sin(math.pi * (.08 + .84 * t)))
        (y0, h0), (y1, h1) = f(t0), f(t1)
        g.poly([(a - .22, y0, h0), (b + .22, y0, h0), (b + .22, y1, h1), (a - .22, y1, h1)], m)
    g.slab([(a - .22, zr + .02), (b + .22, zr + .02), (b + .22, zr + .13), (a - .22, zr + .13)], d - .33, d - .27, tr)
    px, py = b - .5, d + 1.1
    g.tube([(px, py, zr + .3), (px, py, zr + 1.35)], .085, iron(), 10)
    g.lathe([(.17, 0), (.03, .16), (0, .16)], px, py, zr + 1.42, iron(), 12)
    hx = a + .75
    g.box(hx - .12, hx + .12, py - .3, py, zr + .4, zr + .62, iron())
    g.lathe([(.05, 0), (.06, -.3), (.10, -.45), (.22, -.62), (.20, -.62), (.0, -.34)], hx, py - .3, zr + .74, brass(), 18, 'y')
    # what a man needs at the foot of it
    c = paint('#3f5a5a', .5, .5, .5)
    g.box(dx1 + .22, dx1 + .92, d - .05, d + .01, .16, .74, c)                # coal hatch
    g.ball(dx1 + .80, d - .07, .46, .03, brass(), 7)
    wt.sack(g, dx1 + .42, d - .34, 0, .95, 'onions' if 'onions' in wt.PRODUCE else None)
    wt.ringbuoy(g, dx1 + 1.24, d - .06, .62, .25)
    pottery(g, a - .24, d - .2, 0, .15, 'bush')
    g.build()
    light('AREA', ((xs[0] + xs[-1]) / 2, d + 1.0, zr - .08), 62, '#ffc478', 1.6, (0, 0, 0))
    light('POINT', ((xs[0] + xs[-1]) / 2, d - .6, zs + .2), 16, '#ffbe70', .4)
    px = xs[2] - .10
    geo.living('tender', 'townb', px, d + .60, zs - 1.10, 'talk', 4, 3., wait=[3., 8.], clip=(U(px) - 17, U(px) + 17, SY(zt, d), SY(zs, d)), dress=5)
    if K.state != 'eli_gone_a':
        card(art2d.poster('missing'), X(1048), .56, .40, .54, d - .02, rot=-.03, fade=.12, name='card sharp')
    K.add_ambient('smoke', U(b - .5), SY(zr + 1.6, d + 1.1), rate=.5)
    K.glow(1020, 140, 44, '#ffc478', .2, rim=.3)


def kettle_board(K):
    """the news of the day, on a post beside the yard; it belongs to the states"""
    up = lookup() != 'down'
    x, d = X(1093), .30
    g = G('news post')
    g.box(x - .05, x + .05, d, d + .1, 0, 2.35, wood('#84705a', along='z'))
    g.box(x - .74, x + .74, d - .10, d + .04, 2.28, 2.35, wood('#84705a'))
    g.build()
    card(note((('BRIDGE UP' if up else 'BRIDGE DOWN', SLAB, 60, 40, CREAM), ('KETTLE ON' if up else 'KETTLE STILL ON', CAPS, 62, 102, '#ffd070')), '#8a2f28' if up else '#23604e', 300, 146, CREAM), x, 1.88, 1.42, .70, d - .02, name='card sharp')


def bridge(K):
    s = lookup()
    wt.bascule(K, HINGE, s, LAND, y0=182, y1=214, ang=64., c='#5d7f86', weight='HEAVY', name='bascule' if s else None, power=44)
    kettle_board(K)
    if s:                                                 # what moves on this water belongs to the states, or it would be painted over the leaf
        wt.sea_mark(K, 1322, 188 if s == 'up' else 174, no='4', k=.8, name='mark4_' + s)
    tint, gate = wt.KINDS['storm']['tint'], 'boss_sabine'
    K.add_life('water', rect=[1200, 160, 184, 46], speed=16, tint=tint, alpha=.26, unless=gate, mask=True)
    K.add_life('water', rect=[1200, 160, 184, 16], speed=16, tint=tint, alpha=.26, requires=gate)
    if s == 'up':
        wt.wave_break(K, 1246, 168, 50, 42, name='wave_a', wait=(2.5, 7.), d=D(157, WZ) - 1.)      # against a pier of the viaduct
    if s == 'up':
        # a word from those who ordered it, and what the tender thinks of it
        x, d = X(1364), .02
        g = G('order post')
        g.box(x - .04, x + .04, d, d + .08, 0, 2.3, galv())
        g.build()
        card(note((('DOCK ROAD', CAPS, 58, 34, '#eef2f2'), ('CLOSED', CAPS, 72, 90, '#eef2f2'), ('greyline', 'Righteous-Regular.ttf', 40, 138, '#c8d4d8')), SLATE, 230, 164), x - .12, 1.98, 1.02, .72, d - .02, name='card sharp')
        card(note((('WE NOTICED.', HAND, 48, 30, RED),), CREAM, 200, 60), x - .1, 1.46, .86, .27, d - .03, rot=.06, name='card sharp')


# ================================================================================================= x 1384..1760: the dock side
def dockside(K):
    yard_floor(K, LAND, K.W + 60)
    with grab() as o:
        wt.truss(K, LAND + 56, K.W + 80, y0=2, y1=152, d=4.3, c='#7a6a5c', dirt=1.)
    cut(o, 1432)
    parapet(K, LAND, K.W + 60, D(180) - .3, .62, 5)
    # the pickup was first in the queue
    vh.pickup(K, 1476, 206, '#8a6a3a', -1, load='crates', dirt=.8, two=True)
    x, y, z = X(1474), D(206) + .85, 1.86
    g = G('nest noink')
    r = random.Random(12)
    for i in range(70):
        t, q = r.uniform(0, 6.28), r.uniform(.16, .40)
        c, s_ = math.cos(t), math.sin(t)
        g.tube([(x + c * q - s_ * .16, y + (s_ * q + c * .16) * .8, z + r.uniform(0, .13)), (x + c * q + s_ * .16, y + (s_ * q - c * .16) * .8, z + r.uniform(0, .15))], .012, flat(r.choice(['#a88a58', '#8a6e44', '#c0a470'])), 3)
    g.build()
    life.bird(K, 'gull', 1474, SY(z + .05, y - .1), pose='stand', d=y - .1)
    life.alive(K, 'gull_dad', 'gull', 1511, SY(1.30, y), -1, d=y - .1)
    card(note((('EGGS.', SLAB, 58, 34, INK), ('PLEASE WAIT', CAPS, 54, 88, RED)), CREAM, 230, 120, INK), X(1492), 1.02, .94, .49, D(206) - .06, rot=-.03, name='card sharp')
    # gantry with the ways and the bar
    g = G('gantry')
    m, d = metal('#7c888a', .5, .35, .5), .9
    for u in (1566, 1706):
        x = X(u)
        g.box(x - .13, x + .13, d - .1, d + .1, 0, 3.72, m)
        g.box(x - .26, x + .26, d - .22, d + .22, 0, .16, concrete('#8a918c', forms=0))
        for k in range(5):
            g.box(x - .135, x + .135, d - .112, d - .10, .30 + .22 * k, .41 + .22 * k, flat('#e0a830' if k % 2 else '#20262a'))
    for z in (3.62, 2.72):
        g.box(X(1560), X(1712), d - .06, d + .06, z - .07, z + .07, m)
    g.build()
    a, b = X(1572), X(1700)
    card(note((('DOCKS', CAPS, 92, 50, '#f4f0e0'),), '#1f5a4a', 250, 96, '#f4f0e0'), a + 1.02, 3.17, 1.98, .74, d - .08, name='card sharp')
    card(note((('PUMP ST', CAPS, 92, 50, '#f4f0e0'),), '#1f5a4a', 290, 96, '#f4f0e0'), b - 1.15, 3.17, 2.22, .74, d - .08, name='card sharp')
    g = G('sign lamps')
    for i, u in enumerate((1590, 1622, 1652, 1684)):
        x, z = X(u), 3.78
        g.tube([(x, d, z - .1), (x, d - .34, z + .12)], .016, iron(), 5)
        g.lathe([(.03, .06), (.12, -.04), (0, -.03)], x, d - .36, z + .10, iron(), 12)
        if i != 2:                                        # one bulb is dead
            g.ball(x, d - .36, z + .04, .045, emit('#ffd8a0', 5, 3.), 8)
            light('SPOT', (x, d - .42, z + .02), 22, '#ffd8a0', .06, (math.radians(24), 0, 0), spot=1.9)
    g.build()
    with grab() as o:                                     # the bar hangs on chains and has met many roofs
        g = G('height bar')
        a_, b_, z = X(1580), X(1692), 2.13
        n = 12
        for i in range(n):
            p, q = i / n, (i + 1) / n
            f = lambda t: z - .10 * math.exp(-((t - .30) / .10) ** 2)
            g.slab([(a_ + (b_ - a_) * p, f(p) - .10), (a_ + (b_ - a_) * q, f(q) - .10), (a_ + (b_ - a_) * q, f(q) + .10), (a_ + (b_ - a_) * p, f(p) + .10)], d - .16, d - .08, paint('#e0a830' if i % 2 else '#262a2e', .5, .8, .5))
        for q in (a_ + .3, b_ - .3):
            for i in range(5):
                wt._torus(g, q, d - .12, z + .14 + .095 * i, .045, .013, steel(), 9, 4, 1., 'y' if i % 2 else 'x')
        g.build()
        card(note((('11 FT 6', CAPS, 84, 46, INK),), CREAM, 220, 88, INK), (a_ + b_) / 2 + .1, z - .02, 1.06, .42, d - .18, name='card sharp')
    K.sprite('bar', 'sway', 1636, SY(2.66, d - .12), o, amp=1.0, speed=.7)
    card(tally(), X(1740), 1.42, 1.02, .66, .52, name='card sharp')
    g = G('tally post')
    x = X(1740)
    g.box(x - .05, x + .05, .56, .64, 0, 1.8, wood('#84705a', along='z'))
    # the last roof, peeled off like the lid of a tin
    m = paint('#8f9a94', .5, .6, .7, under='#8a5a3c')
    p0, y0 = X(1602), .35
    pr = lambda t: (p0 + 1.9 * t, .10 + .10 * t + .75 * max(0, t - .72) ** 1.5 * 6)
    for i in range(12):
        (xa, za), (xb, zb) = pr(i / 12), pr((i + 1) / 12)
        g.poly([(xa, y0 - .05, za), (xb, y0 - .05, zb), (xb, y0 + .75, zb + .72), (xa, y0 + .75, za + .72)], m)
        g.slab([(xa, za - .05), (xb, zb - .05), (xb, zb + .02), (xa, za + .02)], y0 - .09, y0 - .05, paint('#6f7a76', .5, .5, .5))
    g.build()
    card(note((('YOURS?', HAND, 70, 42, RED),), CREAM, 210, 84), X(1622), .30, .86, .35, .17, rot=.05, name='card sharp')
    g = G('dock things')
    wt.pot_stack(g, 1420, 199, 3)
    g.build()


# ================================================================================================= ground, weather, front
def ground(K):
    st.pavement(K, pave=concrete('#85847f', .7, 0, .25, wet=.55), road=asphalt('#46474d', wet=.58, crack=.35), kerb=stone('#8c9592', grime=.6), back=.03)
    st.dashes(K, 299.5, on=30, off=34, mat=st.line_paint('#c09a48', .6))
    for u in (440, 880, 1320):
        wt.expansion_joint(K, u, 214.5, 344)
    for i, u in enumerate((230, 690, 985, 1560)):
        wt.scupper(K, u, name=f'scup{i}' if i % 2 == 0 else None)
    for u, y, w, h in ((132, 298, 40, 6), (240, 274, 60, 7), (640, 302, 52, 8), (790, 262, 60, 7), (1040, 300, 62, 8), (1230, 268, 70, 7), (1356, 321, 46, 6), (1500, 321, 44, 5), (1610, 283, 62, 8)):
        st.puddle(K, u, y, w, h, tint='#5f8488', alpha=.2)
    st.patch(K, 1500, 322, 54, 10, '#45474c')
    st.words(K, 'SLOW', 1212, 322, 74, 12, '#a89a78')
    K.puddle(0, 218, K.W, 126, .14)
    st.litter(K, 0, K.W, 16, ('gutter',), low=False)


def spray(K):
    """the sea finds the gap between the girders; another one breaks on the viaduct beside the leaf (bridge)"""
    wt.wave_break(K, 236, 190, 70, 44, name='wave_b', wait=(5., 11.), d=D(196))


def birds(K):
    d, z = .08, 1.24                                      # the rail of the parapet
    life.alive(K, 'gull_a', 'gull', 474, SY(z, d), 1, d=d)
    life.bird(K, 'gull', 494, SY(z, d), 'stand', -1, d=d)
    card(cormorant(), X(330), z + .38, .98, .84, d - .03, name='card noink')       # a cormorant hangs itself out to dry, in this weather
    K.add_life('pigeons', x=1005, y=231, count=3, file='../_life/gull2.webp')
    K.add_life('birds', y=[20, 90], rate=.05, tint='#c8dcdc')
    K.add_life('train', y=141, file='../_life/train2_el.webp', density=5, interval=[24, 44], parallax=.6)


def front(K):
    d = D(386)

    def piece(name, at, fn, **k):
        with grab() as o:
            g = G('fg ' + name)
            fn(g)
            g.build()
        K.front(name, at, o, **k)

    def jersey(g):
        x = X(300)
        c = concrete('#9aa29c', .8, 0, wet=.5)
        g.prism([(d - .35, 0), (d + .35, 0), (d + .35, .16), (d + .14, .42), (d + .09, 1.05), (d - .09, 1.05), (d - .14, .42), (d - .35, .16)], x - 1.75, x + 1.75, c)
        for i in range(4):
            g.box(x - 1.45 + i * .85, x - 1.05 + i * .85, d - .125, d - .115, .66, .86, flat('#e0a830'))
            if i < 3:
                g.lathe([(.06, 0), (0, -.02)], x - .84 + i * .85, d - .13, .76, emit('#ff9040', 1.5, 1.6), 10, 'y')

    def hoist(g):
        """slack cables of the near girder and the hook of a chain hoist, cut by the upper edge"""
        x, z = X(620), Z(-30, d)
        for k, (w, sag, r) in enumerate(((4.6, 1.15, .045), (4.1, .85, .035), (4.9, 1.5, .03))):
            g.wire((x - w, d + .1 * k, z + .35), (x + w * .8, d + .1 * k, z + .35), sag, r)
        m = paint('#c09030', .5, .7, .6)
        g.tube([(x + .3, d - .1, z + .4), (x + .3, d - .1, z - .75)], .03, iron(), 6)
        g.slab([(x + .02, z - 1.15), (x + .58, z - 1.15), (x + .50, z - .70), (x + .10, z - .70)], d - .22, d, m)
        g.ring(x + .3, d - .1, z - 1.42, .13, .21, d - .15, d - .06, iron(), 18, -2.6, 1.5)
        g.tube([(x + .3, d - .1, z - 1.12), (x + .3, d - .1, z - 1.24)], .05, iron(), 7)

    piece('jersey', [(300, 386), (1560, 386)], jersey, parallax=1.25)
    piece('hoist', [(620, -6), (1330, -6)], hoist, parallax=1.12)

    def bags(g):
        """more sandbags than the river has asked for so far, and the shovel"""
        wt.sandbags(g, 880, 982, 386, 4)
        x = X(956)
        g.tube([(x, d + .3, .5), (x + .34, d + .34, 1.72)], .035, wood('#a08a60', along='z'), 7)
        g.tube([(x + .22, d + .34, 1.76), (x + .46, d + .34, 1.68)], .035, iron(), 7)

    piece('bags', [(930, 386)], bags, parallax=1.2)


def build(K):
    river(K)
    ground(K)
    cage(K)
    parapet(K, 50, OPEN0)
    hatch(K)
    bus_corner(K)
    shoal(K)
    locks(K)
    painter(K)
    rods(K)
    yard_floor(K, OPEN0, HINGE - 20)
    wt.railing(K, OPEN0 + 6, HINGE - 26, 181, 'pipe', c='#4f6e6c', step=1.43)
    cabin(K)
    dockside(K)
    spray(K)
    birds(K)
    bridge(K)
    front(K)
    for u in (410, 910, 1410):
        K.glow(u, 137, 38, '#ffb050', .22)
        K.glow(u, 178, 46, '#ffb050', .10, rim=.35)
    K.add_ambient('drip', 528, 120, rate=.5)
    K.add_ambient('drip', 1640, 128, rate=.4)
