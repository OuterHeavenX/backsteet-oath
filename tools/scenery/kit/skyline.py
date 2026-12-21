"""Buildings and landmarks for the layers behind a street. They repeat: Strip builds everything three times so the edges meet.

  st = Strip(K, seed)                     K.W = width of the layer in units
  st.row(tenement, w=(90, 170), ...)      houses side by side
  st.at(300, tank, ...)                   one thing at x 300
  st.build()
Every builder: fn(g, x, r, k, **options) with x in metres, r = its own random numbers, k = size (1 = as near as the street).
"""
import math
import random

from scn import core, geo
from scn.all import *
from . import art2d


class Strip:
    def __init__(s, K, seed=1, k=.62):
        s.K, s.W, s.k, s.items, s.seed = K, K.W, k, [], seed
        s.r = random.Random(seed)

    def at(s, u, fn, k=None, y=0., **o):
        """y = metres behind the plane of the layer"""
        s.items.append((u, fn, k or s.k, y, s.r.randrange(1 << 30), o))
        return s

    def row(s, fn, w=(90, 170), gap=(12, 40), gaps=0., y=0., u0=0., u1=None, k=None, **o):
        """fills u0..u1 with neighbours; o values that are lists are picked from at random. gaps = share of open lots between them"""
        u, end, cells = u0, s.W if u1 is None else u1, []
        while u < end - .5:
            q = s.r.uniform(*w)
            if end - (u + q) < w[0] * .7:
                q = end - u
            cells.append((u, q))
            u += q + (s.r.uniform(*gap) if s.r.random() < gaps else 0.)
        for u, q in cells:
            p = {n: (s.r.choice(v) if isinstance(v, list) else s.r.uniform(*v) if isinstance(v, tuple) and len(v) == 2 and n in ('top', 'back') else v) for n, v in o.items()}
            s.at(u + q / 2, fn, k, y + p.pop('back', 0.), w=q, **p)
        return s

    def scatter(s, fn, n, y=(0, 6), **o):
        for i in range(n):
            s.at((i + s.r.random()) * s.W / n, fn, None, s.r.uniform(*y), **{a: (s.r.choice(v) if isinstance(v, list) else v) for a, v in o.items()})
        return s

    def build(s, name='skyline'):
        for u, fn, k, y, seed, o in s.items:
            for off in (-s.W, 0, s.W):
                if -260 < u + off < s.W + 260:
                    g = G(name)
                    fn(g, X(u + off), random.Random(seed), k, y=y, **o)
                    g.build()


def ztop(y, d=0.):
    """height in metres that shows at screen line y"""
    return Z(y, d)


IR = lambda: metal('#3a3644', .6, .3, .4, .5)


