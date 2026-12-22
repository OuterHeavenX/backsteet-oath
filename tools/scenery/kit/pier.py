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
from mathutils import Matrix, Vector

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
        rough = s.mixf(pud, .62, .17)
    nrm = s.bump(s.sub(s.mul(grain, .06 if wet else .25), s.mul(ln, .15 if wet else 1.)), .35, .010)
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
    x0, W, d = X(round(u / w) * w), w / 28, D(y)
    for i in range(n):
        lo, hi = d - r.uniform(.9, 1.5), d + r.uniform(.8, 1.6)
        a, k = x0 + i * W - .5 / 28 + .016, 6
        b = a + W - .032
        near = [(a + (b - a) * j / k, lo + (r.uniform(.25, .7) if j % 2 else r.uniform(-.1, .1))) for j in range(k + 1)]
        far = [(a + (b - a) * j / k, hi - (r.uniform(.25, .8) if j % 2 else r.uniform(0, .15))) for j in range(k + 1)]
        for j in range(k):
            q = [near[j], near[j + 1], far[j + 1], far[j]]
            g.poly([(*v, .004) for v in q], flat('#15121c', .9))
            e = [far[j], far[j + 1], (far[j + 1][0], far[j + 1][1] - .22), (far[j][0], far[j][1] - .22)]
            g.poly([(*v, .007) for v in e][::-1], flat('#5a4644', .9))
        g.poly([(a + .06, d + .02, .008), (b - .05, d - .06, .008), (b - .08, d + .02, .008), (a + .05, d + .10, .008)], flat('#4a6a80', .2))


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
    p = [r.uniform(0, 6.28) for _ in range(5)]
    d0 = D(y)

    def f(u, v):
        t = 2 * math.pi * u
        ed = 1 + .13 * math.sin(2 * t + p[0]) + .10 * math.sin(3 * t + p[1]) + .06 * math.sin(5 * t + p[2])
        q = v * ed
        px, py = q * math.cos(t), q * math.sin(t)
        rise = max(0., 1 - v ** 1.7) * (1 + .12 * math.sin(px * 7 + py * 3 + p[3]))
        return (X(x) + w / 2 * (px + lean * .55 * (1 - v)), d0 + dp * (.5 + .5 * py), -.012 + h * rise)
    with grab() as o:
        g = G('dune noink')
        g.sheet(f, 36, 8, sand_mat(c))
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
def lamp(K, x, y=213, h=3.4, lit=False, arms=True, power=110, c=AMBER, name=None, glow=True, **gate):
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
            light('POINT', (X_, d - .6, h - .6), power, c, .3).visible_glossy = False
    if lit:
        if glow:
            K.glow(x, SY(h - .2, d), 46, c, .16, **gate)
        if name:
            K.flicker(name, (x - 70, x + 70, SY(h, d) - 10, 290), q, 'buzz', every=[5., 14.])
    return o + q


def hook_pole(K, x, y=213, h=3.4):
    """thin iron pole with a swan neck behind a rail post: holds the end of a lamp_string where no lamp stands"""
    d, m = D(y) + .09, _iron('#3f6e72')
    with grab() as o:
        g = G('hook pole')
        t = h - .52
        g.tube([(X(x), d, 0), (X(x), d, t + .02), (X(x) - .05, d, t + .12), (X(x) - .14, d, t + .10), (X(x) - .13, d, t + .02)], [.028, .022, .018, .014, .010], m, 6)
        g.lathe([(.045, 0), (.045, .05)], X(x), d, .95, m, 7)
        g.build()
    return o


def hook_y(y=213, h=3.4):
    """screen line where the hooks of lamp(K, x, y, h) sit"""
    return SY(h - .52, D(y))


def lamp_string(K, x0, x1, y=None, sag=9, n=None, lit=False, colors=None, d=None, power=95, lamps=1, r=.052, chase=None, glow=True, **gate):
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
                light('POINT', (p[0], d - .75, p[2] - .75), power / lamps, hexmix(cols[0], WHITE, .3), .3).visible_glossy = False
    if chase and lit:
        for k, q in enumerate(sets):
            K.flicker(f'{chase}_{k}', geo.bounds(q, 4), q, 'chase', step=k, steps=3, period=.75)
    if lit and glow:
        K.glow((x0 + x1) / 2, y + sag + 20, max(34, (x1 - x0) * .6), hexmix(AMBER, WHITE, .3), .15, **gate)
    return o


def string_x(n):
    """bw_wheel's twelve strings along the rail: (x0, x1) of string n = 1..12, which hangs over the 63 u that end at x 1880 - 63.3 n"""
    return 1880 - STRING * (n + 1), 1880 - STRING * n


# ================================================================================================= the entrance
def _baluster(g, x, d, z, h, m):
    g.lathe([(.085, 0), (.085, .05), (.045, .08), (.05, .14), (.088, .26), (.078, .36), (.040, .52), (.036, h - .15), (.06, h - .12), (.06, h - .08), (.085, h - .05), (.085, h)], x, d, z, m, 9)


def urn(g, x, d, z, plant=None, h=.62, m=None):
    """white plaster urn on a pier of the balustrade; plant = None, grass (sea grass has moved in), flowers, dead, or gull"""
    m, k = m or _plaster(), h / .62
    g.box(x - .15 * k, x + .15 * k, d - .15 * k, d + .15 * k, z, z + .06 * k, m)
    g.lathe([(.12 * k, .06 * k), (.05 * k, .12 * k), (.05 * k, .16 * k), (.16 * k, .24 * k), (.20 * k, .36 * k), (.17 * k, .46 * k), (.24 * k, .56 * k), (.24 * k, .60 * k), (.19 * k, .60 * k), (.17 * k, .54 * k), (0, .54 * k)], x, d, z, m, 14)
    for sd in (-1, 1):
        g.tube([(x + sd * p * k, d, z + q * k) for p, q in ((.19, .32), (.28, .36), (.30, .46), (.22, .50))], .018 * k, m, 6)
    if plant == 'grass':
        for i in range(15):
            t, q = i * 2.4, .06 + .01 * (i % 7)
            g.tube([(x + q * math.cos(t), d + q * math.sin(t), z + .54 * k), (x + q * 1.5 * math.cos(t) + .03, d + q * math.sin(t), z + (.80 + .02 * (i % 5)) * k), (x + (q * 2.2 * math.cos(t) + .12) * k, d + q * math.sin(t), z + (.92 + .03 * (i % 4)) * k)], [.012, .010, .003], leaf('#8a9a5a', '#b8b070'), 4)
    elif plant == 'flowers':
        g.leaves(x, d, z + .52 * k, .20 * k, .22 * k, leaf(), 34, .08)
        for i in range(9):
            t = i * 2.4
            g.ball(x + .17 * k * math.cos(t), d - .02 + .15 * k * math.sin(t), z + (.70 + .05 * (i % 3)) * k, .036, flat(('#e85a6a', '#f4c040', '#f0e8e0')[i % 3]), 6)
    elif plant == 'dead':
        for i in range(6):
            t = i * 1.9
            g.tube([(x, d, z + .52 * k), (x + .10 * math.cos(t), d, z + .72 * k), (x + .20 * math.cos(t), d + .05 * math.sin(t), z + (.80 + .03 * i) * k)], .008, wood('#6a5444'), 4)
    elif plant == 'gull':
        wt.gull(g, x, d, z + .60 * k, pose='look')


def balustrade(K, x0, x1, y=217, bay=62, urns=('grass', None, 'gull', 'dead'), h=.98, broken=(), c='#ece4d6'):
    """white plaster balustrade, weathered, with a pier every `bay` units and an urn on each: urns = what grows in them in turn (see urn), 'none' = no urn there;
    broken = numbers of bays where balusters are missing (a jam jar and a broom handle stand in)"""
    m, dm, d = _plaster(c), _plaster(shade(c, -.10)), D(y) + .17
    n = max(1, round((x1 - x0) / bay))
    with grab() as o:
        g = G('balustrade')
        g.box(X(x0), X(x1), d - .17, d + .17, 0, .12, dm)
        g.box(X(x0), X(x1), d - .125, d + .125, .12, .18, m)
        g.box(X(x0), X(x1), d - .12, d + .12, h - .16, h - .10, m)
        g.box(X(x0), X(x1), d - .16, d + .16, h - .10, h, m)
        for i in range(n + 1):
            x = X(x0 + (x1 - x0) * i / n)
            g.box(x - .20, x + .20, d - .205, d + .205, 0, .16, dm)
            g.box(x - .165, x + .165, d - .175, d + .175, .16, h - .08, m)
            g.box(x - .11, x + .11, d - .19, d - .172, .26, h - .24, dm)
            g.box(x - .21, x + .21, d - .215, d + .215, h - .08, h + .035, m)
            p = urns[i % len(urns)] if urns else 'none'
            if p != 'none':
                urn(g, x, d, h + .035, p, m=m)
            if i < n:
                a, b = x + .165, X(x0 + (x1 - x0) * (i + 1) / n) - .165
                k = max(2, round((b - a) / .235))
                for j in range(k):
                    q = a + (b - a) * (j + .5) / k
                    if i in broken and j in (2, 3, 5):
                        if j == 2:
                            g.tube([(q - .03, d, .18), (q + .05, d, h - .16)], .016, wood('#c8a068', along='z'), 6)
                        elif j == 3:
                            g.lathe([(.055, 0), (.06, .02), (.06, .13), (.045, .15), (.05, .17)], q, d, .18, glass('#b8d8d0', .3, dirt=.3), 10)
                            g.ball(q, d, .39, .035, flat('#e8c040'), 7)
                            g.tube([(q, d, .2), (q, d, .38)], .007, leaf(), 4)
                    else:
                        _baluster(g, q, d, .18, h - .34, m)
        g.build()
    return o


def steps(K, x0, x1, n=3, y=218, rise=.14, run=.36, c='#b4a89c', sand=True, cheeks=True):
    """broad low steps that go up from the front foot y into the picture (to a higher landing at height n * rise); sand = small dunes in their corners"""
    m, d = [stone(hexmix(c, q, .10), .85, .5, .3) for q in ('#6a6078', '#e0d0b8', c)], D(y)
    a, b = X(x0), X(x1)
    with grab() as o:
        g = G('steps')
        for i in range(n):
            g.box(a, b, d + run * i, d + run * (i + 1) + .02, 0 if i == 0 else rise * i - .02, rise * (i + 1), m[i % 3])
            g.box(a, b, d + run * i - .025, d + run * i, rise * (i + 1) - .045, rise * (i + 1) - .003, m[(i + 1) % 3])
        if cheeks:
            for x in (a - .30, b):
                g.box(x, x + .30, d - .03, d + run * n + .1, 0, rise * n + .22, _plaster())
                g.box(x - .03, x + .33, d - .06, d + run * n + .1, rise * n + .22, rise * n + .29, _plaster('#f0e8da'))
        g.build()
    if sand:
        o += dune(K, x0 + 12, y, 1.1, .16, .7, -.5) + dune(K, x1 - 9, y, .8, .12, .6, .5)
    return o


def beach_stair(K, x, w=58, y=217, sign='TO THE BEACH', sign_y=138, c='#a49a90'):
    """head of the stair that goes down to the sand: worn wet treads that sink away from us (y 200 to 216), stone cheeks, a rope rail that dips out of sight, a sign on a bent pipe (door `beach` of bw_steps)"""
    a, b, d, m = X(x - w / 2), X(x + w / 2), D(y), stone(c, .55, .7, .3)
    with grab() as o:
        g = G('beach stair')
        y0, n = y - 1., 6                                        # six wet treads going down and away, drawn as steps of 2.6 units: the true ones could not be seen from above
        for i in range(n):
            ya, yb, q, z = y0 - 2.6 * i, y0 - 2.6 * (i + 1), .05 * i, .062 + .002 * i
            t = stone(shade(c, .16 - .15 * i), max(.22, .6 - i * .09), .4, .3)
            g.quadz(a, b, D(ya, z), D(yb, z), z, flat('#2c2436', .8))
            g.quadz(a + q, b - q, D(ya - .9, z), D(yb, z), z + .002, t)
        for x_ in (a - .16, b + .16):
            g.box(x_ - .16, x_ + .16, d - .02, d + .34, 0, 1.02, m)
            g.box(x_ - .20, x_ + .20, d - .06, d + .38, 1.02, 1.10, m)
            g.lathe([(.10, 0), (.15, .10), (.15, .20), (.08, .28), (0, .30)], x_, d + .16, 1.10, m, 12)
            e = .10 if x_ < X(x) else -.10
            g.tube([(x_ + e, d + .20, .94), (x_ + e * 1.6, d + .9, .56), (x_ + e * 2.2, d + 1.6, .30), (x_ + e * 2.8, d + 2.1, .06)], .030, wt.manila(), 7)
        z, q = Z(sign_y, d), b + .16
        g.tube([(q, d + .17, 1.3), (q, d + .17, z + .30), (q - .1, d + .17, z + .42), (q - .45, d + .17, z + .44), (a + .15, d + .17, z + .40)], .028, _iron(), 7)
        for u in (x - 18, x + 18):
            g.tube([(X(u), d + .17, z + .20), (X(u), d + .17, z + .43)], .008, steel(), 4)
        g.box(X(x - 27), X(x + 27), d + .15, d + .185, z - .22, z + .22, wood('#8a6a50', along='x'))
        g.build()
        _at(placard((sign,), 330, 80, '#e9dfca', '#2f5a6a', font_='BowlbyOne-Regular.ttf', pad=.07), x, sign_y, 52, 11, d + .14, .012)
    return o


@art2d.cached
def flag_art(kind='pier'):
    """picture of a flag: town (a bell over three waves), pier (a lamp with rays on candy stripes), suit (a striped bathing suit somebody ran up)"""
    from PIL import Image, ImageDraw
    W, H = 300, 200
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if kind == 'town':
        d.rectangle((0, 0, W, H), fill='#2f5488')
        d.rectangle((0, 0, 40, H), fill=CREAM)
        d.pieslice((120, 28, 200, 128), 180, 360, fill=GOLD)
        d.polygon([(120, 76), (200, 76), (214, 116), (106, 116)], fill=GOLD)
        d.ellipse((150, 108, 170, 130), fill=GOLD)
        for i in range(3):
            d.line([(60 + j * 8, 146 + i * 17 + 6 * math.sin(j * .9 + i)) for j in range(28)], fill=CREAM, width=8)
    elif kind == 'pier':
        for i in range(6):
            d.rectangle((i * 50, 0, i * 50 + 50, H), fill='#d8584c' if i % 2 == 0 else CREAM)
        d.ellipse((85, 35, 215, 165), fill='#2f5a66')
        for i in range(12):
            t = i * math.pi / 6
            d.line([(150 + 42 * math.cos(t), 100 + 42 * math.sin(t)), (150 + 58 * math.cos(t), 100 + 58 * math.sin(t))], fill='#f0c050', width=6)
        d.ellipse((120, 66, 180, 126), fill='#ffd870')
        d.rectangle((137, 122, 163, 142), fill=CREAM)
    else:
        for i in range(10):
            d.rectangle((0, i * 20, W, i * 20 + 20), fill='#c8443c' if i % 2 else '#f4ecdc')
        px = [(20, 10), (52, 10), (70, 60), (118, 60), (138, 10), (170, 10), (176, 78), (160, 116), (184, 160), (186, 197), (108, 197), (95, 158), (82, 197), (4, 197), (6, 160), (30, 116), (14, 78)]
        m = Image.new('L', (W, H), 0)
        ImageDraw.Draw(m).polygon([(x * 1.55, y) for x, y in px], fill=255)
        im.putalpha(m)
    return im


