"""Big Mo's Alley: a ring made of headlights.

The picture: two plum brick walls and between them a wire fence. Behind it the chop crew has parked three cars nose to the ring with their lamps on, and
the whole neighbourhood stands on hoods, roofs and beer crates, black against that light. Over the ring hangs a steel tube with eight more headlights, no two
from the same car, and in the middle a complete front with its bumper: MO 1.
The light: warm white from behind the wire and from above, everything else is plum and dark. The walls stay calm where heads are.

Small stories
* MO'S BANK is a kitchen window: cigar box, piles of coins, a clerk who counts twice. NO CREDIT. NOT EVEN YOU, MA.
* The jury sits on a plank: three alley cats. 9, 9, and 2 from the one who has seen everything.
* NO BLADES. NO BATS. NO CRYING. Below it Mo's odds: the dog stands at evens.
* On the landing hangs a bed sheet, GO MA! She is on the board, second round.
* RADIO REPAIR - ASK FLICKER: a wet cardboard sign beside the bins. The radio he repairs is not his."""
import math
import random

from district import neon_mile as nm
from kit import art2d, neon as ne, skyport as sp, street as st
from kit.arch import *
from scn import geo
from scn.all import *
from scn.shade import Sh

PREVIEW = ['bigmo', 'nico', 'saints_flanker', 'saints_brawler']
STATES = {}
LAYERS = []                                                    # one picture, closed to the top
BEB, MARK = 'BebasNeue-Regular.ttf', 'PermanentMarker-Regular.ttf'
WARM = '#ffdca0'
CARS = ((236, 3.0, 'sedan', '#7a2f3c'), (320, 3.5, 'truck', '#35506a'), (404, 3.0, 'coupe', '#6a5a2c'))      # x, depth, kind, colour
LOOK = dict(exposure=1.10)
LOOK = dict(nm.LOOK, **LOOK)


def light(K):
    nm.light(K, .92, ('#ff7ac0', '#7ab4ff'))


# ================================================================================================= behind the wire
def lamp_disc(g, x, d, z, r=.13, c='#fff0c8', square=False):
    """headlight that looks at us: chrome rim, bright glass"""
    if square:
        g.box(x - r * 1.35, x + r * 1.35, d - .03, d + .05, z - r * .9, z + r * .9, chrome())
        g.box(x - r * 1.15, x + r * 1.15, d - .045, d - .03, z - r * .7, z + r * .7, emit(c, 24, 3.9))
    else:
        g.lathe([(r * 1.25, .04), (r * 1.25, -.04), (r, -.05)], x, d, z, chrome(), 20, 'y')
        g.lathe([(r, -.045), (0, -.075)], x, d, z, emit(c, 24, 3.9), 20, 'y')