# ================================================================================================= houses of the next street (real windows)
def tenement(g, x, r, k, y=0., w=130, top=40, mat=None, lit=.4, trim=None, story=1.25, clutter=1., fire=.4, sign=None, frame='#d8cdbc', colors=('#ffb45c', '#ffc880', '#ff9e50', '#a8d0ff', '#ffd9a0'), pw=1.):
    w = w / core.S
    a, b, h, zb = x - w / 2, x + w / 2, ztop(top, y), -2.
    m = mat or r.choice([brick('#8a4a40', '#6e3834', w=.3 * k, h=.12 * k), brick('#94584a', '#7a443c', w=.3 * k, h=.12 * k), brick('#7a5a50', '#66484a', w=.3 * k, h=.12 * k), stone('#b09880'), brick('#a86a50', '#8a5044', w=.3 * k, h=.12 * k, whitewash=.2)])
    st_, win, gl = trim or stone('#c8b49a'), paint(frame, .6, .3, .6), glass(refl=.2, dirt=.1)
    s_ = story * k / .62 * .8
    n = max(2, int(w / (.88 * k / .62)))
    cw, holes = w / n, []
    ww, wh = .20 * k / .62, .62 * k / .62
    kind = r.random()
    z0 = h - .55 * k / .62
    z, row = z0, 0
    while z > -.6:
        for i in range(n):
            xc = a + cw * (i + .5)
            holes.append((xc - ww, xc + ww, z - wh, z))
            on = r.random() < lit
            g.box(xc - ww - .05, xc + ww + .05, y - .06, y + .05, z - wh - .05, z - wh, st_)
            if kind < .6:
                g.box(xc - ww - .06, xc + ww + .06, y - .03, y + .05, z, z + .09, st_)
            g.box(xc - ww, xc + ww, y + .05, y + .08, z - wh * .52, z - wh * .46, win)
            g.box(xc - .012, xc + .012, y + .05, y + .07, z - wh, z, win)
            if on:
                c = r.choice(colors)
                g.box(xc - ww - .05, xc + ww + .05, y + .35, y + .37, z - wh - .1, z + .1, emit(c, r.uniform(.8, 2.) * pw))
                t = r.random()
                if t < .35:
                    g.box(xc - ww, xc + ww, y + .2, y + .21, z - wh * r.uniform(.25, .5), z, cloth(r.choice(['#d8b890', '#c86a5a', '#8a9ab8'])))
                elif t < .5:
                    g.box(xc - .07, xc + .07, y + .22, y + .23, z - wh, z - wh * .35, flat('#241c28'))
                    g.ball(xc, y + .22, z - wh * .28, .055, flat('#241c28'), 8)
                elif t < .65:
                    for sd in (-1, 1):
                        g.box(*sorted((xc + sd * ww, xc + sd * ww * .45)), y + .16, y + .18, z - wh, z, cloth(r.choice(['#c8a07a', '#a84a4a', '#6a8a6a'])))
            else:
                g.box(xc - ww - .05, xc + ww + .05, y + .35, y + .37, z - wh - .1, z + .1, flat('#2c2636'))
                if r.random() < .3:
                    g.box(xc - ww, xc + ww, y + .14, y + .15, z - wh * r.uniform(.3, .9), z, flat('#8a8088'))
            t = r.random()
            if t < .08:
                g.box(xc - ww * .8, xc + ww * .8, y - .22, y, z - wh * .98, z - wh * .6, paint('#c8c0b0', .5, .3, .9))
            elif t < .15:
                g.box(xc - ww - .04, xc + ww + .04, y - .18, y - .03, z - wh - .10, z - wh + .02, paint('#9a5a3c', .7))
                for q in range(7):
                    g.ball(xc + r.uniform(-ww, ww), y - .1, z - wh + .05 + r.uniform(0, .08), .05, leaf(), 6)
        z -= s_
        row += 1
    g.holes(a, b, zb, h, holes, y, y + .22, m)
    dp = 2.1 * k / .62
    g.box(a, b, y + .44, y + dp, zb, h - .30, m, top=tar())              # the house behind the window recesses
    g.box(a, b, y + .20, y + .45, h - .36, h - .30, tar())
    for u in (a, b - .1):
        g.box(u, u + .1, y + .1, y + dp, h - .4, h, m)
    g.box(a, b, y + dp - .1, y + dp, h - .4, h, m)
    g.box(a - .04, b + .04, y - .20 * k / .62, y + .25, h, h + .10, st_)
    g.box(a, b, y - .10, y + .02, h - .20, h, st_)
    if r.random() < .7:
        u = a + .08
        while u < b - .1:
            g.box(u, u + .06, y - .16, y, h - .17, h, st_)
            u += .2
    if r.random() < .35:                                    # shaped gable
        c = (a + b) / 2
        g.slab([(c - .55, h + .1), (c + .55, h + .1), (c + .40, h + .42), (c + .16, h + .55), (c - .16, h + .55), (c - .40, h + .42)], y - .05, y + .2, st_)
    for _ in range(int(r.uniform(1, 3.4) * clutter * max(1, w / 4))):
        t, u = r.random(), r.uniform(a + .35, b - .35)
        fn = chimney if t < .30 else aerial if t < .62 else plant if t < .80 else skylight
        fn(g, u, r, k, y=y + r.uniform(.4, 1.5) * k / .62, z=h - .3, mat=m)
    if w > 3.4 and r.random() < .6 * clutter:
        tank(g, a + w * r.uniform(.3, .7), r, k, y=y + 1.2 * k / .62, z=h - .3)
    if w > 3. and r.random() < fire:
        c, lv, I = a + w * r.uniform(.35, .65), z0 - wh - .06, IR()
        q, hh = .75 * k / .62, .42
        while lv > -.5:
            g.box(c - q, c + q, y - .5, y, lv, lv + .025, I)
            g.box(c - q, c + q, y - .51, y - .49, lv + hh, lv + hh + .025, I)
            for i in range(12):
                g.box(c - q + i * q / 5.5, c - q + i * q / 5.5 + .012, y - .51, y - .5, lv, lv + hh, I)
            for e in (0, .2):
                g.tube([(c - q * .5, y - .28 - e, lv), (c + q * .5, y - .28 - e, lv + s_)], .012, I, 4)
            lv -= s_
    if sign:                                               # painted advert on the blank upper wall
        geo.card(sign, (a + b) / 2, h - 1.1, w * .7, 1.3, y=y - .005, fade=.4, name='card')


