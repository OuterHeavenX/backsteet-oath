"""Ground and everything that stands on it: pavement, kerb, road, markings, drains, litter, trees, poles, bikes, bags.

Screen lines of a normal street: house fronts stand at y 214, pavement to 244, kerb to 250, road to 344, far kerb to 350,
a strip of near pavement below. People walk between 218 and 344. Baked things on the pavement must stand with their
front foot at y <= 219 (the wall strip): people are always drawn in front of the picture.
"""
import math

from scn import core, geo
from scn.all import *
from scn.shade import Sh
from . import art2d
from .arch import pottery, bulbs, R

KERB, ROAD, LOW = 244., -.13, 345.


def iron2():
    return metal('#4a4650', .5, .4, .6)


def ends(K, pad=60):
    p = max(0, (860 - K.W) / 2) + pad
    return -p, K.W + p


# ================================================================================================= the ground itself
def pavement(K, u0=None, u1=None, pave=None, road=None, kerb=None, y=KERB, low=True, lowpave=None, back=7.):
    """pavement, kerb, road and the near kerb. u0/u1 None = whole room"""
    a, b = ends(K)
    x0, x1 = X(a if u0 is None else u0), X(b if u1 is None else u1)
    g = G('ground')
    k = kerb or stone('#a89c90', speck=.35, blocks=(1.3, .5))
    yc = D(y)
    g.box(x0, x1, yc, back, -.4, 0, pave or slabs())
    g.box(x0, x1, yc - .30, yc, -.4, .012, k)
    yl = D(LOW, ROAD)
    g.box(x0, x1, (yl if low else D(420, ROAD)), yc - .30, -.4, ROAD, road or asphalt())
    if low:
        g.box(x0, x1, yl - .30, yl, -.4, .012, k)
        g.box(x0, x1, yl - 8, yl - .30, -.4, 0, lowpave or slabs('#7c727a'))
    g.build()


def floor(K, mat, u0=None, u1=None, y0=None, y1=400., z=0., back=7., name='ground'):
    """one flat floor: a yard, a quay, a hall. y0 = far edge line (None = `back` metres behind the wall line)"""
    a, b = ends(K)
    g = G(name)
    g.box(X(a if u0 is None else u0), X(b if u1 is None else u1), D(y1, z), back if y0 is None else D(y0, z), z - .3, z, mat)
    g.build()


def line_paint(c='#d8c49a', wear=.5, seed=0):
    """old road paint"""
    s = Sh('roadpaint')
    uv = s.uv()
    n, n2 = s.noise(uv, 9., 6, .75), s.noise(uv, 1.1, 3, .5)
    lo = 1.02 - wear * .42                                   # wear .5 leaves about three quarters of the paint
    return s.pbr(s.times(lin(c), s.mix(n2, (.8,) * 3, (1.1,) * 3)), .75, alpha=s.smooth(s.add(n, s.mul(n2, .4)), lo, lo - .07))


def dashes(K, y=299.5, u0=None, u1=None, w=1.4, on=28, off=28, mat=None, z=ROAD):
    """broken centre line; off = 0 draws a solid one"""
    a, b = ends(K)
    a, b = a if u0 is None else u0, b if u1 is None else u1
    g, m = G('dashes noink flat'), mat or _lp()
    u = a
    while u < b:
        e = min(u + on, b) if off else b
        g.quadz(X(u), X(e), D(y + w, z), D(y - w, z), z + .004, m)
        u = e + off if off else b
    g.build()


def _lp():
    if 'line' not in core.K.__dict__:
        core.K.line = line_paint()
    return core.K.line


def zebra(K, u, n=6, w=6.5, gap=6.5, y0=252, y1=343, skew=-10, mat=None):
    """crossing: n bars from the far to the near kerb; skew = shift of the near end in units"""
    g, m = G('zebra noink flat'), mat or _lp()
    for i in range(n):
        a = u + i * (w + gap)
        g.poly([(X(a + skew), D(y1, ROAD), ROAD + .004), (X(a + w + skew), D(y1, ROAD), ROAD + .004), (X(a + w), D(y0, ROAD), ROAD + .004), (X(a), D(y0, ROAD), ROAD + .004)], m)
    g.build()


def words(K, t, u, y, w, h=13, color='#d8c49a', z=ROAD, font_='BebasNeue-Regular.ttf'):
    """painted on the road: centre u, middle line y, w and h in units as they show on screen"""
    geo.floor_card(art2d.roadword(t, color, font_), X(u), D(y, z), X(w), (D(y - h / 2, z) - D(y + h / 2, z)), z + .005, name='word noink flat')


def kerb_color(K, u0, u1, y=KERB, c='#d8a83a', bands=0, c2='#2a2430'):
    """painted kerb; bands > 0 = stripes of that width in units"""
    g, yc = G('kerb'), D(y)
    u, i = u0, 0
    while u < u1:
        e = min(u + bands, u1) if bands else u1
        g.box(X(u), X(e), yc - .305, yc + .01, ROAD, .018, paint(c if i % 2 == 0 else c2, .7, .75, .5, under='#8a8078'))
        u, i = e, i + 1
    g.build()


