"""Uptown, out of doors: everything the rich quarter is made of. Works best with district 'uptown' (blue hour, late).

What is rich is perfect once and then repeated; what lives came in by the back door. A room is put together like this:

    street(K, cut=780)                      # pavement of Velvet Street: worn at the left of x 780, spotless at the right
    brick_row(K, 60, 760)                   # Nos. 2, 4, 6 and 8, each a hundred years of somebody's ideas
    white_house(K, 1060, 1560)              # one house six times: forty windows that go off and on in the same second
    odette(K, 960, 1060); brass_line(K, 780, 1560, around=(975, 1045)); station(K, 1560, 1760)

    ground(K, wet=1.)                       # black granite under a skin of water: mirrors what stands behind it, sky and city included
    edge(K, 0, 1920)                        # the glass rail at the edge of the hill; behind it only sky and the layers city_below and cloud

x and y are screen units, sizes in metres are named so. K.mood == 'late' puts out by itself what is out at that hour (fountain, slots, half the
tower); every such function also takes on=True or False. Solid things of the game (columns, bench FOR DISPLAY, tall planters, sign of the pond, the
marker PROPERTY LINE) are props of rooms.json and stand there by themselves: column_ and bay_trees here are for places without a prop."""
import math
import random

from PIL import Image, ImageDraw

from district import uptown
from scn import core, geo, post
from scn.all import *
from scn.shade import Sh, cached
from . import art2d, skyport as sp, street as st
from .arch import *
from .arch import R, pottery

FIRM, CAPS, HAND, DECO, FINE = 'Barlow-SemiBold.ttf', 'BebasNeue-Regular.ttf', 'PermanentMarker-Regular.ttf', 'PoiretOne-Regular.ttf', 'AbrilFatface-Regular.ttf'
PLUM, VELVET, COLD, KITCHEN = '#5c2348', '#7a2446', '#dce8ff', '#ffc890'


# ================================================================================================= materials
def white(c='#dde0e8', blocks=None):
    """white stone without one stain; blocks=(w, h) draws joints"""
    return stone(c, .55, .10, .12, False, .03, blocks)


def black(c='#1c1c26', gloss=.10):
    """polished black granite"""
    return stone(c, gloss, .05, .5, False, .02)


def gilt():
    """brass that keeps its colour at night"""
    return _inlay()


def tin(c='#c2c8d2'):
    """brushed steel, the metal of the Greyline company"""
    return metal(c, .28, 0., .05, 1., True)


@cached
def wetstone(c='#14151e', w=1.6, d=4.6, wet=1., vary=.10):
    """big stone slabs w x d metres under a film of water. wet 0 = dry and dull, 1 = black mirror"""
    s = Sh('wetstone')
    uv, base = s.uv(), lin(c)
    r, j = s.bricks(uv, w, d, .010, .5, .2)
    n, f = s.noise(uv, .55, 4, .55), s.noise(uv, 38., 2, .8)
    col = s.mix(r, [q * (1 - vary) for q in base], [q * (1 + vary) for q in base])
    col = s.mix(.22, col, s.times(col, s.mix(f, (.5,) * 3, (1.6,) * 3)))
    col = s.mix(s.mul(j, .7), col, [q * .35 for q in base])
    film = s.smooth(n, .60 - .30 * wet, .44 - .30 * wet)                                   # 0 = under water, 1 = only damp
    rough = s.mixf(film, .62 - .57 * wet, .72 - .48 * wet)
    away = s.smooth(s.xyz(s.pos())[1], -2.5, -14.)                                         # the picture in it melts towards the viewer
    rough = s.add(rough, s.mul(away, .13 * wet))
    ripple = s.noise(s.vec(s.mul(s.xyz(uv)[0], 1.), s.mul(s.xyz(uv)[1], .4)), 5., 2)
    return s.pbr(col, rough, spec=.30 + .06 * wet, normal=s.bump(s.sub(s.mul(ripple, .25), s.mul(j, .5)), .035, .012))


@cached
def _inlay():
    """brass in the pavement: keeps its colour whatever it mirrors"""
    s = Sh('inlay')
    n = s.noise(s.uv(), 2.2, 3)
    return s.pbr(s.mix(n, lin('#e0a03c'), lin('#ffd884')), .28, .45, emit=lin('#e8a848'), estr=.16, spec=.7)


def bulb(x, y, z, power, color, size=.1):
    """a lamp nobody sees, not even in wet stone"""
    o = light('POINT', (x, y, z), power, color, size)
    o.visible_glossy = False
    return o


def _late(K):
    return getattr(K, 'mood', None) == 'late'


def _t(t, x, z, h, c='#2a2430', y=-.02, font=CAPS, width=None, e=None, ext=.004, name='t sharp'):
    return geo.text(t, x, z, h, emit(c, *e) if e else flat(c, .5), font, y=y, ext=ext, bev=0, name=name, width=width)


def _plate(g, x, z, w, h, t, y=-.02, c='#3a2414', m=None, font=CAPS, k=.62):
    """little plate with one or more lines (t has line breaks)"""
    g.box(x - w / 2, x + w / 2, y - .012, y, z - h / 2, z + h / 2, m or gilt())
    rows = t.split('\n')
    for i, q in enumerate(rows):
        _t(q, x, z + h * (.5 - (i + .5) / len(rows)), h / len(rows) * k, c, y - .013, font, width=min(w * .88, len(q) * h / len(rows) * k * .46), ext=.001)


def _ribbon(g, pts, sx, sy, z, mat):
    """band on the ground along pts = [(u, y) on screen]; sx, sy = half its width in units across and along the picture"""
    n, L, Q = len(pts), [], []
    for i, (u, y) in enumerate(pts):
        (a, b), (c, d) = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        l = math.hypot(c - a, d - b) or 1.
        nx, ny = -(d - b) / l, (c - a) / l
        L.append((X(u + nx * sx), D(y + ny * sy)))
        Q.append((X(u - nx * sx), D(y - ny * sy)))
    for i in range(n - 1):
        p = [L[i], L[i + 1], Q[i + 1], Q[i]]
        a = sum(p[k][0] * p[(k + 1) % 4][1] - p[(k + 1) % 4][0] * p[k][1] for k in range(4))
        g.poly([(x, y, z) for x, y in (p if a > 0 else p[::-1])], mat)


def _round(pts, r=4., n=5):
    """the same way with round corners"""
    out = [pts[0]]
    for (a, b), (c, d), (e, f) in zip(pts, pts[1:], pts[2:]):
        l1, l2 = math.hypot(a - c, b - d), math.hypot(e - c, f - d)
        q1, q2 = min(r, l1 * .45) / l1, min(r, l2 * .45) / l2
        p0, p2 = (c + (a - c) * q1, d + (b - d) * q1), (c + (e - c) * q2, d + (f - d) * q2)
        for i in range(n + 1):
            t = i / n
            out.append(tuple((1 - t) ** 2 * p0[k] + 2 * t * (1 - t) * (c, d)[k] + t * t * p2[k] for k in (0, 1)))
    return out + [pts[-1]]


# ================================================================================================= Velvet Street: the ground
def street(K, cut=780, kerb=st.KERB, road='#3c4054', u0=None, u1=None):
    """pavement and wet road of Velvet Street. Left of x `cut` old worn slabs, right of it pale stone nobody has ever dropped anything on.
    cut=None = all pale; cut beyond the room = all old"""
    a, b = st.ends(K)
    a, b = a if u0 is None else u0, b if u1 is None else u1
    c = a if cut is None else min(max(cut, a), b)
    if c > a:
        st.pavement(K, a, c, pave=slabs('#7d7480', wet=.55, grime=.7), road=asphalt(road, wet=.58, crack=.5), kerb=stone('#8d8890', speck=.35, blocks=(1.3, .5)), y=kerb, lowpave=slabs('#5e5868', wet=.5))
    if c < b:
        st.pavement(K, c, b, pave=wetstone('#8f96a8', 1.7, 3.5, .55, .05), road=asphalt(road, wet=.52, crack=0.), kerb=white('#c4cad6', (1.8, .6)), y=kerb, lowpave=wetstone('#70788c', 1.7, 3.5, .55, .05))
    K.puddle(0, 252, K.W, 92, .13)


def brass_line(K, u0=780, u1=1560, y=221.5, kerb=st.KERB, around=(975, 1045), out=233., gone=False, words=(850,)):
    """the PROPERTY LINE: a strip of brass comes up from the kerb at u0, turns and runs ruler-straight along the houses to u1, except that it walks
    politely round one stoop (around = x0, x1; out = how far it steps aside). gone=True leaves only its groove. words = x where its name is inlaid"""
    w = 1.35
    pts = [(u0, kerb - 1), (u0, y)]
    if around:
        a, b = around
        pts += [(a, y), (a, out), (b, out), (b, y)]
    pts = _round(pts + [(u1, y)], 5.)
    g = G('brassline noink')
    gm = flat('#2a2836', .8)
    _ribbon(g, pts, w + .5, w + .15, .0035, gm)
    if not gone:
        m = _inlay()
        _ribbon(g, pts, w, w * .72, .010, m)
        u = u0 + 16
        while u < u1 - 6:                                     # one screw every 40 cm, all slots level
            if not around or not around[0] - 8 < u < around[1] + 8:
                g.quadz(X(u - .35), X(u + .35), D(y + .3), D(y - .3), .0125, flat('#6a4418', .5))
            u += 22
        for u in words:
            st.words(K, 'PROPERTY LINE', u, y + 5.6, 62, 5.2, '#f0bc58', z=.002)
        K.glow(u0 + 4, 234, 16, '#ffc868', .07)
    g.build()


def hopscotch(K, u0=640, y=232., cut=776, through=False, c='#e8e4f0'):
    """a hopscotch in chalk that runs to the right and stops at x `cut` as if cut with a knife; through=True lets it go on across (velvet4)"""
    g, m = G('chalk noink flat'), st.line_paint(c, .30)
    end, L, H = 1e9 if through else cut - 1.5, 22., 11.
    skew = lambda u, yy: u + (y - yy) * .28

    def seg(a, b, w=.55):                                     # a line on the ground, cut at the property line
        (p, q), (r, s_) = a, b
        if min(p, r) >= end:
            return
        if max(p, r) > end:
            t = (end - p) / (r - p)
            (r, s_) = (end, q + (s_ - q) * t)
        _ribbon(g, [(p, q), (r, s_)], w, w * .62, .004, m)
    u, n = u0, 1
    for k in (1, 1, 2, 1, 2, 1):
        h = H if k == 2 else H * .62
        ya, yb = y - h / 2, y + h / 2
        for p in (((skew(u, ya), ya), (skew(u + L, ya), ya)), ((skew(u, yb), yb), (skew(u + L, yb), yb)), ((skew(u, ya), ya), (skew(u, yb), yb)), ((skew(u + L, ya), ya), (skew(u + L, yb), yb))):
            seg(*p)
        if k == 2:
            seg((skew(u, y), y), (skew(u + L, y), y))
        for i in range(k):
            cy = y if k == 1 else y - h / 4 + i * h / 2
            if u + L * .5 + 5 < end:
                st.words(K, str(n), skew(u + L / 2, cy), cy, 5, 5., c, z=.002)
            n += 1
        u += L
    if u + 14 < end:
        st.words(K, 'HOME', u + 16, y, 22, 8, c, z=.002)
    g.build()


# ================================================================================================= brick houses that grew
OLD = {2: dict(a='#9c4c3c', b='#7c3a34', top=58, door='#2f6a58', at=.80, frames=('#e8dcc0', '#c84a3a', '#e8dcc0'), extra='bay'),
       4: dict(a='#b8865a', b='#9a6c48', top=74, door='#2c5a8a', at=.20, frames=('#3a7a86', '#e8b04a', '#e8dcc0'), extra='dormer'),
       6: dict(a='#8a5048', b='#6c3c3c', top=48, door='#d09a34', at=.80, frames=('#e8dcc0', '#6a8a5a', '#8a5a8a'), extra='radio'),
       8: dict(a='#a4604c', b='#844a40', top=66, door='#a83434', at=.22, frames=('#e08a5a', '#e8dcc0', '#4a7a9a'), extra='pigeons')}
LIGHTS = ('#ffb45c', '#ffd08a', '#ff9a6a', '#ffe0a0', '#8ab8ff', '#ff8ab0')


