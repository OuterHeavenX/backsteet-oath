"""Single things of the fair, the crane night and the dawn (make.py thing fair [names]): stall_things.gd, crane.gd, crane_rig.gd and dawn.gd move them about.

Things marked (up) hang at their middle: they are photographed UP units over their foot, the script draws them at Vector2(0, UP).

walrus          the prize: fat, two buttons that never matched, one tusk sewn on again. Frames: 0 from the front, 1 on somebody's arm
plate_rack      the folding rack in the lanes of Milk Bottle Alley; rack_plate (up): its plates, eight frames, no two from the same kitchen
champion_slate  the board beside the high striker; the name on it is written by the game
tin_duck        five of them, the second one in a tie; duck_pond and duck_waves: the water behind and before them
paper_cup (up), blanket_lie, blanket_sit (patchwork, tartan, horse blanket, squares, a piece of awning), nap_box (what Birdie sleeps on), gift_foil, gift_spanner, chain_link (up): the crane night
breakfast       the table at the gate of the pier, four frames; ledger (up; shut, open, stamped), dots_plate, two_coins, old_ticket (up): the dawn;
                dots_change: the plate from above and large, frame 1 is the second coin alone
dukes_ladder    a new pane for Rosie; tow_truck: the fence leaves town; sea_board, sea_pots, pips_hammer (up): TO THE SEA, eight letters by eight people"""
import math
import random

import bpy

from kit import fair as fa
from kit import marble as ms
from kit import props as pr
from kit import vehicles as vh
from kit.arch import *
from scn import geo
from scn.all import *

UP = 26.63                                                         # one metre
BUNGEE, SLAB, NARROW, MARKER, ROCK, SHRIK = ('Bungee-Regular.ttf', 'AlfaSlabOne-Regular.ttf', 'BebasNeue-Regular.ttf', 'PermanentMarker-Regular.ttf',
                                            'RockSalt-Regular.ttf', 'Shrikhand-Regular.ttf')
MID, FAIR = 'bw_midway@open', dict(room='bw_midway@open')
DAWN, DARK, EVE = dict(room='bw_wheel@sunrise'), dict(room='bw_wheel@dark'), dict(room='oq_kettle@evening')


def key(x, y, z, power=26, c='#ffe2b8', size=.5, dx=-1., dy=-2.2, dz=1.5):
    """a soft lamp for something small, from the left in front of it: the lamps of its stall are not in the picture"""
    q = light('AREA', (x + dx, y + dy, z + dz), power, c, size, (math.radians(52), 0, math.radians(-24 if dx < 0 else 24)), size)
    q.visible_glossy = False


def tip(g, start, ang, cx, cz):
    """tilts everything built since vertex `start` sideways"""
    c, s = math.cos(ang), math.sin(ang)
    g.v[start:] = [(cx + (a - cx) * c - (h - cz) * s, b, cz + (a - cx) * s + (h - cz) * c) for a, b, h in g.v[start:]]


def lean(g, start, ang, cy, cz):
    """tilts everything built since vertex `start` towards us (its upper side becomes visible)"""
    c, s = math.cos(ang), math.sin(ang)
    g.v[start:] = [(a, cy + (b - cy) * c - (h - cz) * s, cz + (b - cy) * s + (h - cz) * c) for a, b, h in g.v[start:]]


def words(t, x, z, h, c, y, font=BUNGEE, rot=0., w=None, name='text sharp noink', k=0.):
    text(t, x, z, h, fa.lum(c, k) if k else flat(c, .7), font, y, .004, .0, width=w, rot=rot, name=name)


# ================================================================================================ the walrus
def walrus(K, i):
    x, y, s = X(K.u), D(K.y), .640
    fur, pale, felt, red = cloth('#9cb4e0'), cloth('#f3ead9'), cloth('#fffaf0'), cloth('#e0342e')
    ink, thread, navy = flat('#1c1826', .25), flat('#33264a', .7), flat('#26386e', .7)
    g = G('walrus')
    V = lambda a, q, h: (x + a * s, y + q * s, h * s)
    b = lambda a, q, h, r, m, rz=None, ry=None, n=22: g.ball(*V(a, q, h), r * s, m, n, rz=(rz or r) * s, ry=(ry or r) * s)
    t = lambda pts, r, m, n=6: g.tube([V(*p) for p in pts], [q * s for q in r] if isinstance(r, (list, tuple)) else r * s, m, n)
    g.lathe([(0, 0), (.27 * s, 0), (.41 * s, .045 * s), (.480 * s, .15 * s), (.470 * s, .28 * s), (.400 * s, .41 * s), (.29 * s, .52 * s), (.18 * s, .58 * s)], x, y, 0, fur, 30)
    b(0, -.155, .230, .345, pale, .245, .345, 28)
    for sd in (-1, 1):
        b(sd * .22, -.445, .064, .145, fur, .068, .125)                                  # feet, their soles
        b(sd * .225, -.552, .068, .078, pale, .042, .03)
        t([(sd * .30, -.06, .43), (sd * .45, -.15, .37), (sd * .545, -.22, .365), (sd * .615, -.25, .41)], [.095, .108, .095, .045], fur, 14)      # arms that want something
    b(0, -.02, .715, .335, fur, .270, .285, 30)
    for sd in (-1, 1):
        b(sd * .122, -.262, .632, .166, pale, .126, .120)
        b(sd * .262, -.205, .690, .050, cloth('#f29a94'), .034, .02, 12)
        for k in range(3):
            t([(sd * (.18 + .015 * k), -.370 + .01 * k, .650 - .03 * k), (sd * (.35 + .012 * k), -.35, .668 - .060 * k)], .0062, flat('#5a5470', .8), 4)
            b(sd * (.125 + .040 * (k % 2)), -.380, .668 - .036 * k, .011, flat('#8a7a80'), n=6)
    b(0, -.225, .525, .075, pale, .045, .07)
    b(0, -.366, .722, .064, flat('#3a2438', .2), .042, .03)
    b(-.016, -.396, .736, .014, flat('#ffffff', .1), n=6)
    # two buttons: a coat's and a shirt's, the second one a little lower
    for a, h, r, c, c2, cr in ((-.142, .822, .068, '#1a1620', '#f0ece4', 0.), (.146, .800, .053, '#7a3a1e', '#ffe9c0', .6)):
        cy = -.266
        g.lathe([(0, -.030 * s), (r * .62 * s, -.030 * s), (r * .74 * s, -.040 * s), (r * s, -.034 * s), (r * s, 0)], *V(a, cy, h), flat(c, .18), 22, 'y')
        for q in (0, math.pi / 2):
            q += .785 + cr
            e = r * .34
            t([(a - e * math.cos(q), cy - .036, h - e * math.sin(q)), (a + e * math.cos(q), cy - .036, h + e * math.sin(q))], .0075, flat(c2, .8), 4)
        b(a - r * .45, cy - .040, h + r * .5, .010, flat('#ffffff', .1), n=6)
        sd = -1 if a < 0 else 1
        t([(a + sd * .055, cy + .010, h + r + .022), (a - sd * .035, cy - .004, h + r + .052)], .010, flat('#5c6c9c', .8), 5)              # eyebrows that hope
    # one tusk is as it left the factory. The other one has been somewhere
    t([(.084, -.340, .570), (.094, -.385, .46), (.084, -.400, .325)], [.043, .037, .011], felt, 10)
    t([(-.090, -.340, .575), (-.130, -.385, .49), (-.178, -.400, .395)], [.043, .037, .013], felt, 10)
    for k in range(3):
        t([(-.146 + .004 * k, -.396 - .012 * k, .586 - .026 * k), (-.052 - .012 * k, -.402 - .012 * k, .560 - .028 * k)], .0105, thread, 5)
    t([(-.060, -.405, .565), (-.022, -.425, .515), (-.046, -.436, .478)], .0075, thread, 4)                                                   # the end of the thread
    # a bow, a seam down the middle, a patch out of somebody's shirt
    g.lathe([(.235 * s, 0), (.262 * s, .025 * s), (.235 * s, .06 * s)], x, y - .02 * s, .485 * s, red, 26)
    for sd in (-1, 1):
        q = len(g.v)
        b(sd * .135, -.372, .452, .118, red, .070, .035, 16)
        tip(g, q, sd * .30, *(V(0, 0, .462)[0], .462 * s))
        g.poly([V(sd * .01, -.385, .445), V(sd * .15, -.415, .35), V(sd * .05, -.425, .32)], red)
    b(0, -.405, .452, .042, cloth('#b81f22'), .040, .03, 12)
    for k in range(6):
        h = .335 - .045 * k
        t([(-.004, -.500 - .012 * math.sin(k * .6), h), (.004, -.502 - .012 * math.sin(k * .6), h - .022)], .0055, flat('#a89888', .8), 4)
    q = len(g.v)
    for a in range(4):
        for h in range(4):
            u0, z0 = .085 + a * .034, .145 + h * .034
            g.poly([V(u0, -.512, z0), V(u0 + .034, -.504, z0), V(u0 + .034, -.504, z0 + .034), V(u0, -.512, z0 + .034)], flat(('#f4d04a', '#e8a02c', '#d86a2a')[(a % 2) + (h % 2)], .9))
    for k in range(5):
        for a, h, da, dh in ((.085 + k * .034, .145, 0, .016), (.085 + k * .034, .281, 0, .016), (.085, .145 + k * .034, .016, 0), (.221, .145 + k * .034, .016, 0)):
            t([(a - da, -.517, h - dh), (a + da, -.514, h + dh)], .0060, flat('#3a2a30', .8), 4)
    tip(g, q, .16, V(.15, 0, 0)[0], .21 * s)
    # the cap of a ship that sold it
    q = len(g.v)
    g.lathe([(.196 * s, 0), (.212 * s, .01 * s), (.206 * s, .085 * s)], x - .02 * s, y + .0 * s, .935 * s, navy, 30)
    g.lathe([(.196 * s, .078 * s), (.262 * s, .118 * s), (.258 * s, .152 * s), (.15 * s, .182 * s), (0, .188 * s)], x - .02 * s, y, .935 * s, flat('#fbf7ec', .8), 30)
    b(-.02, -.215, .985, .026, brass(), n=10)
    b(-.02, 0, 1.125, .034, red, n=12)
    for k in (0, 1):
        g.poly([V(.17 + .03 * k, -.10, .93), V(.215 + .03 * k, -.09, .93), V(.265 + .045 * k, -.12, .775 - .03 * k), V(.215 + .045 * k, -.13, .765 - .03 * k)], navy)
    tip(g, q, .17, x, .88 * s)
    if i == 1:
        g.turn(math.radians(34), x, y)
    g.build()
    key(x, y, .5, 15, '#fff0d8', .8, -1.1, -2.0, 1.2)


