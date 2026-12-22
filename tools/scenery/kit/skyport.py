"""The water side of the city for the layers behind a street: canal houses, market hall, cranes, ships, lighthouse, the sea itself.

Same rules as kit.skyline, so that Strip can place them: fn(g, x, r, k, y=0., **options). x in metres, r = own random numbers,
w = width in units, top = screen line of the highest part, y = metres behind the plane of the layer, z = height of the foot in
metres (water lies at WL). k = size: .62 = the row right behind a street (one storey is about 27 units), .44 the next, .3 far off.

  sea(K, 118)                                    water from the horizon at line 118 down to the lower edge of the picture
  st.at(300, gable_house, w=64, top=34, y=8.2)   a canal house whose foot shows at line 143
"""
import math
import os
import random

import bpy
import numpy as np

from scn import core, geo, post
from scn.all import *
from scn.shade import Sh, cached
from . import art2d
from .skyline import Strip, ztop, chimney, plant, skylight, tank, tower, trees, washing, smokestack, coaster

WL = -.34               # height of the water in metres: a quay edge at line 149 meets the water at line 158
WASH = ('#e2a84e', '#d9785e', '#8fae88', '#ecdcb4', '#c8705a', '#7fa8a6', '#e8c48c', '#b9574a', '#dcb09a', '#a9b98c')
IR = lambda: metal('#3a3f48', .6, .3, .4, .5)


# ================================================================================================= materials
@cached
def pane(dark='#1f3f4e', light='#b8dadc', k=.55, share=.5):
    """window glass by day: every pane mirrors another piece of the sky; share = how many are light"""
    s = Sh('pane')
    p, r = s.xyz(s.pos()), s.island()
    w = s.fract(s.add(s.mul(s.sub(p[0], s.mul(p[2], .55)), 2.6), s.mul(r, 7.)))
    band = s.mul(s.smooth(w, .50, .56), s.smooth(w, .92, .86))
    col = s.mix(s.smooth(r, 1. - share * 1.3, 1.1), lin(dark), lin(light))
    return s.pbr(s.mix(s.mul(band, k), col, lin(light)), .18, spec=.5)


@cached
def brine(c='#1f8088', far='#86c6c6', deep='#0f5660', spark='#f2fff2', L=36.57, y0=-10., y1=11., wave=1., foam=0., mirror=.4, dash=.5, shine=0., sx=0., sw=5., glint='#fff2c0', scale=1.):
    """sea or canal: waves that shrink towards the horizon y1, and repeat every L metres. foam = white caps, mirror = share of
    reflection, dash = light strokes on the waves, shine = glitter around x = sx (metres, sw wide)"""
    s = Sh('brine')
    p = s.xyz(s.pos())
    t = s.smooth(p[1], y0, y1)
    q, a = s.mul(s.mixf(t, 1., 2.4), scale), s.mul(p[0], 2 * math.pi / L)
    R = s.mul(q, L / (2 * math.pi) * .42)
    v = s.vec(s.mul(s.ma('COSINE', a), R), s.mul(s.ma('SINE', a), R), s.mul(p[1], s.mul(q, 1.9)))
    big, fine = s.noise(v, 1.0, 3, .5, .35), s.noise(v, 4.2, 3, .55, .2)
    h = s.add(s.mul(big, .7), s.mul(fine, .3))
    col = s.mix(t, lin(c), lin(far))
    col = s.mix(s.mul(s.smooth(h, .50, .38), s.mixf(t, .75, .25)), col, lin(deep))
    d = s.smooth(h, .575, .625)
    col = s.mix(s.mul(d, s.mixf(t, dash, dash * .7)), col, lin(spark))
    if foam:
        rg = s.absv(s.sub(s.noise(v, .62, 4, .55, .5), .5))
        cap = s.mul(s.smooth(rg, .030, .006), s.smooth(s.noise(v, 2.6, 4, .6), .60 - foam * .16, .66 - foam * .16))
        col = s.mix(s.mul(cap, .9), col, lin('#eef6f2'))
    e = 0.
    if shine:
        dx = s.ma('DIVIDE', s.sub(p[0], sx), sw)
        e = s.mul(s.ma('EXPONENT', s.mul(s.mul(dx, dx), -1.)), s.mul(s.smooth(s.noise(v, 7., 2, .5), .60, .68), shine))
    n = s.bump(h, .8 * wave, .10)
    df = s.n('ShaderNodeBsdfDiffuse', {'Color': col, 'Normal': n})
    gl = s.n('ShaderNodeBsdfGlossy', {'Color': (1, 1, 1), 'Roughness': .09, 'Normal': s.bump(h, .32 * wave, .10)})
    mx = s.n('ShaderNodeMixShader', {0: mirror})
    s.t.links.new(df.outputs[0], mx.inputs[1])
    s.t.links.new(gl.outputs[0], mx.inputs[2])
    out = mx.outputs[0]
    if shine:
        em = s.n('ShaderNodeEmission', {'Color': lin(glint), 'Strength': e})
        ad = s.n('ShaderNodeAddShader')
        s.t.links.new(out, ad.inputs[0])
        s.t.links.new(em.outputs[0], ad.inputs[1])
        out = ad.outputs[0]
        s.m.cycles.emission_sampling = 'NONE'
    s.t.links.new(out, s.out.inputs[0])
    return s.m


@cached
def panes(rib='#e8efe8', light='#d8f0ec', dark='#6aa4a8', cw=.16, ch=.30, bar=.10, lamp=0.):
    """a glass roof or a wall of iron and glass: small panes, each with its own piece of sky; lamp = light from inside"""
    s = Sh('panes')
    u = s.xyz(s.uv())
    cu, cv = s.ma('DIVIDE', u[0], cw), s.ma('DIVIDE', u[1], ch)
    fu, fv = s.fract(cu), s.fract(cv)
    rb = s.mx(s.lt(s.absv(s.sub(fu, .5)), bar * .5), s.lt(s.absv(s.sub(fv, .5)), bar * .3))
    wn = s.n('ShaderNodeTexWhiteNoise', {'Vector': s.vec(s.floor(s.add(cu, .5)), s.floor(s.add(cv, .5)), 3.)}, noise_dimensions='3D').outputs[0]
    n = s.add(s.mul(s.noise(s.uv(), .55, 3), .8), s.mul(wn, .42))
    col = s.mix(s.smooth(n, .35, .85), lin(dark), lin(light))
    col = s.mix(rb, col, lin(rib))
    return s.pbr(col, .2, spec=.5, emit=lin('#ffd9a0') if lamp else None, estr=s.mul(s.inv(rb), s.mul(s.add(.3, wn), lamp)) if lamp else 0.)


def seen(color, look):
    """the colour to put into a layer's haze_color so that it comes out of the paint step (exposure, curve, grade of `look`) as `color`"""
    L, want = dict(post.LOOK, **look), post.to_lin(color)
    q = want.copy()
    for _ in range(60):
        got = post.to_lin('#%02x%02x%02x' % tuple(int(round(float(v) * 255)) for v in post.tone(q[None, None].astype(np.float32), L)[0, 0]))
        q = np.clip(q + (want - got) * .7, 0, 1)
    return '#%02x%02x%02x' % tuple(int(round(float(v) * 255)) for v in post.srgb(q))


def _tile(c, e=1.):
    return tiles(c, .15 * e, .085 * e, shade(c, -.45), .7, .35, .5, .3)


# ---------------------------------------------------------------------------------------------- pictures with soft edges
@art2d.cached
def _disc(color, p):
    from PIL import Image
    n = 128
    yy, xx = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1
    a = np.clip(1 - np.hypot(xx, yy), 0, 1) ** p
    c = np.ones((n, n, 4), np.float32)
    c[..., :3] = post.rgbf(color)
    c[..., 3] = a
    return Image.fromarray((c * 255 + .5).astype(np.uint8))


