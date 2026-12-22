"""Pump Station Road: the machine that keeps the city dry. On the left three ladies of cast iron turn in a warm hall behind tall
arched windows; on the right a concrete wall holds back a sea that stands higher than the street, so high that a tug rides above
the heads of the people. Between the two, as small as a lit matchbox, the bait shop.

Light: grey-teal from a low ceiling of cloud, a soft push from the upper left, no hard shadows, everything wet. Warm are the hall of
the pumps (amber), the bait shop (yellow), two sodium lamps, the turning beacons over the flood gates and the watchman's den.

Stories, from left to right: MABEL and DORIS work, PEARL has a cold and wears a scarf, the clerk sits up with her; the board WET
FEET; the flood lines without years (TUESDAY, THE BAD ONE, NOT AGAIN); the bait shop whose porch is half a rowing boat, MIND THE HOOKS, and what
the hooks have caught so far (a grey jacket, a hat); its second window is shuttered until Holt's men are gone, then a red boat stands in it;
the cork in the flood wall that everybody is asked to leave alone; a fleet of paper boats folded from eviction notices; the box of
notices that has burst; the family that got such a notice and has moved into the box above it, NO. 1, TOP FLOOR (a rope ladder, an elevator for
the cat, and everything a house front needs in chalk, as high as a child can reach); the watchman on top of the containers who lets a pail
down for his chowder."""
import contextlib
import random

import bpy
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from kit import art2d
from kit import shopfit as sf
from kit import street as st
from kit import water as wt
from kit import works as wk
from kit.arch import *
from kit.inside import cat
from kit.under import patchwork
from scn.all import *

PREVIEW = ['nico', 'grays_blocker', 'jett', 'price', 'grays_brawler', 'grays_heavy']
# regions of things that move must not overlap: flags 921..949, beacons 810..878 and 994..1062, tug 1119..1238, wave 1245..1332
STATES = dict(
    shutters_open=dict(region=(652, 768, 128, 232), requires='boss_sabine'),       # Gus: "First night all year I've left the shutters open"
    eli_gone_a=dict(region=(746, 774, 158, 194), requires='boss_rook', over='shutters_open'),      # Eli is home: nobody needs the posters any more
    eli_gone_b=dict(region=(1526, 1560, 160, 196), requires='boss_rook'),
)
CREAM, INK, RED, SLATE, AMBER = '#efe6d0', '#1c1f24', '#b03a2c', '#56616a', '#ffb050'
SLAB, CAPS, HAND, STEN = 'AlfaSlabOne-Regular.ttf', 'BebasNeue-Regular.ttf', 'PermanentMarker-Regular.ttf', 'StardosStencil-Bold.ttf'
GREEN, IRON = '#2f6a5a', '#3a4a48'
WALLTOP = 73                                                                        # crest of the flood wall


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
def cork_sign(w=360, h=190):
    """a painted hand that points at a cork"""
    im = Image.new('RGBA', (w, h), '#ece4cc')
    d = ImageDraw.Draw(im)
    d.rectangle((6, 6, w - 7, h - 7), outline=RED, width=7)
    d.text((w / 2, 52), 'PLEASE LEAVE', font=art2d.fit(d, 'PLEASE LEAVE', CAPS, w - 50, 66), fill=INK, anchor='mm')
    d.text((w / 2, 116), 'THE CORK', font=art2d.fit(d, 'THE CORK', SLAB, w - 60, 62), fill=RED, anchor='mm')
    d.rounded_rectangle((70, 150, 190, 172), 8, fill=INK)
    d.rounded_rectangle((180, 154, 282, 163), 4, fill=INK)
    return im


