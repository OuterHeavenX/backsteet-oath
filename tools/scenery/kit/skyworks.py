"""Skyline of the ironworks and of the night city: furnaces, ovens, halls and smoke; lit towers, roof signs, searchlights, the elevated.

Same rules as kit.skyline, so that Strip can place them: fn(g, x, r, k, y=0., **options). x in metres, r = own random numbers,
w = width in units, top = screen line of the highest part, y = metres behind the plane of the layer, z = height of the foot in metres.
k = size: .62 = the row right behind a street, .44 the next, .3 far off. Works stand with their foot on the yard, towers reach far down.

  yard(K, 128)                                      ground of a works from the horizon at line 128 down to the lower edge, with rails
  st.at(300, blast_furnace, top=0, y=8.)            a furnace whose foot shows at line 145 (214 - 8.65 * y)
  st.at(300, night_tower, w=60, top=10, kind='deco', neon=CYAN)
Lamps: power = watts of real light on the things around; 0 leaves only what glows by itself. lit = 0: nobody at work, lights out.
"""
import math
import random

import bpy
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from scn import core, geo, post
from scn import shade as mats
from scn.all import *
from scn.shade import Sh, cached
from . import art2d
from .skyline import ztop
from .skyport import halo, signal

HOT, EMBER = '#ff9a40', '#e8683a'
MAGENTA, CYAN, YELLOW, VIOLET, WARM, RED, WHITE = '#ff4ab0', '#4ae0ff', '#f8e040', '#c070ff', '#ffd29a', '#ff4038', '#e4eeff'
_V = 1                                                       # change it when a painter below changes (pictures are kept in .cache)
IR = lambda: metal('#343c48', .6, .30, .45, .5)
ST_ = lambda: metal('#5b6775', .55, .35, .6, .5)
RU = lambda: metal('#6a5149', .65, .7, .75, .5)


# ================================================================================================= small helpers
@cached
def _film(path, a=1., e=1.):
    """painted light: a picture with transparency that glows by itself and is not lit by the set"""
    s = Sh('film')
    im = s.n('ShaderNodeTexImage', interpolation='Linear', extension='CLIP')
    im.image = mats.image(path)
    s.t.links.new(s.n('ShaderNodeUVMap').outputs[0], im.inputs[0])
    em = s.n('ShaderNodeEmission', {'Color': im.outputs[0], 'Strength': e})
    tr, mx = s.n('ShaderNodeBsdfTransparent'), s.n('ShaderNodeMixShader', {0: s.mul(im.outputs[1], a)})
    s.t.links.new(tr.outputs[0], mx.inputs[1])
    s.t.links.new(em.outputs[0], mx.inputs[2])
    s.t.links.new(mx.outputs[0], s.out.inputs[0])
    s.m.cycles.emission_sampling = 'NONE'
    s.m['glow'] = '#ffffff'
    return s.m


def _quad(name, pts, m, seen=False):
    """one textured face through four corners (from the lower left, counter-clockwise); seen = shows in wet ground"""
    me = bpy.data.meshes.new(name)
    me.from_pydata(pts, [], [(0, 1, 2, 3)])
    geo._uv(me, False)
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    link(o)
    o.visible_diffuse, o.visible_glossy = False, seen
    return o


def _lamp(x, y, z, power, color=HOT, size=.25):
    if power > 0:
        o = light('POINT', (x, y, z), power, color, size)
        o.visible_glossy = False


def _on(c, e, cam, lit=1., off='#2b2a34'):
    return emit(c, e * lit, cam * min(1.15, lit)) if lit > 0 else flat(off, .5)


def _slab(g, pts, y0, y1, m):
    """outline [(x, z)] in any order of turning"""
    q = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
    g.slab(pts if q > 0 else pts[::-1], y0, y1, m)


def _bx(g, x0, x1, *a, **k):
    g.box(min(x0, x1), max(x0, x1), *a, **k)


def _truss(g, p, q, w, m, n=8, t=.012, y=(0.,), posts=False):
    """flat lattice girder from p to q = (x, z), w wide, one at every depth in y"""
    (x0, z0), (x1, z1) = p, q
    l = math.hypot(x1 - x0, z1 - z0) or 1.
    nx, nz = -(z1 - z0) / l * w / 2, (x1 - x0) / l * w / 2
    at = lambda f, s_: (x0 + (x1 - x0) * f + nx * s_, z0 + (z1 - z0) * f + nz * s_)
    for d in y:
        for s_ in (-1, 1):
            a, b = at(0, s_), at(1, s_)
            g.tube([(a[0], d, a[1]), (b[0], d, b[1])], t, m, 5)
        for i in range(n):
            s_ = 1 if i % 2 else -1
            a, b = at(i / n, s_), at((i + 1) / n, -s_)
            g.tube([(a[0], d, a[1]), (b[0], d, b[1])], t * .6, m, 4)
            if posts:
                a, b = at(i / n, -1), at(i / n, 1)
                g.tube([(a[0], d, a[1]), (b[0], d, b[1])], t * .5, m, 4)


def _deck(g, x0, x1, y0, y1, z, m, e, lamps=0, c=WARM):
    """steel gallery with a railing in front and lamps under its edge"""
    g.box(x0, x1, y0, y1, z - .035 * e, z, m)
    for q in (.08, .16):
        g.box(x0, x1, y0 + .002, y0 + .010, z + q * e - .008 * e, z + q * e, m)
    n = max(2, int((x1 - x0) / (.18 * e)))
    for i in range(n + 1):
        u = x0 + (x1 - x0) * i / n
        g.box(u - .006 * e, u + .006 * e, y0, y0 + .012, z, z + .16 * e, m)
    for i in range(lamps):
        g.ball(x0 + (x1 - x0) * (i + .5) / lamps, y0 - .02, z - .05 * e, .022 * e, emit(c, 7, 3.2), 6)


def _ringdeck(g, x, y, z, r0, r1, m, e, n=24):
    """round gallery with a railing"""
    g.lathe([(r0, -.035 * e), (r1, -.035 * e), (r1, 0), (r0, 0)], x, y, z, m, n, smooth=False)
    for q in (.08, .16):
        g.lathe([(r1 - .006, q * e - .008 * e), (r1, q * e - .008 * e), (r1, q * e), (r1 - .006, q * e)], x, y, z, m, n)
    for i in range(n):
        a = 2 * math.pi * i / n
        if math.sin(a) < .3:
            u, v = x + (r1 - .004) * math.cos(a), y + (r1 - .004) * math.sin(a)
            g.box(u - .005 * e, u + .005 * e, v - .005, v + .005, z, z + .16 * e, m)


def _legs(g, x, y, z0, z1, w, d, m, t=.03, n=3, spread=1.35):
    """trestle: four legs that lean together, cross-braced"""
    f = lambda q: (w / 2) * (spread + (1 - spread) * q)
    for v in (y, y + d):
        for s_ in (-1, 1):
            g.tube([(x + s_ * f(0), v, z0), (x + s_ * f(1), v, z1)], t, m, 5)
        for i in range(n):
            a, b = i / n, (i + 1) / n
            za, zb = z0 + (z1 - z0) * a, z0 + (z1 - z0) * b
            g.tube([(x - f(b), v, zb), (x + f(b), v, zb)], t * .6, m, 4)
            for s_ in (-1, 1):
                g.tube([(x - s_ * f(a), v, za), (x + s_ * f(b), v, zb)], t * .4, m, 4)


PER = 1024 / 28.                                              # metres after which a layer repeats: random cells and noise must do so, too


def _cells(s, u, cw):
    """(place inside the cell 0..1, number of the cell) for a row of cells about cw metres wide that repeats with the layer"""
    n = max(1, round(PER / cw))
    cu = s.ma('DIVIDE', u, PER / n)
    return s.fract(cu), s.ma('MODULO', s.add(s.floor(cu), n * 8.), n)


def _ring(s):
    """coordinates for noise that repeats with the layer: x runs round a ring as long as the layer"""
    p, R = s.xyz(s.uv()), PER / (2 * math.pi)
    a = s.mul(p[0], 1 / R)
    return s.vec(s.mul(s.ma('COSINE', a), R), s.mul(s.ma('SINE', a), R), p[1])


@cached
def panes(lit='#ffc070', lit2='#ff8a3a', dark='#2a3442', rib='#1e242e', cw=.09, ch=.11, on=.8, e=1.5, seed=0., axis='x', bar=.14):
    """steel window with many small panes, lit from inside, a few broken or painted over. axis = 'y' for a glass roof that runs into the depth"""
    s = Sh('panes')
    p = s.xyz(s.pos())
    (fu, iu), cv = _cells(s, p[0 if axis == 'x' else 1], cw), s.ma('DIVIDE', p[2], ch)
    fv = s.fract(cv)
    fr = s.mx(s.gt(s.absv(s.sub(fu, .5)), .5 - bar / 2), s.gt(s.absv(s.sub(fv, .5)), .5 - bar / 2))
    wn = s.n('ShaderNodeTexWhiteNoise', {'Vector': s.vec(iu, s.floor(cv), seed)}, noise_dimensions='3D')
    rc = s.xyz(wn.outputs[1])
    big = s.noise(s.vec(s.ma('DIVIDE', iu, 7.), s.ma('DIVIDE', s.floor(cv), 9.), seed), 1.3, 2)
    k = s.mul(s.mul(s.lt(wn.outputs[0], on), s.inv(fr)), s.mul(s.add(.55, s.mul(rc[1], .55)), s.smooth(big, .28, .66, .45, 1.25)))
    col = s.mix(fr, s.mix(rc[2], lin(dark), lin(hexmix(dark, '#8a9ab0', .4))), lin(rib))
    return s.pbr(col, s.mixf(fr, .18, .7), emit=s.mix(rc[0], lin(lit), lin(lit2)), estr=s.mul(k, e))


# ================================================================================================= painted fire and smoke
@art2d.cached
def _smokepic(light, dark, hot, side, seed, lean, w0, w1, reach, v=_V):
    from scn.skypaint import fractal, smooth
    W, H, r, rng = 352, 480, random.Random(seed), np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    n1, n2, n3 = (fractal(W, H, a, b, rng, 4, .6) - .5 for a, b in ((8, 11), (8, 11), (20, 28)))
    ux, uy, S = xx + n1 * 42 + n3 * 14, yy + n2 * 42 + n3 * 14, np.zeros((H, W), np.float32)
    kk = 7. / (W * .16)
    for i in range(120):
        t = (i + r.random()) / 120
        half = (w0 + (w1 - w0) * t ** .75) * W / 2
        q = max(5., half * r.uniform(.42, .72))
        px = W * (.5 - .34 * lean + .68 * lean * t ** 1.35) + r.uniform(-1, 1) * max(0, half - q * .7)
        py = H * (1 - .93 * t) - 4
        d = ((ux - px) ** 2 + (uy - py) ** 2) / (q * q)
        S += np.expm1(kk * q * np.sqrt(np.clip(1 - d, 0, 1)))
    F = np.log1p(S) / kk
    from scipy import ndimage as nd
    A, B = nd.gaussian_filter(F, 1.6), nd.gaussian_filter(F, 9.)
    gy, gx = (.6 * a + 1.1 * b for a, b in zip(np.gradient(A), np.gradient(B)))
    ln = np.sqrt(gx ** 2 + gy ** 2 + .7)
    nx, ny, up = -gx / ln, -gy / ln, 1 - yy / H
    lc, dc, hc, sc = (post.rgbf(c) for c in (light, dark, hot, side))
    c = dc + (lc - dc) * smooth(-.35, .85, -ny * .8 + n3 * .5 + up * .25)[..., None]
    c = c + (sc - c) * (smooth(.05, .95, nx + ny * .35 + n3 * .4) * .62)[..., None]
    c = c + (hc - c) * (smooth(-.55, .75, ny + .25 + n3 * .5) * smooth(reach, 0, up + n1 * .2) * .95)[..., None]
    al = smooth(1.5, 9., F) * (1 - smooth(.52, .98, up + n1 * .35)) * smooth(0, .02, up)
    return Image.fromarray((np.clip(np.concatenate([c, al[..., None]], -1), 0, 1) * 255 + .5).astype(np.uint8))


def plume(x, z, h, y=-.1, light='#8c99b2', dark='#3b475f', hot='#ff9c58', side='#e08a70', lean=-.6, a=.9, seed=1, w=None, w0=.10, w1=.62, reach=.5, e=1.):
    """painted smoke that rises h metres from (x, z), lit from below by fire (hot, up to share `reach` of its height) and by the last sun
    from the right (side). lean = where the wind takes it (-1 left .. 1 right), w0, w1 = width at foot and top, seed = another shape"""
    W = w or h * .73
    m = _film(_smokepic(light, dark, hot, side, seed, round(lean, 2), w0, w1, reach), a, e)
    x0 = x - W * (.5 - .34 * lean)
    return _quad('smoke noink flat', [(x0, y, z - .008 * h), (x0 + W, y, z - .008 * h), (x0 + W, y, z + h), (x0, y, z + h)], m)


@art2d.cached
def _flamepic(seed, c0, c1, c2, v=_V):
    from scn.skypaint import fractal, smooth
    W, H, rng = 96, 176, np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v, u = 1 - yy / (H - 1), xx / (W - 1) * 2 - 1
    n = fractal(W, H, 3, 5, rng, 4, .6) - .5
    d = np.abs(u + n * 1.1 * v + .22 * np.sin(v * 5 + seed) * v) / (.60 * np.clip(1 - v, 0, 1) ** .75 * smooth(-.05, .22, v) + .012)
    q = np.clip(d * .8 + v * .35, 0, 1)[..., None]
    a_, b_, c_ = (post.rgbf(c) for c in (c0, c1, c2))
    c = np.where(q < .45, a_ + (b_ - a_) * q / .45, b_ + (c_ - b_) * (q - .45) / .55)
    return Image.fromarray((np.clip(np.concatenate([c, smooth(1.15, .55, d)[..., None]], -1), 0, 1) * 255 + .5).astype(np.uint8))


def flame(x, y, z, h=.5, seed=1, w=None, glow=.3, a=.95, cols=('#fff2b8', '#ffa838', '#f05020')):
    """open flame that stands on (x, y, z), h metres high, with its glow in the air"""
    W = w or h * .55
    _quad('flame noink flat', [(x - W / 2, y, z), (x + W / 2, y, z), (x + W / 2, y, z + h), (x - W / 2, y, z + h)], _film(_flamepic(seed % 7, *cols), a, 1.9))
    if glow:
        halo(x, z + h * .4, h * 1.15, hexmix(cols[1], cols[2], .55), glow * .8, y - .02, 1.9)


@art2d.cached
def _castpic(seed, v=_V):
    """what one sees through the open side of a cast house: fire, posts, a ladle under its crane, men"""
    r, W, H = random.Random(seed), 960, 200
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    a = np.zeros((H, W, 3), np.float32) + post.rgbf('#3a1512')
    s_ = r.uniform(.40, .60) * W
    for cx, cy, rx, ry, c, k in ((s_, 170, 460, 170, '#e0541c', .9), (s_, 178, 250, 120, '#ff9a34', .95), (s_, 186, 120, 64, '#ffe08a', 1.),
                                 (W * .1, 190, 170, 80, '#d8561e', .7), (W * .9, 190, 190, 90, '#e0641e', .75)):
        d = np.clip(1 - np.hypot((xx - cx) / rx, (yy - cy) / ry), 0, 1) ** 1.2 * k
        a += (post.rgbf(c) - a) * d[..., None]
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    d, k = ImageDraw.Draw(im), '#200c10'
    d.rectangle((0, 18, W, 30), fill=k)
    for i in range(0, W, 26):
        d.line((i, 30, i + 13, 46, i + 26, 30), fill=k, width=4)
    d.rectangle((0, 44, W, 50), fill=k)
    lx = s_ + r.choice((-1, 1)) * 92
    d.line((lx, 46, lx, 74), fill=k, width=5)
    d.polygon([(lx - 38, 74), (lx + 38, 74), (lx + 28, 134), (lx - 28, 134)], fill=k)
    d.line((lx, 78, s_, 92, s_ - (lx - s_) * .06, 188), fill='#fff4c0', width=9, joint='curve')
    d.ellipse((s_ - 46, 176, s_ + 46, 200), fill='#fff0b0')
    for i in range(70):
        q, t = r.uniform(0, 6.28), r.random() ** .6 * 105
        px, py = s_ + math.cos(q) * t, 178 - abs(math.sin(q)) * t
        d.ellipse((px - 1.6, py - 1.6, px + 1.6, py + 1.6), fill='#ffe9a0')
    for i in range(6):
        u, h = r.uniform(.05, .95) * W, r.uniform(60, 70)
        if abs(u - s_) > 60:
            d.ellipse((u - 9, H - h - 16, u + 9, H - h + 2), fill=k)
            d.rounded_rectangle((u - 12, H - h, u + 12, H + 9), 8, fill=k)
            d.line((u, H - h + 14, u + r.choice((-1, 1)) * 34, H - h + r.uniform(0, 34)), fill=k, width=6)
    for i in range(9):
        u = i * W / 8
        d.rectangle((u - 9, 0, u + 9, H), fill='#140a10')
    return im.convert('RGBA')


# ================================================================================================= the works
def yard(K, line=128., near=402., z=0., c='#3a3f4c', tracks=(152, 166, 184, 203), k=.62, wet=.42, name='yard noink'):
    """ground of a works from the horizon at screen line `line` to line `near`: cinders, oily puddles that mirror the sky and rails at
    the screen lines `tracks`. Like skyport.sea it runs across the whole layer; everything else of the layer stands on it"""
    s = Sh('cinders')
    uv = s.vm('MULTIPLY', _ring(s), (1., 1., .42))
    L = K.W / core.S
    n, f = s.noise(uv, .8, 6, .6), s.noise(uv, 26., 2, .8)
    col = s.mix(s.smooth(n, .30, .72), lin(shade(c, -.35)), lin(c))
    col = s.mix(.45, col, s.times(col, s.mix(f, (.35,) * 3, (1.7,) * 3)))
    pud = s.smooth(s.noise(s.vm('MULTIPLY', _ring(s), (.55, .55, .55)), 1.15, 3, .5), 1.0 - wet, 1.03 - wet)
    col = s.mix(pud, col, lin('#141a26'))
    m = s.pbr(col, s.mixf(pud, .85, .07), normal=s.bump(s.mul(f, s.inv(pud)), .4, .02), spec=.6)
    g = G(name)
    g.quadz(-300 / core.S, L + 300 / core.S, D(near), D(line), z, m)
    sl, ra, e = wood('#3a3034', grime=.6), metal('#8a93a4', .22, .35, .3), k / .62
    for t in tracks:
        d, q = D(t), .45 * e
        u = -300 / core.S
        while u < L + 300 / core.S:
            g.box(u, u + .10 * e, d - q * 1.5, d + q * 1.5, z + .004, z + .035 * e, sl)
            u += L / round(L / (.30 * e))
        for v in (d - q, d + q):
            g.box(-300 / core.S, L + 300 / core.S, v - .022 * e, v + .022 * e, z + .036 * e, z + .085 * e, ra)
    g.build()


