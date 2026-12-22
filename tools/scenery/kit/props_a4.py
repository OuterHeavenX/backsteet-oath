"""Act IV's solid things: the pier's, the fair's and uptown's. Same rules as kit/props.py, which finds these functions by name:
p_<type>(g, x, d, p): x = middle in metres, d = depth of the FRONT foot, p = the entry in rooms.json.
Types in UNSEEN are only places to press ACTION at; what one looks at there (medals, photographs, a wall phone) belongs to the room's picture.
"""
import math
import random

from scn import core, geo
from scn.all import *
from .arch import pottery

UNSEEN = {'look_spot', 'medal_wall', 'photo_wall', 'shelf_missing', 'wall_phone'}
NEW = ('bottle_bucket brass_line breaker_box champagne_cart coffee_urn column counter_desk counter_taffy desk_bell desk_phone harold horse_12 lift_button '
       'lift_piano phone_receiver photo_booth planter_tall shelf_crank shredder sign_stand striker_pad telescope velvet_bench velvet_rope').split()
SLAB, WIDE, HAND, FIRM = 'Bungee-Regular.ttf', 'BebasNeue-Regular.ttf', 'AlfaSlabOne-Regular.ttf', 'Barlow-SemiBold.ttf'     # FIRM: Greyline's own
VELVET, PLUM, NAVY, CREAM_ = '#7a2446', '#4c1c3c', '#22345c', '#f2e8d4'


class kp:                       # helpers of kit/props.py, looked up when they are needed (that file imports this one)
    @staticmethod
    def _counter(*a, **k):
        from . import props
        return props._counter(*a, **k)

    @staticmethod
    def _jar(*a, **k):
        from . import props
        return props._jar(*a, **k)

    @staticmethod
    def _register(*a, **k):
        from . import props
        return props._register(*a, **k)


def _mood():
    return getattr(core.K, 'mood', None)


def marble(c='#e9e5df'):
    return stone(c, .16, .06, .3, False, .02)


def granite(c='#26262e'):
    return stone(c, .14, .04, .7, False, .02)


def lacquer(c='#17141a'):
    return paint(c, .07, .04, .05, coat=1.)


def _letters(t, x, z, h, c='#2a2420', y=0., font=WIDE, width=None, e=None, ext=.003):
    return text(t, x, z, h, emit(c, *e) if e else flat(c, .5), font, y=y, ext=ext, bev=0, name='t sharp', width=width)


def _plate(g, pts, z0, z1, mat, top=None):
    """outline [(x, y)] seen from above (counter-clockwise), pulled up from z0 to z1"""
    n = len(pts)
    for i in range(n):
        (a, b), (c, d) = pts[i], pts[(i + 1) % n]
        g.poly([(a, b, z0), (c, d, z0), (c, d, z1), (a, b, z1)], mat, True)
    g.poly([(a, b, z1) for a, b in pts], top or mat)


def _bell(g, x, y, z, s=1.):
    b = brass()
    g.lathe([(.105 * s, 0), (.11 * s, .012 * s), (.10 * s, .022 * s), (0, .022 * s)], x, y, z, flat('#241c20', .3), 24)
    g.lathe([(.092 * s, .022 * s), (.088 * s, .05 * s), (.066 * s, .078 * s), (.03 * s, .092 * s), (.012 * s, .094 * s), (.012 * s, .112 * s), (.02 * s, .116 * s), (.018 * s, .128 * s), (0, .13 * s)], x, y, z, b, 26)


def _wheel(g, x, y, z, r, mat, spokes=6, w=.035, dp=.04):
    g.ring(x, y, z, r - w, r, y - dp / 2, y + dp / 2, mat, 34)
    for k in range(spokes):
        a = k * 2 * math.pi / spokes + .3
        g.tube([(x, y, z), (x + (r - w * .6) * math.cos(a), y, z + (r - w * .6) * math.sin(a))], w * .32, mat, 6)
    g.lathe([(0, -dp), (w * 1.3, -dp * .9), (w * 1.3, dp), (0, dp)], x, y, z, mat, 14, 'y')


def _receiver(g, x, y, z, ang=0., s=1.):
    """a black telephone receiver, middle at (x, z); ang turns it in the picture"""
    m, ca, sa = lacquer(), math.cos(ang), math.sin(ang)
    P = lambda u, v: (x + (u * ca - v * sa) * s, y, z + (u * sa + v * ca) * s)
    g.tube([P(-.10, 0), P(-.07, .035), P(0, .045), P(.07, .035), P(.10, 0)], [.020 * s, .018 * s, .016 * s, .018 * s, .020 * s], m, 9)
    for sd in (-1, 1):
        g.tube([P(sd * .10, .012), P(sd * .10, -.035)], [.030 * s, .042 * s], m, 14)


def _curl(g, a, b, r=.018, n=11, sag=.1, wire_=.005):
    """curly cord from a to b"""
    pts = []
    for i in range(n * 8 + 1):
        t = i / (n * 8)
        q = t * n * 2 * math.pi
        pts.append((a[0] + (b[0] - a[0]) * t + r * math.cos(q), a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t - sag * 4 * t * (1 - t) + r * math.sin(q)))
    g.tube(pts, wire_, flat('#17141a', .4), 4)


# ================================================================================================= the pier and the fair
def p_telescope(g, x, d, p):
    i, b, y = paint('#2f5a5a', .4, .45, .5, under='#8a5a3a'), brass(), d + .17
    g.lathe([(.20, 0), (.20, .05), (.15, .08), (.07, .16), (.055, .30), (.05, .80), (.07, .84), (.07, .90), (0, .91)], x, y, 0, i, 20)
    for k in range(4):
        a = k * math.pi / 2 + .5
        g.ball(x + .165 * math.cos(a), y + .165 * math.sin(a), .058, .016, b, 8)
    g.box(x - .065, x + .065, y - .10, y - .04, .52, .72, b)                      # the coin box
    _letters('10c', x, .66, .06, '#4a2a18', y - .104)
    g.box(x - .025, x + .025, y - .108, y - .10, .565, .575, flat('#1c1410'))
    for sd in (-1, 1):
        g.tube([(x, y + sd * .05, .88), (x, y + sd * .085, .96), (x, y + sd * .085, 1.04)], .016, i, 6)
    A, B = (x + .27, y, .97), (x - .30, y, 1.13)
    L = lambda t: tuple(A[k] + (B[k] - A[k]) * t for k in range(3))
    g.tube([L(0), L(.10)], .024, flat('#1c1a20', .4), 12)
    g.tube([L(.10), L(.13), L(.40), L(.41), L(.86), L(.87), L(1.)], [.035, .042, .044, .056, .060, .074, .078], b, 18)
    g.tube([L(.997), L(1.004)], .064, glass(refl=.4), 16)
    g.lathe([(0, -.10), (.028, -.10), (.028, .10), (0, .10)], x, y, 1.05, b, 12, 'y')


def p_bottle_bucket(g, x, d, p):
    y = d + .24
    g.lathe([(.165, 0), (.17, .02), (.215, .27), (.228, .275), (.228, .29), (.205, .285), (.16, .06), (0, .05)], x, y, 0, galv(), 26)
    g.lathe([(.184, .10), (.205, .22)], x, y, .001, paint('#c8342c', .45, .5, .3), 26)
    for sd in (-1, 1):
        g.ring(x + sd * .235, y, .22, .028, .040, y - .01, y + .01, galv(), 12)
    milk = paint('#f6f1e4', .18, .03, .08, coat=.6)
    for a, q, z in ((-.09, .02, .10), (.02, .07, .13), (.11, .03, .09), (-.03, -.07, .08), (.08, -.06, .12)):
        g.lathe([(.040, 0), (.044, .02), (.044, .15), (.024, .21), (.022, .265), (.030, .27), (.030, .285), (.022, .29), (0, .285)], x + a, y + q, z, milk, 14)
    for a, q in ((-.20, -.20), (.23, -.17)):
        g.ball(x + a, y + q, .042, .042, flat('#f4efe2', .6), 14)
        g.ring(x + a - .012, y + q, .042, .028, .033, y + q - .042, y + q - .036, flat('#c8342c'), 14)


