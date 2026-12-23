"""Greyline Cargo Vault: a cathedral for stolen paper.

THE PICTURE: the winding house of the old subway is built like a church, and somebody has filled it with other people's homes. In the middle one
arch twice as high as all the others: a nave of shelves, street by street, that closes in on a sorting table under a round window. Two Greyline
banners hang where a church has its saints. To the left the goods come in and the engine of 1931 turns, to the right the people who work here.

THE LIGHT: no hour, green dark. The nave glows warm from its own lamps, the round window is cold and coloured above it; islands of tube light
outside; at the east end the ladder with a breath of real daylight, and after Kowal the whole hatch is open.

THE STORIES
* The rose window was the pride of the City Transit. Greyline has pushed an extractor fan through the middle of it.
* The shelves are named after streets. One folder has the table to itself: 41 KETTLE ST. When Kowal is beaten it is gone, and a Mole has left
  a card: GONE HOME.
* The keys of all the houses hang at the foreman's, each with its number. The hook of number 41 is empty: she never gave hers up.
* The pen room: somebody practises signatures on a big sheet until they are good enough, and hangs the deeds up to dry like washing.
* The foreman's radio with 1620 on a strip of tape. And Kowal's hook: empty while she wears her lamp; afterwards it is the only lamp that is left.
* A bear on a suitcase, LOT 12. A mouse has moved into the box NOT SIGNED."""
import contextlib
import random

import numpy as np

from kit import street as st
from kit import under as ul
from kit.arch import *
from scn.all import *

PREVIEW = ['nico', 'moles_brawler', 'kowal', 'moles_heavy', 'moles_flanker']
STATES = dict(
    ladder_open=dict(region=(972, 1120, -28, 300), requires='boss_kowal'),     # the gate stands open, day and rain fall in; the Moles have packed up their lamps
    deeds_home=dict(region=(462, 518, 128, 186), requires='boss_kowal'),       # "They go back to the people they belong to."
    lift_up=dict(region=(0, 170, 92, 244), requires='gate:line'),              # the wagon stood on a lift all these years: Line 4 begins here
    phone=dict(region=(318, 362, 138, 198), requires='act4_done'),             # the telephone of the winding house, and when it rings
    phone_ring=dict(region=(334, 364, 152, 182), requires='never', over='phone'),       # room.vis.show_state('phone_ring'): its lamp blinks
)
WD = 1.2                                     # depth of the wall in metres
NAVE, NW, ND = 490, 9.2, 3.4                 # the great arch: its middle, width, depth
WARM, COLD = '#ffb860', '#d2ecf0'
MARK = 'PermanentMarker-Regular.ttf'


def light(K):
    from district import underline as un
    un.light(K, .92, .78)


def F(d):
    return 214 - 8.652 * d


@contextlib.contextmanager
def own(K, seed):
    """a part with its own dice, so that everything after it comes out the same whether it is built or not"""
    s = K.rng.getstate()
    K.rng.seed(seed)
    try:
        yield
    finally:
        K.rng.setstate(s)


def lamp(kind, loc, power, color, size=.1, at=None, **k):
    o = geo.light(kind, loc, power, color, size, **k)
    o.visible_glossy = False
    if at:
        geo.aim(o, at)
    return o


def poses(K, name, region, frames, fps, build, **more):
    sets = []
    for i in range(frames):
        with grab() as o:
            build(i)
        sets.append(o)

    def pose(i):
        for j, o in enumerate(sets):
            for b in o:
                b.hide_render = j != i
    K.anim(name, region, frames, fps, pose, **more)


def note(lines, u, y, d, w, h, bg='#c8a878', fg='#2a2028', rot=0., px=260, name='note', font=None):
    geo.card(ul.ul_note(lines, bg, fg, w=px, h=int(px * h / w), font=font), X(u), Z(y, d), w, h, d, rot=rot, name=name + ' solid sharp')


# ================================================================================================= pictures
@ul.drawn
def banner_pic(w=200, h=560):
    """church banner of a firm: the triangle and the name from top to bottom"""
    p = ul.Pen(w, h, '#34485a')
    p.rect(9, -10, w - 9, h - 60, None, 0, '#c8a040', 5)
    p.poly([(38, 128), (96, 34), (162, 128)], '#e8e6d8')
    p.poly([(78, 128), (112, 72), (128, 96), (104, 128)], '#34485a')
    for i, c in enumerate('GREYLINE'):
        p.text(c, 'BebasNeue', 47, w / 2, 160 + i * 43, '#f4f0e0')
    p.poly([(0, h), (0, h - 50), (w / 2, h), (w, h - 50), (w, h)], (0, 0, 0, 0))
    im = p.done()
    a = np.asarray(im).copy()
    yy, xx = np.mgrid[0:h, 0:w]
    a[yy > h - 52 + 50 * (1 - np.abs(xx - w / 2) / (w / 2))] = 0
    from PIL import Image
    return Image.fromarray(a)


@ul.drawn
def ghost_sign(w=700, h=150):
    p = ul.Pen(w, h)
    p.text('CITY TRANSIT', 'Limelight', 74, w / 2, 48, '#e0cfa4', w - 20)
    p.text('WINDING HOUSE No 1', 'BebasNeue', 48, w / 2, 116, '#e0cfa4', w - 120)
    im = p.done()
    from kit import art2d
    im.putalpha(art2d._rough(im.getchannel('A'), 11, 5, 30, 150))
    return im


@ul.drawn
def practice(w=420, h=360):
    """the big sheet on which somebody learns to write like somebody else"""
    p = ul.Pen(w, h, '#ece4cc')
    p.text('SAY IT WITH INK', 'BebasNeue', 40, w / 2, 30, '#8a2430', w - 60)
    p.line([(20, 56), (w - 20, 56)], '#8a2430', 3)
    for i, (f, s, c) in enumerate((('RockSalt', 40, '#3a4668'), ('PermanentMarker', 56, '#3a4668'), ('Yellowtail', 76, '#2a3660'), ('Yellowtail', 84, '#2a3660'))):
        y = 96 + i * 70
        p.text('S. Henderson', f, s, w * .44, y, c, w * .74, rot=(3, -2, 2, 0)[i])
        if i < 3:
            p.line([(w * .84, y - 14), (w * .92, y + 14)], '#b8342c', 6)
            p.line([(w * .92, y - 14), (w * .84, y + 14)], '#b8342c', 6)
        else:
            p.line([(w * .83, y), (w * .87, y + 16), (w * .95, y - 22)], '#2f8a4a', 8)
    return ul._aged(p.done(), 3, .3)


@ul.drawn
def deed(i=0, w=100, h=140):
    p = ul.Pen(w, h, '#f0e8d0')
    p.rect(6, 6, w - 6, h - 6, None, 0, '#8a7a58', 2)
    p.text('DEED', 'AbrilFatface', 26, w / 2, 24, '#2a2430', w - 20)
    for y in range(44, 92, 9):
        p.rect(14, y, w - 14 - (y * 7 + i * 13) % 26, y + 3, '#8a8478')
    p.text(('Henderson', 'Bell', 'Okafor', 'Lindqvist', 'Marsh')[i % 5], 'Yellowtail', 26, w * .46, 106, '#2a3660', w * .7)
    p.ell(w * .80, 118, 11, c='#b8342c')
    return p.done()


@ul.drawn
def boxlabel(i=0, w=60, h=26):
    p = ul.Pen(w, h, '#ece4cc')
    r = random.Random(i)
    p.rect(4, 5, 14, 21, ('#b8342c', '#3a6a8a', '#c8963a')[i % 3])
    for y in (7, 14):
        p.rect(19, y, r.uniform(36, 55), y + 4, '#4a4440')
    return p.done()