# ================================================================================================ Milk Bottle Alley
def plate_rack(K, i):
    x, y = X(K.u), D(K.y)
    lt, dk = wood('#c08a52', grime=.4), wood('#7a4a30', grime=.5)
    g = G('rack')
    for sd in (-1, 1):
        a = x + sd * .643
        for dy in (-.16, .16):                                                        # an X of two legs on either side, a white foot
            g.tube([(a, y + dy, .02), (a, y - dy * .2, .90)], .030, dk, 8)
            g.lathe([(.040, 0), (.044, .03), (.034, .07)], a, y + dy, 0, flat('#efe4cc', .8), 10)
        g.lathe([(.030, 0), (.052, .02), (.058, .055), (.040, .095), (0, .108)], a, y - .02, .895, fa.lum('#e8b23c', .16), 14)
        for k in range(4):
            g.box(a - .036, a + .036, y - .075, y - .040, .16 + k * .19, .235 + k * .19, fa.lum('#c8302e', .14))
    for z in (.072, .485):
        g.box(x - .70, x + .70, y - .12, y + .12, z, z + .034, lt)
        g.box(x - .70, x + .70, y - .145, y - .118, z - .052, z + .050, fa.lum('#f2e6cc', .12))
        g.box(x - .70, x + .70, y - .149, y - .143, z + .036, z + .050, fa.lum('#c8302e', .14))
        for k in range(5):                                                            # pegs between which the plates stand
            g.tube([(x - .620 + k * .3107, y - .02, z + .03), (x - .620 + k * .3107, y - .02, z + .10)], .013, dk, 6)
        g.box(x - .66, x + .66, y + .09, y + .112, z + .20, z + .23, dk)
    g.tube([(x + .655, y - .06, .60), (x + .68, y - .07, .48)], .046, flat('#d8d0c0', .95), 9)       # a splint: string and a spoon
    for k in range(4):
        g.lathe([(.050, 0), (.053, .008), (.050, .016)], x + .663, y - .065, .485 + k * .032, flat('#9a7a4a', .9), 9)
    g.build()
    words('PLEASE DO BREAK', x, .072, .082, '#7a1c22', y - .150, BUNGEE, w=1.12)
    words('THANK YOU', x, .485, .082, '#1e5a7a', y - .150, BUNGEE, w=.66)
    key(x, y, .5, 26, '#ffd6a0', .9)


def rack_plate(K, i):
    """r 4.9 units, stands on its edge with the picture towards us"""
    x, y, z, r = X(K.u), D(K.y), 1.0, .176
    base, rim, deep = [('#fbf6ea', '#2f62b0', '#fbf6ea'), ('#f7f2e4', '#d0453c', '#fdf8ea'), ('#f4e8cc', '#e0a02c', '#f8f0dc'), ('#e6f0ee', '#2f8a80', '#f4fbf8'),
                       ('#fdf8f0', '#c8508a', '#fff6f4'), ('#a8cce4', '#f6f2e6', '#c4e0f0'), ('#f2c846', '#8a4a20', '#f8d868'), ('#fbf6ea', '#3a3448', '#fbf6ea')][i]
    g = G('plate')
    P = lambda c: flat(c, .16, .5)
    g.lathe([(0, .012), (r, .0), (r, -.012), (r * .86, -.020), (r * .70, -.008), (0, -.006)], x, y, z, P(base), 36, 'y')
    g.lathe([(r * .995, -.0135), (r * .87, -.0215)], x, y, z, P(rim), 36, 'y')
    g.lathe([(r * .66, -.0085), (0, -.0085)], x, y, z, P(deep), 30, 'y')
    f = lambda a, h, q, c, n=12: g.lathe([(q, -.0125), (0, -.0128)], x + a * r, y, z + h * r, P(c), n, 'y')
    ln = lambda pts, w, c: g.tube([(x + a * r, y - .012, z + h * r) for a, h in pts], w * r, P(c), 5)
    if i in (0, 7):
        g.ring(x, y, z, r * .46, r * .54, y - .0125, y - .009, P(rim), 30)
    if i == 1:                                                                        # one flower
        for k in range(6):
            f(.24 * math.cos(k * 1.047), .24 * math.sin(k * 1.047), .15 * r, '#e0564c')
        f(0, 0, .14 * r, '#f2c03c')
    if i == 2:                                                                        # broken once, forgiven
        ln([(-.55, .75), (-.18, .30), (.02, .06), (.34, -.12), (.62, -.66)], .035, '#6a5038')
        ln([(.02, .06), (-.26, -.40), (-.20, -.82)], .032, '#6a5038')
    if i == 3:                                                                        # an anchor
        ln([(0, .42), (0, -.40)], .055, '#1f5a66'), ln([(-.24, .22), (.24, .22)], .05, '#1f5a66')
        ln([(-.40, -.14), (-.28, -.36), (0, -.46), (.28, -.36), (.40, -.14)], .055, '#1f5a66')
        f(0, .50, .10 * r, '#1f5a66')
    if i == 4:                                                                        # a heart, for somebody's fortieth
        f(-.15, .14, .22 * r, '#d8447c', 16), f(.15, .14, .22 * r, '#d8447c', 16)
        g.poly([(x - .345 * r, y - .0125, z + .05 * r), (x + .345 * r, y - .0125, z + .05 * r), (x, y - .0125, z - .42 * r)], P('#d8447c'))
    if i == 5:                                                                        # a cloud, a gull
        ln([(-.42, .04), (-.20, .22), (0, .04), (.20, .22), (.42, .04)], .055, '#ffffff')
        f(-.05, -.34, .12 * r, '#ffffff'), f(.14, -.34, .15 * r, '#ffffff'), f(-.22, -.38, .10 * r, '#ffffff')
    if i == 6:                                                                        # a child's
        f(-.24, .16, .085 * r, '#4a2a14'), f(.24, .16, .085 * r, '#4a2a14')
        ln([(-.38, -.10), (-.22, -.32), (0, -.39), (.22, -.32), (.38, -.10)], .055, '#4a2a14')
    g.build()
    if i == 7:
        words('8', x, z, .13, '#c8302e', y - .013, SLAB)
    key(x, y, z, 11, '#ffe0b4', .5)


def champion_slate(K, i):
    """hangs beside the tower; its middle is 42 units over the foot of the wall"""
    x, y, z = X(K.u), D(K.y) - .16, Z(K.y - 42, D(K.y) - .16)
    fr, gold = fa.lum('#b0282e', .16), fa.lum('#f0b83a', .24)
    g = G('slate')
    g.box(x - .715, x + .715, y, y + .05, z - .325, z + .305, fr)
    g.box(x - .640, x + .640, y - .008, y, z - .245, z + .225, flat('#22302e', .95))
    for a, b, c, d in ((-.645, .645, .222, .240), (-.645, .645, -.262, -.244), (-.660, -.642, -.262, .240), (.642, .660, -.262, .240)):
        g.box(x + a, x + b, y - .016, y, z + c, z + d, gold)
    g.slab([(x - .60, z + .30)] + [(x + .60 * math.cos(math.pi - k * math.pi / 14), z + .30 + .30 * math.sin(k * math.pi / 14)) for k in range(1, 14)] + [(x + .60, z + .30)], y - .010, y + .04, fr)
    g.tube([(x + .575 * math.cos(math.pi - k * math.pi / 16), y - .014, z + .315 + .27 * math.sin(k * math.pi / 16)) for k in range(17)], .012, gold, 6)
    g.lathe([(.075, 0), (.066, .02), (.050, .05), (.040, .10), (.018, .125), (0, .128)], x, y - .05, z + .590, brass(), 18)                                         # a bell of its own
    g.ball(x, y - .05, z + .585, .022, iron(), 8)
    for sd in (-1, 1):
        g.lathe([(0, -.014), (.022, -.012), (.026, 0)], x + sd * .675, y, z + .27, brass(), 10, 'y')
        g.lathe([(0, -.014), (.022, -.012), (.026, 0)], x + sd * .675, y, z - .29, brass(), 10, 'y')
    g.tube([(x + .50, y - .02, z - .34), (x + .53, y - .03, z - .46), (x + .50, y - .035, z - .54)], .006, flat('#e8dcc0', .9), 4)                               # chalk on a string
    g.tube([(x + .50, y - .035, z - .53), (x + .492, y - .04, z - .64)], .019, flat('#fbf6ea', .9), 7)
    r = random.Random(4)
    for k in range(16):                                                                # names that were wiped off
        a, h = r.uniform(-.56, .40), r.uniform(-.20, .18)
        g.poly([(x + a, y - .0085, z + h), (x + a + r.uniform(.08, .2), y - .0085, z + h + .01), (x + a + r.uniform(.08, .2), y - .0085, z + h + .022), (x + a, y - .0085, z + h + .016)], flat('#33443f', 1.))
    g.build()
    words('RANG IT', x, z + .435, .150, '#ffe9b0', y - .018, BUNGEE, w=.72)
    key(x, y, z, 18, '#ffd09a', .8)


# ================================================================================================ the ducks
POND_UP = 35.                                                      # the waterline, over a foot at y 205 (a metre behind the counter)


def water_(K):
    d = D(K.y)
    return X(K.u), d, Z(K.y - POND_UP, d)


