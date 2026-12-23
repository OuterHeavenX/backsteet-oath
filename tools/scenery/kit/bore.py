"""The iron tube of the Sea Extension (docs/after_hours/6_art.md, 5): cast rings of 1931, a whale that was in the way, and the machine that dug it all.

    from kit import bore as bo
    bo.ring(K, 48, 'dry')                          # one ring from x 48 to 72, on the wall line, floor to crown (platform ends, tunnel mouths)
    bo.rings(K, 0, 1920, 'wet', holes=[...])       # a whole tube; holes = bo.arch(u, hw, y0, rise) / bo.oval(u0, u1, y0, y1): cut clean out of the iron
    bo.mouth(K, 60, 170, 44, mood='dry')           # the round itself: rings that run away from us into the black, middle (60, 170), radius 44 units
    bo.whale(K, 190, 540, 'dry'); bo.shield(K, 1040, 122, 88)

x and y are screen units, everything else metres. T = bo.Tube() is the inside of the tube: T.at(y, out) = (depth, height) of the iron at screen line y, out metres in
front of it. A ring reads as iron and not as wallpaper because of four things: a dark joint, a dusty upper edge on every flange, the shadow below it, and one bolt that is
not like the others. No ring has a number: the picture comes back three times in one service."""
import math
import random

from kit import under as ul
from kit.arch import *
from scn import core
from scn.all import *
from scn.shade import Sh, cached

W = 24.                                        # units a ring
CLAY, IRON, BRASS, BONE = '#b98a4a', '#5a4636', '#e8b45a', '#d8bd8c'
MARK, BEB, FED = 'PermanentMarker-Regular.ttf', 'BebasNeue-Regular.ttf', 'Federo-Regular.ttf'


class Tube:
    """an ellipse a deep and b high around (depth c, height zc); its foot stands f metres behind the wall line. The wall leans away from us up to y 112 and comes back over our heads"""

    def __init__(s, a=5., b=7., zc=3.6, f=.10):
        s.a, s.b, s.zc = a, b, zc
        s.c = f - a * math.sqrt(1 - (zc / b) ** 2)
        k, m = S * math.sin(core.TH), S * math.cos(core.TH)
        s.y0 = core.P.foot - k * s.c - m * zc
        s.r, s.phi = math.hypot(k * a, m * b), math.atan2(m * b, k * a)
        s.top = s.y0 - s.r + .6

    def at(s, y, out=0.):
        t = s.phi - math.acos(max(-1., min(1., (s.y0 - y) / s.r)))
        n = math.hypot(math.cos(t) / s.a, math.sin(t) / s.b)
        return s.c + s.a * math.cos(t) - out * math.cos(t) / s.a / n, s.zc + s.b * math.sin(t) - out * math.sin(t) / s.b / n

    def card(s, path, u, y, w, h, out=.10, name='sign', rot=0., **k):
        """a picture w x h units, upright, just in front of the iron"""
        d = min(s.at(y - h / 2)[0], s.at(y + h / 2)[0]) - out
        return geo.card(path, X(u), Z(y, d), X(w), h / 26.63, d, rot=rot, name=name + ' solid sharp', **k)

    def d(s, y0, y1, out=.1):
        return min(s.at(y0)[0], s.at(y1)[0]) - out


class Hole:
    """what is cut out of the rings: top(u) and bottom(u) as screen lines; low None = down to the floor"""

    def __init__(s, u0, u1, top, bottom=None):
        s.u0, s.u1, s.top, s.bottom = u0, u1, top, bottom

    def outline(s, n=60):
        us = [s.u0 + (s.u1 - s.u0) * (.5 - .5 * math.cos(math.pi * k / n)) for k in range(n + 1)]
        up = [(u, s.top(u)) for u in us]
        return up + [(u, s.bottom(u)) for u in reversed(us)] if s.bottom else [(s.u0, 214)] + up + [(s.u1, 214)]


def arch(u, hw, y0, rise):
    """round-topped opening down to the floor: middle u, half width, line of its crown, height of its round part"""
    return Hole(u - hw, u + hw, lambda q: y0 + rise * (1 - math.sqrt(max(0., 1 - ((q - u) / hw) ** 2))))


def oval(u0, u1, y0, y1, n=2.7):
    c, w, m, h = (u0 + u1) / 2, (u1 - u0) / 2, (y0 + y1) / 2, (y1 - y0) / 2
    f = lambda q: h * max(0., 1 - abs((q - c) / w) ** n) ** (1 / n)
    return Hole(u0, u1, lambda q: m - f(q), lambda q: m + f(q))


