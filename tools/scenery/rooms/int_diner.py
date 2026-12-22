"""int_diner - the Lucky Spoon. SUPPER AT DOT'S.

Picture: a dining car that somebody bricked into a street. A long barrel ceiling of cream enamel with chrome ribs, one line of warm
neon running along its foot from wall to wall, and under it everything that keeps a street alive: a window, a pass, a pie case.
Light: the last sun falls through the street window on the left, the kitchen is the brightest hole in the wall, the neon spoon the
heart above it. Red vinyl and shade below y 160, so that heads and the counter stand out.

Stories on the walls
* The photographs: Dot on opening day 1938, two boys who ate here for years (Nico and Eli), the ball club that never won.
* THE FIRST DOLLAR hangs in a frame, with an IOU beneath it: somebody borrowed it in 1974.
* The fish over the booth PAID HIS TAB. The certificate says grade A, the plate below it: YES, THE KITCHEN TOO.
* PIE FIXES MOST THINGS on the pie case. The community board looks for a cat (it sleeps on the radiator two steps to the left);
  beside the board hangs Eli, until he is home.
* Every regular has a spoon with a name tape on the rail; one hook is empty. A toy tram runs on the ledge under the ceiling.
* Table three, x 80: after Act IV a hand-written card, RESERVED (SUNDAYS)."""
import math
import random

from kit import art2d
from kit import inside as ins
from kit import props as kp
from kit import shopfit as sf
from kit.arch import *
from scn import core, geo
from scn.all import *

FOOT = 196.
LOOK = dict(ins.LOOKS['warm'], exposure=1.16, sat=1.10)
PREVIEW = ['nico', 'tess', 'townd', 'mara', 'eli']
STATES = dict(
    eli_gone_a=dict(region=(204, 224, 124, 150), requires='boss_rook'),            # he is home: nobody needs the poster any more
    reserved=dict(region=(62, 100, 200, 226), requires='act4_done'),               # table three has a name now
)

RED, CREAM, INK = '#b8262e', '#efe2c4', '#2a1c24'


def light(K):
    ins.light(K, 'warm', wall=.92, high=1.5)


def chrome_():
    return sf.ss('#d2d6dc', .22)


# ================================================================================================= the shell
def ceiling(K, y=48):
    """barrel of cream enamel panels, chrome ribs, a red and a teal line; it leaves the wall at line y and comes towards the viewer"""
    z0 = Z(y)
    Q = (y + 46) / 19.
    a, b = X(-130), X(K.W + 130)
    P = lambda x, t, o=0.: (x, -Q + (Q - o) * math.cos(t), z0 + (Q - o) * math.sin(t))
    cream, warm = paint('#f0e2c2', .30, .12, .35, under='#a89070', coat=.3), paint('#e8d4ac', .30, .15, .4, under='#a89070', coat=.3)
    red, teal, ch = paint(RED, .3, .1, .3), paint('#3a8a84', .3, .1, .3), chrome_()
    g = G('barrel')
    n, T = 22, 1.32
    step = 2.36
    k0 = math.floor(a / step) - 1
    for i in range(k0, int(b / step) + 2):
        x0, x1 = i * step + .012, (i + 1) * step - .012
        for j in range(n):
            t0, t1 = T * j / n, T * (j + 1) / n
            m = red if j == 5 else teal if j == 7 else (cream if i % 2 else warm)
            g.poly([P(x0, t0), P(x1, t0), P(x1, t1), P(x0, t1)], m)
        for w, o in ((.085, .05), (.03, .085)):                                   # rib over the joint
            for j in range(n):
                t0, t1 = T * j / n, T * (j + 1) / n
                A, B = [[P(x1 - w, t, 0), P(x1 - w, t, o), P(x1 + w, t, o), P(x1 + w, t, 0)] for t in (t0, t1)]
                for h in range(3):
                    g.poly([A[h], A[h + 1], B[h + 1], B[h]], ch)
        for j in (3, 11, 17):                                                     # rivets
            for s in (-.16, .16):
                p = P(x1 + s, T * j / n, .012)
                g.ball(*p, .022, ch, 6)
    g.box(a, b, -.16, 0, z0 - .20, z0 - .03, ch)                                 # the cove
    g.box(a, b, -.24, 0, z0 - .03, z0 + .02, ch)
    g.build()
    return z0


