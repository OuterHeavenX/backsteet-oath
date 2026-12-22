"""Procedural materials. Every function returns a Blender material and is cached by its arguments.

Colours are sRGB hex strings. `grime` 0..1 = dirt at the wall base, rain streaks and corners; `wear` = chipped edges.
Textures are in metres and mapped by face direction, so they never stretch.
"""
import functools

import bpy

from .core import lin

_cache = {}


def reset_cache():
    _cache.clear()
    _img.clear()
    Sh.idx = 0


def cached(f):
    @functools.wraps(f)
    def g(*a, **k):
        key = (f.__name__, a, tuple(sorted(k.items())))
        if key not in _cache:
            _cache[key] = f(*a, **k)
        return _cache[key]
    return g


class Sh:
    """tiny node-graph helper: every method returns an output socket (or takes plain numbers and colours)"""
    idx = 0

    def __init__(s, name):
        s.m = bpy.data.materials.new(name)
        s.m.use_nodes = True
        Sh.idx += 1
        s.m.pass_index = Sh.idx
        s.t = s.m.node_tree
        s.t.nodes.clear()
        s.out = s.n('ShaderNodeOutputMaterial')
        s._uv = s._pos = None

    def n(s, ty, inp=None, **pr):
        nd = s.t.nodes.new(ty)
        for k, v in pr.items():
            setattr(nd, k, v)
        for k, v in (inp or {}).items():
            s.set(nd.inputs[k], v)
        return nd

    def set(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket):
            s.t.links.new(v, sock)
            return
        if sock.type == 'RGBA':
            v = (v, v, v, 1) if isinstance(v, (int, float)) else ((*v, 1) if len(v) == 3 else v)
        sock.default_value = v

    # ---- maths
    def ma(s, op, a, b=0.0, c=0.0, clamp=False):
        nd = s.n('ShaderNodeMath', operation=op, use_clamp=clamp)
        s.set(nd.inputs[0], a)
        s.set(nd.inputs[1], b)
        if len(nd.inputs) > 2:
            s.set(nd.inputs[2], c)
        return nd.outputs[0]

    def mul(s, a, b): return s.ma('MULTIPLY', a, b)
    def add(s, a, b): return s.ma('ADD', a, b)
    def sub(s, a, b): return s.ma('SUBTRACT', a, b)
    def inv(s, a): return s.ma('SUBTRACT', 1., a)
    def mx(s, a, b): return s.ma('MAXIMUM', a, b)
    def mn(s, a, b): return s.ma('MINIMUM', a, b)
    def fract(s, a): return s.ma('FRACT', a)
    def floor(s, a): return s.ma('FLOOR', a)
    def gt(s, a, b): return s.ma('GREATER_THAN', a, b)
    def lt(s, a, b): return s.ma('LESS_THAN', a, b)
    def absv(s, a): return s.ma('ABSOLUTE', a)

    def smooth(s, v, a, b, lo=0., hi=1.):
        nd = s.n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP')
        for i, x in enumerate((v, a, b, lo, hi)):
            s.set(nd.inputs[i], x)
        return nd.outputs[0]

    def mix(s, f, a, b, mode='MIX'):
        nd = s.n('ShaderNodeMix', data_type='RGBA', blend_type=mode)
        s.set(nd.inputs[0], f)
        s.set(nd.inputs[6], a)
        s.set(nd.inputs[7], b)
        return nd.outputs[2]

    def mixf(s, f, a, b):
        nd = s.n('ShaderNodeMix', data_type='FLOAT')
        s.set(nd.inputs[0], f)
        s.set(nd.inputs[2], a)
        s.set(nd.inputs[3], b)
        return nd.outputs[0]

    def times(s, col, k):
        """colour times a number or grey"""
        return s.mix(1., col, k if not isinstance(k, (int, float)) else (k, k, k), 'MULTIPLY')

    # ---- coordinates
    def geo(s):
        if s._pos is None:
            s._pos = s.n('ShaderNodeNewGeometry')
        return s._pos

    def pos(s): return s.geo().outputs['Position']
    def island(s): return s.geo().outputs['Random Per Island']

    def xyz(s, v):
        nd = s.n('ShaderNodeSeparateXYZ')
        s.set(nd.inputs[0], v)
        return nd.outputs

    def vec(s, x, y, z=0.):
        nd = s.n('ShaderNodeCombineXYZ')
        for i, v in enumerate((x, y, z)):
            s.set(nd.inputs[i], v)
        return nd.outputs[0]

    def vm(s, op, a, b):
        nd = s.n('ShaderNodeVectorMath', operation=op)
        s.set(nd.inputs[0], a)
        s.set(nd.inputs[3 if op == 'SCALE' else 1], b)
        return nd.outputs[1 if op in ('LENGTH', 'DISTANCE', 'DOT_PRODUCT') else 0]

    def uv(s):
        """2D coordinates in metres on any axis-aligned face (x or y along, z up; floors use x, y)"""
        if s._uv is None:
            p, nn = s.xyz(s.pos()), s.xyz(s.geo().outputs['True Normal'])
            ax, az = s.gt(s.absv(nn[0]), .7), s.gt(s.absv(nn[2]), .7)
            s._uv = s.vec(s.mixf(ax, p[0], p[1]), s.mixf(az, p[2], p[1]), 0.0)
        return s._uv

    # ---- patterns
    def noise(s, v, scale, det=4., rough=.55, dist=0., col=False):
        nd = s.n('ShaderNodeTexNoise', {'Vector': v, 'Scale': scale, 'Detail': det, 'Roughness': rough, 'Distortion': dist})
        return nd.outputs[1 if col else 0]

    def voronoi(s, v, scale, feature='F1', distance='EUCLIDEAN', out=0):
        kw = {} if feature == 'DISTANCE_TO_EDGE' else dict(distance=distance)
        return s.n('ShaderNodeTexVoronoi', {'Vector': v, 'Scale': scale}, feature=feature, **kw).outputs[out]

    def bricks(s, v, w, h, mortar=.011, offset=.5, smooth=.25):
        """(random value per brick, joint mask)"""
        nd = s.n('ShaderNodeTexBrick', {'Vector': v, 'Color1': 0., 'Color2': 1., 'Mortar': .5, 'Scale': 1., 'Mortar Size': mortar,
                                        'Mortar Smooth': smooth, 'Bias': 0., 'Brick Width': w, 'Row Height': h}, offset=offset)
        return s.xyz(nd.outputs[0])[0], nd.outputs[1]

    def warp(s, v, scale, amt, det=3.):
        return s.vm('ADD', v, s.vm('SCALE', s.vm('SUBTRACT', s.noise(v, scale, det, col=True), (.5, .5, .5)), amt))

    def ao(s, dist=.35, samples=2):
        return s.n('ShaderNodeAmbientOcclusion', {'Distance': dist}, samples=samples).outputs[1]

    def edge(s, r=.02, samples=2):
        """(1 on sharp edges, bevelled normal)"""
        b = s.n('ShaderNodeBevel', {'Radius': r}, samples=samples)
        d = s.vm('DOT_PRODUCT', b.outputs[0], s.geo().outputs['Normal'])
        return s.smooth(d, .995, .90), b.outputs[0]

    # ---- finishing
    def hue(s, col, amt=.10, scale=.9):
        """slow drift of hue and value, the way a painter never mixes the same colour twice"""
        return s.mix(amt, col, s.noise(s.uv(), scale, 3, .5, col=True), 'OVERLAY') if amt else col

    def grime(s, col, amt=.6, dirt='#1c1420', streak=.5, ground=.8, ao=.8, gz=0.0):
        if not amt:
            return col
        p, u = s.xyz(s.pos()), s.xyz(s.uv())
        g = s.mul(s.smooth(p[2], gz + 1.1, gz), s.smooth(s.noise(s.uv(), 1.7, 5, .6), .25, .7))
        st = s.smooth(s.noise(s.vec(s.mul(u[0], 7.), s.mul(u[1], .35)), 1.0, 5, .6), .52, .78)
        a = s.mul(s.inv(s.ao(.3)), ao)
        m = s.mx(s.mx(s.mul(g, ground), s.mul(st, streak)), a)
        return s.mix(s.ma('MULTIPLY', m, amt, clamp=True), col, lin(dirt))

    def bump(s, h, strength=.5, dist=.02, normal=None):
        nd = s.n('ShaderNodeBump', {'Strength': strength, 'Distance': dist, 'Height': h})
        if normal is not None:
            s.set(nd.inputs['Normal'], normal)
        return nd.outputs[0]

    def pbr(s, col, rough=.8, metal=0., normal=None, emit=None, estr=0., spec=.4, coat=0., alpha=None):
        nd = s.n('ShaderNodeBsdfPrincipled', {'Base Color': col, 'Roughness': rough, 'Metallic': metal, 'Specular IOR Level': spec})
        if normal is not None:
            s.set(nd.inputs['Normal'], normal)
        if emit is not None:
            s.set(nd.inputs['Emission Color'], emit)
            s.set(nd.inputs['Emission Strength'], estr)
            s.m.cycles.emission_sampling = 'NONE'
        if coat:
            s.set(nd.inputs['Coat Weight'], coat)
        if alpha is not None:
            s.set(nd.inputs['Alpha'], alpha)
        s.t.links.new(nd.outputs[0], s.out.inputs[0])
        return s.m


