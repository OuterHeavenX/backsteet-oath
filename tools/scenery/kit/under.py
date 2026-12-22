"""The Underline: a subway line opened in 1931 and shut for years. The Moles live in it, a developer hides cargo in it,
and one old train still runs. Station walls and vaults, platform and track, the Moles' homes, tunnel, cargo vault, the car.

    from kit import under as ul                    # a room of the Underline: light = ul.light, LOOK = ul.LOOK, META = ul.META
    ul.dark(K)                                     # black wall far behind everything (not in the train)
    s = ul.Station(0, 640, ribs=(120, 360, 600))   # tiled wall on the far side of the track, with its vault
    s.mosaic(480, 100); s.ad(200, 98, 'air'); s.done()
    ul.platform(K, 0, 640); ul.columns(K, (120, 360, 600))
    ul.tube(K, 'tube1', 240, 58, state='flicker')

x and y are screen units, sizes named in metres say so; d = metres behind the wall line (y 214). A station wall stands at
d 4.3 behind a track, or at d 0 to 3 without one. Nothing here may stand with its foot below y 219 unless it says so.
Things that move or fail take K and a name. Vaults and bores are cut open towards the viewer: the camera looks down by 18 degrees and
never sees a level ceiling, so overhead there are vaults that rise towards the viewer, girders, lamps, pipes and cables.
"""
import functools
import hashlib
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw

from scn import core, geo, rig
from scn.all import *
from scn.core import S as _S
from scn.shade import Sh, cached
from . import art2d, street as st
from .arch import Face, R, bulbs, curtain, garment, pottery, rubber

ART = 1
LOOK = dict(exposure=1.12, white=5.5, sat=1.10, contrast=1.12, lift='#0a0f18', gain='#fffdf4', shadow_tint='#24406a', light_tint='#ffc880',
            tint=.10, bloom=.62, bloom_at=1.15, ink='#0c1018', ink_a=.78)
META = dict(rim=dict(color='#ffc070', dir=[.3, .9], strength=.45), cast_shadow=dict(dir=[0., .2], alpha=0.),
            grade=dict(lift='#05100c', gain='#f4fff4', saturation=.98, contrast=1.03, vignette=.26))
LIGHTMAP = dict(level=.84, tint=(.98, 1.02, 1.))


# ================================================================================================= light
def light(K, k=1., front='#e6e6dc', air='#6a8490', low='#4a4c54', key=1.):
    """the rig of all underground rooms: a dim green air and one wide soft light from the front, so that people read
    everywhere. k = all of it, key = the front light only. The islands of light come from tubes, bulbs, fires"""
    rig.sky(air, air, low, .42 * k)
    n = max(1, round(K.W / 640))
    for i in range(n):                                                       # hangs over the viewer's head, looks at the wall foot
        o = _lamp('AREA', (X(K.W) * (i + .5) / n, -17., 13.), 1080 * k * key, front, X(K.W) / n * 1.15, size_y=5.)
        geo.aim(o, (X(K.W) * (i + .5) / n, -3., .4))


def _lamp(*a, **k):
    """geo.light, but not mirrored in wet floors and glazed tiles (what is mirrored is the glowing glass that one sees)"""
    o = geo.light(*a, **k)
    o.visible_glossy = False
    return o


def pool(K, u, y=262, r=70, power=700, color='#ffc27a', soft=1.2, h=5.5):
    """pool of light on the floor from an unseen lamp overhead: middle (u, y), r = its half width in units. Makes the islands in the dark"""
    x, d = X(u), D(y)
    return _lamp('SPOT', (x, d + .6, h), power, color, soft, (math.radians(-6), 0, 0), spot=math.degrees(2 * math.atan(X(r) * 1.25 / h)))


def dark(K, d=14., c='#0c1216'):
    """black wall far behind everything, so that no hole is left in the picture; use it in every room but the train"""
    g = G('dark noink')
    a, b = st.ends(K)
    g.quad(X(a), X(b), -6, 24, d, flat(c, .95, 0.))
    g.build()


# ================================================================================================= surfaces
def _arc(s, sh):
    """texture coordinates in metres (along, up) that follow the vault sh = (d, zs, a, b); up runs on from the wall below"""
    if not sh:
        return s.uv()
    d, zs, a, b = sh
    p, n = s.xyz(s.pos()), s.xyz(s.geo().outputs['True Normal'])
    t = s.ma('ARCTAN2', s.ma('DIVIDE', s.sub(p[2], zs), b), s.ma('DIVIDE', s.sub(p[1], d - a), a))
    up = s.mixf(s.lt(p[2], zs), s.add(zs, s.mul(t, (a + b) / 2)), p[2])
    return s.vec(s.mixf(s.gt(s.absv(n[0]), .7), p[0], p[1]), up, 0.)


def _dirt(s, uv, col, amt, z0, c='#1a2420', wet=.0, top=None):
    """grime of a place where water comes through the roof: runs from above, black foot, green film"""
    u = s.xyz(uv)
    big = s.noise(uv, .55, 5, .62)
    col = s.mix(s.mul(s.smooth(big, .42, .72), .50 * amt), col, s.times(col, (.62, .74, .66)))
    run = s.smooth(s.noise(s.vec(s.mul(u[0], 3.4), s.mul(u[1], .16)), 1., 5, .62), .50, .74)
    fine = s.smooth(s.noise(s.vec(s.mul(u[0], 11.), s.mul(u[1], .3)), 1., 4, .6), .55, .8)
    foot = s.mul(s.smooth(u[1], z0 + 1.3, z0), s.smooth(s.noise(uv, 1.5, 5, .65), .25, .7))
    m = s.mx(s.mx(s.mul(run, .62), s.mul(fine, .40)), s.mul(foot, .85))
    if top is not None:
        m = s.mx(m, s.mul(s.smooth(s.add(u[1], s.mul(big, 1.5)), top - .2, top + 2.6), .75))
    m = s.mx(m, s.mul(s.inv(s.ao(.35)), .7))
    return s.mix(s.ma('MULTIPLY', m, amt, clamp=True), col, lin(c)), run


@cached
def glaze(c='#cfd8c6', bands=(), sh=None, w=.152, h=.076, age=.62, z0=0., top=None, grout='#4e5650', lost=.010, rough=.16, vary=.13, offset=.5):
    """white glazed station tile gone green-grey: runs of water, mended patches, missing tiles.
    bands = ((from, to, colour), ...) heights in metres; sh = Shell.sh when it covers a vault"""
    s = Sh('glaze')
    uv, base = _arc(s, sh), lin(c)
    u = s.xyz(uv)
    r, j = s.bricks(uv, w, h, .0052, offset, .1)
    col = s.mix(r, [x * (1 - vary) for x in base], [min(1, x * (1 + vary * .45)) for x in base])
    col = s.mix(s.mul(s.gt(r, .93), .55), col, lin('#e8e2c8'))                  # mended with another white
    for a, b, q in bands:
        m = s.mul(s.gt(u[1], a), s.lt(u[1], b))
        col = s.mix(m, col, s.times(lin(q), s.mix(r, (.72,) * 3, (1.18,) * 3)))
    gone = s.mul(s.lt(s.noise(uv, .8, 3, .6), .52), s.lt(r, lost * 2.6)) if lost else 0.
    col, run = _dirt(s, uv, col, age, z0, top=top)
    if lost:
        col = s.mix(gone, col, lin('#4a443c'))
    col = s.mix(s.mul(j, .85), col, lin(grout))
    rg = s.add(rough, s.mul(run, .35 * age))
    return s.pbr(col, s.mixf(gone, rg, .9) if lost else rg, normal=s.bump(s.sub(s.inv(j), gone), .45, .007), spec=.55)


@cached
def lining(kind='concrete', c=None, sh=None, z0=0., age=.7, ring=1.25, wet=.3, lime=.35):
    """tunnel wall that follows a vault: concrete (rough boards), brick, or iron (cast segments with bolts)"""
    s = Sh('lining')
    uv = _arc(s, sh)
    u = s.xyz(uv)
    base = lin(c or dict(concrete='#9aa39c', brick='#a0654f', iron='#7a8a86')[kind])
    n, f = s.noise(uv, 1.2, 6, .65), s.noise(uv, 38., 3, .7)
    V = lambda k: [min(1, x * k) for x in base]
    if kind == 'brick':
        r, j = s.bricks(s.warp(uv, 7., .014, 2), .30, .095, .010)
        col = s.mix(r, V(.72), V(1.25))
        col = s.mix(s.mul(s.gt(r, .9), .7), col, lin('#3a2a2c'))
        col = s.mix(j, col, lin('#5a524c'))
        h = s.add(s.inv(j), s.mul(f, .3))
    elif kind == 'iron':
        r, j = s.bricks(uv, ring, .92, .035, .5, .2)
        cell = s.vec(s.sub(s.fract(s.ma('DIVIDE', u[0], ring / 6)), .5), s.sub(s.fract(s.ma('DIVIDE', u[1], .92 / 5)), .5))
        dot = s.lt(s.vm('LENGTH', cell, (0, 0, 0)), .13)
        r2, j2 = s.bricks(uv, ring, .92, .10, .5, .02)
        bolt = s.mul(dot, s.sub(j2, s.mul(j, .999)))
        col = s.mix(n, V(.72), V(1.2))
        col = s.mix(s.smooth(s.add(n, s.mul(f, .3)), .62, .80), col, lin('#7a4426'))
        col = s.mix(s.mul(j, .55), col, V(.35))
        col = s.mix(bolt, col, V(1.5))
        h = s.add(s.mul(j, -1.2), s.mul(bolt, .9))
    else:
        r, j = s.bricks(uv, 2.6, .19, .008, .37, .3)                              # marks of the boards it was cast in
        col = s.mix(n, V(.72), V(1.16))
        col = s.mix(.35, col, s.times(col, s.mix(r, (.72,) * 3, (1.2,) * 3)))
        col = s.mix(s.mul(j, .35), col, V(.4))
        h = s.sub(s.mul(f, .35), s.mul(j, .5))
    col = s.mix(.25, col, s.times(col, s.mix(f, (.55,) * 3, (1.45,) * 3)))
    col, run = _dirt(s, uv, col, age, z0, '#141c1c', top=(sh[1] + 1.5) if sh else None)
    if lime:                                                                    # white lime where water has come through for years
        q = s.mul(s.smooth(s.noise(s.vec(s.mul(u[0], 2.3), s.mul(u[1], .22)), 1.3, 5, .6), .60, .72), s.smooth(s.noise(uv, .5, 2), .46, .6))
        col = s.mix(s.mul(q, lime), col, lin('#a8b0a0'))
    damp = s.smooth(s.noise(uv, .45, 4, .6), .66 - wet * .3, .78 - wet * .3)
    col = s.mix(s.mul(damp, .45), col, s.times(col, (.5, .58, .56)))
    return s.pbr(col, s.mixf(damp, .88, .30), normal=s.bump(h, .55, .016), spec=.4)


@cached
def slabfloor(c='#7c867e', w=1.3, d=3.4, wet=.34, age=.8, joint='#2a3432'):
    """platform floor: big worn slabs, calm under people, wet in places"""
    s = Sh("slabfloor")
    uv, base = s.uv(), lin(c)
    r, j = s.bricks(uv, w, d, .012, 0., .25)
    n, f = s.noise(uv, .8, 6, .62), s.noise(uv, 50., 2, .8)
    col = s.mix(r, [x * .92 for x in base], [x * 1.08 for x in base])
    col = s.mix(s.smooth(n, .32, .75), col, s.times(col, (.70, .75, .74)))
    col = s.mix(.22, col, s.times(col, s.mix(f, (.55,) * 3, (1.45,) * 3)))
    ck = s.voronoi(s.warp(uv, 2.6, .4, 4), .30, 'DISTANCE_TO_EDGE')
    j = s.mx(j, s.mul(s.smooth(ck, .009, .003), s.smooth(s.noise(uv, .5, 2), .52, .64)))
    col = s.mix(s.mul(j, .7), col, lin(joint))
    col = s.mix(s.mul(s.inv(s.ao(.6)), age), col, lin('#0e1614'))
    q = s.noise(uv, .42, 4, .55)
    damp, pud = s.smooth(q, .92 - wet, 1.08 - wet), s.smooth(q, 1.13 - wet, 1.15 - wet)
    col = s.mix(s.mul(damp, .42), col, s.times(col, (.52, .60, .60)))
    return s.pbr(s.hue(col, .06), s.mixf(pud, s.mixf(damp, .62, .30), .05), normal=s.bump(s.mul(s.sub(s.mul(f, .2), j), s.inv(pud)), .35, .010), spec=.5)


def steelwork(c='#2f5c4c', wear=.55):
    """old thick paint on riveted steel"""
    return paint(c, .42, wear, .75, under='#6a3c26', bump=.2)


@cached
def gold(e=.22, c='#dcae50'):
    """gilt letters and trims that keep a little shine of their own; real brass turns black where there is nothing bright to mirror"""
    s = Sh('gold')
    col = s.mix(s.noise(s.uv(), 6., 4, .6), [x * .7 for x in lin(c)], [min(1, x * 1.2) for x in lin(c)])
    return s.pbr(col, .35, emit=col, estr=e, spec=.6)


def grubby(c, grime=.8):
    """painted wood of a hut or a door that has lived elsewhere before"""
    return paint(c, .6, .6, grime, under='#8a7058')


# ================================================================================================= vaults
class Shell:
    """section of a tunnel or station: an upright wall at depth d up to the height zs, then a vault that comes towards the viewer
    (a metres deep, b metres high; b None = as high as the picture needs). at(y) = the point of it that shows at screen line y"""

    def __init__(s, d=0., zs=3.3, a=5.5, b=None, z0=0., top=-34):
        if b is None:                                                            # just high enough to leave the picture at line `top`
            r = a * ST + (SY(zs, d) - top) / _S
            b = math.sqrt(max(.01, r * r - (a * ST) ** 2)) / CT
        s.d, s.zs, s.a, s.b, s.z0 = d, zs, a, b, z0
        s.sh = (d, zs, a, b)
        s.r, s.phi = math.hypot(b * CT, a * ST), math.atan2(a * ST, b * CT)
        s.end = math.pi / 2 - s.phi + .10                                        # a little beyond the last point that can be seen
        s.top = SY(*reversed(s.p(math.pi / 2 - s.phi)))                          # highest screen line the vault reaches

    def p(s, t, out=0.):
        """(depth, height) at angle t; out = metres inwards from the surface"""
        n = math.hypot(math.cos(t) / s.a, math.sin(t) / s.b)
        return s.d - s.a + s.a * math.cos(t) - out * math.cos(t) / s.a / n, s.zs + s.b * math.sin(t) - out * math.sin(t) / s.b / n

    def ang(s, y):
        q = (core.P.foot - y) / _S - s.zs * CT - (s.d - s.a) * ST
        return math.asin(max(-1., min(1., q / s.r))) - s.phi

    def at(s, y, out=0.):
        """(depth, height) of the surface at screen line y; out = metres in front of it"""
        t = s.ang(y)
        return (s.d - out, Z(y, s.d - out)) if t <= 0 else s.p(t, out)

    def line(s, out=0., n=16, y0=None, y1=None):
        """points (depth, height) from the foot (or line y1) up to the end (or line y0)"""
        t1 = s.end if y0 is None else s.ang(y0)
        lo = s.z0 if y1 is None else s.at(y1)[1]
        ta = 0. if y1 is None else max(0., s.ang(y1))
        pts = [(s.d - out, lo)] if ta <= 0 else []
        return pts + [s.p(ta + (t1 - ta) * k / n, out) for k in range(n + 1)]

    def skin(s, g, x0, x1, mat, n=18, wall=False):
        """the vault itself (and the wall below it)"""
        pts = [s.p(s.end * k / n) for k in range(n + 1)]
        g.sheet(lambda u, v: (x0 + (x1 - x0) * u, *pts[round(v * n)]), 1, n, mat)
        if wall:
            g.box(x0, x1, s.d, s.d + .3, s.z0, s.zs, mat)

    def rib(s, g, x, w, t, mat, y1=None, n=18, side=None, y0=None):
        """a band of width w standing t metres proud of the surface"""
        a, b = s.line(t, n, y0, y1), s.line(-.02, n, y0, y1)
        for i in range(len(a) - 1):
            p, q, r, o = a[i], a[i + 1], b[i + 1], b[i]
            g.poly([(x - w / 2, *p), (x + w / 2, *p), (x + w / 2, *q), (x - w / 2, *q)], mat, True)
            g.poly([(x - w / 2, *o), (x - w / 2, *p), (x - w / 2, *q), (x - w / 2, *r)], side or mat)
            g.poly([(x + w / 2, *p), (x + w / 2, *o), (x + w / 2, *r), (x + w / 2, *q)], side or mat)

    def pipe(s, g, y, out, r, mat, x0, x1, n=9):
        """pipe or cable along the wall at screen line y"""
        d, z = s.at(y, out)
        g.tube([(x0, d, z), (x1, d, z)], r, mat, n, False)
        return d, z


def arches(g, x0, x1, z0, z1, hs, y0, y1, mat, n=16):
    """wall slab with round-headed openings; hs = [(centre, half width, foot, springing, rise)] in metres"""
    a = x0
    for xc, hw, zb, zs, ri in sorted(hs):
        if xc - hw > a + 1e-4:
            g.box(a, xc - hw, y0, y1, z0, z1, mat)
        if zb > z0:
            g.box(xc - hw, xc + hw, y0, y1, z0, zb, mat)
        pts = [(xc - hw * math.cos(math.pi * k / n), zs + ri * math.sin(math.pi * k / n)) for k in range(n + 1)]
        for (xa, za), (xb, zb_) in zip(pts, pts[1:]):
            g.poly([(xa, y0, za), (xb, y0, zb_), (xb, y0, z1), (xa, y0, z1)], mat)
            g.poly([(xa, y1, za), (xb, y1, zb_), (xb, y0, zb_), (xa, y0, za)], mat, True)
        a = xc + hw
    if x1 > a + 1e-4:
        g.box(a, x1, y0, y1, z0, z1, mat)


def voussoirs(g, xc, zs, hw, rise, w, y0, y1, mat, n=15, key=None, foot=None, gap=.007):
    """ring of wedge stones round an arch: hw = inner half width, w = thickness; key = material of the keystone, foot = the jambs go down to that height"""
    P = lambda r, t: (xc - (hw + r) * math.cos(t), zs + (rise + r) * math.sin(t))
    for k in range(n):
        t0, t1 = math.pi * k / n + gap / hw, math.pi * (k + 1) / n - gap / hw
        q = k == n // 2
        o = .05 if q and key else 0
        g.slab([P(0, t0), P(w + o, t0), P(w + o, t1), P(0, t1)][::-1], y0 - o, y1, key if q and key else mat)
    if foot is not None:
        h = zs - foot
        m = max(1, round(h / .34))
        for sd in (-1, 1):
            for k in range(m):
                a, b = sorted((xc + sd * hw, xc + sd * (hw + w * (1. if k % 2 else 1.25))))
                g.box(a, b, y0, y1, foot + h * k / m + gap / 2, foot + h * (k + 1) / m - gap / 2, mat)


def rivets(g, pts, r=.022, mat=None, n=6):
    """domed heads on faces that look at the viewer: pts = [(x, depth, height)]"""
    m = mat or steelwork()
    for x, d, z in pts:
        g.lathe([(r, 0), (r * .72, -r * .55), (0, -r * .8)], x, d, z, m, n, 'y')


def _frange(a, b, step):
    n = max(1, round((b - a) / step))
    return [a + (b - a) * (i + .5) / n for i in range(n)]


def show(K):
    """for contact sheets: swinging and turning things are pictures of their own and would be missing there"""
    for s in K.sprites:
        for o in s['objects']:
            o.hide_render = False
# ================================================================================================= pictures (drawn once, kept in .cache/art)
GREEN, OCHRE, BONE, MAROON, STEEL_ = '#2c5c4c', '#c89a3c', '#dcdcc6', '#6e2028', '#56666a'


def _sig(c):
    return c.co_code, tuple(_sig(k) if hasattr(k, 'co_code') else repr(k) for k in c.co_consts), c.co_names


def drawn(f):
    """like art2d.cached, but a changed drawing is drawn again by itself"""
    @functools.wraps(f)
    def g(*a, **k):
        key = hashlib.md5(repr((a, sorted(k.items()), _sig(f.__code__), f.__defaults__, ART)).encode()).hexdigest()[:12]
        p = os.path.join(art2d.DIR, f'{f.__name__.lstrip("_")}_{key}.png')
        if not os.path.exists(p):
            f(*a, **k).save(p + f'.{os.getpid()}', 'PNG')
            os.replace(p + f'.{os.getpid()}', p)
        return p
    return g


class Pen:
    """draws in the coordinates of the finished picture but three times as fine, so that every edge comes out smooth"""

    def __init__(s, w, h, bg=(0, 0, 0, 0), k=3):
        s.w, s.h, s.k = w, h, k
        s.im = Image.new('RGBA', (w * k, h * k), bg)
        s.d = ImageDraw.Draw(s.im)

    def q(s, pts): return [(x * s.k, y * s.k) for x, y in pts]
    def b(s, x, y, rx, ry): return [v * s.k for v in (x - rx, y - ry, x + rx, y + ry)]
    def rect(s, x0, y0, x1, y1, c=None, r=0, o=None, w=0): s.d.rounded_rectangle([v * s.k for v in (x0, y0, x1, y1)], r * s.k, fill=c, outline=o, width=int(w * s.k))
    def ell(s, x, y, rx, ry=None, c=None, o=None, w=0): s.d.ellipse(s.b(x, y, rx, ry or rx), fill=c, outline=o, width=int(w * s.k))
    def poly(s, pts, c): s.d.polygon(s.q(pts), fill=c)
    def line(s, pts, c, w=2): s.d.line(s.q(pts), fill=c, width=max(1, int(w * s.k)), joint='curve')
    def arc(s, x, y, rx, ry, a0, a1, c, w=2): s.d.arc(s.b(x, y, rx, ry), a0, a1, fill=c, width=max(1, int(w * s.k)))
    def pie(s, x, y, rx, ry, a0, a1, c): s.d.pieslice(s.b(x, y, rx, ry), a0, a1, fill=c)

    def text(s, t, font, size, x, y, c, w=None, align='c', rot=0):
        """x = middle (or left / right edge with align l / r), y = middle of the capitals, w = greatest width"""
        f = art2d.fit(s.d, t, font + ('' if font.endswith('.ttf') else '-Regular.ttf'), (w or 9999) * s.k, size * s.k)
        b, m = s.d.textbbox((0, 0), t, font=f), s.d.textbbox((0, 0), 'H', font=f)
        tw, cy = b[2] - b[0], (m[1] + m[3]) / 2
        if rot:
            g = Image.new('L', (int(tw + 40), int(b[3] - b[1] + 40)), 0)
            ImageDraw.Draw(g).text((20 - b[0], 20 - b[1]), t, font=f, fill=255)
            g = g.rotate(rot, Image.BICUBIC, expand=True)
            s.im.paste(c, (int(x * s.k - g.width / 2), int(y * s.k - g.height / 2)), g)
        else:
            s.d.text((x * s.k - b[0] - (tw / 2 if align == 'c' else tw if align == 'r' else 0), y * s.k - cy), t, font=f, fill=c)

    def fade(s, y0, y1, c0, c1):
        """background that runs from one colour to another"""
        for y in range(int(y0 * s.k), int(y1 * s.k)):
            s.d.line((0, y, s.im.width, y), fill=hexmix(c0, c1, (y / s.k - y0) / (y1 - y0)))

    def done(s): return s.im.resize((s.w, s.h), Image.LANCZOS)


def _field(w, h, cell, seed):
    """soft random field 0..1"""
    r, a, b = np.random.default_rng(seed), int(w / cell) + 3, int(h / cell) + 3
    im = Image.fromarray((r.random((b, a)) * 255).astype(np.uint8)).resize((int(a * cell), int(b * cell)), Image.BICUBIC)
    return np.asarray(im, np.float32)[:h, :w] / 255


def _seed(*a): return int(hashlib.md5(repr(a).encode()).hexdigest()[:8], 16)


def _aged(im, seed, yellow=.35, torn=0, edge='#d8cdb4'):
    """old paper: yellowed, stained from below, creased; torn = number of pieces that are gone (transparent, with a white tear line)"""
    a = np.asarray(im.convert('RGBA'), np.float32) / 255
    h, w = a.shape[:2]
    r = np.random.default_rng(seed)
    n, f = _field(w, h, 60, seed), _field(w, h, 5, seed + 1)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    c = a[..., :3]
    c = c * (1 - yellow * (.35 + .65 * n)[..., None] * np.array([.06, .22, .55], np.float32)) * (.93 + .1 * f[..., None])
    c = c + (np.array([.10, .085, .06], np.float32) * yellow)
    c = c * (1 - .28 * np.clip((yy / h - .72 + .3 * n) / .3, 0, 1) * n)[..., None]
    for _ in range(3):                                                    # folds
        t = r.uniform(.15, .85) * (w if r.random() < .5 else h)
        d = np.abs((xx if t < w and r.random() < .5 else yy) - t - 3 * n)
        c = c * (1 - .16 * np.clip(1 - d / 1.6, 0, 1))[..., None] + .07 * np.clip(1 - np.abs(d - 2.2) / 1.4, 0, 1)[..., None]
    al = a[..., 3]
    j = .75 * _field(w, h, 34, seed + 2) + .25 * _field(w, h, 9, seed + 3)
    for _ in range(torn):
        side = r.integers(0, 4)
        cx, cy = [(r.uniform(0, w), 0), (r.uniform(0, w), h), (0, r.uniform(0, h)), (w, r.uniform(0, h))][side]
        q, t = r.uniform(.15, .34) * w, r.uniform(-.5, .5)
        ex, ey = (r.uniform(.6, 1.), r.uniform(1.3, 2.6)) if side < 2 else (r.uniform(.9, 1.7), r.uniform(.7, 1.1))
        u, v = (xx - cx) + t * (yy - cy), (yy - cy) - t * .3 * (xx - cx)
        d = np.hypot(u / ex, v / ey) - q * (.35 + 1.0 * j)
        m = np.clip(1 - d / (3. + 6 * j), 0, 1) * (d > 0)
        c = c * (1 - m[..., None]) + np.array([int(edge[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32) * m[..., None]
        al = al * np.clip(d / 1.2, 0, 1)
    return Image.fromarray((np.clip(np.dstack([c, al]), 0, 1) * 255).astype(np.uint8))


def _enamel(im, seed, chips=.5, rust='#7a3e20'):
    """vitreous enamel that has been hit and has rusted: chips at the rim, the screw holes and in a few other places"""
    a = np.asarray(im.convert('RGBA'), np.float32) / 255
    h, w = a.shape[:2]
    r = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    n = .62 * _field(w, h, 11, seed) + .38 * _field(w, h, 4, seed + 1)
    e = np.minimum(np.minimum(xx, w - xx), np.minimum(yy, h - yy)) / 14.
    k = np.clip(1.05 - e, 0, 1) * .42
    for cx, cy in [(10, 10), (w - 10, 10), (10, h - 10), (w - 10, h - 10)] + [(r.uniform(0, w), r.choice([0, h])), (r.choice([0, w]), r.uniform(0, h)), (r.uniform(.1, .9) * w, r.choice([.12, .88]) * h)]:
        k = np.maximum(k, .50 * np.clip(1.25 - np.hypot(xx - cx, yy - cy) / r.uniform(6, 17), 0, 1))
    f = n + k * (.4 + chips)
    c = a[..., :3]
    halo, hole = np.clip((f - .86) / .12, 0, 1)[..., None], np.clip((f - .97) / .025, 0, 1)[..., None]
    rc = np.array([int(rust[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
    c = c * (1 - halo * .55) + rc * halo * .55
    c = c * (1 - hole) + np.array([.13, .10, .11], np.float32) * hole
    run = _field(w, h, 3, seed + 5)[:1] * np.ones((h, 1), np.float32)                  # rust that has run down
    c = c * (1 - .16 * np.clip((run - .62) * 4, 0, 1) * np.clip(yy / h, 0, 1))[..., None]
    return Image.fromarray((np.clip(np.dstack([c, a[..., 3]]), 0, 1) * 255).astype(np.uint8))


# ------------------------------------------------------------------------------------------------- old advertising
def _ad_air(p):
    p.fade(0, 340, '#d8482e', '#f6c860')
    for k in range(9):
        p.rect(0, 150 + k * 15, 240, 152 + k * 15 + k * .8, '#f8dc90')
    p.ell(168, 190, 62, c='#fbeec0')
    r = random.Random(4)
    x = 0
    while x < 240:
        w, h = r.uniform(10, 26), r.uniform(16, 62)
        p.rect(x, 268 - h, x + w, 268, '#7a2a40')
        x += w
    p.poly([(26, 116), (60, 96), (178, 70), (212, 72), (224, 80), (208, 92), (90, 122), (44, 126)], '#f4ead0')       # airliner
    p.line([(48, 113), (214, 80)], '#28406a', 4)
    p.poly([(112, 100), (150, 90), (70, 164), (52, 168)], '#e2d6b8')
    p.poly([(128, 92), (152, 86), (170, 38), (158, 40)], '#c8bc9e')
    p.poly([(26, 116), (44, 110), (30, 70), (16, 74)], '#c8302e')
    p.poly([(24, 118), (48, 114), (8, 134), (0, 130)], '#e2d6b8')
    for a, b in ((98, 132), (80, 150), (160, 64)):
        p.line([(a + 12, b - 16), (a + 24, b - 26)], '#28406a', 5)
        p.ell(a + 25, b - 27, 3, 11, '#f8f2e0')
    for k in range(7):
        p.ell(100 + k * 15, 95 - k * 3.2, 2.6, c='#28406a')
    p.text('FLY', 'Limelight', 84, 70, 42, '#fff4d8', 120)
    p.rect(0, 268, 240, 340, '#1e2c50')
    p.text('BELLWETHER AIR', 'Limelight', 34, 120, 294, '#f8dc90', 216)
    p.text('HARBOR TO HARBOR', 'BebasNeue', 21, 120, 321, '#f4ead0')


def _ad_fizz(p):
    p.rect(0, 0, 240, 340, '#c42a28')
    for k in range(18):
        a = k * math.pi / 9
        p.poly([(150, 170), (150 + 330 * math.cos(a), 170 + 330 * math.sin(a)), (150 + 330 * math.cos(a + .17), 170 + 330 * math.sin(a + .17))], '#d8443a')
    p.ell(160, 176, 74, c='#f4e4c0')
    p.poly([(140, 70), (178, 70), (180, 126), (200, 166), (200, 268), (192, 280), (126, 280), (118, 268), (118, 166), (138, 126)], '#2f6a44')
    p.rect(138, 58, 180, 72, '#e0b440', 3)
    p.poly([(124, 172), (131, 150), (134, 262), (124, 262)], '#74b088')
    p.rect(118, 176, 200, 226, '#f4e4c0')
    p.text('Fizz', 'Lobster', 34, 159, 199, '#c42a28')
    r = random.Random(2)
    for _ in range(26):
        q = r.uniform(3, 10)
        p.ell(r.uniform(70, 226), r.uniform(20, 250), q, c=None, o='#f8dc90', w=2)
    p.text('Fizz', 'Lobster', 104, 74, 62, '#fff4d8', 150, rot=9)
    p.rect(0, 290, 240, 340, '#2a1c28')
    p.text('IT TICKLES!', 'AlfaSlabOne', 28, 120, 315, '#f0c040', 220)


def _ad_soap(p):
    p.fade(0, 340, '#8ac0c8', '#d8e8dc')
    p.line([(0, 78), (120, 92), (240, 74)], '#4a5a60', 2)
    p.poly([(62, 86), (96, 90), (120, 102), (146, 90), (178, 82), (214, 130), (190, 146), (176, 128), (178, 216), (64, 216), (66, 130), (52, 148), (28, 132)], '#fdfcf2')
    p.poly([(96, 90), (120, 102), (146, 90), (132, 118), (120, 104), (108, 118)], '#d4dcd4')
    p.line([(120, 104), (120, 214)], '#c4d0cc', 2)
    for k in range(4):
        p.ell(126, 126 + k * 24, 2.4, c='#8aa0a0')
    for x in (74, 170):
        p.rect(x - 3, 74, x + 3, 98, '#c88a48', 1)
    for x, y, q in ((40, 190, 22), (200, 176, 30), (208, 60, 14), (30, 60, 10), (178, 224, 13), (66, 236, 16)):
        p.ell(x, y, q, c=None, o='#f8fcfa', w=3)
        p.arc(x, y, q * .6, q * .6, 190, 260, '#f8fcfa', 3)
    p.rect(0, 246, 240, 340, '#1e5a78')
    p.text('KETTLE', 'Shrikhand', 58, 120, 270, '#fdf6e0', 210)
    p.text('SOAP', 'AlfaSlabOne', 30, 62, 312, '#f0c040')
    p.text('MONDAY, DONE BY NOON', 'BebasNeue', 18, 164, 312, '#fdf6e0', 124)


def _ad_dance(p):
    p.fade(0, 340, '#161a3c', '#4a2450')
    for k in range(7):
        a = -2.5 + k * .32
        p.poly([(120, 250), (120 + 330 * math.cos(a), 250 + 330 * math.sin(a)), (120 + 330 * math.cos(a + .14), 250 + 330 * math.sin(a + .14))], '#3a2a60')
    r = random.Random(9)
    for _ in range(36):
        p.ell(r.uniform(0, 240), r.uniform(0, 170), r.uniform(.8, 2.2), c='#f8e8b0')
    p.ell(120, 262, 96, 13, '#e0b050')
    p.poly([(96, 262), (92, 190), (86, 142), (96, 122), (116, 122), (124, 146), (118, 192), (122, 262), (110, 262), (106, 206), (104, 262)], '#0c0c1c')     # he
    p.ell(107, 106, 12, 14, '#c88a60')
    p.pie(107, 101, 13, 12, 180, 360, '#1c1420')
    p.poly([(128, 142), (146, 142), (150, 176), (186, 240), (120, 248), (130, 178)], '#d83a4a')                                                              # she
    p.ell(136, 120, 11, 13, '#e0a878')
    p.pie(138, 116, 14, 15, 160, 380, '#6a2a20')
    p.line([(148, 146), (172, 118), (196, 104)], '#e0a878', 6)
    p.line([(112, 132), (138, 152)], '#0c0c1c', 8)
    p.line([(140, 246), (134, 264)], '#e0a878', 5)
    p.text('PALACE', 'Limelight', 52, 120, 34, '#f0c860', 210)
    p.text('BALLROOM', 'Limelight', 30, 120, 72, '#f8e8c0', 190)
    p.rect(0, 284, 240, 340, '#e0b050')
    p.text('SATURDAYS  75c', 'BebasNeue', 40, 120, 313, '#1c1430', 214)


def _ad_hats(p):
    p.rect(0, 0, 240, 340, '#e8dcc0')
    p.rect(12, 12, 228, 328, None, 0, '#6a3a28', 3)
    p.poly([(74, 158), (80, 96), (104, 74), (126, 88), (150, 70), (172, 92), (178, 158)], '#7a4630')
    p.poly([(74, 138), (178, 138), (179, 160), (73, 160)], '#2a1c20')
    p.poly([(26, 176), (60, 152), (126, 164), (190, 150), (218, 158), (190, 182), (126, 188), (66, 184)], '#8a5238')
    p.poly([(168, 140), (196, 74), (204, 92), (180, 144)], '#c8302e')
    p.line([(170, 142), (198, 82)], '#f0a080', 1.5)
    p.text('GRADY', 'AbrilFatface', 62, 120, 228, '#2a1c20', 200)
    p.text('A HAT FOR EVERY HEAD', 'BebasNeue', 24, 120, 268, '#c8302e', 196)
    p.text('ALSO FOR HEADS LIKE YOURS', 'BebasNeue', 18, 120, 296, '#6a3a28', 190)


def _ad_luma(p):
    p.rect(0, 0, 240, 340, '#1f7a78')
    for k in range(24):
        a = k * math.pi / 12
        p.poly([(120, 150), (120 + 330 * math.cos(a), 150 + 330 * math.sin(a)), (120 + 330 * math.cos(a + .13), 150 + 330 * math.sin(a + .13))], '#2a908a')
    p.line([(120, 86), (78, 40)], '#2a1c20', 4)
    p.line([(120, 86), (166, 34)], '#2a1c20', 4)
    p.rect(40, 84, 200, 214, '#8a4a2c', 16)
    p.rect(52, 96, 160, 202, '#2a2028', 22)
    p.rect(58, 102, 154, 196, '#c8e8dc', 20)
    p.ell(106, 142, 20, 24, '#4a6a70')
    p.pie(106, 200, 38, 34, 180, 360, '#4a6a70')
    for y in (120, 148):
        p.ell(180, y, 10, c='#e8c86a')
        p.line([(180, y), (184, y - 7)], '#6a3a20', 3)
    for k in range(4):
        p.rect(168, 170 + k * 8, 192, 173 + k * 8, '#5a2c1c')
    for x in (62, 178):
        p.poly([(x - 6, 214), (x + 6, 214), (x + (6 if x > 100 else -10), 242), (x + (10 if x > 100 else -6), 242)], '#5a2c1c')
    p.text('LUMA', 'Righteous', 66, 120, 268, '#fbf0d0', 200)
    p.text('14 WHOLE INCHES', 'BebasNeue', 30, 120, 311, '#f0c040', 206)


def _ad_sea(p):
    p.fade(0, 200, '#f4c040', '#f8e09a')
    p.ell(176, 74, 34, c='#f06a3a')
    for k in range(7):
        y = 180 + k * 13
        p.poly([(0, y + 6)] + [(x * 12, y + 5 * math.sin(x * 1.1 + k * 1.7)) for x in range(21)] + [(240, 300), (0, 300)], ['#2a8a98', '#1f7488'][k % 2])
    p.poly([(0, 262), (90, 244), (240, 268), (240, 300), (0, 300)], '#f0d8a0')
    for k in range(6):
        a0, a1 = 180 + k * 30, 210 + k * 30
        p.pie(92, 176, 72, 62, a0, a1, ['#d8382e', '#fdf6e0'][k % 2])
    p.line([(92, 118), (92, 252)], '#5a3a28', 4)
    p.rect(108, 242, 160, 250, '#d8382e', 2)
    p.line([(160, 246), (180, 222)], '#d8382e', 6)
    p.text('TAKE', 'BebasNeue', 26, 50, 28, '#6a2430')
    p.text('LINE 4', 'AlfaSlabOne', 40, 76, 58, '#c8302e', 128)
    p.rect(0, 288, 240, 340, '#1e2c50')
    p.text('TO THE SEA', 'Limelight', 40, 120, 314, '#fdf0c8', 212)


def _ad_first(p):
    p.rect(0, 0, 240, 340, '#e8e0c4')
    p.rect(0, 0, 240, 84, GREEN)
    p.text('LET THEM', 'BebasNeue', 46, 120, 28, '#f4ecd0', 206)
    p.text('OFF FIRST', 'BebasNeue', 42, 120, 64, '#f0c040', 206)
    p.rect(92, 104, 226, 280, '#8a3038', 6)
    p.rect(106, 116, 156, 280, '#c8d8cc')
    p.rect(162, 116, 212, 280, '#2a2430')
    for x, y, c, h in ((182, 196, '#d88a3a', 84), (134, 190, '#2f6a8a', 90), (62, 200, '#3a3a48', 80), (34, 208, '#b84a4a', 72)):
        p.poly([(x - 9, y), (x + 9, y), (x + 17, y + h * .72), (x - 17, y + h * .72)], c)
        p.rect(x - 10, y + h * .7, x - 3, y + h, '#1c1820')
        p.rect(x + 3, y + h * .7, x + 10, y + h, '#1c1820')
        p.ell(x, y - 13, 11, c='#e0b088')
        p.pie(x, y - 16, 12, 10, 180, 360, '#3a2420')
    p.poly([(28, 150), (74, 150), (74, 140), (90, 156), (74, 172), (74, 162), (28, 162)], '#c8302e')
    p.rect(0, 280, 240, 340, GREEN)
    p.text('YOUR UNDERLINE THANKS YOU', 'BebasNeue', 25, 120, 311, '#f4ecd0', 212)


def _ad_lost(p):
    p.rect(0, 0, 240, 340, '#d8a040')
    p.pie(118, 176, 88, 82, 180, 360, '#22304c')
    for k in range(4):
        p.ell(118 - 66 + k * 44, 178, 22, 10, '#d8a040')
    for k in range(3):
        p.arc(118, 176, 22 + k * 34, 82, 180, 360, '#3a4c70', 2)
    p.line([(118, 92), (118, 246)], '#22304c', 5)
    p.arc(106, 246, 12, 12, 0, 180, '#22304c', 5)
    p.ell(186, 232, 24, 9, '#8a2c30')
    p.pie(186, 230, 15, 24, 180, 360, '#8a2c30')
    p.text('LEFT', 'AlfaSlabOne', 38, 76, 32, '#22304c')
    p.text('SOMETHING?', 'AlfaSlabOne', 32, 120, 70, '#22304c', 214)
    p.rect(0, 268, 240, 340, '#22304c')
    p.text('LOST PROPERTY', 'BebasNeue', 40, 120, 290, '#f8e8c0', 212)
    p.text('MILL CUT, LOWER HALL', 'BebasNeue', 24, 120, 321, '#d8a040', 206)


def _ad_oats(p):
    p.rect(0, 0, 240, 340, '#d8742c')
    p.ell(120, 178, 100, c='#f0b040')
    p.poly([(36, 204), (40, 166), (70, 132), (104, 116), (142, 124), (170, 118), (196, 132), (212, 158), (206, 186), (190, 196), (178, 190), (172, 224), (160, 224), (156, 196), (96, 192), (90, 228), (76, 228), (72, 196), (52, 188), (48, 230), (38, 230)], '#4a2a20')
    p.poly([(158, 124), (176, 112), (206, 128), (216, 164), (200, 192), (174, 184), (160, 158)], '#331c18')
    p.poly([(186, 126), (196, 104), (206, 100), (202, 128)], '#f4e8cc')
    p.ell(200, 150, 3, c='#f4e8cc')
    p.text('BISON', 'Ultra', 58, 120, 40, '#fbf0d0', 214)
    p.text('OATS', 'Ultra', 52, 120, 86, '#331c18', 190)
    p.rect(0, 262, 240, 340, '#331c18')
    p.text('BREAKFAST', 'BebasNeue', 42, 120, 285, '#f0b040', 210)
    p.text('WITH HORNS', 'BebasNeue', 32, 120, 320, '#fbf0d0', 210)


def _ad_ferry(p):
    p.fade(0, 340, '#20283c', '#7a3a44')
    p.ell(74, 126, 40, c='#e8d8a8')
    p.poly([(0, 236), (150, 226), (190, 196), (240, 192), (240, 262), (0, 262)], '#0e1220')
    p.rect(60, 208, 140, 234, '#0e1220')
    p.rect(92, 178, 108, 210, '#0e1220')
    for k in range(6):
        p.rect(66 + k * 12, 214, 72 + k * 12, 221, '#f0c860')
    p.pie(178, 214, 66, 78, 180, 360, '#8a2430')                                         # her
    p.ell(176, 126, 31, 38, '#e0b094')
    p.poly([(142, 128), (140, 88), (168, 74), (208, 86), (216, 136), (204, 172), (204, 118), (184, 100), (160, 104), (150, 118)], '#241418')
    p.ell(166, 126, 5, 2.4, '#1c1420')
    p.ell(188, 126, 5, 2.4, '#1c1420')
    p.ell(177, 147, 7, 3.2, '#b82430')
    p.text('THE LAST', 'Yellowtail', 54, 104, 34, '#f8e8c0', 190)
    p.text('FERRY', 'AlfaSlabOne', 58, 120, 290, '#f0c040', 214)
    p.text('SHE NEVER BOUGHT A RETURN', 'BebasNeue', 19, 120, 325, '#f8e8c0', 216)


def _ad_bread(p):
    p.rect(0, 0, 240, 340, '#f0c44c')
    p.poly([(0, 210), (240, 160), (240, 340), (0, 340)], '#c8402e')
    p.rect(44, 120, 196, 206, '#c87a38', 18)
    for k in range(4):
        p.ell(64 + k * 37, 124, 23, 19, '#e0964a')
    p.poly([(44, 150), (196, 150), (196, 206), (44, 206)], '#f4e6c4')
    p.text("HARMON'S", 'Lobster', 40, 120, 176, '#c8402e', 142)
    p.text('SOFT AS', 'Shrikhand', 46, 120, 34, '#8a2c24', 200)
    p.text('SUNDAY', 'Shrikhand', 52, 120, 82, '#c8402e', 214)
    p.text('BREAD', 'AlfaSlabOne', 58, 120, 262, '#fdf0c8', 210)
    p.text('BAKED BEFORE YOU WAKE', 'BebasNeue', 22, 120, 312, '#f0c44c', 206)


def _by(prefix):
    """all functions of this module whose names begin like that"""
    return {n[len(prefix):]: f for n, f in list(globals().items()) if n.startswith(prefix)}


ADS = _by('_ad_')


@drawn
def ul_ad(name, torn=0, seed=0):
    """advertising poster of the fifties, 240 x 340: """
    p = Pen(240, 340)
    ADS[name](p)
    return _aged(p.done(), _seed(name, seed), .45, torn)


# ------------------------------------------------------------------------------------------------- cards above the windows of the car (300 x 120)
CARDS = {     # name: (background, big words, font, size, colour, small words, colour, picture)
    'fizz': ('#c42a28', 'Fizz', 'Lobster', 92, '#fff4d8', 'IT TICKLES!', '#f0c040', 'bottle'),
    'hold': ('#e8dcc0', 'HOLD ON.', 'AlfaSlabOne', 48, '#8a2430', 'OTIS BRAKES LATE.', '#28303c', 'hand'),
    'spit': ('#2c5c4c', 'SPITTING IS', 'BebasNeue', 46, '#f4ecd0', 'NOT A CONVERSATION', '#f0c040', 'no'),
    'sleep': ('#22304c', 'ASLEEP?', 'AlfaSlabOne', 50, '#f8dc90', 'YOU WAKE UP AT DOCKS', '#e8dcc0', 'moon'),
    'type': ('#e8b85a', 'LEARN TYPING', 'BebasNeue', 50, '#3a2430', 'BY MAIL. NO TYPING NEEDED', '#8a2430', 'pen'),
    'luma': ('#1f7a78', 'LUMA', 'Righteous', 70, '#fbf0d0', '14 WHOLE INCHES', '#f0c040', 'tv'),
    'rent': ('#d8d4bc', 'THIS SPACE', 'BebasNeue', 54, '#6a6458', 'FOR RENT', '#8a2430', None),
    'bread': ('#f0c44c', "Harmon's", 'Lobster', 62, '#c8402e', 'SOFT AS SUNDAY', '#6a2a1c', 'loaf'),
    'ride': ('#6e2028', 'SHARE THE RIDE', 'Limelight', 36, '#f8dc90', 'LINE 4  SINCE 1931', '#f4ecd0', 'train'),
    'sea': ('#f4b840', 'LINE 4', 'AlfaSlabOne', 56, '#c8302e', 'GOES TO THE SEA', '#1f5a78', 'sun'),
}


def _cardpic(p, k, x=246, y=60):
    if k == 'bottle':
        p.poly([(x - 9, 14), (x + 9, 14), (x + 10, 40), (x + 20, 58), (x + 20, 112), (x - 20, 112), (x - 20, 58), (x - 10, 40)], '#2f6a44')
        p.rect(x - 20, 66, x + 20, 92, '#f4e4c0')
        for a, b, q in ((-34, 30, 5), (-28, 60, 7), (32, 34, 6), (36, 74, 4), (-36, 92, 4)):
            p.ell(x + a, b, q, c=None, o='#f8dc90', w=2)
    elif k == 'hand':
        p.arc(x, 78, 24, 26, 0, 360, '#a87a3c', 7)
        p.line([(x, 0), (x, 52)], '#5a3a2a', 7)
        p.rect(x - 16, 44, x + 16, 62, '#d8a078', 6)
        for q in range(4):
            p.rect(x - 16 + q * 8, 50, x - 9 + q * 8, 72, '#d8a078', 3)
    elif k == 'no':
        p.ell(x, y, 40, c='#f4ecd0')
        p.poly([(x - 16, y - 20), (x + 14, y - 8), (x + 18, y + 4), (x + 4, y + 8), (x + 8, y + 22), (x - 18, y + 24)], '#2c3c3c')
        for q in range(3):
            p.ell(x + 26, y - 4 + q * 7, 2.5, c='#4a8ab8')
        p.arc(x, y, 40, 40, 0, 360, '#c8302e', 7)
        p.line([(x - 27, y - 27), (x + 27, y + 27)], '#c8302e', 7)
    elif k == 'moon':
        p.ell(x, y, 36, c='#f8dc90')
        p.ell(x + 16, y - 8, 32, c='#22304c')
        for a, b, s in ((8, -14, 20), (22, -30, 15), (32, -44, 11)):
            p.text('Z', 'BebasNeue', s * 1.5, x + a, y + b, '#e8dcc0')
    elif k == 'pen':
        p.rect(x - 34, y - 14, x + 34, y + 30, '#3a2430', 5)
        p.rect(x - 24, y - 40, x + 24, y - 8, '#fbf4e0')
        for q in range(3):
            p.rect(x - 18, y - 34 + q * 8, x + (16 - q * 9), y - 31 + q * 8, '#8a8078')
        for i in range(3):
            for j in range(7):
                p.ell(x - 26 + j * 8.6, y + 2 + i * 9, 3, c='#e8dcc0')
    elif k == 'tv':
        p.rect(x - 38, y - 30, x + 38, y + 32, '#8a4a2c', 9)
        p.rect(x - 32, y - 23, x + 18, y + 25, '#c8e8dc', 12)
        p.ell(x + 28, y - 10, 5, c='#e8c86a')
        p.ell(x + 28, y + 6, 5, c='#e8c86a')
        p.line([(x - 24, y - 52), (x, y - 30), (x + 26, y - 54)], '#2a1c20', 3)
    elif k == 'loaf':
        p.rect(x - 40, y - 12, x + 40, y + 34, '#c87a38', 9)
        for q in range(4):
            p.ell(x - 28 + q * 19, y - 10, 13, c='#e0964a')
    elif k == 'train':
        p.rect(x - 34, y - 34, x + 34, y + 36, '#e8dcc0', 10)
        p.rect(x - 34, y + 2, x + 34, y + 36, '#a83038', 6)
        p.rect(x - 24, y - 24, x + 24, y - 4, '#2a3440', 3)
        for q in (-20, 20):
            p.ell(x + q, y + 20, 6, c='#f8e8a0')
        p.text('9', 'AlfaSlabOne', 24, x, y + 18, '#f8dc90')
    elif k == 'sun':
        for q in range(12):
            a = q * math.pi / 6
            p.line([(x + 26 * math.cos(a), y - 6 + 26 * math.sin(a)), (x + 38 * math.cos(a), y - 6 + 38 * math.sin(a))], '#f06a3a', 5)
        p.ell(x, y - 6, 22, c='#f06a3a')
        for q in range(2):
            p.line([(x - 46 + i * 7, y + 38 + q * 9 + 3 * math.sin(i * 1.4)) for i in range(14)], '#1f5a78', 4)


@drawn
def ul_card(name, torn=0):
    bg, big, f, size, c, small, c2, pic = CARDS[name]
    p = Pen(300, 120, bg)
    cx, w = (102, 184) if pic else (150, 270)
    p.text(big, f, size, cx, 46, c, w)
    p.text(small, 'BebasNeue', 27, cx, 92, c2, w)
    if pic:
        _cardpic(p, pic)
    p.rect(3, 3, 297, 117, None, 3, c2, 2)
    return _aged(p.done(), _seed(name), .5, torn)


# ------------------------------------------------------------------------------------------------- signs of the railway
@drawn
def ul_enamel(lines, bg='#28406a', fg='#f0ead8', w=300, h=100, font='BebasNeue', border=True, chips=.4, seed=0, arrow=None):
    """enamel sign; lines = one text or several, arrow = 'l', 'r', 'u' """
    p = Pen(w, h, bg)
    lines = (lines,) if isinstance(lines, str) else lines
    if border:
        p.rect(6, 6, w - 6, h - 6, None, 7, fg, 3)
    a = h * .7 if arrow else 0
    x0, x1 = 16 + (a if arrow == 'l' else 0), w - 16 - (a if arrow in ('r', 'u') else 0)
    k = (h - 24) / len(lines)
    for i, t in enumerate(lines):
        p.text(t, font, k * 1.12, (x0 + x1) / 2, 12 + k * (i + .5), fg, x1 - x0)
    if arrow:
        cx, cy, q = (w - 12 - a / 2 if arrow != 'l' else 12 + a / 2), h / 2, a * .34
        pts = [(-1, -.28), (.1, -.28), (.1, -.8), (1, 0), (.1, .8), (.1, .28), (-1, .28)]
        pts = [(-x, y) for x, y in pts] if arrow == 'l' else [(y, -x) for x, y in pts] if arrow == 'u' else pts
        p.poly([(cx + x * q, cy + y * q) for x, y in pts], fg)
    return _enamel(p.done(), _seed(lines, seed), chips)


@drawn
def ul_map(w=560, h=350, here=0):
    """route map of line 4; somebody has added a stop"""
    p = Pen(w, h, '#e6e2cc')
    p.poly([(0, 236), (90, 210), (190, 238), (300, 300), (420, 286), (560, 318), (560, 350), (0, 350)], '#a8ccd0')
    p.poly([(330, 60), (372, 60), (360, 140), (392, 230), (376, 296), (340, 296), (352, 232), (318, 150)], '#a8ccd0')
    for x in range(20, w, 34):
        p.line([(x, 60), (x - 24, h)], '#d8d2b8', 1.5)
    for y in range(80, h, 30):
        p.line([(0, y), (w, y - 14)], '#d8d2b8', 1.5)
    p.rect(0, 0, w, 58, GREEN)
    p.text('THE UNDERLINE', 'Limelight', 40, 222, 30, '#f4ecd0', 380)
    p.ell(504, 29, 22, c='#c8302e')
    p.text('4', 'AlfaSlabOne', 32, 504, 29, '#fdf6e0')
    line = [(84, 176), (186, 176), (238, 226), (304, 226), (358, 176), (428, 176), (464, 214), (496, 214)]
    p.line(line, '#7a1c22', 17)
    p.line(line, '#c8302e', 12)
    stops = [('KESSLER ST', 84, 176, -30, 82), ('MILL CUT', 186, 176, -30, 206), ('FLOODGATE', 271, 226, 32, 271), ('DOCKS', 392, 176, -30, 392), ('FOUNDRY', 482, 214, 32, 484)]
    for t, x, y, dy, lx in stops:
        p.ell(x, y, 13, c='#fdf6e0', o='#241c28', w=5)
        p.text(t, 'BebasNeue', 33, lx, y + dy, '#241c28')
    x, y = stops[here][1:3]
    p.poly([(x, y + 18), (x + 14, y + 40), (x + 5, y + 40), (x + 5, y + 58), (x - 5, y + 58), (x - 5, y + 40), (x - 14, y + 40)], '#c8302e')
    p.rect(x - 58, y + 58, x + 62, y + 96, '#c8302e', 4)
    p.text('YOU ARE HERE', 'BebasNeue', 27, x + 2, y + 77, '#fdf6e0')
    for k in range(9):                                                      # added with a marker
        p.ell(100 + k * 5.4, 188 + k * 9.6, 2.6, c='#1c2a6a')
    p.ell(156, 290, 13, 12, None, '#1c2a6a', 4)
    p.text('home', 'PermanentMarker', 38, 226, 290, '#1c2a6a')
    p.rect(2, 2, w - 2, h - 2, None, 0, '#24483c', 7)
    return _enamel(p.done(), 5, .42)


@drawn
def ul_mosaic(t, cols=108, rows=27, fg='#1c3a56', bg='#dcdeca', edge=(GREEN, '#c89a3c', '#8a3430'), font='Federo', size=1., k=6, seed=0, arrow=None):
    """name panel laid in small stones: letters, a chequered border and lost pieces. k = texels per stone"""
    r = np.random.default_rng(_seed(t, seed))
    b, ss = 3, 6
    im = Image.new('L', (cols * ss, rows * ss), 0)
    d = ImageDraw.Draw(im)
    wfree = (cols - 2 * b - 4) * ss - (rows * ss * .8 if arrow else 0)
    f = art2d.fit(d, t, font + ('' if font.endswith('.ttf') else '-Regular.ttf'), wfree, (rows - 2 * b - 3) * ss * 1.36 * size)
    bb, m = d.textbbox((0, 0), t, font=f, stroke_width=3), d.textbbox((0, 0), 'H', font=f)
    x0 = b * ss + 2 * ss + (rows * ss * .8 if arrow == 'l' else 0)
    d.text((x0 + (wfree - (bb[2] - bb[0])) / 2 - bb[0], rows * ss / 2 - (m[1] + m[3]) / 2), t, font=f, fill=255, stroke_width=3)
    if arrow:
        c, q, sg = (x0 - rows * ss * .36 if arrow == 'l' else x0 + wfree + rows * ss * .36), rows * ss * .27, -1 if arrow == 'l' else 1
        d.polygon([(c + sg * q * a, rows * ss / 2 + q * e) for a, e in ((-1, -.26), (.1, -.26), (.1, -.85), (1, 0), (.1, .85), (.1, .26), (-1, .26))], fill=255)
    a = np.asarray(im, np.float32).reshape(rows, ss, cols, ss).mean((1, 3)) / 255
    out = Image.new('RGBA', (cols * k, rows * k), '#4c5048')
    o = ImageDraw.Draw(out)
    for j in range(rows):
        for i in range(cols):
            e = min(i, j, cols - 1 - i, rows - 1 - j)
            if e < b:
                c = edge[0] if e != 1 else edge[1 + ((i // 3 + j // 3) % 2)]
            else:
                c = fg if a[j, i] > .46 else bg
            u = r.random()
            if u < .008:
                c = '#5c5a50'                                             # fallen out
            c = shade(c, float(r.uniform(-.17, .10)))
            o.rectangle((i * k + .5, j * k + .5, (i + 1) * k - 1.5, (j + 1) * k - 1.5), fill=c)
    return out


@drawn
def ul_plate(t, bg='#dcd8c0', fg='#22201c', w=200, h=90, round_=False, font='BebasNeue', chips=.35):
    """number plate, or a round refuge number"""
    p = Pen(w, h)
    if round_:
        p.ell(w / 2, h / 2, w / 2 - 2, h / 2 - 2, bg, fg, 5)
    else:
        p.rect(0, 0, w, h, bg)
        p.rect(5, 5, w - 5, h - 5, None, 4, fg, 3)
    p.text(t, font, h * (.72 if not round_ else .62), w / 2, h / 2, fg, w * (.86 if not round_ else .7))
    return _enamel(p.done(), _seed(t), chips)


# ------------------------------------------------------------------------------------------------- written and painted by the Moles
@drawn
def ul_note(lines, bg='#c8a878', fg='#2a2028', w=240, h=150, seed=0, font=None, pic=None):
    """hand-lettered board or piece of cardboard; bg None = straight on the wall"""
    r = random.Random(_seed(lines, seed))
    lines = (lines,) if isinstance(lines, str) else lines
    p = Pen(w, h, bg or (0, 0, 0, 0))
    if bg:
        for y in range(0, h, 4):
            p.line([(0, y + r.uniform(-1, 1)), (w, y + r.uniform(-1, 1))], shade(bg, r.uniform(-.10, .06)), 2)
    k = h / (len(lines) + .35)
    for i, t in enumerate(lines):
        p.text(t, font or 'PermanentMarker', k * .78, w / 2 + r.uniform(-4, 4), k * (i + .68), fg, w * .9, rot=r.uniform(-2.2, 2.2))
    im = p.done()
    if not bg:
        im.putalpha(art2d._rough(im.getchannel('A'), seed, 3, 26, 100))
    elif seed % 2:
        im = _aged(im, seed, .3)
    return im


def _mole(p, x, y, s, flip=1, beam=True, lantern=False, fur='#5a4a44', hat='#e8b83a', shovel=False):
    """the Moles' own sign: a mole on two feet with a lamp on his helmet; x, y = feet, s = height"""
    f = lambda a, b: (x + flip * a * s, y - b * s)
    dk = shade(fur, -.55)
    if beam:
        p.poly([f(.20, .90), f(1.15, 1.16), f(1.20, .52), f(.22, .82)], '#f8e08a')
        p.poly([f(.20, .88), f(.95, 1.02), f(.98, .66), f(.22, .83)], '#fdf4c0')
    if shovel:
        p.line([f(-.30, .02), f(-.40, .86)], '#8a5a34', s * .045)
        p.poly([f(-.45, .80), f(-.33, .84), f(-.34, 1.04), f(-.42, 1.10), f(-.49, 1.0)], '#8a949a')
    for a in (-.12, .13):
        p.ell(*f(a, .02), s * .12, s * .05, '#e08a90', dk, s * .012)
    p.ell(*f(0, .34), s * .27, s * .34, fur, dk, s * .022)
    p.ell(*f(.03, .27), s * .17, s * .23, shade(fur, .32))
    p.poly([f(.02, .82), f(.12, .84), f(.38, .70), f(.36, .62), f(.06, .54), f(-.04, .60)], fur)
    p.ell(*f(-.01, .69), s * .20, s * .19, fur, None)
    p.ell(*f(.37, .665), s * .055, s * .05, '#f08a98', dk, s * .012)
    for b in (-.03, 0, .03):
        p.line([f(.29, .65 + b), f(.20, .64 + b * 3.4)], dk, s * .010)
    p.ell(*f(.10, .735), s * .026, c='#1a1218')
    p.ell(*f(.108, .742), s * .009, c='#ffffff')
    p.pie(*f(-.01, .79), s * .225, s * .19, 180, 360, hat)
    p.poly([f(-.25, .80), f(.30, .80), f(.30, .765), f(-.25, .765)], shade(hat, -.25))
    p.ell(*f(.17, .87), s * .060, c='#fff8d8', o='#6a5a40', w=s * .02)
    for a, b in ((.24, .42), (-.24, .40)):
        p.ell(*f(a, b), s * .075, s * .06, '#e89098', dk, s * .012)
    if lantern:
        q = f(.36, .30)
        p.line([f(.26, .42), (q[0], q[1] - s * .08)], dk, s * .014)
        p.rect(q[0] - s * .05, q[1] - s * .07, q[0] + s * .05, q[1] + s * .08, '#f8d060', 3, dk, s * .014)


@drawn
def ul_mole(words='', w=300, h=300, flip=1, shovel=True, color='#e8b83a', wear=.25):
    """the mark of the Moles for a wall, transparent around it"""
    p = Pen(w, h)
    b = h * (.80 if words else .97)
    _mole(p, w * (.40 if flip > 0 else .60), b, b * .80, flip, shovel=shovel, hat=color)
    if words:
        p.text(words, 'PermanentMarker', h * .19, w * .5, h * .90, color, w * .9)
    im = p.done()
    im.putalpha(art2d._rough(im.getchannel('A'), 7, 5, int(20 + 60 * wear), int(60 + 120 * wear)))
    return im


def _flower(p, x, y, s, c, r):
    p.line([(x, y), (x + r.uniform(-4, 4), y - s * 1.6)], '#2f7a44', s * .14)
    p.ell(x + s * .35, y - s * .6, s * .34, s * .14, '#3f9a54')
    for k in range(6):
        a = k * 1.047
        p.ell(x + s * .42 * math.cos(a), y - s * 1.6 + s * .42 * math.sin(a), s * .30, c=c)
    p.ell(x, y - s * 1.6, s * .26, c='#f8e06a')


def _mu_garden(p, w, h, r):
    p.fade(0, h * .62, '#3a8ac8', '#a8dce8')
    p.rect(0, h * .60, w, h, '#4a9a50')
    x, y, q = w * .27, h * .34, h * .20
    for k in range(18):
        a = k * math.pi / 9
        p.poly([(x + q * 1.12 * math.cos(a - .08), y + q * 1.12 * math.sin(a - .08)), (x + q * (1.75 if k % 2 else 1.5) * math.cos(a), y + q * (1.75 if k % 2 else 1.5) * math.sin(a)), (x + q * 1.12 * math.cos(a + .08), y + q * 1.12 * math.sin(a + .08))], '#f8b838')
    p.ell(x, y, q, c='#fcd850', o='#e8902c', w=4)
    for sd in (-1, 1):
        p.arc(x + sd * q * .36, y - q * .10, q * .15, q * .13, 180, 360, '#a85a20', 4)
        p.ell(x + sd * q * .55, y + q * .22, q * .14, q * .09, '#f0924a')
    p.arc(x, y + q * .08, q * .42, q * .38, 20, 160, '#a85a20', 5)
    for a, b, s in ((.58, .22, 1.), (.84, .13, .8), (.47, .10, .6)):
        for i, j, k in ((-22, 4, 14), (0, -4, 20), (22, 3, 15), (8, 8, 15)):
            p.ell(w * a + i * s, h * b + j * s, k * s, k * s * .8, '#f8fbf4')
    p.poly([(w * .50, h * .60), (w * .66, h * .38), (w * .80, h * .60)], '#5aaa58')
    p.poly([(w * .70, h * .60), (w * .88, h * .44), (w * 1.05, h * .60)], '#4a9a50')
    p.rect(w * .78, h * .38, w * .90, h * .62, '#e8e0c8')
    p.poly([(w * .765, h * .39), (w * .84, h * .25), (w * .915, h * .39)], '#c84a3a')
    p.rect(w * .825, h * .48, w * .857, h * .62, '#6a3a28')
    p.rect(w * .79, h * .43, w * .815, h * .49, '#3a6a8a')
    p.poly([(w * .84, h * .62), (w * .86, h * .62), (w * .70, h), (w * .56, h)], '#e0c890')
    for k in range(15):
        _flower(p, r.uniform(.02, .98) * w, h * r.uniform(.86, 1.02), r.uniform(12, 22), r.choice(['#e84a6a', '#f08ab0', '#f8f4e8', '#e87a2c', '#b86ad0', '#f8d040']), r)
    _mole(p, w * .47, h * .93, h * .36, -1, beam=False, shovel=True)


def _mu_march(p, w, h, r):
    p.fade(0, h, '#141c34', '#2a4a54')
    for k in range(5):
        p.arc(w * .5, h * 1.10, w * (.62 - k * .10), h * (1.02 - k * .17), 180, 360, hexmix('#2a5a5c', '#e8a848', k * .2), 9)
    p.ell(w * .5, h * 1.02, w * .16, h * .24, '#f8d878')
    p.rect(0, h * .84, w, h, '#1a1c2a')
    for k, (a, s, l) in enumerate(((.10, .46, 1), (.27, .53, 0), (.45, .44, 1), (.63, .60, 0), (.83, .50, 1))):
        _mole(p, w * a, h * .93, h * s, 1, beam=not l, lantern=bool(l), shovel=not l and k % 2 == 1, hat=['#e8b83a', '#d85a3a', '#e8b83a', '#5a9ac8', '#e8b83a'][k], fur=['#6a5648', '#4a4048', '#7a6250', '#5a4a44', '#54484a'][k])
    p.text('WE KEEP THE LIGHTS ON', 'PermanentMarker', h * .155, w * .5, h * .13, '#f8d060', w * .92)


def _mu_train(p, w, h, r):
    p.rect(0, 0, w, h, '#e0a848')
    for k in range(20):
        a = k * math.pi / 10 + .1
        p.poly([(w * .5, h * .58), (w * .5 + w * math.cos(a), h * .58 + w * math.sin(a)), (w * .5 + w * math.cos(a + .16), h * .58 + w * math.sin(a + .16))], '#f0c868')
    p.pie(w * .5, h * .98, h * .72, h * .86, 180, 360, '#22303c')
    x, y, s = w * .5, h * .98, h * .80
    p.rect(x - s * .42, y - s, x + s * .42, y - s * .10, '#ecdcb8', s * .12)
    p.rect(x - s * .42, y - s * .48, x + s * .42, y - s * .10, '#9a2c34', s * .04)
    p.rect(x - s * .42, y - s * .51, x + s * .42, y - s * .47, '#e0b040')
    p.rect(x - s * .30, y - s * .84, x + s * .30, y - s * .56, '#28404c', s * .04)
    p.ell(x - s * .06, y - s * .66, s * .085, c='#8a5a40')                              # someone waving
    p.pie(x - s * .06, y - s * .70, s * .10, s * .08, 180, 360, '#1c2438')
    p.line([(x + s * .04, y - s * .59), (x + s * .15, y - s * .72)], '#1c2438', s * .05)
    p.ell(x + s * .165, y - s * .745, s * .035, c='#8a5a40')
    p.rect(x - s * .16, y - s * .97, x + s * .16, y - s * .87, '#1c1828', s * .02)
    p.text('HOME', 'BebasNeue', s * .11, x, y - s * .92, '#f8d860')
    p.text('9', 'AlfaSlabOne', s * .24, x, y - s * .30, '#f8d860')
    for sd in (-1, 1):
        p.ell(x + sd * s * .30, y - s * .28, s * .075, c='#fdf4c8', o='#e0b040', w=4)
        p.line([(x + sd * s * .30, y), (x + sd * s * .52, h)], '#c8b088', 5)
    for k in range(18):
        a = r.uniform(.02, .98)
        if abs(a - .5) > .2:
            _flower(p, a * w, h * r.uniform(.90, 1.03), r.uniform(14, 26), r.choice(['#e84a6a', '#f8f4e8', '#d8582c', '#b86ad0', '#3a7ab8']), r)


MURALS = dict(garden=_mu_garden, march=_mu_march, train=_mu_train)


@drawn
def ul_mural(name='garden', w=700, h=360, wear=.35):
    """big wall painting by the Moles: garden (what the sun looked like), march (we keep the lights on), train (number 9 comes home)"""
    p = Pen(w, h, k=2)
    MURALS[name](p, w, h, random.Random(name))
    im = p.done()
    a = np.asarray(im, np.float32) / 255
    n, f = .66 * _field(w, h, 30, 3) + .34 * _field(w, h, 8, 5), _field(w, h, 60, 4)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    e = np.minimum(np.minimum(xx, w - xx), np.minimum(yy, h - yy)) / 30. + (.7 * _field(w, h, 47, 6) + .4 * _field(w, h, 12, 8) - .62) * 1.7
    al = np.clip(e * 2.6, 0, 1) * np.clip((n + .35 * f - (.18 + .55 * wear)) * 9, 0, 1)
    c = a[..., :3] * (.88 + .2 * f[..., None])
    return Image.fromarray((np.clip(np.dstack([c, al * .95]), 0, 1) * 255).astype(np.uint8))


@drawn
def ul_drawing(i=0):
    """drawing by a child: 0 mole and lamp, 1 the sun, 2 the family, 3 number 9, 4 a cat, 5 a tree under the ground"""
    r = random.Random(i * 5 + 2)
    p = Pen(150, 110, r.choice(['#f0ead8', '#e8e0c4', '#e4e8e0', '#f0e0c0']))
    def scrib(x0, y0, x1, y1, c, n=9, w=2.6):
        p.line([(x0 + (x1 - x0) * (k % 2) + r.uniform(-3, 3), y0 + (y1 - y0) * k / n + r.uniform(-1, 1)) for k in range(n + 1)], c, w)
    def ln(pts, c, w=2.6): p.line([(x + r.uniform(-1.4, 1.4), y + r.uniform(-1.4, 1.4)) for x, y in pts], c, w)
    def ring(x, y, q, c, w=2.6): ln([(x + q * math.cos(k * .42), y + q * math.sin(k * .42)) for k in range(17)], c, w)
    def man(x, y, s, c, hat=None):
        ring(x, y - s * .8, s * .2, '#6a4a3a')
        ln([(x, y - s * .6), (x, y - s * .25), (x - s * .16, y)], c)
        ln([(x, y - s * .25), (x + s * .16, y)], c)
        ln([(x - s * .24, y - s * .42), (x + s * .24, y - s * .48)], c)
        if hat:
            scrib(x - s * .2, y - s * 1.08, x + s * .2, y - s * .94, hat, 5)
    if i % 6 == 0:
        scrib(30, 48, 66, 92, '#7a5a44', 12, 3.4)
        ring(48, 40, 15, '#7a5a44', 3.2)
        scrib(36, 20, 62, 30, '#e0a020', 5, 3.2)
        for k in range(5):
            ln([(66, 28), (128, 10 + k * 13)], '#f0c030', 3)
        ln([(8, 96), (142, 95)], '#5a9a4a', 3)
    elif i % 6 == 1:
        ring(75, 50, 26, '#f0a020', 4)
        scrib(56, 36, 94, 64, '#f8c838', 11, 4)
        for k in range(12):
            a = k * .524
            ln([(75 + 32 * math.cos(a), 50 + 32 * math.sin(a)), (75 + 46 * math.cos(a), 50 + 46 * math.sin(a))], '#f0a020', 3)
        p.text('the SUN  (ask grandpa)', 'PermanentMarker', 13, 75, 101, '#2a3a6a')
    elif i % 6 == 2:
        for k, (x, s, c) in enumerate(((28, 62, '#c83a3a'), (60, 70, '#3a5ab8'), (92, 44, '#3a9a5a'), (116, 34, '#b84ab0'))):
            man(x, 94, s, c, '#e0a020')
        ln([(6, 96), (144, 96)], '#3a3a44', 3)
        p.text('US', 'PermanentMarker', 18, 130, 16, '#c83a3a')
    elif i % 6 == 3:
        p.rect(16, 30, 134, 78, None, 6, '#8a2430', 3)
        scrib(18, 58, 132, 76, '#a83038', 7, 3.4)
        for k in range(4):
            p.rect(24 + k * 28, 38, 44 + k * 28, 54, None, 2, '#2a4a8a', 2.5)
        for x in (36, 60, 94, 118):
            ring(x, 84, 7, '#2a2430', 3)
        p.text('9', 'PermanentMarker', 24, 75, 67, '#f0c030')
        ln([(4, 94), (146, 93)], '#5a5a64', 3)
    elif i % 6 == 4:
        scrib(52, 50, 98, 90, '#e07a2c', 10, 3.6)
        ring(75, 38, 17, '#e07a2c', 3.4)
        ln([(60, 28), (62, 10), (71, 22)], '#e07a2c', 3)
        ln([(90, 28), (88, 10), (79, 22)], '#e07a2c', 3)
        ln([(98, 84), (122, 80), (126, 60)], '#e07a2c', 3.4)
        for sd in (-1, 1):
            p.ell(75 + sd * 6, 36, 2.4, c='#2a2430')
            ln([(75 + sd * 8, 43), (75 + sd * 30, 40)], '#2a2430', 1.5)
        p.text('MR SOOT', 'PermanentMarker', 14, 36, 14, '#2a3a6a')
    else:
        ln([(4, 44), (146, 42)], '#7a5a3a', 4)
        ln([(74, 42), (75, 14)], '#7a5a3a', 5)
        scrib(52, 2, 98, 26, '#4a9a4a', 8, 4)
        for a, b in ((52, 84), (66, 98), (88, 96), (104, 80)):
            ln([(75, 44), ((75 + a) / 2, 62), (a, b)], '#8a6a4a', 2.6)
        man(24, 100, 34, '#3a5ab8', '#e0a020')
        man(130, 100, 28, '#c83a3a', '#e0a020')
    return _aged(p.done(), i, .25)


# ------------------------------------------------------------------------------------------------- cargo, paper work
@drawn
def ul_stencil(lines, color='#22282c', w=300, h=140, wear=.3, box=False, font='StardosStencil-Bold.ttf', tri=False):
    """stencilled words, transparent around them; tri = the Greyline triangle in front"""
    p = Pen(w, h)
    lines = (lines,) if isinstance(lines, str) else lines
    k, a = h / (len(lines) + .1), h * .8 if tri else 0
    for i, t in enumerate(lines):
        p.text(t, font, k * (.98 if i == 0 else .72), a + (w - a) / 2, k * (i + .55), color, (w - a) * .94)
    if tri:
        p.poly([(a * .08, h * .82), (a * .50, h * .16), (a * .92, h * .82)], color)
        p.poly([(a * .34, h * .82), (a * .62, h * .38), (a * .72, h * .53), (a * .55, h * .82)], (0, 0, 0, 0))
    if box:
        p.rect(3, 3, w - 3, h - 3, None, 0, color, 4)
    im = p.done()
    im.putalpha(art2d._rough(im.getchannel('A'), _seed(lines), 3, int(20 + 60 * wear), int(70 + 90 * wear)))
    return im


@drawn
def ul_plan(w=520, h=340):
    """wall map of the Old Quarter with the lots somebody has bought"""
    p, r = Pen(w, h, '#e0d8bc'), random.Random(12)
    p.poly([(0, 268), (140, 250), (300, 292), (520, 262), (520, 340), (0, 340)], '#a8c4c8')
    p.text('HARBOR', 'BebasNeue', 26, 420, 314, '#5a8088')
    x = 16
    while x < w - 40:
        bw, y = r.choice([44, 52, 60]), 44
        while y < 236:
            bh = r.choice([30, 36, 42])
            c = r.choice(['#c8bc98', '#c8bc98', '#d4c8a4', '#bcb08c'])
            if r.random() < .42:
                c = '#c8786a'
            n = r.choice([2, 3])
            for i in range(n):
                p.rect(x + i * bw / n + 1, y, x + (i + 1) * bw / n - 1, y + bh, c if r.random() < .8 else '#d4c8a4')
            if c == '#c8786a':
                p.line([(x + 3, y + 3), (x + bw - 3, y + bh - 3)], '#8a2430', 2)
                p.line([(x + bw - 3, y + 3), (x + 3, y + bh - 3)], '#8a2430', 2)
            y += bh + 9
        x += bw + 11
    p.line([(0, 131), (w, 125)], '#c8302e', 5)
    p.rect(0, 0, w, 34, '#3a4a54')
    p.text('OLD QUARTER.  LOTS TO CLEAR', 'BebasNeue', 30, w / 2, 18, '#e8e4d0', w * .92)
    p.arc(196, 176, 52, 34, 0, 360, '#28406a', 4)
    p.text('KETTLE ST?', 'PermanentMarker', 21, 300, 176, '#28406a')
    return _aged(p.done(), 3, .4)


@drawn
def ul_safety(kind='hats'):
    """posters of the works, 200 x 280: hats, days (since the last accident), quiet"""
    if kind == 'hats':
        p = Pen(200, 280, '#e8b83a')
        p.text('HARD HATS', 'AlfaSlabOne', 34, 100, 32, '#22201c', 184)
        p.pie(100, 176, 62, 74, 180, 360, '#f4f0e0')
        p.rect(28, 172, 172, 186, '#d8d4c0', 5)
        p.rect(92, 100, 108, 172, '#d8d4c0', 4)
        for k in range(3):
            p.poly([(70 + k * 30, 66 + (k % 2) * 10), (84 + k * 30, 62 + (k % 2) * 10), (88 + k * 30, 80 + (k % 2) * 10), (72 + k * 30, 84 + (k % 2) * 10)], '#6a4a3a')
        p.rect(0, 210, 200, 280, '#22201c')
        p.text('BELOW', 'AlfaSlabOne', 44, 100, 246, '#e8b83a', 176)
    elif kind == 'days':
        p = Pen(200, 280, '#e8e4d8')
        p.rect(0, 0, 200, 78, '#2c6a4c')
        p.text('ACCIDENTS', 'BebasNeue', 34, 100, 26, '#f4f0e0', 184)
        p.text('THIS WEEK', 'BebasNeue', 34, 100, 56, '#f4f0e0', 184)
        p.rect(48, 94, 152, 222, '#22201c', 4)
        p.text('7', 'BebasNeue', 150, 100, 158, '#f0c040')
        p.text('GOOD JOB, CARL', 'PermanentMarker', 20, 100, 250, '#8a2430', 180, rot=3)
    else:
        p = Pen(200, 280, '#28406a')
        p.text('QUIET', 'AlfaSlabOne', 52, 100, 46, '#f4ecd0', 180)
        p.ell(100, 150, 50, c='#e0b088')
        p.pie(100, 134, 54, 48, 180, 360, '#3a2420')
        p.line([(70, 146), (86, 150)], '#3a2420', 4)
        p.line([(114, 150), (130, 146)], '#3a2420', 4)
        p.rect(92, 146, 106, 214, '#d89a70', 7)
        p.rect(74, 200, 130, 236, '#d89a70', 12)
        p.text('NIGHT SHIFT ASLEEP', 'BebasNeue', 28, 100, 258, '#f0c040', 186)
    return _aged(p.done(), _seed(kind), .4)


@drawn
def ul_calendar(month='AUGUST', days=31, first=1, done=17, pic='boat'):
    """tear-off calendar with days crossed out, 160 x 240"""
    p = Pen(160, 240, '#f0ead8')
    p.rect(0, 0, 160, 104, '#3a7a88')
    art2d._pic(p.d, pic, 30 * 3, 8 * 3, 130 * 3, 98 * 3, '#f4ecd0', '#e8b83a')
    p.rect(0, 104, 160, 126, '#c8302e')
    p.text(month, 'BebasNeue', 21, 80, 115, '#fdf6e0')
    for n in range(days):
        c, r = (n + first) % 7, (n + first) // 7
        x, y = 17 + c * 21, 138 + r * 17
        p.text(str(n + 1), 'BebasNeue', 14, x, y, '#3a3038')
        if n < done:
            p.line([(x - 7, y - 6), (x + 7, y + 6)], '#c8302e', 1.8)
        if n == done + 3:
            p.ell(x, y, 10, 8, None, '#28406a', 2)
    return _aged(p.done(), 8, .3)


@drawn
def ul_sheet(kind='list', seed=0):
    """one sheet of paper: list, letter, eviction, plan"""
    r = random.Random(_seed(kind, seed))
    p = Pen(90, 120, '#f0ead8' if kind != 'eviction' else '#f4e4c8')
    if kind == 'eviction':
        p.rect(0, 0, 90, 26, '#8a2430')
        p.text('EVICTION', 'BebasNeue', 26, 45, 14, '#f4ecd0', 82)
    elif kind == 'plan':
        p.rect(0, 0, 90, 120, '#3a6a9a')
        for _ in range(7):
            x, y = r.uniform(8, 60), r.uniform(8, 90)
            p.rect(x, y, x + r.uniform(12, 30), y + r.uniform(10, 26), None, 0, '#dce8f0', 1.5)
    if kind != 'plan':
        for y in range(34, 112, 8):
            p.rect(10, y, r.uniform(48, 80), y + 2.4, '#7a7078')
            if kind == 'list':
                p.rect(4, y - 1, 8, y + 3, None, 0, '#7a7078', 1)
    return p.done()


# ------------------------------------------------------------------------------------------------- train
@drawn
def ul_strip(w=620, h=44):
    """route strip over the doors"""
    p = Pen(w, h, '#e8e0c4')
    p.rect(0, 0, w, h, None, 3, '#6e2028', 3)
    p.ell(26, h / 2, 16, c='#c8302e')
    p.text('4', 'AlfaSlabOne', 22, 26, h / 2, '#fdf6e0')
    st_ = ['KESSLER ST', 'MILL CUT', 'FLOODGATE', 'DOCKS', 'FOUNDRY']
    p.rect(62, h * .30 - 3, w - 26, h * .30 + 3, '#c8302e')
    for i, t in enumerate(st_):
        x = 96 + i * (w - 156) / 4
        p.ell(x, h * .30, 7, c='#fdf6e0', o='#241c28', w=3)
        p.text(t, 'BebasNeue', 20, x, h * .73, '#241c28')
    return _aged(p.done(), 4, .4)


@drawn
def ul_roll(t='FOUNDRY', w=260, h=60, bg='#16141c', fg='#f0e4b8'):
    """linen destination blind"""
    p = Pen(w, h, bg)
    p.text(t, 'BebasNeue', h * .95, w / 2, h / 2, fg, w * .88)
    return p.done()


@drawn
def ul_dust(lines, w=240, h=160, color='#b8b09a', amount=.42):
    """dust on a window with words drawn in it by a finger; transparent"""
    a = _field(w, h, 40, _seed(lines)) * .5 + _field(w, h, 7, 2) * .2 + .4
    m = Pen(w, h, (0, 0, 0, 255))
    lines = (lines,) if isinstance(lines, str) else lines
    k = h / (len(lines) + .5)
    for i, t in enumerate(lines):
        m.text(t, 'PermanentMarker', k * .75, w / 2, k * (i + .7), '#ffffff', w * .8, rot=(-1) ** i * 4)
    q = 1 - np.asarray(m.done().convert('L'), np.float32) / 255
    im = Image.new('RGBA', (w, h), color)
    im.putalpha(Image.fromarray((np.clip(a * q * amount, 0, 1) * 255).astype(np.uint8)))
    return im


# ================================================================================================= way in: stairs, tickets, kiosk, tunnel mouth
@drawn
def ul_day(w=300, h=260):
    """the street, seen from the foot of the stairs by somebody who has not been up for a while"""
    p, r = Pen(w, h, k=2), random.Random(6)
    p.fade(0, h, '#eef6f6', '#a8c8dc')
    for x, y, q in ((60, 60, 46), (120, 44, 30), (230, 90, 52), (190, 70, 30)):
        p.ell(x, y, q, q * .5, '#fbfdf8')
    for x0, x1, y, c in ((-10, 78, 86, '#8aa0b4'), (70, 118, 122, '#98aec0'), (214, 320, 70, '#7e94aa')):
        p.rect(x0, y, x1, h, c)
        for i in range(int((x1 - x0) / 17)):
            for j in range(int((h - y) / 26)):
                p.rect(x0 + 6 + i * 17, y + 12 + j * 26, x0 + 14 + i * 17, y + 26 + j * 26, r.choice(['#5e748a', '#6a8096', '#f8e4b0']))
    p.line([(160, h), (160, 74), (168, 62), (186, 60)], '#4a5a6c', 6)                    # street lamp
    p.ell(190, 64, 13, 8, '#5a6a7c')
    p.line([(0, 98), (150, 116), (300, 92)], '#5e7084', 2)
    for k in range(4):
        x, y = 112 + k * 13, 104 + k * 1.6
        p.pie(x, y - 5, 5, 8, 20, 200, '#4a5a6c')
    return p.done()


def scissor(g, x0, x1, z0, z1, d, mat=None, open_=0.):
    """folding lattice gate in metres; open_ 0..1 = pushed aside to the left"""
    m = mat or paint('#26302e', .4, .6, .6)
    x1 = x0 + (x1 - x0) * (1 - open_ * .75)
    n = max(3, round((x1 - x0) / (.26 * (1 - open_ * .7))))
    p = (x1 - x0) / n
    for i in range(n + 1):
        g.box(x0 + i * p - .014, x0 + i * p + .014, d - .015, d + .015, z0, z1, m)
    q = (z1 - z0) / 5
    for i in range(n):
        for j in range(5):
            a, b, c = x0 + i * p, x0 + (i + 1) * p, z0 + j * q
            g.rod((a, d - .022, c), (b, d - .022, c + q), .009, m, 4)
            g.rod((a, d + .022, c + q), (b, d + .022, c), .009, m, 4)
    for c in (z0 + .03, z1 - .03):
        g.box(x0 - .03, x1 + .03, d - .03, d + .03, c - .025, c + .025, m)


def _spandrels(g, xc, hw, zs, rise, d, mat, n=12):
    """fills the corners of a rectangular hole above a round head"""
    for sd in (-1, 1):
        pts = [(xc + sd * hw, zs), (xc + sd * hw, zs + rise), (xc, zs + rise)] + [(xc + sd * hw * math.sin(t), zs + rise * math.cos(t)) for t in (math.pi / 2 * k / n for k in range(1, n))]
        g.poly([(px, d, pz) for px, pz in (pts if sd < 0 else pts[::-1])], mat)


def archway(s, u, w=3.2, y=92, rise=1.1, ring=GREEN, key='bell'):
    """round-headed opening in a Station wall down to the floor: w metres wide, y = line where the round starts. Returns (x, half width, springing, crown) in metres"""
    g, x, d, zs, hw = s.g, X(u), s.d, s.z(y), w / 2
    s.holes.append((x - hw, x + hw, s.base, zs + rise))
    _spandrels(g, x, hw, zs, rise, d, s.tile)
    m = [paint(shade(ring, k), .22, .12, .6) for k in (0., .12, -.12)]
    n = 17
    P = lambda r, t: (x - (hw + r) * math.cos(t), zs + (rise + r) * math.sin(t))
    for k in range(n):
        t0, t1 = math.pi * k / n + .004, math.pi * (k + 1) / n - .004
        g.slab([P(0, t0), P(.24, t0), P(.24, t1), P(0, t1)][::-1], d - .07, d + .12, m[k % 3])
    for sd in (-1, 1):
        a, b = sorted((x + sd * hw, x + sd * (hw + .24)))
        for k in range(8):
            z0 = s.base + (zs - s.base) * k / 8
            g.box(a, b, d - .07, d + .12, z0 + .004, z0 + (zs - s.base) / 8 - .004, m[(k + 1) % 3])
    s.clear.append((u - U(hw) - 7, u + U(hw) + 7)) if s.z(y) + rise > s.zf - .1 else None
    if key:
        relief(g, x, d - .09, zs + rise + .13, key, .25)
    return x, hw, zs, zs + rise


def stairs(K, s, u, w=3.2, y=92, n=12, gate=.0, power=260, sign='TO STREET', lamps=True, rubbish=1.):
    """stairs up to the street behind an arch in the Station wall s (d about 1, base 0): brass rails, a locked lattice gate on the landing, cold daylight and leaves. gate = 0 shut .. 1 open"""
    r, g = R(), G('stairs')
    x, hw, zs, zt = archway(s, u, w, y)
    d0, ri, ru = s.d + .28, .17, .285
    T, E = stone('#8b958e', .6, .9, speck=.3), stone('#b4bcae', .5, .8)
    for i in range(n):
        g.box(x - hw - .1, x + hw + .1, d0 + i * ru, d0 + (i + 1) * ru + .02, 0, (i + 1) * ri, T, top=T)
        g.box(x - hw - .1, x + hw + .1, d0 + i * ru - .012, d0 + i * ru + .05, (i + 1) * ri - .012, (i + 1) * ri + .006, E)
    zl, dl = n * ri, d0 + n * ru
    g.box(x - hw - .1, x + hw + .1, dl, dl + 1.6, 0, zl, T)
    tile = glaze(s.c2, ((zl + 1.0, 99., '#c8d0c0'), (zl + .9, zl + 1.0, OCHRE)), age=.8, z0=zl)
    gw = hw - .34                                                             # half width of the gate
    g.holes(x - hw - .1, x + hw + .1, zl, zl + 3.2, [(x - gw, x + gw, zl, zl + 2.15)], dl + 1.0, dl + 1.2, tile)
    g.box(x - gw - .08, x + gw + .08, dl + .96, dl + 1.02, zl + 2.15, zl + 2.27, paint('#26302e', .4, .5, .6))
    scissor(g, x - gw, x + gw, zl + .02, zl + 2.12, dl + 1.05, open_=gate)
    if gate < .2:                                                             # chain and lock
        g.wire((x - .34, dl + .98, zl + 1.40), (x + .34, dl + .98, zl + 1.40), .16, .022, steel(), 8)
        g.box(x - .07, x + .07, dl + .93, dl + 1.0, zl + 1.10, zl + 1.24, gold())
    B = brass()
    for k in (-1, 0, 1):
        q = x + k * (hw - .14)
        a, b = (d0 - .05, 0.), (dl + .1, zl)
        for t in (0., .34, .67, 1.):
            g.rod((q, a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), (q, a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + .86), .020, iron(), 6)
        g.tube([(q, a[0] - .22, .72), (q, a[0] - .05, .86), (q, b[0], zl + .86), (q, b[0] + .3, zl + .86)], .028, B, 8)
    if rubbish:
        L = [flat(c, .8) for c in ('#b8742c', '#8a5a2a', '#c89a40', '#6a5a30')]
        for _ in range(int(46 * rubbish)):
            i = min(n - 1, int(abs(r.gauss(0, .5)) * n))
            g.rbox(x + r.uniform(-hw, hw), d0 + (n - 1 - i) * ru + r.uniform(.05, .25), (n - i) * ri + .008, r.uniform(.05, .10), r.uniform(.05, .10), .006, r.uniform(0, 3), r.choice(L))
        for _ in range(3):
            i = r.randrange(n)
            g.rbox(x + r.uniform(-hw + .3, hw - .3), d0 + i * ru + .15, (i + 1) * ri + .012, .30, .20, .006, r.uniform(-.6, .6), flat('#d4d0c0', .9))
    g.build()
    geo.card(ul_day(), x, zl + 1.25, gw * 2 + 1.2, 2.9, dl + 2.6, glow=1.5, name='day noink')
    if gate < .2:
        geo.card(ul_enamel('CLOSED', '#8a2a2c', w=200, h=90, chips=.6), x + .02, zl + .88, .80, .36, dl + .96, .3, rot=.05, name='closed solid sharp')
    o = _lamp('AREA', (x, dl + .7, zl + 2.3), power, '#c4e0ff', gw * 1.7, size_y=.8)
    geo.aim(o, (x, d0 - 1.2, 0))
    _lamp('SPOT', (x, dl - .3, zl + 2.0), power * .8, '#c4e0ff', .5, (math.radians(-52), 0, 0), spot=60)
    if sign:
        s.enamel(u, SY(zt + .62, s.d), sign, 1.9, .42, arrow='u')
    if lamps:
        for k in (-1, 1):
            globe(K, s, u + k * U(hw + .52), SY(zs + .2, s.d))
    K.add_life('shaft', x=round(u, 1), y=round(SY(zl + 2, dl)), w=round(U(gw) * 1.5), h=96, angle=8, color='#cfe4ff', energy=.12)
    K.add_ambient('dust_motes', u, SY(1.4, d0), w=round(U(hw) * 2), h=70, rate=3)
    K.glow(u, SY(zl + 1.1, dl + 1), 46, '#cfe4ff', .16)


def globe(K, s, u, y=100, color='#bfe8c0', power=34, r=.16):
    """glass globe on a bronze arm, the lamp of the stations; s = the wall it is fixed to (d is taken from it)"""
    g, x, z, d = G('globe'), X(u), Z(y, s.d), s.d
    B = paint('#6a5a34', .4, .5, .6)
    g.lathe([(.11, 0), (.10, -.03), (.05, -.05)], x, d, z - .12, B, 12, 'y')
    g.tube([(x, d - .02, z - .12), (x, d - .22, z - .20), (x, d - .34, z - .12)], .022, B, 7)
    g.lathe([(.04, -.12), (.09, -.08), (.075, -.02)], x, d - .34, z, B, 12)
    g.ball(x, d - .34, z + r * .8, r, emit(color, 3.2, 1.55), 16)
    g.lathe([(.05, 0), (.03, .05), (0, .09)], x, d - .34, z + r * 1.72, B, 10)
    g.build()
    if power:
        _lamp('POINT', (x, d - .5, z + .12), power, color, .16)
    K.glow(u, y - 4, 24, color, .13)


def ticket(K, s, u, w=2.7, label='TICKETS', price='15c', note=('BACK IN', '5 MINUTES'), lit=True, power=60, who=None):
    """oak ticket window in a Station wall (d about 1, base 0): brass grille, marble shelf, a lit booth behind, price board and a note that has hung there for years"""
    g, x, d, r = s.g, X(u), s.d, R()
    W, D_, B = wood('#6a3c24', .55, .35, .6), wood('#4e2a1c', .55, .4, .7), brass()
    z0, z1, hw, a = 1.08, 2.02, .52, w / 2
    s.holes.append((x - a + .1, x + a - .1, s.base, 2.5))
    s.clear.append((u - U(a) - 3, u + U(a) + 3)) if 3.2 > s.zf else None
    g.holes(x - a, x + a, 0, 2.62, [(x - hw, x + hw, z0, z1 + .30)], d - .12, d + .02, W)
    _spandrels(g, x, hw, z1, .30, d - .12, W)
    for sd in (-1, 1):                                                       # panels and pilasters
        q = x + sd * (hw + (a - hw) / 2)
        for c0, c1 in ((.30, .92), (1.10, 2.28)):
            g.box(q - .26, q + .26, d - .145, d - .12, c0, c1, D_)
            g.box(q - .21, q + .21, d - .155, d - .145, c0 + .06, c1 - .06, W)
        g.box(x + sd * a - .09, x + sd * a + .09, d - .19, d, 0, 2.62, D_)
        g.lathe([(.05, 0), (.09, .05), (.06, .12), (0, .20)], x + sd * a, d - .10, 3.13, B, 10)
    g.box(x - hw, x + hw, d - .145, d - .12, .30, .92, D_)
    g.box(x - a - .12, x + a + .12, d - .26, d, 2.58, 2.70, D_)
    g.box(x - a - .06, x + a + .06, d - .20, d, 2.70, 3.08, W)                # as high as the letters on it
    g.box(x - a - .09, x + a + .09, d - .23, d, 3.08, 3.13, D_)
    g.box(x - a, x + a, d - .16, d - .11, 0, .16, D_)
    g.box(x - hw - .22, x + hw + .22, d - .44, d - .1, z0 - .07, z0, marble('#c8c4b4', scale=1.6, rough=.2))
    g.lathe([(.10, -.02), (.13, .004), (.11, .008)], x, d - .30, z0, B, 14)
    for k in range(9):                                                        # grille
        q = x - hw + .06 + k * (2 * hw - .12) / 8
        g.rod((q, d - .10, z0 + .20), (q, d - .10, z1 + .27 * math.sqrt(max(0., 1 - ((q - x) / hw) ** 2))), .011, B, 6)
    for c in (z0 + .20, z0 + .52, z1):
        g.rod((x - hw, d - .10, c), (x + hw, d - .10, c), .013, B, 6)
    g.ring(x, 0, z0 + .74, .10, .125, d - .125, d - .09, B, 18)
    b1 = d + 1.5
    g.box(x - 1.3, x + 1.3, b1, b1 + .1, 0, 3, roomwall('#8a7a58', '#ffc070', .5 if lit else .02, .8, 2.4))   # the booth
    g.box(x - 1.3, x + 1.3, d, b1, .0, .02, flat('#3a2c24'))
    for k in range(3):
        g.box(x - 1.0, x + 1.0, b1 - .24, b1, 1.32 + k * .30, 1.35 + k * .30, D_)
        q = x - .95
        while q < x + .9:
            h, t = r.uniform(.10, .2), r.uniform(.05, .13)
            g.box(q, q + t, b1 - .2, b1 - .05, 1.35 + k * .30, 1.35 + k * .30 + h, flat(r.choice(['#a83a34', '#d8b060', '#3a5a6a', '#c8c0a8', '#6a7a4a']), .7))
            q += t + r.uniform(.01, .16)
    g.lathe([(.05, 0), (.05, .05), (.10, .05), (.10, .11), (.05, .11), (.05, .15), (.10, .15), (.10, .2), (0, .2)], x - .26, d + .24, z0 + .02, flat('#c8a068', .6), 12)     # rolls of tickets
    if lit:
        g.lathe([(.03, .14), (.05, .12), (.17, 0), (.16, 0)], x + .16, d + .75, 2.02, paint('#2c6a4c', .25, .1, .3), 14)
        g.ball(x + .16, d + .75, 2.03, .05, emit('#ffd890', 9, 3.2), 8)
        _lamp('POINT', (x + .16, d + .6, 1.86), power, '#ffc070', .08)
        o = _lamp('AREA', (x, d - 1.0, 3.2), power, '#ffd8a0', 1.2, size_y=.3)
        geo.aim(o, (x, d, 1.5))
        K.glow(u, SY(1.6, d), 36, '#ffc070', .15)
    if who:
        geo.person(who, x + .1, d + .7, 0., flip=r.random() < .5)
    t = geo.text(label, x, 2.89, .17, gold(), 'Limelight-Regular.ttf', d - .21, .012, .002, width=w * .62, name='ticket sharp')
    bpy.context.view_layer.update()
    hs = [(t.matrix_world @ Vector(c)).z for c in t.bound_box]                # a font's middle is not the middle of its capitals
    t.scale.y *= min(1., .29 / (max(hs) - min(hs)))
    bpy.context.view_layer.update()
    hs = [(t.matrix_world @ Vector(c)).z for c in t.bound_box]
    t.location.z += 2.89 - (max(hs) + min(hs)) / 2
    if price:
        s_ = -1 if r.random() < .5 else 1
        geo.card(ul_enamel((price, 'EACH WAY'), '#8a2a2c', w=150, h=130, chips=.35), x + s_ * (hw + (a - hw) / 2), 1.86, .44, .38, d - .165, .3, name='price solid sharp')
    if note:
        geo.card(ul_note(note, '#e0d8b8', '#2a3a5a', w=150, h=110), x + .16, z0 + .36, .40, .29, d - .118, rot=-.07, name='note solid sharp')


def kiosk(K, u, y=217, w=2.7, name='NEWS', c='#2f5f50', open_=.0, lit=False, power=50, line='LINE 4 TO CLOSE'):
    """news kiosk with a curved roof, its shutter down for years: faded magazines, the last headline still in its frame. open_ 0..1 lifts the shutter"""
    x, f, r = X(u), D(y), R()
    g, m, dk, hw, dp = G('kiosk'), paint(c, .4, .6, .7, under='#b89a68'), paint(shade(c, -.35), .4, .6, .7), w / 2, 1.05
    g.box(x - hw, x + hw, f, f + dp, 0, .95, m)
    for k in range(4):
        a = x - hw + .08 + k * (w - .16) / 4
        g.box(a + .05, a + (w - .16) / 4 - .05, f - .02, f, .20, .82, dk)
        g.box(a + .10, a + (w - .16) / 4 - .10, f - .03, f - .02, .26, .76, m)
    g.box(x - hw - .04, x + hw + .04, f - .03, f + dp, 0, .12, dk)
    g.box(x - hw - .10, x + hw + .10, f - .20, f + .3, .95, 1.0, wood('#8a6040', .6, .4, .7))
    for sd in (-1, 1):
        g.box(x + sd * hw - .06, x + sd * hw + .06, f - .01, f + .10, 1.0, 2.25, m)
        g.box(x + sd * hw - .06, x + sd * hw + .06, f + dp - .1, f + dp, 1.0, 2.25, m)
    zt, zb = 2.18, 1.0 + 1.18 * open_                                          # shutter
    n = max(1, int((zt - zb) / .075))
    for k in range(n):
        c0 = zb + (zt - zb) * k / n
        g.prism([(f + .05, c0), (f + .02, c0 + .01), (f + .015, c0 + (zt - zb) / n * .7), (f + .05, c0 + (zt - zb) / n)][::-1], x - hw + .06, x + hw - .06, paint('#7a8a80', .5, .6, .9))
    if open_ > .1:
        g.box(x - hw + .06, x + hw - .06, f + dp - .06, f + dp, 1.0, 2.2, roomwall('#6a5a44', '#ffc070', .5 if lit else .02, 1.0, 2.2))
    g.box(x - hw - .08, x + hw + .08, f - .08, f + dp + .05, 2.22, 2.50, dk)
    g.box(x - hw - .03, x + hw + .03, f - .10, f - .08, 2.26, 2.46, m)
    pts = [(f - .24 + (dp + .4) * k / 9, 2.50 + .46 * math.sin(math.pi * (k + .6) / 10.2)) for k in range(10)]
    g.prism(([(pts[0][0], 2.46)] + pts + [(pts[-1][0], 2.46)])[::-1], x - hw - .16, x + hw + .16, paint(shade(c, .04), .5, .7, .95))
    for k in range(9):                                                        # seams of the tin roof
        a = x - hw - .13 + (w + .26) * k / 8
        g.tube([(a, p + (-.012 if q < 5 else 0), z + .012) for q, (p, z) in enumerate(pts)], .018, dk, 5)
    for sd in (-1, 1):
        g.lathe([(.05, 0), (.07, .05), (.03, .10), (.045, .14), (0, .24)], x + sd * (hw + .02), f + .3, 2.94, dk, 8)
    for k in range(5):                                                        # the last delivery, still tied up
        g.box(x - hw - .30 + .012 * (k % 2), x - hw + .06 + .012 * (k % 2), f - .06, f + .20, .05 * k, .05 * k + .047, flat('#c8c0a4' if k % 2 else '#b4ac92', .9))
    g.box(x - hw - .14, x - hw - .12, f - .064, f + .2, 0, .256, flat('#6a5a40'))
    g.build()
    geo.text(name, x, 2.365, .24, gold(), 'Limelight-Regular.ttf', f - .12, .012, .002, name='kiosk sharp')
    a = x - hw + .34
    names = r.sample(['MOTOR', 'STARS', 'HOME', 'RADIO', 'SPORT', 'CRIME', 'KNITS', 'BOATS'], 6)
    for i, t in enumerate(names):                                             # covers in a wire rack on the counter
        geo.card(art2d.cover(r.randrange(12), t), a - .06 + i * (w - .56) / 5, 1.21, .32, .41, f - .10 - .012 * (i % 2), rot=r.uniform(-.06, .06), tint='#d0ccb8', name='cover solid sharp')
    geo.card(ul_note((line, 'LAST ISSUE'), '#e8e0c8', '#1c1a22', w=220, h=130, font='BebasNeue'), x + .42, 1.83, 1.0, .58, f - .03, rot=.02, name='headline solid sharp')
    q = G('kiosk rack')
    for c0 in (1.02, 1.22):
        q.rod((x - hw + .1, f - .14, c0), (x + hw - .1, f - .14, c0), .007, steel(), 5)
    q.build()
    if lit:
        _lamp('AREA', (x, f + .5, 2.15), power, '#ffc070', w * .7, size_y=.4)
        K.glow(u, SY(1.6, f), 34, '#ffc070', .14)


def booth(K, u, y=217, post=True, power=34, c='#6a3c24'):
    """wooden telephone booth. The line is dead, so the Moles use it as their post office: pigeon-holes, letters, a lamp"""
    x, f, r = X(u), D(y), R()
    g, W, dk, hw = G('booth'), wood(c, .55, .35, .6), wood(shade(c, -.3), .5, .4, .7), .50
    g.box(x - hw, x + hw, f + .92, f + .98, 0, 2.2, roomwall('#7a5a3a', '#ffc070', .55, .3, 2.1))
    g.box(x - hw, x + hw, f, f + .95, 0, .10, dk)
    for sd in (-1, 1):
        g.box(x + sd * hw - .06, x + sd * hw + .06, f - .02, f + .95, 0, 2.2, W)
    g.box(x - hw - .10, x + hw + .10, f - .08, f + 1.0, 2.16, 2.48, dk)
    g.box(x - hw - .14, x + hw + .14, f - .12, f + 1.04, 2.48, 2.56, W)
    g.box(x - hw + .02, x + hw - .02, f - .10, f - .08, 2.22, 2.42, flat('#1c2a28', .3))
    g.box(x - hw - .02, x - hw + .10, f - .42, f, .06, 2.12, W)                 # folded door
    if post:
        for i in range(4):
            for j in range(6):
                a, c0 = x - .36 + i * .18, .98 + j * .17
                g.box(a, a + .175, f + .62, f + .66, c0, c0 + .015, dk)
                g.box(a - .006, a + .006, f + .62, f + .90, c0, c0 + .17, dk)
                if r.random() < .75:
                    for k in range(r.randint(1, 3)):
                        n0 = len(g.v)
                        g.box(a + .03 + k * .04, a + .045 + k * .04, f + .60, f + .82, c0 + .02, c0 + r.uniform(.09, .14), flat(r.choice(['#f0e8d0', '#e0c8a0', '#c8d8e0', '#e8b8b0']), .8))
                        _tilt(g, n0, a + .04 + k * .04, c0 + .02, r.uniform(-.25, .1))
        g.box(x - .40, x + .40, f + .30, f + .66, .92, .96, W)
        g.box(x - .20, x + .10, f + .36, f + .56, .96, 1.03, flat('#e8dcc0', .8))
        g.box(x + .14, x + .34, f + .34, f + .56, .96, 1.10, flat('#8a3a30', .6))
    else:
        g.box(x - .16, x + .16, f + .80, f + .92, 1.15, 1.72, flat('#16181c', .25, .6))
        g.lathe([(.09, 0), (.09, -.02), (.05, -.03)], x, f + .80, 1.54, steel(), 12, 'y')
        g.wire((x - .13, f + .78, 1.4), (x + .05, f + .7, .95), .12, .008, steel(), 8)
    g.ball(x, f + .5, 2.06, .06, emit('#ffd890', 8, 2.8), 8)
    g.build()
    geo.text('TELEPHONE', x, 2.32, .105, emit('#e8c070', 1.2, 1.3), 'BebasNeue-Regular.ttf', f - .105, .002, 0, name='phone sharp', width=.78)
    if post:
        geo.card(ul_note(('& POST OFFICE',), '#c8a878', '#22304c', w=240, h=60), x + .02, 2.02, .82, .21, f - .05, rot=.04, name='note solid sharp')
        geo.card(ul_note(('LETTERS GO UP', 'ON FRIDAY'), '#e8dcc0', '#8a2430', w=200, h=110), x + .16, .52, .42, .23, f + .02, rot=-.05, name='note solid sharp') if False else None
    if power:
        _lamp('POINT', (x, f + .35, 1.95), power, '#ffc070', .07)
        _lamp('AREA', (x, f - .4, 1.7), power * .5, '#ffc070', .6, (math.radians(75), 0, 0), .5)
    K.glow(u, SY(1.4, f), 28, '#ffc070', .13)


def turnstiles(g, u, y=217, n=3, step=1.0, c='#7a2c30'):
    """row of iron turnstiles with oak tops, u = middle of the row"""
    f, m, I, W = D(y), paint(c, .35, .5, .6, under='#c8b48a'), steel(), wood('#7a5030', .55, .35, .5)
    for i in range(n):
        x = X(u) + (i - (n - 1) / 2) * step
        g.box(x - .14, x + .14, f, f + .9, 0, .92, m)
        g.box(x - .10, x + .10, f - .012, f, .12, .80, paint(shade(c, -.3), .4, .5, .7))
        g.box(x - .17, x + .17, f - .04, f + .94, .92, .98, W)
        g.box(x - .045, x + .045, f - .03, f - .01, .66, .72, brass())
        g.lathe([(.08, 0), (.08, .10), (0, .12)], x, f + .45, .98, I, 10)
        for k in range(4):
            a = .5 + k * math.pi / 2
            g.rod((x + .06 * math.cos(a), f + .45 + .06 * math.sin(a), 1.03), (x + .46 * math.cos(a), f + .45 + .46 * math.sin(a), .90), .022, I, 6)
            g.ball(x + .46 * math.cos(a), f + .45 + .46 * math.sin(a), .90, .034, brass(), 6)


def signal(K, name, u, y=112, show='red', d=.2, foot=None, blink=False, mark=None):
    """tunnel signal with two hooded lamps on a post (foot = line it stands on) or on the wall; show: red, green, off. mark = number plate below"""
    x, z = X(u), Z(y, d)
    g, m = G('signal ' + name), paint('#22282a', .45, .5, .7)
    g.box(x - .17, x + .17, d - .06, d + .12, z - .40, z + .40, m)
    if foot is not None:
        g.rod((x, d + .06, Z(foot, d)), (x, d + .06, z - .3), .045, m, 8)
        g.box(x - .16, x + .16, d - .1, d + .22, Z(foot, d), Z(foot, d) + .06, m)
    o = []
    for k, (key, c) in enumerate((('red', '#ff3a28'), ('green', '#38e888'))):
        zz = z + .19 - k * .38
        g.lathe([(.135, -.06), (.125, -.06), (.118, .0)], x, d - .06, zz, m, 14, 'y')
        g.tube([(x + math.cos(a) * .135, d - .17, zz + math.sin(a) * .135) for a in _frange(.1, 3.04, .3)], .010, m, 5)
        g.sheet(lambda a, t: (x + math.cos(.05 + a * 3.04) * .135, d - .06 - t * .20, zz + math.sin(.05 + a * 3.04) * .135), 8, 1, m)
        if key == show:
            with grab() as o:
                q = G('lens')
                q.ball(x, d - .07, zz, .105, emit(c, 9, 2.6), 14, ry=.05)
                q.build()
                _lamp('POINT', (x, d - .4, zz), 30, c, .1)
                _lamp('SPOT', (x, d - .3, zz), 60, c, .1, (math.radians(-50), 0, 0), spot=90)
            K.glow(u, SY(zz, d), 26, c, .16, **(dict(link=name) if blink else {}))
        else:
            g.ball(x, d - .07, zz, .105, flat(shade(c, -.72), .15, .6), 12, ry=.05)
    g.build()
    if mark:
        geo.card(ul_plate(str(mark), w=90, h=90), x, z - .62, .30, .30, d - .05, .3, name='mark solid sharp')
    if blink and o:
        K.flicker(name, (u - 34, u + 34, y - 26, min(y + 90, 300)), o, 'blink', period=2.6, duty=.6)


def panel(path, pts, rough=.6, glow=0., name='panel sharp flat'):
    """picture on any four points in metres (lower left, lower right, upper right, upper left): signs on slanting walls"""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in pts], [], [(0, 1, 2, 3)])
    geo._uv(me, False)
    me.materials.append(picture(path, rough, glow))
    return geo.link(bpy.data.objects.new(name, me))


def portal(K, s, u0, u1, side=1, mark='2', lamp=True, show='red', c='#6a726a', words=('DIG DEEP',)):
    """tunnel mouth at the end of a station. The Station s must end at u0; from there the end wall comes forward to u1 (side 1 = right end of the room, -1 = left end,
    then u1 < u0). The track runs into the dark through a horseshoe arch, with a far lamp and a signal (show) beside it"""
    d0, d1 = s.d + .02, -.9
    a, b = X(u0), X(u1)
    L = math.hypot(b - a, d1 - d0)
    ex, ed = (b - a) / L, (d1 - d0) / L                                        # unit vector along the end wall
    P = lambda t, z, o=0.: (a + ex * t + side * ed * o, d0 + ed * t - side * ex * o, z)
    g, T = G('portal'), stone(c, .7, .95, blocks=(.9, .45), speck=.35)
    zb, zs, tc, hw, rise = s.base, 2.55, L * .47, 1.72, 1.72                      # opening: centre and half width along the wall
    top = lambda t: Z(-70, d0 + ed * t)
    f = lambda pts, m, o=0.: g.poly([P(t, z, o) for t, z in (pts if side > 0 else pts[::-1])], m)
    E = L + 6
    f([(-.2, zb), (tc - hw, zb), (tc - hw, top(tc - hw)), (-.2, top(-.2))], T)
    f([(tc + hw, zb), (E, zb), (E, top(E)), (tc + hw, top(tc + hw))], T)
    n = 18
    q = [(tc - hw * math.cos(math.pi * k / n), zs + rise * math.sin(math.pi * k / n)) for k in range(n + 1)]
    for (t0, z0), (t1, z1) in zip(q, q[1:]):
        f([(t0, z0), (t1, z1), (t1, top(t1)), (t0, top(t0))], T)
    m = [stone(shade('#a4ae9e', k), .6, .85) for k in (0., .14, -.12)]             # ring of the arch, standing proud
    q = lambda r, t: (tc - (hw + r) * math.cos(t), zs + (rise + r) * math.sin(t))
    for k in range(15):
        t0, t1 = math.pi * k / 15 + .006, math.pi * (k + 1) / 15 - .006
        r1 = .54 if k == 7 else .40
        f([q(0, t0), q(0, t1), q(r1, t1), q(r1, t0)], m[k % 3], .10)
    for sd in (-1, 1):
        for k in range(8):
            z0, z1 = zb + (zs - zb) * k / 8 + .008, zb + (zs - zb) * (k + 1) / 8 - .008
            t0, t1 = sorted((tc + sd * hw, tc + sd * (hw + (.40 if k % 2 else .54))))
            f([(t0, z0), (t1, z0), (t1, z1), (t0, z1)], m[k % 3], .10)
    if s.vault:
        s.shell.skin(g, *sorted((a, b + side * 3)), s.tile)
    sh = Shell(4.72, 2.45, 1.85, 1.85, zb)                                        # behind it: the running tunnel, darker with every ring
    xs = sorted((a + ex * (tc - hw + .35), a + side * 11))
    sh.skin(g, *xs, lining('concrete', '#3e4642', sh.sh, zb, .9, wet=.5), 10, wall=True)
    for k in range(9):
        sh.rib(g, a + ex * (tc - hw + .75) + side * k * 1.05, .16, .10, paint(shade('#4e5852', -.07 * k), .7, .6, .9), n=10)
    for y_, r_ in ((128, .030), (133, .022), (138, .030)):
        sh.pipe(g, y_, .16, r_, rubber(), *xs, 6)
    if lamp:
        x = a + ex * (tc + .5)
        g.box(x - .07, x + .07, 4.56, 4.70, 2.56, 2.74, iron())
        g.ball(x, 4.50, 2.65, .08, emit('#ffb050', 8, 3.), 10)
        _lamp('POINT', (x, 4.1, 2.6), 26, '#ffa040', .08)
        K.glow(U(x), SY(2.65, 4.5), 22, '#ffb050', .13)
    g.build()
    if words:                                                                 # what somebody has painted beside the arch
        w = min(1.9, L - tc - hw - .7)
        if w > .7:
            h = w * .42 * len(words)
            t0, z0 = tc + hw + .62, 1.05
            pts = [P(t, z, .02) for t, z in ((t0, z0), (t0 + w, z0), (t0 + w, z0 + h), (t0, z0 + h))]
            panel(ul_note(words, None, '#e8b83a', w=240, h=int(100 * len(words))), pts if side > 0 else [pts[1], pts[0], pts[3], pts[2]], name='graffiti flat noink')
    if show:
        x, y_, _ = P(tc - hw - .60, 0, .2)
        signal(K, 'signal_' + str(mark), U(x), SY(2.35, y_ - .2), show, y_ - .25, mark=mark)


def grating(K, s, u, y=4, w=2.4, h=1.0, power=420, fall=(0, 268), ivy=True, color='#d4ecff'):
    """pavement grating in the vault of a Station: daylight falls through it onto the platform, and something green has found the way down. fall = (shift in x, line) where the light lands"""
    sh, x, r = s.shell, X(u), R()
    a, b = sh.ang(y + U(h) * .42), sh.ang(y - U(h) * .42)
    g, m = G('grating'), paint('#2c3432', .5, .6, .7)
    P = lambda t, q: (x + q, *sh.p(a + (b - a) * t, .06))
    e = emit(color, 3., 1.7)
    g.poly([P(0, -w / 2), P(0, w / 2), P(1, w / 2), P(1, -w / 2)], e)
    F = lambda t, q, o: (x + q, *sh.p(a + (b - a) * t, o))
    for k in range(int(w / .16) + 1):
        q = -w / 2 + k * .16
        g.tube([F(0, q, .11), F(1, q, .11)], .022, m, 5)
    for t in (0., .33, .66, 1.):
        g.tube([F(t, -w / 2 - .06, .11), F(t, w / 2 + .06, .11)], .036 if t in (0., 1.) else .022, m, 6)
    for q in (-w / 2 - .06, w / 2 + .06):
        g.tube([F(-.04, q, .11), F(1.04, q, .11)], .036, m, 6)
    g.build()
    if ivy:
        g, L, V = G('ivy noink'), leaf('#4a8a48', '#7ab050'), flat('#4a5a34', .8)
        for _ in range(7):
            q, l = r.uniform(-w / 2, w / 2), r.uniform(.5, 1.7)
            p0 = F(r.uniform(0, .5), q, .14)
            pts = [(p0[0] + .06 * math.sin(k * 1.3 + q * 9), p0[1] - .04, p0[2] - l * k / 6) for k in range(7)]
            g.tube(pts, .010, V, 4)
            for px, py, pz in pts[1:]:
                g.leaves(px, py, pz - .08, .11, .18, L, 5, .075)
        g.build()
    p0 = F(.5, 0, .3)
    x1, d1 = X(u + fall[0]), D(fall[1])
    o = _lamp('SPOT', (p0[0], p0[1] - .2, p0[2]), power, color, .5, spot=46)
    geo.aim(o, (x1, d1, 0))
    _lamp('POINT', (p0[0], p0[1] - .5, p0[2] - .2), power * .10, color, .3)
    K.add_life('shaft', x=round(u, 1), y=round(y + 8), w=round(U(w)), h=round(fall[1] - y - 12), angle=round(math.degrees(math.atan2(-fall[0], fall[1] - y)), 1), color=color, energy=.13)
    K.add_ambient('dust_motes', u + fall[0] * .5, (y + fall[1]) / 2, w=round(U(w) * 1.3), h=round((fall[1] - y) * .8), rate=4)
    K.glow(u + fall[0], fall[1], 60, color, .12)


def sheet_entrance(K):
    """the way in: stairs to the street, ticket hall, and the platform's end with the tunnel mouth"""
    dark(K)
    s = Station(-20, 446, ribs=(150, 298, 436), d=1.2, base=0., c='#c9d2be')
    stairs(K, s, 74)
    ticket(K, s, 224)
    s.ad(372, 104, 'first', torn=1)
    s.done()
    q = Station(446, 508, d=4.3)
    q.plaque(484, 92, 'anchor')
    q.done()
    portal(K, q, 508, 650)
    platform(K, -60, 446, edge=1.2, pit=False)
    platform(K, 446, 700)
    kiosk(K, 340)
    booth(K, 412)
    tube(K, 't1', 180, 62)
    tube(K, 't2', 330, 62, 'flicker')
    grating(K, q, 480, 8, 2.0)
    g = G('things')
    turnstiles(g, 176, 218)
    g.build()
    person('towna', X(120), D(262))
    show(K)


# ================================================================================================= the Moles at home
@cached
def patchwork(c=('#a8433c', '#d8a850', '#3f6a78', '#c8b890', '#6a7a4a', '#8a4a6a'), size=.30, grime=.5):
    """cloth sewn together from squares of old blankets, curtains and flags"""
    s = Sh('patchwork')
    uv = s.uv()
    r, j = s.bricks(uv, size, size * 1.25, .008, .37, .3)
    col = lin(c[0])
    for i, q in enumerate(c[1:], 1):
        col = s.mix(s.gt(r, i / len(c)), col, lin(q))
    u = s.xyz(uv)
    st_ = s.gt(s.ma('SINE', s.mul(s.add(u[0], s.mul(r, 9.)), 90.)), .4)              # some squares are striped
    col = s.mix(s.mul(s.mul(st_, s.gt(s.fract(s.mul(r, 7.)), .55)), .45), col, lin('#e8dcc0'))
    col = s.mix(s.mul(j, .75), col, lin('#2a2028'))
    col = s.times(col, s.mix(s.noise(uv, 3.5, 4), (.62,) * 3, (1.25,) * 3))
    return s.pbr(s.grime(col, grime), .95, normal=s.bump(s.inv(j), .5, .012), spec=.1)


def vessel(g, x, d, z, kind='tin', c='#8a949a', s=1.):
    """one small thing for shelf, stove or floor; kind: tin, jar, bottle, mug, pot, pan, bucket, kettle, bowl, can (watering can), lamp, books, clock, radio. x, d, z = middle of its foot in metres"""
    L = lambda pr, m, n=12: g.lathe([(r_ * s, h * s) for r_, h in pr], x, d, z, m, n)
    E = lambda q=c: paint(q, .28, .35, .45, under='#2a2c30')
    if kind == 'tin':
        L([(.05, 0), (.052, .005), (.052, .13), (.047, .13), (0, .125)], paint(c, .35, .4, .5, under='#a8a8a0'))
    elif kind == 'jar':
        L([(.05, 0), (.055, .01), (.055, .11), (.04, .13)], flat(c, .15, .6))
        L([(.045, .13), (.045, .155), (0, .16)], flat('#c8b070', .4))
    elif kind == 'bottle':
        L([(.036, 0), (.038, .15), (.014, .20), (.014, .26), (0, .26)], flat(c, .12, .7), 9)
    elif kind == 'mug':
        L([(.036, 0), (.042, .01), (.042, .09), (.036, .09), (.034, .02)], E())
        g.tube([(x + s * (.042 + .028 * math.sin(a)), d, z + s * (.048 + .028 * math.cos(a))) for a in _frange(0, 3.14, .5)], .007 * s, E(), 5)
    elif kind == 'bowl':
        L([(.03, 0), (.05, .01), (.09, .055), (.083, .055), (.04, .015)], E())
    elif kind == 'pot':
        L([(.15, 0), (.17, .015), (.175, .22), (.183, .225), (.165, .225), (.16, .05)], E(), 18)
        L([(0, .20), (.165, .20)], flat('#8a4a28', .4), 16)
        for k in (-1, 1):
            g.tube([(x + k * s * .175, d - .03 * s, z + .17 * s), (x + k * s * .215, d, z + .175 * s), (x + k * s * .175, d + .03 * s, z + .17 * s)], .010 * s, iron(), 5)
    elif kind == 'pan':
        L([(.10, 0), (.12, .01), (.135, .06), (.128, .06), (.11, .018), (0, .015)], metal('#34343a', .4, .1, .5), 16)
        g.rod((x + .13 * s, d, z + .05 * s), (x + .36 * s, d, z + .075 * s), .011 * s, iron(), 5)
    elif kind == 'bucket':
        L([(.11, 0), (.12, .01), (.155, .28), (.163, .285), (.145, .28), (.11, .04)], metal('#8a949a', .4, .3, .5), 16)
        g.tube([(x + s * .155 * math.cos(a), d - .06 * s, z + s * (.27 - .13 * math.sin(a))) for a in _frange(0, 3.14, .4)], .007 * s, iron(), 5)
    elif kind == 'kettle':
        L([(.11, 0), (.135, .02), (.13, .10), (.08, .17), (.045, .185), (.05, .195), (.02, .21), (.025, .23), (0, .24)], E(), 16)
        g.tube([(x - s * .12, d, z + .08 * s), (x - s * .19, d, z + .13 * s), (x - s * .23, d, z + .19 * s)], [.030 * s, .022 * s, .016 * s], E(), 7)
        g.tube([(x + s * .10 * math.cos(a), d, z + s * (.16 + .14 * math.sin(a))) for a in _frange(0, 3.14, .4)], .011 * s, iron(), 6)
    elif kind == 'can':
        L([(.11, 0), (.12, .01), (.105, .22), (.09, .22), (.10, .03)], E(), 14)
        g.tube([(x - s * .10, d, z + .05 * s), (x - s * .26, d, z + .24 * s)], [.022 * s, .012 * s], E(), 6)
        g.lathe([(.012 * s, 0), (.04 * s, -.02 * s), (0, -.022 * s)], x - .27 * s, d, z + .25 * s, E(), 8, 'y')
        g.tube([(x + s * .10, d, z + .06 * s), (x + s * .19, d, z + .15 * s), (x + s * .06, d, z + .28 * s), (x - s * .06, d, z + .22 * s)], .010 * s, E(), 5)
    elif kind == 'lamp':
        L([(.07, 0), (.075, .015), (.02, .03), (.018, .20)], gold(.05), 12)
        L([(.05, .34), (.12, .20), (.115, .20), (.045, .335)], emit(c, 1.6, 1.4), 14)
    elif kind == 'books':
        r, q = R(), x - .15 * s
        while q < x + .15 * s:
            t, h = r.uniform(.022, .045) * s, r.uniform(.16, .24) * s
            g.box(q, q + t - .003, d - .08 * s, d + .07 * s, z, z + h, flat(r.choice(['#8a3a34', '#3a5a6a', '#c8a860', '#5a6a4a', '#d8d0b8', '#6a4a6a']), .8))
            q += t
    elif kind == 'clock':
        L([(.05, 0), (.05, .01)], E())
        g.lathe([(.07 * s, .03 * s), (.075 * s, -.02 * s), (.065 * s, -.03 * s)], x, d, z + .085 * s, E(), 14, 'y')
        g.lathe([(0, -.026 * s), (.065 * s, -.026 * s)], x, d, z + .085 * s, flat('#f0e8d0', .3), 14, 'y')
        g.box(x - .004, x + .004, d - .034 * s, d - .028 * s, z + .085 * s, z + .135 * s, flat('#1c1c22'))
        for k in (-1, 1):
            g.ball(x + k * .04 * s, d, z + .165 * s, .022 * s, E(), 7)
    elif kind == 'radio':
        g.slab([(x - .22 * s, z), (x + .22 * s, z), (x + .22 * s, z + .20 * s), (x + .15 * s, z + .29 * s), (x - .15 * s, z + .29 * s), (x - .22 * s, z + .20 * s)], d - .09 * s, d + .09 * s, wood('#7a4426', .55, .3, .4))
        g.box(x - .17 * s, x + .04 * s, d - .094 * s, d - .09 * s, z + .05 * s, z + .22 * s, cloth('#c8a868', '#a88848', .012))
        g.box(x + .06 * s, x + .19 * s, d - .096 * s, d - .09 * s, z + .13 * s, z + .20 * s, emit('#ffd070', 1.6, 1.9))
        for k in (0, 1):
            g.lathe([(.022 * s, 0), (.02 * s, -.02 * s), (0, -.022 * s)], x + (.09 + .07 * k) * s, d - .09 * s, z + .075 * s, flat('#e8dcc0', .3), 9, 'y')


SHELF = (('tin', '#c84a3a'), ('tin', '#d8c080'), ('tin', '#3a6a8a'), ('jar', '#b8602c'), ('jar', '#8a9a3a'), ('jar', '#c89a40'), ('bottle', '#2f6a48'), ('bottle', '#7a4a2a'), ('mug', '#e8e4d8'), ('mug', '#3a6a9a'), ('bowl', '#e0dccc'), ('books', ''), ('clock', '#a83a34'))


def shelf(g, x0, x1, z, d, things=SHELF, depth=.24, gap=.05, mat=None, brackets=True):
    """board on brackets, set with whatever a household has; all in metres, d = depth of its back edge"""
    r = R()
    g.box(x0, x1, d - depth, d, z - .03, z, mat or wood('#8a6440', .6, .6, .7))
    if brackets:
        for x in (x0 + .12, x1 - .12):
            g.prism([(d, z - .03), (d - depth * .8, z - .03), (d, z - .22)][::-1], x - .015, x + .015, iron())
    x = x0 + .09
    while x < x1 - .06:
        k, c = r.choice(things)
        w = dict(books=.34, bowl=.18, clock=.16, pot=.38, pan=.3, kettle=.36, lamp=.26, radio=.48, bottle=.08).get(k, .115)
        if x + w > x1 - .02:
            break
        vessel(g, x + w / 2, d - depth * .5 + r.uniform(-.02, .02), z, k, c or '#8a949a', r.uniform(.9, 1.08))
        x += w + r.uniform(.01, gap * 2)


# ------------------------------------------------------------------------------------------------- huts, tents, beds
DOORS = ('#7a8a5a', '#a85a3c', '#4a6a7a', '#c8b48a', '#8a3a3a', '#5a7a6a', '#b88a4a', '#6a5a7a')


def _olddoor(g, x0, x1, f, h, c, r, glass=False, number=None, tilt=0.):
    """a door that once hung somewhere else, now part of a wall"""
    m, dk, w, n0 = grubby(c), grubby(shade(c, -.22)), x1 - x0, len(g.v)
    g.box(x0, x1, f, f + .05, 0, h, m)
    rows = r.choice([((.10, .42), (.50, .92)), ((.08, .30), (.36, .60), (.66, .93)), ((.08, .52), (.60, .93))])
    cols = r.choice([1, 2, 2])
    for i, (a, b) in enumerate(rows):
        for k in range(cols):
            p0, p1 = x0 + w * (.12 + k * .78 / cols + (.03 if k else 0)), x0 + w * (.12 + (k + 1) * .78 / cols - (.03 if k < cols - 1 else 0))
            if glass and i == len(rows) - 1:
                g.box(p0, p1, f - .004, f, a * h, b * h, emit('#ffce86', .9, 1.15))
                g.box((p0 + p1) / 2 - .012, (p0 + p1) / 2 + .012, f - .016, f - .004, a * h, b * h, m)
            else:
                g.box(p0, p1, f - .008, f, a * h, b * h, dk)
                g.box(p0 + .035, p1 - .035, f - .018, f - .008, a * h + .035, b * h - .035, m)
    g.ball(x0 + w * (.08 if r.random() < .5 else .92), f - .03, h * .47, .032, gold(.08), 8)
    if number:
        geo.text(str(number), (x0 + x1) / 2, h * .95, .10, gold(), 'BebasNeue-Regular.ttf', f - .012, .004, .001, name='number sharp')
    if tilt:
        _tilt(g, n0, (x0 + x1) / 2, 0, tilt)


def _elbow(g, x, d, z, wall, m):
    """end of a stove pipe: into the wall at depth `wall`, with a collar round the hole"""
    g.tube([(x, d, z), (x, wall + .1, z)], .075, m, 10)
    g.lathe([(.17, 0), (.17, -.03), (.09, -.035)], x, wall, z, m, 14, 'y')


def hut(K, u, y=217, w=4.3, h=2.25, depth=1.7, parts=None, cloth_='#a8433c', ad='fizz', number='2 1/2', seed=None, lit=True, power=60, top=('tyre', 'plants', 'case'), chimney=None, wall=None, name=None):
    """home of a Mole family: a wall of old doors, an advertising board, tin and a curtain, with a lit room behind it. u = middle, y = front foot (217 or less).
    parts from left to right: door, glass (door with a lit pane), gap (curtain, open), ad, sheet, window; top = things on the roof; chimney = (u, y) where the stove pipe goes into the wall at depth `wall`; seed = another hut"""
    r = R() if seed is None else random.Random(seed)
    x, f, g = X(u), D(y), G('hut')
    parts = parts or r.choice([('door', 'gap', 'ad', 'glass'), ('ad', 'glass', 'gap', 'sheet'), ('sheet', 'gap', 'door', 'window'), ('glass', 'gap', 'window', 'door')])
    W = dict(door=.86, glass=.86, gap=1.05, ad=1.30, sheet=.95, window=1.25)
    k, x0, cols = w / sum(W[p] for p in parts), x - w / 2, r.sample(DOORS, len(DOORS))
    P = metal('#6a7476', .5, .5, .7)
    a, gap = x0, None
    for i, p in enumerate(parts):
        b = a + W[p] * k
        if p in ('door', 'glass'):
            _olddoor(g, a + .015, b - .015, f + r.uniform(0, .05), h * r.uniform(.90, 1.0), cols[i], r, p == 'glass', number if number and (p == 'glass' or 'glass' not in parts) and not g.__dict__.setdefault('no', 0) else None, r.uniform(-.012, .012))
            g.no = 1
        elif p == 'ad':
            g.box(a + .01, b - .01, f + .03, f + .07, 0, h * .97, wood('#8a7050', .6, .8, .8, along='z'))
            q = min(b - a - .10, (h - .35) / 1.417)
            flip = r.random() < .4                                             # nobody minds that it stands on its head
            geo.card(ul_ad(ad, 1, r.randrange(3)), (a + b) / 2, h * .53, q, q * 1.417, f + .015, rot=math.pi if flip else r.uniform(-.02, .02), name='board sharp')
        elif p == 'sheet':
            g.box(a, b, f + .02, f + .05, 0, h * .95, corrugated(r.choice(['#7a8a88', '#8a7a5a', '#6a7a6a']), .11, .8, .8))
        elif p == 'window':
            g.box(a, b, f + .02, f + .06, 0, .82, wood('#7a6a50', .6, .8, .9))
            g.box(a, b, f + .02, f + .06, 1.72, h * .97, wood('#7a6a50', .6, .8, .9))
            fr = grubby('#c8c4b0')
            for q in (a + .03, (a + b) / 2, b - .03):
                g.box(q - .03, q + .03, f - .01, f + .06, .80, 1.74, fr)
            for q in (.80, 1.27, 1.72):
                g.box(a, b, f - .01, f + .06, q - .03, q + .03, fr)
            curtain(g, a + .06, a + (b - a) * .34, .85, 1.70, f + .12, cloth('#e0c890', '#a85a4a', .05), 5, .02)
            curtain(g, b - (b - a) * .34, b - .06, .85, 1.70, f + .12, cloth('#e0c890', '#a85a4a', .05), 5, .02)
            pottery(g, (a + b) / 2, f - .04, .84, .07, r.choice(['flowers', 'fern', 'bush']))
            g.box(a - .02, b + .02, f - .14, f + .02, .78, .82, fr)
        else:
            gap = (a, b)
            m = cloth(cloth_, r.choice(['#e0c890', None, '#d8d0b8']), .07)
            curtain(g, a + .02, a + (b - a) * .36, .04, h - .18, f + .02, m, 6, .04)
            g.sheet(lambda s_, t: (b - .02 - (1 - s_) * (b - a) * (.10 + .22 * abs(t - .42) ** .8), f + .02 + .03 * math.sin(s_ * 16), .05 + t * (h - .23)), 12, 8, m)
            g.rod((a - .03, f + .02, h - .15), (b + .03, f + .02, h - .15), .016, gold(.05), 6)
        a = b
    for q in (x0 - .03, x0 + w + .03):
        g.rod((q, f + .03, 0), (q, f + .03, h + .12), .028, P, 7)
    g.box(x0 - .1, x0 + w + .1, f - .02, f + .06, h - .06, h + .05, wood('#7a5a3c', .5, .7, .8))
    zb, tin = h + .42, corrugated(r.choice(['#6a7a74', '#7a6a58', '#5a6a72']), .13, .75, .9)              # roof slopes towards the viewer
    n0 = len(g.v)
    g.poly([(x0 - .22, f - .28, h + .02), (x0 + w + .22, f - .28, h + .02), (x0 + w + .22, f + depth, zb), (x0 - .22, f + depth, zb)], tin)
    g.poly([(x0 - .22, f - .28, h - .01), (x0 + w + .22, f - .28, h - .01), (x0 + w + .22, f - .28, h + .02), (x0 - .22, f - .28, h + .02)], tin)
    on = lambda q, e: h + .02 + (zb - h - .02) * (e + .28) / (depth + .28)      # height of the roof at depth f + e
    for i, t in enumerate(top or ()):
        q, e = x0 + (w - (.45 if chimney else 0)) * (i + .5 + r.uniform(-.2, .2)) / len(top), r.uniform(.25, .7)
        z = on(q, e)
        if t == 'tyre':
            g.tube([(q + .24 * math.cos(v), f + e + .24 * math.sin(v), z + .09) for v in _frange(0, 6.6, .42)], .085, rubber(), 8)
        elif t == 'plants':
            g.box(q - .42, q + .42, f + e - .12, f + e + .12, z, z + .2, wood('#8a6a40', .6, .7, .7))
            g.leaves(q - .2, f + e, z + .2, .22, .34, leaf(), 26, .09)
            g.leaves(q + .2, f + e, z + .2, .20, .24, leaf('#6a9a3a', '#a8c050'), 22, .08)
        elif t == 'case':
            for j in range(2):
                c = r.choice(['#8a4a30', '#3a5a5a', '#a88a50'])
                g.box(q - .36 + .05 * j, q + .30 + .04 * j, f + e - .18, f + e + .16, z + .24 * j, z + .24 * j + .22, grubby(c))
                g.box(q - .06, q + .04, f + e - .20, f + e - .18, z + .24 * j + .12, z + .24 * j + .17, gold(.05))
        elif t == 'crate':
            g.box(q - .3, q + .3, f + e - .2, f + e + .2, z, z + .36, wood('#9a7a4c', .6, .7, .7))
        elif t == 'stool':
            g.box(q - .2, q + .2, f + e - .2, f + e + .2, z + .4, z + .44, wood('#a8743c', .6, .6, .6))
            for s0 in (-1, 1):
                for s1 in (-1, 1):
                    g.rod((q + s0 * .16, f + e + s1 * .16, z), (q + s0 * .14, f + e + s1 * .14, z + .4), .018, wood('#a8743c', .6, .6, .6), 5)
        elif t == 'cat':
            st.cat(g, U(q), f + e, z, '#2a2430', r.random() < .5, True)
    if chimney:
        q, e = x0 + w - .22, .75
        P_, cx, cy, z = metal('#4a4a4c', .5, .4, .7), X(chimney[0]), f + e, Z(chimney[1], f + e)
        g.tube([(q, cy, on(q, e) - .1), (q, cy, z - .28), (q + (.24 if cx > q else -.24), cy, z), (cx, cy, z)], .075, P_, 9)
        g.lathe([(.14, 0), (.13, .03), (.075, .05)], q, cy, on(q, e), metal('#5a5a5c', .5, .4, .7), 10)
        _elbow(g, cx, cy, z, f + depth + .3 if wall is None else wall, P_)
    if gap:                                                                    # the room behind the curtain
        a, b = gap
        e = f + depth - .25
        g.quad(a - .5, b + .5, 0, h + .3, e, roomwall('#a87a4c', '#ffbe6c', 1.0 if lit else .03, .5, 2.1))
        g.box(a - .5, b + .5, f + .1, e, -.01, .012, cloth('#7a3a34', '#c8a060', .09))
        q = a + (b - a) * .55
        g.box(q - .5, q + .5, e - .75, e - .02, .30, .44, wood('#6a4a30'))                # a bed with its blanket
        g.box(q - .46, q + .48, e - .78, e - .04, .44, .56, patchwork(size=.16))
        g.box(q + .16, q + .46, e - .6, e - .1, .56, .66, cloth('#e8e0d0'))
        geo.card(ul_drawing(r.randrange(6)), a + (b - a) * .46, 1.42, .34, .25, e - .02, rot=r.uniform(-.1, .1), name='drawing')
        g.ball(q, f + .7, h - .42, .055, emit('#ffcf80', 9, 3.2), 8)
        g.rod((q, f + .7, h - .36), (q, f + .7, h), .006, rubber(), 4)
        if lit:
            _lamp('POINT', (q, f + .55, h - .55), power, '#ffb866', .07)
            _lamp('AREA', ((a + b) / 2, f - .1, 1.3), power * .5, '#ffb866', .8, (math.radians(75), 0, math.pi), 1.4)      # what falls out on the platform
    g.build()
    if lit:
        K.glow(U((gap[0] + gap[1]) / 2) if gap else u, SY(1.1, f), 40, '#ffb866', .18)
    if name:
        geo.card(ul_note(name, '#a87a4a', '#f4e8cc', w=260, h=100), x, h - .16, 1.0, .38, f - .10, rot=r.uniform(-.04, .04), name='name solid sharp')


def tent(K, u, y=217, w=2.5, h=1.75, depth=2.0, cloth_=None, lit=True, power=40, open_=.5, flag=True):
    """ridge tent sewn from old blankets, its mouth towards the viewer, a lantern inside; open_ = how far the flaps stand apart"""
    x, f, r, g = X(u), D(y), R(), G('tent')
    m = cloth_ or patchwork()
    b, zt = f + depth, h
    for sd in (-1, 1):                                                          # sides sag a little between ridge and pegs
        g.sheet(lambda s_, t: (x + sd * (w / 2 * t + .02), f + depth * s_, zt * (1 - t) - .13 * math.sin(math.pi * t) * (.6 + .4 * math.sin(math.pi * s_)) - .05 * math.sin(math.pi * s_) * (1 - t)), 6, 8, m)
        o = w / 2 * open_ * .62
        g.poly([(x + sd * .02, f - .01, zt - .02), (x + sd * w / 2, f - .01, .0), (x + sd * o, f - .03, .0)][::sd], m)       # front flaps
        g.poly([(x + sd * .02, f - .01, zt - .04), (x + sd * o, f - .03, .0), (x + sd * (o + .22), f - .16, .12), (x + sd * (o * .5 + .10), f - .12, zt * .55)][::sd], cloth('#d8c8a0'))
        g.rod((x + sd * .02, f - .03, 0), (x, f - .03, zt + .12), .022, wood('#8a6a44'), 6) if sd > 0 else None
        for e in (.1, depth * .5, depth - .1):
            g.rod((x + sd * w / 2, f + e, .02), (x + sd * (w / 2 + .28), f + e, 0), .007, flat('#d8d0b0'), 4)
    g.box(x - w / 2, x + w / 2, f + .05, b, 0, .015, cloth('#5a4a50', '#8a6a58', .1))
    g.poly([(x - w / 2, b, 0), (x + w / 2, b, 0), (x, b, zt)], roomwall('#a8784a', '#ffb866', .9 if lit else .02, .1, 1.5))
    g.sheet(lambda s_, t: (x - .28 + s_ * .62, f + .5 + t * 1.2, .06 + .20 * math.sin(math.pi * min(1, s_ * 1.02)) ** .7), 8, 4, cloth('#3f5f78', '#c8b890', .08))    # bed roll
    g.ball(x + .04, f + .42, .15, .14, cloth('#d8d0b8'), 10, rz=.08)
    vessel(g, x - .42, f + .3, .02, 'mug', '#c84a3a')
    if flag:
        g.poly([(x, f - .03, zt + .12), (x + .30, f - .05, zt + .03), (x, f - .03, zt - .02)], cloth('#c84a3a'))
    g.build()
    if lit:
        lantern(K, U(x + .30), z=.02, d=f + .55, power=power)


def bunks(g, u, y=216, w=1.95, levels=3, depth=.85, sleeper=1, bear=True):
    """bunk beds welded from scaffolding, blankets of all colours; sleeper = which bed has somebody under the blanket (None = nobody)"""
    x, f, r, P = X(u), D(y), R(), metal('#7a8486', .45, .4, .6)
    top = .42 + (levels - 1) * .78
    for a in (-1, 1):
        for d in (f, f + depth):
            g.rod((x + a * w / 2, d, 0), (x + a * w / 2, d, top + .42), .026, P, 7)
        for k in range(levels * 2 + 1):
            g.rod((x + a * w / 2, f, .2 + k * .36), (x + a * w / 2, f + depth, .2 + k * .36), .016, P, 5)
    for i, c in enumerate(r.sample([('#a8433c', None), ('#4a6a7a', '#c8b890'), ('#d8a850', None), ('#6a7a4a', '#d8c898'), ('#8a4a6a', None), (None, None)], levels)):
        z = .42 + i * .78
        m = patchwork(size=.2) if c[0] is None else cloth(*c, .1)
        g.box(x - w / 2, x + w / 2, f - .02, f + depth, z - .09, z - .03, P)
        g.box(x - w / 2 + .02, x + w / 2 - .02, f, f + depth, z - .03, z + .08, cloth('#c8c0a8', '#8a92a0', .05))
        q, sl = r.choice([-1, 1]), i == sleeper
        bump = (lambda s_: .16 + .05 * math.sin(s_ * 9)) if sl else (lambda s_: .035 + .02 * math.sin(s_ * 11 + i))
        e = x - q * (w / 2 - .02)
        g.sheet(lambda s_, t: (e + q * s_ * w * .72, f - .04 + t * (depth - .02), z + .085 + bump(s_) * math.sin(math.pi * min(1., .12 + t * .8)) ** .6 * min(1, (1 - s_) * 9 + .4)), 12, 6, m)
        n = 9
        g.sheet(lambda s_, t: (e + q * s_ * w * .72, f - .042 - .012 * math.sin(s_ * 30), z + .10 - t * (.24 + .05 * math.sin(s_ * 7 + i))), 14, 2, m)
        g.ball(x + q * (w / 2 - .22), f + depth * .5, z + .14, .19, cloth('#e0d8c4'), 10, rz=.075, ry=.26)
        if sl:
            g.ball(x + q * (w / 2 - .24), f + depth * .42, z + .24, .105, flat('#8a5a40', .7), 10)
            g.ball(x + q * (w / 2 - .22), f + depth * .42, z + .29, .108, cloth('#c84a3a', '#e8dcc0', .03), 10, rz=.08)
        elif bear and i == levels - 1:
            bx, F = x + q * (w / 2 - .55), cloth('#a8743c')
            g.ball(bx, f + .22, z + .20, .085, F, 9)
            g.ball(bx, f + .20, z + .33, .070, F, 9)
            for s_ in (-1, 1):
                g.ball(bx + s_ * .055, f + .21, z + .39, .026, F, 6)
                g.ball(bx + s_ * .075, f + .13, z + .13, .036, F, 6)
                g.ball(bx + s_ * .024, f + .135, z + .345, .009, flat('#1c1a20', .2), 5)
    for k in range(int(top / .3)):                                                # ladder
        g.rod((x + w / 2 - .42, f - .05, .3 + k * .3), (x + w / 2 - .12, f - .05, .3 + k * .3), .014, P, 5)
    for a in (.42, .12):
        g.rod((x + w / 2 - a, f - .05, 0), (x + w / 2 - a, f - .05, top + .3), .016, P, 5)


# ------------------------------------------------------------------------------------------------- fire, food, water
def stove(K, name, u, y=217, pipe=None, wall=None, power=70, kettle_=True, c='#4a4442', steam=True):
    """oil drum turned into a stove: glowing door, soup or kettle on top, wood beside it. pipe = [(u, y), ...] screen points of the chimney, from the stove up to the hole in the wall (depth `wall`)"""
    x, f, r = X(u), D(y), R()
    g, m, I = G('stove'), metal(c, .55, .5, .6, .5), iron()
    d = f + .32
    for a in (-1, 1):
        for b in (-1, 1):
            g.rod((x + a * .20, d + b * .18, 0), (x + a * .17, d + b * .16, .16), .024, I, 6)
    g.lathe([(.27, .14), (.30, .16), (.30, .42), (.312, .43), (.312, .45), (.30, .46), (.30, .74), (.312, .75), (.312, .77), (.30, .78), (.30, .96), (.315, .98), (.30, 1.0), (0, 1.0)], x, d, 0, m, 24)
    hot = emit('#ff7a28', 6, 2.0)
    g.box(x - .17, x + .17, d - .325, d - .26, .30, .58, I)
    g.box(x - .13, x + .13, d - .332, d - .32, .335, .545, hot)
    for k in range(4):
        g.box(x - .13 + k * .075, x - .13 + k * .075 + .028, d - .342, d - .33, .33, .55, I)
    for k in range(3):
        g.box(x - .13 + k * .10, x - .07 + k * .10, d - .318, d - .29, .21, .235, hot)
    q = G('embers')
    pts = pipe or [(u + 9, 150), (u + 9, 96)]
    path = [(x + .12, d + .12, .98)] + [(X(a), d + .12, Z(b, d + .12)) for a, b in pts]
    P = metal('#5a5856', .5, .5, .7)
    g.tube(path, .070, P, 10)
    for a, b in zip(path, path[1:]):
        L = math.dist(a, b)
        for k in range(1, max(2, int(L / .75))):                                 # joints
            t = k / max(2, int(L / .75))
            p0, p1 = [[a[i] + (b[i] - a[i]) * (t + s_ * .025 / L) for i in range(3)] for s_ in (-1, 1)]
            g.tube([p0, p1], .080, P, 10)
    if wall is not None:
        _elbow(g, *path[-1], wall, P)
    if kettle_:
        vessel(g, x - .09, d - .08, 1.0, 'kettle', '#3a6a8a', 1.05)
    else:
        vessel(g, x - .05, d - .06, 1.0, 'pot', '#c8c4b0', 1.0)
    for k in range(7):                                                           # firewood: sleepers and a chair
        a = x + .46 + (k % 3) * .10 + (.05 if k > 2 else 0)
        g.box(a, a + .085, f + .1, f + .5, .02 + (k // 3) * .09, .10 + (k // 3) * .09, wood(r.choice(['#8a6a44', '#6a4a34', '#a88a5a']), .6, .8, .5, along='y'))
    g.build()
    if power:
        o = _lamp('SPOT', (x, d - .36, .52), power, '#ff8a38', .12, (math.radians(52), 0, math.pi), spot=140)
        geo.aim(o, (x, d - 2.4, 0))
        _lamp('POINT', (x, d - .55, .50), power * .35, '#ff8a38', .08)
    K.glow(u, SY(.45, f), 38, '#ff8a38', .2, flicker='flame')
    if steam:
        K.add_ambient('steam', u - 7, SY(1.28, d), rate=2)


def bath(K, u, y=217, w=1.7, c='#d8dcd0', curtain_='#4a7a8a', sign=('BATH DAY', 'WEDNESDAY'), steam=True):
    """claw-foot bath behind half a curtain, with duck, brush and a board across it"""
    x, f, r = X(u), D(y), R()
    g, m = G('bath'), paint(c, .22, .35, .6, under='#5a3a30')
    d = f + .42
    prof = [(.55, .16), (.74, .19), (.90, .32), (.97, .50), (1.02, .60), (1.06, .61), (1.06, .64), (1.00, .635), (.92, .50)]
    n = 24
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        for k in range(n):
            a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            e = lambda q, t, z: (x + q * w / 2 * math.cos(t), d + q * .39 * math.sin(t), z + (.10 * max(0, math.cos(t)) ** 3 if z > .45 else 0))
            g.poly([e(r0, a, z0), e(r0, b, z0), e(r1, b, z1), e(r1, a, z1)], m, True)
    g.lathe([(0, .54), (.86 * w / 2, .54)], x, d, 0, m, 8) if False else g.poly([(x + .93 * w / 2 * math.cos(2 * math.pi * k / 20), d + .36 * math.sin(2 * math.pi * k / 20), .53) for k in range(20)], flat('#8ab8b8', .06, .7))
    B = gold(.08)
    for a in (-1, 1):
        for b in (-1, 1):
            g.tube([(x + a * .52, d + b * .20, .26), (x + a * .62, d + b * .28, .14), (x + a * .60, d + b * .28, .03), (x + a * .66, d + b * .32, .02)], [.05, .045, .03, .035], B, 7)
    g.box(x - .30, x + .02, d - .46, d + .46, .645, .67, wood('#a8784a', .6, .5, .5))       # board with soap, brush, duck
    g.box(x - .26, x - .14, d - .30, d - .22, .67, .70, flat('#e8a0a8', .4))
    Y = flat('#f0c030', .35, .5)
    g.ball(x - .10, d - .28, .72, .05, Y, 10, rz=.038)
    g.ball(x - .065, d - .29, .775, .030, Y, 9)
    g.ball(x - .035, d - .295, .77, .012, flat('#e8702c'), 6)
    for a, b in ((.32, .1), (.42, -.05), (.24, -.1), (.5, .08), (.36, -.14)):                 # foam
        g.ball(x + a, d + b, .56, r.uniform(.05, .10), flat('#f0f4f0', .5), 8, rz=.045)
    g.tube([(x + w / 2 - .02, d + .30, 0), (x + w / 2 - .02, d + .30, .98), (x + w / 2 - .20, d + .22, .98), (x + w / 2 - .22, d + .20, .90)], .022, B, 7)
    g.lathe([(.035, 0), (.05, .02), (0, .05)], x + w / 2 - .02, d + .30, .98, flat('#c84a3a', .3), 8)
    if curtain_:
        g.tube([(x - w / 2 - .2, d + .5, 0), (x - w / 2 - .2, d + .5, 2.05), (x + w / 2 + .2, d + .5, 2.05), (x + w / 2 + .2, d + .5, 0)], .020, metal('#8a9294', .4, .3, .5), 7)
        curtain(g, x - w / 2 - .18, x - w / 2 + .62, .12, 2.02, d + .5, cloth(curtain_, '#c8d4cc', .06), 8, .04)
    g.build()
    if sign:
        geo.card(ul_note(sign, '#d8c8a0', '#28406a', w=220, h=130), x + .34, 1.62, .78, .46, d + .46, rot=.03, name='note solid sharp')
    if steam:
        K.add_ambient('steam', u + 6, SY(.72, d), rate=2)


def kitchen(K, name, u, y=217, w=3.6, sign=('SOUP AT SIX', 'BRING A SPOON'), back=True, power=55, wall=None):
    """communal kitchen: counter made of doors and crates, a soup pot that steams, a gas ring, hanging pots, plates and mugs, everybody's name on a mug. wall = depth of the wall behind (for shelf and rail; None = own frame)"""
    x, f, r = X(u), D(y), R()
    g, W, x0 = G('kitchen'), wood('#8a6440', .6, .6, .7), x - w / 2
    dp, zc = .62, .88
    q, i = x0, 0
    while q < x0 + w - .1:                                                       # what the counter stands on
        b = min(q + r.uniform(.62, .84), x0 + w)
        if b > x0 + w - .3:
            b = x0 + w
        k = r.choice(['crate', 'cloth', 'cupboard', 'crate'])
        if k == 'cloth':
            curtain(g, q + .02, b - .02, .06, zc - .06, f + .04, cloth(r.choice(['#c84a3a', '#d8a850', '#4a7a6a']), '#e8dcc0', .06), 7, .02)
        elif k == 'cupboard':
            g.box(q + .01, b - .01, f + .02, f + dp, .06, zc - .05, grubby(r.choice(DOORS)))
            g.box(q + .06, b - .06, f + .005, f + .02, .14, zc - .14, grubby(r.choice(DOORS)))
            g.ball(b - .11, f - .005, .5, .02, gold(.08), 6)
        else:
            for j in range(2):
                z = .04 + j * .39
                g.box(q + .02, b - .02, f + .30, f + dp, z, z + .37, flat('#241c1c'))
                for c0 in (z, z + .34):
                    g.box(q + .02, b - .02, f + .02, f + dp, c0, c0 + .03, W)
                for a in (q + .02, b - .05):
                    g.box(a, a + .03, f + .02, f + dp, z, z + .37, W)
                for a in _frange(q + .1, b - .1, .15):
                    vessel(g, a, f + .16, z + .03, *r.choice(SHELF[:8]), r.uniform(.85, 1.1))
        q, i = b, i + 1
    g.box(x0 - .06, x0 + w + .06, f - .05, f + dp, zc - .05, zc, grubby('#9aa088'))                       # an old door as a worktop
    a = x0 + w * .30
    g.box(a - .30, a + .30, f + .04, f + .5, zc, zc + .10, metal('#4a4c50', .45, .3, .6))
    for k in range(14):
        t = k * math.pi / 7
        g.lathe([(0, 0), (.010, .012), (0, .045)], a + .10 * math.cos(t), f + .26 + .10 * math.sin(t), zc + .10, emit('#5ab0ff', 9, 2.4), 5)
    vessel(g, a, f + .26, zc + .14, 'pot', '#b84a34', 1.35)
    g.tube([(a + .06, f + .24, zc + .40), (a + .22, f + .20, zc + .70)], .012, wood('#c89a60'), 5)
    vessel(g, a + .60, f + .28, zc, 'kettle', '#4a8a7a', .9)
    for k in range(5):
        vessel(g, x0 + w * .60, f + .26, zc + k * .026, 'bowl', r.choice(['#e8e4d8', '#c8d4d8', '#e0c890']))
    for k in range(4):
        vessel(g, x0 + w * .72 + k * .13, f + .18 + .10 * (k % 2), zc, 'mug', r.choice(['#c84a3a', '#e8e4d8', '#3a6a9a', '#d8a850', '#5a8a5a']))
    g.box(x0 + w * .90, x0 + w * .90 + .24, f + .1, f + .42, zc, zc + .025, W)                              # bread
    g.ball(x0 + w * .90 + .12, f + .26, zc + .07, .12, flat('#b8743c', .8), 10, rz=.065)
    d = (wall if wall is not None else f + dp + .02)
    if back:
        if wall is None:
            for a in (x0 + .04, x0 + w - .04):
                g.rod((a, d, 0), (a, d, 2.28), .024, metal('#7a8486', .45, .4, .6), 6)
        shelf(g, x0 + .02, x0 + w - .02, 1.62, d, SHELF, .24, brackets=wall is not None)
        zr = 2.22
        g.rod((x0, d - .16, zr), (x0 + w, d - .16, zr), .014, iron(), 6)
        for a in _frange(x0 + .15, x0 + w - .1, .36):                                # things on hooks
            k, h = r.choice(['pan', 'ladle', 'mug', 'onion', 'pan', 'sieve']), r.uniform(.05, .10)
            g.rod((a, d - .16, zr), (a, d - .16, zr - h), .006, iron(), 4)
            if k in ('pan', 'sieve'):
                c = metal('#3a3a40', .4, .1, .5) if k == 'pan' else metal('#a8b0b4', .35, .1, .4)
                g.rod((a, d - .16, zr - h), (a, d - .17, zr - h - .20), .009, iron(), 5)
                g.lathe([(.115, .02), (.115, -.02), (.10, -.025), (0, -.01)], a, d - .17, zr - h - .30, c, 14, 'y')
            elif k == 'ladle':
                g.rod((a, d - .16, zr - h), (a, d - .17, zr - h - .28), .007, steel(), 5)
                g.ball(a, d - .18, zr - h - .31, .042, steel(), 8)
            elif k == 'onion':
                for j in range(6):
                    g.ball(a + (.035 if j % 2 else -.035), d - .18, zr - h - .05 - j * .055, .040, flat(r.choice(['#c88a3a', '#b87430', '#a84a4a']), .4), 8)
            else:
                vessel(g, a, d - .17, zr - h - .10, 'mug', r.choice(['#c84a3a', '#3a6a9a', '#d8a850']), 1.1)
    g.build()
    if sign:
        geo.card(ul_note(sign, '#28302e', '#f0ead8', w=260, h=140), x0 + w * .66, 1.26, .86, .46, d - .03, rot=-.02, name='board solid sharp')
    if power:
        cage(K, name, u - 8, SY(2.42, f + .1), f + .1, power=power, top=SY(3.3, f + .1))
    K.add_ambient('steam', U(x0 + w * .30), SY(zc + .55, f + .26), rate=3)


# ------------------------------------------------------------------------------------------------- what they grow, keep and lend
def garden(K, name, u, y=217, w=3.0, levels=3, sign=("DON'T TALK TO", 'THE TOMATOES'), color='#ffc4e4', power=70, step=.68):
    """vegetable shelf under pinkish lamps: tins, buckets and a wash basin full of green, tomatoes in the top row; the lamp hums (flicker name)"""
    x, f, r = X(u), D(y), R()
    g, W, V, x0, dp = G('garden'), wood('#8a6a48', .6, .7, .8), G('greens noink'), x - w / 2, .52
    zs = [.12 + i * step for i in range(levels)]
    zt = zs[-1] + 1.05
    P = metal('#7a8486', .45, .4, .6)
    for a in (x0, x0 + w):
        for e in (f, f + dp):
            g.rod((a, e, 0), (a, e, zt), .022, P, 6)
    lf = [leaf('#3f8a3a', '#6ab04a'), leaf('#6aa83a', '#a8d060'), leaf('#2f7a4a', '#58a868')]
    for i, z in enumerate(zs):
        g.box(x0 - .03, x0 + w + .03, f - .02, f + dp, z - .035, z, W)
        a = x0 + .06
        while a < x0 + w - .1:
            k = r.choice(['tin', 'bucket', 'box', 'tin', 'pot']) if i < levels - 1 else r.choice(['bucket', 'tin', 'box'])
            b = dict(tin=.17, bucket=.30, box=.50, pot=.32)[k]
            if a + b > x0 + w:
                break
            c, e, kind = a + b / 2, f + .24, r.choice(['lettuce', 'herb', 'carrot']) if i < levels - 1 else 'tomato'
            if k == 'box':
                g.box(a, a + b - .03, e - .16, e + .16, z, z + .20, wood('#a8824e', .6, .7, .6))
                h = .19
            else:
                vessel(g, c, e, z, 'tin' if k == 'tin' else 'bucket' if k == 'bucket' else 'pot', r.choice(['#c84a3a', '#d8c080', '#3a6a8a', '#e0dccc']), dict(tin=1.5, bucket=.72, pot=.72)[k])
                h = dict(tin=.19, bucket=.19, pot=.15)[k]
            for q in ((c - .12, c + .10) if k == 'box' else (c,)):
                m = r.choice(lf)
                if kind == 'tomato':
                    t = r.uniform(.50, .68)
                    g.rod((q, e, z + h - .03), (q + .02, e, z + h + t), .008, W, 4)
                    for j in range(4):
                        V.leaves(q + r.uniform(-.05, .05), e, z + h + t * j / 4.6, .13, .16, m, 9, .085)
                    for _ in range(r.randint(2, 5)):
                        g.ball(q + r.uniform(-.12, .12), e - r.uniform(.08, .15), z + h + r.uniform(.08, t * .8), r.uniform(.030, .042), flat(r.choice(['#d8301c', '#e04a24', '#e8902c', '#8aa83a']), .25, .6), 8)
                elif kind == 'lettuce':
                    for j in range(3):
                        V.lathe([(.02, 0), (.10 - j * .02, .05 + j * .03), (.13 - j * .035, .10 + j * .035), (.11 - j * .035, .09 + j * .035)], q, e, z + h - .03, m, 9)
                else:
                    V.leaves(q, e, z + h - .03, .11, r.uniform(.16, .30), m, 22, .06 if kind == 'herb' else .08)
            a += b + r.uniform(.01, .06)
    g.build()
    V.build()
    z = zt - .02
    with grab() as o:
        q = G('growlamp ' + name)
        q.prism([(f - .10, z), (f + .05, z + .10), (f + .45, z + .10), (f + .60, z), (f + .58, z - .005), (f + .44, z + .08), (f + .06, z + .08), (f - .08, z - .005)][::-1], x0 - .05, x0 + w + .05, paint('#a8b0a8', .35, .4, .5))
        for e in (.06, .42):
            q.rod((x0 + .02, f + e - .06, z - .03), (x0 + w - .02, f + e - .06, z - .03), .024, emit(color, 9, 2.9), 7)
        for a in (x0 + .3, x0 + w - .3):
            q.rod((a, f + .25, z + .10), (a, f + .25, z + .7), .007, iron(), 4)
        q.build()
        _lamp('AREA', (x, f + .10, z - .08), power, color, w * .9, size_y=.4)
        o_ = _lamp('AREA', (x, f - .55, z + .25), power * .9, color, w * .9, size_y=.2)
        geo.aim(o_, (x, f + .3, .7))
    K.flicker(name, (U(x0) - 16, U(x0 + w) + 16, SY(zt, f) - 12, min(y + 34, 250)), o, 'buzz', every=[12, 40])
    K.glow(u, SY(z - .2, f), 44, color, .15, link=name)
    q = G('garden things')
    vessel(q, x0 + w + .22, f + .15, 0, 'can', '#4a7a9a', 1.15)
    q.build()
    if sign:
        geo.card(ul_note(sign, '#e8dcb8', '#2f6a3a', w=240, h=130), x + w * .12, zs[min(1, levels - 1)] - .16, .80, .43, f - .05, rot=-.03, name='note solid sharp')


UMB = ('#c83a34', '#28406a', '#e0a83a', '#2f6a58', '#7a3a6a', '#d8d0bc', '#1c1c24', '#4a8aa8', '#d86a8a')


def umbrella(g, x, d, z, r=.52, c='#c83a34', c2=None, up=True, tilt=.0, crook=True):
    """open umbrella, z = height of its tip in metres; up False = hanging head down like a bowl"""
    n0, k = len(g.v), 1 if up else -1
    m = [paint(c, .55, .05, .4), paint(c2 or shade(c, -.14), .55, .05, .4)]
    H, n = r * .52, 8
    P = lambda t, a: (x + r * math.sin(t * 1.25) / math.sin(1.25) * math.cos(a), d + r * math.sin(t * 1.25) / math.sin(1.25) * math.sin(a), z - k * H * (1 - math.cos(t * 1.25)) / (1 - math.cos(1.25)))
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n + .2, 2 * math.pi * (i + 1) / n + .2
        for j in range(4):
            t0, t1 = j / 4, (j + 1) / 4
            mid = (a0 + a1) / 2
            sc = lambda t: 1 - .07 * t ** 3                                    # the hem hangs in arches between the ribs
            q = [P(t0, a0), P(t1, a0), P(t1 * sc(t1), mid), P(t0 * sc(t0), mid)], [P(t0 * sc(t0), mid), P(t1 * sc(t1), mid), P(t1, a1), P(t0, a1)]
            for p in q:
                g.poly(p if up else p[::-1], m[i % 2], False)
    L = r * 1.75
    g.rod((x, d, z + k * .06), (x, d, z - k * L), .010, iron(), 5)
    if crook:
        g.tube([(x + .055 * (1 - math.cos(a)), d, z - k * (L + .055 * math.sin(a))) for a in _frange(0, 3.4, .35)], .014, wood('#7a4a28'), 6)
    if tilt:
        _tilt(g, n0, x, z, tilt)


def closed_umbrella(g, x, d, z, c='#28406a', l=.86, tilt=0.):
    """rolled umbrella hanging from its crook at height z"""
    n0 = len(g.v)
    g.tube([(x + .055 * (1 - math.cos(a)) - .11, d, z - .02 + .055 * math.sin(a)) for a in _frange(0, 3.14, .35)], .013, wood('#7a4a28'), 6)
    g.rod((x, d, z), (x, d, z - .18), .010, iron(), 5)
    g.lathe([(.012, z - .14), (.036, z - .19), (.048, z - .34), (.030, z - l + .12), (.010, z - l + .03), (.006, z - l - .05)], x, d, 0, paint(c, .6, .05, .4), 9)
    g.lathe([(.052, z - .36), (.052, z - .33)], x, d, 0, flat(shade(c, .3)), 9)
    if tilt:
        _tilt(g, n0, x, z, tilt)


def umbrellas(K, name, u, y=217, w=3.0, h=2.3, open_=3, sign=('LOST UMBRELLA LIBRARY', 'BRING IT BACK DRY'), power=40, sway=True, seed=None):
    """the Moles' library of lost umbrellas: two rails full of rolled ones, open ones that turn above them, a card index and a stamp"""
    x, f, r = X(u), D(y), R() if seed is None else random.Random(seed)
    g, W, x0 = G('umbrellas'), wood('#7a5234', .55, .5, .6), x - w / 2
    d = f + .32
    for a in (x0, x0 + w):
        g.box(a - .04, a + .04, d - .04, d + .04, 0, h, W)
        g.box(a - .05, a + .05, f - .02, f + .62, 0, .07, W)
    for z in (h - .06, 1.18):
        g.rod((x0, d, z), (x0 + w, d, z), .022, gold(.05), 7)
    n = int(w / .155)
    for j, z in enumerate((h - .06, 1.18)):
        for i in range(n):
            if j == 1 and i > n * .62:
                break
            if r.random() < .88:                                                  # every gap is an umbrella out on loan
                closed_umbrella(g, x0 + .10 + i * (w - .2) / (n - 1), d - .01 - .03 * (i % 2), z + .035, r.choice(UMB), r.uniform(.78, .92), r.uniform(-.05, .05))
    a = x0 + w * .82                                                             # desk with card index, stamp and lamp
    g.box(a - .46, a + .50, f + .02, f + .60, .72, .76, W)
    for k in (a - .42, a + .44):
        g.box(k - .03, k + .03, f + .06, f + .56, 0, .72, W)
    g.box(a - .36, a + .02, f + .22, f + .52, .76, 1.00, wood('#a8743c', .6, .4, .4))
    for k in range(2):
        for j in range(2):
            g.box(a - .34 + k * .18, a - .18 + k * .18, f + .205, f + .22, .78 + j * .11, .875 + j * .11, wood('#8a5a30', .6, .4, .4))
            g.ball(a - .26 + k * .18, f + .20, .825 + j * .11, .011, gold(.1), 5)
    g.box(a + .10, a + .36, f + .10, f + .26, .76, .775, flat('#e8dcc0', .8))
    vessel(g, a + .32, f + .42, .76, 'lamp', '#ffd890', 1.0)
    g.build()
    if power:
        _lamp('POINT', (a + .24, f - .05, 1.22), power, '#ffc070', .1)
        K.glow(U(a + .3), SY(1.0, f), 30, '#ffc070', .13)
    if sign:
        geo.card(ul_note(sign, '#5a3a28', '#f0e0b8', w=420, h=120), x, h + .20, min(w, 2.3), min(w, 2.3) * .286, d - .05, rot=.012, name='library solid sharp')
    for i in range(open_):
        a, z, c = x0 + w * (i + .5) / open_ + r.uniform(-.15, .15), h + 1.22 + (i % 2) * .28, r.choice(UMB)
        with grab() as o:
            q = G('open umbrella')
            umbrella(q, a, d - .1, z, r.uniform(.44, .56), c, r.choice([None, '#e8dcc0']), True, r.uniform(-.12, .12))
            q.wire((a, d - .1, z + .05), (a, d - .1, z + .85), .0, .006, rubber(), 3)
            q.build()
        if sway and i < 2:
            K.sprite(f'{name}{i}', 'sway', U(a), SY(z + .85, d - .1), o, amp=2.2 + i, speed=.5 + .15 * i)


# ------------------------------------------------------------------------------------------------- comfort
def armchair(g, u, y=217, c='#8a4a3c', turn=0., cushion='#d8a850', patch=True):
    """deep old armchair with a darned arm"""
    x, f, n0 = X(u), D(y), len(g.v)
    m, dk = cloth(c, shade(c, -.10), .05), cloth(shade(c, -.2))
    g.box(x - .30, x + .30, f + .06, f + .70, .16, .42, dk)
    g.ball(x, f + .34, .45, .33, m, 14, rz=.10, ry=.32)
    g.slab([(x - .34, .30), (x + .34, .30), (x + .36, .90), (x + .24, 1.04), (x - .24, 1.04), (x - .36, .90)], f + .62, f + .84, m, True)
    g.ball(x, f + .60, .80, .28, m, 14, rz=.20, ry=.08)
    for k in (-1, 1):
        g.box(x + k * .40 - .09, x + k * .40 + .09, f + .02, f + .80, .12, .56, m)
        g.lathe([(0, 0), (.10, .0), (.105, .02), (.105, .76), (0, .78)], x + k * .40, f + .02, .57, m, 12, 'y')
        g.rod((x + k * .36, f + .08, 0), (x + k * .36, f + .08, .12), .022, wood('#4a3020'), 6)
    if cushion:
        g.ball(x + .06, f + .48, .66, .19, cloth(cushion, '#a8433c', .05), 12, rz=.16, ry=.09)
    if patch:
        g.box(x + .33, x + .47, f + .012, f + .018, .34, .48, cloth('#4a6a7a'))
    if turn:
        g.turn(turn, x, f + .4, n0)


def radio_table(K, u, y=216, power=16, aerial_=(18, 88)):
    """valve radio on a cable drum, its dial lit, the aerial wire going up along the wall to where there is reception; aerial_ = (shift in x, line of its end)"""
    x, f = X(u), D(y)
    g, W = G('radio'), wood('#9a7848', .6, .7, .7)
    d = f + .34
    for z in (0, .46):
        g.lathe([(.36, z), (.36, z + .05), (0, z + .05)], x, d, 0, W, 20)
    g.lathe([(.16, .05), (.16, .46)], x, d, 0, W, 14)
    vessel(g, x - .04, d + .02, .51, 'radio', '', 1.25)
    vessel(g, x + .27, d - .10, .51, 'mug', '#3a6a9a')
    if aerial_:
        a, z = X(u + aerial_[0]), Z(aerial_[1], d + .2)
        g.tube([(x + .10, d + .10, .82), (x + .20, d + .2, 1.1), (a - .05, d + .2, z * .6), (a, d + .2, z)], .006, flat('#b87a4a', .4), 4)
        for k in range(5):
            g.rod((a - .16, d + .2, z - .02 - k * .06), (a + .16, d + .2, z - .02 - k * .06), .006, flat('#b87a4a', .4), 4)
    g.build()
    if power:
        _lamp('POINT', (x + .1, d - .4, .78), power, '#ffc070', .06)
    K.glow(u, SY(.75, f), 18, '#ffc070', .12)


def barber(K, name, u, y=217, sign=('HAIRCUTS', '1 CAN OF BEANS'), power=46, wall=None):
    """barber's corner: chrome chair with red leather, cracked mirror with bulbs, bottles, and a striped pole that turns. wall = depth of the wall behind (None = own frame)"""
    x, f, r = X(u), D(y), R()
    g, C, L, W = G('barber'), metal('#b8c0c4', .28, .1, .3, .7), paint('#a8302c', .3, .25, .4, under='#5a2420'), wood('#7a5234', .55, .5, .6)
    d = f + .40
    g.lathe([(.30, 0), (.30, .03), (.10, .06), (.075, .10), (.075, .36), (.12, .40)], x, d, 0, C, 18)
    g.box(x - .27, x + .27, d - .28, d + .24, .42, .54, L)
    g.slab([(x - .25, .56), (x + .25, .56), (x + .23, 1.14), (x - .23, 1.14)], d + .16, d + .27, L)
    g.box(x - .13, x + .13, d + .12, d + .22, 1.18, 1.36, L)
    g.rod((x, d + .22, 1.1), (x, d + .22, 1.22), .018, C, 6)
    for k in (-1, 1):
        g.tube([(x + k * .30, d + .20, .50), (x + k * .32, d + .18, .74), (x + k * .32, d - .22, .74), (x + k * .30, d - .26, .54)], .024, C, 6)
        g.box(x + k * .32 - .045, x + k * .32 + .045, d - .22, d + .14, .74, .78, L)
    g.box(x - .20, x + .20, d - .60, d - .42, .16, .19, C)
    g.rod((x, d - .2, .38), (x, d - .5, .17), .028, C, 6)
    b = wall if wall is not None else f + 1.05
    mx = x + .02
    if wall is None:
        for k in (-1, 1):
            g.rod((mx + k * .62, b, 0), (mx + k * .62, b, 2.15), .022, metal('#7a8486', .45, .4, .6), 6)
    g.box(mx - .52, mx + .52, b - .05, b, 1.18, 2.08, W)
    g.quad(mx - .46, mx + .46, 1.24, 2.02, b - .056, metal('#a8b8b8', .10, .06, .3))
    ck = flat('#e8f0f0', .3)
    for p in (((-.1, 1.62), (.12, 1.80), (.44, 1.94)), ((.12, 1.80), (.06, 2.0)), ((.12, 1.80), (.30, 1.62), (.42, 1.46))):          # the crack
        g.tube([(mx + a, b - .060, z) for a, z in p], .004, ck, 4)
    bulbs(g, [(mx + k * .53, b - .07, z) for k in (-1, 1) for z in (1.28, 1.52, 1.76, 2.0)], .040, '#ffdca0', 2.8)
    g.box(mx - .56, mx + .56, b - .26, b, 1.06, 1.10, W)
    for i, c in enumerate(('#3a8a5a', '#d8a030', '#4a7ac8', '#c84a5a')):
        vessel(g, mx - .42 + i * .13, b - .13, 1.10, 'bottle', c, .78)
    vessel(g, mx + .30, b - .13, 1.10, 'mug', '#e8e4d8')
    g.rod((mx + .30, b - .13, 1.15), (mx + .34, b - .14, 1.29), .010, flat('#d8c890'), 5)
    px = x - .86                                                               # the pole
    for z in (.88, 1.62):
        g.lathe([(.06, 0), (.085, .02), (.085, .07), (.05, .09)], px, b - .16, z - .04, C, 12)
    g.lathe([(.05, .04), (.03, .09), (0, .13)], px, b - .16, 1.62, C, 10)
    g.tube([(px, b, 1.0), (px, b - .16, .86)], .018, C, 5)
    g.build()
    stripes, n = [flat(c, .3, .5) for c in ('#c8302e', '#f0ece0', '#28508a', '#f0ece0')], 24
    st_ = {'ob': None}

    def pole(i):
        if st_['ob']:
            bpy.data.objects.remove(st_['ob'], do_unlink=True)
        q = G('pole')
        for k in range(n):
            t0, t1 = k * 2 * math.pi / n, (k + 1) * 2 * math.pi / n
            for j in range(12):
                z0, z1 = .93 + j * .0575, .93 + (j + 1) * .0575
                m = stripes[int((k / n * 4 + j / 6 + i / 6 * 1.) * 1) % 4]
                q.poly([(px + .062 * math.cos(t0), b - .16 + .062 * math.sin(t0), z0), (px + .062 * math.cos(t1), b - .16 + .062 * math.sin(t1), z0),
                        (px + .062 * math.cos(t1), b - .16 + .062 * math.sin(t1), z1), (px + .062 * math.cos(t0), b - .16 + .062 * math.sin(t0), z1)], m)
        st_['ob'] = q.build()
    if name:
        K.anim(name, (U(px) - 4, U(px) + 4, SY(1.64, b - .16) - 2, SY(.90, b - .16) + 2), 6, 6, pole)
    else:
        pole(0)
    if sign:
        geo.card(ul_note(sign, '#f0e8d0', '#8a2430', w=220, h=130), mx + .06, 2.36, .98, .58, b - .04, rot=-.03, name='note solid sharp')
    if power:
        o = _lamp('AREA', (mx, b - .5, 1.9), power, '#ffd8a0', .9, size_y=.3)
        geo.aim(o, (x, d - .2, .6))
        K.glow(u, SY(1.6, b), 30, '#ffd8a0', .13)


def laundry(K, name, a, b, n=6, d=-.2, move=3, sag=.22, kinds=('shirt', 'sock', 'trousers', 'towel', 'dress', 'sheet'), colors=('#e8e0d0', '#c84a3a', '#4a7a9a', '#d8a850', '#8aa88a', '#d8b0b8')):
    """washing line between the screen points a and b = (u, y); `move` pieces swing in the draught"""
    r, x0, x1 = R(), X(a[0]), X(b[0])
    z0, z1 = Z(a[1], d), Z(b[1], d)
    g = G('line noink')
    g.wire((x0, d, z0), (x1, d, z1), sag, .007, flat('#c8c0a8'), 14)
    order = r.sample(range(n), n)
    for i in range(n):
        t = (i + .6) / (n + .2)
        x, z = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t - 4 * sag * t * (1 - t)
        with grab() as o:
            q = G('garment noink')
            garment(q, x, d, z, kinds[i % len(kinds)] if n <= len(kinds) else r.choice(kinds), r.choice(colors))
            for e in (-.12, .12):
                q.box(x + e - .008, x + e + .008, d - .02, d + .005, z - .05, z + .03, flat('#d8a868'))
            q.build()
        if order[i] < move:
            K.sprite(f'{name}{i}', 'sway', U(x), SY(z, d), o, amp=r.uniform(2., 4.4), speed=r.uniform(.6, 1.1))
    g.build()


def mural(s, u, y=100, name='garden', w=5.6, wear=.35, tribute=False):
    """big painting of the Moles on the wall s: garden (the sun as they remember it), march (we keep the lights on), train (number 9 comes home)"""
    s.picture(ul_mural(name, wear=wear), u, y, w, w * 360 / 700, out=.024, rough=.7, name='mural flat')


def drawings(s, u, y=150, n=5, d=None, line=True, start=0):
    """children's drawings pegged to a string (or pasted on the wall with line=False); s = wall, u = middle"""
    r, g, d, w = R(), G('string noink'), (s.d if d is None else d) - .07, n * .62
    x0 = X(u) - w / 2
    if line:
        g.wire((x0, d, s.z(y) + .30), (x0 + w, d, s.z(y) + .28), .12, .006, flat('#d8d0b8'), 10)
    for i in range(n):
        x = x0 + (i + .5) * w / n
        t = (i + .5) / n
        z = s.z(y) + (.05 - .48 * t * (1 - t) + .08 if line else r.uniform(-.09, .09))
        geo.card(ul_drawing((start + i) % 6), x, z, .52, .38, d - .012 - .004 * (i % 2), rot=r.uniform(-.09, .09), name='drawing noink')
        if line:
            for e in (-.17, .17):
                g.box(x + e - .012, x + e + .012, d - .04, d + .01, z + .15, z + .23, flat(r.choice(['#d8a868', '#c84a3a', '#4a8ab8'])))
    g.build()


def mark(s, u, y=120, words='MOLES', w=1.7, flip=1, color='#e8b83a', shovel=True):
    """the sign of the Moles painted on the wall s: a mole with a helmet lamp, and a word below"""
    s.picture(ul_mole(words, flip=flip, color=color, shovel=shovel), u, y, w, w, out=.018, rough=.8, name='mark flat noink')


def words(s, u, y, t='DIG DEEP', w=2.4, color='#e8b83a', rot=0., font=None):
    """painted straight on the wall s in big hand lettering"""
    n = 1 if isinstance(t, str) else len(t)
    s.picture(ul_note(t, None, color, w=420, h=130 * n, font=font), u, y, w, w * 130 * n / 420, rot, .018, .85, name='words flat noink')


def sheet_home(K):
    """where the Moles live: huts on the closed platform, kitchen, garden, washing"""
    dark(K)
    s = Station(-20, 660, ribs=(18, 338, 626), d=1.5, base=0.)
    mural(s, 226, 108, 'garden', 4.7)
    mark(s, 404, 100, 'MOLES', 1.5)
    drawings(s, 566, 116, 5)
    s.done(glow=70)
    platform(K, edge=1.5, pit=False)
    hut(K, 74, w=4.4, parts=('glass', 'gap', 'ad', 'door'), chimney=(150, 74), wall=1.5, seed=3)
    kitchen(K, 'cook', 214, w=3.7)
    stove(K, 'stove', 306, pipe=[(310, 120), (310, 72)], wall=1.5)
    garden(K, 'grow', 390)
    umbrellas(K, 'umb', 500, w=2.6)
    g = G('chairs')
    armchair(g, 576)
    g.build()
    radio_table(K, 606)
    bulbstring(K, 'home', ((-10, 60), (110, 52), (240, 58), (330, 50), (470, 58), (650, 48)), colors=('#ffc870', '#ff9a50', '#ffe0a0', '#a8d870', '#ff7a68'))
    laundry(K, 'wash', (346, 66), (470, 62), 6)
    pool(K, 90, 250, 80)
    pool(K, 300, 256, 100, 800)
    pool(K, 560, 256, 90)
    person('towna', X(160), D(256))
    show(K)


# ================================================================================================= lamps
def _tilt(g, n0, cx, cz, ang):
    """turns everything since vertex n0 in the plane of the picture"""
    c, q = math.cos(ang), math.sin(ang)
    for i in range(n0, len(g.v)):
        x, y, z = g.v[i]
        g.v[i] = (cx + (x - cx) * c - (z - cz) * q, y, cz + (x - cx) * q + (z - cz) * c)


def tube(K, name, u, y=58, state='on', w=1.5, d=-.1, power=300, color='#d2f0e4', top=None, glow=.13):
    """cold fluorescent lamp on two rods; state: on, flicker, dead or fallen (hangs by one end). y = line of the glass, w metres, top = line where the rods end"""
    x, z, lit = X(u), Z(y, d), state in ('on', 'flicker')
    zt = z + .75 if top is None else Z(top, d)
    en = paint('#c9d0c4', .35, .5, .8)
    with grab() as o:
        g = G('tube ' + name)
        n0 = len(g.v)
        g.prism([(d - .17, z + .045), (d - .045, z + .105), (d - .045, z + .155), (d + .045, z + .155), (d + .045, z + .105), (d + .17, z + .045), (d + .16, z + .040), (d, z + .09), (d - .16, z + .040)][::-1], x - w / 2, x + w / 2, en)
        for k in (-1, 1):
            g.box(x + k * w / 2 - .035, x + k * w / 2 + .035, d - .10, d + .10, z - .075, z + .10, en)
        gl = emit(color, 9, 3.1) if lit else flat('#a8b2a8', .25, .5)
        for k in (-1, 1) if state != 'fallen' else (1,):
            g.rod((x - w / 2 + .03, d + k * .062, z - .035), (x + w / 2 - .03, d + k * .062, z - .035), .026, gl, 8)
        if state == 'fallen':
            _tilt(g, n0, x + w / 2 - .1, z + .1, .42)
        for k in (-1, 1):
            if state != 'fallen' or k > 0:
                g.rod((x + k * w * .36, d, z + .13), (x + k * w * .36, d, zt), .010, iron(), 5)
        if state == 'fallen':
            g.wire((x - w * .36, d, zt), (x - w * .28, d, z - .1), .1, .008, rubber())
        g.build()
        if lit:
            _lamp('AREA', (x, d - .02, z - .05), power, color, w * .92, size_y=.12)
            _lamp('SPOT', (x, d - 3.4, z), power * 2.4, color, .8, (math.radians(-10), 0, 0), spot=70)      # the pool on the floor
    if state == 'flicker':
        K.flicker(name, (u - 62, u + 62, y - 12, y + 218), o, 'buzz', every=[3, 11])
    if lit:
        K.glow(u, y + 3, 40, color, glow, **(dict(link=name) if state == 'flicker' else {}))


def cage(K, name, u, y=96, d=-.25, color='#ffb45c', power=55, top=None, shade_='#3f5a50', sway=0., glow=.16):
    """lamp of the Moles: a bulb in a wire cage under a tin hat, on a hook with its cable; top = line where the cable ends, sway = degrees it swings"""
    x, z = X(u), Z(y, d)
    zt = z + 1.1 if top is None else Z(top, d)
    with grab() as o:
        g, I = G('cage ' + name), iron()
        g.tube([(x, d, zt), (x + .012, d, (z + zt) / 2), (x, d, z + .17)], .011, rubber(), 5)
        g.lathe([(0, .19), (.035, .185), (.04, .10), (.05, .09), (.15, .015), (.155, 0), (.145, .004)], x, d, z, paint(shade_, .4, .5, .6), 14)
        g.ball(x, d, z - .055, .052, emit(color, 14, 3.6), 10, rz=.066)
        for k in range(6):
            a = k * math.pi / 3 + .3
            g.tube([(x + math.cos(a) * r, d + math.sin(a) * r, z + h) for r, h in ((.095, .005), (.088, -.08), (.05, -.155), (0, -.17))], .0055, I, 4, False)
        g.tube([(x + math.cos(a) * .09, d + math.sin(a) * .09, z - .065) for a in _frange(0, 6.6, .5)], .0055, I, 4, False)
        g.build()
    if sway:
        K.sprite(name, 'sway', u, SY(zt, d), o, amp=sway, speed=.8 + .3 * R().random())
    if power:
        _lamp('POINT', (x, d - .1, z - .09), power, color, .07)
    K.glow(u, y + 2, 34, color, glow, flicker='none')


def bulbstring(K, name, pts, step=.62, sag=.22, d=-.22, colors=('#ffc870',), power=24, dead=.08, buzz=True, hang=.07):
    """bulbs on a drooping cable through the screen points pts = [(u, y), ...]; several colours are dealt out. One bulb has a loose contact"""
    r, cable = R(), rubber()
    g, all_ = G('string noink ' + name), []
    for (ua, ya), (ub, yb) in zip(pts, pts[1:]):
        a, b = (X(ua), Z(ya, d)), (X(ub), Z(yb, d))
        g.wire((a[0], d, a[1]), (b[0], d, b[1]), sag, .009, cable, 12)
        n = max(2, round(math.hypot(b[0] - a[0], b[1] - a[1]) / step))
        for k in range(n):
            t = (k + .5) / n
            all_.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - 4 * sag * t * (1 - t) - hang))
        if power:
            _lamp('AREA', ((a[0] + b[0]) / 2, d - .1, (a[1] + b[1]) / 2 - sag - .1), power, colors[0], (b[0] - a[0]) * .8, size_y=.2)
    odd = r.randrange(len(all_)) if buzz else -1
    for i, (x, z) in enumerate(all_):
        c = r.choice(colors)
        g.lathe([(.016, .075), (.020, .070), (.020, .030)], x, d, z, cable, 6)
        if i == odd:
            with grab() as o:
                q = G('bulb noink')
                q.ball(x, d, z, .036, emit(c, 10, 3.3), 8, rz=.045)
                q.build()
            K.flicker(name, (U(x) - 12, U(x) + 12, SY(z, d) - 10, SY(z, d) + 10), o, 'buzz', every=[2, 9])
        else:
            g.ball(x, d, z, .036, flat('#7a7468', .2) if r.random() < dead else emit(c, 10, 3.3), 8, rz=.045)
    g.build()


def flame(g, x, d, z, s=.045, cam=4.2):
    """a small steady flame, s = its height in metres"""
    g.lathe([(0, 0), (.24 * s, .16 * s), (.27 * s, .34 * s), (.13 * s, .70 * s), (0, s)], x, d, z, emit('#ffb648', 16, cam), 7)


def candles(K, u, y=None, d=0., z=None, n=3, power=14, name=None, seed=None):
    """burnt-down candles in saucers, tins and a bottle; y = line they stand on, or z metres above the floor"""
    r = R() if seed is None else random.Random(seed)
    x, z = X(u), Z(y, d) if z is None else z
    g = G('candles')
    for k in range(n):
        a, b, h = x + (k - (n - 1) / 2) * r.uniform(.09, .13), d + r.uniform(-.05, .05), r.uniform(.05, .17)
        w = flat(r.choice(['#efe4c4', '#e8d0a0', '#d8a090', '#e8e4d8']), .45, .4)
        if r.random() < .3:
            g.lathe([(.034, 0), (.036, .11), (.014, .15), (.014, .20)], a, b, z, glass('#2f6a4a', .3) if False else flat('#28583e', .15, .6), 9)
            g.lathe([(.013, .19), (.013, .19 + h * .7), (0, .19 + h * .7)], a, b, z, w, 7)
            flame(g, a, b, z + .20 + h * .7)
        else:
            g.lathe([(0, 0), (.05, .004), (.058, .016), (.05, .010)], a, b, z, flat(r.choice(['#8a949a', '#c8b898', '#a85a3a']), .4, .5), 10)
            g.lathe([(.027, .01), (.024, h), (0, h - .006)], a, b, z, w, 8)
            flame(g, a, b, z + h + .008)
    g.build()
    if power:
        _lamp('POINT', (x, d - .12, z + .2), power, '#ffa040', .05)
    K.glow(u, SY(z + .14, d), 22, '#ffb050', .13, flicker='flame')


def lantern(K, u, y=None, d=-.1, z=None, color='#ffb860', power=26, hang=False, body='#8a3a2c'):
    """railwayman's lantern, standing (y = line it stands on, or z metres) or hanging from its handle (y = the handle)"""
    x, z = X(u), Z(y, d) - (.40 if hang else 0.) if z is None else z
    g, m = G('lantern'), paint(body, .4, .6, .6)
    g.lathe([(.075, 0), (.085, .01), (.085, .06), (.05, .085), (.045, .09)], x, d, z, m, 12)
    g.lathe([(.045, .09), (.066, .13), (.066, .19), (.045, .235)], x, d, z, emit(color, 7, 2.3), 12)
    g.lathe([(.05, .235), (.058, .245), (.05, .28), (.03, .30), (.03, .32), (0, .325)], x, d, z, m, 12)
    for k in (-1, 1):
        g.tube([(x + k * .078, d, z + .05), (x + k * .092, d, z + .16), (x + k * .062, d, z + .27)], .008, iron(), 5)
    g.tube([(x + math.cos(a) * .10, d - .02, z + .24 + math.sin(a) * .16) for a in _frange(-.1, 3.24, .3)], .006, iron(), 5)
    g.build()
    if power:
        _lamp('POINT', (x, d - .16, z + .2), power, color, .06)
    K.glow(u, SY(z + .16, d), 26, color, .15, flicker='flame')


# ================================================================================================= station
@cached
def frieze(kind='diamond', z0=3.9, h=.45, p=.9, c=(GREEN, '#c89a3c', '#dcdcc6', '#8a3430'), cell=.05, x0=0.):
    """band of small mosaic stones: diamond, wave, check; z0 = its lower edge in metres, p = length of one repeat, c = ground, line, light, dot"""
    s = Sh('frieze')
    u = s.xyz(s.pos())
    q = lambda v: s.mul(s.add(s.floor(s.ma('DIVIDE', v, cell)), .5), cell)
    a = s.sub(s.fract(s.ma('DIVIDE', s.sub(q(u[0]), x0), p)), .5)
    b = s.ma('DIVIDE', s.sub(q(u[2]), z0 + h / 2), h)
    A, B = s.absv(a), s.absv(b)
    r, j = s.bricks(s.vec(u[0], u[2]), cell, cell, .004, 0., .1)
    if kind == 'wave':
        t = s.sub(b, s.mul(s.ma('SINE', s.mul(a, 6.2832)), .20))
        col = s.mix(s.gt(t, .12), s.mix(s.gt(t, -.02), lin(c[0]), lin(c[2])), lin(c[1]))
    elif kind == 'check':
        k = s.gt(s.mul(a, b), 0.)
        col = s.mix(k, lin(c[0]), lin(c[2]))
    else:
        t = s.add(s.mul(A, 2.), s.mul(B, 2.))
        col = s.mix(s.lt(t, 1.02), lin(c[0]), lin(c[2]))
        col = s.mix(s.lt(t, .72), col, lin(c[1]))
        col = s.mix(s.lt(t, .40), col, lin(c[3]))
    col = s.mix(s.gt(B, .42), col, lin(c[1]))
    col = s.times(col, s.mix(r, (.74,) * 3, (1.2,) * 3))
    col = s.mix(s.mul(s.gt(r, .985), .8), col, lin('#3c3c36'))
    col, _ = _dirt(s, s.vec(u[0], u[2]), col, .55, -9.)
    col = s.mix(s.mul(j, .8), col, lin('#4a5048'))
    return s.pbr(col, .3, normal=s.bump(s.inv(j), .4, .005), spec=.5)


def _spans(a, b, gaps):
    """the stretches of a..b that no gap (g0, g1) covers"""
    out, x = [], a
    for g0, g1 in sorted(gaps):
        if g0 > x:
            out.append((x, min(g0, b)))
        x = max(x, g1)
    return out + ([(x, b)] if x < b else [])


def relief(g, x, d, z, kind='bell', r=.42, c='#d8d2b4', ground='#2a5a78', rim=GREEN):
    """glazed relief plaque, eight-sided: bell (the ram that leads the flock, sign of the city), mill, flood, anchor, ladle"""
    G_, C, Y, B = paint(rim, .2, .1, .5), paint(c, .22, .1, .55), paint('#d8a440', .22, .1, .4), paint(ground, .22, .1, .5)
    oct_ = lambda q: [(x + q * 1.082 * math.cos(math.pi / 8 + k * math.pi / 4), z + q * 1.082 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    g.slab(oct_(r * 1.16), d - .05, d, G_)
    g.slab(oct_(r * 1.02), d - .058, d - .04, Y)
    g.slab(oct_(r * .96), d - .064, d - .04, B)
    y = d - .075
    P = lambda a, b, q=0.: (x + a * r, y - q * r, z + b * r)
    if kind == 'bell':
        for k in (-1, 1):                                                   # horns: one and a half turns
            pts, rad = [], []
            for i in range(15):
                t = i / 14
                a, q = 2.0 - t * 7.4, .37 * (1 - t) ** .8 + .05
                pts.append(P(k * (.47 - q * math.cos(a) * 1.0), .16 + q * math.sin(a), .10 + .10 * t))
                rad.append(r * (.135 * (1 - t) + .035))
            g.tube(pts, rad, Y, 8)
            g.ball(*P(k * .38, -.06, .08), r * .13, C, 8, rz=r * .055)
        g.ball(*P(0, .10, .10), r * .27, C, 12, rz=r * .33)
        g.ball(*P(0, -.16, .18), r * .185, C, 12, rz=r * .22)
        g.ball(*P(0, .40, .10), r * .20, C, 10, rz=r * .12)
        for k in (-1, 1):
            g.ball(*P(k * .13, .08, .34), r * .045, flat('#1c2024', .2, .6), 8)
            g.ball(*P(k * .06, -.24, .37), r * .025, flat('#3a2a28'), 6)
        g.lathe([(.02 * r, .30 * r), (.09 * r, .26 * r), (.13 * r, .10 * r), (.20 * r, 0), (0, 0)], x, y - .20 * r, z - .86 * r, Y, 12)
        g.ball(*P(0, -.88, .22), r * .045, flat('#4a3420'), 6)
        g.tube([P(-.24, -.38, .08), P(0, -.52, .26), P(.24, -.38, .08)], r * .05, paint('#a83a34', .3, .1, .4), 6)
    elif kind == 'mill':
        g.ring(x, 0, z, r * .46, r * .62, y - .03, y, C, 24)
        for k in range(10):
            a = k * math.pi / 5
            n0 = len(g.v)
            g.box(x + r * .58, x + r * .84, y - .05, y, z - r * .10, z + r * .10, Y)
            _tilt(g, n0, x, z, a)
            if k % 2 == 0:
                g.rod(P(0, 0, .03), P(.5 * math.cos(a), .5 * math.sin(a), .03), r * .045, C, 6)
        g.ball(*P(0, 0, .05), r * .14, Y, 10)
    elif kind == 'flood':
        g.box(x - r * .50, x + r * .50, y - .03, y, z - r * .1, z + r * .52, C)
        for k in range(4):
            g.box(x - r * .56, x + r * .56, y - .05, y, z + r * (-.05 + k * .16), z + r * (.02 + k * .16), Y)
        g.box(x - r * .06, x + r * .06, y - .07, y, z - r * .1, z + r * .78, Y)
        for k in range(3):
            g.tube([P(-.80 + i * .1, -.26 - k * .20 + .07 * math.sin(i * 1.55 + k), .05) for i in range(17)], r * .05, C, 6)
    elif kind == 'anchor':
        g.rod(P(0, .55, .05), P(0, -.62, .05), r * .075, C, 8)
        g.rod(P(-.36, .32, .05), P(.36, .32, .05), r * .06, C, 8)
        g.ring(x, 0, z + r * .66, r * .08, r * .16, y - .05, y, Y, 14)
        g.tube([P(.62 * math.sin(a), .02 - .62 * math.cos(a), .05) for a in _frange(-1.35, 1.35, .2)], r * .075, C, 8)
        for k in (-1, 1):
            g.slab([(x + k * r * .42, z - r * .10), (x + k * r * .78, z - r * .20), (x + k * r * .70, z + r * .16)][::k], y - .06, y, C)
    else:
        g.lathe([(.10 * r, -.5 * r), (.30 * r, -.42 * r), (.38 * r, 0), (.42 * r, .02 * r), (.32 * r, .0)], x, y - .10 * r, z - .06 * r, C, 14)
        g.tube([P(-.36, -.05, .1), P(-.70, .30, .1), P(-.50, .62, .1)], r * .05, C, 6)
        for a, h, q in ((-.16, .62, .15), (.06, .84, .19), (.24, .56, .13)):
            g.lathe([(0, h * r), (.30 * q * r, .66 * h * r), (q * r, .22 * h * r), (.6 * q * r, 0)], x + a * r, y - .10 * r, z, paint('#d8702c', .25, .1, .3), 8)


class Station(Face):
    """tiled station wall with its vault; all methods of Face work too (picture, conduit, vent ...). Call done() last.
    ribs = x of the pilasters that carry the vault; clear = [(u0, u1), ...] stretches that stay flat and plain (a mural);
    d = 4.3 stands behind a track pit, d = 0 with base = 0 right behind the people; vault=False leaves the ceiling out"""

    def __init__(s, u0, u1, ribs=(), d=4.3, base=None, spring=46, c='#cdd6c2', band=GREEN, band2=OCHRE, clear=(), art='diamond', age=.62, vault=True, rib='#aab094', w=.62, name='station'):
        base = (-.62 if d > 1 else 0.) if base is None else base
        s.shell = Shell(d, Z(spring, d), 5.5, None, base)
        zf = Z(spring, d) - .80
        s.dado, s.zf, s.ribs, s.clear, s.vault, s.rw, s.rc, s.age, s.art, s.c2 = .72, zf, ribs, list(clear), vault, w, rib, age, art, band
        s.tile = glaze(c, ((-9., .72, band), (.72, .80, band2), (.80, .87, '#e6e2cc'), (zf - .16, zf - .08, band)), s.shell.sh, z0=base, age=age, top=s.shell.zs + 1.4)
        super().__init__(u0, u1, spring, s.tile, d, .3, base, stone('#a8ae9c', .6, .8), name=name)

    def mosaic(s, u, y=106, t='KESSLER ST', w=4.6, cols=108, rows=27, rim=GREEN, **k):
        """station name in mosaic, w metres wide; cols x rows = number of stones, arrow = 'l' or 'r'; see ul_mosaic"""
        h, x, z, m = w * rows / cols, X(u), s.z(y), paint(rim, .2, .1, .6)
        for a, b, c, e in ((-w / 2 - .07, w / 2 + .07, h / 2, h / 2 + .07), (-w / 2 - .07, w / 2 + .07, -h / 2 - .07, -h / 2), (-w / 2 - .07, -w / 2, -h / 2, h / 2), (w / 2, w / 2 + .07, -h / 2, h / 2)):
            s.g.box(x + a, x + b, s.d - .035, s.d, z + c, z + e, m)
        s.picture(ul_mosaic(t, cols, rows, **k), u, y, w, h, out=.012, rough=.28)

    def ad(s, u, y=98, name='fizz', w=1.5, torn=1, under=None, frame='#33443e', flap=True, note=None):
        """advertising frame with an old poster peeling off an older one; name = """
        r, g, d, h, x, z = R(), s.g, s.d, w * 340 / 240, X(u), s.z(y)
        m, b = paint(frame, .4, .6, .7, under='#8a6a3a'), .085
        for a0, a1, c0, c1 in ((-w / 2 - b, w / 2 + b, h / 2, h / 2 + b), (-w / 2 - b, w / 2 + b, -h / 2 - b, -h / 2), (-w / 2 - b, -w / 2, -h / 2, h / 2), (w / 2, w / 2 + b, -h / 2, h / 2)):
            g.box(x + a0, x + a1, d - .09, d, z + c0, z + c1, m)
        for a in (-1, 1):
            for c in (-1, 1):
                g.lathe([(.055, 0), (.045, -.02), (0, -.028)], x + a * (w / 2 + b / 2), d - .09, z + c * (h / 2 + b / 2), brass(), 8, 'y')
        g.quad(x - w / 2, x + w / 2, z - h / 2, z + h / 2, d - .006, flat('#6e6656', .9))
        old = under or r.choice([k for k in ADS if k != name])
        s.picture(ul_ad(old, 1, r.randrange(3)), u, y, w, h, out=.012)
        s.picture(ul_ad(name, torn, r.randrange(4)), u, y, w, h, out=.020)
        if flap:                                                           # a strip that has come loose and curls down
            k, l, q = r.choice([-1, 1]), r.uniform(.35, .6), r.uniform(.16, .30)
            g.sheet(lambda a, t: (x + k * (w / 2 - .03 - a * q * (1 - .4 * t)), d - .03 - .10 * math.sin(t * 2.4), z + h / 2 - .04 - l * t), 2, 6, flat('#d2c8ac', .9))
        if note:
            s.picture(ul_note(note), u + r.uniform(-3, 3), y + 4, .62, .39, rot=r.uniform(-.1, .1), out=.05)

    def enamel(s, u, y, lines, w=1.5, h=.5, bg='#28406a', rot=0., **k):
        """enamel sign screwed to the wall; lines = words or a tuple of lines, arrow = l, r, u"""
        s.picture(ul_enamel(lines, bg, w=int(w * 200), h=int(h * 200), **k), u, y, w, h, rot, .03, .25)

    def map(s, u, y=100, w=2.7, here=0, lamp=True):
        """route map of line 4 in its frame, with a brass lamp above; here = number of this stop (0 Kessler St .. 4 Foundry)"""
        g, x, z, h, d = s.g, X(u), s.z(y), w * 350 / 560, s.d
        m = paint('#2c4a40', .35, .5, .6, under='#8a6a3a')
        for a0, a1, c0, c1 in ((-w / 2 - .09, w / 2 + .09, h / 2, h / 2 + .12), (-w / 2 - .09, w / 2 + .09, -h / 2 - .09, -h / 2), (-w / 2 - .09, -w / 2, -h / 2, h / 2), (w / 2, w / 2 + .09, -h / 2, h / 2)):
            g.box(x + a0, x + a1, d - .10, d, z + c0, z + c1, m)
        s.picture(ul_map(here=here), u, y, w, h, out=.02, rough=.3)
        if lamp:
            g.lathe([(.05, -w * .28), (.06, -w * .27), (.06, w * .27), (.05, w * .28)], x, d - .30, z + h / 2 + .24, brass(), 10, 'x')
            for k in (-1, 1):
                g.tube([(x + k * w * .18, d - .06, z + h / 2 + .10), (x + k * w * .18, d - .22, z + h / 2 + .30), (x + k * w * .18, d - .30, z + h / 2 + .26)], .012, brass(), 5)
            _lamp('AREA', (x, d - .34, z + h / 2 + .16), 30, '#ffd8a0', w * .5, (math.radians(38), 0, 0), .05)

    def plaque(s, u, y=86, kind='bell', r=.42, **k):
        """relief plaque: bell, mill, flood, anchor, ladle; see relief()"""
        relief(s.g, X(u), s.d, s.z(y), kind, r, **k)

    def wash(s, power=95, color='#cfe8d4', y=60):
        """unseen lamps behind the girder that let the tiles glow; done() calls it with s.glow"""
        a, b = max(s.u0, -20), min(s.u1, core.K.W + 20)
        for u in _frange(a, b, 260):
            o = _lamp('AREA', (X(u), s.d - 2.6, s.z(y) + .6), power * min(1., (b - a) / 260), color, 3., size_y=.5)
            geo.aim(o, (X(u), s.d, s.z(y) - 2.1))

    def done(s, glow=95):
        """builds wall, frieze, ledge, pilasters and vault; glow = watts of the unseen lamps that wash the tiles (0 = none)"""
        g, d, sh, T = s.g, s.d, s.shell, s.trim
        for a, b in _spans(s.u0, s.u1, s.clear):
            x0, x1 = X(a), X(b)
            g.quad(x0, x1, s.zf, s.zf + .45, d - .008, frieze(s.art, s.zf))
            g.prism([(d, sh.zs - .20), (d - .06, sh.zs - .20), (d - .10, sh.zs - .13), (d - .10, sh.zs - .08), (d - .20, sh.zs + .02), (d - .20, sh.zs + .09), (d, sh.zs + .12)][::-1], x0, x1, T)
            g.box(x0, x1, d - .03, d, .80, .87, paint('#d8d4b8', .22, .1, .6))
            g.box(x0, x1, d - .05, d, s.base, s.base + .16, stone('#4a524c', .7, .9))
        if s.vault:
            sh.skin(g, X(s.u0), X(s.u1), s.tile)
        m = glaze(s.rc, (), sh.sh, .62, .30, s.age, s.base, sh.zs + 1.2, lost=0., vary=.10, offset=0., rough=.3)
        dk = glaze(s.c2, (), sh.sh, .30, .15, .5, s.base, lost=0., vary=.2)
        for u in s.ribs:
            x, w = X(u), s.rw
            if s.vault:
                sh.rib(g, x, w, .17, m)
                sh.rib(g, x, w * .34, .20, dk, y1=s.top - 6)
            else:
                g.box(x - w / 2, x + w / 2, d - .17, d, s.base, sh.zs - .1, m)
            g.box(x - w * .17, x + w * .17, d - .20, d - .17, .95, sh.zs - .75, dk)
            g.box(x - w / 2 - .07, x + w / 2 + .07, d - .26, d, s.base, .30, stone('#5c645c', .6, .9))
            g.box(x - w / 2 - .05, x + w / 2 + .05, d - .24, d, sh.zs - .42, sh.zs - .30, T)
            g.box(x - w / 2 - .10, x + w / 2 + .10, d - .30, d, sh.zs - .06, sh.zs + .14, T)
            g.slab([(x - w * .5, sh.zs - .30), (x + w * .5, sh.zs - .30), (x + w * .5 + .09, sh.zs - .06), (x - w * .5 - .09, sh.zs - .06)], d - .25, d, T)
            relief(g, x, d - .24, sh.zs - .56, 'bell', .15)
        ob = super().done()
        if glow:
            s.wash(glow)
        return ob


Station.ad.__doc__ += ', '.join(ADS)


# ------------------------------------------------------------------------------------------------- floor, track
@cached
def ballast(c='#5e605c', wet=.3):
    """crushed stone of the track, black with oil between the rails"""
    s = Sh('ballast')
    uv, base = s.uv(), lin(c)
    d1, r = s.voronoi(uv, 13.), s.xyz(s.voronoi(uv, 13., out=1))[0]
    n = s.noise(uv, 1.1, 5, .6)
    col = s.mix(r, [x * .45 for x in base], [min(1, x * 1.55) for x in base])
    col = s.mix(s.mul(s.gt(r, .9), .5), col, lin('#8a6a50'))
    col = s.mix(s.smooth(d1, .25, .62), col, lin('#0c1010'))
    col = s.mix(s.mul(s.smooth(n, .42, .66), .6), col, s.times(col, (.42, .46, .46)))
    w = s.smooth(n, .74 - wet * .3, .76 - wet * .3)
    col = s.mix(s.mul(w, .75), col, lin('#0e1616'))
    return s.pbr(col, s.mixf(w, .9, .06), normal=s.bump(s.mul(s.sub(1., d1), s.inv(w)), .9, .05))


def rail(g, x0, x1, d, z, shine='#cfd8da'):
    """one rail: rusty web, polished head (it still shines because number 9 still runs)"""
    web = metal('#5a4a42', .6, .7, .7)
    g.prism([(d - .075, z), (d + .075, z), (d + .075, z + .012), (d + .012, z + .035), (d + .012, z + .11), (d - .012, z + .11), (d - .012, z + .035), (d - .075, z + .012)], x0, x1, web)
    g.prism([(d - .036, z + .11), (d + .036, z + .11), (d + .036, z + .145), (d + .024, z + .155), (d - .024, z + .155), (d - .036, z + .145)], x0, x1, flat(shine, .20, .9))


def track(K, u0=None, u1=None, d=2.9, z=-.62, gauge=1.42, third=True, junk=1., bed=None, back=None, front=None, wet=.3, name='track'):
    """a track along the picture: ballast, worn sleepers, two shining rails, the covered third rail behind; d = middle of the track, z = top of the ballast in metres. bed=False leaves out the ballast"""
    a, b = st.ends(K)
    x0, x1, r = X(a if u0 is None else u0), X(b if u1 is None else u1), R()
    g = G(name)
    if bed is not False:
        g.box(x0, x1, d - 2.4 if front is None else front, d + 1.5 if back is None else back, z - .3, z, bed or ballast(wet=wet))
    sl = wood('#4e4038', .5, .9, .9, along='y', tone=.6)
    ir = metal('#4a3c36', .6, .8, .8)
    x = x0 + r.uniform(0, .5)
    while x < x1:
        q = r.uniform(-.04, .04)
        if r.random() > .05:
            g.box(x - .125, x + .125, d - 1.22 + q, d + 1.22 + q, z - .1, z + r.uniform(.012, .035), sl)
            for k in (-1, 1):
                g.box(x - .10, x + .10, d + k * gauge / 2 - .15, d + k * gauge / 2 + .15, z + .02, z + .045, ir)
        x += r.uniform(.58, .70)
    for k in (-1, 1):
        rail(g, x0, x1, d + k * gauge / 2, z + .045)
        x = x0 + r.uniform(1, 4)
        while x < x1:                                                       # fish plates at the joints
            g.box(x - .22, x + .22, d + k * gauge / 2 - .034, d + k * gauge / 2 + .034, z + .075, z + .135, ir)
            x += r.uniform(5, 8)
    if third:
        t = d + gauge / 2 + .48
        rail(g, x0, x1, t, z + .10, '#a8a49c')
        g.box(x0, x1, t + .10, t + .14, z + .10, z + .34, wood('#6a5a40', .6, .8, .8))
        x = x0 + .4
        while x < x1:
            g.lathe([(.07, 0), (.05, .03), (.065, .05), (.05, .08), (.06, .10)], x, t, z, paint('#7a3a2c', .3, .2, .7), 8)
            x += 2.4
    g.build()
    q = G('stones noink')
    st_ = [flat(c, .9) for c in ('#6e706a', '#4c4e4c', '#86827a')]
    for _ in range(int((x1 - x0) * 5)):
        s_ = r.uniform(.02, .055)
        q.rbox(r.uniform(x0, x1), d + r.uniform(-1.3, 1.3), z - .01, s_ * 1.5, s_ * 1.4, s_, r.uniform(0, 3), r.choice(st_))
    q.build()
    if junk:
        _junk(x0, x1, d - .45, d + .5, z, int((x1 - x0) * .35 * junk))


def _junk(x0, x1, d0, d1, z, n):
    """what falls off a platform in many years"""
    r, g = R(), G('junk')
    for _ in range(n):
        x, d, a, k = r.uniform(x0, x1), r.uniform(d0, d1), r.uniform(0, 3.1), r.randrange(6)
        if k == 0:
            c, q = paint(r.choice(['#a83a34', '#c8a84a', '#4a7a6a', '#b8b4a8']), .3, .5, .6), (math.cos(a) * .06, math.sin(a) * .06)
            g.rod((x - q[0], d - q[1], z + .035), (x + q[0], d + q[1], z + .035), .033, c, 9)
        elif k == 1:
            g.rod((x - .09 * math.cos(a), d - .09 * math.sin(a), z + .035), (x + .05 * math.cos(a), d + .05 * math.sin(a), z + .035), .035, flat('#2f5a44', .15, .6), 8)
            g.rod((x + .05 * math.cos(a), d + .05 * math.sin(a), z + .035), (x + .13 * math.cos(a), d + .13 * math.sin(a), z + .035), .014, flat('#2f5a44', .15, .6), 6)
        elif k == 2:
            g.rbox(x, d, z + .012, .30, .21, .012, a, flat(r.choice(['#b8b098', '#a8a492', '#c8bca0']), .9))
        elif k == 3:                                                        # a single shoe
            n0 = len(g.v)
            m = flat(r.choice(['#3a2a24', '#5a3a28', '#7a2a30']), .4)
            g.slab([(x - .13, z), (x + .13, z), (x + .135, z + .035), (x + .06, z + .055), (x - .02, z + .10), (x - .12, z + .11)], d - .045, d + .045, m)
            g.turn(a, x, d, n0)
        elif k == 4:
            g.lathe([(.09, 0), (.12, .02), (.11, .16), (.10, .16), (.09, .03)], x, d, z, metal('#7a828a', .4, .6, .6), 10)
        else:
            g.rbox(x, d, z, .16, .11, .06, a, flat(r.choice(['#c84a3a', '#e0d8c0', '#3a6a8a']), .7))
    g.build()


def platform(K, u0=None, u1=None, edge=0., pit=True, line='#c8a040', floor=None, coping='#949c90', wet=.34, **k):
    """station floor in big worn slabs with its coping and a tired yellow line; behind the edge (d = edge) lies the track pit. Other arguments go to track(); pit=False: floor up to d = edge only"""
    a, b = st.ends(K)
    a, b = a if u0 is None else u0, b if u1 is None else u1
    x0, x1 = X(a), X(b)
    g = G('platform')
    g.box(x0, x1, D(404), edge - .50, -.3, 0, floor or slabfloor(wet=wet))
    if pit:
        g.box(x0, x1, edge - .496, edge + .03, -.10, .014, stone(coping, .55, .9, blocks=(1.5, 9.), speck=.35))
        g.box(x0, x1, edge - .02, edge + .3, -.9, -.11, concrete('#4c5450'))
        g.build()
        q = G('line noink flat')
        q.quadz(x0, x1, edge - .86, edge - .60, .003, st.line_paint(line, .62))
        q.build()
        track(K, a, b, front=edge + .2, **k)
    else:
        g.box(x0, x1, edge - .496, edge + .4, -.3, 0, floor or slabfloor(wet=wet))
        g.build()


def columns(K, us, d=-.28, y=40, c='#3c6456', w=.40, sign='KESSLER ST', c2=None, tag=True):
    """riveted steel columns on the platform with their name plates; y = line where they meet the girder, sign None = no plates"""
    r = R()
    m, dk = steelwork(c), steelwork(c2 or shade(c, -.28), .8)
    z1 = Z(y, d)
    for i, u in enumerate(us):
        g, x = G('column'), X(u)
        f = d - w * .5                                                      # front face of the front flange
        g.box(x - w / 2, x + w / 2, f, f + .035, 0, z1, m)
        g.box(x - w / 2, x + w / 2, d + w * .5 - .035, d + w * .5, 0, z1, m)
        g.box(x - .05, x + .05, f + .035, d + w * .5 - .035, 0, z1, dk)
        for k in (-1, 1):
            g.box(x + k * w * .27 - .045, x + k * w * .27 + .045, f - .016, f, .0, z1, m)
        g.box(x - w / 2 - .02, x + w / 2 + .02, f - .022, f, .03, .85, dk)
        g.box(x - w / 2 - .13, x + w / 2 + .13, f - .13, d + w / 2 + .1, 0, .055, dk)
        g.slab([(x - w / 2, z1 - .75), (x + w / 2, z1 - .75), (x + w / 2 + .55, z1), (x - w / 2 - .55, z1)], f - .03, f - .004, m)     # gusset
        for k in (-1, 1):
            g.box(x + k * (w / 2 + .09) - .035, x + k * (w / 2 + .09) + .035, f - .115, f + .02, .055, .30, dk)
        pts = [(x + k * w * .27, f - .016, z) for k in (-1, 1) for z in _frange(1.0, z1 - .85, .165)]
        pts += [(x + k * w * .40, f - .022, z) for k in (-1, 1) for z in _frange(.12, .82, .14)]
        for j in range(5):
            for k in (-1, 1):
                pts.append((x + k * (.09 + j * (w / 2 + .32) / 4), f - .03, z1 - .08))
                if j < 4:
                    pts.append((x + k * (w / 2 + .08 + j * .10), f - .03, z1 - .55 + j * .13))
        rivets(g, pts, .030, steelwork(shade(c, .12), .7))
        if tag:
            for z, l in ((2.55, 1),):
                g.box(x - .075, x + .075, f - .03, f - .016, z, z + .20, flat('#d8d4bc', .4))
                geo.text(str(int(u / 60) + 11), x, z + .10, .11, flat('#22282a'), 'BebasNeue-Regular.ttf', f - .034, .002, 0, name='number sharp')
        g.build()
        if sign:
            t = r.uniform(-.02, .02)
            geo.card(ul_enamel(sign, '#28406a' if i % 2 == 0 else '#2c5c4c', w=260, h=70, chips=.3 + .4 * (i % 2), seed=i), x, Z(102, f), 1.05, .285, f - .06, .25, rot=t, name='plate solid sharp')


def girder(K, u0=None, u1=None, y0=20, y1=42, d=-.28, c='#3c6456', cables=True, hooks=True):
    """riveted girder over the columns, with stiffeners, pipes and cables; y0, y1 = its upper and lower line"""
    a, b = st.ends(K)
    a, b, r = a if u0 is None else u0, b if u1 is None else u1, R()
    x0, x1, z0, z1, m, dk = X(a), X(b), Z(y1, d - .2), Z(y0, d - .2), steelwork(c), steelwork(shade(c, -.25), .8)
    f = d - .06
    g = G('girder')
    g.box(x0, x1, f, f + .03, z0, z1, m)
    g.box(x0, x1, d - .20, d + .20, z0, z0 + .045, m)
    g.box(x0, x1, d - .20, d + .20, z1 - .045, z1, m)
    for z in (z0 + .045, z1 - .165):
        g.box(x0, x1, f - .022, f, z, z + .12, dk)
    pts = [(x, f - .022, z) for x in _frange(x0, x1, .19) for z in (z0 + .105, z1 - .105)]
    for x in _frange(x0, x1, 1.45):
        g.box(x - .05, x + .05, f - .10, f, z0 + .045, z1 - .045, m)
        pts += [(x + k * .09, f - .004, z) for k in (-1, 1) for z in _frange(z0 + .22, z1 - .22, .14)]
    rivets(g, pts, .030, steelwork(shade(c, .12), .7), 6)
    if cables:
        for k, (q, rr, c_) in enumerate(((.10, .032, '#7a4a34'), (.20, .022, '#22242a'), (.265, .018, '#5a5e58'))):
            y = d - .24 - .01 * k
            g.tube([(x0, y, z0 - q), (x1, y, z0 - q)], rr, metal(c_, .5, .5, .7) if k == 0 else rubber() if k == 1 else metal(c_, .4, .3, .5), 7, False)
        for x in _frange(x0, x1, 2.1):
            g.box(x - .025, x + .025, d - .30, d - .20, z0 - .31, z0 + .01, dk)
            g.box(x - .045, x + .045, d - .285, d - .21, z0 - .155, z0 - .05, iron())
    if hooks:
        for x in _frange(x0, x1, 3.7):
            x += r.uniform(-.6, .6)
            g.tube([(x, d - .24, z0), (x, d - .24, z0 - .42), (x + .05, d - .24, z0 - .48), (x + .08, d - .24, z0 - .42)], .010, iron(), 5)
    g.build()


# ------------------------------------------------------------------------------------------------- things on the platform
def hangsign(K, name, u, y=66, t='TO TRAINS', w=2.3, h=.44, bg='#28406a', arrow='r', d=-.28, top=42, amp=1.6, chains=True):
    """enamel sign on two chains under the girder; it swings a little. y = its middle line, top = line where the chains end"""
    x, z, zt = X(u), Z(y, d), Z(top, d)
    with grab() as o:
        g = G('hangsign')
        m = paint(shade(bg, -.45), .4, .5, .6)
        for a0, a1, c0, c1 in ((-w / 2 - .04, w / 2 + .04, h / 2, h / 2 + .05), (-w / 2 - .04, w / 2 + .04, -h / 2 - .05, -h / 2), (-w / 2 - .04, -w / 2, -h / 2, h / 2), (w / 2, w / 2 + .04, -h / 2, h / 2)):
            g.box(x + a0, x + a1, d - .04, d + .04, z + c0, z + c1, m)
        g.box(x - w / 2, x + w / 2, d - .02, d + .02, z - h / 2, z + h / 2, m)
        for k in (-1, 1):
            q, n = x + k * w * .38, max(2, int((zt - z - h / 2) / .075))
            for i in range(n):
                c = z + h / 2 + .05 + (zt - z - h / 2 - .05) * (i + .5) / n
                g.lathe([(.028, -.006), (.028, .006), (.016, .006), (.016, -.006), (.028, -.006)], q, d, c, iron(), 8, 'y' if i % 2 else 'x')
        g.build()
        geo.card(ul_enamel(t, bg, w=int(w * 200), h=int(h * 200), arrow=arrow, chips=.35), x, z, w, h, d - .026, .25, name='hangsign solid sharp')
    K.sprite(name, 'sway', u, top, o, amp=amp, speed=.6)


def clock(K, u, y=70, r=.40, time=(11, 58), d=-.34, top=42, note=True, lit=.35):
    """round platform clock on a bracket under the girder. It stopped at two minutes to twelve; somebody has hung up a card: RIGHT TWICE A DAY"""
    x, z, f = X(u), Z(y, d), d - .10
    g, m = G('clock sharp'), steelwork('#2f5a4c')
    g.lathe([(r * 1.16, .10), (r * 1.20, .02), (r * 1.20, -.06), (r * 1.10, -.10), (r * 1.02, -.10), (r * 1.0, -.07)], x, d, z, m, 32, 'y')
    g.lathe([(0, -.068), (r * 1.02, -.068)], x, d, z, emit('#f4ead0', lit, 1.1) if lit else flat('#e8e0c8', .3), 32, 'y')
    ink = flat('#1a1c20', .5)
    y_ = d - .073
    for k in range(60):
        a, h = k * math.pi / 30, .05 if k % 5 else .15
        c, q, hw = math.cos(a), math.sin(a), .010 if k % 5 else .022
        p = lambda t, e: (x + r * (.95 - t) * q + e * c, y_, z + r * (.95 - t) * c - e * q)
        g.poly([p(h, -hw), p(h, hw), p(0, hw), p(0, -hw)], ink)
    for a, l, hw in ((math.pi * 2 * ((time[0] % 12) + time[1] / 60) / 12, .56, .024), (math.pi * 2 * time[1] / 60, .84, .016)):
        c, q = math.cos(a), math.sin(a)
        p = lambda t, e: (x + r * t * q + e * c, y_ - .006 - hw * .2, z + r * t * c - e * q)
        g.poly([p(-.16, -hw), p(-.16, hw), p(l * .8, hw), p(l, 0), p(l * .8, -hw)], ink)
    g.lathe([(.035, 0), (0, -.02)], x, y_ - .012, z, brass(), 8, 'y')
    for k in (-1, 1):
        g.rod((x + k * r * .5, d, z + r * 1.05), (x + k * r * .5, d, Z(top, d)), .022, iron(), 6)
    g.lathe([(.06, 0), (.10, .05), (.03, .12), (0, .20)], x, d, z + r * 1.18, brass(), 10)
    g.build()
    if note:
        g = G('string noink')
        for k in (-1, 1):
            g.rod((x + k * .20, f - .02, z - r * 1.32), (x + k * .10, f - .01, z - r * 1.02), .004, flat('#c8b890'), 4)
        g.build()
        geo.card(ul_note(('RIGHT TWICE', 'A DAY'), '#cbb084', w=210, h=100), x, z - r * 1.32 - .13, .56, .27, f - .025, rot=.05, name='note solid sharp')
    if lit:
        K.glow(u, y, 20, '#ffe8b8', .08)


def bench(g, u, y=217, w=2.3, back='#6a4030', name='KESSLER ST'):
    """long oak platform bench on iron ends, its back towards the track, with a brass plate"""
    x, f = X(u), D(y)
    m, I = wood(back, .6, .45, .6), paint('#26302e', .4, .5, .6)
    for k in range(5):
        g.box(x - w / 2, x + w / 2, f + .02 + k * .10, f + .10 + k * .10, .43, .465, m)
    for k in range(4):
        g.box(x - w / 2, x + w / 2, f + .53 + k * .02, f + .56 + k * .02, .52 + k * .125, .63 + k * .125, m)
    n = max(2, round(w / 1.1) + 1)
    for i in range(n):
        a = x - w / 2 + .06 + (w - .12) * i / (n - 1)
        g.box(a - .025, a + .025, f + .02, f + .54, .37, .43, I)
        g.tube([(a, f + .05, 0), (a, f + .09, .22), (a, f + .04, .40)], .026, I, 6)
        g.tube([(a, f + .60, 0), (a, f + .50, .24), (a, f + .55, .52), (a, f + .62, 1.06)], .026, I, 6)
        g.tube([(a, f + .56, .72), (a, f + .30, .70), (a, f + .06, .68), (a, f + .04, .58), (a, f + .05, .44)], .020, I, 6)
    g.box(x - .34, x + .34, f + .575, f + .585, .80, .94, brass())
    geo.text(name, x, .87, .075, flat('#3a2a1c'), 'BebasNeue-Regular.ttf', f + .565, .002, 0, name='brass sharp', width=.6)


def scales(g, u, y=217, c='#8a2a2c'):
    """penny weighing machine of cast iron: YOUR WEIGHT 1c. NO COMMENT"""
    x, f = X(u), D(y)
    m, B = paint(c, .3, .5, .6, under='#c8b48a'), brass()
    d = f + .30
    g.box(x - .24, x + .24, f, f + .60, 0, .10, paint('#2a2e30', .4, .5, .7))
    g.box(x - .19, x + .19, f + .03, f + .34, .10, .115, rubber())
    g.lathe([(.17, .10), (.15, .20), (.10, .30), (.085, .95), (.12, 1.02), (.12, 1.06)], x, d + .16, 0, m, 14)
    g.lathe([(.30, .10), (.32, 0), (.30, -.10), (.265, -.11), (.255, -.09)], x, d + .16, 1.40, m, 24, 'y')
    g.lathe([(0, -.085), (.26, -.085)], x, d + .16, 1.40, emit('#f4ead0', .15, .9), 24, 'y')
    for k in range(24):
        a = -2.4 + k * 4.8 / 23
        g.poly([(x + q * math.sin(a) + e * math.cos(a), d + .07, 1.40 + q * math.cos(a) - e * math.sin(a)) for q, e in ((.19, -.004), (.19, .004), (.235, .004), (.235, -.004))], flat('#22242a'))
    g.poly([(x + q * math.sin(.7) + e * math.cos(.7), d + .064, 1.40 + q * math.cos(.7) - e * math.sin(.7)) for q, e in ((-.05, -.012), (-.05, .012), (.20, .002), (.20, -.002))], flat('#c8302e'))
    g.lathe([(.05, 0), (.10, .04), (.04, .10), (0, .16)], x, d + .16, 1.70, B, 10)
    g.box(x - .05, x + .05, d + .02, d + .06, 1.0, 1.08, B)
    geo.card(ul_enamel(('YOUR WEIGHT 1c', 'NO COMMENT'), '#e4dcc0', '#8a2a2c', w=200, h=84, chips=.2), x, .72, .42, .18, d + .055, .3, name='scales solid sharp')


def handcar(g, u, d=2.9, z=-.46, c='#b8883a', load=True):
    """pump trolley on the rails with its two-man lever; the Moles fetch their shopping with it. z = height of the rail heads"""
    x = X(u)
    m, I, W = paint(c, .5, .6, .7), iron(), wood('#8a6a48', .6, .7, .7)
    for a in (-1, 1):
        for b in (-1, 1):
            g.lathe([(.20, -.06), (.20, .02), (.225, .02), (.225, .05), (.06, .05), (.05, .08), (0, .08)][::-1], x + a * .62, d + b * .71, z + .20, I, 18, 'y')
    g.box(x - 1.05, x + 1.05, d - .60, d + .60, z + .30, z + .38, m)
    for k in range(8):
        g.box(x - 1.10 + k * .275, x - 1.10 + k * .275 + .262, d - .66, d + .66, z + .38, z + .42, W)
    for b in (-1, 1):
        g.tube([(x - .30, d + b * .18, z + .42), (x, d + b * .06, z + 1.25)], .032, m, 7)
        g.tube([(x + .30, d + b * .18, z + .42), (x, d + b * .06, z + 1.25)], .032, m, 7)
    t = .24
    g.rod((x - .85 * math.cos(t), d, z + 1.25 + .85 * math.sin(t)), (x + .85 * math.cos(t), d, z + 1.25 - .85 * math.sin(t)), .034, I, 8)
    for k in (-1, 1):
        a, h = x + k * .85 * math.cos(t), z + 1.25 - k * .85 * math.sin(t)
        g.rod((a, d - .34, h), (a, d + .34, h), .026, W, 8)
    if load:
        r = R()
        st.crates(g, u - 20, SY(z + .42, d + .1), 1, d + .1, z + .42) if False else None
        g.box(x + .42, x + .98, d - .42, d + .1, z + .42, z + .74, wood('#a8824e', .6, .8, .6))
        for k in range(9):
            q = r.choice(['#c8402e', '#d88a30', '#6a9a3a', '#b8a03a'])
            g.ball(x + .50 + (k % 3) * .19, d - .30 + (k // 3) * .18, z + .76, .075, flat(q, .5), 8)
        g.lathe([(.13, 0), (.15, .02), (.15, .34), (.09, .38), (.09, .42), (0, .42)], x - .72, d - .2, z + .42, metal('#8a949a', .35, .2, .5), 14)


def _planter(g, x, d, z, w, m):
    g.box(x - w / 2, x + w / 2, d - .13, d + .13, z, z + .2, m)


def sheet_station(K):
    """the far wall of Kessler St with the track in front of it"""
    dark(K)
    s = Station(-20, 660, ribs=(-14, 148, 388, 628))
    s.ad(52, 100, 'sea', torn=1)
    s.plaque(102, 86, 'bell')
    s.ad(190, 98, 'fizz', torn=1)
    s.mosaic(274, 100)
    s.map(444, 100)
    s.plaque(505, 88, 'mill')
    s.ad(560, 98, 'dance', torn=2)
    s.enamel(596, 128, ('WAIT FOR THE BELL,', 'THEN STEP'), 1.3, .44, GREEN) if False else None
    s.done()
    platform(K)
    girder(K)
    columns(K, (120, 360, 600))
    tube(K, 'tube1', 60, 60, top=42)
    tube(K, 'tube2', 240, 60, 'flicker', top=42)
    tube(K, 'tube3', 470, 60, 'fallen', top=42)
    clock(K, 320, 72)
    hangsign(K, 'trains', 540, 64)
    g = G('platform things')
    bench(g, 230)
    scales(g, 322)
    handcar(g, 510)
    g.build()
    bulbstring(K, 'warm', ((366, 66), (420, 58), (482, 64), (594, 58)), colors=('#ffc870', '#ffb050', '#ffe0a0'))
    cage(K, 'mole1', 410, 128, top=60, sway=2.)
    pool(K, 430, 256, 80, 330)
    person('towna', X(90), D(250))
    person('townb', X(410), D(300), flip=True)
    show(K)


# ================================================================================================= tunnel
class Tunnel(Face):
    """running tunnel seen from inside: wall and vault in one, with its rings; all methods of Face work too. Call done() last.
    kind = concrete, brick, iron (cast segments); ring = metres between two ribs (0 = none); d = metres behind the wall line"""

    def __init__(s, u0, u1, kind='concrete', d=2.5, base=0., spring=94, a=6., b=None, c=None, ring=None, age=.75, wet=.35, lime=.35, clear=(), ribc=None, name='tunnel'):
        s.shell, s.kind, s.age, s.clear = Shell(d, Z(spring, d), a, b, base), kind, age, list(clear)
        s.ring = dict(concrete=2.9, brick=5.2, iron=0.)[kind] if ring is None else ring
        s.lin = lining(kind, c, s.shell.sh, base, age, 1.25, wet, lime)
        s.ribm = lining('concrete', ribc or dict(concrete='#aab2a8', brick='#8a6a58', iron='#8a9894')[kind], s.shell.sh, base, age * .8, lime=0.) if kind != 'brick' else brick('#94604c', '#7c4a3e', '#5e554e', grime=.9)
        super().__init__(u0, u1, spring, s.lin, d, .45, base, stone('#8a908a', .7, .9), name=name)

    def wallat(s, y, out=0.):
        """(depth, height) in metres of the wall or vault at screen line y; out = metres in front of it"""
        return s.shell.at(y, out)

    def cables(s, u0, u1, y=124, n=4, step=1.7, sag=.05, gap=.11):
        """cables in iron brackets along the wall, tired and hanging through; y = line of the lowest"""
        g, r, d = s.g, R(), s.d
        x0, x1, z = X(u0), X(u1), s.z(y)
        C = [rubber(), flat('#3a3036', .6), flat('#4a4a44', .6), flat('#5a2c26', .5)]
        k = max(1, round((x1 - x0) / step))
        xs = [x0 + (x1 - x0) * i / k for i in range(k + 1)]
        for i in range(n):
            q, zi, c, w = d - .10 - .05 * (i % 2), z + i * gap, C[i % 4], r.choice([.020, .026, .033])
            pts = []
            for a, b in zip(xs, xs[1:]):
                e = sag * r.uniform(.3, 1.8)
                pts += [(a + (b - a) * t / 5, q, zi + w - e * 4 * (t / 5) * (1 - t / 5)) for t in range(5)]
            g.tube(pts + [(xs[-1], q, zi + w)], w, c, 6, False)
        for x in xs:
            g.box(x - .025, x + .025, d - .05, d, z - .10, z + n * gap + .04, iron())
            for i in range(n):
                g.box(x - .02, x + .02, d - .20, d - .02, z + i * gap - .022, z + i * gap, iron())

    def pipe_(s, K, name, u0, u1, y=94, r=.12, out=.24, c='#7a6a5a', valves=(), leaks=(), step=3.1, c2='#c8b48a'):
        """steam pipe along the wall with flanges, straps, red wheel valves (x) and leaks (x) that hiss and drip"""
        g, (d, z) = s.g, s.wallat(y, out)
        m, x0, x1 = metal(c, .55, .55, .7, .4), X(u0), X(u1)
        g.tube([(x0, d, z), (x1, d, z)], r, m, 12, False)
        x = x0 + step * .4
        while x < x1:
            for k in (-.03, .03):
                g.lathe([(r, k - .018), (r + .055, k - .018), (r + .055, k + .018), (r, k + .018)], x, d, z, m, 14, 'x')
            for j in range(6):
                a = j * math.pi / 3 + .3
                g.rod((x - .06, d + (r + .032) * math.cos(a), z + (r + .032) * math.sin(a)), (x + .06, d + (r + .032) * math.cos(a), z + (r + .032) * math.sin(a)), .012, steel(), 5)
            g.box(x + step * .48, x + step * .48 + .05, d - r * .5, s.d + .3, z - r - .05, z - r, iron())
            g.tube([(x + step * .48 + .025, d + (r + .01) * math.cos(a), z + (r + .01) * math.sin(a)) for a in _frange(2.0, 7.2, .5)], .014, iron(), 5)
            x += step
        for u in valves:
            x, q = X(u), paint('#b8302a', .35, .3, .5)
            g.lathe([(r * 1.25, -.12), (r * 1.3, -.08), (r * 1.3, .08), (r * 1.25, .12)], x, d, z, m, 14, 'x')
            g.rod((x, d - r, z), (x, d - r - .20, z), .022, steel(), 6)
            wheel(g, x, d - r - .19, z, .17, q)
        for u in leaks:
            x = X(u)
            g.tube([(x + math.cos(a) * .0, d + (r + .012) * math.cos(a), z + (r + .012) * math.sin(a)) for a in _frange(0, 6.5, .5)], .035, cloth('#a8a08a'), 6)          # wound with rags
            K.add_ambient('steam', u, SY(z, d) - 3, rate=4)
            K.add_ambient('drip', u + 5, SY(z - r, d), rate=1.2)

    def plate(s, u, y=150, t='T3-01', w=.62):
        """distance plate; enamel, chipped"""
        s.picture(ul_plate(t), u, y, w, w * .45, R().uniform(-.03, .03), .03, .3)

    def refuge(s, K, u, n='17', w=1.15, h=1.75, inside=None, white=True, power=20):
        """refuge niche in the wall with its round number above; white = whitewashed edge. inside: None (dark), candles, bed (somebody sleeps there), books, shrine (candles before a brass plate of 1931)"""
        g, x, d, hw, r = s.g, X(u), s.d, w / 2, R()
        zs, b = s.base + h, s.base
        s.holes.append((x - hw, x + hw, b, zs + hw * .9))
        s.clear.append((u - U(hw) - 11, u + U(hw) + 11))
        _spandrels(g, x, hw, zs, hw * .9, d, s.lin)
        e = stone('#c8ccbc' if white else '#7c847e', .8, .9)
        for sd in (-1, 1):
            g.box(*sorted((x + sd * hw, x + sd * (hw + .15))), d - .03, d + .1, b, zs, e)
        pts = [(x + math.cos(a) * hw, zs + math.sin(a) * hw * .9) for a in (math.pi * k / 14 for k in range(15))]
        out = [(x + math.cos(a) * (hw + .15), zs + math.sin(a) * (hw * .9 + .15)) for a in (math.pi * k / 14 for k in range(15))]
        for i in range(14):
            g.slab([pts[i], out[i], out[i + 1], pts[i + 1]], d - .03, d + .1, e)
        q = d + .75
        lit = inside in ('candles', 'shrine', 'books', 'bed')
        g.box(x - hw - .1, x + hw + .1, q, q + .1, b, zs + hw, brick('#6a4a40', '#54382f', '#4a423e', grime=.9))
        g.box(x - hw - .1, x + hw + .1, d, q, b - .02, b + .01, s.trim)
        if inside == 'shrine':
            g.box(x - hw, x + hw, q - .42, q, b + .78, b + .84, stone('#a8a898', .5, .7))
            g.box(x - hw + .08, x + hw - .08, q - .36, q, b, b + .78, stone('#7a7e74', .7, .9))
            g.box(x - .30, x + .30, q - .06, q - .02, b + 1.22, b + 1.66, gold(.12))
            geo.text('1931', x, b + 1.52, .13, flat('#3a2a18'), 'Limelight-Regular.ttf', q - .066, .002, 0, name='shrine sharp')
            for k in range(3):
                g.box(x - .22, x + .22 - .05 * k, q - .064, q - .06, b + 1.28 + k * .055, b + 1.296 + k * .055, flat('#5a4420'))
            pottery(g, x - .36, q - .2, b + .84, .06, 'flowers')
            candles(K, u + U(.12), z=b + .84, d=q - .24, n=4, power=power)
        elif inside == 'candles':
            candles(K, u, z=b, d=q - .35, n=5, power=power)
        elif inside == 'books':
            for k in range(4):
                shelf(g, x - hw, x + hw, b + .35 + k * .42, q, (('books', ''), ('books', ''), ('books', ''), ('jar', '#c89a40')), .24, .01, brackets=False)
            candles(K, u - 6, z=b, d=d + .15, n=2, power=power)
        elif inside == 'bed':
            g.box(x - hw, x + hw, q - .7, q, b + .30, b + .42, patchwork(size=.18))
            g.box(x - hw, x + hw, q - .7, q - .66, b, b + .30, wood('#6a4a34'))
            g.sheet(lambda s_, t: (x - hw + .05 + s_ * (w - .4), q - .68 + t * .6, b + .43 + (.16 + .04 * math.sin(s_ * 8)) * math.sin(math.pi * min(1, .1 + t * .85))), 10, 5, cloth('#a8433c', '#d8c890', .09))
            g.ball(x + hw - .22, q - .35, b + .52, .13, cloth('#d8d0b8'), 9, rz=.07)
            g.ball(x + hw - .24, q - .42, b + .60, .095, flat('#8a5a40'), 9)
            candles(K, u - U(hw) + 5, z=b + 1.0, d=q - .12, n=1, power=power)
        if n:
            s.picture(ul_plate(str(n), w=100, h=100, round_=True), u, SY(zs + hw * .9 + .42, d), .44, .44, out=.035, rough=.3)

    def mouth(s, K, u, w=3.8, y=140, rise=1.55, **k):
        """side tunnel that leads away into darkness, a lamp far down; w metres wide, y = line where its arch starts (the whole arch must stay below the line `spring`). Other arguments: see bore()"""
        x, hw, d = X(u), w / 2, s.d
        zs = s.z(y)
        s.holes.append((x - hw, x + hw, s.base, zs + rise))
        _spandrels(s.g, x, hw, zs, rise, d, s.lin)
        s.clear.append((u - U(hw) - 10, u + U(hw) + 10))
        voussoirs(s.g, x, zs, hw, rise, .34, d - .06, d + .2, stone('#7e867e', .7, .9), 17, stone('#98a096', .6, .8), s.base)
        bore(K, u, SY(s.base, d), hw, zs - s.base, rise, d + .1, kind=s.kind, **k)

    def leak(s, K, u, y0=30, y1=190, w=.9):
        """place where water has run down the wall for fifty years: lime, moss, drops"""
        for y in (y0 + (y1 - y0) * .3, y0 + (y1 - y0) * .72):
            if s.shell.ang(y) <= 0:
                s.picture(art2d.stain(R().randrange(9), 'moss' if y > 120 else 'drip'), u, y, w, X(y1 - y0) * .5, out=.012, rough=.35, name='stain noink')
        K.add_ambient('drip', u, y0 + 8, rate=1.5)

    def wash(s, power=80, color='#b8ccd2', y=100):
        """unseen lamps that let the wall and the foot of the vault stand out from the dark; done() calls it"""
        Station.wash(s, power, color, y)

    def done(s, glow=80):
        """builds wall, vault and ribs; glow = watts of the unseen lamps that wash the wall (0 = none)"""
        g, sh, x0, x1 = s.g, s.shell, X(s.u0), X(s.u1)
        sh.skin(g, x0, x1, s.lin)
        if s.ring:
            x = (math.floor(x0 / s.ring) + .5) * s.ring
            while x < x1:
                if x > x0 + .3 and not any(a < U(x) < b for a, b in s.clear):
                    w = .42 if s.kind == 'concrete' else .58
                    sh.rib(g, x, w, .16, s.ribm)
                    if s.kind == 'concrete':
                        rivets(g, [(x + k * .13, s.d - .16, z) for k in (-1, 1) for z in _frange(s.base + .2, sh.zs, .55)], .03, iron(), 6)
                    g.box(x - w / 2 - .06, x + w / 2 + .06, s.d - .24, s.d, s.base, s.base + .28, s.trim)
                x += s.ring
        elif s.kind == 'iron':                                                 # flanges of the cast rings
            for x in _frange(x0, x1, 1.25):
                sh.rib(g, x, .07, .10, s.ribm, n=14)
        a = SY(s.base, s.d)
        for p, q in _spans(s.u0, s.u1, [(U(h[0]), U(h[1])) for h in s.holes if h[2] <= s.base + .01]):
            g.box(X(p), X(q), s.d - .16, s.d, s.base, s.base + .12, s.trim)
        if glow:
            s.wash(glow)
        return super().done()


def wheel(g, x, d, z, r=.2, m=None, spokes=4, turn=.3):
    """hand wheel of a valve or a door, facing the viewer; x, d, z in metres"""
    m = m or paint('#b8302a', .35, .3, .5)
    g.tube([(x + r * math.cos(a), d, z + r * math.sin(a)) for a in _frange(0, 6.7, .42)], r * .13, m, 7)
    for k in range(spokes):
        a = turn + k * 2 * math.pi / spokes
        g.rod((x, d, z), (x + r * math.cos(a), d, z + r * math.sin(a)), r * .08, m, 5)
    g.ball(x, d, z, r * .2, m, 8)


def bore(K, u, y, hw=1.8, hs=2., rise=1.5, d=2.6, dx=16, dy=50, s=.20, n=7, kind='concrete', lamp='#ffb050', track_=True, power=130, deep=7., c=None, floor=None, flick=False, name=None):
    """a tunnel that runs away from the viewer, cheated in perspective. Mouth: u = middle, y = floor line, hw, hs, rise = half width, height of the walls and of the arch in metres, d = depth.
    dx, dy = where its far end lies on the screen, seen from (u, y); s = size there; lamp = colour of the far lamp or None, floor = its material (None = ballast)"""
    T = [i / n for i in range(n + 1)]
    K_ = [1 / (1 + t * (1 / s - 1)) for t in T]                                  # true perspective: rings close up with distance
    pos = lambda k: (u + dx * (1 - k) / (1 - s), y - dy * (1 - k) / (1 - s))
    m = 14

    def ring(i, e=0.):
        k, (cx, fy), dd = K_[i], pos(K_[i]), d + deep * T[i]
        q = [(-1, 0), (-1, hs * .5), (-1, hs)] + [(-math.cos(math.pi * j / m), hs + rise * math.sin(math.pi * j / m)) for j in range(1, m)] + [(1, hs), (1, hs * .5), (1, 0)]
        out = []
        for a, h in q:
            a_, h_ = a * (1 - e), h - (e * hw if h > hs else 0)
            out.append((X(cx) + a_ * hw * k, dd, Z(fy - 26.63 * h_ * k, dd)))
        return out

    g = G('bore noink')
    base = c or dict(concrete='#6a726c', brick='#6a4438', iron='#4e5856')[kind]
    for i in range(n):
        p, q = ring(i), ring(i + 1)
        mt = lining(kind, shade(base, -.09 * i), None, -99., .8, lime=.2, wet=.4)
        for a in range(len(p) - 1):
            g.poly([p[a], p[a + 1], q[a + 1], q[a]][::-1], mt)
        fl = floor or ballast(shade('#5a5c56', -.08 * i), wet=.5)
        g.poly([p[0], q[0], q[-1], p[-1]][::-1], fl)
    g.build()
    g = G('bore ribs')
    for i in range(1, n):
        p, q = ring(i), ring(i, .09)
        mt = paint(shade(base, .16 - .10 * i), .7, .4, .8)
        for a in range(len(p) - 1):
            g.poly([(v[0], v[1] - .02, v[2]) for v in (p[a], p[a + 1], q[a + 1], q[a])], mt)
    if track_:
        for sd in (-1, 1):                                                      # rails run together
            for i in range(n):
                k0, k1 = K_[i], K_[i + 1]
                (x0, y0), (x1, y1) = pos(k0), pos(k1)
                e0, e1, dd, d1 = X(x0) + sd * .60 * k0, X(x1) + sd * .60 * k1, d + deep * T[i], d + deep * T[i + 1]
                w0, w1, z0, z1 = .045 * k0, .045 * k1, Z(y0 - 3 * k0, dd - .03), Z(y1 - 3 * k1, d1 - .03)
                g.poly([(e0 - w0, dd - .03, z0), (e0 + w0, dd - .03, z0), (e1 + w1, d1 - .03, z1), (e1 - w1, d1 - .03, z1)], metal('#b8c0c0', .2, 0., .1))
        for j in range(12):
            t = (j / 12) ** 1.6 * .8
            k = 1 / (1 + t * (1 / s - 1))
            (x0, y0), dd = pos(k), d + deep * t
            g.box(X(x0) - .95 * k, X(x0) + .95 * k, dd - .06, dd - .05, Z(y0, dd), Z(y0 - 2.4 * k, dd), flat(shade('#4a3c34', -.3 * t), .9))
    i = n
    p = ring(i)
    g.poly(p, flat('#07090c', .95, 0.))
    g.build()
    if lamp:
        k = K_[n - 2]
        (x0, y0), dd = pos(k), d + deep * T[n - 2] - .1
        lx, lz = X(x0) + hw * k * .45, Z(y0 - 26.63 * (hs + rise * .55) * k, dd)
        with grab() as o:
            q = G('far lamp')
            q.ball(lx, dd, lz, .10, emit(lamp, 10, 3.4), 10)
            q.build()
            _lamp('POINT', (lx, dd - .7, lz - .1), power, lamp, .1)
        if flick and name:
            K.flicker(name, (u - 34, u + 34, y - 120, y + 4), o, 'buzz', every=[4, 14])
        K.glow(U(lx), SY(lz, dd), 20, lamp, .15, **(dict(link=name) if flick and name else {}))


def tunnelfloor(K, u0=None, u1=None, d=2.5, c='#9a9e92', wet=.47, gutter=True, rails=(), water=()):
    """rough concrete floor of the tunnel from the wall (depth d) to the viewer, with a drain along the wall. rails = lines (y) of old rails that lie flush in the floor;
    water = ((u, y, w, h), ...) standing water. It mirrors a lamp that hangs at screen line yl when y is about 2 * SY(0, d) - yl"""
    a, b = st.ends(K)
    a, b, r = a if u0 is None else u0, b if u1 is None else u1, R()
    g = G('tunnel floor')
    g.box(X(a), X(b), D(404), d + .2, -.3, 0, slabfloor(c, 6.3, 7.2, wet, .9, '#2a3230'))
    if gutter:
        g.box(X(a), X(b), d - .55, d - .20, -.02, .004, flat('#121818', .12, .7))
        for x in _frange(X(a), X(b), 1.4):
            g.box(x - .5, x + .5, d - .58, d - .17, .004, .022, iron())
    for y in rails:                                                              # flush with the floor, so one walks over them
        e = D(y)
        g.box(X(a), X(b), e - .10, e + .10, -.01, .003, flat('#23282a', .5))
        g.box(X(a), X(b), e - .034, e + .034, 0, .012, flat('#c0ccd0', .20, .9))
    g.build()
    for u, y, w, h in water:
        st.puddle(K, u, y, w, h, z=0, alpha=.2, tint='#0e1618')


def roots(g, sh, u, y=8, n=11, l=1.9, spread=1.5, c='#6e5444'):
    """roots of a street tree that have come through the vault; sh = Station.shell or Tunnel.shell, y = line where they break through"""
    r, m = R(), wood(c, .5, .9, .8, along='z')
    for k in range(3):                                                           # thick ones that feel their way along the vault
        x, q, pts, a, th = X(u) + r.uniform(-.2, .2), y - 4, [], r.choice([-1, 1]) * r.uniform(.4, 1.), r.uniform(.05, .085)
        for j in range(9):
            d, z = sh.at(q, .03)
            pts.append((x, d, z))
            q += r.uniform(5, 9)
            a += r.uniform(-.5, .5)
            x += math.sin(a) * .28
        g.tube(pts, [th * (1 - j / 10) for j in range(9)], m, 7)
    for i in range(n):
        x, th = X(u) + r.gauss(0, spread * .4), r.uniform(.012, .040)
        d, z = sh.at(y + r.uniform(-8, 16), .02)
        pts, k, a, L = [(x, d + .1, z + .1)], 9, r.uniform(-.4, .4), l * r.uniform(.4, 1.2)
        for j in range(1, k + 1):
            a = a * .7 + r.uniform(-.40, .40)
            x += math.sin(a) * L / k * .6
            pts.append((x, d - .10 - .03 * j, z - L * j / k))
        g.tube(pts, [th * (1 - j / (k + 1.5)) for j in range(k + 1)], m, 6)
        for _ in range(5):                                                      # fine hair roots
            p = pts[r.randrange(2, k)]
            g.tube([p, (p[0] + r.uniform(-.14, .14), p[1], p[2] - .12), (p[0] + r.uniform(-.2, .2), p[1], p[2] - r.uniform(.2, .5))], [.007, .005, .002], m, 4)


def bulkhead(K, name, u, y=104, d=2.5, color='#ffa24a', power=170, state='on', out=.0, pool_=0):
    """sodium lamp of the tunnel in its iron cage on the wall; state: on, flicker, dead. pool_ = watts of an extra pool on the floor before it"""
    x, z, e, lit = X(u), Z(y, d - out), d - out, state != 'dead'
    with grab() as o:
        g, I = G('bulkhead ' + name), paint('#3a4442', .5, .5, .7)
        g.lathe([(.20, 0), (.20, -.05), (.16, -.07)], x, e, z, I, 18, 'y')
        g.ball(x, e - .07, z, .155, emit(color, 9, 3.3) if lit else flat('#5a5448', .2, .5), 14, ry=.085)
        for k in (-.5, .0, .5):
            g.tube([(x + math.cos(a) * .16, e - .07 - .11 * math.sin(a), z + k * .20) for a in _frange(0, 3.14, .35)], .010, I, 5)
        g.tube([(x, e - .07 - .11 * math.sin(a), z + math.cos(a) * .17) for a in _frange(0, 3.14, .35)], .010, I, 5)
        g.tube([(x, e - .03, z + .18), (x, e - .03, z + 1.6)], .018, I, 6)
        g.build()
        if lit:
            _lamp('POINT', (x, e - .75, z - .06), power, color, .2)
            if pool_:
                _lamp('SPOT', (x, e - 1.2, z + .6), pool_, color, .5, (math.radians(-34), 0, 0), spot=74)
    if state == 'flicker':
        K.flicker(name, (u - 46, u + 46, y - 34, min(y + 150, 330)), o, 'buzz', every=[3, 10])
    if lit:
        K.glow(u, y, 34, color, .17, **(dict(link=name) if state == 'flicker' else {}))


def shoring(g, u0, u1, y0=44, d=1.6, n=None, brace=True, c='#8a6a48', base=0.):
    """timber props that hold up what is about to come down: posts, head beam, braces, wedges. u0, u1 = its ends, y0 = line of the beam"""
    r, m, x0, x1 = R(), wood(c, .5, .8, .8, tone=.5), X(u0), X(u1)
    mz, z1 = wood(c, .5, .8, .8, along='z', tone=.5), Z(y0, d)
    g.box(x0 - .3, x1 + .3, d - .16, d + .14, z1 - .28, z1, m)
    g.box(x0 - .1, x0 + 1.1, d - .20, d + .10, z1, z1 + .10, m)
    n = n or max(2, round((x1 - x0) / 1.7) + 1)
    xs = [x0 + (x1 - x0) * i / (n - 1) + r.uniform(-.08, .08) for i in range(n)]
    for i, x in enumerate(xs):
        w = r.uniform(.10, .135)
        g.box(x - w, x + w, d - w, d + w, base, z1 - .28 - .05, mz)
        g.prism([(d - .16, z1 - .33), (d + .14, z1 - .33), (d + .14, z1 - .28), (d - .16, z1 - .28)], x - .2, x + .1, m)
        g.box(x - .24, x + .24, d - .22, d + .2, base, base + .07, m)
        for k in range(3):
            g.lathe([(.02, 0), (0, -.012)], x + r.uniform(-.05, .05), d - w, z1 - .45 - k * .1, iron(), 5, 'y')
    if brace:
        for a, b in zip(xs, xs[1:]):
            q = r.random() < .5
            z0, z2 = base + .3, z1 - .6
            p, e = (a, d - .17, z0 if q else z2), (b, d - .17, z2 if q else z0)
            g.rod(p, e, .062, m, 4)


def rubble(g, u0, u1, y=214, h=1.1, kind='brick', n=None, rebar=True, d=None):
    """heap of what has come down, highest in the middle: bricks, lumps, tiles, dust. y = line of its foot (or d = depth in metres of its middle), h = height in metres"""
    r, x0, x1 = R(), X(u0), X(u1)
    f = D(y) if d is None else d - .6
    B = [flat(c, .95) for c in dict(brick=('#8a4a3a', '#74403a', '#a05a44', '#5e3430'), concrete=('#8a908c', '#767c78', '#a0a49c', '#646a68'), tile=('#c8d0bc', '#a8b4a4', '#2f5f50', '#8a8a7c'))[kind]]
    L = [flat(c, .95) for c in ('#7a7c76', '#5e605c', '#94948a')]
    hh = lambda x: h * max(0., math.sin(math.pi * (x - x0) / (x1 - x0))) ** .8 * (.75 + .25 * math.sin(x * 5.3))
    dust = concrete('#6a645e', .9, 0.)
    g.sheet(lambda s, t: (x0 + (x1 - x0) * s, f + 1.7 * t, max(.0, hh(x0 + (x1 - x0) * s) * (.78 * math.sin(math.pi * min(1, .06 + t * .62))) - .02)), 26, 7, dust)
    for i in range(n or int((x1 - x0) * 46)):
        x, t = r.uniform(x0, x1), r.random() ** 1.3
        z = hh(x) * .78 * math.sin(math.pi * min(1, .06 + t * .62))
        n0, big = len(g.v), r.random() < .13
        a, b, c = (r.uniform(.2, .42), r.uniform(.2, .34), r.uniform(.14, .28)) if big else (.24, .115, .075) if kind == 'brick' else (r.uniform(.08, .2), r.uniform(.08, .16), r.uniform(.03, .1))
        g.rbox(x, f + 1.7 * t, z - c * .3, a, b, c, r.uniform(0, 3.1), r.choice(L if big else B))
        _tilt(g, n0, x, z, r.uniform(-.5, .5))
    if rebar:
        for _ in range(max(1, int((x1 - x0) * .9))):
            x = r.uniform(x0 + .3, x1 - .3)
            z, e = hh(x) * .5, f + r.uniform(.4, 1.)
            a = r.uniform(-.6, .6)
            g.tube([(x, e, z), (x + .3 * math.sin(a), e, z + r.uniform(.4, .7)), (x + .8 * math.sin(a) + .1, e - .1, z + r.uniform(.6, .95))], .013, metal('#7a4a30', .7, .9, .5), 5)


def breach(K, s, u, w=3.4, h=2.5, y=212, power=230, color='#cfeaf4', inside=True, stripe=True, label='GREYLINE', name='breach'):
    """hole knocked through the wall s (Tunnel or Station): broken bricks round it, and behind it the developer's new corridor: smooth concrete, a cold tube, marked boxes"""
    g, r, x, d, b = s.g, R(), X(u), s.d, s.base
    hw, n = w / 2, 30
    B = [brick('#94604c', '#7c4a3e', '#5e554e', grime=.6), flat('#8a4a3a', .95), flat('#a4604a', .95), flat('#6e4038', .95)]
    con = []
    for i in range(n + 1):                                                      # ragged edge, from the floor on the right over the top to the floor on the left
        a = math.pi * i / n
        k = 1 + r.uniform(-.10, .07)
        con.append((x + hw * k * (abs(math.cos(a)) ** .62 * (1 if math.cos(a) > 0 else -1)), b + max(0., h * k * math.sin(a) ** .72)))
    x0, x1, zt = x - hw * 1.12, x + hw * 1.12, b + h * 1.16
    s.holes.append((x0, x1, b, zt))
    s.clear.append((U(x0) - 4, U(x1) + 4))

    def rim(p):                                                                 # the same direction, on the edge of the rectangle
        dx, dz = p[0] - x, p[1] - b
        k = min((x1 - x) / abs(dx) if abs(dx) > 1e-6 else 1e9, (zt - b) / dz if dz > 1e-6 else 1e9)
        return x + dx * k, b + dz * k
    for p, q in zip(con, con[1:]):
        P, Q = rim(p), rim(q)
        pts = [p, P, Q, q]
        if abs(P[0] - Q[0]) > 1e-6 and abs(P[1] - Q[1]) > 1e-6:                   # around a corner of the rectangle
            pts = [p, P, (x1 if P[0] > x else x0, zt), Q, q]
        g.poly([(a, d, z) for a, z in pts], s.mat)
        g.poly([(p[0], d, p[1]), (q[0], d, q[1]), (x + (q[0] - x) * .90, d + .42, b + (q[1] - b) * .93), (x + (p[0] - x) * .90, d + .42, b + (p[1] - b) * .93)][::-1], B[0])
        for e in (.0, .16, .30):
            t = r.random()
            m, z = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
            n0 = len(g.v)
            g.rbox(m - (m - x) * (.02 + e * .2), d + e + .02, z - .06, r.uniform(.16, .26), .12, .085, r.uniform(-.3, .3), r.choice(B[1:]))
            _tilt(g, n0, m, z, r.uniform(-.25, .25))
    if inside:
        e = d + 3.1
        N = concrete('#a4b0b0', .25, 1.5, .15)
        g.box(x - hw - 2.2, x + hw + 2.2, e, e + .2, b, b + 4.2, N)
        g.box(x - hw - 2.2, x + hw + 2.2, d + .45, e, b - .1, b + .001, concrete('#8a9494', .3, 0., .1))
        if stripe:
            g.box(x - hw - 2.2, x + hw + 2.2, e - .008, e, b + .95, b + 1.12, flat('#e0a030', .5))
        for k in range(3):
            g.box(x - hw - 2.2, x + hw + 2.2, e - .5, e - .46, b + 2.55 + k * .08, b + 2.57 + k * .08, galv())
        for k in _frange(x - hw - 1, x + hw + 1, 1.2):
            g.box(k - .02, k + .02, e - .5, e, b + 2.50, b + 2.54, galv())
        geo.card(ul_stencil(label, '#3a4a54', tri=True, wear=.05), x + .1, b + 1.72, 2.0, .93, e - .012, .7, name='stencil noink sharp')
        r_ = [(-.95, .62, .58), (-.35, .52, .48), (.95, .7, .62)]
        for a, q, z in r_:
            greycase(g, x + a, e - .75, b, q, z, .5, label=None)
    g.build() if False else None
    with grab() as o:
        q = G('breach tube')
        q.rod((x - .8, d + 1.8, b + h * 1.0), (x + .8, d + 1.8, b + h * 1.0), .034, emit('#e4f6ff', 10, 3.4), 8)
        q.box(x - .86, x + .86, d + 1.75, d + 1.86, b + h * 1.0 + .04, b + h * 1.0 + .12, flat('#d0d8d8', .4))
        q.build()
        _lamp('AREA', (x, d + 1.7, b + h - .05), power * .6, color, 1.6, size_y=.2)
        o_ = _lamp('SPOT', (x, d + 1.9, b + h * .92), power, color, .25, spot=96)
        geo.aim(o_, (x, d - 2.6, b))
    K.flicker(name, (u - U(hw) - 12, u + U(hw) + 12, SY(b + h * 1.2, d), 330), o, 'buzz', every=[9, 26])
    K.glow(u, SY(b + 1.2, d), 60, color, .17, link=name)


def greycase(g, x, d, z, w=1., h=.8, dp=.7, c='#8a949a', label='GREYLINE', turn=0., band='#5a6468', stripe='#c8a040', y=None):
    """one steel-banded transport case of the developer, metres; d = middle of its depth, z = foot. label None = blank"""
    n0 = len(g.v)
    m, B = paint(c, .5, .35, .5, under='#a88a5a'), metal(band, .4, .15, .4)
    g.box(x - w / 2, x + w / 2, d - dp / 2, d + dp / 2, z + .06, z + h, m)
    for a in (-1, 1):
        g.box(x + a * w * .34 - .06, x + a * w * .34 + .06, d - dp / 2, d + dp / 2, z, z + .06, wood('#7a6a54'))
        g.box(x + a * w * .36 - .028, x + a * w * .36 + .028, d - dp / 2 - .012, d + dp / 2, z + .055, z + h + .012, B)
        for q in (z + .06, z + h - .09):
            g.box(x + a * w / 2 - (.09 if a > 0 else 0) - .006, x + a * w / 2 + (0 if a > 0 else .09) + .006, d - dp / 2 - .02, d - dp / 2 + .06, q, q + .09, B)
    if stripe:
        g.box(x - w / 2 - .004, x + w / 2 + .004, d - dp / 2 - .006, d - dp / 2, z + h * .80, z + h * .87, flat(stripe, .6))
    for a in (-1, 1):
        g.box(x + a * w * .15 - .05, x + a * w * .15 + .05, d - dp / 2 - .03, d - dp / 2, z + h - .10, z + h - .02, B)
    if turn:
        g.turn(turn, x, d, n0)
    if label:
        q = w * .60
        geo.card(ul_stencil(label, '#20262a', tri=True, wear=.15), x, z + h * .46, q, q * 140 / 300, d - dp / 2 - .014, .7, name='stencil noink sharp')


def leverframe(g, u, y=214, n=6, up=(1, 4), labels=('SIDING', 'MILL CUT', 'FLOODGATE', 'KESSLER', 'LIGHTS', 'TEA')):
    """rack of signal levers with coloured shafts, steel grips and brass name plates; the last one is for tea"""
    x, f, I = X(u), D(y), iron()
    w = n * .24 + .2
    g.box(x - w / 2, x + w / 2, f, f + .55, .0, .42, paint('#2f4a42', .45, .5, .7))
    g.box(x - w / 2 - .04, x + w / 2 + .04, f - .03, f + .58, .42, .47, I)
    for i in range(n):
        q, a = x - w / 2 + .22 + i * .24, -.34 if i in up else .14
        c = ('#a8302c', '#28508a', '#d8a830', '#2f7a4c', '#e4e0d0', '#1c1c22')[i % 6]
        P = lambda t: (q, f + .30 + math.sin(a) * t, .47 + math.cos(a) * t)
        g.rod(P(0), P(.86), .020, paint(c, .35, .3, .4), 7)
        g.rod(P(.86), P(1.12), .022, metal('#c8d0d4', .18, 0., .2), 7)
        g.tube([P(.60), (q, P(.7)[1] - .07, P(.75)[2]), P(.95)], .008, I, 4)
        g.box(q - .10, q + .10, f - .042, f - .030, .20, .30, gold(.10))
        geo.text(labels[i % len(labels)], q, .25, .050, flat('#2a2018'), 'BebasNeue-Regular.ttf', f - .046, .001, 0, width=.17, name='lever sharp')


def tunnelphone(g, u, y=140, d=2.5, label=('TUNNEL', 'TELEPHONE')):
    """iron telephone box on the tunnel wall, its door open, the receiver off the hook"""
    x, z = X(u), Z(y, d)
    m = paint('#a8302c', .4, .5, .6)
    g.box(x - .26, x + .26, d - .22, d, z - .36, z + .36, m)
    g.box(x - .21, x + .21, d - .226, d - .10, z - .31, z + .31, flat('#1a1c1e', .8))
    g.box(x + .27, x + .70, d - .25, d - .22, z - .36, z + .36, m)
    g.lathe([(.09, 0), (.09, -.02), (.04, -.03)], x + .02, d - .226, z + .12, steel(), 12, 'y')
    g.box(x - .10, x + .14, d - .25, d - .226, z - .24, z - .06, flat('#2c2e32', .3))
    g.wire((x - .16, d - .24, z + .05), (x - .22, d - .26, z - .62), .16, .009, rubber(), 10)
    g.rod((x - .22, d - .26, z - .60), (x - .20, d - .26, z - .82), .022, rubber(), 7)
    for a in (-.60, -.82):
        g.ball(x - .21, d - .28, z + a, .038, rubber(), 7)
    geo.card(ul_enamel(label, '#e8e0c8', '#a8302c', w=150, h=90, chips=.4), x, z + .56, .62, .37, d - .03, .3, name='phone solid sharp')


def horn(g, u, y=74, d=2.4, c='#8a9490', flip=1):
    """grey horn loudspeaker on a bracket, pointing along the tunnel; voices of people who own things come out of it"""
    x, z = X(u), Z(y, d)
    m, n0 = paint(c, .4, .4, .6), len(g.v)
    g.box(x - .05, x + .05, d - .12, d + .1, z - .28, z + .10, iron())
    prof = [(.05, 0), (.06, .14), (.09, .26), (.16, .36), (.28, .43), (.30, .435), (.275, .425), (.13, .30), (0, .22)]
    g.lathe([(r_, h) for r_, h in prof], x, d - .30, z, m, 18, 'y') if False else g.lathe([(r_, -h) for r_, h in prof], x, d - .16, z, m, 20, 'y')
    g.lathe([(.10, .02), (.10, -.06), (.05, -.10)], x, d - .10, z, m, 12, 'y')
    g.lathe([(0, -.30), (.045, -.28), (.055, -.24)], x, d - .16, z, flat('#2a2e30'), 10, 'y')
    g.turn(.5 * flip, x, d - .12, n0)
    g.wire((x, d - .06, z - .2), (x + .5 * flip, d - .06, z + .6), .2, .010, rubber(), 8)


def helmets(g, u, y=140, d=2.5, names=('ROSA', 'PIP', 'GRANDPA', 'DOC', 'TWO-TONS'), step=.50, colors=('#e8b83a', '#d85a3a', '#e8e4d8', '#5a9ac8', '#e8b83a')):
    """row of hooks with the helmets of the Moles, each with its lamp and a name; one name has no helmet on its hook today"""
    r, n = R(), len(names)
    x0, z = X(u) - (n - 1) * step / 2, Z(y, d)
    g.box(x0 - .3, x0 + (n - 1) * step + .3, d - .04, d, z + .08, z + .20, wood('#8a6440', .6, .6, .7))
    miss = r.randrange(n)
    for i, t in enumerate(names):
        x = x0 + i * step
        g.tube([(x, d - .04, z + .13), (x, d - .16, z + .12), (x, d - .17, z + .18)], .010, iron(), 5)
        geo.text(t, x, z + .145, .062, flat('#f0e8d0'), 'PermanentMarker-Regular.ttf', d - .046, .001, 0, width=min(.42, .085 * len(t)), name='name sharp')
        if i == miss:
            continue
        m = paint(colors[i % len(colors)], .35, .5, .6)
        g.lathe([(.175, -.10), (.165, -.09), (.15, -.01), (.11, .06), (.05, .095), (0, .10)], x, d - .16, z - .04, m, 14)
        g.lathe([(.205, -.115), (.17, -.095)], x, d - .16, z - .04, m, 14)
        g.lathe([(.045, 0), (.055, -.05), (.045, -.06)], x, d - .31, z - .03, iron(), 10, 'y')
        g.lathe([(0, -.058), (.042, -.058)], x, d - .31, z - .03, emit('#fff0c0', .8, 1.1), 10, 'y')


def chess(g, u, y=217, stools=True):
    """a game of chess on a cable drum, black to move since Tuesday; two stools from crates"""
    x, f, r = X(u), D(y), R()
    W, d = wood('#9a7848', .6, .7, .7), f + .38
    for z in (0, .54):
        g.lathe([(.46, z), (.46, z + .055), (0, z + .055)], x, d, 0, W, 22)
    g.lathe([(.22, .05), (.22, .54)], x, d, 0, W, 16)
    a, z = .062, .60
    n0 = len(g.v)
    g.box(x - a * 4.6, x + a * 4.6, d - a * 4.6, d + a * 4.6, z, z + .02, wood('#5a3626', .6, .4, .3))
    c = [flat('#e0cfa4', .5), flat('#5a3424', .5)]
    for i in range(8):
        for j in range(8):
            g.quadz(x + (i - 4) * a, x + (i - 3) * a, d + (j - 4) * a, d + (j - 3) * a, z + .022, c[(i + j) % 2])
    P = [flat('#f0e4c4', .4), flat('#241c22', .35)]
    for k in range(17):
        i, j, h = r.randrange(8), r.randrange(8), r.choice([.055, .055, .055, .09, .11])
        g.lathe([(.022, 0), (.014, .012), (.010, h * .7), (.018, h * .78), (0, h)], x + (i - 3.5) * a, d + (j - 3.5) * a, z + .022, P[k % 2], 7)
    g.turn(.22, x, d, n0)
    vessel(g, x + .36, d - .16, .595, 'mug', '#c84a3a')
    if stools:
        for k in (-1, 1):
            q = x + k * .82
            g.box(q - .20, q + .20, d - .20, d + .20, 0, .44, wood('#a8824e', .6, .7, .6))
            g.ball(q, d, .47, .20, cloth(['#a8433c', '#4a6a8a'][k > 0], '#d8c890', .05), 10, rz=.05)


def butt(K, u, y=216, drip=True, mugs=4, sign='WATER. TEA. NO SOAP'):
    """rain barrel under a drip, with a tap and mugs on hooks"""
    x, f = X(u), D(y)
    g, W, d = G('butt'), wood('#7a5a3c', .5, .6, .6, along='z', tone=.5), f + .42
    n = 16
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + .96) / n
        for (r0, z0), (r1, z1) in (((.33, .22), (.40, .64)), ((.40, .64), (.34, 1.08))):
            g.poly([(x + r0 * math.cos(a0), d + r0 * math.sin(a0), z0), (x + r0 * math.cos(a1), d + r0 * math.sin(a1), z0), (x + r1 * math.cos(a1), d + r1 * math.sin(a1), z1), (x + r1 * math.cos(a0), d + r1 * math.sin(a0), z1)], W)
    for z, q in ((.30, .352), (.50, .388), (.80, .388), (1.0, .358)):
        g.lathe([(q, z - .025), (q + .008, z - .025), (q + .008, z + .025), (q, z + .025)], x, d, 0, metal('#5a5a5c', .5, .5, .5), 20)
    g.lathe([(0, 1.02), (.33, 1.02)], x, d, 0, flat('#26444a', .05, .8), 20)
    for a in (-1, 1):
        g.box(x + a * .24 - .08, x + a * .24 + .08, d - .3, d + .3, 0, .22, wood('#5a4634'))
    g.rod((x, d - .36, .40), (x, d - .47, .40), .022, gold(.06), 6)
    g.rod((x, d - .47, .44), (x, d - .47, .34), .018, gold(.06), 6)
    for i in range(mugs):
        q = x - .27 + i * .18
        vessel(g, q, d - .43, .74 - .03 * (i % 2), 'mug', ('#c84a3a', '#e8e4d8', '#3a6a9a', '#d8a850')[i % 4], .85)
    g.build()
    if sign:
        geo.card(ul_note(tuple(sign.split('. ')) if False else (sign,), '#d8c8a0', '#28406a', w=300, h=70), x, 1.24, .92, .215, d - .30, rot=.03, name='note solid sharp')
    if drip:
        K.add_ambient('drip', u, SY(3.6, d), rate=1.6)


def sheet_tunnel(K):
    """running tunnel of line 4: rails, cables, pipes, a refuge, a side tunnel"""
    dark(K)
    t = Tunnel(-20, 660, 'concrete', d=2.6)
    t.mouth(K, 300)
    t.refuge(K, 81, '17', inside='shrine')
    t.refuge(K, 568, '18', inside='bed')
    t.cables(-20, 228, 132)
    t.cables(372, 660, 132)
    t.pipe_(K, 'p1', -20, 660, 76, valves=(162, 592), leaks=(416,))
    t.pipe_(K, 'p2', -20, 660, 60, .07, .20, '#5a6a64', valves=(), step=2.2)
    t.plate(162, 160, 'T3-01')
    t.plate(487, 160, 'T3-02')
    t.leak(K, 122, 60, 190)
    tunnelphone(t.g, 412, 160, 2.6)
    horn(t.g, 216, 100, 2.6)
    roots(t.g, t.shell, 500, 6)
    t.done()
    tunnelfloor(K, d=2.6, rails=(272, 312), water=((172, 275, 74, 12), (500, 288, 88, 13)))
    track(K, d=1.35, z=0., third=False, junk=.7, front=-.2, back=2.38, wet=.5)
    signal(K, 'sig', 236, 150, 'green', d=1.9, foot=196, mark='T3')
    bulkhead(K, 'na1', 162, 106, 2.6, pool_=900)
    bulkhead(K, 'na2', 487, 106, 2.6, state='flicker', pool_=900)
    g = G('tunnel things')
    leverframe(g, 626, 216)
    g.build()
    person('towna', X(200), D(262))
    show(K)


def sheet_camp(K):
    """a family of Moles between two rings of the old brick tunnel"""
    dark(K)
    t = Tunnel(-20, 660, 'brick', d=1.5)
    mural(t, 298, 116, 'train', 4.1)
    helmets(t.g, 146, 132, 1.5)
    words(t, 34, 106, 'DIG DEEP', 2.1, rot=.04)
    drawings(t, 452, 112, 3, start=2)
    t.cables(-20, 660, 74, 3)
    t.refuge(K, 618, '21', inside='books')
    t.done()
    tunnelfloor(K, d=1.5, gutter=False)
    tent(K, 52)
    g = G('camp')
    bunks(g, 146, 215)
    chess(g, 236)
    g.build()
    bath(K, 338)
    stove(K, 'camp stove', 412, pipe=[(416, 120), (416, 74)], wall=1.5, kettle_=False)
    barber(K, 'pole', 492)
    butt(K, 562)
    cage(K, 'cage1', 236, 138, top=40, sway=1.6)
    bulbstring(K, 'camp', ((-10, 66), (72, 58), (218, 62), (364, 56), (509, 62), (655, 56)), colors=('#ffc870', '#ff9a50', '#ffe0a0'))
    laundry(K, 'camp wash', (84, 92), (212, 88), 5, d=.6)
    pool(K, 90, 252, 90)
    pool(K, 330, 256, 100)
    pool(K, 520, 256, 90)
    person('townb', X(206), D(258))
    show(K)


def sheet_broken(K):
    """the developer's hole in the wall: cold light, rubble, timber; iron rings and a dripping vault"""
    dark(K)
    t = Tunnel(-20, 430, 'iron', d=2.2)
    breach(K, t, 232, 4.4, 2.9)
    t.cables(-20, 130, 124, 3)
    t.pipe_(K, 'p2', -20, 430, 72, .09, valves=(96,), leaks=(330,))
    t.done()
    q = Tunnel(430, 660, 'brick', d=2.2, ring=0)
    q.leak(K, 610, 60, 190)
    q.plate(470, 150, 'T3-03')
    q.done()
    tunnelfloor(K, d=2.2)
    g = G('collapse')
    shoring(g, 446, 640, 74, 1.4)
    rubble(g, 470, 636, d=1.5, h=1.7)
    rubble(g, 136, 330, d=1.6, h=.34, rebar=False)
    roots(g, q.shell, 540, 30, 14, 2.6)
    g.build()
    bulkhead(K, 'na3', 60, 112, 2.2, pool_=900)
    lantern(K, 452, 216)
    person('towna', X(330), D(262), flip=True)
    show(K)


# ================================================================================================= cargo vault
@cached
def chainlink(c='#a4b0b4', cell=.13, w=.017):
    """wire mesh of a fence or cage; one sees through it"""
    s = Sh('chainlink')
    u = s.xyz(s.uv())
    a, b = s.ma('DIVIDE', s.add(u[0], u[1]), cell), s.ma('DIVIDE', s.sub(u[0], u[1]), cell)
    return s.pbr(lin(c), .4, .2, alpha=s.mx(s.lt(s.fract(a), w / cell), s.lt(s.fract(b), w / cell)), spec=.6)


class Vault(Tunnel):
    """brick hall under the station where the cargo is hidden: great arches on piers, a vault above. Methods of Tunnel and Face work too.
    Open the bays with bay(), call done() last; spring = line where the ceiling starts, it must stay above the crowns of the arches"""

    def __init__(s, u0, u1, d=1.2, spring=46, c='#a8644c', age=.7, name='vault', **k):
        super().__init__(u0, u1, 'brick', d, 0., spring, c=c, ring=0, age=age, name=name, **k)
        s.bays, s.backs = [], []

    def bay(s, K, u, w=6.6, y=122, rise=None, kind='deep', dp=1.5, no=None, tie=True, back=None, **k):
        """one arch, w metres wide, y = line where its round starts. kind: deep (a brick vault runs away into the dark; other arguments go to bore()),
        blind (niche dp metres deep). A blind bay returns its back wall, a Face for pictures, pipes, lamps"""
        g, x, hw, d = s.g, X(u), w / 2, s.d
        zs, rise = s.z(y), hw * .66 if rise is None else rise
        s.holes.append((x - hw, x + hw, 0, zs + rise))
        s.clear.append((u - U(hw) - 14, u + U(hw) + 14))
        s.bays.append((x - hw, x + hw, zs))
        _spandrels(g, x, hw, zs, rise, d, s.lin, 16)
        B = [flat(c_, .92, .2) for c_ in ('#a4604a', '#8a4c3c', '#b87258', '#74433a')]
        r = R()
        for ring, (e, n) in enumerate(((0., 37), (.27, 41))):                    # two rings of upright bricks
            for i in range(n):
                t0, t1 = math.pi * i / n + .004, math.pi * (i + 1) / n - .004
                P = lambda q, t: (x - (hw + q) * math.cos(t), zs + (rise + q) * math.sin(t))
                g.slab([P(e, t0), P(e, t1), P(e + .25, t1), P(e + .25, t0)], d - .05 - .03 * ring, d + (.5 if not ring else .1), r.choice(B))
        S_ = stone('#a8a090', .6, .8)
        g.slab([(x - .20, zs + rise - .04), (x + .20, zs + rise - .04), (x + .29, zs + rise + .72), (x - .29, zs + rise + .72)], d - .16, d + .4, S_)
        if no:
            geo.text(str(no), x, zs + rise + .36, .34, flat('#3a2a26'), 'AlfaSlabOne-Regular.ttf', d - .165, .002, 0, name='number sharp')
        if tie:                                                                 # tie rod with turnbuckle, holds the piers together
            g.rod((x - hw, d + .1, zs - .02), (x + hw, d + .1, zs - .02), .030, iron(), 6)
            g.lathe([(.03, -.22), (.07, -.16), (.07, .16), (.03, .22)], x, d + .1, zs - .02, iron(), 8, 'x')
        if kind == 'deep':
            bore(K, u, SY(0, d), hw, zs, rise, d + .32, **{**dict(dx=0, dy=30, s=.36, n=6, kind='brick', track_=False, floor=slabfloor('#7a766c', 2., 4., .5)), **k})
            return None
        q = d + dp
        for i in range(6):                                                      # the soffit of the niche
            g.sheet(lambda a, t: (x - hw * math.cos(math.pi * a), d + .4 + (dp - .4) * t, zs + rise * math.sin(math.pi * a)), 14, 2, s.lin) if i == 0 else None
        for sd in (-1, 1):
            g.box(*sorted((x + sd * hw, x + sd * (hw + .1))), d + .05, q, 0, zs, s.lin)
        b = Face(u - U(hw) - 3, u + U(hw) + 3, SY(zs + rise, q) - 4, back or brick('#8a5040', '#6e4036', '#6a5a50', grime=1.), q, .3, name='bay')
        s.backs.append(b)
        return b

    def done(s, glow=110):
        """builds wall, piers, ceiling and the back walls of the bays; glow = watts of the unseen lamps that wash the bricks"""
        g, d, S_ = s.g, s.d, stone('#98907f', .7, .9)
        P = brick('#9a5a46', '#7e4a3c', '#6e6258', grime=.95)
        for b in s.backs:
            b.done()
        ed = sorted(s.bays)
        for (a0, a1, z0), (b0, b1, z1) in zip([(X(s.u0) - 9, X(s.u0) - 1.2, 0)] + ed, ed + [(X(s.u1) + 1.2, X(s.u1) + 9, 0)]):
            x0, x1, zs = a1 + .10, b0 - .10, max(z0, z1)
            if x1 - x0 < .3 or x1 - x0 > 3.2:                                    # too far apart to be one pier: a pilaster beside each arch
                for x0, x1, zs in ([(a1 + .1, a1 + .9, z0)] if z0 else []) + ([(b0 - .9, b0 - .1, z1)] if z1 else []):
                    s._pier(x0, x1, zs, P, S_)
                continue
            s._pier(x0, x1, zs, P, S_)
        return super().done(glow)

    def _pier(s, x0, x1, zs, P, S_):
        g, d = s.g, s.d
        g.box(x0, x1, d - .22, d, .55, zs - .30, P)
        g.box(x0 - .08, x1 + .08, d - .32, d, 0, .55, S_)
        g.box(x0 - .04, x1 + .04, d - .27, d, .55, .66, S_)
        for k, (e, h0, h1) in enumerate(((.05, -.30, -.18), (.12, -.18, .02), (.06, .02, .10))):
            g.box(x0 - e, x1 + e, d - .22 - e, d, zs + h0, zs + h1, S_)
        x = (x0 + x1) / 2
        for a in (-1, 1):                                                       # anchor plate of the tie rods
            _t = len(g.v)
            g.box(x - .30, x + .30, d - .27, d - .22, zs - .80, zs - .72, iron())
            _tilt(g, _t, x, zs - .76, a * .8)
        g.lathe([(.07, 0), (.05, -.04), (0, -.05)], x, d - .27, zs - .76, iron(), 8, 'y')


def irondoor(K, name, u, y=214, w=3.1, h=3.1, d=None, open_=0., label='BAY 3', c='#5c6c70', lamp='#ff4a34', inside=True, power=140):
    """riveted iron sliding doors on an overhead rail, with a wheel lock; open_ = metres between the leaves, light and cargo behind. The lamp above blinks (name)"""
    x, f = X(u), (D(y) if d is None else d)
    g, m, dk, I = G('irondoor'), steelwork(c, .6), steelwork(shade(c, -.25), .7), iron()
    g.box(x - w / 2 - .22, x + w / 2 + .22, f + .06, f + .18, h, h + .30, dk)
    g.box(x - w * .5 - (open_ / 2 + .3), x + w * .5 + (open_ / 2 + .3), f - .16, f - .10, h + .10, h + .20, metal('#8a8478', .3, .4, .5))
    for sd in (-1, 1):
        g.box(*sorted((x + sd * w / 2, x + sd * (w / 2 + .22))), f + .06, f + .18, 0, h, dk)
        a, b = sorted((x + sd * open_ / 2 + sd * .006, x + sd * (open_ / 2 + w / 2 + .06)))
        g.box(a, b, f - .05, f + .03, .03, h + .04, m)
        for z in (.06, h * .36, h * .66, h - .10):                               # bands
            g.box(a, b, f - .075, f - .05, z, z + .15, dk)
        for q in (a, b - .13):
            g.box(q, q + .13, f - .070, f - .05, .03, h + .04, dk)
        for z0, z1 in ((.21, h * .36), (h * .36 + .15, h * .66), (h * .66 + .15, h - .10)):
            p, e = (a + .13, z0), (b - .13, z1)
            if sd > 0:
                p, e = (b - .13, z0), (a + .13, z1)
            g.rod((p[0], f - .058, p[1]), (e[0], f - .058, e[1]), .040, dk, 4)
        rivets(g, [(q, f - .075, z + .075) for q in _frange(a, b, .17) for z in (.06, h * .36, h * .66, h - .10)], .024, steelwork(shade(c, .15), .5))
        for q in (a + .3, b - .3):                                              # rollers
            g.lathe([(.11, -.02), (.11, .02), (0, .03)][::-1], q, f - .13, h + .30, I, 14, 'y')
            g.lathe([(0, -.05), (.05, -.04), (.05, 0)], q, f - .13, h + .30, steel(), 10, 'y')
            g.box(q - .035, q + .035, f - .19, f - .16, h - .05, h + .32, I)
        q = x + sd * (open_ / 2 + .34)
        if sd > 0:
            wheel(g, q, f - .20, h * .49, .27, paint('#c8a03a', .35, .3, .5), 5)
            g.rod((q, f - .05, h * .49), (q, f - .22, h * .49), .035, steel(), 8)
        else:
            g.tube([(q - .1, f - .06, h * .42), (q - .1, f - .16, h * .44), (q - .1, f - .16, h * .56), (q - .1, f - .06, h * .58)], .022, steel(), 6)
    n = 12
    for i in range(n):                                                          # striped sill
        a = x - w / 2 + w * i / n
        g.poly([(a, f - .15, .008), (a + w / n, f - .15, .008), (a + w / n + .1, f + .04, .012), (a + .1, f + .04, .012)], flat('#c8a03a' if i % 2 else '#22262a', .6))
    if open_ and inside:
        e = f + 1.9
        g.quad(x - w / 2 - .6, x + w / 2 + .6, 0, h + .8, e, concrete('#7a8686', .6))
        for a, b, z in ((-.55, .9, .8), (.35, .8, .7), (-.5, .7, .55)):
            greycase(g, x + a, e - .6, .0 if z != .55 else .8, b, z, .6, label=None)
        _lamp('POINT', (x, f + .8, h - .4), power, '#d4ecf4', .2)
        q = _lamp('SPOT', (x, f + .5, h * .8), power * 1.6, '#d4ecf4', .2, spot=70)
        geo.aim(q, (x, f - 2.2, 0))
        K.glow(u, SY(1.4, f), 34, '#cfeaf4', .15)
    g.build()
    if label:
        geo.card(ul_stencil(label, '#e8e0c4', w=200, h=90, wear=.3), x - open_ / 2 - w * .27, h * .82, .86, .39, f - .083, .7, name='stencil noink sharp')
    z = h + .62
    with grab() as o:
        q = G('doorlamp noink')
        q.lathe([(.06, 0), (.075, -.05), (.06, -.10), (0, -.12)], x, f + .04, z, emit(lamp, 9, 3.2), 12, 'y')
        q.build()
        _lamp('POINT', (x, f - .3, z), 16, lamp, .06)
    q = G('doorlamp rim')
    q.lathe([(.12, .02), (.12, -.02), (.08, -.03)], x, f + .06, z, I, 14, 'y')
    q.build()
    K.flicker(name, (u - 26, u + 26, SY(z, f) - 24, SY(z, f) + 34), o, 'blink', period=2.4, duty=.5, phase=0.)
    K.glow(u, SY(z, f), 16, lamp, .14, link=name)


def flywheel(K, name, u, y=120, r=1.55, d=.35, spin=0., plate=True, c='#2f5a50', belt=20):
    """winding engine of 1931: great spoked wheel on its bearing, brake, gauges, drive belt going up to line `belt` (None = no belt). spin = turns slowly (degrees a second), then the wheel is a sprite"""
    x, z = X(u), Z(y, d)
    R_, m, dk, I, B = paint('#8a2c28', .35, .35, .5), steelwork(c), steelwork(shade(c, -.25)), iron(), gold(.12)
    q = G('engine')
    S_ = stone('#8c867a', .7, .9)
    zb = max(.45, z - r - .12)
    q.box(x - r * .75, x + r * 1.55, d - .10, d + .75, 0, zb * .55, S_)                       # plinth
    q.box(x - r * .75 - .06, x + r * 1.55 + .06, d - .16, d + .75, zb * .55, zb * .55 + .10, S_)
    zp = zb * .55 + .10
    q.slab([(x - .62, zp), (x + .62, zp), (x + .20, z - .10), (x + .16, z + .22), (x - .16, z + .22), (x - .20, z - .10)], d + .22, d + .42, m)          # bearing stand behind the wheel
    q.lathe([(.05, z + .20), (.05, z + .30), (.035, z + .32), (.05, z + .38), (0, z + .41)], x, d + .30, 0, B, 10)
    mx = x + r * 1.18                                                             # motor
    q.lathe([(0, -.55), (.40, -.55), (.46, -.48), (.46, .48), (.40, .55), (0, .55)], mx, d + .36, zp + .52, dk, 22, 'x')
    for k in range(8):
        q.lathe([(.46, -.40 + k * .11), (.50, -.395 + k * .11), (.50, -.355 + k * .11), (.46, -.35 + k * .11)], mx, d + .36, zp + .52, m, 22, 'x')
    q.box(mx - .5, mx + .5, d + .0, d + .7, zp, zp + .10, dk)
    q.box(mx - .16, mx + .16, d - .12, d - .06, zp + .38, zp + .60, B)
    for i, a in enumerate((-.32, 0., .32)):                                       # gauges on their board
        gz, rr = zp + 1.55, .15
        if i == 0:
            q.box(mx - .56, mx + .56, d + .28, d + .34, gz - .26, gz + .26, wood('#5a3a28', .5, .4, .4))
            for s_ in (-1, 1):
                q.rod((mx + s_ * .45, d + .32, zp), (mx + s_ * .45, d + .32, gz), .03, I, 6)
        q.lathe([(rr, .03), (rr * 1.12, 0), (rr * 1.05, -.05), (rr * .92, -.05)], mx + a, d + .26, gz, B, 18, 'y')
        q.lathe([(0, -.03), (rr * .95, -.03)], mx + a, d + .26, gz, emit('#f4ead0', .30, 1.0), 18, 'y')
        t = (-.9, .5, 1.8)[i]
        q.poly([(mx + a + rr * (.8 * math.sin(t)), d + .222, gz + rr * .8 * math.cos(t)), (mx + a - .012 * math.cos(t), d + .222, gz + .012 * math.sin(t)), (mx + a + .012 * math.cos(t), d + .222, gz - .012 * math.sin(t))], flat('#a82c28'))
    q.tube([(x - r * .62, d + .1, zp), (x - r * .66, d - .02, zp + .7), (x - r * .72, d - .05, zp + 1.15)], .028, steel(), 6)       # brake lever
    q.ball(x - r * .72, d - .05, zp + 1.18, .05, R_, 8)
    if belt is not None:
        zt = Z(belt, d + .5)
        for s_ in (-1, 1):
            q.slab([(x + s_ * .30 - .07, z), (x + s_ * .30 + .07, z), (x + .9 + s_ * .22 + .07, zt), (x + .9 + s_ * .22 - .07, zt)], d + .46, d + .48, flat('#6a4a34', .8))
        q.lathe([(.36, -.12), (.36, .12), (.30, .12), (.30, -.12)], x, d + .46, z, I, 20, 'y')
    q.build()
    with grab() as o:
        g = G('flywheel')
        g.ring(x, 0, z, r * .84, r, d - .14, d + .14, m, 56)
        g.ring(x, 0, z, r * .955, r * 1.012, d - .155, d + .155, metal('#b8c0c0', .25, .1, .2), 56)
        g.ring(x, 0, z, r * .845, r * .865, d - .150, d - .13, B, 56)
        for k in range(6):
            a = k * math.pi / 3 + .25
            pts = [(x + r * t * math.cos(a + .22 * math.sin(t * 3.4)), d, z + r * t * math.sin(a + .22 * math.sin(t * 3.4))) for t in (.12, .3, .5, .7, .88)]
            g.tube(pts, [r * .075, r * .058, r * .050, r * .052, r * .068], R_, 10)
        for k in range(24):
            a = k * math.pi / 12
            g.lathe([(0, -.146), (r * .022, -.146)], x + r * .905 * math.cos(a), d, z + r * .905 * math.sin(a), flat('#101614', .9), 8, 'y')
        g.lathe([(r * .17, .2), (r * .17, -.16), (r * .13, -.20), (r * .07, -.22), (r * .07, -.28), (0, -.29)], x, d, z, m, 20, 'y')
        g.lathe([(r * .045, -.29), (r * .04, -.31), (0, -.315)], x, d, z, B, 12, 'y')
        g.build()
    if spin:
        K.sprite(name, 'spin', u, SY(z, d), o, speed=spin, squash=.951)
    if plate:
        w = r * 1.05
        g = G('plate')
        g.box(x - w / 2, x + w / 2, d - .175, d - .16, zb * .55 - .02 - .34, zb * .55 - .02, gold(.16))
        for s_ in (-1, 1):
            g.ball(x + s_ * (w / 2 - .05), d - .178, zb * .55 - .19, .018, I, 6)
        g.build()
        geo.text('CITY TRANSIT 1931', x, zb * .55 - .19, .17, flat('#2c1e14'), 'BebasNeue-Regular.ttf', d - .180, .001, 0, width=w * .84, name='plate sharp')


# ------------------------------------------------------------------------------------------------- hoists, cargo
def monorail(K, u0, u1, y=44, d=-.6, c='#b8923a', label='MAX 1 TON'):
    """travelling rail for the hoist, along the picture under the ceiling"""
    x0, x1, z, m = X(u0), X(u1), Z(y, d), paint(c, .45, .55, .7)
    g = G('monorail')
    g.box(x0, x1, d - .16, d + .16, z, z + .045, m)
    g.box(x0, x1, d - .025, d + .025, z + .045, z + .36, m)
    g.box(x0, x1, d - .16, d + .16, z + .36, z + .405, m)
    for x in _frange(x0, x1, 3.2):
        for s_ in (-1, 1):
            g.rod((x + s_ * .14, d, z + .40), (x + s_ * .14, d, z + 3.), .020, iron(), 6)
        g.box(x - .22, x + .22, d - .20, d + .20, z + .405, z + .46, iron())
    for x in (x0 + .1, x1 - .1):
        g.box(x - .05, x + .05, d - .20, d + .20, z - .16, z + .05, paint('#a8302c', .4, .4, .6))
    g.build()
    if label:
        geo.text(label, x0 + (x1 - x0) * .22, z + .205, .20, flat('#22201c'), 'BebasNeue-Regular.ttf', d - .030, .001, 0, name='label sharp')


def hoist(K, name, u, y=44, drop=1.6, d=-.6, load='hook', sway=1.4, rag=True):
    """chain hoist on the monorail (same y and d); load: hook, case (a GREYLINE case in slings), net (sacks), lamp. drop = metres of chain; it swings a little"""
    x, z = X(u), Z(y, d)
    g, m, I = G('hoist'), paint('#c8a03a', .4, .5, .6), iron()
    for s_ in (-1, 1):
        g.box(x + s_ * .16 - .02, x + s_ * .16 + .02, d - .24, d + .24, z - .34, z + .16, I)
        g.lathe([(.07, -.02), (.07, .02), (0, .03)][::-1], x + s_ * .16, d - .21, z + .09, steel(), 12, 'y')
    g.lathe([(0, -.42), (.17, -.42), (.20, -.36), (.20, .36), (.17, .42), (0, .42)], x, d, z - .42, m, 18, 'x')
    for k in range(5):
        g.lathe([(.20, .08 + k * .06), (.225, .085 + k * .06), (.225, .105 + k * .06), (.20, .11 + k * .06)], x, d, z - .42, m, 18, 'x')
    g.tube([(x + .36, d - .1, z - .5), (x + .42, d - .12, z - 1.2), (x + .40, d - .12, z - 1.7)], .012, rubber(), 5)       # the box with the buttons
    g.box(x + .33, x + .47, d - .18, d - .06, z - 2.0, z - 1.70, paint('#d8a830', .4, .4, .5))
    for k, c in enumerate(('#c8302e', '#2f7a4c')):
        g.lathe([(.025, 0), (.025, -.02), (0, -.025)], x + .40, d - .18, z - 1.78 - k * .12, flat(c, .3), 8, 'y')
    g.build()
    zt, zh = z - .62, z - .62 - drop
    with grab() as o:
        g = G('hoist chain')
        n = max(3, int(drop / .085))
        for i in range(n):
            c = zt - drop * (i + .5) / n
            g.lathe([(.034, -.008), (.034, .008), (.018, .008), (.018, -.008), (.034, -.008)], x, d, c, I, 8, 'y' if i % 2 else 'x')
        g.box(x - .07, x + .07, d - .05, d + .05, zh - .16, zh + .04, m)
        g.tube([(x, d, zh - .16), (x + .015, d, zh - .24), (x + .085, d, zh - .32), (x + .06, d, zh - .42), (x - .03, d, zh - .43), (x - .075, d, zh - .35)], [.028, .030, .036, .036, .028, .014], steel(), 8)
        if rag and load == 'hook':
            g.sheet(lambda a, t: (x - .10 + .12 * a + .03 * math.sin(t * 5), d - .06 - .02 * math.sin(a * 6), zh - .36 - .34 * t), 5, 5, cloth('#c84a3a'))
        if load == 'case':
            zc = zh - 1.55
            greycase(g, x, d, zc, 1.25, .78, .8, label=None)
            for s_ in (-1, 1):
                g.rod((x + .02, d, zh - .42), (x + s_ * .5, d - .42, zc + .80), .012, I, 5)
                g.rod((x + .02, d, zh - .42), (x + s_ * .5, d + .42, zc + .80), .012, I, 5)
                g.box(x + s_ * .5 - .04, x + s_ * .5 + .04, d - .43, d + .43, zc - .015, zc + .80, cloth('#d8a830'))
            geo.card(ul_stencil('GREYLINE', '#20262a', tri=True, wear=.15), x, zc + .36, .74, .345, d - .435, .7, name='stencil noink sharp')
        elif load == 'net':
            r = R()
            for k in range(9):
                g.ball(x + r.uniform(-.34, .34), d + r.uniform(-.2, .2), zh - .95 + r.uniform(-.24, .24), .22, cloth(r.choice(['#b8a078', '#a08a68', '#c8b48a'])), 9, rz=.17)
            for k in range(8):
                a = k * math.pi / 4
                g.tube([(x, d, zh - .42), (x + .42 * math.cos(a), d + .30 * math.sin(a), zh - .72), (x + .52 * math.cos(a), d + .36 * math.sin(a), zh - 1.05), (x, d, zh - 1.38)], .010, flat('#8a7450'), 4)
        g.build()
    K.sprite(name, 'sway', u, SY(zt, d), o, amp=sway, speed=.45)


def winch(g, u, y=217, c='#3c6456', cable=None):
    """hand winch bolted to the floor: drum with steel rope, gear, crank, brake. cable = (u, y) point where the rope goes up to"""
    x, f = X(u), D(y)
    m, I, S_ = steelwork(c), iron(), metal('#a8b0b0', .3, .3, .5)
    d = f + .40
    g.box(x - .62, x + .62, f, f + .80, 0, .08, m)
    for s_ in (-1, 1):
        g.slab([(x + s_ * .46 - .035, .08), (x + s_ * .46 + .035, .08), (x + s_ * .46 + .035, .82), (x + s_ * .46 - .035, .82)], d - .26, d + .26, m)
    g.lathe([(.0, -.42), (.25, -.42), (.25, -.37), (.15, -.37), (.15, .37), (.25, .37), (.25, .42), (0, .42)], x, d, .56, m, 20, 'x')
    for k in range(13):
        g.lathe([(.15, -.345 + k * .053), (.176, -.325 + k * .053), (.15, -.300 + k * .053)], x, d, .56, S_, 16, 'x')
    for k in range(20):                                                          # gear on the side that looks at us
        a = k * math.pi / 10
        n0 = len(g.v)
        g.box(x + .26, x + .33, f + .02, f + .07, .53, .59, I)
        _tilt(g, n0, x, .56, a)
    g.ring(x, 0, .56, .20, .285, f + .015, f + .075, I, 28)
    for k in range(4):
        a = k * math.pi / 2 + .4
        g.rod((x, f + .045, .56), (x + .22 * math.cos(a), f + .045, .56 + .22 * math.sin(a)), .024, I, 5)
    g.rod((x + .30, f + .04, .86), (x + .30, f - .10, .86), .022, S_, 6)
    g.rod((x + .30, f - .10, .86), (x + .62, f - .10, 1.12), .024, S_, 6)
    g.rod((x + .62, f - .10, 1.12), (x + .62, f - .34, 1.12), .032, wood('#8a5a34', .6, .4, .4), 7)
    if cable:
        g.wire((x + .1, d - .12, .70), (X(cable[0]), d - .1, Z(cable[1], d - .1)), .02, .014, S_, 8)


def cases(K, u0, u1, y=217, rows=2, seed=None, tarp=True, open_=True):
    """what the developer hides down here: steel-banded grey cases from x u0 to u1, stacked up to `rows` high, some under a sheet, one open with folders in it"""
    r = R() if seed is None else random.Random(seed)
    g, f, x = G('cases'), D(y), X(u0)
    k, opened = 0, not open_
    while x < X(u1) - .7:
        w, h, dp = r.uniform(.9, 1.45), r.uniform(.62, .95), r.uniform(.62, .8)
        w = min(w, X(u1) - x)
        c = r.choice(['#8a949a', '#7c888e', '#96a0a2', '#6e7c84'])
        d = f + dp / 2 + r.uniform(.0, .10)
        top = h
        greycase(g, x + w / 2, d, 0, w, h, dp, c, 'GREYLINE' if r.random() < .75 else None, stripe=r.choice(['#c8a040', '#c8a040', '#a8302c', None]))
        if rows > 1 and r.random() < .75:
            w2, h2 = w * r.uniform(.62, .95), r.uniform(.42, .74)
            cx = x + w / 2 + r.uniform(-.08, .08)
            if not opened and r.random() < .6:                                    # lid off: folders with names on them
                opened = True
                g.box(cx - w2 / 2, cx + w2 / 2, d - .28, d + .28, h, h + .05, flat('#6a7478'))
                for a, b, q0, q1 in ((-w2 / 2, w2 / 2, -.28, -.25), (-w2 / 2, w2 / 2, .25, .28), (-w2 / 2, -w2 / 2 + .03, -.28, .28), (w2 / 2 - .03, w2 / 2, -.28, .28)):
                    g.box(cx + a, cx + b, d + q0, d + q1, h, h + h2 * .72, paint(c, .5, .35, .5))
                q = cx - w2 / 2 + .05
                while q < cx + w2 / 2 - .06:
                    e = r.uniform(.02, .05)
                    g.box(q, q + e - .004, d - .22, d + .22, h + .05, h + h2 * .72 + r.uniform(.02, .14), flat(r.choice(['#d8b878', '#c8a860', '#e0c890', '#b89058']), .9))
                    q += e
                n0 = len(g.v)
                g.box(cx + w2 / 2 + .04, cx + w2 / 2 + .10, d - .30, d + .26, h - .02, h + .62, paint(c, .5, .35, .5))
                _tilt(g, n0, cx + w2 / 2 + .06, h, -.22)
            else:
                greycase(g, cx, d + .02, h, w2, h2, dp * .9, r.choice(['#8a949a', '#96a0a2', '#6e7c84']), 'GREYLINE' if r.random() < .5 else None)
                top = h + h2
        elif tarp and r.random() < .6:                                           # a sheet thrown over it
            tarp = False
            m = cloth('#5a6a50', None)
            g.sheet(lambda a, t: (x - .06 + (w + .12) * a, d - dp / 2 - .03 - .02 * math.sin(a * 23) * t, h + .03 - t * h * (.72 + .10 * math.sin(a * 9))), 22, 4, m)
            g.sheet(lambda a, t: (x - .06 + (w + .12) * a, d - dp / 2 - .03 + (dp + .06) * t, h + .03 + .03 * math.sin(a * 7 + t * 4)), 14, 4, m)
            g.rod((x - .07, d - dp / 2 - .05, h * .55), (x + w + .07, d - dp / 2 - .05, h * .52), .014, flat('#c8b890'), 5)
        x += w + r.uniform(.03, .16)
        k += 1
    g.build()


def fileboxes(K, u, y=217, labels=('EVICTIONS', 'NOTICES', 'KETTLE ST', 'BRICKROW', 'CANAL WALK', 'SIGNED', 'NOT SIGNED'), cols=3, spill=True, seed=None):
    """cartons full of other people's homes: file boxes with labels, one tipped over, its papers on the floor"""
    r, x, f = R() if seed is None else random.Random(seed), X(u), D(y)
    g, i = G('fileboxes'), 0
    w, h, dp = .74, .46, .52
    for c in range(cols):
        cx = x + (c - (cols - 1) / 2) * (w + .07)
        for k in range([2, 3, 2, 1][c % 4]):
            if i >= len(labels):
                break
            m, a, z = concrete(r.choice(['#b08a5c', '#a88050', '#bc9668']), .4, 0., .05), cx + r.uniform(-.04, .04), k * (h + .012)
            g.box(a - w / 2, a + w / 2, f, f + dp, z, z + h, m)
            g.box(a - w / 2 - .02, a + w / 2 + .02, f - .02, f + dp + .02, z + h - .10, z + h + .008, flat('#8f6c44', .9))
            g.box(a - .10, a + .10, f - .004, f, z + h * .56, z + h * .66, flat('#3a2a1c'))
            geo.card(ul_note((labels[i],), '#efe8d4', '#22262c', w=300, h=84, font='BebasNeue'), a, z + h * .28, .64, .18, f - .008, name='label sharp solid')
            i += 1
    if spill:
        a = x + (cols / 2 + .35) * w
        n0 = len(g.v)
        g.box(a - .1, a + h - .1, f + .05, f + .05 + dp, .0, w * .9, flat('#a88050', .9))
        g.box(a + h - .13, a + h - .10, f + .02, f + .08 + dp, .0, w * .9, flat('#8f6c44', .9))
        for k in range(12):
            g.box(a - .16 - .02 * k, a - .15 - .02 * k + .012, f + .1, f + .4, .02, .30 - .015 * k, flat(r.choice(['#efe8d4', '#e0d8c0', '#d8b878'])))
    g.build()
    if spill:
        for k in range(9):
            geo.floor_card(ul_sheet(r.choice(['eviction', 'list', 'letter', 'plan', 'eviction']), k), a + r.uniform(-1.7, .5), f - r.uniform(-.2, .75), .21, .29, .006 + k * .002, rot=r.uniform(-1.4, 1.4))


def flatcar(K, u, y=214, w=4.6, d=None, z=0., load=True, buffer=True):
    """flat wagon on a stub of track, where the crates arrive; load = two cases and a tarpaulin roll. d = middle of the track in metres"""
    x, m, I = X(u), steelwork('#5a4038', .8), iron()
    d = D(y) + .85 if d is None else d
    g = G('flatcar')
    for s_ in (-1, 1):
        rail(g, x - w / 2 - 1., x + w / 2 + 1.1, d + s_ * .62, z + .01)
        for a in (-1, 1):
            g.lathe([(.27, -.05), (.27, .02), (.30, .02), (.30, .05), (.08, .05), (.07, .09), (0, .09)][::-1], x + a * w * .32, d + s_ * .62, z + .44, I, 20, 'y')
            g.box(x + a * w * .32 - .20, x + a * w * .32 + .20, d - .78, d - .66, z + .36, z + .58, I)
    g.box(x - w / 2, x + w / 2, d - .80, d + .80, z + .62, z + .76, m)
    for k in range(int(w / .27)):
        g.box(x - w / 2 + k * w / int(w / .27) + .008, x - w / 2 + (k + 1) * w / int(w / .27) - .008, d - .86, d + .86, z + .76, z + .81, wood('#8a6c4c', .6, .8, .8))
    for a in _frange(x - w / 2, x + w / 2, 1.15):
        g.box(a - .035, a + .035, d - .90, d - .84, z + .60, z + .92, I)
    if buffer:
        b = x + w / 2 + .72
        for s_ in (-1, 1):
            g.box(b, b + .16, d + s_ * .6 - .09, d + s_ * .6 + .09, 0, z + .95, wood('#6a4a34', .6, .8, .8))
        for k in range(6):
            g.box(b - .10, b, d - .86 + k * .287, d - .86 + (k + 1) * .287, z + .62, z + .96, flat('#c8302e' if k % 2 else '#e8e0d0', .6))
        g.box(b - .10, b + .18, d - .87, d - .86, z + .62, z + .96, flat('#c8302e', .6))
    if load:
        greycase(g, x - w * .22, d - .1, z + .81, 1.35, .85, .9)
        greycase(g, x + w * .14, d - .1, z + .81, 1.05, .70, .9, '#96a0a2')
        for a in (-w * .22, w * .14):
            g.box(x + a - .10, x + a - .04, d - .60, d - .56, z + .80, z + (1.67 if a < 0 else 1.52), cloth('#d8a830'))
        for k in range(3):
            g.lathe([(.0, -.40), (.10, -.40), (.10, .40), (0, .40)], x + w * .38, d - .3 + k * .22, z + .92 + (.17 if k == 1 else 0), cloth('#5a6a50'), 10, 'y')
    g.build()


# ------------------------------------------------------------------------------------------------- light, ladder, stairs
def worklight(K, name, u, y=217, aim=(0, 300), power=900, h=1.05, color='#eaf6ff', state='on', c='#d8a830'):
    """builder's lamp on a low tripod, its round reflector glares at us; aim = screen point on the floor that it lights. state: on, flicker, dead"""
    x, d, lit = X(u), D(y) + .30, state != 'dead'
    g, I, m = G('worklight'), iron(), paint(c, .4, .45, .6)
    for k in range(3):
        a = k * 2 * math.pi / 3 + .5
        g.rod((x, d, h * .62), (x + .42 * math.cos(a), d + .34 * math.sin(a), .015), .020, m, 6)
    g.rod((x, d, h * .5), (x, d, h), .024, I, 7)
    s_ = 1 if X(aim[0]) >= x else -1
    t = min(.6, abs(X(aim[0]) - x) * .16) * s_
    n0 = len(g.v)
    g.lathe([(.05, .20), (.14, .17), (.24, .02), (.285, -.10), (.30, -.10), (.30, -.13), (.27, -.13), (.22, -.02), (.0, .06)], x, d, h + .22, metal('#c0c8cc', .3, .2, .3), 24, 'y')
    g.box(x - .33, x + .33, d - .02, d + .02, h - .02, h + .02, I)
    for k in (-1, 1):
        g.box(x + k * .33 - .02, x + k * .33 + .02, d - .02, d + .02, h - .02, h + .24, I)
    g.turn(t, x, d, n0)
    g.wire((x, d + .2, h + .2), (x + .5, d + .5, .02), .1, .012, rubber(), 8)
    g.build()
    with grab() as o:
        q = G('worklight glass noink')
        n0 = len(q.v)
        q.lathe([(0, -.075), (.12, -.085), (.268, -.10)], x, d, h + .22, emit(color, 12, 4.4) if lit else flat('#8a949a', .2, .6), 24, 'y')
        q.turn(t, x, d, n0)
        q.build()
        if lit:
            p = (x + math.sin(t) * .2, d - .22, h + .24)
            e = _lamp('SPOT', p, power, color, .10, spot=88)
            geo.aim(e, (X(aim[0]), D(aim[1]), 0))
            _lamp('POINT', (p[0], p[1] - .12, p[2]), power * .05, color, .1)
    if state == 'flicker':
        K.flicker(name, (u - 60, u + 60, y - 60, min(y + 110, 344)), o, 'buzz', every=[3, 10])
    if lit:
        K.glow(u, SY(h + .22, d), 30, color, .22, **(dict(link=name) if state == 'flicker' else {}))


def ladder(K, u, y=214, top=-4, d=None, cage_=True, hatch=True, daylight=120, w=.46, first=2.3):
    """service ladder with its safety cage up to a hatch; top = line of the hatch, d = depth of the wall behind it in metres, first = metres above the floor where the cage starts; daylight = watts that fall through the hatch (0 = shut)"""
    x, e = X(u), (D(y) + .4 if d is None else d)
    f, zt = e - .24, Z(top, e - .24)
    g, m, C = G('ladder'), paint('#c8a03a', .45, .5, .7), metal('#9aa4a8', .4, .4, .6)
    for s_ in (-1, 1):
        g.box(x + s_ * w / 2 - .022, x + s_ * w / 2 + .022, f - .035, f + .035, 0, zt, m)
        for z in _frange(.6, zt, 1.7):
            g.box(x + s_ * w / 2 - .016, x + s_ * w / 2 + .016, f + .03, e, z, z + .04, m)
    for z in _frange(.15, zt, .30):
        g.rod((x - w / 2, f, z), (x + w / 2, f, z), .014, C, 6)
    if cage_:
        arc = lambda z: [(x + .42 * math.cos(a), f - .02 + .74 * math.sin(a), z) for a in _frange(math.pi * .98, math.pi * 2.02, .28)]
        for z in _frange(first, zt, .78):
            g.tube(arc(z), .020, C, 5)
        for a in (1.12, 1.32, 1.5, 1.68, 1.88):
            q = (x + .42 * math.cos(a * math.pi), f - .02 + .74 * math.sin(a * math.pi))
            g.rod((*q, first), (*q, zt - .3), .012, C, 5)
    if hatch:
        q = metal('#5a6468', .45, .5, .7)
        g.box(x - .72, x - .50, f - .62, e, zt - .05, zt + .10, q)
        g.box(x + .50, x + .72, f - .62, e, zt - .05, zt + .10, q)
        g.box(x - .72, x + .72, f - .84, f - .62, zt - .05, zt + .10, q)
        g.quad(x - .50, x + .50, zt + .02, zt + 1.2, e - .02, emit('#b8d4e4', 1.6 if daylight else .02, 2.0 if daylight else .05))
    g.build()
    if hatch and daylight:
        o = _lamp('SPOT', (x, f - .3, zt + .3), daylight * 3, '#c4dcec', .3, spot=34)
        geo.aim(o, (x, f - .8, 0))
        _lamp('AREA', (x, f - .3, zt), daylight, '#c4dcec', .8)
        K.add_life('shaft', x=u, y=top, w=26, h=214 - top, angle=2, color='#cfe4ec', energy=.10)


def gate(K, u, y=217, w=1.95, h=2.75, open_=False, sign=('SERVICE LADDER', 'FLOODGATE BRIDGE'), chain=True, d=None):
    """chain-link gate in a steel frame with its sign; open_ = it stands ajar towards us and the chain hangs loose, else chain and padlock"""
    x, f = X(u), D(y) if d is None else d
    g, P, M = G('gate'), metal('#8a969a', .4, .35, .5), chainlink()
    for s_ in (-1, 1):
        g.rod((x + s_ * w / 2, f, 0), (x + s_ * w / 2, f, h + .12), .045, P, 9)
        g.ball(x + s_ * w / 2, f, h + .14, .055, P, 8)
    g.rod((x - w / 2, f, h), (x + w / 2, f, h), .032, P, 7)
    n0, x0, x1 = len(g.v), x - w / 2 + .09, x + w / 2 - .09
    for a, b in (((x0, .10), (x1, .10)), ((x0, h - .12), (x1, h - .12)), ((x0, .10), (x0, h - .12)), ((x1, .10), (x1, h - .12)), ((x0, 1.02), (x1, 1.02))):
        g.rod((a[0], f - .02, a[1]), (b[0], f - .02, b[1]), .026, P, 7)
    g.quad(x0, x1, .10, h - .12, f - .012, M)
    if open_:                                                                   # hinged on the left post, swings towards the viewer
        g.turn(-1.12, x0, f - .02, n0)
        g.wire((x + w / 2, f - .04, 1.25), (x + w / 2 + .02, f - .06, .45), .02, .016, steel(), 8)
    elif chain:
        for i in range(9):
            t = i / 8
            g.lathe([(.034, -.008), (.034, .008), (.018, .008), (.018, -.008), (.034, -.008)], x1 - .16 + .30 * t, f - .07, 1.28 - .16 * math.sin(math.pi * t), steel(), 8, 'y' if i % 2 else 'x')
        g.box(x1 - .09, x1 + .05, f - .13, f - .07, .94, 1.08, gold(.16))
        g.tube([(x1 - .02 + .045 * math.cos(a), f - .10, 1.08 + .07 * math.sin(a)) for a in _frange(0, 3.14, .4)], .012, steel(), 6)
    g.build()
    if sign:
        geo.card(ul_enamel(sign, '#e8b83a', '#22262a', w=360, h=120, chips=.3), x, h + .42, min(w, 1.75), min(w, 1.75) / 3, f - .06, .3, name='gate solid sharp')


def cagestair(K, u0, u1, y=214, z0=0., z1=3.0, d=.55, mesh=True, side=1, c='#c8a03a'):
    """steel stair along the wall inside a wire cage, u0 to u1, rising from z0 to z1 metres; side 1 = goes up to the right, -1 = to the left"""
    x0, x1 = (X(u0), X(u1)) if side > 0 else (X(u1), X(u0))
    g, m, S_ = G('cagestair'), paint(c, .45, .55, .7), steelwork('#4a5a5c', .7)
    w, n = .95, max(4, round((z1 - z0) / .22))
    P = lambda t: (x0 + (x1 - x0) * t, z0 + (z1 - z0) * t)
    for e in (d - w, d):                                                          # strings
        a, b = P(0), P(1)
        g.poly([(a[0], e, a[1]), (b[0], e, b[1]), (b[0], e, b[1] + .28), (a[0], e, a[1] + .28)], S_)
        g.poly([(a[0], e - .03, a[1] + .28), (b[0], e - .03, b[1] + .28), (b[0], e + .03, b[1] + .28), (a[0], e + .03, a[1] + .28)], S_)
    for k in range(n):
        x, z = P((k + .5) / n)
        t = abs(x1 - x0) / n * .56
        g.box(x - t, x + t, d - w, d, z + .20, z + .235, metal('#8a9498', .4, .4, .6))
        g.box(x - t, x + t, d - w - .006, d - w, z + .20, z + .235, flat('#d8a830', .6))
    for h in (.98, 1.45):                                                         # rails on the near side
        a, b = P(0), P(1)
        g.rod((a[0], d - w, a[1] + .2 + h * .62), (b[0], d - w, b[1] + .2 + h * .62), .022, m, 7)
    for k in range(0, n + 1, 3):
        x, z = P(k / n)
        g.rod((x, d - w, z + .2), (x, d - w, z + 1.12), .020, m, 6)
    if mesh:                                                                      # the cage around it
        H, a, b, M = z1 + 2.3, min(x0, x1) - .35, max(x0, x1) + .35, metal('#7a8488', .4, .4, .5)
        for x in _frange(a, b, 1.5) + [a, b]:
            g.rod((x, d - w - .22, 0), (x, d - w - .22, H), .026, M, 7)
        for z in (.08, H * .5, H):
            g.rod((a, d - w - .22, z), (b, d - w - .22, z), .024, M, 7)
        g.quad(a, b, .08, H, d - w - .21, chainlink('#8a969a', .15, .015))
    g.box(min(x1, x1 + side * 1.2), max(x1, x1 + side * 1.2), d - w, d + .1, z1 + .18, z1 + .235, metal('#6a7478', .4, .4, .6))      # landing
    g.build()


# ------------------------------------------------------------------------------------------------- the foreman, and those who watch him
def foreman(K, name, u, y=217, w=2.3, wall=None, power=70, board=True):
    """the night foreman's desk: a radio that is never switched off (its needle moves, name), microphone, thermos, papers, lamp, chair; map with pins and calendar behind it. wall = depth of the wall behind (None = own board)"""
    x, f, r = X(u), D(y), R()
    g, m, I = G('foreman'), paint('#6a7a70', .45, .5, .6), iron()
    dp, h = .78, .80
    g.box(x - w / 2, x + w / 2, f, f + dp, h - .05, h, paint('#8a8470', .5, .5, .5))
    for a, b in ((x - w / 2 + .03, x - w / 2 + .62), (x + w / 2 - .62, x + w / 2 - .03)):
        g.box(a, b, f + .04, f + dp - .03, .06, h - .05, m)
        for k in range(3):
            z = .10 + k * .225
            g.box(a + .03, b - .03, f + .025, f + .04, z, z + .20, paint('#7a8a80', .45, .4, .5))
            g.box((a + b) / 2 - .08, (a + b) / 2 + .08, f + .010, f + .025, z + .10, z + .13, steel())
    q = x - w * .24                                                             # the radio
    g.box(q - .40, q + .40, f + .26, f + .66, h, h + .40, paint('#4a5054', .4, .3, .4))
    g.box(q - .37, q + .37, f + .245, f + .26, h + .03, h + .37, metal('#8a9296', .35, .1, .3))
    g.box(q - .30, q - .02, f + .235, f + .245, h + .08, h + .32, cloth('#2a2c30'))
    for k in range(7):
        g.box(q - .30, q - .02, f + .228, f + .236, h + .09 + k * .033, h + .10 + k * .033, metal('#aab2b4', .3))
    g.box(q + .03, q + .33, f + .235, f + .245, h + .20, h + .33, emit('#ffc860', 2.2, 1.7))
    for k in range(3):
        g.lathe([(.035, 0), (.03, -.04), (0, -.045)], q + .075 + k * .105, f + .24, h + .11, flat('#1c1e22', .3), 10, 'y')
    g.box(q + .40, q + .43, f + .34, f + .40, h + .22, h + .26, I)                   # microphone on its hook
    g.box(q + .40, q + .47, f + .27, f + .34, h + .10, h + .24, flat('#1c1e22', .35))
    g.wire((q + .43, f + .30, h + .10), (q + .28, f + .24, h + .06), .10, .010, rubber(), 10)
    g.rod((q - .34, f + .5, h + .40), (q - .46, f + .5, h + 1.35), .008, steel(), 5)
    g.lathe([(.055, h), (.055, h + .22), (.035, h + .25), (.045, h + .27), (.045, h + .33), (0, h + .33)], x + w * .10, f + .5, 0, paint('#a8302c', .3, .3, .4), 12)
    vessel(g, x + w * .19, f + .34, h, 'mug', '#e8e4d8', 1.05)
    for k in range(5):
        g.rbox(x + w * .33, f + .34, h + k * .012, .34, .25, .010, r.uniform(-.2, .2), flat(r.choice(['#efe8d4', '#e0d8c0', '#d8b878'])))
    lx = x + w * .42                                                             # lamp on a bent arm
    g.lathe([(.09, h), (.09, h + .02), (.02, h + .03)], lx, f + .60, 0, I, 12)
    g.tube([(lx, f + .60, h), (lx + .03, f + .60, h + .40), (lx - .16, f + .52, h + .66)], .013, steel(), 6)
    g.lathe([(.035, .10), (.12, -.03), (.112, -.03), (.03, .09)], lx - .20, f + .50, h + .60, paint('#2f6a4a', .3, .2, .4), 14)
    g.ball(lx - .20, f + .50, h + .575, .045, emit('#ffe0a0', 12, 3.6), 8)
    cx = x + .06                                                                  # chair, pushed back
    g.box(cx - .24, cx + .24, f - .02, f + .40, .44, .50, cloth('#4a4038'))
    g.box(cx - .22, cx + .22, f - .04, f + .02, .62, .98, cloth('#4a4038'))
    g.rod((cx, f + .18, .08), (cx, f + .18, .44), .03, steel(), 7)
    for k in range(5):
        a = k * 2 * math.pi / 5 + .3
        g.rod((cx, f + .18, .10), (cx + .26 * math.cos(a), f + .18 + .24 * math.sin(a), .05), .018, I, 5)
    for s_ in (-1, 1):
        g.rod((cx + s_ * .14, f + .02, .48), (cx + s_ * .14, f - .01, .70), .014, I, 5)
    g.build()
    geo.card(ul_note(('1620',), '#e8d890', '#22262c', w=120, h=50), q + .18, h + .355, .20, .075, f + .232, name='tape sharp solid')
    state = {'ob': None}

    def needle(i):
        if state['ob']:
            bpy.data.objects.remove(state['ob'], do_unlink=True)
        t = (-.5, -.1, .35, .62, .2, -.25)[i]
        n = G('needle noink')
        n.poly([(q + .18 - .006, f + .230, h + .205), (q + .18 + .006, f + .230, h + .205), (q + .18 + .006 + .11 * t, f + .230, h + .315), (q + .18 - .006 + .11 * t, f + .230, h + .315)], flat('#a82018'))
        state['ob'] = n.build()
    if name:
        K.anim(name, (U(q) - 1, U(q) + 12, SY(h + .36, f + .23), SY(h + .16, f + .23)), 6, 7, needle, mode='pingpong', wait=[1.5, 5])
    else:
        needle(0)
    b = wall
    if board:
        if b is None:
            b = f + dp + .15
            g = G('foreman board')
            for s_ in (-1, 1):
                g.rod((x + s_ * w * .52, b + .03, 0), (x + s_ * w * .52, b + .03, 2.55), .028, metal('#7a8488', .4, .4, .5), 6)
            g.box(x - w * .54, x + w * .54, b, b + .05, 1.36, 2.62, flat('#a8794c', .95))
            for z in (1.32, 2.60):
                g.box(x - w * .55, x + w * .55, b - .02, b + .06, z, z + .06, wood('#6a4a34'))
            g.build()
        plan(K, u - w * 3.4, 2.02, b, 1.42)
        geo.card(ul_calendar(), x + w * .34, 2.02, .50, .75, b - .012, name='calendar sharp')
        for k, t in enumerate(('list', 'letter')):
            geo.card(ul_sheet(t, 4 + k), x + w * .52 - .07 + .02 * k, 1.66 + .36 * k, .19, .26, b - .02 - .004 * k, rot=r.uniform(-.2, .2), name='paper noink')
    if power:
        _lamp('POINT', (lx - .20, f + .40, h + .50), power * .45, '#ffd8a0', .05)
        o = _lamp('AREA', (x, b - .75 if b else f, 2.9), power, '#ffe0b0', w * .8, size_y=.2)
        geo.aim(o, (x, (b or f) - .1, 1.6))
        K.glow(U(lx - .2), SY(h + .5, f + .5), 26, '#ffd8a0', .15)


def plan(K, u, z=2.0, d=0., w=1.6, strings=True):
    """map of the Old Quarter with the lots that Greyline has bought: red pins, a thread between them. z = its middle in metres, d = depth of the wall, w metres wide"""
    x, h, r = X(u), w * 340 / 520, random.Random(7)
    geo.card(ul_plan(), x, z, w, h, d - .012, .85, name='plan sharp')
    g, pts = G('pins noink'), []
    for k in range(9):
        a, b = x + w * r.uniform(-.44, .40), z + h * r.uniform(-.22, .30)
        g.ball(a, d - .045, b, .020, flat('#d8281c', .25, .6), 7)
        g.rod((a, d - .012, b), (a, d - .045, b), .005, steel(), 4)
        pts.append((a, d - .040, b))
    if strings:
        g.tube([p for p in sorted(pts)[:7]], .0045, flat('#c8302e'), 4)
    g.build()


def lamphooks(g, u, y=128, d=1.2, n=6, empty=4, step=.46, name='KOWAL'):
    """row of miner's lamps on iron hooks; one hook is empty: that lamp is on somebody's head"""
    x0, z = X(u) - (n - 1) * step / 2, Z(y, d)
    g.box(x0 - .28, x0 + (n - 1) * step + .28, d - .045, d, z + .10, z + .24, wood('#6a4a34', .6, .6, .7))
    for i in range(n):
        x = x0 + i * step
        g.tube([(x, d - .04, z + .16), (x, d - .17, z + .14), (x, d - .18, z + .21)], .011, iron(), 5)
        if i == empty:
            geo.text(name, x, z + .175, .075, flat('#f0c84a'), 'PermanentMarker-Regular.ttf', d - .05, .001, 0, width=.36, name='name sharp')
            continue
        m = gold(.10) if i % 3 else paint('#7a8a90', .35, .4, .5)
        g.lathe([(.055, -.30), (.062, -.29), (.062, -.17), (.05, -.15)], x, d - .17, z + .12, m, 12)
        g.lathe([(.05, -.15), (.054, -.13), (.054, -.05), (.045, -.04)], x, d - .17, z + .12, emit('#ffc870', 5, 1.9) if i % 2 == 0 else flat('#e8d8b0', .15, .6), 12)
        g.lathe([(.058, -.04), (.055, -.01), (.02, .02), (0, .025)], x, d - .17, z + .12, m, 12)
        g.tube([(x + math.cos(a) * .035, d - .17, z + .14 + math.sin(a) * .035) for a in _frange(0, 3.2, .4)], .006, iron(), 5)


def molehole(K, u, y=214, d=1.2, w=1.5, h=1.25, planks=3, light=True, power=40):
    """hole in the wall where the Moles come and go: dug through the brick, half boarded up again, candle light and a watcher's lamp inside. Lies on a wall at depth d (needs no opening there)"""
    x, r = X(u), R()
    zb = 0.
    g, n = G('molehole'), 22
    con = [(x + w / 2 * math.cos(math.pi * i / n) * r.uniform(.90, 1.08), zb + h * max(0, math.sin(math.pi * i / n)) ** .7 * r.uniform(.92, 1.06)) for i in range(n + 1)]
    B = [flat(c, .95) for c in ('#a05a46', '#84493a', '#6a4038')]
    g.poly([(a, d - .012, b) for a, b in con], flat('#120c0c', .95, 0.))
    q = [(x + (a - x) * .66, zb + (b - zb) * .70 + .03) for a, b in con]
    g.poly([(a, d - .016, b) for a, b in q], roomwall('#7a4a34', '#ff9a48', .9 if light else .02, .0, h))
    for i in range(n):                                                          # broken bricks around it
        (a, b), n0 = con[i], len(g.v)
        g.rbox(a, d - .05, b - .04, r.uniform(.18, .27), .12, .09, 0, r.choice(B))
        _tilt(g, n0, a, b, r.uniform(-.5, .5))
    for i in range(16):                                                         # earth and rubble pulled out
        a = x + r.gauss(0, w * .34)
        g.rbox(a, d - .22 - r.uniform(0, .28), 0, r.uniform(.08, .22), .12, r.uniform(.05, .10), r.uniform(0, 3), r.choice(B + [flat('#4a3a32', .95)]))
    for k in range(planks):
        z, n0 = zb + h * (.30 + .30 * k), len(g.v)
        g.box(x - w * .62, x + w * (.62 if k != 1 else .20), d - .15, d - .11, z - .07, z + .07, wood('#9a7a54', .6, .7, .7))
        _tilt(g, n0, x, z, r.uniform(-.14, .14))
    g.ball(x + w * .16, d - .10, h * .46, .10, flat('#241a1c', .9), 10)                  # somebody looks out: a dark head with a lamp on it
    g.ball(x + w * .16, d - .12, h * .46 + .05, .105, paint('#d8a830', .4, .4, .5), 10, rz=.075)
    g.ball(x + w * .16, d - .22, h * .46 + .06, .030, emit('#fff0c0', 14, 4.0), 8)
    g.build()
    if light:
        _lamp('POINT', (x, d - .5, h * .5), power, '#ff9a48', .1)
        K.glow(u, SY(h * .5, d), 26, '#ff9a48', .15, flicker='flame')


@drawn
def ul_board(w=640, h=190):
    """the big sign of the cargo vault"""
    p = Pen(w, h, '#3c4a54')
    p.rect(0, 0, w, h, None, 0, '#c8a040', 8)
    p.poly([(34, 120), (92, 24), (150, 120)], '#e4e8e4')
    p.poly([(72, 120), (106, 62), (120, 84), (98, 120)], '#3c4a54')
    p.text('GREYLINE', 'BebasNeue', 122, 392, 72, '#e4e8e4', 440)
    p.rect(8, 136, w - 8, h - 8, '#c8a040')
    p.text('CARGO VAULT.  AUTHORISED CREW ONLY', 'BebasNeue', 38, w / 2, 160, '#22282c', w - 60)
    return _aged(p.done(), 5, .25)


def vaultfloor(K, d=1.2, c='#a09a8c', wet=.40, line=236, bays=(), arcs=(), water=()):
    """floor of the cargo vault: concrete, a worn yellow line (its y or None), painted bay numbers bays = ((u, '1'), ...), tyre marks of the forklift at arcs = (u, ...)"""
    tunnelfloor(K, d=d, c=c, wet=wet, gutter=False, water=water)
    a, b = st.ends(K)
    if line:
        g = G('line noink flat')
        g.quadz(X(a), X(b), D(line) - .11, D(line) + .11, .003, st.line_paint('#c8a040', .66))
        g.build()
    for u, t in bays:
        st.words(K, t, u, (line or 236) + 17, 15, 17, '#c8a040', 0.)
    r = R()
    for u in arcs:
        for k in range(2):
            g, x, y0 = G('tyre noink flat'), X(u), D(258 + 10 * k)
            pts = [(x + 5.2 * math.sin(t), y0 - 5.6 + 5.6 * math.cos(t)) for t in _frange(-.9, 1.0, .09)]
            st.seam(g, pts, .16, 0., flat('#3a3836', .9))
            g.build()


def sheet_vault(K):
    """the cargo vault: arches, engine, iron doors, hoist, cases, the ladder up"""
    dark(K)
    v = Vault(-20, 660)
    v.bay(K, 70, 6.4, no=1)
    b = v.bay(K, 284, 6.6, kind='blind', no=2)
    b.picture(ul_board(), 318, 100, 3.3, .98, out=.05, rough=.4)
    v.bay(K, 498, 6.4, kind='blind', no=3, dp=1.0)
    v.cables(-20, 660, 40, 3)
    v.done()
    vaultfloor(K, bays=((70, '1'), (284, '2'), (498, '3')), arcs=(430,))
    flywheel(K, 'wheel', 236, 132, spin=8., d=1.3, belt=None)
    irondoor(K, 'red', 498, d=1.7, open_=.9)
    monorail(K, 330, 660, 50)
    hoist(K, 'hoist1', 402, 50, 1.9, load='case')
    hoist(K, 'hoist2', 556, 50, 1.2)
    cases(K, 20, 118, 217)
    fileboxes(K, 346, 217)
    g = G('vault things')
    winch(g, 428, 217)
    lamphooks(g, 392, 120, 1.0, n=3, empty=1, step=.4)
    g.build()
    ladder(K, 618, d=1.2)
    gate(K, 618, 214)
    worklight(K, 'work1', 160, 217, (250, 290))
    person('towna', X(450), D(256))
    show(K)


def sheet_foreman(K):
    """the back of the vault: foreman's desk, caged stair, Mole hole, flat wagon"""
    dark(K)
    v = Vault(-20, 660)
    v.bay(K, 330, 6.8, no=5, lamp='#cfeaf4')
    v.picture(ul_safety('hats'), 206, 116, .98, 1.37, out=.03)
    v.picture(ul_safety('quiet'), 456, 112, .90, 1.26, out=.03, rot=.02)
    v.plate(206, 160, 'B 4')
    v.done()
    vaultfloor(K, bays=((330, '5'),), water=((330, 284, 80, 12),))
    cagestair(K, 24, 150, z1=3.2, d=1.15)
    foreman(K, 'radio', 540, 216)
    molehole(K, 208, d=1.2)
    flatcar(K, 330, d=1.6, w=4.)
    lantern(K, 420, 217)
    worklight(K, 'work2', 436, 217, (360, 300), state='flicker')
    gate(K, 624, 214, 1.7, open_=True, sign=None)
    ladder(K, 624, d=1.2)
    tube(K, 'foreman tube', 540, 74, top=30)
    person('townc', X(300), D(262))
    show(K)


for _n, _f in list(globals().items()):
    if _n.startswith('sheet_'):
        _f.size, _f.light, _f.look = getattr(_f, 'size', (640, -28, 360)), getattr(_f, 'light', light), getattr(_f, 'look', LOOK)