def carfront(K, i, u, d, kind, c):
    """a car seen from its nose, lamps on. Returns heights of hood and roof"""
    truck = kind == 'truck'
    w, zh, zr, zl = (1.06, 1.36, 2.42, .98) if truck else (.88, .94, 1.44, .70)
    x, P, D_ = X(u), paint(c, .3, .35, .5), flat('#14101c', .4)
    g = G('car ' + kind)
    g.box(x - w, x + w, d, d + 1.3, .34, zh, P)                                     # nose
    g.box(x - w + .05, x + w - .05, d + .05, d + 1.2, .02, .34, D_)
    for s in (-1, 1):
        g.lathe([(.32, 0), (.32, .24), (0, .24)], x + s * (w - .16), d + .3, .32, rubber(), 16, 'y')
    g.prism([(d + 1.25, zh), (d + 2.9, zh), (d + 2.7, zr), (d + 1.65, zr)], x - w + .10, x + w - .10, P)
    g.quad(x - w + .22, x + w - .22, zh + .06, zr - .10, d + 1.24, flat('#2a2238', .1))      # windscreen
    g.box(x - w - .04, x + w + .04, d - .12, d + .02, .36, .52, chrome())
    gw = w * (.42 if kind != 'coupe' else .50)
    g.box(x - gw, x + gw, d - .015, d + .01, .58, zh - .10, D_)
    for k in range(4 if truck else 3):
        z = .64 + k * (zh - .24 - .58) / (4 if truck else 3)
        g.box(x - gw, x + gw, d - .035, d - .015, z, z + .035, chrome())
    if kind == 'coupe':                                                             # one front wing came from another car
        g.box(x + w - .32, x + w + .01, d - .02, d + .9, .53, zh + .012, paint('#8a8494', .7, .5, .6))
    g.build()
    lx = w - .24
    for s in (-1, 1):
        with grab() as o:
            q = G('headlamp')
            lamp_disc(q, x + s * lx, d - .03, zl, .16 if truck else .14, '#ffe6b0' if kind != 'coupe' else '#fff4dc', kind == 'coupe')
            q.build()
            sp.halo(x + s * lx, zl, .92, WARM, .40, d - .16, p=2.0)
            sp.halo(x + s * lx, zl, .34, '#fff4dc', .50, d - .18, p=1.8)
            aim(geo.light('SPOT', (x + s * lx, d - .22, zl), 520, WARM, .10, None, spot=78), (x + s * lx * 1.4, -4.5, -.2))
        if kind == 'coupe' and s > 0:                                               # and its lamp has a loose wire
            K.flicker('loose', (U(x + s * lx) - 26, U(x + s * lx) + 26, 146, 214), o, 'buzz', every=[6, 15])
        K.glow(U(x + s * lx), SY(zl, d), 26, WARM, .13)
    return x, d, zh, zr


def spectator(K, name, cid, x, y, z, dress, flip=False, move=False, k=1., anim='victory', i=0, wait=None):
    t = ('#4a3462', '#3e346a', '#583450')[dress % 3]
    if move:
        living(name, cid, x, y, z, anim, 4, 6, wait=wait or [1, 4], tint=t, glow=.07, k=k, flip=flip, dress=dress)
    else:
        person(cid, x, y, z, anim, i, flip, .06, t, k, dress)


def audience(K):
    spots = []
    for i, (u, d, kind, c) in enumerate(CARS):
        spots.append(carfront(K, i, u, d, kind, c))
    # on the roofs
    (a, da, ha, ra), (b, db, hb, rb), (c, dc, hc, rc) = spots
    spectator(K, 'roof_a', 'townc', a - .42, da + 2.1, ra, 2, move=True, wait=[2, 5])
    spectator(K, '', 'towna', a + .40, da + 2.2, ra, 4, True, i=1, anim='idle')
    spectator(K, 'roof_b', 'townb', b - .48, db + 2.1, rb - .55, 5, move=True, wait=[1, 4])
    spectator(K, '', 'townd', b + .34, db + 2.2, rb - .55, 3, True, anim='talk', i=2)
    spectator(K, 'roof_c', 'townd', c + .10, dc + 2.1, rc, 1, True, True, wait=[3, 7])
    # between the cars, further back, on crates: only heads
    r = random.Random(12)
    for i, u in enumerate((198, 266, 279, 291, 351, 363, 376, 441)):
        spectator(K, '', 'town' + 'abcd'[(i * 3) % 4], X(u), 4.6 + .3 * (i % 2), .95 + .22 * (i % 3), i % 5 + 1, u > 320, anim=('idle', 'talk', 'victory')[i % 3], i=i % 3)
    # at the wire, out of the beams of the lamps
    for i, (u, cid, z, an, mv) in enumerate(((202, 'townb', 0, 'idle', 0), (213, 'townd', 0, 'talk', 0), (271, 'towna', 0, 'victory', 1), (284, 'townc', .05, 'idle', 0),
                                             (357, 'townb', .05, 'talk', 0), (370, 'townd', 0, 'victory', 1), (430, 'towna', .02, 'idle', 0), (441, 'townc', 0, 'talk', 0))):
        spectator(K, f'wire{i}', cid, X(u), .75 + .1 * (i % 2), z, (i * 2) % 5 + 1, u > 320, bool(mv), 1.02, an, i % 4, [2, 6])
    # a father with his daughter on his shoulders
    person('towna', X(256), 1.5, 0, 'idle', 0, False, .18, '#5a4a80', 1.05, 5)
    person('towna', X(256), 1.52, 1.50, 'victory', 1, False, .22, '#8a5a78', .62, 2)
    for u in (278, 362):                                                               # enough light on the noses to see what they are
        geo.light('AREA', (X(u), .5, 2.6), 60, '#c89aff', 2.2, (math.radians(62), 0, 0), .6)