def _v(c, k):
    return [min(1., x * k) for x in c]


# ================================================================================================= walls
@cached
def brick(a='#a04a38', b='#7e3530', mortar='#8d7a72', w=.34, h=.118, grime=.75, bump=.7, tone=.25, whitewash=0., soot=0., paint=None):
    """a, b brick colours; whitewash 0..1 flaking white; paint = old coat of that colour, peeling; soot darkens upwards"""
    s = Sh('brick')
    uv = s.uv()
    v = s.warp(uv, 9., .018, 2)
    r, joint = s.bricks(v, w, h)
    col = s.mix(joint, s.mix(r, lin(a), lin(b)), lin(mortar))
    col = s.mix(s.mul(s.smooth(r, .90, .97), .65), col, lin('#3c2028'))
    col = s.mix(s.mul(s.smooth(r, .09, .03), .45), col, lin('#d08a62'))
    big = s.noise(uv, .5, 4, .6)
    col = s.mix(s.smooth(big, .3, .7), s.times(col, 1 - tone), s.times(col, 1 + tone * .6))
    fine = s.noise(uv, 26., 4, .7)
    col = s.mix(.35, col, s.times(col, s.mix(fine, (.55,) * 3, (1.45,) * 3)))
    if whitewash:
        m = s.smooth(s.noise(uv, 2.2, 6, .65), .58 - whitewash * .35, .62 - whitewash * .3)
        col = s.mix(s.mul(m, .85), col, lin('#cfc4b4'))
    if paint:
        m = s.smooth(s.add(s.noise(uv, 1.6, 7, .68), s.mul(s.inv(joint), .05)), .40, .43)
        col = s.mix(s.mul(m, .92), col, s.times(lin(paint), s.mix(fine, (.8,) * 3, (1.2,) * 3)))
    if soot:
        col = s.mix(s.mul(s.smooth(s.add(s.xyz(s.pos())[2], s.mul(big, 2.)), 3., 9.), soot), col, lin('#2a2028'))
    col = s.grime(s.hue(col), grime)
    return s.pbr(col, .88, normal=s.bump(s.add(s.inv(joint), s.mul(fine, .35)), bump, .018))