# ================================================================================================= the hall
def hall(K):
    s = ul.Vault(-20, K.W + 20, d=WD, spring=22)
    s.bay(K, 86, 4.4, y=136, rise=1.45, no=1, lamp='#ffb050', power=150)
    b2 = s.bay(K, 252, 4.0, y=132, rise=1.6, kind='blind', dp=1.0, no=2)
    b3 = s.bay(K, NAVE, NW, y=130, rise=2.85, kind='blind', dp=ND, no=3, tie=False, back=brick('#8a6450', '#73503f', '#6a5a50', grime=.9))
    b4 = s.bay(K, 728, 4.2, y=136, rise=1.45, kind='blind', dp=1.35, no=4, tie=False)
    b5 = s.bay(K, 890, 4.4, y=136, rise=1.45, kind='blind', dp=1.3, no=5, tie=False, back=stucco('#a8a48c', .8, .7, '#7a5040', .5))
    s.picture(ghost_sign(), 170, 32, 7.4, 1.58, out=.012, rough=.8)
    s.picture(ul.ul_board(), 890, 62, 3.3, .98, out=.05, rough=.4)
    s.picture(ul.ul_safety('hats'), 172, 112, .92, 1.28, out=.26, rot=-.02)
    s.picture(ul.ul_safety('days'), 808, 112, .92, 1.28, out=.26, rot=.015)
    s.cables(-20, 330, 6, 3)
    s.cables(660, K.W + 20, 32, 3)
    s.pipe_(K, 'steam', 664, 1046, y=44, r=.09, c='#7a6a5a', valves=(790,), leaks=(972,))
    s.done()
    g = G('bay floors')                                                       # floors of the niches
    m = ul.slabfloor('#857e70', 1.4, 3.6, .35)
    for u, w, dp in ((252, 4.0, 1.0), (NAVE, NW, ND), (728, 4.2, 1.35), (890, 4.4, 1.3)):
        g.quadz(X(u) - w / 2 - .1, X(u) + w / 2 + .1, WD - .06, WD + dp + .05, .006, m)
    g.build()


def ground(K):
    ul.vaultfloor(K, d=WD, wet=.42, bays=((86, '1'), (252, '2'), (NAVE - 60, '3'), (728, '4'), (890, '5')), arcs=(905,),
                  water=((1000, 306, 58, 10), (228, 314, 50, 8)))
    for i in range(7):                                                        # what has blown out of the nave
        u, y = (560, 604, 452, 676, 392, 520, 634)[i], (252, 284, 268, 300, 322, 334, 246)[i]
        geo.floor_card(ul.ul_sheet(('letter', 'eviction', 'list', 'plan')[i % 4], i), X(u), D(y), .26, .62, .005 + i * .001, rot=i * 1.3, fade=.12, tint='#d0cab8')
    for u, y, w, i in ((150, 288, 2.0, 0), (330, 262, 1.5, 1), (600, 318, 2.3, 2), (842, 292, 2.0, 3), (930, 258, 1.4, 0), (1046, 330, 1.7, 1), (420, 296, 1.6, 2)):
        geo.floor_card(stain(i), X(u), D(y), w, w * 1.7, .003, fade=.3, rot=u * .7)
    g = G('drains noink')                                                       # two gutters with their gratings
    for u, y in ((300, 332), (678, 276)):
        g.quadz(X(u) - .55, X(u) + .55, D(y) - .45, D(y) + .45, .004, flat('#565650', .8))
        for k in range(9):
            g.quadz(X(u) - .46 + k * .105, X(u) - .41 + k * .105, D(y) - .36, D(y) + .36, .006, flat('#262a28', .8))
    g.build()
    geo.floor_card(roselight(), X(NAVE + 6), D(276), 4.4, 8.2, .007, glow=.55, name='rose light noink flat')     # what the window lays on the floor
    g = G('sockets')                                                          # somebody laid power for lamps along the wall
    for u in (356, 616, 826):
        x = X(u)
        g.box(x - .13, x + .13, WD - .42, WD - .33, .62, .94, paint('#c8a03a', .4, .5, .6))
        g.tube([(x, WD - .38, .62), (x + .02, WD - .4, .10), (x - .1, WD - .8, .03), (x - .7, WD - 1.0, .03)], .022, rubber(), 6)
    g.build()


# ================================================================================================= bay 1 and 2: goods in, and the engine
def goods(K):
    if K.state != 'lift_up':
        ul.flatcar(K, 80, d=.55, w=3.5, load=True, buffer=False)
    ul.monorail(K, -20, 296, 62, d=.35)
    ul.hoist(K, 'hoist', 172, 62, .55, d=.35, load='hook')
    K.glow(86, 160, 46, '#ffb050', .10)


def engine(K):
    ul.flywheel(K, 'flywheel', 238, 134, r=1.42, d=.42, spin=7., belt=None)
    lamp('AREA', (X(252), -.4, 4.2), 150, '#cfe4d8', 2.6, (X(252), 1.4, 1.6), size_y=.4)
    ul.lantern(K, 298, 213, d=.05)
    K.glow(298, 204, 24, WARM, .12, flicker='flame')


# ================================================================================================= bay 3: the nave
def stack(g, u0, u1, d, ytop, rows, r, head=None, gaps=.06, wd=None):
    """one shelf of the nave, seen from the front: boxes, folders, rolls; ytop = line of its top"""
    x0, x1, zt = X(u0), X(u1), Z(ytop, d)
    W = wd or wood('#6a4630', .65, .6, .6)
    hh = .30 if head else .06
    for x in (x0, x1 - .06):
        g.box(x, x + .06, d - .02, d + .42, 0, zt, W)
    g.box(x0 - .04, x1 + .04, d - .05, d + .44, zt - .02, zt + .05, W)
    g.quad(x0, x1, 0, zt, d + .43, flat('#2a1c18', .95))
    dz = (zt - hh - .10) / rows
    cols = ['#b08a5c', '#a07848', '#bc9668', '#8f6c44', '#9a8468']
    for k in range(rows):
        z = .10 + k * dz
        g.box(x0, x1, d, d + .42, z - .045, z, W)
        x = x0 + .09
        while x < x1 - .22:
            q = r.random()
            if q < gaps:                                                       # an empty place
                x += r.uniform(.14, .3)
            elif q < .66:                                                      # a file box with its label
                w = min(r.uniform(.30, .44), x1 - .08 - x)
                h = dz * r.uniform(.66, .80)
                c = r.choice(cols)
                g.box(x, x + w, d + .03, d + .40, z, z + h, flat(c, .9))
                g.box(x - .008, x + w + .008, d + .02, d + .40, z + h - .055, z + h, flat(shade(c, -.10), .9))
                if w > .27:
                    geo.card(boxlabel(r.randrange(12)), x + w / 2, z + h * .42, w * .66, h * .34, d + .024, name='boxlabel noink')
                x += w + .025
            elif q < .90:                                                      # folders side by side
                n = r.randrange(4, 9)
                for _ in range(n):
                    if x > x1 - .13:
                        break
                    w = r.uniform(.028, .05)
                    g.box(x, x + w, d + .05, d + .38, z, z + dz * r.uniform(.60, .82), flat(r.choice(['#d8cba4', '#c8b078', '#8a3a34', '#3f6070', '#d8d0b8', '#5a6a4a']), .9))
                    x += w + .004
                x += .02
            else:                                                              # rolled plans
                for i, (a, b) in enumerate(((.07, .07), (.21, .07), (.14, .19))):
                    if x + a < x1 - .13:
                        g.lathe([(0, -.17), (.065, -.17), (.065, .17)], x + a, d + .20, z + b, flat(('#a89468', '#94835c', '#56707c')[i], .9), 10, 'y')
                x += .31
    if head:
        w = x1 - x0
        geo.card(ul.ul_enamel((head,), '#1f4a56', '#f4ecd0', w=360, h=int(360 * .27 / w)), (x0 + x1) / 2, zt - .17, w, .27, d - .055, .3, name='street solid sharp')