def halo(x, z, rad, color='#ffb860', a=.5, y=-.2, p=1.6, flat_=1.):
    """soft disc of lit haze around a lamp at (x, y, z) metres, radius rad; a = how thick, flat_ < 1 = a wide low glow"""
    c = post.rgbf(color)
    m = _soft(_disc(color, p), a)
    me = bpy.data.meshes.new('halo')
    me.from_pydata([(x + u * rad, y, z + v * rad * flat_) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [], [(0, 1, 2, 3)])
    geo._uv(me, False)
    me.materials.append(m)
    o = bpy.data.objects.new('halo noink flat', me)
    link(o)
    o.visible_diffuse = o.visible_glossy = False
    return o


@cached
def _soft(path, a, e=1.):
    s = Sh('soft')
    im = s.n('ShaderNodeTexImage', interpolation='Linear', extension='CLIP')
    im.image = mats.image(path)
    s.t.links.new(s.n('ShaderNodeUVMap').outputs[0], im.inputs[0])
    em = s.n('ShaderNodeEmission', {'Color': im.outputs[0], 'Strength': e})
    tr, mx = s.n('ShaderNodeBsdfTransparent'), s.n('ShaderNodeMixShader', {0: s.mul(im.outputs[1], a)})
    s.t.links.new(tr.outputs[0], mx.inputs[1])
    s.t.links.new(em.outputs[0], mx.inputs[2])
    s.t.links.new(mx.outputs[0], s.out.inputs[0])
    s.m.cycles.emission_sampling = 'NONE'
    return s.m


# ================================================================================================= clouds for the painted sky
def cumulus(s, x, y, w, h, light='#fffaee', shade='#7fb2c4', deep='#b9d3cc', rim='#ffffff', sun=(-.60, -.62, .50), towers=None, n=None, alpha=1., soft=.14, size=1., veil=None, vk=.6):
    """tall cloud for a scn.skypaint.Sky canvas s, painted billow by billow: crisp lit tops, soft shaded undersides. y = flat base,
    towers = [(place -1..1, height share, width share), ...], size = size of the billows, veil = haze colour that swallows the foot"""
    from scn.skypaint import fractal, smooth
    r, den = s.r, s.den
    L = np.array(sun, np.float32) / np.linalg.norm(sun)
    lc, sc, dc, rc = (post.rgbf(c) for c in (light, shade, deep, rim))
    T = towers or [(r.uniform(-.25, .25), 1., r.uniform(.24, .34))] + [(r.uniform(-.9, .9), r.uniform(.3, .72), r.uniform(.16, .34)) for _ in range(4)]

    def crest(q):
        return h * max(.10, max(b_ * math.exp(-(abs(q - a_) / c_) ** 2.2) for a_, b_, c_ in T)) * max(0., 1 - abs(q) ** 6)
    X0, Y0 = int((x - w * .62) * den), int((y - h * 1.25 - s.y0) * den)
    nx, ny = int(w * 1.24 * den), int(h * 1.45 * den)
    yy, xx = np.mgrid[Y0:Y0 + ny, X0:X0 + nx].astype(np.float32)
    ux, uy = (xx + .5) / den, (yy + .5) / den + s.y0
    b = max(9., min(h, 90.) * .20) * size
    f = lambda m, o, k: fractal(nx, ny, max(3, w * 1.24 / (b * m)), max(3, h * 1.45 / (b * m)), s.np, o, k) - .5
    n1, n2, n3 = f(.9, 5, .62), f(.9, 5, .62), f(2.6, 3, .5)
    wx, wy = ux + n1 * b * 1.15, uy + n2 * b * 1.0             # bends the round puffs into billows
    C, A = np.zeros((ny, nx, 3), np.float32), np.zeros((ny, nx), np.float32)
    P_ = []
    for i in range(n or int(60 + w * h / (b * b) * 7)):
        q = r.uniform(-1, 1)
        H, v = crest(q), r.random() ** .8
        R = b * (1.25 - .75 * v) * r.uniform(.55, 1.3) * (1 - .5 * abs(q) ** 4)
        P_.append((v + r.uniform(-.14, .14), x + q * w / 2, y - R * .1 - v * max(H - R, 0), R))
    for i in range(int(w / b * 11)):                         # small heads all along the upper edge, behind the others
        q, R = r.uniform(-.98, .98), b * r.uniform(.20, .55)
        P_.append((1.2 + r.random() * .2, x + q * w / 2, y - max(crest(q) - R * r.uniform(-.1, .9), R * .5), R))
    for hv, px, py, R in sorted(P_, key=lambda p: -p[0]):
        i0, i1 = max(0, int((py - R * 1.9 - s.y0) * den) - Y0), min(ny, int((py + R * 1.9 - s.y0) * den) - Y0 + 1)
        j0, j1 = max(0, int((px - R * 1.9) * den) - X0), min(nx, int((px + R * 1.9) * den) - X0 + 1)
        if i1 <= i0 or j1 <= j0:
            continue
        cut = (slice(i0, i1), slice(j0, j1))
        u, v = (wx[cut] - px) / R, (wy[cut] - py) / (R * .92)
        d = np.sqrt(u * u + v * v)
        lam = u * L[0] + v * L[1] + np.sqrt(np.clip(1 - d * d, 0, 1)) * L[2]
        hg = np.clip((y - uy[cut]) / h, 0, 1)
        sd = (ux[cut] - x) / w * L[0] * 2.2                    # the whole heap has a sunny and a shady side
        g = smooth(-.05, 1.02, lam * .52 + hg * .46 + sd * .55 + n3[cut] * .55 + .10)
        c = sc + (lc - sc) * g[..., None]
        c = c + (rc - c) * (smooth(.66, .96, lam + n1[cut] * .3) * smooth(.30, .8, g) * .85)[..., None]
        e = soft + .55 * max(0., .55 - hv)
        k = (1 - smooth(1 - e, 1.04, d)) * (1 - .96 * smooth(-.10, .90, v)) * alpha
        a0 = A[cut]
        o = k + a0 * (1 - k)
        C[cut] = np.where(o[..., None] > 1e-4, (c * k[..., None] + C[cut] * (a0 * (1 - k))[..., None]) / np.maximum(o, 1e-4)[..., None], 0)
        A[cut] = o
    hg = np.clip((y - uy) / h, 0, 1)
    C += (dc - C) * (smooth(.34, .02, hg + n3 * .22) * .62)[..., None]
    if veil:
        C += (post.rgbf(veil) - C) * (smooth(.50, 0., hg + n3 * .16) * vk)[..., None]
    A = A * (1 - smooth(-h * .10 - 3., h * .02 + 1., uy - y - n3 * b * 1.6))
    i0, i1 = max(Y0, 0), min(Y0 + ny, s.h)
    j = np.arange(X0, X0 + nx) % s.w
    A, C = A[i0 - Y0:i1 - Y0], C[i0 - Y0:i1 - Y0]
    bk = s.a[i0:i1][:, j]
    s.a[i0:i1, j] = bk + (C - bk) * A[..., None]
    return s


# ------------------------------------------------------------------------------------------------- storm and night clouds
def deck(s, y, dark='#1f343c', mid='#3f5c62', lit='#a9b8a6', edge=16., torn=.55, size=(130, 44), soft=3., alpha=1., high=90., under=.8, y1=None, light=(-.25, 1.), bulge=1., holes=0.):
    """ceiling of heavy storm cloud on a Sky canvas s: fills everything above a ragged line y with hanging bulges, lit from below. edge =
    how far that line wanders, torn = shreds along it, size = width and height of the largest bulges in units, high = height over which it
    darkens, under = glow on the undersides, y1 = upper end (None = none), light = direction to the bright place on the horizon"""
    from scipy import ndimage as nd
    from scn.skypaint import fractal, pnoise, smooth
    H, den = s.y1 - s.y0, s.den
    cx, cy = s.W / size[0], H / size[1]
    hf, a_ = np.zeros((s.h, s.w), np.float32), 1.
    for i in range(6):                                      # round bulges with sharp creases between them
        hf += a_ * np.abs(2 * pnoise(s.w, s.h, cx * 2 ** i, cy * 2 ** i, s.np) - 1)
        a_ *= .52
    n1, n2 = fractal(s.w, s.h, cx * 1.3, cy * 1.3, s.np, 4) - .5, fractal(s.w, s.h, cx * 1.3, cy * 1.3, s.np, 4) - .5
    jj, ii = np.meshgrid(np.arange(s.w, dtype=np.float32), np.arange(s.h, dtype=np.float32))
    hf = nd.map_coordinates(hf, [ii + n2 * size[1] * 1.1 * den, jj + n1 * size[0] * .8 * den], order=1, mode='grid-wrap')
    e = pnoise(s.w, 4, max(3, cx * .8), 2, s.np)[1] + .5 * pnoise(s.w, 4, cx * 3, 2, s.np)[1] - .75
    t = y + e[None, :] * edge * 1.6 - s.yy + (hf - .62) * edge * (.7 + torn) + n1 * edge * torn * 2.2
    a = smooth(-soft * .4, soft, t) * alpha
    if y1 is not None:
        a = a * smooth(y1 - edge, y1 + edge * .4, s.yy + n2 * edge * 2)
    if holes:
        a = a * (1 - smooth(1 - holes, 1.12 - holes, n1 + n2 * .5 + .8))
    g = 0.
    for q, w in ((size[1] * .10, .62), (size[1] * .035, .38)):
        b = nd.gaussian_filter(hf, q * den, mode='wrap')
        gy, gx = np.gradient(b, 1 / den)
        g = g + w * (gx * light[0] * size[0] * .16 - gy * light[1] * size[1] * .22)
    up = np.clip(t / high, 0, 1)
    v = .46 + g * 1.05 * bulge + (hf - .55) * .34 - up * .34
    c = post.rgbf(dark) + (post.rgbf(mid) - post.rgbf(dark)) * smooth(.06, .92, v)[..., None]
    k = smooth(.50, 1.05, v + .20 * (1 - up)) * (1 - smooth(.02, .55, up)) * under
    c = c + (post.rgbf(lit) - c) * np.clip(k, 0, 1)[..., None]
    s.a += (c - s.a) * a[..., None]
    return s


def rainveil(s, x, w, y0, y1, color='#5d787c', k=.7, lean=.34, streaky=.35):
    """curtain of rain under a cloud, from line y0 down to y1, w units wide around x, blown to the left"""
    from scn.skypaint import pnoise, smooth
    sx = s._dx(x) + (s.yy - y0) * lean
    n = pnoise(s.w, 8, s.W / 4.5, 2, s.np)[3] * .5 + pnoise(s.w, 8, s.W / 16, 2, s.np)[3] * .5
    n = np.stack([np.roll(n, -int((q - y0) * lean * s.den)) for q in s.yy[:, 0]])
    a = smooth(1., .1, np.abs(sx) / w * 2) * smooth(y0 - 6, y0 + 12, s.yy) * (1 - smooth(y0 + (y1 - y0) * .55, y1 + 10, s.yy))
    s.mix(color, k * a * (1 - streaky + streaky * 2 * smooth(.2, .85, n)))
    return s


# ================================================================================================= water and quay
def sea(K, line=118., z=WL, u0=-300., u1=None, near=402., name='sea noink', **o):
    """water from the horizon at screen line `line` to line `near`; other arguments go to brine (c, far, deep, wave, foam, shine, sx ..)"""
    g = G(name)
    d0, d1 = D(near, z), D(line, z)
    if 'sx' in o:
        o['sx'] = X(o['sx'])
    g.quadz(X(u0), X(K.W + 300 if u1 is None else u1), d0, d1, z, brine(L=K.W / core.S, y0=min(d0 * .5, d1 - 4), y1=d1, **o))
    return g.build()


def quay(g, x, r, k, y=0., w=1624, z=0., deep=1.5, wall='#8e8676', deck='#b9ab94', cope='#d2c6ae', weed='#4f6a48', every=74, h=.9):
    """quay wall with its edge at depth y, paved for `deep` metres (at k .62) behind it: coping, weed line, ladders, rings, tyres, mooring posts.
    Across a whole layer: x = middle, w = K.W + 600"""
    e, W = k / .62, w / core.S
    a, b = x - W / 2, x + W / 2
    g.box(a, b, y, y + .3, z - h, z - .07 * e, stone(wall, grime=.6, blocks=(.457 * e, .15 * e)))
    g.box(a, b, y + .01, y + deep * e, z - .3, z - .012, cobble(deck, .16 * e, .12 * e, wet=.1, vary=.25))
    g.box(a, b, y - .03 * e, y + .16 * e, z - .07 * e, z, stone(cope, grime=.3, blocks=(.914 * e, .5)))
    g.box(a, b, y - .012, y, WL - .05, WL + .07 * e, flat(weed, .5))
    I, n = IR(), int(w / (every * e))
    for i in range(n):
        u = a + (i + r.uniform(.2, .8)) * W / n
        t = r.random()
        if t < .3:                                  # ladder
            for d in (-.07, .07):
                g.tube([(u + d * e, y - .05 * e, z - .55), (u + d * e, y - .05 * e, z + .03 * e), (u + d * e, y + .05 * e, z + .10 * e)], .010 * e, I, 5)
            for j in range(6):
                g.tube([(u - .07 * e, y - .05 * e, z - .06 * e - j * .085 * e), (u + .07 * e, y - .05 * e, z - .06 * e - j * .085 * e)], .007 * e, I, 4)
        elif t < .65:                               # tyres as fenders
            for j in range(r.randint(1, 3)):
                v = u + j * .30 * e
                g.lathe([(.05 * e, -.03 * e), (.10 * e, -.04 * e), (.11 * e, 0), (.10 * e, .04 * e), (.05 * e, .03 * e)], v, y - .06 * e, z - .20 * e, flat('#26272e', .9), 14, 'y')
                g.tube([(v, y - .05 * e, z - .10 * e), (v, y - .02 * e, z)], .006 * e, flat('#c8b890'), 4)
        else:
            g.ring(u, y - .02 * e, z - .16 * e, .035 * e, .05 * e, y - .03 * e, y - .012 * e, I, 12)
        if r.random() < .6:                         # mooring post
            v = u + r.uniform(-.5, .5) * e
            g.lathe([(.055 * e, 0), (.045 * e, .03 * e), (.04 * e, .13 * e), (.07 * e, .15 * e), (.07 * e, .19 * e), (0, .21 * e)], v, y + .09 * e, z, I, 12)


# ================================================================================================= houses on the canal
def _outline(kind, a, b, z0, z1):
    """gable line from the right eaves over the top to the left eaves"""
    x, w, h = (a + b) / 2, b - a, z1 - z0
    if kind == 'step':
        n, tw = 4, w * .20
        dx, dz, R = (w - tw) / 2 / n, h / (n + .55), []
        for i in range(n):
            R += [(b - i * dx, z0 + (i + .55) * dz), (b - (i + 1) * dx, z0 + (i + .55) * dz)]
        R = [(b, z0)] + R + [(x + tw / 2, z1)]
    elif kind in ('neck', 'bell'):
        hw = w * (.23 if kind == 'neck' else .19)
        zc = z0 + h * (.55 if kind == 'neck' else .60)
        R = [(b, z0), (b, z0 + h * .05)] + [(x + hw + (w / 2 - hw) * (1 - math.sin(t * math.pi / 16)), z0 + h * .05 + (zc - z0 - h * .05) * (1 - math.cos(t * math.pi / 16))) for t in range(1, 9)]
        if kind == 'neck':
            R += [(x + hw, z0 + h * .80), (x + hw * 1.18, z0 + h * .80), (x + hw * 1.18, z0 + h * .84)] + [(x + hw * 1.05 * math.cos(t * math.pi / 10), z0 + h * .84 + h * .16 * math.sin(t * math.pi / 10)) for t in range(0, 6)]
        else:
            R += [(x + hw * math.cos(t * math.pi / 12), zc + (z1 - zc) * math.sin(t * math.pi / 12)) for t in range(1, 7)]
    elif kind == 'spout':
        R = [(b, z0), (x + w * .13, z0 + h * .82), (x + w * .13, z1)]
    else:
        R = [(b, z0), (x, z1)]
    L = [(2 * x - u, v) for u, v in reversed(R)]
    return R + (L[1:] if abs(R[-1][0] - x) < 1e-6 else L)


def _awning(g, a, b, y, z, e, c1, c2='#f4ecd8', out=.34, drop=.17, val=.06):
    n, m = max(4, int((b - a) / (.15 * e))), (cloth(c1), cloth(c2))
    f, zf = y - out * e, z - drop * e
    for i in range(n):
        u0, u1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
        g.poly([(u0, f, zf), (u1, f, zf), (u1, y - .02, z), (u0, y - .02, z)], m[i % 2])
        g.poly([(u0, f, zf - val * e * .8), ((u0 + u1) / 2, f, zf - val * e * 1.25), (u1, f, zf - val * e * .8), (u1, f, zf), (u0, f, zf)], m[i % 2])


def _bloom(g, a, b, y, z, r, e, n=None, cols=('#e8586a', '#f0b83a', '#f4ecec', '#d85aa0')):
    """leaves and flowers in a box from a to b"""
    lf, c = leaf('#3f7a48', '#7fae58'), [flat(q, .8) for q in r.sample(cols, 2)]
    for i in range(n or max(8, int((b - a) / (.022 * e)))):
        u, q, w = r.uniform(a, b), z + r.uniform(-.05, .09) * e, .028 * e * r.uniform(.7, 1.3)
        yy = y - r.uniform(0, .05) * e
        g.poly([(u - w, yy, q), (u, yy - .004, q - w * 1.1), (u + w, yy, q), (u, yy + .004, q + w * 1.2)], lf if r.random() < .62 else c[i % 2])


def _window(g, u, z0, z1, hw, y, e, fr, pn, bars=2, sill=None, r=None, lit=None, shut=None, box=False, blind=True):
    """a sash window in a hole of the wall whose face lies at depth y"""
    t = .030 * e
    g.quad(u - hw, u + hw, z0, z1, y + .075 * e, lit or pn)
    if r and blind:
        q, c = r.random(), cloth(r.choice(['#f4efe0', '#f0e2c0', '#e8d0c0', '#dfe8e0']))
        if q < .26:
            g.quad(u - hw, u + hw, z1 - (z1 - z0) * r.uniform(.2, .55), z1, y + .068 * e, c)
        elif q < .60:
            for sd in (-1, 1):
                p = (u + sd * hw, u + sd * hw * .42, u + sd * hw * .72)
                g.poly([(p[0], y + .066 * e, z1), (p[1], y + .066 * e, z1), (p[2], y + .066 * e, z0 + (z1 - z0) * .3), (p[0], y + .066 * e, z0)][::sd], c)
    for s0, s1, c0, c1 in ((u - hw, u - hw + t, z0, z1), (u + hw - t, u + hw, z0, z1), (u - hw + t, u + hw - t, z0, z0 + t), (u - hw + t, u + hw - t, z1 - t, z1)):
        g.box(s0, s1, y - .004, y + .06 * e, c0, c1, fr)
    g.box(u - t * .3, u + t * .3, y + .045 * e, y + .06 * e, z0 + t, z1 - t, fr)
    for i in range(1, bars + 1):
        v = z0 + (z1 - z0) * i / (bars + 1)
        g.box(u - hw + t, u + hw - t, y + .043 * e, y + .06 * e, v - t * .3, v + t * .3, fr)
    if sill:
        g.box(u - hw - .04 * e, u + hw + .04 * e, y - .05 * e, y + .02, z0 - .045 * e, z0, sill)
    if shut:
        for sd in (-1, 1):
            q = sorted((u + sd * hw * 1.06, u + sd * hw * 1.98))
            g.box(q[0], q[1], y - .026 * e, y - .002, z0 - .01 * e, z1 + .01 * e, shut)
            g.box(q[0] + .02 * e, q[1] - .02 * e, y - .032 * e, y - .02 * e, z0 + .04 * e, (z0 + z1) / 2 - .02 * e, shut)
            g.box(q[0] + .02 * e, q[1] - .02 * e, y - .032 * e, y - .02 * e, (z0 + z1) / 2 + .02 * e, z1 - .03 * e, shut)
    if box:
        g.box(u - hw - .02 * e, u + hw + .02 * e, y - .13 * e, y - .03 * e, z0 - .07 * e, z0 + .02 * e, paint('#5c8a80', .6, .2, .3))
        _bloom(g, u - hw, u + hw, y - .08 * e, z0 + .05 * e, r, e)


def _load(g, x, y, z, e, what, r):
    """what hangs on a hoist: crate, sofa, sacks, piano, barrel. z = height of its top"""
    rp = flat('#d8c49a')
    q = dict(crate=.17, sofa=.30, sacks=.15, piano=.27, barrel=.12).get(what, .17) * e
    for d in (-1, 1):
        g.tube([(x, y, z), (x + d * q, y, z - .20 * e)], .008 * e, rp, 4)
    z -= .20 * e
    if what == 'sofa':
        c = cloth('#c8404a')
        g.box(x - q, x + q, y - .12 * e, y + .08 * e, z - .20 * e, z - .10 * e, c)
        g.box(x - q, x + q, y + .04 * e, y + .12 * e, z - .20 * e, z + .06 * e, c)
        for d in (-1, 1):
            g.box(*sorted((x + d * q, x + d * (q - .07 * e))), y - .13 * e, y + .1 * e, z - .20 * e, z - .02 * e, c)
            g.box(*sorted((x + d * q * .9, x + d * q * .8)), y - .1 * e, y - .06 * e, z - .25 * e, z - .2 * e, wood('#5a3c28'))
    elif what == 'piano':
        c = paint('#2c2026', .25, .1, .1)
        g.box(x - q, x + q, y, y + .14 * e, z - .42 * e, z, c)
        g.box(x - q, x + q, y - .10 * e, y, z - .26 * e, z - .20 * e, c)
        g.box(x - q * .9, x + q * .9, y - .09 * e, y - .01 * e, z - .20 * e, z - .185 * e, flat('#f4ecd8'))
    elif what == 'sacks':
        for i, (d, v) in enumerate(((-.09, -.12), (.09, -.12), (0, -.02))):
            g.ball(x + d * e, y, z + v * e, .10 * e, cloth('#d8c090'), 10, .075 * e)
    elif what == 'barrel':
        g.lathe([(.09 * e, -.3 * e), (.12 * e, -.15 * e), (.09 * e, 0), (0, 0)], x, y, z, wood('#8a5a38', along='z'), 14)
    else:
        g.box(x - q, x + q, y - .13 * e, y + .13 * e, z - .28 * e, z, wood('#c09058'))
        for v in (-.05, -.23):
            g.box(x - q - .005, x + q + .005, y - .135 * e, y - .12 * e, z + (v - .02) * e, z + (v + .02) * e, wood('#8a6238'))


SHOPS = ('BREAD', 'TEA', 'HATS', 'CHEESE', 'BOOKS', 'KEYS', 'TULIPS', 'BICYCLES', 'BUTTONS', 'CLOCKS', 'PICKLES', 'CANDLES')


def gable_house(g, x, r, k, y=0., w=62, top=40, kind=None, c=None, z=0., story=1., lit=.10, hoist=None, shop=None, sign=None, trim='#f2ecdc', shut=None, boxes=.35, mat=None, dorm=None, cols=None, banner=None):
    """canal house. kind = shape of the gable: step, neck, bell, spout, plain, flat (cornice), eaves (tiled roof towards us, dormers).
    hoist = False, True, or what hangs on the rope: crate, sofa, sacks, piano, barrel. shop = word over the awning, False = a front door. cols = windows side by side. banner = the house is sold: its
    windows are boarded up and the developer's grey cloth hangs across the front with these words ('|' = next line)"""
    e, W = k / .62, w / core.S
    a, b = x - W / 2, x + W / 2
    kind = kind or r.choice(['step', 'neck', 'bell', 'spout', 'eaves', 'flat', 'step', 'bell', 'eaves'])
    c = c or r.choice(WASH)
    m = mat or (brick(c, shade(c, -.20), shade(c, .30), .19 * e, .07 * e, .3, .5, .12) if r.random() < .4 else stucco(c, .28, .25, shade(c, -.25), .10))
    tr, fr, pn = paint(trim, .6, .12, .25), paint('#f7f3e8', .5, .08, .15), pane()
    tc = r.choice(['#c0603e', '#b0503a', '#a8583c', '#5a6a78', '#c87048'])
    dr = .85 * e                                        # depth of the ridge behind the front
    h = ztop(top, y + dr if kind == 'eaves' else y)
    gh = 1.0 * e if kind == 'eaves' else .16 * e if kind == 'flat' else min(W * .60, (h - z) * .36)
    he, gf = h - gh, z + 1.24 * e * story
    nf = max(1, round((he - gf - .08 * e) / (e * story)))
    s_ = (he - gf - .08 * e) / nf
    nc = cols or max(2, round(W / (r.choice((.66, .74, .90)) * e)))
    cw = (W - .10 * e) / nc
    hw, wh = min(cw * .30, .22 * e), s_ * .63
    xs = [a + .05 * e + cw * (i + .5) for i in range(nc)]
    if shut is None and kind not in ('step', 'neck') and r.random() < .55 and hw * 4 < cw:
        shut = r.choice(['#4f7f78', '#7a9a6a', '#3f6a80', '#c86a50', '#e8dcc0'])
    sh = paint(shut, .6, .2, .3) if shut else None
    lift = hoist if hoist is not None else (r.random() < .45 and kind not in ('eaves', 'flat'))
    mid = nc // 2 if nc % 2 else None                    # middle column = loading doors
    holes, wins = [], []
    for j in range(nf):
        z0 = gf + s_ * j + s_ * .20
        for i, u in enumerate(xs):
            if lift and i == mid:
                continue
            holes.append((u - hw, u + hw, z0, z0 + wh * (1 - .05 * j)))
            wins.append(holes[-1])
    # ---- ground floor
    shop = r.choice(SHOPS) if shop is None and r.random() < .5 else shop
    dx = r.choice([0, nc - 1])
    dz = .10 * e
    if shop:
        d0 = (a + .10 * e, a + .42 * e) if dx == 0 else (b - .42 * e, b - .10 * e)
        s0 = (d0[1] + .08 * e, b - .12 * e) if dx == 0 else (a + .12 * e, d0[0] - .08 * e)
        holes += [(*d0, z + dz, gf - .34 * e), (*s0, z + .26 * e, gf - .34 * e)]
    else:
        d0 = (xs[dx] - .16 * e, xs[dx] + .16 * e)
        holes.append((*d0, z + dz, gf - .26 * e))
        for i, u in enumerate(xs):
            if i != dx:
                holes.append((u - hw, u + hw, z + .36 * e, gf - .26 * e))
                wins.append(holes[-1])
    g.holes(a, b, z - .6, he, holes, y, y + .16 * e, m)
    warm = emit('#ffd08a', 1.1, 1.0)
    for n, (u0, u1, z0, z1) in enumerate(wins):
        if banner:                                         # sold and empty
            g.quad(u0, u1, z0, z1, y + .075 * e, pn)
            for i in range(3):
                g.box(u0 - .02 * e, u1 + .02 * e, y - .03 * e, y - .008 * e, z0 + (z1 - z0) * (i * .33 + .02) + r.uniform(0, .02) * e, z0 + (z1 - z0) * (i * .33 + .27), wood('#a88a60'))
            continue
        _window(g, (u0 + u1) / 2, z0, z1, hw, y, e, fr, pn, 1 if z1 - z0 < .5 * e else 2, tr, r, warm if r.random() < lit else None, sh, r.random() < boxes)
    dc = paint(r.choice(['#2f6a68', '#b0403a', '#e0a83a', '#30507a', '#3f7a4c', '#f0e8d8']), .4, .15, .2)
    g.quad(d0[0], d0[1], z + dz, gf - (.34 if shop else .26) * e, y + .10 * e, dc)
    g.box(d0[0] + .05 * e, d0[1] - .05 * e, y + .085 * e, y + .10 * e, z + dz + .42 * e, z + dz + .68 * e, pn)
    for i, q in enumerate((.10, .05)):                    # door steps
        g.box(d0[0] - .05 * e - i * .04 * e, d0[1] + .05 * e + i * .04 * e, y - (.10 + .09 * i) * e, y + .1, z - .02, z + q * e, tr)
    if shop:
        g.quad(s0[0], s0[1], z + .26 * e, gf - .34 * e, y + .13 * e, roomwall('#e8c890', '#ffd090', .8, z, gf))
        for i in range(max(3, int((s0[1] - s0[0]) / (.12 * e)))):
            u = r.uniform(s0[0] + .05 * e, s0[1] - .05 * e)
            q = r.uniform(.03, .055) * e
            g.box(u - q, u + q, y + .03 * e, y + .09 * e, z + .28 * e, z + .28 * e + r.uniform(.05, .17) * e, flat(r.choice(['#e8b04a', '#c8583a', '#f0e4c8', '#6a9a7a', '#d88a5a'])))
        for u0, u1, z0, z1 in ((s0[0] - .03 * e, s0[0] + .01 * e, z + .22 * e, gf - .30 * e), (s0[1] - .01 * e, s0[1] + .03 * e, z + .22 * e, gf - .30 * e), (s0[0], s0[1], z + .22 * e, z + .27 * e)):
            g.box(u0, u1, y - .02 * e, y + .05 * e, z0, z1, dc)
        g.box(a + .06 * e, b - .06 * e, y - .05 * e, y + .02, gf - .24 * e, gf + .02 * e, dc)
        c1 = r.choice(['#c8453a', '#2f7a78', '#d8962e', '#3f7a4c', '#c86a88'])
        _awning(g, a + .08 * e, b - .08 * e, y - .02, gf - .24 * e, e, c1)
        text(shop, x, gf - .11 * e, .15 * e, flat('#fbf4e2'), 'BebasNeue-Regular.ttf', y=y - .053 * e, ext=.002, bev=0, name='text sharp', width=min(W * .8, .13 * e * len(shop)))
    # ---- loading doors and hoist
    if lift:
        u = xs[mid] if mid is not None else x
        wd = wood('#6a7a5a' if r.random() < .5 else '#8a5a3c', along='z', tone=.2)
        if mid is not None:
            for j in range(nf):
                z0 = gf + s_ * j + s_ * .10
                g.box(u - .20 * e, u + .20 * e, y - .03 * e, y - .002, z0, z0 + s_ * .74, wd)
                g.box(u - .008 * e, u + .008 * e, y - .036 * e, y - .028 * e, z0, z0 + s_ * .74, flat('#2a2630'))
                g.box(u - .24 * e, u + .24 * e, y - .05 * e, y, z0 - .05 * e, z0, tr)
        hz = he + gh * (.60 if kind != 'flat' else 0.)
        g.box(u - .035 * e, u + .035 * e, y - .42 * e, y + .1, hz, hz + .07 * e, wood('#5a4030'))
        g.lathe([(0, -.02 * e), (.05 * e, -.02 * e), (.05 * e, .02 * e), (0, .02 * e)], u, y - .36 * e, hz - .05 * e, IR(), 12, 'y')
        what = lift if isinstance(lift, str) else r.choice(['', '', 'crate', 'sacks', 'barrel'])
        zl = hz - .1 * e - (hz - gf) * r.uniform(.25, .7) if what else hz - .5 * e
        g.tube([(u, y - .36 * e, hz - .05 * e), (u, y - .36 * e, zl)], .009 * e, flat('#d8c49a'), 4)
        if what:
            _load(g, u, y - .36 * e, zl, e, what, r)
        else:
            g.ball(u, y - .36 * e, zl - .03 * e, .035 * e, IR(), 8)
    # ---- roof
    if kind == 'eaves':
        ti = _tile(tc, e)
        g.prism([(y - .10 * e, he), (y + 2 * dr, he), (y + dr, h)], a, b, ti)
        g.box(a - .02 * e, b + .02 * e, y - .13 * e, y + .02, he - .05 * e, he + .03 * e, tr)
        g.box(a, b, y + dr - .05 * e, y + dr + .05 * e, h - .03 * e, h + .035 * e, ti)
        nd_ = dorm if dorm is not None else max(1, nc - 1) if r.random() < .8 else 0
        for i in range(nd_):
            u, q, dh = a + W * (i + 1) / (nd_ + 1), .19 * e, .40 * e
            f, zd = y + .16 * e, he + .24 * e
            g.box(u - q, u + q, f, f + .8 * e, zd, zd + dh, tr)
            g.quad(u - q * .66, u + q * .66, zd + .05 * e, zd + dh - .05 * e, f - .012 * e, pn)
            g.box(u - .008 * e, u + .008 * e, f - .02 * e, f - .011 * e, zd + .05 * e, zd + dh - .05 * e, fr)
            g.box(u - q * .66, u + q * .66, f - .02 * e, f - .011 * e, zd + dh * .55, zd + dh * .59, fr)
            g.slab([(u - q * 1.25, zd + dh), (u + q * 1.25, zd + dh), (u, zd + dh + .20 * e)], f - .05 * e, f + .8 * e, ti)
    elif kind == 'flat':
        g.box(a - .05 * e, b + .05 * e, y - .16 * e, y + .2 * e, h - .08 * e, h, tr)
        g.box(a - .02 * e, b + .02 * e, y - .08 * e, y + .1, he - .10 * e, h - .08 * e, tr)
        u = a + .06 * e
        while u < b - .05 * e:
            g.box(u, u + .045 * e, y - .13 * e, y - .06 * e, h - .16 * e, h - .08 * e, tr)
            u += .15 * e
        g.box(a, b, y + .1, y + 1.2 * e, he - .4 * e, h - .10 * e, m, top=tar())
        if r.random() < .5:
            for i in range(r.randint(2, 4)):
                u = r.uniform(a + .2 * e, b - .2 * e)
                _bloom(g, u - .12 * e, u + .12 * e, y + .35 * e, h + .10 * e, r, e, 22)
    else:
        P_ = _outline(kind, a, b, he, h)
        g.slab(P_, y, y + .16 * e, m)
        if kind == 'step':
            for (u0, z0), (u1, z1) in zip(P_, P_[1:]):
                if abs(z0 - z1) < 1e-6 and abs(u0 - u1) > .02:
                    g.box(min(u0, u1) - .025 * e, max(u0, u1) + .025 * e, y - .04 * e, y + .18 * e, z0, z0 + .045 * e, tr)
        else:
            g.tube([(u, y - .01 * e, v) for u, v in P_], .034 * e, tr, 6)
        g.slab([(a + .04 * e, he - .06 * e), (b - .04 * e, he - .06 * e), (x, he + gh * .74)], y + .18 * e, y + 1.25 * e, _tile(tc, e))
        g.box(a, b, y - .045 * e, y + .02, he - .05 * e, he + .01 * e, tr)
        if kind in ('neck', 'bell', 'step') and r.random() < .8:
            for d in ((-1, 1) if kind != 'step' else (0,)):
                u, v = (x + d * W * .44, he + gh * .12) if d else (x, h + .04 * e)
                g.lathe([(.03 * e, 0), (.05 * e, .05 * e), (.02 * e, .08 * e), (.045 * e, .13 * e), (0, .19 * e)], u, y + .05 * e, v, tr, 10)
        v = he + gh * (.22 if kind != 'step' else .20)
        if not (lift and mid is not None) and gh > .5 * e:
            _window(g, x, v, v + min(.46 * e, gh * .42), .15 * e, y - .012 * e, e, fr, pn, 1, tr)
        elif gh > .5 * e:
            g.box(x - .17 * e, x + .17 * e, y - .03 * e, y - .001, he + .03 * e, he + gh * .50, wood('#6a7a5a', along='z', tone=.2))
    # ---- stone bands, wall ties, gable stone, chimneys
    if r.random() < .55:
        for j in range(nf):
            for q in (.14, .84):
                g.box(a, b, y - .008 * e, y + .01, gf + s_ * (j + q), gf + s_ * (j + q) + .035 * e, tr)
    elif r.random() < .8:
        for j in range(1, nf + 1):
            for u in (a + .07 * e, b - .07 * e):
                g.box(u - .008 * e, u + .008 * e, y - .02 * e, y, gf + s_ * j - .14 * e, gf + s_ * j + .02 * e, IR())
    if sign:
        text(sign, x, gf + s_ * .02, .13 * e, flat('#fbf4e2'), 'BebasNeue-Regular.ttf', y=y - .012 * e, ext=.002, bev=0, name='text sharp', width=W * .8)
    if banner:
        L_, z1 = banner.split('|'), he - .08 * e
        lh = min(.21 * e, W * .82 / (.46 * max(len(w_) for w_ in L_)))
        q = min(.26 * e, W * .2)
        z0 = max(gf + .04 * e, z1 - q * 1.7 - lh * 1.5 * len(L_) - .12 * e)
        g.sheet(lambda u, v: (a + W * (.04 + .92 * u), y - .08 * e - .02 * e * math.sin(u * 9) * (1 - v), z0 + (z1 - z0) * v - .03 * e * math.sin(u * math.pi) * v), 14, 5, cloth('#7f8a93'))
        zc = z1 - q * .95 - .03 * e
        g.slab([(x - q, zc - q * .62), (x + q, zc - q * .62), (x, zc + q * .78)], y - .112 * e, y - .108 * e, flat('#f0f2f0', .8))
        g.slab([(x - q * .45, zc - q * .30), (x + q * .45, zc - q * .30), (x, zc + q * .34)], y - .116 * e, y - .113 * e, flat('#7f8a93', .8))
        for i, w_ in enumerate(L_):
            text(w_, x, zc - q * .66 - lh * (.85 + 1.4 * i), lh, flat('#f8f8f2', .8), 'BebasNeue-Regular.ttf', y=y - .112 * e, ext=.0005, bev=0, name='text sharp flat noink', width=.44 * lh * len(w_))
    for i in range(r.choice([1, 1, 2])):
        u = r.choice((a + .22 * e, b - .22 * e)) if i == 0 else x + r.uniform(-.1, .1) * W
        zc = he + (gh * (.30 if kind != 'eaves' else .85) if kind != 'flat' else -.1 * e)
        chimney(g, u, r, k * .85, y=y + dr * (1.05 if kind == 'eaves' else .75), z=zc, mat=brick(shade(c, -.12), shade(c, -.3), w=.14 * e, h=.06 * e, grime=.3))


# ================================================================================================= across the water
def cottage(g, x, r, k, y=0., w=24, top=90, z=0., c=None, roof=None, lit=0., rows=None):
    """small plain house for a far shore: a few windows, gable or tiled eaves towards us, a chimney"""
    e, W = k / .62, w / core.S
    a, b, h = x - W / 2, x + W / 2, ztop(top, y)
    c, ti = c or r.choice(WASH), flat(roof or r.choice(['#c0603e', '#a8503c', '#c87850', '#5f7480', '#b06848']), .8)
    m, pn, fr = flat(c, .9), flat('#355260', .3), flat('#f4eedc', .8)
    gb = r.random() < .45
    rh = min(W * .42, (h - z) * .4)
    he = h - rh
    g.box(a, b, y, y + .7 * e, z - 1., he, m)
    if gb:
        g.slab([(a, he), (b, he), (x, h)], y, y + .7 * e, m)
        for p, q in ((a - .02 * e, x), (x, b + .02 * e)):
            z0, z1 = (he - .01 * e, h + .02 * e) if p < x - 1e-6 else (h + .02 * e, he - .01 * e)
            g.poly([(p, y - .04 * e, z0), (q, y - .04 * e, z1), (q, y + .7 * e, z1), (p, y + .7 * e, z0)], ti)
    else:
        g.prism([(y - .05 * e, he), (y + .75 * e, he), (y + .32 * e, h)], a - .02 * e, b + .02 * e, ti)
    n = max(2, int(W / (.30 * e)))
    nz = rows or max(1, int((he - z) / (.42 * e)))
    for j in range(nz):
        for i in range(n):
            u, v, q = a + W * (i + .5) / n, he - (he - z) * (j + .62) / nz, min(.07 * e, W / n * .3)
            g.box(u - q - .015 * e, u + q + .015 * e, y - .012 * e, y - .002, v - .015 * e, v + .20 * e, fr)
            g.quad(u - q, u + q, v, v + .185 * e, y - .016 * e, emit('#ffce80', 1.3, 1.3) if r.random() < lit else pn)
    u = r.choice((a + W * .25, b - W * .25))
    g.box(u - .05 * e, u + .05 * e, y + .3 * e, y + .4 * e, he, h + .10 * e, flat(shade(c, -.25), .9))


def hillside(g, x, r, k, y=0., w=300, top=84, foot=0., green=('#5f9060', '#9ab868'), ground='#86a468', lit=0., cols=None, rows=4, size=1.):
    """a far shore: terraces with small houses between trees, climbing to a crest at line `top`"""
    e, W = k / .62 * size, w / core.S
    dp = 1.8 * e
    H, p0 = ztop(top, y + dp) - foot, r.uniform(0, 6)
    f = lambda q: H * max(0., 1 - abs(q) ** 2.6) * (.80 + .20 * math.sin(q * 4.7 + p0))
    gm, lf = flat(ground, .95), [flat(c, .95) for c in (green[0], hexmix(*green, .5), green[1])]
    for q in range(rows):                                  # back to front
        t = 1 - q / rows
        d, u = y + dp * t, -W / 2
        hz = lambda v: foot + max(0., f(2 * v / W) * t - .50 * e * (1 if q else 0))
        P_ = [(x + W / 2 * (1 - i / 16), hz(W / 2 * (1 - i / 16)) + .02) for i in range(17)]
        g.slab([(x - W / 2, foot - .5), (x + W / 2, foot - .5), *P_], d + .02, d + .1, gm)
        while u < W / 2 * (.97 - .04 * q):
            s_ = r.uniform(.30, .60) * e
            zf = hz(u + s_ / 2)
            if r.random() < .66:
                cottage(g, x + u + s_ / 2, r, k * size, y=d - .3 * e, w=s_ * core.S, top=SY(zf + r.uniform(.42, .80) * e, d - .3 * e), z=zf - .02, lit=lit, c=r.choice(cols) if cols else None)
                g.box(x + u - .03, x + u + s_ + .03, d - .32 * e, d + .05, zf - .16 * e, zf - .02, gm)
            for _ in range(r.randint(1, 3)):                 # bushes and trees round the houses
                a, b = u + r.uniform(0, s_), r.uniform(.10, .24) * e
                g.ball(x + a, d - .36 * e, zf + b * r.uniform(-.3, .5), b * .8, r.choice(lf), 7, b)
            u += s_ + r.uniform(0, .14) * e


def arch_bridge(g, x, r, k, y=0., top=70, deck=104, span=150, n=3, c='#4a8a8c', pier='#c0b498', lamps=True, tram=True, foot=WL):
    """iron bridge of n arches over the water; top = crown of the arches, deck = line of the roadway, span = one arch in units"""
    e, L = k / .62, span / core.S
    m, st_, zt, zd = paint(c, .6, .25, .35), stone(pier, grime=.4), ztop(top, y), ztop(deck, y)
    a = x - n * L / 2
    dp = .5 * e
    g.box(a - L * .25, a + (n + .25) * L, y, y + dp, zd - .09 * e, zd, m)
    g.box(a - L * .25, a + (n + .25) * L, y - .02 * e, y, zd - .16 * e, zd - .11 * e, m)
    for i in range(n + 1):
        u, q = a + i * L, .17 * e
        g.slab([(u - q * 1.5, foot - .5), (u + q * 1.5, foot - .5), (u + q, zd - .09 * e), (u - q, zd - .09 * e)], y - .10 * e, y + dp + .1 * e, st_)
        g.box(u - q * 1.7, u + q * 1.7, y - .14 * e, y + dp + .1 * e, foot - .3, foot + .08 * e, st_)
        g.box(u - q * .8, u + q * .8, y - .08 * e, y + .10 * e, zd, zd + .55 * e, st_)
        g.box(u - q, u + q, y - .10 * e, y + .12 * e, zd + .55 * e, zd + .61 * e, st_)
        g.lathe([(q * .7, 0), (0, .20 * e)], u, y, zd + .61 * e, copper(), 4)
    N = 14
    rise, zz = zt - zd, lambda q: zd + .10 * e + (zt - zd - .10 * e) * (1 - (2 * q - 1) ** 2)
    for i in range(n):
        for yy in (y, y + dp):
            up = [(a + (i + j / N) * L, yy, zz(j / N) + .0) for j in range(N + 1)]
            lo = [(p[0], yy, max(zd, p[2] - .14 * e - rise * .06)) for p in up]
            g.tube(up, .030 * e, m, 5)
            g.tube(lo, .022 * e, m, 5)
            for j in range(N):
                g.tube([up[j], lo[j + 1]] if j % 2 else [lo[j], up[j + 1]], .010 * e, m, 3)
                if j:
                    g.tube([lo[j], (lo[j][0], yy, zd)], .009 * e, m, 3)
    q, I = a - L * .25, 0
    while q < a + (n + .25) * L:
        g.tube([(q, y - .01, zd - .16 * e), (q, y - .01, zd + .16 * e)], .008 * e, m, 3)
        if lamps and I % 5 == 2:
            g.tube([(q, y - .02, zd), (q, y - .02, zd + .42 * e)], .010 * e, m, 4)
            g.ball(q, y - .02, zd + .45 * e, .035 * e, emit('#fff0c4', 3, 2.4), 7)
        q += .22 * e
        I += 1
    for v in (.08, .16):
        g.tube([(a - L * .25, y - .01, zd + v * e), (a + (n + .25) * L, y - .01, zd + v * e)], .008 * e, m, 3)
    if tram:
        u, q = a + L * r.uniform(.8, n - .8), .55 * e
        g.box(u - q, u + q, y + .1 * e, y + .35 * e, zd + .05 * e, zd + .22 * e, flat('#d8a03a', .5))
        g.box(u - q, u + q, y + .1 * e, y + .35 * e, zd + .22 * e, zd + .38 * e, flat('#f4ead0', .5))
        g.box(u - q * 1.03, u + q * 1.03, y + .08 * e, y + .37 * e, zd + .38 * e, zd + .42 * e, flat('#8a5a3a', .5))
        for i in range(6):
            v = u - q + (i + .5) * q / 3
            g.quad(v - q * .11, v + q * .11, zd + .24 * e, zd + .36 * e, y + .095 * e, flat('#35586a', .2))


def lighthouse(g, x, r, k, y=0., top=40, z=.1, c=('#f6f2e6', '#d0483c'), bands=5, house=True, lit=True, beam=0., power=3., rock='#8a8478'):
    """striped tower with a gallery and a lantern on a rock, the keeper's house beside it. beam = strength of the light shafts at night"""
    h = ztop(top, y) - z
    q, st_, I = h * .105, stone(rock, grime=.5), IR()
    ra = lambda t: q * (1 - .38 * t)
    for i in range(16):
        a, s_ = r.uniform(0, 6.28), q * r.uniform(.5, 1.0)
        g.rbox(x + math.cos(a) * q * r.uniform(.6, 2.4), y + math.sin(a) * q * 1.1, z - s_ * 1.1, s_ * 1.5, s_, s_ * r.uniform(.9, 1.5), a, st_)
    g.lathe([(q * 1.5, -.25), (q * 1.45, 0), (0, 0)], x, y, z, st_, 22)
    for i in range(bands):
        t0, t1 = i / bands, (i + 1) / bands
        g.lathe([(ra(t0), h * .80 * t0), (ra(t1), h * .80 * t1)], x, y, z, paint(c[i % 2], .6, .12, .25), 26)
    g.lathe([(ra(1), h * .80), (q * 1.0, h * .81), (q * 1.0, h * .825), (q * .5, h * .826)], x, y, z, I, 26)
    for i in range(14):
        a = 2 * math.pi * i / 14
        g.tube([(x + q * .96 * math.cos(a), y + q * .96 * math.sin(a), z + h * .825), (x + q * .96 * math.cos(a), y + q * .96 * math.sin(a), z + h * .875)], h * .0022, I, 3)
    g.lathe([(q * .97, h * .873), (q * .97, h * .877)], x, y, z, I, 22)
    g.lathe([(q * .47, h * .825), (q * .47, h * .915)], x, y, z, emit('#ffeec0', power, min(power, 3.4)) if lit else pane(), 16)
    for i in range(8):
        a = 2 * math.pi * (i + .5) / 8
        g.tube([(x + q * .48 * math.cos(a), y + q * .48 * math.sin(a), z + h * .825), (x + q * .48 * math.cos(a), y + q * .48 * math.sin(a), z + h * .915)], h * .003, I, 3)
    g.lathe([(q * .60, h * .912), (q * .56, h * .925), (q * .30, h * .955), (q * .07, h * .968), (q * .07, h * .98), (0, h)], x, y, z, paint(c[1], .5, .1, .2), 18)
    for t in (.22, .42, .62):
        g.box(x - q * .11, x + q * .11, y - ra(t) - .01, y - ra(t) + q * .1, z + h * .8 * t, z + h * .8 * t + h * .035, flat('#2f4854', .3))
    g.box(x - q * .20, x + q * .20, y - ra(0) * 1.02, y, z, z + h * .075, paint('#2f6a70', .5))
    if house:
        cottage(g, x + q * 3.1, r, k, y=y + .1, w=q * 3.0 * core.S, top=SY(z + h * .27, y), z=z - .1, c='#f4ecd8', roof='#c0583e', rows=1)
        g.box(x + q * 1.2, x + q * 4.8, y - .15, y + .5, z - .4, z - .01, st_)
    if beam:
        for sd, a in ((-1, .10), (1, .06)):
            _beam(x, y - q, z + h * .87, sd * h * 2.6, h * .30, a, beam)
        halo(x, z + h * .87, h * .32, '#fff0c8', min(.8, beam * 1.4), y - q * 1.2)


@art2d.cached
def _shaft(color):
    from PIL import Image
    w, h = 256, 96
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t, v = xx / (w - 1), (yy / (h - 1) * 2 - 1)
    q = np.abs(v) / (.10 + .88 * t)
    a = np.clip(1 - q, 0, 1) ** .8 * (1 - t) ** 1.3
    c = np.ones((h, w, 4), np.float32)
    c[..., :3], c[..., 3] = post.rgbf(color), a
    return Image.fromarray((c * 255 + .5).astype(np.uint8))


def _beam(x, y, z, dx, h, tilt, a, color='#fff0c8'):
    """light shaft that starts at (x, y, z) and widens over dx metres"""
    me = bpy.data.meshes.new('beam')
    dz = abs(dx) * tilt
    me.from_pydata([(x, y, z - h * .5), (x + dx, y, z + dz - h * .5), (x + dx, y, z + dz + h * .5), (x, y, z + h * .5)][::1 if dx > 0 else 1], [], [(0, 1, 2, 3)])
    geo._uv(me, False)
    me.materials.append(_soft(_shaft(color), a))
    o = bpy.data.objects.new('beam noink flat', me)
    link(o)
    o.visible_diffuse = o.visible_glossy = False
    return o


def breakwater(g, x, r, k, y=0., w=260, h=.32, c='#9a948a', wall=True, spray=0., beacon=None):
    """mole of rough blocks in the water with a low wall on top. spray = height of the surf in metres, beacon = '#ff5040' or '#50ff90' on its head"""
    e, W = k / .62, w / core.S
    m, m2 = stone(c, grime=.5), stone(shade(c, -.18), grime=.5)
    n = int(W / (.13 * e))
    for i in range(n):
        for q in range(3):
            s_ = r.uniform(.13, .24) * e
            u, d = x - W / 2 + W * (i + r.random()) / n, y - .34 * e + q * .22 * e
            g.rbox(u, d, WL - .1 * e + q * h * .24, s_, s_ * .8, s_ * r.uniform(.6, 1.), r.uniform(-.7, .7), r.choice((m, m2)))
    if wall:
        g.box(x - W / 2, x + W / 2 - .1 * e, y + .1 * e, y + .35 * e, WL, WL + h + .12 * e, concrete(shade(c, .2), .5, 0))
        g.box(x - W / 2, x + W / 2 - .1 * e, y + .28 * e, y + .36 * e, WL + h + .12 * e, WL + h + .24 * e, concrete(shade(c, .2), .5, 0))
    if beacon:
        u, zb = x + W / 2 - .2 * e, WL + h + .12 * e
        g.lathe([(.08 * e, 0), (.05 * e, .30 * e), (.09 * e, .31 * e), (.09 * e, .34 * e), (0, .34 * e)], u, y + .2 * e, zb, paint('#d0483c' if beacon[1:3] > beacon[3:5] else '#3f8a5a', .5), 12)
        g.ball(u, y + .18 * e, zb + .40 * e, .05 * e, emit(beacon, 6, 3), 8)
    if spray:
        for i in range(max(2, int(W / (.9 * e)))):
            u, s_ = x + r.uniform(-W / 2, W / 2), spray * r.uniform(.4, 1.)
            _spray(u, y - .45 * e, WL, s_, r)


@art2d.cached
def _burst(i):
    from PIL import Image
    from scn.skypaint import fractal, smooth
    n, rng = 160, np.random.default_rng(40 + i)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / (n - 1)
    u, v = xx * 2 - 1, 1 - yy
    f, f2 = fractal(n, n, 6, 6, rng, 5, .65), fractal(n, n, 22, 22, rng, 3, .6)
    top = .92 * np.exp(-(np.abs(u + (f - .5) * .5) / .52) ** 2.2)
    a = smooth(-.10, .30, top - v + (f2 - .5) * .55) * smooth(.98, .7, np.abs(u))
    a = a * (.45 + .55 * smooth(.35, .75, f2 + (1 - v) * .3))
    c = np.ones((n, n, 4), np.float32)
    c[..., :3] = post.rgbf('#b8d4d6') + (post.rgbf('#ffffff') - post.rgbf('#b8d4d6')) * smooth(.3, .7, f + v * .2)[..., None]
    c[..., 3] = a
    return Image.fromarray((np.clip(c, 0, 1) * 255 + .5).astype(np.uint8))


def _spray(x, y, z, h, r):
    """a burst of surf, h metres high"""
    return card(_burst(r.randrange(5)), x, z + h * .5, h * r.uniform(1.0, 1.5), h, y=y, glow=.12, flip=r.random() < .5, name='spray noink')


def buoy(g, x, r, k, y=0., c='#3f9a60', lamp='#60ff9a', lean=.12, on=True):
    """channel buoy with a lamp in a cage"""
    e, m, I = k / .62, paint(c, .5, .2, .3), IR()
    n0 = len(g.v)
    g.lathe([(0, -.1 * e), (.20 * e, -.08 * e), (.20 * e, .10 * e), (.12 * e, .14 * e), (0, .14 * e)], x, y, WL, m, 16)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        g.tube([(x + .11 * e * math.cos(a), y + .11 * e * math.sin(a), WL + .13 * e), (x + .04 * e * math.cos(a), y + .04 * e * math.sin(a), WL + .50 * e)], .012 * e, m, 4)
    g.lathe([(.06 * e, .50 * e), (.06 * e, .53 * e), (0, .53 * e)], x, y, WL, m, 10)
    g.ball(x, y, WL + .59 * e, .05 * e, emit(lamp, 6, 3) if on else flat('#c8e0d0', .3), 8)
    for i in range(n0, len(g.v)):
        u, v, w = g.v[i]
        g.v[i] = (u + (w - WL) * lean, v, w)


# ================================================================================================= ships and boats
def _hull(g, x, y, L, B, fb, s_, mat, boot=None, stripe=None, sheer=(.35, .15), rake=.07, deckm=None, stern=.03, z=WL):
    """side view of a hull: L long, B wide (into the picture), fb freeboard amidships, s_ = 1 bow to the right. Returns deck(t) = height of
    the deck at t = -.5 (stern) .. .5 (bow)"""
    dk = lambda t: z + fb * (1 + (sheer[0] * max(0., (t - .05) / .45) ** 2 if t > 0 else sheer[1] * max(0., (-t - .15) / .35) ** 2))
    bow = lambda v: .5 - rake * (1 - (v - z) / (dk(.5) - z)) ** .8
    aft = lambda v: -.5 + stern * max(0., 1 - (v - z) / fb) ** 2 * 3
    lv = [z - .12 * fb, z + fb * .15, z + fb * .5, z + fb * .85, dk(.5)]
    R = [(bow(max(z, v)), v) for v in lv]
    top_ = [(t / 10 - .5 + 1e-4, dk(t / 10 - .5)) for t in range(9, 0, -1)]
    A = [(aft(v), v) for v in (dk(-.5), z + fb * .6, z + fb * .2, z - .12 * fb)]

    def put(P_, y0, y1, mt):
        q = [(x + s_ * L * t, v) for t, v in P_]
        g.slab(q if s_ > 0 else q[::-1], y0, y1, mt)
    put(R + top_ + A, y, y + B, mat)
    if deckm:
        for i in range(10):
            t0, t1 = -.49 + i * .097, -.49 + (i + 1) * .097
            u0, u1 = sorted((x + s_ * L * t0, x + s_ * L * t1))
            z0, z1 = (dk(t0), dk(t1)) if s_ > 0 else (dk(t1), dk(t0))
            g.poly([(u0, y + B * .06, z0 + .004), (u1, y + B * .06, z1 + .004), (u1, y + B * .96, z1 + .004), (u0, y + B * .96, z0 + .004)], deckm)

    def band(v0, v1, mt, out):
        put([(bow(v0) + .0004, v0), (bow(v1) + .0004, v1), (aft(v1) - .0004, v1), (aft(v0) - .0004, v0)], y - out, y + .001, mt)
    if boot:
        band(z - .1 * fb, z + fb * .16, boot, .004)
        band(z + fb * .16, z + fb * .20, flat('#f0ece0', .6), .003)
    if stripe:                                             # painted line that follows the sheer
        for i in range(12):
            t0, t1 = aft(z + fb * .9) + .004 + i * .0818, aft(z + fb * .9) + .004 + (i + 1) * .0818
            u0, u1 = x + s_ * L * t0, x + s_ * L * min(t1, bow(dk(t1) - fb * .16) - .002)
            p = [(u0, y - .003, dk(t0) - fb * .17), (u1, y - .003, dk(t1) - fb * .17), (u1, y - .003, dk(t1) - fb * .09), (u0, y - .003, dk(t0) - fb * .09)]
            g.poly(p if s_ > 0 else p[::-1], stripe)
    return dk


def _ports(g, x0, x1, z, y, step, q, mt, r=None, lit=0., warm=None):
    """a row of small windows"""
    n = max(1, int(abs(x1 - x0) / step))
    for i in range(n):
        u = x0 + (x1 - x0) * (i + .5) / n
        g.quad(u - q, u + q, z - q, z + q, y, warm if r and r.random() < lit else mt)


def _derrick(g, x, y, z, h, reach, I, m, up=.8):
    """cargo mast with two booms"""
    g.tube([(x, y, z), (x, y, z + h)], [h * .030, h * .016], m, 7)
    g.box(x - h * .10, x + h * .10, y - h * .02, y + h * .02, z + h * .78, z + h * .81, m)
    for sd in (-1, 1):
        p = (x + sd * reach, y - .02, z + h * up)
        g.tube([(x + sd * h * .04, y, z + h * .12), p], h * .014, m, 5)
        g.tube([(x, y, z + h * .97), p], h * .005, I, 3)
        g.tube([p, (p[0], p[1], z + h * .16)], h * .004, I, 3)


def freighter(g, x, r, k, y=0., w=250, c='#2f5a5e', label='ALDER STAR', flip=False, lit=0., house='#f4ecd8', funnel=('#d8a03a', '#2a3038'), rust=.35):
    """old cargo ship seen from the side: white house amidships, funnel, two cargo masts, hatches, boats. lit = share of windows with light"""
    L, s_ = w / core.S, -1 if flip else 1
    B, fb, I = L * .12, L * .062, IR()
    hm, wh, pn, warm = paint(c, .6, rust, .6, '#8a4a30'), paint(house, .5, .15, .35), flat('#2f4854', .25), emit('#ffd890', 2.2, 2.2)
    dk = _hull(g, x, y, L, B, fb, s_, hm, flat('#a84438', .8), None, deckm=flat('#a08a70', .9))
    X_ = lambda t: x + s_ * L * t
    def bx(t0, t1, d0, d1, z0, z1, mt, **q):
        a, b = sorted((X_(t0), X_(t1)))
        g.box(a, b, y + B * d0, y + B * d1, z0, z1, mt, **q)
    zd = dk(0)
    bx(.36, .497, 0, 1, dk(.38) - .01, dk(.42) + fb * .25, hm, top=flat('#a08a70', .9))          # forecastle
    bx(-.49, -.36, 0, 1, dk(-.4) - .01, dk(-.4) + fb * .30, wh, top=flat('#a08a70', .9))
    lv = fb * .52
    for i, (t0, t1) in enumerate(((-.15, .10), (-.13, .08), (-.115, .06), (-.02, .052))):
        z0 = zd + i * lv
        bx(t0, t1, .08 + .04 * i, .95, z0 - .005, z0 + lv, wh)
        bx(t0 - .006, t1 + .006, .02 + .04 * i, .98, z0 + lv, z0 + lv + fb * .05, wh)
        _ports(g, *sorted((X_(t0 + .008), X_(t1 - .008))), z0 + lv * .55, y + B * (.08 + .04 * i) - .003, L * .014, L * .0032, pn, r, lit, warm)
    a, b = sorted((X_(-.018), X_(.050)))
    g.quad(a, b, zd + 3.42 * lv, zd + 3.80 * lv, y + B * .20 - .004, warm if lit > .3 else pn)
    u, zf = X_(-.075), zd + 3 * lv                                                      # funnel
    g.lathe([(L * .017, 0), (L * .017, L * .036)], u, y + B * .5, zf, paint(funnel[0], .5, .2, .3), 18)
    g.lathe([(L * .0174, L * .036), (L * .0174, L * .044)], u, y + B * .5, zf, paint('#f4ecd8', .5), 18)
    g.lathe([(L * .0172, L * .044), (L * .0172, L * .058), (L * .012, L * .058), (L * .012, L * .05)], u, y + B * .5, zf, paint(funnel[1], .5), 18)
    g.tube([(X_(-.045), y + B * .5, zf), (X_(-.045), y + B * .5, zf + L * .085)], L * .0020, wh, 5)
    g.ball(X_(-.045), y + B * .5, zf + L * .087, L * .0032, emit('#fff4d0', 5, 3) if lit else flat('#e8e0d0'), 7)
    for t in (-.125, -.095, -.03):                                                         # life boats
        g.lathe([(0, -L * .014), (L * .0045, -L * .010), (L * .0058, 0), (L * .0045, L * .010), (0, L * .014)], X_(t), y + B * .06, zd + 2.28 * lv, paint('#e8783a', .6), 10, 'x')
    for t, q in ((.225, .115), (-.255, .10)):
        _derrick(g, X_(t), y + B * .5, dk(t) - .01, L * .135, L * q * .82, I, paint('#d8b070', .6, .2, .4))
        for d in (-.055, .055):
            bx(t + d - .036, t + d + .036, .20, .80, dk(t) - .005, dk(t) + fb * .22, paint('#5a6a62', .7, .3, .5))
    for t in (.46, -.47):
        g.tube([(X_(t), y + B * .5, dk(t)), (X_(t), y + B * .5, dk(t) + L * .05)], L * .0016, I, 4)
    n = 26                                                                              # railing
    for i in range(n):
        t = -.33 + .67 * i / n
        if -.16 < t < .11:
            continue
        g.tube([(X_(t), y + .01, dk(t)), (X_(t), y + .01, dk(t) + fb * .22)], L * .0007, wh, 3)
    if label:
        text(label, X_(.375), dk(.39) - fb * .20, fb * .24, flat('#f4ecd8', .8), 'BebasNeue-Regular.ttf', y=y - .006, ext=.001, bev=0, name='text sharp', width=min(L * .13, fb * .13 * len(label)))
        g.lathe([(L * .004, -.004), (L * .004, .002)], X_(.452), y, dk(.45) - fb * .55, flat('#2a2a30'), 8, 'y')


BOXES = ('#b8503e', '#3f6e8a', '#c8843a', '#4f7f62', '#8a5a7a', '#d8c8a4', '#5a6a78', '#a84a4a', '#2f8a8a')


def container_ship(g, x, r, k, y=0., w=420, c='#27475a', label='BELLWETHER', flip=False, lit=0., tiers=5, load=.86, cols=BOXES, house='#eee8da', rust=.35):
    """long container ship: stacks of boxes on deck, tall white bridge near the stern, mast lamps. lit = share of windows with light"""
    L, s_ = w / core.S, -1 if flip else 1
    B, fb, I = L * .10, L * .048, IR()
    hm, wh, pn, warm = paint(c, .6, rust, .6, '#8a4a30'), paint(house, .5, .15, .35), flat('#2f4854', .25), emit('#ffd890', 2.4, 2.4)
    dk = _hull(g, x, y, L, B, fb, s_, hm, flat('#a04038', .8), None, (.42, .05), .06, flat('#6a5a50', .9))
    X_ = lambda t: x + s_ * L * t
    def bx(t0, t1, d0, d1, z0, z1, mt, **q):
        a, b = sorted((X_(t0), X_(t1)))
        g.box(a, b, y + B * d0, y + B * d1, z0, z1, mt, **q)
    zd, ch = dk(0), fb * .235
    M = [paint(q, .7, .2, .5, '#7a4a38') for q in cols]
    t, i = -.255, 0                                                                      # bays of containers
    while t < .415:
        n = max(1, min(tiers, int(tiers * (1.12 - max(0., t - .18) * 1.7) + r.uniform(-1.2, .6)))) if r.random() < load + .1 else r.randint(0, 2)
        for j in range(n):
            bx(t, t + .0375, .04, .96, dk(t) + fb * .10 + j * ch, dk(t) + fb * .10 + (j + .955) * ch, r.choice(M))
        bx(t + .0385, t + .0405, .02, .10, dk(t), dk(t) + fb * .10 + tiers * ch * .55, I)
        t += .0425
        i += 1
    for q in (-.475, -.432):
        for j in range(r.randint(1, 3)):
            bx(q, q + .0375, .04, .96, dk(q) + fb * .10 + j * ch, dk(q) + fb * .10 + (j + .955) * ch, r.choice(M))
    lv = fb * .30                                                                       # house and bridge
    n = tiers + 3
    bx(-.375, -.290, .06, .94, zd - .01, zd + n * lv, wh)
    for j in range(n):
        _ports(g, *sorted((X_(-.370), X_(-.295))), zd + (j + .5) * lv, y + B * .06 - .003, L * .0095, L * .0020, pn, r, lit, warm)
        bx(-.379, -.286, .0, .06, zd + (j + 1) * lv - fb * .03, zd + (j + 1) * lv, wh)
    zb = zd + n * lv
    bx(-.385, -.282, -.10, 1., zb, zb + lv * 1.25, wh)
    a, b = sorted((X_(-.382), X_(-.285)))
    g.quad(a, b, zb + lv * .45, zb + lv * .95, y - B * .10 - .004, warm if lit > .3 else pn)
    bx(-.352, -.332, .3, .7, zb + lv * 1.2, zb + lv * 1.2 + L * .022, paint('#d0483c', .5))
    bx(-.352, -.332, .3, .7, zb + lv * 1.2 + L * .022, zb + lv * 1.2 + L * .030, paint('#27303a', .5))
    for q, h in ((-.310, .055), (.462, .060)):
        z0 = zb + lv * 1.2 if q < 0 else dk(.46)
        g.tube([(X_(q), y + B * .5, z0), (X_(q), y + B * .5, z0 + L * h)], L * .0018, wh, 5)
        g.ball(X_(q), y + B * .5, z0 + L * h, L * .0032, emit('#fff4d0', 6, 3), 7)
        g.tube([(X_(q) - L * .010, y + B * .5, z0 + L * h * .7), (X_(q) + L * .010, y + B * .5, z0 + L * h * .7)], L * .0012, wh, 4)
    if lit:
        for q in (-.284, -.05, .2, .44):
            g.ball(X_(q), y - .01, dk(q) + fb * .3, L * .0026, emit('#ffe8b8', 7, 3), 6)
    if label:
        text(label, X_(.12), zd - fb * .42, fb * .46, flat('#e8e0cc', .8), 'BebasNeue-Regular.ttf', y=y - .006, ext=.001, bev=0, name='text sharp', width=fb * .22 * len(label))


def sailboat(g, x, r, k, y=0., w=16, sails=True, c=None, sail=None, flip=None, lean=.06):
    """small yacht; sails=False: moored, bare mast with a rolled sail"""
    L, s_ = w / core.S, (-1 if (r.random() < .5 if flip is None else flip) else 1)
    m, wh = paint(c or r.choice(['#f4f0e4', '#2f6a78', '#c8503e', '#f0e0b8', '#3a4a5e']), .4, .1, .2), flat('#e8dcc0', .6)
    n0 = len(g.v)
    _hull(g, x, y, L, L * .26, L * .13, s_, m, None, None, (.3, .1), .10, flat('#c89a62', .7))
    u, h = x + s_ * L * .08, L * 1.45
    z = WL + L * .13
    g.box(*sorted((x - s_ * L * .22, x + s_ * L * .04)), y + L * .05, y + L * .2, z, z + L * .07, flat('#f8f4ea', .5))
    g.tube([(u, y + L * .13, z), (u, y + L * .13, z + h)], L * .014, wh, 5)
    if sails:
        q = cloth(sail or r.choice(['#fbf7ea', '#fbf7ea', '#f4e6c4', '#e8794e', '#f0c25a', '#7fb4b4']))
        g.sheet(lambda a, b: (u - s_ * (.02 + a * .50 * (1 - b)) * L, y + L * .13 - math.sin(a * math.pi) * L * .06, z + L * .12 + b * (h - L * .16)), 5, 8, q)
        g.sheet(lambda a, b: (u + s_ * (.02 + a * .40 * (1 - b)) * L, y + L * .13 - math.sin(a * math.pi) * L * .05, z + L * .06 + b * (h * .82)), 5, 8, cloth('#fbf7ea'))
    else:
        g.tube([(u, y + L * .13, z + L * .16), (u - s_ * L * .46, y + L * .13, z + L * .16)], L * .030, cloth(r.choice(['#3a6a8a', '#e8dcc0', '#b8483e'])), 6)
        for t in (-.48, .48):
            g.tube([(u, y + L * .13, z + h * .96), (x + t * L, y + L * .13, z + L * .03)], L * .004, flat('#5a5e66'), 3)
        g.box(u - L * .10, u + L * .10, y + L * .125, y + L * .135, z + h * .62, z + h * .63, wh)
        if r.random() < .6:
            _pennant(g, u, y + L * .13, z + h, L * .28, r.choice(['#d0483c', '#e8b04a', '#3f8a8a']), s_)
    if sails and lean:
        for i in range(n0, len(g.v)):
            a, b, v = g.v[i]
            g.v[i] = (a + (v - WL) * lean * -s_, b, v)


def _pennant(g, x, y, z, l, c, s_=1):
    g.sheet(lambda a, b: (x + s_ * a * l, y + math.sin(a * 6) * l * .06, z - (b * (1 - a * .8) + a * .15) * l * .30), 6, 2, cloth(c))


def masts(g, x, r, k, y=0., w=120, n=6):
    """a jetty full of moored yachts: a wood of masts with rolled sails and pennants"""
    W = w / core.S
    for i in range(n):
        sailboat(g, x - W / 2 + W * (i + r.uniform(.2, .8)) / n, r, k, y=y + (i % 3) * .30 * k / .62, w=r.uniform(24, 40) * k / .62, sails=False)


def workboat(g, x, r, k, y=0., w=70, kind='trawler', c=None, label=None, flip=False, lit=0.):
    """working boats. kind: trawler (fishing boat with a net on the boom), tug (tyres, funnel, red mast lamp), ferry (two decks of windows),
    barge (long and low, cargo in heaps, washing on the cabin)"""
    L, s_ = w / core.S, -1 if flip else 1
    I, wh, pn, warm = IR(), paint('#f4eedc', .5, .15, .3), pane(), emit('#ffd890', 2., 2.)
    X_ = lambda t: x + s_ * L * t
    c = c or dict(trawler='#2f7f86', tug='#b8443a', ferry='#2c6a70', barge='#4a4a52')[kind]
    fb = L * dict(trawler=.10, tug=.115, ferry=.07, barge=.055)[kind]
    B = L * dict(trawler=.24, tug=.28, ferry=.24, barge=.13)[kind]
    m = paint(c, .5, .3, .4, '#7a4a38')
    sh = dict(trawler=(.8, .25), tug=(.7, .1), ferry=(.15, .15), barge=(.35, .2))[kind]
    dk = _hull(g, x, y, L, B, fb, s_, m, flat('#8a3a34', .8), flat('#f4ecd8', .7), sh, .08 if kind != 'ferry' else .03, flat('#a88660', .9), .05)
    z = dk(0)
    def bx(t0, t1, d0, d1, z0, z1, mt, **q):
        a, b = sorted((X_(t0), X_(t1)))
        g.box(a, b, y + B * d0, y + B * d1, z0, z1, mt, **q)
    g0 = warm if lit else pn
    if kind == 'trawler':
        bx(-.02, .20, .2, .8, z - .01, z + L * .15, wh)
        bx(-.04, .22, .14, .86, z + L * .15, z + L * .165, paint('#c8503e', .5))
        for i in range(4):
            u = X_(.02 + i * .052)
            g.quad(u - L * .019, u + L * .019, z + L * .08, z + L * .13, y + B * .2 - .004, g0)
        g.tube([(X_(-.06), y + B * .5, z), (X_(-.06), y + B * .5, z + L * .52)], L * .011, wood('#c89a62', along='z'), 6)
        g.tube([(X_(-.06), y + B * .5, z + L * .06), (X_(-.42), y + B * .4, z + L * .36)], L * .008, wood('#c89a62', along='z'), 5)
        for t in (-.47, .46):
            g.tube([(X_(-.06), y + B * .5, z + L * .51), (X_(t), y + B * .5, dk(t))], L * .0025, I, 3)
        g.sheet(lambda a, b: (X_(-.40 + a * .20), y + B * (.35 + .1 * math.sin(a * 5)), z + L * (.34 - a * .15 - b * (.20 - .10 * a) - .02 * math.sin(a * 9))), 7, 5, cloth('#4f8a72'))
        for i in range(7):
            g.ball(X_(-.44 + i * .05), y + B * .08, dk(-.3) + L * .012, L * .016, flat(r.choice(['#e8793a', '#f0c04a', '#f4ecd8']), .6), 7)
        for i in range(3):
            bx(-.24 + i * .06, -.19 + i * .06, .3, .6, z, z + L * .035, flat(r.choice(['#c86a3a', '#5a8a9a', '#e0c070'])))
        g.ball(X_(-.06), y + B * .5, z + L * .53, L * .011, emit('#fff0c8', 4, 2.6), 7)
    elif kind == 'tug':
        bx(-.18, .22, .16, .84, z - .01, z + L * .12, wh)
        bx(.02, .20, .20, .80, z + L * .12, z + L * .245, wh)
        bx(.00, .22, .14, .86, z + L * .245, z + L * .262, m)
        for i in range(4):
            u = X_(.045 + i * .043)
            g.quad(u - L * .016, u + L * .016, z + L * .165, z + L * .222, y + B * .2 - .004, g0)
        _ports(g, *sorted((X_(-.16), X_(.20))), z + L * .065, y + B * .16 - .004, L * .055, L * .012, pn, r, lit, warm)
        g.lathe([(L * .045, 0), (L * .042, L * .17), (L * .03, L * .17), (L * .03, L * .14)], X_(-.09), y + B * .5, z + L * .12, paint('#d8a03a', .5, .2, .4), 16)
        g.lathe([(L * .0445, L * .115), (L * .0435, L * .15)], X_(-.09), y + B * .5, z + L * .12, paint('#27303a', .5), 16)
        g.tube([(X_(.09), y + B * .5, z + L * .26), (X_(.09), y + B * .5, z + L * .50)], L * .009, wh, 5)
        g.ball(X_(.09), y + B * .5, z + L * .515, L * .016, emit('#ff5040', 7, 3), 8)
        g.ball(X_(.09), y + B * .4, z + L * .42, L * .012, emit('#fff0c8', 5, 3), 8)
        for i in range(7):
            t = -.40 + i * .125
            if label and i == 5:                             # room for the name
                continue
            g.lathe([(L * .012, -L * .008), (L * .026, -L * .010), (L * .028, 0), (L * .012, L * .006)], X_(t), y - L * .006, dk(t) - fb * .42, flat('#24252b', .9), 10, 'y')
    elif kind == 'ferry':
        for i, (t0, t1) in enumerate(((-.42, .42), (-.36, .34))):
            z0 = z + i * L * .115
            bx(t0, t1, .10, .90, z0 - .01, z0 + L * .105, wh)
            bx(t0 - .02, t1 + .02, .02, .98, z0 + L * .105, z0 + L * .117, m)
            n = 11 - i
            for j in range(n):
                u = X_(t0 + .03 + (t1 - t0 - .06) * (j + .5) / n)
                g.quad(u - L * .024, u + L * .024, z0 + L * .042, z0 + L * .086, y + B * .10 - .004, warm if r.random() < lit else pn)
        z1 = z + L * .232
        bx(.16, .27, .28, .72, z1, z1 + L * .075, wh)
        g.quad(*sorted((X_(.165), X_(.265))), z1 + L * .032, z1 + L * .064, y + B * .28 - .004, g0)
        g.lathe([(L * .030, 0), (L * .028, L * .12), (L * .02, L * .12)], X_(-.06), y + B * .5, z1, paint('#d8a03a', .5, .2, .4), 16)
        g.lathe([(L * .030, L * .085), (L * .029, L * .108)], X_(-.06), y + B * .5, z1, paint('#27303a', .5), 16)
        for t in (-.30, .36):
            g.tube([(X_(t), y + B * .5, z1), (X_(t), y + B * .5, z1 + L * .16)], L * .005, wh, 4)
        _pennant(g, X_(-.30), y + B * .5, z1 + L * .16, L * .09, '#d0483c', -s_)
        for i in range(4):
            u = X_(-.24 + i * .12)
            g.lathe([(L * .009, -.004), (L * .017, -.008), (L * .019, 0)], u, y + B * .02, z + L * .135, flat('#e8583a', .6), 10, 'y')
    else:
        bx(-.42, -.22, .12, .88, z - .01, z + L * .075, wh)
        bx(-.435, -.205, .06, .94, z + L * .075, z + L * .085, paint('#3f7a5a', .5))
        for i in range(3):
            u = X_(-.385 + i * .062)
            g.quad(u - L * .014, u + L * .014, z + L * .022, z + L * .055, y + B * .12 - .004, warm if lit else pn)
        cg = r.choice(['#3a3640', '#c8a050', '#b87848', '#7a9a5a'])
        for i in range(5):
            t = -.13 + i * .115
            g.ball(X_(t), y + B * .5, z + fb * .05, L * .062, gravel(cg, 40., .5), 12, L * .050, B * .42)
        bx(-.19, .40, .0, .06, z, z + fb * .28, m)
        for i in range(3):
            u = X_(-.40 + i * .06)
            _bloom(g, u - L * .014, u + L * .014, y + B * .2, z + L * .095, r, k / .62 * .7, 10)
        z2 = z + L * .16
        g.tube([(X_(-.45), y + B * .5, z), (X_(-.45), y + B * .5, z2)], L * .004, I, 4)
        g.tube([(X_(-.20), y + B * .5, z), (X_(-.20), y + B * .5, z2)], L * .004, I, 4)
        g.wire((X_(-.45), y + B * .5, z2), (X_(-.20), y + B * .5, z2), .02, L * .0018, flat('#e8e0d0'))
        for i in range(5):
            u = X_(-.42 + i * .048)
            g.sheet(lambda a, b: (u + (a - .5) * L * .032, y + B * .5 + math.sin(a * 5 + i) * .01, z2 - .012 - b * L * .042), 3, 3, cloth(['#f4f0e4', '#d8604a', '#e8b84a', '#5f9aa8', '#f0dcc0'][i]))
    if label:
        t = dict(tug=.225, barge=.30).get(kind, .24)
        text(label, X_(t) if kind != 'ferry' else x, dk(t) - fb * .52, fb * .34, flat('#f8f0dc', .8), 'BebasNeue-Regular.ttf', y=y - .006, ext=.001, bev=0, name='text sharp', width=min(L * (.17 if kind == 'tug' else .30), fb * .19 * len(label)))


# ================================================================================================= industry at the water
@art2d.cached
def _puff(light, dark, seed, lean):
    from PIL import Image
    from scn.skypaint import fractal, smooth
    w, h, rng = 256, 320, np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = 1 - yy / (h - 1)
    f, f2 = fractal(w, h, 5, 7, rng, 5, .6) - .5, fractal(w, h, 14, 18, rng, 4, .6) - .5
    cx = .14 + lean * v ** 1.5 + .05 * np.sin(v * 9 + seed)
    ww = .035 + .24 * v ** .8
    d = np.abs(xx / (w - 1) - cx + f * .16 * (v + .1)) / ww
    a = smooth(1.05, .35, d + f2 * .7) * (1 - smooth(.55, 1., v + f * .3)) * smooth(0., .02, v)
    g = smooth(.55, -.55, (xx / (w - 1) - cx) / ww * .6 + f * 1.6 + f2 * 1.2)
    c = np.zeros((h, w, 4), np.float32)
    c[..., :3] = post.rgbf(dark) + (post.rgbf(light) - post.rgbf(dark)) * g[..., None]
    c[..., 3] = a
    return Image.fromarray((np.clip(c, 0, 1) * 255 + .5).astype(np.uint8))


def smoke(x, z, h, y=-.1, light='#f4e8d4', dark='#a89a9c', lean=.5, a=.85, seed=1, w=None):
    """painted smoke that rises h metres from (x, z) and leans to the right; seed = another shape"""
    W = w or h * .8
    m = _soft(_puff(light, dark, seed, lean), a)
    me = bpy.data.meshes.new('smoke')
    x0, x1 = x - .14 * W, x + .86 * W
    me.from_pydata([(x0, y, z), (x1, y, z), (x1, y, z + h), (x0, y, z + h)], [], [(0, 1, 2, 3)])
    geo._uv(me, False)
    me.materials.append(m)
    o = bpy.data.objects.new('smoke noink flat', me)
    link(o)
    o.visible_diffuse = False
    return o


def ironworks(g, x, r, k, y=0., w=220, top=50, c='#7a5a56', glow=1., puff=('#f4e0cc', '#a8929a'), z=0., stacks=3):
    """steel works on a far shore: long sheds with roof lights, a blast furnace with its pipes, chimneys with smoke, orange glow"""
    e, W, h, I = k / .62, w / core.S, ztop(top, y), IR()
    a, m, rf = x - W / 2, brick(c, shade(c, -.25), w=.2 * e, h=.08 * e, grime=.5), corrugated('#8a7a78', .07 * e, .7, .6)
    hot = emit('#ff9a48', 2.6 * glow, 2.6 * min(1.2, glow))
    u = a
    while u < a + W * .97:                                                                   # sheds with a saw-tooth roof
        q, hh = r.uniform(.8, 1.3) * e, r.uniform(.75, 1.05) * e
        g.box(u, u + q, y, y + 1. * e, z - 1, z + hh, m)
        for i in range(3):
            v = u + q * i / 3
            g.slab([(v, z + hh), (v + q / 3, z + hh), (v, z + hh + .22 * e)], y, y + 1. * e, rf)
        for i in range(4):
            v = u + q * (i + .5) / 4
            on = r.random() < .6
            g.box(v - .07 * e, v + .07 * e, y - .01, y + .01, z + hh * .30, z + hh * .72, hot if on else flat('#3a3036'))
        u += q + r.uniform(0, .1) * e
    u = x + W * r.uniform(-.08, .08)                                                         # blast furnace
    H = (h - z) * .86
    fm = metal('#6a5250', .6, .7, .8, .6)
    g.lathe([(.30 * e, 0), (.30 * e, H * .18), (.38 * e, H * .32), (.24 * e, H * .70), (.24 * e, H * .78), (.12 * e, H * .86), (.12 * e, H)], u, y - .1 * e, z, fm, 20)
    for q in (.2, .45, .7):
        g.lathe([(.44 * e, H * q), (.44 * e, H * q + .03 * e), (.2 * e, H * q + .03 * e)], u, y - .1 * e, z, I, 16)
    g.lathe([(.385 * e, H * .20), (.385 * e, H * .26)], u, y - .1 * e, z, hot, 20)
    for i in range(3):                                                                     # stoves
        v = u + (.62 + i * .34) * e
        g.lathe([(.14 * e, 0), (.14 * e, H * .62), (.10 * e, H * .70), (0, H * .73)], v, y, z, fm, 14)
    g.tube([(u, y - .1 * e, z + H), (u + .35 * e, y - .1 * e, z + H * 1.04), (u + .62 * e, y, z + H * .70)], .05 * e, fm, 7)
    g.tube([(u - 1.5 * e, y - .1 * e, z + .1), (u - .12 * e, y - .1 * e, z + H * .92)], .05 * e, I, 5)   # skip hoist
    g.tube([(u - 1.2 * e, y - .1 * e, z), (u - 1.2 * e, y - .1 * e, z + H * .24)], .03 * e, I, 4)
    for i in range(stacks):
        v, t = a + W * (.12 + .76 * i / max(1, stacks - 1)) + r.uniform(-.2, .2), h - r.uniform(0, .5) * e
        if abs(v - u) < .7 * e:
            v += 1.6 * e
        smokestack(g, v, r, k, y=y + .4 * e, top=SY(t, y + .4 * e), w=.17, bands=None if i % 2 else ('#d8d0c4', '#b8403a'), light=False)
        if puff:
            smoke(v, t - .03, r.uniform(1.6, 2.4) * e, y + .4 * e, *puff, lean=r.uniform(.4, .6), a=.8, seed=i + 1)
    if glow:
        halo(u, z + H * .25, 1.1 * e, '#ff9a50', .5 * min(1., glow), y - .5 * e, flat_=.7)


# ================================================================================================= landmarks of the market
def _clock(g, x, y, z, R, time=(5, 40), face='#fbf6e6', rim='#d8a850', lit=False):
    """clock face towards the viewer; hands at time = (hour, minute)"""
    g.lathe([(0, -.03), (R * 1.14, -.03), (R * 1.14, .02)], x, y, z, paint(rim, .4, .1, .2, metal=.4), 24, 'y')
    g.lathe([(0, -.036), (R, -.036)], x, y, z, emit('#fff2cc', 1.6, 1.8) if lit else flat(face, .5), 24, 'y')
    ink_ = flat('#26303a')
    for i in range(12):
        a = i * math.pi / 6
        g.tube([(x + R * .80 * math.sin(a), y - .042, z + R * .80 * math.cos(a)), (x + R * .93 * math.sin(a), y - .042, z + R * .93 * math.cos(a))], R * (.035 if i % 3 else .06), ink_, 4)
    m = time[1] / 60
    for a, l, q in (((time[0] % 12 + m) * math.pi / 6, .52, .070), (m * 2 * math.pi, .78, .045)):
        g.tube([(x - R * .10 * math.sin(a), y - .048, z - R * .10 * math.cos(a)), (x + R * l * math.sin(a), y - .048, z + R * l * math.cos(a))], R * q, ink_, 4)


def clock_tower(g, x, r, k, y=0., w=38, top=10, c='#c9805e', trim='#f2e8d2', time=(5, 40), roof='#5fa08c', lit=False, z=0.):
    """brick tower of the market: clock at 5:40, open bell loft, green copper roof with a gilded weather ship"""
    e, W, h = k / .62, w / core.S, ztop(top, y)
    m, tr, cu = brick(c, shade(c, -.2), shade(c, .3), .19 * e, .07 * e, .35, .4, .15), stone(trim, grime=.35), paint(roof, .55, .25, .4, '#8a6a4a')
    H, d = h - z, W
    body = z + H * .60
    a, b = x - W / 2, x + W / 2
    g.box(a, b, y, y + d, z - .6, body, m)
    for u0, u1 in ((a - .02 * e, a + W * .16), (b - W * .16, b + .02 * e)):
        g.box(u0, u1, y - .03 * e, y + .1, z - .6, body, m)
    for t in (.22, .42, .60):
        g.box(a - .05 * e, b + .05 * e, y - .06 * e, y + d, z + H * t - .05 * e, z + H * t, tr)
    for t in (.12, .31):
        for sd in (-.18, .18):
            u, v = x + sd * W, z + H * t
            g.box(u - W * .07, u + W * .07, y - .02 * e, y + .02, v, v + H * .07, tr)
            g.quad(u - W * .045, u + W * .045, v + .01, v + H * .065, y - .024 * e, flat('#2f4650', .3))
    _clock(g, x, y - .02 * e, z + H * .51, W * .33, time, lit=lit)
    lo = body + H * .13                                                                     # bell loft
    for u in (a + W * .06, x, b - W * .06):
        for yy in (y + W * .08, y + d - W * .1):
            g.box(u - W * .065, u + W * .065, yy - W * .06, yy + W * .06, body, lo, tr)
    g.box(a + W * .1, b - W * .1, y + d * .8, y + d * .84, body, lo, flat('#3a5058', .8))
    for sd in (-.25, .25):
        g.lathe([(W * .10, -.0), (W * .085, W * .05), (W * .05, W * .13), (0, W * .15)], x + sd * W, y + d * .45, body + H * .035, brass(), 14)
        g.ring(x + sd * W, y + W * .1, lo - W * .19, W * .125, W * .19, y + W * .02, y + W * .16, tr, 10, 0, math.pi)
    g.box(a - .02, b + .02, y, y + d, lo - W * .02, lo + .06 * e, tr)
    g.box(a - .08 * e, b + .08 * e, y - .08 * e, y + d + .05, lo + .06 * e, lo + .12 * e, tr)
    zr = lo + .12 * e
    n0 = len(g.v)
    g.lathe([(W * .72, 0), (W * .52, H * .05), (W * .16, H * .16), (W * .13, H * .165), (W * .13, H * .20), (W * .17, H * .205), (0, H * .245)], x, y + d / 2, zr, cu, 4, smooth=False)
    g.turn(math.pi / 4, x, y + d / 2, n0)
    q = zr + H * .24
    g.tube([(x, y + d / 2, q), (x, y + d / 2, h)], .012 * e, brass(), 4)
    g.slab([(x - .11 * e, h - .10 * e), (x + .09 * e, h - .10 * e), (x + .13 * e, h - .05 * e), (x - .14 * e, h - .05 * e)], y + d / 2 - .01, y + d / 2 + .01, brass())
    g.slab([(x - .02 * e, h - .04 * e), (x + .09 * e, h - .04 * e), (x - .01 * e, h + .10 * e)], y + d / 2 - .01, y + d / 2 + .01, brass())


def market_hall(g, x, r, k, y=0., w=250, top=28, c='#c9805e', iron='#4f8f88', label='MARKET HALL', time=(5, 40), lamp=0., flags=True, z=0.):
    """iron and glass market hall: arcade of brick, two glass roofs with a lantern between them, a great fan window with a clock in the
    middle. lamp = light behind the glass (evening .8)"""
    e, W, h = k / .62, w / core.S, ztop(top, y)
    m, tr, I = brick(c, shade(c, -.2), shade(c, .3), .19 * e, .07 * e, .35, .4, .15), stone('#f0e6d0', grime=.35), paint(iron, .5, .2, .3, '#5a4a40')
    gl = panes(shade(iron, .35), '#e0f4ee', '#74b0b2', .16 * e, .24 * e, .16, lamp)
    a, b, H = x - W / 2, x + W / 2, h - z
    h1, h2, h3 = z + H * .34, z + H * .56, z + H * .64                                       # arcade, top of the lower roof, lantern
    dp = 1.1 * e
    g.box(a, b, y + .1, y + dp * 2, z - .6, h1, m)
    g.box(a - .04 * e, b + .04 * e, y + .02, y + .2, h1 - .07 * e, h1, tr)
    n = max(5, int(W / (.95 * e)))
    n += 1 - n % 2
    inside = roomwall('#4a4a44', '#ffcf90', .30 + lamp, z, h1)
    for i in range(n):                                                                    # arcade
        u, q = a + W * (i + .5) / n, W / n * .33
        zt = z + (h1 - z) * .60
        g.box(u - q, u + q, y + .05, y + .11, z + .02, zt, inside)
        for j in range(3):                                 # counters and heaps in the shade behind the arch
            v, s_ = u + (j - 1) * q * .62, r.uniform(.16, .26) * q
            g.box(v - s_, v + s_, y + .035, y + .05, z + .02, z + .02 + (zt - z) * r.uniform(.22, .34), flat(r.choice(['#8a6a48', '#6a7a68', '#7a5a4a'])))
            g.ball(v, y + .045, z + .02 + (zt - z) * .30, s_ * .9, flat(r.choice(['#e8a23a', '#c8503e', '#8fae4a', '#e8d8a0', '#d87a9a']), .7), 8, s_ * .55, .012)
        g.ring(u, y, zt, q * .02, q, y + .05, y + .11, panes(shade(iron, .3), '#cfe8e2', '#5a9296', q * .5, q * .5, .16, lamp), 10, 0, math.pi)
        g.ring(u, y, zt, q, q * 1.22, y + .02, y + .11, tr, 10, 0, math.pi)
        v = a + W * i / n
        g.box(v - W / n * .10, v + W / n * .10, y + .03, y + .12, z - .5, h1 - .07 * e, tr)
        if r.random() < .7 and abs(u - x) > H * .27 * 1.16 + q:
            _awning(g, u - q * 1.02, u + q * 1.02, y + .02, z + (h1 - z) * .60, e, r.choice(['#c8453a', '#2f7a78', '#d8962e', '#3f7a4c']), out=.34, drop=.16, val=.05)
    def roof_(z0, z1, y0, y1, a_, b_, step):
        g.poly([(a_, y0, z0), (b_, y0, z0), (b_, y1, z1), (a_, y1, z1)], gl)
        q = a_
        while q <= b_ + 1e-6:
            g.tube([(q, y0 - .01, z0 + .012), (q, y1 - .01, z1 + .012)], .014 * e, I, 4)
            q += step
        g.box(a_ - .02, b_ + .02, y0 - .05 * e, y0 + .02, z0 - .05 * e, z0 + .02 * e, I)
    st = W / round(W / (.48 * e))
    roof_(h1, h2, y + .12, y + dp * .75, a, b, st)
    zc = h2 + (h3 - h2)                                                                     # lantern wall and upper roof
    a2, b2 = a + st, b - st
    g.quad(a2, b2, h2 - .1, zc, y + dp * .75, gl)
    q = a2
    while q <= b2 + 1e-6:
        g.box(q - .012 * e, q + .012 * e, y + dp * .72, y + dp * .75, h2 - .05, zc, I)
        q += st / 2
    roof_(zc, zc + H * .15, y + dp * .70, y + dp * 1.35, a2 - .04 * e, b2 + .04 * e, st)
    zr = zc + H * .15
    g.box(a2, b2, y + dp * 1.33, y + dp * 1.42, zr - .02, zr + .05 * e, I)
    q = a2                                                                                # cresting on the ridge
    while q < b2:
        g.slab([(q, zr + .05 * e), (q + .10 * e, zr + .05 * e), (q + .05 * e, zr + .13 * e)], y + dp * 1.36, y + dp * 1.38, I)
        q += .12 * e
    R_ = H * .27                                                                          # great fan window
    zb = z + H * .52
    g.box(x - R_ * 1.16, x + R_ * 1.16, y - .10 * e, y + dp, z - .5, zb, m)
    g.box(x - R_ * 1.20, x + R_ * 1.20, y - .14 * e, y + .1, zb - .06 * e, zb, tr)
    g.ring(x, y, zb, 0.0, R_, y - .02 * e, y + .02 * e, gl, 22, 0, math.pi)
    g.ring(x, y, zb, R_, R_ * 1.16, y - .12 * e, y + dp, I, 22, 0, math.pi)
    for q in (.42, .72):
        g.ring(x, y, zb, R_ * q - .012 * e, R_ * q + .012 * e, y - .06 * e, y - .02 * e, I, 20, 0, math.pi)
    for i in range(1, 10):
        t = math.pi * i / 10
        g.tube([(x + R_ * .42 * math.cos(t), y - .04 * e, zb + R_ * .42 * math.sin(t)), (x + R_ * math.cos(t), y - .04 * e, zb + R_ * math.sin(t))], .014 * e, I, 4)
    _clock(g, x, y - .06 * e, zb + R_ * .20 + .05 * e, R_ * .30, time, lit=lamp > 0)
    g.lathe([(R_ * .10, 0), (R_ * .16, R_ * .08), (R_ * .05, R_ * .16), (0, R_ * .22)], x, y, zb + R_ * 1.14, brass(), 12)
    zd = z + H * .26                                                                        # gate below the clock
    g.box(x - R_ * .62, x + R_ * .62, y - .13 * e, y - .09 * e, z, zd, roomwall('#5a5648', '#ffd9a0', .42 + lamp, z, zd + R_ * .4))
    f, qs = y - .135 * e, R_ * .62                                                          # a look down the middle aisle
    for j, (v, s_) in enumerate(((-.74, 1.), (.74, 1.), (-.40, .66), (.40, .66), (-.19, .44), (.19, .44))):
        u, w_, zz = x + v * qs, qs * .22 * s_, z + (zd - z) * (.06 + (1 - s_) * .42)
        c1, hh = r.choice(['#c8453a', '#2f7a78', '#e8a83a', '#3f7a4c']), (zd - z) * .55 * s_
        g.box(u - w_, u + w_, f - .002 * s_, f, zz, zz + hh * .42, flat(r.choice(['#8a6a48', '#a87848']), .8))
        for i in range(4):
            g.quad(u - w_ * 1.15 + i * w_ * .575, u - w_ * 1.15 + (i + 1) * w_ * .575, zz + hh * .80, zz + hh, f - .003 * s_, flat(c1 if i % 2 else '#f4ecd8', .8))
        for i in range(3):
            g.ball(u + (i - 1) * w_ * .62, f, zz + hh * .44, w_ * .30, flat(r.choice(['#e8a23a', '#c8503e', '#8fae4a', '#e8d8a0']), .7), 7, w_ * .22, .006)
    g.box(x - qs * .05, x + qs * .05, f - .001, f, z + (zd - z) * .50, zd, emit('#ffe8b8', 2.5, 2.2))
    g.ring(x, y, zd, 0, R_ * .62, y - .125 * e, y - .10 * e, panes(shade(iron, .3), '#ffe8b8', '#c8a868', R_ * .2, R_ * .2, .16, .5 + lamp), 14, 0, math.pi)
    g.ring(x, y, zd, R_ * .62, R_ * .74, y - .15 * e, y - .09 * e, tr, 14, 0, math.pi)
    if label:
        g.box(x - R_ * 1.02, x + R_ * 1.02, y - .16 * e, y - .11 * e, zb - .27 * e, zb - .08 * e, paint('#2f6a68', .5, .15, .2))
        text(label, x, zb - .175 * e, .13 * e, flat('#ffe9b0', .6), 'AlfaSlabOne-Regular.ttf', y=y - .165 * e, ext=.002, bev=0, name='text sharp', width=R_ * 1.86)
    for sd in (-1, 1):                                                                     # corner pavilions
        u = x + sd * (W / 2 - .06 * e)
        q = .30 * e
        g.box(u - q, u + q, y - .04 * e, y + .6 * e, z - .6, h2, m)
        g.box(u - q * 1.12, u + q * 1.12, y - .08 * e, y + .64 * e, h2 - .05 * e, h2 + .03 * e, tr)
        g.quad(u - q * .42, u + q * .42, h2 - .52 * e, h2 - .16 * e, y - .05 * e, pane())
        g.lathe([(q * 1.05, .03 * e), (q * 1.0, .16 * e), (q * .72, .34 * e), (q * .30, .46 * e), (q * .12, .50 * e), (q * .12, .58 * e), (0, .66 * e)], u, y + .28 * e, h2, I, 16)
        if flags:
            g.tube([(u, y + .28 * e, h2 + .6 * e), (u, y + .28 * e, h2 + 1.25 * e)], .012 * e, tr, 4)
            _pennant(g, u, y + .28 * e, h2 + 1.24 * e, .42 * e, '#d0483c' if sd < 0 else '#e8b04a')


def dome_church(g, x, r, k, y=0., w=110, top=4, c='#efe2c6', roof='#6fae9c', lit=0., z=0.):
    """church with a ribbed copper dome on a ring of columns, a gilded lantern and two small bell towers"""
    e, W, h = k / .62, w / core.S, ztop(top, y + w / core.S * .30)
    m, tr, cu, pn = stone(c, grime=.35), stone(shade(c, .35), grime=.25), paint(roof, .5, .2, .4, '#8a7a52'), emit('#ffd48a', 1.4, 1.4) if lit else flat('#3a5a66', .3)
    H, yc = h - z, y + W * .30
    R_ = W * .26
    z1, z2 = z + H * .36, z + H * .52                                                        # church roof, top of the drum
    g.box(x - W * .5, x + W * .5, y + W * .06, y + W * .56, z - .6, z1, m)
    g.box(x - W * .52, x + W * .52, y + W * .03, y + W * .58, z1 - .06 * e, z1, tr)
    g.box(x - W * .20, x + W * .20, y, y + W * .1, z - .6, z1 - .10 * e, m)                      # portico
    for i in range(5):
        u = x - W * .17 + i * W * .085
        g.lathe([(W * .016, 0), (W * .013, z1 - z - .12 * e)], u, y - W * .015, z, tr, 9)
    g.slab([(x - W * .22, z1 - .10 * e), (x + W * .22, z1 - .10 * e), (x, z1 + W * .10)], y - W * .03, y + W * .1, tr)
    g.lathe([(0, -.012), (W * .022, -.012)], x, y - W * .03, z1 + W * .025, pn, 12, 'y')
    for sd in (-1, 1):
        for i in range(3):
            u, q = x + sd * W * (.255 + i * .085), W * .018
            g.box(u - q * 1.5, u + q * 1.5, y + W * .05, y + W * .062, z + (z1 - z) * .30, z + (z1 - z) * .74, tr)
            g.quad(u - q, u + q, z + (z1 - z) * .33, z + (z1 - z) * .70, y + W * .048, pn)
        u, q = x + sd * W * .43, W * .062                                                    # bell towers
        zt = z + H * .50
        g.box(u - q, u + q, y + W * .04, y + W * .04 + 2 * q, z1, zt, m)
        g.box(u - q * 1.15, u + q * 1.15, y + W * .03, y + W * .05 + 2 * q, zt, zt + .05 * e, tr)
        g.box(u - q * .45, u + q * .45, y + W * .035, y + W * .042, zt - H * .09, zt - H * .02, flat('#3a5058', .6))
        g.lathe([(q * 1.0, 0), (q * .92, q * .6), (q * .5, q * 1.2), (q * .16, q * 1.5), (q * .16, q * 1.9), (0, q * 2.5)], u, y + W * .04 + q, zt + .05 * e, cu, 14)
    g.lathe([(R_ * 1.12, z1 - z - .02), (R_ * 1.12, z1 - z + H * .03), (R_ * .94, z1 - z + H * .03), (R_ * .94, z2 - z)], x, yc, z, m, 28)
    for i in range(15):                                                                    # drum: columns and windows between them
        t = -math.pi + math.pi * (i + .5) / 15
        u, v = math.cos(t), math.sin(t)
        g.lathe([(R_ * .045, 0), (R_ * .04, z2 - z1 - H * .03)], x + u * R_ * 1.03, yc + v * R_ * 1.03, z1 + H * .03, tr, 7)
        if i % 2 == 0:
            g.box(x + u * R_ * .95 - R_ * .05, x + u * R_ * .95 + R_ * .05, yc + v * R_ * .95 - .02, yc + v * R_ * .95, z1 + H * .055, z2 - H * .025, pn)
    g.lathe([(R_ * 1.14, 0), (R_ * 1.14, H * .02), (R_ * 1.0, H * .02), (R_ * 1.0, H * .035)], x, yc, z2, tr, 28)
    zq, hd = z2 + H * .035, H * .27
    P_ = [(R_ * math.cos(i * math.pi / 20) ** .9, hd * math.sin(i * math.pi / 20)) for i in range(9)] + [(R_ * .20, hd * .985)]
    g.lathe(P_, x, yc, zq, cu, 32)
    for i in range(16):
        t = 2 * math.pi * i / 16
        g.tube([(x + (q + R_ * .015) * math.cos(t), yc + (q + R_ * .015) * math.sin(t), zq + v) for q, v in P_], R_ * .022, paint(shade(roof, .25), .5, .1, .2), 4)
    zl = zq + hd * .98
    g.lathe([(R_ * .22, 0), (R_ * .22, H * .012), (R_ * .14, H * .012), (R_ * .14, H * .075), (R_ * .20, H * .078), (R_ * .20, H * .088), (R_ * .10, H * .115), (0, H * .13)], x, yc, zl, tr, 14)
    g.ball(x, yc, zl + H * .138, R_ * .055, brass(), 10)
    g.tube([(x, yc, zl + H * .14), (x, yc, h)], R_ * .016, brass(), 4)
    g.tube([(x - R_ * .07, yc, h - H * .018), (x + R_ * .07, yc, h - H * .018)], R_ * .016, brass(), 4)


def hoist_house(g, x, r, k, y=0., w=110, top=36, c=None, label=None, bays=None, lit=.12, z=0., open_=.4, roof='flat', night=False, shutters=None, story=1.):
    """old brick warehouse: arched windows, a column of loading doors with a hoist per bay, painted name. roof = flat, gable, saw"""
    e, W, h = k / .62, w / core.S, ztop(top, y)
    a, b = x - W / 2, x + W / 2
    c = c or r.choice(['#b0604a', '#a85a48', '#b8785a', '#94584c', '#c08a62'])
    m, tr, I = brick(c, shade(c, -.22), shade(c, .22), .19 * e, .07 * e, .5, .5, .2), stone('#d8c8a8', grime=.5), IR()
    warm, pn = emit('#ffc878', 2.0 if night else 1.2, 2.0 if night else 1.2), flat('#24343e', .3) if night else pane()
    sw = wood(shutters or r.choice(['#4f7a5c', '#7a4a38', '#3f6a78', '#8a6a42']), along='z', tone=.2)
    he = h if roof != 'gable' else h - W * .30
    nb = bays or max(1, round(W / (1.9 * e)))
    nf = max(2, round((he - z - .25 * e) / (.92 * e * story)))
    s_, bw = (he - z - .22 * e) / nf, W / nb
    holes = []
    for i in range(nb):
        for j in range(nf):
            for sd in (-1, 1):
                u, q, v = a + bw * (i + .5 + sd * .315), min(.17 * e, bw * .10), z + s_ * (j + .26)
                holes.append((u - q, u + q, v, v + s_ * .48))
    g.holes(a, b, z - .6, he, holes, y, y + .16 * e, m)
    fr = paint('#d8d8cc', .6, .2, .4)
    for u0, u1, z0, z1 in holes:
        u, q = (u0 + u1) / 2, (u1 - u0) / 2
        g.quad(u0, u1, z0, z1, y + .08 * e, warm if r.random() < lit else pn)
        for i in range(1, 3):
            g.box(u0 + (u1 - u0) * i / 3 - .006 * e, u0 + (u1 - u0) * i / 3 + .006 * e, y + .06 * e, y + .075 * e, z0, z1, fr)
        for i in range(1, 4):
            g.box(u0, u1, y + .06 * e, y + .075 * e, z0 + (z1 - z0) * i / 4 - .006 * e, z0 + (z1 - z0) * i / 4 + .006 * e, fr)
        g.ring(u, y, z1 - q * .3, q * 1.02, q * 1.30, y - .02 * e, y + .02, brick(shade(c, -.25), shade(c, -.35), w=.05 * e, h=.1 * e), 8, math.pi * .12, math.pi * .88)
        g.box(u0 - .03 * e, u1 + .03 * e, y - .04 * e, y + .02, z0 - .045 * e, z0, tr)
    for i in range(nb):                                                                    # loading doors
        u = a + bw * (i + .5)
        for j in range(nf):
            v, q = z + s_ * j + (.02 if j == 0 else s_ * .10), .21 * e
            hh = s_ * .70
            if j and r.random() < open_:
                g.quad(u - q, u + q, v, v + hh, y - .004, flat('#2c2628') if r.random() > lit * 2 else warm)
                for sd in (-1, 1):
                    g.box(*sorted((u + sd * q, u + sd * q * 1.75)), y - .05 * e, y - .01, v, v + hh, sw)
                for t in range(r.randint(1, 3)):
                    p = r.uniform(-.6, .6) * q
                    g.box(u + p - .06 * e, u + p + .06 * e, y - .03 * e, y - .006, v, v + r.uniform(.12, .22) * e, wood('#b08a58') if r.random() < .5 else cloth('#d0b888'))
            else:
                g.box(u - q, u + q, y - .03 * e, y - .002, v, v + hh, sw)
                g.box(u - .008 * e, u + .008 * e, y - .036 * e, y - .028 * e, v, v + hh, flat('#242028'))
                for t in (.18, .78):
                    g.box(u - q, u + q, y - .036 * e, y - .028 * e, v + hh * t, v + hh * t + .03 * e, I)
            if j:
                g.box(u - q * 1.35, u + q * 1.35, y - .13 * e, y + .01, v - .05 * e, v, wood('#6a4a34'))
        zt = he + (W * .30 * (1 - abs(2 * (u - x) / W)) * .5 if roof == 'gable' else -.02 * e)
        g.box(u - .22 * e, u + .22 * e, y - .02 * e, y + .3 * e, he - .06 * e, he + .34 * e, m) if roof != 'gable' else None
        if roof != 'gable':
            g.slab([(u - .28 * e, he + .34 * e), (u + .28 * e, he + .34 * e), (u, he + .56 * e)], y - .08 * e, y + .4 * e, _tile('#6a4a44', e))
            zt = he + .26 * e
        g.box(u - .035 * e, u + .035 * e, y - .50 * e, y + .1, zt, zt + .07 * e, wood('#4a3428'))
        g.lathe([(0, -.02 * e), (.05 * e, -.02 * e), (.05 * e, .02 * e), (0, .02 * e)], u, y - .44 * e, zt - .05 * e, I, 12, 'y')
        t = r.random()
        zl = zt - .1 * e - (he - z) * r.uniform(.2, .65)
        g.tube([(u, y - .44 * e, zt - .05 * e), (u, y - .44 * e, zl)], .008 * e, flat('#d8c49a'), 4)
        if t < .6:
            _load(g, u, y - .44 * e, zl, e, r.choice(['crate', 'sacks', 'barrel', 'crate']), r)
        else:
            g.ball(u, y - .44 * e, zl - .03 * e, .035 * e, I, 8)
    if roof == 'gable':
        q = W * .30
        g.slab([(a, he), (b, he), (x, h)], y, y + .16 * e, m)
        g.slab([(a, he - .05 * e), (b, he - .05 * e), (x, h - .10 * e)], y + .17 * e, y + 1.3 * e, _tile('#7a5450', e))
        for p0, p1 in (((a - .05 * e, he - .02 * e), (x, h + .03 * e)), ((x, h + .03 * e), (b + .05 * e, he - .02 * e))):
            g.tube([(p0[0], y - .02 * e, p0[1]), (p1[0], y - .02 * e, p1[1])], .035 * e, tr, 5)
        g.lathe([(0, -.02), (q * .22, -.02), (q * .22, .02)], x, y, he + q * .42, tr, 18, 'y')
        g.lathe([(0, -.026), (q * .16, -.026)], x, y, he + q * .42, warm if lit > .3 else pn, 18, 'y')
    else:
        g.box(a, b, y + .15 * e, y + 1.4 * e, he - .5 * e, he - .10 * e, m, top=tar())
        g.box(a - .04 * e, b + .04 * e, y - .06 * e, y + .18 * e, he - .06 * e, he, tr)
        if roof == 'saw':
            n = max(2, int(W / (1.0 * e)))
            for i in range(n):
                u0, u1 = a + W * i / n, a + W * (i + 1) / n
                g.slab([(u0, he - .1 * e), (u1, he - .1 * e), (u0, he + .42 * e)], y + .45 * e, y + 1.35 * e, corrugated('#7a7c80', .08 * e, .5))
        else:
            for _ in range(r.randint(1, 3)):
                r.choice((plant, skylight, tank, chimney))(g, r.uniform(a + .4 * e, b - .4 * e), r, k, y=y + .8 * e, z=he - .1 * e)
    if label:
        g.box(a + W * .04, b - W * .04, y - .006, y + .01, he - s_ * .235, he - .085 * e, paint(shade(c, -.42), .8, .3, .6)) if False else None
        text(label, x, he - .14 * e - .13 * s_ if roof != 'gable' else he - .02 * e, .2 * e, flat('#f0e4c8', .9), 'AlfaSlabOne-Regular.ttf', y=y - .008, ext=.001, bev=0, name='text sharp noink', width=min(W * .92, .17 * e * len(label)))


def gulls(g, x, r, k, y=0., w=160, top=40, n=7, size=1., drop=30):
    """gulls gliding far away: a few white strokes with grey wing tips (for pictures of the distance; flying birds in the game are K.add_life)"""
    W, e = w / core.S, k / .62 * size
    a_, b_ = flat('#fbf8ec', .9), flat('#8a9aa2', .9)
    for i in range(n):
        u, z, q = x + r.uniform(-.5, .5) * W, ztop(top + r.uniform(0, drop), y), r.uniform(.09, .17) * e
        up, tl = r.uniform(.25, .75), r.uniform(-.3, .3)
        for sd in (-1, 1):
            p = [(0, 0), (sd * .5, up * .55 + tl * sd * .3), (sd * 1.05, up * .25 + tl * sd * .6)]
            for (u0, z0), (u1, z1), m, t0, t1 in ((p[0], p[1], a_, .13, .11), (p[1], p[2], b_, .11, .02)):
                g.poly([(u + u0 * q, y, z + (z0 - t0) * q), (u + u1 * q, y, z + (z1 - t1) * q), (u + u1 * q, y, z + (z1 + t1) * q), (u + u0 * q, y, z + (z0 + t0) * q)][::sd], m)
        g.poly([(u - .12 * q, y - .01, z - .2 * q), (u + .12 * q, y - .01, z - .2 * q), (u + .10 * q, y - .01, z + .16 * q), (u - .10 * q, y - .01, z + .16 * q)], a_)


def parasols(g, x, r, k, y=0., w=110, n=4, people=True, cols=('#c8453a', '#e8b04a', '#2f8a88', '#f0e6d0')):
    """a cafe terrace on the far quay: striped parasols, tables, chairs, people having coffee"""
    e, W = k / .62, w / core.S
    for i in range(n):
        u, d = x - W / 2 + W * (i + .5) / n + r.uniform(-.1, .1) * e, y + (i % 2) * .22 * e
        c = [cloth(q) for q in r.sample(cols, 2)]
        h, q, N = .70 * e, .36 * e, 12
        g.tube([(u, d, 0), (u, d, h + .16 * e)], .011 * e, flat('#f0e8d8'), 5)
        for j in range(N):
            t0, t1 = 2 * math.pi * j / N, 2 * math.pi * (j + 1) / N
            g.poly([(u + q * math.cos(t0), d + q * math.sin(t0), h), (u + q * math.cos(t1), d + q * math.sin(t1), h), (u, d, h + .16 * e)], c[j % 2])
            g.poly([(u + q * math.cos(t0), d + q * math.sin(t0), h - .05 * e), (u + q * math.cos(t1), d + q * math.sin(t1), h - .05 * e), (u + q * math.cos(t1), d + q * math.sin(t1), h), (u + q * math.cos(t0), d + q * math.sin(t0), h)], c[j % 2])
        g.lathe([(.12 * e, .24 * e), (.12 * e, .255 * e), (0, .255 * e)], u, d - .02 * e, 0, flat('#f4ecdc', .5), 14)
        g.tube([(u, d - .02 * e, 0), (u, d - .02 * e, .24 * e)], .012 * e, IR(), 5)
        for sd in (-1, 1):
            v, m = u + sd * .20 * e, flat(r.choice(['#c8503e', '#3f7a78', '#d8a03a']), .6)
            g.box(v - .05 * e, v + .05 * e, d - .05 * e, d + .05 * e, .13 * e, .145 * e, m)
            g.box(*sorted((v + sd * .05 * e, v + sd * .04 * e)), d - .05 * e, d + .05 * e, .02 * e, .30 * e, m)
            if people and r.random() < .7:
                folk(v - sd * .01 * e, d - .06 * e, r, k, z=-.07 * e, flip=sd > 0)


def folk(x, y, r, k, z=0., flip=None, size=1., glow=.35):
    """one passer-by on a far quay, small enough for the layer (16 units tall at k .62)"""
    o = person(r.choice(['towna', 'townb', 'townc', 'townd']), x, y, z=z, flip=r.random() < .5 if flip is None else flip, k=.33 * k / .62 * size, dress=r.randint(0, 5), glow=glow)
    o.name = 'person noink'
    return o


def crowd(g, x, r, k, y=0., w=120, n=5, z=0., umbrella=0.):
    """people strolling along a far quay, singly and in pairs; umbrella = share who carry one"""
    e, W = k / .62, w / core.S
    for i in range(n):
        u, d = x - W / 2 + W * (i + r.random()) / n, y + r.uniform(0, .3) * e
        for j in range(2 if r.random() < .3 else 1):
            v = u + j * .20 * e
            folk(v, d, r, k, z=z)
            if r.random() < umbrella:
                c = cloth(r.choice(['#c8453a', '#2c3a44', '#d8a03a', '#3f7a88', '#e8dcc0']))
                g.lathe([(.19 * e, .56 * e), (.15 * e, .63 * e), (.06 * e, .68 * e), (0, .69 * e)], v + .02 * e, d - .03 * e, z, c, 9)
                g.tube([(v + .02 * e, d - .03 * e, z + .3 * e), (v + .02 * e, d - .03 * e, z + .72 * e)], .006 * e, IR(), 3)


def elm(g, x, r, k, y=0., h=1.7, w=1., c=('#4f8f4a', '#a8c45c'), z=0., bench=False):
    """round shady tree of a canal side; h = height in metres, w = how wide the crown is (both at k .62). bench = a ring bench below"""
    e, m, bark = k / .62, leaf(*c), wood('#6a4c3a', along='z')
    R_, zc = .52 * e * w, z + h * e - .50 * e
    g.tube([(x, y, z - .2), (x + .02 * e, y, z + h * e * .35), (x - .01 * e, y, zc)], [.060 * e, .042 * e, .030 * e], bark, 7)
    for s_ in (-1, 1):
        g.tube([(x, y, z + h * e * .36), (x + s_ * R_ * .55, y, zc + .05 * e)], [.028 * e, .014 * e], bark, 5)
    under = flat(shade(c[0], -.35), .95)
    for i in range(13):                                    # soft mass inside, blades all over the outside
        a, q = r.uniform(0, 6.283), r.random() ** .6
        g.ball(x + R_ * .72 * q * math.cos(a), y + .10 * e + R_ * .3 * r.uniform(-.5, 1), zc + R_ * .62 * q * math.sin(a), R_ * r.uniform(.30, .42), under, 8)
    for i in range(420):
        a, b = r.uniform(0, 6.283), math.asin(r.uniform(-.75, 1))
        q = R_ * r.uniform(.84, 1.12) * (1 + .13 * math.sin(a * 5 + b * 3))
        px, py, pz = x + q * math.cos(a) * math.cos(b), y - .02 * e + q * .6 * math.sin(a) * math.cos(b), zc + q * .80 * math.sin(b)
        t, s_ = r.uniform(.026, .052) * e, r.uniform(0, 6.283)
        u, v = math.cos(s_) * t, math.sin(s_) * t
        g.poly([(px + u, py - .01, pz + v), (px - v * .7, py, pz + u * .7), (px - u, py + .01, pz - v), (px + v * .7, py, pz - u * .7)], m)
    if bench:
        g.lathe([(.20 * e, .13 * e), (.20 * e, .15 * e), (.09 * e, .15 * e)], x, y, z, wood('#a87a4a'), 12)
        for i in range(6):
            a = math.pi * i / 3
            g.tube([(x + .17 * e * math.cos(a), y + .17 * e * math.sin(a), z), (x + .17 * e * math.cos(a), y + .17 * e * math.sin(a), z + .13 * e)], .010 * e, IR(), 4)


def barrows(g, x, r, k, y=0., w=110, n=4, cols=('#c8453a', '#2f7a78', '#e8a83a', '#3f7a4c'), people=True):
    """market barrows on a far quay: striped roofs, heaps of fruit, fish or flowers, somebody buying"""
    e, W = k / .62, w / core.S
    for i in range(n):
        u, q = x - W / 2 + W * (i + .5) / n + r.uniform(-.05, .05) * e, .26 * e
        c = r.choice(cols)
        for s_ in (-1, 1):
            g.tube([(u + s_ * q * .9, y, 0), (u + s_ * q * .9, y, .64 * e)], .012 * e, wood('#8a6440', along='z'), 4)
        _awning(g, u - q * 1.12, u + q * 1.12, y + .05 * e, .72 * e, e, c, out=.36, drop=.10, val=.05)
        g.box(u - q, u + q, y - .16 * e, y + .06 * e, .06 * e, .20 * e, wood('#a87848'))
        g.box(u - q, u + q, y - .165 * e, y - .155 * e, .08 * e, .17 * e, cloth(shade(c, .45)))
        for s_ in (-.6, .6):
            g.lathe([(0, -.02 * e), (.055 * e, -.02 * e), (.055 * e, .0)], u + s_ * q, y - .17 * e, .055 * e, flat('#4a3a30'), 10, 'y')
        kind = r.choice(['fruit', 'fruit', 'fish', 'bloom'])
        if kind == 'bloom':
            _bloom(g, u - q * .95, u + q * .95, y - .10 * e, .24 * e, r, e * 1.3, 46)
        else:
            C = [flat(a, .6) for a in (r.sample(['#e88a2a', '#d8403a', '#8fb84a', '#f0c83a', '#c85a8a', '#7a4a8a'], 3) if kind == 'fruit' else ['#b8d0d4', '#e8a08a', '#9ab8c0'])]
            for j in range(3):
                a, b = u - q * .95 + j * q * .64, u - q * .95 + (j + .92) * q * .64
                for _ in range(16):
                    g.ball(r.uniform(a + .02 * e, b - .02 * e), y - r.uniform(.02, .14) * e, .205 * e + r.uniform(0, .05) * e, .024 * e, C[j], 5, .024 * e * (.6 if kind == 'fish' else 1))
        if people:
            folk(u + r.choice((-1, 1)) * q * r.uniform(.3, .9), y - .30 * e, r, k)


# ================================================================================================= the container port
LINES_ = ('BELLWETHER', 'RIVERLINE', 'ALDER LINE', 'GREYLINE', 'PELICAN', 'NORTHSTAR')


def signal(g, x, y, z, q=.03, color='#ff4030', e=7., cam=3.2, glow=.45, rad=None, K=None, name=None, pattern='blink', **more):
    """signal lamp, q = its radius in metres, with a soft disc of light (glow = how strong, 0 = none; rad = metres). With K and name
    (a room's own picture) it blinks in the game: period, duty, phase"""
    rad = rad or q * 9
    if not (K and name):
        g.ball(x, y, z, q, emit(color, e, cam), 8)
        if glow:
            halo(x, z, rad, color, glow, y - q * 1.2)
        return
    h = G(name + ' noink')
    h.ball(x, y, z, q, emit(color, e, cam), 10)
    objs, hs = [h.build()], [halo(x, z, rad, color, glow, y - q * 1.2)] if glow else []
    off, on = geo.switch(objs)

    def show(v):
        (on if v else off)()
        for o in hs:
            o.hide_render = not v
    u, v, s_ = U(x), SY(z, y), rad * core.S + 1
    K.flickers.append(dict(name=name, region=(u - s_, u + s_, v - s_, v + s_), off=lambda: show(False), on=lambda: show(True), pattern=pattern, more=dict(dict(period=2.6, duty=.55, phase=round(K.rng.random(), 2)), **more)))


def _lattice(g, p, q, w, m, n=8, r=.35, y2=None):
    """flat lattice girder from p to q (x, z), w wide, at depth y2 = (front, back)"""
    (x0, z0), (x1, z1) = p, q
    l = math.hypot(x1 - x0, z1 - z0)
    nx, nz = -(z1 - z0) / l * w / 2, (x1 - x0) / l * w / 2
    for y in y2:
        for s_ in (-1, 1):
            g.tube([(x0 + nx * s_, y, z0 + nz * s_), (x1 + nx * s_, y, z1 + nz * s_)], w * r * .30, m, 5)
        for i in range(n):
            a, b = i / n, (i + 1) / n
            s_ = 1 if i % 2 else -1
            g.tube([(x0 + (x1 - x0) * a + nx * s_, y, z0 + (z1 - z0) * a + nz * s_), (x0 + (x1 - x0) * b - nx * s_, y, z0 + (z1 - z0) * b - nz * s_)], w * r * .16, m, 4)


def containers(g, x, r, k, y=0., w=150, rows=4, cols=BOXES, names=.25, gaps=.10, z=0., rust=.35, step=True):
    """stacks of shipping containers: one box is 37 units long and 8 high at k .62. rows = highest stack, names = share with a painted
    name, gaps = share of empty places"""
    e, W = k / .62, w / core.S
    L, H, D_ = 1.32 * e, .285 * e, .27 * e
    M = {c: (corrugated(c, .046 * e, rust, .5), paint(shade(c, -.28), .7, .4, .5)) for c in cols}
    u, nt, last = x - W / 2, 0, rows
    while u < x + W / 2 - .3 * e:
        q = L if u + L < x + W / 2 + .1 * e else L / 2
        n = 0 if r.random() < gaps else max(1, min(rows, last + r.choice((-2, -1, 0, 1, 1)) if step else rows - r.randint(0, 2)))
        last = n or r.randint(1, rows)
        for j in range(n):
            v, zz, half = u + r.uniform(-.012, .012) * e, z + j * H, r.random() < .2 and q > L * .9
            for i in range(2 if half else 1):
                c = r.choice(cols)
                m, dk = M[c]
                a, b = v + i * q / 2 + .01 * e, v + (i + 1) * q / (2 if half else 1) - .012 * e
                g.box(a, b, y, y + D_, zz + .006 * e, zz + H - .008 * e, m, top=dk)
                for s0, s1, c0, c1 in ((a - .003 * e, a + .022 * e, zz + .004 * e, zz + H - .006 * e), (b - .022 * e, b + .003 * e, zz + .004 * e, zz + H - .006 * e), (a, b, zz + H - .030 * e, zz + H - .006 * e), (a, b, zz + .004 * e, zz + .026 * e)):
                    g.box(s0, s1, y - .008 * e, y + .01, c0, c1, dk)
                if not half and q > L * .9 and nt < 6 and r.random() < names:
                    nm = r.choice(LINES_)
                    text(nm, (a + b) / 2 + r.uniform(-.2, .2) * e, zz + H * .50, H * .52, flat('#f2ead8', .8), 'BebasNeue-Regular.ttf', y=y - .010 * e, ext=.001, bev=0, name='text sharp', width=min(q * .8, H * .27 * len(nm)))
                    nt += 1
                elif r.random() < .35:
                    p = r.uniform(a + .1 * e, b - .2 * e)
                    g.quad(p, p + .10 * e, zz + H * .38, zz + H * .66, y - .004 * e, flat(r.choice(['#e8dcc0', '#d8b050', '#b8c4c8']), .8))
        if r.random() < .22:                                 # one stack stands with its doors to us
            u += q + .02 * e
            for j in range(r.randint(1, max(1, rows - 1))):
                c, zz = r.choice(cols), z + j * H
                g.box(u, u + D_, y, y + L, zz + .006 * e, zz + H - .008 * e, M[c][1])
                for s0, s1 in ((.02, .47), (.53, .98)):
                    g.box(u + D_ * s0, u + D_ * s1, y - .008 * e, y + .01, zz + .025 * e, zz + H - .03 * e, paint(c, .6, .3, .5))
                for t in (.16, .36, .64, .84):
                    g.tube([(u + D_ * t, y - .014 * e, zz + .02 * e), (u + D_ * t, y - .014 * e, zz + H - .02 * e)], .005 * e, flat('#c8c4b8', .5), 4)
            u += D_ + .02 * e
        else:
            u += q + r.choice((.015, .015, .03, .12)) * e


def gantry(g, x, r, k, y=0., top=4, z=0., c='#b8503a', boom='down', side=1, load=True, label=None, no=None, lit=1., red=.45, trolley=.5, K=None, name=None):
    """ship-to-shore container crane from the side, boom to the right (side = -1: left). boom = down, up or half; load = a container on
    the ropes; lit = floodlights under the girder (0 = off), red = glow of the obstruction lamps. K + name: the lamps blink"""
    H, s_ = ztop(top, y) - z, side
    m, dk, I = paint(c, .6, .35, .5, '#6a4034'), paint(shade(c, -.3), .6, .3, .5), IR()
    P, hb, t, dp = H * .34, z + H * .56, H * .021, H * .15
    a, b, O_, B_ = x - s_ * P / 2, x + s_ * P / 2, H * .62, H * .20
    ang = dict(down=0., half=.5, up=1.22).get(boom, 0.)
    root = b + s_ * H * .03
    tip = lambda q, up=0.: (root + s_ * (q * math.cos(ang) - up * math.sin(ang)), hb + q * math.sin(ang) + up * math.cos(ang))
    ap = (b - s_ * H * .035, z + H * .985)

    def bar(p, q, yy, w, mt=m):
        g.tube([(p[0], yy, p[1]), (q[0], yy, q[1])], w, mt, 5)
    for i, yy in enumerate((y, y + dp)):
        for u in (a, b):
            g.box(u - t, u + t, yy - t * .8, yy + t * .8, z + H * .05, hb + H * .02, m)
            g.box(u - H * .055, u + H * .055, yy - t * 1.1, yy + t * 1.1, z + H * .022, z + H * .05, dk)
            for j in (-1.5, -.5, .5, 1.5):
                g.lathe([(0, -t), (H * .011, -t), (H * .011, t), (0, t)], u + j * H * .026, yy, z + H * .012, I, 9, 'y')
        for v, w in ((.075, .8), (.31, 1.1)):
            g.box(*sorted((a, b)), yy - t * .7, yy + t * .7, z + H * v - t * w, z + H * v + t * w, m)
        bar((a, hb), (b, z + H * .32), yy, t * .55)
        bar((a, z + H * .30), (a + s_ * P * .30, z + H * .08), yy, t * .4)
        bar((b, z + H * .30), (b - s_ * P * .30, z + H * .08), yy, t * .4)
        g.box(*sorted((a - s_ * B_, root)), yy - t * .5, yy + t * .5, hb - t * .9, hb + t * .9, m)          # girder, then the boom
        e0, e1 = tip(0), tip(O_)
        n_ = (-math.sin(ang) * s_ * t * .9, math.cos(ang) * t * .9)
        q = [(e0[0] - n_[0], e0[1] - n_[1]), (e1[0] - n_[0] * .6, e1[1] - n_[1] * .6), (e1[0] + n_[0] * .6, e1[1] + n_[1] * .6), (e0[0] + n_[0], e0[1] + n_[1])]
        g.slab(q if s_ > 0 else q[::-1], yy - t * .5, yy + t * .5, m)
        for q0, q1 in ((ap, (b, hb)), (ap, (a, hb)), (ap, (b + s_ * H * .02, hb))):
            bar(q0, q1, yy, t * .55)
        bar(((a + ap[0]) / 2, (hb + ap[1]) / 2), (b, hb + H * .16), yy, t * .35)
        for q in ((.42, .92) if ang < .3 else (.5, .95)):                                       # stays
            bar(ap, tip(O_ * q, t), yy, t * .24)
        bar(ap, (a - s_ * B_ * .92, hb), yy, t * .30)
        for q in range(int(H / (.045 * H) * .62)):                                             # railing on the boom
            p0, p1 = tip(q * H * .045, t), tip(q * H * .045, t + H * .022)
            if q * H * .045 < O_ and i == 0:
                bar(p0, p1, yy, t * .10, I)
        if i == 0:
            bar(tip(0, t + H * .022), tip(O_, t + H * .022), yy, t * .10, I)
            bar((a - s_ * B_, hb + t + H * .022), (b, hb + t + H * .022), yy, t * .10, I)
    for v in (.31, .56, .985):
        u = ap[0] if v > .9 else a
        for u in ((ap[0],) if v > .9 else (a, b)):
            g.box(u - t * .7, u + t * .7, y, y + dp, z + H * v - t * .7, z + H * v + t * .7, dk)
    v0, v1 = a - s_ * t * 1.6, a - s_ * H * .078                                                 # stair tower on the land leg
    for u in (v0, v1):
        bar((u, z + H * .02), (u, z + H * .555), y - t, t * .13, I)
    for j in range(8):
        z0, z1 = z + H * (.03 + j * .065), z + H * (.095 + j * .065)
        u0, u1 = (v0, v1)[::1 if j % 2 else -1]
        bar((u0, z0), (u1, z1), y - t, t * .17, I)
        g.box(*sorted((v0, v1)), y - t * 1.2, y - t * .8, z1 - t * .10, z1 + t * .06, I)
    u0, u1 = sorted((a - s_ * B_ * .98, a - s_ * H * .02))                                       # machinery house
    g.box(u0, u1, y - t, y + dp + t, hb + t * .9, hb + H * .085, paint('#d8d0bc', .6, .3, .5), top=I)
    _ports(g, u0 + t, u1 - t, hb + H * .058, y - t - .004, H * .030, H * .007, pane(), r, .5 if lit else 0., emit('#ffd890', 2., 2.))
    if label:
        text(label, a + s_ * (P * .5), z + H * .31, t * 1.5, flat('#f4ead4', .8), 'BebasNeue-Regular.ttf', y=y - t * .75, ext=.001, bev=0, name='text sharp', width=P * .8)
    if no:
        g.box(b - t * 1.9, b + t * 1.9, y - t * 1.1, y - t * .7, z + H * .40, z + H * .45, flat('#f0e8d4', .7))
        text(str(no), b, z + H * .425, H * .038, flat('#22262c'), 'BebasNeue-Regular.ttf', y=y - t * 1.15, ext=.001, bev=0, name='text sharp')
    if ang < .3:                                                                               # trolley, cab, spreader
        q = tip(O_ * trolley)
        g.box(q[0] - H * .035, q[0] + H * .035, y - t * .6, y + dp + t * .6, hb - t * 1.9, hb - t * .9, dk)
        c0, c1 = sorted((q[0] - s_ * H * .075, q[0] - s_ * H * .040))
        g.box(c0, c1, y - t, y + t * 1.4, hb - H * .075, hb - t * 1.6, paint('#e8dcc4', .5, .2, .3))
        g.quad(c0 + t * .2, c1 - t * .2, hb - H * .066, hb - H * .042, y - t - .003, emit('#ffd890', 2.2, 2.2) if lit else pane())
        zc = z + H * r.uniform(.18, .36)
        for d in (-1, 1):
            g.tube([(q[0] + d * H * .02, y + dp / 2, hb - t * 1.5), (q[0] + d * H * .045, y + dp / 2, zc + H * .012)], t * .10, I, 3)
        g.box(q[0] - H * .062, q[0] + H * .062, y + dp * .3, y + dp * .7, zc, zc + H * .012, paint('#e0b040', .6, .3, .4))
        if load:
            cc = r.choice(BOXES)
            g.box(q[0] - H * .068, q[0] + H * .068, y + dp * .25, y + dp * .75, zc - H * .034, zc - .002, corrugated(cc, H * .005, .3))
    lamps = [(ap[0], ap[1] + t * 1.4), tip(O_, t * 1.6), (a - s_ * B_ * .95, hb + H * .10)]
    for i, (u, v) in enumerate(lamps):
        signal(g, u, y - t, v, max(.012, t * .44), glow=red, rad=H * .075, K=K, name=f'{name}_{i}' if name else None, period=3., duty=.6, phase=i * .33)
    if lit:
        q = [tip(O_ * v, -t * 1.2) for v in ((.15, .72) if ang < .3 else ())] + [(a + s_ * P * .5, hb - t * 1.2)]
        for u, v in q:
            g.box(u - H * .012, u + H * .012, y - t * .9, y - t * .2, v - H * .006, v, emit('#fff2d0', 9 * lit, 3.2))
            halo(u, v - H * .015, H * .10, '#ffe8b8', .38 * min(1.2, lit), y - t * 1.4)


def jib_crane(g, x, r, k, y=0., top=20, z=0., c='#3f7a80', side=1, up=52, load='crate', lit=0., red=.4, K=None, name=None):
    """old quay crane on a portal: cabin that turns, lattice jib at `up` degrees, a load on the hook"""
    H, s_, e = ztop(top, y) - z, side, k / .62
    m, dk, I = paint(c, .6, .35, .5, '#6a4034'), paint(shade(c, -.3), .6, .3, .5), IR()
    t, P, zp = H * .022, H * .20, z + H * .26
    for u in (-1, 1):
        for yy in (y, y + P * .8):
            g.tube([(x + u * P * .62, yy, z), (x + u * P * .40, yy, zp)], t, m, 6)
            g.box(x + u * P * .62 - t * 2.2, x + u * P * .62 + t * 2.2, yy - t, yy + t, z, z + t * 1.4, dk)
        g.tube([(x + u * P * .52, y, z + H * .11), (x - u * P * .40, y, zp)], t * .4, m, 4)
    g.box(x - P * .56, x + P * .56, y - t, y + P * .9, zp, zp + t * 1.6, dk)
    g.lathe([(P * .34, 0), (P * .34, H * .035)], x, y + P * .4, zp + t * 1.6, I, 18)
    zc = zp + t * 1.6 + H * .035
    u0, u1 = sorted((x - s_ * P * .70, x + s_ * P * .36))
    g.box(u0, u1, y + P * .05, y + P * .75, zc, zc + H * .115, m)
    g.slab([(u0 - t, zc + H * .115), (u1 + t, zc + H * .115), (u1 + t, zc + H * .135 + (0 if s_ > 0 else H * .02)), (u0 - t, zc + H * .135 + (0 if s_ < 0 else H * .02))], y, y + P * .8, dk)
    g0 = emit('#ffd890', 2., 2.2) if lit else pane()
    for i in range(3):
        u = x + s_ * P * (.24 - i * .20)
        g.quad(u - P * .07, u + P * .07, zc + H * .05, zc + H * .095, y + P * .05 - .004, g0)
    a, l = math.radians(up), H * .985 - (zc + H * .06 - z)
    l = l / math.sin(a)
    p0 = (x + s_ * P * .30, zc + H * .06)
    p1 = (p0[0] + s_ * l * math.cos(a), p0[1] + l * math.sin(a))
    _lattice(g, p0, p1, H * .040, m, int(l / (H * .055)), .42, (y + P * .30, y + P * .50))
    q = (x - s_ * P * .28, zc + H * .115 + H * .19)                                            # tower at the back that holds the ropes
    for d in (-.10, .10):
        g.tube([(x - s_ * P * (.28 + d * 3), y + P * .4, zc + H * .12), (q[0], y + P * .4, q[1])], t * .55, m, 5)
    for v in (1., .72):
        w = (p0[0] + (p1[0] - p0[0]) * v, p0[1] + (p1[1] - p0[1]) * v)
        g.tube([(q[0], y + P * .4, q[1]), (w[0], y + P * .4, w[1])], t * .16, I, 3)
    g.lathe([(0, -t), (H * .018, -t), (H * .018, t), (0, t)], p1[0], y + P * .4, p1[1], I, 12, 'y')
    zl = z + H * r.uniform(.22, .48)
    g.tube([(p1[0], y + P * .4, p1[1]), (p1[0], y + P * .4, zl)], t * .16, I, 3)
    if load:
        _load(g, p1[0], y + P * .4, zl, e * 1.1, load, r)
    signal(g, p1[0], y + P * .3, p1[1] + H * .025, max(.012, t * .6), glow=red, rad=H * .07, K=K, name=name)
    g.lathe([(P * .14, 0), (P * .14, H * .012)], x - s_ * P * .5, y + P * .02, zc + H * .02, dk, 10, 'y')


def silos(g, x, r, k, y=0., w=150, top=30, n=6, c='#c0b8a4', label='ALDER GRAIN', head=1, lit=.35, red=.4, z=0., ink=None):
    """grain silo: a row of concrete tubes with the gallery on top, the head house at one end (head = -1 or 1), a slanting conveyor"""
    e, W, H = k / .62, w / core.S, ztop(top, y) - z
    m, m2, I = concrete(c, .6, .05), concrete(shade(c, -.12), .6, .05), IR()
    warm, pn = emit('#ffd088', 1.7, 1.9), flat('#2c3a44', .3)
    hw = W * .22
    a, b = (x - W / 2, x + W / 2 - hw) if head > 0 else (x - W / 2 + hw, x + W / 2)
    q = (b - a) / n / 2
    zt = z + H * .66
    for i in range(n):
        u = a + q * (2 * i + 1)
        g.lathe([(q * 1.0, -1.), (q * 1.0, zt - z), (q * .9, zt - z + .02)], u, y + q, z, m, 26)
        for t in (.25, .5, .75):
            g.lathe([(q * 1.012, (zt - z) * t), (q * 1.012, (zt - z) * t + .02 * e)], u, y + q, z, m2, 22)
        if i:
            g.box(u - q - .02 * e, u - q + .02 * e, y + q * .55, y + q, z - 1, zt, m2)
    gz = zt + H * .115
    g.box(a, b, y + q * .4, y + q * 1.6, zt, gz, m2, top=tar())
    g.box(a - .02 * e, b + .02 * e, y + q * .34, y + q * 1.65, gz, gz + .03 * e, m)
    nw = int((b - a) / (.17 * e))
    for i in range(nw):
        u = a + (b - a) * (i + .5) / nw
        g.quad(u - .045 * e, u + .045 * e, zt + H * .04, zt + H * .09, y + q * .4 - .004, warm if r.random() < lit else pn)
    u0, u1 = (b, b + hw) if head > 0 else (a - hw, a)
    g.box(u0, u1, y + .02, y + q * 1.8, z - 1, z + H * .93, m)
    g.box(u0 - .03 * e, u1 + .03 * e, y - .02, y + q * 1.85, z + H * .93, z + H * .95, m2)
    g.box(u0 + hw * .2, u1 - hw * .2, y + q * .3, y + q * 1.4, z + H * .95, z + H * 1.0, m2, top=tar())
    for j in range(int(H * .9 / (.42 * e))):
        for i in range(3):
            if r.random() < .8:
                u, v = u0 + hw * (i + .5) / 3, z + (.25 + j * .42) * e
                g.quad(u - .05 * e, u + .05 * e, v, v + .15 * e, y + .015, warm if r.random() < lit else pn)
    f = 1 if head > 0 else -1                                                                  # conveyor down to the quay
    p0, p1 = (u0 + hw / 2 + f * hw * .4, z + H * .62), (u0 + hw / 2 + f * (hw * .5 + H * .42), z + H * .20)
    _lattice(g, p0, p1, .16 * e, I, 9, .3, (y + q * .4, y + q * .8))
    g.tube([(p1[0], y + q * .6, p1[1]), (p1[0], y + q * .6, z - 1)], .035 * e, I, 6)
    for i in range(int(H * .62 / (.09 * e))):                                                 # ladder
        g.box(a + q - .05 * e, a + q + .05 * e, y - .05 * e, y - .035 * e, z + i * .09 * e, z + i * .09 * e + .012 * e, I)
    if label:
        text(label, (a + b) / 2, z + H * .50, min(H * .12, .34 * e), flat(ink or shade(c, .55 if post.rgbf(c).mean() < .6 else -.62), .95), 'BebasNeue-Regular.ttf', y=y - .012 * e, ext=.001, bev=0, name='text sharp noink', width=min((b - a) * .9, H * .085 * len(label)))
    signal(g, (u0 + u1) / 2, y + q, z + H * 1.02, .028 * e, glow=red, rad=.28 * e)


def port_shed(g, x, r, k, y=0., w=220, top=92, c='#7a8a8c', label='PIER 9', doors=None, lit=.5, z=0., roof='#5c666c', trim='#e0b040', power=0):
    """long goods shed on a quay: ribbed walls, sliding doors (lit = share that stands open to a lit hall), lamps, roof vents"""
    e, W, h = k / .62, w / core.S, ztop(top, y + .8 * k / .62)
    a, b, he = x - W / 2, x + W / 2, z + (h - z) * .66
    m, rf, I = corrugated(c, .05 * e, .5, .6), corrugated(roof, .07 * e, .45, .5), IR()
    n = doors or max(2, int(W / (1.1 * e)))
    hot = roomwall('#e0a860', '#ffc878', 2.0, z, he)
    g.box(a, b, y, y + .16, z - .6, z + .10 * e, concrete('#8a8a84', .6, 0))
    dw, dh, holes = min(.40 * e, W / n * .36), (he - z) * .74, []
    st_ = []
    for i in range(n):
        u = a + W * (i + .5) / n
        o = r.random() < lit
        st_.append((u, o))
        if o:
            holes.append((u - dw, u + dw, z + .02, z + dh))
    g.holes(a, b, z, he, holes, y, y + .1 * e, m)
    for i, (u, o) in enumerate(st_):
        if o:
            g.quad(u - dw, u + dw, z, z + dh, y + .34 * e, hot)
            for _ in range(3):
                v, q = u + r.uniform(-.7, .7) * dw, r.uniform(.07, .13) * e
                g.box(v - q, v + q, y + .12 * e, y + .26 * e, z, z + r.uniform(.12, .30) * e, flat(shade(r.choice(BOXES), -.2)))
            g.box(u + dw, u + dw * 1.9, y - .04 * e, y - .005, z, z + dh, paint(shade(c, -.25), .6, .4, .6))
        else:
            g.box(u - dw, u + dw, y - .04 * e, y - .005, z, z + dh, paint(shade(c, -.25 if i % 2 else .12), .6, .4, .6))
            g.box(u - .008 * e, u + .008 * e, y - .046 * e, y - .035 * e, z, z + dh, I)
        g.box(u - dw * 1.15, u + dw * 2.0, y - .07 * e, y - .01, z + dh, z + dh + .035 * e, I)
        text(str(i + 1), u, z + dh + .12 * e, .13 * e, flat(trim, .7), 'BebasNeue-Regular.ttf', y=y - .012 * e, ext=.001, bev=0, name='text sharp') if n < 10 else None
        if lit:
            v = u - dw * 1.4
            g.tube([(v, y, he - .10 * e), (v, y - .12 * e, he - .07 * e)], .008 * e, I, 4)
            g.lathe([(.05 * e, 0), (.02 * e, .035 * e)], v, y - .13 * e, he - .11 * e, I, 10)
            g.ball(v, y - .13 * e, he - .115 * e, .024 * e, emit('#ffc878', 7, 3), 8)
            halo(v, he - .14 * e, .34 * e, '#ffb860', .34, y - .2 * e)
    g.prism([(y - .08 * e, he), (y + 1.68 * e, he), (y + .8 * e, h)], a - .04 * e, b + .04 * e, rf)
    g.box(a - .04 * e, b + .04 * e, y - .10 * e, y - .05 * e, he - .05 * e, he + .01 * e, I)
    for i in range(int(W / (.95 * e))):
        u = a + (i + .5) * .95 * e
        g.lathe([(.05 * e, 0), (.05 * e, .10 * e), (.09 * e, .11 * e), (.02 * e, .18 * e), (0, .18 * e)], u, y + .75 * e, h - .05 * e, I, 10)
    if label:
        q = .075 * e * len(label)
        g.box(x - q - .08 * e, x + q + .08 * e, y - .14 * e, y - .11 * e, he + .02 * e, he + .40 * e, paint('#2c3a44', .6, .2, .4))
        for u in (-q, q):
            g.tube([(x + u, y - .10 * e, he - .02 * e), (x + u, y + .2 * e, he + .3 * e)], .012 * e, I, 4)
        text(label, x, he + .21 * e, .22 * e, emit('#ffe0a0', 2., 2.2) if lit else flat('#f0e4c8'), 'BebasNeue-Regular.ttf', y=y - .15 * e, ext=.002, bev=0, name='text sharp', width=q * 1.86)
    if power:
        light('AREA', (x, y - .6 * e, he), power, '#ffc070', W * .8, (math.radians(35), 0, 0), .3)


def oil_tanks(g, x, r, k, y=0., w=140, top=96, n=3, c='#d8d4c4', z=0., label=None, red=.35):
    """round storage tanks with a spiral stair and a railing, pipes between them"""
    e, W, I = k / .62, w / core.S, IR()
    for i in range(n):
        q = W / n * r.uniform(.40, .47)
        u, h = x - W / 2 + W * (i + .5) / n, (ztop(top, y) - z) * r.uniform(.78, 1.)
        g.lathe([(q, -.4), (q, h), (q * .96, h + .02 * e), (0, h + q * .16)], u, y + q, z, paint(shade(c, r.uniform(-.12, .05)), .6, .35, .6), 34)
        for t in (.33, .66):
            g.lathe([(q * 1.006, h * t), (q * 1.006, h * t + .012 * e)], u, y + q, z, I, 30)
        N = 26
        S_ = [(u + q * 1.03 * math.cos(math.pi * (1.95 - .9 * j / N)), y + q + q * 1.03 * math.sin(math.pi * (1.95 - .9 * j / N)), z + h * j / N) for j in range(N + 1)]
        g.tube(S_, .014 * e, I, 4)
        g.tube([(a, b - .01, d + .09 * e) for a, b, d in S_], .007 * e, I, 3)
        for j in range(0, N + 1, 2):
            a, b, d = S_[j]
            g.tube([(a, b - .01, d), (a, b - .01, d + .09 * e)], .005 * e, I, 3)
        g.lathe([(q * .98, h + .09 * e), (q * .98, h + .10 * e)], u, y + q, z, I, 30)
        for j in range(18):
            t = math.pi * (1 + j / 17)
            g.tube([(u + q * .98 * math.cos(t), y + q + q * .98 * math.sin(t), z + h), (u + q * .98 * math.cos(t), y + q + q * .98 * math.sin(t), z + h + .10 * e)], .005 * e, I, 3)
        if i == 0 and label:
            text(label, u, z + h * .5, h * .24, flat('#4a5a60', .9), 'BebasNeue-Regular.ttf', y=y - .02, ext=.001, bev=0, name='text sharp', width=q * 1.2)
        if i % 2 == 0:
            signal(g, u, y + q, z + h + q * .16 + .03 * e, .022 * e, glow=red, rad=.2 * e)
    for v in (.05, .11):
        g.tube([(x - W / 2, y - .05 * e, z + v * e), (x + W / 2, y - .05 * e, z + v * e)], .020 * e, paint('#a86a3a' if v < .1 else '#8a9298', .5, .4), 6)


def floodmast(g, x, r, k, y=0., top=20, z=0., lit=1., n=6, color='#f4ffe4', cone=.12, glow=.6, red=0., power=0):
    """tall lattice mast with a battery of floodlights and the haze that hangs round them; cone = the light in the
    air below, power = watts of a real lamp that floods the quay in front of it (500 to 1500 at k .62, 0 = it only shows)"""
    e, H, I = k / .62, ztop(top, y) - z, IR()
    w = max(.05 * e, H * .022)
    for u in (-1, 1):
        for d in (0, 1.6):
            g.tube([(x + u * w * 1.5, y + d * w, z), (x + u * w * .7, y + d * w, z + H * .96)], w * .16, I, 4)
    N = int(H / (w * 3.2))
    for i in range(N):
        q0, q1 = w * (1.5 - .8 * i / N), w * (1.5 - .8 * (i + 1) / N)
        z0, z1, s_ = z + H * .96 * i / N, z + H * .96 * (i + 1) / N, 1 if i % 2 else -1
        g.tube([(x + s_ * q0, y, z0), (x - s_ * q1, y, z1)], w * .09, I, 3)
        g.tube([(x - q0, y, z0), (x + q0, y, z0)], w * .08, I, 3)
    W, zt = .13 * e * n / 2, z + H * .95
    g.box(x - W, x + W, y - .06 * e, y + .06 * e, zt - .02 * e, zt, I)
    g.box(x - W, x + W, y - .02 * e, y + .02 * e, zt + .13 * e, zt + .15 * e, I)
    for i in range(n):
        u = x - W + 2 * W * (i + .5) / n
        for v in ((.05, .19) if n > 4 else (.08,)):
            g.box(u - .045 * e, u + .045 * e, y - .05 * e, y + .03 * e, zt + (v - .045) * e, zt + (v + .045) * e, I)
            g.quad(u - .036 * e, u + .036 * e, zt + (v - .036) * e, zt + (v + .036) * e, y - .055 * e, emit(color, 9 * lit, 3.4) if lit else pane())
    if lit:
        halo(x, zt + .1 * e, 1.05 * e, color, glow * min(1., lit), y - .3 * e, 2.0)
        halo(x, zt + .1 * e, .42 * e, color, .8 * min(1., lit), y - .32 * e, 1.3)
        if cone:
            _cone(x, y - .28 * e, zt + .1 * e, H * .95, H * .34, color, cone * lit)
    if red:
        signal(g, x, y, zt + .32 * e, .026 * e, glow=red, rad=.24 * e)
    if power:
        o = light('SPOT', (x, y - .5 * e, zt), power, color, .25, spot=118)
        aim(o, (x, y - 1.3 * e, z))


@art2d.cached
def _fan(color):
    from PIL import Image
    n = 200
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / (n - 1)
    q = np.abs(xx * 2 - 1) / (.06 + .92 * yy)
    a = np.clip(1 - q, 0, 1) ** .7 * np.clip(1 - yy, 0, 1) ** 1.1
    c = np.ones((n, n, 4), np.float32)
    c[..., :3], c[..., 3] = post.rgbf(color), a
    return Image.fromarray((c * 255 + .5).astype(np.uint8))


def _cone(x, y, z, h, w, color, a):
    me = bpy.data.meshes.new('cone')
    me.from_pydata([(x - w, y, z - h), (x + w, y, z - h), (x + w, y, z), (x - w, y, z)], [], [(0, 1, 2, 3)])
    geo._uv(me, False)
    me.materials.append(_soft(_fan(color), a))
    o = bpy.data.objects.new('cone noink flat', me)
    link(o)
    o.visible_diffuse = o.visible_glossy = False
    return o


def quay_lamps(g, x, r, k, y=0., w=400, n=5, kind='sodium', lit=1., h=1.5, z=0., glow=.7, color=None, mirror=0., edge=7.4):
    """row of lamps along a far quay. kind: sodium (tall, bent arm, orange), globe (cast iron, white ball), hook (gooseneck). lit 0 = day.
    mirror = length in metres of the light streak in the water below each, edge = depth of the quay wall where the water begins"""
    e, W, I = k / .62, w / core.S, IR()
    c = color or dict(sodium='#ff9a3c', globe='#ffe9b8', hook='#ffc070')[kind]
    for i in range(n):
        u, s_ = x - W / 2 + W * (i + .5) / n, 1 if i % 2 else -1
        H = h * e
        if kind == 'globe':
            m = paint('#2f5a58', .5, .2, .3)
            g.lathe([(.06 * e, 0), (.05 * e, .05 * e), (.022 * e, .16 * e), (.016 * e, H * .9), (.03 * e, H * .92), (.03 * e, H * .94)], u, y, z, m, 10)
            L_ = [(u, H * 1.0 + z)]
            g.ball(u, y, z + H * 1.0, .055 * e, emit(c, 6 * lit, 3) if lit else flat('#f8f4e4', .3), 12)
            g.box(u - .11 * e, u + .11 * e, y - .006 * e, y + .006 * e, z + H * .74, z + H * .755, m)
        else:
            g.tube([(u, y, z), (u, y, z + H * .92), (u + s_ * .06 * e, y, z + H * .985), (u + s_ * .20 * e, y, z + H)], .013 * e, I, 5)
            v = u + s_ * .24 * e
            g.box(v - .07 * e, v + .07 * e, y - .03 * e, y + .03 * e, z + H * .985, z + H * 1.012, I)
            g.box(v - .055 * e, v + .055 * e, y - .034 * e, y + .02 * e, z + H * .965, z + H * .987, emit(c, 9 * lit, 3.2) if lit else flat('#f0e8d8', .4))
            L_ = [(v, z + H * .97)]
        if lit:
            for a, b in L_:
                halo(a, b, .62 * e, c, glow * min(1., lit), y - .1 * e, 1.9)
                halo(a, b, .20 * e, hexmix(c, '#ffffff', .35), min(1., glow * 1.2) * min(1., lit), y - .11 * e, 1.2)
                streak(a, y - .02 * e, z, .9 * e, .12 * e, c, .5 * lit)
                if mirror:
                    streak(a, edge - .05, WL, mirror, .15 * e, c, .62 * lit)


@art2d.cached
def _stripe(color):
    from PIL import Image
    h, w = 160, 48
    rng = np.random.default_rng(3)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = yy / (h - 1)
    j = np.repeat(rng.random(h // 4 + 1), 4)[:h]
    j = np.convolve(np.pad(j, 2, 'edge'), np.ones(5) / 5, 'valid')
    q = np.abs(xx / (w - 1) * 2 - 1 + (j[:, None] - .5) * .5) / (.42 + .5 * j[:, None])
    a = np.clip(1 - q, 0, 1) ** 1.1 * (1 - v) ** 1.2 * (.35 + .75 * j[:, None])
    c = np.ones((h, w, 4), np.float32)
    c[..., :3], c[..., 3] = post.rgbf(color), np.clip(a, 0, 1)
    return Image.fromarray((c * 255 + .5).astype(np.uint8))


def streak(x, y, z, l, w, color='#ff9a3c', a=.5):
    """reflection of a lamp on wet ground or water: starts at depth y (metres) and runs l metres down the picture, w wide"""
    me = bpy.data.meshes.new('streak')
    me.from_pydata([(x - w, y - l, z + .004), (x + w, y - l, z + .004), (x + w, y, z + .004), (x - w, y, z + .004)], [], [(0, 1, 2, 3)])
    geo._uv(me, False)
    uv = me.uv_layers[0].data if me.uv_layers else None
    if uv:
        for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
            uv[i].uv = q
    me.materials.append(_soft(_stripe(color), a))
    o = bpy.data.objects.new('streak noink flat', me)
    link(o)
    o.visible_diffuse = o.visible_glossy = False
    return o


def harbour_tower(g, x, r, k, y=0., top=26, z=0., c='#d0ccc0', lit=1., red=.45, label=None, K=None, name=None):
    """harbour control: slim concrete shaft, a crown of slanted glass, radar bar and mast"""
    e, H, I = k / .62, ztop(top, y) - z, IR()
    q, m = H * .055, concrete(c, .5, .05)
    zt = z + H * .66
    g.lathe([(q * 1.5, -.3), (q * 1.1, H * .06), (q, H * .12), (q * .9, H * .60), (q * 1.7, H * .67)], x, y + q, z, m, 24)
    g.lathe([(q * 1.7, H * .67), (q * 1.8, H * .69), (q * 1.8, H * .70)], x, y + q, z, paint('#c04a38', .5, .2, .4), 24)
    g.lathe([(q * 1.62, H * .70), (q * 2.05, H * .775)], x, y + q, z, emit('#ffe2a8', 1.7 * lit, 2.2) if lit else pane(), 24)
    for i in range(13):
        t = math.pi * (1 + i / 12)
        g.tube([(x + q * 1.64 * math.cos(t), y + q + q * 1.64 * math.sin(t), z + H * .70), (x + q * 2.07 * math.cos(t), y + q + q * 2.07 * math.sin(t), z + H * .775)], q * .045, I, 4)
    g.lathe([(q * 2.2, H * .775), (q * 2.2, H * .79), (q * .6, H * .81), (q * .6, H * .84), (0, H * .84)], x, y + q, z, m, 24)
    g.box(x - q * 1.1, x + q * 1.1, y + q - .02, y + q + .02, z + H * .858, z + H * .872, flat('#e8dcc0', .5))
    g.tube([(x, y + q, z + H * .84), (x, y + q, z + H * .86)], q * .12, I, 5)
    g.tube([(x + q * .4, y + q, z + H * .84), (x + q * .4, y + q, z + H)], q * .08, I, 5)
    for v in (.92, .96):
        g.tube([(x + q * .0, y + q, z + H * v), (x + q * .8, y + q, z + H * v)], q * .05, I, 4)
    signal(g, x + q * .4, y + q, z + H * 1.005, max(.014, q * .16), glow=red, rad=q * 2.2, K=K, name=name)
    for i in range(6):
        g.box(x - q * .12, x + q * .12, y - .01 * e + q * .02, y + .03, z + H * (.15 + i * .07), z + H * (.18 + i * .07), flat('#2c3a44', .3))
    if label:
        text(label, x, z + H * .06, H * .035, flat('#3a4850'), 'BebasNeue-Regular.ttf', y=y - q * .55, ext=.001, bev=0, name='text sharp')


def viaduct(g, x, r, k, y=0., w=1624, deck=140, span=62, c='#8a5a4c', foot=WL, h=.34, lamps=0, train=0., wet=0.):
    """old railway viaduct: brick arches in the water, stone parapet at line `deck`, signal lamps. train = length in units of a train on it"""
    e, W, L = k / .62, w / core.S, span / core.S
    zt, m, tr, I = ztop(deck, y), brick(c, shade(c, -.25), w=.16 * e, h=.06 * e, grime=.6), stone('#a89a84', grime=.6), IR()
    n = int(W / L)
    a, dp = x - n * L / 2, .8 * e
    q = L * .40
    zs = max(foot + .05, zt - h * e - q * .82)
    N = 9
    for i in range(n):
        u = a + (i + .5) * L
        P_ = [(u - L / 2, foot - .4), (u - q, foot - .4), (u - q, zs)] + [(u + q * math.cos(math.pi * (1 - j / N)), zs + q * .82 * math.sin(math.pi * j / N)) for j in range(1, N)] + [(u + q, zs), (u + q, foot - .4), (u + L / 2, foot - .4), (u + L / 2, zt), (u - L / 2, zt)]
        g.slab(P_, y, y + dp, m)
        for j in range(N):
            t0, t1 = math.pi * j / N, math.pi * (j + 1) / N
            p = [(u + q * f * math.cos(t), zs + q * .82 * f * math.sin(t)) for t, f in ((t0, 1.), (t0, 1.12), (t1, 1.12), (t1, 1.))]
            g.slab(p, y - .025 * e, y + .01, tr)
        g.box(u - L / 2 - L * .06, u - L / 2 + L * .06, y - .06 * e, y + .02, foot - .4, zt - .10 * e, m)
        g.box(u - L / 2 - L * .08, u - L / 2 + L * .08, y - .09 * e, y + .02, zs - .04 * e, zs + .01 * e, tr)
        if lamps and i % lamps == 0:
            v = u - L / 2
            g.tube([(v, y, zt), (v, y, zt + .5 * e)], .012 * e, I, 4)
            signal(g, v, y - .02, zt + .53 * e, .030 * e, r.choice(['#ff4030', '#58ff90']), glow=.4, rad=.24 * e)
    g.box(a, a + n * L, y - .05 * e, y + dp, zt - .06 * e, zt, tr)
    g.box(a, a + n * L, y - .02 * e, y + .05 * e, zt, zt + .10 * e, m)
    g.box(a, a + n * L, y - .04 * e, y + .07 * e, zt + .10 * e, zt + .13 * e, tr)
    if train:
        T, u = train / core.S, x - train / core.S / 2
        nc = max(2, int(T / (1.1 * e)))
        for i in range(nc):
            a0, b0 = u + T * i / nc + .02 * e, u + T * (i + 1) / nc - .02 * e
            g.box(a0, b0, y + .2 * e, y + .55 * e, zt + .10 * e, zt + .46 * e, paint('#b84a3a', .5, .2, .4))
            g.box(a0 - .01, b0 + .01, y + .18 * e, y + .57 * e, zt + .46 * e, zt + .50 * e, paint('#5a5650', .6))
            for j in range(6):
                v = a0 + (b0 - a0) * (j + .5) / 6
                g.quad(v - .055 * e, v + .055 * e, zt + .26 * e, zt + .40 * e, y + .195 * e, emit('#ffe0a0', 1.8, 2.))


def headquarters(g, x, r, k, y=0., w=64, top=10, c='#4a5a68', lit=.45, logo=True, z=-3., glow=.35):
    """tower of the Greyline company: a dark slab of glass with lit offices and a pale triangle on its crown"""
    e, W, h = k / .62, w / core.S, ztop(top, y)
    a, b, d = x - W / 2, x + W / 2, W * .7
    m, dk = paint(c, .4, .05, .2), paint(shade(c, -.4), .4, .05, .2)
    g.box(a, b, y, y + d, z, h, m)
    nx, nz = max(4, int(W / (.13 * e))), max(4, int((h - max(z, -.4)) / (.17 * e)))
    M = [emit('#ffe0a8', 1.3, 1.5), emit('#e8f4ff', 1.1, 1.3)]
    gl = flat('#26343e', .2, .6)
    for j in range(nz):
        v = h - (.34 + j * .17) * e
        on = r.random() < .16                                                              # whole floors where the cleaners are
        for i in range(nx):
            u = a + W * (i + .5) / nx
            g.quad(u - W / nx * .38, u + W / nx * .38, v, v + .115 * e, y - .004, r.choice(M) if on or r.random() < lit * .6 else gl)
    for i in range(nx + 1):
        u = a + W * i / nx
        g.box(u - .006 * e, u + .006 * e, y - .014 * e, y, z, h, dk)
    g.box(a - .02 * e, b + .02 * e, y - .02 * e, y + d, h, h + .40 * e, dk)
    if logo:
        q, zc = min(W * .30, .30 * e), h + .20 * e
        p = lambda f: [(x - q * f, zc - q * .52 * f), (x + q * f, zc - q * .52 * f), (x, zc + q * .62 * f)]
        g.slab(p(1.), y - .05 * e, y - .03 * e, emit('#dfe8ee', 2.4, 2.4))
        g.slab(p(.50), y - .06 * e, y - .051 * e, dk)
        halo(x, zc, q * 2.4, '#cfe0ea', glow, y - .1 * e)
    g.tube([(x + W * .3, y + d / 2, h + .4 * e), (x + W * .3, y + d / 2, h + 1.0 * e)], .012 * e, IR(), 4)
    signal(g, x + W * .3, y + d / 2, h + 1.02 * e, .026 * e, glow=.4, rad=.22 * e)


def shorelights(g, x, r, k, y=0., w=400, top=112, n=60, ground='#1c2c34', cols=('#ffc070', '#ffd8a0', '#fff0d0', '#9fd8ff'), foot=0., mirror=.6, rise=.6):
    """a far shore at night: a low dark ridge with a chain of small lights and their reflections in the water"""
    e, W, H = k / .62, w / core.S, ztop(top, y) - foot
    p0 = r.uniform(0, 6)
    f = lambda q: H * max(0., 1 - abs(q) ** 4) * (.62 + .22 * math.sin(q * 4 + p0) + .16 * math.sin(q * 11 + p0 * 2))
    P_ = [(x + W / 2 * (1 - i / 20), foot + max(.01, f(1 - i / 10))) for i in range(21)]
    g.slab([(x - W / 2, foot - .6), (x + W / 2, foot - .6), *P_], y, y + .2, flat(ground, .95))
    for i in range(n):
        q = r.uniform(-.97, .97)
        c, s_ = r.choice(cols), r.uniform(.009, .018) * e
        zz = foot + f(q) * r.random() ** 1.4 * .9 * rise + .012 * e
        g.quad(x + q * W / 2 - s_, x + q * W / 2 + s_, zz - s_, zz + s_, y - .01, emit(c, 5, r.uniform(1.6, 3.)))
        if mirror and i % 3 == 0:
            streak(x + q * W / 2, y - .05, foot + WL * .98, mirror * r.uniform(.5, 1.), s_ * 2.2, c, .5)


# ================================================================================================= sheets
def _heaven(K, mod, y1=200., x0=0., den=1.5):
    """the painted sky of a district as a picture far behind the set (sheets have no layers behind them)"""
    a = np.clip(mod.sky(1024, -40, y1, den)[..., :3], .004, .985)
    a = np.concatenate([a, a], 1)[:, int(x0 * den):int((x0 + K.W + 40) * den)]
    L, want = dict(post.LOOK, **K.look), np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4).astype(np.float32)
    q = want.copy()
    for _ in range(26):
        v = post.tone(q, L)
        q = np.clip(q + (want - np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)) * .8, 0, 6)
    h, w = q.shape[:2]
    im = bpy.data.images.new('heaven', w, h, float_buffer=True)
    im.colorspace_settings.name = 'Non-Color'
    im.pixels.foreach_set(np.concatenate([q[::-1], np.ones((h, w, 1), np.float32)], -1).ravel())
    im.pack()
    s = Sh('heaven')
    t = s.n('ShaderNodeTexImage', interpolation='Linear', extension='EXTEND')
    t.image = im
    s.t.links.new(s.n('ShaderNodeUVMap').outputs[0], t.inputs[0])
    em = s.n('ShaderNodeEmission', {'Color': t.outputs[0], 'Strength': 1.})
    s.t.links.new(em.outputs[0], s.out.inputs[0])
    s.m.cycles.emission_sampling = 'NONE'
    me, d = bpy.data.meshes.new('heaven'), 40.
    me.from_pydata([(X(-20), d, Z(y1, d)), (X(K.W + 20), d, Z(y1, d)), (X(K.W + 20), d, Z(-40, d)), (X(-20), d, Z(-40, d))], [], [(0, 1, 2, 3)])
    geo._uv(me, False)
    me.materials.append(s.m)
    o = bpy.data.objects.new('heaven noink flat', me)
    link(o)
    o.visible_diffuse = False


def _bank(K, line, k, deep=1.5, **o):
    """quay across the whole sheet with its edge at screen line `line`; returns the depth of the edge"""
    g, d = G('quay'), D(line, 0)
    quay(g, X(K.W / 2), K.rng, k, y=d, w=K.W + 200, deep=deep, **o)
    g.build()
    return d


def sheet_canal(K):
    """the canal front, all kinds of gables, larger than in the game (k .8): a sofa on its way up, a house that is sold, barrows, a barge"""
    _heaven(K, K.dist, x0=60)
    sea(K, 126, near=380, c='#127688', far='#4a98a0', deep='#0a4a5c', spark='#dff6ea', dash=.4, mirror=.42, wave=.8)
    d = _bank(K, 306, .8)
    st = Strip(K, 3, .8)
    H = [(34, 66, 96, 'bell', '#e2a84e', dict(shop='CHEESE')), (100, 62, 116, 'step', '#c8705a', dict(hoist='piano', shop=False)), (172, 80, 132, 'eaves', '#ecdcb4', dict(shop='BICYCLES')),
         (240, 54, 88, 'neck', '#8fae88', dict(hoist='sofa', shop=False)), (352, 62, 122, 'spout', '#d9785e', dict(shop='PICKLES')), (416, 62, 100, 'flat', '#7fa8a6', dict(shop=False)),
         (482, 68, 110, 'plain', '#dcb09a', dict(banner='FUTURE HOME OF|CANAL COURT', shop=False, hoist=False)), (546, 58, 92, 'step', '#e8c48c', dict(shop='CLOCKS')), (610, 68, 126, 'eaves', '#b9574a', dict(shop=False))]
    for x, w, top, kind, c, o in H:
        st.at(x, gable_house, w=w, top=top, kind=kind, c=c, y=d + 1.3, **o)
    st.at(296, dome_church, w=150, top=70, y=d + 6, k=.7)
    st.at(296, elm, y=d + 1.1, h=2.2, w=1.25, bench=True)
    st.at(196, barrows, w=130, n=3, y=d + .6)
    st.at(420, crowd, w=300, n=6, y=d + .4)
    st.at(560, parasols, w=100, n=2, y=d + .55)
    st.at(330, washing, w=62, top=176, y=d + 1.1)
    st.at(320, quay_lamps, w=640, n=4, kind='globe', lit=0., y=d + .2, h=1.9)
    st.at(150, workboat, w=170, kind='barge', y=d - 1.3)
    st.at(330, sailboat, w=52, sails=False, y=d - 1.2)
    st.at(470, workboat, w=110, kind='trawler', y=d - 1.7, label='TWO SISTERS')
    st.at(596, masts, w=80, n=2, y=d - 1.2, k=.7)
    st.build()


def sheet_market(K):
    """market hall, clock tower and a warehouse of ship chandlers on the canal"""
    _heaven(K, K.dist, x0=120)
    sea(K, 126, near=380, c='#127688', far='#4a98a0', deep='#0a4a5c', spark='#dff6ea', dash=.4, mirror=.42, wave=.8)
    d = _bank(K, 300, .72)
    st = Strip(K, 8, .72)
    st.at(178, market_hall, w=290, top=126, y=d + 1.3)
    st.at(358, clock_tower, w=46, top=60, y=d + 1.4)
    st.at(470, hoist_house, w=150, top=116, y=d + 1.3, label='BELL & SONS CHANDLERS', c='#b0604a')
    st.at(594, hoist_house, w=78, top=132, y=d + 1.3, roof='gable', c='#c08a62', lit=.2)
    st.at(110, barrows, w=180, n=4, y=d + .55)
    st.at(268, parasols, w=100, n=3, y=d + .5)
    st.at(440, crowd, w=280, n=7, y=d + .3)
    st.at(410, elm, y=d + 1.0, h=1.9)
    st.at(330, workboat, w=190, kind='ferry', y=d - 4.7, label='CANAL FERRY 25c')
    st.at(470, masts, w=170, n=4, y=d - 1.2)
    st.at(520, gulls, w=240, top=40, n=7, y=d + 2, size=1.6)
    st.build()


def sheet_bay(K):
    """open water by day: far shore, ironworks, iron bridge, lighthouse on its mole, ALDER STAR, sails (rooms that look out to sea)"""
    _heaven(K, K.dist, x0=250)
    sea(K, 118, near=380, c='#0f7a84', far='#6fbcba', deep='#0a5560', spark='#e6f7e2', shine=2.2, sx=330, sw=4., dash=.5, mirror=.30)
    st = Strip(K, 4, .5)
    st.at(110, hillside, w=330, top=78, y=10.4, k=.4)
    st.at(96, ironworks, w=190, top=24, y=9.6, k=.46)
    st.at(500, arch_bridge, top=70, deck=102, span=120, n=3, y=9.2, k=.44)
    st.at(300, coaster, w=60, top=100, y=10.8, k=.2)
    st.at(330, freighter, w=250, y=5.6)
    st.at(560, breakwater, w=230, y=1.2, k=.8, beacon='#ff5040')
    st.at(500, lighthouse, top=60, y=1.6, k=.8)
    for u, w, y in ((60, 40, .5), (182, 26, 4.4), (420, 22, 6.6), (268, 54, -5.6), (610, 30, 5.4), (30, 18, 7.6)):
        st.at(u, sailboat, w=w, y=y)
    st.at(396, buoy, y=-2.6, k=.9)
    st.at(110, workboat, w=150, kind='ferry', y=-8.6, k=.8)
    st.at(470, workboat, w=150, kind='trawler', y=-11., k=.8, label="LOU'S LUCK", flip=True)
    st.at(330, gulls, w=420, top=40, n=9, y=1, size=1.5, drop=120)
    st.build()


def sheet_storm(K):
    """the container port in the storm: cranes, stacks, shed, silo, tanks, viaduct with the evening train, sodium lamps"""
    _heaven(K, K.dist, x0=100)
    sea(K, 118, near=380, c='#23505a', far='#6c8a88', deep='#0c2c34', spark='#b8d0c4', foam=.6, wave=1.6, dash=.3, mirror=.46)
    st = Strip(K, 5, .5)
    for x, w, top, kind in ((470, 40, 40, 'step'), (512, 34, 28, 'slab'), (590, 46, 48, 'glass'), (626, 40, 34, 'step')):
        st.at(x, tower, w=w, top=top, kind=kind, y=11.6)
    st.at(552, headquarters, w=42, top=14, y=11.2, k=.42)
    st.at(320, viaduct, w=760, deck=112, span=44, y=9.6, k=.42, lamps=3, train=170)
    st.at(430, lighthouse, top=52, y=7.4, k=.5, beam=.9, power=5.)
    st.at(440, breakwater, w=180, y=7.0, k=.5, spray=1.1, beacon='#50ff90')
    d = _bank(K, 296, .78, 1.9, wall='#5c6664', deck='#66706e', cope='#7c8886', weed='#2c4a3e')
    st.at(52, containers, w=150, rows=6, y=d + 1.4, k=.78)
    st.at(214, gantry, top=22, y=d + 1.3, k=.78, no=2, label='RIVERLINE')
    st.at(356, silos, w=150, top=84, y=d + 5, k=.62, head=-1)
    st.at(500, oil_tanks, w=130, top=190, n=2, y=d + 3.4, k=.62)
    st.at(470, port_shed, w=230, top=208, y=d + 1.4, k=.78, label='PIER 9', doors=4)
    st.at(604, jib_crane, top=96, y=d + .9, k=.78, side=-1, lit=1.)
    st.at(560, harbour_tower, top=70, y=d + 4.6, k=.62)
    st.at(330, quay_lamps, w=700, n=5, y=d + .55, k=.78, mirror=4., edge=d)
    st.at(330, workboat, w=132, kind='tug', y=d - 1.6, k=.78, lit=1., label='BIG LOU')
    st.at(520, workboat, w=110, kind='trawler', y=d - 2., k=.78, lit=1., flip=True, label='ROSALIND')
    st.at(120, buoy, y=d - 2.6, k=.9, c='#b8443a', lamp='#ff5040', lean=.3)
    st.build()


def sheet_night(K):
    """the port at night: a lit ship under the cranes, floodlight masts, lights of the other shore, the beam of the lighthouse"""
    _heaven(K, K.dist, x0=190)
    sea(K, 118, near=380, c='#0c2f36', far='#2f625c', deep='#041418', spark='#7fb8a4', wave=.9, dash=.3, mirror=.55, shine=1.5, sx=262, sw=2.2, glint='#dcfff0')
    st = Strip(K, 7, .5)
    st.at(320, shorelights, w=700, top=107, n=90, y=11.4, mirror=2.4)
    st.at(214, lighthouse, top=50, y=8.2, k=.5, beam=.9, power=6.)
    st.at(232, breakwater, w=130, y=7.9, k=.5, beacon='#50ff90')
    st.at(480, container_ship, w=250, y=7.2, k=.5, lit=.9, flip=True)
    d = _bank(K, 290, .74, 1.9, wall='#3a4a4a', deck='#46565a', cope='#5c6e6c', weed='#1a3029')
    st.at(110, gantry, top=6, y=d + 1.4, k=.74, c='#3f8078', no=9, label='BELLWETHER')
    st.at(330, floodmast, top=66, y=d + 1.6, k=.8, power=900)
    st.at(420, containers, w=240, rows=6, y=d + 1.5, k=.74)
    st.at(640, floodmast, top=80, y=d + 1.3, k=.8, n=4, power=700)
    st.at(580, port_shed, w=130, top=216, y=d + 1.4, k=.74, label='PIER 11', lit=.7, doors=3)
    st.at(320, quay_lamps, w=660, n=4, y=d + .5, k=.74, mirror=4., edge=d)
    st.at(250, freighter, w=330, y=d - 1.9, k=.74, lit=.8)
    st.at(560, workboat, w=120, kind='tug', y=d - 2.2, k=.74, lit=1.)
    st.build()


def sheet_zoo(K):
    """every builder once: the bay of Bellwether with three shores one behind the other"""
    _heaven(K, K.dist, x0=250, y1=120)
    sea(K, 60, near=380, c='#0f7a84', far='#6fbcba', deep='#0a5560', spark='#e6f7e2', dash=.45, mirror=.32)
    st = Strip(K, 12, .4)
    far_, mid_ = D(74, 0), D(186, 0)
    st.at(70, hillside, w=250, top=36, y=far_ + .5, k=.32)
    st.at(214, ironworks, w=130, top=2, y=far_, k=.34)
    st.at(330, viaduct, w=150, deck=60, span=24, y=far_, k=.3, train=70)
    st.at(436, headquarters, w=30, top=0, y=far_ + .6, k=.34)
    st.at(560, arch_bridge, top=34, deck=60, span=76, n=2, y=far_, k=.36)
    st.at(476, shorelights, w=90, top=66, n=20, y=far_, k=.4)
    st.at(330, breakwater, w=120, y=D(100, WL), k=.4, spray=.5, beacon='#50ff90')
    st.at(300, lighthouse, top=34, y=D(98, WL), k=.4)
    st.at(110, freighter, w=130, y=D(106, WL))
    st.at(520, container_ship, w=200, y=D(106, WL), flip=True)
    g = G('mole')
    quay(g, X(320), K.rng, .5, y=mid_, w=900, deep=1.6, wall='#7a7a72', deck='#a09a8c')
    g.build()
    y = mid_ + 1.1
    st.at(50, silos, w=100, top=96, y=y, k=.5)
    st.at(150, oil_tanks, w=90, top=150, n=2, y=y, k=.5)
    st.at(250, gantry, top=84, y=y, k=.5, no=1)
    st.at(362, containers, w=90, rows=4, y=y, k=.5)
    st.at(424, jib_crane, top=112, y=y, k=.5)
    st.at(500, port_shed, w=100, top=146, y=y, k=.5, doors=3, label='PIER 9', lit=0.)
    st.at(574, harbour_tower, top=92, y=y, k=.5, lit=0.)
    st.at(612, floodmast, top=90, y=y, k=.5, lit=0.)
    for u, kd, o in ((80, 'tug', {}), (330, 'trawler', {}), (560, 'ferry', {})):
        st.at(u, workboat, w=60, kind=kd, y=mid_ - 1.6, k=.5, **o)
    st.at(200, sailboat, w=26, y=mid_ - 2.6, k=.5)
    st.at(440, sailboat, w=22, y=mid_ - 2.2, k=.5)
    st.at(254, buoy, y=mid_ - 2.4, k=.5)
    d = _bank(K, 318, .5, 1.4)
    st.at(36, gable_house, w=54, top=216, y=d + 1.1, k=.6, kind='step')
    st.at(100, market_hall, w=120, top=226, y=d + 1.1, k=.42, label=None)
    st.at(178, clock_tower, w=26, top=196, y=d + 1.1, k=.44)
    st.at(236, dome_church, w=84, top=196, y=d + 1.2, k=.42)
    st.at(318, hoist_house, w=72, top=232, y=d + 1.1, k=.5, c='#b0604a')
    for i, (w, kd) in enumerate(((44, 'bell'), (50, 'eaves'), (40, 'neck'), (46, 'flat'), (44, 'spout'))):
        st.at(388 + i * 47, gable_house, w=w, top=[226, 238, 220, 236, 230][i], y=d + 1.1, k=.5, kind=kd)
    st.at(624, elm, y=d + 1., k=.6)
    st.at(286, cottage, w=26, top=286, y=d + 1.2, k=.5)
    st.at(150, barrows, w=90, n=2, y=d + .5, k=.6)
    st.at(330, crowd, w=200, n=5, y=d + .4, k=.6)
    st.at(470, parasols, w=80, n=2, y=d + .5, k=.6)
    st.at(320, quay_lamps, w=640, n=5, kind='globe', y=d + .2, k=.55, lit=0.)
    st.at(110, workboat, w=100, kind='barge', y=d - 1.4, k=.6)
    st.at(330, masts, w=120, n=4, y=d - 1.3, k=.6)
    st.at(520, gulls, w=300, top=12, n=8, y=4, drop=60)
    st.build()


for _f, _d in ((sheet_canal, 'canal_market'), (sheet_market, 'canal_market'), (sheet_bay, 'canal_market'), (sheet_storm, 'floodgate'), (sheet_night, 'warehouse'), (sheet_zoo, 'canal_market')):
    _f.district = _d