def drain(K, u, y=KERB, w=.9):
    g, yc, x = G('drain'), D(y), X(u)
    g.box(x - w / 2, x + w / 2, yc - .74, yc - .32, ROAD - .01, ROAD + .008, iron2())
    n = 10
    for i in range(n):
        a = x - w / 2 + .05 + i * (w - .1) / n
        g.box(a, a + .035, yc - .70, yc - .36, ROAD, ROAD + .012, flat('#0e0c12', .9))
    g.box(x - w / 2 + .05, x + w / 2 - .05, yc - .31, yc - .295, ROAD + .02, -.02, flat('#0e0c12', .9))
    g.build()
    leaves_(K, u, y + 6.5, 8, 6, z=ROAD)


def manhole(K, u, y, r=.36, z=ROAD, steam=False, label=True):
    g, x, d, m = G('manhole'), X(u), D(y, z), iron2()
    g.lathe([(0, .012), (r * .28, .012), (r * .33, .006), (r * .82, .006), (r * .85, .014), (r, .014), (r + .02, 0)], x, d, z, m, 32)
    for q, n in ((.45, 10), (.66, 16)):
        for k in range(n):
            a = k * 2 * math.pi / n
            c, s_ = x + r * q * math.cos(a), d + r * q * math.sin(a)
            g.box(c - .024, c + .024, s_ - .024, s_ + .024, z, z + .018, m)
    g.lathe([(r + .02, .004), (r + .12, .001)], x, d, z, asphalt('#3c3644', 0., 0., 0.), 28)
    g.build()
    if steam:
        core.K.add_ambient('steam', u, y - 2)


def grate(K, u, y, w=2.2, d=.7, z=0., glow=None, steam=False):
    """pavement grating (subway air shaft)"""
    g, x, yy, m = G('grate'), X(u), D(y, z), iron2()
    g.box(x - w / 2, x + w / 2, yy - d / 2, yy + d / 2, z - .02, z + .004, flat('#0c0a10') if not glow else emit(glow, 1.2, .5))
    k = x - w / 2
    while k <= x + w / 2:
        g.box(k, k + .022, yy - d / 2, yy + d / 2, z, z + .014, m)
        k += .07
    for q in (-.5, 0, .5):
        g.box(x - w / 2, x + w / 2, yy + q * d - .02, yy + q * d + .02, z, z + .018, m)
    g.build()
    if steam:
        core.K.add_ambient('steam', u, y - 2)


def puddle(K, u, y, w=44, h=9, z=ROAD, alpha=.22, tint='#2a2a40', seed=None):
    """standing water: mirrors the scene in the picture and people in the game"""
    r = R()
    s = Sh('pool')
    p = s.pos()
    m = s.pbr(lin(tint), .03, spec=.9, normal=s.bump(s.noise(p, 3., 2), .02, .01))
    g = G('pool noink flat')
    x, d = X(u), D(y, z)
    rx, ry = X(w) / 2, (D(y - h / 2, z) - D(y + h / 2, z)) / 2
    wet = Sh('wet')
    wm = wet.pbr(lin('#2a2630'), .35, alpha=.5, spec=.5)
    for i in range(r.choice([2, 3])):                        # a few pools that have run into each other
        cx, cy = (x, d) if not i else (x + rx * r.uniform(-.55, .55), d + ry * r.uniform(-.5, .5))
        k_ = .8 if not i else r.uniform(.35, .55)
        ph = [r.uniform(0, 6.28) for _ in range(5)]
        pts, n = [], 56
        for k in range(n):
            a = 2 * math.pi * k / n
            q = 1 + .20 * math.sin(2 * a + ph[0]) + .15 * math.sin(3 * a + ph[1]) + .09 * math.sin(5 * a + ph[2]) + .05 * math.sin(9 * a + ph[3]) + .03 * math.sin(14 * a + ph[4])
            pts.append((cx + rx * q * k_ * math.cos(a), cy + ry * q * k_ * math.sin(a), z + .006 + i * .0007))
        g.poly(pts, m)
        g.poly([(cx + (px - cx) * 1.12, cy + (py - cy) * 1.2, z + .0032 + i * .0005) for px, py, _ in pts], wm)
    g.build()
    K.puddle(u - w * .42, y - h * .36, w * .84, h * .72, alpha)


def seam(g, pts, w=.05, z=ROAD, mat=None):
    """tar poured into a crack: a wavering strip along pts = [(x, y) metres]"""
    r, m = R(), mat or flat('#221d2a', .85, .15)            # dull: shiny tar turns into a bright line in low sun
    fine = []
    for (xa, ya), (xb, yb) in zip(pts[:-1], pts[1:]):
        n = max(2, int(math.hypot(xb - xa, yb - ya) / .16))
        nx, ny = -(yb - ya), xb - xa
        q = math.hypot(nx, ny) or 1.
        for k in range(n):
            o = r.gauss(0, .012)
            fine.append((xa + (xb - xa) * k / n + nx / q * o, ya + (yb - ya) * k / n + ny / q * o))
    fine.append(pts[-1])
    ed = []
    for i, (x, y) in enumerate(fine):
        (xa, ya), (xb, yb) = fine[max(i - 1, 0)], fine[min(i + 1, len(fine) - 1)]
        nx, ny = -(yb - ya), xb - xa
        q, k = math.hypot(nx, ny) or 1., w * r.uniform(.32, .68)
        ed.append(((x + nx / q * k, y + ny / q * k, z + .0052), (x - nx / q * k, y - ny / q * k, z + .0052)))
    for (a0, a1), (b0, b1) in zip(ed[:-1], ed[1:]):
        g.poly([a1, b1, b0, a0], m)


