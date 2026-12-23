"""Number 9, the old car of the Underline: seen from inside for the moving train (ul_train), from outside on its siding (ul_station, ul_tunnel).

    from kit import subway as sb, under as ul                     # light = lambda K: sb.light(K), LOOK = ul.LOOK, META = ul.META
    sb.carfloor(K, plates=(480, 960))
    sb.car(K, 'one', 0, left='end'); sb.car(K, 'two', 480); sb.car(K, 'three', 960, right='cab')      # 480 units each, side by side

The car is cut open towards the viewer. Its windows (y 150 to 181), the panes of its doors and everything above the roof edge (y 107, ventilators y 99) are HOLES in the picture:
never put anything behind them, the engine moves the tunnel there. So the tunnel strip of the room must reach from y -28 to 190. No ul.dark(K) in the train!
Places inside a car, counted from its left end: doors 66 and 414, windows 126, 183, 240, 297, 354 (WIN), bench 100 to 380, gangway or cab 440 to 480.
x and y are screen units, sizes named in metres say so; d = metres behind the wall line, negative = towards the viewer. Nothing stands in front of y 219.
"""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from scn import core, geo
from scn.all import *
from scn.shade import Sh, cached
from . import art2d, street as st, under as ul
from .arch import R
from .works import _bar, _bend, _note, _riv, _roll, _t, wheelset

MAROON, CREAM = '#7a2630', '#e2d3ac'
WIN, DOOR = (126.4, 183.2, 240., 296.8, 353.6), (66., 414.)
SILL, HEAD = 1.22, 2.42                                                     # window sill and head, metres above the floor
COVE = ((0., 2.62), (-.36, 3.26), (-.55, 3.50), (-.79, 3.70), (-1.05, 3.86))  # (depth, height): the ceiling comes towards the viewer


# ================================================================================================= materials
@cached
def rattan(c='#d09c4e', cell=.085, wear=.4):
    """woven cane of the seats: a soft basket pattern, greasy where people have leaned for forty years"""
    s = Sh('rattan')
    a = s.xyz(s.uv())
    u, v = s.ma('DIVIDE', a[0], cell), s.ma('DIVIDE', a[1], cell)
    chk = s.gt(s.fract(s.mul(s.add(s.floor(u), s.floor(v)), .5)), .25)
    e = s.mx(s.absv(s.sub(s.fract(u), .5)), s.absv(s.sub(s.fract(v), .5)))
    col = s.mix(chk, lin(core.shade(c, -.16)), lin(core.shade(c, .10)))
    col = s.mix(s.mul(s.smooth(e, .36, .5), .55), col, lin(core.shade(c, -.55)))
    col = s.mix(s.mul(s.smooth(s.noise(s.pos(), 1.7, 4), .45, .7), wear), col, lin(core.shade(c, -.42)))
    return s.pbr(s.grime(col, .35, streak=0., ground=.2), .55, normal=s.bump(s.smooth(e, .5, .3), .4, .006))


@cached
def lino(c='#665650', wear=.5):
    """floor of the car: dark linoleum, worn pale along the middle where everybody walks, a seam now and then"""
    s = Sh('lino')
    p = s.xyz(s.pos())
    n, f = s.noise(s.vec(s.mul(p[0], .5), s.mul(p[1], 1.3)), 1.1, 5), s.noise(s.pos(), 16., 3)
    col = s.mix(n, lin(core.shade(c, -.16)), lin(core.shade(c, .12)))
    path = s.mul(s.smooth(s.absv(s.add(p[1], 6.6)), 5.2, 1.4), s.smooth(n, .30, .62))
    col = s.mix(s.mul(path, wear), col, lin(core.hexmix(c, '#b8a68e', .55)))
    col = s.mix(s.mul(s.smooth(f, .62, .74), .16), col, lin(core.shade(c, -.4)))
    seam = s.smooth(s.absv(s.sub(s.fract(s.ma('DIVIDE', s.add(p[1], 40.), 3.7)), .5)), .497, .4995)
    col = s.mix(s.mul(seam, .5), col, lin(core.shade(c, -.5)))
    return s.pbr(col, s.mixf(path, .42, .28), spec=.45)


def enamel_():
    """white enamel of poles, straps and lamp sockets"""
    return paint('#f0ebdc', .18, .16, .3, under='#5a4a44')


def light(K, k=.8, key=.75):
    """light rig of the train: the soft front light of the Underline, warmer; the bulbs of each car come on top (car(power=..))"""
    ul.light(K, k, front='#f0dfc4', air='#7a7a80', low='#54484a', key=key)


# ================================================================================================= pictures
@art2d.cached
def _dirt(seed=0, crack=False, w=260, h=200, v=2):
    """dirt of a window: corners and edges only, the middle is empty (alpha 0)"""
    r, im = random.Random(seed), Image.new('L', (w, h), 120)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((9, 9, w - 10, h - 14), 46, fill=0)
    for _ in range(3):
        a = r.choice((0, w)), r.choice((0, h))
        d.ellipse((a[0] - 60, a[1] - 40, a[0] + 60, a[1] + 40), fill=90)
    im = im.filter(ImageFilter.GaussianBlur(9)).point(lambda t: max(0, t - 9))
    o = Image.new('RGBA', (w, h), '#b8a88c')
    o.putalpha(im)
    if crack:
        d, c = ImageDraw.Draw(o), (w * .66, h * .42)
        for k in range(8):
            a, q, p = k * .8 + r.uniform(-.2, .2), 0, c
            while q < 80 * r.uniform(.5, 1.1):
                q += 16
                n = c[0] + q * math.cos(a) + r.uniform(-5, 5), c[1] + q * math.sin(a) + r.uniform(-5, 5)
                d.line((*p, *n), fill=(236, 244, 240, 200), width=2)
                p = n
        for a in (-.5, .62):                                                # tape
            q = 74
            b = (math.cos(a), math.sin(a))
            d.line((c[0] - b[0] * q, c[1] - b[1] * q, c[0] + b[0] * q, c[1] + b[1] * q), fill=(214, 184, 128, 255), width=17)
    return o


@art2d.cached
def sb_paper(head='LAST TRAIN TONIGHT', name='THE BELLWETHER BEACON', w=300, h=210):
    """folded newspaper with its headline"""
    im = Image.new('RGBA', (w, h), '#d8cba4')
    d = ImageDraw.Draw(im)
    d.text((w / 2, 20), name, font=art2d.fit(d, name, 'AbrilFatface-Regular.ttf', 260, 26), fill='#2a2430', anchor='mm')
    d.line((14, 38, w - 14, 38), fill='#2a2430', width=2)
    d.text((w / 2, 66), head, font=art2d.fit(d, head, 'BebasNeue-Regular.ttf', 270, 52), fill='#1c1a22', anchor='mm')
    d.rectangle((16, 96, 136, 190), fill='#8a7e6c')
    d.rectangle((26, 130, 126, 172), fill='#4a3c3c')
    for k in range(4):
        d.rectangle((34 + k * 24, 138, 50 + k * 24, 152), fill='#e8d8a0')
    for k in range(10):
        d.line((150, 102 + k * 9, w - 18 - (k * 37) % 40, 102 + k * 9), fill='#6a6058', width=3)
    return im


# ================================================================================================= parts of the car, inside
def _line(z):
    """depth of the ceiling at height z"""
    for (a, b), (c, e) in zip(COVE, COVE[1:]):
        if z <= e:
            return a + (c - a) * max(0., (z - b) / (e - b))
    return COVE[-1][0]


def bench(g, u0, u1, marks=(), arms=True, heat=True):
    """long seat of woven cane along the wall, cushion by cushion, with a brass rail on its back, heater grilles below. marks = {number of the cushion: 'patch' or 'torn'}"""
    x0, x1, wd, br = X(u0), X(u1), wood('#6a3a28', .35, .6, .5), brass()
    cane, mr, marks = rattan(), paint(core.shade(MAROON, -.12), .4, .35, .6), dict(marks)
    n = max(1, round((x1 - x0) / 1.02))
    g.box(x0, x1, -.47, -.05, .10, .40, mr)
    g.box(x0, x1, -.50, -.47, .0, .10, iron())
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n + .010, x0 + (x1 - x0) * (i + 1) / n - .010
        g.prism([(-.10, .40), (-.555, .40), (-.575, .435), (-.575, .475), (-.545, .505), (-.12, .485)][::-1], a, b, cane, True)
        g.prism([(-.125, .485), (-.030, 1.10), (-.004, 1.10), (-.004, .485)][::-1], a, b, cane)
        for q in (a, b - .022):
            g.prism([(-.137, .486), (-.040, 1.10), (-.030, 1.10), (-.120, .486)][::-1], q, q + .022, wd)
        if marks.get(i) == 'patch':
            for k in (0, 1):
                c, s_ = a + (b - a) * (.34 + .1 * k), .13
                g.box(c - s_, c + s_, -.578 + .002 * k, -.30, .5065 + .001 * k, .5085 + .001 * k, flat('#8a8e8c' if k else '#7e8280', .5))
        elif marks.get(i) == 'torn':
            c = a + (b - a) * .62
            g.poly([(c - .20, -.55, .5075), (c + .05, -.56, .5075), (c + .20, -.36, .5045), (c - .04, -.40, .5045)], flat('#3a2418', .95))
            for k in range(7):
                g.ball(c + R().uniform(-.13, .13), -.46 + R().uniform(-.07, .06), .522, R().uniform(.035, .06), flat('#e8dcb8', 1.), 7, .035)
    g.tube([(x0, -.035, 1.125), (x1, -.035, 1.125)], .020, br, 8)
    if heat:
        for i in range(n):
            if i % 2 == 0:
                c = x0 + (x1 - x0) * (i + .5) / n
                g.box(c - .34, c + .34, -.476, -.470, .15, .35, flat('#1c1418', .8))
                g.box(c - .32, c + .32, -.4775, -.476, .22, .26, emit('#ff6a30', 1.2, 1.1))
                for k in range(11):
                    q = c - .32 + k * .064
                    g.box(q - .009, q + .009, -.488, -.4775, .15, .35, iron())
    if arms:
        for q in (x0, x1 - .045):
            g.box(q, q + .045, -.57, -.02, .10, .74, wd)
            g.tube([(q + .022, -.58, .77), (q + .022, -.02, .80)], .030, wd, 8)