def background(K):
    """backs of houses, the elevated, warm smoke: no sky anywhere"""
    s = Sh('alley smoke')
    z = s.xyz(s.pos())[2]
    col = s.mix(s.smooth(z, -4., -.5), lin('#e08a58'), s.mix(s.smooth(z, -.5, 2.8), lin('#8a3a8a'), lin('#2c1c60')))
    nd = s.n('ShaderNodeEmission', {'Color': col, 'Strength': s.mixf(s.smooth(z, -3., 3.), .40, .11)})
    s.t.links.new(nd.outputs[0], s.out.inputs[0])
    s.m.cycles.emission_sampling = 'NONE'
    h = G('smoke noink')
    h.quad(X(170), X(470), -2, 18, 16., s.m)
    h.build()
    s = Sh('lamp smoke')                                                                # what the headlights shine into: the crowd stands black against it
    z = s.xyz(s.pos())[2]
    e = s.n('ShaderNodeEmission', {'Color': s.mix(s.smooth(z, .8, 4.6), lin('#f0a060'), lin('#a84a88')), 'Strength': s.mixf(s.smooth(z, .5, 5.), .95, .45)})
    t = s.n('ShaderNodeBsdfTransparent', {})
    m = s.n('ShaderNodeMixShader', {'Fac': s.smooth(z, 3.5, 1.7)})
    s.t.links.new(t.outputs[0], m.inputs[1])
    s.t.links.new(e.outputs[0], m.inputs[2])
    s.t.links.new(m.outputs[0], s.out.inputs[0])
    s.m.cycles.emission_sampling = 'NONE'
    h = G('lamp smoke noink flat')
    h.quad(X(170), X(470), -2, 8, 7.4, s.m)
    h.build()
    g, r = G('backs'), random.Random(5)
    for u0, u1, top, d, c in ((176, 268, 12, 12.2, ('#5c3c58', '#4a2f48')), (268, 306, 44, 13., ('#46406a', '#38345a')), (344, 396, 30, 13., ('#54466a', '#403652')), (396, 466, 4, 12., ('#643c50', '#502f44'))):
        zt = Z(top, d)
        g.box(X(u0), X(u1), d, d + .8, -1, zt, brick(*c, w=.26, h=.10, grime=1.))
        g.box(X(u0) - .1, X(u1) + .1, d - .16, d + .8, zt, zt + .22, stone('#7a6c94'))
        n = max(2, int((u1 - u0) / 20))
        for j in range(4):
            for i in range(n):
                x, zz = X(u0 + (u1 - u0) * (i + .5) / n), zt - 1.1 - j * 1.75
                on = r.random() < .55
                g.box(x - .30, x + .30, d - .04, d + .02, zz - .95, zz, emit(r.choice(('#ffb45c', '#ffc880', '#ff9ac8', '#9ad8ff')), 1.4, 1.05) if on else flat('#1c1a30', .3))
                g.box(x - .36, x + .36, d - .10, d, zz - 1.03, zz - .95, stone('#8a7ea0'))
                g.box(x - .30, x + .30, d - .06, d - .035, zz - .50, zz - .46, flat('#4a3a5a'))
                if on and r.random() < .5:
                    g.quad(x - .30, x - .30 + .6 * r.uniform(.3, 1), zz - .95 * r.uniform(.3, .8), zz, d - .05, cloth(r.choice(('#a8483c', '#4a6a8a', '#8a7a4a'))))
    g.build()
    geo.light('AREA', (X(320), 8.5, 3.), 150, '#ff7aa0', 7., (math.radians(75), 0, 0), 2.)
    ne.signback(K, 'STARLIGHT', 320, 64, .98, ne.YELLOW, d=8.5, width=8.2, walk=False, ladder=0, power=0, glow=.10, haze=.04, dead=(5,), name='farsign')