@cached
def stone(c='#c9bba6', rough=.85, grime=.8, speck=.25, edgewear=True, bump=.25, blocks=None):
    """cut stone, cast concrete trim, plaster. blocks=(w, h) draws joints"""
    s = Sh('stone')
    uv, base = s.uv(), lin(c)
    n, f = s.noise(uv, 3., 6, .65), s.noise(uv, 40., 3, .7)
    col = s.mix(n, _v(base, .72), _v(base, 1.18))
    col = s.mix(speck, col, s.times(col, s.mix(f, (.5,) * 3, (1.5,) * 3)))
    h = s.add(s.mul(n, .6), s.mul(f, .4))
    if blocks:
        r, joint = s.bricks(uv, blocks[0], blocks[1], .012)
        col = s.mix(.35, col, s.times(col, s.mix(r, (.7,) * 3, (1.25,) * 3)))
        col = s.mix(s.mul(joint, .7), col, lin('#2a2028'))
        h = s.sub(h, s.mul(joint, 1.5))
    col = s.grime(s.hue(col), grime)
    nrm = None
    if edgewear:
        e, nrm = s.edge(.018)
        col = s.mix(s.mul(e, .45), col, _v(base, 1.6))
    return s.pbr(col, rough, normal=s.bump(h, bump, .012, nrm))


@cached
def stucco(c='#d8b088', grime=.7, crack=.6, patch='#a08070', wear=.35):
    """rendered wall with cracks and places where the coat has come off (patch colour below)"""
    s = Sh('stucco')
    uv, base = s.uv(), lin(c)
    n, f = s.noise(uv, .8, 5, .6), s.noise(uv, 30., 4, .7)
    col = s.mix(n, _v(base, .8), _v(base, 1.12))
    col = s.mix(.2, col, s.times(col, s.mix(f, (.6,) * 3, (1.4,) * 3)))
    ck = s.voronoi(s.warp(uv, 2.5, .5, 4), .55, 'DISTANCE_TO_EDGE')
    k = s.mul(s.smooth(ck, .012, .003), s.smooth(s.noise(uv, .7, 2), .48, .6))
    m = s.smooth(s.noise(uv, .9, 7, .66), .70 - wear * .25, .72 - wear * .25)
    col = s.mix(m, col, s.times(lin(patch), s.mix(f, (.6,) * 3, (1.3,) * 3)))
    col = s.mix(s.mul(k, crack), col, lin('#2a2028'))
    return s.pbr(s.grime(s.hue(col), grime), .9, normal=s.bump(s.sub(s.sub(s.mul(f, .3), m), k), .4, .012))


@cached
def concrete(c='#8d8a8c', grime=.8, forms=2.4, bump=.3, wet=0.):
    """poured concrete with form lines and tie holes"""
    s = Sh('concrete')
    uv, base = s.uv(), lin(c)
    n, f = s.noise(uv, 1.3, 6, .65), s.noise(uv, 45., 3, .7)
    col = s.mix(n, _v(base, .74), _v(base, 1.14))
    col = s.mix(.25, col, s.times(col, s.mix(f, (.55,) * 3, (1.45,) * 3)))
    h = s.mul(f, .3)
    if forms:
        r, j = s.bricks(uv, forms, forms * .5, .012, 0.)
        u = s.xyz(uv)
        dx, dz = s.sub(s.fract(s.ma('DIVIDE', u[0], forms / 2)), .5), s.sub(s.fract(s.ma('DIVIDE', u[1], forms / 2)), .5)
        hole = s.lt(s.add(s.mul(dx, dx), s.mul(dz, dz)), .0011)
        col = s.mix(.3, col, s.times(col, s.mix(r, (.8,) * 3, (1.15,) * 3)))
        col = s.mix(s.mul(s.mx(j, hole), .6), col, lin('#241c26'))
        h = s.sub(h, s.mx(j, hole))
    rough = .9
    if wet:
        w = s.smooth(s.noise(uv, .5, 4, .6), .62 - wet * .3, .70 - wet * .3)
        rough = s.mixf(w, .9, .25)
        col = s.mix(w, col, s.times(col, .6))
    return s.pbr(s.grime(s.hue(col), grime, streak=.7), rough, normal=s.bump(h, bump, .012))