def blast_furnace(g, x, r, k, y=0., top=0, z=0., side=1, stoves=3, lit=1., label='MARTHA', smoke=.85, power=60.):
    """blast furnace: skip hoist, gas pipes, dust catcher, hot stoves with their chimney, and the cast house where the iron runs. About 1.6
    times as wide as high, x = the furnace itself, side = -1 mirrors it. The men give their furnaces names (label)"""
    H = ztop(top, y) - z
    e, A, V = H / 5.4, (lambda u: x + side * u * H), (lambda t: z + t * H)
    st, dk, ru, co = ST_(), IR(), RU(), corrugated('#56626e', .05 * e, .55, .7)
    lampm = _on(WARM, 7, 3.2, lit)
    R = lambda u0, u1: tuple(sorted((A(u0), A(u1))))
    # the shaft
    g.lathe([(.100 * H, 0), (.100 * H, .12 * H), (.135 * H, .24 * H), (.135 * H, .29 * H), (.082 * H, .66 * H), (.082 * H, .72 * H), (.045 * H, .79 * H), (.045 * H, .84 * H)], x, y, z, ru, 28)
    for i in range(9):
        t = .31 + i * .04
        q = (.135 - (.053) * (t - .29) / .37) * H
        g.lathe([(q, 0), (q + .010 * H, 0), (q + .010 * H, .010 * H), (q, .012 * H)], x, y, V(t), dk, 28)
    g.lathe([(.122 * H, .176 * H), (.130 * H, .180 * H), (.130 * H, .196 * H), (.124 * H, .200 * H)], x, y, z, _on('#ffb050', 5, 3., lit), 28)
    g.lathe([((.168 + .016 * math.cos(a * math.pi / 4)) * H, (.222 + .016 * math.sin(a * math.pi / 4)) * H) for a in range(9)], x, y, z, st, 26)
    for i in range(9):                                                                       # blast pipes with their peep holes
        a = math.pi * (1 + (i + .5) / 9)
        c_, s_ = math.cos(a), math.sin(a)
        g.tube([(x + .168 * H * c_, y + .168 * H * s_, V(.212)), (x + .150 * H * c_, y + .150 * H * s_, V(.165)), (x + .105 * H * c_, y + .105 * H * s_, V(.158))], .008 * H, dk, 5)
        g.ball(x + .152 * H * c_, y + .156 * H * s_, V(.163), .007 * H, _on('#fff0c0', 8, 3.6, lit), 6)
    # frame, galleries, pipes
    for u in (-.19, .19):
        for v in (-.15, .13):
            g.box(A(u) - .010 * H, A(u) + .010 * H, y + v * H, y + (v + .018) * H, V(.15), V(.80), dk)
    lv = (.34, .455, .57, .685, .80)
    for i, t in enumerate(lv):
        _deck(g, x - .215 * H, x + .215 * H, y - .175 * H, y - .10 * H, V(t), dk, e, 3 if lit > 0 else 0)
        if i:
            a = lv[i - 1]
            for s_ in (-1, 1):
                g.tube([(x - s_ * .19 * H, y - .142 * H, V(a)), (x + s_ * .19 * H, y - .142 * H, V(t))], .0045 * H, dk, 4)
            s_ = 1 if i % 2 else -1                                                          # stairs in zigzag
            g.tube([(x + s_ * .20 * H, y - .180 * H, V(a)), (x + s_ * .05 * H, y - .180 * H, V(t))], .006 * H, st, 4)
    g.tube([(A(-.050), y, V(.80)), (A(-.085), y, V(.865)), (A(-.045), y, V(.930)), (A(.05), y, V(.945)), (A(.15), y, V(.905)), (A(.40), y, V(.49))], .023 * H, st, 10)
    g.tube([(A(.050), y - .02 * H, V(.80)), (A(.085), y - .02 * H, V(.86)), (A(.075), y - .01 * H, V(.925))], .021 * H, st, 9)
    for i, u in enumerate((-.055, .02)):                                                     # bleeders on the very top
        g.tube([(A(u), y, V(.925)), (A(u), y, V(.99))], .009 * H, st, 7)
        g.lathe([(.016 * H, 0), (.016 * H, .010 * H), (0, .016 * H)], A(u), y, V(.985), dk, 9)
    if lit > 0:
        flame(A(-.055), y - .03 * H, V(1.0), .13 * H, r.randint(1, 6), glow=.32)
    # dust catcher
    u = A(.40)
    g.lathe([(0, .09 * H), (.018 * H, .10 * H), (.078 * H, .20 * H), (.078 * H, .37 * H), (.026 * H, .455 * H), (.026 * H, .50 * H)], u, y, z, st, 22)
    for t in (.21, .285, .36):
        g.lathe([(.078 * H, 0), (.083 * H, 0), (.083 * H, .008 * H), (.078 * H, .008 * H)], u, y, V(t), dk, 22)
    for a in (-1, 1):
        g.tube([(u + a * .075 * H, y - .03 * H, V(0)), (u + a * .070 * H, y - .03 * H, V(.24))], .008 * H, dk, 5)
    # hoist
    _truss(g, (A(-.70), V(.03)), (A(-.06), V(.875)), .055 * H, dk, 18, .0075 * H, (y - .06 * H, y + .02 * H), True)
    _legs(g, A(-.40), y - .06 * H, z, V(.40), .05 * H, .08 * H, dk, .007 * H, 3, 2.4)
    p = .60 + r.uniform(-.1, .14)
    cx, cz = A(-.70 + .64 * p), V(.03 + .845 * p) + .045 * H
    _slab(g, [(cx - side * .030 * H, cz - .038 * H), (cx + side * .028 * H, cz + .036 * H), (cx + side * .002 * H, cz + .062 * H), (cx - side * .056 * H, cz - .010 * H)], y - .055 * H, y + .01 * H, metal('#8a5a3c', .6, .7, .6, .6))
    for v in (-.055, .015):
        g.lathe([(.020 * H, -.006 * H), (.032 * H, -.006 * H), (.032 * H, .006 * H), (.020 * H, .006 * H)], A(-.055), y + v * H, V(.90), dk, 14, 'y')
    a, b = R(-.80, -.62)
    br = brick('#6a4a48', '#553a3c', w=.2 * e, h=.08 * e)
    g.box(a, b, y - .10 * H, y + .08 * H, z - .3, V(.13), br)
    g.prism([(y - .115 * H, V(.13)), (y + .095 * H, V(.13)), (y - .01 * H, V(.185))], a - .01 * H, b + .01 * H, co)
    g.quad(a + .05 * H, b - .05 * H, V(.045), V(.095), y - .102 * H, _on(WARM, 1.8, 2., lit))
    # stoves
    for i in range(stoves):
        u, d = A(.57 + i * .165), y + .05 * H
        g.lathe([(.070 * H, 0), (.070 * H, .60 * H), (.063 * H, .645 * H), (.042 * H, .678 * H), (0, .690 * H)], u, d, z, st, 22)
        for t in (.12, .24, .36, .48, .595):
            g.lathe([(.070 * H, 0), (.0745 * H, 0), (.0745 * H, .007 * H), (.070 * H, .007 * H)], u, d, V(t), dk, 22)
        _ringdeck(g, u, d, V(.605), .06 * H, .092 * H, dk, e, 20)
        g.tube([(u, d - .07 * H, V(.18)), (u, d - .125 * H, V(.18)), (u, d - .125 * H, V(.225))], .014 * H, ru, 7)
        text(str(i + 1), u, V(.42), .075 * H, flat('#c9ced4', .8), 'StardosStencil-Bold.ttf', y=d - .078 * H, ext=.001, bev=0, name='text noink flat')
        g.box(u + .045 * H, u + .049 * H, d - .072 * H, d - .060 * H, z, V(.60), dk)
        if lit > 0:
            g.ball(u - .05 * H, d - .10 * H, V(.625), .008 * H, lampm, 6)
    if stoves:
        a, b = R(.16, .57 + (stoves - 1) * .165)
        g.tube([(a, y - .08 * H, V(.232)), (b, y - .08 * H, V(.232))], .019 * H, ru, 9)
        g.tube([(a, y - .09 * H, V(.09)), (b, y - .09 * H, V(.09))], .012 * H, st, 7)
        u = A(.60 + stoves * .165)
        stack(g, u, r, k, y=y + .06 * H, top=SY(V(.985), y + .06 * H), w=.052 * H, z=z, kind='steel', smoke=smoke, lit=lit, guys=False)
    # cast house
    x0, x1, yf, yb = x - .33 * H, x + .33 * H, y - .40 * H, y - .02 * H
    ym = (yf + yb) / 2
    g.box(x0, x1, yf + .02 * H, yb, z - .3, V(.012), concrete('#5a5a62', forms=0))
    if lit > 0:
        _quad('fire noink', [(x0 + .01 * H, yf + .05 * H, V(.012)), (x1 - .01 * H, yf + .05 * H, V(.012)), (x1 - .01 * H, yf + .05 * H, V(.128)), (x0 + .01 * H, yf + .05 * H, V(.128))], _film(_castpic(r.randint(1, 5)), 1., 1.25 * lit), True)
    else:
        g.quad(x0, x1, V(.012), V(.13), yf + .05 * H, flat('#1c1a22', .9))
    g.box(x0, x1, yf, yf + .015 * H, V(.112), V(.165), co)
    for i in range(7):
        u = x0 + (x1 - x0) * i / 6
        g.box(u - .007 * H, u + .007 * H, yf - .004 * H, yf + .018 * H, z - .3, V(.112), dk)
    g.box(x0 - .004 * H, x0 + .010 * H, yf, yb, z - .3, V(.165), co)
    g.box(x1 - .010 * H, x1 + .004 * H, yf, yb, z - .3, V(.165), co)
    rf = corrugated('#4c5663', .05 * e, .5, .7, 'x')
    for q, w_, hh in ((0., .19, .165), (.055, .06, .212)):
        g.prism([(ym - w_ * H, V(hh)), (ym + w_ * H, V(hh)), (ym, V(hh + w_ * .36))], x0 - .015 * H + q * H, x1 + .015 * H - q * H, rf)
    g.box(x0 + .05 * H, x1 - .05 * H, ym - .052 * H, ym + .05 * H, V(.19), V(.213), dk)
    g.quad(x0 + .06 * H, x1 - .06 * H, V(.1965), V(.210), ym - .0535 * H, _on('#ff8a34', 3., 2.2, lit))
    if label:
        I, hh = dk, .066 * H
        w_ = min(.50, .068 * len(label)) * H
        yl = yf + .012 * H
        text(label, x, V(.182) + hh / 2, hh, _on('#ffe2b4', 1.4, 1.5, lit, '#c8c4bc'), 'AlfaSlabOne-Regular.ttf', y=yl, ext=.006 * e, bev=0, width=w_)
        g.box(x - w_ / 2 - .01 * H, x + w_ / 2 + .01 * H, yl + .004 * H, yl + .010 * H, V(.172), V(.177), I)
        for i in range(5):
            u = x - w_ / 2 + w_ * i / 4
            g.tube([(u, yl + .008 * H, V(.160)), (u, yl + .008 * H, V(.182) + hh)], .003 * H, I, 4)
    if lit > 0:
        halo(x, V(.10), .42 * H, HOT, .34 * min(1.2, lit), yf - .02 * H, flat_=.62)
        halo(x, V(.24), .26 * H, '#ff8a3a', .30 * lit, y - .19 * H, flat_=.8)
        _lamp(x, yf - .22 * H, V(.085), power * lit * e * e, HOT, .12 * H)
        _lamp(x - side * .10 * H, y - .30 * H, V(.27), power * .45 * lit * e * e, '#ff8a38', .05 * H)


def stack(g, x, r, k, y=0., top=0, w=.24, z=-3., kind='brick', label=None, smoke=.85, lit=1., bands=True, guys=True, lean=-.6, seed=None, h=None):
    """works chimney with smoke that is lit from below. w = radius at the head in metres (at k .62), kind = brick or steel (with guy ropes),
    label = letters painted one below the other, smoke = how thick (0 = cold), h = height of the smoke in metres"""
    e, t, I = k / .62, ztop(top, y), IR()
    q = w * e if kind == 'brick' else w
    H = t - z
    m = brick('#6d4c4a', '#58403f', w=.2 * e, h=.08 * e, soot=.5) if kind == 'brick' else metal('#59616e', .55, .55, .7, .5)
    ra = lambda v: q * (1 + (.42 if kind == 'brick' else .12) * (t - v) / max(H, 4.))
    g.lathe([(ra(z), 0), (ra(t - .5 * e), H - .5 * e)], x, y, z, m, 20)
    if kind == 'brick':
        g.lathe([(q * 1.02, -.5 * e), (q * 1.22, -.42 * e), (q * 1.22, -.30 * e), (q * 1.06, -.26 * e), (q * 1.02, 0), (q * .74, 0), (q * .74, -.5 * e)], x, y, t, m, 20)
        for i in range(int(min(H, 5. * e) / (.42 * e))):
            v = t - (.75 + i * .42) * e
            g.lathe([(ra(v), 0), (ra(v) + .010 * e, 0), (ra(v) + .010 * e, .022 * e), (ra(v), .022 * e)], x, y, v, I, 20)
    else:
        g.lathe([(ra(t - .5 * e), -.5 * e), (q, 0), (q * .8, 0), (q * .8, -.5 * e)], x, y, t, m, 18)
        if bands:
            for i in range(3):
                v = t - (.16 + i * .40) * e
                g.lathe([(ra(v - .2 * e) + .004, -.2 * e), (ra(v) + .004, 0)], x, y, v, paint('#a8483c', .7, .5, .7), 18)
        if guys:
            for s_ in (-1, 1):
                g.wire((x + s_ * q, y, t - .8 * e), (x + s_ * (1.6 * e + q), y, max(z, t - 5.2 * e)), .05, .006 * e, I)
    if label:
        s_ = q * 1.45
        for i, c in enumerate(label):
            text(c, x, t - .95 * e - i * s_ * 1.12, s_, flat('#d6cfc6', .8), 'AlfaSlabOne-Regular.ttf', y=y - ra(t - e - i * s_) - .015, ext=.001, bev=0, name='text noink flat')
    if lit > 0:
        for s_ in (-1, 1):
            signal(g, x + s_ * q * 1.2, y - q * .3, t - .42 * e, .020 * e, glow=.30, rad=.16 * e)
    if smoke:
        plume(x, t - .03 * e, h or r.uniform(2.1, 3.) * e, y + .02, lean=lean, a=smoke, seed=seed or r.randint(1, 5), w0=.06 + min(.12, q * .25 / e), hot='#ff9c58' if lit > 0 else '#6d7890', reach=.42)


def flare_stack(g, x, r, k, y=0., top=10, z=0., h=.55, power=0.):
    """slim pipe that burns off furnace gas: the flame reads from far away. h = height of the flame in metres (at k .62)"""
    e, t, I = k / .62, ztop(top, y), IR()
    t -= h * e * .9
    g.tube([(x, y, z), (x, y, t)], .035 * e, ST_(), 8)
    g.lathe([(.035 * e, -.12 * e), (.060 * e, -.05 * e), (.060 * e, 0), (.035 * e, 0)], x, y, t, I, 10)
    for s_ in (-1, 1):
        g.wire((x, y, t - .3 * e), (x + s_ * 1.1 * e, y, max(z, t - 3. * e)), .03, .006 * e, I)
    _truss(g, (x - .09 * e, z), (x - .09 * e, t - .3 * e), .10 * e, I, max(4, int((t - z) / (.22 * e))), .008 * e, (y,))
    flame(x, y - .05 * e, t - .02 * e, h * e, r.randint(1, 6), glow=.42)
    _lamp(x, y - .4 * e, t + .2 * e, power, HOT, .15 * e)