# ================================================================================================= what it is made of
@cached
def iron_(mood='dry', part='pan'):
    """the cast iron; every ring has its own brown and its own rust. part: pan, flange"""
    s = Sh('bore iron')
    p = s.pos()
    x, y, z = s.xyz(p)
    no = s.floor(s.ma('DIVIDE', x, W / S))
    r = s.n('ShaderNodeTexWhiteNoise', {'Vector': s.vec(no, 3.7, 1.3)}).outputs[0]
    r2 = s.n('ShaderNodeTexWhiteNoise', {'Vector': s.vec(no, 9.1, 5.9)}).outputs[0]
    q = s.vec(s.add(x, s.mul(no, 3.31)), y, z)
    n, f = s.noise(q, 1.5, 5, .62), s.noise(q, 26., 3, .7)
    run = s.noise(s.vec(s.mul(s.add(x, s.mul(no, 1.7)), 3.4), 0., s.mul(z, .55)), 1.6, 4, .6)      # what has run down
    up = s.smooth(s.xyz(s.geo().outputs['Normal'])[2], .35, .8)
    fx = s.absv(s.sub(s.fract(s.ma('DIVIDE', x, W / S)), .5))                      # what has settled in the angle between pan and flange
    dust = s.mul(s.smooth(fx, .22, .38), s.smooth(s.noise(q, 2.4, 4), .36, .62))
    if mood == 'dry':
        col = s.mix(r, lin('#45464a'), lin('#66635f'))
        col = s.mix(s.mul(s.smooth(s.add(n, s.mul(r2, .20)), .62, .80), .62), col, lin('#80492c'))
        col = s.mix(s.mul(s.smooth(run, .56, .74), .22), col, lin('#33291f'))
        col = s.mix(s.mul(dust, .55), col, lin('#a98c60'))
        col = s.mix(s.mul(up, .9), col, lin('#dcb878'))
        ro, sp = s.mixf(n, .42, .74), .55
        if part == 'flange':
            col = s.mix(s.mul(s.smooth(f, .40, .62), .6), lin('#66615c'), lin('#94846c'))
    elif mood == 'wet':
        col = s.mix(r, lin('#263432'), lin('#4a5852'))
        col = s.mix(s.mul(s.smooth(s.add(n, s.mul(r2, .2)), .56, .76), .7), col, lin('#5a3a28'))
        col = s.mix(s.mul(s.smooth(run, .54, .66), .6), col, lin('#4c8078'))
        col = s.mix(s.mul(up, .5), col, lin('#6aa89c'))
        ro, sp = s.mixf(s.smooth(run, .45, .6), .34, .10), .8
    else:
        calm = s.smooth(z, .5, 1.6, .35, 1.)                                      # behind people's heads the paint has held better
        col = s.mix(r, lin('#a2a6a6'), lin('#dcdad0'))
        col = s.mix(s.mul(s.smooth(n, .50, .74), .4), col, lin('#8494a4'))
        col = s.mix(s.mul(s.smooth(s.add(run, s.mul(r2, .12)), .57, .68), s.mul(calm, .85)), col, lin('#a4562a'))
        col = s.mix(s.mul(s.smooth(s.add(n, s.mul(f, .25)), .70, .77), s.mul(calm, .9)), col, lin('#64341f'))
        col = s.mix(s.mul(up, .7), col, lin('#f4f2ea'))
        ro, sp = .7, .35
    col = s.mix(.22, col, s.times(col, s.mix(f, (.5,) * 3, (1.5,) * 3)))
    low = s.mul(s.smooth(z, .05, .9, .72, 1.), s.smooth(z, 4.9, 7.6, 1., .22))         # the crown bends away over our heads, into the dark
    col = s.times(col, low)
    return s.pbr(col, ro, normal=s.bump(s.add(s.mul(f, .4), n), .4, .012), spec=sp)


@cached
def clay(mood='dry'):
    """what the tunnel was dug through: ochre clay in tired layers, a darker band where a beach was once"""
    s = Sh('bore clay')
    p = s.pos()
    x, y, z = s.xyz(p)
    a, b, c, d = dict(dry=('#8a6236', '#a87a44', '#5e4028', '#c49a5e'), wet=('#4a3e2c', '#6a5a3e', '#2c2a22', '#8a7a58'), deep=('#6c7478', '#98a0a0', '#4a545c', '#c8d0d0'))[mood]
    n, f = s.noise(p, 1.3, 5, .6), s.noise(p, 22., 4, .7)
    lay = s.noise(s.vec(s.mul(x, .22), 0., s.add(s.mul(z, 1.5), s.mul(n, 1.1))), 1.5, 2, .5)
    lump = s.voronoi(s.warp(p, 2., .25), 4.2)
    col = s.mix(s.smooth(lay, .38, .60), lin(a), lin(b))
    col = s.mix(s.mul(s.smooth(lay, .58, .64), .7), col, lin(c))
    col = s.times(col, s.mixf(s.smooth(lump, .1, .6), 1.12, .78))
    col = s.mix(s.mul(s.smooth(f, .60, .72), .5), col, lin(d))
    return s.pbr(col, .9 if mood != 'wet' else .28, normal=s.bump(s.sub(s.mul(f, .6), s.mul(lump, 1.6)), .9, .06), spec=.3 if mood != 'wet' else .7)


@cached
def bone(mood='dry', k=0.):
    s = Sh('bore bone')
    p = s.pos()
    a, b, c = dict(dry=('#dcc496', '#f4e4c0', '#9a7446'), wet=('#a89468', '#d8c898', '#5a5238'), deep=('#c4c0b0', '#eeeadc', '#80889c'))[mood]
    n, f = s.noise(p, 3.2, 5, .6), s.noise(p, 30., 3, .7)
    col = s.mix(s.smooth(n, .34, .62), lin(shade(a, k)), lin(shade(b, k)))
    col = s.mix(s.mul(s.smooth(f, .58, .70), .5), col, lin(c))
    up = s.smooth(s.ao(.22, 3), .25, .85)
    col = s.mix(up, lin(c), col)
    return s.pbr(col, .6 if mood != 'wet' else .25, normal=s.bump(f, .3, .01), spec=.4)


def _brass(mood='dry', e=.16):
    return ul.gold(e, dict(dry=BRASS, wet='#c8a860', deep='#c8b888')[mood])


# ================================================================================================= rings
def _spans(u, holes, top):
    """what is left of the column at u: [(line below, line above)]"""
    for h in holes:
        if h.u0 < u < h.u1:
            a = max(top, h.top(u))
            return ([(214.6, min(214.6, h.bottom(u)))] if h.bottom else []) + [(a, top)]
    return [(214.6, top)]


def _strip(g, T, ua, ub, oa, ob, m, holes, top):
    """one lane of iron from the floor to the crown between ua and ub, oa / ob metres proud of the skin, cut where a hole is"""
    e = 1e-3
    A, B = _spans(ua + e, holes, top), _spans(ub - e, holes, top)
    if len(A) != len(B):                                                          # the edge of a hole that goes down to the floor
        A = B = (A if len(A) < len(B) else B)
    for (a0, a1), (b0, b1) in zip(A, B):
        if a0 - a1 < .5 and b0 - b1 < .5:
            continue
        n = max(2, int(max(a0 - a1, b0 - b1) / 6))
        g.sheet(lambda i, v: (X(ua + (ub - ua) * i), *T.at((a0 + (a1 - a0) * v) * (1 - i) + (b0 + (b1 - b0) * v) * i, oa + (ob - oa) * i)), 1, n, m)