@art2d.cached
def sea_line(w=920, h=140):
    """roller paint: where the water stands on the other side"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c, r = '#bcd8d8', random.Random(3)
    x = 4
    while x < w - 10:                                                        # a hand-painted wave
        y = 16 + 7 * math.sin(x * .035)
        d.ellipse((x - 5, y - 5 - r.random() * 2, x + 9, y + 5), fill=c)
        x += 5
    d.text((w / 2 - 34, 86), 'THE SEA IS UP HERE', font=art2d.fit(d, 'THE SEA IS UP HERE', HAND, 700, 74), fill=c, anchor='mm')
    d.line((w - 92, 128, w - 92, 52), fill=c, width=12)
    d.polygon([(w - 122, 66), (w - 92, 34), (w - 62, 66)], fill=c)
    return im


def pl(g, path, u, y, w, h, d=0., rot=0., frame=None):
    """a sign on a board of its own"""
    x, z = X(u), Z(y, d)
    g.box(x - w / 2 - .02, x + w / 2 + .02, d - .03, d - .002, z - h / 2 - .02, z + h / 2 + .02, frame or paint('#3a4448', .5, .4, .6))
    card(path, x, z, w, h, y=d - .036, rot=rot, name='card sharp')


# ================================================================================================= the pump house, x 28..500
def arch_win(f, u, w, y0, y1, trim, nv=4, zz=(1.9, 2.65, 3.4)):
    """tall round-headed opening with iron bars: crown at line y0, sill at y1; one looks into the hall"""
    g, x, hw = f.g, X(u), X(w) / 2
    zs, zt = f.z(y1), f.z(y0)
    zc, n = zt - hw, 16
    f.holes.append((x - hw, x + hw, zs, zt))
    for sd in (-1, 1):
        pts = [(x + sd * hw, zc), (x + sd * hw, zt), (x, zt)] + [(x + sd * hw * math.sin(t), zc + hw * math.cos(t)) for t in (math.pi / 2 * k / n for k in range(1, n))]
        g.poly([(px, 0, pz) for px, pz in (pts if sd < 0 else pts[::-1])], f.mat)
    g.sheet(lambda q, v: (x - hw * math.cos(math.pi * q), .32 * v, zc + hw * math.sin(math.pi * q)), 20, 1, f.mat)
    wk._voussoirs(g, x, zc, hw, .19, 0, trim, tones=('#8a4c3c', '#7a4234', '#9a5846', '#6c3a30'))
    wk._voussoirs(g, x, zc, hw + .20, .10, 0, None, tones=('#b8b09c', '#a8a290', '#c2baa6'), out=.055)
    m = paint(IRON, .5, .4, .5, under='#6a4a38')
    g.ring(x, 0, zc, hw - .07, hw + .01, .10, .16, m, 40, 0, math.pi)
    for sd in (-1, 1):
        a, b = sorted((x + sd * hw, x + sd * (hw - .07)))
        g.box(a, b, .10, .16, zs, zc, m)
        a, b = sorted((x + sd * (hw - .02), x + sd * (hw + .26)))
        g.box(a, b, -.09, .02, zc - .16, zc - .01, trim)
    for i in range(1, nv):
        q = -hw + 2 * hw * i / nv
        g.box(x + q - .017, x + q + .017, .11, .15, zs, zc + math.sqrt(hw * hw - q * q), m)
    for z in zz:
        k = hw if z < zc else math.sqrt(max(0, hw * hw - (z - zc) ** 2))
        g.box(x - k, x + k, .112, .148, z - .017, z + .017, m)
    g.box(x - hw - .16, x + hw + .16, -.13, .30, zs - .13, zs, trim)
    return x, hw, zs, zc


def rim(g, x, d, z, r, m, m2):
    g.lathe([(r, -.09), (r, .09), (r * .87, .09), (r * .87, -.09), (r, -.09)], x, d, z, m, 48, 'y')
    g.lathe([(r * .985, -.094), (r * .885, -.094)], x, d, z, m2, 48, 'y')


def spokes(name, x, d, z, r, a, m, n=6, crank=0.):
    g = G('spokes ' + name)
    for k in range(n):
        t = a + 2 * math.pi * k / n
        p = lambda rr, b: (x + r * rr * math.cos(t + b), d, z + r * rr * math.sin(t + b))
        g.tube([p(.12, 0), p(.5, .10), p(.90, 0)], [r * .055, r * .042, r * .058], m, 7)
    g.lathe([(r * .19, .05), (r * .19, -.07), (r * .12, -.09), (r * .12, -.14), (0, -.15)], x, d, z, m, 18, 'y')
    if crank:
        c = (x + crank * math.cos(a), d - .20, z + crank * math.sin(a))
        g.rod((x, d - .17, z), c, .07, steel(), 10)
        g.lathe([(.08, .0), (.08, -.12), (0, -.13)], c[0], c[1], c[2], brass(), 12, 'y')
    g.build()


def machine_bed(g, x0, x1, d0, d1, z, c=GREEN):
    m = paint(shade(c, -.2), .45, .4, .7, under=wk.RUSTY)
    g.box(X(x0), X(x1), d0, d1, 0, z, concrete('#8e8a80', .8, 0))
    g.box(X(x0) + .1, X(x1) - .1, d0 + .1, d1 - .1, z, z + .16, m)
    g.box(X(x0) + .01, X(x1) - .01, d0 - .006, d0, z - .09, z - .01, wk.hazard(pitch=.3))


def hall(K):
    """one long room behind the three windows"""
    g = G('pump hall')
    lo = tiles('#838e78', .20, .10, '#4e5246', .35, .9, band=(1.9, 2.12, '#23564a'))
    s = Shop(g, X(38), X(372), 5.5, 3.3, wall=lo, floor=wk.castfloor('#8c8674', wet=.4), y0=.32)
    s.lamps(170, '#ffa64c', n=4, size=1.3)
    s.fill(110, '#ffd09a', 58)
    for u in (57, 118, 172, 236, 291, 350):                                 # tin lamps on long rods
        wk.highbay(g, u, 84, 1.0, drop=1.1, power=0 if u in (57, 236) else 70, color='#ffd090')
    # a long shaft under the ceiling drives everything there is
    zs = Z(92, 2.4)
    g.rod((s.x0, 2.4, zs), (s.x1, 2.4, zs), .05, steel(), 10)
    for u in (70, 160, 262, 360):
        g.box(X(u) - .06, X(u) + .06, 2.34, 2.46, zs - .12, 5.5, paint(IRON, .5, .4, .5))
        g.lathe([(.26, -.09), (.26, .09)], X(u) + .5, 2.4, zs, paint('#a8503c', .4, .3, .5), 20, 'x')
    wk.pipe(g, [(44, 104, 3.2), (366, 104, 3.2)], .15, 3.2, '#4f8070', brackets=False)
    for u in (62, 176, 302):
        wk.pipe(g, [(u, 104, 3.2), (u, 176, 3.2)], .11, 3.2, '#4f8070', brackets=False)
    RIM, RIM2, BRASS = paint('#a8402e', .35, .35, .5, under=wk.RUSTY), paint('#c8604a', .3, .3, .4), brass()

    # MABEL: a single big wheel, slow as a church
    x, d, r = X(90), 1.35, 1.20
    z = Z(143, d)
    machine_bed(g, 50, 128, .9, 2.0, .34)
    rim(g, x, d, z, r, RIM, RIM2)
    for sd in (-1, 1):
        g.slab([(x + sd * .55 - .1, .5), (x + sd * .55 + .1, .5), (x + .09, z), (x - .09, z)], d + .16, d + .3, paint(GREEN, .4, .4, .5))
    g.lathe([(.19, 0), (.19, .9), (.15, 1.0), (.04, 1.04), (0, 1.05)], X(57), 1.2, .5, copper(), 18)
    sets = []
    for i in range(6):
        with grab() as o:
            spokes(f'mabel{i}', x, d, z, r, -math.radians(10 * i) + .2, RIM, 6)
        sets.append(o)
    wt._frames(K, 'mabel', sets, 8, 1)

    # DORIS: beam engine. The wheel turns the crank, the beam nods to everybody
    xw, r, cr = X(190), .98, .42
    zw, xp, zp = Z(153, d), X(217), Z(98, d)
    xc = X(238)
    machine_bed(g, 160, 250, .9, 2.0, .34)
    rim(g, xw, d, zw, r, RIM, RIM2)
    DG = paint('#3a7a68', .4, .35, .5, under=wk.RUSTY)
    for sd in (-1, 1):
        g.slab([(xp + sd * .34 - .09, .5), (xp + sd * .34 + .09, .5), (xp + .06, zp), (xp - .06, zp)], d + .16, d + .30, DG)
    g.lathe([(.30, 0), (.30, .06), (.24, .08), (.24, 1.25), (.30, 1.27), (.30, 1.36), (.08, 1.40), (0, 1.41)], xc, d, .5, DG, 22)
    for q in (.36, .72, 1.05):
        g.lathe([(.252, q), (.252, q + .05)], xc, d, .5, BRASS, 22)
    sets, arm = [], (xc - xp)
    for i in range(16):
        with grab() as o:
            a = -2 * math.pi * i / 16 + .4
            spokes(f'doris{i}', xw, d, zw, r, a, RIM, 5, cr)
            q = G(f'beam{i}')
            pz = zw + cr * math.sin(a)
            L0 = xp - xw
            t = math.asin((pz - zw) / L0)
            e0, e1 = (xp - L0 * math.cos(t), zp + L0 * math.sin(t)), (xp + arm * math.cos(t), zp - arm * math.sin(t))
            nx, nz = math.sin(t), math.cos(t)
            q.slab([(e0[0] - .05 * nx, e0[1] - .05 * nz), (xp - .17 * nx, zp - .17 * nz), (e1[0] - .05 * nx, e1[1] - .05 * nz),
                    (e1[0] + .05 * nx, e1[1] + .05 * nz), (xp + .17 * nx, zp + .17 * nz), (e0[0] + .05 * nx, e0[1] + .05 * nz)], d - .30, d - .18, paint('#d0a03c', .4, .3, .4))
            q.lathe([(.075, 0), (.075, -.05), (0, -.06)], xp, d - .30, zp, BRASS, 12, 'y')
            q.rod((e0[0], d - .24, e0[1]), (xw + cr * math.cos(a), d - .26, zw + cr * math.sin(a)), .035, steel(), 8)
            q.rod((e1[0], d - .1, e1[1]), (xc, d - .02, 1.9), .03, chrome(), 8)
            q.build()
        sets.append(o)
    wt._frames(K, 'doris', sets, 7, 1)

    # PEARL has a cold
    x, r = X(330), 1.02
    z = Z(150, d)
    machine_bed(g, 284, 366, .9, 2.0, .34)
    PL = paint('#6a7f94', .4, .35, .5, under=wk.RUSTY)
    rim(g, x, d, z, r, PL, paint('#8fa4b4', .3, .3, .4))
    spokes('pearl', x, d, z, r, .35, PL, 6)
    for sd in (-1, 1):
        g.slab([(x + sd * .5 - .1, .5), (x + sd * .5 + .1, .5), (x + .08, z), (x - .08, z)], d + .16, d + .3, paint(GREEN, .4, .4, .5))
    q = G('scarf noink')
    sc = cloth('#d8a83a', '#b8402e', .075)
    q.sheet(lambda a, v: (x + (r + .06 + .03 * math.sin(a * 21)) * math.cos(math.pi * (.10 + .80 * a)), d - .20 + .40 * v, z + (r + .06 + .03 * math.sin(a * 17)) * math.sin(math.pi * (.10 + .80 * a))), 30, 3, sc)
    q.sheet(lambda a, v: (x - r * .84 + .22 * (a - .5) + .16 * v * v, d - .24 - .04 * math.sin(a * 9), z + .40 - .85 * v), 8, 5, sc)
    q.build()
    card(note((('PEARL', SLAB, 60, 40, RED), ('HAS A COLD', HAND, 44, 100, INK)), '#f4ecd4', 220, 140), x + .02, z - .08, .80, .50, y=d - .20, rot=.05, name='card sharp')
    g.build()
    # the clerk keeps her company with a mug of tea, until Sabine is beaten and he can go outside again
    living('clerk', 'townb', X(297), .78, .30, anim='talk', n=4, fps=3., clip=(279, 316, 98, 185), wait=[3., 8.], gate=dict(unless='boss_sabine'))
    for u in (90, 203, 322):
        light('AREA', (X(u), -.35, Z(128)), 95, '#ffb05a', 2.2, (math.radians(-42), 0, 0), 1.2)      # and what falls out on the pavement
        K.glow(u, 140, 58, '#ffc070', .16)


def pump_house(K):
    TR = stone('#b4ae9c', grime=.9)
    wallm = brick('#8a5648', '#6e4038', '#8a8478', grime=.95, soot=.2)
    f = Face(28, 382, 40, wallm, trim=TR, name='pump house')
    hall(K)
    for u, k in ((86, 4), (203, 4), (320, 4)):
        arch_win(f, u, 86, 70, 185, TR, k, (1.95, 2.85, 3.75))
    g = f.g
    g.box(X(28), X(382), -.10, .0, 0, .55, stone('#8f8f86', grime=1., blocks=(.9, .275)))
    g.box(X(28), X(382), -.13, .0, .55, .63, TR)
    f.cornice(h=.34, proj=.34, teeth=True, brackets=0, mat=TR)
    # the name stands in stone between the arches and the eave
    g.box(X(112), X(298), -.10, 0, Z(66.5), Z(49), paint('#23443f', .45, .3, .5, under='#8a8478'))
    text('PUMP STATION 2', X(205), Z(62.6), .40, paint('#f0dca0', .4, .1, .15), SLAB, y=-.105, ext=.03, bev=.004, width=5.2, name='text sharp')
    f.quoins(h=.36, w=(.46, .30), mat=TR, y=56)
    # brass plates: every lady under her own window
    for nm, u in (('MABEL', 86), ('DORIS', 203), ('PEARL', 320)):
        g.box(X(u) - .62, X(u) + .62, -.15, -.10, Z(206.5), Z(196.5), paint('#23413c', .35, .3, .4))
        text(nm, X(u), Z(204.2, -.15), .235, paint('#d8b25a', .3, .15, .2), 'Lobster-Regular.ttf', y=-.156, ext=.004, bev=0, name='text sharp')
    f.pipe(33, 42)
    f.pipe(377, 42)
    f.lamp(144.5, 122, 'gooseneck', power=42)
    f.lamp(261.5, 122, 'gooseneck', power=42)
    # between the windows
    wk.accident_board(g, 144.5, 156, 2, .92, 0., ('WET FEET', 'THIS YEAR'))
    wk.gauge(g, 261.5, 146, .21, 'RIVER', .82, -.02, .74, K=K, name='river')
    pl(g, note((('IF IT GOES RED', CAPS, 50, 42, CREAM), ('MOVE UPSTAIRS', CAPS, 50, 98, '#f0c060')), '#2f4a48', 260, 140), 261.5, 168, .98, .53)
    # suction pipes: the street drinks here
    for u, c in ((116, '#7d4a3c'), (232, GREEN), (350, '#5f7486')):
        wk.pipe(g, [(u, 214, -.30), (u, 196, -.30)], .12, -.30, c, brackets=False)
        g.tube([(X(u), -.30, .62), (X(u), -.28, .78), (X(u), -.12, .86), (X(u), .02, .86)], .12, paint(c, .4, .4, .6, under=wk.RUSTY), 14)
        wk.valve(g, u + 11, 203, .13, d=-.34, body=False)
    wk.tray(g, 128, 161, 190, n=3)
    st.bike(g, 149, 217.5, c='#a8483c')
    # rubber boots of the shift, upside down on their pegs so that they dry (they never will)
    for i, c in enumerate(('#c8a02c', '#c8a02c', '#2f5a48', '#2f5a48')):
        x0 = X(271 + i * 6.2)
        g.tube([(x0, -.24, .06), (x0, -.24, .36)], [.062, .072], paint(c, .25, .15, .3), 10)
        g.box(x0 - .058, x0 + .058, -.40, -.18, 0, .11, paint(c, .25, .15, .3))
    f.done()

    # slate roof with a lantern: rows of single slates
    g, r = G('slates'), random.Random(4)
    xa, xb, za, dz = X(22), X(388), Z(41), 2.25
    cols = [stone(c, .45, .6, .1, False, .1) for c in ('#5c6e74', '#526269', '#66797d', '#4a5a62', '#5a6a66')]
    zf = lambda q: (-.38 + (dz + .38) * q, za + 1.02 * q)
    g.prism([(-.36, za - .10), (dz, za + .92), (dz, za - .10)], xa + .05, xb - .05, flat('#262c32', .9))
    n = 9
    for j in range(n):
        d0, z0 = zf(j / n)
        d1, z1 = zf((j + 1.25) / n)
        x = xa - (.2 if j % 2 else 0)
        while x < xb:
            w = r.uniform(.30, .42)
            a, b, up = max(xa, x + .008), min(xb, x + w - .008), r.uniform(0, .012) + (.03 if r.random() < .03 else 0)
            if b > a and r.random() > .012:
                g.poly([(a, d0, z0 + .03 + up), (b, d0, z0 + .03 + up), (b, d1, z1 + .012), (a, d1, z1 + .012)], r.choice(cols))
                g.poly([(a, d0, z0 + .005), (b, d0, z0 + .005), (b, d0, z0 + .03 + up), (a, d0, z0 + .03 + up)], cols[3])
            x += w
    lead = paint('#62747a', .4, .3, .6)
    g.tube([(xa, dz, za + 1.04), (xb, dz, za + 1.04)], .09, lead, 8)
    for xq in (xa, xb):
        g.tube([(xq, -.38, za + .03), (xq, dz, za + 1.05)], .06, lead, 7)
    g.tube([(xa, -.44, za - .02), (xb, -.44, za - .02)], .085, lead, 10)
    # lantern: raised glass along the ridge where the heat goes out
    x0, x1, d0, z0 = X(118), X(292), 1.5, zf(.70)[1]
    fr = paint('#40524f', .5, .4, .6)
    g.box(x0, x1, d0, dz + .8, z0 - .1, z0 + .14, fr)
    for i in range(12):
        a, b = x0 + (x1 - x0) * i / 12, x0 + (x1 - x0) * (i + 1) / 12
        if i in (3, 8):
            for k in range(4):
                g.box(a + .04, b - .02, d0 + .01, d0 + .06, z0 + .17 + k * .13, z0 + .25 + k * .13, fr)
        else:
            g.quad(a + .03, b - .01, z0 + .14, z0 + .70, d0 + .05, emit(('#ffc070', '#ffb45c', '#ffd090', '#e8a050')[r.randrange(4)], 2.0, r.uniform(1.0, 1.6)))
        g.box(a - .02, a + .03, d0, d0 + .08, z0 + .12, z0 + .72, fr)
    g.box(x1 - .02, x1 + .03, d0, d0 + .08, z0 + .12, z0 + .72, fr)
    g.prism([(d0 - .16, z0 + .68), (d0 - .16, z0 + .74), (dz, z0 + 1.02), (dz, z0 + .68)], x0 - .12, x1 + .12, lead)
    # two vents, a chimney, and a fish that knows where the wind comes from
    for u in (60, 340):
        roofvent(g, u, SY(zf(.55)[1] - .05, 1.1), 1.1, 'turbine' if u == 60 else 'hood')
    g.build()
    K.add_ambient('steam', 205, SY(z0 + 1.0, dz), rate=1.2)
    K.add_ambient('steam', 340, 6, rate=.7)
    with grab() as o:
        g = G('weather fish')
        x, z = X(318), Z(-4, 2.0)
        m = paint('#c89a3a', .35, .3, .4)
        g.slab([(x - .42, z), (x - .22, z - .14), (x + .10, z - .13), (x + .30, z - .03), (x + .46, z - .15), (x + .42, z), (x + .46, z + .15), (x + .30, z + .03), (x + .10, z + .13), (x - .22, z + .14)], 1.98, 2.02, m)
        g.ball(x - .26, 1.96, z + .03, .025, flat(INK), 6)
        g.build()
    g = G('vane rod')
    g.rod((x, 2.0, zf(.9)[1]), (x, 2.0, z - .02), .022, iron(), 6)
    g.box(x - .20, x + .20, 1.99, 2.01, z - .34, z - .32, iron())
    g.build()
    K.sprite('vane', 'sway', 318, SY(z, 2.), o, amp=7, speed=1.3)


def annex(K):
    """the low house beside the hall: the way in, the name for people who do not look up, the flood lines"""
    TR = stone('#b4ae9c', grime=.9)
    f = Face(382, 502, 98, brick('#7c4c42', '#643a34', '#807a70', grime=1., whitewash=0., tone=.18), trim=TR, name='annex')
    g = f.g
    f.roof(1.9)
    f.coping(h=.16, mat=TR)
    g.box(X(385), X(460), -.06, -.002, Z(137), Z(120), paint('#d8d0b4', .4, .3, .5))
    g.box(X(386), X(459), -.068, -.05, Z(136), Z(121), paint('#22524a', .35, .3, .5))
    text('PUMP STATION 2', X(422.5), Z(131.2, -.07), .30, paint('#f2e8cc', .5, .15, .3), CAPS, y=-.072, ext=.004, bev=0, width=2.2, name='text sharp')
    f.door(430, w=1.0, h=2.06, style='steel', color='#3a6a60', transom=0, glow='#ffc070')
    f.lamp(430, 146, 'bulkhead', power=46)
    pl(g, note((('PUMP ROOM', CAPS, 54, 40, INK), ('WIPE EVERYTHING', HAND, 38, 98, RED)), '#e8dfc4', 230, 136), 400, 163, .80, .47)
    f.vent(404, 110, .6, .3)
    for a, b in ((382, 413.4), (446.6, 502)):                                # Face.plinth() would run across the door
        g.box(X(a), X(b), -.034, .02, 0, .45, stone('#8f8f86', grime=1.))
    f.conduit([(446, 150), (456, 150), (456, 100)])
    # a stool and the lunch pail of the clerk
    st.chair(g, 452, 217, '#7a8a84', kind='folding')
    x = X(452)
    g.box(x - .13, x + .13, -.32, -.18, .47, .62, paint('#a8b0b0', .3, .2, .4))
    g.ring(x, 0, .63, .05, .065, -.26, -.24, steel(), 10, 0, math.pi)
    # flood lines without years, measured against the staff
    card(wt.tide_scale(8), X(494), Z(164), .24, 3.5, y=-.02, name='card sharp')
    g.box(X(494) - .14, X(494) + .14, -.015, -.002, Z(212), Z(115), wood('#5a4a3a', along='z'))
    for y, t, c in ((199, 'TUESDAY', '#d8d0b8'), (181, 'THE BAD ONE', '#d8d0b8'), (163, 'THE WORSE ONE', '#d8d0b8'), (147, 'NOT AGAIN', '#f4ecd4')):
        g.box(X(467), X(490), -.012, -.002, Z(y + .5), Z(y - .3), flat(c, .9))
        text(t, X(478), Z(y - 2.8), .19, flat(c, .9), CAPS, y=-.008, ext=.001, bev=0, width=min(.80, .10 * len(t)), name='text sharp flat')
    f.done()
    # the river goes home: two green pipes climb out of the roof, cross over the shop and dive behind the flood wall
    g = G('delivery')
    for i, (y, u0, d) in enumerate(((60, 486, 1.45), (74, 462, 1.15))):
        wk.pipe(g, [(u0, 100, d), (u0, y, d), (806 + i * 6, y, d), (806 + i * 6, 112, d)], .21, d, '#3f7a6c' if i else '#4a8474', brackets=False, joint=1.7, label=None if i else 'BACK TO THE RIVER')
    for u in (516, 770):
        for sd in (-.35, .35):
            g.box(X(u) + sd - .05, X(u) + sd + .05, 1.6, 1.7, 0, Z(58, 1.65), wk.struct(IRON))
        for k in range(5):
            wt._bar(g, X(u) - .35, 1.6 + k * .85, X(u) + .35, 2.45 + k * .85, .05, 1.62, 1.68, wk.struct(IRON))
    g.lathe([(.0, 0), (.30, 0), (.30, .5), (.05, .74), (0, .75)], X(410), 1.1, f.z(98) - .25, galv(), 14)
    chimney(g, 398, 98, 1.3, .55, .9, 1)
    wk.leak(K, g, 560, 74, 1.15, r=.21, side=1)
    g.build()
    wt.gutter_spill(K, 505, 104, 218, name='spill')
    # end of the bridge: parapet, reeds and a grating
    g = G('bridge end')
    g.box(X(-40), X(20), -.10, .35, 0, 1.0, concrete('#8a908c', .9, 0, wet=.5))
    g.box(X(-40), X(22), -.16, .41, 1.0, 1.14, concrete('#a0a5a0', .9, 0, wet=.5))
    for k in range(5):
        g.box(X(-34 + k * 12) - .02, X(-34 + k * 12) + .02, .1, .14, 1.1, 2.05, wk.struct(IRON))
    for z in (1.5, 2.0):
        g.tube([(X(-40), .12, z), (X(20), .12, z)], .035, wk.struct(IRON), 7)
    wt.ringbuoy(g, X(8), .06, 1.62, .24)
    g.box(X(-60), X(28), 4., 4.2, -.1, 2.6, concrete('#6f7a78', .9, wet=.5))
    g.build()


# ================================================================================================= the bait shop, x 512..768
def shutter(g, x0, x1, z0, z1, y, m, light=None, side=1):
    """plank shutter with a fish cut out of it; light = the lamp behind"""
    n = 4
    for i in range(n):
        g.box(x0 + (x1 - x0) * i / n + .006, x0 + (x1 - x0) * (i + 1) / n - .006, y, y + .04, z0, z1, m)
    for q in (.12, .84):
        g.box(x0 + .02, x1 - .02, y - .02, y, z0 + (z1 - z0) * q - .05, z0 + (z1 - z0) * q + .05, m)
    x, z, k = (x0 + x1) / 2, z0 + (z1 - z0) * .60, min(.23, (x1 - x0) * .36) * side
    fish = [(x - k, z), (x - k * .5, z - .09), (x + k * .35, z - .06), (x + k, z - .11), (x + k * .8, z), (x + k, z + .11), (x + k * .35, z + .06), (x - k * .5, z + .09)]
    g.poly([(a, y - .004, b) for a, b in (fish if side > 0 else fish[::-1])], emit('#ffc860', 3., 2.2) if light else flat('#1c2226', .9))


def bait_shop(K):
    WALL, WHITE = brick('#4d8580', '#437a76', '#28504e', w=2.9, h=.165, grime=.8, bump=.9, tone=.16), paint('#e4e0cc', .5, .45, .6, under='#7a6a58')
    TEAL = paint('#2a5a62', .45, .4, .5, under='#7a6a58')
    f = Face(514, 768, 106, WALL, trim=WHITE, name='bait shop')
    g = f.g
    # left window: warm and full
    s = f.shop(528, 616, 146, 199, mull=(572,), frame='#e4e0cc', depth=2.6, wall='#d8b878', zf=.0)
    s.lamps(230, '#ffcf70')
    s.fill(95, '#ffdf98')
    s.pendants((X(550), X(596)), 1.0, .42, 46, '#ffd070', '#2f6a5a')
    for z in (1.25, 1.75, 2.2):
        s.shelf(s.x0, s.x1, z)
        s.goods(s.x0 + .1, s.x1 - .1, z, kind='jar' if z != 1.75 else 'box', colors=('#c84a3a', '#e8d8b0', '#3a7a8a', '#d89a3a', '#5a7a4a'))
    g.box(X(533), X(570), 1.5, 2.0, 0, .94, wood('#8a6040'))                 # the counter and the brother
    g.box(X(531), X(572), 1.45, 2.05, .94, 1.0, wood('#a87848'))
    living('brother', 'townc', X(552), 1.9, -.13, anim='talk', n=4, fps=3.5, dress=5, clip=(530, 571, 146, 199), wait=[2.5, 7.])
    r = random.Random(11)                                                    # on the sill: minnow tank, jars, floats
    zs = Z(199)
    g.box(X(529), X(615), .36, .78, zs - .06, zs + .02, wood('#9a7048'))
    g.box(X(577), X(611), .42, .72, zs + .02, zs + .05, steel())
    g.quad(X(578), X(610), zs + .05, zs + .52, .70, emit('#5ac8b0', 1.6, 1.15))
    for sd in (577, 611):
        g.box(X(sd) - .015, X(sd) + .015, .42, .72, zs + .02, zs + .56, steel())
    g.box(X(577), X(611), .42, .72, zs + .53, zs + .57, steel())
    for i in range(3):                                                       # minnows turn together
        with grab() as o:
            q, rr = G(f'minnows{i} noink'), random.Random(3)
            for _ in range(9):
                a, b = X(rr.uniform(582, 604)) + .06 * i * (1 if rr.random() < .8 else -.4), zs + rr.uniform(.14, .46)
                q.poly([(a, .60, b), (a + .05, .60, b - .022), (a + .11, .60, b), (a + .15, .60, b - .025), (a + .15, .60, b + .025), (a + .11, .60, b), (a + .05, .60, b + .022)], flat('#24524e', .5))
            q.build()
        if i == 0:
            sets = []
        sets.append(o)
    wt._frames(K, 'minnows', sets, 3, 1, mode='pingpong', wait=[.4, 2.])
    for i, c in enumerate(('#d8402e', '#e8c040', '#3a8a9a', '#d8402e', '#f0ead8', '#4a8a4a', '#e08030')):     # spinners on threads
        x, z = X(534 + i * 12.6), Z(158 + (i * 5) % 9, .42)
        g.rod((x, .42, Z(147, .42)), (x, .42, z), .004, flat('#e8e0d0'), 4)
        g.ball(x, .42, z - .05, .035, paint(c, .25, .1, .2), 8, rz=.075)
    card(note((('WORMS', SLAB, 60, 42, INK), ('50c A CUP', HAND, 44, 104, RED)), '#f8eecb', 200, 144), X(547), zs + .30, .66, .47, y=.33, rot=.04, glow=.4, name='card sharp')
    light('AREA', (X(572), -.35, Z(160)), 60, '#ffcf70', 2.2, (math.radians(-45), 0, 0), .8)

    # right window
    opened = K.state in ('shutters_open', 'eli_gone_a')
    m = TEAL
    if opened:
        s = f.shop(674, 742, 148, 199, mull=(), frame='#e4e0cc', depth=2.4, wall='#d8b878')
        s.lamps(210, '#ffcf70')
        s.fill(100, '#ffdf98')
        curtain(g, X(674), X(684), Z(196), Z(150), .42, cloth('#b8483a', '#efe2c4', .10), 4)
        curtain(g, X(732), X(742), Z(196), Z(150), .42, cloth('#b8483a', '#efe2c4', .10), 4)
        s.shelf(s.x0, s.x1, 1.30)
        s.goods(s.x0 + .1, s.x1 - .1, 1.30, kind='jar', colors=('#8a5a3a', '#5a7a6a', '#a87848', '#4a6a7a'))
        g.box(X(675), X(741), .36, .80, zs - .06, zs + .02, wood('#9a7048'))
        x, z, RB = X(708), zs + .10, flat('#e0302a', .4)            # the red boat: "Mine was red"
        g.slab([(x - .50, z + .20), (x - .42, z), (x + .36, z), (x + .60, z + .26)], .50, .66, RB)
        g.slab([(x - .51, z + .20), (x + .56, z + .22), (x + .61, z + .27), (x - .51, z + .24)], .48, .68, paint(CREAM, .4, .1, .3))
        g.box(x - .30, x - .02, .52, .64, z + .22, z + .42, paint(CREAM, .4, .1, .3))
        g.box(x - .32, x + .0, .50, .66, z + .42, z + .46, RB)
        g.rod((x + .14, .58, z + .2), (x + .14, .58, z + .78), .012, wood('#a87848'), 6)
        g.wire((x + .14, .58, z + .78), (x + .58, .58, z + .26), .02, .004)
        g.wire((x + .14, .58, z + .78), (x - .48, .58, z + .24), .02, .004)
        g.box(x - .5, x + .5, .50, .66, zs + .02, zs + .10, wood('#6a4a34'))
        shutter(g, X(656), X(673), Z(199), Z(148), -.06, m, side=-1)
        shutter(g, X(743), X(750), Z(199), Z(148), -.06, m)
        K.glow(708, 172, 34, '#ffd070', .15)
        light('AREA', (X(708), -.30, Z(170)), 34, '#ffcf70', 1.6, (math.radians(-60), 0, 0), .8)
    else:
        f.hole(674, 742, 148, 199)
        g.quad(X(673), X(743), Z(200), Z(147), .10, emit('#ffb850', 1.2, 1.3))                 # light in the gaps
        shutter(g, X(675), X(707.4), Z(198.6), Z(148.4), .02, m, True)
        shutter(g, X(708.6), X(741), Z(198.6), Z(148.4), .02, m, True, -1)
        g.box(X(674), X(742), -.05, -.015, Z(190), Z(186.5), iron())             # bar and lock
        g.box(X(708) - .07, X(708) + .07, -.11, -.05, Z(193), Z(186), brass())
    for a, b, y0, y1 in ((671, 745, 144.5, 148), (671, 745, 199, 202.5), (671, 674, 148, 199), (742, 745, 148, 199), (525, 619, 142.5, 146), (524, 620, 199, 202.5)):
        g.box(X(a), X(b), -.05, .02, Z(y1), Z(y0), WHITE)

    # the door under half a boat
    f.door(640, w=.98, h=2.02, style='shop', color='#a8442e', transom=0, glow='#ffc860')
    card(note((('OPEN', SLAB, 74, 44, RED), ('SO IS THE SKY', HAND, 34, 96, INK)), '#f8eecb', 200, 126), X(640), 1.36, .46, .29, y=.10, rot=-.04, glow=.35, name='card sharp')
    for a, b in ((514, 623.6), (656.4, 768)):
        g.box(X(a), X(b), -.034, .02, 0, .32, stone('#7c8480', grime=1., blocks=(.7, .16)))
    hull = brick('#d8d4c0', '#c8c4b0', '#8a8a7c', w=3., h=.17, grime=.7, bump=.6, tone=.1)
    zb, hw, hh, dq = Z(151), 1.06, .72, .98
    n = 18
    arc = lambda k, q=1.: (X(640) - hw * q * math.cos(math.pi * k / n), zb + hh * q * math.sin(math.pi * k / n) ** .72)
    g.sheet(lambda a, v: (arc(a * n, 1 - .10 * (1 - v))[0], -dq * v, arc(a * n, 1 - .10 * (1 - v))[1]), n, 5, hull)
    board_ = paint('#23505c', .4, .35, .5, under='#8a7a64')
    g.poly([(arc(k)[0], -dq, arc(k)[1]) for k in range(n + 1)][::-1], board_)
    g.tube([(arc(k)[0], -dq, arc(k)[1]) for k in range(n + 1)], .035, wood('#a87a4a'), 6)
    g.box(X(640) - hw - .03, X(640) + hw + .03, -dq - .02, -dq + .06, zb - .05, zb + .02, wood('#a87a4a'))
    g.quadz(X(640) - hw, X(640) + hw, -dq, 0, zb - .02, wood('#6a5038'))
    text('MIND', X(640), zb + .40, .18, paint('#f4e8c4', .5, .1, .2), SLAB, y=-dq - .012, ext=.006, bev=0, name='text sharp')
    text('THE HOOKS', X(640), zb + .12, .22, paint('#f4e8c4', .5, .1, .2), SLAB, y=-dq - .012, ext=.006, bev=0, width=1.36, name='text sharp')
    for sd in (-1, 1):                                                       # two old oars hold it up
        g.rod((X(640) + sd * .92, -.05, zb - .80), (X(640) + sd * .98, -dq + .08, zb - .02), .035, wood('#b08a58'), 7)
    geo_l = (X(640), -.62, zb - .16)
    g.lathe([(.05, .0), (.09, .06), (.09, .16), (.04, .20), (0, .22)], geo_l[0], geo_l[1], geo_l[2] - .10, emit('#ffd890', 10, 3.), 12)
    with grab() as o:
        light('POINT', (geo_l[0], geo_l[1] - .1, geo_l[2] - .16), 60, '#ffc870', .1)
    K.glow(640, 166, 30, '#ffc870', .18, 'flame')

    # what the hooks have caught so far
    def hook(q, x, d, z, k=1.):
        q.tube([(x, d, z), (x, d, z - .20 * k), (x + .03 * k, d, z - .27 * k), (x + .09 * k, d, z - .28 * k), (x + .13 * k, d, z - .22 * k), (x + .12 * k, d, z - .15 * k)], [.016 * k] * 5 + [.004], steel(), 7)
        q.ring(x, 0, z + .03, .018, .034, d - .01, d + .01, steel(), 10)
    dh = -.86
    with grab() as o:                                                        # a grey jacket, by its collar
        q, x, z = G('caught jacket'), X(664.5), zb - .06
        hook(q, x, dh, z, 1.1)
        gr = cloth('#7a828a')
        q.slab([(x - .15, z - .30), (x - .22, z - .46), (x - .20, z - 1.0), (x + .24, z - 1.0), (x + .24, z - .46), (x + .19, z - .30), (x + .06, z - .26)], dh - .05, dh + .03, gr)
        q.tube([(x - .17, dh, z - .36), (x - .29, dh - .02, z - .66), (x - .27, dh - .02, z - .96)], [.075, .065, .055], gr, 8)
        q.tube([(x + .20, dh, z - .36), (x + .32, dh - .02, z - .64), (x + .33, dh - .02, z - .92)], [.075, .065, .055], gr, 8)
        q.box(x + .005, x + .02, dh - .056, dh - .05, z - .98, z - .36, flat('#3a4046'))
        q.box(x - .15, x - .05, dh - .058, dh - .05, z - .56, z - .50, flat('#c8ccd0'))
        q.build()
    K.sprite('jacket', 'sway', 664.5, SY(z, dh), o, amp=4.5, speed=1.1)
    with grab() as o:                                                        # and a hat
        q, x = G('caught hat'), X(615)
        hook(q, x, dh, z, 1.)
        q.lathe([(.20, 0), (.205, .015), (.11, .035), (.105, .15), (.07, .18), (0, .16)], x + .08, dh, z - .42, cloth('#8a5a3a'), 18)
        q.lathe([(.112, .035), (.110, .07)], x + .08, dh, z - .42, flat('#3a2a24'), 18)
        q.build()
    K.sprite('hat', 'sway', 615, SY(z, dh), o, amp=6, speed=1.45)

    # name board, lamp, buoys
    g.box(X(532), X(748), -.10, 0, Z(129.5), Z(111.5), paint('#1f4650', .4, .3, .5))
    g.box(X(530), X(750), -.12, 0, Z(111.5), Z(110), WHITE)
    g.box(X(530), X(750), -.12, 0, Z(131), Z(129.5), WHITE)
    text('BAIT & TACKLE', X(640), Z(124.6, -.10), .42, paint('#f6dfa0', .4, .1, .2), SLAB, y=-.105, ext=.03, bev=.004, width=4.7, name='text sharp')
    for u in (552, 728):
        gooseneck(g, X(u), -.02, Z(108), '#ffdf98', 120, '#23505c')
    for u, y, c, c2 in ((519.5, 144, '#d8502e', '#f0e8d4'), (521, 158, '#e8b83a', '#2f5a6a'), (519, 173, '#3a8a7a', '#f0e8d4'), (763.5, 146, '#d8502e', '#e8b83a')):
        x, z = X(u), Z(y)
        g.rod((x, -.08, z + .30), (x, -.08, z + .18), .008, rope_c(), 4)
        g.lathe([(0, -.17), (.06, -.13), (.095, -.02), (.095, .02)], x, -.12, z, paint(c, .35, .3, .4), 12)
        g.lathe([(.095, .02), (.09, .08), (.05, .15), (.02, .19), (0, .19)], x, -.12, z, paint(c2, .35, .3, .4), 12)
    if K.state != 'eli_gone_a':
        f.picture(art2d.poster('missing'), 760, 177, .40, .56, .03, fade=.1)
    f.done()

    # gable, roof and the pipe that says the chowder is on
    g = G('shop roof')
    x0, x1, xm, ze, zp = X(508), X(774), X(640), Z(108), Z(58)
    a0, a1 = X(514), X(768)
    zt = Z(106)
    g.poly([(a0, 0, zt), (a1, 0, zt), (xm, 0, zp - .10)], WALL)
    sh = brick('#5a5254', '#4a464c', '#2e2c34', w=.42, h=.2, grime=.8, bump=.8, tone=.3)
    dd = 2.9
    for xa, sd in ((x0, -1), (x1, 1)):
        g.poly([(xa, -.30, ze), (xm, -.30, zp), (xm, dd, zp), (xa, dd, ze)][::sd], sh)
        g.poly([(xa, -.30, ze - .10), (xm, -.30, zp - .10), (xm, dd, zp - .10), (xa, dd, ze - .10)][::-sd], WHITE)
        wt._bar(g, xa, ze - .06, xm, zp - .06, .20, -.36, -.30, WHITE)
    g.tube([(xm, -.34, zp + .02), (xm, dd, zp + .02)], .06, WHITE, 7)
    g.lathe([(.02, 0), (.09, .1), (.05, .26), (0, .5)], xm, -.33, zp + .02, WHITE, 10)
    # a round window: somebody upstairs is drying socks
    zr = Z(86)
    g.lathe([(.40, 0), (0, 0)], xm, -.02, zr, emit('#ffc860', 1.8, 1.7), 26, 'y')
    g.ring(xm, 0, zr, .38, .50, -.07, .0, WHITE, 28)
    g.box(xm - .02, xm + .02, -.06, -.03, zr - .39, zr + .39, WHITE)
    g.box(xm - .39, xm + .39, -.06, -.03, zr - .02, zr + .02, WHITE)
    for a, b in ((-.22, '#8a3a2e'), (.16, '#8a3a2e')):
        g.box(xm + a - .05, xm + a + .05, -.028, -.024, zr - .20, zr - .02, flat(b))
        g.box(xm + a - .12, xm + a + .05, -.028, -.024, zr - .24, zr - .17, flat(b))
    wk.flue(K, g, 566, 78, d=1.0, h=1.75, r=.13, smoke=1.0, cap='cone')
    wt.gull(g, X(704), .3, Z(83, .3), pose='look')
    # a patch of blue tarpaulin with bricks on it
    q = lambda t, d, up=.025: (xm + (x1 - xm) * t, d, zp + (ze - zp) * t + up)
    g.poly([q(.52, .2), q(.86, .25), q(.84, 1.7), q(.50, 1.6)], cloth('#2f6a94'))
    g.build()
    bench(K)


def rope_c():
    return flat('#c0a470', .9)


def bench(K):
    """the strip under the windows of the shop"""
    g = G('shop things')
    r = random.Random(8)
    for i, u in enumerate((536, 553, 545)):                                  # lobster pots
        x, z, d = X(u), 0. if i < 2 else .40, -.32
        m = wood('#9a7a50', .5, .8, .7)
        for a in (-.26, 0., .26):
            g.tube([(x + a, d - .15, z), (x + a, d - .15, z + .20), (x + a, d - .08, z + .34), (x + a, d + .08, z + .34), (x + a, d + .15, z + .20), (x + a, d + .15, z)], .013, m, 5)
        for b, c in ((-.155, .02), (-.155, .12), (-.155, .22), (-.10, .325), (.0, .355), (.10, .325)):
            g.box(x - .30, x + .30, d + b - .012, d + b + .012, z + c - .015, z + c + .015, m)
        g.box(x - .27, x + .27, d + .10, d + .12, z, z + .32, flat('#1c2424', .95))
    wt.rope_coil(g, X(573), -.30, 0, .20, 4)
    x = X(596)                                                               # ice chest with a rusted lid
    g.box(x - .42, x + .42, -.52, -.06, .04, .50, paint('#c8d4d0', .35, .5, .6, under='#8a4a30'))
    g.box(x - .44, x + .44, -.54, -.04, .50, .58, paint('#a84a34', .4, .6, .6, under='#6a3a28'))
    text('ICE', x, .16, .24, paint('#2f6a8a', .4, .3, .3), SLAB, y=-.526, ext=.002, bev=0, name='text sharp flat')
    for i, (a, c) in enumerate(((688, '#5a7a8a'), (704, '#a8683a'), (697, '#6a7a4a'))):       # fish boxes
        wt.fish_box(g, X(a), -.34, 0 if i < 2 else .25, c=c, fish=False)
    g.lathe([(.14, 0), (.17, .30), (.18, .31)], X(722), -.3, 0, galv(), 16)
    wt.gull(g, X(704), -.33, .24, flip=True, pose='sleep')
    for i in range(4):                                                       # rods lean where the shutters fold
        a = X(757 + i * 2.6)
        g.tube([(a, -.24, 0), (a + .02, -.10, 1.5), (a + .05 + .03 * i, -.05, 2.6 + .1 * i)], [.018, .012, .004], wood(('#8a5a34', '#c8a060', '#4a3a34', '#a8482e')[i], .5, .3, .3), 5)
    g.build()
    st.floor(K, wood('#8a8068', .5, .8, .9), 618, 662, 214, 219, z=.05, name='door step')
    st.sandwich(K, 676, 217.5, note((('CHOWDER', SLAB, 60, 44, '#f4e4b0'), ('YES', SLAB, 76, 112, '#f4e4b0'), ('CREDIT', SLAB, 50, 176, '#e0a890'), ('MAYBE', HAND, 54, 226, '#e0a890')), '#26363a', 190, 264), w=.52, h=.86)


# ================================================================================================= the flood wall, x 780..1300
def gate(K, i, u, c, label):
    wt.flood_gate(K, u, 100, h=3.55, c=c, label=label, name=f'jets{i}')
    g, x = G(f'hoist{i}'), X(u)
    S_, H = wk.struct('#4a5a5a'), 5.45
    # headgear on the crest: two posts, a beam, a gear wheel as big as a door, chains down to the plate
    for sd in (-1, 1):
        q = x + sd * 1.95
        g.box(q - .14, q + .14, .05, .35, H, H + 1.62, S_)
        wk.links(g, [(x + sd * 1.25, -.24, 3.6), (x + sd * 1.25, -.24, H + 1.15)], .055, steel())
        g.box(x + sd * 1.25 - .10, x + sd * 1.25 + .10, -.38, .0, 3.42, 3.62, S_)
        g.lathe([(.20, -.08), (.20, .08), (0, .09)], x + sd * 1.25, -.24, H + 1.2, paint('#c89a34', .4, .5, .5), 18, 'y')
        g.tube([(q, .2, H + .1), (x + sd * 1.1, .2, H + 1.5)], .05, S_, 6)
    g.box(x - 2.2, x + 2.2, .02, .40, H + 1.52, H + 1.76, S_)
    g.box(x - 2.2, x + 2.2, .0, .02, H + 1.55, H + 1.73, wk.hazard(pitch=.34))
    zc, rr, gm = H + .86, .60, paint('#b0533c', .4, .5, .6, under=wk.RUSTY)
    g.rod((x - 1.95, -.24, H + 1.2), (x + 1.95, -.24, H + 1.2), .035, steel(), 8)
    g.lathe([(rr, -.05), (rr, .05), (rr * .84, .05), (rr * .84, -.05), (rr, -.05)], x + .25, -.10, zc, gm, 36, 'y')
    for k in range(30):
        a = 2 * math.pi * k / 30
        g.slab([(x + .25 + rr * .99 * math.cos(a + b) * w, zc + rr * .99 * math.sin(a + b) * w) for b, w in ((-.05, 1), (-.03, 1.10), (.03, 1.10), (.05, 1))], -.14, -.06, gm)
    for k in range(5):
        a = 2 * math.pi * k / 5 + .3 * i
        g.rod((x + .25, -.10, zc), (x + .25 + rr * .88 * math.cos(a), -.10, zc + rr * .88 * math.sin(a)), .045, gm, 6)
    g.lathe([(.11, .05), (.11, -.12), (0, -.13)], x + .25, -.10, zc, steel(), 14, 'y')
    g.box(x - 1.15, x - .50, -.22, .32, H + .02, H + .74, paint('#4f7a70', .4, .4, .6))      # motor house
    for k in range(4):
        g.box(x - 1.08, x - .57, -.235, -.22, H + .16 + k * .12, H + .22 + k * .12, flat('#22302e'))
    g.build()
    wk.beacon(K, f'warn{i}', u - 24, SY(H + 1.77, .2), d=.2, color='#ffa030', mode='turn', power=22, r=.10)
    for sd in (0,):
        g = G('keep clear')
        pl(g, note((('FLOOD GATE', CAPS, 54, 40, INK), ('KEEP CLEAR', SLAB, 46, 94, INK)), '#e8b838', 260, 132, border=INK), u, 104, 1.30, .66, -.02)
        g.build()


def flood_wall(K):
    wt.flood_wall(K, 780, 1300, h=(214 - WALLTOP) / 26.63, c='#8d9491', wet=.55)
    gate(K, 1, 868, '#4d7a86', 'GATE 1')
    gate(K, 2, 1052, '#c8963a', 'GATE 2')
    g = G('wall things')
    # the crack, its history of repairs, and the cork
    pts = [(949, 78), (945, 92), (952, 104), (947, 118), (955, 134), (949, 150), (953, 163)]
    for a, b in zip(pts, pts[1:]):
        g.tube([(X(a[0]), -.004, Z(a[1])), (X(b[0]), -.004, Z(b[1]))], .022, flat('#1c2424', .5), 5)
    for y, a, c in ((90, .18, '#a88a5c'), (112, -.14, '#8f7a58')):
        x, z = X(949), Z(y)
        g.slab([(x - .52, z - .10 - a * .5), (x + .52, z - .10 + a * .5), (x + .52, z + .10 + a * .5), (x - .52, z + .10 - a * .5)], -.06, -.012, wood(c, .6, .8, .9))
        for sd in (-.40, .40):
            g.lathe([(.03, 0), (.025, -.02), (0, -.022)], x + sd, -.06, z + a * sd, steel(), 8, 'y')
    x, z = X(952), Z(165)
    g.lathe([(.20, 0), (.20, -.03), (.12, -.05)], x, 0, z, concrete('#6a7270', .9, 0), 18, 'y')
    g.lathe([(.12, -.02), (.14, -.20), (0, -.21)], x, 0, z, flat('#d8a868', .8), 16, 'y')
    K.add_ambient('drip', 952, 170, rate=.6)
    pl(g, cork_sign(), 950, 143, 1.16, .61, -.0, 0.)
    card(art2d.stain(3, 'moss'), x + .05, Z(192), .8, 1.3, y=-.014)
    # old high water: a line with small shells
    r = random.Random(5)
    for _ in range(90):
        u = r.uniform(782, 1298)
        if not (812 < u < 924 or 996 < u < 1108):
            g.ball(X(u), -.01, Z(r.gauss(120, 1.6)), r.uniform(.015, .035), flat(r.choice(('#3a4a52', '#5a6a6a', '#c8c4b0')), .5), 6)
    # the river authority, cast in concrete with its three waves
    x0, x1, m = X(1132), X(1278), concrete('#a3aaa4', .7, 0, .2, wet=.4)
    g.box(x0, x1, -.05, 0, Z(114), Z(83), m)
    for a, b, y0, y1 in ((1132, 1278, 82, 84.5), (1132, 1278, 112.5, 115), (1132, 1134.5, 82, 115), (1275.5, 1278, 82, 115)):
        g.box(X(a), X(b), -.12, -.02, Z(y1), Z(y0), m)
    g.box(X(1134.5), X(1275.5), -.056, -.05, Z(112.5), Z(84.5), concrete('#4f6264', .5, 0, .1, wet=.4))
    ink = paint('#e6e4d2', .55, .10, .20, under='#9aa49c')
    text('BELLWETHER', X(1205), Z(94.6), .34, ink, SLAB, y=-.056, ext=.05, bev=.004, width=3.5, name='text sharp')
    text('RIVER AUTHORITY', X(1205), Z(106.6), .22, ink, SLAB, y=-.056, ext=.045, bev=.003, width=3.9, name='text sharp')
    # somebody with a roller and a sense of proportion
    card(sea_line(), X(1213), Z(130), 4.6, .70, y=-.012, name='card sharp')
    # control box with its door open; the handle is worn by one hand
    x = X(1152)
    BX = paint('#5a7a72', .4, .4, .6, under=wk.RUSTY)
    g.box(x - .42, x + .42, -.34, 0, .55, 1.85, BX, front=flat('#26302e'))
    g.box(x - .36, x + .36, -.352, -.342, .62, 1.78, flat('#2c3836', .6))
    for k in range(3):
        g.box(x - .28 + k * .22, x - .14 + k * .22, -.40, -.352, 1.05, 1.28, flat(('#c8402e', '#d8a83a', '#3a8a5a')[k], .4))
        g.lathe([(.05, 0), (.05, -.02), (0, -.022)], x - .21 + k * .22, -.355, 1.55, flat('#e8e0c8', .4), 12, 'y')
    n0 = len(g.v)
    g.box(x + .42, x + 1.20, -.36, -.32, .55, 1.85, BX)
    g.turn(-1.05, x + .42, -.34, n0)
    g.tube([(x, -.1, .55), (x, -.1, 0)], .05, galv(), 8)
    g.tube([(x - .2, -.06, 1.85), (x - .2, -.06, 5.0)], .03, galv(), 7)
    pl(g, note((('GATES STICK', CAPS, 56, 40, INK), ('ASK NICELY', HAND, 44, 98, RED)), '#e8dfc4', 240, 138), 1125, 152, .84, .48)
    wt.lifebuoy(K, 1258, sign='FOR PEOPLE')
    # fence along the crest
    for u in list(range(786, 812, 12)) + list(range(930, 992, 15)) + list(range(1120, 1300, 15)):
        g.tube([(X(u), .3, 5.4), (X(u), .3, 6.3)], .022, wk.struct('#5a6a68'), 6)
    for a, b in ((786, 806), (930, 990), (1120, 1296)):
        for z in (5.9, 6.3):
            g.tube([(X(a), .3, z), (X(b), .3, z)], .022, wk.struct('#5a6a68'), 6)
    wk.ladder(g, 792, 76, None, color='#8a7a3c')
    g.build()
    wt.storm_mast(K, 982, y=217, h=8.0, power=22)
    # the sea behind it, and who is up there
    wt.wave_break(K, 1290, 74, 84, 72, name='wave1', wait=(3., 8.), d=.75)
    K.wz = 2.9
    wt.tug(K, 1178, 88, label='ROSALIND', c='#26343c', house='#d8a850', L=6., k=.66, lit=True, smoke=True, name='tug', how='rock')
    del K.wz
    # paper boats, folded from notices, on what the gates let through
    for i, (u, y, s, a) in enumerate(((940, 217, 1., 8), (958, 215.4, .85, 5), (975, 217.6, 1.05, 7), (1122, 216.4, .95, 6))):
        with grab() as o:
            q, x, d, w = G(f'paper boat{i}'), X(u), D(y), .30 * s
            P1, P2 = flat('#f0ecdc', .8), flat('#c8ccc8', .8)
            q.poly([(x - w, d, .17 * s), (x - w * .55, d - .08, .01), (x + w * .55, d - .08, .01), (x + w, d, .17 * s), (x, d - .10, .11 * s)], P1)
            q.poly([(x - w * .5, d - .04, .12 * s), (x + w * .5, d - .04, .12 * s), (x, d + .02, .42 * s)], P2)
            q.box(x - w * .4, x + w * .3, d - .098, d - .09, .055, .075, flat('#b03a2c'))
            q.build()
        K.sprite(f'boat{i}', 'drift', u, y, o, to=[a, 0], period=15 + 4 * i, bob=[.5, 2.6 + .4 * i, 3.])


# ================================================================================================= the containers, x 1300..1920
def bow(K):
    """a ship looks into the street between the stacks"""
    g = G('ship bow')
    top, foot, d0 = Z(-6, 4.), .3, 4.
    HU, RD = paint('#34444e', .5, .5, .8, under='#8a4a30'), paint('#8a3c30', .5, .5, .8, under='#6a3a28')
    x = X(1602)
    for z0, z1, m in ((foot, 2.7, RD), (2.7, top, HU)):
        for sd in (-1, 1):
            def fn(a, v, sd=sd, z0=z0, z1=z1):
                z = z0 + (z1 - z0) * v
                q = (z - foot) / (top - foot)
                w = 1.0 + 3.4 * q ** 1.3
                return (x + sd * w * a ** .8, d0 + .9 - 1.5 * q + 5. * a * a, z)
            g.sheet((lambda a, v, fn=fn: fn(1 - a, v)) if sd < 0 else fn, 14, 10, m)
    st_ = lambda q: (x, d0 + .86 - 1.5 * q, foot + (top - foot) * q)
    g.tube([st_(q) for q in (0, .3, .6, 1.)], .07, HU, 8)
    for sd in (-1, 1):                                                       # hawse pipes: it looks a little worried
        q = .66
        z = foot + (top - foot) * q
        a, b = x + sd * .85, d0 + .9 - 1.5 * q + .30
        g.lathe([(.34, 0), (.34, -.12), (.22, -.14), (.22, .1), (0, .1)], a, b, z, HU, 20, 'y')
        g.lathe([(.21, -.02), (0, -.02)], a, b, z, flat('#12181c'), 16, 'y')
        A = wk.struct('#5a5450')
        g.box(a - .05, a + .05, b - .24, b - .16, z - .95, z - .05, A)
        g.tube([(a - .34, b - .2, z - .62), (a - .20, b - .2, z - .92), (a, b - .2, z - 1.0), (a + .20, b - .2, z - .92), (a + .34, b - .2, z - .62)], [.02, .06, .08, .06, .02], A, 8)
        text(('PATI', 'ENCE')[sd > 0], x + sd * 1.02, foot + (top - foot) * .86, .42, paint('#e8e2d0', .5, .4, .5), CAPS, y=d0 - .62, ext=.004, bev=0, width=1.35, name='text sharp', rot=-sd * .05)
    for k in range(6):
        text(str(16 - 2 * k), x + .42, 2.8 - k * .38 + .5, .22, flat('#d8d4c4'), CAPS, y=d0 + .30, ext=.002, bev=0, name='text sharp flat')
    for sd in (-1, 1):
        g.tube([(x + sd * 4.4 * a ** .8, d0 - .62 + 5. * a * a, top + .03) for a in (0, .1, .25, .4, .6, .8, 1.)], .07, paint('#c8b890', .5, .4, .5), 6)
    g.build()


def den(K, g, u, z):
    """top floor: the watchman's place. He has the best view in the port and no stairs"""
    wk.container(g, u, 0, z, line='MARIGOLD', view='end', ajar=112, fill='home', lit=70)
    x, zt = X(u), z + 2.59
    g.tube([(x + .8, 1.0, zt), (x + .8, 1.0, zt + .5)], .06, galv(), 8)
    g.lathe([(.13, 0), (.02, .12), (0, .12)], x + .8, 1.0, zt + .5, galv(), 10)
    living('watchman', 'townd', X(u - 2), 1.75, z + .15, anim='talk', n=4, fps=3., dress=3, clip=(u - 26, u + 26, SY(zt, 0) + 3, SY(z, 0) - 4), wait=[4., 11.])
    K.add_ambient('smoke', U(x + .8), SY(zt + .6, 1.), rate=.8)
    K.glow(u, SY(z + 1.3, 0), 34, '#ffc070', .18)