def rose(K):
    """the round window of 1931, and the fan that Greyline has pushed through it"""
    d, u, y = WD + ND, NAVE, 92
    x, z, R0, R1 = X(u), Z(y, d), .50, 1.02
    g = G('rose')
    g.ring(x, d - .02, z, R1, R1 + .20, d - .16, d, stone('#b0a488', .8, .7), 40)
    I = iron()
    glass_ = ['#e8a040', '#3f9a94', '#c8503c', '#d8d0a0']
    for i in range(12):
        a0, a1 = i * math.pi / 6 + .045, (i + 1) * math.pi / 6 - .045
        am = (a0 + a1) / 2
        out = [(x + R1 * .97 * math.cos(a0 + (a1 - a0) * t / 6), z + R1 * .97 * math.sin(a0 + (a1 - a0) * t / 6)) for t in range(7)]
        inn = [(x + (R0 + .06) * math.cos(a1 - (a1 - a0) * t / 4), z + (R0 + .06) * math.sin(a1 - (a1 - a0) * t / 4)) for t in range(5)]
        A = lambda q, t: (x + q * math.cos(a0 + (a1 - a0) * t), z + q * math.sin(a0 + (a1 - a0) * t))
        band = lambda q0, q1, c, cam: g.poly([(a, d - .02, b) for a, b in [A(q1, t / 6) for t in range(7)] + [A(q0, 1 - t / 4) for t in range(5)]], c if i == 7 else emit(c, 2.0, cam))
        if i == 7:                                                              # one pane is a piece of cardboard now
            band(R0 + .06, R1 * .97, flat('#9a7c50', .9), 0)
        else:
            band(R0 + .06, .74, ('#c87a24', '#1f7a78')[i % 2], .85)
            band(.765, .90, ('#e8c070', '#7ab8a8')[i % 2], 1.1)
            band(.925, R1 * .97, ('#8a2c28', '#a8641c')[i % 2], .8)
        g.rod((x + R0 * math.cos(a0 - .045), d - .05, z + R0 * math.sin(a0 - .045)), (x + R1 * math.cos(a0 - .045), d - .05, z + R1 * math.sin(a0 - .045)), .028, I, 6)
    g.ring(x, d, z, R1 - .035, R1 + .02, d - .09, d - .02, I, 40)
    g.ring(x, d, z, R0 - .02, R0 + .08, d - .16, d - .02, metal('#9aa0a0', .4, .4, .5), 32)
    g.lathe([(R0, 0), (0, .001)], x, d - .012, z, emit('#bcd8e6', 2.4, 1.5), 32, 'y')
    g.build()
    with grab() as o:
        f = G('fan')
        for i in range(5):
            a = i * 2 * math.pi / 5
            P = lambda q, t: (x + q * math.cos(a + t), z + q * math.sin(a + t))
            f.slab([P(.08, -.5), P(.46, -.12), P(.46, .52), P(.08, .5)], d - .11, d - .09, flat('#2c3438', .6))
        f.lathe([(.12, 0), (.11, -.05), (0, -.06)], x, d - .11, z, flat('#4a5458', .4), 14, 'y')
        f.build()
    K.sprite('fan', 'spin', u, y, o, speed=70, squash=.951)
    lamp('SPOT', (x, d - .5, z + .2), 420, '#c8e2ee', .4, (x, 1.2, 0), spot=46)
    lamp('AREA', (x, d - .55, z), 46, '#c4dce8', .8, (x, 0, z - .5))
    K.glow(u, y, 46, '#bfe0ee', .12)
    K.add_life('shaft', x=u, y=y, w=30, h=112, angle=3, color='#cfe4ec', energy=.10)


def table(K):
    """the sorting table stands where a church has its altar"""
    home = K.state == 'deeds_home'
    d, x = WD + 2.0, X(NAVE)
    g = G('sorting table')
    W = wood('#7a4e30', .6, .5, .6)
    g.box(x - .92, x + .92, d, d + .7, .78, .84, W)
    for a in (-.84, .76):
        g.box(x + a, x + a + .08, d + .02, d + .10, 0, .78, W)
    g.quad(x - .76, x + .76, .06, .78, d + .06, cloth('#8a9484'))              # a dust sheet hangs down like an altar cloth
    zt = .84
    for a, n in ((-.70, 9), (.66, 6)):                                          # bundles, tied up
        for k in range(n):
            g.rbox(x + a, d + .36, zt + k * .032, .26, .32, .028, .1 * math.sin(k * 2.1), flat(('#efe8d4', '#e0d8c0', '#d8b878')[k % 3], .9))
        g.box(x + a - .012, x + a + .012, d + .19, d + .53, zt, zt + n * .032 + .006, flat('#a8302c'))
    g.lathe([(.07, zt), (.07, zt + .02), (.016, zt + .03), (.016, zt + .36)], x + .36, d + .42, 0, brass(), 10)   # green lamp
    g.prism([(d + .30, zt + .36), (d + .42, zt + .46), (d + .54, zt + .36)], x + .16, x + .56, emit('#3f9a5c', 1.6, 1.1))
    if not home:                                                                # one folder has the table to itself
        g.box(x - .40, x + .14, d + .30, d + .34, zt, zt + .42, flat('#c8a468', .9))
        g.box(x - .40, x - .18, d + .30, d + .34, zt + .42, zt + .47, flat('#c8a468', .9))
    g.build()
    if home:
        note(('GONE', 'HOME'), NAVE - 4, SY(zt + .17, d + .3), d + .28, .56, .32, '#d8c08a', '#22262c', rot=.05, name='gone home')
    else:
        note(('41', 'KETTLE ST'), NAVE - 3.6, SY(zt + .21, d + .3), d + .292, .50, .36, '#efe6cc', '#8a2430', name='folder label', font='BebasNeue')
    lamp('POINT', (x + .3, d + .1, zt + .34), 20, '#ffe0a0', .06)
    K.glow(NAVE + 8, SY(zt + .3, d), 24, '#ffe0a0', .10)
    for sd in (-1, 1):
        ul.candles(K, NAVE + sd * 34, y=F(d + .2), d=d + .2, n=3, power=10, name=f'candles{sd + 1}', seed=5 + sd)


def bear(K):
    """what stood on the stairs when the van came"""
    x, d = X(596), .55
    g = G('lot 12')
    g.box(x - .40, x + .36, d, d + .28, .0, .46, paint('#8a4a3a', .6, .6, .6))
    for a in (-.26, .20):
        g.box(x + a, x + a + .06, d - .01, d + .29, 0, .465, flat('#5a3024', .6))
    g.tube([(x - .12, d - .01, .30), (x - .10, d - .05, .34), (x + .08, d - .05, .34), (x + .10, d - .01, .30)], .014, flat('#3a2018'), 6)
    B, z = cloth('#b8844c'), .46
    g.ball(x - .06, d + .14, z + .14, .125, B, 12)
    g.ball(x - .06, d + .12, z + .34, .105, B, 12)
    for s_ in (-1, 1):
        g.ball(x - .06 + s_ * .085, d + .13, z + .43, .038, B, 8)
        g.ball(x - .06 + s_ * .10, d + .02, z + .05, .055, B, 8)
        g.ball(x - .06 + s_ * .13, d + .10, z + .18, .045, B, 8)
        g.ball(x - .06 + s_ * .036, d + .022, z + .36, .013, flat('#1a1414', .2), 6)
    g.ball(x - .06, d + .02, z + .315, .038, cloth('#d8b888'), 8)
    g.ball(x - .06, d - .018, z + .325, .013, flat('#1a1414', .2), 6)
    g.build()
    note(('LOT 12',), 602, SY(.17, d), d - .03, .36, .15, '#efe6cc', '#8a2430', rot=-.05, name='lot', font='BebasNeue')