def pole(g, u, d=-.50, top=None, wear_=True):
    """enamel pole from floor to ceiling with brass collars; where the hands are the enamel has gone and the brass shows"""
    x, br, en = X(u), brass(), enamel_()
    z1 = top or 3.26 + (-.36 - d) / .19 * .24 if d < -.36 else 3.2
    g.tube([(x, d, 0), (x, d, z1)], .026, en, 10)
    g.lathe([(.075, 0), (.07, .02), (.035, .05), (.030, .07)], x, d, 0, br, 14)
    g.lathe([(.030, -.07), (.035, -.05), (.07, -.02), (.075, 0)], x, d, z1, br, 14)
    if wear_:
        g.tube([(x, d, 1.02), (x, d, 1.40)], .0268, metal('#b88c3c', .3, .25, .5), 10)
        for q in (1.02, 1.40):
            for k in range(6):
                a = math.pi * (1 + k / 5)
                g.box(x + .026 * math.cos(a) - .006, x + .026 * math.cos(a) + .006, d + .026 * math.sin(a) - .002, d + .026 * math.sin(a) + .002, q - R().uniform(.01, .06), q + R().uniform(.01, .06), metal('#b88c3c', .3, .25, .5))


def strap(K, name, u, z=2.80, d=-.66, lean=0., ring='#f0ebdc'):
    """hanging strap: leather band with an enamel ring, on the rail at height z. With K and a name it sways in the game, name None = it hangs still, lean = its angle in degrees"""
    x = X(u)
    with grab() as o:
        g, lt = G(f'strap {name or ""}'), flat('#5a3422', .7)
        g.box(x - .045, x + .045, d - .035, d + .035, z - .045, z + .045, brass())
        g.box(x - .026, x + .026, d - .010, d + .010, z - .31, z - .04, lt)
        g.box(x - .036, x + .036, d - .018, d + .018, z - .335, z - .30, brass())
        g.tube([(x + .088 * math.sin(a), d, z - .425 + .100 * math.cos(a)) for a in (2 * math.pi * k / 18 for k in range(19))], .0165, paint(ring, .2, .1, .2), 7, False)
        if lean:
            _roll(g, math.radians(lean), x, z, 0)
        g.build()
    if name:
        K.sprite(name, 'sway', u, SY(z, d), o, amp=round(R().uniform(4., 5.5), 1), speed=1.25)
    return o


def straprail(K, g, u0, u1, name='strap', n=8, live=(1, 4, 6), z=2.80, d=-.66):
    """brass rail with n straps; those whose number is in live sway in the game (each is one sprite of the 40 a room may have)"""
    x0, x1, br = X(u0), X(u1), brass()
    g.tube([(x0, d, z), (x1, d, z)], .019, br, 8)
    k = max(2, round((x1 - x0) / 2.2))
    for i in range(k + 1):
        q = x0 + .05 + (x1 - x0 - .1) * i / k
        g.tube([(q, d, z), (q, d - .02, 3.58)], .015, br, 6)
        g.ball(q, d, z, .032, br, 8)
    for i in range(n):
        strap(K, f'{name}{i}' if i in live else None, u0 + (u1 - u0) * (i + .5) / n, z, d, lean=0 if i in live else R().uniform(-5, 5))


def adcard(u, name='fizz', w=42., torn=0):
    """advertising card in the rails above the windows (y 131 to 143). name = one of kit.under's CARDS (fizz, hold, spit, sleep, type, luma, rent, bread, ride, sea) or the path of a picture 300 x 120"""
    (d0, z0), (d1, z1), h = COVE[0], COVE[1], w / S / 2
    a, b = .06, .94
    p = lambda t, k=.012: (d0 + (d1 - d0) * t - k, z0 + (z1 - z0) * t + k * .5)
    (ya, za), (yb, zb) = p(a), p(b)
    path = ul.ul_card(name, torn) if name in ul.CARDS else name
    return ul.panel(path, [(X(u) - h, ya, za), (X(u) + h, ya, za), (X(u) + h, yb, zb), (X(u) - h, yb, zb)], .5, .12, 'ad card sharp flat')


def bulbrow(K, name, u0, u1, step=28., dead=.1, power=70, color='#ffdca4', buzz=True):
    """row of bare bulbs in brass sockets along the ceiling (y 124); every ten one is dead, one (name) cannot decide. power = watts of the soft lamps, one for about 215 units of car, 0 = none"""
    d, z, r = -.70, 3.60, random.Random(name)
    n = max(1, int((u1 - u0) / step))
    g, bad = G('bulbs ' + name), r.randrange(1, max(2, n - 1)) if buzz else -1
    for i in range(n):
        u = u0 + (u1 - u0) * (i + .5) / n
        x, off = X(u), r.random() < dead and i != bad
        g.lathe([(.085, .06), (.10, .03), (.05, .0), (.035, -.015)], x, d, z + .02, enamel_(), 14)
        g.lathe([(.036, .02), (.036, -.04)], x, d, z, brass(), 10)
        if i == bad:
            with grab() as o:
                q = G('bulb ' + name)
                q.ball(x, d, z - .085, .056, emit(color, 14, 3.6), 12)
                q.build()
                geo.light('POINT', (x, d - .30, z - .35), 16, color, .10).visible_glossy = False
            yy = SY(z - .085, d)
            K.flicker(name + '_bulb', (u - 26, u + 26, yy - 14, yy + 30), o, 'buzz', every=[4, 11])
        else:
            g.ball(x, d, z - .085, .056, glass('#c8c4b8', .2, .1, .5) if off else emit(color, 14, 3.6), 12)
    g.build()
    if power:
        m = max(1, round((u1 - u0) / 215))
        for i in range(m):
            u = u0 + (u1 - u0) * (i + .5) / m
            o = geo.light('AREA', (X(u), -1.5, 3.30), power * 3.2, color, (u1 - u0) / m / S * .9, None, .4)
            geo.aim(o, (X(u), -.45, 0))
            o.visible_glossy = False
            K.glow(u, 124, 46, color, .16)


def ventfan(K, name, u, z=3.10, d=-.60, r=.25, speed=330, still=False):
    """little fan in its wire cage on a brass arm, between two cards; it turns, or (still) it has given up and holds somebody's glove"""
    x, br, zc = X(u), brass(), z
    g = G('fan ' + name)
    g.tube([(x, _line(z + .42), z + .42), (x, d + .16, z + .30), (x, d + .12, z)], .020, br, 7)
    g.lathe([(.0, .15), (.07, .14), (.085, .08), (.07, .02), (0, .01)], x, d, zc, paint('#3a4a44', .35, .4, .5), 14, 'y')
    for q, y in ((1., -.0), (.92, -.055), (.60, -.075), (.28, -.08)):
        g.tube([(x + r * q * math.cos(a), d + y, zc + r * q * math.sin(a)) for a in (2 * math.pi * k / 22 for k in range(23))], .007, br, 4, False)
    for k in range(10):
        a = 2 * math.pi * k / 10
        g.tube([(x + r * q * math.cos(a), d + y, zc + r * q * math.sin(a)) for q, y in ((.2, -.082), (.6, -.076), (.92, -.055), (1., 0), (.9, .05))], .0045, br, 4)
    g.build()
    with grab() as o:
        q, m = G('blades ' + name), brass() if not still else metal('#8a7a50', .5, .5, .8)
        for i in range(4):
            a0 = 2 * math.pi * i / 4 + .4
            q.poly([(x + r * rr * math.cos(a0 + a), d - .02 + y, zc + r * rr * math.sin(a0 + a)) for rr, a, y in ((.14, -.5, .01), (.6, -.46, .02), (.84, -.3, .02), (.86, .3, -.02), (.6, .42, -.02), (.14, .5, -.01))], m)
        q.lathe([(.045, .02), (.045, -.03), (0, -.045)], x, d - .02, zc, m, 12, 'y')
        q.build()
    if not still:
        K.sprite(name, 'spin', u, SY(zc, d - .02), o, speed=speed, squash=.951)


def roll(g, u, words='RIVERSIDE', w=1.35, z=2.93, d=-.27, lit=True):
    """destination blind in its oak box, with the crank that turns it: y 131 to 143 over a door"""
    x, h, wd = X(u), .34, wood('#6a3a28', .35, .6, .5)
    g.box(x - w / 2, x + w / 2, d, _line(z) + .10, z - h / 2, z + h / 2, wd)
    g.box(x - w / 2 - .03, x + w / 2 + .03, d - .02, d + .10, z + h / 2, z + h / 2 + .035, wd)
    geo.card(ul.ul_roll(words), x, z, w - .12, h - .10, y=d - .006, glow=.55 if lit else 0, name='roll sharp')
    for q in (-1, 1):
        g.box(x + q * (w / 2 - .035) - .035, x + q * (w / 2 - .035) + .035, d - .012, d, z - h / 2, z + h / 2, wd)
    for q in (-h / 2 + .022, h / 2 - .022):
        g.box(x - w / 2, x + w / 2, d - .012, d, z + q - .022, z + q + .022, wd)
    g.tube([(x + w / 2, d + .06, z), (x + w / 2 + .07, d + .06, z), (x + w / 2 + .07, d + .06, z - .10), (x + w / 2 + .11, d + .06, z - .10)], .010, brass(), 6)