def tin_duck(K, i):
    x, y, z = water_(K)
    k = 1.52
    c, wg, sh = [('#f6c62e', '#d23a30', '#d89a1c'), ('#f7f0dc', '#2f6fae', '#cfc4aa'), ('#f6c62e', '#2f8a6a', '#d89a1c'), ('#ee8a34', '#fff0c8', '#c0621c'), ('#86ccb0', '#8a3a6a', '#5a9a84')][i]
    P = lambda a, h: (x + a * k, z + h * k)
    m, m2, dent = fa.lum(c, .20, .3), fa.lum(sh, .14, .35), flat(sh, .4)
    g = G('tin duck')
    body = [(-.235, .115), (-.20, .045), (-.12, -.02), (.0, -.06), (.12, -.04), (.175, .05), (.160, .135), (.165, .175), (.205, .215), (.205, .285), (.165, .335), (.100, .345), (.048, .315), (.032, .255), (.048, .200),
            (.040, .170), (-.03, .158), (-.10, .165), (-.17, .190), (-.262, .235), (-.268, .19)]
    g.slab([P(*p) for p in body], y - .030, y + .030, m)
    g.tube([P(*p)[:1] + (y - .030,) + P(*p)[1:] for p in body + body[:1]], .010, m2, 5)                      # the rolled seam
    g.slab([P(*p) for p in ((.190, .292), (.235, .285), (.292, .262), (.296, .244), (.240, .236), (.292, .222), (.280, .206), (.215, .206), (.196, .228))], y - .024, y + .024, fa.lum('#ec6a24', .26, .3))
    g.slab([P(*p) for p in ((-.175, .150), (-.120, .065), (-.02, .030), (.075, .055), (.095, .110), (.03, .100), (.06, .135), (-.01, .125), (.02, .155), (-.06, .148))], y - .046, y - .030, fa.lum(wg, .22, .3))
    ex, ez = P(.130, .272)
    g.lathe([(0, -.040), (.043, -.040), (.043, -.030)], ex, y, ez, flat('#ffffff', .2), 16, 'y')
    g.lathe([(0, -.045), (.024, -.045), (.024, -.040)], ex + (.010 if i != 4 else -.012), y, ez + (.0 if i != 2 else -.012), flat('#17121c', .15), 12, 'y')
    g.lathe([(0, -.049), (.008, -.049), (.008, -.045)], ex + .004, y, ez + .010, flat('#ffffff', .1), 8, 'y')
    # what corks and years have done to them
    for a, h, q in [((-.10, .10, .030), (.03, .005, .022)), ((-.15, .02, .024),), ((-.20, .15, .026), (.09, .02, .030), (-.02, -.02, .018)), ((.02, .13, .022), (-.14, .06, .020)), ((-.06, .00, .030),)][i]:
        a, h = P(a, h)
        g.lathe([(0, -.0325), (q * k, -.0330), (q * k, -.030)], a, y, h, dent, 14, 'y')
        g.tube([(a - q * k * .7, y - .034, h - q * k * .75), (a + q * k * .3, y - .034, h - q * k * 1.0)], .006, flat('#fff6d8', .3), 4)
    for a, h in ((-.225, .13), (-.05, -.028), (.13, .0)):
        g.lathe([(0, -.036), (.011, -.035), (.013, -.030)], *(P(a, h)[0], y, P(a, h)[1]), steel(), 8, 'y')
    if i == 0:                                                      # a key in his back that nobody has turned since
        a, h = P(-.075, .165)
        g.tube([(a, y, h - .02), (a, y, h + .07)], .012, brass(), 7)
        for sd in (-1, 1):
            g.ring(a + sd * .034, y, h + .095, .018, .036, y - .009, y + .009, brass(), 14)
    if i == 1:                                                      # he is at work here
        a, h = P(.085, .178)
        g.slab([(a - .10, h + .018), (a + .085, h + .020), (a + .075, h - .020), (a - .09, h - .022)], y - .040, y + .034, flat('#ffffff', .5))
        g.slab([(a - .024, h + .010), (a + .030, h + .010), (a + .020, h - .036), (a - .014, h - .036)], y - .056, y - .040, fa.lum('#d23a30', .2))
        g.slab([(a - .014, h - .034), (a + .020, h - .034), (a + .044, h - .150), (a + .010, h - .195), (a - .032, h - .150)], y - .056, y - .040, fa.lum('#d23a30', .2))
        for q in range(3):
            g.slab([(a - .020 - .002 * q, h - .070 - q * .036), (a + .030 + .003 * q, h - .056 - q * .036), (a + .031 + .003 * q, h - .044 - q * .036), (a - .019 - .002 * q, h - .058 - q * .036)], y - .059, y - .056, fa.lum('#ffe08a', .2))
        for e in (-1, 1):                                           # his glasses
            g.ring(ex + e * .045 - .008, y, ez, .034, .042, y - .056, y - .050, iron(), 16)
    if i == 2:                                                      # a sticking plaster
        a, h = P(.105, .335)
        q = len(g.v)
        g.box(a - .075, a + .075, y - .036, y - .030, h - .042, h - .004, flat('#f0c8a0', .8))
        g.box(a - .024, a + .024, y - .039, y - .036, h - .040, h - .006, flat('#fbe6cc', .8))
        tip(g, q, -.35, a, h - .02)
    if i == 3:                                                      # a paper hat out of the programme
        a, h = P(.128, .335)
        g.slab([(a - .125, h - .015), (a + .120, h - .035), (a + .100, h + .035), (a + .015, h + .125), (a - .085, h + .055)], y - .040, y + .036, flat('#f6f0de', .9))
        g.tube([(a - .115, y - .043, h + .030), (a + .105, y - .043, h + .010)], .007, fa.lum('#2f6fae', .2), 4)
    if i == 4:                                                      # he has seen something: brows
        g.tube([(ex - .055, y - .042, ez + .062), (ex + .012, y - .042, ez + .078)], .010, flat('#2a2430'), 5)
        g.lathe([(0, -.034), (.060, -.034), (.060, -.030)], *(P(-.03, .09)[0], y - .018, P(-.03, .09)[1]), flat('#fff6e0', .6), 18, 'y')
    g.box(x - .022, x + .012, y - .010, y + .014, z - .30, z - .06, steel())
    g.build()
    if i == 4:
        words('5', P(-.03, .09)[0], P(-.03, .09)[1], .10, '#8a3a6a', y - .054, SLAB)
    pond_light(x, y, z)


def pond_light(x, y, z, w=1.2, p=1.):
    q = light('AREA', (x, y - 1.6, z + 1.35), 46 * p, '#ffd6a0', w, (math.radians(50), 0, 0), .5)
    q.visible_glossy = False


def reeds(g, e, f, y, z, lo=.05):
    for i in range(9):
        q, h_ = e - f * (.03 + .062 * i), .66 - .055 * i + .10 * (i % 2)
        d = y - .05 - .012 * (i % 3)
        g.slab([(q - .045, z - lo - .014 * (i * 5 % 3)), (q + .045, z - lo - .014 * (i * 5 % 3)), (q + .014 - f * .06, z + h_), (q - .010 - f * .06, z + h_)], d, d + .008, fa.lum(('#2f7a4a', '#5aa85c', '#276a50')[i % 3], .18))
        if i % 3 == 1:
            g.tube([(q - f * .035, d - .016, z + h_ - .13), (q - f * .05, d - .016, z + h_ + .06)], .026, fa.lum('#8a4a28', .16), 7)


W2 = 3.12                                                          # half the pond: 1126 to 1302, where the reeds stand


def duck_pond(K, i):
    x, y, z = water_(K)
    zz = lambda u: Z(u, y + .1)
    g = G('pond')
    fa._waves(g, x - W2, x + W2, y + .12, zz(155.6), fa.lum('#2a7a9c', .22), 17, .055, zz(155.6) - zz(171.2), .2)
    fa._waves(g, x - W2, x + W2, y + .09, zz(160.8), fa.lum('#246a90', .20), 15, .050, zz(160.8) - zz(171.2), .55)
    r = random.Random(8)
    for k in range(15):                                             # glints; the marks of corks that missed
        a, h = x + r.uniform(-W2 + .5, W2 - .6), zz(r.uniform(162.5, 169))
        w = r.uniform(.08, .20)
        g.slab([(a - w, h), (a, h + .012), (a + w, h), (a, h - .008)], y + .084, y + .089, fa.lum('#8ad4dc', .3))
    for a, h in ((-2.0, 158.4), (.55, 157.6), (1.55, 159.0), (-.62, 163.6)):
        g.lathe([(0, -.004), (.030, -.005), (.034, 0)], x + a, y + .086, zz(h), flat('#d8e6e6', .6), 11, 'y')
        g.lathe([(0, -.007), (.014, -.007)], x + a, y + .086, zz(h), flat('#3a4a56', .6), 8, 'y')
    # a tin fish who is watching all this, and post for nobody in particular
    a, h = x - 1.18, zz(157.2)
    g.slab([(a - .17, h), (a - .06, h + .070), (a + .08, h + .055), (a + .15, h + .005), (a + .08, h - .045), (a - .06, h - .055)], y + .070, y + .084, fa.lum('#f08a5a', .24))
    g.slab([(a - .15, h), (a - .26, h + .075), (a - .235, h), (a - .26, h - .065)], y + .072, y + .082, fa.lum('#e0603a', .24))
    g.lathe([(0, -.006), (.018, -.006), (.018, 0)], a + .085, y + .070, h + .018, flat('#1c1622', .2), 10, 'y')
    a, h, q = x + 1.12, zz(158.0), len(g.v)
    g.tube([(a - .13, y + .06, h), (a + .06, y + .06, h), (a + .10, y + .06, h), (a + .17, y + .06, h)], [.046, .046, .020, .020], glass('#bfe8d0', .2), 10)
    g.box(a - .09, a + .03, y + .045, y + .075, h - .016, h + .016, flat('#fbf3dc', .8))
    g.tube([(a + .165, y + .06, h), (a + .205, y + .06, h)], .019, flat('#b8824a', .9), 7)
    tip(g, q, .38, a, h)
    for f in (-1, 1):
        reeds(g, x + f * W2, f, y + .10, zz(171))
    g.build()
    pond_light(x, y, z, 6., 3.4)


def duck_waves(K, i):
    x, y, z = water_(K)
    zz = lambda u: Z(u, y - .12)
    g = G('waves')
    fa._waves(g, x - W2, x + W2, y - .12, zz(166.6), fa.lum('#3a9ab8', .24), 18, .048, zz(166.6) - zz(171.3), .1)
    fa._waves(g, x - W2, x + W2, y - .15, zz(169.0), fa.lum('#5ab8c8', .24), 18, .032, zz(169.0) - zz(171.3), .6)
    for f in (-1, 1):
        reeds(g, x + f * (W2 + .03), f, y - .16, zz(171.2) - .22, -.21)
    g.build()
    pond_light(x, y, z, 6., 3.4)


# ================================================================================================ the crane night
def paper_cup(K, i):
    x, y, z = X(K.u), D(K.y), 1.0
    g = G('cup')
    g.lathe([(0, -.165), (.092, -.165), (.098, -.158), (.132, .150), (.142, .158), (.138, .170), (.126, .164), (.120, .125), (0, .125)], x, y, z, flat('#fbf5e6', .6), 26)
    g.lathe([(0, .128), (.121, .130)], x, y, z, flat('#4a2716', .12), 22)
    g.lathe([(.1065, -.085), (.1235, .070), (.1200, .072)], x, y, z, flat('#c8342c', .7), 26)
    for h in (-.090, .076):
        g.lathe([(.1075 + (h + .09) * .108, 0), (.1085 + (h + .09) * .108, .010)], x, y, z + h, flat('#f0b040', .6), 26)
    g.tube([(x + .100, y - .088, z + .150), (x + .101, y - .085, z + .08), (x + .096, y - .082, z + .02), (x + .098, y - .080, z - .02)], [.010, .008, .010, .004], flat('#6a3a1e', .3), 6)      # one sip too fast
    g.build()
    words("DOT'S", x, z - .006, .092, '#fff4dc', y - .124, SHRIK, w=.172)
    key(x, y, z, 9, '#fff0dc', .5)


BLANKETS = 5


