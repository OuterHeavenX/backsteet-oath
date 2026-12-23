"""Single things of A Hundred Lamps, part one: what people steal, carry and haul (make.py thing calls [names]). Sizes and anchors: docs/after_hours/7_names.md.

loot_*      what a thief runs away with; the foot of the picture is its middle. loot_gloria: 0 she looks left, 1 right
carry_*     what Nico carries in both arms, 4 frames: 0 whole, 1 a small mishap, 2 tied together with string, 3 still proud of itself. Foot: middle of the lower edge
            cake: 75, 50, 25 candles and one; clock; plates: 31, 22, 9 and the one that has been glued; ship: 3, 2, 1 masts and a captain; tomato: 3, 2, 1 leaves
            and a crutch; lobster: content, skeptical, furious, offended; swan: swan, goose, duck, puddle
haul_*      what is carried out of a door into a van, foot: middle of the lower edge. haul_chair: blue, yellow, red, green"""
import math
import os
import random

import bpy
from mathutils import Matrix
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from kit import fair as fa
from kit import marble as ms
from kit.arch import *
from scn import core, geo
from scn import shade as mats
from scn.all import *
from things import fair as tf
from things import town as tw

T, turn, moved = tw.T, tw.turn, tw.moved
RED, STRING, CREAM_, INK, WHITE = '#e8342e', '#ff4a3c', '#f6ead0', '#221a2a', '#fffdf6'
SLAB, BOWL, MARK = 'AlfaSlabOne-Regular.ttf', 'BowlbyOne-Regular.ttf', 'PermanentMarker-Regular.ttf'
PI = math.pi
SC = lambda s: Matrix.Scale(s, 4)
wave = lambda a, t: (math.cos(t) * a, math.sin(t) * a)


def C(c, k=.13, rough=.5):
    """paint that keeps its color at night"""
    return fa.lum(c, k, rough)


@mats.cached
def clear(c='#a8e4d8', a=.17, e=.05):
    """thin glass over an empty background"""
    s = mats.Sh('clear')
    return s.pbr(lin(c), .06, spec=.6, emit=lin(c), estr=e, alpha=a)


@mats.cached
def ice(c='#86ccf6', deep='#2f86d4'):
    """ice: pale where it is turned up, blue where it is turned down, wet"""
    s = mats.Sh('ice')
    n = s.xyz(s.n('ShaderNodeNewGeometry').outputs['Normal'])
    col = s.mix(s.smooth(n[2], -.25, .35), lin(deep), lin(c))
    col = s.mix(s.smooth(n[2], .35, .95), col, lin('#f4fcff'))
    col = s.mix(s.mul(s.smooth(s.noise(s.uv(), 6., 3), .52, .66), .45), col, lin('#dff4ff'))
    return s.pbr(col, .07, spec=.8, emit=col, estr=.22, coat=.8)


# ------------------------------------------------------------------------------------------------- small tools
def tilt(g, start, deg, cx=0., cz=0.):
    """turns what was built since vertex start in the plane of the picture; positive = its top goes to the right"""
    tf.tip(g, start, -math.radians(deg), cx, cz)


def smooth(pts, rs, m=6):
    """a soft line through the points, and its radii"""
    P = [Vector(p) for p in pts]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out_, ro = [], []
    for k in range(1, len(P) - 2):
        a, b, c, d = P[k - 1:k + 3]
        for j in range(m + (k == len(P) - 3)):
            t = j / m
            out_.append(tuple(.5 * ((b * 2) + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t ** 3)))
            u = t * t * (3 - 2 * t)
            ro.append(rs[k - 1] * (1 - u) + rs[k] * u if k < len(rs) else rs[-1])
    return out_, ro


def hoop(g, x, y, z, rx, ry=None, c=STRING, r=.017, slope=0., wob=0., n=34):
    ry = rx if ry is None else ry
    g.tube([(x + rx * math.cos(k * 2 * PI / n), y + ry * math.sin(k * 2 * PI / n), z + slope * math.cos(k * 2 * PI / n) + wob * math.sin(k * 6 * PI / n)) for k in range(n + 1)], r, C(c, .22, .8), 6)


def bow(g, x, y, z, s=.13, c=STRING, r=.017, hang=1.):
    m = C(c, .22, .8)
    for q in (-1, 1):
        g.tube([(x, y, z), (x + q * s * .55, y - .02, z + s * .55), (x + q * s * 1.05, y - .02, z + s * .42), (x + q * s * .95, y - .02, z - s * .05), (x, y - .01, z)], r, m, 6)
        g.tube([(x, y, z), (x + q * s * .42, y - .02, z - s * .50 * hang), (x + q * s * (.50 + .2 * q), y - .02, z - s * 1.15 * hang)], r, m, 6)
    g.ball(x, y - .02, z, r * 1.9, m, 8)


def curve_(g, x, y, z, w, h, m, r=.012, n=8):
    """a mouth, a brow: w wide, its middle h lower than its ends"""
    g.tube([(x - w / 2 + w * k / n, y, z - h * (1 - (2 * k / n - 1) ** 2)) for k in range(n + 1)], r, m, 6)


def loft(g, rings, mat, n=30, p=2., cap=True):
    """a body out of ovals [(z, rx, ry, cx, cy)] from below to above; p > 2 makes them squarer"""
    f = lambda w: math.copysign(abs(w) ** (2 / p), w)
    v0 = len(g.v)
    for z, rx, ry, cx, cy in rings:
        for k in range(n):
            t = k * 2 * PI / n
            g.v.append((cx + rx * f(math.cos(t)), cy + ry * f(math.sin(t)), z))
    for j in range(len(rings) - 1):
        for k in range(n):
            a, b = v0 + j * n, v0 + (j + 1) * n
            g.face((a + k, a + (k + 1) % n, b + (k + 1) % n, b + k), mat, True)
    if cap:
        g.face(tuple(range(v0 + (len(rings) - 1) * n, v0 + len(rings) * n)), mat)


def pillow(g, x, y, z, rx, ry, rz, mat, e=.55, nu=26, nv=14):
    """an upholstered block: something between a ball and a box"""
    f = lambda w: math.copysign(abs(w) ** e, w)

    def fn(u, v):
        t, q = -u * 2 * PI, (v - .5) * PI
        return x + rx * f(math.cos(q)) * f(math.cos(t)), y + ry * f(math.cos(q)) * f(math.sin(t)), z + rz * f(math.sin(q))
    g.sheet(fn, nu, nv, mat)


def eye(g, x, y, z, r, look=(0., 0.), lid=0., skin='#e8402a', sleepy=0.):
    g.ball(x, y, z, r, flat('#ffffff', .25), 14)
    g.ball(x + look[0] * r, y - r * .62, z + look[1] * r, r * .52, flat('#15101c', .15), 10)
    g.ball(x + look[0] * r - r * .16, y - r * 1.08, z + look[1] * r + r * .2, r * .15, flat('#ffffff', .1), 6)


def plaster(g, x, y, z, s=.13, deg=35, cross=True, c='#ffe2bc'):
    """a sticking plaster, or two of them"""
    for a in ((deg, deg - 90) if cross else (deg,)):
        q = len(g.v)
        g.box(x - s, x + s, y - .008, y, z - s * .30, z + s * .30, C(c, .16, .8))
        g.box(x - s * .3, x + s * .3, y - .012, y - .008, z - s * .26, z + s * .26, C('#fff4e0', .16, .8))
        tilt(g, q, a, x, z)


def crack(g, pts, y, c='#2a2036', r=.008):
    g.tube([(a, y, b) for a, b in pts], r, flat(c, .6), 4)


def thing(fn=None, power=30, high=1.2):
    """puts what fn(i) builds round (0, 0, 0) to the foot of the picture, with a lamp of its own: the street has few"""
    def deco(f):
        def g(K, i):
            random.seed(7)
            with moved(T(X(K.u), D(K.y), 0)):
                f(i)
            x, y = X(K.u), D(K.y)
            tf.key(x, y, high * .6, power, '#ffe6c0', .9, -1.5, -2.6, 1.7)
            tf.key(x, y, high * .6, power * .35, '#b8c4ff', .9, 1.9, -2.0, .9)
        return g
    return deco(fn) if fn else deco


def art(name, draw):
    """a painted picture, made once"""
    p = os.path.join(core.CACHE, f'thing_calls_{name}.png')
    if not os.path.exists(p):
        draw().save(f'{p}.{os.getpid()}', 'PNG')
        os.replace(f'{p}.{os.getpid()}', p)
    return p


# ================================================================================================= the cake
WAX = ('#ff5a4a', '#ffd23c', '#4ab4f0', '#ffffff', '#7ad87a')


def candle(g, x, y, z, lit=True, c='#ffffff', h=.125, bend=0., big=1.):
    g.tube([(x, y, z), (x + bend * .4, y, z + h * .6), (x + bend, y, z + h)], .0135 * big, C(c, .34), 6)
    if lit:
        g.lathe([(0, -.012), (.020, .006), (.026, .026), (.016, .056), (0, .092)], x + bend, y, z + h + .008, emit('#ffc030', 6., 2.5), 9)
        if big > 1:
            g.lathe([(0, -.05), (.05, .0), (.062, .05), (.038, .12), (0, .20)], x + bend, y, z + h + .03, emit('#ffb428', 7., 2.5), 14)
            g.lathe([(0, -.02), (.026, .01), (.030, .04), (0, .11)], x + bend, y - .05, z + h + .02, emit('#fff4b0', 7., 3.0), 10)
    else:
        g.tube([(x + bend, y, z + h), (x + bend + .004, y, z + h + .02)], .005, flat(INK), 4)


def tier(r, h, c, pipe, n, lit, seed=0, inner=0., squash=1., lost=0, crooked=0.):
    """one storey of the cake, standing on 0, 0, 0: n candles round its edge, lit = share that still burns"""
    g, rnd, m, p = G('tier'), random.Random(seed), C(c, .15, .6), C(pipe, .17, .55)
    R_ = r * (2 - squash)
    h = h * squash
    g.lathe([(R_, 0), (R_ * 1.01, h * .5), (R_, h - .03), (R_ - .012, h - .008), (R_ - .035, h), (0, h)], 0, 0, 0, m, 40)
    fine = G('icing noink')
    k_ = round(R_ * 52)
    for k in range(k_):                                              # piping below, a garland, a string of pearls above
        t = 2 * PI * k / k_
        fine.ball(R_ * math.cos(t), R_ * math.sin(t), .024, .036, p, 8)
        fine.ball(R_ * 1.0 * math.cos(t), R_ * 1.0 * math.sin(t), h - .012, .019, p, 6)
    s_ = max(6, round(R_ * 20))
    for k in range(s_):
        a0, da = 2 * PI * k / s_, 2 * PI / s_
        fine.tube([(R_ * 1.02 * math.cos(a0 + da * q / 6), R_ * 1.02 * math.sin(a0 + da * q / 6), h * (.76 - .34 * math.sin(PI * q / 6))) for q in range(7)], .013, p, 5)
        fine.ball(R_ * 1.02 * math.cos(a0), R_ * 1.02 * math.sin(a0), h * .77, .024, C(RED, .2, .3), 7)
    g.build()
    fine.build()
    g = G('candles noink sharp')
    burn = [k * lit % 1. + 1e-6 < lit for k in range(n)]
    for k in range(n):
        if k < lost:
            continue
        t, q = 2 * PI * (k + .5) / n, R_ - .055
        candle(g, q * math.cos(t), q * math.sin(t), h, burn[k], WAX[k % 5], bend=rnd.uniform(-crooked, crooked))
    g.build()


def champion(k=1., hat=True, up=True):
    """Mr. Abel in marzipan: seventy-five and both fists up"""
    g, sk, coat = G('abel'), C('#f0b088', .18), C('#2f5fb0', .18)
    B = lambda x, y, z, r, m, rz=None: g.ball(x * k, y * k, z * k, r * k, m, 12, rz=(rz or r) * k)
    for q in (-1, 1):
        g.tube([(q * .040 * k, 0, 0), (q * .036 * k, 0, .09 * k)], .026 * k, C('#fff4e0', .18), 8)
        z = .27 if up else .14
        g.tube([(q * .06 * k, 0, .165 * k), (q * .125 * k, -.01 * k, (.16 + .01 * q) * k), (q * .125 * k, -.02 * k, z * k)], .022 * k, coat, 8)
        B(q * .125, -.02, z + .03, .050, C('#ff3a30', .22, .3))
    B(0, 0, .13, .070, coat, .080)
    B(0, -.005, .245, .070, sk)
    B(0, -.070, .238, .018, C('#ff8a6a', .2))
    for q in (-1, 1):
        B(q * .027, -.062, .258, .010, flat(INK))
        B(q * .024, -.066, .220, .023, C('#ffffff', .2), .012)      # the moustache
        B(q * .066, .0, .245, .026, C('#ffffff', .2))
    if hat:
        g.lathe([(.100 * k, 0), (.100 * k, .010 * k), (.072 * k, .012 * k), (.068 * k, .058 * k), (0, .064 * k)], 0, 0, .285 * k, C('#ffd23c', .2), 16)
        g.lathe([(.0745 * k, .012 * k), (.0735 * k, .030 * k)], 0, 0, .285 * k, C(RED, .2), 16)
    g.build()


@thing
def carry_cake(i):
    cy = .50
    g = G('board')
    g.lathe([(.40, 0), (.44, .012), (.50, .030), (.505, .044), (.48, .044), (0, .036)], 0, cy, 0, C('#cfe0f4', .16, .2), 44)
    for k in range(30):
        t = k * PI / 15
        g.ball(.495 * math.cos(t), cy + .495 * math.sin(t), .036, .018, C('#eef6ff', .2, .2), 6)
    at = [(0, 0, 0), (0, 0, 0), (0, 0, 0)]                            # dx, dz, tilt of the three storeys
    lit = [1., .667, .334, 0.][i]
    if i == 1:
        at = [(0, 0, 0), (.035, 0, 4), (.115, -.012, 17)]
    if i == 2:
        at = [(0, 0, -3), (-.075, .005, -12), (.075, -.025, 24)]
    if i == 3:
        at = [(0, 0, 3), (.05, -.05, -11), (0, 0, 0)]
    c = [('#fff6e8', '#ff8ab4'), ('#ff9cc0', '#fff6e8'), ('#fff6e8', '#ff8ab4')]
    hs = [.29, .26, .21]
    z = .042
    for j, (r, h, n) in enumerate(((.425, hs[0], 33), (.310, hs[1], 25), (.200, hs[2], 17))):
        if i == 3 and j == 2:
            break
        q = .74 if i == 3 else 1.
        dx, dz, a = at[j]
        with moved(T(dx, cy, z + dz) @ turn(a, 'Y')):
            tier(r, h, *c[j], n, lit, j, squash=q, lost=[0, 2, 6, (12, 17)[j % 2]][i] if j < 2 else [0, 1, 4, 0][i], crooked=[0, .012, .030, .035][i])
        z += h * q
    if i < 3:
        dx, dz, a = at[2]
        with moved(T(dx, cy, z - hs[2] + dz) @ turn(a, 'Y') @ T(0, 0, hs[2]) @ turn([0, 6, -30][i], 'Y')):
            champion(1.2)
    if i in (1, 2):                                                    # smoke of those that have gone out
        s = G('smoke noink')
        for x, z0 in ((.33, .64), (-.24, .82), (-.36, .58)):
            s.tube([(x + .022 * math.sin(k * 1.1), cy - .28, z0 + k * .035) for k in range(6)], [.006, .011, .013, .012, .008, .004], C('#d8d4ec', .2), 5)
        s.build()
    if i >= 1:                                                         # a piece of icing has slid down, a cherry with it
        for a, b, r_ in ((.24, .05, .055), (.30, .03, .040), (.19, .035, .040))[:1 + i]:
            g.ball(a, cy - .42, b + .03, r_, C(c[1][0], .15), 10, rz=r_ * .6)
        g.ball(-.30, cy - .40, .075, .034, C(RED, .22, .2), 10)
    g.build()
    g = G('string noink sharp')
    if i == 2:
        hoop(g, 0, cy, .20, .452, .452, slope=.02, r=.020)
        hoop(g, -.05, cy, .47, .345, .345, slope=-.05, r=.020)
        for q in (-1, 1):                                              # over the top, like a parcel
            g.tube([(q * .20 - .02, cy - .42, .05), (q * .19 - .02, cy - .44, .32), (q * .15 - .04, cy - .325, .36), (q * .13 - .04, cy - .335, .60), (q * .09 + .03, cy - .215, .64), (q * .08 + .06, cy - .20, .80)], .020, C(STRING, .22, .8), 6)
        bow(g, -.03, cy - .47, .20, .17, r=.022)
    if i == 3:
        # the third storey has come to sit beside the others; the string holds what there is; one candle burns, and what a flame
        with moved(T(.33, cy - .20, .10) @ turn(68, 'Y')):
            tier(.165, .17, *c[2], 9, 0., 5, crooked=.03)
        with moved(T(-.07, cy - .03, .455) @ turn(-8, 'Y')):
            champion(1.18)
        with moved(T(-.07, cy - .03, .455)):
            candle(g, .105, cy - .06, .72, True, '#ff5a4a', .15, 0., 1.8)
        hoop(g, 0, cy, .15, .49, .49, slope=-.03, r=.021)
        hoop(g, .04, cy, .33, .385, .385, slope=.05, r=.021)
        for q in (-1, 1):
            g.tube([(q * .17, cy - .47, .05), (q * .16, cy - .49, .22), (q * .13 + .03, cy - .385, .27), (q * .11 + .03, cy - .37, .43)], .021, C(STRING, .22, .8), 6)
        bow(g, -.02, cy - .515, .16, .17, r=.022)
        for a, b in ((-.42, .055), (-.35, .045), (.46, .05)):
            g.ball(a, cy - .20, b, .035, C(c[0][1], .16), 8, rz=.02)
    g.build()


# ================================================================================================= the clock
WOOD_ = ('#c0622e', '#8a3c1e', '#e08a48')


def c_wood(n=0):
    return wood(WOOD_[n], .4, .35, .15, along='z')


def clock_door(glass_=True):
    """its lower left corner at 0, 0"""
    g, m = G('door'), C(WOOD_[2], .10, .35)
    for a in ((0, .46, 0, .07), (0, .46, .69, .76), (0, .07, 0, .76), (.39, .46, 0, .76)):
        g.box(a[0], a[1], -.035, 0, a[2], a[3], m)
    g.build()
    g = G('pane noink sharp')
    g.box(.07, .39, -.016, -.010, .07, .69, clear('#bfe4f0', .22))
    for a, w in ((.13, .035), (.20, .015)):
        g.poly([(a, -.018, .30), (a + w, -.018, .30), (a + w + .12, -.018, .62), (a + .12, -.018, .62)], C('#f4fbff', .3))
    g.ball(.425, -.05, .38, .022, ms.gilt(), 10)
    g.build()


def hood(i, hands, crest=True):
    g, m, d = G('hood'), c_wood(), c_wood(1)
    gl = ms.gilt()
    g.box(-.43, .43, -.03, .36, 0, .07, d)
    g.box(-.38, .38, 0, .34, .07, .66, m)
    g.box(-.43, .43, -.03, .36, .66, .71, d)
    if crest:                                                         # two swan necks and a ball between them
        for q in (-1, 1):
            p = [(q * .43, .71), (q * .43, .76), (q * .30, .80), (q * .17, .90), (q * .10, .90), (q * .09, .83), (q * .16, .74), (q * .16, .71)]
            g.slab(p if q < 0 else p[::-1], .0, .06, m)
            if not (i >= 1 and q > 0):
                g.lathe([(.035, 0), (.040, .02), (.018, .035), (.032, .06), (.036, .08), (.018, .115), (0, .135)], q * .37, .03, .77, gl, 12)
        g.lathe([(.05, 0), (.03, .03), (.065, .09), (.055, .14), (.015, .17), (0, .21)], 0, .03, .71, gl, 14)
    for q in (-1, 1):
        g.tube([(q * .345, -.015, .08), (q * .345, -.015, .65)], .026, gl, 10)
        for s in (.09, .63):
            g.ball(q * .345, -.015, s, .036, gl, 10)
    f, c = -.004, .355
    g.build()
    g = G('dial noink sharp')
    g.lathe([(.285, 0), (.285, -.016), (.250, -.026), (0, -.026)], 0, f, c, C('#fff6de', .22, .4), 40, 'y')
    g.ring(0, 0, c, .262, .300, f - .040, f, gl, 40)
    k_ = C(INK, .02)
    for n in range(12):
        t, L = n * PI / 6, .030 if n % 3 else .045
        q = len(g.v)
        g.box(-.013, .013, f - .034, f - .026, c + .205 - L, c + .205 + .018, k_)
        tilt(g, q, math.degrees(t), 0, c)
    for q in (-1, 1):                                                 # sun and moon, and he has a face after all these years
        g.ball(q * .085, f - .028, c + .085, .024, k_, 10, rz=.030)
        g.ball(q * .150, f - .022, c - .01, .040, C('#ff9a7a', .2), 10, ry=.012)
    h, mi = hands
    for t, L, w in ((h, .135, .021), (mi, .205, .015)):
        t = math.radians(t)
        p = (L * math.sin(t), L * math.cos(t))
        g.rod((-p[0] * .15, f - .048, c - p[1] * .15), (p[0], f - .048, c + p[1]), w, k_, 6)
        g.ball(p[0] * .80, f - .048, c + p[1] * .80, w * 1.9, k_, 8)
    g.ball(0, f - .05, c, .034, gl, 12)
    g.build()


