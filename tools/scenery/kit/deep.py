"""Under the surface: light that burns below water, and what it throws at walls.

    from kit import deep
    with grab() as o: ...                                     # a wall, a bench, a sign that stand in the water, built as they stand
    deep.below(K, o, level=-.35)                              # everything of it under the level is bent by a slow wave of 3 u
    deep.skin(K, 246, 1500, 186, 232, z=-.35, lamps=[(1262, 196)])        # the surface over it: greener the deeper one looks, a soft disc over every lamp
    deep.lamp(K, 1262, 188, 6.1)                              # a globe that burns down there and lights the ceiling
    deep.ripples(K, 'net_a', (300, 540, 40, 80), vault.at)    # the net of light on a wall or a vault, 8 pictures, 5 a second

A water level is z in metres, d a depth in metres behind the wall line, regions are screen units (x0, x1, y0, y1).
A colleague who only wants the net on his wall: deep.ripples(K, 'net', (u0, u1, y0, y1), d) with d = the depth of the wall."""
import math

import bpy
import bmesh
import numpy as np
from PIL import Image

from kit import art2d
from scn import core, geo
from scn.all import *
from scn.shade import Sh, cached, lin

TAU = 2 * math.pi
GOLD, TURQ = '#ffe0a0', '#7fe8d8'
NET = (7.2, 3.6)                                                 # metres one picture of the net covers before it repeats


# ================================================================================================= the net of light
@art2d.cached
def _net(i=0, frames=8, seed=3, w=768, h=384, soft=2.1, v=6):
    """real caustics: a grid of rays is bent by a small swell and counted where it lands. The swell comes back to its beginning after `frames` pictures, and the picture repeats in both directions"""
    r = np.random.default_rng(seed)
    n = 3
    yy, xx = np.mgrid[0:h * n, 0:w * n].astype(np.float32)
    x, y, t = xx / (w * n), yy / (h * n), i / frames
    gx, gy = np.zeros_like(x), np.zeros_like(x)
    for _ in range(20):
        mx, my = int(r.integers(-10, 11)), int(r.integers(-6, 7))
        if mx == 0 and my == 0:
            mx = 3
        k = math.hypot(mx, my * 2.)
        a = .62 / k ** 1.55
        ph = TAU * (mx * x + my * y + r.choice((-1, 1)) * t) + r.uniform(0, TAU)
        s = np.sin(ph) * a
        gx += s * mx
        gy += s * my * 2
    q = .023
    px = np.floor((x + gx * q) * w).astype(np.int64) % w
    py = np.floor((y + gy * q * 2) * h).astype(np.int64) % h
    c = np.bincount((py * w + px).ravel(), minlength=w * h).reshape(h, w).astype(np.float32) / (n * n)
    f = np.fft.rfft2(c)
    ky, kx = np.fft.fftfreq(h)[:, None], np.fft.rfftfreq(w)[None]
    c = np.fft.irfft2(f * np.exp(-2 * (math.pi * soft) ** 2 * (kx ** 2 + ky ** 2)), (h, w))
    c = np.clip((c - .85) / 2.3, 0, 1) ** .9
    a = (c * 255).astype(np.uint8)
    return Image.fromarray(np.dstack([a, a, a, np.full_like(a, 255)]), 'RGBA')


@cached
def _light_mat(path, color, k, core_='#f4fff0'):
    """adds the light of the picture to whatever lies behind; the attribute `fade` lets it run out at the borders"""
    s = Sh('net')
    im = s.n('ShaderNodeTexImage', {'Vector': s.n('ShaderNodeUVMap').outputs[0]}, interpolation='Linear', extension='REPEAT')
    im.image = bpy.data.images.load(path, check_existing=True)
    im.image.colorspace_settings.name = 'Non-Color'
    v = s.xyz(im.outputs[0])[0]
    fd = s.n('ShaderNodeAttribute', attribute_name='fade').outputs[2]
    col = s.mix(s.mul(s.smooth(v, .45, 1.), .6), lin(color), lin(core_))
    em = s.n('ShaderNodeEmission', {'Color': col, 'Strength': s.mul(s.mul(v, fd), k)})
    ad = s.n('ShaderNodeAddShader')
    s.t.links.new(s.n('ShaderNodeBsdfTransparent').outputs[0], ad.inputs[0])
    s.t.links.new(em.outputs[0], ad.inputs[1])
    s.t.links.new(ad.outputs[0], s.out.inputs[0])
    s.m.cycles.emission_sampling = 'NONE'
    return s.m


