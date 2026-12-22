"""Light rigs. The sun is shaped by an invisible screen, so a room file can say where shade ends and where sun lies on
the road, in screen units, without modelling the houses across the street."""
import bpy

from . import core
from .core import S, TT, CT, Z
from .geo import G, sun as _sun, world as _world
from .shade import flat

FAR = 45.           # metres in front of the facade where the screen stands


def cast_dir(d):
    """room.json cast_shadow direction for people, from the direction the sun travels in"""
    return [round(d[0] / -d[2] / CT, 3), round(d[1] / -d[2] * TT, 3)]


def sky(top, horizon, bottom, strength=1.):
    _world(top, horizon, bottom, strength)
    bpy.context.scene.world.cycles.sampling_method = 'NONE'      # sky light passes the sun screen


def sun(d, power, color, angle=1.2, line=None, patches=(), solid=True):
    """d = direction the light travels (x right, y into the picture, z down).
    line = [(u, y), ...]: on the house fronts everything below this line lies in shade (None = full sun).
    patches = [(u0, u1, y0, y1), ...]: sunlit places on the ground, u0..u1 measured at screen line y0 (far edge), y1 = near edge."""
    o = _sun(d, power, color, angle)
    if line is None:
        return o
    kx, kz = d[0] / d[1], -d[2] / d[1]                            # per metre of depth
    pts = sorted((u / S, Z(y)) for u, y in line)
    holes = []
    for u0, u1, ya, yb in patches:
        a, b = -core.D(ya), -core.D(yb)                           # metres in front of the houses
        holes.append((u0 / S + kx * a, u1 / S + kx * a, -kz * b, -kz * a))
    g = G('sun screen noink')
    lo, x0, x1 = -40. - 24 * kz, pts[0][0] - 60, pts[-1][0] + 60
    m = flat('#000000')
    n0 = len(g.v)
    low = min(z for _, z in pts)
    g.holes(x0, x1, lo, low, holes, 0, .1, m)
    xs = [x0] + [p[0] for p in pts] + [x1]
    zs = [pts[0][1]] + [p[1] for p in pts] + [pts[-1][1]]
    for i in range(len(xs) - 1):
        if xs[i + 1] - xs[i] > 1e-4 and max(zs[i], zs[i + 1]) > low + 1e-4:
            g.poly([(xs[i], 0, low - .01), (xs[i + 1], 0, low - .01), (xs[i + 1], 0, zs[i + 1]), (xs[i], 0, zs[i])], m)
    g.shift(-kx * FAR, -FAR, kz * FAR, n0)
    ob = g.build()
    ob.visible_camera = ob.visible_diffuse = ob.visible_glossy = ob.visible_transmission = ob.visible_volume_scatter = False
    return o


def skyline(u0, u1, y, rng, step=(40, 130), rise=(0, 26), tanks=.35, gaps=.12):
    """a natural shade line: roofs of different height, chimneys, now and then a gap; y = average screen line"""
    pts, u = [], u0
    while u < u1:
        w = rng.uniform(*step)
        h = y - rng.uniform(*rise) + (rng.uniform(18, 40) if rng.random() < gaps else 0)
        pts += [(u, h), (u + w - .05, h)]
        if rng.random() < tanks and w > 50:
            c = u + w * rng.uniform(.3, .7)
            pts[-1:-1] = [(c - 9, h), (c - 8.9, h - 16), (c, h - 21), (c + 8.9, h - 16), (c + 9, h)]
        u += w
    return pts