# ------------------------------------------------------------------------------------------------- NO. 1, TOP FLOOR, x 1384..1552
NAME = (-.91, 1.93, .78)                                                            # the shipping line's name on the lower box: small and high, the rest of the wall belongs to the family


@contextlib.contextmanager
def own(K, seed):
    """a part with its own dice, so that everything after it comes out the same whether it is built or not"""
    s = K.rng.getstate()
    K.rng.seed(seed)
    try:
        yield
    finally:
        K.rng.setstate(s)


@art2d.cached
def coloured_in(name='GREYLINE', k=2):
    """the letters of the shipping line as a child has filled them with chalk; lies exactly over works._mark. The last ones are still to do"""
    src = Image.open(wk._mark('tri', name)).convert('RGBA')
    f, r = art2d.font('BowlbyOne-Regular.ttf', 150), random.Random(3)
    x0 = 230 - ImageDraw.Draw(Image.new('L', (8, 8))).textbbox((0, 0), name, font=f)[0]
    out = Image.new('RGBA', src.size, (0, 0, 0, 0))
    for i, c in enumerate(('#ff7a9a', '#ffd23c', '#58c8f0', '#7ada7a', '#ff9a4a', '#c79af0')):
        a, b = x0 + f.getlength(name[:i]), x0 + f.getlength(name[:i + 1])
        if i == 5:
            b = a + (b - a) * 2
        m = Image.new('L', src.size, 0)
        d, y, side, pts = ImageDraw.Draw(m), 14., 0, []
        end = src.height * (.98 if i < 4 else .60 if i == 4 else .0)
        while y < end:                                                               # one long scribble, to and fro
            pts.append(((a - 6 if side else b + 6) + r.uniform(-5, 5), y + (0 if side else -17)))
            y, side = y + r.uniform(6.5, 9.), 1 - side
        if len(pts) > 1:
            d.line(pts, fill=255, width=11, joint='curve')
        box = Image.new('L', src.size, 0)
        ImageDraw.Draw(box).rectangle((a + 1, 0, b - 2, src.height), fill=255)
        m = ImageChops.multiply(ImageChops.multiply(m, src.getchannel('A').filter(ImageFilter.MaxFilter(7))), box)
        q = Image.new('RGBA', src.size, c)
        q.putalpha(m)
        out.alpha_composite(q)
    return out