def free(u, y, holes, pad=0.):
    return not any(h.u0 - pad < u < h.u1 + pad and h.top(min(h.u1, max(h.u0, u))) - pad < y < ((h.bottom(min(h.u1, max(h.u0, u))) if h.bottom else 999) + pad) for h in holes)


ODD = ('gap', 'brass', 'big', 'wood', 'red', 'new')


def ring(K, u, mood='dry', T=None, holes=(), g=None, penny=True, top=None):
    """one cast-iron ring from x u to u + 24: two flanges, cross flanges, eight bolts of which one is odd, and the bolt hole with its penny at y 150. u picks rust and oddity.
    g = collect in there (then the caller builds it); penny False = the hole is empty, 'button' = a trouser button lies in it"""
    T, own, r = T or Tube(), g is None, random.Random(int(u) * 7 + 5)
    g = g or G('ring %d' % int(u))
    top = T.top if top is None else top
    pan, fl, dark, F = iron_(mood), iron_(mood, 'flange'), flat(dict(dry='#0e0a08', wet='#050a0a', deep='#2c3040')[mood], .9), .13
    a, b, w = u + .55, u + W - .55, 3.1
    hd, shd = flat(dict(dry='#a8987e', wet='#6c847c', deep='#a87458')[mood], .5, .5), flat(dict(dry='#3a322c', wet='#121c1c', deep='#8a5a44')[mood], .8)
    hs = [h for h in holes if h.u0 < u + W and h.u1 > u]
    _strip(g, T, u - .5, u + .5, .0, .0, dark, hs, top)                           # the joint
    cuts = sorted({a, a + w, b - w, b} | {q for h in hs for q in (h.u0, h.u1) if a < q < b} | ({a + w + k * (b - a - 2 * w) / 6 for k in range(7)} if hs else set()))
    for p, q in zip(cuts, cuts[1:]):
        if q - p > .02:
            f = q <= a + w + .01 or p >= b - w - .01
            _strip(g, T, p, q, F if f else 0., F if f else 0., fl if f else pan, hs, top)
    for x, o0, o1 in ((a, -.02, F), (a + w, F, 0.), (b - w, 0., F), (b, F, -.02)):  # sides of the flanges
        if not any(abs(x - h.u0) < .02 or abs(x - h.u1) < .02 for h in hs):
            _strip(g, T, x - .01, x + .01, o0, o1, fl, hs, top)
    k = int(u // W)
    for y in ((98, 40) if k % 2 else (124, 70, 14)):                          # cross flanges: the pans overlap like bricks
        y += r.uniform(-1.5, 1.5)
        for p, q in zip(cuts, cuts[1:]):
            if p < a + w - .01 or q > b - w + .01 or not all(free(j, y + e, hs, 1.) for j in (p, q) for e in (0, 3)):
                continue
            for (y0, o0), (y1, o1) in (((y, 0.), (y, F)), ((y, F), (y + 2.6, F)), ((y + 2.6, F), (y + 2.6, 0.))):
                g.poly([(X(p), *T.at(y0, o0)), (X(p), *T.at(y1, o1)), (X(q), *T.at(y1, o1)), (X(q), *T.at(y0, o0))][::-1], fl)
    lines, odd, kind = (196, 168, 140, 112, 84, 56, 28, 2), r.randrange(1, 6), r.choice(ODD)
    for j, y in enumerate(lines):
        x = b - w / 2 if j % 2 else a + w / 2
        if not free(x, y, hs, 2.5):
            continue
        d, z = T.at(y, F)
        g.lathe([(.050, -.003), (.088, -.003)], X(x), d, z, shd, 9, 'y')          # the grease and shadow round its head
        if j == odd and kind == 'gap':
            g.lathe([(0, -.004), (.050, -.004)], X(x), d, z, dark, 9, 'y')
            continue
        m, q = hd, .058
        if j == odd:
            m, q = dict(brass=(_brass(mood), .046), big=(fl, .066), wood=(wood('#a87c4c', .5), .056), red=(paint('#a83a2c', .5, .5, .5), .046), new=(metal('#b8bcc0', .35, .1, .2), .048))[kind]
        g.lathe([(0, -.036), (q * .8, -.030), (q, -.010), (q, 0)], X(x), d, z, m, 6, 'y', smooth=False)
    if free(u + 12, 150, hs, 3.):                                                 # the bolt hole and what somebody has put into it, one for each day
        d, z = T.at(150)
        x = X(u + 12)
        g.lathe([(.092, -.050), (.120, -.050), (.142, -.02), (.146, .02)], x, d, z, fl, 14, 'y')
        g.lathe([(0, -.012), (.094, -.012), (.094, -.050)], x, d, z, dark, 14, 'y')
        if penny == 'button':
            g.lathe([(0, -.030), (.040, -.030), (.050, -.038), (.058, -.030), (.058, -.012)], x, d, z, flat('#d8cdb0', .4), 12, 'y')
            for e in (-1, 1):
                g.lathe([(0, -.034), (.009, -.034)], x + e * .017, d, z, dark, 6, 'y')
        elif penny:
            t, c = r.uniform(0, 6), flat(r.choice(['#96603a', '#8a5636', '#a26a40']), .45, .5, .25)
            g.lathe([(0, -.026), (.056, -.026), (.068, -.036), (.073, -.028), (.073, -.012)], x, d, z, c, 14, 'y')
            g.lathe([(0, -.034), (.026, -.030)], x + .006 * math.cos(t), d, z + .006, c, 7, 'y')   # a head that nobody can make out any more
    if own:
        g.build()
    return T


def rings(K, u0, u1, mood='dry', T=None, holes=(), special=None, top=None, name='rings'):
    """the whole tube from u0 to u1; special = {left end of a ring: 'button' or False}. Built in pieces of ten rings"""
    T, g, n = T or Tube(), None, 0
    u = math.floor(u0 / W) * W
    while u < u1:
        if g is None:
            g = G('%s %d' % (name, n // 10))
        ring(K, u, mood, T, holes, g, (special or {}).get(int(u), True), top)
        u, n = u + W, n + 1
        if n % 10 == 0:
            g.build()
            g = None
    if g is not None:
        g.build()
    return T


def edge(K, T, h, m=None, r=.05, deep=.5, inner=None, name='edge', out=.05):
    """sets the cut edge of a hole: a bead of brass, and the thickness of the iron behind it"""
    pts, g = h.outline(), G(name)
    g.tube([(X(u), *T.at(y, out)) for u, y in pts + (pts[:1] if h.bottom else [])], r, m or _brass(), 8)
    if deep:
        n = len(pts)
        for i in range(n if h.bottom else n - 1):
            a, b = pts[i], pts[(i + 1) % n]
            A, B = (T.at(a[1], .02)), (T.at(b[1], .02))
            g.poly([(X(a[0]), *A), (X(b[0]), *B), (X(b[0]), B[0] + deep, B[1]), (X(a[0]), A[0] + deep, A[1])], inner or iron_('dry', 'flange'))
    g.build()


def mouth(K, u, y, r, mood='dry', n=7, shrink=.80, rise=.0, light_='#c8e0ff', far=True, d=.25, name='mouth', step=.7):
    """the round of a tunnel that runs away from us: hoops of iron, each smaller and darker, the black behind them and far off a breath of light. (u, y) = middle, r = radius in
    units. The hole in the wall in front of it is the caller's (bo.arch, or a round one)"""
    g, x, R0 = G(name), X(u), X(r)
    zc = Z(y, d)
    mats = [flat(hexmix(dict(dry='#7a5c42', wet='#34504c', deep='#a8b0bc')[mood], '#0a0808', min(1., .22 + i * .15)), .7) for i in range(n)]
    dk = [flat(hexmix(dict(dry='#4a3628', wet='#1c2e2c', deep='#6a7484')[mood], '#060505', min(1., .35 + i * .14)), .8) for i in range(n)]
    for i in range(n):
        q, e = R0 * shrink ** i, d + .05 + i * step
        p = R0 * shrink ** (i + 1)
        z = Z(y + rise * r * (1 - shrink ** i), e)
        g.ring(x, 0, z, q * .90, q * 1.02, e, e + .08, mats[i], 40)
        g.ring(x, 0, z, p * .98, q * .93, e + .16, e + .20, dk[i], 40)
        for k in range(12):
            t = k * math.pi / 6 + .2 + i * .1
            g.lathe([(0, -.02), (.03 * shrink ** i, -.015), (.035 * shrink ** i, 0)], x + q * .955 * math.cos(t), e, z + q * .955 * math.sin(t), mats[i], 6, 'y')
    e = d + .1 + n * step
    p = R0 * shrink ** n
    z = Z(y + rise * r * (1 - shrink ** n), e)
    g.lathe([(0, 0), (p * 1.2, 0)], x, e, z, flat('#050505', 1.), 24, 'y')
    if far:
        g.lathe([(0, 0), (p * .42, 0)], x, e - .03, z, emit(light_, 2, 1.7), 20, 'y')
        g.lathe([(p * .42, 0), (p * .75, 0)], x, e - .02, z, emit(light_, .3, .25), 20, 'y')
    g.build()
    return x, e, z, p


# ================================================================================================= the whale
def spine(u, u0=190., u1=540.):
    """screen line of the backbone at x u"""
    k = (u1 - u0) / 350.
    p = max(0., min(1., ((u - u0) / k - 74) / 270))
    return 124 - 21 * math.sin(math.pi * min(1., p * 1.08) ** .75) + 34 * p ** 2.3


def whale_hole(u0=190, u1=540):
    return oval(u0 - 10, u1 + 10, 90, 180)


RIBS = [str(i) for i in range(1, 13)] + ['12A'] + [str(i) for i in range(14, 29)]


@ul.drawn
def tag(t='12', c='#d8a850', w=80, h=54):
    p = ul.Pen(w, h, (0, 0, 0, 0))
    p.rect(1, 1, w - 1, h - 1, c, 9, '#6a4420', 3)
    p.text(t, 'BebasNeue', 50, w / 2, h / 2 + 1, '#2a1810', w * .84)
    return p.done()


def whale(K, u0=190, u1=540, mood='dry', T=None):
    """cut clean through and numbered: skull with its spectacles, one curve of backbone, 28 ribs (the ninth is splinted; there is no 13, there is a 12 A), a hand with five
    fingers. Give bo.whale_hole(u0, u1) to bo.rings. Returns place(u, y, proud) = metres of a point proud metres in front of the clay"""
    T, r, h, k = T or Tube(), random.Random(9), whale_hole(u0, u1), (u1 - u0) / 350.
    V = lambda u: u0 + (u - 190) * k
    IN = .80

    def P(u, y, out=0.):
        d = T.at(y)[0] + IN - out
        return X(V(u)), d, Z(y, d)
    B, B2, Bd, br = bone(mood), bone(mood, -.10), bone(mood, -.22), _brass(mood)
    ph = [r.uniform(0, 6.3) for _ in range(6)]
    bump = lambda u, y: .05 * math.sin(u * .11 + ph[0]) + .05 * math.sin(y * .17 + u * .05 + ph[1]) + .03 * math.sin(u * .31 + ph[2]) * math.sin(y * .37 + ph[3])
    g = G('clay')
    g.sheet(lambda a, v: P(172 + 386 * a, 190 - 108 * v, bump(172 + 386 * a, 190 - 108 * v)), 120, 34, clay(mood))
    q = random.Random(4)
    for _ in range(60):                                                           # stones that have stayed in it
        u, y = q.uniform(186, 545), q.uniform(94, 178)
        x, d, z = P(u, y, bump(u, y))
        a = q.uniform(.02, .075)
        g.ball(x, d + a * .4, z, a, flat(q.choice(['#8a7454', '#6c5a44', '#a89474', '#5c5048'] if mood == 'dry' else ['#4a4a40', '#5c5a4c', '#34362f'] if mood == 'wet' else ['#a0a8b0', '#7c8490', '#c0c4c8']), .8), 7, rz=a * q.uniform(.5, .8))
    g.build()
    # ---- a band of shells, the same as on the beach
    g = G('shells')
    for i in range(46):
        u = 438 + 98 * i / 46 + q.uniform(-2, 2)
        y = 167 - 3 * math.sin((u - 438) * .05) + q.uniform(-4, 4)
        x, d, z = P(u, y, bump(u, y) + .02)
        s_, t, c = q.uniform(.045, .085), q.uniform(-.9, .9), flat(q.choice(['#f0dcc0', '#e8b89c', '#d8c8b0', '#e8d0a0', '#c89a88']), .5)
        if i % 3 == 0:                                                            # a snail
            for j in range(4):
                g.lathe([(0, -.05), (s_ * .5, -.03), (s_ * (.75 - j * .16), 0)], x + math.cos(t) * j * s_ * .45, d, z + math.sin(t) * j * s_ * .45, c, 9, 'y')
        else:                                                                     # a fan
            for j in range(5):
                a = t + math.pi / 2 + (j - 2) * .42
                g.rod((x, d - .03, z), (x + s_ * 1.4 * math.cos(a), d - .02, z + s_ * 1.4 * math.sin(a)), s_ * .30, c, 6)
    g.build()
    # ---- backbone
    g, n = G('backbone'), 33
    for i in range(n):
        u = 272 + 262 * (i / (n - 1)) ** .96
        a = (.150 - .085 * i / n)
        y = spine(u)
        x, d, z = P(u, y, .30 - .12 * i / n)
        g.lathe([(0, -a * .9), (a * .92, -a * .85), (a * .70, -.02), (a * .70, .02), (a * .92, a * .85), (0, a * .9)], x, d, z, B if i % 2 else B2, 12, 'x')
        l = .30 * math.sin(math.pi * min(1, .25 + i / n * .75)) + .05
        g.rod((x, d + .02, z + a * .6), (x + .10, d + .06, z + a * .6 + l), a * .34, B2, 6)
    g.build()
    # ---- ribs
    line = {}
    g = G('ribs')
    for i in range(28):
        u = 292 + 8.5 * i
        L = 44 * math.sin(math.pi * min(1., .36 + i * .024)) ** .9 * (1 - i / 33) + 7 if i > 1 else (30, 38)[i]
        y = spine(u)
        pts, rr = [], []
        for j in range(13):
            t = j / 12
            pts.append((u + (9 * math.sin(math.pi * t * .85) + 5 * t) * L / 48, y + L * t, .24 + .30 * math.sin(math.pi * min(1., t * 1.05)) * L / 50))
            rr.append((.052 + .022 * math.sin(math.pi * t)) * (1 - i * .013))
        line[i] = pts
        if i == 8:                                                                # the ninth is broken
            g.tube([P(*p) for p in pts[:7]], rr[:7], B, 8)
            g.tube([P(p[0] + 2.2, p[1] + 1.5, p[2]) for p in pts[6:]], rr[6:], B, 8)
        else:
            g.tube([P(*p) for p in pts], rr, (B, B2)[i % 2], 8)
        if mood == 'deep' and i % 2 == 0:
            dice(g, [P(p[0], p[1] + 1.5, p[2] + .03) for p in pts[4:]], r, .05, 3, beard=True)
    g.build()
    for i, t in enumerate(RIBS):                                                  # a brass tag on every rib
        p = line[i][3 if i < 19 else 2]
        L = line[i][-1][1] - line[i][0][1]
        y = line[i][0][1] + (min(L * .30, 11) if i % 2 else min(L * .62, 19)) + 2
        x, d, z = P(p[0] + (0 if i % 2 else 2.0), y, line[i][5][2] + .12)
        geo.card(tag(t, '#d8a850' if mood != 'deep' else '#c8b48a'), x, z, X(8.4), .205, d, rot=r.uniform(-.07, .07), rough=.4, glow=.10, name='rib tag solid sharp')
    # ---- splint: a carpenter's rule, a bandage, and the knot is a bow
    g, p = G('splint'), [P(q_[0], q_[1], q_[2] + .10) for q_ in line[8]]
    a, b = p[3], p[10]
    vx, vz = b[0] - a[0], b[2] - a[2]
    l = math.hypot(vx, vz)
    nx, nz = -vz / l * .055, vx / l * .055
    dd = min(a[1], b[1]) - .03
    g.slab([(a[0] - nx, a[2] - nz), (b[0] - nx, b[2] - nz), (b[0] + nx, b[2] + nz), (a[0] + nx, a[2] + nz)][::-1], dd - .03, dd, flat('#e8c048', .5))
    for j in range(1, 12):
        c = (a[0] + vx * j / 12, a[2] + vz * j / 12)
        g.rod((c[0] - nx * .8, dd - .034, c[1] - nz * .8), (c[0] + nx * (.7 if j % 3 == 0 else 0), dd - .034, c[1] + nz * (.7 if j % 3 == 0 else 0)), .006, flat('#3a2418'), 4)
    for t in (.30, .52, .76):
        c = (a[0] + vx * t, a[2] + vz * t)
        for e in (-.05, 0, .05):
            g.rod((c[0] - .12, dd - .02, c[1] + e - .02), (c[0] + .12, dd - .02, c[1] + e + .03), .032, cloth('#f0e6d2'), 7)
    cx, cz = a[0] + vx * .52, a[2] + vz * .52
    for sg in (-1, 1):                                                            # the bow
        g.sheet(lambda q_, v: (cx + sg * (.03 + .19 * math.sin(math.pi * q_) ** .6 * (.4 + .6 * q_)), dd - .09 - .03 * math.sin(q_ * 6), cz + (v - .5) * (.05 + .15 * math.sin(math.pi * q_ * .8)) + .03), 8, 2, cloth('#f8f0e0'))
        g.tube([(cx, dd - .09, cz), (cx + sg * .09, dd - .10, cz - .13), (cx + sg * .11, dd - .09, cz - .24)], .018, cloth('#f8f0e0'), 5)
    g.ball(cx, dd - .10, cz + .02, .04, cloth('#f0e6d2'), 8)
    g.build()
    # ---- the hand
    g = G('hand of five fingers')
    g.tube([P(286, 134, .34), P(292, 143, .44), P(299, 150, .48)], [.085, .060, .080], B, 9)
    for e in (0, 5):
        g.tube([P(299 + e * .4, 150 + e * .5, .48), P(310 + e * .6, 154 + e * .7, .50)], [.050, .042], B2, 7)
    for f_ in range(5):
        t = math.radians(-14 + f_ * 17)
        u, y = 313 + f_ * .4, 153.5 + f_ * 2.0
        for j in range((3, 5, 5, 4, 3)[f_]):
            l = (7.4, 6.6, 5.6, 4.6, 3.6)[j]
            u2, y2 = u + l * math.cos(t), y + l * math.sin(t) * .95
            g.tube([P(u, y, .50), P((u + u2) / 2, (y + y2) / 2, .50), P(u2, y2, .50)], [.040 - j * .004, .024, .036 - j * .004], (B, B2)[j % 2], 7)
            u, y, t = u2 + 1.1 * math.cos(t), y2 + 1.1 * math.sin(t), t + .05
    g.build()
    # ---- the skull: long as a rowing boat
    g = G('skull')

    def loft(pts, m, n=16):
        """fat curve: (u, y, proud, half width along the picture's depth, half height)"""
        c = [P(*q_[:3]) for q_ in pts]
        rows = []
        for i, q_ in enumerate(pts):
            a_, b_ = c[max(0, i - 1)], c[min(len(c) - 1, i + 1)]
            tx, tz = b_[0] - a_[0], b_[2] - a_[2]
            l_ = math.hypot(tx, tz) or 1
            rows.append([(c[i][0] - tz / l_ * q_[4] * math.sin(w_), c[i][1] - q_[3] * math.cos(w_), c[i][2] + tx / l_ * q_[4] * math.sin(w_)) for w_ in (k_ * 2 * math.pi / n for k_ in range(n + 1))])
        N = len(pts) - 1
        g.sheet(lambda a_, v: rows[round(v * N)][round(a_ * n)], n, N, m)
    import numpy as np

    def smooth(keys, n=22):
        a_ = np.array(keys, float)
        t = np.linspace(0, 1, len(a_))
        out = []
        for s_ in np.linspace(0, 1, n):
            i = min(len(a_) - 2, int(s_ * (len(a_) - 1)))
            q_ = s_ * (len(a_) - 1) - i
            p0, p1, p2, p3 = a_[max(0, i - 1)], a_[i], a_[i + 1], a_[min(len(a_) - 1, i + 2)]
            out.append(tuple(.5 * (2 * p1 + (p2 - p0) * q_ + (2 * p0 - 5 * p1 + 4 * p2 - p3) * q_ ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * q_ ** 3)))
        out[0], out[-1] = tuple(a_[0]), tuple(a_[-1])
        return out
    loft(smooth([(274, 124, .30, .02, .02), (270, 121, .34, .26, .34), (259, 117, .38, .38, .56), (246, 117, .40, .36, .52), (233, 121, .40, .28, .37), (219, 128, .38, .22, .27), (205, 137, .34, .17, .19), (194, 146, .30, .10, .11), (191, 149, .28, .01, .01)]), B)
    loft(smooth([(268, 131, .50, .02, .02), (264, 139, .52, .12, .16), (252, 151, .52, .13, .19), (236, 160, .50, .12, .17), (219, 164, .46, .11, .14), (203, 161, .42, .09, .11), (193, 155, .38, .01, .01)]), B2)
    g.tube([P(252, 128, .66), P(258, 133, .74), P(266, 134, .64)], [.06, .05, .08], B, 9)                  # cheek bone
    x, d, z = P(243, 124, .80)                                                    # the eye that is not there
    g.lathe([(0, .16), (.14, .10), (.205, .0), (.215, -.02), (.245, -.02), (.275, .10)], x, d, z, B2, 22, 'y')
    g.lathe([(0, .02), (.19, .02)], x, d, z, flat('#3a2418' if mood == 'dry' else '#14181c' if mood == 'wet' else '#38405c', .9), 20, 'y')
    for i in range(9):                                                            # teeth, small and honest
        t = i / 8
        u, y = 200 + 42 * t, 157.5 + 2.4 * math.sin(math.pi * t) - 3.0 * t ** 3
        a_ = P(u, y, .60)
        g.lathe([(.034, 0), (.030, .06), (.010, .13), (0, .14)], a_[0], a_[1], a_[2], bone(mood, .12), 7)
    for u, y in ((214, 130), (223, 126), (207, 135)):
        x, d, z = P(u, y, .60)
        g.lathe([(0, .0), (.022, 0)], x, d - .02, z, Bd, 7, 'y')
    if mood == 'deep':
        dice(g, [P(u, 162 + 3 * math.sin((u - 200) * .05), .58) for u in range(202, 250, 4)], r, .06, 5, beard=True)
        dice(g, [P(u, 125 + (232 - u) * .55, .60) for u in range(208, 232, 5)], r, .05, 2)
    g.build()
    # ---- S2 a pair of spectacles, one wire hooked where an ear might be. The glass is clean
    g, m = G('spectacles sharp'), metal('#e8c878', .2, 0, 0, .7)
    D0 = P(243, 124, .98)[1]
    C = lambda u, y: (X(V(u)), D0, Z(y, D0))
    for u, y, a_ in ((243, 124, .235), (225.5, 126, .215)):
        c = C(u, y)
        g.tube([(c[0] + a_ * math.cos(t), D0, c[2] + a_ * math.sin(t)) for t in (j * math.pi / 14 for j in range(29))], .020, m, 6, False)
        for e, l in ((-.05, .15), (.04, .09)):                                    # the shine on it
            g.rod((c[0] + e - l * .5, D0 + .01, c[2] - l * .7 + .03), (c[0] + e + l * .5, D0 + .01, c[2] + l * .7 + .03), .010, emit('#fff8e8', .7, .9), 5)
    a_, b_ = C(236.6, 123), C(231.5, 124.6)
    g.tube([a_, ((a_[0] + b_[0]) / 2, D0, a_[2] + .07), b_], .020, m, 6)
    a_ = C(249.6, 122.5)
    e_ = [P(258, 117.5, .84), P(266, 115, .72), P(271, 118, .60), P(271, 123, .56)]
    g.tube([a_] + e_, .020, m, 6)
    g.build()
    if mood == 'deep':                                                            # a starfish on the forehead
        g = G('starfish')
        x, d, z = P(257, 105.5, .74)
        for i in range(5):
            t = math.pi / 2 + i * math.tau / 5 + .2
            g.tube([(x, d, z), (x + .13 * math.cos(t), d - .01, z + .13 * math.sin(t)), (x + .23 * math.cos(t + .15), d + .03, z + .23 * math.sin(t + .15))], [.065, .048, .012], flat('#e8703c', .7), 7)
        g.build()
    # ---- the edge, set in brass as if somebody had framed it
    edge(K, T, h, br, .055, IN + .1, iron_(mood, 'flange'), 'brass frame', .09)
    return P


def dice(g, pts, r, size=.05, n=3, beard=False):
    """salt: small cubes, all edges parallel; beard = they hang down in strings"""
    m = flat('#f0eef0', .5)
    for x, d, z in pts:
        for k in range(r.randint(1, n)):
            a = size * r.uniform(.5, 1.1) * (1 - k * .12)
            q, w = x + r.uniform(-.04, .04), z - (k * size * 1.5 if beard else -r.uniform(0, .05))
            g.box(q - a / 2, q + a / 2, d - a, d, w - a * (1.4 if beard else .5), w + a / 2, m)


# ================================================================================================= the shield of 1937
JACKETS = ('#8a5a34', '#5e4430', '#a8763e', '#6e5a42', '#93683a', '#4e3a30', '#b08a58', '#7a4a30', '#64503a', '#9a7a50', '#84502e', '#564436')


def jacket(g, x, d, z, c, l=.98, w=.36, open_=False, r=None):
    """a working jacket on its hook, z = its collar: back, front, two sleeves that keep the bend of an elbow"""
    r = r or random.Random(1)
    a, b, dk = cloth(c), cloth(shade(c, -.12)), flat(shade(c, -.3), .9)

    def body(q, v):
        e = (q - .5) * 2
        sh = min(1., .45 + v * 5.) if v < .11 else 1.
        return x + e * w * .5 * sh * (1 + .12 * v), d - .10 * math.sqrt(max(0, 1 - e * e)) * sh - .018 * math.sin(e * 9 + z) * v, z - l * v - .05 * abs(e) * (v < .1)
    g.sheet(body, 14, 10, a)
    for s_ in (-1, 1):
        k = r.uniform(-.03, .05)
        g.tube([(x + s_ * w * .40, d - .03, z - .08), (x + s_ * (w * .58 + k * .5), d - .06, z - l * .40), (x + s_ * (w * .54 + k), d - .09, z - l * .74)], [.066, .064, .056], b, 8)
        g.slab([(x + s_ * .015, z - .02), (x + s_ * .11, z - .02), (x + s_ * .03, z - .20)][::s_], d - .125, d - .105, b)
        g.box(x + s_ * .10 - .05, x + s_ * .10 + .05, d - .118, d - .10, z - l * .72, z - l * .56, b)
    g.rod((x, d - .112, z - .20), (x, d - .118, z - l * .97), .008, dk, 4)
    for k in range(3):
        g.ball(x + .02, d - .122, z - .30 - k * l * .19, .014, flat('#d8b878', .4), 6)
    g.box(x - .055, x + .055, d - .05, d, z - .03, z + .05, b)


@ul.drawn
def togo(w=520, h=130):
    """left what was still to do, right what somebody wrote three days later"""
    p = ul.Pen(w, h, (0, 0, 0, 0))
    c = '#f0e8d4'
    p.text('6 FT', 'PermanentMarker', 58, 104, 36, c, 190)
    p.text('TO GO', 'PermanentMarker', 58, 104, 92, c, 196)
    p.line([(4, 112), (206, 14)], c, 3)
    p.text('DONE', 'PermanentMarker', 68, 412, 52, c, 200)
    for k in range(3):
        p.line([(316 + k * 8, 94 + k * 12), (420, 90 + k * 12), (506 - k * 12, 95 + k * 11)], c, 5)
    return p.done()


@ul.drawn
def when(w=150, h=250):
    """what they had arranged for the week after"""
    p = ul.Pen(w, h, '#e8dcbc')
    p.text('WHEN?', 'PermanentMarker', 44, w / 2, 34, '#2a3a5a', w * .8)
    for k, t in enumerate(('KELLY WED.', 'REED THU.', 'DOYLE FRI.')):
        p.text(t, 'PermanentMarker', 34, w / 2, 92 + k * 52, '#3a2a28', w * .82)
    p.arc(w / 2, 196, 68, 25, 0, 360, '#c8302c', 5)
    return p.done()


def shield(K, u=1040, y=122, r=88, mood='dry', T=None):
    """the machine that dug the bore, left where it arrived: steel ring, twelve jacks like the hours of a clock, a cross deck, twelve hooks with twelve jackets"""
    T, x, R0, d0 = T or Tube(), X(u), X(r), -.02
    zc, q = Z(y, d0), random.Random(6)
    c = dict(dry='#55625c', wet='#2c403e', deep='#8c98a4')[mood]
    st, s2, s3 = (paint(a, .45 if mood != 'wet' else .2, .6, .7, under=b) for a, b in ((c, '#8a5a38'), (shade(c, -.10), '#7a4c30'), (shade(c, .10), '#8a5a38')))
    dark, ch, br = flat('#1c1a18' if mood != 'deep' else '#343c50', .9), metal('#c0c4c0', .28, .25, .3), _brass(mood)
    g = G('shield')
    n, E = 72, lambda t, k: (x + k * math.cos(t), zc + k * math.sin(t))
    for i in range(n):                                                            # its skin, a metre long: the upper side catches the light
        a, b = i * math.tau / n, (i + 1) * math.tau / n
        A, B = E(a, R0), E(b, R0)
        if min(A[1], B[1]) > -.05:
            g.poly([(A[0], d0, A[1]), (B[0], d0, B[1]), (B[0], 1.3, B[1]), (A[0], 1.3, A[1])][::-1], s2, True)
    g.ring(x, 0, zc, R0 * .905, R0, d0, d0 + .5, st, 72)
    g.ring(x, 0, zc, R0 * .955, R0 * 1.012, d0 - .05, d0, s3, 72)                  # the cutting edge
    g.ring(x, 0, zc, R0 * .76, R0 * .905, d0 + .16, d0 + .5, s2, 72)
    g.ring(x, 0, zc, R0 * .745, R0 * .765, d0 + .10, d0 + .2, s3, 72)
    ul.rivets(g, [(E(k * math.tau / 60, R0 * .93)[0], d0, E(k * math.tau / 60, R0 * .93)[1]) for k in range(60)], .024, st, 6)
    g.lathe([(0, 0), (R0 * .78, 0)], x, d0 + .56, zc, s2, 60, 'y')                 # bulkhead
    for k in range(12):                                                           # twelve jacks
        t = k * math.tau / 12
        a = E(t, R0 * .832)
        g.lathe([(.205, .16), (.215, .02), (.20, 0), (.165, -.01), (.165, .06), (0, .06)], a[0], d0, a[1], s3, 20, 'y')
        g.lathe([(0, -.05), (.11, -.05), (.125, -.03), (.125, .06)], a[0], d0, a[1], ch, 18, 'y')
        g.lathe([(0, -.075), (.04, -.07), (.045, -.05)], a[0], d0, a[1], br, 10, 'y')
    dz = lambda l: Z(l, d0)
    hw = lambda l: math.sqrt(max(.01, (R0 * .75) ** 2 - (dz(l) - zc) ** 2))
    for l, t in ((91, .16), (155, .14)):                                          # the decks
        g.box(x - hw(l), x + hw(l), d0 + .05, d0 + .55, dz(l) - t / 2, dz(l) + t / 2, st, top=wood('#8a6a48', .6, .7, .8))
        ul.rivets(g, [(x - hw(l) + .12 + k * (2 * hw(l) - .24) / 16, d0 + .05, dz(l)) for k in range(17)], .020, st, 6)
    # breasting boards below, clay in their joints
    W_ = [wood(a, .6, .7, .8) for a in (('#8a6844', '#7a5a3a', '#96744c') if mood != 'deep' else ('#a09c94', '#8c8a88', '#b0aca4'))]
    b = -hw(170)
    while b < hw(170) - .1:
        e = min(b + q.uniform(.22, .34), hw(170))
        lo = zc - math.sqrt(max(.02, (R0 * .75) ** 2 - max(abs(b), abs(e)) ** 2))
        if dz(157) - lo > .15:
            g.box(x + b, x + e - .018, d0 + .40, d0 + .5, lo, dz(157), q.choice(W_))
        b = e
    # hooks and jackets
    g.box(x - hw(97) + .06, x + hw(97) - .06, d0 + .20, d0 + .26, dz(98.5), dz(95.5), wood('#9a7448', .6))
    g.build()
    g = G('jackets')
    for i in range(12):
        a, z = X(u - 62.7 + 11.4 * i), dz(98)
        d = d0 + (.20 if i % 2 else .13)
        g.tube([(a, d0 + .20, z + .02), (a, d - .07, z), (a, d - .08, z + .05)], .013, br, 6)
        jacket(g, a, d, z - .02, JACKETS[i] if mood == 'dry' else shade(JACKETS[i], -.12 if mood == 'wet' else .10), (1.02, .90, 1.24, .96, 1.10, .88, 1.34, .98, .92, 1.16, 1.00, 1.06)[i], .34, r=q)
        if mood == 'deep':
            dice(g, [(a + e, d - .08, z - .05 - abs(e) * .3) for e in (-.13, -.07, 0, .06, .12)], q, .055, 2)
    a, z, d = X(u - 62.7 + 11.4 * 10) + .19, dz(98) - .80, d0 - .06                 # S7 a child's mitten, pinned to the eleventh sleeve
    m = cloth('#d84a38')
    g.ball(a, d, z, .062, m, 10, rz=.085)
    g.ball(a - .062, d, z + .015, .026, m, 7, rz=.045)
    g.box(a - .05, a + .05, d - .05, d + .03, z + .06, z + .11, cloth('#f0e6d0'))
    g.rod((a - .03, d - .06, z + .10), (a + .03, d - .06, z + .13), .008, ch, 4)
    g.build()
    geo.card(togo(), X(u), dz(79), X(70), 18 / 26.63, d0 + .50, fade=.0, glow=.12, name='chalk sharp')
    d = d0 - .03
    geo.card(when(), X(990), Z(171, d), X(19), 30 / 26.63, d, rot=-.05, name='list solid sharp')
    return T
