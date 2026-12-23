"""Geometry: polygons are collected in a G and become one Blender object. Also text, pictures, lights, people.

Metres everywhere, except the helpers that start with `u` (ubox, uholes ...), which take screen units.
Name flags understood by the ink pass: 'noink' in the name = no outline (litter, dust, leaves); 'sharp' = not smoothed
by the paint filter (small lettering).
"""
import contextlib
import math
import os

import bpy
from mathutils import Matrix, Vector

from . import core
from .core import CACHE, CT, D, GAME, HERE, S, X, Z, lin
from .shade import flat, iron, picture

FONTS = os.path.join(HERE, 'fonts')
OFL = os.path.join(GAME, 'assets', 'fonts', 'ofl')
_n = [0]


def reset_ids():
    _n[0] = 0


def link(ob):
    """adds an object to the scene, gives it an ink id and records it for whoever is collecting"""
    _n[0] += 1
    nm = ob.name
    ob.pass_index = 0 if 'noink' in nm else (4096 + 4 * (_n[0] % 500) if 'sharp' in nm else 1 + _n[0] % 1900)
    if 'flat' in nm:                                # paint and paper: no shadow, and no dirt gathers under it
        ob.visible_shadow = False
    bpy.context.scene.collection.objects.link(ob)
    if core.K is not None and core.K.collect is not None:
        core.K.collect.append(ob)
    return ob


@contextlib.contextmanager
def grab():
    """with grab() as objs: ... every object and lamp made inside is listed in objs"""
    k = core.K
    old, k.collect = k.collect, []
    try:
        yield k.collect
    finally:
        new, k.collect = k.collect, old
        if old is not None:
            old.extend(new)