def shell(K):
    z0 = ceiling(K)
    r = ins.Room(K, wall=tiles('#d2dfc4', .30, .15, '#a8b498', .25, .5), dado=None, dado_y=161, rail=None, post=None, trim='#c8ccd2', top=44, skirt=.17)
    r.window(97, 58, 98, 88, 'kettle_spoon', style='shop', cols=2, frame='#c23a34', blind=.16, curtains='short', cc='#d8584a', label='LUCKY|SPOON', lc='#f0c060', sill='pie', name='street')
    sf.kitchen_pass(K, 330, 452, 96, 147, wall=r, cook='townc', dress=5, name='pass')
    r.door(606, style='swing', color='#2f7f78', sign='KITCHEN', name='swing')
    # tufted red vinyl up to y 161, a chequered belt above it, chrome lines
    v, ch = ins.quilt('#a02630', .34, .34), chrome_()
    z1 = r.z(161)
    r.strip(.17, z1 - .05, .05, v)
    r.strip(z1 - .05, z1, .09, ch)
    r.strip(z1, z1 + .26, .02, checker('#b03036', '#f0e6cc', .13, .3))
    r.strip(z1 + .26, z1 + .29, .05, ch)
    r.done()
    # the long warm line under the ceiling
    with grab() as o:
        g = G('cove noink')
        g.tube([(X(-130), -.20, z0 - .11), (X(K.W + 130), -.20, z0 - .11)], .022, emit('#ff8a5a', 9, 3.2), 8)
        g.build()
        for i in range(5):
            geo.light('AREA', (X(64 + i * 128), -.42, z0 - .02), 46, '#ff9a68', 4.4, (math.radians(170), 0, 0), .2)
    # both ends: a post of ribbed chrome
    g = G('posts')
    for u, s in ((0, -1), (K.W, 1)):
        x = X(u)
        g.box(x - .30, x + .30, -.30, 0, 0, z0, paint('#8a2028', .4, .2, .5))
        for i in range(7):
            q = x - .24 + i * .08
            g.tube([(q, -.31, .2), (q, -.31, z0 - .2)], .022, ch, 7)
    g.build()
    ins.floor(K, ins.lino('#cdbf9f', '#969490', .56, 1.36, .30, .55), border='#7a3a38', path=((86, 372), (150, 312), (260, 282), (380, 284), (560, 288)), wear=.16)
    ins.doormat(K)
    return r


# ================================================================================================= left: table three, the photographs, the board
def _note(lines, bg='#f6f0dc', fg='#2a2436', w=150, h=110, f='PermanentMarker-Regular.ttf'):
    return sf._note('|'.join(lines), bg, fg, w=w, h=h)


def left(K):
    # the wall telephone beside the window
    sf.wall_phone(K, 19, 142, numbers=())
    # photographs: opening day, two boys, the club
    sf.photo(K, 167, 68, .62, .46, who=(('dot', 'victory', 1, False),), words='OPENING DAY 1938')
    sf.photo(K, 193, 71, .52, .56, who=(('nico', 'victory', 1, False), ('eli', 'talk', 0, True)), tone=None, bg='#d8b070', words='TWO SPOONS, ONE PIE', rot=.04)
    ins.frames(K, 158, 208, 87, 119, ('team', 'cook', 'tram', 'dog'), size=(.34, .50))
    ins.noticeboard(K, 181, 136, 1.45, .84, posters=('lostcat', 'fair'))
    if K.state != 'eli_gone_a':
        geo.card(art2d.poster('missing'), X(214.5), Z(137), .40, .57, y=-.016, rot=.03, fade=.08, name='card sharp')
    if K.state == 'reserved':                                                     # it stands on the table of the booth (a prop at y 248)
        d = D(248) + 1.02
        g = G('card stand flat')
        g.box(X(78) - .30, X(78) + .30, d - .02, d + .02, .78, 1.13, flat('#fff6dc', .7))
        g.build()
        geo.card(sf._note('RESERVED|(SUNDAYS)', '#fff6dc', '#8a1c2a', w=190, h=100), X(78), .97, .58, .30, y=d - .03, glow=.35, name='card sharp flat')
        g = G('flower flat')
        x = X(80) + .40
        g.lathe([(.04, 0), (.055, .06), (.03, .14), (.04, .16), (0, .16)], x, d, .78, flat('#5a9ac0', .2), 10)
        g.tube([(x, d, .92), (x + .03, d, 1.10)], .010, flat('#3a7a3a'), 5)
        g.ball(x + .03, d, 1.12, .055, flat('#f0b030', .5), 8)
        g.build()