def pendulum(g, x, y, z, a=0., L=.52):
    q = len(g.v)
    gl = C('#ffc83c', .24, .2)
    g.box(-.010 + x, .010 + x, y - .006, y, z - L, z, gl)
    g.lathe([(.098, 0), (.098, -.014), (.075, -.026), (0, -.030)], x, y, z - L, gl, 26, 'y')
    g.lathe([(.050, -.030), (.045, -.036), (0, -.036)], x, y, z - L, C('#fff0b0', .3, .2), 18, 'y')
    tilt(g, q, a, x, z)


@thing(high=2., power=36)
def carry_clock(i):
    with moved(SC(.94)):
        tall_case(i)


def tall_case(i):
    m, d, gl = c_wood(), c_wood(1), ms.gilt()
    lean = [(0, 0), (0, 3), (-3, 9), (7, -13)][i]                    # trunk, hood
    g = G('base')
    g.box(-.42, .42, .0, .40, 0, .09, d)
    g.box(-.37, .37, .03, .38, .09, .50, m)
    g.box(-.41, .41, .0, .40, .50, .56, d)
    g.slab([(-.24, .17), (.24, .17), (.24, .43), (-.24, .43)], .015, .03, C(WOOD_[2], .10, .35))
    g.ball(0, .015, .30, .075, C(WOOD_[1], .08), 4, ry=.012)
    if i >= 2:                                                        # one foot is a book by now
        g.box(-.45, -.20, -.02, .20, -.0, .05, C('#3a7ac0', .16))
        g.box(-.44, -.21, -.025, .19, .010, .040, C('#fff6e0', .2))
    g.build()
    with moved(T(0, 0, .56) @ turn(lean[0], 'Y')):
        t = G('trunk')
        t.box(-.30, .30, .05, .36, 0, .86, m)
        t.box(-.19, .19, .044, .05, .06, .80, flat('#2a1420', .5))
        for q in (-1, 1):
            t.tube([(q * .10, .036, .80), (q * .10, .036, .40 + .10 * q)], .006, gl, 4)
            t.lathe([(0, 0), (.036, 0), (.036, .13), (0, .15)], q * .10, .020, .30 + .10 * q, gl, 12)
        if i < 3:
            pendulum(t, 0, .020, .80, [0, 9, -10][i], .50)
        t.build()
        if i == 0:
            with moved(T(-.23, .040, .05)):
                clock_door()
        if i == 1:                                                    # one hinge has had enough
            with moved(T(.20, -.02, .02) @ turn(28, 'Y') @ turn(-10, 'Z')):
                clock_door()
        if i == 2:
            with moved(T(-.27, -.005, .07) @ turn(-6, 'Y')):
                clock_door()
        with moved(T(0, 0, .86) @ turn(lean[1], 'Y')):
            hood(i, [(-48, 58), (-48, 66), (-70, 40), (-112, 112)][i], i < 3)
            q = G('top')
            if i == 3:                                                # the crest has gone, a spring has come
                pts = [(.13 + .035 * k / 40 + .060 * math.cos(k * .72), .15 + .060 * math.sin(k * .72), .72 + .0062 * k) for k in range(44)]
                q.tube(pts, .015, C('#e8f0ff', .22, .2), 6)
                q.lathe([(.05, 0), (.03, .03), (.065, .09), (.055, .14), (.015, .17), (0, .21)], .16, .15, .98, gl, 14)
                plaster(q, -.17, -.040, .56, .12, -35)
            q.build()
        s = G('string noink sharp')
        if i == 2:
            for z, k in ((.18, .02), (.62, -.03)):
                for y_ in (-.055,):
                    s.tube([(-.33, .20, z - k), (-.32, y_ + .04, z - k), (-.22, y_, z - k * .5), (.22, y_, z + k * .5), (.32, y_ + .04, z + k), (.33, .20, z + k)], .022, C(STRING, .22, .8), 6)
            bow(s, .02, -.08, .62, .16, r=.023)
        if i == 3:                                                    # his door is a belt, his pendulum a tongue
            with moved(T(-.40, -.02, .43) @ turn(96, 'Y')):
                clock_door()
            for z, k in ((.10, .03), (.70, -.04)):
                s.tube([(-.33, .20, z - k), (-.32, -.01, z - k), (-.22, -.05, z - k * .5), (.22, -.05, z + k * .5), (.32, -.01, z + k), (.33, .20, z + k)], .022, C(STRING, .22, .8), 6)
            for q_ in (-1, 1):
                s.tube([(q_ * .16, -.05, .06), (q_ * .15, -.075, .38), (q_ * .14, -.05, .74)], .020, C(STRING, .22, .8), 6)
            bow(s, 0, -.09, .70, .18, r=.024)
        s.build()
    if i == 3:
        p = G('tongue')
        pendulum(p, .03, -.10, .60, -14, .30)
        p.tube([(.40, .10, .0), (.52, .05, .90), (.44, .05, 1.50)], .024, C('#ffd23c', .16), 8)      # a broomstick lends its back
        p.build()
    if i == 0:
        p = G('polish')
        bow(p, 0, -.05, .52, .13, '#ffd23c', .020)
        p.build()


# ================================================================================================= the plates
GLAZE = ('#2f78d0', '#2f78d0', '#e8443a', '#2f78d0', '#2f78d0', '#ffb830', '#2f78d0', '#34a878')


def plate(g, x, y, z, r, c, a=0., face=False, n=36):
    v = len(g.v)
    w, rim = C('#fffaf0', .17, .2), C(c, .18, .25)
    g.lathe([(r * .55, 0), (r * .60, .004), (r * .95, .026), (r, .034), (r * .985, .041), (r * .90, .036)], x, y, z, rim, n)
    g.lathe([(r * .90, .036), (r * .62, .014), (0, .012)], x, y, z, w, n)
    g.lathe([(r * .57, -.002), (r * .575, .008)], x, y, z, w, n)
    if face:
        g.lathe([(r * .50, .020), (r * .47, .0205)], x, y, z, rim, n)
        for k in range(5):
            t = k * 2 * PI / 5 + .3
            g.ball(x + .055 * math.cos(t), y + .055 * math.sin(t), z + .018, .040, C('#ff7a9a', .2), 8, rz=.012)
        g.ball(x, y, z + .024, .032, C('#ffd23c', .2), 8, rz=.012)
        for k in (-1, 1):
            g.ball(x + k * .13, y, z + .018, .055, C('#34a878', .2), 8, rz=.010, ry=.03)
    tilt(g, v, a, x, z)


def shard(g, x, y, z, s, a, c, seed=0):
    rnd, v = random.Random(seed), len(g.v)
    t0, w = rnd.uniform(.3, .5), rnd.uniform(.5, .9)
    out_ = [(s * math.cos(t0 + w * k / 4), s * math.sin(t0 + w * k / 4)) for k in range(5)]
    pts = [(0, 0)] + out_
    g.slab([(x + p, z + q) for p, q in pts], y - .012, y + .012, C('#fffaf0', .18, .2))
    e = [(x + p * 1.0, z + q * 1.0) for p, q in out_] + [(x + p * .86, z + q * .86) for p, q in out_[::-1]]
    g.slab(e, y - .016, y - .011, C(c, .2, .25))
    tilt(g, v, a, x, z)


@thing(high=1.3)
def carry_plates(i):
    g, r, cy = G('plates'), .43, .44
    step = .0415
    if i < 2:
        n = (31, 22)[i]
        for k in range(n):
            q = k / n
            dx = (.014 * math.sin(k * 1.3), .085 * math.sin(q * 5.2) * (.4 + q))[i] + .006 * (k * 7 % 5 - 2)
            plate(g, dx, cy + .008 * (k * 5 % 3 - 1), k * step, r, GLAZE[k * 3 % 8], (.0, 3.2 * math.cos(q * 5.2) * q)[i], k == n - 1)
        if i == 1:                                                    # nine have left; one of them only half
            z = n * step
            shard(g, .10, cy - .10, z + .03, .30, 10, GLAZE[2], 3)
            shard(g, -.27, .02, .012, .16, -20, GLAZE[0], 4)
            shard(g, .36, .02, .012, .13, 70, GLAZE[5], 5)
    if i == 2:
        for k in range(9):
            plate(g, .008 * (k * 7 % 5 - 2), cy, k * step, r, GLAZE[k * 3 % 8], .8 * (-1) ** k, k == 8)
        z = 9 * step
        # the others travel on top in a napkin
        m = cloth('#fff4e0', '#4a9ae0', .055)
        loft(g, [(z, .23, .20, 0, cy), (z + .06, .32, .26, 0, cy), (z + .17, .33, .27, .01, cy), (z + .27, .23, .19, 0, cy), (z + .33, .08, .07, 0, cy)], m, 26)
        for q in (-1, 1):
            g.slab([(q * .02, z + .33), (q * .28, z + .42), (q * .17, z + .56), (q * .06, z + .44)][::q], cy - .03, cy + .01, m)
        for x, a, s, c in ((-.21, 28, .24, 0), (.10, -10, .26, 2), (.20, -52, .22, 5)):
            shard(g, x, cy - .12, z + .22, s, a, GLAZE[c], int(9 + x * 10))
        g.build()
        g = G('string noink sharp')
        for q in (-1, 1):
            g.tube([(q * .40, cy - .18, -.0), (q * .435, cy - .14, .18), (q * .40, cy - .14, z + .02), (q * .30, cy - .24, z + .10), (0, cy - .12, z + .335)], .022, C(STRING, .22, .8), 6)
        g.tube([(-.15, cy - .40, 0), (-.15, cy - .45, .18), (-.13, cy - .40, z + .02), (0, cy - .29, z + .15), (0, cy - .10, z + .33)], .022, C(STRING, .22, .8), 6)
        hoop(g, 0, cy, .19, r + .015, r + .015, r=.022, slope=.01)
        bow(g, -.15, .0 - .035, .19, .15, r=.022)
        hoop(g, 0, cy, z + .33, .10, .09, r=.024)
    if i == 3:
        # one has been glued. You can count the pieces, and they want you to
        rnd = random.Random(5)
        for k in range(17):
            a = -.44 + .88 * ((k * 7 % 17) / 16)
            shard(g, a, .14 + .32 * rnd.random(), .02 + .10 * (1 - abs(a) / .5) * rnd.random(), rnd.uniform(.14, .22), rnd.uniform(-70, 70), GLAZE[k % 8], k)
        x, z, y, R_ = 0., .58, .20, .46
        rim, w = C('#2f78d0', .18, .25), C('#fffaf0', .19, .2)
        g.lathe([(R_ * .9, .03), (R_, 0), (R_ * .985, -.012), (R_ * .84, -.002)], x, y, z, rim, 44, 'y')
        g.lathe([(R_ * .84, -.002), (R_ * .60, .016), (0, .016)], x, y, z, w, 44, 'y')
        g.ring(x, 0, z, R_ * .54, R_ * .575, y + .008, y + .012, rim, 40)
        for k in range(5):
            t = k * 2 * PI / 5 + .3
            g.ball(x + .085 * math.cos(t), y + .012, z + .085 * math.sin(t), .062, C('#ff7a9a', .2), 10, ry=.014)
        g.ball(x, y + .002, z, .050, C('#ffd23c', .24), 10, ry=.014)
        for q in (-1, 1):
            g.ball(x + q * .19, y + .012, z - .03, .080, C('#34a878', .2), 10, ry=.012, rz=.034)
        g.build()
        g = G('glue noink sharp')
        gold = C('#ffb01c', .30, .3)
        for pts in ([(-.45, .10), (-.30, .16), (-.17, .06), (-.04, .20), (.08, .13), (.25, .24), (.33, .32)], [(-.04, .20), (-.07, .34), (.00, .455)], [(-.17, .06), (-.13, -.12), (-.24, -.26), (-.22, -.40)],
                    [(-.13, -.12), (.03, -.19), (.12, -.10), (.28, -.18), (.42, -.17)], [(.08, .13), (.17, .02), (.12, -.10)], [(.03, -.19), (.08, -.33), (.04, -.455)]):
            g.tube([(x + a, y - .016, z + b) for a, b in pts], .015, gold, 6)
        g.tube([(-.36, y - .02, z + .30), (-.14, y + .02, z + .60), (0, y + .02, z + .68), (.14, y + .02, z + .60), (.36, y - .02, z + .30)], .020, C(STRING, .22, .8), 6)
        bow(g, 0, y, z + .66, .14, r=.021)
        hoop(g, 0, y + .06, .15, .40, .20, r=.022, slope=.03)
    g.build()


# ================================================================================================= the ship in its bottle
def sail(g, x, y, z, w, h, c='#fff4dc', bulge=.07, c2=None):
    m = cloth(c, c2, .03) if c2 else C(c, .36, .7)
    g.sheet(lambda u, v: (x + w * (u - .5) * (1 - .14 * v) + bulge * math.sin(PI * v), y - .03 * math.sin(PI * u), z + h * v), 6, 6, m)
    g.tube([(x - w * .53, y, z), (x + w * .53, y, z)], .009, C('#8a4a24', .1), 5)
    g.tube([(x - w * .46, y, z + h), (x + w * .46, y, z + h)], .009, C('#8a4a24', .1), 5)


def mast(g, x, z, h, w, y=0., flag=True):
    g.tube([(x, y, z), (x, y, z + h)], .014, C('#a8602c', .1), 6)
    sail(g, x, y - .015, z + h * .10, w, h * .40)
    sail(g, x, y - .015, z + h * .56, w * .78, h * .32)
    if flag:
        g.slab([(x, z + h - .03), (x + .10, z + h + .005), (x, z + h + .035)], y - .006, y + .006, C(RED, .25))


@thing(high=1.)
def carry_ship(i):
    cy, cz, r = .36, .50, .37                                         # the axis of the bottle; its neck points to the right
    w = G('cradle')
    m = wood('#c88a4c', .5, .4, .2)
    w.box(-.50, .42, cy - .24, cy + .24, 0, .055, m)
    for x in (-.34, .24):
        w.slab([(x - .05, .05), (x + .05, .05), (x + .05, .20), (x - .05, .20)], cy - .30, cy + .30, m)
        for q in (-1, 1):
            w.box(x - .05, x + .05, cy + q * .28 - .05, cy + q * .28 + .05, .05, .30, m)
    w.build()
    s = G('sea noink')
    top = cz - .125
    a0 = math.asin((cz - top) / (r - .02))
    deep, foam = C('#1f78c8', .22, .3), C('#e8fbff', .3)
    R_ = lambda x: (r - .02) * (1 - .92 * max(0., (x - .26) / .16) ** 2 if x > .26 else 1 - .9 * max(0., (-.40 - x) / .12) ** 2) if -.52 < x < .42 else .02
    s.sheet(lambda u, v: (lambda x, t: (x, cy - R_(x) * math.cos(t), min(cz + R_(x) * math.sin(t), top)))(-.51 + .92 * u, -a0 - (PI - 2 * a0) * v), 26, 12, deep)
    s.sheet(lambda u, v: (lambda x: (x, cy + (v * 2 - 1) * R_(x) * math.cos(a0), top + .022 * math.sin(x * 26 + v * 4) * (1 if .1 < u < .9 else 0)))(-.51 + .92 * u), 40, 6, C('#38a0e0', .24, .25))
    for x in (-.40, -.22, .14, .29):
        s.tube([(x - .05, cy - .30, top + .012), (x, cy - .30, top + .034), (x + .06, cy - .30, top + .012)], .012, foam, 6)
    s.build()
    heel = [0, 3, -5, 7][i]
    with moved(T(-.07, cy, top - .02) @ turn(heel, 'Y')):
        h = G('ship')
        hull = [(-.27, .13), (-.30, .02), (-.22, -.05), (.20, -.05), (.27, .02), (.35, .15), (.22, .105), (-.12, .095), (-.14, .13)]
        h.slab(hull[::-1] if False else hull, -.075, .075, C('#c83a2c', .2))
        h.slab([(-.275, .10), (-.28, .062), (.27, .062), (.30, .10)], -.082, .082, C('#ffe8b0', .25))
        for k in range(5):
            h.ball(-.20 + k * .095, -.083, .026, .015, C('#ffd23c', .3), 7)
        h.tube([(.31, 0, .13), (.44, 0, .20)], .011, C('#a8602c', .1), 5)
        H = [(-.17, .34, .19), (.01, .39, .22), (.19, .31, .18)]
        for k, (x, L, wd) in enumerate(H):
            if k in ([0, 1, 2], [0, 1], [1], [])[i]:
                mast(h, x, .09, L, wd)
            else:
                h.tube([(x, 0, .09), (x + .006, 0, .14 + .02 * k)], .015, C('#a8602c', .1), 6)
        if i == 2:
            h.tube([(.045, -.03, .20), (.045, -.03, .38)], .012, C('#ffd23c', .2), 6)                   # a match for a splint
            for z in (.24, .28, .32):
                hoop(h, .02, -.01, z, .045, .035, r=.010, n=12)
        if i == 3:                                                   # the captain has not left her
            v = len(h.v)
            sk = C('#f4b48c', .25)
            h.tube([(.0, 0, .09), (.0, 0, .24)], [.060, .042], C('#22489a', .25), 10)
            h.ball(0, -.005, .295, .062, sk, 12)
            h.ball(0, -.03, .262, .055, C('#ffffff', .28), 10, rz=.042)
            for q in (-1, 1):
                h.ball(q * .022, -.058, .305, .009, flat(INK), 6)
            h.lathe([(.075, 0), (.070, .02), (.055, .055), (0, .060)], 0, 0, .335, C('#ffffff', .28), 14)
            h.lathe([(.077, .0), (.077, .018)], 0, 0, .333, C('#22489a', .25), 14)
            h.tube([(.03, 0, .22), (.10, -.02, .25)], .020, C('#22489a', .25), 7)
            h.tube([(-.03, 0, .22), (-.09, -.02, .16), (-.05, -.05, .13)], .020, C('#22489a', .25), 7)
            h.tube([(.115, -.02, .10), (.115, -.02, .47)], .012, C('#e8b060', .15), 6)
            h.sheet(lambda u, v_: (.12 + .21 * u, -.02 - .02 * math.sin(u * 5), .31 + .15 * v_ + .018 * math.sin(u * 6)), 8, 5, cloth('#ff5a4a', '#fff6e8', .035))
        h.build()
        if i in (1, 2):                                               # what fell lies in the water
            f = G('fallen noink')
            for k, (x, z, a) in enumerate(((.07, .09, 78), (-.08, .07, -84))[:i]):
                v = len(f.v)
                mast(f, x, z, .30, .17, -.16 - .05 * k)
                tilt(f, v, a, x, z)
            f.build()
    b = G('bottle noink sharp')
    gl = clear('#9fe8d4', .15, .05)
    prof = [(0, -.535), (.20, -.535), (.33, -.50), (r, -.42), (r, .24), (r * .90, .33), (.20, .41), (.115, .46), (.105, .62)]
    b.lathe(prof, 0, cy, cz, gl, 40, 'x')
    gr = C('#4ab89c', .16, .1)
    b.lathe([(.105, .60), (.140, .61), (.140, .655), (.105, .665)], 0, cy, cz, gr, 24, 'x')
    for k in range(2):                                                # its outline: thick green glass where one looks through it lengthwise
        sg = (1, -1)[k]
        b.tube([(x, cy - .02, cz + sg * (rr - .008)) for rr, x in prof[1:]], .013, gr, 6)
    b.tube([(-.532, cy - .02, cz - .20), (-.545, cy - .02, cz), (-.532, cy - .02, cz + .20)], .013, gr, 6)
    shine = C('#ffffff', .5, .2)
    for t, x0, x1, w_ in ((1.04, -.40, .12, .017), (.80, -.42, -.30, .013), (1.04, .18, .23, .014)):
        b.tube([(x0 + (x1 - x0) * k / 6, cy - (r + .004) * math.cos(t), cz + (r + .004) * math.sin(t)) for k in range(7)], [.004] + [w_] * 5 + [.004], shine, 6)
    if i < 3:
        v = len(b.v)
        b.lathe([(.082, 0), (.095, .10), (.09, .135), (0, .135)], .60, cy, cz, C('#d89a58', .12, .9), 18, 'x')
        if i:
            tilt(b, v, -14 * i, .62, cz)
    else:                                                             # the cork stayed behind: a carrot does it too
        b.lathe([(.085, 0), (.090, .05), (0, .07)], .60, cy, cz, C('#ff8a2a', .2), 16, 'x')
        for q in (-1, 0, 1):
            b.tube([(.66, cy, cz), (.72, cy, cz + q * .05 + .01), (.74, cy, cz + q * .11 + .04)], [.014, .022, .008], C('#4ac05a', .2), 6)
    yf = cy - r - .012
    if i >= 1:
        crack(b, [(.20, cz + .02), (.10, cz + .07), (.13, cz - .02), (.03, cz - .04)], cy - r - .004, '#ffffff', .009)
    if i >= 2:
        crack(b, [(-.36, cz + .15), (-.27, cz + .08), (-.33, cz + .02)], cy - r + .012, '#ffffff', .009)
        plaster(b, .20, yf, cz - .20, .085, 35)
        for x in ((-.30, .30) if i == 2 else (-.36, .33)):
            rr = (r if x < .3 else r * .93) + .015
            b.tube([(x + .02 * math.sin(k * .8), cy + rr * math.sin(k * 2 * PI / 30), cz + rr * math.cos(k * 2 * PI / 30)) for k in range(31)], .019, C(STRING, .22, .8), 6)
        bow(b, -.30 if i == 2 else -.36, cy - .20, cz + r + .0, .14, r=.021)
    b.build()