def patch(K, u, y, w, h, c='#3d3547', z=ROAD, skew=.0):
    """repair in the road: newer, darker asphalt whose poured tar edge melts into it, never quite square"""
    r, g = R(), G('patch noink flat')
    x0, x1, a, b = X(u - w / 2), X(u + w / 2), D(y + h / 2, z), D(y - h / 2, z)
    q = lambda k: r.uniform(-k, k)
    cs = [(x0 + q(.12), a + q(.06)), (x0 + (x1 - x0) * r.uniform(.3, .7), a + q(.08)), (x1 + q(.12), a + q(.06)), (x1 + skew + q(.10), b + q(.06)), (x0 + skew + q(.10), b + q(.06))]
    g.poly([(px, py, z + .003) for px, py in cs], asphalt(c, .12, .25, 0.))
    tar = flat('#352d3e', .85, .15)                          # near the colour of the repair: a dark edge on the road, not a drawn outline
    seam(g, cs + [cs[0]], .13, z, tar)
    if r.random() < .7:                                      # the crack goes on, away from the repair
        k = r.randrange(2)
        px, py = cs[2] if k else cs[0]
        s_ = 1 if k else -1
        seam(g, [(px, py), (px + s_ * r.uniform(.3, .6), py + q(.4)), (px + s_ * r.uniform(1., 2.), py + q(.8))], .05, z, tar)
    g.build()


def crack(K, pts, w=.045, z=ROAD):
    """a sealed crack along pts = [(u, y) on screen]"""
    g = G('crack noink flat')
    seam(g, [(X(u), D(y, z)) for u, y in pts], w, z)
    g.build()


@art2d.cached
def _setts(w=170, h=20, den=7, c='#6a5f6c', seed=3):
    """old stone setts showing through worn asphalt, in units: every stone has its own tone, a lit edge and a dark joint, and the
    asphalt creeps in from all sides"""
    import numpy as np
    from PIL import Image
    from scn.skypaint import fractal, smooth
    g = np.random.default_rng(seed)
    W, H = int(w * den), int(h * den)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) / den
    n = fractal(W, H, 60, 9, g, 4) - .5
    rh, rw = 1.75, 6.4                                       # one stone on the screen: .20 m deep, .23 m wide
    yj = yy + .28 * np.sin(xx * .19 + 1.) + n * .5
    row = np.floor(yj / rh).astype(int)
    off = g.uniform(0, rw, 64)[row % 64]
    xj = xx + off + n * 1.2
    col = np.floor(xj / rw).astype(int)
    fy, fx = yj / rh - row, xj / rw - col                    # 0..1 inside the stone
    ex, ey = np.minimum(fx, 1 - fx) * rw, np.minimum(fy, 1 - fy) * rh
    e = np.minimum(ex, ey * 1.5)
    rnd = g.uniform(0, 1, (64, 97))
    t = rnd[row % 64, col % 97]
    base = np.array([int(c[k:k + 2], 16) for k in (1, 3, 5)], np.float32)
    v = .80 + .34 * t + n * .35
    v *= 1 + .26 * smooth(.42, .12, fy) * smooth(.10, .3, e) - .18 * smooth(.6, .95, fy)
    rgb = base * v[..., None] * (1 + (np.stack([t, t * 0, 1 - t], -1) - .4) * .10)
    joint = smooth(.30, .08, e)
    rgb += (np.array([34, 28, 40], np.float32) - rgb) * (joint * .80)[..., None]
    # the asphalt: ragged on every side, a few islands of it in the middle
    d = np.minimum(np.minimum(xx, w - xx) / 15, np.minimum(yy, h - yy) / 3.4)
    m = d + (fractal(W, H, 26, 5, g, 4) - .5) * 2.1
    isl = fractal(W, H, 16, 4, g, 3)
    a = smooth(.42, .56, m) * smooth(.24, .30, isl)
    lip = smooth(.42, .56, m) * smooth(.86, .56, m) + smooth(.24, .30, isl) * smooth(.36, .30, isl)      # the tar edge throws a small shadow
    rgb *= (1 - .42 * np.clip(lip, 0, 1))[..., None]
    a *= smooth(0, .12, d)
    return Image.fromarray(np.concatenate([np.clip(rgb, 0, 255), a[..., None] * 255], -1).astype(np.uint8), 'RGBA')


def tramrail(K, u0, u1, y, z=ROAD, gauge=1.435, c='#6a5f6c'):
    """a stretch of the old tram line where the asphalt has worn off: two shining rails in rows of setts.
    y = middle of the track on screen"""
    g = G('tram noink flat')
    x0, x1, d = X(u0), X(u1), D(y, z)
    geo.floor_card(_setts(int(u1 - u0), 21, c=c), (x0 + x1) / 2, d, x1 - x0, 21 / 8.652, z + .003, rough=.8, name='setts noink flat')
    for s_ in (-1, 1):                                       # the rails run on a little under the tar
        q = d + s_ * gauge / 2
        g.box(x0 + .5, x1 - .6, q - .04, q + .04, z - .02, z + .010, metal('#a89c90', .35, .5, .25))
        g.box(x0 + .5, x1 - .6, q - .075, q - .04, z - .02, z + .006, flat('#1a161e', .9))
    g.build()