def brick_house(K, u0, u1, no=2, lit=.6, **o):
    """one of the warm houses: no = 2, 4, 6 or 8 (each has its own bricks, door, window colours and habit); other options overwrite OLD[no].
    No. 2 has a bay window with a tailor's dummy, No. 4 a dormer somebody built himself, No. 6 the radio in the window, No. 8 pigeons"""
    p, r = dict(OLD[no], **o), random.Random(no * 7 + 1)
    w, top = u1 - u0, p['top']
    f = Face(u0, u1, top, brick(p['a'], p['b'], grime=.65), trim=stone(('#cdbda4', '#d8ccb8', '#b8a890', '#c8b49a')[no // 2 - 1]), frame=p['frames'][0], name=f'no{no}')
    du = u0 + w * p['at']
    f.stoop(du, w=1.45, rise=.54, n=3, run=.13, land=.12, color=p['door'], h=2.02, number=no, style='panel', glow=('#ffc070', '#ffb060')[no % 4 // 2], frame=p['frames'][1] if no != 6 else None)
    f.plinth(.36)
    n = max(2, round((w - 12) / 42))
    us = [u0 + 6 + (w - 12) * (i + .5) / n for i in range(n)]
    lo = [u for u in us if abs(u - du) > 27]
    fills = {2: ('lamp', 'plant', 'shelf', 'curtain'), 4: ('blind', 'cat', 'lamp', 'plant'), 6: ('plant', 'lamp', 'nets', 'shelf'), 8: ('curtain', 'fan', 'lamp', 'candles')}[no]
    cl = ('#a8483c', '#4a6a8a', '#c89a50', '#7a4a6a', '#5a7a5a', '#d8785a')
    k = 0
    for u in lo:
        if p['extra'] == 'bay' and u == lo[0]:                # a bay window with the tailor's dummy
            x, z0, z1, m, tr = X(u), .62, 2.42, paint('#e8dcc0', .5, .3, .4), f.trim
            f.holes.append((x - .60, x + .60, z0, z1))
            g = f.g
            g.slab([(x - .78, z0 - .16), (x + .78, z0 - .16), (x + .78, z0), (x - .78, z0)], -.42, .02, tr)
            g.box(x - .74, x + .74, -.40, .02, 0, z0 - .16, f.mat)
            g.prism([(-.48, z1), (-.48, z1 + .07), (.02, z1 + .36), (.02, z1)][::-1], x - .84, x + .84, metal('#5a7a78', .5, .2, .4))
            for a in (-.74, -.27, .23, .70):
                g.box(x + a, x + a + .045, -.40, -.35, z0, z1, m)
            for z in (z0, z1 - .06, z0 + (z1 - z0) * .66):
                g.box(x - .74, x + .74, -.395, -.355, z, z + .045, m)
            g.quad(x - .72, x + .72, z0, z1, -.37, glass(refl=.06, dirt=.05))
            g.box(x - .74, x + .74, -.35, 1.2, z0 - .02, z0, wood('#8a5a3a'))
            g.quad(x - .9, x + .9, z0 - .4, z1 + .1, 1.2, roomwall('#d89a68', '#ffb45c', 1.9, z0, z1))
            g.lathe([(0, 0), (.13, .0), (.03, .03), (.02, .34)], x - .3, .05, z0, wood('#5a3a28'), 12)
            g.lathe([(.05, .30), (.13, .40), (.12, .52), (.17, .70), (.19, .86), (.12, 1.0), (.045, 1.05), (.045, 1.12), (0, 1.13)], x - .3, .05, z0, cloth('#3a5a8a'), 18)
            g.tube([(x - .42, -.07, z0 + .98), (x - .34, -.13, z0 + .72), (x - .27, -.14, z0 + .52)], .011, flat('#f0d040'), 5)        # his tape
            for i in range(4):
                g.box(x + .1, x + .55, -.2, .1, z0 + i * .08, z0 + i * .08 + .07, cloth(cl[i + 1]))
            bulb(x + .2, -.05, z1 - .2, 34, '#ffbe78', .12)
            geo.card(art2d.label('HEMS WHILE|YOU WAIT'.replace('|', ' '), '#f4ead0', '#7a2a30'), x + .42, z0 + 1.42, .46, .17, y=-.40, name='card sharp')
            continue
        fl = fills[k % 4]
        f.win(u, 146, 19, 36, lit=r.random() < lit + .25, fill=fl, color=LIGHTS[(k * 2 + no) % 6], cloth_=cl[(k + no) % 6], frame=p['frames'][(k + 1) % 3], power=46)
        if p['extra'] == 'radio' and u == lo[-1]:             # No. 6: a radio on the sill talks to the whole street
            x, z = X(u), f.z(182)
            g = f.g
            g.box(x - .24, x + .24, -.16, .02, z + .02, z + .30, wood('#8a4a2a'))
            g.box(x - .20, x + .06, -.17, -.155, z + .06, z + .26, cloth('#d8b878', '#b89858', .02))
            g.lathe([(.055, 0), (.055, .02), (0, .02)], x + .14, -.16, z + .18, emit('#ffd880', 2.4, 1.8), 14, 'y')
            g.tube([(x + .2, -.06, z + .30), (x + .34, -.06, z + .78)], .006, chrome(), 4)
            K.glow(u, 180, 14, '#ffc070', .12)
        elif k % 2 == 0:
            f.planter(u, 183, .66)
        k += 1
    for i, u in enumerate(us):                                # upper floor: no two windows alike
        f.win(u, max(top + 16, 80), 17 + 3 * (i % 2), 31, lit=r.random() < lit, fill=fills[(i + 2) % 4], color=LIGHTS[(i + no) % 6], cloth_=cl[(i * 2 + no) % 6], frame=p['frames'][i % 3],
              head=('stone', 'soldier', 'hood', 'stone')[no // 2 - 1], power=40)
    f.cornice(h=.36, proj=.28, teeth=no in (2, 6), brackets=0 if no in (2, 6) else 5)
    f.pipe(u1 - 5 if p['at'] < .5 else u0 + 5)
    f.lamp(du + (18 if p['at'] < .5 else -18), 150, 'lantern', power=26)
    f.roof(1.8)
    f.done()
    g = G('roofthings')
    chimney(g, u0 + w * (.75 if p['at'] < .5 else .2), top, mat=f.mat, pots=2 + no % 3, smoke=no == 4)
    if p['extra'] == 'dormer':
        x, z = X(u0 + w * .42), f.z(top)
        g.slab([(x - .7, z), (x + .7, z), (x + .7, z + .62), (x, z + 1.1), (x - .7, z + .62)], .5, 1.6, wood('#7a9a96', along='x'))
        for sd in (-1, 1):
            g.slab([(x + sd * .82, z + .52), (x + sd * .82, z + .60), (x, z + 1.18), (x, z + 1.10)][::sd], .40, 1.7, tar())
        g.quad(x - .3, x + .3, z + .16, z + .66, .49, emit('#ffc878', 1.8, 1.4))
        g.box(x - .015, x + .015, .46, .48, z + .16, z + .66, paint('#e8dcc0'))
        g.box(x - .36, x + .36, .45, .48, z + .10, z + .16, paint('#e8dcc0'))
    if p['extra'] == 'radio':
        aerial(g, u0 + w * .55, top, h=1.5, bend=.2)
    if p['extra'] == 'pigeons':
        coop(g, u0 + w * .4, top)
    g.build()
    return f


def washing_line(K, u0=420, u1=700, y=130, n=7, d=-.45):
    """a line of washing over the pavement in front of the houses, every piece swings by itself (sway). d = metres in front of the wall"""
    r, g = random.Random(4), G('line noink')
    za, zb = Z(y, d), Z(y + 1, d)
    P = lambda t: (X(u0 + (u1 - u0) * t), d, za + (zb - za) * t - .26 * 4 * t * (1 - t))
    g.tube([P(i / 24) for i in range(25)], .009, flat('#d8d0c0'), 5)
    for u, z in ((u0, za), (u1, zb)):
        g.box(X(u) - .05, X(u) + .05, d - .03, 0., z - .04, z + .02, iron())
    g.build()
    things = (('sheet', '#e8e4ea'), ('shirt', '#d8604a'), ('sock', '#e8b84a'), ('dress', '#4a8a8a'), ('trousers', '#5a6a9a'), ('towel', '#e8a0a0'), ('shirt', '#f0e0b0'), ('sock', '#7aa860'))
    for i in range(n):
        t = (i + .6 + r.uniform(-.12, .12)) / (n + .2)
        x, yy, z = P(t)
        with grab() as o:
            q = G('wash')
            garment(q, x, yy, z, *things[i % 8])
            q.build()
        K.sprite(f'wash{i}_{int(u0)}', 'sway', U(x), SY(z, yy), o, amp=r.uniform(2.2, 4.2), speed=r.uniform(.5, .8))


def brick_row(K, u0=60, u1=760, line=True):
    """Nos. 2, 4, 6 and 8 side by side with the washing line between No. 4 and No. 8, a cat on a stoop, a bicycle, crates, a chair somebody sits on in summer"""
    w = u1 - u0
    c = [u0, u0 + w * .26, u0 + w * .47, u0 + w * .75, u1]
    for i, no in enumerate((2, 4, 6, 8)):
        brick_house(K, c[i], c[i + 1], no)
    if line:
        washing_line(K, c[1] + (c[2] - c[1]) * .95, c[3] + (c[4] - c[3]) * .45)
    g = G('stuff')
    st.bike(g, c[1] + 62, 217.5, c='#3a8a7a')
    st.chair(g, c[2] + 28, 217.5, '#4a7a9a')
    st.cat(g, c[3] + 8, -.25, 0., '#c8803a')
    st.crates(g, c[1] - 12, 217.5, 2)
    g.build()


# ================================================================================================= one house, many times
LAMPS_ = ('goose', 'ship', 'fringe', 'mushroom')              # Odette's four lamps (quest velvet1), no two match


def _pane(u, w, h, lit=True, curtain_='#e6e2da', lamp='same', tint='#ffe6bc', cat_=False):
    """the one window: frame, two halves of the one curtain, the one lamp. Built round x 0 with its sill at z 0"""
    g, hw, fr = G('pane'), X(w) / 2, paint('#f2f4f8', .4, .05, .05)
    dk = flat('#28304e', .3)
    g.quad(-hw - .02, hw + .02, -.05, h + .05, .55, emit(hexmix(tint, '#f0a850', .45), 2.2, 1.55) if lit else dk)
    m = cloth(curtain_)
    for sd in (-1, 1):
        a, b = sorted((sd * hw, sd * hw * .52))
        curtain(g, a, b, 0., h, .24, m, 3, .02)
    g.box(-hw, hw, .20, .26, h - .16, h, m)
    if lamp == 'same':
        g.lathe([(0, 0), (.06, .0), (.06, .02), (.012, .04), (.012, .30)], 0, .34, .0, gilt(), 10)
        g.lathe([(.12, .28), (.075, .46), (0, .46)], 0, .34, .0, emit('#fff0d0', 5, 2.7) if lit else flat('#8a8ea4'), 14)
    elif lamp == 'floor':                                     # nobody lives here: the lamp stands on the floor and shines up
        g.lathe([(.16, -.12), (.10, .05), (0, .05)], .02, .42, .02, emit('#fff0d0', 6, 3.), 14)
        g.quad(-hw, hw, h * .45, h, .545, emit('#ffd8a0', 1.8, 1.5))
    elif lamp == 'goose':
        w_ = emit('#fff2dc', 4, 2.3)
        g.ball(0, .34, .12, .13, w_, 14, rz=.10)
        g.tube([(.09, .34, .16), (.12, .34, .30), (.08, .34, .40)], .032, w_, 8)
        g.ball(.06, .34, .41, .045, w_, 10)
        g.lathe([(.022, 0), (0, .07)], .02, .34, .40, flat('#f08a30'), 8, 'x')
    elif lamp == 'ship':
        g.slab([(-.16, .02), (.13, .02), (.19, .12), (-.20, .12)], .30, .38, wood('#8a4a2a'))
        for x, q in ((-.07, .30), (.06, .38)):
            g.poly([(x - .08, .335, .15), (x + .09, .335, .15), (x + .015, .335, .15 + q)], emit('#ffb870', 3.4, 2.2))
            g.tube([(x + .02, .34, .10), (x + .02, .34, .20 + q)], .008, wood('#5a3a28'), 4)
    elif lamp == 'fringe':
        g.lathe([(0, 0), (.07, .0), (.03, .04), (.045, .13), (.014, .2), (.014, .26)], 0, .34, 0, gilt(), 12)
        g.lathe([(.17, .25), (.15, .34), (.05, .46), (0, .46)], 0, .34, 0, emit('#ff9a90', 3.4, 2.1), 16)
        for i in range(12):
            a = i * math.pi / 6
            g.box(.165 * math.cos(a) - .008, .165 * math.cos(a) + .008, .34 + .165 * math.sin(a), .345 + .165 * math.sin(a), .17, .25, flat('#f0c060'))
    elif lamp == 'mushroom':
        g.lathe([(.05, 0), (.04, .22)], 0, .34, 0, emit('#fff0d0', 3, 2.), 12)
        g.lathe([(.17, .20), (.15, .30), (.08, .38), (0, .40)], 0, .34, 0, emit('#ff7a4a', 3.4, 2.2), 16)
    if cat_:
        q = flat('#3a3040', .9)
        g.lathe([(0, 0), (.09, .01), (.10, .08), (.07, .19), (.045, .25), (0, .26)], .05, .16, 0, q, 12)
        g.ball(.05, .14, .30, .062, q, 10)
        for sd in (-1, 1):
            g.poly([(.05 + sd * .055, .13, .33), (.05 + sd * .015, .13, .35), (.05 + sd * .045, .13, .40)], q)
        g.tube([(.13, .16, .03), (.2, .14, -.03), (.18, .1, -.14)], .016, q, 6)
    t = .035
    for a, b, c, e in ((-hw, -hw + t, 0, h), (hw - t, hw, 0, h), (-hw, hw, 0, t), (-hw, hw, h - t, h), (-hw, hw, h * .5 - .014, h * .5 + .014), (-.01, .01, 0, h)):
        g.box(a, b, .06, .12, c, e, fr)
    g.quad(-hw, hw, 0, h, .09, glass(refl=.05, dirt=0.))
    return g


def white_house(K, u0=1060, u1=1560, doors=None, lit=True, step=True, odd=None, alive=False, floor_lamp=9, top=66, plates=True, name='forty', trees=True, sold=False):
    """the white houses: one house again and again (one every 83 units), all windows with the same curtain and the same lamp, which go off and on in
    the same second every 8 s (K.flicker). 500 units = six doors and exactly forty windows. States of the story: odd={5: 'goose', 12: 'ship', 20: 'fringe',
    31: 'mushroom'} puts Odette's lamps in, step=False lets the houses fall out of step (velvet1), alive=True gives every window its own curtain, a pram, a
    bicycle and a real cat (velvet3). floor_lamp = the window whose lamp stands on the floor (None = none). lit=False, sold=True: No. 10, empty"""
    n = doors or max(1, round((u1 - u0) / 83.33))
    bay = (u1 - u0) / n
    f = Face(u0, u1, top, white(), trim=white('#f0f2f6'), frame='#f2f4f8', name='white')
    g, m2, odd = f.g, white('#d2d7e2', (.92, .36)), odd or {}
    h1, h2 = (122 - 90) / 26.63, (186 - 150) / 26.63
    spots = []                                                # (x, sill line, height, width of the window)
    for i in range(n):
        a = u0 + bay * i
        spots += [(a + 5 + (bay - 10) * (k + .5) / 5, 122, h1, 10.) for k in range(5)] + [(a + bay * q, 186, h2, 14.) for q in (.535, .81)]
    blind = {len(spots) // 3, len(spots) * 2 // 3} if len(spots) == 42 else set()     # two are only painted on: that makes forty
    groups, seen_ = {}, 0
    for i, (u, y, h, w1) in enumerate(spots):
        z = f.z(y)
        g.box(X(u - w1 / 2) - .05, X(u + w1 / 2) + .05, -.10, .02, z - .09, z, f.trim)
        g.box(X(u - w1 / 2) - .05, X(u + w1 / 2) + .05, -.05, .02, z + h, z + h + .12, f.trim)
        if y == 122:
            g.box(X(u - w1 / 2) - .08, X(u + w1 / 2) + .08, -.14, .02, z + h + .12, z + h + .18, f.trim)
        if i in blind:
            g.box(X(u - w1 / 2), X(u + w1 / 2), -.012, .0, z, z + h, white('#cfd5e2'))
            continue
        f.holes.append((X(u - w1 / 2), X(u + w1 / 2), z, z + h))
        key = (h == h1, odd.get(seen_, 'floor' if seen_ == floor_lamp and lit and not alive else 'same'), (seen_ * 7 % 6 if alive else 0), alive and seen_ == 6)
        groups.setdefault((int((u - u0) / bay), key), []).append((X(u), 0., z))
        seen_ += 1
    cols = ('#e6e2da', '#d8785a', '#7aa07a', '#e0b860', '#8a6aa0', '#5a8ab0')
    house, cache = {}, {}
    for (i, key), at in groups.items():
        low, lamp, c, cat_ = key
        if key not in cache:
            cache[key] = _pane(0, 10. if low else 14., h1 if low else h2, lit and not sold, cols[c], lamp if not sold else None, '#ffe6bc' if not alive else LIGHTS[c], cat_)
        with grab() as o:
            cache[key].build(at)
        house.setdefault(i, []).extend(o)
    if lit and not sold:                                      # one picture for every two houses, but one and the same second
        for i in range(0, n, 2):
            a, b = u0 + bay * i, min(u1, u0 + bay * (i + 2))
            o = house.get(i, []) + house.get(i + 1, [])
            K.flicker(f'{name}{i // 2}', (a, b, 86, 190), o, 'blink', period=8. if step else (7.1, 9.7, 11.9, 8.6)[i // 2 % 4], duty=.86, phase=0. if step else (.2, .55, .8, .4)[i // 2 % 4])
            K.glow((a + b) / 2, 168, bay * .9, '#ffdca8', .10, link=f'{name}{i // 2}')
    for i in range(n):                                        # doors: the same grey, the same bell, the same plate
        a = u0 + bay * i
        u = a + 5 + bay * .155
        f.door(u, .84, 2.06, 'panel', color='#5a6684' if not alive else ('#a83a3a', '#2f6a58', '#d09a34', '#5c2348', '#2c5a8a', '#5a6684')[i % 6], frame='#f2f4f8', transom=.30, lit=lit and not sold, glow='#ffe6bc', z=.16)
        g.box(X(u) - .50, X(u) + .62, -.18, .02, 0, .16, f.trim)
        x = X(u) + .66
        if plates:
            _plate(g, x, 1.52, .20, .12, 'RESIDENCE' if not alive else ('THE LINDS', 'OSEI', 'BAPTISTE', 'WE LIVE HERE', 'MIND THE CAT', 'RING TWICE')[i % 6], -.012)
        g.lathe([(.05, 0), (.05, -.02), (.02, -.03), (0, -.035)], x, -.012, 1.32, gilt(), 14, 'y')
        if sold:
            _plate(g, X(u), 1.35, .46, .26, 'SOLD.\nTWICE.', -.0 + .10, '#f0f4ff', flat('#3a4468', .4), FIRM)
    for i in range(n + 1):
        f.pilasters([min(max(u0 + bay * i, u0 + 5), u1 - 5)], top + 14, 138, .30)
    f.band(138, .14, .09)
    f.band(143, .05, .05)
    for a, b in [(u0 + bay * i + 32, u0 + bay * (i + 1) - 6) for i in range(n)]:     # joints of the ground floor
        for y in (194, 201.5):
            g.box(X(a), X(b), -.022, .01, Z(y) - .008, Z(y) + .008, flat('#8a92a8', .8))
    f.plinth(.22, .06, white('#c2c8d6'))
    f.cornice(h=.42, proj=.34, teeth=True)
    z, u = f.z(top), u0 + 5                                   # balustrade
    g.box(X(u0), X(u1), .02, .16, z + .46, z + .54, f.trim)
    g.box(X(u0), X(u1), .02, .16, z, z + .07, f.trim)
    q = G('baluster')
    q.lathe([(.035, 0), (.022, .06), (.05, .16), (.022, .30), (.035, .38)], 0, 0, 0, f.trim, 8)
    at = []
    while u < u1 - 3:
        at.append((X(u), .09, z + .07))
        u += bay / 14
    q.build(at)
    for i in range(n + 1):
        x = X(min(max(u0 + bay * i, u0 + 5), u1 - 5))
        g.box(x - .13, x + .13, -.02, .20, z, z + .60, f.trim)
        g.ball(x, .09, z + .74, .13, f.trim, 14)
    f.roof(1.2)
    f.done()
    if trees and not sold:
        bay_trees(K, [u0 + bay * (i + .6725) for i in range(n)])
    if alive:
        g = G('living')
        st.bike(g, u0 + bay * 1.4, 217.5, c='#c84a3a')
        pram(g, u0 + bay * 3.45, 217.5)
        pottery(g, X(u0 + bay * .30), -.12, 0, .14, 'flowers')
        pottery(g, X(u0 + bay * 4.32), -.12, 0, .15, 'bush')
        g.build()
    return f


def pram(g, u, y=217.5, c='#3a4a7a'):
    """a big sprung pram with a hood, parked outside a door"""
    x, d = X(u), D(y) + .28
    ch, m = chrome(), cloth(c)
    for a in (-.28, .28):
        for e in (-.24, .2):
            g.ring(x + a, 0, .19, .15, .19, d + e - .012, d + e + .012, rubber(), 22)
            for k in range(6):
                g.rod((x + a, d + e, .19), (x + a + .16 * math.cos(k * 1.047), d + e, .19 + .16 * math.sin(k * 1.047)), .005, ch, 4)
    g.tube([(x - .34, d - .2, .36), (x, d - .2, .30), (x + .34, d - .2, .36)], .014, ch, 6)
    g.slab([(x - .44, .62), (x - .34, .42), (x + .30, .42), (x + .46, .62), (x + .46, .70), (x - .46, .70)], d - .22, d + .2, m)
    g.slab([(x - .46, .70), (x - .02, .70)] + [(x - .02 - .46 * math.sin(a), .70 + .42 * math.cos(a)) for a in (0, .4, .8, 1.2, 1.5)], d - .2, d + .18, m)
    g.box(x + .0, x + .44, d - .23, d + .2, .70, .74, cloth('#f0e8e0'))
    g.tube([(x + .44, d - .2, .66), (x + .66, d - .2, .90), (x + .70, d - .2, .92)], .014, ch, 6)
    g.tube([(x + .69, d - .22, .92), (x + .69, d + .2, .92)], .018, flat('#f0f0f0'), 6)


def bay_trees(K, us, y=217.5, h=1.0):
    """clipped bay trees in white boxes at the x positions us: all exactly the same tree"""
    r = random.Random(3)
    g, d, w, lf = G('bay noink'), .26, .25, leaf('#2c6248', '#4a8a58')
    g.box(-w, w, d - w, d + w, .0, .04, flat('#4a5064'))
    g.box(-w, w, d - w, d + w, .04, .44, white('#eef0f6'))
    g.box(-w - .02, w + .02, d - w - .02, d + w + .02, .42, .47, white('#f6f8fc'))
    g.quadz(-w + .03, w - .03, d - w + .03, d + w - .03, .474, flat('#2a2420'))
    g.tube([(0, d, .46), (0, d, .47 + h * .42)], .022, wood('#6a4a34'), 8)
    R0 = .27
    g.ball(0, d, .47 + h * .42 + R0 * .9, R0, lf, 20)
    for _ in range(300):                                      # leaves lie on the ball like scales
        a, b = r.uniform(0, 6.283), math.asin(r.uniform(-1, 1))
        n = (math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))
        x, yy, z = n[0] * R0, d + n[1] * R0, .47 + h * .42 + R0 * .9 + n[2] * R0
        t = r.uniform(0, 6.283)
        e = (-math.sin(a) * math.cos(t) - math.cos(a) * math.sin(b) * math.sin(t), math.cos(a) * math.cos(t) - math.sin(a) * math.sin(b) * math.sin(t), math.cos(b) * math.sin(t))
        q = .034
        s_ = [(x + e[k] * 0, ) for k in range(1)]
        f = (n[1] * e[2] - n[2] * e[1], n[2] * e[0] - n[0] * e[2], n[0] * e[1] - n[1] * e[0])
        P = lambda i, j: (x + e[0] * i * q + f[0] * j * q * .5 + n[0] * .02, yy + e[1] * i * q + f[1] * j * q * .5 + n[1] * .02, z + e[2] * i * q + f[2] * j * q * .5 + n[2] * .02)
        g.poly([P(-1, 0), P(0, -1), P(1, 0), P(0, 1)], lf)
    return g.build([(X(u), D(y), 0.) for u in us])


# ================================================================================================= No. 12
def soup_tin(g, x, y, z, i=0, plant=True):
    """a geranium in a soup tin"""
    r, c = random.Random(i * 5 + 2), ('#c83a34', '#3a7a5a', '#e0a840', '#3a5a9a', '#c86a3a')[i % 5]
    g.lathe([(.075, 0), (.075, .20)], x, y, z, metal('#c8ccd4', .3, .1, .2), 16)
    g.lathe([(.077, .035), (.077, .165)], x, y, z, flat(c, .6), 16)
    g.lathe([(.0785, .08), (.0785, .125)], x, y, z, flat('#f4ead4', .6), 16)
    g.lathe([(.0, .185), (.072, .185)], x, y, z, flat('#3a2a20'), 14)
    if plant:
        lf, fl = leaf('#3a7a44', '#6aa854'), flat(('#ff4a4a', '#ff6a8a', '#ff5a3a', '#f8a0b8')[i % 4], .6)
        g.leaves(x, y, z + .20, .11, .16, lf, 34, .055)
        for _ in range(3):
            a, b = x + r.uniform(-.09, .09), z + r.uniform(.36, .46)
            g.tube([(x, y, z + .2), (a, y - .03, b)], .005, flat('#4a7a3a'), 3)
            for _ in range(5):
                g.ball(a + r.uniform(-.03, .03), y - .04 + r.uniform(-.02, .02), b + r.uniform(-.025, .025), .022, fl, 6)


def odette(K, u0=960, u1=1060, top=84, name='odette'):
    """No. 12, Odette's: brick between two white houses that would like it to go away; plum door on a stoop, lace, geraniums in soup tins on every
    sill and step, one warm lamp, a knitted cosy round the railing, a pencil line under the brass of the neighbours. Its middle is the door"""
    u, w = (u0 + u1) / 2, u1 - u0
    f = Face(u0, u1, top, brick('#a04e3e', '#7c3a36', grime=.55), trim=stone('#d8c8ae'), frame='#f2e8d4', name='no12')
    f.stoop(u, w=1.42, rise=.54, n=3, run=.13, land=.12, color=PLUM, h=2.02, number=12, glow=KITCHEN)
    g = f.g
    for i, a in enumerate((u - 33, u + 33)):
        f.win(a, 148, 20, 34, 'sash', fill='nets', lit=True, color='#ffb45c', cloth_='#f0e8dc', power=60)
        x, z = X(a), f.z(182)
        if i == 0:                                            # the lamp, seen from the bottom of the hill to the top
            with grab() as o:
                q = G('odettes lamp')
                q.lathe([(0, 0), (.08, 0), (.03, .04), (.05, .12), (.015, .18), (.015, .26)], x, .165, z + .02, gilt(), 12)
                q.lathe([(.17, .24), (.14, .34), (.07, .46), (0, .46)], x, .165, z + .02, emit('#ffb860', 6, 2.6), 18)
                q.build()
                bulb(x, -.25, z + .4, 40, KITCHEN, .15)
            K.glow(a, 168, 62, KITCHEN, .22)
        for k in range(3):
            soup_tin(g, x - .23 + k * .23, -.02, z + .015, k + i * 3)
        g.box(x - .40, x + .40, -.12, .02, z - .05, z + .012, f.trim)
    for i, a in enumerate((u - 33, u, u + 33)):
        f.win(a, top + 15, 17, 28, 'sash', fill=('nets', 'lamp', 'nets')[i], lit=i == 1, color='#ffb45c', cloth_='#d8a0a8', power=40)
        if i != 1:
            soup_tin(g, X(a) - .1, -.02, f.z(top + 43) + .012, i + 1)
    zs = (.54, .36, .18)
    for k, (z, y) in enumerate(((.54, -.09), (.36, -.20), (.18, -.33))):      # one on every step
        soup_tin(g, X(u) - .55, y - .0, z, k + 2)
    g.tube([(X(u) + .65, -.10, 1.39), (X(u) + .65, -.30, 1.08)], .045, cloth('#8a3a6a', '#c86a9a', .05), 10)           # she knits at things
    g.lathe([(0, 0), (.055, .0), (.05, .03), (0, .03)], X(u) + .62, -.40, .0, flat('#4a78a0'), 14)                        # a saucer for a cat of the street
    geo.card(art2d.label('MIND THE STEP. I DO.', '#f6eedc', '#5c2348', w=360), X(u) + .02, 1.86, .62, .16, y=.05, name='card sharp')
    f.cornice(h=.34, proj=.26, teeth=True)
    f.plinth(.34)
    f.roof(1.7)
    f.done()
    g = G('roof12')
    chimney(g, u0 + w * .22, top, mat=f.mat, pots=2, smoke=True)
    st.cat(g, u0 + w * .72, .10, f.z(top) + .02, '#3a3040')
    g.build()
    return f


# ================================================================================================= the incline
def _clock(g, x, y, z, r, text_=True):
    """a brass clock with two hands and no numbers"""
    g.lathe([(r * 1.16, 0), (r * 1.16, .10), (r, .12), (r, .06), (0, .06)], x, y, z, gilt(), 40, 'y')
    g.lathe([(r * 1.16, 0), (r * 1.16, -.05), (r * 1.06, -.07), (r * 1.0, -.03)], x, y, z, gilt(), 40, 'y')
    g.lathe([(r, -.02), (0, -.02)], x, y, z, emit('#f4f6ff', 1.8, 1.35), 36, 'y')
    ink = flat('#1c2038', .4)
    for a, l, w in ((.9, .62, .028), (-.75, .84, .018)):
        g.slab([(x - math.cos(a) * w, z + math.sin(a) * w), (x + math.cos(a) * w, z - math.sin(a) * w), (x + math.sin(a) * l * r, z + math.cos(a) * l * r)][::1], y - .036, y - .030, ink)
    g.lathe([(r * .07, -.04), (0, -.045)], x, y, z, gilt(), 12, 'y')


def station(K, u0=1560, u1=1760, where='lower', label='HILL INCLINE', car=True, clock=True, power=1.):
    """station of the incline: a white front with one big brass and glass arch, the name in brass, a hall behind with a barrier, a car waiting at its
    platform and one card GUESTS / STAFF; over it the clock without numbers and YOU WILL BE TOLD. where='upper' is the glass pavilion at the top of the hill
    (lower, no arch). Wants 170 to 290 units"""
    low = where == 'lower'
    m, w = (u0 + u1) / 2, u1 - u0
    top = 118 if low else 122
    f = Face(u0, u1, top, white('#d8dce8'), trim=white('#eef0f6'), name='station')
    g, b, d = f.g, gilt(), 0.
    a, c = u0 + 22, u1 - 22
    s = f.shop(a, c, 152, 207, mull=[a + (c - a) * q for q in (.25, .375, .625, .75)], frame='brass', depth=2.8, wall='#c8d0e4', floor=white('#c8ccd8', (.8, 1.6)), headroom=.10)
    s.fill(46 * power, '#e8eeff')
    s.lamps(90 * power, '#fff0dc', 1)
    q = s.g
    yb = s.y1
    if car:                                                   # the other end of the hall is open: a summer car stands there
        q.quad(s.x0, s.x1, .0, s.z1, yb - .02, emit('#e8b878', 1.2, .85))
        q.box(s.x0, s.x1, yb - .95, yb - .03, 0, .60, white('#aab2c6', (.9, .3)))
        q.box(s.x0, s.x1, yb - .97, yb - .90, .56, .61, gilt())
        far_car(q, X(m), yb - .5, .62, 3.0)
    for x in (X(m) - .9, X(m) - .3, X(m) + .3, X(m) + .9):   # brass barrier with two gaps
        q.lathe([(.07, 0), (.07, .02), (.025, .05), (.025, .92), (.05, .95), (0, 1.0)], x, s.y0 + 1.0, 0, b, 12)
    for x in (X(m) - .6, X(m) + .6):
        q.tube([(x - .3, s.y0 + 1.0, .86), (x + .3, s.y0 + 1.0, .86)], .02, b, 6)
        q.tube([(x - .3, s.y0 + 1.0, .45), (x + .3, s.y0 + 1.0, .45)], .012, b, 6)
    for x, t in ((X(a) + .7, 'GUESTS'), (X(c) - .7, 'STAFF')):
        _plate(q, x, 1.95, .74, .20, t, s.y0 + .4, '#f4ecd8', flat('#2c3c78', .4))
    q.box(X(c) - 1.2, X(c) - .3, s.y0 + .5, s.y0 + .8, .40, .45, cloth(VELVET))
    q.box(X(c) - 1.2, X(c) - .3, s.y0 + .55, s.y0 + .75, 0, .40, b)
    # name
    zt = f.z(129)
    f.g.box(X(m) - X(w) * .36, X(m) + X(w) * .36, -.10, .0, f.z(151), zt, flat('#26346a', .35))
    for z in (f.z(151) - .02, zt):
        f.g.box(X(m) - X(w) * .36 - .04, X(m) + X(w) * .36 + .04, -.13, .0, z, z + .05, b)
    _t(label, X(m), (f.z(151) + zt) / 2 + .015, .40, '#ffd890', -.115, FINE if low else FIRM, X(w) * .62, e=(3., 1.7), ext=.012)
    f.pilasters([u0 + 8, u1 - 8], top + 6, w=.40)
    for u in (u0 + 8, u1 - 8):
        x = X(u)
        g.lathe([(.05, 0), (.10, .05), (.14, .30), (.05, .42), (0, .44)], x, -.32, 1.85, emit('#f4f6ff', 4, 2.2), 16)
        g.tube([(x, -.02, 1.75), (x, -.32, 1.72), (x, -.32, 1.86)], .025, b, 8)
    bulb(X(m), -1.6, 2.4, 60 * power, '#fff0d8', .5)
    f.cornice(h=.34, proj=.28)
    f.plinth(.20, .05, white('#b8c0d0'))
    for u in (u0 + 34, u1 - 34):
        K.glow(u, 178, 44, '#fff0d8', .13)
    z0 = f.z(top)
    f.done()
    g = G('stationtop')
    if low:                                                   # the great fanlight stands on the cornice
        Rr = min(X(w) * .36, 2.35)
        x = X(m)
        g.box(x - Rr - .35, x + Rr + .35, .02, 1.6, z0, z0 + .10, white('#eef0f6'))
        g.ring(x, 0, z0 + .10, Rr, Rr + .24, -.10, .30, white('#eef0f6'), 40, 0, math.pi)
        g.ring(x, 0, z0 + .10, Rr - .07, Rr, -.04, .14, b, 40, 0, math.pi)
        g.ring(x, 0, z0 + .10, Rr * .62, Rr * .62 + .05, -.02, .10, b, 36, 0, math.pi)
        for i in range(1, 12):
            t = math.pi * i / 12
            r0 = .52 if clock else 0
            g.tube([(x + r0 * math.cos(t), .04, z0 + .10 + max(r0 * math.sin(t), 0)), (x + (Rr - .03) * math.cos(t), .04, z0 + .10 + (Rr - .03) * math.sin(t))], .020, b, 6)
        pts = [(x + (Rr - .02) * math.cos(math.pi * i / 30), .06, z0 + .10 + (Rr - .02) * math.sin(math.pi * i / 30)) for i in range(31)]
        g.poly(pts, emit('#a8c4ff', .9, .62))
        g.box(x - Rr - .02, x + Rr + .02, -.05, .10, z0 + .08, z0 + .15, b)
        if clock:
            _clock(g, x, -.06, z0 + .10 + .56, .46)
        g.tube([(x, .1, z0 + .3 + Rr), (x, .1, z0 + 1.0 + Rr)], .02, b, 6)
        g.ball(x, .1, z0 + 1.02 + Rr, .06, b, 10)
    else:
        for i in range(9):
            x = X(u0) + X(w) * (i + .5) / 9
            g.box(x - .02, x + .02, -.12, 2.0, z0, z0 + .16, tin())
        g.box(X(u0) - .1, X(u1) + .1, -.2, 2.2, z0 + .16, z0 + .24, white('#eef0f6'))
        if clock:
            x = X(m)
            g.box(x - .06, x + .06, -.02, .06, z0 + .2, z0 + .34, b)
            _clock(g, x, .0, z0 + .84, .46)
    if clock:
        g.box(X(m) - 1.22, X(m) + 1.22, -.42, -.38, z0 - .16, z0 + .12, gilt())
        _t('YOU WILL BE TOLD', X(m), z0 - .02, .21, '#2a1c10', -.422, CAPS, 2.2)
    g.build()
    return f


def far_car(g, x, y, z, w=1.2, lit=True, waiters=0):
    """an incline car seen from the side, w metres long: cream over blue, brass posts, striped roof, lamps. waiters = n white jackets inside, as in the car
    that comes the other way"""
    k = w / 2.6
    bl, cr, b = paint('#2c4a9a', .3, .05, .1), paint('#f0e8d4', .3, .05, .1), gilt()
    g.box(x - w / 2, x + w / 2, y - .4 * k, y + .4 * k, z, z + .30 * k, bl)
    g.box(x - w / 2 - .02 * k, x + w / 2 + .02 * k, y - .42 * k, y + .4 * k, z + .30 * k, z + .52 * k, cr)
    g.box(x - w / 2, x + w / 2, y + .36 * k, y + .4 * k, z + .52 * k, z + 1.30 * k, emit('#ffcf88', 1.8, 1.3) if lit else flat('#2a3258'))
    for i in range(6):
        u = x - w / 2 + .04 * k + (w - .08 * k) * i / 5
        g.tube([(u, y - .4 * k, z + .52 * k), (u, y - .4 * k, z + 1.32 * k)], .018 * k, b, 6)
        if lit and i < 5:
            g.ball(u + w / 10, y - .3 * k, z + 1.20 * k, .045 * k, emit('#fff0c8', 5, 2.8), 8)
    g.prism([(y - .55 * k, z + 1.30 * k), (y, z + 1.52 * k), (y + .55 * k, z + 1.30 * k)][::-1], x - w / 2 - .1 * k, x + w / 2 + .1 * k, cloth('#3a62b4', '#f0e8d4', .11 * k))
    g.box(x - w / 2 - .1 * k, x + w / 2 + .1 * k, y - .56 * k, y - .53 * k, z + 1.18 * k, z + 1.32 * k, cloth('#3a62b4', '#f0e8d4', .11 * k))
    for u in (-.36, .36):
        g.lathe([(.10 * k, 0), (.10 * k, .03 * k), (0, .03 * k)], x + u * w, y - .42 * k, z - .02 * k, iron(), 14, 'y')
    for i in range(waiters):
        u = x - w * .38 + w * .76 * (i + .5) / waiters
        g.lathe([(.06 * k, 0), (.075 * k, .18 * k), (.03 * k, .30 * k)], u, y, z + .52 * k, flat('#f8f8fc', .7), 10)
        g.ball(u, y, z + .89 * k, .06 * k, flat(('#d8a078', '#8a5a40', '#e8b890')[i % 3], .7), 8)
        if i % 2 == 0:                                        # a silver cloche, ready to be thrown
            g.ball(u + .13 * k, y - .12 * k, z + .86 * k, .075 * k, chrome(), 10, rz=.055 * k)


def far_cars(K, k=1., parallax=.26, waiters=False):
    """the two little lit cars on the hill, one up while the other comes down (K.sprite drift). They hang on the layer `hill` of uptown and follow its
    track (uptown.TRACK), so x here is x on that layer"""
    (x0, y0), (x1, y1) = uptown.TRACK
    for i, (a, b) in enumerate((((x0, y0), (x1, y1)), ((x1, y1), (x0, y0)))):
        with grab() as o:
            g = G('farcar')
            z = Z(a[1], -.5)
            far_car(g, X(a[0]), -.5, z, .62 * k, True, 3 * bool(waiters) * i)
            g.build()
        K.sprite(f'farcar{i}', 'drift', a[0], a[1], o, to=[b[0] - a[0], b[1] - a[1]], period=46, parallax=parallax)


# ================================================================================================= the summer car (room up_incline)
def summer_car(K, u0=0, u1=960, stand=(820, 920), posts=130, bench=640, steps=('GUESTS', 'GUESTS', 'STAFF'), lanterns=True, ceiling=True):
    """the inside of the incline's summer car, open towards the layers behind it: floor painted as three broad steps (only paint, it is level), a low blue
    and cream side with a brass rail, brass posts every `posts` units, striped canvas above with a fluttering fringe (y 100 to 118), swinging lanterns, the
    driver's stand between stand = (x0, x1), brass folding gates at both ends, a rope for the plank STAFF at x `bench` (the plank is a prop)"""
    a, b = st.ends(K)
    a, b = max(a, u0 - 200), min(b, u1 + 200)
    g, br = G('car'), gilt()
    bl, cr = paint('#2c4a94', .35, .12, .25, under='#8a9ab8'), paint('#efe6d2', .4, .12, .25, under='#8a7a68')
    # floor: three planes of paint with their risers drawn in
    q, n = G('ground'), len(steps)
    e0, e1 = u0 + 40, stand[0]
    w = (e1 - e0) / n
    ed = [a] + [e0 + w * i for i in range(1, n)] + [b]
    u, wd = a, wood('#8a6a50', .4, .34, .5, .6, 'y', .16)
    while u < b:                                              # varnished boards run towards us
        q.box(X(u) + .004, X(min(u + 13, b)) - .004, D(400), .25, -.3, 0., wd)
        u += 13
    q.build()
    q = G('paintedsteps noink flat')
    sl = lambda u, t: X(u + 34 * (t - 214) / 130)
    for i, (c, wr) in enumerate((('#c9c6c0', .24), ('#8e98a8', .28), ('#6a625e', .62))[-n:]):     # three coats of paint, the last one long walked off
        L_, r_ = ed[i], ed[i + 1]
        q.poly([(sl(L_, 400) if i else X(L_), D(400), .0025), (sl(r_, 400) if i < n - 1 else X(r_), D(400), .0025), (sl(r_, 214.6) if i < n - 1 else X(r_), D(214.6), .0025), (sl(L_, 214.6) if i else X(L_), D(214.6), .0025)], st.line_paint(c, wr, i))
        if i:                                                 # its painted edge: light nosing, dark riser
            for k, (o, ww, cc) in enumerate(((-10, 7, '#39415e'), (-2.5, 3.4, '#f2ecd8'))):
                q.poly([(sl(L_ + o + s_ * ww, t), D(t), .0035 + .0006 * k) for t, s_ in ((400, -.5), (400, .5), (215, .5), (215, -.5))], st.line_paint(cc, .22, i))
    u = a
    while u < b:                                              # the joints of the boards come through every coat
        q.quadz(X(u) - .006, X(u) + .006, D(400), D(214.6), .0052, flat('#3a3c4a', .9))
        u += 13
    q.build()
    for i, t in enumerate(steps):
        c = (ed[i] + ed[i + 1]) / 2 if 0 < i < n - 1 else (e0 + w * (i + .5))
        st.words(K, t, c + 6, 229.5, 74, 8.5, ('#46506e' if i == n - 3 else '#f0ead8') if t != 'STAFF' else '#d8c8a8', z=.0)
    # the side: boards below, brass rail above
    for i in range(int((b - a) / 7) + 1):
        u = a + 7 * i
        g.box(X(u), X(u + 6.7), .0, .05, .10, .62, bl)
    g.box(X(a), X(b), -.03, .08, 0, .12, cr)
    g.box(X(a), X(b), -.05, .10, .60, .70, cr)
    g.box(X(a), X(b), -.055, -.045, .635, .655, br)
    g.tube([(X(a), .02, .98), (X(b), .02, .98)], .032, br, 10)
    zf, ze = Z(118), Z(100)
    ps = []
    u = u0 + 40
    while u <= u1 - 30:
        ps.append(u)
        u += posts
    for u in ps + [u0 - posts + 40, u1 + 60]:                 # posts with a twist at the foot
        x = X(u)
        g.lathe([(.10, 0), (.105, .03), (.06, .10), (.045, .30), (.06, .36), (.036, .42), (.036, 2.95), (.055, 3.0), (.075, 3.08), (.045, 3.16), (.036, 3.2), (.036, ze + .1)], x, -.02, 0, br, 14)
        for i in range(8):
            t = .46 + i * .055
            g.lathe([(.037, 0), (.046, .02), (.037, .04)], x, -.02, t, br, 10)
        for sd in (-1, 1):                                    # brackets like ferns
            pts = [(x + sd * (.03 + .42 * math.sin(k * .157)), -.02, ze - .72 + .62 * (1 - math.cos(k * .157))) for k in range(11)]
            g.tube(pts, .014, br, 6)
            g.lathe([(.05, -.01), (.05, .01), (0, .01)], x + sd * .16, -.02, ze - .40, br, 12, 'y')
    # canvas: beam, ceiling seen from below, fringe
    cv = _canvas(posts)
    g.box(X(a), X(b), -.04, .06, ze - .02, ze + .10, wood('#8a5a3a'))
    if ceiling:
        c = G('canvas flat')
        c.sheet(lambda s_, t: (X(a) + (X(b) - X(a)) * s_, .10 - 1.5 * t ** 1.6 + .22 * math.sin(math.pi * ((U(X(a) + (X(b) - X(a)) * s_) - u0 - 40) / posts % 1.)) * math.sin(math.pi * min(t * 1.2, 1)), ze + .04 + 5.6 * t), 120, 14, cv)
        c.build()
        for u in ps:                                          # ribs that carry it
            g.tube([(X(u), .06 - 1.5 * t ** 1.6, ze + .04 + 5.6 * t) for t in (i / 12 for i in range(13))], .026, br, 6)
        for t in (.32, .66):
            g.tube([(X(a), .04 - 1.5 * t ** 1.6, ze + .04 + 5.6 * t), (X(b), .04 - 1.5 * t ** 1.6, ze + .04 + 5.6 * t)], .020, br, 6)
    hem = []
    for i, u in enumerate([ps[0] - posts] + ps):
        p0, p1 = u + 3, u + posts - 3
        with_frames = []
        for f_ in range(3):
            v = G('fringe noink')
            m = max(3, round((p1 - p0) / 8))
            for k in range(m):                                # scallops, blue and white, each blown a little
                x0, x1 = X(p0 + (p1 - p0) * k / m), X(p0 + (p1 - p0) * (k + 1) / m)
                o = .05 * math.sin(k * .9 + f_ * 2.1)
                mt = flat('#3a62b0' if k % 2 else '#f2ead6', .9)
                pts = [(x0, -.06, ze + .02), (x0, -.06 - o, zf + .20)] + [((x0 + x1) / 2 - math.cos(t * .628) * (x1 - x0) / 2, -.06 - o * 1.4, zf + .20 - .15 * math.sin(t * .628)) for t in range(1, 5)] + [(x1, -.06 - o, zf + .20), (x1, -.06, ze + .02)]
                v.poly(pts, mt)
                v.tube([((x0 + x1) / 2 + o * .5, -.07 - o, zf + .05), ((x0 + x1) / 2 + o * .9, -.07 - o, zf - .03)], .018, flat('#e8b84a', .6), 5)
            with_frames.append(v.build())

        def pose(k, fr=tuple(with_frames)):
            for j, ob in enumerate(fr):
                ob.hide_render = j != k
        if u0 - 4 <= u and u + posts <= u1 + 40:
            K.anim(f'fringe{i}', (u + 2, min(u + posts - 2, u1), 98, 121), 3, 3.2 + i % 3 * .5, pose)
        else:
            pose(0)
    if lanterns:
        for i, u in enumerate(ps[:-1]):                       # a lantern between every two posts
            c = u + posts / 2
            with grab() as o:
                h, x, zt = G('lantern'), X(c), zf - .06
                h.tube([(x, -.12, zt + .20), (x, -.12, zt)], .008, br, 5)
                h.lathe([(0, .10), (.05, .06), (.13, 0), (.13, -.02)], x, -.12, zt - .10, br, 14)
                h.lathe([(.095, 0), (.11, .10), (.095, .20)], x, -.12, zt - .32, emit('#ffd08a', 5, 2.3), 14)
                h.lathe([(0, -.04), (.11, -.02), (.12, .01), (.09, .02)], x, -.12, zt - .33, br, 14)
                for k in range(6):
                    t = k * 1.047
                    h.tube([(x + .118 * math.cos(t), -.12 + .118 * math.sin(t), zt - .33), (x + .125 * math.cos(t), -.12 + .125 * math.sin(t), zt - .11)], .007, br, 4)
                h.build()
            K.sprite(f'lantern{i}', 'sway', c, SY(zt + .20, -.12), o, amp=2.6, speed=.55 + .07 * (i % 3))
            K.glow(c, SY(zt - .22, -.12), 74, '#ffc880', .17, 'flicker' if i == 3 else 'none')
            if i % 2 == 0:
                bulb(x + X(posts) * .5, -1.6, 2.6, 95, '#ffce90', .5)
    # driver's stand
    c = (stand[0] + stand[1]) / 2
    x = X(c)
    g.box(x - .62, x + .62, -.16, .14, 0, .10, cr)
    g.lathe([(.26, 0), (.26, .04), (.13, .10), (.11, .72), (.17, .82), (.17, .88)], x - .15, .0, .10, paint('#2c4a94', .3, .1, .2), 20)
    g.lathe([(.36, 0), (.36, .06), (.31, .09), (.31, .04), (0, .04)], x - .15, .10, 1.32, br, 36, 'y')
    g.lathe([(.36, 0), (.36, -.10), (.31, -.13), (.31, -.08)], x - .15, .10, 1.32, br, 36, 'y')
    g.lathe([(.31, -.07), (0, -.07)], x - .15, .10, 1.32, emit('#fff0cc', 1.9, 1.25), 30, 'y')
    for t, s_ in (('UP', .56), ('TEA', .0), ('DOWN', -.56)):
        _t(t, x - .15 + .20 * math.sin(s_ * 2.2), 1.32 + .20 * math.cos(s_ * 2.2), .10, '#3a2430', .02, CAPS)
    g.slab([(x - .175, 1.31), (x - .125, 1.31), (x + .03, 1.53)], .0, .012, flat('#b83030', .4))
    g.tube([(x - .15, .0, .98), (x + .12, -.12, 1.10), (x + .24, -.14, 1.12)], .022, br, 8)
    g.ball(x + .26, -.14, 1.13, .055, flat('#241c28', .2), 12)
    with grab() as o:                                         # the bell cord
        h, zt = G('bellcord'), ze - .05
        h.tube([(x + .42, -.10, zt), (x + .42, -.10, 1.62)], .013, cloth(VELVET), 6)
        h.lathe([(.0, .10), (.035, .06), (.045, 0), (.055, -.14), (0, -.14)], x + .42, -.10, 1.56, cloth('#d8a83a'), 12)
        h.build()
    K.sprite('bellcord', 'sway', c + 11.8, SY(ze - .05, -.10), o, amp=3.4, speed=.7)
    _plate(g, x - .66, .36, .78, .38, 'DO NOT SPEAK\nTO THE HILL', -.17 + .15, '#f4ead0', flat('#2c3c78', .4), CAPS, .80)
    if bench is not None:                                     # what stands behind the plank: a rail and a card
        _plate(g, X(bench), .81, .50, .15, 'STAFF', -.052, '#2a1c10', wood('#a87c50'), CAPS, .74)
    for u, sd in ((u0 + 16, 1), (u1 - 16, -1)):               # folding gates
        gate_(g, u - 14, u + 14, 0.)
        _plate(g, X(u), 1.30, .66, .20, 'OPENS BY ITSELF' if sd > 0 else 'SO DOES THIS', -.06, '#2a1c10')
    g.build()


@cached
def _canvas(posts=130):
    """old striped canvas seen from below by lantern light: faded, darker the higher it goes"""
    s = Sh('canvas')
    p = s.xyz(s.pos())
    k = s.gt(s.fract(s.ma('DIVIDE', p[0], .5803571)), .5)
    c = s.mix(k, lin('#34559a'), lin('#d8d0bc'))
    n = s.noise(s.vec(p[0], 0., s.mul(p[2], .5)), 1.6, 5)
    c = s.times(c, s.mix(n, (.62,) * 3, (1.12,) * 3))
    seam = s.gt(s.fract(s.ma('DIVIDE', p[2], 1.32)), .975)
    c = s.mix(s.mul(seam, .5), c, lin('#1c2440'))
    return s.pbr(s.times(c, s.smooth(p[2], 3.4, 8.2, 1., .26)), .95)


def gate_(g, u0, u1, d=0., z=0., h=1.22):
    """brass folding gate: crossing bars that open like a concertina"""
    b, x0, x1 = gilt(), X(u0), X(u1)
    n = max(2, round((x1 - x0) / .22))
    for i in range(n):
        a, c = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        for j in range(4):
            zz, k = z + .10 + (h - .15) * j / 4, (h - .15) / 4
            g.tube([(a, d - .02, zz), (c, d - .02, zz + k)], .010, b, 4)
            g.tube([(a, d + .0, zz + k), (c, d + .0, zz)], .010, b, 4)
    for x in (x0, x1):
        g.tube([(x, d, z), (x, d, z + h)], .026, b, 8)
        g.ball(x, d, z + h + .03, .04, b, 8)
    g.tube([(x0, d, z + h - .03), (x1, d, z + h - .03)], .016, b, 6)


# ================================================================================================= gardens that slide by (fn(g, x, r, k, y, ..) for skyline.Strip)
def terrace(g, x, r, k, y=0., w=1024, base=192, depth=3.2, wall=True):
    """long terrace: lawn, retaining wall with a clipped edge below it. base = screen line of its front edge"""
    a, b, z = x - w / core.S / 2, x + w / core.S / 2, Z(base, y)
    if wall:
        g.box(a, b, y, y + .3, z - 4, z, white('#a8b0c8', (.62 * k, .30 * k)))
        g.box(a, b, y - .05, y + .32, z - .02, z + .09 * k, white('#d4d9e8'))
        for i in range(int(w / 30)):                          # ivy hangs over it, trimmed
            u = a + (b - a) * (i + r.random()) / (w / 30)
            if r.random() < .5:
                g.leaves(u, y - .05, z - .5 * k, .22 * k, .55 * k, leaf('#2c6a4c', '#4a8a5a'), 26, .07 * k)
    g.box(a, b, y + .28, y + depth, z - .4, z + .01, leaf('#2f6a46', '#3f7a50'))
    g.box(a, b, y + depth - .35, y + depth, z, z + .82 * k, leaf('#245840', '#38744e'))


def villa_roof(g, x, r, k, y=0., w=110, base=150):
    """the upper end of a villa: slate roof with chimneys, attic windows, sometimes a weathercock (a pig)"""
    e, W, z = k / .55, w / core.S, Z(base, y)
    a, b, h = x - W / 2, x + W / 2, r.uniform(.8, 1.25) * e
    wl, sl = white('#c4cbde'), tiles(r.choice(('#4a5a84', '#54507e', '#465f7a')), .16 * e, .10 * e, '#2c3654', .5, .2, .5, .22)
    g.box(a + .1, b - .1, y, y + 1.4 * e, z - 1.6, z, wl)
    g.box(a, b, y - .06, y + 1.4 * e, z, z + .07 * e, white('#eef0f6'))
    q = h * .75
    g.poly([(a, y - .05, z + .07 * e), (b, y - .05, z + .07 * e), (b - q, y + .8 * e, z + h), (a + q, y + .8 * e, z + h)], sl)
    for s_, p in ((a, a + q), (b, b - q)):
        t = [(s_, y - .05, z + .07 * e), (p, y + .8 * e, z + h), (s_, y + 1.4 * e, z + .07 * e)]
        g.poly(t if s_ == b else t[::-1], sl)
    g.tube([(a + q, y + .8 * e, z + h), (b - q, y + .8 * e, z + h)], .035 * e, white('#d8dcea'), 6)
    for i in range(max(2, int(W / (1.0 * e)))):               # attic windows and the row under the eaves
        u = a + W * (i + .5) / max(2, int(W / (1.0 * e)))
        on = r.random() < .55
        g.quad(u - .10 * e, u + .10 * e, z - .42 * e, z - .10 * e, y - .006, emit('#ffd49a', 2., 1.5) if on else flat('#24305a', .3))
        if i % 2 == 0:
            zz = z + h * .34
            g.box(u - .15 * e, u + .15 * e, y + .06 * e, y + .5 * e, zz - .10 * e, zz + .22 * e, wl)
            g.quad(u - .09 * e, u + .09 * e, zz - .04 * e, zz + .16 * e, y + .055 * e, emit('#ffd49a', 2., 1.5) if r.random() < .5 else flat('#24305a', .3))
            g.prism([(y + .0, zz + .22 * e), (y + .5 * e, zz + .34 * e), (y + .5 * e, zz + .22 * e)][::-1], u - .19 * e, u + .19 * e, sl)
    c = r.choice((a + q + .2, b - q - .2))
    g.box(c - .13 * e, c + .13 * e, y + .7 * e, y + .95 * e, z + h * .7, z + h + .45 * e, wl)
    g.lathe([(.06 * e, 0), (.045 * e, .16 * e)], c, y + .82 * e, z + h + .45 * e, flat('#b87a5a'), 8)
    if r.random() < .35:
        u, m = x, flat('#e0b050', .5)
        g.tube([(u, y + .8 * e, z + h), (u, y + .8 * e, z + h + .5 * e)], .012 * e, m, 4)
        g.ball(u, y + .8 * e, z + h + .58 * e, .09 * e, m, 10, rz=.062 * e)
        g.ball(u + .09 * e, y + .8 * e, z + h + .60 * e, .045 * e, m, 8)
        for s_ in (-.05, .05):
            g.tube([(u + s_ * e, y + .8 * e, z + h + .54 * e), (u + s_ * e, y + .8 * e, z + h + .48 * e)], .012 * e, m, 4)


def garden(g, x, r, k, y=0., w=156, base=192, kind='table'):
    """one garden on a terrace. kind: table (laid for two, nobody), gardener (asleep in his barrow), dog (cannot believe it), pool (with one shoe), washing
    (bloomers of a large lady), kitchen (warm window), topiary (three balls and a duck), swing"""
    W, z, d = w / core.S, Z(base, y) + .01, y + 1.2 * k
    P = lambda a, b=0., c=0.: (x + a * k, d + b * k, z + c * k)
    wh, wrm = white('#eef0f6'), emit('#ffd090', 4, 2.4)
    for sd in (-1, 1):                                        # a hedge or a cypress between neighbours
        u = x + sd * W * .5
        h = r.uniform(1.6, 2.6) * k
        g.lathe([(0, 0), (.24 * k, .15 * k), (.27 * k, h * .35), (.16 * k, h * .75), (0, h)], u, y + 1.8 * k, z, leaf('#1f5240', '#2f6a4c'), 12)
        g.tube([(u - sd * .5 * k, y + .5, z), (u - sd * .5 * k, y + .5, z + .50 * k)], .018, flat('#3a4468'), 6)
        g.ball(u - sd * .5 * k, y + .5, z + .56 * k, .07 * k, emit('#fff0d0', 4, 2.4), 10)
    tube = lambda pts, q, m, n=8: g.tube([P(*p) for p in pts], q * k, m, n)
    if kind == 'table':
        c = cloth('#f4f2ee')
        g.lathe([(.52 * k, 0), (.46 * k, .40 * k), (.46 * k, .42 * k), (0, .42 * k)], *P(0, 0, .30), c, 24)
        for sd in (-1, 1):
            tube([(sd * .30, -.1, .74), (sd * .30, -.1, .98)], .012, flat('#f8f4e8'))
            g.ball(*P(sd * .30, -.1, 1.02), .035 * k, emit('#ffc060', 12, 4.), 8, rz=.055 * k)
            g.ball(*P(sd * .16, -.22, .74), .12 * k, chrome(), 16, rz=.10 * k)
            m = flat('#e8ecf4', .5)
            for e in (-.16, .16):
                tube([(sd * .85 + e, .1, 0), (sd * .85 + e, .1, .46)], .018, m)
            g.box(P(sd * .85 - .2)[0], P(sd * .85 + .2)[0], d - .1 * k, d + .25 * k, z + .44 * k, z + .48 * k, cloth(VELVET))
            tube([(sd * 1.02, .1, .46), (sd * 1.08, .1, 1.02), (sd * 1.0, .1, 1.10)], .02, m)
        g.lathe([(.04 * k, 0), (.05 * k, .14 * k), (.02 * k, .24 * k)], *P(0, .1, .72), flat('#3a8a6a', .2), 10)
        g.leaves(*P(0, .1, .94), .09 * k, .14 * k, leaf('#d84a5a', '#e87a8a'), 24, .05 * k)
        sp.halo(P(0)[0], P(0, 0, 1.0)[2], .8 * k, '#ffc070', .30, d - .7 * k)
    elif kind == 'gardener':
        bw, sk_, sh = paint('#5a8a5a', .5, .4), flat('#d8a07a', .8), cloth('#4a5a8a')
        g.slab([P(-.62, 0, .30)[::2], P(.40, 0, .22)[::2], P(.62, 0, .62)[::2], P(-.80, 0, .62)[::2]], d - .28 * k, d + .28 * k, bw)
        g.ring(P(.74)[0], 0, z + .18 * k, .13 * k, .18 * k, d - .04 * k, d + .04 * k, rubber(), 20)
        for q in (-.3, .3):
            tube([(.70, q * .7, .18), (-.70, q, .50), (-1.10, q, .60)], .022, wood('#a8784a'))
        tube([(-.5, 0, 0), (-.45, 0, .32)], .02, iron())
        tube([(-.52, -.05, .82), (.05, -.05, .70), (.30, -.05, .74)], .16, sh, 12)                                         # the man
        tube([(.30, -.12, .76), (.62, -.14, .86), (1.02, -.14, .66)], .085, cloth('#6a5a48'), 10)
        tube([(.30, .06, .76), (.66, .05, .98), (1.06, .05, .84)], .085, cloth('#6a5a48'), 10)
        for a, b in ((1.06, .64), (1.10, .84)):
            g.ball(*P(a, -.1, b + .05), .10 * k, flat('#3a2a24', .6), 10, rz=.15 * k)
        g.ball(*P(-.72, -.05, .92), .15 * k, sk_, 14)
        g.lathe([(.27 * k, 0), (.26 * k, .03 * k), (.15 * k, .05 * k), (.13 * k, .16 * k), (0, .17 * k)], *P(-.70, -.10, .99), wood('#d8b468', tone=.1), 20)
        tube([(-.30, -.20, .86), (-.10, -.26, .60), (.02, -.24, .52)], .05, sh)
        g.ball(*P(.03, -.25, .50), .055 * k, sk_, 8)
        for i in range(6):
            g.leaves(*P(-1.6 + i * .14, .3, 0), .05 * k, .30 * k, leaf('#d8a0c8', '#f0c8e0'), 8, .05 * k)
    elif kind == 'dog':
        c, c2, bk = flat('#a8683c', .9), flat('#f4ead8', .9), flat('#1c1a24', .3)
        dd = y + .10                                          # paws on the edge of the wall, as near as he can come
        Q = lambda a, b, h: (x + a * k, dd + b * k, z + h * k)
        g.tube([Q(-.62, .25, .34), Q(-.1, .18, .52), Q(.12, .06, .86)], .19 * k, c, 14)
        g.tube([Q(-.55, .25, .30), Q(-.60, .25, 0)], .085 * k, c, 8)
        g.tube([Q(-.74, .25, .40), Q(-.98, .22, .66), Q(-.94, .2, .92)], .035 * k, c, 6)
        for a in (.06, .28):
            g.tube([Q(a, .02, .66), Q(a + .05, -.12, .14)], .062 * k, c, 8)
            g.ball(*Q(a + .06, -.16, .13), .08 * k, c2, 10, rz=.055 * k)
        g.ball(*Q(.14, -.04, .78), .12 * k, c2, 12, rz=.20 * k)
        g.ball(*Q(.18, 0, 1.18), .215 * k, c, 18)
        g.ball(*Q(.19, -.17, 1.10), .115 * k, c2, 14, rz=.085 * k)
        g.ball(*Q(.19, -.28, 1.145), .042 * k, bk, 10)
        g.ball(*Q(.19, -.19, .985), .062 * k, flat('#6a2430', .7), 10, rz=.075 * k)                                        # the mouth stays open
        for sd in (-1, 1):
            g.ball(*Q(.18 + sd * .088, -.185, 1.235), .060 * k, flat('#ffffff', .4), 12)
            g.ball(*Q(.18 + sd * .085, -.238, 1.24), .026 * k, bk, 8)
            g.slab([(Q(.18 + sd * .10, 0, 0)[0], Q(0, 0, 1.36)[2]), (Q(.18 + sd * .24, 0, 0)[0], Q(0, 0, 1.32)[2]), (Q(.18 + sd * .25, 0, 0)[0], Q(0, 0, 1.60)[2])][::sd], dd - .02, dd + .03 * k, c)
        g.lathe([(.16 * k, 0), (.17 * k, .05 * k)], *Q(.15, 0, .93), flat('#c83a4a', .5), 14)
        g.box(x - 1.9 * k, x - 1.2 * k, d, d + .7 * k, z, z + .55 * k, wh)                                                  # his house is a small white house
        g.prism([(d - .06 * k, z + .55 * k), (d + .35 * k, z + .85 * k), (d + .76 * k, z + .55 * k)][::-1], x - 1.98 * k, x - 1.12 * k, flat('#4a5a84', .6))
        g.quad(x - 1.70 * k, x - 1.40 * k, z, z + .36 * k, d - .004, bk)
    elif kind == 'pool':
        g.box(x - 1.9 * k, x + 1.9 * k, y + .5 * k, y + 2.6 * k, z - .02, z + .05 * k, wh)
        g.quadz(x - 1.72 * k, x + 1.72 * k, y + .68 * k, y + 2.42 * k, z + .055 * k, emit('#48d0e4', 1.7, 1.05))
        for i in range(12):                                   # light on the water
            a, b = x + r.uniform(-1.5, 1.2) * k, y + r.uniform(.8, 2.3) * k
            g.quadz(a, a + r.uniform(.2, .6) * k, b, b + .05 * k, z + .062 * k, emit('#c8fbff', 2.4, 1.5))
        for q in (0, .28):
            tube([(1.45, -.3 + q, .05), (1.45, -.3 + q, .55), (1.25, -.3 + q, .70), (1.12, -.3 + q, .5), (1.12, -.3 + q, .1)], .022, chrome())
        m = flat('#d83a5a', .35)                              # one shoe
        g.slab([(x - .60 * k, z + .06 * k), (x - .28 * k, z + .06 * k), (x - .30 * k, z + .12 * k), (x - .48 * k, z + .16 * k), (x - .60 * k, z + .26 * k), (x - .66 * k, z + .24 * k)], y + .50 * k, y + .60 * k, m)
        g.box(x - .635 * k, x - .605 * k, y + .54 * k, y + .57 * k, z + .05 * k, z + .22 * k, m)
        sp.halo(x, z + .3 * k, 1.9 * k, '#58d8f0', .26, y + .45 * k, flat_=.4)
    elif kind == 'washing':
        for sd in (-1.7, 1.7):
            tube([(sd, .4, 0), (sd, .4, 1.55)], .03, wood('#8a6a4a'))
        tube([(-1.7 + 3.4 * i / 14, .4, 1.5 - .5 * (i / 14) * (1 - i / 14)) for i in range(15)], .008, flat('#e8e4dc'), 4)
        n0 = len(g.v)
        garment(g, x - 1.25 * k, d + .4 * k, z + 1.42 * k, 'towel', '#f0e8e0')
        garment(g, x + 1.35 * k, d + .4 * k, z + 1.42 * k, 'sock', '#d84a4a')
        garment(g, x + 1.05 * k, d + .4 * k, z + 1.40 * k, 'sock', '#4a8a6a')
        c, zz = cloth('#f4dce0', '#f8f0ee', .07), z + 1.38 * k                                                             # bloomers, magnificent
        g.sheet(lambda s_, t: (x - .15 * k + (s_ - .5) * (.95 + .35 * t) * k, d + (.40 + .05 * math.sin(s_ * 14)) * k, zz - .42 * t * k), 14, 2, c)
        for sd in (-1, 1):
            g.sheet(lambda s_, t, q=sd: (x - .15 * k + (q * .33 + (s_ - .5) * (.60 - .22 * t)) * k, d + (.40 + .05 * math.sin(s_ * 9 + q)) * k, zz - (.42 + .42 * t) * k), 10, 2, c)
        tube([(.2, .1, .30), (.8, .1, .30)], .001, wh)
        g.lathe([(.26 * k, 0), (.32 * k, .24 * k), (0, .22 * k)], *P(.6, -.1, 0), wood('#c89a5a', tone=.2), 16)
    elif kind == 'kitchen':
        g.box(x - 1.7 * k, x + 1.7 * k, d + .2 * k, d + .9 * k, z, z + 1.9 * k, white('#cfd5e4'))
        g.box(x - 1.8 * k, x + 1.8 * k, d + .1 * k, d + .9 * k, z + 1.9 * k, z + 2.0 * k, wh)
        a, b, zz = x - .95 * k, x + .55 * k, z + .72 * k
        g.quad(a, b, zz, zz + .86 * k, d + .19 * k, emit('#ffb860', 2.6, 1.7))
        for i in range(5):                                    # pans in the light
            u = a + (b - a) * (i + .5) / 5
            g.lathe([((.05 + .02 * (i % 3)) * k, 0), (0, 0)], u, d + .18 * k, zz + .62 * k, flat('#8a4a24', .5), 12, 'y')
            g.quad(u - .008 * k, u + .008 * k, zz + .66 * k, zz + .80 * k, d + .178 * k, flat('#6a3a20', .5))
        g.lathe([(.13 * k, 0), (.15 * k, .22 * k), (.07 * k, .42 * k)], x - .1 * k, d + .1 * k, zz, flat('#5a3020', .8), 12)          # the cook against it
        g.ball(x - .1 * k, d + .1 * k, zz + .50 * k, .095 * k, flat('#5a3020', .8), 12)
        g.lathe([(.085 * k, 0), (.13 * k, .14 * k), (0, .17 * k)], x - .1 * k, d + .1 * k, zz + .56 * k, flat('#f0c890', .8), 12)
        for u in (a, (a + b) / 2, b):
            g.box(u - .025 * k, u + .025 * k, d + .06 * k, d + .1 * k, zz, zz + .86 * k, wh)
        g.box(a - .08 * k, b + .08 * k, d - .02 * k, d + .2 * k, zz - .07 * k, zz, wh)
        for i in range(3):
            soup_tin(g, a + (.2 + i * .5) * k, d + .02 * k, zz, i)
        g.box(x + .85 * k, x + 1.45 * k, d + .16 * k, d + .2 * k, z, z + 1.45 * k, paint('#4a7a8a'))
        sp.halo(x - .2 * k, zz + .4 * k, 1.5 * k, '#ffb870', .30, d - .5 * k)
    elif kind == 'topiary':
        lf = leaf('#2c6a4a', '#4a8a58')
        for i, u in enumerate((-1.5, -.6, .3)):
            g.box(x + (u - .2) * k, x + (u + .2) * k, d - .2 * k, d + .2 * k, z, z + .30 * k, wh)
            g.ball(*P(u, 0, .66), .30 * k, lf, 18)
        g.box(x + 1.15 * k, x + 1.55 * k, d - .2 * k, d + .2 * k, z, z + .30 * k, wh)                                        # the fourth has been cut by somebody else
        g.ball(*P(1.32, 0, .56), .34 * k, lf, 18, rz=.22 * k)
        g.tube([P(1.52, 0, .62), P(1.60, 0, .92)], .10 * k, lf, 10)
        g.ball(*P(1.62, 0, 1.0), .15 * k, lf, 14)
        g.ball(*P(1.80, 0, .98), .10 * k, lf, 10, rz=.04 * k)
        g.slab([(x + 1.0 * k, z + .60 * k), (x + 1.16 * k, z + .52 * k), (x + 1.14 * k, z + .70 * k), (x + .94 * k, z + .84 * k)], d - .06 * k, d + .06 * k, lf)
    else:                                                     # swing under a tree
        tube([(.9, .5, 0), (.85, .5, 1.3), (.5, .5, 1.9)], .10, wood('#6a4a38'), 10)
        tube([(.85, .5, 1.35), (-.6, .45, 1.72)], .06, wood('#6a4a38'), 8)
        for a, b, q in ((-.35, 2.05, .42), (.25, 2.3, .55), (.95, 2.1, .50), (.5, 1.95, .42), (1.35, 1.85, .32)):
            g.ball(*P(a, .55, b), q * k, leaf('#2c6a4a', '#4a8a58'), 12)
        g.leaves(*P(.4, .3, 1.7), 1.15 * k, .95 * k, leaf('#2c6a4a', '#4a8a58'), 160, .11 * k)
        for q in (-.28, .16):
            tube([(q, .40, 1.62), (q, .40, .50)], .010, flat('#e8dcc0'), 4)
        g.box(x - .36 * k, x + .24 * k, d + .30 * k, d + .52 * k, z + .47 * k, z + .50 * k, wood('#c84a3a'))
        g.ball(*P(-.06, .42, .60), .10 * k, flat('#b8784a', .9), 12)                                                        # a bear has the first turn
        g.ball(*P(-.06, .38, .76), .075 * k, flat('#b8784a', .9), 12)
        for sd in (-1, 1):
            g.ball(*P(-.06 + sd * .06, .40, .83), .03 * k, flat('#b8784a', .9), 8)


# ================================================================================================= the Plaza: ground, light, edge
@art2d.cached
def _view(hour, names, v):
    """the painted layers one over the other, for wet stone to look at"""
    import numpy as np
    out = None
    for q in uptown.pick(hour, *names):
        if not q.get('painted'):
            continue
        a = getattr(uptown, q['fn'])(1024, -28, 388, 1.)
        out = a if out is None else np.concatenate([out[..., :3] * (1 - a[..., 3:]) + a[..., :3] * a[..., 3:], np.ones_like(out[..., 3:])], -1)
    return Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype('uint8'))


def mirror_sky(K, back=3.4, names=('sky', 'city_below', 'cloud'), k=.62, u0=None, u1=None):
    """hangs sky, city and cloud unseen behind the set, so that wet stone and glass mirror them. back = metres behind the wall line: the horizon then
    stands on its head at screen line 316 - 17.3 * back (3.4: line 257). Nothing of it is in the picture itself"""
    src = open(uptown.__file__, 'rb').read()
    path = _view('late' if _late(K) else 'blue', tuple(names), hash(src[:0]) + len(src))
    a, b = st.ends(K)
    a, b = a if u0 is None else u0, b if u1 is None else u1
    x0, h = math.floor(a / 1024) * 1024, 416 / 26.63
    while x0 < b:
        o = geo.card(path, X(x0 + 512), Z(180, back), X(1024), h, y=back, name='skymirror')
        o.data.materials[0] = backdrop(path, k)
        o.visible_camera = o.visible_diffuse = o.visible_shadow = o.visible_transmission = False
        x0 += 1024


def ground(K, wet=1., kind='granite', sky=True, u0=None, u1=None, names=('sky', 'city_below', 'cloud'), back=3.4, y0=None):
    """the floor of the Plaza. kind='granite' (black) or 'white'; wet 0 = dry, 1 = a skin of water in which everything stands on its head, people too
    (K.puddle). sky=True also mirrors the painted sky and the city (see mirror_sky); y0 = far edge line, None = the wall line"""
    a, b = st.ends(K)
    a, b = a if u0 is None else u0, b if u1 is None else u1
    c = '#191b26' if kind == 'granite' else '#8f96a8'
    g = G('ground')
    g.box(X(a), X(b), D(400), .3 if y0 is None else D(y0), -.4, 0, wetstone(c, 1.8, 5.2, wet))
    g.build()
    if wet > .3 and sky:
        mirror_sky(K, back, names)
    if wet > .2:
        K.puddle(max(a, 0), 216, min(b, K.W) - max(a, 0), 128, round(.30 * wet, 2))


def slots(K, us, y=219.6, w=34, on=None, power=46, warm=False):
    """light slots in the paving that wash the wall behind them, nobody can find the lamp. us = their middles, w = length; on=None: out when it is late"""
    on = not _late(K) if on is None else on
    g = G('slots noink')
    c = '#dce8ff' if not warm else KITCHEN
    for i, u in enumerate(us):
        g.quadz(X(u - w / 2 - 1), X(u + w / 2 + 1), D(y + 1.1), D(y - 1.1), .004, tin())
        g.quadz(X(u - w / 2), X(u + w / 2), D(y + .55), D(y - .55), .008, emit(c, 7, 2.6) if on else flat('#0c0c14', .2))
        if on:
            K.glow(u, y - 14, 34, c, .10)
            if i % 2 == 0 or len(us) < 4:
                o = light('AREA', (X(u + (w * .9 if len(us) >= 4 else 0)), D(y) - .05, .06), power * (2 if len(us) >= 4 else 1), c, X(w * (2.4 if len(us) >= 4 else 1.)), (math.radians(158), 0, 0), .2)
                o.visible_glossy = False
    g.build()


def edge(K, u0=0, u1=1920, gaps=(), h=1.02, sign=None):
    """the edge of the hill: a low granite kerb with a glass balustrade and a steel handrail on the wall line; behind it nothing but air.
    gaps = [(x0, x1), ...] where something else stands. sign = x of the small plate THE VIEW IS PRIVATE"""
    g, m, t = G('edge'), black('#262732'), tin()
    parts, a = [], u0
    for p, q in sorted(gaps):
        parts.append((a, p))
        a = q
    for a, b in parts + [(a, u1)]:
        if b - a < 6:
            continue
        g.box(X(a), X(b), 0, .35, -.3, .16, m)
        n = max(1, round((b - a) / 42))
        for i in range(n):
            p, q = X(a + (b - a) * i / n) + .03, X(a + (b - a) * (i + 1) / n) - .03
            g.quad(p, q, .20, h - .04, .16, glass('#dce8f4', .05, .02, 0.))
            g.box(p, q, .15, .17, h - .045, h - .03, emit('#cfe0ff', 1.2, .9) if not _late(K) else t)
            for e in (p + .12, q - .12):
                g.box(e - .03, e + .03, .12, .20, .10, .34, t)
        g.tube([(X(a), .16, h), (X(b), .16, h)], .030, t, 8)
    if sign is not None:
        _plate(g, X(sign), .70, .96, .22, 'THE VIEW IS PRIVATE', .13, '#26304a', white('#f4f6fa'), FIRM)
    g.build()


# ================================================================================================= fountain and pond
def _spray(K, name, x, d, z, h, rad, on, seed, jets=8, frames=4, clip=True, apart=False):
    """one group of jets: a tall one and its ring; every pose shows the drops a little further on their way"""
    if not on:
        return
    r = random.Random(seed)
    way, foam = [], []
    for j in range(jets * 3):
        a = 2 * math.pi * j / (jets * 3)
        tall = j % 3 == 0
        way.append((a, h * (1. if tall else .58) * r.uniform(.92, 1.05), rad * (.30 if tall else 1.) * r.uniform(.85, 1.1), r.random()))
    m, m2 = emit('#e8f4ff', 1.3, 1.15), emit('#9cc4f4', .9, .75)
    obs = []
    for f_ in range(frames):
        g = G('spray noink flat')
        for a, hh, q, ph in way:
            n = 8
            for i in range(n):                                # broken into flying pieces
                t0 = (i + (ph + f_ / frames) % 1.) / n
                t1 = min(t0 + .84 / n, 1.)
                pts = []
                for k in range(3):
                    t = t0 + (t1 - t0) * k / 2
                    pts.append((x + math.cos(a) * q * t, d + math.sin(a) * q * t * .9, z + hh * 4 * t * (1 - t)))
                th = .020 + .010 * t0 if a else .03
                g.tube(pts, [th * .5, th * 1.1, th * .4], m if t0 < .6 else m2, 3, False)
            for _ in range(1):                                # where it lands
                b, e = x + math.cos(a) * q + r.uniform(-.10, .10), d + math.sin(a) * q * .9 + r.uniform(-.06, .06)
                g.ball(b, e, z + r.uniform(.02, .16), r.uniform(.012, .026), m, 5)
        obs.append(g.build())

    def pose(k):
        for j, o in enumerate(obs):
            o.hide_render = j != max(k, 0)
            o.visible_camera = k >= 0                         # -1: not in the picture of the room, but the wet floor sees them
        if apart:
            mist.hide_render = k < 0
    if apart:                                                 # the lit haze belongs to the jets, narrow enough for their cells
        mist = sp.halo(x, z + h * .40, rad + .16, '#cfe2ff', .26, d + .5, p=1.4, flat_=min(1.5, h * .62 / (rad + .16)))
    u = U(x)
    y1 = SY(z, d) + 6
    if clip:
        K.anim(name, (u - rad * 28 - 7, u + rad * 28 + 7, SY(z + h * 1.06, d) - 2, min(y1, 217)), frames, 9, pose, extra=apart)
    else:
        pose(0)
    if not apart:
        sp.halo(x, z + h * .40, h * .72, '#cfe2ff', .26, d + .5, p=1.4)


def fountain(K, u0=760, u1=1120, groups=4, h=2.9, on=None, boat=False, depth=2.5, apart=False):
    """the fountain of the Plaza: a long black basin whose rim is one sheet of falling water, `groups` groups of jets (K.anim) lit from under the water.
    on=None: still and dark when it is late. boat=True: a paper boat has been launched (act4_done). h = height of the tallest jet in metres.
    apart=True: the picture itself has no jets, only their mirror image in the floor, so that a story state can move them"""
    on = not _late(K) if on is None else on
    g, m, x0, x1 = G('fountain'), black('#22242e', .06), X(u0), X(u1)
    zr = .50
    g.box(x0 - .06, x1 + .06, -.18, depth + .3, 0, .10, m)                                                                 # a step, a recess, the basin that seems to float
    g.box(x0 + .10, x1 - .10, -.02, depth, .10, .20, flat('#0a0a12', .5))
    g.box(x0, x1, -.14, depth + .2, .20, zr - .02, m)
    s = Sh('basin')
    rp = s.noise(s.vec(s.mul(s.xyz(s.pos())[0], 1.), s.mul(s.xyz(s.pos())[1], .55)), 5.5 if on else 1.2, 3)
    wt_ = s.pbr(lin('#142c4c'), .03, spec=1., normal=s.bump(rp, .22 if on else .02, .03), emit=s.mix(s.smooth(rp, .52, .66), lin('#1c4a86'), lin('#8cc0f8')), estr=.34 if on else 0.)
    g.box(x0 + .05, x1 - .05, -.12, depth + .15, zr - .02, zr, wt_)
    g.box(x0, x1, depth + .0, depth + .26, zr - .02, zr + .10, m)
    g.box(x0, x1, depth - .02, depth - .0, zr, zr + .06, emit('#a8c8f4', 1., .7) if on else m)
    g.box(x0, x1, -.15, -.139, .22, zr, _film() if on else m)                                                              # the falling sheet
    for i in range(int((u1 - u0) / 3)):                       # threads in it
        if on:
            u = x0 + (x1 - x0) * (i + K.rng.random()) / int((u1 - u0) / 3)
            g.quad(u, u + .02, .22, zr, -.156, emit('#c8dcff', .8, .6))
    g.build()
    n = groups
    for i in range(n):
        u = u0 + (u1 - u0) * (i + .5) / n
        x, d = X(u), depth * .45
        q = G('nozzle')
        q.lathe([(.05, 0), (.03, .09), (0, .09)], x, d, zr, tin(), 10)
        if on:
            q.lathe([(.30, .004), (0, .004)], x, d, zr, emit('#d8ecff', 3, 1.9), 20)
            q.lathe([(.62, .002), (0, .002)], x, d, zr, emit('#5a9ae8', 1.2, .9), 24)
        q.build()
        _spray(K, f'jets{i}', x, d, zr, h * (1. if i % 3 else .80), min(1.25, X((u1 - u0) / n) * .40), on, 5 + i, apart=apart)
        if on:
            K.glow(u, 172, 56, '#cfe2ff', .15)
            if i % 2 == 0 and n > 1:
                bulb(X(u + (u1 - u0) / n / 2), d - .6, 1.5, 70, '#cfe4ff', .5)
    if on:
        K.add_ambient('water_shimmer', (u0 + u1) / 2, 202, w=u1 - u0, h=12, rate=2)       # x, y = the middle
    if boat:
        with grab() as o:
            q, u = G('paperboat'), u0 + 44
            paper_boat(q, X(u), .20, zr)
            q.build()
        K.sprite('paperboat', 'drift', u, SY(zr, .2), o, to=[(u1 - u0) * .62, 2], period=34, bob=[1.2, 2.6, 5])


@cached
def _film():
    s = Sh('film')
    u, v = s.xyz(s.uv())[0], s.xyz(s.uv())[1]
    n = s.noise(s.vec(s.mul(u, 9.), s.mul(v, .8)), 2., 4)
    return s.pbr(s.mix(n, lin('#2c4a78'), lin('#8fb4e4')), .12, emit=s.mix(s.smooth(n, .42, .66), lin('#16305c'), lin('#a8ccff')), estr=.55, spec=.8)


def paper_boat(g, x, y, z, k=1.):
    """a boat folded from the Bellwether Post"""
    m = flat('#f0ece0', .8)
    g.slab([(x - .16 * k, z), (x + .16 * k, z), (x + .27 * k, z + .15 * k), (x - .27 * k, z + .15 * k)], y - .05, y + .05, m)
    g.slab([(x - .11 * k, z + .13 * k), (x + .11 * k, z + .13 * k), (x, z + .34 * k)], y - .01, y + .01, m)
    for i in range(3):
        g.box(x - .13 * k, x + .13 * k, y - .053, y - .051, z + (.04 + .03 * i) * k, z + (.048 + .03 * i) * k, flat('#6a6a78'))


def pond(K, u0=1310, u1=1400, duck=False):
    """WATER BY APPOINTMENT: a small perfectly square pond, perfectly still, three perfect stones, one lily that has been told where to float, a rope on
    posts (the sign itself is a prop). duck=True: somebody has come without calling ahead"""
    g, x0, x1 = G('pond'), X(u0), X(u1)
    rim = white('#e4e8f0')
    g.box(x0, x1, -.16, 0., 0, .20, rim)
    g.box(x0, x1, 2.7, 2.9, 0, .20, rim)
    for a, b in ((x0, x0 + .16), (x1 - .16, x1)):
        g.box(a, b, 0., 2.7, 0, .20, rim)
    s = Sh('still')
    g.box(x0 + .16, x1 - .16, 0., 2.7, .02, .14, s.pbr(lin('#0e2438'), .015, spec=1., emit=lin('#1e4a6a'), estr=.10))
    w = x1 - x0
    for i in range(3):
        g.lathe([(.17, 0), (.19, .06), (.15, .10), (0, .11)], x0 + w * (.30 + .17 * i), .5 + .55 * i, .125, white('#aab2c4'), 18)
    x = x0 + w * .76
    g.lathe([(0, 0), (.20, .0), (.21, .012), (0, .012)], x, .55, .142, leaf('#3a7a54', '#4a8a5a'), 16)
    for i in range(10):
        a = i * .628
        g.poly([(x, .55, .155), (x + .10 * math.cos(a - .25), .55 + .10 * math.sin(a - .25), .20), (x + .16 * math.cos(a), .55 + .16 * math.sin(a), .27), (x + .10 * math.cos(a + .25), .55 + .10 * math.sin(a + .25), .20)], flat('#f8f0fa', .5))
    b = gilt()
    for a in (x0 + .1, (x0 + x1) / 2, x1 - .1):               # brass posts and a velvet rope behind it: nobody comes from there either
        g.lathe([(.05, 0), (.02, .03), (.018, .72), (.04, .76), (0, .80)], a, 2.8, .20, b, 12)
    for a, c in ((x0 + .1, (x0 + x1) / 2), ((x0 + x1) / 2, x1 - .1)):
        g.tube([(a + (c - a) * i / 12, 2.78, .92 - .22 * (1 - (2 * i / 12 - 1) ** 2)) for i in range(13)], .028, cloth(VELVET), 8)
    if duck:
        x, m = x0 + w * .52, flat('#f4f2ea', .8)
        g.ball(x, 1.0, .22, .20, m, 16, rz=.12)
        g.ball(x + .17, 1.0, .42, .085, m, 12)
        g.tube([(x + .13, 1.0, .26), (x + .17, 1.0, .40)], .05, m, 8)
        g.ball(x + .27, 1.0, .41, .05, flat('#f0a030', .5), 8, rz=.02)
        g.ball(x + .20, .925, .445, .014, flat('#1a1820'), 6)
        g.poly([(x - .18, 1.0, .25), (x - .30, 1.0, .38), (x - .12, 1.0, .33)], m)
    g.build()
    K.puddle(u0, 196, u1 - u0, 16, .2)


# ================================================================================================= columns, flags, the tree in a corset
def column_(K, us, d=.6, h=12., r=.42):
    """tall granite columns without a top: they go up out of the picture. d = metres behind the wall line. (The six of the Plaza are props)"""
    g, m, t = G('column'), black('#3a3c48', .12), gilt()
    g.box(-r * 1.3, r * 1.3, -r * 1.3, r * 1.3, 0, .16, black('#24252e'))
    g.lathe([(r * 1.2, 0), (r * 1.22, .05), (r * 1.18, .12), (r * 1.04, .17), (r, .24)], 0, 0, .16, t, 36)
    g.lathe([(r, .0), (r, h)], 0, 0, .40, m, 40)
    for z in (1.6, 1.64):
        g.lathe([(r * 1.012, 0), (r * 1.012, .015)], 0, 0, z, t, 36)
    return g.build([(X(u), d, 0.) for u in us])


@art2d.cached
def _flagpic(v=5):
    """slate grey, and on it a white crescent lying on its back like a dish cover: nobody has ever asked whose flag it is"""
    W, H = 300, 200
    im = Image.new('RGBA', (W, H), '#59657e')
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 58, H], fill='#8f9cb4')
    d.pieslice([104, 34, 250, 180], 180, 360, fill='#f2f5fa')
    d.pieslice([128, 66, 226, 164], 180, 360, fill='#59657e')
    d.text((177, 142), 'greyline', font=art2d.font(FIRM, 42), fill='#f2f5fa', anchor='mm')
    return im


def flags(K, us=(40, 88, 136, 184, 232, 280), top=34, d=.7, w=1.35, on=None):
    """flagpoles with the same flag on every one; they turn together, in the same second (K.anim, same frames). us = the poles, top = screen line of
    their tips, d = metres behind the wall line. When it is late they hang"""
    hang = _late(K) if on is None else not on
    m, path = tin(), _flagpic()
    zt = Z(top, d)
    for i, u in enumerate(us):
        g, x = G('flagpole'), X(u)
        g.lathe([(.16, 0), (.17, .04), (.08, .12), (.05, .3)], x, d, 0, m, 16)
        g.tube([(x, d, .2), (x, d, zt)], [.045, .028], m, 10)
        g.ball(x, d, zt + .06, .07, gilt(), 12)
        g.build()
        obs = []
        for f_ in range(1 if hang else 4):
            nu, h = 14, w * .66
            v = []
            for a in range(nu + 1):
                t = a / nu
                if hang:
                    v.append((x + .04 + .20 * t + .03 * math.sin(t * 12), d + .06 * math.sin(t * 14), -.62 * h * t ** .7))
                else:
                    wv = math.sin(t * 7.5 - f_ * math.pi / 2)
                    v.append((x + .04 + w * t * (1 - .06 * abs(wv)), d + .16 * t * wv, -.10 * t * t + .07 * t * wv))
            import bpy
            me = bpy.data.meshes.new('flag')
            z0 = zt - .10
            vs = [(px, py, z0 + pz) for px, py, pz in v] + [(px, py, z0 + pz - h * (1 if not hang else 1.1)) for px, py, pz in v]
            fs = [(a + nu + 1, a + nu + 2, a + 1, a) for a in range(nu)]
            me.from_pydata(vs, [], fs)
            uv = me.uv_layers.new()
            for a in range(nu):
                for j, (p, q) in enumerate(((a / nu, 0), ((a + 1) / nu, 0), ((a + 1) / nu, 1), (a / nu, 1))):
                    uv.data[a * 4 + j].uv = (p, q)
            me.materials.append(picture(path, .9, .16))
            for p in me.polygons:
                p.use_smooth = True
            obs.append(geo.link(bpy.data.objects.new('flag sharp', me)))
        if not hang:
            def pose(k, o=tuple(obs)):
                for j, ob in enumerate(o):
                    ob.hide_render = j != k
            K.anim(f'flag{i}', (u - 2, u + w * 28 + 5, top - 4, top + 34), 4, 5, pose)


def corset_tree(K, u, y=217, h=3.6):
    """a young tree in a corset of steel: it grows exactly as wide as it is allowed to, except for one branch"""
    g, x, d = G('corset'), X(u), D(y) + .5
    t, wd, lf = tin(), wood('#6a5040'), leaf('#2f6a4e', '#5a9a68')
    g.box(x - .5, x + .5, d - .5, d + .5, 0, .30, black('#2a2c38'))
    g.quadz(x - .44, x + .44, d - .44, d + .44, .304, flat('#241c18'))
    g.tube([(x, d, .3), (x + .02, d, 1.6), (x, d, h - .9)], [.075, .06, .04], wd, 10)
    R0, z0 = .40, 1.35
    for i in range(12):                                       # the staves
        a = i * math.pi / 6
        c, s_ = math.cos(a), math.sin(a)
        g.tube([(x + .16 * c, d + .16 * s_, .30), (x + .20 * c, d + .20 * s_, z0 - .25), (x + R0 * c, d + R0 * s_, z0 + .25), (x + (R0 + .02) * c, d + (R0 + .02) * s_, h - .5), (x + .22 * c, d + .22 * s_, h)], .013, t, 5)
    for z, q in ((z0 + .25, R0), (z0 + .95, R0 + .02), (h - .5, R0 + .02), (h, .22), (.9, .19)):
        g.lathe([(q + .012, -.022), (q + .018, 0), (q + .012, .022)], x, d, z, t, 26)
    g.lathe([(0, 0), (.24, .05), (.355, .30), (.36, h - z0 - .60), (.18, h - z0 - .1), (0, h - z0)], x, d, z0, lf, 18)
    g.leaves(x, d - .12, z0 + .05, .33, h - z0 - .2, lf, 190, .07)
    g.tube([(x + .3, d - .1, z0 + 1.0), (x + .66, d - .2, z0 + 1.22), (x + .92, d - .2, z0 + 1.52)], [.02, .015, .008], wd, 6)     # the branch
    g.leaves(x + .80, d - .2, z0 + 1.12, .20, .42, leaf('#5aa050', '#8ac868'), 34, .08)
    _plate(g, x, .16, .62, .15, 'TREE', d - .5, '#26304a', white('#f4f6fa'), FIRM, .66)
    g.build()


# ================================================================================================= THE GRAND CRESCENT and its model
def model(K, x=17.8, d=1.6, z=.78, w=6.8, dp=1.7, toy=False, people=22):
    """the model of the white city on its table: a crescent of towers, a private beach with tiny umbrellas, trees, small white people without faces, and
    where the pier should be a grey ramp with a turning truck, LOADING BAY 4. x, d, z = middle, front edge and height of the table top in metres.
    toy=True: somebody has put a toy pier with a wheel on it (act4_done)"""
    r, g = random.Random(8), G('model')
    a, b, wh = x - w / 2, x + w / 2, white('#f4f6fa')
    base = black('#20222c')
    g.box(a - .10, b + .10, d - .08, d + dp + .08, z - .16, z - .02, base)
    for u in (a + .25, b - .25, x):
        g.box(u - .14, u + .14, d + .3, d + dp - .3, 0, z - .16, base)
    g.box(a, b, d, d + dp, z - .02, z, white('#dfe4ea'))
    sea_, sand, lawn = emit('#4ac4dc', .9, .75), flat('#f0dcae', .9), flat('#8ec49a', .9)
    # sea along the front, beach behind it, a promenade, then the crescent
    xr = b - w * .23                                          # the ramp begins here
    f = lambda u: d + .28 + .10 * math.sin((u - a) * 1.5) + .16 * ((u - x) / w * 2) ** 2
    n = 40
    for i in range(n):
        p, q = a + (xr - a) * i / n, a + (xr - a) * (i + 1) / n
        g.poly([(p, d + .01, z + .004), (q, d + .01, z + .004), (q, f(q), z + .004), (p, f(p), z + .004)], sea_)
        g.poly([(p, f(p), z + .006), (q, f(q), z + .006), (q, f(q) + .30, z + .010), (p, f(p) + .30, z + .010)], sand)
        g.poly([(p, f(p) + .30, z + .008), (q, f(q) + .30, z + .008), (q, d + dp - .02, z + .008), (p, d + dp - .02, z + .008)], lawn)
        g.poly([(p, f(p) - .012, z + .009), (q, f(q) - .012, z + .009), (q, f(q) + .010, z + .009), (p, f(p) + .010, z + .009)], flat('#ffffff'))
    win = nightglass()
    nt = 11
    for i in range(nt):                                       # towers: one house again and again, curved like a smile
        t = i / (nt - 1) * 2 - 1
        u = (a + xr) / 2 + t * (xr - a) * .455
        yy = d + dp - .34 - .50 * (1 - t * t) * 0 - .34 * t * t
        h = .46 + .50 * (1 - t * t)
        s_ = .175
        g.box(u - s_, u + s_, yy - .13, yy + .13, z, z + h, wh, front=win)
        for k in range(int(h / .085)):
            g.box(u - s_ - .015, u + s_ + .015, yy - .155, yy + .13, z + .05 + k * .085, z + .062 + k * .085, wh)
        g.box(u - s_ * .5, u + s_ * .5, yy - .06, yy + .08, z + h, z + h + .06, wh)
        g.box(u - .006, u + .006, yy - .006, yy + .006, z + h, z + h + .20, wh)
    for i in range(9):                                        # umbrellas, all open, all the same
        u = a + .25 + (xr - a - .5) * i / 8
        yy = f(u) + .13
        g.tube([(u, yy, z), (u, yy, z + .13)], .005, wh, 4)
        g.lathe([(.075, 0), (.045, .035), (0, .048)], u, yy, z + .115, flat('#ffffff' if i % 2 else '#7ab0e0', .7), 10)
        g.box(u + .06, u + .15, yy - .05, yy - .01, z + .012, z + .03, wh)
    for i in range(26):                                       # trees like pins
        u = a + .1 + (xr - a - .2) * (i + r.random() * .6) / 26
        yy = f(u) + r.choice((.38, .42, .62))
        g.tube([(u, yy, z), (u, yy, z + .07)], .005, wh, 4)
        g.ball(u, yy, z + .10, .038, flat('#4f9a70', .9), 8)
    m = flat('#fbfbff', .6)
    for i in range(people):                                   # the people: a body, a head, nothing on it
        u = a + .12 + (xr - a - .25) * (i + r.random() * .7) / people
        yy = f(u) + r.choice((.05, .22, .33, .35, .50))
        k = r.uniform(1.35, 1.6)
        g.lathe([(.020 * k, 0), (.030 * k, .05 * k), (.032 * k, .095 * k), (.012 * k, .125 * k)], u, yy, z + .008, m, 8)
        g.ball(u, yy, z + .155 * k, .026 * k, m, 8)
        if r.random() < .3:                                   # some carry a parcel, some hold hands with the next
            g.box(u + .03, u + .065, yy - .015, yy + .015, z + .05, z + .09, flat('#7ab0e0'))
    # LOADING BAY 4
    gr, gd = concrete('#8c9098', .5), flat('#5c616c', .9)
    g.box(xr, b, d + .0, d + dp - .02, z, z + .012, gd)
    g.prism([(d + .06, z + .012), (d + dp - .5, z + .012), (d + dp - .5, z + .20)], xr + .42, b - .34, gr)
    g.box(xr + .12, b - .12, d + dp - .5, d + dp - .06, z, z + .34, gr)
    for i in range(3):
        u = xr + .26 + i * .36
        g.box(u, u + .26, d + dp - .515, d + dp - .5, z + .03, z + .26, flat('#3e434e'))
    for i in range(5):
        g.box(xr + .05 + i * .30, xr + .20 + i * .30, d + .10, d + .13, z + .013, z + .015, flat('#e8c84a'))
    tx = xr + .24                                             # the truck
    g.box(tx - .15, tx + .13, d + .42, d + .56, z + .035, z + .17, flat('#c8ccd4', .6))
    g.box(tx + .135, tx + .22, d + .43, d + .55, z + .035, z + .13, flat('#e8ecf0', .5))
    for u in (tx - .09, tx + .17):
        g.lathe([(.026, 0), (.026, .02), (0, .02)], u, d + .43, z + .028, flat('#22222c'), 10, 'y')
    _plate(g, xr + (b - xr) / 2 - .02, z - .15, (b - xr) * 1.0, .27, 'LOADING BAY 4', d - .10, '#f4f6fa', flat('#4c515c', .5), CAPS, .80)
    _plate(g, (a + xr) / 2, z - .15, 1.7, .27, 'THE BEACH IS PRIVATE.\nSO IS THE SEA.', d - .10, '#26304a', wh, CAPS, .84)
    _plate(g, a + .34, z - .15, .52, .27, 'G.C.', d - .10, '#2a1c10', gilt(), FINE, .78)
    if toy:                                                   # wood, glue and a bottle top, crooked and four sizes too large
        red, wd = flat('#d8483a', .6), wood('#b8804a', tone=.3)
        u = xr + .10
        for i in range(9):
            g.box(u + i * .11, u + .10 + i * .11, d + .02, d + .30, z + .16, z + .18, wd)
            for yy in (d + .05, d + .27):
                g.tube([(u + .05 + i * .11, yy, z + .01), (u + .05 + i * .11, yy, z + .16)], .010, wd, 5)
        cx, cz = u + .72, z + .47
        g.ring(cx, 0, cz, .20, .225, d + .13, d + .16, red, 24)
        for i in range(8):
            e = i * math.pi / 4 + .2
            g.tube([(cx, d + .145, cz), (cx + .21 * math.cos(e), d + .145, cz + .21 * math.sin(e))], .008, red, 4)
            g.ball(cx + .22 * math.cos(e), d + .12, cz + .22 * math.sin(e), .030, flat(('#f0c040', '#4aa0b0', '#e87aa0')[i % 3], .5), 8)
        for sd in (-1, 1):
            g.tube([(cx, d + .11, cz), (cx + sd * .13, d + .11, z + .18)], .013, wd, 5)
        g.slab([(u + .08, z + .18), (u + .34, z + .18), (u + .34, z + .32), (u + .21, z + .42), (u + .08, z + .32)], d + .10, d + .20, flat('#f0c040', .6))
        for i, c in enumerate(('#e84a4a', '#4a8ad8', '#58b060', '#e8a040')):                                                # these have faces
            q = u + .10 + i * .13
            g.lathe([(.030, 0), (.034, .07), (.012, .12)], q, d + .05, z + .18, flat(c, .7), 8)
            g.ball(q, d + .05, z + .33, .036, flat('#e8b890', .7), 8)
            for sd in (-.012, .012):
                g.ball(q + sd, d + .016, z + .337, .006, flat('#1a1820'), 5)
    g.build()


@cached
def nightglass():
    """windows of the model's towers: every floor the same"""
    s = Sh('nightglass')
    p = s.xyz(s.pos())
    a = s.mul(s.lt(s.absv(s.sub(s.fract(s.ma('DIVIDE', p[0], .058)), .5)), .30), s.lt(s.absv(s.sub(s.fract(s.ma('DIVIDE', p[2], .085)), .5)), .30))
    return s.pbr(s.mix(a, lin('#eceff6'), lin('#7c9ac4')), .4, emit=s.mix(a, lin('#000000'), lin('#cfe4ff')), estr=.35)


def pavilion(K, u0=300, u1=700, label='THE GRAND CRESCENT', table=None, toy=False, on=None, visitor=False):
    """the glass pavilion of the Plaza: white roof like a sheet of paper, steel posts, the name on its edge (y 128 to 144), white light from nowhere, inside
    the model (table = x0, x1 of it; None = the middle half), a wall with the promise, one chair for the man who explains it. toy: see model. visitor=True
    puts a towns person with the nose at the glass"""
    on = not _late(K) if on is None else on
    m, x0, x1, dp = (u0 + u1) / 2, X(u0), X(u1), 2.9
    t0, t1 = table or (m - (u1 - u0) * .25, m + (u1 - u0) * .25)
    g, t, wh = G('pavilion'), tin('#d4d9e2'), white('#eceff6')
    zr = Z(144)
    g.box(x0 + .1, x1 - .1, .0, dp, 0, .14, black('#2a2c38'))                                                              # floor
    g.box(x0 + .14, x1 - .14, .05, dp, .14, .15, marble('#cfd4e0', '#a8b0c4', tile=(1.2, 2.4), rough=.12))
    g.box(x0 - .55, x1 + .55, -.35, dp + .1, zr, Z(127, -.35), wh)                                                         # roof
    g.box(x0 - .52, x1 + .52, -.36, -.349, zr + .02, zr + .045, emit('#e8f0ff', 3, 1.8) if on else t)
    g.box(x0 + .1, x1 - .1, .1, dp, zr - .03, zr - .004, flat('#e8ecf4'))
    zt = Z(127, -.35)
    g.box(x0 - .55, x1 + .55, -.30, -.24, zt, zt + .05, t)
    nr = max(2, round((u1 - u0) / 80))
    for i in range(nr):                                       # skylights: panes of pale light in the roof
        a, b = x0 + (x1 - x0) * (i + .16) / nr, x0 + (x1 - x0) * (i + .84) / nr
        g.box(a, b, .5, 2.1, zt, zt + .10, t)
        for j in range(4):
            g.quadz(a + .05 + (b - a - .1) * j / 4 + .02, a + .05 + (b - a - .1) * (j + 1) / 4 - .02, .56, 2.04, zt + .104, emit('#c4d8ff', 1.4, 1.0) if on else flat('#2c3658', .2))
    n = max(3, round((u1 - u0) / 80))
    for i in range(n + 1):
        x = x0 + .16 + (x1 - x0 - .32) * i / n
        g.box(x - .028, x + .028, .02, .12, .14, zr, t)
        if i < n:
            e = x0 + .16 + (x1 - x0 - .32) * (i + 1) / n
            g.quad(x + .03, e - .03, .16, zr - .03, .07, glass('#eaf2fa', .03, .02, 0.))
            for q in (x + .16, e - .16):
                g.box(q - .05, q + .05, .055, .065, 1.42, 1.44, flat('#ffffff'))                                          # dots so that nobody walks into it
    for x in (x0 + .16, x1 - .16):                            # glass at the sides
        g.poly([(x, .1, .16), (x, dp, .16), (x, dp, zr), (x, .1, zr)], glass('#eaf2fa', .03, .02, 0.))
    ht = 1.95                                                 # a white wall behind the model, the city above it
    a, b = X(t0) - .9, X(t1) + .9
    g.box(a, b, dp - .16, dp - .02, .15, ht, flat('#dfe5f0', .9))
    _t('a new shore.', a + .55, 1.72, .28, '#8794b4', dp - .175, FIRM, None, ext=.002).data.align_x = 'LEFT'
    _t('soon.', b - .45, 1.72, .28, '#8794b4', dp - .175, FIRM, None, ext=.002).data.align_x = 'RIGHT'
    _t(label, X(m), Z(135.6, -.36), .40, '#3a4664', -.362, FIRM, min(X(u1 - u0) * .56, 6.6), ext=.012)
    x = x0 + 1.0                                              # his chair, his stick, his cup
    ch = chrome()
    if X(t0) - x0 > 2.6:
        for sd in (-.18, .18):
            g.tube([(x + sd, 1.2, .15), (x + sd, 1.2, .60), (x + sd, 1.6, .60), (x + sd, 1.66, 1.12)], .016, ch, 6)
        g.box(x - .2, x + .2, 1.18, 1.6, .60, .65, cloth(VELVET))
        g.box(x - .2, x + .2, 1.62, 1.68, .82, 1.12, cloth(VELVET))
        g.tube([(x + .36, 1.4, .16), (x + .30, 1.66, 1.25)], .011, flat('#f0f0f4'), 5)
    if x1 - X(t1) > 2.6:                                      # a rack of folders, one of each
        q = x1 - 1.1
        g.box(q - .42, q + .42, 1.9, 2.1, .15, 1.35, wh)
        for i in range(8):
            g.box(q - .36 + (i % 4) * .19, q - .22 + (i % 4) * .19, 1.86, 1.9, .55 + .42 * (i // 4), .82 + .42 * (i // 4), flat(('#7ab0e0', '#c8d4e8')[i % 2], .5))
        _plate(g, q, 1.45, .74, .15, 'PLEASE ADMIRE', 1.90, '#26304a', wh, FIRM, .6)
    g.build()
    model(K, (X(t0) + X(t1)) / 2, .85, .66, X(t1 - t0), 1.75, toy)
    if on:
        for i in range(2 if u1 - u0 > 240 else 1):
            c = 2 if u1 - u0 > 240 else 1
            o = light('AREA', (x0 + (x1 - x0) * (i + .5) / c, 1.5, zr - .08), 190, '#eef4ff', (x1 - x0) / c * .8, (math.radians(12), 0, 0), 1.6)
            K.glow(u0 + (u1 - u0) * (i + .5) / c, 176, 88, '#dce8ff', .15)
        o = light('AREA', (X(m), .3, zr - .2), 70, '#e4eeff', X(t1 - t0), (math.radians(60), 0, 0), .4)
    if visitor:
        person('townc', X(t1) + .55, -.30, 0., flip=True, dress=4)


# ================================================================================================= foot of the tower, the brick wall
def tower_foot(K, u0=1700, u1=1920, name='greyline', doors=True, on=None, top=-60, half=None):
    """the foot of the Greyline tower: a cliff of black granite with steel blades that go up out of the picture, a cold slot of light between them, the
    name in steel letters, lower case (y 130 to 150), two revolving doors like lanterns. When it is late the right half sleeps (half=True)"""
    late = _late(K)
    on, half = True if on is None else on, late if half is None else half
    m, x0, x1 = (u0 + u1) / 2, X(u0), X(u1)
    f = Face(u0, u1, top, black('#20222d', .12), trim=black('#2c2e3a'), name='towerfoot')
    g, t, d = f.g, tin('#aab4c6'), 0.
    n = max(4, round((u1 - u0) / 27))
    zl = f.z(118)
    for i in range(n + 1):                                    # blades
        u = u0 + 3 + (u1 - u0 - 6) * i / n
        x = X(u)
        g.box(x - .055, x + .055, -.34, .0, zl, f.z(top), t)
        g.prism([(-.34, zl), (.0, zl - .55), (.0, zl)][::1], x - .055, x + .055, t)
        if i < n:
            lit = on and not (half and i >= n / 2)
            e = X(u0 + 3 + (u1 - u0 - 6) * (i + 1) / n)
            for k in range(7):                                # office floors between the blades: every one the same
                z = zl + .55 + k * .95
                w_ = (i * 5 + k * 3) % 7
                c = emit('#d4e4ff', 1.5, (.95, .55, .75)[w_ % 3]) if lit and w_ < 4 else flat('#1b2140', .15)
                a_, b_, on_ = x + .10, e - .10, lit and w_ < 4
                g.quad(a_, b_, z, z + .66, -.008, flat('#141a36', .15) if not on_ else emit(('#7f9ccc', '#5f7cb4', '#93add6')[w_ % 3], 1., (.70, .50, .62)[w_ % 3]))
                if on_:                                       # strip lights, a blind, a desk; in every one of them the same rubber plant
                    for q in (.25, .62):
                        g.quad(a_ + (b_ - a_) * q, a_ + (b_ - a_) * (q + .22), z + .55, z + .60, -.014, c)
                    dk = flat('#26345e', .6)
                    g.quad(a_ + (b_ - a_) * .10, a_ + (b_ - a_) * .60, z, z + .17, -.014, dk)
                    if w_ == 1:
                        g.quad(a_, b_, z + .34, z + .66, -.016, emit('#a8bce0', 1., .55))
                    px = b_ - .14
                    g.quad(px - .05, px + .05, z, z + .10, -.016, dk)
                    for v in (-.7, -.25, .25, .7):
                        g.poly([(px, -.016, z + .08), (px + .13 * math.sin(v) + .02, -.016, z + .08 + .26 * math.cos(v)), (px + .17 * math.sin(v), -.016, z + .08 + .34 * math.cos(v)), (px + .13 * math.sin(v) - .03, -.016, z + .08 + .22 * math.cos(v))], dk)
                g.box(x + .06, e - .06, -.10, .0, z - .10, z - .04, t)
    a, b = X(u0) + .15, X(u1) - .15
    zc, zt = 2.10, zl - .62                                    # portal: canopy, name above it
    g.box(a, b, -.40, .02, zc + .02, zc + .14, t)
    g.box(a + .1, b - .1, -.38, -.0, zc - .0, zc + .018, emit('#dce8ff', 4, 2.0) if on and not half else flat('#39415a', .4))
    # the name
    w = min(X(u1 - u0) * .62, 3.7)
    z = f.z(134)
    if on:
        sp.halo(X(m), z, w * .62, '#a8c4ff', .5 if not half else .2, -.03, p=1.3, flat_=.24)
    _t(name, X(m), z + .02, .46, '#e4ecfa', -.15, FIRM, w, e=(2., 1.45) if on and not half else None, ext=.03)
    # doors
    q = X(u1 - u0) / 2
    if doors:
        rr = min(1.02, q * .36)
        c0 = [X(m) - q * .47, X(m) + q * .47] if u1 - u0 > 150 else [X(m)]
        for i, x in enumerate(c0):
            lit = on and not (half and i)
            f.holes.append((x - rr - .06, x + rr + .06, 0, zc - .10))
            yy = rr * .55
            g.box(x - rr - .6, x + rr + .6, .02, yy + rr + .7, .0, .035, white('#c4c8d4', (1.2, 1.2)))
            g.lathe([(rr + .05, 0), (rr + .05, .05), (0, .05)], x, yy, .02, t, 40)
            g.lathe([(rr + .05, 0), (rr + .05, .20), (0, .20)], x, yy, zc - .30, t, 40)
            g.box(x - rr - .6, x + rr + .6, yy + rr + .7, yy + rr + .75, 0, zc, emit('#ffe8c4', 1.6, 1.15) if lit else flat('#221c3c', .6))      # the lobby glows behind it
            if lit:
                for e in (-.52, .52):                         # two columns and an orchid seen through the glass
                    g.box(x + e - .07, x + e + .07, yy + rr + .4, yy + rr + .5, 0, zc, white('#e8e4e0'))
                bulb(x, yy + rr * .2, zc - .62, 85, '#ffecd0', .3)
            for s_ in (-1, 1):                                # curved glass at both sides
                pts = [(x + s_ * rr * math.cos(v), yy - rr * math.sin(v)) for v in (k * .16 - .5 for k in range(8))]
                for (p, q_), (r_, s2) in zip(pts, pts[1:]):
                    g.poly([(p, q_, .05), (r_, s2, .05), (r_, s2, zc - .30), (p, q_, zc - .30)], glass('#dce8f8', .10, .02, 0.))
                g.tube([(pts[-1][0], pts[-1][1], .05), (pts[-1][0], pts[-1][1], zc - .30)], .030, gilt(), 8)
            for k in range(4):                                # four wings
                v = .5 + k * math.pi / 2
                p = (x + rr * .94 * math.cos(v), yy + rr * .94 * math.sin(v))
                g.poly([(x, yy, .06), (*p, .06), (*p, zc - .32), (x, yy, zc - .32)], glass('#e4eefa', .08, .02, 0.))
                g.tube([(*p, .06), (*p, zc - .32)], .022, gilt(), 6)
                g.tube([(x + .1 * math.cos(v), yy + .1 * math.sin(v), 1.02), (*p, 1.02)], .018, gilt(), 6)
            g.tube([(x, yy, .05), (x, yy, zc - .30)], .035, gilt(), 8)
            if lit:
                K.glow(U(x), 184, 50, '#ffe8c8', .20)
        if len(c0) == 2:                                      # between them a bell, a mat, a rule
            _plate(g, X(m), 1.42, min(.92, X(u1 - u0) * .15), .44, 'PLEASE\nWIPE\nEVERYTHING', -.012, '#26304a', white('#f4f6fa'), CAPS, .84)
            g.box(X(m) - .46, X(m) + .46, -.03, .0, .30, .34, t)
    f.plinth(.18, .05, t)
    f.done()
    return f


@art2d.cached
def _soup(rows=('SOUP.', 'STILL SOUP.'), v=1):
    W, H = 340, 300
    im = Image.new('RGBA', (W, H), '#2a3630')
    d, r = ImageDraw.Draw(im), random.Random(3)
    for _ in range(50):
        x, y = r.randrange(W), r.randrange(H)
        d.line([x, y, x + r.randrange(20, 90), y + r.randrange(-6, 6)], fill='#33423b', width=r.randrange(3, 12))
    d.text((W / 2, 40), 'TODAY', font=art2d.font(CAPS, 46), fill='#f0c870', anchor='mm')
    d.line([70, 66, 270, 63], fill='#f0c870', width=4)
    d.text((W / 2, 122), rows[0], font=art2d.font(HAND, 84), fill='#f4efe0', anchor='mm')
    d.text((W / 2, 176), 'TOMORROW', font=art2d.font(CAPS, 36), fill='#f0c870', anchor='mm')
    d.text((W / 2, 238), rows[1], font=art2d.font(HAND, 52), fill='#f4efe0', anchor='mm')
    return im


def service_wall(K, u0=1150, u1=1300, door=1240, hatch=1184, label='DELIVERIES', board=True, cook='towna'):
    """a piece of wall that is suddenly brick, warm and steaming: the kitchen hatch at x `hatch` with a cook in it, a chalk board (SOUP. STILL SOUP.), order
    slips, the door DELIVERIES at x `door` (36 units wide), its name on enamel at y 150 to 162, pipes, crates, two buckets with cushions to sit on, a geranium. It stays
    lit when it is late. cook=None: nobody at the hatch"""
    f = Face(u0, u1, 84, brick('#a85a42', '#84463a', grime=.8, soot=.35), trim=stone('#b8a890'), name='service')
    g = f.g
    for a, b in ((u0, u0 + 5), (u1 - 5, u1)):                 # the granite of the Plaza stops here as if torn off
        g.box(X(a), X(b), -.10, .0, 0, f.z(84), black('#2a2c38'))
    # hatch
    s = f.shop(hatch - 22, hatch + 22, 150, 180, frame=paint('#4a6a5a', .4, .4, .5), depth=2.2, wall='#e0b078', headroom=.25, zf=0.)
    s.lamps(120, KITCHEN, 1)
    q, xa, xb = s.g, s.x0, s.x1
    z0 = f.z(180)
    q.box(xa, xb, s.y0, s.y0 + .55, z0 - .3, z0 - .02, steel())
    q.box(xa, xb, s.y1 - .3, s.y1, z0 + .62, z0 + .66, steel())
    for i in range(6):                                        # copper on hooks, pots on the shelf
        u = xa + .16 + (xb - xa - .3) * i / 5
        q.lathe([(.10 - .012 * (i % 3), -.02), (.10 - .012 * (i % 3), .02), (0, .03)], u, s.y1 - .10, z0 + .42, copper(), 14, 'y')
        q.lathe([(.07, 0), (.08, .13), (0, .14)], u, s.y1 - .15, z0 + .66, copper() if i % 2 else steel(), 12)
    q.lathe([(.17, 0), (.18, .24), (.16, .24), (0, .20)], xa + .42, s.y0 + .28, z0 - .02, copper(), 20)                       # the soup
    q.lathe([(.15, .205), (0, .205)], xa + .42, s.y0 + .28, z0 - .02, flat('#e08a3a', .5), 18)
    for i in range(3):
        q.lathe([(.05, 0), (.09, .05), (.085, .05), (0, .03)], xb - .30 - i * .015, s.y0 + .2, z0 - .02 + i * .035, flat('#f4efe4', .4), 14)
    g.box(X(hatch - 25), X(hatch + 25), -.26, .02, z0 - .05, z0, wood('#a8744a'))
    for sd in (-1, 1):
        g.prism([(-.24, z0 - .05), (.0, z0 - .28), (.0, z0 - .05)][::1], X(hatch + sd * 21) - .02, X(hatch + sd * 21) + .02, iron())
    r = random.Random(5)
    for i in range(7):                                        # order slips on a string
        u = X(hatch - 19 + 38 * i / 6)
        q.quad(u - .045, u + .045, f.z(151) - r.uniform(.16, .28), f.z(151) - .02, .02, flat(('#f8f4e4', '#f8e8a8', '#f0d0c8')[i % 3], .8))
    if cook:
        person(cook, X(hatch) + .32, s.y0 + .62, z0 - .90, anim='idle', flip=True, k=.80, dress=6)
    f.awning(hatch - 26, hatch + 26, 135, .50, .24, '#d88a3a', '#f0e2c4', .16, .10)
    # board, door
    if board:
        geo.card(_soup(), X(hatch), Z(199), 1.10, .94, y=-.05, name='card sharp')
        g.box(X(hatch) - .59, X(hatch) + .59, -.045, -.0, Z(199) - .51, Z(199) + .51, wood('#8a5a3a'))
    f.door(door, 1.22, 1.92, 'double', '#5a7a6a', frame='#8a9a8a', transom=0)
    x = X(door)
    g.box(x - .95, x + .95, -.05, .0, Z(162), Z(150), paint('#f2ead4', .3, .3, .4))
    _t(label, x, Z(156), .30, '#a83428', -.054, CAPS, 1.68)
    f.lamp(door + 28, 148, 'cage', KITCHEN, 60)
    f.vent(hatch - 12, 112, .62, .40)
    f.pipe(u0 + 14, mat=copper())
    for i, (a, y) in enumerate(((u0 + 22, 104), (u0 + 24, 100))):
        f.conduit([(a, 84), (a, y), (u1 - 12, y), (u1 - 12, 214)], .035, copper() if i else galv())
    f.win(door + 6, 112, 26, 18, 'steel', lit=True, color=KITCHEN, head='soldier', power=36)
    soup_tin(g, X(hatch) + .72, -.16, z0, 0)
    for i, u in enumerate((door + 27, door + 39)):
        q = X(u)
        g.lathe([(.17, 0), (.15, .36), (0, .36)], q, -.12, 0, galv() if i else paint('#c8b048', .5, .3), 16)
        g.lathe([(.17, 0), (.18, .04), (.12, .08), (0, .08)], q, -.12, .36, cloth(('#c84a3a', '#4a7a9a')[i]), 14)
    f.coping()
    f.roof(1.4)
    f.done()
    g = G('kitchen things')
    st.crates(g, u0 + 14, 217, 2)
    chimney(g, u0 + 34, 84, d=.9, w=.6, h=.9, mat=f.mat, pots=1, smoke=False)
    roofvent(g, door, 84, d=.9)
    g.build()
    K.add_ambient('steam', hatch - 12, 108, w=16, h=8, rate=5)
    K.add_ambient('steam', u0 + 34, 44, w=8, h=8, rate=3)
    K.glow(hatch, 166, 62, KITCHEN, .24)
    K.glow(door + 26, 156, 46, KITCHEN, .16)
    return f


# ================================================================================================= contact sheets
def _uptown(fn, district='uptown', **o):
    fn.district = district
    for k, v in o.items():
        setattr(fn, k, v)
    return fn


def sheet_velvet(K):
    """old brick, the line, No. 12, the white houses and the station at the bottom of the hill"""
    street(K, cut=196)
    brick_house(K, 0, 96, 6)
    brick_house(K, 96, 190, 2)
    odette(K, 190, 290)
    white_house(K, 290, 456, odd={2: 'goose', 9: 'ship'})
    station(K, 456, 640)
    hopscotch(K, 74, 233, cut=192)
    brass_line(K, 196, 456, around=(205, 275), words=(330,))
    washing_line(K, 30, 150, 128, 4)
    bay_trees(K, (470, 626))
    _show(K)


def sheet_incline(K):
    """the summer car with other people's gardens behind it"""
    from . import skyline as sk
    K.W, keep = 640, K.W
    st_ = sk.Strip(K, 19, .85)
    for y0, d, kinds in ((100, 12., ('kitchen', 'topiary', 'swing', 'table')), (188, 5., ('dog', 'table', 'gardener', 'pool'))):
        st_.at(320, terrace, y=d, w=640, base=y0)
        for i, q in enumerate(kinds):
            st_.at(80 + i * 160, garden, y=d, base=y0, w=146, kind=q)
    st_.build()
    summer_car(K, 0, 640, stand=(560, 640), bench=440)
    _show(K)
    K.W = keep


_uptown(sheet_velvet)
_uptown(sheet_incline)


def sheet_late(K):
    """after one in the morning: fountain and slots out, half of the tower asleep, the kitchen the only warm place"""
    K.mood = 'late'
    ground(K)
    edge(K, 0, 640, gaps=((20, 200), (250, 640)))
    flags(K, (10, 212, 240), top=30)
    fountain(K, 24, 196, groups=2)
    service_wall(K, 252, 402, door=344, hatch=286)
    tower_foot(K, 414, 634)
    slots(K, (60, 140, 470))
    _show(K)


def _show(K):
    """in a contact sheet the swinging and drifting parts (sprites of their own in the game) are simply shown where they hang"""
    for q in K.sprites:
        for o in q['objects']:
            o.hide_render = False


def sheet_plaza(K):
    """fountain, pond, brick wall and the foot of the tower on black wet granite"""
    ground(K)
    edge(K, 0, 640, gaps=((40, 176), (250, 640)))
    flags(K, (12, 200, 238), top=30)
    fountain(K, 44, 172, groups=1, boat=True)
    corset_tree(K, 212)
    service_wall(K, 252, 398, door=344, hatch=290)
    pond(K, 404, 462)
    tower_foot(K, 470, 640)
    slots(K, (498, 555, 612))
    _show(K)


def sheet_pavilion(K):
    """THE GRAND CRESCENT with its model, columns, the upper station"""
    ground(K)
    edge(K, 0, 640, gaps=((18, 430), (470, 640)))
    pavilion(K, 24, 416, table=(116, 324), toy=True, visitor=True)
    column_(K, (450,), 1.1)
    station(K, 470, 640, 'upper')
    slots(K, (60, 224, 390, 555), w=40)
    bay_trees(K, (484, 626))
    _show(K)


_uptown(sheet_plaza)
_uptown(sheet_pavilion)
_uptown(sheet_late, light=uptown.light_late, look=uptown.LATE_LOOK)