# ================================================================================================= the lamps over the ring
def lampbar(K):
    """eight headlights from eight cars and one whole front, bolted to a tube"""
    d, g, I = -3.0, G('lampbar'), iron()
    z, a, b = Z(4, d), X(142), X(498)
    g.tube([(a, d, z), (b, d, z)], .05, steel(), 8)
    g.tube([(a, d, z + .34), (b, d, z + .34)], .035, steel(), 6)
    k = a
    while k < b - .3:
        g.tube([(k, d, z), (k + .28, d, z + .34), (k + .56, d, z)], .015, steel(), 4)
        k += .56
    for u in (150, 262, 378, 490):
        g.tube([(X(u), d, z + .34), (X(u), d, z + 5.)], .016, I, 5)
    r = random.Random(4)
    kinds = ((166, .20, 0, '#ffe2b0'), (198, .15, 1, '#fff2d8'), (233, .24, 0, '#ffd89a'), (266, .14, 1, '#ffe8c0'), (374, .22, 0, '#ffe2b0'), (408, .13, 0, '#fff2d8'), (440, .17, 1, '#ffd89a'), (474, .21, 0, '#ffe8c0'))
    prev = (a, z)
    for i, (u, q, sq, c) in enumerate(kinds):
        x, zz = X(u), z - .16 - q
        g.box(x - .03, x + .03, d - .05, d + .03, zz + q * .8, z + .02, I)
        if sq:
            g.box(x - q * 1.45, x + q * 1.45, d - .04, d + .26, zz - q, zz + q, paint(('#7a2f3c', '#35506a', '#6a5a2c')[i % 3], .4, .5, .6))
        else:
            g.lathe([(q * 1.3, -.02), (q * 1.15, .16), (q * .5, .30), (0, .32)], x, d, zz, paint(('#8a8494', '#c8b070', '#4a6a5a')[i % 3], .3, .4, .4), 18, 'y')
        with grab() as o:
            h = G('lamp')
            lamp_disc(h, x, d - .05, zz, q, c, bool(sq))
            h.build()
            sp.halo(x, zz, q * 4.6, WARM, .40, d - .22, p=2.)
            if i % 2 == 0:
                aim(geo.light('SPOT', (x, d - .25, zz - .1), 640, '#ffcf98', .2, None, spot=66), (X(320 + (u - 320) * .75), D(292, st.ROAD), 0))
                card(ne._beam(128, 512, True), x, zz - 2.7, 3.2, 5.2, y=d + .1, glow=.15, tint=c, name='beam noink flat')
        if i == 1:                                                                      # one of the small ones: its light reaches nothing else
            K.flicker('barlamp', (U(x) - 24, U(x) + 24, -8, 44), o, 'buzz', every=[9, 24])
        g.wire((prev[0], d + .06, prev[1]), (x, d + .1, zz + q), .22 + .1 * r.random(), .012)
        prev = (x, zz + q)
        if i % 2 == 0:
            K.glow(u, 18, 40, WARM, .16)
    # the front of something big and old
    x, zz, P = X(320), z - .62, paint('#a8402e', .3, .4, .4)
    g.box(x - .92, x + .92, d - .05, d + .25, zz - .28, zz + .34, P)
    g.box(x - .50, x + .50, d - .07, d - .05, zz - .16, zz + .24, flat('#14101c', .4))
    for k in range(9):
        g.box(x - .47 + k * .115, x - .44 + k * .115, d - .10, d - .06, zz - .16, zz + .24, chrome())
    g.box(x - 1.0, x + 1.0, d - .20, d - .02, zz - .44, zz - .28, chrome())
    for s in (-1, 1):
        g.tube([(x + s * .7, d, zz + .3), (x + s * .7, d, z + .02)], .02, I, 6)
    g.build()
    card(art2d.label('MO 1', '#e8dcc0', '#28203a', BEB, 260, 120), x, zz - .44, .64, .30, y=d - .215, glow=.35, name='card sharp')
    with grab() as o:
        h = G('lamp')
        for s in (-1, 1):
            lamp_disc(h, x + s * .70, d - .08, zz + .04, .19, '#fff0c8')
        h.build()
        for s in (-1, 1):
            sp.halo(x + s * .70, zz + .04, .95, WARM, .45, d - .25, p=2.)
        aim(geo.light('SPOT', (x, d - .3, zz - .5), 820, '#ffcf98', .3, None, spot=70), (x, D(286, st.ROAD), 0))
    with grab() as o:                                                                  # it still wants to turn left
        h = G('indicator')
        h.box(x - 1.10, x - .94, d - .10, d, zz - .06, zz + .10, emit('#ffa020', 16, 3.2))
        h.build()
        sp.halo(x - 1.02, zz + .02, .42, '#ffa030', .55, d - .2)
    K.flicker('indicator', (U(x - 1.02) - 14, U(x - 1.02) + 14, SY(zz, d) - 14, SY(zz, d) + 14), o, 'blink', period=1.1, duty=.5)
    K.glow(320, 26, 60, WARM, .18)


