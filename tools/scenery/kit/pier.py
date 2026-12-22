"""LAMPLIGHT PIER out of doors: planks, rail, lamps, the entrance, the legs below the boards, the giant wheel, the bandstand, the barge.

    pr.deck(K, 0, 1280); pr.rail(K, 0, 640)      # planks y 208 to 400 and the iron rail on the wall line; the sea behind it is the room's sky layer
    pr.lamp(K, 320); o = pr.lamp_string(K, 320, 383, 128, lit=True)   # every function returns the list of its objects (for states, sprites, flickers)
    pr.arch(K, 860, 1080, lit=False); pr.ticket_house(K, 710)
    pr.underside(K, 0, 1440); pr.piles(K, [..]); pr.wheel(K, 1500, -190, 400, lit=True)

x and y are screen units, sizes in metres are named so. lit=False shows dead glass bulbs, lit=True burning ones with one to three real
lamps (power=0 leaves them out). Everything here has been painted eleven times and mended with something from the kitchen.
"""
import math
import random

import bpy
from mathutils import Vector

from scn import core, geo, rig
from scn.all import *
from scn.shade import Sh, cached
from . import art2d, water as wt
from .arch import R, garment, pottery

AMBER, WHITE, ROSE, MINT = '#ffb040', '#ffdf9c', '#ff7f98', '#86ecb4'
FAIR = (AMBER, WHITE, AMBER, ROSE, AMBER, MINT)                  # colours in turn for a merry string
CREAM, INK_, GOLD = '#efe4cc', '#1c1a22', '#d8a040'
STRING = 63.3                                                    # one string of lamps and one panel of the rail, screen units


# ================================================================================================= helpers
def _iron(c='#4d8480', wear=.5):
    """the pier's sea-green paint over red lead over rust"""
    return paint(c, .5, wear, .55, under='#8a4a30')


def _plaster(c='#ece4d6'):
    return stucco(c, .55, .45, '#b9a48e', .22)


def _bulbmat(c, lit, cam=2.5):
    return emit(c, 6, cam) if lit else flat(hexmix(c, '#9a96a4', .62), .15, .7)


def _bulbs(g, pts, lit, cols=(AMBER,), r=.042, cam=2.5):
    """glass bulbs at points in metres"""
    for i, p in enumerate(pts):
        g.lathe([(0, -r * 1.1), (r * .85, -r * .5), (r, .1 * r), (r * .5, r * .9), (0, r)], p[0], p[1], p[2], _bulbmat(cols[i % len(cols)], lit, cam), 6)


def _along(p, step, first=.5):
    """points every `step` metres on a line through 3D points"""
    p, out = [Vector(q) for q in p], []
    n = step * first
    for a, b in zip(p, p[1:]):
        s = (b - a).length
        while n < s:
            out.append(tuple(a.lerp(b, n / s)))
            n += step
        n -= s
    return out


def _lattice(g, p, q, w0, w1, mat, bays=8, r=.03, dp=1.):
    """square lattice girder from p to q (metres): w0, w1 = width at its ends, dp = its depth as a share of the width"""
    p, q = Vector(p), Vector(q)
    a = (q - p).normalized()
    n, m = Vector((-a.z, 0, a.x)), Vector((0, 1, 0))
    if n.length < .1:
        n = Vector((1, 0, 0))
    n.normalize()
    at = lambda t, i, j: tuple(p.lerp(q, t) + (n * i + m * j * dp) * ((w0 + (w1 - w0) * t) / 2))
    for i in (-1, 1):
        for j in (-1, 1):
            g.tube([at(0, i, j), at(1, i, j)], r, mat, 4)
    for k in range(bays):
        t0, t1, f = k / bays, (k + 1) / bays, 1 if k % 2 else -1
        g.tube([at(t0, -f, -1), at(t1, f, -1)], r * .6, mat, 4, False)
        g.tube([at(t0, f, 1), at(t1, -f, 1)], r * .6, mat, 4, False)
        g.tube([at(t1, -1, -1), at(t1, 1, -1)], r * .6, mat, 4, False)
        g.tube([at(t0, -1, -f), at(t1, -1, f)], r * .5, mat, 4, False)