# ================================================================================================= small stuff on the ground
def leaves_(K, u, y, n=14, spread=20, z=0., c=('#b8802a', '#a85a2a', '#7a8a3a', '#c8a040')):
    r, g = R(), G('leaves noink')
    for _ in range(n):
        x, d = X(u + r.gauss(0, spread / 2)), D(y + r.uniform(-2.5, 2.5), z)
        a, s_ = r.uniform(0, 6.28), r.uniform(.03, .06)
        g.poly([(x + s_ * math.cos(a), d + s_ * math.sin(a), z + .01), (x + s_ * .5 * math.cos(a + 1.6), d + s_ * .5 * math.sin(a + 1.6), z + .02), (x - s_ * math.cos(a), d - s_ * math.sin(a), z + .012), (x + s_ * .5 * math.cos(a - 1.6), d + s_ * .5 * math.sin(a - 1.6), z + .01)], flat(r.choice(c), .9))
    g.build()


def litter(K, u0, u1, n=30, where=('wall', 'gutter'), z=0., low=True):
    """paper, cups, cans, cigarette ends along the wall foot and in the gutter"""
    r, g = R(), G('litter noink')
    for _ in range(n):
        u = r.uniform(u0, u1)
        w = r.choice(where)
        if w == 'wall':
            d, zz = r.uniform(-.40, -.04), z
        elif w == 'gutter':
            d, zz = D(KERB) - .34 - abs(r.gauss(0, .22)), ROAD
        elif w == 'low':
            d, zz = D(LOW, ROAD) + abs(r.gauss(0, .25)), ROAD
        else:
            d, zz = D(r.uniform(222, 340)), z
        x, k, a, s_ = X(u), r.random(), r.uniform(0, 6.28), r.uniform(.04, .10)
        c = r.choice(['#d8d0c0', '#c8b890', '#c85a4a', '#6a8a9a', '#e8e0d0', '#8a6a4a'])
        if k < .5:                                           # crumpled or flat paper
            g.poly([(x + s_ * math.cos(a + q * 1.57) * r.uniform(.7, 1.2), d + s_ * math.sin(a + q * 1.57), zz + .008 + .03 * r.random()) for q in range(4)], flat(c, .9))
        elif k < .68:                                        # can on its side
            g.tube([(x - .06 * math.cos(a), d - .06 * math.sin(a), zz + .034), (x + .06 * math.cos(a), d + .06 * math.sin(a), zz + .034)], .033, metal(r.choice(['#c83a30', '#3a6ac8', '#d8b040', '#b8bcc0']), .3, 0., .2), 9)
        elif k < .82:                                        # paper cup
            g.lathe([(.028, 0), (.040, .10), (.036, .10)], x, d, zz, flat('#e8e0d0'), 9)
        elif k < .92:                                        # bottle
            g.tube([(x, d, zz + .035), (x + .13, d + .02, zz + .035), (x + .16, d + .024, zz + .035), (x + .22, d + .03, zz + .035)], [.034, .034, .014, .014], glassy('#4a7a4a'), 8)
        else:
            for _q in range(4):                              # cigarette ends
                xx, yy, b = x + r.uniform(-.1, .1), d + r.uniform(-.05, .05), r.uniform(0, 3)
                g.tube([(xx, yy, zz + .01), (xx + .05 * math.cos(b), yy + .05 * math.sin(b), zz + .01)], .008, flat('#e8dcc0'), 4)
    g.build()


def glassy(c):
    return flat(c, .12, .6)


def shards(K, u, y, w=14, n=26, z=0.):
    """swept-up broken glass"""
    r, g = R(), G('shards noink')
    m = flat('#bfe0e8', .05, .9)
    for _ in range(n):
        x, d, a, s_ = X(u + r.gauss(0, w / 3)), D(y + r.uniform(-2, 1), z), r.uniform(0, 6.28), r.uniform(.03, .09)
        g.poly([(x + s_ * math.cos(a + q * 2.1) * r.uniform(.5, 1.2), d + s_ * math.sin(a + q * 2.1), z + r.uniform(.01, .07)) for q in range(3)], m)
    g.build()


def chalk(K, kind, u, y, w, h, color='#e8e4f0', z=0.):
    """children's drawing: hopscotch, sun, heart, arrow; w, h as they show on screen"""
    geo.floor_card(art2d.chalk(kind, color), X(u), D(y, z), X(w), D(y - h / 2, z) - D(y + h / 2, z), z + .005, name='chalk noink flat')


def splat(K, u, y, w=20, h=7, color='#2a2430', i=0, z=ROAD, rough=.35):
    """oil or paint on the ground"""
    geo.floor_card(art2d.splat(i, color), X(u), D(y, z), X(w), D(y - h / 2, z) - D(y + h / 2, z), z + .004, rough=rough, name='splat noink flat')


def weeds(K, u, n=10, w=10, d=-.03, z=0., h=.2):
    """grass from a joint at the wall foot"""
    r, g = R(), G('weeds noink')
    for _ in range(n):
        x, a = X(u + r.gauss(0, w / 2)), r.uniform(-.09, .09)
        hh = h * r.uniform(.4, 1.2)
        g.poly([(x - .012, d, z), (x + .012, d, z), (x + a, d - .02, z + hh)], leaf('#5a7a3a', '#8a9a4a'))
    g.build()


def ivy(g, u0, u1, y0, y1, d=0., n=260, c=('#3a6a3a', '#6a9a4a')):
    """climbing plant on a wall between two screen lines; thicker at the foot"""
    r, m = R(), leaf(*c)
    for _ in range(n):
        t = r.random() ** .7
        u = u0 + (u1 - u0) * (.5 + (r.random() - .5) * (.35 + .65 * t))
        z, s_ = Z(y0 + (y1 - y0) * t, d), r.uniform(.07, .15)
        x, a = X(u), r.uniform(-.6, .6)
        g.poly([(x, d - .03, z), (x + s_ * .6 * math.cos(a - .8), d - .07, z - s_ * .5), (x + s_ * math.sin(a) * .5, d - .05, z - s_), (x - s_ * .6 * math.cos(a + .8), d - .07, z - s_ * .5)], m)