def chimney(g, x, r, k, y=0., z=0., mat=None, **o):
    e = k / .62
    w = .16 * e
    h = r.uniform(.5, 1.0) * e
    g.box(x - w, x + w, y, y + .4 * e, z - .3, z + h, mat or brick('#8a4a40', '#6e3834', w=.2, h=.08))
    g.box(x - w - .04, x + w + .04, y - .04, y + .4 * e + .04, z + h, z + h + .07, stone('#c8b49a'))
    for d in (-.08, .08):
        g.lathe([(.055 * e, 0), (.06 * e, .2 * e), (.04 * e, .2 * e)], x + d * e, y + .2 * e, z + h + .07, paint('#a85a3c', .7), 9)


def aerial(g, x, r, k, y=0., z=0., **o):
    e, I = k / .62, IR()
    h = r.uniform(.8, 1.5) * e
    g.tube([(x, y, z - .1), (x, y, z + h)], .012, I, 5)
    t = r.random()
    if t < .75:
        for q in range(5):
            l = (.30 - q * .045) * e
            g.tube([(x - l, y, z + h - .04 - q * .11 * e), (x + l, y, z + h - .04 - q * .11 * e)], .007, I, 4)
    else:
        g.lathe([(.20 * e, 0), (.12 * e, .06), (0, .08)], x, y - .05, z + h * .7, paint('#b8b4b0', .4), 14, 'y')


def plant(g, x, r, k, y=0., z=0., **o):
    """ventilation box on a roof"""
    e, m = k / .62, metal('#8a8e94', .5, .3, .7)
    w, h = r.uniform(.25, .45) * e, r.uniform(.25, .45) * e
    g.box(x - w, x + w, y, y + .5 * e, z - .2, z + h, m)
    for q in range(3):
        g.box(x - w * .8, x + w * .8, y - .01, y, z + h * (.25 + q * .22), z + h * (.32 + q * .22), flat('#2a2830'))
    if r.random() < .6:
        g.lathe([(.16 * e, 0), (.16 * e, .10 * e), (0, .12 * e)], x, y + .25 * e, z + h, IR(), 12)


def skylight(g, x, r, k, y=0., z=0., **o):
    e = k / .62
    w = .35 * e
    on = r.random() < .6
    g.prism([(y, z - .1), (y + .6 * e, z - .1), (y + .6 * e, z + .1), (y + .3 * e, z + .34 * e), (y, z + .1)], x - w, x + w, emit('#ffd090', .9, .8) if on else flat('#5a6878', .1, .7))
    for q in range(4):
        u = x - w + q * 2 * w / 3
        g.tube([(u, y - .01, z + .1), (u, y + .3 * e, z + .35 * e)], .012, IR(), 4)


def tank(g, x, r, k, y=0., z=0., c=None, label=None, legs=1.0, size=1., **o):
    """water tank on legs"""
    e = k / .62 * size
    I, wd = IR(), paint(c or r.choice(['#6a4a38', '#7a5a48', '#5a4a48', '#7a4a3a']), .8, .4, .7)
    h, q = z + legs * e, .5 * e
    for dx in (-1, 1):
        for dy in (-1, 1):
            g.tube([(x + dx * q, y + dy * q * .8, z - .2), (x + dx * q * .9, y + dy * q * .7, h)], .035 * e, I, 6)
        g.tube([(x - dx * q, y - q * .8, z), (x + dx * q * .9, y - q * .75, h)], .016 * e, I, 5)
    g.lathe([(0, 0), (.64 * e, 0), (.64 * e, 1.15 * e), (.68 * e, 1.15 * e), (.68 * e, 1.22 * e), (0, 1.66 * e)], x, y, h, wd, 22)
    for t in (.2, .6, 1.):
        g.lathe([(.645 * e, t * e), (.652 * e, (t + .025) * e)], x, y, h, I, 22)
    g.tube([(x + .5 * e, y - .5 * e, z), (x + .5 * e, y - .5 * e, h + 1.2 * e)], .014 * e, I, 4)
    if label:
        text(label, x, h + .6 * e, .34 * e, flat('#e8dcc4'), 'StardosStencil-Bold.ttf', y=y - .66 * e, ext=.002, bev=0, width=.9 * e)


