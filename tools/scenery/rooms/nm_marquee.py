"""Marquee Strip: bulbs that run. The first street of the Neon Mile, just rained.

The picture: the ORPHEUM, one wide wall of light with its canopy, its tall sign and two beams in the clouds; left and right of it every house shouts in its own
colour, green, pink, yellow. At the far east end, behind the last taxi, the shouting stops: a low wall of pale stone, a gate of polished brass, one cold white lamp.
The light: the signs are the light. Warm white pours out of the canopy, the rest is orange, tube blue, chemist's green, club pink; between them plum darkness.

Small stories
* West: Greyline has bought No. 3 (notice, new plywood). On the second floor somebody has hung a bed sheet out of the window: STILL HERE. The old painted advert
  points the way to the ironworks.
* HOLE IN THE WALL: somebody really knocked a hole in the wall and sells doughnuts through it. Doughnut 35c, the hole 5c.
* ORPHEUM: the ladder still stands there, the last letters crooked, a coffee on the rung: BACK IN 5 MIN. A cobweb says otherwise. The box of spare letters explains the
  spelling of FIGHT NITE: OUT OF G. OUT OF H.
* SPARKY'S TV: a wall of sets that all play, with holes in it where the Saints helped themselves on Monday. SORRY. NO TUBES. ASK THE SAINTS. One set shows the street.
* The narrowest house of the Mile has five floors and no lift: groceries go up in a basket on a string.
* KEYS, a shop as wide as its door: ONE AT A TIME. BREATHE IN.
* The gate: VELVET STREET, RESIDENTS ONLY, and scratched into the clean stone: Says who? The rubbish of the street has been swept up to its border, in a straight line.
States: eli_gone_a, eli_gone_b (posters), velvet_open (one wing of the gate stands open)."""
import contextlib
import math
import random

from kit import art2d
from kit import marble as ms
from kit import neon as ne
from kit import props as kp
from kit import street as st
from kit.arch import *
from scn import geo
from scn.all import *

PREVIEW = ['nico', 'saints_brawler', 'tess', 'townb', 'saints_flanker']
STATES = dict(
    eli_gone_a=dict(region=(1080, 1110, 150, 206), requires='boss_rook'),
    eli_gone_b=dict(region=(68, 98, 152, 204), requires='boss_rook'),
    velvet_open=dict(region=(1660, 1720, 118, 232), requires='stage>=a4_uptown'),
)
MARK = 'PermanentMarker-Regular.ttf'
COLD = '#dfeaff'


@contextlib.contextmanager
def dice(K, seed):
    """a part with its own dice: a state changes nothing next door"""
    old, K.rng = K.rng, random.Random(seed)
    try:
        yield K.rng
    finally:
        K.rng = old


@contextlib.contextmanager
def swap(mod, **new):
    """lends a kit another part for the time of one call"""
    old = {k: getattr(mod, k) for k in new}
    for k, v in new.items():
        setattr(mod, k, v)
    try:
        yield
    finally:
        for k, v in old.items():
            setattr(mod, k, v)


# ================================================================================================= x 0..156: No. 3, bought by Greyline
def still_here(K):
    f = Face(0, 156, 34, brick('#6a4650', '#50343f', grime=1., soot=.5), trim=stone('#8a7888'), frame='#a898b0', name='number three')
    g = f.g
    f.cornice(brackets=3, h=.4)
    f.roof(1.9)
    f.band(146, .12, .07)
    for y in (52, 100):
        for i, u in enumerate((22, 58)):
            on = (u, y) == (58, 52)
            f.win(u, y, 18, 31, 'sash', 'person' if on else ('nets', 'bare', 'bare')[i + (y > 60)], on, '#ffb45c', '#c8783a', head='hood', who='townb')
    f.picture(art2d.mural('BELLWETHER', 'IRON', colors=('#e8d8c0', '#ffb890'), w=520, h=380, wear=.12, t3='<  IT HOLDS'), 112, 93, 2.75, 2.2, fade=.05, tint='#ffe8d8', glow=.10)
    # the door and what Greyline thinks of it
    f.stoop(46, 1.35, .36, 2, rail=False, style='panel', color='#4a3a4a', lit=False, number=3)
    for a, b in ((8, 24), (88, 150)):                                   # new plywood, the only new thing on this house
        g.box(X(a), X(b), -.05, .0, Z(206), Z(160), wood('#c8a470', grain=.6, grime=.15))
        for u in (a + 2, b - 2):
            for y in (163, 183, 203):
                g.ball(X(u), -.055, Z(y), .018, iron(), 6)
    f.lamp(68, 157, 'bulkhead', '#ffcf90', 45)
    f.pipe(154, 42)
    f.done()
    ne._tag('greyline|acquired', 46, 182, .94, .54, -.0, '#f0f2f4', '#3a4450', ms.FIRM, glow=.18)
    ne._tag('GOOD|FOR YOU.', 47, 196, .66, .40, -.03, '#f0e08a', '#28203a', MARK, -.06, .18)
    w = Face(0, 156, 34, name='bills')
    for i, (n, u, y, r) in enumerate((('fight', 104, 181, -.04), ('dance', 120, 182, .03), ('gig', 137, 181, -.02))):
        w.picture(art2d.poster(n), u, y, .46, .64, r, fade=.12, out=.066 + .004 * i)
    w.picture(ne._placard(('< IRONWORKS',), '#f0ece0', '#1c5a50', 340, 84), 18, 151, 1.24, .32, .0, out=.13, glow=.2)
    if K.state != 'eli_gone_b':
        w.picture(art2d.poster('missing'), 83, 180, .40, .56, .03, fade=.10)
    with grab() as o:
        q = G('sheet')
        x, z = X(45), Z(87, -.16)
        M = cloth('#efe8dc')
        q.sheet(lambda a, b: (x + (a - .5) * 2.1, -.16 - .03 * math.sin(a * 11) * b, z - b * .80 - .03 * math.sin(a * 3.14)), 14, 5, M)
        q.build()
        card(ne._placard(('STILL HERE',), '#efe8dc', '#c0283a', 300, 120, MARK, rim=False), x, z - .42, 1.90, .66, y=-.215, glow=.16, name='card sharp')
    K.sprite('sheet', 'sway', 45, 87, o, amp=1.4, speed=.7)
    q = G('roof things')
    chimney(q, 30, 34, 1.2, .8, 1.1, 3, smoke=True)
    aerial(q, 74, 34, 1.0, 1.7, .5)
    tank(q, 122, SY(Z(34) - .35, 2.0), 2.0, .72, 1.4, 1.0)
    # what is left of a home: carried down, not carried away
    st.boxes(q, 72, 218, 2)
    q.build()
    b = G('bin')
    st.bags(b, 10, 218, 3)
    b.build()
    K.glow(58, 66, 26, '#ffb45c', .12)