def weave(kind):
    """the pattern of a blanket: (columns, rows, colour of the square i, j)"""
    r = random.Random(20 + kind)
    if kind == 0:                                                   # patchwork: out of everybody's shirts
        cs = ['#c8463c', '#e8b84a', '#3f78a8', '#f0e4cc', '#6a9a5a', '#d87a3a', '#8a5a94', '#5ab0a8']
        table = {}
        for a in range(9):
            for b in range(5):
                c = r.choice([q for q in cs if q not in (table.get((a - 1, b)), table.get((a, b - 1)))])
                table[a, b] = c
        return 27, 15, lambda i, j: hexmix(table[i // 3, j // 3], '#fff6e0', .55) if table[i // 3, j // 3] in cs[1::3] and i % 3 == 1 and j % 3 == 1 else table[i // 3, j // 3]
    if kind == 1:                                                   # tartan
        q = ['#b8302c', '#b8302c', '#b8302c', '#1e4a40', '#1e4a40', '#f0c84a', '#1e4a40', '#1e4a40']
        return 40, 18, lambda i, j: hexmix(q[i % 8], q[(j + 2) % 8], .5)
    if kind == 2:                                                   # a horse's: Horse 12 has lent it
        return 30, 14, lambda i, j: '#26365e' if i in (3, 4, 25, 26) or j == 11 else '#b8322c' if i in (6, 23) else '#d8a854'
    if kind == 3:                                                   # squares, crocheted in front of the television
        cs = ['#e85a4a', '#f0b83a', '#4aa0c0', '#7ab85a', '#e87aa8', '#f2ecdc']
        t = [[r.choice(cs) for _ in range(5)] for _ in range(10)]
        u = [[r.choice(cs) for _ in range(5)] for _ in range(10)]
        return 40, 20, lambda i, j: '#2c2436' if i % 4 == 0 or j % 4 == 0 else t[i // 4][j // 4] if (i % 4, j % 4) == (2, 2) else u[i // 4][j // 4]
    return 28, 12, lambda i, j: ('#d2413a' if (i // 4) % 2 == 0 else '#f4ead2') if j < 10 else ('#f4ead2' if (i // 4) % 2 == 0 else '#d2413a')              # a piece of awning: waffles


def drape(kind, P, name):
    n, m, col = weave(kind)
    g, mats = G(name), {}
    for a in range(n):
        for b in range(m):
            c = col(a, b)
            mats.setdefault(c, cloth(c))
            g.sheet(lambda s, t, a=a, b=b: P((a + s) / n, (b + t) / m), 2, 2, mats[c])
    if kind in (1, 2):                                              # fringes
        for k in range(46):
            p, q = P(k / 45, 1.), P(k / 45, .97)
            g.tube([q, (p[0], p[1] - .012, p[2] + .004), (p[0] + .02 * math.sin(k * 2.), p[1] - .055, .006)], .008, mats[col(0, 0)], 4)
    if kind == 0:                                                   # somebody's stitches
        for b in range(1, 5):
            for k in range(30):
                p, q = P(k / 30, b / 5), P((k + .5) / 30, b / 5)
                g.tube([(p[0], p[1] - .006, p[2] + .006), (q[0], q[1] - .006, q[2] + .006)], .0045, flat('#fff6e0', .9), 4)
    g.build()


def blanket_lie(K, i):
    """over somebody who lies there: 39 units long, his head sticks out at the right end"""
    x, y = X(K.u), D(K.y)
    pts = [(0, 3.5), (.05, 7.6), (.12, 8.2), (.22, 6.0), (.38, 6.8), (.50, 8.0), (.62, 7.4), (.78, 10.2), (.90, 10.6), (1., 9.0)]

    def h(u):
        for (a, p), (b, q) in zip(pts, pts[1:]):
            if u <= b:
                t = (u - a) / (b - a)
                return p + (q - p) * t * t * (3 - 2 * t)
        return pts[-1][1]

    def P(u, v):
        a = math.pi * min(v / .90, 1.)
        e = max(0., v - .90) / .10                                  # what lies on the planks
        w = .155 + .03 * math.sin(u * 3.1)
        f = .010 * math.sin(u * 34 + v * 5) + .008 * math.sin(u * 19 - v * 9)
        return (x + (-25. + 39.4 * u) / 28 + .03 * math.sin(v * 7), y + w * math.cos(a) - e * (.075 + .03 * math.sin(u * 23)) + f * .6, .012 + h(u) / 26.63 * max(0., math.sin(a)) ** .62 + (f if v < .9 else 0) * math.sin(a))
    drape(i, P, 'blanket')
    g = G('hem')                                                    # turned down under the chin
    g.tube([P(.995, .12 + .76 * k / 12) for k in range(13)], .020, cloth(('#f4ead2', '#d8c8a0', '#8a5a2c', '#f2ecdc', '#c8b48a')[i]), 8)
    g.build()
    key(x, y, .4, 15, '#ffd8b0', 1.)


def blanket_sit(K, i):
    """round the shoulders of somebody who sits and looks to the right"""
    x, y = X(K.u), D(K.y)
    prof = [(0, 25.8, -6.4, 1.8, .12), (.10, 24.7, -10.2, 5.8, .21), (.25, 21.2, -12.2, 9.2, .28), (.45, 15.4, -12.8, 12.6, .32), (.62, 10.4, -12.6, 15.4, .34), (.80, 5.0, -12.2, 15.6, .34), (.95, .6, -12.0, 14.8, .34), (1., .4, -12.8, 15.6, .40)]

    def at(v):
        for a, b in zip(prof, prof[1:]):
            if v <= b[0] + 1e-9:
                t = (v - a[0]) / (b[0] - a[0])
                return [p + (q - p) * t for p, q in zip(a, b)]
        return list(prof[-1])

    def P(u, v):
        _, h, xb, xf, ry = at(v)
        a = math.pi * (1 + u)                                       # from his back round the side we see to his knees
        k = 1 + (.045 * math.sin(u * 23 + 1 + v * 2) + .025 * math.sin(u * 47)) * min(1., v * 1.4)
        return x + ((xb + xf) / 2 + (xf - xb) / 2 * math.cos(a) * k) / 28, y + ry * math.sin(a) * k, h / 26.63 + .012
    drape(i, P, 'blanket')
    g = G('hem')
    g.tube([P(k / 14, .015) for k in range(15)], .022, cloth(('#f4ead2', '#1e4a40', '#8a5a2c', '#2c2436', '#f4ead2')[i]), 8)
    e = [P(.80 - .10 * k / 12, .02 + .97 * k / 12) for k in range(13)]
    g.tube([(a, b - .012, h) for a, b, h in e], [.017] * 12 + [.012], cloth(('#f4ead2', '#1e4a40', '#8a5a2c', '#2c2436', '#f4ead2')[i]), 7)      # where it meets in front
    p = P(.79, .13)
    g.lathe([(0, -.05), (.026, -.046), (.032, -.012)], p[0], p[1], p[2], brass(), 12, 'y')                 # held by a pin
    g.build()
    key(x, y, .7, 15, '#ffd8b0', 1.)


def nap_box(K, i):
    """a crate from the taffy stall with a cushion off the carousel: 14 units high, as she sits"""
    x, y = X(K.u), D(K.y)
    g = G('nap box')
    pr._crate(g, x, y - .25, .96, .43, .50, tone='#c89458', stamp='TAFFY')
    q = len(g.v)
    g.ball(0, 0, 0, 1., flat('#7a2a50', .85), 22)
    g.v[q:] = [(x + .45 * math.copysign(abs(a) ** .55, a), y + .24 * math.copysign(abs(b) ** .6, b), .465 + .05 * h) for a, b, h in g.v[q:]]
    for a in (-.41, .41):                                           # its tassels
        g.lathe([(.016, 0), (.022, -.05), (.030, -.11), (0, -.11)], x + a, y - .275, .46, flat('#f0c060', .6), 8)
    g.build()
    key(x, y - .3, .4, 34)


def gift_foil(K, i):
    x, y, z = X(K.u), D(K.y), 1.0
    r = random.Random(3)
    foil = flat('#f2f4f6', .30, .8)
    g = G('meatloaf')

    def P(u, v):                                                    # a loaf in crumpled foil
        a, b = 2 * math.pi * u, math.pi * (v - .5)
        q = lambda t, e: math.copysign(abs(t) ** e, t)
        j = .016 * math.sin(u * 47 + v * 13) + .012 * math.sin(v * 31 - u * 21)
        return x + (.36 + j) * q(math.cos(b), .45) * q(math.cos(a), .45), y + (.16 + j) * q(math.cos(b), .45) * q(math.sin(a), .5), z + (.195 + j) * q(math.sin(b), .55)
    g.sheet(P, 44, 18, foil, smooth=False)
    for sd in (-1, 1):                                              # its twisted ends
        g.poly([(x + sd * .33, y - .03, z + .13), (x + sd * .47, y - .05, z + .17), (x + sd * .43, y - .05, z + .04), (x + sd * .49, y - .04, z - .05), (x + sd * .33, y - .03, z - .10)], foil)
    for a in (-.02, .02):
        g.tube([(x + a * 6 - .02, y - .185, z - .19), (x + a * 6, y - .195, z), (x + a * 6 + .01, y - .15, z + .205)], .011, flat('#d8322c', .7), 6)
    g.ball(x + .0, y - .15, z + .215, .030, flat('#d8322c', .7), 8)
    for sd in (-1, 1):
        g.ring(x + sd * .060, y - .15, z + .235, .032, .050, y - .160, y - .145, flat('#d8322c', .7), 14)
    q = len(g.v)
    g.box(x - .30, x + .10, y - .208, y - .200, z - .125, z + .055, flat('#fff6de', .8))
    tip(g, q, -.08, x - .1, z)
    g.build()
    words('EAT.', x - .10, z - .034, .112, '#3a2a60', y - .211, MARKER, rot=-.08)
    key(x, y, z, 80, '#fff0dc', .7)


def gift_spanner(K, i):
    x, y, z = X(K.u), D(K.y), 1.0
    g = G('spanner')
    m = flat('#c4ccd8', .30, .8)
    g.slab([(x - .40, z - .045), (x + .23, z - .040), (x + .23, z + .040), (x - .40, z + .045)], y - .02, y + .02, m)
    g.slab([(x - .33, z - .016), (x + .16, z - .014), (x + .16, z + .014), (x - .33, z + .016)], y - .026, y - .02, metal('#7c8494', .4, .2, .4))
    pts = [(x + .36 + .135 * math.cos(a), z + .135 * math.sin(a)) for a in [math.radians(28 + k * 304 / 20) for k in range(21)]]
    g.slab(pts + [(x + .36 + .02, z - .058), (x + .33, z), (x + .36 + .02, z + .058)], y - .026, y + .026, m)
    g.ring(x - .435, y, z, .040, .092, y - .024, y + .024, m, 22)
    for k in range(9):                                              # red tape: hers
        a = x - .29 + k * .036
        g.box(a, a + .032, y - .032, y + .032, z - .056 - .003 * (k % 2), z + .056 + .003 * (k % 2), flat('#d8322c' if k != 4 else '#f0c040', .6))
    g.build()
    key(x, y, z, 80, '#fff0dc', .7)


def chain_link(K, i):
    """two links of a chain that runs to the right: 0 seen flat, 1 on its edge"""
    x, y, z = X(K.u), D(K.y), 1.0
    m, a, r = flat('#c0a898', .45, .6), .100, .060
    g = G('link')
    if i == 0:
        n = 9
        pts = [(x + a + r * math.cos(t), z + r * math.sin(t)) for t in (math.pi * (k / n - .5) for k in range(n + 1))] + [(x - a - r * math.cos(t), z - r * math.sin(t)) for t in (math.pi * (k / n - .5) for k in range(n + 1))]
        g.tube([(p, y, q) for p, q in pts + pts[:1]], .030, m, 9)
    else:
        g.tube([(x - a - r, y, z), (x + a + r, y, z)], .034, m, 9)
        g.tube([(x - a, y - .03, z + .012), (x + a, y - .03, z + .012)], .010, flat('#e0c8b0', .4), 5)
    g.build()
    key(x, y, z, 60, '#ffe8d0', .6)


# ================================================================================================ the dawn
def cups(g, x, y, z):
    """twelve cups of twelve kinds, one for everybody who carried a lamp"""
    cof, wh, k = flat('#4a2716', .12), flat('#fdf8ec', .2), 1.55
    v = lambda prof, a, m, dy=0., n=18: g.lathe([(r * k, h * k) for r, h in prof], a, y + dy, z, m, n)
    ear = lambda a, h, m, sd=1, r=.026: g.ring(a, y, z + h * k, r * k * .62, r * k, y - .008, y + .008, m, 14) if sd == 0 else g.ring(a + sd * .050 * k, y, z + h * k, r * k * .58, r * k, y - .008, y + .008, m, 14)
    full = lambda a, h, r=.034, c=cof: g.lathe([(0, h * k), (r * k, h * k + .001)], a, y, z, c, 14)
    P = [x - 1.60 + q * .292 for q in range(12)]
    mug = [(.036, 0), (.040, .004), (.040, .082), (.036, .084), (.034, .070), (0, .070)]
    a = P[0]; v(mug, a, wh), v([(.0405, .050), (.0405, .066)], a, flat('#d8322c', .3)), ear(a, .042, wh), full(a, .071)                                     # the Lucky Spoon's
    a = P[1]; v(mug, a, flat('#2f62b0', .25)), v([(.041, .080), (.041, .086), (.036, .086)], a, flat('#f4f0e4', .3)), ear(a, .044, flat('#2f62b0', .25), -1), full(a, .072)       # enamel, been to sea
    a = P[2]; v([(.056, 0), (.060, .008), (.02, .006)], a, wh), v([(.018, .006), (.022, .014), (.040, .034), (.046, .060), (.043, .060), (0, .052)], a, wh), v([(.0463, .054), (.0466, .061)], a, brass()), ear(a, .038, wh, 1, .020), full(a, .053, .040)     # her mother's
    a = P[3]; v([(.036, 0), (.038, .070), (.032, .082), (.034, .098), (.030, .098), (0, .010)], a, glass('#d8f0e8', .2)), full(a, .062, .034), v([(.0365, .002), (.0365, .060), (0, .060)], a, flat('#6a3a20', .2))                                               # jam jar
    a = P[4]; v([(.028, 0), (.040, .100), (.043, .102), (.041, .106), (.036, .092), (0, .092)], a, wh), v([(.0325, .034), (.0372, .072)], a, flat('#c8342c', .6)), full(a, .093)          # paper
    a = P[5]; v([(.044, 0), (.046, .006), (.042, .014), (.040, .104), (.044, .112), (.038, .112), (0, .100)], a, flat('#a88a6a', .4)), v([(.0425, .040), (.0422, .074)], a, flat('#2f4a7a', .4)), ear(a, .058, flat('#a88a6a', .4), 1, .036), v([(0, .110), (.030, .116), (.040, .108)], a, flat('#fffaf0', .8))     # a stein, with milk
    a = P[6]; v([(.034, 0), (.036, .060), (.033, .062), (0, .050)], a, flat('#f2c02c', .3)), ear(a, .032, flat('#f2c02c', .3), 1, .020), ear(a, .032, flat('#f2c02c', .3), -1, .020), v([(0, .062), (.026, .070), (.037, .062)], a, flat('#e8542c', .3))              # somebody small
    a = P[7]; v([(.026, 0), (.028, .006), (.010, .016), (.010, .026), (.028, .044), (.030, .064), (.026, .064), (0, .050)], a, flat('#8ac8a8', .25)), full(a, .056, .025)          # an egg cup: she was out of cups
    a = P[8]; v([(.033, 0), (.036, .006), (.036, .058), (.031, .058), (0, .046)], a, flat('#c8302c', .3)), v([(.0365, .046), (.0368, .058)], a, chrome()), full(a, .050, .031)     # the lid of a flask
    a = P[9]; v([(.034, 0), (.036, .004), (.036, .040), (.034, .041)], a, brass()), v([(.030, .004), (.034, .094), (.031, .094), (0, .010)], a, glass('#ffd8a8', .2)), v([(.0305, .040), (.0325, .076), (0, .076)], a, flat('#b8622c', .15)), ear(a, .030, brass(), 1, .022)          # tea, as at home
    a = P[10]; v([(.030, 0), (.032, .010), (.010, .022), (.012, .036), (.034, .056), (.040, .096), (.036, .096), (0, .070)], a, chrome()), ear(a, .070, chrome(), 1, .024), ear(a, .070, chrome(), -1, .024), full(a, .084, .034)         # second prize, 1954 or so
    a = P[11]; v(mug, a, flat('#9cb4e0', .3)), v([(.041, .072), (.041, .086)], a, flat('#26386e', .5)), ear(a, .042, flat('#9cb4e0', .3), 1), full(a, .072)                       # the one from the fair
    for e in (-1, 1):
        g.ball(a + e * .018 * k, y - .040 * k, z + .050 * k, .010, flat('#1c1826', .2), 7)
        g.ball(a + e * .011 * k, y - .042 * k, z + .034 * k, .019, wh, 9)


def breakfast(K, i):
    x, y = X(K.u), D(K.y)
    T, paper = .74, flat('#fbf4e4', .9)
    wd, dk = wood('#b8824e', grime=.4), wood('#7a5236', grime=.6)
    g = G('table')
    for a in (-1.42, 0., 1.42):                                     # trestles
        for dy in (.10, .78):
            g.tube([(x + a - .16, y + dy, 0), (x + a, y + dy, .69)], .030, dk, 7)
            g.tube([(x + a + .16, y + dy, 0), (x + a, y + dy, .69)], .030, dk, 7)
        g.box(x + a - .05, x + a + .05, y + .06, y + .82, .66, .71, dk)
    g.box(x - 1.86, x + 1.86, y + .05, y + .86, .70, T - .002, wd)
    g.box(x - 1.88, x + 1.88, y + .02, y + .88, T - .001, T + .006, paper)
    edge = lambda u: .30 + .018 * math.sin(u * 31) + .010 * math.sin(u * 83) + (.07 if .985 < u else 0)
    g.sheet(lambda u, v: (x - 1.88 + 3.76 * u, y + .018 - .030 * v - .016 * math.sin(u * 25) * v, T + .005 + (edge(u) - T) * v), 76, 6, paper)
    g.tube([(x - 1.98, y + .06, .70), (x - 1.98, y + .84, .70)], .075, paper, 16)                                                                   # the rest of the roll
    g.tube([(x - 1.98, y - .02, .70), (x - 1.98, y + .92, .70)], .018, dk, 7)
    g.sheet(lambda u, v: (x - 1.99 + .11 * u, y + .04 + .82 * v, .775 - .032 * u), 3, 3, paper)
    z = T + .007
    cups(g, x, y + .17, z)
    c = chrome()
    ux, uy = x + 1.02, y + .58                                       # the urn
    g.lathe([(r * 1.32, h * 1.32) for r, h in ((.12, 0), (.14, .02), (.07, .04), (.135, .08), (.16, .14), (.16, .36), (.14, .40), (.05, .43), (.02, .44), (.02, .47), (.03, .48), (0, .50))], ux, uy, z, c, 30)
    for sd in (-1, 1):
        g.ring(ux + sd * .225, uy, z + .36, .036, .056, uy - .012, uy + .012, flat('#1c1a20', .4), 14)
    g.tube([(ux, uy - .20, z + .15), (ux, uy - .29, z + .15), (ux, uy - .29, z + .10)], .017, c, 8)
    g.box(ux - .012, ux + .012, uy - .30, uy - .28, z + .165, z + .225, flat('#d8322c', .4))
    g.box(ux - .115, ux + .115, uy - .218, uy - .208, z + .25, z + .37, flat('#fff6de', .7))
    # one candle, which nobody had the heart to blow out
    bx, by = x - .46, y + .40
    g.lathe([(.076, 0), (.084, .01), (.084, .17), (.062, .23), (.026, .27), (.026, .33), (.034, .335), (.034, .35), (0, .35)], bx, by, z, glass('#2f8a52', .2, .05), 20)
    g.lathe([(.060, .004), (.064, .012), (.064, .10), (0, .10)], bx, by, z, flat('#1e5a36', .2), 18)
    g.lathe([(.034, .34), (.036, .36), (.033, .52), (.020, .528), (0, .524)], bx, by, z, flat('#fbeecb', .5), 14)
    for k in range(9):                                              # a long night of wax
        a, h = k * .70, (.10, .17, .06, .21, .13, .08, .19, .05, .15)[k]
        g.tube([(bx + .020 * math.cos(a), by + .020 * math.sin(a), z + .36), (bx + .034 * math.cos(a), by + .034 * math.sin(a), z + .335), (bx + .040 * math.cos(a), by + .040 * math.sin(a), z + .27), (bx + .064 * math.cos(a), by + .064 * math.sin(a), z + .20 - h * .5)], [.012, .013, .011, .013], flat('#fbeecb', .5), 7)
    sway = (0., .014, -.006, -.014)[i]
    g.tube([(bx, by, z + .52), (bx + .003, by, z + .555)], .006, flat('#2a1c18'), 5)
    f = G('flame noink')
    f.lathe([(0, 0), (.022, .014), (.036, .046), (.028, .094 + .014 * (i % 2)), (.010, .142 + .020 * (i % 3)), (0, .165 + .020 * (i % 3))], bx + .003, by, z + .535, emit('#ffa42c', 12, 3.6), 14)
    f.lathe([(0, 0), (.013, .014), (.016, .040), (0, .085)], bx + .003, by - .034, z + .545, emit('#fff2b8', 14, 6.), 10)
    f.v = [(p[0] + 1.8 * sway * ((p[2] - z - .535) / .16) ** 2, p[1], p[2]) for p in f.v]
    f.build()
    light('POINT', (bx, by - .12, z + .64), 5.5 + .8 * (i % 2), '#ffae50', .05)
    # the rest: rolls, a pie short of one slice, eggs, flowers in a milk bottle, somebody's ketchup
    r = random.Random(2)
    bk = x - 1.18
    g.lathe([(.15, 0), (.22, .02), (.27, .13), (.285, .145), (.25, .14), (.20, .04), (0, .03)], bk, y + .55, z, wood('#b07a3c', grime=.2), 24)
    for k in range(9):
        g.ball(bk + .15 * math.cos(k * 2.4) * (k % 3) / 1.5, y + .55 + .11 * math.sin(k * 2.4), z + .15 + .045 * (k % 2) + (.05 if k > 6 else 0), .075, flat(('#d8923c', '#c87c2c', '#e2a650')[k % 3], .6), 12, rz=.052, ry=.062)
    g.poly([(bk - .28, y + .36, z + .155), (bk - .02, y + .27, z + .11), (bk + .04, y + .27, z - .0), (bk - .20, y + .30, z + .02)], cloth('#c83a34', '#f6efe0', .05))
    px, py = x - .02, y + .55
    g.lathe([(.05, 0), (.10, .01), (.02, .03), (.02, .12), (.20, .135), (.205, .145), (0, .142)], px, py, z, flat('#c8e4dc', .2), 26)
    a0, a1 = math.radians(-62), math.radians(236)
    ring = lambda q, h: [(px + q * math.cos(a0 + (a1 - a0) * k / 22), py + q * math.sin(a0 + (a1 - a0) * k / 22), z + h) for k in range(23)]
    lo, hi, mid = ring(.165, .146), ring(.180, .205), ring(.12, .222)
    for k in range(22):
        g.poly([lo[k], lo[k + 1], hi[k + 1], hi[k]], flat('#d8963c', .7))
        g.poly([hi[k], hi[k + 1], mid[k + 1], mid[k]], flat('#e8ac54' if k % 2 else '#c87c2c', .7))
        g.poly([mid[k], mid[k + 1], (px, py, z + .224)], flat('#e4a448' if k % 3 else '#a8283c', .6))
    for a in (a0, a1):
        g.poly([(px, py, z + .146), (px + .165 * math.cos(a), py + .165 * math.sin(a), z + .146), (px + .178 * math.cos(a), py + .178 * math.sin(a), z + .205), (px, py, z + .22)], flat('#a02438', .4))
    ex, ey = x + .47, y + .52                                        # the pan, straight from the stove
    q = len(g.v)
    g.lathe([(0, 0), (.17, 0), (.205, .045), (.195, .045), (.165, .012), (0, .012)], ex, ey, z + .012, flat('#26242c', .4), 26)
    g.tube([(ex + .18, ey - .02, z + .05), (ex + .42, ey - .05, z + .09)], .020, flat('#26242c', .5), 8)
    for a, b in ((-.08, .02), (.06, .06), (.04, -.07)):
        g.lathe([(0, .024), (.055, .022), (.072, .014)], ex + a, ey + b, z + .012, flat('#fffaf0', .3), 14)
        g.ball(ex + a, ey + b, z + .040, .028, flat('#ffb81c', .2), 10, rz=.018, ry=.028)
    lean(g, q, .30, ey, z + .02)
    fx, fy = x + .60 - 1.40, y + .60                                 # sea pinks and a dandelion
    g.lathe([(.050, 0), (.054, .01), (.054, .15), (.030, .20), (.034, .225), (.028, .225), (0, .02)], fx, fy, z, glass('#e4f2f0', .2), 16)
    for k in range(9):
        a, h = -.13 + .033 * k + .01 * (k % 2), .36 + .07 * math.sin(k * 1.9)
        g.tube([(fx, fy, z + .06), (fx + a * .5, fy - .01, z + .24), (fx + a, fy - .02, z + h)], .006, flat('#4a8a4a', .7), 5)
        g.ball(fx + a, fy - .02, z + h, .032 if k != 4 else .040, flat('#f08ab0' if k != 4 else '#ffcf2c', .7), 9, rz=.026)
    kx = x + 1.50
    g.lathe([(.042, 0), (.045, .01), (.045, .15), (.030, .18), (.010, .24), (.006, .245)], kx, y + .52, z, flat('#d8241f', .25), 14)
    g.lathe([(.042, 0), (.045, .01), (.045, .15), (.030, .18), (.010, .24), (.006, .245)], kx + .11, y + .56, z, flat('#f2b81c', .25), 14)
    for k in range(7):                                              # plates, a few forks
        g.lathe([(.06, 0), (.13, .014), (.135, .018), (.06, .010)], x + 1.66, y + .34, z + k * .014, flat(('#fdf8ec', '#a8cce4', '#f2d8c0')[k % 3], .2), 22)
    g.build()
    words("DOT'S", ux, z + .31, .085, '#b02a28', uy - .222, SHRIK, w=.19)
    # what the street has written on the cloth
    cs = ('#d8322c', '#2f6fae', '#e08a1c', '#2f8a5a', '#8a3a8a', '#d8322c', '#2f6fae', '#e0602c', '#2f8a5a')
    for k, ch in enumerate('BREAKFAST'):
        words(ch, x - .74 + k * .252, .520 + .018 * math.sin(k * 2.3), .275, cs[k], y - .040, MARKER, rot=.07 * math.sin(k * 1.7), name='text')
    d = G('crayon noink')
    sx, sz = x + 1.66, .53                                           # a sun; a horse by somebody who has seen one from below
    d.lathe([(.075, -.004), (0, -.005)], sx, y - .036, sz, flat('#f2b01c', .9), 16, 'y')
    for k in range(9):
        a = k * .698
        d.tube([(sx + .10 * math.cos(a), y - .040, sz + .10 * math.sin(a)), (sx + .15 * math.cos(a), y - .040, sz + .15 * math.sin(a))], .010, flat('#f2901c', .9), 4)
    d.build()
    # people: Mrs. Alvarez, who brought the rolls; Birdie, asleep on her feet; a man who only wanted to look at the boats. And the dog
    person('alvarez', x - 1.36, y + 1.10, 0, 'talk', i, glow=.30)
    person('birdie', x + .12, y + 1.15, 0, 'sleep', i, glow=.30)
    person('townb', x + 1.72, y + 1.10, 0, 'idle', i, flip=True, glow=.30, dress=4)
    person('biscuit', x - 1.52, y - .16, 0, 'sit', i, glow=.30)


def ledger(K, i):
    x, y, z = X(K.u), D(K.y), 1.0
    g = G('ledger')
    green, red, page = paint('#2f6a4a', .6, .3, .2, under='#c8a86a'), flat('#a8282c', .5), flat('#fdf5dc', .9)
    if i == 0:
        g.box(x - .165, x + .165, y - .045, y + .045, z - .215, z + .215, green)
        g.box(x + .164, x + .172, y - .036, y + .036, z - .205, z + .205, page)
        g.box(x - .172, x - .120, y - .050, y + .050, z - .218, z + .218, red)
        for a, b in ((1, 1), (1, -1)):
            g.slab([(x + a * .167, z + b * .217), (x + a * .167, z + b * .150), (x + a * .100, z + b * .217)][::(1 if b > 0 else -1)], y - .050, y - .045, red)
        g.box(x - .085, x + .125, y - .050, y - .045, z + .02, z + .125, page)
        g.tube([(x + .03, y - .03, z - .20), (x + .035, y - .05, z - .29)], .008, flat('#d8322c', .7), 5)
        g.build()
        words('PATRONS', x + .02, z + .072, .046, '#2a2030', y - .052, SLAB, w=.18)
        key(x, y, z, 7, '#fff0dc', .5)
        return
    w, h = .345, .225
    g.box(x - w - .015, x + w + .015, y + .012, y + .026, z - h - .015, z + h + .015, green)
    for sd in (-1, 1):
        g.sheet(lambda u, v, sd=sd: (x + sd * w * u, y - .035 * math.sin(math.pi * min(u * 1.25, 1.)) - .004, z - h + 2 * h * v), 12, 3, page)
    g.tube([(x, y - .010, z - h), (x, y - .010, z + h)], .007, flat('#c8b490', .9), 5)
    g.build()
    d = G('ink noink sharp')
    Y = lambda a: y - .035 * math.sin(math.pi * min(abs(a) / w * 1.25, 1.)) - .009
    r = random.Random(212)
    for sd in (-1, 1):
        for q in range(7):                                          # names on the left, fives of strokes on the right: she counted twice
            zz = z + h - .055 - q * .050
            if sd < 0:
                a, b = x - w + .035, x - w + .035 + r.uniform(.14, .23)
                d.tube([(a + (b - a) * k / 9, Y(a + (b - a) * k / 9 - x), zz + .008 * math.sin(k * 2.7 + q)) for k in range(10)], .0055, flat('#2f3f7a', .8), 4)
            else:
                for k in range(3):
                    a = x + .045 + k * .082
                    for e in range(4):
                        d.tube([(a + e * .013, Y(a - x), zz - .015), (a + e * .013, Y(a - x), zz + .016)], .0040, flat('#2f3f7a', .8), 4)
                    d.tube([(a - .008, Y(a - x) - .001, zz - .012), (a + .048, Y(a - x) - .001, zz + .013)], .0040, flat('#2f3f7a', .8), 4)
    d.build()
    if i == 2:
        s, a, zz = G('stamp noink sharp'), x + .02, z + .010
        for b in ((-.285, .285, .086, .104), (-.285, .285, -.104, -.086), (-.285, -.267, -.104, .104), (.267, .285, -.104, .104)):
            s.box(a + b[0], a + b[1], y - .056, y - .050, zz + b[2], zz + b[3], flat('#d8201c', .8))
        tip(s, 0, .20, a, zz)
        s.build()
        words('LICENSED', a, zz, .150, '#d8201c', y - .058, NARROW, rot=.20, w=.50)
    key(x, y, z, 7, '#fff0dc', .5)


def dots_plate(K, i):
    x, y, z, k = X(K.u), D(K.y), 1.0, 1.05
    g = G('plate')
    P = lambda c: flat(c, .16, .5)
    g.lathe([(0, 0), (.09 * k, 0), (.20 * k, .030), (.215 * k, .038), (.205 * k, .044), (.13 * k, .020), (0, .016)], x, y, z - .02, P('#fdf8f0'), 36)
    g.lathe([(.216 * k, .0385), (.207 * k, .0450), (.182 * k, .0375)], x, y, z - .02, P('#e0567c'), 36)
    g.lathe([(.172 * k, .0345), (.160 * k, .0310)], x, y, z - .02, P('#e0567c'), 36)
    lean(g, 0, .40, y, z)
    g.build()
    key(x, y, z, 7, '#fff0dc', .5)


def two_coins(K, i):
    x, y, z = X(K.u), D(K.y), 1.0
    g = G('coins')
    for a, b, r in ((-.080, .0, .070), (.075, -.02, .084))[:i + 1]:                                       # a dime, a nickel
        g.lathe([(0, .0), (r, 0), (r + .004, .006), (r + .004, .020), (r, .025), (r * .78, .022), (0, .024)], x + a, y + b, z, flat('#f2ecdc', .25, .9), 22)
    lean(g, 0, .55, y, z)
    g.build()
    key(x, y, z, 7, '#fff0dc', .5)


def dots_change(K, i):
    """the plate as the two of them see it, from above and close: 0 a dime lies on it, 1 only the nickel, which comes down beside it"""
    for o in list(bpy.data.objects):                                # a picture for itself: no lamp of the pier, no pier
        bpy.data.objects.remove(o, do_unlink=True)
    geo.world('#8a8098', '#8a8098', '#3a3044', .55)
    x, z, k = X(K.u), Z(K.y), 12.6
    if i == 0:
        g = G('plate')
        P = lambda c: flat(c, .16, .5)
        turn = lambda prof: [(r * k, -h * k) for r, h in prof]
        g.lathe(turn([(0, 0), (.09, 0), (.20, .030), (.215, .038), (.205, .044), (.13, .020), (0, .016)]), x, 0., z, P('#fdf8f0'), 96, 'y')
        g.lathe(turn([(.2155, .0392), (.2065, .0452), (.184, .0382)]), x, 0., z, P('#e0567c'), 96, 'y')
        g.lathe(turn([(.174, .0352), (.166, .0330)]), x, 0., z, P('#e0567c'), 96, 'y')
        for q in range(4):                                          # fifty years of forks
            a, b, w = (-.05, .03, .06, -.02)[q], (.055, -.062, .045, -.05)[q], (.5, -.3, .2, 1.1)[q]
            g.tube([((x + (a + t * .018 * math.cos(w)) * k), -.0166 * k, z + (b + t * .018 * math.sin(w)) * k) for t in range(-1, 2)], .011, flat('#d8cfca', .5), 4)
        lean(g, 0, -.84, 0., z)
        g.build()
    u = 1 / 28.
    silver, dark = flat('#eef0f6', .26, .9, .15), flat('#c4c8d6', .35, .7, .1)
    a, b, r = ((-20., 4., 17.), (21., -5., 21.))[i]                 # a dime, a nickel
    a, b, r, y = x + a * u, z + b * u * 1.15, r * u, -.0172 * k
    g = G('coins')
    g.lathe([(0, y), (r - .02, y), (r, y - .02), (r, y - .115), (r - .025, y - .14), (r * .91, y - .14), (r * .87, y - .105), (0, y - .105)], a, 0., b, silver, 64, 'y')
    face = [(-.10, -.60), (-.12, -.42), (-.30, -.36), (-.33, -.22), (-.30, -.14), (-.45, -.04), (-.35, .10), (-.34, .30), (-.20, .48), (.06, .55), (.30, .46), (.43, .22), (.42, -.02), (.30, -.20)]
    face += [(.44, -.24), (.50, -.42), (.36, -.50), (.26, -.38), (.30, -.62)] if i else [(.26, -.36), (.34, -.62)]         # one of the two wears his hair tied
    c, s_ = math.cos(.10 - .5 * i), math.sin(.10 - .5 * i)           # nobody lays them down straight
    turn = lambda p: (a + (p[0] * c - p[1] * s_) * r * .98, b + (p[0] * s_ + p[1] * c) * r * .98)
    g.slab([turn(p) for p in reversed(face)], y - .150, y - .104, dark)
    g.tube([(turn(p)[0], y - .152, turn(p)[1]) for p in ((-.30, .27), (-.05, .24), (.18, .10), (.26, -.10))], .014, silver, 5)
    g.ball(turn((-.24, .08))[0], y - .150, turn((-.24, .08))[1], .028, flat('#8a8ea6', .5), 8)
    for q in range(9):                                              # some letters round the edge, worn down to dots
        w = (.35 + q * .19) * math.pi
        p = turn((.70 * math.cos(w), .70 * math.sin(w)))
        if q not in (3, 4):
            g.ball(p[0], y - .108, p[1], .030, silver, 7, ry=.020)
    lean(g, 0, -.84, 0., z)
    g.build()
    light('AREA', (x - 3.4, -5.6, z + 4.6), 860, '#fff0dc', .8, (math.radians(50), 0, math.radians(-31)))
    light('AREA', (x + 6.0, -4.8, z + 1.2), 190, '#a9a4ff', 1.6, (math.radians(76), 0, math.radians(52)))


def old_ticket(K, i):
    """forty-nine years on the spike: table three, one short stack. 1: paid"""
    x, y, z = X(K.u), D(K.y), 1.0
    g = G('ticket')
    pap = flat('#ecc878', .95)
    g.sheet(lambda u, v: (x - .115 + .23 * u + .008 * math.sin(v * 5), y - .018 * math.sin(v * 4.4) - .010 * math.sin(u * 3.), z - .175 + .35 * v), 8, 12, pap)
    g.box(x - .112, x + .112, y - .030, y - .026, z + .118, z + .150, flat('#b0402c', .8))
    g.lathe([(0, -.034), (.013, -.034), (.013, -.028)], x + .01, y, z + .094, flat('#3a2418', .9), 10, 'y')
    for k, w in enumerate((.17, .12, .15)):
        g.tube([(x - .085 + w * q / 8, y - .031, z + .052 - k * .038 + .004 * math.sin(q * 2.6 + k)) for q in range(9)], .0058, flat('#5a4a6a', .8), 4)
    g.build()
    words('3', x + .062, z - .118, .072, '#5a4a6a', y - .032, MARKER)
    words('.15', x - .048, z - .118, .066, '#5a4a6a', y - .032, MARKER)
    if i == 1:
        words('PAID', x, z - .010, .150, '#d8201c', y - .044, NARROW, rot=.42, w=.25)
    key(x, y, z, 7, '#fff0dc', .5)


# ================================================================================================ the evening on Kettle Street
def dukes_ladder(K, i):
    """leans on the green front of Rosie's; the pane beside it is so new that it needs a cross"""
    x, y = X(K.u), D(K.y)
    wd, dk = wood('#d09a58', grime=.4), wood('#8a5a36', grime=.5)
    H, top, ln = 2.62, .34, -y - .10
    at = lambda a, t: (x + a * (1 - .16 * t) + top * t, y + ln * t, H * t)
    g = G('ladder')
    for a in (-.235, .235):
        g.tube([at(a, 0), at(a, 1.)], .034, wd, 8)
        g.lathe([(.05, 0), (.054, .03), (.04, .07)], *at(a, 0)[:2], 0, rubber(), 10)
    for k in range(8):
        t = .10 + k * .115
        p, q = at(-.235, t), at(.235, t)
        if k == 3:                                                  # this one is a hockey stick, or was
            g.tube([(p[0] - .16, p[1] - .02, p[2] + .02), (q[0] + .06, q[1] - .02, q[2]), (q[0] + .16, q[1] - .03, q[2] + .10)], .024, wood('#c84a34', grime=.2), 7)
            for e in (p, q):
                g.lathe([(.050, -.03), (.054, 0), (.050, .03)], e[0], e[1], e[2] + .01, flat('#e8e0d0', .9), 9)
        else:
            g.tube([p, q], .022, dk, 7)
    p = at(.235, .72)                                               # the tin of putty, his gloves
    g.tube([(p[0] + .02, p[1] - .02, p[2] + .05), (p[0] + .10, p[1] - .05, p[2] + .02), (p[0] + .12, p[1] - .05, p[2] - .06)], .010, steel(), 6)
    g.lathe([(.075, -.17), (.080, 0), (.074, 0), (.068, -.03), (0, -.03)], p[0] + .12, p[1] - .05, p[2] - .10, flat('#e8c22c', .4), 16)
    g.lathe([(.0785, -.12), (.0805, -.05)], p[0] + .12, p[1] - .05, p[2] - .10, flat('#c8302c', .5), 16)
    # what the old pane has become: a bucket of it, swept up, by him
    bx, by = x + .78, y + .02
    g.lathe([(.13, 0), (.165, .28), (.175, .285), (.160, .28), (.13, .22), (0, .22)], bx, by, 0, metal('#8a94a4', .4, .3, .5), 20)
    r = random.Random(6)
    for k in range(9):
        a, b, s = bx + r.uniform(-.10, .10), by + r.uniform(-.06, .06), r.uniform(.05, .10)
        g.poly([(a - s * .5, b, .22), (a + s * .6, b, .24), (a + r.uniform(-.04, .06), b - .02, .30 + s * 1.4)], flat('#c8f0f0', .05, .8))
    g.tube([(bx + .30, by + .30, .03), (bx + .20, by + .62, 1.24)], .016, wd, 7)
    g.slab([(bx + .18, .0), (bx + .43, .0), (bx + .36, .22), (bx + .26, .22)], by + .28, by + .34, flat('#d8a848', .95))
    g.build()
    # the pane
    a, z0, z1, d = X(K.u + 47), 1.02, 1.84, -.075
    s = G('soap noink flat')
    for f in (-1, 1):
        s.tube([(a - f * .36 * (1 - 2 * t / 9) + .012 * math.sin(t * 2.1), d, z0 + (z1 - z0) * t / 9) for t in range(10)], [.012] + [.030, .036, .030, .034, .036, .028, .034, .030] + [.012], flat('#fffaf0', .9), 6)
    s.build()
    c = G('card sharp')
    q = len(c.v)
    c.box(a - .34, a + .34, d - .012, d - .008, z0 - .235, z0 + .035, fa.lum('#fff6de', .30))
    tip(c, q, -.05, a, z0 - .08)
    c.build()
    words('WET PUTTY', a, z0 - .040, .140, '#a01414', d - .018, NARROW, rot=-.05, w=.62)
    words('I MEAN IT.', a, z0 - .172, .090, '#1a1020', d - .018, NARROW, rot=-.05, w=.40)


def tow_truck(K, i):
    """Mara's truck takes the fence out of town. On the bonnet the horseshoe that Horse 12 has not missed yet"""
    f, zr, y = -1, -.13, D(K.y, -.13)
    vh.tow_truck(K, K.u, K.y, face=f, dirt=.40, beacon=None, hook=None, who=None, title='QUINN', sub='TOWING', z=zr)
    P = lambda a, b, z: (X(K.u) + f * a, y + b, zr + z)
    g = G('horseshoe')
    cx, cy, cz = P(1.72, .80, 1.76)
    iron_ = metal('#e8b848', .25, .1, .2)
    g.ring(cx, cy, cz, .115, .190, cy - .030, cy + .030, iron_, 30, math.radians(128), math.radians(412))
    for sd in (-1, 1):
        a = math.radians(90 + sd * 40)
        g.ball(cx + .152 * math.cos(a), cy, cz + .152 * math.sin(a), .046, iron_, 10)
        for k in range(3):
            a = math.radians(270 + sd * (32 + k * 34))
            g.lathe([(0, -.034), (.012, -.034), (.012, -.030)], cx + .152 * math.cos(a), cy, cz + .152 * math.sin(a), flat('#4a2c18'), 8, 'y')
    g.box(cx - .05, cx + .05, cy - .045, cy + .045, cz - .36, cz - .165, iron())
    # NO ROAD THROUGH, on its way to the stove of the Lucky Spoon
    b1, b2 = wood('#c8783e', grime=.6), wood('#a85e34', grime=.7)
    lay = ((-2.98, -1.16, .20, 1.08, 1.36, b1, 0.), (-3.16, -1.30, .30, 1.375, 1.65, b2, .02), (-2.90, -1.05, .46, 1.665, 1.87, b1, -.025))
    for a0, a1, b, z0, z1, m, t in lay:
        q = len(g.v)
        p0, p1 = P(a0, b, z0), P(a1, b, z1)
        lo, hi = min(p0[0], p1[0]), max(p0[0], p1[0])
        g.slab([(lo, p0[2]), (hi, p0[2] + .02), (hi - .05, (p0[2] + p1[2]) / 2), (hi + .02, p1[2]), (lo + .03, p1[2]), (lo - .04, (p0[2] + p1[2]) / 2)], p0[1], p0[1] + .05, m)
        for e in (.12, .9):
            g.lathe([(0, -.010), (.018, -.008), (.020, 0)], lo + (hi - lo) * e, p0[1], (p0[2] + p1[2]) / 2 + .06, iron(), 8, 'y')
        tip(g, q, t, (lo + hi) / 2, (p0[2] + p1[2]) / 2)
    g.tube([P(-2.0, .16, 1.05), P(-2.0, .14, 1.90), P(-2.02, .60, 1.93)], .020, flat('#e8d8a8', .9), 7)                                                    # a rope; a red rag at the end
    x_, y_, z_ = P(-3.14, .28, 1.50)
    g.poly([(x_, y_, z_ + .06), (x_ + .20, y_ - .02, z_ - .02), (x_ + .16, y_ - .03, z_ - .20), (x_ + .05, y_ - .02, z_ - .13)], cloth('#d8241f'))
    # flowers in the cab door: from the whole laundry
    g.build()
    for t, a, b, z, h, w in (('THROUGH', -2.06, .20, 1.215, .140, 1.20), ('NO ROAD', -2.24, .30, 1.515, .140, 1.20)):
        p = P(a, b, z)
        words(t, p[0], p[2], h, '#fff0d0', p[1] - .006, NARROW, w=w, k=.10)


def sea_board(K, i):
    """two boards of the old fence, eight letters by eight people. Hangs on its left nail, which is where the script turns it"""
    x, y, z = X(K.u), D(K.y), 1.40                                  # the nail
    b1, b2 = wood('#5e4236', grime=.4, tone=.2), wood('#50362e', grime=.5, tone=.2)
    x0, x1 = x - .10, x + 1.235
    g = G('board')
    for z0, z1, m, e in ((z - .355, z + .075, b1, .03), (z - .815, z - .375, b2, -.02)):
        g.slab([(x0 + e, z0), (x1 + e * .5, z0 + .01), (x1 - .025, z0 + .15), (x1 + .02, z0 + .24), (x1 - .01, z1), (x0 - e, z1 - .01), (x0 + .015, (z0 + z1) / 2)], y, y + .045, m)
    g.box(x + .30, x + .37, y + .045, y + .08, z - .78, z + .04, b2)
    g.box(x + .92, x + .99, y + .045, y + .08, z - .78, z + .04, b2)
    for a, b in ((0, 0), (.02, -.60), (1.15, -.02), (1.13, -.66)):
        g.lathe([(0, -.016), (.018, -.012), (.022, 0)], x + a, y, z + b, steel(), 9, 'y')
    # who else was here: a hand, a paw, a wave
    pr = flat('#f2e6d0', .9)
    hx, hz = x + 1.105, z - .60
    g.lathe([(.040, -.004), (0, -.005)], hx, y, hz, pr, 12, 'y')
    for k in range(5):
        a = math.radians(40 + k * 25 if k else 5)
        g.tube([(hx + .040 * math.cos(a), y - .004, hz + .040 * math.sin(a)), (hx + .085 * math.cos(a), y - .004, hz + .085 * math.sin(a))], .012, pr, 6)
    g.tube([(x + .08 + .94 * k / 30, y - .005, z - .775 + .018 * math.sin(k * 1.25)) for k in range(31)], .011, flat('#4ac0d8', .8), 5)
    g.build()
    row = (('T', .095, -.145, .345, '#ff5a4a', SLAB, -.03, .22), ('O', .325, -.135, .330, '#ffd83c', BUNGEE, .06, .21), ('T', .640, -.145, .350, '#58c8ff', BUNGEE, .04, .21), ('H', .870, -.140, .340, '#7ae868', SLAB, -.05, .23),
           ('E', 1.090, -.150, .270, '#ffffff', NARROW, .03, .15), ('S', .230, -.575, .400, '#4ae8d8', SHRIK, -.05, .27), ('E', .530, -.565, .370, '#ff8ac8', SLAB, .06, .25), ('A', .850, -.575, .390, '#ffb030', BUNGEE, -.03, .29))
    for ch, a, b, h, c, fnt, rot, w in row:
        words(ch, x + a, z + b, h, c, y - .010, fnt, rot=rot, w=w, name='text', k=.34)
    d = G('drips noink')
    for a, b, c, l in ((.10, -.30, '#ff5a3c', .09), (.86, -.29, '#8ae070', .12), (.24, -.73, '#5ae0d0', .06), (.90, -.72, '#ffa030', .10)):
        d.tube([(x + a, y - .008, z + b), (x + a + .004, y - .008, z + b - l)], [.011, .015], flat(c, .7), 6)
    for e in (-1, 1):                                               # the O has a face: that was Pip
        d.ball(x + .325 + e * .024, y - .020, z - .118, .013, flat('#ffd83c'), 7)
    d.tube([(x + .297 + .008 * k, y - .020, z - .152 - .014 * math.sin(k * math.pi / 7)) for k in range(8)], .009, flat('#ffd83c'), 5)
    d.build()


def sea_pots(K, i):
    """under the board: the post it is nailed to, eight pots, one brush that will never be the same"""
    x, y = X(K.u), D(K.y)
    g = G('pots')
    dk = wood('#6a4630', grime=.6)
    g.box(x + .52, x + .62, y + .10, y + .19, 0, 1.50, dk)
    g.slab([(x + .50, 1.50), (x + .64, 1.50), (x + .57, 1.58)], y + .09, y + .20, dk)
    for a, b, r_ in ((.44, .02, .09), (.70, .04, .10), (.58, -.05, .075), (.60, .16, .10)):
        g.ball(x + a, y + b, r_ * .5, r_, stone('#c8b49a'), 10, rz=r_ * .72)
    cs = ('#ff5a3c', '#ffd23c', '#5ac8f0', '#8ae070', '#ffffff', '#ff8ab8')
    for k, c in enumerate(cs):
        a, b = x - .46 + (k % 4) * .205 + (.10 if k > 3 else 0), y - .02 - (.18 if k > 3 else 0)
        g.lathe([(.064, 0), (.070, .006), (.070, .150), (.076, .156), (.066, .158), (.064, .125), (0, .125)], a, b, 0, metal('#a8b0b8', .3, .2, .3), 16)
        g.lathe([(0, .128), (.0645, .130)], a, b, 0, flat(c, .2), 14)
        g.tube([(a - .040, b - .066, .150), (a - .042, b - .072, .10), (a - .040, b - .071, .055 + .02 * (k % 3))], [.013, .011, .015], flat(c, .3), 6)
        if k in (0, 2, 5):
            q = len(g.v)
            g.tube([(a, b, .10), (a + .012, b, .30)], .012, wood('#e0b070', grime=.1), 6)
            tip(g, q, (-.35, .30, -.22)[(0, 2, 5).index(k)], a, .13)
    g.build()


def pips_hammer(K, i):
    """held at its left end; most of the paint is on him"""
    x, y, z = X(K.u), D(K.y), 1.0
    g = G('hammer')
    g.tube([(x - .06, y, z), (x + .12, y, z - .008), (x + .31, y, z)], [.026, .020, .022], wood('#e0a860', grime=.2), 9)
    g.tube([(x - .05, y - .004, z), (x + .04, y - .004, z)], .029, flat('#58c8ff', .5), 9)
    g.slab([(x + .27, z - .10), (x + .36, z - .10), (x + .37, z - .02), (x + .37, z + .04), (x + .34, z + .15), (x + .30, z + .15), (x + .27, z + .04)], y - .034, y + .034, metal('#a8b0c0', .3, .15, .2))
    g.build()
    key(x, y, z, 8, '#fff0dc', .5)


SMALL, SOFT = dict(ink_w=1.05, ink_a=.92), dict(ink_w=.85, ink_a=.88)
THINGS = dict(
    walrus=dict(FAIR, look=SMALL, fn=walrus, u=408, y=264, cell=(-18, 18, -30, 6), frames=2, den=6),
    plate_rack=dict(FAIR, look=SOFT, fn=plate_rack, u=215, y=285, cell=(-28, 28, -38, 6), den=4),
    rack_plate=dict(FAIR, look=SMALL, fn=rack_plate, u=215, y=285, cell=(-8, 8, -35, -19), frames=8, den=6),
    champion_slate=dict(FAIR, fn=champion_slate, u=592, y=214, cell=(-28, 28, -74, -18), den=4),
    tin_duck=dict(FAIR, look=SOFT, fn=tin_duck, u=1214, y=205, cell=(-20, 22, -62, -26), frames=5, den=4),
    duck_pond=dict(FAIR, fn=duck_pond, u=1214, y=205, cell=(-96, 96, -66, -26)),
    duck_waves=dict(FAIR, fn=duck_waves, u=1214, y=205, cell=(-96, 96, -66, -22)),
    paper_cup=dict(FAIR, look=SMALL, fn=paper_cup, u=1262, y=270, cell=(-8, 8, -36, -18), den=6),
    blanket_lie=dict(FAIR, look=SOFT, fn=blanket_lie, u=902, y=300, cell=(-32, 24, -22, 8), frames=5, den=4),
    blanket_sit=dict(FAIR, look=SOFT, fn=blanket_sit, u=902, y=300, cell=(-22, 24, -38, 8), frames=5, den=4),
    nap_box=dict(FAIR, look=SOFT, fn=nap_box, u=500, y=238, cell=(-20, 20, -26, 8), den=4),
    gift_foil=dict(DARK, look=SMALL, fn=gift_foil, u=960, y=285, cell=(-20, 20, -42, -12), den=4),
    gift_spanner=dict(DARK, look=SMALL, fn=gift_spanner, u=960, y=285, cell=(-20, 20, -42, -12), den=4),
    chain_link=dict(DARK, look=SMALL, fn=chain_link, u=960, y=285, cell=(-9, 9, -32, -21), frames=2, den=6),
    breakfast=dict(DAWN, look=dict(ink_w=.70), fn=breakfast, u=1666, y=238, cell=(-76, 76, -74, 10), frames=4),
    ledger=dict(DAWN, look=SOFT, fn=ledger, u=1446, y=262, cell=(-14, 14, -40, -14), frames=3, den=6),
    dots_plate=dict(DAWN, look=SMALL, fn=dots_plate, u=1240, y=268, cell=(-10, 10, -36, -18), den=6),
    two_coins=dict(DAWN, look=SOFT, fn=two_coins, u=1230, y=268, cell=(-7, 7, -33, -21), frames=2, den=6),
    dots_change=dict(DAWN, look=dict(ink_w=.80, ink_a=.92), fn=dots_change, u=1240, y=200, cell=(-88, 88, -78, 78), frames=2),
    old_ticket=dict(DAWN, look=SOFT, fn=old_ticket, u=1240, y=268, cell=(-8, 8, -36, -18), frames=2, den=6),
    dukes_ladder=dict(EVE, fn=dukes_ladder, u=889, y=223, cell=(-20, 70, -92, 8)),
    tow_truck=dict(EVE, fn=tow_truck, u=664, y=262, cell=(-100, 104, -92, 12)),
    sea_board=dict(EVE, look=SOFT, fn=sea_board, u=59, y=217, cell=(-10, 44, -46, -8), den=4),
    pips_hammer=dict(EVE, look=SMALL, fn=pips_hammer, u=104, y=228, cell=(-5, 14, -35, -19), den=6),
    sea_pots=dict(EVE, look=SOFT, fn=sea_pots, u=74, y=217, cell=(-22, 28, -50, 8), den=4))