# ================================================================================================= the tomato that has never seen the sky
def leaf_t(g, x, y, z, L, a, c='#4cc04c', droop=.12, w=.30):
    """a tomato leaf with its teeth; a = direction in degrees (0 right, 90 up)"""
    v = len(g.v)
    out_ = [(0, 0), (.10, .16), (.06, .20), (.26, .34), (.24, .40), (.46, .42), (.46, .48), (.66, .36), (.68, .40), (.84, .20), (1., 0)]
    m, m2 = C(c, .17, .6), C(shade(c, -.28), .12, .6)
    up_, dn = [(p * L, q * w * L * 1.9) for p, q in out_], [(p * L, -q * w * L * 1.9) for p, q in out_]
    bend = lambda p, q: (x + p, y - .05 * math.sin(p / L * PI) - abs(q) * .3, z + q - droop * (p / L) ** 2 * L)
    for k in range(len(up_) - 1):
        for s in (up_, dn):
            f = [bend(s[k][0], 0), bend(s[k + 1][0], 0), bend(*s[k + 1]), bend(*s[k])]
            g.poly(f if s is up_ else f[::-1], m if s is up_ else m2)
    g.tube([bend(L * k / 6, 0) for k in range(7)], [.016, .014, .012, .010, .008, .006, .003], C('#a8e07a', .2), 5)
    for k in (1, 2, 3):
        for s in (-1, 1):
            p = bend(L * .22 * k, 0)
            q = bend(L * (.22 * k + .16), s * w * L * .38)
            g.tube([(p[0], p[1] - .004, p[2]), (q[0], q[1] - .006, q[2])], .006, C('#a8e07a', .2), 4)
    c_, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
    g.v[v:] = [(x + (p - x) * c_ - (h - z) * s_, b, z + (p - x) * s_ + (h - z) * c_) for p, b, h in g.v[v:]]


@thing(high=1.2)
def carry_tomato(i):
    g, cy = G('plant'), .33
    pot = C('#d8703c', .13, .8)
    prof = [(.21, 0), (.285, .34), (.33, .34), (.335, .44), (.30, .44), (.29, .40), (0, .40)]
    g.lathe(prof, 0, cy, 0, pot, 30)
    g.lathe([(.291, .385), (0, .405)], 0, cy, 0, C('#5a3426', .1, .95), 24)
    g.lathe([(.2425, .13), (.2475, .15), (.264, .23), (.268, .25)], 0, cy, .0, C('#ffe2a8', .16), 30)          # a painted band, by the gardener: suns
    for k in range(9):
        t = -PI / 2 + (k - 4) * .52
        g.ball(.262 * math.cos(t), cy + .262 * math.sin(t), .19, .024, C('#ff9a20', .22), 8)
    lean = [0, 5, -6, 16][i]
    stem_ = [(0, 0), (.02, .20), (-.01, .42), (.03, .62), (.02, .80)]
    with moved(T(0, cy, .40) @ turn(lean, 'Y')):
        p = G('stem')
        gr = C('#5ab848', .16)
        p.tube([(a, 0, b) for a, b in stem_], [.034, .030, .027, .023, .014], gr, 8)
        L = .52
        if i == 0:
            leaf_t(p, .01, -.02, .30, L, 160)
            leaf_t(p, .02, -.02, .46, L, 28)
            leaf_t(p, .02, 0., .74, L * .92, 112, droop=-.05)
        if i == 1:
            leaf_t(p, .01, -.02, .30, L, 160)
            leaf_t(p, .02, -.04, .46, L, -68, '#a8b83c', .05)          # it hangs by a thread
            leaf_t(p, .02, 0., .74, L * .92, 112, droop=-.05)
        if i == 2:
            leaf_t(p, .01, -.02, .30, L, 172, droop=.25)
            leaf_t(p, .02, 0., .74, L * .92, 100, droop=-.05)
        if i == 3:
            leaf_t(p, .02, 0., .76, L * .95, 74, droop=-.10)
        if i >= 1:
            p.tube([(.02, 0, .46), (.09, -.02, .50)], [.018, .010], gr, 6)
        if i >= 2:
            p.tube([(.02, 0, .30), (-.06, -.02, .33)] if i == 3 else [(.02, 0, .56), (.08, -.01, .60)], [.018, .010], gr, 6)
        # the one it is all about. She has not got a scratch
        tx, tz = .175, .20
        p.tube([(.0, -.02, .40), (.10, -.12, .44), (tx, -.16, tz + .17)], .016, gr, 6)
        p.ball(tx, -.17, tz, .185, C('#ff3424', .20, .12), 26, rz=.165)
        p.ball(tx - .062, -.315, tz + .068, .036, C('#ffe0d0', .4, .1), 10, ry=.012, rz=.024)
        for k in range(6):
            t = k * PI / 3 + .2
            p.tube([(tx, -.17, tz + .165), (tx + .07 * math.cos(t), -.17 + .07 * math.sin(t), tz + .172), (tx + .125 * math.cos(t), -.17 + .125 * math.sin(t), tz + .135)], [.020, .016, .004], gr, 6)
        if i < 2:
            for a, b in ((-.12, .60), (-.05, .52)):
                for k in range(5):
                    t = k * 2 * PI / 5
                    p.ball(a + .030 * math.cos(t), -.05, b + .030 * math.sin(t), .020, C('#ffe03c', .3), 6, ry=.010)
                p.ball(a, -.062, b, .015, C('#ff9a20', .3), 6)
        p.build()
    b = '#e8c078'
    if i < 2:
        g.tube([(-.09, cy + .06, .36), (-.10, cy + .06, 1.24 - .0 * i)], .022, C(b, .13), 8)
        for z in (.62, .86):
            hoop(g, -.045 + (.03 if i else 0) * (z - .4) * 2, cy + .03, z, .085, .06, c='#fff0c8', r=.013, n=14)
    if i == 1:
        crack(g, [(-.15, .335), (-.10, .27), (-.13, .20)], cy - .245, '#7a2c18', .012)
        g.slab([(.10, .345), (.24, .345), (.17, .445)], cy - .325, cy - .30, C('#5a3426', .08))                       # a corner is missing
    if i == 2:                                                       # a wooden spoon in the place of the stake
        v = len(g.v)
        g.tube([(-.10, cy - .02, .36), (-.10, cy - .02, 1.05)], .024, C('#f0c078', .15), 8)
        g.ball(-.10, cy - .02, 1.12, .075, C('#f0c078', .15), 14, rz=.105, ry=.03)
        tilt(g, v, -4, -.10, .4)
        for z in (.56, .74, .92):
            hoop(g, -.07, cy - .02, z, .085, .07, r=.017, n=16)
            hoop(g, -.07, cy - .02, z + .035, .085, .07, r=.017, n=16)
        bow(g, -.09, cy - .12, .76, .13, r=.018)
    g.build()
    g = G('string noink sharp')
    if i >= 2:
        crack(g, [(.02, .335), (.07, .25), (.02, .17), (.06, .07), (.03, 0)], cy - .262, '#6a2412', .013)
        crack(g, [(-.17, .335), (-.12, .22), (-.16, .10)], cy - .225, '#6a2412', .012)
        for z, r_ in ((.11, .238), (.30, .283)):
            hoop(g, 0, cy, z, r_, r_, r=.021, slope=.012)
        bow(g, .11, cy - .275, .30, .14, r=.021)
    if i == 3:                                                       # a crutch, padded
        y = -.045
        g.tube([(.50, y, .0), (.34, y, .33)], .026, C(b, .15), 8)
        pad = [(.14, y, .43), (.21, y, .355), (.32, y, .33), (.44, y, .365), (.50, y, .45)]
        g.tube(pad, .026, C(b, .15), 8)
        g.tube([(x_, y - .006, z_ + .014) for x_, y, z_ in pad], .036, C('#fff4e0', .2), 8)
        plaster(g, -.13, cy - .27, .22, .085, 30, False)
    g.build()


# ================================================================================================= a guest is checking out
def claw(g, x, z, a, s=1., open_=.5, y=-.10, f=1, c='#ff4e30'):
    """a big claw: its wrist at x, z, pointing to a (degrees, 0 right, 90 up); f = the side of the thumb"""
    v = len(g.v)
    m, p = C(c, .20, .3), C('#ffb08a', .2)
    g.ball(x + .11 * s, y, z, .115 * s, m, 16, rz=.092 * s, ry=.065 * s)
    k = open_ * 34
    for q, L, w in ((1, .24, .062), (-1, .20, .046)):
        u = len(g.v)
        qx, qz = x + .16 * s, z + q * f * .040 * s
        g.tube([(qx, y, qz), (qx + L * .45 * s, y, qz + q * f * .035 * s), (qx + L * .85 * s, y, qz + q * f * .012 * s), (qx + L * s, y, qz - q * f * .022 * s)], [w * s, w * s * .95, w * s * .55, .006], m, 9)
        for j in range(3):
            g.ball(qx + (.05 + .05 * j) * s, y - .02, qz - q * f * (.030 - .004 * j) * s, .013 * s, C('#fff0d8', .25), 6)
        c_, s_ = math.cos(math.radians(q * f * k)), math.sin(math.radians(q * f * k))
        g.v[u:] = [(qx + (a_ - qx) * c_ - (h - qz) * s_, b_, qz + (a_ - qx) * s_ + (h - qz) * c_) for a_, b_, h in g.v[u:]]
    g.ball(x + .10 * s, y - .058 * s, z + .02 * s, .045 * s, p, 8, ry=.012)
    c_, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
    g.v[v:] = [(x + (a_ - x) * c_ - (h - z) * s_, b_, z + (a_ - x) * s_ + (h - z) * c_) for a_, b_, h in g.v[v:]]


@thing(high=1.1)
def carry_lobster(i):
    cy = .36
    g = G('bucket')
    zinc, z2 = C('#a8c0d8', .10, .25), C('#dcecfa', .16, .2)
    r0, r1, h = .27, .35, .44
    dent = lambda t, v: -.075 * math.exp(-((t + 1.05) ** 2) / .08 - (v - .55) ** 2 / .05) * (i >= 2) - .06 * math.exp(-((t + 2.3) ** 2) / .06 - (v - .35) ** 2 / .05) * (i >= 1)
    g.sheet(lambda u, v: (lambda t, r: ((r) * math.cos(t), cy + (r) * math.sin(t), h * v))(-PI - u * 2 * PI if False else -PI + u * 2 * PI, r0 + (r1 - r0) * v + dent(-PI + u * 2 * PI, v)), 48, 12, zinc)
    for z, r in ((.012, r0 + .004), (h, r1 + .004)):
        hoop(g, 0, cy, z, r, r, '#dcecfa', .020, n=40)
    hoop(g, 0, cy, .30, r0 + .055 + .004, r0 + .055 + .004, '#dcecfa', .010, n=40) if i < 1 else None
    g.lathe([(r1 - .01, h - .05), (0, h - .05)], 0, cy, 0, C('#2a88c0', .22, .1), 30)
    # the label of his suitcase: he came with one, and leaves with the bucket
    v = len(g.v)
    g.slab([(-.20, .12), (.02, .12), (.02, .27), (-.20, .27)], .035, .045, C('#ffe6a0', .2))
    k_ = C('#2f5fc0', .2)                                             # a room key
    g.ring(-.145, 0, .195, .016, .036, .026, .034, k_, 16)
    g.box(-.112, -.015, .026, .034, .186, .204, k_)
    for x in (-.050, -.024):
        g.box(x - .008, x + .008, .026, .034, .158, .190, k_)
    tilt(g, v, [-6, 10, 16, -14][i], -.09, .2)
    for x in (-1, 1):
        g.ball(x * r1, cy - .02, h - .05, .030, z2, 8)
    g.build()

    red = ('#ff5a34', '#ff5230', '#f0281c', '#ff5230')[i]
    b, m, pale = G('lobster'), C(red, .20, .3), C('#ffb48c', .2)
    y = cy - .06
    b.ball(0, y, .56, .175, m, 22, rz=.27, ry=.14)
    b.ball(0, y - .075, .50, .115, pale, 16, rz=.19, ry=.08)
    for k in range(3):
        curve_(b, 0, y - .152 + .012 * k, .55 - .075 * k, .15, .018, m, .009)
    b.ball(0, y - .02, .76, .150, m, 20, rz=.135, ry=.125)
    fz, fy = .765, y - .140
    # feelers and eyes on stalks
    fl = [((-.10, .22), (.12, .24)), ((-.16, .13), (.16, .20)), ((-.20, .28), (.20, .28)), ((-.16, -.16), (.17, -.14))][i]
    for q, (a, c) in zip((-1, 1), fl):
        b.tube([(q * .05, y - .05, .87), (q * .05 + a * .5, y - .07, .90 + c * .8), (q * .05 + a * 1.2, y - .07, .90 + c * 1.05), (q * .05 + a * 1.9, y - .07, .90 + c * .75)], [.015, .013, .010, .006], m, 6)
        b.tube([(q * .065, y - .06, .83), (q * .088, y - .10, .905)], .026, m, 8)
        ex, ey, ez = q * .090, y - .125, .935
        eye(b, ex, ey, ez, .062, [(.18, .10), (.30, -.10), (0, -.12), (0, 0)][i])
        if i == 3:                                                   # eyes shut
            b.ball(ex, ey - .004, ez, .067, m, 14)
            curve_(b, ex, ey - .070, ez + .0, .085, .022, flat(INK), .010)
        if i == 1:                                                   # half shut
            b.ball(ex, ey - .002, ez + .030, .067, m, 14, rz=.040)
        if i == 2:
            b.tube([(ex - q * .070, ey - .055, ez + .012), (ex + q * .075, ey - .045, ez + .082)], .021, flat('#5a0c14', .5), 7)
    k_ = flat('#4a0a1c', .5)
    if i == 0:
        curve_(b, 0, fy - .010, fz - .005, .15, .050, k_, .014)
        for q in (-1, 1):
            b.ball(q * .105, fy + .040, fz - .005, .028, C('#ff9a90', .25), 8, ry=.012)
    if i == 1:
        curve_(b, .01, fy - .008, fz - .030, .11, -.004, k_, .013)
    if i == 2:                                                        # he shouts
        b.ball(0, fy - .004, fz - .030, .062, k_, 14, rz=.046, ry=.016)
        b.box(-.040, .040, fy - .024, fy - .015, fz - .012, fz + .006, C('#ffffff', .3))
    if i == 3:
        curve_(b, 0, fy - .008, fz - .045, .12, -.034, k_, .014)
    # the claws say the rest
    arm = lambda pts: b.tube(pts, [.042, .036, .038], m, 9)
    if i == 0:                                                        # goodbye, everybody
        arm([(-.14, y, .62), (-.30, y - .05, .60), (-.36, y - .08, .74)])
        claw(b, -.36, .74, 104, 1., .45, y - .08, 1, red)
        arm([(.14, y, .62), (.27, y - .10, .55), (.24, y - .19, .49)])
        claw(b, .22, .49, -24, .95, .15, y - .22, 1, red)
    if i == 1:                                                        # he drums on the rim
        for q in (-1, 1):
            arm([(q * .14, y, .62), (q * .33, y - .06, .62), (q * .33, y - .18, .53)])
            claw(b, q * .33, .53, -90 + q * 38, .95, .10, y - .22, q, red)
    if i == 2:
        for q in (-1, 1):
            arm([(q * .14, y, .62), (q * .33, y - .05, .66), (q * .31, y - .08, .84)])
            claw(b, q * .31, .84, 90 - q * 16, 1.12, 1., y - .08, -q, red)
    if i == 3:                                                        # talk to the claw; it has a plaster on, and the other one holds what is left of his dignity
        arm([(.14, y, .62), (.33, y - .06, .60), (.17, y - .20, .54)])
        b.build()
        b = G('claw one')
        claw(b, .20, .52, 176, 1.05, .08, y - .24, -1, '#ff7c50')
        b.tube([(-.14, y, .62), (-.33, y - .05, .62), (-.35, y - .08, .78)], [.042, .036, .038], m, 9)
        claw(b, -.35, .77, 97, 1.05, .06, y - .08, 1, '#ff6a40')
        plaster(b, -.355, y - .160, .885, .080, 25)
    b.build()
    # a straw hat: he is somebody
    with moved(T([-.0, .04, .02, 0][i], y - .02, [.985, .980, 1.12, .985][i]) @ turn([-7, 14, 24, 0][i], 'Y')):
        t = G('hat')
        q = (1, 1, 1, .72)[i]
        t.lathe([(.165, 0), (.170, .012), (.105, .018), (.100, .018), (.098, .100 * q), (.090, .108 * q), (0, .108 * q)], 0, 0, 0, C('#ffe09a', .2, .8), 26)
        t.lathe([(.103, .020), (.1015, .060 * q)], 0, 0, 0, C('#2f5fc0', .22), 26)
        if i == 3:
            plaster(t, .02, -.10, .070, .045, 30)
        t.build()
    s = G('extras noink sharp')
    if i == 2:                                                        # water everywhere, and the bucket needs help
        for a, z, r in ((-.42, .58, .030), (.44, .52, .026), (.38, .68, .018), (-.33, .50, .020), (.30, .46, .034), (-.47, .44, .018)):
            s.lathe([(0, -r), (r, -.2 * r), (r * .7, r * .8), (0, r * 2.)], a, .02, z, C('#8ad8ff', .35, .1), 10)
    if i >= 2:
        hoop(s, 0, cy, .33, .325, .325, r=.021, slope=.02)
        hoop(s, 0, cy, .09, .290, .290, r=.021, slope=-.015)
        s.tube([(.12, .06, .08), (.13, .025, .20), (.13, .0, .33)], .020, C(STRING, .22, .8), 6)
        bow(s, .14, .01, .32, .14, r=.021)
    s.build()


# ================================================================================================= some kind of a bird
def bow_tie(g, x, y, z, s=.10, a=0.):
    v = len(g.v)
    m = C('#f02c3c', .24, .4)
    for q in (-1, 1):
        p = [(x, z - .012), (x + q * s, z - s * .62), (x + q * s * 1.05, z), (x + q * s, z + s * .62), (x, z + .012)]
        g.slab(p if q > 0 else p[::-1], y - .025, y + .01, m)
    g.ball(x, y - .02, z, s * .26, C('#ff6a6a', .26, .4), 10)
    tilt(g, v, a, x, z)


def parasol(g, x, y, z, s=1., a=0.):
    """out of somebody's cocktail"""
    v = len(g.v)
    g.tube([(x, y, z), (x, y, z + .46 * s)], .010, C('#f0d090', .2), 6)
    for k in range(10):
        t0, t1 = k * PI / 5, (k + 1) * PI / 5
        m = C(('#ffd23c', '#ff5a8a')[k % 2], .24, .7)
        g.poly([(x + .20 * s * math.cos(t0), y + .20 * s * math.sin(t0), z + .36 * s), (x + .20 * s * math.cos(t1), y + .20 * s * math.sin(t1), z + .36 * s), (x, y, z + .455 * s)], m)
        g.poly([(x + .20 * s * math.cos(t0), y + .20 * s * math.sin(t0), z + .355 * s), (x, y, z + .445 * s), (x + .20 * s * math.cos(t1), y + .20 * s * math.sin(t1), z + .355 * s)], m)
    tilt(g, v, a, x, z)