def low_left(K):
    """under the window: the radiator, and on it the very cat the board is looking for; a gumball machine; yesterday's papers"""
    ins.radiator(K, 97, 1.9, .80, c='#d8ccb0')
    ins.cat(K, 104, .84, -.16, '#3a3038', 'sleep', name='lostcat')
    g, r = G('gumballs'), random.Random(12)
    x, y = X(196), -.34
    c = paint(RED, .3, .15, .3, coat=.4)
    g.lathe([(.20, 0), (.21, .04), (.07, .10), (.06, .52), (.10, .56), (.17, .60), (.17, .78), (.13, .82), (0, .82)], x, y, 0, c, 18)
    g.box(x - .05, x + .05, y - .185, y - .15, .64, .74, chrome_())
    for i in range(150):
        t, q, h = r.uniform(0, 6.28), r.uniform(.05, .17), r.uniform(.86, 1.12)
        k = math.sqrt(max(.0, .19 ** 2 - (h - 1.0) ** 2))
        g.ball(x + min(q, k) * math.cos(t), y + min(q, k) * math.sin(t), h, .030, flat(r.choice(['#e84a3a', '#f0c040', '#4a9ad0', '#f4efe4', '#5ab06a', '#e88ab0']), .3), 6)
    g.lathe([(.20 * math.sin(a), 1.0 - .20 * math.cos(a)) for a in (math.pi * (.14 + .72 * i / 10) for i in range(11))], x, y, 0, glass(refl=.10, dirt=0.), 18)
    g.lathe([(.12, 1.17), (.12, 1.20), (.05, 1.24), (0, 1.25)], x, y, 0, c, 16)
    g.box(X(150) - .30, X(150) + .30, -.42, -.10, 0, .56, wood('#6a3e28', rough=.4))                      # the paper box
    g.box(X(150) - .34, X(150) + .34, -.44, -.08, .56, .59, wood('#4a2c1c', rough=.4))
    for i in range(7):
        g.box(X(150) - .20, X(150) + .20, -.40, -.12, .59 + i * .018, .605 + i * .018, flat('#e8e2d2' if i % 2 else '#d0c8b4', .9))
    g.build()
    geo.card(art2d.newspaper('DOT WON\'T SELL'), X(150), .30, .40, .44, y=-.435, name='card sharp')


# ================================================================================================= middle: neon, menu, counter, pass
def spoon(K, r):
    """the sign everybody knows, in neon: a spoon, a horseshoe of light and the name"""
    with grab() as o:
        geo.text('LUCKY SPOON', X(394), r.z(75), .47, emit('#ff3a64', 7, 2.3), 'Righteous-Regular.ttf', y=-.10, ext=.02, width=3.75, name='neon sharp')
        g = G('spoon neon')
        z, x0, x1 = r.z(86), X(330), X(456)
        c = emit('#ffc860', 8, 2.8)
        g.tube([(x0 + .60, -.09, z), (x1, -.09, z)], .026, c, 7)
        g.tube([(x0 + .30 + .30 * math.cos(t), -.09, z + .12 * math.sin(t)) for t in (2 * math.pi * i / 22 for i in range(23))], .026, c, 7)
        g.build()
        geo.light('AREA', (X(391), -.5, r.z(76)), 46, '#ff6a80', 3.6, (math.radians(-90), 0, 0), .4)
    g = G('sign back')                                                            # a dark board so that the letters stand out, on two brackets
    n, w, h, z = 10, 2.18, .36, r.z(76.5)
    g.slab([(X(393) + sx * (w - h) + h * math.cos(t), z + h * math.sin(t)) for sx, a0 in ((1, -90), (-1, 90)) for t in (math.radians(a0 + 180 * i / n) for i in range(n + 1))], -.06, 0, paint('#4a1424', .35, .15, .4, coat=.4))
    g.build()
    K.flicker('neon', (318, 464, 52, 96), o, 'buzz', every=[7, 16])
    K.glow(391, 76, 62, '#ff5a80', .2, link='neon')