# ================================================================================================= things that stand on the pavement
def tree(K, u, y=217, h=4.6, r=1.35, c=('#3f7a44', '#7aa04a'), trunk=None, grate_=True, bare=False, z=0., name='tree noink'):
    """street tree in an iron grate; crown radius r and height h in metres"""
    rr, x, d = R(), X(u), D(y, z)
    g = G('trunk')
    m = trunk or wood('#5a4236', along='z')
    g.tube([(x, d, z), (x + .03, d, z + h * .3), (x - .04, d, z + h * .55), (x, d, z + h * .75)], [.11, .09, .075, .05], m, 9)
    tips = []
    for k in range(7):
        a = k * 2 * math.pi / 7 + rr.uniform(-.3, .3)
        t = rr.uniform(.45, .72)
        p = (x + r * .75 * math.cos(a), d + r * .3 * math.sin(a), z + h * (t + .22 + rr.uniform(-.05, .08)))
        g.tube([(x, d, z + h * t), ((x + p[0]) / 2, (d + p[1]) / 2, z + h * (t + .06)), p], [.045, .03, .014], m, 6)
        tips.append(p)
    if grate_:
        g.box(x - .55, x + .55, d - .45, d + .45, z, z + .012, iron2())
        g.lathe([(.22, .014), (.22, .016), (0, .016)], x, d, z, flat('#2a2024'), 14)
    g.build()
    if bare:
        return
    lf, m2 = G(name), leaf(*c)
    for (px, py, pz) in tips + [(x, d, z + h * .92), (x + r * .3, d, z + h), (x - r * .35, d, z + h * .97)]:
        for _ in range(95):
            a, b, q = rr.uniform(0, 6.283), rr.uniform(-1.3, 1.3), r * .52 * rr.random() ** .4
            cx, cy, cz = px + q * math.cos(a) * math.cos(b), py + q * .6 * math.sin(a) * math.cos(b), pz + q * .8 * math.sin(b)
            s_, t = rr.uniform(.07, .14), rr.uniform(-1.2, 1.2)
            lf.poly([(cx, cy, cz + s_ * .5), (cx + s_ * .5 * math.cos(t), cy - .03, cz), (cx + s_ * .2 * math.sin(t), cy - .02, cz - s_ * .6), (cx - s_ * .5 * math.cos(t), cy + .01, cz - s_ * .1)], m2)
    lf.build()


def pole(K, u, y=217, h=7.6, arms=1, wires=(), transformer=False, z=0., mat=None):
    """timber telephone pole; wires = [(u, y_screen, depth), ...] far ends of cables from the cross arm"""
    g, x, d, m = G('pole'), X(u), D(y, z), mat or wood('#5a4538', along='z')
    g.tube([(x, d, z), (x, d, z + h)], [.14, .11], m, 12)
    for k in range(arms):
        zz = z + h - .35 - k * .6
        g.box(x - .95, x + .95, d - .16, d - .06, zz - .06, zz + .06, wood('#5a4538'))
        for a in (-.85, -.5, .5, .85):
            g.lathe([(.03, 0), (.05, .05), (.03, .09), (.045, .13), (0, .15)], x + a, d - .11, zz + .06, flat('#6a9a9a', .15), 8)
        g.tube([(x - .5, d - .1, zz - .05), (x, d - .13, zz - .5)], .018, iron(), 5)
        g.tube([(x + .5, d - .1, zz - .05), (x, d - .13, zz - .5)], .018, iron(), 5)
    if transformer:
        g.lathe([(.0, 0), (.24, 0), (.24, .62), (.18, .70), (0, .72)], x + .36, d - .1, z + h - 2.1, galv(), 16)
    k = z + 1.6
    while k < z + h - 1:
        g.box(x - .2, x + .2, d - .16, d - .12, k, k + .025, iron())
        k += .8
    for i in range(3):                                      # stapled notices
        geo.card(art2d.poster(R().choice(['lostcat', 'rooms', 'gig', 'karate', 'sale'])), x + R().uniform(-.03, .03), z + 1.25 + i * .36, .2, .28, y=d - .15 - i * .002, fade=.25, name='bill sharp')
    for (uu, yy, dd) in wires:
        g.wire((x + R().choice([-.85, -.5, .5, .85]), d - .11, z + h - .22), (X(uu), dd, Z(yy, dd)), R().uniform(.3, .7), .011)
    g.build()