# ================================================================================================= wood, metal, cloth
@cached
def paint(c='#c23a30', rough=.45, wear=.35, grime=.55, under='#6b5a50', metal=0., bump=.12, coat=0.):
    """painted wood or metal, chipped on the edges down to `under`"""
    s = Sh('paint')
    uv, base = s.uv(), lin(c)
    n, f = s.noise(uv, 2.2, 5, .6), s.noise(uv, 22., 4, .7)
    col = s.mix(n, _v(base, .82), _v(base, 1.12))
    e, nrm = s.edge(.014)
    if wear:
        chip = s.smooth(s.add(s.mul(e, .42), s.mul(f, .75)), .82 - wear * .3, .86 - wear * .3)
        col = s.mix(chip, col, lin(under))
    col = s.mix(s.mul(e, .22), col, [min(1, x * 1.7 + .03) for x in base])
    col = s.grime(s.hue(col, .06), grime, streak=.35, ground=.5)
    return s.pbr(col, rough, metal, normal=s.bump(f, bump, .006, nrm), coat=coat)


@cached
def wood(c='#7a5236', dark=.55, rough=.6, grime=.5, grain=1., along='x', tone=.35):
    """bare or varnished boards: every separate board gets its own tone; along = grain direction x, y or z"""
    s = Sh('wood')
    p, base = s.xyz(s.pos()), lin(c)
    q = {'x': (p[0], p[1], p[2]), 'y': (p[1], p[0], p[2]), 'z': (p[2], p[0], p[1])}[along]
    r = s.island()
    v = s.vec(s.mul(q[0], 1.4), s.mul(q[1], 22.), s.add(s.mul(q[2], 22.), s.mul(r, 40.)))
    g = s.noise(v, 1., 5, .6, .6)
    col = s.mix(s.smooth(g, .3, .7), _v(base, dark), _v(base, 1.15))
    col = s.mix(tone, col, s.times(col, s.mix(r, (.45,) * 3, (1.55,) * 3)))
    e, nrm = s.edge(.012)
    col = s.mix(s.mul(e, .35), col, _v(base, 1.7))
    return s.pbr(s.grime(s.hue(col, .08), grime, streak=.3), rough, normal=s.bump(g, .25 * grain, .008, nrm))


@cached
def metal(c='#8c9098', rough=.35, rust=.25, grime=.4, m=1., brushed=False):
    s = Sh('metal')
    uv, base = s.uv(), lin(c)
    n, f = s.noise(uv, 5., 5, .65), s.noise(uv, 30., 3, .7)
    e, nrm = s.edge(.012)
    col = s.mix(n, _v(base, .75), _v(base, 1.15))
    r = s.smooth(s.add(n, s.mul(f, .3)), .78 - rust * .25, .92 - rust * .25) if rust else 0.
    if rust:
        col = s.mix(r, col, lin('#7a3f22'))
    col = s.mix(s.mul(e, .3), col, [min(1, x * 1.6 + .05) for x in base])
    rg = s.mixf(r, rough, .9) if rust else rough
    if brushed:
        u = s.xyz(uv)
        rg = s.add(rg, s.mul(s.sub(s.noise(s.vec(s.mul(u[0], 90.), s.mul(u[1], 2.)), 1., 2), .5), .25))
    return s.pbr(s.grime(col, grime, streak=.4), rg, s.mixf(r, m, 0.) if rust else m, normal=nrm)


def chrome(): return metal('#c4c8d0', .16, 0., .2)
def steel(): return metal('#7c808a', .4, .3, .5)
def iron(): return metal('#33303a', .5, .35, .4, .6)
def galv(): return metal('#9aa0a4', .45, .15, .55)
def brass(): return metal('#d8a850', .24, 0., .35)
def copper(): return metal('#c0764a', .3, 0., .4)


@cached
def corrugated(c='#8a9098', pitch=.076, rust=.4, grime=.7, axis='x', rough=.55):
    """corrugated sheet by bump: ribs run vertically (axis='x') or along x (axis='z')"""
    s = Sh('corrugated')
    u = s.xyz(s.uv())
    t = s.ma('DIVIDE', u[0] if axis == 'x' else u[1], pitch)
    h = s.add(s.mul(s.ma('SINE', s.mul(t, 6.28318)), .5), .5)
    base, n, f = lin(c), s.noise(s.uv(), 1.8, 6, .66), s.noise(s.uv(), 24., 3, .7)
    col = s.mix(n, _v(base, .75), _v(base, 1.12))
    col = s.mix(s.mul(s.inv(h), .45), col, s.times(col, .45))
    r = s.smooth(s.add(n, s.mul(f, .25)), .80 - rust * .25, .90 - rust * .25)
    col = s.mix(r, col, s.mix(f, lin('#5a2c1c'), lin('#9a5228')))
    return s.pbr(s.grime(col, grime, streak=.7), rough, .15, normal=s.bump(h, .9, .03))