@thing(high=1.2)
def carry_swan(i):
    cy, g = .46, G('tray')
    si = C('#c4d2e4', .13, .15)
    g.lathe([(.36, 0), (.44, .02), (.52, .055), (.545, .058), (.545, .072), (.50, .070), (.43, .036), (0, .032)], 0, cy, 0, si, 46)
    for q in (-1, 1):
        g.tube([(q * .52, cy - .09, .062), (q * .60, cy - .07, .075), (q * .60, cy + .07, .075), (q * .52, cy + .09, .062)], .018, si, 7)
    w = .30 + .06 * i
    g.lathe([(w * 1.16, .040), (w * 1.12, .055), (0, .060)], 0, cy, 0, C('#8ad4f8', .26, .05), 36)
    for k, t in enumerate((-2.62, -2.2, -.95, -.52)):                  # lemon and parsley; nobody ate those either
        x, y = .46 * math.cos(t), cy + .46 * math.sin(t)
        if k % 2:
            g.lathe([(.060, 0), (.060, .014), (.050, .016), (0, .016)], x, y, .055, C('#ffe04a', .24), 16)
            g.lathe([(.046, .017), (0, .018)], x, y, .055, C('#fff6b8', .24), 12)
        else:
            for q in range(5):
                g.ball(x + .035 * math.cos(q * 1.3), y + .03 * math.sin(q * 1.3), .075 + .012 * (q % 2), .026, C('#48b84a', .18), 7)
    dk, or_ = flat('#141020', .2), C('#ff9a2a', .24, .3)
    b = G('bird')
    I = ice()
    if i == 0:
        loft(b, [(.05, .30, .20, 0, cy), (.10, .40, .26, 0, cy), (.24, .44, .28, -.01, cy), (.38, .38, .25, -.03, cy), (.46, .22, .16, -.06, cy)], I, 30)
        b.tube([(-.36, cy, .36), (-.48, cy, .50), (-.55, cy, .66)], [.13, .09, .012], I, 12)                       # tail
        b.tube(*smooth([(.20, cy - .02, .26), (.40, cy - .02, .42), (.38, cy - .02, .64), (.25, cy - .02, .84), (.23, cy - .02, 1.02), (.31, cy - .02, 1.13), (.40, cy - .02, 1.11)], [.20, .135, .095, .078, .072, .076, .080]), I, 18)
        b.ball(.40, cy - .02, 1.10, .092, I, 16, rz=.082)
        hx, hz = .40, 1.10
        b.tube([(hx + .06, cy - .02, hz - .01), (hx + .17, cy - .02, hz - .045), (hx + .23, cy - .02, hz - .075)], [.040, .030, .010], or_, 9)
        b.ball(hx + .055, cy - .03, hz + .022, .044, dk, 8, rz=.026)
        b.ball(hx + .012, cy - .098, hz + .018, .017, dk, 8)
        for y, z0, mx in ((cy + .16, .05, 5), (cy - .28, 0., 5)):         # a wing, feather by feather, and the one behind it
            w = G('wing noink')
            for k in range(mx):
                t, L = .42 + k * .23, .60 - .035 * k
                p = (.17 - .070 * k, y - .012 * k, .27 + z0 + .018 * k)
                w.tube(*smooth([p, (p[0] - L * .42 * math.cos(t) - .05, y - .03 - .012 * k, p[2] + L * .46 * math.sin(t) + .03), (p[0] - L * .95 * math.cos(t) - .02, y - .012 * k, p[2] + L * 1.02 * math.sin(t) + .10)], [.055, .080, .014]), I, 12)
            w.build()
        bow_tie(b, .385, cy - .125, .60, .110, 8)
    if i == 1:                                                        # shorter, stouter, and it holds that against you
        loft(b, [(.05, .34, .24, 0, cy), (.10, .44, .30, 0, cy), (.24, .46, .31, -.01, cy), (.38, .38, .27, -.03, cy), (.45, .20, .16, -.06, cy)], I, 30)
        b.tube([(-.36, cy, .32), (-.50, cy, .42), (-.56, cy, .50)], [.13, .09, .020], I, 12)
        b.tube(*smooth([(.20, cy - .02, .26), (.33, cy - .02, .44), (.31, cy - .02, .66), (.33, cy - .02, .82)], [.20, .140, .110, .105]), I, 18)
        hx, hz = .36, .86
        b.ball(hx, cy - .02, hz, .125, I, 18, rz=.108)
        b.tube([(hx + .08, cy - .02, hz - .005), (hx + .19, cy - .02, hz - .02), (hx + .25, cy - .02, hz - .03)], [.055, .044, .016], or_, 10)
        b.ball(hx + .030, cy - .135, hz + .022, .021, dk, 8)
        b.tube([(hx - .03, cy - .135, hz + .066), (hx + .075, cy - .130, hz + .046)], .013, dk, 6)
        w = G('wing noink')
        for k in range(4):
            t, L = .28 + k * .20, .40 - .04 * k
            p = (.14 - .05 * k, cy - .31, .24 + .03 * k)
            w.tube(*smooth([p, (p[0] - L * .5 * math.cos(t), cy - .33 - .012 * k, p[2] + L * .5 * math.sin(t) + .03), (p[0] - L * math.cos(t), cy - .31 - .012 * k, p[2] + L * math.sin(t) + .03)], [.065, .080, .022]), I, 12)
        w.build()
        bow_tie(b, .33, cy - .215, .62, .125, 4)
        for x, z in ((-.05, .50), (-.50, .30), (.52, .66)):
            b.lathe([(0, -.03), (.022, -.01), (.014, .02), (0, .05)], x, cy - .30, z, C('#c8f0ff', .4, .1), 8)
    if i == 2:
        loft(b, [(.05, .34, .26, 0, cy), (.10, .41, .31, 0, cy), (.20, .42, .31, -.01, cy), (.31, .32, .25, -.04, cy), (.36, .16, .14, -.08, cy)], I, 30)
        b.tube([(-.32, cy, .24), (-.43, cy, .32), (-.47, cy, .39)], [.11, .075, .025], I, 12)
        b.tube([(.20, cy - .02, .25), (.24, cy - .02, .46)], [.17, .13], I, 16)
        hx, hz = .25, .53
        b.ball(hx, cy - .02, hz, .155, I, 20, rz=.140)
        b.ball(hx + .19, cy - .03, hz - .030, .100, or_, 14, rz=.030, ry=.075)
        b.ball(hx + .18, cy - .03, hz - .060, .075, C('#e87414', .22), 12, rz=.022, ry=.06)
        eye(b, hx + .055, cy - .150, hz + .035, .036, (.25, .1))
        for k in range(3):
            b.tube([(.06 - .05 * k, cy - .31, .22 - .02 * k), (-.14 - .02 * k, cy - .335, .24 - .035 * k), (-.24 + .01 * k, cy - .31, .27 - .05 * k)], [.050, .058, .020], I, 9)
        b.build()
        b = G('string noink sharp')
        hoop(b, -.06, cy, .20, .435, .335, r=.021, slope=.03)
        b.tube([(-.10, cy - .30, .05), (-.11, cy - .335, .20), (-.10, cy - .20, .36), (-.10, cy, .40)], .021, C(STRING, .22, .8), 6)
        bow(b, -.10, cy - .345, .21, .13, r=.021)
        parasol(b, -.12, cy - .02, .34, 1.35, -6)                     # against the moon
        bow_tie(b, .235, cy - .185, .375, .115, -5)
    if i == 3:                                                        # and yet everything is where it belongs
        for x, y, r in ((.0, 0, .40), (-.20, -.06, .24), (.22, .05, .24)):
            b.lathe([(r, .060), (r * .97, .072), (0, .078)], x, cy + y, 0, C('#8ad4f8', .30, .05), 34)
        for x, y, r in ((-.06, -.05, .20), (.10, .06, .12)):
            b.lathe([(r, .080), (r * .8, .100), (0, .106)], x, cy + y, 0, I, 24)
        for x in (-.02, .13):
            eye(b, x, cy - .20, .115, .042, (.2, .2))
        b.ball(.075, cy - .33, .095, .110, or_, 14, rz=.030, ry=.075)
        bow_tie(b, -.21, cy - .26, .125, .120, -8)
        parasol(b, -.17, cy + .06, .07, 1.5, -10)
        for k in range(4):                                            # it runs over
            x = (-.42, .05, .30, .47)[k]
            y = cy - math.sqrt(max(0., .545 ** 2 - x * x)) - .004
            b.tube([(x, y, .070), (x, y - .006, .03), (x, y - .006, -.0 - .010 * (k % 2))], [.020, .016, .024], C('#a8e4ff', .34, .05), 8)
    b.build()
    g.build()


# ================================================================================================= what a thief runs away with (the foot of the picture is its middle)
BRASS, BRASS2 = '#ffc040', '#c87a1c'


@thing(high=.3)
def loot_tuba(i):
    """on its back, the bell looks where he comes from; it has a dent, and that is why it plays a B flat"""
    with moved(T(.06, 0, -.02) @ turn(-52, 'Y')):
        g, m, d = G('tuba'), C(BRASS, .17, .22), C(BRASS2, .15, .3)
        b = C('#ffe08a', .22, .2)
        g.lathe([(.055, -.32), (.070, -.05), (.100, .18), (.150, .34), (.235, .46), (.350, .53), (.375, .535), (.375, .555), (.345, .550)], -.15, 0, 0, m, 40)
        g.lathe([(.345, .550), (.225, .47), (.135, .34), (.06, .15), (0, .15)], -.15, 0, 0, C('#7a2c1c', .10, .4), 40)
        hoop(g, -.15, 0, .546, .374, .374, '#ffe08a', .017, n=44)
        arc = lambda cx, cz, r, a0, a1, y=0., n=12: [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), y, cz + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
        g.tube(arc(.02, -.32, .17, 180, 360) + [(.19, 0, .10)] + arc(.10, .10, .09, 0, 180) + [(.01, 0, -.20)], .058, m, 14)
        g.tube(arc(.04, -.24, .33, 200, 350, .05) + [(.37, .05, .02)] + arc(.29, .02, .08, 0, 170, .05), .036, d, 12)
        for k in range(3):                                            # three valves with pearls on
            x, z = .045 + .105 * k, -.06 - .035 * k
            g.tube([(x, -.09, z - .17), (x, -.09, z + .11)], .042, C('#e8f0ff', .16, .15), 12)
            for q in (-.15, .09):
                g.tube([(x, -.09, z + q), (x, -.09, z + q + .03)], .050, b, 12)
            g.tube([(x, -.09, z + .11), (x, -.09, z + .165)], .012, b, 6)
            g.ball(x, -.09, z + .175, .030, C('#fffaf0', .3), 8, rz=.014)
        g.tube(smooth([(.0, -.05, -.12), (-.02, -.12, .06), (.10, -.12, .22), (.27, -.11, .30)], [.020] * 4)[0], .020, d, 8)
        g.lathe([(.020, 0), (.030, .02), (.052, .07), (.040, .07)], .27, -.11, .30, C('#e8f0ff', .2, .15), 14, 'x')
        g.ball(-.225, -.115, .24, .060, C(BRASS2, .10, .5), 12, ry=.030, rz=.045)
        g.build()
        s = G('shine noink sharp')
        s.tube([(-.20, -.052, -.28), (-.205, -.062, -.02), (-.225, -.10, .14)], [.004, .012, .004], C('#fff8d8', .5), 5)
        s.tube(arc(.02, -.32, .19, 205, 262, -.055), .009, C('#fff8d8', .5), 5)
        s.build()


@thing(high=.3)
def loot_anchor(i):
    """still with the label of the shop on it"""
    with moved(T(.0, 0, .02) @ turn(14, 'Y') @ turn(-8, 'Z')):
        g, m, e = G('anchor'), C('#6a98d8', .17, .35), C('#a8cdf8', .2, .3)
        g.tube([(0, 0, -.36), (0, 0, .28)], [.062, .046], m, 12)
        g.ring(0, 0, .345, .050, .088, -.020, .020, m, 26)
        g.tube([(-.27, 0, .215), (0, 0, .225), (.27, 0, .215)], [.030, .040, .030], m, 10)
        for q in (-1, 1):
            g.ball(q * .28, 0, .215, .048, e, 12)
            g.tube(*smooth([(0, 0, -.37), (q * .16, 0, -.345), (q * .30, 0, -.235), (q * .365, 0, -.08)], [.066, .060, .048, .030]), m, 12)
            p = [(q * .375, .045), (q * .22, -.115), (q * .30, -.155), (q * .43, -.135)]
            g.slab(p if q < 0 else p[::-1], -.055, .055, m)
        g.build()
        s = G('rope noink sharp')
        s.tube(smooth([(.05, -.03, .37), (.10, -.06, .30), (.15, -.08, .16), (.13, -.09, .02), (.16, -.09, -.07)], [.022] * 5)[0], .021, C('#ffd890', .2, .9), 8)
        v = len(s.v)
        s.slab([(.09, -.25), (.24, -.25), (.24, -.08), (.165, -.03), (.09, -.08)], -.125, -.115, C('#ffe94a', .26))
        for z, w in ((-.135, .09), (-.185, .06)):
            s.tube([(.12, -.130, z), (.12 + w, -.130, z)], .012, flat(INK), 5)
        tilt(s, v, -12, .165, -.05)
        s.tube([(-.05, -.02, -.30), (-.052, -.045, .12)], .009, C('#d8ecff', .4), 5)
        s.build()


@thing(high=.2)
def loot_book(i):
    """volume two: on both sides, so that it may be carried either way"""
    with moved(SC(.80) @ turn(-9, 'Y') @ turn(16, 'Z')):
        g, m, au = G('book'), C('#c8283c', .17, .5), C('#ffc83c', .26, .3)
        w, h, d = .285, .215, .115
        g.box(-w + .02, w - .02, -d + .02, d - .02, -h + .022, h - .022, C('#ffefcc', .2, .9))
        for y in (-d, d - .024):
            g.box(-w, w, y, y + .024, -h, h, m)
        g.tube([(-w + .012, 0, -h), (-w + .012, 0, h)], .108, m, 14)
        g.build()
        s = G('gold noink sharp')
        for x0, x1, z0, z1 in ((-w + .05, w - .03, h - .040, h - .026), (-w + .05, w - .03, -h + .026, -h + .040), (-w + .05, -w + .064, -h + .03, h - .03), (w - .044, w - .03, -h + .03, h - .03)):
            s.box(x0, x1, -d - .006, -d, z0, z1, au)
        for q in (-1, 1):
            s.box(.012 + q * .052 - .020, .012 + q * .052 + .020, -d - .008, -d, -.095, .095, au)
            for z in (-.105, .085):
                s.box(-.085, .11, -d - .008, -d, z, z + .020, au)
        for z in (.13, -.13):
            s.tube([(-w - .098, -.02, z)] * 1 + [(-w - .06, -d + .008, z), (-w + .02, -d - .002, z)], .012, au, 5)
        for k in range(5):
            s.box(-w + .03, w - .02, -d + .030 + k * .036, -d + .034 + k * .036, h - .022, h - .0205, C('#c89a6a', .1))
        s.slab([(.12, -h - .10), (.155, -h - .07), (.19, -h - .10), (.19, -h + .03), (.12, -h + .03)], -.010, .0, C('#3aa0e8', .24))
        s.build()


@thing(high=.3)
def loot_gloria(i):
    """Nana's best pigeon, first prize, and she finds the ride not bad at all"""
    f = (-1, 1)[i]
    r, gd = .315, C('#ffcc4a', .22, .25)
    g = G('floor')
    g.lathe([(0, -.50), (r * 1.04, -.50), (r * 1.10, -.47), (r * 1.08, -.40), (r, -.385), (0, -.385)], 0, 0, 0, C('#c8762c', .16, .4), 32)
    g.lathe([(r * .98, -.38), (0, -.375)], 0, 0, 0, C('#f0d8a0', .16, .9), 24)
    g.lathe([(r * 1.09, -.475), (r * 1.10, -.455)], 0, 0, 0, gd, 32)
    g.build()

    def bars(front):
        b = G('bars front noink sharp' if front else 'bars back noink')
        for k in range(6 if front else 7):
            t = PI + (k + .0) * PI / 5 if front else (k + .5) * PI / 7
            c_, s_ = math.cos(t), math.sin(t)
            b.tube([(r * c_, r * s_, -.39), (r * c_, r * s_, .14)] + [(r * math.cos(a) * c_, r * math.cos(a) * s_, .14 + .28 * math.sin(a)) for a in (.35, .7, 1.05, 1.35, 1.55)], .0095, gd, 6)
        return b
    b = bars(False)
    b.build()
    q = G('hoops noink')
    hoop(q, 0, 0, .14, r * 1.005, r * 1.005, '#ffcc4a', .012, n=36)
    q.tube([(r * math.cos(k * PI / 18), r * math.sin(k * PI / 18), -.10) for k in range(19)], .011, gd, 6)
    q.build()
    t = G('cage top')
    t.lathe([(.05, .40), (.06, .42), (.03, .45), (0, .46)], 0, 0, 0, gd, 14)
    t.ring(0, 0, .495, .030, .052, -.010, .010, gd, 20)
    t.tube([(-.21, .0, -.235), (.21, .0, -.235)], .018, C('#e8a860', .16), 8)
    t.build()
    with moved(T(-f * .01, 0, -.225) @ SC(1.22) @ T(0, 0, .235)):
        gloria(f)
    b = bars(True)
    b.build()
    n = G('feather')
    n.tube([(-f * .20, -.27, -.375), (-f * .06, -.30, -.355)], [.020, .004], C('#d8e0ff', .2, .6), 6)
    n.build()


def gloria(f):
    p = G('gloria sharp')
    body, wing, dark_ = C('#b4bce8', .22, .6), C('#dce4ff', .24, .6), C('#6a6ab0', .18, .6)
    p.ball(-f * .01, 0, -.10, .135, body, 20, rz=.155, ry=.12)
    p.tube([(-f * .08, .02, -.15), (-f * .20, .02, -.27), (-f * .235, .02, -.33)], [.085, .055, .040], dark_, 10)
    p.tube(*smooth([(f * .03, -.015, -.03), (f * .045, -.02, .08), (f * .055, -.02, .15)], [.115, .080, .072]), C('#38b88a', .22, .25), 16)
    p.tube([(f * .037, -.02, .010), (f * .042, -.02, .045)], [.112, .098], C('#d05ac0', .22, .25), 16)
    p.ball(f * .062, -.02, .185, .082, body, 18)
    p.tube([(f * .125, -.02, .180), (f * .185, -.02, .160)], [.028, .006], C('#4a4a6a', .15), 9)
    p.ball(f * .130, -.02, .200, .024, C('#fffaf4', .3), 8)
    p.ball(f * .080, -.096, .200, .029, C('#ff9a2a', .3, .2), 10, ry=.012)
    p.ball(f * .084, -.106, .200, .014, flat('#141020', .2), 8, ry=.008)
    p.tube(*smooth([(f * .04, -.105, -.06), (-f * .08, -.125, -.12), (-f * .19, -.09, -.235)], [.060, .068, .015]), wing, 12)
    for k in (0, 1):
        p.tube([(-f * (.055 + .055 * k), -.182 + .012 * k, -.055 - .035 * k), (-f * (.085 + .055 * k), -.172 + .012 * k, -.175 - .012 * k)], .012, dark_, 6)
    for q in (-.045, .045):
        p.tube([(q, -.02, -.22), (q, -.035, -.245)], .018, C('#ff6a6a', .2), 6)
    p.build()
    m = G('medal noink sharp')
    m.tube([(f * .085, -.115, .02), (f * .105, -.150, -.045)], .014, C('#3a8af0', .24), 6)
    m.lathe([(.042, 0), (.042, -.012), (0, -.016)], f * .108, -.145, -.075, C('#ffe04a', .32, .2), 14, 'y')
    m.build()


@thing(high=.3)
def loot_horn(i):
    """one long one, to say thanks"""
    with moved(turn(-9, 'Y')):
        g, r, br = G('horn'), C('#f0382c', .18, .3), C(BRASS, .2, .25)
        g.lathe([(.075, -.24), (.085, -.05), (.115, .16), (.175, .32), (.270, .44), (.335, .475), (.335, .495), (.310, .49)], 0, 0, .06, r, 40, 'x')
        g.lathe([(.310, .49), (.24, .43), (.15, .31), (.09, .14), (0, .10)], 0, 0, .06, C('#5a1220', .08, .5), 40, 'x')
        g.build()
        g = G('fittings')
        hy = lambda x, rr, rad, m: g.tube([(x, rr * math.sin(k * PI / 16), .06 + rr * math.cos(k * PI / 16)) for k in range(33)], rad, m, 7)
        hy(.485, .325, .022, br), hy(.16, .118, .017, br), hy(-.05, .088, .017, br)
        g.lathe([(0, -.46), (.13, -.46), (.155, -.44), (.155, -.27), (.13, -.24), (0, -.24)], 0, 0, .06, C('#3a6ac0', .17, .35), 26, 'x')       # the drum with its membrane
        for k in range(8):
            t = k * PI / 4 + .2
            g.ball(-.245, .125 * math.sin(t), .06 + .125 * math.cos(t), .020, br, 7)
        g.tube([(-.36, 0, .20), (-.36, 0, .29)], .024, br, 8)                                                   # the lever nobody can leave alone
        g.tube([(-.36, 0, .28), (-.17, -.02, .335)], .017, br, 7)
        g.ball(-.155, -.02, .34, .042, C('#fffaf0', .24), 12)
        g.box(-.30, .10, -.09, .09, -.29, -.245, C('#7a90c0', .18))
        for x in (-.22, .02):
            g.slab([(x - .045, -.25), (x + .045, -.25), (x + .02, .0), (x - .02, .0)], -.045, .045, C('#7a90c0', .18))
        g.tube(*smooth([(-.44, 0, .02), (-.55, -.02, -.04), (-.50, -.03, -.20), (-.40, -.03, -.24), (-.43, -.03, -.34)], [.022] * 5), C('#4a4a78', .16), 7)      # he has torn the hose off with it
        g.lathe([(.034, -.03), (.034, .02), (0, .02)], -.43, -.03, -.36, br, 10)
        g.build()
        s = G('shine noink sharp')
        s.tube([(-.20, -.055, .115), (.02, -.065, .125), (.20, -.10, .165), (.33, -.16, .225)], [.004, .012, .012, .004], C('#ffd8c8', .4), 5)
        s.build()