def _unseen(o, glossy=False):
    """only the camera sees it: no shadow, no bounce"""
    o.visible_shadow = o.visible_diffuse = o.visible_transmission = False
    o.visible_glossy = glossy
    return o


def net(K, region, surf, color=TURQ, k=.5, frame=0, frames=8, seed=3, scale=1., pad=(26, 14), shift=(0., 0.), gain=None, name='net noink flat'):
    """one picture of the net, lying on a wall. surf = depth of the wall in metres, or a function: screen line y -> (depth, height), as Shell.at of kit.under gives it. pad = units over which it
    runs out at the sides and at top and bottom; gain = function (u, y) -> 0..1 for places where the light is weaker"""
    u0, u1, y0, y1 = region
    at = surf if callable(surf) else (lambda y: (surf, Z(y, surf)))
    nx, ny = max(2, int((u1 - u0) / 10)), max(2, int((y1 - y0) / 6))
    pts, uv, fd = [], [], []
    us, ys = [u0 + (u1 - u0) * i / nx for i in range(nx + 1)], [y0 + (y1 - y0) * j / ny for j in range(ny + 1)]
    q, run = None, 0.
    for y in ys:
        d, z = at(y)
        run += 0. if q is None else math.hypot(d - q[0], z - q[1])
        q = (d, z)
        for u in us:
            pts.append((X(u), d - .03, z))
            uv.append(((X(u) + shift[0]) / (NET[0] * scale), (run + shift[1]) / (NET[1] * scale)))
            e = min(1., (u - u0) / pad[0], (u1 - u) / pad[0]) if pad[0] else 1.
            f = min(1., (y - y0) / pad[1], (y1 - y) / pad[1]) if pad[1] else 1.
            fd.append(max(0., e) * max(0., f) * (gain(u, y) if gain else 1.))
    m = nx + 1
    me = bpy.data.meshes.new(name)
    me.from_pydata(pts, [], [(j * m + i, (j + 1) * m + i, (j + 1) * m + i + 1, j * m + i + 1) for j in range(ny) for i in range(nx)])
    l = me.uv_layers.new(name='UVMap')
    for i, lp in enumerate(me.loops):
        l.data[i].uv = uv[lp.vertex_index]
    a = me.attributes.new('fade', 'FLOAT', 'POINT')
    a.data.foreach_set('value', fd)
    me.materials.append(_light_mat(_net(frame, frames, seed), color, k))
    return _unseen(geo.link(bpy.data.objects.new(name, me)))


def ripples(K, name, region, surf, color=TURQ, k=.5, frames=8, fps=5, **more):
    """the net of light that water throws at a wall, moving: `frames` pictures, `fps` a second (slower than breathing). A script can let it hold its breath: room.vis.life.play(name, 'still'),
    and go on: play(name, 'flow'). more: scale, seed, shift, pad, gain as in net(), requires / unless and the rest as in K.anim"""
    own = {q: more.pop(q) for q in ('scale', 'seed', 'shift', 'pad', 'gain') if q in more}
    obs = [net(K, region, surf, color, k, i, frames, name='net %s %d noink flat' % (name, i), **own) for i in range(frames)]

    def pose(i):
        for j, o in enumerate(obs):
            o.hide_render = j != i
    more.setdefault('acts', dict(flow=[0, frames, fps], still=[0, 1, 1]))
    K.anim(name, region, frames, fps, pose, **more)
    return obs