def middle(K, r):
    spoon(K, r)
    sf.menu_boards(K, 224, 318, 74, 104, menu=(sf.MENU_DINER[0], sf.MENU_DINER[2], sf.MENU_DINER[4]), title="DOT SAYS EAT", name='menu')
    sf.cereal_shelf(K, 262, 318, 132)
    sf.back_bar(K, 228, 462, front='#a8242c', gaps=[(228, 262), (276, 316), (362, 400), (430, 462)], name='bar')
    sf.coffee_machine(K, 245, name='coffee')
    sf.pie_case(K, 296, w=1.25, h=.86)
    sf.coffee_machine(K, 446, pots=2, sign='DECAF. WHY?', name='decaf')
    # the first dollar and what became of it
    g = G('first dollar')
    x, z = X(238), Z(127)
    g.box(x - .30, x + .30, -.03, 0, z - .19, z + .19, wood('#4a2c1c', rough=.4))
    g.build()
    geo.card(sf._note('FIRST|DOLLAR 1938', '#a8c0a0', '#24402c', w=170, h=90), x, z, .52, .30, y=-.036, name='card sharp')
    geo.card(sf._note("IOU $1|DOT, '74", '#f2e08a', '#2a2430', w=110, h=90), x + .02, z - .36, .42, .30, y=-.02, rot=-.08, name='card sharp')


# ================================================================================================= right: the booth, the fish, the kitchen door
def fish(K, u, y):
    """mounted fish; its plaque says PAID HIS TAB"""
    g = G('fish')
    x, z = X(u), Z(y)
    w = wood('#5a3420', rough=.35)
    n = 26
    g.slab([(x + 1.02 * math.cos(2 * math.pi * i / n), z + .36 * math.sin(2 * math.pi * i / n)) for i in range(n)], -.05, 0, w)
    body = [(-.74, .02), (-.60, .10), (-.36, .19), (-.05, .21), (.28, .13), (.50, .05), (.78, .22), (.72, .02), (.80, -.17), (.50, -.04), (.26, -.12), (-.10, -.18), (-.42, -.15), (-.64, -.07)]
    g.slab([(x + p, z + q + .02) for p, q in body], -.13, -.05, paint('#5a8a90', .25, .1, .3, coat=.5))
    g.slab([(x + p * .82 - .06, z + q * .5 - .04) for p, q in body[:11]] + [(x + .1, z - .10), (x - .4, z - .11)], -.145, -.13, flat('#e0c890', .3))
    g.slab([(x - .22, z + .20), (x - .10, z + .32), (x + .16, z + .28), (x + .18, z + .17)], -.11, -.08, flat('#3a666c', .4))
    g.slab([(x - .24, z - .02), (x - .02, z - .12), (x - .06, z + .04)], -.17, -.145, flat('#3a666c', .4))
    g.lathe([(0, -.02), (.045, -.01), (.05, 0)], x - .52, -.145, z + .06, flat('#f8f0d8', .2), 10, 'y')
    g.lathe([(0, -.012), (.022, -.006), (.024, 0)], x - .53, -.165, z + .06, flat('#1c1420', .2), 8, 'y')
    g.build()
    g = G('plaque')
    g.box(x - .40, x + .40, -.075, -.05, z - .34, z - .19, sf._bra())
    g.build()
    sf._word('PAID HIS TAB', x, z - .265, .10, INK, -.08, w=.70)