def founder():
    """oil on canvas, 1988, by somebody who was paid by the chin"""
    W, H = 640, 820
    im = Image.new('RGB', (W, H), '#3c4a34')
    d = ImageDraw.Draw(im)
    for k in range(40):
        q = 1 - k / 40
        d.ellipse((W / 2 - 430 * q, 300 - 470 * q, W / 2 + 430 * q, 300 + 470 * q), fill=tuple(int(a + (b - a) * (1 - q)) for a, b in zip((52, 62, 44), (150, 138, 84))))
    d.polygon([(0, 0), (150, 0), (96, 250), (60, 470), (0, 560)], fill='#9a2a34')                               # a curtain, naturally
    d.polygon([(40, 0), (70, 0), (52, 300), (20, 480)], fill='#c84a48')
    d.polygon([(110, 0), (128, 0), (84, 260), (74, 340)], fill='#6a1826')
    # coat, waistcoat, chain
    d.polygon([(20, 820), (50, 640), (150, 560), (250, 520), (390, 520), (490, 560), (590, 640), (620, 820)], fill='#26386e')
    d.polygon([(224, 530), (416, 530), (400, 820), (240, 820)], fill='#e0a83a')
    d.polygon([(150, 560), (250, 515), (262, 640), (226, 820), (170, 820)], fill='#34509a')
    d.polygon([(490, 560), (390, 515), (378, 640), (414, 820), (470, 820)], fill='#34509a')
    for y in (650, 720, 790):
        d.ellipse((308, y, 332, y + 24), fill='#fff0b0', outline='#8a5a1c', width=4)
    d.arc((232, 640, 410, 780), 10, 170, fill='#fff2a8', width=12)
    d.polygon([(236, 500), (404, 500), (380, 580), (320, 556), (260, 580)], fill='#fff8ec')
    d.polygon([(262, 556), (320, 580), (378, 556), (384, 616), (320, 592), (256, 616)], fill='#c8283c')
    d.ellipse((298, 566, 342, 608), fill='#e8485a')
    # the head: more cheek than anything else
    sk, sh, hi = '#f0a884', '#d07c62', '#ffc8a4'
    d.ellipse((168, 380, 472, 556), fill=sh)
    d.ellipse((186, 360, 454, 532), fill=sk)
    d.ellipse((176, 130, 464, 500), fill=sk)
    d.ellipse((212, 140, 380, 290), fill=hi)
    for x in (176, 464):
        d.ellipse((x - 34, 280, x + 30, 366), fill=sh)
    for q in (-1, 1):                                                 # whiskers
        for k, (dx, dy, r_) in enumerate(((134, 250, 42), (150, 306, 54), (152, 372, 64), (134, 436, 58), (104, 478, 40))):
            d.ellipse((320 + q * dx - r_, dy - r_, 320 + q * dx + r_, dy + r_), fill='#fff6e6' if k % 2 else '#f0dcc4')
        d.ellipse((320 + q * 92 - 50, 330, 320 + q * 92 + 50, 418), fill='#ff7e6a')
        d.ellipse((320 + q * 92 - 26, 344, 320 + q * 92 + 18, 382), fill='#ffb49a')
    for k in range(5):                                                # what is left on top, laid across with care
        d.arc((206 + k * 6, 104 + k * 9, 444 - k * 5, 260), 196, 330, fill='#fff6e6', width=9)
    im = im.filter(ImageFilter.GaussianBlur(7))
    d = ImageDraw.Draw(im)
    ln = lambda p, c, w: d.line(p, fill=c, width=w, joint='curve')
    for x in (258, 382):                                              # eyes shut with content
        d.arc((x - 40, 270, x + 40, 336), 196, 344, fill='#3a1c22', width=15)
        d.arc((x - 48, 206, x + 48, 290), 204, 336, fill='#fff6e6', width=24)
    d.ellipse((330, 250, 436, 356), outline='#ffd84a', width=11)
    ln([(432, 320), (470, 420), (440, 560)], '#ffd84a', 6)
    d.ellipse((276, 296, 364, 392), fill='#f08a6c')
    d.ellipse((290, 306, 326, 342), fill='#ffd0b4')
    for q in (-1, 1):
        d.polygon([(320, 396), (320 + q * 60, 384), (320 + q * 128, 414), (320 + q * 150, 372), (320 + q * 140, 440), (320 + q * 70, 448), (320, 424)], fill='#fff8ec')
    d.arc((262, 392, 378, 474), 20, 160, fill='#8a2a30', width=15)
    d.arc((250, 470, 390, 520), 20, 160, fill='#c8745a', width=10)
    d.ellipse((110, 700, 290, 830), fill='#f0a884')                   # one hand on what he has eaten
    for k in range(4):
        d.rounded_rectangle((210 + k * 4, 706 + k * 28, 322 - k * 5, 734 + k * 28), 14, fill='#f4b08c', outline='#c8745a', width=4)
    d.ellipse((288, 738, 316, 764), fill='#3ad09a', outline='#ffe07a', width=6)
    a = im.filter(ImageFilter.ModeFilter(7))
    return a.filter(ImageFilter.SMOOTH)


@thing(high=.4, power=34)
def loot_portrait(i):
    with moved(turn(5, 'Y') @ turn(4, 'X')):
        w, h = .46, .62                                               # half the canvas with its frame: .60 x .77
        g, au, a2 = G('frame'), C('#ffc23c', .19, .3), C('#c87a20', .14, .4)
        g.box(-w - .07, w + .07, .0, .05, -h - .07, h + .07, a2)
        for x0, x1, z0, z1 in ((-w - .10, w + .10, h, h + .11), (-w - .10, w + .10, -h - .11, -h), (-w - .11, -w, -h - .10, h + .10), (w, w + .11, -h - .10, h + .10)):
            g.box(x0, x1, -.045, .03, z0, z1, au)
        g.build()
        k_ = G('carving noink sharp')
        b2 = C('#ffe48a', .28, .25)
        for x0, z0, x1, z1 in ((-w, h + .055, w, h + .055), (-w, -h - .055, w, -h - .055), (-w - .055, -h, -w - .055, h), (w + .055, -h, w + .055, h)):
            n = round((abs(x1 - x0) + abs(z1 - z0)) / .085)
            for k in range(n + 1):
                k_.ball(x0 + (x1 - x0) * k / n, -.050, z0 + (z1 - z0) * k / n, .026, b2, 7)
        for x0, x1, z0, z1 in ((-w - .01, w + .01, h - .005, h + .012), (-w - .01, w + .01, -h - .012, -h + .005), (-w - .012, -w + .005, -h, h), (w - .005, w + .012, -h, h)):
            k_.box(x0, x1, -.056, -.02, z0, z1, C('#8a4a18', .1))
        for x in (-1, 1):
            for z in (-1, 1):
                for t in range(6):
                    k_.ball(x * (w + .055) + .060 * math.cos(t * PI / 3), -.055, z * (h + .055) + .060 * math.sin(t * PI / 3), .038, au, 8)
                k_.ball(x * (w + .055), -.075, z * (h + .055), .036, b2, 8)
        k_.box(-.15, .15, -.070, -.05, -h - .085, -h - .025, C('#fff0b0', .3))
        for q in (-1, 1):
            k_.ball(q * .13, -.075, -h - .055, .010, flat(INK), 5)
        k_.tube([(-.09, -.076, -h - .055), (.09, -.076, -h - .055)], .009, flat(INK), 5)
        k_.build()
        card(art('founder_2', founder), 0, 0, w * 2, h * 2, y=-.022, glow=.32, rough=.4, name='founder sharp flat')
        s = G('shine noink sharp')
        s.build() if s.f else None


# ================================================================================================= PUT THAT BACK: the market stall of Rhea and Lou
def fish(g, x, y, z, L, c='#8ab8e0', a=0., belly='#f0f6ff', lying=False):
    v = len(g.v)
    m = C(c, .18, .25)
    g.ball(x, y, z, L * .34, m, 16, rz=L * .15, ry=L * .10)
    g.ball(x + L * .02, y - L * .015, z - L * .035, L * .30, C(belly, .2, .25), 14, rz=L * .10, ry=L * .095)
    g.slab([(x - L * .28, z), (x - L * .50, z - L * .17), (x - L * .44, z), (x - L * .50, z + L * .17)], y - L * .02, y + L * .02, m)
    g.slab([(x - L * .10, z + L * .12), (x + L * .12, z + L * .12), (x - L * .06, z + L * .23)], y - .008, y + .008, m)
    g.ball(x + L * .22, y - L * .085, z + L * .03, L * .045, flat('#ffffff', .2), 8)
    g.ball(x + L * .225, y - L * .125, z + L * .03, L * .022, flat('#141020', .2), 6)
    tilt(g, v, a, x, z)


@thing(high=.9, power=44)
def haul_counter(i):
    g, W = G('counter'), 1.08
    te, tr, wd = C('#2a9aa8', .14, .5), C('#fff0d0', .17, .6), wood('#c88848', .4, .4, .2)
    for q in (-1, 1):
        for y in (.05, .55):
            g.box(q * .98 - .05, q * .98 + .05, y, y + .10, 0, .16, wd)
    g.box(-W + .02, W - .02, .02, .68, .12, .80, te)
    for k in range(9):
        x = -W + .02 + (2 * W - .04) * k / 9
        g.box(x + .012, x + (2 * W - .04) / 9 - .012, .0, .02, .16, .62, te)
    g.box(-W, W, -.015, .02, .10, .165, wd)
    g.prism([(-.06, .76), (.74, .98), (.74, 1.03), (-.06, .82)][::-1][::-1], -W - .05, W + .05, wd)
    g.build()
    a = G('apron')                                                    # a striped cloth hangs over its edge
    n = 14
    for k in range(n):
        x0, x1 = -W - .04 + (2 * W + .08) * k / n, -W - .04 + (2 * W + .08) * (k + 1) / n
        a.slab([(x0, .80), (x0, .64), (x0 + (x1 - x0) * .25, .585), (x0 + (x1 - x0) * .75, .585), (x1, .64), (x1, .80)], -.085, -.070, C(('#2f6ad0', '#fff6e4')[k % 2], .17, .8))
    a.build()
    e = G('ice noink')
    rnd = random.Random(4)
    top = lambda y: .83 + (y + .06) * .265
    e.poly([(-W, -.02, top(-.02) + .01), (W, -.02, top(-.02) + .01), (W, .70, top(.70) + .01), (-W, .70, top(.70) + .01)], C('#c8ecff', .24, .2))
    for k in range(230):
        x, y = rnd.uniform(-W + .04, W - .04), rnd.uniform(.0, .68)
        e.ball(x, y, top(y) + .02, rnd.uniform(.022, .042), C(rnd.choice(('#e4f6ff', '#b8e0fa', '#ffffff')), .26, .1), 5)
    e.build()
    for k, (x, c, L, a_) in enumerate(((-.80, '#ff8a6a', .46, -8), (-.36, '#7ab0e8', .50, 6), (.08, '#ffb83c', .44, -5), (.50, '#7ab0e8', .50, 8), (.88, '#ff6a5a', .36, -14))):
        f = G(f'fish {k}')
        fish(f, x, .13 + .10 * (k % 2), top(.2) + .125, L, c, a_)
        f.build()
    f = G('one who has seen it')                                      # he looks out between the others
    fish(f, -.12, .46, top(.46) + .17, .40, '#9a7ad8', 60)
    f.ball(.60, .50, top(.5) + .09, .085, C('#ffe04a', .24), 12, rz=.07)
    f.ball(.76, .46, top(.46) + .09, .085, C('#ffe04a', .24), 12, rz=.07)
    f.build()
    p = G('paint noink sharp')                                        # a fish on the front that may be looked at from either side
    c = C('#fff0d0', .24, .6)
    p.ring(0, 0, .40, .175, .20, -.012, -.002, c, 30)
    p.slab([(-.11, .40), (-.03, .345), (.06, .355), (.10, .40), (.06, .445), (-.03, .455)], -.014, -.002, c)
    p.slab([(-.10, .40), (-.145, .46), (-.145, .34)], -.014, -.002, c)
    p.ball(.055, -.014, .415, .012, flat(INK), 6, ry=.006)
    for q in (-1, 1):
        for k in range(3):
            p.tube([(q * (.36 + .22 * k) + .045 * (j - 2), -.006, .40 + .022 * math.sin(j * 1.57)) for j in range(5)], .012, c, 5)
    for x, s_ in ((-.60, 1), (.30, 2), (.70, 1)):                     # prices on sticks
        p.tube([(x, .02, top(.02)), (x, .02, top(.02) + .16)], .008, C('#e8b060', .1), 4)
        p.box(x - .075, x + .075, .0, .008, top(.02) + .12, top(.02) + .24, C('#fffdf0', .28))
        for j in range(s_):
            p.tube([(x - .045 + .045 * j, -.006, top(.02) + .15), (x - .02 + .045 * j, -.006, top(.02) + .21)], .010, C(RED, .2), 4)
    p.build()


@thing(high=.6)
def haul_scales(i):
    """they have always weighed a little too much, and everybody knows"""
    g, r, si = G('scales'), C('#f04434', .17, .3), C('#d8e6f8', .17, .15)
    loft(g, [(0, .40, .24, 0, .26), (.05, .42, .26, 0, .26), (.10, .38, .23, 0, .26), (.14, .20, .16, 0, .27), (.30, .15, .13, 0, .27), (.36, .16, .13, 0, .27)], r, 32, 3.)
    g.lathe([(.27, .10), (.29, .09), (.29, -.08), (.27, -.10), (0, -.10)], 0, .24, .50, r, 40, 'y')
    g.lathe([(.245, -.102), (.24, -.110), (0, -.110)], 0, .24, .50, C('#fffaf0', .24, .4), 36, 'y')
    g.ring(0, 0, .50, .24, .285, .115, .145, C(BRASS, .2, .25), 40)
    g.tube([(0, .24, .74), (0, .24, .84)], .035, si, 10)
    g.build()
    g = G('pan noink')
    g.lathe([(.08, .82), (.28, .855), (.42, .92), (.435, .925), (.435, .94), (.41, .935), (.27, .885), (0, .88)], 0, .24, 0, C('#e8f2ff', .22, .2), 40)
    g.build()
    d = G('dial noink sharp')
    for k in range(12):
        t = math.radians(-150 + 300 * k / 11)
        v = len(d.v)
        d.box(-.008, .008, .118, .127, .50 + (.17 if k % 3 else .15), .50 + .205, flat(INK))
        tilt(d, v, math.degrees(t), 0, .50)
    d.rod((-.03, .112, .47), (.115, .112, .625), .016, C(RED, .25), 6)
    d.lathe([(.032, 0), (0, -.012)], 0, .118, .50, C(BRASS, .25), 12, 'y')
    for q in (-1, 1):
        d.ball(q * .33, .02, .055, .018, C('#ffd84a', .25), 6)
    d.build()
    f = G('the fish on it')
    fish(f, .02, .10, 1.035, .66, '#5a9ae8', 5)
    f.build()


@thing(high=.5)
def haul_ice(i):
    """a block of ice; the fish in it has been in there since April and has got used to it"""
    b = G('block')
    p, m = [(-.42, .0), (.40, .0), (.44, .04), (.45, .60), (.40, .66), (-.37, .68), (-.44, .62), (-.45, .06)], ice('#8ad2f8', '#3a94dc')
    b.slab(p, .09, .60, m)
    b.build()
    f = G('frozen')
    v = len(f.v)
    fish(f, .02, .06, .34, .60, '#ff9a5a', -8)
    f.v[v:] = [(a, .075 + (q - .06) * .25, z) for a, q, z in f.v[v:]]
    f.build()
    w = G('window noink sharp')
    w.slab([(-.39, .03), (.38, .03), (.41, .06), (.415, .58), (.38, .62), (-.35, .64), (-.405, .59), (-.41, .07)], .030, .036, clear('#bfe8ff', .12, .30))
    for x, z, L in ((-.33, .46, .16), (-.27, .50, .08), (.24, .10, .13), (.31, .13, .07)):
        w.tube([(x, .022, z), (x + L * .8, .022, z + L)], [.004, .013], C('#ffffff', .6), 5)
    w.tube([(-.40, .03, .05), (-.40, .03, .60), (-.34, .03, .645), (.37, .03, .628), (.42, .03, .57)], .010, C('#ffffff', .5), 5)
    crack(w, [(.10, .63), (.05, .55), (.12, .50), (.08, .44)], .024, '#ffffff', .008)
    for x, z, r in ((-.16, .52, .020), (-.10, .57, .014), (.22, .46, .018), (.18, .53, .012), (.27, .55, .022)):
        w.ring(x, 0, z, r * .6, r, .020, .026, C('#ffffff', .5), 12)
    w.build()
    t = G('tongs')
    ir = C('#a8b8e0', .2, .25)
    for q in (-1, 1):
        t.tube(*smooth([(q * .16, .30, 1.02), (-q * .10, .30, .86), (-q * .40, .30, .80), (-q * .53, .30, .62), (-q * .45, .30, .50)], [.022, .026, .030, .030, .012]), ir, 9)
        t.ring(q * .19, 0, 1.05, .035, .065, .285, .315, ir, 18)
    t.ball(0, .28, .925, .040, C(BRASS, .2), 10)
    t.build()
    d = G('drops')
    for x, r in ((-.30, .10), (.12, .15), (.36, .07)):
        d.lathe([(r, 0), (r * .8, .014), (0, .018)], x, .08, 0, C('#9adcff', .3, .05), 18)
    d.build()


@thing(high=.5)
def haul_stool(i):
    """Lou's stool: forty years of Lou have left their mark on it"""
    g, m, d = G('stool'), wood('#d89250', .4, .4, .2, along='z'), wood('#a8622c', .4, .4, .2)
    cy = .32
    for a in (.3, 1.7, 2.9, 4.35, 5.4)[:4] if False else (.55, 2.6, 4.2, 5.25):
        c_, s_ = math.cos(a), math.sin(a)
        g.tube([(.34 * c_, cy + .30 * s_, 0), (.24 * c_, cy + .22 * s_, .66)], [.030, .040], m, 10)
    hoop(g, 0, cy, .24, .315, .28, '#a8622c', .020)
    g.lathe([(.33, .64), (.35, .66), (.35, .72), (.33, .74), (0, .74)], 0, cy, 0, d, 34)
    g.build()
    c = G('cushion')
    red = C('#e8483c', .17, .8)

    def seat(u, v):
        t, q = -u * 2 * PI, (v - .5) * PI
        x, y = math.cos(q) * math.cos(t), math.cos(q) * math.sin(t)
        dent = .085 * (math.exp(-((x - .33) ** 2 + (y + .2) ** 2) / .10) + math.exp(-((x + .33) ** 2 + (y + .2) ** 2) / .10)) if v > .5 else 0
        return .37 * x, cy + .35 * y, .82 + .105 * math.sin(q) - dent
    c.sheet(seat, 40, 22, red)
    c.build()
    s = G('seams noink sharp')
    hoop(s, 0, cy, .82, .375, .355, '#ffd84a', .013, n=40)
    s.box(-.31, -.17, .055, .065, .765, .850, C('#4a9ae0', .2, .8))
    for k in range(4):
        s.tube([(-.325 + .05 * k, .050, .845), (-.300 + .05 * k, .050, .865)], .007, C('#fff4e0', .3), 4)
        s.tube([(-.325 + .05 * k, .050, .750), (-.300 + .05 * k, .050, .772)], .007, C('#fff4e0', .3), 4)
    s.build()
    p = G('book under one leg')                                       # and one leg has been too short since 1961
    p.box(.10, .34, -.05, .12, 0, .035, C('#3a7ac0', .17))
    p.build()


@thing(high=.5)
def haul_eel(i):
    """the eel in its tank. It has been stolen before and does not think much of it"""
    g, fr = G('tank'), C('#c89a4c', .15, .3)
    W, H = .50, .72
    g.box(-W, W, .0, .46, 0, .07, fr)
    g.box(-W + .02, W - .02, .40, .44, .07, H - .06, C('#1a6a90', .22, .4))
    for q in (-1, 1):
        g.box(q * (W - .02) - .025, q * (W - .02) + .025, -.0, .05, .05, H, fr)
        g.box(q * (W - .02) - .025, q * (W - .02) + .025, .41, .46, .05, H, fr)
    for y in (.0, .41):
        g.box(-W, W, y, y + .05, H - .055, H, fr)
    g.box(-W, -W + .05, 0, .46, H - .055, H, fr), g.box(W - .05, W, 0, .46, H - .055, H, fr)
    g.box(-W + .03, W - .03, .05, .42, .07, .13, C('#e8c88a', .17, .9))
    g.box(-W + .04, W - .04, .06, .42, .575, .585, C('#8ae0f0', .3, .1))
    g.build()
    e = G('eel noink sharp')
    m, b = C('#5ce070', .30, .25), C('#f4f09a', .24, .3)
    pts, rs = smooth([(-.36, .30, .18), (-.05, .32, .15), (.30, .28, .22), (.32, .24, .40), (.02, .26, .46), (-.24, .22, .42), (-.31, .16, .54), (-.24, .13, .70), (-.05, .10, .82), (.12, .08, .80)], [.02, .045, .062, .070, .074, .076, .078, .080, .084, .095])
    e.tube(pts, rs, m, 16)
    e.ball(.13, .07, .80, .115, m, 18, rz=.090, ry=.095)
    e.ball(.21, .05, .775, .080, m, 14, rz=.055)
    e.ball(.18, .035, .745, .085, b, 12, rz=.040)
    eye(e, .13, -.010, .850, .040, (.35, -.15))
    e.ball(.13, -.012, .872, .043, m, 12, rz=.026)                    # it has a low opinion
    curve_(e, .215, -.022, .765, .11, -.018, flat('#143a1c', .4), .010)
    e.build()
    f = G('front noink sharp')
    f.box(-W + .03, W - .03, .012, .016, .07, .58, clear('#6ad0f0', .12, .10))
    for x in (-.38, -.32):
        f.tube([(x, .005, .20), (x + .10, .005, .48)], [.004, .012], C('#ffffff', .5), 5)
    for x, z, r in ((.12, .30, .018), (.17, .36, .013), (.10, .40, .010), (-.12, .28, .014)):
        f.ring(x, 0, z, r * .5, r, .002, .008, C('#e8fbff', .5), 10)
    for x, h in ((-.40, .26), (-.35, .20), (.38, .22)):
        f.tube([(x, .10, .12), (x + .025, .10, .12 + h * .5), (x, .10, .12 + h)], [.018, .014, .003], C('#ff7a5a', .22), 6)
    f.build()