def bike(g, u, y=217.5, lean=.12, c='#3a8a9a', z=0., flip=False, basket=True):
    """bicycle leaning on the wall"""
    x, d, s_ = X(u), D(y, z), -1 if flip else 1
    P = lambda a, b: (x + s_ * a, d + (b / .6) * lean, z + b)
    rb, m, ch = flat('#1c1a20', .7), paint(c, .3, .2, .3), chrome()
    for cx in (-.52, .52):
        for k in range(24):
            t0, t1 = k * math.pi / 12, (k + 1) * math.pi / 12
            g.tube([P(cx + .32 * math.cos(t0), .33 + .32 * math.sin(t0)), P(cx + .32 * math.cos(t1), .33 + .32 * math.sin(t1))], .019, rb, 6, False)
        for k in range(9):
            t = k * math.pi / 4.5
            g.tube([P(cx, .33), P(cx + .31 * math.cos(t), .33 + .31 * math.sin(t))], .004, ch, 3, False)
    for a, b in (((-.52, .33), (-.18, .33)), ((-.18, .33), (-.28, .86)), ((-.52, .33), (-.25, .72)), ((-.18, .33), (.32, .78)), ((-.26, .76), (.34, .82)), ((.52, .33), (.30, .95))):
        g.tube([P(*a), P(*b)], .018, m, 7)
    g.tube([P(.30, .95), P(.24, 1.03), P(.10, 1.0)], .014, ch, 6)
    g.box(*sorted((x + s_ * -.42, x + s_ * -.16)), d + .12, d + .24, z + .87, z + .92, flat('#4a2a20'))
    if basket:
        g.box(*sorted((x + s_ * .34, x + s_ * .66)), d + .02, d + .30, z + .74, z + .98, wood('#b08a50'))


def bags(g, u, y=218, n=4, c=('#1c1a22', '#2a2430', '#1e2a2c'), z=0., spread=.45):
    """bin bags"""
    r = R()
    for i in range(n):
        q = r.uniform(.17, .27)
        x, d = X(u) + r.uniform(-spread, spread), D(y, z) + r.uniform(.12, .4)
        g.lathe([(0, 0), (q * .85, .01), (q, q * .5), (q * .85, q * 1.0), (q * .35, q * 1.35), (.05, q * 1.5), (.09, q * 1.75), (0, q * 1.7)], x, d, z + (.0 if i < 3 else q * .9), flat(r.choice(c), .22, .6), 14)


def boxes(g, u, y=218, n=3, z=0., c='#b08a58', d=.34):
    """cardboard boxes, some open"""
    r, zz = R(), z
    x, yy = X(u), D(y, z) + .02
    for i in range(n):
        w, h = r.uniform(.36, .6), r.uniform(.24, .38)
        xx = x + r.uniform(-.06, .06)
        g.box(xx - w / 2, xx + w / 2, yy, yy + d, zz, zz + h, wood(c, .85, .9, .4, .1))
        g.box(xx - .03, xx + .03, yy - .002, yy + d, zz + h - .002, zz + h + .002, flat('#d8c090', .4))
        if i == n - 1:
            g.poly([(xx - w / 2, yy, zz + h), (xx + w / 2, yy, zz + h), (xx + w / 2, yy - .13, zz + h - .09), (xx - w / 2, yy - .13, zz + h - .09)], wood(c, .85, .9, .4, .1))
        zz += h
    return zz


def crates(g, u, y=218, n=2, c=('#c84a3a', '#3a6aa8', '#d8a83a', '#4a8a5a'), z=0., fill=None):
    """plastic milk or bottle crates with holes; fill = bottles"""
    r = R()
    x, d = X(u), D(y, z)
    for i in range(n):
        m = paint(r.choice(c), .5, .2, .4)
        zz = z + i * .28
        for a, b, e, f in ((-.17, .17, 0, .02), (-.17, .17, .32, .34), (-.17, -.15, 0, .34), (.15, .17, 0, .34)):
            g.holes(x + a, x + b, zz, zz + .27, [(x - .11, x - .02, zz + .09, zz + .19), (x + .02, x + .11, zz + .09, zz + .19)] if b - a > .1 else [], d + e, d + f, m)
        g.box(x - .17, x + .17, d, d + .34, zz, zz + .02, m)
        if fill == 'bottles' and i == n - 1:
            for a in (-.11, -.04, .04, .11):
                for b in (.07, .17, .27):
                    g.lathe([(.032, 0), (.034, .18), (.013, .24), (.013, .31), (0, .31)], x + a, d + b, zz + .03, flat(r.choice(['#4a7a3a', '#7a4a20', '#c8e0e0']), .1, .7), 7)


def standpipe(g, u, y=217, c='#b3302a'):
    """fire brigade connection"""
    x, d, m = X(u), D(y), paint(c, .4, .4, .5)
    g.lathe([(.07, 0), (.07, .3), (.10, .31), (.10, .36), (0, .40)], x, d + .1, 0, m, 12)
    for sd in (-1, 1):
        g.tube([(x, d + .1, .22), (x + sd * .16, d + .02, .22)], .05, m, 9)
        g.lathe([(.065, 0), (.065, -.04), (0, -.05)], x + sd * .16, d + .02, .22, brass(), 10, 'y')


def meter_post(g, u, y=243, c='#7a8088'):
    """parking meter on the kerb (stands in the walk zone: use it in the near strip or as a front piece)"""
    x, d = X(u), D(y)
    g.tube([(x, d, 0), (x, d, 1.12)], .03, steel(), 8)
    g.lathe([(.05, 0), (.095, .06), (.10, .22), (.07, .32), (0, .36)], x, d, 1.12, paint(c, .3, .3, .4), 14)
    g.lathe([(.055, 0), (.055, -.01), (0, -.012)], x, d - .095, 1.35, flat('#dfe8e4', .1), 12, 'y')