def spoons(K, u0, u1, y):
    """every regular has a spoon on this rail, with a name tape under it; one hook is empty and has been polished"""
    g, r, ch = G('regulars'), random.Random(61), chrome_()
    z = Z(y)
    g.box(X(u0), X(u1), -.05, 0, z - .05, z + .09, wood('#4a2c1c', rough=.4))
    n = int((u1 - u0) / 5.4)
    for i in range(n):
        x = X(u0) + (X(u1) - X(u0)) * (i + .5) / n
        g.tube([(x, -.05, z + .02), (x, -.10, z + .01), (x, -.10, z + .05)], .010, sf._bra(), 5)
        if i == 5:
            continue
        k = r.uniform(.85, 1.15)
        g.box(x - .014, x + .014, -.10, -.085, z - .30 * k, z + .01, ch)
        g.ball(x, -.095, z - .37 * k, .055, ch, 10, rz=.085, ry=.02)
        g.box(x - .055, x + .055, -.056, -.05, z - .035, z - .005, flat(r.choice(['#f4efe4', '#f0dc6a', '#cfe4ea'])))
    g.build()


def booth(K, u, y):
    g = G('booth')
    kp.p_booth_seat(g, X(u), D(y), None)
    g.build()


def right(K):
    booth(K, 513, 229.5)
    d = D(229.5) + .55
    living('supper_a', 'townb', X(490), d, .06, anim='sit_talk', n=6, fps=5, clip=(472, 512, 176, 232), wait=[3, 8], dress=3)
    living('supper_b', 'towna', X(536), d, .06, anim='sit', n=4, fps=3, flip=True, clip=(516, 556, 176, 232), wait=[2, 6], dress=6)
    fish(K, 512, 124)
    # above it: a certificate, the clock, a pennant
    g = G('frames right')
    for u, y, w, h in ((474, 122, .56, .46),):
        g.box(X(u) - w / 2 - .03, X(u) + w / 2 + .03, -.03, 0, Z(y) - h / 2 - .03, Z(y) + h / 2 + .03, wood('#3a2418', rough=.4))
    g.build()
    geo.card(sf._note('GRADE|A', '#f6eed8', '#1e5a3c', font_='AlfaSlabOne-Regular.ttf', w=170, h=140), X(474), Z(122), .54, .44, y=-.036, name='card sharp')
    geo.card(art2d.label('YES, THE KITCHEN TOO', '#f4efe4', RED), X(473), Z(136.5), .92, .20, y=-.02, name='card sharp')
    spoons(K, 474, 588, 62)
    ins.clock(K, 566, 92, .27, (6, 52), 'sunburst', name='clock')
    sf.photo(K, 484, 88, .60, .44, who=(('towna', 'victory', 1, False), ('townb', 'victory', 0, False), ('townc', 'victory', 2, True)), words='0 : 9, BUT WHAT A NIGHT')
    ins.pool(K, 520, 118, 150, '#ffd29a', 2.0)
    ins.coats(K, 566, 136, 1.2, things=('coat', 'hat', 'scarf', 'jacket'), n=4)
    ins.sconce(K, 540, 98, 'tulip')


# ================================================================================================= lamps, foreground
def overhead(K):
    ins.fan(K, 120, 20, r=.95, speed=64, lamp=False, name='fan2', a0=1.1)
    ins.pendant(K, 208, 52, d=-1.7, style='dome', c='#b8262e', name='lamp_a', power=80)
    ins.pendant(K, 512, 60, d=-1.7, style='dome', c='#b8262e', name='lamp_b', power=95)
    ins.fan(K, 452, 20, r=.95, speed=70, lamp=False)