@thing(high=.6)
def haul_sign(i):
    g = G('sign')
    p = C('#fff6e2', .22, .6)
    g.box(-.53, .53, .02, .07, .30, .98, C('#2f6ad0', .16, .5))
    g.box(-.49, .49, .005, .02, .34, .94, p)
    for q in (-1, 1):
        g.box(q * .36 - .035, q * .36 + .035, .07, .13, [0, .06][q > 0], 1.03, wood('#c88848', .4, .4, .2, along='z'))
    g.build()
    with moved(T(0, 0, 0)):
        text('FRESH.', 0, .765, .235, C('#2458c0', .16), BOWL, y=.002, ext=.004, bev=0., width=.90, name='sign sharp noink')
        o = text('MOSTLY.', .02, .475, .17, C(RED, .2), MARK, y=.002, ext=.002, bev=0., width=.76, name='mostly sharp noink', rot=.06)
    s = G('extras noink sharp')
    s.tube([(-.34 + .68 * k / 8, .0, .625 + .012 * math.sin(k * 2.4)) for k in range(9)], .010, C(RED, .2), 5)
    for x, z in ((-.46, .91), (.46, .91), (-.46, .37), (.46, .37)):
        s.ball(x, .0, z, .018, C('#5a6484', .14), 6)
    s.build()
    f = G('a fish on top')
    fish(f, .02, .05, 1.085, .50, '#7ab0e8', 0)
    f.build()


# ================================================================================================= Sparky's TV, Repairs and Regrets
def cabinet_tv(g, w, h, d, z0, c, dark_='#5a2c18'):
    g.box(-w, w, .02, d, z0, z0 + h, wood(c, .4, .35, .15))
    g.box(-w - .02, w + .02, .0, d + .01, z0 + h, z0 + h + .04, wood(shade(c, .12), .4, .35, .15))


def pane(g, cx, cz, w, h, y, m, n=7, bulge=.05):
    """a picture tube: bulging, round at the corners"""
    f = lambda q, e: math.copysign(abs(q) ** e, q)
    ring = [(cx + w * f(math.cos(k * PI / 20), .5), cz + h * f(math.sin(k * PI / 20), .5)) for k in range(40)]
    r2 = [(cx + (a - cx) * .6, cz + (b - cz) * .6) for a, b in ring]
    v = len(g.v)
    g.v += [(a, y, b) for a, b in ring] + [(a, y - bulge, b) for a, b in r2] + [(cx, y - bulge * 1.25, cz)]
    for k in range(40):
        j = (k + 1) % 40
        g.face((v + k, v + j, v + 40 + j, v + 40 + k), m, True)
        g.face((v + 40 + k, v + 40 + j, v + 80), m, True)
    return ring


@thing(high=.6)
def haul_tvbig(i):
    """the big set. It takes two men and has two programs"""
    g = G('set')
    w = .60
    for q in (-1, 1):
        for y in (.10, .46):
            g.tube([(q * .50, y, .16), (q * .55, y - .02, 0)], [.030, .018], C(BRASS, .16), 8)
    cabinet_tv(g, w, .74, .56, .15, '#b8683a')
    g.box(-w + .04, w - .04, .008, .02, .19, .85, C('#6a3420', .08, .5))
    g.build()
    s = G('screen')
    ring = pane(s, -.13, .53, .375, .270, .0, flat('#2c4a4c', .06))
    s.build()
    e = G('trim noink sharp')
    e.tube([(a, .0, b) for a, b in ring + ring[:1]], .022, C('#ffe0a0', .2, .25), 7)
    for a, b in ((-.40, .16), (-.33, .09)):
        e.tube([(a, -.050, .56), (a + b * .7, -.056, .56 + b)], [.006, .018], C('#d8f8f0', .4), 5)
    for z, r in ((.76, .062), (.60, .062)):
        e.lathe([(r, 0), (r, -.03), (r * .8, -.045), (0, -.045)], .42, .01, z, C('#ffe0a0', .2, .3), 18, 'y')
        e.box(.412, .428, -.042, -.034, z, z + r * .8, flat(INK))
    for k in range(7):
        e.tube([(.33, .0, .24 + k * .035), (.51, .0, .24 + k * .035)], .009, C('#e8b86a', .16), 5)
    e.build()
    t = G('on top')
    t.lathe([(.23, 0), (.24, .006), (0, .010)], -.10, .28, .93, C('#fffaf0', .24, .9), 24)
    for k in range(16):
        t.ball(-.10 + .235 * math.cos(k * PI / 8), .28 + .235 * math.sin(k * PI / 8), .934, .026, C('#fffaf0', .24, .9), 6, rz=.010)
    t.lathe([(.07, 0), (.095, .06), (.06, .16), (.045, .20), (.065, .24)], -.10, .28, .94, C('#38a8c8', .2, .2), 18)       # Sparky's mother wanted flowers on it
    for k, (a, h, c) in enumerate(((-.13, .22, '#ff7aa0'), (.02, .28, '#ffd84a'), (.14, .20, '#ff7aa0'))):
        t.tube([(-.10, .28, 1.14), (-.10 + a, .27, 1.16 + h * .6)], .012, C('#4ab85a', .2), 5)
        for j in range(6):
            t.ball(-.10 + a + .034 * math.cos(j * PI / 3), .26, 1.18 + h * .6 + .034 * math.sin(j * PI / 3), .026, C(c, .24), 6)
        t.ball(-.10 + a, .235, 1.18 + h * .6, .024, C('#ff9a2a', .24), 6)
    t.build()
    c = G('cord noink')                                               # it has been pulled out in a hurry
    c.tube(*smooth([(.52, .30, .40), (.66, .20, .38), (.70, .10, .16), (.62, .02, .04), (.70, -.02, .03)], [.013] * 5), flat('#3a2a34', .6), 6)
    c.box(.68, .76, -.05, .02, .012, .075, C('#fff4e0', .2))
    c.build()


def she():
    """the end of the picture: she looks at the one she will not marry"""
    W, H = 640, 460
    im = Image.new('RGB', (W, H), '#7ab4d8')
    d = ImageDraw.Draw(im)
    for k in range(30):
        q = 1 - k / 30
        d.ellipse((300 - 420 * q, 200 - 330 * q, 300 + 420 * q, 200 + 330 * q), fill=tuple(int(a + (b - a) * (1 - q)) for a, b in zip((70, 128, 176), (214, 240, 250))))
    P = lambda *p, f: d.polygon(p, fill=f)
    # a man with a hat behind her, out of focus
    d.ellipse((470, 130, 590, 300), fill='#5a88ac')
    d.rectangle((440, 130, 620, 156), fill='#2c5474')
    d.rounded_rectangle((478, 70, 584, 140), 20, fill='#2c5474')
    P((420, 460), (450, 320), (600, 310), (640, 340), (640, 460), f='#2c5474')
    im = im.filter(ImageFilter.GaussianBlur(5))
    d = ImageDraw.Draw(im)
    P = lambda *p, f: d.polygon(p, fill=f)
    P((90, 460), (130, 390), (220, 370), (360, 370), (440, 400), (480, 460), f='#e8f6fc')
    d.rectangle((236, 330, 336, 410), fill='#c0dcea')
    d.ellipse((130, 28, 440, 330), fill='#1c3850')                    # hair, set at eleven that morning
    for x, y, r in ((140, 210, 62), (142, 290, 54), (424, 210, 58), (420, 288, 54), (190, 70, 60), (290, 46, 66), (380, 90, 58)):
        d.ellipse((x - r, y - r, x + r, y + r), fill='#1c3850')
        d.arc((x - r + 14, y - r + 14, x + r - 14, y + r - 14), 190, 300, fill='#5a8cb0', width=8)
    d.ellipse((178, 78, 400, 372), fill='#f4fbff')
    d.pieslice((168, 50, 410, 250), 180, 350, fill='#1c3850')
    d.ellipse((196, 250, 252, 300), fill='#c8e2f0')
    d.ellipse((330, 250, 386, 300), fill='#c8e2f0')
    for x in (238, 344):
        d.ellipse((x - 34, 186, x + 34, 244), fill='#ffffff', outline='#142c40', width=5)
        d.ellipse((x - 6, 192, x + 34, 240), fill='#142c40')
        d.ellipse((x + 12, 198, x + 24, 212), fill='#ffffff')
        d.arc((x - 40, 176, x + 40, 256), 196, 344, fill='#142c40', width=13)
    d.arc((196, 138, 282, 200), 200, 330, fill='#142c40', width=11)
    d.arc((302, 138, 388, 200), 210, 340, fill='#142c40', width=11)
    P((286, 240), (304, 282), (280, 282), f='#a8cce0')
    P((250, 318), (276, 304), (292, 312), (308, 304), (334, 318), (292, 346), f='#142c40')
    d.line([(256, 319), (292, 323), (328, 319)], fill='#5a8cb0', width=4)
    d.ellipse((372, 256, 392, 294), fill='#ffffff', outline='#5a8cb0', width=4)
    d.polygon([(376, 262), (382, 240), (390, 262)], fill='#ffffff')
    return im


@thing(high=.5)
def haul_tvon(i):
    """the one that is on. It runs on batteries, and on feeling"""
    g = G('portable')
    c = C('#ff8a2c', .17, .35)
    pillow(g, 0, .26, .40, .53, .25, .355, c, .28)
    for q in (-1, 1):
        g.tube([(q * .34, .16, .08), (q * .38, .12, 0)], [.045, .035], C('#fff0d0', .16), 8)
        g.tube([(q * .06, .30, .74), (q * .38, .30, 1.10)], .012, C('#e8f2ff', .24, .2), 6)
        g.ball(q * .38, .30, 1.10, .028, C(RED, .25), 8)
    g.lathe([(.13, 0), (.11, .05), (0, .07)], 0, .30, .72, C('#fff0d0', .18), 18)
    g.build()
    s = G('dark')
    ring = pane(s, -.09, .41, .372, .275, -.004, flat('#1c3850', .2), bulge=.01)
    s.build()
    # the picture lies on the tube, cut to its shape
    def cut():
        im = she().convert('RGBA')
        W, H = im.size
        k, m = 3, Image.new('L', (W * 3, H * 3), 0)
        f = lambda q, e: math.copysign(abs(q) ** e, q)
        ImageDraw.Draw(m).polygon([(W * k * (.5 + .497 * f(math.cos(t * PI / 60), .5)), H * k * (.5 - .497 * f(math.sin(t * PI / 60), .5))) for t in range(120)], fill=255)
        im.putalpha(m.resize((W, H), Image.LANCZOS))
        return im
    card(art('she_2', cut), -.09, .41, .744, .55, y=-.022, glow=1.0, rough=.4, name='film sharp flat')
    e = G('trim noink sharp')
    e.tube([(a, -.016, b) for a, b in ring + ring[:1]], .020, C('#fff0d0', .24, .25), 7)
    for z, r in ((.58, .050), (.44, .050)):
        e.lathe([(r, 0), (r, -.03), (r * .8, -.045), (0, -.045)], .40, .012, z, C('#fff0d0', .24, .3), 18, 'y')
        e.box(.392, .408, -.040, -.032, z, z + r * .8, flat(INK))
    for k in range(5):
        e.tube([(.35, .010, .20 + k * .035), (.45, .010, .20 + k * .035)], .009, C('#8a3a14', .1), 5)
    e.build()
    q = light('AREA', (-.09, -.5, .45), 10, '#8ad0ff', .6, (math.radians(-90), 0, 0), .5)
    q.visible_glossy = False


def radio(x, y, z, k=1., c='#e8b04a', c2='#fff0d0', style=0, on=True):
    """a table radio, its middle at x"""
    with moved(T(x, y, z) @ SC(k)):
        g = G('radio')
        if style == 0:
            pillow(g, 0, .13, .21, .37, .125, .205, C(c, .17, .35), .34)
        else:                                                         # a round shoulder, wood
            g.slab([(-.33, 0), (.33, 0), (.33, .20)] + [(.33 * math.cos(t * PI / 12), .20 + .30 * math.sin(t * PI / 12)) for t in range(1, 12)] + [(-.33, .20)], .0, .26, wood(c, .4, .35, .15))
        for q in (-1, 1):
            g.box(q * .25 - .05, q * .25 + .05, .03, .22, -.012, .02, C('#5a3020', .1))
        g.build()
        s = G('front noink sharp')
        y0 = -.004 if style == 0 else -.004
        if style == 0:
            s.lathe([(.125, 0), (.125, -.016), (0, -.020)], -.17, y0, .21, C(c2, .2, .8), 26, 'y')
            for q in range(5):
                L = math.sqrt(max(0., .105 ** 2 - (.04 * (q - 2)) ** 2))
                s.tube([(-.17 - L, y0 - .022, .21 + .04 * (q - 2)), (-.17 + L, y0 - .022, .21 + .04 * (q - 2))], .009, C(shade(c, -.35), .12), 5)
            s.box(-.02, .30, y0 - .014, y0, .225, .325, emit('#ffd070', 3., 1.9) if on else C('#8a7a5a', .1))
            for q in range(7):
                s.box(.012 + q * .042, .020 + q * .042, y0 - .018, y0 - .014, .245, .275 + .02 * (q % 2), flat('#7a3a14'))
            s.box(.150, .164, y0 - .020, y0 - .014, .228, .322, flat('#e02c1c'))
            for q in (.05, .23):
                s.lathe([(.048, 0), (.044, -.035), (0, -.040)], q, y0, .125, C(c2, .22, .3), 16, 'y')
        else:
            s.lathe([(.19, 0), (.19, -.012), (0, -.016)], 0, y0, .285, C('#d8a050', .16, .9), 30, 'y')
            for q in (-1, 0, 1):
                s.tube([(q * .085, y0 - .018, .13 if q == 0 else .16), (q * .085, y0 - .018, .455 if q == 0 else .42)], .016, C('#6a3018', .1), 6)
            s.box(-.13, .13, y0 - .016, y0, .035, .105, emit('#ffd070', 3., 1.9) if on else C('#8a7a5a', .1))
            for q in (-.23, .23):
                s.lathe([(.042, 0), (.038, -.035), (0, -.040)], q, y0, .07, C(c2, .22, .3), 16, 'y')
        s.build()


@thing(high=.5)
def haul_radios(i):
    """two radios; both are tuned to the same station"""
    radio(-.02, .02, .0, 1.38, '#2fa8a8', '#fff0d0', 0)
    radio(.03, .06, .575, 1.10, '#c8743a', '#ffe0a0', 1)
    n = G('notes noink')
    for x, z, a in ((-.50, .72, -8), (.52, .88, 12)):
        v = len(n.v)
        m = C('#fff4c0', .5)
        n.ball(x, .02, z, .042, m, 10, rz=.030)
        n.tube([(x + .034, .02, z), (x + .034, .02, z + .17), (x + .095, .02, z + .11)], .012, m, 5)
        tilt(n, v, a, x, z)
    n.build()


@thing(high=.6)
def haul_antenna(i):
    """off the roof, with its tenant's nest still on it"""
    g, al, cu = G('antenna'), C('#dce8fa', .2, .2), C(BRASS, .18, .3)
    with moved(T(0, .12, 0) @ turn(-7, 'Y')):
        g.tube([(0, 0, .02), (0, 0, .98)], .028, al, 10)
        for a in (-1, 1):
            g.tube([(0, 0, .22), (a * .24, -.02, .015)], .018, al, 7)
        g.tube([(-.58, 0, .84), (.58, 0, .92)], .022, al, 8)
        for k in range(7):
            x = -.54 + .18 * k
            L = .30 - .022 * k
            b = (.09 if k == 5 else -.06 if k == 2 else 0)
            z = .84 + .08 * (x + .58) / 1.16
            g.tube([(x - .02, -.09, z - L), (x, 0, z), (x + b, .05, z + L * .95)], .0135, al if k != 4 else cu, 6)
            g.ball(x, -.01, z, .028, C(RED, .2), 8)
        g.build()
        n = G('nest noink')
        rnd = random.Random(3)
        for k in range(46):
            t, r = rnd.uniform(0, 2 * PI), rnd.uniform(.08, .15)
            z = .97 + rnd.uniform(-.015, .07)
            n.tube([(r * math.cos(t), r * math.sin(t), z), (r * math.cos(t + 1.1), r * math.sin(t + 1.1), z + rnd.uniform(-.02, .03))], .010, C(rnd.choice(('#d8a050', '#a8702c', '#f0c880')), .16), 4)
        n.build()
        e = G('eggs')
        for x in (-.055, .045):
            e.ball(x, -.02, 1.065, .050, C('#a8e8f0', .26, .3), 12, rz=.062)
        e.build()
        c = G('cable noink')
        c.tube(*smooth([(0, -.04, .82), (.05, -.05, .66), (-.05, -.05, .50), (.05, -.05, .36), (.16, -.06, .16), (.34, -.05, .03), (.48, -.06, .05)], [.013] * 7), flat('#3a2a44', .6), 6)
        c.build()