@art2d.cached
def chalk_front(w=700, h=330, v=1):
    """what a child has drawn on the steel, as high as it can reach: a house front (door with a round window, window with curtains and geraniums),
    the four who live here, a sun, grass. 250 dots are one metre"""
    im, r = Image.new('RGBA', (w, h), (0, 0, 0, 0)), random.Random(8)
    WH, RED_, YE, BL, GR, PK = '#f4f2ea', '#f0625a', '#ffd84a', '#7ac8f0', '#8ad67a', '#ff9ac0'

    def stroke(pts, c=WH, k=8, wob=2.2):
        """a line that was drawn slowly, tongue between the teeth"""
        m = Image.new('L', (w, h), 0)
        q = []
        for (a, b), (e, f) in zip(pts, pts[1:]):
            n = max(1, int(math.hypot(e - a, f - b) / 16))
            q += [(a + (e - a) * i / n + r.gauss(0, wob * .5), b + (f - b) * i / n + r.gauss(0, wob * .5)) for i in range(n)]
        q.append(pts[-1])
        d = ImageDraw.Draw(m)
        d.line(q, fill=255, width=k, joint='curve')
        for a, b in (q[0], q[-1]):
            d.ellipse((a - k / 2, b - k / 2, a + k / 2, b + k / 2), fill=255)
        L = Image.new('RGBA', (w, h), c)
        L.putalpha(m)
        im.alpha_composite(L)

    def scribble(x0, y0, x1, y1, c, step=9, k=7):
        """fills a rectangle to and fro"""
        y, side, q = y0, 0, []
        while y < y1:
            q.append(((x0 if side else x1) + r.uniform(-4, 4), min(y1, max(y0, y + (0 if side else -8)))))
            y, side = y + step * r.uniform(.8, 1.2), 1 - side
        stroke(q, c, k, 1.)
    ring = lambda x, y, a, b=None, n=16: [(x + a * math.cos(i * 6.283 / n), y + (b or a) * math.sin(i * 6.283 / n)) for i in range(n + 1)]
    H0 = h - 14
    # grass from end to end
    for x in range(8, w - 8, 13):
        stroke([(x, H0 + 8), (x + r.uniform(-7, 7), H0 - r.uniform(6, 24))], GR, 6, .5)
    # the door
    a, b, t = 296, 456, 26
    scribble(a + 10, t + 12, b - 10, H0 - 2, RED_, 10, 9)
    stroke([(a, H0), (a, t), (b, t), (b, H0)], WH, 11)
    stroke([(a - 14, H0 + 2), (b + 14, H0 + 2)], WH, 11)
    d = ImageDraw.Draw(im)
    cx = (a + b) / 2
    d.ellipse((cx - 38, t + 32, cx + 38, t + 108), fill=BL)
    stroke(ring(cx, t + 70, 38), WH, 9)
    stroke([(cx, t + 34), (cx, t + 106)], WH, 6)
    stroke([(cx - 36, t + 70), (cx + 36, t + 70)], WH, 6)
    d = ImageDraw.Draw(im)
    d.ellipse((b - 40, 176, b - 18, 198), fill=YE)
    stroke([(cx - 24, 190), (cx, 166), (cx, 240)], YE, 13, .8)
    stroke([(cx - 20, 242), (cx + 20, 242)], YE, 12, .8)
    # the window, its curtains, its geraniums
    a, b, t, e = 552, 682, 96, 212
    d.rectangle((a, t, b, e), fill='#ffe9a0')
    for sd in (0, 1):
        q = [(a, t), (a + 46, t), (a + 10, e)] if sd == 0 else [(b, t), (b - 46, t), (b - 10, e)]
        d.polygon(q, fill=PK)
    stroke([(a, t), (b, t), (b, e), (a, e), (a, t)], WH, 9)
    stroke([((a + b) / 2, t), ((a + b) / 2, e)], WH, 6)
    stroke([(a - 10, e + 12), (b + 10, e + 12)], WH, 9)
    for i in range(5):
        x = a + 12 + i * 27
        stroke([(x, e + 8), (x + r.uniform(-4, 4), e - 18)], GR, 6, .5)
        d = ImageDraw.Draw(im)
        d.ellipse((x - 11, e - 34, x + 11, e - 12), fill=RED_)
    # the four who live here: mother, father, somebody very big between them, and the cat
    def body(x, top, c, k, skirt):
        hd = 21 * k
        y1 = top + 2 * hd
        hip = H0 - (H0 - y1) * (.30 if skirt else .44)
        if skirt:
            dd = ImageDraw.Draw(im)
            dd.polygon([(x, y1), (x + 30 * k, hip), (x - 30 * k, hip)], fill=c)
        stroke([(x, y1), (x, hip)], c, 10)
        for sd in (-1, 1):
            stroke([(x, y1 + 16 * k), (x + sd * 34 * k, y1 + 40 * k)], c, 8)
            stroke([(x + sd * 6, hip), (x + sd * 15 * k, H0)], c, 8)
        dd = ImageDraw.Draw(im)
        dd.ellipse((x - hd, top, x + hd, top + 2 * hd), fill=WH)
        for sd in (-1, 1):
            dd.ellipse((x + sd * 8 * k - 3, top + hd * .72, x + sd * 8 * k + 3, top + hd * .72 + 7), fill='#2a3440')
        dd.arc((x - 10 * k, top + hd * .7, x + 10 * k, top + hd * 1.5), 20, 160, fill='#2a3440', width=4)
    body(48, 118, PK, 1.0, True)
    body(206, 106, BL, 1.03, False)
    body(128, 156, YE, .92, True)
    x, y = 262, H0 - 34                                                              # the cat is orange and has five legs
    d = ImageDraw.Draw(im)
    d.ellipse((x - 26, y - 14, x + 18, y + 14), fill='#ff9a3c')
    d.ellipse((x + 4, y - 32, x + 32, y - 4), fill='#ff9a3c')
    for sd in (0, 1):
        d.polygon([(x + 6 + sd * 14, y - 26), (x + 8 + sd * 18, y - 44), (x + 18 + sd * 13, y - 28)], fill='#ff9a3c')
    for q in (-20, -11, -2, 6, 13):
        stroke([(x + q, y + 6), (x + q, H0)], '#ff9a3c', 5, .5)
    stroke([(x - 24, y - 4), (x - 38, y - 26), (x - 30, y - 44)], '#ff9a3c', 6, .5)
    d = ImageDraw.Draw(im)
    d.text((116, 74), 'US', font=art2d.font(HAND, 70), fill=WH, anchor='mm')
    # a sun (the corner belongs to somebody's notice)
    d.ellipse((204, 18, 252, 66), fill=YE)
    for i in range(9):
        q = .3 + i * .698
        stroke([(228 + 33 * math.cos(q), 42 + 33 * math.sin(q)), (228 + 47 * math.cos(q), 42 + 47 * math.sin(q))], YE, 6, .3)
    # RING, and where
    d.text((620, 46), 'RING', font=art2d.font(HAND, 54), fill=WH, anchor='mm')
    stroke([(548, 40), (532, 40), (520, 50)], WH, 7, .5)
    stroke([(537, 56), (519, 54), (523, 36)], WH, 7, .5)
    im.putalpha(art2d._rough(im.getchannel('A'), 'us', 3, 30, 120).point(lambda q: int(q * .93)))
    return im