def _pane(path, a, b, z0, z1, out=.02, glow=0., fade=0., rough=.75, name='pane flat'):
    """picture on a wall that runs from a = (x, y) to b = (x, y) in metres (also slanting), from height z0 to z1"""
    n = Vector((b[1] - a[1], -(b[0] - a[0]), 0)).normalized() * out
    me = bpy.data.meshes.new(name)
    me.from_pydata([(a[0] + n.x, a[1] + n.y, z0), (b[0] + n.x, b[1] + n.y, z0), (b[0] + n.x, b[1] + n.y, z1), (a[0] + n.x, a[1] + n.y, z1)], [], [(0, 1, 2, 3)])
    geo._uv(me, False)
    me.materials.append(picture(path, rough, glow, fade))
    return geo.link(bpy.data.objects.new(name, me))


def _at(path, u, y, w, h, d=0., out=.02, **k):
    """picture by screen units: middle (u, y), w by h units, on a wall at depth d"""
    return card(path, X(u), Z(y, d - out), w / 28, h / 26.63, d - out, **k)


@art2d.cached
def placard(rows, w=300, h=160, bg='#efe4cc', fg='#2a2430', head=None, font_='BebasNeue-Regular.ttf', border=True, wear=.4, seed=0, pad=.10):
    """picture: a painted board or card. rows = words, one per line, each as large as it fits; 'ADULTS|50c' sets left and right"""
    from PIL import Image, ImageDraw, ImageChops
    k, r = 2, random.Random(seed + len(rows))
    im = Image.new('RGBA', (w * k, h * k), bg)
    d = ImageDraw.Draw(im)
    e = int(min(w, h) * .05 * k)
    if border:
        d.rectangle((e, e, w * k - e, h * k - e), outline=fg, width=max(2, e // 2))
    m, H = int(w * k * pad), h * k * (1 - 2 * pad) / len(rows)
    for i, t in enumerate(rows):
        c, y = (head or fg) if i == 0 else fg, h * k * pad + H * (i + .5)
        if '|' in t:
            a, b = t.split('|')
            f = art2d.fit(d, a + '  ' + b, font_, w * k - 2 * m, int(H * 1.05))
            d.text((m, y), a, fill=c, font=f, anchor='lm')
            d.text((w * k - m, y), b, fill=c, font=f, anchor='rm')
        else:
            f = art2d.fit(d, t, font_, w * k - 2 * m, int(H * 1.12))
            d.text((w * k / 2 + r.uniform(-1, 1), y), t, fill=c, font=f, anchor='mm')
    if wear:
        s = Image.new('L', im.size, 0)
        q = ImageDraw.Draw(s)
        for _ in range(int(60 * wear)):
            x, y, a = r.uniform(0, w * k), r.uniform(0, h * k), r.uniform(1, 9)
            q.ellipse((x, y, x + a, y + a * .7), fill=r.randrange(40, 120))
        im.paste('#a08a72', (0, 0), s)
    return im


# ================================================================================================= ground
@cached
def planking(c='#8c7770', w=12., wet=0., seam=.62, length=5.2, tone=.20):
    """material: broad planks that run into the picture; w = their width in screen units (whole numbers keep every seam equally clean). wet 0..1"""
    s = Sh('planking')
    p, base, W = s.xyz(s.pos()), lin(c), w / core.S
    x, y = p[0], p[1]
    dice = lambda v: s.n('ShaderNodeTexWhiteNoise', {'W': v}, noise_dimensions='1D').outputs[0]
    q = s.mul(s.add(x, .5 / core.S), 1 / W)
    i, f = s.floor(q), s.fract(q)
    v = s.add(s.mul(y, 1 / length), s.mul(dice(i), 9.))
    j, g = s.floor(v), s.fract(v)
    r = dice(s.add(s.mul(i, 13.7), s.mul(j, 5.3)))
    e = s.mul(s.mn(f, s.inv(f)), W)
    line = s.smooth(e, .030, .012)
    end = s.mul(s.smooth(s.mul(s.mn(g, s.inv(g)), length), .10, .04), .7)
    big = s.noise(s.vec(s.mul(x, .32), s.mul(y, .16)), 1., 4, .55)
    grain = s.noise(s.vec(s.mul(x, 16.), s.mul(y, .55), s.mul(r, 30.)), 1., 3, .55)
    col = s.mix(s.smooth(big, .30, .72), _k(base, .80), _k(base, 1.14))
    col = s.mix(tone, col, s.times(col, s.mix(r, (.35,) * 3, (1.65,) * 3)))
    col = s.mix(.16, col, s.times(col, s.mix(grain, (.3,) * 3, (1.7,) * 3)))
    ln = s.mx(line, end)
    col = s.mix(s.mul(ln, seam), col, lin('#241c28'))
    rough = .80
    if wet:
        pud = s.mul(s.smooth(s.noise(s.vec(s.mul(x, .30), s.mul(y, .20), 3.), 1., 4, .5), .62 - .42 * wet, .74 - .36 * wet), min(1., .55 + wet * .5))
        col = s.mix(s.mul(pud, .5), col, s.times(col, (.50, .48, .58)))
        rough = s.mixf(pud, .62, .20)
    nrm = s.bump(s.sub(s.mul(grain, .10 if wet else .25), ln), .35, .010)
    return s.pbr(s.hue(col, .05, .4), rough, normal=nrm, spec=.35 + .35 * wet)


def _k(c, k):
    return tuple(min(1., v * k) for v in c[:3])


def _span(K, x0, x1, pad=60):
    return X(-pad if x0 is None or x0 <= 0 else x0), X(K.W + pad if x1 is None or x1 >= K.W else x1)


def deck(K, x0=None, x1=None, y0=208, y1=402, c='#8c7770', wet=0., w=12., holes=(), mends=(), edge=True, mirror=True):
    """the pier's floor: broad worn planks from its far edge y0 to the front. wet 0..1 = a soft mirror for the night; holes = [(x, y, width in planks)]
    with black water below; mends = [(x, y, kind)], kind: new (a fresh board), tray (a baking tray nailed down), lid (a biscuit tin), door (a cupboard door)"""
    a, b = _span(K, x0, x1)
    with grab() as o:
        g = G('deck flat')
        g.quadz(a, b, D(y1), D(y0), 0, planking(c, w, wet))
        g.build()
        g = G('deck edge')
        if edge:                                                 # the beam under the far ends of the boards, seen only as a worn line
            g.box(a, b, D(y0) - .16, D(y0) + .06, .004, .055, wood(hexmix(c, '#3a2c30', .25), along='x'), skip='b')
        for u, y, n in holes:
            _hole(g, u, y, n, w, c)
        for u, y, kind in mends:
            _mend(g, u, y, kind, w, c)
        g.build()
    if wet and mirror:
        K.puddle(max(0, U(a)), 216, min(K.W, U(b)) - max(0, U(a)), 130, .10 + .12 * wet)
    return o


def _hole(g, u, y, n, w, c):
    """broken planks: dark below, splintered ends, one glint of the sea"""
    r = random.Random(int(u))
    x0 = X(round(u / w) * w)
    W, d = w / 28, D(y)
    for i in range(n):
        L0, L1 = d - r.uniform(.45, 1.0), d + r.uniform(.4, 1.0)
        a, b = x0 + i * W + .012, x0 + (i + 1) * W - .012
        g.poly([(a, L0 + r.uniform(0, .2), .004), ((a + b) / 2, L0 - .22, .004), (b, L0 + r.uniform(0, .2), .004), (b, L1 - r.uniform(0, .2), .004), ((a + b) / 2, L1 + .18, .004), (a, L1 - .1, .004)], flat('#15121c', .9))
        g.poly([(a, L0 + .06, .007), ((a + b) / 2, L0 - .14, .007), (b, L0 + .08, .007), (b - .05, L0 + .30, .007), (a + .1, L0 + .26, .007)], flat('#4a3a38', .9))
        g.poly([(a + .06, d + .02, .008), (b - .05, d - .02, .008), (b - .08, d + .07, .008), (a + .05, d + .10, .008)], flat('#4a6a80', .2))


def _mend(g, u, y, kind, w, c):
    x, d, W = X(round(u / w) * w), D(y), w / 28
    if kind == 'new':
        g.box(x + .014, x + W - .014, d - 1.6, d + 1.4, 0, .012, wood(hexmix(c, '#e8c890', .38), along='y', grime=.2, tone=.1))
    elif kind == 'door':
        g.box(x - .1, x + W + .12, d - .9, d + .9, 0, .02, paint('#8a9a98', .6, .6, .7))
        g.box(x, x + W, d - .75, d + .75, .02, .026, paint('#9aa8a2', .6, .6, .7))
    else:
        r = .24
        if kind == 'lid':
            g.lathe([(r, 0), (r, .016), (r * .9, .024), (0, .02)], x + W / 2, d, 0, paint('#a8605a', .4, .7, .5, under='#a8a49a'), 20)
        else:
            g.box(x - .05, x + W + .05, d - .85, d + .85, 0, .014, metal('#8a8a90', .45, .5, .6))
            g.box(x + .01, x + W - .01, d - .70, d + .70, .014, .017, metal('#7a7a82', .5, .6, .7))


def paving(K, x0, x1, fade=150, y0=208, y1=402, c='#a4988e', side=1, seed=3):
    """old slabs lying on the boards: whole from x0 on, more and more of them missing over the last `fade` units before x1, so the city turns into the pier.
    side=-1: they give way on the left. Lay deck() under all of it first"""
    r, (a, b) = random.Random(seed), _span(K, x0, x1)
    ms = [stone(hexmix(c, q, .16), .85, .35, .2, bump=.2) for q in ('#6a6478', '#d8c8b0', '#8a7a78', '#a09888')]
    w, dp, f = 38 / 28, 3.3, fade / 28
    with grab() as o:
        g = G('paving flat')
        for j in range(int((D(y0) - D(y1)) / dp) + 1):
            x = a + (j % 2) * w * .5 - w
            while x < b:
                t = ((b - x - w) if side > 0 else (x - a)) / f
                far = D(y0) - j * dp
                if r.random() < t * 1.25 + .05 and x > a - w and x + w < b + w * .6:
                    q = r.uniform(-.03, .03) * (1 if t < 1 else .2)
                    g.poly([(x + .02, far - dp + .06 + q, .014), (x + w - .02, far - dp + .06 - q, .014), (x + w - .02, far - .06 - q, .014), (x + .02, far - .06 + q, .014)], ms[r.randrange(4)])
                x += w
        g.build()
    return o


def sand_mat(c='#d8b080'):
    """dry blown sand"""
    s = Sh('sand')
    p, base = s.xyz(s.pos()), lin(c)
    n = s.noise(s.vec(s.mul(p[0], .7), s.mul(p[1], .4)), 1., 4, .55)
    f = s.noise(s.pos(), 60., 2, .7)
    col = s.mix(s.smooth(n, .3, .7), _k(base, .84), _k(base, 1.10))
    col = s.mix(.18, col, s.times(col, s.mix(f, (.4,) * 3, (1.6,) * 3)))
    return s.pbr(col, .95, normal=s.bump(s.noise(s.vec(s.mul(p[0], 2.2), s.mul(p[1], 5.)), 1., 3, .5), .3, .02))


sand_mat = cached(sand_mat)


def dune(K, x, y=218, w=2.2, h=.30, dp=1.3, lean=0., c='#d8b080', seed=0):
    """sand the wind has left in a corner: x = middle, y = front foot (218 at the wall line, any line for a flat drift of h .03 to .05), w, h, dp metres; lean -1..1 = the side it is heaped against"""
    r = random.Random(seed + int(x))
    p = [r.uniform(0, 6.28) for _ in range(4)]
    d0 = D(y)

    def f(u, v):
        a = u * 2 - 1 - lean * .5 * math.sin(math.pi * u)
        ed = 1 + .16 * math.sin(u * 9 + p[0]) + .10 * math.sin(u * 17 + p[1])
        rise = max(0., 1 - abs(a) ** 2.2) * math.sin(math.pi * min(1., v * .62 + .0)) ** 1.1
        return (X(x) + (u - .5) * w, d0 + dp * v - dp * .16 * ed * (1 - v) * math.sin(math.pi * u), -.012 + h * rise * (1 + .10 * math.sin(u * 13 + v * 6 + p[2])))
    with grab() as o:
        g = G('dune noink')
        g.sheet(f, 22, 8, sand_mat(c))
        g.build()
    return o


# ================================================================================================= rail
def rail_posts(x0, x1, step=STRING):
    """the screen x of every post of rail(K, x0, x1, step): where gloves, padlocks and gulls go"""
    n = max(1, round((x1 - x0) / step))
    return [x0 + (x1 - x0) * i / n for i in range(n + 1)]


def _post(g, x, d, m, h=1.12, spike=True):
    g.box(x - .085, x + .085, d - .085, d + .085, 0, .10, m)
    g.lathe([(.062, 0), (.050, .05), (.036, .12), (.034, h - .28), (.052, h - .24), (.036, h - .20), (.036, h - .08), (.058, h - .05), (.058, h - .02), (.03, h)], x, d, .10, m, 8)
    if spike:
        g.lathe([(.022, 0), (.040, .05), (.026, .11), (0, .19)], x, d, h + .09, m, 7)


def _panel(g, a, b, d, m, gold):
    """one cast panel between two posts: running waves above, bars below, a lamp in a ring in the middle"""
    c, zb, zw, zt = (a + b) / 2, .20, .86, 1.09
    g.tube([(a, d, zt), (b, d, zt)], .032, m, 6)
    for z in (zb, zw):
        g.tube([(a, d, z), (b, d, z)], .017, m, 4)
    n = max(3, round((b - a) / .30))
    L, H = (b - a) / n, zt - zw - .05
    for i in range(n):
        g.tube([(a + L * (i + p), d, zw + .02 + H * q) for p, q in ((-.02, .02), (.28, .16), (.52, .52), (.66, .84), (.84, .92), (.96, .74), (.90, .52), (.78, .54))], [.018, .017, .016, .015, .013, .012, .010, .008], m, 4)
    k = max(4, round((b - a) / .215))
    for i in range(1, k):
        x = a + (b - a) * i / k
        if abs(x - c) > .27:
            g.tube([(x, d, zb), (x, d, zw)], .0125, m, 4, False)
    zc = (zb + zw) / 2
    g.ring(c, d - .02, zc, .235, .272, d - .02, d + .02, m, 20)
    g.tube([(c, d, zb), (c, d, zc - .24)], .0125, m, 4, False)
    g.tube([(c, d, zc + .24), (c, d, zw)], .0125, m, 4, False)
    f = d - .03
    g.slab([(c - .055, zc - .11), (c + .055, zc - .11), (c + .085, zc + .06), (c - .085, zc + .06)], f, f + .03, gold)
    g.slab([(c - .11, zc + .068), (c + .11, zc + .068), (c + .02, zc + .15), (c - .02, zc + .15)], f, f + .03, m)
    g.slab([(c - .075, zc - .15), (c + .075, zc - .15), (c + .055, zc - .118), (c - .055, zc - .118)], f, f + .03, m)
    for sd in (-1, 1):
        for q in (-.35, 0., .35):
            g.tube([(c + sd * .125, d, zc - .02 + q * .16), (c + sd * .215, d, zc - .02 + q * .44)], .009, gold, 4)


def _lash(g, x, d, z, r=.06):
    """a few turns of rope"""
    for i in range(3):
        g.lathe([(r, 0), (r + .014, .012), (r, .024)], x, d, z + i * .026, wt.manila('#c8b088'), 8)


def _mended(g, a, b, d, kind, m):
    """what fills a gap in the rail"""
    c, w = (a + b) / 2, b - a
    if kind == 'oar':                                            # two oars crossed where the panel used to be
        for sd, col in ((1, '#c85a44'), (-1, '#e4d8c0')):
            p, q = Vector((a if sd > 0 else b, d - .03 * sd, 1.02)), Vector((b if sd > 0 else a, d - .03 * sd, .16))
            g.tube([tuple(p), tuple(p.lerp(q, .72))], .024, wood('#b08a5c', along='x'), 6)
            u, v = p.lerp(q, .70), p.lerp(q, 1.02)
            n = Vector((-(q - p).z, 0, (q - p).x)).normalized() * .085
            g.slab([tuple((u - n * .3).xz), tuple((v - n).xz), tuple((v + n).xz), tuple((u + n * .3).xz)][::1 if sd > 0 else -1], d - .05 * sd - .012, d - .05 * sd + .012, paint(col, .5, .5, .4))
        g.tube([(a, d, 1.09), (b, d, 1.09)], .032, m, 6)
        _lash(g, a, d, .98)
        _lash(g, b, d, .98)
        _lash(g, c, d, .56, .05)
    elif kind == 'bed':                                          # the foot of somebody's brass bed
        bm, h = metal('#b89040', .35, .3, .4), .98
        for sd in (-1, 1):
            g.tube([(c + sd * w * .42, d - .02, .02), (c + sd * w * .42, d - .02, h)], .030, bm, 8)
            g.ball(c + sd * w * .42, d - .02, h + .05, .052, bm, 9)
        g.tube([(c - w * .42 + w * .84 * i / 12, d - .02, h - .22 + .28 * math.sin(math.pi * i / 12)) for i in range(13)], .022, bm, 7)
        g.tube([(c - w * .42, d - .02, .26), (c + w * .42, d - .02, .26)], .020, bm, 7)
        for i in range(1, 8):
            g.tube([(c - w * .42 + w * .84 * i / 8, d - .02, .26), (c - w * .42 + w * .84 * i / 8, d - .02, h - .22 + .28 * math.sin(math.pi * i / 8))], .011, bm, 5, False)
            g.ball(c - w * .42 + w * .84 * i / 8, d - .02, .60, .026, bm, 7)
        for x in (a, b):
            _lash(g, x, d, .80)
            g.tube([(x, d, .84), (c + (w * .42 if x > c else -w * .42), d - .02, .84)], .016, wt.manila('#c8b088'), 5)
    elif kind == 'ladder':                                       # a wooden ladder on its side
        q = wood('#b8946a', along='x')
        for z in (.36, .84):
            g.box(a - .10, b + .12, d - .075, d - .035, z, z + .075, q)
        for i in range(8):
            x = a + .08 + (w - .16) * i / 7
            g.tube([(x, d - .055, .42), (x, d - .055, .86)], .017, wood('#a8845a', along='z'), 6)
        g.tube([(a, d, 1.09), (b, d, 1.09)], .032, m, 6)
        for x in (a, b):
            _lash(g, x, d, .34)
            _lash(g, x, d, .84)
    elif kind == 'trays':                                        # three baking trays and a grill wired together
        t = metal('#a8a8ac', .35, .4, .4)
        g.tube([(a, d, 1.09), (b, d, 1.09)], .032, m, 6)
        g.tube([(a, d, .20), (b, d, .20)], .017, m, 4)
        for i, h in enumerate((.60, .66, .56)):
            x0, x1 = a + .06 + (w - .12) * i / 3 + .02, a + .06 + (w - .12) * (i + 1) / 3 - .02
            if i == 1:
                for j in range(9):
                    xx = x0 + (x1 - x0) * j / 8
                    g.tube([(xx, d - .02, .26), (xx, d - .02, .26 + h)], .009, t, 4, False)
                for z in (.26, .26 + h):
                    g.tube([(x0, d - .02, z), (x1, d - .02, z)], .013, t, 4)
            else:
                g.box(x0, x1, d - .04, d - .02, .26, .26 + h, t)
                g.box(x0 + .04, x1 - .04, d - .046, d - .04, .30, .22 + h, metal('#7a6a64', .5, .7, .7))
            for xx in (x0 + .05, x1 - .05):
                g.tube([(xx, d - .03, .24 + h), (xx, d - .01, 1.08)], .007, steel(), 4)


def rail(K, x0, x1, y=213, step=STRING, mends='auto', c='#4d8480', ends=True, gaps=()):
    """iron railing at the wall line (foot y, top 30 u above): cast panels of waves and a gilt lamp in a ring, spikes on the posts, rust; the sea shows through.
    mends: 'auto' (about one panel in five) or {panel number: kind}, kind = oar, bed, ladder, trays, none; gaps = panel numbers left out"""
    xs, d, m = rail_posts(x0, x1, step), D(y), _iron(c)
    n = len(xs) - 1
    if mends == 'auto':
        r = random.Random(int(x0 * 3 + x1))
        kinds = ['oar', 'bed', 'ladder', 'trays']
        r.shuffle(kinds)
        mends = {2 + i * 5 + r.randrange(2): kinds[i % 4] for i in range((n + 2) // 5)}
    mends = mends or {}
    w = X(xs[1]) - X(xs[0])
    with grab() as o:
        g = G('rail panel')
        _panel(g, 0, w, d, m, paint(GOLD, .35, .5, .4, under='#6a4a38', metal=.3))
        at = [(X(xs[i]), 0, 0) for i in range(n) if i not in mends and i not in gaps]
        if at:
            g.build(at)
        g = G('rail posts')
        for i, x in enumerate(xs):
            if (ends or 0 < i < n) and not (i in gaps and i - 1 in gaps):
                _post(g, X(x), d, m)
        g.build()
        for i, kind in mends.items():
            if i < n and kind != 'none':
                g = G('rail mended')
                _mended(g, X(xs[i]), X(xs[i + 1]), d, kind, m)
                g.build()
    return o


def glove(g, x, d, z, c='#c8503c', s=1., left=False, mitten=False):
    """a lost glove stuck on a spike, fingers up, about 8 units tall; z = where its cuff ends"""
    m, f, t = cloth(c), -1 if left else 1, s * 1.15
    g.lathe([(.040 * t, 0), (.052 * t, .02), (.044 * t, .07)], x, d, z, cloth(shade(c, -.25)), 9)
    g.lathe([(.044 * t, .06), (.062 * t, .10), (.060 * t, .16), (.030 * t, .19)], x, d, z, m, 9)
    if mitten:
        g.lathe([(.058 * t, .14), (.060 * t, .21), (.040 * t, .28), (0, .30)], x, d, z, m, 9)
    else:
        for i, (a, h) in enumerate(((-.042, .25), (-.014, .29), (.015, .285), (.042, .25))):
            g.tube([(x + a * t, d, z + .15 * t), (x + a * 1.5 * t, d - .01 * i, z + h * t)], .0155 * t, m, 6)
    g.tube([(x - f * .05 * t, d, z + .10 * t), (x - f * .095 * t, d - .01, z + .15 * t), (x - f * .10 * t, d - .01, z + .20 * t)], .017 * t, m, 6)


GLOVES = ['#c8483c', '#3a6aa0', '#e8c04a', '#6a4a34', '#e8e0d0', '#3f8a6a', '#d87a9a', '#4a4658', '#e07a34']


def gloves(K, xs, y=213, seed=0):
    """single gloves on the spikes of the rail at these screen x (see rail_posts): nine of them for bw_steps, one for every winter"""
    with grab() as o:
        g = G('gloves')
        for i, x in enumerate(xs):
            glove(g, X(x), D(y), 1.20, GLOVES[(i + seed) % 9], 1.1, i % 3 == 1, i % 4 == 2)
        g.build()
    return o


# ================================================================================================= lamps
def lamp(K, x, y=213, h=3.4, lit=False, arms=True, power=70, c=AMBER, name=None, glow=True, **gate):
    """lamp standard: cast post with a wave round its foot, one big globe under a tin crown, two hooks for lamp_string at screen line hook_y(y, h). name: a loose contact"""
    d, m, X_ = D(y), _iron('#3f6e72'), X(x)
    cr = paint(CREAM, .5, .5, .5, under='#8a4a30')
    with grab() as o:
        g = G('lamp standard')
        g.lathe([(.23, 0), (.23, .10), (.17, .14), (.15, .30), (.19, .36), (.12, .46), (.075, .62), (.060, .70)], X_, d, 0, m, 8, smooth=False)
        g.lathe([(.055, .70), (.048, h - .75), (.075, h - .72), (.075, h - .66), (.045, h - .62), (.04, h - .42), (.10, h - .36), (.12, h - .30)], X_, d, 0, m, 10)
        g.lathe([(.066, 0), (.066, .05)], X_, d, 1.1, cr, 10)
        g.lathe([(.062, 0), (.062, .05)], X_, d, 1.9, cr, 10)
        if arms:
            for sd in (-1, 1):
                g.tube([(X_ + sd * p, d, h - .70 + q) for p, q in ((.04, -.16), (.20, -.12), (.32, .02), (.30, .16), (.20, .17), (.19, .08))], [.022, .02, .018, .016, .013, .01], m, 6)
        g.lathe([(.17, .20), (.10, .30), (.04, .36), (.05, .41), (0, .47)], X_, d, h - .22, m, 12)
        for i in range(8):
            t = math.pi * i / 4
            g.ball(X_ + .17 * math.cos(t), d + .17 * math.sin(t), h - .01, .024, cr, 6)
        g.build()
    with grab() as q:
        g = G('lamp globe')
        g.ball(X_, d, h - .14, .19, emit('#ffd08a', 6, 1.9) if lit else flat('#c9c4bc', .2, .6), 16)
        g.build()
        if lit and power:
            light('POINT', (X_, d - .5, h - .35), power, c, .3)
    if lit:
        if glow:
            K.glow(x, SY(h - .2, d), 46, c, .16, **gate)
        if name:
            K.flicker(name, (x - 70, x + 70, SY(h, d) - 10, 290), q, 'buzz', every=[5., 14.])
    return o + q


def hook_y(y=213, h=3.4):
    """screen line where the hooks of lamp(K, x, y, h) sit"""
    return SY(h - .52, D(y))


def lamp_string(K, x0, x1, y=None, sag=9, n=None, lit=False, colors=None, d=None, power=46, lamps=1, r=.052, chase=None, glow=True, **gate):
    """string of bulbs from (x0, y) to (x1, y), hanging `sag` units through; returns its objects. lit: it burns and one or two real lamps warm its planks and its
    piece of rail; dark: glass bulbs. n = number of bulbs (None = one per 8 u); colors = several in turn (FAIR); chase='name': the light runs (3 regions).
    **gate (requires='a4_lamp3') goes to its glow"""
    d = D(213) - .02 if d is None else d
    y = hook_y() if y is None else y
    n = n or max(3, round((x1 - x0) / 8))
    cols = colors or (AMBER, WHITE)
    at = lambda t: (X(x0 + (x1 - x0) * t), d, Z(y + sag * 4 * t * (1 - t), d))
    sets = [[], [], []] if chase and lit else [[]]
    with grab() as o:
        g = G('string noink')
        g.tube([at(i / 14) for i in range(15)], .009, flat(INK_), 4)
        for i in range(n):
            p = at((i + .5) / n)
            g.lathe([(.022, 0), (.024, -.06)], p[0], p[1], p[2], flat('#2a2630'), 6)
        g.build()
        for k in range(len(sets)):
            with grab() as q:
                g = G('string bulbs')
                for i in range(k, n, len(sets)):
                    p = at((i + .5) / n)
                    g.lathe([(r * .4, -.05), (r * .85, -.05 - r * .9), (r, -.05 - r * 1.6), (r * .7, -.05 - r * 2.3), (0, -.05 - r * 2.6)], p[0], p[1], p[2], _bulbmat(cols[i % len(cols)], lit), 8)
                g.build()
            sets[k] = q
        if lit and power:
            for i in range(lamps):
                p = at((i + .5) / lamps)
                light('POINT', (p[0], d - .55, p[2] - .35), power / lamps, hexmix(cols[0], WHITE, .4), .35)
    if chase and lit:
        for k, q in enumerate(sets):
            K.flicker(f'{chase}_{k}', geo.bounds(q, 4), q, 'chase', step=k, steps=3, period=.75)
    if lit and glow:
        K.glow((x0 + x1) / 2, y + sag + 20, max(34, (x1 - x0) * .6), hexmix(AMBER, WHITE, .3), .15, **gate)
    return o


def string_x(n):
    """bw_wheel's twelve strings along the rail: (x0, x1) of string n = 1..12, which hangs over the 63 u that end at x 1880 - 63.3 n"""
    return 1880 - STRING * (n + 1), 1880 - STRING * n


# ================================================================================================= sheets
def _dusk(K):
    """light of the sheets: the last sun, low from the left"""
    rig.sky('#6a72c0', '#f0b8a0', '#6a5470', .62)
    geo.sun((.80, .42, -.34), 3.6, '#ffb878', 1.6)


def _night(K):
    """light of the sheets: a violet night in which the bulbs do the work"""
    rig.sky('#28306e', '#4a4478', '#1c1a34', .42)
    geo.sun((-.3, .55, -.8), .35, '#8a9ae8', 3.)


DUSK = dict(wt.EVENING, exposure=1.04)
NIGHT = dict(wt.EVENING, exposure=1.10, white=5.2, bloom=.8, lift='#0a0a1e', gain='#fff4e6', shadow_tint='#2a3a80', light_tint='#ffc888')


def _back(K, night=False):
    """a simple sky and sea for the sheets"""
    wt._sky(K, *(('#141a48', '#4a3f74') if night else ('#5a62b4', '#ffb888')), -30, 150)
    wt.surface(K, 0, K.W, 150, 222, 'night' if night else 'evening', z=-3.2, live=False, path=None if night else (90, 26))


def sheet_rail(K):
    _back(K)
    deck(K, holes=[(470, 300, 2)], mends=[(120, 262, 'new'), (250, 318, 'tray'), (560, 244, 'lid'), (380, 236, 'door')])
    paving(K, 0, 190, 120)
    xs = rail_posts(4, 637)
    rail(K, 4, 637, mends={2: 'oar', 4: 'bed', 7: 'ladder', 9: 'trays'})
    gloves(K, xs[1:10])
    dune(K, 70, 218, 2.6, .34, lean=-.6)
    dune(K, 330, 262, 3.4, .05, 2.0)
    for x in (xs[1], xs[4], xs[7]):
        lamp(K, x)
    for i in (1, 4):
        lamp_string(K, xs[i], xs[i + 3], sag=16, colors=FAIR)
    person('townb', X(420), D(236), 0, 'idle', 1)


def sheet_rail_night(K):
    _back(K, True)
    deck(K, wet=.8)
    xs = rail_posts(4, 637)
    rail(K, 4, 637)
    for i, x in enumerate(xs[1::2]):
        lamp(K, x, lit=i < 3, power=60)
    for i in range(1, 9):
        lamp_string(K, xs[i], xs[i + 1], lit=i < 6, colors=FAIR if i == 5 else None)
    person('townc', X(250), D(250), 0, 'idle', 1)


for _f, _l, _k_ in ((sheet_rail, _dusk, DUSK), (sheet_rail_night, _night, NIGHT)):
    _f.light, _f.look = _l, _k_