@cached
def flat(c, rough=.7, spec=.3, metal=0.):
    """plain colour, for small or distant things"""
    return Sh('flat').pbr(lin(c), rough, metal, spec=spec)


@cached
def cloth(c='#a8483c', c2=None, stripe=.12, rough=.95):
    """curtains, awnings, flags; c2 = second colour for vertical stripes"""
    s = Sh('cloth')
    u = s.xyz(s.uv())
    col = lin(c)
    if c2:
        col = s.mix(s.gt(s.fract(s.ma('DIVIDE', u[0], stripe * 2)), .5), lin(c), lin(c2))
    col = s.mix(.25, col, s.times(col, s.mix(s.noise(s.uv(), 3., 4), (.6,) * 3, (1.35,) * 3)))
    return s.pbr(col, rough, spec=.1)


@cached
def leaf(c='#4a8a4a', c2='#6aa054'):
    """foliage: every separate leaf has its own green"""
    s = Sh('leaf')
    col = s.mix(s.island(), lin(c), lin(c2))
    return s.pbr(s.times(col, s.mix(s.noise(s.pos(), 6., 2), (.7,) * 3, (1.25,) * 3)), .7, spec=.25)


@cached
def roomwall(c='#c89a6a', lit='#ffb45c', e=.9, z0=0., z1=3., rough=.9):
    """wall of a lit room: brightest near the top (lamp side), so that a window reads as lit from any distance"""
    s = Sh('roomwall')
    p = s.xyz(s.pos())
    base, l = lin(c), lin(lit)
    n = s.noise(s.uv(), .9, 2)
    col = s.mix(n, _v(base, .9), _v(base, 1.06))
    g = s.smooth(p[2], z0, z1, .45, 1.)
    return s.pbr(col, rough, emit=[a * b for a, b in zip(base, l)], estr=s.mul(g, e), spec=.1)


# ================================================================================================= light and glass
@cached
def emit(c, e=5., cam=None, sample=False):
    """glowing surface. `cam` = brightness the camera sees (2 to 6 reads as lit without burning out).
    Small emitters are not sampled as lamps: put a real light next to them if they must light the street."""
    s = Sh('emit')
    nd = s.n('ShaderNodeEmission', {'Color': lin(c), 'Strength': e})
    if cam is not None:
        s.set(nd.inputs[1], s.mixf(s.n('ShaderNodeLightPath').outputs[0], e, cam))
    s.t.links.new(nd.outputs[0], s.out.inputs[0])
    s.m.cycles.emission_sampling = 'AUTO' if sample else 'NONE'
    s.m['glow'] = c
    return s.m


@cached
def backdrop(path, k=1.):
    """a painted view that brings its own light: sky and sea behind an opening. The set neither lights nor shades it"""
    s = Sh('backdrop')
    im = s.n('ShaderNodeTexImage', interpolation='Cubic', extension='CLIP')
    im.image = image(path)
    s.t.links.new(s.n('ShaderNodeUVMap').outputs[0], im.inputs[0])
    e, t, m = s.n('ShaderNodeEmission', {'Strength': k}), s.n('ShaderNodeBsdfTransparent'), s.n('ShaderNodeMixShader')
    s.t.links.new(im.outputs[0], e.inputs[0])
    s.t.links.new(im.outputs[1], m.inputs[0])
    s.t.links.new(t.outputs[0], m.inputs[1])
    s.t.links.new(e.outputs[0], m.inputs[2])
    s.t.links.new(m.outputs[0], s.out.inputs[0])
    s.m.cycles.emission_sampling = 'NONE'
    return s.m


@cached
def glass(tint='#cfe0e4', refl=.10, rough=.03, dirt=.12, dust='#c8c0b8'):
    """window pane you can look through"""
    s = Sh('glass')
    tr = s.n('ShaderNodeBsdfTransparent', {'Color': lin(tint)})
    gl = s.n('ShaderNodeBsdfGlossy', {'Color': (1, 1, 1), 'Roughness': rough})
    f = s.ma('ADD', s.mul(s.n('ShaderNodeLayerWeight', {'Blend': .25}).outputs[1], .5), refl, clamp=True)
    mx = s.n('ShaderNodeMixShader')
    s.set(mx.inputs[0], f)
    s.t.links.new(tr.outputs[0], mx.inputs[1])
    s.t.links.new(gl.outputs[0], mx.inputs[2])
    d = s.n('ShaderNodeBsdfDiffuse', {'Color': lin(dust)})
    k = s.mul(s.smooth(s.noise(s.uv(), 2.5, 6, .7), .5, .8), dirt)
    m2 = s.n('ShaderNodeMixShader')
    s.set(m2.inputs[0], k)
    s.t.links.new(mx.outputs[0], m2.inputs[1])
    s.t.links.new(d.outputs[0], m2.inputs[2])
    s.t.links.new(m2.outputs[0], s.out.inputs[0])
    return s.m