def coke_ovens(g, x, r, k, y=0., w=260, top=70, z=0., lit=1., label='COAL', quench=True, power=30.):
    """battery of coke ovens: narrow doors with fire in their seams, one just opened, the charging car on top, the coal tower (line `top`) and
    at the left end the quenching tower with its cloud of steam"""
    e, W, t = k / .62, w / core.S, ztop(top, y)
    a, b, hb = x - W / 2, x + W / 2, z + .95 * e
    br, dk, st, dr = brick('#6e4a44', '#583c3a', w=.2 * e, h=.08 * e, soot=.4), IR(), ST_(), metal('#3b3a42', .6, .6, .8, .5)
    g.box(a, b, y, y + 1.3 * e, z - .4, hb, br, top=concrete('#4c4c56', forms=0))
    p = .155 * e
    n = int((W - .3 * e) / p)
    a0 = x - n * p / 2
    op = int(n * r.uniform(.52, .72))
    seams = [_on(c, q, q2, lit, '#241c22') for c, q, q2 in (('#ff7a2a', 2., 1.6), ('#ffa040', 4., 2.6), ('#c8441c', 1.2, 1.1), ('#ffcc70', 6., 3.2))]
    for i in range(n):
        u = a0 + (i + .5) * p
        g.box(u - p * .47, u - p * .33, y - .05 * e, y + .02, z + .05 * e, hb - .05 * e, dk)
        if i == op:
            g.quad(u - p * .30, u + p * .30, z + .12 * e, hb - .14 * e, y - .012 * e, _on('#ffd070', 9, 3.4, lit, '#141016'))
            continue
        g.box(u - p * .30, u + p * .28, y - .034 * e, y, z + .12 * e, hb - .14 * e, dr)
        m = r.choice(seams[:3] * 3 + seams[3:])
        g.quad(u + p * .285, u + p * .36, z + .12 * e, hb - .15 * e, y - .016 * e, m)
        if r.random() < .5:
            g.quad(u - p * .30, u + p * .30, hb - .145 * e, hb - .125 * e, y - .036 * e, m)
        for v in (.32, .62):
            g.box(u - p * .24, u + p * .22, y - .048 * e, y - .034 * e, z + v * e - .012 * e, z + v * e + .012 * e, dk)
    _deck(g, a, b, y - .16 * e, y - .01, hb + .02 * e, dk, e)
    g.tube([(a, y + .15 * e, hb + .34 * e), (b, y + .15 * e, hb + .34 * e)], .070 * e, st, 10)                 # gas main and stand pipes
    for i in range(0, n, 2):
        u = a0 + (i + .5) * p
        g.tube([(u, y + .30 * e, hb - .05), (u, y + .30 * e, hb + .24 * e), (u, y + .20 * e, hb + .30 * e)], .020 * e, dk, 5)
        if lit > 0 and r.random() < .34:
            flame(u, y + .24 * e, hb + .30 * e, r.uniform(.12, .22) * e, i, glow=.18)
    u = a + W * .74                                                                          # charging car
    g.box(u - .42 * e, u + .42 * e, y - .02 * e, y + .75 * e, hb + .06 * e, hb + .30 * e, metal('#a8803a', .5, .5, .6, .4))
    for i in (-1, 0, 1):
        g.lathe([(.05 * e, 0), (.13 * e, .16 * e), (.13 * e, .30 * e)], u + i * .27 * e, y + .3 * e, hb + .28 * e, dk, 10)
    g.box(u + .30 * e, u + .52 * e, y - .06 * e, y + .3 * e, hb + .30 * e, hb + .62 * e, metal('#a8803a', .5, .5, .6, .4))
    g.quad(u + .335 * e, u + .485 * e, hb + .42 * e, hb + .56 * e, y - .063 * e, _on(WARM, 2.4, 2.4, lit))
    u, q = a + W * .43, .62 * e                                                              # coal tower
    co = concrete('#6b6e78', forms=1.1 * e)
    g.box(u - q, u + q, y + .12 * e, y + 1.1 * e, hb + .5 * e, t, co, top=tar())
    for s_ in (-.8, .8):
        g.box(u + s_ * q - .06 * e, u + s_ * q + .06 * e, y + .13 * e, y + .3 * e, hb - .02, hb + .5 * e, co)
    g.box(u - q - .05 * e, u + q + .05 * e, y + .06 * e, y + 1.15 * e, t - .06 * e, t + .03 * e, co)
    g.quad(u - q * .86, u + q * .86, t - .30 * e, t - .16 * e, y + .115 * e, panes(cw=.10 * e, ch=.14 * e, on=.8 if lit > 0 else 0, e=1.6, seed=r.random()))
    if label:
        text(label, u, (t + hb) / 2 + .10 * e, .30 * e, flat('#d8d2c8', .8), 'StardosStencil-Bold.ttf', y=y + .112 * e, ext=.002, bev=0, width=min(q * 1.6, .27 * e * len(label)), name='text noink flat')
    signal(g, u + q, y + .1 * e, t + .10 * e, .022 * e, glow=.3 if lit > 0 else 0, rad=.18 * e)
    v = a0 + (op + .5) * p                                                                   # quench car under the open oven
    g.box(v - .55 * e, v + .55 * e, y - .62 * e, y - .30 * e, z + .10 * e, z + .34 * e, dr)
    for i in range(5):
        g.ball(v - .42 * e + i * .21 * e, y - .46 * e, z + .34 * e, .10 * e, _on(r.choice(['#ff9a38', '#ffb850', '#f0702a']), 5, 2.8, lit), 8, rz=.07 * e)
    for s_ in (-.38, .38):
        g.lathe([(0, -.02), (.07 * e, -.02), (.07 * e, .02)], v + s_ * e, y - .62 * e, z + .08 * e, dk, 10, 'y')
    if lit > 0:
        halo(v, z + .45 * e, .95 * e, HOT, .5, y - .66 * e, flat_=.8)
        _lamp(v, y - 1.1 * e, z + .6 * e, power * e * e, HOT, .3 * e)
    if quench:
        u = a - .42 * e
        g.lathe([(.44 * e, 0), (.30 * e, 1.05 * e), (.30 * e, 1.5 * e), (.25 * e, 1.5 * e), (.25 * e, 1.2 * e)], u, y + .5 * e, z, wood('#5a4a48', along='z'), 4, smooth=False)
        plume(u, z + 1.45 * e, 3.3 * e, y + .45 * e, '#c4cbd8', '#5f6b84', '#ffb070' if lit > 0 else '#8a94a8', '#f0a888', lean=-.45, a=.92, seed=r.randint(1, 5), w0=.22, w1=.74, reach=.40)


def cooling_tower(g, x, r, k, y=0., w=96, top=20, z=0., steam=.9, lit=1., label='KEEP COOL', c='#7f8896', seed=None):
    """cooling tower on its ring of slanted legs: waisted concrete shell with stains, ladder, warning lamps, a broad cloud of steam. Somebody
    once climbed it with a pot of paint (label)"""
    e, Rb, t = k / .62, w / core.S / 2, ztop(top, y)
    H = t - z
    f = lambda q: Rb * .60 * math.sqrt(1 + ((q - .78) / .585) ** 2)
    m, dk = concrete(c, .9, .5 * e, .25), IR()
    P = [(f(q), q * H) for q in (.07 + .93 * i / 18 for i in range(19))]
    g.lathe(P + [(f(1.) * 1.045, H), (f(1.) * 1.045, H + .05 * e), (f(1.) * .93, H + .05 * e), (f(1.) * .90, H * .84)], x, y + Rb, z, m, 56, smooth=True)
    for i in range(56):                                                                       # ribs, only where they are seen
        a = 2 * math.pi * i / 56
        if math.sin(a) < .15:
            g.tube([(x + f(q) * 1.002 * math.cos(a), y + Rb + f(q) * 1.002 * math.sin(a), z + q * H) for q in (.07, .22, .40, .60, .78, .90, 1.)], .006 * e, m, 3, False)
    for i in range(30):
        a, b_ = 2 * math.pi * i / 30, 2 * math.pi * (i + 1) / 30
        for p, q in ((a, b_), (b_, a)):
            g.tube([(x + f(0) * 1.03 * math.cos(p), y + Rb + f(0) * 1.03 * math.sin(p), z - .05), (x + f(.07) * math.cos(q), y + Rb + f(.07) * math.sin(q), z + .075 * H)], .022 * e, m, 4)
    g.lathe([(f(0) * .86, 0), (f(.07) * .86, .08 * H)], x, y + Rb, z, _on('#ffb668', .9, .9, lit, '#1c2028'), 30)
    g.lathe([(f(0) * 1.10, -.2), (f(0) * 1.10, .10 * e), (f(0) * 1.02, .10 * e)], x, y + Rb, z, m, 40)
    a = -math.pi * .30
    g.tube([(x + (f(q) + .02 * e) * math.cos(a), y + Rb + (f(q) + .02 * e) * math.sin(a), z + q * H) for q in (.07, .2, .35, .5, .65, .8, .9, 1.)], .014 * e, dk, 4, False)
    for i in range(3 if lit > 0 else 0):
        a = -math.pi * (.08 + .42 * i)
        signal(g, x + f(1) * 1.05 * math.cos(a), y + Rb + f(1) * 1.05 * math.sin(a), z + H + .09 * e, .024 * e, glow=.34, rad=.20 * e)
    if label:
        w_ = f(.6) * 1.18
        for i, t_ in enumerate(label.split()):
            q = .60 - i * .16
            text(t_, x - Rb * .06, z + q * H, .115 * H, flat('#c3c8ce', .9), 'PermanentMarker-Regular.ttf', y=y + Rb - f(q - .06) * 1.02 - .02, ext=.001, bev=0, width=w_ * min(1., len(t_) / 4.5), name='text noink flat', rot=.02)
    if steam:
        plume(x, z + H - .05 * H, H * 1.25 + 1.2 * e, y + Rb, '#aab3c6', '#59667f', '#f0a274' if lit > 0 else '#7c879c', '#e49a80', lean=-.42, a=steam, seed=seed or r.randint(1, 5), w=Rb * 3.9, w0=.31, w1=.85, reach=.24)


def saw_halls(g, x, r, k, y=0., w=280, top=92, z=0., n=None, lit=1., label='ROLLING MILL No. 2', c='#6d4e4c', power=0.):
    """long workshop with a saw-tooth roof: every tooth has a slope of glass that is lit from inside, tall steel windows below, vents with
    steam, a sliding door with somebody taking the air. n = number of teeth"""
    e, W, t = k / .62, w / core.S, ztop(top, y)
    n = n or max(2, round(W / (1.05 * e)))
    p, a, hh, dp = W / n, x - W / 2, .52 * e, 2.0 * e
    br = brick(c, shade(c, -.22), w=.2 * e, h=.08 * e, soot=.35)
    dk, rf, cap, on = IR(), corrugated('#4e5966', .06 * e, .55, .7), stone('#8d8f98', grime=.7), 1. if lit > 0 else 0.
    zt = t - hh
    H = zt - z
    g.box(a, a + W, y, y + dp, z - .5, zt, br, top=tar())
    roofglass = panes('#ffcf86', '#ff9c4c', cw=.17 * e, ch=.13 * e, on=.88 * on, e=1.9 * max(lit, .01), seed=r.random(), axis='y', bar=.16)
    door = r.randrange(n)
    for i in range(n):
        u = a + p * i
        gx = u + p * .46                                                                     # the ridge
        _slab(g, [(u, zt - .02), (u + p, zt - .02), (gx, t)], y + .02, y + .10 * e, br)
        g.poly([(u + .02 * e, y, zt + .01), (gx, y, t + .012), (gx, y + dp, t + .012), (u + .02 * e, y + dp, zt + .01)], roofglass)
        g.poly([(gx, y - .03 * e, t + .014), (u + p, y - .03 * e, zt + .012), (u + p, y + dp, zt + .012), (gx, y + dp, t + .014)], rf)
        for q0, q1 in (((u, zt), (gx, t)), ((gx, t), (u + p, zt))):
            g.tube([(q0[0], y - .01 * e, q0[1] + .012 * e), (q1[0], y - .01 * e, q1[1] + .012 * e)], .020 * e, cap, 5)
        for q in (.2, .4, .6, .8):
            g.tube([(u + .02 * e, y + dp * q, zt + .02), (gx, y + dp * q, t + .025)], .010 * e, dk, 3)
        g.quad(gx - p * .15, gx + p * .15, zt + .06 * e, zt + hh * .52, y + .015, panes(cw=.075 * e, ch=.09 * e, on=.85 * on, e=1.5, seed=r.random()))
        g.box(u - .05 * e, u + .05 * e, y - .035 * e, y + .02, z - .4, zt + .02, br)
        g.box(u - .07 * e, u + .07 * e, y - .05 * e, y + .03, zt, zt + .05 * e, cap)
        u0, u1, z0, z1 = u + p * .17, u + p * .83, z + H * .26, zt - .34 * e
        if i == door:
            z0 = z
            for j, (c_, q) in enumerate((('#e8702c', 1.0), ('#ff9a44', .72), ('#ffc878', .40))):          # glow of the rolls, a fly-wheel, the hook of a crane
                g.quad(u0, u1, z, z + (z1 - z) * q, y - .004 - j * .003, _on(c_, 1.5, 1.5, lit))
            um, rr = (u0 + u1) / 2 + .08 * e, .20 * e
            g.lathe([(rr * .78, -.002), (rr, -.002)], um, y - .013, z + .26 * e, dk, 20, 'y')
            for j in range(3):
                g.tube([(um - rr * .9 * math.cos(j * 1.047), y - .014, z + .26 * e - rr * .9 * math.sin(j * 1.047)), (um + rr * .9 * math.cos(j * 1.047), y - .014, z + .26 * e + rr * .9 * math.sin(j * 1.047))], .012 * e, dk, 3)
            g.box(um - .02 * e, um - .008 * e, y - .014, y - .012, z + (z1 - z) * .66, z1, dk)
            g.box(um - .05 * e, um + .02 * e, y - .014, y - .012, z + (z1 - z) * .60, z + (z1 - z) * .68, dk)
            g.box(u0 - .02, u0 + (u1 - u0) * .42, y - .05 * e, y - .02 * e, z, z1 + .03 * e, metal('#4c6470', .5, .5, .7, .4))
            g.box(u0 - .05, u1 + .25 * e, y - .06 * e, y - .02, z1 + .02 * e, z1 + .06 * e, dk)
            person(r.choice(['towna', 'townc']), u0 + (u1 - u0) * .70, y - .16 * e, z=z, k=.33 * e, glow=.25).name = 'person noink'
            if lit > 0:
                _lamp((u0 + u1) / 2, y - .7 * e, z + .5 * e, power, HOT, .2 * e)
        elif z1 - z0 > .2 * e:
            g.quad(u0, u1, z0, z1, y - .004, panes(cw=.10 * e, ch=.12 * e, on=r.uniform(.72, .97) * on, e=r.uniform(.7, 1.35), seed=r.random()))
            g.box(u0 - .03 * e, u1 + .03 * e, y - .05 * e, y + .01, z0 - .05 * e, z0, cap)
            g.box(u0 - .03 * e, u1 + .03 * e, y - .03 * e, y + .01, z1, z1 + .07 * e, cap)
        if r.random() < .55:                                                                 # ventilator with its breath
            v, d = gx + p * .38, y + dp * r.uniform(.3, .7)
            zv = t - hh * .55
            g.tube([(v, d, zv - .2 * e), (v, d, zv + .16 * e)], .055 * e, ST_(), 9)
            g.lathe([(.10 * e, 0), (.10 * e, .05 * e), (0, .10 * e)], v, d, zv + .17 * e, ST_(), 10)
            if on and r.random() < .6:
                plume(v, zv + .22 * e, r.uniform(.8, 1.2) * e, d - .02, '#a9b2c4', '#5c6880', '#ffb070', '#d89a88', a=.7, seed=r.randint(1, 5), w0=.12, w1=.5, reach=.35)
    if label:                                                                                # painted board along the wall
        w_ = min(W * .8, len(label) * .175 * e)
        g.box(x - w_ / 2 - .12 * e, x + w_ / 2 + .12 * e, y - .075 * e, y - .04 * e, zt - .265 * e, zt - .035 * e, paint('#2c3a48', .6, .5, .6))
        text(label, x, zt - .150 * e, .165 * e, flat('#dcd4c6', .8), 'AlfaSlabOne-Regular.ttf', y=y - .080 * e, ext=.001, bev=0, width=w_, name='text noink flat')


def slag_heap(g, x, r, k, y=0., w=340, top=70, z=0., glow=1., train=True, power=70.):
    """tip of the works, black and never quite cold: a pot of slag has just gone over the edge and runs down in glowing rivers. A small engine
    with its pots stands on the crest"""
    e, W, t = k / .62, w / core.S, ztop(top, y)
    H, a, p0 = t - z, x - W / 2, r.uniform(0, 6)
    crest = lambda q: H * min(1., 2.35 * q ** 1.02, 1.75 * (1 - q) ** 1.05) * (1 + .018 * math.sin(q * 33 + p0) + .03 * math.sin(q * 11 + p0 * 2))
    dp = 2.3 * e

    def at(q, v):
        gully = .10 * e * math.sin(q * 46 + p0 + v * 2.) * math.sin(q * 17 + p0) * math.sin(math.pi * min(1., v * 1.2))
        return a + W * q + gully * .5, y - dp * v ** 1.1 * (.35 + .65 * min(1., crest(q) / H)) - gully, z + max(-.05, crest(q)) * (1 - v) ** 1.25
    s = Sh('slag')
    nn = s.noise(_ring(s), 3.2 / e, 6, .65)
    f = s.noise(_ring(s), 24. / e, 3, .8)
    col = s.mix(s.smooth(nn, .32, .7), lin('#23242e'), lin('#4c4a58'))
    col = s.mix(.5, col, s.times(col, s.mix(f, (.4,) * 3, (1.7,) * 3)))
    g.sheet(lambda q, v: at(q, v), 90, 16, s.pbr(col, .92, normal=s.bump(s.add(nn, s.mul(f, .3)), .8, .06 * e)))
    g.sheet(lambda q, v: (a + W * q, y + v * 1.2 * e, z + crest(q) * (1 - v * .9)), 60, 3, flat('#2c2c38', .95))
    qs = r.uniform(.55, .62)
    if glow:
        R = ['#fff0b0', '#ffc658', '#ff9434', '#f0601e', '#b83814', '#6a2014']
        mm = [emit(c, 5. * glow * (1 - i * .15), (3.4, 3., 2.6, 2.0, 1.3, .75)[i] * glow) for i, c in enumerate(R)]
        for j in range(7):                                                                   # rivers, brightest at the lip
            q0, ln, wd = qs + (j - 3) * .021 + r.uniform(-.006, .006), r.uniform(.35, .95) * (1 - abs(j - 3) * .10), r.uniform(.045, .10) * e
            n, bend = 16, r.uniform(-.025, .025)
            P = [at(q0 + bend * (i / n) ** 1.4 + .006 * math.sin(i * 1.3 + j), i / n * ln) for i in range(n + 1)]
            for i in range(n):
                (ax, ay, az), (bx_, by, bz) = P[i], P[i + 1]
                c0, c1 = wd * (1 - .75 * i / n), wd * (1 - .75 * (i + 1) / n)
                up = .035 * e
                g.poly([(ax - c0, ay - .03 * e, az + up), (bx_ - c1, by - .03 * e, bz + up), (bx_ + c1, by - .03 * e, bz + up), (ax + c0, ay - .03 * e, az + up)], mm[min(5, int(i / n * 6 * (1.25 - .4 * glow) + abs(j - 3) * .5))])
        for i in range(46):                                                                  # crusts and rolling lumps
            q, v = qs + r.gauss(0, .055), r.random() ** 1.5 * .9
            px, py, pz = at(min(.98, max(.02, q)), v)
            g.ball(px, py - .03 * e, pz + .03 * e, r.uniform(.012, .035) * e, mm[min(5, 2 + int(v * 4))], 6)
        n = 40                                                                               # the rim keeps a glowing edge
        for i in range(n):
            q = qs + (i / n - .5) * .34
            if r.random() < .8:
                (ax, ay, az), (bx_, by, bz) = at(q, 0), at(q + .34 / n, 0)
                g.tube([(ax, ay - .02 * e, az + .012 * e), (bx_, by - .02 * e, bz + .012 * e)], r.uniform(.008, .022) * e, mm[min(5, 1 + int(abs(i / n - .5) * 9))], 4)
        cx, cy, cz = at(qs, .12)
        halo(cx, cz, 1.7 * e, HOT, .50 * glow, cy - .3 * e, flat_=.8)
        plume(cx, cz + .1 * e, 3.0 * e, y + .1 * e, '#77839b', '#343e55', '#ff9a50', '#d87a64', lean=-.55, a=.75 * min(1., glow), seed=r.randint(1, 5), w0=.26, w1=.8, reach=.75)
        _lamp(cx, cy - .9 * e, cz + .5 * e, power * glow * e * e, HOT, .3 * e)
    if train:
        dk, zt = IR(), z + H * 1.0
        d = y + .16 * e
        c0 = a + W * qs
        for i in range(4):                                                                   # pots; the first one tips
            u = c0 + (.02 + i * .46) * e
            zz = z + crest((u - a) / W) + .03 * e
            g.box(u - .17 * e, u + .17 * e, d - .08 * e, d + .08 * e, zz + .05 * e, zz + .09 * e, dk)
            for s_ in (-.11, .11):
                g.lathe([(0, -.012), (.045 * e, -.012), (.045 * e, .012)], u + s_ * e, d - .08 * e, zz + .045 * e, dk, 8, 'y')
            if i:
                g.lathe([(.05 * e, 0), (.12 * e, .06 * e), (.15 * e, .20 * e), (.13 * e, .20 * e)], u, d, zz + .10 * e, RU(), 12)
                g.lathe([(0, 0), (.13 * e, 0)], u, d, zz + .285 * e, _on('#ff9a3c', 4, 2.4, glow), 12)
            else:
                g.lathe([(0, -.10 * e), (.12 * e, -.08 * e), (.15 * e, .08 * e)], u - .04 * e, d - .03 * e, zz + .24 * e, RU(), 12, 'x')
        u = c0 + 1.98 * e                                                                    # the engine
        zz = z + crest((u - a) / W) + .03 * e
        g.box(u - .30 * e, u + .30 * e, d - .09 * e, d + .09 * e, zz + .06 * e, zz + .13 * e, dk)
        g.lathe([(0, -.28 * e), (.10 * e, -.28 * e), (.10 * e, .06 * e)], u, d, zz + .24 * e, metal('#3f5a56', .5, .4, .5, .4), 12, 'x')
        g.box(u + .05 * e, u + .28 * e, d - .10 * e, d + .10 * e, zz + .13 * e, zz + .42 * e, metal('#3f5a56', .5, .4, .5, .4))
        g.box(u + .02 * e, u + .31 * e, d - .12 * e, d + .12 * e, zz + .42 * e, zz + .45 * e, dk)
        g.quad(u + .10 * e, u + .23 * e, zz + .27 * e, zz + .37 * e, d - .102 * e, _on(WARM, 2.4, 2.4, glow))
        g.tube([(u - .20 * e, d, zz + .30 * e), (u - .20 * e, d, zz + .46 * e)], .030 * e, dk, 7)
        for i in range(4):
            g.lathe([(0, -.012), (.055 * e, -.012), (.055 * e, .012)], u + (-.20 + i * .13) * e, d - .095 * e, zz + .055 * e, dk, 9, 'y')
        plume(u - .20 * e, zz + .46 * e, 1.1 * e, d, '#c0c6d2', '#6a748a', '#d8a890', '#e0a898', lean=-.7, a=.8, seed=2, w0=.10, w1=.5, reach=.3)