@art2d.cached
def wallpaper(w=520, h=560):
    """roses in stripes: the roll was left over from the last apartment"""
    im, r = Image.new('RGBA', (w, h), '#e8d8b4'), random.Random(4)
    d = ImageDraw.Draw(im)
    for x in range(0, w, 52):
        d.rectangle((x, 0, x + 25, h), fill='#dcc39a')
    for i in range(10):
        for j in range(12):
            x, y = 26 + i * 52 + 13, 20 + j * 50 + (25 if i % 2 else 0)
            for q in range(5):
                a = q * 1.257 + i
                d.ellipse((x + 7 * math.cos(a) - 6, y + 7 * math.sin(a) - 6, x + 7 * math.cos(a) + 6, y + 7 * math.sin(a) + 6), fill='#c8605a')
            d.ellipse((x - 4, y - 4, x + 4, y + 4), fill='#f0c8a0')
            d.ellipse((x + 10, y + 8, x + 22, y + 16), fill='#7a9a5a')
    return im


@art2d.cached
def paper_window(w=300, h=250):
    """the box has no window on this side, so somebody has painted one: sea, sail, no Greyline"""
    im = Image.new('RGBA', (w, h), '#8ad0ee')
    d = ImageDraw.Draw(im)
    d.rectangle((0, h * .56, w, h), fill='#3a86b4')
    d.ellipse((190, 26, 246, 82), fill='#ffd84a')
    d.polygon([(110, 60), (110, 140), (62, 140)], fill='#ffffff')
    d.polygon([(118, 74), (118, 140), (152, 140)], fill='#f0625a')
    d.polygon([(56, 148), (160, 148), (142, 170), (74, 170)], fill='#8a4a2c')
    for i in range(6):
        d.arc((20 + i * 44, 186 + 10 * (i % 2), 60 + i * 44, 206 + 10 * (i % 2)), 200, 340, fill='#d8f0f8', width=5)
    d.rectangle((0, 0, w - 1, h - 1), outline='#f4ecd8', width=16)
    d.rectangle((w / 2 - 6, 0, w / 2 + 6, h), fill='#f4ecd8')
    return im