def _pane(g, x0, x1, z0, z1, y, seed, crack=False):
    geo.card(_dirt(seed % 7, crack), (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0, y=y, rough=.6, name='dirt noink flat')


def window(g, u, w=44., crack=False, dust=None, open_=0., dirt=True):
    """drop window of the car in its mahogany frame: three small panes above, one large below with its brass catches. All panes are holes with a little dirt in the corners.
    crack = broken and taped; dust = lines somebody has written in the dust with a finger; open_ = metres the pane is let down"""
    x, h, wd, br, seed = X(u), w / S / 2, wood('#7a4630', .3, .6, .4), brass(), int(u * 7) % 97
    zt = SILL + (HEAD - SILL) * .74
    for a, b, c, e in ((x - h - .055, x - h, SILL, HEAD + .055), (x + h, x + h + .055, SILL, HEAD + .055), (x - h, x + h, HEAD, HEAD + .055), (x - h, x + h, zt - .024, zt + .024)):
        g.box(a, b, -.045, .06, c, e, wd)
    for k in (-1, 1):
        g.box(x + k * h / 3 - .014, x + k * h / 3 + .014, -.02, .03, zt, HEAD, wd)
    top = zt - .024 - open_
    for a, b, c, e in ((x - h, x - h + .038, SILL, top), (x + h - .038, x + h, SILL, top), (x - h, x + h, top - .038, top), (x - h, x + h, SILL, SILL + .05)):
        g.box(a, b, -.012, .035, c, e, wd)
    for k in (-1, 1):
        g.box(x + k * h * .55 - .045, x + k * h * .55 + .045, -.034, -.010, top - .036, top - .006, br)
    g.box(x - h - .09, x + h + .09, -.085, .0, SILL - .035, SILL, wd)
    if dirt:
        _pane(g, x - h + .038, x + h - .038, SILL + .05, top - .038, .012, seed, crack)
        _pane(g, x - h, x + h, zt + .024, HEAD, .010, seed + 3)
    if dust:
        geo.card(ul.ul_dust(dust, 300, 170, amount=.34), x, (SILL + top) / 2, w / S * .92, (top - SILL) * .92, y=.004, rough=.9, name='dust noink flat')


def doorset(g, u, open_=0., lamp=True, strip=True, words=('STAND', 'CLEAR')):
    """double sliding doors (44 units wide, sill y 214, head y 152): maroon leaves with see-through panes, rubber edges, brass kick plates, the red lamp and the list of stops above. open_ 0..1"""
    x, h, m, br, dk = X(u), 22. / S, paint(MAROON, .3, .35, .55, under='#a08a70'), brass(), paint(core.shade(MAROON, -.3), .4, .4, .7)
    z1 = 2.36
    for q in (-1, 1):
        sh = q * open_ * (h - .10)
        a, b = sorted((x + q * .012 + sh, x + q * h + sh))
        g.holes(a, b, .035, z1, [(a + .11, b - .11, SILL, 2.18)], .012, .055, m)
        g.box(a + .11, b - .11, .004, .012, .42, 1.02, dk)
        g.box(a + .13, b - .13, .002, .006, .44, 1.00, m)
        g.box(a + .05, b - .05, .004, .012, .05, .30, metal('#b89650', .35, .35, .7))
        for c, e, i, j in ((a + .11, a + .135, SILL, 2.18), (b - .135, b - .11, SILL, 2.18), (a + .11, b - .11, SILL, SILL + .025), (a + .11, b - .11, 2.155, 2.18)):
            g.box(c, e, -.004, .012, i, j, br)
        g.box(x + q * .002 + sh, x + q * .030 + sh, .0, .06, .035, z1, flat('#1c181c', .8)) if q > 0 else g.box(x - .030 + sh, x - .002 + sh, .0, .06, .035, z1, flat('#1c181c', .8))
        g.box(x + q * .075 - .012 + sh, x + q * .075 + .012 + sh, -.030, .012, 1.02, 1.17, br)
        _pane(g, a + .135, b - .135, SILL + .025, 2.155, .03, int(u) + q)
        _t(words[(q + 1) // 2], (a + b) / 2, 1.115, .105, '#f0c868', 'BebasNeue-Regular.ttf', y=.006, wear=.2)
    if open_ < .02:                                                         # no slit between the rubber edges
        g.box(x - .012, x + .012, .02, .05, .035, z1, flat('#120e12', .9))
    for a, b in ((x - h - .07, x - h), (x + h, x + h + .07)):
        g.box(a, b, -.05, .05, 0, z1 + .07, m)
    g.box(x - h, x + h, -.05, .05, z1, z1 + .07, m)
    g.box(x - h, x + h, -.25, .06, 0, .035, metal('#c8a050', .3, .4, .6))
    if lamp:
        g.lathe([(.050, 0), (.050, -.02)], x, -.05, z1 + .15, br, 12, 'y')
        g.lathe([(.040, -.018), (.036, -.05), (0, -.065)], x, -.05, z1 + .15, emit('#ff4a34', 5, 2.8), 12, 'y')
        _t('DOORS', x - .25, z1 + .15, .075, '#7a2630', y=-.004)
    if strip:
        geo.card(ul.ul_strip(), x + .33, z1 + .15, .80, .10, y=-.012, name='card sharp')


def endwall(g, u, side=1, no='9', kind='gang', w=16., d=-.55):
    """end wall of a car, turned a little towards the viewer so that one sees it: from the side wall at x u to its post w units further out (side 1 = right end). A pane one looks through, the
    number, the edge of the sliding door; kind 'end' = closed for good, with a chain and a red lamp"""
    xa, xb, m, cr = X(u), X(u + side * w), paint(MAROON, .35, .35, .6), paint(CREAM, .35, .3, .55)
    P = lambda t, z, k=0.: (xa + (xb - xa) * t, d * t - k, z)
    def q(t0, t1, z0, z1, mat, k=0.):
        p = [P(t0, z0, k), P(t1, z0, k), P(t1, z1, k), P(t0, z1, k)]
        g.poly(p if side > 0 else p[::-1], mat)
    q(0, 1, 0, SILL - .03, m)
    q(0, 1, SILL - .03, SILL + .01, ul.gold())
    q(0, .24, SILL + .01, 2.24, cr), q(.78, 1, SILL + .01, 2.24, cr), q(.24, .78, SILL + .01, SILL + .10, cr), q(.24, .78, 2.14, 2.24, cr)
    q(0, 1, 2.24, 2.62, cr)
    g.poly([P(0, 2.62), P(1, 2.62), P(1, 3.44), P(.655, 3.26)] if side > 0 else [P(0, 2.62), P(1, 2.62), P(1, 3.44), P(.655, 3.26)][::-1], cr)
    for a, b, c, e in ((.24, .24, SILL + .10, 2.14), (.78, .78, SILL + .10, 2.14), (.24, .78, SILL + .10, SILL + .10), (.24, .78, 2.14, 2.14)):
        g.tube([P(a, c, .006), P(b, e, .006)], .016, brass(), 6)
    g.box(xb - .035, xb + .035, d - .04, d + .035, 0, 3.46, m)
    g.box(xb - side * .03 - .012, xb - side * .03 + .012, d - .050, d - .04, 1.0, 1.24, brass())
    pts = [P(.18, 2.32, .012), P(.82, 2.32, .012), P(.82, 2.72, .012), P(.18, 2.72, .012)]
    ul.panel(ul.ul_plate(no, bg=MAROON, fg='#e8c060', w=150, h=150, round_=True, chips=.2), pts if side > 0 else [pts[1], pts[0], pts[3], pts[2]], .4, .1)
    if kind == 'end':
        for z in (.72, 1.0):
            g.tube([P(1, z, .05), (xb + side * .20, d - .02, z - .05), (xb + side * .43, d + .1, z)], .011, brass(), 6)
        g.lathe([(.055, 0), (.05, -.03), (0, -.05)], xb, d - .045, 2.62, emit('#ff4030', 6, 3.), 14, 'y')


def gangway(g, u, tear=True):
    """passage between two cars, 24 units wide around x u: canvas bellows in their frames, chains on hooks, light through a tear"""
    x, h, a, b, fr = X(u), 12. / S, '#54444a', '#6a575a', iron()
    n, z1 = 8, 3.05
    g.box(x - h, x + h, -.03, .22, -.03, .05, fr)
    for k in range(n):
        p, q = x - h + 2 * h * k / n, x - h + 2 * h * (k + 1) / n
        ya, yb = (.02, .17) if k % 2 == 0 else (.17, .02)
        g.poly([(p, ya, .02), (q, yb, .02), (q, yb, z1), (p, ya, z1)], cloth(a if k % 2 else b, None, .12, .9))
        g.poly([(p, ya, z1), (q, yb, z1), (q, yb - .16, z1 + .16), (p, ya - .16, z1 + .16)], cloth(b if k % 2 else a, None, .12, .9))
    for q in (-1, 1):
        g.box(x + q * h - .03, x + q * h + .03, -.03, .20, 0, z1 + .12, fr)
        g.tube([(x + q * h, -.05, 1.02), (x + q * h * .4, -.06, .84), (x - q * h * .2, -.06, .80)], .012, brass(), 6)
    if tear:
        g.poly([(x + .10, .03, 1.70), (x + .17, .03, 1.95), (x + .13, .03, 2.22), (x + .09, .03, 1.98)], emit('#ffd9a0', 1.4, 1.4))
        g.box(x - .28, x - .02, .0, .012, 1.32, 1.52, cloth('#8a9a8a', None, .12, .9))


def cab(K, name, u, w=42., words=('NO TALKING TO', 'THE MOTORMAN.', 'SINGING ALLOWED.'), power=26):
    """the motorman's corner at the right end of a car, from its post at x u to u + w: controller with its brass handle, brake valve, lit gauges, breakers, a front window one looks through,
    a cap on its hook, a photograph and a small plant"""
    x0, x1, m, cr, br, bk = X(u), X(u + w), paint(MAROON, .35, .35, .6), paint(CREAM, .35, .3, .55), brass(), paint('#2c3236', .35, .4, .6)
    g = G('cab ' + name)
    xs = x1 - .50                                                           # from here the front wall comes forward
    g.box(x0, xs, 0, .07, 0, SILL - .02, m)
    g.holes(x0, xs, SILL - .02, 2.62, [(x0 + .16, xs - .10, SILL + .34, 2.24)], 0, .07, cr)
    for a, b, c, e in ((x0 + .12, x0 + .16, SILL + .30, 2.28), (xs - .10, xs - .06, SILL + .30, 2.28), (x0 + .12, xs - .06, SILL + .30, SILL + .34), (x0 + .12, xs - .06, 2.24, 2.28)):
        g.box(a, b, -.03, .05, c, e, wood('#7a4630', .3, .6, .4))
    P = lambda t, z, k=0.: (xs + .50 * t, -.55 * t - k, z)
    q = lambda t0, t1, z0, z1, mat, k=0.: g.poly([P(t0, z0, k), P(t1, z0, k), P(t1, z1, k), P(t0, z1, k)], mat)
    q(0, 1, 0, SILL - .03, m), q(0, 1, SILL - .03, SILL + .01, ul.gold()), q(0, .14, SILL + .01, 2.36, cr), q(.88, 1, SILL + .01, 2.36, cr), q(.14, .88, SILL + .01, SILL + .12, cr), q(0, 1, 2.36, 2.62, cr)
    g.poly([P(0, 2.62), P(1, 2.62), P(1, 3.44), P(.655, 3.26)], cr)
    for a, b, c, e in ((.14, .14, SILL + .12, 2.36), (.88, .88, SILL + .12, 2.36), (.14, .88, SILL + .12, SILL + .12), (.14, .88, 2.36, 2.36)):
        g.tube([P(a, c, .006), P(b, e, .006)], .018, br, 6)
    g.tube([P(.5, 2.34, .02), P(.40, 1.75, .02)], .008, bk, 5)               # wiper
    g.box(x0 - .045, x0 + .045, -.58, .04, 0, 3.46, m)                       # post of the cab with the open half door folded behind it
    g.box(x0 - .050, x0 + .050, -.585, -.575, SILL - .03, SILL + .01, ul.gold())
    g.box(x0 + .05, x1, -.30, -.02, 2.66, 2.92, m)
    _t('MOTORMAN', x0 + .66, 2.785, .17, '#e8c060', 'BebasNeue-Regular.ttf', -.305, width=.92)
    c = x0 + .55                                                            # controller
    g.lathe([(.20, 0), (.20, .05), (.14, .10), (.13, .80), (.21, .88), (.23, .92), (.23, .99), (.20, 1.01), (0, 1.01)], c, -.32, 0, bk, 24)
    g.lathe([(.232, .935), (.232, .965)], c, -.32, 0, br, 24)
    _t('UNDERLINE', c, .62, .055, '#e8c060', y=-.462)
    g.lathe([(.05, 1.01), (.045, 1.07), (0, 1.08)], c, -.32, 0, br, 14)
    g.tube([(c - .02, -.32, 1.075), (c - .12, -.40, 1.10), (c - .26, -.46, 1.10)], [.040, .034, .032], ul.gold(.6, '#f0c860'), 10)
    g.tube([(c - .26, -.46, 1.08), (c - .26, -.46, 1.25)], [.034, .050], ul.gold(.6, '#f0c860'), 10)
    g.ball(c - .26, -.46, 1.30, .062, ul.gold(.8, '#f0c860'), 12)
    b = x0 + 1.02                                                           # brake valve on its pipes
    g.tube([(b, -.30, 0), (b, -.30, .92)], .036, br, 9)
    g.lathe([(.08, .88), (.09, .92), (.08, .99), (.03, 1.02), (0, 1.02)], b, -.30, 0, br, 16)
    g.tube([(b, -.30, 1.03), (b - .17, -.40, 1.07)], [.016, .022], br, 8)
    for i, (gx, t, v) in enumerate(((x0 + .30, 'AIR', .7), (x0 + .60, 'MPH', .35))):
        g.lathe([(.125, .0), (.125, -.06), (.105, -.07)], gx, -.0, 1.39, br, 20, 'y')
        from .works import _gauge
        geo.card(_gauge(t, v, .82, None, '#f0e6c0', True), gx, 1.39, .215, .215, y=-.066, rough=.3, glow=.75, name='gauge sharp')
    for k in range(4):
        g.box(x0 + .86 + k * .065, x0 + .90 + k * .065, -.05, 0, 1.33, 1.46, bk)
        g.box(x0 + .872 + k * .065, x0 + .888 + k * .065, -.09, -.05, 1.38 + .05 * (k % 2), 1.42 + .05 * (k % 2), br)
    _note(words, x0 + .40, .74, .56, .27, -.012, 0, bg='#28406a', color='#f0e8d0', size=62, font='BebasNeue-Regular.ttf')
    geo.card(ul.ul_drawing(3), x0 + .30, 2.45, .22, .17, y=-.012, rot=.05, name='card sharp')
    leftbehind(g, u + 24, 'cap', -.06, 2.33, hook=True)
    pt = x0 + .24
    g.lathe([(.045, 0), (.06, .10), (.055, .10), (0, .09)], pt, -.04, SILL + .345, flat('#b0563a', .9), 12)
    g.leaves(pt, -.04, SILL + .43, .07, .20, leaf('#4e8a42', '#7ab050'), 16, .05)
    g.build()
    if power:
        geo.light('POINT', (x0 + .55, -.60, 1.75), power, '#ffd08a', .12).visible_glossy = False
        K.glow(u + 14, SY(1.39, -.06), 24, '#ffd08a', .18)


def leftbehind(g, u, kind='cap', d=-.34, z=.506, hook=False, words='LAST TRAIN TONIGHT'):
    """what somebody has left on a seat: cap (the conductor's), paper (folded newspaper with its headline words), bear, flowers, lunch (tin box and flask), umbrella. hook = the cap hangs on the wall"""
    x = X(u)
    if kind == 'cap':
        nv, blue = '#28344e', paint('#28344e', .8, .1, .3)
        n0 = len(g.v)
        g.lathe([(.120, 0), (.118, .05), (.150, .085), (.145, .105), (.09, .125), (0, .13)], x, d, z, blue, 20)
        g.lathe([(.122, .008), (.122, .035)], x, d, z, flat('#c8a040', .4), 20)
        g.sheet(lambda a, v: (x + (.115 + .075 * v) * math.cos(math.pi * (1.12 + .76 * a)), d + (.115 + .075 * v) * math.sin(math.pi * (1.12 + .76 * a)), z + .012 - .028 * v), 12, 3, flat('#16161c', .15))
        g.lathe([(.028, 0), (.020, -.012), (0, -.014)], x, d - .128, z + .062, flat('#e8c050', .3), 10, 'y')
        if hook:
            g.v[n0:] = [(a, d + (b - d) * .55, c) for a, b, c in g.v[n0:]]
    elif kind == 'paper':
        geo.card(sb_paper(words), x, z + .15, .44, .31, y=d + .16, rot=.10, name='card sharp')
    elif kind == 'bear':
        m = flat('#a8703c', 1.)
        for a, b, c, r in ((0, .0, .10, .095), (0, -.01, .235, .072), (-.055, -.0, .295, .028), (.055, .0, .295, .028), (-.075, -.07, .035, .042), (.075, -.07, .035, .042), (-.095, -.03, .13, .034), (.095, -.03, .13, .034)):
            g.ball(x + a, d + b, z + c, r, m, 12)
        g.ball(x, d - .070, z + .220, .032, flat('#dcb888', 1.), 10)
        for a in (-.026, .026):
            g.ball(x + a, d - .070, z + .258, .010, flat('#16141a', .2), 6)
        g.box(x - .06, x + .06, d - .068, d - .045, z + .160, z + .182, cloth('#c83a34'))
    elif kind == 'flowers':
        g.tube([(x - .20, d + .02, z + .03), (x + .05, d - .02, z + .05)], [.025, .075], flat('#ece4cc', .9), 9)
        for i in range(8):
            g.ball(x + .09 + R().uniform(-.03, .07), d + R().uniform(-.09, .05), z + .06 + R().uniform(-.02, .08), .034, flat(('#e8b83a', '#f0ead8', '#d8506a')[i % 3], .8), 8)
        g.leaves(x + .06, d - .02, z + .02, .08, .13, leaf('#4e8a42'), 14, .05)
    elif kind == 'lunch':
        g.box(x - .15, x + .13, d - .10, d + .08, z, z + .16, paint('#3a6a8a', .35, .5, .5))
        g.tube([(x - .06, d, z + .16), (x - .05, d, z + .20), (x + .03, d, z + .20), (x + .04, d, z + .16)], .010, steel(), 6)
        g.lathe([(.045, 0), (.05, .02), (.05, .22), (.035, .25), (.04, .26), (.04, .31), (0, .32)], x + .22, d, z, paint('#b8402e', .3, .4, .5), 14)
    elif kind == 'umbrella':
        ul.closed_umbrella(g, x, d + .24, 1.18, '#c8a03a', .80, .10)


def scraptools(g, u, y=217):
    """what the scrap crew has already carried on board: gas bottles on a trolley, cutting torch, chain, a crowbar and a chalk mark. 34 units wide"""
    x, d = X(u), D(y) + .14
    for q, c, h in ((-.16, '#3a5a8a', 1.25), (.14, '#b83a2c', 1.02)):
        g.lathe([(.115, 0), (.12, .03), (.12, h - .22), (.09, h - .08), (.035, h - .02), (.035, h + .05), (0, h + .06)], x + q, d, .08, paint(c, .4, .5, .6), 18)
        g.lathe([(.055, -.015), (.055, .015)], x + q, d - .02, h + .10, brass(), 10, 'y')
        g.tube([(x + q, d - .06, h + .04), (x + q + .1, d - .14, h - .3), (x + .34, d - .10, .55), (x + .44, d - .08, .75)], .013, flat('#2a2426' if q < 0 else '#8a2a24', .6), 6)
    g.box(x - .30, x + .28, d - .14, d + .12, .04, .08, iron())
    for q in (-.30, .28):
        g.lathe([(.09, .02), (.09, -.02), (0, -.025)], x + q, d - .10, .09, flat('#1c1a1e', .7), 14, 'y')
    g.tube([(x + .42, d - .08, .60), (x + .47, d - .10, .95), (x + .56, d - .12, 1.04)], [.018, .016, .010], brass(), 7)
    _bar(g, (x + .60, .02), (x + .46, 1.15), d + .06, d + .085, .035, iron())


def carfloor(K, plates=(), u0=None, u1=None, c='#665650'):
    """floor of the train from the wall line to the viewer; plates = x of the gangways: a steel tread plate lies across the floor there, brass strips on both sides"""
    st.floor(K, lino(c), u0, u1, y0=213.6, back=.05, name='floor')
    for u in plates:
        g, x = G('tread flat'), X(u)
        g.quadz(x - .54, x + .54, D(400), -.02, .006, paint('#857f78', .5, .3, .5, under='#6a4a3a'))
        for q in (-1, 1):
            g.box(x + q * .56 - .03, x + q * .56 + .03, D(400), -.02, .002, .012, metal('#b89a5a', .35, .4, .7))
        k = -.4
        while k > D(400):                                                   # raised ribs
            g.box(x - .46, x + .46, k - .05, k, .006, .011, flat('#9a948a', .5))
            k -= .62
        g.build()


def car(K, name, u0=0., left='gang', right='gang', cards=('fizz', 'type', 'sea', 'sleep', 'bread', 'ride', 'hold'), dest='KESSLER ST', power=70, live=(1, 4, 6), cracked=None, dust=None, marks=(), fans=(True, False), things=(), no='9', lot=False):
    """one car from inside, 480 units from x u0, repeatable. left / right: gang (bellows; built by the car on their right side), end (closed end wall), cab (right only), or None (open).
    cards = seven names from left to right (see adcard), dest = the destination blind, cracked = number of a window (0..4), dust = {window: lines}, marks = {cushion 0..9: 'torn' or 'patch'},
    things = ((window number, kind of leftbehind), ...) on the seat, fans = turning? for the two fans, live = straps that sway, lot = the scrap order is pasted up. Uses 3 lamps, 4 sprites, 1 flicker (the cab one lamp more)"""
    U_ = lambda a: u0 + a
    a0, a1, g = 28. if left else 0., (438. if right == 'cab' else 452.) if right else 480., G('car ' + name)
    x0, x1, m, cr, br = X(U_(a0)), X(U_(a1)), paint(MAROON, .35, .3, .55, under='#a08a70'), paint(CREAM, .35, .25, .5, under='#8a6a50'), brass()
    dh, wh, dust = 22. / S, 22. / S, dict(dust or {})
    dz = [(X(U_(c)) - dh, X(U_(c)) + dh) for c in DOOR]
    g.holes(x0, x1, 0, SILL - .035, [(a, b, 0, SILL - .035) for a, b in dz], 0, .08, m)
    g.holes(x0, x1, SILL - .035, 2.62, [(a, b, SILL - .035, 2.36) for a, b in dz] + [(X(U_(c)) - wh, X(U_(c)) + wh, SILL, HEAD) for c in WIN], 0, .08, cr)
    edges = [x0] + [q + s_ * .07 for a, b in dz for q, s_ in ((a, -1), (b, 1))] + [x1]
    for a, b in zip(edges[::2], edges[1::2]):
        g.box(a, b, -.014, 0, SILL - .075, SILL - .036, ul.gold())
    for i, c in enumerate(WIN):
        window(g, U_(c), 44., crack=cracked == i, dust=dust.get(i), open_=.14 if (i + int(u0 / 480)) % 5 == 3 else 0.)
    for c in (98., 154.8, 211.6, 268.4, 325.2, 382.):                       # posts between the windows
        x = X(U_(c))
        g.box(x - .10, x + .10, -.035, 0, SILL + .0, 2.60, cr)
        for q in (-.045, 0, .045):
            g.box(x + q - .010, x + q + .010, -.040, -.035, SILL + .16, HEAD - .02, paint(core.shade(CREAM, -.28), .4, .3, .6))
        g.box(x - .115, x + .115, -.05, 0, 2.50, 2.57, br)
    for c in DOOR:
        doorset(g, U_(c))
    bench(g, U_(101), U_(379), marks)
    # emergency cord
    for a, b in ((98., 211.6), (211.6, 325.2), (325.2, 382.)):
        g.wire((X(U_(a)), -.09, 2.55), (X(U_(b)), -.09, 2.55), .03, .010, flat('#b83428', .7))
    # ceiling: card rails, cove, clerestory, the cut edge of the roof
    r0, r1 = x0 - (.44 if left else 0), x1 + (.44 if right and right != 'cab' else 1.5 if right else 0)
    dk = paint(core.shade(CREAM, -.12), .4, .3, .55, under='#8a6a50')
    for i, ((da, za), (db, zb)) in enumerate(zip(COVE, COVE[1:])):
        g.poly([(r0, da, za), (r1, da, za), (r1, db, zb), (r0, db, zb)], dk if i == 0 else cr)
    for (d_, z_) in COVE[:2]:
        g.tube([(r0, d_ - .015, z_), (r1, d_ - .015, z_)], .020, br, 7)
    k = r0 + .8
    while k < r1 - .3:                                                      # ribs of the ceiling
        g.sheet(lambda a, v: (k - .03 + .06 * a, *(lambda i, f: (COVE[1 + i][0] + (COVE[2 + i][0] - COVE[1 + i][0]) * f - .016, COVE[1 + i][1] + (COVE[2 + i][1] - COVE[1 + i][1]) * f - .010))(min(2, int(v * 3)), v * 3 - min(2, int(v * 3)))), 1, 3, dk, False)
        k += 56.8 / S
    dc, zc = COVE[-1]
    g.box(r0, r1, dc, dc + .04, zc, zc + .05, dk), g.box(r0, r1, dc, dc + .04, zc + .34, zc + .40, dk)
    n = int((r1 - r0) / .52)
    gl = [emit(c, e, e) for c, e in (('#d8923a', .75), ('#c87a34', .6), ('#4a8a72', .5), ('#e0a850', .85), ('#8a5a34', .4))]
    for i in range(n):
        a, b = r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n
        g.box(a, a + .05, dc, dc + .04, zc + .05, zc + .34, dk)
        g.quad(a + .05, b, zc + .05, zc + .34, dc + .03, gl[(i * 7 + i // 3) % 5])
    rm = paint(core.shade(MAROON, -.1), .45, .4, .6)
    g.box(r0, r1, dc - .10, dc + .05, zc + .40, zc + .50, rm)
    for i in range(int((r1 - r0) / .36)):
        _riv(g, r0 + .18 + i * .36, dc - .10, zc + .45, .017, rm)
    for c in (70., 155., 240., 325., 410.):                                 # ventilators on the roof
        g.lathe([(.10, 0), (.10, .09), (.20, .11), (.21, .17), (.13, .24), (0, .26)], X(U_(c)), dc + .10, zc + .48, paint('#5a5560', .5, .5, .8), 16)
    for c in (98., 382.):
        pole(g, U_(c))
    pole(g, U_(240.))
    # cards, blind, fans, bulbs, straps
    for c, t, i in zip((DOOR[0], *WIN, DOOR[1]), cards, range(7)):
        if i == 0 and dest:
            roll(g, U_(c), dest)
        elif t:
            adcard(U_(c), t, 42., torn=1 if i in (2, 5) else 0)
    for c, on, i in zip((211.6, 325.2), fans, range(2)):
        if on is not None:
            ventfan(K, f'{name}_fan{i}', U_(c), still=not on)
    straprail(K, g, U_(104), U_(376), name + '_strap', 9, live)
    for i, kind in things:
        leftbehind(g, U_(WIN[i]) + 8, kind)
    if lot:
        _note(('LOT 9', 'CUT FRIDAY', 'GREYLINE'), X(U_(154.8)), 1.72, .62, .50, -.045, -.05, bg='#ece6d6', font='BebasNeue-Regular.ttf', size=60, color='#28344e')
        geo.card(art2d.bill([("NO SHE", 'PermanentMarker-Regular.ttf', 62, 58, '#c83024'), ("ISN'T", 'PermanentMarker-Regular.ttf', 72, 132, '#c83024')], bg=(0, 0, 0, 0), w=210, h=190, border=None), X(U_(154.8)) + .04, 1.66, .52, .44, y=-.049, rot=.16, name='card sharp flat')
    if left:
        endwall(g, U_(28.), -1, no, left)
        if left == 'gang':
            gangway(g, u0)
    if right and right != 'cab':
        endwall(g, U_(452.), 1, no, right)
    g.build()
    if right == 'cab':
        cab(K, name + '_cab', U_(438.))
    bulbrow(K, name, U_(a0 + 6), U_(min(a1 + 30, 474)), power=power)


# ================================================================================================= the car from outside
def outside(K, name, u0=0., d=1.9, z=-.46, lit=True, number='9', dest='SHORE', face=1, who=(), cover=None, lot=False, power=80, headlight=True, chalk=True, rise=.62):
    """the same car from outside, 480 units long from x u0, standing on a track with its near side at depth d and the rail heads at height z (kit.under.track: d 2.9 gives 1.9 here). Lit windows with the
    seats behind them, doors, bogies, gilt number and name, roof with clerestory. who = people in it (towna ..), cover = (from, to) in units from its left end: a dust sheet lies over it there, tied with rope;
    lot = the scrap order and what Otis has chalked below; face = end with the headlight (1 = right)"""
    x, zf, g, r = (lambda a: X(u0 + a)), z + rise, G('nine ' + name), random.Random(name)
    m, cr, br, dk, gd = paint(MAROON, .3, .3, .55, under='#a08a70'), paint(CREAM, .35, .3, .55, under='#8a6a50'), brass(), paint(core.shade(MAROON, -.35), .45, .4, .7), ul.gold(.34)
    bk, sl, hd, bd = paint('#565560', .5, .6, .7, under='#a8643c'), zf + 1.0, zf + 1.96, zf + 2.32
    dh, W = .68, 1.95
    dz, wz = [(x(c) - dh, x(c) + dh) for c in DOOR], [(x(c) - .74, x(c) + .74) for c in WIN]
    g.holes(x(6), x(474), zf - .16, sl, [(a, b, zf, sl) for a, b in dz], d, d + .06, m)
    g.holes(x(6), x(474), sl, hd, [(a, b, sl, hd) for a, b in dz] + [(a, b, sl + .03, hd - .04) for a, b in wz], d, d + .06, cr)
    g.box(x(6), x(474), d - .008, d + .06, hd, bd, m)
    for zz, h in ((sl - .03, .035), (hd - .012, .03), (bd - .02, .045)):
        ed = [x(6)] + ([q for a, b in dz for q in (a, b)] if zz < hd - .1 else []) + [x(474)]
        for a, b in zip(ed[::2], ed[1::2]):
            g.box(a, b, d - .022, d, zz, zz + h, gd if zz < hd else br)
    for i in range(62):                                                     # rivets
        for zz in (zf - .10, sl - .10):
            q = x(6) + .13 + i * .27
            if q < x(474) and not any(a - .04 < q < b + .04 for a, b in dz):
                _riv(g, q, d, zz, .016, m)
    # what one sees inside
    back = roomwall('#d8bc8c', '#ffcf8c', 1.05, zf, zf + 2.4) if lit else flat('#1a1820', .9)
    g.quad(x(8), x(472), zf, zf + 2.4, d + W, back)
    g.quadz(x(8), x(472), d + .06, d + W, zf, flat('#4a3c38', .9))
    if lit:
        cane = rattan()
        for a, b in ((100, 380),):
            g.box(x(a), x(b), d + W - .10, d + W - .01, zf + .5, zf + 1.13, cane)
        for i, c in enumerate(WIN):
            g.quad(x(c) - .55, x(c) + .55, zf + 1.18, zf + 1.86, d + W - .012, flat('#22303c', .3))
            g.box(x(c) - .03, x(c) + .03, d + W - .03, d + W - .012, zf + 1.18, zf + 1.86, cr)
            g.quad(x(c) - .5, x(c) + .5, zf + 1.98, zf + 2.24, d + W - .014, flat(('#c42a28', '#1f7a78', '#e8b85a', '#22304c', '#f0c44c')[i], .8))
            for q in (-.36, .30):
                g.tube([(x(c) + q, d + .9, zf + 2.2), (x(c) + q, d + .9, zf + 1.86)], .014, flat('#5a3422'), 5)
                g.tube([(x(c) + q + .075 * math.sin(t), d + .9, zf + 1.78 + .085 * math.cos(t)) for t in (k * math.pi / 6 for k in range(13))], .013, enamel_(), 5, False)
        for c in (98, 211.6, 325.2, 382):
            g.tube([(x(c), d + .8, zf), (x(c), d + .8, zf + 2.3)], .025, enamel_(), 8)
        if power:
            for c in (150, 330):
                geo.light('AREA', (x(c), d + .95, zf + 2.36), power * 1.6, '#ffd294', 5.4, (0, 0, 0), size_y=.8)
        for i, p in enumerate(who):
            c = WIN[(i * 2 + 1) % 5]
            person(p, x(c) - .15 + .3 * (i % 2), d + .48, zf - .28, dress=i % 3 + 1, flip=i % 2 == 1)
    gls = glass('#e8dcc0', .12, .03, .10) if lit else glass('#5a6a72', .22, .05, .55, '#8a8478')
    wd = wood('#6a3a28', .35, .6, .6)
    for a, b in wz:
        c = (a + b) / 2
        g.quad(a, b, sl + .03, hd - .04, d + .035, gls)
        for p, q, e, f in ((a, a + .04, sl + .03, hd - .04), (b - .04, b, sl + .03, hd - .04), (a, b, sl + .03, sl + .07), (a, b, hd - .08, hd - .04), (a, b, sl + .68, sl + .715), (c - .35, c - .33, sl + .70, hd - .05), (c + .33, c + .35, sl + .70, hd - .05)):
            g.box(p, q, d + .008, d + .05, e, f, wd)
        g.box(a - .05, b + .05, d - .03, d, sl - .002, sl + .028, wd)
    for a, b in dz:                                                         # doors
        c = (a + b) / 2
        for q in (-1, 1):
            p, e = sorted((c + q * .012, c + q * dh))
            g.holes(p, e, zf, hd, [(p + .10, e - .10, sl + .06, hd - .10)], d + .03, d + .06, m)
            g.quad(p + .10, e - .10, sl + .06, hd - .10, d + .05, gls)
            g.box(p + .08, e - .08, d + .022, d + .03, zf + .30, sl - .06, dk)
            g.box(p + .04, e - .04, d + .022, d + .03, zf + .03, zf + .22, metal('#b89650', .35, .4, .8))
        g.box(c - .025, c + .025, d + .015, d + .05, zf, hd, flat('#1a161a', .8))
        for q in (-1, 1):
            g.tube([(c + q * (dh + .10), d - .05, zf + .35), (c + q * (dh + .10), d - .05, zf + 1.45)], .016, br, 7)
        g.box(a - .04, b + .04, d - .16, d + .02, zf - .10, zf - .06, bk)
    # name, number, blind
    text('UNDERLINE', x(240), (hd + bd) / 2 + .02, .17, gd, 'Limelight-Regular.ttf', y=d - .010, ext=.002, bev=0, name='text sharp flat', width=2.0)
    for c in (126.4, 353.6):
        text('LINE 4', x(c), (hd + bd) / 2 + .012, .15, gd, 'Limelight-Regular.ttf', y=d - .010, ext=.002, bev=0, name='text sharp flat')
    for c in (98 - 2, 382 + 2):
        g.lathe([(.255, -.004), (.24, -.012), (0, -.012)], x(c), d, zf + .50, gd, 26, 'y')
        g.lathe([(.215, -.013), (0, -.0135)], x(c), d, zf + .50, m, 26, 'y')
        text(number, x(c), zf + .50, .27, gd, 'AbrilFatface-Regular.ttf', y=d - .016, ext=.002, bev=0, name='text sharp flat')
    geo.card(ul.ul_roll(dest), x(240), hd - .14, .92, .21, y=d + .002, glow=.6 if lit else .05, name='roll sharp flat')
    # roof
    rf = [(d - .05, bd + .02), (d + .02, bd + .13), (d + .22, bd + .27), (d + .55, bd + .37), (d + .95, bd + .43)]
    rm = tar('#4c4852', .2)
    for (a, b), (c, e) in zip(rf, rf[1:]):
        g.poly([(x(4), a, b), (x(476), a, b), (x(476), c, e), (x(4), c, e)], rm, True)
    ct = bd + .43
    g.box(x(24), x(456), d + .95, d + 1.0, ct - .03, ct + .30, dk)
    n = 34
    for i in range(n):
        a, b = x(24) + (x(456) - x(24)) * i / n, x(24) + (x(456) - x(24)) * (i + 1) / n
        c = ('#e8a850', '#d88a3a', '#5a9a80', '#f0c070')[(i * 5 + i // 4) % 4]
        g.quad(a + .04, b - .02, ct + .05, ct + .25, d + .944, emit(c, 1.0, 1.0) if lit and i % 6 != 4 else flat(core.shade(c, -.7), .3))
    g.poly([(x(20), d + .86, ct + .31), (x(460), d + .86, ct + .31), (x(460), d + 1.95, ct + .45), (x(20), d + 1.95, ct + .45)], rm)
    g.box(x(20), x(460), d + .855, d + .90, ct + .265, ct + .315, dk)
    for c in (70, 155, 240, 325, 410):
        g.lathe([(.09, 0), (.09, .07), (.18, .09), (.19, .15), (.12, .21), (0, .23)], x(c), d + 1.45, ct + .37, paint('#5a5560', .5, .5, .8), 14)
    # bogies and what hangs between them
    for c in DOOR:
        for q in (-.92, .92):
            wheelset(g, u0 + c + q * S, r=.345, d=d + .16, z=z, color='#8a6654')
            g.box(x(c) + q - .13, x(c) + q + .13, d + .0, d + .10, z + .22, z + .47, bk)
            g.lathe([(.075, 0), (.06, -.03), (0, -.035)], x(c) + q, d, z + .345, bk, 12, 'y')
        g.slab([(x(c) - 1.15, z + .40), (x(c) - .55, z + .22), (x(c) + .55, z + .22), (x(c) + 1.15, z + .40), (x(c) + 1.15, z + .50), (x(c) - 1.15, z + .50)], d + .02, d + .08, bk)
        for q in (-.22, 0, .22):
            g.lathe([(.055, 0), (.075, .03), (.055, .06), (.075, .09), (.055, .12), (.075, .15), (.055, .18)], x(c) + q, d + .02, z + .24, iron(), 10)
        g.box(x(c) - .50, x(c) + .50, d - .09, d - .02, z + .10, z + .17, wood('#7a5a3c', .8, .9, .9))    # shoe beam
        g.box(x(c) - .12, x(c) + .12, d - .17, d - .06, z + .06, z + .10, iron())
    g.tube([(x(150), d + .24, zf - .34), (x(205), d + .24, zf - .34)], .15, bk, 16)
    for c, w in ((236, .8), (290, 1.1)):
        g.box(x(c) - w / 2, x(c) + w / 2, d + .12, d + .5, zf - .50, zf - .17, bk)
        for k in range(int(w / .09)):
            g.box(x(c) - w / 2 + .04 + k * .09, x(c) - w / 2 + .075 + k * .09, d + .105, d + .12, zf - .46, zf - .21, iron())
    for k in range(3):
        g.wire((x(120), d + .2, zf - .18), (x(360), d + .2, zf - .18), .16 + .05 * k, .014, flat('#1c1a20'))
    # ends
    for s_ in (-1, 1):
        e = x(474) if s_ > 0 else x(6)
        g.box(*sorted((e, e + s_ * .10)), d - .02, d + W, zf - .20, zf - .04, bk)
        g.box(*sorted((e, e + s_ * .36)), d + .85, d + 1.1, zf - .30, zf - .14, iron())
        g.box(*sorted((e, e + s_ * .05)), d, d + W, zf - .10, bd + .02, m)
        for k in range(4):                                                  # folding gate of the platform end
            _bar(g, (e + s_ * .06, zf + .1 + k * .24), (e + s_ * .20, zf + .34 + k * .24), d + .04, d + .06, .02, br)
            _bar(g, (e + s_ * .20, zf + .1 + k * .24), (e + s_ * .06, zf + .34 + k * .24), d + .02, d + .04, .02, br)
        g.tube([(e + s_ * .21, d + .03, zf - .04), (e + s_ * .21, d + .03, zf + 1.12)], .018, br, 7)
        if headlight:
            on = s_ == face
            g.lathe([(0, -s_ * .16), (.10, -s_ * .14), (.13, 0), (.145, s_ * .02), (.145, s_ * .05)], e + s_ * .06, d + .55, bd + .33, bk, 18, 'x')
            g.lathe([(.125, s_ * .045), (.09, s_ * .075), (0, s_ * .085)], e + s_ * .06, d + .55, bd + .33, emit('#ffe6b0' if on else '#ff4030', 12 if on else 5, 3.6 if on else 2.6) if lit else glass('#c8c4b0', .3, .1, .5), 18, 'x')
            if lit:
                uu, yy = U(e + s_ * .12), SY(bd + .33, d + .4)
                K.glow(uu, yy, 34 if on else 16, '#ffe0a0' if on else '#ff4030', .25)
    if chalk:
        geo.card(ul.ul_stencil(('KEEP',), '#ece6d8', 200, 90, .5, font='PermanentMarker-Regular.ttf'), x(300), zf + .52, .62, .28, y=d - .006, rot=.08, name='chalk sharp flat')
    if lot:
        _note(('LOT 9', 'CUT FRIDAY', 'GREYLINE'), x(166), zf + .46, .96, .72, d - .012, -.05, bg='#ece6d6', font='BebasNeue-Regular.ttf', size=60, color='#28344e')
        geo.card(ul.ul_stencil(("NO SHE ISN'T.", 'OTIS'), '#f4eee0', 330, 130, .12, font='PermanentMarker-Regular.ttf'), x(207), zf + .50, 1.35, .53, y=d - .007, rot=.06, name='chalk sharp flat')
    if cover:
        a, b, c2 = x(cover[0]), x(cover[1]), cloth('#c2b496', '#a89a84', 1.15, .95)
        ph, L = r.uniform(0, 6), b - a
        path = [(d + 1.5, ct + .50), (d + .84, ct + .37), (d + .5, bd + .43), (d + .10, bd + .24), (d - .08, bd + .02), (d - .10, zf + 1.45), (d - .12, zf + .75)]
        def fn(u, v):
            q = v * 6
            i = min(5, int(q))
            (p0, z0), (p1, z1) = path[i], path[i + 1]
            y, zz, w = p0 + (p1 - p0) * (q - i), z0 + (z1 - z0) * (q - i), max(0., v - .42) / .58
            t = u * L
            fold = 1. - abs(math.sin(t * 2.6 + ph + .8 * math.sin(t * 1.3))) ** .7
            return a + t + .03 * math.sin(v * 9 + t), y - .02 - w * (.03 + .30 * fold), zz + .03 * math.sin(t * 2.3 + ph) * (1 - w) + w * w * .22 * math.sin(t * .9 + ph)
        g.sheet(fn, int(L * 12), 24, c2)
        k = a + .8
        while k < b - .3:
            g.tube([(k, *(lambda p: (p[1] - .02, p[2] + .012))(fn((k - a) / L, v / 14))) for v in range(1, 14)], .016, flat('#8a6c3c', .95), 5)
            k += 2.3
    g.build()


# ================================================================================================= number 9 as two pictures
SHELL_WIN, SHELL_Y = (22., 122., 162.), 206.                                # half width, head and sill line of the windows; the line the car stands on


def shell(K, u0=0., side='near', lit=True, open_=False, tail=True, y=SHELL_Y):
    """number 9 as two flat pictures, 480 x 118 units from x u0, standing with her foot at screen line y: side 'far' = the wall behind the guests (seats, windows, lamps), 'near' = the wall we look at
    (doors, gilt name). The windows of both are holes at the same place, 44 x 40 units at u0 + 126, 183, 240, 297, 354, so that whatever is behind the car shines through it; the doors at 66 and 414.
    Between them people stand with their feet at y 186 and sit at y 176. open_ = the first door stands open (a hole down to the sill). The far windows are lower than they are: seen from above
    they would otherwise stand 22 units higher than the near ones, and one would look at paneling instead of the sea"""
    dy, r = y - SHELL_Y, random.Random(9)
    hw, yt, yb = SHELL_WIN[0], SHELL_WIN[1] + dy, SHELL_WIN[2] + dy
    U = lambda a: u0 + a
    x = lambda a: X(u0 + a)
    br, wd = brass(), wood('#6a3a28', .35, .5, .5)
    if side == 'far':
        d = 2.7
        z = lambda q: Z(q + dy, d)
        g = G('nine far')
        cream, dado = paint('#e6d2a6', .5, .15, .35, under='#8a6a4a'), wood('#7e4a30', .35, .4, .45, along='z')
        hs = [(x(c) - hw / S - .02, x(c) + hw / S + .02, z(160), z(119.5)) for c in WIN]
        g.holes(x(4), x(476), z(164), z(100), hs, d, d + .06, cream)
        g.box(x(4), x(476), d - .02, d + .06, z(187), z(164), dado)
        g.box(x(4), x(476), d - .05, d - .01, z(165), z(163), br)
        for c in WIN:                                                       # mahogany frames, a net above for hats, cards in the rail
            a, b = x(c) - hw / S - .02, x(c) + hw / S + .02
            for p, q, e, f in ((a - .07, a, 162, 118), (b, b + .07, 162, 118), (a - .07, b + .07, 162, 160), (a - .07, b + .07, 119.5, 117.4)):
                g.box(p, q, d - .04, d + .05, z(e), z(f), wd)
            g.box(a, b, d + .01, d + .03, z(129.4), z(128.2), wd)
        for c in (98, 154.6, 211.6, 268.4, 325.2, 382):
            g.box(x(c) - .05, x(c) + .05, d - .05, d, z(164), z(102), wd)
        for a in (66, 414):                                                 # the doors on the far side, shut
            g.box(x(a - 23), x(a + 23), d - .02, d, z(187), z(110), paint(MAROON, .4, .2, .4, under='#a08a70'))
            for q in (-1, 1):
                g.box(x(a + q * 11.4 - 8), x(a + q * 11.4 + 8), d - .03, d - .02, z(158), z(120), flat('#17242a', .2))
                g.box(x(a + q * 11.4 - 8), x(a + q * 11.4 + 8), d - .035, d - .02, z(180), z(163), paint('#8c3440', .4, .2, .4))
            g.box(x(a) - .015, x(a) + .015, d - .035, d, z(187), z(112), flat('#1a1416'))
        cane = rattan()
        for a, b in ((100, 236), (244, 380)):                               # the long seats: back and cushion
            g.box(x(a), x(b), d - .16, d - .04, z(178), z(164.5), cane)
            g.box(x(a), x(b), d - .62, d - .10, z(181) - .02, z(181) + .10, cane)
            g.box(x(a), x(b), d - .60, d - .56, z(190), z(181), paint(core.shade(MAROON, -.2), .5, .3, .6))
            n = 5
            for i in range(n + 1):
                q = x(a) + (x(b) - x(a)) * i / n
                g.box(q - .012, q + .012, d - .17, d - .03, z(178), z(164.3), flat('#7a5426'))
            g.tube([(x(a), d - .12, z(164)), (x(b), d - .12, z(164))], .022, br, 7)
        g.quadz(x(4), x(476), D(206 + dy, z(187)), d, z(187), lino())
        for a in (92, 240, 388):                                            # poles
            g.tube([(x(a), d - .9, z(187)), (x(a), d - .9, z(98))], .026, enamel_(), 9)
            g.tube([(x(a), d - .9, z(166)), (x(a), d - .9, z(152))], .030, br, 9)
        g.tube([(x(20), d - .7, z(113)), (x(460), d - .7, z(113))], .018, br, 7)
        for i in range(15):                                                 # straps
            a = 30 + i * 30
            if min(abs(a - q) for q in (92, 240, 388)) < 8:
                continue
            g.tube([(x(a), d - .7, z(113)), (x(a + .6), d - .7, z(119))], .014, flat('#5a3422'), 5)
            g.tube([(x(a + .6) + .075 * math.sin(t), d - .7, z(121.4) + .08 * math.cos(t)) for t in (k * math.pi / 6 for k in range(13))], .014, enamel_(), 5, False)
        for i in range(17):                                                 # bulbs along the ceiling
            a = 16 + i * 28
            g.lathe([(.05, 0), (.045, -.05)], x(a), d - .5, z(105), br, 10)
            g.ball(x(a), d - .5, z(107.2), .062, emit('#ffe2a0', 4, 2.3) if lit else glass('#e8dcc0', .3, .1, .4), 10)
        g.build()
        for i, (a, n) in enumerate(((126.4, 'sea'), (183.2, 'bread'), (240, 'hold'), (296.8, 'ride'), (353.6, 'type'))):
            geo.card(ul.ul_card(n) if n in ul.CARDS else ul.ul_note('RIDE'), x(a), z(112), 1.45, .30, y=d - .008, name='ad flat sharp', glow=.15)
        if lit:
            for a in (90, 240, 390):
                o = geo.light('AREA', (x(a), d - 1.1, z(100)), 125, '#ffd08a', 5., size_y=.6)
                o.visible_glossy = False
        return
    d = .9
    z = lambda q: Z(q + dy, d)
    g = G('nine near')
    m, cr = paint(MAROON, .28, .18, .4, under='#a08a70'), paint(CREAM, .33, .18, .4, under='#8a6a50')
    dk, gd, bk = paint(core.shade(MAROON, -.35), .45, .3, .6), ul.gold(.38), paint('#3a3a42', .6, .4, .7)
    hs = [(x(c) - hw / S, x(c) + hw / S, z(yb - dy), z(yt - dy)) for c in WIN]
    doors = [(a, bool(open_ and i == 0)) for i, a in enumerate(DOOR)]
    dw = 20.
    holes = hs + [(x(a) - dw / S, x(a) + dw / S, z(200), z(117)) for a, _ in doors]
    g.holes(x(3), x(477), z(166), z(112), [(a, b, max(e, z(166)), f) for a, b, e, f in holes], d, d + .06, cr)
    g.holes(x(3), x(477), z(200), z(166), [(a, b, e, z(166)) for a, b, e, f in holes[5:]], d, d + .06, m)
    g.box(x(3), x(477), d - .01, d + .06, z(112), z(101), m)
    for q, h, dd in ((166.6, .045, .03), (112.8, .035, .03), (101.6, .06, .05), (199.6, .05, .03)):
        ed = [x(3)] + ([w for a, _ in doors for w in (x(a) - dw / S, x(a) + dw / S)] if q > 150 else []) + [x(477)]
        for a, b in zip(ed[::2], ed[1::2]):
            g.box(a, b, d - dd, d, z(q), z(q) + h, gd if q > 105 else br)
    for i in range(64):                                                     # rivets
        q = x(3) + .12 + i * .265
        for zz in (170, 196.5):
            if q < x(477) and not any(abs(q - x(a)) < dw / S + .06 for a, _ in doors):
                _riv(g, q, d, z(zz), .018, m)
    for k, c in enumerate(WIN):                                             # drop windows: frame, three small panes above
        a, b = x(c) - hw / S, x(c) + hw / S
        for p, q, e, f in ((a, a + .045, 162, 122), (b - .045, b, 162, 122), (a, b, 162, 160.4), (a, b, 123.6, 122), (a, b, 131.6, 130.4), (x(c) - .27, x(c) - .245, 130.4, 122), (x(c) + .245, x(c) + .27, 130.4, 122)):
            g.box(p, q, d + .005, d + .05, z(e), z(f), wd)
        g.box(a - .06, b + .06, d - .05, d, z(163.6), z(162), wd)
        g.box(a - .03, b + .03, d - .04, d, z(122), z(120.6), wd)
        for q in (-.52, .52):
            g.box(x(c) + q - .04, x(c) + q + .04, d - .02, d + .01, z(161), z(159.4), br)
    for a, op in doors:
        for q in (-1, 1):
            p, e = sorted((x(a) + q * .012, x(a) + q * dw / S))
            if op:                                                          # slid back behind the wall: only their edges show
                p, e = sorted((x(a) + q * (dw / S - .09), x(a) + q * dw / S))
                g.box(p, e, d + .03, d + .06, z(200), z(117), m)
                continue
            g.holes(p, e, z(200), z(117), [(p + .09, e - .09, z(163), z(121.5))], d + .03, d + .06, m)
            g.box(p + .08, e - .08, d + .022, d + .03, z(188), z(168), dk)
            g.box(p + .04, e - .04, d + .022, d + .03, z(198.4), z(192), metal('#b89650', .35, .3, .7))
            for zz, h in ((163, .03), (121.5, .03)):
                g.box(p + .08, e - .08, d + .015, d + .03, z(zz) - .015, z(zz) + h, br)
        if not op:
            g.box(x(a) - .025, x(a) + .025, d + .015, d + .05, z(200), z(117), flat('#1a161a', .8))
        for q in (-1, 1):
            g.tube([(x(a) + q * (dw / S + .10), d - .05, z(190)), (x(a) + q * (dw / S + .10), d - .05, z(152))], .018, br, 7)
        g.box(x(a) - dw / S - .05, x(a) + dw / S + .05, d - .18, d + .03, z(202), z(200), bk)
        g.lathe([(.05, 0), (.05, -.05), (0, -.07)], x(a), d, z(114.4), emit('#ffd070', 3, 1.7) if lit else glass(), 12, 'y')
    # roof with its clerestory: little colored panes
    rm = tar('#4a4852', .2)
    prof = [(d - .05, z(101.4)), (d + .04, z(100)), (d + .30, z(98.4) - .08), (d + .62, z(98) - .10)]
    for (a, b), (c, e) in zip(prof, prof[1:]):
        g.poly([(x(1), a, b), (x(479), a, b), (x(479), c, e), (x(1), c, e)], rm, True)
    dc = d + .62
    zc = lambda q: Z(q + dy, dc)
    g.box(x(18), x(462), dc, dc + .05, zc(97), zc(89.6), dk)
    n = 36
    for i in range(n):
        a, b = x(20) + (x(460) - x(20)) * i / n, x(20) + (x(460) - x(20)) * (i + 1) / n
        c = ('#e8a850', '#d88a3a', '#5a9a80', '#f0c070')[(i * 5 + i // 4) % 4]
        g.quad(a + .04, b - .03, zc(96), zc(91), dc - .008, emit(c, 1., .95) if lit else flat(core.shade(c, -.5), .3))
    g.box(x(14), x(466), dc - .10, dc + .4, zc(90.4), zc(88.8), rm)
    # below: boxes, springs, the wheels in the dark
    g.box(x(8), x(472), d + .3, d + .4, z(206), z(199), flat('#0c0e12', .95))
    for a in DOOR:
        for q in (-26, 26):
            g.lathe([(.30, .02), (.30, -.03), (.24, -.05), (.10, -.05), (.08, -.10), (0, -.10)], x(a + q), d + .16, z(206) + .16, metal('#6a5a50', .5, .5, .6), 26, 'y')
        g.box(x(a) - 1.15, x(a) + 1.15, d + .04, d + .12, z(204.6), z(202), bk)
    for a, w in ((160, 1.0), (240, 1.4), (318, 1.0)):
        g.box(x(a) - w / 2, x(a) + w / 2, d + .10, d + .3, z(205), z(200), bk)
        for k in range(int(w / .1)):
            g.box(x(a) - w / 2 + .03 + k * .1, x(a) - w / 2 + .07 + k * .1, d + .085, d + .1, z(204), z(201), iron())
    # ends: a headlight in the west, a red lamp in the east
    for s_ in (-1, 1):
        a = 1.4 if s_ < 0 else 478.6
        g.box(x(a) - .05, x(a) + .05, d - .03, d + .1, z(203), z(102), dk)
    if tail:
        g.lathe([(.12, .02), (.14, -.02), (.14, -.10), (.11, -.12)], x(474), d, z(170), br, 18, 'y')
        g.lathe([(.11, -.10), (.08, -.15), (0, -.17)], x(474), d, z(170), emit('#ff3020', 6, 2.6), 16, 'y')
    g.lathe([(.12, .02), (.14, -.02), (.14, -.10), (.11, -.12)], x(6), d, z(170), br, 18, 'y')
    g.lathe([(.11, -.10), (.08, -.15), (0, -.17)], x(6), d, z(170), emit('#ffe6b0', 6, 2.4), 16, 'y')
    g.build()
    lim = 'Limelight-Regular.ttf'
    text('UNDERLINE', x(240), z(106.4), .24, gd, lim, y=d - .016, ext=.002, bev=0, name='text sharp flat', width=2.7)
    for a in (126.4, 353.6):
        text('LINE 4', x(a), z(106.4), .20, gd, lim, y=d - .016, ext=.002, bev=0, name='text sharp flat')
    k = G('plates')
    for a in (99, 381):
        k.lathe([(.34, -.004), (.32, -.014), (0, -.014)], x(a), d, z(182), gd, 28, 'y')
        k.lathe([(.285, -.015), (0, -.016)], x(a), d, z(182), m, 28, 'y')
        text('9', x(a), z(182), .36, gd, 'AbrilFatface-Regular.ttf', y=d - .02, ext=.002, bev=0, name='text sharp flat')
    k.build()
    if lit:                                                                 # her own light, so that she is not a black box in a black hall
        for a in (90, 240, 390):
            o = geo.light('AREA', (x(a), -4.5, 3.6), 120, '#ffe0b0', 4.5, size_y=1.2)
            o.visible_glossy = False
            geo.aim(o, (x(a), d, z(160)))


# ================================================================================================= contact sheets
def sheet_inside(K):
    """two cars of number 9 from inside: gangway, doors, cane seats, straps, fans, cards, the motorman's corner"""
    carfloor(K, (160,))
    car(K, 'one', -320, right='gang', cards=('fizz', 'type', 'sea', 'luma', 'spit', 'rent', 'hold'), fans=(None, None), live=(), cracked=4)
    car(K, 'two', 160, right='cab', dust={1: ('OTIS', '+ THE 9')}, marks={2: 'patch', 6: 'torn'}, things=((0, 'cap'), (2, 'paper'), (4, 'bear')), lot=True)
    g = G('crew')
    scraptools(g, 122, 217)
    g.build()
    person('townb', X(330), -2.4, 0)
    ul.show(K)


sheet_inside.light, sheet_inside.look = light, ul.LOOK


def sheet_siding(K):
    """number 9 on its siding, lights on, and the next car of the row still asleep under its dust sheet"""
    ul.dark(K)
    s = ul.Station(-20, 660, ribs=(60, 250, 440, 630))
    s.mosaic(345, 96, 'FOUNDRY')
    s.done()
    ul.track(K)
    ul.platform(K)
    outside(K, 'nine', -132, who=('towna', 'townc'), lot=True)
    outside(K, 'eleven', 372, number='11', lit=False, cover=(-4, 484), headlight=False, chalk=False)
    person('townd', X(300), -1.6, 0)
    ul.show(K)


sheet_siding.light, sheet_siding.look = ul.light, ul.LOOK