def pipe_bridge(g, x, r, k, y=0., w=280, top=112, z=0., n=None, lit=1., loop=True, label='NO NAKED LIGHTS'):
    """pipes on trestles across a yard: a lattice bridge with four mains, flanges, an expansion loop, a gallery with lamps, a wheel valve"""
    e, W, t = k / .62, w / core.S, ztop(top, y)
    dk, st, ru, a = IR(), ST_(), RU(), x - W / 2
    n = n or max(2, round(W / (2.4 * e)) + 1)
    zb = t - .62 * e
    for i in range(n):
        _legs(g, a + W * (i + .5) / n, y + .02, z - .2, zb, .30 * e, .5 * e, dk, .026 * e, max(2, int((zb - z) / (.7 * e))), 1.5)
    _truss(g, (a, zb + .11 * e), (a + W, zb + .11 * e), .22 * e, dk, max(6, int(W / (.26 * e))), .014 * e, (y, y + .5 * e), True)
    _deck(g, a, a + W, y - .14 * e, y - .02 * e, zb + .02 * e, dk, e, max(2, int(W / (1.3 * e))) if lit > 0 else 0)
    gr = metal('#6f8a72', .5, .45, .6, .4)
    for j, (d, zz, q, m) in enumerate(((.10, .32, .080, st), (.30, .30, .058, ru), (.42, .36, .105, st), (.17, .50, .040, gr))):
        v0, v1 = y + d * e, zb + zz * e
        if j == 3 and loop:
            c, h, b = a + W * r.uniform(.35, .65), t, .34 * e
            g.tube([(a, v0, v1), (c - b, v0, v1), (c - b, v0, h), (c + b, v0, h), (c + b, v0, v1), (a + W, v0, v1)], q * e, m, 8)
        else:
            g.tube([(a, v0, v1), (a + W, v0, v1)], q * e, m, 10)
        u = a + r.uniform(.1, .5) * e
        while u < a + W - .05:
            g.lathe([(q * e, -.014 * e), (q * 1.32 * e, -.014 * e), (q * 1.32 * e, .014 * e), (q * e, .014 * e)], u, v0, v1, m, 10, 'x')
            u += r.uniform(.8, 1.2) * e
    u = a + W * .22                                                                          # valve with its wheel
    g.tube([(u, y + .06 * e, zb + .38 * e), (u, y - .02 * e, zb + .52 * e)], .016 * e, dk, 5)
    g.lathe([(.070 * e, -.008 * e), (.092 * e, -.008 * e), (.092 * e, .008 * e), (.070 * e, .008 * e)], u, y - .02 * e, zb + .52 * e, paint('#b8443a', .5, .4, .5), 14, 'y')
    if label:
        w_ = min(W * .5, .105 * e * len(label))
        c = a + W * .70
        g.box(c - w_ / 2 - .05 * e, c + w_ / 2 + .05 * e, y - .17 * e, y - .15 * e, zb - .02 * e, zb + .21 * e, paint('#c9a23c', .6, .4, .7))
        text(label, c, zb + .095 * e, .125 * e, flat('#26222a', .8), 'BebasNeue-Regular.ttf', y=y - .173 * e, ext=.001, bev=0, width=w_, name='text noink flat')


def conveyor(g, x, r, k, y=0., w=300, top=30, low=140, z=0., side=1, lit=1., house=True, label=None):
    """closed conveyor gallery that climbs from line `low` to line `top` (to the right, side = -1 to the left) on trestles, with a row of lit
    windows, a transfer tower at its head and a hopper with a heap of coal at its foot"""
    e, W = k / .62, w / core.S
    z1, z0 = ztop(top, y) - .55 * e, ztop(low, y)
    A, dk = (lambda q: x + side * (q - .5) * W), IR()
    co, rf = corrugated('#5a6672', .05 * e, .55, .7), corrugated('#48525f', .06 * e, .5, .7)
    Zf = lambda q: z0 + (z1 - z0) * q
    hh, L = .34 * e, math.hypot(W, z1 - z0)
    _slab(g, [(A(0), Zf(0)), (A(1), Zf(1)), (A(1), Zf(1) + hh), (A(0), Zf(0) + hh)], y, y + .42 * e, co)
    _slab(g, [(A(0), Zf(0) + hh), (A(1), Zf(1) + hh), (A(1), Zf(1) + hh + .05 * e), (A(0), Zf(0) + hh + .05 * e)], y - .04 * e, y + .46 * e, rf)
    _truss(g, (A(0), Zf(0) - .09 * e), (A(1), Zf(1) - .09 * e), .17 * e, dk, max(8, int(L / (.24 * e))), .013 * e, (y + .02 * e,), True)
    n = max(4, int(L / (.30 * e)))
    for i in range(n):
        q, dq = (i + .5) / n, .085 * e / W
        m = _on(r.choice(['#ffc878', '#ffb050', '#ffd89c']), r.uniform(1.4, 2.6), r.uniform(1.4, 2.4), lit) if r.random() < .82 else flat('#2a323e', .4)
        P = [(A(q - dq), y - .006 * e, Zf(q - dq) + .13 * e), (A(q + dq), y - .006 * e, Zf(q + dq) + .13 * e), (A(q + dq), y - .006 * e, Zf(q + dq) + .25 * e), (A(q - dq), y - .006 * e, Zf(q - dq) + .25 * e)]
        g.poly(P if side > 0 else P[::-1], m)
    m_ = max(2, round(W / (2.6 * e)))
    for i in range(m_):
        q = (i + .7) / m_
        if q < .93 and Zf(q) - z > .5 * e:
            _legs(g, A(q), y + .02, z - .2, Zf(q) - .16 * e, .22 * e, .38 * e, dk, .024 * e, max(2, int((Zf(q) - z) / (.8 * e))), 1.9)
    if house:
        u, q = A(1) + side * .40 * e, .52 * e
        t, b = ztop(top, y), min(z1 - 1.0 * e, ztop(top, y) - 1.6 * e)
        g.box(u - q, u + q, y - .10 * e, y + .75 * e, b, t - .16 * e, co)
        g.prism([(y - .15 * e, t - .16 * e), (y + .80 * e, t - .16 * e), (y + .32 * e, t + .02 * e)], u - q - .04 * e, u + q + .04 * e, rf)
        for v, o in ((t - .52 * e, .9), (b + .22 * e, .7)):
            g.quad(u - q * .78, u + q * .78, v, v + .24 * e, y - .105 * e, panes(cw=.09 * e, ch=.12 * e, on=o if lit > 0 else 0, e=1.7, seed=r.random()))
        _deck(g, u - q, u + q, y - .26 * e, y - .10 * e, b + .10 * e, dk, e, 2 if lit > 0 else 0)
        for s_ in (-1, 1):
            g.box(u + s_ * q * .85 - .03 * e, u + s_ * q * .85 + .03 * e, y, y + .06 * e, z - .3, b, dk)
            g.tube([(u - s_ * q * .85, y + .03, z), (u + s_ * q * .85, y + .03, b)], .012 * e, dk, 4)
        signal(g, u, y + .3 * e, t + .10 * e, .022 * e, glow=.3 if lit > 0 else 0, rad=.18 * e)
        if label:
            text(label, u, (b + .46 * e + t - .52 * e) / 2, .20 * e, flat('#d8d2c8', .8), 'StardosStencil-Bold.ttf', y=y - .112 * e, ext=.001, bev=0, width=q * 1.5, name='text noink flat')
        u = A(0) - side * .15 * e
        g.lathe([(.12 * e, 0), (.42 * e, .42 * e), (.42 * e, .60 * e), (.37 * e, .60 * e)], u, y + .2 * e, z0 - .1 * e, RU(), 4, smooth=False)
        g.lathe([(.85 * e, 0), (.60 * e, .16 * e), (.12 * e, .50 * e), (0, .52 * e)], u - side * .7 * e, y + .2 * e, z - .02, gravel('#2b2c36', 14. / e), 16)


def gasometer(g, x, r, k, y=0., w=150, top=60, z=0., level=.62, lit=1., label='BELLWETHER GAS', c='#6d7f86', n=16):
    """gasholder: a drum of three telescoped lifts in a tall guide frame of lattice columns with two rings, stair, lamps on the columns.
    level = how full it is (0..1)"""
    e, R_, t = k / .62, w / core.S / 2, ztop(top, y)
    H, cy, m, dk = t - z, y + R_, metal(c, .55, .55, .8, .4), IR()
    q, zt = R_ * .93, z + (.22 + .66 * level) * H
    g.lathe([(q, 0), (q, .16 * H), (q * 1.015, .16 * H), (q * 1.015, .185 * H), (q * .97, .185 * H)], x, cy, z, m, 44)
    s_ = (zt - z - .185 * H) / 2
    for i in range(2):
        z0 = z + .185 * H + s_ * i
        rr = q * (.97 - .025 * i)
        g.lathe([(rr, 0), (rr, s_ - .05 * e), (rr * 1.015, s_ - .05 * e), (rr * 1.015, s_), (rr * .97, s_)], x, cy, z0, m, 44)
    g.lathe([(q * .93, 0), (q * .70, .055 * H), (q * .35, .085 * H), (0, .095 * H)], x, cy, zt, m, 44)
    for i in range(n):
        a = 2 * math.pi * (i + .5) / n
        b = 2 * math.pi * (i + 1.5) / n
        P, Q = (x + R_ * math.cos(a), cy + R_ * math.sin(a)), (x + R_ * math.cos(b), cy + R_ * math.sin(b))
        near = math.sin(a) < .2
        tx, ty = -math.sin(a) * .05 * e, math.cos(a) * .05 * e
        for o in (-1, 1):
            g.tube([(P[0] + tx * o, P[1] + ty * o, z), (P[0] + tx * o, P[1] + ty * o, t)], .013 * e, dk, 4)
        nn = 9 if near else 4
        for j in range(nn):
            o = 1 if j % 2 else -1
            g.tube([(P[0] + tx * o, P[1] + ty * o, z + H * j / nn), (P[0] - tx * o, P[1] - ty * o, z + H * (j + 1) / nn)], .007 * e, dk, 3)
        for v in (.52, .985):
            for o in (0, .055):
                g.tube([(*P, z + H * v - o * e), (*Q, z + H * v - o * e)], .013 * e, dk, 4)
        g.tube([(*P, z + H * .52), (*Q, z + H * .985)], .005 * e, dk, 3)
        g.tube([(*Q, z + H * .52), (*P, z + H * .985)], .005 * e, dk, 3)
        if near and lit > 0 and i % 2:
            g.ball(P[0], P[1] - .02, t + .04 * e, .022 * e, emit(WARM, 7, 3.2), 6)
    f = lambda v: (x + (q + .05 * e) * math.cos(-2.6 + v * 1.6), cy + (q + .05 * e) * math.sin(-2.6 + v * 1.6), z + .185 * H * v)
    g.tube([f(i / 10) for i in range(11)], .016 * e, dk, 4)
    if label:
        for i, t_ in enumerate(label.split()):
            text(t_, x, z + .185 * H + s_ * (1.48 - i * .9), min(.44 * e, s_ * .56), flat('#d5d8d6', .8), 'BebasNeue-Regular.ttf', y=cy - q * 1.02 - .02, ext=.001, bev=0, width=min(q * 1.25, .20 * e * len(t_)), name='text noink flat')


def terrace(g, x, r, k, y=0., w=200, top=112, z=0., n=None, lit=.55, step=0., c=None, smoke=.7):
    """row of workers' houses under one long slate roof: warm windows, chimneys that smoke with the supper, now and then a dormer or an aerial.
    step = metres each house stands higher than its left neighbour (a street that climbs)"""
    e, W = k / .62, w / core.S
    n = n or max(2, round(W / (1.3 * e)))
    p, c = W / n, c or r.choice(['#74504c', '#6a5458', '#7d5a50'])
    br, tr, sl, a = brick(c, shade(c, -.2), w=.2 * e, h=.08 * e, soot=.3), stone('#9a98a0', grime=.6), tiles('#454c5c', .13 * e, .07 * e, '#2c3240', .6, .5), x - W / 2
    supper = r.randrange(n)
    for i in range(n):
        u, dz = a + p * i, step * e * i
        t = ztop(top, y) + dz - step * e * (n - 1)
        ea = t - .62 * e
        g.box(u, u + p, y, y + 1.7 * e, z - 1.5, ea, br)
        g.prism([(y - .09 * e, ea), (y + 1.8 * e, ea), (y + .85 * e, t)], u - (.02 if i else .06) * e, u + p + (0 if i < n - 1 else .06) * e, sl)
        g.box(u - .02 * e, u + p, y - .10 * e, y + .02, ea - .05 * e, ea + .01 * e, tr)
        z0 = z + dz                                                                          # raised pavement: the doors stand on it, however high the house is
        g.box(u, u + p, y - .20 * e, y + .02, z - 1.5, z0 + .03 * e, tr)
        rows = max(1, 1 + round((ea - z0 - .95 * e) / (.92 * e)))
        for j in range(rows * 2):
            q, f = j // 2, (.28, .72)[j % 2]
            door = j == rows * 2 - 1
            w_, hh = .10 if door else .13, (.72 if door else .46) * e
            v, z1 = u + p * f, ea - .20 * e - q * (ea - z0 - .95 * e) / (rows - 1) if rows > 1 else min(ea - .10 * e, z0 + .75 * e)
            on = r.random() < lit or i == supper
            g.box(v - w_ * e - .03 * e, v + w_ * e + .03 * e, y - .03 * e, y + .01, z1, z1 + .06 * e, tr)
            g.box(v - w_ * e - .03 * e, v + w_ * e + .03 * e, y - .05 * e, y + .01, z1 - hh - .04 * e, z1 - hh, tr)
            if door:
                g.quad(v - w_ * e, v + w_ * e, z1 - hh, z1, y - .010, paint(r.choice(['#3f6a5a', '#8a3f3a', '#3f5a7a', '#8a6a3a']), .5, .3, .5))
                continue
            g.quad(v - w_ * e, v + w_ * e, z1 - hh, z1, y - .010, emit(r.choice(['#ffc070', '#ffb058', '#ffd498', '#ffa850']), r.uniform(1.1, 2.), r.uniform(1.2, 1.9)) if on else flat('#2c3546', .3))
            for o in (z1 - hh * .5,):
                g.box(v - w_ * e, v + w_ * e, y - .020, y - .011, o - .012 * e, o + .012 * e, tr)
            g.box(v - .008 * e, v + .008 * e, y - .018, y - .011, z1 - hh, z1, tr)
            if on and r.random() < .5:
                s_ = r.choice((-1, 1))
                g.quad(*sorted((v + s_ * w_ * e, v + s_ * w_ * .45 * e)), z1 - hh, z1, y - .0125, cloth(r.choice(['#c8a07a', '#a8584a', '#7a8a6a', '#c8b890'])))
        ch = u + p - .02 * e                                                                 # chimney on the party wall
        hc = t + .26 * e
        g.box(ch - .15 * e, ch + .15 * e, y + .72 * e, y + 1.0 * e, ea, hc, br)
        g.box(ch - .17 * e, ch + .17 * e, y + .70 * e, y + 1.02 * e, hc, hc + .04 * e, tr)
        for o in (-.09, 0, .09):
            g.lathe([(.032 * e, 0), (.036 * e, .11 * e), (.024 * e, .11 * e)], ch + o * e, y + .86 * e, hc + .04 * e, paint('#96583f', .7), 8)
        if smoke and (i == supper or r.random() < .35):
            plume(ch, hc + .14 * e, r.uniform(1., 1.5) * e, y + .84 * e, '#a6b0c2', '#667188', '#8a93a8', '#e0a08c', a=smoke * .8, seed=r.randint(1, 5), w0=.07, w1=.42)
        q = r.random()
        if q < .28:                                                                          # dormer with a light under the roof
            v, zd = u + p * .45, ea + .16 * e
            g.box(v - .17 * e, v + .17 * e, y + .16 * e, y + .8 * e, zd - .1 * e, zd + .27 * e, br)
            g.prism([(y + .10 * e, zd + .27 * e), (y + .9 * e, zd + .27 * e), (y + .9 * e, zd + .42 * e), (y + .12 * e, zd + .31 * e)], v - .21 * e, v + .21 * e, sl)
            g.quad(v - .11 * e, v + .11 * e, zd, zd + .22 * e, y + .157 * e, emit('#ffd090', 1.8, 1.9) if r.random() < .7 else flat('#2c3546', .3))
        elif q < .62:
            v, zz = u + p * r.uniform(.25, .6), t - .06 * e
            g.tube([(v, y + .85 * e, zz), (v, y + .85 * e, zz + .55 * e)], .009 * e, IR(), 4)
            for j in range(4):
                l = (.16 - j * .025) * e
                g.tube([(v - l, y + .85 * e, zz + (.52 - j * .06) * e), (v + l, y + .85 * e, zz + (.52 - j * .06) * e)], .006 * e, IR(), 3)