@cached
def windows(wall='#8a7480', lit='#ffb45c', lit2='#ffd9a0', dark='#2a2838', cw=.62, ch=.8, ww=.5, wh=.55, on=.35, power=1.4, seed=0., rough=.2, grime=.5):
    """a whole wall of small windows as one material, for buildings far behind. `on` = share that is lit"""
    s = Sh('windows')
    p, nn = s.xyz(s.pos()), s.xyz(s.geo().outputs['True Normal'])
    u, v = s.mixf(s.gt(s.absv(nn[0]), .7), p[0], p[1]), p[2]
    cu, cv = s.ma('DIVIDE', u, cw), s.ma('DIVIDE', v, ch)
    fu, fv = s.fract(cu), s.fract(cv)
    w = s.mul(s.mul(s.gt(fu, .5 - ww / 2), s.lt(fu, .5 + ww / 2)), s.mul(s.gt(fv, .5 - wh / 2), s.lt(fv, .5 + wh / 2)))
    w = s.mul(w, s.lt(s.absv(nn[2]), .5))
    wn = s.n('ShaderNodeTexWhiteNoise', {'Vector': s.vec(s.floor(cu), s.floor(cv), seed)}, noise_dimensions='3D')
    rc = s.xyz(wn.outputs[1])
    mull = s.mx(s.lt(s.absv(s.sub(fu, .5)), .035), s.lt(s.absv(s.sub(fv, .52)), .03))
    base = lin(wall)
    col = s.grime(s.mix(s.noise(s.uv(), 1.2, 5), _v(base, .75), _v(base, 1.2)), grime, ao=.6)
    blind = s.mul(s.gt(rc[2], .55), s.gt(fv, s.add(.42, s.mul(rc[1], .2))))
    col = s.mix(w, col, s.mix(blind, lin(dark), lin('#6a6070')))
    e = s.mix(rc[0], lin(lit), lin(lit2))
    k = s.mul(s.mul(s.mul(w, s.lt(wn.outputs[0], on)), s.sub(1., s.mul(mull, .8))), s.mul(s.sub(1., s.mul(blind, .45)), s.add(.35, s.mul(rc[1], power))))
    return s.pbr(col, s.mixf(w, .85, rough), emit=e, estr=k, normal=s.bump(s.inv(w), .5, .05))


# ================================================================================================= floors
@cached
def checker(a='#1f8a80', b='#e6e0d0', size=.18, rough=.25, grout='#6a6660', grime=.6, offset=(0., 0.)):
    s = Sh('checker')
    uv = s.vm('ADD', s.uv(), (offset[0], offset[1], 0.))
    ck = s.n('ShaderNodeTexChecker', {'Vector': uv, 'Color1': lin(a), 'Color2': lin(b), 'Scale': 1. / size})
    r, j = s.bricks(uv, size, size, size * .035, 0., .1)
    col = s.mix(.25, ck.outputs[0], s.times(ck.outputs[0], s.mix(r, (.75,) * 3, (1.2,) * 3)))
    col = s.mix(j, col, lin(grout))
    col = s.mix(.3, col, s.times(col, s.mix(s.noise(uv, 7., 4), (.6,) * 3, (1.3,) * 3)))
    return s.pbr(s.grime(col, grime), rough, normal=s.bump(s.inv(j), .4, .006), spec=.5)


@cached
def tiles(c='#d8d4c4', w=.16, h=.08, grout='#6a6660', rough=.2, grime=.6, offset=.5, vary=.18, band=None):
    """glazed wall tiles. band=(z0, z1, colour) recolours a stripe between two heights in metres"""
    s = Sh('tiles')
    uv, base = s.uv(), lin(c)
    r, j = s.bricks(uv, w, h, .005, offset, .1)
    col = s.mix(r, _v(base, 1 - vary), _v(base, 1 + vary * .5))
    if band:
        z = s.xyz(s.pos())[2]
        col = s.mix(s.mul(s.gt(z, band[0]), s.lt(z, band[1])), col, s.times(lin(band[2]), s.mix(r, (.8,) * 3, (1.1,) * 3)))
    broken = s.gt(r, .975)
    col = s.mix(broken, col, lin('#7a6a60'))
    col = s.mix(j, col, lin(grout))
    return s.pbr(s.grime(s.hue(col, .06), grime, streak=.8), s.mixf(broken, rough, .9), normal=s.bump(s.sub(s.inv(j), broken), .5, .008), spec=.5)


def _wet(s, uv, scale, level):
    """(damp, puddle) masks; level 0..1"""
    n = s.noise(uv, scale, 4, .55)
    return s.smooth(n, .92 - level, 1.10 - level), s.smooth(n, 1.12 - level, 1.14 - level)