# ================================================================================================= x 156..300: HOLE IN THE WALL
def hole(K):
    B = ne._wall(4)
    f = ne._front(156, 300, 62, B)
    g, r = f.g, random.Random(8)
    for i, u in enumerate((180, 214, 250)):
        f.win(u, 80, 17, 29, 'sash', ('curtain', 'cat', 'tv')[i], i != 1, ('#ff9ac8', '#ffc880', '#9ad8ff')[i], '#7a4a7a', head='stone', power=0)
    u, y, rx, rz = 236, 171, X(27), .84
    cx, cz = X(u), Z(y)
    f.holes.append((cx - rx, cx + rx, cz - rz, cz + rz))
    pt = []
    n = 34                                                              # the broken edge: nobody ever tidied it up
    for i in range(n):
        a = 2 * math.pi * i / n
        k = r.uniform(.88, 1.0)
        pt.append((cx + rx * .97 * k * math.cos(a), cz + rz * .97 * k * math.sin(a), cx + rx * 1.46 * math.cos(a), cz + rz * 1.46 * math.sin(a)))
    for p, q in zip(pt, pt[1:] + pt[:1]):
        g.poly([(p[0], -.02, p[1]), (p[2], -.02, p[3]), (q[2], -.02, q[3]), (q[0], -.02, q[1])][::-1], B)
        g.poly([(p[0], -.02, p[1]), (q[0], -.02, q[1]), (q[0], .22, q[1]), (p[0], .22, p[1])], brick('#a86a5a', '#8a5048'))
    for i in range(0, n, 2):
        p = pt[i]
        g.rbox(p[0], -.05, p[1] - .04, .22, .12, .09, r.uniform(-.2, .2), brick(*(('#9a5a54', '#84484a'), ('#b8786a', '#9a5a54'))[i % 4 // 2]))
    s = Shop(g, cx - rx - .1, cx + rx + .1, cz + rz + .3, 1.7, roomwall('#e8a878', '#ffc070', 1.6, .4, 2.6), checker('#e8d8c0', '#c84a5a', .3, .25), flat('#8a6a5a'), y0=.3)
    s.lamps(120, '#ffd8a0')
    s.fill(70, '#ffe6d0')
    zc = cz - rz * .60
    g.box(cx - rx * 1.02, cx + rx * 1.02, -.34, .55, zc - .06, zc, wood('#c89058', grime=.2))
    for sd in (-1, 1):
        g.tube([(cx + sd * rx * .7, -.30, zc - .06), (cx + sd * rx * .7, -.02, zc - .42)], .02, iron(), 5)
    ice = ('#ff8ab8', '#6a3a24', '#fff0d8', '#ffd05a', '#8ad8c8')

    def nut(x, yy, z, rr, c, flat_=True):
        P = [(rr * .36, .0), (rr * .30, rr * .24), (rr * .52, rr * .50), (rr * .82, rr * .46), (rr, rr * .18), (rr * .9, 0)]
        ax = 'z' if flat_ else 'y'
        g.lathe(P if flat_ else [(a, -b) for a, b in P], x, yy, z, flat('#d89848', .6), 16, ax)
        P = [(rr * .32, rr * .28), (rr * .52, rr * .55), (rr * .80, rr * .50), (rr * .90, rr * .36)]
        g.lathe(P if flat_ else [(a, -b) for a, b in P], x, yy, z, flat(c, .25, .5), 16, ax)
    for i in range(12):                                                 # doughnuts on pegs, one peg empty
        x, z = cx - rx * .82 + rx * 1.64 * (i % 6) / 5, cz + .50 - .30 * (i // 6)
        if i != 7:
            nut(x, s.y1 - .06, z, .125, ice[(i * 3 + i // 6) % 5], False)
        else:
            g.rod((x, s.y1 - .1, z), (x, s.y1, z), .015, steel(), 6)
    for i, (a, m) in enumerate(((-.72, 3), (-.36, 2), (.80, 1))):
        for j in range(m):
            nut(cx + rx * a, -.10, zc + .09 * j, .15, ice[(i + j * 2) % 5])
    g.lathe([(.10, 0), (.12, .20), (.10, .24), (0, .24)], cx + rx * .42, -.12, zc, glass('#fff0e0', .2, dirt=0.), 14)     # a jar full of holes
    for i in range(12):
        g.ball(cx + rx * .42 + r.uniform(-.06, .06), -.12 + r.uniform(-.06, .06), zc + .03 + .013 * i, .032, flat('#d89848', .6), 7)
    living('baker', 'townd', cx - .06, .95, -.02, 'talk', 4, 3, wait=[4, 11], dress=2, glow=.6, clip=(u - 14, u + 14, 148, 184))
    f.done()
    with grab() as o:                                                   # a doughnut of glass; somebody has had a bite
        k = G('neon nut')
        x, z, dd = X(178), Z(145, -.16), -.20
        for rr, c in ((.40, ne.ORANGE), (.15, ne.ORANGE)):
            k.tube([(x + rr * math.cos(a), dd, z + rr * math.sin(a)) for a in (math.radians(55 + 290 * i / 26 if rr > .3 else 360 * i / 26) for i in range(27))], .018, ne.tube(c), 6)
        k.tube([(x + .40 * math.cos(math.radians(55 + a)) + b, dd, z + .40 * math.sin(math.radians(55 + a)) + c) for a, b, c in ((0, 0, 0), (0, -.11, -.02), (-14, -.10, -.03), (-28, -.12, -.04), (-42, -.10, -.02), (-55, -.11, .01), (-70, 0, 0))], .018, ne.tube(ne.ORANGE), 6)
        k.tube([(x + (.305 + .035 * math.sin(a * 6)) * math.cos(a), dd, z + (.305 + .035 * math.sin(a * 6)) * math.sin(a)) for a in (math.radians(62 + 262 * i / 50) for i in range(51))], .015, ne.tube(ne.MAGENTA), 6)
        k.build()
    b = G('nut tin')
    b.lathe([(.50, 0), (.50, -.10), (0, -.10)], x, -.05, z, paint('#3a1c44', .4, .3, .4), 30, 'y')
    b.build()
    gr = []
    for j in range(2):
        with grab() as q:
            k = G('neon sprinkles')
            for i in range(j, 14, 2):
                a = math.radians(70 + 245 * i / 13)
                k.rod((x + .22 * math.cos(a), dd - .01, z + .22 * math.sin(a)), (x + .27 * math.cos(a + .2), dd - .01, z + .27 * math.sin(a + .2)), .015, ne.tube((ne.YELLOW, ne.CYAN)[j]), 5)
            k.build()
        gr.append(q)
    ne.turns(K, 'sprinkles', gr, [(0, 1), (0,), (1,)], 1.4)
    light('POINT', (x, -.8, z), 34, ne.ORANGE, .2)
    ne.script(K, 'Hole in the Wall', 232, 124, .33, ne.MAGENTA, power=34, buzz=None, name='holescript', width=2.75)
    ne.vertical(K, 'EATS', 285, 60, 134, .78, ne.GREEN, '#14382e', border_=ne.YELLOW, power=70, name='eats')
    f = Face(156, 300, 62, name='board')
    f.picture(ne._placard(('DOUGHNUT 35c', 'THE HOLE 5c', 'BOTH 40c'), '#2c2430', '#f8ecd8', 250, 210, pc='#ffb060'), 182, 183, .95, .78, .02, glow=.25, out=.03)
    f.g.build()
    q = G('crumbs')
    st.pigeon(q, 214, -.30, 0.)
    st.pigeon(q, 223, -.42, 0., flip=True)
    st.standpipe(q, 164, 217.5)
    q.build()
    q = G('roof things')
    aerial(q, 176, 62, 1.0, 1.5, .4, 'v')
    roofvent(q, 206, 62, 1.2, 'hood')
    q.build()
    ne.washline(K, 214, 268, 44, 3, 1.0, name='wash')
    K.glow(236, 170, 54, '#ffc070', .16)


# ================================================================================================= x 300..690: the ORPHEUM
def orpheum(K):
    ne.cinema(K, 300, 688, 50, who='towna', tower=(20, 114))
    # the ladder, still standing there
    u, W_ = 690, wood('#c89a5a', grime=.3)
    g = G('ladder')
    x, d0, d1, zt = X(u), -.56, -.10, Z(122)
    at = lambda t: (d0 + (d1 - d0) * t, zt * t)
    for sd in (-1, 1):
        a, b = at(0), at(1)
        g.tube([(x + sd * .21, a[0], a[1]), (x + sd * .17, b[0], b[1])], .032, W_, 6)
    for i in range(1, 12):
        a = at(i / 12)
        g.rod((x - .21, a[0], a[1]), (x + .21, a[0], a[1]), .02, W_, 6)
    a = at(5 / 12)                                                       # his coffee, a long time ago
    g.box(x - .17, x + .17, a[0] - .16, a[0] + .02, a[1] + .02, a[1] + .04, W_)
    g.lathe([(.045, 0), (.055, .12), (.045, .12), (0, .09)], x + .07, a[0] - .08, a[1] + .04, flat('#f0ece4', .4), 12)
    g.box(X(697), X(719), -.50, -.16, 0, .40, flat('#b08a58', .9))       # the box of letters
    for i, (c, k, t) in enumerate((('E', -.17, .2), ('X', .02, -.3), ('Q', .17, .15))):
        text(c, X(708) + k * 1.4, .48, .24, paint('#1a1420' if i != 1 else '#c81a2a', .4, .1, .2), 'BebasNeue-Regular.ttf', y=-.32, ext=.01, rot=t)
    c = at(10.4 / 12)
    for i in range(5):                                                   # and the spider's opinion of five minutes
        g.wire((x - .17 + .05 * i, c[0] - .02, c[1] + .1), (x + .17, c[0] - .02, c[1] - .16 + .05 * i), .02, .0035, flat('#d8d0e0'))
    g.build()
    ne._tag('OUT OF G.|OUT OF H.', 708, SY(.20, -.51), .74, .38, -.512, '#f0e8d4', '#28203a', MARK, 0., .2)
    ne._tag('BACK IN|5 MIN', 690, SY(at(7.6 / 12)[1], at(7.6 / 12)[0] - .04), .66, .46, at(7.6 / 12)[0] - .05, '#f0e08a', '#c0283a', MARK, .06, .25)


# ================================================================================================= x 700..984: pizza, SPARKY'S
def sparkys(K):
    tv, wall_, k = ne._tv, ne.tvwall, [0]
    gone = {3, 4, 8, 11}                                          # the Saints walked in on Monday

    def _tv(g, x, y, z, w=.58, kind=0, ears=False):
        k[0] += 1
        if k[0] - 1 not in gone:
            return tv(g, x, y, z, w, kind, ears)
        g.box(x - w * .46, x + w * .46, y + .02, y + .34, z + .001, z + .004, flat('#8a86a8', .9))                              # a clean place in the dust
        g.tube([(x - .16, y + .30, z + .30), (x - .10, y + .1, z + .02), (x + .08, y - .02, z + .02), (x + .12, y - .08, z - .15)], .009, rubber(), 5)
        return None

    def tvwall(K, sets, channels=None, **q):
        p = [(a, b) for a, b in zip(sets, channels) if a]
        wall_(K, [a for a, _ in p], [b for _, b in p], glow=2.2, **q)
    script = ne.script
    with swap(ne, _tv=_tv, tvwall=tvwall, script=lambda K, t, *a, **q: script(K, 'TV  ' + t, *a, **q)):
        ne.tvshop(K, 832, 984, 46, wall=ne._wall(1))
    ne._tag('SORRY. NO TUBES.|ASK THE SAINTS.', 916, 190, 1.62, .56, .10, '#fff6e0', '#a01830', MARK, .03, .85)
    # the drawer cabinet for radio tubes, every drawer open, every drawer empty
    ne._tag('SETS|MISSED', 965, 187, .72, .46, .07, '#28306a', '#ffd83a', glow=.3)


# ================================================================================================= x 984..1022: the narrowest house of the Mile
def narrow(K):
    f = Face(984, 1022, -40, brick('#8a5a5a', '#6e444c', grime=.8), trim=stone('#b8a0b0'), frame='#e0d0d8', name='narrow house')
    g = f.g
    for i, y in enumerate((-22, 21, 64, 107)):
        f.win(1003, y, 17, 28, 'sash', ('lamp', 'curtain', 'person', 'nets')[i], i != 1, ('#ffc880', '#ff9ac8', '#ffb45c', '#9ad8ff')[i], '#4a7a72', head='hood', power=0, who='townd')
        f.band(y + 40, .07, .05)
    f.door(1003, .98, 2.05, 'panel', '#2f6a64', transom=.34, lit=True, glow='#ffd090', number=44)
    f.quoins(h=.34, w=(.16, .10))
    for i in range(5):                                                   # five bells, five names
        g.box(X(1016), X(1019.6), -.03, .0, Z(182 + i * 3.2) - .045, Z(182 + i * 3.2) + .045, brass())
    f.done()
    ne._tag('5 FLOORS|NO LIFT', 1003, 183, .80, .46, .09, '#f4ecd8', '#1c5a50', glow=.25)
    x, top = X(1012), Z(92, -.34)
    g = G('beam')
    g.box(x - .03, x + .03, -.42, 0., top + .02, top + .08, wood('#8a6a4a'))
    g.lathe([(.07, -.03), (.07, .03)], x, -.34, top - .02, iron(), 12, 'y')
    g.build()
    with grab() as rope:
        q = G('rope noink')
        q.box(-.008, .008, -.348, -.332, -1., 0., flat('#e8d8b0', .8))
        ro = q.build()
    with grab() as bask:
        q = G('basket')
        q.lathe([(.13, 0), (.19, .20), (.21, .20), (.17, .18), (0, .10)], 0, 0, 0, wood('#b8843c', grime=.2), 14)
        for sd in (-1, 1):
            q.tube([(sd * .18, 0, .20), (0, 0, .42)], .008, flat('#e8d8b0', .8), 5)
        q.rod((-.05, 0, .14), (-.13, .02, .40), .026, flat('#e8b870', .8), 7)
        q.ball(.05, -.04, .22, .06, flat('#d83a3a', .4), 9)
        q.ball(.11, .02, .21, .05, flat('#6ab04a', .4), 9)
        q.ball(-.02, .03, .23, .06, flat('#ffb040', .4), 9)
        ba = q.build()

    def haul(i):
        z = top - .66 - (top - .62 - .95) * i / 9
        ba.location = (x, -.34, z)
        ba.rotation_euler = (0, 0, .25 * (i % 3 - 1))
        ro.location = (x, 0, top)
        ro.scale = (1, 1, top - z - .42)
    K.anim('basket', (1005, 1021, 92, SY(1.0, -.34) + 2), 10, 5, haul, mode='pingpong', wait=[4, 12])


# ================================================================================================= x 1222..1260: KEYS
def keys(K):
    f = Face(1222, 1260, 112, ne._wall(3), trim=stone('#a08aa4'), frame='#c8a040', name='key shop')
    g = f.g
    f.coping(h=.14)
    f.roof(1.7)
    x0, x1, z0, z1 = f.hole(1229, 1253, 147)
    s = Shop(g, x0, x1, z1 + .2, 1.3, roomwall('#c89a4a', '#ffc860', 1.5, 0., 2.6), wood('#6a4a34'), flat('#4a3a34'), y0=.3)
    s.lamps(60, '#ffd890', 1)
    s.fill(40)
    r = random.Random(4)
    for j in range(7):                                                   # a thousand keys and one of them is yours
        for i in range(7):
            x, z = s.x0 + .08 + (s.x1 - s.x0 - .16) * i / 6, 2.42 - .17 * j
            c = brass() if r.random() < .6 else steel()
            g.lathe([(.032, 0), (.032, -.012), (0, -.012)], x, s.y1 - .02, z, c, 8, 'y')
            g.box(x - .008, x + .008, s.y1 - .03, s.y1 - .018, z - .10, z, c)
    g.box(x0, x1, .05, .30, 0, .92, paint('#c8382e', .4, .4, .4))        # half a door is a counter
    g.box(x0 - .04, x1 + .04, -.10, .34, .92, .97, wood('#c8a070'))
    for a, b in ((x0 - .07, x0), (x1, x1 + .07)):
        g.box(a, b, -.06, .1, 0, z1 + .07, paint('#d8a83a', .4, .4, .4))
    g.box(x0 - .07, x1 + .07, -.06, .1, z1, z1 + .07, paint('#d8a83a', .4, .4, .4))
    f.done()
    living('keyman', 'townc', (x0 + x1) / 2, .75, 0., 'idle', 6, 4, dress=5, glow=.6, clip=(1229, 1253, 148, 190))
    ne._tag('ONE AT A TIME|BREATHE IN', 1241, 201, .74, .36, .035, '#f4ecd8', '#28203a', glow=.3)
    ne.word(K, 'KEYS', 1241, 129, .40, ne.ORANGE, face='#5a2a1c', width=1.10, power=40, name='keys')
    with grab() as o:                                                    # the key to nothing in particular
        q = G('big key')
        x, z, m = X(1241), Z(76, .5), brass()
        q.ring(x, .5, z - .20, .12, .20, .46, .52, m, 24)
        q.box(x - .035, x + .035, .46, .52, z - 1.05, z - .38, m)
        q.box(x + .03, x + .19, .46, .52, z - 1.05, z - .95, m)
        q.box(x + .03, x + .15, .46, .52, z - .88, z - .80, m)
        q.build()
    q = G('gallows')
    q.tube([(X(1225), .5, Z(112, .5) - .3), (X(1225), .5, z + .10), (X(1243), .5, z + .10)], .03, iron(), 6)
    q.build()
    light('POINT', (X(1236), -.5, z - .3), 22, '#ffd8a0', .15)
    K.sprite('bigkey', 'sway', 1241, 76, o, amp=4, speed=.8)


# ================================================================================================= x 1500..1640: HARBOUR CABS under a fire escape
def cabs(K):
    f = ne._front(1500, 1640, 28, ne._wall(2))
    g, r = f.g, R()
    for j, y in enumerate((38, 86)):
        for i, u in enumerate((1526, 1572, 1614)):
            f.win(u, y, 18, 30, 'sash', (('nets', 'fan', 'curtain'), ('blind', 'person', 'plant'))[j][i], (i + j) % 3 != 0, ('#ffb45c', '#ff9ac8', '#9ad8ff')[(i + 2 * j) % 3], '#4a4a8a', head='stone', power=0, who='towna')
    f.escape(1558, 1630, (72, 122), ladder=False)
    f.band(142, .12, .08, paint('#5a2a7a', .4, .3, .4))
    s = ne._room(f, 1514, 1570, 152, 197, 1.7, '#8a7ac0', '#ffc880', 1.2, None, 80, '#ffd8a0', base_mat=paint('#e8b428', .4, .4, .5), frame='#e8b428', fill=60)
    c = (s.x0 + s.x1) / 2
    g.box(s.x0, s.x1, s.y0 + .15, s.y0 + .55, 0, .74, paint('#6a4a8a', .4, .3, .3))
    g.box(s.x0, s.x1, s.y0 + .10, s.y0 + .58, .74, .79, wood('#a87848'))
    for i in range(3):                                                   # three telephones: one for each excuse
        x = s.x0 + .30 + i * .26
        P = flat(('#c8302e', '#e8e0d0', '#2a2430')[i], .3, .5)
        g.box(x - .09, x + .09, s.y0 + .20, s.y0 + .40, .79, .87, P)
        g.tube([(x - .11, s.y0 + .28, .92), (x + .11, s.y0 + .28, .92)], .026, P, 7)
        g.lathe([(.05, 0), (.05, -.012), (0, -.012)], x, s.y0 + .195, .84, flat('#f0ece0'), 10, 'y')
    for i in range(8):                                                   # car keys nobody has come for
        x = s.x0 + .2 + i * .2
        g.lathe([(.03, 0), (.03, -.01), (0, -.01)], x, s.y1 - .02, 1.72, brass(), 8, 'y')
        g.box(x - .03, x + .03, s.y1 - .03, s.y1 - .02, 1.56, 1.69, flat(('#c8302e', '#e8b428', '#3a8ab8')[i % 3]))
    ne._tag('5 MIN =|20 MIN', U(s.x0) + 15, SY(1.30, s.y1 - .04), .84, .52, s.y1 - .04, '#f4ecd8', '#5a2a7a', glow=.5)
    living('dispatch', 'towna', c + .34, s.y0 + .92, -.34, 'talk', 4, 3, wait=[3, 9], dress=6, glow=.6, clip=(1540, 1566, 154, 190), flip=True)
    f.door(1590, 1.0, 2.08, 'glass', '#e8b428', lit=True, glow='#ffc880', sign='DRIVERS')
    ne._behind(f, 1590, seed=2)
    f.done()
    ne._tag('HARBOR CABS', 1542, 142, 1.66, .26, -.10, '#e8b428', '#28203a', 'Bungee-Regular.ttf', 0., .5)
    f = Face(1500, 1640, 28, name='rates')
    f.picture(art2d.board(('WHERE TO?', 'HARBOR 4.00', 'HOME 3.00', 'AWAY 2.50'), '#1c1830', '#ffcf6a', '#f0e6d4', 330, 330), 1621, 168, 1.12, 1.12, glow=.35, out=.03)
    for i, (n, u, t) in enumerate((('fight', 1616, .03), ('dance', 1631, -.04))):
        f.picture(art2d.poster(n), u, 200, .42, .60, t, fade=.2, out=.016 + i * .004)
    f.picture(art2d.graffiti('JETT', 'tag', ('#c070ff', '#5ae0e0', '#1c1420'), 3), 1621, 197, 1.05, .46, .06, out=.035)
    f.g.build()
    ne.vertical(K, 'TAXI', 1523, 48, 130, .84, ne.VIOLET, '#2a1a58', border_=ne.YELLOW, power=80, name='taxi')
    q = G('roof things')
    hut(q, 1600, 28 - 14, 1.6, 1.7, 1.7)
    aerial(q, 1546, 28, 1.0, 1.4, .3)
    q.build()
    q = G('chair')
    st.chair(q, 1531, 218, '#3a8a9a', kind='folding')
    q.build()
    K.glow(1542, 175, 44, '#ffc880', .12)


# ================================================================================================= x 1640..1760: the gate to the rich quarter
def velvet(K, open_):
    A, B, P1 = 1672., 1708., 1757.
    W_, T, Au = ms.white('#d2d2dc', (.9, .42)), ms.white('#e2e2ea'), ms.gilt()
    # the street behind: one white house, the same window again and again
    h = Face(1628, 1800, 40, ms.white('#666e96', (1.1, .55)), d=4.4, trim=ms.white('#7c84aa'), frame='#8e96b8', name='white house')
    for y in (60, 110):
        for u in (1652, 1690, 1728, 1766):
            h.win(u, y - 0, 17, 31, 'sash', 'curtain', True, '#a8bce8', '#8a98c0', head='stone', power=0)
    h.band(101, .10, .07)
    h.cornice(h=.36, proj=.3, teeth=False)
    h.roof(1.7)
    h.done()
    g = G('garden')
    g.quadz(X(1640), X(1800), .02, 4.4, .006, ms.wetstone('#8a90a6', 1.0, 2.0, .35))
    H = leaf('#1f4a3c', '#2f6a50')
    q = G('hedge noink')
    for a, b, d0, d1, z in ((1641, 1670, .55, 1.1, 1.75), (1646, 1760, 2.4, 3.3, 2.0)):
        g.box(X(a), X(b), d0, d1, 0, z, flat('#1a3a32', .95))
        r = random.Random(a)
        for i in range(int((b - a) * 5)):                                # clipped with a spirit level
            x, zz = X(r.uniform(a, b)), r.uniform(.1, z)
            q.leaves(x, d0 - .01, zz - .03, .05, .05, H, 3, .055)
    q.build()
    # the low wall
    g.box(X(1641), X(A - 7), 0., .32, 0, 1.22, W_)
    g.box(X(1640.4), X(A - 6), -.05, .37, 1.22, 1.32, T)
    g.box(X(1641), X(A - 7), -.04, .0, 0, .20, T)
    g.box(X(A - 7.5), X(A), -.05, .42, 0, 2.30, W_)                      # the slim pier with its stone ball
    g.box(X(A - 9), X(A + 1), -.10, .47, 2.30, 2.40, T)
    g.ball(X(A - 3.8), .18, 2.60, .19, T, 18)
    g.box(X(B), X(P1), -.05, .42, 0, 3.0, W_)                            # the broad one with the plates
    g.box(X(B - 1.2), X(P1 + 1.2), -.10, .47, 3.0, 3.12, T)
    g.box(X(B), X(P1), -.09, -.05, 0, .22, T)
    g.box(X(A), X(B), -.02, .30, .0, .015, Au)
    g.build()
    for t, y, hh, bg, fg in (('VELVET STREET', 143.5, .32, '#1c3a7a', '#f6f8ff'), ('RESIDENTS ONLY', 153.5, .28, '#f6f8ff', '#1c3a7a')):
        ne._card(art2d.label(t, bg, fg, 'BebasNeue-Regular.ttf', 480, int(480 * hh / 1.52)), 1732.5, y, 1.52, hh, -.065, .38)
    text('Says who?', X(1731), Z(166, -.055), .25, flat('#4a4a5c', .9), MARK, y=-.056, ext=.002, bev=0, rot=.05, width=1.05, name='text sharp')
    # the gate: two wings of polished brass
    g, m = G('brass gate'), (X(A) + X(B)) / 2

    def wing(hx, sd, turned):
        """hx = the hinge; sd = direction towards the middle; turned = angle it stands open, away from us"""
        c, s_ = math.cos(turned), math.sin(turned)
        w = m - X(A) - .015
        P = lambda a, z: (hx + sd * a * c, .16 + a * s_, z)
        for i in range(6):
            a = .035 + (w - .06) * i / 5
            zt = 1.92 + .30 * (a / w) ** 1.6
            g.tube([P(a, .05), P(a, zt)], .024 if i in (0, 5) else .013, Au, 7)
            q0 = P(a, zt)
            g.lathe([(.024, 0), (.030, .04), (0, .12)], *q0, Au, 8)
        for z in (.10, .72, .78, 1.80):
            g.tube([P(.03, z), P(w - .02, z)], .017, Au, 6)
        for cz, rr in ((1.30, .20), (.42, .13)):
            g.tube([P(w * .5 + rr * math.cos(t), cz + rr * math.sin(t)) for t in (2 * math.pi * k / 18 for k in range(19))], .014, Au, 6)
        g.tube([P(w * .5 + (.05 + .008 * k) * math.cos(k * .55), 1.30 + (.02 + .008 * k) * math.sin(k * .55)) for k in range(17)], .012, Au, 5)
    wing(X(A), 1, 0.)
    wing(X(B), -1, math.radians(76) if open_ else 0.)
    if not open_:
        g.lathe([(.055, 0), (.055, -.03), (0, -.03)], m, .13, 1.02, Au, 16, 'y')
    g.build()
    # box tree in its pot, clipped into two balls
    g, r = G('pot'), random.Random(5)
    x, d = X(1653), -.30
    g.box(x - .22, x + .22, d - .20, d + .20, .02, .42, ms.white('#e8e8f0'))
    g.box(x - .25, x + .25, d - .23, d + .23, .42, .48, ms.white('#e8e8f0'))
    g.rod((x, d, .48), (x, d, 1.2), .025, wood('#5a4030'), 7)
    for z, rr in ((.78, .30), (1.28, .22)):
        g.ball(x, d, z, rr, flat('#1f4236', .95), 18)
    g.build()
    q = G('box tree noink')
    for z, rr in ((.78, .30), (1.28, .22)):
        for i in range(int(rr * 900)):
            a, b = r.uniform(0, 2 * math.pi), math.asin(r.uniform(-1, 1))
            q.leaves(x + rr * math.cos(a) * math.cos(b), d - rr * abs(math.sin(a)) * math.cos(b), z + rr * math.sin(b) - .02, .02, .03, leaf('#2f6a50', '#4a8a68'), 2, .045)
    q.build()
    # one clean lamp
    g, x, z = G('lamp'), X(1732.5), 3.12
    g.lathe([(.10, 0), (.05, .05), (.035, .20), (.09, .24)], x, .16, z, Au, 14)
    g.lathe([(.09, .24), (.21, .42), (.21, .48), (.12, .66), (0, .70)], x, .16, z, emit(COLD, 6., 2.6), 18)
    g.lathe([(.125, .66), (.06, .74), (0, .82)], x, .16, z, Au, 14)
    g.build()
    ms.bulb(x, -.55, z + .1, 85, COLD, .12)
    light('AREA', (X(1684), -1.5, 1.7), 26, '#ffd9a0', .9, (math.radians(84), 0, 0), .9)
    ms.bulb(X(1690), 1.4, 2.5, 26, COLD, .2)                             # and more of the same light behind the bars
    light('AREA', (X(1700), 2.2, 6.2), 70, '#c8d8ff', 3.4, (math.radians(38), 0, 0), 1.)
    K.glow(1732, 118, 46, COLD, .20)
    # the border: swept up to here, not a finger's breadth further
    g = G('clean stone flat noink')
    g.box(X(1641), X(1800), D(243.5), -.0, .003, .010, ms.wetstone('#7e7c98', 1.1, 3.2, .3))
    g.build()
    q = G('swept noink')
    r = random.Random(11)
    for i in range(46):
        d = r.uniform(D(240), D(218))
        q.rbox(X(1638.5 - abs(r.gauss(0, 1.7))), d, .004, r.uniform(.04, .13), r.uniform(.05, .16), .012, r.uniform(0, 3), flat(r.choice(('#d8d0c0', '#c84a4a', '#e8c860', '#7a88a8', '#a08aa0')), .8))
    q.build()


# ================================================================================================= ground, cables, foreground
def ground(K):
    ne.street(K, drains=(210, 800, 1330), steam=((1246, 300),))
    for u, y, w, h in ((116, 296, 36, 6), (204, 279, 44, 7), (444, 296, 34, 7), (775, 268, 40, 6), (1284, 275, 40, 7), (1620, 280, 36, 6)):
        st.puddle(K, u, y, w, h, alpha=.20)
    st.words(K, 'TAXI', 1560, 268, 62, 15, '#b8a080')
    st.litter(K, 0, 1636, 34)
    st.splat(K, 352, 318, 26, 6, i=1)
    q = G('stubs noink')                                                 # ticket stubs along the carpet
    r = random.Random(3)
    for i in range(26):
        q.rbox(X(r.gauss(494, 34)), D(r.uniform(222, 242)), .016, .07, .10, .004, r.uniform(0, 3), flat(r.choice(('#e8a0a8', '#e8d8b0', '#a8c0d0')), .8))
    q.build()


def overhead(K):
    g = G('cables')
    for a, b, sag in (((0, 60, -.2), (156, 74, -.2), .4), ((156, 74, -.2), (304, 60, -.2), .5), ((686, 64, -.1), (984, 40, -.2), .9), ((700, 74, -.1), (900, 50, -.2), .5),
                      ((1022, 30, -.1), (1262, 66, -.1), 1.0), ((1222, 74, .4), (1262, 80, .4), .15), ((1498, 62, -.1), (1262, 70, -.1), .7)):
        g.wire((X(a[0]), a[2], Z(a[1], a[2])), (X(b[0]), b[2], Z(b[1], b[2])), sag, .011)
    g.build()


def umbrella(g, x, d, z, r, c, c2=None):
    n = 8
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        m = cloth(c if i % 2 or not c2 else c2)
        for (r0, z0), (r1, z1) in zip(((.0, .44), (.45, .36), (.80, .17)), ((.45, .36), (.80, .17), (1., .0))):
            g.poly([(x + r * r0 * math.cos(a), d + r * r0 * math.sin(a), z + z0 * r), (x + r * r1 * math.cos(a), d + r * r1 * math.sin(a), z + z1 * r),
                    (x + r * r1 * math.cos(b), d + r * r1 * math.sin(b), z + z1 * r), (x + r * r0 * math.cos(b), d + r * r0 * math.sin(b), z + z0 * r)], m)
    g.rod((x, d, z + .40 * r), (x, d, z + .58 * r), .015, steel(), 6)
    g.rod((x, d, z - 1.), (x, d, z + .4 * r), .012, steel(), 6)


def front(K):
    """dark things on the near pavement: people who wait for the last show under umbrellas, a cab, a car"""
    for name, us, cs in (('umbrellas', (0., .95), (('#3a2a6a', None), ('#7a2440', '#c8b8c8'))), ('umbrella', (0.,), (('#1c4a5a', '#c89a3a'),))):
        u = {'umbrellas': 250, 'umbrella': 1090}[name]
        with grab() as o:
            g = G('fg ' + name)
            for i, (a, c) in enumerate(zip(us, cs)):
                x, d, z = X(u) + a, D(398) - .2 * i, 1.92 + .20 * i
                umbrella(g, x, d, z, .92 - .08 * i, *c)
                C = cloth(('#2a2438', '#4a2a3a')[i])                      # the coat of whoever waits under it
                g.lathe([(.40, 0), (.34, 1.0), (.36, 1.38), (.24, 1.54), (.09, 1.60), (0, 1.60)], x + .10, d + .1, z - 2.16, C, 14)
                g.ball(x + .10, d + .1, z - .40, .19, flat('#3a2a30', .8), 12)
            g.build()
        K.front(name, [(u, 398)], o, parallax=1.28, fade=True)
    for name, u, c, flip in (('fgcab', 1430, '#e8b028', -1), ('fgcar', 800, '#5a3a8a', 1)):
        with grab() as o:
            g = G('fg ' + name)
            kp.car(g, X(u), D(378), c, kind='sedan', flip=flip)
            if name == 'fgcab':
                g.box(X(u) - .26, X(u) + .26, D(378) + .6, D(378) + .8, 1.30, 1.46, emit('#ffd878', 3., 1.7))
            g.build()
        K.front(name, [(u, 388)], o, parallax=1.25, fade=True)
    st.fg_plants(K, [(1716, 394)], 2.0, name='tidyplants', flowers=False, parallax=1.3, fade=True)


def roofs(K):
    # the smoke of the pizza oven, a tank, the tonic nobody at Rosa's recommends, supper on the roof of the club
    q = G('roof things')
    chimney(q, 716, 74, 1.1, 1.0, 1.5, 2, smoke=True)
    tank(q, 788, SY(Z(74) - .35, 1.9), 1.9, .70, 1.3, 1.1, wood('#8a5a4a'))
    roofvent(q, 756, 74, 1.1, 'turbine')
    billboard(q, 1050, 1160, 14, 46, ne._placard(("DR. WIMPLE'S TONIC", 'IT DOES THINGS'), '#ffe8b8', '#1c5a50', 880, 256, pc='#a81e3a'), 1.2, .5, 3)
    light('AREA', (X(1105), .5, Z(46, .5) + .1), 42, '#ffe0b0', 3.4, (math.radians(115), 0, 0), .3)
    roofvent(q, 1184, 58, 1.0, 'hood')
    aerial(q, 1036, 58, 1.0, 1.3, .6)
    chimney(q, 1282, 55, 1.1, .8, 1.0, 3, smoke=True)
    chimney(q, 1478, 55, 1.1, .7, 1.2, 2)
    y = .9
    z = Z(55) - .35
    q.lathe([(.05, 0), (.05, .72), (.42, .74), (.42, .78), (0, .78)], X(1392), y, z, cloth('#f0e8e0'), 18)
    q.lathe([(.03, .78), (.03, .92), (0, .94)], X(1392), y - .1, z, emit('#ffd070', 6, 3.), 8)
    q.build()
    living('supper', 'townb', X(1374), y + .1, z, 'talk', 4, 3, wait=[4, 12], dress=7, glow=.5, clip=(1362, 1386, 6, 48))
    person('townd', X(1410), y + .1, z, 'idle', 0, flip=True, glow=.5, dress=4)
    ne.stringlights(K, 1288, 1474, 30, 26, .45, .30, ('#ffd890', '#ffb06a', '#ff9ac0'), 1.0, name='supperlights', power=30)


def build(K):
    st_open = K.state == 'velvet_open'
    ground(K)
    with dice(K, 101):
        still_here(K)
    with dice(K, 102):
        hole(K)
    with dice(K, 103):
        orpheum(K)
    with dice(K, 104):
        ne.pizza(K, 689, 832, 74, wall=ne._wall(4), who='townb')
    with dice(K, 105):
        sparkys(K)
    with dice(K, 106):
        narrow(K)
    with dice(K, 107):
        ne.pharmacy(K, 1022, 1222, 58, door=1120, cross_=1206, wall=stucco('#8a9a98', .8, .5, '#6a7a7a'), who='towna')
        if K.state != 'eli_gone_a':
            Face(1022, 1222, 58, name='poster').picture(art2d.poster('missing'), 1096, 179, .42, .58, -.03, fade=.05, glow=.25, out=.05)
    with dice(K, 108):
        keys(K)
    with dice(K, 109):
        ne.lounge(K, 1260, 1500, 55, door=1390, bouncer='townc')
    with dice(K, 110):
        cabs(K)
    with dice(K, 111):
        velvet(K, st_open)
    with dice(K, 112):
        overhead(K)
        roofs(K)
        front(K)
    K.add_life('pigeons', x=222, y=226, count=3)
    K.add_ambient('drip', 560, 160, w=200)
    K.add_ambient('steam', 236, 146)
    K.add_ambient('paper', 900, 300, w=500)
    # what stands still: next to every sign that stutters there is one that does not
    still = ('slice', 'pianist', 'bass', 'pharmacy1', 'wash_2', 'sax1318', 'sparkys', 'pizza7', 'cocktail', 'keys')
    for lot in (K.flickers, K.anims, K.sprites):
        lot[:] = [q for q in lot if not q['name'].startswith(still)]
    names = {q['name'] for q in K.flickers + K.anims + K.sprites}
    for q in K.glows:
        if q.get('link') and q['link'] not in names:
            q.pop('link')