# ================================================================================================= the left wall
def left(K):
    f = Face(-60, 188, -60, brick('#6a3e52', '#54303f', grime=1.), trim=stone('#8a7a98'), frame='#a898b8', name='left wall')
    f.plinth(.5)
    f.win(152, 10, 20, 34, 'sash', 'curtain', True, '#ff9ac8', '#a8486a', power=40)
    f.win(140, 72, 17, 28, 'sash', 'plant', False)
    # MO'S BANK
    hx0, hx1, hz0, hz1 = f.hole(116, 150, 152, 186)
    g, x = f.g, X(133)
    g.box(hx0 - .3, hx1 + .3, 1.5, 1.55, .6, 3.2, roomwall('#c88a5a', '#ffb45c', 1.5, .8, 2.7))
    for e in (hx0 - .32, hx1 + .30):
        g.box(e, e + .03, .30, 1.5, .6, 3.2, roomwall('#a86a4a', '#ffb45c', .9, .8, 2.7))
    for z in (hz1 - .42, hz1 - .12):                                                   # shelf of tins behind the clerk
        g.box(hx0 - .2, hx1 + .2, 1.28, 1.5, z - .03, z, wood('#6a4a34'))
        for i in range(8):
            g.lathe([(.055, 0), (.055, .15 + .04 * (i % 3))], hx0 + .02 + i * .165, 1.38, z, flat(('#c84a3a', '#e8d8b0', '#4a7a6a', '#d89a3a')[(i * 3) % 4], .5), 10)
    for p, q, r_, s in ((hx0 - .07, hx0, hz0 - .04, hz1 + .07), (hx1, hx1 + .07, hz0 - .04, hz1 + .07), (hx0, hx1, hz1, hz1 + .07)):
        g.box(p, q, -.05, .12, r_, s, paint('#3a6a66', .5, .5, .6))
    g.box(hx0 - .14, hx1 + .14, -.30, .28, hz0 - .05, hz0, wood('#a87a4c'))              # the counter
    for e in (hx0 + .05, hx1 - .05):
        g.tube([(e, -.25, hz0 - .05), (e, -.02, hz0 - .32)], .018, iron(), 6)
    g.box(hx0 + .10, hx0 + .42, -.22, -.02, hz0, hz0 + .10, wood('#8a4a30'))             # cigar box, its lid open
    g.box(hx0 + .10, hx0 + .42, -.02, .01, hz0 + .08, hz0 + .28, paint('#d8a83a', .5, .3, .3))
    for i, n in enumerate((5, 8, 3, 6)):
        g.lathe([(.032, 0), (.032, .022 * n), (0, .022 * n)], hx1 - .42 + i * .085, -.16 + .04 * (i % 2), hz0, brass(), 10)
    geo.light('POINT', (x, .85, hz1 - .12), 62, '#ffc070', .12)
    geo.light('POINT', (x, -.35, hz1 + .05), 16, '#ffc070', .1)
    living('clerk', 'townc', x + .06, .55, hz0 - 1.02, 'talk', 4, 4, clip=(U(hx0), U(hx1), SY(hz1), SY(hz0)), wait=[2, 6], dress=3, glow=.5)
    f.pipe(182, -50)
    f.pipe(4, -50)
    f.conduit([(110, -40), (110, 140), (119, 146)], .022)
    f.meter(20, 1.25)
    f.vent(62, 128)
    f.done()
    ne._tag("MO'S BANK", 133, 143, 1.30, .36, -.05, '#28203a', '#ffcf5a', glow=.55)
    ne._tag('NO CREDIT|NOT EVEN YOU, MA', 133, 195.5, 1.02, .34, -.03, '#e8d8b8', '#a81e2a', MARK, -.03, .10)
    K.glow(133, 170, 26, '#ffc070', .14)
    # the jury
    g, z = G('plank'), Z(133, -.16)
    g.box(X(149), X(180), -.34, -.0, z - .05, z, wood('#8a6446'))
    for u in (153, 176):
        g.tube([(X(u), -.30, z - .05), (X(u), 0, z - .30)], .018, iron(), 6)
    g.build()
    for i, (u, c, t) in enumerate(((154.5, '#221a2c', '9'), (164.5, '#8a5a3a', '9'), (174.5, '#6a6478', '2'))):
        ne.alleycat(K, u, SY(z, -.17), -.17, c, i == 2, name=f'jury{i}')
        ne._tag(t, u, 141.5, .30, .36, -.355, '#f0e6d0', '#a81e2a', rot=(-.05, .04, .10)[i], glow=.22)
    # who watches from above, what hums below
    ne.gallery(K, 10, 104, 88)
    ne.fan(K, 40, 118, .34, name='fan', power=20)
    ne.kitchenyard(K, 34, n=3, cat=False)
    ne._tag('RADIO REPAIR|ASK FLICKER', 88, 160, 1.22, .56, -.03, '#b08a5c', '#28203a', MARK, .05, .10)
    card(art2d.graffiti('CATS', 'throw', ('#5af0c0', '#3a8ae8', '#1c1420'), 3), X(88), Z(134), 2.1, .95, y=-.02, glow=.10, fade=.15, name='card sharp')
    K.add_ambient('steam', 58, 196, rate=.5)