def tram(K):
    """a toy tram runs on the ledge under the ceiling, from one wall to the other, as it has since 1938"""
    y0 = 48.
    with grab() as o:
        g = G('toy tram')
        x, z = X(-135), Z(y0) + .02
        c, w = paint(RED, .3, .1, .2, coat=.4), emit('#ffd890', 3, 1.6)
        for k in range(2):
            a = x + k * .66
            g.box(a - .30, a + .30, -.23, -.08, z + .05, z + .17, c)
            g.box(a - .30, a + .30, -.22, -.09, z + .17, z + .30, paint('#f0e2c2', .3))
            g.box(a - .33, a + .33, -.235, -.07, z + .30, z + .34, paint('#5a2024', .4))
            for i in range(4):
                g.box(a - .26 + i * .14, a - .16 + i * .14, -.226, -.2, z + .195, z + .275, w)
            for i in (-.18, .18):
                g.lathe([(0, -.02), (.05, -.02), (.05, 0)], a + i, -.215, z + .055, iron(), 12, 'y')
        g.build()
    K.sprite('tram', 'drift', -135, y0, o, to=[920, 0], mode='pass', speed=22, wait=[6, 14])


def front(K):
    # the bell over the door: it hangs where one comes in, on a curl of spring steel
    with grab() as o:
        g = G('fg bell')
        x, d, z = X(84), D(352), Z(6, D(352))
        g.box(x - .9, x + .9, d - .03, d + .03, z + .62, z + .74, wood('#3a2418'))
        pts = [(x - .55 + .5 * i / 20, d, z + .62 - .20 * math.sin(math.pi * .5 * i / 20) + .05 * math.sin(i * 1.5)) for i in range(21)]
        g.tube(pts, .02, steel(), 6)
        g.lathe([(.05, .40), (.09, .36), (.13, .20), (.17, .10), (.21, .05), (.17, .05), (0, .05)], x, d, z, sf._bra(), 18)
        g.tube([(x - .05, d, z + .42), (x, d, z + .40)], .02, steel(), 6)
        g.ball(x, d, z + .04, .045, sf._bra(), 8)
        g.build()
    K.front('bell', [(84, 6)], o, parallax=1.15, fade=False)
    with grab() as o:
        g = G('fg table')
        x, d = X(470), D(397)
        g.box(x - 1.5, x + 1.5, d - .6, d + .5, .70, .76, paint('#8a2028', .3, .1, .2))
        g.box(x - 1.52, x + 1.52, d - .62, d + .52, .66, .70, chrome_())
        g.box(x - 1.45, x + 1.45, d - .55, d + .45, -.2, .66, paint('#5a1820', .4))
        g.box(x - .22, x + .02, d - .1, d + .1, .76, 1.06, chrome_())
        for q, c in ((.18, '#c0281e'), (.34, '#e0b030')):
            g.lathe([(.06, 0), (.065, .22), (.025, .30), (.018, .37), (0, .37)], x + q, d, .76, flat(c, .3), 12)
        g.lathe([(.07, 0), (.07, .16), (.05, .20), (.05, .26), (0, .27)], x - .48, d, .76, flat('#e8e0d0', .2), 12)
        g.build()
    K.front('sauces', [(470, 397)], o, parallax=1.2)


def beyond(K):
    """what a very wide screen sees past the two posts: more of the same car, a poster, a plant"""
    for u, n in ((-52, 'fair'), (K.W + 50, 'dance')):
        geo.card(art2d.poster(n), X(u), Z(126), .62, .86, y=-.03, name='card sharp')
        ins.sconce(K, u, 98, 'tulip')
    booth(K, -62, 229.5)
    ins.plant(K, K.W + 62, None, 'rubber')


def build(K):
    # 'look_spot' (rooms.json, table three, last in the list) is a place to look at, not a thing: the tool has no model for it
    data = getattr(K, 'data', None)
    if data:
        K.data = dict(data, props=[p for p in data['props'] if p['type'] != 'look_spot'])
    beyond(K)
    r = shell(K)
    left(K)
    low_left(K)
    middle(K, r)
    right(K)
    overhead(K)
    tram(K)
    front(K)
    K.puddle(0, 214, 640, 146, .10)                                               # the floor is polished
    K.glow(88, 104, 74, '#ffb080', .16)
    K.glow(391, 122, 64, '#ffd090', .16)
    K.glow(600, 220, 38, '#ff6ab0', .2, flicker='neon')
    K.glow(512, 190, 52, '#ffc890', .12)
    K.add_ambient('dust_motes', 34, 70, w=128, h=130)