def p_breaker_box(g, x, d, p):
    m, on = paint('#3f7a68', .4, .4, .5, under='#7a4a34'), bool(_mood())
    y = d + .10
    g.box(x - .10, x + .10, y - .07, y + .10, 0, .05, paint('#2c3438', .5))
    g.box(x - .035, x + .035, y - .01, y + .06, .04, .62, paint('#2c3438', .5, .4, .5))
    g.box(x - .20, x + .20, y - .08, y + .10, .60, 1.16, m)
    g.slab([(x - .23, 1.16), (x + .23, 1.16), (x + .19, 1.21), (x - .19, 1.21)], y - .11, y + .11, m)
    g.box(x - .165, x + .165, y - .092, y - .08, .64, 1.12, paint('#4c8c78', .4, .3, .4, under='#7a4a34'))
    for zz in (.72, 1.04):
        g.box(x - .185, x - .155, y - .10, y - .085, zz - .025, zz + .025, brass())
    _letters('LAMPS', x, 1.05, .075, CREAM_, y - .096, width=.24)
    g.lathe([(0, -.02), (.055, -.018), (.055, 0), (0, 0)], x, y - .092, .80, flat('#20242a', .4), 20, 'y')
    q = .55 if on else 2.35
    g.tube([(x, y - .112, .80), (x + .17 * math.sin(q), y - .13, .80 + .17 * math.cos(q))], .013, brass(), 8)
    g.ball(x + .17 * math.sin(q), y - .13, .80 + .17 * math.cos(q), .026, paint('#d8342c', .25, .1, .1), 12)
    c = '#7affa0' if on else '#ff5a40'
    g.lathe([(.034, 0), (.034, .02), (.028, .02), (.026, .055), (0, .068)], x, y, 1.21, emit(c, 6, 2.6), 14)
    geo.light('POINT', (x, y - .06, 1.32), 7 if on else 4, c, .03)
    g.tube([(x + .13, y + .02, .60), (x + .13, y + .02, .20), (x + .16, y + .02, .05), (x + .30, y + .03, .01)], .012, flat('#1c1a20'), 6)
    if not on:
        g.tube([(x - .13, y - .10, .74), (x - .02, y - .125, .66), (x + .09, y - .10, .74)], .003, flat('#d8c49a'), 4)
        g.box(x - .13, x + .09, y - .13, y - .124, .53, .66, flat('#f6eed8', .8))
        _letters('TOMORROW', x - .02, .595, .055, '#7a2a24', y - .134, width=.19)