# ================================================================================================= the right wall
def right(K):
    f = Face(452, 700, -60, brick('#584468', '#463654', grime=1.), trim=stone('#8a7a98'), frame='#a898b8', name='right wall')
    f.plinth(.5)
    f.win(520, 14, 20, 34, 'sash', 'tv', True, '#9ad8ff', '#4a6a8a', power=40)
    f.win(560, 14, 20, 34, 'sash', 'person', True, '#ffb45c', '#8a7a4a', power=50, who='townd')
    f.win(622, 20, 17, 30, 'sash', 'blind', False)
    f.pipe(458, -50)
    f.pipe(636, -50)
    f.lamp(546, 134, 'gooseneck', '#ffcf90', 46)
    f.done()
    ne.rules(K, 502, 106, w=2.95, h=1.75, c='#f0e2cc', first='#ff8a7a')
    ne.bracket(K, 592, 98, 2.45, 1.70)
    ne.oddsboard(K, 520, (146, 204))
    ne.timekeeper(K, 473, name='bell')
    ne.champions(K, 562, 168, 4, 3)
    ne.backdoor(K, 612, 'BIG MO')
    g = G('wraps')                                                                      # the prize hangs where everybody sees it
    for e, c in ((-.05, '#d8485a'), (.06, '#e8dcc8')):
        g.box(X(541) + e - .035, X(541) + e + .035, -.05, -.02, Z(190), Z(166), cloth(c))
    g.box(X(541) - .02, X(541) + .02, -.07, 0, Z(166), Z(165), iron())
    g.build()