# ================================================================================================= things that stand in the water
def bend(x, z, level, amp=.085):
    """how far a point under the level is moved to the side, in metres: nothing at the surface, a slow wave below"""
    t = level - z
    return 0. if t <= 0 else amp * min(1., t / .35) * (math.sin(z * 5.1 + x * .45) + .35 * math.sin(z * 11.3 - x * .9 + 1.))


def below(K, objs, level=-.35, amp=.085, step=.11, to=-3.):
    """bends every mesh among objs (of grab) under the water level by a slow wave of about 3 u. Letters must be cards, not text objects"""
    for o in objs:
        if o.type != 'MESH':
            continue
        o.data.transform(o.matrix_basis)
        o.matrix_basis.identity()
        if not o.data.vertices or min(v.co.z for v in o.data.vertices) > level - .02:
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        z = level
        lo = min(v.co.z for v in bm.verts)
        while z > max(lo, to):
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-4, plane_co=(0, 0, z), plane_no=(0, 0, 1))
            z -= step
        for v in bm.verts:
            v.co.x += bend(v.co.x, v.co.z, level, amp)
        bm.to_mesh(o.data)
        bm.free()


def warp(s, level=-.35, amp=.085):
    """for materials that are mapped by position: (x, height) of the picture that is bent in the same way as the meshes"""
    p = s.xyz(s.pos())
    t = s.sub(level, p[2])
    a = s.mul(s.smooth(t, 0., .35), amp)
    w = s.add(s.ma('SINE', s.add(s.mul(p[2], 5.1), s.mul(p[0], .45))), s.mul(s.ma('SINE', s.add(s.sub(s.mul(p[2], 11.3), s.mul(p[0], .9)), 1.)), .35))
    return s.sub(p[0], s.mul(a, w)), p[1], p[2]


@cached
def _skin(tint, haze, glint, y_far, y_near, lo, hi, refl, lamps, spark):
    s = Sh('skin')
    p = s.xyz(s.pos())
    x, y = p[0], p[1]
    t = s.smooth(s.ma('DIVIDE', s.sub(y_far, y), max(.01, y_far - y_near)), 0., 1.)
    rip = s.noise(s.vec(s.mul(x, .55), s.mul(y, 1.5)), 1., 3, .5, .6)
    fine = s.noise(s.vec(s.mul(x, 1.3), s.mul(y, 4.2)), 1., 3, .5)
    nrm = s.bump(s.add(rip, s.mul(fine, .25)), .7, .014)
    see = s.n('ShaderNodeBsdfTransparent', {'Color': s.mix(t, (1., 1., 1.), lin(tint))})
    g = s.sub(s.mul(rip, 1.), s.mul(s.absv(s.sub(fine, .5)), .5))
    line = s.mul(s.smooth(s.absv(s.sub(rip, .5)), .013, .003), s.smooth(fine, .50, .64))
    e, col = s.mul(s.mixf(t, lo, hi), s.add(.75, s.mul(rip, .5))), lin(haze)
    fog = s.n('ShaderNodeEmission', {'Color': col, 'Strength': e})
    ad = s.n('ShaderNodeAddShader')
    s.t.links.new(see.outputs[0], ad.inputs[0])
    s.t.links.new(fog.outputs[0], ad.inputs[1])
    last = ad.outputs[0]

    def plus(last, c, k):
        a, m = s.n('ShaderNodeAddShader'), s.n('ShaderNodeEmission', {'Color': lin(c), 'Strength': k})
        s.t.links.new(last, a.inputs[0])
        s.t.links.new(m.outputs[0], a.inputs[1])
        return a.outputs[0]
    if spark:
        last = plus(last, glint, s.mul(line, spark))
    for lx, ly, a, b, k, c in lamps:                             # the soft disc over a lamp, broken by the swell
        q = s.add(s.ma('POWER', s.absv(s.ma('DIVIDE', s.sub(s.add(x, s.mul(s.sub(rip, .5), a * .9)), lx), a)), 2.), s.ma('POWER', s.absv(s.ma('DIVIDE', s.sub(s.add(y, s.mul(s.sub(fine, .5), b * .8)), ly), b)), 2.))
        v = s.ma('POWER', 2.718, s.mul(q, -1.6))
        last = plus(last, c, s.mul(s.mul(v, s.add(.70, s.mul(line, 1.1))), k))
    gl, mx = s.n('ShaderNodeBsdfGlossy', {'Color': (1, 1, 1), 'Roughness': .06, 'Normal': nrm}), s.n('ShaderNodeMixShader')
    s.set(mx.inputs[0], refl)
    s.t.links.new(last, mx.inputs[1])
    s.t.links.new(gl.outputs[0], mx.inputs[2])
    s.t.links.new(mx.outputs[0], s.out.inputs[0])
    s.m.cycles.emission_sampling = 'NONE'
    return s.m