@art2d.cached
def cat_drawing(s=160):
    """a portrait of the cat, in crayon"""
    im = Image.new('RGBA', (s, s), '#f6f0de')
    d = ImageDraw.Draw(im)
    d.polygon([(30, 74), (36, 18), (76, 50)], fill='#e8802c')
    d.polygon([(130, 74), (124, 18), (84, 50)], fill='#e8802c')
    d.ellipse((26, 40, 134, 140), fill='#f0923a')
    for x in (58, 102):
        d.ellipse((x - 11, 74, x + 11, 98), fill='#2a3440')
    d.line([(66, 116), (80, 108), (94, 116)], fill='#2a3440', width=7)
    return im


def family(K, u, z):
    """the box above is an apartment: wallpaper, a painted window, a colander for a lampshade, geraniums, and two who look out"""
    g, x, d = G('top floor'), X(u), .02
    x0, x1, f, b = x - 1.07, x + 1.07, z + .152, d + 2.3
    card(wallpaper(), x, f + 1.16, 2.14, 2.32, y=b - .012, name='card')
    card(paper_window(), x + .06, f + 1.10, .66, .55, y=b - .03, name='card sharp')
    for sd in (-1, 1):                                                               # with real curtains
        curtain(g, x + .06 + sd * .36 - .09, x + .06 + sd * .36 + .09, f + .76, f + 1.46, b - .07, cloth('#c8463c'), 2, .03)
    g.rod((x - .46, b - .08, f + 1.47), (x + .58, b - .08, f + 1.47), .014, brass(), 6)
    # a bed along the back wall, under all the blankets they had
    g.box(x0 + .03, x0 + 1.18, b - .80, b - .05, f, f + .30, wood('#8a5a34'))
    g.box(x0 + .05, x0 + 1.16, b - .82, b - .06, f + .30, f + .42, cloth('#e8e0cc'))
    g.sheet(lambda a, v: (x0 + .36 + .82 * a, b - .84 + .78 * v, f + .44 + .035 * math.sin(a * 8 + v * 3)), 12, 5, patchwork(size=.19, grime=.15))
    g.sheet(lambda a, v: (x0 + .36 + .82 * a, b - .845 - .01 * math.sin(a * 26), f + .45 - .30 * v), 12, 2, patchwork(size=.19, grime=.15))
    g.ball(x0 + .20, b - .44, f + .50, .17, cloth('#f0ead8'), 10, rz=.075, ry=.24)
    # chest with the radio on it, a photograph
    g.box(x + .42, x1 - .02, b - .48, b - .04, f, f + .62, wood('#6a4a34'))
    for k in (0, 1):
        g.box(x + .46, x1 - .06, b - .495, b - .48, f + .06 + k * .28, f + .30 + k * .28, wood('#7f5a3c'))
        g.ball(x + .73, b - .505, f + .18 + k * .28, .020, brass(), 7)
    st.boombox(g, x + .74, b - .30, f + .62, '#c8463a')
    card(cat_drawing(), x + .84, f + 1.24, .32, .32, y=b - .03, rot=.06, name='card sharp')
    # a rug braided from rags
    for i, (q, c) in enumerate(((.56, '#a8433c'), (.46, '#e0c080'), (.36, '#3f7f8a'), (.25, '#e0c080'), (.14, '#a8433c'))):
        g.lathe([(0, .004 + i * .004), (q, .003 + i * .004)], x + .05, d + .92, f, cloth(c), 26)
    # curtain instead of a door, drawn back; a colander that has been promoted
    curtain(g, x0 + .01, x0 + .27, f + .01, f + 2.30, d + .13, cloth('#d88a24'), 3, .045)
    g.rod((x0, d + .13, f + 2.27), (x1, d + .13, f + 2.27), .014, brass(), 6)
    lx, ly, lz = x + .52, d + .62, f + 1.92
    g.rod((lx, ly, lz + .16), (lx, ly, f + 2.40), .007, rubber(), 5)
    g.lathe([(.04, .15), (.11, .12), (.17, .02), (.175, 0), (.165, 0), (.10, .10), (0, .12)], lx, ly, lz, metal('#b8c0c0', .3, .05, .2), 18)
    g.ball(lx, ly, lz + .01, .055, emit('#ffd890', 16, 3.4), 10)
    geo.light('POINT', (lx, ly - .10, lz - .16), 62, '#ffc88a', .09)
    geo.light('POINT', (x - .3, d + 1.45, f + 1.7), 26, '#ffc88a', .20)
    # geraniums on the outside, and a boat that will be next
    bx0, bx1 = x + .30, x1 + .02
    g.box(bx0, bx1, d - .30, d - .05, z - .02, z + .20, wood('#c8c0a8', .7, .6, .5))
    for a in (bx0 + .10, bx1 - .10):
        g.box(a - .02, a + .02, d - .28, d, z - .06, z - .02, iron())
    for i in range(5):
        a = bx0 + .09 + i * .155
        g.leaves(a, d - .18, z + .19, .10, .14, leaf('#3f8a4a', '#6ab05a'), 16, .085)
        for j in range(3):
            g.ball(a + (j - 1) * .055, d - .24 - .02 * (j % 2), z + .36 + .05 * (j % 2), .042, flat(('#e8483a', '#f06a5a', '#e8483a')[(i + j) % 3], .7), 7)
    q = x - .20
    P1, P2 = flat('#f4f0e0', .8), flat('#cfd2cc', .8)
    g.poly([(q - .19, d + .02, f + .12), (q - .10, d - .05, f + .005), (q + .10, d - .05, f + .005), (q + .19, d + .02, f + .12), (q, d - .06, f + .07)], P1)
    g.poly([(q - .10, d + .01, f + .08), (q + .10, d + .01, f + .08), (q, d + .06, f + .28)], P2)
    g.build()
    yt, yb = SY(z + 2.46, 0) + 1, SY(z + .15, 0) - 1
    living('father', 'townb', X(u - 13), d + 1.05, f, anim='talk', n=4, fps=3., dress=5, flip=False, clip=(u - 27, u - 1, yt, yb), wait=[5., 12.])
    living('child', 'towna', X(u + 17), d + .42, f + .02, anim='victory', n=4, fps=4., k=.60, dress=4, flip=True, clip=(u + 7, u + 28, yt + 10, yb), wait=[3., 9.])
    K.glow(u, SY(z + 1.4, 0), 36, '#ffc88a', .18)