def nave(K):
    r = random.Random(31)
    g = G('shelves')
    stack(g, 362, 420, WD + .55, 92, 8, r, 'KETTLE ST')
    stack(g, 560, 618, WD + .55, 92, 8, r, 'CANAL WALK')
    stack(g, 416, 450, WD + 1.35, 102, 8, r, 'BRICKROW')
    stack(g, 530, 564, WD + 1.35, 102, 8, r, 'RAIL ST')
    stack(g, 446, 466, WD + 2.3, 116, 8, r)
    stack(g, 514, 534, WD + 2.3, 116, 8, r)
    x = X(549)                                                                 # rolling ladder on the right
    a, b = (x + .02, WD + .25, 0), (x + .10, WD + 1.25, 2.9)
    for s_ in (-.17, .17):
        g.rod((a[0] + s_, a[1], .05), (b[0] + s_, b[1], b[2]), .022, wood('#b08a58', .6, .5, .6), 6)
    for k in range(9):
        t = (k + .7) / 10
        p = [a[i] + (b[i] - a[i]) * t for i in range(3)]
        g.rod((p[0] - .17, p[1], p[2]), (p[0] + .17, p[1], p[2]), .014, wood('#b08a58', .6, .5, .6), 6)
    g.quadz(X(NAVE) - .62, X(NAVE) + .62, WD - 2.6, WD + 1.95, .012, carpet('#4c2a2e', '#56302f', .4, wear=.5))        # the runner of a hotel that is not there any more
    g.build()
    rose(K)
    table(K)
    ul.fileboxes(K, 396, 214, cols=3, seed=4)
    bear(K)
    ul.cage(K, 'navelamp0', 391, 106, d=WD - .15, power=20, top=56, sway=0., glow=.14)
    with grab() as o:                                                           # the one over CANAL WALK has a loose contact
        ul.cage(K, 'navelamp1', 589, 106, d=WD - .15, power=20, top=56, sway=0., glow=.10)
    K.flicker('nave_buzz', (560, 618, 94, 158), o, 'buzz', every=[4, 13])
    for sd in (-1, 1):
        lamp('AREA', (X(NAVE + sd * 78), WD + .25, 3.5), 62, '#ffbe78', 1.4, (X(NAVE + sd * 80), WD + .7, .9), size_y=.3)
        lamp('POINT', (X(NAVE + sd * 30), WD + 1.2, 2.5), 46, '#ffbe78', .3)
    lamp('SPOT', (X(NAVE), WD + .4, 4.4), 420, '#ffc88a', .6, (X(NAVE), -1.2, 0), spot=74)
    K.glow(NAVE, 158, 100, '#ffc080', .10)
    # a mouse has moved into the box that says NOT SIGNED
    def mouse(i):
        q = (0, .05, .10, .10)[i]
        m = G('mouse%d noink' % i)
        c, mx, mz, md = flat('#8a7a70', .8), X(441), .15, D(214) - .02
        m.ball(mx, md, mz - .1 + q, .062, c, 10)
        for s_ in (-1, 1):
            m.ball(mx + s_ * .05, md, mz - .045 + q, .032, flat('#c89a90', .8), 8)
            m.ball(mx + s_ * .022, md - .055, mz - .09 + q, .010, flat('#101010', .2), 6)
        m.ball(mx + (.01 if i == 3 else 0), md - .062, mz - .115 + q, .012, flat('#d87a7a'), 6)
        m.build()
    poses(K, 'mouse', (435, 447, 203, 215), 4, 5, mouse, mode='pingpong', wait=[4, 11])


def banners(K):
    for i, u in enumerate((334, 651)):
        z1, d, w, h = Z(46, WD - .34), WD - .34, 1.12, 3.36
        g = G('banner rod')
        g.rod((X(u) - .62, d, z1 + .03), (X(u) + .62, d, z1 + .03), .026, brass(), 8)
        for s_ in (-1, 1):
            g.ball(X(u) + s_ * .64, d, z1 + .03, .05, brass(), 8)
            g.rod((X(u) + s_ * .45, d, z1 + .03), (X(u) + s_ * .45, WD, z1 + .10), .014, iron(), 5)
        g.build()
        with grab() as o:
            geo.card(banner_pic(), X(u), z1 - h / 2, w, h, d - .02, name='banner solid')
        K.sprite(f'banner{i}', 'sway', u, 46, o, amp=(.7, .9)[i], speed=(.5, .42)[i])


# ================================================================================================= bay 4: the foreman, and the keys
def office(K):
    ul.foreman(K, 'radio', 744, 208, wall=None, power=70)
    b = WD + 1.35
    g, x, z = G('keys'), X(689), Z(138, b)
    g.box(x - .50, x + .50, b - .05, b, z - .72, z + .60, wood('#7a5236', .6, .5, .6))
    r = random.Random(41)
    for j in range(4):
        for i in range(5):
            kx, kz = x - .38 + i * .19, z + .22 - j * .27
            g.rod((kx, b - .05, kz), (kx, b - .09, kz + .01), .008, steel(), 5)
            if (i, j) == (2, 1):
                continue
            c = r.choice((ul.gold(.12), steel(), ul.gold(.2)))
            g.ring(kx, 0, kz - .035, .018, .034, b - .085, b - .075, c, 10)
            g.box(kx - .009, kx + .009, b - .085, b - .075, kz - .16, kz - .06, c)
            g.box(kx, kx + .03, b - .085, b - .075, kz - .16, kz - .135, c)
            g.box(kx - .055, kx - .012, b - .092, b - .086, kz - .125, kz - .055, flat(r.choice(('#e8e0c8', '#c85a4a', '#5a8a9a', '#d8b040'))))
    g.build()
    note(('HOUSE KEYS',), 689, 138 - .46 * 26.6, b - .056, .94, .20, '#2c4a40', '#f0e6c8', name='keys', font='BebasNeue', px=300)
    note(('41',), 689, 138 + .10 * 26.6 + 1, b - .058, .24, .19, '#f0c84a', '#7a1c28', name='no 41', font='BebasNeue', px=90)
    lamp('AREA', (X(692), b - 1.1, 2.6), 13, '#ffe0b0', .7, (X(689), b, 1.6), size_y=.2)
    note(('1620 AM',), 727, 169, .33, .62, .21, '#e6dcae', '#22262c', rot=.03, name='tape 1620', px=300)
    K.glow(730, 172, 40, '#ffd8a0', .10)


# ================================================================================================= bay 5: the pen room
def penroom(K):
    b = WD + 1.3
    geo.card(practice(), X(866), Z(143, b), 1.62, 1.39, b - .03, name='practice sharp solid', rot=.01)
    g = G('pen room')
    xa, xb, dl, zl = X(830), X(950), WD + .55, Z(116, WD + .55)
    g.wire((xa, dl, zl), (xb, dl, zl), .10, .008, flat('#d8d0b8'))
    x0, x1, d = X(836), X(934), WD + .45                                        # a long sloping desk, inks and a tin of pens on it
    W = wood('#6a4a38', .6, .6, .6)
    g.prism([(d, .82), (d + .62, 1.0), (d + .62, 1.05), (d, .87)][::1], x0, x1, W)
    for a in (x0 + .05, x1 - .12, (x0 + x1) / 2):
        g.box(a, a + .07, d + .05, d + .12, 0, .84, W)
    g.box(x0, x1, d + .60, d + .85, 1.02, 1.06, W)
    for i, c in enumerate(('#24305a', '#1c1c24', '#24305a', '#6a2430', '#24305a')):
        g.lathe([(.05, 0), (.05, .08), (.022, .10), (.022, .13), (0, .13)], x0 + .25 + i * .15, d + .70, 1.06, flat(c, .2, .6), 10)
    for i in range(5):
        g.rod((x1 - .5 + i * .02, d + .72, 1.06), (x1 - .56 + i * .06, d + .72, 1.36), .010, flat(('#c84a3a', '#e8b83a', '#3a6a8a', '#22262c', '#d8d0b8')[i]), 5)
    g.lathe([(.06, 0), (.06, .13)], x1 - .46, d + .72, 1.06, tin_('#8a9a9a'), 12)
    g.build()
    for i, u in enumerate((900, 914, 928, 941)):                                 # deeds, hung up to dry
        t = (X(u) - xa) / (xb - xa)
        z = zl - .10 * 4 * t * (1 - t)
        with grab() as o:
            geo.card(deed(i), X(u), z - .27, .40, .54, dl - .012, name='deed%d solid sharp' % i, rot=(.03, -.04, .02, -.03)[i])
            p = G('peg%d noink' % i)
            p.box(X(u) - .018, X(u) + .018, dl - .03, dl + .02, z - .06, z + .05, wood('#c8a068'))
            p.build()
        K.sprite(f'deed{i}', 'sway', u, SY(z, dl), o, amp=(2.6, 1.8, 3.0, 2.2)[i], speed=(.8, .95, .7, 1.05)[i])
    note(('LET IT DRY', 'FIRST'), 932, 152, b - .03, .62, .36, '#d8c08a', rot=-.04, name='dry')
    ul.cage(K, 'penlamp', 884, 118, d=WD + .4, power=62, top=96, sway=0., glow=.13, color='#ffd08a')
    lamp('AREA', (X(890), b - .6, 3.3), 60, '#ffdca8', 2.2, (X(890), b, 1.8), size_y=.2)