def skin(K, u0, u1, y0, y1, z=-.35, tint='#b4e6da', haze='#1c8478', glint='#c8fff0', lo=.01, hi=.07, refl=.10, spark=.5, lamps=(), live=True, name='water'):
    """the surface between the screen lines y0 (far) and y1 (near): one looks through it, greener and thicker the nearer it comes (the deeper one looks). refl = share of mirror.
    Keep `tint` pale: where less than half of the light comes through, Cycles takes the surface itself for the thing one sees, and the ink pen draws a line across the water there.
    lamps = ((u, y), or (u, y, half width, half height in units, strength, colour), ...): the soft disc of light over a lamp, at least 50 x 16 u"""
    ls = []
    for q in lamps:
        u, y, a, b, k, c = tuple(q) + (30, 9, .55, GOLD)[len(q) - 2:]
        ls.append((round(X(u), 4), round(D(y, z), 4), round(X(a), 4), round(b / 8.652, 4), k, c))
    g = G(name)
    g.quadz(X(u0), X(u1), D(y1, z), D(y0, z), z, _skin(tint, haze, glint, round(D(y0, z), 3), round(D(y1, z), 3), lo, hi, refl, tuple(ls), spark))
    o = _unseen(g.build())
    if live:
        a, b = max(0, u0), min(K.W, u1)
        K.add_life('water', rect=[round(a, 1), round(y0, 1), round(b - a, 1), round(y1 - y0, 1)], speed=6, tint='#a8f0e0', alpha=.16, mask=True)
    return o


def lamp(K, u, y, d, power=160, color='#d8f4c8', r=.15, arm=True, glass='#fff0c0', cam=3.4, shell=None):
    """a globe of milk glass on a bronze bracket that burns under water at depth d, on screen line y: the globe itself, and the light it sends up"""
    x, z = X(u), Z(y, d)
    g = G('drowned lamp %d' % round(u))
    br = metal('#8a7a4a', .4, .35, .5)
    g.ball(x, d, z, r, emit(glass, 6., cam), 16)
    g.lathe([(.05, -.05), (.10, -.02), (.11, .03), (.06, .05)], x, d, z - r, br, 14)
    if arm:
        g.tube([(x, d, z - r - .03), (x, d + .02, z - r - .12), (x, d + .16, z - r - .20), (x, d + .26, z - r - .12)], .022, br, 7)
        g.lathe([(.10, 0), (.09, -.03), (0, -.04)], x, d + .28, z - r - .10, br, 12, 'y')
    o = g.build()
    q = geo.light('POINT', (x, d - .05, z + r + .06), power, color, .12)
    q.visible_glossy = False
    return [o, q]


def sheet_net(K):
    """the net on a wall and the same wall under water"""
    g = G('wall')
    g.box(X(0), X(640), 1., 1.2, -3, 8, tiles('#5a8c80', .2, .1))
    g.build()
    net(K, (20, 620, 20, 120), 1., k=.6)
    skin(K, 0, 640, 200, 330, lamps=((300, 240),), live=False)