def payphone(g, u, d=0., z=0., hood='#2c62a0', y=None):
    """phone in a half booth on the wall"""
    x = X(u)
    dd = d
    m, st = paint(hood, .35, .3, .4), steel()
    for sd in (-1, 1):
        g.slab([(x + sd * .33 - .015, z + 1.0), (x + sd * .33 + .015, z + 1.0), (x + sd * .33 + .015, z + 2.05), (x + sd * .33 - .015, z + 2.05)], dd - .42, dd, m)
    g.box(x - .36, x + .36, dd - .45, dd, z + 2.02, z + 2.2, m)
    g.box(x - .31, x + .31, dd - .04, dd, z + 1.0, z + 2.02, st)
    g.box(x - .14, x + .14, dd - .20, dd - .04, z + 1.22, z + 1.80, paint('#2a2a30', .35, .3, .4))
    g.box(x - .12, x + .12, dd - .21, dd - .2, z + 1.50, z + 1.78, chrome())
    for i in range(3):
        for j in range(4):
            g.box(x - .055 + i * .045, x - .025 + i * .045, dd - .222, dd - .21, z + 1.54 + j * .045, z + 1.57 + j * .045, flat('#e8e4da'))
    g.tube([(x - .19, dd - .17, z + 1.36), (x - .20, dd - .2, z + 1.5), (x - .19, dd - .17, z + 1.70)], .028, flat('#1c1a20', .3), 8)
    g.tube([(x - .19, dd - .17, z + 1.34), (x - .16, dd - .22, z + 1.08), (x - .05, dd - .2, z + 1.05), (x, dd - .18, z + 1.2)], .009, st, 5)
    text('PHONE', x, z + 2.11, .11, flat('#f4efe4'), 'BebasNeue-Regular.ttf', y=dd - .455, ext=.002, bev=0, name='t sharp')
    g.box(x - .3, x + .3, dd - .3, dd, z + .96, z + 1.0, st)
    g.box(x + .12, x + .24, dd - .22, dd - .06, z + 1.0, z + 1.05, flat('#d8c040'))
    geo.light('POINT', (x, dd - .25, z + 1.96), 16, '#d8f0ff', .05)


def sandwich(K, u, y, path, w=.62, h=.95, z=0.):
    """A-board on the pavement"""
    x, d = X(u), D(y, z)
    g = G('aboard')
    m = wood('#6a4a34')
    t = .22
    for sd in (-1, 1):
        g.poly([(x - w / 2, d + sd * t, z), (x + w / 2, d + sd * t, z), (x + w / 2, d, z + h), (x - w / 2, d, z + h)], m)
    for a in (x - w / 2, x + w / 2):
        g.tube([(a, d - t - .01, z), (a, d - .01, z + h)], .022, m, 5)
    g.build()
    me = geo.card(path, x, z + h * .52, w * .86, h * .82, y=d - t * .52 - .02, name='card sharp')
    me.rotation_euler = (-math.atan2(t, h), 0, 0)
    me.location = (0, 0, 0)
    import mathutils
    piv = mathutils.Vector((x, d - t * .52 - .02, z + h * .52))
    rot = mathutils.Matrix.Rotation(-math.atan2(t, h), 4, 'X')
    me.matrix_world = mathutils.Matrix.Translation(piv) @ rot @ mathutils.Matrix.Translation(-piv)


def cat(g, u, d, z, c='#2a2430', flip=False, sit=True):
    x, s_, m = X(u), -1 if flip else 1, flat(c, .9)
    if sit:
        g.lathe([(0, 0), (.10, .01), (.11, .09), (.075, .21), (.05, .27), (0, .28)], x, d, z, m, 12)
        g.ball(x + s_ * .03, d - .03, z + .33, .068, m, 10)
        for sd in (-1, 1):
            g.poly([(x + s_ * .03 + sd * .06, d - .04, z + .36), (x + s_ * .03 + sd * .015, d - .04, z + .385), (x + s_ * .03 + sd * .05, d - .04, z + .44)], m)
        g.tube([(x - s_ * .1, d, z + .03), (x - s_ * .22, d - .02, z + .02), (x - s_ * .26, d - .03, z + .10)], .018, m, 6)
    else:
        g.ball(x, d, z + .09, .17, m, 12, rz=.09)
        g.ball(x + s_ * .17, d - .04, z + .10, .06, m, 9)


def pigeon(g, u, d, z=0., flip=False, c=None):
    x, s_ = X(u), -1 if flip else 1
    m = flat(c or R().choice(['#7a7a8a', '#9a96a4', '#5a5a6a', '#b8b0b0']), .8)
    g.ball(x, d, z + .10, .095, m, 10, rz=.065)
    g.ball(x + s_ * .085, d, z + .185, .038, flat('#4a6a72', .5), 8)
    g.poly([(x - s_ * .07, d, z + .12), (x - s_ * .19, d, z + .09), (x - s_ * .08, d, z + .07)], m)
    for q in (-.02, .02):
        g.tube([(x + q, d, z), (x + q, d, z + .05)], .006, flat('#c86a5a'), 4)


def chair(g, u, y=217.5, c='#c84a3a', z=0., kind='kitchen', flip=False):
    """kitchen (vinyl and tube), folding, lawn, crate"""
    x, d, s_ = X(u), D(y, z), -1 if flip else 1
    t = chrome()
    if kind == 'lawn':
        for k in range(6):
            g.box(x - .24, x + .24, d + .04 + k * .07, d + .09 + k * .07, z + .36 + k * .004, z + .37 + k * .004, cloth(c if k % 2 else '#e8e4d8'))
            g.box(x - .24, x + .24, d + .48 + k * .02, d + .49 + k * .02, z + .42 + k * .08, z + .48 + k * .08, cloth(c if k % 2 else '#e8e4d8'))
    else:
        g.box(x - .2, x + .2, d + .02, d + .42, z + .43, z + .49, paint(c, .35, .15, .3))
        g.box(x - .19, x + .19, d + .42, d + .45, z + .62, z + .92, paint(c, .35, .15, .3))
    for a in (-.19, .19):
        g.tube([(x + a, d + .04, z), (x + a, d + .04, z + .45), (x + a, d + .43, z + .45), (x + a, d + .44, z + .92)], .012, t, 5)
        g.tube([(x + a, d + .42, z), (x + a, d + .42, z + .45)], .012, t, 5)