def _walrus(g, x, y, z, s=1., tusks=(1., .45), monocle=True):
    """Harold and everybody who looks like him: blue-grey, a white cap with a navy band, a red neckerchief"""
    fur, pale, ink = paint('#98acd0', .7, 0., .1), paint('#c6d2e6', .7, 0., .05), flat('#1c1a26', .2)
    b = lambda a, q, h, r, m, **k: g.ball(x + a * s, y + q * s, z + h * s, r * s, m, 20, **{n: v * s for n, v in k.items()})
    b(0, .02, .30, .33, fur, rz=.34, ry=.26)
    b(0, -.04, .30, .23, pale, rz=.27, ry=.22)
    b(0, 0, .74, .225, fur, rz=.21, ry=.21)
    for sd in (-1, 1):
        b(sd * .088, -.175, .650, .118, pale, rz=.095, ry=.10)
        b(sd * .092, -.18, .80, .030, flat('#f8f4ec', .2), rz=.034, ry=.02)
        b(sd * .088, -.198, .797, .016, ink, rz=.019, ry=.01)
        for k in range(4):
            g.tube([(x + sd * (.09 + .02 * k) * s, y - .25 * s, z + (.68 - .02 * k) * s), (x + sd * (.20 + .015 * k) * s, y - .27 * s, z + (.655 - .035 * k) * s)], .0045 * s, flat('#4a4452'), 4)
        t = tusks[(sd + 1) // 2]
        if t:
            g.tube([(x + sd * .070 * s, y - .245 * s, z + .60 * s), (x + sd * .084 * s, y - .300 * s, z + (.60 - .13 * t) * s), (x + sd * .066 * s, y - .315 * s, z + (.60 - .27 * t) * s)], [.029 * s, .024 * s, .009 * s], flat('#fff3cf', .25), 10)
        b(sd * .33, -.06, .36, .085, fur, rz=.17, ry=.07)
        g.tube([(x + sd * .125 * s, y - .19 * s, z + .855 * s), (x + sd * .05 * s, y - .20 * s, z + .862 * s)], .010 * s, flat('#5a6484'), 5)
    b(0, -.275, .722, .044, ink, rz=.030, ry=.02)
    if monocle:
        g.ring(x + .092 * s, y - .205 * s, z + .80 * s, .046 * s, .062 * s, y - .235 * s, y - .220 * s, brass(), 26)
        g.wire((x + .135 * s, y - .21 * s, z + .78 * s), (x + .16 * s, y - .20 * s, z + .52 * s), .02 * s, .004 * s, brass())
    g.lathe([(.205 * s, 0), (.225 * s, .03 * s), (.20 * s, .075 * s)], x, y - .01 * s, z + .47 * s, cloth('#cc3430'), 22)
    b(0, -.23, .46, .045, cloth('#cc3430'), rz=.035, ry=.03)
    for sd in (-1, 1):
        g.poly([(x, y - .27 * s, z + .46 * s), (x + sd * .11 * s, y - .29 * s, z + .35 * s), (x + sd * .03 * s, y - .29 * s, z + .30 * s)], cloth('#cc3430'))
    g.lathe([(.17 * s, -.01 * s), (.182 * s, 0), (.178 * s, .062 * s)], x, y, z + .91 * s, flat(NAVY, .6), 26)
    g.lathe([(.165 * s, .055 * s), (.225 * s, .095 * s), (.22 * s, .13 * s), (.12 * s, .155 * s), (0, .16 * s)], x, y, z + .91 * s, flat('#e8e4da', .8), 26)
    g.poly([(x - .14 * s, y - .13 * s, z + .925 * s), (x - .10 * s, y - .235 * s, z + .905 * s), (x + .10 * s, y - .235 * s, z + .905 * s), (x + .14 * s, y - .13 * s, z + .925 * s)], lacquer())
    b(0, -.175, .945, .022, brass())


def p_harold(g, x, d, p):
    red, gold, w = paint('#b0282e', .3, .3, .3, under='#e8c070'), brass(), .56
    D0, D1 = d + .02, d + .62
    g.box(x - w - .03, x + w + .03, D0 - .02, D1 + .02, 0, .09, lacquer('#3a1420'))
    g.box(x - w, x + w, D0, D1, .09, .80, red)
    g.box(x - w + .07, x + w - .07, D0 - .012, D0, .17, .72, paint('#7e1c2a', .3, .2, .3, under='#e8c070'))
    for a in (-1, 1):
        g.ring(x + a * .33, D0, .45, .10, .115, D0 - .022, D0 - .010, gold, 24)
        g.ball(x + a * .33, D0 - .014, .45, .028, gold, 10)
    g.box(x - .13, x + .13, D0 - .035, D0 - .010, .30, .62, gold)
    _letters('ONE DIME', x, .565, .055, '#5a1c18', D0 - .038, width=.20)
    g.box(x - .008, x + .008, D0 - .040, D0 - .034, .46, .52, flat('#1c1012'))
    g.box(x - .085, x + .085, D0 - .060, D0 - .034, .335, .40, flat('#1c1012'))
    g.box(x - .055, x + .055, D0 - .072, D0 - .058, .350, .392, flat('#f8f0d8'))                 # a card waits in the slot
    g.box(x - w - .02, x + w + .02, D0 - .02, D1 + .02, .80, .86, gold)
    g.box(x - w + .03, x + w - .03, D1 - .03, D1, .86, 2.12, paint('#1e2a5a', .6, .1, .1))
    r = random.Random(5)
    for k in range(17):
        a, h = r.uniform(-w + .08, w - .08), r.uniform(1.0, 2.05)
        q = r.uniform(.010, .024)
        g.lathe([(0, -.004), (q, -.004), (q, 0), (0, 0)], x + a, D1 - .032, h, flat('#f6d890', .4), 5, 'y')
    g.box(x - w, x + w, D0 + .02, D1, .855, .875, cloth('#7a2446'))
    _walrus(g, x, d + .34, .87, 1.0)
    g.box(x + .20, x + .34, d + .10, d + .108, 1.10, 1.30, flat('#f8f0d8', .6))                   # the card he is thinking over
    _letters('?', x + .27, 1.20, .13, '#a02a2a', d + .098, HAND)
    for a in (-1, 1):
        g.box(x + a * w - .03, x + a * w + .03, D0 - .01, D0 + .05, .86, 2.12, gold)
        g.box(x + a * w - .02, x + a * w + .02, D1 - .04, D1, .86, 2.12, gold)
    g.quad(x - w + .03, x + w - .03, .88, 2.10, D0 + .005, glass('#e6f4f6', .14, .02, .05))
    g.box(x - w - .05, x + w + .05, D0 - .05, D1 + .04, 2.12, 2.20, red)
    g.box(x - w - .055, x + w + .055, D0 - .056, D0 - .05, 2.14, 2.165, gold)
    g.slab([(x - w - .02, 2.20), (x + w + .02, 2.20), (x + w - .02, 2.34), (x + .34, 2.50), (x, 2.56), (x - .34, 2.50), (x - w + .02, 2.34)], D0 + .02, D0 + .12, red)
    g.slab([(x - w + .05, 2.225), (x + w - .05, 2.225), (x + w - .07, 2.325), (x + .32, 2.465), (x, 2.52), (x - .32, 2.465), (x - w + .07, 2.325)], D0 + .008, D0 + .022, paint('#f6e2b0', .4, .2, .2))
    _letters('HAROLD', x, 2.395, .150, '#a02028', D0 + .002, 'Rye-Regular.ttf', .62, ext=.006)
    _letters('KNOWS', x, 2.270, .080, '#1e2a5a', D0 + .001, HAND, .36, ext=.006)
    for k in range(9):
        a = -.52 + k * .13
        g.ball(x + a, D0 - .062, 2.152, .017, emit('#ffd890', 7, 3.2), 8)
    geo.light('AREA', (x, d + .05, 2.06), 13, '#ffe4bc', .9, (math.radians(-28), 0, 0), size_y=.12)
    for a in (-1, 1):
        geo.light('POINT', (x + a * .42, d + .10, 1.15), 2.2, '#ffe8c8', .04)


def p_photo_booth(g, x, d, p):
    c, k_, trim, w = paint('#2f8a88', .35, .35, .35, under='#d8c8a0'), paint(CREAM_, .4, .3, .35), chrome(), .69
    D0, D1, H = d + .02, d + .74, 2.10
    g.box(x - w, x + w, D0, D1, 0, .10, lacquer('#20303a'))
    g.box(x - w, x - w + .06, D0, D1, .10, H - .16, c)
    g.box(x - .02, x + w, D0, D1, .10, H - .16, c)                                                    # the machine half
    g.box(x - w, x + w, D0 - .004, D1, H - .16, H - .001, c)
    g.box(x - w + .06, x - .02, D1 - .03, D1, .10, H - .16, paint('#e8d8b0', .7, .1, .4))
    cu = cloth('#c8422e', '#e07a3a', .07)
    n0, n1 = (0., .42) if _mood() == 'open' else (0., 1.)
    a0, a1 = x - w + .06, x - .02
    g.sheet(lambda u, v: (a0 + (a1 - a0) * (n0 + (n1 - n0) * u), D0 + .05 + .022 * math.sin(u * 34) * (.4 + .6 * v), H - .17 - (H - .58) * v), 60, 6, cu)
    g.tube([(a0, D0 + .05, H - .175), (a1, D0 + .05, H - .175)], .010, trim, 6)
    g.lathe([(.12, 0), (.12, .02), (.02, .05), (.02, .42), (.15, .45), (.15, .49), (0, .50)], x - .36, d + .40, .10, trim, 18)
    g.box(x + .06, x + w - .06, D0 - .010, D0, .30, 1.86, k_)
    s = flat('#f8f4ea', .4)
    r = random.Random(5)
    for i, q in enumerate((.17, .33, .49)):                                                     # three strips of samples: four strangers who fall in love downwards
        g.box(x + q - .055, x + q + .055, D0 - .018, D0 - .010, .98, 1.72, flat('#2a2226', .3))
        for j in range(4):
            z = 1.62 - j * .18
            g.box(x + q - .044, x + q + .044, D0 - .023, D0 - .018, z - .074, z + .074, flat(['#d8d0c0', '#c4ccd0', '#d8c8b8'][i], .4))
            gap = .030 - j * .008
            for sd in (-1, 1):
                g.ball(x + q + sd * gap, D0 - .025, z + .012, .018, flat(['#8a5a44', '#e0b48c', '#c08a64'][(i + (sd > 0)) % 3], .5), 8, ry=.004)
                g.ball(x + q + sd * gap, D0 - .024, z + .030, .019, flat(['#2a1c18', '#7a3a20', '#d8a850'][(i * 2 + (sd > 0)) % 3], .6), 8, rz=.012, ry=.004)
                g.ball(x + q + sd * gap, D0 - .023, z - .045, .026, flat(['#3a5a8a', '#b8403a', '#4a7a4a', '#c88a3a'][(i + 2 * (sd > 0)) % 4], .6), 8, rz=.026, ry=.004)
    g.box(x + .10, x + .26, D0 - .03, D0 - .010, .62, .86, trim)
    _letters('10c', x + .18, .79, .06, '#8a2a20', D0 - .034)
    g.box(x + .172, x + .188, D0 - .036, D0 - .03, .68, .73, flat('#1c1418'))
    g.box(x + .36, x + .54, D0 - .022, D0 - .010, .50, .88, flat('#20242c', .4))                 # where the strip falls out
    g.box(x + .40, x + .50, D0 - .026, D0 - .020, .54, .84, glass('#8ab0b8', .2, .02, .1))
    g.box(x + w - .03, x + w + .005, D0 - .02, D0 + .02, .10, H, trim)
    g.box(x - w - .005, x - w + .03, D0 - .02, D0 + .02, .10, H, trim)
    lit = _mood() is not None
    g.box(x - w - .03, x + w + .03, D0 - .06, D0 + .34, H + .002, H + .46, paint('#c8422e', .35, .3, .3, under='#e8d8b0'))
    g.box(x - w + .02, x + w - .02, D0 - .068, D0 - .06, H + .04, H + .42, emit('#ffe8b8', 2.4 if lit else 1.1, 1.5 if lit else .95))
    _letters('FOUR POSES', x, H + .305, .145, '#a82a22', D0 - .074, 'BowlbyOne-Regular.ttf', 1.12, ext=.004)
    _letters('ONE DIME', x, H + .125, .115, '#1f6a68', D0 - .074, 'BowlbyOne-Regular.ttf', .74, ext=.004)
    if lit:
        geo.light('AREA', (x, D0 - .30, H + .2), 30, '#ffdca0', 1.2, (math.radians(35), 0, 0), size_y=.3)


def p_striker_pad(g, x, d, p):
    y = d + .30
    g.box(x - .40, x + .40, d + .02, d + .62, 0, .07, paint('#b8322c', .45, .5, .5, under='#d8b888'))
    g.box(x - .40, x + .40, d + .012, d + .022, .015, .055, paint('#f0dcae', .5, .4, .4))
    g.lathe([(.20, 0), (.21, .03), (.21, .055), (.17, .07)], x, y, .07, brass(), 26)
    g.lathe([(.18, .05), (.175, .10), (.12, .125), (0, .13)], x, y, .07, paint('#7e2430', .5, .3, .3), 26)
    for k in range(10):
        a = k * .628
        g.ball(x + .19 * math.cos(a), y + .19 * math.sin(a), .135, .010, brass(), 6)


def p_coffee_urn(g, x, d, p):
    y = d + .26
    for a in (-.23, .23):
        for q in (d + .06, d + .46):
            g.tube([(x + a, q, 0), (x + a * .9, q, .58)], .016, steel(), 6)
    g.box(x - .30, x + .30, d + .02, d + .50, .58, .60, wood('#a87a4a'))
    g.sheet(lambda u, v: (x - .31 + .62 * u, d + .012 - .012 * math.sin(u * 22) * v, .605 - .24 * v), 40, 4, cloth('#c83a34', '#f6efe0', .05))
    g.quadz(x - .31, x + .31, d + .012, d + .51, .606, cloth('#c83a34', '#f6efe0', .05))
    c = chrome()
    g.lathe([(.10, 0), (.12, .02), (.06, .04), (.13, .08), (.155, .14), (.155, .36), (.135, .40), (.05, .43), (.02, .44), (.02, .47), (.03, .48), (0, .50)], x - .08, y, .61, c, 26)
    for sd in (-1, 1):
        g.ring(x - .08 + sd * .17, y, .85, .030, .042, y - .01, y + .01, flat('#1c1a20', .4), 12)
    g.tube([(x - .08, y - .15, .73), (x - .08, y - .20, .73), (x - .08, y - .20, .69)], .013, c, 7)
    g.box(x - .10, x - .06, y - .205, y - .195, .745, .775, flat('#1c1a20', .4))
    for k in range(5):
        g.lathe([(.030, 0), (.040, .055), (.036, .055), (0, .01)], x + .18, d + .32, .61 + k * .030, flat('#f6f2e6', .3), 13)
    for a, q in ((.10, .12), (.21, .15)):
        g.lathe([(.028, 0), (.038, .06), (.034, .06), (0, .05)], x + a, d + q, .61, flat('#f6f2e6', .3), 13)
        g.lathe([(0, .05), (.033, .052)], x + a, d + q, .61, flat('#4a2818', .2), 13)
    g.box(x - .26, x + .02, d - .004, d + .004, .40, .56, flat('#f6eed8', .8))
    _letters("DOT'S", x - .12, .505, .07, '#b02a28', d - .008, 'Shrikhand-Regular.ttf', .20)
    _letters('SIT DOWN.', x - .12, .43, .04, '#2a2420', d - .008, WIDE, .18)


def p_counter_taffy(g, x, d, p):
    w, z = 2.86, .93
    kp._counter(g, x, d, w, paint('#f4e2dc', .3, .15, .25, coat=.4), marble(), brass())
    n = 22
    for i in range(0, n, 2):
        a = x - w + .03 + i * (2 * w - .06) / n
        g.box(a, a + (2 * w - .06) / n, d + .012, d + .03, .12, .845, paint('#e0708c', .3, .15, .25, coat=.4))
    g.box(x - w, x + w, d + .004, d + .014, .10, .15, brass())
    g.lathe([(0, -.012), (.27, -.010), (.27, 0), (0, 0)], x, d + .008, .48, paint('#fbf2e2', .3, .1, .1), 30, 'y')
    g.ring(x, d, .48, .25, .27, d - .010, d - .003, brass(), 34)
    _letters("STRAND'S", x, .53, .11, '#a02a48', d - .008, 'Shrikhand-Regular.ttf', .42)
    _letters('SINCE EVER', x, .41, .055, '#2f6a68', d - .008, WIDE, .26)
    for k, c in enumerate(('#e86a8a', '#7ac8b0', '#f0c050', '#f4ecd8', '#9a78c8', '#e8843a')):
        kp._jar(g, x - 2.45 + k * .27, d + .40, z, c, .10, .27 + .03 * (k % 2))
    r = random.Random(5)
    g.box(x - .75, x - .12, d + .10, d + .52, z, z + .02, steel())
    for i in range(9):
        for j in range(3):
            q = ['#f090a8', '#f8f0e0', '#90d0c0', '#f4d070'][(i + j * 2) % 4]
            g.tube([(x - .70 + i * .065, d + .17 + j * .12, z + .035), (x - .655 + i * .065, d + .17 + j * .12, z + .035)], .018, flat(q, .3), 7)
    g.lathe([(.12, 0), (.13, .02), (.04, .04), (.03, .16), (.05, .18)], x + .35, d + .34, z, paint('#c8342c', .3, .2, .2), 18)     # the scale
    g.lathe([(0, -.05), (.15, -.045), (.15, .03), (0, .03)], x + .35, d + .34, z + .30, paint('#c8342c', .3, .2, .2), 26, 'y')
    g.lathe([(0, -.056), (.12, -.056), (.12, -.045)], x + .35, d + .34, z + .30, flat('#f8f4e8', .3), 26, 'y')
    g.tube([(x + .35, d + .28, z + .30), (x + .41, d + .28, z + .38)], .006, flat('#a02a28'), 4)
    g.lathe([(.02, .44), (.02, .46), (.17, .49), (.18, .50), (0, .485)], x + .35, d + .34, z, brass(), 24)
    kp._register(g, x + 1.35, d + .2, z, '#b8884a')
    g.box(x + 1.80, x + 2.42, d + .10, d + .115, z, z + .24, flat('#f8f0dc', .8))
    _letters('NO CREDIT.', x + 2.11, z + .185, .07, '#a02a28', d + .096, HAND, .50)
    _letters('ESPECIALLY FAMILY.', x + 2.11, z + .09, .05, '#2a2420', d + .096, HAND, .54)
    pottery(g, x + 2.60, d + .4, z, .09, "flowers")


# ================================================================================================= uptown
def p_brass_line(g, x, d, p):
    b = brass()
    g.tube([(x, d + .06, 0), (x, d + .06, .14)], .012, b, 7)
    g.prism([(d + .02, .12), (d + .045, .12), (d + .13, .27), (d + .105, .27)], x - .15, x + .15, b)
    text('PROPERTY', x, .222, .062, flat('#3a2414', .5), WIDE, y=d + .066, ext=.003, bev=0, name='t sharp', width=.24)
    text('LINE', x, .158, .062, flat('#3a2414', .5), WIDE, y=d + .032, ext=.003, bev=0, name='t sharp', width=.12)


def p_column(g, x, d, p):
    y, m, b = d + .42, granite('#34343e'), brass()
    g.box(x - .42, x + .42, d, d + .84, 0, .16, granite('#24242c'))
    g.lathe([(.40, 0), (.41, .04), (.40, .10), (.35, .14), (.335, .20)], x, y, .16, b, 36)
    g.lathe([(.33, 0), (.33, 3.30)], x, y, .36, m, 40)
    g.lathe([(.335, 0), (.36, .04), (.36, .10), (.335, .14)], x, y, 3.62, b, 36)
    g.lathe([(.33, 0), (.40, .12), (.41, .22), (0, .22)], x, y, 3.76, granite('#24242c'), 36)
    g.lathe([(.338, 0), (.338, .012)], x, y, 1.25, b, 36)


def p_planter_tall(g, x, d, p):
    y, w = d + .36, .34
    g.box(x - w, x + w, d + .02, d + .70, 0, .05, granite())
    g.box(x - w, x + w, d + .02, d + .70, .05, .52, marble('#f0eeea'))
    g.box(x - w - .02, x + w + .02, d, d + .72, .50, .56, marble('#f6f4f0'))
    _letters('greyline', x, .30, .095, '#7a828e', d + .012, FIRM, .40)
    g.lathe([(0, 0), (.30, .0)], x, y, .565, flat('#2a2420'), 20)
    g.tube([(x, y, .55), (x + .01, y, .80), (x, y, 1.0)], .022, wood('#6a4a34'), 8)
    lf = leaf('#2f6a48', '#4a8a58')
    g.ball(x, y, 1.16, .30, lf, 26)
    g.leaves(x, y, .90, .31, .52, lf, 240, .055)


def p_velvet_bench(g, x, d, p):
    v, b, w = cloth(VELVET), brass(), .72
    for a in (-1, 1):
        for q in (d + .06, d + .42):
            g.lathe([(.035, 0), (.035, .02), (.016, .05), (.022, .16), (.016, .27)], x + a * (w - .08), q, 0, b, 12)
    g.box(x - w, x + w, d + .01, d + .47, .26, .31, b)
    g.slab([(x - w, .31), (x + w, .31), (x + w + .01, .38), (x + w - .04, .44), (x + w - .12, .46), (x - w + .12, .46), (x - w + .04, .44), (x - w - .01, .38)], d, d + .48, v)
    for k in range(7):
        g.ball(x - .57 + k * .19, d - .002, .385, .014, b, 8)
    if p.get('talk') == 'display':
        g.prism([(d + .15, .46), (d + .17, .46), (d + .22, .62), (d + .20, .62)], x - .17, x + .17, marble('#f8f6f2'))
        _letters('FOR DISPLAY', x, .55, .06, '#4a4450', d + .165, WIDE, .27)
    elif p.get('talk'):
        g.box(x - .13, x + .13, d - .006, d + .004, .20, .27, b)


def p_velvet_rope(g, x, d, p):
    b, y = brass(), d + .13
    for a in (-.42, .42):
        g.lathe([(.125, 0), (.13, .015), (.12, .03), (.03, .06), (.018, .09), (.018, .78), (.032, .80), (.032, .86), (.015, .88), (.038, .92), (.030, .955), (0, .965)], x + a, y, 0, b, 20)
    pts = [(x - .39 + .78 * i / 16, y - .02, .83 - .26 * (1 - (2 * i / 16 - 1) ** 2)) for i in range(17)]
    g.tube(pts, .026, cloth(VELVET), 10)
    for sd in (-1, 1):
        g.ball(x + sd * .39, y - .02, .83, .030, b, 10)


SIGNS = {'pond': ('WATER BY', 'APPOINTMENT'), 'founders': ('THE', 'FOUNDERS'), 'display': ('FOR', 'DISPLAY')}


def p_sign_stand(g, x, d, p):
    s, y = chrome(), d + .13
    g.lathe([(.15, 0), (.155, .012), (.14, .03), (.02, .045), (.016, .06), (.016, .86)], x, y, 0, s, 24)
    g.prism([(d + .02, .86), (d + .045, .85), (d + .20, 1.20), (d + .175, 1.21)], x - .27, x + .27, granite('#1c1c24'))
    g.prism([(d + .010, .85), (d + .03, .84), (d + .05, .875), (d + .03, .885)], x - .285, x + .285, brass())
    a, b = SIGNS.get(p.get('talk') or p.get('id'), ('PLEASE', 'DO. NOT.'))
    for t, z, q in ((a, 1.115, .115), (b, .98, .055)):
        text(t, x, z, .095, flat('#f2ead8', .4), WIDE, y=d + q, ext=.003, bev=0, name='t sharp', width=min(.44, .058 * len(t)))


def p_counter_desk(g, x, d, p):
    w, z = 2.86, 1.00
    m, b = marble(), brass()
    g.box(x - w + .05, x + w - .05, d + .06, d + .66, 0, .10, granite())
    g.box(x - w + .02, x + w - .02, d + .03, d + .68, .10, z - .07, m)
    g.box(x - w, x + w, d - .01, d + .70, z - .07, z, granite('#1e1e26'))
    g.box(x - w, x + w, d - .016, d - .004, z - .085, z - .062, b)
    for i in range(39):
        a = x - w + .10 + i * (2 * w - .2) / 38
        if abs(a - x) > .66:
            g.box(a - .012, a + .012, d + .012, d + .032, .14, z - .12, b)
    g.box(x - .60, x + .60, d + .014, d + .032, .20, z - .16, granite('#24242c'))
    _letters('greyline', x, .55, .24, '#dfe6f2', d + .008, FIRM, .92, ext=.008)
    _bell(g, x, d + .20, z, 1.25)
    g.prism([(d + .10, z), (d + .115, z), (d + .16, z + .13), (d + .145, z + .13)], x + .22, x + .66, flat('#f8f4ea', .5))
    _letters('PLEASE RING', x + .44, z + .092, .045, '#2a2430', d + .125, WIDE, .30)
    _letters('FOR ANYTHING', x + .44, z + .040, .045, '#2a2430', d + .105, WIDE, .32)
    g.box(x - 1.30, x - .72, d + .14, d + .52, z, z + .035, paint('#5a2030', .4, .1, .1))           # the book of guests
    g.box(x - 1.27, x - .75, d + .16, d + .50, z + .035, z + .05, flat('#f6f0de', .7))
    g.tube([(x - .92, d + .24, z + .06), (x - .80, d + .40, z + .10)], .008, b, 6)
    g.lathe([(.05, 0), (.07, .10), (.05, .22), (.055, .24)], x - 2.15, d + .36, z, paint('#f4f2ee', .12, 0., 0., coat=.8), 20)     # an orchid like all the others
    for q, h in ((-.12, .52), (.10, .60)):
        g.tube([(x - 2.15, d + .36, z + .22), (x - 2.15 + q * .4, d + .36, z + h * .8), (x - 2.15 + q * 1.6, d + .34, z + h)], .006, flat('#4a8a4a'), 5)
        for k in range(4):
            g.ball(x - 2.15 + q * (.7 + k * .32), d + .335, z + h * (.84 + .05 * k), .038, flat('#fbf6fa', .4), 9, rz=.03, ry=.015)
            g.ball(x - 2.15 + q * (.7 + k * .32), d + .320, z + h * (.84 + .05 * k), .012, flat('#c84a8a', .4), 7)
    g.lathe([(.09, 0), (.09, .015), (.012, .03), (.012, .30)], x + 1.35, d + .38, z, b, 18)               # a lamp nobody sits under
    g.lathe([(.15, .0), (.10, .13), (.03, .15)], x + 1.35, d + .38, z + .27, paint('#1f5a44', .15, 0., 0., coat=.8), 24)
    g.lathe([(0, 0), (.14, 0)], x + 1.35, d + .38, z + .275, emit('#ffe2a8', 5, 2.4), 24)
    geo.light('POINT', (x + 1.35, d + .30, z + .20), 14, '#ffd9a0', .05)
    kp_x = x + 2.2
    g.box(kp_x - .16, kp_x + .16, d + .22, d + .46, z, z + .06, lacquer())
    g.prism([(d + .24, z + .06), (d + .44, z + .06), (d + .44, z + .13), (d + .34, z + .13)], kp_x - .13, kp_x + .13, lacquer())
    _receiver(g, kp_x, d + .36, z + .16, 0., 1.25)


def p_champagne_cart(g, x, d, p):
    b, gl = brass(), glass('#dff0f4', .25, .02, .03)
    w, y0, y1 = .46, d + .06, d + .52
    for a in (-1, 1):
        for q in (y0, y1):
            g.tube([(x + a * w, q, .16), (x + a * w, q, .92)], .013, b, 8)
        _wheel(g, x + a * (w - .06), y0 - .02, .15, .15, b, 8, .022, .03)
        g.tube([(x + a * w, y0, .92), (x + a * w, (y0 + y1) / 2, .97), (x + a * w, y1, .92)], .013, b, 8)
    for z in (.30, .78):
        g.box(x - w, x + w, y0, y1, z, z + .015, gl)
        g.box(x - w, x + w, y0 - .006, y0 + .010, z - .012, z + .022, b)
    g.lathe([(.10, 0), (.115, .02), (.15, .22), (.158, .225), (.145, .22), (.09, .04)], x - .17, d + .30, .80, chrome(), 26)
    for a, t, c in ((-.23, -.10, '#234a34'), (-.13, .12, '#1f3f30')):
        g.tube([(x + a, d + .30, .86), (x + a + t * .5, d + .30, 1.06), (x + a + t * .8, d + .29, 1.16), (x + a + t, d + .29, 1.26)], [.045, .045, .018, .017], paint(c, .08, 0., 0., coat=1.), 14)
        g.tube([(x + a + t * .80, d + .29, 1.165), (x + a + t * 1.02, d + .29, 1.27)], [.020, .024], paint('#d8b04a', .3, .1, 0., metal=.8), 12)
    for i in range(4):
        q = x + .08 + i * .105
        g.lathe([(.034, 0), (.032, .006), (.006, .012), (.006, .09), (.045, .135), (.050, .15), (.046, .15), (.004, .10)], q, d + .24 + .06 * (i % 2), .795, gl, 16)
        g.lathe([(0, .128), (.040, .132)], q, d + .24 + .06 * (i % 2), .795, flat('#f0c860', .1), 14)
    for i in range(3):
        g.tube([(x - .32 + i * .11, d + .16, .345), (x - .32 + i * .11, d + .46, .345)], .040, paint('#234a34', .1, 0., 0., coat=1.), 12)
    g.box(x + .10, x + .38, d + .14, d + .40, .315, .37, flat('#f8f6f0', .8))


def p_desk_bell(g, x, d, p):
    y = d + .16
    for a in (-1, 1):
        g.tube([(x + a * .20, y - .10, 0), (x - a * .17, y + .10, .54)], .014, wood('#5a3424', rough=.35), 6)
        g.tube([(x + a * .20, y + .12, 0), (x - a * .17, y - .12, .54)], .014, wood('#5a3424', rough=.35), 6)
    g.lathe([(.24, 0), (.25, .015), (.23, .02), (0, .012)], x, y, .54, chrome(), 28)
    g.sheet(lambda u, v: (x - .13 + .26 * u, y - .232 - .006 * math.sin(u * 20), .555 - .17 * v), 20, 3, flat('#f8f6f0', .85))
    _bell(g, x, y - .02, .557, 1.15)


def p_desk_phone(g, x, d, p):
    m, w = paint('#35584a', .4, .35, .4, under='#8a9088'), .62
    g.box(x - w, x + w, d + .02, d + .60, .70, .745, m)
    g.box(x - w, x + w, d + .012, d + .022, .715, .735, chrome())
    g.box(x + .14, x + w - .02, d + .04, d + .58, .04, .70, m)
    for k in range(3):
        g.box(x + .17, x + w - .05, d + .028, d + .04, .08 + k * .205, .265 + k * .205, paint('#41695a', .4, .3, .3, under='#8a9088'))
        g.box(x + .31, x + .43, d + .015, d + .028, .17 + k * .205, .185 + k * .205, chrome())
    for q in (d + .06, d + .56):
        g.box(x - w + .02, x - w + .06, q - .02, q + .02, 0, .70, m)
    z, a, y = .745, x + .05, d + .30
    g.box(a - .12, a + .12, y - .10, y + .12, z, z + .035, lacquer())
    g.prism([(y - .09, z + .035), (y + .11, z + .035), (y + .10, z + .13), (y + .02, z + .13)], a - .10, a + .10, lacquer())
    g.lathe([(0, -.012), (.055, -.012), (.055, 0)], a, y - .055, z + .082, chrome(), 22, 'y')
    g.lathe([(0, -.016), (.022, -.016), (.022, 0)], a, y - .055, z + .082, flat('#f4ead0', .4), 14, 'y')
    _receiver(g, a, y + .05, z + .165, 0., 1.15)
    _curl(g, (a + .12, y, z + .03), (x + w + .02, d + .06, .62), .012, 9, .02)
    _curl(g, (x + w + .02, d + .06, .62), (x + 1.05, d + .04, .03), .014, 14, .10)
    g.box(x - .54, x - .26, d + .12, d + .46, z, z + .012, wood('#8a5a34'))
    for k in range(5):
        g.box(x - .52 + .008 * (k % 3), x - .28 + .008 * (k % 2), d + .14, d + .44, z + .014 + k * .012, z + .022 + k * .012, flat(['#f4ecd8', '#f0e4b8', '#e8ece8'][k % 3], .8))
    g.lathe([(.028, 0), (.028, .02), (.012, .03), (.012, .055), (.024, .06), (.020, .085), (0, .09)], x + .40, d + .22, z, wood('#6a3424', rough=.3), 14)
    g.box(x + .36, x + .52, d + .34, d + .46, z, z + .02, flat('#7a2430', .6))


def p_phone_receiver(g, x, d, p):
    """what is left of the clerk's telephone: it hangs out of the shredder's mouth (which stands 30 units to the right)"""
    y = d + .02
    _curl(g, (x + .52, y + .04, 1.02), (x + .10, y, .58), .016, 12, -.10)
    _receiver(g, x + .09, y, .46, 1.35, 1.5)


def p_shredder(g, x, d, p):
    m, b, k = paint('#1f4a40', .25, .25, .3, under='#6a5a4a', coat=.4), brass(), paint('#17302a', .3, .2, .3, under='#6a5a4a')
    D0, D1 = d + .04, d + .66
    for a in (-1, 1):
        g.slab([(x + a * .42 - .07, 0), (x + a * .42 + .07, 0), (x + a * .42 + .045, .16), (x + a * .42 - .045, .16)], D0, D1, k)
    g.box(x - .52, x + .44, D0, D1, .16, .92, m)
    g.slab([(x - .52, .92), (x + .44, .92), (x + .36, 1.10), (x - .44, 1.10)], D0 + .02, D1 - .02, m)
    for a, c in ((-.49, -.47), (.39, .41)):
        g.box(x + a, x + c, D0 - .006, D0, .20, .88, b)
    for z in (.20, .87):
        g.box(x - .49, x + .41, D0 - .006, D0, z, z + .015, b)
    g.slab([(x - .60, .98), (x - .50, .90), (x - .02, .98), (x - .02, 1.02), (x - .50, 1.0), (x - .62, 1.04)], D0 - .06, D1 - .10, b)          # the brass mouth
    g.box(x - .50, x - .06, D0 - .02, D0 + .02, 1.02, 1.22, b)
    g.box(x - .46, x - .10, D0 - .030, D0 - .02, 1.06, 1.15, flat('#120e10', .9))
    for i in range(9):
        g.lathe([(0, -.008), (.022, -.008), (.022, .004)], x - .44 + i * .040, D0 - .026, 1.07, steel(), 10, 'y')
    g.box(x - .36, x - .20, D0 - .05, D0 - .035, 1.06, 1.30, flat('#f6eed8', .8))                                                             # a sheet on its way in
    g.box(x - .40, x + .02, D0 - .014, D0 - .004, .70, .82, b)
    _letters('PLEASE FEED', x - .19, .76, .068, '#3a2414', D0 - .018, HAND, .37)
    g.box(x - .40, x + .08, D0 - .012, D0 - .002, .26, .62, b)
    g.box(x - .37, x + .05, D0 - .016, D0 - .010, .29, .59, flat('#1a1418', .5))
    r = random.Random(5)
    snow = [flat(c, .85) for c in ('#f8f2e2', '#f0e6c8', '#e6ecec', '#f4d8d0')]
    for i in range(46):                                                                                                                         # paper snow behind the little window
        a, h = x - .35 + r.random() * .38, .30 + r.random() ** 1.6 * .26
        g.tube([(a, D0 - .02, h), (a + r.uniform(-.04, .04), D0 - .022, h + r.uniform(.01, .05))], .006, snow[i % 4], 4)
    _wheel(g, x + .44, D0 - .04, .62, .30, k, 6, .045, .06)
    g.tube([(x + .44, D0 - .07, .62), (x + .44 + .20, D0 - .10, .72)], .010, b, 6)
    g.tube([(x + .64, D0 - .16, .72), (x + .64, D0 - .06, .72)], .020, wood('#7a4a2c', rough=.3), 8)
    g.lathe([(.030, 0), (.030, .015), (.024, .06), (0, .07)], x + .22, D0 + .16, 1.10, emit('#ff5040', 7, 2.8), 14)
    for i in range(120):                                                                                                                        # and in a drift in front of it
        a, q = r.gauss(-.05, .34), r.random()
        h = max(0., .16 * math.exp(-(a / .36) ** 2) * (1 - q)) * r.random()
        g.tube([(x + a, D0 - .06 - q * .22, .008 + h), (x + a + r.uniform(-.06, .06), D0 - .06 - q * .22 + r.uniform(-.03, .03), .012 + h + r.uniform(0, .03))], .0065, snow[i % 4], 4)


def p_shelf_crank(g, x, d, p):
    m, b = paint('#28483c', .35, .35, .4, under='#8a9088'), brass()
    y = d + .12
    g.box(x - .17, x + .17, d + .02, d + .26, 0, .05, steel())
    g.slab([(x - .12, .05), (x + .12, .05), (x + .075, .30), (x + .075, 1.02), (x - .075, 1.02), (x - .075, .30)], y - .06, y + .10, m)
    g.box(x - .10, x + .10, y - .08, y + .12, .74, .98, m)
    _wheel(g, x, y - .12, .86, .205, b, 5, .032, .035)
    g.tube([(x + .13, y - .12, .99), (x + .13, y - .24, .99)], .020, wood('#6a3424', rough=.3), 9)
    px = p.get('x', 300)
    t = 'A - G' if px < 430 else 'H - P' if px < 700 else 'Q - Z'
    g.box(x - .13, x + .13, y - .075, y - .062, .40, .56, flat('#f4ecd8', .7))
    g.box(x - .14, x + .14, y - .070, y - .060, .39, .57, b)
    _letters(t, x, .48, .095, '#7a2430', y - .080, HAND, .20)


def p_lift_button(g, x, d, p):
    b, y = brass(), d + .13
    g.lathe([(.15, 0), (.155, .02), (.13, .045), (.04, .07), (.035, .10), (.035, .80)], x, y, 0, granite(), 26)
    g.lathe([(.05, 0), (.052, .02)], x, y, .78, b, 20)
    g.prism([(y - .08, .80), (y + .08, .80), (y + .08, 1.20), (y - .02, 1.20)], x - .125, x + .125, granite('#1c1c24'))
    q = y - .045
    g.lathe([(.098, 0), (.098, -.020), (.088, -.030)], x, q, 1.045, b, 30, 'y')
    g.lathe([(0, -.050), (.060, -.047), (.078, -.034), (.080, 0)], x, q, 1.045, emit('#ffe6a0', 1.4, 1.35), 30, 'y')
    _letters('CLOSE', x, .875, .075, '#f4e2b0', y - .078, WIDE, .18)
    geo.light('POINT', (x, y - .22, 1.05), 5, '#ffe0a0', .04)


def p_lift_piano(g, x, d, p):
    """a small grand piano, keys to the RIGHT (the player's stool stands at x + 50 units), lid open"""
    k, gold = lacquer(), paint('#d8a848', .25, .1, .1, metal=.7)
    y0, y1, z0, z1 = d + .10, d + 1.34, .66, .95
    out = [(x + .78, y0), (x + .78, y1), (x - .95, y1), (x - 1.08, y1 - .16), (x - 1.10, y1 - .44), (x - .98, y1 - .74), (x - .66, y0 + .26), (x - .30, y0 + .08), (x + .10, y0)]
    _plate(g, out, z0, z1, k, gold)
    inner = [(x + .60, y0 + .10), (x + .60, y1 - .04), (x - .90, y1 - .04), (x - 1.0, y1 - .20), (x - 1.0, y1 - .42), (x - .90, y1 - .66), (x - .62, y0 + .34), (x - .28, y0 + .17), (x + .08, y0 + .10)]
    g.poly([(a, b, z1 + .004) for a, b in inner], gold)
    for i in range(17):
        a = i / 16
        g.tube([(x + .55, y0 + .14 + a * .98, z1 + .016), (x - .20 - .72 * a, y0 + .22 + a * .94, z1 + .016)], .0035, flat('#f4e2b0', .2), 3)
    lid = [(x + .60, y1, z1 + .02), (x - .95, y1, z1 + .02), (x - 1.08, y1 - .10, z1 + .15), (x - 1.0, y1 - .52, z1 + .68), (x - .55, y1 - .66, z1 + .86), (x + .60, y1 - .68, z1 + .88)]
    g.poly(lid[::-1], k)
    g.poly([(a, b + .02, c + .02) for a, b, c in lid], k)
    g.tube([(x + .42, y0 + .20, z1), (x + .42, y1 - .62, z1 + .80)], .012, k, 6)
    g.box(x + .78, x + 1.08, y0 + .02, y1 - .02, z0, z0 + .06, k)
    g.box(x + .80, x + 1.04, y0 + .06, y1 - .06, z0 + .06, z0 + .085, flat('#f8f2e4', .2))
    for i in range(14):
        if i % 7 not in (2, 6):
            g.box(x + .80, x + .95, y0 + .10 + i * .078, y0 + .135 + i * .078, z0 + .085, z0 + .105, flat('#15131a', .2))
    g.box(x + .78, x + 1.08, y0, y0 + .05, z0, z0 + .15, k)
    g.box(x + .50, x + .54, y0 + .22, y1 - .22, z1, z1 + .26, k)
    g.box(x + .545, x + .555, y0 + .42, y0 + .74, z1 + .03, z1 + .25, flat('#f8f4e6', .8))
    for a, b in ((.62, y0 + .16), (.62, y1 - .16), (-.86, y1 - .30)):
        g.lathe([(.030, 0), (.034, .035), (.020, .05), (.040, .10), (.055, .30), (.070, .58), (.085, .62), (.085, .66)], x + a, b, 0, k, 16)
        g.lathe([(.034, 0), (.034, .035), (.020, .045)], x + a, b, .001, brass(), 14)
    for q in (-.06, .06):
        g.tube([(x + .40, (y0 + y1) / 2 + q, .08), (x + .40, (y0 + y1) / 2 + q * .7, z0)], .012, brass(), 6)
    g.box(x + .33, x + .50, (y0 + y1) / 2 - .10, (y0 + y1) / 2 + .10, .04, .09, k)
    g.lathe([(.035, 0), (.032, .006), (.007, .015), (.007, .05), (.055, .10), (.058, .14), (.038, .20), (.034, .20), (.052, .13), (0, .07)], x + .24, y0 + .16, z1, glass('#dff0f4', .25, .02, 0.), 18)     # tips
    g.box(x + .205, x + .275, y0 + .155, y0 + .160, z1 + .07, z1 + .22, flat('#8ab07a', .8))
    for i, h in enumerate((.20, .28, .20)):                                                                                                                                                             # three candles
        a = x - .05 - i * .09
        g.tube([(a, y0 + .14, z1 + h - .10), (a, y0 + .14, z1 + h)], .014, flat('#f8f0dc', .4), 8)
        g.ball(a, y0 + .14, z1 + h + .025, .012, emit('#ffd070', 12, 4.), 8, rz=.026)
        g.tube([(x - .14, y0 + .14, z1 + .06), (a, y0 + .14, z1 + h - .10)], .009, brass(), 6)
    g.lathe([(.06, 0), (.065, .01), (.012, .03), (.012, .08)], x - .14, y0 + .14, z1, brass(), 16)
    geo.light('POINT', (x - .14, y0 + .02, z1 + .36), 9, '#ffc880', .04)


def horse(g, x, y, z, s=1., coat='#e8b84a', mane='#b87a28', saddle='#a8283a', trim='#2f7a88', gold=True, flip=False, pole=True, gallop=0):
    """a carousel horse in full gallop, head to the right; its belly hangs at height z; coat, mane, saddle, trim are colours. Two poses (gallop 0, 1)"""
    F = -1 if flip else 1
    c = paint(coat, .16, .12, .12, under='#f0e2c0', metal=.55 if gold else 0., coat=.8)
    m = paint(mane, .22, .12, .15, metal=.45 if gold else 0., coat=.6)
    sd, tr, ink, b = paint(saddle, .3, .15, .15, under='#e8c070', coat=.5), paint(trim, .3, .15, .15, under='#e8c070', coat=.5), flat('#1c1418', .2), brass()
    P = lambda a, h, q=0.: (x + F * a * s, y + q * s, z + h * s)
    ball = lambda a, h, r, mat, rz=None, ry=None, q=0.: g.ball(x + F * a * s, y + q * s, z + h * s, r * s, mat, 20, rz=(rz or r) * s, ry=(ry or r) * s)
    tube = lambda pts, r, mat, n=10: g.tube([P(*t) for t in pts], [q * s for q in r] if isinstance(r, (list, tuple)) else r * s, mat, n)
    ball(-.02, .20, .40, c, .185, .17)
    ball(.26, .24, .20, c, .20, .165)
    ball(-.27, .22, .21, c, .205, .175)
    tube([(.28, .30), (.40, .46), (.47, .62), (.50, .72)], [.165, .125, .095, .080], c, 14)
    tube([(.47, .73), (.56, .70), (.68, .60), (.75, .545)], [.088, .092, .060, .050], c, 14)
    ball(.755, .54, .052, c, .046, .045)
    for q in (-.045, .045):
        tube([(.47, .78, q), (.475, .87, q * 1.1)], [.026, .006], c, 7)
    ball(.575, .725, .018, ink, .02, .012, -.082)
    ball(.579, .730, .006, flat('#ffffff', .2), None, None, -.094)
    ball(.765, .555, .009, ink, None, .008, -.040)
    tube([(.70, .525, -.035), (.75, .505, -.030)], .008, ink, 5)
    for i in range(9):                                                                          # the mane streams back
        t = i / 8
        a, h = .45 - .24 * t, .82 - .42 * t
        tube([(a, h, -.02), (a - .10, h + .03 - .05 * (i % 2), -.06), (a - .19, h - .05, -.085)], [.040, .036, .008], m, 7)
    tube([(.50, .82, -.02), (.58, .80, -.06), (.62, .75, -.08)], [.03, .026, .006], m, 7)
    for i in range(4):
        tube([(-.44, .30), (-.56, .36 - .03 * i), (-.68, .26 - .06 * i), (-.76 + .02 * i, .10 - .06 * i)], [.035, .045, .036, .006], m, 7)
    legs = [[(.32, .12), (.50, .10), (.52, -.10), (.44, -.17)], [(.24, .10), (.40, -.02), (.36, -.22), (.27, -.24)], [(-.32, .12), (-.44, -.04), (-.56, -.12), (-.64, -.24)], [(-.24, .10), (-.32, -.10), (-.45, -.20), (-.50, -.33)]]
    if gallop:
        legs = [[(.32, .12), (.46, .02), (.62, .00), (.72, -.08)], [(.26, .10), (.36, -.06), (.50, -.12), (.58, -.20)], [(-.30, .10), (-.24, -.10), (-.36, -.22), (-.30, -.32)], [(-.24, .10), (-.12, -.08), (-.24, -.20), (-.18, -.30)]]
    for i, L in enumerate(legs):
        q = (-.09, .09)[i % 2]
        tube([(a, h, q) for a, h in L], [.085, .046, .034, .030], c, 11)
        a, h = L[-1]
        pa, ph = L[-2]
        n = math.hypot(a - pa, h - ph)
        ux, uz = (a - pa) / n, (h - ph) / n
        tube([(a, h, q), (a + ux * .055, h + uz * .055, q)], [.032, .042], ink, 11)
        tube([(a - ux * .03, h - uz * .03, q), (a + ux * .004, h + uz * .004, q)], .037, b, 11)
    ball(-.03, .325, .20, sd, .085, .165)
    ball(-.17, .375, .060, sd, .075, .13)
    for i in range(9):
        a = -.19 + i * .04
        ball(a, .235 + .02 * abs(i - 4) / 4, .018, b if i % 2 else tr, None, .010, -.172)
    ball(-.02, .30, .125, tr, .085, .02, -.158)
    ball(-.02, .30, .045, b, None, .016, -.176)
    tube([(.20, .40, -.10), (.245, .28, -.165), (.235, .12, -.150)], .013, tr, 6)
    tube([(.56, .79, -.045), (.60, .66, -.090), (.62, .59, -.070)], .009, sd, 6)
    tube([(.66, .60, -.062), (.52, .56, -.10), (.36, .44, -.14), (.10, .37, -.15)], .009, sd, 6)
    ball(.605, .665, .017, b, None, .01, -.092)
    for i in range(5):
        ball(.31 + i * .028, .44 - .055 * i, .020, [flat('#f4f0e4', .4), sd][i % 2], None, .012, -.150 - .003 * i)
    if pole:
        r = pole if isinstance(pole, tuple) else (-.6, 1.05)
        n = 26
        g.tube([P(.02, r[0] + (r[1] - r[0]) * i / n) for i in range(n + 1)], [(.017 + .004 * (i % 2)) * s for i in range(n + 1)], b, 10)


def p_horse_12(g, x, d, p):
    y = d + .34
    g.lathe([(.44, 0), (.46, .03), (.44, .07), (.38, .085), (0, .09)], x, y, 0, wood('#4a2a24', rough=.25), 40)
    g.lathe([(.445, .030), (.465, .036), (.445, .045)], x, y, 0, brass(), 40)
    horse(g, x - .02, y, .74, 1.0, pole=(-.66, 1.0))
    g.ball(x, y, 1.76, .034, brass(), 14)
    g.box(x - .11, x + .11, d - .125, d - .110, .008, .078, brass())
    _letters('No. 12', x, .042, .050, '#3a2414', d - .129, 'Rye-Regular.ttf', .16)
