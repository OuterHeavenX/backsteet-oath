"""Everything at the water's edge: water, quays and piers, the houses across a canal, bridges, boats, the market, a harbour in bad weather.

    wt.surface(K, 0, 1920, 150, 360)             # water between two screen lines; the other calls take its height from K.wz
    wt.far_bank(K, 0, 1920, 150)                 # quay, street and painted houses on the other side; y = waterline over there
    wt.coping(K, 0, 760); wt.railing(K, 0, 760)  # the near quay edge, screen lines 202 to 214
    wt.rowboat(K, 120, 184, name='row')          # y = where the hull meets the water. name: it floats in the game
    wt.stall(K, 860, 'fruit')                    # a market stall behind the wall strip

x and y are screen units, other sizes metres. A metre of water is only 8.65 units high in the picture. The near quay hides three
metres of water for every metre it stands above it, so its own wall is never seen: walls, ladders and drain mouths belong to the
far side (quay_wall) or below a bridge deck.
"""
import math
import random

import bpy
from mathutils import Matrix, Vector

from scn import core, geo, rig
from scn.all import *
from scn.shade import Sh, cached
from . import art2d, props as kp, street as st
from .arch import R, bulbs, garment, gooseneck, pottery

ROAD = -.13
CREAM, INK_ = '#efe6d4', '#1c1a22'


# ================================================================================================= helpers
def _wz(K):
    return getattr(K, 'wz', -.8)


def manila(c='#c8a868'):
    """rope colour"""
    return flat(c, .95, .1)


def _ends(K, u0, u1, pad=60):
    """a thing that reaches the edge of the room goes on beyond it"""
    return X(-pad if u0 is None or u0 <= 0 else u0), X(K.W + pad if u1 is None or u1 >= K.W else u1)


def _put(objs, x, y, z, k=1., flip=False, lean=0.):
    """moves things modelled round the origin to their place; lettering is never mirrored"""
    f = -1 if flip else 1
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(lean, 4, 'Y') @ Matrix.Diagonal((k * f, k, k, 1))
    for o in objs:
        if o.type in ('FONT', 'LIGHT'):
            o.location = M @ o.location
            if o.type == 'FONT':
                o.scale = [q * k for q in o.scale]
                o.rotation_euler[1] = f * o.rotation_euler[1] + lean
        else:
            o.matrix_basis = M @ o.matrix_basis
    return objs


def _size(g, n0, k, x, y, z=0., to=None):
    """scales what was added since n0 about (x, y, z) and moves it to `to`"""
    p = to or (x, y, z)
    g.v[n0:] = [(p[0] + (a - x) * k, p[1] + (b - y) * k, p[2] + (c - z) * k) for a, b, c in g.v[n0:]]


def _torus(g, cx, cy, cz, r, t, mats, n=20, m=7, flat_=1., axis='y'):
    """ring facing the viewer (axis y) or lying flat (axis z); mats = one material or several in turn along the ring"""
    mats = mats if isinstance(mats, (list, tuple)) else [mats]
    b = len(g.v)
    for i in range(n):
        a = 2 * math.pi * i / n
        for j in range(m):
            q = 2 * math.pi * j / m
            rr, h = r + t * math.cos(q), t * flat_ * math.sin(q)
            g.v.append((cx + rr * math.cos(a), cy + h, cz + rr * math.sin(a)) if axis == 'y' else (cx + rr * math.cos(a), cy + rr * math.sin(a), cz + h))
    for i in range(n):
        for j in range(m):
            i2, j2 = (i + 1) % n, (j + 1) % m
            f = (b + i * m + j, b + i2 * m + j, b + i2 * m + j2, b + i * m + j2)
            g.face(f if axis == 'y' else f[::-1], mats[i * len(mats) // n], True)


def _dome(g, x, y, z, r, m, n=8, rz=None, ry=None):
    """upper half of a ball: enough for fruit in a heap"""
    rz, ry, b = rz or r, ry or r, len(g.v)
    for p in (1.75, 1.1, .5):
        g.v += [(x + r * math.sin(p) * math.cos(2 * math.pi * i / n), y + ry * math.sin(p) * math.sin(2 * math.pi * i / n), z + rz * math.cos(p)) for i in range(n)]
    g.v.append((x, y, z + rz))
    for q in (0, 1):
        for i in range(n):
            j = (i + 1) % n
            g.face((b + q * n + i, b + q * n + j, b + q * n + n + j, b + q * n + n + i), m, True)
    for i in range(n):
        g.face((b + 2 * n + i, b + 2 * n + (i + 1) % n, b + 3 * n), m, True)


# ================================================================================================= water
KINDS = dict(        # light and deep colour, glints, share of mirror, ripple, foam, sparkle, rain rings, swell in metres; tint and strength of the engine's ripple
    canal=dict(c='#3c9484', deep='#0e4648', glint='#f2fff2', refl=.46, wave=.5, foam=0., spark=.5, rain=0., amp=0., tint='#bfeee8', alpha=.32),
    harbor=dict(c='#34829a', deep='#123c5a', glint='#f4fcff', refl=.42, wave=.9, foam=.2, spark=.45, rain=0., amp=.06, tint='#bfe6f0', alpha=.32),
    storm=dict(c='#48686c', deep='#14252f', glint='#dfeaec', refl=.32, wave=1., foam=.8, spark=0., rain=1., amp=.26, tint='#a8d0d4', alpha=.30),
    evening=dict(c='#6a6a9a', deep='#20264f', glint='#ffc478', refl=.58, wave=.8, foam=.08, spark=.35, rain=0., amp=.05, tint='#ffcf98', alpha=.34),
    night=dict(c='#22405a', deep='#0a1526', glint='#a8d0ff', refl=.60, wave=.6, foam=0., spark=.2, rain=0., amp=0., tint='#9ac0e8', alpha=.26))


@cached
def _sea(c, deep, glint, refl, wave, foam, spark, rain, amp, z, path=None, seed=0., dull=()):
    s = Sh('sea')
    p = s.xyz(s.pos())
    x, y = s.add(p[0], seed * 7.3), p[1]
    slow = s.noise(s.vec(s.mul(x, .17), s.mul(y, .55)), 1., 3, .5)
    rip = s.noise(s.vec(s.mul(x, 1.0), s.mul(y, 4.2)), 1., 4, .55, .6)
    fine = s.noise(s.vec(s.mul(x, 3.2), s.mul(y, 13.)), 1., 3, .5)
    h = s.add(rip, s.mul(fine, .3))
    col = s.mix(s.smooth(s.add(s.mul(slow, .5), s.mul(rip, .5)), .38, .62), lin(deep), lin(c))
    f = 0.
    if foam:
        q = s.noise(s.vec(s.add(s.mul(x, .5), s.mul(y, .3)), s.mul(y, 1.7)), 1., 5, .62, 1.4)
        f = s.mul(s.mul(s.smooth(s.absv(s.sub(q, .5)), .05, .008), s.smooth(slow, .40, .58)), foam)
        if amp > .1:
            crest = s.smooth(s.add(p[2], s.mul(s.sub(q, .5), amp * 1.6)), z + amp * .30, z + amp * .52)
            f = s.mx(f, s.mul(crest, min(1., foam * 1.2)))
        col = s.mix(f, col, lin('#e2ebe8'))
    if rain:
        k = 0.
        for sc, sd in ((1.3, 0.), (2.1, 5.3)):
            v = s.n('ShaderNodeTexVoronoi', {'Vector': s.vec(s.add(x, sd), y), 'Scale': sc}, voronoi_dimensions='2D')
            rn = s.xyz(v.outputs[1])
            k = s.mx(k, s.mul(s.smooth(s.absv(s.sub(v.outputs[0], s.mul(rn[0], .46))), .06, .015), s.gt(rn[1], .35)))
        col = s.mix(s.mul(k, .42 * rain), col, lin(glint))
    nrm = s.bump(h, .7, .016 * wave)
    df = s.n('ShaderNodeBsdfDiffuse', {'Color': col, 'Normal': nrm})
    rough = .05
    for a, w in dull:
        k = s.smooth(s.absv(s.sub(p[0], a)), w, w * .1)
        refl, rough = s.mul(refl, s.sub(1., s.mul(k, .55))), s.add(rough, s.mul(k, .30))
    gl = s.n('ShaderNodeBsdfGlossy', {'Color': (1, 1, 1), 'Roughness': rough, 'Normal': nrm})
    mx = s.n('ShaderNodeMixShader')
    s.set(mx.inputs[0], s.mul(s.inv(f), refl) if foam else refl)
    s.t.links.new(df.outputs[0], mx.inputs[1])
    s.t.links.new(gl.outputs[0], mx.inputs[2])
    last, e = mx.outputs[0], None
    if spark:
        e = s.mul(s.mul(s.smooth(s.noise(s.vec(s.mul(x, 2.4), s.mul(y, 11.)), 1., 2, .4), .66, .71), s.smooth(slow, .46, .60)), spark * 1.5)
    if path:
        t = s.mul(s.smooth(s.absv(s.sub(p[0], path[0])), path[1], path[1] * .1), s.smooth(s.add(s.mul(rip, .7), s.mul(fine, .3)), .46, .56))
        e = s.mx(e, s.mul(t, 2.4)) if e is not None else s.mul(t, 2.4)
    if e is not None:
        em, ad = s.n('ShaderNodeEmission', {'Color': lin(glint), 'Strength': e}), s.n('ShaderNodeAddShader')
        s.t.links.new(last, ad.inputs[0])
        s.t.links.new(em.outputs[0], ad.inputs[1])
        last = ad.outputs[0]
        s.m.cycles.emission_sampling = 'NONE'
    s.t.links.new(last, s.out.inputs[0])
    return s.m


def _swell(x, y):
    """rolling water with sharp crests, about -0.3 .. 0.7"""
    a = math.sin(y * 2.1 + x * .28 + .8 * math.sin(x * .45))
    b = math.sin(y * 3.7 - x * .62 + 1.7)
    return .62 * (1 - abs(a)) + .28 * (1 - abs(b)) + .16 * math.sin(x * 1.3 + y * 1.1) - .32


def surface(K, u0, u1, y0, y1, kind='canal', z=-.8, live=True, path=None, dull=(), **k):
    """water between the screen lines y0 (far) and y1 (near), z metres above the ground line. kind: canal, harbor, storm, evening, night; any entry of KINDS can be overruled (refl=.3, foam=.5, amp=.1 ...). path = (x, width) of a glittering light path in units. dull = ((x, width), ...): the mirror goes soft there, for example where what it shows ends along a ruler line. live: the engine's moving glints over it: True, False or a list of rectangles (u0, u1, y0, y1)"""
    q = dict(KINDS[kind], **k)
    K.wz, K.wkind = z, kind
    tint, alpha = q.pop('tint'), q.pop('alpha')
    m = _sea(z=z, path=path and (X(path[0]), path[1] / core.S), dull=tuple((X(u), w / core.S) for u, w in dull), **q)
    a, b = _ends(K, u0, u1)
    d1, d0 = D(y0, z), D(y1, z)
    g = G('water')
    if q['amp']:
        nx, ny = min(270, int((b - a) / .24)), min(66, max(4, int((d1 - d0) / .13)))
        g.sheet(lambda s, t: (a + (b - a) * s, d0 + (d1 - d0) * t, z + q['amp'] * _swell(a + (b - a) * s, d0 + (d1 - d0) * t) * min(1., (1 - t) * (d1 - d0) / 1.6)), nx, ny, m)
    else:
        g.quadz(a, b, d0, d1, z, m)
    o = g.build()
    if live:
        for r in ([(u0, u1, y0, y1)] if live is True else live):
            live_water(K, *r, kind=kind)
    return o


def live_water(K, u0, u1, y0, y1, kind='canal', shimmer=True, behind=False):
    """the engine's moving glints and shimmer over painted water. They are drawn over the picture, but only where the camera
    sees water (scn/glints.py): boats, railings and piles in the rectangle stay dry;
    behind=True for a sea that belongs to a distant layer: the glints lie behind the whole picture of the room and everything that moves before it"""
    q = KINDS[kind]
    u0, u1 = max(0, u0), min(K.W, u1)
    K.add_life('water', rect=[round(u0, 1), round(y0, 1), round(u1 - u0, 1), round(y1 - y0, 1)], speed=16 if kind == 'storm' else 12, tint=q['tint'], alpha=q['alpha'], **(dict(parallax=.9992) if behind else dict(mask=True)))
    if shimmer and kind != 'storm':
        K.add_ambient('water_shimmer', u0, y0, w=round(u1 - u0, 1), h=round(y1 - y0, 1), at=True, **(dict(rate=round((u1 - u0) / 700, 1)) if u1 - u0 > 1000 else {}))



@art2d.cached
def _trail_art(c, core_='#fff6dc', seed=0, w=96, h=512, v=4):
    """light lying on water that is almost still: short strokes one below the other, close and bright under the lamp, wider apart and thinner towards us"""
    from PIL import Image
    import numpy as np
    r = random.Random(seed + 11)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a, hot = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32)
    y, drift = 3., 0.
    while y < h - 6:
        t = y / h
        drift = drift * .7 + r.uniform(-1, 1) * w * (.03 + .07 * t)
        half, thick = w * (.15 + .24 * t ** .7) * r.uniform(.55, 1.15), 2.6 + 3.8 * t * r.uniform(.6, 1.2)
        k = (1 - t) ** .75 * r.uniform(.62, 1.)
        for dx, hh, q in ((0, half, 1.), (r.choice([-1, 1]) * half * 1.35, half * .34, .55 * (r.random() < .45))):
            d = np.clip(1 - np.abs(xx - w / 2 - drift - dx) / max(hh, 1.), 0, 1)
            e = np.clip(1 - np.abs(yy - y) / (thick * (.35 + .65 * d ** .6)), 0, 1)
            m = np.clip(d * 3.2, 0, 1) * np.clip(e * 2.2, 0, 1) * k * q
            a = np.maximum(a, m)
            hot = np.maximum(hot, np.clip(d * 1.7 - .55, 0, 1) * np.clip(e * 2, 0, 1) * (1 - t * .85) * q)
        y += thick * (1.35 + .9 * t) * r.uniform(.9, 1.35)
    soft = np.clip(1 - np.abs(xx / (w - 1) * 2 - 1) / .72, 0, 1) ** 1.6 * (1 - yy / h) ** 1.2 * .30          # the glow between the strokes
    a = np.clip(np.maximum(a, soft), 0, 1)
    A, B = (np.array([int(q[i:i + 2], 16) for i in (1, 3, 5)], np.float32) for q in (c, core_))
    rgb = A + (B - A) * hot[..., None]
    return Image.fromarray(np.dstack([rgb, a * 255]).clip(0, 255).astype(np.uint8), 'RGBA')


def trail(u, y0, y1, w=13., c='#ffb450', a=1., e=3.4, z=None, core_='#fff2cc', seed=None):
    """the long trembling stripe a lamp at screen x = u lays on the water at night, from line y0 (below the lamp) to line y1; w = width in units, e = how bright.
    Boats, piles and rails that stand in front of it cut it off, as they should"""
    from .skyport import _soft
    z = (_wz(core.K) if z is None else z) + .006
    me = bpy.data.meshes.new('trail')
    me.from_pydata([(X(u - w), D(y1, z), z), (X(u + w), D(y1, z), z), (X(u + w), D(y0, z), z), (X(u - w), D(y0, z), z)], [], [(0, 1, 2, 3)])
    geo._uv(me, False)
    me.materials.append(_soft(_trail_art(c, core_, int(u * 7) % 5 if seed is None else seed), a, e))
    o = bpy.data.objects.new('foam trail noink flat', me)
    geo.link(o)
    o.visible_diffuse = o.visible_glossy = o.visible_shadow = False
    return o


def foam(K, u0, u1, y, w=.09, c='#e4f0ea', z=None, gaps=.35):
    """broken light line where water meets a wall, a pile or a hull; y = screen line, w = width in metres"""
    r, z = R(), _wz(K) + .012 if z is None else z
    g, x, d, m = G('foam noink flat'), X(u0), D(y, z), flat(c, .8, .1)
    while x < X(u1):
        n = r.randrange(2, 6)
        q = [(x + i * .16, r.uniform(.25, 1.) * w * math.sin(math.pi * (i + .3) / (n + .6)), r.uniform(-.02, .02)) for i in range(n + 1)]
        g.poly([(a, d - h + s, z) for a, h, s in q] + [(a, d + h * .4 + s, z) for a, h, s in reversed(q)], m)
        x += n * .16 + (r.uniform(.1, .7) if r.random() < gaps else .02)
    return g.build()


def flotsam(K, u0, u1, y0, y1, n=16, kind='leaves'):
    """small things on the water: leaves, lilies (round pads with a few flowers), planks (after a storm)"""
    r, z = R(), _wz(K) + .008
    g = G('flotsam noink')
    for _ in range(n):
        x, d = X(r.uniform(u0, u1)), D(r.uniform(y0, y1), z)
        if kind == 'lilies':
            q, a = r.uniform(.10, .2), r.uniform(0, 6.283)
            g.poly([(x, d, z)] + [(x + q * math.cos(a + t * .56), d + q * math.sin(a + t * .56), z) for t in range(11)], leaf('#4f9a58', '#8ab85a'))
            if r.random() < .25:
                for t in range(6):
                    g.poly([(x, d, z + .02), (x + .07 * math.cos(t * 1.05 - .3), d + .05 * math.sin(t * 1.05 - .3), z + .09), (x + .07 * math.cos(t * 1.05 + .3), d + .05 * math.sin(t * 1.05 + .3), z + .09)], flat('#f4dce4'))
        elif kind == 'planks':
            L, a = r.uniform(.4, 1.3), r.uniform(-.5, .5)
            g.rbox(x, d, z - .03, L, r.uniform(.12, .22), .06, a, wood(r.choice(['#8a6a4a', '#6a4a38', '#a88a60'])))
        else:
            q, a = r.uniform(.05, .10), r.uniform(0, 6.283)
            g.poly([(x + q * math.cos(a), d + q * math.sin(a), z), (x + q * .5 * math.cos(a + 1.6), d + q * .5 * math.sin(a + 1.6), z), (x - q * math.cos(a), d - q * math.sin(a), z), (x - q * .5 * math.cos(a + 1.6), d - q * .5 * math.sin(a + 1.6), z)], flat(r.choice(['#c8902a', '#a85a2a', '#7a8a3a', '#d8b050'])))
    return g.build()


# ================================================================================================= the edge of the water
@cached
def _wetwall(c='#9a8e80', wl=-.6, weed=.35, w=.86, h=.34, tone='#3f5a34'):
    """quay masonry: blocks, a green weed line above the water and black damp above that"""
    s = Sh('wetwall')
    uv, p, base = s.uv(), s.xyz(s.pos()), lin(c)
    n, f = s.noise(uv, 2.4, 6, .65), s.noise(uv, 34., 3, .7)
    r, j = s.bricks(s.warp(uv, 3., .02), w, h, .014)
    col = s.mix(n, [q * .72 for q in base], [q * 1.18 for q in base])
    col = s.mix(.4, col, s.times(col, s.mix(r, (.68,) * 3, (1.25,) * 3)))
    col = s.mix(.25, col, s.times(col, s.mix(f, (.55,) * 3, (1.45,) * 3)))
    col = s.mix(s.mul(j, .75), col, lin('#241f26'))
    up = s.add(s.sub(p[2], wl), s.mul(s.sub(s.noise(s.vec(s.mul(p[0], 3.), s.mul(p[2], .8)), 1., 5, .6), .5), weed * .9))
    col = s.mix(s.mul(s.smooth(up, weed * 2.3, weed * .9), .55), col, s.times(col, (.5, .5, .54)))
    col = s.mix(s.mul(s.smooth(up, weed * 1.02, weed * .80), .92), col, s.mix(f, [q * .55 for q in lin(tone)], [q * 1.25 for q in lin(tone)]))
    return s.pbr(s.hue(col, .08), .8, normal=s.bump(s.sub(s.mul(n, .5), s.mul(j, 1.4)), .5, .02))


def _stones(g, a, b, d0, d1, z0, z1, c, w=(.8, 1.5), jump=.008):
    """a row of worn stones side by side, each with its own tone and height"""
    r, x, ms = R(), a, [stone(hexmix(c, q, t), edgewear=True, grime=.5) for q, t in (('#ffffff', 0.), ('#5a5460', .16), ('#f4e4c8', .22), ('#6a5a50', .22))]
    while x < b - .02:
        q = min(b, x + r.uniform(*w))
        if b - q < w[0] * .5:
            q = b
        g.box(x + .007, q - .007, d0, d1, z0, z1 + r.uniform(-jump, jump), r.choice(ms), skip='b')
        x = q


def ring_(g, x, d, z, r=.13):
    """iron mooring ring lying on the stone, held by an eye bolt"""
    _torus(g, x, d - .02, z + .025, r, .018, metal('#5a4a48', .6, .6, .5), 14, 5, axis='z')
    g.box(x - .04, x + .04, d + r - .05, d + r + .05, z, z + .06, iron())


def coping(K, u0, u1, y0=202, y1=214, c='#a89c8c', lip=.10, rings=(), z=0., back=None):
    """the near quay edge seen from above: a row of flagstones and the raised edge stones towards the water (screen lines y0 .. y1). rings = x positions of iron rings"""
    a, b = _ends(K, u0, u1)
    d0, d1, g = D(y1, z), D(y0, z + lip), G('quay edge')
    g.box(a, b, d0 + .01, d1 - .01, z - (back or .5), z - .03, flat('#2a2630', .9))
    _stones(g, a, b, d0, d1 - .50, z - .1, z, c, (.55, .9), .006)
    _stones(g, a, b, d1 - .49, d1, z - .3, z + lip, hexmix(c, '#ffffff', .1), (1.0, 1.8), .01)
    for u in rings:
        ring_(g, X(u), d0 + (d1 - d0) * .32, z + .008)
    return g.build()


def quay_wall(K, u0, u1, y, h=1.2, k=1., c='#9a8e80', weed=.32, rings=(), steps=(), ladders=(), drains=(), cap=True, floor_=1.5):
    """stone wall that stands in the water and faces the viewer (the far side of a canal, below a bridge). y = its waterline, h = height in metres, k = size of the blocks. rings, steps, ladders, drains = x positions. Returns the depth of its face"""
    wz, r = _wz(K), R()
    a, b, d, zt = *_ends(K, u0, u1), D(y, wz), wz + h
    g = G('quay wall')
    g.box(a, b, d, d + floor_, wz - .3, zt - .02, _wetwall(c, round(wz, 3), round(weed * k, 3), round(.9 * k, 3), round(.36 * k, 3)), skip='kb')
    if cap:
        _stones(g, a, b, d - .05 * k, d + .42 * k, zt - .16 * k, zt + .02 * k, hexmix(c, '#fff4e0', .25), (.8 * k, 1.5 * k), .004)
    for u in rings:
        _torus(g, X(u), d - .04 * k, wz + h * .5 - .10 * k, .12 * k, .016 * k, metal('#5a4038', .7, .8, .5), 14, 5)
        g.box(X(u) - .035 * k, X(u) + .035 * k, d - .06 * k, d, wz + h * .5, wz + h * .5 + .07 * k, iron())
    for u in ladders:
        ladder(g, u, d, zt, h, k)
    for u in drains:
        q = .20 * k
        g.lathe([(q * 1.35, 0), (q * 1.35, -.05 * k), (q, -.05 * k), (q, .02 * k), (0, .02 * k)], X(u), d, wz + h * .42, stone(hexmix(c, '#3a3440', .3)), 18, 'y')
        g.lathe([(q * .97, 0), (0, 0)], X(u), d - .004, wz + h * .42, flat('#0c0a10'), 16, 'y')
        card(art2d.stain(int(u) % 7, r.choice(['moss', 'drip'])), X(u), wz + h * .18, q * 2.2, h * .42, d - .01)
    o = g.build()
    for u in steps:
        water_steps(K, u, y, h, k=k, c=c)
    return d


def water_steps(K, u, y, h=1.2, run=.30, w=.9, side=1, k=1., c='#a89c8c', chain=True):
    """stone steps along a quay wall down into the water. u = upper end, y = waterline of the wall, side = 1: down to the right"""
    wz = _wz(K)
    d, g, n = D(y, wz), G('water steps'), max(3, int(round(h / (.2 * k))))
    top, wet = stone(hexmix(c, '#fff4e0', .2)), _wetwall(c, round(wz, 3), round(.34 * k, 3), round(.7 * k, 3), round(.2 * k, 3))
    pts = []
    for i in range(n + 1):
        x0, x1 = X(u) + side * i * run * k, X(u) + side * (i + 1) * run * k
        z = wz + h - (i + .5) * h / n
        g.box(min(x0, x1), max(x0, x1), d - w * k, d - .002, wz - .2, z, wet, top=top if z > wz + .3 * k else wet, skip='kb')
        pts.append((x0, d - w * k + .06 * k, z + .8 * k))
    if chain:
        for i in range(0, n + 1, 2):
            g.tube([(pts[i][0] + side * .1 * k, pts[i][1], pts[i][2] - .8 * k), (pts[i][0] + side * .1 * k, pts[i][1], pts[i][2])], .022 * k, iron(), 6)
        for p, q in zip(pts[::2], pts[2::2]):
            g.wire((p[0] + side * .1 * k, p[1], p[2] - .04 * k), (q[0] + side * .1 * k, q[1], q[2] - .04 * k), .06 * k, .014 * k, iron(), 6)
    return g.build()


def ladder(g, u, d, z, h=1.6, k=1., hoops=True, mat=None):
    """iron ladder on a wall whose face stands at depth d (metres), from height z down h metres; hoops = the two grips that reach over the edge"""
    m, x, w = mat or metal('#6a5448', .6, .7, .5), X(u), .22 * k
    for sd in (-1, 1):
        g.tube([(x + sd * w, d - .10 * k, z - h)] + ([(x + sd * w, d - .10 * k, z + .55 * k), (x + sd * w, d + .02 * k, z + .72 * k), (x + sd * w, d + .28 * k, z + .72 * k), (x + sd * w, d + .40 * k, z + .55 * k), (x + sd * w, d + .40 * k, z)] if hoops else [(x + sd * w, d - .10 * k, z)]), .020 * k, m, 6)
    for i in range(int(h / (.27 * k))):
        g.tube([(x - w, d - .10 * k, z - .12 * k - i * .27 * k), (x + w, d - .10 * k, z - .12 * k - i * .27 * k)], .014 * k, m, 5)


def tyre(g, x, d, z, r=.30, chain=.5):
    """old tyre as a fender, hanging flat on a wall or hull at depth d; chain = length up to its fixing"""
    _torus(g, x, d - r * .28, z, r * .74, r * .28, flat('#26232a', .85), 20, 7, .9)
    _torus(g, x, d - r * .42, z, r * .74, r * .17, flat('#38343c', .8), 20, 5, .8)
    if chain:
        for sd in (-1, 1):
            g.tube([(x + sd * r * .5, d - .04, z + r * .72), (x + sd * r * .2, d - .02, z + r * .72 + chain)], .010, manila('#8a7448'), 4)


def bollard(g, u, y=216, kind='iron', h=.46, rope_=True, z=0., k=1., c='#3a3a46'):
    """mooring bollard; y = its front foot (at most 219). kind: iron (mushroom head), bitts (two posts and a bar), stone (old granite post), cannon (a gun barrel set in the quay), cleat"""
    x, m = X(u), metal(c, .5, .5, .5)
    d = D(y, z) + .17 * k
    e = k * h / .46
    if kind == 'bitts':
        g.box(x - .36 * e, x + .36 * e, d - .15 * e, d + .15 * e, z, z + .05 * e, m)
        for sd in (-1, 1):
            g.lathe([(.09 * e, 0), (.085 * e, .40 * e), (.12 * e, .43 * e), (.12 * e, .47 * e), (0, .50 * e)], x + sd * .2 * e, d, z, m, 14)
        g.tube([(x - .36 * e, d, z + .27 * e), (x + .36 * e, d, z + .27 * e)], .045 * e, m, 8)
        top = (x - .2 * e, d, z + .2 * e, .1 * e)
    elif kind == 'stone':
        g.lathe([(.17 * e, 0), (.155 * e, .5 * e), (.13 * e, .60 * e), (.05 * e, .66 * e), (0, .66 * e)], x, d, z, stone('#a49a90'), 12)
        top = (x, d, z + .26 * e, .165 * e)
    elif kind == 'cannon':
        g.lathe([(.15 * e, 0), (.15 * e, .08 * e), (.13 * e, .10 * e), (.115 * e, .46 * e), (.135 * e, .48 * e), (.135 * e, .53 * e), (.10 * e, .55 * e), (.10 * e, .62 * e), (.14 * e, .66 * e), (.14 * e, .71 * e), (.06 * e, .72 * e), (.06 * e, .60 * e), (0, .60 * e)], x, d, z, m, 18)
        top = (x, d, z + .22 * e, .125 * e)
    elif kind == 'cleat':
        g.box(x - .10 * e, x + .10 * e, d - .07 * e, d + .07 * e, z, z + .10 * e, m)
        g.tube([(x - .26 * e, d, z + .17 * e), (x - .1 * e, d, z + .13 * e), (x + .1 * e, d, z + .13 * e), (x + .26 * e, d, z + .17 * e)], [.018 * e, .035 * e, .035 * e, .018 * e], m, 8)
        top = (x, d, z + .06 * e, .10 * e)
    else:
        g.lathe([(.17 * e, 0), (.17 * e, .04 * e), (.115 * e, .08 * e), (.10 * e, .30 * e), (.13 * e, .34 * e), (.19 * e, .37 * e), (.19 * e, .43 * e), (.13 * e, .47 * e), (0, .48 * e)], x, d, z, m, 18)
        top = (x, d, z + .13 * e, .115 * e)
    if rope_:
        for i in range(3):
            _torus(g, top[0], top[1], top[2] + i * .045 * e, top[3] + .012, .024 * e, manila(), 16, 6, axis='z')
        g.tube([(top[0] - top[3], top[1] - .03, top[2]), (top[0] - .30 * e, top[1] - .10 * e, z + .025), (top[0] - .52 * e, top[1] - .02, z + .02)], .022 * e, manila(), 6)
    return top[:3]


def rope(g, a, b, sag=.35, r=.020, c='#c8a868'):
    """hawser between two points in metres (a bollard returns the point where its rope starts)"""
    g.wire(a, b, sag, r, manila(c), 16)


def rope_coil(g, x, d, z=0., r=.26, n=4, c='#c8a868'):
    """coiled rope on the ground at (x, d) metres; n = layers"""
    m = manila(c)
    for i in range(n):
        q = r * (1 - .05 * i) * R().uniform(.96, 1.03)
        for t in (1., .78, .56) if i in (0, n - 1) else (1., .76):
            _torus(g, x + R().uniform(-.01, .01), d, z + .025 + i * .045, q * t, .025, m, 18, 6, axis='z')
    g.tube([(x + r, d - .02, z + .03 + n * .04), (x + r * 1.3, d - .10, z + .03), (x + r * 2., d - .06, z + .02), (x + r * 2.4, d + .02, z + .02)], .022, m, 6)


def railing(K, u0, u1, y=214, kind='cross', h=1.02, z=0., step=1.7, c='#e6e2d6', gaps=(), buoy=()):
    """railing with its foot at screen line y. kind: cross (cast iron, white, with rosettes), pipe (two tubes), chain (iron posts), rope (timber posts), timber (boards). gaps = [(x0, x1)] left open, buoy = x positions of lifebuoys hung on it"""
    a, b, d, r = *_ends(K, u0, u1), D(y, z) + .06, R()
    m = paint(c, .4, .35, .5, under='#7a5a48')
    g = G('railing')
    n = max(1, round((b - a) / step))
    q = (b - a) / n
    shut = lambda x: any(X(i) - .05 < x < X(j) + .05 for i, j in gaps)
    for i in range(n + 1):
        x = a + i * q
        on = not shut(x)
        if kind == 'cross' and on:
            g.lathe([(.075, 0), (.075, .05), (.045, .09), (.036, .14), (.034, h * .62), (.052, h * .66), (.034, h * .70), (.034, h - .06), (.058, h - .03), (.030, h), (.055, h + .05), (.040, h + .10), (0, h + .12)], x, d, z, m, 10)
        elif kind in ('pipe', 'timber') and on:
            if kind == 'pipe':
                g.tube([(x, d, z), (x, d, z + h)], .024, m, 7)
                g.lathe([(.07, 0), (.07, .02), (0, .02)], x, d, z, m, 8)
            else:
                g.box(x - .05, x + .05, d - .04, d + .05, z, z + h + .04, wood('#a88a68', along='z'))
        elif kind == 'chain' and on:
            g.lathe([(.09, 0), (.09, .04), (.05, .08), (.045, h * .72), (.07, h * .75), (.07, h * .80), (.045, h * .86), (0, h * .88)], x, d, z, paint('#2f4a44', .5, .3, .5), 10)
        elif kind == 'rope' and on:
            g.lathe([(.075, 0), (.07, h * .88), (.05, h * .92), (0, h * .93)], x, d, z, wood('#8a6a4c', along='z'), 9)
            g.lathe([(.073, 0), (.076, .05), (.073, .10)], x, d, z + h * .66, manila(), 9)
        if i == n or shut(x + q / 2):
            continue
        x1 = x + q
        if kind == 'cross':
            for hh, t in ((h - .03, .026), (h * .68, .016), (.12, .018)):
                g.tube([(x, d, z + hh), (x1, d, z + hh)], t, m, 6, False)
            for sd in (0, 1):
                p, s = (x, x1) if sd else (x1, x)
                g.tube([(p, d, z + .12), (s, d, z + h * .68)], .011, m, 4, False)
            cx, cz = (x + x1) / 2, z + (.12 + h * .68) / 2
            g.lathe([(.065, .0), (.065, -.03), (.03, -.045), (0, -.045)], cx, d, cz, m, 10, 'y')
            for j in range(4):
                g.ring(x + q * (j + .5) / 4, d, z + h * .825, .070, .088, -.008 + d, .008 + d, m, 10)
        elif kind == 'pipe':
            for hh in (h, h * .55):
                g.tube([(x, d, z + hh), (x1, d, z + hh)], .022, m, 7, False)
        elif kind == 'timber':
            for hh in (h, h * .62, h * .28):
                w = r.uniform(-.015, .015)
                g.box(x - .02, x1 + .02, d - .065, d - .04, z + hh - .07 + w, z + hh + .05 + w, wood('#b0926c'))
        elif kind == 'chain':
            for hh in (h * .66, h * .34):
                g.wire((x, d, z + hh), (x1, d, z + hh), .10, .014, iron(), 9)
        else:
            for hh in (h * .72, h * .36):
                g.wire((x, d, z + hh), (x1, d, z + hh), .07 * r.uniform(.6, 1.3), .020, manila(), 9)
    for u in buoy:
        ringbuoy(g, X(u), d - .05, z + h * .52, .30)
        for s in (-1, 1):
            g.tube([(X(u) + s * .15, d - .06, z + h * .52 + .26), (X(u) + s * .10, d - .02, z + h)], .008, manila(), 4)
    return g.build()


def ringbuoy(g, x, d, z, r=.30, c='#d8402e', c2='#f2ece0'):
    """red and white lifebuoy facing the viewer, with its grab line"""
    A, B = paint(c, .5, .2, .4), paint(c2, .5, .2, .4)
    _torus(g, x, d, z, r * .76, r * .24, [A, B, B, A, B, B, A, B, B, A, B, B], 24, 8, .8)
    for i in range(4):
        a0 = math.pi / 4 + i * math.pi / 2
        g.tube([(x + r * 1.02 * math.cos(a0 + t * .39), d - .04, z + r * (1.02 + .08 * math.sin(t * .785)) * math.sin(a0 + t * .39)) for t in range(5)], .008, manila('#e8dcc0'), 4)


def lifebuoy(K, u, y=217, sign='NOT A TOY', h=1.8, z=0.):
    """post with a board, a lifebuoy, a coiled line and a small notice"""
    x, d, g = X(u), D(y, z) + .1, G('lifebuoy')
    g.box(x - .045, x + .045, d - .04, d + .05, z, z + h, paint('#efe8da', .5, .3, .6))
    g.slab([(x - .36, z + h - .86), (x + .36, z + h - .86), (x + .36, z + h - .10), (x, z + h + .10), (x - .36, z + h - .10)], d - .075, d - .04, paint('#c8402e', .5, .3, .5))
    g.slab([(x - .43, z + h - .14), (x + .43, z + h - .14), (x + .43, z + h - .10), (x, z + h + .15), (x - .43, z + h - .10)], d - .17, d + .03, paint('#efe8da', .5, .3, .5))
    ringbuoy(g, x, d - .13, z + h - .50, .30)
    for i in range(3):
        _torus(g, x, d - .10 - i * .02, z + h - 1.08, .10 - i * .012, .014, manila('#e8c860'), 14, 5)
    g.box(x - .39, x + .39, d - .065, d - .045, z + h - 1.47, z + h - 1.21, paint('#f4efe2', .5, .1, .4))
    g.build()
    card(art2d.label(sign, '#f4efe2', '#a8302a', w=300, h=100), x, z + h - 1.34, .76, .24, d - .070, name='card sharp')


def timbering(g, a, b, d0, d1, z0, z1, along='x', c='#8a6a4e', w=.24, gap=.012, new=.05, nails=False, tones=3):
    """deck of separate planks between a..b and d0..d1 (metres): along='x' runs left to right, 'y' into the picture. new = share of younger, lighter planks"""
    r = R()
    ms = [wood(hexmix(c, q, t), dark=.72, along=along, grime=.25, tone=.10, grain=.7) for q, t in (('#000000', 0.), ('#4a4048', .09), ('#e8c898', .12), ('#7a7480', .12))[:tones + 1]]
    nw = wood(hexmix(c, '#f0d8a8', .30), dark=.72, along=along, grime=.2, tone=.1, grain=.7)
    if along == 'y':
        x = a
        while x < b - .02:
            q = min(b, x + w * r.uniform(.92, 1.08))
            g.box(x + gap / 2, q - gap / 2, d0 + r.uniform(0, .02), d1, z0, z1 + r.uniform(-.006, .006), nw if r.random() < new else r.choice(ms), skip='bk')
            x = q
    else:
        n = max(1, round((d1 - d0) / w))
        for i in range(n):
            y0, y1, x = d0 + (d1 - d0) * i / n, d0 + (d1 - d0) * (i + 1) / n, a - r.uniform(0, 2.4)
            while x < b:
                q = x + r.uniform(2.2, 4.4)
                g.box(max(a, x) + gap / 2, min(b, q) - gap / 2, y0 + gap / 2, y1 - gap / 2, z0, z1 + r.uniform(-.005, .005), nw if r.random() < new else r.choice(ms), skip='bk')
                x = q


def pile(g, x, d, z0, z1, r=.12, cap=True, c='#6a5040', weed=.4, wl=None):
    """timber pile from z0 (below water) to z1; weed collar above the waterline wl, iron or white cap"""
    g.lathe([(r * 1.02, 0), (r, z1 - z0 - .03), (r * .8, z1 - z0)], x, d, z0, wood(c, along='z', grime=.6), 11)
    g.lathe([(r * .8, 0), (0, .02)], x, d, z1, wood('#a08464'), 11)
    if weed and wl is not None:
        g.lathe([(r * 1.10, 0), (r * 1.13, weed * .5), (r * 1.04, weed * R().uniform(.85, 1.2))], x, d, wl - .05, leaf('#38502c', '#5a7038'), 11)
    if cap:
        g.lathe([(r * 1.08, -.16), (r * 1.10, .0), (r * .5, .035), (0, .04)], x, d, z1, paint('#e8e2d2', .5, .5, .5) if cap == 'white' else iron(), 11)


def pier(K, u0, u1, y0, y1, z=0., c='#8a6a4e', piles=1.9, heads=True, tyres=0, brace=True, along='y', h=.24):
    """timber quay or pier on piles: planks from screen line y0 (far edge) to y1 (near edge) at height z, edge beam, braces and tyres below it. Its front face stands in the water"""
    a, b, wz, r = *_ends(K, u0, u1), _wz(K), R()
    d1, d0 = D(y0, z), D(y1, z)
    g = G('pier')
    timbering(g, a, b, d0, d1, z - .06, z, along, c)
    g.box(a, b, d0 - .02, d0 + .14, z - .07 - h, z - .062, wood(hexmix(c, '#2a2028', .3)))
    g.box(a, b, d0 + .5, d0 + .52, wz - .1, z - .08, flat('#120e14', .95))
    n = max(1, round((b - a) / piles))
    for i in range(n + 1):
        x = min(b - .12, max(a + .12, a + (b - a) * i / n + r.uniform(-.06, .06)))
        up = heads and i % 2 == 0
        pile(g, x, d0 - .10, wz - .3, z + (r.uniform(.38, .55) if up else -.12), .11, 'white' if up else False, hexmix(c, '#2a2028', .25), .35, wz)
        if up:
            for j in range(3):
                g.lathe([(.116, 0), (.142, .022), (.116, .044)], x, d0 - .10, z + .10 + j * .046, manila(), 11)
        if brace and i < n and i % 2 == 0:
            g.tube([(x, d0 - .02, z - .3), (x + (b - a) / n, d0 - .02, wz + .1)], .045, wood(hexmix(c, '#2a2028', .4)), 5)
    for i in range(tyres):
        tyre(g, a + (b - a) * (i + .5 + r.uniform(-.2, .2)) / max(1, tyres), d0 - .04, max(wz + .30, z - .55), .28, .3)
    g.build()
    return d0


def pontoon(K, u0, u1, y, w=1.5, h=.34, gangway=None, c='#a08262', tyres=2, z=None):
    """floating landing stage: planks on tarred floats. y = waterline of its near side; gangway = (x at the stage, x and screen line of its upper end)"""
    wz, r = _wz(K) if z is None else z, R()
    a, b, d = X(u0), X(u1), D(y, wz)
    g = G('pontoon')
    for i in range(max(2, int((b - a) / 1.3))):
        q = (b - a) / max(2, int((b - a) / 1.3))
        g.box(a + i * q + .06, a + (i + 1) * q - .06, d + .04, d + w - .04, wz - .05, wz + h * .62, paint(r.choice(['#3a4a50', '#5a4438', '#33404a']), .6, .4, .7), skip='kb')
    g.box(a - .02, b + .02, d, d + .10, wz + h * .55, wz + h - .03, wood(hexmix(c, '#2a2028', .3)))
    timbering(g, a, b, d - .03, d + w, wz + h - .05, wz + h, 'y', c, .19)
    for x in (a + .15, b - .15):
        pile(g, x, d + w - .12, wz - .2, wz + h + 1.15, .10, 'white', wl=wz)
        _torus(g, x, d + w - .12, wz + h + .10, .15, .02, iron(), 14, 5, axis='z')
    for i in range(tyres):
        tyre(g, a + (b - a) * (i + .7) / (tyres + .4), d - .01, wz + h * .45, .2, 0)
    if gangway:
        x0, u, yy = gangway
        x1, d1, z1 = X(u), D(yy, 0.), 0.
        n0 = len(g.v)
        for i in range(12):
            t0, t1 = i / 12, (i + .86) / 12
            p = lambda t, s: (X(x0) + (x1 - X(x0)) * t + s, d + w * .5 + (d1 - d - w * .5) * t, wz + h + .05 + (z1 - wz - h) * t)
            g.poly([p(t0, -.34), p(t0, .34), p(t1, .34), p(t1, -.34)], wood('#b89a70'))
        for s in (-.36, .36):
            g.tube([p(0, s), p(1, s)], .03, wood('#7a5a40'), 5)
            g.tube([(q[0], q[1], q[2] + .8) for q in (p(0, s), p(1, s))], .016, steel(), 5)
            for t in (0, .5, 1):
                q = p(t, s)
                g.tube([q, (q[0], q[1], q[2] + .8)], .014, steel(), 5)
    g.build()
    return d, wz + h


def flood_marks(K, u, marks=((196, '1953'), (205, '1931')), d=0., staff=True, y=214):
    """the town remembers its floods: a cut line and a plate for each year at its screen line on a wall at depth d, with a tide staff beside them"""
    x, g = X(u), G('flood marks')
    for yy, t in marks:
        z = Z(yy, d)
        g.box(x - .42, x + .42, d - .02, d, z - .012, z + .012, flat('#2c6a9a', .5))
        g.box(x - .30, x + .30, d - .035, d - .004, z + .03, z + .23, paint('#e8e2d2', .5, .3, .5, under='#8a4a30'))
        text(t, x, z + .13, .15, flat('#234a72'), 'AlfaSlabOne-Regular.ttf', y=d - .038, ext=.002, bev=0, name='t sharp')
        for i in range(7):
            g.tube([(x - .42 + i * .13, d - .012, z - .03), (x - .36 + i * .13, d - .012, z - .05), (x - .30 + i * .13, d - .012, z - .03)], .007, flat('#3a86b8', .5), 4)
    g.build()
    if staff:
        z0, z1 = Z(y - 4, d), Z(min(q[0] for q in marks) - 14, d)
        card(tide_scale(), x + .60, (z0 + z1) / 2, .17, z1 - z0, d - .03, name='card sharp')


@art2d.cached
def tide_scale(n=8, c='#f0e8d4', ink='#1c1a22'):
    """picture of a tide staff: black and white teeth with figures"""
    from PIL import Image, ImageDraw
    im = Image.new('RGBA', (70, n * 56), c)
    d = ImageDraw.Draw(im)
    for i in range(n):
        y = i * 56
        for j in range(5):
            if j % 2 == 0:
                d.rectangle((0, y + j * 11, 24 if j else 34, y + j * 11 + 10), fill=ink if i % 2 else '#b8302a')
        d.text((36, y + 4), str(n - i), font=art2d.font('BebasNeue-Regular.ttf', 50), fill=ink)
    d.rectangle((0, 0, 69, n * 56 - 1), outline=ink, width=3)
    return im


# ================================================================================================= the other side of a canal
def _fp(c, *_):
    """lean paint for things far away (the full paint() has some thirty nodes); takes the same arguments"""
    return _farpaint(c)


@cached
def _farpaint(c):
    s = Sh('far paint')
    p = s.pos()
    n = s.noise(p, 2.6, 3, .6)
    return s.pbr(s.mix(s.smooth(n, .34, .70), lin(shade(c, -.13)), lin(shade(c, .06))), .5)


WALLS = ['#c4604a', '#e2b45c', '#8db0a2', '#ece0c8', '#b4525a', '#7c9cb6', '#dc8e5c', '#a87a94', '#a9b878', '#94503e', '#d9a08a']
_SIDE = dict(
    step=lambda W, h: [(W * .5, 0)] + [q for i in range(4) for q in ((W * (.5 - i * .1), h * (i + 1) / 4.6), (W * (.5 - (i + 1) * .1), h * (i + 1) / 4.6))] + [(W * .1, h)],
    bell=lambda W, h: [(W * (.5 - .28 * (t * t * (3 - 2 * t))), h * .74 * t) for t in (i / 8 for i in range(9))] + [(W * .22 * math.cos(a), h * (.74 + .26 * math.sin(a))) for a in (.4, .8, 1.2, 1.5)],
    neck=lambda W, h: [(W * .5, 0), (W * .5, h * .08), (W * .27, h * .10), (W * .27, h * .80), (W * .32, h * .82), (W * .32, h * .87), (W * .02, h)],
    plain=lambda W, h: [(W * .5, 0), (W * .06, h * .95), (W * .06, h)],
    spout=lambda W, h: [(W * .5, 0), (W * .14, h * .76), (W * .14, h)],
    cornice=lambda W, h: [(W * .5, 0), (W * .5, h)])


def _window(g, r, e, x, z, w, h, y, fr, sill, lit, warm=('#ffc874', '#ffb45c', '#ffe0a8')):
    """window of a house across the water: frame standing proud, pane with a streak of sky, curtains, bars; z = lower edge"""
    a, b, t, on = x - w / 2, x + w / 2, z + h, r.random() < lit
    if on:
        g.quad(a, b, z, t, y - .006, emit(r.choice(warm), 1.2, r.choice([1.0, 1.4, 1.8])))
    else:
        g.quad(a, b, z, t, y - .006, flat('#2c3d50', .3, .5))
        q = r.uniform(.25, .6)
        g.poly([(a, y - .009, t), (a, y - .009, z + h * q), (b, y - .009, z + h * (q + .32)), (b, y - .009, t)], flat(r.choice(['#7fa4bc', '#8fb4c4', '#6d8ea8']), .3, .4))
    s, cl = r.random(), cloth(r.choice(['#f0e8da', '#e8dcc8', '#d86a54', '#e8c878', '#a8c0b8', '#d8a8a8']))
    if s < .42:
        for sd in (-1, 1):
            o = x + sd * w / 2
            g.poly([(o, y - .014, t), (o - sd * w * .40, y - .014, t), (o - sd * w * .22, y - .014, z + h * .4), (o - sd * w * .16, y - .014, z), (o, y - .014, z)][::sd], cl)
    elif s < .62:
        g.quad(a, b, z, z + h * r.uniform(.38, .52), y - .014, cl)
    elif s < .74:
        g.quad(a, b, t - h * r.uniform(.2, .55), t, y - .014, cloth('#e0cfa8'))
    elif s < .84:
        g.leaves(x, y - .05, z + .02, w * .3, h * .35, leaf(), 7, .07)
    f = .055 * e / .36
    for q in ((a - f, a, z - f, t + f), (b, b + f, z - f, t + f), (a, b, t, t + f), (a, b, z - f, z)):
        g.box(q[0], q[1], y - .045 * e / .36, y, q[2], q[3], fr, skip='kb')
    g.box(a, b, y - .030, y - .015, z + h * .60, z + h * .60 + f * .55, fr, skip='kb')
    g.box(x - f * .25, x + f * .25, y - .028, y - .015, z, t, fr, skip='kbt')
    g.box(a - f * 1.6, b + f * 1.6, y - .075, y, z - f * 1.7, z - f, sill, skip='kb')


def canal_house(g, x, r, k=.36, y=0., w=56, top=30, z=0., gable=None, c=None, trim=CREAM, lit=.15, shop=None, hoist=None, shutters=None, water=None, balcony=None, roof=None, door=True, **o):
    """one narrow house with its gable to the water: gable = step, bell, neck, plain, spout or cornice; top = screen line of its peak; z = ground level there (metres), y = depth. shop = words over the ground floor, water = depth of a boat door standing in the water. Also works in skyline.Strip: st.row(wt.canal_house, (46, 70), k=.36, top=(20, 50))"""
    W, e = w / core.S, k
    gable = gable or r.choice(['step', 'bell', 'neck', 'plain', 'spout', 'cornice', 'step', 'bell'])
    H = Z(top, y) - z
    gh = min(H * .42, W * dict(step=.86, bell=.80, neck=.90, plain=.86, spout=.82, cornice=.16)[gable])
    body, col = H - gh, c or r.choice(WALLS)
    wall = o.get('mat') or (brick(col, hexmix(col, '#3a2028', .28), hexmix(col, '#e8dcc8', .5), w=.115, h=.045, grime=.45, bump=.4, tone=.15) if (r.random() < .5 and col not in ('#ece0c8', '#8db0a2', '#7c9cb6')) else stucco(col, .45, .25, hexmix(col, '#8a6a58', .5), .12))
    tr, fr, dk = stone(trim, grime=.45, edgewear=False), _fp('#f4eee2', .5, .1, .3), flat('#1a161e')
    half = _SIDE[gable](W, gh)
    pts = [(x - W / 2, z - (water or .2)), (x + W / 2, z - (water or .2))] + [(x + a, z + body + b) for a, b in half] + [(x - a, z + body + b) for a, b in reversed(half)]
    g.slab(pts, y, y + .14, wall)
    q = .024 * e / .36
    # edge of the gable
    if gable == 'step':
        for a, b in half[2::2]:
            for sd in (-1, 1):
                cx = x + sd * (a + W * .05)
                g.box(cx - W * .058, cx + W * .058, y - .05, y + .16, z + body + b, z + body + b + q * 1.8, tr, skip='b')
        g.box(x - W * .12, x + W * .12, y - .06, y + .17, z + H, z + H + q * 2, tr)
        g.lathe([(q, 0), (q * 1.8, q * 2), (q * .6, q * 5), (0, q * 7)], x, y + .06, z + H + q * 2, tr, 8)
    elif gable == 'cornice':
        g.box(x - W / 2 - .05, x + W / 2 + .05, y - .15, y + .16, z + H - q * 3.4, z + H, tr)
        g.box(x - W / 2 - .02, x + W / 2 + .02, y - .10, y, z + H - q * 5.4, z + H - q * 3.4, tr, skip='k')
        n = max(4, int(W / .26))
        for i in range(n + 1):
            u = x - W / 2 + .04 + (W - .08) * i / n
            g.box(u - .025, u + .025, y - .13, y, z + H - q * 7.5, z + H - q * 3.4, tr, skip='k')
    else:
        for sd in (-1, 1):
            g.tube([(x + sd * a, y - .012, z + body + b) for a, b in half], q * 1.15, tr, 6)
        if gable == 'neck':
            for sd in (-1, 1):                                                     # scrolls beside the neck
                cx = x + sd * W * .5
                g.poly([(cx, y - .03, z + body + gh * .08)] + [(x + sd * W * (.27 + .23 * (1 - math.sin(t))), y - .03, z + body + gh * (.10 + .46 * (1 - math.cos(t)))) for t in (i * .262 for i in range(7))] + [(x + sd * W * .27, y - .03, z + body + gh * .10)], tr)
                _torus(g, x + sd * W * .43, y - .035, z + body + gh * .17, W * .042, q * .8, tr, 12, 5)
            g.box(x - W * .33, x + W * .33, y - .08, y, z + body + gh * .80, z + body + gh * .87, tr)
        if gable in ('bell', 'neck'):
            _dome(g, x, y - .02, z + H, W * .09, tr, 8, W * .10, .05)
    # roof and chimney behind the gable
    tile = roof or tiles(r.choice(['#a8553c', '#b4603e', '#5a5a68', '#8a4a3c', '#6a6470']), .09, .075, '#3a2a2a', .75, .4)
    dp, rh = r.uniform(1.1, 1.7) * e / .36, gh * (.78 if gable != 'cornice' else 0) + (.9 * W * .5 if gable == 'cornice' else 0)
    if gable == 'cornice':
        g.poly([(x - W / 2, y + .16, z + H), (x + W / 2, y + .16, z + H), (x + W * .40, y + .55, z + H + rh * .7), (x - W * .40, y + .55, z + H + rh * .7)], tile)
        g.box(x - W * .11, x + W * .11, y + .20, y + .5, z + H, z + H + rh * .52, fr)
        g.quad(x - W * .075, x + W * .075, z + H + rh * .10, z + H + rh * .40, y + .195, flat('#33465a', .3, .5))
        g.prism([(y + .16, z + H + rh * .50), (y + .56, z + H + rh * .50), (y + .56, z + H + rh * .70)], x - W * .14, x + W * .14, tile)
    else:
        for sd in (-1, 1):
            g.poly([(x + sd * W / 2, y + .14, z + body), (x, y + .14, z + body + rh), (x, y + dp, z + body + rh), (x + sd * W / 2, y + dp, z + body)][::sd], tile)
    cx, ch = x + r.choice([-1, 1]) * W * r.uniform(.24, .32), z + body + (gh * .55 if gable != 'cornice' else rh * .7)
    g.box(cx - .09, cx + .09, y + .62, y + .85, ch - .3, ch + r.uniform(.42, .6), brick('#8a4a3c', '#6a3a34', w=.11, h=.045))
    for i in (-1, 1):
        g.lathe([(.032, 0), (.026, .12), (0, .12)], cx + i * .045, y + .73, ch + .42, flat('#a8583c'), 7)
    # floors
    lo = 1.12 * e / .36 * (.92 if body < 2.2 else 1.)
    n = max(1, round((body - lo) / (.96 * e / .36)))
    fh = (body - lo) / n
    nc = 2 if W < 1.62 * e / .36 else 3 if W < 2.6 * e / .36 else 4
    cw, ww = W * .90 / nc, min(.34 * e / .36, W * .90 / nc * .60)
    store = gable in ('spout', 'plain') and W > 1.5 and r.random() < .75
    sh = shutters if shutters is not None else (r.choice([None, None, '#2f6a4c', '#a8382e', '#28506a', '#3a5a44']) if not store else None)
    if sh:
        ww *= .82
    fl = n + (1 if gable != 'cornice' and gh > .8 else 0)
    for i in range(fl):
        z0, attic = z + lo + i * fh, i == n
        wh = fh * (.62 - .05 * i) if not attic else min(fh * .5, gh * .34)
        cols = range(nc) if not attic else [q for q in range(2)] if gable in ('step', 'plain', 'bell') and W > 1.7 and not store else [.5]
        for j in cols:
            u = x - W * .45 + cw * (j + .5) if not attic else (x + (j - .5) * W * (.30 if len(list(cols)) > 1 else 0.))
            v = z0 + fh * .20 if not attic else z + body + gh * .10
            if store and (attic or (nc == 3 and j == 1) or (nc == 2 and j == 0 and False)):
                _hatch(g, r, e, x, v - fh * .08, ww * 1.5, wh * 1.18, y, sh or r.choice(['#2f5a4a', '#7a2e2a', '#33506a', '#5a4030']), tr)
                continue
            _window(g, r, e, u, v, ww * (1. if not attic else .85), wh, y, fr, tr, lit)
            if sh and not attic:
                for sd in (-1, 1):
                    sx, m = u + sd * ww * .84, _fp(sh, .5, .3, .5)
                    g.box(sx - ww * .25, sx + ww * .25, y - .035, y - .003, v - .02, v + wh + .02, m, skip='k')
                    g.box(sx - ww * .17, sx + ww * .17, y - .042, y - .035, v + wh * .08, v + wh * .45, _fp(shade(sh, .18), .5, .2, .4), skip='k')
                    g.box(sx - ww * .17, sx + ww * .17, y - .042, y - .035, v + wh * .53, v + wh * .92, _fp(shade(sh, .18), .5, .2, .4), skip='k')
        if i == 0 and r.random() < .7:
            g.box(x - W / 2, x + W / 2, y - .03, y, z0 - .02, z0 + .03, tr, skip='k')
    if gable in ('bell', 'neck', 'step') and r.random() < .5:                       # year stone without a year, a round light
        g.lathe([(W * .055, 0), (W * .055, -.03), (W * .035, -.03), (W * .035, -.005), (0, -.005)], x, y, z + body + gh * .72, tr, 12, 'y')
        g.lathe([(W * .036, 0), (0, 0)], x, y - .008, z + body + gh * .72, dk, 10, 'y')
    # ground floor
    g.box(x - W / 2 - .01, x + W / 2 + .01, y - .035, y, z - .2, z + .17 * e / .36, stone('#8a8480', grime=.6, edgewear=False), skip='kb')
    if water:
        _boat_door(g, r, e, x, z, W, lo, y, water, tr)
    else:
        side = r.choice([-1, 1])
        dx, dw, dh = x + side * W * .30, .30 * e / .36, .74 * e / .36
        if door:
            dc = r.choice(['#2f6a4c', '#a8382e', '#28506a', '#6a2a3a', '#d8a83a'])
            g.box(dx - dw / 2 - .04, dx + dw / 2 + .04, y - .05, y, z, z + dh + .24, tr, skip='kb')
            g.quad(dx - dw / 2, dx + dw / 2, z + .08, z + dh, y - .054, _fp(dc, .4, .2, .4))
            for q0, q1 in ((.14, .38), (.46, .92)):
                g.quad(dx - dw * .33, dx + dw * .33, z + dh * q0, z + dh * q1, y - .058, _fp(shade(dc, .2), .4, .1, .3))
            g.quad(dx - dw / 2, dx + dw / 2, z + dh + .03, z + dh + .19, y - .054, emit('#ffd9a0', 1., 1.6) if r.random() < .5 else flat('#5a7a90', .3, .5))
            g.box(dx - dw * .8, dx + dw * .8, y - .24, y - .03, z - .1, z + .08, tr)
            g.box(dx - dw * .95, dx + dw * .95, y - .36, y - .2, z - .1, z + .03, tr)
        x0, x1 = (x - W * .44, dx - dw * .95) if side > 0 else (dx + dw * .95, x + W * .44)
        if shop:
            cx, sw = (x0 + x1) / 2, x1 - x0
            g.box(x0, x1, y - .05, y, z + .12, z + dh + .14, _fp(o.get('shop_c') or r.choice(['#2f5a4a', '#7a2e2a', '#28506a', '#4a3040']), .5, .2, .4), skip='kb')
            g.quad(x0 + .06, x1 - .06, z + .22, z + dh + .06, y - .054, emit('#ffdca0', 1.2, 1.7) if not core.K.asleep else flat('#22384a', .2, .5))
            for i in range(max(3, int(sw / .13))):
                q = x0 + .12 + r.random() * (sw - .24)
                g.box(q - .035, q + .035, y - .062, y - .056, z + .22, z + .22 + r.uniform(.07, .26), flat(r.choice(['#a8382e', '#d8a83a', '#3a6a8a', '#e8dcc8', '#4a7a4a'])), skip='k')
            for i in range(1, 3):
                g.box(x0 + sw * i / 3 - .012, x0 + sw * i / 3 + .012, y - .07, y - .05, z + .22, z + dh + .06, fr, skip='k')
            bg = o.get('shop_c') or r.choice(['#e8d8b0', '#f0e6d0', '#d8a83a'])
            g.box(x - W * .47, x + W * .47, y - .09, y - .0, z + dh + .22, z + dh + .50, _fp(bg, .5, .1, .3))
            text(shop, x, z + dh + .36, .17, flat(INK_ if bg != '#7a2e2a' else CREAM), r.choice(['BebasNeue-Regular.ttf', 'AlfaSlabOne-Regular.ttf', 'Rye-Regular.ttf']), y=y - .094, ext=.002, bev=0, width=min(W * .84, len(shop) * .125), name='t sharp')
            if r.random() < .75:
                c1 = r.choice(['#c8402e', '#2f7a5a', '#2c62a0', '#d8902a'])
                n_ = 8
                for i in range(n_):
                    u0, u1 = x0 - .03 + (sw + .06) * i / n_, x0 - .03 + (sw + .06) * (i + 1) / n_
                    m = cloth(c1 if i % 2 else CREAM)
                    g.poly([(u0, y - .42, z + dh - .06), (u1, y - .42, z + dh - .06), (u1, y - .06, z + dh + .18), (u0, y - .06, z + dh + .18)], m)
                    g.poly([(u0, y - .42, z + dh - .06), ((u0 + u1) / 2, y - .42, z + dh - .15), (u1, y - .42, z + dh - .06)][::-1], m)
        else:
            m_ = 1 if x1 - x0 < .8 * e / .36 else 2
            for j in range(m_):
                _window(g, r, e, x0 + (x1 - x0) * (j + .5) / m_, z + .32 * e / .36, ww * 1.05, .52 * e / .36, y, fr, tr, lit * 1.5)
    # beam, balcony
    if hoist or (hoist is None and (store or r.random() < .35) and gable != 'cornice'):
        zb = z + H - gh * (.10 if gable in ('step', 'bell') else .16)
        g.box(x - .035, x + .035, y - .52, y + .02, zb - .05, zb + .03, wood('#5a4236', along='y'))
        g.tube([(x, y - .47, zb - .05), (x, y - .47, zb - .30)], .008, flat('#d8c8a0'), 4)
        _torus(g, x, y - .47, zb - .335, .028, .008, iron(), 10, 4)
    if balcony or (balcony is None and not store and r.random() < .22 and n >= 1):
        zb, bw = z + lo + fh * .10, W * .36
        g.box(x - bw, x + bw, y - .40, y, zb - .05, zb, tr)
        I = iron()
        for t in (.30, .14):
            g.tube([(x - bw, y - .02, zb + t), (x - bw, y - .38, zb + t), (x + bw, y - .38, zb + t), (x + bw, y - .02, zb + t)], .009, I, 4)
        for i in range(9):
            g.tube([(x - bw + bw * i / 4, y - .38, zb), (x - bw + bw * i / 4, y - .38, zb + .30)], .006, I, 4)
        for i in range(3):
            q = x - bw * .8 + r.uniform(0, 1.6) * bw
            g.leaves(q, y - .36, zb + .22, .10, .16, leaf(), 9, .06)
            for _ in range(3):
                _dome(g, q + r.uniform(-.09, .09), y - .43, zb + r.uniform(.24, .38), .022, flat(r.choice(['#e85a5a', '#f0c040', '#f4e0f0'])), 5)
    return body


def _hatch(g, r, e, x, z, w, h, y, c, tr):
    """loading doors of a warehouse, one of them open"""
    m, pn = _fp(c, .5, .3, .5), _fp(shade(c, -.25), .5, .2, .5)
    g.box(x - w * .56, x + w * .56, y - .04, y, z - .03, z + h + .03, tr, skip='kb')
    g.quad(x - w / 2, x + w / 2, z, z + h, y - .044, flat('#1e1a24'))
    if r.random() < .5:
        for sd in (-1, 1):
            g.box(x + sd * w * .54, x + sd * w * .98, y - .07, y - .045, z, z + h, m, skip='k')
            g.box(x + sd * w * .60, x + sd * w * .92, y - .078, y - .07, z + h * .1, z + h * .9, pn, skip='k')
        for i in range(3):
            _dome(g, x + (i - 1) * w * .27, y - .05, z, w * .15, cloth(r.choice(['#b0a080', '#9a8a6a', '#c0b49a'])), 7, h * r.uniform(.24, .36), .02)
    else:
        for sd in (0, 1):
            g.box(x - w / 2 + sd * w / 2 + .008, x + sd * w / 2 - .008, y - .066, y - .045, z, z + h, m, skip='k')
            for q in (.25, .75):
                g.box(x - w / 2 + sd * w / 2, x + sd * w / 2, y - .074, y - .066, z + h * q - .02, z + h * q + .02, iron(), skip='k')


def _boat_door(g, r, e, x, z, W, lo, y, deep, tr):
    """arched door at water level with a boat's nose looking out"""
    w, h, zb = min(W * .34, .52 * e / .36), .62 * e / .36, z - deep
    g.quad(x - w, x + w, zb, z + h - w * .5, y - .012, flat('#0e0c14'))
    g.slab([(x - w, z + h - w * .5)] + [(x - w * math.cos(t), z + h - w * .5 + w * .6 * math.sin(t)) for t in (i * math.pi / 10 for i in range(11))][::-1], y - .012, y - .002, flat('#0e0c14'))
    for i in range(9):
        t0, t1 = i * math.pi / 9 + .02, (i + 1) * math.pi / 9 - .02
        g.poly([(x - (w + q) * math.cos(t), y - .05, z + h - w * .5 + (w * .6 + q) * math.sin(t)) for q, t in ((.0, t0), (.09, t0), (.09, t1), (.0, t1))][::-1], tr)
    c = r.choice(['#2f6a4c', '#28506a', '#a8382e'])
    for sd in (-1, 1):
        g.poly([(x + sd * w, y - .02, zb), (x + sd * w * 1.5, y - .45, zb), (x + sd * w * 1.5, y - .45, z + h - w * .45), (x + sd * w, y - .02, z + h - w * .45)][::sd], _fp(c, .5, .3, .6))
        g.box(x + sd * (w + .10), x + sd * (w + .13), y - .012, y, zb, z + h - w * .5, tr, skip='k')
    g.prism([(y - .55, zb + .02), (y - .01, zb - .05), (y - .01, zb + .16), (y - .55, zb + .24)], x - w * .30, x + w * .30, _fp('#e8dcc4', .5, .3, .5))


def _tree(g, r, x, y, z, h, k=.36):
    """canal elm: slim stem, airy crown in clumps"""
    e = k / .36
    g.tube([(x, y, z), (x + .02, y, z + h * .35), (x - .04, y, z + h * .62)], [.055 * e, .045 * e, .03 * e], wood('#6a5444', along='z'), 7)
    m = leaf('#4c8246', '#93b45a')
    for i in range(9):
        a, q = i * 2.4, .30 * h * math.sqrt(i / 9.)
        cx, cz = x + q * math.cos(a), z + h * .70 + q * .72 * math.sin(a)
        if i < 5:
            g.tube([(x - .01, y, z + h * .45), (cx, y, cz - .05)], .014 * e, wood('#6a5444', along='z'), 4)
        g.leaves(cx, y + r.uniform(-.1, .1), cz - h * .10, h * .15, h * .22, m, 62, .080 * e)


def _lamp(g, x, y, z, h, k=.36, c='#2f4a44'):
    m, e = _fp(c, .4, .2, .4), k / .36
    g.lathe([(.035 * e, 0), (.03 * e, .10 * e), (.014 * e, .14 * e), (.011 * e, h * .84), (.03 * e, h * .86), (.03 * e, h * .87)], x, y, z, m, 8)
    g.lathe([(.022 * e, h * .87), (.045 * e, h * .97), (0, h * .97)], x, y, z, emit('#ffe6b4', 3, 2.2), 6)
    g.lathe([(.055 * e, h * .97), (.012 * e, h * 1.03), (0, h * 1.05)], x, y, z, m, 6)


def _street_light(K, x, y, z, line):
    """a lamp of the far quay at night: it lights the houses behind it and lies as a stripe on the water, whose far edge is `line`"""
    if K.asleep:
        light('POINT', (x, y - .10, z), 15, '#ffb860', .08)
        trail(U(x), line + 1.5, line + 50 + (int(U(x)) * 7) % 13, 9.)


def far_bank(K, u0, u1, y=150, k=.36, wall=1.35, street=3.4, w=(46, 66), top=(12, 48), gaps=(), shops=('BARBER', 'SAIL LOFT', 'TEA ROOM', 'NET & TWINE', 'ROOMS', "PELL'S CLOCKS"), lit=.12, trees=1., boats=1., cars=1., people=True, sofa=True, water=.16, name='bank'):
    """the other side of a canal: quay wall with steps, rings and boats, a street with trees, lamps, bikes and people, and a row of narrow painted houses. y = waterline there, k = size (.36: a person is 17 units tall), top = range of the roof lines, wall and street in metres before scaling, gaps = [(x0, x1)] without houses, water = share of houses that stand in the canal with a boat door, sofa = one is being hoisted up a front (swings in the game). Returns (depth of the house fronts, street level)"""
    r = random.Random(K.rng.random())
    wz, zq = _wz(K), _wz(K) + wall * k
    d = D(y, wz)
    df = d + street * k
    a, b = _ends(K, u0, u1)
    quay_wall(K, u0, u1, y, wall * k, k, rings=[u for u in range(int(u0) + 22, int(u1), 74)], steps=[u for u in range(int(u0) + 118, int(u1) - 30, 330)], ladders=[u for u in range(int(u0) + 60, int(u1), 210)], drains=[u for u in range(int(u0) + 196, int(u1), 260)], floor_=.3)
    g = G('far street')
    g.quadz(a, b, d + .02, df + 1.6, zq, cobble('#b0a494', .12, .085, .15, .3))
    g.quadz(a, b, df - .55 * k / .36, df + 1.6, zq + .015, slabs('#c0b4a2', .35, .5, .1))
    g.box(a, b, df - .57 * k / .36, df - .53 * k / .36, zq - .05, zq + .018, stone('#d0c6b4'))
    g.build()
    u, i, signs, last, hung = u0 - r.uniform(0, 20), 0, list(shops), None, not sofa
    while u < u1:
        q = r.uniform(*w)
        skip = [p for p in gaps if p[0] - 4 < u + q * .5 < p[1] + 4]
        if skip:
            u = max(u + 4, skip[0][1])
            continue
        kind = r.choice([t for t in ('step', 'bell', 'neck', 'plain', 'spout', 'cornice', 'step', 'bell') if t != last])
        tp = r.uniform(*top) + (14 if kind == 'cornice' else 0)
        wet = r.random() < water and i > 0
        g = G('canal house')
        yy = df + r.uniform(-.05, .10) if not wet else d + .06
        shop = signs.pop(0) if signs and not wet and i % 2 == 1 else None
        up = not hung and not wet and u > u0 + (u1 - u0) * .3
        canal_house(g, X(u + q / 2), r, k, yy, q - .6, tp, zq, kind, WALLS[(i * 7 + int(r.random() * 2)) % len(WALLS)], lit=lit, shop=shop, water=wall * k if wet else None, hoist=True if up else None, balcony=False if up else None, door=not wet)
        g.build()
        if up:
            hung = True
            _sofa(K, name + '_sofa', X(u + q / 2), yy - .47 * 1., Z(tp, yy) - .5 * k / .36, k)
        last, u, i = kind, u + q, i + 1
    g, h = G('far quay things'), G('far trees noink')
    x = a + r.uniform(.5, 1.5)
    while x < b:
        t, open_ = r.random(), not any(X(p[0]) < x < X(p[1]) for p in gaps)
        if t < .30 * trees:
            _tree(h, r, x, d + .62 * k / .36, zq, r.uniform(1.7, 2.3) * k / .36, k)
            if r.random() < .6:
                n0 = len(g.v)
                st.bike(g, 0, 214, .1, r.choice(['#3a8a9a', '#a8382e', '#2a2a30', '#d8a83a']))
                _size(g, n0, k, 0, 0, 0, (x + .16, d + .40 * k / .36, zq))
        elif t < .55:
            _lamp(g, x, d + .2, zq, 1.25 * k / .36, k)
            _street_light(K, x, d + .2, zq + 1.16 * k / .36, y)
        elif t < .72 and cars and open_:
            n0 = len(g.v)
            kp.car(g, 0., 0., r.choice(['#c8483a', '#3a6a9a', '#e0c878', '#8aa8a0', '#d8d4c8', '#4a5a4a']), flip=r.choice([-1, 1]))
            _size(g, n0, k * .96, 0, 0, 0, (x + .4, d + .5 * k / .36, zq))
            x += 1.1
        elif t < .9 and people:
            who = (r.choice(['towna', 'townb', 'townc', 'townd']), x, d + r.uniform(.3, .9) * k / .36, zq, 'idle', r.randrange(4), r.random() < .5, .3)
            dress = r.randrange(1, 9)
            if not K.asleep:
                person(*who, k=k, dress=dress)
        else:
            for j in range(3):
                g.lathe([(.03, 0), (.028, .24), (.034, .25), (.034, .27), (0, .29)], x + j * .34, d + .14, zq, _fp('#7a3a34', .5, .3, .5), 7)
        x += r.uniform(.8, 1.9) * k / .36
    if K.asleep:                                                                   # by day nobody sees how many lamps there are
        for i in range(int(u0) // 62, int(u1) // 62 + 1):
            u = i * 62 + 14 + (i * 37) % 23
            if max(u0, 0) + 8 < u < u1 - 8 and not any(p[0] - 6 < u < p[1] + 6 for p in gaps):
                _lamp(g, X(u), d + .16, zq, 1.25 * k / .36, k)
                _street_light(K, X(u), d + .16, zq + 1.16 * k / .36, y)
    g.build()
    h.build()
    n = int((u1 - u0) / 120 * boats)
    for j in range(n):
        u = u0 + (u1 - u0) * (j + r.uniform(.2, .8)) / n
        rowboat(K, u, y + 2.2, c=r.choice(['#3a7a8a', '#c8503c', '#e8dcc4', '#4a7a4a', '#d8a83a']), label=None, k=k * 1.1, oars=r.random() < .5, cover=r.random() < .4, flip=r.random() < .5)
    foam(K, u0, u1, y + 1.2, .05, gaps=.8)
    return df, zq


def _sofa(K, name, x, y, z, k=.36):
    """moving day: a sofa on the rope of the hoist beam"""
    r, e = R(), k / .36
    with grab() as o:
        g = G('sofa')
        m, L = cloth('#c8503c'), Z(SY(z, y) + 33, y) - z
        g.tube([(x, y, z), (x, y, z + L + .34 * e)], .009 * e, flat('#e0d0a8'), 5)
        q = z + L
        for sd in (-1, 1):
            g.tube([(x, y, q + .34 * e), (x + sd * .24 * e, y - .02, q + .14 * e), (x + sd * .24 * e, y - .02, q - .06 * e)], .006 * e, flat('#e0d0a8'), 4)
            g.box(x + sd * .27 * e, x + sd * .36 * e, y - .13 * e, y + .13 * e, q - .06 * e, q + .12 * e, m)
        g.box(x - .30 * e, x + .30 * e, y - .13 * e, y + .13 * e, q - .06 * e, q + .05 * e, m)
        g.box(x - .30 * e, x + .30 * e, y + .06 * e, y + .13 * e, q, q + .20 * e, cloth('#d86a50'))
        for sd in (-1, 1):
            g.box(x + sd * .28 * e - .015, x + sd * .28 * e + .015, y - .1 * e, y - .07 * e, q - .11 * e, q - .06 * e, wood('#5a3a2a'))
        g.build()
    K.sprite(name, 'sway', U(x), SY(z, y), o, amp=1.6, speed=.7)


# ================================================================================================= boats
def rock(K, name, u, y, objs, tilt=1.1, dz=.025, frames=6, fps=4, low=10):
    """lets a moored boat rock picture by picture, with its reflection and whatever stands in front of it (railing, piles). For things up to 115 units long; low = how far down the reflection is redrawn"""
    piv, base = Vector((X(u), D(y, _wz(K)), _wz(K))), [(o, o.matrix_basis.copy()) for o in objs]
    b = geo.bounds(objs, 1.)

    def pose(i):
        t = math.sin((2 * i / (frames - 1) - 1) * math.pi / 2)
        M = Matrix.Translation(piv + Vector((0, 0, dz * t))) @ Matrix.Rotation(math.radians(tilt) * t, 4, 'Y') @ Matrix.Translation(-piv)
        for o, m in base:
            o.matrix_basis = M @ m
    K.anim(name, (b[0] - 1, b[1] + 1, b[2] - 1, b[3] + low), frames, fps, pose, mode='pingpong')
    return objs


def afloat(K, name, u, y, objs, to=(6, 0), period=24., bob=(.8, 4.4, .8), shadow=True, **more):
    """lets a finished thing float free: objs (from grab) become a drifting picture whose waterline middle is (u, y). Its mirror image and a dark patch stay in the painted water. Pictures are drawn over the base: nothing baked may stand in front of it (else use rock)"""
    b = geo.bounds(objs, 0.)
    for o in objs:
        if o.type != 'LIGHT':
            q = o.copy()
            q.visible_camera = q.visible_diffuse = q.visible_shadow = q.visible_transmission = False
            q.visible_glossy, q.pass_index = True, 0
            bpy.context.scene.collection.objects.link(q)
    if shadow:
        z, g = _wz(K) + .006, G('boat shade noink flat')
        cx, w, d = (X(b[0]) + X(b[1])) / 2, (X(b[1]) - X(b[0])) * .47, D(y, _wz(K))
        g.poly([(cx + w * math.cos(t), d + .15 + .42 * math.sin(t), z) for t in (i * math.pi / 12 for i in range(24))], _shade())
        g.build()
    K.sprite(name, 'drift', u, y, objs, to=list(to), period=period, bob=list(bob), **more)
    return objs


@cached
def _shade():
    s = Sh('water shade')
    return s.pbr(lin('#08181c'), .5, alpha=.5, spec=.2)


def _launch(K, name, how, u, y, objs, **mv):
    if not name:
        return objs
    return (rock if how == 'rock' else afloat)(K, name, u, y, objs, **mv)


class _Hull:
    """boat hull round the origin, cut off at the waterline z = 0, bow to the right. L long, B wide, H freeboard; pt(t, side) = gunwale point at t 0 (stern) .. 1 (bow)"""

    def __init__(s, g, L, B, H, mat, band=None, boot='#3a2a30', sheer=.35, rake=.55, stern=.62, flare=.16, strakes=4, n=18, rim=None, inner=None, deck=None, low=.10):
        s.L, s.B, s.H, s.sheer, s.rake, s.st = L, B, H, sheer, rake, stern
        cols = [band or mat] + [mat] * (strakes - 1) + [paint(boot, .6, .3, .5)]
        lev = [i / strakes * .90 for i in range(strakes + 1)] + [1.]

        def skin(t, f, sd):
            x0, y0, z0 = s.pt(t, sd)
            return (x0 - (rake * H * t ** 5 - .12 * H * (1 - t) ** 6) * f, y0 * (1 - flare * f ** 1.4), z0 * (1 - f))
        for sd in (-1, 1):
            for j in range(len(lev) - 1):
                lap = .014 * (1 if j < len(lev) - 2 else 0)
                b = len(g.v)
                for i in range(n + 1):
                    p, q = skin(i / n, lev[j], sd), skin(i / n, lev[j + 1], sd)
                    g.v += [p, (q[0], q[1] + sd * lap, q[2])]
                for i in range(n):
                    f = (b + 2 * i, b + 2 * i + 1, b + 2 * i + 3, b + 2 * i + 2)
                    g.face(f if sd < 0 else f[::-1], cols[j], True)
        q = [skin(0, f, sd) for sd in (-1, 1) for f in ((0, .5, 1) if sd < 0 else (1, .5, 0))]
        g.poly(q[::-1], mat)
        if deck:
            for i in range(n):
                t0, t1 = i / n, (i + 1) / n
                p = [s.pt(t0, -1), s.pt(t1, -1), s.pt(t1, 1), s.pt(t0, 1)]
                g.poly([(a[0], a[1] * .97, a[2] - low) for a in p], deck)
        if inner:
            for i in range(n):
                t0, t1 = i / n, (i + 1) / n
                for sd in (-1, 1):
                    p0, p1 = s.pt(t0, sd), s.pt(t1, sd)
                    f = [(p0[0], p0[1] * .95, p0[2] - .01), (p1[0], p1[1] * .95, p1[2] - .01), (p1[0] - .02, p1[1] * .78, .08), (p0[0] + .02, p0[1] * .78, .08)]
                    g.poly(f if sd > 0 else f[::-1], inner)
                p = [s.pt(t0, -1), s.pt(t1, -1), s.pt(t1, 1), s.pt(t0, 1)]
                g.poly([(a[0], a[1] * .80, .08) for a in p], inner)
        for sd in (-1, 1):
            g.tube([s.pt(i / n, sd) for i in range(n + 1)], .030, rim or mat, 6)
        g.tube([s.pt(0, -1), s.pt(0, 1)], .030, rim or mat, 6)
        g.tube([(s.pt(1, 1)[0] + .02, 0, s.pt(1, 1)[2] + .07), (s.pt(1, 1)[0] - rake * H + .03, 0, .0)], .035, rim or mat, 6)

    def pt(s, t, sd=-1):
        w = s.st + (1 - s.st) * math.sin(min(1., t / .42) * math.pi / 2) if t < .5 else 1 - max(0., (t - .5) / .5) ** 2.3
        h = s.H * (1 + s.sheer * max(0., t - .35) ** 2 / .42 + s.sheer * .35 * (1 - t) ** 4)
        return (-s.L / 2 + s.L * t, sd * s.B / 2 * w, h)

    def foam(s, K):
        """light line of water along the near side, part of the boat's own picture"""
        g, r, m = G('hull foam noink flat'), R(), flat('#e8f4ee', .8, .1)
        n = 26
        for i in range(n):
            if r.random() < .72:
                p, q = s.pt((i + .1) / n * .94), s.pt((i + .95) / n * .94)
                a, b = p[1] * .84 - .03, q[1] * .84 - .03
                g.poly([(p[0], a, .012), (q[0], b, .012), (q[0], b - r.uniform(.02, .07), .012), (p[0], a - r.uniform(.02, .07), .012)][::-1], m)
        g.build()


_ADV = {'I': .56, "'": .36, ' ': .5, 'M': 1.22, 'W': 1.28, 'J': .8, 'L': .86, 'N': 1.06, 'O': 1.04, 'F': .9, 'E': .9}


def _letters(h, label, t0, size, c, f=.42, flip=False, font='AlfaSlabOne-Regular.ttf'):
    """a boat's name, letter by letter along the curve of its hull h; t0 = where it begins (0 stern, 1 bow), f = how far below the gunwale"""
    x = h.pt(t0)[0]
    for q in (label[::-1] if flip else label):
        w = size * .92 * _ADV.get(q, 1.)
        p = h.pt((x + w / 2) / h.L + .5)
        if q != ' ':
            text(q, x + w / 2, p[2] * (1 - f), size, flat(c), font, y=p[1] * (1 - .10 * f) - .035, ext=.002, bev=0, name='t sharp noink')
        x += w


def rowboat(K, u, y, c='#3a7a8a', band=CREAM, label='MARIGOLD', L=3.5, oars=True, cover=False, load=None, k=1., flip=False, name=None, how='drift', z=None, **mv):
    """clinker rowing boat; y = where its near side meets the water. cover = tarpaulin over it, load = nets, crates or dog. name: it moves in the game (how = drift or rock, other options go to afloat / rock)"""
    r = R()
    with grab() as o:
        g = G('rowboat')
        h = _Hull(g, L, 1.25, .36, paint(c, .5, .45, .5, under='#a88a68'), paint(band, .5, .4, .4, under='#a88a68'), rim=wood('#c89a64'), inner=wood('#b0885c', tone=.5), strakes=4, n=16)
        if cover:
            tar = cloth(r.choice(['#5a7a6a', '#6a7a8a', '#a89868']))
            g.sheet(lambda s, t: (lambda p: (p[0], p[1] * (1 - 2 * t) * 1.03 * -1, p[2] + .03 + .16 * math.sin(math.pi * t) + .02 * math.sin(s * 40)))(h.pt(.03 + .9 * s, -1)), 22, 6, tar)
            for i in range(7):
                p = h.pt(.08 + i * .13)
                g.tube([(p[0], p[1] * 1.03, p[2] + .02), (p[0] + .02, p[1] * 1.0, p[2] - .16)], .008, manila(), 4)
        else:
            for t in (.18, .45, .70):
                p = h.pt(t)
                g.box(p[0] - .11, p[0] + .11, p[1] * .9, -p[1] * .9, p[2] - .12, p[2] - .08, wood('#c8a070', along='y'))
        if oars and not cover:
            for sd in (-1, 1):
                p, q = h.pt(.12, sd), h.pt(.80, sd)
                a, b = (p[0] - .5, p[1] * .55, p[2] + .06), (q[0] + .1, q[1] * .5, q[2] + .05)
                g.tube([a, b], .020, wood('#d8b47c'), 6)
                g.box(b[0], b[0] + .5, b[1] - .012, b[1] + .012, b[2] - .06, b[2] + .10, paint('#c8503c', .5, .3, .4))
        if load == 'nets':
            _netheap(g, h.pt(.30)[0], 0., .16, .7, .42)
        elif load == 'crates':
            for i in range(3):
                n0 = len(g.v)
                fish_box(g, h.pt(.28)[0] + i * .52, -.1 + r.uniform(-.1, .1), .12 + .22 * (i == 1), .46, .36, .22)
        elif load == 'dog':
            _dog(g, h.pt(.86)[0], 0., h.pt(.8)[2] - .02)
        g.lathe([(.10, 0), (.12, .16), (.11, .16), (.09, .02), (0, .02)], h.pt(.05)[0] + .25, .15, .10, galv(), 10)
        g.build()
        h.foam(K)
        if label:
            _letters(h, label, .12, .135, CREAM if sum(lin(c)[:3]) < .9 else '#23303c', .52, flip)
    wz = _wz(K) if z is None else z
    _put(o, X(u), D(y, wz) + .58 * k, wz, k, flip)
    return _launch(K, name, how, u, y, o, **mv)


def _dog(g, x, y, z, c='#a8713c'):
    """a dog that sits up and looks ahead"""
    m, dk = flat(c, .9), flat('#2a2028')
    g.tube([(x - .13, y, z + .06), (x - .08, y, z + .18), (x + .03, y, z + .36)], [.11, .11, .07], m, 9)
    g.ball(x + .06, y, z + .44, .085, m, 10)
    g.tube([(x + .08, y, z + .43), (x + .21, y, z + .41)], [.05, .032], m, 7)
    g.ball(x + .215, y, z + .415, .020, dk, 6)
    g.ball(x + .10, y - .07, z + .47, .012, dk, 5)
    for sd in (-1, 1):
        g.poly([(x + .02, y + sd * .07, z + .51), (x + .07, y + sd * .085, z + .48), (x + .00, y + sd * .10, z + .36)], flat(shade(c, -.35)))
        g.tube([(x + .03, y + sd * .06, z + .28), (x + .06, y + sd * .06, z)], .026, m, 6)
    g.tube([(x - .20, y, z + .05), (x - .30, y - .02, z + .12), (x - .34, y - .02, z + .24)], [.03, .024, .012], m, 6)


@cached
def netting(c='#3f8a80', cell=.075, w=.20, dirt='#c8a868'):
    """fishing net as a see-through material: diagonal meshes, `cell` metres wide"""
    s = Sh('netting')
    p = s.xyz(s.pos())
    a, b = s.add(p[0], s.mul(p[1], .6)), s.add(p[2], s.mul(p[1], .4))
    q = s.mx(s.smooth(s.absv(s.sub(s.fract(s.ma('DIVIDE', s.add(a, b), cell)), .5)), .5 - w, .5 - w * .6), s.smooth(s.absv(s.sub(s.fract(s.ma('DIVIDE', s.sub(a, b), cell)), .5)), .5 - w, .5 - w * .6))
    return s.pbr(s.mix(s.noise(s.pos(), 2.5, 3), lin(c), lin(dirt)), .9, alpha=q, spec=.1)


def _netheap(g, x, y, z, w, h, c='#3f8a80'):
    """a heap of folded net with cork floats"""
    r = R()
    for i in range(3):
        q, hh = w * (1 - i * .24) / 2, h * (.55 + i * .22)
        g.sheet(lambda u, v: (x + q * math.cos(u * 6.283) * (1 - v * .72) + .02 * math.sin(u * 40 + i), y + q * .7 * math.sin(u * 6.283) * (1 - v * .72), z + hh * math.sin(v * 1.571) + .03 * math.sin(u * 31 + v * 9 + i * 2)), 26, 5, cloth(hexmix(c, ['#1c2a2a', '#c8b080', '#2a6a70'][i], .3)) if i == 0 else netting(c, .06, .26))
    for i in range(11):
        a, v = r.uniform(3.2, 6.2), r.uniform(.1, .8)
        g.lathe([(.0, -.045), (.034, -.04), (.034, .04), (0, .045)], x + w * .47 * math.cos(a) * (1 - v * .72), y + w * .36 * math.sin(a) * (1 - v * .72), z + h * .95 * math.sin(v * 1.571) + .02, flat(r.choice(['#d8a060', '#c88848', '#e8602c'])), 7, 'x')


def fish_box(g, x, d, z, w=.60, dp=.42, h=.24, c=None, fish=True, stamp=False):
    """shallow fish box (metres); fish = heads and tails on ice"""
    r = R()
    m = paint(c or r.choice(['#6a9ab0', '#c8a868', '#a8b8b0', '#d0884a']), .6, .5, .5, under='#c0b090')
    for y0, y1 in ((d, d + .02), (d + dp - .02, d + dp)):
        for i in range(2):
            g.box(x - w / 2, x + w / 2, y0, y1, z + .01 + i * h / 2, z + h / 2 * (i + 1) - .012, m)
    for sd in (-1, 1):
        g.box(x + sd * w / 2 - .012, x + sd * w / 2 + .012, d, d + dp, z, z + h, m)
    g.box(x - w / 2, x + w / 2, d, d + dp, z, z + h * .5, flat('#6a8088'))
    if fish:
        ice(g, x - w / 2 + .02, x + w / 2 - .02, d + .02, d + dp - .02, z + h * .62, 16, .035)
        for i in range(5):
            fish_(g, x - w * .36 + w * .18 * i, d + dp * .5 + r.uniform(-.05, .05), z + h * .86, .30, r.uniform(1.2, 1.9), r.choice(FISH))


# ================================================================================================= goods
FISH = ['#8fb0c0', '#d09a8a', '#a9bcc4', '#dca68e', '#7e9cb0', '#b8a878']


def ice(g, x0, x1, d0, d1, z, n=60, s=.05, z1=None):
    """crushed ice on a slope from height z (front) to z1 (back)"""
    r, m = R(), [flat('#e6f2f8', .15, .7), flat('#c8dde8', .15, .7)]
    z1 = z if z1 is None else z1
    g.poly([(x0, d0, z - .01), (x1, d0, z - .01), (x1, d1, z1 - .01), (x0, d1, z1 - .01)], m[1])
    for _ in range(n):
        t, q = r.random(), s * r.uniform(.5, 1.)
        g.rbox(r.uniform(x0, x1), d0 + (d1 - d0) * t, z + (z1 - z) * t - q * .3, q * 1.4, q, q * .8, r.uniform(0, 3), m[r.random() < .4])


def fish_(g, x, y, z, L=.34, ang=0., c='#8fb0c0', fat=.20):
    """one fish lying on its side; ang turns it on the counter"""
    n0, m, b = len(g.v), flat(c, .22, .7), flat('#f0e8dc', .3, .5)
    w = L * fat
    g.sheet(lambda u, v: ((u - .5) * L, math.cos(v * math.pi) * w * math.sin(math.pi * min(1., u * 1.08) ** .8) ** .8 * -1, math.sin(v * math.pi) * w * .55 * math.sin(math.pi * min(1., u * 1.08) ** .8) ** .8), 8, 5, m)
    g.poly([(L * .40, 0, .012), (L * .60, -w * .95, .02), (L * .54, 0, .012), (L * .60, w * .95, .02)], m)
    g.poly([(-L * .1, -w * .8, .02), (L * .10, -w * .75, .02), (L * .12, -w * 1.25, .01)], m)
    g.ball(-L * .37, -w * .25, w * .40, L * .028, flat('#f4f0e0', .2), 6)
    g.ball(-L * .375, -w * .33, w * .44, L * .016, flat('#14121a', .2), 5)
    g.turn(ang, 0, 0, n0)
    g.shift(x, y, z, n0)


def crab(g, x, y, z, s=.13, c='#d8602e', ang=0.):
    """crab seen from above-front, s = half width in metres"""
    n0, m = len(g.v), flat(c, .4, .5)
    g.ball(0, 0, s * .3, s * .72, m, 9, rz=s * .34, ry=s * .5)
    for sd in (-1, 1):
        for i in range(3):
            a = .3 + i * .42
            g.tube([(sd * s * .55, s * (.25 - i * .28), s * .3), (sd * s * 1.0, s * (.35 - i * .36), s * .48), (sd * s * 1.3, s * (.3 - i * .42), 0)], s * .06, m, 4)
        g.tube([(sd * s * .5, -s * .4, s * .3), (sd * s * .85, -s * .75, s * .35), (sd * s * .6, -s * 1.05, s * .3)], [s * .10, s * .12, s * .09], m, 5)
        g.ball(sd * s * .48, -s * 1.12, s * .32, s * .20, m, 7, rz=s * .13)
        g.ball(sd * s * .2, -s * .5, s * .5, s * .06, flat('#14121a', .2), 5)
    g.turn(ang, 0, 0, n0)
    g.shift(x, y, z, n0)


def lobster(g, x, y, z, L=.36, ang=0., c='#a83a28'):
    """lobster lying flat, L = length in metres"""
    n0, m = len(g.v), flat(c, .4, .5)
    g.tube([(-L * .1, 0, .05), (L * .05, 0, .06), (L * .3, 0, .05), (L * .5, 0, .03)], [L * .07, L * .12, L * .09, L * .07], m, 7)
    g.poly([(L * .48, 0, .03), (L * .64, -L * .12, .03), (L * .68, 0, .03), (L * .64, L * .12, .03)], m)
    for sd in (-1, 1):
        g.tube([(0, sd * L * .1, .05), (-L * .2, sd * L * .22, .06), (-L * .36, sd * L * .15, .06)], [L * .03, L * .04, L * .05], m, 5)
        g.ball(-L * .46, sd * L * .14, .06, L * .13, m, 7, rz=L * .06, ry=L * .07)
        g.tube([(-L * .1, sd * L * .03, .06), (-L * .4, sd * L * .05, .16), (-L * .62, sd * L * .02, .14)], .005, m, 3)
    g.turn(ang, 0, 0, n0)
    g.shift(x, y, z, n0)


PRODUCE = dict(     # colours, radius in metres, height against width
    oranges=(('#f08a24', '#f59a30', '#e87a1c'), .054, 1.), apples=(('#c8302e', '#d84a3a', '#a82428'), .050, .95), pippins=(('#8ab83a', '#a4c848', '#c8c850'), .050, .95),
    lemons=(('#f0cc3a', '#f4d858', '#e8bc2a'), .046, .85), tomatoes=(('#d8382a', '#e04a34', '#c82e24'), .048, .85), plums=(('#6a2a58', '#7a3a6a', '#54244a'), .040, 1.),
    peaches=(('#f0a870', '#e8886a', '#f4bc84'), .050, 1.), potatoes=(('#b08a58', '#a07a4c', '#c09a68'), .052, .8), onions=(('#c8823a', '#b8722e', '#d8a05a'), .050, .95),
    beets=(('#8a2a4a', '#742240', '#9a3a5a'), .052, .95), eggs=(('#f0e4d0', '#e0c0a0', '#f8f0e4'), .030, 1.25), peppers=(('#d8302a', '#f0b82a', '#4a9a3a'), .056, 1.2),
    cabbages=(('#9ac870', '#7ab058', '#b4d88a'), .110, .9), melons=(('#6a9a3a', '#4f7a30', '#86ac4a'), .125, .92), pumpkins=(('#e8802a', '#d87020', '#f09a3a'), .15, .72))


def heap(g, kind, x0, x1, d0, d1, z0, z1=None, hump=.05):
    """a heap of fruit or vegetables on a slope from height z0 (front) to z1 (back), metres. kind: any of PRODUCE, or carrots, leeks, corn, bananas, grapes, pineapples"""
    r, z1 = R(), z0 if z1 is None else z1
    at = lambda x, t: z0 + (z1 - z0) * t + hump * math.sin(math.pi * min(1., max(0., (x - x0) / (x1 - x0)))) * (.4 + .6 * math.sin(math.pi * t))
    if kind in PRODUCE:
        cols, q, f = PRODUCE[kind]
        ms = [flat(c, .45, .35) for c in cols]
        nx, ny = max(1, int((x1 - x0) / (q * 1.86))), max(1, int((d1 - d0) / (q * 1.7)))
        for j in range(ny - 1, -1, -1):
            for i in range(nx + (j % 2 == 0) - 1 + (nx == 1)):
                x, t = x0 + (x1 - x0) * (i + .5 + (.5 if j % 2 == 0 and nx > 1 else 0.)) / nx, (j + .5) / ny
                x, y, z, m = min(x1 - q * .8, x) + r.uniform(-.1, .1) * q, d0 + (d1 - d0) * t, at(x, t) + r.uniform(-.12, .2) * q, r.choice(ms) if kind != 'peppers' else ms[min(2, i * 3 // nx)]
                if kind == 'pumpkins':
                    for k in range(6):
                        a = k * 1.047 + .3
                        _dome(g, x + q * .42 * math.cos(a), y + q * .42 * math.sin(a), z, q * .62, m, 8, q * f)
                    g.tube([(x, y, z + q * .6), (x + .02, y - .01, z + q * .95)], q * .12, flat('#6a7a3a'), 5)
                    continue
                _dome(g, x, y, z, q, m, 8, q * f)
                if kind == 'cabbages':
                    for a in (-2.4, -1.2, .1, 3.3):
                        g.poly([(x + q * .5 * math.cos(a), y + q * .5 * math.sin(a), z + q * .1), (x + q * 1.2 * math.cos(a - .5), y + q * 1.1 * math.sin(a - .5), z + q * .28), (x + q * 1.28 * math.cos(a), y + q * 1.2 * math.sin(a), z + q * .5), (x + q * 1.2 * math.cos(a + .5), y + q * 1.1 * math.sin(a + .5), z + q * .28)], flat('#6fa04c', .6))
                elif kind == 'melons':
                    for k in range(5):
                        a = k * .628
                        g.poly([(x + q * 1.01 * math.sin(p) * math.cos(a + s_), y + q * 1.01 * math.sin(p) * math.sin(a + s_) * -1, z + q * f * 1.01 * math.cos(p)) for p, s_ in ((1.5, -.10), (.9, -.10), (.4, 0), (.9, .10), (1.5, .10))], flat('#2f5a24', .5))
    elif kind == 'carrots':
        n = max(1, int((x1 - x0) / .16))
        for j in range(2):
            for i in range(n):
                x, y = x0 + (x1 - x0) * (i + .5) / n, d0 + (d1 - d0) * (.45 + .45 * j)
                for k in range(5):
                    q = x + (k - 2) * .030
                    g.tube([(q, y, at(q, j * .5 + .4) + .05), (q + (k - 2) * .006, y - .30, at(q, j * .5) + .03)], [.024, .007], flat(r.choice(['#e8782a', '#f08a34'])), 5)
                g.leaves(x, y + .05, at(x, j * .5 + .4) + .03, .08, .10, leaf('#3f8a3a', '#7ab04a'), 14, .06)
    elif kind == 'leeks':
        n = int((x1 - x0) / .055)
        for i in range(n):
            x, y = x0 + (x1 - x0) * (i + .5) / n, d0 + .02 + r.uniform(0, .04)
            zf, zb = at(x, 0) + .03 + .03 * (i % 2), at(x, 1.) + .05 + .03 * (i % 2)
            g.tube([(x, y, zf), (x, y + (d1 - d0) * .45, (zf + zb) / 2)], .022, flat('#f0f0dc', .4), 5)
            g.tube([(x, y + (d1 - d0) * .45, (zf + zb) / 2), (x + r.uniform(-.02, .02), d1 - .03, zb)], [.022, .034], flat(r.choice(['#5f9a4a', '#4a8240']), .5), 5)
    elif kind == 'corn':
        n = int((x1 - x0) / .075)
        for j in range(2):
            for i in range(n):
                x, y = x0 + (x1 - x0) * (i + .5) / n, d0 + (d1 - d0) * (.05 + .48 * j)
                z = at(x, .5 * j) + .035
                g.tube([(x, y, z), (x, y + .10, z + .02), (x, y + .24, z + .07)], [.012, .032, .026], flat('#f4cc3a', .4), 6)
                for sd in (-1, 1):
                    g.poly([(x + sd * .006, y + .12, z + .05), (x + sd * .05, y + .20, z + .06), (x + sd * .02, y + .34, z + .10)], flat('#8ab84a'))
    elif kind == 'grapes':
        n = max(1, int((x1 - x0) / .15))
        for j in range(2):
            for i in range(n):
                x, y, m = x0 + (x1 - x0) * (i + .5) / n, d0 + (d1 - d0) * (.25 + .5 * j), flat(['#5a2a5a', '#8ab04a'][(i + j) % 2], .35)
                for k in range(15):
                    _dome(g, x + r.uniform(-.055, .055), y + r.uniform(-.09, .09), at(x, .25 + .5 * j) + r.uniform(0, .07), .021, m, 6)
    elif kind == 'bananas':
        n = max(1, int((x1 - x0) / .25))
        for i in range(n):
            _bananas(g, x0 + (x1 - x0) * (i + .5) / n, (d0 + d1) / 2 + .03, at((x0 + x1) / 2, .5) + .07, 1.5, 7)
    elif kind == 'pineapples':
        n = max(1, int((x1 - x0) / .17))
        for i in range(n):
            x, y, z = x0 + (x1 - x0) * (i + .5) / n, (d0 + d1) / 2, at((x0 + x1) / 2, .5)
            g.lathe([(.045, 0), (.075, .05), (.078, .14), (.045, .22), (0, .23)], x, y, z, flat(r.choice(['#c88a34', '#b87a2c'])), 9)
            for k in range(9):
                a = k * .7
                g.poly([(x - .012, y, z + .21), (x + .012, y, z + .21), (x + .07 * math.cos(a), y + .05 * math.sin(a), z + .27 + .10 * (k % 3) / 2 + .04)], leaf('#4a8a4a', '#7ab060'))


def _bananas(g, x, y, z, s=1., n=6):
    r = R()
    for k in range(n):
        a = (k - (n - 1) / 2) * .30
        q = [(x + s * .14 * math.sin(a) * t + s * .02 * a, y - s * .10 * math.cos(a) * t, z + s * (.02 + .05 * math.sin(math.pi * t) - .07 * t)) for t in (0, .35, .7, 1.)]
        g.tube(q, [s * .012, s * .026, s * .025, s * .008], flat(r.choice(['#f8d63a', '#fae05a', '#f4c834']), .45), 6)
    g.ball(x, y, z + s * .02, s * .024, flat('#6a5030'), 5)


def basket(g, x, d, z=0., r=.20, h=.20, fill=None, handle=False, c='#b8864a'):
    """wicker basket; fill = a kind of heap(), bread or None"""
    m, n = flat(c, .85), 6
    prof = [(r * .78, 0)] + [(r * (.80 + .20 * (i + .5) / n) + .010 * (-1) ** i, h * (i + .5) / n) for i in range(n)] + [(r * 1.04, h), (r * 1.04, h + .02), (r * .95, h + .02), (r * .92, h * .7), (0, h * .7)]
    g.lathe(prof, x, d, z, m, 14, smooth=False)
    if handle:
        g.tube([(x - r, d, z + h), (x - r * .7, d, z + h + r * .9), (x, d, z + h + r * 1.25), (x + r * .7, d, z + h + r * .9), (x + r, d, z + h)], .013, m, 5)
    if fill == 'bread':
        for i in range(7):
            a = i * .9
            g.tube([(x + r * .4 * math.cos(a), d + r * .4 * math.sin(a), z + h * .5), (x + r * .85 * math.cos(a), d + r * .7 * math.sin(a), z + h + R().uniform(.26, .42))], [.030, .034], flat(R().choice(['#c8843a', '#d89a4a', '#b87430']), .7), 6)
    elif fill in PRODUCE:
        cols, q, f = PRODUCE[fill]
        for i in range(14):
            a, k = i * 2.4, r * .80 * math.sqrt(i / 14)
            _dome(g, x + k * math.cos(a), d + k * math.sin(a), z + h * .86 + (r - k) * .25, min(q, r * .5), flat(R().choice(cols), .45), 8)


def fruit_crate(g, x, d, z=0., w=.56, dp=.38, h=.22, fill='oranges', label=None, c='#c8a068'):
    """slatted crate with its contents; label = burned-in word on the front"""
    m, r = wood(c, tone=.3), R()
    for sd in (0, 1):
        for i in range(2):
            y = d + sd * (dp - .014)
            g.box(x - w / 2, x + w / 2, y, y + .014, z + .015 + i * h * .5, z + h * .5 * (i + 1) - .012, m)
    for sx in (-1, 1):
        g.box(x + sx * w / 2 - .012, x + sx * w / 2 + .012, d + .01, d + dp - .01, z, z + h, m)
        g.box(x + sx * (w / 2 - .03) - .016, x + sx * (w / 2 - .03) + .016, d - .008, d + .004, z, z + h + .015, m)
    if fill:
        g.box(x - w / 2, x + w / 2, d + .015, d + dp - .015, z, z + h * .6, flat('#4a3828'))
        if fill in PRODUCE or fill in ('carrots', 'corn', 'grapes', 'bananas'):
            heap(g, fill, x - w / 2 + .02, x + w / 2 - .02, d + .02, d + dp - .02, z + h * .80, None, .05)
    if label:
        text(label, x, z + h * .72, h * .30, flat('#5a3420'), 'StardosStencil-Bold.ttf', y=d - .003, ext=.001, bev=0, width=min(w * .7, len(label) * .07), name='t sharp')


def price(g, x, d, z, t='25c', w=.23, bg=None, stick=True, rot=None):
    """price card on a stick, one short text so that it can be read; d, z = its lower middle in metres"""
    r = R()
    if stick:
        g.tube([(x, d + .012, z - .08), (x, d + .012, z + .04)], .006, wood('#c8a068'), 4)
    card(art2d.label(t, bg or r.choice(['#f6e27a', '#f4eee0', '#f4eee0', '#f0a84a']), '#1c1a22' if r.random() < .6 else '#b8302a', 'PermanentMarker-Regular.ttf', 130, 84, False), x, z + .075, w, w * .64, d, rot=r.uniform(-.09, .09) if rot is None else rot, name='card sharp')


def scale_(g, x, d, z, hang=True):
    """weighing scale: hang = dial with a pan on three chains (z = hook), else a counter scale (z = table)"""
    m, br = paint('#c8403a', .35, .2, .3), brass()
    if hang:
        g.tube([(x, d, z), (x, d, z - .12)], .008, iron(), 5)
        g.lathe([(.115, .03), (.12, 0), (.12, -.05), (.10, -.06), (0, -.06)], x, d, z - .24, m, 18, 'y')
        g.lathe([(.095, 0), (0, 0)], x, d - .062, z - .24, flat('#f4eee0', .4), 16, 'y')
        for i in range(8):
            a = i * .785
            g.box(x + .078 * math.cos(a) - .006, x + .078 * math.cos(a) + .006, d - .066, d - .063, z - .24 + .078 * math.sin(a) - .006, z - .24 + .078 * math.sin(a) + .006, flat('#1c1a22'), skip='k')
        g.tube([(x, d - .068, z - .24), (x + .05, d - .068, z - .19)], .006, flat('#1c1a22'), 4)
        for i in range(3):
            a = i * 2.09 + .5
            g.tube([(x, d, z - .37), (x + .16 * math.cos(a), d + .13 * math.sin(a), z - .66)], .005, br, 3)
        g.lathe([(.05, -.05), (.15, -.02), (.18, .02), (.17, .02), (.05, -.03), (0, -.035)], x, d, z - .67, galv(), 16)
    else:
        g.box(x - .14, x + .14, d - .10, d + .10, z, z + .05, m)
        g.slab([(x - .09, z + .05), (x + .09, z + .05), (x + .11, z + .26), (x, z + .32), (x - .11, z + .26)], d - .05, d + .05, m)
        g.lathe([(.075, 0), (0, 0)], x, d - .053, z + .19, flat('#f4eee0', .4), 14, 'y')
        g.tube([(x, d - .058, z + .19), (x - .03, d - .058, z + .24)], .006, flat('#1c1a22'), 4)
        g.lathe([(.03, 0), (.16, .03), (.17, .05), (.02, .03)], x, d, z + .33, galv(), 16)


# ---------------------------------------------------------------------------------------------- what the stalls sell: fn(g, r, x0, x1, d0, d1, z0, z1)
def _bed(g, x0, x1, d0, d1, z0, z1, m):
    g.prism([(d0, z0 - .05), (d1, z1 - .05), (d1, z1), (d0, z0)], x0, x1, m)


def _trays(g, x0, x1, d0, d1, z0, z1, kinds):
    n, w = len(kinds), wood('#c89a5c', tone=.3)
    for i, k in enumerate(kinds):
        a, b = x0 + (x1 - x0) * i / n + .015, x0 + (x1 - x0) * (i + 1) / n - .015
        for u in (a, b - .016):
            g.prism([(d0 - .01, z0 - .02), (d1, z1 - .02), (d1, z1 + .08), (d0 - .01, z0 + .07)], u, u + .016, w)
        g.box(a, b, d0 - .02, d0, z0 - .03, z0 + .07, w)
        heap(g, k, a + .02, b - .02, d0 + .01, d1, z0 + .035, z1 + .045)


def _fruit(g, r, x0, x1, d0, d1, z0, z1):
    ks = r.sample(['oranges', 'apples', 'pippins', 'lemons', 'plums', 'peaches', 'melons', 'grapes'], 5)
    _trays(g, x0, x1, d0, d1 - .28, z0, z1 - .10, ks)
    _bed(g, x0, x1, d1 - .26, d1, z1 - .02, z1 + .04, wood('#a87a4c'))
    heap(g, 'pineapples', x0 + .06, x0 + (x1 - x0) * .38, d1 - .22, d1 - .04, z1 + .02)
    heap(g, 'bananas', x0 + (x1 - x0) * .62, x1 - .06, d1 - .24, d1, z1 + .06)


def _veg(g, r, x0, x1, d0, d1, z0, z1):
    _trays(g, x0, x1, d0, d1, z0, z1, r.sample(['tomatoes', 'potatoes', 'onions', 'beets', 'peppers', 'corn'], 3) + ['cabbages', 'carrots', 'leeks'])


def _fishes(g, r, x0, x1, d0, d1, z0, z1):
    sl, W = (z1 - z0) / (d1 - d0), x1 - x0
    at = lambda y: z0 + (y - d0) * sl
    g.sheet(lambda u, v: (x0 + W * u, d0 + (d1 - d0) * v, at(d0 + (d1 - d0) * v) + .012 * math.sin(u * 61 + v * 9) + .012 * math.sin(v * 37 + u * 23)), 60, 14, _ice())
    g.box(x0, x1, d0 - .03, d0, z0 - .08, z0 + .05, steel())
    ice(g, x0, x1, d0, d0 + .05, z0 + .03, 46, .040)
    for row, (n, L) in enumerate(((9, .40), (8, .44), (9, .36))):                  # rows like roof tiles, heads to the left
        y, c = d0 + .15 + row * (d1 - d0 - .22) / 2.4, FISH[(row * 2 + int(x0 * 3)) % 6]
        for i in range(n):
            if row == 1 and 2 < i < 6:
                continue
            fish_(g, x0 + .20 + (W - .40) * i / (n - 1), y, at(y) + .045 + .004 * (i % 2), L, .95, hexmix(c, '#ffffff', r.uniform(0, .15)), .20)
    y = d0 + (d1 - d0) * .50                                                      # the pride of the stall
    fish_(g, x0 + W * .52, y, at(y) + .08, 1.0, .10, '#6f8aa4', .17)
    for i in range(6):
        q = x0 + .14 + i * (W - .28) / 5
        if i % 2:
            g.lathe([(.040, 0), (.040, .02), (0, .02)], q, d0 + .055, z0 + .06, flat('#f4d84a', .4), 9)
        else:
            g.leaves(q, d0 + .05, z0 + .05, .07, .06, leaf('#3f8a3a', '#6ab04a'), 12, .045)


@cached
def _ice(c='#dcebf2'):
    s = Sh('crushed ice')
    p, b = s.pos(), lin(c)
    v = s.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': 34.})
    return s.pbr(s.mix(s.xyz(v.outputs[1])[0], [q * .62 for q in b], [min(1., q * 1.12) for q in b]), .15, spec=.7, normal=s.bump(s.noise(p, 40., 3, .6), .8, .02))


def _crabs(g, r, x0, x1, d0, d1, z0, z1):
    _bed(g, x0, x1, d0, d1, z0, z1, wood('#8a6a4a'))
    n, W, red = 5, x1 - x0, ['#d8602e', '#c84a28', '#e07838', '#b8543a']
    for j in range(2):
        for i in range(n):
            x, y = x0 + W * (i + .5) / n, d0 + .21 + j * .44
            z = z0 + (z1 - z0) * (y - d0) / (d1 - d0)
            basket(g, x, y, z, W / n * .47, .10, None, c='#a87a44')
            g.lathe([(W / n * .40, .08), (0, .10)], x, y, z, leaf('#3f6a44', '#6a8a4a'), 10)
            if (i + j * 2) % 4 == 1:
                for k in range(3):
                    lobster(g, x + (k - 1) * .13, y - .02, z + .13 + .02 * (k == 1), .40, 1.35 + (k - 1) * .22, r.choice(['#a83a28', '#2f4a6a', '#c04a30']))
            else:
                for a, b, h in ((-.11, .06, .10), (.12, .05, .10), (0., -.08, .13)):
                    crab(g, x + a, y + b, z + h, r.uniform(.115, .13), r.choice(red), r.uniform(-.4, .4))


BLOOMS = [('#e84a5a', 'cup'), ('#f0c030', 'disc'), ('#e87ab0', 'ball'), ('#f4f0f0', 'disc'), ('#a068c0', 'spike'), ('#f08a34', 'cup'), ('#d8305a', 'ball'), ('#f4e06a', 'cup'), ('#7a80d8', 'spike'), ('#f4c0d0', 'ball')]


def flower_bucket(g, x, d, z=0., kind=None, s=1., n=16):
    """zinc bucket full of one sort of flower; kind = index in BLOOMS"""
    r = R()
    c, form = BLOOMS[r.randrange(len(BLOOMS)) if kind is None else kind % len(BLOOMS)]
    g.lathe([(.075 * s, 0), (.10 * s, .20 * s), (.108 * s, .20 * s), (.108 * s, .215 * s), (.09 * s, .215 * s), (0, .17 * s)], x, d, z, galv() if r.random() < .6 else paint(r.choice(['#2f5a6a', '#6a8a5a']), .5, .4, .4), 12)
    m, st_, lf = flat(c, .6), flat('#4a8240'), leaf('#3f7a3a', '#7aa84a')
    g.leaves(x, d, z + .20 * s, .10 * s, .14 * s, lf, 14, .06 * s)
    for i in range(n):
        a, q = i * 2.4, .155 * s * math.sqrt((i + .5) / n)
        px, py, pz = x + q * math.cos(a), d + q * math.sin(a) * .8, z + s * (.42 + .11 * (1 - (q / (.155 * s)) ** 2) + r.uniform(-.03, .03))
        if form == 'cup':
            _dome(g, px, py, pz - .02 * s, .030 * s, m, 6, .052 * s)
        elif form == 'ball':
            _dome(g, px, py, pz - .01 * s, .040 * s, m, 7, .034 * s)
        elif form == 'spike':
            g.tube([(px, py, pz - .09 * s), (px + .01, py, pz + .06 * s)], [.022 * s, .008 * s], m, 5)
        else:
            for t in range(7):
                g.poly([(px, py - .008, pz), (px + .044 * s * math.cos(t * .9 - .35), py - .02, pz + .044 * s * math.sin(t * .9 - .35)), (px + .044 * s * math.cos(t * .9 + .35), py - .02, pz + .044 * s * math.sin(t * .9 + .35))], m)
            _dome(g, px, py - .022, pz - .006, .016 * s, flat('#5a3a1c' if c != '#f4f0f0' else '#f0b830'), 5)
        g.tube([(x + (px - x) * .4, d, z + .2 * s), (px, py, pz)], .006 * s, st_, 3)


def _flowers(g, r, x0, x1, d0, d1, z0, z1):
    w = wood('#8a6a4a')
    for j in range(3):
        y, z = d0 + .10 + j * .33, z0 - .42 + j * .27
        g.box(x0, x1, y - .13, y + .20, z - .27, z, w)
        n = max(4, int((x1 - x0) / .38))
        for i in range(n):
            flower_bucket(g, x0 + (x1 - x0) * (i + .5) / n + r.uniform(-.03, .03), y, z, i + j * 4 + int(x0), 1.05 + .1 * (j == 2))


def _bread(g, r, x0, x1, d0, d1, z0, z1):
    _bed(g, x0, x1, d0, d1, z0, z1, cloth('#e8e0d0', '#c8503c', .09))
    cr, W, sl = ['#c8843a', '#d89a4a', '#b06a2c', '#e0b070'], x1 - x0, (z1 - z0) / (d1 - d0)
    at = lambda y: z0 + (y - d0) * sl
    for i in range(8):                                                            # round loaves with a cross cut into them
        for k in range(2 if i % 3 else 1):
            x, y = x0 + W * (i + .5) / 8, d0 + .17
            z, q = at(y) + k * .10, W / 8 * .52
            _dome(g, x, y, z, q, flat(cr[i % 3], .8), 11, .13)
            for a in (.7, -.7):
                g.tube([(x - q * .6 * math.cos(a), y - q * .6 * math.sin(a), z + .100), (x, y, z + .134), (x + q * .6 * math.cos(a), y + q * .6 * math.sin(a), z + .100)], .012, flat('#f4dcae'), 4)
    for i in range(5):
        x, y = x0 + W * (i + .5) / 5, d0 + .50
        z = at(y)
        if i % 2:                                                                 # a tray of rolls
            for k in range(14):
                _dome(g, x + (k % 7 - 3) * .068, y + (k // 7) * .12 - .06, z + .02 + (k % 2) * .025, .052, flat(r.choice(cr), .7), 7, .048)
        else:                                                                     # tin loaves side by side
            for k in range(4):
                u = x + (k - 1.5) * .125
                g.box(u - .052, u + .052, y - .13, y + .13, z, z + .11, flat(cr[1], .8))
                g.tube([(u, y - .135, z + .11), (u, y + .13, z + .11)], .060, flat(cr[k % 3], .8), 8)
    for i in range(5):
        if i != 2:
            basket(g, x0 + .19 + i * (W - .38) / 4, d1 - .06, z1 - .03, .16, .20, 'bread')
    for k in range(3):                                                            # and one wedding cake, ordered
        q = .17 - k * .05
        g.lathe([(q, 0), (q, .085), (0, .085)], x0 + W / 2, d1 - .06, z1 + k * .085, flat('#f8f0e8', .4), 16)
        for i in range(10 - 2 * k):
            a = i * 6.283 / (10 - 2 * k)
            _dome(g, x0 + W / 2 + q * math.cos(a), d1 - .06 + q * math.sin(a), z1 + k * .085 + .075, .018, flat('#f0a0b8', .4), 5)


def _cheeses(g, r, x0, x1, d0, d1, z0, z1):
    _bed(g, x0, x1, d0, d1, z0, z1, wood('#a87a50'))
    cols = [('#e8b83a', '#f4dc8a'), ('#d8482e', '#f0cc70'), ('#f0e2b8', '#faf0d0'), ('#c88a34', '#f0d080'), ('#2f4a3a', '#f4e8c0'), ('#e8b83a', '#f4dc8a')]
    W, n, h = x1 - x0, 7, .10
    for j in range(2):
        for i in range(n):
            x, y = x0 + W * (i + .5) / n, d0 + .19 + j * .44
            z, (c, c2), q = z0 + (z1 - z0) * (y - d0) / (d1 - d0), cols[(i * 5 + j * 2) % 6], W / n * r.uniform(.43, .49)
            if j == 0 and i % 2 == 0:                                             # cut open: a wedge is missing at the front
                m, a0, a1 = 14, -math.pi / 2 + .62, 1.5 * math.pi - .62
                for k in range(2):
                    zz, hh = z + k * h * 1.2, h * 1.2
                    p = [(x + q * math.cos(a0 + (a1 - a0) * t / m), y + q * math.sin(a0 + (a1 - a0) * t / m)) for t in range(m + 1)]
                    for (ax, ay), (bx, by) in zip(p, p[1:]):
                        g.poly([(ax, ay, zz), (bx, by, zz), (bx, by, zz + hh), (ax, ay, zz + hh)], flat(c, .45), True)
                        g.poly([(x, y, zz + hh), (ax, ay, zz + hh), (bx, by, zz + hh)], flat(c, .45))
                    for (ax, ay), s_ in ((p[0], 1), (p[-1], -1)):
                        g.poly([(x, y, zz), (ax, ay, zz), (ax, ay, zz + hh), (x, y, zz + hh)][::s_], flat(c2, .5))
                        for t in range(3):
                            f = r.uniform(.25, .85)
                            g.ball(x + (ax - x) * f, y + (ay - y) * f - .004, zz + r.uniform(.02, .09), .013, flat('#b8862a'), 5)
                continue
            for k in range(r.choice([2, 3]) + j):
                g.lathe([(q - .012, 0), (q, .012), (q, h - .012), (q - .012, h), (0, h)], x + r.uniform(-.01, .01), y, z + k * h, flat(hexmix(c, '#ffffff', r.uniform(0, .12)), .45), 16)
                top = z + (k + 1) * h
            g.lathe([(.05, 0), (0, .001)], x, y, top + .001, flat('#f4eee0'), 9)


def _spices(g, r, x0, x1, d0, d1, z0, z1):
    cols = ['#c8401e', '#e8a41e', '#8a4a20', '#e0c060', '#5a7a2e', '#a82a2a', '#d87a2a', '#f0e0b0', '#4a3024', '#b85a78']
    _bed(g, x0, x1, d0, d1, z0 - .16, z1 - .12, wood('#7a5236'))
    n = 6
    for j in range(2):
        for i in range(n):
            x, y = x0 + (x1 - x0) * (i + .5) / n, d0 + .17 + j * .42
            z, q = z0 - .16 + (z1 - z0 + .04) * (y - d0) / (d1 - d0), (x1 - x0) / n * .44
            jute = cloth(r.choice(['#b89a68', '#a88858', '#c8ac7c']))
            g.lathe([(q * .9, 0), (q, .05), (q * .98, .15), (q * 1.08, .17), (q * 1.10, .195), (q * 1.0, .20), (q * .92, .175)], x, y, z, jute, 14)
            c = cols[(i + j * 5) % 10]
            g.lathe([(q * .95, .17), (q * .5, .17 + q * .55), (q * .12, .17 + q * .98), (0, .17 + q * 1.02)], x, y, z, flat(c, .95, .05), 16)
            if (i + j) % 2:
                g.tube([(x + q * .3, y - q * .3, z + .19 + q * .5), (x + q * 1.0, y - q * .5, z + .30 + q * .7)], .010, wood('#c8a068'), 4)
                g.ball(x + q * .3, y - q * .35, z + .19 + q * .5, .035, wood('#c8a068'), 7, rz=.018)


def _cloths(g, r, x0, x1, d0, d1, z0, z1):
    cols = ['#c83a4a', '#2c62a0', '#e0a83a', '#3a8a6a', '#8a4a9a', '#e8dcc8', '#d87a4a', '#2a3a5a', '#d86a9a', '#6aa0b0']
    _bed(g, x0, x1, d0, d1, z0, z1, wood('#8a6a4a'))
    for j in range(2):                                                            # rolls lying with their round ends to the viewer
        n = int((x1 - x0) / .175)
        for i in range(n - j):
            x, z, c = x0 + .09 + (i + j * .5) * (x1 - x0 - .18) / (n - 1), z0 + .085 + j * .145, r.choice(cols)
            g.lathe([(.022, 0), (.082, 0), (.085, .02), (.085, .55), (0, .55)], x, d0 + .02 + j * .06, z, cloth(c), 13, 'y')
            _torus(g, x, d0 + .015 + j * .06, z, .050, .006, flat(shade(c, -.3)), 12, 3)
            g.lathe([(.024, 0), (0, .01)], x, d0 + .012 + j * .06, z, flat('#d8c8a8'), 8, 'y')
    for i in range(8):                                                            # rolls standing at the back
        x, c = x0 + .14 + i * (x1 - x0 - .28) / 7, cols[(i * 3 + 1) % 10]
        g.lathe([(.075, 0), (.078, .62 + .08 * (i % 3)), (.02, .64 + .08 * (i % 3)), (0, .64 + .08 * (i % 3))], x, d1 - .12, z1 - .15, cloth(c, '#f0e6d4', .05) if i % 3 == 1 else cloth(c), 12)


def clock_(g, x, d, z, q=.12, c=None, hour=3.7):
    """wall clock or watch facing the viewer: metal rim, white dial, hands; q = radius in metres"""
    g.lathe([(q, .02), (q * 1.06, 0), (q * 1.06, -.02), (q * .92, -.03), (q * .90, -.012), (0, -.012)], x, d, z, metal(c, .3, .1, .2) if c else brass(), 16, 'y')
    g.lathe([(q * .90, 0), (0, 0)], x, d - .014, z, flat('#f6f0e2', .4), 14, 'y')
    ink = flat('#1c1a22')
    for i in range(12):
        a = i * .5236
        g.box(x + q * .76 * math.cos(a) - q * .05, x + q * .76 * math.cos(a) + q * .05, d - .018, d - .015, z + q * .76 * math.sin(a) - q * .05, z + q * .76 * math.sin(a) + q * .05, ink, skip='k')
    for a, L, t in ((1.571 - hour * .5236, .5, .055), (1.571 - (hour % 1) * 6.283, .72, .038)):
        g.tube([(x, d - .022, z), (x + q * L * math.cos(a), d - .022, z + q * L * math.sin(a))], q * t, ink, 4)


def _watches(g, r, x0, x1, d0, d1, z0, z1):
    zb = z0 + .10
    g.box(x0, x1, d0, d1, z0 - .05, zb, paint('#4a3040', .4, .3, .4))
    g.poly([(x0 + .04, d0 + .02, zb + .012), (x1 - .04, d0 + .02, zb + .012), (x1 - .04, d0 + .50, zb + .16), (x0 + .04, d0 + .50, zb + .16)], cloth('#2c3a6a'))
    for i in range(22):                                                           # watches on a velvet slope
        t, x = (i % 2 + .5) / 2, x0 + .12 + (i // 2) * (x1 - x0 - .24) / 10
        y, z = d0 + .03 + .46 * t, zb + .02 + .148 * t
        g.lathe([(.034, 0), (.030, .012), (0, .012)], x, y, z, brass() if i % 3 else chrome(), 9)
        g.poly([(x - .012, y - .10, z - .018), (x + .012, y - .10, z - .018), (x + .012, y + .10, z + .046), (x - .012, y + .10, z + .046)], flat(r.choice(['#5a3424', '#2a2028', '#a8402e'])))
    zz, W = z1 - .10, x1 - x0                                                     # board of clocks at one side, all telling another time
    g.box(x0 + .02, x0 + W * .60, d1 - .02, d1 + .03, zz, zz + .92, wood('#6a4a38'))
    for i in range(7):
        clock_(g, x0 + .17 + (i % 4 + .5 * (i > 3)) * W * .145, d1 - .026, zz + (.62 if i < 4 else .30), [.115, .10, .125, .09][i % 4], [None, '#a8302e', '#3a6a7a'][i % 3], r.uniform(0, 12))
    for sd in (0, 1):
        x = x0 + W * (.72 + .19 * sd)
        g.box(x - .10, x + .10, d0 + .58, d0 + .72, zb, zb + .30, wood('#7a4a2c'))
        g.slab([(x - .12, zb + .30), (x + .12, zb + .30), (x, zb + .42)], d0 + .57, d0 + .73, wood('#7a4a2c'))
        clock_(g, x, d0 + .578, zb + .18, .075, None, r.uniform(0, 12))


def _tapes(g, r, x0, x1, d0, d1, z0, z1):
    _bed(g, x0, x1, d0, d1, z0, z1, flat('#2a2430'))
    cols = ['#e84a5a', '#3a9ac8', '#f0c040', '#f4f0e8', '#e07a30', '#5ab08a', '#b04a9a', '#2a2438']
    sl = (z1 - z0) / (d1 - d0)
    for j in range(4):                                                            # cassettes in rows, spines and covers
        n = int((x1 - x0) / .115)
        for i in range(n):
            if r.random() < .93:
                x, y = x0 + (x1 - x0) * (i + .5) / n, d0 + .05 + j * .155
                z, c = z0 + (y - d0) * sl, r.choice(cols)
                n0 = len(g.v)
                g.box(x - .046, x + .046, y, y + .022, z, z + .115, flat(c, .3, .5))
                g.quad(x - .038, x + .038, z + .062, z + .100, y - .003, flat(r.choice(cols), .3))
                g.quad(x - .038, x + .038, z + .016, z + .030, y - .003, flat('#f4f0e8', .3))
    for i, x in enumerate((x0 + .32, x1 - .32)):
        st.boombox(g, x, d1 - .10, z1 + .02, ['#b8bcc4', '#a8302e'][i])
    for i in range(5):                                                            # batteries in a jar
        g.lathe([(.022, 0), (.022, .11), (.008, .115), (.008, .125), (0, .125)], (x0 + x1) / 2 + (i - 2) * .055, d1 - .12, z1, flat('#c8883a' if i % 2 else '#1c1a22', .3, .6), 8)


def table_lamp(g, x, d, z, c='#e8a04a', lit=True, s=1.):
    """table lamp with a cloth shade; s = size"""
    g.lathe([(.06 * s, 0), (.06 * s, .015 * s), (.02 * s, .03 * s), (.045 * s, .10 * s), (.05 * s, .15 * s), (.016 * s, .22 * s), (.012 * s, .26 * s)], x, d, z, R().choice([brass(), flat('#3a8a8a', .3, .6), flat('#e8e0d0', .3, .6), flat('#a8402e', .3, .6)]), 12)
    g.lathe([(.135 * s, .24 * s), (.075 * s, .42 * s)], x, d, z, emit(c, 3., 1.7) if lit else cloth(c), 14)
    g.lathe([(.137 * s, .235 * s), (.137 * s, .25 * s)], x, d, z, flat(shade(c, -.4)), 14)
    if lit:
        g.lathe([(.075 * s, .418 * s), (0, .418 * s)], x, d, z, emit('#fff0c8', 5, 3.), 10)


def _lamps(g, r, x0, x1, d0, d1, z0, z1):
    _bed(g, x0, x1, d0, d1, z0, z1 - .1, cloth('#4a3a5a'))
    cs = ['#f0b050', '#e87a5a', '#f4d890', '#8ac8b0', '#f0a0b0', '#e8c070']
    for j in range(2):
        for i in range(5):
            y = d0 + .16 + j * .46
            table_lamp(g, x0 + (x1 - x0) * (i + .5) / 5 + r.uniform(-.03, .03), y, z0 + (z1 - .1 - z0) * (y - d0) / (d1 - d0), cs[(i * 2 + j) % 6], (i + j * 2) % 3 != 1, .92 + .2 * j)


def gramophone(g, x, d, z, c='#c88a3a', s=1.):
    """record player with a big horn"""
    g.box(x - .17 * s, x + .17 * s, d - .15 * s, d + .15 * s, z, z + .13 * s, wood('#7a4a2c'))
    g.lathe([(.13 * s, 0), (.13 * s, .012 * s), (0, .012 * s)], x, d, z + .135 * s, flat('#1c1a22', .25, .6), 16)
    g.tube([(x + .13 * s, d + .10 * s, z + .13 * s), (x + .14 * s, d + .10 * s, z + .30 * s), (x + .06 * s, d + .04 * s, z + .36 * s)], .014 * s, brass(), 6)
    n0 = len(g.v)
    g.lathe([(.02 * s, 0), (.04 * s, -.10 * s), (.09 * s, -.20 * s), (.20 * s, -.27 * s), (.19 * s, -.272 * s), (.08 * s, -.19 * s), (0, -.1 * s)], x + .04 * s, d + .04 * s, z + .38 * s, metal(c, .3, .1, .3), 16, 'y')
    g.v[n0:] = [(a, b, q + (d + .04 * s - b) * .55) for a, b, q in g.v[n0:]]


def _junk(g, r, x0, x1, d0, d1, z0, z1):
    _bed(g, x0, x1, d0, d1, z0, z1, cloth('#7a5a6a'))
    w, sl = x1 - x0, (z1 - z0) / (d1 - d0)
    at = lambda y: z0 + (y - d0) * sl
    y = d1 - .16                                                                  # back row: the big things
    gramophone(g, x0 + .28, y, at(y))
    table_lamp(g, x0 + w * .36, y, at(y), '#d86a5a', False, 1.15)
    x = x0 + w * .55                                                              # bird cage
    for i in range(12):
        a = i * .5236
        g.tube([(x + .11 * math.cos(a), y + .11 * math.sin(a), at(y)), (x + .11 * math.cos(a), y + .11 * math.sin(a), at(y) + .22), (x + .05 * math.cos(a), y + .05 * math.sin(a), at(y) + .33), (x, y, at(y) + .36)], .005, brass(), 3)
    for h in (0, .12, .22):
        _torus(g, x, y, at(y) + h, .11, .007, brass(), 14, 4, axis='z')
    st.tvset(g, x1 - .30, y, at(y), .42)
    y = d0 + .40                                                                  # middle row
    for i, c in enumerate(['#e8dcc8', '#3a6a8a', '#c84a3a']):                      # teapots
        q = x0 + .18 + i * .26
        g.ball(q, y, at(y) + .07, .075, flat(c, .25, .6), 10, rz=.065)
        g.tube([(q + .06, y, at(y) + .05), (q + .13, y, at(y) + .11)], [.018, .010], flat(c, .25, .6), 5)
        g.ring(q - .09, y, at(y) + .07, .028, .040, y - .006, y + .006, flat(c, .25, .6), 10)
        g.ball(q, y, at(y) + .145, .016, flat(c, .25, .6), 6)
    clock_(g, x0 + w * .56, y, at(y) + .13, .105, None, 9.4)
    for i in range(6):                                                            # books
        c = r.choice(['#a8302e', '#2a4a6a', '#d8a83a', '#2f5a4a', '#5a3a6a'])
        g.box(x0 + w * .66 + i * .045, x0 + w * .66 + i * .045 + .038, y - .03, y + .10, at(y), at(y) + r.uniform(.16, .23), flat(c, .8))
    g.box(x1 - .30, x1 - .08, y - .02, y + .06, at(y), at(y) + .15, paint('#c8a060', .4, .2, .3))              # radio
    g.lathe([(.05, 0), (0, 0)], x1 - .235, y - .024, at(y) + .075, flat('#4a3024'), 12, 'y')
    g.box(x1 - .165, x1 - .10, y - .026, y - .02, at(y) + .05, at(y) + .11, flat('#f0e0b0', .3))
    y = d0 + .10                                                                  # front row: boots, frames, spoons
    for i in range(2):
        q = x0 + .14 + i * .13
        g.box(q - .035, q + .035, y - .08, y + .10, at(y), at(y) + .06, flat('#4a3024', .6))
        g.box(q - .035, q + .035, y + .02, y + .10, at(y), at(y) + .19, flat('#5a3a2a', .6))
    for i in range(3):
        q = x0 + w * .34 + i * .30
        g.box(q - .12, q + .12, y, y + .02, at(y) + .01, at(y) + .20, brass() if i != 1 else wood('#8a5a34'))
        g.quad(q - .09, q + .09, at(y) + .04, at(y) + .17, y - .003, flat(['#7aa8b8', '#d8b890', '#6a8a5a'][i]))
        g.poly([(q - .09, y - .005, at(y) + .04), (q + .09, y - .005, at(y) + .04), (q + .03, y - .005, at(y) + .11), (q - .04, y - .005, at(y) + .08)], flat(['#3a5a6a', '#8a5a4a', '#e8d8a0'][i]))
    for i in range(5):
        g.tube([(x1 - .42 + i * .055, y - .05, at(y) + .012), (x1 - .40 + i * .055, y + .09, at(y) + .05)], .007, chrome(), 4)
        g.ball(x1 - .425 + i * .055, y - .07, at(y) + .012, .018, chrome(), 6, rz=.008)


def _tools(g, r, x0, x1, d0, d1, z0, z1):
    _bed(g, x0, x1, d0, d1, z0, z1, wood('#6a5040'))
    sl, W, S_ = (z1 - z0) / (d1 - d0), wood('#c8965a'), steel()
    for i in range(11):
        x, y0, y1 = x0 + .12 + i * (x1 - x0 - .24) / 10, d0 + .08, d0 + .62
        z = lambda y: z0 + (y - d0) * sl + .025
        t = i % 4
        if t == 0:                                                                # hammer
            g.tube([(x, y0, z(y0)), (x, y1 - .1, z(y1 - .1))], .016, W, 5)
            g.box(x - .07, x + .07, y1 - .12, y1 - .06, z(y1) - .02, z(y1) + .03, S_)
        elif t == 1:                                                              # wrench
            g.tube([(x, y0, z(y0)), (x, y1 - .12, z(y1 - .12))], .016, S_, 5)
            g.ring(x, y1, z(y1), .024, .050, y1 - .012, y1 + .012, S_, 10, -1.0, 4.1)
        elif t == 2:                                                              # saw
            g.poly([(x - .02, y0 + .16, z(y0 + .16)), (x + .06, y0 + .16, z(y0 + .16)), (x + .02, y1, z(y1)), (x - .02, y1, z(y1))], S_)
            g.box(x - .03, x + .07, y0, y0 + .16, z(y0) - .01, z(y0) + .025, wood('#a8602c'))
        else:                                                                     # screwdriver
            g.tube([(x, y0, z(y0)), (x, y0 + .16, z(y0 + .16))], .024, flat(r.choice(['#d8402e', '#e8b83a', '#2c62a0']), .4), 6)
            g.tube([(x, y0 + .16, z(y0 + .16)), (x, y0 + .40, z(y0 + .40))], .009, S_, 4)
    for i in range(3):
        x = x0 + .30 + i * (x1 - x0 - .6) / 2
        c = ['#c8402e', '#3a6a8a', '#d8a83a'][i]
        g.box(x - .22, x + .22, d1 - .24, d1 - .02, z1 - .02, z1 + .14, paint(c, .4, .5, .5))
        g.tube([(x - .20, d1 - .13, z1 + .14), (x - .16, d1 - .13, z1 + .24), (x + .16, d1 - .13, z1 + .24), (x + .20, d1 - .13, z1 + .14)], .012, S_, 5)


TRADES = dict(      # goods, sign, colours of the roof, prices, what hangs from the rail
    fruit=(_fruit, 'FRUIT', ('#c8302e', CREAM), ('25c', '10c', '3/$1', '40c'), 'bananas'), veg=(_veg, 'GREENS', ('#2f7a4a', CREAM), ('15c', '30c', '2/$1'), 'garlic'),
    fish=(_fishes, 'FRESH FISH', ('#24508c', '#e4eaec'), ('$1.50', '$2', '90c'), 'scale'), crabs=(_crabs, 'CRABS', ('#d8602e', CREAM), ('$3', '2/$5'), 'floats'),
    flowers=(_flowers, 'BLOOMS', ('#d8608a', CREAM), ('$1', '50c', '3/$2'), 'baskets'), bread=(_bread, 'BREAD', ('#c8883a', CREAM), ('60c', '25c', '$1'), 'pretzels'),
    cheese=(_cheeses, 'CHEESE', ('#e0b030', CREAM), ('$2', '$1.25', '$3'), 'sausages'), spice=(_spices, 'SPICES', ('#a8442e', '#e8b860'), ('20c', '35c'), 'garlic'),
    cloth=(_cloths, 'CLOTH', ('#6a4a8a', CREAM), ('$1 YD', '75c'), 'shawls'), watches=(_watches, 'CLOCKS MENDED', ('#2c5a5a', '#d8c8a0'), ('$8', '$5'), None),
    tapes=(_tapes, 'TAPES + BATTERIES', ('#2a2a3a', '#e84a7a'), ('$1', '3/$2'), 'tapes'), lamps=(_lamps, 'LAMPS', ('#e8a03a', '#6a3040'), ('$4', '$6'), 'lanterns'),
    junk=(_junk, 'OLD + ODD', ('#7a8a6a', CREAM), ('$2', '50c', 'ASK'), 'pots'), tools=(_tools, 'TOOLS', ('#4a6a7a', '#d8b070'), ('$3', '$1'), 'pots'))


def _hang(g, r, kind, xs, d, z):
    """things on the rail under a stall roof"""
    for i, x in enumerate(xs):
        if kind == 'bananas':
            g.tube([(x, d, z), (x, d, z - .10)], .006, manila(), 3)
            for k in range(3):
                _bananas(g, x, d + .03, z - .16 - k * .09, 1.1, 5)
        elif kind == 'garlic':
            for k in range(7):
                _dome(g, x + (.03 if k % 2 else -.03), d, z - .10 - k * .055, .036, flat('#f0e8d8' if i % 2 else '#b8402e', .5), 6)
        elif kind == 'sausages':
            for k in range(4):
                q = x + (k - 1.5) * .075
                g.tube([(q, d, z), (q - .02, d, z - .12), (q, d, z - .30), (q + .02, d, z - .36)], [.006, .024, .026, .010], flat(r.choice(['#8a3a2c', '#a84a34', '#6a2a24']), .5), 6)
        elif kind == 'pretzels':
            for k in range(2):
                q = x + (k - .5) * .20
                _torus(g, q - .035, d, z - .14, .038, .013, flat('#a8602c', .5), 12, 5)
                _torus(g, q + .035, d, z - .14, .038, .013, flat('#a8602c', .5), 12, 5)
                g.tube([(q - .05, d, z - .17), (q, d, z - .20), (q + .05, d, z - .17)], .013, flat('#a8602c', .5), 5)
        elif kind == 'scale':
            if i == 0:
                scale_(g, x, d, z)
            else:
                for k in range(3):
                    n0 = len(g.v)
                    fish_(g, 0, 0, 0, .34, 0, FISH[k])
                    g.v[n0:] = [(x + (k - 1) * .11 + b, d - c_, z - .24 + a) for a, b, c_ in g.v[n0:]]
        elif kind == 'floats':
            for k in range(3):
                g.lathe([(0, -.10), (.05, -.07), (.05, .07), (.012, .10), (.012, .16), (0, .16)], x + (k - 1) * .11, d, z - .24 - .06 * (k % 2), paint(['#e8602c', '#f0e8d8', '#e8b83a'][(k + i) % 3], .5, .4, .4), 9)
                g.lathe([(.052, -.02), (.052, .02)], x + (k - 1) * .11, d, z - .24 - .06 * (k % 2), flat(['#f0e8d8', '#2c5a8a', '#c8402e'][(k + i) % 3]), 9)
        elif kind == 'baskets':
            g.tube([(x - .10, d, z - .22), (x, d, z)], .005, manila(), 3)
            g.tube([(x + .10, d, z - .22), (x, d, z)], .005, manila(), 3)
            g.lathe([(.03, -.36), (.10, -.30), (.13, -.22), (.12, -.21)], x, d, z, flat('#8a6a3c'), 11)
            g.leaves(x, d, z - .30, .15, .18, leaf(), 26, .06)
            for k in range(9):
                _dome(g, x + r.uniform(-.14, .14), d - .06, z - r.uniform(.12, .34), .026, flat(['#e84a6a', '#f0c040', '#d878c0'][i % 3]), 6)
        elif kind == 'shawls':
            c = r.choice(['#c83a4a', '#2c62a0', '#3a8a6a', '#e0a83a'])
            g.sheet(lambda u, v: (x - .17 + .34 * u, d + .03 * math.sin(u * 14 + i), z - .02 - (1 - v) * (.42 + .05 * math.sin(u * 9))), 12, 2, cloth(c, '#f0e6d4' if i % 2 else shade(c, .35), .04))
        elif kind == 'tapes':
            for k in range(4):
                g.box(x - .055, x + .055, d - .01, d + .01, z - .10 - k * .085, z - .03 - k * .085, flat(['#f4f0e8', '#e84a5a', '#3a9ac8', '#f0c040'][(k + i) % 4], .3))
        elif kind == 'lanterns':
            c = ['#f08a5a', '#f4d070', '#8ac8b8', '#f0a0b0'][i % 4]
            g.lathe([(.03, 0), (.10, .05), (.125, .13), (.10, .21), (.03, .26)], x, d, z - .32, emit(c, 3, 1.7), 12)
            g.lathe([(.034, .255), (.034, .28), (0, .28)], x, d, z - .32, flat('#3a2a2a'), 8)
        elif kind == 'pots':
            for k in range(2):
                q = x + (k - .5) * .24
                g.lathe([(.09, 0), (.095, -.03), (.085, -.08), (0, -.085)], q, d, z - .20, [copper(), steel()][k], 14, 'y')
                g.tube([(q, d - .02, z - .11), (q, d - .02, z)], .010, [copper(), steel()][k], 5)


def stall(K, u, trade='fruit', w=92, d=0., sign=None, colors=None, trader='auto', roof='slope', power=26, name=None, skirt=None, back=None, h=2.72, gulls=0):
    """market stall, front foot on the wall line (d = metres behind it for a second row); u = middle, w = width in units. trade: fruit, veg, fish, crabs, flowers, bread, cheese, spice, cloth, watches, tapes, lamps, junk, tools, closed. roof: slope or gable. trader: a crowd name, None or auto; with a name the trader moves in the game. gulls = how many stand on the roof. The roof covers screen lines 122 to 149, the goods 168 to 194"""
    if K.asleep:                                                                   # the market sleeps: roof cloth rolled up, nothing behind it, the water shows
        words = ('GONE HOME', 'BACK AT 6', 'ASLEEP', 'NOTHING HERE', 'SOLD THE LOT', 'TRY AT 6', 'NO, REALLY')
        K.wt_shut = getattr(K, 'wt_shut', -1) + 1
        return stall_closed(K, u, w, d, sign if sign and sign.strip() else words[K.wt_shut % len(words)], colors or (('#4f8078', '#8a5a4e', '#5a7a94', '#8a7a4e')[K.wt_shut % 4],), back=False, cat=False)
    if trade == 'closed':
        return stall_closed(K, u, w, d, sign or 'BACK AT 3', colors)
    r = R()
    fill, sg, cols, prices, hang = TRADES[trade]
    c1, c2 = colors or cols
    x, W = X(u), w / core.S
    x0, x1, d0, d1, z0, z1 = x - W / 2, x + W / 2, d + .10, d + 1.0, .80, 1.20
    P, sk = wood('#9a7450', along='z'), skirt or shade(c1, -.25)
    g = G('stall')
    for sd in (0, 1):
        for y, hh in ((d + .03, h), (d + 1.42, h + .38)):
            a = x0 + .05 + sd * (W - .10)
            g.box(a - .032, a + .032, y, y + .064, 0, hh, P)
        a = x0 + .05 + sd * (W - .10)
        g.tube([(a, d + .06, h - .46), (a, d + .50, h + .14)], .020, P, 5)
    if trade != 'flowers':
        n = int(W / .15)                                                          # skirt: gathered cloth or boards
        if r.random() < .55:
            g.sheet(lambda s, t: (x0 + .02 + (W - .04) * s, d + .055 + .018 * math.sin(s * n * 4.4) + .012 * math.sin(s * 31), .05 + (z0 - .10) * t), n * 5, 1, cloth(sk))
        else:
            for i in range(4):
                g.box(x0 + .02, x1 - .02, d + .04, d + .065, .06 + i * .175, .06 + i * .175 + .165, wood(r.choice(['#a07a52', '#8a6a4a']), tone=.4))
        g.box(x0, x1, d + .02, d + .08, z0 - .06, z0 - .01, P)
    g.box(x0 + .02, x1 - .02, d + 1.44, d + 1.46, 0, h + .30, cloth(back or '#3a3a44'))
    g.box(x0 + .02, x1 - .02, d1 + .05, d1 + .08, 0, z1 - .1, flat('#2a2430'))
    fill(g, r, x0 + .06, x1 - .06, d0, d1, z0, z1)
    zr, yr = h - .36, d + .30
    g.tube([(x0 + .05, yr, zr), (x1 - .05, yr, zr)], .014, P, 5)
    if hang:
        q = W * .12
        _hang(g, r, hang, [x0 + q + .06, x1 - q - .06] if W < 2.9 else [x0 + q, x0 + q * 2.3, x1 - q * 2.3, x1 - q], yr, zr)
    _stall_roof(g, x0 - .12, x1 + .12, d - .30, d + 1.46, h, h + .42, c1, c2, roof)
    for i, u_ in enumerate((-.27, .27)):
        bulbs(g, [(x + u_ * W, d + .30, zr - .10)], .042, '#ffe0a8', 3.2)
        g.tube([(x + u_ * W, d + .30, zr - .06), (x + u_ * W, d + .30, h + .2)], .006, flat('#1c1a22'), 3)
    for i in range(3 if W > 2.6 else 2):
        xx, t = x0 + W * (i + .5) / (3 if W > 2.6 else 2) + r.uniform(-.15, .15), r.choice([.02, .4])
        if trade == 'flowers':
            price(g, xx, d - .06, .46, prices[i % len(prices)])
        else:
            price(g, xx, d0 + t * .9, z0 + t * (z1 - z0) + .12, prices[i % len(prices)])
    for i in range(gulls):
        q = r.uniform(.2, .9)
        gull(g, x0 + W * (i + r.uniform(.2, .8)) / gulls, d - .30 + 1.76 * q, h + .42 * q * .92, r.random() < .5, r.choice(['stand', 'look', 'cry']))
    g.build()
    if power:
        light('POINT', (x, d + .25, zr - .30), power, '#ffc888', .10)
    t = sign or sg
    fw = min(W * .74, len(t) * .175)
    if trade == 'flowers':
        sz = h + .02
        g = G('stall board')
        g.box(x - fw / 2 - .10, x + fw / 2 + .10, d - .44, d - .40, sz - .02, sz + .26, paint(CREAM, .5, .3, .4))
        g.build()
        text(t, x, sz + .12, .19, flat(shade(c1, -.3)), 'Rye-Regular.ttf', y=d - .445, ext=.004, bev=0, width=fw, name='t sharp')
    else:
        g = G('stall board')
        g.box(x - fw / 2 - .09, x + fw / 2 + .09, d + .005, d + .035, .33, .66, paint('#2a2630', .6, .3, .4) if r.random() < .5 else paint(CREAM, .6, .3, .4))
        dark_ = g.ms[0].name.startswith('paint') and g.ms[0] == paint('#2a2630', .6, .3, .4)
        g.build()
        text(t, x, .495, .21, flat(CREAM if dark_ else shade(c1, -.35)), r.choice(['Rye-Regular.ttf', 'AlfaSlabOne-Regular.ttf', 'BowlbyOne-Regular.ttf']), y=d - .001, ext=.004, bev=0, width=fw, name='t sharp')
    if trader:
        K.wt_n = getattr(K, 'wt_n', r.randrange(4)) + 1
        cid = 'town' + 'abcd'[K.wt_n % 4] if trader == 'auto' else trader
        kw, px = dict(flip=r.random() < .5, dress=K.wt_n % 11 + 1), x + (W * .30 if trade == 'watches' else r.uniform(-.14, .14) * W)
        if name:
            geo.living(name, cid, px, d + 1.22, .06, 'talk', 4, 3.4, wait=[2., 6.], clip=(U(px) - 20, U(px) + 20, 148 - d * 8.65, 180 - d * 8.65), **kw)
        else:
            person(cid, px, d + 1.22, .06, 'idle', r.randrange(4), **kw)


def _stall_roof(g, a, b, d0, d1, z0, z1, c1, c2, kind='slope', q=.20):
    """striped cloth over a frame: sags a little between the rafters, scalloped edge towards the viewer"""
    n = max(6, int((b - a) / q) | 1)
    q, m1, m2 = (b - a) / n, cloth(c1), cloth(c2 or c1)
    dm = (d0 + d1) / 2
    prof = [(d0, z0), (d0 + (d1 - d0) * .33, z0 + (z1 - z0) * .27), (d0 + (d1 - d0) * .66, z0 + (z1 - z0) * .62), (d1, z1)] if kind == 'slope' else [(d0, z0), (d0 + (dm - d0) * .5, z0 + (z1 - z0) * .42), (dm, z1), (d1, z0)]
    for i in range(n):
        m, u, v = m1 if i % 2 == 0 else m2, a + i * q, a + (i + 1) * q
        s_ = lambda x: -.035 * math.sin(math.pi * ((x - a) / (b - a) * 3 % 1.))
        for (y0, h0), (y1, h1) in zip(prof, prof[1:]):
            f0, f1 = (0 if y0 in (d0, d1) else 1), (0 if y1 in (d0, d1) else 1)
            g.poly([(u, y0, h0 + s_(u) * f0), (v, y0, h0 + s_(v) * f0), (v, y1, h1 + s_(v) * f1), (u, y1, h1 + s_(u) * f1)], m, True)
        g.poly([(u, d0 - .004, z0)] + [(u + q * j / 6, d0 - .004 - .012 * math.sin(i * 1.3), z0 - .10 - .085 * math.sin(math.pi * j / 6)) for j in range(7)] + [(v, d0 - .004, z0)], m)
    g.tube([(a, d0, z0 + .005), (b, d0, z0 + .005)], .016, wood('#9a7450'), 5)
    r, on = R(), lambda t: (d0 + (d1 - d0) * t, z0 + (z1 - z0) * (t / .33 * .27 if t < .33 else .27 + (t - .33) / .33 * .35 if t < .66 else .62 + (t - .66) / .34 * .38)) if kind == 'slope' else (d0 + (dm - d0) * t, z0 + (z1 - z0) * (t * .84 if t < .5 else .42 + (t - .5) * 1.16))
    for _ in range(r.choice([0, 1, 1, 2])):                                        # mended with what was at hand
        x, t, w = r.uniform(a + .3, b - .5), r.uniform(.15, .6), r.uniform(.16, .3)
        (y0, h0), (y1, h1), c = on(t), on(t + .22), cloth(r.choice(['#5a7a9a', '#b85a4a', '#c8b48a', '#6a8a5a']))
        g.poly([(x, y0, h0 + .010), (x + w, y0, h0 + .010), (x + w + .03, y1, h1 + .010), (x + .02, y1, h1 + .010)], c)
    for t in (.02, .98):
        g.tube([(a + (b - a) * t, *on(.02)[:1], on(.02)[1] + .012), (a + (b - a) * t, on(.9)[0], on(.9)[1] + .012)], .009, manila(), 4)


def stall_closed(K, u, w=92, d=0., sign='BACK AT 3', colors=None, back=True, cat=True):
    """a stall that is shut: tarpaulin roped down over the goods, folded roof cloth, a board with a word, a sleeping cat"""
    r, x, W = R(), X(u), w / core.S
    x0, x1, g = x - W / 2, x + W / 2, G('closed stall')
    P, tar = wood('#8a6a4a', along='z'), cloth((colors or ('#5f7a6c',))[0])
    for sd in (0, 1):
        for y, hh in ((d + .03, 2.62), (d + 1.42, 3.1)):
            a = x0 + .05 + sd * (W - .10)
            g.box(a - .032, a + .032, y, y + .064, 0, hh, P)
    for y, z in ((d + .06, 2.60), (d + 1.45, 3.08)):
        g.tube([(x0 - .05, y, z), (x1 + .05, y, z)], .026, P, 6)
    g.tube([(x0 + .02, d + 1.40, 3.13), (x, d + 1.40, 3.10), (x1 - .02, d + 1.40, 3.13)], [.09, .11, .09], cloth('#c8b89a', '#a8483c', .1), 9)          # rolled-up roof
    for i in range(4):
        _torus(g, x0 + W * (i + .5) / 4, d + 1.40, 3.12, .115, .010, manila(), 10, 4, axis='y')
    if back:
        g.box(x0 + .02, x1 - .02, d + 1.46, d + 1.48, .3, 3.02, cloth('#4a4652'))
    bump = lambda s: .10 * math.sin(s * 9 + 1) + .08 * math.sin(s * 21 + u) + .05 * math.sin(s * 37)
    g.sheet(lambda s, t: (x0 + .02 + (W - .04) * s, d + .06 - .05 * math.sin(t * math.pi / 2) * (t < .5) + 1.05 * max(0., (t - .5) / .5) + .012 * math.sin(s * 60) * (t < .5), .04 + min(1., t / .5) * (.86 + bump(s) * .5) + max(0., (t - .5) / .5) * (.26 + bump(s + .3) * .7)), 48, 10, tar)
    for i in range(5):
        a = x0 + .16 + (W - .32) * i / 4
        g.tube([(a, d + 1.0, 1.18), (a + .02, d + .45, 1.12), (a, d + .02, .90 + bump((a - x0) / W) * .5), (a, d - .01, .45), (a, d + .02, .04)], .011, manila(), 4)
    g.tube([(x0, d + .0, .52), (x1, d + .0, .52)], .011, manila(), 4)
    g.box(x - .46, x + .46, d - .035, d - .015, .34, .70, wood('#c8a878'))
    n0, m, cx, zc = len(g.f), flat('#d88a3c', .95), x0 + W * .72, 1.18             # the cat has no opening hours
    g.ball(cx, d + .46, zc + .08, .21, m, 14, rz=.13, ry=.14)
    g.ball(cx - .20, d + .38, zc + .11, .095, m, 11)
    for q in (-.055, .055):
        g.poly([(cx - .20 + q - .032, d + .34, zc + .17), (cx - .20 + q + .032, d + .34, zc + .17), (cx - .20 + q, d + .34, zc + .25)], m)
        g.tube([(cx - .20 + q * .7 - .018, d + .286, zc + .115), (cx - .20 + q * .7, d + .284, zc + .108), (cx - .20 + q * .7 + .018, d + .286, zc + .115)], .005, flat('#2a1c18'), 3)
    g.tube([(cx + .17, d + .42, zc + .05), (cx + .20, d + .28, zc + .04), (cx - .02, d + .27, zc + .04)], [.036, .034, .020], m, 6)
    for i in range(3):
        g.tube([(cx - .06 + i * .08, d + .34, zc + .17), (cx - .05 + i * .08, d + .44, zc + .215)], .010, flat('#a8602c'), 4)
    if not cat:
        del g.f[n0:], g.mi[n0:], g.sm[n0:]
    low = 1. if back else .70                                                     # without a back wall the heap is only knee high: one looks over it at the water
    g.v[:] = [(a, b, c * low if c < 1.6 else c) for a, b, c in g.v]
    g.build()
    text(sign, x, .52 * low, .20 * (low + 1) / 2, flat('#a8302a'), 'PermanentMarker-Regular.ttf', y=d - .040, ext=.001, bev=0, width=min(.8, len(sign) * .11), name='t sharp')


# ---------------------------------------------------------------------------------------------- birds
def gull(g, x, d, z, flip=False, pose='stand', s=1.):
    """standing gull (metres), about 11 units tall. pose: stand, look (head turned back), cry (beak open to the sky), sleep (on one leg, head in its feathers)"""
    f, n0 = -1 if flip else 1, len(g.v)
    wh, gr, bk, ye = flat('#f6f2ea', .7), flat('#a8b0b8', .7), flat('#2a2630', .7), flat('#f0a830', .5)
    zl = .11
    for q in ((-.02, .035) if pose != 'sleep' else (.01,)):
        g.tube([(q, 0, 0), (q, 0, zl + .04)], .009, ye, 4)
        g.poly([(q - .02, -.03, .004), (q + .05, -.03, .004), (q + .05, .03, .004), (q - .02, .03, .004)], ye)
    g.tube([(-.20, 0, zl + .115), (-.10, 0, zl + .10), (.02, 0, zl + .095), (.11, 0, zl + .14)], [.022, .062, .082, .055], wh, 9)
    for sd in (-1, 1):
        g.sheet(lambda u, v: (.10 - .36 * u, sd * (.062 + .022 * math.sin(v * math.pi) - .04 * u), zl + .145 + .008 * u - (.085 - .075 * u) * v), 6, 3, gr)
        g.poly([(-.18, sd * .045, zl + .15), (-.30, sd * .012, zl + .135), (-.18, sd * .04, zl + .115)], bk)
    if pose == 'sleep':
        g.ball(.07, 0, zl + .19, .050, wh, 9)
        g.tube([(.05, -.03, zl + .19), (-.03, -.05, zl + .175)], [.012, .004], ye, 4)
    else:
        lk, up = pose == 'look', pose == 'cry'
        hx, hz = (.10, zl + .27) if not up else (.13, zl + .28)
        g.tube([(.10, 0, zl + .13), (.12, 0, zl + .20), (hx, 0, hz)], [.055, .040, .042], wh, 8)
        g.ball(hx + (.008 if not lk else -.008), 0, hz + .01, .048, wh, 9)
        t = -1 if lk else 1
        if up:
            g.tube([(hx + .03, 0, hz + .03), (hx + .10, 0, hz + .10)], [.016, .004], ye, 4)
            g.tube([(hx + .04, 0, hz + .005), (hx + .115, 0, hz + .035)], [.013, .003], ye, 4)
        else:
            g.tube([(hx + t * .04, 0, hz + .008), (hx + t * .115, 0, hz - .006)], [.018, .006], ye, 5)
        g.ball(hx + t * .020, -.040, hz + .022, .009, bk, 5)
    g.v[n0:] = [(x + f * a * s, d + b * s, z + c * s) for a, b, c in g.v[n0:]]


# ---------------------------------------------------------------------------------------------- boats, second part
def _bar(g, x0, z0, x1, z1, w, d0, d1, m):
    """flat bar between two points of a plane that faces the viewer"""
    L = math.hypot(x1 - x0, z1 - z0) or 1
    a, b = -(z1 - z0) / L * w / 2, (x1 - x0) / L * w / 2
    p = [(x0 - a, z0 - b), (x1 - a, z1 - b), (x1 + a, z1 + b), (x0 + a, z0 + b)]
    ar = sum(p[i][0] * p[(i + 1) % 4][1] - p[(i + 1) % 4][0] * p[i][1] for i in range(4))
    g.slab(p if ar > 0 else p[::-1], d0, d1, m)


def _pane(g, x0, x1, z0, z1, y, lit=False, fr=CREAM, f=.035, bars=0, c='#ffd08a'):
    """window of a cabin: raised frame, dark glass with a streak of sky or warm light"""
    m = paint(fr, .4, .2, .3)
    if lit:
        g.quad(x0, x1, z0, z1, y - .006, emit(c, 1.6, 1.9))
    else:
        g.quad(x0, x1, z0, z1, y - .006, flat('#26394a', .2, .6))
        g.poly([(x0 + (x1 - x0) * .10, y - .009, z0), (x0 + (x1 - x0) * .42, y - .009, z0), (x0 + (x1 - x0) * .80, y - .009, z1), (x0 + (x1 - x0) * .48, y - .009, z1)], flat('#86aec4', .3, .4))
    for a, b, c0, c1 in ((x0 - f, x0, z0 - f, z1 + f), (x1, x1 + f, z0 - f, z1 + f), (x0, x1, z1, z1 + f), (x0, x1, z0 - f, z0)):
        g.box(a, b, y - .028, y, c0, c1, m, skip='kb')
    for i in range(bars):
        q = x0 + (x1 - x0) * (i + 1) / (bars + 1)
        g.box(q - f * .3, q + f * .3, y - .022, y - .01, z0, z1, m, skip='kbt')


def _port(g, x, y, z, q=.11, lit=False):
    """porthole with a brass ring"""
    _torus(g, x, y - .012, z, q, .022, brass(), 16, 6)
    g.lathe([(q, 0), (0, 0)], x, y - .008, z, emit('#ffd08a', 1.6, 1.9) if lit else flat('#26394a', .15, .7), 14, 'y')
    if not lit:
        g.poly([(x - q * .6, y - .011, z + q * .1), (x - q * .1, y - .011, z + q * .7), (x + q * .3, y - .011, z + q * .7), (x - q * .5, y - .011, z - q * .3)], flat('#86aec4', .3, .4))


def _house(g, x0, x1, y0, y1, z0, z1, c, roof='#e8dcc4', over=.09, trim=None):
    """deckhouse: walls, plinth line, cambered roof with an edge"""
    g.box(x0, x1, y0, y1, z0, z1, paint(c, .45, .40, .5), skip='kb')
    if trim:
        g.box(x0 - .012, x1 + .012, y0 - .014, y0, z1 - .13, z1 - .07, paint(trim, .45, .3, .3), skip='kb')
    m = paint(roof, .5, .35, .4)
    g.box(x0 - over, x1 + over, y0 - over, y1 + over, z1, z1 + .045, m)
    g.prism([(y0 - over * .6, z1 + .045), (y1 + over * .6, z1 + .045), ((y0 + y1) / 2 + .1, z1 + .095), ((y0 + y1) / 2 - .1, z1 + .095)], x0 - over * .6, x1 + over * .6, m)


def _smoke(K, u, y, rate=3, name=None):
    K.add_ambient('smoke', u, y, w=6, h=20, rate=rate)


def parasol(g, x, d, z, r=1.1, h=2.2, c='#d8402e', c2=CREAM, n=8):
    """striped market umbrella; z = foot, h = height of its edge"""
    g.tube([(x, d, z), (x, d, z + h + .42)], .025, wood('#c8a068', along='z'), 6)
    for i in range(n * 2):
        a0, a1, m = i * math.pi / n, (i + 1) * math.pi / n, cloth(c if (i // 2) % 2 else c2)
        p = lambda a, q, hh: (x + q * math.cos(a), d + q * math.sin(a), z + hh)
        g.poly([p(a0, r, h), p(a1, r, h), p(a1, r * .55, h + .26), p(a0, r * .55, h + .26)], m, True)
        g.poly([p(a0, r * .55, h + .26), p(a1, r * .55, h + .26), (x, d, z + h + .42)], m, True)
        g.poly([p(a0, r, h), p((a0 + a1) / 2, r * 1.01, h - .13), p(a1, r, h)], m)
    g.ball(x, d, z + h + .45, .035, brass(), 7)


def barge(K, u, y, load='fruit', label='MARIGOLD', c='#2f6a4c', band='#d8402e', L=6.4, k=1., flip=False, seller=True, umbrella=True, name=None, how='drift', **mv):
    """narrow market barge with a painted cabin and a hold full of goods (load = a trade of stall(): fruit, veg, flowers, cheese, bread, cloth ...), 180 units long at k = 1; y = where its near side meets the water"""
    r = R()
    with grab() as o:
        g = G('barge')
        P, Q, Y = paint(c, .45, .4, .5), paint(band, .45, .35, .4), paint('#e8b83a', .45, .3, .4)
        h = _Hull(g, L, 1.8, .50, P, Q, sheer=.30, rake=.55, stern=.80, strakes=3, n=20, rim=Y, deck=wood('#a88660'), low=.08)
        a, b = -L * .20, L * .31
        g.box(a, b, -.76, .74, .34, .66, paint(shade(c, -.25), .5, .4, .5))
        g.box(a - .03, b + .03, -.80, -.74, .60, .69, Y)
        TRADES[load][0](g, r, a + .05, b - .05, -.70, .66, .72 if load != 'flowers' else 1.12, 1.02 if load != 'flowers' else 1.4)
        x0, x1 = -L * .455, a - .12                                               # cabin aft
        _house(g, x0, x1, -.62, .62, .40, 1.34, band, shade(c, .15), trim='#e8b83a')
        n = 2
        for i in range(n):
            _port(g, x0 + (x1 - x0) * (i + .5) / n, -.62, .98, .125, r.random() < .4)
        for i in range(n + 1):                                                    # painted roses between the portholes
            q = x0 + .09 + (x1 - x0 - .18) * i / n
            for t in range(5):
                g.lathe([(.028, 0), (0, -.006)], q + .032 * math.cos(t * 1.257), -.624, .82 + .032 * math.sin(t * 1.257), flat('#f0a0b0' if i % 2 else '#f4d060', .4), 7, 'y')
        g.lathe([(.055, 0), (.055, .46), (.075, .46), (.075, .52), (.05, .52)], x0 + .30, .22, 1.40, flat('#2a2630', .5, .5), 10)
        g.lathe([(.058, .30), (.058, .36)], x0 + .30, .22, 1.40, brass(), 10)
        flower_bucket(g, x1 - .22, -.30, 1.42, None, .9)
        g.lathe([(.10, 0), (.11, .16), (.05, .24), (.05, .28), (0, .28)], x0 + .72, -.22, 1.42, paint('#2c62a0', .4, .2, .3), 12)
        for t in range(4):                                                        # diamonds at the bow
            p = h.pt(.80 + t * .045)
            z = p[2] * .62
            for s_, m in ((1., Y), (.62, Q if t % 2 else paint(CREAM, .45, .2, .3))):
                g.poly([(p[0] - .12 * s_, p[1] - .03 - .004 / s_, z), (p[0], p[1] - .03 - .004 / s_, z - .12 * s_), (p[0] + .12 * s_, p[1] + .06 - .004 / s_, z), (p[0], p[1] - .03 - .004 / s_, z + .12 * s_)], m)
        for t in (.36, .54, .70):
            p = h.pt(t)
            tyre(g, p[0], p[1] - .02, .24, .19, .12)
        if umbrella:
            parasol(g, b + .20, .10, .45, .80, 1.75, band)
        g.build()
        h.foam(K)
        _letters(h, label, .045, .145, '#f4e2a8', .50, flip)
        if seller:
            K.wt_n = getattr(K, 'wt_n', r.randrange(4)) + 1
            person('town' + 'abcd'[K.wt_n % 4], b + .42, -.05, .44, 'idle', r.randrange(4), flip=not flip, dress=K.wt_n % 11 + 1)
    _put(o, X(u), D(y, _wz(K)) + .80 * k, _wz(K), k, flip)
    f = -1 if flip else 1
    _smoke(K, u + f * (x0 + .30) * core.S * k, SY(_wz(K) + 1.95 * k, D(y, _wz(K)) + 1.0 * k), 2)
    return _launch(K, name, how, u, y, o, **mv)


def fishing_boat(K, u, y, label="LOU'S LUCK", c='#2c62a0', band=CREAM, house='#e8dcc4', L=6.2, k=1., flip=False, nets=True, lit=False, crew=False, name=None, how='drift', **mv):
    """fishing boat with wheelhouse, mast, boom, a net hung up to dry, boxes of fish and tyres; 175 units long and about 150 high at k = 1"""
    r = R()
    with grab() as o:
        g = G('fishing boat')
        W, I = wood('#8a6440', along='z'), iron()
        h = _Hull(g, L, 2.1, .78, paint(c, .45, .55, .6, under='#8a4a34'), paint(band, .45, .45, .5, under='#8a4a34'), sheer=.62, rake=.62, stern=.74, strakes=4, n=20, rim=wood('#a87a4c'), deck=wood('#9a8064'), low=.22)
        zd = .60
        x0, x1 = -L * .30, -L * .30 + 1.35                                        # wheelhouse
        _house(g, x0, x1, -.62, .62, zd, zd + 1.62, house, band if band != CREAM else '#c8503c', trim=c)
        for i in range(3):
            q = (x1 - x0 - .16) / 3
            _pane(g, x0 + .08 + i * q + .05, x0 + .08 + (i + 1) * q - .05, zd + .86, zd + 1.32, -.62, lit)
        _port(g, x0 + .30, -.62, zd + .42, .11, lit)
        ringbuoy(g, x1 - .34, -.68, zd + .44, .22)
        g.lathe([(.07, 0), (.07, .55), (.09, .55), (.09, .62), (.06, .62)], x0 + .22, .34, zd + 1.68, flat('#2a2630', .5, .5), 10)
        g.lathe([(.06, 0), (.13, -.10), (.12, -.10), (0, -.02)], x1 - .3, -.40, zd + 1.86, brass(), 12, 'y')                       # fog horn
        g.box(x0 + .62, x0 + .92, -.08, .08, zd + 1.70, zd + 1.76, steel())
        g.box(x0 + .47, x0 + 1.07, -.05, .05, zd + 1.80, zd + 1.86, paint('#f4f0e6', .4, .2, .3))                                    # radar
        g.tube([(x0 + .10, .5, zd + 1.7), (x0 + .02, .5, zd + 3.0)], .008, I, 4)
        mx, mz = L * .06, zd + 3.55                                               # mast, boom, stays
        g.tube([(mx, 0, zd), (mx, 0, mz)], [.075, .045], W, 8)
        g.tube([(mx + .04, 0, zd + 1.0), (mx + 2.05, 0, zd + 2.35)], [.05, .035], W, 7)
        for p, q in (((mx, 0, mz - .1), (h.pt(1.)[0] - .1, 0, h.pt(1.)[2] + .04)), ((mx, 0, mz - .1), (h.pt(0.)[0] + .05, 0, h.pt(0)[2])), ((mx, 0, mz - .25), (mx + 2.05, 0, zd + 2.35)), ((mx, 0, mz - .3), (mx - .2, -.95, zd + .3)), ((mx, 0, mz - .3), (mx + .2, .95, zd + .3))):
            g.tube([p, q], .010, I, 4)
        g.lathe([(.05, 0), (.06, .10), (0, .12)], mx, -.07, mz - .55, emit('#fff0c8', 5, 3.) if lit else flat('#e8f0f0', .2, .7), 9)
        g.poly([(mx + .02, 0, mz), (mx + .55, .02, mz - .10), (mx + .50, .02, mz - .30), (mx + .02, 0, mz - .26)], cloth('#d8402e'))
        if nets:
            xa, xb = mx + .35, mx + 1.95
            top = lambda t: zd + 1.0 + 1.35 * ((xa + (xb - xa) * t - mx) / 2.01)
            g.sheet(lambda s, t: (xa + (xb - xa) * s + .10 * math.sin(t * 5 + s * 3) * (1 - t), .10 * math.sin(s * 16) * (1 - t * .7) - .05, zd + .42 + (top(s) - zd - .42) * t), 34, 8, netting('#2f7f78', .10, .20))
            g.sheet(lambda s, t: (xa + .1 + (xb - xa - .3) * s, .16 + .10 * math.sin(s * 13 + 1), zd + .30 + (top(s) - zd - .30) * t), 26, 6, netting('#c88a4a', .12, .18))
            for i in range(15):
                s_ = (i + .5) / 15
                g.lathe([(0, -.06), (.040, -.05), (.040, .05), (0, .06)], xa + (xb - xa) * s_, .10 * math.sin(s_ * 16) - .09, zd + .44 + .10 * math.sin(i * 2.1), flat(['#e8802c', '#f0d8a8'][i % 3 == 0], .5), 8, 'x')
            _netheap(g, mx + 1.15, -.1, zd - .02, 1.3, .36)
        for i in range(3):
            fish_box(g, mx - .75 + i * .02, -.62 + (i % 2) * .05, zd + .02 + i * .22, .60, .44, .21, fish=i == 2)
        g.lathe([(.16, -.24), (.16, -.20), (.08, -.20), (.08, .20), (.16, .20), (.16, .24)], h.pt(.86)[0], 0, zd + .55, paint('#c8a03a', .5, .5, .5), 14, 'x')         # winch
        for t in (.10, .28, .46, .62):
            p = h.pt(t)
            tyre(g, p[0], p[1] - .02, .40, .24, .16)
        g.build()
        h.foam(K)
        _letters(h, label, .70 - .004 * len(label), .165, '#f4eee0', .40, flip)
        if crew:
            person('townc', h.pt(.12)[0] + .3, -.2, zd - .02, 'idle', 1, flip=True, dress=6)
    _put(o, X(u), D(y, _wz(K)) + .95 * k, _wz(K), k, flip)
    return _launch(K, name, how, u, y, o, **mv)


def tug(K, u, y, label='ROSALIND', c='#2a2a36', band='#c8402e', house='#e0b860', funnel='#c8402e', L=6.0, k=1., flip=False, lit=False, smoke=True, name=None, how='drift', **mv):
    """harbour tug: high bow, wheelhouse, fat funnel, a collar of tyres; 170 units long and 130 high at k = 1"""
    r = R()
    with grab() as o:
        g = G('tug')
        I, w = iron(), paint(CREAM, .45, .35, .4)
        h = _Hull(g, L, 2.2, .82, paint(c, .5, .5, .6, under='#8a4a34'), paint(band, .5, .5, .5, under='#5a3a30'), sheer=.85, rake=.35, stern=.80, strakes=3, n=20, rim=paint('#1c1a22', .8), deck=wood('#8a7058'), low=.25)
        zd = .62
        x0, x1 = -L * .16, L * .22
        _house(g, x0, x1, -.70, .70, zd, zd + 1.12, house, CREAM, trim=band)
        for i in range(4):
            _port(g, x0 + (x1 - x0) * (i + .5) / 4, -.70, zd + .62, .12, lit and i != 1)
        a, b, z2 = x0 + 1.0, x1 - .06, zd + 1.20                                    # wheelhouse on top
        _house(g, a, b, -.52, .52, z2, z2 + 1.05, CREAM, band, trim=band)
        n = 3
        for i in range(n):
            q = (b - a - .12) / n
            _pane(g, a + .06 + i * q + .045, a + .06 + (i + 1) * q - .045, z2 + .42, z2 + .84, -.52, lit, band)
        fx = x0 + .42                                                             # funnel
        g.lathe([(.32, 0), (.29, .90), (.31, .90), (.31, .98), (.27, .98), (.25, .86), (0, .86)], fx, 0, z2 - .04, paint(funnel, .45, .5, .5), 18)
        g.lathe([(.310, .48), (.306, .66)], fx, 0, z2 - .04, w, 18)
        g.lathe([(.302, .74), (.300, .905), (.32, .905), (.32, .99)], fx, 0, z2 - .04, flat('#1c1a22', .7), 18)
        g.tube([(b - .2, 0, z2 + 1.1), (b - .2, 0, z2 + 2.1)], .030, w, 6)              # mast with lamps
        for j, cc in enumerate(('#fff0c8', '#ff5040', '#fff0c8')):
            g.lathe([(.045, 0), (.05, .08), (0, .10)], b - .2, -.05, z2 + 1.35 + j * .24, emit(cc, 6, 3.) if lit else flat(cc, .3, .6), 8)
        g.poly([(b - .2, 0, z2 + 2.1), (b - .62, .02, z2 + 2.02), (b - .2, 0, z2 + 1.90)], cloth('#2c62a0'))
        g.tube([(x0 - .7, -.35, zd), (x0 - .7, -.35, zd + .62), (x0 - .7, .35, zd + .62), (x0 - .7, .35, zd)], .055, I, 7)          # towing bitts
        g.lathe([(.24, -.30), (.24, -.26), (.10, -.26), (.10, .26), (.24, .26), (.24, .30)], x0 - .28, 0, zd + .38, paint('#4a5a5a', .5, .5, .5), 14, 'x')
        rope_coil(g, x0 - 1.25, -.2, zd - .02, .30, 4)
        ringbuoy(g, x0 - .02, -.76, zd + .50, .21)
        for i in range(12):
            p = h.pt(.05 + i * .078)
            tyre(g, p[0], p[1] - .03, min(p[2] - .30, .52 + max(0, i - 7) * .06), .25, .12)
        p = h.pt(1.)
        g.ball(p[0] - .10, 0, p[2] - .10, .26, cloth('#b89a68'), 10, rz=.22, ry=.34)                                      # rope beard
        g.build()
        h.foam(K)
        g = G('name board')
        g.box(a + .10, b - .10, -.55, -.52, z2 + .10, z2 + .36, paint(shade(c, -.2), .4, .2, .3))
        g.build()
        text(label, (a + b) / 2, z2 + .225, .17, flat('#f4e2a8'), 'AlfaSlabOne-Regular.ttf', y=-.555, ext=.002, bev=0, name='t sharp noink', width=min(b - a - .3, .16 * len(label)))
    _put(o, X(u), D(y, _wz(K)) + 1.0 * k, _wz(K), k, flip)
    if smoke:
        _smoke(K, u + (-1 if flip else 1) * fx * core.S * k, SY(_wz(K) + (z2 + .95) * k, D(y, _wz(K)) + 1. * k), 4)
    return _launch(K, name, how, u, y, o, **mv)


def ferry(K, u, y, label='CANAL FERRY 25c', c='#e8dcc4', band='#2f7a6a', L=7.0, k=1., flip=False, riders=3, lit=True, name=None, how='drift', **mv):
    """small open ferry: roof on posts, benches, bulbs along the edge, a bell, people on board; 195 units long and 85 high at k = 1"""
    r = R()
    with grab() as o:
        g = G('ferry')
        w, T = paint(CREAM, .4, .3, .4), wood('#a8743c')
        h = _Hull(g, L, 2.2, .52, paint(c, .4, .4, .5), paint(band, .4, .35, .4), sheer=.24, rake=.5, stern=.80, strakes=3, n=20, rim=T, deck=wood('#b89468'), low=.12)
        zd, x0, x1 = .42, -L * .37, L * .25
        g.box(x0, x1, .70, .74, zd, zd + .62, paint(band, .4, .3, .4))
        g.box(x0 + .1, x1 - .1, .38, .68, zd + .36, zd + .41, T)
        for i in range(7):
            q = x0 + .05 + (x1 - x0 - .10) * i / 6
            for y_ in (-.78, .72):
                g.tube([(q, y_, zd), (q, y_, zd + 2.02)], .024, w, 7)
        for z in (.52, .32):
            g.tube([(x0, -.78, zd + z), (x1, -.78, zd + z)], .018, w, 5)
        z = zd + 2.02
        g.prism([(-.98, z), (.92, z), (.80, z + .16), (0, z + .24), (-.86, z + .16)], x0 - .25, x1 + .30, paint(band, .45, .35, .4))
        g.box(x0 - .28, x1 + .33, -1.02, -.97, z - .10, z + .13, w)
        for i in range(9):                                                        # battens, a bench, life jackets and a deck chair on the roof
            q = x0 - .1 + (x1 - x0 + .2) * i / 8
            g.prism([(-.94, z + .015), (.90, z + .015), (.79, z + .185), (0, z + .262), (-.85, z + .185)], q - .02, q + .02, paint(shade(band, .22), .45, .3, .4))
        for i in range(4):
            g.box(x0 + .7, x0 + 2.0, -.20 + i * .10, -.12 + i * .10, z + .50, z + .53, T)
        for q in (x0 + .8, x0 + 1.9):
            g.box(q - .03, q + .03, -.18, .2, z + .2, z + .5, w)
        for i in range(6):
            g.box(x0 + 2.45 + (i % 3) * .30, x0 + 2.72 + (i % 3) * .30, -.18, .16, z + .24 + (i // 3) * .11, z + .34 + (i // 3) * .11, cloth('#f07a2a'))
            g.box(x0 + 2.55 + (i % 3) * .30, x0 + 2.62 + (i % 3) * .30, -.19, .17, z + .24 + (i // 3) * .11, z + .345 + (i // 3) * .11, flat(CREAM))
        _torus(g, x1 - .55, -.05, z + .27, .21, .06, [paint('#d8402e', .5, .2, .4), paint('#f2ece0', .5, .2, .4)] * 4, 24, 7, axis='z')
        n = 14
        for i in range(n):
            bulbs(g, [(x0 - .2 + (x1 - x0 + .45) * i / (n - 1), -1.04, z - .13)], .030, '#ffe0a0', 3.4 if lit else .8)
        for i in range(2):
            ringbuoy(g, x0 + .75 + i * 2.6, -.83, zd + .34, .22)
        g.lathe([(.09, 0), (.075, .05), (.05, .11), (0, .13)], x1 + .12, -.90, z - .34, brass(), 12)
        g.tube([(x1 + .12, -.90, z - .2), (x1 + .12, -.90, z - .02)], .008, brass(), 4)
        sx = x1 + .62                                                             # wheel at the bow
        g.box(sx - .10, sx + .12, -.18, .18, zd, zd + .72, T)
        _torus(g, sx - .16, -.10, zd + .82, .17, .018, T, 14, 5)
        for i in range(4):
            a = i * .785
            g.tube([(sx - .16 - .23 * math.cos(a), -.10, zd + .82 - .23 * math.sin(a)), (sx - .16 + .23 * math.cos(a), -.10, zd + .82 + .23 * math.sin(a))], .011, T, 4)
        p = h.pt(.02)
        g.tube([(p[0] + .1, 0, .5), (p[0] - .25, 0, 1.55)], .016, T, 5)
        g.sheet(lambda s, t: (p[0] - .13 - .62 * s, .05 * math.sin(s * 9), 1.18 + .30 * t - .10 * s), 9, 2, cloth('#d8402e', CREAM, .10))
        for t in (.2, .45, .68):
            q = h.pt(t)
            tyre(g, q[0], q[1] - .02, .25, .18, .1)
        g.build()
        h.foam(K)
        text(label, (x0 + x1) / 2, z + .014, .17, flat('#a8302a'), 'BowlbyOne-Regular.ttf', y=-1.026, ext=.002, bev=0, name='t sharp', width=min(3.2, .17 * len(label)))
        for i in range(riders):
            K.wt_n = getattr(K, 'wt_n', r.randrange(4)) + 1
            person('town' + 'abcd'[K.wt_n % 4], x0 + (x1 - x0) * (i + .5 + r.uniform(-.15, .15)) / riders, .30, zd, 'idle', r.randrange(4), flip=r.random() < .5, dress=K.wt_n % 11 + 1)
        person('townb', sx - .48, 0., zd, 'idle', 2, dress=4)
    _put(o, X(u), D(y, _wz(K)) + 1.0 * k, _wz(K), k, flip)
    return _launch(K, name, how, u, y, o, **mv)


def sailboat(K, u, y, c='#e8e2d4', band='#c8402e', sail='#f4ecdc', stripe='#c8402e', number='7', L=4.4, h=5.4, k=1., flip=False, sailor=True, name=None, how='drift', **mv):
    """sailing dinghy with mainsail and jib; h = height of the mast in metres (165 units at k = 1). Far out on the water use k = .3 to .5"""
    r = R()
    with grab() as o:
        g = G('sailboat')
        W, cl, st_ = wood('#b8864c', along='z'), cloth(sail), cloth(stripe)
        hl = _Hull(g, L, 1.4, .42, paint(c, .4, .35, .4), paint(band, .4, .3, .3), sheer=.30, rake=.6, stern=.70, strakes=3, n=16, rim=W, deck=wood('#b89468'), low=.07)
        mx, z0 = L * .08, .72
        g.tube([(mx, 0, .3), (mx, 0, h)], [.045, .025], W, 7)
        bl = L * .52
        g.tube([(mx, 0, z0), (mx - bl, -.10, z0 + .04)], .028, W, 6)
        belly = lambda s, t: -.34 * math.sin(math.pi * min(1., s * 1.1)) * math.sin(math.pi * (.12 + .8 * t))
        S_ = lambda s, t: (mx - .03 - bl * .97 * s * (1 - t) ** .86, belly(s, t) - .10 * s, z0 + .05 + (h - z0 - .25) * t)
        nt = 14
        for j in range(nt):
            m = st_ if j in (5, 6) else cl
            b0 = len(g.v)
            for i in range(9):
                g.v += [S_(i / 8, j / nt), S_(i / 8, (j + 1) / nt)]
            for i in range(8):
                g.face((b0 + 2 * i, b0 + 2 * i + 1, b0 + 2 * i + 3, b0 + 2 * i + 2), m, True)
        bx = hl.pt(1.)[0]
        g.sheet(lambda s, t: (mx + .06 + (bx - mx - .12) * (1 - t) * (1 - s), -.22 * math.sin(math.pi * s) * math.sin(math.pi * (.1 + .8 * t)), .62 + (h * .82 - .62) * t + .18 * (1 - s) * (1 - t) * 0), 8, 10, cl)
        for a, b in (((mx, 0, h), (bx, 0, .6)), ((mx, 0, h), (-L * .49, 0, .5)), ((mx, 0, h * .8), (mx - .1, -.66, .45))):
            g.tube([a, b], .007, iron(), 3)
        g.poly([(mx, 0, h + .02), (mx - .55, .03, h - .06), (mx, 0, h - .16)], st_)
        g.build()
        hl.foam(K)
        if number:
            p = S_(.42, .60)
            text(number, p[0], p[2], .42, flat(shade(stripe, -.3)), 'AlfaSlabOne-Regular.ttf', y=p[1] - .10, ext=.001, bev=0, name='t sharp')
        if sailor:
            person(r.choice(['towna', 'townc']), -L * .33, -.12, .02, 'idle', 1, dress=r.randrange(1, 9))
    _put(o, X(u), D(y, _wz(K)) + .64 * k, _wz(K), k, flip)
    return _launch(K, name, how, u, y, o, **mv)


def houseboat(K, u, y, c='#3f7a8a', trim=CREAM, L=8.0, k=.62, flip=False, lit=.5, cat=True, name=None, how='rock', **mv):
    """barge somebody lives on: curtained windows, stove pipe, washing, pot plants and a bicycle on the roof; 225 units long at k = 1, so .5 to .7 far across the canal"""
    r = R()
    with grab() as o:
        g = G('houseboat')
        h = _Hull(g, L, 2.3, .50, paint('#3a3440', .5, .5, .6), paint('#c8803a', .5, .4, .4), sheer=.20, rake=.30, stern=.86, strakes=3, n=18, rim=wood('#a87a4c'), deck=wood('#9a7a58'), low=.08)
        x0, x1, z0, z1 = -L * .36, L * .33, .42, 2.0
        for i in range(14):                                                       # clapboard wall
            zz = z0 + (z1 - z0) * i / 14
            g.box(x0, x1, -.85 - .018, .85, zz, zz + (z1 - z0) / 14 - .008, paint(hexmix(c, '#ffffff', r.uniform(0, .10)), .5, .45, .5), skip='kb')
        g.box(x0 - .16, x1 + .16, -1.04, 1.0, z1, z1 + .07, paint(trim, .5, .4, .5))
        g.box(x0 - .10, x1 + .10, -.98, .95, z1 + .07, z1 + .12, tar())
        fr = paint(trim, .4, .3, .4)
        for i in range(4):
            q = x0 + .55 + i * (x1 - x0 - 1.75) / 3
            on, w = r.random() < lit, .36
            _pane(g, q - w, q + w, .98, 1.66, -.868, on, trim, .05, 1)
            cc = cloth(r.choice(['#f0e6d4', '#e8a0a0', '#f0d080', '#d8504a']))
            for sd in (-1, 1):
                g.poly([(q + sd * w, -.880, 1.66), (q + sd * w * .25, -.880, 1.66), (q + sd * w * .62, -.880, 1.25), (q + sd * w * .70, -.880, .98), (q + sd * w, -.880, .98)][::sd], cc)
            g.box(q - w - .05, q + w + .05, -1.04, -.87, .84, .95, wood('#a87a4c'))
            for t in range(7):
                _dome(g, q - w + .07 + t * w * .31, -1.0, .97, .055, flat(['#e84a5a', '#f0c040', '#f4e0f0', '#e87a3a'][(i + t) % 4], .6), 6)
            g.leaves(q, -.98, .95, w, .12, leaf(), 22, .06)
        dx = x1 - .42                                                             # front door
        g.box(dx - .28, dx + .28, -.90, -.86, z0, 1.88, fr)
        g.box(dx - .23, dx + .23, -.92, -.90, z0, 1.83, paint('#c8402e', .4, .3, .4))
        _port(g, dx, -.92, 1.42, .10, True)
        g.ball(dx + .16, -.94, 1.10, .025, brass(), 7)
        zr = z1 + .12
        g.lathe([(.07, 0), (.07, .55), (.11, .56), (.11, .60), (0, .72)], x0 + .8, .2, zr, flat('#2a2630', .5, .5), 10)
        for i, q in enumerate((x0 + .25, x0 + 1.5, x1 - .3)):
            pottery(g, q, -.6 + .3 * (i % 2), zr, .15, True)
        n0 = len(g.v)
        st.bike(g, 0, 214, .1, '#d8a83a')
        _size(g, n0, .92, 0, 0, 0, (x1 - 1.7, .1, zr))
        for q in (x0 + 1.95, x0 + 3.55):
            g.tube([(q, .5, zr), (q, .5, zr + .95)], .022, wood('#a87a4c'), 5)
        g.wire((x0 + 1.95, .5, zr + .92), (x0 + 3.55, .5, zr + .92), .06, .008, manila(), 8)
        for i in range(4):
            garment(g, x0 + 2.15 + i * .38, .49, zr + .87, ['shirt', 'sock', 'towel', 'shirt'][i] if i != 1 else 'towel', r.choice(['#e8e4dc', '#e8a03a', '#5a90b8', '#d86a6a']))
        for t in (.16, .5, .8):
            p = h.pt(t)
            tyre(g, p[0], p[1] - .02, .24, .19, .1)
        if cat:
            st.cat(g, U(x1 + .40), -.1, .44, '#e8a04a')
        g.build()
        h.foam(K)
    _put(o, X(u), D(y, _wz(K)) + 1.05 * k, _wz(K), k, flip)
    _smoke(K, u + (-1 if flip else 1) * (x0 + .8) * core.S * k, SY(_wz(K) + 2.85 * k, D(y, _wz(K)) + 1.2 * k), 2)
    return _launch(K, name, how, u, y, o, **mv) if name else o


def wreck(K, u, y, c='#5a7a7a', L=5.6, lean=-13., flip=False, k=1., label='HOPE', bird=True):
    """half-sunk old boat: stern under water, planks gone so that the ribs show, broken mast with a rag, a gull on the bow"""
    r = R()
    with grab() as o:
        g = G('wreck')
        old = paint(c, .8, .85, .9, under='#7a6450')
        h = _Hull(g, L, 1.9, 1.5, old, paint(hexmix(c, CREAM, .5), .8, .85, .9, under='#7a6450'), boot='#4a3430', sheer=.35, rake=.5, stern=.72, strakes=6, n=22, rim=wood('#6a5444'), low=.2)
        keep = []                                                                 # planks are missing amidships and near the bow
        for i, f in enumerate(g.f):
            cx = sum(g.v[j][0] for j in f) / len(f) / L + .5
            cz = sum(g.v[j][2] for j in f) / len(f)
            hole = len(f) == 4 and ((.40 < cx < .58 and .62 < cz < 1.30) or (.76 < cx < .87 and .75 < cz < 1.15)) and r.random() < .9
            if not hole:
                keep.append(i)
        g.f, g.mi, g.sm = ([q[i] for i in keep] for q in (g.f, g.mi, g.sm))
        for i in range(12):
            t = .06 + i * .078
            for sd in (-1, 1):
                a = h.pt(t, sd)
                g.tube([(a[0], a[1] * .96, a[2] + .02), (a[0] - .02, a[1] * .90, a[2] * .55), (a[0] - .04, a[1] * .72, 0)], .038, wood('#5a4638', along='z'), 5)
        g.box(-L * .28, -L * .05, -.6, .6, 1.25, 2.1, old, skip='b')                 # crooked wheelhouse
        g.quad(-L * .255, -L * .175, 1.55, 1.95, -.605, flat('#0e0c14'))
        g.quad(-L * .155, -L * .075, 1.55, 1.95, -.605, flat('#0e0c14'))
        g.tube([(-L * .21, -.61, 1.55), (-L * .18, -.61, 1.76), (-L * .20, -.61, 1.95)], .010, flat('#cfe0e4', .2), 3)
        g.tube([(L * .10, 0, .6), (L * .11, 0, 2.7)], [.075, .06], wood('#7a6450', along='z'), 7)
        g.tube([(L * .11, 0, 2.7), (L * .24, -.2, 2.05), (L * .32, -.35, 1.35)], [.055, .05, .035], wood('#7a6450'), 6)
        g.sheet(lambda s_, t: (L * .11 + .05 + .5 * s_, .04 * math.sin(s_ * 9), 2.05 + .42 * t - .20 * s_ - .14 * abs(math.sin(s_ * 11)) * (1 - t)), 14, 2, cloth('#a8483c'))
        if bird:
            p = h.pt(.985)
            gull(g, p[0] - .06, 0, p[2] + .06, True, 'cry', 1.1)
        g.build()
        p = h.pt(.86)
        if label:
            _letters(h, label, .62, .20, '#d8d0bc', .16, flip)
    _put(o, X(u), D(y, _wz(K)) + .9 * k, _wz(K) - .72 * k, k, flip, math.radians(lean) * (-1 if flip else 1))
    foam(K, u - L * 12 * k, u + L * 11 * k, y + 1.5, .10, gaps=.2)
    return o


def freighter(K, u, y, label='ALDER STAR', c='#7a3438', L=30., k=.2, d=None, flip=False, lit=False, smoke=True, name=None, **mv):
    """cargo ship far out, as a small sharp picture: 168 units long at k = .2. name: it slowly passes"""
    r = R()
    with grab() as o:
        g = G('freighter')
        hull, wh, dk = paint(c, .6, .5, .6), paint('#e8e2d2', .5, .4, .5), paint('#c8a050', .6, .4, .5)
        pts = [(-L / 2, 1.2), (-L / 2 + 1.0, 0), (L / 2 - 2.4, 0), (L / 2, 4.6), (L / 2 - 4., 3.7), (L / 2 - 4.2, 3.0), (-L / 2 + 6., 2.8), (-L / 2, 3.2)]
        g.slab(pts, -2., 2., hull)
        g.slab([(-L / 2 + .9, 0), (L / 2 - 2.4, 0), (L / 2 - 2.05, .62), (-L / 2 + .45, .62)], -2.05, 2.05, paint('#3a2a30', .7))
        g.box(-L / 2 + .3, L / 2 - 4.2, -2.06, -2., 2.60, 2.80, wh)
        x = -L / 2 + 1.0                                                          # bridge aft
        for i, (w, hh) in enumerate(((5.2, 1.5), (4.4, 1.4), (3.6, 1.4), (4.4, .35))):
            g.box(x + .1 * i, x + .1 * i + w, -1.9 + .1 * i, 1.6, 2.9 + sum((1.5, 1.4, 1.4, .35)[:i]), 2.9 + sum((1.5, 1.4, 1.4, .35)[:i + 1]), wh)
            for j in range(6 if i < 3 else 0):
                q = x + .1 * i + w * (j + .5) / 6
                g.quad(q - .20, q + .20, 3.4 + i * 1.42, 3.95 + i * 1.42, -1.92 + .1 * i, emit('#ffd890', 2., 2.6) if lit and r.random() < .7 else flat('#26394a', .3))
        g.lathe([(.9, 0), (.8, 1.9), (.7, 1.9), (0, 1.8)], x + 1.6, .3, 7.4, paint('#2c4a6a', .5, .4, .5), 14)
        g.lathe([(.87, .9), (.85, 1.35)], x + 1.6, .3, 7.4, paint('#e8b83a', .5), 14)
        for i, q in enumerate((-L * .10, L * .12, L * .27)):                         # cargo masts and hatches
            g.tube([(q, 0, 2.8), (q, 0, 9.2 - i * .4)], [.24, .14], dk, 7)
            for sd in (-1, 1):
                g.tube([(q, 0, 4.0), (q + sd * 3.1, 0, 7.4)], .11, dk, 5)
                g.tube([(q, 0, 8.6), (q + sd * 3.1, 0, 7.4)], .04, flat('#2a2630'), 3)
            g.box(q + .7, q + 3.2, -1.5, 1.2, 2.8, 3.7, paint(r.choice(['#4a6a5a', '#8a5a3a', '#5a5a6a']), .6, .4, .5))
        g.tube([(L / 2 - 2., 0, 3.9), (L / 2 - 2., 0, 7.)], .10, wh, 5)
        if lit:
            for q, z in ((L / 2 - 2., 7.), (-L * .10, 9.3), (x + 3., 7.8)):
                g.ball(q, -.2, z, .22, emit('#fff0c8', 8, 3.), 6)
        for i in range(0, 60):                                                    # railing
            g.box(-L / 2 + 6 + i * (L - 10.5) / 60, -L / 2 + 6.05 + i * (L - 10.5) / 60, -2.02, -1.98, 2.8, 3.35, wh, skip='kb')
        g.box(-L / 2 + 6, L / 2 - 4.3, -2.02, -1.98, 3.32, 3.40, wh)
        g.build()
        text(label, L / 2 - 6.6, 1.75, .95, flat('#f0eadc'), 'BebasNeue-Regular.ttf', y=-2.06, ext=.01, bev=0, name='t sharp')
    _put(o, X(u), D(y, _wz(K)) if d is None else d, _wz(K), k, flip)
    f = -1 if flip else 1
    if smoke:
        _smoke(K, u + f * (x + 1.6) * core.S * k, SY(_wz(K) + 9.4 * k, D(y, _wz(K))), 2)
    if name:
        afloat(K, name, u, y, o, **dict(dict(to=(40 * f, 0), period=120., bob=(.4, 7., .4), shadow=False), **mv))
    return o


# ================================================================================================= bridges
@cached
def _riveted(c='#4a6a5e', sx=.16, sz=.30, r=.022, rust=.4):
    """painted steel with rows of rivets every sx metres along and sz metres across"""
    s = Sh('riveted')
    uv = s.xyz(s.uv())
    a, b = s.mul(s.sub(s.fract(s.ma('DIVIDE', uv[0], sx)), .5), sx), s.mul(s.sub(s.fract(s.ma('DIVIDE', uv[1], sz)), .5), sz)
    q = s.ma('SQRT', s.add(s.mul(a, a), s.mul(b, b)))
    dot, ring_q = s.smooth(q, r, r * .75), s.mul(s.smooth(q, r * 2.6, r * 1.2), .5)
    n, n2, base = s.noise(s.pos(), 2.2, 6, .65), s.noise(s.pos(), 11., 5, .7), lin(c)
    col = s.mix(n, [x * .74 for x in base], [x * 1.16 for x in base])
    col = s.mix(s.mul(ring_q, .45), col, s.times(col, (.55, .5, .5)))
    col = s.mix(s.mul(s.smooth(s.add(s.mul(n, .5), s.mul(n2, .5)), .60 - .10 * rust, .72 - .10 * rust), .85), col, s.mix(n2, lin('#5a2c1c'), lin('#a85a30')))
    return s.pbr(s.hue(col, .06), .5, .25, s.bump(s.add(s.mul(dot, 1.), s.mul(n2, .10)), .8, .014))


def _lantern(g, x, d, z, h=2.6, c='#2f4a44', s=1., power=0):
    """cast lamp post with a glazed lantern, h metres high"""
    m = paint(c, .4, .3, .5)
    g.lathe([(.16 * s, 0), (.16 * s, .10), (.11 * s, .16), (.10 * s, .55), (.065 * s, .62), (.045 * s, .75), (.036 * s, h * .55), (.055 * s, h * .57), (.034 * s, h * .60), (.030 * s, h - .50), (.06 * s, h - .46), (.03 * s, h - .40)], x, d, z, m, 14)
    g.tube([(x - .22 * s, d, z + h - .62), (x + .22 * s, d, z + h - .62)], .014, m, 5)
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4
        g.tube([(x + .075 * s * math.cos(a), d + .075 * s * math.sin(a), z + h - .40), (x + .125 * s * math.cos(a), d + .125 * s * math.sin(a), z + h - .10)], .010, m, 4)
    g.lathe([(.070 * s, h - .39), (.115 * s, h - .11), (0, h - .11)], x, d, z, emit('#ffe2a8', 6, 2.9), 10)
    g.lathe([(.16 * s, h - .11), (.10 * s, h - .02), (.04 * s, h + .03), (.04 * s, h + .07), (0, h + .12)], x, d, z, m, 12)
    if power:
        light('POINT', (x, d - .05, z + h - .25), power, '#ffc880', .12)


def pennants(K, p, q, sag=10, n=None, colors=('#d8402e', '#f0c040', '#2f7a9a', '#f4eee0', '#3a8a5a'), size=.26, d=-.2, name=None, amp=1.2):
    """string of small flags between two screen points p and q, hung at depth d. name: it sways in the game (keep it shorter than 120 units then)"""
    r = R()
    L = math.hypot(q[0] - p[0], q[1] - p[1]) / core.S
    n = n or max(3, int(L / (size * 1.25)))
    with grab() as o:
        g = G('pennants')
        at = lambda t: (X(p[0] + (q[0] - p[0]) * t), d, Z(p[1] + (q[1] - p[1]) * t + sag * 4 * t * (1 - t), d))
        g.tube([at(i / 24) for i in range(25)], .008, manila('#e8dcc0'), 4)
        for i in range(n):
            a, b, c = at((i + .12) / n), at((i + .88) / n), at((i + .5) / n)
            y = d + r.uniform(-.05, .05)
            g.poly([a, b, (c[0] + r.uniform(-.03, .03), y, c[2] - size * r.uniform(1.0, 1.15))][::-1], cloth(colors[i % len(colors)]))
        g.build()
    if name:
        K.sprite(name, 'sway', p[0], p[1], o, amp=amp, speed=.8)
    return o


def quay_side(K, u, y0, y1, w=.42, c='#a89c8c', z=0., lip=.05, side=1):
    """edge of a quay that runs into the picture (left bank side = 1: water on its right): one row of big stones between the screen lines y0 and y1"""
    r, g, d = R(), G('quay side'), D(y1, z)
    x0, x1 = (X(u) - w, X(u)) if side > 0 else (X(u), X(u) + w)
    ms = [stone(hexmix(c, q, t), edgewear=True, grime=.5) for q, t in (('#ffffff', .1), ('#5a5460', .12), ('#f4e4c8', .22))]
    while d < D(y0, z) - .05:
        q = min(D(y0, z), d + r.uniform(.8, 1.4))
        g.box(x0, x1, d + .008, q - .008, z - 1.2, z + lip + r.uniform(-.006, .006), r.choice(ms), skip='kb')
        d = q
    return g.build()


def iron_bridge(K, u0, u1, y0=252, y1=316, peak=84, label='MILL CUT BRIDGE', c='#2f6a64', deck='#a08260', bulbs_=True, flags=True, power=46, name='bridge'):
    """iron footbridge people walk over: flat deck between the screen lines y0 and y1, a latticed arch with hangers, railing, name board, bulbs and flags along its far side, a riveted beam along its near side and iron piles in the water below. peak = screen line of the crown. Water must lie under it (surface to y 360)"""
    a, b, d1, d0, wz = X(u0), X(u1), D(y0), D(y1), _wz(K)
    L, H = b - a, (y0 - peak) / 26.63
    m, m2, rv = paint(c, .4, .35, .5, under='#7a4a34'), paint(shade(c, .18), .4, .3, .4), _riveted(c, .15, .2)
    g = G('footbridge')
    timbering(g, a - .25, b + .25, d0 + .10, d1 - .08, -.07, 0, 'y', deck, .23, new=.04)
    for x in (a - .1, b + .1):                                                    # steel plates where bridge and quay meet
        g.box(x - .22, x + .22, d0 + .05, d1 - .05, -.02, .010, _riveted('#6a6c74', .16, .5, .014, .6))
    g.box(a - .25, b + .25, d0 - .06, d0 + .10, -.40, .10, rv)                       # near beam
    g.box(a - .25, b + .25, d0 - .10, d0 + .14, .08, .115, m)
    g.box(a - .25, b + .25, d0 - .10, d0 - .02, -.44, -.40, m)
    n = max(4, int(L / 1.3))
    for i in range(n + 1):
        x = a + L * i / n
        g.box(x - .035, x + .035, d0 - .09, d0 - .05, -.40, .08, m, skip='kb')
    for i in range(3):                                                            # below the deck
        g.box(a, b, d0 + .6 + i * 1.6, d0 + .8 + i * 1.6, -.36, -.07, flat('#1c2226', .8))
    for t in (.26, .74):
        for sd, dd in ((-1, .35), (1, .35), (-1, 2.2), (1, 2.2)):
            x = a + L * t + sd * .55
            g.lathe([(.11, 0), (.11, -wz)], x, d0 + dd, wz - .3, rv, 12)
            g.lathe([(.125, .22), (.13, .42), (.115, .62)], x, d0 + dd, wz - .3, leaf('#38502c', '#5a7038'), 12)
        g.tube([(a + L * t - .55, d0 + .30, wz + .1), (a + L * t + .55, d0 + .30, -.42)], .030, m, 5)
        g.tube([(a + L * t + .55, d0 + .30, wz + .1), (a + L * t - .55, d0 + .30, -.42)], .030, m, 5)
        g.box(a + L * t - .75, a + L * t + .75, d0 + .22, d0 + .48, -.44, -.34, m)
    g.box(a - .25, b + .25, d1 - .08, d1 + .10, -.40, .12, rv)                       # far beam
    lo = lambda t: .12 + (H - .62) * 4 * t * (1 - t)
    hi = lambda t: lo(t) + .50 + .30 * abs(2 * t - 1) ** 2
    q, N = d1 + .04, 34
    for f, w in ((lo, .11), (hi, .12)):
        for i in range(N):
            t0, t1 = i / N, (i + 1) / N
            _bar(g, a + L * t0 - .01, f(t0), a + L * t1 + .01, f(t1), w, q - .10, q + .06, m)
    for i in range(N):
        t0, t1 = i / N, (i + 1) / N
        _bar(g, a + L * t0, lo(t0), a + L * t0, hi(t0), .045, q - .06, q + .02, m)
        _bar(g, a + L * t0, lo(t0), a + L * t1, hi(t1), .035, q - .05, q - .01, m)
        _bar(g, a + L * t0, hi(t0), a + L * t1, lo(t1), .035, q - .02, q + .02, m)
    nh = max(6, int(round(L / 1.2)))
    for i in range(1, nh):
        t = i / nh
        if lo(t) > 1.3:
            g.tube([(a + L * t, q - .02, .12), (a + L * t, q - .02, lo(t))], .020, m, 6)
            for z, w in ((1.45, .045), (.18, .05), (lo(t) - .08, .055)):
                g.ball(a + L * t, q - .02, z, w, m2, 7)
    for x in (a - .05, b + .05):                                                  # end posts
        g.box(x - .24, x + .24, q - .28, q + .28, 0, .34, m)
        g.box(x - .17, x + .17, q - .21, q + .21, .34, 1.62, rv)
        g.box(x - .22, x + .22, q - .26, q + .26, 1.62, 1.74, m2)
        g.lathe([(.17, 0), (.10, .10), (.05, .14), (.12, .26), (.10, .40), (0, .46)], x, q, 1.74, m2, 14)
        g.lathe([(.10, 0), (.10, -.02), (.07, -.03), (0, -.03)], x, q - .22, 1.05, brass(), 14, 'y')
    if label:
        w, z = min(L * .30, len(label) * .235 + .4), H - 1.02
        x = (a + b) / 2
        g.slab([(x - w / 2, z - .24), (x + w / 2, z - .24), (x + w / 2 + .10, z), (x + w / 2, z + .24), (x - w / 2, z + .24), (x - w / 2 - .10, z)], q - .17, q - .13, paint('#1f3a44', .35, .2, .3))
        g.slab([(x - w / 2 - .03, z - .28), (x + w / 2 + .03, z - .28), (x + w / 2 + .15, z), (x + w / 2 + .03, z + .28), (x - w / 2 - .03, z + .28), (x - w / 2 - .15, z)], q - .13, q - .10, paint('#e8c878', .4, .2, .3))
        for sd in (-1, 1):
            g.tube([(x + sd * w * .36, q - .11, z + .28), (x + sd * w * .36, q - .06, lo(.5 + sd * w * .36 / L))], .014, m, 5)
    g.build()
    if label:
        text(label, x, z - .005, .30, flat('#f4e8c8', .4), 'AlfaSlabOne-Regular.ttf', y=q - .175, ext=.012, bev=.003, width=w - .34, name='t sharp')
    railing(K, u0 + 7, u1 - 7, y0, 'cross', 1.0, step=1.2, c=shade(c, .10))
    if bulbs_:
        g, n = G('bridge bulbs'), int(L / .42)
        pts = [(a + L * t, q - .16, lo(t) - .13) for t in ((i + .5) / n for i in range(n)) if lo(t) > 1.7]
        bulbs(g, pts, .038, '#ffdf9a', 3.4)
        g.tube([(x_, y_ + .03, z_ + .06) for x_, y_, z_ in pts], .008, flat('#1c1a22'), 4)
        g.build()
        if power:
            for t in (.3, .7):
                light('POINT', (a + L * t, q - .7, lo(t) - .5), power, '#ffc880', .3)
    if flags:
        z = Z(peak + 40, q - .2)
        for i in range(3):
            pennants(K, (U(a + L * (.20 + .20 * i)), SY(z, q - .2)), (U(a + L * (.40 + .20 * i)), SY(z, q - .2)), 7, size=.24, d=q - .2, name=f'{name}_flags{i}' if name else None)
    foam(K, U(a + L * .26 - .8), U(a + L * .26 + .8), SY(wz, d0 + .22), .06)
    foam(K, U(a + L * .74 - .8), U(a + L * .74 + .8), SY(wz, d0 + .22), .06)


def stone_bridge(K, u0, u1, y=150, k=.36, arches=1, h=1.25, rise=.42, deep=1.5, c='#b0a08c', lamps=True, people=2):
    """old stone bridge seen from the side, over the mouth of a side canal; y = its waterline, h = height of the road above the water in metres before scaling by k / .36, rise = how much it humps. Leave a gap in far_bank(gaps=[(u0, u1)]) for it"""
    r, wz, e = R(), _wz(K), k / .36
    a, b, d = X(u0), X(u1), D(y, wz)
    L, dp = b - a, deep * e
    top = lambda x: wz + e * (h + rise * math.sin(math.pi * min(1, max(0, (x - a) / L))) ** 1.3)
    st_, vs = _wetwall(c, round(wz, 3), round(.30 * k, 3), round(.75 * k, 3), round(.32 * k, 3), '#4a5a34'), stone(hexmix(c, '#fff0d8', .30), edgewear=False)
    g = G('stone bridge')
    pw = L * .13 / arches
    span = (L - pw * (arches + 1)) / arches
    n = 16
    for i in range(arches + 1):                                                   # piers
        x0 = a + i * (span + pw)
        for j in range(3):
            p, q = x0 + pw * j / 3, x0 + pw * (j + 1) / 3
            g.poly([(p, d, wz - .3), (q, d, wz - .3), (q, d, top(q)), (p, d, top(p))], st_)
        if 0 < i < arches:
            g.prism([(d - .30 * e, wz - .3), (d, wz - .3), (d, wz + .75 * e), (d - .30 * e, wz + .5 * e)], x0 + pw * .15, x0 + pw * .85, st_)
    for i in range(arches):
        x0 = a + pw + i * (span + pw)
        crown = top(x0 + span / 2) - .20 * e - wz
        arc = [(x0 + span / 2 - span / 2 * math.cos(math.pi * t / n), wz + crown * math.sin(math.pi * t / n) ** .85) for t in range(n + 1)]
        for (p, zp), (q, zq) in zip(arc, arc[1:]):
            g.poly([(p, d, zp), (q, d, zq), (q, d, top(q)), (p, d, top(p))], st_)
            g.poly([(p, d + dp, zp), (q, d + dp, zq), (q, d, zq), (p, d, zp)], flat('#4a4440', .9))
        for t in range(n):                                                        # wedge stones round the arch
            t0, t1 = math.pi * (t + .06) / n, math.pi * (t + .94) / n
            f = lambda t, o_: (x0 + span / 2 - (span / 2 + o_) * math.cos(t), d - .035 * e, wz + (crown + o_) * math.sin(t) ** .85)
            w = .13 * e * (1.5 if t in (n // 2 - 1, n // 2) else 1.)
            g.poly([f(t0, 0), f(t1, 0), f(t1, w), f(t0, w)][::-1], vs)
            g.poly([f(t0, w), f(t1, w), (f(t1, w)[0], d, f(t1, w)[2]), (f(t0, w)[0], d, f(t0, w)[2])], vs)
    n = 22
    for i in range(n):
        p, q = a + L * i / n, a + L * (i + 1) / n
        for y0, y1, hh in ((d - .06 * e, d + .14 * e, .34 * e), (d + dp - .1 * e, d + dp + .06 * e, .34 * e)):      # parapets
            g.poly([(p, y0 + .03, top(p)), (q, y0 + .03, top(q)), (q, y0 + .03, top(q) + hh), (p, y0 + .03, top(p) + hh)], st_)
            g.poly([(p, y0 - .02, top(p) + hh), (q, y0 - .02, top(q) + hh), (q, y0 - .02, top(q) + hh + .05 * e), (p, y0 - .02, top(p) + hh + .05 * e)], vs)
            g.poly([(p, y0 - .02, top(p) + hh + .05 * e), (q, y0 - .02, top(q) + hh + .05 * e), (q, y1, top(q) + hh + .05 * e), (p, y1, top(p) + hh + .05 * e)], vs)
        g.poly([(p, d + .1 * e, top(p)), (q, d + .1 * e, top(q)), (q, d + dp, top(q)), (p, d + dp, top(p))], cobble('#a89c8e', .12, .085, .15, .3))
    if lamps:
        for t in (.0, 1.) if L < 4 else (0, .5, 1.):
            _lamp(g, a + L * t, d + .02, top(a + L * t) + .36 * e, .85 * e, k)
            _street_light(K, a + L * t, d + .02, top(a + L * t) + 1.15 * e, y)
    g.box(a + L * .5 - .16 * e, a + L * .5 + .16 * e, d - .08 * e, d - .05 * e, top((a + b) / 2) - .02 * e, top((a + b) / 2) + .24 * e, vs)
    g.build()
    for i in range(0 if K.asleep else people):
        x = a + L * (i + r.uniform(.2, .8)) / people
        person('town' + 'abcd'[(i + int(u0)) % 4], x, d + .5 * e, top(x), 'idle', i % 4, r.random() < .5, .2, k=k, dress=r.randrange(1, 9))
    foam(K, u0, u1, y + 1., .04, gaps=1.2)


def _gear(g, x, d, z, r, n, m, w=.16, a0=0.):
    """cog wheel facing the viewer"""
    g.ring(x, d, z, r * .78, r * .94, d - w / 2, d + w / 2, m, 28)
    g.lathe([(r * .22, -w * .6), (r * .22, w * .6)], x, d, z, m, 14, 'y')
    g.lathe([(r * .22, -w * .6), (0, -w * .62)], x, d, z, m, 14, 'y')
    for i in range(5):
        a = a0 + i * 1.2566
        _bar(g, x + r * .18 * math.cos(a), z + r * .18 * math.sin(a), x + r * .82 * math.cos(a), z + r * .82 * math.sin(a), r * .16, d - w * .3, d + w * .3, m)
    for i in range(n):
        a = a0 + i * 6.2832 / n
        _bar(g, x + r * .90 * math.cos(a), z + r * .90 * math.sin(a), x + r * 1.04 * math.cos(a), z + r * 1.04 * math.sin(a), r * 3.0 / n, d - w / 2, d + w / 2, m)


def bascule(K, u, state='up', u1=None, y0=172, y1=214, ang=62., c='#3f6e7a', weight='22 TONS', name='bascule', power=50):
    """drawbridge across a harbour mouth, hinged at x = u, its leaf reaching to u1 (None: past the edge of the room). state 'up': the leaf towers over open water, red lamps blink, the barrier is shut; 'down': a road between the screen lines y0 and y1 that joins the ground in front of it, green lamps, barrier open; None: towers, beams and sill without leaf, lamps and barrier, for the base picture under both story states. For cm_pier: bascule(K, 1194, 'down' if K.state == 'bridge_down' else 'up') inside the region (1174, 1440, 0, 214)"""
    a, b = X(u), X(u1 or K.W + 70)
    d0, d1, L, up = D(y1) + .06, D(y0), b - X(u), state == 'up'
    t = math.radians(ang) if up else 0.
    co, si = math.cos(t), math.sin(t)
    rv, m, m2, hz = _riveted(c, .17, .28), paint(c, .45, .45, .5, under='#8a4a30'), paint(shade(c, .2), .45, .4, .4), paint('#e8b83a', .5, .4, .4)
    zp, wz = -.12, _wz(K)
    P = lambda s_, h: (a + s_ * co - h * si, zp + s_ * si + h * co)               # s_ metres along the leaf, h above its axis
    g = G('drawbridge')
    g.box(a - .9, a + .02, d0 - .05, d1 + .3, wz - .3, -.02, _wetwall('#8a8078', round(wz, 3), .3, .9, .4), skip='kb')      # sill
    g.box(a - .34, a + .02, d0, d1, -.03, .012, _riveted('#5a5c64', .15, .4, .016, .6))
    if state:
        n = max(8, int(round(L / .95)))
        for y in (d0 + .04, d1 - .22):                                            # main girders: plate web, flanges, stiffeners
            top, bot = .02, lambda s_: -.80 + .35 * max(0., s_ / L - .3)
            for i in range(n):
                s0, s1 = L * i / n, L * (i + 1) / n
                q = [P(s0, bot(s0)), P(s1, bot(s1)), P(s1, top), P(s0, top)]
                g.slab(q, y + .04, y + .14, rv)
                _bar(g, *P(s0, bot(s0)), *P(s1, bot(s1)), .07, y - .03, y + .21, m)
                _bar(g, *P(s0, top), *P(s1, top), .07, y - .03, y + .21, m)
                _bar(g, *P(s0, bot(s0)), *P(s0, top), .05, y - .02, y + .2, m2)
        s_ = 0.
        ms = [wood(q, along='y', grime=.3, tone=.2) for q in ('#8a7258', '#7a6450', '#96805f')]
        while s_ < L:                                                             # planks of the roadway
            p, q, r_, w_ = P(s_ + .005, .06), P(min(L, s_ + .235), .06), P(min(L, s_ + .235), .11), P(s_ + .005, .11)
            g.slab([p, q, r_, w_], d0 - .02, d1 + .02, R().choice(ms))
            s_ += .24
        for i in range(int(L / 1.6)):                                             # dashed line along the road
            p, q = P(.5 + i * 1.6, .114), P(1.3 + i * 1.6, .114)
            ym = (d0 + d1) / 2
            g.poly([(p[0], ym - .06, p[1]), (q[0], ym - .06, q[1]), (q[0], ym + .06, q[1]), (p[0], ym + .06, p[1])], st.line_paint('#e0b040', .4))
        yr, n = d1 - .06, max(6, int(L / 1.1))                                    # lattice railing at the far edge
        for i in range(n + 1):
            s0, s1 = .3 + (L - .3) * i / n, .3 + (L - .3) * (i + 1) / n
            _bar(g, *P(s0, .1), *P(s0, 1.12), .06, yr, yr + .06, m2)
            if i < n:
                for h_ in (.24, 1.10):
                    _bar(g, *P(s0, h_), *P(s1, h_), .05, yr, yr + .05, m2)
                _bar(g, *P(s0, .24), *P(s1, 1.10), .035, yr + .01, yr + .04, m2)
                _bar(g, *P(s0, 1.10), *P(s1, .24), .035, yr + .01, yr + .04, m2)
        if up:
            for i in range(1, int(L / 1.4)):                                      # cross beams seen from below
                p = P(i * 1.4, -.34)
                g.box(p[0] - .06, p[0] + .06, d0 + .1, d1 - .1, p[1] - .16, p[1] + .16, m)
    e, h, F, T, bh = .95, 5.0, 4.3, 1.75, .20                                        # towers, balance beams, counterweight
    px = a + e
    for y in (d0 - .14, d1 + .16):
        for sd in (-1, 1):
            _bar(g, a + e + sd * .62, 0, a + e + sd * .12, h + .1, .20, y - .09, y + .09, rv)
        for z in (.9, 1.8, 2.7, 3.6):
            w = .62 - .50 * z / h
            _bar(g, px - w, z, px + w, z, .09, y - .05, y + .05, m)
            _bar(g, px - w, z, px + w * .86, z + .9, .045, y - .03, y + .03, m2)
            _bar(g, px + w, z, px - w * .86, z + .9, .045, y - .03, y + .03, m2)
        g.box(px - .80, px + .80, y - .20, y + .20, -.02, .10, stone('#8a8480'))
        g.lathe([(.17, -.16), (.17, .16)], px, y, h + .10, brass(), 16, 'y')
        g.lathe([(.17, -.16), (.06, -.17), (.06, -.20), (0, -.20)], px, y, h + .10, brass(), 16, 'y')
        A = lambda s_, q: (px + s_ * co - q * si, h + .10 + s_ * si + q * co)
        for i in range(8):
            s0, s1 = -T + (F + T) * i / 8, -T + (F + T) * (i + 1) / 8
            w0, w1 = (bh * (1.6 - 1.1 * abs(q) / F) for q in (s0, s1))
            g.slab([A(s0, -w0), A(s1, -w1), A(s1, w1), A(s0, w0)], y - .07, y + .07, rv)
        if state:
            p, q = P(F, 0.), A(F, 0.)
            g.tube([(p[0], y, p[1]), (q[0], y, q[1])], .035, m, 6)
    q0, w0, w1 = A(-T, 0.), .62, .62                                              # the block between the beams
    con, y_ = concrete('#a8a298'), (d0 - .02, d1 + .04)
    cr = lambda x, z: (q0[0] + x * co - z * si, q0[1] + x * si + z * co)
    g.slab([cr(-w0, -w1), cr(w0, -w1), cr(w0, w1), cr(-w0, w1)], y_[0] - .26, y_[1] + .26, con)
    for i in range(5):                                                            # yellow and black edge
        x0, x1 = -w0 + 2 * w0 * i / 5, -w0 + 2 * w0 * (i + 1) / 5
        g.slab([cr(x0, -w1 - .01), cr(x1, -w1 - .01), cr(x1, -w1 + .20), cr(x0, -w1 + .20)], y_[0] - .275, y_[0] - .262, hz if i % 2 else flat('#1c1a22'))
    gx, gz = a + .16, .62
    _gear(g, gx, d0 - .32, gz, .50, 22, m2, .14, t)
    _gear(g, gx + .70, d0 - .32, gz + .22, .22, 10, hz, .16, .2 - 2 * t)
    g.build()
    text(weight, q0[0] + .10 * si, q0[1] + .12 * co, .26, flat('#2a2630'), 'StardosStencil-Bold.ttf', y=y_[0] - .275, ext=.002, bev=0, rot=-t, name='t sharp')
    # signal on the near tower
    col, zz, xs = ('#ff3a2a', '#3a4a3a') if up else ('#4a2a2a', '#4aff8a'), 2.55, px
    g = G('signal')
    g.box(xs - .17, xs + .17, d0 - .40, d0 - .24, zz - .36, zz + .36, paint('#1c1a22', .5, .2, .3))
    for i in (0, 1):
        g.lathe([(.125, 0), (.125, -.10), (.115, -.10), (.115, 0)], xs, d0 - .40, zz + .17 - i * .34, flat('#1c1a22'), 14, 'y')
    if not state:
        for i in (0, 1):
            g.lathe([(.105, 0), (.07, -.03), (0, -.045)], xs, d0 - .402, zz + .17 - i * .34, flat('#4a2a2a' if i == 0 else '#3a4a3a', .3, .5), 14, 'y')
    g.build()
    if not state:
        return
    with grab() as o:
        g = G('signal lamp')
        for i in (0, 1):
            on = (i == 0) == up
            g.lathe([(.105, 0), (.07, -.03), (0, -.045)], xs, d0 - .402, zz + .17 - i * .34, emit(col[i], 10, 3.6) if on else flat(col[i], .3, .5), 14, 'y')
        g.build()
        if power:
            light('POINT', (xs, d0 - .75, zz + (.17 if up else -.17)), power * .5, col[0 if up else 1], .08)
    ux, uy = U(xs), SY(zz, d0 - .4)
    if up and name:
        K.flicker(name + '_red', (ux - 26, ux + 26, uy - 22, uy + 26), o, 'blink', period=1.8, duty=.6)
        K.glow(ux, uy - 5, 34, '#ff4030', .22, link=name + '_red')
    elif name:
        K.glow(ux, uy + 5, 30, '#50ff90', .18)
    barrier(K, u + 62, 217, not up, min(6.2, L * .62), name=name and name + '_bar')


def barrier(K, u, y=217, open_=False, w=5., label='STOP', side=1, name=None):
    """red and white barrier arm at the edge of a quay, with a round sign and small red lamps that blink; it lies along the picture to the right (side = -1: left)"""
    x, d, g = X(u), D(y) + .16, G('barrier')
    dark, A, B = paint('#3a3a46', .5, .4, .5), paint('#d8382c', .45, .3, .4), paint('#f0eadc', .45, .3, .4)
    g.box(x - .17, x + .17, d - .13, d + .15, 0, 1.12, paint('#e8b83a', .5, .5, .5))
    g.box(x - .19, x + .19, d - .15, d + .17, 1.12, 1.18, dark)
    g.box(x - .10, x + .10, d - .142, d - .13, .30, .80, dark)
    t, z = (math.radians(80) if open_ else 0.), 1.0
    P = lambda s_, h: (x + side * (s_ * math.cos(t) - h * math.sin(t)), z + s_ * math.sin(t) + h * math.cos(t))
    n = max(4, int(w / .5))
    for i in range(n):
        _bar(g, *P(w * i / n, 0), *P(w * (i + 1) / n, 0), .11 - .03 * i / n, d - .22, d - .17, A if i % 2 else B)
    g.box(P(-.45, 0)[0] - .20, P(-.45, 0)[0] + .20, d - .26, d - .13, P(-.45, 0)[1] - .16, P(-.45, 0)[1] + .16, dark)
    _bar(g, *P(-.5, 0), *P(0, 0), .09, d - .22, d - .17, dark)
    if not open_:
        for i in range(1, n):                                                     # hanging lattice
            p = P(w * i / n, 0)
            g.tube([(p[0], d - .19, p[1]), (p[0], d - .19, .30)], .010, B, 4)
        g.tube([(P(w / n, 0)[0], d - .19, .30), (P(w * (n - 1) / n, 0)[0], d - .19, .30)], .012, A, 4)
        g.box(P(w, 0)[0] - .05, P(w, 0)[0] + .05, d - .18, d - .10, 0, .94, dark)
    c = P(w * .5, 0)
    g.lathe([(.27, 0), (.27, -.02), (0, -.02)], c[0], d - .23, c[1], paint('#f0eadc', .4, .2, .3), 24, 'y')
    g.lathe([(.24, 0), (0, 0)], c[0], d - .253, c[1], paint('#c8302a', .4, .2, .3), 24, 'y')
    g.build()
    text(label, c[0], c[1], .17, flat('#f8f2e6'), 'BebasNeue-Regular.ttf', y=d - .257, ext=.002, bev=0, name='t sharp')
    if not open_:
        with grab() as o:
            g = G('barrier lamps')
            for q in (.22, .78):
                p = P(w * q, .13)
                g.lathe([(.05, 0), (.055, .09), (0, .12)], p[0], d - .20, p[1] - .06, emit('#ff4030', 7, 3.4), 9)
            g.build()
        if name:
            p, q = U(P(w * .2, 0)[0]), U(P(w * .8, 0)[0])
            yy = SY(1.08, d - .2)
            K.flicker(name, (min(p, q) - 6, max(p, q) + 6, yy - 8, yy + 8), o, 'blink', period=1.8, duty=.5, phase=.5)


def bridge_house(K, u, w=72, h=6.0, label='DRAWBRIDGE', c='#a8503e', keeper=True, power=45, name='keeper', d=0.):
    """brick tower of a bridge keeper: glazed cabin with levers on top, door, notice of opening hours, clock, lifebuoy, wall lamp; u = middle, w in units, h = height of the roof edge in metres"""
    r, x, W = R(), X(u), w / core.S
    x0, x1, zc = x - W / 2, x + W / 2, h - 1.65
    if K.asleep:                                                                  # the levers have a night light, the keeper has a bed
        power, keeper = power * .22, False
    br, tr, fr = brick(c), stone('#c8b8a0', edgewear=True), paint('#2f5a54', .45, .35, .4)
    g = G('bridge house')
    g.box(x0, x1, d, d + 1.8, 0, zc, br)
    g.box(x0 - .05, x1 + .05, d - .06, d, 0, .36, tr)
    g.box(x0 - .10, x1 + .10, d - .12, d + 1.9, zc, zc + .12, tr)
    for i in range(int(W / .24)):
        q = x0 + .06 + i * .24
        g.box(q, q + .12, d - .09, d, zc - .11, zc, tr, skip='k')
    for sd in (-1, 1):
        for i in range(int(zc / .36)):
            g.box(x + sd * W / 2 - (.20 if i % 2 else .13), x + sd * W / 2 + .02, d - .022, d, i * .36 + .36, i * .36 + .70, tr, skip='k') if sd > 0 else g.box(x0 - .02, x0 + (.20 if i % 2 else .13), d - .022, d, i * .36 + .36, i * .36 + .70, tr, skip='k')
    dx = x - W * .13                                                              # door with a step
    g.box(dx - .47, dx + .47, d - .05, d, 0, 2.18, fr)
    g.box(dx - .39, dx + .39, d - .065, d - .05, 0, 2.06, paint('#2f6a64', .45, .4, .5))
    for q0, q1 in ((.18, .86), (1.0, 1.50)):
        for sd in (-1, 1):
            g.box(dx + sd * .19 - .14, dx + sd * .19 + .14, d - .078, d - .065, q0, q1, paint('#3f7f78', .45, .3, .4))
    g.quad(dx - .30, dx + .30, 1.60, 1.96, d - .070, emit('#ffcf88', 1.5, 1.8) if not K.asleep else flat('#26394a', .2, .6))
    g.box(dx - .012, dx + .012, d - .08, d - .068, 1.58, 1.98, fr)
    g.ball(dx + .30, d - .10, .98, .032, brass(), 8)
    g.box(dx - .60, dx + .60, d - .42, d - .05, 0, .11, tr)
    zz, n = zc + .12, 4                                                           # the cabin
    g.box(x0 + .02, x1 - .02, d + .04, d + 1.7, zz, zz + .42, paint('#2f6a64', .45, .4, .5), skip='kb')
    g.quad(x0 + .04, x1 - .04, zz + .42, h, d + 1.5, roomwall('#c8a878', '#8a5a3a'))
    for i in range(n + 1):
        q = x0 + .05 + (W - .10) * i / n
        g.box(q - .035, q + .035, d + .01, d + .09, zz + .42, h - .10, fr)
    g.box(x0, x1, d + .0, d + .10, h - .14, h - .02, fr)
    g.box(x0, x1, d - .02, d + .12, zz + .40, zz + .46, tr)
    g.quad(x0 + .08, x1 - .08, zz + .46, h - .14, d + .06, glass())
    for i in range(3):                                                            # levers
        q = x + W * (.10 + .11 * i)
        g.tube([(q, d + .55, zz + .2), (q + .06 * (i - 1), d + .45, zz + .86)], .016, steel(), 5)
        g.ball(q + .06 * (i - 1), d + .45, zz + .88, .036, flat(['#d8382c', '#3a8a5a', '#e8b83a'][i], .3, .6), 8)
    g.box(x0 + .10, x1 - .10, d + .52, d + .80, zz + .1, zz + .34, wood('#6a4630'))
    g.box(x0 - .26, x1 + .26, d - .30, d + 1.9, h - .02, h + .07, paint('#e8dcc4', .5, .4, .4))                    # roof
    g.prism([(d - .30, h + .07), (d + 1.9, h + .07), (d + .8, h + .66)], x0 - .26, x1 + .26, tiles('#5a5f6e', .16, .13))
    g.tube([(x + W * .3, d + .8, h + .5), (x + W * .3, d + .8, h + 1.7)], .022, steel(), 5)
    g.poly([(x + W * .3, d + .8, h + 1.66), (x + W * .3 + .52, d + .82, h + 1.54), (x + W * .3, d + .8, h + 1.38)], cloth('#d8402e'))
    ls = zc - .50                                                                 # sign
    g.box(x0 + .08, x1 - .08, d - .07, d - .02, ls - .20, ls + .20, paint('#1f3a44', .4, .3, .4))
    clock_(g, x + W * .33, d - .035, 2.72, .19, None, 4.2)
    ringbuoy(g, x + W * .34, d - .06, 1.62, .22)
    g.tube([(x1 - .05, d - .06, zc - .1), (x1 - .05, d - .06, .1)], .038, galv(), 7)
    g.build()
    text(label, x, ls, .24, flat('#f4e8c8', .4), 'AlfaSlabOne-Regular.ttf', y=d - .074, ext=.010, bev=.002, width=W - .40, name='t sharp')
    card(art2d.board(('OPENS', 'AT 7', 'AT NOON', 'AT 5'), '#f0e8d4', '#a8302a', '#1c1a22', w=170, h=190), x + W * .345, .92, .40, .46, d - .03, name='card sharp')
    if power:
        light('AREA', (x, d + .7, h - .20), power, '#ffc880', W * .7, (0, 0, 0))
    if keeper:
        if name:
            geo.living(name, 'townb', x - W * .16, d + 1.0, zz - .62, 'talk', 4, 3., wait=[3., 8.], clip=(U(x - W * .16) - 16, U(x - W * .16) + 16, SY(h - .1, d), SY(zz + .44, d)), dress=5)
        else:
            person('townb', x - W * .16, d + 1.0, zz - .62, 'idle', 1, dress=5)
    g = G('house lamp')
    gooseneck(g, U(dx), d, 2.62, '#ffc880', 26)
    g.build()


def truss(K, u0=None, u1=None, y0=34, y1=183, d=.6, step=80, c='#5a7a70', sign=None, sign_at=None, dirt=.5):
    """steel girder of a road bridge behind the pavement: chords at the screen lines y0 and y1 (measured at depth d), uprights every `step` units, crossed diagonals, gusset plates with rivets. sign = words of a yellow height board at x = sign_at. Look through it at the river (surface behind y1)"""
    r = R()
    a, b = _ends(K, 0 if u0 is None else u0, K.W if u1 is None else u1)
    z0, z1, s_ = Z(y1, d), Z(y0, d), step / core.S
    rv, m, m2 = _riveted(c, .17, .26, .022, dirt), paint(c, .55, .55, .6, under='#8a4a30'), paint(shade(c, .16), .55, .5, .5, under='#8a4a30')
    g = G('truss')
    for z, h in ((z0, .52), (z1, .46)):                                           # chords: web and two flanges
        g.box(a, b, d - .02, d + .12, z - h / 2, z + h / 2, rv, skip='kb')
        g.box(a, b, d - .16, d + .20, z + h / 2 - .035, z + h / 2 + .02, m)
        g.box(a, b, d - .16, d + .20, z - h / 2 - .02, z - h / 2 + .035, m)
    n0 = int(math.floor(a / s_))
    for i in range(n0, int(math.ceil(b / s_)) + 1):
        x = i * s_
        for sd in (-1, 1):                                                        # upright: two angles laced together
            g.box(x + sd * .15 - .035, x + sd * .15 + .035, d - .08, d + .06, z0, z1, m, skip='kbt')
        nl = 9
        for j in range(nl):
            p, q = z0 + .5 + (z1 - z0 - 1.) * j / nl, z0 + .5 + (z1 - z0 - 1.) * (j + 1) / nl
            _bar(g, x - .15, p, x + .15, q, .045, d - .07, d - .05, m2)
            _bar(g, x + .15, p, x - .15, q, .045, d - .05, d - .03, m2)
        lo, hi = (z0, z1) if i % 2 else (z1, z0)
        for off, w, mm in ((0., .24, rv),):
            _bar(g, x, lo, x + s_, hi, w, d - .03, d + .05, mm)
        _bar(g, x, hi, x + s_, lo, .10, d + .06, d + .10, m)
        for z in (z0, z1):                                                        # gusset plates
            f = 1 if z == z0 else -1
            p = [(x - .42, z), (x + .42, z), (x + .42, z + f * .30), (x + .20, z + f * .62), (x - .20, z + f * .62), (x - .42, z + f * .30)]
            g.slab(p if f > 0 else p[::-1], d - .115, d - .085, rv)
    g.build()
    if sign:
        x, zz = X(sign_at if sign_at is not None else (u0 or 0) + step * 2.5), z1 - .66
        g = G('height board')
        w = .19 * len(sign) + .5
        g.box(x - w / 2, x + w / 2, d - .24, d - .20, zz - .30, zz + .30, paint('#e8b83a', .5, .45, .5))
        for i in range(6):
            q = x - w / 2 + w * i / 6
            for z in (zz - .30, zz + .24):
                g.poly([(q, d - .243, z), (q + w / 12, d - .243, z), (q + w / 12 + .05, d - .243, z + .06), (q + .05, d - .243, z + .06)], flat('#1c1a22'))
        for sd in (-1, 1):
            g.tube([(x + sd * w * .36, d - .20, zz + .30), (x + sd * w * .36, d - .10, z1 - .2)], .018, iron(), 5)
        g.build()
        text(sign, x, zz, .34, flat('#1c1a22'), 'BebasNeue-Regular.ttf', y=d - .245, ext=.002, bev=0, name='t sharp')


def expansion_joint(K, u, y0=214, y1=344, z=0., w=.36):
    """steel joint where two pieces of a road bridge meet: light plates with a dark zigzag, running across pavement and road between the screen lines y0 and y1"""
    x, d1, d0 = X(u), D(y0, z), D(y1, z)
    g, m, dk = G('expansion joint noink'), metal('#9a9ca2', .75, .30, .35, .35), flat('#17151c')
    g.box(x - w / 2, x + w / 2, d0, d1, z - .1, z + .008, m)
    n = max(4, int((d1 - d0) / .30))
    q, t, h = (d1 - d0) / n, .022, z + .011
    for i in range(n):
        a, b, c = d0 + q * i, d0 + q * (i + .5), d0 + q * (i + 1)
        for p0, p1, y_0, y_1 in ((-1, 1, a, b), (1, -1, b, c)):
            g.poly([(x + p0 * w * .24 - t, y_0, h), (x + p0 * w * .24 + t, y_0, h), (x + p1 * w * .24 + t, y_1, h), (x + p1 * w * .24 - t, y_1, h)], dk)
    for sd in (-1, 1):
        g.box(x + sd * w / 2 - .012, x + sd * w / 2 + .012, d0, d1, z, z + .009, dk, skip='b')
        for i in range(int((d1 - d0) / .9)):
            g.lathe([(.020, .008), (.016, .016), (0, .018)], x + sd * w * .40, d0 + .3 + i * .9, z, m, 7)
    return g.build()


def scupper(K, u, y=248, z=ROAD, name=None):
    """iron grating in the gutter of a bridge with rain water rushing in; name: the water moves"""
    x, d = X(u), D(y, z)
    g, m = G('scupper'), metal('#4a4a52', .6, .5, .5)
    g.box(x - .42, x + .42, d - .17, d + .17, z - .1, z + .006, flat('#0c0a10'))
    for i in range(9):
        q = x - .38 + i * .095
        g.box(q - .022, q + .022, d - .17, d + .17, z, z + .014, m, skip='b')
    for y_ in (d - .19, d + .17):
        g.box(x - .46, x + .46, y_, y_ + .025, z, z + .016, m, skip='b')
    g.build()
    sets = []
    for f in range(4):
        with grab() as o:
            g, r = G('scupper water noink flat'), random.Random(f)
            for sd in (-1, 1):
                for i in range(7):
                    p = x + sd * (.40 + ((i * .37 + f * .09) % 2.2))
                    y_ = d + r.uniform(-.10, .10)
                    L = r.uniform(.16, .34)
                    g.poly([(p, y_, z + .010), (p + sd * L * .5, y_ - .018, z + .010), (p + sd * L, y_, z + .010), (p + sd * L * .5, y_ + .018, z + .010)][::sd], flat('#cfe4ea', .3, .6))
            g.build()
        sets.append(o)
    _frames(K, name, sets, 9, 2)


def _frames(K, name, sets, fps=8, pad=3, **more):
    """sets = one list of objects per picture; without a name only the first one stays"""
    def pose(i):
        for j, o in enumerate(sets):
            for q in o:
                q.hide_render = j != i % len(sets)
    if not name:
        return pose(0)
    b = [geo.bounds(o, pad) for o in sets if o]
    K.anim(name, (min(q[0] for q in b), max(q[1] for q in b), min(q[2] for q in b), max(q[3] for q in b)), len(sets), fps, pose, **more)


# ================================================================================================= fishing gear and things of a quay
def net_rack(K, u, w=64, y=216, h=2.0, colors=('#2f7f78', '#c88a4a'), name=None):
    """nets hung over a timber rack to dry, corks along their edge; y = foot line, h = height in metres. name: they stir in the wind"""
    x0, x1, d, P = X(u - w / 2), X(u + w / 2), D(y) + .36, wood('#8a6a4c', along='z')
    W, g = x1 - x0, G('net rack')
    for x in (x0, x1):
        for sd in (-1, 1):
            g.tube([(x, d + sd * .34, 0), (x, d - sd * .04, h + .14)], .034, P, 6)
        for j in range(3):
            _torus(g, x, d, h - .02 + j * .035, .055, .014, manila(), 10, 4, axis='z')
    g.tube([(x0 - .2, d, h), (x1 + .2, d, h)], .038, wood('#9a7a58'), 7)
    g.tube([(x0, d + .30, .35), (x1, d + .30, .35)], .026, wood('#9a7a58'), 6)
    g.build()
    sets, n = [], 5 if name else 1
    for f in range(n):
        ph = (f / max(1, n - 1) - .5) * 2.4
        with grab() as o:
            g = G('nets')
            for i, (a, b, lo, back) in enumerate(((.02, .64, .28, 0), (.46, .98, .50, 0), (.10, .92, .62, 1))):
                yy = d - .07 - .05 * i if not back else d + .12
                fn = lambda s_, t, a=a, b=b, lo=lo, i=i, yy=yy: (x0 + W * (a + (b - a) * s_) + (.05 * math.sin(ph + t * 2.) + .03 * math.sin(t * 6 + s_ * 5)) * (1 - t), yy - (.07 * math.sin(s_ * 11 + i) + .05 * math.sin(ph + s_ * 3)) * (1 - t * .7), h + .04 - (h - lo - .20 * math.sin(math.pi * s_)) * (1 - t))
                g.sheet(fn, 28, 8, netting([colors[0], colors[1], shade(colors[0], -.3)][i], .095, .19))
                if not back:
                    g.tube([fn(k / 24, 0) for k in range(25)], .012, manila(), 4)
                    for k in range(9):
                        p = fn((k + .5) / 9, 0)
                        g.lathe([(0, -.055), (.038, -.045), (.038, .045), (0, .055)], p[0], p[1] - .02, p[2], flat(['#e8802c', '#f0d8a8', '#e8802c', '#d8602c'][(k + i) % 4], .5), 8, 'x')
            g.build()
        sets.append(o)
    _frames(K, name, sets, 3, 2, mode='pingpong')


def lobster_pot(g, x, d, z=0., w=.68, dp=.44, h=.40, ang=0.):
    """lobster pot: wooden laths over three hoops, netting inside"""
    n0, L, R_ = len(g.v), wood('#b8925c'), wood('#9a7648')
    g.box(-w / 2, w / 2, -dp / 2, dp / 2, 0, .03, L)
    for q in (-w / 2 + .03, 0, w / 2 - .03):
        g.tube([(q, -dp / 2 * math.cos(t), .03 + (h - .03) * math.sin(t)) for t in (i * math.pi / 8 for i in range(9))], .016, R_, 5)
    for i in range(1, 8):
        t = i * math.pi / 8
        y, zz = -dp / 2 * math.cos(t) * 1.03, .03 + (h - .03) * math.sin(t) * 1.03
        g.box(-w / 2, w / 2, y - .016, y + .016, zz - .010, zz + .010, L)
    g.sheet(lambda u, v: (-w / 2 + .02 + (w - .04) * u, -dp / 2 * math.cos(v * math.pi / 2) * .92, .03 + (h - .03) * math.sin(v * math.pi / 2) * .92), 2, 5, netting('#2f6a64', .06, .20))
    g.box(-w / 2 + .02, w / 2 - .02, -.02, .02, .03, h * .8, flat('#2a2a2c'))
    g.tube([(-w * .2, -dp * .34, h * .82), (0, -dp * .52, h * 1.02), (w * .2, -dp * .34, h * .82)], .011, manila(), 4)
    g.turn(ang, 0, 0, n0)
    g.shift(x, d, z, n0)


def pot_stack(g, u, y=217, n=6):
    """pyramid of lobster pots with buoys and a coil of rope; n = 3, 6 or 10"""
    r, base = R(), {1: 1, 3: 2, 6: 3, 10: 4}.get(n, 3)
    x, d, row, zz = X(u), D(y) + .26, base, 0.
    while row:
        for i in range(row):
            lobster_pot(g, x + (i - (row - 1) / 2) * .72 + r.uniform(-.03, .03), d + r.uniform(-.03, .05), zz, ang=r.uniform(-.10, .10))
        row, zz = row - 1, zz + .39
    float_bunch(g, x + base * .36 + .02, d - .12, .62, 4, 1.)
    rope_coil(g, x - base * .36 - .26, d - .02, 0., .22, 3)


def float_bunch(g, x, d, z, n=6, s=1., colors=(('#e8602c', '#f4eee0'), ('#2c62a0', '#f0c040'), ('#f4eee0', '#c8302e'), ('#f0c040', '#2a2a3a'), ('#3a8a6a', '#f4eee0'))):
    """bunch of painted net floats hung on a nail at height z"""
    r = R()
    for i in range(n):
        a, b = colors[(i + int(x * 3)) % len(colors)]
        q, h = x + (i - (n - 1) / 2) * .105 * s + r.uniform(-.02, .02), z - (.32 + .13 * (i % 3)) * s
        g.tube([(x, d, z), (q, d - .04 - .05 * (i % 2), h + .15 * s)], .007, manila(), 3)
        y = d - .05 - .06 * (i % 2)
        g.lathe([(0, -.17), (.045, -.15), (.075, -.06), (.078, .02), (.05, .10), (.018, .13), (.018, .17), (0, .17)] if s == 1. else [(q_ * s, h_ * s) for q_, h_ in ((0, -.17), (.045, -.15), (.075, -.06), (.078, .02), (.05, .10), (.018, .13), (.018, .17), (0, .17))], q, y, h, paint(a, .4, .4, .4), 11)
        g.lathe([(.0795 * s, -.045 * s), (.0805 * s, .012 * s)], q, y, h, flat(b, .4), 11)


def glass_float(g, x, d, z, r=.13, c='#3a9a86'):
    """green glass ball in a net of cord; z = its middle"""
    g.ball(x, d, z, r, metal(c, .12, 0, .1, .35), 14)
    g.ball(x - r * .35, d - r * .82, z + r * .40, r * .16, flat('#eafff6', .2), 6)
    for i in range(3):
        a = i * 1.047
        g.tube([(x + r * 1.03 * math.cos(a) * math.cos(t), d + r * 1.03 * math.sin(a) * math.cos(t), z + r * 1.03 * math.sin(t)) for t in (k * .4488 for k in range(15))], .007, manila('#a8884c'), 4)
    _torus(g, x, d, z, r * 1.03, .007, manila('#a8884c'), 16, 4, axis='z')
    g.tube([(x, d, z + r), (x, d, z + r + .16)], .008, manila('#a8884c'), 4)


def fish_boxes(g, u, y=217, n=5, bird=True):
    """stacked fish boxes, the top ones full of ice and fish; bird = a gull has noticed"""
    r, x, d = R(), X(u), D(y) + .03
    hs = [0, 0, 0]
    for i in range(n):
        c = [0, 1, 2][i % 3] if n > 4 else i % 2
        w = 3 if n > 4 else 2
        fish_box(g, x + (c - (w - 1) / 2) * .66 + r.uniform(-.03, .03), d + r.uniform(0, .05), hs[c] * .245, .62, .44, .24, None, i >= n - w)
        hs[c] += 1
    if bird:
        c = hs.index(max(hs))
        gull(g, x + (c - ((3 if n > 4 else 2) - 1) / 2) * .66 + .1, d + .3, hs[c] * .245 + .02, True, 'look')


def ice_heap(g, u, y=217, w=1.5, h=.62):
    """heap of crushed ice with a shovel, tails sticking out"""
    r, x, d = R(), X(u), D(y) + .44
    g.sheet(lambda s_, t: (x + w / 2 * math.cos(s_ * 6.283) * (1 - t) * (1 + .08 * math.sin(s_ * 25)), d + .42 * math.sin(s_ * 6.283) * (1 - t) * (1 + .08 * math.sin(s_ * 25)), h * math.sin(t * 1.571) ** 1.15 + .02 * math.sin(s_ * 40 + t * 9)), 34, 7, _ice())
    for i in range(70):
        a, t = r.uniform(2.6, 6.8), r.random() ** .7
        g.rbox(x + w / 2 * math.cos(a) * t, d + .42 * math.sin(a) * t, h * (1 - t) ** .9 - .01, r.uniform(.04, .09), r.uniform(.04, .07), r.uniform(.03, .06), r.uniform(0, 3), flat('#e8f4fa', .15, .7))
    for q, L in ((-.32, .42), (.10, .36), (.38, .44)):
        n0 = len(g.v)
        fish_(g, 0, 0, 0, L, 0, r.choice(FISH))
        g.v[n0:] = [(x + q + b * 1., d - .30 - c_, .16 + (a + L * .4) * .8) for a, b, c_ in g.v[n0:]]
    g.tube([(x + w * .30, d - .10, .30), (x + w * .46, d + .02, 1.42)], .018, wood('#c8a068', along='z'), 6)
    g.tube([(x + w * .42, d + .02, 1.42), (x + w * .50, d + .02, 1.42)], .016, wood('#c8a068'), 6)
    g.slab([(x + w * .30 - .13, .06), (x + w * .30 + .11, .02), (x + w * .30 + .14, .34), (x + w * .30 - .09, .37)], d - .14, d - .12, steel())


def winch(g, u, y=217, c='#3f6a7a'):
    """hand winch with cog wheels, crank and a drum of rope, about 45 units wide"""
    x, d, m, dk = X(u), D(y) + .34, paint(c, .5, .5, .6, under='#8a4a30'), iron()
    for sd in (-1, 1):
        g.slab([(x + sd * .55 - .24, 0), (x + sd * .55 + .24, 0), (x + sd * .55 + .07, .86), (x + sd * .55 - .07, .86)], d - .04 + sd * 0, d + .04, m)
        g.box(x + sd * .55 - .30, x + sd * .55 + .30, d - .22, d + .22, 0, .05, m)
    g.lathe([(.05, -.75), (.05, -.42), (.27, -.42), (.27, -.38), (.15, -.38), (.15, .38), (.27, .38), (.27, .42), (.05, .42), (.05, .72)], x, d, .62, dk, 16, 'x')
    for i in range(12):
        g.lathe([(.17, -.03), (.185, 0), (.17, .03)], x - .34 + i * .062, d, .62, manila(), 14, 'x')
    _gear(g, x - .55, d - .16, .62, .34, 18, metal('#7a7c84', .5, .4, .4), .07)
    _gear(g, x - .55 + .40, d - .16, .40, .12, 8, metal('#b88a4a', .5, .3, .4), .08)
    g.tube([(x + .72, d, .62), (x + .74, d - .02, .98), (x + .98, d - .02, .98)], .024, dk, 6)
    g.lathe([(.034, 0), (.034, .17)], x + .84, d - .02, .98, wood('#b8864c'), 8, 'x')
    g.tube([(x + .1, d - .17, .55), (x + .2, d - .30, .03), (x + .9, d - .28, .02), (x + 1.3, d - .20, .02)], .024, manila(), 6)


def anchor(g, u, y=217, h=1.35, lean=.12, c='#3a3a44', d=None):
    """old anchor leaning against a wall or standing on the quay"""
    x, d, m, n0 = X(u), D(y) + .10 if d is None else d, metal(c, .6, .55, .6), len(g.v)
    g.tube([(0, 0, .10), (0, 0, h - .14)], [.055, .04], m, 8)
    _torus(g, 0, 0, h - .06, .085, .020, m, 16, 6)
    g.tube([(-.34, 0, h - .26), (.34, 0, h - .26)], .034, wood('#7a5a40'), 8)
    a = [(h * .40 * math.sin(t), 0, h * .40 - h * .40 * math.cos(t) + .02) for t in (i * .19 for i in range(-6, 7))]
    g.tube(a, [.03, .038, .045, .05, .055, .06, .065, .06, .055, .05, .045, .038, .03], m, 8)
    for sd in (-1, 1):
        p = a[0] if sd < 0 else a[-1]
        g.slab([(p[0] - sd * .16, p[2] - .06), (p[0] + sd * .04, p[2] + .13), (p[0] - sd * .02, p[2] - .16)][::sd], -.05, .05, m)
    g.v[n0:] = [(x + a_ * math.cos(lean) + c_ * math.sin(lean), d + b_, c_ * math.cos(lean) - a_ * math.sin(lean) + .06) for a_, b_, c_ in g.v[n0:]]


def oar(g, x0, d, z0, x1, z1, c='#c8503c', y1=None):
    """oar from its handle (x0, z0) to its blade (x1, z1), metres, against a wall at depth d"""
    y1, L = d if y1 is None else y1, math.hypot(x1 - x0, z1 - z0)
    a, b = (x1 - x0) / L, (z1 - z0) / L
    g.tube([(x0, d - .03, z0), (x1, y1 - .03, z1)], .021, wood('#d8b47c', along='z'), 7)
    p = [(x1 - a * .52 - b * .02, z1 - b * .52 + a * .02), (x1 - a * .52 + b * .02, z1 - b * .52 - a * .02), (x1 - a * .36 + b * .08, z1 - b * .36 - a * .08), (x1 + b * .07, z1 - a * .07), (x1 - b * .07, z1 + a * .07), (x1 - a * .36 - b * .08, z1 - b * .36 + a * .08)]
    g.slab(p, y1 - .045, y1 - .025, paint(c, .5, .3, .4))


def sack(g, x, d, z=0., s=1., fill=None, c='#b89a68'):
    """jute sack; fill = a kind of heap() showing at its open mouth, None = tied up"""
    q, m = .21 * s, cloth(c)
    if fill:
        g.lathe([(q * .85, 0), (q * 1.05, .10 * s), (q, .30 * s), (q * .92, .40 * s), (q * 1.06, .44 * s), (q * 1.08, .47 * s), (q * .94, .48 * s), (q * .84, .43 * s)], x, d, z, m, 13)
        cols, rr, f = PRODUCE.get(fill, PRODUCE['potatoes'])
        for i in range(13):
            a, t = i * 2.4, q * .74 * math.sqrt(i / 13)
            _dome(g, x + t * math.cos(a), d + t * math.sin(a), z + .43 * s + (q - t) * .4, min(rr, q * .4), flat(R().choice(cols), .5), 8)
    else:
        g.lathe([(q * .9, 0), (q * 1.12, .10 * s), (q * 1.08, .30 * s), (q * .75, .44 * s), (q * .26, .50 * s), (q * .5, .60 * s), (0, .57 * s)], x, d, z, m, 13)
        _torus(g, x, d, z + .505 * s, q * .27, .014, manila('#8a6a3c'), 10, 4, axis='z')


def handcart(g, u, y=218, load='fruit', c='#2f7a6a', flip=False):
    """two-wheeled barrow with spoked wheels, about 58 units wide; load = a trade of stall() (fruit, veg, flowers, bread, junk ...) or sacks, None = empty"""
    r, x, d, n0 = R(), X(u), D(y) + .10, len(g.v)
    P, W = paint(c, .5, .45, .5), wood('#b08a5c')
    z = .74
    g.box(-.85, .85, .0, .86, z - .06, z, W)
    for y_ in (0., .84):
        g.box(-.87, .87, y_, y_ + .025, z, z + .20, P)
        for i in range(5):
            g.box(-.70 + i * .35 - .03, -.70 + i * .35 + .03, y_ - .012, y_, z + .02, z + .18, paint('#e8b83a', .5, .3, .4))
    for y_ in (.10, .74):
        g.tube([(-.85, y_, z - .08), (.85, y_, z - .08), (1.42, y_, z + .06)], .030, W, 6)
    g.box(.62, .68, .06, .12, 0, z - .06, W)
    g.box(.62, .68, .72, .78, 0, z - .06, W)
    wheels = []
    for y_ in (-.05, .90):
        _torus(g, -.22, y_, .47, .44, .026, iron(), 26, 5)
        _torus(g, -.22, y_, .47, .415, .030, paint('#c8402e', .5, .4, .5), 26, 5)
        for i in range(10):
            a = i * .6283
            g.tube([(-.22, y_, .47), (-.22 + .41 * math.cos(a), y_, .47 + .41 * math.sin(a))], .014, paint('#c8402e', .5, .4, .5), 4)
        g.lathe([(.07, .05), (.07, -.06), (.03, -.08), (0, -.08)], -.22, y_, .47, brass(), 12, 'y')
    if load == 'sacks':
        for i in range(3):
            sack(g, -.52 + i * .50, .42, z, 1.1, [None, 'potatoes', 'onions'][i])
    elif load == 'flowers':
        for i in range(8):
            flower_bucket(g, -.63 + (i % 4) * .42, .22 + (i // 4) * .40, z, i + 2, 1.05 + .12 * (i // 4))
    elif load:
        TRADES[load][0](g, r, -.80, .80, .06, .80, z + .16, z + .40)
    f = -1 if flip else 1
    g.v[n0:] = [(x + f * a, d + b, c_) for a, b, c_ in g.v[n0:]]


def chalkboard(K, u, y=219, rows=('TODAY', 'COD 1.20', 'CRAB 3', 'OLD JOKES FREE'), w=.72, h=1.05):
    """A-board with chalk writing; rows as in art2d.board: heading first, a number at the end of a row stands at the right"""
    st.sandwich(K, u, y, chalk_card(tuple(rows)), w, h)


@art2d.cached
def chalk_card(rows, w=230, h=330, seed=0):
    """picture: white and coloured chalk on a wiped slate"""
    from PIL import Image, ImageDraw, ImageFilter
    r = random.Random(repr(rows))
    im = Image.new('RGB', (w, h), '#2a3432')
    d = ImageDraw.Draw(im)
    for _ in range(26):                                                           # traces of the sponge
        x, y = r.randrange(w), r.randrange(h)
        d.ellipse((x - 70, y - 9, x + 70, y + 9), fill='#35413e')
    im = im.filter(ImageFilter.GaussianBlur(8))
    d, k = ImageDraw.Draw(im), h / (len(rows) + .9)
    for i, t in enumerate(rows):
        c = '#f4d878' if i == 0 else r.choice(['#f0ece0', '#f0ece0', '#f0b0b8', '#b0d8e8'])
        f = art2d.fit(d, t, 'PermanentMarker-Regular.ttf', w * .86, k * (.92 if i == 0 else .74))
        p, y = t.rsplit(' ', 1), k * (i + .22)
        if i and len(p) == 2 and p[1].replace('.', '').isdigit():
            d.text((w * .07, y), p[0], font=f, fill=c)
            d.text((w * .93 - d.textlength(p[1], font=f), y), p[1], font=f, fill=c)
        else:
            d.text(((w - d.textlength(t, font=f)) / 2, y), t, font=f, fill=c)
        if i == 0:
            d.line([(w * .12 + j * 9, y + k * .95 + r.uniform(-2, 2)) for j in range(int(w * .76 / 9))], fill=c, width=3)
    return im.convert('RGBA')


def bulb_string(K, pts, sag=8, step=11, d=-.15, power=0, c='#ffe0a0', name=None, colors=None):
    """string of lamps through the screen points pts, hung at depth d; colors = several colours in turn. name: one bulb in the middle has a loose contact"""
    g, bad, L = G('bulb string'), [], 0.
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        at = lambda t: (X(xa + (xb - xa) * t), d, Z(ya + (yb - ya) * t + sag * 4 * t * (1 - t), d))
        g.tube([at(i / 16) for i in range(17)], .008, flat('#1c1a22'), 4)
        n = max(1, int(abs(xb - xa) / step))
        for i in range(n):
            p, q = at((i + .5) / n), (colors[i % len(colors)] if colors else c)
            g.lathe([(.018, 0), (.018, -.05)], p[0], p[1], p[2], flat('#1c1a22'), 7)
            if K.asleep and i % 4 != 1:
                g.lathe([(.016, -.05), (.040, -.09), (.044, -.12), (.03, -.155), (0, -.165)], p[0], p[1], p[2], flat('#8a8474', .3), 9)
            elif name and not bad and i >= n // 2:
                bad = [(p, q)]
            else:
                g.lathe([(.016, -.05), (.040, -.09), (.044, -.12), (.03, -.155), (0, -.165)], p[0], p[1], p[2], emit(q, 5, 3.3), 9)
        if power:
            p = at(.5)
            light('POINT', (p[0], d - .3, p[2] - .3), power, c, .25)
    g.build()
    if bad:
        p, q = bad[0]
        with grab() as o:
            g = G('loose bulb')
            g.lathe([(.016, -.05), (.040, -.09), (.044, -.12), (.03, -.155), (0, -.165)], p[0], p[1], p[2], emit(q, 5, 3.3), 9)
            g.build()
        u, y = U(p[0]), SY(p[2] - .1, d)
        K.flicker(name, (u - 6, u + 6, y - 6, y + 6), o, 'buzz', every=[4., 12.])


def stall_roofs(K, u0, u1, d=3.3, w=100, h=2.72, dark='#2c2a36'):
    """a further row of market roofs seen over the front row: cloth, poles and dusk below them, no goods (cheap); d = metres behind the wall line"""
    r, x, i = R(), u0, 0
    cols = [v[2] for v in TRADES.values()]
    r.shuffle(cols)
    while x < u1:
        q = min(u1 - x, w * r.uniform(.8, 1.15))
        a, b, g, hh = X(x + 2), X(x + q - 2), G('roof row'), h + r.uniform(-.12, .16)
        c1, c2 = cols[i % len(cols)]
        for xx in (a + .06, b - .06):
            g.box(xx - .03, xx + .03, d + .03, d + .09, 0, hh, wood('#9a7450', along='z'))
        g.box(a + .05, b - .05, d + .9, d + .94, 0, hh, cloth(dark))
        _stall_roof(g, a, b, d - .30, d + 1.4, hh, hh + .42, c1, c2, r.choice(['slope', 'slope', 'gable']))
        if r.random() < .3:
            gull(g, r.uniform(a + .3, b - .3), d - .1, hh + .05, r.random() < .5, r.choice(['stand', 'look', 'sleep']))
        g.build()
        x, i = x + q, i + 1


def quay_lamp(K, u, y=217, h=3.1, c='#2f4a44', power=90, name=None):
    """cast lamp post with a glazed lantern for a waterside, foot at line y; name: it flickers now and then"""
    x, d = X(u), D(y) + .12
    with grab() as o:
        g = G('quay lamp')
        _lantern(g, x, d, 0., h, c)
        g.build()
        if power:
            light('POINT', (x, d - .06, h - .25), power, '#ffc880', .12)
    yy = SY(h - .25, d)
    if name:
        K.flicker(name, (u - 42, u + 42, yy - 34, yy + 60), o, 'buzz')
    if power:
        K.glow(u, yy, 46, '#ffce8a', .16, **(dict(link=name) if name else {}))


def bait_shed(K, u, y=217, w=74, label='BAIT', c='#5a8a90', d=None, k=1., power=40, name=None, keeper=True):
    """little timber shop on a pier: open hatch with counter, tins and rods, painted sign with a fish, floats and a net on its wall, tin roof"""
    r, W = R(), w / core.S
    d0 = D(y) + .02 if d is None else d
    g, h = G('bait shed'), 2.35
    n0 = len(g.v)
    x0, x1 = -W / 2, W / 2
    ha, hb = x0 + W * .10, x0 + W * .60                                           # hatch
    n = int(W / .17)
    for i in range(n):
        a, b = x0 + W * i / n, x0 + W * (i + 1) / n
        m = paint(hexmix(c, r.choice(['#ffffff', '#2a3038']), r.uniform(0, .12)), .55, .55, .7, under='#a88a68')
        if hb > (a + b) / 2 > ha:
            g.box(a + .004, b - .004, 0, .04, .05, .92, m, skip='kb')
            g.box(a + .004, b - .004, 0, .04, 1.78, h + .2, m, skip='kb')
        else:
            g.box(a + .004, b - .004, 0, .04, .05, h + .2, m, skip='kb')
    g.box(x0, x1, .9, .95, 0, h, roomwall('#c89a5a', '#7a5a3a'))
    g.quadz(x0, x1, .04, .9, h - .02, flat('#3a2c26'))
    fr = paint(CREAM, .5, .4, .5)
    for a, b, z0, z1 in ((ha - .06, hb + .06, 1.76, 1.84), (ha - .06, ha, .90, 1.78), (hb, hb + .06, .90, 1.78)):
        g.box(a, b, -.03, .04, z0, z1, fr)
    g.box(ha - .10, hb + .10, -.26, .30, .88, .94, wood('#b88a58'))
    fl = [(ha - .02, -.02, 1.84), (hb + .02, -.02, 1.84), (hb + .02, -.66, 2.12), (ha - .02, -.66, 2.12)]      # raised shutter
    if K.asleep:
        fl, power, keeper = [(ha - .02, -.05, 1.84), (hb + .02, -.05, 1.84), (hb + .02, -.07, .95), (ha - .02, -.07, .95)][::-1], 0, False
    g.poly(fl[::-1], paint(shade(c, -.15), .5, .5, .5))
    for q in (ha + .06, hb - .06):
        if not K.asleep:
            g.tube([(q, -.60, 2.09), (q, -.03, 1.72)], .012, iron(), 4)
    for i in range(9):                                                            # tins, jars, rods in the hatch
        q = ha + .10 + i * (hb - ha - .2) / 8
        z, m = 1.42 if i % 2 else .94, flat(r.choice(['#c8402e', '#e8b83a', '#3a6a8a', '#e8dcc8', '#4a8a5a']), .4, .4)
        g.lathe([(.045, 0), (.045, r.uniform(.09, .16)), (0, .16)], q, .74 if i % 2 else -.12 + .2 * (i % 4 == 0), z, m, 9)
    g.box(ha, hb, .66, .88, 1.38, 1.42, wood('#a87a4c'))
    dx = x1 - W * .19                                                             # door
    g.box(dx - .40, dx + .40, -.035, 0, 0, 2.02, fr)
    g.box(dx - .34, dx + .34, -.05, -.035, 0, 1.96, paint('#c8503c', .5, .5, .6))
    for z in (.5, 1.4):
        g.box(dx - .34, dx + .34, -.062, -.05, z, z + .11, paint('#a84030', .5, .5, .6))
    g.ball(dx + .27, -.08, .98, .028, brass(), 8)
    for i in range(3):
        q = x0 + .06 + i * .075
        g.tube([(q, -.05, .02), (q + .10, -.02, 2.9 + .12 * i)], [.016, .005], wood('#c8a068', along='z'), 5)
    g.poly([(x0 - .16, -.30, h - .02), (x1 + .16, -.30, h - .02), (x1 + .16, 1.05, h + .52), (x0 - .16, 1.05, h + .52)], corrugated('#a8a49a'))
    g.box(x0 - .16, x1 + .16, -.31, -.28, h - .07, h, fr)
    g.box(x0 - .02, x1 + .02, .95, 1.0, 0, h + .45, flat('#4a4a4a'))
    g.v[n0:] = [(X(u) + a * k, d0 + b * k, z * k) for a, b, z in g.v[n0:]]
    float_bunch(g, X(u) + (hb + .22) * k, d0 - .03 * k, 1.80 * k, 5, .85 * k)
    g.build()
    sx, sz = X(u) - W * .13 * k, (h + .36) * k
    g = G('bait sign')                                                            # board shaped like a fish
    L, H = .98 * k, .27 * k
    pts = [(-1., 0), (-.80, -.55), (-.35, -.95), (.25, -.92), (.68, -.42), (1.0, -.80), (.93, 0), (1.0, .80), (.68, .42), (.25, .92), (-.35, .95), (-.80, .55)]
    g.slab([(sx + a * L, sz + b * H) for a, b in pts], d0 - .36 * k, d0 - .33 * k, paint('#e8b83a', .5, .4, .5))
    g.ball(sx - L * .72, d0 - .37 * k, sz + H * .22, .035 * k, flat('#1c1a22'), 7)
    for sd in (-1, 1):
        g.tube([(sx + sd * L * .4, d0 - .33 * k, sz - H * .9), (sx + sd * L * .4, d0 - .27 * k, h * k)], .014 * k, iron(), 5)
    g.build()
    text(label, sx - L * .02, sz, .34 * k, flat('#a8302a'), 'BowlbyOne-Regular.ttf', y=d0 - .365 * k, ext=.002, bev=0, name='t sharp', width=min(1.05, .28 * len(label)) * k)
    if power:
        light('POINT', (X(u) + (ha + hb) / 2 * k, d0 + .45 * k, 1.68 * k), power * k, '#ffc070', .08)
    if keeper:
        px = X(u) + (ha + (hb - ha) * .55) * k
        if name and k == 1:
            geo.living(name, 'townd', px, d0 + .5, .02, 'talk', 4, 3., wait=[3., 8.], clip=(U(px) - 18, U(px) + 18, SY(1.76, d0), SY(.95, d0 - .1)), dress=7)
        else:
            person('townd', px, d0 + .5 * k, .02, 'idle', 1, k=k, dress=7)


def flag(K, u, y, w=.9, h=.55, c='#d8402e', c2=None, kind='plain', d=0., side=1, name=None):
    """waving flag whose upper inner corner hangs at screen point (u, y), depth d. kind: plain, square (storm warning: a black square on red), stripes, cross, swallow; side = 1 blows to the right"""
    x, z, m, m2, sets = X(u), Z(y, d), cloth(c), cloth(c2 or '#1c1a22'), []
    nx, nz = 12, 6
    for f in range(6 if name else 1):
        ph = f * 1.0472
        P = lambda i, j: (x + side * (w * i / nx * (.95 + .03 * math.sin(ph))), d - .10 * (i / nx) ** .8 * math.sin(i * .95 - ph), z - h * j / nz - .10 * h * (i / nx) + .10 * h * (i / nx) ** .7 * math.sin(i * .80 - ph + .5))
        with grab() as o:
            g = G('flag')
            for i in range(nx):
                for j in range(nz):
                    q = m
                    if kind == 'square' and nx * .32 <= i < nx * .68 and 1.5 < j + .5 < 4.5:
                        q = m2
                    elif kind == 'stripes' and j % 2:
                        q = m2
                    elif kind == 'cross' and (4 <= i < 6 or 2 <= j < 4):
                        q = m2
                    elif kind == 'swallow' and i > 7 and abs(j + .5 - nz / 2) < (i - 7) * .55:
                        continue
                    a = [P(i, j + 1), P(i + 1, j + 1), P(i + 1, j), P(i, j)]
                    g.poly(a[::side], q, True)
            g.build()
        sets.append(o)
    _frames(K, name, sets, 8, 1)


def swan(g, x, d, z, flip=False, s=1., rider=False, bow=0.):
    """swan on the water, 35 units long at s = 1; rider = a grey cygnet travels on its back; bow = how far its head is bent (0 proud .. 1 looking into the water)"""
    f, n0 = -1 if flip else 1, len(g.v)
    wh, sh, og, bk = flat('#fbf8f2', .75), flat('#d8dce4', .75), flat('#ee8a34', .5), flat('#1c1a22', .5)
    g.tube([(-.66, 0, .36), (-.50, 0, .24), (-.22, 0, .15), (.12, 0, .15), (.36, 0, .20), (.47, 0, .27)], [.012, .11, .205, .225, .16, .075], wh, 12)
    for sd in (-1, 1):                                                            # wings: raised like two sails
        g.sheet(lambda u, v: (.24 - .84 * u, sd * (.055 + .165 * math.sin(math.pi * (.12 + .82 * v)) * (1 - .55 * u)), .19 + (.30 + .05 * math.sin(u * 3.)) * v * (1 - .30 * u) + .04 * u), 10, 7, wh)
        for i in range(4):
            g.poly([(-.30 - i * .05, sd * .10, .40 - i * .055), (-.68 - i * .015, sd * .055, .46 - i * .065), (-.34 - i * .05, sd * .105, .33 - i * .05)], sh if i % 2 else wh)
    neck = [(.36, 0, .24), (.50, 0, .34), (.535, 0, .50), (.475, 0, .66), (.455, 0, .80), (.52, 0, .905), (.60, 0, .895)]
    neck = [(a + bow * .16 * max(0., (c - .5) / .4) ** 1.3, b, c - bow * .52 * max(0., (c - .4) / .5) ** 1.4) for a, b, c in neck]
    g.tube(neck, [.115, .078, .056, .048, .046, .050, .052], wh, 10)
    hx, hz = neck[-1][0], neck[-1][2]
    g.ball(hx + .005, 0, hz + .002, .058, wh, 10)
    g.tube([(hx + .045, 0, hz), (hx + .19, 0, hz - .055)], [.032, .013], og, 7)
    g.ball(hx + .062, 0, hz + .028, .021, bk, 7)
    g.ball(hx + .028, -.050, hz + .014, .011, bk, 6)
    if rider:
        _cygnet(g, -.10, -.02, .50, .8)
    g.v[n0:] = [(x + f * a * s, d + b * s, z + max(0., c) * s) for a, b, c in g.v[n0:]]


def _cygnet(g, x, d, z, s=1.):
    n0, m, bk = len(g.v), flat('#b9b1a6', .9), flat('#2a2630', .5)
    g.tube([(-.21, 0, .13), (-.12, 0, .085), (.02, 0, .075), (.13, 0, .10)], [.012, .080, .092, .05], m, 9)
    g.tube([(.10, 0, .10), (.14, 0, .19), (.15, 0, .25)], [.05, .034, .036], m, 8)
    g.ball(.155, 0, .265, .046, m, 9)
    g.tube([(.19, 0, .26), (.255, 0, .245)], [.016, .007], bk, 5)
    g.ball(.172, -.040, .275, .009, bk, 5)
    g.v[n0:] = [(x + a * s, d + b * s, z + c * s) for a, b, c in g.v[n0:]]


def swans(K, u, y, young=3, k=1., flip=False, name=None, to=(26, 0), period=34., mate=True):
    """swan family: one bird with a cygnet riding on its back, more cygnets in line behind, the mate a little way off looking into the water. u, y = where the first one meets the water. name: they glide to and fro as one drifting picture"""
    r, wz, f = R(), _wz(K), -1 if flip else 1
    d = D(y, wz)
    with grab() as o:
        g = G('swans')
        swan(g, X(u), d, wz, flip, k, True)
        for i in range(young):
            n0 = len(g.v)
            _cygnet(g, 0, 0, 0, k * r.uniform(1., 1.12))
            g.v[n0:] = [(X(u) + f * (a - k * (.98 + .42 * i)), d + b + k * r.uniform(-.02, .02) + .10 * k * (i % 2), wz + max(0., c)) for a, b, c in g.v[n0:]]
        if mate:
            swan(g, X(u) + f * 1.75 * k, d + .85 * k, wz, not flip, k * .96, False, .8)
        g.build()
    for q, w in ((0, 16), (-f * (27 + 6 * young) * k, 6 * young)):
        foam(K, u + q - w * k, u + q + w * k, y + .5, .035 * k, gaps=.2)
    return afloat(K, name, u, y, o, to=to, period=period, bob=(.4, 3.6, .3), shadow=False) if name else o


def reeds(K, u0, u1, y, h=1.35, z=None, name=None, thick=1., heads=.3, c=('#5a8a4a', '#7aa454', '#9ab45c', '#c0a860')):
    """clump of reeds with brown cattails, foot at screen line y on height z (None: the water), h = height in metres. name: it sways in the wind (keep such a clump under 60 units wide). Returns its objects, for K.front in the foreground"""
    r, z = R(), _wz(K) if z is None else z
    d, a, b = D(y, z), X(u0), X(u1)
    n = int((b - a) * 19 * thick)
    with grab() as o:
        g = G('reeds')
        ms = [leaf(shade(q, -.22), q) for q in c]
        for i in range(n):
            x, yy, t = r.uniform(a, b), d + r.uniform(-.20, .20), r.random()
            e = 1 - .45 * abs((x - a) / max(.01, b - a) * 2 - 1) ** 2.5                 # lower towards the ends of the clump
            L, lean, w = h * e * r.uniform(.55, 1.), r.gauss(0, .20), r.uniform(.012, .024)
            P = lambda q: (x + lean * L * q ** 1.7, yy - .10 * q * q * t, z + L * q * (1 - .06 * abs(lean) * q))
            if t < heads * .5:
                g.tube([P(q) for q in (0, .4, .8, 1.02)], .009, ms[1], 4)
                p, q = P(.86), P(1.)
                g.tube([p, q], [.030, .030], flat('#6a3e22', .95), 7)
                g.ball(*p, .030, flat('#6a3e22', .95), 6)
                g.ball(*q, .030, flat('#6a3e22', .95), 6)
                g.tube([q, P(1.10)], .006, ms[3], 3)
            else:
                m, pts = ms[min(3, int(r.random() ** 1.3 * 4))], [(P(q), w * (1 - q ** 3)) for q in (0, .3, .6, .85, 1.)]
                for (p, w0), (q, w1) in zip(pts, pts[1:]):
                    g.poly([(p[0] - w0, p[1], p[2]), (p[0] + w0, p[1], p[2]), (q[0] + w1, q[1], q[2]), (q[0] - w1, q[1], q[2])], m)
        g.build()
    if name:
        K.sprite(name, 'sway', (u0 + u1) / 2, y, o, amp=1.3, speed=.8)
    return o


def mill_wheel(K, u, y=172, r=1.25, w=.62, d=None, name=None, c='#7a5a42', frame=True, fps=8):
    """old undershot mill wheel, seen from its side, turning in the canal: u, y = its hub on the screen, r = radius in metres, d = its depth (None: so that its lowest fifth stands in the water). name: it turns, a round takes 10 seconds, water drips off its floats"""
    wz = _wz(K)
    d = (K.foot - y - 26.63 * (wz + r * .62)) / 8.652 if d is None else d
    x, z = X(u), Z(y, d)
    dry, wet, old, I = wood(c), wood(shade(c, -.42), grime=.8, rough=.3), leaf('#38502c', '#5c7438'), metal('#5a4a44', .6, .7, .6)
    sets, N, q0 = [], 10, R().uniform(0, 1.)
    for f in range(N if name else 1):
        t0 = q0 + f * math.pi / 4 / N
        with grab() as o:
            g = G('mill wheel')
            for y0, m in ((d - w / 2, dry), (d + w / 2 - .07, wet)):
                g.ring(x, d, z, r * .74, r * .86, y0, y0 + .07, m, 32)
            for i in range(8):
                a = t0 + i * math.pi / 4
                for y0, m in ((d - w / 2 - .05, dry), (d + w / 2, wet)):
                    _bar(g, x + .1 * math.cos(a), z + .1 * math.sin(a), x + r * .86 * math.cos(a), z + r * .86 * math.sin(a), .085, y0, y0 + .06, m)
            for i in range(16):                                                   # floats: wet and mossy where they come out of the water
                a = t0 + i * math.pi / 8
                m = wet if math.sin(a) < .25 or math.cos(a) < -.3 else dry
                _bar(g, x + r * .70 * math.cos(a), z + r * .70 * math.sin(a), x + r * math.cos(a), z + r * math.sin(a), .045, d - w / 2, d + w / 2, m)
                if i % 3 == 0:
                    _bar(g, x + r * .90 * math.cos(a), z + r * .90 * math.sin(a), x + r * 1.02 * math.cos(a), z + r * 1.02 * math.sin(a), .060, d - w / 2 - .012, d - w / 2 + .12, old)
                g.ball(x + r * .80 * math.cos(a), d - w / 2 - .012, z + r * .80 * math.sin(a), .020, I, 5)
            g.lathe([(.17, -w / 2 - .16), (.17, -w / 2 + .03), (.10, -w / 2 + .05), (.10, w / 2)], x, d, z, wood(shade(c, -.2)), 12, 'y')
            g.lathe([(.18, -w / 2 - .13), (.18, -w / 2 - .06)], x, d, z, I, 14, 'y')
            g.lathe([(.07, -w / 2 - .22), (.07, -w / 2 - .16), (0, -w / 2 - .23)], x, d, z, I, 10, 'y')
            g.build()
            g = G('mill water noink flat')
            m = flat('#e4f2f0', .3, .5)
            for i in range(34):                                                   # drops from the floats that rise on the left
                q = random.Random(i * 13 + 5)
                a = q.uniform(2.2, 3.9)
                px, pz, t = x + r * q.uniform(.9, 1.) * math.cos(a), z + r * math.sin(a), (f / N + q.random()) % 1.
                h = pz - t * t * 1.5
                if h > wz:
                    g.ball(px - .05 * t, d + q.uniform(-.45, .3) * w, h, q.uniform(.010, .021), m, 5, rz=.034)
            for i in range(6):
                q, rr = random.Random(i + f * 7), .16 + .12 * (i % 3)
                cx = x + (-1 if i < 3 else 1) * r * .72 + q.uniform(-.1, .1)
                g.poly([(cx + rr * 1.5 * math.cos(t), d - .1 + rr * .7 * math.sin(t), wz + .012 + i * .002) for t in (j * .524 for j in range(12))], _fall(f % 4, 4, scale=10., stretch=10., dens=.36, seed=i * 1.))
            g.build()
        sets.append(o)
    if frame:                                                                     # two trestles carry the axle
        g = G('mill frame')
        for y0 in (d - w / 2 - .32, d + w / 2 + .20):
            for sd in (-1, 1):
                _bar(g, x + sd * r * .52, wz - .6, x + sd * .10, z + .02, .13, y0, y0 + .13, wood(shade(c, .06), along='z'))
            g.box(x - .30, x + .30, y0 - .01, y0 + .14, z - .23, z - .08, wood(shade(c, .06)))
            _bar(g, x - r * .37, wz + .22, x + r * .37, wz + .22, .09, y0 + .02, y0 + .11, wood(shade(c, -.1)))
        g.build()
    for sd in (-1, 1):
        foam(K, u + sd * r * 20 - 12, u + sd * r * 20 + 12, SY(wz, d - w / 2) + 1, .09, gaps=.2)
    _frames(K, name, sets, fps, 2)


def fishing_rods(K, u, y=214, n=2, rail=1.02, d=0., stool=True, out=2.6, name=None):
    """rods left leaning on a railing (its bar at height rail, depth d), lines running out to small floats on the water; a folding stool, a bucket with one fish and a thermos wait below. name: the first line gets a bite"""
    r, wz, x = R(), _wz(K), X(u)
    g = G('fishing rods')
    tips = []
    for i in range(n):
        q = x + i * .62 + r.uniform(-.06, .06)
        a, b, c = (q - .16, d - .34, .06), (q, d - .03, rail + .06), (q + .34, d + .95, rail + 1.35 + .2 * (i % 2))
        cork, m = flat('#c8a070', .9), flat(['#2a2a34', '#7a2a2a', '#2a4a3a'][i % 3], .35, .5)
        lp = lambda p, q_, t: tuple(p[j] + (q_[j] - p[j]) * t for j in range(3))
        g.tube([a, lp(a, b, .45)], .024, cork, 7)
        g.tube([lp(a, b, .45), b, c], [.016, .013, .004], m, 6)
        g.lathe([(.06, -.03), (.06, .03), (0, .03)], *lp(a, b, .5)[:2], lp(a, b, .5)[2] - .05, steel(), 10, 'x')
        for t in (.25, .55, .85):
            p = lp(b, c, t)
            _torus(g, p[0], p[1] - .01, p[2], .018, .004, steel(), 8, 3)
        g.lathe([(.022, -.05), (.012, 0), (0, 0)], c[0] - .02, c[1] - .02, c[2] - .03, brass(), 7)          # bell at the tip
        tips.append((c, (q + .55 + .2 * i, D(0, wz) * 0 + d + out + i * .5, wz)))
    if stool:
        sx, m = x - .75, cloth('#c8503c', '#f0e6d0', .06)
        for sd in (-1, 1):
            _bar(g, sx - sd * .19, .0, sx + sd * .19, .40, .028, d - .50 + .05 * sd, d - .47 + .05 * sd, wood('#b8905c', along='z'))
        g.box(sx - .22, sx + .22, d - .62, d - .30, .40, .425, m)
        g.lathe([(.10, 0), (.135, .24), (.125, .24), (.10, .16), (0, .16)], x - .30, d - .42, 0., paint('#2c62a0', .4, .5, .4), 14)
        g.tube([(x - .30, d - .40, .14), (x - .27, d - .42, .34), (x - .20, d - .42, .40)], [.030, .034, .008], flat('#8fb0c0', .25, .6), 6)
        g.lathe([(.045, 0), (.045, .20), (.034, .22), (.034, .28), (0, .28)], sx + .05, d - .46, .425, paint('#3a7a5a', .4, .3, .3), 10)
    g.build()
    sets = []
    for f in range(4 if name else 1):
        with grab() as o:
            g = G('lines noink flat')
            for i, (c, e) in enumerate(tips):
                dip = (.0, -.07, .02, -.10)[f] if i == 0 else .015 * (f % 2)
                g.tube([c, ((c[0] + e[0]) / 2, (c[1] + e[1]) / 2, (c[2] + e[2]) / 2 - .10), e], .0035, flat('#e8eef0', .4), 3)
                g.ball(e[0], e[1], e[2] + .03 + dip, .045, flat('#f4eee0', .4), 7)
                g.lathe([(.046, .02), (.03, .055), (0, .06)], e[0], e[1], e[2] + .03 + dip, flat('#d8302a', .4), 7)
                for j in range(2 if i == 0 else 1):
                    rr = .10 + .09 * ((f + 2 * j) % 4)
                    _torus(g, e[0], e[1], wz + .008, rr, .006, flat('#e8f4f4', .5), 16, 3, .3, 'z')
            g.build()
        sets.append(o)
    _frames(K, name, sets, 5, 2, wait=[2., 7.])


def padlocks(g, u0, u1, z=.96, d=0., n=14):
    """lovers' padlocks (and three ribbons) on the bar of a railing at height z, depth d"""
    r = R()
    for i in range(n):
        x, s, m = X(r.uniform(u0, u1)), r.uniform(.026, .048), r.choice([brass(), brass(), steel(), paint('#c8302e', .4, .2, .2), paint('#2c62a0', .4, .2, .2), copper()])
        y, h = d - .035 - .012 * (i % 3), z - .03 - s * r.uniform(1.2, 2.0)
        g.tube([(x - s * .55, y, h + s * .3), (x - s * .55, y, h + s * 1.3), (x, y, h + s * 1.9), (x + s * .55, y, h + s * 1.3), (x + s * .55, y, h + s * .3)], s * .15, steel(), 5)
        g.box(x - s, x + s, y - .016, y + .016, h - s * 1.25, h + s * .45, m)
        g.box(x - s * .16, x + s * .16, y - .018, y - .015, h - s * .8, h - s * .2, flat('#1c1a22'))
    for i in range(3):
        x, m = X(u0 + (u1 - u0) * (i + r.uniform(.2, .8)) / 3), cloth(['#e84a5a', '#f0c040', '#f4ece0'][i])
        for sd in (-1, 1):
            g.poly([(x, d - .05, z), (x + sd * .05, d - .06, z - .13), (x + sd * .09, d - .055, z - .30), (x + sd * .055, d - .06, z - .28), (x + sd * .02, d - .055, z - .12)][::sd], m)
        g.ball(x, d - .055, z, .020, m, 6)


def wall_net(g, u0, u1, y0, y1, d=0., colors=('#2f7f78', '#c8a868'), swags=3):
    """net hung over nails on a wall at depth d, cork floats along its edge, a starfish and two shells caught in it; y0 = line of the nails, y1 = its lowest point"""
    r, a, b, zt, zb = R(), X(u0), X(u1), Z(y0, d), Z(y1, d)
    for j, (c, lo, y) in enumerate(((colors[1], .72, d - .035), (colors[0], 1., d - .065))):
        H = (zt - zb) * lo
        fn = lambda s, t: (a + (b - a) * s, y - .04 * abs(math.sin(s * 23 + j)) * (1 - t) - .015, zt - .11 * H * abs(math.sin(math.pi * s * swags)) * t - H * (1 - t) * (.55 + .45 * math.sin(math.pi * min(1., .08 + s * .9 + .1 * j))))
        g.sheet(fn, 40, 8, netting(c, .085, .19))
        g.tube([fn(i / 36, 1) for i in range(37)], .012, manila(), 4)
        if j:
            g.tube([fn(i / 36, 0) for i in range(37)], .010, manila(), 4)
            n = max(5, int((b - a) / .24))
            for i in range(n):
                p = fn((i + .5) / n, 0)
                g.lathe([(0, -.05), (.036, -.042), (.036, .042), (0, .05)], p[0], p[1] - .02, p[2], flat(['#e8802c', '#d8a868', '#c8602c'][i % 3], .6), 8, 'x')
    for i in range(swags + 1):
        x = a + (b - a) * i / swags
        g.lathe([(.020, -.10), (.020, 0)], x, d, zt + .01, iron(), 6, 'y')
        g.tube([(x, d - .05, zt), (x + .02, d - .055, zt - .14), (x + .05, d - .05, zt - .32)], .010, manila(), 4)
    sx, sz, m = a + (b - a) * r.uniform(.3, .7), zt - (zt - zb) * .52, flat('#e0703c', .9)
    for i in range(5):
        t = i * 1.2566 + .3
        g.tube([(sx, d - .13, sz), (sx + .13 * math.cos(t), d - .115, sz + .13 * math.sin(t))], [.040, .010], m, 6)
    for q in (-.36, .33):
        g.lathe([(.075, 0), (.055, -.035), (0, -.05)], sx + q, d - .10, sz + .18 * q, flat('#f0dcc8', .5), 11, 'y')


def ferry_bell(K, u, y=217, rows=('RING FOR', 'THE FERRY'), more='RING AGAIN', name=None, c='#2f5a6a'):
    """brass bell on a crooked post with a rope and two signs, the second one added by hand. name: the wind moves the bell"""
    x, d, P = X(u), D(y) + .10, wood('#8a6a4c', along='z')
    g = G('bell post')
    g.box(x - .07, x + .07, d - .07, d + .07, 0, 2.55, P)
    _bar(g, x - .12, 2.38, x + .66, 2.44, .11, d - .055, d + .055, wood('#8a6a4c'))
    _bar(g, x + .02, 1.98, x + .40, 2.38, .07, d - .035, d + .035, wood('#7a5a40'))
    g.slab([(x - .16, 2.53), (x + .16, 2.53), (x, 2.68)], d - .13, d + .13, wood('#6a4c38'))
    g.box(x - .40, x + .40, d - .10, d - .07, 1.36, 1.86, paint(c, .5, .4, .5))
    g.box(x - .37, x + .37, d - .104, d - .099, 1.39, 1.83, paint('#f0e8d4', .5, .3, .4))
    n0 = len(g.v)
    g.box(-.30, .30, d - .10, d - .075, -.11, .11, wood('#c8a878'))
    g.v[n0:] = [(x + a + c_ * .08, b, 1.17 + c_ - a * .10) for a, b, c_ in g.v[n0:]]
    g.build()
    for i, t in enumerate(rows[:2]):
        text(t, x, 1.72 - i * .21, .17, flat(shade(c, -.2)), 'AlfaSlabOne-Regular.ttf', y=d - .108, ext=.002, bev=0, width=min(.66, .088 * len(t)), name='t sharp noink')
    text(more, x, 1.17, .15, flat('#a8302a'), 'PermanentMarker-Regular.ttf', y=d - .104, ext=.002, bev=0, width=.50, rot=-.10, name='t sharp noink')
    bx, bz = x + .52, 2.36
    with grab() as o:
        g = G('bell')
        g.tube([(bx, d, bz + .02), (bx, d, bz - .06)], .020, iron(), 6)
        g.lathe([(.035, 0), (.085, -.03), (.105, -.10), (.125, -.20), (.175, -.27), (.180, -.295), (.150, -.29), (0, -.12)], bx, d, bz - .05, brass(), 18)
        g.lathe([(.128, -.195), (.131, -.21), (.128, -.225)], bx, d, bz - .05, copper(), 18)
        g.tube([(bx, d, bz - .2), (bx, d, bz - .36)], .012, iron(), 5)
        g.ball(bx, d, bz - .37, .034, iron(), 8)
        g.tube([(bx, d, bz - .40), (bx + .01, d - .01, bz - .75), (bx, d, bz - 1.10)], .012, manila(), 5)
        g.ball(bx, d, bz - 1.12, .036, manila(), 7)
        g.tube([(bx, d, bz - 1.13), (bx, d, bz - 1.24)], [.020, .034], manila(), 7)
        g.build()
    if name:
        K.sprite(name, 'sway', U(bx), SY(bz, d), o, amp=2.6, speed=1.1)


# ================================================================================================= harbour in bad weather
def _rock(g, x, y, z, r, m, f=.75):
    """boulder with flat sides"""
    q, n0 = R(), len(g.v)
    b, n = [], 7
    for i in range(1, 4):
        a = math.pi * i / 4
        b.append([(r * math.sin(a) * math.cos(6.283 * j / n + i) * q.uniform(.78, 1.15), r * math.sin(a) * math.sin(6.283 * j / n + i) * q.uniform(.78, 1.15), r * f * math.cos(a) * q.uniform(.85, 1.1)) for j in range(n)])
    top = (q.uniform(-.2, .2) * r, 0, r * f * .95)
    for A, B in ((b[1], b[0]), (b[2], b[1])):
        for j in range(n):
            g.poly([(x + p[0], y + p[1], z + p[2]) for p in (A[j], A[(j + 1) % n], B[(j + 1) % n], B[j])], m)
    for j in range(n):
        g.poly([(x + p[0], y + p[1], z + p[2]) for p in (b[0][j], b[0][(j + 1) % n], top)], m)


def breakwater(K, u0, u1, y, h=1.5, k=.6, c='#7a7a80', rail=True, end=None):
    """rubble mound with a concrete walk on top, standing in the sea; y = waterline at its foot, h = height of the walk above the water in metres (before scaling by k), end = 'left' or 'right': the mound slopes into the sea there. Returns (depth, height) of the walk for a lighthouse"""
    r, wz = R(), _wz(K)
    a, b = _ends(K, u0, u1)
    d, g = D(y, wz), G('breakwater')
    ms = [concrete(hexmix(c, q, t), forms=9., wet=.35) for q, t in (('#ffffff', 0), ('#3a4048', .25), ('#c8b8a0', .25))]
    top = wz + h * k
    for row in range(4):
        x = a
        while x < b:
            q = k * r.uniform(.42, .72) * (1.1 - row * .10)
            e = min(1., ((x - a) if end == 'left' else (b - x) if end == 'right' else 9.) / (2.2 * k) + .25)
            z = wz + (h * k * (row + .35) / 4.4) * e
            if r.random() < e + .3:
                _rock(g, x, d + row * .34 * k + r.uniform(-.1, .1) * k, z, q, ms[r.randrange(3)], r.uniform(.6, .9))
            x += q * r.uniform(.95, 1.35)
    x0, x1 = a + (2.2 * k if end == 'left' else 0), b - (2.2 * k if end == 'right' else 0)
    y0, y1 = d + 1.45 * k, d + 3.4 * k
    n = max(1, int((x1 - x0) / (2.4 * k)))
    for i in range(n):
        p, q = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        g.box(p, q, y0 + .05, y1 - .05, wz, top - .03, flat('#1a1a20', .9))
        g.box(p + .012, q - .012, y0, y1, wz, top + r.uniform(-.01, .01), ms[i % 3])
        g.box(p + .012, q - .012, y1 - .34 * k, y1, top, top + .62 * k, ms[(i + 1) % 3])
    if rail:
        I = paint('#c8c4b8', .5, .5, .6)
        n = int((x1 - x0) / (1.6 * k))
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            g.tube([(x, y0 + .12 * k, top), (x, y0 + .12 * k, top + .95 * k)], .022 * k, I, 5)
        for z in (.95, .5):
            g.tube([(x0, y0 + .12 * k, top + z * k), (x1, y0 + .12 * k, top + z * k)], .018 * k, I, 5)
    g.build()
    for i in range(3):
        foam(K, u0 or 0, u1 or K.W, y + .5 + i * 1.6, .12 - .03 * i, c='#dce8e6', gaps=.3 + .5 * i)
    return (y0 + y1) / 2 - .15 * k, top


def lighthouse(K, u, y=None, h=8., k=.6, at=None, c='#c8402e', c2='#f0ebe0', name='light', power=60, beam=True, turn=34):
    """harbour light in red and white with a gallery, lantern and door. at = what breakwater() returned, or y = screen line of its foot on the ground; h = height in metres before scaling by k. Its double beam really turns in the game (a spinning picture; turn = degrees a second)"""
    d, z = at or (D(y, 0.), 0.)
    x, g = X(u), G('lighthouse')
    n, W, C = 7, stucco(c2, .5, .35, '#a89a8a', .1), stucco(c, .5, .35, '#8a4a3a', .1)
    r0, r1, H = 1.05 * k, .66 * k, (h - 2.2) * k
    rr = lambda t: r0 + (r1 - r0) * t ** .85
    g.lathe([(r0 * 1.30, 0), (r0 * 1.30, .22 * k), (r0 * 1.12, .26 * k), (r0 * 1.05, .34 * k)], x, d, z, stone('#a8a298'), 24)
    for i in range(n):
        g.lathe([(rr(i / n), .3 * k + (H - .3 * k) * i / n), (rr((i + .5) / n), .3 * k + (H - .3 * k) * (i + .5) / n), (rr((i + 1) / n), .3 * k + (H - .3 * k) * (i + 1) / n)], x, d, z, C if i % 2 == 0 else W, 28)
    zt = z + H
    g.lathe([(r1, -.12 * k), (r1 * 1.35, .05 * k), (r1 * 1.55, .10 * k), (r1 * 1.55, .20 * k), (0, .20 * k)], x, d, zt, stone('#c8c0b0'), 24)
    I = paint('#2a2e38', .4, .4, .5)
    for i in range(16):
        a = i * .3927
        g.tube([(x + r1 * 1.48 * math.cos(a), d + r1 * 1.48 * math.sin(a), zt + .2 * k), (x + r1 * 1.48 * math.cos(a), d + r1 * 1.48 * math.sin(a), zt + .80 * k)], .014 * k, I, 4)
    for q in (.80, .52):
        _torus(g, x, d, zt + q * k, r1 * 1.48, .018 * k, I, 24, 5, axis='z')
    g.lathe([(r1 * .80, .20 * k), (r1 * .80, .52 * k)], x, d, zt, I, 18)
    g.lathe([(r1 * .74, .52 * k), (r1 * .74, 1.30 * k)], x, d, zt, emit('#ffe6b0', 5, 2.7), 18)
    for i in range(10):
        a = i * .6283
        g.tube([(x + r1 * .77 * math.cos(a), d + r1 * .77 * math.sin(a), zt + .5 * k), (x + r1 * .77 * math.cos(a), d + r1 * .77 * math.sin(a), zt + 1.32 * k)], .022 * k, I, 4)
    g.lathe([(r1 * .98, 1.30 * k), (r1 * .92, 1.40 * k), (r1 * .55, 1.72 * k), (r1 * .16, 1.86 * k), (r1 * .16, 1.98 * k), (0, 2.02 * k)], x, d, zt, paint(c, .4, .3, .4), 20)
    g.ball(x, d, zt + 2.06 * k, .07 * k, brass(), 8)
    g.tube([(x, d, zt + 2.1 * k), (x, d, zt + 2.6 * k)], .012 * k, I, 4)
    for i, t in enumerate((.30, .60)):                                            # windows and door
        q, zz = rr(t) + .01, z + .3 * k + (H - .3 * k) * t
        g.box(x - .17 * k, x + .17 * k, d - q - .03 * k, d - q + .15 * k, zz - .28 * k, zz + .28 * k, stone('#d8d0c0'))
        g.quad(x - .11 * k, x + .11 * k, zz - .21 * k, zz + .21 * k, d - q - .035 * k, emit('#ffd088', 1.6, 2.2) if i else flat('#2a3a4a', .3, .5))
    g.box(x - .34 * k, x + .34 * k, d - r0 * 1.06 - .06 * k, d - r0 * .8, z + .24 * k, z + 1.72 * k, stone('#d8d0c0'))
    g.box(x - .25 * k, x + .25 * k, d - r0 * 1.06 - .08 * k, d - r0 * .9, z + .26 * k, z + 1.62 * k, paint('#2f5a6a', .5, .4, .5))
    g.build()
    zl, uy = zt + .91 * k, SY(zt + .91 * k, d)
    if power:
        light('POINT', (x, d - r1 * 1.8, zl), power, '#ffe0a8', .15)
    K.glow(u, uy, 40 * k + 14, '#ffe2ac', .24)
    if beam and name:
        with grab() as o:
            m, L = _beam(round(x, 3), round(zl, 3), round(5.2 * max(k, .5), 3)), 5.2 * max(k, .5)
            g = G('beam noink flat')
            for sd in (-1, 1):
                g.poly([(x + sd * r1 * .5, d, zl - .06 * k), (x + sd * L, d, zl - .34 * k), (x + sd * L, d, zl + .34 * k), (x + sd * r1 * .5, d, zl + .06 * k)][::sd], m)
            g.build()
        K.sprite(name, 'spin', u, uy, o, speed=turn, squash=.309)


@cached
def _beam(x, z, L, c='#fff0c4'):
    s = Sh('light beam')
    p = s.xyz(s.pos())
    q = s.ma('DIVIDE', s.absv(s.sub(p[0], x)), L)
    v = s.ma('DIVIDE', s.absv(s.sub(p[2], z)), s.add(.03, s.mul(q, L * .066)))
    a = s.mul(s.mul(s.smooth(q, 1., .05), s.smooth(v, 1., .1)), .62)
    em, tr, mx = s.n('ShaderNodeEmission', {'Color': lin(c), 'Strength': 2.4}), s.n('ShaderNodeBsdfTransparent'), s.n('ShaderNodeMixShader')
    s.set(mx.inputs[0], a)
    s.t.links.new(tr.outputs[0], mx.inputs[1])
    s.t.links.new(em.outputs[0], mx.inputs[2])
    s.t.links.new(mx.outputs[0], s.out.inputs[0])
    s.m.cycles.emission_sampling = 'NONE'
    return s.m


def sea_mark(K, u, y, c='#c8302e', lamp='#ff4030', kind='can', no='4', k=1., bird=True, name=None, power=20):
    """channel marker that floats: cage with a top mark (can, cone or ball), number, lamp, weed. name: it rolls and its lamp blinks (8 pictures, 2 seconds)"""
    r, wz = R(), _wz(K)
    x, d = X(u), D(y, wz)
    P, sets = paint(c, .5, .55, .6), []
    with grab() as o:
        g = G('sea mark')
        g.lathe([(.60, -.25), (.66, .02), (.66, .22), (.58, .30), (0, .34)], 0, 0, 0, P, 18)
        g.lathe([(.67, -.10), (.68, .03), (.665, .08)], 0, 0, 0, leaf('#38502c', '#5a7038'), 18)
        for i in range(4):
            a = i * 1.5708 + .785
            g.tube([(.46 * math.cos(a), .46 * math.sin(a), .30), (.17 * math.cos(a), .17 * math.sin(a), 1.75)], .035, P, 6)
        for q, w in ((.75, .37), (1.25, .27)):
            for i in range(4):
                a, b = i * 1.5708 + .785, (i + 1) * 1.5708 + .785
                g.tube([(w * math.cos(a), w * math.sin(a), q), (w * math.cos(b), w * math.sin(b), q)], .024, P, 5)
        g.box(-.30, .30, -.40, -.36, .62, 1.14, paint('#f0ebe0', .5, .4, .5))
        g.lathe([(.22, 1.75), (.22, 1.80), (0, 1.80)], 0, 0, 0, P, 14)
        g.tube([(0, 0, 1.8), (0, 0, 2.06)], .03, P, 6)
        if kind == 'can':
            g.lathe([(.17, 2.30), (.17, 2.66), (0, 2.66)], 0, 0, 0, P, 14)
        elif kind == 'cone':
            g.lathe([(.20, 2.30), (0, 2.72)], 0, 0, 0, P, 14)
        else:
            g.ball(0, 0, 2.48, .19, P, 12)
        g.tube([(0, .10, 1.8), (0, .10, 2.4)], .022, P, 5)
        if bird:
            gull(g, .42, -.1, .31, False, 'sleep', .95)
        g.build()
        if no:
            text(no, 0, .88, .40, flat(c), 'AlfaSlabOne-Regular.ttf', y=-.405, ext=.002, bev=0, name='t sharp')
    with grab() as on:
        g = G('lamp on')
        g.lathe([(.075, 0), (.09, .10), (.06, .17), (0, .19)], 0, -.02, 2.04, emit(lamp, 12, 3.6), 11)
        g.build()
        if power:
            light('POINT', (0, -.35, 2.2), power, lamp, .10)
    with grab() as off:
        g = G('lamp off')
        g.lathe([(.075, 0), (.09, .10), (.06, .17), (0, .19)], 0, -.02, 2.04, flat(shade(lamp, -.35), .25, .5), 11)
        g.build()
    for q in (o, on, off):
        _put(q, x, d + .55 * k, wz, k)
    foam(K, u - 20 * k, u + 20 * k, y, .10 * k, gaps=.15)
    piv, base = Vector((x, d + .5 * k, wz)), [(q, q.matrix_basis.copy()) for q in o + on + off]

    def pose(i):
        t = math.sin(i * math.pi / 4)
        M = Matrix.Translation(piv + Vector((0, 0, .05 * k * math.cos(i * math.pi / 4)))) @ Matrix.Rotation(math.radians(6.) * t, 4, 'Y') @ Matrix.Translation(-piv)
        for q, m in base:
            q.matrix_basis = M @ m
        for q in on:
            q.hide_render = i > 1
        for q in off:
            q.hide_render = i <= 1
    if name:
        b = geo.bounds(o + on, 2)
        K.anim(name, (b[0] - 7 * k, b[1] + 7 * k, b[2] - 3, b[3] + 12 * k), 8, 4, pose)
    else:
        pose(0)


@cached
def _spray(x, z, w, h, t, seed=0, c='#f2faf8', low='#86a6ac'):
    """cloud of spray at moment t (0 .. 1) on a flat card that starts at height z, w wide, h high: five plumes that shoot up one after the other"""
    s, r = Sh('spray'), random.Random(seed)
    p = s.xyz(s.pos())
    u, v = s.ma('DIVIDE', s.sub(p[0], x), w), s.ma('DIVIDE', s.sub(p[2], z), h)
    n = s.noise(s.vec(s.add(s.mul(u, 5.), seed * 3.1), s.sub(s.mul(v, 2.6), t * 2.4)), 1., 6, .64, .9)
    n2 = s.noise(s.vec(s.add(s.mul(u, 24.), seed), s.sub(s.mul(v, 15.), t * 5.)), 1., 5, .72)
    f = None
    for i, (cx, lean, top, late) in enumerate(((-.30, -.22, .62, .10), (-.14, -.12, .95, .04), (.02, .02, 1.12, 0.), (.17, .13, .84, .06), (.32, .24, .55, .12))):
        q = max(0., min(1., (t - late) / (1. - late)))
        up = top * r.uniform(.88, 1.1) * math.sin(math.pi * min(1., q * 1.04) ** .60)
        wd = .075 + .16 * q
        k = s.add(u, s.mul(v, -lean * (1. + q)))                                  # plumes lean outwards
        one = s.sub(s.mul(s.smooth(s.absv(s.sub(k, cx * (.7 + .5 * q))), wd, wd * .1), up), v)
        f = one if f is None else s.mx(f, one)
    g = s.add(f, s.add(s.mul(s.sub(n, .5), .50 + .5 * t), s.mul(s.sub(n2, .5), .55)))
    a = s.mul(s.smooth(g, .0, .20), min(1., 1.55 - t * 1.15))
    col = s.mix(s.smooth(s.add(s.mul(n2, .75), s.add(s.mul(n, .35), s.mul(v, .25))), .42, .78), lin(low), lin(c))
    return s.pbr(col, .9, alpha=a, spec=.1, emit=col, estr=.25)


def wave_break(K, u, y=206, w=96, h=76, name='wave', wait=(1.5, 5.), z=0., d=None):
    """a sea that breaks over a wall: 9 pictures of a white fan that jumps up, hangs and falls. u, y = where it comes over the wall, w and h in units (at most 110 x 90). It stands just behind line y, so the wall itself must be drawn in front of it: give the depth of the wall's back as d"""
    d, x, W, H, seed = D(y, z) + .10 if d is None else d, X(u), w / core.S, h / 26.63, int(u) % 17
    z0, sets, N = Z(y, d) - .15, [[]], 8
    drops = [(random.Random(seed * 100 + i)) for i in range(54)]
    v = [(q.gauss(0, .55), q.uniform(.55, 1.12), q.uniform(.012, .040)) for q in drops]
    for f in range(1, N + 1):
        t = f / (N + .4)
        with grab() as o:
            g = G('spray noink flat')
            g.quad(x - W * .5, x + W * .5, z0, z0 + H * 1.25, d, _spray(round(x, 3), round(z0, 3), round(W, 3), round(H, 3), round(t, 3), seed))
            m = flat('#f0f8f8', .4, .3)
            for vx, vz, q in v:                                                   # drops that fly further than the cloud
                hh = H * (vz * 3.6 * t - 3.3 * t * t)
                if hh > 0:
                    g.ball(x + vx * W * .62 * t, d - .03, z0 + hh, q, m, 5, rz=q * 1.5)
            g.build()
        sets.append(o)
    _frames(K, name, sets, 9, 1, wait=list(wait))


def sandbags(g, u0, u1, y=217, rows=3, c='#b8a078', sag=.0):
    """wall of sandbags along the picture: every bag its own lump, wet at the bottom, a few slipped; about 5.5 units per row"""
    r, d = R(), D(y) + .22
    a, b, L = X(u0), X(u1), .56
    ms = [cloth(hexmix(c, q, t)) for q, t in (('#ffffff', .06), ('#6a5a48', .22), ('#d8c8a0', .3), ('#7a7a6a', .28))]
    wet = [cloth(hexmix(c, '#3a3430', t)) for t in (.42, .55)]
    for j in range(rows):
        off = L * .5 * (j % 2)
        n = int((b - a - off * 2 - j * .12) / L)
        for i in range(n):
            x, z = a + off + j * .06 + (i + .5) * L + r.uniform(-.03, .03), .085 + j * .185 + r.uniform(-.01, .01)
            m, tilt, n0 = r.choice(wet if j == 0 else ms), r.uniform(-.06, .06), len(g.v)
            q = [r.uniform(.9, 1.1) for _ in range(3)]
            for sx in range(9):
                f = (sx / 8 - .5) * 2
                e = (1 - abs(f) ** 3.2) ** .5 if abs(f) < 1 else 0.
                e = max(.16, e)
                for sy in range(9):
                    t = sy * math.pi * 2 / 9
                    g.v.append((x + f * L * .54 * q[0], d + j * .035 + .19 * q[1] * e * math.cos(t), z + .115 * q[2] * e * math.sin(t) + tilt * f + .010 * math.sin(f * 9 + i)))
            for sx in range(8):
                for sy in range(9):
                    k0, k1 = n0 + sx * 9 + sy, n0 + sx * 9 + (sy + 1) % 9
                    g.face((k0, k1, k1 + 9, k0 + 9), m, True)
            g.tube([(x - L * .47, d + j * .035 - .06, z + .06), (x - L * .45, d + j * .035 - .10, z - .06)], .010, flat(shade(c, -.45)), 4)


@cached
def _fall(f, n=4, c='#e4f0f0', low='#7f9ea6', dens=.5, scale=26., stretch=1.1, seed=0.):
    """falling water: torn streaks that move down from picture to picture (f of n)"""
    s = Sh('falling water')
    p = s.xyz(s.pos())
    a, b = s.mul(s.add(p[0], s.mul(p[1], .4)), scale), s.add(s.mul(p[2], stretch), f / n * 2.3)
    k = s.noise(s.vec(s.add(a, seed), b, seed), 1., 5, .62, .8)
    k2 = s.noise(s.vec(s.add(s.mul(a, .34), seed * 2.), s.mul(b, 2.4), f * .2), 1., 4, .6, .6)
    q = s.add(s.mul(k, .55), s.mul(k2, .45))
    col = s.mix(s.smooth(q, .42, .60), lin(low), lin(c))
    return s.pbr(col, .3, alpha=s.smooth(q, .58 - dens * .34, .66 - dens * .34), spec=.5, emit=col, estr=.14)


def _splash(g, x, d, z, r, seed, n=16, c='#eaf4f4'):
    """crown of drops where water hits something"""
    q, m = random.Random(seed), flat(c, .4, .3)
    for i in range(n):
        a, h, w = q.uniform(0, 6.283), q.random() ** 1.6, q.uniform(.4, 1.25)
        g.ball(x + r * w * math.cos(a), d + r * w * .5 * math.sin(a), z + r * 1.3 * h, q.uniform(.010, .024), m, 5)
    for i in range(3):
        rr = r * (.5 + i * .35 + q.uniform(-.05, .05))
        g.poly([(x + rr * math.cos(t), d + rr * .6 * math.sin(t), z + .006 + i * .001) for t in (k * .524 for k in range(12))], _fall(seed % 4, 4, scale=14., stretch=14., dens=.30 - .05 * i, seed=round(x, 2)))


def gutter_spill(K, u, y0, y1=218, d=0., w=.16, name=None, pipe=True):
    """a gutter that cannot take the rain: broken end at screen point (u, y0) on a wall at depth d, water pouring to the ground at line y1 and splashing up"""
    x, z0, d1 = X(u), Z(y0, d - .12), D(y1)
    if pipe:
        g = G('broken gutter')
        m = metal('#5a6a68', .5, .5, .6)
        g.tube([(x - 1.6, d - .13, z0 + .16), (x - .06, d - .13, z0 + .06)], .075, m, 8)
        g.tube([(x + .30, d - .07, z0 - .12), (x + .30, d - .07, .1)], .045, m, 7)
        for z in (z0 - .5, z0 * .5, .5):
            g.box(x + .23, x + .37, d - .12, d, z - .02, z + .02, iron())
        g.build()
    sets = []
    for f in range(4):
        with grab() as o:
            g = G('spill noink flat')
            for i, (ww, off, dn, sc) in enumerate(((1., 0., .95, 24.), (.7, -.03, .45, 44.))):
                g.sheet(lambda s_, t: (x + .10 * (1 - t) ** .5 + (s_ - .5) * w * ww * (1 + 1.5 * (1 - t) ** 1.4) + .018 * math.sin(t * 17 + f * 1.57 + i) * (1 - t), d - .14 + off - .16 * (1 - t) ** .5, z0 * t), 5, 16, _fall(f, 4, dens=dn, scale=sc, stretch=.9, seed=round(u * .01 + i, 2)))
            g.build()
            _boil(x + .10, d - .32, 0., .34, .34, f, int(u))
        sets.append(o)
    _frames(K, name, sets, 10, 2)


def outfall(K, u, y, r=.62, flow=1., d=0., name=None, grate=True, c='#8a8078'):
    """mouth of a big drain in a wall at depth d, middle at screen line y, r = radius in metres, with water shooting out and falling to the water level (K.wz) or, if that is higher than its foot, to the ground"""
    x, z, wz = X(u), Z(y, d), min(_wz(K), Z(y, d) - r - .1)
    g, m = G('outfall'), stone(c, edgewear=True)
    n = 14
    for i in range(n):
        a0, a1 = (i + .04) * 6.283 / n, (i + .96) * 6.283 / n
        g.ring(x, d, z, r, r + .20, d - .10, d + .02, m, 3, a0, a1)
    g.lathe([(r * .99, 0), (0, 0)], x, d - .02, z, flat('#0b0a0f'), 24, 'y')
    _torus(g, x, d - .10, z, r * .98, .030, metal('#5a4038', .7, .8, .6), 28, 5)
    if grate:
        for i in (-2, -1, 1, 2):
            q = i * r * .36
            hh = math.sqrt(max(0, r * r - q * q))
            g.tube([(x + q, d - .07, z - hh * (.2 if i in (-1, 1) else 1)), (x + q, d - .07, z + hh)], .022, metal('#4a3a36', .7, .8, .6), 5)
        g.tube([(x - r, d - .07, z + r * .1), (x + r, d - .07, z + r * .1)], .022, metal('#4a3a36', .7, .8, .6), 5)
    g.build()
    card(art2d.stain(int(u) % 5, 'rust'), x + r * .3, z - r - .35, r * 1.6, r * 1.5, d - .012)
    sets, dz = [], z - r * .30 - wz
    throw = min(1.7, .55 + .40 * flow) * math.sqrt(max(.1, dz))
    lip = lambda q: z - r * .30 - r * .62 * abs(q) ** 3.                             # the stream keeps the round shape of the pipe
    for f in range(4):
        with grab() as o:
            g = G('outflow noink flat')
            for i, (w, dn, sc, c0, c1) in enumerate(((.90, 1.25, 7., '#b4cccc', '#557880'), (.84, .60, 13., '#eaf6f4', '#8fb0b4'), (.95, .30, 22., '#f4fcfa', '#a8c4c6'))):
                def fn(s_, t, w=w, i=i):
                    q, t = (s_ - .5) * 2, 1 - t                                      # t = 0 at the pipe, 1 where it lands
                    rag = .05 * math.sin(q * 9 + i * 2 + f * 1.57) + .03 * math.sin(q * 23 + f * 3.1)
                    return (x + q * r * w * (1 + .26 * t * t), d - .04 - throw * t * (1 - .16 * abs(q) ** 2) - .025 * i, wz + (lip(q * w) - wz) * (1 - t * t) + .02 * i + rag * t * (1 - t))
                g.sheet(fn, 16, 14, _fall(f, 4, dens=dn, scale=sc, stretch=1.5, c=c0, low=c1, seed=round(u * .01 + i * 3, 2)))
            g.build()
            _boil(x, d - throw, wz, r * 1.5, r * 1.15, f, int(u))
        sets.append(o)
    _frames(K, name, sets, 9, 2)


def _boil(x, y, z, w, h, f, seed=0, n=4):
    """white water where a stream lands: low torn clouds in front of each other and a foam patch (w = half width, metres)"""
    g = G('boil noink flat')
    for i, (q, dy, k) in enumerate(((1.15, .12, .8), (.95, -.10, 1.), (1.25, -.30, .55))):
        g.quad(x - w * q * 1.3, x + w * q * 1.3, z - .02, z + h * k * 1.6, y + dy, _spray(round(x, 3), round(z - h * .18, 3), round(w * q * 2., 3), round(h * k, 3), round(.30 + .09 * ((f + i) % n), 3), seed % 13 + i * 3))
    r = random.Random(seed * 7 + f)
    m = flat('#f0f8f8', .4, .3)
    for _ in range(12):
        a, t = r.uniform(-1, 1), r.random()
        g.ball(x + a * w * 1.1, y - .25 * r.random(), z + h * t * (1 - .5 * abs(a)), r.uniform(.010, .024), m, 5)
    for i in range(3):
        rr = w * (1.0 + i * .28 + .07 * ((f + i) % n))
        g.poly([(x + rr * math.cos(t), y - .15 + rr * .55 * math.sin(t), z + .012 + i * .002) for t in (k * .3491 for k in range(18))], _fall((f + i) % n, n, scale=9., stretch=9., dens=.42 - .10 * i, seed=round(x + i, 2)))
    g.build()


def flood_wall(K, u0, u1, h=2.8, d=0., c='#8f9290', marks=True, wet=.4):
    """concrete flood wall: panels with joints, form marks, coping, rust below its bolts, a line of old high water"""
    a, b, g, r = *_ends(K, u0, u1), G('flood wall'), R()
    m = concrete(c, wet=wet)
    g.box(a, b, d + .06, d + .58, -.1, h + .12, flat('#1a1a20', .9))
    n = max(1, round((b - a) / 3.2))
    for i in range(n):
        x0, x1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
        g.box(x0 + .012, x1 - .012, d, d + .6, -.1, h, m, skip='b')
        g.box(x0 + .010, x1 - .010, d - .07, d + .66, h, h + .15, concrete(hexmix(c, '#ffffff', .12), wet=wet))
        for z in (.62, h - .55):
            for q in (.12, .88):
                g.lathe([(.05, 0), (.045, -.03), (0, -.035)], x0 + (x1 - x0) * q, d, z, metal('#5a4a44', .7, .7, .6), 8, 'y')
        if r.random() < .5:
            card(art2d.stain(r.randrange(9), r.choice(['rust', 'moss', 'drip'])), x0 + (x1 - x0) * r.uniform(.3, .7), h * .55, 1.1, h * .8, d - .008)
    if marks:
        g.box(a, b, d - .006, d, 1.02, 1.06, flat('#4a4a42', .9))
    return g.build()


def flood_gate(K, u, w=110, h=2.6, c='#d8a030', label='GATE 2', d=0., leak=True, name=None):
    """steel flood gate standing in front of a wall at depth d: ribbed plate between two guide posts, two hand wheels, a gauge, hazard edge. leak: water sprays from its seam (moves when it has a name)"""
    r, x, W = R(), X(u), w / core.S
    x0, x1, g = x - W / 2, x + W / 2, G('flood gate')
    P, D_, S_ = paint(c, .5, .55, .6, under='#8a4a30'), paint(shade(c, -.3), .5, .5, .6, under='#8a4a30'), metal('#5a5e66', .5, .5, .5)
    f = d - .34
    g.box(x0, x1, f + .10, f + .16, .02, h, _riveted(c, .30, .42, .024, .5))
    for i in range(4):
        z = .22 + (h - .4) * i / 3
        g.box(x0, x1, f - .04, f + .10, z - .055, z + .055, P)
        g.box(x0, x1, f - .06, f - .03, z - .09, z + .09, D_)
    n = max(3, int(W / .85))
    for i in range(n + 1):
        q = x0 + W * i / n
        g.box(q - .035, q + .035, f, f + .10, .05, h, P)
    for sd in (-1, 1):                                                            # guide posts with wheels
        q = x + sd * (W / 2 + .16)
        g.box(q - .16, q + .16, d - .46, d, 0, h + .45, concrete('#9a9a94', wet=.3))
        g.box(q - .09, q + .09, d - .50, d - .46, .05, h + .30, S_)
        z = 1.42
        g.lathe([(.05, 0), (.05, -.16), (0, -.17)], q, d - .50, z, S_, 10, 'y')
        _torus(g, q, d - .66, z, .25, .026, paint('#c8382c', .45, .4, .4), 22, 6)
        for i in range(5):
            a = i * 1.2566 + sd * .3
            g.tube([(q, d - .66, z), (q + .25 * math.cos(a), d - .66, z + .25 * math.sin(a))], .018, paint('#c8382c', .45, .4, .4), 5)
    for i in range(int(W / .24)):
        q = x0 + i * .24
        g.poly([(q, f - .064, .04), (q + .12, f - .064, .04), (q + .20, f - .064, .20), (q + .08, f - .064, .20)], flat('#1c1a22'))
    g.build()
    text(label, x, h - .52, .34, flat('#1c1a22'), 'StardosStencil-Bold.ttf', y=f + .096, ext=.002, bev=0, width=min(W * .5, .27 * len(label)), name='t sharp')
    if leak:
        sets, spots = [], [(x0 + .03, r.uniform(1.0, 1.5), 1), (x1 - .03, r.uniform(.7, 1.1), -1), (x0 + W * r.uniform(.40, .62), .22, 1)]
        for k in range(4 if name else 1):
            with grab() as o:
                for j, (q, z, sd) in enumerate(spots):
                    g = G('leak noink flat')
                    far, out_ = (.62, .70) if z > .5 else (.10, .55)
                    for i, (dn, sc) in enumerate(((.80, 30.), (.35, 55.))):
                        g.sheet(lambda s_, t: (q + sd * far * (1 - t) + (s_ - .5) * (.025 + .16 * (1 - t) ** 1.3), f - .07 - out_ * (1 - t) - .012 * i, z * (1 - (1 - t) ** 2) + .02 * (s_ - .5)), 4, 14, _fall(k, 4, dens=dn, scale=sc, seed=j * 2. + i))
                    g.build()
                    _boil(q + sd * far, f - .07 - out_, 0., .22, .20, k, j + int(u))
            sets.append(o)
        _frames(K, name, sets, 10, 2)


def storm_mast(K, u, y=217, h=7.2, cones=2, lamps=('#ff4030', '#f4f0e0', '#ff4030'), name='storm', power=30):
    """storm warning mast: yard with black cones, two warning flags that whip in the wind, signal lamps one above the other, a wind cup on top, ladder rungs, a box with the barometer"""
    x, d, g = X(u), D(y) + .16, G('storm mast')
    w, I = paint('#f0ebe0', .45, .4, .5), iron()
    g.box(x - .30, x + .30, d - .24, d + .24, 0, .16, concrete('#9a9a94'))
    g.tube([(x, d, .1), (x, d, h * .55), (x, d, h)], [.085, .070, .045], w, 10)
    g.lathe([(.088, 0), (.086, .5)], x, d, .16, paint('#c8382c', .45, .4, .5), 12)
    for i in range(int(h * .62 / .34)):
        g.tube([(x - .15, d - .06, .9 + i * .34), (x + .15, d - .06, .9 + i * .34)], .012, I, 4)
    zy = h * .84
    g.tube([(x - 1.25, d, zy), (x + 1.25, d, zy)], .036, w, 7)
    for sd in (-1, 1):
        g.tube([(x + sd * 1.2, d, zy), (x, d, h - .25)], .008, I, 3)
        g.tube([(x, d, h * .92), (x + sd * 1.7, d + .3, .02)], .009, I, 3)
        g.box(x + sd * 1.7 - .10, x + sd * 1.7 + .10, d + .2, d + .4, 0, .10, concrete('#9a9a94'))
    for i in range(cones):                                                        # black cones: gale expected
        z = zy - .24 - i * .62
        g.tube([(x + 1.0, d, z + .62 if i else zy), (x + 1.0, d, z)], .008, I, 3)
        g.lathe([(.22, -.38), (0, 0)], x + 1.0, d, z, flat('#17151c', .8), 14)
        g.lathe([(.22, -.38), (0, -.38)], x + 1.0, d, z, flat('#17151c', .8), 14)
    g.box(x - .19, x + .19, d - .22, d - .07, 1.18, 1.62, wood('#8a5a34'))              # barometer
    g.lathe([(.12, 0), (.12, -.02), (.10, -.02), (0, -.012)], x, d - .22, 1.42, brass(), 16, 'y')
    g.lathe([(.098, 0), (0, 0)], x, d - .236, 1.42, flat('#f4eee0'), 14, 'y')
    g.tube([(x, d - .245, 1.42), (x - .06, d - .245, 1.36)], .006, flat('#a8302a'), 4)
    g.slab([(x - .24, 1.62), (x + .24, 1.62), (x, 1.78)], d - .26, d - .04, tiles('#5a5f6e', .1, .08))
    g.tube([(x, d, h), (x, d, h + .30)], .012, I, 4)
    for i in range(3):
        a = i * 2.094 + .4
        q = (x + .20 * math.cos(a), d + .20 * math.sin(a), h + .30)
        g.tube([(x, d, h + .30), q], .008, I, 3)
        g.ball(*q, .050, paint('#c8382c', .4, .2, .3), 7)
    g.build()
    for i, c in enumerate(lamps):
        z = h * .74 - i * .34
        with grab() as o:
            g = G('signal lamp')
            g.lathe([(.065, 0), (.08, .06), (.08, .14), (.05, .20), (0, .22)], x - .20, d - .06, z, emit(c, 9, 3.2), 11)
            g.build()
            if power and i == 1:
                light('POINT', (x - .2, d - .5, z), power, '#ff8060', .1)
        g = G('lamp arm')
        g.tube([(x, d, z), (x - .20, d - .06, z)], .016, I, 4)
        g.lathe([(.09, .21), (.03, .27), (0, .28)], x - .20, d - .06, z, I, 10)
        g.build()
        if i == 1:
            K.glow(U(x - .2), SY(z + .1, d), 40, '#ff6a50', .20)
    for i, (kind, c) in enumerate((('square', '#d8382c'), ('square', '#d8382c'))[:2]):
        flag(K, U(x - 1.22), SY(zy - .10 - i * .74, d), .95, .62, c, '#17151c', kind, d, -1, name and f'{name}_flag{i}')


def tide_board(K, u, y=218, rows=('TIDES TODAY', 'HIGH 6.12', 'LOW 12.40', 'HIGH 18.55'), w=1.25, h=.88, c='#1f3a44'):
    """notice board of the harbour office on two posts, with a little roof"""
    x, d, g = X(u), D(y) + .10, G('tide board')
    for sd in (-1, 1):
        g.box(x + sd * w * .40 - .04, x + sd * w * .40 + .04, d - .04, d + .04, 0, 1.0 + h, wood('#8a6a4c', along='z'))
    g.box(x - w / 2 - .05, x + w / 2 + .05, d - .10, d - .04, .82, .92 + h, wood('#8a6a4c'))
    g.slab([(x - w / 2 - .16, .94 + h), (x + w / 2 + .16, .94 + h), (x, 1.22 + h)], d - .22, d + .10, tiles('#5a5f6e', .12, .1))
    g.build()
    card(art2d.board(tuple(rows), c, '#ffd98a', '#f0ebe0', w=330, h=230), x, .87 + h / 2, w - .06, h - .06, d - .108, name='card sharp')


# ================================================================================================= contact sheets
DAY = dict(exposure=1.0, white=6.5, sat=1.14, contrast=1.07, lift='#0a0e1a', gain='#fffaf0', shadow_tint='#2a5078', light_tint='#ffe2a8', tint=.10, bloom=.40, ink='#141420', haze=0.)
STORM = dict(exposure=1.12, white=5., sat=1.02, contrast=1.10, lift='#080c16', gain='#f4faff', shadow_tint='#1c3450', light_tint='#ffd8a0', tint=.12, bloom=.75, ink='#0c1018', haze=0.)


@cached
def _backcloth(top, bottom, z0, z1):
    s = Sh('backcloth')
    nd = s.n('ShaderNodeEmission', {'Color': s.mix(s.smooth(s.xyz(s.pos())[2], z0, z1), lin(bottom), lin(top)), 'Strength': 1.})
    s.t.links.new(nd.outputs[0], s.out.inputs[0])
    s.m.cycles.emission_sampling = 'NONE'
    return s.m


def _sky(K, top, bottom, y0=-30, y1=170, d=80.):
    """plain sky for the sheets (a room gets its sky from the district)"""
    g = G('backcloth noink')
    g.quad(X(-80), X(K.W + 80), Z(420, d), Z(-60, d), d, _backcloth(top, bottom, Z(y1, d), Z(y0, d)))
    o = g.build()
    o.visible_diffuse = o.visible_glossy = o.visible_shadow = False


def _show(K, **poses):
    """sheets show moving pictures and foreground pieces where they stand; poses = which picture of an animation"""
    for q in K.anims:
        if q['name'] in poses:
            q['fn'](poses[q['name']])
    for q in K.sprites + K.fg:
        for o in q['objects']:
            o.hide_render = False


def _day(K):
    rig.sky('#5f9ad8', '#cfe2ea', '#8c8a7a', 1.15)
    rig.sun((.95, .80, -1.05), 8.5, '#ffe8c0', 1.2)


def sheet_canal(K):
    _sky(K, '#4f94d4', '#d8ecec')
    surface(K, 0, 640, 150, 214, 'canal')
    far_bank(K, 0, 640, 150)
    flotsam(K, 350, 470, 180, 200, 22, 'lilies')
    flotsam(K, 0, 640, 156, 200, 26)
    reeds(K, 548, 600, 205, name='reeds')
    swans(K, 420, 188, name='swans')
    boat = rowboat(K, 296, 196, '#e8dcc4', '#c8503c', 'PIP', cover=True, k=.86, name='pip', how='rock')
    coping(K, 0, 640, rings=(60, 250, 470))
    railing(K, 0, 640, gaps=((262, 318),), buoy=(420,))
    g = G('quay things')
    a = bollard(g, 276, kind='iron')
    rope(g, a, (X(262), D(192, -.8), -.45), .12)
    bollard(g, 306, kind='cannon')
    rope_coil(g, X(330), -.12)
    bollard(g, 556, kind='cleat')
    st.cat(g, 120, -.35, 0., '#3a3440')
    g.build()
    lifebuoy(K, 180)
    st.floor(K, slabs('#b0a48f'), y0=214)
    person('towna', X(520), D(236))
    _show(K)


sheet_canal.light, sheet_canal.look = _day, DAY


def sheet_market(K):
    _sky(K, '#4f94d4', '#d8ecec')
    st.floor(K, cobble('#a89c94'), y0=100)
    stall_roofs(K, 0, 640, 3.3)
    for u, t, n in ((54, 'fruit', None), (250, 'fish', 'fishman'), (356, 'closed', None), (462, 'flowers', None), (590, 'cheese', None)):
        stall(K, u, t, 94, name=n, gulls=1 if t == 'fish' else 0)
    pennants(K, (0, 96), (320, 92), name='flags1')
    pennants(K, (320, 92), (640, 98))
    bulb_string(K, [(100, 126), (204, 126)], 5, d=.2)
    handcart(g_ := G('cart'), 152, 218, 'veg')
    g_.build()
    chalkboard(K, 306, 219, ('FRESH', 'COD 1.20', 'EEL 90', 'OLD JOKES FREE'))
    g = G('market things')
    sack(g, X(408), .05, 0., 1.05, 'potatoes')
    sack(g, X(421), -.08, 0., .95, 'onions')
    sack(g, X(414), .42, 0., 1.05)
    basket(g, X(518), .02, 0., fill='pippins')
    fruit_crate(g, X(530), .30, 0., fill='lemons')
    fruit_crate(g, X(530), .30, .30, fill='tomatoes')
    g.build()
    person('towna', X(610), D(238))
    _show(K)


def sheet_trades(K):
    _sky(K, '#4f94d4', '#d8ecec')
    st.floor(K, cobble('#a89c94'), y0=100)
    for i, t in enumerate(('bread', 'veg', 'watches', 'tapes', 'junk', 'crabs')):
        stall(K, 54 + i * 106, t, 94, roof='gable' if i % 3 == 1 else 'slope')
    person('towna', X(600), D(236))
    _show(K)


sheet_market.light, sheet_market.look = _day, DAY
sheet_trades.light, sheet_trades.look = _day, DAY


def sheet_boats(K):
    _sky(K, '#4f94d4', '#f4e6cc', 0, 128)
    surface(K, 0, 640, 122, 330, 'harbor', path=(470, 40))
    freighter(K, 500, 125)
    sailboat(K, 380, 134, k=.34, number='4', c='#f0e8d8', stripe='#2c62a0')
    sailboat(K, 610, 146, k=.55, flip=True)
    fishing_boat(K, 66, 160, k=.72)
    houseboat(K, 230, 158, k=.6)
    tug(K, 410, 182, k=.8, lit=True)
    ferry(K, 560, 218, k=.86)
    wreck(K, 90, 226, k=.9)
    barge(K, 280, 240, 'flowers')
    barge(K, 440, 300, 'fruit', 'TWO SISTERS', '#2c5a8a', '#d8602e', flip=True)
    rowboat(K, 60, 290, load='nets')
    rowboat(K, 190, 304, '#c8503c', label='PIP', load='dog', flip=True)
    person('towna', X(320), D(330))
    _show(K)


def sheet_bridge(K):
    _sky(K, '#4f94d4', '#d8ecec')
    surface(K, 0, 640, 150, 372, 'canal', z=-1.0, live=[(0, 640, 152, 200), (150, 490, 340, 360)])
    far_bank(K, 0, 640, 150, gaps=[(10, 114)], trees=.6)
    stone_bridge(K, 8, 116, 150)
    rowboat(K, 60, 184, '#c8503c', label=None, load='dog', k=.7)
    mill_wheel(K, 566, 176, 1.15, name='mill')
    iron_bridge(K, 120, 520, 252, 316)
    st.floor(K, slabs('#b0a48f'), None, 118, 214)
    st.floor(K, slabs('#b0a48f'), 522, None, 214)
    coping(K, 0, 120)
    coping(K, 520, 640)
    quay_side(K, 120, 210, 372)
    quay_side(K, 520, 210, 372, side=-1)
    person('towna', X(330), D(290))
    _show(K)


def _pier_sheet(K, state):
    _sky(K, '#4f94d4', '#e4ecdc', 0, 130)
    surface(K, 0, 640, 122, 214, 'harbor', live=[(300, 640, 124, 200)])
    st.floor(K, slabs('#b0a48f'), y0=214)
    coping(K, 0, 372, 204, 214)
    bridge_house(K, 330)
    bascule(K, 380, state)
    fishing_boat(K, 120, 176, 'ROSALIND', '#c8503c', k=.8, crew=True)
    person('towna', X(290), D(250))
    _show(K)


def sheet_bascule_up(K):
    _pier_sheet(K, 'up')


def sheet_bascule_down(K):
    _pier_sheet(K, 'down')


for _f in (sheet_boats, sheet_bridge, sheet_bascule_up, sheet_bascule_down):
    _f.light, _f.look = _day, DAY


def _dusk(K):
    rig.sky('#5a6cb8', '#f0bc98', '#6e6478', 1.25)
    rig.sun((1.5, 1.0, -.95), 8., '#ffb070', 1.8)


def _gale(K):
    rig.sky('#4f6272', '#8fa0a6', '#2a323a', .95)
    rig.sun((.6, 1.2, -1.6), 1.6, '#b8ccd8', 12.)


EVENING = dict(DAY, exposure=1.05, white=5.6, sat=1.06, lift='#0e0c20', gain='#fff8f0', shadow_tint='#2f4080', light_tint='#ffcc90', tint=.13, bloom=.6)


def sheet_pier(K):
    _sky(K, '#4a62b0', '#ffc08a', -10, 124)
    surface(K, 0, 640, 122, 214, 'evening', path=(150, 60), live=[(0, 640, 124, 160), (0, 640, 176, 200)])
    freighter(K, 90, 126, k=.16, lit=True)
    sailboat(K, 214, 134, k=.36, sail='#f0d0b0')
    d = pier(K, 252, None, 146, 158, tyres=4)
    bait_shed(K, 560, d=D(150, 0.), k=.82)
    bulb_string(K, [(260, 104), (380, 100), (516, 96)], 9, d=D(150, 0.), power=30, name='loose')
    g = G('pier things')
    for u in (260, 380, 516):
        g.tube([(X(u), D(150, 0.), 0), (X(u), D(150, 0.), Z(104, D(150, 0.)) + .2)], .05, wood('#7a5a40', along='z'), 7)
    gull(g, X(380), D(150, 0.), Z(104, D(150, 0.)) + .2, True, 'cry')
    pot_stack(g, 300, 154, 3)
    g.build()
    person('townb', X(420), D(152, 0.), 0, 'idle', 1, dress=3, k=.92)
    fishing_boat(K, 350, 193, "LOU'S LUCK", k=.78, lit=True)
    pontoon(K, 40, 170, 184, gangway=(150, 214, 206))
    rowboat(K, 92, 196, '#c8a03a', label='SAL', k=.9)
    coping(K, 0, 640)
    railing(K, 392, 640, kind='rope')
    railing(K, 0, 62, kind='chain')
    quay_lamp(K, 246, power=120, name='quaylamp')
    ferry_bell(K, 206, name='bell')
    net_rack(K, 460, 70, name='nets')
    g = G('quay gear')
    bollard(g, 26, kind='stone')
    bollard(g, 380, kind='bitts')
    winch(g, 110)
    pot_stack(g, 178, 217, 6)
    fish_boxes(g, 300, 218, 5)
    ice_heap(g, 352, 218)
    anchor(g, 528, 218)
    rope_coil(g, X(552), -.12, 0, .3, 5)
    glass_float(g, X(570), -.05, .14, .14)
    glass_float(g, X(579), -.16, .11, .11, '#5a8ac0')
    g.build()
    tide_board(K, 612)
    st.floor(K, slabs('#8f909c'), y0=214)
    person('towna', X(420), D(240))
    _show(K)


def sheet_storm(K):
    _sky(K, '#2c3c4c', '#8a9ca0', -20, 124)
    surface(K, 0, 640, 122, 214, 'storm')
    at = breakwater(K, 330, None, 142, end='left')
    lighthouse(K, 382, at=at)
    tug(K, 200, 160, k=.55, lit=True)
    sea_mark(K, 90, 190, name='mark4', no='4')
    sea_mark(K, 286, 172, '#2f8a5a', '#50ff90', 'cone', '7', .7, False, name='mark7')
    wave_break(K, 520, 128, 100, 84, name='wave', d=at[0] + 1.)
    coping(K, 0, 640)
    wave_break(K, 340, 206, 100, 84, name='wave2')
    storm_mast(K, 40)
    g = G('storm things')
    sandbags(g, 120, 250, 217, 4)
    bollard(g, 420, kind='iron')
    g.build()
    railing(K, 450, 640, kind='pipe', c='#c8c4b8')
    st.floor(K, asphalt(wet=.8), y0=214)
    person('towna', X(420), D(240))
    _show(K, wave=3, wave2=4)


def sheet_flood(K):
    _sky(K, '#2c3c4c', '#8a9ca0', -20, 124)
    K.wz = -.13
    flood_wall(K, 0, 640, 3.6)
    outfall(K, 74, 176, .95, name='out1')
    outfall(K, 170, 186, .6, name='out2')
    flood_marks(K, 218, ((150, '1953'), (172, '1931')))
    flood_gate(K, 390, 120, name='gate2')
    flood_gate(K, 530, 90, label='GATE 3', c='#4a7a8a', name='gate3')
    gutter_spill(K, 304, 112, name='spill')
    g = G('flood things')
    sandbags(g, 254, 330, 222, 3)
    g.build()
    lifebuoy(K, 610)
    st.floor(K, asphalt(wet=.8), y0=214)
    person('towna', X(420), D(240))
    _show(K)


def sheet_roadbridge(K):
    _sky(K, '#2c3c4c', '#8a9ca0', -20, 140)
    surface(K, 0, 640, 134, 214, 'storm', z=-3.5)
    truss(K, sign='11 FT 6', sign_at=200)
    tug(K, 470, 178, k=.7, lit=True)
    sea_mark(K, 120, 176, '#2f8a5a', '#50ff90', 'cone', '7', .8, False, name='mark7')
    railing(K, 0, 640, 212, 'pipe', c='#5a7a70', step=1.43)
    st.pavement(K, pave=concrete('#8a8a88', wet=.6), road=asphalt(wet=.8))
    expansion_joint(K, 160, 214, 344)
    expansion_joint(K, 520, 214, 344)
    scupper(K, 300, name='scupper')
    fishing_rods(K, 360, 214, d=D(212), name='bite')
    g = G('locks')
    padlocks(g, 556, 620, .96, D(212))
    g.build()
    person('towna', X(420), D(236))
    _show(K)


def _shop(K):
    rig.sky('#4f6272', '#8fa0a6', '#5a4a3c', .55)
    rig.sun((.5, 1.4, -1.2), 1.2, '#b8ccd8', 12.)
    for u in (110, 330, 550):
        light('AREA', (X(u), -1.6, 3.6), 75, '#ffd49a', 1.6, (0, 0, 0))


def sheet_inside(K):
    """a bait shop and a noodle corner by the river: the same water, far bank and boats seen through windows, foot line 196"""
    _sky(K, '#2c3c4c', '#8a9ca0', 0, 90)
    surface(K, -40, 240, 76, 150, 'storm', live=False)
    fishing_boat(K, 92, 101, 'NELL', k=.62, flip=True, lit=True)
    sea_mark(K, 40, 90, '#2f8a5a', '#50ff90', 'cone', '7', .5, False, name='mark7')
    surface(K, 400, 640, 88, 150, 'canal', live=False)
    far_bank(K, 440, 600, 88, k=.30, top=(20, 40), boats=2., sofa=False)
    g = G('wall')
    bd, cr = paint('#5a8a86', .55, .4, .6, under='#a88a68'), stucco('#d8c098', .5, .3, '#9a7a58', .1)
    w0, w1 = (X(27), X(133), Z(109, 0), Z(37, 0)), (X(462), X(578), Z(143, 0), Z(27, 0))
    g.holes(X(-20), X(330), 0, 7.4, [w0], 0, .16, bd)
    g.holes(X(330), X(660), 0, 7.4, [w1], 0, .16, cr)
    cx, cz, q = (w1[0] + w1[1]) / 2, (w1[2] + w1[3]) / 2, (w1[1] - w1[0]) / 2
    for i in range(4):                                                            # corners that make the square hole round
        c0 = i * math.pi / 2
        sx, sz = math.cos(c0 + math.pi / 4), math.sin(c0 + math.pi / 4)
        g.slab([(cx + q * math.copysign(1, sx), cz + q * math.copysign(1, sz))] + [(cx + q * math.cos(t), cz + q * math.sin(t)) for t in (c0 + j * math.pi / 20 for j in range(10, -1, -1))], .0, .16, cr)
    _torus(g, cx, .0, cz, q, .07, wood('#7a3a2a'), 48, 8)
    for i in range(4):
        _bar(g, cx + (i - 1.5) * q * .5, cz - q * .86 * math.sin(math.acos(min(.99, abs(i - 1.5) * .5))), cx + (i - 1.5) * q * .5, cz + q * .86 * math.sin(math.acos(min(.99, abs(i - 1.5) * .5))), .045, .02, .07, wood('#7a3a2a', along='z'))
    fr = paint(CREAM, .5, .4, .5)
    for a, b, z0, z1 in ((w0[0] - .1, w0[1] + .1, w0[3], w0[3] + .1), (w0[0] - .16, w0[1] + .16, w0[2] - .1, w0[2]), (w0[0] - .1, w0[0], w0[2], w0[3]), (w0[1], w0[1] + .1, w0[2], w0[3]), ((w0[0] + w0[1]) / 2 - .03, (w0[0] + w0[1]) / 2 + .03, w0[2], w0[3])):
        g.box(a, b, -.05, .03, z0, z1, fr)
    g.quadz(X(-20), X(660), -14, .2, 0, wood('#8a6a4c', grain=.6, tone=.25))
    wall_net(g, 150, 262, 34, 84)
    float_bunch(g, X(284), -.03, Z(40, 0), 6)
    float_bunch(g, X(306), -.03, Z(48, 0), 5)
    glass_float(g, X(296), -.12, Z(104, 0), .16)
    ringbuoy(g, X(322), -.06, Z(74, 0), .30)
    oar(g, X(150), -.05, 0.05, X(196), 3.0)
    oar(g, X(162), -.05, 0.05, X(150), 3.05, '#2c62a0')
    pot_stack(g, 60, 200, 6)
    rope_coil(g, X(122), -.4, 0., .26, 4)
    anchor(g, 226, 199, 1.3)
    lobster_pot(g, X(286), -.5)
    gull(g, X(286), -.5, .42, True, 'look')
    sack(g, X(360), -.4, 0., 1.05, 'onions')
    fish_box(g, X(394), -.45, 0.)
    fish_box(g, X(394), -.45, .245)
    g.build()
    text('RED LADY', X(182), 1.52, .15, flat('#5a3020'), 'Rye-Regular.ttf', y=-.115, ext=.001, bev=0, rot=-1.06, name='t sharp noink')
    person('towna', X(420), D(222))
    _show(K)


sheet_inside.light, sheet_inside.look, sheet_inside.foot = _shop, dict(DAY, exposure=1.05, bloom=.55), 196.
sheet_pier.light, sheet_pier.look = _dusk, EVENING
for _f in (sheet_storm, sheet_flood, sheet_roadbridge):
    _f.light, _f.look = _gale, STORM