@cached
def slabs(c='#8f857f', w=1.15, d=3.4, wet=.30, grime=.8, crack=1.):
    """pavement: big slabs with joints, stains, gum, cracks and damp"""
    s = Sh('slabs')
    uv, base = s.uv(), lin(c)
    r, joint = s.bricks(uv, w, d, .014, 0., .2)
    n, f = s.noise(uv, 1.1, 6, .65), s.noise(uv, 45., 3, .7)
    col = s.mix(r, _v(base, .84), _v(base, 1.12))
    col = s.mix(s.smooth(n, .3, .75), col, s.times(col, (.72, .70, .74)))
    col = s.mix(.3, col, s.times(col, s.mix(f, (.55,) * 3, (1.45,) * 3)))
    col = s.mix(s.mul(s.smooth(s.voronoi(uv, 2.3), .055, .035), .5), col, lin('#3b3540'))
    ck = s.voronoi(s.warp(uv, 3., .35, 4), .42, 'DISTANCE_TO_EDGE')
    j = s.mx(joint, s.mul(s.mul(s.smooth(ck, .010, .003), s.smooth(s.noise(uv, .6, 2), .5, .62)), crack))
    col = s.mix(s.mul(j, .75), col, lin('#2a2430'))
    col = s.mix(s.mul(s.inv(s.ao(.5)), grime), col, lin('#221a26'))
    damp, pud = _wet(s, uv, .45, wet)
    rough = s.mixf(pud, s.mixf(damp, .85, .4), .08)
    col = s.mix(s.mul(damp, .4), col, s.times(col, (.55, .53, .6)))
    h = s.mul(s.sub(s.mul(f, .25), j), s.inv(pud))
    return s.pbr(s.hue(col, .08), rough, normal=s.bump(h, .45, .012), spec=.45)


@cached
def asphalt(c='#544e5c', wet=.36, crack=.5, patch=0., rough=.82):
    """patch: share of squarish older repairs in the texture itself (reads as a grid from far away; kit.street.patch lays real ones)"""
    s = Sh('asphalt')
    uv, base = s.uv(), lin(c)
    n, f, m = s.noise(uv, .7, 6, .6), s.noise(uv, 60., 2, .8), s.noise(uv, 9., 4, .6)
    col = s.mix(s.smooth(n, .25, .78), _v(base, .88), _v(base, 1.12))
    col = s.mix(.30, col, s.times(col, s.mix(f, (.45,) * 3, (1.6,) * 3)))
    col = s.mix(s.mul(s.smooth(s.voronoi(uv, .16, distance='CHEBYCHEV'), .30, .285), patch), col, lin('#38323e'))
    ck = s.voronoi(s.warp(uv, 1.6, .8, 5), .22, 'DISTANCE_TO_EDGE')
    crk = s.mul(s.smooth(ck, .008, .003), s.smooth(s.noise(uv, .35, 2), .46, .56))
    col = s.mix(s.mul(crk, crack), col, lin('#241f2a'))
    col = s.mix(s.mul(s.inv(s.ao(.6)), .7), col, lin('#1c1622'))
    damp, pud = _wet(s, uv, .33, wet)
    rg = s.mixf(pud, s.mixf(damp, rough, .42), .06)
    col = s.mix(s.mul(damp, .3), col, s.times(col, (.5, .5, .58)))
    h = s.sub(s.mul(s.add(s.mul(f, .5), s.mul(m, .3)), s.inv(pud)), crk)
    return s.pbr(s.hue(col, .08), rg, normal=s.bump(h, .35, .01), spec=.5)


@cached
def cobble(c='#8a7e78', w=.30, d=.21, wet=.3, vary=.5):
    """setts laid in rows"""
    s = Sh('cobble')
    uv, base = s.warp(s.uv(), 2.2, .05), lin(c)
    r, j = s.bricks(uv, w, d, .022, .5, .9)
    f = s.noise(uv, 30., 4, .7)
    col = s.mix(r, _v(base, 1 - vary), _v(base, 1 + vary * .5))
    col = s.mix(.3, col, s.times(col, s.mix(f, (.55,) * 3, (1.45,) * 3)))
    col = s.mix(s.smooth(j, .2, .8), col, lin('#2c2630'))
    col = s.mix(s.mul(s.inv(s.ao(.5)), .7), col, lin('#221a26'))
    damp, pud = _wet(s, s.uv(), .4, wet)
    col = s.mix(s.mul(damp, .35), col, s.times(col, (.55, .55, .62)))
    h = s.mul(s.sub(s.mul(f, .2), s.mul(j, 1.4)), s.inv(pud))
    return s.pbr(s.hue(col), s.mixf(pud, s.mixf(damp, .8, .38), .07), normal=s.bump(h, .8, .03), spec=.45)


@cached
def gravel(c='#7a7470', scale=9., vary=.6):
    s = Sh('gravel')
    uv, base = s.uv(), lin(c)
    v = s.n('ShaderNodeTexVoronoi', {'Vector': uv, 'Scale': scale})
    r, d = s.xyz(v.outputs[1])[0], v.outputs[0]
    col = s.mix(r, _v(base, 1 - vary), _v(base, 1 + vary * .6))
    col = s.mix(s.smooth(d, .35, .75), col, lin('#241e28'))
    col = s.mix(s.smooth(s.noise(uv, .7, 5), .4, .7, 0., .5), col, s.times(col, (.6, .55, .5)))
    col = s.mix(s.mul(s.inv(s.ao(.5)), .8), col, lin('#1e1822'))
    return s.pbr(col, .92, normal=s.bump(s.sub(1., d), .9, .03))


