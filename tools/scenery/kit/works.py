"""Industry: works yards, foundry halls, warehouses, docks, container port, pumps, rail yard.

    f = Shed(300, 700, 84, '#6e7a8c')                      # outside: a Face (kit.arch) made of real ribbed sheet
    bay(K, f, 450, 550, 114, fill='foundry')               # sliding doors, a lit hall behind
    wallname(f, 'SHED 3', 380, 100, h=.7); f.pitched(62); f.done()

    g = G('hall'); column(g, 60, 20); runway(g, 0, 480, 34); tray(g, 0, 480, 96); g.build()       # inside, in front of a wall
    furnace(K, 'fire', 570, 870, 40)                       # things that move build themselves: K and a name of their own
    pumpset(K, 'mabel', 262); penstock(K, 'gate', 62); switchboard(K, 'board', 498)                # pump house (sheet_pumps)
    semaphore(K, 'home', 322); watercrane(K, 'crane', 150); railstack(g, 590); wheelsets(g, 64)    # rail yard (sheet_railyard)

x and y are screen units on the wall line (d = metres behind it, negative = in front of it), sizes named in metres say so.
g = a G that you build() yourself. K, name = the function makes its own objects because something in it moves, blinks, steams
or shines; a name may be used once per room. power = watts of its lamp, 0 = no lamp at all. Feet stay behind y 219.
"""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

import bpy

from scn import core, geo, rig
from scn.all import *
from scn.shade import Sh, _wet, cached, image
from . import art2d, props
from . import street as st
from .arch import Face, R, garment, pottery, rubber

RUSTY = '#7a4426'
WARM, COLD = '#ffb060', '#cfe6ff'


def _v(c, k):
    return [min(1., x * k) for x in c]


# ================================================================================================= materials
def _own(name):
    """shader whose patterns lie in x and height + depth: the same on walls, slopes and the flanks of ribs"""
    s = Sh(name)
    p = s.xyz(s.pos())
    s._uv = s.vec(p[0], s.add(p[2], p[1]))
    return s, p, s._uv


@cached
def tin(c='#6e7a8c', rust=.45, grime=.7, h=2.4, w=.96, v0=0., other=None, rough=.5, gz=0., tone=.5):
    """painted sheets for skin(): every sheet has its own age, rust runs down from the laps and climbs from the foot. other = colour of a few replaced sheets"""
    s, p, uv = _own('tin')
    base, v = lin(c), s.sub(s.xyz(uv)[1], v0)
    r, _ = s.bricks(s.vec(p[0], v), w, h, .001, 0.)
    n, f, big = s.noise(uv, 2.1, 6, .66), s.noise(uv, 26., 3, .7), s.noise(uv, .5, 3)
    col = s.mix(n, _v(base, .80), _v(base, 1.12))
    col = s.mix(tone, col, s.times(col, s.mix(r, (.66,) * 3, (1.26,) * 3)))
    if other:
        col = s.mix(s.gt(r, .84), col, s.times(lin(other), s.mix(n, (.75,) * 3, (1.15,) * 3)))
    q = s.fract(s.ma('DIVIDE', v, h))
    run = s.mul(s.smooth(s.noise(s.vec(s.mul(p[0], 7.), s.mul(v, .28)), 1., 5, .62), .46, .66), s.smooth(s.noise(uv, 3.4, 4, .6), .34, .60, .25, 1.))
    lap = s.mul(s.smooth(q, .20, 1.), run)
    low = s.mul(s.smooth(p[2], gz + 1.0, gz + .1), s.smooth(s.add(n, s.mul(f, .15)), .42, .72))
    spots = s.smooth(s.add(n, s.mul(f, .22)), .86 - rust * .26, .93 - rust * .26)
    m = s.ma('MULTIPLY', s.mx(s.mx(s.mul(lap, .9), low), s.mul(spots, .9)), min(1., rust * 1.7), clamp=True)
    col = s.mix(s.mul(s.smooth(m, .02, .30), .5), col, _v(base, .45))                     # paint lifts before it falls
    col = s.mix(s.smooth(m, .18, .66), col, s.mix(f, lin('#5a3022'), lin('#a4633c')))
    col = s.mix(s.mul(s.smooth(big, .35, .75), .25), col, _v(base, .6))
    return s.pbr(s.grime(col, grime, streak=.55, gz=gz), s.mixf(s.smooth(m, .2, .5), rough, .92), .1, normal=s.bump(s.mul(f, .3), .15, .006))


@cached
def plate(c='#5a6470', w=1.2, h=.9, rivet=.12, rust=.4, grime=.7, rough=.5, u0=0., v0=0., heat=None, off=0.):
    """riveted steel plates. heat = (x, z, r) metres: straw and blue tempering colours around a hot place"""
    s, p, uv = _own('plate')
    base = lin(c)
    u, v = s.sub(p[0], u0), s.sub(s.xyz(uv)[1], v0)
    r, _ = s.bricks(s.vec(u, v), w, h, .001, off)
    n, f = s.noise(uv, 2.4, 6, .66), s.noise(uv, 28., 3, .7)
    col = s.mix(n, _v(base, .78), _v(base, 1.14))
    col = s.mix(.4, col, s.times(col, s.mix(r, (.72,) * 3, (1.2,) * 3)))
    row = s.floor(s.ma('DIVIDE', v, h))
    us = s.add(u, s.mul(s.mul(s.fract(s.mul(row, .5)), 2.), off * w)) if off else u

    def seam(a, step):
        t = s.mul(s.fract(s.ma('DIVIDE', a, step)), step)
        return s.mn(t, s.sub(step, t))
    du, dv = seam(us, w), seam(v, h)

    def dots(near, along):
        a, b = s.sub(near, .05), s.mul(s.sub(s.fract(s.ma('DIVIDE', along, rivet)), .5), rivet)
        return s.smooth(s.add(s.mul(a, a), s.mul(b, b)), .016 ** 2, .009 ** 2)
    line = s.mx(s.smooth(du, .012, .004), s.smooth(dv, .012, .004))
    dot = s.mx(dots(du, v), dots(dv, u))
    run = s.smooth(s.noise(s.vec(s.mul(p[0], 8.), s.mul(v, .3)), 1., 5, .62), .5, .72)
    m = s.mul(s.mx(s.smooth(s.add(n, s.mul(f, .22)), .84 - rust * .26, .92 - rust * .26), s.mul(run, s.smooth(s.fract(s.ma('DIVIDE', v, h)), .2, 1.))), min(1., rust * 1.6))
    if heat:
        x, z, rr = heat
        a, b = s.sub(p[0], x), s.sub(p[2], z)
        q = s.add(s.ma('POWER', s.add(s.mul(a, a), s.mul(b, b)), .5), s.mul(s.sub(n, .5), rr * .5))
        for c2, at in (('#3a4a86', .98), ('#7a4a78', .80), ('#c88a3a', .60), ('#8a6a5a', .40)):
            col = s.mix(s.mul(s.smooth(q, rr * (at + .12), rr * (at - .06)), .62), col, lin(c2))
    col = s.mix(s.mul(line, .75), col, lin('#1c1822'))
    col = s.mix(s.mul(dot, .35), col, _v(base, 1.7))
    col = s.mix(s.smooth(m, .2, .55), col, s.mix(f, lin('#4e2418'), lin('#a85a2a')))
    return s.pbr(s.grime(col, grime, streak=.6), rough, .15, normal=s.bump(s.sub(dot, line), .8, .012))


@cached
def hazard(a='#e6b43a', b='#2a2630', pitch=.34, wear=.4, grime=.6, lean=1.):
    """black and yellow stripes, chipped. pitch in metres, lean -1 = the other way"""
    s, p, uv = _own('hazard')
    u = s.xyz(uv)
    n, f = s.noise(uv, 5., 5, .65), s.noise(uv, 30., 3, .7)
    t = s.fract(s.ma('DIVIDE', s.add(s.mul(u[0], lean), u[1]), pitch))
    col = s.mix(s.gt(t, .5), lin(a), lin(b))
    col = s.mix(.35, col, s.times(col, s.mix(n, (.6,) * 3, (1.3,) * 3)))
    chip = s.smooth(s.add(n, s.mul(f, .3)), .86 - wear * .25, .90 - wear * .25)
    col = s.mix(chip, col, s.mix(f, lin('#4a3a38'), lin('#8a5a40')))
    return s.pbr(s.grime(col, grime), .55, normal=s.bump(s.inv(chip), .2, .004))


HEAT = ((0., '#2a1c20', .0), (.18, '#4a1614', .30), (.35, '#b02a12', .95), (.52, '#f0501a', 1.7), (.70, '#ff8a28', 2.5), (.86, '#ffc24a', 3.4), (1., '#fff0bc', 4.6))


def heatcolor(t):
    """(colour, brightness for the camera) of iron at t: 1 white hot, .7 orange, .35 cherry red, 0 cold"""
    t = min(max(t, 0.), 1.)
    for (a, c, e), (b, c2, e2) in zip(HEAT, HEAT[1:]):
        if t <= b:
            k = (t - a) / (b - a)
            return hexmix(c, c2, k), e + (e2 - e) * k
    return HEAT[-1][1:]


@cached
def hot(t=1., crust=.3, seed=0., scale=5., k=1.):
    """glowing iron, see heatcolor(); crust = share of darker skin swimming on it; another seed = another moment"""
    s = Sh('hot')
    p = s.pos()
    v = s.vm('ADD', p, (seed * 3.7, seed * 2.3, seed * 1.9))
    c1, e1 = heatcolor(t)
    c2, e2 = heatcolor(t - .30)
    c0, e0 = heatcolor(min(1., t + .12))
    n = s.noise(s.warp(v, scale * .6, .25), scale, 5, .62)
    vein = s.smooth(s.voronoi(s.warp(v, scale, .3), scale * .8, 'DISTANCE_TO_EDGE'), .10, .0)
    a = s.smooth(n, .62 - crust * .3, .50 - crust * .3)
    col = s.mix(a, lin(c1), lin(c2))
    st_ = s.mixf(a, e1 * k, e2 * k)
    hi = s.mx(s.smooth(n, .60, .74), s.mul(vein, .5 * min(1, crust * 3)))
    col, st_ = s.mix(hi, col, lin(c0)), s.mixf(hi, st_, e0 * k)
    m = s.pbr(lin(hexmix(c2, '#2a1c20', .5)), .9, emit=col, estr=st_, spec=.1)
    m['glow'] = c1
    return m


@cached
def lettering(path, color='#e8e0d0', wear=.45, on='plain', pitch=.16, x0=0., ghost=0.):
    """paint on a wall, half gone; on = ribs, brick or plain. ghost = how much of it is left where it has flaked off: .4 and every letter keeps its outline. Use wallname()"""
    s = Sh('lettering')
    im = s.n('ShaderNodeTexImage', interpolation='Cubic', extension='CLIP')
    im.image = image(path)
    s.t.links.new(s.n('ShaderNodeUVMap').outputs[0], im.inputs[0])
    uv, p = s.uv(), s.xyz(s.pos())
    n, f = s.noise(uv, 2.6, 6, .7), s.noise(uv, 26., 3, .7)
    t = .40 + wear * .34
    a = s.smooth(s.add(n, s.mul(f, .22)), t - .07, t + .07)
    a = s.mul(im.outputs[1], s.mixf(a, ghost, 1.) if ghost else a)
    col, nrm = s.times(lin(color), s.mix(n, (.72,) * 3, (1.12,) * 3)), None
    if on == 'ribs':
        q = s.sub(.5, s.mul(s.ma('COSINE', s.mul(s.ma('DIVIDE', s.sub(p[0], x0), pitch), 6.28318)), .5))
        col, nrm = s.times(col, s.mix(q, (.38,) * 3, (1.08,) * 3)), s.bump(q, .8, .03)
    elif on == 'brick':
        r, j = s.bricks(s.warp(uv, 9., .018, 2), .34, .118)
        a, col = s.mul(a, s.sub(1., s.mul(j, .8))), s.times(col, s.mix(r, (.72,) * 3, (1.1,) * 3))
        nrm = s.bump(s.inv(j), .7, .018)
    return s.pbr(col, .85, normal=nrm, alpha=a, spec=.2)


@cached
def hallglow(c='#ffb060', e=1.5, z0=0., z1=3., down=1.):
    """far wall of a lit hall as a glow with smoke in it; down 1 = brightest at the floor (fire), 0 = at the top (lamps)"""
    s, p, uv = _own('hallglow')
    n = s.noise(uv, .8, 4, .6)
    g = s.smooth(p[2], z0, z1, 1. if down else .30, .30 if down else 1.)
    col = s.mix(s.smooth(g, .3, 1.), lin(hexmix(c, '#5a2a30', .55)), lin(c))
    return s.pbr(lin('#3a3036'), 1., emit=col, estr=s.mul(s.mul(g, e), s.mixf(n, .65, 1.3)), spec=0.)


@cached
def cinder(c='#746c6c', ruts=(), wet=.28, pebble=.5):
    """trodden works yard: ash, dust and small stones; ruts = depths in metres where wheels have pressed it smooth"""
    s = Sh('cinder')
    uv, base, p = s.uv(), lin(c), s.xyz(s.pos())
    n, m, f = s.noise(uv, .55, 6, .62), s.noise(uv, 4., 5, .6), s.noise(uv, 38., 3, .75)
    col = s.mix(s.smooth(n, .25, .75), _v(base, .84), _v(base, 1.12))
    col = s.mix(.35, col, s.times(col, s.mix(m, (.6,) * 3, (1.4,) * 3)))
    col = s.mix(.22, col, s.times(col, s.mix(f, (.45,) * 3, (1.6,) * 3)))
    vo = s.n('ShaderNodeTexVoronoi', {'Vector': uv, 'Scale': 7.})
    rr = s.xyz(vo.outputs[1])
    st_ = s.mul(s.gt(rr[0], .80), s.smooth(vo.outputs[0], .30, .20))
    col = s.mix(s.mul(st_, pebble), col, s.mix(rr[1], _v(base, .5), _v(base, 1.7)))
    k = 0.
    for y in ruts:
        q = s.absv(s.add(s.sub(p[1], y), s.mul(s.sub(s.noise(s.vec(s.mul(p[0], .25), y), 1., 3), .5), .5)))
        k = s.mx(k, s.smooth(q, .30, .12))
    if ruts:
        tread = s.mul(s.gt(s.fract(s.add(s.mul(p[0], 7.), s.mul(s.absv(s.sub(s.fract(s.mul(p[1], 3.)), .5)), 1.5))), .5), s.smooth(m, .42, .6))
        col = s.mix(s.mul(k, .42), col, s.times(col, s.mix(tread, (.45, .43, .5), (.8, .78, .82))))
    damp, pud = _wet(s, uv, .30, wet)
    col = s.mix(s.mul(damp, .35), col, s.times(col, (.52, .52, .6)))
    col = s.mix(s.mul(s.inv(s.ao(.6)), .7), col, lin('#1c1622'))
    h = s.mul(s.add(s.mul(f, .3), s.add(s.mul(st_, .8), s.mul(m, .4))), s.inv(pud))
    return s.pbr(s.hue(col, .08), s.mixf(pud, s.mixf(damp, .92, .5), .07), normal=s.bump(h, .5, .014), spec=.4)


@cached
def castfloor(c='#77737a', w=3.4, d=6.4, oil=.5, wet=.16, polish=.42, joint=.42):
    """cast floor of a hall: big slabs of slightly different grey, filled joints, old oil, trodden smooth so that lamps mirror in it a little. Calm enough for the fight"""
    s = Sh('castfloor')
    uv, base = s.uv(), lin(c)
    r, j = s.bricks(s.warp(uv, .8, .03, 2), w, d, .030, 0., .3)
    n, m, f = s.noise(uv, .42, 5, .55), s.noise(uv, 3., 5, .6), s.noise(uv, 44., 3, .7)
    col = s.mix(s.smooth(n, .25, .75), _v(base, .87), _v(base, 1.10))
    col = s.mix(.5, col, s.times(col, s.mix(r, (.74,) * 3, (1.22,) * 3)))
    col = s.mix(.20, col, s.times(col, s.mix(m, (.7,) * 3, (1.3,) * 3)))
    col = s.mix(.14, col, s.times(col, s.mix(f, (.5,) * 3, (1.5,) * 3)))
    v = s.xyz(uv)
    a = s.noise(s.vec(s.mul(v[0], .16), s.mul(v[1], 1.1)), 1., 4, .5)                      # wheels have run along here
    rub = s.mul(s.smooth(s.absv(s.sub(a, .5)), .030, .008), s.smooth(m, .45, .6))
    col = s.mix(s.mul(rub, .30), col, lin('#2a2630'))
    o = s.smooth(s.noise(s.warp(uv, 1.4, .5), .62, 4, .5), .70 - oil * .08, .80 - oil * .08)
    col = s.mix(s.mul(o, .42), col, lin('#2e2a34'))
    col = s.mix(s.mul(j, joint), col, lin('#3a3540'))
    damp, pud = _wet(s, uv, .30, wet)
    col = s.mix(s.mul(damp, .3), col, s.times(col, (.55, .55, .62)))
    col = s.mix(s.mul(s.inv(s.ao(.6)), .7), col, lin('#1a1622'))
    ro = s.mixf(pud, s.mixf(s.smooth(n, .30, .75), .66, polish), .07)
    return s.pbr(s.hue(col, .06), ro, normal=s.bump(s.mul(s.sub(s.mul(f, .2), j), s.inv(pud)), .3, .008), spec=.45)


def lane(K, u0, u1, y, w=2.6, color='#c8a23a', wear=.55, y1=None, dash=0, z=.0):
    """worn painted line on a floor: along the picture at line y (w units thick), or, with y1, from (u0, y) to (u1, y1) into the depth; dash = length of a stroke"""
    g, m = G('lane noink flat'), st.line_paint(color, wear)
    zz = z + .005
    if y1 is None:
        a, q = u0, dash or (u1 - u0)
        while a < u1 - .5:
            b = min(a + q, u1)
            g.poly([(X(a), D(y + w / 2, z), zz), (X(b), D(y + w / 2, z), zz), (X(b), D(y - w / 2, z), zz), (X(a), D(y - w / 2, z), zz)], m)
            a = b + (dash * .8 if dash else 1)
    else:
        q = w * .8
        g.poly([(X(u1 - q), D(y1, z), zz), (X(u1 + q), D(y1, z), zz), (X(u0 + q), D(y, z), zz), (X(u0 - q), D(y, z), zz)][::1 if y1 > y else -1], m)
    return g.build()


def liner():
    """dark felt for joints and the insides of things"""
    return flat('#241f2a', .9)


def struct(c='#46525f', rust=.45):
    """structural steel under old paint, rust on every edge"""
    return paint(c, .5, rust, .7, under=RUSTY)


# ================================================================================================= small helpers
def _bar(g, a, b, y0, y1, t, mat):
    """flat bar of width t between two points (x, z) on the picture plane, from depth y0 to y1"""
    dx, dz = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dz) or 1.
    ox, oz = -dz / n * t / 2, dx / n * t / 2
    g.slab([(a[0] - ox, a[1] - oz), (b[0] - ox, b[1] - oz), (b[0] + ox, b[1] + oz), (a[0] + ox, a[1] + oz)], y0, y1, mat)


def _riv(g, x, y, z, r, mat):
    """rivet or bolt head towards the viewer"""
    p = [(x + r * math.cos(k * 1.0472), y, z + r * math.sin(k * 1.0472)) for k in range(6)]
    for k in range(6):
        g.poly([p[k], p[(k + 1) % 6], (x, y - r * .9, z)], mat, True)


def _roll(g, ang, cx, cz, start):
    """turns everything since `start` in the picture plane around (cx, cz)"""
    c, n = math.cos(ang), math.sin(ang)
    g.v[start:] = [(cx + (x - cx) * c - (z - cz) * n, y, cz + (x - cx) * n + (z - cz) * c) for x, y, z in g.v[start:]]


def _pitch(g, ang, cy, cz, start):
    """tips everything since `start` around a level axis along x through (cy, cz); positive = top away from the viewer"""
    c, n = math.cos(ang), math.sin(ang)
    g.v[start:] = [(x, cy + (y - cy) * c + (z - cz) * n, cz - (y - cy) * n + (z - cz) * c) for x, y, z in g.v[start:]]


def _t(t, x, z, h, color, font='BarlowCondensed-Bold.ttf', y=0., width=None, wear=.3, rot=0., align='CENTER'):
    return text(t, x, z, h, paint(color, .6, wear, .4), font, y=y, ext=.0015, bev=0, name='text sharp', width=width, rot=rot, align=align)


def _hang(mat, x, z, w, h, y, rot=0., name='lettering'):
    """a card with any material (uv 0..1 over the card)"""
    me = bpy.data.meshes.new(name)
    c, n = math.cos(rot), math.sin(rot)
    q = [(a * c - b * n, a * n + b * c) for a, b in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
    me.from_pydata([(x + a, y, z + b) for a, b in q], [], [(0, 1, 2, 3)])
    geo._uv(me, False)
    me.materials.append(mat)
    return link(bpy.data.objects.new(name + ' flat', me))


WAVE = ((0., 0.), (.16, .5), (.34, 1.), (.66, 1.), (.84, .5))          # rolled sheet: (share of the pitch, height)
TRAP = ((0., 0.), (.30, 0.), (.42, 1.), (.88, 1.))                      # pressed steel: containers, modern halls


def skin(g, x0, x1, a, b, mat, pitch=.16, dp=.04, prof=WAVE, holes=(), top=None, dent=None):
    """real ribbed sheet from line a = (y, z) up to b = (y, z) in metres: a wall or a roof slope.
    holes = [(x0, x1, z0, z1)] walls only; top = fn(x) -> z cuts a gable; dent = fn(x, z) -> metres pushed in"""
    ty, tz = b[0] - a[0], b[1] - a[1]
    L = math.hypot(ty, tz) or 1.
    ty, tz = ty / L, tz / L
    ny, nz = -tz, ty
    pts = list(prof) + [(1., prof[0][1])]

    def hh(x):
        q = ((x - x0) / pitch) % 1.
        for (p0, h0), (p1, h1) in zip(pts, pts[1:]):
            if q <= p1:
                return h0 + (h1 - h0) * (q - p0) / (p1 - p0)
        return pts[-1][1]
    xs = {x0, x1, *[min(max(h[i], x0), x1) for h in holes for i in (0, 1)]}
    n = int((x1 - x0) / pitch) + 1
    xs |= {x0 + (i + q) * pitch for i in range(n) for q, _ in prof if x0 < x0 + (i + q) * pitch < x1}
    xs = sorted(xs)
    steps = 6 if dent else 1

    def P(x, h, t):
        k = h * dp - (dent(x, a[1] + tz * t) if dent else 0.)
        return (x, a[0] + ty * t + ny * k, a[1] + tz * t + nz * k)
    for xa, xb in zip(xs, xs[1:]):
        if xb - xa < 1e-5:
            continue
        mid, runs = (xa + xb) / 2, [(0., L)]
        for h in holes:
            if h[0] < mid < h[1]:
                cut = []
                for r0, r1 in runs:
                    lo, hi = h[2] - a[1], h[3] - a[1]
                    cut += [(p, q) for p, q in ((r0, min(r1, lo)), (max(r0, hi), r1)) if q - p > 1e-3]
                runs = cut
        ha, hb = hh(xa + 1e-6), hh(xb - 1e-6)
        for r0, r1 in runs:
            ta, tb = (top(xa) - a[1], top(xb) - a[1]) if top and r1 >= L - 1e-6 else (r1, r1)
            for k in range(steps):
                q0, q1 = k / steps, (k + 1) / steps
                g.poly([P(xa, ha, r0 + (ta - r0) * q0), P(xb, hb, r0 + (tb - r0) * q0), P(xb, hb, r0 + (tb - r0) * q1), P(xa, ha, r0 + (ta - r0) * q1)], mat, bool(dent))


@art2d.cached
def _word(t, font_='Bungee-Regular.ttf', sub='', subfont='BebasNeue-Regular.ttf', box=False, gap=0):
    f = art2d.font(font_, 150)
    d0 = ImageDraw.Draw(Image.new('L', (8, 8)))
    x0, y0, x1, y1 = d0.textbbox((0, 0), t, font=f)
    w, h, pad = x1 - x0, y1 - y0, 34 if box else 10
    h2 = 0
    if sub:
        f2 = art2d.font(subfont, 62)
        q = d0.textbbox((0, 0), sub, font=f2)
        h2 = q[3] - q[1] + 34
    im = Image.new('RGBA', (w + pad * 2, h + h2 + pad * 2), (255, 255, 255, 0))
    d = ImageDraw.Draw(im)
    d.text((pad - x0, pad - y0), t, font=f, fill='white')
    if sub:
        d.text((pad + (w - q[2] + q[0]) / 2 - q[0], pad + h + 34 - q[1]), sub, font=f2, fill='white')
        m = (w - q[2] + q[0]) / 2 - 26
        if m > 40:
            for a, b in ((pad, pad + m), (pad + w - m, pad + w)):
                d.rectangle((a, pad + h + 34 + (h2 - 34) / 2 - 4, b, pad + h + 34 + (h2 - 34) / 2 + 4), fill='white')
    if box:
        d.rectangle((6, 6, im.width - 7, im.height - 7), outline='white', width=9)
    return im


def wallname(f, label, u, y, h=.8, color='#e8e0d0', font='Bungee-Regular.ttf', wear=.45, sub='', w=None, box=False, out=None, subfont='BebasNeue-Regular.ttf', rot=0.):
    """old painted company name on a wall (Shed or Face): it follows ribs and brick joints and has weathered away in places. h = letter height or w = whole width in metres"""
    path = _word(label, font, sub, subfont, box)
    iw, ih = Image.open(path).size
    k = w / iw if w else h / (150 * .72)
    ribs = isinstance(f, Shed)
    mat = lettering(path, color, wear, 'ribs' if ribs else 'brick', f.pitch if ribs else .16, X(f.u0) if ribs else 0.)
    return _hang(mat, X(u), f.z(y), iw * k, ih * k, f.d - ((.052 if ribs else .008) if out is None else out), rot)


# ================================================================================================= sheds and halls from outside
class Shed(Face):
    """front of a corrugated hall on a concrete or brick upstand. Everything a kit.arch.Face can do works on it (win, door, sign, lamp, pipe,
    picture, ac ...); call done() last"""

    def __init__(s, u0, u1, top, color='#6e7a8c', rust=.45, d=0., pitch=.16, up=.5, sheet=2.3, other=None, low=None, frame='#39434f', name='shed'):
        """up = height of the upstand, sheet = length of one sheet (metres), other = colour of a few replaced sheets"""
        Face.__init__(s, u0, u1, top, tin(color, rust, h=sheet, v0=up + d, other=other), d, .14, 0., trim=struct(frame), frame=frame, name=name)
        s.color, s.rust, s.pitch, s.up, s.sheet, s.low, s.peak, s.other = color, rust, pitch, up, sheet, low, None, other

    def gable(s, y):
        """the wall runs up to a point at screen line y in the middle"""
        s.peak = y
        g, d, x0, x1 = s.g, s.d, X(s.u0), X(s.u1)
        xm, za, zb = (x0 + x1) / 2, s.z(s.top), s.z(y)
        for a, b in (((x0 - .12, za - .02), (xm, zb + .02)), ((xm, zb + .02), (x1 + .12, za - .02))):
            _bar(g, a, b, d - .13, d + .10, .15, s.trim)
        n = 14
        g.lathe([(.34, 0), (.34, -.07), (.29, -.08), (.29, -.02)], xm, d - .04, za + (zb - za) * .36, s.trim, 22, 'y')
        for k in range(5):
            z = za + (zb - za) * .36 - .22 + k * .11
            w = math.sqrt(max(.0, .29 ** 2 - (.22 - k * .11) ** 2))
            g.prism([(d - .10, z - .05), (d - .05, z + .02), (d - .05, z)], xm - w, xm + w, steel())
        g.lathe([(0, 0), (.29, 0)], xm, d - .045, za + (zb - za) * .36, liner(), n, 'y')
        return xm, zb

    def pitched(s, y, depth=1.75, color=None, gutter=True, drops=(), hang=.24):
        """front slope of the roof up to a ridge at screen line y. Returns (depth, z) of the ridge line in metres. drops = x of downpipes"""
        g, d, x0, x1 = s.g, s.d, X(s.u0) - .14, X(s.u1) + .14
        za, zb = s.z(s.top), Z(y, s.d + depth)
        m = tin(color or shade(s.color, -.18), min(1., s.rust * 1.2), h=1.9, v0=za + d - .3, other=s.other, gz=-9.)
        g.box(x0 + .02, x1 - .02, d - .02, d + depth, za - .12, za - .05, liner())
        skin(g, x0, x1, (d - hang, za - .045), (d + depth, zb), m, s.pitch, .045)
        k = (zb - za) / (depth + hang)
        for x in (x0, x1):                                                  # barge boards
            g.prism([(d - hang - .02, za - .14), (d + depth, zb - .10), (d + depth, zb + .06), (d - hang - .02, za + .02)], x - .04, x + .04, s.trim)
        n = max(2, int((x1 - x0) / 1.9))
        for i in range(n):                                                  # ridge caps, one of them askew
            a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
            g.tube([(a, d + depth, zb + .02), (b - .015, d + depth, zb + .02 + (.03 if i == n // 2 else 0.))], .09, s.trim, 8)
        if gutter:
            s.gutter(None, drops=drops, out=hang + .06)
        s.slope = (d - hang, za, k)
        return d + depth, zb

    def on_slope(s, y):
        """(depth, z) of the point of the roof slope that shows at screen line y (after pitched)"""
        y0, za, k = s.slope
        t = (Z(y, y0) - za) / (k + TT)
        return y0 + t, za + k * t

    def gutter(s, y=None, u0=None, u1=None, drops=(), out=.16, mat=None, leak=None):
        gutter(s, y, u0, u1, drops, out, mat, leak)

    def done(s, back=False):
        """sheets, laps with bolts, upstand and corner angles around all openings; call it last"""
        g, d, r, x0, x1 = s.g, s.d, R(), X(s.u0), X(s.u1)
        zt, up = s.z(s.top), s.up
        fn = None
        if s.peak is not None:
            xm, zp = (x0 + x1) / 2, s.z(s.peak)
            fn = lambda x: zt + (zp - zt) * (1 - abs(x - xm) / ((x1 - x0) / 2))
            g.slab([(x0, zt - .02), (x1, zt - .02), (xm, zp - .03)], d + .03, d + .14, liner())
        g.holes(x0, x1, up - .02, zt - .01, s.holes, d + .03, d + .14, liner())
        lm = s.low or concrete('#837e84', .9, 0)
        g.holes(x0 - .02, x1 + .02, 0, up, s.holes, d - .06, d + .16, lm)
        g.holes(x0 - .02, x1 + .02, up, up + .035, s.holes, d - .085, d + .02, s.trim)
        z, i, bolt = up + .03, 0, flat('#8a8078', .5)
        while z < zt - .02:                                                 # rows of sheets, each lapping over the one below
            z1 = min(z + s.sheet, zt)
            last = z1 >= zt - .02
            skin(g, x0, x1, (d - .002 - .008 * i, z - (.05 if i else 0.)), (d - .008 * i, z1), s.mat, s.pitch, .042, holes=s.holes, top=fn if last else None)
            if i:
                k = int((x1 - x0) / s.pitch)
                for q in range(1, k, 2):
                    x = x0 + (q + .5) * s.pitch
                    if not any(h[0] - .03 < x < h[1] + .03 and h[2] - .03 < z < h[3] + .03 for h in s.holes):
                        _riv(g, x, d - .044 - .008 * i, z + .02, .016, bolt)
            z, i = z1, i + 1
        for x, sd in ((x0, 1), (x1, -1)):                                   # corner angles
            a, b = sorted((x - sd * .02, x + sd * .11))
            g.box(a, b, d - .062 - .008 * i, d + .1, up, zt, s.trim)
        if s.peak is None:
            g.box(x0, x1, d - .068 - .008 * i, d + .14, zt - .10, zt + .015, s.trim)
        for _ in range(1 + int((x1 - x0) / 7.)):                            # a mended place: a fresh sheet, never quite straight
            w, h = r.choice((.96, 1.28)), r.uniform(.8, 1.3)
            x, zz = r.uniform(x0 + .3, x1 - w - .3), r.uniform(up + .1, max(up + .2, zt - h - .2))
            if any(o[0] - .3 < x + w and o[1] + .3 > x and o[2] - .5 < zz + h and o[3] + .5 > zz for o in s.holes):
                continue
            n0 = len(g.v)
            skin(g, x, x + w, (d - .075, zz), (d - .075, zz + h), tin(r.choice(['#9a9ea0', '#8a4a34', shade(s.color, .22)]), .3, h=3.1, v0=zz + .6), s.pitch, .03)
            for a in (x + .06, x + w - .06):
                for c in (zz + .06, zz + h - .06):
                    _riv(g, a, d - .108, c, .02, bolt)
            _roll(g, r.uniform(-.035, .035), x + w / 2, zz + h / 2, n0)
        return g.build()


def gutter(f, y=None, u0=None, u1=None, drops=(), out=.16, mat=None, leak=None):
    """half round gutter with brackets under the eave of a Shed or Face; drops = x of downpipes, leak = x of a drip with its stain"""
    g, d, m = f.g, f.d, mat or f.trim
    x0, x1, z = X(f.u0 if u0 is None else u0) - .1, X(f.u1 if u1 is None else u1) + .1, f.z(f.top if y is None else y) - .06
    yy, rr, n = d - out - .06, .075, 6
    prof = [(yy + rr * math.cos(math.pi + math.pi * k / n), z + rr * math.sin(math.pi + math.pi * k / n)) for k in range(n + 1)]
    g.prism(prof + [(yy + rr * .75, z + .001), (yy - rr * .75, z + .001)], x0, x1, m)
    g.box(x0, x1, yy - rr - .012, yy - rr + .008, z - .012, z + .02, m)
    x = x0 + .4
    while x < x1:
        g.box(x - .012, x + .012, yy - rr - .016, d, z + .02, z + .035, m)
        x += .95
    for u in drops:
        f.pipe(u, f.top + 2 if y is None else y + 2, mat=m)
    if leak is not None:
        core.K.add_ambient('drip', leak, SY(z - .08, yy))
        geo.card(art2d.stain(R().randrange(6), 'rust'), X(leak), z - 1.1, .6, 2., y=d - .056, name='stain noink')


def hall(g, x0, x1, z1, y0=.18, depth=3.3, fill='lamps', color=WARM, power=150, who=1, z0=0., floor=None, e=1.):
    """what shows behind a big door, all in metres. fill: lamps (bare hall), foundry (fire, ladle, moulds), machines (lathe, drill, belts),
    store (racks of boxes), dark (nobody home)"""
    r, yb, w, xm = R(), y0 + depth, x1 - x0, (x0 + x1) / 2
    dk, K = flat('#2c2430', .9), core.K
    g.box(x0 - .3, x1 + .3, y0 - .05, yb, z0 - .12, z0 + .008, floor or concrete('#6e6468', .8, 0))
    for a, b in ((x0 - .4, x0 - .3), (x1 + .3, x1 + .4)):
        g.box(a, b, y0, yb, z0, z1 + .3, flat('#4a4048', .9))
    g.box(x0 - .4, x1 + .4, y0, yb + .1, z1 + .3, z1 + .4, dk)
    if fill == 'dark':
        g.box(x0 - .3, x1 + .3, yb, yb + .1, z0, z1 + .3, flat('#2e2a3c', .9))
        for x in (x0 + w * .28, x0 + w * .74):
            g.box(x - .08, x + .08, yb - .4, yb - .2, z0, z1 + .3, dk)
        return
    fire = fill == 'foundry'
    g.box(x0 - .3, x1 + .3, yb, yb + .1, z0, z1 + .3, hallglow(color, 1.15 * e, z0, z0 + z1, 1. if fire else 0.))
    ym = yb - .35
    for x in [x0 + w * (k + .5) / max(1, round(w / 1.7)) + r.uniform(-.1, .1) for k in range(max(1, round(w / 1.7)))]:
        g.box(x - .06, x + .06, ym, ym + .14, z0, z1 + .3, dk)
        for sd in (-1, 1):
            _bar(g, (x + sd * .05, z1 - .55), (x + sd * .6, z1 + .02), ym, ym + .1, .06, dk)
    zb = z0 + z1 * .80
    g.box(x0 - .3, x1 + .3, ym - .1, ym, zb, zb + .16, dk)
    if fire:
        x, rr = x0 + w * r.uniform(.60, .72), min(.62, w * .2)
        n = 12
        for q, t in ((1.25, .30), (1.0, .72), (.78, .97)):                   # the fire itself, three rings of heat
            y = yb - .03 - (1.3 - q) * .1
            g.poly([(x - rr * q, y, z0 + .3), (x + rr * q, y, z0 + .3)] + [(x + rr * q * math.cos(a), y, z0 + .95 + rr * q * math.sin(a)) for a in (math.pi * k / n for k in range(n + 1))], hot(t, .25, 1.))
        lx = x0 + w * .30
        g.lathe([(.20, 0), (.30, .08), (.36, .62), (.40, .64), (.40, .70), (.30, .70), (0, .62)], lx, ym - .6, z0 + 1.05, dk, 14)
        g.lathe([(.31, .705), (0, .72)], lx, ym - .6, z0 + 1.05, hot(.95, .2, 2.), 14)
        for sd in (-1, 1):
            g.tube([(lx + sd * .42, ym - .6, z0 + 1.45), (lx + sd * .42, ym - .6, z0 + 2.2), (lx, ym - .6, z0 + 2.45)], .025, dk, 5)
        g.tube([(lx, ym - .6, z0 + 2.4), (lx, ym - .6, z1 + .3)], .03, dk, 5)
        for k in range(3):
            a = x0 + w * (.12 + .3 * k)
            g.box(a - .22, a + .22, y0 + .9 + .3 * k, y0 + 1.25 + .3 * k, z0, z0 + .24, dk)
            g.box(a - .14, a + .14, y0 + .97 + .3 * k, y0 + 1.18 + .3 * k, z0 + .235, z0 + .245, hot(.8 - .18 * k, .3, k))
        geo.light('AREA', (x, yb - .3, z0 + 1.1), power * 1.1, '#ff8a3a', 1.2, (math.radians(-90), 0, 0), 1.2)
    elif fill == 'store':
        n = max(1, round(w / 1.5))
        for k in range(n + 1):
            x = x0 + w * k / n
            g.box(x - .03, x + .03, ym - .5, ym - .44, z0, z1, paint('#33507a', .5, .3, .5))
        z = z0 + .12
        while z < z1 - .3:
            g.box(x0 - .2, x1 + .2, ym - .52, ym - .46, z - .08, z, paint('#c8682a', .5, .3, .5))
            x = x0
            while x < x1:
                a, h = r.uniform(.3, .6), r.uniform(.3, .62)
                if r.random() < .85:
                    g.box(x, x + a - .03, ym - .42, ym, z, z + h, flat(r.choice(['#b08a58', '#a87c4a', '#c09a68', '#8a9a8a', '#a8a090']), .85))
                x += a
            z += .95
    elif fill == 'machines':
        mg, br = paint('#4e6a5c', .45, .4, .6), steel()
        for k, x in enumerate((x0 + w * .24, x0 + w * .72)):
            y = ym - 1.
            if k == 0:                                                      # lathe
                g.box(x - .55, x + .55, y, y + .35, z0 + .42, z0 + .62, mg)
                for a in (-.42, .42):
                    g.box(x + a - .13, x + a + .13, y + .03, y + .33, z0, z0 + .42, mg)
                g.box(x - .55, x - .2, y, y + .35, z0 + .62, z0 + .98, mg)
                g.lathe([(.12, 0), (.12, .10), (.03, .10), (.03, .55)], x - .2, y + .16, z0 + .82, br, 12, 'x')
                g.box(x + .38, x + .55, y + .05, y + .3, z0 + .62, z0 + .92, mg)
            else:                                                           # pillar drill
                g.tube([(x, y + .2, z0), (x, y + .2, z0 + 1.7)], .05, br, 8)
                g.box(x - .14, x + .14, y - .1, y + .35, z0 + 1.35, z0 + 1.72, mg)
                g.box(x - .22, x + .22, y - .08, y + .22, z0 + .8, z0 + .86, br)
                g.tube([(x, y - .02, z0 + 1.35), (x, y - .02, z0 + 1.0)], .02, br, 6)
            g.tube([(x - .1, y + .2, z0 + (.9 if k == 0 else 1.7)), (x - .1, y + .5, zb)], .018, rubber(), 4)
        g.tube([(x0 - .3, ym - .6, zb - .1), (x1 + .3, ym - .6, zb - .1)], .035, br, 8)
    for i in range(who):
        x = x0 + w * ((.48 + .30 * i) % .9 + .05)
        person(r.choice(['towna', 'townb', 'townc', 'townd']), x, y0 + depth * .45, z0, flip=r.random() < .5, dress=r.randrange(1, 9), glow=.18 if fire else .3, tint='#d8a080' if fire else None)
    n = max(1, round(w / 2.6))
    for i in range(n):                                                      # lamps on rods
        x, y = x0 + w * (i + .5) / n, y0 + depth * .42
        z = z1 - .30
        g.tube([(x, y, z1 + .3), (x, y, z + .12)], .012, dk, 4)
        g.lathe([(.05, .14), (.08, .12), (.24, 0), (.22, 0)], x, y, z, dk, 14)
        g.ball(x, y, z + .02, .07, emit('#ffe0a8', 22, 4.5), 8)
    if power:
        geo.light('AREA', (xm, y0 + depth * .42, z1 + .12), power * (.55 if fire else 1.), '#ffd0a0' if fire else hexmix(color, '#ffffff', .45), w * .8, (0, 0, 0), 1.2)


def leaf_door(g, x0, x1, z1, y, color='#8a4a34', style='rib', number=None, wicket=0, z0=.03, stripe=True, lit=True):
    """one leaf of a sliding hall door in metres, front at depth y. style rib or plank; wicket = -1 / 1 puts a small door at that side"""
    m, fr, w, h = tin(color, .5, h=3.2, v0=z0 - .3), struct(shade(color, -.35)), x1 - x0, z1 - z0
    if style == 'rib':
        skin(g, x0 + .05, x1 - .05, (y + .02, z0), (y + .02, z1), m, .13, .025)
        g.box(x0 + .05, x1 - .05, y + .03, y + .05, z0, z1, liner())
    else:
        n = max(3, round(w / .22))
        for i in range(n):
            g.box(x0 + w * i / n + .005, x0 + w * (i + 1) / n - .005, y + .005, y + .05, z0, z1, wood(shade(color, .1), .7, .8, .9, .6, 'z'))
    t = .10
    for a, b, c, e in ((x0, x0 + t, z0, z1), (x1 - t, x1, z0, z1), (x0, x1, z0, z0 + t * 1.4), (x0, x1, z1 - t, z1), (x0, x1, z0 + h * .5 - .05, z0 + h * .5 + .05)):
        g.box(a, b, y - .03, y + .012, c, e, fr)
    _bar(g, (x0 + .08, z0 + h * .5), (x1 - .08, z1 - .08), y - .022, y + .010, .09, fr)
    if not wicket:
        _bar(g, (x0 + .08, z0 + h * .5), (x1 - .08, z0 + .12), y - .022, y + .010, .09, fr)
    for x in (x0 + t / 2, x1 - t / 2):
        for k in range(int(h / .45) + 1):
            _riv(g, x, y - .03, min(z0 + .1 + k * .45, z1 - .05), .018, steel())
    if stripe:
        g.box(x0 + .01, x1 - .01, y - .036, y - .01, z0 + .02, z0 + .15, hazard())
    if wicket:
        c, hw, hh = (x0 + .12 + .42 if wicket < 0 else x1 - .12 - .42), .38, 1.86
        g.box(c - hw - .05, c + hw + .05, y - .034, y + .0, z0, z0 + hh + .06, fr)
        g.box(c - hw, c + hw, y - .05, y - .02, z0 + .12, z0 + hh, paint(shade(color, .12), .5, .45, .7, under=RUSTY))
        g.box(c - .16, c + .16, y - .058, y - .03, z0 + 1.32, z0 + 1.68, emit('#ffc070', 3, 1.7) if lit else flat('#2a2838', .15))
        for q in (-.05, .05):
            g.box(c + q * 1.1 - .006, c + q * 1.1 + .006, y - .064, y - .05, z0 + 1.32, z0 + 1.68, fr)
        g.box(c + wicket * -.30 - .02, c + wicket * -.30 + .02, y - .09, y - .05, z0 + .92, z0 + 1.06, brass())
    if number:
        _t(str(number), (x0 + x1) / 2, z0 + h * .5 + min(.42, h * .16), min(.42, w * .32), '#e8dcc0', 'StardosStencil-Bold.ttf', y=y - .034 if style != 'rib' else y - .008, wear=.6)


def bay(K, f, u0, u1, y, open=.55, side=0, fill='foundry', color='#8a4a34', style='rib', number=None, wicket=True, power=150, glow=WARM, guards=True, name=None, hood=True, who=1):
    """big sliding door in a Shed or Face, open share 0..1, a lit hall behind (fill: see hall()). side 0 = two leaves, -1 / 1 = one leaf that slides
    to that side. Returns (x0, x1, z1) in metres"""
    g, d = f.g, f.d
    x0, x1, z1 = X(u0), X(u1), f.z(y)
    f.hole(u0, u1, y)
    w, fr, yy = x1 - x0, struct('#39434f'), d - .16
    if open > .02:
        hall(g, x0, x1, z1, d + .18, fill=fill, color=glow, power=power, who=who)
        if power:                                                           # what falls out onto the yard
            a, b = (x0 + w * (1 - open) / 2, x1 - w * (1 - open) / 2) if not side else (x0, x0 + w * open) if side > 0 else (x1 - w * open, x1)
            geo.light('AREA', ((a + b) / 2, d + .12, z1 * .62), power * .8, glow, b - a, (math.radians(-62), 0, 0), z1 * .7)
    for x, sd in ((x0, -1), (x1, 1)):
        a, b = sorted((x, x + sd * .14))
        g.box(a, b, d - .10, d + .18, 0, z1 + .10, fr)
        if guards:
            g.box(a - .012, b + .012, d - .115, d - .02, .02, 1.15, hazard())
    run = w * (1 if side else .5)
    a, b = (x0 - run * open if side <= 0 else x0) - .15, (x1 + run * open if side >= 0 else x1) + .15
    g.box(a, b, yy - .06, d - .02, z1 + .10, z1 + .24, fr)                   # rail
    if hood:
        g.prism([(yy - .14, z1 + .22), (d, z1 + .36), (d, z1 + .39), (yy - .14, z1 + .25)], a - .05, b + .05, tin(shade(f.color, -.2) if isinstance(f, Shed) else '#5a646e', .6, h=9.))
    leaves = [(x0 - run * open, x0 - run * open + run), (x1 + run * open - run, x1 + run * open)] if not side else [(x0 - run * open, x1 - run * open)] if side < 0 else [(x0 + run * open, x1 + run * open)]
    for i, (p, q) in enumerate(leaves):
        leaf_door(g, p, q, z1 + .08, yy, color, style, (number if not isinstance(number, (tuple, list)) else number[i]) if number and (i == 0 or isinstance(number, (tuple, list))) else None,
                  wicket=(1 if i == 0 else -1) if wicket and q - p > 1.3 and i == len(leaves) - 1 else 0)
        for x in (p + .3, q - .3):
            g.box(x - .05, x + .05, yy - .03, yy + .02, z1 + .02, z1 + .16, steel())
            g.lathe([(.055, -.02), (.055, .02), (0, .02)], x, yy - .06, z1 + .17, steel(), 10, 'y')
    g.box(a, b, yy - .02, yy + .06, -.01, .012, steel())                      # floor track
    if name and open > .02:
        K.glow((u0 + u1) / 2, 214, (u1 - u0) * .7, glow, .14, rim=.5)
    return x0, x1, z1


def _voussoirs(g, x, z, r0, w, d, key=None, tones=('#9c4e3c', '#84402f', '#b05c46', '#74382e'), out=.03, a0=0., a1=math.pi, size=.115):
    """ring of bricks on edge around an arch with its centre at (x, z)"""
    k, r = max(7, int((a1 - a0) * r0 / size)) | 1, R()
    for i in range(k):
        t0, t1, kk = a0 + (a1 - a0) * i / k + .06 / k, a0 + (a1 - a0) * (i + 1) / k - .06 / k, i == k // 2 and key is not None
        q = r0 + w + (.06 if kk else 0.)
        if kk:
            t0, t1 = t0 - .5 * (t1 - t0), t1 + .5 * (t1 - t0)
        g.slab([(x + c * math.cos(t), z + c * math.sin(t)) for c, t in ((r0, t0), (q, t0), (q, t1), (r0, t1))], d - (out + .035 if kk else out), d + .06, key if kk else stone(r.choice(tones), .9, .7, .4, False))


def panes(f, u, y, w=60, h=44, lit=WARM, e=1.35, arch=False, broken=.10, mended=.10, vent=True, frame='#39434f', power=0, nx=None, nz=None, sill=True, fire=False, behind=True):
    """factory window in small steel panes, no two alike: clean, sooty, broken, patched with tin or card. u centre, y top line, w h in units.
    lit = colour of the hall behind or None (dark); fire = the light sits low; arch = round head above y; power > 0 also lights the street"""
    g, r, d = f.g, R(), f.d
    x, hw, z1, z0 = X(u), X(w) / 2, f.z(y), f.z(y + h)
    fm = struct(frame, .4)
    f.holes.append((x - hw, x + hw, z0, z1 + (hw if arch else 0)))
    ribs = isinstance(f, Shed)
    if arch:
        n = 10
        for sd in (-1, 1):
            pts = [(x + sd * hw, z1), (x + sd * hw, z1 + hw), (x, z1 + hw)] + [(x + sd * hw * math.sin(t), z1 + hw * math.cos(t)) for t in (math.pi / 2 * k / n for k in range(1, n))]
            g.poly([(px, d, pz) for px, pz in (pts if sd < 0 else pts[::-1])], f.mat)
        _voussoirs(g, x, z1, hw, .22, d, f.trim)
        g.ring(x, 0, z1, hw - .05, hw, d + .07, d + .15, fm, 16, 0, math.pi)
    top = (lambda a: z1 + math.sqrt(max(0., hw * hw - (a - x) ** 2))) if arch else (lambda a: z1)
    nx, nz = nx or max(2, round(hw * 2 / .36)), nz or max(2, round((z1 - z0) / .40))
    if sill:
        g.box(x - hw - .10, x + hw + .10, d - (.13 if ribs else .10), d + .10, z0 - .10, z0, f.trim)
    if ribs or not arch:
        t = .07
        for a, b, c, q in ((x - hw - t, x - hw, z0, z1), (x + hw, x + hw + t, z0, z1), (x - hw - t, x + hw + t, z1, z1 + (.16 if not ribs else t))):
            g.box(a, b, d - (.085 if ribs else .03), d + .12, c, q, f.trim)
    for a in (x - hw, x + hw - .045):
        g.box(a, a + .045, d + .07, d + .15, z0, z1, fm)
    g.box(x - hw, x + hw, d + .07, d + .15, z0, z0 + .045, fm)
    if not arch:
        g.box(x - hw, x + hw, d + .07, d + .15, z1 - .045, z1, fm)
    px, pz = hw * 2 / nx, (z1 - z0) / nz
    for i in range(1, nx):
        a = x - hw + px * i
        g.box(a - .014, a + .014, d + .088, d + .14, z0, top(a) - .01, fm)
    for i in range(1, nz + (1 if arch else 0)):
        g.box(x - hw, x + hw, d + .088, d + .14, z0 + pz * i - .014, z0 + pz * i + .014, fm)
    good = [glass(c, .08, .05, q, '#8a7a68') for c, q in (('#fff8ec', .10), ('#e8d4b0', .3), ('#c8a87c', .4), ('#fff4e0', .15), ('#8a7860', .55), ('#d8e0c8', .25), ('#f4e4c8', .2))] if lit else \
        [glass(c, .24, .04, q) for c, q in (('#c8d4dc', .15), ('#a8b4bc', .3), ('#d8dcd8', .4), ('#8898a4', .2))]
    va, vb = (r.randrange(0, max(1, nx - 1)), r.randrange(1, max(2, nz - 1))) if vent and nx > 2 and nz > 2 else (-9, -9)
    for i in range(nx):
        for j in range(nz + (1 if arch else 0)):
            a, b, c, q = x - hw + px * i + .012, x - hw + px * (i + 1) - .012, z0 + pz * j + .012, z0 + pz * (j + 1) - .012
            up = j == nz
            if up:
                g.poly([(a, d + .115, z1), (b, d + .115, z1)] + [(t, d + .115, top(t)) for t in (b + (a - b) * k / 5 for k in range(6))], r.choice(good))
                continue
            if va <= i <= va + 1 and j == vb:
                continue
            k = r.random()
            if k < broken:                                                  # splinters still sit in the putty
                m = r.choice(good)
                for _ in range(3):
                    s0 = r.choice((0, 1, 2, 3))
                    p = [(a, c), (b, c), (b, q), (a, q)]
                    p0, p1, p3 = p[s0], p[(s0 + 1) % 4], p[(s0 + 3) % 4]
                    l1, l2 = r.uniform(.3, 1.), r.uniform(.25, .8)
                    g.poly([(p0[0], d + .115, p0[1]), (p0[0] + (p1[0] - p0[0]) * l1, d + .115, p0[1] + (p1[1] - p0[1]) * l1), (p0[0] + (p3[0] - p0[0]) * l2, d + .115, p0[1] + (p3[1] - p0[1]) * l2)], m)
            elif k < broken + mended:
                g.quad(a, b, c, q, d + .112, r.choice([flat('#8a6a48', .9), galv(), flat('#5a6472', .7), flat('#6a5a50', .9), flat('#a08a64', .9)]))
            else:
                g.quad(a, b, c, q, d + .115, r.choice(good))
    if va >= 0:                                                             # a vent that stands open
        a, b, c, q = x - hw + px * va + .01, x - hw + px * (va + 2) - .01, z0 + pz * vb + .01, z0 + pz * (vb + 1) - .01
        n0 = len(g.v)
        for p0, p1, p2, p3 in ((a, b, c, c + .03), (a, b, q - .03, q), (a, a + .03, c, q), (b - .03, b, c, q), ((a + b) / 2 - .012, (a + b) / 2 + .012, c, q)):
            g.box(p0, p1, d + .09, d + .12, p2, p3, fm)
        g.quad(a, b, c, q, d + .105, r.choice(good))
        _pitch(g, -.55, d + .105, q, n0)
        g.v[n0:] = [(vx, vy - .02, vz) for vx, vy, vz in g.v[n0:]]
    yb, zz = d + .95, (z0 - .5, top(x) + .1)
    if lit:
        g.quad(x - hw - .02, x + hw + .02, zz[0], zz[1], yb, hallglow(lit, e, zz[0], zz[1], 1. if fire else 0.))
        if behind:                                                          # roof steel and a chain, dark against the light
            dk = flat('#4a3430' if fire else '#4c4650', .9)
            q = z0 + (top(x) - z0) * r.uniform(.45, .7)
            g.box(x - hw, x + hw, yb - .3, yb - .2, q, q + .13, dk)
            a = x + hw * r.uniform(-.7, .1)
            _bar(g, (a - .5, q + .1), (a + .3, zz[1]), yb - .28, yb - .22, .07, dk)
            _bar(g, (a + 1.1, q + .1), (a + .3, zz[1]), yb - .28, yb - .22, .07, dk)
            if r.random() < .5:
                a = x + hw * r.uniform(.2, .8)
                g.tube([(a, yb - .4, q + .05), (a, yb - .4, z0 + (q - z0) * r.uniform(.2, .6))], .02, dk, 4)
        if power:
            geo.light('AREA', (x, d - .06, (z0 + z1) / 2), power, lit, hw * 2, (math.radians(-80), 0, 0), z1 - z0)
    else:
        g.quad(x - hw - .02, x + hw + .02, zz[0], zz[1], yb, flat('#241f33', .9))


def sawtooth(f, y, pitch=50, depth=1.9, skew=.38, lit=WARM, roof='#565260', e=1.25, vents=True):
    """north-light roof on a Shed or Face: teeth whose tips reach screen line y, a glass side on each that glows. pitch = x units per tooth, lit None = dark"""
    g, d, r, z0, z1 = f.g, f.d, R(), f.z(f.top) - .02, f.z(y)
    n = max(1, round((f.u1 - f.u0) / pitch))
    p = (X(f.u1) - X(f.u0)) / n
    rm, bar = tin(roof, .35, h=1.7, v0=z0, tone=.3) if isinstance(f, Shed) else tar(), struct('#39434f')
    tones = [emit(c, k, k) for c, k in ((lit, e), (shade(lit, .25), e * 1.15), (shade(lit, -.25), e * .7), (shade(lit, -.5), e * .4), (hexmix(lit, '#ffffff', .4), e * 1.1))] if lit else [glass('#8898a4', .3, .05, q) for q in (.2, .4)]
    for i in range(n):
        xa, xb = X(f.u0) + i * p, X(f.u0) + (i + 1) * p
        if isinstance(f, Shed):
            skin(g, xa, xb, (d - .004, z0), (d - .004, z0 + .04), f.mat, f.pitch, .042, top=lambda x: z1 + (z0 - z1) * (x - xa) / p)
            g.slab([(xa, z0), (xb, z0), (xa, z1)], d + .02, d + .2, liner())
        else:
            g.slab([(xa, z0), (xb, z0), (xa + .10, z1), (xa, z1)], d + .002, d + .3, f.mat)
        _bar(g, (xa - .05, z1 + .06), (xb, z0 + .06), d - .08, d + .34, .11, f.trim)
        ya, yb, sk = d + .3, d + depth, skew * (depth - .3)
        g.poly([(xa, ya, z1 + .04), (xb, ya, z0 + .04), (xb - sk, yb, z0 + .04), (xa - sk, yb, z1 + .04)], rm)
        g.poly([(xa - sk - .02, yb + .01, z0 - .6), (xb - sk, yb + .01, z0 - .6), (xb - sk, yb + .01, z0 + .03), (xa - sk - .02, yb + .01, z1 + .03)], liner())
        P = lambda a, b: (xa - .02 - sk * a, ya + (yb - ya) * a, z0 + .05 + (z1 - z0 - .06) * b)
        for a in range(4):
            for b in range(3):
                g.poly([P(a / 4, b / 3), P(a / 4, (b + 1) / 3), P((a + 1) / 4, (b + 1) / 3), P((a + 1) / 4, b / 3)], r.choice(tones) if r.random() > .1 else flat('#2a2434', .9))
        for a in range(5):
            g.tube([P(a / 4, 0), P(a / 4, 1)], .022, bar, 4)
        for b in range(4):
            g.tube([P(0, b / 3), P(1, b / 3)], .018, bar, 4)
        if vents and i % 2 == (n // 3) % 2:                                 # a cowl on the slope
            x, yy = xa + p * .42 - sk * .4, d + depth * .5
            z = z1 + (z0 - z1) * .42 + .04
            g.lathe([(.13, -.2), (.13, .34), (.20, .36), (.20, .44), (.05, .52), (0, .52)], x, yy, z, galv(), 12)


def lantern(K, g, u0, u1, y0, y1, d=1.7, lit=WARM, louvre=.3, color='#66727f', smoke=1, e=1.5, bay_=1.0):
    """raised light along a roof ridge: small panes and louvres between screen lines y0 (its eave) and y1 (its foot). smoke = number of smoking cowls. d = depth of the ridge"""
    r, x0, x1, z1, z0 = R(), X(u0), X(u1), Z(y0, d), Z(y1, d)
    fr, n = struct('#39434f'), max(2, round((X(u1) - X(u0)) / bay_))
    tones = [emit(c, k, k) for c, k in ((lit, e), (shade(lit, .2), e * 1.15), (shade(lit, -.3), e * .65), (hexmix(lit, '#ffffff', .35), e * 1.05))] if lit else [glass('#8898a4', .3)]
    g.box(x0, x1, d + .03, d + .8, z0 - .45, z1, liner())
    g.box(x0 - .05, x1 + .05, d - .05, d + .06, z0 - .12, z0 + .02, fr)
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        g.box(x - .04, x + .04, d - .03, d + .05, z0, z1, fr)
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n + .04, x0 + (x1 - x0) * (i + 1) / n - .04
        if r.random() < louvre:
            z = z0 + .03
            while z < z1 - .05:
                g.prism([(d - .05, z), (d + .01, z + .07), (d + .02, z + .07), (d - .04, z)], a, b, tin(color, .5, h=9.))
                z += .085
        else:
            k = max(2, round((b - a) / .3))
            for j in range(k):
                g.quad(a + (b - a) * j / k + .012, a + (b - a) * (j + 1) / k - .012, z0 + .03, z1 - .03, d + .015, r.choice(tones))
            g.box(a, b, d - .01, d + .012, (z0 + z1) / 2 - .012, (z0 + z1) / 2 + .012, fr)
    skin(g, x0 - .12, x1 + .12, (d - .2, z1 + .01), (d + .55, z1 + .22), tin(shade(color, -.15), .5, h=2.5, gz=-9.), .16, .035)
    g.box(x0 - .1, x1 + .1, d - .19, d + .5, z1 - .03, z1 + .0, liner())
    for x in (x0 - .12, x1 + .12):
        g.prism([(d - .22, z1 - .04), (d + .55, z1 + .16), (d + .55, z1 + .26), (d - .22, z1 + .05)], x - .03, x + .03, fr)
    for i in range(smoke):
        x = x0 + (x1 - x0) * (i + .6) / (smoke + .2)
        z = z1 + .2
        g.lathe([(.15, -.1), (.15, .30), (.24, .32), (.24, .42), (.06, .54), (0, .54)], x, d + .5, z, galv(), 14)
        K.add_ambient('smoke', U(x), SY(z + .6, d + .5), rate=.6)


def flue(K, g, u, y, d=1.5, h=2.4, r=.17, smoke=.6, stays=True, cap='cone', color='#4a4650'):
    """steel chimney on a roof: y = roof line where it comes through (depth d), h metres high, wire stays, smoke. cap cone, open or hood"""
    x, z, m = X(u), Z(y, d), metal(color, .55, .38, .7, .3)
    g.lathe([(r * 1.9, -.12), (r * 1.7, .02), (r * 1.05, .22), (r, .24), (r, h * .5), (r * 1.12, h * .5), (r * 1.12, h * .5 + .05), (r, h * .5 + .05), (r, h), (r * .8, h), (r * .8, h - .3)], x, d, z, m, 14)
    if cap == 'cone':
        for k in range(3):
            a = k * 2.094 + .4
            g.box(x + r * .9 * math.cos(a) - .012, x + r * .9 * math.cos(a) + .012, d + r * .9 * math.sin(a) - .01, d + r * .9 * math.sin(a) + .01, z + h, z + h + .16, m)
        g.lathe([(r * 1.7, h + .13), (r * 1.6, h + .16), (.02, h + .16 + r * 1.2), (0, h + .16 + r * 1.2)], x, d, z, m, 14)
    elif cap == 'hood':
        g.tube([(x, d, z + h - .05), (x + r * .6, d, z + h + r * 1.4), (x + r * 2.4, d, z + h + r * 1.6)], r * .98, m, 12)
    if stays:
        for sd in (-1, 1):
            g.wire((x + sd * r, d, z + h * .72), (x + sd * h * .55, d + .2, z - .05), .03, .007)
        g.lathe([(r + .02, h * .70), (r + .02, h * .75)], x, d, z, iron(), 14)
    if smoke:
        K.add_ambient('smoke', U(x) + (r * 60 if cap == 'hood' else 0), SY(z + h + .35, d), rate=smoke)


def canopy(f, u0, u1, y, out=1.0, drop=.24, color=None, lamps=1, power=60, label=None, light_='#ffd9a0'):
    """ribbed canopy on steel brackets over a door; y = its line on the wall. label = painted on the front edge"""
    g, d, x0, x1, z = f.g, f.d, X(u0), X(u1), f.z(y)
    c = color or (shade(f.color, .08) if isinstance(f, Shed) else '#6a7680')
    fr, a = f.trim, (d - out, z - drop)
    skin(g, x0, x1, a, (d - .01, z), tin(c, .55, h=9.), .16, .032)
    h = .22 if label else .11
    g.box(x0 - .02, x1 + .02, d - out - .03, d - out + .02, z - drop - h + .03, z - drop + .035, fr if not label else paint('#d8cdb0', .5, .5, .7, under=RUSTY))
    n = max(2, round((x1 - x0) / 1.7) + 1)
    for i in range(n):
        x = x0 + .08 + (x1 - x0 - .16) * i / (n - 1)
        g.tube([(x, d, z - .05), (x, d - out + .05, z - drop - .05)], .028, fr, 6)
        g.tube([(x, d, z - .85), (x, d - out * .72, z - drop - .02)], .024, fr, 6)
        g.box(x - .05, x + .05, d - .03, d, z - .95, z + .02, fr)
    if label:
        _t(label, (x0 + x1) / 2, z - drop - .07, .13, '#2a2430', y=d - out - .035, wear=.5)
    for i in range(lamps):
        x = x0 + (x1 - x0) * (i + .5) / lamps
        g.lathe([(.10, 0), (.10, -.03), (.0, -.10)], x, d - out * .5, z - drop * .5 - .06, emit(light_, 20, 4.5), 10)
        g.lathe([(.12, .02), (.11, -.02)], x, d - out * .5, z - drop * .5 - .06, iron(), 10)
        if power:
            geo.light('POINT', (x, d - out * .55, z - drop * .5 - .30), power, light_, .08)


def barleaf(g, x, y, w, h, ang=0., mat=None, side=1, plate_=.5, spears=True, gap=.155):
    """one leaf of an iron bar gate in metres: hinge at (x, y), w long towards side (1 = right), h high; ang = degrees it is swung away into the yard"""
    m, n0 = mat or struct('#3a4654', .5), len(g.v)
    a, b = sorted((x, x + side * w))
    for p in (a + .03, b - .03):
        g.box(p - .035, p + .035, y - .035, y + .035, .07, h + .02, m)
    for z in (.10, h * .48, h - .12):
        g.box(a, b, y - .025, y + .025, z - .03, z + .03, m)
    n = max(3, round(w / gap))
    for i in range(1, n):
        p = a + w * i / n
        top = h + (.12 if spears else 0.)
        g.tube([(p, y, .1), (p, y, top)], .013, m, 5)
        if spears:
            g.lathe([(0, .13), (.026, .03), (.012, 0)], p, y, top - .02, m, 5)
    if plate_:
        g.box(a + .05, b - .05, y - .015, y - .005, .12, .12 + plate_, tin('#4e5a68', .6, h=9.))
    p0, p1 = (x + side * .06, .14), (x + side * (w - .06), h * .46)
    _bar(g, p0, p1, y - .032, y - .018, .05, m)
    g.box(x + side * w - .10, x + side * w + .10, y - .05, y + .05, h * .48 - .10, h * .48 + .10, m)
    g.turn(math.radians(ang) * side, x, y, n0)


def _arc_text(t, xc, line, h, mat, font_, y, gap=1.):
    """single letters standing on the curve line(x) -> z"""
    f, k = art2d.font(font_, 100), h * 1.38 / 100 * gap
    x = xc - f.getlength(t) * k / 2
    for i, c in enumerate(t):
        w = f.getlength(t[:i + 1]) - f.getlength(t[:i])
        if c != ' ':
            m = x + w * k / 2
            text(c, m, line(m), h, mat, font_, y=y, ext=.018, bev=.004, rot=-math.atan((line(m + .05) - line(m - .05)) / .1))
        x += w * k


def works_gate(K, u0=10, u1=290, y0=48, label='BELLWETHER IRONWORKS', open=(0., 58.), pier=30, y1=66, mat=None, power=70, leaves=True, h=.42, d=-.05):
    """main gate of a works: two piers, a lattice arch with raised letters (its crown at screen line y0), bar leaves. open = degrees each leaf is
    swung in, y1 = top of the piers. What lies behind it is up to the room"""
    g, r, m = G('works gate'), R(), mat or brick('#8a4438', '#6a3630', soot=.0)
    cap, I = stone('#a89c92'), struct('#33404e', .5)
    zp = Z(y1, d - .38)
    xs = ((X(u0), X(u0 + pier)), (X(u1 - pier), X(u1)))
    for i, (a, b) in enumerate(xs):
        g.box(a, b, d - .38, d + .5, 0, zp - .2, m)
        g.box(a - .06, b + .06, d - .44, d + .56, 0, .42, cap)
        g.box(a - .05, b + .05, d - .43, d + .55, zp - 1.05, zp - .93, cap)
        g.box(a - .09, b + .09, d - .47, d + .59, zp - .2, zp, cap)
        g.lathe([(.60, 0), (.10, .26), (0, .26)], (a + b) / 2, d + .06, zp, cap, 4)
        n0 = len(g.v) - 12
        g.turn(math.pi / 4, (a + b) / 2, d + .06, n0)
        x = (a + b) / 2
        g.tube([(x, d - .38, zp - .62), (x, d - .62, zp - .52), (x, d - .62, zp - .62)], .018, I, 6)
        g.lathe([(.15, 0), (.05, .11), (0, .12)], x, d - .62, zp - .72, paint('#2f5a4c', .5, .4, .6), 14)
        g.ball(x, d - .62, zp - .74, .07, emit('#ffd090', 18, 4.2), 10)
        if power:
            geo.light('POINT', (x, d - .85, zp - .86), power, '#ffb868', .07)
            K.glow(U(x), SY(zp - .74, d - .62), 24, '#ffc070', .16)
    xa, xb = xs[0][1], xs[1][0]
    xc, hw = (xa + xb) / 2, (xb - xa) / 2
    zc = Z(y0, d)
    rise, tall = min(.62, hw * .16), .84
    hi = lambda x: zc - rise * ((x - xc) / hw) ** 2
    lo = lambda x: hi(x) - tall
    n = 18
    q = [xa + (xb - xa) * k / n for k in range(n + 1)]
    for fn, t in ((hi, .045), (lo, .05)):
        g.tube([(x, d, fn(x)) for x in q], t, I, 7)
    g.sheet(lambda u, v: (xa + (xb - xa) * u, d - .03, lo(xa + (xb - xa) * u) + .17 + (tall - .30) * v), n, 1, paint('#2e3844', .5, .45, .7, under=RUSTY), False)
    for k in range(n):                                                      # lacing below and above the name plate
        a, b = q[k], q[k + 1]
        s0, s1 = (lo(a) + .02, lo(b) + .17) if k % 2 else (lo(a) + .17, lo(b) + .02)
        g.tube([(a, d, s0), (b, d, s1)], .016, I, 5)
        g.tube([(a, d, hi(a) - .13), (a, d, hi(a))], .016, I, 5)
        _riv(g, a + .06, d - .032, lo(a) + .23, .016, steel())
        _riv(g, a + .06, d - .032, hi(a) - .19, .016, steel())
    _arc_text(label, xc, lambda x: (hi(x) + lo(x)) / 2 + .02, h, paint('#e8d8b0', .45, .45, .5, under='#6a5a50'), 'AlfaSlabOne-Regular.ttf', d - .055, min(1.12, (xb - xa - .7) / max(.1, art2d.font('AlfaSlabOne-Regular.ttf', 100).getlength(label) * h * 1.38 / 100)))
    z = hi(xc)                                                              # hammer and cog on the crown
    g.ring(xc, 0, z + .30, .17, .25, d - .04, d + .04, I, 22)
    for k in range(9):
        a = k * 2 * math.pi / 9
        _bar(g, (xc + .24 * math.cos(a), z + .30 + .24 * math.sin(a)), (xc + .32 * math.cos(a), z + .30 + .32 * math.sin(a)), d - .035, d + .035, .08, I)
    _bar(g, (xc - .11, z + .16), (xc + .10, z + .42), d - .05, d - .01, .035, brass())
    _bar(g, (xc + .0, z + .47), (xc + .17, z + .33), d - .07, d + .01, .09, brass())
    if leaves:
        zl, w = Z(100, d), (xb - xa) / 2 - .06
        for i, sd in enumerate((1, -1)):
            barleaf(g, (xa if sd > 0 else xb) + sd * .05, d + .1, w, zl, open[i], I, sd)
        if min(open) < 5:                                                   # the chain hangs from the shut leaf
            links(g, [(xc - .04, d + .03, zl * .5), (xc + .06, d - .02, zl * .5 - .22), (xc + .02, d, zl * .5 - .60)], .035)
    return g.build()


def links(g, pts, r=.035, mat=None, gap=.72):
    """a chain of real links through points in metres; r = half length of a link"""
    m = mat or metal('#6a6a72', .4, .4, .5)
    P = [Vector(p) for p in pts]
    L = [0.]
    for a, b in zip(P, P[1:]):
        L.append(L[-1] + (b - a).length)
    step, k, t = r * 2 * gap, 0, 0.
    while t < L[-1] - 1e-6:
        i = max(q for q in range(len(P) - 1) if L[q] <= t + 1e-9)
        s = (t - L[i]) / max(1e-6, L[i + 1] - L[i])
        c, dr = P[i].lerp(P[i + 1], s), (P[i + 1] - P[i]).normalized()
        sd = dr.cross(Vector((0, 1, 0)))
        sd = sd.normalized() if sd.length > .1 else Vector((1, 0, 0))
        w = sd if k % 2 == 0 else dr.cross(sd).normalized()
        g.tube([c + dr * (r * math.cos(a)) + w * (r * .62 * math.sin(a)) for a in (q * math.pi / 3 for q in range(7))], r * .24, m, 5, False)
        t += step
        k += 1


# ------------------------------------------------------------------------------------------------- signs of a works
SIGNS = {                                                                   # name: (kind, line, line ...)
    'voltage': ('danger', 'HIGH VOLTAGE', 'KEEP YOUR HANDS'),
    'hat': ('first', 'WEAR YOUR HAT', 'HEADS ARE NOT CAST'),
    'load': ('danger', 'NEVER STAND', 'UNDER A LOAD'),
    'crane': ('caution', 'CRANE', 'OVERHEAD'),
    'scrap': ('danger', 'SCRAP YARD', 'KEEP OUT'),
    'trucks': ('caution', 'LIFT TRUCKS', 'THEY WILL NOT STOP'),
    'clear': ('caution', 'KEEP CLEAR', 'DAY AND NIGHT'),
    'gate': ('danger', 'FLOOD GATE', 'KEEP CLEAR'),
    'entry': ('notice', 'NO ENTRY', 'STAFF ONLY'),
    'smoke': ('notice', 'NO SMOKING', 'THE CHIMNEY DOES IT'),
    'gloves': ('first', 'HOT IRON LOOKS', 'LIKE COLD IRON'),
    'water': ('danger', 'DEEP WATER', 'NO SWIMMING'),
    'dog': ('caution', 'BEWARE OF DOG', 'HE IS UNION'),
    'mask': ('first', 'EARS ON', 'BEFORE THE HAMMER'),
    'tea': ('notice', 'TEA AT TEN', 'NOT AT FIVE TO'),
    'fence': ('danger', 'BEWARE', 'THIS FENCE BITES'),
}


@art2d.cached
def _sign(kind, *t):
    w, h = 300, 214
    bg, hd, hc, word = {'danger': ('#ece8dc', '#1c1a22', '#f4efe4', 'DANGER'), 'caution': ('#e8b638', '#1c1a22', '#e8b638', 'CAUTION'),
                        'notice': ('#ece8dc', '#24508c', '#f4efe4', 'NOTICE'), 'first': ('#ece8dc', '#2a6a48', '#f4efe4', 'SAFETY FIRST')}[kind]
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((5, 5, w - 6, h - 6), 12, outline='#1c1a22', width=4)
    d.rounded_rectangle((12, 12, w - 13, 86), 8, fill=hd)
    if kind == 'danger':
        d.ellipse((34, 15, w - 35, 83), fill='#c8302e', outline='#f4efe4', width=4)
    art2d.line(d, word, 'BarlowCondensed-Bold.ttf', 60, 11 if kind != 'first' else 17, hc, w)
    art2d.line(d, t[0], 'BarlowCondensed-Bold.ttf', 56, 88, '#1c1a22', w)
    if len(t) > 1:
        art2d.line(d, t[1], 'BarlowCondensed-Bold.ttf', 38, 150, '#1c1a22', w)
    return im


def notice(g, name, u, y, w=.62, d=0., rot=None, kind=None, lines=None):
    """enamel safety plate on the wall, screwed on and never straight. name = one of SIGNS, or kind (danger, caution, notice, first) with lines=(..) of your own"""
    r, x, z, h = R(), X(u), Z(y, d), w * .713
    a = r.uniform(-.03, .03) if rot is None else rot
    n0 = len(g.v)
    g.box(x - w / 2 - .008, x + w / 2 + .008, d - .014, d, z - h / 2 - .008, z + h / 2 + .008, metal('#a8a49c', .5, .3, .5))
    _roll(g, a, x, z, n0)
    p = _sign(kind, *lines) if lines else _sign(*SIGNS[name])
    ob = geo.card(p, x, z, w, h, y=d - .017, rot=a, rough=.4, fade=.12, name='card sharp')
    for sx in (-1, 1):
        for sz in (-1, 1):
            _riv(g, x + sx * (w / 2 - .035), d - .017, z + sz * (h / 2 - .035), .010, steel())
    return ob


@art2d.cached
def _days(n, head):
    w, h = 340, 230
    im = Image.new('RGBA', (w, h), '#2a5a46')
    d = ImageDraw.Draw(im)
    d.rectangle((6, 6, w - 7, h - 7), outline='#e8e0cc', width=4)
    art2d.line(d, head[0], 'BarlowCondensed-Bold.ttf', 54, 10, '#f0e8d4', w)
    art2d.line(d, head[1], 'BarlowCondensed-Bold.ttf', 34, 66, '#f0e8d4', w)
    d.rectangle((w / 2 - 62, 110, w / 2 + 62, h - 16), fill='#1e2226', outline='#c8b890', width=5)
    q = Image.new('L', (w, h), 0)
    if n:
        ImageDraw.Draw(q).text((w / 2 - 2, 161), str(n), font=art2d.font('PermanentMarker-Regular.ttf', 88), fill=235, anchor='mm')
    else:                                                                   # a round chalk nought, gone over twice
        for k in (0, 5):
            ImageDraw.Draw(q).ellipse((w / 2 - 28 + k, 126 + k / 2, w / 2 + 26 + k / 2, 200 - k), outline=235, width=9)
    im.paste(Image.new('RGBA', (w, h), '#f4f0e8'), (0, 0), q)
    return im


def accident_board(g, u, y, days=0, w=.9, d=0., head=('DAYS SINCE', 'THE LAST ACCIDENT')):
    """the board nobody likes to look at: days since the last accident, the number in chalk"""
    x, z, h = X(u), Z(y, d), w * .676
    g.box(x - w / 2 - .035, x + w / 2 + .035, d - .03, d, z - h / 2 - .035, z + h / 2 + .035, wood('#8a6a48', .7, .7, .7))
    geo.card(_days(days, head), x, z, w, h, y=d - .034, rough=.6, fade=.08, name='card sharp')
    g.box(x - .2, x + .2, d - .09, d - .02, z - h / 2 - .02, z - h / 2 + .0, wood('#8a6a48', .7, .7, .7))
    g.box(x - .12, x - .06, d - .07, d - .05, z - h / 2, z - h / 2 + .018, flat('#f0ece4'))


@art2d.cached
def _dial(h, m, face, ring):
    n = 260
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    d, c = ImageDraw.Draw(im), n / 2
    d.ellipse((2, 2, n - 3, n - 3), fill=face, outline=ring, width=8)
    for k in range(60):
        a = k * math.pi / 30
        r0 = 92 if k % 5 == 0 else 104
        d.line((c + r0 * math.sin(a), c - r0 * math.cos(a), c + 112 * math.sin(a), c - 112 * math.cos(a)), fill='#1c1a22', width=7 if k % 5 == 0 else 2)
    f = art2d.font('BarlowCondensed-Bold.ttf', 40)
    for k in range(1, 13):
        a = k * math.pi / 6
        d.text((c + 74 * math.sin(a), c - 74 * math.cos(a)), str(k), font=f, fill='#1c1a22', anchor='mm')
    for a, q, w in (((h % 12 + m / 60) * math.pi / 6, 56, 12), (m * math.pi / 30, 94, 7)):
        d.line((c - 14 * math.sin(a), c + 14 * math.cos(a), c + q * math.sin(a), c - q * math.cos(a)), fill='#1c1a22', width=w)
    d.ellipse((c - 9, c - 9, c + 9, c + 9), fill='#1c1a22')
    return im


def works_clock(g, u, y, r=.34, time=(3, 40), d=0., lit=0., double=False):
    """round works clock (stopped at 3:40, the hour of the walkout). lit 0..1 = its face shines; double = on a bracket, seen from the yard"""
    x, z, yy = X(u), Z(y, d), d - (.10 if not double else .5)
    fr = struct('#2f3a36', .4)
    g.lathe([(r * 1.08, .10), (r * 1.08, -.02), (r * 1.0, -.045), (r * .94, -.03), (r * .94, .0)], x, yy, z, fr, 28, 'y')
    if double:
        g.tube([(x, d, z + r * 1.5), (x, yy, z + r * 1.5), (x, yy, z + r)], .03, fr, 8)
        g.tube([(x, d, z + r * 2.1), (x, yy * .6 + d * .4, z + r * 1.52)], .018, fr, 6)
        g.lathe([(r * 1.08, .10), (0, .10)], x, yy, z, fr, 28, 'y')
    geo.card(_dial(time[0], time[1], '#ece4cc', '#2f3a36'), x, z, r * 1.92, r * 1.92, y=yy - .012, rough=.3, glow=lit, fade=.06, name='card sharp')


def time_clock(g, u, y=186, d=0., racks=2, name='CLOCK IN'):
    """time clock with its two racks of cards: IN is nearly empty, OUT is full. y = middle line"""
    r, x, z, W = R(), X(u), Z(y, d), wood('#7a5638', .6, .5, .6)
    g.box(x - .17, x + .17, d - .20, d, z - .30, z + .34, W)
    g.slab([(x - .19, z + .34), (x + .19, z + .34), (x, z + .44)], d - .21, d, W)
    geo.card(_dial(3, 40, '#ece4cc', '#8a6a3a'), x, z + .13, .27, .27, y=d - .206, name='card sharp')
    g.box(x - .10, x + .10, d - .23, d - .19, z - .20, z - .10, steel())
    g.box(x - .06, x + .06, d - .235, d - .228, z - .155, z - .145, flat('#16141a'))
    geo.card(art2d.label(name, '#2a4a3a', '#e8d8a8'), x, z + .53, .36, .10, y=d - .02, name='card sharp')
    for i, sd in enumerate((-1, 1)[:racks]):
        a = x + sd * .52
        g.box(a - .22, a + .22, d - .06, d, z - .42, z + .40, W)
        for q in range(7):
            zz = z - .38 + q * .11
            g.box(a - .20, a + .20, d - .085, d - .05, zz, zz + .035, W)
            for c in range(3):
                if r.random() < (.22 if i == 0 else .9):
                    b = a - .13 + c * .13
                    g.box(b - .045, b + .045, d - .075, d - .062, zz + .02, zz + .10 + r.uniform(0, .02), flat(r.choice(['#e8dcc0', '#e0d0a8', '#d8c8b0'])))
        geo.card(art2d.label('IN' if i == 0 else 'OUT', '#e8dcc0', '#2a2430'), a, z + .47, .18, .08, y=d - .02, name='card sharp')


def gatehouse(K, name, u0=174, u1=226, y=150, d=-.26, color='#8a4a3c', lit=True, who='townb', label='GATE', power=70, stove=True, boom=0):
    """gatekeeper's hut: brick below, window all round, keys and a kettle inside, somebody who writes everything down. boom = -1 / 1: striped barrier arm at that side"""
    g, r = G('hut ' + name), R()
    x0, x1, zt, dp = X(u0), X(u1), Z(y, d), 1.7
    w, zs = x1 - x0, .98
    BR, fr, W = brick(color, shade(color, -.2), grime=.8), struct('#3f5a52', .4), wood('#6a4a34')
    door = w > 2.9
    xw = x1 - (1.05 if door else 0.)
    g.holes(x0, x1, 0, zs, [(xw, x1 - .1, 0, zs)] if door else [], d, d + .16, BR)
    g.box(x0 - .05, x1 + .05, d - .06, d + .2, 0, .12, concrete('#8a868a', .9, 0))
    g.box(x0 - .06, xw + .04, d - .12, d + .1, zs, zs + .06, W)
    n = max(2, round((xw - x0) / .62))
    for i in range(n + 1):
        x = x0 + .03 + (xw - x0 - .06) * i / n
        g.box(x - .035, x + .035, d, d + .1, zs + .06, zt - .16, fr)
    g.box(x0, xw, d + .01, d + .09, zs + (zt - zs) * .72, zs + (zt - zs) * .72 + .05, fr)
    g.quad(x0 + .03, xw - .03, zs + .06, zt - .16, d + .05, glass(refl=.09, dirt=.1))
    g.box(x0 - .20, x1 + .20, d - .32, d + dp, zt - .16, zt - .04, paint('#46525f', .5, .4, .7, under=RUSTY))
    g.box(x0 - .17, x1 + .17, d - .29, d + dp, zt - .04, zt + .02, tar())
    for a, b in ((x0, x0 + .06), (x1 - .06, x1)):
        g.box(a, b, d + .1, d + dp, 0, zt - .16, BR)
    g.box(x0, x1, d + dp - .1, d + dp, 0, zt - .1, roomwall('#c8a878', '#ffc070', 1.5 if lit else .1, zs - .2, zt))
    g.box(x0, x1, d + .1, d + dp, -.02, .01, wood('#5a4030'))
    yb = d + dp - .1
    for q in range(5):                                                      # keys on their hooks, a calendar, a clipboard
        x = x0 + w * (.16 + .09 * q)
        g.box(x - .014, x + .014, yb - .02, yb, zt - 1.12 - .03 * (q % 2), zt - .98, brass())
    g.box(x0 + w * .10, x0 + w * .58, yb - .015, yb, zt - .98, zt - .94, W)
    geo.card(art2d.bill((('JUNE', 'BebasNeue-Regular.ttf', 60, 16, '#c8302e'), ('30', 'AlfaSlabOne-Regular.ttf', 120, 100, '#1c1420'))), x0 + w * .78, zt - 1.06, .24, .33, y=yb - .01, glow=.3, name='card sharp')
    g.box(x0 + .08, xw - .08, d + .16, d + .5, zs - .04, zs, W)              # desk: lamp, mug, ledger, telephone
    g.lathe([(.05, 0), (.012, .02), (.012, .20), (.10, .20), (.05, .30), (0, .30)], x0 + .24, d + .3, zs, paint('#2f6a4c'), 12)
    g.box(x0 + w * .42, x0 + w * .42 + .26, d + .2, d + .38, zs, zs + .03, flat('#e8dcc0'))
    g.lathe([(.035, 0), (.035, .08), (.03, .08), (.03, .02)], xw - .22, d + .28, zs, flat('#c8d0d4', .3), 10)
    if lit:
        living(name, who, x0 + (xw - x0) * .58, d + .75, .12, anim='talk', clip=(u0 + 1, U(xw) - 1, SY(zt - .16, d) + 1, SY(zs, d) - 1), wait=[3, 9], dress=4)
        geo.light('POINT', (x0 + w * .4, d + .55, zt - .34), power, '#ffc27a', .12)
        K.glow((u0 + u1) / 2, SY(1.5, d), w * 26, '#ffc27a', .12)
    if door:
        a, b = xw + .06, x1 - .12
        g.box(a, b, d + .06, d + .11, .02, 2.02, paint('#3f6a5e', .45, .45, .7, under='#8a7a60'))
        g.box(a + .12, b - .12, d + .05, d + .07, 1.15, 1.8, emit('#ffc070', 2.4, 1.3) if lit else flat('#2a2838', .2))
        g.ball(b - .1, d + .04, 1.0, .03, brass(), 8)
        g.box(a - .06, a, d - .02, d + .12, 0, zt - .16, fr)
        g.box(b, b + .08, d - .02, d + .12, 0, zt - .16, fr)
        g.box(a, b, d + .03, d + .12, 2.04, zt - .16, BR)
    if stove:
        flue(K, g, U(x1 - .32), SY(zt, d + .8), d + .8, .8, .07, .35, False)
    if label:
        lw = min(.8, w * .5)
        g.box((x0 + xw) / 2 - lw / 2, (x0 + xw) / 2 + lw / 2, d - .36, d - .32, zt - .155, zt + .05, paint('#e8dcc0', .5, .4, .6))
        _t(label, (x0 + xw) / 2, zt - .05, .13, '#2a2430', 'BebasNeue-Regular.ttf', y=d - .363, wear=.2)
    if boom:
        bx = (x1 + .28) if boom > 0 else (x0 - .28)
        g.box(bx - .13, bx + .13, d - .12, d + .14, 0, 1.02, paint('#c8a63a', .5, .5, .8, under=RUSTY))
        a = math.radians(72)
        n0 = len(g.v)
        for k in range(9):
            g.box(bx + boom * (.15 + k * .42), bx + boom * (.15 + (k + 1) * .42), d - .17, d - .12, .93, 1.03, paint('#c8302e' if k % 2 else '#ece6da', .5, .3, .5))
        g.box(bx - boom * .62, bx - boom * .15, d - .19, d - .10, .86, 1.10, iron())
        g.box(bx - boom * .2, bx + boom * .2, d - .165, d - .125, .95, 1.01, steel())
        _roll(g, a * boom, bx, .98, n0)
    g.build()
    return zt


# ================================================================================================= halls from inside
def hall_light(K, top='#7c90b8', horizon='#5e6880', bottom='#4a4450', k=1.5, key='#b4c6ea', power=1.5, d=(.7, .9, -1.15)):
    """light rig of a closed hall: cool air from all sides and one very soft key as if from roof lights. Use it as light(K) of a room; the warm lamps come on top"""
    rig.sky(top, horizon, bottom, k)
    geo.sun(d, power, key, 24.)


def _seg(fn, z0, z1, mat, guard, stripe=None):
    """one vertical thing in two paints: striped up to `guard`, then its own colour"""
    if guard:
        fn(z0, guard, stripe or hazard())
        fn(guard, z1, mat)
    else:
        fn(z0, z1, mat)


def column(g, u, y=-28, style='plate', d=0., w=.44, dp=.36, color='#4c5a68', no=None, guard=1.1, foot=True):
    """steel column of a hall, floor to screen line y. style plate (riveted), lattice (laced bars), round (cast iron), concrete. no = painted number, guard = height of the striped foot (0 = none)"""
    x, yf, m, sm = X(u), d - dp, struct(color, .4), steel()
    a, b, z1, z0 = x - w / 2, x + w / 2, Z(y, d - dp), 0.
    if foot:
        g.box(a - .13, b + .13, yf - .12, d, 0, .09, concrete('#8a868a', .9, 0))
        g.box(a - .07, b + .07, yf - .06, d, .09, .125, m)
        for q in (a - .035, b + .035):
            g.lathe([(.022, 0), (.022, .03), (.010, .03), (.010, .06), (0, .06)], q, yf - .03, .125, sm, 6)
        z0 = .125
    if style == 'plate':
        def part(za, zb, mm):
            for e in (a, b - .045):
                g.box(e, e + .045, yf, d, za, zb, mm)
            g.box(a + .045, b - .045, yf + .13, yf + .16, za, zb, mm)
            for e in (a + .045, b - .12):
                g.box(e, e + .075, yf + .115, yf + .131, za, zb, mm)
            z = za + .08
            while z < zb - .03:
                for e in (a + .082, b - .082):
                    _riv(g, e, yf + .115, z, .017, mm)
                z += .17
        _seg(part, z0, z1, m, guard)
        z = 1.5
        while z < z1:
            g.box(a + .045, b - .045, yf + .02, yf + .13, z, z + .03, m)
            z += 1.6
        if no:
            _t(no, x, 1.98, .20, '#e8dcc0', 'StardosStencil-Bold.ttf', y=yf + .126, wear=.5)
    elif style == 'lattice':
        def part(za, zb, mm):
            for e, q in ((a, a), (b - .09, b - .02)):
                g.box(e, e + .09, yf, yf + .018, za, zb, mm)
                g.box(q, q + .02, yf + .018, d - .02, za, zb, mm)
                g.box(e, e + .09, d - .04, d - .02, za, zb, mm)
            n, st_ = max(1, round((zb - za) / (w * .95))), 0
            for k in range(n):
                p, q = za + (zb - za) * k / n, za + (zb - za) * (k + 1) / n
                l, r_ = (a + .045, b - .045) if k % 2 else (b - .045, a + .045)
                _bar(g, (r_, p), (l, q), d - .045, d - .035, .05, mm)
                _bar(g, (l, p), (r_, q), yf - .012, yf, .055, mm)
                for e in (l, r_):
                    _riv(g, e, yf - .012, p if e == l else q, .018, mm)
        _seg(part, z0, z1, m, guard)
        z = guard + .1 if guard else 1.2
        g.box(a, b, yf - .02, yf, z, z + .32, m)
        for e in (a + .04, b - .04):
            for q in (z + .05, z + .27):
                _riv(g, e, yf - .02, q, .017, sm)
        if no:
            _t(no, x, z + .16, .19, '#e8dcc0', 'StardosStencil-Bold.ttf', y=yf - .024, wear=.5)
    elif style == 'round':
        r, yy = w / 2, d - dp / 2
        _seg(lambda za, zb, mm: g.lathe([(r * .86, za), (r * .78, zb)], x, yy, 0, mm, 18), z0 + .22, z1, m, guard)
        g.lathe([(r * 1.25, z0), (r * 1.25, z0 + .08), (r * 1.0, z0 + .14), (r * .86, z0 + .24)], x, yy, 0, m, 18)
        for z in (z1 - .75, 3.1):
            if 1.3 < z < z1:
                g.lathe([(r * .8, 0), (r * 1.1, .03), (r * 1.1, .07), (r * .8, .10)], x, yy, z, m, 18)
        g.lathe([(r * .8, 0), (r * .95, .12), (r * 1.5, .30), (r * 1.6, .36), (r * 1.6, .44), (0, .44)], x, yy, z1 - .44, m, 18)
        for sd in (-1, 1):
            g.slab([(x + sd * r * .7, z1 - .62), (x + sd * (r + .34), z1 - .06), (x + sd * r * .7, z1 - .06)][::sd], yy - .03, yy + .03, m)
        if no:
            _t(no, x, 1.95, .20, '#e8dcc0', 'StardosStencil-Bold.ttf', y=yy - r * .86 - .008, wear=.4)
    else:
        cm = concrete(color if color != '#4c5a68' else '#8b888a', .9, 0)
        _seg(lambda za, zb, mm: g.box(a, b, yf, d, za, zb, mm), 0, z1, cm, guard)
        for sd in (-1, 1):
            g.box(a - .012 if sd < 0 else b - .03, a + .03 if sd < 0 else b + .012, yf - .012, yf + .05, 0, 1.35, sm)
        r = R()
        zc = r.uniform(1.8, 2.8)                                            # a corner knocked off, the bars show
        g.slab([(b - .13, zc), (b + .002, zc - .1), (b + .002, zc + .42), (b - .06, zc + .30)], yf - .006, yf + .02, flat('#5a5256', .95))
        for q in (.03, .08):
            g.tube([(b - q, yf - .004, zc - .02), (b - q, yf - .004, zc + .3)], .010, flat(RUSTY), 5)
        if no:
            _t(no, x, 2.05, .34, '#e8dcc0', 'StardosStencil-Bold.ttf', y=yf - .004, wear=.6)


def truss(g, u0, u1, y, h=.95, d=-.12, kind='warren', color='#46525f', n=None, rise=.9):
    """roof truss along the picture, upper chord at screen line y, h metres high. kind warren, pratt, bow (curved top) or fink (pitched, rise metres at the middle)"""
    x0, x1, z1, m = X(u0), X(u1), Z(y, d), struct(color, .5)
    n = n or max(2, round((x1 - x0) / (h * 1.05)))
    n += n % 2
    t = lambda x: abs(2 * (x - x0) / (x1 - x0) - 1)
    hi = (lambda x: z1 + (rise * (1 - t(x) ** 2) if kind == 'bow' else rise * (1 - t(x)) if kind == 'fink' else 0.))
    z0 = z1 - h
    xs = [x0 + (x1 - x0) * k / n for k in range(n + 1)]
    for a, b in zip(xs, xs[1:]):
        _bar(g, (a, hi(a)), (b, hi(b)), d - .05, d + .05, .10, m)
        _bar(g, (a, hi(a) + .045), (b, hi(b) + .045), d - .10, d + .10, .02, m)
    g.box(x0, x1, d - .05, d + .05, z0 - .05, z0 + .05, m)
    g.box(x0, x1, d - .10, d + .10, z0 - .055, z0 - .035, m)
    for k, (a, b) in enumerate(zip(xs, xs[1:])):
        if kind == 'warren':
            c = (a + b) / 2
            _bar(g, (a, hi(a) - .04), (c, z0 + .04), d - .025, d + .015, .055, m)
            _bar(g, (c, z0 + .04), (b, hi(b) - .04), d - .015, d + .025, .055, m)
            nodes = ((c, z0), (b, hi(b)))
        else:
            dn = (a + b) / 2 < (x0 + x1) / 2
            _bar(g, (a, hi(a) - .04) if dn else (b, hi(b) - .04), (b, z0 + .04) if dn else (a, z0 + .04), d - .02, d + .02, .045, m)
            _bar(g, (b, hi(b)), (b, z0), d - .025, d + .025, .055, m)
            nodes = ((b, z0), (b, hi(b)))
        for x, z in nodes:
            s_ = 1 if z == z0 else -1
            g.slab([(x - .16, z), (x + .16, z), (x + .08, z + .17), (x - .08, z + .17)] if s_ > 0 else [(x - .08, z - .17), (x + .08, z - .17), (x + .16, z), (x - .16, z)], d - .062, d - .05, m)
            for q in (-.07, .07):
                _riv(g, x + q, d - .062, z + s_ * .07, .015, m)


def runway(g, u0, u1, y, d=-.30, h=.55, color='#4c5a68', label='SWL 10 T', stripes=True, posts=()):
    """crane girder along a wall or on columns: flanges, web with stiffeners, the rail on top at screen line y, a striped lower edge. posts = x of corbels under it"""
    x0, x1, z1, m = X(u0), X(u1), Z(y, d) - .09, struct(color, .4)
    z0 = z1 - h
    for a, b in ((z1 - .05, z1), (z0, z0 + .05)):
        g.box(x0, x1, d, d + .30, a, b, m)
    g.box(x0, x1, d + .14, d + .17, z0 + .05, z1 - .05, m)
    g.box(x0, x1, d + .10, d + .20, z1, z1 + .02, steel())
    g.box(x0, x1, d + .13, d + .17, z1 + .02, z1 + .06, steel())
    g.box(x0, x1, d + .115, d + .185, z1 + .06, z1 + .09, metal('#a8a8ac', .25, .1, .3))
    if stripes:
        g.box(x0, x1, d - .014, d, z0 - .02, z0 + .075, hazard(pitch=.30))
    x, k = x0 + .5, 0
    while x < x1 - .1:
        g.box(x - .012, x + .012, d + .02, d + .14, z0 + .05, z1 - .05, m)
        if k % 5 == 3:
            g.box(x - .25, x + .25, d + .125, d + .141, z0 + .10, z1 - .10, m)
            for q in (-.19, -.07, .07, .19):
                for w in (.16, .27, .38):
                    _riv(g, x + q, d + .125, z0 + w, .018, m)
        x, k = x + 1.0, k + 1
    if label:
        xm = x0 + min(3., (x1 - x0) * .4)
        while xm < x1 - .6:
            g.box(xm - .42, xm + .42, d + .02, d + .035, z0 + .13, z1 - .12, paint('#e8dcc0', .5, .45, .7, under=RUSTY))
            _t(label, xm, (z0 + z1) / 2, .19, '#2a2430', y=d + .015, wear=.3)
            xm += 9.
    for u in posts:
        x = X(u)
        g.prism([(d + .02, z0), (d + .02, z0 - .10), (0, z0 - .60), (0, z0)][::-1], x - .10, x + .10, m)
        g.box(x - .16, x + .16, -.02, 0, z0 - .70, z0, m)


def hook(K, name, u, y0, y1, d=-.55, swl='10T', load=None, amp=1.4, speed=.55, color='#d8a02c', ropes=4, k=1.):
    """crane hook on its ropes from screen line y0 (where it turns) down to y1; it sways. load: None, sling (steel beams), crate, magnet (scrap). k = size"""
    with grab() as o:
        g, x, z0, z1, r = G('hook ' + name), X(u), Z(y0, d), Z(y1, d), R()
        zb, W, wire, sm = z1 + .50 * k, .21 * k, metal('#3a3840', .5, .2, .4), steel()
        ht = .42 * k
        for i in range(ropes):
            q = -1 + 2 * i / max(1, ropes - 1)
            g.tube([(x + q * .17 * k, d + .03 * (i % 2), z0), (x + q * .13 * k, d + .03 * (i % 2), zb + ht * .8)], .011, wire, 5)
        pm = paint(color, .4, .45, .6, under=RUSTY)
        for yy in (d - .11 * k, d + .09 * k):
            g.slab([(x - W * .7, zb), (x + W * .7, zb), (x + W, zb + ht * .3), (x + W, zb + ht * .75), (x + W * .6, zb + ht), (x - W * .6, zb + ht), (x - W, zb + ht * .75), (x - W, zb + ht * .3)], yy, yy + .03, pm)
        g.lathe([(W * .84, -.05 * k), (W * .70, 0), (W * .84, .05 * k)], x, d, zb + ht * .58, sm, 18, 'y')
        g.lathe([(.05 * k, -.13 * k), (.05 * k, .14 * k)], x, d, zb + ht * .58, sm, 10, 'y')
        g.lathe([(.05 * k, -.131 * k), (0, -.135 * k)], x, d, zb + ht * .58, sm, 10, 'y')
        g.box(x - W * .72, x + W * .72, d - .117 * k, d - .11 * k, zb + .02, zb + ht * .26, hazard(pitch=.16))
        if swl:
            _t(swl, x, zb + ht * .84, .085 * k, '#2a2430', y=d - .114 * k, wear=.1)
        g.lathe([(.055 * k, 0), (.055 * k, -.06 * k), (.035 * k, -.07 * k), (.035 * k, -.10 * k)], x, d, zb, sm, 12)
        pts = ((0, -.08, .036), (.01, -.13, .040), (.09, -.19, .048), (.135, -.28, .056), (.10, -.38, .058), (.0, -.43, .056), (-.10, -.39, .046), (-.145, -.31, .032), (-.15, -.25, .016))
        g.tube([(x + a * k, d, zb + b * k) for a, b, _ in pts], [c * k for _, _, c in pts], metal('#5a5a62', .35, .3, .4), 9)
        q = z1 + .10 * k
        if load == 'sling':
            zt = q - .95
            for sd in (-1, 1):
                links(g, [(x, d - .02, q), (x + sd * .75, d - .02, zt + .10)], .045)
                g.tube([(x + sd * .75, d - .26, zt - .30), (x + sd * .75, d - .28, zt + .02), (x + sd * .75, d, zt + .12), (x + sd * .75, d + .24, zt + .02), (x + sd * .75, d + .22, zt - .30)], .022, wire, 5)
            for j in range(3):
                for i in range(2):
                    yy, zz = d - .22 + i * .24, zt - .28 + j * .10
                    ln = 1.35 + .1 * ((i + j) % 3)
                    for a, b, c, e in ((yy, yy + .20, zz, zz + .015), (yy, yy + .20, zz + .075, zz + .09), (yy + .09, yy + .11, zz + .015, zz + .075)):
                        g.box(x - ln, x + ln, a, b, c, e, metal('#6a5a56', .6, .8, .6, .4))
        elif load == 'crate':
            for sx in (-1, 1):
                g.tube([(x, d, q), (x + sx * .40, d - .3, q - .75)], .012, wire, 4)
                g.tube([(x, d, q), (x + sx * .40, d + .3, q - .75)], .012, wire, 4)
            props._crate(g, x, d - .36, .82, .66, .72, q - 1.40, stamp='B.I.W.')
        elif load == 'magnet':
            for a in (0, 2.09, 4.19):
                links(g, [(x, d, q), (x + .3 * math.cos(a), d + .3 * math.sin(a), q - .45)], .04)
            g.lathe([(.16, .10), (.40, .06), (.46, 0), (.46, -.14), (.40, -.18), (0, -.18)], x, d, q - .52, struct('#3a4048', .5), 22)
            for _ in range(26):
                a, rr = r.uniform(0, 6.28), .40 * math.sqrt(r.random())
                g.rbox(x + rr * math.cos(a), d + rr * math.sin(a), q - .72 - r.uniform(.05, .30), r.uniform(.05, .26), r.uniform(.03, .10), r.uniform(.03, .16), r.uniform(0, 3), metal(r.choice(['#7a5a48', '#6a6a70', '#8a5a3a', '#5a5458']), .6, .8, .5, .5))
        g.build()
    K.sprite(name, 'sway', u, y0, o, amp=amp, speed=speed)
    return o


def crane(K, name, u0, u1, y, trolley=None, hook_y=150, swl='10 T', color='#dca832', load=None, d=-.5, pendant=True, lamp=True, h=.62):
    """travelling crane seen from the side: box girder between screen x u0 and u1 (its top at line y), trolley with drum, a hook that sways, cable in loops, hand control on a cable"""
    g, x0, x1, z1, r = G('crane ' + name), X(u0), X(u1), Z(y, d), R()
    z0, m, dk = z1 - h, paint(color, .45, .5, .65, under=RUSTY), struct('#3a424c', .3)
    g.box(x0, x1, d, d + .42, z0, z1, m)
    g.box(x0, x1, d - .06, d + .48, z1, z1 + .04, m)
    g.box(x0, x1, d - .06, d + .48, z0 - .04, z0, m)
    n = max(2, round((x1 - x0) / 1.15))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        g.box(x - .03, x + .03, d - .025, d, z0, z1, m)
    for i in range(n * 6):
        x = x0 + (x1 - x0) * (i + .5) / (n * 6)
        _riv(g, x, d, z1 - .05, .014, m)
        _riv(g, x, d, z0 + .05, .014, m)
    for a, b in ((x0, x0 + .75), (x1 - .75, x1)):
        g.box(a, b, d - .032, d - .02, z0 + .02, z1 - .02, hazard())
        c = (a + b) / 2
        g.box(c - .30, c + .30, d - .10, d + .7, z0 - .42, z0 - .04, dk)     # end carriage with its wheel
        g.lathe([(.17, -.04), (.17, .04), (0, .04)], c - .12, d - .08, z0 - .44, steel(), 16, 'y')
        g.lathe([(.05, -.07), (0, -.08)], c - .12, d - .08, z0 - .44, dk, 10, 'y')
    ut = trolley if trolley is not None else u0 + (u1 - u0) * .62
    xt = X(ut)
    xl = x0 + (math.floor((xt + (-1.9 if ut > (u0 + u1) / 2 else 1.9) - x0) / (x1 - x0) * n) + .5) * (x1 - x0) / n
    text(swl, xl, (z0 + z1) / 2, .36, paint('#2a2430', .6, .45, .4, under=color), 'AlfaSlabOne-Regular.ttf', y=d - .004, ext=.001, bev=0, name='text sharp')
    g.box(xt - .55, xt + .55, d - .12, d + .5, z1 + .10, z1 + .16, dk)       # trolley: wheels, motor with fins, drum
    for sd in (-1, 1):
        g.lathe([(.10, -.03), (.10, .03), (0, .03)], xt + sd * .40, d - .06, z1 + .10, steel(), 12, 'y')
    g.lathe([(.15, 0), (.15, .42), (.10, .46), (0, .46)], xt - .52, d + .16, z1 + .33, paint('#4a6a72', .45, .4, .6), 14, 'x')
    for k in range(5):
        g.lathe([(.17, 0), (.17, .012)], xt - .46 + k * .07, d + .16, z1 + .33, paint('#4a6a72', .45, .4, .6), 14, 'x')
    g.lathe([(.20, 0), (.20, .03), (.15, .03), (.15, .44), (.20, .44), (.20, .47), (0, .47)], xt + .02, d + .16, z1 + .36, steel(), 16, 'x')
    for k in range(7):
        g.lathe([(.158, 0), (.158, .018)], xt + .09 + k * .05, d + .16, z1 + .36, rubber(), 14, 'x')
    g.box(xt - .5, xt + .5, d - .105, d - .10, z1 + .165, z1 + .20, hazard(pitch=.2))
    a = x0 + .9 if ut > (u0 + u1) / 2 else x1 - .9                            # cable that follows in loops
    k = max(2, round(abs(xt - a) / .75))
    for i in range(k):
        p, q = a + (xt - a) * i / k, a + (xt - a) * (i + 1) / k
        g.wire((p, d - .09, z0 - .06), (q, d - .09, z0 - .06), .34 * r.uniform(.8, 1.1), .018, rubber(), 8)
        g.box(p - .04, p + .04, d - .11, d - .05, z0 - .08, z0 - .02, steel())
    if pendant:
        px = xt + (.85 if ut < (u0 + u1) / 2 else -.85)
        g.tube([(px, d - .09, z0 - .05), (px + .015, d - .09, 1.75)], .013, rubber(), 5)
        g.box(px - .045, px + .045, d - .14, d - .05, 1.32, 1.75, paint('#d8a832', .4, .4, .6))
        for q, c in ((1.68, '#c8302e'), (1.58, '#2a2430'), (1.50, '#2a2430'), (1.42, '#3a8a5a')):
            g.lathe([(.02, 0), (.02, -.015), (0, -.018)], px, d - .14, q, flat(c, .4), 8, 'y')
    g.build()
    if lamp:
        beacon(K, name + '_lamp', U(xt + .44), SY(z1 + .16, d - .02), d - .02, '#ffb030', power=0)
    hook(K, name + '_hook', ut, SY(z0 - .04, d + .1), hook_y, d + .1, swl.replace(' ', ''), load)


def beacon(K, name, u, y, d=-.1, color='#ffb030', mode='blink', period=1.1, power=26, r=.075):
    """warning lamp standing on screen line y. mode blink, turn (a mirror goes round, 8 pictures), steady"""
    x, z, g = X(u), Z(y, d), G('beacon ' + name)
    g.lathe([(r * 1.35, 0), (r * 1.35, .04), (r * 1.1, .05), (r * 1.1, .07)], x, d, z, struct('#33404a'), 14)
    g.build()
    dome = [(r * 1.0, .07), (r * 1.0, .07 + r * 1.5), (r * .75, .07 + r * 2.1), (0, .07 + r * 2.4)]
    yy = SY(z + .07 + r, d)
    if mode == 'turn':
        q = G('dome ' + name)
        q.lathe(dome, x, d, z, glass(color, .10, .05, .1), 14)
        q.build()
        obs = []
        for i in range(8):
            a, o = 2 * math.pi * i / 8, G(f'turn {name}{i}')
            c = max(0., -math.sin(a))                                       # facing us it dazzles, facing away it only tints the glass
            o.lathe([(r * .9, .075), (r * .9, .07 + r * 1.6), (0, .07 + r * 2.1)], x, d + .002, z, emit(color, .8 + 5 * c, .5 + 2.6 * c), 12)
            o.ball(x + r * .4 * math.cos(a), d - r * .95 + r * .4 * abs(math.cos(a)), z + .07 + r, r * (.25 + .45 * c), emit('#fff0c8', 14, 1. + 3.4 * c), 8)
            obs.append([o.build()] + ([geo.light('SPOT', (x + r * .3 * math.cos(a), d - r * 1.3, z + .1 + r), power * 3, color, .05, spot=70)] if power else []))
            if power:
                geo.aim(obs[-1][1], (x + 2 * math.cos(a), d + 2 * math.sin(a) - .3, z - .3))

        def pose(i):
            for j, ob in enumerate(obs):
                for t in ob:
                    t.hide_render = j != i
        K.anim(name, (u - 34, u + 34, yy - 26, yy + 26) if power else (u - 6, u + 6, yy - 6, yy + 5), 8, 10, pose)
    else:
        with grab() as o:
            q = G('dome ' + name)
            q.lathe(dome, x, d, z, emit(color, 9, 3.2), 14)
            q.build()
            if power:
                geo.light('POINT', (x, d - .22, z + .12 + r), power, color, .06)
        if mode == 'blink':
            w = 34 if power else 7
            K.flicker(name, (u - w, u + w, yy - w * .8, yy + w * .8), o, 'blink', period=period, duty=.5, phase=round(R().random(), 2))
    K.glow(u, yy, 26 if power else 12, color, .2, **({} if mode == 'steady' else dict(link=name)))


def skylight(K, g, u0, u1, y0, y1, d=0., lit='#c8dcf4', e=1.5, power=90, broken=.12, shaft=.14, angle=-14, rows=2, bare=False, bake=.10):
    """roof light or high window in a hall between screen lines y0 and y1, with the shaft that falls out of it (shaft = strength in the game, bake = in the picture).
    lit None = blind with dirt. Panes are missing, boarded, mossy"""
    x0, x1, z1, z0, r = X(u0), X(u1), Z(y0, d), Z(y1, d), R()
    fr = struct('#3c4a52', .5)
    n = max(2, round((x1 - x0) / .42))
    tones = [emit(c, k, k) for c, k in ((lit, e), (shade(lit, -.2), e * .75), (hexmix(lit, '#8aa07a', .35), e * .7), (hexmix(lit, '#ffffff', .4), e * 1.15), (shade(lit, -.45), e * .42))] if lit else \
        [glass(c, .16, .12, .6, '#6a6a62') for c in ('#4a5458', '#3a4448', '#5a6058')]
    for a, b, c, q in ((x0 - .07, x0, z0 - .07, z1 + .07), (x1, x1 + .07, z0 - .07, z1 + .07), (x0, x1, z1, z1 + .07), (x0, x1, z0 - .07, z0)):
        g.box(a, b, d - .10, d, c, q, fr)
    if not bare:
        g.box(x0 - .12, x1 + .12, d - .16, d, z0 - .12, z0 - .07, fr)
    if not lit:
        g.quad(x0, x1, z0, z1, d - .004, flat('#1e2228', .9))
    for i in range(n):
        for j in range(rows):
            a, b, c, q = x0 + (x1 - x0) * i / n + .012, x0 + (x1 - x0) * (i + 1) / n - .012, z0 + (z1 - z0) * j / rows + .012, z0 + (z1 - z0) * (j + 1) / rows - .012
            k = r.random()
            if k < broken * .5:
                g.box(a - .02, b + .02, d - .05, d - .03, c - .02, q + .02, wood('#8a7050', .7, .8, .9))
            elif k < broken and lit:
                m = r.choice(tones)
                g.quad(a, b, c, q, d - .006, emit(hexmix(lit, '#ffffff', .6), e * 1.5, e * 1.5))
                g.poly([(a, d - .03, c), (b, d - .03, c), (b, d - .03, c + (q - c) * r.uniform(.2, .7)), (a + (b - a) * r.uniform(.3, .7), d - .03, c + (q - c) * r.uniform(.05, .4)), (a, d - .03, c + (q - c) * r.uniform(.3, .9))], m)
            else:
                g.quad(a, b, c, q, d - .03, r.choice(tones))
    for i in range(1, n):
        x = x0 + (x1 - x0) * i / n
        g.box(x - .012, x + .012, d - .07, d - .02, z0, z1, fr)
    for j in range(1, rows):
        z = z0 + (z1 - z0) * j / rows
        g.box(x0, x1, d - .065, d - .02, z - .012, z + .012, fr)
    if lit:
        yy = (y0 + y1) / 2
        if shaft:
            K.add_life('shaft', x=round((u0 + u1) / 2, 1), y=round(yy, 1), w=round((u1 - u0) * .95, 1), h=round(300 - yy, 1), angle=angle, color=lit, energy=shaft)
        if bake:
            beam(u0, u1, yy, 268, angle, lit, bake)
        if power:
            o = geo.light('AREA', ((x0 + x1) / 2, d - .2, (z0 + z1) / 2), power, lit, x1 - x0, None, z1 - z0)
            geo.aim(o, ((x0 + x1) / 2 - math.tan(math.radians(angle)) * 6, d - 5.5, 0))


@cached
def _beamlight(color, a, x0, x1, z0, z1, lean):
    s = Sh('beam')
    p = s.xyz(s.pos())
    t = s.ma('DIVIDE', s.sub(z1, p[2]), z1 - z0)
    u = s.ma('DIVIDE', s.sub(s.sub(p[0], x0), s.mul(t, lean)), x1 - x0)
    w = s.add(1., s.mul(t, .25))
    c = s.absv(s.ma('DIVIDE', s.sub(u, .5), w))
    n = s.noise(s.vec(s.mul(u, 5.), 0.), 1.5, 3)
    k = s.mul(s.mul(s.smooth(c, .52, .30), s.mul(s.smooth(t, 0., .06), s.smooth(t, 1., .30, .42, 1.))), s.smooth(n, .25, .6, .55, 1.))
    e = s.n('ShaderNodeEmission', {'Color': lin(color), 'Strength': 1.})
    tr = s.n('ShaderNodeBsdfTransparent')
    m = s.n('ShaderNodeMixShader')
    s.set(m.inputs[0], s.mul(s.mul(k, a), s.n('ShaderNodeLightPath').outputs[0]))
    s.t.links.new(tr.outputs[0], m.inputs[1])
    s.t.links.new(e.outputs[0], m.inputs[2])
    s.t.links.new(m.outputs[0], s.out.inputs[0])
    s.m.cycles.emission_sampling = 'NONE'
    return s.m


@cached
def _poollight(color, a, x0, x1, y0, y1, skew, nx):
    """light of a window lying on the floor: soft edges, the shadows of its bars"""
    s = Sh('pool')
    p = s.xyz(s.pos())
    v = s.ma('DIVIDE', s.sub(p[1], y0), y1 - y0)
    u = s.ma('DIVIDE', s.sub(s.sub(p[0], x0), s.mul(v, skew)), x1 - x0)
    ed = lambda t, e: s.mul(s.smooth(t, 0., e), s.smooth(t, 1., 1. - e))
    bar = lambda t, n: s.smooth(s.absv(s.sub(s.fract(s.mul(t, n)), .5)), .49, .40, .45, 1.)
    k = s.mul(s.mul(ed(u, .16), ed(v, .24)), s.mul(bar(u, nx), bar(v, 2.)))
    e = s.n('ShaderNodeEmission', {'Color': lin(color), 'Strength': 1.})
    m = s.n('ShaderNodeMixShader')
    s.set(m.inputs[0], s.mul(s.mul(k, a), s.n('ShaderNodeLightPath').outputs[0]))
    s.t.links.new(s.n('ShaderNodeBsdfTransparent').outputs[0], m.inputs[1])
    s.t.links.new(e.outputs[0], m.inputs[2])
    s.t.links.new(m.outputs[0], s.out.inputs[0])
    s.m.cycles.emission_sampling = 'NONE'
    return s.m


def lightpool(u, y, w=62, h=17, color='#c8dcf4', a=.22, skew=12, bars=3):
    """light of a window or skylight lying on the floor around screen point (u, y), w x h units, with the shadows of its bars. skew = how far its far edge is pushed to the left (units), a = strength"""
    d0, d1, x0, x1, sk = D(y + h / 2), D(y - h / 2), X(u - w / 2 + skew / 2), X(u + w / 2 + skew / 2), -skew / S
    g = G('lightpool noink flat')
    g.poly([(x0, d0, .006), (x1, d0, .006), (x1 + sk, d1, .006), (x0 + sk, d1, .006)], _poollight(color, a, x0, x1, d0, d1, sk, bars))
    o = g.build()
    o.visible_diffuse = o.visible_glossy = o.visible_shadow = False
    return o


def beam(u0, u1, y0, y1=268, angle=-14, color='#c8dcf4', a=.12, d=None, pool=1.6):
    """soft shaft of light hanging in the air from screen line y0 down to the ground at y1, where it lies as a pool of light (pool = its strength against the shaft, 0 = none), painted into the picture
    (a = strength); positive angle leans left"""
    if pool:
        lightpool((u0 + u1) / 2 - math.tan(math.radians(angle)) * (y1 - y0), y1, (u1 - u0) * 1.35, 18, color, a * pool, 12 if angle < 0 else -12)
    d = D(y1) + .05 if d is None else d
    lean = -math.tan(math.radians(angle)) * (y1 - y0) / S
    x0, x1, z1, z0 = X(u0), X(u1), Z(y0, d), Z(y1, d)
    g = G('beam noink flat')
    m = _beamlight(color, a, x0, x1, z0, z1, lean)
    q = (x1 - x0) * .2
    g.poly([(x0 + lean - q, d, z0), (x1 + lean + q, d, z0), (x1 + q * .3, d, z1), (x0 - q * .3, d, z1)], m)
    o = g.build()
    o.visible_diffuse = o.visible_glossy = o.visible_shadow = False
    return o


def niche(f, u, y, w=70, fill='brick', depth=.38, base=0., lit=WARM, power=60, e=1.2, rings=2):
    """round brick arch in a Face, crown at screen line y. fill: brick (blind), dark, window (panes that glow), shelves (tools and tins), tunnel (rails into the dark)"""
    g, r, d, x, hw = f.g, R(), f.d, X(u), X(w) / 2
    zc = f.z(y) - hw
    f.holes.append((x - hw, x + hw, base, zc + hw))
    n = 14
    for sd in (-1, 1):
        pts = [(x + sd * hw, zc), (x + sd * hw, zc + hw), (x, zc + hw)] + [(x + sd * hw * math.sin(t), zc + hw * math.cos(t)) for t in (math.pi / 2 * k / n for k in range(1, n))]
        g.poly([(px, d, pz) for px, pz in (pts if sd < 0 else pts[::-1])], f.mat)
    for k in range(rings):
        _voussoirs(g, x, zc, hw + .20 * k, .19, d, f.trim if k == 0 else None, out=.03 + .02 * (1 - k))
    for sd in (-1, 1):
        a, b = sorted((x + sd * (hw - .03), x + sd * (hw + .24)))
        g.box(a, b, d - .07, d + .1, zc - .14, zc, f.trim)
    yb = d + f.thick + depth
    g.sheet(lambda q, v: (x - hw * math.cos(math.pi * q), d + (yb - d) * v, zc + hw * math.sin(math.pi * q)), 16, 1, f.mat)
    for sd in (-1, 1):
        a, b = sorted((x + sd * hw, x + sd * (hw + .06)))
        g.box(a, b, d + f.thick - .01, yb, base, zc, f.mat)
    g.box(x - hw, x + hw, d + .01, yb, base - .1, base + .006, stone('#8a8286') if base else concrete('#7a7478', .9, 0))
    if fill == 'brick':
        g.quad(x - hw - .1, x + hw + .1, base, zc + hw + .1, yb, brick('#7e463c', '#643832', grime=1.))
    elif fill == 'window':
        k = panes_back(g, x, hw, base, zc, yb - .06, lit, e)
        if power:
            geo.light('AREA', (x, d - .05, zc), power, lit, hw * 1.6, (math.radians(-75), 0, 0), hw)
    elif fill == 'shelves':
        g.quad(x - hw - .1, x + hw + .1, base, zc + hw + .1, yb, brick('#7e463c', '#643832', grime=1.))
        z = base + .5
        while z < zc + hw * .55:
            ww = hw if z < zc else math.sqrt(max(0, hw * hw - (z + .2 - zc) ** 2))
            g.box(x - ww + .02, x + ww - .02, yb - .30, yb - .01, z - .04, z, wood('#7a5a40', .7, .8, .8))
            a = x - ww + .08
            while a < x + ww - .16:
                k = r.random()
                if k < .4:
                    q, h = r.uniform(.05, .08), r.uniform(.12, .26)
                    g.lathe([(q, 0), (q, h), (q * .8, h + .01), (0, h + .01)], a + q, yb - .16, z, paint(r.choice(['#a83a30', '#3a5a7a', '#c8a040', '#5a6a5a', '#8a8a86']), .4, .5, .7), 10)
                    a += q * 2 + .03
                elif k < .8:
                    q, h = r.uniform(.12, .26), r.uniform(.10, .24)
                    g.box(a, a + q, yb - .26, yb - .05, z, z + h, r.choice([wood('#9a7a52'), struct('#4a5a5a'), flat('#a88a60', .9)]))
                    a += q + .03
                else:
                    a += .12
            z += .52
    elif fill == 'tunnel':                                                  # two rails run into the dark, a lamp far away
        far = yb + 4.2
        soot = brick('#4a3438', '#3a2a30', soot=.8, grime=1.)
        g.sheet(lambda q, v: (x - hw * math.cos(math.pi * q), yb + (far - yb) * v, zc - .30 * (far - yb) * v + hw * math.sin(math.pi * q)), 16, 6, soot)
        for sd in (-1, 1):
            a, b = sorted((x + sd * hw, x + sd * (hw + .06)))
            g.box(a, b, yb, far, base - 2.4, zc, soot)
        g.box(x - hw, x + hw, far, far + .1, base - 3., zc + hw, flat('#0e0c14', 1.))
        g.box(x - hw - .1, x + hw + .1, yb, far, base - .1, base + .004, cinder('#6a6264', (), .4))
        for k in range(8):
            q = d + .2 + k * .66
            if q < far - .3:
                g.box(x - min(1.1, hw - .10), x + min(1.1, hw - .10), q, q + .24, base, base + .022, wood('#4c4242', .8, .9, 1.))
        t = min(.72, hw * .72)
        for sd in (-1, 1):
            g.box(x + sd * t - .035, x + sd * t + .035, d + .05, far, base + .02, base + .13, metal('#b8b4b0', .2, .1, .3))
        g.ball(x + hw * .4, yb + 2.4, base + 1.35, .06, emit('#ffc070', 16, 4.), 8)
        if power:
            geo.light('POINT', (x + hw * .4, yb + 2.1, base + 1.35), power, '#ffb060', .08)
    else:
        g.box(x - hw - .1, x + hw + .1, yb, yb + .1, base, zc + hw + .1, flat('#17141d', 1.))
    return x, zc, hw


def panes_back(g, x, hw, z0, zc, y, lit, e):
    """round-headed window of small panes at depth y (used by niche)"""
    r, fr = R(), struct('#39434f')
    g.poly([(x - hw, y + .03, z0), (x + hw, y + .03, z0)] + [(x + hw * math.cos(t), y + .03, zc + hw * math.sin(t)) for t in (math.pi * k / 16 for k in range(17))], flat('#2a2630'))
    n, m = max(2, round(hw * 2 / .4)), max(2, round((zc - z0) / .42))
    tones = [emit(c, k, k) for c, k in ((lit, e), (shade(lit, .2), e * 1.1), (shade(lit, -.25), e * .7), (shade(lit, -.5), e * .4), (hexmix(lit, '#ffffff', .35), e))]
    p, q = 2 * hw / n, (zc - z0) / m
    for i in range(n):
        for j in range(m + max(1, int(hw / q)) + 1):
            a, b, c = x - hw + p * i + .015, x - hw + p * (i + 1) - .015, z0 + q * j + .015
            top = lambda t: zc + math.sqrt(max(0., hw * hw - (t - x) ** 2)) - .01
            e1, e2 = min(c + q - .03, top(a)), min(c + q - .03, top(b))
            if max(e1, e2) - c < .03:
                continue
            g.poly([(a, y + .01, c), (b, y + .01, c), (b, y + .01, max(e2, c + .005)), (a, y + .01, max(e1, c + .005))], r.choice(tones) if r.random() > .08 else flat('#4a4a52'))
    for i in range(1, n):
        g.box(x - hw + p * i - .015, x - hw + p * i + .015, y - .02, y + .02, z0, zc + math.sqrt(max(0., hw * hw - (p * i - hw) ** 2)), fr)


def walkway(g, u0, u1, y, d=0., w=.95, color='#4c5a68', gap=(), brackets=True, sign=None, rail=True, lamp=0):
    """steel walkway with open floor along a wall, its floor at screen line y (measured at the wall), w metres deep. gap = [(ua, ub)] openings in the rail"""
    x0, x1, z, m, yf = X(u0), X(u1), Z(y, d), struct(color, .45), d - w
    k = x0
    while k < x1:
        g.box(k, min(k + .055, x1), yf, d, z - .035, z, m)
        k += .105
    g.box(x0, x1, yf - .02, yf + .02, z - .15, z + .02, m)
    g.box(x0, x1, d - w * .5 - .03, d - w * .5 + .03, z - .12, z - .035, m)
    g.box(x0, x1, yf - .032, yf - .02, z - .15, z - .06, hazard(pitch=.26))
    n = max(2, round((x1 - x0) / 1.45))
    cut = [(X(a), X(b)) for a, b in gap]
    out = lambda a: not any(p - .02 < a < q + .02 for p, q in cut)
    ry = paint('#d0a634', .5, .5, .7, under=RUSTY)
    if rail:
        xs = [x0] + sorted(q for c in cut for q in c) + [x1]
        for a, b in zip(xs, xs[1:]):
            if b - a > .05 and out((a + b) / 2):
                for q in (.5, .98):
                    g.tube([(a, yf, z + q), (b, yf, z + q)], .021, ry, 7)
                g.box(a, b, yf - .008, yf + .004, z + .02, z + .12, ry)
        for a, b in cut:                                                    # safety chain across the opening
            for q in (a, b):
                g.tube([(q, yf, z), (q, yf, z + .98)], .021, ry, 7)
            for q in (.45, .85):
                links(g, [(a, yf, z + q), ((a + b) / 2, yf, z + q - .10), (b, yf, z + q)], .03)
    for i in range(n + 1):
        x = x0 + .03 + (x1 - x0 - .06) * i / n
        if rail and out(x):
            g.tube([(x, yf, z), (x, yf, z + .98)], .019, ry, 7)
        if brackets:
            g.tube([(x, yf + .05, z - .10), (x, d, z - .72)], .025, m, 6)
            g.box(x - .025, x + .025, yf, d, z - .10, z - .035, m)
    if sign:
        x = x0 + (x1 - x0) * .5
        _t(sign, x, z - .012 - .30, .22, '#e8dcc0', y=yf - .052, wear=.3)
        g.box(x - .9, x + .9, yf - .05, yf - .035, z - .46, z - .16, paint('#2a4a3a', .5, .4, .6))
    for i in range(lamp):
        x = x0 + (x1 - x0) * (i + .5) / lamp
        g.lathe([(.09, 0), (.09, -.03), (0, -.09)], x, d - w * .5, z - .13, emit('#ffd9a0', 20, 4.2), 10)
        geo.light('POINT', (x, d - w * .5, z - .35), 55, '#ffd9a0', .08)


def stair(g, u, y, side=1, d=-.08, w=.8, z0=0., slope=.95, color='#4c5a68'):
    """open steel stair going down from screen line y (at x = u, floor of a walkway) to height z0 in metres, towards side. Returns the x of its foot in units"""
    x, z, m, ry = X(u), Z(y, d), struct(color, .45), paint('#d0a634', .5, .5, .7, under=RUSTY)
    L = (z - z0) / slope
    n = max(2, round((z - z0) / .20))
    a, b = (x, z - .05), (x + side * L, z0 + .02)
    for yy in (d - .03, d - w):
        _bar(g, a, b, yy, yy + .03, .17, m)
    for i in range(1, n):
        t = i / n
        xx, zz = x + side * L * t, z - (z - z0) * t
        g.box(xx - .13, xx + .13, d - w + .03, d - .03, zz - .03, zz, m)
        g.box(xx + side * .13 - .02, xx + side * .13 + .02, d - w + .02, d - w + .20, zz - .031, zz + .002, ry)
        g.box(xx + side * .10, xx + side * .13, d - w + .03, d - .03, zz - .028, zz + .003, ry)
    for yy in (d - w, d - .02):
        for q in (.5, .95):
            g.tube([(x, yy, z + q), (x + side * L, yy, z0 + q)] + ([(x + side * (L + .12), yy, z0 + q - .1)] if q > .6 else []), .02, ry, 7)
        k = max(2, round(L / .9))
        for i in range(k + 1):
            t = i / k
            g.tube([(x + side * L * t, yy, z - (z - z0) * t), (x + side * L * t, yy, z - (z - z0) * t + .95)], .018, ry, 6)
    return u + side * L * S


def ladder(g, u, y0, y1=None, d=0., cage=True, out=.16, w=.42, color='#c8a23a'):
    """fixed ladder on a wall from screen line y0 down to y1 (None = the floor), with safety hoops"""
    x, z1, z0, m = X(u), Z(y0, d - out), 0. if y1 is None else Z(y1, d - out), paint(color, .5, .5, .7, under=RUSTY)
    yy = d - out
    for sd in (-1, 1):
        g.box(x + sd * w / 2 - .02, x + sd * w / 2 + .02, yy - .03, yy + .03, z0, z1 + .9 if cage else z1, m)
        z = z0 + .5
        while z < z1:
            g.box(x + sd * w / 2 - .015, x + sd * w / 2 + .015, yy, d, z, z + .04, m)
            z += 1.6
    z = z0 + .25
    while z < z1 + .05:
        g.tube([(x - w / 2, yy, z), (x + w / 2, yy, z)], .014, m, 6)
        z += .28
    if cage:
        z = z0 + 2.3
        hoop = [(x + .34 * math.cos(t), yy - .02 + .62 * math.sin(t)) for t in (math.pi + math.pi * k / 10 for k in range(11))]
        while z < z1 + .95:
            g.tube([(a, b, z) for a, b in hoop], .013, m, 5)
            z += .72
        for k in (1, 3, 5, 7, 9):
            g.tube([(hoop[k][0], hoop[k][1], min(z0 + 2.3, z1)), (hoop[k][0], hoop[k][1], z1 + .9)], .011, m, 5)


def cabin(K, name, u0, u1, y0, y1, d=-.06, out=1.05, legs=True, color='#c4a03c', who='townc', power=42, label='CONTROL', lit='#ffd08a', dress=2, no_entry=True):
    """control cabin on stilts (legs) or hung on the wall: leaning windows, a desk of lamps, somebody at the levers. y0 = eave, y1 = underside, both of its front"""
    g, r, yf = G('cabin ' + name), R(), d - out
    x0, x1, z1, z0 = X(u0), X(u1), Z(y0, yf), Z(y1, yf)
    w, m, fr = x1 - x0, paint(color, .5, .5, .7, under=RUSTY), struct('#3b4650', .4)
    zs, zt, lean = z0 + .82, z1 - .20, .16
    g.box(x0 - .04, x1 + .04, yf - .02, d, z0 - .12, z0, fr)
    g.box(x0 - .05, x1 + .05, yf - .035, yf - .02, z0 - .12, z0 - .02, hazard(pitch=.26))
    skin(g, x0, x1, (yf, z0), (yf, zs), m, .20, .022, TRAP)
    g.box(x0, x1, yf + .02, yf + .05, z0, zs, liner())
    g.box(x0 - .05, x1 + .05, yf - .05, yf + .10, zs, zs + .05, fr)
    n = max(2, round(w / .75))
    for i in range(n + 1):
        x = x0 + .03 + (w - .06) * i / n
        g.tube([(x, yf + .01, zs + .04), (x, yf - lean, zt)], .028, fr, 6)
    g.poly([(x0, yf + .01, zs + .05), (x1, yf + .01, zs + .05), (x1, yf - lean, zt), (x0, yf - lean, zt)], glass('#f4f0e4', .08, .03, .12))
    g.box(x0 - .16, x1 + .16, yf - lean - .22, d, zt, zt + .07, fr)
    g.box(x0 - .12, x1 + .12, yf - lean - .18, d, zt + .07, z1, m)
    for x in (x0, x1):
        g.box(x - .02, x + .02, yf, d, z0, zt, m)
    g.box(x0, x1, d - .05, d, z0, zt, roomwall('#a8b0a0', lit, 1.7, z0 + .3, zt))
    g.box(x0 + .05, x1 - .05, yf + .10, yf + .42, zs - .10, zs - .02, struct('#4e5e5a', .2))   # desk with lamps and levers
    k = int(w / .16)
    for i in range(k):
        x = x0 + .14 + (w - .28) * (i + .5) / k
        g.ball(x, yf + .13, zs + .01, .020, emit(r.choice(['#ff5a40', '#ffc040', '#60e080', '#ffe8c0']), 5, 2.6), 6)
    for i in range(3):
        x = x0 + w * (.16 + .07 * i)
        g.tube([(x, yf + .28, zs - .02), (x + .02 * (i - 1), yf + .22, zs + .26)], .010, steel(), 5)
        g.ball(x + .02 * (i - 1), yf + .22, zs + .28, .024, flat(('#c8302e', '#2a2430', '#e0b040')[i], .3), 8)
    g.box(x1 - w * .34, x1 - w * .08, d - .07, d - .05, zs - .20, zs + .42, flat('#c8b088', .9))   # pinned papers, a dial
    for i in range(4):
        a, b = x1 - w * (.31 - .06 * i), zs + r.uniform(-.1, .25)
        g.box(a, a + .10, d - .078, d - .07, b, b + .13, flat(r.choice(['#f0e8d4', '#e8d8a8', '#d8e0e0'])))
    living(name, who, x0 + w * .46, yf + .62, z0 - .02, anim='talk', clip=(u0 + 2, u1 - 2, SY(zt, yf - lean) + 1, SY(zs, yf) - 1), wait=[4, 11], dress=dress)
    if power:
        geo.light('POINT', (x0 + w * .84, yf + .40, zt - .22), power, lit, .14)
        K.glow((u0 + u1) / 2, (y0 + y1) / 2, (u1 - u0) * .8, lit, .12)
    if label:
        q = min(1.3, w * .6)
        g.box((x0 + x1) / 2 - q / 2, (x0 + x1) / 2 + q / 2, yf - lean - .20, yf - lean - .185, zt + .085, z1 + .10, paint('#2a3a44', .5, .3, .5))
        _t(label, (x0 + x1) / 2, (zt + .085 + z1 + .10) / 2, .16, '#f0e4c4', y=yf - lean - .204, wear=.2)
    if legs:
        for x in (x0 + .12, x1 - .12):
            for yy in (yf + .08, d - .10):
                g.box(x - .055, x + .055, yy - .055, yy + .055, .04, z0 - .12, fr)
                g.box(x - .13, x + .13, yy - .12, yy + .12, 0, .04, fr)
            g.box(x - .062, x + .062, yf + .018, yf + .03, .04, 1.1, hazard())
        _bar(g, (x0 + .15, z0 - .2), (x1 - .15, .5), d - .11, d - .09, .05, fr)
        _bar(g, (x1 - .15, z0 - .2), (x0 + .15, .5), d - .09, d - .07, .05, fr)
        for x in (x0 + .12, x1 - .12):
            sd = 1 if x < (x0 + x1) / 2 else -1
            _bar(g, (x, z0 - .62), (x + sd * .5, z0 - .14), yf + .06, yf + .10, .05, fr)
    else:
        for x in (x0 + .15, (x0 + x1) / 2, x1 - .15):
            g.prism([(yf + .10, z0 - .12), (yf + .16, z0 - .20), (d, z0 - .95), (d, z0 - .12)][::-1], x - .035, x + .035, fr)
    g.build()
    return z0


def fan(K, name, u, y, r=.8, d=0., lit='#a8c8e8', speed=70, blades=5, power=70, frame='#46525c', e=1.1, square=True, still=False):
    """big extractor fan in a wall, light from outside behind the blades; they turn (speed in degrees a second). still = broken, one blade bent"""
    x, z, g, fr = X(u), Z(y, d), G('fan ' + name), struct(frame, .5)
    q = r * 1.22
    if square:
        g.holes(x - q, x + q, z - q, z + q, [(x - r * .75, x + r * .75, z - r * .75, z + r * .75)], d - .10, d, fr)
        for sx in (-1, 1):
            for sz in (-1, 1):
                _riv(g, x + sx * q * .92, d - .10, z + sz * q * .92, .03, steel())
    g.lathe([(r * 1.14, -.10), (r * 1.14, -.16), (r * 1.05, -.24), (r * 1.0, -.22), (r * 1.0, 0)], x, d, z, fr, 32, 'y')
    g.lathe([(r * 1.0, 0), (0, 0)], x, d - .012, z, emit(lit, e, e) if lit else flat('#1c1e26', .9), 28, 'y')
    k = -r * .9
    while k < r * .95:                                                      # louvres outside, against the light
        w = math.sqrt(max(0., r * r - k * k))
        g.box(x - w, x + w, d - .03, d - .02, z + k, z + k + r * .055, flat('#3a4452', .9))
        k += r * .22
    for a in (math.radians(35), math.radians(145)):
        _bar(g, (x - r * math.cos(a), z - r * math.sin(a)), (x + r * math.cos(a), z + r * math.sin(a)), d - .07, d - .045, .055, fr)
    g.lathe([(.16 * r, 0), (.16 * r, .06), (0, .06)], x, d - .11, z, fr, 14, 'y')
    g.build()
    yy = d - .15
    with grab() as o:
        b, m = G('blades ' + name), paint('#59656e', .45, .45, .8, under=RUSTY)
        for i in range(blades):
            a0 = 2 * math.pi * i / blades + .3
            pts = []
            for rr, a, dy in ((.14, -.42, .02), (.55, -.30, .05), (.95, -.22, .06), (.97, .24, -.05), (.55, .34, -.05), (.14, .42, -.02)):
                if still and i == 1 and rr > .5:
                    a, dy = a + .25, dy - .10
                pts.append((x + r * rr * math.cos(a0 + a), yy + dy, z + r * rr * math.sin(a0 + a)))
            b.poly(pts, m)
        b.lathe([(.17 * r, .04), (.17 * r, -.04), (.10 * r, -.09), (0, -.10)], x, yy, z, m, 16, 'y')
        b.build()
    if not still:
        K.sprite(name, 'spin', u, SY(z, yy), o, speed=speed, squash=.951)
    if power and lit:
        o2 = geo.light('AREA', (x, d - .30, z), power, lit, r * 1.6, None, r * 1.6)
        geo.aim(o2, (x + 1.2, d - 4., z - 3.5))
    return o


def chain(K, name, u, y0, y1, d=-.45, end='hook', r=.05, amp=2., speed=.8, n=1, gap=9):
    """n chains hanging from screen line y0 to about y1; they sway. end hook, ring, weight, grab or None. name None = they hang still"""
    rr, out = R(), []
    for i in range(n):
        x, z0, z1 = X(u + i * gap), Z(y0, d), Z(y1 + (rr.uniform(-14, 10) if i else 0), d)
        with grab() as o:
            g, m = G('chain'), metal('#5e5c64', .4, .5, .5)
            links(g, [(x, d, z0), (x + rr.uniform(-.01, .01), d, z1)], r, m)
            if end == 'hook':
                g.tube([(x + a * r, d, z1 + b * r) for a, b in ((0, 0), (0, -1.2), (1.4, -2.2), (1.8, -3.6), (.7, -4.8), (-1., -4.6), (-1.6, -3.4))], [r * c for c in (.3, .34, .42, .46, .44, .34, .16)], m, 7)
            elif end == 'ring':
                g.ring(x, 0, z1 - r * 1.6, r * 1.3, r * 1.9, d - r * .3, d + r * .3, m, 16)
            elif end == 'weight':
                g.lathe([(r * .5, 0), (r * 2.2, -r * 1.), (r * 2.4, -r * 5), (r * 1.6, -r * 5.6), (0, -r * 5.6)], x, d, z1, iron(), 14)
            elif end == 'grab':
                for sd in (-1, 1):
                    g.tube([(x, d, z1), (x + sd * .26, d, z1 - .26), (x + sd * .30, d, z1 - .5), (x + sd * .12, d, z1 - .66)], [.022, .026, .028, .012], m, 6)
            g.build()
        if name:
            K.sprite(f'{name}{i or ""}', 'sway', u + i * gap, y0, o, amp=round(amp * rr.uniform(.8, 1.2), 2), speed=round(speed * rr.uniform(.85, 1.15), 2))
        out += o
    return out


def duct(g, u0, u1, y, r=.30, d=-.42, kind='round', drops=(), grilles=2, color='#8d949a', hang=.8):
    """air duct along a hall, middle line at screen y: seams, straps, a mended dent. kind round or box; drops = [(u, y_end)] branches down with a hood"""
    x0, x1, z, m, sm, rr = X(u0), X(u1), Z(y, d), metal(color, .42, .35, .6, .7), steel(), R()
    n = max(1, round((x1 - x0) / 1.25))
    L = (x1 - x0) / n
    for i in range(n):
        a, b = x0 + i * L, x0 + (i + 1) * L
        if kind == 'round':
            g.lathe([(r, 0), (r, L - .02)], a, d, z, m, 20, 'x')
            g.lathe([(r + .022, -.02), (r + .022, .02)], a, d, z, m, 20, 'x')
        else:
            g.box(a + .004, b - .004, d - r, d + r * .8, z - r * .8, z + r * .8, m)
            g.box(a - .02, a + .02, d - r - .025, d + r * .8, z - r * .8 - .025, z + r * .8 + .025, m)
            _bar(g, (a + .05, z - r * .72), (b - .05, z + r * .72), d - r - .004, d - r, .014, sm)
            _bar(g, (a + .05, z + r * .72), (b - .05, z - r * .72), d - r - .004, d - r, .014, sm)
        if i % 2 == 0 and hang:
            q = a + L * .5
            for yy in (d - r - .01, d + r * .85):
                g.tube([(q, yy, z), (q, yy, z + r + hang)], .010, sm, 4)
            if kind == 'round':
                g.lathe([(r + .012, -.025), (r + .012, .025)], q, d, z, sm, 20, 'x')
            else:
                g.box(q - .025, q + .025, d - r - .02, d + r * .82, z - r * .8 - .03, z - r * .8, sm)
    for i in range(grilles):
        x = x0 + (x1 - x0) * (i + .5) / grilles + rr.uniform(-.2, .2)
        yy = d - r - .03
        g.box(x - .26, x + .26, yy, d - r * .7, z - .15, z + .11, m)
        for k in range(5):
            g.box(x - .22, x + .22, yy - .008, yy + .01, z - .12 + k * .045, z - .10 + k * .045, liner())
    for u, ye in drops:
        x, ze = X(u), Z(ye, d - .1)
        g.tube([(x, d, z), (x, d - .1, z - r * 1.4), (x, d - .1, ze + .3)], r * .5, m, 14)
        g.lathe([(r * .5 + .02, 0), (r * .5 + .02, .04)], x, d - .1, (z + ze) / 2, m, 14)
        g.lathe([(r * .5, .34), (r * 1.6, .0), (r * 1.6, -.06), (r * 1.4, -.06)], x, d - .1, ze, m, 18)


def tray(g, u0, u1, y, d=0., w=.26, n=6, drops=(), colors=('#1c1a20', '#1c1a20', '#3a4a5a', '#8a3a2c', '#c08a30', '#5a5a5e')):
    """cable tray on brackets along a wall with a bunch of cables; drops = [(u, y_end)]: cables that go down to a junction box"""
    x0, x1, z, m, r, yf = X(u0), X(u1), Z(y, d - w), galv(), R(), d - w - .04
    for yy in (yf, d - .05):
        g.box(x0, x1, yy, yy + .012, z, z + .075, m)
    k = x0 + .1
    while k < x1:
        g.box(k - .02, k + .02, yf, d - .05, z, z + .012, m)
        k += .3
    k = x0 + .35
    while k < x1:
        g.box(k - .02, k + .02, yf + .02, d, z - .035, z, m)
        g.tube([(k, yf + .06, z - .03), (k, d, z - .26)], .012, m, 5)
        k += 1.55
    for i in range(n):
        c, yy = flat(colors[i % len(colors)], .5), yf + .05 + (w - .08) * (i + .5) / n
        ph = r.uniform(0, 6)
        g.tube([(x0 + (x1 - x0) * q / 24, yy + .02 * math.sin(q * 1.3 + ph), z + .035 + .012 * (i % 3) + .012 * math.sin(q * .9 + ph)) for q in range(25)], r.uniform(.014, .024), c, 6, False)
    for u, ye in drops:
        x, ze = X(u), Z(ye, d - .07)
        for i in range(3):
            g.tube([(x - .14 + i * .03, yf + .1, z + .05), (x - .02 + i * .025, d - .06, z - .02), (x - .025 + i * .025, d - .045, z - .22), (x - .025 + i * .025, d - .045, ze + .16)], .012, flat(colors[(i * 2 + 1) % len(colors)], .5), 5)
        zz = z - .5
        while zz > ze + .3:
            g.box(x - .05, x + .05, d - .062, d - .03, zz, zz + .03, m)
            zz -= .6
        g.box(x - .11, x + .11, d - .10, d, ze - .15, ze + .16, struct('#5a6a6c', .3))
        g.box(x - .085, x + .085, d - .11, d - .10, ze - .12, ze + .13, struct('#5a6a6c', .3))
        _riv(g, x - .06, d - .11, ze + .10, .012, steel())
        _riv(g, x + .06, d - .11, ze - .09, .012, steel())


def tannoy(g, u, y, d=0., n=2, turn=38, dip=14, color='#b8b4a0', k=1.):
    """horn loudspeakers on the wall: n = 1 (looks to the viewer's left with turn > 0) or 2"""
    x, z, m = X(u), Z(y, d), paint(color, .45, .4, .8, under='#6a5a50')
    g.box(x - .06, x + .06, d - .05, d, z - .10, z + .10, steel())
    g.tube([(x, d, z), (x, d - .14 * k, z)], .022, steel(), 6)
    for sd in ((-1, 1) if n == 2 else (-1 if turn > 0 else 1,)):
        n0, yy = len(g.v), d - .14 * k
        g.lathe([(0, .14 * k), (.07 * k, .13 * k), (.075 * k, .02 * k), (.045 * k, .0), (.05 * k, -.06 * k), (.085 * k, -.16 * k), (.15 * k, -.26 * k), (.215 * k, -.32 * k), (.225 * k, -.325 * k), (.205 * k, -.315 * k)], x, yy, z, m, 18, 'y')
        g.lathe([(.205 * k, -.315 * k), (.14 * k, -.24 * k), (.05 * k, -.08 * k), (0, -.07 * k)], x, yy, z, flat('#4a443e', .8), 18, 'y')
        g.lathe([(.035 * k, -.10 * k), (.03 * k, -.17 * k), (0, -.18 * k)], x, yy, z, m, 10, 'y')
        _pitch(g, math.radians(-dip), yy, z, n0)
        g.turn(math.radians(sd * abs(turn)), x, yy, n0)


def highbay(g, u, y, d=-1.3, drop=1.2, power=110, color='#ffe2b4', r=.27, lit=True, cage=False, spot=112):
    """tin lamp of a high hall: rim at screen line y, on a rod `drop` metres long. power 0 = it only shows"""
    x, z, dk = X(u), Z(y, d), paint('#3f5a52', .4, .4, .6, under='#8a8478')
    g.tube([(x, d, z + .32), (x, d, z + .32 + drop)], .012, iron(), 5)
    g.lathe([(.03, .34), (.07, .33), (.08, .20), (r * .8, .06), (r, 0), (r * .96, -.005)], x, d, z, dk, 22)
    g.lathe([(r * .96, -.005), (r * .7, .07), (0, .12)], x, d, z, emit(color, 2.2, 1.6) if lit else flat('#8a8a84'), 22)
    g.lathe([(r * .72, -.01), (r * .66, -.11), (r * .44, -.19), (0, -.225)], x, d, z, emit(color, 16, 4.) if lit else glass('#d8dcd4', .2, .1, .4), 18)
    if cage:
        for k in range(5):
            a = math.pi * k / 5
            g.tube([(x + r * .9 * math.cos(a) * q, d + r * .9 * math.sin(a) * q, z - .27 * (1 - q * q)) for q in (-1, -.5, 0, .5, 1)], .007, iron(), 4)
    if lit and power:
        geo.light('SPOT', (x, d, z - .25), power, color, .10, (0, 0, 0), spot=spot)


def striplight(K, name, u, y, w=1.5, d=-1.1, power=90, color='#dcf4ff', drop=.7, buzz=None, lit=True, tilt=0.):
    """twin fluorescent tube on chains, y = its line. buzz = [a, b] seconds between failures; name None = it never fails. lit False = dead. tilt = one chain has given way"""
    x, z = X(u), Z(y, d)
    g, n0 = G('strip'), 0
    g.box(x - w / 2 - .06, x + w / 2 + .06, d - .09, d + .09, z + .02, z + .09, paint('#c8ccc8', .5, .3, .7))
    g.prism([(d - .16, z - .01), (d - .09, z + .06), (d + .09, z + .06), (d + .16, z - .01), (d + .09, z + .045), (d - .09, z + .045)][::-1], x - w / 2 - .06, x + w / 2 + .06, paint('#d8dcd8', .5, .2, .6))
    _roll(g, tilt, x, z, n0)
    for sd in (-1, 1):
        a = x + sd * w * .38
        g.tube([(a, d, z + .08 + math.tan(tilt) * sd * w * .38), (a, d, z + .08 + drop)], .008, steel(), 4)
    g.build()
    with grab() as o:
        q = G('strip tubes')
        for yy in (d - .05, d + .05):
            q.tube([(x - w / 2, yy, z), (x + w / 2, yy, z)], .021, emit(color, 16, 4.2) if lit else flat('#b8bcb8', .2), 8)
        _roll(q, tilt, x, z, 0)
        q.build()
        if lit and power:
            geo.light('AREA', (x, d, z - .06), power, color, w, (0, tilt, 0), .22)
    if lit and buzz and name:
        ww = w * S * .5 + 34
        K.flicker(name, (u - ww, u + ww, y - 12, y + 88), o, 'buzz', every=list(buzz))
    return o


def tally(g, u, y, d=0., rows=4, n=8, w=1.1):
    """board with a numbered brass disc for everybody who is still inside"""
    r, x, z, h = R(), X(u), Z(y, d), .30 + rows * .17
    g.box(x - w / 2, x + w / 2, d - .035, d, z - h / 2, z + h / 2, paint('#2a4a3c', .5, .4, .6, under='#8a7050'))
    for a, b, c, e in ((x - w / 2 - .04, x + w / 2 + .04, z + h / 2, z + h / 2 + .04), (x - w / 2 - .04, x + w / 2 + .04, z - h / 2 - .04, z - h / 2), (x - w / 2 - .04, x - w / 2, z - h / 2, z + h / 2), (x + w / 2, x + w / 2 + .04, z - h / 2, z + h / 2)):
        g.box(a, b, d - .05, d, c, e, wood('#7a5638'))
    _t('INSIDE', x, z + h / 2 - .09, .12, '#e8dcc0', y=d - .038, wear=.2)
    for i in range(rows):
        for k in range(n):
            a, b = x - w / 2 + w * (k + .5) / n, z + h / 2 - .25 - i * .17
            g.box(a - .005, a + .005, d - .05, d - .035, b + .035, b + .05, steel())
            if r.random() < .42:
                g.lathe([(0, -.012), (.045, -.012), (.045, 0)], a, d - .038, b, brass(), 12, 'y')


def aprons(g, u, y, n=4, gap=13, d=0.):
    """leather aprons, a coat, a hat and tongs on a row of pegs"""
    r, z = R(), Z(y, d)
    x0 = X(u - gap * (n - 1) / 2)
    g.box(x0 - .25, x0 + X(gap) * (n - 1) + .25, d - .035, d, z - .05, z + .07, wood('#6a4a34'))
    kinds = ['apron', 'coat', 'apron', 'hat', 'tongs']
    for i in range(n):
        x, k = x0 + X(gap) * i, kinds[i % 5]
        g.tube([(x, d, z), (x, d - .10, z + .02)], .012, steel(), 5)
        yy = d - .085
        if k == 'apron':
            m, h = cloth(r.choice(['#7a4a2c', '#8a5a38', '#5a3a2a']), None, .12, .7), r.uniform(.85, 1.)
            g.sheet(lambda p, q: (x + (p - .5) * (.14 + .38 * min(1., (1 - q) * 2.6)), yy + .025 * math.sin(p * 9 + i), z - .02 - h * (1 - q)), 8, 6, m)
        elif k == 'coat':
            m = cloth(r.choice(['#3a4a6a', '#4a5a4a']))
            g.sheet(lambda p, q: (x + (p - .5) * (.16 + .30 * min(1., (1 - q) * 4)), yy + .03 * math.sin(p * 11), z - .02 - .82 * (1 - q)), 8, 6, m)
            for sd in (-1, 1):
                g.tube([(x + sd * .20, yy, z - .20), (x + sd * .25, yy - .02, z - .72)], [.055, .045], m, 7)
        elif k == 'hat':
            g.ball(x, yy - .02, z - .05, .13, paint('#e0b030', .3, .3, .5), 14, rz=.10)
            g.box(x - .14, x + .14, yy - .19, yy - .02, z - .075, z - .06, paint('#e0b030', .3, .3, .5))
        else:
            for sd in (-1, 1):
                g.tube([(x + sd * .05, yy, z), (x - sd * .01, yy, z - .7), (x + sd * .07, yy, z - .95), (x - sd * .0, yy, z - 1.04)], .011, iron(), 5)


def patterns(g, u0, u1, y0, y1, d=0., shelves=3, letters='BIW'):
    """rack of wooden casting patterns: cogs, wheels, pipe bends, a letter or two, one ship's propeller"""
    r, x0, x1, zt, zb = R(), X(u0), X(u1), Z(y0, d - .4), Z(y1, d - .4)
    W, P = wood('#6a5038', .7, .8, .8), [wood('#c89858', .7), wood('#b88448', .7), paint('#a8382c', .5, .4, .5, under='#b88448'), wood('#d8b078', .7)]
    for x in (x0, x1):
        g.box(x - .04, x + .04, d - .42, d, zb, zt, W)
    n = 0
    for i in range(shelves):
        z = zb + .04 + (zt - zb) * i / shelves
        hh = (zt - zb) / shelves - .10
        g.box(x0, x1, d - .42, d, z - .04, z, W)
        x = x0 + .10
        while x < x1 - .22:
            m, k, y = r.choice(P), n % 6, d - .24
            rr = min(hh / 2 - .02, r.uniform(.14, .24))
            c = x + rr
            if c + rr > x1 - .04:
                break
            if k in (0, 3):                                                 # cog or spoked wheel leaning at the back
                g.ring(c, 0, z + rr, rr * .70, rr * .90, y, y + .07, m, 20)
                g.lathe([(rr * .22, 0), (rr * .22, .09), (0, .09)], c, y - .02, z + rr, m, 10, 'y')
                for q in range(6):
                    a = q * math.pi / 3
                    _bar(g, (c + rr * .1 * math.cos(a), z + rr + rr * .1 * math.sin(a)), (c + rr * .8 * math.cos(a), z + rr + rr * .8 * math.sin(a)), y + .015, y + .055, .035, m)
                if k == 0:
                    for q in range(14):
                        a = q * math.pi / 7
                        _bar(g, (c + rr * .86 * math.cos(a), z + rr + rr * .86 * math.sin(a)), (c + rr * 1.0 * math.cos(a), z + rr + rr * 1.0 * math.sin(a)), y, y + .07, .04, m)
            elif k == 1:                                                    # pipe bend with flanges
                g.tube([(c - rr * .8, y, z + .10), (c, y, z + .12), (c + rr * .5, y, z + rr), (c + rr * .5, y, z + rr * 1.8)], .06, m, 10)
                g.lathe([(.10, 0), (.10, .03), (0, .03)], c - rr * .85, y, z + .10, m, 12, 'x')
                g.lathe([(.10, 0), (.10, .03), (0, .03)], c + rr * .5, y, z + rr * 1.8, m, 12)
            elif k == 2:
                text(letters[(n // 6) % len(letters)], c, z + min(hh, .34) / 2 + .01, min(hh, .34) * .8, m, 'AlfaSlabOne-Regular.ttf', y=y, ext=.03, bev=.004)
            elif k == 4:                                                    # propeller
                for q in range(4):
                    a = q * math.pi / 2 + .4
                    g.poly([(c + .03 * math.cos(a - .8), y, z + rr + .03 * math.sin(a - .8)), (c + rr * .7 * math.cos(a - .35), y - .03, z + rr + rr * .7 * math.sin(a - .35)), (c + rr * math.cos(a + .1), y, z + rr + rr * math.sin(a + .1)), (c + rr * .8 * math.cos(a + .5), y + .03, z + rr + rr * .8 * math.sin(a + .5))], m)
                g.lathe([(.05, .03), (.05, -.05), (0, -.08)], c, y, z + rr, m, 10, 'y')
            else:
                g.lathe([(rr * .9, 0), (rr * .9, .05), (rr * .5, .08), (rr * .4, hh * .6), (rr * .55, hh * .66), (0, hh * .66)], c, y, z, m, 14)
            x += rr * 2 + r.uniform(.03, .12)
            n += 1


def buckets(g, u, y, n=4, d=0., label='FIRE'):
    """red fire buckets on their hooks, sand up to the brim"""
    z, m = Z(y, d), paint('#c03028', .45, .4, .6, under='#8a8078')
    x0 = X(u) - .19 * (n - 1)
    g.box(x0 - .22, x0 + .38 * (n - 1) + .22, d - .03, d, z + .06, z + .15, paint('#c03028', .5, .4, .6))
    for i in range(n):
        x, yy = x0 + .38 * i, d - .17
        g.tube([(x, d, z + .10), (x, yy, z + .10)], .012, steel(), 5)
        g.lathe([(.085, -.36), (.135, -.10), (.142, -.10), (.142, -.085), (.12, -.10), (0, -.115)], x, yy, z, m, 14)
        g.lathe([(.128, -.112), (0, -.09)], x, yy, z, flat('#c8a878', .95), 14)
        g.tube([(x + .135 * math.cos(t), yy, z - .10 + .20 * math.sin(t)) for t in (math.pi * k / 8 for k in range(9))], .007, steel(), 4)
        _t(label, x, z - .23, .085, '#f0e6d4', y=yy - .122, wear=.2)


# ================================================================================================= pipes, valves, gauges
def _bend(pts, r, n=5):
    """rounds the corners of a line of points in metres with radius r"""
    P = [Vector(p) for p in pts]
    out = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, v = (a - b), (c - b)
        q = min(r, u.length * .49, v.length * .49)
        u, v = b + u.normalized() * q, b + v.normalized() * q
        out += [u.lerp(b, t).lerp(b.lerp(v, t), t) for t in (k / n for k in range(n + 1))]
    return out + [P[-1]]


def _flange(g, p, dr, r, mat, t=.035, bolts=8, double=True):
    """bolted flange pair around a pipe of radius r at point p, dr = direction of the pipe"""
    p, dr = Vector(p), Vector(dr).normalized()
    g.tube([p - dr * t, p + dr * t], r * 1.42, mat, 18)
    if double:
        g.tube([p - dr * .004, p + dr * .004], r * 1.45, liner(), 18)
    a = dr.cross(Vector((0, 1, 0)))
    a = a.normalized() if a.length > .1 else Vector((1, 0, 0))
    b, sm = dr.cross(a).normalized(), steel()
    for k in range(bolts):
        c = p + (a * math.cos(k * 2 * math.pi / bolts) + b * math.sin(k * 2 * math.pi / bolts)) * r * 1.22
        g.tube([c - dr * (t + .022), c + dr * (t + .022)], max(.012, r * .085), sm, 6)


def pipe(g, pts, r=.18, d=-.42, color='#5a6c74', joint=2.0, brackets=True, band=None, label=None, lagged=False, rust=.4, ends=True):
    """big flanged pipe along a wall through screen points [(u, y) or (u, y, d)]: round elbows, bolted joints, straps to the wall. band = colour rings,
    label = word painted on it, lagged = wrapped in canvas with one torn place"""
    P = [Vector((X(p[0]), p[2] if len(p) > 2 else d, Z(p[1], p[2] if len(p) > 2 else d))) for p in pts]
    m = paint(color, .45, rust, .7, under=RUSTY) if not lagged else cloth('#c8c0ac', None, .12, .8)
    fm, rr = paint(shade(color, -.18), .45, rust, .7, under=RUSTY), R()
    g.tube(_bend(P, r * 2.2, 6), r * (1.18 if lagged else 1.), m, 18)
    tm = paint('#e8e0cc', .5, .4, .5)
    for i, (a, b) in enumerate(zip(P, P[1:])):
        dr, L = (b - a).normalized(), (b - a).length
        lo, hi = r * 2.6 if i else .03, L - (r * 2.6 if i < len(P) - 2 else .03)
        at = [lo] if i or ends else []
        k = max(1, round((hi - lo) / joint))
        at += [lo + (hi - lo) * q / k for q in range(1, k)] + ([hi] if i < len(P) - 2 or ends else [])
        for t in at:
            if hi - lo > r * 1.5:
                _flange(g, a + dr * t, dr, r, fm)
        if lagged:
            t = lo + .3
            while t < hi - .1:
                q = a + dr * t
                g.tube([q - dr * .02, q + dr * .02], r * 1.22, steel(), 16)
                t += .62
        if band:
            for q in (-.07, .07):
                c = a + dr * ((lo + hi) / 2 + q + joint * .22)
                g.tube([c - dr * .035, c + dr * .035], r * 1.012, paint(band, .4, .3, .5), 18)
        if brackets:
            for q in range(k):
                c = a + dr * (lo + (hi - lo) * (q + .5) / k)
                g.tube([c - dr * .03, c + dr * .03], r * 1.06, steel(), 16)
                if abs(dr.x) > .5:
                    g.box(c.x - .03, c.x + .03, c.y - r * .4, 0, c.z - r - .06, c.z - r - .0, steel())
                    g.tube([(c.x, c.y, c.z - r - .05), (c.x, -.01, c.z - r - .05 + c.y * .8)], .018, steel(), 5)
                    g.box(c.x - .06, c.x + .06, -.02, 0, c.z - r - .50, c.z - r + .04, steel())
                elif abs(dr.z) > .5:
                    g.box(c.x - r * .5, c.x + r * .5, c.y + r * .5, 0, c.z - .04, c.z + .04, steel())
        if label and i == 0 and abs(dr.x) > .5:
            c = a + dr * (lo + (hi - lo) * .5 / k)
            text(label, c.x + (.55 if k > 1 else 0), c.z + .01, r * .8, tm, 'BarlowCondensed-Bold.ttf', y=c.y - r * (1.2 if lagged else 1.03), ext=.001, bev=0, name='text sharp flat')
    return P


def valve(g, u, y, r=.26, d=-.62, color='#b8302a', body=True, tag=None, spokes=5, back=0.):
    """red handwheel facing the viewer on its stem, with the yoke and the valve body behind it. tag = words on a paper label, e.g. ('OPEN', '40 TURNS'). back = depth of the pipe it sits on"""
    x, z, m, sm = X(u), Z(y, d), paint(color, .35, .45, .5, under=RUSTY), steel()
    g.tube([(x + r * math.cos(t), d, z + r * math.sin(t)) for t in (2 * math.pi * k / 28 for k in range(29))], r * .095, m, 8, False)
    for k in range(spokes):
        a = 2 * math.pi * k / spokes + .3
        g.tube([(x + r * .12 * math.cos(a), d + .02, z + r * .12 * math.sin(a)), (x + r * .6 * math.cos(a + .10), d + .035, z + r * .6 * math.sin(a + .10)), (x + r * .97 * math.cos(a), d, z + r * .97 * math.sin(a))], [r * .075, r * .055, r * .07], m, 6, False)
    g.lathe([(r * .20, .05), (r * .20, -.02), (r * .10, -.035), (r * .10, -.07), (0, -.07)], x, d, z, m, 12, 'y')
    g.lathe([(r * .07, -.06), (r * .07, -.11), (0, -.115)], x, d, z, brass(), 8, 'y')
    g.tube([(x, d, z), (x, back, z)], r * .075, sm, 8)
    if body:
        q = paint('#4e5c62', .5, .4, .7, under=RUSTY)
        yb = min(back, d + .45)
        for sd in (-1, 1):
            g.tube([(x + sd * r * .34, d + .10, z), (x + sd * r * .42, yb, z)], r * .06, q, 6)
        g.box(x - r * .42, x + r * .42, d + .08, d + .12, z - r * .10, z + r * .10, q)
        g.lathe([(r * .52, .0), (r * .52, -.06), (r * .30, -.07), (r * .22, -.16)], x, yb, z, q, 14, 'y')
        for k in range(6):
            a = k * math.pi / 3
            g.lathe([(r * .07, -.06), (r * .07, -.085), (0, -.09)], x + r * .42 * math.cos(a), yb, z + r * .42 * math.sin(a), sm, 6, 'y')
    if tag:
        a = z - r * 1.02
        g.tube([(x + r * .1, d - .02, a), (x + r * .16, d - .03, a - .10)], .005, manila_(), 4)
        geo.card(art2d.bill([(t, 'PermanentMarker-Regular.ttf', 62, 60 + 96 * i, '#2a2430') for i, t in enumerate(tag)], bg='#d8b878', w=230, h=270), x + r * .2, a - .25, .25, .30, y=d - .035, rot=-.07, name='card sharp')


def manila_():
    """brown card of labels and tags"""
    return flat('#c8a868', .9)


@art2d.cached
def _gauge(label, value, red, words, face, needle, v=2):
    n = 260
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    d, c = ImageDraw.Draw(im), n / 2
    P = lambda a, q: (c + q * math.sin(a), c - q * math.cos(a))
    d.ellipse((3, 3, n - 4, n - 4), fill=face)
    A = lambda t: math.radians(-135 + 270 * t)
    if red < 1:
        d.arc((26, 26, n - 27, n - 27), -90 + math.degrees(A(red)), -90 + 135, fill='#c8302e', width=16)
    for k in range(31):
        a, big = A(k / 30), k % 5 == 0
        d.line((*P(a, 82 if big else 92), *P(a, 108)), fill='#1c1a22', width=7 if big else 3)
    if words:
        f = art2d.font('BarlowCondensed-Bold.ttf', 36)
        for i, w in enumerate(words):
            t = Image.new('L', (150, 50), 0)
            ImageDraw.Draw(t).text((75, 25), w, font=f, fill=255, anchor='mm')
            a = A((i + .5) / len(words))
            q = a if abs(a) < 1.7 else a + math.pi
            t = t.rotate(-math.degrees(q), expand=True, resample=Image.BICUBIC)
            x, y = P(a, 62)
            im.paste(Image.new('RGBA', t.size, '#1c1a22'), (int(x - t.width / 2), int(y - t.height / 2)), t)
    if label:
        f = art2d.fit(d, label, 'BarlowCondensed-Bold.ttf', 124, 44)
        d.text((c, 206), label, font=f, fill='#1c1a22', anchor='mm')
    if needle:
        a = A(value)
        d.line((*P(a + math.pi, 26), *P(a, 92)), fill='#a82420', width=9)
    d.ellipse((c - 13, c - 13, c + 13, c + 13), fill='#1c1a22')
    return im


def gauge(g, u, y, r=.15, label='PSI', value=.62, d=0., red=.78, words=None, K=None, name=None, stub=True, rim=None, face='#ece4cc', out=.10):
    """dial in a brass rim on a stub of pipe. value 0..1, red = where the red part begins, words = instead of numbers, e.g. ('COLD', 'FAIR', 'ANGRY').
    With K and a name the needle trembles in the game"""
    x, z, m, yy = X(u), Z(y, d), rim or brass(), d - out
    g.lathe([(r * 1.10, out * .9), (r * 1.10, -.015), (r * 1.02, -.035), (r * .95, -.025), (r * .95, .0)], x, yy, z, m, 26, 'y')
    if stub:
        g.tube([(x, yy + .03, z - r), (x, yy + .03, z - r * 1.7)], r * .16, m, 8)
        g.box(x - r * .30, x + r * .30, yy + .0, yy + .06, z - r * 1.55, z - r * 1.30, m)
    live = K is not None and name
    geo.card(_gauge(label, round(value, 2), red, words, face, not live), x, z, r * 1.96, r * 1.96, y=yy - .006, rough=.25, glow=.18, name='card sharp')
    if live:
        rr, obs = random.Random(name), []
        nm = flat('#a82420', .5)
        for i in range(5):
            a = math.radians(-135 + 270 * (value + (.0, .035, -.02, .05, .015)[i] * rr.uniform(.7, 1.2)))
            with grab() as o:
                q = G('needle sharp')
                dx, dz = math.sin(a), math.cos(a)
                q.poly([(x - dx * r * .22 - dz * .008, yy - .010, z - dz * r * .22 + dx * .008), (x - dx * r * .22 + dz * .008, yy - .010, z - dz * r * .22 - dx * .008), (x + dx * r * .72, yy - .010, z + dz * r * .72)], nm)
                q.build()
            obs.append(o)

        def pose(i):
            for j, o in enumerate(obs):
                for t in o:
                    t.hide_render = j != i
        w = r * S + 1
        K.anim(name, (u - w, u + w, SY(z, yy) - w, SY(z, yy) + w), 5, 9, pose, wait=[.4, 2.4])


# ================================================================================================= hot metal
@cached
def firebrick(t=.55, z0=0., z1=3., w=.30, h=.10):
    """lining of a furnace that glows by itself: hottest at height z0, darker towards z1"""
    s, p, uv = _own('firebrick')
    r, j = s.bricks(uv, w, h, .012, .5)
    n = s.noise(uv, 1.6, 4, .6)
    k = s.smooth(s.add(p[2], s.mul(s.sub(n, .5), .9)), z0, z1)
    (c1, e1), (c2, e2) = heatcolor(t + .16), heatcolor(t - .20)
    col, e = s.mix(k, lin(c1), lin(c2)), s.mixf(k, e1, e2)
    e = s.mul(s.mul(e, s.mixf(r, .62, 1.25)), s.sub(1., s.mul(j, .62)))
    return s.pbr(lin('#4a2a24'), .95, emit=col, estr=e, spec=.1, normal=s.bump(s.inv(j), .5, .02))


@cached
def _flow(t=.92, phase=0., axis=0, L=1.3, seed=0.):
    """running iron: the skin on it moves along x (axis 0) or falls (axis 2) while phase goes from 0 to 1, without a jump"""
    s = Sh('flow')
    p = s.xyz(s.pos())
    sg = 1. if axis == 2 else -1.

    def pat(off):
        q = [p[0], p[1], s.add(p[2], seed)]
        q[axis] = s.mul(s.add(q[axis], sg * off * L), .42 if axis == 2 else .8)
        if axis == 2:
            q[0], q[1] = s.mul(q[0], 2.2), s.mul(q[1], 2.2)
        return s.noise(s.warp(s.vec(*q), 3., .16), 4.6, 4, .6)
    n = s.add(s.mul(pat(phase), 1 - phase), s.mul(pat(phase - 1.), phase))
    n = s.add(.5, s.mul(s.sub(n, .5), 1 / math.sqrt(phase ** 2 + (1 - phase) ** 2)))
    (c1, e1), (c2, e2), (c0, e0) = heatcolor(t), heatcolor(t - .34), heatcolor(min(1., t + .10))
    a, hi = s.smooth(n, .47, .39), s.smooth(n, .56, .68)
    col = s.mix(hi, s.mix(a, lin(c1), lin(c2)), lin(c0))
    m = s.pbr(lin('#5a2a20'), .8, emit=col, estr=s.mixf(hi, s.mixf(a, e1, e2), e0), spec=.1)
    m['glow'] = c1
    return m


@cached
def _flamemat(seed, x0, x1, z0, z1, k=1.):
    s = Sh('flame')
    p = s.xyz(s.pos())
    u, v = s.ma('DIVIDE', s.sub(p[0], x0), x1 - x0), s.ma('DIVIDE', s.sub(p[2], z0), z1 - z0)
    q = s.vec(s.mul(p[0], 2.3), s.sub(s.mul(p[2], .80), seed * .43), seed * .31)
    n = s.noise(s.warp(q, 1.5, .5), 1.5, 4, .58)
    side = s.smooth(s.absv(s.sub(u, .5)), .5, .22)
    b = s.sub(s.add(n, s.mul(side, .46)), s.mul(v, .74))
    col = s.mix(s.smooth(b, .42, .62), lin('#e23a12'), lin('#ff8c22'))
    col = s.mix(s.smooth(b, .60, .92), col, lin('#ffe39a'))
    e = s.n('ShaderNodeEmission', {'Color': col, 'Strength': s.mul(s.mixf(s.smooth(b, .4, .9), 1.1, 3.3), k)})
    tr, m = s.n('ShaderNodeBsdfTransparent'), s.n('ShaderNodeMixShader')
    a = s.mul(s.mul(s.smooth(b, .37, .58), s.smooth(v, 0., .08)), .92)
    s.set(m.inputs[0], s.mul(a, s.n('ShaderNodeLightPath').outputs[0]))
    s.t.links.new(tr.outputs[0], m.inputs[1])
    s.t.links.new(e.outputs[0], m.inputs[2])
    s.t.links.new(m.outputs[0], s.out.inputs[0])
    s.m.cycles.emission_sampling = 'NONE'
    return s.m


def flames(K, name, u0, u1, y0, y1, d=-.3, frames=6, fps=9, k=1., layers=2):
    """burning flames between screen lines y0 (tips) and y1 (embers); they burn in the game when they have a name. At most 120 x 100 units"""
    x0, x1, obs = X(u0), X(u1), []
    for i in range(frames if name else 1):
        with grab() as o:
            for q in range(layers):
                dd = d - .14 * q
                w, sh = (x1 - x0) * (1. - .22 * q), (x1 - x0) * .10 * q * (-1) ** i
                a, b, z0, z1 = (x0 + x1 - w) / 2 + sh, (x0 + x1 + w) / 2 + sh, Z(y1, dd), Z(y0 + (y1 - y0) * .22 * q, dd)
                g = G('flame noink flat')
                g.quad(a, b, z0, z1, dd, _flamemat(i * 1.0 + q * 7.3, round(a, 3), round(b, 3), round(z0, 3), round(z1, 3), k))
                g.build()
        for t in o:
            t.visible_diffuse = t.visible_glossy = t.visible_shadow = False
        obs.append(o)
    if name:
        def pose(i):
            for j, o in enumerate(obs):
                for t in o:
                    t.hide_render = j != i
        K.anim(name, (u0, u1, y0, y1), frames, fps, pose)
    return [t for o in obs for t in o]


def sparks(K, u, y, r=24, n=26, rate=1., d=-.6, lean=0., live=True):
    """spray of sparks from a point: streaks in the picture (r = how far, units) and the ones that fly in the game (rate)"""
    g, q, x, z = G('sparks noink flat'), R(), X(u), Z(y, d)
    m = [emit('#ffe6a8', 8, 4.2), emit('#ffb040', 8, 3.4), emit('#ff7a20', 8, 2.6)]
    for i in range(n):
        a, L, t0 = math.pi / 2 + q.gauss(lean, .62), X(r) * q.uniform(.5, 1.1), q.uniform(.12, .85)
        pts = [(x + math.cos(a) * L * t, d - .02 * i / n, z + math.sin(a) * L * t * 1.25 - 1.05 * L * t * t) for t in (t0, t0 + .06, t0 + .13)]
        g.tube(pts, [.003, .008 - .005 * t0, .002], m[0 if t0 < .35 else 1 if t0 < .62 else 2], 4, False)
    g.build()
    if live and rate:
        K.add_ambient('sparks', u, y, rate=rate)


def heat(K, u, y, r=70, power=140, color='#ff7a30', d=-1.1, energy=.22, size=.7, embers=0., rim=.7):
    """what hot iron does to its neighbours: a soft red lamp at screen point (u, y), d metres in front of the wall, and a glow on people that breathes. embers = rate of rising embers"""
    if power:
        geo.light('POINT', (X(u), d, Z(y, d)), power, color, size)
    if energy:
        K.glow(u, y, r, color, energy, flicker='flame', rim=rim)
    if embers:
        K.add_ambient('embers', u - r * .3, y, w=r * .6, h=8, rate=embers)


def _archwall(g, x0, x1, z0, z1, xm, a, zs, zc, b, y, mat, n=18):
    """flat wall at depth y with a round-headed opening: a = half width, zs = sill, zc = springing line, b = rise"""
    g.quad(x0, xm - a, z0, z1, y, mat)
    g.quad(xm + a, x1, z0, z1, y, mat)
    if zs > z0:
        g.quad(xm - a, xm + a, z0, zs, y, mat)
    h = lambda x: zc + b * math.sqrt(max(0., 1 - ((x - xm) / a) ** 2))
    xs = [xm - a * math.cos(math.pi * k / n) for k in range(n + 1)]
    for p, q in zip(xs, xs[1:]):
        g.poly([(p, y, h(p)), (q, y, h(q)), (q, y, z1), (p, y, z1)], mat)


def _oval(g, x, z, a, b, w, y0, y1, mats, size=.13, a0=0., a1=math.pi):
    """ring of separate stones along an ellipse with half axes a, b"""
    r, n = R(), max(7, int((a + b) / 2 * (a1 - a0) / size)) | 1
    for i in range(n):
        t0, t1 = a0 + (a1 - a0) * (i + .04) / n, a0 + (a1 - a0) * (i + .96) / n
        g.slab([(x + (a + q) * math.cos(t), z + (b + q) * math.sin(t)) for q, t in ((0, t0), (w, t0), (w, t1), (0, t1))], y0, y1, r.choice(mats))


def furnace(K, name, u0=570, u1=870, y=40, wall=None, mouth=None, out=.46, d=-.05, door=.10, t=.80, power=420, label='No. 3', mood=True, warn=True, bustle=True, top=4.35):
    """melting furnace of riveted plates, tempered blue and straw around an arched mouth in which the fire lives. wall = the Face behind it (gets a hole, the hearth
    is deeper), mouth = its width in units (at most 118), door = share that the lifting door covers, t = heat 0..1, mood = the dial HER MOOD. Two lamps, power for both"""
    g, r = G('furnace ' + name), R()
    x0, x1, yf = X(u0), X(u1), d - out
    z1, xm, W = Z(y, yf), (x0 + x1) / 2, x1 - x0
    a = min(2.06, W * .21) if mouth is None else X(mouth) / 2
    zs, zt = .42, min(top, z1 * .68)
    b = min(a * .66, (zt - zs) * .45)
    zc = zt - b
    I, sm, c = struct('#4a4d58', .5), steel(), min(.40, out * .85)
    m = plate('#5c5860', 1.5, 1.05, .15, .55, .8, heat=(round(xm, 2), round((zs + zt) / 2, 2), round(a * 1.95, 2)))
    _archwall(g, x0 + c, x1 - c, 0, z1, xm, a, zs, zc, b, yf, m)
    for sd, xx in ((-1, x0), (1, x1)):
        q = [(xx - sd * c, yf), (xx, yf + c), (xx, d + .02)]
        for (xa, ya), (xb, yb) in zip(q, q[1:]):
            g.poly([(xa, ya, 0), (xb, yb, 0), (xb, yb, z1), (xa, ya, z1)][::sd], m)
    for za, zb, o in ((0, .16, .05), (z1 - .16, z1 + .03, .06), (zt + 1.62, zt + 1.80, .035)):
        if zb < z1 + .1:
            g.box(x0 + c - .02, x1 - c + .02, yf - o, yf + .01, za, zb, I)
            for k in range(int((W - 2 * c) / .32)):
                _riv(g, x0 + c + .16 + k * .32, yf - o, (za + zb) / 2, .020, I)
    g.poly([(x0 + .1, yf + .02, z1), (x1 - .1, yf + .02, z1), (x1 - W * .24, d, z1 + 1.9), (x0 + W * .24, d, z1 + 1.9)], m)        # hood up to the roof
    # the hearth
    yb = .95 if wall is not None else d - .015
    if wall is not None:
        wall.holes.append((xm - a - .1, xm + a + .1, .1, zt + .1))
    fb = firebrick(round(t - .40, 2), zs, zt + .1)
    g.quad(xm - a - .05, xm + a + .05, zs - .1, zt + .05, yb, firebrick(round(t - .33, 2), zs + .3, zt - .2))
    g.sheet(lambda q, v: (xm - a * math.cos(math.pi * q), yf + (yb - yf) * v, zc + b * math.sin(math.pi * q)), 20, 2, fb, False)
    for sd in (-1, 1):
        g.poly([(xm + sd * a, yf, zs), (xm + sd * a, yb, zs), (xm + sd * a, yb, zc), (xm + sd * a, yf, zc)], fb)
    deep = yb - yf
    rise = .34 + .22 * deep
    g.poly([(xm - a, yf + .02, zs + .02), (xm + a, yf + .02, zs + .02), (xm + a, yb, zs + rise * .6), (xm - a, yb, zs + rise * .6)], hot(round(t - .07, 2), .6, 1.))
    for k in range(84):                                                     # the bed: lumps between white and black
        q, v = r.uniform(-.95, .95), r.random()
        z = zs + .04 + rise * v * (1.1 - .7 * q * q)
        w = r.uniform(.10, .27)
        n0 = len(g.v)
        g.rbox(xm + q * a, yf + .10 + (deep - .2) * v, z - w * .4, w, w * .8, w * r.uniform(.5, .8), r.uniform(0, 3.1), hot(round(min(1., t + r.choice((-.46, -.36, -.28, -.15, .0, .10))), 2), .35, r.randrange(3)))
        _roll(g, r.uniform(-.6, .6), xm + q * a, z, n0)
    pale = [stone(q, .95, .9, .3, False) for q in ('#c89a72', '#b8845e', '#d8b088', '#a87456')]
    _oval(g, xm, zc, a, b, .26, yf - .05, yf + .10, pale)
    n = int((zc - zs) / .125)
    for sd in (-1, 1):
        for i in range(n):
            q = .26 if i % 2 else .20
            p0, p1 = sorted((xm + sd * a, xm + sd * (a + q)))
            g.box(p0, p1, yf - .05, yf + .06, zs + (zc - zs) * i / n + .004, zs + (zc - zs) * (i + 1) / n - .004, r.choice(pale))
    _oval(g, xm, zc, a + .27, b + .27, .10, yf - .075, yf + .02, [I], .4)
    # sill with slag that has run over it
    g.box(xm - a - .42, xm + a + .42, yf - .10, yf + .05, zs - .16, zs, I)
    for k in range(7):
        q, L = xm + r.uniform(-.9, .9) * a, r.uniform(.10, .30)
        g.tube([(q, yf - .02, zs + .012), (q, yf - .12, zs + .004), (q + .01, yf - .125, zs - .08), (q + .015, yf - .12, zs - L)], [.05, .06, .045, .018], hot(round(r.uniform(.30, .70), 2), .4, k % 3), 7)
    # door in its guides
    gx, zd = a + .24, zt + .04 - door * (zt - zs)
    dh = min(1.45, z1 - zd - .5)
    for sd in (-1, 1):
        p0, p1 = sorted((xm + sd * (gx + .10), xm + sd * (gx + .26)))
        g.box(p0, p1, yf - .17, yf - .01, zs - .10, min(z1 - .2, zt + 1.62), I)
        g.box(p0 + .05, p1 - .05, yf - .185, yf - .17, zs, zt + 1.5, sm)
        links(g, [(xm + sd * (gx - .35), yf - .14, zd + dh), (xm + sd * (gx - .35), yf - .14, min(z1 - .1, zt + 1.72))], .05)
        g.lathe([(.13, -.03), (.10, -.02), (.10, .02), (.13, .03), (0, .03)], xm + sd * (gx - .35), yf - .14, min(z1 - .06, zt + 1.72), sm, 16, 'y')
    dm = plate('#6a5a56', .9, .7, .12, .6, .7, heat=(round(xm, 2), round(zd, 2), 1.5))
    g.box(xm - gx, xm + gx, yf - .15, yf - .07, zd, zd + dh, dm)
    for q in (-.62, 0., .62):
        g.box(xm + q * gx - .05, xm + q * gx + .05, yf - .19, yf - .15, zd + .04, zd + dh - .02, I)
    g.box(xm - gx, xm + gx, yf - .185, yf - .15, zd + dh * .55, zd + dh * .55 + .10, I)
    g.box(xm - gx + .02, xm + gx - .02, yf - .155, yf - .06, zd - .05, zd, hot(round(t - .32, 2), .5, 2.))
    # buckstays with tie rods
    zz = z1 - .2
    for q in sorted({xm - gx - .74, xm + gx + .74, x0 + c + .20, x1 - c - .20}):
        g.box(q - .15, q + .15, yf - .25, yf - .205, 0, zz, I)
        g.box(q - .02, q + .02, yf - .21, yf, 0, zz, I)
        g.box(q - .15, q + .15, yf - .04, yf - .005, 0, zz, I)
        zq = .3
        while zq < zz:
            for sx in (-.10, .10):
                _riv(g, q + sx, yf - .25, zq, .016, I)
            zq += .34
        for zq in (.62, zt + .5, zz - .35):
            if zq < zz:
                g.box(q - .11, q + .11, yf - .275, yf - .25, zq - .11, zq + .11, I)
                g.lathe([(.055, -.0), (.055, -.05), (0, -.052)], q, yf - .275, zq, sm, 6, 'y')
    for zq in (zt + .5, zz - .35):
        g.tube([(x0 + c + .1, yf - .12, zq), (x1 - c - .1, yf - .12, zq)], .028, sm, 7)
    if bustle and zt + 1.2 < z1:                                            # hot blast main with its down pipes
        zq = zt + 1.18
        yy = yf - .42
        ya = SY(zq, yy)
        pipe(g, [(u0 - 4, ya), (u1 + 4, ya)], .21, yy, '#5c5450', 2.2, False, rust=.7)
        for sd in (-1, 1):
            q = xm + sd * (gx + .43)
            g.tube(_bend([(q, yy, zq), (q, yy, 1.75), (q, yf, 1.60)], .24), .115, paint('#6a5048', .5, .7, .6, under=RUSTY), 14)
            for zq2 in (zq - .5, 2.4):
                _flange(g, (q, yy, zq2), (0, 0, 1), .115, I, .03, 6)
            g.lathe([(.075, .0), (.075, -.05), (.05, -.05)], q, yy - .10, 1.98, brass(), 12, 'y')
            g.lathe([(.05, -.045), (0, -.045)], q, yy - .10, 1.98, emit('#ffb050', 8, 3.4), 10, 'y')
    if label:
        q, zq = xm, zd + dh * .30
        g.box(q - .80, q + .80, yf - .215, yf - .19, zq - .27, zq + .27, paint('#2c2a30', .4, .3, .4, under=RUSTY))
        text(label, q, zq + .07, .25, paint('#e8d8b0', .4, .3, .3), 'AlfaSlabOne-Regular.ttf', y=yf - .225, ext=.012, bev=.003)
        text('BLOWN IN 1931', q, zq - .15, .125, paint('#e8d8b0', .4, .3, .3), 'BarlowCondensed-Bold.ttf', y=yf - .222, ext=.004, bev=0, name='text sharp')
    side = W / 2 - gx - c
    if mood and side > 1.6:
        q = xm - gx - .74 - side * .29
        gauge(g, U(q), SY(2.85, yf), .33, '', .84, yf, .70, ('COLD', 'FAIR', 'ANGRY'), K, name + '_mood')
        g.box(q - .40, q + .40, yf - .03, yf - .008, 2.02, 2.24, brass())
        _t('HER MOOD', q, 2.13, .135, '#2a2024', y=yf - .034, wear=.05)
    if warn and side > 1.6:
        notice(g, None, U(xm + gx + .74 + side * .29), SY(2.62, yf), .86, yf, kind='danger', lines=('SHE BITES', 'STAND BACK'))
    g.build()
    uu, yy = U(xm), SY(zs, yf)
    flames(K, name, U(xm - a * .93), U(xm + a * .93), max(yy - 98, SY(zt - .1, yb - .1)), yy - 3, yb - .10, k=.95)
    if power:
        geo.light('AREA', (xm, yf - .20, zs + .9), power * .62, '#ff7e34', a * 1.8, (math.radians(-68), 0, 0), 1.5)
        geo.light('POINT', (xm, yf - 1.35, 1.5), power * .38, '#ff7430', .8)
        K.glow(uu, yy - 30, 118, '#ff8a3a', .24, flicker='flame', rim=.8)
    K.add_ambient('embers', uu - 34, yy - 24, w=68, h=20, rate=.8)
    return dict(x=xm, half=a, sill=zs, top=zt, front=yf)


def ladle(K, name, u, y, top=18, r=.50, t=.97, tip=0, side=1, pour=None, power=110, d=-.55, live=True):
    """ladle full of iron on a crane hook; y = line of its rim, top = where the ropes start. tip = degrees it leans towards side (1 = right); pour = screen line
    where the stream lands (with tip about 55): the iron runs in the game and throws sparks. Without pour it sways on its ropes"""
    x, z, q = X(u), Z(y, d), R()
    zt, I, S_, sm = z - r * .95, struct('#4c4a52', .6), paint('#5a5458', .7, .6, .9, under='#3a2a28'), steel()
    k = r / .5
    with grab() as o:
        g = G('ladle ' + name)
        g.lathe([(0, -1.18 * k), (.34 * k, -1.18 * k), (.40 * k, -1.08 * k), (.50 * k, 0), (.555 * k, .01), (.555 * k, .07 * k), (.45 * k, .07 * k), (.44 * k, -.10 * k)], x, d, z, S_, 26)
        for zz, rr in ((-.30, .485), (-.70, .445), (-1.02, .415)):
            g.lathe([(rr * k, 0), (rr * k + .02, .005), (rr * k + .02, .06 * k), (rr * k, .065 * k)], x, d, z + zz * k, I, 26)
        for i in range(11):
            a = math.pi * (1.05 + .9 * i / 10)
            _riv(g, x + .515 * k * math.cos(a), d + .515 * k * math.sin(a) - .005, z - .265 * k, .017 * k, I)
        g.lathe([(.445 * k, -.035 * k), (.30 * k, -.02 * k), (0, -.015 * k)], x, d, z, hot(t, .25, 4., 7.), 22)
        lip = [(x + side * .50 * k, d - .11 * k, z + .05 * k), (x + side * .72 * k, d - .06 * k, z + .09 * k), (x + side * .72 * k, d + .06 * k, z + .09 * k), (x + side * .50 * k, d + .11 * k, z + .05 * k)]
        g.poly(lip, hot(round(t - .1, 2), .2, 1.))
        g.poly([lip[0], lip[1], (x + side * .72 * k, d - .06 * k, z + .02 * k), (x + side * .49 * k, d - .12 * k, z - .14 * k)], S_)
        for i in range(6):                                                  # what ran over, half cold
            a, L = math.pi * (1.1 + .8 * q.random()), q.uniform(.12, .5) * k
            px, py = x + .545 * k * math.cos(a), d + .545 * k * math.sin(a)
            g.tube([(px, py, z + .07 * k), (px, py - .02, z), (px * .995 + x * .005, py, z - L)], [.035 * k, .04 * k, .012 * k], hot(round(q.uniform(.22, .62), 2), .4, i % 3), 6)
        _roll(g, -side * math.radians(tip), x, zt, 0)
        g.build()
        g = G('bail ' + name)
        W = .64 * k
        for sd in (-1, 1):
            g.box(x + sd * W - .035, x + sd * W + .035, d - .06, d + .06, zt - .16 * k, z + .62 * k, I)
            g.lathe([(.11 * k, -.03), (.11 * k, .05), (0, .055)], x + sd * W, d - .07, zt, sm, 12, 'y')
            g.tube([(x + sd * .45 * k, d, zt), (x + sd * (W + .1), d, zt)], .06 * k, sm, 10)
        g.box(x - W - .12, x + W + .12, d - .09, d + .09, z + .60 * k, z + .78 * k, paint('#d0a22c', .45, .5, .7, under=RUSTY))
        g.box(x - W * .4, x + W * .4, d - .10, d - .092, z + .63 * k, z + .75 * k, hazard(pitch=.18))
        gx = x - side * (W + .16)                                           # tilting gear with its handwheel
        g.box(gx - .10, gx + .10, d - .16, d + .10, zt - .16, zt + .18, I)
        g.ring(gx, 0, zt, .19 * k, .235 * k, d - .25, d - .22, paint('#b8302a', .4, .5, .6, under=RUSTY), 22)
        for i in range(3):
            a = i * math.pi / 3 + .3
            _bar(g, (gx - .2 * k * math.cos(a), zt - .2 * k * math.sin(a)), (gx + .2 * k * math.cos(a), zt + .2 * k * math.sin(a)), d - .245, d - .225, .03, sm)
        zh = z + .78 * k
        g.tube([(x, d, zh), (x, d, zh + .10)], .05, sm, 8)
        g.tube([(x + .13 * math.cos(a), d, zh + .22 + .13 * math.sin(a)) for a in (math.radians(v) for v in range(-90, 200, 24))], [.05, .05, .05, .05, .048, .045, .042, .04, .036, .032, .026, .02, .014], sm, 8)
        g.box(x - .20, x + .20, d - .10, d + .10, zh + .40, zh + .86, paint('#d0a22c', .45, .5, .7, under=RUSTY))
        g.lathe([(.16, -.12), (.16, .12), (0, .12)], x, d, zh + .66, sm, 16, 'y')
        for sd in (-1.4, -.5, .5, 1.4):
            g.tube([(x + sd * .11, d, zh + .8), (x + sd * .12, d, max(Z(top, d), zh + .9))], .011, metal('#3a3840', .5, .2, .4), 5)
        g.build()
    if pour is None:
        if live:
            K.sprite(name, 'sway', u, top, o, amp=.7, speed=.5)
        if power:
            geo.light('POINT', (x, d - .3, z + .45 * k), power * .7, '#ff9a48', .25)
            K.glow(u, y, 40, '#ffa050', .2, flicker='flame', rim=.6)
        return o
    c, n = math.cos(-side * math.radians(tip)), math.sin(-side * math.radians(tip))
    lx, lz = side * .72 * k, z + .08 * k - zt
    lx, lz = x + lx * c - lz * n, zt + lx * n + lz * c
    ze = Z(pour, d)
    pts = [(lx + side * .16 * (1 - (1 - v) ** 2.6), d, lz + (ze - lz) * v) for v in (i / 14 for i in range(15))]
    obs, N = [], 5 if live else 1
    for i in range(N):
        with grab() as o2:
            g = G('stream noink')
            w = R()
            g.tube([(a + .008 * math.sin(j * 1.9 + i * 2.5), b, e) for j, (a, b, e) in enumerate(pts)], [.075 * k * (1 - .42 * j / 14) * (1 + .13 * math.sin(j * 2.3 + i * 2.1)) for j in range(15)], _flow(1., round(i / N, 3), 2, .9), 8, False)
            for j in range(4):
                a = w.uniform(0, 6.28)
                g.ball(pts[-1][0] + .13 * k * math.cos(a), d + .1 * math.sin(a), ze + .03 + .06 * w.random(), .05 * k * w.uniform(.6, 1.2), hot(.98, .1, j), 7)
            g.build()
        obs.append(o2)
    if live:
        def pose(i):
            for j, ob in enumerate(obs):
                for t_ in ob:
                    t_.hide_render = j != i
        ua, ub, ya, yb = min(U(lx), U(pts[-1][0])) - 8, max(U(lx), U(pts[-1][0])) + 8, SY(lz, d) - 5, pour + 4
        for j, (p0, p1) in enumerate(((ya, min(yb, ya + 98)), (ya + 98, yb))):
            if p1 - p0 > 3:
                K.anim(name + ('_low' if j else ''), (ua, ub, p0, p1), N, 11, pose)
    e = U(pts[-1][0])
    sparks(K, e, pour - 1, 26, 30, 1.2, d - .05, live=live)
    if power:
        geo.light('POINT', (pts[-1][0], d - .35, ze + .30), power, '#ff9440', .16)
        geo.light('POINT', (lx, d - .35, lz + .1), power * .5, '#ffa050', .16)
        K.glow(e, pour - 14, 62, '#ff9a48', .26, flicker='flame', rim=.8)
    return e


def runner(K, name, pts, t=.90, w=.40, d=-.12, power=70, legs=True, lining=True, fall=None):
    """launder in which iron runs from the furnace to the moulds; pts = [(u, height in metres), ...] of its upper edge, d = depth of its back edge. The iron flows in the game
    when it has a name (one animation for every 118 units). fall = height in metres down to which it drops off the right end"""
    P, yb, yf = [(X(u), z) for u, z in pts], d, d - w
    I, sand, g = struct('#4e4c54', .6), concrete('#a88a68', .8, 0), G('runner ' + str(name))
    for (a, za), (b, zb) in zip(P, P[1:]):
        for y0, y1, lo, hi in ((yf - .03, yf, -.26, .0), (yb, yb + .03, -.26, .03)):
            g.poly([(a, y0, za + lo), (b, y0, zb + lo), (b, y0, zb + hi), (a, y0, za + hi)], I)
            g.poly([(a, y0, za + hi), (b, y0, zb + hi), (b, y1, zb + hi), (a, y1, za + hi)], I)
        if lining:
            for y0, y1 in ((yf, yf + .055), (yb - .055, yb)):
                g.poly([(a, y0, za + .012), (b, y0, zb + .012), (b, y1, zb - .005), (a, y1, za - .005)], sand)
        g.poly([(a, yf - .03, za - .26), (b, yf - .03, zb - .26), (b, yb, zb - .26), (a, yb, za - .26)], I)
        n = max(1, round((b - a) / 1.1))
        for i in range(n + 1):
            x, z = a + (b - a) * i / n, za + (zb - za) * i / n
            g.box(x - .03, x + .03, yf - .05, yf - .028, z - .30, z + .02, I)
            _riv(g, x, yf - .05, z - .06, .014, steel())
            _riv(g, x, yf - .05, z - .20, .014, steel())
        if legs:
            for i in range(n):
                x = a + (b - a) * (i + .5) / n
                z = za + (zb - za) * (i + .5) / n - .28
                if z > .15:
                    for sd in (-1, 1):
                        _bar(g, (x + sd * .05, z), (x + sd * .20, 0.), yf + .02, yf + .06, .05, I)
                        _bar(g, (x + sd * .05, z), (x + sd * .20, 0.), yb - .06, yb - .02, .05, I)
                    g.box(x - .22, x + .22, yf + .01, yb, z - .04, z + .03, I)
    g.build()
    u0, u1 = pts[0][0], pts[-1][0]
    N, obs = 6 if name else 1, []
    for i in range(N):
        with grab() as o:
            g = G('iron noink')
            for (a, za), (b, zb) in zip(P, P[1:]):
                k = max(1, round((b - a) / .5))
                for j in range(k):
                    p, q = a + (b - a) * j / k, a + (b - a) * (j + 1) / k
                    zp, zq = za + (zb - za) * j / k - .02, za + (zb - za) * (j + 1) / k - .02
                    g.poly([(p, yf + .05, zp), (q, yf + .05, zq), (q, yb - .05, zq + .02), (p, yb - .05, zp + .02)], _flow(t, round(i / N, 3), 0, 1.3))
            if fall is not None:
                (a, za), ym = P[-1], (yf + yb) / 2
                g.tube([(a - .06, ym, za - .02), (a + .05, ym, za - .04), (a + .10, ym, za - .16)] + [(a + .11 + .006 * math.sin(j + i * 2), ym, za - .16 + (fall - za + .16) * j / 6) for j in range(1, 7)], [.10, .085, .065] + [.055 + .008 * math.sin(j * 2 + i * 2.2) for j in range(6)], _flow(min(1., t + .08), round(i / N, 3), 2, .9), 8, False)
            g.build()
        obs.append(o)
    if name:
        def pose(i):
            for j, ob in enumerate(obs):
                for t_ in ob:
                    t_.hide_render = j != i
        zs = [z for _, z in P]
        y0, y1 = SY(max(zs), yb) - 2, SY(min(zs), yf) + 2
        ue = u1 + (6 if fall is not None else 0)
        k = max(1, math.ceil((ue - u0) / 118))
        for j in range(k):
            K.anim(name + (str(j) if j else ''), (u0 + (ue - u0) * j / k, u0 + (ue - u0) * (j + 1) / k, y0, y1 if fall is None or j < k - 1 else max(y1, SY(fall, yf) + 1)), N, 8, pose)
    if power:
        geo.light('AREA', ((P[0][0] + P[-1][0]) / 2, (yf + yb) / 2, max(z for _, z in P) + .12), power, '#ff8a3a', P[-1][0] - P[0][0], (math.radians(180), 0, 0), w)
        K.glow((u0 + u1) / 2, SY(P[0][1], yf), (u1 - u0) * .55, '#ff8a3a', .16, flicker='flame', rim=.5)


def moulds(g, u, y=217, n=3, hot_=(.95, .72, .45), w=.92, h=.44, gap=.16, power=36):
    """row of moulding boxes packed with sand, iron still standing in the pouring cups (heat of each in hot_), clamped with wedges"""
    r, d, x0 = R(), D(y), X(u) - (n - 1) * (w + gap) / 2
    C, sand = metal('#5a4e4c', .7, .6, .7, .5), concrete('#8a6e54', .9, 0)
    for i in range(n):
        x, t, dp, z = x0 + i * (w + gap) + r.uniform(-.03, .03), hot_[i % len(hot_)], .52, 0.
        n0 = len(g.v)
        for k, hh in enumerate((h * .52, h * .48)):
            g.box(x - w / 2, x + w / 2, d, d + dp, z + .004, z + hh - .004, C)
            g.box(x - w / 2 - .035, x + w / 2 + .035, d - .03, d + dp, z + (hh - .05 if k == 0 else 0) + .004, z + (hh if k == 0 else .05) - .002, C)
            for q in (-.3, 0, .3):
                g.box(x + q * w - .02, x + q * w + .02, d - .022, d, z + .03, z + hh - .03, C)
            z += hh
        g.quadz(x - w / 2 + .03, x + w / 2 - .03, d + .03, d + dp - .03, z + .002, sand)
        for sd in (-1, 1):
            g.tube([(x + sd * (w / 2 + .01), d + .1, z - .1), (x + sd * (w / 2 + .10), d + .1, z - .1), (x + sd * (w / 2 + .10), d + .36, z - .1), (x + sd * (w / 2 + .01), d + .36, z - .1)], .018, steel(), 5)
            g.box(x + sd * w * .36 - .025, x + sd * w * .36 + .025, d - .06, d - .01, h * .30, h * .76, steel())
        g.lathe([(.11, 0), (.13, .10), (.095, .10), (.08, .055)], x - w * .12, d + .22, z, sand, 14)
        g.lathe([(.085, .075), (0, .08)], x - w * .12, d + .22, z, hot(t, .2, i, 9.), 12)
        for q in (.12, .30):
            g.lathe([(.035, .004), (0, .02)], x + w * q, d + .22, z, hot(round(max(.2, t - .12), 2), .2, i), 9)
        if t < .2:
            _t(str(r.randrange(11, 98)), x, h * .26, .12, '#e8dcc0', 'PermanentMarker-Regular.ttf', y=d - .028, wear=.4)
        g.turn(r.uniform(-.03, .03), x, d + .25, n0)
    if power:
        geo.light('POINT', (x0, d + .1, h + .42), power, '#ff8a3a', .2)


def ingots(g, u, y=217, n=8, hot_=.97, cold=.0, step=.37, flip=False, power=60, h=.30, d=None):
    """cooling bed: ingots on two rails, white hot at one end and grey iron with a chalk number at the other. flip = the hot end is on the right"""
    r, d = R(), D(y) if d is None else d
    x0, I = X(u) - (n - 1) * step / 2, struct('#4a4d58', .6)
    for yy in (d + .02, d + .40):
        g.box(x0 - .3, x0 + (n - 1) * step + .3, yy, yy + .07, h - .09, h, I)
        for k in range(3):
            x = x0 - .2 + ((n - 1) * step + .4) * k / 2
            g.box(x - .04, x + .04, yy + .005, yy + .065, 0, h - .08, I)
            g.box(x - .10, x + .10, yy - .01, yy + .08, 0, .03, I)
    for i in range(n):
        q = i / max(1, n - 1)
        t = hot_ + (cold - hot_) * (1 - q if flip else q) ** .8
        x, w = x0 + i * step + r.uniform(-.02, .02), .135
        n0 = len(g.v)
        m = hot(round(t, 2), .30, i, 6.) if t > .13 else metal(r.choice(['#5a5458', '#4e4a50', '#655a58']), .6, .4, .5, .6)
        g.slab([(x - w, h + .002), (x + w, h + .002), (x + w * .74, h + .185), (x - w * .74, h + .185)], d - .05, d + .56, m)
        g.turn(r.uniform(-.05, .05), x, d + .25, n0)
        if t <= .13:
            _t(str(r.randrange(2, 9)) + r.choice('ABK'), x, h + .09, .085, '#e8dcc0', 'PermanentMarker-Regular.ttf', y=d - .058, wear=.2)
    if power:
        x = x0 + (n - 1) * step * (.85 if flip else .15)
        geo.light('POINT', (x, d - .15, h + .55), power, '#ff8a3a', .3)
        core.K.glow(U(x), SY(h + .1, d), 34, '#ff8a3a', .18, flicker='flame', rim=.4)


@cached
def _slagmat(t=.5, z0=.2, z1=1., seed=0.):
    """burnt rock with cracks that still glow, more of them towards the top"""
    s = Sh('slag')
    p = s.pos()
    v = s.vm('ADD', p, (seed, seed * .7, 0))
    n = s.noise(v, 4., 5, .65)
    e = s.voronoi(s.warp(v, 5., .10), 5.5, 'DISTANCE_TO_EDGE')
    k = s.mul(s.smooth(e, .09, .01), s.mul(s.smooth(s.xyz(p)[2], z0, z1), s.smooth(n, .42, .60)))
    c, st_ = heatcolor(t)
    col = s.mix(n, lin('#2c262c'), lin('#5a4e4e'))
    return s.pbr(col, .85, emit=lin(c), estr=s.mul(k, st_ * 1.1), normal=s.bump(s.add(n, s.mul(s.smooth(e, 0., .12), .6)), .8, .05), spec=.3)


def heap(g, u, y=218, w=2.4, h=1.0, kind='coal', power=30, deep=.62, n=None, hot_=.55):
    """a heap against the wall, w wide and h high (metres): coal, coke, sand, ore (red), slag (its cracks still glow), scrap (gears, pipes, springs, a bathtub)"""
    r, x, d = R(), X(u), D(y)
    base = dict(coal='#26242c', coke='#56525a', sand='#c0a074', ore='#8a4a3a', slag='#3c343a', scrap='#6a4a3c')[kind]
    m = _slagmat(hot_, h * .15, h * .9, round(u * .01, 2)) if kind == 'slag' else concrete(base, .9, 0) if kind == 'sand' else metal(base, .55, .7, .7, .4) if kind == 'scrap' else flat(base, .5 if kind == 'coal' else .9)
    ph = [r.uniform(0, 6.28) for _ in range(4)]
    f = lambda a: max(0., 1 - abs(2 * a - 1) ** 1.7) * (1 + .10 * math.sin(a * 11 + ph[0]) + .05 * math.sin(a * 23 + ph[1]))
    top = lambda a, v: h * f(a) * min(1., v * 1.15) ** (.8 if kind == 'sand' else .9)
    g.sheet(lambda a, v: (x + (a - .5) * w, d + deep * v - .02 * math.sin(a * 9 + ph[2]), top(a, v) + .001), 26, 7, m, kind == 'sand')
    n = n if n is not None else dict(coal=150, coke=140, ore=120, slag=70, sand=0, scrap=0)[kind]
    tones = dict(coal=('#1e1c24', '#2e2c36', '#3a3844'), coke=('#4a464e', '#6a666e', '#5a545a'), ore=('#7a3e30', '#9a5a44', '#6a3a34'), slag=('#3a3238', '#4a4044', '#2a242a'))
    for i in range(n):
        a, v = r.uniform(.03, .97), r.random() ** .8
        s_ = r.uniform(.05, .13) * (1.5 if kind == 'slag' else 1.)
        if r.random() < .12 and v < .3:                                     # some have rolled away
            a = r.choice((r.uniform(-.06, .03), r.uniform(.97, 1.06)))
        n0 = len(g.v)
        px, py, pz = x + (a - .5) * w, d + deep * v - .01, top(min(max(a, 0), 1), v)
        q = m if kind == 'slag' and r.random() < .6 else flat(r.choice(tones[kind]), .35 if kind == 'coal' else .85)
        g.rbox(px, py, pz - s_ * .3, s_, s_ * .8, s_ * r.uniform(.6, .9), r.uniform(0, 3), q)
        _roll(g, r.uniform(-.7, .7), px, pz, n0)
    if kind == 'scrap':
        _junk(g, r, x, d, w, h, deep, top)
    if kind == 'slag' and power:
        geo.light('POINT', (x, d - .1, h + .35), power, '#ff6a2a', .3)
        core.K.add_ambient('smoke', u, SY(h * .9, d + deep), rate=.4)
    if kind == 'sand':
        _shovel(g, x + w * .22, d + deep * .30, h * .42, -.22)


def _shovel(g, x, y, z, lean=.2, L=1.15):
    """shovel stuck in a heap"""
    n0 = len(g.v)
    g.tube([(x, y, z), (x, y, z + L)], .017, wood('#a87c4a', along='z'), 6)
    g.box(x - .09, x + .09, y - .015, y + .015, z + L, z + L + .035, wood('#a87c4a'))
    g.box(x - .11, x + .11, y - .02, y + .0, z - .14, z + .16, steel())
    _roll(g, lean, x, z, n0)


def _junk(g, r, x, d, w, h, deep, top):
    """the things that make a heap of scrap"""
    M = [metal(c, .55, q, .6, .6) for c, q in (('#7a5a48', .8), ('#6a6a72', .4), ('#8a5a3a', .9), ('#5a5860', .5))] + [paint(c, .45, .6, .7, under=RUSTY) for c in ('#a8443a', '#4a6a8a', '#c8a040', '#7a9a8a')]
    def spot(v0=0., v1=1.):
        a, v = r.uniform(.08, .92), r.uniform(v0, v1)
        return x + (a - .5) * w, d + deep * v, top(a, v)
    for i in range(int(w * 9)):                                             # beams, sheets, pipes sticking out everywhere
        px, py, pz = spot()
        n0, m, L = len(g.v), r.choice(M), r.uniform(.4, 1.3)
        k = i % 4
        if k == 0:
            for a, b, c, e in ((-.06, .06, 0, .012), (-.06, .06, .10, .112), (-.006, .006, .012, .10)):
                g.box(px - L / 2, px + L / 2, py + a, py + b, pz + c, pz + e, m)
        elif k == 1:
            g.tube([(px - L / 2, py, pz), (px + L / 2, py, pz + .02)], r.uniform(.03, .07), m, 9, False)
        elif k == 2:
            skin(g, px - .35, px + .35, (py, pz - .2), (py + .1, pz + .35), m, .11, .025)
        else:
            g.box(px - .2, px + .2, py - .02, py + .02, pz - .1, pz + .25, m)
        _roll(g, r.uniform(-1.1, 1.1), px, pz, n0)
        g.turn(r.uniform(-.5, .5), px, py, n0)
    for i in range(max(2, int(w * 1.3))):                                   # gears and wheels
        px, py, pz = spot(.0, .5)
        q, m, n0 = r.uniform(.16, .34), r.choice(M), len(g.v)
        g.ring(px, 0, pz + q * .6, q * .66, q * .88, py - .05, py + .02, m, 20)
        for k in range(5):
            a = k * 1.2566
            _bar(g, (px, pz + q * .6), (px + q * .75 * math.cos(a), pz + q * .6 + q * .75 * math.sin(a)), py - .04, py + .01, .045, m)
        if i % 2 == 0:
            for k in range(14):
                a = k * math.pi / 7
                _bar(g, (px + q * .85 * math.cos(a), pz + q * .6 + q * .85 * math.sin(a)), (px + q * math.cos(a), pz + q * .6 + q * math.sin(a)), py - .05, py + .02, .06, m)
        g.lathe([(q * .16, -.08), (q * .16, .02), (0, -.08)], px, py, pz + q * .6, m, 10, 'y')
    for i in range(2):                                                      # springs
        px, py, pz = spot(.0, .4)
        n0 = len(g.v)
        g.tube([(px + .08 * math.cos(t * .9), py + .08 * math.sin(t * .9), pz + t * .013) for t in range(44)], .012, M[1], 4, False)
        _roll(g, r.uniform(-1.2, 1.2), px, pz, n0)
    px, py, pz = x + w * r.uniform(-.22, .22), d + deep * .55, top(.5, .55)  # somebody's bathtub
    n0, E = len(g.v), paint('#e8e4dc', .25, .35, .7, under=RUSTY)
    g.sheet(lambda a, v: (px + (.62 + .10 * v) * math.cos(a * 2 * math.pi), py + (.26 + .06 * v) * math.sin(a * 2 * math.pi), pz + .42 * v), 20, 3, E)
    g.tube([(px + .73 * math.cos(a), py + .33 * math.sin(a), pz + .42) for a in (k * math.pi / 10 for k in range(21))], .028, E, 6, False)
    _roll(g, r.choice((-.5, .42)), px, pz + .2, n0)


def tools(g, u, y=217, n=6, gap=7, d=None, bar=True):
    """long foundry tools leaning in a rack on the wall: rakes, skimmers, tongs, shovel, sledge, a long spoon for samples"""
    r, d = R(), D(y) if d is None else d
    x0, I = X(u - gap * (n - 1) / 2), iron()
    if bar:
        for z in (1.35,):
            g.box(x0 - .2, x0 + X(gap) * (n - 1) + .2, d * .5 - .02, d * .5 + .01, z, z + .06, wood('#6a4a34'))
            for q in (x0 - .16, x0 + X(gap) * (n - 1) + .16):
                g.box(q - .03, q + .03, d * .5, 0, z, z + .06, wood('#6a4a34'))
    kinds = r.sample(['rake', 'skim', 'tongs', 'shovel', 'sledge', 'spoon', 'bar'], min(7, n)) * 2
    for i in range(n):
        x, L, k = x0 + X(gap) * i, r.uniform(1.75, 2.35), kinds[i]
        n0 = len(g.v)
        if k in ('shovel', 'sledge'):
            L *= .72
            g.tube([(x, d * .5, .1), (x, d * .5, L)], .018, wood('#a87c4a', along='z'), 6)
            if k == 'shovel':
                g.box(x - .12, x + .12, d * .5 - .02, d * .5, .0, .30, steel())
            else:
                g.box(x - .13, x + .13, d * .5 - .055, d * .5 + .055, .0, .13, I)
        else:
            g.tube([(x, d * .5, .0), (x, d * .5, L)], .013, I, 6)
            if k == 'rake':
                g.box(x - .13, x + .13, d * .5 - .02, d * .5 + .02, L, L + .07, I)
            elif k == 'skim':
                g.lathe([(.12, -.012), (0, -.02)], x, d * .5, L + .1, I, 14, 'y')
                g.ring(x, 0, L + .1, .10, .125, d * .5 - .02, d * .5 + .01, I, 14)
            elif k == 'spoon':
                g.ball(x, d * .5, L + .05, .065, I, 10)
            elif k == 'tongs':
                g.tube([(x + .05, d * .5 - .02, .0), (x + .02, d * .5 - .02, L * .72), (x - .06, d * .5 - .02, L * .86), (x + .0, d * .5 - .02, L)], .013, I, 6)
                g.tube([(x, d * .5, L * .72), (x + .08, d * .5, L * .86), (x + .03, d * .5, L)], .013, I, 6)
        _roll(g, r.uniform(-.05, .05), x, .0, n0)
        g.v[n0:] = [(vx, vy + d * .5 * (1 - vz / 1.35), vz) for vx, vy, vz in g.v[n0:]]


def whistle(K, g, u, y, d=-.25, steam=.5, k=1.):
    """brass steam whistle on a bent pipe with its pull chain; steam = rate of the leak that never stops"""
    x, z = X(u), Z(y, d)
    g.tube(_bend([(x - .30 * k, 0, z - .35 * k), (x - .30 * k, d, z - .35 * k), (x, d, z - .35 * k), (x, d, z)], .09), .035 * k, iron(), 8)
    g.lathe([(.05, 0), (.05, .04), (.085, .06), (.085, .10), (.03, .11), (.03, .15), (.08, .15), (.08, .52), (.05, .58), (.018, .60), (.018, .66), (0, .67)], x, d, z, brass(), 16)
    g.tube([(x, d, z - .12 * k), (x + .22 * k, d, z - .08 * k)], .012, steel(), 5)
    links(g, [(x + .22 * k, d, z - .08 * k), (x + .22 * k, d, z - .9 * k)], .022, brass())
    g.lathe([(.03, 0), (.05, -.03), (.05, -.08), (0, -.10)], x + .22 * k, d, z - .9 * k, wood('#a83a2a'), 10)
    if steam:
        K.add_ambient('steam', u, SY(z + .62 * k, d), rate=steam)


# ================================================================================================= goods
CARD = ('#b08a5a', '#a67e4c', '#bc986a', '#9c7646', '#c2a076')
GOODS = ('cartons', 'sacks', 'drums', 'crates', 'reel', 'wrapped', 'tyres', 'pipes', 'barrels', 'coils', 'notices', 'doors')


def _pallet(g, x0, x1, d0, d1, z):
    W = wood(R().choice(['#b08a5a', '#9a7648', '#a88050', '#8a6e4c']), .6, .8, .7)
    for q in (x0 + .06, (x0 + x1) / 2, x1 - .06):
        g.box(q - .05, q + .05, d0 + .01, d1 - .01, z + .016, z + .10, W)
    g.box(x0, x1, d0, d0 + .10, z, z + .016, W)
    for k in range(6):
        y = d0 + (d1 - d0 - .10) * k / 5
        g.box(x0, x1, y, y + .10, z + .10, z + .12, W)
    return z + .12


def goods(g, x0, x1, d0, d1, z, h, kind=None, pallet=True, brand=None):
    """a load, everything in metres: from x0 to x1, depth d0 (front) to d1, standing on z, about h high. kind = one of GOODS (None = the dice choose), on a pallet or not;
    brand = word on the cartons. For whole pallets on the ground use load()"""
    r, kind = R(), kind or R().choice(GOODS[:9])
    if pallet:
        z, h = _pallet(g, x0, x1, d0, d1, z), h - .12
    w, xm, dp = x1 - x0, (x0 + x1) / 2, d1 - d0
    if kind in ('cartons', 'wrapped', 'notices'):
        bw = w / max(1, round(w / r.uniform(.36, .56)))
        bh = h / max(1, round(h / (r.uniform(.24, .36) if kind != 'notices' else .36)))
        nx, nz, tape = round(w / bw), max(1, round(h / bh)), flat('#cdb287', .35)
        tone, k = r.choice(CARD), 0
        for j in range(nz):
            for i in range(nx):
                if j == nz - 1 and nz > 1 and kind != 'wrapped' and r.random() < .30:
                    continue
                a, b, c = x0 + bw * i + .005, x0 + bw * (i + 1) - .005, z + bh * j
                y = d0 + .02 + r.uniform(0, .035) * (kind != 'wrapped')
                g.box(a, b, y, d1 - .02, c, c + bh - .005, flat(shade(tone, r.uniform(-.10, .10)), .9))
                g.quad((a + b) / 2 - .022, (a + b) / 2 + .022, c + .001, c + bh - .006, y - .003, tape)
                q = r.random()
                if kind == 'notices':
                    if k < 6:
                        _t('NOTICES', (a + b) / 2, c + bh * .5, min(.11, bw * .2), '#a82a24', 'StardosStencil-Bold.ttf', y=y - .006, wear=.1)
                    k += 1
                elif q < .28:
                    g.quad(a + .03, a + .03 + bw * .3, c + bh * .16, c + bh * .46, y - .005, flat('#ece6d8', .7))
                    for v in (.24, .32):
                        g.quad(a + .04, a + .02 + bw * .27, c + bh * v, c + bh * v + .010, y - .007, flat('#4a4450', .8))
                elif q < .42:
                    g.quad(b - .11, b - .03, c + bh * .62, c + bh * .86, y - .005, flat('#b83a30', .7))
        if brand and kind != 'notices':
            _t(brand, xm, z + bh * (nz // 2 + .5), min(.14, w * .13), '#5a3a2a', y=d0 + .012, wear=.3)
        if kind == 'wrapped':
            g.quad(x0 - .006, x1 + .006, z - .05, z + h + .01, d0 + .004, glass('#e4eef2', .20, .10, .25, '#e8eef2'))
            for _ in range(7):
                a, b = r.uniform(x0, x1 - .1), z + r.uniform(0, h * .9)
                _bar(g, (a, b), (a + r.uniform(.12, .5), b + r.uniform(-.12, .12)), d0 - .002, d0 + .002, .008, flat('#f0f6f8', .2))
    elif kind == 'sacks':
        n, m = max(1, round(w / .56)), max(1, int(h / .165))
        for j in range(m):
            k = n - (j % 2 if n > 1 else 0)
            if j == m - 1 and k > 1:
                k -= 1
            for i in range(k):
                x = xm + (i - (k - 1) / 2) * w / n + r.uniform(-.02, .02)
                g.ball(x, d0 + dp * .45 + r.uniform(-.02, .02), z + .085 + .150 * j, w / n * .53, cloth(r.choice(['#c4ac80', '#b89c70', '#cdb88e', '#a88e66']), None, .12, .9), 12, rz=.10, ry=dp * .44)
    elif kind == 'drums':
        n = max(1, round(w / .60))
        for j in range(max(1, int(h / .84))):
            for i in range(n):
                x, c = x0 + w * (i + .5) / n, r.choice(['#2f6a8a', '#a83e30', '#3f7a5c', '#d0a030', '#5a5c66', '#2f6a8a'])
                m = paint(c, .4, .4, .6, under=RUSTY)
                g.lathe([(.265, 0), (.28, .01), (.28, .27), (.292, .285), (.28, .30), (.28, .54), (.292, .555), (.28, .57), (.28, .82), (.27, .84), (.255, .82), (0, .82)], x, d0 + .30, z + .85 * j, m, 16)
                if r.random() < .5:
                    q = r.choice(['#e8c23a', '#e8e2d4', '#d86a2a'])
                    yy = d0 + .30 - .286
                    g.poly([(x - .085, yy, z + .85 * j + .43), (x, yy, z + .85 * j + .345), (x + .085, yy, z + .85 * j + .43), (x, yy, z + .85 * j + .515)], flat(q, .6))
    elif kind == 'crates':
        n = max(1, round(w / .78))
        m = max(1, round(h / .68))
        for j in range(m):
            k = n if j == 0 or n == 1 else r.choice((n, n - 1))
            for i in range(k):
                x = xm + (i - (k - 1) / 2) * w / n
                hh = h / m
                props._crate(g, x, d0 + .01 + .03 * j, w / n - .02, hh - .01, dp - .06, z + hh * j, r.choice(['#c08a50', '#b07e46', '#a87440']), r.choice(['B.I.W.', 'GLASS', 'HEAVY', 'FRAGILE', None]), r.choice((-1, 1)))
                for sd in (-.28, .28):
                    g.box(x + sd * w / n - .014, x + sd * w / n + .014, d0 + .002 + .03 * j, d0 + dp - .05, z + hh * j + .002, z + hh * (j + 1) - .004, steel(), skip='k')
    elif kind == 'reel':
        q = min(w, h) / 2 - .01
        W, y = wood('#a8824e', .5, .7, .6, 1., 'z'), d0 + .06
        g.lathe([(q, -.03), (q, .03)], xm, y, z + q, W, 30, 'y', False)
        g.lathe([(q, -.03), (0, -.03)], xm, y, z + q, W, 30, 'y', False)
        for k in range(8):
            a = math.pi * k / 4 + .2
            _bar(g, (xm + q * .30 * math.cos(a), z + q + q * .30 * math.sin(a)), (xm + q * .88 * math.cos(a), z + q + q * .88 * math.sin(a)), y - .045, y - .03, .07, W)
            _riv(g, xm + q * .72 * math.cos(a), y - .045, z + q + q * .72 * math.sin(a), .022, steel())
        g.lathe([(q * .30, -.05), (q * .24, -.055), (q * .24, -.035), (0, -.035)], xm, y, z + q, steel(), 18, 'y')
        g.lathe([(q * .16, -.037), (0, -.037)], xm, y, z + q, liner(), 14, 'y')
        g.lathe([(q * .80, .03), (q * .80, dp - .16)], xm, y, z + q, rubber(), 26, 'y')
        g.lathe([(q, dp - .16), (q, dp - .10)], xm, y, z + q, W, 30, 'y', False)
        for sd in (-1, 1):
            g.box(xm + sd * q * .62 - .06, xm + sd * q * .62 + .06, d0 + .01, d1 - .05, z, z + .10, wood('#8a6a44'))
        text('ROLL WITH CARE', xm, z + q * 1.58, .085, flat('#5a2a24', .8), 'StardosStencil-Bold.ttf', y=y - .05, ext=.001, bev=0, name='text sharp', width=min(.62, q * 1.1))
    elif kind == 'tyres':
        n = max(1, round(w / .64))
        for i in range(n):
            x = x0 + w * (i + .5) / n
            for j in range(max(1, int(h / .185) - r.randrange(0, 2))):
                g.lathe([(.17, .02), (.27, 0), (.31, .035), (.31, .145), (.27, .18), (.17, .16), (.17, .02)], x + r.uniform(-.02, .02), d0 + .33, z + .183 * j, rubber(), 18)
    elif kind == 'pipes':
        q = r.choice((.075, .095, .12))
        m = metal(r.choice(['#7a7c84', '#8a5a40', '#5a6a72']), .45, .5, .5)
        n, k, j = int(w / (2 * q)), 0, 0
        while q + j * q * 1.74 < h - q * .5 and n - j > 0:
            for i in range(n - j % 2):
                x, zz = x0 + q + (j % 2) * q + 2 * q * i + (w - 2 * q * n) / 2, z + q + j * q * 1.74
                if j and r.random() < .05:
                    continue
                y = d0 + .02 + r.uniform(0, .05)
                g.ring(x, 0, zz, q * .78, q * .985, y, y + dp * .5, m, 14)
                g.lathe([(q * .80, 0), (0, 0)], x, y + .05, zz, liner(), 12, 'y')
            j += 1
        for x in (x0 + .02, x1 - .02):
            g.box(x - .03, x + .03, d0 + .06, d0 + .12, z - .02, z + j * q * 1.74 + .1, struct('#c8a23a'))
    elif kind == 'barrels':
        n = max(1, round(w / .62))
        for j in range(max(1, int(h / .80))):
            for i in range(n):
                x, W = x0 + w * (i + .5) / n, wood(r.choice(['#8a5a34', '#7a4e2e', '#96683e']), .6, .5, .7, 1., 'z')
                g.lathe([(.22, 0), (.27, .18), (.29, .40), (.27, .62), (.22, .80), (.20, .80), (.20, .77), (0, .77)], x, d0 + .31, z + .81 * j, W, 18)
                for a, q in ((.06, .245), (.20, .280), (.58, .283), (.72, .247)):
                    g.lathe([(q, 0), (q + .010, .0), (q + .010, .05), (q, .05)], x, d0 + .31, z + .81 * j + a, iron(), 18)
    elif kind == 'coils':
        q = min(w * .5, h * .5) - .01
        m = [metal(c, .3, .25, .4) for c in ('#9aa0a8', '#868c96', '#a8aeb4')]
        for k in range(6):
            g.ring(xm, 0, z + q, q * (.42 + .097 * k), q * (.42 + .097 * (k + 1)) - .004, d0 + .02 + .012 * (k % 2), d1 - .05, m[k % 3], 30)
        for a in (.6, 2.2, 3.9, 5.4):
            _bar(g, (xm + q * .40 * math.cos(a), z + q + q * .40 * math.sin(a)), (xm + q * 1.005 * math.cos(a), z + q + q * 1.005 * math.sin(a)), d0 + .005, d0 + .018, .035, flat('#2c2a34', .4))
        for sd in (-1, 1):
            g.box(xm + sd * q * .62 - .06, xm + sd * q * .62 + .06, d0 + .01, d1 - .05, z, z + .11, wood('#8a6a44'))
    elif kind == 'doors':                                                   # front doors of houses that are gone, numbers and all
        n = max(3, int(w / .34))
        cols = r.sample(['#7a2a30', '#2f5a8a', '#3f7a5c', '#d8a83a', '#8a4a6a', '#e0d8c4', '#4a3a6a', '#c8602e'], min(8, n))
        for i in range(n):
            x, y, hh = x0 + .42 + (w - .84) * i / max(1, n - 1), d1 - .05 - (dp - .12) * i / n, min(h, 1.98) - r.uniform(0, .06)
            n0, m = len(g.v), paint(cols[i % len(cols)], .4, .45, .6, under='#8a7050')
            g.box(x - .41, x + .41, y - .035, y, z, z + hh, m)
            e = paint(shade(cols[i % len(cols)], -.22), .4, .4, .6, under='#8a7050')
            for a, b in ((-.31, -.04), (.04, .31)):
                for c, q in ((.12, .74), (1.02, hh - .14)):
                    g.box(x + a, x + b, y - .045, y - .03, z + c, z + q, e if (i % 2 or c < 1) else glass('#c8d8d8', .15, .1, .4))
            g.box(x - .13, x + .13, y - .055, y - .035, z + .84, z + .91, brass())
            g.ball(x + .34, y - .06, z + .95, .035, brass(), 8)
            _roll(g, r.uniform(-.035, .035), x, z, n0)
            _t(str((17, 4, 23, 86, 9, 112, 31, 50)[i % 8]), x - .20, z + 1.52 if hh > 1.7 else z + hh * .8, .13, '#e8d8a8', 'AlfaSlabOne-Regular.ttf', y=y - .05, wear=.1)


def load(g, u, y=217, kind=None, w=1.15, h=1.05, n=1, gap=.12, pallet=True, deep=.55, brand=None):
    """n pallets with goods standing on the ground along the wall (kind: see GOODS, or a list); w, h, gap in metres"""
    d, x0 = D(y), X(u) - (n * w + (n - 1) * gap) / 2
    for i in range(n):
        a, hh = x0 + i * (w + gap), h * (R().uniform(.72, 1.05) if n > 1 else 1.)
        goods(g, a, a + w, d, d + deep, 0., hh, kind[i % len(kind)] if isinstance(kind, (list, tuple)) else kind, pallet, brand)


# ================================================================================================= port and yard
LINES = {                                                                   # shipping lines: paint, lettering, mark
    'GREYLINE': ('#6c7482', '#e8e4da', 'tri'),
    'RIVERLINE': ('#2f6a8a', '#eef0ea', 'wave'),
    'BELLWETHER': ('#a2402f', '#f0e4c8', 'bell'),
    'MARIGOLD': ('#cc8628', '#3a2430', 'flower'),
    'BRINE BROS.': ('#3f7a5c', '#eee6d0', 'fish'),
    'SALT & STERN': ('#d8d0bc', '#2a3e5a', 'anchor'),
    'PELICAN & SON': ('#7a3444', '#f0d8a8', 'bird'),
    'ORRIN BAY': ('#39497a', '#e8e0cc', 'star'),
}


@art2d.cached
def _mark(kind, name=None, v=1):
    """sign of a shipping line, with its name behind it when name is given; white on clear"""
    n, W = 190, 'white'
    f = art2d.font('BowlbyOne-Regular.ttf' if name and len(name) < 10 else 'AlfaSlabOne-Regular.ttf', 150)
    q = ImageDraw.Draw(Image.new('L', (8, 8))).textbbox((0, 0), name or 'I', font=f)
    im = Image.new('RGBA', (n + (40 + q[2] - q[0] + 12 if name else 0), n + 8), (255, 255, 255, 0))
    d, c = ImageDraw.Draw(im), n / 2 + 4
    P = lambda a, k: (c + k * math.sin(a), c - k * math.cos(a))
    if kind == 'tri':
        d.polygon([(c, 14), (n - 4, n - 10), (12, n - 10)], fill=W)
        d.polygon([(c, 78), (c + 34, n - 34), (c - 34, n - 34)], fill=(255, 255, 255, 0))
    elif kind == 'wave':
        for k in range(3):
            y = 46 + 46 * k
            d.line([(12 + 4 * i, y + 15 * math.sin(i * .30)) for i in range(43)], fill=W, width=22, joint='curve')
    elif kind == 'bell':
        d.pieslice((c - 52, 26, c + 52, 130), 180, 360, fill=W)
        d.polygon([(c - 52, 76), (c + 52, 76), (c + 72, 146), (c - 72, 146)], fill=W)
        d.ellipse((c - 17, 142, c + 17, 176), fill=W)
        d.ellipse((c - 11, 12, c + 11, 34), fill=W)
    elif kind == 'flower':
        for k in range(8):
            x, y = P(k * math.pi / 4, 54)
            d.ellipse((x - 27, y - 27, x + 27, y + 27), fill=W)
        d.ellipse((c - 26, c - 26, c + 26, c + 26), fill=(255, 255, 255, 0))
    elif kind == 'fish':
        d.ellipse((10, 48, 146, 142), fill=W)
        d.polygon([(130, 95), (n - 2, 40), (n - 2, 150)], fill=W)
        d.ellipse((36, 78, 52, 94), fill=(255, 255, 255, 0))
    elif kind == 'anchor':
        d.ellipse((c - 21, 8, c + 21, 50), outline=W, width=13)
        d.rectangle((c - 10, 48, c + 10, 172), fill=W)
        d.rectangle((c - 44, 62, c + 44, 80), fill=W)
        d.arc((c - 68, 44, c + 68, 180), 20, 160, fill=W, width=20)
    elif kind == 'bird':
        d.ellipse((20, 18, 98, 96), fill=W)
        d.polygon([(66, 26), (n - 4, 74), (n - 20, 96), (96, 150), (64, 92)], fill=W)
        d.polygon([(20, 60), (66, 88), (52, n - 6), (8, n - 6)], fill=W)
        d.ellipse((58, 40, 72, 54), fill=(255, 255, 255, 0))
    else:
        d.polygon([P(k * math.pi / 5, 90 if k % 2 == 0 else 38) for k in range(10)], fill=W)
    if name:
        d.text((n + 40 - q[0], (im.height - q[3] + q[1]) / 2 - q[1]), name, font=f, fill=W)
    return im


def container(g, u, d=0., z=0., line=None, view='side', size=20, ajar=0, fill='cartons', color=None, rust=.5, dents=None, lit=0, at=(0., None, 1.)):
    """steel container, its front at depth d, standing z metres up. line = one of LINES, view side or end (the doors), size 20 or 40 feet, ajar = degrees the doors stand open,
    fill = goods inside (see GOODS) or home (somebody sleeps here), lit = watts of a lamp in it, at = (metres to the right, height of its middle, size) of the name on a side. 20 feet are 170 units, an end is 68, all are 69 high. Returns (width, height) in metres"""
    r, x, H = R(), X(u), 2.59
    name = line or r.choice(list(LINES))
    c0, ink, mark = LINES.get(name, ('#6c7482', '#e8e4da', 'star'))
    c = color or shade(c0, r.uniform(-.14, .08))
    L, W = 6.06 if size == 20 else 12.19, 2.44
    side = view == 'side'
    w, dp = (L, W) if side else (W, 3.1)                                    # (nobody sees how deep it is, but a long roof would hide the sky)
    x0, x1, t = x - w / 2, x + w / 2, .15
    m, fr = tin(c, rust, .75, 3.4, 2.4, z + d - .2, gz=z), struct(shade(c, -.20), .6)
    skin(g, x0, x1, (d + .02, z + H - .02), (d + dp, z + H - .02), tin(shade(c, -.26), min(1., rust * 1.3), .9, 9., 2.4, gz=-9.), .28, .02, TRAP)
    for a, b in ((x0, x0 + t), (x1 - t, x1)):
        g.box(a, b, d, d + dp, z, z + H, fr)
    g.box(x0 + t, x1 - t, d + .004, d + .12, z, z + .15, fr)
    g.box(x0 + t, x1 - t, d + .004, d + .12, z + H - .11, z + H, fr)
    g.box(x0 + t, x1 - t, d + dp - .12, d + dp, z + H - .11, z + H + .004, fr)
    for a in (x0 - .004, x1 - .174):                                        # corner castings
        for b in (z - .002, z + H - .116):
            g.box(a, a + .178, d - .010, d + .17, b, b + .118, metal(shade(c, -.35), .5, .6, .6, .5))
            g.poly([(a + .089 + .045 * math.cos(q), d - .0125, b + .059 + .030 * math.sin(q)) for q in (k * math.pi / 5 for k in range(10))], liner())
    num = f"{''.join(ch for ch in name if ch.isalpha())[:3]}U {r.randrange(100000, 999999)} {r.randrange(10)}"
    if side:
        nd = r.choice((0, 0, 1, 1, 2)) if dents is None else dents
        dd = [(r.uniform(x0 + .7, x1 - .7), r.uniform(z + .5, z + 1.7), r.uniform(.25, .60), r.uniform(.05, .13)) for _ in range(nd)]
        fn = (lambda a, b: sum(k * math.exp(-((a - p) ** 2 + (b - q) ** 2) / (s_ * s_)) for p, q, s_, k in dd)) if dd else None
        skin(g, x0 + t, x1 - t, (d + .055, z + .15), (d + .055, z + H - .11), m, .28, .036, TRAP, dent=fn)
        g.quad(x0 + t, x1 - t, z + .15, z + H - .11, d + .20, liner())
        if size == 20:
            for sd in (-1, 1):
                g.quad(x + sd * 1.0 - .17, x + sd * 1.0 + .17, z + .025, z + .125, d + .001, liner())
        path = _mark(mark, name)
        iw, ih = Image.open(path).size
        h = min(1.02, (w - 1.3) / iw * ih) * at[2]
        _hang(lettering(path, ink, .15 + .12 * rust, 'ribs', .28, x0 + t, ghost=.42), x + at[0] + (0 if size == 20 else -w * .12), z + (at[1] or H * .55), h * iw / ih, h, d + .008)
        _t(num, x1 - .62, z + H - .26, .115, ink, y=d + .012, wear=.25)
        for k, q in enumerate(('MAX. GROSS 24 000 KG', 'TARE 2 210 KG')):
            _t(q, x0 + .60, z + .38 - .10 * k, .055, ink, y=d + .012, wear=.2)
    else:
        if not ajar:
            g.box(x0 + t, x1 - t, d + .30, d + .36, z + .15, z + H - .11, liner())
        hw = (w - 2 * t) / 2
        if ajar:
            y1 = d + 2.3
            g.box(x0 + .05, x1 - .05, y1, y1 + .05, z, z + H, flat('#3a3440', .9))
            g.box(x0 + .05, x1 - .05, d + .02, y1, z + .10, z + .15, wood('#6a5444', .8, .9, .9))
            if fill == 'home':
                _home(g, x0 + t, x1 - t, d + .18, z + .15, r)
            elif fill:
                goods(g, x0 + t + .06, x1 - t - .06, d + .45, d + 1.4, z + .15, 1.75, fill, False)
            if lit:
                geo.light('POINT', (x + .3, d + .5, z + 1.9), lit, '#ffc070', .10)
        for sd in (-1, 1):
            a, b = (x0 + t, x) if sd < 0 else (x, x1 - t)
            n0 = len(g.v)
            g.box(a + .004, b - .004, d + .02, d + .06, z + .15, z + H - .11, m)
            for k in range(5):                                              # pressed fields
                q0 = z + .24 + k * (H - .42) / 5
                g.box(a + .09, b - .09, d + .006, d + .022, q0, q0 + (H - .42) / 5 - .10, m)
            for p, q in ((a, a + .025), (b - .025, b)):
                g.box(p, q, d + .012, d + .03, z + .16, z + H - .12, rubber())
            for k in range(4):                                              # hinges
                q0, e = z + .36 + k * .58, a if sd < 0 else b
                g.box(e - .06, e + .06, d - .006, d + .03, q0, q0 + .09, fr)
            for f in (.27, .73):                                            # locking bars with cams and handles
                p = a + (b - a) * f
                g.tube([(p, d - .035, z + .04), (p, d - .035, z + H - .04)], .019, galv(), 8)
                for q0 in (.07, .55, 1.35, 2.05, H - .09):
                    g.box(p - .04, p + .04, d - .03, d + .012, z + q0 - .025, z + q0 + .025, fr)
                q0 = z + (1.02 if f < .5 else 1.12)
                _bar(g, (p, q0), (p + .30 * (1 if f < .5 else -1), q0 - .02), d - .062, d - .045, .032, galv())
                g.box(p + (.24 if f < .5 else -.28), p + (.28 if f < .5 else -.24), d - .066, d - .004, q0 - .05, q0 + .04, steel())
            if ajar:
                ang = ajar if (sd > 0 or ajar > 60) else ajar * .25
                g.turn(math.radians(-ang * sd) * -1, x0 + t if sd < 0 else x1 - t, d + .02, n0)
        if not ajar:
            _t(num, x + hw * .5, z + H - .32, .10, ink, y=d - .002, wear=.2)
            path = _mark(mark)
            _hang(lettering(path, ink, .35), x - hw * .5, z + 1.72, .62, .62, d - .003)
            for k in range(4):
                g.quad(x + hw * .24, x + hw * (.52 + .2 * ((k * 7) % 3) / 2), z + 1.86 - .07 * k, z + 1.89 - .07 * k, d - .002, flat(ink, .7))
    return w, H


def _home(g, x0, x1, d, z, r):
    """somebody lives in a container: mattress, blanket, a drawing on the wall, boots, a candle in a tin"""
    w = x1 - x0
    g.box(x0 + .1, x0 + 1.75, d + .7, d + 1.35, z, z + .20, cloth('#c8c0b4', '#8a9ab0', .10))
    g.sheet(lambda a, v: (x0 + .55 + 1.15 * a, d + .66 + .72 * v, z + .24 + .05 * math.sin(a * 9 + v * 4) + (.14 * math.sin(a * math.pi) if v > .4 else 0) - (.18 if v < .06 else 0)), 12, 6, cloth('#a8443a', '#d8b058', .16))
    g.ball(x0 + .34, d + 1.0, z + .27, .20, cloth('#d8d4c8'), 10, rz=.10, ry=.24)
    for a in (0, .15):
        g.box(x1 - .42 + a, x1 - .31 + a, d + .42, d + .66, z, z + .09, flat('#4a3428', .6))
        g.box(x1 - .42 + a, x1 - .31 + a, d + .54, d + .66, z + .09, z + .26, flat('#4a3428', .6))
    g.lathe([(.05, 0), (.05, .10)], x1 - .62, d + .5, z, steel(), 10)
    g.tube([(x1 - .62, d + .5, z + .05), (x1 - .62, d + .5, z + .17)], .022, flat('#f0e8d4'), 8)
    g.lathe([(0, .0), (.014, .02), (.007, .05), (0, .07)], x1 - .62, d + .5, z + .17, emit('#ffc060', 30, 5.), 8)
    geo.light('POINT', (x1 - .62, d + .36, z + .62), 42, '#ffae50', .05)
    geo.card(art2d.chalk('sun'), x0 + w * .60, z + 1.42, .62, .56, y=d + 2.0, name='card sharp')
    for k, c in enumerate(('#c23a34', '#e8e0d0', '#4a7aa0')):               # washing on a string
        garment(g, x0 + .34 + .30 * k, d + 1.6, z + 1.98, ('shirt', 'towel', 'sock')[k], c)
    g.tube([(x0, d + 1.6, z + 2.02), (x0 + .6, d + 1.6, z + 1.97), (x0 + 1.3, d + 1.6, z + 2.02)], .006, flat('#d8d0c0'), 4)


def stack(g, u0, u1, rows=3, d=0., lines=None, ends=.35, long=.15, rust=.5):
    """wall of containers from x u0 to u1, columns of different height up to rows, sides and door ends mixed. lines = names from LINES to choose from.
    Returns [(u left, u right, top line), ...] of the columns"""
    r, x, out, last = R(), X(u0), [], None
    names = list(lines or LINES)
    while x < X(u1) - 1.2:
        left = X(u1) - x
        q = r.random()
        view, size, w = ('end', 20, 2.44) if q < ends or left < 5.4 else ('side', 40, 12.19) if q > 1 - long and left > 11. else ('side', 20, 6.06)
        n = max(1, rows - (r.random() < .38) - (r.random() < .12))
        for k in range(n):
            nm = r.choice([v for v in names if v != last] or names)
            last = nm
            container(g, U(x + w / 2 + r.uniform(-.03, .03)), d + r.uniform(0, .05), k * 2.595, nm, view, size, rust=rust * r.uniform(.6, 1.3), dents=None if view == 'side' and size == 20 else 0)
        out.append((U(x), U(x + w), SY(n * 2.595, d)))
        x += w + r.uniform(.05, .14)
    return out


def _clothcard(path, fn, nu=16, nv=8, name='cloth sharp', rough=.9, glow=0.):
    """a picture on cloth: fn(u, v) -> (x, y, z), v = 0 is the lower edge"""
    me = bpy.data.meshes.new(name)
    V = [fn(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]
    F = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    me.from_pydata(V, [], F)
    uv = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        p.use_smooth = True
        for li, vi in zip(p.loop_indices, p.vertices):
            uv.data[li].uv = ((vi % (nu + 1)) / nu, (vi // (nu + 1)) / nv)
    me.materials.append(picture(path, rough, glow))
    return link(bpy.data.objects.new(name, me))


@art2d.cached
def _banner(lines, sub, bg, ink, spray, w, h, v=2):
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    e = int(h * .035)
    d.rectangle((e, e, w - e, h - e), outline=ink, width=max(2, h // 60))
    top, n = h * (.10 if sub else .14), len(lines)
    hh = h * (.62 if sub else .76) / n
    d.polygon([(w * .035, h * .66), (w * .035 + h * .26, h * .66), (w * .035 + h * .13, h * .66 - h * .24)], fill=ink)
    d.polygon([(w * .035 + h * .085, h * .62), (w * .035 + h * .175, h * .62), (w * .035 + h * .13, h * .54)], fill=bg)
    for i, t in enumerate(lines):
        art2d.line(d, t, 'BebasNeue-Regular.ttf', int(hh * 1.16), int(top + hh * i - hh * .02), ink, w * .84, x=w * .56)
    if sub:
        d.rectangle((e * 2, h * .77, w - e * 2, h * .775), fill=ink)
        art2d.line(d, sub, 'BarlowCondensed-Bold.ttf', int(h * .13), int(h * .79), ink, w * .9, x=w / 2)
    if spray:
        q = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(q).text((w * .54, h * .56), spray, font=art2d.fit(d, spray, 'SedgwickAveDisplay-Regular.ttf', w * .62, int(h * .62)), fill='#e0402e', anchor='mm')
        q = q.rotate(5, resample=Image.BICUBIC)
        im.alpha_composite(q.filter(ImageFilter.GaussianBlur(2.2)))
        im.alpha_composite(q)
    return im


def banner(g, u0, u1, y0, y1, lines=('BUILDING A BETTER', 'BELLWETHER'), sub='GREYLINE DEVELOPMENT', color='#2f3c5e', ink='#ece6d8', spray=None, d=-.10, wave=.05):
    """company banner on ropes, a little slack. spray = what somebody thinks of it, in red, e.g. 'FOR WHOM?'"""
    r, x0, x1, z1, z0 = R(), X(u0), X(u1), Z(y0, d), Z(y1, d)
    w, h, ph = x1 - x0, z1 - z0, r.uniform(0, 6)
    k = 700 / max(w, .1)
    dip = lambda a: .035 * h * (1 - (2 * a - 1) ** 2)
    f = lambda a, v: (x0 + w * a, d - wave * (.5 + .5 * math.sin(a * 17 + ph + v * 1.2)) * (.35 + .65 * (1 - v)) - .02, z0 + h * v - dip(a) + .02 * h * math.sin(a * 8 + ph) * (1 - v))
    ob = _clothcard(_banner(tuple(lines), sub, color, ink, spray, 700, int(max(120, h * k))), f, 40, 6, 'banner sharp')
    n = max(2, round(w / 1.6))
    for i in range(n + 1):
        a = i / n
        x, y, z = f(a, 1.)
        g.lathe([(.035, -.005), (.018, -.006)], x + (.05 if i == 0 else -.05 if i == n else 0), y - .012, z - .05, brass(), 10, 'y')
        g.tube([(x + (.05 if i == 0 else -.05 if i == n else 0), y - .02, z - .05), (x + r.uniform(-.05, .05), 0, z + .26)], .009, rope_(), 4)
    for sd, x in ((-1, x0), (1, x1)):
        g.tube([(x, d - .02, z0 + .03), (x + sd * .22, 0, z0 - .22)], .009, rope_(), 4)
    return ob


def rope_():
    """hemp rope"""
    return flat('#c8a868', .9)


@art2d.cached
def _sold(words, sub, foot, v=2):
    im = Image.new('RGBA', (460, 330), '#e8e2d2')
    d = ImageDraw.Draw(im)
    d.rectangle((9, 9, 450, 320), outline='#2f3c5e', width=7)
    d.polygon([(40, 88), (96, 88), (68, 34)], fill='#2f3c5e')
    art2d.line(d, sub[0], 'BarlowCondensed-Bold.ttf', 50, 24, '#2f3c5e', 330, x=280)
    art2d.line(d, sub[1], 'BarlowCondensed-Bold.ttf', 42, 72, '#2f3c5e', 330, x=280)
    d.rectangle((9, 236, 450, 320), fill='#2f3c5e')
    art2d.line(d, foot, 'BarlowCondensed-Bold.ttf', 56, 246, '#e8e2d2', 430, x=230)
    q = Image.new('RGBA', (460, 330), (0, 0, 0, 0))
    e = ImageDraw.Draw(q)
    e.rectangle((40, 122, 420, 226), fill='#c22c28')
    art2d.line(e, words, 'AlfaSlabOne-Regular.ttf', 84, 122, '#f6efe0', 360, x=230)
    im.alpha_composite(q.rotate(4, resample=Image.BICUBIC))
    return im


def siteboard(g, u, y=150, words='SOLD', sub=('GREYLINE', 'DEVELOPMENT'), foot='LOFTS WITH RIVER VIEW', w=1.9, d=-.12, posts=True, egg=True):
    """the company's board in front of a place it has bought, on two posts; y = its middle line. egg = somebody has thrown one"""
    x, z, h, W = X(u), Z(y, d), w * .717, wood('#8a7050', .6, .8, .9, along='z')
    if posts:
        for sd in (-1, 1):
            g.box(x + sd * w * .38 - .05, x + sd * w * .38 + .05, d + .02, d + .11, 0, z + h / 2 + .12, W)
            g.tube([(x + sd * w * .38, d + .09, z), (x + sd * w * .38, min(-.01, d + .5), z - .4)], .02, W, 5)
    g.box(x - w / 2, x + w / 2, d, d + .02, z - h / 2, z + h / 2, wood('#a08a68', .6, .8, .8))
    geo.card(_sold(words, tuple(sub), foot), x, z, w, h, y=d - .004, rough=.6, fade=.14, name='card sharp')
    for sx in (-.38, .38):
        for sz in (-.40, .40):
            _riv(g, x + sx * w, d - .004, z + sz * h, .018, steel())
    if egg:
        a, b = x + w * .22, z + h * .20
        g.lathe([(.075, -.0), (0, -.004)], a, d - .006, b, flat('#f4f0e4', .3), 9, 'y')
        g.lathe([(.034, -.004), (0, -.016)], a + .008, d - .006, b, flat('#f0b430', .25), 9, 'y')
        g.tube([(a - .01, d - .008, b - .05), (a - .012, d - .008, b - .26)], [.018, .006], flat('#f0d888', .3), 5)


def barbs(g, u0, u1, y, d=0., strands=3, coil=False, post=1.86, lean=1, arms=True, sag=.02):
    """barbed wire along a fence or a wall top whose edge is at screen line y: strands on slanting arms, lean -1 = towards the street; coil = rolls of it on top"""
    x0, x1, z, r = X(u0), X(u1), Z(y, d), R()
    I, wire = struct('#4e5a62', .5), metal('#8a8c94', .45, .5, .3)
    n = max(1, round((x1 - x0) / post))
    p = (x1 - x0) / n
    P = lambda k: (d - lean * .085 * (k + .6), z + .11 * (k + .75))
    for i in range(n + 1):
        if arms:
            a, b = P(-.6), P(strands - .75)
            g.tube([(x0 + p * i, a[0], a[1] - .06), (x0 + p * i, b[0], b[1])], .016, I, 5)
    for k in range(strands):
        yy, zz = P(k)
        for i in range(n):
            a = x0 + p * i
            f = lambda t: zz - sag * (1 - (2 * t - 1) ** 2) * (1 + .6 * ((i * 7 + k) % 3))
            g.tube([(a + p * t, yy, f(t)) for t in (0, .25, .5, .75, 1.)], .0065, wire, 4, False)
            m = max(2, int(p / .17))
            for q in range(m):
                t = (q + .5 + .3 * (k % 2)) / m
                x, v = a + p * t, f(t)
                e = r.uniform(.5, 1.1)
                for c in (e, e + 1.57):
                    dx, dz = .034 * math.cos(c), .034 * math.sin(c)
                    g.poly([(x - dx, yy - .006, v - dz), (x - dx * .1 + dz * .14, yy - .008, v - dz * .1 - dx * .14), (x + dx, yy - .006, v + dz), (x + dx * .1 - dz * .14, yy - .008, v + dz * .1 + dx * .14)], wire)
    if coil:
        yy, zz = P(strands * .5)
        R0, t, pts = .24, 0., []
        while x0 + t * .034 < x1:
            a = t * .62
            pts.append((x0 + t * .034 + .03 * math.sin(t * .21), yy + R0 * .8 * math.sin(a), zz + .16 + R0 * math.cos(a) * (1 + .08 * math.sin(t * .13))))
            t += 1
        g.tube(pts, .007, wire, 4, False)
        for q in range(0, len(pts), 5):
            x, y_, v = pts[q]
            g.poly([(x - .035, y_ - .004, v), (x, y_ - .004, v - .012), (x + .035, y_ - .004, v), (x, y_ - .004, v + .012)], wire)


def _mesh(g, x0, x1, z0, z1, y, mat, p=.105, w=.0115, holes=(), curl=True):
    """chain link in metres: two sets of slanting wires, cut where holes = [[(x, z), ...], ...] are"""
    r, H = R(), z1 - z0

    def cuts(c, sd, poly):
        out = []
        for (ax, az), (bx, bz) in zip(poly, poly[1:] + poly[:1]):           # line x = c + sd * (z - z0)
            fa, fb = ax - c - sd * (az - z0), bx - c - sd * (bz - z0)
            if fa * fb < 0:
                k = fa / (fa - fb)
                out.append((az + (bz - az) * k - z0) / H)
        return sorted(out)
    for sd in (1, -1):
        c = x0 - (H if sd > 0 else 0.) - ((x0 - (H if sd > 0 else 0.)) % p)
        while c < x1 + (0 if sd > 0 else H):
            a, b = (x0 - c) / (sd * H), (x1 - c) / (sd * H)
            lo, hi = max(0., min(a, b)), min(1., max(a, b))
            runs = [(lo, hi)] if hi - lo > .004 else []
            ends = []
            for poly in holes:
                q = cuts(c, sd, poly)
                for t0, t1 in zip(q[::2], q[1::2]):
                    new = []
                    for r0, r1 in runs:
                        new += [(s0, s1) for s0, s1 in ((r0, min(r1, t0)), (max(r0, t1), r1)) if s1 - s0 > .004]
                    runs = new
                    ends += [(t0, 1), (t1, -1)]
            yy = y - .004 * sd
            o = w * .354
            for t0, t1 in runs:
                xa, za, xb, zb = c + sd * H * t0, z0 + H * t0, c + sd * H * t1, z0 + H * t1
                g.poly([(xa + sd * o, yy, za - o), (xb + sd * o, yy, zb - o), (xb - sd * o, yy, zb + o), (xa - sd * o, yy, za + o)], mat)
            if curl:                                                        # the cut ends stand up
                for t, k in ends:
                    if lo < t < hi and r.random() < .8:
                        xa, za, L = c + sd * H * t, z0 + H * t, r.uniform(.03, .10)
                        g.tube([(xa, yy, za), (xa + sd * k * L * .5, yy - L * .5, za + k * L * .4), (xa + sd * k * L * .5 + r.uniform(-.03, .03), yy - L * 1.1, za + k * L * .3 - r.uniform(0, .05))], w * .5, mat, 4, False)
            c += p


def _blob(u, y, w, h, d, r, n=11, foot=False):
    """ragged outline in metres of a hole whose middle and size are given in units"""
    x, z, a, b = X(u), Z(y, d), X(w) / 2, h / S / 2 * 1.05
    q = [(x + a * r.uniform(.72, 1.1) * math.cos(t), z + b * r.uniform(.78, 1.1) * math.sin(t)) for t in (2 * math.pi * k / n for k in range(n))]
    return [(px, max(pz, -.1)) for px, pz in q]


def fence(g, u0, u1, y0=130, y1=214, post=52, holes=(), barb=3, coil=False, mesh=.105, color='#a2adb4', rust=.3, gaps=(), signs=(), braces=True, d=None, sheet_=()):
    """chain-link fence one sees through, posts every `post` units, barbed wire on top. holes = [(u, y, w, h), ...] cut into it, with a 5th entry 'flap' the wire is folded back
    beside the hole, 'tied' = mended with wire; gaps = [(ua, ub)] for a fencegate; signs = [(u, y, name of SIGNS)]; sheet_ = [(ua, ub)] stretches covered with old sheets"""
    r, d = R(), D(y1) if d is None else d
    z1, m = Z(y0, d), metal(color, .45, rust, .3, .7)
    I = metal('#8a949c', .4, rust, .5, .8)
    polys, flaps = [], []
    for h in holes:
        poly = _blob(*h[:4], d, r)
        polys.append(poly)
        flaps.append((h, poly))
    cut = sorted((X(a), X(b)) for a, b in gaps)
    runs, x = [], X(u0)
    for a, b in cut:
        runs.append((x, a))
        x = b
    runs.append((x, X(u1)))
    for a, b in runs:
        if b - a < .1:
            continue
        _mesh(g, a, b, .04, z1 - .03, d, m, mesh, holes=polys)
        for z in (z1 - .02,):
            g.tube([(a, d + .02, z), (b, d + .02, z)], .024, I, 8)
        for z in (.09, z1 * .5):
            q = [a] + [v for poly in polys for v in (min(p[0] for p in poly), max(p[0] for p in poly)) if min(p[1] for p in poly) < z < max(p[1] for p in poly) and a < v < b] + [b]
            for s0, s1 in zip(q[::2], q[1::2]):
                g.tube([(s0, d + .008, z), (s1, d + .008, z)], .006, m, 4)
        n = max(1, round((b - a) * S / post))
        for i in range(n + 1):
            x = a + (b - a) * i / n
            end = i in (0, n)
            q = .046 if end else .034
            g.tube([(x, d + .035, 0), (x, d + .035, z1 + .02)], q, I, 10)
            g.ball(x, d + .035, z1 + .03, q * 1.25, I, 8)
            g.lathe([(q * 2.2, 0), (q * 2.0, .05), (q, .08)], x, d + .035, 0, concrete('#8a868a', .9, 0), 10)
            for k in range(5):
                g.tube([(x - q * 1.1, d - .012, z1 * (.14 + .18 * k)), (x + q * 1.1, d - .012, z1 * (.14 + .18 * k) + .012)], .006, m, 4)
            if braces and end and n > 1:
                sd = 1 if i == 0 else -1
                g.tube([(x, d + .03, z1 * .82), (x + sd * (b - a) / n * .92, d + .03, .10)], .018, I, 6)
        if barb:
            barbs(g, U(a), U(b), y0, d, barb, coil, (b - a) / n)
    for h, poly in flaps:
        if len(h) < 5:
            continue
        xs, zs = [p[0] for p in poly], [p[1] for p in poly]
        xm, hw, zb, zt = (min(xs) + max(xs)) / 2, (max(xs) - min(xs)) / 2, max(.05, min(zs)), max(zs)
        if h[4] == 'flap':                                                  # the cut piece, folded over like the corner of a page
            sd = r.choice((-1, 1))
            q = [(xm + sd * hw * .95, zt), (xm + sd * hw * 1.0, zb + .02), (xm + sd * hw * 2.0, zb + (zt - zb) * .30), (xm + sd * hw * 1.85, zt - (zt - zb) * .12)]
            _patch(g, q[::sd], d - .07, m, mesh)
            g.tube([(a, d - .07, b) for a, b in q[1:] + q[:1]], .009, m, 4, False)
        elif h[4] == 'tied':
            for k in range(5):
                z = zb + (zt - zb) * (k + .7) / 6
                a = hw * (1 - (2 * (k + .7) / 6 - 1) ** 2) ** .5 + .05
                g.tube([(xm - a, d - .012, z), (xm - a * .3, d - .03, z + r.uniform(-.06, .06)), (xm + a * .3, d - .02, z + r.uniform(-.06, .06)), (xm + a, d - .012, z + r.uniform(-.05, .05))], .009, flat('#b86a3a', .6), 4, False)
    for a, b in sheet_:                                                     # old sheets wired on from inside
        xa, xb = X(a), X(b)
        while xa < xb - .2:
            w = min(r.uniform(.8, 1.0), xb - xa)
            n0, zt = len(g.v), z1 * r.uniform(.78, .95)
            skin(g, xa, xa + w, (d + .10, .02), (d + .10, zt), tin(r.choice(['#7a8a92', '#8a5a44', '#5a7268', '#96907e']), .7, h=3.), .13, .025)
            _roll(g, r.uniform(-.02, .02), xa + w / 2, 0, n0)
            xa += w * .94
    for q in signs:
        if isinstance(q[2], str):
            notice(g, q[2], q[0], q[1], .74, d - .02)
        else:
            notice(g, None, q[0], q[1], .74, d - .02, kind=q[2][0], lines=q[2][1:])
    return z1


def _patch(g, q, y, mat, p):
    """chain link inside a convex outline q = [(x, z), ...]"""
    x0, x1, z0, z1 = min(a for a, _ in q), max(a for a, _ in q), min(b for _, b in q), max(b for _, b in q)
    H = z1 - z0
    for sd in (1, -1):
        c = x0 - H - (x0 % p)
        while c < x1 + H:
            t = []
            for (ax, az), (bx, bz) in zip(q, q[1:] + q[:1]):
                fa, fb = ax - c - sd * (az - z0), bx - c - sd * (bz - z0)
                if fa * fb < 0:
                    k = fa / (fa - fb)
                    t.append(az + (bz - az) * k - z0)
            if len(t) == 2:
                a, b = sorted(t)
                o = .0042
                xa, za, xb, zb = c + sd * a, z0 + a, c + sd * b, z0 + b
                g.poly([(xa + sd * o, y - .004 * sd, za - o), (xb + sd * o, y - .004 * sd, zb - o), (xb - sd * o, y - .004 * sd, zb + o), (xa - sd * o, y - .004 * sd, za + o)], mat)
            c += p


def fencegate(g, u0, u1, y0=126, y1=214, open=(0, 0), chain=True, sign='clear', barb=2, slide=False, color='#a2adb4', d=None, mesh=.105):
    """double gate of tube and chain link between two strong posts. open = degrees each leaf is swung in, or with slide=True one leaf on wheels that is pushed aside by open[0] units.
    chain = a chain with a padlock where the leaves meet"""
    r, d = R(), (D(y1) if d is None else d)
    x0, x1, z1 = X(u0), X(u1), Z(y0, d)
    m, I = metal(color, .45, .3, .3, .7), metal('#7e8a94', .4, .35, .5, .8)
    for x in (x0, x1):
        g.tube([(x, d + .04, 0), (x, d + .04, z1 + .14)], .065, I, 12)
        g.ball(x, d + .04, z1 + .15, .078, I, 10)
        g.lathe([(.16, 0), (.15, .07), (.065, .10)], x, d + .04, 0, concrete('#8a868a', .9, 0), 12)
    w = (x1 - x0) / (1 if slide else 2) - .10

    def leaf(xh, sd, ang):
        n0, a, b = len(g.v), *sorted((xh + sd * .08, xh + sd * (.08 + w)))
        zb, zt = .10, z1 - .04
        _mesh(g, a, b, zb, zt, d, m, mesh)
        for p, q in (((a, zb), (b, zb)), ((a, zt), (b, zt)), ((a, zb), (a, zt)), ((b, zb), (b, zt)), ((a, (zb + zt) / 2), (b, (zb + zt) / 2)), ((a, zb) if sd > 0 else (b, zb), (b, zt) if sd > 0 else (a, zt))):
            g.tube([(p[0], d, p[1]), (q[0], d, q[1])], .024, I, 8)
        for z in (zb + .25, zt - .25):
            g.box(min(xh, xh + sd * .12), max(xh, xh + sd * .12), d - .02, d + .05, z - .035, z + .035, steel())
        if barb:
            barbs(g, U(a), U(b), y0 + 1, d, barb, False, w * .98, arms=True)
        if slide:
            for x in (a + .25, b - .25):
                g.lathe([(.085, -.02), (.085, .02), (0, .02)], x, d - .02, .085, steel(), 14, 'y')
        if ang and not slide:
            g.turn(math.radians(ang) * sd, xh, d, n0)
        elif slide:
            g.v[n0:] = [(vx + X(ang), vy - .09, vz) for vx, vy, vz in g.v[n0:]]
    leaf(x0, 1, open[0])
    if not slide:
        leaf(x1, -1, open[1])
        if chain and max(open) < 12:
            xm, zc = (x0 + x1) / 2, z1 * .5
            links(g, [(xm - .14, d - .04, zc + .05), (xm - .02, d - .07, zc - .10), (xm + .14, d - .04, zc + .03), (xm + .03, d + .05, zc + .08), (xm - .14, d - .03, zc + .06)], .034)
            links(g, [(xm - .02, d - .07, zc - .10), (xm - .02, d - .07, zc - .22)], .034)
            g.box(xm - .075, xm + .035, d - .10, d - .06, zc - .40, zc - .27, brass())
            g.tube([(xm - .055, d - .08, zc - .28), (xm - .055, d - .08, zc - .20), (xm + .015, d - .08, zc - .20), (xm + .015, d - .08, zc - .28)], .010, chrome(), 6)
        if max(open) < 5:
            g.box((x0 + x1) / 2 - .03, (x0 + x1) / 2 + .03, d - .05, d + .02, .0, .5, steel())
    else:
        g.box(x0 - .3, x1 + X(open[0]) + .2, d - .16, d - .06, -.01, .012, steel())
    if sign:
        notice(g, sign, U(x0 + .08 + w * .5) + (open[0] if slide else 0), SY(z1 * .70, d), .74, d - (.12 if slide else .03))


def caught(K, name, u, y, kind='bag', d=-.05, k=1.):
    """what the wind has left in a fence or on a wire: bag, paper, kite, scarf, balloon. It flutters around the point (u, y)"""
    r, x, z = R(), X(u), Z(y, d)
    with grab() as o:
        g = G('caught noink')
        if kind == 'bag':
            m, ph = cloth(r.choice(['#e8e8ee', '#d8dce4', '#8ab0c8']), None, .12, .4), r.uniform(0, 6)
            g.sheet(lambda a, v: (x + k * (.02 + .40 * a), d - k * (.05 * math.sin(a * 9 + ph) + .05 * math.sin(v * 7) * a), z + k * ((v - .5) * (.06 + .34 * math.sin(math.pi * min(1., a * 1.1 + .05))) - .10 * a + .02 * math.sin(a * 14 + v * 5))), 14, 8, m)
        elif kind == 'paper':
            _clothcard(art2d.newspaper(), lambda a, v: (x + k * (.0 + .34 * a), d - k * (.03 * math.sin(a * 6) + .05 * a), z + k * ((v - .5) * .46 - .06 * a)), 8, 6, 'paper noink')
        elif kind == 'kite':
            c = r.sample(['#d8402e', '#e8b83a', '#2f7ab0', '#3a9a6a'], 2)
            q = [(0, .34), (-.26, .06), (0, -.36), (.26, .06)]
            for i in range(4):
                a, b = q[i], q[(i + 1) % 4]
                g.poly([(x, d - .05, z + .02 * k), (x + a[0] * k, d - .02, z + a[1] * k), (x + b[0] * k, d - .02, z + b[1] * k)], cloth(c[i % 2]))
            for p, t in ((q[0], q[2]), (q[1], q[3])):
                g.tube([(x + p[0] * k, d - .035, z + p[1] * k), (x + t[0] * k, d - .035, z + t[1] * k)], .006, wood('#c8a878'), 4)
            tail = [(x + k * .07 * math.sin(t * 1.5), d - .03, z - k * (.36 + t * .11)) for t in range(7)]
            g.tube(tail, .005, flat('#e8e0d0'), 4)
            for i, (a, b, e) in enumerate(tail[1:]):
                for sd in (-1, 1):
                    g.poly([(a, b - .004, e), (a + sd * .05 * k, b - .004, e + .025 * k), (a + sd * .05 * k, b - .004, e - .025 * k)], cloth(c[i % 2]))
        elif kind == 'scarf':
            g.sheet(lambda a, v: (x + k * (.75 * a), d - k * .05 * math.sin(a * 8), z + k * ((v - .5) * .16 - .22 * a * a + .04 * math.sin(a * 7))), 16, 2, cloth('#c23a34', '#ece4d4', .11))
        else:
            g.ball(x + .06 * k, d - .05, z + .62 * k, .15 * k, paint('#d83a44', .12, 0, 0), 16, rz=.18 * k)
            g.tube([(x, d, z), (x + .03 * k, d - .02, z + .25 * k), (x + .06 * k, d - .05, z + .45 * k)], .004, flat('#e8e0d0'), 4)
        g.build()
    amp, sp = dict(bag=(9, 2.6), paper=(7, 2.2), kite=(5, 1.3), scarf=(6, 1.8), balloon=(5, .9))[kind]
    K.sprite(name, 'sway', u, y, o, amp=amp, speed=round(sp * r.uniform(.85, 1.15), 2))
    return o


def tarp(g, u, y=217, w=2.2, h=1.05, over='crates', color='#2f66a4', deep=.5, rope=True, patch=True, d=None):
    """tarpaulin roped down over something: crates, boat, car, piano, heap or machine show through as a shape. w, h in metres"""
    r, x0, d = R(), X(u) - w / 2, D(y) if d is None else d
    prof = dict(crates=[(0, .60), (.30, .62), (.34, 1.), (.72, .98), (.76, .70), (1., .68)], boat=[(0, .74), (.12, .86), (.5, .82), (.9, .92), (1., 1.)],
                car=[(0, .50), (.10, .56), (.28, .60), (.38, .98), (.70, 1.), (.82, .62), (1., .56)], piano=[(0, .95), (.10, 1.), (.90, 1.), (1., .95)],
                heap=[(0, .10), (.25, .62), (.5, 1.), (.75, .70), (1., .12)], machine=[(0, .42), (.30, .48), (.36, .95), (.58, 1.), (.64, .55), (1., .50)])[over]

    def crown(a):
        a = min(max(a, 0.), 1.)
        for (p, q), (s_, t) in zip(prof, prof[1:]):
            if a <= s_:
                k = (a - p) / max(1e-6, s_ - p)
                return (q + (t - q) * k * k * (3 - 2 * k)) * h
        return prof[-1][1] * h
    ph = [r.uniform(0, 6) for _ in range(3)]

    def f(a, v):
        e = min(1., v / .66)                                                # front fall, then over the top
        fold = (1 - e) * .055 * math.sin(a * w * 9 + ph[0] + 1.5 * math.sin(a * 5 + ph[1]))
        t = crown(a) * (1 + .010 * math.sin(a * 37 + ph[2]))
        z = .05 + .03 * math.sin(a * 13 + ph[1]) + (t - .05) * min(1., e ** .9)
        y_ = d + fold - .05 * (1 - e) + (deep + .02) * max(0., (v - .60) / .40)
        out = (.5 - a) * -.10 * (1 - e)
        return (x0 + a * w + out, y_, z - (.10 * h * max(0., (v - .85) / .15)))
    m = paint(color, .35, .25, .6, under=shade(color, .4))
    g.sheet(f, max(24, int(w * 14)), 12, m)
    g.tube([(p[0], p[1] - .006, p[2]) for p in (f(k / 30, 0) for k in range(31))], .014, m, 5, False)
    if patch:
        a, v = r.uniform(.2, .7), .34
        q = [f(a + p, v + s_) for p, s_ in ((0, 0), (.12, .02), (.13, .22), (.01, .20))]
        g.poly([(p[0], p[1] - .02, p[2]) for p in q], paint(shade(color, .3), .4, .2, .5))
    if rope:
        for a in (.16, .5, .84) if w > 1.6 else (.3, .7):
            g.tube([(p[0], p[1] - .014, p[2] + .006) for p in (f(a + .02 * math.sin(k * .5), k / 12) for k in range(13))], .012, rope_(), 5, False)
        for a, b in ((.16, .5), (.5, .84)) if w > 1.6 else ((.3, .7),):
            g.tube([(p[0], p[1] - .016, p[2]) for p in (f(a + (b - a) * k / 6, .30 + .05 * math.sin(k)) for k in range(7))], .010, rope_(), 5, False)
    for a in (.05, .95):                                                    # bricks on the hem
        p = f(a, 0)
        g.rbox(p[0], p[1] - .02, .0, .21, .11, .075, r.uniform(-.5, .5), stone('#9c4e3c', .9, .8, .4, False))


def hoarding(g, u0, u1, y=104, words='GREYLINE DEVELOPMENT', sub='PRIVATE PROPERTY', color='#525e7a', d=-.03, w=1.22, bills=('gig', 'lostcat', 'rooms'), hole=True, lights=0, brace=False):
    """builders' fence of painted boards from line y to the ground: company name across it, bills pasted low down, odd boards, a knot-hole. lights = number of small red lamps on top"""
    r, x0, x1, z1 = R(), X(u0), X(u1), Z(y, d)
    n = max(1, round((x1 - x0) / w))
    p, odd = (x1 - x0) / n, set(r.sample(range(n), max(1, n // 5)))
    for i in range(n):
        a, b, o = x0 + p * i, x0 + p * (i + 1), r.uniform(0, .014)
        c = color if i not in odd else r.choice(['#a8845a', '#6a5a50', shade(color, .25)])
        m = paint(shade(c, r.uniform(-.09, .09)), .7, .45, .95, under='#a08058') if i not in odd or c != '#a8845a' else wood('#a8845a', .6, .9, .9, .7, 'z')
        n0 = len(g.v)
        g.box(a + .004, b - .004, d - .02 - o, d, .02, z1 + r.uniform(-.02, .02), m)
        for z in (.3, z1 * .5, z1 - .25):
            for q in (a + .06, b - .06):
                _riv(g, q, d - .02 - o, z, .010, steel())
        if i in odd and r.random() < .5:
            _roll(g, r.uniform(-.012, .012), a, 0, n0)
    W = wood('#8a7050', .6, .8, .8)
    g.box(x0 - .02, x1 + .02, d - .055, d + .04, z1 - .01, z1 + .045, W)
    g.box(x0, x1, d - .05, d - .02, .0, .16, W)
    path = _word(words, 'BebasNeue-Regular.ttf', sub)
    iw, ih = Image.open(path).size
    h = min(z1 * .36, (x1 - x0) * .80 / iw * ih)
    wt = h * iw / ih
    q = _mark('tri')
    zt = z1 * .70
    _hang(lettering(path, '#e8e4d8', .30), (x0 + x1) / 2 + h * .55, zt, wt, h, d - .040)
    _hang(lettering(q, '#e8e4d8', .30), (x0 + x1) / 2 - wt / 2 - h * .10, zt, h * .9, h * .9, d - .040)
    for i, b in enumerate(bills):
        x, z = x0 + (x1 - x0) * ((i + .5) / len(bills) + r.uniform(-.06, .06)), r.uniform(.82, 1.02)
        geo.card(b if '/' in b else art2d.poster(b), x, z, .50, .70, y=d - .041 - .002 * i, rough=.85, fade=r.choice((0, .12, .22)), rot=r.uniform(-.05, .05), name='card sharp')
    if hole:
        x = x0 + (x1 - x0) * r.uniform(.12, .2)
        g.poly([(x + .06 * math.cos(a) * r.uniform(.8, 1.1), d - .042, 1.42 + .05 * math.sin(a)) for a in (k * .628 for k in range(10))], liner())
        g.lathe([(.024, 0), (0, -.004)], x + .012, d - .044, 1.42, flat('#f0ece4', .3), 9, 'y')
        g.lathe([(.011, -.004), (0, -.007)], x + .017, d - .044, 1.42, flat('#2a4a5a', .2), 8, 'y')
    for i in range(lights):
        x = x0 + (x1 - x0) * (i + .5) / lights
        g.lathe([(.05, 0), (.05, .11), (.03, .14), (0, .15)], x, d - .01, z1 + .06, emit('#ff4a30', 8, 2.8), 10)
        g.lathe([(.06, 0), (.06, .02)], x, d - .01, z1 + .045, iron(), 10)
    if brace:
        for i in range(0, n + 1, 2):
            g.tube([(x0 + p * i, d + .05, z1 * .8), (x0 + p * i, d + 1.2, 0)], .04, W, 5)


def booth(K, name, u, y=216, w=1.6, h=2.40, deep=1.15, color='#c8c4b4', who='townd', label='SECURITY', power=70, tv=True, lamp=True, dress=5):
    """steel booth of a night watchman: windows on three sides, a heater, a flask, and a small set of cameras that show nothing much. deep = metres it reaches back (behind the
    wall line, so it belongs to open ground or a hole in the wall)"""
    g, r, d = G('booth ' + name), R(), D(y)
    x, x0, x1 = X(u), X(u) - w / 2, X(u) + w / 2
    m, fr, zs = paint(color, .45, .45, .8, under=RUSTY), struct('#3c4854', .4), 1.02
    g.box(x0 - .05, x1 + .05, d - .03, d + deep + .05, 0, .10, concrete('#8a868a', .9, 0))
    skin(g, x0, x1, (d, .10), (d, zs), m, .19, .018, TRAP)
    g.box(x0, x1, d + .02, d + .05, .10, zs, liner())
    g.box(x0 - .02, x1 + .02, d - .05, d + .10, zs, zs + .045, fr)
    for q in (x0 + .03, x - w * .10, x1 - .03):
        g.box(q - .03, q + .03, d, d + .06, zs, h - .16, fr)
    g.quad(x0, x1, zs + .04, h - .16, d + .03, glass('#e8f0ec', .09, .03, .14))
    for q in (x0, x1 - .04):
        g.box(q, q + .04, d + .04, d + deep, .1, h - .16, m)
    g.box(x0, x1, d + deep - .05, d + deep, .1, h - .1, roomwall('#b8c0b0', '#ffe0a8', 1.25, zs - .3, h))
    g.box(x0 - .14, x1 + .14, d - .22, d + deep + .08, h - .16, h - .07, fr)
    g.box(x0 - .10, x1 + .10, d - .18, d + deep + .05, h - .07, h - .03, tar())
    g.box(x0 + .05, x1 - .05, d + .10, d + .42, zs - .08, zs - .03, wood('#7a5a40'))
    g.lathe([(.045, 0), (.045, .20), (.035, .22), (.035, .27), (0, .27)], x1 - .22, d + .2, zs - .03, paint('#a8382c', .3), 10)
    if label:
        g.box(x - w * .40, x + w * .40, d - .235, d - .21, h - .20, h - .02, paint('#22405e', .5, .3, .5))
        _t(label, x, h - .11, .145, '#f0ece0', y=d - .24, wear=.1)
    living(name, who, x + w * .16, d + deep * .54, -.02, anim='talk', clip=(U(x0) + 1, U(x1) - 1, SY(h - .16, d) + 1, SY(zs, d) - 1), wait=[5, 14], dress=dress)
    if tv:
        a = x0 + .30
        g.box(a - .20, a + .20, d + .16, d + .44, zs - .03, zs + .30, flat('#33343c', .5))
        g.box(a - .20, a + .20, d + .18, d + .44, zs + .31, zs + .62, flat('#33343c', .5))
        with grab() as o:
            q = G('screens ' + name)
            for k in range(2):
                c = zs + .135 + .335 * k
                q.quad(a - .15, a + .08, c - .10, c + .11, d + .155 + .02 * k, emit('#9ad0d8', 3.4 - k * .8, 1.7 - k * .5))
            for k in range(2):
                q.quad(a - .13, a + .06, zs + .09 + .335 * k, zs + .11 + .335 * k, d + .150 + .02 * k, emit('#e8ffff', 4, 2.2))
            q.build()
            geo.light('POINT', (a, d + .08, zs + .3), 5, '#a0d8e0', .1)
        K.flicker(name + '_tv', (U(a) - 6, U(a) + 6, SY(zs + .66, d + .16), SY(zs, d + .16)), o, 'tv')
    if power:
        geo.light('POINT', (x + w * .2, d + deep * .42, h - .34), power, '#ffd9a0', .10)
        K.glow(u, SY(1.6, d), 30, '#ffd9a0', .13)
    if lamp:
        g.tube([(x, d + .1, h - .03), (x, d + .1, h + .12)], .025, fr, 6)
        n0 = len(g.v)
        g.lathe([(.13, 0), (.13, -.02), (.10, .12), (.05, .17), (0, .17)], x, d + .1, h + .20, fr, 16, 'y')
        g.lathe([(.115, -.012), (0, -.012)], x, d + .1, h + .20, emit('#fff4d8', 6, 3.0), 14, 'y')
        g.turn(-.5, x, d + .1, n0)
    g.build()


def flood(g, u, y, d=0., out=.55, power=130, color='#e6f2ff', w=.52, tilt=52, lit=True, wall=True):
    """rectangular floodlight on a bracket: on a wall over a gate or a dock; y = its middle line. A wide beam falls on the yard"""
    x, z, yy, I = X(u), Z(y, d - out), d - out, struct('#4a5660', .45)
    n0 = len(g.v)
    g.box(x - w / 2, x + w / 2, yy - .04, yy + .16, z - .15, z + .15, I)
    for k in range(5):
        g.box(x - w * .42 + k * w * .2, x - w * .42 + k * w * .2 + .02, yy + .15, yy + .24, z - .13, z + .13, I)
    g.quad(x - w / 2 + .03, x + w / 2 - .03, z - .12, z + .12, yy - .046, emit(color, 9, 4.2) if lit else glass('#c8d0d4', .3, .1, .4))
    g.box(x - w / 2 - .02, x + w / 2 + .02, yy - .10, yy + .02, z + .15, z + .175, I)
    _pitch(g, math.radians(18), yy + .06, z, n0)
    for sd in (-1, 1):
        g.box(x + sd * (w / 2 + .02) - .012, x + sd * (w / 2 + .02) + .012, yy + .02, yy + .10, z - .03, z + .28, I)
    g.box(x - w / 2 - .03, x + w / 2 + .03, yy + .03, yy + .09, z + .27, z + .30, I)
    if wall:
        g.tube([(x, yy + .06, z + .30), (x, d, z + .30)], .028, I, 8)
        g.tube([(x, yy + .10, z + .32), (x, d, z + .62)], .016, I, 6)
        g.box(x - .07, x + .07, d - .02, d, z + .18, z + .70, I)
    if lit and power:
        geo.light('SPOT', (x, yy - .12, z - .04), power * 2.4, color, .16, (math.radians(-(90 - tilt)), 0, 0), spot=118)
        core.K.glow(u, y, 26, color, .20, flicker='fluor')


def mast(K, name, u, y=214, top=8, lamps=4, d=.35, w=.62, power=330, color='#e6f2ff', aim_=(0, 290), steel_='#5a6872', beam_=.0, dead=1):
    """floodlight mast of a yard: lattice tower with a ladder, a basket and a bank of lamps at screen line top. aim_ = (shift of x, screen line) where its light falls; dead = lamps that are out"""
    g, r = G('mast ' + name), R()
    x, z1, I = X(u), Z(top, d), struct(steel_, .45)
    a = lambda t: w / 2 * (1 - .45 * t)
    n = max(4, round(z1 / .72))
    for sx in (-1, 1):
        for sy in (-1, 1):
            g.tube([(x + sx * a(0), d + sy * a(0), 0), (x + sx * a(1), d + sy * a(1), z1 + .1)], .030, I, 6)
        g.box(x + sx * a(0) - .12, x + sx * a(0) + .12, d - a(0) - .12, d + a(0) + .12, 0, .10, concrete('#8a868a', .9, 0))
    for k in range(n):
        p, q = k / n, (k + 1) / n
        for sy in (-1, 1):
            s0 = 1 if (k + (sy > 0)) % 2 else -1
            g.tube([(x - s0 * a(p), d + sy * a(p), z1 * p), (x + s0 * a(q), d + sy * a(q), z1 * q)], .015, I, 5)
            g.tube([(x - a(q), d + sy * a(q), z1 * q), (x + a(q), d + sy * a(q), z1 * q)], .013, I, 5)
    k = .4
    while k < z1 - .1:                                                      # rungs
        g.tube([(x - .13, d - a(k / z1) - .06, k), (x + .13, d - a(k / z1) - .06, k)], .009, I, 4)
        k += .30
    for sd in (-.13, .13):
        g.tube([(x + sd, d - a(0) - .06, .3), (x + sd, d - a(1) - .06, z1)], .011, I, 5)
    W = max(.9, lamps * .26 + .2)
    g.box(x - W, x + W, d - .32, d + .32, z1, z1 + .05, I)
    for z in (.45, .88):
        g.tube([(x - W, d - .32, z1 + z), (x + W, d - .32, z1 + z)], .014, I, 5)
    for sx in (-1, -.33, .33, 1):
        g.tube([(x + sx * W, d - .32, z1 + .05), (x + sx * W, d - .32, z1 + .88)], .014, I, 5)
    for i in range(lamps):
        q = x + (i - (lamps - 1) / 2) * (2 * W / lamps)
        n0 = len(g.v)
        g.box(q - .22, q + .22, d - .44, d - .20, z1 + .42, z1 + .80, I)
        out = i < dead and lamps > 1
        g.quad(q - .19, q + .19, z1 + .45, z1 + .77, d - .446, glass('#8a949c', .3, .1, .4) if out else emit(color, 9, 4.4))
        _pitch(g, math.radians(24), d - .3, z1 + .6, n0)
        g.turn(r.uniform(-.25, .25), q, d - .3, n0)
    g.build()
    if power:
        o = geo.light('SPOT', (x, d - .7, z1 + .5), power * 5, color, .5, None, spot=74)
        geo.aim(o, (X(u + aim_[0]), D(aim_[1]), 0))
    K.glow(u, SY(z1 + .6, d - .4), 46, color, .22, flicker='fluor')
    if beam_:
        beam(u - 16, u + 16, top, aim_[1], -math.degrees(math.atan2(aim_[0], aim_[1] - top)), color, beam_, d - .5)


def windsock(K, name, u, y, d=-.2, pole=2.2, color='#e87a2e', k=1.):
    """striped windsock on a pole that ends at line y; it swings in the game"""
    x, z = X(u), Z(y, d)
    g = G('pole ' + name)
    g.tube([(x, d, z - pole), (x, d, z + .12)], .024, galv(), 8)
    g.ball(x, d, z + .14, .04, galv(), 8)
    g.build()
    with grab() as o:
        g, m = G('sock ' + name), (cloth(color), cloth('#ece6da'))
        g.ring(x + .06, 0, z, .0, .008, d - .004, d + .004, steel(), 6)
        L, n = 1.45 * k, 5
        f = lambda t: (x + .10 + L * t, d - .05 * math.sin(t * 4), z - .42 * k * t * t - .02)
        for i in range(n):
            pts = [f((i + q) / n) for q in (0, .5, 1.)]
            rr = [(.19 - .10 * (i + q) / n) * k * (1 + .05 * math.sin((i + q) * 3)) for q in (0, .5, 1.)]
            g.tube(pts, rr, m[i % 2], 14, i == n - 1)
        g.build()
    K.sprite(name, 'sway', u, y, o, amp=5, speed=1.5)
    return o


def brazier(K, name, u, y=217, k=1., power=70, wood_=True, d=None):
    """oil drum with holes and a fire in it, for a night shift or a picket line; it burns in the game"""
    g, r, d = G('brazier ' + name), R(), (D(y) + .28 * k if d is None else d)
    x, m, h = X(u), metal('#5a4a44', .7, .9, .8, .5), .78 * k
    g.lathe([(.27 * k, .03), (.28 * k, .04), (.28 * k, .24 * k), (.292 * k, .26 * k), (.28 * k, .28 * k), (.28 * k, .50 * k), (.292 * k, .52 * k), (.28 * k, .54 * k), (.28 * k, h), (.26 * k, h), (.25 * k, h - .12)], x, d, 0, m, 20)
    for j, z in enumerate((.12, .34, .60)):
        for i in range(5):
            a = math.pi * (1.14 + .18 * i + .09 * (j % 2))
            q = .283 * k
            px, py = x + q * math.cos(a), d + q * math.sin(a)
            g.poly([(px + .028 * k * math.cos(t) * abs(math.sin(a)), py - .003, z * k + .034 * k * math.sin(t)) for t in (v * .785 for v in range(8))], hot(round(.72 - .10 * j, 2), .2, i))
    g.lathe([(.25 * k, h - .06), (0, h - .02)], x, d, 0, hot(.82, .5, 3., 9.), 16)
    if wood_:
        for i in range(4):
            a, n0 = r.uniform(-.7, .7), len(g.v)
            g.box(x - .03, x + .03, d - .10 + .06 * i, d - .05 + .06 * i, h - .16, h + r.uniform(.12, .34) * k, wood('#6a4a34', .8, .9, .9, 1., 'z'))
            _roll(g, -a * .6, x, h - .16, n0)
    g.build()
    yy = SY(h - .05, d)
    flames(K, name, u - 12 * k, u + 12 * k, yy - 27 * k, yy + 1, d - .10, 6, 9)
    heat(K, u, yy - 8, 64, power, d=d - .55, energy=.24, size=.35, embers=.35)


def camera(K, name, u, y, d=0., side=1, k=1.):
    """watching camera on its arm with a red light that blinks; it looks to side"""
    x, z, g = X(u), Z(y, d), G('camera ' + name)
    m = paint('#c4c0b2', .4, .3, .6, under=RUSTY)
    g.box(x - .06, x + .06, d - .03, d, z - .12, z + .12, steel())
    g.tube([(x, d, z), (x, d - .26 * k, z), (x, d - .26 * k, z + .08 * k)], .020, steel(), 7)
    n0, yy = len(g.v), d - .26 * k
    g.box(x - .10 * k, x + .24 * k, yy - .06 * k, yy + .06 * k, z + .08 * k, z + .21 * k, m)
    g.box(x - .13 * k, x + .30 * k, yy - .075 * k, yy + .075 * k, z + .21 * k, z + .225 * k, m)
    g.lathe([(.045 * k, 0), (.045 * k, .06 * k), (0, .05 * k)], x + .24 * k, yy, z + .145 * k, rubber(), 12, 'x')
    g.tube([(x - .10 * k, yy, z + .13 * k), (x - .2 * k, yy + .05, z - .05), (x, d - .02, z - .10)], .009, rubber(), 5)
    _roll(g, -.22, x, z + .08 * k, n0)
    if side < 0:
        g.turn(math.pi, x, yy, n0)
    g.turn(-.35 * side, x, yy, n0)
    g.build()
    with grab() as o:
        q = G('led')
        q.ball(x - .02 * k * side, yy - .085 * k, z + .13 * k, .016 * k, emit('#ff3a2a', 20, 4.5), 7)
        q.build()
    K.flicker(name, (u - 5, u + 5, SY(z + .13 * k, yy) - 4, SY(z + .13 * k, yy) + 4), o, 'blink', period=1.8, duty=.4)


# ================================================================================================= contact sheets
def _show(K):
    """contact sheets only: puts the swinging and turning parts into the still picture"""
    for q in K.sprites + K.fg:
        for o in q['objects']:
            o.hide_render = False


def _dusk(K):
    rig.sky('#5a74b8', '#c8a0a8', '#565064', 1.55)
    rig.sun((1.25, .92, -1.), 10., '#ff9c54', 1.4, rig.skyline(-100, 740, 116, K.rng), [(20, 190, 262, 300), (380, 640, 300, 338)])


DUSK = dict(exposure=1.05, white=6.5, sat=1.12, contrast=1.08, shadow_tint='#30407c', light_tint='#ffc070', tint=.12, bloom=.5)


def _yard(K, c='#7a7070', ruts=(-7., -8.6), back=7.):
    st.floor(K, cinder(c, ruts), back=back, name='ground')


def sheet_shed(K):
    """a corrugated hall with an open bay beside a brick works with a north-light roof"""
    _yard(K)
    f = Shed(14, 326, 86, '#6e7a8c', other='#8a94a0', name='shed')
    bay(K, f, 142, 242, 116, open=.62, fill='foundry', number='3', name='bay')
    wallname(f, 'SHED 3', 68, 106, .56, wear=.35)
    panes(f, 66, 132, 58, 34, fire=True, power=30)
    f.door(290, w=.95, h=2.05, style='steel', color='#4e6a5c', transom=0, frame='#39434f', sign='STAFF')
    f.lamp(290, 146, 'cage', power=50)
    f.pitched(62, drops=(20, 262))
    lantern(K, f.g, 92, 244, 47, 60, smoke=2)
    f.done()
    b = Face(338, 640, 44, brick('#8c4a3e', '#6c3834', soot=.5), trim=stone('#a89a90'), name='works')
    sawtooth(b, 14, 50)
    for i, u in enumerate((372, 412, 452, 492)):
        panes(b, u, 92, 25, 56, arch=True, fire=True, lit='#ff9a48', broken=.06 + .1 * (i == 2), power=26 if i % 2 else 0)
    wallname(b, 'BELLWETHER IRON & STEEL CO.', 489, 60, w=9.6, font='AbrilFatface-Regular.ttf')
    b.door(584, w=2.6, h=2.7, style='roller', color='#7a8088', transom=0, frame='#39434f')
    canopy(b, 552, 616, 128, label='GOODS IN')
    works_clock(b.g, 530, 110)
    accident_board(b.g, 530, 158)
    b.coping()
    b.done()
    g = G('foot')
    notice(g, 'hat', 262, 172)
    flue(K, g, 300, 74, 1.0, 1.6)
    g.build()
    person('townb', X(130), -.4, 0, flip=True)


sheet_shed.light, sheet_shed.look = _dusk, DUSK


def sheet_gate(K):
    """main gate with the gatekeeper's hut, and a hall with a gable where the shift clocks in"""
    _yard(K, back=13.)
    b = Shed(-20, 330, 92, '#5a6478', d=9., name='far shed')                 # what stands behind the gate
    for u in (60, 130, 200, 258):
        panes(b, u, 104, 38, 16, fire=u % 4 == 0, broken=.05)
    sawtooth(b, 74, 58)
    b.done()
    works_gate(K, 8, 296, 48)
    gatehouse(K, 'hut', 172, 230, 150, boom=-1)
    f = Shed(312, 632, 92, '#5c7468', rust=.5, other='#7a8c82', low=brick('#8a4a3c', '#6c3a34'), name='gable')
    f.gable(50)
    panes(f, 352, 116, 46, 30, lit='#ffd090', power=30)
    panes(f, 590, 116, 46, 30, lit=None)
    bay(K, f, 412, 484, 122, open=.5, side=1, fill='machines', color='#3f5a6a', number='7', style='plank', glow='#ffc27a')
    wallname(f, 'LOCAL 9', 540, 104, .5, wear=.5, font='StardosStencil-Bold.ttf')
    f.done()
    g = G('at the door')
    time_clock(g, 582, 178)
    notice(g, 'hat', 392, 150, d=-.05)
    notice(g, 'tea', 536, 150, .5, d=-.05)
    notice(g, 'scrap', 23, 156, .74, d=-.43)
    works_clock(g, 536, 128, .3, d=-.05)
    g.build()
    person('townc', X(610), -.35, 0, flip=True)
    person('towna', X(118), -.3, 0)


sheet_gate.light, sheet_gate.look = _dusk, DUSK


def _inside(K):
    hall_light(K, '#94a8d0', '#78849e', '#5c5664', 2.3, '#c4d2ee', 2.3)


HALL = dict(exposure=1.08, white=6., sat=1.10, contrast=1.10, shadow_tint='#2c4070', light_tint='#ffc890', tint=.12, bloom=.5)


def sheet_hall(K):
    """machine hall from inside: columns, crane, fan, skylights, cabin on stilts, walkway and stair, brick arches"""
    st.floor(K, castfloor(), name='ground')
    lane(K, -20, 660, 243)
    lane(K, 340, 306, 243, y1=390)
    f = Face(-10, 650, -40, brick('#95564a', '#77453c', soot=.12), trim=stone('#a89c92'), name='hall wall')
    niche(f, 99, 122, 64, 'shelves', depth=.2)
    niche(f, 229, 122, 64, 'window', lit='#9ab8d8', power=0, e=.9)
    niche(f, 574, 140, 58, 'tunnel', power=50)
    f.done()
    g = G('hall steel')
    for i, (u, s_) in enumerate(((34, 'lattice'), (164, 'plate'), (292, 'plate'), (622, 'round'))):
        column(g, u, 34, s_, no='ABCD'[i] + '4')
    truss(g, 0, 640, -14, 1.0, -.2)
    runway(g, 0, 640, 38, posts=(34, 164, 292, 622))
    for u in (66, 132, 196, 258):
        skylight(K, g, u - 22, u + 22, 60, 82, shaft=.12 if u % 4 == 0 else 0, power=60 if u in (132, 258) else 0, bake=.13 if u in (66, 196) else 0)
    tray(g, 0, 420, 96, drops=((172, 160), (284, 150)))
    tannoy(g, 164, 112, -.36)
    aprons(g, 470, 158, 5, 12)
    buckets(g, 516, 164, 3)
    walkway(g, 470, 640, 118, gap=[(480, 505)])
    stair(g, 472, 118, -1, d=-.1)
    highbay(g, 308, 78, d=-.9, power=320)
    highbay(g, 540, 84, d=-.9, power=320)
    highbay(g, 99, 92, d=-1.1, power=320)
    duct(g, 330, 650, 62, .26, drops=((600, 150),))
    tally(g, 146, 164, rows=5, n=4, w=.62)
    accident_board(g, 312, 158, 0, .8)
    notice(g, 'load', 446, 194, .56)
    patterns(g, 478, 540, 186, 214)
    g.build()
    fan(K, 'fan', 420, 78, .72)
    cabin(K, 'cab', 332, 408, 104, 160, legs=True)
    crane(K, 'crane', 330, 660, 24, trolley=446, hook_y=140, d=-1.6)
    chain(K, 'chain', 190, 40, 126, n=2)
    person('towna', X(436), -.6, 0)
    _show(K)


sheet_hall.light, sheet_hall.look = _inside, HALL


def _hotlight(K):
    hall_light(K, '#5a6e98', '#46506c', '#38323e', 1.0, '#8aa4d8', 1.0)


HOT = dict(exposure=1.10, white=6., sat=1.12, contrast=1.12, shadow_tint='#28386a', light_tint='#ffb870', tint=.12, bloom=.6)


def sheet_hot(K):
    """foundry: the furnace, iron running through a launder into the moulds, a ladle that pours, a cooling bed, slag and sand"""
    st.floor(K, castfloor('#6c6668', wet=.1), name='ground')
    f = Face(-10, 650, -40, brick('#6e403a', '#583330', soot=.5), trim=stone('#7f7470'), name='foundry wall')
    niche(f, 66, 96, 58, 'window', lit='#8aa8d0', power=0, e=.7)
    furnace(K, 'fire', 176, 446, 36, wall=f)
    f.done()
    g = G('foundry')
    column(g, 146, 24, 'plate', no='F1')
    column(g, 470, 24, 'lattice', no='F2')
    runway(g, 0, 640, 30, posts=(146, 470), label='SWL 20 T')
    pipe(g, [(-10, 112), (118, 112), (118, 140), (152, 140)], .13, -.30, band='#c8302e', label='AIR')
    valve(g, 118, 156, .20, -.52, tag=('LEAVE', 'IT ON'))
    ingots(g, 62, 218, 8, step=.35)
    heap(g, 128, 218.5, 1.5, .62, 'sand')
    heap(g, 640, 218.5, 1.9, .85, 'slag')
    moulds(g, 566, 217.5, 3, (.95, .85, .5), w=.80)
    tools(g, 500, 214.5, 6)
    whistle(K, g, 446, 62, -.5)
    notice(g, 'gloves', 512, 124)
    buckets(g, 614, 146, 3)
    g.build()
    runner(K, 'iron', [(438, 1.32), (490, 1.20), (533, 1.10)], d=-.10, fall=.52)
    ladle(K, 'ladle', 594, 84, 34, tip=56, side=-1, pour=201, d=-.32)
    person('townc', X(160), -1.2, 0)
    _show(K)


sheet_hot.light, sheet_hot.look = _hotlight, HOT


def _quay(K):
    """warehouse district at night, without the shadow of a street opposite"""
    rig.sky('#24505f', '#4a7a78', '#223238', 1.2)
    rig.sun((.62, .70, -1.15), 4.6, '#d6f2e8', 2.)


def sheet_port(K):
    """container port at night: stacks, an open one with somebody's bed, mast, booth, hoarding, tarpaulins"""
    st.floor(K, castfloor('#6a7078', wet=.42), name='ground')
    g = G('port')
    stack(g, -30, 420, 3)
    stack(g, 300, 700, 4, 6.2, ends=.2)
    container(g, 462, 0, 0, 'GREYLINE', 'end', ajar=100, fill='home')
    container(g, 462, .03, 2.595, 'RIVERLINE', 'end')
    hoarding(g, 506, 660, 116, sub='KEEP OUT')
    tarp(g, 96, 217, 2.4, .95, 'boat')
    load(g, 176, 217, ['drums', 'reel'], n=2, h=1.0)
    barbs(g, 506, 660, 116, -.02, 3, True)
    g.build()
    mast(K, 'mast', 300, 214, 2, 4, d=-.2, aim_=(-40, 285))
    booth(K, 'watch', 372, 217, deep=.52)
    camera(K, 'eye', 506, 134, -.03, -1)
    brazier(K, 'fire', 250, 218)
    caught(K, 'bag', 610, 108, 'bag')
    person('towna', X(424), -.6, 0)
    _show(K)


sheet_port.light, sheet_port.district = _quay, 'warehouse'


def sheet_fence(K):
    """a yard behind chain link: holes, a gate with its chain, barbed wire, a kite, old sheets, the company board"""
    _yard(K, back=9.)
    b = Shed(-20, 660, 52, '#74869a', d=5., rust=.45, name='back shed')
    for u in (60, 150, 330, 420, 560):
        panes(b, u, 92, 46, 20, fire=u % 60 == 0, broken=.15)
    wallname(b, 'BELLWETHER SCRAP & SALVAGE', 282, 70, .78, wear=.22)
    b.pitched(30)
    b.done()
    q = G('stack')
    flue(K, q, 500, 40, d=6.2, h=1.6)
    q.build()
    g = G('yard')
    heap(g, 90, 200, 3.6, 1.5, 'scrap', deep=1.0)
    heap(g, 560, 202, 3.0, 1.1, 'coal', deep=1.0)
    fence(g, 0, 640, 130, gaps=[(284, 384)], holes=[(120, 190, 30, 46, 'flap'), (478, 186, 22, 44, 'tied')], signs=[(208, 160, 'scrap'), (430, 158, 'dog')], sheet_=[(584, 636)])
    fencegate(g, 284, 384)
    siteboard(g, 32, 150)
    g.build()
    caught(K, 'kite', 238, 116, 'kite')
    caught(K, 'bag', 520, 128, 'bag')
    caught(K, 'news', 404, 196, 'paper')
    caught(K, 'scarf', 262, 176, 'scarf')
    windsock(K, 'sock', 552, 62, d=4.9)
    person('towna', X(330), -.8, 0)
    _show(K)


sheet_fence.light, sheet_fence.look = lambda K: _yardlight(K), DUSK


# ================================================================================================= pumps
@art2d.cached
def _scribble(path, rows, font, size, color):
    """words on the middle lines of a card: rows = ((text, y), ...)"""
    im = Image.open(path).convert('RGBA')
    d = ImageDraw.Draw(im)
    for t, y in rows:
        d.text((im.width / 2, y), t, font=art2d.fit(d, t, font, im.width - 34, size), fill=color, anchor='mm')
    return im


def _note(lines, x, z, w, h, y, rot=0., bg='#ece2c4', size=54, font='PermanentMarker-Regular.ttf', color='#2a2430', name='card sharp'):
    """hand-written card, paper or tin"""
    ph = round(300 * h / w)
    n = len(lines)
    size = min(size, round(ph * .84 / n))                                    # every line has its own strip of the card
    mid = [ph * .07 + ph * .86 * (i + .5) / n for i in range(n)]
    pic = art2d.bill([], bg=bg, w=300, h=ph)
    geo.card(_scribble(pic, tuple(zip(lines, mid)), font, size, color), x, z, w, h, y=y, rot=rot, name=name)


def pumpset(K, name, u, y=218.5, r=.62, side=1, color='#2f6a5a', wheel='#b0402e', speed=120, lady='MABEL', no=1, still=False, motor=True, pipe_to=70):
    """pump of the old school seen from its working side: a flywheel that turns, belt and motor towards side, on the other side the rod that goes to and fro, cylinder, copper air vessel
    and delivery pipe up to line pipe_to (None = none). u = hub of the wheel, 128 units wide in all. lady = the name the pumpmen gave her; still = out of order, belt off, a card on her"""
    s, d0 = side, D(y)
    dk, x0 = min(-.015, d0 + .52) if d0 < 0 else d0 + .6, X(u)
    dm, dw, h = (d0 + dk) / 2, d0 + .13, .17
    zc = h + r + .07
    m, wm, sm, bed = paint(color, .35, .35, .55, under=RUSTY), paint(wheel, .35, .35, .5, under=RUSTY), steel(), paint(shade(color, -.25), .5, .5, .8, under=RUSTY)
    P, g = (lambda a: x0 - s * a), G('pump ' + name)
    a, b = sorted((P(r + 1.74), P(-(r + (1.12 if motor else .2)))))
    g.box(a, b, d0, dk, 0, h, concrete('#8e8a86', .9, 0), top=concrete('#a29c94', .9, 0))
    g.box(a + .01, b - .01, d0 - .006, d0, h - .062, h - .006, hazard(pitch=.26))
    g.lathe([(r, -.055), (r, .055), (r * .86, .055), (r * .86, -.055), (r, -.055)], x0, dw, zc, wm, 44, 'y')      # rim: it stays, only the spokes turn
    g.lathe([(r * .985, -.058), (r * .875, -.058)], x0, dw, zc, paint(shade(wheel, .2), .3, .3, .4), 44, 'y')
    q0, q1 = sorted((P(.16), P(-.16)))
    g.slab([(q0 - .10, h), (q1 + .10, h), (q1 - .04, zc - .02), (q0 + .04, zc - .02)], dw + .10, dw + .24, bed)
    g.lathe([(.13, .09), (.13, .26), (0, .27)], x0, dw, zc, m, 16, 'y')
    g.lathe([(.028, 0), (.034, .05), (.012, .09), (0, .1)], x0, dw + .17, zc + .13, brass(), 10)
    if motor:
        xm, zm, rp = P(-(r + .72)), h + .33, .12
        g.lathe([(0, -.02), (.10, -.02), (.12, .02), (.23, .04), (.27, .08), (.27, max(.12, dk - dw - .06))], xm, dw + .06, zm, bed, 24, 'y')
        for k in range(20):                                                 # cooling ribs
            t = k * math.pi / 10
            g.box(xm + .265 * math.cos(t) - .012, xm + .265 * math.cos(t) + .012, dw + .15, dk - .02, zm + .265 * math.sin(t) - .012, zm + .265 * math.sin(t) + .012, m)
        g.box(xm - .24, xm + .24, dw + .10, dk - .02, h, h + .09, bed)
        g.box(xm - .10, xm + .10, dw + .14, dw + .30, zm + .24, zm + .40, m)
        g.tube([(xm, dw + .22, zm + .40), (xm, dw + .22, zm + .62), (xm + s * .10, -.03, zm + .80), (xm + s * .10, -.03, zm + 1.6)], .022, flat('#22202a', .6), 7)
        g.lathe([(rp, .05), (rp, -.05), (rp * .4, -.05), (rp * .4, -.09), (0, -.095)], xm, dw, zm, sm, 18, 'y')
        bm, ph = rubber() if still else flat('#3a2c26', .7), math.atan2(zm - zc, xm - x0)
        if not still:
            bt = math.acos((r - rp) / math.hypot(xm - x0, zm - zc))
            for q in (-1, 1):
                c, n = math.cos(ph + q * bt), math.sin(ph + q * bt)
                _bar(g, (x0 + (r + .007) * c, zc + (r + .007) * n), (xm + (rp + .007) * c, zm + (rp + .007) * n), dw - .046, dw + .046, .016, bm)
            g.ring(x0, 0, zc, r + .001, r + .017, dw - .046, dw + .046, bm, 40, ph + bt, ph + 2 * math.pi - bt)
        else:                                                               # the belt lies over the motor like a tired snake
            g.tube([(xm - s * .34, dw - .02, h + .02), (xm - s * .30, dw - .02, h + .24), (xm - s * .12, dw - .03, zm + .43), (xm + s * .14, dw - .03, zm + .42), (xm + s * .31, dw - .02, h + .3), (xm + s * .33, dw - .02, h + .02)], .022, bm, 6)
    e0, e1 = sorted((P(r + .06), P(r + 1.70)))
    g.box(e0, e1, d0 + .07, dk - .03, h, h + .11, bed)                       # bed, guide bars, cylinder on its saddle
    for q in (-1, 1):
        g.box(*sorted((P(r + .08), P(r + .70))), dm - .05, dm + .05, zc + q * .115 - .018, zc + q * .115 + .018, sm)
    for q in (r + .06, r + .70):
        g.box(P(q) - .03, P(q) + .03, dm - .08, dm + .08, h + .1, zc + .15, m)
    cyl = [(r + .72, .07), (r + .80, .075), (r + .804, .19), (r + 1.60, .19), (r + 1.604, .09), (r + 1.66, .08)]
    g.tube([(P(q), dm, zc) for q, _ in cyl], [w for _, w in cyl], m, 22)
    for q in (r + .84, r + 1.56):
        _flange(g, (P(q), dm, zc), (1, 0, 0), .172, bed, .03, 10)
    for q in (r + 1.0, r + 1.42):
        g.box(P(q) - .07, P(q) + .07, dm - .13, dm + .13, h + .1, zc - .10, bed)
    c0, c1 = sorted((P(r + .98), P(r + 1.42)))
    g.box(c0, c1, dm - .15, dm + .15, zc + .10, zc + .36, m)
    g.box(c0 - .025, c1 + .025, dm - .175, dm + .175, zc + .33, zc + .375, bed)
    for i in range(4):
        _riv(g, c0 + .05 + (c1 - c0 - .10) * i / 3, dm - .176, zc + .352, .014, sm)
    g.lathe([(.06, 0), (.06, .05), (.14, .10), (.165, .22), (.165, .38), (.12, .50), (.03, .555), (.03, .60), (0, .605)], P(r + 1.10), dm, zc + .37, copper(), 20)
    gauge(g, u - s * (r + 1.33) * S, SY(zc + .57, dm - .1), .10, 'FEET', .2 if still else .58, dm - .06, .8, out=.06)
    if pipe_to is not None:
        uu = u - s * (r + 1.62) * S
        pipe(g, [(uu, SY(zc + .05, dm)), (uu, pipe_to)], .085, dm, shade(color, .12), brackets=dm > -.6)
        g.tube([(P(r + 1.6), dm, zc), (P(r + 1.62), dm, zc), (P(r + 1.62), dm, zc + .12)], .085, bed, 14)
    g.lathe([(.07, 0), (.075, .015), (.07, .12), (.02, .16), (0, .16)], P(r + .40), dm - .05, h + .11, paint('#c8a23a', .4, .5, .7), 12)  # oil can
    g.tube([(P(r + .40), dm - .05, h + .26), (P(r + .30), dm - .05, h + .40)], [.012, .006], steel(), 5)
    g.build()
    text(lady, P(r + 1.20), zc - .015, .22, paint('#f6e8c0', .5, .12, .3), 'Lobster-Regular.ttf', y=dm - .197, ext=.001, bev=0, name='text sharp flat')
    _t(f'No. {no}', P(-(r + .28)) if motor else P(r + .4), h * .36, .075, '#e8e0cc', y=d0 - .003)
    if still:
        _note((lady, 'IS RESTING'), x0 + .05, zc - .02, .52, .32, dw - .16, .06)
    with grab() as o:
        q = G('spokes ' + name)
        for k in range(6):
            t = k * math.pi / 3 + .26
            p = lambda rr, a: (x0 + r * rr * math.cos(t + a), dw, zc + r * rr * math.sin(t + a))
            q.tube([p(.12, 0), p(.5, .09), p(.90, 0)], [r * .058, r * .044, r * .060], wm, 7)
        q.lathe([(r * .20, .045), (r * .20, -.05), (r * .12, -.07), (r * .12, -.10), (r * .05, -.12), (0, -.122)], x0, dw, zc, wm, 18, 'y')
        q.ball(x0, dw - .115, zc, r * .06, brass(), 10)
        q.build()
    if not still:
        K.sprite(name, 'spin', u, SY(zc, dw), o, speed=speed * s, squash=.951)
    obs = []
    for i in range(1 if still else 5):                                      # the rod goes to and fro
        with grab() as o:
            q, t = G('rod ' + name), r + .37 + .10 * math.cos(math.pi * i / 4)
            q.tube([(P(r * .3), dm, zc), (P(t), dm, zc), (P(r + .80), dm, zc)], .026, chrome(), 9)
            q.box(P(t) - .085, P(t) + .085, dm - .08, dm + .08, zc - .092, zc + .092, m)
            q.lathe([(.022, 0), (.026, .04), (0, .07)], P(t), dm - .03, zc + .092, brass(), 8)
            q.build()
        obs.append(o)
    if len(obs) > 1:
        def pose(i):
            for j, o in enumerate(obs):
                for t in o:
                    t.hide_render = j != i
        w = sorted((u - s * (r + .08) * S, u - s * (r + .68) * S))
        K.anim(name + '_rod', (w[0], w[1], SY(zc + .2, dm), SY(zc - .11, dm - .08)), 5, 9, pose, mode='pingpong')


def penstock(K, name, u, y=213, d=0., w=1.0, h=1.0, open_=.35, water_=True, label='SLUICE 2', color='#46605c', wheel='#b8302a'):
    """sluice gate on a wall: cast frame, ribbed plate lifted by open_ (0..1), screw spindle, gear head with a big hand wheel, a scale from SHUT to OPEN. water_ = it shoots out below the plate.
    name None = nothing of it lives. y = foot of the opening on the wall at depth d"""
    x, z0, g, m, sm = X(u), Z(y, d), G('penstock'), paint(color, .5, .5, .8, under=RUSTY), steel()
    dk, top = paint(shade(color, -.3), .5, .6, .9, under=RUSTY), z0 + h * 2 + .16
    for q in (-1, 1):
        a = x + q * (w / 2 + .07)
        g.box(a - .07, a + .07, d - .16, d, z0 - .02, top, m)
        g.box(a - q * .07 - .02, a - q * .07 + .02, d - .19, d - .13, z0 - .02, top, dk)
        for k in range(7):
            _riv(g, a + q * .03, d - .16, z0 + .08 + k * (top - z0 - .16) / 6, .016, sm)
    g.box(x - w / 2 - .20, x + w / 2 + .20, d - .20, d, z0 - .10, z0 - .02, concrete('#807c78', .9, 0))
    g.box(x - w / 2 - .17, x + w / 2 + .17, d - .22, d + .0, top, top + .13, m)
    g.quad(x - w / 2, x + w / 2, z0, z0 + h, d - .006, flat('#101418', .9))
    p0 = z0 + h * .92 * open_
    g.box(x - w / 2 - .01, x + w / 2 + .01, d - .10, d - .06, p0, p0 + h, dk)
    for k in range(4):
        zz = p0 + .03 + (h - .06) * k / 3
        g.box(x - w / 2 + .01, x + w / 2 - .01, d - .145, d - .10, zz - .025, zz + .025, m)
    for q in (-.30, 0, .30):
        g.box(x + q * w - .022, x + q * w + .022, d - .135, d - .10, p0 + .03, p0 + h - .03, m)
    g.tube([(x, d - .12, p0 + h - .05), (x, d - .12, top + .92)], .024, sm, 8)
    for k in range(int((top + .92 - p0 - h) / .05)):
        g.tube([(x, d - .12, p0 + h + .02 + k * .05), (x, d - .12, p0 + h + .032 + k * .05)], .033, sm, 8)
    g.lathe([(.17, 0), (.17, .04), (.10, .09), (.09, .34), (.14, .38), (.14, .56), (.10, .60), (0, .60)], x, d - .12, top + .13, m, 18)
    yh = SY(top + .60, d - .46)
    valve(g, u, yh, .33, d - .46, wheel, False, back=d - .16)
    g.box(x + .20, x + .26, d - .15, d - .12, top + .2, top + .2 + .75, paint('#e8e0cc', .5, .4, .5))
    for k in range(6):
        g.box(x + .20, x + .235, d - .156, d - .15, top + .25 + k * .125, top + .265 + k * .125, flat('#22202a'))
    g.box(x - .02, x + .22, d - .175, d - .155, top + .25 + .62 * open_ - .012, top + .25 + .62 * open_ + .012, paint('#c8302e', .4, .2, .3))
    _t('OPEN', x + .31, top + .87, .075, '#e8e0cc', y=d - .125, align='LEFT')
    _t('SHUT', x + .31, top + .27, .075, '#e8e0cc', y=d - .125, align='LEFT')
    if label:
        g.box(x - w * .42, x + w * .42, d - .235, d - .222, top + .015, top + .115, paint('#22384c', .4, .3, .4))
        _t(label, x, top + .065, .07, '#f0e8d4', y=d - .238)
    if water_ and open_ > .04:
        fm = flat('#b8d4d2', .25)
        n = 11
        for k in range(n):                                                  # jets of different strength
            a, f = x - w / 2 + .05 + (w - .1) * k / (n - 1), R().uniform(.8, 1.15)
            g.tube([(a, d - .03, p0 * .5 + z0 * .5 + .02), (a, d - .16 * f, z0 + (p0 - z0) * .42), (a + R().uniform(-.03, .03), d - .30 * f, z0 - .05), (a, d - .36 * f, z0 - .30)], [.05, .055, .045, .02], fm if k % 3 else flat('#8ab4b4', .2), 7)
        for k in range(16):
            g.ball(x + R().uniform(-.55, .55) * w, d - R().uniform(.24, .42), z0 - R().uniform(.10, .24), R().uniform(.03, .08), flat('#d4e6e2', .6), 7)
        if name:
            K.add_ambient('drip', u, y - 2, rate=3)
    g.build()


def tank(g, u, y=218, r=.5, h=1.75, color='#8a4636', label=('PRIMING', 'WATER'), sub='NOT FOR TEA', legs=.32, level=.55, d=None, pipes=True):
    """upright riveted tank on legs: domed ends, manhole, gauge glass with the water standing in it (level 0..1), stencilled words. Its front stands on screen line y"""
    d0 = D(y) if d is None else d
    x, c, m, dk, sm = X(u), d0 + r, plate(color, .9, .62, .10, .35, .7, .45, X(u)), paint(shade(color, -.3), .5, .5, .8, under=RUSTY), steel()
    n = 32
    g.lathe([(0, legs - .14), (r * .55, legs - .11), (r * .9, legs - .03), (r, legs + .06), (r, legs + h - .06), (r * .9, legs + h + .05), (r * .55, legs + h + .15), (0, legs + h + .19)], x, c, 0, m, n)
    for z in (legs + .08, legs + h * .5, legs + h - .08):
        g.lathe([(r + .001, -.035), (r + .016, -.035), (r + .016, .035), (r + .001, .035)], x, c, z, dk, n)
        for k in range(15):
            a = math.pi * (1.06 + .88 * k / 14)
            _riv(g, x + (r + .016) * math.cos(a), c + (r + .016) * math.sin(a), z, .013, dk)
    for a in (-2.45, -.69, .69, 2.45):
        g.box(x + r * .86 * math.cos(a) - .05, x + r * .86 * math.cos(a) + .05, c + r * .86 * math.sin(a) - .05, c + r * .86 * math.sin(a) + .05, 0, legs + .16, dk)
        g.box(x + r * .86 * math.cos(a) - .09, x + r * .86 * math.cos(a) + .09, c + r * .86 * math.sin(a) - .09, c + r * .86 * math.sin(a) + .09, 0, .025, dk)
    g.lathe([(.17, 0), (.17, .10), (.20, .10), (.20, .13), (.06, .16), (0, .16)], x, c, legs + h + .13, dk, 18)
    a = math.pi * 1.5 + .62                                                 # gauge glass on the right front
    gx, gy = x + (r + .05) * math.cos(a), c + (r + .05) * math.sin(a)
    z0, z1 = legs + .28, legs + h - .30
    g.tube([(gx, gy, z0), (gx, gy, z0 + (z1 - z0) * level)], .020, emit('#58c0b0', .9, .9), 8)
    g.tube([(gx, gy, z0 + (z1 - z0) * level), (gx, gy, z1)], .020, flat('#c8d8d4', .2), 8)
    for z in (z0, z1):
        g.tube([(gx, gy, z - .05), (gx, gy, z + .05)], .034, brass(), 10)
        g.tube([(gx, gy, z), (gx + .09, gy - .02, z)], .013, brass(), 6)
    if pipes:
        g.tube(_bend([(x - r * .5, c - r * .5, legs - .02), (x - r * .5, c - r * .5, .13), (x - r * 1.45, c - r * .5, .13), (x - r * 1.45, -.10 if d0 < 0 else c, .13)], .09, 4), .05, dk, 10)
        _flange(g, (x - r * 1.0, c - r * .5, .13), (1, 0, 0), .05, dk, .022, 6)
    f = d0 - .012
    for i, t in enumerate(label):
        text(t, x - .07, legs + h * .72 - i * .17, .135, paint('#efe4c8', .6, .45, .5), 'StardosStencil-Bold.ttf', y=f, ext=.001, bev=0, name='text sharp flat', width=r * 1.15)
    if sub:
        text(sub, x - .07, legs + h * .72 - len(label) * .17 + .03, .075, paint('#efe4c8', .6, .3, .5), 'PermanentMarker-Regular.ttf', y=f, ext=.001, bev=0, name='text sharp flat', width=r * 1.05, rot=.03)


def sump(K, name, u0, u1, d=2.4, level=-.10, water_='#2c5a54', catwalk=True, board=True, duck=True, wall=None):
    """open basin behind the wall line (y 214) up to a wall at depth d (give the Face there this d and leave the floor out: st.floor(.., y0=214)): water that moves, tide marks, a grating
    to walk on with its rail, lifebuoy, a depth board, and the pumpmen's duck. level = height of the water in metres"""
    x0, x1, g, st_, y_ = X(u0), X(u1), G('sump ' + name), struct('#4a5a5e', .5), paint('#c8a23a', .45, .4, .6, under=RUSTY)
    cm = concrete('#8a8680', .9, 0)
    g.quadz(x0, x1, 0, d, level, water(water_, shade(water_, -.45), .8, .06))
    g.box(x0, x1, -.02, .20, level - .3, .055, cm, top=concrete('#a09a92', .9, 0))
    g.box(x0, x1, -.027, -.02, -.02, .050, hazard(pitch=.3))
    g.box(x0, x1, d - .05, d - .004, level, level + .34, concrete('#5c6a5c', 1., 0, wet=.6))
    ya, yb = SY(level, d), SY(.055, .2)
    K.add_life('water', rect=[round(u0, 1), round(ya, 1), round(u1 - u0, 1), round(yb - ya, 1)], speed=9, tint='#bfe0d4', alpha=.16)
    K.puddle(u0, ya, u1 - u0, yb - ya, .14)
    if catwalk:
        a, b = d * .50, d * .50 + .72
        for q in (a, b):
            g.box(x0, x1, q - .03, q + .03, .02, .13, y_)
        n = int((x1 - x0) / .14)
        for k in range(n):
            q = x0 + (x1 - x0) * k / n
            g.box(q, q + .075, a + .03, b - .03, .10, .125, st_)
        for k in range(max(2, round((x1 - x0) / 1.5)) + 1):
            q = x0 + .06 + (x1 - x0 - .12) * k / max(2, round((x1 - x0) / 1.5))
            g.tube([(q, b, .12), (q, b, 1.08)], .024, y_, 8)
            g.tube([(q, a + .05, level - .5), (q, a + .05, .06)], .035, st_, 8)
        for z in (.60, 1.08):
            g.tube([(x0, b, z), (x1, b, z)], .024, y_, 8)
        q = x0 + (x1 - x0) * .72                                            # lifebuoy
        for k in range(8):
            t = k * math.pi / 4
            g.tube([(q + .27 * math.cos(t + v * math.pi / 16), b - .06, .74 + .27 * math.sin(t + v * math.pi / 16)) for v in range(5)], .062, paint('#d8503a' if k % 2 else '#ece4d4', .5, .3, .5), 10, False)
    if board:
        bx = x0 + (x1 - x0) * .16
        g.box(bx - .13, bx + .13, d - .10, d - .05, level - .1, 2.0, paint('#ece4d0', .5, .4, .6))
        for k in range(12):
            z = .02 + k * .16
            g.box(bx - .13, bx - (.03 if k % 2 else -.02), d - .106, d - .10, z, z + .022, flat('#22242c'))
            if k % 2 == 0:
                _t(str(k // 2 + 1), bx + .075, z + .012, .10, '#22242c', 'BebasNeue-Regular.ttf', d - .104)
        g.box(bx - .16, bx + .16, d - .112, d - .10, 1.52, 1.56, paint('#c8302e', .4, .2, .3))
        _note(('WE SWAM', 'HOME'), bx + .55, 1.55, .56, .32, d - .06, .04, bg='#d8c8a0')
    g.build()
    if duck:
        ux, dd = u0 + (u1 - u0) * .36, d * .33
        with grab() as o:
            q, x, c = G('duck noink'), X(ux), paint('#f2c832', .35, .1, .1)
            n0 = len(q.v)
            q.ball(x, dd, level + .05, .13, c, 14, .085, .10)
            q.ball(x + .085, dd, level + .17, .068, c, 12)
            q.poly([(x - .10, dd, level + .06), (x - .185, dd, level + .15), (x - .06, dd - .02, level + .11)], c)
            q.lathe([(.026, 0), (.018, .045), (0, .05)], x + .14, dd, level + .165, paint('#e8762a', .4, .1, .1), 8, 'x')
            q.ball(x + .105, dd - .058, level + .19, .013, flat('#1c1a22'), 6)
            q.build()
        K.sprite(name + '_duck', 'drift', ux, SY(level, dd), o, to=[(u1 - u0) * .34, 0], period=26, bob=[.9, 2.6, 5])


@art2d.cached
def _puff(seed=0, side=1, n=200):
    """breath of steam, thin at its mouth"""
    r, im = random.Random(seed), Image.new('L', (n, n), 0)
    d = ImageDraw.Draw(im)
    for i in range(46):
        t = r.random() ** .8
        q, a = 5 + 34 * t, (n * .08 + n * .66 * t, n * .80 - n * .58 * t + r.uniform(-1, 1) * 26 * t)
        lay = Image.new('L', (n, n), 0)
        ImageDraw.Draw(lay).ellipse((a[0] - q, a[1] - q, a[0] + q, a[1] + q), fill=int(74 * (1 - t) + 16))
        im = Image.composite(Image.new('L', (n, n), 235), im, lay)
    im = im.filter(ImageFilter.GaussianBlur(7))
    o = Image.new('RGBA', (n, n), '#e4eeec')
    o.putalpha(im)
    return o if side > 0 else o.transpose(Image.FLIP_LEFT_RIGHT)


def leak(K, g, u, y, d=-.62, kind='steam', side=1, r=.18, rag=True, bucket=None, k=1., puff=.8):
    """a joint that has never been tight, at screen point (u, y) of a pipe of radius r: a rag and a trouser belt round it, steam towards side (or kind 'drip') in the picture and in the game;
    bucket = screen line on which a zinc bucket catches it"""
    x, z = X(u), Z(y, d)
    if rag:
        g.tube([(x - .13, d, z), (x - .08, d, z), (x + .07, d, z), (x + .13, d, z)], [r * 1.05, r * 1.28, r * 1.22, r * 1.05], cloth('#b8584a', '#d8c8a8', .06), 14)
        g.tube([(x - .035, d, z), (x + .035, d, z)], r * 1.34, flat('#4a3024', .6), 14)
        g.box(x - .05, x + .05, d - r * 1.36, d - r * 1.30, z - .045, z + .045, brass())
        g.poly([(x + .05, d - r * 1.2, z - r * .5), (x + .11, d - r * 1.2, z - r * .4), (x + .17, d - r * .9, z - r * 2.0), (x + .07, d - r * .9, z - r * 1.8)], cloth('#b8584a', '#d8c8a8', .06))
    if kind == 'steam':
        K.add_ambient('steam', u + side * 5, y - 3, rate=2 * k)
        if puff:
            geo.card(_puff(int(u), side), x + side * .55 * k, z + .52 * k, 1.35 * k, 1.35 * k, y=d - r * 1.5, rough=1., glow=.45 * puff, name='puff noink flat')
    else:
        K.add_ambient('drip', u, SY(z - r, d), rate=2 * k)
    if bucket is not None:
        c = D(bucket) + .17
        g.lathe([(.11, 0), (.16, .27), (.172, .275), (.165, .28), (.15, .26), (.14, .20)], x, c, 0, galv(), 18)
        g.lathe([(.139, .20), (0, .20)], x, c, 0, flat('#7ab0b0', .1), 16)
        g.tube([(x + .165 * math.cos(t), c - .02, .27 + .10 * -math.sin(t)) for t in (math.pi * i / 10 for i in range(11))], .008, steel(), 5)


def switchboard(K, name, u, y=214, w=2.2, h=2.05, d=0., out=.30, color='#4c6660', labels=('PUMP 1', 'PUMP 2', 'PUMP 3'), alarm='SUMP HIGH', note=('IF IT BLINKS', 'RUN. IF IT STOPS', 'RUN FASTER'), power=18):
    """control panel of the pumps: dials, knife switches and signal lamps for each of labels; some lamps blink in the game, and the big red one of the alarm with its bell. note = what somebody has taped to it"""
    x, z0, g, m = X(u), Z(y, d), G('board ' + name), paint(color, .4, .3, .55, under='#a8a294')
    dk, sm, f = paint(shade(color, -.35), .45, .4, .6), steel(), d - out
    a, b, n = x - w / 2, x + w / 2, len(labels)
    g.box(a, b, f, d, z0, z0 + h, m)
    g.box(a - .03, b + .03, f - .03, d, z0 + h, z0 + h + .05, dk)
    g.box(a - .01, b + .01, f - .012, d, z0, z0 + .12, dk)
    cw = (w - .10) / (n + (.9 if alarm else 0))
    lit = []
    for i, t in enumerate(labels):
        c = a + .05 + cw * (i + .5)
        g.box(c - cw / 2 + .02, c + cw / 2 - .02, f - .014, f, z0 + .62, z0 + h - .06, flat('#2c3036', .35))   # slate
        g.box(c - cw / 2 + .03, c + cw / 2 - .03, f - .010, f, z0 + .16, z0 + .58, m)
        g.box(c + cw / 2 - .10, c + cw / 2 - .07, f - .03, f - .010, z0 + .34, z0 + .42, brass())
        gauge(g, U(c), SY(z0 + h - .28, f), min(.17, cw * .33), 'AMPS', (.55, .0, .72, .4)[i % 4], f - .014, .8, stub=False, out=.05)
        g.box(c - cw * .32, c + cw * .32, f - .022, f - .014, z0 + h - .575, z0 + h - .505, paint('#ece4d0', .5, .2, .4))
        _t(t, c, z0 + h - .54, .055, '#22242c', y=f - .025, wear=.1)
        for j, q in enumerate(('#ff4030', '#ffb030', '#50e070')):
            on = (i + j) % 3 == 0 or (i == 0 and j == 2)
            lx, lz = c + (j - 1) * cw * .28, z0 + h - .72
            g.lathe([(.040, 0), (.040, -.022)], lx, f - .014, lz, brass(), 12, 'y')
            if on:
                lit.append((lx, lz, q))
            else:
                g.lathe([(.032, -.018), (.030, -.045), (0, -.06)], lx, f - .014, lz, flat(shade(q, -.55), .15), 12, 'y')
        for q in (-1, 1):                                                   # knife switch
            lx = c + q * cw * .15
            up = i % 2 == 0
            g.box(lx - .012, lx + .012, f - .05, f - .014, z0 + .90, z0 + .97, copper())
            g.box(lx - .012, lx + .012, f - .05, f - .014, z0 + 1.10, z0 + 1.17, copper())
            _bar(g, (lx, z0 + .93), (lx, z0 + (1.20 if up else .70)), f - .056 - (.0 if up else .03), f - .046, .020, copper())
        zz = z0 + (1.20 if i % 2 == 0 else .70)
        g.tube([(c - cw * .20, f - .06, zz), (c + cw * .20, f - .06, zz)], .020, flat('#1c1a20', .3), 8)
    for i, group in enumerate((lit[::2], lit[1::2])):
        with grab() as o:
            q = G(f'lamps {name}{i}')
            for lx, lz, c in group:
                q.lathe([(.033, -.018), (.031, -.048), (0, -.066)], lx, f - .014, lz, emit(c, 7, 3.), 12, 'y')
            q.build()
        if i and group:
            K.flicker(name + '_lamps', (u - w * 14 - 4, u + w * 14 + 4, SY(z0 + h, f) - 4, SY(z0 + .8, f)), o, 'blink', period=.9, duty=.6)
    if alarm:
        c, zz = b - .05 - cw * .45, z0 + h - .32
        g.box(c - cw * .42, c + cw * .42, f - .014, f, z0 + .62, z0 + h - .06, paint('#c8a23a', .5, .4, .5))
        g.box(c - cw * .40, c + cw * .40, f - .022, f - .014, z0 + h - .60, z0 + h - .51, paint('#c8302e', .4, .2, .3))
        _t(alarm, c, z0 + h - .555, .060, '#fff2dc', y=f - .025, width=cw * .72, wear=.1)
        g.lathe([(.115, 0), (.115, -.03), (.09, -.04)], c, f - .014, zz, sm, 18, 'y')
        g.lathe([(.13, 0), (.13, -.02), (.10, -.07), (.04, -.09), (.015, -.09), (.015, -.11), (0, -.11)], c, f - .014, z0 + .98, brass(), 20, 'y')
        if note:
            _note(note, c - .02, z0 + .60, cw * .86, cw * .62, f - .028, -.05, size=44)
        with grab() as o:
            q = G('alarm ' + name)
            q.lathe([(.088, -.03), (.084, -.09), (.05, -.13), (0, -.14)], c, f - .014, zz, emit('#ff3a28', 9, 3.2), 18, 'y')
            q.build()
            if power:
                geo.light('POINT', (c, f - .75, zz), power, '#ff4030', .12)
        yy = SY(zz, f)
        K.flicker(name, (u + w * 14 - 44, u + w * 14 + 34, yy - 26, yy + 44), o, 'blink', period=1.3, duty=.5)
        K.glow(U(c), yy, 26, '#ff4030', .2, link=name)
    for k in range(3):                                                      # conduits into the wall above
        g.tube([(a + .3 + k * .12, d - .06, z0 + h), (a + .3 + k * .12, d - .06, z0 + h + 1.1 + k * .3)], .022, galv(), 7)
    g.lathe([(.05, 0), (.055, .10), (.05, .10), (.045, .02), (0, .02)], b - .25, f + .12, z0 + h + .05, flat('#d8d0bc', .3), 14)
    g.build()


PUMPS = dict(exposure=1.1, white=6., sat=1.12, contrast=1.1, shadow_tint='#234860', light_tint='#ffcf90', tint=.12, bloom=.5)


def sheet_pumps(K):
    """pump house from inside: the sump with its catwalk and sluice, three pumps with names, a tank, leaks, the board that blinks"""
    m = castfloor('#7c7a74', wet=.42)
    st.floor(K, m, -30, 176, y0=214)
    st.floor(K, m, 176, 670)
    lane(K, 176, 670, 240)
    lo = tiles('#b8c4b0', .20, .10, '#5a645c', .2, .8, band=(1.55, 1.75, '#2f6a5a'))
    b = Face(-30, 190, -40, lo, d=2.4, name='sump wall')
    b.done()
    f = Face(176, 670, -40, lo, name='pump wall')
    f.done()
    g = G('pumps steel')
    g.box(X(176) - .02, X(176) + .10, -.03, 2.4, -.1, 9., stone('#a8a498'))
    sump(K, 'sump', -30, 172)
    penstock(K, 'gate', 62, 196, 2.34, 1.0, .9)
    pipe(g, [(168, 60), (660, 60)], .17, -.34, '#5a7a70', label='RIVER OUT')
    leak(K, g, 338, 60, -.34, r=.17, side=1)
    pumpset(K, 'mabel', 262, lady='MABEL', no=1, pipe_to=66)
    pumpset(K, 'doris', 408, lady='DORIS', no=3, still=True, pipe_to=66)
    switchboard(K, 'board', 498)
    tank(g, 568, 218, .5)
    ladder(g, 612, 20, None)
    leak(K, g, 636, 60, -.34, kind='drip', r=.17, bucket=218)
    for u in (60, 262, 430, 590):
        highbay(g, u, 88, -.95, power=260)
    g.build()
    person('townb', X(330), -.9, 0)
    _show(K)


sheet_pumps.light, sheet_pumps.look = lambda K: hall_light(K, '#9ab4c0', '#74868a', '#565654', 1.9, '#d0e4e8', 1.6), PUMPS


# ================================================================================================= rail yard
def _railbar(g, x0, x1, d, z, m, top=None):
    """one loose rail along the picture, z = its underside"""
    g.box(x0, x1, d - .062, d + .062, z, z + .018, m)
    g.box(x0, x1, d - .012, d + .012, z + .018, z + .105, m)
    g.box(x0, x1, d - .034, d + .034, z + .105, z + .145, m, top=top or m)


def _cat(g, x, d, z, c='#d08a3c', c2='#f0dcc0', k=1.):
    """cat asleep, rolled up"""
    m, w = flat(c, .95), flat(c2, .95)
    g.ball(x, d, z + .085 * k, .17 * k, m, 14, .095 * k, .11 * k)
    g.ball(x - .13 * k, d - .06 * k, z + .075 * k, .072 * k, m, 12)
    g.ball(x - .16 * k, d - .11 * k, z + .055 * k, .032 * k, w, 8)
    for q in (-.045, .035):
        g.poly([(x + (-.13 + q - .025) * k, d - .07 * k, z + .125 * k), (x + (-.13 + q + .028) * k, d - .07 * k, z + .125 * k), (x + (-.13 + q) * k, d - .06 * k, z + .185 * k)], m)
    g.tube([(x + .15 * k, d - .06 * k, z + .05 * k), (x + .06 * k, d - .13 * k, z + .03 * k), (x - .06 * k, d - .145 * k, z + .03 * k)], [.03 * k, .028 * k, .016 * k], m, 7)
    for q in (-.04, .03, .10):
        g.tube([(x + q * k, d - .10 * k, z + .12 * k), (x + q * k, d - .02 * k, z + .182 * k)], .011 * k, flat(shade(c, -.35), .95), 5)


def railstack(g, u, y=217, w=4.4, rows=3, n=3, d=None, end='#e8e0cc', label='90 LB - B & W', cat=True):
    """stack of rails on timbers along a wall: rusty webs, bright heads, painted ends, a chalk board and (cat) somebody asleep on it. w = length in metres"""
    r, d0, x = R(), D(y) if d is None else d, X(u)
    ms = [metal(c, .6, .9, .6, .4) for c in ('#7e4e38', '#6e4636', '#8a5a40')]
    hd, wd, z = metal('#b4b2b4', .28, .3, .3), wood('#6e5644', .9, .9, .8), 0.
    for j in range(rows):
        for q in (-.40, -.02, .38):
            a = x + q * w + r.uniform(-.06, .06)
            g.box(a - .07, a + .07, d0 - .03, d0 + n * .16 + .04, z, z + .085, wd)
        z += .085
        for i in range(n - (j == rows - 1)):
            a, b, dd = x - w / 2 + r.uniform(-.14, .10), x + w / 2 + r.uniform(-.10, .16), d0 + .075 + i * .16 + (.08 if j == rows - 1 else 0)
            m = r.choice(ms)
            _railbar(g, a, b, dd, z, m, hd)
            for e, s_ in ((a, 1), (b, -1)):
                _railbar(g, *sorted((e - s_ * .002, e + s_ * .16)), dd - .0025, z + .001, paint(end if (i + j) % 3 else '#c8402e', .5, .4, .6))
        z += .145
    if label:
        _note((label,), x - w * .22, z * .52, .82, .19, d0 - .045, .03, bg='#2c3a34', color='#ece8dc', size=46)
    if cat:
        _cat(g, x + w * .17, d0 + .16, z + .002)
    return z


def wheelset(g, u, y=217, r=.46, d=None, z=0., pair=False, spoked=False, color='#5a4238', chalk=None, lean=0., tread=True, gauge_=1.43):
    """railway wheel facing the viewer: tyre with its polished tread, flange, disc or spokes, axle end. pair = with its axle and the second wheel behind (needs 1.6 m of room behind);
    lean = radians it leans back against a wall; chalk = what the wheel tapper has written on it"""
    x, d0 = X(u), D(y) + .07 if d is None else d
    m, br, n0 = metal(color, .6, .9, .5, .5), metal('#c6c8ce', .2, .12, .2), len(g.v)
    zc = z + r
    if pair:
        g.tube([(x, d0, zc), (x, d0 + gauge_, zc)], r * .17, m, 14)
        g.lathe([(0, 0), (r * .98, 0), (r, .06), (r * 1.07, .065), (r * 1.07, .10), (0, .10)], x, d0 + gauge_ - .1, zc, m, 32, 'y')
    g.lathe([(r * 1.07, .10), (r * 1.07, .065), (r, .06)], x, d0, zc, m, 36, 'y')
    g.lathe([(r, .06), (r * .985, -.05)], x, d0, zc, br if tread else m, 36, 'y')
    g.lathe([(r * .985, -.05), (r * .84, -.05), (r * .82, .0)], x, d0, zc, m, 36, 'y')
    if spoked:
        for k in range(9):
            a = 2 * math.pi * k / 9 + .2
            g.tube([(x + r * .16 * math.cos(a), d0 + .01, zc + r * .16 * math.sin(a)), (x + r * .85 * math.cos(a), d0 + .01, zc + r * .85 * math.sin(a))], [r * .075, r * .055], m, 6)
        g.ring(x, 0, zc, r * .60, r * .83, d0 - .02, d0 + .04, m, 10, -2.2, -.94)
    else:
        g.lathe([(r * .83, .0), (r * .62, .035), (r * .34, .0), (r * .26, -.02)], x, d0, zc, m, 32, 'y')
        for k in range(4):
            a = k * math.pi / 2 + .5
            g.lathe([(r * .085, -.004), (0, -.004)], x + r * .5 * math.cos(a), d0 + .008, zc + r * .5 * math.sin(a), liner(), 12, 'y')
    g.lathe([(r * .26, .03), (r * .26, -.05), (r * .17, -.06), (r * .17, -.13), (r * .12, -.14), (0, -.14)], x, d0, zc, m, 20, 'y')
    g.lathe([(r * .11, -.143), (0, -.143)], x, d0, zc, br, 14, 'y')
    if lean:
        _pitch(g, lean, d0, z, n0)
    if chalk:
        o = text(chalk, x, zc - r * .56, .11, flat('#f0ece4', .95), 'PermanentMarker-Regular.ttf', y=d0 - .056 - lean * r * .2, ext=.0008, bev=0, name='text sharp flat', width=r * 1.35)
        return o


def wheelsets(g, u, y=217, n=4, r=.45, d=None, pair=False, chalk=(None, 'SINGS FLAT', None, 'OK')):
    """row of wagon wheels on a piece of old rail, chocked, different sizes and kinds. pair = whole axles (stand them in a yard, 1.6 m deep), otherwise they lean against the wall"""
    q, d0 = R(), D(y) + .10 if d is None else d
    step, x = r * 2.32, X(u)
    a, b = x - step * n / 2 - .1, x + step * n / 2 + .1
    for k in ((0, 1.43) if pair else (0,)):
        _railbar(g, a, b, d0 + k + .02, 0, metal('#7e4e38', .6, .9, .6, .4))
    for i in range(n):
        k = r * q.uniform(.86, 1.06)
        wheelset(g, U(x + (i - (n - 1) / 2) * step), r=k, d=d0, z=.145, pair=pair, spoked=i % 3 == 1, color=q.choice(('#5a4238', '#6a4a3a', '#4c4448')), chalk=chalk[i % len(chalk)] if chalk else None, lean=0. if pair else .10)
        c = x + (i - (n - 1) / 2) * step + k * .72
        g.prism([(d0 - .06, .145), (d0 + .06, .145), (d0 + .06, .27), (d0 - .06, .27)], c, c + .15, wood('#a07848', .8, .9, .7))


def bufferstop(g, u, side=1, y=206, d=None, gauge_=1.43, lamp=True, bed=True, color='#c03a2c'):
    """end of a track that comes from the left (side 1) or right: two bent rails, a red beam with two buffers, a red lamp, and behind it (bed) the flower bed somebody digs there instead of moving it.
    y = screen line of the near rail"""
    x, d0, s = X(u), D(y) if d is None else d, side
    m, rd, wh = metal('#7e4e38', .6, .9, .6, .4), paint(color, .45, .4, .6), paint('#ece4d4', .5, .4, .6)
    for b in (d0, d0 + gauge_):
        g.tube([(x - s * 1.1, b, .14), (x - s * .25, b, .20), (x + s * .02, b, .52), (x + s * .05, b, 1.16)], .062, m, 8)
        g.tube([(x + s * .06, b, 1.0), (x + s * 1.0, b, .12)], .055, m, 8)
        g.box(*sorted((x - s * 1.15, x + s * 1.1)), b - .10, b + .10, .0, .07, wood('#5a4638', .9, 1., .8))
    n = 7
    for k in range(n):                                                      # beam in red and white
        a, b = d0 - .34 + (gauge_ + .68) * k / n, d0 - .34 + (gauge_ + .68) * (k + 1) / n
        g.box(*sorted((x - s * .20, x + s * .04)), a, b, .78, 1.10, rd if k % 2 == 0 else wh)
    for b in (d0 - .02, d0 + gauge_ + .02):
        g.lathe([(.07, 0), (.07, -s * .22), (.20, -s * .23), (.205, -s * .27), (0, -s * .29)], x - s * .20, b, .94, iron(), 18, 'x')
    if lamp:
        g.box(x - .10, x + .06, d0 - .24, d0 - .08, 1.10, 1.34, paint('#22242c', .4, .4, .6))
        g.lathe([(.05, 0), (.05, .04), (.02, .09), (0, .09)], x - .02, d0 - .16, 1.34, iron(), 10)
        g.lathe([(.055, 0), (.05, -.02), (0, -.03)], x - .02, d0 - .24, 1.22, emit('#ff4030', 6, 3.), 14, 'y')
        core.K.glow(U(x - .02), SY(1.22, d0 - .25), 15, '#ff4030', .18)
    if bed:                                                                 # sleepers, earth, flowers
        a, b = sorted((x + s * 1.15, x + s * 2.55))
        w_ = wood('#5e4a3a', .9, 1., .8)
        g.box(a, b, d0 - .25, d0 - .10, 0, .30, w_)
        g.box(a, b, d0 + .55, d0 + .70, 0, .30, w_)
        for q in (a, b - .14):
            g.box(q, q + .14, d0 - .10, d0 + .55, 0, .28, w_)
        g.quadz(a, b, d0 - .10, d0 + .55, .24, flat('#3c2c26', .95))
        r = R()
        for k in range(9):
            q = a + .16 + (b - a - .3) * k / 8
            g.leaves(q, d0 + .15, .24, .13, .24 + .2 * (k % 3 == 1), leaf('#4e8a42', '#78aa50'), 12, .06)
            c = flat(('#e8b83a', '#e06a4a', '#ece4dc', '#c85a8a')[k % 4], .8)
            for _ in range(3):
                g.ball(q + r.uniform(-.09, .09), d0 + r.uniform(-.0, .22), .46 + .2 * (k % 3 == 1) + r.uniform(-.06, .08), .042, c, 7)
        _note(('END OF LINE.', 'PLEASE WATER'), (a + b) / 2, .60, .74, .30, d0 - .19, .02, bg='#d8c8a0')
        g.box((a + b) / 2 - .018, (a + b) / 2 + .018, d0 - .185, d0 - .17, .1, .5, w_)


def pointslever(g, u, y=217.5, side=1, thrown=False, disc=True, number='14'):
    """ground lever that sets the points: weighted arm with its white iron ball, rod to the rails, and a target disc on a post that shows which way they lie"""
    x, d0, s = X(u), D(y) + .06, side * (-1 if thrown else 1)
    wd, bk, wh, yl = wood('#5e4a3a', .9, 1., .8), paint('#262830', .4, .5, .6, under=RUSTY), paint('#ece6da', .4, .35, .5, under=RUSTY), paint('#d8a42c', .4, .35, .5, under=RUSTY)
    for q in (-.36, .36):
        g.box(x + q - .10, x + q + .10, d0, d0 + .46, 0, .09, wd)
    g.box(x - .30, x + .30, d0 + .10, d0 + .34, .09, .25, bk)
    g.lathe([(.12, 0), (.12, -.05), (.05, -.06), (0, -.06)], x, d0 + .10, .20, yl, 16, 'y')
    e = (x + s * .62, d0 + .06, .66)
    g.tube([(x, d0 + .06, .20), (x + s * .32, d0 + .06, .44), e], [.032, .028, .026], bk, 8)
    g.ball(x + s * .40, d0 + .05, .50, .145, wh, 16)
    g.lathe([(.148, -.03), (.148, .03)], x + s * .40, d0 + .05, .50, bk, 18, 'x')
    g.tube([e, (x + s * .74, d0 + .06, .75)], .022, wd, 7)
    g.tube([(x - side * .30, d0 + .24, .13), (x - side * 1.5, d0 + .24, .10)], .020, steel(), 6)
    if disc:
        a = x - side * .30
        g.tube([(a, d0 + .22, .2), (a, d0 + .22, 1.25)], .026, bk, 8)
        g.lathe([(.23, .012), (.23, -.012), (0, -.012)], a, d0 + .20, 1.32, yl if not thrown else paint('#c8402e', .4, .35, .5), 24, 'y')
        g.box(a - .20, a + .20, d0 + .176, d0 + .186, 1.285, 1.355, bk)
        g.lathe([(.05, 0), (.06, .02), (.06, .10), (.03, .14), (0, .14)], a, d0 + .22, 1.56, bk, 10)
    if number:
        g.box(x - .10, x + .10, d0 + .088, d0 + .10, .12, .24, wh)
        _t(number, x, .18, .085, '#22242c', 'BebasNeue-Regular.ttf', d0 + .085)


def pointrods(g, u0, u1, y=213, n=3, d=-.07, crank=True):
    """rods and a signal wire that run low along a wall from a signal cabin to the points: steel tubes on roller stools, a crank at the end"""
    x0, x1, z = X(u0), X(u1), max(.06, Z(y, d) + .06)
    m, st_ = metal('#8a7e78', .5, .7, .6), iron()
    for i in range(n):
        dd = d - i * .10
        g.tube([(x0, dd, z), (x1 - i * .16, dd, z)], .019, m, 7)
        if crank:
            q = x1 - i * .16
            g.box(q - .05, q + .05, dd - .04, dd + .04, 0, z, st_)
            g.tube([(q - .13, dd - .02, z - .01), (q, dd - .02, z + .02), (q + .01, dd - .02, z + .19)], .022, paint('#b8402e', .5, .5, .6), 6)
            g.ball(q, dd - .03, z + .02, .035, steel(), 8)
    k = x0 + .5
    while k < x1 - .4:
        g.box(k - .03, k + .03, d - n * .10, d + .04, 0, z - .025, st_)
        for i in range(n):
            g.lathe([(.032, -.03), (.032, .03)], k, d - i * .10, z - .012, steel(), 8, 'x')
        k += 1.55
    g.tube([(x0, d, z + .16), (x1, d, z + .17)], .006, steel(), 4)


def coalbunker(g, u, y=217, w=3.2, h=.95, sign=('COAL IS', 'COUNTED'), kind='coal', n=120):
    """bunker built from old sleepers with a heap in it (kinds of heap()), one board of the front already burnt, a shovel, a sign"""
    x, d0, r = X(u), D(y), R()
    w_, x0, x1 = [wood(c, .9, 1., .85) for c in ('#5a4638', '#6a5444', '#4e3e34')], x - w / 2, x + w / 2
    for q in (x0, x1 - .16):
        for k in range(int(h / .21)):
            g.box(q, q + .15, d0 + .03, d0 + .62, k * .21, k * .21 + .195, w_[(k + int(q)) % 3])
        g.box(q - .02, q + .17, d0 - .03, d0 + .06, 0, h + .10, iron())
    for k in range(2):
        a, b = x0 + .15, x1 - .16
        if k:
            b = a + (b - a) * .62
        g.box(a, b, d0 + .0, d0 + .11, k * .19, k * .19 + .175, w_[k])
        for q in (a + .1, b - .1):
            _riv(g, q, d0 - .002, k * .19 + .09, .016, iron())
    heap(g, u, 214 - 8.652 * (d0 + .12), w - .34, h * 1.08, kind, deep=max(.4, -d0 + .1) if d0 < 0 else .8, n=n)
    _shovel(g, x + w * .28, d0 + .10, h * .52, -.16)
    if sign:
        _note(sign, x0 + .36, h * .80, .52, .30, d0 - .035, -.04, bg='#d8d0b8')


def watercrane(K, name, u, y=216, h=2.9, reach=1.5, side=1, color='#3e5a56', hose=.95, fire=False):
    """water crane for steam engines: fluted column, swinging arm towards side, hand wheel, and a leather hose that sways and never quite stops dripping. fire = the stove at its foot that
    keeps it from freezing"""
    x, d0, s, m, dk = X(u), D(y) + .24, side, paint(color, .4, .45, .65, under=RUSTY), paint(shade(color, -.35), .5, .5, .8, under=RUSTY)
    g = G('crane ' + name)
    g.lathe([(.24, 0), (.24, .07), (.19, .11), (.19, .30), (.15, .36), (.125, .44), (.105, h - .52), (.13, h - .48), (.13, h - .40), (.10, h - .36), (.10, h - .12)], x, d0, 0, m, 22)
    for k in range(3):
        g.lathe([(.118, -.03), (.142, -.02), (.142, .02), (.118, .03)], x, d0, .8 + k * .62, dk, 20)
    ex, z = x + s * reach, h
    g.tube(_bend([(x, d0, h - .3), (x, d0, z), (ex, d0, z + .10), (ex, d0, z - .24)], .24, 7), .092, m, 16)
    _flange(g, (x + s * .55, d0, z + .035), (s, 0, .065), .092, dk, .025, 8)
    _flange(g, (ex, d0, z - .18), (0, 0, 1), .092, dk, .025, 8)
    g.lathe([(.06, 0), (.10, .05), (.05, .12), (.03, .20), (0, .22)], x, d0, h + .09, dk, 14)
    g.tube([(x, d0, h + .22), (ex - s * .2, d0, z + .16)], .014, iron(), 5)
    g.tube([(x, d0, h - .1), (x - s * .55, d0, h + .02)], .035, dk, 8)
    g.ball(x - s * .60, d0, h + .03, .12, dk, 14)
    valve(g, u, SY(1.12, d0 - .30), .20, d0 - .30, '#c8a23a', False, back=d0 - .1)
    g.box(x - .17, x + .17, d0 - .145, d0 - .13, 1.62, 1.86, paint('#22384c', .4, .4, .5))
    _t('WATER', x, 1.74, .10, '#f0e8d4', y=d0 - .149)
    g.tube([(ex - s * .05, d0 - .06, z - .1), (ex - s * .32, d0 - .06, 1.35), (ex - s * .32, d0 - .06, 1.15)], .007, iron(), 4)
    g.tube([(ex - s * .32, d0 - .06, 1.15), (ex - s * .32, d0 - .06, 1.02)], .022, wood('#a87c4a', along='z'), 7)
    if fire:
        q = x - s * .52
        g.lathe([(.16, .10), (.18, .12), (.18, .46), (.12, .56), (.05, .60), (.05, h * .62)], q, d0, 0, iron(), 16)
        g.lathe([(.07, -.185), (0, -.185)], q, d0, .26, emit('#ff8a3a', 5, 3.), 12, 'y')
        K.add_ambient('smoke', U(q), SY(h * .62, d0), rate=.4)
        K.glow(U(q), SY(.26, d0 - .19), 20, '#ff8a3a', .2, 'fire')
    g.build()
    with grab() as o:
        q, lt = G('hose ' + name), flat('#3c2c26', .7)
        z1 = z - .22
        q.tube([(ex, d0, z1), (ex + s * .02, d0, z1 - hose * .3), (ex + s * .05, d0, z1 - hose * .7), (ex + s * .04, d0, z1 - hose)], [.10, .105, .098, .115], lt, 14)
        for k in (.06, .5, .96):
            q.lathe([(.112, -.02), (.122, 0), (.112, .02)], ex + s * .03, d0, z1 - hose * k, brass(), 14)
        q.build()
    K.sprite(name, 'sway', U(ex), SY(z1, d0), o, amp=1.8, speed=.7)
    K.add_ambient('drip', U(ex + s * .04), SY(z1 - hose, d0), rate=1.5)


def semaphore(K, name, u, y=215, top=52, arms=(0, 1), side=-1, d=None, color='#e4ded0', number='BW 14', lit=True, post='wood'):
    """railway signal: post with ladder and finial, one or two arms towards side (0 = stop, 1 = clear), coloured glasses in front of their lamps, balance weights and wires. The upper arm is the
    red one, the lower the yellow fishtail; its lamp fails now and then (name)"""
    x, d0, s = X(u), D(y) + .12 if d is None else d, side
    H = Z(top, d0)
    g, bk, wh = G('signal ' + name), paint('#24262e', .45, .5, .7, under=RUSTY), paint(color, .5, .45, .7)
    if post == 'lattice':
        for q in (-.11, .11):
            g.box(x + q - .02, x + q + .02, d0 - .02, d0 + .02, .0, H, bk)
        z, k = .1, 0
        while z < H - .3:
            _bar(g, (x - .10, z + (.26 if k % 2 else 0)), (x + .10, z + (0 if k % 2 else .26)), d0 - .024, d0 - .012, .022, bk)
            z, k = z + .26, k + 1
    else:
        g.slab([(x - .115, .9), (x + .115, .9), (x + .085, H), (x - .085, H)], d0 - .09, d0 + .09, wh)
        g.slab([(x - .13, 0), (x + .13, 0), (x + .118, .9), (x - .118, .9)], d0 - .10, d0 + .10, bk)
    g.lathe([(.13, 0), (.13, .03), (.05, .06), (.075, .14), (.05, .22), (.015, .30), (0, .44)], x, d0, H, paint('#c03a2c', .4, .3, .5), 14)
    a = x - s * .30                                                         # ladder on the other side
    for q in (-.13, .13):
        g.tube([(a + q, d0 + .02, .0), (a + q, d0 + .02, H - .3)], .014, bk, 5)
    for k in range(int((H - .5) / .28)):
        g.tube([(a - .13, d0 + .02, .25 + k * .28), (a + .13, d0 + .02, .25 + k * .28)], .010, bk, 5)
    for k in range(1, 4):
        g.box(*sorted((a, x)), d0 + .0, d0 + .03, H * k / 4 - .015, H * k / 4 + .015, bk)
    for i, st_ in enumerate(arms):
        z, an = H - .38 - i * .95, math.radians((44 if st_ else 0))
        cs, sn = s * math.cos(an), -math.sin(an)
        pt = lambda q, w: (x + cs * q - sn * w * s, z + sn * q + abs(cs) * w)
        c, c2 = (paint('#c8332a', .4, .35, .5), paint('#f0e8dc', .4, .35, .5)) if i == 0 else (paint('#e0a82c', .4, .35, .5), paint('#24262e', .4, .3, .5))
        L, w, dd = 1.25, .12, d0 - .17
        nk = [(.10, w * .8), (.10, -w * .8), (L, -w), (L - (.10 if i else 0), 0), (L, w)]
        P = [pt(*q) for q in nk]
        g.slab(P if s < 0 else P[::-1], dd - .012, dd + .012, c)
        Q = [pt(*q) for q in ((L - .34, w), (L - .34, -w), (L - .20, -w), (L - (.30 if i else .20), 0), (L - .20, w))]
        g.slab(Q if s < 0 else Q[::-1], dd - .017, dd - .012, c2)
        g.lathe([(.07, .1), (.07, -.05), (.03, -.07), (0, -.07)], x, d0 - .14, z, bk, 14, 'y')
        for j, cc in enumerate(('#ff3a28' if i == 0 else '#ffb030', '#50e878')):   # spectacle: the glass that stands before the lamp shines
            on = j == st_
            lx, lz = x - s * .16, z + .02 - (j - st_) * .21
            g.lathe([(.095, .012), (.095, -.02), (.075, -.02)], lx, dd, lz, bk, 16, 'y')
            if on:
                g.box(lx - .09, lx + .09, d0 - .13, d0 + .06, lz - .10, lz + .13, bk)
            with grab() as o:
                q = G(f'glass {name}{i}{j}')
                q.lathe([(.076, -.008), (.05, -.022), (0, -.028)], lx, dd, lz, emit(cc, 8, 3.2) if on and lit else flat(shade(cc, -.45), .15), 16, 'y')
                q.build()
            if on and lit:
                uu, yy = U(lx), SY(lz, dd)
                if i == 0:
                    K.flicker(name, (uu - 6, uu + 6, yy - 6, yy + 6), o, 'buzz', every=[5, 14])
                    K.glow(uu, yy, 20, cc, .22, link=name)
                else:
                    K.glow(uu, yy, 16, cc, .18)
        g.tube([(x + s * .10, d0 - .12, z - .04), (x + s * .10, d0 - .12, .55)], .008, steel(), 4)
        g.tube([(x - s * .02, d0 - .13, .55 + i * .25), (x + s * .50, d0 - .13, .50 + i * .25)], .020, bk, 6)
        g.ball(x + s * .52, d0 - .13, .50 + i * .25, .075, bk, 12)
    if number:
        g.box(x - .17, x + .17, d0 - .118, d0 - .104, 1.28, 1.45, paint('#ece6da', .4, .3, .4))
        _t(number, x, 1.365, .10, '#22242c', 'BebasNeue-Regular.ttf', d0 - .121)
    g.build()


def handcart(g, u, y=217.5, load='churns', side=1, color='#7a3a30', d=None):
    """platform barrow of a goods yard: four spoked wheels, end rails, a drawbar leaning towards side. load: churns, sacks, lamps, cases or None"""
    x, d0, s = X(u), (D(y) if d is None else d) + .04, side
    m, wd, dk, w = paint(color, .5, .5, .7), wood('#8a6a48', .8, .8, .7), iron(), 1.7
    for k in range(5):
        g.box(x - w / 2, x + w / 2, d0 + k * .098, d0 + k * .098 + .09, .47, .515, wd)
    g.box(x - w / 2 - .02, x + w / 2 + .02, d0 - .012, d0 + .02, .40, .50, m)
    g.box(x - w / 2 - .02, x + w / 2 + .02, d0 + .47, d0 + .50, .40, .50, m)
    for q in (-w * .31, w * .31):
        for b in (d0 + .02, d0 + .44):
            r = .21
            g.lathe([(r, .025), (r, -.025), (r * .84, -.025), (r * .84, .025)], x + q, b, r, dk, 22, 'y')
            for k in range(7):
                a = 2 * math.pi * k / 7 + q
                g.tube([(x + q, b, r), (x + q + r * .88 * math.cos(a), b, r + r * .88 * math.sin(a))], .013, m, 5)
            g.lathe([(.045, .03), (.045, -.04), (0, -.045)], x + q, b, r, dk, 10, 'y')
        g.box(x + q - .03, x + q + .03, d0 + .05, d0 + .42, .21, .42, dk)
    for q in (-w / 2, w / 2):
        for b in (d0 + .03, d0 + .45):
            g.tube([(x + q, b, .5), (x + q, b, 1.02)], .018, dk, 6)
        for z in (.76, 1.02):
            g.tube([(x + q, d0 + .03, z), (x + q, d0 + .45, z)], .016, dk, 6)
    e = (x + s * (w / 2 + .42), d0 + .24, 1.0)
    g.tube([(x + s * w / 2, d0 + .24, .36), (x + s * (w / 2 + .12), d0 + .24, .40), e], .022, dk, 7)
    g.tube([(e[0], d0 + .12, 1.0), (e[0], d0 + .36, 1.0)], .020, wd, 7)
    r = R()
    if load == 'churns':
        for i, q in enumerate((-.60, -.21, .18, .57)):
            g.lathe([(.15, 0), (.165, .02), (.165, .36), (.16, .40), (.09, .52), (.09, .60), (.125, .62), (.125, .68), (.05, .71), (0, .71)], x + q, d0 + .22 + .05 * (i % 2), .515, metal('#b4bac0', .3, .15, .5), 20)
            g.tube([(x + q + .165, d0 + .22, .85), (x + q + .20, d0 + .22, .93), (x + q + .15, d0 + .22, 1.0)], .010, steel(), 5)
        _note(('HARMON', 'DAIRY'), x - .21, .80, .20, .17, d0 + .095, 0, bg='#c8a23a', size=60, font='BebasNeue-Regular.ttf')
    elif load == 'sacks':
        for i, (q, z) in enumerate(((-.55, 0), (0, 0), (.55, 0), (-.28, .21), (.27, .21))):
            c = cloth(('#b89a6a', '#a88a5c', '#c4a878')[i % 3], None, .12, .95)
            g.ball(x + q, d0 + .24, .62 + z, .30, c, 16, .115, .20)
            for v in (-1, 1):
                g.poly([(x + q + v * .27, d0 + .18, .64 + z), (x + q + v * .36, d0 + .16, .70 + z), (x + q + v * .34, d0 + .17, .58 + z)], c)
    elif load == 'lamps':
        for i in range(6):
            q = -.68 + i * .27
            g.lathe([(.085, 0), (.09, .02), (.07, .05), (.07, .22), (.09, .24), (.04, .31), (0, .32)], x + q, d0 + .22, .515, paint(('#a8332a', '#3a5a4a', '#c8a23a')[i % 3], .4, .5, .6), 14)
            g.lathe([(.045, 0), (0, -.012)], x + q, d0 + .15, .65, emit(('#ff4a30', '#58e080', '#ffd080')[i % 3], 1.6, 1.6), 12, 'y')
            g.tube([(x + q + .08 * math.cos(t), d0 + .22, .80 + .10 * math.sin(t)) for t in (math.pi * k / 8 for k in range(9))], .007, steel(), 4)
    elif load == 'cases':
        for q, w_, h, c in ((-.45, .62, .42, '#7a4a30'), (.12, .44, .34, '#3a5a5a'), (.55, .36, .52, '#8a3a34')):
            g.box(x + q - w_ / 2, x + q + w_ / 2, d0 + .08, d0 + .42, .515, .515 + h, paint(c, .6, .4, .6))
            for v in (-.3, .3):
                g.box(x + q + v * w_ - .02, x + q + v * w_ + .02, d0 + .072, d0 + .43, .51, .52 + h, flat('#caa060', .6))
            g.tube([(x + q - .08, d0 + .25, .515 + h), (x + q - .06, d0 + .25, .56 + h), (x + q + .06, d0 + .25, .56 + h), (x + q + .08, d0 + .25, .515 + h)], .012, flat('#3a2a22'), 6)


def _yardlight(K):
    """evening in the yards: low sun on the walls, no street opposite that could take it away"""
    rig.sky('#6078bc', '#d8a89c', '#5c5468', 1.7)
    rig.sun((1.2, 1.0, -.95), 8.5, '#ffa866', 1.6, None, [(40, 230, 268, 306), (400, 640, 306, 344)])


def sheet_railyard(K):
    """rail yard: a siding that ends in a flower bed, points, a signal, water crane, coal, rails with a cat on them, wheels, a barrow"""
    from . import vehicles
    _yard(K, '#7e7472', back=11.)
    b = Shed(-30, 344, 72, '#6a7884', d=5.4, rust=.5, name='shed five')
    bay(K, b, 40, 128, 106, number='5', fill='lamps')
    panes(b, 176, 104, 60, 34)
    panes(b, 252, 104, 60, 34, broken=.2)
    wallname(b, 'SHED 5', 216, 88, .62, wear=.3)
    b.pitched(48)
    b.done()
    f = Face(344, 670, 44, brick('#a85a44', '#86443a', grime=.7), d=.0, name='store')
    for u in (392, 470, 548, 626):
        niche(f, u, 78, 46, 'window', power=0, e=1.3)
    f.cornice()
    f.done()
    vehicles.track(K, -30, 292, 203, wall=None)
    vehicles.gondola(K, 104, 203, load='coal', wall=None)
    g = G('railyard')
    bufferstop(g, 262, 1, 203)
    pointslever(g, 196, 217.5)
    wheelsets(g, 64, 217, 4)
    railstack(g, 590, 217, 4.0)
    coalbunker(g, 494, 217, 2.5)
    handcart(g, 404, 217.5)
    pointrods(g, 350, 660, 213)
    notice(g, 'n', 432, 160, .6, kind='caution', lines=('LOOK BOTH WAYS', 'WAGONS MAKE NO NOISE'))
    g.build()
    semaphore(K, 'home', 322, 216, 60)
    watercrane(K, 'crane', 150, 216.5)
    person('townc', X(232), -1.0, 0)
    _show(K)


sheet_railyard.light, sheet_railyard.look = _yardlight, DUSK