def doorstep(K):
    """the wall of the lower box, as far up as a child can reach, and the way upstairs"""
    H = 2.6
    g = G('doorstep')
    name = wk._mark('tri', 'GREYLINE')
    iw, ih = Image.open(name).size
    h = min(1.02, (6.06 - 1.3) / iw * ih) * NAME[2]
    card(coloured_in(), X(1466) + NAME[0], NAME[1], h * iw / ih, h, y=.0045, name='card sharp')
    card(chalk_front(), X(1388) + 1.4, .165 + .66, 2.8, 1.32, y=.003, name='card sharp')
    # a real bell beside the door that is not one
    x, z = X(1388) + 1.99, 1.06
    B, I = brass(), iron()
    g.box(x - .05, x + .05, -.012, .004, z + .02, z + .20, I)
    g.tube([(x, .0, z + .16), (x, -.09, z + .19), (x, -.12, z + .13)], .016, I, 6)
    g.lathe([(.100, 0), (.092, .015), (.066, .05), (.055, .10), (.030, .125), (0, .13)], x, -.12, z, B, 18)
    g.ball(x, -.12, z - .012, .026, I, 8)
    g.wire((x, -.12, z - .02), (x + .015, -.13, z - .30), 0., .008, flat('#e8dcc0'))
    g.ball(x + .015, -.13, z - .32, .034, flat('#e0463a', .4), 9)
    # the mailbox: a post, a tunnel with a flag, a board that says how to find them
    x, y = X(1480), -.20
    W_, M = wood('#8f7a5c', .6, .8, .8), paint('#3a78a8', .35, .25, .3, coat=.2)
    g.box(x - .05, x + .05, y - .02, y + .08, 0, .98, W_)
    prof = [(x - .17, .98), (x + .17, .98)] + [(x + .17 * math.cos(a), 1.16 + .17 * math.sin(a)) for a in (i * math.pi / 10 for i in range(11))]
    g.slab(prof, y - .16, y + .16, M)
    prof = [(x - .145, 1.0), (x + .145, 1.0)] + [(x + .145 * math.cos(a), 1.16 + .145 * math.sin(a)) for a in (i * math.pi / 10 for i in range(11))]
    g.slab(prof, y - .172, y - .16, paint('#4f92c4', .35, .15, .2, coat=.2))
    g.box(x - .035, x + .035, y - .19, y - .172, 1.255, 1.285, chrome())
    text('1', x, 1.12, .17, flat('#fff6dc', .5), SLAB, y=y - .173, ext=.003, bev=0, name='text sharp')
    g.box(x + .17, x + .20, y - .06, y - .03, 1.06, 1.42, flat('#d83a30', .4))
    g.box(x + .17, x + .33, y - .06, y - .03, 1.31, 1.42, flat('#d83a30', .4))
    pl(g, note((('NO. 1', SLAB, 76, 42, INK), ('TOP FLOOR', CAPS, 66, 110, RED)), '#f0e6c8', 300, 150), 1480, SY(.70, y - .05), .80, .40, y - .05, -.03)
    # the stairs: rope, seven rungs, the barrel is the first step
    R_, y = rope_c(), -.12
    for sd in (-1, 1):
        a = X(1503) + sd * .185
        g.tube([(a, .10, H + .17), (a, -.05, H + .19), (a, y, H + .02), (a + .012, y, 2.0), (a - .010, y, 1.3), (a + .006, y, .50)], .024, R_, 6)
        g.ball(a + .006, y, .49, .045, R_, 7)
        g.ball(a, .08, H + .19, .040, I, 7)
    for i in range(8):
        z = .62 + i * .285
        g.box(X(1503) - .235, X(1503) + .235, y - .035, y + .035, z - .022, z + .022, wood(('#b08a5c', '#9a7850', '#c89a64')[i % 3], .5, .6, .5))
    g.build()


def elevator(K, u, z):
    """a basket on a line, for bread, for coal, and for somebody who does not take the ladder"""
    x, d, top = X(u), -.50, z + 2.40
    g, R_, I = G('hoist'), rope_c(), iron()
    g.box(x - .05, x + .05, d - .10, .16, top + .02, top + .12, wood('#7a5a3c', .6, .8, .8))
    g.lathe([(.10, -.030), (.075, -.012), (.075, .012), (.10, .030), (0, .030)], x, d, top - .05, steel(), 16, 'y')
    g.box(x - .012, x + .012, d - .05, d + .05, top - .06, top + .04, I)
    for sd in (-1, 1):
        g.tube([(x + sd * .075, d, top - .05), (x + sd * .070, d, .26)], .011, R_, 5)
    g.lathe([(.13, 0), (.135, .02), (.13, .22), (.12, .23), (0, .23)], x, d, 0, paint('#d8a03c', .4, .5, .6), 16)       # a can full of concrete holds it down
    g.tube([(x - .07, d, .22), (x - .05, d, .30), (x + .05, d, .30), (x + .07, d, .22)], .012, I, 5)
    g.build()
    with grab() as o:
        q, b = G('basket'), .74
        e = d - .04
        wt.basket(q, x, e, b, .28, .26, c='#3f8f9a')
        for sd in (-1, 1):
            q.tube([(x + sd * .27, e, b + .25), (x + sd * .20, e + .02, b + .60), (x, e + .03, b + .90)], .013, R_, 5)
        q.ball(x, e + .03, b + .91, .035, R_, 7)
        q.build()
        cat(K, u, b + .13, e + .02, c='#f0923a', k=1.55)
        card(note((('ELEVATOR', CAPS, 78, 40, INK),), '#f4ecd0', 300, 80), x, b + .10, .64, .17, y=e - .29, rot=-.03, name='card sharp')
    K.sprite('elevator', 'drift', u, SY(1.3, d), o, to=[0, -58], period=34, bob=[.3, 3.1, .7], z=1)