def boombox(g, x, d, z, c='#3a3a44'):
    g.box(x - .26, x + .26, d, d + .12, z, z + .24, paint(c, .3, .1, .2))
    for sd in (-1, 1):
        g.lathe([(.085, 0), (.08, -.012), (.05, -.004), (.02, -.012), (0, -.012)], x + sd * .16, d, z + .11, steel(), 16, 'y')
    g.box(x - .06, x + .06, d - .006, d, z + .05, z + .13, chrome())
    g.box(x - .22, x + .22, d - .005, d, z + .19, z + .22, flat('#d8e0d0', .2))
    g.tube([(x - .22, d + .06, z + .24), (x - .22, d + .06, z + .31), (x + .22, d + .06, z + .31), (x + .22, d + .06, z + .24)], .012, chrome(), 6)
    g.tube([(x + .2, d + .1, z + .24), (x + .42, d + .12, z + .62)], .005, chrome(), 4)


def tvset(g, x, d, z, w=.5, dead=True):
    g.box(x - w / 2, x + w / 2, d, d + .36, z, z + w * .78, wood('#6a4030'))
    g.box(x - w * .42, x + w * .22, d - .012, d, z + .05, z + w * .70, flat('#2a3038', .08, .8) if dead else emit('#8ac0ff', 3, 1.6))
    for q in (.2, .5):
        g.lathe([(.03, 0), (.03, -.02), (0, -.02)], x + w * .36, d, z + w * q, chrome(), 10, 'y')
    for sd in (-1, 1):
        g.tube([(x, d + .16, z + w * .78), (x + sd * .24, d + .16, z + w * .78 + .4)], .006, chrome(), 4)


# ================================================================================================= pieces in front of the fight
def fg_lamp(K, at, h=5.4, name='lamp', **k):
    """street lamp standing on the near pavement"""
    with grab() as o:
        g = G('fg lamp')
        x, d, m = X(at[0][0]), D(at[0][1]), iron()
        g.lathe([(.22, 0), (.22, .08), (.13, .16), (.10, .5), (.12, .55), (.07, .62), (.055, h)], x, d, 0, m, 14)
        g.tube([(x, d, h), (x + .1, d, h + .4), (x + .6, d, h + .5)], .04, m, 8)
        g.build()
    K.front(name, at, o, **k)


def fg_plants(K, at, w=2.2, name='plants', flowers=True, **k):
    """planter box with leaves at the lower edge"""
    r = R()
    with grab() as o:
        g = G('fg plants noink')
        x, d = X(at[0][0]), D(at[0][1])
        g.box(x - w / 2, x + w / 2, d, d + .4, 0, .42, wood('#6a4a34'))
        g.leaves(x, d + .1, .38, w * .52, .62, leaf('#3a6a3a', '#5a8a4a'), 190, .17)
        if flowers:
            m = [flat(q) for q in ('#e85a6a', '#f0c040', '#e8e0f0')]
            for _ in range(26):
                g.ball(x + r.uniform(-.5, .5) * w, d + r.uniform(-.2, .1), .5 + r.uniform(0, .55), .05, r.choice(m), 7)
        g.build()
    K.front(name, at, o, **k)


def fg_rail(K, at, w=3.4, name='rail', h=1.05, **k):
    """iron railing"""
    with grab() as o:
        g = G('fg rail')
        x, d, m = X(at[0][0]), D(at[0][1]), iron()
        for q in (.12, h):
            g.box(x - w / 2, x + w / 2, d - .02, d + .02, q, q + .045, m)
        n = int(w / .16)
        for i in range(n + 1):
            a = x - w / 2 + w * i / n
            g.tube([(a, d, 0), (a, d, h + (.10 if i % 5 else .22))], .012 if i % 5 else .028, m, 6)
            if i % 5 == 0:
                g.ball(a, d, h + .25, .05, m, 8)
        g.build()
    K.front(name, at, o, **k)


def fg_bunting(K, at, w=9., name='bunting', cols=('#c8302e', '#efe6d4', '#2c62c0', '#d8a83a'), z=None, **k):
    """string of flags across the top of the picture; at = [(centre u, screen line of its middle)]"""
    r = R()
    with grab() as o:
        g = G('fg bunting')
        x, d = X(at[0][0]), D(352)
        zz = Z(at[0][1], d) if z is None else z
        sag = .7
        pts = [(x - w / 2 + w * i / 24, d, zz - sag * 4 * (i / 24) * (1 - i / 24)) for i in range(25)]
        g.tube(pts, .012, flat('#2a2430'), 5, False)
        for i in range(24):
            a, b = pts[i], pts[i + 1]
            g.poly([a, b, ((a[0] + b[0]) / 2 + r.uniform(-.04, .04), d, (a[2] + b[2]) / 2 - .42)], cloth(cols[i % len(cols)]))
        g.build()
    k.setdefault('fade', False)
    K.front(name, at, o, **k)