class G:
    def __init__(s, name='g'):
        s.name, s.v, s.f, s.mi, s.ms, s.sm = name, [], [], [], [], []

    def m(s, mat):
        if mat not in s.ms:
            s.ms.append(mat)
        return s.ms.index(mat)

    def face(s, idx, mat, smooth=False):
        s.f.append(tuple(idx))
        s.mi.append(s.m(mat))
        s.sm.append(smooth)

    # ---- flat shapes
    def poly(s, pts, mat, smooth=False):
        b = len(s.v)
        s.v += [tuple(p) for p in pts]
        s.face(range(b, b + len(pts)), mat, smooth)

    def quad(s, x0, x1, z0, z1, y, mat):
        """upright card facing the viewer"""
        s.poly([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], mat)

    def quadz(s, x0, x1, y0, y1, z, mat):
        """flat card on the ground"""
        s.poly([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mat)

    def box(s, x0, x1, y0, y1, z0, z1, mat, top=None, front=None, skip=''):
        """skip faces by letter: l r f(ront) k(back) b(ottom) t(op); top/front = other material for that face"""
        if x1 < x0: x0, x1 = x1, x0
        if y1 < y0: y0, y1 = y1, y0
        if z1 < z0: z0, z1 = z1, z0
        b = len(s.v)
        s.v += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        for k, q in (('b', (0, 3, 2, 1)), ('t', (4, 5, 6, 7)), ('f', (0, 1, 5, 4)), ('r', (1, 2, 6, 5)), ('k', (2, 3, 7, 6)), ('l', (3, 0, 4, 7))):
            if k not in skip:
                s.face([b + i for i in q], top if (k == 't' and top) else front if (k == 'f' and front) else mat)

    def ubox(s, u0, u1, y0, y1, d0, d1, mat, **k):
        """box from screen units: x u0..u1, screen lines y0 (top) and y1 (bottom) of its FRONT face, which stands d0 metres deep"""
        s.box(X(u0), X(u1), d0, d1, Z(max(y0, y1), d0), Z(min(y0, y1), d0), mat, **k)

    def rbox(s, cx, cy, z0, w, d, h, ang, mat, top=None):
        """box turned by ang radians around its own upright axis"""
        c, n = math.cos(ang), math.sin(ang)
        q = [(cx + a * c - b * n, cy + a * n + b * c) for a, b in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]
        b = len(s.v)
        s.v += [(x, y, z0) for x, y in q] + [(x, y, z0 + h) for x, y in q]
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            s.face([b + i for i in f], top if (f[0] == 4 and top) else mat)

    # ---- swept shapes
    def prism(s, prof, x0, x1, mat, smooth=False, caps=True):
        """profile [(y, z)], counter-clockwise seen from +x, pulled along x"""
        n, b = len(prof), len(s.v)
        s.v += [(x0, y, z) for y, z in prof] + [(x1, y, z) for y, z in prof]
        for i in range(n):
            j = (i + 1) % n
            s.face((b + i, b + j, b + n + j, b + n + i), mat, smooth)
        if caps:
            s.face([b + i for i in reversed(range(n))], mat)
            s.face([b + n + i for i in range(n)], mat)

    def slab(s, prof, y0, y1, mat, smooth=False):
        """outline [(x, z)] counter-clockwise seen from the front, pulled from y0 (front) to y1 (back)"""
        n, b = len(prof), len(s.v)
        s.v += [(x, y0, z) for x, z in prof] + [(x, y1, z) for x, z in prof]
        s.face([b + i for i in range(n)], mat)
        s.face([b + n + i for i in reversed(range(n))], mat)
        for i in range(n):
            j = (i + 1) % n
            s.face((b + j, b + i, b + n + i, b + n + j), mat, smooth)

    def tube(s, pts, r, mat, n=8, caps=True):
        """round pipe through points; r may be a list (one radius per point)"""
        pts, rings = [Vector(p) for p in pts], []
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)])
            d = d.normalized() if d.length else Vector((0, 0, 1))
            a = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))).normalized()
            c, rr = d.cross(a), (r[i] if isinstance(r, (list, tuple)) else r)
            rings.append(len(s.v))
            s.v += [tuple(p + (a * math.cos(t) + c * math.sin(t)) * rr) for t in (2 * math.pi * k / n for k in range(n))]
        for b0, b1 in zip(rings, rings[1:]):
            for k in range(n):
                k2 = (k + 1) % n
                s.face((b0 + k, b0 + k2, b1 + k2, b1 + k), mat, True)
        if caps and len(rings) > 1:
            s.face([rings[0] + k for k in reversed(range(n))], mat)
            s.face([rings[-1] + k for k in range(n)], mat)

    def rod(s, a, b, r, mat, n=8):
        s.tube([a, b], r, mat, n)

    def lathe(s, prof, cx, cy, z0, mat, n=20, axis='z', smooth=True):
        """profile [(radius, height)] turned around an upright axis, or around the axis into the screen (axis='y',
        height then runs along y: negative = towards the viewer), or along x (axis='x')"""
        rings = []
        for r, z in prof:
            rings.append(len(s.v))
            for k in range(n):
                t = 2 * math.pi * k / n
                a, b = r * math.cos(t), r * math.sin(t)
                s.v.append((cx + a, cy + b, z0 + z) if axis == 'z' else (cx + a, cy + z, z0 + b) if axis == 'y' else (cx + z, cy + a, z0 + b))
        for b0, b1 in zip(rings, rings[1:]):
            for k in range(n):
                k2 = (k + 1) % n
                q = (b0 + k, b0 + k2, b1 + k2, b1 + k)
                s.face(q if axis != 'y' else tuple(reversed(q)), mat, smooth)

    def ball(s, cx, cy, cz, r, mat, n=12, rz=None, ry=None):
        rz, ry, m = rz or r, ry or r, max(5, n // 2)
        b = len(s.v)
        for i in range(m + 1):
            p = math.pi * i / m
            s.v += [(cx + r * math.sin(p) * math.cos(t), cy + ry * math.sin(p) * math.sin(t), cz + rz * math.cos(p)) for t in (2 * math.pi * k / n for k in range(n))]
        for i in range(m):
            for k in range(n):
                k2 = (k + 1) % n
                s.face((b + i * n + k, b + (i + 1) * n + k, b + (i + 1) * n + k2, b + i * n + k2), mat, True)

    def ring(s, cx, cy, cz, r0, r1, y0, y1, mat, n=28, a0=0., a1=2 * math.pi):
        """flat ring or arc facing the viewer (arches, wheel rims): inner radius r0, outer r1"""
        full = abs(a1 - a0 - 2 * math.pi) < 1e-6
        for k in range(n):
            t0, t1 = a0 + (a1 - a0) * k / n, a0 + (a1 - a0) * (k + 1) / n
            p = [(cx + r * math.cos(t), cz + r * math.sin(t)) for r, t in ((r0, t0), (r1, t0), (r1, t1), (r0, t1))]
            s.poly([(x, y0, z) for x, z in p], mat)
            s.poly([(p[1][0], y0, p[1][1]), (p[1][0], y1, p[1][1]), (p[2][0], y1, p[2][1]), (p[2][0], y0, p[2][1])], mat, True)
            s.poly([(p[3][0], y0, p[3][1]), (p[3][0], y1, p[3][1]), (p[0][0], y1, p[0][1]), (p[0][0], y0, p[0][1])], mat, True)
        if not full:
            for t in (a0, a1):
                s.poly([(cx + r0 * math.cos(t), y0, cz + r0 * math.sin(t)), (cx + r1 * math.cos(t), y0, cz + r1 * math.sin(t)),
                        (cx + r1 * math.cos(t), y1, cz + r1 * math.sin(t)), (cx + r0 * math.cos(t), y1, cz + r0 * math.sin(t))], mat)

    def sheet(s, fn, nu, nv, mat, smooth=True):
        """curved cloth or skin: fn(u, v) -> (x, y, z) with u, v in 0..1"""
        b = len(s.v)
        s.v += [tuple(fn(i / nu, j / nv)) for j in range(nv + 1) for i in range(nu + 1)]
        for j in range(nv):
            for i in range(nu):
                q = b + j * (nu + 1) + i
                s.face((q, q + 1, q + nu + 2, q + nu + 1), mat, smooth)

    # ---- walls
    def holes(s, x0, x1, z0, z1, hs, y0, y1, mat):
        """wall slab with rectangular openings [(x0, x1, z0, z1)] in metres"""
        cl = lambda v, a, b: min(max(v, a), b)
        xs = sorted({x0, x1, *[cl(h[0], x0, x1) for h in hs], *[cl(h[1], x0, x1) for h in hs]})
        zs = sorted({z0, z1, *[cl(h[2], z0, z1) for h in hs], *[cl(h[3], z0, z1) for h in hs]})
        for a, b in zip(xs, xs[1:]):
            run = None
            for c, d in zip(zs, zs[1:]):
                if any(h[0] < (a + b) / 2 < h[1] and h[2] < (c + d) / 2 < h[3] for h in hs):
                    if run:
                        s.box(a, b, y0, y1, run[0], run[1], mat)
                        run = None
                else:
                    run = (run[0], d) if run else (c, d)
            if run:
                s.box(a, b, y0, y1, run[0], run[1], mat)

    # ---- small common parts
    def wire(s, a, b, sag=.3, r=.012, mat=None, n=14):
        a, b = Vector(a), Vector(b)
        s.tube([tuple(a.lerp(b, i / n) - Vector((0, 0, sag * 4 * (i / n) * (1 - i / n)))) for i in range(n + 1)], r, mat or flat('#1c1a20', .8), 5, False)

    def leaves(s, cx, cy, z, r, h, mat, n=30, size=.07):
        """loose clump of leaf blades around (cx, cy), z..z+h"""
        R = core.K.rng
        for _ in range(n):
            a, q, t = R.uniform(0, 6.283), r * math.sqrt(R.random()), R.random()
            x, y, zz = cx + q * math.cos(a), cy + q * math.sin(a) * .7, z + h * t
            dx, dz, w = size * R.uniform(-1, 1), size * R.uniform(.4, 1.5), size * .35
            s.poly([(x - w, y, zz), (x + dx * .5 - w * .2, y - .02, zz + dz * .6), (x + dx, y - .01, zz + dz), (x + w, y, zz + dz * .15)], mat)

    # ---- finish
    def shift(s, dx=0., dy=0., dz=0., start=0):
        """moves everything added since index `start` (len(g.v) taken earlier)"""
        s.v[start:] = [(x + dx, y + dy, z + dz) for x, y, z in s.v[start:]]

    def turn(s, ang, cx, cy, start=0):
        """turns everything added since `start` around the upright axis through (cx, cy)"""
        c, n = math.cos(ang), math.sin(ang)
        s.v[start:] = [(cx + (x - cx) * c - (y - cy) * n, cy + (x - cx) * n + (y - cy) * c, z) for x, y, z in s.v[start:]]

    def mesh(s):
        me = bpy.data.meshes.new(s.name)
        me.from_pydata(s.v, [], s.f)
        for m in s.ms:
            me.materials.append(m)
        me.polygons.foreach_set('material_index', s.mi)
        me.polygons.foreach_set('use_smooth', s.sm)
        me.update()
        return me

    def build(s, at=None):
        """makes the object. at = [(x, y, z)] or [(x, y, z, turn, scale)] places copies that share one mesh"""
        if not s.f:
            return None
        me = s.mesh()
        if at is None:
            return link(bpy.data.objects.new(s.name, me))
        out = []
        for p in at:
            ob = bpy.data.objects.new(s.name, me)
            ob.location = p[:3]
            if len(p) > 3:
                ob.rotation_euler = (0, 0, p[3])
            if len(p) > 4:
                ob.scale = (p[4],) * 3
            out.append(link(ob))
        return out


# ---------------------------------------------------------------------------------------------- pictures and letters
def card(path, x, z, w, h, y=-.012, rough=.75, glow=0., fade=0., rot=0., tint=None, flip=False, name='card'):
    """picture on an upright card; x, z = centre in metres, y = depth (negative = in front of the wall)"""
    me = bpy.data.meshes.new(name)
    c, n = math.cos(rot), math.sin(rot)
    q = [(a * c - b * n, a * n + b * c) for a, b in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
    me.from_pydata([(x + a, y, z + b) for a, b in q], [], [(0, 1, 2, 3)])
    _uv(me, flip)
    me.materials.append(picture(path, rough, glow, fade, tint))
    return link(bpy.data.objects.new(name if name.startswith('person') or 'solid' in name else name + ' flat', me))


def floor_card(path, x, y, w, d, z=.004, rough=.8, glow=0., fade=0., rot=0., tint=None, skew=0., name='floor noink flat'):
    """picture lying on the ground; x, y = centre in metres"""
    me = bpy.data.meshes.new(name)
    c, n = math.cos(rot), math.sin(rot)
    q = [(a + b * skew, b) for a, b in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]
    me.from_pydata([(x + a * c - b * n, y + a * n + b * c, z) for a, b in q], [], [(0, 1, 2, 3)])
    _uv(me, False)
    me.materials.append(picture(path, rough, glow, fade, tint))
    return link(bpy.data.objects.new(name, me))


def _uv(me, flip):
    uv = me.uv_layers.new(name='UVMap')
    for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = (1 - q[0], q[1]) if flip else q


def font_path(name):
    for d in (FONTS, OFL):
        if os.path.exists(os.path.join(d, name)):
            return os.path.join(d, name)
    raise FileNotFoundError(name)


def text(t, x, z, h, mat, font='Bungee-Regular.ttf', y=-.05, ext=.02, bev=.004, neon=0., align='CENTER', width=None, squash=1., name='text', rot=0.):
    """raised letters. x = centre (or left/right edge with align), z = middle height, h = letter height in metres.
    width = fit to that many metres. neon > 0 draws glass tubes of that radius along the outlines."""
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body, cu.font = t, bpy.data.fonts.load(font_path(font), check_existing=True)
    cu.align_x, cu.align_y, cu.size = align, 'CENTER', h * 1.38
    if neon:
        cu.fill_mode, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = 'NONE', neon, 2, 6
    else:
        cu.extrude, cu.bevel_depth, cu.bevel_resolution = ext, bev, 1
    ob = bpy.data.objects.new(name, cu)
    ob.data.materials.append(mat)
    link(ob)
    ob.rotation_euler = (math.pi / 2, rot, 0)
    ob.location = (x, y, z)
    bpy.context.view_layer.update()
    k = width / max(ob.dimensions.x, 1e-3) if width else 1.
    ob.scale = (k, squash * k, 1)
    return ob


# ---------------------------------------------------------------------------------------------- people from the game
def person(cid, x, y, z=0., anim='idle', i=0, flip=False, glow=.45, tint=None, k=1., dress=0, pose=None):
    """a game character standing in the set at (x, y) metres; z lowers (seated) or lifts. glow keeps the face readable.
    Crowds: only towna, townb, townc, townd (everybody else has a part in the story); dress = 1, 2, 3.. gives them other clothes.
    pose = dict(expr='laugh', hn=(x, y) ..): photographs only, changes the drawing of this one picture"""
    from .sprites import changed, redress, sharp
    im, ox, oy, den = sharp(cid, anim, i, pose)
    p = os.path.join(CACHE, f'p_{cid}_{anim}_{i}{changed(pose)}{"_d%d" % dress if dress else ""}{"_s%g" % den if den != 2 else ""}.png')
    if not os.path.exists(p) or den != 2:
        if dress:
            im = redress(im, dress)
        im.save(f'{p}.{os.getpid()}', 'PNG')
        os.replace(f'{p}.{os.getpid()}', p)
    u = k / (den * S)                                # texel of the figure -> metres across
    w, h = im.width * u, im.height * u / CT
    dx = (im.width / 2 - ox) * u * (-1 if flip else 1)
    return card(p, x + dx, z + (oy - im.height / 2) * u / CT, w, h, y=y, glow=glow, flip=flip, rough=.9, tint=tint, name='person ' + cid)


def living(name, cid, x, y, z=0., anim='talk', n=4, fps=4., clip=None, mode='loop', wait=None, start=0, gate=None, **kw):
    """like person(), but it moves in the game: n frames of an animation, painted as small patches over the base.
    clip = (u0, u1, y0, y1) limits the patch to a window; wait = [a, b] seconds of rest between runs.
    gate = dict(requires=.., unless=..): this person is only there under that condition"""
    from .sprites import count
    n = min(n, count(cid, anim))
    obs = [person(cid, x, y, z, anim, (start + i) % count(cid, anim), **kw) for i in range(n)]

    def pose(i):
        for j, o in enumerate(obs):
            o.hide_render = j != i
    pose(0)
    b = bounds(obs, 1.)
    if clip:
        b = (max(b[0], clip[0]), min(b[1], clip[1]), max(b[2], clip[2]), min(b[3], clip[3]))
    more = dict(mode=mode)
    if wait:
        more['wait'] = wait
    core.K.anim(name, b, n, fps, pose, extra=bool(gate), **more, **(gate or {}))
    return obs


# ---------------------------------------------------------------------------------------------- lamps
def light(kind, loc, power, color, size=.1, rot=None, size_y=None, spot=None, group=None):
    """kind POINT, SPOT, AREA or SUN; power in watts (shop ceiling panel 150 to 260, bulb 40 to 90)"""
    l = bpy.data.lights.new(kind, kind)
    l.energy, l.color = power, lin(color)
    if kind == 'AREA':
        l.size = size
        if size_y:
            l.shape, l.size_y = 'RECTANGLE', size_y
    elif kind == 'SUN':
        l.angle = size
    else:
        l.shadow_soft_size = size
    if spot:
        l.spot_size, l.spot_blend = math.radians(spot), .7
    o = bpy.data.objects.new(kind, l)
    o.location = loc
    if rot:
        o.rotation_euler = rot
    bpy.context.scene.collection.objects.link(o)
    if kind == 'AREA':
        o.visible_camera = o.visible_glossy = False
    if group:
        o.lightgroup = core.lightgroup(group)
    if core.K is not None and core.K.collect is not None:
        core.K.collect.append(o)
    return o


def aim(o, target):
    d = Vector(target) - o.location
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return o


def sun(direction, power, color, angle=2.5):
    o = light('SUN', (0, 0, 20), power, color, math.radians(angle))
    o.rotation_euler = Vector(direction).normalized().to_track_quat('-Z', 'Y').to_euler()
    return o


def world(top, horizon, bottom, strength=1.):
    """sky light: colours seen straight up, at the horizon, and from below (street bounce)"""
    w = bpy.data.worlds.new('w')
    bpy.context.scene.world = w
    w.use_nodes = True
    t = w.node_tree
    t.nodes.clear()
    co, sp = t.nodes.new('ShaderNodeTexCoord'), t.nodes.new('ShaderNodeSeparateXYZ')
    t.links.new(co.outputs['Generated'], sp.inputs[0])
    r, mr = t.nodes.new('ShaderNodeValToRGB'), t.nodes.new('ShaderNodeMapRange')
    mr.inputs[1].default_value, mr.inputs[2].default_value = -1, 1
    t.links.new(sp.outputs[2], mr.inputs[0])
    t.links.new(mr.outputs[0], r.inputs[0])
    e = r.color_ramp.elements
    e[0].position, e[0].color = .42, (*lin(bottom), 1)
    e[1].position, e[1].color = .95, (*lin(top), 1)
    e.new(.52).color = (*lin(horizon), 1)
    b, o = t.nodes.new('ShaderNodeBackground'), t.nodes.new('ShaderNodeOutputWorld')
    b.inputs[1].default_value = strength
    t.links.new(r.outputs[0], b.inputs[0])
    t.links.new(b.outputs[0], o.inputs[0])


# ---------------------------------------------------------------------------------------------- visibility for sprite passes
def shadow_only(objs):
    """still casts shadows and shows in puddles, but the camera does not see it"""
    for o in objs:
        o.visible_camera = False


def only(objs):
    """hides everything else from the camera (its light and shadows stay); returns a function that undoes it. Lamps made for these
    objects alone burn only now: a moving part or a foreground piece can bring its own light, as it does in the previews"""
    keep, saved = set(objs), []
    for o in bpy.context.scene.objects:
        if o.type == 'CAMERA' or o.type == 'LIGHT' and o not in keep:
            continue
        saved.append((o, o.visible_camera, o.hide_render))
        o.visible_camera = o in keep and not (o.type == 'LIGHT' and o.data.type == 'AREA')      # the pane of an area lamp in front of a machine would be a white rectangle
        if o in keep:
            o.hide_render = False

    def undo():
        for o, v, h in saved:
            o.visible_camera, o.hide_render = v, h
    return undo


def only_prop(K, i):
    """only() for the prop number i. Another state of the same thing at the same place (the booth with the guard and without him) is
    then not there at all: two walls in one plane take each other's light away, and both are black"""
    q = K.props[i]
    twins = [o for j, r in K.props.items() if j != i and abs(r['x'] - q['x']) < 8 and abs(r['y'] - q['y']) < 4 for o in r['objects'] if not o.hide_render]
    undo = only(q['objects'])
    for o in twins:
        o.hide_render = True

    def back():
        undo()
        for o in twins:
            o.hide_render = False
    return back


def bounds(objs, pad=1.):
    """screen rectangle (x0, x1, y0, y1) in units that the objects cover"""
    import numpy as np
    bpy.context.view_layer.update()
    lo, hi = [1e9, 1e9], [-1e9, -1e9]
    for o in objs:
        if o.type == 'LIGHT':
            continue
        m = np.array(o.matrix_world)
        if o.type == 'MESH' and len(o.data.vertices):
            v = np.empty(len(o.data.vertices) * 3, np.float32)
            o.data.vertices.foreach_get('co', v)
            v = v.reshape(-1, 3)
        else:
            v = np.array([tuple(c) for c in o.bound_box])
        w = v @ m[:3, :3].T + m[:3, 3]
        sx, sy = w[:, 0] * S, core.P.foot - S * (w[:, 2] * CT + w[:, 1] * core.ST)
        lo = [min(lo[0], sx.min()), min(lo[1], sy.min())]
        hi = [max(hi[0], sx.max()), max(hi[1], sy.max())]
    return lo[0] - pad, hi[0] + pad, lo[1] - pad, hi[1] + pad


def show_props(K, seen):
    """seen=True: preview with everything in place. False: base picture, where props are separate sprites:
    fixed ones leave only their shadow, breakable and liftable ones, and those that stand somewhere else in this state (AWAY), are not there at all"""
    for q in K.props.values():
        for o in q['objects']:
            if o.type == 'LIGHT':
                o.hide_render = False
            else:
                o.visible_camera = seen and not q.get('away')
                o.hide_render = bool(q.get('away')) or (not seen) and bool(q.get('shared'))


def switch(objs):
    """(off, on) functions that put out and relight every lamp and glowing material among objs"""
    from .shade import flat as _flat
    lamps = [o for o in objs if o.type == 'LIGHT']
    slots = [(o, i, o.data.materials[i]) for o in objs if o.type != 'LIGHT' and hasattr(o.data, 'materials')
             for i in range(len(o.data.materials)) if o.data.materials[i] and 'glow' in o.data.materials[i]]

    def off():
        for o in lamps:
            o.hide_render = True
        for o, i, m in slots:
            o.data.materials[i] = _flat(core.hexmix(m['glow'], '#3a3440', .72), .4)

    def on():
        for o in lamps:
            o.hide_render = False
        for o, i, m in slots:
            o.data.materials[i] = m
    return off, on