def tin_(c):
    return metal(c, .3, .2, .3)


# ================================================================================================= the east end: Kowal's hooks, the hole, the ladder
def hooks(K, gone):
    g, d, n, step = G('hooks'), WD, 5, .42
    x0, z = X(1010) - (n - 1) * step / 2, Z(124, d)
    g.box(x0 - .26, x0 + (n - 1) * step + .26, d - .045, d, z + .10, z + .30, wood('#6a4a34', .6, .6, .7))
    for i in range(n):
        x, hers = x0 + i * step, i == 2
        g.tube([(x, d - .04, z + .13), (x, d - .17, z + .11), (x, d - .18, z + .18)], .012, iron(), 5)
        if gone != hers:                                                        # before: all but hers. After: only hers
            continue
        m = paint('#c8483a', .35, .3, .5) if hers else ul.gold(.10)
        g.lathe([(.060, -.32), (.068, -.31), (.068, -.18), (.054, -.16)], x, d - .17, z + .10, m, 12)
        g.lathe([(.054, -.16), (.058, -.14), (.058, -.05), (.048, -.04)], x, d - .17, z + .10, flat('#d8ccb0', .15, .6) if hers or i == 3 else emit('#ffc870', 5, 1.9), 12)
        g.lathe([(.062, -.04), (.058, -.01), (.02, .02), (0, .025)], x, d - .17, z + .10, m, 12)
        g.tube([(x + math.cos(a) * .035, d - .17, z + .12 + math.sin(a) * .035) for a in ul._frange(0, 3.2, .4)], .007, iron(), 5)
    g.build()
    geo.card(ul.ul_note(('KOWAL',), None, '#f0c84a', w=200, h=60), X(1010), z + .225, .56, .17, d - .052, name='kowal name noink sharp')
    if gone:
        note(('RETIRED', 'R.K.'), 1010, 148, d - .02, .84, .48, '#d8c08a', '#22262c', rot=-.04, name='retired')
    else:
        lamp('POINT', (X(1010), d - .45, z), 26, '#ffc070', .12)
        K.glow(1010, 126, 34, '#ffc070', .13)


def gate(K, open_):
    """steel frame, real wire: one can see the ladder through it. Shut: chain and padlock. Open: it stands ajar and the chain hangs down"""
    x, f, w, h = X(1084), .115, 1.95, 2.75
    g, P, M = G('gate'), metal('#a4b0b4', .4, .25, .4), metal('#7c888c', .5, .2, .3)
    for s_ in (-1, 1):
        g.rod((x + s_ * w / 2, f, 0), (x + s_ * w / 2, f, h + .12), .045, P, 9)
        g.ball(x + s_ * w / 2, f, h + .14, .055, P, 8)
    g.rod((x - w / 2, f, h), (x + w / 2, f, h), .032, P, 7)
    n0, x0, x1, z0, z1 = len(g.v), x - w / 2 + .09, x + w / 2 - .09, .10, h - .12
    for a, b in (((x0, z0), (x1, z0)), ((x0, z1), (x1, z1)), ((x0, z0), (x0, z1)), ((x1, z0), (x1, z1)), ((x0, 1.02), (x1, 1.02))):
        g.rod((a[0], f - .02, a[1]), (b[0], f - .02, b[1]), .026, P, 7)
    q, W, H = -(z1 - z0), x1 - x0, z1 - z0
    while q < W:                                                                # wires in both directions
        a, b = max(0, q), min(W, q + H)
        g.rod((x0 + a, f, z0 + a - q), (x0 + b, f, z0 + b - q), .008, M, 3)
        g.rod((x1 - a, f - .012, z0 + a - q), (x1 - b, f - .012, z0 + b - q), .008, M, 3)
        q += .235
    if open_:
        g.turn(-1.05, x0, f - .02, n0)
        g.wire((x + w / 2, f - .05, 1.30), (x + w / 2 + .02, f - .07, .35), .02, .024, steel(), 8)
        g.box(x + w / 2 - .06, x + w / 2 + .10, f - .12, f - .06, .20, .36, ul.gold(.16))
    else:
        for i in range(10):
            t = i / 9
            g.ball(x1 - .22 + .34 * t, f - .08, 1.32 - .20 * math.sin(math.pi * t), .030, steel(), 6)
        g.box(x1 - .15, x1 + .03, f - .15, f - .08, .90, 1.08, ul.gold(.16))
        g.tube([(x1 - .06 + .055 * math.cos(a), f - .11, 1.08 + .08 * math.sin(a)) for a in ul._frange(0, 3.14, .4)], .014, steel(), 6)
    g.build()
    geo.card(ul.ul_enamel(('SERVICE LADDER', 'FLOODGATE BRIDGE'), '#e8b83a', '#22262a', w=360, h=120, chips=.3), x, h + .42, 1.86, .62, f - .06, .3, name='gate sign solid sharp')


def rain(K):
    r = random.Random(3)
    drops = [(r.uniform(-.44, .44), r.uniform(0, 6.8), r.uniform(-.1, .5)) for _ in range(26)]

    def fall(i):
        g = G('rain%d noink' % i)
        for a, z0, q in drops:
            z = (z0 - i * 1.7) % 6.8 + .15
            g.box(X(1084) + a - .006, X(1084) + a + .006, WD - .62 - q, WD - .615 - q, z, z + .30, emit('#cfe6f0', 1.2, 1.1))
        g.build()
    poses(K, 'hatchrain', (1066, 1102, 6, 218), 4, 12, fall)