def _cloth(path, P, nx=14, nz=6):
    """a picture on a waving sheet: P(u, v) -> (x, y, z), v = 0 below"""
    me = bpy.data.meshes.new('flag')
    vs = [P(i / nx, j / nz) for j in range(nz + 1) for i in range(nx + 1)]
    fs = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(nz) for i in range(nx)]
    me.from_pydata(vs, [], fs)
    uv = me.uv_layers.new(name='uv')
    for f in me.polygons:
        f.use_smooth = True
        for li, vi in zip(f.loop_indices, f.vertices):
            uv.data[li].uv = ((vi % (nx + 1)) / nx, (vi // (nx + 1)) / nz)
    me.materials.append(picture(path, .9))
    return geo.link(bpy.data.objects.new('flag', me))


def flagpole(K, x, flag='pier', y=213, h=5.6, side=1, name=None, w=1.5):
    """white pole with a gilt ball; flag = town, pier, suit (a bathing suit), or None: an empty line that ticks against the pole. name: it waves in the game. h = metres (5.6 ends at y 64)"""
    d, X_, H = D(y), X(x), w / 1.5
    if flag == 'suit':
        w, H = w * .80, w * .86
    with grab() as o:
        g = G('flagpole')
        g.lathe([(.15, 0), (.15, .07), (.09, .11), (.08, .30), (.055, .34)], X_, d, 0, _plaster(), 12)
        g.lathe([(.050, .3), (.030, h)], X_, d, 0, paint('#ece6da', .5, .5, .5), 8)
        g.ball(X_, d, h + .06, .075, metal(GOLD, .3, .1, .2), 10)
        g.box(X_ - .02, X_ + .10, d - .06, d - .03, 1.04, 1.08, steel())
        g.build()
    sets = []
    for f in range(6 if name else 1):
        ph = f * 1.0472
        with grab() as q:
            if flag:
                P = lambda u, v: (X_ + side * (.05 + w * u * (.96 + .02 * math.sin(ph))), d - .05 - .16 * u ** .7 * math.sin(u * 9 - ph), h - .10 - H * (1 - v) - .10 * u + .10 * u ** .6 * math.sin(u * 7.5 - ph + .5))
                _cloth(flag_art(flag), P if side > 0 else (lambda u, v: P(1 - u, v)))
            g = G('halyard noink')
            sw = .05 + (.035 if flag else .10) * (1 + math.sin(ph))
            g.tube([(X_ + .05, d - .04, 1.06), (X_ + sw * 1.4, d - .05, h * .45), (X_ + (.05 if flag else sw), d - .04, h - .12)], .008 if flag else .014, flat('#d8d0c0'), 4)
            if not flag:
                g.box(X_ + sw - .02, X_ + sw + .03, d - .05, d - .03, h * .62, h * .62 + .10, brass())
            g.build()
        sets.append(q)
    wt._frames(K, name, sets, 8, 1)
    return o + [e for q in sets for e in q]


@art2d.cached
def georgie(faded=True):
    """picture: the poster girl of 1928 on a golden horse, COME RIDE WITH GEORGIE, bleached by the sun to pink and blue"""
    from PIL import Image, ImageDraw, ImageFilter
    k, W, H = 2, 260, 390
    im = Image.new('RGBA', (W * k, H * k), '#e8c4b8')
    d = ImageDraw.Draw(im)
    E = lambda x, y, a, b, c: d.ellipse(((x - a) * k, (y - b) * k, (x + a) * k, (y + b) * k), fill=c)
    Q = lambda p, c: d.polygon([(x * k, y * k) for x, y in p], fill=c)
    L = lambda p, c, w: d.line([(x * k, y * k) for x, y in p], fill=c, width=int(w * k), joint='curve')
    for i in range(16):                                          # the sun behind her
        t, u = i * math.pi / 8, (i + .5) * math.pi / 8
        Q([(130, 190), (130 + 300 * math.cos(t), 190 + 300 * math.sin(t)), (130 + 300 * math.cos(u), 190 + 300 * math.sin(u))], '#f2dccb')
    E(130, 190, 92, 92, '#f4b8a4')
    go, dk, pk, bl, sk = '#e6b45e', '#a86a50', '#d8627a', '#5f86b0', '#f4d4bc'
    L([(132, 60), (132, 330)], '#c8a070', 8)                     # the pole
    L([(92, 236), (66, 262), (78, 296)], go, 16)                 # legs of the horse
    L([(106, 240), (112, 280), (92, 304)], go, 15)
    L([(170, 236), (204, 250), (214, 284)], go, 16)
    L([(160, 240), (176, 276), (160, 304)], go, 15)
    E(130, 218, 62, 32, go)
    Q([(160, 222), (182, 150), (206, 144), (222, 166), (240, 184), (232, 200), (208, 190), (192, 224)], go)
    Q([(198, 146), (204, 124), (212, 148)], go)
    E(212, 164, 5, 5, dk)
    for i in range(6):
        E(180 - i * 4, 146 + i * 13, 11, 9, dk)
    L([(70, 208), (44, 214), (36, 250), (22, 262)], dk, 14)
    Q([(100, 188), (156, 188), (150, 216), (106, 216)], pk)
    L([(222, 188), (176, 200), (146, 168)], pk, 5)
    L([(134, 196), (150, 226), (146, 252)], sk, 14)              # the girl
    L([(144, 252), (156, 258)], dk, 12)
    Q([(108, 132), (146, 132), (158, 204), (100, 204)], bl)
    L([(140, 144), (168, 156), (176, 176)], sk, 10)
    L([(112, 146), (84, 120), (76, 92)], sk, 10)
    E(128, 108, 25, 26, sk)
    Q([(100, 104), (106, 78), (130, 72), (154, 82), (156, 106), (142, 92), (116, 92)], '#7a4038')
    L([(104, 104), (92, 128), (94, 150)], '#7a4038', 11)
    E(93, 154, 7, 7, pk)
    E(120, 108, 3, 4, '#4a3040')
    E(137, 108, 3, 4, '#4a3040')
    d.arc((118 * k, 108 * k, 140 * k, 124 * k), 20, 160, fill='#b04a58', width=3 * k)
    for y, h, t, c, s in ((10, 46, 'COME RIDE', pk, 46), (314, 24, 'WITH', bl, 26), (338, 44, 'GEORGIE', pk, 52)):
        d.text((W * k / 2, (y + h / 2) * k), t, fill=c, font=art2d.fit(d, t, 'Rye-Regular.ttf', (W - 24) * k, s * k), anchor='mm')
    d.rectangle((5 * k, 5 * k, (W - 5) * k, (H - 5) * k), outline=bl, width=3 * k)
    if faded:
        im = Image.blend(im, Image.new('RGBA', im.size, '#e6d2d8'), .26)
        s = Image.new('L', im.size, 0)
        q = ImageDraw.Draw(s)
        q.polygon([(W * k, 0), (W * k, 64 * k), ((W - 40) * k, 0)], fill=255)
        im.putalpha(Image.eval(s, lambda v: 255 - v))
    return im


def poster(K, x, y, w=26, d=0., faded=True):
    """the girl on the golden horse, COME RIDE WITH GEORGIE: middle (x, y), w units wide, on a wall at depth d"""
    with grab() as o:
        _at(georgie(faded), x, y, w, w * 1.5, d, .015)
        g = G('poster pins noink')
        for sx, sy in ((-1, -1), (-1, 1), (1, 1)):
            u, v = x + sx * w * .46, y + sy * w * .71
            g.ball(X(u), d - .02, Z(v, d - .02), .016, brass(), 6)
        g.build()
    return o


def ticket_house(K, x=710, y=217, open=False, lit=None, card='BACK IN 5 MINUTES', back=1.5, power=55, name='tickets', glow=True):
    """six-sided ticket house, 180 u wide, copper roof with a gilt horse of a weathercock: window in the middle (x -20 .. +30) with the blind down, the yellowed card,
    a mug on the sill, a plant grown out through the broken pane, the price board, the poster of Georgie on the slanting side. open=True: blind up, lamp on, till on
    the counter; lit = lamp behind the blind; card = None or 'BACK' after the act"""
    lit = open if lit is None else lit
    d, z1 = D(y), 2.95
    A, B, Cc = [(X(x - 88), d + back), (X(x - 52), d), (X(x + 52), d), (X(x + 88), d + back)], None, X(x)
    wall, red, trim = paint('#dcd2b8', .6, .45, .6, under='#8a6a58'), paint('#b04f48', .55, .55, .6, under='#dcd2b8'), paint('#3f7672', .5, .5, .5, under='#8a4a30')
    cop = metal('#5fa08c', .55, .25, .5, m=.5)
    w0, w1, zs, zt = X(x - 21), X(x + 31), 1.02, 2.16
    with grab() as o:
        g = G('ticket house')
        g.holes(A[1][0], A[2][0], .92, z1, [(w0, w1, zs, zt)], d, d + .10, wall)
        g.box(A[1][0], A[2][0], d - .012, d + .10, 0, .92, red)
        for sd, (p, q) in ((-1, (A[0], A[1])), (1, (A[2], A[3]))):
            for za, zb, m in ((0, .92, red), (.92, z1, wall)):
                g.poly([(*p, za), (*q, za), (*q, zb), (*p, zb)], m)
            for i in range(1, 4):                                # the slanting sides are boarded
                e = (p[0] + (q[0] - p[0]) * i / 4, p[1] + (q[1] - p[1]) * i / 4 - .01)
                g.tube([(*e, .08), (*e, .88)], .010, paint('#8a3c3a', .6, .5, .6), 4, False)
        for i in range(1, 9):                                    # tongue and groove below
            e = A[1][0] + (A[2][0] - A[1][0]) * i / 9
            g.box(e - .008, e + .008, d - .022, d - .012, .10, .86, paint('#8a3c3a', .6, .5, .6))
        for p in A:
            g.lathe([(.10, 0), (.10, .12), (.065, .16), (.065, z1 - .16), (.10, z1 - .10), (.10, z1)], p[0], p[1] - .02, 0, trim, 8)
        g.box(A[1][0], A[2][0], d - .045, d - .012, .86, .95, trim)
        g.box(A[1][0], A[2][0], d - .05, d - .012, 0, .10, trim)
        for a, b, c_, e in ((w0 - .07, w1 + .07, zt, zt + .08), (w0 - .07, w0, zs, zt), (w1, w1 + .07, zs, zt)):
            g.box(a, b, d - .04, d + .02, c_, e, trim)
        g.box(w0 - .14, w1 + .14, d - .22, d + .06, zs - .06, zs, wood('#a07a58', along='x'))
        for sd in (w0, w1):
            g.slab([(sd - .02, zs - .26), (sd + .02, zs - .26), (sd + .02, zs - .06), (sd - .02, zs - .06)], d - .16, d - .012, trim)
        # roof: eaves, six copper sheets, a little lantern, a horse in the wind
        ov, rz = .26, 1.35
        E = [(A[0][0] - ov, A[0][1] - .02), (A[1][0] - ov * .55, d - ov), (A[2][0] + ov * .55, d - ov), (A[3][0] + ov, A[3][1] - .02)]
        top = (Cc, d + back)
        for i in range(3):
            p, q = E[i], E[i + 1]
            g.poly([(*p, z1), (*q, z1), (*q, z1 + .10), (*p, z1 + .10)], red)
            for t0, t1, za, zb in ((0, .5, .10, .52), (.5, .80, .52, .98), (.80, .90, .98, 1.25)):
                f = lambda e, t, z: (e[0] + (top[0] - e[0]) * t, e[1] + (top[1] - e[1]) * t, z1 + z)
                g.poly([f(p, t0, za), f(q, t0, za), f(q, t1, zb), f(p, t1, zb)], cop)
                g.tube([f(q, t0, za), f(q, t1, zb)], .022, cop, 5, False)
                if i == 0:
                    g.tube([f(p, t0, za), f(p, t1, zb)], .022, cop, 5, False)
                for s_ in (.33, .66) if i == 1 else (.5,):
                    m_ = lambda t, z: tuple(f(p, t, z)[j] + (f(q, t, z)[j] - f(p, t, z)[j]) * s_ for j in range(3))
                    g.tube([m_(t0, za), m_(t1, zb)], .010, cop, 4, False)
        g.lathe([(.36, 1.20), (.40, 1.26), (.22, 1.42), (.10, 1.70), (.03, 1.95), (.02, 2.45)], top[0], top[1], z1, cop, 12)
        g.ball(top[0], top[1], z1 + 1.98, .07, metal(GOLD, .3, .1, .2), 9)
        gz, gd = z1 + 2.48, top[1]
        gm = metal(GOLD, .35, .15, .2)
        g.slab([(top[0] - .26, gz), (top[0] + .22, gz + .02), (top[0] + .24, gz + .14), (top[0] - .22, gz + .15)], gd - .02, gd + .02, gm)
        for p, q in (((-.24, .02), (-.36, -.12)), ((-.16, .02), (-.20, -.15)), ((.16, .02), (.32, -.08)), ((.20, .04), (.24, -.16)), ((-.24, .12), (-.40, .16))):
            g.tube([(top[0] + p[0], gd, gz + p[1]), (top[0] + q[0], gd, gz + q[1])], .022, gm, 5)
        g.slab([(top[0] + .14, gz + .06), (top[0] + .26, gz + .08), (top[0] + .34, gz + .28), (top[0] + .46, gz + .26), (top[0] + .45, gz + .33), (top[0] + .32, gz + .40), (top[0] + .24, gz + .32)], gd - .022, gd + .022, gm)
        # the inside
        room = roomwall('#c89a6a', '#ffb45c', .9 if lit else .04, .8, 2.4)
        g.box(w0 - .5, w1 + .5, d + 1.15, d + 1.2, .5, z1 - .1, room)
        g.box(w0 - .5, w1 + .5, d + .12, d + 1.15, .5, .98, wood('#6a4a38', along='x'))
        g.box(w0 - .52, w0 - .5, d + .12, d + 1.15, .98, z1 - .1, room)
        g.box(w1 + .5, w1 + .52, d + .12, d + 1.15, .98, z1 - .1, room)
        g.build()
        g = G('ticket shelves')
        for z in (1.62, 1.98):
            g.box(w0 - .4, w1 + .4, d + .98, d + 1.15, z, z + .03, wood('#7a5238', along='x'))
        r = random.Random(7)
        for i in range(17):
            q, z = w0 - .3 + i * .15, (1.65, 2.01)[i % 2]
            if i % 5 == 3:
                g.box(q - .05, q + .06, d + .99, d + 1.12, z, z + .16, flat(('#5f86b0', '#c85a50', '#e8d8b0')[i % 3], .8))
            else:
                g.lathe([(.055, 0), (.055, r.choice((.06, .10, .14)))], q, d + 1.05, z, flat(('#e8707a', '#7ab0c8', '#f0c860', '#efe4cc')[i % 4], .8), 10)
        g.build()
        g = G('window things')
        mid = (w0 + w1) / 2
        for x_ in (w0 + (w1 - w0) / 3, w0 + (w1 - w0) * 2 / 3):
            g.box(x_ - .018, x_ + .018, d + .01, d + .05, zs, zt, trim)
        g.box(w0, w1, d + .01, d + .05, zs + .56, zs + .595, trim)
        if not open:
            bl = cloth('#d8c49a')
            g.sheet(lambda u, v: (w0 + (w1 - w0) * u, d + .075 + .006 * math.sin(v * 30), zs + .10 + (zt - zs - .10) * v), 6, 24, emit('#e8b070', .8, .62) if lit else bl)
            g.tube([(w0, d + .07, zs + .10), (w1, d + .07, zs + .10)], .018, wood('#a07a58'), 6)
            g.tube([(mid + .1, d + .06, zs + .10), (mid + .1, d + .055, zs - .0)], .006, flat(CREAM), 4)
        # the plant has found the broken pane, bottom right
        px = w1 - .24
        pottery(g, px, d + .11, zs, .10, 'bush')
        r = random.Random(4)
        for k in range(5):
            q = [(px, d + .06, zs + .22)]
            sd = (-1, 1, 1, -1, 1)[k]
            for j in range(1, 7):
                q.append((px + sd * (.05 + .07 * j) * (.5 + .22 * k) + .02 * math.sin(j * 2 + k), d - .03 - .03 * j, zs + .22 + .08 * j - .017 * j * j * (1 + .35 * (k % 3))))
            g.tube(q, .008, leaf('#4a7a44', '#5a8a4a'), 4)
            for a in q[2:]:
                g.leaves(a[0], a[1], a[2] - .04, .05, .07, leaf('#4f8a4a', '#7aa858'), 6, .07)
        for a, b, c_ in (((.0, .0), (.14, .05), (.03, .20)), ((.42, .0), (.44, .24), (.30, .02))):
            g.poly([(w1 - .47 + p, d + .03, zs + .10 + q) for p, q in (a, b, c_)], glass('#d8ecf0', .4))
        mx = w0 + .20                                            # a mug with a spoon; the tea has been gone for years
        g.lathe([(.045, 0), (.052, .01), (.052, .12), (.044, .12), (.044, .03), (0, .03)], mx, d - .12, zs, flat('#5a8ab0', .35), 12)
        g.tube([(mx + .05, d - .12, zs + .10), (mx + .09, d - .12, zs + .08), (mx + .05, d - .12, zs + .03)], .010, flat('#5a8ab0', .35), 5)
        g.tube([(mx, d - .11, zs + .05), (mx - .05, d - .11, zs + .19)], .007, chrome(), 4)
        if open:
            g.box(mid - .16, mid + .22, d + .30, d + .62, .98, 1.26, metal('#a8803c', .3, .1, .2))
            g.box(mid - .13, mid + .19, d + .36, d + .60, 1.26, 1.42, metal('#a8803c', .3, .1, .2))
            for i in range(3):
                g.lathe([(.07, 0), (.07, .06)], w0 + .2 + i * .02, d + .5, .98 + i * .062, flat(('#e8707a', '#7ab0c8', '#f0c860')[i], .8), 12)
        g.build()
        bx = X(x - 37)                                           # price board beside the window
        g = G('price board')
        g.box(bx - .43, bx + .43, d - .05, d - .012, 1.10, 2.14, wood('#6a4a38', along='z'))
        g.tube([(bx - .3, d - .03, 2.14), (bx, d - .02, 2.30), (bx + .3, d - .03, 2.14)], .008, wt.manila(), 4)
        g.build()
        card_ = card
        card_and = geo.card(placard(('ADULTS|50c', 'CHILDREN|25c', 'GROWN MEN', 'WHO SHOULD', 'KNOW BETTER|50c'), 240, 300, '#26333c', '#f0e6d0', pad=.07, wear=.3), bx, 1.62, .78, .97, d - .055, .8)
        card_and.name = 'price sharp flat'
        for t, p, q, zc in (('TICKETS', A[1], A[2], 0),):        # the name over the window
            g = G('ticket sign')
            g.box(X(x - 40), X(x + 40), d - .09, d - .012, 2.34, 2.80, trim)
            g.build()
            text(t, X(x), 2.57, .30, paint('#f0d48a', .4, .3, .3), 'Rye-Regular.ttf', d - .10, .015, width=2.45)
        _pane(georgie(True), (A[2][0] + .20, d + back * .16), (A[3][0] - .12, d + back * .91), 1.02, 2.24, .03)
        bill = placard(('NO', 'REFUNDS', 'ON THE SEA'), 150, 190, '#d8a8a0', '#4a3a58', font_='AlfaSlabOne-Regular.ttf', wear=.8)
        _pane(bill, (A[0][0] + .22, d + back * .82), (A[1][0] - .20, d + back * .16), 1.25, 1.95, .03)
        if card_:
            rows = ('BACK IN', '5 MINUTES') if card_ == 'BACK IN 5 MINUTES' else tuple(card_.split('/'))
            geo.card(placard(rows, 220, 96, '#efdca0', '#3a2a34', font_='PermanentMarker-Regular.ttf', border=False, wear=.5, pad=.06), w0 + .74, zs + .74, 1.02, .46, d - .004, .85, rot=-.05, name='card sharp')
    if lit:
        with grab() as q:
            if power:
                light('POINT', (mid, d + .55, 2.1), power, '#ffb860', .15)
                light('POINT', (X(x), d - .7, 2.75), power * .7, '#ffc070', .2).visible_glossy = False
            g = G('eave bulbs')
            pts = []
            for i in range(3):
                pts += _along([(*E[i], z1 - .02), (*E[i + 1], z1 - .02)], .22)
            _bulbs(g, pts, True, (AMBER, WHITE))
            g.build()
        o += q
        if glow:
            K.glow(x + 5, y - 48, 54, '#ffc070', .18)
    else:
        with grab() as q:
            g = G('eave bulbs')
            for i in range(3):
                _bulbs(g, _along([(*E[i], z1 - .02), (*E[i + 1], z1 - .02)], .22), False, (AMBER, WHITE))
            g.build()
        o += q
    return o


# letters made of strokes, so that sockets can follow them: polylines in a box 0..1 x 0..1
STROKES = dict(
    L=[[(0, 1), (0, 0), (1, 0)]], A=[[(0, 0), (0, .62), (.5, 1), (1, .62), (1, 0)], [(0, .38), (1, .38)]], M=[[(0, 0), (0, 1), (.5, .45), (1, 1), (1, 0)]],
    P=[[(0, 0), (0, 1), (.75, 1), (1, .78), (.75, .48), (0, .48)]], I=[[(.5, 0), (.5, 1)]], G=[[(1, .82), (.75, 1), (.25, 1), (0, .78), (0, .22), (.25, 0), (1, 0), (1, .46), (.55, .46)]],
    H=[[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, .5), (1, .5)]], T=[[(0, 1), (1, 1)], [(.5, 1), (.5, 0)]], E=[[(1, 1), (0, 1), (0, 0), (1, 0)], [(0, .52), (.8, .52)]],
    R=[[(0, 0), (0, 1), (.75, 1), (1, .78), (.75, .50), (0, .50)], [(.5, .50), (1, 0)]], W=[[(0, 1), (.2, 0), (.5, .6), (.8, 0), (1, 1)]], O=[[(.25, 0), (0, .22), (0, .78), (.25, 1), (.75, 1), (1, .78), (1, .22), (.75, 0), (.25, 0)]],
    N=[[(0, 0), (0, 1), (1, 0), (1, 1)]], S=[[(1, .84), (.75, 1), (.25, 1), (0, .78), (.25, .52), (.75, .48), (1, .24), (.75, 0), (.25, 0), (0, .16)]], C=[[(1, .82), (.75, 1), (.25, 1), (0, .78), (0, .22), (.25, 0), (.75, 0), (1, .18)]],
    D=[[(0, 0), (0, 1), (.65, 1), (1, .72), (1, .28), (.65, 0), (0, 0)]], F=[[(1, 1), (0, 1), (0, 0)], [(0, .52), (.8, .52)]], K=[[(0, 0), (0, 1)], [(1, 1), (0, .42)], [(.35, .62), (1, 0)]], Y=[[(0, 1), (.5, .5), (1, 1)], [(.5, .5), (.5, 0)]], U=[[(0, 1), (0, .22), (.25, 0), (.75, 0), (1, .22), (1, 1)]])


def bulb_word(t, x0, x1, zc, h, d, lit=False, face='#b8403c', rim='#f0dcae', step=.135, r=.040, cols=(AMBER, WHITE), sw=.17, bow=0.):
    """big letters of sheet metal full of bulb sockets, from x0 to x1 metres, middle height zc, h high, on a wall at depth d; returns (letters, bulbs).
    sw = width of the strokes, bow = how much the word arches (metres). Letters: A C D E F G H I K L M N O P R S T U W Y"""
    adv = {'I': .42, ' ': .55, 'M': 1.16, 'W': 1.2}
    gap, tot = .40, 0.
    for c in t:
        tot += adv.get(c, 1.) + (gap if c != ' ' else 0)
    u, x = (x1 - x0) / (tot - gap), x0
    with grab() as o:
        g, pts = G('bulb letters'), []
        f, e = paint(face, .4, .35, .4, under='#e0c8a0'), paint(rim, .45, .4, .45)
        for c in t:
            w = u * adv.get(c, 1.)
            if c != ' ':
                lift = bow * (1 - ((x + w / 2 - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2)
                s, k = sw / 2, 0
                for line in STROKES[c]:
                    p = [(x + s + (w - sw) * a if c != 'I' else x + w / 2, zc + lift - h / 2 + s + (h - sw) * b) for a, b in line]
                    for (ax, az), (bx, bz) in zip(p, p[1:]):
                        L = math.hypot(bx - ax, bz - az)
                        dx, dz = (bx - ax) / L, (bz - az) / L
                        for wd, y0, y1, m in ((s + .035, d - .07, d, e), (s, d - .10, d - .02, f)):
                            q = wd * .72
                            g.slab([(ax - dx * q + dz * wd, az - dz * q - dx * wd), (bx + dx * q + dz * wd, bz + dz * q - dx * wd), (bx + dx * q - dz * wd, bz + dz * q + dx * wd), (ax - dx * q - dz * wd, az - dz * q + dx * wd)],
                                   y0 - .0035 * k, y1, m)
                        k += 1
                    pts += [(a, d - .13, b) for a, _, b in _along([(a, 0, b) for a, b in p], step, .15)]
            x += w + u * (gap if c != ' ' else 0)
        g.build()
    with grab() as q:
        g = G('letter bulbs')
        keep = []
        for p in pts:
            if all((p[0] - a[0]) ** 2 + (p[2] - a[2]) ** 2 > (step * .62) ** 2 for a in keep):
                keep.append(p)
        _bulbs(g, keep, lit, cols, r)
        g.build()
    return o, q


@art2d.cached
def _ghost(t, w, h, bg, c1):
    """old letters that show through newer paint"""
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    d.text((w / 2, h / 2), t, fill=c1, font=art2d.fit(d, t, 'Rye-Regular.ttf', int(w * .97), h * 2), anchor='mm')
    r = random.Random(2)
    s = Image.new('L', (w, h), 0)
    q = ImageDraw.Draw(s)
    for _ in range(240):
        x, y, a = r.uniform(0, w), r.uniform(0, h), r.uniform(4, 40)
        q.ellipse((x, y, x + a, y + a * .5), fill=r.randrange(60, 200))
    im.paste(bg, (0, 0), s.filter(ImageFilter.GaussianBlur(3)))
    return im


def arch(K, x0=860, x1=1080, lit=False, y=217, bunting=False, power=90, name='arch', chase=True, glow=True):
    """entrance arch: two striped towers with tin onion caps, between them the board LAMPLIGHT PIER (y 111 to 154, letters 131 to 150) in letters full of sockets, the ghost of CRANE'S
    under the first word, a sun with rays on top. The way through is open (planks run on behind it). lit: every bulb, edges running; bunting = new flags"""
    d, a, b = D(y) + .55, X(x0), X(x1)
    tw, H = .95, 4.7
    wall, red, teal, gold = paint('#e4d8bc', .55, .5, .55, under='#8a6a58'), paint('#b8483f', .5, .5, .5, under='#dcd2b8'), _iron(), paint(GOLD, .35, .4, .3, under='#8a5a40', metal=.3)
    zb0, zb1 = Z(154, d - .1), Z(110, d - .1)
    pts, edge = [], []
    with grab() as o:
        g = G('arch')
        for sd, xa in ((-1, a), (1, b - tw)):
            g.box(xa - .06, xa + tw + .06, d - .56, d + .56, 0, .34, stone('#b8aa9a'))
            for i in range(6):                                   # candy boards, not two of the same width
                q0, q1 = xa + tw * i / 6, xa + tw * (i + 1) / 6
                g.box(q0 + .003, q1 - .003, d - .48 - .006 * (i % 2), d + .48, .34, H, red if (i + (sd > 0)) % 2 else wall, skip='b')
            for z in (.34, 1.9, H - .1):
                g.box(xa - .04, xa + tw + .04, d - .525, d + .50, z, z + .11, teal)
            c = xa + tw / 2
            g.lathe([(.66, 0), (.68, .06), (.60, .12), (.66, .32), (.58, .62), (.30, .92), (.10, 1.12), (.05, 1.30), (.09, 1.38), (0, 1.52)], c, d, H + .01, metal('#6aa392', .5, .25, .5, m=.4), 14)
            pts += [(c + .69 * math.cos(t), d + .69 * math.sin(t), H + .04) for t in (math.pi * (1 + i / 11) for i in range(12))]
            for x_ in (xa - .02, xa + tw + .02):
                edge += _along([(x_, d - .55, .6), (x_, d - .55, H - .2)], .26)
        # the board: straight above, a flat bow below; a scalloped tin edge
        L, Rr = a + tw - .02, b - tw + .02
        n = 24
        f = lambda t: zb0 - .30 + .34 * math.sin(math.pi * t)
        P = [(L + (Rr - L) * i / n, f(i / n)) for i in range(n + 1)]
        g.slab(P + [(Rr, zb1 + .12), (L, zb1 + .12)], d - .20, d + .20, teal)
        g.box(a - .10, b + .10, d - .60, d - .44, zb0, zb1, wall)
        for z in (zb0 - .07, zb1):
            g.box(a - .16, b + .16, d - .64, d - .42, z, z + .07, red)
        for x_ in (a - .16, b + .09):
            g.box(x_, x_ + .07, d - .64, d - .42, zb0, zb1, red)
        for x_ in (a - .02, b - .06):
            g.box(x_, x_ + .08, d - .46, d - .2, zb0 + .1, zb1 - .1, teal)
        for i in range(n):
            q = (P[i][0] + P[i + 1][0]) / 2
            g.lathe([(0, 0), (.075, .0), (.075, .02), (0, .02)], q, d - .21, f((i + .5) / n) - .02, gold, 10, 'y')
        # the sun with its rays
        cx, cz, R_ = (a + b) / 2, zb1 + .07, .82
        g.slab([(cx + R_ * math.cos(math.pi * i / 16), cz + R_ * math.sin(math.pi * i / 16)) for i in range(17)], d - .52, d - .46, gold)
        for i in range(9):
            t = math.pi * (i + .5) / 9
            q, w = 1.62 if i % 2 else 1.95, .085
            g.slab([(cx + .86 * math.cos(t - w), cz + .86 * math.sin(t - w)), (cx + q * math.cos(t - .02), cz + q * math.sin(t - .02)), (cx + q * math.cos(t + .02), cz + q * math.sin(t + .02)), (cx + .86 * math.cos(t + w), cz + .86 * math.sin(t + w))],
                   d - .50, d - .47, red if i % 2 else wall)
            pts.append((cx + (q - .12) * math.cos(t), d - .53, cz + (q - .12) * math.sin(t)))
        for sd in (-1, 1):                                       # sleepy eyes and a smile: it has been waiting
            g.tube([(cx + sd * .28 + .10 * math.cos(math.pi * (1 + i / 6)), d - .54, cz + .42 + .05 * math.sin(math.pi * (1 + i / 6))) for i in range(7)], .018, flat('#7a3a30'), 5)
            for i in range(5):                                   # iron scrolls between sun and towers
                t = i / 4
            g.tube([(cx + sd * (2.15 + 1.0 * p), d - .50, cz + q) for p, q in ((0, .10), (.15, .46), (.42, .56), (.60, .36), (.46, .22), (.36, .32), (.7, .12), (.95, .05))], [.035, .034, .03, .026, .02, .016, .022, .03], teal, 6)
        g.tube([(cx + .26 * math.cos(math.pi * (1.15 + .7 * i / 8)), d - .54, cz + .36 + .20 * math.sin(math.pi * (1.15 + .7 * i / 8))) for i in range(9)], .018, flat('#7a3a30'), 5)
        g.build()
        geo.card(_ghost("CRANE'S", 760, 190, '#e2d6ba', '#8f7480'), a + .10 + (b - a) * .335, (zb0 + zb1) / 2 + .10, (b - a) * .66, (zb1 - zb0) * .84, d - .605, .8, name='ghost')
        letters, bl = bulb_word('LAMPLIGHT PIER', a + .10, b - .10, Z(141, d - .62), .64, d - .62, lit)
        if bunting:
            col = ('#e85a4a', '#f4c040', '#3f8ab0', '#f4ecdc', '#4aa070')
            g = G('new flags noink')
            p = lambda t: (a + tw / 2 + (b - a - tw) * t, d - .72, zb0 - .10 - .62 * 4 * t * (1 - t))
            g.tube([p(i / 16) for i in range(17)], .010, flat(CREAM), 4)
            for i in range(20):
                q0, q1 = p((i + .15) / 20), p((i + .85) / 20)
                g.poly([q0, ((q0[0] + q1[0]) / 2 + .03, d - .76, min(q0[2], q1[2]) - .30), q1], cloth(col[i % 5]))
            g.build()
    with grab() as q:
        g = G('arch bulbs')
        _bulbs(g, pts, lit, (AMBER,))
        rim = _along([(a, d - .67, zb1 + .035), (b, d - .67, zb1 + .035)], .19) + _along([(b, d - .67, zb0 - .035), (a, d - .67, zb0 - .035)], .19)
        if not (lit and chase):
            _bulbs(g, rim + edge, lit, (WHITE,))
        g.build()
        if lit and power:
            for sd in (-1, 1):
                light('AREA', (cx + sd * (b - a) * .25, d - 2.4, zb0 - .7), power * 1.2, '#ffc070', 2.4, (math.radians(115), 0, 0), .7)
            light('POINT', (cx, d - 2.2, 2.2), power * .8, '#ffb860', .5).visible_glossy = False
    if lit and chase:
        for k in range(3):
            with grab() as e:
                g = G('arch edge bulbs')
                _bulbs(g, (rim + edge)[k::3], True, (WHITE,))
                g.build()
            K.flicker(f'{name}_{k}', (x0 - 12, x1 + 12, 60, 212), e, 'chase', step=k, steps=3, period=.8)
            q += e
    if lit and glow:
        for sd in (-1, 1):
            K.glow((x0 + x1) / 2 + sd * (x1 - x0) * .28, y - 36, 74, '#ffc068', .20)
    return o + letters + bl + q


def turnstile(g, x, d, m=None):
    """cast turnstile with three brass arms and a coin slot; x, d metres (front foot at d)"""
    m = m or _iron('#3f6e72')
    g.box(x - .20, x + .20, d, d + .5, 0, .08, m)
    g.box(x - .15, x + .15, d + .03, d + .45, .08, .98, m)
    g.lathe([(.18, 0), (.18, .04), (.13, .10), (0, .13)], x, d + .24, .98, brass(), 14)
    g.box(x - .07, x + .07, d + .018, d + .03, .60, .82, brass())
    g.box(x - .012, x + .012, d + .010, d + .018, .68, .76, flat(INK_))
    for i in range(3):
        t = 2.1 * i + .5
        g.tube([(x + .15 * math.cos(t), d - .02 - .02 * i, .72 + .15 * math.sin(t)), (x + .52 * math.cos(t), d - .10, .72 + .42 * math.sin(t))], .024, brass(), 7)
    g.lathe([(.10, 0), (.10, .06), (.05, .09), (0, .09)], x, d + .02, .72, brass(), 12, 'y')


def gate(K, x0, x1, open=False, y=217, sign=True, turnstiles=1, sign_y=149, power=0):
    """iron gate of the Midway between two posts: two leaves with a rising sun, shut with a chain or swung open; a hanging board CLOSED FOR THE SEASON / OPEN; turnstiles beside it"""
    d, a, b, m, gold = D(y) + .1, X(x0), X(x1), _iron(), paint(GOLD, .35, .5, .4, under='#6a4a38', metal=.3)
    H, c = 2.25, (a + b) / 2
    with grab() as o:
        g = G('gate')
        for x_ in (a, b):
            g.box(x_ - .16, x_ + .16, d - .10, d + .22, 0, .16, stone('#a89a90'))
            g.lathe([(.10, 0), (.085, .06), (.085, 2.9), (.13, 2.95), (.13, 3.02), (.05, 3.08), (.11, 3.18), (.09, 3.30), (0, 3.38)], x_, d + .06, .16, m, 10)
        w = c - a - .12
        for sd, h in ((1, a + .10), (-1, b - .10)):
            f = (lambda s, z: (h + sd * s * w * .22, d + .06 + s * w * .95, z)) if open else (lambda s, z: (h + sd * s * w, d + .06, z))
            q = lambda s: 1.62 + .62 * math.sin(math.pi / 2 * s)
            g.tube([f(0, .12), f(0, q(0))], .026, m, 6)
            g.tube([f(1, .12), f(1, q(1))], .026, m, 6)
            for z in (.16, .72):
                g.tube([f(0, z), f(1, z)], .022, m, 5)
            g.tube([f(i / 10, q(i / 10)) for i in range(11)], .026, m, 6)
            for i in range(1, 7):                                # rays from the lower middle
                s = i / 7
                g.tube([f(1, .74), f(s * .98, q(s * .98))], .012, m, 4, False)
                g.tube([f(s, .16), f(s, .72)], .012, m, 4, False)
            g.tube([f(1 - .26 * math.sin(math.pi / 2 * i / 8), .74 + .26 * w * math.cos(math.pi / 2 * i / 8)) for i in range(9)], .030, gold, 6)
        if not open:
            for i in range(9):
                t = i / 8
                g.ball(c - .12 + .24 * t, d - .01 - .02 * (i % 2), 1.10 - .20 * math.sin(math.pi * t), .030, steel(), 6)
            g.box(c - .055, c + .055, d - .07, d - .03, .74, .86, brass())
        g.tube([(a, d + .06, 3.0), (c, d + .06, 3.22), (b, d + .06, 3.0)], .030, m, 6)
        for i in range(turnstiles):
            turnstile(g, b + .55 + i * .95, d)
        g.build()
        if sign:
            z = Z(sign_y, d)
            w = min((b - a) * .92, 1.95)
            g = G('gate sign')
            g.box(c - w / 2 - .03, c + w / 2 + .03, d - .02, d + .015, z - .36, z + .36, wood('#7a5a48', along='x'))
            for sd in (-1, 1):
                g.tube([(c + sd * w * .36, d, z + .36), (c + sd * w * .36, d + .04, 3.16 - .08)], .010, steel(), 4)
            g.build()
            rows = ('OPEN', 'MIND THE GULLS') if open else ('CLOSED', 'FOR THE SEASON')
            geo.card(placard(rows, 270, 98, '#f0e6cc' if open else '#dccfb4', '#2f6a5a' if open else '#a83c38', font_='BowlbyOne-Regular.ttf', pad=.08), c, z, w, .68, d - .026, .8, name='sign sharp')
    return o


def shelter(K, x, w=90, y=217, h=2.45, lit=False, timetable=True, bench=True, power=50):
    """seaside shelter of iron and glass, x = middle: glazed back with some panes gone (one is a tea tray), curved glass roof, bench, the timetable of 1979 with 'ha' in ballpoint"""
    a, b, d0, d1 = X(x - w / 2), X(x + w / 2), D(y) + .05, D(y) + 1.35
    m, gl, r = _iron('#457c78'), glass('#c0dcd8', .35, dirt=.30), random.Random(int(x))
    W, n = b - a, max(3, round((b - a) / .72))
    with grab() as o:
        g = G('shelter')
        for x_ in (a, b):
            for d in (d0, d1):
                g.lathe([(.08, 0), (.05, .08), (.040, .2), (.040, h - .2), (.07, h - .12), (.07, h)], x_, d, 0, m, 8)
            g.tube([(x_, d0, h - .05), (x_, d1, h - .05)], .03, m, 5)
            for q in (.55, h - .30):
                g.tube([(x_, d0, q), (x_, d1, q)], .016, m, 4)
        for z in (.42, 1.30, h - .14):
            g.box(a, b, d1 - .02, d1 + .02, z - .018, z + .018, m)
        g.box(a, b, d1 - .015, d1 + .015, .04, .40, paint('#457c78', .6, .7, .6, under='#8a4a30'))
        for i in range(n):
            q0, q1 = a + W * i / n, a + W * (i + 1) / n
            if i:
                g.box(q0 - .014, q0 + .014, d1 - .022, d1 + .022, .42, h - .14, m)
            for j, (za, zb) in enumerate(((.44, 1.28), (1.32, h - .16))):
                k = (i * 2 + j * 3 + int(x)) % 9
                if k == 1:                                       # gone
                    g.poly([(q0 + .02, d1, za), (q0 + .22, d1, za), (q0 + .02, d1, za + .34)], gl)
                elif k == 4 and j == 0:
                    g.box(q0 + .03, q1 - .03, d1 - .03, d1 - .024, za + .02, zb - .10, metal('#c8584c', .4, .5, .4))
                    g.lathe([(0, 0), (.17, 0), (.17, .004), (0, .004)], (q0 + q1) / 2, d1 - .036, (za + zb) / 2 - .04, metal('#e8d0a0', .4, .4, .4), 16, 'y')
                else:
                    g.quad(q0 + .014, q1 - .014, za, zb, d1 - .001 * (i + 1), gl)
        # roof: a quarter barrel of glass, a frilled iron edge
        nx = n * 2
        prof = [(d0 - .30 + (d1 - d0 + .42) * t, h + .02 + .42 * math.sin(math.pi * (.10 + .55 * t))) for t in (0, .2, .4, .6, .8, 1.)]
        for (ya, za), (yb, zb) in zip(prof, prof[1:]):
            g.poly([(a - .14, ya, za), (b + .14, ya, za), (b + .14, yb, zb), (a - .14, yb, zb)], glass('#a8ccc8', .35, dirt=.55))
        for i in range(nx + 1):
            q = a - .14 + (W + .28) * i / nx
            g.tube([(q, *p) for p in prof], .013, m, 4)
        g.box(a - .16, b + .16, prof[0][0] - .02, prof[0][0] + .01, prof[0][1] - .05, prof[0][1] + .02, m)
        k = int((W + .28) / .115)
        for i in range(k):
            q = a - .14 + (W + .28) * (i + .5) / k
            g.slab([(q - .045, prof[0][1] - .05), (q, prof[0][1] - .15), (q + .045, prof[0][1] - .05)], prof[0][0] - .012, prof[0][0], m)
        if bench:
            wd = wood('#9a6a4a', along='x', grime=.3)
            for i in range(3):
                g.box(a + .15, b - .15, d1 - .50 + i * .14, d1 - .39 + i * .14, .43, .47, wd)
            for z in (.62, .78):
                g.box(a + .15, b - .15, d1 - .09, d1 - .06, z, z + .11, wd)
            for x_ in (a + .3, (a + b) / 2, b - .3):
                g.tube([(x_, d1 - .46, 0), (x_, d1 - .44, .42), (x_, d1 - .1, .42), (x_, d1 - .05, .88)], .022, m, 5)
        g.build()
        if timetable:
            tx = b - .52
            g = G('timetable')
            g.box(tx - .36, tx + .36, d1 - .10, d1 - .045, 1.02, 2.02, m)
            g.build()
            geo.card(placard(('1979', 'KETTLE ST|7.10', 'HARBOUR|8.40', 'EVERY DAY', 'EXCEPT DAYS'), 210, 290, '#efe6cc', '#3a4a6a', head='#b04038', wear=.7), tx, 1.52, .64, .92, d1 - .11, .8, name='timetable sharp')
            geo.card(art2d.graffiti('ha', 'tag', ('#2f50b0', '#2f50b0', '#2f50b0')), tx + .20, 1.86, .24, .18, d1 - .118, .8, name='ha sharp')
    if lit:
        with grab() as q:
            g = G('shelter lamp')
            c = (a + b) / 2
            g.lathe([(.02, .16), (.13, .06), (.14, .03)], c, d0 + .5, h - .16, m, 12)
            g.ball(c, d0 + .5, h - .16, .075, emit('#ffd08a', 6, 2.3), 10)
            g.build()
            if power:
                light('POINT', (c, d0 + .4, h - .42), power, '#ffc070', .15)
        o += q
        K.glow(x, y - 40, 44, '#ffc070', .13)
    return o


def tally_panel(K, x0, x1, y=217, y1=128, years=9, c='#5a4a44'):
    """the last panel of the tarred fence from behind: rails and nails, nine rows of tally marks, one row a year, the newest still white"""
    a, b, d = X(x0), X(x1), D(y) + .08
    r, z1 = random.Random(9), Z(y1, d)
    with grab() as o:
        g, x = G('fence back'), a
        ms = [wood(hexmix(c, q, .14), along='z', grime=.5) for q in ('#2a2030', '#8a7468', c)]
        while x < b - .04:
            w = min(b - x, r.uniform(.20, .27))
            g.box(x + .005, x + w - .005, d, d + .03, 0, z1 + r.uniform(-.06, .06), ms[r.randrange(3)])
            x += w
        for z in (.42, z1 - .40):
            g.box(a, b, d - .07, d, z, z + .11, wood('#6a5648', along='x'))
        g.build()
        g = G('tally noink sharp')
        zt, zb = z1 - .52, .66
        for i in range(years):
            z, m = zt - (zt - zb) * i / (years - 1), flat(hexmix('#77675f', '#fff6e8', (i / (years - 1)) ** 2.2), .9)
            u, k = a + .14, 0
            while u < b - .16:
                h = (zt - zb) / years * .62
                if k % 5 == 4:
                    g.tube([(u - .235, d - .008, z - h * .35), (u - .02, d - .008, z + h * .35)], .009, m, 4)
                    u += .06
                else:
                    g.tube([(u, d - .008, z - h / 2), (u + r.uniform(-.01, .02), d - .008, z + h / 2)], .009, m, 4)
                    u += .055
                k += 1
        g.build()
    return o


# ================================================================================================= under the boards
@cached
def crust(c='#54403e', tide=1.0, weed=.5, ray=None, power=.5, haze=None, k=0.):
    """material of a pile: tarred wood above, below the height `tide` a crust of mussels, barnacles and weed with a clean line. ray = colour of light stripes that fall across it; haze, k = colour of the air in front of far ones"""
    s = Sh('pile')
    p = s.xyz(s.pos())
    x, y, z = p
    rnd = s.island()
    gr = s.noise(s.vec(s.mul(x, 14.), s.mul(y, 14.), s.mul(z, .8)), 1., 4, .6)
    col = s.mix(s.smooth(gr, .3, .72), _k(lin(c), .60), _k(lin(c), 1.25))
    ed = s.add(z, s.mul(s.sub(s.noise(s.pos(), 9., 3, .6), .5), .10))
    t = s.add(tide, s.mul(s.sub(rnd, .5), .12))
    in_ = s.smooth(s.sub(t, ed), -.006, .012)
    v = s.n('ShaderNodeTexVoronoi', {'Vector': s.vec(s.mul(x, 1.), s.mul(y, 1.), s.mul(z, .62)), 'Scale': 17.})
    dist, cell = v.outputs[0], s.xyz(v.outputs[1])[0]
    mus = s.mix(s.smooth(dist, .10, .50), s.mix(cell, lin('#4a5474'), lin('#2c3048')), lin('#14141f'))
    b = s.n('ShaderNodeTexVoronoi', {'Vector': s.pos(), 'Scale': 26.})
    band = s.mul(s.smooth(ed, tide - .55, tide - .12), s.smooth(s.xyz(b.outputs[1])[1], .30, .42))
    mus = s.mix(s.mul(band, s.smooth(b.outputs[0], .46, .36)), mus, s.mix(s.smooth(b.outputs[0], .06, .14), lin('#5a4a48'), lin('#c9bfae')))
    w = s.mul(s.smooth(s.noise(s.vec(s.mul(x, 5.), s.mul(y, 5.), s.mul(z, .9)), 1., 4, .6), .62 - .20 * weed, .70 - .16 * weed), s.smooth(ed, tide - .02, tide - .20))
    mus = s.mix(w, mus, s.mix(s.noise(s.pos(), 30., 2), lin('#2c3a22'), lin('#6a7a3a')))
    col = s.mix(in_, col, mus)
    col = s.mix(s.mul(s.mul(s.smooth(s.sub(ed, t), .16, .0), s.inv(in_)), .5), col, lin('#241c22'))
    est = None
    if ray:
        q = s.fract(s.add(s.mul(s.add(x, s.mul(z, .55)), 1.05), s.mul(rnd, 5.)))
        q = s.mul(s.smooth(s.absv(s.sub(q, .5)), .20, .10), s.smooth(s.noise(s.vec(x, y, s.mul(z, 1.6)), 1.2, 2), .36, .56))
        est = s.mul(q, power)
        col = s.mix(s.mul(q, .55), col, s.mix(.5, lin(ray), s.times(col, 3.)))
    if haze:
        col = s.mix(k, col, lin(haze))
    h = s.add(s.mul(gr, .3), s.mul(in_, s.sub(1., dist)))
    return s.pbr(col, s.mixf(in_, .85, .45), normal=s.bump(h, .8, .03), emit=s.mix(.35, lin(ray), col) if ray else None, estr=est or 0.)


def piles(K, xs, y=212, r=.30, top=112, c='#54403e', tide=1.0, weed=.5, ray='#ffc48a', power=.35, haze=None, k=0., braces=False, foot=True, shells=True, cap=True, lean=0.):
    """a row of tarred round piles at these screen x, foot line y (212 = wall line, 196 middle row, 182 far row standing in the water), r metres thick, up to screen line `top`.
    tide = height of the crust in metres, ray = colour of the light stripes across them (None = none), haze + k 0..1 = the air in front of far rows,
    braces = crossed beams between neighbours (metres wide .14)"""
    d = D(y)
    zt, m, q = Z(top, d), crust(c, tide, weed, ray, power, haze, k), random.Random(int(sum(xs)))
    with grab() as o:
        for u in xs:
            x, le = X(u), q.uniform(-1, 1) * (.05 + lean)
            g = G('pile')
            g.lathe([(r * 1.10, -.25), (r * 1.12, tide * .5), (r * 1.09, tide - .06), (r * 1.0, tide + .05), (r * .97, zt)], x, d, 0, m, 18)
            if cap:
                g.box(x - r * 1.75, x + r * 1.75, d - r * 1.2, d + r * 1.2, zt - .02, zt + .24, wood(hexmix(c, haze, k) if haze else hexmix(c, '#6a5450', .3), along='x', grime=.5))
                g.box(x - r * 1.3, x + r * 1.3, d - r * 1.12, d + r * 1.1, zt - .20, zt - .02, wood(hexmix(c, haze, k) if haze else c, along='x', grime=.5))
            g.build()
            if shells:                                           # lumps of mussels that break its outline
                g = G('mussels')
                ms = [flat(z_, .3, .6) for z_ in ('#2c3048', '#3c4462', '#1c1d2c', '#6a6478')]
                for i in range(34):
                    t, z = q.uniform(math.pi * 1.0, math.pi * 2.0), q.uniform(.02, tide - .10) ** 1.0
                    a = q.uniform(.035, .06)
                    g.ball(x + r * 1.10 * math.cos(t), d + r * 1.10 * math.sin(t), z, a, ms[q.randrange(4)], 5, rz=a * 1.7)
                for i in range(int(8 * weed + 2)):               # weed that hangs
                    t = q.uniform(math.pi * 1.05, math.pi * 1.95)
                    px, py, z = x + r * 1.13 * math.cos(t), d + r * 1.13 * math.sin(t), tide - q.uniform(0, .3)
                    L = q.uniform(.25, .6)
                    g.tube([(px, py, z), (px + q.uniform(-.03, .03), py - .03, z - L * .5), (px + q.uniform(-.06, .06), py - .02, z - L)], [.022, .030, .006], leaf('#3c4a28', '#5f6c34'), 4)
                g.build()
            if foot and y > 188:                                 # the sea has dug a ring round its foot
                g = G('scour noink flat')
                g.poly([(x + r * 1.7 * math.cos(t), d + r * 1.7 * math.sin(t), .006) for t in (i * math.pi / 10 for i in range(20))], flat('#4a3a48', .25, .6))
                g.build()
        if braces:
            g, w = G('braces'), wood(hexmix(c, '#6a5450', .4) if not haze else hexmix(c, haze, k), along='x', grime=.4)
            for u, v in zip(xs, xs[1:]):
                a, b = X(u), X(v)
                for e, (za, zb) in enumerate(((tide + .25, zt - .35), (zt - .35, tide + .25))):
                    L = math.hypot(b - a, zb - za)
                    nx, nz = -(zb - za) / L * .07, (b - a) / L * .07
                    g.slab([(a - nx, za - nz), (b - nx, zb - nz), (b + nx, zb + nz), (a + nx, za + nz)], d - r - .06 - .07 * e, d - r + .0 - .07 * e, w)
                    for x, z in ((a, za), (b, zb)):
                        g.lathe([(0, 0), (.035, 0), (.035, .03)], x, d - r - .09 - .07 * e, z, iron(), 7, 'y')
            g.build()
    return o


def crossbeam(K, x0, x1, y0=112, y1=126, y=213, c='#5a4440', bolts=126, tags=True):
    """heavy front beam of the pier between the screen lines y0 and y1: bolted joints, rust runs, somebody's numbers in white paint"""
    d, a, b = D(y) - .10, *_span(K, x0, x1)
    z1, z0 = Z(y0, d), Z(y1, d)
    with grab() as o:
        g = G('front beam')
        g.box(a, b, d, d + .36, z0, z1, wood(c, along='x', grime=.6, tone=.2))
        n = max(1, round((U(b) - U(a)) / bolts))
        for i in range(n):
            x = a + (b - a) * (i + .5) / n
            g.box(x - .20, x + .20, d - .02, d, z0 + .04, z1 - .04, metal('#4a4248', .6, .7, .7))
            for sx in (-.12, .12):
                for sz in (.12, z1 - z0 - .12):
                    g.lathe([(0, 0), (.032, 0), (.032, .035)], x + sx, d - .05, z0 + sz, iron(), 6, 'y')
        g.build()
        if tags:
            for i in range(0, n, 2):
                x = a + (b - a) * (i + 1.) / n
                geo.card(art2d.graffiti(str(11 + i), 'stencil', ('#d8ccc0', '#d8ccc0', '#d8ccc0')), x, (z0 + z1) / 2, .40, .30, d - .004, .9, fade=.35, name='number')
    return o


def underside(K, x0=None, x1=None, y0=-28, y1=136, light_='#ffcf96', colors=None, d=1.6, w=12, power=1.1, c='#4a3838', gaps=.12, stringers=160, first=60, seed=5):
    """the pier's floor seen from below, drawn like a church ceiling between the screen lines y0 and y1: dark boards that come towards us, slits of light between them, joists that
    grow larger overhead. colors = several (the bulbs of the open fair, for the region `bulbs`); gaps = share of boards with a wider crack; stringers = distance (or list of screen x) of the heavy beams that run towards us and widen
    overhead, the first at x `first`: put piles under them. Leaves y1 to 214 open for the sea"""
    a, b, r = *_span(K, x0, x1), random.Random(seed)
    rows, t = [y1], 0
    for h in (13, 19, 28, 42, 60, 80):
        if rows[-1] - h > y0 + 8:
            rows.append(rows[-1] - h)
    rows.append(y0 - 6)
    W = w / 28
    n = int((b - a) / W) + 1
    ms = [wood(hexmix(c, q, .16), along='z', grime=.3, dark=.6) for q in ('#1a141c', '#6a5048', c, '#3a3a48')]
    cols = colors or (light_,)
    with grab() as o:
        g, gl = G('underside boards'), G('underside slits noink')
        off = (math.floor(a / W)) * W
        for i in range(n):
            x, wide = off + i * W, r.random() < gaps
            g.box(x + .024 + (.03 if wide else 0), x + W - .024 - (.02 if wide else 0), d, d + .05, Z(y1, d), Z(y0 - 6, d), ms[r.randrange(4)], skip='kb')
            for j in range(len(rows) - 1):
                fade = 1. - .17 * j                              # overhead the light gets thinner
                gl.quad(x - .06, x + .10, Z(rows[j], d + .1), Z(rows[j + 1], d + .1), d + .1, emit(cols[int(r.random() * len(cols)) if colors else 0], 1.5, round(max(.25, power * fade * r.choice((.45, .75, 1., 1.25))), 1)))
        g.build()
        gl.build()
        g = G('joists')
        for j, y in enumerate(rows[1:-1]):
            h = 3.2 + 1.9 * j
            e = d - .08 - .10 * j
            g.box(a, b, e, e + .08, Z(y + h, e), Z(y, e), wood(hexmix(c, '#120e18', .25 + .06 * j), along='x', grime=.4))
            if j:
                for i in range(int((b - a) / 3.2) + 1):          # blocks and straps on every second board or so
                    x = a + i * 3.2 + (j % 2) * 1.6
                    g.box(x - .07 - .02 * j, x + .07 + .02 * j, e - .03, e, Z(y + h + 1.5, e), Z(y - 1.5, e), metal('#4a4048', .6, .7, .6))
        xs = stringers if isinstance(stringers, (list, tuple)) else ([first + stringers * i for i in range(int((U(b) - first) / stringers) + 1)] if stringers else [])
        e = d - .72
        for u in xs:                                             # they grow from 13 u at the far end to 42 u over our heads
            f = lambda k: (X(u - k), X(u + k))
            (p0, p1), (q0, q1), (i0, i1), (j0, j1) = f(6.5), f(21), f(4.5), f(14)
            zb, zt_ = Z(y1 + 2, e), Z(y0 - 6, e)
            g.slab([(p0, zb), (p1, zb), (q1, zt_), (q0, zt_)], e, e + .1, wood(hexmix(c, '#120e18', .30), along='z', grime=.4))
            g.slab([(i0, zb + .05), (i1, zb + .05), (j1, zt_), (j0, zt_)], e - .05, e - .004, wood(hexmix(c, '#8a6a60', .22), along='z', grime=.4))
        e = d - .05                                              # the edge where the boards end over the sea
        g.box(a, b, e, e + .10, Z(y1 + 3, e), Z(y1 - 2, e), wood(hexmix(c, '#120e18', .2), along='x', grime=.5))
        g.build()
    return o


def feet(K, x0, x1, y=129, name='feet', d=1.65, frames=10, wait=(3., 9.)):
    """somebody walks overhead: a pair of soles darkens the slits of underside() between x0 and x1 (at most 110 u apart) near line y, then a long rest"""
    sets = []
    for f in range(frames):
        with grab() as o:
            g, t = G('soles noink'), f / (frames - 1)
            for k in (0, 1):
                u = x0 - 12 + (x1 - x0 + 24) * (math.floor(t * 4 + k * .5) + min(1., ((t * 4 + k * .5) % 1) * 1.6)) / 5
                q = d - .012
                if x0 + 2 < u < x1 - 14 and 0 < f < frames - 1:
                    g.quad(X(u), X(u + 12), Z(y + 4, q), Z(y - 5 - 2 * k, q), q, flat('#17121a', .9))
            g.quad(X(x0), X(x0) + .002, Z(y, d), Z(y - .1, d), d + .02, flat('#17121a'))
            g.build()
        sets.append(o)
    wt._frames(K, name, sets, 6, 1, wait=list(wait), runs=1)
    return [e for q in sets for e in q]


@cached
def _striped_sand(c, wet, col1, cols, power, p_, skew, shore):
    s = Sh('beach')
    p = s.xyz(s.pos())
    x, y, base = p[0], p[1], lin(c)
    n = s.noise(s.vec(s.mul(x, .45), s.mul(y, .22)), 1., 4, .55)
    rip = s.noise(s.vec(s.mul(x, .9), s.mul(y, 2.4)), 1., 3, .5, .8)
    col = s.mix(s.smooth(n, .3, .7), _k(base, .80), _k(base, 1.12))
    col = s.mix(s.mul(s.smooth(rip, .52, .60), .22), col, _k(base, .62))
    dark = s.mul(s.smooth(s.add(y, s.mul(s.sub(n, .5), 5.)), shore - 5.5, shore - 2.5), wet)
    col = s.mix(s.mul(dark, .55), col, s.times(col, (.42, .40, .52)))
    est = 0.
    if col1:
        dice = lambda v: s.n('ShaderNodeTexWhiteNoise', {'W': v}, noise_dimensions='1D').outputs[0]
        q = s.add(s.mul(s.add(x, s.mul(y, skew)), 1 / p_), s.mul(s.sub(n, .5), .25))
        i, f = s.floor(q), s.fract(q)
        r = dice(i)
        w = s.add(.10, s.mul(r, .20))
        k = s.mul(s.smooth(s.absv(s.sub(f, .5)), s.add(w, .20), w), s.smooth(s.noise(s.vec(s.mul(i, 3.1), s.mul(y, .30)), 1., 2, .5), .34, .54))
        lc = lin(col1)
        if cols:
            lc = s.mix(s.gt(dice(s.add(i, 40.)), .40), lin(cols[0]), s.mix(s.gt(dice(s.add(i, 80.)), .5), lin(cols[1]), lin(cols[2])))
        est = s.mul(k, power)
        col = s.mix(s.mul(k, .16), col, lc)
    return s.pbr(col, s.mixf(dark, .92, .30), normal=s.bump(rip, .4, .02), emit=lc if col1 else None, estr=est)


def beach(K, x0=None, x1=None, y0=192, y1=402, c='#8e7468', ray='#ffbe84', colors=None, power=.055, skew=.42, period=30, wet=.8):
    """sand under the pier from the water's edge y0 to the front, damp near the sea, with soft slanting stripes of light. ray = their colour (None = no stripes), colors = three
    of them for the open fair (the region `bulbs`), power .03 to .15, period = distance in units. Water: water.surface(K, .., 150, y0 + 18, 'evening', z=-.05) first"""
    a, b, r = *_span(K, x0, x1), random.Random(8)
    with grab() as o:
        g = G('beach flat noink')
        n, m = 160, _striped_sand(c, wet, ray if not colors else colors[0], tuple(colors[:3]) if colors else None, power, period / 28, skew, D(y0))
        far = [(a + (b - a) * i / n, D(y0) - .55 * math.sin(i * .21) - .35 * math.sin(i * .47 + 1) - .5) for i in range(n + 1)]
        for p, q in zip(far, far[1:]):
            g.poly([(p[0], D(y1), 0), (q[0], D(y1), 0), (q[0], q[1], 0), (p[0], p[1], 0)], m)
        g.build()
        g = G('foam noink flat')
        for k, (off, w) in enumerate(((.02, .16), (-.9, .06), (-2.0, .05))):
            for i, (p, q) in enumerate(zip(far, far[1:])):
                if k == 0 or r.random() < .8:
                    j = .25 * k * math.sin(i * .33 + k)
                    j2 = .25 * k * math.sin((i + 1) * .33 + k)
                    g.poly([(p[0], p[1] + off + j - w, .006), (q[0], q[1] + off + j2 - w, .006), (q[0], q[1] + off + j2 + w * .5, .006), (p[0], p[1] + off + j + w * .5, .006)], flat('#e8dcd8' if k == 0 else '#a89aa4', .7))
        g.build()
    return o


@cached
def _raymat(c, k):
    s = Sh('ray')
    p = s.xyz(s.n('ShaderNodeUVMap').outputs[0])
    e, t, m = s.n('ShaderNodeEmission', {'Color': lin(c), 'Strength': 1.}), s.n('ShaderNodeBsdfTransparent'), s.n('ShaderNodeMixShader')
    a = s.mul(s.smooth(s.absv(s.sub(p[0], .5)), .5, .12), s.mul(s.smooth(p[1], 0., .25), s.smooth(p[1], 1., .7)))
    s.set(m.inputs[0], s.mul(a, k))
    for i, q in ((1, t), (2, e)):
        s.t.links.new(q.outputs[0], m.inputs[i])
    s.t.links.new(m.outputs[0], s.out.inputs[0])
    s.m.cycles.emission_sampling = 'NONE'
    return s.m


def rays(K, x0, x1, y0=222, y1=340, c='#ffc88e', colors=None, power=.16, n=None, skew=-26, name=None, to=(6, 0), period=9.):
    """separate soft stripes of light on the sand between x0 and x1; name: they slide `to` and back in the game (at most 600 u wide). Use beach(ray=None) below them"""
    r, n = random.Random(int(x0)), n or max(2, round((x1 - x0) / 34))
    with grab() as o:
        for i in range(n):
            u, w = x0 + 10 + (x1 - x0 - 20) * (i + r.uniform(.2, .8)) / n, r.uniform(5, 13)
            ya, yb = y0 + r.uniform(0, 40), y1 - r.uniform(0, 40)
            me = bpy.data.meshes.new('ray')
            f = lambda q: skew * (q - y0) / (y1 - y0)
            me.from_pydata([(X(u + f(yb)), D(yb), .012), (X(u + f(yb) + w), D(yb), .012), (X(u + f(ya) + w), D(ya), .012), (X(u + f(ya)), D(ya), .012)], [], [(0, 1, 2, 3)])
            geo._uv(me, False)
            me.materials.append(_raymat((colors or (c,))[i % len(colors or (c,))], power))
            geo.link(bpy.data.objects.new('ray noink flat', me))
    if name:
        K.sprite(name, 'drift', (x0 + x1) / 2, (y0 + y1) / 2, o, to=list(to), period=period, bob=[0, 6, 0])
    return o


def chain(K, p, q, sag=10, d=0., size=.05, c='#5a5058'):
    """iron chain between two screen points at depth d (metres), hanging sag units through"""
    with grab() as o:
        g, m = G('chain'), metal(c, .55, .7, .5)
        at = lambda t: (X(p[0] + (q[0] - p[0]) * t), Z(p[1] + (q[1] - p[1]) * t + sag * 4 * t * (1 - t), d))
        L = sum(math.dist(at(i / 20), at((i + 1) / 20)) for i in range(20))
        n = max(3, int(L / (size * 1.75)))
        for i in range(n):
            (xa, za), (xb, zb) = at(i / n), at((i + 1) / n)
            cx, cz, h = (xa + xb) / 2, (za + zb) / 2, size * 1.12
            ux, uz = (xb - xa) / math.dist((xa, za), (xb, zb)), (zb - za) / math.dist((xa, za), (xb, zb))
            if i % 2:
                g.tube([(cx - ux * h, d, cz - uz * h), (cx + ux * h, d, cz + uz * h)], size * .24, m, 5)
            else:
                pts = [(cx + ux * h * math.cos(t) - uz * size * .55 * math.sin(t), d - .008, cz + uz * h * math.cos(t) + ux * size * .55 * math.sin(t)) for t in (k * math.pi / 4 for k in range(9))]
                g.tube(pts, size * .20, m, 4, False)
        g.build()
    return o


def nest(K, x, y, d=0., name=None):
    """a swallow's nest of mud under a beam: three open beaks, straw; (x, y) = its upper middle on the beam. name: the beaks go up and down now and then"""
    X_, z, sets = X(x), Z(y, d), []
    with grab() as o:
        g = G('nest')
        g.sheet(lambda u, v: (X_ + .26 * math.cos(math.pi * (1 + u)) * math.sin(math.pi / 2 * v) ** .8, d - .20 * math.sin(math.pi * u) * math.sin(math.pi / 2 * v), z - .32 + .24 * v ** 1.4), 14, 6, stucco('#8a7060', .4, .2, '#6a5448', .8))
        for i in range(7):
            g.tube([(X_ - .2 + i * .06, d - .16, z - .09), (X_ - .26 + i * .08, d - .22, z - .16 - .02 * (i % 3))], .006, flat('#d8b870'), 3)
        g.build()
    for f in (0, 1):
        with grab() as q:
            g = G('chicks')
            for i, e in enumerate((-.13, 0., .13)):
                h = .05 if (f + i) % 2 else 0.
                g.ball(X_ + e, d - .08, z - .06 + h, .062, flat('#3a4058', .8), 8)
                g.ball(X_ + e, d - .12, z - .09 + h, .042, flat('#e0d0c0', .8), 7)
                g.lathe([(.034, 0), (.010, -.03)], X_ + e, d - .13, z - .02 + h, flat('#f0a038', .6), 6)
                g.lathe([(0, .002), (.024, .002)], X_ + e, d - .13, z - .02 + h, flat('#c8403c', .6), 6)
            g.build()
        sets.append(q)
    wt._frames(K, name, sets, 7, 2, wait=[2., 6.], runs=5)
    return o + sets[0] + sets[1]


def kite(K, x, y, d=0., name=None, c='#d8483c', c2='#f0c850', tilt=.5):
    """a kite caught in the beams: middle (x, y), about 26 u high, a surprised face, a tail with bows; name: the tail stirs in the wind"""
    X_, z = X(x), Z(y, d)
    R2 = lambda a, b: (X_ + a * math.cos(tilt) - b * math.sin(tilt), z + a * math.sin(tilt) + b * math.cos(tilt))
    with grab() as o:
        g, P = G('kite'), [(0, .50), (-.36, .12), (0, -.52), (.36, .12)]
        for i in range(4):
            t = [R2(0, .12), R2(*P[i]), R2(*P[(i + 1) % 4])]
            g.poly([(q[0], d, q[1]) for q in t], cloth(c if i % 2 else c2))
        for p, q in ((P[0], P[2]), (P[1], P[3])):
            g.tube([(R2(*p)[0], d - .012, R2(*p)[1]), (R2(*q)[0], d - .012, R2(*q)[1])], .010, wood('#a8845a'), 4)
        for sd in (-1, 1):
            e = R2(sd * .10, .02)
            g.ball(e[0], d - .02, e[1], .035, flat('#f8f0e0'), 7)
            g.ball(e[0], d - .045, e[1], .016, flat(INK_), 6)
        e = R2(0, -.14)
        g.ball(e[0], d - .02, e[1], .035, flat(INK_), 7)
        g.tube([(R2(.0, .1)[0], d - .02, R2(0, .1)[1]), (X_ + .5, d - .05, z - .5), (X_ + .9, d - .02, z - .3), (X_ + 1.4, d, z + .5)], .005, flat(CREAM), 3)
        g.build()
    e = R2(*P[2])
    with grab() as q:
        g = G('kite tail')
        pts = [(e[0] + .10 * math.sin(i * .9), d - .01, e[1] - .13 * i) for i in range(8)]
        g.tube(pts, .007, flat(CREAM), 3)
        for i in range(1, 8, 2):
            a = pts[i]
            for sd in (-1, 1):
                g.poly([(a[0], a[1] - .01, a[2]), (a[0] + sd * .09, a[1] - .01, a[2] + .05), (a[0] + sd * .09, a[1] - .01, a[2] - .05)], cloth((c2, '#4a86b0', c, '#f0e8d8')[i // 2]))
        g.build()
    if name:
        K.sprite(name, 'sway', U(e[0]), SY(e[1], d), q, amp=9., speed=.55)
    return o + q


def lost_hat(K, x, y, d=0.):
    """a straw hat on a nail in a pile, a card above it: FOUND"""
    X_, z = X(x), Z(y, d)
    with grab() as o:
        g, m = G('lost hat'), flat('#d8b468', .9)
        g.lathe([(0, 0), (.24, .0), (.25, .012), (.13, .03), (.125, .10), (.09, .14), (0, .145)], X_, d - .01, z, m, 20, 'y')
        g.build()
        g = G('hat band')
        g.lathe([(.135, 0), (.133, -.035)], X_, d - .045, z, flat('#b8443c', .8), 20, 'y')
        g.build()
        geo.card(placard(('FOUND',), 150, 60, '#efe2c4', '#3a2a40', font_='PermanentMarker-Regular.ttf', border=False), X_ + .02, z + .40, .46, .18, d - .02, .9, rot=.07, name='found sharp')
    for q in o[:2]:                                              # brims look at us, not away
        for v in q.data.vertices:
            v.co.y = (d - .01) - (v.co.y - (d - .01)) if q is o[0] else v.co.y
    return o


def coins(K, x, y=217, n=26, w=46, h=8, name='coins', c='#f0c050'):
    """thirty years of small change that fell through the boards under the ticket window: glitter in the sand round (x, y); name: three of them blink"""
    r, gl = random.Random(30), []
    with grab() as o:
        g = G('coins noink')
        for i in range(n):
            a, q = r.uniform(0, 6.28), r.random() ** .7
            u, v = x + w / 2 * q * math.cos(a), y + h / 2 * q * math.sin(a)
            g.lathe([(.038, 0), (.038, .008), (0, .010)], X(u), D(v), .004 + .001 * i, metal(c if i % 3 else '#d8d4cc', .25, 0., .1), 8)
            if i % (n // 3) == 1:
                gl.append((u, v))
        g.build()
    for i, (u, v) in enumerate(gl):
        with grab() as q:
            g = G('glint noink')
            for a, b in ((.075, .012), (.012, .075)):
                g.poly([(X(u) - a, D(v) - .05, .06), (X(u), D(v) - .05, .06 - b), (X(u) + a, D(v) - .05, .06), (X(u), D(v) - .05, .06 + b)], emit('#fff0b8', 3, 2.6))
            g.build()
        o += q
        if name:
            K.flicker(f'{name}_{i}', (u - 5, u + 5, v - 6, v + 4), q, 'blink', period=2.6 + .7 * i, duty=.22, phase=.3 * i)
    return o


def heart_pile(K, x=700, y=213, w=52, top=112, c='#6a524c', tide=.92, ray='#ffc48a'):
    """the wide pile: a heart cut into pale wood at y 146 to 176 with N.V. + T.N. in it, and in another hand below: LATE"""
    r = w / 56
    d = D(y) + r
    with grab() as o:
        g = G('wide pile')
        g.lathe([(r * 1.05, -.2), (r * 1.06, tide * .5), (r * 1.04, tide - .05), (r, tide + .05), (r * .98, Z(top, d))], x / 28, d, 0, crust(c, tide, .5, None), 32)
        zt = Z(top, d)
        g.box(x / 28 - r * 1.45, x / 28 + r * 1.45, d - r * 1.12, d + r, zt - .06, zt + .30, wood(hexmix(c, '#120e18', .15), along='x', grime=.5))
        g.box(x / 28 - r * 1.2, x / 28 + r * 1.2, d - r * 1.06, d + r, zt - .26, zt - .06, wood(hexmix(c, '#120e18', .3), along='x', grime=.5))
        for z in (Z(134, D(y)), Z(129, D(y))):
            for i in range(3):
                g.lathe([(r * 1.0, 0), (r * 1.03, .02), (r, .04)], x / 28, d, z + i * .045, wt.manila('#a08a6a'), 28)
        g.build()
        geo.card(_heart(), X(x), Z(165, D(y) - .02), 37 / 28, 46 / 26.63, D(y) - .02, .85, name='heart sharp')
    o += _scour(K, x, d, r)
    return o


def _scour(K, x, d, r):
    with grab() as o:
        g = G('scour noink flat')
        g.poly([(X(x) + r * 1.4 * math.cos(t), d + r * 1.5 * math.sin(t), .006) for t in (i * math.pi / 14 for i in range(28))], flat('#4a3a48', .25, .6))
        g.build()
    return o


@art2d.cached
def _heart():
    from PIL import Image, ImageDraw, ImageFilter
    W, H = 340, 440
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    pts = []
    for i in range(80):
        t = i * math.pi / 40
        pts.append((170 + 10.0 * 16 * math.sin(t) ** 3, 150 - 10.0 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))))
    for off, col, w in ((5, '#2a1c20', 18), (0, '#f8dcb0', 14)):
        d = ImageDraw.Draw(im)
        d.line([(a + off, b + off) for a, b in pts + pts[:2]], fill=col, width=w, joint='curve')
        f = art2d.font('BebasNeue-Regular.ttf', 104)
        d.text((170 + off * .7, 96 + off * .7), 'N. V.', fill=col, font=f, anchor='mm')
        d.text((170 + off * .7, 186 + off * .7), '+T.N.', fill=col, font=f, anchor='mm')
        d.text((178 + off * .7, 372 + off * .7), 'LATE', fill=col, font=art2d.font('RockSalt-Regular.ttf', 80), anchor='mm')
    return im


@art2d.cached
def _heights():
    from PIL import Image, ImageDraw
    im = Image.new('RGBA', (120, 420), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = art2d.font('BebasNeue-Regular.ttf', 46)
    for y, t in ((30, 'OTTO 12'), (124, 'BEA 9'), (222, 'BEA 6'), (300, 'SAM 5'), (384, 'CAT')):
        for o, c in ((3, '#2a1c20'), (0, '#f0d8b0')):
            d.line((2, y + 27 + o, 118, y + 24 + o), fill=c, width=6)
            d.text((10 + o, y + o), t, fill=c, font=f, anchor='lm')
    return im


def heights(K, x, y0=132, y1=194, d=-.32):
    """children's heights cut into a pile, OTTO 12, BEA 9, BEA 6, SAM 5 and the CAT at the bottom, 17 u wide; d = depth of the pile's front (its foot depth minus its radius). Give that pile ray=None, light stripes eat the letters"""
    with grab() as o:
        geo.card(_heights(), X(x), Z((y0 + y1) / 2, d), (y1 - y0) / 26.63 * .272, (y1 - y0) / 26.63, d, .9, name='heights sharp')
    return o


def hatch_ladder(K, x=120, y=214, top=118, lit=True, c='#ffd49a', power=160, d=None, glow=True):
    """iron ladder from the sand up into a hatch full of light in the underside (door `ladder` of bw_under): the frame, the shaft of light, a coat of weed below"""
    d = D(y) + .30 if d is None else d
    zt = Z(top, d)
    with grab() as o:
        g = G('hatch')
        w = .62
        g.quad(X(x) - w, X(x) + w, zt, zt + 1.05, d + .22, emit(c, 3, 1.7) if lit else flat('#6a5a70', .9))
        for i in range(6):                                       # the corner of a striped awning up there
            q0, q1 = X(x) - w + .20 * i, X(x) - w + .20 * (i + 1)
            g.slab([(q0, zt + .92 - .075 * i), (q1, zt + .92 - .075 * (i + 1)), (q1, zt + 1.05), (q0, zt + 1.05)], d + .19, d + .20, emit('#d8685a' if i % 2 else '#fff0d0', 1, 1.0) if lit else flat('#8a5a68' if i % 2 else '#a89aa0'))
        for a, b in ((X(x) - w - .14, X(x) - w), (X(x) + w, X(x) + w + .14)):
            g.box(a, b, d + .02, d + .26, zt - .10, zt + 1.15, wood('#6a4e40', along='z'))
        for z in (zt - .12, zt + 1.05):
            g.box(X(x) - w - .2, X(x) + w + .2, d + .0, d + .28, z, z + .13, wood('#6a4e40', along='x'))
        m = metal('#8a5a44', .6, .8, .5)
        for sd in (-1, 1):
            g.tube([(X(x) + sd * .27, d, 0), (X(x) + sd * .27, d, zt + .95)], .032, m, 6)
        n = int((zt + .9) / .29)
        for i in range(1, n + 1):
            g.tube([(X(x) - .27, d, i * .29), (X(x) + .27, d, i * .29)], .021, m, 5)
        r = random.Random(3)
        for i in range(16):
            q, z = X(x) + r.choice((-.27, .27)) + r.uniform(-.03, .03), r.uniform(.3, .95)
            g.tube([(q, d - .035, z), (q + r.uniform(-.05, .05), d - .05, z - r.uniform(.15, .3))], [.024, .006], leaf('#3c4a28', '#5f6c34'), 4)
        g.build()
        if lit:
            t = light('SPOT', (X(x), d - .5, zt + .9), power, c, .25, spot=58)
            geo.aim(t, (X(x), d - 1.5, 0))
            t.visible_glossy = False
    if lit and glow:
        K.glow(x, y - 30, 52, c, .20)
    return o


def stair_foot(K, x0, x1, y=216, side=1, n=9, top=96, c='#8a7c78'):
    """foot of the stone stair up to Seagate Steps, seen from the side: it climbs to the right (side=1) out of the picture, weed on the lower steps, a rope rail"""
    d, a, b = D(y), X(x0), X(x1)
    H = Z(top, d)
    with grab() as o:
        g = G('stair foot')
        for i in range(n):
            q0, q1 = (a + (b - a) * i / n, b) if side > 0 else (a, b - (b - a) * i / n)
            m = stone(hexmix(c, '#3f4a38', max(0., .45 - .16 * i)), .5 if i < 3 else .8, .7, .4)
            g.box(q0, q1, d + .012 * i, d + 1.7, H * i / n, H * (i + 1) / n, m, skip='kb')
            g.box(q0 - (.03 if side > 0 else 0), q1 + (0 if side > 0 else .03), d - .02 + .012 * i, d + .012 * i, H * (i + 1) / n - .06, H * (i + 1) / n - .004, m)
        for i in range(0, n, 3):
            x = (a + (b - a) * (i + .5) / n) if side > 0 else (b - (b - a) * (i + .5) / n)
            g.tube([(x, d + .12, H * (i + 1) / n), (x, d + .12, H * (i + 1) / n + .9)], .024, iron(), 6)
            if i:
                g.tube([(p + (x - p) * t, d + .12, zq + (H * (i + 1) / n + .85 - zq) * t - .5 * t * (1 - t)) for t in (j / 8 for j in range(9))], .022, wt.manila(), 6)
            p, zq = x, H * (i + 1) / n + .85
        g.build()
    return o


def tideline(K, x0, x1, y=217, n=22, bottle=None, shoe=None):
    """what the last tide left along a line: weed, shells, driftwood, a starfish; bottle, shoe = screen x of a bottle with a letter in it and of a doll's shoe"""
    r, d = random.Random(int(x0) + 4), D(y)
    with grab() as o:
        g = G('tideline noink')
        for i in range(n):
            u, q = X(x0 + (x1 - x0) * (i + r.random()) / n), d + r.uniform(0, .5)
            k = i % 6
            if k in (0, 3):
                for _ in range(3):
                    a = r.uniform(-.25, .25)
                    g.tube([(u + a, q, .02), (u + a + r.uniform(.05, .2), q + .06, .05), (u + a + r.uniform(.2, .4), q + r.uniform(-.1, .1), .02)], [.018, .026, .008], leaf('#3a4426', '#5c5a2c'), 4)
            elif k in (1, 4):
                g.ball(u, q, .03, .055, flat(r.choice(('#f0e4d4', '#e0a898', '#c8b0b8')), .5), 7, rz=.035, ry=.05)
            elif k == 2:
                g.tube([(u, q, .04), (u + .3, q + .05, .06), (u + .55, q, .03)], [.03, .035, .015], wood('#a89a90'), 6)
            else:
                g.poly([(u + (.11 if j % 2 == 0 else .045) * math.cos(j * math.pi / 5), q + (.22 if j % 2 == 0 else .09) * math.sin(j * math.pi / 5), .03) for j in range(10)], flat('#d8704a', .8))
        g.build()
        g = G('found things')
        if bottle:
            x = X(bottle)
            g.lathe([(.075, 0), (.08, .02), (.08, .25), (.03, .33), (.03, .42)], 0, 0, 0, glass('#8ac0a0', .35, dirt=.15), 14)
            g.tube([(0, 0, .04), (0, 0, .24)], .035, flat('#f4e6c4', .8), 8)
            g.lathe([(.026, .40), (.026, .46), (0, .46)], 0, 0, 0, flat('#b8865a'), 8)
            t = 1.25
            g.v = [(x + vx * math.cos(t) + vz * math.sin(t), d + .02 + vy, .085 - vx * math.sin(t) * .8 + vz * math.cos(t)) for vx, vy, vz in g.v]
        n0 = len(g.v)
        if shoe:
            x = X(shoe)
            g.ball(x, d + .03, .035, .085, flat('#c83a48', .3), 10, rz=.045, ry=.05)
            g.lathe([(.042, .03), (.045, .07), (.036, .07)], x - .045, d + .03, 0, flat('#c83a48', .3), 10)
            g.tube([(x - .07, d, .075), (x - .02, d - .025, .085), (x + .01, d + .02, .075)], .009, flat('#c83a48', .3), 4)
        g.build()
    return o


# ================================================================================================= the wheel
ISLANDS = ['HOME', 'GULL ROCK', 'LITTLE MAY', 'SALT ISLE', 'LOST HAT', 'NINE PINES', 'FAR ENOUGH', 'ST. DORA', 'SUGAR KEY', 'THE NOOK', 'NO POST', 'LAST ISLE']
TUBS = ['#c8483f', '#3f7f90', '#d8a03c', '#7a5a90', '#4f8a5c', '#c86a80']
WHEEL_D = 1.15                                                   # depth of the wheel's front ring in metres; gondolas hang before it, the legs stand behind


def _gondola(g, gb, x, z, d, name, c, lit, k=1., detail=True):
    """a tub under a scalloped canopy, hung at (x, z), 1.75 k metres high"""
    c2, body = '#f0e4c8', paint(c, .4, .4, .45, under='#e8dcc0')
    tr, br = paint('#efe2c6', .45, .4, .4, under='#8a6a50'), metal(GOLD, .3, .2, .3)
    m = _iron('#3a5a62')
    P = lambda a, b, h: (x + a * k, d + b * k, z + h * k)
    n0 = len(g.v)
    g.tube([P(-.22, 0, -.34), P(-.10, 0, -.06), P(0, 0, 0), P(.10, 0, -.06), P(.22, 0, -.34)], .026 * k, m, 6)
    g.lathe([(0, -.08 * k), (.075 * k, -.08 * k), (.075 * k, .10 * k), (0, .10 * k)], x, d, z, br, 10, 'y')
    ma, mb = cloth(c, rough=.8), cloth(c2, rough=.8)
    N = 14
    for i in range(N):                                           # the canopy: gores in two colours with a scalloped edge
        t0, t1 = 2 * math.pi * i / N, 2 * math.pi * (i + 1) / N
        e = lambda t, r, h: P(r * math.cos(t), r * .46 * math.sin(t), h)
        q = ma if i % 2 else mb
        for (ra, ha), (rb, hb) in (((.98, -.50), (.62, -.36)), ((.62, -.36), (.08, -.24))):
            g.poly([e(t0, ra, ha), e(t1, ra, ha), e(t1, rb, hb), e(t0, rb, hb)], q, True)
        tm = (t0 + t1) / 2
        g.poly([e(t0, .985, -.50), e(t0 * .75 + t1 * .25, .985, -.58), e(tm, .985, -.61), e(t0 * .25 + t1 * .75, .985, -.58), e(t1, .985, -.50)][::-1], q)
    g.lathe([(.08 * k, -.25 * k), (.05 * k, -.20 * k), (.09 * k, -.14 * k), (0, -.10 * k)], x, d, z, br, 8)
    for a in (-.80, .80):
        for b in (-.22, .22):
            g.tube([P(a, b, -.48), P(a, b, -1.12)], .020 * k, br, 5)
    prof = [(.78, -1.66), (.90, -1.56), (.97, -1.34), (.95, -1.14)]                                                        # the tub: round front, belly
    prev = None
    for h_r in prof:
        ring = [P(h_r[0] * math.copysign(abs(math.cos(t)) ** .55, math.cos(t)), .42 * h_r[0] * math.copysign(abs(math.sin(t)) ** .55, math.sin(t)), h_r[1]) for t in (i * math.pi / 14 for i in range(28))]
        if prev:
            for i in range(28):
                g.poly([prev[i], prev[(i + 1) % 28], ring[(i + 1) % 28], ring[i]], body, True)
        prev = ring
    for i in range(28):                                          # cream lip, dark inside, red bench
        a, b = prev[i], prev[(i + 1) % 28]
        g.poly([(a[0], a[1] - .012 * k, a[2] - .05 * k), (b[0], b[1] - .012 * k, b[2] - .05 * k), (b[0], b[1] - .012 * k, b[2] + .03 * k), (a[0], a[1] - .012 * k, a[2] + .03 * k)], tr)
    g.poly([(a, b, c_ - .10 * k) for a, b, c_ in prev], flat('#4a2430', .8))
    g.box(x - .72 * k, x + .72 * k, d + .20 * k, d + .30 * k, z - 1.2 * k, z - .88 * k, paint('#7c3238', .5, .2, .3))
    g.tube([P(-.92, -.36, -1.10), P(.92, -.36, -1.10)], .018 * k, br, 5)
    if detail:
        y = d - .425 * k
        g.box(x - .62 * k, x + .62 * k, y, y + .03 * k, z - 1.50 * k, z - 1.24 * k, tr)
        g.lathe([(.030 * k, 0), (.045 * k, .03 * k), (0, .05 * k)], x - .75 * k, y + .08 * k, z - 1.40 * k, br, 7, 'y')
    _bulbs(gb, [P(.985 * math.cos(t), .985 * .46 * math.sin(t) - .02, -.55) for t in (math.pi * (1 + (i + .5) / 8) for i in range(8))], lit, (WHITE, AMBER), .038 * k)


def gondola(K, x, y, name='HOME', c=None, d=.45, k=1., lit=False, sway=None, power=12):
    """one gondola of the wheel, hung at the screen point (x, y): 54 u wide, 46 u high (times k), striped canopy, cream lip, an island's name on its front.
    sway = 'name': it is a sprite that swings from its hook. k = 3 gives a near one"""
    with grab() as o:
        g, gb, z = G('gondola'), G('gondola bulbs'), Z(y, d)
        _gondola(g, gb, X(x), z, d, name, c or TUBS[sum(map(ord, name)) % 6], lit, k)
        g.build()
        gb.build()
        geo.card(placard((name,), 260, 56, '#efe2c6', '#7a2c34', font_='Rye-Regular.ttf', border=False, wear=.35, pad=.05), X(x), z - 1.37 * k, 1.18 * k, .23 * k, d - .428 * k, .7, name='island sharp')
        if lit and power:
            light('POINT', (X(x), d - .55 * k, z - .60 * k), power * k * k, '#ffc070', .12 * k).visible_glossy = False
    if sway:
        K.sprite(sway, 'sway', x, y, o, amp=1.6, speed=.4 + .05 * (sum(map(ord, name)) % 4))
    return o


def _wheel(g, gb, xc, zc, R_, d, t0, t1, lit, step=1., back=True, cols=(AMBER, WHITE), bulbs=True, off=0.):
    """the iron of the wheel between the angles t0 and t1 (degrees from straight down, right = positive); off = how far its spokes are turned"""
    q = R_ / 14.29
    m, red, dk = paint('#ddd0b6', .5, .5, .55, under='#8a5a40'), paint('#b2473e', .5, .5, .55, under='#ddd0b6'), paint('#8a94a0', .6, .4, .5, under='#7a5040')
    P = lambda r, t, y: (xc + r * R_ * math.sin(math.radians(t)), y, zc - r * R_ * math.cos(math.radians(t)))
    ang = lambda t: math.radians(t - 90)
    n = max(4, int((t1 - t0) / 3))
    th = max(.35, q)
    ring = lambda r, w, y0, y1, mat, k=1.: g.ring(xc, 0, zc, r * R_ - w * th, r * R_ + w * th, y0, y1, mat, max(4, int(n * k)), ang(t0), ang(t1))
    if back:                                                     # the far twin: thinner, bluer
        for r, w in ((1., .085), (.90, .055), (.62, .055)):
            ring(r, w, d + .95 * th, d + 1.03 * th, dk)
    ring(1., .135, d - .07 * th, d + .07 * th, red)
    ring(.90, .080, d - .05 * th, d + .05 * th, m)
    ring(.62, .080, d - .05 * th, d + .05 * th, red)
    ring(.40, .070, d - .05 * th, d + .05 * th, m, .7)
    T = 15
    k0, k1 = math.ceil((t0 - off) / T - 1e-6), math.floor((t1 - off) / T + 1e-6)
    pts, ptsw = [], []
    for k in range(k0, k1 + 1):
        t = k * T + off
        own = k < k1 or t1 - t > 1e-3
        if own or t1 - t0 >= 359:
            for e in (-.32, .32):                                # twin spokes
                g.tube([P(.10, t + e * 3.5, d), P(.90, t + e, d), P(.995, t + e, d)], [.075 * th, .060 * th, .060 * th], m, 5)
            if back:
                g.tube([P(.10, t, d + 1. * th), P(.995, t, d + 1. * th)], 0.05 * th, dk, 4)
                for r in (.62, .90, 1.):
                    g.tube([P(r, t, d), P(r, t, d + 1. * th)], .042 * th, dk, 4)
                g.tube([P(.62, t, d + .05), P(.90, t, d + .95 * th)], .026 * th, dk, 4)
            pts += [P(r, t, d - .08 * th) for r in [.44 + .028 * j * step for j in range(int(.45 / (.028 * step)))]]
    for k in range(math.floor((t0 - off) / T + 1e-6), math.ceil((t1 - off) / T - 1e-6)):
        a = k * T + off                                               # between two spokes: a pointed arch, a smaller one inside, a rosette, like a cathedral window
        arc = lambda r0, r1, sd, wd, bend: [(r0 + (r1 - r0) * u, a + T / 2 + sd * (T / 2 * wd) * (1 - u ** bend)) for u in [j / 8 for j in range(9)]]
        for r0, r1, wd, w, mat in ((.625, .888, .95, .056, m), (.625, .80, .52, .040, red)):
            for sd in (-1, 1):
                g.tube([P(r, t, d) for r, t in arc(r0, r1, sd, wd, 2.1)], w * th, mat, 4)
        c = P(.838, a + T / 2, d)
        rr = .043 * R_
        c2 = P(.684, a + T / 2, d)
        g.ring(c2[0], 0, c2[2], rr * .76, rr * .96, d - .034 * th, d + .03 * th, m, 14)
        for j in range(4):                                       # quatrefoil under the point
            f = math.pi / 2 * j + math.radians(a + T / 2)
            g.ring(c[0] + rr * .42 * math.cos(f), 0, c[2] + rr * .42 * math.sin(f), rr * .30, rr * .48, d - (.025 + .006 * j) * th, d + (.025 + .006 * j) * th, m, 10)
        pts.append((c[0], d - .06 * th, c[2]))
        for sd in (-1, 1):                                       # lattice in the rim, arches in the two inner rings
            g.tube([P(.905, a + T / 2 + sd * T / 2 * .96, d), P(.99, a + T / 2, d)], .036 * th, m, 4, False)
            g.tube([P(r, t, d) for r, t in arc(.40, .612, sd, .95, 2.1)], .045 * th, m, 4)
            ptsw += [P(r, t, d - .06 * th) for r, t in arc(.625, .888, sd, .95, 2.1)[1:8:max(1, round(step))]]
    st = .034 / R_ * 14.29 * step
    na = int(math.radians(t1 - t0) / st)
    rim = [P(1., t0 + (t1 - t0) * (i + .5) / na, d - .10 * th) for i in range(na)]
    mid = [P(.62, t0 + (t1 - t0) * (i + .5) / (na // 2), d - .08 * th) for i in range(na // 2)]
    if bulbs:
        r = max(.050 * th, .03)
        _bulbs(gb, rim, lit, cols, r)
        _bulbs(gb, pts, lit, (AMBER,), r * .8)
        _bulbs(gb, ptsw, lit, (WHITE, ROSE, WHITE, MINT), r * .72)
        _bulbs(gb, mid, lit, (WHITE,), r * .8)


def wheel(K, x=1500, y=-190, r=400, lit=False, turn=0., span=76, gondolas=True, legs=True, sway=True, names=ISLANDS, d=WHEEL_D, power=230, glow=True, clear=None, ring=True, step=1.):
    """the giant wheel: hub at (x, y), radius r units; only the part within `span` degrees of straight down is built (span=180: all of it, for a wheel seen whole). lit: about 700
    bulbs, three big lamps and a small one in every gondola. turn = degrees; gondolas: twelve, one every 30 degrees, the near ones sprites that swing (sway=True); clear = number of a gondola that is left out; ring=False: only legs
    and gondolas, for a wheel that turns (its iron comes from wheel_segment).
    legs: two lattice legs BEHIND the wheel to the ground at x +- .575 r. Everything in front of a turning wheel (platform, hut) must be a sprite of its own"""
    xc, zc, R_ = X(x), Z(y, d), r / 28
    q = R_ / 14.29
    full = span >= 180
    with grab() as o:
        if legs:
            g, m = G('wheel legs'), _iron('#456f78')
            for e, (dd, w) in enumerate(((d + 1.9 * q, 1.), (d + 3.2 * q, .8))):
                zf = -.05
                for sd in (-1, 1):
                    _lattice(g, (xc + sd * .575 * R_, dd, zf), (xc + sd * .03 * R_, dd, Z(y, d)), .95 * q * w, .55 * q, m if not e else paint('#58707e', .6, .5, .5), 13, .058 * q, .7)
                    if q > .5:
                        g.box(xc + sd * .575 * R_ - .75, xc + sd * .575 * R_ + .75, dd - .5, dd + .6, -3.4, .32, crust('#8a7c7c', .1, .6))
            if not full:
                g.tube([(xc - .40 * R_, d + 1.9 * q, zc - .72 * R_ * 1.0), (xc + .40 * R_, d + 1.9 * q, zc - .72 * R_)], .05 * q, m, 5)
            g.build()
        g, gb = G('wheel'), G('wheel bulbs')
        if ring:
            _wheel(g, gb, xc, zc, R_, d, *((-180, 180) if full else (-span, span)), lit, step, off=turn % 15)
        if y > -28 or full:
            for w, rr, mat in ((-.25, .085, paint('#b2473e')), (-.32, .055, metal(GOLD, .3, .2, .3))):
                g.lathe([(0, w * q), (rr * R_, w * q), (rr * R_, 1.2 * q), (0, 1.2 * q)], xc, d, zc, mat, 24, 'y')
        g.build()
        gb.build()
        if lit and power:
            for t in ((-46, 0, 46) if not full else (-60, 60, 180)):
                light('POINT', (xc + .84 * R_ * math.sin(math.radians(t)), d - 2.6 * q, zc - .84 * R_ * math.cos(math.radians(t))), power * q * q, '#ffc070', .9 * q).visible_glossy = False
    if gondolas:
        for i in range(12):
            t = (i * 30 + turn + 180) % 360 - 180
            if (abs(t) > span + 4 and not full) or i == clear:
                continue
            rr = R_ - 1.36 * q
            px, pz = xc + rr * math.sin(math.radians(t)), zc - rr * math.cos(math.radians(t))
            dg = d - .62 * q
            with grab() as e:
                g = G('gondola pin')
                g.tube([(px, d, pz), (px, dg + .05, pz)], .05 * q, metal('#4a5058', .4, .4, .4), 7)
                g.tube([(px, d - .02, pz), (xc + (R_ - .05) * math.sin(math.radians(t)), d - .02, zc - (R_ - .05) * math.cos(math.radians(t)))], .05 * q, paint('#ddd0b6'), 5)
                g.build()
            o += e
            o += gondola(K, U(px), SY(pz, dg), names[i % len(names)], TUBS[i % 6], dg, q, lit, f'gondola_{i}' if sway else None, 12 if q > .5 else 0)
    if lit and glow:
        for t in (-34, 0, 34):
            K.glow(x + .86 * r * math.sin(math.radians(t)), min(170, y + .86 * r * .95 * math.cos(math.radians(t))), .24 * r, '#ffc068', .17)
    return o


@art2d.cached
def _initials(w=420, h=250, seed=3):
    """forty summers of initials scratched into cream paint"""
    from PIL import Image, ImageDraw
    r, im = random.Random(seed), Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    words = ['B + O', "J.K. '52", 'ANNA', 'I SAW IT', 'P + W', "'61", 'WE DID', 'H + ?', 'LEN']
    x, y = 14, 40
    for t in words:
        f = art2d.font(r.choice(('RockSalt-Regular.ttf', 'BebasNeue-Regular.ttf', 'PermanentMarker-Regular.ttf')), r.randrange(50, 62))
        q = d.textlength(t, font=f)
        if x + q > w - 14:
            x, y = 14 + r.randrange(20), y + 80
        for o, c in ((2, '#fff6e4'), (0, r.choice(('#7a4238', '#4a3440', '#8a5a3a')))):
            d.text((x + o, y + r.uniform(-3, 3) + o), t, fill=c, font=f, anchor='lm')
        x += q + r.randrange(18, 40)
    return im


def cabin(K, x0=330, x1=630, y=246, lit=False, name='HOME', depth=3.4, roof=3.25, seat=.48):
    """the near gondola of bw_gondola, cut open towards us: x0 to x1, the front edge of its bench at screen line y; boarded floor (people stand from about y + 8 to y + 36), red leather
    bench with buttons, brass rail and twisted posts, cream sides with forty summers of initials, a striped valance, a small lamp turned off (lit=True: on), the belly with its name below"""
    a, b, df = X(x0), X(x1), D(y, seat)                          # df = depth of the bench's front
    db, dn, xc = df + .55, df - depth, (X(x0) + X(x1)) / 2
    cr, br, red = paint('#ece0c4', .4, .4, .4, under='#a88a6a'), metal('#c8963c', .28, .12, .25), paint('#a8343a', .35, .12, .25, bump=.05)
    with grab() as o:
        g = G('cabin')
        g.box(a, b, dn, db, -.10, 0, planking('#a07a5c', 9), front=cr)
        n = 10                                                   # back wall: cream panels with brass beads
        for i in range(n):
            p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            g.box(p + .01, q - .01, db, db + .06, 0, 1.02, cr, skip='kb')
            if q < b - 2.0:
                g.box(p + .10, q - .10, db - .025, db, .56, .94, paint('#dccba8', .4, .4, .4))
        for sd, x_ in ((1, a), (-1, b)):                         # the two ends, seen edge on, sloping down towards us
            for k in range(4):
                y0, y1 = db - (depth + .55) * k / 4, db - (depth + .55) * (k + 1) / 4
                g.box(x_ - .10 if sd > 0 else x_ + .01, x_ - .01 if sd > 0 else x_ + .10, y1, y0, 0, (1.02, .98, .90, .78)[k], cr)
        g.tube([(a - .04, db, 1.16), (b + .04, db, 1.16)], .045, br, 8)
        for i in range(25):
            g.tube([(a + (b - a) * i / 24, db, 1.02), (a + (b - a) * i / 24, db, 1.16)], .016, br, 5, False)
        for x_ in (a - .06, b + .06):
            g.tube([(x_, db, 1.16), (x_, dn + .15, .98), (x_, dn + .02, .80), (x_, dn + .02, 0)], .040, br, 8)
        # bench
        w0, w1 = a + .55, b - 2.15
        g.box(w0, w1, df, db - .03, .10, seat - .10, cr)
        m = 9
        for i in range(m):
            p, q = w0 + (w1 - w0) * i / m, w0 + (w1 - w0) * (i + 1) / m
            g.sheet(lambda u, v: (p + .008 + (q - p - .016) * u, df - .05 + .50 * v, seat - .08 + .08 * math.sin(math.pi * min(1., .08 + u * .84)) ** .5 * math.sin(math.pi * min(1., .10 + v * .8)) ** .4), 8, 6, red)
            g.sheet(lambda u, v: (p + .008 + (q - p - .016) * u, db - .05 - .10 * math.sin(math.pi * (.08 + u * .84)) ** .5 * math.sin(math.pi * (.08 + v * .84)) ** .5, seat - .02 + .52 * v), 8, 6, red)
            g.ball((p + q) / 2, db - .145, seat + .24, .022, br, 7)
        g.tube([(w0, db - .06, seat + .52), (w1, db - .06, seat + .52)], .03, br, 6)
        g.box(w0, w1, df - .055, df - .012, seat - .14, seat - .085, br)
        for x_ in (w0, w1):
            g.box(x_ - .05, x_ + .05, df - .06, db - .03, .0, seat + .24, wood('#7a4a34', along='z'))
        # posts, valance, hanger
        for x_, yy in ((a - .02, db + .02), (b + .02, db + .02), (a - .06, dn + .10), (b + .06, dn + .10)):
            g.lathe([(.09, 0), (.09, .08), (.05, .14), (.042, .5), (.042, roof - .25), (.08, roof - .18), (.08, roof)], x_, yy, 0, br, 10)
            for i in range(26):
                t = i * .9
                g.ball(x_ + .040 * math.cos(t), yy + .040 * math.sin(t), .5 + (roof - .85) * i / 26, .022, br, 5)
        k = 18
        for yy, dz in ((db + .05, .0), (dn, .02)):
            for i in range(k):
                p, q = a - .30 + (b - a + .60) * i / k, a - .30 + (b - a + .60) * (i + 1) / k
                c = cloth('#c8443c' if i % 2 else '#f0e4c8', rough=.85)
                g.slab([(p, roof - .10 + dz), (p + (q - p) * .22, roof - .22 + dz), ((p + q) / 2, roof - .27 + dz), (q - (q - p) * .22, roof - .22 + dz), (q, roof - .10 + dz), (q, roof + .16 + dz), (p, roof + .16 + dz)], yy - .012, yy + .012, c)
            g.tube([(a - .32, yy - .03, roof + .16 + dz), (b + .32, yy - .03, roof + .16 + dz)], .035, br, 7)
        mid, rise = (db + dn) / 2, .80                           # the canopy seen from above: gores up to a ridge pole
        for i in range(k):
            p, q = a - .30 + (b - a + .60) * i / k, a - .30 + (b - a + .60) * (i + 1) / k
            c, s0, s1 = cloth('#c8443c' if i % 2 else '#f0e4c8', rough=.85), a + (b - a) * i / k, a + (b - a) * (i + 1) / k
            g.poly([(p, dn, roof + .19), (q, dn, roof + .19), (s1, mid, roof + rise), (s0, mid, roof + rise)], c)
            g.poly([(s0, mid, roof + rise), (s1, mid, roof + rise), (q, db + .05, roof + .17), (p, db + .05, roof + .17)], c)
        g.tube([(a - .1, mid, roof + rise), (b + .1, mid, roof + rise)], .05, br, 8)
        for sd in (-1, 1):
            g.tube([(xc + sd * (b - a) * .42, (db + dn) / 2, roof + rise), (xc + sd * (b - a) * .22, (db + dn) / 2, roof + 1.7), (xc, (db + dn) / 2, roof + 2.4), (xc, (db + dn) / 2, roof + 9)], .09, _iron('#3a5a62'), 8)
        # belly
        prof = [(0, 0), (-.10, -.16), (-.16, -.40), (-.02, -.72), (.35, -.95)]
        for (pa, za), (pb, zb) in zip(prof, prof[1:]):
            g.poly([(a + max(0, pb) * 1.6 - .05, dn + pb, -.10 + zb), (b - max(0, pb) * 1.6 + .05, dn + pb, -.10 + zb), (b - max(0, pa) * 1.6 + .05, dn + pa, -.10 + za), (a + max(0, pa) * 1.6 - .05, dn + pa, -.10 + za)], paint('#c8483f', .4, .35, .45, under='#e8dcc0'), True)
        g.tube([(a - .06, dn - .02, -.05), (b + .06, dn - .02, -.05)], .045, br, 7)
        g.build()
        geo.card(placard((name,), 300, 70, '#efe2c6', '#7a2c34', font_='Rye-Regular.ttf', border=True, wear=.35, pad=.10), xc, -.50, 1.9, .46, dn - .19, .7, name='island sharp')
        g = G('cabin door')
        g.box(b - 1.98, b - .12, db - .05, db - .028, .06, 1.06, paint('#efe4ca', .35, .5, .4, under='#a88a6a'))
        for z in (.30, .85):
            g.box(b - 2.02, b - 1.90, db - .07, db - .05, z, z + .07, br)
        g.lathe([(.05, 0), (.05, .03), (.02, .06), (0, .06)], b - .28, db - .11, .56, br, 10, 'y')
        g.build()
        geo.card(_initials(), b - 1.10, .56, 1.5, .89, db - .056, .6, name='initials sharp')
        g = G('cabin lamp')
        g.tube([(xc, dn + .4, roof + .1), (xc, dn + .4, roof - .42)], .014, br, 5)
        g.lathe([(.03, .14), (.16, .03), (.17, 0)], xc, dn + .4, roof - .58, br, 14)
        g.ball(xc, dn + .4, roof - .59, .075, emit('#ffd08a', 6, 2.3) if lit else flat('#c9c4bc', .2, .6), 10)
        g.build()
        if lit:
            light('POINT', (xc, db - 1.1, roof - .75), 90, '#ffc070', .2)
    if lit:
        K.glow((x0 + x1) / 2, y - 40, 80, '#ffc070', .16)
    return o


def wheel_segment(K, x=1500, y=-190, r=400, lit=True, d=WHEEL_D, step=1.):
    """one twelfth of the wheel (the 30 degrees to the right of straight down from the hub at (x, y)) without gondola, legs and lamps: the picture the game turns twelve times round the hub.
    It owns its left spoke and ends where the next piece's spoke begins, so the pieces meet without a seam. Turn it by 30 degrees each. Returns the objects for K.sprite(name, 'spin', x, y, objects, ...)"""
    with grab() as o:
        g, gb = G('wheel segment'), G('wheel segment bulbs')
        _wheel(g, gb, X(x), Z(y, d), r / 28, d, 0, 30, lit, step)
        g.build()
        gb.build()
    return o


def platform(K, x=1500, w=120, y=218, h=.30, gate=True, open=False, lit=False, name='MIND THE SKY'):
    """loading platform under the lowest gondola: planked, two steps, iron side rails, a little gate in the middle 36 u (door `gondola`), a yellow edge, a stencilled word"""
    a, b, d = X(x - w / 2), X(x + w / 2), D(y)
    m, y2 = _iron(), paint('#d8a83c', .5, .7, .6, under='#8a7a68')
    with grab() as o:
        g = G('platform')
        wt.timbering(g, a, b, d + .02, d + 1.0, h - .05, h, 'y', '#94806f', .30)
        g.box(a, b, d + .04, d + .10, .0, h - .052, wood('#5a4644', along='x'))
        g.box(a, b, d - .0, d + .035, h - .10, h + .004, y2)
        for i in range(14):
            q = a + (b - a) * (i + .5) / 14
            g.slab([(q - .05, h - .095), (q + .01, h - .095), (q + .07, h - .005), (q + .01, h - .005)], d - .008, d - .002, flat('#3a3038'))
        g.box(X(x - 20), X(x + 20), d - .26, d - .01, 0, h * .5, wood('#94806f', along='x'))
        zr = h + .95
        for sd in (-1, 1):
            e0, e1 = X(x + sd * 21), X(x + sd * w / 2)
            for q in (e0, (e0 + e1) / 2, e1 - sd * .05):
                g.tube([(q, d + .10, h), (q, d + .10, zr)], .026, m, 6)
                g.ball(q, d + .10, zr + .04, .045, paint(GOLD, .35, .4, .3, metal=.3), 8)
            for z in (h + .16, h + .55, zr):
                g.tube([(e0, d + .10, z), (e1, d + .10, z)], .020 if z < zr else .028, m, 5)
            for i in range(1, 9):
                q = e0 + (e1 - e0) * i / 9
                g.tube([(q, d + .10, h + .16), (q, d + .10, h + .55)], .010, m, 4, False)
        if gate:
            r = paint('#b8443c', .4, .5, .5, under='#e8dcc0')
            c0, c1 = X(x - 20), X(x + 20)
            f = (lambda t: (c0 + (c1 - c0) * t * .25, d + .12 + t * 1.2)) if open else (lambda t: (c0 + (c1 - c0) * t, d + .06))
            for z in (h + .12, h + .82):
                g.tube([(*f(0), z), (*f(1), z)], .022, r, 5)
            for i in range(5):
                g.tube([(*f(i / 4), h + .12), (*f(i / 4), h + .82 + (.10 * math.sin(math.pi * i / 4)))], .013, r, 4)
            g.tube([(*f(i / 10), h + .82 + .10 * math.sin(math.pi * i / 10)) for i in range(11)], .018, r, 5)
        g.build()
        if name:
            geo.card(placard((name,), 250, 50, '#efe2c4', '#2f5a6a', font_='BowlbyOne-Regular.ttf', border=False, pad=.05), X(x + w * .335), h + .75, .33 * w / 28, .24, d + .055, .8, name='platform word sharp')
        if lit:
            g = G('platform bulbs')
            _bulbs(g, _along([(a, d + .02, zr + .02), (X(x - 21), d + .02, zr + .02)], .22) + _along([(X(x + 21), d + .02, zr + .02), (b, d + .02, zr + .02)], .22), True, (AMBER, WHITE))
            g.build()
    return o


def wheel_hut(K, x=1610, y=217, w=60, lit=False, open=True, power=45, name=None, glow=True):
    """drive hut of the wheel: striped boards, tin roof, THE WHEEL at y 130 to 146, a wide hatch with the big lever (red knob), a bell, a stool with a cushion, a kettle; rules on the door side"""
    a, b, d, back = X(x - w / 2), X(x + w / 2), D(y), 1.3
    wall, tr, H = [paint(q, .55, .5, .6, under='#8a6a58') for q in ('#3f7f86', '#e2d6bc')], paint('#b2473e', .5, .5, .5, under='#e2d6bc'), 2.62
    zs, zt = .98, 2.06
    w0, w1 = a + .22, b - .22
    with grab() as o:
        g = G('wheel hut')
        n = 9
        for i in range(n):
            q0, q1, c = a + (b - a) * i / n, a + (b - a) * (i + 1) / n, wall[i % 2]
            g.box(q0 + .003, q1 - .003, d - .004 * (i % 2), d + .05, 0, zs - .06, c, skip='k')
            g.box(q0 + .003, q1 - .003, d - .004 * (i % 2), d + .05, zt + .04, H, c, skip='k')
        for q0, q1 in ((a, w0), (w1, b)):
            g.box(q0, q1, d - .002, d + .05, zs - .06, zt + .04, wall[1], skip='k')
        for q in (a, b - .05):
            g.box(q, q + .05, d + .05, d + back, 0, H, wall[0])
        for q0, q1, z0, z1 in ((a - .03, a + .06, 0, H), (b - .06, b + .03, 0, H), (w0 - .05, w1 + .05, zt, zt + .07)):
            g.box(q0, q1, d - .04, d + .02, z0, z1, tr)
        g.box(w0 - .08, w1 + .08, d - .16, d + .10, zs - .06, zs, wood('#a07a58'))
        room = roomwall('#c89a6a', '#ffb45c', 1.0 if lit else .05, .8, 2.3)
        g.quad(a + .05, b - .05, 0, H, d + back - .02, room)
        g.box(a + .06, b - .06, d + .3, d + back - .03, 0, .06, wood('#6a5048'))
        # tin roof with a flag of smoke pipe
        z1 = H + .02
        g.prism([(d - .28, z1), (d + back + .1, z1 + .34), (d + back + .1, z1 + .40), (d - .28, z1 + .06)][::1], a - .16, b + .16, corrugated('#a8583f', rust=.6))
        g.tube([(b - .3, d + .8, z1), (b - .3, d + .8, z1 + .72)], .05, iron(), 8)
        g.lathe([(.10, 0), (.10, .03), (0, .12)], b - .3, d + .8, z1 + .74, iron(), 9)
        # inside: the drive with its big gear, the lever, bell, kettle
        gx, gz = (w0 + w1) / 2 + .28, 1.52
        g.ring(gx, 0, gz, .27, .36, d + .74, d + .80, metal('#5a6a74', .4, .4, .4), 24)
        for i in range(12):
            t = i * math.pi / 6
            g.box(gx + .38 * math.cos(t) - .035, gx + .38 * math.cos(t) + .035, d + .745, d + .795, gz + .38 * math.sin(t) - .035, gz + .38 * math.sin(t) + .035, metal('#5a6a74', .4, .4, .4))
        for i in range(3):
            t = i * math.pi / 3
            g.tube([(gx - .28 * math.cos(t), d + .77, gz - .28 * math.sin(t)), (gx + .28 * math.cos(t), d + .77, gz + .28 * math.sin(t))], .025, metal('#5a6a74', .4, .4, .4), 5)
        lx = (w0 + w1) / 2 - .28
        g.box(lx - .10, lx + .10, d + .28, d + .52, .85, 1.10, iron())
        g.tube([(lx, d + .40, 1.05), (lx - .16, d + .34, 1.78)], .030, chrome(), 7)
        g.ball(lx - .165, d + .33, 1.83, .075, paint('#d8382c', .2, .1, .1), 12)
        g.lathe([(.05, 0), (.10, .02), (.115, .07), (.09, .14), (.03, .17), (.035, .20), (0, .21)], w1 - .18, d - .04, zs, paint('#4f7fa8', .35, .6, .4, under='#2a2a30'), 12)
        g.tube([(w1 - .09, d - .04, zs + .07), (w1 - .02, d - .04, zs + .13)], .015, paint('#4f7fa8'), 5)
        g.lathe([(.09, 0), (.08, .05), (.04, .11), (0, .13)], b + .10, d - .02, 1.75, brass(), 12)
        g.tube([(b + .02, d, 1.95), (b + .10, d - .02, 1.98), (b + .10, d - .02, 1.88)], .014, iron(), 5)
        g.build()
        g = G('wheel sign')
        z = Z(138, d - .1)
        g.box(a - .04, b + .04, d - .09, d - .045, z - .30, z + .30, paint('#2f4f62', .5, .4, .4, under='#e2d6bc'))
        g.build()
        text('THE WHEEL', X(x), z, .36, paint('#f0d48a', .4, .25, .3), 'Rye-Regular.ttf', d - .10, .015, width=(b - a) * .92)
        geo.card(placard(('ONE TURN 25c', 'IF IT STOPS', 'WAVE'), 240, 170, '#efe2c4', '#7a2c34', wear=.5), (a + b) / 2, .50, 1.05, .70, d - .012, .8, name='rules sharp')
        if lit:
            g = G('hut lamp')
            g.lathe([(.02, .18), (.14, .05), (.15, .02)], lx + .1, d + .6, 2.02, paint('#2f6a4c'), 12)
            g.ball(lx + .1, d + .6, 2.03, .06, emit('#ffd08a', 6, 2.4), 9)
            _bulbs(g, _along([(a - .1, d - .30, z1 + .02), (b + .1, d - .30, z1 + .02)], .20), True, (AMBER, WHITE))
            g.build()
            light('POINT', (lx + .1, d + .55, 1.9), power, '#ffb860', .1)
            light('POINT', (X(x), d - .8, 2.4), power, '#ffc070', .2).visible_glossy = False
        if name:
            K.flicker(name, (x - w, x + w, 100, 270), o, 'buzz', every=[6., 15.])
    if lit and glow:
        K.glow(x, y - 48, 46, '#ffc070', .17)
    return o


# ================================================================================================= bandstand, posts, barge
def music_stand(g, x, d, z, sheet=True, s=1., flip=1):
    """wire music stand, 1.2 m high, a page pegged down with a clothes peg"""
    m = metal('#3a3f4a', .4, .2, .3)
    for i in range(3):
        t = 2.1 * i + .4
        g.tube([(x, d, z + .25 * s), (x + .22 * s * math.cos(t), d + .22 * s * math.sin(t), z)], .011, m, 4)
    g.tube([(x, d, z + .2 * s), (x, d, z + .92 * s)], .013, m, 5)
    g.poly([(x - .24 * s, d - .02, z + .90 * s), (x + .24 * s, d - .02, z + .90 * s), (x + .24 * s, d + .10, z + 1.20 * s), (x - .24 * s, d + .10, z + 1.20 * s)], m)
    if sheet:
        g.poly([(x - .20 * s, d - .035, z + .92 * s), (x + .20 * s, d - .035, z + .92 * s), (x + .20 * s, d + .075, z + 1.23 * s), (x - .20 * s, d + .075, z + 1.23 * s)], flat('#f4ecd8', .9))
        for i in range(4):
            q = i * .065 + .05
            g.poly([(x - .17 * s, d - .04 + q * .37, z + (.92 + q) * s), (x + .17 * s, d - .04 + q * .37, z + (.92 + q) * s), (x + .17 * s, d - .037 + q * .37, z + (.935 + q) * s), (x - .17 * s, d - .037 + q * .37, z + (.935 + q) * s)], flat('#8a7a80'))
        g.box(x + .10 * s, x + .13 * s, d + .04, d + .08, z + 1.16 * s, z + 1.27 * s, flat('#d8b070'))


def _chair(g, x, d, z, m, ang=0.):
    n0 = len(g.v)
    g.box(x - .20, x + .20, d - .18, d + .18, z + .42, z + .46, m)
    for sx in (-.17, .17):
        g.tube([(x + sx, d - .15, z), (x + sx, d - .15, z + .42)], .016, m, 5)
        g.tube([(x + sx, d + .16, z), (x + sx, d + .16, z + .46), (x + sx * .95, d + .22, z + .92)], .016, m, 5)
    for q in (.62, .74, .86):
        g.box(x - .17, x + .17, d + .185 + (q - .62) * .1, d + .205 + (q - .62) * .1, z + q - .025, z + q + .025, m)
    g.turn(ang, x, d, n0)


def bandstand(K, x=850, y=218, lit=False, w=196, power=210, board=('LAST WALTZ', '11.55'), cardigan=True, name=None, glow=True, chase=False):
    """the bandstand: eight iron posts, a tin roof like a tea cosy (eaves at y 112, top at y 48), a boarded floor on a red and cream skirt, music stands, chairs, a cardigan over one of them,
    a cello case, the chalk board LAST WALTZ 11.55 at y 150 to 166. lit: eaves full of bulbs and a warm lamp inside. w = width of its eaves in units"""
    rx, d0 = (w / 2 - 9) / 28, D(y)
    ry = rx * .52
    dc, xc, zf, ze = d0 + ry, X(x), .46, 3.72
    m, gold, red, cr = _iron('#457c78'), paint(GOLD, .35, .4, .3, under='#6a4a38', metal=.3), paint('#b2473e', .5, .5, .5, under='#e2d6bc'), paint('#e2d6bc', .5, .5, .55, under='#8a6a58')
    at = lambda i, k=1., z=0.: (xc + rx * k * math.cos(math.pi * (i + .5) / 4), dc + ry * k * math.sin(math.pi * (i + .5) / 4), z)
    with grab() as o:
        g = G('bandstand floor')
        for i in range(8):
            a, b = at(i), at(i + 1)
            if a[1] < dc + .1 or b[1] < dc + .1:
                n = 9 if abs(a[0] - b[0]) > .8 * rx * .7 else 6
                for j in range(n):
                    p, q = [tuple(a[e] + (b[e] - a[e]) * t for e in (0, 1)) for t in (j / n, (j + 1) / n)]
                    c = red if j % 2 else cr
                    g.poly([(p[0], p[1], 0), (q[0], q[1], 0), (q[0], q[1], zf - .05), (p[0], p[1], zf - .05)][::1], c)
                g.tube([(a[0], a[1] - .02, zf - .04), (b[0], b[1] - .02, zf - .04)], .045, m, 6)
        g.poly([at(i, 1., zf) for i in range(8)], planking('#a08470', 9, .0))
        k = .30                                                  # steps in the middle
        g.box(xc - .55, xc + .55, d0 - .02 - .0, d0 + .30, 0, zf * .5, wood('#a08470'))
        g.build()
        g = G('bandstand iron')
        for i in range(8):
            a, b = at(i, .985), at(i + 1, .985)
            g.lathe([(.10, 0), (.10, .10), (.055, .16), (.045, .30), (.045, ze - zf - .75), (.08, ze - zf - .70), (.08, ze - zf - .64), (.05, ze - zf - .60), (.05, ze - zf)], a[0], a[1], zf, m, 8)
            c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            front = c[1] < d0 + .3
            L = lambda t, z: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z)
            for sd in (0, 1):                                    # lace under the eaves: a scroll in every corner and a pointed arch
                f = (lambda t: t) if not sd else (lambda t: 1 - t)
                g.tube([L(f(t), z) for t, z in ((.02, ze - .85), (.07, ze - .55), (.20, ze - .34), (.36, ze - .26), (.5, ze - .16))], [.024, .024, .02, .018, .02], m, 5)
                g.tube([L(f(t), z) for t, z in ((.05, ze - .30), (.13, ze - .20), (.17, ze - .32), (.11, ze - .38), (.09, ze - .30))], .011, gold, 4)
            g.tube([L(0, ze - .10), L(1, ze - .10)], .030, m, 5)
            if not front:
                for z in (zf + .12, zf + .82):
                    g.tube([L(0, z), L(1, z)], .022, m, 5)
                for j in range(1, 9):
                    g.tube([L(j / 9, zf + .12), L(j / 9, zf + .82)], .010, m, 4, False)
            else:                                                # the front: two short railings beside the steps
                for t0, t1 in ((0, .24), (.76, 1)):
                    for z in (zf + .12, zf + .82):
                        g.tube([L(t0, z), L(t1, z)], .022, m, 5)
                    for j in range(1, 4):
                        t = t0 + (t1 - t0) * j / 4
                        g.tube([L(t, zf + .12), L(t, zf + .82)], .010, m, 4, False)
                    t = t1 if t0 == 0 else t0
                    g.tube([L(t, zf), L(t, zf + .92)], .028, m, 6)
        g.build()
        g = G('bandstand roof')                                  # eight gores that swing in and out like a tea cosy
        prof = [(1.10, 0.), (.98, .16), (.74, .44), (.56, .84), (.40, 1.24), (.18, 1.50), (.06, 1.70)]
        c1, c2 = metal('#5f9d90', .55, .3, .5, m=.4), metal('#cfc4a8', .6, .3, .5, m=.2)
        for i in range(8):
            for (ka, za), (kb, zb) in zip(prof, prof[1:]):
                a, b, c, e = at(i, ka, ze + za), at(i + 1, ka, ze + za), at(i + 1, kb, ze + zb), at(i, kb, ze + zb)
                h = lambda p, q, t: tuple(p[j] + (q[j] - p[j]) * t for j in range(3))
                g.poly([a, h(a, b, .5), h(e, c, .5), e], c1)
                g.poly([h(a, b, .5), b, c, h(e, c, .5)], c2)
            g.tube([at(i, k_, ze + z_ + .01) for k_, z_ in prof], .026, m, 5)
            a, b = at(i, 1.10), at(i + 1, 1.10)                  # a scalloped edge
            if min(a[1], b[1]) < dc:
                n = 8
                for j in range(n):
                    p = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - .01)
                    q = [p(j / n), p((j + .5) / n), p((j + 1) / n)]
                    g.poly([(*q[0], ze + .02), (*q[0], ze - .10), (*q[1], ze - .19), (*q[2], ze - .10), (*q[2], ze + .02)], red if j % 2 else cr)
        g.lathe([(.16, 0), (.20, .08), (.10, .20), (.05, .34), (.10, .44), (.03, .56), (.02, .95), (0, 1.0)], xc, dc, ze + 1.66, gold, 12)
        zl = ze + 2.42                                           # a lyre turns in the wind
        for sd in (-1, 1):
            g.tube([(xc + sd * p, dc, zl + q) for p, q in ((.02, 0), (.14, .06), (.17, .18), (.10, .32), (.16, .44))], .018, gold, 5)
        for q in (-.05, 0, .05):
            g.tube([(xc + q, dc, zl + .04), (xc + q, dc, zl + .32)], .006, gold, 3)
        g.tube([(xc - .11, dc, zl + .32), (xc + .11, dc, zl + .32)], .014, gold, 4)
        g.build()
        # the orchestra has just gone out
        g, ch = G('bandstand things'), wood('#7a5240', along='z')
        spots = [(-.62, .34), (-.30, .58), (.10, .62), (.44, .50), (.68, .30)]
        for i, (p, q) in enumerate(spots):
            px, py = xc + p * rx, dc + q * ry
            _chair(g, px, py, zf, ch, (.3, .1, -.05, -.2, -.35)[i])
            if i != 2:
                music_stand(g, px + (.36 if p < 0 else -.36), py - .55, zf, i != 3)
        if cardigan:
            px, py, cd = xc + spots[2][0] * rx, dc + spots[2][1] * ry, cloth('#d8707a')
            g.sheet(lambda u, v: (px - .24 + .48 * u, py + .15 - .05 * math.sin(math.pi * u) - .02 * math.sin(u * 14), zf + .40 + .54 * v + .015 * math.sin(u * 9)), 10, 4, cd)
            for sd in (-1, 1):
                g.tube([(px + sd * .22, py + .18, zf + .90), (px + sd * .30, py + .12, zf + .66), (px + sd * .27, py + .08, zf + .34)], [.05, .05, .035], cd, 6)
            for i in range(4):
                g.ball(px + .01, py + .075, zf + .50 + i * .11, .018, flat('#f4ecd8'), 6)
        kx, ky = xc + .30 * rx, dc - .35 * ry                    # a cello case with labels, lying against a post
        g.build()
        g = G('cello case')
        cx, cy = at(6)[0] * .0 + xc + rx * .80, dc - ry * .10
        for zz, rr, h in ((zf + .26, .27, .5), (zf + .72, .21, .4)):
            g.lathe([(0, -.10), (rr * .92, -.10), (rr, -.06), (rr, .06), (rr * .92, .10), (0, .10)], cx, cy, zz, paint('#4a3440', .5, .5, .4), 18, 'y')
        g.slab([(cx - .07, zf + .8), (cx + .07, zf + .8), (cx + .055, zf + 1.36), (cx - .055, zf + 1.36)], cy - .09, cy + .09, paint('#4a3440', .5, .5, .4))
        for i, (p, z_) in enumerate(((-.09, .20), (.08, .34), (-.02, .70))):
            g.box(cx + p - .055, cx + p + .055, cy - .112, cy - .106, zf + z_ - .035, zf + z_ + .035, flat(('#e8c04a', '#5a9ab8', '#e07a5a')[i], .8))
        g.build()
        if board:
            bd, bx = d0 + .02, X(x - w * .27)
            z = Z(158, bd)
            g = G('waltz board')
            g.box(bx - .98, bx + .98, bd - .03, bd + .02, z - .40, z + .40, wood('#7a5238'))
            for sd in (-1, 1):
                g.tube([(bx + sd * .7, bd, z + .40), (bx + sd * .62, bd + .06, ze - .16)], .008, steel(), 4)
            g.build()
            geo.card(placard(board, 330, 134, '#26333c', '#f4ecd8', font_='PermanentMarker-Regular.ttf', border=False, wear=.5, pad=.06), bx, z, 1.84, .70, bd - .036, .85, name='waltz sharp')
    pts = []
    for i in range(3, 8):
        a, b = at(i, 1.10, ze - .17), at(i + 1, 1.10, ze - .17)
        if min(a[1], b[1]) < dc - .05:
            pts += _along([(a[0], a[1] - .03, a[2]), (b[0], b[1] - .03, b[2])], .21)
    ribs = [tuple(at(i, k_, ze + z_ + .05)[j] - (.03 if j == 1 else 0) for j in range(3)) for i in (4, 5, 6, 7) for k_, z_ in ((.86, .30), (.65, .64), (.48, 1.04), (.29, 1.37))]
    with grab() as q:
        g = G('bandstand bulbs')
        _bulbs(g, ribs, lit, (AMBER,), .045)
        if not (lit and chase):
            _bulbs(g, pts, lit, (WHITE, AMBER), .045)
        g.build()
        if lit:
            g = G('bandstand lamp')
            g.lathe([(.02, .40), (.02, .12), (.20, .06), (.22, 0)], xc, dc, ze - .72, gold, 12)
            g.ball(xc, dc, ze - .74, .12, emit('#ffd08a', 6, 2.2), 10)
            g.build()
            if power:
                light('POINT', (xc, dc - .3, ze - 1.0), power, '#ffbc68', .25)
                light('POINT', (xc, d0 - 1.3, ze - .9), power * .7, '#ffc070', .4).visible_glossy = False
    if lit and chase:
        for k in range(3):
            with grab() as e:
                g = G('eave bulbs')
                _bulbs(g, pts[k::3], True, (WHITE,), .045)
                g.build()
            K.flicker(f'{name or "band"}_{k}', geo.bounds(e, 4), e, 'chase', step=k, steps=3, period=.8)
            q += e
    if lit and glow:
        K.glow(x, y - 50, w * .42, '#ffc068', .20)
    return o + q


HATS = [('#c8483c', '#f0e4c8'), ('#3a6a9a', '#e8c04a'), ('#4f8a5c', '#f0e4c8'), ('#d87a9a', '#7a4a80'), ('#e0903a', '#3a6a7a')]


def knit_hat(g, x, d, z, r=.19, c='#c8483c', c2='#f0e4c8', s=1.):
    """a knitted hat with a pompom over a post of radius r whose top is at height z (the prop mooring_post: r .19, top .60, its middle .17 m behind its foot)"""
    a, b, R_ = cloth(c, rough=1.), cloth(c2, rough=1.), r * 1.12
    g.lathe([(R_, -.16), (R_ * 1.12, -.15), (R_ * 1.13, -.05), (R_ * 1.02, -.04)], x, d, z, b, 16)
    prof = [(R_ * 1.02, -.04), (R_ * 1.03, .03), (R_ * .98, .10), (R_ * .84, .17), (R_ * .58, .23), (.02, .26)]
    for i, (p, q) in enumerate(zip(prof, prof[1:])):
        g.lathe([(p[0], p[1] * s), (q[0], q[1] * s)], x, d, z, b if i == 2 else a, 16)
    for i in range(16):
        t = i * math.pi / 8
        g.tube([(x + R_ * 1.13 * math.cos(t), d + R_ * 1.13 * math.sin(t), z - .15), (x + R_ * 1.14 * math.cos(t), d + R_ * 1.14 * math.sin(t), z - .05)], .012, b, 3)
    g.ball(x + .01, d, z + .30 * s, .075, b, 9)


def mooring(K, x, y=217, hat=0, rope=True, h=.62):
    """an iron mooring post that somebody has knitted a hat for; hat = number of its colours (0 to 4), None = bareheaded. For posts that rooms.json does not place"""
    d = D(y) + .19
    with grab() as o:
        g = G('mooring post')
        g.lathe([(.18, 0), (.15, .06), (.13, h - .16), (.20, h - .10), (.20, h - .04), (.15, h), (0, h)], X(x), d, 0, metal('#3a3a44', .5, .5, .5), 16)
        if rope:
            for i in range(4):
                g.lathe([(.138, 0), (.168, .02), (.168, .035), (.138, .055)], X(x), d, .16 + i * .055, wt.manila(), 14)
            g.tube([(X(x) + .15, d, .2), (X(x) + .34, d + .1, .04), (X(x) + .5, d + .5, .02)], .024, wt.manila(), 6)
        if hat is not None:
            knit_hat(g, X(x), d, h, .20, *HATS[hat % 5])
        g.build()
    return o


def hat(K, x, y=222, i=0):
    """only the knitted hat, for the prop mooring_post of rooms.json at (x, y). The prop is drawn over the picture: use this only where the prop's own picture leaves room, else mooring()"""
    with grab() as o:
        g = G('knit hat')
        knit_hat(g, X(x), D(y) + .17, .60, .19, *HATS[i % 5])
        g.build()
    return o


def brass_strip(K, x, y=200, w=64, words=('HIGH WATER, 1953,', 'AND WE DANCED'), d=None):
    """engraved brass strip wired to the rail, two lines, middle (x, y)"""
    d = D(213) - .05 if d is None else d
    with grab() as o:
        z = Z(y, d)
        g = G('brass strip')
        g.box(X(x) - w / 56, X(x) + w / 56, d - .012, d, z - .24, z + .24, brass())
        g.build()
        geo.card(placard(tuple(words), 420, 88, '#c89a48', '#3a2418', border=False, wear=.2, pad=.03), X(x), z, w / 28 * .97, .45, d - .016, .4, name='strip sharp')
    return o


def barge(K, x, y=232, k=1., lit=False, arm=(150, -250), hook=60, name=None, flip=False, d=None, power=60, **move):
    """the salvage barge CRANE & DAUGHTER behind the rail: black hull 330 u long, a glazed cab 90 u wide (its floor 30 u above the waterline y, so with y 232 it stands at y 125 to 200), winch drum,
    a lattice arm whose tip lies at (x + arm) and leaves the picture above, a hook `hook` units below it. k = size (far away: k .3, y 158). name: it drifts (to, period)"""
    d = 3.2 if d is None else d
    X_, z0, f = X(x), Z(y, d), -1 if flip else 1
    bl, rust, cr = paint('#24222c', .5, .5, .5, under='#7a4632'), metal('#7a4a38', .6, .9, .6), paint('#cfc3a6', .5, .6, .7, under='#7a4632')
    P = lambda a, b, h: (X_ + f * a * k, d + b * k, z0 + h * k)
    L, H = 5.9, 1.05
    with grab() as o:
        g = G('barge hull')
        out = [(-L, .55), (-L + .35, 0.), (L - 1.0, 0.), (L, .62)]
        top = [(-L, 1.0), (L - .2, 1.0), (L + .1, 1.24)]
        sil = [P(-L + .5, 0, -.4), P(L - 1.1, 0, -.4), P(L - .1, 0, .55), P(L + .12, 0, H + .16), P(L - .9, 0, H), P(-L, 0, H), P(-L, 0, .45)]
        g.slab([(q[0], q[2]) for q in (sil if not flip else sil[::-1])], d - .0, d + 2.4 * k, bl)
        box = lambda a0, a1, b0, b1, h0, h1, m: g.box(min(P(a0, 0, 0)[0], P(a1, 0, 0)[0]), max(P(a0, 0, 0)[0], P(a1, 0, 0)[0]), d + b0 * k, d + b1 * k, z0 + h0 * k, z0 + h1 * k, m)
        box(-L - .05, L - .7, -.06, .0, H - .10, H + .03, rust)
        box(-L + .4, L - 1.0, -.012, .0, .0, .16, paint('#6a2c2c', .6, .6, .7))
        for i in range(8):                                       # tyres along her side
            a = -L + .9 + i * 1.42
            if i not in (3, 4):
                g.ring(P(a, 0, 0)[0], 0, z0 + .52 * k, .16 * k, .30 * k, d - .16 * k, d - .02 * k, flat('#1a181e', .95), 14)
        # cab: 3.2 m wide glass box over an iron plinth
        c0, c1, zf = -1.6, 1.6, H
        box(c0, c1, .2, 1.9, zf, zf + .62, cr)
        box(c0 - .06, c1 + .06, .14, 1.96, zf + .60, zf + .68, rust)
        box(c0 - .14, c1 + .14, .05, 2.05, zf + 2.62, zf + 2.78, cr)
        box(c0 + .02, c1 - .02, 1.80, 1.86, zf + .66, zf + 2.62, roomwall('#a88a68', '#ffb45c', 1. if lit else .05, 0., 4.))
        for i in range(6):
            a = c0 + .04 + (c1 - c0 - .08) * i / 5
            box(a - .035, a + .035, .20, .26, zf + .66, zf + 2.64, cr)
        box(c0, c1, .20, .25, zf + 1.92, zf + 1.98, cr)
        for i in range(5):
            a0, a1 = c0 + .10 + (c1 - c0 - .08) * i / 5, c0 - .02 + (c1 - c0 - .08) * (i + 1) / 5
            g.quad(min(P(a0, 0, 0)[0], P(a1, 0, 0)[0]), max(P(a0, 0, 0)[0], P(a1, 0, 0)[0]), z0 + (zf + .68) * k, z0 + (zf + 2.6) * k, d + .235 * k, glass('#a8c8d0', .25, dirt=.18))
        g.lathe([(.20 * k, 0), (.22 * k, .5 * k)], P(-.7, 1.1, 0)[0], d + 1.1 * k, z0 + (zf + .7) * k, wood('#6a4a38'), 10)       # stool, levers, a thermos, a photograph
        for i in range(3):
            g.tube([P(.5 + i * .2, .8, zf + .7), P(.45 + i * .22, .7, zf + 1.35)], .022 * k, chrome(), 5)
            g.ball(*P(.45 + i * .22, .7, zf + 1.38), .05 * k, flat(('#d8382c', '#e8c040', '#3a3a44')[i], .3), 8)
        g.build()
        g = G('barge crane')
        yel = paint('#c8963a', .5, .8, .7, under='#7a4632')
        base = P(2.35, 1.0, H)
        g.lathe([(.85 * k, 0), (.85 * k, .22 * k), (.70 * k, .30 * k), (.70 * k, .62 * k), (0, .62 * k)], base[0], base[1], base[2], rust, 18)
        g.lathe([(.34 * k, -.55 * k), (.34 * k, .55 * k)], P(3.9, 1.0, 0)[0], d + 1.0 * k, z0 + (H + .5) * k, wt.manila('#8a7a68'), 12, 'y')
        tip = (X(x + f * arm[0]), base[1], Z(y + arm[1], base[1]))
        p0 = (base[0], base[1], base[2] + .55 * k)
        _lattice(g, p0, tip, .85 * k, .34 * k, yel, 16, .045 * k, .9)
        apex = P(1.2, 1.0, 4.6)
        for b in (-.3, .3):
            g.tube([(p0[0], p0[1] + b * k, p0[2]), apex], .05 * k, yel, 5)
            g.tube([P(.3, 1. + b, H + 2.8), apex], .05 * k, yel, 5)
            g.tube([apex, (tip[0], tip[1] + b * .3 * k, tip[2])], .016 * k, flat(INK_), 4)
        g.lathe([(0, -.2 * k), (.24 * k, -.2 * k), (.18 * k, 0), (.24 * k, .2 * k), (0, .2 * k)], tip[0], tip[1], tip[2], rust, 12, 'y')
        if hook:
            hx, hz = tip[0] + .22 * k * f, tip[2] - hook / 26.63
            for e in (-.05, .05):
                g.tube([(hx + e * k, tip[1], tip[2]), (hx + e * k, tip[1], hz)], .014 * k, flat(INK_), 4)
            g.box(hx - .16 * k, hx + .16 * k, tip[1] - .1 * k, tip[1] + .1 * k, hz - .38 * k, hz, yel)
            g.tube([(hx + a * k, tip[1], hz - b * k) for a, b in ((0, .38), (0, .55), (.16, .68), (.14, .86), (-.02, .92), (-.16, .82), (-.17, .70))], [.05 * k] * 5 + [.04 * k, .02 * k], rust, 7)
        for a in (-L + .5, -L + 2.2):                            # hatch coamings, a coil, washing on a wire
            box(a, a + 1.2, .5, 1.6, H, H + .32, rust)
        g.tube([P(-L + .2, .3, H), P(-L + .2, .3, H + 1.7)], .03 * k, iron(), 5)
        g.tube([P(-L + .2, .3, H + 1.65), P(-3.4, .28, H + 1.35), P(-1.6, .3, H + 1.8)], .008 * k, flat(CREAM), 3)
        g.build()
        g = G('barge washing noink')
        for i, (a, kd, c) in enumerate(((-4.9, 'shirt', '#c8d0d8'), (-4.2, 'sock', '#c84a40'), (-3.9, 'sock', '#c84a40'), (-3.1, 'towel', '#e8c868'))):
            n0 = len(g.v)
            garment(g, 0, 0, 0, kd, c)
            q = P(a, .28, H + 1.48 + .08 * (i in (0, 3)))
            g.v[n0:] = [(q[0] + vx * k, q[1] + vy * k, q[2] + vz * k) for vx, vy, vz in g.v[n0:]]
        g.build()
        g = G('barge name board')
        g.box(min(P(-1.9, 0, 0)[0], P(1.9, 0, 0)[0]), max(P(-1.9, 0, 0)[0], P(1.9, 0, 0)[0]), d + .02 * k, d + .07 * k, z0 + (H + 2.80) * k, z0 + (H + 3.42) * k, paint('#3a3844', .5, .6, .6, under='#7a4632'))
        for a in (-1.5, 1.5):
            g.tube([P(a, .1, H + 2.7), P(a, .6, H + 2.75), P(a, .1, H + 3.3)], .025 * k, iron(), 4)
        g.build()
        text('CRANE & DAUGHTER', X_, z0 + (H + 3.11) * k, .38 * k, flat('#cfc0a4', .9), 'AlfaSlabOne-Regular.ttf', d + .012 * k, .004, 0., width=3.55 * k, name='roof name')
        text('CRANE & DAUGHTER', P(-2.45, 0, 0)[0], z0 + .60 * k, .40 * k, flat('#a89c8c', .9), 'AlfaSlabOne-Regular.ttf', d - .012, .004, 0., width=5.0 * k, name='hull name')
        if lit:
            g = G('barge lamps')
            g.ball(*P(-.3, 1.0, zf + 2.35), .10 * k, emit('#ffd08a', 6, 2.3), 9)
            g.ball(*P(-L + .2, .3, H + 1.78), .07 * k, emit('#ff5a48', 6, 2.4), 8)
            g.ball(tip[0], tip[1], tip[2] + .32 * k, .08 * k, emit('#ff5a48', 6, 2.4), 8)
            g.build()
            if power:
                light('POINT', P(-.3, .8, zf + 2.1), power * k * k, '#ffc070', .15 * k)
    if name:
        K.sprite(name, 'drift', x, y, o, **{**dict(to=[10, 0], period=30, bob=[1.2, 5.5, .4]), **move})
    elif lit:
        K.glow(x, y - 70 * k, 50 * k, '#ffc070', .14)
    return o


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
        lamp(K, x, lit=i < 3, power=90)
    for x in xs[2::2]:
        hook_pole(K, x)
    for i in range(1, 9):
        lamp_string(K, xs[i], xs[i + 1], lit=i < 6, colors=FAIR if i == 5 else None)
    person('townc', X(250), D(250), 0, 'idle', 1)


def sheet_entrance(K):
    _back(K)
    deck(K)
    paving(K, 0, 250, 150)
    balustrade(K, 8, 132, broken=(1,))
    flagpole(K, 38, 'town')
    flagpole(K, 101, 'suit', h=5.2)
    beach_stair(K, 172, 52)
    ticket_house(K, 300)
    arch(K, 400, 620, lit=False)
    dune(K, 214, 219, 2.0, .26, lean=.6)
    dune(K, 402, 219, 1.8, .22, lean=.4)
    person('townd', X(470), D(232), 0, 'idle', 1)


def sheet_entrance_open(K):
    _back(K, True)
    deck(K, wet=.7)
    gate(K, 14, 74, open=True)
    ticket_house(K, 200, open=True, card=None)
    arch(K, 300, 520, lit=True, bunting=True)
    shelter(K, 582, lit=True)
    person('townd', X(410), D(232), 0, 'idle', 1)


def sheet_gate(K):
    _back(K)
    deck(K)
    paving(K, 300, 640, 150, side=-1)
    gate(K, 20, 84, turnstiles=2)
    rail(K, 160, 286, mends=None)
    flagpole(K, 176, 'pier')
    flagpole(K, 262, None)
    poster(K, 460, 170, 30, D(217) + .08)
    tally_panel(K, 420, 510)
    shelter(K, 350)
    steps(K, 530, 620, 3)


def _dim(K):
    """light of the sheets: under the pier, daylight only from the slit behind"""
    rig.sky('#4a4470', '#e8a890', '#4a3a50', .34)
    o = light('AREA', (X(K.W / 2), -14., 9.), 900, '#c8b0d8', 20., size_y=5.)
    o.visible_glossy = False
    geo.aim(o, (X(K.W / 2), 0., .6))


def sheet_under(K):
    wt._sky(K, '#ff9a78', '#ffd9a0', 110, 150)
    wt.surface(K, 0, K.W, 150, 212, 'evening', z=-.05, live=False, path=(330, 60), refl=.4, c='#b88a94')
    beach(K)
    underside(K)
    feet(K, 270, 370, name='feet')
    piles(K, [28, 90, 196, 258, 352, 420, 505, 566, 622], 178, .15, 134, haze='#c88a80', k=.45, ray=None, shells=False, tide=.6)
    piles(K, [58, 230, 316, 470, 600], 197, .22, 128, haze='#7a5468', k=.35, power=.25, braces=False)
    piles(K, [392], 212, .30, 100)
    piles(K, [176], 212, .30, 100, ray=None)
    hatch_ladder(K, 112)
    heart_pile(K, 290)
    crossbeam(K, 420, 640)
    piles(K, [448, 566], 214, .28, 126)
    stair_foot(K, 588, 640)
    nest(K, 507, 127, D(213) - .12, 'nest')
    kite(K, 356, 92, .9, 'kite')
    chain(K, (176, 126), (264, 128), 26, .2)
    chain(K, (450, 128), (450, 190), 0, -.42)
    lost_hat(K, 393, 150, D(212) - .30)
    heights(K, 178, 132, 190, D(212) - .31)
    coins(K, 344, 216)
    tideline(K, 460, 600, 217, bottle=522, shoe=548)
    person('towna', X(420), D(240), 0, 'idle', 1)
    wt._show(K, feet=4)


def sheet_under_bulbs(K):
    wt._sky(K, '#1a1f50', '#3f3a74', 110, 150)
    wt.surface(K, 0, K.W, 150, 212, 'night', z=-.05, live=False)
    beach(K, colors=(AMBER, ROSE, MINT), power=.06, c='#7a6468')
    underside(K, colors=(AMBER, AMBER, WHITE, ROSE, MINT), power=1.5)
    piles(K, [28, 90, 196, 258, 352, 420, 505, 566, 622], 178, .15, 134, haze='#2a2a58', k=.5, ray=None, shells=False, tide=.6)
    piles(K, [150, 316, 470], 197, .22, 128, haze='#2a2a58', k=.25, ray=ROSE, braces=True)
    piles(K, [60, 392, 560], 212, .30, 100, ray=AMBER, power=.5)
    hatch_ladder(K, 230, c='#ffc070')
    person('towna', X(440), D(240), 0, 'idle', 1)


def _dim_night(K):
    """light of the sheets: under the pier at night"""
    rig.sky('#2a2e68', '#3a3a70', '#2a2040', .40)
    o = light('AREA', (X(K.W / 2), -14., 9.), 500, '#a898e0', 20., size_y=5.)
    o.visible_glossy = False
    geo.aim(o, (X(K.W / 2), 0., .6))


def sheet_wheel(K):
    _back(K, True)
    deck(K, wet=.7)
    rail(K, 0, 252, mends=None)
    wheel(K, 330, -190, 400, lit=True)
    platform(K, 330, lit=True)
    wheel_hut(K, 440, lit=True)
    person('townb', X(520), D(236), 0, 'idle', 1)
    wt._show(K)


def sheet_wheel_dark(K):
    _back(K)
    deck(K)
    wheel(K, 330, -190, 400, ring=False)                     # the turning wheel: legs in the picture, twelve times the same piece as a sprite
    for i in (-3, -2, -1, 0, 1, 2):
        M = Matrix.Translation((X(330), 0, Z(-190, WHEEL_D))) @ Matrix.Rotation(math.radians(-30 * i), 4, 'Y') @ Matrix.Translation((-X(330), 0, -Z(-190, WHEEL_D)))
        for e in wheel_segment(K, 330, -190, 400, lit=False):
            e.matrix_basis = M @ e.matrix_basis
    platform(K, 330, open=True)
    wheel_hut(K, 440)
    person('townb', X(260), D(236), 0, 'idle', 1)
    wt._show(K)


def sheet_band(K):
    _back(K, True)
    barge(K, 440, 232, lit=True)
    deck(K, wet=.7)
    rail(K, 235, 640, mends={2: 'oar'})
    bandstand(K, 130, lit=True)
    mooring(K, 262, 219, 0)
    mooring(K, 600, 219, 3)
    brass_strip(K, 330)
    person('townc', X(410), D(240), 0, 'idle', 1)


def sheet_band_dusk(K):
    _back(K)
    barge(K, 250, 158, .30, arm=(48, -70), hook=20)
    deck(K)
    rail(K, 250, 640, mends=None)
    bandstand(K, 130)
    mooring(K, 262, 219, 1)
    wheel(K, 520, 70, 88, lit=False, span=180, step=2.6, sway=False)
    gondola(K, 380, 60, 'LITTLE MAY', k=2.4, d=-.2, lit=True)


def sheet_cabin(K):
    wt._sky(K, '#141a48', '#4a3f74', -30, 230)
    cabin(K, 170, 470, lit=True)
    person('townb', X(300), D(262), 0, 'idle', 1)
    person('townc', X(345), D(264), 0, 'idle', 1, flip=True)


def sheet_rays(K):
    beach(K, ray=None)
    rays(K, 0, 420, 226, 330)
    rays(K, 440, 640, 226, 330, colors=(AMBER, ROSE, MINT))
    tideline(K, 20, 300, 217)
    for i, x in enumerate((420, 470, 520)):
        mooring(K, x, 222, hat=None)
        hat(K, x, 222, i)
    a, b = string_x(24)                                      # x 361 to 424
    hook_pole(K, a)
    hook_pole(K, b)
    lamp_string(K, a, b, lit=True)


for _f, _l, _k_ in ((sheet_rail, _dusk, DUSK), (sheet_rail_night, _night, NIGHT), (sheet_entrance, _dusk, DUSK), (sheet_entrance_open, _night, NIGHT), (sheet_gate, _dusk, DUSK), (sheet_wheel, _night, NIGHT), (sheet_wheel_dark, _dusk, DUSK), (sheet_band, _night, NIGHT), (sheet_cabin, _night, NIGHT), (sheet_band_dusk, _dusk, DUSK), (sheet_under, _dim, DUSK), (sheet_rays, _dusk, DUSK), (sheet_under_bulbs, _dim_night, NIGHT)):
    _f.light, _f.look = _l, _k_