def containers(K):
    g = G('containers')
    H = 2.6
    bow(K)
    wk.container(g, 1343, 0, 0, line='RIVERLINE', view='end', ajar=104, fill='notices', lit=26)
    wk.container(g, 1466, 0, 0, line='GREYLINE', view='side', dents=1, at=NAME)
    wk.container(g, 1396, .06, H, line='MARIGOLD', view='side', dents=0)
    wk.container(g, 1518, .02, H, line='BELLWETHER', view='end', ajar=112, fill=None)
    wk.container(g, 1746, 0, 0, line='BELLWETHER', view='side', dents=2)
    wk.container(g, 1870, .04, 0, line='GREYLINE', view='end')
    wk.container(g, 1944, .10, 0, line='RIVERLINE', view='end')
    wk.container(g, 1712, .05, H, line='RIVERLINE', view='end')
    wk.container(g, 1836, .0, H, line='GREYLINE', view='side', dents=1)
    den(K, g, 1800, 2 * H)
    with own(K, 1988):
        family(K, 1518, H)
        doorstep(K)
        elevator(K, 1521.5, H)
    # the burst box: notices for the whole street
    r = random.Random(9)
    for i, (u, y, a) in enumerate(((1322, 217, .1), (1344, 218, -.12), (1333, 216, .3))):
        x, d = X(u), D(y) + .2
        g.rbox(x, d, 0 if i < 2 else .32, .46, .34, .32, a, wood('#b08a5c', .7, .9, .6))
        text('NOTICES', x, .10 if i < 2 else .42, .13, flat(INK), STEN, y=d - .20, ext=.001, bev=0, width=.38, name='text sharp flat') if i < 2 else None
    for k in range(26):
        x, d = X(1338 + r.gauss(0, 15)), D(r.uniform(214.6, 219.5))
        g.rbox(x, d, .004 + k * .0016, .17, .30, .002, r.uniform(-1.4, 1.4), flat(r.choice(('#e8e4d4', '#d8d8cc', '#f0ecdc')), .8))
    # one is stuck to the door by the rain
    card(note((('NOTICE', SLAB, 58, 34, RED), ('TO LEAVE', SLAB, 44, 86, INK), ('- - - - - -', CAPS, 40, 128, '#8a8a88'), ('- - - - -', CAPS, 40, 158, '#8a8a88')), '#ece8da', 170, 190), X(1389), Z(182), .34, .39, y=-.05, rot=-.09, name='card sharp')
    # hand cart that carried them: tyres, chocks, a lamp on the corner of the stack
    g.build()
    if K.state != 'eli_gone_b':
        card(art2d.poster('missing'), X(1542.5), Z(178), .40, .56, y=-.02, rot=-.03, fade=.08, name='card sharp')
    # the gap: chain link, and an umbrella that has given up
    g = G('gap')
    wk.fence(g, 1553, 1657, 146, 214, post=52, barb=2)
    pl(g, note((('greyline', 'BarlowCondensed-Bold.ttf', 60, 40, '#e4e6e4'), ('NO SHIPS, NO SWIMMING', CAPS, 34, 98, '#e4e6e4')), '#56616a', 260, 136), 1582, 176, .92, .48, -.10)
    wk.flood(g, 1652, 84, power=70, color='#ffdca0')
    st.boxes(g, 1562, 217, 2)
    g.tube([(X(1806), -.1, 2 * H + .5), (X(1826), -.62, 2 * H + .85)], .04, wk.struct(IRON), 7)
    g.lathe([(.09, -.03), (.09, .03), (0, .035)], X(1826), -.62, 2 * H + .82, steel(), 14, 'y')
    g.build()
    # supper: a pail on a long rope
    with grab() as o:
        q, x, d = G('pail'), X(1826), -.62
        z0, z1 = 2 * H + .75, 1.32
        q.rod((x, d, z0), (x, d, z1 + .3), .012, rope_c(), 5)
        q.wire((x - .14, d, z1), (x, d, z1 + .3), 0, .008)
        q.wire((x + .14, d, z1), (x, d, z1 + .3), 0, .008)
        q.lathe([(.11, -.26), (.15, 0), (.155, .01)], x, d, z1, paint('#4a7a9a', .35, .3, .4), 16)
        q.build()
        card(note((('CHOWDER', SLAB, 60, 36, INK), ('PLEASE', SLAB, 60, 90, RED)), '#f4ecd0', 220, 126), x + .02, z1 - .42, .66, .38, y=d - .10, rot=.05, name='card sharp')
    K.sprite('pail', 'sway', 1826, SY(z0, d), o, amp=1.5, speed=.6)
    wk.caught(K, 'paper', 1632, 158, kind='paper', d=-.06)
    wk.windsock(K, 'sock', 1896, 40, d=.4, pole=1.5, k=.8)
    wk.beacon(K, 'port', 1488, SY(2 * H, .3), d=.3, color='#ff5040', mode='blink', period=2.2, power=0)


# ================================================================================================= ground, air, front
def ground(K):
    st.pavement(K, pave=concrete('#7f8988', .7, 0, .25, wet=.62), road=asphalt('#4c5458', wet=.40, crack=.35), lowpave=concrete('#77827f', .7, 0, .2, wet=.4), kerb=stone('#8c9592', grime=.6), back=3.4)
    st.dashes(K, 299.5, None, 800, mat=st.line_paint('#b8a860', .6))
    st.dashes(K, 299.5, 1130, None, mat=st.line_paint('#b8a860', .6))
    st.words(K, 'KEEP CLEAR', 962, 300, 150, 17, color='#b8a860')
    for u in (74, 236, 520, 816, 1118, 1412, 1760):
        st.drain(K, u)
    st.manhole(K, 372, 284, steam=True)
    st.manhole(K, 1384, 322)
    for u, y, w, h, z in ((868, 233, 74, 8, .0), (1056, 232, 84, 8, .0), (180, 318, 58, 9, st.ROAD), (560, 276, 44, 7, st.ROAD), (700, 330, 56, 8, st.ROAD), (930, 272, 70, 9, st.ROAD),
                         (1230, 326, 60, 9, st.ROAD), (1460, 270, 62, 8, st.ROAD), (1640, 316, 70, 10, st.ROAD), (1846, 278, 48, 7, st.ROAD)):
        st.puddle(K, u, y, w, h, z=z, tint='#40605f', alpha=.2)
    K.puddle(0, 218, K.W, 126, .14)
    st.crack(K, [(300, 262), (330, 281), (318, 304), (352, 336)])
    st.crack(K, [(1330, 256), (1352, 284), (1398, 300)])
    st.crack(K, [(1700, 338), (1742, 306), (1770, 296)])
    for u0, u1 in ((816, 922), (1000, 1106)):
        st.kerb_color(K, u0, u1, bands=9, c='#b89a40', c2='#3a4244')
    st.litter(K, 0, 1920, 90, ('wall', 'gutter', 'gutter', 'low'))
    for u in (24, 384, 508, 776, 938, 1304, 1556, 1660, 1828):
        st.weeds(K, u, 9, 9)


def front(K):
    """dark things near the camera; all of them end at the lower edge"""
    with grab() as o:
        g = G('fg bags')
        wt.sandbags(g, 196, 290, 388, 5)
        d = D(388)
        g.rod((X(268), d - .1, .5), (X(276), d + .1, 1.9), .03, wood('#8a6a48'), 6)
        g.build()
    K.front('sandbags', [(243, 388)], o, parallax=1.25)
    with grab() as o:
        g = G('fg barrier')
        x, d = X(790), D(392)
        g.box(x - 1.1, x + 1.1, d - .05, d + .02, .62, 1.12, paint('#d8d0bc', .5, .4, .5))
        for k in range(5):
            a = x - 1.06 + k * .44
            g.poly([(a, d - .056, .63), (a + .2, d - .056, .63), (a + .32, d - .056, 1.11), (a + .12, d - .056, 1.11)], flat('#b8402e'))
        for sd in (-.8, .8):
            g.tube([(x + sd - .18, d - .2, 0), (x + sd, d, 1.2), (x + sd + .18, d + .2, 0)], .035, wood('#8a6a48'), 6)
        g.lathe([(.10, 0), (.12, .2), (0, .3)], x + .8, d, 1.2, emit('#ffb040', 4, 2.4), 12)
        g.build()
    K.front('barrier', [(790, 392)], o, parallax=1.25)
    with grab() as o:
        g = G('fg pots')
        m = wood('#8a6a48')
        for i, (u, z) in enumerate(((1130, 0), (1156, 0), (1144, .52))):
            x, d = X(u), D(390)
            for a in (-.36, 0., .36):
                g.tube([(x + a, d - .2, z), (x + a, d - .2, z + .28), (x + a, d, z + .48), (x + a, d + .2, z + .28), (x + a, d + .2, z)], .02, m, 5)
            for b, c in ((-.2, .04), (-.2, .16), (-.2, .28), (-.1, .40), (0, .49)):
                g.box(x - .42, x + .42, d + b - .015, d + b + .015, z + c - .02, z + c + .02, m)
        g.build()
    K.front('pots', [(1143, 390)], o, parallax=1.22)
    with grab() as o:
        g = G('fg bollard')
        p = wt.bollard(g, 1610, 392, 'iron', h=1.0, k=1.7)
        x, d = X(1610), D(392)
        g.tube([(x + .3, d - .1, 1.0), (x + 1.2, d - .1, .72), (x + 2.6, d - .1, .62), (x + 4.4, d - .1, .9)], .06, rope_c(), 8)
        g.build()
    K.front('bollard', [(1610, 392)], o, parallax=1.25)
    with grab() as o:
        g = G('fg reeds noink')
        r, d = random.Random(2), D(392)
        for _ in range(46):
            x, h, l = X(40 + r.gauss(0, 20)), r.uniform(.7, 1.7), r.uniform(-.25, .35)
            g.tube([(x, d, 0), (x + l * .3, d, h * .6), (x + l, d, h)], [.018, .014, .004], leaf('#5a6a40', '#7a8248'), 4)
            if r.random() < .25:
                g.tube([(x + l * .3, d - .02, h * .6), (x + l * .3, d - .02, h * .6 + .3)], .04, flat('#5a3a28'), 7)
        g.build()
    K.front('reeds', [(40, 392)], o, parallax=1.3)


def overhead(K):
    g = G('cables')
    for a, b, sag in (((470, 104, .3), (546, 84, -.1), .3), ((734, 88, -.1), (812, 40, .2), .35), ((924, 40, .2), (996, 40, .2), .4), ((1108, 40, .2), (1312, 78, .3), .7)):
        g.wire((X(a[0]), a[2], Z(a[1], a[2])), (X(b[0]), b[2], Z(b[1], b[2])), sag, .012)
    g.build()


def build(K):
    ground(K)
    pump_house(K)
    annex(K)
    bait_shop(K)
    flood_wall(K)
    containers(K)
    overhead(K)
    front(K)
    for o in bpy.data.objects:                                               # lamps must not stand in the wet road as hard dots
        if o.type == 'LIGHT':
            o.visible_glossy = False
    K.add_life('birds', y=[10, 60], rate=.05)
    K.add_life('pigeons', x=1230, y=232, count=3)
    K.add_life('pigeons', x=160, y=229, count=3)
    for u, y, q in ((478, 100, .5), (936, 86, .7), (1500, 78, .5), (1690, 78, .4)):
        K.add_ambient('drip', u, y, rate=q)
    K.add_ambient('paper', 1360, 250, w=200, rate=.25)