# ================================================================================================= towers far away (window pattern in the material)
def _w(r, tone=None, on=None, glassy=False):
    if glassy:
        c, l, f = r.choice([('#58607c', '#ffe0b0', .5), ('#6c7488', '#cfe4ff', .4), ('#4e6478', '#ffd8a0', .45)])
        return windows(c, l, '#ffe8c0', cw=.2, ch=.36, ww=.8, wh=.42, on=on or f, power=1.3, seed=r.randrange(99))
    c, l, f = r.choice([('#8a7480', '#ffb45c', .34), ('#a08478', '#ffc880', .28), ('#6e6a86', '#ffd9a0', .4), ('#94808a', '#ff9e50', .25), ('#7c6a78', '#ffc070', .45)])
    return windows(tone or c, l, '#ffd9a0', cw=.26, ch=.30, on=on or f, power=1.6, seed=r.randrange(99))


def tower(g, x, r, k, y=0., w=40, top=20, kind=None, on=None, tone=None):
    """kind: step (setbacks), slab, glass, dome, spire, twin"""
    w, st_, I = w / core.S, stone('#a89888'), IR()
    kind = kind or r.choice(['step', 'step', 'slab', 'glass', 'spire', 'dome'])
    m = _w(r, tone, on, kind == 'glass')
    zb, h = -4., ztop(top, y)
    a, b = x - w / 2, x + w / 2
    d = min(w, 2.5)
    base = h * (.68 if kind in ('step', 'spire') else 1.) if h > 1.5 else h
    g.box(a, b, y, y + d, zb, base, m, top=st_)
    g.box(a - .03, b + .03, y - .03, y + d, base, base + .07, st_)
    if kind in ('step', 'spire'):
        q = h - base
        g.box(a + w * .15, b - w * .15, y + d * .15, y + d * .85, base, base + q * .6, m, top=st_)
        g.box(a + w * .13, b - w * .13, y + d * .13, y + d * .85, base + q * .6, base + q * .6 + .05, st_)
        g.box(a + w * .3, b - w * .3, y + d * .3, y + d * .7, base + q * .6, h, m, top=st_)
        if kind == 'spire':
            g.lathe([(w * .17, 0), (w * .1, .3), (.03, .8), (.018, 1.7), (0, 1.8)], x, y + d / 2, h, copper(), 10)
            g.ball(x, y + d / 2, h + 1.8, .035, emit('#ff5040', 5, 3), 8)
    elif kind == 'dome':
        g.lathe([(w * .34, 0), (w * .34, .18)], x, y + d / 2, h, st_, 18)
        g.lathe([(w * .32 * math.cos(q * math.pi / 14), .18 + w * .32 * math.sin(q * math.pi / 14)) for q in range(7)] + [(.05, .18 + w * .34), (.04, .4 + w * .34), (0, .5 + w * .34)], x, y + d / 2, h, copper(), 20)
    else:
        for _ in range(r.randint(1, 3)):
            u, q = r.uniform(a + .1, b - .2), r.uniform(.1, .28)
            g.box(u, min(u + q, b), y + .2, y + .6, h, h + r.uniform(.12, .35), I)
        t = r.random()
        if t < .5:
            u = r.uniform(a + .15, b - .15)
            g.tube([(u, y + .3, h), (u, y + .3, h + r.uniform(.6, 1.6))], .013, I, 4)
            if t < .3:
                g.ball(u, y + .3, h + .6, .03, emit('#ff5040', 5, 3), 8)
        elif t < .75:
            tank(g, x, r, k * .42, y=y + .4, z=h)


def smokestack(g, x, r, k, y=0., top=10, w=.42, c='#9a5a4a', bands=('#d8d0c4', '#b8403a'), light=True):
    h, m = ztop(top, y), brick(c, '#7e4438', w=.2 * k, h=.08 * k)
    e = w * k / .62
    g.lathe([(e * 1.35, -4), (e, h - .5), (e * 1.12, h - .45), (e * 1.12, h - .3), (e, h - .25), (e, h), (e * .75, h), (e * .75, h - .8)], x, y, 0, m, 18)
    if bands:
        for i in range(4):
            z = h - .9 - i * .45
            q = e + (e * .35) * (h - z) / (h + 4)
            g.lathe([(q + .012, z - .45), (q + .008, z)], x, y, 0, paint(bands[i % 2], .7, .5, .6), 18)
    g.tube([(x + e * 1.05, y - .1, h * .2), (x + e * 1.05, y - .1, h)], .014, IR(), 4)
    if light:
        for sd in (-1, 1):
            g.ball(x + sd * e * 1.1, y - .1, h - .2, .04, emit('#ff5040', 6, 3), 8)