def east(K):
    gone = K.state == 'ladder_open'
    hooks(K, gone)
    geo.card(limewash(), X(1010), Z(86, WD), 2.5, 1.9, WD - .010, name='limewash noink')
    geo.card(ul.ul_mole('MOLES', wear=.05, color='#e8a820'), X(1010), Z(86, WD), 1.55, 1.55, WD - .018, name='mole noink')
    with own(K, 77):
        ul.molehole(K, 1006, d=WD, light=not gone)
    if gone:                                                                    # nobody looks out any more: boarded up from the inside, with care
        g = G('boards')
        for a, b, c, e in ((-.62, .30, .66, .72), (-.10, .78, .66, .42), (-.55, .98, .60, 1.02)):
            t = math.atan2(e - b, c - a)
            nx, nz = -.075 * math.sin(t), .075 * math.cos(t)
            q = X(1006)
            g.slab([(q + a - nx, b - nz), (q + c - nx, e - nz), (q + c + nx, e + nz), (q + a + nx, b + nz)], WD - .34, WD - .29, wood('#8a6c4a', .6, .7, .7))
        g.build()
    if not gone:
        def look(i):                                                           # somebody watches from the hole
            g = G('eyes%d noink' % i)
            for s_ in (-1, 1):
                if i != 1:
                    g.ball(X(1004) + s_ * .055 + (.02 if i == 2 else 0), WD - .03, .62, .022, emit('#ffe8b0', 2, 1.8), 8)
            g.build()
        poses(K, 'eyes', (998, 1010, 183, 192), 3, 6, look, mode='pingpong', wait=[2, 6])
    ul.ladder(K, 1084, d=WD, top=-2, daylight=420 if gone else 90)
    with own(K, 78):
        gate(K, gone)
    if gone:
        rain(K)
        o = geo.light('SPOT', (X(1084), .2, 7.6), 4200, '#cfe6f2', .4, spot=30)
        o.visible_glossy = False
        geo.aim(o, (X(1084), -1.4, 0))
        geo.floor_card(puddle(), X(1086), D(232), 2.4, 3.4, .004, .35, name='wet noink flat')
        g = G('sky noink flat')                                                 # the hatch is open: a square of rainy sky
        g.quad(X(1067), X(1101), Z(5, WD - .9), Z(-28, WD - .9), WD - .9, emit('#d4e8f2', 2.6, 2.3))
        g.build()
        geo.card(beam(), X(1084), Z(104, WD - .95), 1.7, 8.2, WD - .95, glow=1., name='beam noink')
        lamp('AREA', (X(1084), -.6, 6.2), 240, '#cfe6f2', 1.2, (X(1084), WD, 3.))
        K.glow(1084, 180, 60, '#cfe6f2', .18)
        K.add_ambient('drip', 1084, 10, rate=2.2, requires='boss_kowal')
    else:
        K.glow(1084, 30, 36, '#cfe6f2', .10)
    g = G('bucket')
    ul.vessel(g, X(974), .2, 0, 'bucket', '#8a949a', 1.25)
    g.build()


@ul.drawn
def stain(i=0, w=200, h=200):
    p, r = ul.Pen(w, h), random.Random(i + 3)
    for _ in range(7):
        p.ell(100 + r.uniform(-34, 34), 100 + r.uniform(-34, 34), r.uniform(20, 48), r.uniform(20, 48), (38, 36, 34, 70))
    im = p.done()
    from PIL import ImageFilter
    return im.filter(ImageFilter.GaussianBlur(5))


@ul.drawn
def roselight(w=360, h=360):
    """coloured light on a floor: the ring of the round window, soft at its edges"""
    from PIL import ImageFilter
    p = ul.Pen(w, h)
    for i in range(12):
        a0, a1 = i * 30 + 3, (i + 1) * 30 - 3
        c = ((232, 160, 80), (90, 190, 180))[i % 2] if i != 7 else (60, 60, 60)
        P = lambda q, a: (180 + q * math.cos(math.radians(a)), 180 + q * math.sin(math.radians(a)))
        p.poly([P(158, a0 + (a1 - a0) * t / 6) for t in range(7)] + [P(92, a1 - (a1 - a0) * t / 6) for t in range(7)], c + (30 if i != 7 else 0,))
    p.ell(180, 180, 78, 78, (196, 224, 236, 14))
    return p.done().filter(ImageFilter.GaussianBlur(9))


@ul.drawn
def limewash(w=250, h=190):
    """a patch of wall that somebody has whitened with a broad brush, for a picture"""
    p, r = ul.Pen(w, h), random.Random(6)
    for i in range(9):
        y = 24 + i * 18
        p.line([(26 + r.uniform(-16, 12), y), (w - 26 + r.uniform(-14, 16), y + r.uniform(-7, 7))], ('#8f8a78', '#9a9582')[i % 2], 25)
    im = p.done()
    from kit import art2d
    im.putalpha(art2d._rough(im.getchannel('A'), 9, 5, 40, 140))
    return im


@ul.drawn
def beam(w=120, h=560):
    """daylight that falls down a shaft: strongest at the top, wider and thinner below"""
    from PIL import Image
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t = yy / h
    half = .28 + .20 * t
    e = np.clip((half - np.abs(xx / w - .5)) / .16, 0, 1)
    al = 118 * e * (1 - t) ** .8
    return Image.fromarray(np.dstack([np.full((h, w), v, np.float32) for v in (206, 230, 242)] + [al]).astype(np.uint8), 'RGBA')


@ul.drawn
def puddle(w=200, h=200):
    p = ul.Pen(w, h)
    for x, y, a, b in ((100, 100, 80, 60), (60, 120, 50, 40), (140, 80, 50, 44)):
        p.ell(x, y, a, b, (30, 42, 48, 96))
    return p.done()


# ================================================================================================= lamps, overhead, in front
def duct(K):
    """the extractor has its duct: over the heads of everybody and out through the ceiling"""
    g, m = G('duct'), galv()
    d = -.1
    for i in range(9):
        a = 676 + i * 32
        g.box(X(a) + .01, X(a + 32) - .01, d, d + .62, Z(14, d), Z(-8, d), m)
        g.box(X(a) - .03, X(a) + .03, d - .03, d + .64, Z(15.5, d), Z(-9.5, d), m)
        if i % 2:
            for q in (d - .02, d + .6):
                g.rod((X(a) + .5, q, Z(-9, d)), (X(a) + .5, q, Z(-60, d)), .012, iron(), 5)
    g.build()
    note(('MIND THE DRAFT',), 724, 3, d - .035, 1.7, .36, '#e8b83a', '#22262c', name='draught', font='BebasNeue', px=340)


def lamps(K):
    duct(K)
    ul.tube(K, 'tube1', 86, 82, d=.2, state='flicker', w=1.3, top=60, power=170)
    ul.tube(K, 'tube2', 728, 78, d=.6, state='on', w=1.4, top=46, power=170)
    ul.tube(K, 'tube3', 936, 88, d=.6, state='on', w=1.0, top=46, power=160)
    ul.pool(K, 300, 286, 90, 420, '#d2e8dc')
    ul.pool(K, 780, 280, 100, 420, '#d2e8dc')


def front(K):
    with grab() as o:
        g = G('fg cases')
        ul.greycase(g, X(66), D(394), 0, 1.5, .84, .9)
        g.rbox(X(66) - .25, D(394), .84, .5, .4, .10, .15, flat('#b08a5c'))
        g.rbox(X(66) - .22, D(394), .94, .42, .36, .08, -.1, flat('#a07848'))
        g.build()
    K.front('cases', [(66, 388)], o, parallax=1.22, dark=.45, fade=True)
    with grab() as o:
        g, x, d = G('fg coil'), X(996), D(394)
        C = [flat(c, .5) for c in ('#d08a30', '#b87828')]
        for k in range(8):
            g.tube([(x + (.70 - .035 * (k % 2)) * math.cos(a), d + .55 * math.sin(a), .06 + k * .115) for a in ul._frange(0, 6.5, .22)], .060, C[k % 2], 8)
        for a in (-2.2, -.9):
            g.box(x + .7 * math.cos(a) - .05, x + .7 * math.cos(a) + .05, d - .66, d - .60, .0, .96, rubber())
        g.tube([(x + .6, d - .2, .8), (x + 1.0, d - .3, .5), (x + 1.4, d - .3, .06), (x + 2.0, d - .2, .05)], .052, C[0], 8)
        g.build()
    K.front('coil', [(996, 388)], o, parallax=1.22, dark=.6, fade=True)
    with grab() as o:
        g, d, r = G('fg cables'), -2.2, random.Random(8)
        for k in range(5):
            a = X(250) - 4.6 + r.uniform(-.5, .5)
            g.wire((a, d - .05 * k, Z(-44, d)), (a + r.uniform(7.6, 9.4), d - .05 * k, Z(-40, d)), r.uniform(1.0, 1.8), r.uniform(.022, .06), rubber(), 22)
        g.build()
    K.front('cables', [(250, 10)], o, parallax=1.1, dark=.4)