@cached
def marble(c='#e4dfd8', vein='#8a8090', scale=.8, rough=.08, tile=None):
    s = Sh('marble')
    uv, base = s.uv(), lin(c)
    q = s.warp(uv, 1.1, 1.4, 6)
    v = s.smooth(s.absv(s.sub(s.noise(q, scale, 4, .6), .5)), .035, 0.)
    v2 = s.smooth(s.absv(s.sub(s.noise(q, scale * 2.7, 3, .6), .5)), .02, 0.)
    col = s.mix(s.noise(uv, 1.5, 4), _v(base, .9), _v(base, 1.04))
    col = s.mix(s.mx(s.mul(v, .6), s.mul(v2, .3)), col, lin(vein))
    h = 0.
    if tile:
        r, j = s.bricks(uv, tile[0], tile[1], .006, 0., .1)
        col = s.mix(.5, col, s.times(col, s.mix(r, (.88,) * 3, (1.06,) * 3)))
        col, h = s.mix(s.mul(j, .55), col, lin('#4a4048')), s.inv(j)
    col = s.mix(s.mul(s.inv(s.ao(.5)), .5), col, lin('#2a2230'))
    return s.pbr(col, rough, spec=.55, normal=s.bump(h, .2, .004) if tile else None)


@cached
def carpet(c='#7a2c34', c2=None, size=.5, rough=.98, wear=.4):
    """c2 = pattern colour (diamonds)"""
    s = Sh('carpet')
    uv, base = s.uv(), lin(c)
    col = s.mix(s.noise(uv, 1.3, 5), _v(base, .8), _v(base, 1.12))
    if c2:
        u = s.xyz(uv)
        a, b = s.absv(s.sub(s.fract(s.ma('DIVIDE', u[0], size)), .5)), s.absv(s.sub(s.fract(s.ma('DIVIDE', u[1], size)), .5))
        k = s.add(a, b)
        col = s.mix(s.mx(s.mul(s.gt(k, .40), s.lt(k, .47)), s.lt(k, .09)), col, lin(c2))
    f = s.noise(uv, 120., 2, .8)
    col = s.mix(.35, col, s.times(col, s.mix(f, (.5,) * 3, (1.5,) * 3)))
    col = s.mix(s.mul(s.inv(s.ao(.5)), .7), col, lin('#1c1422'))
    return s.pbr(col, rough, spec=.05, normal=s.bump(f, .3, .008))


@cached
def tar(c='#3e3a46', gravel_=.5):
    """flat roof felt with seams"""
    s = Sh('tar')
    uv, base = s.uv(), lin(c)
    r, j = s.bricks(uv, 6., .95, .02, .5, .4)
    f = s.noise(uv, 70., 2, .8)
    col = s.mix(s.noise(uv, .8, 6, .65), _v(base, .75), _v(base, 1.3))
    col = s.mix(gravel_, col, s.times(col, s.mix(f, (.5,) * 3, (1.6,) * 3)))
    col = s.mix(s.mul(j, .7), col, lin('#1c1822'))
    col = s.mix(s.mul(s.inv(s.ao(.5)), .8), col, lin('#16121c'))
    damp, pud = _wet(s, uv, .35, .33)
    return s.pbr(col, s.mixf(pud, .85, .08), normal=s.bump(s.mul(s.add(s.mul(f, .4), j), s.inv(pud)), .5, .012), spec=.45)


@cached
def water(c='#1c5a60', deep='#0e3040', wave=1., rough=.05, scale=1.):
    """still picture of moving water: the engine adds the ripple on top"""
    s = Sh('water')
    p = s.xyz(s.pos())
    v = s.vec(s.mul(p[0], .55 * scale), s.mul(p[1], 1.6 * scale))
    h = s.add(s.noise(v, 1.6, 4, .5, .3), s.mul(s.noise(v, 6., 3, .5), .35))
    col = s.mix(s.smooth(h, .5, .85), lin(deep), lin(c))
    return s.pbr(col, rough, normal=s.bump(h, .55 * wave, .12), spec=.7)


# ================================================================================================= pictures
_img = {}


def image(path):
    if path not in _img:
        _img[path] = bpy.data.images.load(path)
    return _img[path]


@cached
def picture(path, rough=.75, glow=0., fade=0., tint=None, clip=True):
    """a picture with transparency (posters, signs, graffiti, people). glow = own light 0..1; fade 0.2..0.6 wears it away"""
    s = Sh('picture')
    im = s.n('ShaderNodeTexImage', interpolation='Cubic', extension='CLIP' if clip else 'REPEAT')
    im.image = image(path)
    s.t.links.new(s.n('ShaderNodeUVMap').outputs[0], im.inputs[0])
    col, a = im.outputs[0], im.outputs[1]
    if tint:
        col = s.mix(1., col, lin(tint), 'MULTIPLY')
    if fade:
        a = s.mul(a, s.smooth(s.noise(s.uv(), 14., 5, .7), fade - .12, fade + .12))
    return s.pbr(col, rough, alpha=a, emit=col if glow else None, estr=glow, spec=.2)