# ================================================================================================= the ground
def ground(K):
    st.floor(K, ne.wetroad('#38334a', .32, .34), z=st.ROAD)
    st.floor(K, ne.wettar('#3a3450', .36, .28), -60, 700, 60, 221, 0.)
    ne.ringfloor(K, 320, 296, 10., 7.6)
    for u, y, w, h in ((153, 266, 38, 5), (32, 274, 36, 6), (588, 268, 33, 5), (442, 326, 40, 6), (232, 334, 34, 5)):
        st.puddle(K, u, y, w, h, alpha=.2)
    K.puddle(0, 251, 640, 93, .10)
    st.manhole(K, 92, 312)
    for u, y, w in ((206, 240, 16), (520, 250, 20), (508, 318, 13)):                       # what cars leave behind
        st.splat(K, u, y, w, w * .32, '#1c1828', int(u) % 3, .22)
    ne.takeoff(K, 320, 337, 'WAY OUT', 72, 12, '#d8cce0')
    st.litter(K, 0, 640, 44, ('wall',), 0.)
    st.shards(K, 446, 219, 10, 14)
    st.weeds(K, 186, 7, 6)
    st.weeds(K, 456, 6, 6)


def front(K):
    ne.fg_fans(K, [(48, 420)], 'fans_l', 2, 1.62)
    with grab() as o:                                                                      # a broad back in a woolly hat, and the fourth judge on his shoulder
        k, u, y = 1.8, 600, 424
        g, x, d = G('fg uncle'), X(u), D(y)
        c, h = flat('#3a3458', .8), flat('#6a4a50', .8)
        g.lathe([(.30, 0), (.33, .9), (.32, 1.25), (.24, 1.40), (.11, 1.48), (.10, 1.56)], x, d, 0, c, 18)
        for e in (-1, 1):
            g.tube([(x + e * .27, d, 1.32), (x + e * .40, d - .02, 1.05), (x + e * .40, d + .1, .6)], [.10, .10, .09], c, 9)
            g.ball(x + e * .215, d, 1.74, .045, h, 7)
        g.ball(x, d, 1.74, .22, h, 14, rz=.23)
        g.lathe([(.24, 1.76), (.245, 1.84), (.235, 1.85), (.22, 1.95), (.13, 2.06), (0, 2.09)], x, d, 0, cloth('#8a4a3a', '#a87a4a', .07), 18)
        g.ball(x, d, 2.13, .07, cloth('#d8b88a'), 9)
        st.cat(g, U(x + .30), d - .02, 1.36, '#241c30', True)
        g.v[:] = [(x + (a - x) * k, d + (b - d) * k, q * k) for a, b, q in g.v]
        g.build()
    K.front('uncle', [(600, 424)], o, parallax=1.28)
    with grab() as o:                                                                      # the corner of the one who has lost: stool, bucket, towel
        g, x, d, W = G('fg corner'), X(466), D(386), wood('#7a5a44')
        g.lathe([(.26, .66), (.27, .72), (0, .73)], x, d, 0, cloth('#a8303c'), 18)
        for s in (-1, 1):
            g.tube([(x + s * .16, d, .66), (x + s * .26, d - .1, -.3)], .03, W, 7)
        g.sheet(lambda p, q: (x + .02 + p * .30, d - .30 - .02 * math.sin(p * 9), .745 - .46 * q), 8, 4, cloth('#e0d4c8'))
        g.lathe([(.19, 0), (.25, .40), (.26, .41), (.23, .40), (0, .30)], x + .62, d, 0, galv(), 18)
        g.v[:] = [(x + (a - x) * 1.7, d + (b - d) * 1.7, c * 1.7) for a, b, c in g.v]
        g.build()
    K.front('corner', [(466, 390)], o, parallax=1.24)


def build(K):
    ground(K)
    background(K)
    audience(K)
    ne.fence(K, 186, 454, 64, holes=((224, 200, .22),))
    left(K)
    right(K)
    ne.banner(K, 320, 132, 6.5, 1.16)
    lampbar(K)
    ne.stringlights(K, 0, 146, 100, 98, .25, colors=('#ffd890', ne.MAGENTA, ne.CYAN), name='bulbs')
    front(K)
    K.add_ambient('smoke', 300, 150, rate=.4)
    K.add_ambient('dust_motes', 320, 150, w=300, h=120)
    K.add_ambient('drip', 400, 66, rate=.35)