def gasholder(g, x, r, k, y=0., top=70, w=150, level=.7):
    """gasometer: a drum in a tall iron frame"""
    R_, h, I = w / core.S / 2, ztop(top, y), IR()
    g.lathe([(R_ * .94, -3), (R_ * .94, h * level), (R_ * .7, h * level + .25), (0, h * level + .35)], x, y + R_, 0, metal('#7a6a60', .6, .8, .8), 40)
    n = 16
    P = [(x + R_ * math.cos(2 * math.pi * i / n), y + R_ + R_ * math.sin(2 * math.pi * i / n)) for i in range(n)]
    for i in range(n):
        g.tube([(*P[i], -3), (*P[i], h)], .045 * k / .62, I, 6)
        for q in (.35, .68, 1.):
            g.tube([(*P[i], h * q), (*P[(i + 1) % n], h * q)], .03 * k / .62, I, 5)
        for q in (0, 1):
            g.tube([(*P[(i + q) % n], h * .35), (*P[(i + 1 - q) % n], h * .68)], .01, I, 4)


def crane(g, x, r, k, y=0., top=0, flip=False, c='#c8803a', kind='tower'):
    """building crane (tower) or harbour crane (luffing)"""
    h, m, e = ztop(top, y), paint(c, .5, .5, .6), k / .62
    s_ = -1 if flip else 1

    def lattice(p, q, w, n):
        for sd in (-1, 1):
            g.tube([(p[0], p[1], p[2] + sd * w), (q[0], q[1], q[2] + sd * w * .5)] if abs(q[0] - p[0]) > abs(q[2] - p[2]) else [(p[0] + sd * w, p[1], p[2]), (q[0] + sd * w, q[1], q[2])], .022 * e, m, 5)
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            sd = 1 if i % 2 else -1
            P_ = [p[j] + (q[j] - p[j]) * t0 for j in range(3)]
            Q_ = [p[j] + (q[j] - p[j]) * t1 for j in range(3)]
            if abs(q[0] - p[0]) > abs(q[2] - p[2]):
                g.tube([(P_[0], P_[1], P_[2] - sd * w * (1 - t0 * .5)), (Q_[0], Q_[1], Q_[2] + sd * w * (1 - t1 * .5))], .011 * e, m, 4)
            else:
                g.tube([(P_[0] - sd * w, P_[1], P_[2]), (Q_[0] + sd * w, Q_[1], Q_[2])], .011 * e, m, 4)
    if kind == 'tower':
        lattice((x, y, -4), (x, y, h), .11 * e, 26)
        lattice((x, y, h), (x + s_ * 4.2 * e, y, h + .1), .12 * e, 16)
        lattice((x, y, h), (x - s_ * 1.5 * e, y, h), .10 * e, 6)
        g.box(*sorted((x - s_ * 1.6 * e, x - s_ * 1.15 * e)), y - .15, y + .15, h - .45 * e, h - .05, concrete('#8a868a', forms=0))
        g.box(x - .16 * e, x + .16 * e, y - .16, y + .1, h - .35 * e, h - .05, paint('#d8d0c0', .4))
        g.tube([(x, y, h), (x, y, h + .8 * e)], .03 * e, m, 5)
        for u in (3.4, 1.8, -1.3):
            g.tube([(x, y, h + .8 * e), (x + s_ * u * e, y, h + .1)], .008, IR(), 4)
        u = x + s_ * r.uniform(1.8, 3.6) * e
        z = h - r.uniform(1.2, 2.6) * e
        g.tube([(u, y, h), (u, y, z)], .008, IR(), 4)
        g.box(u - .22 * e, u + .22 * e, y - .1, y + .1, z - .16 * e, z, wood('#8a6a4a'))
        g.ball(x, y, h + .85 * e, .035, emit('#ff5040', 6, 3), 8)
    else:
        for sd in (-1, 1):
            g.tube([(x + sd * .7 * e, y, -4), (x + sd * .35 * e, y, h * .55)], .07 * e, m, 6)
        for q in range(5):
            z = -1 + q * (h * .55 + 1) / 5
            g.tube([(x - .55 * e, y, z), (x + .55 * e, y, z + .8)], .02 * e, m, 4)
        g.box(x - .55 * e, x + .55 * e, y - .3, y + .3, h * .55, h * .55 + .6 * e, m)
        g.box(x + s_ * .1 * e, x + s_ * .1 * e + .3 * e, y - .32, y - .3, h * .55 + .2 * e, h * .55 + .45 * e, flat('#ffd9a0', .3))
        lattice((x + s_ * .3 * e, y, h * .55 + .5 * e), (x + s_ * 2.9 * e, y, h), .10 * e, 14)
        g.tube([(x - s_ * .4 * e, y, h * .55 + .6 * e), (x - s_ * .3 * e, y, h * .55 + 1.6 * e), (x + s_ * 2.9 * e, y, h)], .012, IR(), 4)
        g.tube([(x + s_ * 2.9 * e, y, h), (x + s_ * 2.9 * e, y, h - 1.6 * e)], .008, IR(), 4)