@thing(high=.7, power=40)
def haul_armchair(i):
    """one man has watched everything in it, twice"""
    c, d, gd = cloth('#58a04a'), C('#58a04a', .10, .9), C('#ffd84a', .2, .8)
    g, cy = G('armchair'), .46
    for q in (-1, 1):
        g.tube([(q * .66, .14, .13), (q * .70, .10, 0)], [.045, .030], C('#8a4a24', .1), 8)
        g.tube([(q * .62, .84, .13), (q * .64, .88, 0)], [.045, .030], C('#8a4a24', .1), 8)
    pillow(g, 0, cy, .26, .74, .42, .15, d, .35)
    pillow(g, 0, .84, .86, .62, .17, .56, d, .45)
    for q in (-1, 1):
        pillow(g, q * .62, .70, .98, .15, .24, .34, d, .55)
        pillow(g, q * .70, .44, .40, .15, .42, .26, d, .45)
        g.tube([(q * .72, .03, .64), (q * .72, .84, .66)], .165, d, 20)
    g.build()
    s = G('seat')
    pillow(s, 0, .36, .47, .52, .38, .13, C('#6cb85a', .13, .9), .42)
    pillow(s, 0, .66, .82, .44, .10, .30, C('#6cb85a', .13, .9), .5)
    s.build()
    n = G('details noink sharp')
    for q in (-1, 1):
        n.lathe([(.120, 0), (.115, -.012), (0, -.016)], q * .72, .028, .64, C('#48883c', .10, .9), 20, 'y')
        for k in range(9):
            t = k * 2 * PI / 9
            n.ball(q * .72 + .140 * math.cos(t), .020, .64 + .140 * math.sin(t), .015, gd, 6)
        n.tube([(q * .60 * k / 10, .012, .175) for k in range(11)], .011, gd, 5)
    for x in (-.24, 0, .24):
        n.ball(x, .555, .88 + (.05 if x == 0 else 0), .026, gd, 8)
    n.slab([(-.26, 1.10), (.26, 1.10), (.26, 1.42), (-.26, 1.42)], .655, .665, C('#fffaf0', .24, .9))                # what his mother put there against his hair
    n.box(-.26, .26, .66, .84, 1.415, 1.425, C('#fffaf0', .24, .9))
    for k in range(7):
        n.ball(-.24 + k * .08, .655, 1.10, .035, C('#fffaf0', .24, .9), 8, ry=.008)
    v = len(n.v)                                                      # a patch; a spring that has had enough
    n.box(-.46, -.24, -.045, -.030, .21, .37, C('#e85a4a', .17, .9))
    for x, z in ((-.46, .29), (-.24, .29), (-.35, .21), (-.35, .37)):
        n.tube([(x - .025, -.05, z), (x + .025, -.05, z)] if x != -.35 else [(x, -.05, z - .025), (x, -.05, z + .025)], .008, C('#fff4e0', .3), 4)
    n.tube([(.30 + .055 * math.cos(k * .8), .12 + .055 * math.sin(k * .8), .56 + .0068 * k) for k in range(38)], .013, C('#e8f2ff', .24, .2), 5)
    n.build()
    b = G('popcorn')
    b.slab([(-.80, .80), (-.62, .80), (-.58, 1.00), (-.84, 1.00)], .30, .44, cloth('#ff4a3c', '#fff6e8', .035))
    for k in range(16):
        b.ball(-.82 + .075 * (k % 4), .32 + .035 * (k // 4), 1.02 + .02 * (k * 7 % 3), .045, C(('#fff6d8', '#ffe28a')[k % 2], .26, .9), 7)
    b.build()


@thing(high=.5)
def haul_box(i):
    """what else he sells: a trumpet, a wedding hat, one roller skate, a letter that was never sent"""
    g = G('box')
    tw.carton(g, -.52, .02, 0, 1.04, .62, .58, ('REGRETS',), c='#d89a58', tape=False, size=1.25)
    m = C('#c8844a', .12, .9)
    for q in (-1, 1):
        p = [(q * .52, .58), (q * .70, .46), (q * .70, .475), (q * .52, .60)]
        g.slab(p if q < 0 else p[::-1], .04, .62, m)
    g.build()
    t = G('trumpet')
    with moved(T(-.24, .30, .56) @ turn(-24, 'Y')):
        t.lathe([(.022, 0), (.024, .24), (.045, .34), (.12, .43), (.13, .43)], 0, 0, 0, C(BRASS, .22, .2), 24)
        t.lathe([(.12, .43), (.03, .33), (0, .33)], 0, 0, 0, C('#8a4a18', .1), 24)
        for k in range(3):
            t.tube([(.045, -.02, .05 + .06 * k), (.13, -.02, .05 + .06 * k)], .018, C(BRASS, .22, .2), 7)
        t.build()
    h = G('hat')                                                      # she married the other one
    with moved(T(.05, .34, .60) @ turn(8, 'Y')):
        h.lathe([(.20, .0), (.205, .012), (.135, .02), (.150, .24), (0, .245)], 0, 0, 0, C('#4a4a78', .14, .5), 26)
        h.lathe([(.139, .03), (.142, .075)], 0, 0, 0, C('#ff9ac0', .24, .5), 26)
        h.build()
    s = G('skate')
    s.tube([(.30, .22, .60), (.33, .22, .80)], [.075, .070], C('#fffaf0', .2), 12)
    s.ball(.385, .20, .66, .105, C('#fffaf0', .2), 12, rz=.060)
    s.lathe([(.078, 0), (.078, .03)], .33, .22, .775, C(RED, .2), 14)
    s.build()
    l = G('letter noink sharp')
    v = len(l.v)
    l.box(-.13, .09, .10, .11, .54, .74, C('#fff8e8', .26))
    l.tube([(-.13, .095, .74), (-.02, .095, .655), (.09, .095, .74)], .007, C('#a8785a', .12), 4)
    l.ball(-.02, .092, .652, .024, C(RED, .25), 8, ry=.008)
    tilt(l, v, -14, -.02, .6)
    l.build()


# ================================================================================================= Tunnel 3, bath night
def face(g, x, y, z, r, sk='#f4b48c', cheeks='#ff8a74', nose=1., f=0., eyes='open', mouth=(.4, .16)):
    """a head like a potato somebody likes; f = where it looks, -1 left .. 1 right"""
    m = C(sk, .19, .6)
    g.ball(x, y, z, r, m, 24, rz=r * 1.04, ry=r * .92)
    for q in (-1, 1):
        g.ball(x + q * r * .98 - f * r * .2, y + .02, z - r * .05, r * .20, m, 10)
        X_ = x + q * r * .36 + f * r * .34
        yy = y - r * .92 * math.sqrt(max(.05, 1 - ((X_ - x) / r) ** 2 - .03))
        if eyes == 'open':
            g.ball(X_, yy - .002, z + r * .14, r * .095, flat('#1a1222', .2), 9, rz=r * .14)
            g.ball(X_ - r * .03, yy - r * .09, z + r * .20, r * .032, flat('#ffffff', .2), 5)
        elif eyes == 'shut':
            curve_(g, X_, yy - r * .03, z + r * .10, r * .34, -r * .12, flat('#3a1c22', .5), r * .045)
        elif eyes == 'down':
            curve_(g, X_, yy - r * .03, z + r * .14, r * .34, r * .10, flat('#3a1c22', .5), r * .045)
        g.ball(x + q * r * .58 + f * r * .28, y - r * .62, z - r * .24, r * .20, C(cheeks, .2, .7), 10, ry=r * .10)
    g.ball(x + f * r * .55, y - r * .98, z - r * .10, r * .22 * nose, C(cheeks, .19, .6), 12, rz=r * .20 * nose)
    if mouth:
        curve_(g, x + f * r * .40, y - r * .80, z - r * .46, r * mouth[0] * 2, r * mouth[1], flat('#7a2430', .5), r * .05)


@thing(high=.8, power=46)
def haul_tub(i):
    """bath night. He is dressed: it is a cold tunnel. He has got the telephone with him"""
    cy, g = .46, G('tub')
    en, gl = C('#f4f8ff', .17, .2), C(BRASS, .2, .25)
    rings = [(.13, .62, .20, 0, cy), (.16, .74, .27, 0, cy), (.26, .86, .34, 0, cy), (.44, .95, .385, 0, cy), (.62, 1.02, .41, 0, cy), (.66, 1.07, .435, 0, cy)]
    loft(g, rings, en, 48, 2.5, cap=False)
    e = 2 / 2.5
    f = lambda q: math.copysign(abs(q) ** e, q)
    g.tube([(1.075 * f(math.cos(k * PI / 26)), cy + .435 * f(math.sin(k * PI / 26)), .675) for k in range(53)], .034, en, 9)
    for q in (-1, 1):                                                 # lion's feet
        for y in (cy - .22, cy + .22):
            g.tube(*smooth([(q * .62, y, .20), (q * .74, y - .04, .13), (q * .74, y - .06, .05), (q * .82, y - .08, .035)], [.05, .055, .045, .050]), gl, 10)
    g.build()
    b = G('band noink')
    b.tube([(.985 * f(math.cos(k * PI / 26)), cy + .400 * f(math.sin(k * PI / 26)), .50) for k in range(26, 53)], .012, C('#4a9ae0', .2), 5)
    b.build()
    w = G('foam noink')
    rnd = random.Random(9)
    w.sheet(lambda u, v: ((-1.02 + 2.04 * u) , cy + (v * 2 - 1) * .39 * math.sqrt(max(0., 1 - abs(-1 + 2 * u) ** 2.5)), .63), 24, 6, C('#a8e0f8', .26, .1))
    for k in range(150):
        x = rnd.uniform(-.96, .92)
        y = cy + rnd.uniform(-.36, .3) * math.sqrt(max(0., 1 - (abs(x) / 1.04) ** 2.5))
        r = rnd.uniform(.04, .095)
        w.ball(x, y, .655 + .05 * rnd.random() + (.06 if x < -.4 else 0), r, C(('#ffffff', '#eaf6ff', '#ffffff', '#ffe8f4')[k % 4], .24, .5), 8)
    for x, y, r in ((-.98, cy - .46, .06), (-.86, cy - .43, .08), (-.90, cy - .45, .045), (.26, cy - .42, .06)):
        w.ball(x, y, .60 if r < .07 else .66, r, C('#ffffff', .24, .5), 8)
    w.build()
    # he: coat, scarf, a woolen hat
    hx, hy, hz, coat = .48, cy - .02, 1.12, C('#a8683a', .15, .9)
    p = G('bather')
    loft(p, [(.60, .33, .24, hx + .06, hy), (.76, .33, .24, hx + .05, hy), (.90, .27, .20, hx + .03, hy), (.98, .12, .12, hx + .01, hy)], coat, 26)
    for q in (-1, 1):                                                 # his knees
        p.tube(*smooth([(-.02, cy - .10 + .2 * (q > 0), .60), (-.12 + .1 * q, cy - .10 + .2 * (q > 0), .82), (-.34 + .1 * q, cy - .10 + .2 * (q > 0), .62)], [.095, .105, .095]), C('#4a68a8', .15, .9), 14)
    p.build()
    h = G('head')
    face(h, hx, hy, hz, .185, f=-.25, eyes='shut', mouth=(.36, .20), nose=1.25)
    for q in (-1, 1):
        h.tube(*smooth([(hx - .045, hy - .185, hz - .055), (hx - .045 + q * .07, hy - .185, hz - .070), (hx - .045 + q * .14, hy - .165, hz - .045)], [.030, .034, .008]), C('#a05a2c', .15), 9)
    h.build()
    c = G('wool')
    red = C('#f0483c', .18, .95)
    c.sheet(lambda u, v: (lambda t, q: (hx + .03 * v + .196 * math.cos(q) * math.cos(t), hy + .185 * math.cos(q) * math.sin(t), hz + .075 + .17 * math.sin(q)))(-u * 2 * PI, v * PI / 2), 28, 8, red)
    c.tube([(hx + .200 * math.cos(k * PI / 14), hy + .190 * math.sin(k * PI / 14), hz + .075) for k in range(29)], .034, C('#fff0d0', .2, .95), 8)
    c.ball(hx + .03, hy, hz + .27, .055, C('#fff0d0', .2, .95), 10)
    c.tube([(hx + .02 + .165 * math.cos(k * PI / 14), hy + .150 * math.sin(k * PI / 14), hz - .185) for k in range(29)], .052, C('#ffc83c', .19, .95), 9)
    c.tube([(hx + .10, hy - .17, hz - .20), (hx + .14, hy - .24, hz - .36), (hx + .13, hy - .27, hz - .46)], [.045, .055, .050], C('#ffc83c', .19, .95), 8)
    c.build()
    a = G('arms')
    sk = C('#f4b48c', .19, .6)
    a.tube(*smooth([(hx + .24, hy - .06, .88), (hx + .38, hy - .14, .84), (hx + .30, hy - .20, 1.04)], [.075, .072, .058]), coat, 12)       # the receiver
    a.ball(hx + .265, hy - .20, 1.09, .058, sk, 12)
    a.tube(*smooth([(hx - .22, hy - .08, .88), (hx - .46, hy - .16, .84), (hx - .56, hy - .16, 1.06)], [.075, .070, .058]), coat, 12)       # the brush
    a.ball(hx - .575, hy - .17, 1.12, .060, sk, 12)
    a.build()
    t = G('telephone')
    bk = C('#2a2a48', .12, .2)
    t.tube(*smooth([(hx + .22, hy - .19, 1.22), (hx + .31, hy - .20, 1.12), (hx + .24, hy - .21, .99)], [.030, .024, .030]), bk, 10)
    for z in (1.23, .975):
        t.ball(hx + .195, hy - .18, z, .050, bk, 12, rz=.042)
    t.build()
    q = G('cord noink')
    q.tube([(hx + .24 + .05 * math.sin(k * .16) + .018 * math.cos(k * 1.3), hy - .24 - .003 * k * (k < 30) + .018 * math.sin(k * 1.3), .95 - .0075 * k) for k in range(56)], .008, bk, 5)
    q.build()
    r = G('brush')
    with moved(T(hx - .58, hy - .20, 1.12) @ turn(-24, 'Y')):
        r.tube([(0, 0, -.13), (0, 0, .20)], .022, C('#ffd890', .2), 8)
        r.ball(0, 0, .27, .062, C('#ffd890', .2), 12, rz=.12, ry=.030)
        for k in range(5):
            r.tube([(.03, 0, .19 + .04 * k), (.115, 0, .19 + .04 * k)], [.020, .024], C('#ffffff', .26), 6)
        r.build()
    d = G('drops noink')
    for x, z in ((-.02, 1.20), (-.20, 1.12), (-.30, 1.24)):
        d.lathe([(0, -.022), (.022, -.004), (.014, .02), (0, .045)], x, hy - .2, z, C('#8ad8ff', .4, .1), 9)
    d.build()


@thing(high=.3)
def haul_mat(i):
    """a bath mat, rolled up, with a bit of water in it"""
    g = G('mat')
    tw.carpet(g, -.36, .14, .15, .72, .145, '#3aa8c8', '#fff4e0', axis=(1., .10, .06))
    g.build()
    f = G('fringe noink')
    f.sheet(lambda u, v: (-.30 + .62 * u, .0 - .10 * v, .11 - .09 * v + .006 * math.sin(u * 30)), 16, 4, C('#3aa8c8', .16, .95))
    for k in range(13):
        f.tube([(-.29 + .05 * k, -.10, .025), (-.29 + .05 * k, -.15, .010)], .013, C('#fff4e0', .22), 5)
    for x, z in ((-.43, .05), (.40, .06)):
        f.lathe([(0, -.022), (.022, -.004), (.014, .02), (0, .045)], x, .02, z, C('#8ad8ff', .4, .1), 9)
    f.build()


@thing(high=.3)
def haul_soap(i):
    """one piece, to be carried with two hands. It slips"""
    g = G('dish')
    loft(g, [(.0, .20, .12, 0, .19), (.04, .28, .16, 0, .19), (.11, .36, .20, 0, .19), (.125, .355, .195, 0, .19)], C('#3aa8c8', .17, .2), 34, 2.6)
    g.build()
    s = G('soap')
    pillow(s, .0, .19, .215, .27, .145, .105, C('#ff9ac0', .2, .25), .45)
    s.build()
    d = G('relief noink sharp')
    d.tube([(.165 * math.cos(k * PI / 12), .195 - .15, .215 + .055 * math.sin(k * PI / 12)) for k in range(25)], .009, C('#ffd0e4', .3), 5)
    d.tube([(-.21, .05, .275), (-.05, .045, .285)], [.004, .013], C('#ffffff', .5), 5)
    d.build()
    b = G('bubbles')
    for k, (x, y, z, r) in enumerate(((-.24, .10, .31, .055), (-.15, .14, .345, .075), (-.05, .16, .33, .045), (.20, .10, .32, .050), (.27, .14, .285, .035), (.12, .15, .47, .040), (-.20, .16, .52, .030))):
        b.ball(x, y, z, r, C(('#ffffff', '#dff4ff')[k % 2], .30, .15), 14)
        b.ball(x - r * .35, y - r * .9, z + r * .35, r * .16, flat('#ffffff', .1), 5)
    b.build()


@thing(high=.35)
def haul_tubstool(i):
    g, m = G('milking stool'), wood('#e0a058', .4, .4, .2)
    for a in (-2.4, -.75, 1.57):
        g.tube([(.27 * math.cos(a), .24 + .22 * math.sin(a), 0), (.17 * math.cos(a), .24 + .13 * math.sin(a), .38)], [.026, .036], m, 9)
    g.lathe([(.29, .36), (.31, .38), (.31, .43), (.29, .45), (0, .45)], 0, .24, 0, m, 30)
    g.build()
    n = G('sponge')
    pillow(n, -.05, .20, .52, .15, .10, .065, C('#ffd84a', .2, .95), .5)
    n.build()
    h = G('holes noink sharp')
    for x, z in ((-.13, .54), (-.06, .50), (.01, .545), (.04, .495), (-.10, .485)):
        h.ball(x, .105, z, .013, C('#c88a1c', .14), 6, ry=.006)
    h.tube([(-.24, -.02, .405), (-.14, -.055, .405)], .006, C('#8a4a1c', .1), 4)
    h.build()


@thing(high=.35)
def haul_duck(i):
    """rubber. It has kept its countenance through all of this"""
    g, m, cy = G('duck'), C('#ffd428', .19, .25), .20
    loft(g, [(.0, .20, .12, -.02, cy), (.05, .28, .17, -.02, cy), (.15, .30, .185, -.03, cy), (.24, .24, .155, -.03, cy), (.28, .12, .09, -.03, cy)], m, 30)
    g.tube(*smooth([(-.24, cy, .17), (-.33, cy, .24), (-.36, cy, .32)], [.10, .065, .02]), m, 12)
    g.ball(.13, cy - .01, .39, .145, m, 22, rz=.135)
    g.ball(.285, cy - .02, .365, .080, C('#ff7a24', .2, .3), 14, rz=.028, ry=.060)
    g.ball(.275, cy - .02, .340, .060, C('#e85a14', .2, .3), 12, rz=.020, ry=.050)
    eye(g, .175, cy - .135, .425, .036, (.2, .0))
    g.tube(*smooth([(.05, cy - .175, .19), (-.10, cy - .195, .18), (-.21, cy - .17, .235)], [.055, .062, .012]), C('#f8b81c', .18, .3), 12)
    g.build()
    s = G('shine noink sharp')
    s.tube([(.05, cy - .12, .47), (.10, cy - .125, .505)], [.006, .013], C('#fffbe0', .5), 5)
    s.build()


@thing(high=.35)
def haul_towel(i):
    """folded by somebody who has had it from his mother how that is done"""
    g, r = G('towel'), random.Random(2)
    for k, c in enumerate(('#fff8ee', '#ff6a5a', '#fff8ee')):
        pillow(g, .012 * (-1) ** k, .19, .062 + .108 * k, .36, .18, .062, C(c, .18, .95), .32)
    g.build()
    n = G('stripes noink sharp')
    for k in (0, 2):
        for x in (-.24, -.17, .17, .24):
            n.box(x - .018, x + .018, .004, .012, .020 + .108 * k, .105 + .108 * k, C('#3aa0e0', .2, .9))
    for x in (-.24, -.17, .17, .24):
        n.poly([(x - .018, .04, .342), (x + .018, .04, .342), (x + .018, .34, .342), (x - .018, .34, .342)], C('#3aa0e0', .2, .9))
    n.tube([(.05, .0, .11), (.10, -.03, .06), (.05, -.03, .035), (.02, .0, .10)], .010, C('#ffd84a', .22), 5)
    n.build()


# ================================================================================================= the OTHER cousins: the duck pond of the pier
def small_duck(i, x, z, w=.40, y=0., f=1, a=0.):
    """one of the tin ducks of the shooting gallery, w wide"""
    K = core.K
    ox, oy, oz = tf.water_(K)
    k = w / .856
    here = T(X(K.u), D(K.y), 0)                                       # what is built here is carried along once more by thing()
    M = T(x, y, z) @ turn(a, 'Y') @ Matrix.Diagonal((f * k, k, k, 1)) @ T(-ox, -oy, -oz)
    with tw.swap(tf, pond_light=lambda *a, **k: None):
        with moved(M):
            tf.tin_duck(K, i)
    return here


@thing(high=.6, power=44)
def haul_pond(i):
    """the whole pond. It has been emptied, except for what they are standing in"""
    W = 1.08
    g = G('basin')
    wd = C('#d8343c', .15, .5)
    g.box(-W, W, .10, .66, .0, .40, wd)
    g.box(-W - .03, W + .03, .06, .70, .38, .44, C('#ffe2a0', .18, .4))
    g.box(-W + .05, W - .05, .13, .60, .44, .445, C('#38b0dc', .26, .08))
    g.box(-W - .02, W + .02, .07, .10, .0, .07, C('#ffe2a0', .18, .4))
    g.build()
    v = G('waves')
    fa._waves(v, -W, W, .085, .36, C('#38a0dc', .19), 8, .055, .20, .2)
    fa._waves(v, -W, W, .060, .24, C('#1f70bc', .17), 7, .050, .17, .55)
    v.build()
    n = G('reeds')
    for q in (-1, 1):
        for k in range(6):
            x, h = q * (W - .05 - .075 * k), .46 - .055 * k + .07 * (k % 2)
            y = .30 - .03 * (k % 3)
            n.slab([(x - .038, .42), (x + .038, .42), (x + .010 - q * .05, .44 + h), (x - .010 - q * .05, .44 + h)], y, y + .010, C(('#48b060', '#7ad070', '#2f8a50')[k % 3], .17))
            if k % 3 == 1:
                n.tube([(x - q * .035, y - .016, .44 + h - .13), (x - q * .05, y - .016, .44 + h + .06)], .028, C('#a85a2c', .15), 8)
    n.build()
    t = G('things in the pond')
    for x, r in ((-.42, .15), (.52, .13)):
        t.lathe([(r, 0), (r * .95, .014), (0, .012)], x, .30, .447, C('#5ac86a', .2), 20)
    for k in range(7):
        a = k * 2 * PI / 7
        t.tube([(-.42, .28, .46), (-.42 + .07 * math.cos(a), .28 + .05 * math.sin(a), .53)], [.030, .008], C('#ff9ac8', .26), 7)
    t.ball(-.42, .27, .50, .026, C('#ffe04a', .3), 8)
    fish(t, .12, .30, .50, .34, '#ff8a4a', 52)                        # one who had not been told
    t.build()
    s = G('stars noink sharp')
    for k in range(5):
        x = -.84 + .42 * k
        s.ball(x, .09, .41, .024, C('#ffb01c', .3), 8, ry=.014)
    for k in range(3):
        x = (-.10, .02, .30)[k]
        s.lathe([(0, -.022), (.022, -.004), (.014, .02), (0, .045)], x, .2, (.70, .78, .66)[k], C('#8ad8ff', .4, .1), 9)
    s.build()


@thing(high=.5, power=36)
def haul_ducks(i):
    """nose to tail, as they have always been"""
    g = G('rail')
    g.box(-.60, .60, .34, .42, .30, .37, C('#d8343c', .16, .5))
    g.box(-.60, .60, .06, .16, .0, .09, C('#d8343c', .16, .5))
    for q in (-1, 1):
        g.box(q * .57 - .03, q * .57 + .03, .06, .42, .0, .06, C('#8a4a24', .1))
        g.box(q * .57 - .03, q * .57 + .03, .34, .42, .0, .34, C('#8a4a24', .1))
    for k in range(5):
        g.ball(-.44 + .22 * k, .055, .045, .020, C('#ffd84a', .25), 7)
    g.build()
    for k in range(3):
        small_duck((2, 3, 1)[k], -.375 + .385 * k, .52, .42, .36, a=(0, -3, 0)[k])
    for k in range(3):
        small_duck((0, 4, 0)[k], -.375 + .385 * k, .19, .42, .08, a=(0, 0, 4)[k])


@thing(high=.5)
def haul_oneduck(i):
    """he is facing the wrong way, and honestly, he looks happier"""
    g = G('stand')
    g.box(-.24, .24, .10, .42, 0, .055, C('#d8343c', .16, .5))
    g.box(-.20, .20, .14, .38, .055, .10, C('#ffe2a0', .18, .4))
    g.build()
    small_duck(0, .02, .42, .98, .24, f=-1)
    s = G('spring noink sharp')
    s.tube([(.0 + .040 * math.cos(k * .8), .24 + .04 * math.sin(k * .8), .10 + .0055 * k) for k in range(38)], .012, C('#e8f2ff', .24, .2), 5)
    s.build()


@thing(high=.5)
def haul_bell(i):
    """the one that rings when somebody wins. It has rung nine times"""
    g, wd, gl = G('frame'), C('#d8343c', .16, .5), C('#ffc83c', .2, .2)
    g.box(-.44, .44, .08, .44, 0, .08, wd)
    for q in (-1, 1):
        g.box(q * .40 - .035, q * .40 + .035, .20, .32, .08, .84, wd)
        g.ball(q * .40, .26, .90, .050, gl, 12)
    g.box(-.46, .46, .19, .33, .78, .85, wd)
    g.build()
    with moved(T(.0, .26, .80) @ turn(13, 'Y')):
        b = G('bell')
        b.lathe([(0, 0), (.05, -.01), (.10, -.05), (.155, -.12), (.18, -.26), (.215, -.40), (.29, -.49), (.295, -.515), (.27, -.52)], 0, 0, 0, gl, 36)
        b.lathe([(.27, -.52), (.18, -.38), (0, -.36)], 0, 0, 0, C('#7a3a14', .1), 30)
        b.tube([(0, 0, -.36), (.015, 0, -.55)], .018, C('#5a6484', .12), 7)
        b.ball(.018, 0, -.575, .055, C('#8a4a24', .14), 12)
        b.build()
        s = G('bands noink sharp')
        hoop(s, 0, 0, -.40, .220, .220, '#ffeaa0', .012, n=36)
        hoop(s, 0, 0, -.14, .168, .168, '#ffeaa0', .010, n=36)
        s.tube([(-.10, -.135, -.16), (-.12, -.155, -.28), (-.145, -.18, -.37)], [.005, .016, .005], C('#fffbe4', .55), 6)
        s.build()
    s = G('ring noink sharp')
    for q in (-1, 1):
        for k in range(2):
            r = .40 + .075 * k
            s.tube([(q * r * math.cos(t * .14 - .30) + .06, -.02, .42 + r * math.sin(t * .14 - .30)) for t in range(5)], [.003, .012, .013, .012, .003], C('#fff0a0', .5), 5)
    s.build()


@thing(high=1., power=44)
def haul_bear(i):
    """the big bear. Nobody has ever won him. He goes along with whoever takes him by the arm"""
    f, pale, g, cy = C('#e0924a', .15, .95), C('#ffe2b4', .18, .95), G('bear'), .40
    g.ball(0, cy, .66, .43, f, 28, rz=.46, ry=.34)
    g.ball(0, cy - .16, .62, .30, pale, 22, rz=.34, ry=.21)
    hz = 1.42
    g.ball(0, cy - .03, hz, .40, f, 30, rz=.36, ry=.33)
    for q in (-1, 1):
        g.ball(q * .32, cy + .02, hz + .30, .145, f, 16, ry=.08)
        g.ball(q * .32, cy - .05, hz + .30, .085, C('#ff9a8a', .18, .9), 12, ry=.03)
        g.ball(q * .35, cy - .24, .20, .19, f, 18, rz=.20, ry=.20)                  # his soles
        g.ball(q * .36, cy - .425, .21, .115, pale, 14, rz=.125, ry=.03)
    g.tube(*smooth([(-.32, cy - .03, 1.00), (-.56, cy - .10, .92), (-.68, cy - .14, 1.06)], [.15, .14, .13]), f, 16)       # one arm waves
    g.ball(-.69, cy - .15, 1.10, .140, f, 16)
    g.ball(-.69, cy - .275, 1.11, .070, pale, 12, ry=.025)
    g.tube(*smooth([(.32, cy - .03, .98), (.54, cy - .10, .80), (.58, cy - .16, .60)], [.15, .14, .13]), f, 16)
    g.ball(.58, cy - .17, .57, .145, f, 16)
    g.ball(0, cy - .315, hz - .10, .185, pale, 18, rz=.135, ry=.10)
    g.build()
    d = G('face noink sharp')
    ink = flat('#241626', .3)
    for q in (-1, 1):
        X_, yy = q * .145, cy - .325
        d.lathe([(.062, 0), (.062, -.014), (.045, -.022), (0, -.020)], X_, yy, hz + .065, C('#3a2440' if q < 0 else '#3a7ae0', .12, .15), 18, 'y')       # one button is from another coat
        for a, b in ((-.018, -.018), (.018, .018), (-.018, .018), (.018, -.018)):
            d.ball(X_ + a, yy - .024, hz + .065 + b, .008, C('#fff4e0', .3), 5)
        curve_(d, q * .055, cy - .405, hz - .135, .115, .032, ink, .013)
        d.ball(q * .235, cy - .290, hz - .055, .052, C('#ff8a7a', .22), 10, ry=.020)
    d.ball(0, cy - .42, hz - .045, .062, ink, 14, rz=.044, ry=.03)
    d.tube([(0, cy - .425, hz - .08), (0, cy - .41, hz - .135)], .010, ink, 5)
    curve_(d, -.145, cy - .325, hz + .165, .11, -.018, C('#8a4a1c', .1), .012)
    curve_(d, .145, cy - .325, hz + .185, .11, -.022, C('#8a4a1c', .1), .012)
    v = len(d.v)
    d.box(.10, .27, cy - .385, cy - .375, .50, .66, C('#4a9ae0', .2, .9))                            # a patch
    for k in range(3):
        for z in (.50, .66):
            d.tube([(.125 + .05 * k, cy - .392, z - .02), (.140 + .05 * k, cy - .392, z + .02)], .007, C('#fff4e0', .3), 4)
    tilt(d, v, 9, .18, .58)
    for k in range(5):
        d.tube([(0 + .012, cy - .375 + .015 * abs(k - 2), .80 - .045 * k), (-.035, cy - .375 + .015 * abs(k - 2), .815 - .045 * k)], .008, C('#a86a34', .1), 4)
    d.build()
    b = G('bow')
    m = C('#f0323c', .2, .6)
    for q in (-1, 1):
        b.sheet(lambda u, v_: (q * (.02 + .26 * u), cy - .36 - .05 * math.sin(u * PI), 1.07 + (v_ - .5) * (.07 + .20 * u) + .02 * u), 8, 6, m)
        b.slab([(q * .02, 1.06), (q * .16, .84), (q * .05, .86)][::q], cy - .385, cy - .375, m)
    b.ball(0, cy - .39, 1.07, .055, C('#ff5a5a', .22, .6), 12)
    b.build()


# ================================================================================================= Velvet Street sits outside to listen
@thing(high=1., power=40)
def haul_aunt(i):
    """she has not dropped a stitch"""
    g = G('chair')
    m, cu = C('#2f9ae8', .17, .4), C('#ffd84a', .18, .8)
    for q in (-1, 1):                                                 # a tall one, painted, with a back like a ladder
        g.tube([(q * .39, .12, 0), (q * .37, .12, .24), (q * .35, .12, .50)], [.026, .038, .034], m, 10)
        g.tube([(q * .39, .62, 0), (q * .36, .62, .50), (q * .385, .66, 1.00), (q * .40, .68, 1.40)], [.026, .034, .032, .030], m, 10)
        g.ball(q * .40, .68, 1.43, .050, m, 12)
        g.tube([(q * .38, .12, .22), (q * .38, .62, .22)], .018, m, 7)
    g.tube([(-.38, .12, .14), (.38, .12, .14)], .020, m, 8)
    for z, h in ((.62, .07), (.86, .07), (1.09, .07), (1.28, .10)):
        g.box(-.39, .39, .655, .685, z, z + h, m)
    g.box(-.40, .40, .06, .66, .49, .535, m)
    pillow(g, 0, .34, .565, .37, .27, .045, cu, .4)
    g.build()
    cy, z0 = .36, .50
    b = G('aunt')
    dress, shawl, sk = C('#8a4ac0', .16, .85), C('#ffb8d0', .19, .95), C('#f4b894', .19, .6)
    loft(b, [(.24, .20, .07, 0, .02), (.34, .22, .09, 0, .02), (.52, .27, .20, 0, .14), (.64, .29, .27, 0, .28), (.74, .24, .21, 0, cy)], dress, 30)
    loft(b, [(.62, .27, .20, 0, cy), (.84, .29, .21, 0, cy), (1.04, .25, .18, 0, cy), (1.16, .12, .11, 0, cy)], dress, 28)
    for q in (-1, 1):                                                 # her feet do not reach the ground any more. They used to
        b.tube([(q * .09, .02, .26), (q * .10, .0, .15)], .040, C('#f4d8c0', .18), 9)
        b.ball(q * .11, -.05, .125, .060, C('#e8485a', .19), 12, rz=.045, ry=.095)
    b.build()
    s = G('shawl')
    loft(s, [(.80, .345, .255, 0, cy), (.92, .325, .240, 0, cy), (1.06, .275, .205, 0, cy), (1.17, .15, .135, 0, cy)], shawl, 30)
    s.build()
    f = G('fringe noink sharp')
    for k in range(17):
        t = PI + PI * k / 16
        x, y = .345 * math.cos(t), cy + .255 * math.sin(t)
        f.tube([(x, y, .81), (x * 1.01, y, .745)], .013, C('#ffe0ec', .26), 5)
    f.ball(0, cy - .235, 1.045, .032, C('#ffd84a', .3, .2), 10, ry=.015)
    f.build()
    h = G('head')
    hz = 1.40
    face(h, 0, cy, hz, .205, '#f4b894', eyes='down', mouth=(.26, .10), nose=.85)
    hair = C('#e4e0f4', .2, .7)
    h.sheet(lambda u, v: (lambda t, q: (.224 * math.cos(q) * math.cos(t), cy + .02 + .210 * math.cos(q) * math.sin(t), hz + .055 + .185 * math.sin(q) + .05 * max(0., -math.sin(t)) * (1 - v)))(-u * 2 * PI, v * PI / 2), 30, 9, hair)
    h.ball(0, cy + .03, hz + .295, .110, hair, 16, rz=.085)
    for q in (-1, 1):
        h.ball(q * .205, cy, hz - .02, .060, hair, 12, rz=.085)
        h.ball(q * .212, cy - .06, hz - .115, .022, C('#fffaf0', .3, .1), 8)
    h.build()
    e = G('glasses noink sharp')
    for q in (-1, 1):
        e.ring(q * .080, 0, hz + .015, .062, .076, cy - .225, cy - .212, C('#ffc83c', .28, .2), 22)
        e.tube([(q * .15, cy - .21, hz + .02), (q * .20, cy - .06, hz + .035)], .007, C('#ffc83c', .28, .2), 4)
    e.tube([(-.02, cy - .222, hz + .02), (.02, cy - .222, hz + .02)], .008, C('#ffc83c', .28, .2), 4)
    e.tube([(-.10, cy + .03, hz + .36), (.13, cy - .02, hz + .27)], .010, C('#e8485a', .24), 5)             # a needle in her bun
    e.ball(-.105, cy + .03, hz + .365, .022, C('#e8485a', .24), 7)
    e.build()
    a = G('arms')
    for q in (-1, 1):
        a.tube(*smooth([(q * .28, cy - .04, .98), (q * .36, cy - .18, .80), (q * .17, cy - .34, .84)], [.080, .078, .058]), dress, 12)
        a.ball(q * .13, cy - .37, .85, .052, sk, 12)
    a.build()
    k_ = G('knitting')                                                # it is a scarf by now. It was going to be a sock
    n = 11
    path = smooth([(0, cy - .40, .82), (.02, cy - .43, .62), (.10, cy - .44, .42), (.20, cy - .45, .24), (.32, cy - .46, .10), (.46, cy - .46, .035)], [.1] * 6)[0]
    N = len(path) - 1
    for j in range(N):
        p, q = path[j], path[j + 1]
        c = C(('#ff5a3c', '#ffd23c', '#38b0c8')[j // 3 % 3], .2, .95)
        w = .125
        k_.poly([(p[0] - w, p[1], p[2]), (q[0] - w, q[1], q[2]), (q[0] + w, q[1], q[2]), (p[0] + w, p[1], p[2])], c)
    k_.build()
    w = G('needles noink sharp')
    for q in (-1, 1):
        w.tube([(-q * .13, cy - .43, .80), (q * .27, cy - .42, 1.02)], .011, C('#e8f2ff', .35, .2), 6)
        w.ball(q * .275, cy - .42, 1.025, .022, C('#ff9a2a', .28), 7)
    w.build()
    y = G('ball of wool')
    y.ball(-.32, .02, .085, .088, C('#ff5a3c', .19, .95), 14)
    for t in (-.5, .1, .7):
        y.tube([(-.32 + .089 * math.cos(k * PI / 8) * math.cos(t), .02 - .089 * abs(math.sin(k * PI / 8)), .085 + .089 * math.cos(k * PI / 8) * math.sin(t)) for k in range(9)], .008, C('#ff9a7a', .22), 4)
    y.build()


@thing(high=.6)
def haul_chair(i):
    c, cu = (('#2f8ae8', '#ffd84a'), ('#ffc828', '#ff5a4a'), ('#f0382e', '#fff0d0'), ('#3cb454', '#ff9ac0'))[i]
    g, m = G('chair'), C(c, .17, .4)
    k = 1.12
    with moved(T(0, .06, 0) @ turn(9, 'Z') @ SC(k)):
        for sx, sy in ((-.19, .02), (.19, .02), (-.19, .36), (.19, .36)):
            g.tube([(sx * 1.12, sy, 0), (sx * 1.04, sy, .22), (sx, sy, .45)], [.019, .029, .025], m, 9)
        g.tube([(-.19, .02, .17), (.19, .02, .17)], .015, m, 7)
        for q in (-1, 1):
            g.tube([(q * .20, .02, .24), (q * .20, .36, .24)], .014, m, 6)
        pillow(g, 0, .185, .462, .235, .215, .030, m, .3)
        for q in (-.2, .2):
            g.tube([(q, .38, .46), (q * 1.04, .43, .96)], .025, m, 9)
            g.ball(q * 1.04, .43, .985, .034, m, 10)
        for z, h in ((.58, .045), (.70, .045)):
            g.box(-.19, .19, .40, .42, z, z + h, m)
        g.slab([(-.20, .80), (.20, .80), (.20, .90), (.10, .955), (-.10, .955), (-.20, .90)], .405, .435, m)
        g.build()
        s = G('cushion noink')
        pillow(s, 0, .17, .520, .195, .17, .042, cloth(cu, '#fffaf0' if i != 2 else '#ff8a5a', .05), .5)
        s.build()
        n = G('painted noink sharp')                                  # somebody has painted one flower on each, and none has turned out the same
        for q in range(5):
            t = q * 2 * PI / 5 + i
            n.ball(.030 * math.cos(t), .400, .875 + .030 * math.sin(t), .019, C('#fffaf0', .28), 7, ry=.006)
        n.ball(0, .394, .875, .015, C(cu, .28), 6, ry=.008)
        for a, b, L in ((.225, .30, .05), (-.215, .12, .04)):
            n.tube([(a, .0, b), (a, .0, b + L)], .007, C(shade(c, .45), .2), 4)
        n.build()


@thing(high=.3)
def haul_radio(i):
    radio(0, .02, .012, .98, '#fff0d8', '#ff6a4a', 0)
    s = G('handle')
    s.tube(*smooth([(-.24, .15, .40), (-.20, .15, .47), (.20, .15, .47), (.24, .15, .40)], [.014] * 4), C(BRASS, .2, .25), 7)
    s.build()


CARRY = dict(room='oq_kettle', u=700, y=262, den=4, frames=4, look=dict(ink_w=.85, ink_a=.90))
LOOT = dict(CARRY, y=250, frames=1)
HAUL = dict(CARRY, frames=1)
THINGS = dict(
    carry_cake=dict(CARRY, fn=carry_cake, cell=(-22, 22, -54, 6)),
    carry_clock=dict(CARRY, fn=carry_clock, cell=(-24, 26, -78, 6)),
    carry_plates=dict(CARRY, fn=carry_plates, cell=(-22, 22, -50, 6)),
    carry_ship=dict(CARRY, fn=carry_ship, cell=(-24, 28, -42, 6)),
    carry_tomato=dict(CARRY, fn=carry_tomato, cell=(-26, 26, -54, 6)),
    carry_lobster=dict(CARRY, fn=carry_lobster, cell=(-24, 24, -52, 6)),
    carry_swan=dict(CARRY, fn=carry_swan, cell=(-24, 24, -50, 6)),
    loot_tuba=dict(LOOT, fn=loot_tuba, cell=(-26, 26, -24, 24)),
    loot_anchor=dict(LOOT, fn=loot_anchor, cell=(-20, 20, -20, 20)),
    loot_book=dict(LOOT, fn=loot_book, cell=(-14, 14, -12, 12), den=6),
    loot_gloria=dict(LOOT, fn=loot_gloria, cell=(-14, 14, -20, 20), frames=2),
    loot_horn=dict(LOOT, fn=loot_horn, cell=(-22, 22, -18, 18)),
    loot_portrait=dict(LOOT, fn=loot_portrait, cell=(-24, 24, -28, 28)),
    haul_counter=dict(HAUL, fn=haul_counter, cell=(-38, 38, -48, 6)),
    haul_scales=dict(HAUL, fn=haul_scales, cell=(-22, 22, -42, 6)),
    haul_ice=dict(HAUL, fn=haul_ice, cell=(-22, 22, -44, 6)),
    haul_stool=dict(HAUL, fn=haul_stool, cell=(-20, 20, -40, 6)),
    haul_eel=dict(HAUL, fn=haul_eel, cell=(-20, 20, -40, 6)),
    haul_sign=dict(HAUL, fn=haul_sign, cell=(-22, 22, -42, 6)),
    haul_tvbig=dict(HAUL, fn=haul_tvbig, cell=(-24, 28, -52, 6)),
    haul_tvon=dict(HAUL, fn=haul_tvon, cell=(-22, 22, -42, 6)),
    haul_radios=dict(HAUL, fn=haul_radios, cell=(-22, 24, -46, 6)),
    haul_antenna=dict(HAUL, fn=haul_antenna, cell=(-26, 26, -44, 6)),
    haul_armchair=dict(HAUL, fn=haul_armchair, cell=(-34, 34, -58, 6)),
    haul_box=dict(HAUL, fn=haul_box, cell=(-26, 26, -42, 6)),
    haul_tub=dict(HAUL, fn=haul_tub, cell=(-40, 40, -58, 6)),
    haul_mat=dict(HAUL, fn=haul_mat, cell=(-20, 20, -18, 6), den=5),
    haul_soap=dict(HAUL, fn=haul_soap, cell=(-18, 18, -24, 6), den=5),
    haul_tubstool=dict(HAUL, fn=haul_tubstool, cell=(-18, 18, -26, 6), den=5),
    haul_duck=dict(HAUL, fn=haul_duck, cell=(-18, 18, -26, 6), den=5),
    haul_towel=dict(HAUL, fn=haul_towel, cell=(-18, 18, -22, 6), den=5),
    haul_pond=dict(HAUL, fn=haul_pond, cell=(-40, 40, -42, 6)),
    haul_ducks=dict(HAUL, fn=haul_ducks, cell=(-24, 24, -42, 6)),
    haul_bell=dict(HAUL, fn=haul_bell, cell=(-24, 24, -36, 6)),
    haul_bear=dict(HAUL, fn=haul_bear, cell=(-30, 30, -68, 6)),
    haul_oneduck=dict(HAUL, fn=haul_oneduck, cell=(-24, 24, -40, 6)),
    haul_aunt=dict(HAUL, fn=haul_aunt, cell=(-24, 24, -62, 6)),
    haul_chair=dict(HAUL, fn=haul_chair, cell=(-18, 18, -46, 6), frames=4),
    haul_radio=dict(HAUL, fn=haul_radio, cell=(-16, 16, -22, 6), den=5))