# ================================================================================================= A Hundred Lamps: the lift to Line 4, the telephone
@ul.drawn
def liftdial(w=640, h=100):
    p = ul.Pen(w, h, '#b88c3e')
    p.fade(0, h, '#d8ac58', '#94702e')
    p.rect(4, 4, w - 4, h - 4, None, 10, '#3a2a18', 5)
    p.rect(16, 14, w - 16, h - 14, '#f2e8ca', 8, '#3a2a18', 4)
    p.text('ABOVE', 'Federo', 56, 134, 51, '#28201c', 190)
    p.text('BELOW', 'Federo', 56, 506, 51, '#28201c', 190)
    for k in range(5):
        p.line([(264 + k * 28, 20), (264 + k * 28, 36)], '#28201c', 4)
    return p.done()


@ul.drawn
def liftplate(w=264, h=360):
    """white capitals on bottle green under a thin gold rule, as everything on this line"""
    p = ul.Pen(w, h, '#174a3c')
    p.rect(8, 8, w - 8, h - 8, None, 10, '#d8b050', 5)
    p.text('LINE 4', 'Federo', 74, w / 2, 62, '#f8f2dc', 220)
    p.line([(34, 112), (w - 34, 112)], '#d8b050', 4)
    p.text('SEA', 'Federo', 56, w / 2, 148, '#f8f2dc', 214), p.text('EXTENSION', 'Federo', 56, w / 2, 200, '#f8f2dc', 214)
    p.line([(34, 240), (w - 34, 240)], '#d8b050', 4)
    p.text('1 TON OR', 'BebasNeue', 46, w / 2, 274, '#f8f2dc', 200), p.text('12 PASSENGERS', 'BebasNeue', 46, w / 2, 318, '#f8f2dc', 214)
    return ul._enamel(p.done(), 4, .15)


@ul.drawn
def liftbars(w=460, h=260):
    """what the lamp throws through the grate: five bars that open like a fan and die on the concrete"""
    from PIL import ImageFilter
    p = ul.Pen(w, h)
    for k in range(5):
        a, b = 62 + k * 70, 62 + k * 70 + 42
        f = lambda x, q: w / 2 + (x - w / 2) * q
        for j in range(12):
            t0, t1 = j / 12, (j + 1) / 12
            c = (255, 196, 112, int(210 * (1 - t0) ** 1.1))
            p.poly([(f(a, .92 + .24 * t0), h * t0), (f(b, .92 + .24 * t0), h * t0), (f(b, .92 + .24 * t1), h * t1), (f(a, .92 + .24 * t1), h * t1)], c)
    return p.done().filter(ImageFilter.GaussianBlur(3))


def lift(K):
    """x 24-148: the wagon is gone. Somebody in a dark coat has oiled everything and wiped the brass"""
    d, xm, hw = WD, X(86), 2.2
    zs, rise = Z(136, d), 1.45
    gn, gd = paint('#2c6350', .4, .25, .4, under='#5a4634'), paint('#1f4a3c', .4, .3, .5, under='#5a4634')
    br, ir = flat('#c89c48', .3, .6, .6), flat('#2a2c2c', .5)
    a, b = X(50), X(124)
    top = lambda x: zs + rise * math.sqrt(max(0., 1 - ((x - xm) / hw) ** 2)) - .02
    g = G('lift front')
    for s0, s1 in ((xm - hw + .02, a), (b, xm + hw - .02)):                     # boards that fill the arch on both sides
        n = 5
        for k in range(n):
            p, q = s0 + (s1 - s0) * k / n, s0 + (s1 - s0) * (k + 1) / n
            g.slab([(p + .006, 0), (q - .006, 0), (q - .006, top(q)), (p + .006, top(p))], d + .12 + .008 * (k % 2), d + .20, gn)
        g.box(s0, s1, d + .07, d + .13, .0, .34, gd), g.box(s0, s1, d + .08, d + .13, 1.02, 1.12, gd)
    zl, zh = Z(116, d), Z(102.6, d)
    for x in (a, b):                                                          # posts and lintel, riveted
        g.box(x - .10, x + .10, d - .04, d + .26, 0, zh, gd)
        g.box(x - .13, x + .13, d - .08, d + .26, 0, .30, gd)
    g.box(a - .16, b + .16, d - .06, d + .34, zl, zh, gd)
    g.box(a - .20, b + .20, d - .10, d + .34, zh, zh + .07, br)
    ul.rivets(g, [(x, d - .04, .55 + .42 * k) for x in (a, b) for k in range(6)], .026, br)
    # the cage behind: warm boards, a handrail, a bench for people whose knees are eighty
    e0, e1 = d + .34, d + 1.62
    wd = [wood(c, .35, .4, .3, along='z') for c in ('#a8703e', '#9a6438')]
    for k in range(9):
        p = a + (b - a) * k / 9
        g.box(p + .004, p + (b - a) / 9 - .004, e1, e1 + .05, 0, zl + .3, wd[k % 2])
    g.box(a, b, e1 - .05, e1, 1.02, 1.10, br), g.box(a, b, e1 - .04, e1, 0, .20, wood('#5a3420', .4, .3, .4))
    for s in (a + .02, b - .02):
        g.box(s - .03, s + .03, e0, e1, 0, zl + .3, wd[1])
    g.box(a, b, e0 - .1, e1, -.02, .03, wood('#7a5436', .5, .5, .5, along='y'))
    g.box(a + .30, b - .30, e1 - .42, e1 - .04, .44, .50, wood('#7a2c2a', .4, .2, .2))
    for s in (a + .40, b - .40):
        g.box(s - .04, s + .04, e1 - .40, e1 - .08, 0, .44, wood('#5a3420'))
    # a sill of brass, wiped every day, with a warning edge
    g.box(a - .10, b + .10, d - .62, d + .3, .0, .035, br)
    n = 14
    for k in range(n):
        p = a - .10 + (b - a + .2) * k / n
        g.box(p, p + (b - a + .2) / n - .004, d - .78, d - .62, 0, .030, flat('#e0b040' if k % 2 else '#24282a', .6))
    # folding grate, half open: pushed to the left
    x1, z0, z1, m = a + (b - a) * .50, .06, zl - .04, flat('#d0a850', .35, .6, .6)
    n = 5
    for i in range(n + 1):
        x = a + .10 + (x1 - a - .10) * i / n
        g.box(x - .020, x + .020, d + .10, d + .14, z0, z1, m)
        if i < n:
            p = (x1 - a - .10) / n
            for j in range(6):
                c, q = z0 + (z1 - z0) * j / 6, (z1 - z0) / 6
                g.rod((x, d + .09, c), (x + p, d + .09, c + q), .014, m, 5), g.rod((x, d + .15, c + q), (x + p, d + .15, c), .014, m, 5)
    for z in (z0, z1):
        g.box(a, b, d + .08, d + .16, z - .03, z + .03, m)
    g.tube([(x1 + .02, d + .08, 1.0), (x1 + .07, d - .02, 1.02), (x1 + .07, d - .02, 1.26), (x1 + .02, d + .08, 1.28)], .022, br, 7)
    # the bell on the right: push, and a folded cloth, because brass does not polish itself
    x, dd = X(137), d + .10
    g.box(x - .15, x + .15, dd - .03, dd + .02, Z(170, d), Z(152, d), br)
    g.lathe([(.085, 0), (.075, -.03), (.02, -.05)], x, dd - .03, Z(165, d), flat('#a82a24', .3), 16, 'y')
    g.tube([(x, dd, Z(152, d)), (x, dd, top(x) - .05)], .018, ir, 6)
    g.rod((x - .05, dd, Z(178, d)), (x - .05, dd - .10, Z(178.6, d)), .014, br, 6)
    g.box(x - .17, x + .13, dd - .10, dd - .05, Z(190, d), Z(178.4, d), cloth('#f2ede0')), g.box(x - .17, x + .13, dd - .105, dd - .10, Z(188, d), Z(187, d), flat('#b83a34'))
    # two chocks are all that is left of the wagon
    for u, y, f in ((33, 217, 1), (143, 219, -1)):
        x, q = X(u), D(y)
        c = wood('#d8a83a', .6, .7, .7)
        g.prism([(q, 0), (q + .34, 0), (q + .34, .02), (q, .02)], x - .18, x + .18, c)
        g.slab([(x - .18 * f, 0), (x + .18 * f, 0), (x + .18 * f, .26)][::f], q, q + .30, c)
        g.tube([(x + .18 * f, q + .1, .16), (x + .32 * f, q - .1, .03), (x + .16 * f, q - .4, .02), (x - .1 * f, q - .3, .02)], .016, flat('#d8c8a0', .9), 6)
    g.build()
    u0, u1 = 54, 118
    geo.card(liftdial(), X(86), Z(109.2, d - .07), X(u1) - X(u0), 10. / 26.63, d - .075, .4, .18, name='dial solid sharp')
    q = G('dial hand')
    q.slab([(X(83.4), Z(112.9, d)), (X(85.6), Z(111.2, d)), (X(75.6), Z(106.6, d))], d - .13, d - .12, flat('#c8281e', .4))
    q.lathe([(.07, 0), (.06, -.03), (0, -.035)], X(85.2), d - .12, Z(112.4, d), br, 12, 'y')
    q.build()
    geo.card(liftplate(), X(37), Z(135, d + .06), X(48) - X(26), 30. / 26.63, d + .055, .35, .22, name='line four solid sharp')
    # the lamp
    lx, ld, lz = X(92), d + .85, Z(128, d + .85)
    g = G('cage lamp')
    g.tube([(lx, ld, lz + .2), (lx, ld, lz + 1.2)], .012, ir, 5)
    g.lathe([(.05, .22), (.10, .16), (.24, .05), (.25, .03), (.09, .14)], lx, ld, lz, gn, 20)
    g.build()
    q = G('cage bulb noink')
    q.ball(lx, ld, lz - .03, .095, emit('#ffdca0', 6, 2.6), 14)
    q.build()
    lamp('POINT', (lx, ld - .1, lz - .18), 120, '#ffc070', .12)
    lamp('AREA', (xm, d + .2, 1.5), 60, '#ffb860', 1.6, (xm, d - 3., .0), size_y=1.6)       # what falls out of the door
    geo.floor_card(liftbars(), xm, (D(206) + D(233)) / 2, X(88), D(206) - D(233), .012, glow=1.0, name='grate light noink flat')
    K.glow(92, 126, 26, '#ffd090', .20)
    K.glow(86, 168, 62, '#ffc070', .20, rim=.5)