def ladle_train(g, x, r, k, y=0., z=0., n=3, lit=1., kind='torpedo', flip=False, power=25., label='BIW'):
    """train on a yard track, about 2.1 metres per wagon at k .62: a diesel shunter and torpedo cars that carry liquid iron (their mouths glow), or kind = 'hopper':
    wagons heaped with ore. Give y the depth of a track of yard(): D(line)"""
    e, dk, s_ = k / .62, IR(), -1 if flip else 1
    wheel = lambda u: g.lathe([(0, -.015), (.075 * e, -.015), (.075 * e, .015)], u, y - .20 * e, z + .16 * e, dk, 10, 'y')
    body = metal('#c07a34', .5, .5, .7, .3)
    u = x
    g.box(u - .62 * e, u + .62 * e, y - .20 * e, y + .20 * e, z + .20 * e, z + .30 * e, dk)          # shunter
    g.box(*sorted((u - s_ * .60 * e, u + s_ * .14 * e)), y - .15 * e, y + .15 * e, z + .30 * e, z + .62 * e, body)
    g.box(*sorted((u + s_ * .14 * e, u + s_ * .52 * e)), y - .19 * e, y + .19 * e, z + .30 * e, z + .88 * e, body)
    g.box(*sorted((u + s_ * .09 * e, u + s_ * .57 * e)), y - .22 * e, y + .22 * e, z + .88 * e, z + .92 * e, dk)
    g.quad(*sorted((u + s_ * .20 * e, u + s_ * .46 * e)), z + .58 * e, z + .80 * e, y - .193 * e, _on(WARM, 2.2, 2.2, lit))
    for i in range(5):
        g.box(*sorted((u - s_ * (.54 - i * .11) * e, u - s_ * (.49 - i * .11) * e)), y - .156 * e, y - .15 * e, z + .36 * e, z + .56 * e, dk)
    text(label, u + s_ * .33 * e, z + .44 * e, .10 * e, flat('#2a2226'), 'StardosStencil-Bold.ttf', y=y - .194 * e, ext=.001, bev=0, name='text noink flat')
    if lit > 0:
        signal(g, u - s_ * .62 * e, y - .12 * e, z + .52 * e, .034 * e, '#fff0c8', glow=.5, rad=.35 * e)
    for o in (-.42, -.20, .20, .42):
        wheel(u + o * e)
    for i in range(n):
        u = x + s_ * (1.75 + i * 2.05) * e
        g.box(u - .92 * e, u + .92 * e, y - .10 * e, y + .10 * e, z + .19 * e, z + .25 * e, dk)
        for o in (-.80, -.62, .62, .80):
            wheel(u + o * e)
        if kind == 'torpedo':
            P = [(0, -.86), (.10, -.86), (.13, -.70), (.29, -.30), (.29, .30), (.13, .70), (.10, .86), (0, .86)]
            g.lathe([(q * e, v * e) for q, v in P], u, y, z + .52 * e, RU(), 16, 'x')
            for o in (-.72, .72):
                g.box(u + o * e - .07 * e, u + o * e + .07 * e, y - .14 * e, y + .14 * e, z + .25 * e, z + .46 * e, dk)
            g.lathe([(.11 * e, 0), (.13 * e, .10 * e), (.09 * e, .10 * e)], u, y, z + .78 * e, dk, 12)
            g.lathe([(0, 0), (.10 * e, 0)], u, y, z + .875 * e, _on('#ffd880', 8, 3.4, lit), 12)
            if lit > 0:
                flame(u, y - .06 * e, z + .86 * e, .26 * e, i + 2, glow=.42)
                _lamp(u, y - .5 * e, z + 1.2 * e, power * e * e if i % 2 == 0 else 0, HOT, .12 * e)
        else:
            m = metal(r.choice(['#6a4a42', '#565e68', '#7a5a44']), .6, .7, .8, .4)
            _slab(g, [(u - .62 * e, z + .25 * e), (u + .62 * e, z + .25 * e), (u + .88 * e, z + .74 * e), (u - .88 * e, z + .74 * e)], y - .22 * e, y + .22 * e, m)
            for o in range(7):
                v = u + (-.78 + o * .26) * e
                g.box(v - .012 * e, v + .012 * e, y - .235 * e, y - .215 * e, z + (.30 if abs(o - 3) < 3 else .52) * e, z + .74 * e, dk)
            g.box(u - .90 * e, u + .90 * e, y - .24 * e, y + .24 * e, z + .72 * e, z + .76 * e, dk)
            for o in range(9):
                g.ball(u + (-.72 + o * .18) * e, y + r.uniform(-.05, .05) * e, z + .74 * e, r.uniform(.13, .19) * e, gravel('#4a3c3e', 16. / e), 8, rz=r.uniform(.10, .17) * e)


def yard_lamps(g, x, r, k, y=0., w=400, n=5, h=1.7, z=0., color='#ffc27a', lit=1., power=0.):
    """row of lamp posts across a yard, each with its cone of light in the smoky air"""
    e, W, dk = k / .62, w / core.S, IR()
    for i in range(n):
        u, zt = x - W / 2 + W * (i + .5) / n + r.uniform(-.2, .2) * e, z + h * e
        g.tube([(u, y, z - .1), (u, y, zt), (u + .10 * e, y - .02 * e, zt + .07 * e), (u + .22 * e, y - .04 * e, zt + .05 * e)], .014 * e, dk, 5)
        g.lathe([(0, .07 * e), (.03 * e, .06 * e), (.085 * e, 0)], u + .22 * e, y - .04 * e, zt - .02 * e, dk, 10)
        g.ball(u + .22 * e, y - .04 * e, zt - .02 * e, .034 * e, _on(color, 9, 3.4, lit), 8)
        if lit > 0:
            halo(u + .22 * e, zt - .04 * e, .42 * e, color, .5, y - .08 * e)
            _quad('cone noink flat', [(u + .22 * e - .55 * e, y - .06 * e, z), (u + .22 * e + .55 * e, y - .06 * e, z), (u + .22 * e + .55 * e, y - .06 * e, zt - .02 * e), (u + .22 * e - .55 * e, y - .06 * e, zt - .02 * e)], _film(_beampic(color, .10, .92, 1.3), .15))
            _lamp(u + .22 * e, y - .1 * e, zt - .1 * e, power * e * e, color, .06 * e)


# ================================================================================================= the night city: painted light
@art2d.cached
def _beampic(color, w0, w1, p, v=_V):
    """cone of light, source at the upper edge: w0, w1 = its width there and at the lower edge as shares of the picture"""
    W, H = 128, 256
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v_, u = yy / (H - 1), np.abs(xx / (W - 1) * 2 - 1)
    a = np.clip(1 - (u / (w0 + (w1 - w0) * v_)) ** 2, 0, 1) ** 1.3 * (1 - v_) ** p
    c = np.ones((H, W, 4), np.float32) * np.array([*post.rgbf(color), 1.], np.float32)
    c[..., 3] = a
    return Image.fromarray((np.clip(c, 0, 1) * 255 + .5).astype(np.uint8))


def searchlights(g, x, r, k, y=0., n=2, h=9., spread=.5, color='#d8dcff', a=.34, z=0., gap=.5, K=None, name=None, amp=6., speed=.25):
    """n beams that feel their way over the low clouds, h metres long, leaning up to `spread` radians to both sides. With K and name (a
    room's own picture) every beam sways in the game: amp in degrees"""
    e = k / .62
    for i in range(n):
        u, q = x + (i - (n - 1) / 2) * gap * e, ((i + .5) / n - .5) * 2 * spread + r.uniform(-.10, .10)
        s_, c_, w_ = math.sin(q), math.cos(q), h * .11
        with grab() as o:
            _quad('beam noink flat', [(u + s_ * h + c_ * w_, y, z + c_ * h - s_ * w_), (u + s_ * h - c_ * w_, y, z + c_ * h + s_ * w_), (u - c_ * w_, y, z + s_ * w_), (u + c_ * w_, y, z - s_ * w_)], _film(_beampic(color, .07, .92, .85), a))
        if K and name:
            K.sprite(f'{name}{i}', 'sway', U(u), SY(z, y), o, amp=amp * (1 if i % 2 else -1), speed=speed * r.uniform(.8, 1.2))
        g.lathe([(0, -.05 * e), (.11 * e, -.05 * e), (.13 * e, .10 * e), (.10 * e, .10 * e)], u, y + .05 * e, z, IR(), 12)
        halo(u, z + .1 * e, .45 * e, color, min(1., a * 1.6), y - .03 * e)


@cached
def nightwin(wall='#332f52', cw=.16, ch=.23, ww=.58, wh=.56, on=.45, floors=.10, cols=('#ffbe6c', '#ffe9c0', '#8fdcff', '#ff86c4'), e=1.35, seed=0., flood=None, z0=0., z1=1., fk=.7, grime=.35):
    """wall of a tower at night: windows cw x ch metres apart (ww, wh = share of glass), on = share that is lit, floors = share of whole lit
    storeys, cols = lamp light, office light, television, party. flood = colour that lights the wall from height z0 upwards and dies at z1"""
    s = Sh('nightwin')
    p, nn = s.xyz(s.pos()), s.xyz(s.geo().outputs['True Normal'])
    u, v = s.mixf(s.gt(s.absv(nn[0]), .7), p[0], p[1]), p[2]
    (fu, iu), cv = _cells(s, u, cw), s.ma('DIVIDE', v, ch)
    fv = s.fract(cv)
    w = s.mul(s.mul(s.gt(fu, .5 - ww / 2), s.lt(fu, .5 + ww / 2)), s.mul(s.gt(fv, .5 - wh / 2), s.lt(fv, .5 + wh / 2)))
    w = s.mul(w, s.lt(s.absv(nn[2]), .5))
    wn = s.n('ShaderNodeTexWhiteNoise', {'Vector': s.vec(iu, s.floor(cv), seed)}, noise_dimensions='3D')
    fl = s.n('ShaderNodeTexWhiteNoise', {'Vector': s.vec(7., s.floor(cv), seed + 31.)}, noise_dimensions='3D')
    rc = s.xyz(wn.outputs[1])
    burn = s.mx(s.lt(wn.outputs[0], on), s.mul(s.lt(fl.outputs[0], floors), s.lt(rc[2], .93)))
    c = s.mix(s.gt(rc[0], .95), s.mix(s.gt(rc[0], .84), s.mix(s.gt(rc[0], .60), lin(cols[0]), lin(cols[1])), lin(cols[2])), lin(cols[3]))
    blind = s.mul(s.gt(rc[2], .58), s.gt(fv, s.add(.44, s.mul(rc[1], .2))))
    k = s.mul(s.mul(burn, s.sub(1., s.mul(blind, .55))), s.mul(s.add(.30, s.mul(rc[1], e)), s.add(.62, s.mul(fv, .55))))
    base = lin(wall)
    col = s.grime(s.mix(s.noise(_ring(s), 1.1, 5), [q * .72 for q in base], [q * 1.25 for q in base]), grime, ao=.6)
    col = s.mix(w, col, s.mix(rc[2], lin('#12142a'), lin('#2a3158')))
    if flood:
        f = s.mul(s.smooth(v, z1, z0), fk)
        return s.pbr(col, s.mixf(w, .85, .2), emit=s.mix(w, lin(flood), c), estr=s.mixf(w, s.mul(f, f), k))
    return s.pbr(col, s.mixf(w, .85, .2), emit=c, estr=s.mul(w, k))


TONES = ('#2d2b54', '#382a52', '#28355c', '#3e305a', '#2b2546')


def _tube(g, pts, c, q=.018, e=4., cam=2.5):
    g.tube(pts, q, emit(c, e, cam), 6)


def _aerial(g, x, y, z, h, e, r, red=.35):
    g.tube([(x, y, z), (x, y, z + h)], .012 * e, IR(), 4)
    for q in range(r.randint(1, 3)):
        l, v = (.13 - q * .03) * e, z + h * (.88 - q * .16)
        g.tube([(x - l, y, v), (x + l, y, v)], .007 * e, IR(), 3)
    if red:
        signal(g, x, y - .01, z + h + .02 * e, .024 * e, glow=red, rad=.22 * e)