def church(g, x, r, k, y=0., top=0, c='#a8958a'):
    m, e, h, roof_ = stone(c), k / .62, ztop(top, y), copper()
    w = .62 * e
    g.box(x - w, x + w, y, y + 2 * w, -4, h * .62, m)
    for z in (h * .30, h * .50):
        for sd in (-.3, .3):
            g.box(x + sd * e - .08 * e, x + sd * e + .08 * e, y - .012, y, z - .45 * e, z, emit('#ffc070', 1., .9))
    g.lathe([(.30 * e, 0), (.30 * e, .02)], x, y - .015, h * .58, flat('#e8dcc4'), 20, 'y')
    for a, l in ((.9, .18), (2.6, .24)):
        g.tube([(x, y - .04, h * .58), (x + l * e * math.cos(a), y - .04, h * .58 + l * e * math.sin(a))], .014, flat('#241c28'), 4)
    for sd in (-1, 1):
        g.lathe([(.1 * e, 0), (0, .5 * e)], x + sd * w * .9, y + .1, h * .62, roof_, 8)
    g.lathe([(w * 1.25, 0), (w * .8, .35 * e), (0, h * .38)], x, y + w, h * .62, roof_, 4)
    g.tube([(x, y + w, h), (x, y + w, h + .45 * e)], .014, brass(), 4)
    g.tube([(x - .1 * e, y + w, h + .3 * e), (x + .1 * e, y + w, h + .3 * e)], .012, brass(), 4)
    g.box(x + w, x + w + 3 * e, y + .3, y + 2, -4, h * .28, m)
    g.prism([(y + .2, h * .28), (y + 2.1, h * .28), (y + 1.15, h * .28 + 1. * e)], x + w, x + w + 3 * e, tiles('#6a4a48', .12, .06, '#3a2a30', .7))


def bridge(g, x, r, k, y=0., top=10, deck=100, span=360, c='#5a5a78', lights=True):
    """suspension bridge: two towers, deck at line `deck`"""
    m, zt, zd, L = paint(c, .6, .4, .5), ztop(top, y), ztop(deck, y), span / core.S
    for sd in (-1, 1):
        a = x + sd * L / 2
        for q in (-.16, .16):
            g.box(a + q - .06, a + q + .06, y - .1, y + .1, -5, zt, m)
        for z in (.35, .62, .85, 1.):
            zz = zd + (zt - zd) * z
            g.box(a - .2, a + .2, y - .08, y + .08, zz - .12, zz, m)
        g.ball(a, y, zt + .06, .04, emit('#ff5040', 6, 3), 8)
        g.wire((a, y, zt), (a + sd * L * .45, y, zd), .15, .018, m)
    g.box(x - L, x + L, y - .12, y + .12, zd - .16, zd, m)
    n, prev = 36, None
    for i in range(n + 1):
        t = i / n * 2 - 1
        u, z = x + t * L / 2, zd + .12 + (zt - zd - .12) * t * t
        if prev:
            g.tube([prev, (u, y, z)], .022, m, 5)
        prev = (u, y, z)
        g.tube([(u, y, z), (u, y, zd)], .006, m, 3)
        if lights and i % 2 == 0:
            g.ball(u, y - .02, z, .022, emit('#ffe0a0', 5, 3), 6)
    q = -L
    while q < L:
        g.tube([(x + q, y - .12, zd - .16), (x + q + .2, y - .12, zd - .34), (x + q + .4, y - .12, zd - .16)], .012, m, 4)
        q += .4