@ul.drawn
def sixfifteen(w=208, h=224):
    p = ul.Pen(w, h, '#f4ecd4')
    p.rect(3, 3, w - 3, h - 3, None, 4, '#8a6a40', 4)
    p.ell(w / 2, 20, 8, 8, '#3a2a20')
    p.text('6:15', 'PermanentMarker', 92, w / 2, 98, '#22284a', 180, rot=-2)
    p.line([(38, 146), (172, 140)], '#b8322a', 7)
    p.text('EVERY EVENING', 'PermanentMarker', 28, w / 2, 182, '#22284a', 176, rot=-1)
    return p.done()


def phone(K, rings):
    """on the pier between engine and nave: brass, wiped, and a card with an hour on it. "It isn't my line." """
    d, x = WD - .22, X(334)
    br, bk = flat('#f0b84a', .30, .7, .15), flat('#201c22', .35)
    g = G('phone')
    z0, z1 = Z(187.4, d), Z(161, d)
    g.box(x - .30, x + .30, d - .05, d, z0, z1, wood('#7a4426', .4, .3, .3))
    g.box(x - .33, x + .33, d - .07, d, z0 - .04, z0 + .01, wood('#5a3018', .4, .3, .3)), g.box(x - .33, x + .33, d - .07, d, z1, z1 + .04, wood('#5a3018', .4, .3, .3))
    zc = (z0 + z1) / 2
    g.rbox(x + .02, d - .11, zc - .34, .40, .12, .56, 0, br)
    g.lathe([(.145, 0), (.15, -.03), (.13, -.045)], x + .02, d - .17, zc - .02, bk, 24, 'y'), g.lathe([(0, -.05), (.07, -.05), (.085, -.045)], x + .02, d - .17, zc - .02, flat('#f4ecd8', .4), 18, 'y')
    for k in range(9):                                                        # finger holes
        t = .9 + k * .55
        g.lathe([(0, -.052), (.020, -.050)], x + .02 + .108 * math.sin(t), d - .17, zc - .02 + .108 * math.cos(t), flat('#f4ecd8', .4), 8, 'y')
    for s in (-1, 1):                                                         # two bells on top
        g.lathe([(.075, 0), (.06, .05), (0, .075)], x + .02 + s * .095, d - .11, zc + .23, br, 14)
        g.tube([(x + .02 + s * .11, d - .14, zc + .18), (x + .02 + s * .11, d - .22, zc + .21)], .018, br, 6)
    g.tube([(x - .18, d - .22, zc + .24), (x - .08, d - .22, zc + .235), (x + .12, d - .22, zc + .235), (x + .22, d - .22, zc + .24)], .036, bk, 10)
    for s in (-1, 1):
        g.lathe([(.05, 0), (.08, -.06), (.072, -.09), (0, -.08)], x + .02 + s * .20, d - .22, zc + .25, bk, 14)
    g.tube([(x - .18, d - .2, zc + .16), (x - .27, d - .2, zc - .05), (x - .25, d - .2, zc - .32), (x - .10, d - .18, zc - .40), (x + .02, d - .14, zc - .32)], .020, bk, 8)
    # the little lamp that says it rings
    lx, lz = X(349), Z(166, d - .08)
    g.lathe([(.10, .0), (.10, -.03), (.08, -.05)], lx, d - .02, lz, br, 18, 'y')
    g.tube([(lx, d - .02, lz - .09), (lx, d - .02, lz - .42), (x + .30, d - .02, lz - .46)], .014, bk, 6)
    g.build()
    q = G('phone lamp off')
    q.ball(lx, d - .09, lz, .070, flat('#6a2018', .2, .7), 14)
    q.build()
    geo.card(sixfifteen(), X(334.4), Z(152, d - .06), X(13), 14 / 26.63, d - .10, .8, .16, rot=.05, name='card solid sharp')
    if rings:
        with grab() as o:
            q = G('phone lamp noink')
            q.ball(lx, d - .09, lz, .076, emit('#ff7a3a', 7, 2.8), 14)
            q.build()
            lamp('POINT', (lx, d - .35, lz), 9, '#ff7a3a', .08)
        K.flicker('phone_bell', (338, 360, 156, 178), o, 'blink', period=.5, duty=.55, phase=0.)
        K.glow(349, 166, 22, '#ff8a4a', .24, link='phone_bell')


def build(K):
    ul.dark(K)
    for seed, f in ((201, hall), (202, ground), (203, goods), (204, engine), (205, nave), (206, banners), (207, office), (208, penroom), (209, east), (210, lamps), (211, front)):
        with own(K, seed):
            f(K)
    if K.state == 'lift_up':
        with aside(41):
            lift(K)
    if K.state in ('phone', 'phone_ring'):
        with aside(42):
            phone(K, K.state == 'phone_ring')
    K.add_ambient('dust_motes', NAVE, 110, w=240, h=130, rate=2.)
    K.add_ambient('paper', NAVE, 96, w=120, h=30, rate=.25)
    K.add_ambient('drip', 716, 40, rate=.4)