def night_tower(g, x, r, k, y=0., w=60, top=20, kind=None, on=None, tone=None, neon=None, crown=None, z=-5., cell=1., glow=1., lamp=True):
    """tower of the night city, many windows lit. kind: deco (setbacks, floodlit, a lantern on top), slab, glass (bands of light, slanted top),
    step (piled boxes with a roof garden), round (with a turning restaurant), needle (television tower with a lit pod). neon = colour of tubes
    along its edges, crown = colour of the light on its head, on = share of lit windows, cell = size of the windows, glow = how bright they are"""
    e, W, h = k / .62, w / core.S, ztop(top, y)
    kind = kind or r.choice(['deco', 'slab', 'glass', 'step', 'round'])
    tone, sd, d = tone or r.choice(TONES), r.randrange(99), min(W, 1.4 * e + .4)
    on = (on if on is not None else dict(deco=.40, slab=.46, glass=.20, step=.42, round=.44, needle=.3)[kind]) * r.uniform(.88, 1.12)
    c, trim, dk = crown or r.choice(['#ffb468', MAGENTA, CYAN, VIOLET, '#ffe0a0']), paint(shade(tone, .20), .7, .2, .5), IR()
    cw, ch = .150 * e * cell, .205 * e * cell
    M = lambda **o: nightwin(tone, **dict(dict(cw=cw, ch=ch, on=round(on, 2), seed=sd, e=round(1.35 * glow, 2)), **o))
    a, b = x - W / 2, x + W / 2
    if kind == 'deco':
        prev = z
        for i, (f, q) in enumerate(((1., 1.42), (.78, .86), (.56, .44), (.34, .18))):
            t, hw, d0 = h - q * W, W * f / 2, y + (1 - f) * d * .42
            m = M(flood=c, z0=round(prev, 2), z1=round(prev + .95 * W * f, 2), fk=1.05) if i else M(floors=.05)
            g.box(x - hw, x + hw, d0, y + d * (1 - (1 - f) * .42), prev - .02, t, m, top=trim)
            n = (7, 5, 5, 3)[i]
            for j in range(n):
                u = x - hw + 2 * hw * j / (n - 1)
                g.box(u - .020 * e, u + .020 * e, d0 - .030 * e, d0 + .01, prev, t + (.13 if j in (0, n - 1) else .06) * e, trim)
            prev = t
        yc = y + d / 2                                                                       # lantern with pillars under a copper hat
        g.lathe([(W * .115, 0), (W * .115, .15 * W)], x, yc, prev, emit(hexmix(c, '#fff4e0', .35), 2.4, 1.9), 12)
        for i in range(9):
            q = math.pi * (1 + i / 8)
            g.tube([(x + W * .145 * math.cos(q), yc + W * .145 * math.sin(q), prev), (x + W * .145 * math.cos(q), yc + W * .145 * math.sin(q), prev + .15 * W)], .014 * W, trim, 5)
        g.lathe([(W * .175, 0), (W * .175, .025 * W), (W * .12, .10 * W), (W * .035, .20 * W), (.010 * W, .34 * W)], x, yc, prev + .15 * W, nightwin('#4f8a86', cw=9., ch=9., ww=0., wh=0., on=0., floors=0., seed=2., flood=c, z0=round(prev, 2), z1=round(prev + .62 * W, 2), fk=1.0), 12)
        _aerial(g, x, yc, prev + .46 * W, .40 * e, e, r)
        halo(x, prev + .10 * W, .62 * W, c, .24, y - .02, 1.8)
    elif kind == 'glass':
        m = M(cw=round(cw * .74, 4), ch=round(ch * 1.05, 4), ww=.92, wh=.50, floors=.30, cols=('#ffe2ac', '#e4f0ff', '#8fdcff', '#c89cff'), e=round(1.2 * glow, 2))
        s_ = r.choice((-1, 1)) * W * r.uniform(.25, .5)
        P = [(a, z), (b, z), (b, h - max(0, s_)), (a, h - max(0, -s_))]
        _slab(g, P, y, y + d, m)
        q = neon or r.choice([CYAN, VIOLET, MAGENTA])
        _tube(g, [(a, y - .03 * e, P[3][1] + .02 * e), (b, y - .03 * e, P[2][1] + .02 * e)], q, .020 * e)
        halo(x, h - abs(s_) / 2, W * .8, q, .16, y - .05 * e, flat_=.5)
    elif kind == 'round':
        R_ = W / 2
        g.lathe([(R_, 0), (R_, h - .55 * e - z), (0, h - .54 * e - z)], x, y + R_, z, M(ww=.8, floors=.2), 32, smooth=False)
        g.lathe([(R_ * .9, 0), (R_ * 1.12, .10 * e), (R_ * 1.12, .16 * e)], x, y + R_, h - .55 * e, trim, 32)
        g.lathe([(R_ * 1.08, 0), (R_ * 1.08, .17 * e)], x, y + R_, h - .39 * e, emit('#ffcf90', 2., 1.7), 32)
        g.lathe([(R_ * 1.12, 0), (R_ * 1.12, .05 * e), (R_ * .5, .16 * e), (0, .18 * e)], x, y + R_, h - .22 * e, trim, 32)
        for i in range(24):
            q = math.pi * (1 + i / 23)
            g.box(x + R_ * 1.09 * math.cos(q) - .010 * e, x + R_ * 1.09 * math.cos(q) + .010 * e, y + R_ + R_ * 1.09 * math.sin(q) - .01, y + R_ + R_ * 1.09 * math.sin(q), h - .39 * e, h - .22 * e, dk)
        _tube(g, [(x + R_ * 1.13 * math.cos(math.pi * (1 + i / 20)), y + R_ + R_ * 1.13 * math.sin(math.pi * (1 + i / 20)), h - .19 * e) for i in range(21)], neon or c, .020 * e)
        halo(x, h - .3 * e, W * .85, '#ffc890', .22, y - .1 * e, flat_=.55)
        g.lathe([(R_ * .46, 0), (R_ * .46, .20 * e), (R_ * .50, .20 * e), (R_ * .50, .24 * e), (0, .25 * e)], x + R_ * .30, y + R_, h - .08 * e, trim, 20)   # machine house, helicopter pad
        g.lathe([(R_ * .46 + .004, .05 * e), (R_ * .46 + .004, .15 * e)], x + R_ * .30, y + R_, h - .08 * e, emit('#ffd8a0', 1.5, 1.3), 20)
        g.lathe([(R_ * .30, 0), (R_ * .35, 0), (R_ * .35, .006), (R_ * .30, .006)], x - R_ * .42, y + R_ * .92, h - .075 * e, emit('#e8ecff', 1., 1.1), 20)
        for i in range(8):
            g.ball(x - R_ * .42 + R_ * .42 * math.cos(i * .785), y + R_ * .92 + R_ * .42 * math.sin(i * .785), h - .06 * e, .014 * e, emit('#80ffb0', 6, 3.), 5)
        _aerial(g, x + R_ * .30, y + R_, h + .16 * e, .55 * e, e, r)
    elif kind == 'needle':
        q, zp = min(W * .16, .16 * e), h - 1.7 * e
        g.lathe([(q * 2.1, 0), (q, (zp - z) * .75), (q * .8, zp - z)], x, y + q, z, paint('#6a6690', .7, .2, .5), 16)
        for i, (t, f) in enumerate(((0., 1.), (.30, .70))):
            g.lathe([(q, -.10 * e), (.40 * f * e, .02 * e), (.40 * f * e, .17 * e), (.24 * f * e, .26 * e), (q * .6, .28 * e)], x, y + q, zp + t * e, trim, 28)
            g.lathe([(.405 * f * e, .045 * e), (.405 * f * e, .125 * e)], x, y + q, zp + t * e, emit(c if i else '#ffd8a0', 3.4, 2.4), 28)
        _truss(g, (x, zp + .55 * e), (x, h), .10 * e, paint('#c8485a', .6, .3, .5), 9, .010 * e, (y + q,))
        halo(x, zp + .15 * e, .85 * e, c, .34, y - .25 * e, flat_=.7)
        for v in (zp + .95 * e, h):
            signal(g, x, y + q - .03, v, .026 * e, glow=.4, rad=.26 * e)
    else:
        P = [(1., 0.)] if kind == 'slab' else [(1., 1.5 + r.random() * .5), (.66, .62 + r.random() * .3), (.36, 0.)]
        side = r.choice((-1, 1))
        prev = z
        for i, (f, q) in enumerate(P):
            t = h - q * e
            c0 = x + side * W * (1 - f) / 2 * (.9 if i == 1 else .4)
            g.box(c0 - W * f / 2, c0 + W * f / 2, y + i * .08 * e, y + d, prev - .02, t, M(floors=.14, ww=.62), top=tar())
            g.box(c0 - W * f / 2 - .02 * e, c0 + W * f / 2 + .02 * e, y + i * .08 * e - .02 * e, y + i * .08 * e + .05 * e, t, t + .07 * e, trim)
            if i < len(P) - 1:                                                               # trees and lamps on the setback
                for _ in range(3):
                    u = c0 - side * W * f * r.uniform(.12, .46)
                    g.leaves(u, y + .10 * e, t + .02 * e, .10 * e, .22 * e, leaf('#2f5a48', '#4a7a58'), 16, .06 * e)
                    g.ball(u + .1 * e, y + .02 * e, t + .10 * e, .018 * e, emit(WARM, 6, 3.), 5)
            prev, last = t, (c0, W * f)
        c0, wl = last
        for _ in range(r.randint(2, 3)):
            u, q = c0 + wl * r.uniform(-.38, .30), r.uniform(.10, .22) * e
            g.box(u, u + q, y + .2 * e, y + .6 * e, h, h + r.uniform(.12, .32) * e, trim)
        _aerial(g, c0 + wl * r.uniform(-.3, .3), y + .4 * e, h, r.uniform(.6, 1.2) * e, e, r, .35 if lamp else 0)
        if neon:
            for s_ in (-1, 1):
                _tube(g, [(c0 + s_ * wl * .5, y - .035 * e, h - 2.4 * e), (c0 + s_ * wl * .5, y - .035 * e, h + .05 * e)], neon, .018 * e)
            _tube(g, [(c0 - wl * .5, y - .035 * e, h + .05 * e), (c0 + wl * .5, y - .035 * e, h + .05 * e)], neon, .018 * e)
            halo(c0, h - .1 * e, wl * .9, neon, .16, y - .06 * e, flat_=.5)


def crown_tower(g, x, r, k, y=0., w=36, top=-16, lit=True, z=-6., name_=True, somebody=True, power=0., K=None, name=None):
    """the Greyline tower, uptown: one slim dark slab, taller than all, with a crown of glass blades. lit=True: the crown burns cold white and
    a pale lamp turns above the city; lit=False: nobody pays for the light any more. A single warm window two thirds up (somebody): someone is
    always still there. With K and name the lamp blinks in the game"""
    e, W, h = k / .62, w / core.S, ztop(top, y)
    a, b, d = x - W / 2, x + W / 2, W * .8
    cr = 1.75 * W                                                                            # height of the crown
    zc, dk, pale = h - cr, paint('#1b2236', .35, .05, .2), paint('#a8b6cc', .35, .1, .2)
    cold = ('#c8dcf4', '#e8f2ff', '#9fc4e8', '#c8dcf4')
    m = nightwin('#232c44', cw=W / 7, ch=.17 * e, ww=.80, wh=.46, on=.07 if lit else .02, floors=.05 if lit else 0., cols=cold, e=.9, seed=r.randrange(99), grime=.15,
                 flood='#b8d0f0' if lit else None, z0=round(zc, 2), z1=round(zc - 2.6 * W, 2), fk=.62)
    g.box(a, b, y, y + d, z, zc, m, top=dk)
    for i in range(8):                                                                       # blades run up the whole wall and stand free as the crown
        u = a + W * i / 7
        q = abs(i - 3.5) / 3.5
        g.box(u - .010 * e, u + .010 * e, y - .035 * e, y, z, zc + .02 * e, dk if i not in (0, 7) else pale)
        zt = zc + cr * (.98 - .40 * q ** 1.6)
        g.box(u - W * .020, u + W * .020, y - .035 * e, y + W * .18, zc, zt, pale)
        g.box(u - W * .020, u + W * .020, y + d - W * .18, y + d, zc, zt * .97 + zc * .03, pale)
    g.box(a - .02 * W, b + .02 * W, y - .05 * e, y + d, zc - .10 * W, zc, dk)
    if somebody:
        u, v = a + W * 4.5 / 7, zc - 3.4 * W
        v = (math.floor(v / (.17 * e)) + .5) * .17 * e
        g.quad(u - W * .055, u + W * .055, v - .04 * e, v + .04 * e, y - .006, emit('#ffb858', 3., 2.6))
    if lit:
        n = 7
        for i in range(n):                                                                   # lantern behind the blades, brightest at its foot
            z0, z1 = zc + cr * .82 * i / n, zc + cr * .82 * (i + 1) / n
            q = 1 - .28 * i / n
            g.box(x - W * .42 * q, x + W * .42 * q, y + W * .20, y + d - W * .2, z0, z1, emit(hexmix('#e4f1ff', '#5f8cc8', i / n), 3. * (1 - .10 * i), 2.1 - .24 * i))
        halo(x, zc + cr * .42, W * 2.2, '#a8c8f4', .34, y - .06 * e, p=2.2)
        halo(x, zc + cr * .30, W * 1.05, '#dcebff', .24, y - .07 * e, p=1.8)
        _lamp(x, y - 1.2 * W, zc + cr * .5, power * e * e, '#d8e8ff', W * .3)
    else:
        g.box(x - W * .34, x + W * .34, y + W * .20, y + d - W * .2, zc, zc + cr * .78, flat('#27324a', .2, .6))
    g.tube([(x, y + d / 2, zc + cr * .8), (x, y + d / 2, h + .30 * W)], .012 * e, pale, 5)
    signal(g, x, y + d / 2 - .02, h + .34 * W, .030 * e, '#f0f6ff' if lit else '#ff4030', glow=.55, rad=.42 * e, K=K, name=name, period=3.4, duty=.4)
    if name_:
        text('greyline', x, zc - .26 * W, .20 * W, emit('#e4eefc', 2., 2.) if lit else flat('#5a6680', .7), 'Barlow-SemiBold.ttf', y=y - .045 * e, ext=.002, bev=0, width=W * .74, name='text sharp flat')