def wheel_(g, x, r, k, y=0., top=0, c='#e8e0f0', cars=('#e85a4a', '#f0b040', '#4ab0c0', '#c85ab0'), lit=True, hub=None, spokes=16):
    """big wheel of a fair, seen from the front"""
    h = ztop(top, y)
    R_ = h * .46 if hub is None else h - ztop(hub, y)
    zc, m = h - R_, paint(c, .4, .2, .3)
    for q, rad in ((1., .03), (.90, .018), (.45, .014)):
        n = 40
        for i in range(n):
            a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            g.tube([(x + R_ * q * math.cos(a0), y, zc + R_ * q * math.sin(a0)), (x + R_ * q * math.cos(a1), y, zc + R_ * q * math.sin(a1))], rad * k / .62, m, 5, False)
    for i in range(spokes):
        a = 2 * math.pi * i / spokes
        p = (x + R_ * math.cos(a), y, zc + R_ * math.sin(a))
        g.tube([(x, y, zc), p], .012 * k / .62, m, 4)
        c2 = cars[i % len(cars)]
        s_ = .17 * k / .62 * min(1.6, R_ / 2)
        g.box(p[0] - s_, p[0] + s_, y - .12, y + .12, p[2] - s_ * 1.7, p[2] - s_ * .7, paint(c2, .4, .2, .3))
        g.lathe([(s_ * 1.15, 0), (0, s_ * .7)], p[0], y, p[2] - s_ * .55, paint(c2, .4, .2, .3), 8)
        if lit:
            for q in (.3, .5, .7, .9):
                g.ball(x + R_ * q * math.cos(a), y - .03, zc + R_ * q * math.sin(a), .022 * k / .62, emit(['#ffe0a0', '#ff9ad0', '#a0e8ff'][i % 3], 6, 3), 6)
            g.ball(p[0], y - .04, p[2], .035 * k / .62, emit('#ffe8b0', 7, 3.2), 6)
    g.lathe([(0, -.12), (.18 * k / .62, -.1), (.18 * k / .62, .1)], x, y, zc, brass(), 16, 'y')
    for sd in (-1, 1):
        g.tube([(x, y + .15, zc), (x + sd * R_ * .55, y + .15, -4)], .06 * k / .62, m, 6)


def coaster(g, x, r, k, y=0., top=30, w=420, c='#e8e0d4', rail='#c8443a'):
    """wooden roller coaster: trestle under a wavy track"""
    m, rl, L = wood(c, tone=.2), paint(rail, .4, .3, .4), w / core.S
    h = ztop(top, y)
    f = lambda t: h * (.34 + .30 * math.cos(t * 2 * math.pi * 1.5 + .4) + .30 * math.cos(t * 2 * math.pi * .5) + .06 * math.sin(t * 25))
    n, prev = int(L / .32), None
    for i in range(n + 1):
        t = i / n
        u, z = x - L / 2 + t * L, max(.35, f(t))
        for e in (0, .35):
            g.tube([(u, y + e, -4), (u, y + e, z)], .016, m, 4)
        if prev:
            for e in (0, .35):
                g.tube([(prev[0], y + e, prev[1]), (u, y + e, z)], .026, rl, 5)
            zz = min(prev[1], z)
            q = .5
            while q < zz:
                g.tube([(prev[0], y, zz - q), (u, y, zz - q)], .008, m, 3)
                if int(q * 2) % 2:
                    g.tube([(prev[0], y, zz - q), (u, y, zz - q + .5)], .007, m, 3)
                q += .5
            if i % 3 == 0:
                g.ball(u, y - .03, z + .06, .024, emit('#ffe0a0', 6, 3), 6)
        prev = (u, z)


def billboard(g, x, r, k, y=0., top=20, w=110, h=1.5, pic=None, bg='#c8443a', label='BELLWETHER BEER', lamps=True):
    """advertising board on a roof; pic = path of a picture, else words"""
    I, zt, W = IR(), ztop(top, y), w / core.S
    h = h * k / .62
    a, b, z0 = x - W / 2, x + W / 2, zt - h
    if pic:
        geo.card(pic, x, zt - h / 2, W, h, y=y - .02, glow=.35, name='card')
    else:
        g.box(a, b, y - .02, y + .02, z0, zt, paint(bg, .6, .5, .6))
        text(label, x, zt - h / 2, h * .42, flat('#f4e8d0'), 'BowlbyOne-Regular.ttf', y=y - .03, ext=.004, bev=0, width=W * .84)
    g.box(a - .04, b + .04, y - .04, y + .05, zt, zt + .05, I)
    g.box(a - .04, b + .04, y - .20, y + .05, z0 - .05, z0, I)
    n = max(3, int(W / .6))
    for i in range(n + 1):
        u = a + W * i / n
        g.tube([(u, y + .05, z0 - 1.6), (u, y + .05, zt)], .02, I, 4)
        if i < n:
            g.tube([(u, y + .06, z0 - .9), (u + W / n, y + .06, z0)], .012, I, 4)
        if lamps and i % 2 == 0:
            g.tube([(u, y - .05, zt + .03), (u, y - .35, zt + .16)], .01, I, 4)
            g.ball(u, y - .35, zt + .12, .04, emit('#ffe8b8', 9, 3.4), 7)


def mast(g, x, r, k, y=0., top=-10, w=.35, c='#c8483a', z=-4.):
    """radio mast with warning lights"""
    h, m, e = ztop(top, y), paint(c, .5, .3, .5), k / .62
    for sd in (-1, 1):
        g.tube([(x + sd * w * e, y, z), (x, y, h - 1. * e)], .026 * e, m, 5)
    n = 16
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        q0, q1 = w * e * (1 - t0), w * e * (1 - t1)
        z0, z1 = z + (h - 1 * e - z) * t0, z + (h - 1 * e - z) * t1
        g.tube([(x - q0, y, z0), (x + q1, y, z1)], .011 * e, m, 4)
        g.tube([(x + q0, y, z0), (x - q1, y, z1)], .011 * e, m, 4)
    g.tube([(x, y, h - 1.05 * e), (x, y, h)], .016 * e, m, 5)
    for q in (0., 1.05, 2.4):
        g.ball(x, y - .02, h - q * e, .045 * e, emit('#ff4838', 8, 3.4), 8)


def trees(g, x, r, k, y=0., w=120, h=1.6, c=('#3f6a44', '#7a944a'), n=None):
    """a clump of crowns"""
    W, m, e = w / core.S, leaf(*c), k / .62
    for i in range(n or max(2, int(W / (.9 * e)))):
        cx = x + r.uniform(-W / 2, W / 2)
        q, hh = r.uniform(.5, .85) * e, h * e * r.uniform(.7, 1.15)
        g.tube([(cx, y + .3, -1), (cx, y + .3, hh)], .05 * e, wood('#5a4236', along='z'), 6)
        for _ in range(130):
            a, b, s_ = r.uniform(0, 6.283), r.uniform(-1.4, 1.4), q * r.random() ** .4
            px, py, pz = cx + s_ * math.cos(a) * math.cos(b), y + .3 + s_ * .5 * math.sin(a), hh + s_ * .85 * math.sin(b)
            t, z = r.uniform(.06, .13) * e, r.uniform(-1, 1)
            g.poly([(px, py, pz + t), (px + t * math.cos(z), py - .02, pz), (px, py, pz - t), (px - t * math.cos(z), py + .02, pz)], m)


def wires(g, x, r, k, y=0., w=400, top=30, n=4, sag=.5, poles=True):
    """cables between two poles"""
    W, zt, I = w / core.S, ztop(top, y), flat('#241c28')
    for i in range(n):
        z = zt - i * .16
        g.wire((x - W / 2, y, z), (x + W / 2, y, z - r.uniform(-.1, .1)), sag * r.uniform(.7, 1.3), .010, I)
    if poles:
        g.tube([(x - W / 2, y, -4), (x - W / 2, y, zt + .3)], .06 * k / .62, wood('#4a3a34', along='z'), 7)
        for q in (.05, .45):
            g.box(x - W / 2 - .5 * k / .62, x - W / 2 + .5 * k / .62, y - .05, y + .05, zt - q, zt - q + .06, wood('#4a3a34'))


def washing(g, x, r, k, y=0., w=90, top=60, n=7):
    """clothes line between two roofs"""
    W, z, e = w / core.S, ztop(top, y), k / .62
    g.wire((x - W / 2, y, z), (x + W / 2, y, z), .12, .008, flat('#d8d0c8'))
    for i in range(n):
        u = x - W / 2 + W * (i + .5) / n + r.uniform(-.04, .04)
        zz = z - .12 * (1 - (2 * (i + .5) / n - 1) ** 2)
        q, h = r.uniform(.10, .18) * e, r.uniform(.25, .42) * e
        m = cloth(r.choice(['#e8e0d4', '#c85a4a', '#5a8ab8', '#e0b04a', '#7aa87a', '#c88ab0']))
        g.sheet(lambda a, b: (u - q + a * 2 * q, y + math.sin(a * 7 + b * 3 + i) * .03, zz - b * h), 5, 5, m)