# ================================================================================================= roof signs
def _glass2d(im, tubes, words=()):
    """draws neon with its glow on a picture. tubes = [(colour, width, points) or (colour, width, box, a0, a1)], words = [(text, font, colour, x, y)]"""
    def layer(grow, fine=False):
        L = Image.new('RGB', im.size)
        d = ImageDraw.Draw(L)
        for c, w, p, *a in tubes:
            q = max(2, w // 2 - 1) if fine else w + grow
            c = hexmix(c, '#ffffff', .62) if fine else c
            d.arc(p, *a, fill=c, width=q) if a else d.line(p, fill=c, width=q, joint='curve')
        for t, f, c, x, y in words:
            small = f.size < 110                                                             # small print glows less, or its letters run together
            q = hexmix(c, '#ffffff', .72 if small else .50) if fine else hexmix(c, '#000000', .62) if small and grow else c
            d.text((x, y), t, font=f, fill=q, stroke_width=0 if fine or small else int(round((3 + grow * .5) * min(1., f.size / 150))), stroke_fill=q, anchor='mm')
        return L
    for grow, blur, k in ((14, 28, .62), (4, 8, .60), (0, .8, 1.)):
        L = layer(grow).filter(ImageFilter.GaussianBlur(blur))
        im = ImageChops.screen(im, L.point(lambda q: int(q * k)))
    return ImageChops.lighter(im, layer(0, True).filter(ImageFilter.GaussianBlur(.7)))


ADS = dict(owl=('OWL|COFFEE', 'OPEN YOUR EYES', YELLOW, CYAN, '#2a1636', 'Shrikhand-Regular.ttf'),
           hush=('HUSH', 'MATTRESSES. YOU LOOK TIRED', '#9fd4ff', MAGENTA, '#141c4a', 'Righteous-Regular.ttf'),
           gin=('PELICAN|GIN', 'THE ONLY DRY THING IN TOWN', '#5af0d0', '#ffb040', '#0f2c40', 'Limelight-Regular.ttf'),
           tires=('JUPITER|TIRES', 'GO AROUND AGAIN', '#ff7a40', YELLOW, '#2c1424', 'BowlbyOne-Regular.ttf'),
           lou=('LUCKY LOU|LOTTO', 'SOMEBODY HAS TO WIN', '#7af080', MAGENTA, '#10301f', 'Shrikhand-Regular.ttf'),
           text=('PALACE|BILLIARDS', 'NO HUSTLING BEFORE NOON', MAGENTA, CYAN, '#24123c', 'Righteous-Regular.ttf'))


@art2d.cached
def _adpic(kind, label, sub, c, c2, bg, font, v=_V):
    W, H = 960, 480
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    q = np.clip(1.15 - np.hypot((xx - 260) / 700, (yy - 230) / 420), 0, 1)[..., None]
    a = post.rgbf(bg) * .55 + (post.rgbf(hexmix(bg, c, .30)) - post.rgbf(bg) * .55) * q
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    d, T, x0 = ImageDraw.Draw(im), [], 400
    ci = lambda x, y, r: (x - r, y - r, x + r, y + r)
    if kind == 'owl':
        d.polygon([(70, 60), (170, 118), (250, 118), (350, 60), (372, 220), (330, 400), (210, 452), (90, 400), (48, 220)], fill='#6b3f58')
        for i in range(4):
            for j in range(5 - i % 2):
                d.arc((110 + j * 42 + (i % 2) * 21, 270 + i * 34, 152 + j * 42 + (i % 2) * 21, 310 + i * 34), 0, 180, fill='#a0647a', width=5)
        for u in (142, 278):
            d.ellipse(ci(u, 188, 68), fill='#fff2a8')
            d.ellipse(ci(u, 188, 36), fill='#1a0f22')
            d.ellipse(ci(u + 12, 174, 11), fill='#ffffff')
            T.append((c, 11, ci(u, 188, 74), 0, 360))
        d.polygon([(210, 216), (186, 250), (210, 290), (234, 250)], fill='#ff9a30')
        T += [(MAGENTA, 9, [(70, 60), (170, 118), (250, 118), (350, 60)]), (MAGENTA, 9, [(70, 60), (48, 220), (90, 400), (210, 452), (330, 400), (372, 220), (350, 60)])]
        d.rounded_rectangle((286, 356, 372, 446), 12, fill='#f8f0e0')
        T += [(c2, 7, (352, 372, 404, 424), 270, 90)] + [(c2, 7, [(u, 344), (u - 12, 322), (u + 8, 302), (u - 6, 282)]) for u in (312, 346)]
    elif kind == 'hush':
        m = Image.new('L', (W, H))
        q = ImageDraw.Draw(m)
        q.ellipse(ci(210, 262, 166), fill=255)
        q.ellipse(ci(284, 226, 140), fill=0)
        im.paste(Image.new('RGB', (W, H), '#ffe79a'), (0, 0), m)
        d = ImageDraw.Draw(im)
        T += [(YELLOW, 10, ci(210, 262, 170), 20, 292), (YELLOW, 9, ci(284, 226, 142), 66, 246)]
        d.arc((84, 230, 132, 266), 10, 170, fill='#7a4a30', width=8)
        d.arc((104, 300, 150, 334), 20, 150, fill='#7a4a30', width=7)
        d.polygon([(70, 176), (196, 62), (300, 112), (232, 96), (176, 122)], fill='#d83a8a')
        d.ellipse(ci(306, 122, 22), fill='#ffffff')
        T += [(c2, 8, [(66, 178), (196, 60), (300, 112), (228, 98), (128, 158), (66, 178)])]
        for u, w_, s_ in ((262, 300, 26), (318, 236, 36), (392, 156, 48)):
            T.append((c, 9, [(u, w_), (u + s_, w_), (u, w_ + s_), (u + s_, w_ + s_)]))
    elif kind == 'gin':
        d.ellipse((60, 230, 270, 420), fill='#f4ece0')
        d.line([(118, 300), (96, 210), (128, 128)], fill='#f4ece0', width=44, joint='curve')
        d.ellipse(ci(140, 116, 42), fill='#f4ece0')
        d.polygon([(160, 92), (372, 150), (300, 226), (206, 222), (160, 146)], fill='#ffa038')
        d.polygon([(160, 92), (372, 150), (160, 130)], fill='#ffc860')
        d.ellipse(ci(150, 106, 9), fill='#1a1420')
        T += [('#f8f4ff', 9, (56, 226, 274, 424), 150, 40), (c2, 9, [(160, 90), (376, 150), (300, 230), (206, 226), (162, 150)]), ('#f8f4ff', 9, [(76, 300), (72, 208), (100, 112), (140, 72), (178, 86)])]
        for u in (140, 190):
            d.line([(u, 416), (u, 456), (u + 26, 456)], fill='#ffa038', width=9)
        T += [(c, 8, [(268, 292), (392, 292), (330, 366), (268, 292)]), (c, 8, [(330, 366), (330, 440)]), (c, 8, [(292, 442), (368, 442)])]
        d.ellipse(ci(334, 318, 15), fill='#8ac040')
        d.line([(306, 268), (352, 338)], fill='#ffe0a0', width=5)
    elif kind == 'tires':
        d.ellipse(ci(205, 236, 124), fill='#e88a4a')
        for y0, w_, f in ((158, 26, '#f8c080'), (214, 34, '#c8583a'), (276, 24, '#f8c080')):
            q = Image.new('L', (W, H))
            ImageDraw.Draw(q).ellipse(ci(205, 236, 124), fill=255)
            z = Image.new('L', (W, H))
            ImageDraw.Draw(z).rectangle((60, y0, 350, y0 + w_), fill=255)
            im.paste(Image.new('RGB', (W, H), f), (0, 0), ImageChops.multiply(q, z))
        d = ImageDraw.Draw(im)
        for s_ in range(0, 181, 6):                                                          # the ring is a tyre
            a_ = math.radians(s_)
            u, w_ = 205 + 186 * math.cos(a_), 262 + 74 * math.sin(a_)
            d.line([(u, w_ - 26), (u + 5, w_ + 26)], fill='#15101a', width=24)
        for o, f in ((-26, '#f4ecd8'), (26, '#3a3040')):
            d.arc((19, 188 + o, 391, 336 + o), 0, 180, fill=f, width=6)
        T += [(c, 10, ci(205, 236, 128), 175, 5), (c2, 8, (14, 156, 396, 304), 0, 180), (c2, 8, (14, 218, 396, 366), 0, 180)]
        T += [(CYAN, 7, [(70 + i * 26, 76 - i * 14), (102 + i * 26, 60 - i * 14)]) for i in range(3)]
    elif kind == 'lou':
        for u, w_ in ((150, 150), (258, 150), (150, 258), (258, 258)):
            d.ellipse(ci(u, w_, 60), fill='#2f9a4a')
            T.append((c, 9, ci(u, w_, 60), *((90, 360) if (u, w_) == (150, 150) else (180, 90) if w_ == 150 else (0, 270) if u == 150 else (270, 180))))
        T += [(c, 10, [(204, 206), (216, 330), (258, 424)])]
        d.ellipse(ci(150, 150, 12), fill='#0f2a18'), d.ellipse(ci(258, 150, 12), fill='#0f2a18')
        T += [('#ffe080', 9, (146, 196, 262, 282), 20, 160)]
    else:
        x0 = 40
        T += [(c2, 9, [(30, 34), (930, 34), (930, 446), (30, 446), (30, 34)])]
    dd, X0 = ImageDraw.Draw(im), (x0 + 925) / 2
    L = label.split('|')
    words = [(t, art2d.fit(dd, t, font, 925 - x0, 188 if len(L) > 1 else 230), c, X0, (118 + i * 150) if len(L) > 1 else 186) for i, t in enumerate(L)]
    if sub:
        words.append((sub, art2d.fit(dd, sub, 'BebasNeue-Regular.ttf', 925 - x0, 84), c2, X0, 402))
    return _glass2d(im, T, words)


def roof_sign(g, x, r, k, y=0., top=10, w=110, kind='owl', lit=1., legs=1.1, label=None, sub=None, c=None, c2=None, bg=None, bulbs=True, back=False, K=None, name=None, pattern='buzz', power=0.):
    """giant painted sign with neon on its roof scaffold, twice as wide as high. kind: owl (OWL COFFEE), hush (HUSH MATTRESSES), gin (PELICAN GIN),
    tires (JUPITER TIRES), lou (LUCKY LOU LOTTO) or text (label='PALACE|BILLIARDS', sub='small line', c, c2 = tubes, bg = board).
    legs = metres of scaffold below it. back=True shows it from behind: struts and a rim of light. lit=0: switched off. With K and name
    (a room's own picture) it flickers in the game"""
    e, W, t = k / .62, w / core.S, ztop(top, y)
    h, I, A = W / 2, IR(), ADS[kind]
    a, b, z0 = x - W / 2, x + W / 2, t - h
    args = (kind, label or A[0], A[1] if sub is None else sub, c or A[2], c2 or A[3], bg or A[4], A[5])
    if back:
        g.box(a, b, y - .02 * e, y + .02 * e, z0, t, metal('#3a3a52', .6, .4, .6, .3))
        n = max(4, int(W / (.5 * e)))
        for i in range(n + 1):
            g.box(a + W * i / n - .015 * e, a + W * i / n + .015 * e, y - .06 * e, y - .02 * e, z0, t, I)
        for q in (.1, .5, .9):
            g.box(a, b, y - .08 * e, y - .05 * e, z0 + h * q - .015 * e, z0 + h * q + .015 * e, I)
        halo(x, t - h / 2, W * .75, args[3], .20 * lit, y + .2 * e, flat_=.62)
    else:
        p = _adpic(*args)
        g.box(a - .05 * e, b + .05 * e, y, y + .10 * e, z0 - .05 * e, t + .05 * e, I)
        P = lambda d: [(a, y - d, z0), (b, y - d, z0), (b, y - d, t), (a, y - d, t)]
        _quad('sign sharp flat', P(.012 * e), _film(p, 1., .13), True)
        with grab() as o:
            if lit > 0:
                _quad('sign lit sharp flat', P(.020 * e), _film(p, 1., 1.15 * lit), True)
                hl = halo(x, t - h / 2, W * .78, args[3], .17 * lit, y - .06 * e, flat_=.66)
                _lamp(x, y - .8 * h, t - h / 2, power * lit * e * e, args[3], h * .4)
            if bulbs:
                q = G('bulbs noink')
                n, m = max(8, int(W / (.16 * e))), _on('#ffe2a0', 7, 3., lit, '#5a5468')
                for i in range(n + 1):
                    for v in (z0 - .025 * e, t + .025 * e):
                        q.ball(a + W * i / n, y - .02 * e, v, .017 * e, m, 5)
                for i in range(1, n // 2):
                    for u in (a - .025 * e, b + .025 * e):
                        q.ball(u, y - .02 * e, z0 + h * i / (n // 2), .017 * e, m, 5)
                q.build()
        if K and name:
            s_ = 6
            K.flicker(name, (U(a) - s_, U(b) + s_, SY(t, y) - s_, SY(z0, y) + s_), o, pattern)
    n = max(3, int(W / (.62 * e)))
    for i in range(n + 1):                                                                   # scaffold
        u = a + W * i / n
        g.tube([(u, y + .14 * e, z0 - legs * e), (u, y + .14 * e, t - .02)], .020 * e, I, 5)
        g.tube([(u, y + .75 * e, z0 - legs * e), (u, y + .14 * e, z0 + h * .55)], .014 * e, I, 4)
        if i < n:
            g.tube([(u, y + .13 * e, z0 - legs * e), (u + W / n, y + .13 * e, z0)], .010 * e, I, 4)
            g.tube([(u + W / n, y + .13 * e, z0 - legs * e), (u, y + .13 * e, z0)], .010 * e, I, 4)
    g.box(a - .05 * e, b + .05 * e, y - .20 * e, y + .12 * e, z0 - .10 * e, z0 - .07 * e, I)


def blade_sign(g, x, r, k, y=0., top=40, label='ROOMS', c=MAGENTA, c2=CYAN, size=.30, lit=1., bg='#1c1430'):
    """upright neon sign on the corner of a house far behind: letters one below the other in a frame of tubes. top = line of its upper edge"""
    e, t = k / .62, ztop(top, y)
    s_ = size * e
    H, w = s_ * 1.16 * len(label) + .16 * e, s_ * 1.5
    g.box(x - w / 2, x + w / 2, y - .10 * e, y, t - H, t, paint(bg, .5, .3, .4))
    for i, q in enumerate(label):
        text(q, x, t - .08 * e - s_ * 1.16 * (i + .5), s_, _on(c, 3.4, 2.5, lit, '#4a3f58'), 'BebasNeue-Regular.ttf', y=y - .115 * e, ext=.003, bev=0, name='text flat')
    if lit > 0:
        P = [(x - w * .44, t - H + .05 * e), (x + w * .44, t - H + .05 * e), (x + w * .44, t - .05 * e), (x - w * .44, t - .05 * e)]
        for p, q in zip(P, P[1:] + P[:1]):
            _tube(g, [(p[0], y - .112 * e, p[1]), (q[0], y - .112 * e, q[1])], c2, .013 * e, 3.4 * lit, 2.3)
        halo(x, t - H / 2, H * .62, c, .22 * lit, y - .16 * e)
    for v in (t - H * .2, t - H * .8):
        g.box(x + w / 2, x + w / 2 + .25 * e, y - .06 * e, y - .03 * e, v - .015 * e, v + .015 * e, IR())


def cinema_tower(g, x, r, k, y=0., w=92, top=-8, z=-5., label='MIRAMAR', c=MAGENTA, c2=CYAN, lit=1., power=0.):
    """picture palace seen over the roofs: a stepped tower like an organ, tubes that run up and bow over at the top, the name down its fin, three
    rings of light and a star"""
    e, W, h = k / .62, w / core.S, ztop(top, y)
    zf, tone, dk = h - .95 * e, '#5a4a86', IR()
    wall = lambda f, z0, z1, q=1.: nightwin(tone, cw=9., ch=9., ww=0., wh=0., on=0., floors=0., seed=1., flood=f if lit > 0 else None, z0=round(z0, 2), z1=round(z1, 2), fk=q)
    for i, (f, dz) in enumerate(((.50, 3.1), (.385, 2.15), (.275, 1.25))):
        t = zf - dz * e
        for s_ in (-1, 1):
            q0, q1 = sorted((x + s_ * W * f, x + s_ * W * (.275 if i < 2 else .17)))
            g.box(q0, q1, y + (.30 - i * .12) * e, y + 1.4 * e, z, t, wall(c if i % 2 else VIOLET, t - .1 * e, t - 2.6 * e, 1.0))
            g.box(q0 - .02 * e, q1 + .02 * e, y + (.27 - i * .12) * e, y + 1.42 * e, t, t + .06 * e, paint('#a89ac8', .6, .1, .4))
            for j in range(7):
                v = t - (.30 + j * .26) * e
                g.box(q0, q1, y + (.28 - i * .12) * e, y + (.31 - i * .12) * e, v - .02 * e, v + .02 * e, paint('#7a68a8', .6, .1, .4))
            if lit > 0:
                u, d = x + s_ * W * (f - .035), y + (.24 - i * .12) * e
                _tube(g, [(u, d, t - 3.2 * e), (u, d, t - .10 * e), (u - s_ * .05 * e, d, t + .06 * e), (u - s_ * .16 * e, d, t + .12 * e), (u - s_ * .30 * e, d, t + .10 * e)], (c2, c, YELLOW)[i], .026 * e)
    a, b = x - W * .17, x + W * .17
    g.box(a, b, y - .22 * e, y + 1.2 * e, z, zf, wall(c, zf, zf - 4.4 * e, 1.1))
    g.box(a + W * .035, b - W * .035, y - .26 * e, y - .22 * e, zf - (.30 + .56 * len(label)) * e, zf - .14 * e, paint('#1a1030', .5, .1, .3))
    for i, q in enumerate(label):
        text(q, x, zf - (.44 + i * .56) * e, .44 * e, _on('#ffe6b0', 4., 2.8, lit, '#5a5070'), 'Limelight-Regular.ttf', y=y - .275 * e, ext=.004, bev=0, name='text flat')
    if lit > 0:
        n = int(len(label) * .56 / .15)
        for i in range(n):
            for u in (a + W * .035, b - W * .035):
                g.ball(u, y - .27 * e, zf - (.16 + i * .15) * e, .021 * e, emit('#ffd890', 7, 3.), 5)
        halo(x, zf - 2. * e, 2.3 * e, c, .24 * lit, y - .35 * e)
        _lamp(x, y - 1.6 * e, zf - 1.2 * e, power * e * e, c, .4 * e)
    for i, q in enumerate((.165, .120, .078)):                                               # rings of the crown
        v = zf + (.05 + i * .24) * e
        g.lathe([(W * q, 0), (W * q, .16 * e), (0, .165 * e)], x, y + .45 * e, v, paint('#8a7ab4', .5, .1, .3), 26)
        if lit > 0:
            for o in (.045, .115):
                g.lathe([(W * q + .004, o * e), (W * q + .024 * e, (o + .012) * e), (W * q + .004, (o + .026) * e)], x, y + .45 * e, v, emit((c2, c, c2)[i], 4., 2.6), 26)
    v, m = zf + .98 * e, _on('#fff0b8', 5., 3., lit, '#6a6480')
    g.tube([(x, y + .45 * e, zf + .7 * e), (x, y + .45 * e, v)], .02 * e, dk, 5)
    g.slab([((x + (.21 if i % 2 == 0 else .085) * e * math.sin(-i * math.pi / 5)), v + .10 * e + (.21 if i % 2 == 0 else .085) * e * math.cos(i * math.pi / 5)) for i in range(10)], y + .40 * e, y + .46 * e, m)
    if lit > 0:
        halo(x, v + .1 * e, .8 * e, '#ffe0a0', .42, y + .3 * e)


def roof_hotel(g, x, r, k, y=0., w=150, top=22, z=-5., label='HOTEL|CORONET', bar='MOON ROOM', lit=1., tone='#4c3354', c=CYAN, people=True, power=0.):
    """grand hotel with its name in tubes over the roof and a bar on the lower terrace: striped awning, bottles, a string of bulbs, palms, guests.
    The last couple dances although the band has long gone home"""
    e, W, t = k / .62, w / core.S, ztop(top, y)
    a, b, trim, I = x - W / 2, x + W / 2, stone('#a08cae', grime=.4), IR()
    zr, m = t - 1.45 * e, nightwin(tone, cw=.24 * e, ch=.33 * e, ww=.50, wh=.58, on=.55 if lit > 0 else .12, floors=.04, cols=('#ffbe6c', '#ffd8a0', '#ffc890', '#ff96b8'), e=1.3, seed=r.randrange(99))
    xm, zt, d = a + W * .56, zr - 1.02 * e, 1.7 * e
    for x0, x1, zz in ((a, xm, zr), (xm - .002, b, zt)):
        g.box(x0, x1, y + (.004 if zz == zt else 0), y + d, z, zz, m, top=slabs('#6a5a74', .3 * e, .7 * e, .2))
        g.box(x0 - .05 * e, x1 + .05 * e, y - .10 * e, y + .06 * e, zz - .02 * e, zz + .10 * e, trim)
        g.box(x0, x1, y - .05 * e, y + .02, zz - .42 * e, zz - .37 * e, trim)
        if lit > 0:
            _tube(g, [(x0, y - .075 * e, zz - .10 * e), (x1, y - .075 * e, zz - .10 * e)], VIOLET, .022 * e)
    L = label.split('|')
    ww = (xm - a) * .92                                                                     # letters over the roof
    for i, s_ in enumerate(L):
        q = (1.30 * e) / len(L)
        text(s_, (a + xm) / 2, t - q * (i + .5), q * .74, _on((c, MAGENTA)[i % 2], 4., 2.6, lit, '#4c4660'), 'Righteous-Regular.ttf' if i else 'BebasNeue-Regular.ttf', y=y + .28 * e, ext=.006, bev=0, width=min(ww, len(s_) * q * .72), name='text flat')
    _truss(g, (a + .05 * e, t - .65 * e), (xm - .05 * e, t - .65 * e), 1.22 * e, I, max(4, int(W * .56 / (.6 * e))), .012 * e, (y + .36 * e,), True)
    for u in (a + .15 * e, (a + xm) / 2, xm - .15 * e):
        g.tube([(u, y + .36 * e, zr - .1), (u, y + .36 * e, t)], .02 * e, I, 5)
        g.tube([(u, y + 1.1 * e, zr), (u, y + .36 * e, t - .4 * e)], .014 * e, I, 4)
    zf = zt + .10 * e                                                                        # the bar
    g.box(xm + .02 * e, b, y + 1.35 * e, y + 1.45 * e, zt, zt + 1.0 * e, _on('#ff9c58', .9, .85, lit, '#3a2c40'))
    for i in range(12):
        u = xm + .15 * e + (b - xm - .3 * e) * i / 11
        for v in (.46, .66):
            g.box(u - .022 * e, u + .022 * e, y + 1.30 * e, y + 1.33 * e, zt + v * e, zt + (v + r.uniform(.08, .13)) * e, _on(r.choice(['#ffd070', '#80f0c0', '#ff7a6a', '#a0d0ff']), 2.4, 2.1, lit, '#3a3448'))
    g.box(xm + .10 * e, b - .25 * e, y + .92 * e, y + 1.02 * e, zt, zt + .34 * e, paint('#7a3048', .4, .1, .3), top=marble('#d8c8d0', scale=2.))
    aw = cloth('#c83a68', '#f0dcd8', .11 * e)
    g.poly([(xm + .02 * e, y + .78 * e, zt + .92 * e), (b + .04 * e, y + .78 * e, zt + .92 * e), (b + .04 * e, y + 1.40 * e, zt + 1.12 * e), (xm + .02 * e, y + 1.40 * e, zt + 1.12 * e)], aw)
    g.quad(xm + .02 * e, b + .04 * e, zt + .82 * e, zt + .92 * e, y + .78 * e, aw)
    if bar:
        g.box(xm + .02 * e, b + .02 * e, y + 1.22 * e, y + 1.26 * e, zt + 1.11 * e, zt + 1.37 * e, paint('#1e1430', .6, .05, .6))
        text(bar, (xm + b) / 2, zt + 1.24 * e, .20 * e, _on('#ffe48a', 4., 2.6, lit, '#5a5468'), 'Pacifico-Regular.ttf' if bar.islower() else 'Righteous-Regular.ttf', y=y + 1.2 * e, ext=.004, bev=0, width=min((b - xm) * .9, .16 * e * len(bar)), name='text flat')
    q = [(xm + .05 * e, y + .1 * e, zt + 1.05 * e), ((xm + b) / 2, y - .02 * e, zt + 1.05 * e), (b - .04 * e, y + .1 * e, zt + 1.05 * e)]
    for p0, p1 in zip(q, q[1:]):
        for i in range(8):
            f = i / 7
            u, v = p0[0] + (p1[0] - p0[0]) * f, zt + (1.05 - .52 * f * (1 - f)) * e
            g.ball(u, y + .02 * e, v, .021 * e, _on(('#ffd890', '#ff9ac0', '#a0e8ff')[i % 3], 7, 3., lit), 5)
        g.wire(p0, p1, .13 * e, .005 * e, I)
        g.tube([(p1[0], p1[1], zt), p1], .012 * e, I, 4)
    for u in (xm + .18 * e, b - .12 * e):                                                     # palms in tubs
        g.lathe([(.05 * e, 0), (.075 * e, .13 * e)], u, y + .3 * e, zt, paint('#b0603c', .6), 9)
        g.tube([(u, y + .3 * e, zt + .1 * e), (u + .02 * e, y + .3 * e, zt + .42 * e)], .014 * e, wood('#6a5038'), 5)
        for i in range(8):
            q = i * .785
            g.tube([(u + .02 * e, y + .3 * e, zt + .42 * e), (u + .02 * e + .12 * e * math.cos(q), y + .3 * e + .05 * math.sin(q), zt + .52 * e), (u + .02 * e + .24 * e * math.cos(q), y + .3 * e + .1 * math.sin(q), zt + .40 * e)], [.012 * e, .016 * e, .003 * e], leaf('#2f6a4a', '#4a8a5a'), 4)
    if people:
        P = lambda u, d_, f, dr, id_: setattr(person(id_, u, y + d_ * e, z=zt, flip=f, k=.31 * e, dress=dr, glow=.42), 'name', 'person noink')
        mx = (xm + b) / 2
        P(mx - .066 * e, .30, False, 2, 'townb'), P(mx + .066 * e, .28, True, 1, 'towna')
        P(xm + W * .10, .84, False, 3, 'townc'), P(b - W * .09, .84, True, 2, 'townd')
        P(xm + W * .16, 1.12, True, 4, 'towna')
    if lit > 0:
        halo((xm + b) / 2, zt + .6 * e, (b - xm) * .75, '#ffb070', .26, y - .05 * e, flat_=.75)
        halo((a + xm) / 2, t - .65 * e, W * .42, c, .16, y + .1 * e, flat_=.6)
        _lamp((xm + b) / 2, y + .3 * e, zt + .9 * e, power * e * e, '#ffb878', .2 * e)


def el_viaduct(g, x, r, k, y=0., w=1024, deck=118, span=78, z=0., c='#454a72', train=190, at=.5, lit=1., stop=None, stop_at=.25, power=0.):
    """elevated railway on steel legs: riveted girders, sleepers, railing, signals. deck = line of the rails, train = its length in units (0 = none)
    at share `at` of the width, a line of lit windows with people going home; stop = name of a station with its roof, lamps and board. For a
    layer give w = its whole width: the ends meet"""
    e, W, zd = k / .62, w / core.S, ztop(deck, y)
    m, I, a = paint(c, .55, .4, .7, metal=.2), IR(), x - W / 2
    n = max(1, round(W / (span / core.S)))
    p, D_ = W / n, .95 * e
    for i in range(n):
        u = a + p * (i + .5)
        for d in (y + .06 * e, y + D_ - .06 * e):
            g.box(u - .055 * e, u + .055 * e, d - .05 * e, d + .05 * e, z - 2., zd - .38 * e, m)
            for s_ in (-1, 1):
                _slab(g, [(u + s_ * .05 * e, zd - .80 * e), (u + s_ * .40 * e, zd - .39 * e), (u + s_ * .05 * e, zd - .39 * e)], d - .015 * e, d + .015 * e, m)
        g.box(u - .07 * e, u + .07 * e, y, y + D_, zd - .52 * e, zd - .385 * e, m)
        g.tube([(u, y + .06 * e, zd - 1.7 * e), (u, y + D_ - .06 * e, zd - .6 * e)], .018 * e, m, 4)
    for d in (y + .02 * e, y + D_ - .08 * e):                                                 # girders with their stiffeners
        g.box(a, a + W, d, d + .05 * e, zd - .38 * e, zd - .06 * e, m)
        for v in (zd - .39 * e, zd - .075 * e):
            g.box(a, a + W, d - .03 * e, d + .07 * e, v, v + .022 * e, m)
    q = n * 6
    for i in range(q):
        u = a + W * (i + .5) / q
        g.box(u - .010 * e, u + .010 * e, y, y + .021 * e, zd - .37 * e, zd - .075 * e, m)
    q = int(W / (.17 * e))
    for i in range(q):
        u = a + W * (i + .5) / q
        g.box(u - .035 * e, u + .035 * e, y - .06 * e, y + D_ + .05 * e, zd - .05 * e, zd - .005 * e, wood('#3a3040', grime=.4))
    for d in (.20, .62):
        g.box(a, a + W, y + d * e, y + (d + .035) * e, zd - .004 * e, zd + .035 * e, metal('#a0a8c0', .2, .2, .2))
    for v in (.13, .25):
        g.box(a, a + W, y - .055 * e, y - .043 * e, zd + v * e, zd + (v + .012) * e, I)
    q = n * 4
    for i in range(q):
        u = a + W * (i + .5) / q
        g.box(u - .008 * e, u + .008 * e, y - .055 * e, y - .042 * e, zd - .03 * e, zd + .26 * e, I)
    for i in range(0, n, 3):                                                                 # signals
        u = a + p * (i + .12)
        g.tube([(u, y - .03 * e, zd), (u, y - .03 * e, zd + .95 * e)], .014 * e, I, 5)
        g.box(u - .05 * e, u + .05 * e, y - .07 * e, y - .03 * e, zd + .66 * e, zd + .97 * e, flat('#141220'))
        signal(g, u, y - .08 * e, zd + (.74 if i % 2 else .88) * e, .030 * e, '#50ff9a' if i % 2 else RED, glow=.40 if lit > 0 else 0, rad=.28 * e)
    if train:
        L, nc = train / core.S, max(1, round(train / core.S / (1.95 * e)))
        x0, cl = a + W * at - L / 2, L / nc
        body, band, roof = metal('#8f97ae', .28, .1, .35, .7), paint('#3a5aa8', .4, .1, .2), metal('#5a607a', .5, .2, .5)
        for i in range(nc):
            u0, u1 = x0 + cl * i + .03 * e, x0 + cl * (i + 1) - .03 * e
            d0, d1 = y + .06 * e, y + .78 * e
            g.box(u0, u1, d0, d1, zd + .10 * e, zd + .78 * e, body, top=roof)
            g.box(u0 + .01, u1 - .01, d0 + .03 * e, d1 - .03 * e, zd + .78 * e, zd + .84 * e, roof)
            g.box(u0, u1, d0 - .004 * e, d0, zd + .20 * e, zd + .27 * e, band)
            g.quad(u0 + .04 * e, u1 - .04 * e, zd + .405 * e, zd + .665 * e, d0 - .005 * e, _on('#ffdf9c', 2.2, 2., lit, '#20243c'))
            nw = 7
            for j in range(nw + 1):
                u = u0 + .04 * e + (u1 - u0 - .08 * e) * j / nw
                g.box(u - (.030 if j in (2, 5) else .014) * e, u + (.030 if j in (2, 5) else .014) * e, d0 - .012 * e, d0 - .004 * e, zd + .40 * e, zd + .67 * e, body)
            for j in range(nw):                                                              # people going home
                if r.random() < .62:
                    u, v = u0 + .04 * e + (u1 - u0 - .08 * e) * (j + r.uniform(.3, .7)) / nw, zd + r.uniform(.49, .56) * e
                    g.lathe([(0, -.002), (.032 * e, -.002)], u, d0 - .007 * e, v, flat('#2a1c30'), 9, 'y')
                    g.box(u - .050 * e, u + .050 * e, d0 - .0075 * e, d0 - .0065 * e, zd + .405 * e, v - .035 * e, flat('#2a1c30'))
            for u in (u0 + .22 * e, u0 + .40 * e, u1 - .40 * e, u1 - .22 * e):
                g.lathe([(0, -.012), (.065 * e, -.012), (.065 * e, .012)], u, d0 + .02 * e, zd + .09 * e, I, 10, 'y')
        g.quad(x0 + cl * .5 - .30 * e, x0 + cl * .5 + .30 * e, zd + .688 * e, zd + .765 * e, d0 - .006 * e, flat('#10121e'))
        text('RIVER LINE', x0 + cl * .5, zd + .727 * e, .062 * e, _on('#ffb040', 3., 2.4, lit, '#5a5468'), 'BebasNeue-Regular.ttf', y=y + .052 * e, ext=.001, bev=0, name='text noink flat')
        if lit > 0:
            signal(g, x0 + L + .01 * e, y + .30 * e, zd + .30 * e, .04 * e, '#fff0c8', glow=.55, rad=.6 * e)
            halo(x0 + L / 2, zd + .52 * e, L * .60, '#ffd090', .13, y - .10 * e, flat_=.22)
            _lamp(x0 + L / 2, y - .6 * e, zd + .5 * e, power * e * e, '#ffdca0', .3 * e)
    if stop:
        u, w_ = a + W * stop_at, 1.9 * e
        g.box(u - w_, u + w_, y - .62 * e, y - .06 * e, zd - .06 * e, zd + .10 * e, concrete('#6a6680', forms=0))
        g.prism([(y - .72 * e, zd + 1.02 * e), (y + .10 * e, zd + 1.02 * e), (y - .30 * e, zd + 1.20 * e)], u - w_ * 1.04, u + w_ * 1.04, corrugated('#5a5f88', .06 * e, .3, .5))
        for i in range(5):
            v = u - w_ * .9 + w_ * 1.8 * i / 4
            g.tube([(v, y - .34 * e, zd + .1 * e), (v, y - .34 * e, zd + 1.05 * e)], .020 * e, m, 5)
            g.ball(v, y - .60 * e, zd + .97 * e, .030 * e, _on(WARM, 8, 3.2, lit), 7)
        bw = min(w_ * 1.3, .17 * e * len(stop))
        g.box(u - bw / 2 - .06 * e, u + bw / 2 + .06 * e, y - .755 * e, y - .73 * e, zd + .74 * e, zd + .98 * e, paint('#20407a', .4, .1, .2))
        text(stop, u, zd + .86 * e, .155 * e, _on('#ffffff', 1.6, 1.6, max(lit, .3)), 'BebasNeue-Regular.ttf', y=y - .76 * e, ext=.002, bev=0, width=bw, name='text noink flat')
        for i in range(3):
            person(r.choice(['towna', 'townb', 'townc', 'townd']), u + (-.72 + i * .62 + r.uniform(-.1, .1)) * w_, y - .56 * e, z=zd + .10 * e, k=.33 * e, dress=r.randint(1, 4), flip=r.random() < .5, glow=.4).name = 'person noink'
        if lit > 0:
            halo(u, zd + .8 * e, w_ * 1.15, WARM, .22, y - .80 * e, flat_=.5)


def aerial_mast(g, x, r, k, y=0., top=-18, z=-5., w=.30, c='#b8485a', dishes=2, guys=True, lit=1., K=None, name=None):
    """tall lattice mast of a radio station with guy ropes, dishes, a hut on its gallery and red lamps with their glow. With K and name (a room's
    own picture) the lamps blink"""
    e, t, I = k / .62, ztop(top, y), IR()
    m = paint(c, .5, .3, .5)
    H = t - z
    q = lambda v: w * e * max(.16, 1 - (v - z) / (H * 1.08))
    n = max(8, int(H / (.42 * e)))
    for s_ in (-1, 1):
        g.tube([(x + s_ * q(z), y, z), (x + s_ * q(t - .9 * e), y, t - .9 * e)], .024 * e, m, 5)
    for i in range(n):
        z0, z1 = z + (t - .9 * e - z) * i / n, z + (t - .9 * e - z) * (i + 1) / n
        s_ = 1 if i % 2 else -1
        mm = m if (i // 3) % 2 else paint('#d8d0d8', .5, .2, .4)
        g.tube([(x - s_ * q(z0), y, z0), (x + s_ * q(z1), y, z1)], .011 * e, mm, 4)
        g.tube([(x + s_ * q(z0), y + .02, z0), (x - s_ * q(z1), y + .02, z1)], .011 * e, mm, 4)
        g.tube([(x - q(z1), y, z1), (x + q(z1), y, z1)], .010 * e, mm, 4)
    g.tube([(x, y, t - .95 * e), (x, y, t)], .020 * e, m, 6)
    for i in range(4):
        v = t - (.18 + i * .16) * e
        g.tube([(x - .13 * e, y, v), (x + .13 * e, y, v)], .009 * e, I, 4)
    v = t - 1.9 * e
    _deck(g, x - .34 * e, x + .34 * e, y - .18 * e, y + .18 * e, v, I, e)
    for i in range(dishes):
        s_ = -1 if i % 2 else 1
        g.lathe([(0, .02 * e), (.10 * e, 0), (.17 * e, -.07 * e), (.155 * e, -.07 * e), (.09 * e, -.015 * e)], x + s_ * .22 * e, y - .20 * e, v - (.28 + i * .22) * e, paint('#c8c4d4', .5, .1, .3), 16, 'y')
    if guys:
        for f in (.62, .30):
            for s_ in (-1, 1):
                g.wire((x + s_ * q(t - f * 5 * e), y, t - f * 5 * e), (x + s_ * 2.4 * e * (1.2 - f), y, z), .02, .005 * e, I)
    for i, v in enumerate((t + .02 * e, t - 1.75 * e, t - 3.6 * e)):
        signal(g, x, y - .05 * e, v, .034 * e, glow=.5 if lit > 0 else 0, rad=.36 * e, K=K if lit > 0 else None, name=f'{name}{i}' if name else None, phase=i * .33)


# ================================================================================================= contact sheets
def _put(u, fn, k=.62, y=0., seed=1, **o):
    g = G(fn.__name__)
    fn(g, X(u), random.Random(seed), k, y=y, **o)
    g.build()


def _back(K, name, d=22.):
    """the painted sky of a district behind a sheet"""
    import importlib
    import os
    dist = importlib.import_module('district.' + name)
    p = os.path.join(core.CACHE, f'sheet_sky_{name}.png')
    Image.fromarray((dist.sky(1024, -28, 388, 1) * 255).astype(np.uint8)).save(p + '.tmp', 'PNG')
    os.replace(p + '.tmp', p)
    zt, zb = Z(-28, d), Z(388, d)
    _quad('sky noink flat', [(X(-60), d, zb), (X(964), d, zb), (X(964), d, zt), (X(-60), d, zt)], _film(p, 1., .62))


def sheet_works(K):
    """the yard of the Bellwether Iron Works: MARTHA, her ovens and halls, the tip, the gas, supper in the terrace"""
    _back(K, 'ironworks')
    yard(K, 118, c='#39445c', tracks=(192, 208, 294))
    _put(540, cooling_tower, .50, 10.4, 3, w=92, top=12)
    _put(600, slag_heap, .50, 8.2, 4, w=220, top=74, power=60)
    _put(404, gasometer, .50, 10.2, 5, w=104, top=40)
    _put(146, blast_furnace, .62, 7.6, 6, top=-16, power=60)
    _put(392, conveyor, .46, 9., 7, w=110, top=44, low=118, label='ORE')
    _put(520, coke_ovens, .52, 5.8, 8, w=190, top=88, power=30)
    _put(372, flare_stack, .5, 7.2, 2, top=22, power=20)
    _put(352, pipe_bridge, .56, 4.6, 9, w=170, top=112)
    _put(274, ladle_train, .62, D(208), 10, n=2, power=20)
    _put(118, saw_halls, .56, D(252), 11, w=226, top=178)
    _put(524, terrace, .62, D(286), 12, w=212, top=196)
    _put(330, yard_lamps, .62, D(236), 13, w=150, n=2, h=1.9, power=10)
    _put(18, stack, .56, 9.6, 14, top=4, w=.2, label='BIW', z=0.)


sheet_works.district, sheet_works.size = 'ironworks', (640, -28, 300)


def sheet_city(K):
    """the skyline of the Neon Mile, larger than in the game: towers, signs, the MIRAMAR, the MOON ROOM, the elevated, and uptown the company"""
    _back(K, 'neon_mile')
    for u, fn, k, y, s_, o in ((596, crown_tower, .5, 12., 1, dict(w=36, top=-8)), (300, searchlights, .5, 13., 2, dict(n=2, h=10., z=-1.)),
                               (36, night_tower, .5, 11., 3, dict(w=62, top=44, kind='deco')), (100, night_tower, .5, 11.4, 4, dict(w=52, top=66, kind='slab', neon=CYAN)),
                               (246, night_tower, .5, 11.2, 5, dict(w=54, top=40, kind='round')), (304, night_tower, .5, 11.6, 6, dict(w=60, top=58, kind='glass')),
                               (430, night_tower, .5, 11.3, 7, dict(w=74, top=54, kind='step')), (500, night_tower, .5, 11.8, 8, dict(w=50, top=20, kind='needle')),
                               (550, night_tower, .5, 11.5, 9, dict(w=56, top=88, kind='slab', neon=MAGENTA)), (374, aerial_mast, .5, 11.9, 10, dict(top=2)),
                               (170, cinema_tower, .62, 8., 11, dict(w=96, top=2, power=60)), (330, roof_hotel, .7, 6.5, 12, dict(w=170, top=78, power=30)),
                               (520, roof_sign, .7, 6., 13, dict(w=150, top=96, kind='owl', power=40)), (80, roof_sign, .7, 5.4, 14, dict(w=130, top=124, kind='hush', legs=2.4)),
                               (238, blade_sign, .7, 5.8, 15, dict(top=120, label='ROOMS')), (320, el_viaduct, .7, 1., 16, dict(w=760, deck=276, span=110, z=-7., train=300, at=.56, stop='HARBOR ST', stop_at=.24, power=40))):
        _put(u, fn, k, y, s_, **o)


sheet_city.district, sheet_city.size = 'neon_mile', (640, -28, 300)


def sheet_all(K):
    """every builder once and small: the works on the upper shelf, the night city on the lower one"""
    f = G('shelf')
    f.box(X(-40), X(680), 1., 12., -.35, -.02, concrete('#3a3f4e', forms=0))
    f.quad(X(-60), X(700), -16., 9., 12.5, flat('#2a3048', .95))
    f.build()
    for u, fn, k, y, s_, o in ((60, blast_furnace, .4, 6., 1, dict(top=22, smoke=.7, power=30)), (196, stack, .4, 8., 2, dict(top=26, label='BIW', z=0.)), (222, stack, .4, 8., 3, dict(top=44, kind='steel', z=0.)),
                               (270, cooling_tower, .36, 7., 3, dict(w=60, top=78)), (318, gasometer, .36, 7.4, 4, dict(w=64, top=80)), (424, conveyor, .36, 7.5, 5, dict(w=90, top=74, low=134)),
                               (560, slag_heap, .36, 8., 6, dict(w=170, top=88, power=30)), (504, flare_stack, .4, 6., 7, dict(top=70)), (210, saw_halls, .4, 3., 8, dict(w=130, top=146)),
                               (350, coke_ovens, .36, 3.4, 9, dict(w=120, top=130, power=10)), (480, pipe_bridge, .4, 4., 10, dict(w=130, top=142)), (590, terrace, .4, 2.4, 11, dict(w=110, top=150)),
                               (62, ladle_train, .36, 2.0, 12, dict(n=2, power=8)), (440, yard_lamps, .4, 1.9, 13, dict(w=120, n=2)),
                               (24, night_tower, .4, 0., 21, dict(w=40, top=236, kind='deco', z=-6.)), (66, night_tower, .4, .2, 22, dict(w=38, top=250, kind='slab', neon=CYAN, z=-6.)), (106, night_tower, .4, .1, 23, dict(w=36, top=232, kind='round', z=-6.)),
                               (146, night_tower, .4, .2, 24, dict(w=38, top=246, kind='glass', z=-6.)), (186, night_tower, .4, .1, 25, dict(w=40, top=240, kind='step', z=-6.)), (222, night_tower, .4, .3, 26, dict(w=40, top=206, kind='needle', z=-6.)),
                               (258, crown_tower, .4, .4, 27, dict(w=26, top=204)), (300, crown_tower, .4, .5, 27, dict(w=26, top=214, lit=False)), (340, aerial_mast, .4, .6, 28, dict(top=208, z=-6.)),
                               (392, cinema_tower, .4, 0., 29, dict(w=60, top=222, z=-6.)), (480, roof_hotel, .46, 0., 30, dict(w=106, top=226, z=-6.)), (578, searchlights, .4, .6, 31, dict(n=2, h=4., z=-3.)),
                               (590, roof_sign, .46, 0., 32, dict(w=84, top=230, kind='gin')), (576, roof_sign, .46, -.8, 33, dict(w=70, top=284, kind='tires')), (506, blade_sign, .5, -1., 34, dict(top=300, label='EATS')),
                               (426, roof_sign, .46, -1., 35, dict(w=62, top=300, kind='lou')), (320, el_viaduct, .5, -1.6, 36, dict(w=700, deck=346, train=200, z=-6., stop='HARBOR ST', stop_at=.3))):
        _put(u, fn, k, y, s_, **o)


sheet_all.district = 'neon_mile'
