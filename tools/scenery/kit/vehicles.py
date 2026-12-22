"""Vehicles that stand in rooms: cars, vans, lorries, the tow truck, the bus, two-wheelers, carts, and rolling stock on its track.

    taxi(K, 320)                                     # near wheels on screen line 219, nose to the right
    van(K, 520, livery='bread', face=-1, side='open')
    v = pickup(K, 200, load='mattress')              # v.scr(a, b, z) = screen point of a point on it, for things you add

u = middle of the vehicle on screen, y = screen line its near wheels stand on, face = 1 / -1 (nose to the right / left).
Lettering is never mirrored. Every function also takes: wall = depth of the wall behind it (0; None = open ground). Where the
strip in front of the wall is too narrow the vehicle is squeezed in depth like stage scenery, so nothing ever sticks in the
wall. z = height of the ground it stands on (ROAD for the roadway), lift = metres its wheels hang above that, tilt = degrees
nose up (pivot = (a, z) it turns about), k = size, d = depth in metres instead of y.
Inside a vehicle: a = metres along it (nose +), b = metres from its near side into the picture, z = up.
"""
import contextlib
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from scn import core, geo
from scn.all import *
from scn.sprites import frame
from . import art2d
from .street import ROAD

BEB, SLAB, LOB, STEN, RIGHT = 'BebasNeue-Regular.ttf', 'AlfaSlabOne-Regular.ttf', 'Lobster-Regular.ttf', 'StardosStencil-Bold.ttf', 'Righteous-Regular.ttf'
CREAM, INK_ = '#efe6d2', '#231826'
ART = 4                      # raise it after a change to a drawing function: pictures are kept in the cache
PAINTS = ('#b5382e', '#2f62a8', '#3a7f5a', '#d39a2e', '#7a3f62', '#d8cdb4', '#4f7f92', '#8c4a2a', '#2f8a8c', '#c8682c')


def R():
    return core.K.rng


def rubber():
    return flat('#24202a', .85, .2)


def dark():
    return flat('#17131b', .95, .1)


def coat(c, dirt=.3, under='#8a7468'):
    """car paint: shiny and clean at dirt 0, dull, chipped and muddy at 1"""
    return paint(c, round(.20 + .35 * dirt, 2), round(.05 + .6 * dirt, 2), round(.2 + .7 * dirt, 2), under=under, coat=round(.7 * (1 - dirt), 2))


def silver():
    return metal('#b4b8c0', .28, .05, .3)


def pane(k=.10):
    """vehicle window you can look through"""
    return glass('#c4d6da', k, .03, .10)


@mats.cached
def glint(k=.15):
    """slanting reflection on a pane"""
    s = mats.Sh('glint')
    return s.pbr((.8, .9, 1.), .5, emit=(.55, .7, 1.), estr=.25, alpha=k)


def along(pts, a):
    """height of the broken line [(a, z), ...] at a; a number or a function will do too"""
    if callable(pts):
        return pts(a)
    if not isinstance(pts, (list, tuple)):
        return pts
    for (a0, z0), (a1, z1) in zip(pts, pts[1:]):
        if a <= a1:
            return z0 + (z1 - z0) * min(1., max(0., (a - a0) / max(a1 - a0, 1e-6)))
    return pts[-1][1]


# ================================================================================================= the workshop
class Veh:
    """a vehicle under construction in its own space (a along, b away from the viewer, z up); done() puts it into the picture"""

    def __init__(s, name, u, y=219, W=1.7, face=1, z=0., wall=0., d=None, lift=0., tilt=0., pivot=(0., 0.), k=1.):
        s.name, s.g, s.f, s.k, s.W = name, G(name), 1 if face >= 0 else -1, k, W
        s.x, s.z, s.d = X(u), z + lift, D(y, z) if d is None else d
        room = 99. if wall is None or s.d > wall - .2 else wall - .03 - s.d
        s.q = min(1., max(.05, (room - .1) / max(W * k - .1, .05)))
        s.t, s.pv = math.radians(tilt), pivot
        s.bulge, s.arches, s.ends, s.turn = [(0., 0.)], [], (-99., 99., .1, .1), 0.

    # ---- from the vehicle's space into the world
    def at(s, a, b=0., z=0.):
        """world point (metres) of a point of the vehicle"""
        if s.t:
            da, dz, c, n = a - s.pv[0], z - s.pv[1], math.cos(s.t), math.sin(s.t)
            a, z = s.pv[0] + da * c - dz * n, s.pv[1] + da * n + dz * c
        b *= s.k
        return s.x + s.f * a * s.k, s.d + (b if b < .1 else .1 + (b - .1) * s.q), s.z + z * s.k

    def scr(s, a, b=0., z=0.):
        """screen point (units) of a point of the vehicle"""
        x, y, zz = s.at(a, b, z)
        return U(x), SY(zz, y)

    def flush(s):
        g = s.g
        g.v = [s.at(*p) for p in g.v]
        if s.f < 0:
            g.f = [tuple(reversed(q)) for q in g.f]
        return g.build()

    @contextlib.contextmanager
    def part(s, name):
        """with v.part('x') as objs: a separate object of the same vehicle (things that blink, swing or turn)"""
        old, s.g = s.g, G(name)
        with grab() as o:
            yield o
            s.flush()
        s.g = old

    def done(s):
        s.flush()
        s.g = G(s.name)
        return s

    # ---- lettering, pictures, people, lamps: never mirrored
    def front(s, z0, z1, a=0.):
        """how far out the near side is between two heights"""
        return min(s.b(a, z) for z in [z0, z1] + [q for q, _ in s.bulge if z0 < q < z1])

    def text(s, t, a, z, h, mat, font=BEB, w=None, b=None, name='veh sharp', out=.004, **k):
        """painted lettering on the near side; h = letter height, w = fit to that width (metres)"""
        x, y, zz = s.at(a, (s.front(z - h / 2, z + h / 2, a) if b is None else b) - out, z)
        return text(t, x, zz, h * s.k, mat if not isinstance(mat, str) else flat(mat, .5), font, y=y, ext=.0015, bev=0, width=w * s.k if w else None, name=name, rot=-s.f * s.t, **k)

    def card(s, path, a, z, w, h, b=None, out=.004, rot=0., name='card sharp', flip=False, rough=.6, glow=0., fade=0., tint=None):
        """picture on the near side, leaning with it; a, z = its centre"""
        c, n, q = math.cos(rot), math.sin(rot), []
        for p, o in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)):
            q.append((a + s.f * (p * c - o * n), z + p * n + o * c))
        e = [s.b(*p) if b is None else b for p in q]
        if b is None:                                                   # bring it in front of the crease lines it crosses
            za, zb_, ba, bb = q[0][1], q[2][1], (e[0] + e[1]) / 2, (e[2] + e[3]) / 2
            over = [ba + (bb - ba) * (y - za) / (zb_ - za) - s.b(a, y) for y in [y for y, _ in s.bulge if za < y < zb_]]
            e = [p - max([0.] + over) for p in e]
        me = bpy.data.meshes.new(name)
        me.from_pydata([s.at(p, o - out, zz) for (p, zz), o in zip(q, e)], [], [(0, 1, 2, 3)])
        geo._uv(me, flip)
        me.materials.append(picture(path, rough, glow, fade, tint))
        return link(bpy.data.objects.new(name + ' flat', me))

    def who(s, a, b, top, k=.66, cid=None, dress=None, back=False, anim='idle', i=0, **m):
        """somebody inside: top = height of the crown of the head as seen against the near side; back=True looks towards the tail"""
        r = R()
        c = cid or r.choice(['towna', 'townb', 'townc', 'townd'])
        dr = 0 if cid else r.randrange(1, 9) if dress is None else dress
        x, y, z = s.at(a, b, top)
        z -= (y - s.d) * core.ST / core.CT                              # who sits deeper in the picture must not climb out of the window
        return person(c, x, y, z - frame(c, anim, i)[2] * k * s.k / (2 * S * core.CT), anim, i, flip=(s.f < 0) != back, k=k * s.k, dress=dr, **m)

    def lamp(s, a, b, z, power, color='#ffe2a8', to=None, spot=70, size=.06):
        """a point lamp, or a beam towards to=(a, b, z)"""
        o = light('SPOT' if to else 'POINT', s.at(a, b, z), power, color, size, spot=spot if to else None)
        return aim(o, s.at(*to)) if to else o

    def glow(s, a, b, z, r, color, energy=.14, **k):
        core.K.glow(*s.scr(a, b, z), r * s.k, color, energy, **k)

    # ---- bodywork
    def b(s, a, z):
        """how far in the near side lies at (a, z): bulge over the height, rounded corners at both ends"""
        a0, a1, r0, r1 = s.ends
        t = (a - a1 + r1) / r1 if a > a1 - r1 else (a0 + r0 - a) / r0 if a < a0 + r0 else 0.
        return along(s.bulge, z) + s.turn * (1 - math.sqrt(max(0., 1 - min(t, 1.) ** 2)))

    def cuts(s, a0, a1, *lines):
        """upright cuts a panel needs between a0 and a1"""
        e0, e1, r0, r1 = s.ends
        c = [a0, a1] + [x + r * math.cos(math.pi * i / 14) for x, r, _ in s.arches for i in range(15)]
        if s.turn:
            c += [e1 - r1 + r1 * t for t in (0, .45, .75, .92, 1)] + [e0 + r0 - r0 * t for t in (0, .45, .75, .92, 1)]
        for q in lines:
            c += [p[0] for p in q] if isinstance(q, (list, tuple)) else []
        c, out = sorted(x for x in c if a0 - 1e-6 <= x <= a1 + 1e-6), []
        for x in c:
            if not out or x - out[-1] > 5e-4:
                out.append(x)
        return out

    def side(s, a0, a1, lo, hi, mat, lift=0., far=False, arches=True):
        """panel of the body between two lines: follows its bulge, its corners and the wheel arches; lift = trim stands off that much"""
        c, lev = s.cuts(a0, a1, lo, hi), [z for z, _ in s.bulge]
        for p, q in zip(c, c[1:]):
            m = (p + q) / 2
            ar = next((r for r in s.arches if arches and abs(m - r[0]) < r[1]), None)
            low = [max(along(lo, a), ar[2] + math.sqrt(max(0., ar[1] ** 2 - (a - ar[0]) ** 2))) if ar else along(lo, a) for a in (p, q)]
            top = [max(along(hi, a), z) for a, z in zip((p, q), low)]
            zs = [low] + [[min(max(z, l), h) for l, h in zip(low, top)] for z in lev] + [top]
            for (z0, z1), (z2, z3) in zip(zs, zs[1:]):
                if z2 - z0 > 1e-4 or z3 - z1 > 1e-4:
                    pts = [(a, s.b(a, z) - lift, z) for a, z in ((p, z0), (q, z1), (q, z3), (p, z2))]
                    s.g.poly([(a, s.W - b, z) for a, b, z in reversed(pts)] if far else pts, mat)

    def seam(s, pts, w=.014, mat=None, lift=.003):
        """door gap or thin line on the near side through [(a, z), ...]"""
        m = mat or dark()
        for (a0, z0), (a1, z1) in zip(pts, pts[1:]):
            n = max(1, int(abs(z1 - z0) / .1)) if len(s.bulge) > 1 or s.turn else 1
            q = math.hypot(a1 - a0, z1 - z0) or 1.
            da, dz = -(z1 - z0) / q * w / 2, (a1 - a0) / q * w / 2
            for i in range(n):
                (ax, zx), (ay, zy) = [(a0 + (a1 - a0) * t, z0 + (z1 - z0) * t) for t in (i / n, (i + 1) / n)]
                p = [(ax - da, zx - dz), (ay - da, zy - dz), (ay + da, zy + dz), (ax + da, zx + dz)]
                s.g.poly([(a, s.b(a, z) - lift, z) for a, z in p], m)

    def deck(s, a0, a1, line, mat, crown=.03, inset=0., n=6, lift=0.):
        """skin from the near to the far upper edge: bonnet, boot, roof"""
        g, c, b0 = s.g, s.cuts(a0, a1, line), len(s.g.v)
        for a in c:
            z = along(line, a)
            e = s.b(a, z) + inset
            g.v += [(a, e + (s.W - 2 * e) * j / n, z + lift + crown * math.sin(math.pi * j / n)) for j in range(n + 1)]
        for i in range(len(c) - 1):
            for j in range(n):
                q = b0 + i * (n + 1) + j
                g.face((q, q + n + 1, q + n + 2, q + 1), mat, True)

    def plan(s, prof, z0, z1, mat, top=None):
        """outline [(a, b)] seen from above, counter-clockwise, pulled up from z0 to z1 (bumpers, steps)"""
        g, n, b = s.g, len(prof), len(s.g.v)
        g.v += [(a, y, z0) for a, y in prof] + [(a, y, z1) for a, y in prof]
        for i in range(n):
            j = (i + 1) % n
            g.face((b + i, b + j, b + n + j, b + n + i), mat)
        g.face([b + n + i for i in range(n)], top or mat)
        g.face([b + i for i in reversed(range(n))], mat)

    def house(s, e, zb, zs, zt, zr, b0, b1, mat, gl, trim=None, roof=None, crown=.05, slope=0.):
        """cabin: e = its upright edges from front to back [(a at the belt, a at the roof, what follows: p pillar, g glass, o hole)];
        zb belt, zs and zt lower and upper edge of the glass, zr roof; b0, b1 = how far in it stands at belt and roof"""
        g = s.g

        def pt(q, z, far=False, inn=0.):
            t = (z - zb) / (zr - zb)
            b = b0 + (b1 - b0) * t + inn
            return q[0] + (q[1] - q[0]) * t, s.W - b if far else b, z

        def quad(P, Q, z0, z1, m, far, inn=0.):
            p = [pt(Q, z0, far, inn), pt(P, z0, far, inn), pt(P, z1, far, inn), pt(Q, z1, far, inn)]
            g.poly(p[::-1] if far else p, m)
        for far in (False, True):
            for i, (P, Q) in enumerate(zip(e, e[1:])):
                if P[2] == 'p':
                    quad(P, Q, zb, zr, mat, far)
                else:
                    if P[2] == 'g' or far:
                        quad(P, Q, zb, zs, mat, far)
                    quad(P, Q, zt, zr, mat, far)
                    if not far and P[2] == 'g':
                        quad(P, Q, zs, zt, gl, far, .03)
                        for t0, t1 in ((.52, .64), (.70, .74)):         # light falls across the pane
                            lo, hi = [pt(Q, zs + .01, inn=.026), pt(P, zs + .01, inn=.026)], [pt(Q, zt - .01, inn=.026), pt(P, zt - .01, inn=.026)]
                            mx = lambda e_, t: tuple(e_[0][i] + (e_[1][i] - e_[0][i]) * t for i in range(3))
                            g.poly([mx(lo, t0 - .28), mx(lo, t1 - .28), mx(hi, t1 + .14), mx(hi, t0 + .14)], glint())
                    if trim and not far and P[2] == 'g':
                        w = .022
                        k = lambda q, da: (q[0] + da, q[1] + da)
                        quad(P, Q, zs - .004, zs + w, trim, far, -.006)
                        quad(P, Q, zt - w, zt + .004, trim, far, -.006)
                        quad(P, k(P, -w), zs, zt, trim, far, -.006)
                        quad(k(Q, w), Q, zs, zt, trim, far, -.006)
        A, Z_ = e[0], e[-1]
        for q, sg in ((A, 1), (Z_, -1)):                               # windscreen, rear window: black rubber round the glass
            p = [(q[0], b0, zb), (q[0], s.W - b0, zb), (q[1], s.W - b1, zr), (q[1], b1, zr)]
            in_ = [tuple(sum(p[j][i] * w for j, w in enumerate(ws)) for i in range(3)) for ws in ((.84, .06, .04, .06), (.06, .84, .06, .04), (.04, .06, .84, .06), (.06, .04, .06, .84))]
            g.poly(in_ if sg > 0 else in_[::-1], gl)
            for j in range(4):
                k = (j + 1) % 4
                f = [p[j], p[k], in_[k], in_[j]]
                g.poly(f if sg > 0 else f[::-1], trim or rubber())
        n, m = 6, 5
        base, rm = len(g.v), roof or mat
        for i in range(m + 1):
            t = i / m
            a, z = A[1] + (Z_[1] - A[1]) * t, zr + .03 * math.sin(math.pi * t) + slope * t
            g.v += [(a, b1 + (s.W - 2 * b1) * j / n, z + crown * math.sin(math.pi * j / n) ** .7) for j in range(n + 1)]
        for i in range(m):
            for j in range(n):
                q = base + i * (n + 1) + j
                g.face((q, q + 1, q + n + 2, q + n + 1), rm, True)
        g.tube([(A[1], b1 - .008, zr), ((A[1] + Z_[1]) / 2, b1 - .008, zr + .025 + slope / 2), (Z_[1], b1 - .008, zr + slope)], .012, trim or mat, 5)
        s.bulge = [q for q in s.bulge if q[0] <= zb] + [(zb + .001, b0), (zr, b1)]           # so that lettering finds the wall up here too

    def wall(s, a0, a1, lo, hi, mat, holes=(), **k):
        """side() with openings [(a0, a1, z0, z1)]"""
        c = sorted({a0, a1, *[min(max(x, a0), a1) for h in holes for x in h[:2]]})
        for p, q in zip(c, c[1:]):
            z = lo
            for h in sorted((h for h in holes if h[0] < (p + q) / 2 < h[1]), key=lambda h: h[2]):
                s.side(p, q, z, h[2], mat, **k)
                z = h[3]
            s.side(p, q, z, hi, mat, **k)

    def window(s, a0, a1, z0, z1, gl=None, r=.06, rim=None, w=.035, inn=.03, shine=True, b=None):
        """pane with a rounded rubber rim, for an opening a0..a1, z0..z1"""
        g, rim, B = s.g, rim or rubber(), (lambda a, z: s.b(a, z)) if b is None else (lambda a, z: b)
        c = [(a0 + w + r, z0 + w + r, 180), (a1 - w - r, z0 + w + r, 270), (a1 - w - r, z1 - w - r, 0), (a0 + w + r, z1 - w - r, 90)]
        pts = [(x + r * math.cos(math.radians(t + 22.5 * i)), z + r * math.sin(math.radians(t + 22.5 * i)), k) for k, (x, z, t) in enumerate(c) for i in range(5)]
        cor = [(a0 - .008, z0 - .008), (a1 + .008, z0 - .008), (a1 + .008, z1 + .008), (a0 - .008, z1 + .008)]
        for i, (x, z, k) in enumerate(pts):
            x2, z2, k2 = pts[(i + 1) % len(pts)]
            p = [cor[k], cor[k2], (x2, z2), (x, z)] if k != k2 else [cor[k], (x2, z2), (x, z)]
            g.poly([(a, B(a, zz) - .006, zz) for a, zz in p], rim)
        if gl:
            g.poly([(a, B(a, z) + inn, z) for a, z, _ in pts], gl)
        if shine:
            for t0, t1 in ((.50, .64), (.72, .77)):
                q = [(a0 + w + (a1 - a0 - 2 * w) * t, z) for t, z in ((t0 - .25, z0 + w + .01), (t1 - .25, z0 + w + .01), (t1 + .12, z1 - w - .01), (t0 + .12, z1 - w - .01))]
                g.poly([(a, B(a, z) + inn - .005, z) for a, z in q], glint())

    # ---- running gear
    def wheel(s, a, r=.32, w=.2, b=.05, kind='cap', white=False, rim=None, z=0., far=True):
        """the two wheels of an axle; kind: cap (chrome), steel (bare), slots, star, truck, twin"""
        g, zc, W = s.g, r + z, s.W
        g.lathe([(r * .62, .05), (r * .64, .0), (r * .78, -.014), (r * .94, -.008), (r, .02), (r, w - .02), (r * .94, w), (r * .5, w)], a, b, zc, rubber(), 28, 'y')
        if white:
            g.lathe([(r * .70, -.0165), (r * .84, -.0185)], a, b, zc, flat('#e8e0d0', .6), 28, 'y')
        st = rim or silver()
        disc = {'cap': [(.64, .0), (.60, .03), (.48, .035), (.46, .0)], 'steel': [(.64, 0), (.60, .04), (.44, .02), (.36, .045), (.2, .04), (.18, -.0), (0, -.005)],
                'slots': [(.64, 0), (.60, .035), (.28, .015), (.24, -.02), (0, -.03)], 'star': [(.64, 0), (.6, .06), (0, .06)],
                'truck': [(.62, 0), (.57, .07), (.36, .10), (.32, .03), (.21, .02), (.19, -.07), (.08, -.09), (0, -.09)],
                'twin': [(.62, 0), (.58, .16), (.34, .18), (.30, .10), (.17, .09), (.15, .02), (0, .01)]}[kind]
        g.lathe([(r * p, h) for p, h in disc], a, b, zc, st, 28, 'y')
        if kind == 'cap':
            g.lathe([(r * .47, -.002), (r * .43, -.018), (r * .30, -.012), (r * .27, -.026), (r * .12, -.040), (0, -.042)], a, b, zc, chrome(), 24, 'y')
        elif kind == 'star':
            for i in range(5):
                t = i * 2 * math.pi / 5 + .3
                p = [(a + r * q * math.cos(t + o), zc + r * q * math.sin(t + o)) for q, o in ((.10, -1.2), (.60, -.20), (.60, .20), (.10, 1.2))]
                g.poly([(x, b + .008, zz) for x, zz in p], st)
            g.lathe([(r * .17, .0), (r * .12, -.012), (0, -.014)], a, b, zc, chrome(), 14, 'y')
        n, q, e = {'slots': (8, .44, .010), 'steel': (8, .40, .018), 'truck': (10, .46, .072), 'twin': (8, .46, .165)}.get(kind, (0, 0, 0))
        for i in range(n):
            t = (i + .5) * 2 * math.pi / n
            x, zz, o = a + r * q * math.cos(t), zc + r * q * math.sin(t), r * (.075 if n > 8 else .07)
            g.poly([(x + o * math.cos(p), b + e, zz + o * math.sin(p)) for p in (k * math.pi / 3 for k in range(6))], dark())
        if far:
            g.lathe([(0, 0), (r * .94, 0), (r, .02), (r, w - .02), (0, w)], a, W - b - w, zc, rubber(), 18, 'y')

    def seat(s, a, b0, b1, z, mat, back=.62, head=True):
        """seat with its back; z = top of the cushion"""
        g = s.g
        g.slab([(a - .26, z - .16), (a + .28, z - .14), (a + .30, z), (a - .24, z - .03)], b0, b1, mat)
        g.slab([(a - .36, z - .1), (a - .20, z - .06), (a - .29, z + back), (a - .41, z + back - .02)], b0, b1, mat)
        if head:
            m = (b0 + b1) / 2
            g.box(a - .42, a - .33, m - .12, m + .12, z + back + .02, z + back + .17, mat)

    def helm(s, a, b, z, r=.19, lean=.42):
        """steering wheel"""
        c = math.sqrt(1 - lean ** 2)
        s.g.tube([(a + r * math.sin(t) * lean, b + r * math.cos(t), z + r * math.sin(t) * c) for t in (k * math.pi / 9 for k in range(19))], .014, dark(), 5, False)
        s.g.tube([(a, b, z), (a + .28 * c, b, z - .28 * lean - .1)], .02, dark(), 5)

    def shade(s, a0, a1, z=.2, top=.62):
        """dark inside of the body: floor, wheel boxes, everything the camera must not look through"""
        s.g.box(a0, a1, .30, s.W - .06, z, top, dark())


# ================================================================================================= small pictures
@art2d.cached
def veh_mud(seed=0, w=220, h=90, c='#4e4038', v=1):
    """spray of dried mud, thickest at the bottom"""
    r, im = random.Random(seed), Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d, rgb = ImageDraw.Draw(im), tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
    for _ in range(420):
        t = r.random() ** .6
        x, y, q = r.gauss(w * .45, w * .2), h * t, r.uniform(.4, 2.6) * (.4 + t)
        d.ellipse((x - q, y - q * .8, x + q, y + q * .8), fill=rgb + (r.randrange(90, 220),))
    return im.filter(ImageFilter.GaussianBlur(.5))


# ---- painted van sides
def _motif(d, kind, cx, cy, m, k=INK_, bg=(0, 0, 0, 0)):
    """small bold picture for a van side, m texels across"""
    w = max(2, int(m * .035))
    E = lambda x, y, rx, ry, c, o=k: d.ellipse((cx + (x - rx) * m, cy + (y - ry) * m, cx + (x + rx) * m, cy + (y + ry) * m), fill=c, outline=o, width=w if o else 0)
    P = lambda pts, c, o=k: (d.polygon([(cx + x * m, cy + y * m) for x, y in pts], fill=c), o and d.line([(cx + x * m, cy + y * m) for x, y in pts + pts[:2]], fill=o, width=w, joint='curve'))
    L = lambda pts, c=k, q=1.: d.line([(cx + x * m, cy + y * m) for x, y in pts], fill=c, width=max(1, int(w * q)), joint='curve')
    B = lambda x0, y0, x1, y1, r, c, o=k: d.rounded_rectangle((cx + x0 * m, cy + y0 * m, cx + x1 * m, cy + y1 * m), r * m, fill=c, outline=o, width=w if o else 0)
    A = lambda x, y, rx, ry, a0, a1, c=k, q=1.: d.arc((cx + (x - rx) * m, cy + (y - ry) * m, cx + (x + rx) * m, cy + (y + ry) * m), a0, a1, fill=c, width=max(1, int(w * q)))
    if kind == 'loaf':
        for x in (-.3, 0, .3):
            E(x, -.08, .22, .2, '#d08a3a')
        B(-.5, -.1, .5, .24, .1, '#d08a3a')
        for x in (-.3, 0, .3):
            E(x, -.08, .195, .175, '#d08a3a', None)
            L([(x - .08, .02), (x + .08, -.18)], '#f2cf8a', 1.8)
        for x in (-.22, 0, .22):
            L([(x, -.32), (x + .03, -.38), (x - .03, -.44), (x, -.5)], '#e8dcc8', 1.2)
    elif kind == 'fish':
        P([(.26, .0), (.5, -.2), (.44, .0), (.5, .2)], '#5aa0b0')
        P([(-.08, -.18), (.08, -.32), (.16, -.14)], '#5aa0b0')
        E(-.08, 0, .4, .2, '#8ac4cc')
        for x in (-.02, .1, .2):
            A(x, 0, .06, .1, 270, 90, q=.8)
        E(-.32, -.05, .045, .045, '#ffffff')
        E(-.32, -.05, .018, .018, k, None)
        A(-.42, .02, .12, .1, 10, 80)
    elif kind == 'daisy':
        L([(0, .1), (.03, .5)], '#3a7a44', 1.6)
        P([(.03, .4), (.2, .26), (.12, .44)], '#4a9a54')
        for i in range(9):
            t = i * 6.2832 / 9
            E(.21 * math.cos(t), -.1 + .21 * math.sin(t), .12, .12, '#fff4ea')
        E(0, -.1, .14, .14, '#f0b030')
    elif kind == 'shirt':
        P([(-.18, -.34), (-.46, -.18), (-.36, .02), (-.24, -.06), (-.24, .4), (.24, .4), (.24, -.06), (.36, .02), (.46, -.18), (.18, -.34), (.08, -.26), (-.08, -.26)], '#fbf6ea')
        for y in (-.1, .06, .22):
            E(0, y, .02, .02, k, None)
        for x, y, q in ((-.4, .28, .09), (.38, .3, .07), (.42, .14, .045), (-.46, .12, .04)):
            E(x, y, q, q, '#bfe4f4')
    elif kind == 'mouse':
        A(-.42, .2, .16, .16, 90, 260, '#8a7a8a', 1.6)
        E(-.1, .12, .28, .2, '#9a8a98')
        E(.2, -.08, .19, .17, '#9a8a98')
        E(.08, -.28, .11, .11, '#e8a8b0')
        E(.30, -.27, .09, .09, '#e8a8b0')
        E(.24, -.1, .028, .034, k, None)
        E(.39, -.03, .03, .025, '#d05a6a')
        B(.22, .14, .5, .36, .03, '#a05a34')
        A(.36, .14, .06, .05, 180, 360, q=1.2)
        L([(.05, .2), (.24, .15)], '#9a8a98', 2.2)
    elif kind == 'piano':
        for x, y in ((-.34, .5), (-.22, .5), (.2, .5), (.32, .5)):
            L([(x, .2), (x + .02, y - .04)], '#3a5a8a', 2.8)
            L([(x + .0, y - .02), (x + .09, y - .02)], k, 2.4)
        B(-.46, -.36, .46, .22, .04, '#7a3a2a')
        B(-.46, -.42, .46, -.33, .03, '#8f4a34')
        B(-.42, -.1, .42, .0, .01, '#f6efe0')
        for i in range(1, 12):
            x = -.42 + .07 * i
            L([(x, -.1), (x, .0)], k, .6)
        L([(-.14, -.3), (.14, -.3), (.14, -.17), (-.14, -.17), (-.14, -.3)], '#e8c070', .8)
    elif kind == 'tv':
        L([(-.02, -.28), (-.2, -.5)], k, 1)
        L([(.02, -.28), (.22, -.48)], k, 1)
        B(-.42, -.3, .42, .32, .08, '#b06a34')
        B(-.34, -.22, .18, .24, .08, '#a8dce0')
        E(-.18, -.04, .03, .045, k, None)
        E(.02, -.04, .03, .045, k, None)
        A(-.08, .04, .11, .1, 20, 160)
        for y in (-.12, .06):
            E(.30, y, .05, .05, '#f0e4c8')
        for x in (-.28, .28):
            L([(x, .32), (x * 1.2, .44)], k, 1.4)
    elif kind == 'bottle':
        P([(-.05, -.46), (.05, -.46), (.06, -.2), (.15, -.04), (.15, .42), (-.15, .42), (-.15, -.04), (-.06, -.2)], '#e8762a')
        B(-.15, .02, .15, .24, .01, '#fbf0d8')
        B(-.06, -.5, .06, -.43, .01, '#e8e4dc')
        for x, y, q in ((-.3, -.2, .06), (.3, -.3, .05), (.34, -.04, .035), (-.34, .06, .03)):
            E(x, y, q, q, '#fbe0b0')
        L([(-.09, -.02), (-.09, .38)], '#ffd8a0', .9)
    elif kind == 'ice':
        P([(-.36, -.2), (0, -.4), (.36, -.2), (0, .0)], '#e8fafc')
        P([(-.36, -.2), (0, .0), (0, .42), (-.36, .2)], '#a8dcec')
        P([(.36, -.2), (0, .0), (0, .42), (.36, .2)], '#7ac0dc')
        L([(-.28, -.08), (-.28, .12)], '#ffffff', 1.6)
        L([(-.2, -.02), (-.2, .06)], '#ffffff', 1.2)
    elif kind == 'sausage':
        for x, y, t in ((-.3, .1, -.5), (0, -.05, .2), (.3, .1, .5)):
            P([(x + .2 * math.cos(q) * math.cos(t) - .085 * math.sin(q) * math.sin(t), y + .2 * math.cos(q) * math.sin(t) + .085 * math.sin(q) * math.cos(t)) for q in (i * 6.2832 / 24 for i in range(24))], '#b8452e')
            L([(x - .1 * math.cos(t), y - .1 * math.sin(t) - .035), (x + .1 * math.cos(t), y + .1 * math.sin(t) - .035)], '#f0a080', 1.4)
    elif kind == 'orange':
        E(0, .06, .32, .32, '#f08a24')
        A(-.04, .02, .22, .22, 190, 260, '#ffd090', 1.8)
        P([(.0, -.24), (.2, -.44), (.34, -.34), (.14, -.24)], '#4a9a4a')
        L([(0, -.22), (-.02, -.36)], '#5a3a24', 1.6)
    elif kind == 'key':
        E(-.24, 0, .2, .2, '#e8b840')
        E(-.24, 0, .08, .08, bg)
        B(-.06, -.05, .44, .05, .01, '#e8b840')
        B(.26, .04, .32, .18, .01, '#e8b840')
        B(.38, .04, .44, .14, .01, '#e8b840')
    elif kind == 'moon':
        a = [(.36 * math.cos(t), .36 * math.sin(t)) for t in (math.radians(55 + 250 * i / 24) for i in range(25))]
        P(a + [(.13 + .27 * math.cos(t), .27 * math.sin(t)) for t in (math.radians(285 - 210 * i / 20) for i in range(21))], '#ffe6a0')
        for x, y in ((.34, -.3), (.42, .1), (.2, .02)):
            E(x, y, .025, .025, '#ffe6a0', None)
    elif kind == 'paper':
        P([(-.3, -.4), (.3, -.34), (.26, .42), (-.34, .36)], '#f4ecd8')
        L([(-.22, -.24), (.2, -.2)], k, 3)
        for y in (-.06, .06, .18):
            L([(-.24, y), (-.02, y + .02)], '#8a8088', 1)
            L([(.04, y + .02), (.2, y + .035)], '#8a8088', 1)
        A(.36, -.1, .12, .16, 270, 90, q=.8)


@art2d.cached
def veh_livery(title, sub='', note='', pic=None, c1='#b03028', c2='#3a2430', c3='#e8b850', w=3., h=1.3, style='script', wear=.1, seed=0, v=1):
    """painted side of a van or lorry on clear ground; style: script, slab, stripes, plain, stencil. c1 title, c2 small print, c3 ornament"""
    q = 170 * 2
    W, H = int(w * q), int(h * q)
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    tf = {'script': LOB, 'slab': SLAB, 'stripes': RIGHT, 'plain': 'PoiretOne-Regular.ttf', 'stencil': STEN}[style]
    sh = c2 if sum(core.lin(c2)) < .6 else core.shade(c3, -.55)                      # drop shadow: always the darker one
    x0, x1, st = W * .02, W * .98, style == 'stripes'
    if st:
        for i, c in enumerate((c1, c3, sh)):
            y = H * (.80 + i * .065)
            z = [(0, y - H * (.42 - i * .02)), (W * (.10 + .02 * i), y - H * (.42 - i * .02)), (W * (.27 + .012 * i), y), (W, y)]
            d.line(z, fill=c, width=int(H * .05), joint='curve')
        x0 = W * .25
    if pic:
        m = H * .42 if st else min(H * .74, W * .30)
        cx, cy = (W * .13, H * .22) if st else (x0 + m * .56, H * .5)
        if style in ('script', 'slab', 'stencil'):
            d.ellipse((cx - m * .56, cy - m * .56, cx + m * .56, cy + m * .56), fill=c3)
            d.ellipse((cx - m * .52, cy - m * .52, cx + m * .52, cy + m * .52), outline=c2, width=max(2, int(m * .018)))
        _motif(d, pic, cx, cy, m * .86, bg=c3 if not st else (0, 0, 0, 0))
        x0 = x0 if st else cx + m * .66
    ww, lines = x1 - x0, title.split('|')
    fs = [art2d.fit(d, t, tf, ww * .97, H * (.44 if sub else .7) * (1.25 if len(lines) == 1 else .86 / len(lines) * 1.6)) for t in lines]
    bx = [d.textbbox((0, 0), t, font=f) for t, f in zip(lines, fs)]
    small = [(t, art2d.fit(d, t, fn, ww * .94, H * k)) for t, fn, k in ((sub, 'BarlowCondensed-Bold.ttf' if style != 'stencil' else STEN, .16), (note, 'Barlow-SemiBold.ttf', .105)) if t]
    hs = [q[3] - q[1] for q in bx] + [f.size * .82 for _, f in small]
    gap = H * .055
    y = max(H * .02, (H * (.76 if st else 1.) - sum(hs) - gap * (len(hs) - 1)) / 2)
    o = max(2, int(H * .013))
    for t, f, q, hh in zip(lines, fs, bx, hs):
        tx, ty = x0 + (ww - (q[2] - q[0])) / 2 - q[0], y - q[1]
        if style in ('script', 'slab', 'stripes'):
            d.text((tx + o * 1.6, ty + o * 1.6), t, font=f, fill=sh)
        d.text((tx, ty), t, font=f, fill=c1, stroke_width=o if style == 'script' else 0, stroke_fill=c3 if style == 'script' else None)
        y += hh + gap
    if style == 'script' and small:
        d.line([(x0 + ww * .08, y - gap * .2), (x0 + ww * .5, y - gap * .5), (x0 + ww * .92, y - gap * .2)], fill=c1, width=int(H * .016), joint='curve')
        y += gap * .4
    for (t, f), hh in zip(small, hs[len(lines):]):
        d.text((x0 + (ww - d.textlength(t, font=f)) / 2, y - f.size * .18), t, font=f, fill=c2)
        y += hh + gap * .7
    if wear:
        lo = int(40 + 90 * wear)
        im.putalpha(art2d._rough(im.getchannel('A'), seed + 5, 7, lo, lo + 40))
    return im.resize((W // 2, H // 2), Image.LANCZOS)


@art2d.cached
def veh_ad(name='soda', w=3., h=.57, v=1):
    """wide printed advert for the side of a bus: picture on the left, one line to remember"""
    a, b, pic, bg, c1, c2 = {'soda': ('FIZZ', 'SHAKE IT. SEE IF WE CARE.', 'bottle', '#f6e2b0', '#d8481c', '#3a2430'), 'bread': ("Harmon's", 'WARM AT FIVE. GONE BY NINE.', 'loaf', '#8a3028', '#ffe0a0', '#fbf0dc'),
                             'bedding': ('Good Night', 'MATTRESSES, NEARLY NEW', 'moon', '#3c3c7c', '#ffe6a0', '#e4e0f4'), 'laundry': ('BRIGHTSIDE', 'WE NEVER ASK ABOUT THE STAINS', 'shirt', '#e4eef4', '#2c62c0', '#223050'),
                             'meat': ("Kowalski's", 'DO NOT FOLLOW THIS BUS HUNGRY', 'sausage', '#f6e6cc', '#a82a2a', '#4a1c20'), 'tv': ('ORBIT TV', 'IT IS USUALLY THE PLUG', 'tv', '#c8582c', '#fff0d0', '#ffe0a0')}[name]
    W, H = int(w * 340), int(h * 340)
    im = Image.new('RGB', (W, H), bg)
    d = ImageDraw.Draw(im)
    for i in range(14):                                                 # sun rays behind the picture
        t0, t1 = math.radians(i * 26), math.radians(i * 26 + 13)
        d.polygon([(H * .72, H * .5), (H * .72 + W * math.cos(t0), H * .5 + W * math.sin(t0)), (H * .72 + W * math.cos(t1), H * .5 + W * math.sin(t1))], fill=core.shade(bg, .10))
    _motif(d, pic, H * .72, H * .5, H * .84)
    fn = LOB if a != a.upper() else SLAB
    x0, x1 = H * 1.42, W * .985
    f1, f2 = art2d.fit(d, a, fn, (x1 - x0) * .96, H * .66), art2d.fit(d, b, 'BarlowCondensed-Bold.ttf', (x1 - x0) * .98, H * .30)
    q = d.textbbox((0, 0), a, font=f1)
    d.text((x0 + H * .025, H * .33 - (q[1] + q[3]) / 2 + H * .02), a, font=f1, fill=c2 if name != 'bread' else '#4a1814')
    d.text((x0, H * .33 - (q[1] + q[3]) / 2), a, font=f1, fill=c1)
    q = d.textbbox((0, 0), b, font=f2)
    d.text((x0, H * .80 - (q[1] + q[3]) / 2), b, font=f2, fill=c2)
    return im.resize((W // 2, H // 2), Image.LANCZOS)


LIVERY = {      # body colour, then veh_livery(title, sub, note, pic, c1, c2, c3, style)
    'bread': ('#ecdcb4', dict(title="Harmon's", sub='BREAD & ROLLS', note='We are up so you can sleep.', pic='loaf', c1='#b03028', c2='#4a2a24', c3='#f0b848', style='script')),
    'fish': ('#2f7f8c', dict(title='BIANCHI|& SON', sub='FISH THAT WAS SWIMMING AT FOUR', pic='fish', c1='#fbf0d8', c2='#f6d684', c3='#f0c860', style='slab')),
    'flowers': ('#4f8f68', dict(title="Petal's", sub='FLOWERS FOR SORRY', note='Open late on Fridays.', pic='daisy', c1='#fff2e4', c2='#ffe0d4', c3='#e87a9a', style='script')),
    'laundry': ('#e6e2ea', dict(title='BRIGHTSIDE', sub='LAUNDRY & LINEN', note='We never ask about the stains.', pic='shirt', c1='#2c62c0', c2='#223050', c3='#7ac0dc', style='stripes')),
    'movers': ('#d8a030', dict(title='TWO GUYS|& A PIANO', sub='MOVING. CAREFULLY. MOSTLY.', pic='piano', c1='#2a2030', c2='#7a2a24', c3='#f4e0b0', style='slab')),
    'tv': ('#c8582c', dict(title='ORBIT TV', sub='REPAIRS IN YOUR HOME', note='It is usually the plug.', pic='tv', c1='#fff0d0', c2='#3a1a1c', c3='#f0c040', style='stripes')),
    'soda': ('#e8dcc0', dict(title='FIZZ', sub='ORANGE SODA', note='Shake it. See if we care.', pic='bottle', c1='#e8641e', c2='#5a2418', c3='#f6b83c', style='script')),
    'pest': ('#3a4458', dict(title='MIDNIGHT', sub='PEST CONTROL', note='They moved in. We move them out.', pic='mouse', c1='#f4d060', c2='#d8dce8', c3='#8a94b0', style='slab')),
    'ice': ('#dfeaf0', dict(title='POLAR ICE', sub='BLOCKS, CUBES, PEACE AND QUIET', pic='ice', c1='#1f5f9a', c2='#1f3a5a', c3='#a8d8ec', style='slab')),
    'meat': ('#f0e6d6', dict(title="Kowalski's", sub='SAUSAGES & HAMS', note='Do not follow this van hungry.', pic='sausage', c1='#a82a2a', c2='#4a1c20', c3='#f0c8a0', style='script')),
    'fruit': ('#3f7a4a', dict(title='Costa', sub='FRUIT & VEGETABLES', note='Squeeze it at your own table.', pic='orange', c1='#fbe8b8', c2='#f6d070', c3='#2a5a38', style='script')),
    'paper': ('#28406a', dict(title='THE BELLWETHER|POST', sub='ALL OF IT. DAILY.', pic='paper', c1='#f6ecd6', c2='#f0c860', c3='#1c2c4c', style='slab')),
    'locks': ('#2a2a34', dict(title='A. SHORT', sub='LOCKS OPENED, NO QUESTIONS*', note='*Two questions.', pic='key', c1='#f0c040', c2='#e8e4dc', c3='#4a4a5a', style='slab')),
    'bedding': ('#4a4a88', dict(title='Good Night', sub='MATTRESSES, NEARLY NEW', pic='moon', c1='#ffe6a0', c2='#e4e0f4', c3='#6a6ab0', style='script')),
    'greyline': ('#80858f', dict(title='GREYLINE', sub='RELOCATION SERVICE', note='Complimentary.', c1='#f2f4f8', c2='#e4e8f0', c3='#5a606c', style='plain', wear=0.)),
}


def _livery(name, w, h, **over):
    """(body colour, picture) of an entry of LIVERY, w x h metres"""
    c, k = LIVERY[name]
    k = dict(k, **{a: b for a, b in over.items() if b is not None})
    return c, veh_livery(w=w, h=h, seed=len(name), v=ART, **k)


# ================================================================================================= cars
CARS = dict(                 # ends, axles (rear, front), wheel radius, upper edge of the body, cabin edges, cabin heights, door gaps, handles
    sedan=dict(e=(-2.24, 2.26), ax=(-1.30, 1.40), r=.315, top=[(-2.24, .80), (-2.21, .92), (-1.42, .965), (-1.36, .95), (1.02, .94), (1.10, .945), (2.08, .83), (2.22, .79), (2.26, .70)],
               house=[(1.06, .47, 'p'), (.95, .41, 'g'), (-.04, -.02, 'p'), (-.13, -.11, 'g'), (-1.00, -.80, 'p'), (-1.50, -.98, '')], zz=(.95, .985, 1.385, 1.44), doors=(.92, -.09), rear=-1.02),
    coupe=dict(e=(-2.16, 2.24), ax=(-1.28, 1.34), r=.32, top=[(-2.16, .78), (-2.12, .93), (-1.6, .95), (.84, .90), (.92, .90), (2.02, .74), (2.18, .70), (2.24, .62)],
               house=[(.92, .14, 'p'), (.80, .08, 'g'), (-.46, -.38, 'p'), (-.55, -.46, 'g'), (-1.10, -.78, 'p'), (-1.96, -.92, '')], zz=(.92, .95, 1.27, 1.32), doors=(.78, -.52), rear=None),
    wagon=dict(e=(-2.26, 2.26), ax=(-1.30, 1.40), r=.315, top=[(-2.26, .80), (-2.24, .95), (1.02, .94), (1.10, .945), (2.08, .83), (2.22, .79), (2.26, .70)],
               house=[(1.06, .47, 'p'), (.95, .41, 'g'), (-.04, -.02, 'p'), (-.13, -.11, 'g'), (-.96, -.92, 'p'), (-1.06, -1.02, 'g'), (-1.98, -1.84, 'p'), (-2.18, -1.98, '')], zz=(.95, .985, 1.385, 1.44), doors=(.92, -.09), rear=-1.01),
    hatch=dict(e=(-1.74, 1.78), ax=(-1.10, 1.10), r=.285, top=[(-1.74, .78), (-1.71, .93), (.92, .91), (1.00, .915), (1.60, .80), (1.74, .75), (1.78, .66)],
               house=[(.98, .50, 'p'), (.88, .44, 'g'), (-.22, -.20, 'p'), (-.32, -.29, 'g'), (-1.12, -1.00, 'p'), (-1.62, -1.24, '')], zz=(.93, .965, 1.40, 1.45), doors=(.86, -.27), rear=None),
    classic=dict(e=(-2.58, 2.44), ax=(-1.42, 1.46), r=.345, top=[(-2.58, .92), (-2.54, 1.10), (-2.30, 1.09), (-1.5, .97), (1.00, .95), (1.10, .97), (2.20, .92), (2.38, .87), (2.44, .74)],
                 house=[(1.12, .34, 'p'), (1.05, .27, 'g'), (-.40, -.34, 'p'), (-.49, -.42, 'g'), (-1.06, -.90, 'p'), (-1.46, -1.05, '')], zz=(.965, 1.0, 1.37, 1.43), doors=(.98, -.45), rear=None),
    long=dict(e=(-2.74, 2.72), ax=(-1.66, 1.80), r=.335, top=[(-2.74, .82), (-2.71, .94), (-1.80, .975), (-1.74, .96), (1.42, .95), (1.50, .955), (2.54, .86), (2.68, .83), (2.72, .74)],
              house=[(1.46, .92, 'p'), (1.35, .86, 'g'), (.42, .42, 'p'), (.33, .33, 'g'), (-.36, -.34, 'p'), (-.45, -.43, 'g'), (-1.36, -1.18, 'p'), (-1.92, -1.38, '')], zz=(.96, .99, 1.38, 1.44), doors=(1.33, .37, -.40), rear=-1.38),
    pickup=dict(e=(-2.58, 2.44), ax=(-1.62, 1.54), r=.365, up=.15, top=[(-2.58, .98), (-2.56, 1.085), (1.02, 1.085), (1.10, 1.09), (2.20, 1.00), (2.38, .96), (2.44, .86)],
                house=[(1.06, .56, 'p'), (.95, .50, 'g'), (-.24, -.20, 'p'), (-.48, -.40, '')], zz=(1.085, 1.12, 1.55, 1.61), doors=(.92, -.33), rear=None, bed=(-2.50, -.56)))


def _car(v, c, m=None, dirt=.3, lit=False, who=None, seats=None, trim=None, wheels='cap', white=False, roof=None, black=False, bumper=None, handles=None):
    """the common car: body, cabin, lamps, bumpers, inside"""
    r, g, W = R(), v.g, v.W
    e0, e1 = c['e']
    zb, zs, zt, zr = c['zz']
    tr = trim or chrome()
    o = c.get('up', 0.)
    v.bulge = [(.16 + o, .09), (.30 + o, .035), (.60 + o, 0.), (.80 + o, .02), (zb, .075), (zb + .3, .075)]
    v.ends, v.turn = (e0, e1, .22, .30), .17
    R_ = c['r'] + .065
    v.arches = [(a, R_, c['r'] + .01) for a in c['ax']]
    lo = [(e0, .40 + o), (e0 + .10, .27 + o), (e0 + .30, .215 + o), (e1 - .32, .215 + o), (e1 - .10, .26 + o), (e1, .38 + o)]
    v.side(e0, e1, lo, c['top'], m)
    v.side(e0, e1, .30 + o, c['top'], m, far=True, arches=False)
    v.shade(e0 + .12, e1 - .14, .2 + o, .62 + o)
    g.box(e0 + .3, e1 - .5, .12, W - .12, .21 + o, .26 + o, dark())
    h = c['house']
    v.deck(h[0][0] - .02, e1, c['top'], m, .045)
    if c.get('bed'):                                                    # load bed: floor, inner sides, rails, tailgate
        x0, x1, zf = *c['bed'], .60 + o
        g.box(x0, x1, .12, W - .12, zf - .03, zf, metal('#4a4650', .6, .7, .7, .4))
        g.box(x0, x1, W - .16, W - .13, zf, zb - .02, m)
        g.box(x1, x1 + .06, .10, W - .10, zf, zb, m)
        g.box(e0 + .01, x0, .10, W - .10, zf, zb - .01, m)
        for q in (.07, W - .17):
            g.box(e0 + .02, x1 + .06, q, q + .10, zb - .035, zb + .004, m)
    else:
        v.deck(e0, h[-1][0] + .02, c['top'], m, .035)
    for q in (False, True):                                             # ledge along the foot of the windows
        a0, a1, z = h[-1][0], h[0][0], zb - .003
        b0, b1 = .07, .13
        p = [(a0, b0, z), (a1, b0, z), (a1, b1, z), (a0, b1, z)]
        g.poly([(a, W - b, zz) for a, b, zz in reversed(p)] if q else p, m)
    gl = flat('#15131c', .07, 1.) if black else pane()
    v.house(h, zb, zs, zt, zr, .095, .25, m, gl, tr if not black else flat('#201c26', .3), roof)
    # arch lips, door gaps, handles, side strip
    for a in c['ax']:
        for i in range(12):
            t0, t1 = math.pi * i / 12, math.pi * (i + 1) / 12
            p = [(a + q * math.cos(t), R_ - .055 + q * math.sin(t)) for q, t in ((R_ - .004, t0), (R_ + .028, t0), (R_ + .028, t1), (R_ - .004, t1))]
            g.poly([(x, v.b(x, z) - .012, z) for x, z in p], m)
    for a in c['doors']:
        v.seam([(a, .27 + o), (a, zb)])
    v.seam([(c['doors'][0], .27 + o), (c['ax'][0] + R_ + .06 if c['rear'] else c['doors'][-1], .27 + o)])
    if c['rear']:
        a = c['ax'][0]
        v.seam([(a + R_ + .06, .27), (a + R_ + .07, .45), (a + R_ * .75, .66), (c['rear'], .80), (c['rear'], zb)])
    for a in handles or [q + .14 for q in c['doors'][1:]] + ([c['rear'] + .14] if c['rear'] else []):
        v.side(a - .075, a + .075, .785 + o, .815 + o, tr, .022)
    v.side(e0 + .10, e1 - .16, .515 + o, .555 + o, tr if not black else flat('#2a2630', .5), .010)
    v.side(e0 + .10, e1 - .16, .528 + o, .543 + o, flat('#1c1a20', .7), .013)
    # lamps
    on = lit
    v.side(e1 - .36, e1 - .20, .60 + o, .70 + o, emit('#ff9a30', 5, 2.6) if on else flat('#e08a2a', .2, .7), .008)
    v.side(e1 - .13, e1 - .005, .60 + o, .735 + o, emit('#fff0c0', 14, 4.) if on else flat('#e6ecec', .08, .9), .008)
    v.side(e0 + .005, e0 + .26, .62 + o, .80 + o, emit('#ff2c1c', 6, 2.4) if on else flat('#b3202a', .15, .8), .008)
    v.side(e0 + .20, e0 + .26, .62 + o, .80 + o, emit('#ff9a30', 5, 2.4) if on else flat('#e08a2a', .2, .7), .011)
    # bumpers, exhaust, mirror, aerial, wipers
    bm = bumper or chrome()
    for a, sg in ((e1, 1), (e0, -1)):
        q = [(a - sg * .44, -.022), (a - sg * .05, -.022), (a + sg * .07, .05), (a + sg * .11, .24), (a + sg * .11, W * .8), (a - sg * .3, W * .8)]
        v.plan(q if sg > 0 else q[::-1], .345 + o, .47 + o, bm)
        q = [(x + (sg * .010 if i in (3, 4) else sg * .008 if i == 2 else 0), y - .008) for i, (x, y) in enumerate(q)]
        v.plan(q if sg > 0 else q[::-1], .395 + o, .43 + o, rubber())
    g.tube([(e0 + .3, .32, .20 + o), (e0 - .06, .32, .19 + o)], .032, steel(), 8)
    ma = h[1][0] - .10
    g.tube([(ma, .10, zb + .03), (ma + .03, -.04, zb + .08)], .018, m if not black else dark(), 5)
    g.box(ma - .02, ma + .10, -.16, -.03, zb + .03, zb + .15, m if not black else flat('#201c26', .3))
    g.quad(ma - .015, ma + .02, zb + .04, zb + .14, -.163, chrome())
    if not black:
        a = h[0][0] + .12
        g.tube([(a, .16, zb), (a - .06, .16, zb + .42), (a - .16, .17, zb + .80)], [.009, .007, .006], steel(), 4)
    for q in (.40, .95):
        A, B = h[0][0], h[0][1]
        t = .10
        g.tube([(A + .02, q, zb + .02), (A + (B - A) * t + .03, q + .26, zb + (zr - zb) * t + .03)], .008, dark(), 4)
    # inside
    g.box(h[-1][0] - (.1 if not c.get('bed') else 0), h[0][0] + .1, .14, W - .14, .56 + o, .60 + o, flat('#2a2430', .95))
    if not black:
        sm = seats or flat(r.choice(['#a8845c', '#8a3a36', '#4a5a78', '#6a5a50', '#b8a888']), .6)
        drv = W - .46 if v.f > 0 else .44
        fa, ra = h[1][0] - .98, h[1][0] - 1.92
        g.box(h[0][0] - .34, h[0][0] - .02, .16, W - .16, .70 + o, zb + .02, flat('#2c2832', .8))
        v.helm(h[0][0] - .52, drv, zb + .04)
        for b in (.44, W - .46):
            v.seat(fa, b - .25, b + .25, .62 + o, sm, .50)
        if ra > h[-1][0] + .1:
            v.seat(ra, .20, W - .20, .62 + o, sm, .44, False)
        g.box(h[0][1] - .10, h[0][1] - .06, W / 2 - .10, W / 2 + .10, zr - .10, zr - .05, dark())
        if who:
            for i, q in enumerate([who] if isinstance(who, (str, int)) else who):
                cid = q if isinstance(q, str) and q != 'any' else None
                v.who((fa + .02, fa - .02, ra, ra)[i], (drv, W - drv, drv, W - drv)[i], zr - .10, .64, cid)
    for i, a in enumerate(c['ax']):
        v.wheel(a, c['r'], .19, .045, wheels, white, m if wheels == 'steel' else None)
    if dirt > .35:
        for i, a in enumerate(c['ax']):
            v.card(veh_mud(r.randrange(6)), a - R_ - .28, .38 + o, .75, .30, out=.012, name='mud noink')


def _beams(v, a, zz, power, name=None, on=True):
    """head and tail lamps as light: one beam on the ground, faint discs for the engine"""
    e0, e1 = a
    if on:
        v.lamp(e1 + .10, .30, zz, power, '#ffe2a0', to=(e1 + 2.6, .1, -.1), spot=66)
        v.glow(e1 + .1, 0., zz, 24, '#ffe6a8', .18)
        v.glow(e0, 0., zz + .05, 13, '#ff4a34', .14)


def car(K, u, y=219, kind='sedan', color=None, face=1, dirt=.3, lit=False, who=None, wood_=False, rack=None, white=None, roof=None, wheels=None, dice=False, power=60, **at):
    """parked car. kind: sedan, coupe, wagon, hatch, classic (fins). who = 'any' or a list of people inside; rack = suitcases, mattress,
    ladder; wood_ = timber sides (wagon); roof = second colour; dice = something dangles from the mirror"""
    r, c = R(), CARS[kind]
    col = color or r.choice(PAINTS)
    m = coat(col, dirt)
    v = Veh('car', u, y, 1.72 if kind != 'classic' else 1.86, face, **at)
    old = kind == 'classic'
    _car(v, c, m, dirt, lit, who, wheels=wheels or ('cap' if old or r.random() < .5 else {'coupe': 'star', 'hatch': 'steel'}.get(kind, 'slots')), white=old if white is None else white, roof=coat(roof, dirt) if roof else None,
         trim=None if old or kind != 'coupe' else flat('#201c26', .4), bumper=None if kind in ('classic', 'sedan', 'wagon') else flat('#2c2832', .6))
    g, zb, zr, h = v.g, c['zz'][0], c['zz'][3], c['house']
    if wood_:
        w = paint('#8a5a34', .5, .2, .3, under='#c8a878')
        v.side(c['e'][0] + .12, c['ax'][1] - .42, .33, .80, w, .012)
        for z in (.33, .80):
            v.side(c['e'][0] + .12, c['ax'][1] - .42, z - .018, z + .018, paint('#c89a62', .5, .1, .3), .020)
        for a in (-1.9, -.09, .86):
            v.side(a - .018, a + .018, .33, .80, paint('#c89a62', .5, .1, .3), .020)
    if old:                                                             # two-tone flank, spear of chrome, fins with lamps
        v.side(c['e'][0] + .14, 1.05, [(-2.6, .62), (1.05, .74)], [(-2.6, .86), (-1.2, .84), (1.05, .765)], coat(roof or CREAM, dirt), .008)
        v.seam([(1.40, .755), (1.05, .765), (-1.2, .85), (-2.42, .87)], .03, chrome(), .016)
        v.seam([(1.05, .74), (-2.42, .62)], .024, chrome(), .016)
        for a in (1.70, 1.86, 2.02):
            v.side(a, a + .07, .76, .80, chrome(), .014)
    if rack:
        z = zr + .10
        for a in (h[0][1] - .20, h[-1][1] + .22):
            g.tube([(a, .22, z), (a, v.W - .22, z)], .016, chrome(), 5)
            for b in (.28, v.W - .28):
                g.tube([(a, b, zr), (a, b, z)], .014, chrome(), 5)
        a0, a1 = h[-1][1] + .1, h[0][1] - .1
        if rack == 'suitcases':
            x = a0
            for c_, w, hh in (('#8a4a30', .62, .20), ('#3a5a78', .48, .30), ('#b08a50', .40, .24)):
                q = paint(c_, .5, .3, .4)
                g.box(x, x + w, .34, .95, z, z + hh, q)
                for o in (.16, .78):
                    g.box(x + w * o, x + w * o + .05, .335, .955, z - .002, z + hh + .004, flat('#d8b878'))
                g.box(x + w / 2 - .07, x + w / 2 + .07, .31, .34, z + hh * .45, z + hh * .6, flat('#3a2a24'))
                x += w + .03
        elif rack == 'mattress':
            q = cloth('#d8cfc0', '#8aa0b8', .06)
            g.sheet(lambda s_, t: (a0 - .35 + (a1 - a0 + .8) * s_, .16 + (v.W - .4) * t, z + .20 - .10 * abs(2 * s_ - 1) ** 3), 16, 3, q)
            g.sheet(lambda s_, t: (a0 - .35 + (a1 - a0 + .8) * s_, .16, z + .02 + .18 * t - .10 * abs(2 * s_ - 1) ** 3), 16, 2, q)
            for a in (a0 + .2, a1 - .25):
                g.tube([(a, .15, zr), (a, .15, z + .21), (a, 1.0, z + .22)], .012, flat('#c8a050'), 5)
        elif rack == 'ladder':
            for b in (.30, .66):
                g.tube([(a0 - .7, b, z + .05), (a1 + .7, b, z + .05)], .025, wood('#c89a5a'), 6)
            for i in range(9):
                a = a0 - .55 + i * (a1 - a0 + 1.1) / 8
                g.tube([(a, .30, z + .05), (a, .66, z + .05)], .016, wood('#c89a5a'), 5)
    if dice:                                                            # two little boxing gloves on a string
        a, b = h[0][1] - .06, v.W / 2 - .2
        for i, o in enumerate((-.03, .035)):
            g.tube([(a, b, zr - .06), (a + o, b, zr - .20 - .04 * i)], .004, flat('#e8e0d0'), 3)
            g.ball(a + o, b, zr - .24 - .04 * i, .036, paint('#c8302e', .4, 0, 0), 8, rz=.045)
    if lit:
        _beams(v, c['e'], .66, power)
    return v.done()


def taxi(K, u, y=219, face=1, lit=True, who=None, number='41', dirt=.25, free=True, power=60, name=None, **at):
    """BELL CAB: yellow, chequered band, lamp on the roof (free = lit). name = the roof lamp buzzes in the game"""
    c, m = CARS['sedan'], coat('#e2a628', dirt)
    v = Veh('taxi', u, y, 1.72, face, **at)
    _car(v, c, m, dirt, lit, who, wheels='steel', seats=flat('#3a3440', .5))
    ck = checker('#1d1a22', '#f0e8d6', .055, .4, '#6a6660', .3)
    v.side(-1.94, 1.98, .835, .925, ck, .008)
    v.side(-1.94, 1.98, .820, .835, flat('#1d1a22', .5), .010)
    f = v.f
    v.text('BELL CAB', .42, .69, .165, '#1d1a22', SLAB, w=.90)
    v.text('KETTLE 4-4000', -.55, .70, .105, '#1d1a22', w=.72)
    v.text(number, 1.42, .755, .10, '#1d1a22', SLAB)
    v.text('75c', -1.84, .74, .11, '#a8302a', SLAB)
    zr = c['zz'][3]
    g = v.g
    g.box(-.42, .02, .42, v.W - .42, zr + .03, zr + .07, flat('#1d1a22', .5))
    with v.part('taxi lamp') as o:
        q = emit('#ffe2a0', 6, 2.3) if free and lit else flat('#d8ccb0', .4)
        v.g.slab([(-.40, zr + .07), (.0, zr + .07), (-.03, zr + .26), (-.37, zr + .26)], .46, v.W - .46, q)
    v.text('TAXI', -.2, zr + .165, .15, '#1d1a22', SLAB, b=.46, w=.30)
    if free and lit:
        v.glow(-.2, .5, zr + .16, 20, '#ffd890', .16, flicker='neon' if name else 'none')
        if name:
            K.flicker(name, geo.bounds(o, 3.), o, 'buzz')
    if lit:
        _beams(v, c['e'], .66, power)
    return v.done()


def company_car(K, u, y=219, face=1, lit=False, plate='GREYLINE', color='#787c88', window=False, power=60, **at):
    """the grey car: long, washed every morning, black windows, a small plate on the door. window = the rear one is down a hand's width"""
    c, m = CARS['long'], paint(color, .16, .03, .12, under='#8a8a90', coat=.9)
    v = Veh('grey car', u, y, 1.78, face, **at)
    _car(v, c, m, .05, lit, black=True, wheels='slots', bumper=paint(color, .3, .05, .2), handles=[.53, -1.20])
    f, g = v.f, v.g
    v.side(c['e'][0] + .1, c['e'][1] - .16, .865, .872, flat('#d8dce0', .3), .006)
    a = .86
    v.side(a - .37, a + .37, .630, .770, flat('#23262e', .25, .8), .010)
    v.side(a - .36, a + .36, .640, .760, flat('#e4e7ec', .3), .012)
    v.text(plate, a, .70, .090, '#1c2028', BEB, w=.60, out=.016)
    zb, zr = c['zz'][0], c['zz'][3]
    a = -2.30                                                           # telephone aerial on the boot
    g.tube([(a, .8, .97), (a - .02, .8, 1.16)], .012, dark(), 5)
    for i in range(10):
        t0, t1 = i * 1.256, (i + 1) * 1.256
        g.tube([(a - .02 + .02 * math.cos(t0), .8 + .02 * math.sin(t0), 1.10 + i * .012), (a - .02 + .02 * math.cos(t1), .8 + .02 * math.sin(t1), 1.112 + i * .012)], .005, dark(), 4)
    g.tube([(a - .02, .8, 1.2), (a - .05, .8, 1.52)], .006, dark(), 4)
    if window:                                                          # nobody can be seen. A thread of smoke comes out
        x, zz = -.90, c['zz'][2]
        g.quad(x - .40, x + .40, zz - .075, zz - .01, .215, flat('#050408', 1., 0.))
        K.add_ambient('smoke', *v.scr(x, .1, zz), rate=.15)
    if lit:
        _beams(v, c['e'], .66, power)
    return v.done()


# ================================================================================================= goods
def _mound(v, a0, a1, b0, b1, z, h, mat, rough=.06, n=16, top=None):
    """heap that fills a wagon or a bed; returns its height function (a -> z)"""
    r = R()
    ph = [r.uniform(0, 6.28) for _ in range(4)]
    f = top or (lambda t: math.sin(math.pi * min(1., max(0., t))) ** .55)
    hi = lambda t: h * f(t) * (1 + .10 * math.sin(7 * t + ph[0]) + .07 * math.sin(13 * t + ph[1]))
    m = 4
    q = [[r.uniform(-rough, rough) for _ in range(n + 1)] for _ in range(m + 1)]
    v.g.sheet(lambda s_, t: (a0 + (a1 - a0) * s_, b0 + (b1 - b0) * t, z + max(0., hi(s_) * math.sin(math.pi * (.03 + .76 * t)) + q[round(t * m)][round(s_ * n)] * min(1., 4 * t))), n, m, mat, False)
    return lambda a: z + hi((a - a0) / (a1 - a0))


def _officechair(g, a, b, z, c, t=0., over=False):
    """swivel chair; over = upside down on top of another one"""
    m, v0, f0 = cloth(c), len(g.v), len(g.f)
    for k in range(5):
        q = k * 1.2566 + t
        g.tube([(a, b, z + .10), (a + .24 * math.cos(q), b + .16 * math.sin(q), z + .05)], .016, dark(), 5)
    g.tube([(a, b, z + .08), (a, b, z + .42)], .022, steel(), 6)
    g.box(a - .22, a + .22, b - .20, b + .20, z + .42, z + .50, m)
    s_ = 1 if math.cos(t) > 0 else -1
    g.tube([(a - s_ * .12, b, z + .46), (a - s_ * .27, b, z + .48), (a - s_ * .28, b, z + .70)], .014, steel(), 5)
    g.box(a - s_ * .31, a - s_ * .24, b - .18, b + .18, z + .62, z + .98, m)
    if over:
        g.v[v0:] = [(x, y, 2 * z + .50 - zz) for x, y, zz in g.v[v0:]]
        g.f[f0:] = [tuple(reversed(q)) for q in g.f[f0:]]


def _tub(g, a, b, z, k=1., t=0.):
    """claw-foot bathtub seen from the side"""
    c, n = math.cos(t), math.sin(t)
    p = [(-.78, .50), (-.70, .22), (-.54, .10), (.46, .08), (.64, .20), (.74, .56), (.68, .56), (.60, .50), (-.70, .50)]
    e = paint('#ece8e0', .25, .5, .7, under='#7a3a22')
    g.slab([(a + k * (x * c - y * n), z + k * (x * n + y * c)) for x, y in p], b, b + .6 * k, e)
    for x in (-.5, .46):
        g.ball(a + k * (x * c - .05 * n), b + .08, z + k * (x * n + .05 * c), .05 * k, iron(), 7)


def _gear(g, a, b, z, r=.28, n=12, mat=None):
    m = mat or metal('#6a5a58', .5, .8, .6)
    g.ring(a, 0, z, r * .62, r * .86, b, b + .07, m, 20)
    g.lathe([(r * .22, 0), (r * .22, .07)], a, b, z, m, 12, 'y')
    for k in range(4):
        t = k * math.pi / 4 + .3
        g.rod((a - r * .7 * math.cos(t), b + .035, z - r * .7 * math.sin(t)), (a + r * .7 * math.cos(t), b + .035, z + r * .7 * math.sin(t)), .022, m, 5)
    for k in range(n):
        t, w = k * 2 * math.pi / n, .11
        g.slab([(a + r * q * math.cos(t + o), z + r * q * math.sin(t + o)) for q, o in ((.84, -w * 1.2), (1., -w * .8), (1., w * .8), (.84, w * 1.2))], b, b + .07, m)


def cargo(v, kind, a0, a1, b0, b1, z, h):
    """goods on vehicle v between a0..a1 and b0..b1, from its floor z up to about h: parcels, bread, flowers, fish, fruit, soda, laundry,
    tv, post, chairs, scrap, coal, tyres, lumber, home (somebody's whole flat)"""
    g, r = v.g, R()
    if kind == 'parcels':
        x = a0
        while x < a1 - .14:
            w, zz, top = min(r.uniform(.28, .62), a1 - x), z, z + h * r.uniform(.55, 1.)
            while top - zz > .1:
                hh, o = min(r.uniform(.18, .42), top - zz), r.uniform(0, .05)
                g.box(x + .008, x + w - .008, b0 + o, b1, zz, zz + hh - .005, wood(r.choice(['#b08a58', '#a87c4c', '#c09a68', '#9a8a70']), .85, .9, .4, .1))
                g.box(x + w / 2 - .025, x + w / 2 + .025, b0 + o - .003, b0 + o, zz, zz + hh - .005, flat('#dcc898', .4))
                if hh > .24 and w > .36:
                    g.quad(x + w * .62, x + w * .90, zz + hh * .55, zz + hh * .82, b0 + o - .002, flat('#efe8d8', .7))
                zz += hh
            x += w
    elif kind == 'bread':
        n = max(2, round(h / .27))
        for a in (a0 + .02, a1 - .02):
            g.box(a - .014, a + .014, b0, b0 + .03, z, z + h + .05, steel())
        for i in range(n):
            zz, x = z + .03 + i * h / n, a0 + .09
            g.box(a0, a1, b0 + .005, b1, zz, zz + .022, wood('#c89a62'))
            while x < a1 - .07:
                q = r.uniform(.06, .085)
                g.ball(x, b0 + .11, zz + .072, q, flat(r.choice(['#d8923e', '#c87a2e', '#e2ac58', '#b86a2a']), .7), 8, rz=.058, ry=.10)
                x += q * 2 + .012
    elif kind == 'flowers':
        n = max(2, round((a1 - a0) / .30))
        for row, (o, up) in enumerate(((.42, h * .40), (.14, 0.))):
            if up:
                g.box(a0, a1, b0 + .30, b0 + .56, z, z + up, wood('#7a5a3e'))
            for i in range(n):
                x, y, c = a0 + (i + .5) * (a1 - a0) / n, b0 + o, flat(r.choice(['#e85a6a', '#f0c040', '#f2e8f0', '#d868b0', '#f08040', '#8a6ad0', '#c83a3a']), .7)
                g.lathe([(.075, 0), (.10, .20), (.105, .20), (.09, .18)], x, y, z + up, galv(), 12)
                g.leaves(x, y, z + up + .16, .10, .20, leaf(), 12, .09)
                for _ in range(9):
                    g.ball(x + r.uniform(-.12, .12), y - r.uniform(0, .08), z + up + r.uniform(.26, .42), r.uniform(.026, .04), c, 6)
    elif kind in ('fish', 'fruit'):
        rows = max(1, round(h / .34))
        n = max(1, round((a1 - a0) / .52))
        w = (a1 - a0) / n
        for i in range(n):
            for k in range(rows if kind == 'fish' else 2):
                x, y, zz = a0 + i * w, b0 + (.0 if k == 0 else .22), z + k * (.20 if kind == 'fish' else .30)
                m = wood('#a8845a', tone=.5)
                g.box(x + .01, x + w - .01, y, y + .42, zz, zz + .17, m)
                for q in (.055, .115):
                    g.box(x + .01, x + w - .01, y - .003, y, zz + q - .006, zz + q + .006, dark())
                if kind == 'fish' and k == rows - 1:
                    g.box(x + .03, x + w - .03, y + .02, y + .40, zz + .16, zz + .19, flat('#e4f0f4', .3))
                    for j in range(3):
                        e, f = x + w * (.24 + .26 * j), flat(r.choice(['#9ab4c0', '#b8a898', '#7a9aa8']), .25, .8)
                        g.ball(e, y + .12, zz + .22, .055, f, 8, rz=.045, ry=.16)
                        g.poly([(e - .02, y - .03, zz + .22), (e + .06, y - .08, zz + .20), (e - .07, y - .08, zz + .26)], f)
                elif kind == 'fruit':
                    c = r.choice(['#f08a24', '#c83a30', '#8ab03a', '#f0c83a', '#7a3a78'])
                    for _ in range(16):
                        g.ball(x + r.uniform(.07, w - .07), y + r.uniform(.05, .30), zz + .19 + r.uniform(0, .05), .048, flat(c, .4), 7)
    elif kind == 'soda':
        n, w = max(1, int((a1 - a0) / .37)), .36
        for i in range(n):
            c, rows = paint(r.choice(['#c8402e', '#e8a02e', '#2f7f5a']), .5, .2, .4), max(1, round(h / .30) - r.choice([0, 0, 1]))
            x = a0 + i * (a1 - a0) / n
            for k in range(rows):
                zz = z + k * .27
                g.holes(x, x + w, zz, zz + .255, [(x + .07, x + .16, zz + .09, zz + .18), (x + .20, x + .29, zz + .09, zz + .18)], b0, b0 + .02, c)
                g.box(x, x + w, b0 + .02, b0 + .34, zz, zz + .25, flat('#3a1c18', .9))
            for p in (.06, .14, .22, .30):
                for q in (.06, .17, .28):
                    g.lathe([(.034, 0), (.034, .13), (.013, .20), (.013, .26), (0, .26)], x + p, b0 + q, zz + .13, flat('#e87a26', .1, .8), 6)
                    g.lathe([(.017, 0), (.017, .02), (0, .02)], x + p, b0 + q, zz + .38, flat('#f0ead8', .3), 6)
    elif kind == 'laundry':
        from .arch import garment
        g.tube([(a0, b0 + .14, z + h), (a1, b0 + .14, z + h)], .014, chrome(), 6)
        x = a0 + .12
        while x < a1 - .1:
            garment(g, x, b0 + .14 + r.uniform(-.03, .03), z + h - .02, r.choice(['shirt', 'shirt', 'dress', 'trousers']), r.choice(['#e8e4ec', '#7aa0c8', '#d88a9a', '#e8d8a0', '#5a5a78', '#c8e0d0']))
            x += r.uniform(.14, .24)
        for i in range(2):
            x = a0 + .25 + i * .5
            g.lathe([(0, 0), (.20, .02), (.23, .18), (.16, .34), (.05, .40), (.08, .46), (0, .45)], x, b0 + .3, z, cloth('#d8d4c8'), 12)
    elif kind == 'tv':
        from .street import tvset
        x = a0 + .27
        while x < a1 - .2:
            tvset(g, x, b0 + r.uniform(0, .08), z, .48, r.random() < .85)
            if r.random() < .6:
                tvset(g, x + .05, b0 + .04, z + .42, .42, True)
            x += .56
    elif kind == 'post':
        for i in range(max(3, int((a1 - a0) / .26))):
            x, q = a0 + .2 + (a1 - a0 - .4) * r.random(), r.uniform(.18, .26)
            zz = z + (0 if i % 3 else q * 1.1)
            g.lathe([(0, 0), (q, .02), (q * 1.1, q * .8), (q * .8, q * 1.5), (.06, q * 1.8), (.10, q * 2.05), (0, q * 2.)], x, b0 + r.uniform(.24, .42), zz, cloth(r.choice(['#8a8a70', '#7a8488', '#94866a'])), 11)
    elif kind == 'chairs':                                              # what is left of a barber's shop
        x, i = a0 + .10, 0
        g.lathe([(.075, 0), (.075, .06), (.055, .07), (.055, .80), (.075, .81), (.075, .87), (.04, .95), (0, .96)], x, b0 + .1, z, chrome(), 14)
        for k in range(12):
            g.lathe([(.058, .08 + k * .06), (.058, .14 + k * .06)], x + .002, b0 + .1, z, flat(('#c8302e', '#f2ece0', '#2c62c0', '#f2ece0')[k % 4], .3), 14)
        x += .16
        while x < a1 - .5:
            if i % 3 == 1:
                w = min(.62, a1 - x)
                g.box(x, x + w - .04, b0 + .05, b0 + .60, z, z + .98, metal('#7f918c', .5, .3, .5, .3))
                for k in range(4):
                    g.box(x + .025, x + w - .065, b0 + .04, b0 + .05, z + .03 + k * .235, z + .245 + k * .235, metal('#93a5a0', .5, .2, .4, .3))
                    g.box(x + w / 2 - .08, x + w / 2 + .04, b0 + .015, b0 + .04, z + .15 + k * .235, z + .18 + k * .235, chrome())
                    g.quad(x + w / 2 - .06, x + w / 2 + .02, z + .19 + k * .235, z + .225 + k * .235, b0 + .037, flat('#efe8d8'))
                c = brass()                                             # cash register, with NO SALE up
                q = x + .06
                g.prism([(b0 + .08, z + .98), (b0 + .52, z + .98), (b0 + .52, z + 1.30), (b0 + .30, z + 1.32), (b0 + .12, z + 1.12)], q, q + .42, c)
                for k in range(3):
                    for j in range(5):
                        g.ball(q + .06 + j * .075, b0 + .13 + k * .05, z + 1.14 + k * .055, .016, flat('#f4efe4', .3), 6)
                g.box(q + .10, q + .32, b0 + .36, b0 + .40, z + 1.30, z + 1.41, flat('#f4efe4'))
                v.text('NO SALE', q + .21, z + 1.355, .055, '#a8202a', b=b0 + .36, w=.19)
                x += w
            else:
                c1, c2 = r.sample(['#b8502e', '#3f6a8a', '#7a8a3a', '#8a3a4a', '#c8842e', '#3f7a6a', '#6a4a7a'], 2)
                _officechair(g, x + .31, b0 + .36, z, c1, r.uniform(-.5, .5))
                if h > 1.0:
                    _officechair(g, x + .31, b0 + .36, z + .505, c2, r.uniform(2.6, 3.6), True)
                x += .66
            i += 1
        g.box(a0 + .30, a0 + .96, b0 - .10, b0 - .07, z, z + .34, paint('#efe6d2', .5, .3, .4))
        v.text('SHOP CLOSED', a0 + .63, z + .23, .10, '#a8202a', SLAB, w=.56, b=b0 - .10)
        v.text('ask Greyline', a0 + .63, z + .09, .075, '#2a2430', 'PermanentMarker-Regular.ttf', w=.46, b=b0 - .10)
    elif kind == 'coal':
        top = _mound(v, a0, a1, b0, b1, z, h, flat('#221f28', .5, .5))
        for _ in range(int(34 * (a1 - a0))):
            a, t, q = r.uniform(a0 + .05, a1 - .05), r.random(), r.uniform(.04, .10)
            g.ball(a, b0 + (b1 - b0) * t * .5, z + (top(a) - z) * math.sin(math.pi * (.10 + .33 * t)) + .01, q, flat(r.choice(['#2a2630', '#36323e', '#1c1a22', '#403a48']), .32, .7), 5, rz=q * .8)
    elif kind == 'tyres':
        for i in range(max(2, int((a1 - a0) / .62))):
            x = a0 + .33 + i * .64
            for k in range(max(1, round(h / .2))):
                g.lathe([(.17, .02), (.28, 0), (.315, .05), (.315, .14), (.28, .19), (.17, .17)], x + r.uniform(-.03, .03), b0 + .34, z + k * .19, rubber(), 20)
    elif kind == 'lumber':
        zz = z
        while zz < z + h - .02:
            y = b0
            while y < b1 - .08:
                w = r.uniform(.10, .22)
                g.box(a0 + r.uniform(-.12, .06), a1 + r.uniform(-.06, .14), y, y + w - .008, zz, zz + .045, wood(r.choice(['#c89a62', '#b8864e', '#d8b078']), tone=.6))
                y += w
            zz += .05
            if round((zz - z) / .05) % 4 == 0:
                for a in (a0 + .4, a1 - .4):
                    g.box(a - .03, a + .03, b0 + .02, b1, zz, zz + .03, wood('#8a6440'))
                zz += .032
    elif kind == 'home':                                                # moved out in one go
        L = a1 - a0
        q = cloth('#e0d6c4', '#9aa8c0', .07)
        g.box(a0 + .05, a0 + .22, b0 + .06, b1 - .05, z, z + h * .95, q)                          # mattress on its edge
        w = paint('#8a5a3a', .5, .3, .4)
        x = a0 + .30
        g.box(x, x + .62, b0 + .16, b0 + .56, z, z + .80, w)                                    # chest of drawers
        for k in range(3):
            g.box(x + .03, x + .59, b0 + .148, b0 + .16, z + .05 + k * .25, z + .27 + k * .25, paint('#9c6a44', .5, .3, .3))
            g.ball(x + .31, b0 + .14, z + .16 + k * .25, .018, brass(), 6)
        g.lathe([(.05, 0), (.085, .03), (.02, .06), (.02, .26)], x + .2, b0 + .32, z + .80, brass(), 10)
        g.lathe([(.16, .24), (.09, .42)], x + .2, b0 + .32, z + .80, cloth('#d8a858'), 14)
        g.box(x + .36, x + .56, b0 + .26, b0 + .36, z + .80, z + 1.02, paint('#3a3a44', .3, .1, .2))
        g.lathe([(.055, 0), (.05, -.01), (0, -.01)], x + .46, b0 + .26, z + .91, flat('#e8e4d8'), 12, 'y')
        x += .72
        if L > 1.6:                                                     # armchair, with a rubber plant sitting in it
            c = cloth('#b5503a')
            g.box(x, x + .74, b0 + .08, b0 + .62, z, z + .40, c)
            for o in (0, .60):
                g.box(x + o, x + o + .14, b0 + .06, b0 + .62, z + .1, z + .58, c)
            g.box(x, x + .74, b0 + .50, b0 + .64, z + .3, z + .92, c)
            from .arch import pottery
            pottery(g, x + .37, b0 + .28, z + .40, .10, 'fern')
            x += .84
        g.tube([(x + .10, b0 + .25, z), (x + .16, b0 + .30, z + h * 1.1)], .075, cloth('#7a3a4a', '#c8a060', .08), 10)      # rug
        x += .30
        while x < a1 - .3:
            w, zz = min(r.uniform(.4, .55), a1 - x), z
            for t in r.sample(['BOOKS', 'KITCHEN', 'MISC', 'MORE MISC', 'CAT', 'PHOTOS'], 2):
                g.box(x, x + w - .02, b0 + .08, b0 + .5, zz, zz + .34, wood('#b08a58', .85, .9, .4, .1))
                v.text(t, x + w / 2, zz + .17, .11, '#3a2a2a', 'PermanentMarker-Regular.ttf', w=min(w * .7, .10 * len(t)), b=b0 + .08)
                zz += .345
            x += w
    elif kind == 'scrap':
        top = _mound(v, a0, a1, b0, b1, z, h * .62, metal('#5a4038', .8, 1., .8, .2), .10)
        L = a1 - a0
        cols = ['#8a4a2c', '#6a5a58', '#9a6a3c', '#5a6a70', '#a0402e', '#3f6a78', '#c8a040', '#7a7478']
        for i in range(int(9 * L)):
            a = r.uniform(a0 + .15, a1 - .15)
            zz, b, t, k = top(a) - .06, b0 + r.uniform(.05, (b1 - b0) * .5), r.uniform(-.9, .9), r.random()
            m = metal(r.choice(cols), .55, .7, .6, .4)
            if k < .34:
                q = r.uniform(.25, .6)
                g.rod((a - q * math.cos(t), b, zz - q * .4 * math.sin(t)), (a + q * math.cos(t), b + .1, zz + q * .8 * abs(math.sin(t)) + .05), r.uniform(.018, .04), m, 6)
            elif k < .62:
                w, q = r.uniform(.16, .34), r.uniform(.12, .3)
                p = [(-w, -q), (w, -q), (w, q * r.uniform(.3, 1.)), (-w * .6, q)]
                g.slab([(a + x * math.cos(t) - y * math.sin(t), zz + x * math.sin(t) + y * math.cos(t)) for x, y in p], b, b + .03, m)
            elif k < .74:
                _gear(g, a, b, zz + .06, r.uniform(.16, .28), mat=m)
            elif k < .86:
                g.lathe([(.27, 0), (.30, -.02), (.30, .10), (.20, .10), (.17, .02), (0, .03)], a, b, zz + .05, m, 18, 'y')
            else:
                n = 26
                g.tube([(a + .08 * math.cos(q * .9) + q * .014 * math.cos(t), b + .05, zz + .08 * math.sin(q * .9) + q * .014 * abs(math.sin(t))) for q in range(n)], .014, m, 5)
        if L > 2.:
            a = a0 + L * r.uniform(.28, .42)
            _tub(g, a, b0 + .02, top(a) - .16, .8, r.uniform(-.35, .3))
        if L > 3.:
            a = a0 + L * r.uniform(.66, .8)
            t = r.uniform(.2, .5)
            p = [(-.32, -.6), (.32, -.6), (.32, .6), (-.32, .6)]        # a fridge that has seen better kitchens
            f = lambda x, y: (a + x * math.cos(t) - y * math.sin(t), top(a) + .22 + x * math.sin(t) + y * math.cos(t))
            e = paint('#d8ded0', .3, .5, .7, under='#7a4a30')
            g.slab([f(*q) for q in p], b0 + .04, b0 + .5, e)
            g.slab([f(x, y) for x, y in ((-.30, .22), (.30, .22), (.30, .235), (-.30, .235))], b0 + .034, b0 + .04, dark())
            g.slab([f(x, y) for x, y in ((.20, -.05), (.24, -.05), (.24, .16), (.20, .16))], b0 + .01, b0 + .04, chrome())


# ================================================================================================= vans and light trucks
VANS = dict(
    step=dict(e=(-2.52, 2.46), W=2.0, ax=(-1.52, 1.74), r=.37, zz=(1.36, 1.43, 2.12, 2.40), b=(.02, .10), lo=.44, x=.86,
              top=[(-2.52, 1.36), (2.14, 1.36), (2.18, 1.30), (2.40, 1.20), (2.46, 1.06)], bon=2.13,
              house=[(2.13, 1.70, 'p'), (2.00, 1.60, 'g'), (1.08, 1.08, 'p')], door=(1.00, 1.86), open=(-.34, .82), art=(1.60, 1.42)),
    panel=dict(e=(-2.36, 2.38), W=1.85, ax=(-1.40, 1.46), r=.33, zz=(1.12, 1.17, 1.70, 1.90), b=(.05, .15), lo=.34, x=-.06,
               top=[(-2.36, 1.12), (1.40, 1.12), (1.48, 1.10), (2.20, .96), (2.34, .90), (2.38, .78)], bon=1.40,
               house=[(1.40, .78, 'p'), (1.27, .70, 'g'), (.12, .12, 'p')], door=(.02, 1.30), open=(-1.16, -.10), art=(1.22, 1.02)))


def van(K, u, y=219, livery=None, face=1, kind='step', color=None, side='shut', back=False, load=None, dirt=.35, lit=False, who=None,
        title=None, sub=None, note=None, pic=None, wash=False, power=40, **at):
    """delivery van with painted sides. livery = a name from LIVERY (bread, fish, flowers, laundry, movers, tv, soda, pest, ice, meat, fruit,
    paper, locks, bedding, greyline) or 'plain'; title ('ONE|TWO' = two lines), sub, note, pic write your own on it. kind: step (tall
    bread van), panel (low). side='open' shows the load inside (see cargo), back=True lets a rear door hang open, wash = finger writing"""
    r, c = R(), VANS[kind]
    livery = livery or r.choice([q for q in LIVERY if q != 'greyline'])
    e0, e1 = c['e']
    zb, zs, zt, zr = c['zz']
    W, op = c['W'], side == 'open'
    v = Veh('van', u, y, W, face, **at)
    g, f, x = v.g, v.f, c['x']
    aw = x - .10 - (e0 + .16) if not op else c['open'][0] - .12 - (e0 + .14)
    col, art = (color or '#d8d4cc', None) if livery == 'plain' and not title else _livery(livery if livery != 'plain' else 'bread', round(aw, 2), c['art'][1], title=title, sub=sub if title is None or sub is not None else '', note=note if title is None or note is not None else '', pic=pic)
    if title and not pic and livery == 'plain':
        art = veh_livery(title, sub or '', note or '', None, '#2a2430', '#4a4450', '#b8b0a8', w=round(aw, 2), h=c['art'][1], style='slab', v=ART)
    col = color or col
    m = coat(col, dirt)
    tr = flat('#2a2630', .5)
    b0, b1 = c['b']
    v.bulge = [(c['lo'], .05), (c['lo'] + .24, .0), (zb, b0), (zb + .2, b0)]
    v.ends, v.turn = (e0, e1, .12, .26), .13
    R_ = c['r'] + .085
    v.arches = [(a, R_, c['r'] + .01) for a in c['ax']]
    zl = c['lo'] + .10                                                  # load floor
    ho = [(c['open'][0], c['open'][1], zl, 9.)] if op else []
    lo = [(e0, c['lo']), (e1 - .3, c['lo']), (e1 - .08, c['lo'] + .06), (e1, c['lo'] + .16)]
    v.wall(e0, e1, lo, c['top'], m, ho)
    v.side(e0, e1, c['lo'], c['top'], m, far=True, arches=False)
    v.shade(e0 + .1, e1 - .2, c['lo'] - .12, zl - .02)
    v.deck(c['bon'], e1, c['top'], m, .06)
    h = c['house'] + ([(c['open'][1], c['open'][1], 'o'), (c['open'][0], c['open'][0], 'p')] if op else []) + [(e0 + .02, e0 + .05, '')]
    v.house(h, zb, zs, zt, zr, b0, b1, m, pane(), tr, paint(core.shade(col, .25), .4, .2, .5), .05)
    g.box(e0 + .06, x, W - .10, W - .07, zl, zr - .06, paint('#c8c0b4', .6, .2, .5) if op else dark())
    g.box(x, x + .05, .12, W - .10, zl, zr - .05, paint('#b8b0a4', .6, .2, .5) if op else dark())
    if art:
        z = (zl + .32 + zr) / 2 + .02
        v.card(art, (e0 + .14 + (x - .10 if not op else c['open'][0] - .10)) / 2, z, aw, c['art'][1], out=.004, rough=.45)
    # rubbing strips, rails, door gaps, handle, hinges
    for q in (zl + .14, zl + .26) if kind == 'step' else (zl + .22,):
        v.wall(e0 + .08, x - .04, q - .016, q + .016, tr, ho, lift=.014)
    a0, a1 = c['door']
    v.seam([(a0, c['lo'] + .04), (a0, zr - .07)])
    v.seam([(a1, c['lo'] + .04 if a1 > c['ax'][1] + R_ or a1 < c['ax'][1] - R_ else c['r'] * 2 + .16), (a1, zb)])
    v.side(a0 + .08, a0 + .20, zb - .16, zb - .125, chrome(), .024)
    v.seam([(e0 + .10, c['lo'] + .06), (e0 + .10, zr - .05)])
    for z in (.9, 1.5, 2.1) if kind == 'step' else (.7, 1.5):
        v.side(e0 + .05, e0 + .15, z, z + .05, tr, .016)
    if kind == 'step' or op:
        zz = zt + .10
        v.side(c['open'][0] - (1.16 if op else 0.), c['open'][1] + .06, zz, zz + .03, tr, .014)
    if op:                                                              # sliding door pushed back, goods inside
        a0, a1 = c['open']
        for q in (a0, a1):
            g.box(q - .02, q + .02, .02, .10, zl, zt, tr)
        cargo(v, load or {'bread': 'bread', 'fish': 'fish', 'flowers': 'flowers', 'laundry': 'laundry', 'movers': 'home', 'tv': 'tv', 'soda': 'soda', 'fruit': 'fruit', 'paper': 'parcels', 'greyline': 'chairs'}.get(livery, 'parcels'),
              a0 + .03, a1 - .03, .16, W * .62, zl, min(1.2, zt - zl - .34))
        v.lamp((a0 + a1) / 2, .5, zt - .06, power, '#ffd8a0', size=.12)
        g.box((a0 + a1) / 2 - .10, (a0 + a1) / 2 + .10, .42, .56, zt + .02, zt + .05, emit('#ffe6b8', 7, 3.))
    if back:                                                            # rear door swung open, flat to the viewer
        g.box(e0 - .82, e0 + .0, -.03, .02, zl, zr - .14, m)
        v.window(e0 - .66, e0 - .16, zb + .16, zr - .28, dark(), b=-.036)
        g.box(e0 - .78, e0 - .74, -.045, -.03, zb - .30, zb - .02, chrome())
        v.side(e0 - .40, e0 - .02, .2, .2, m)
    # nose, lamps, bumpers, mirror
    z = c['top'][-1][1] - .20
    v.side(e1 - .10, e1 - .004, z - .02, z + .13, emit('#fff0c0', 14, 4.) if lit else flat('#e6ecec', .08, .9), .008)
    v.side(e1 - .27, e1 - .13, z, z + .09, emit('#ff9a30', 5, 2.6) if lit else flat('#e08a2a', .2, .7), .008)
    v.side(e0 + .004, e0 + .06, zl + .30, zl + .62, emit('#ff2c1c', 6, 2.4) if lit else flat('#b3202a', .15, .8), .010)
    if kind == 'step':
        for a in (c['house'][0][1] - .06, (e0 + c['house'][0][1]) / 2, e0 + .12):
            g.box(a - .05, a + .05, b1 - .03, b1 + .04, zr - .02, zr + .045, emit('#ffa030', 5, 2.6) if lit else flat('#d8862e', .3, .6))
        g.box(-1.6, -.9, .5, W - .5, zr + .02, zr + .14, galv())
    for a, sg in ((e1, 1), (e0, -1)):
        q = [(a - sg * .40, -.02), (a - sg * .04, -.02), (a + sg * .09, .08), (a + sg * .11, .26), (a + sg * .11, W * .8), (a - sg * .3, W * .8)]
        v.plan(q if sg > 0 else q[::-1], c['lo'] - .02, c['lo'] + .14, chrome() if kind == 'step' else tr)
    a = c['house'][1][0] - .02
    g.tube([(a, .04, zb + .06), (a + .10, -.14, zb + .10), (a + .10, -.14, zb + .40), (a + .02, .06, zb + .52)], .012, chrome(), 5)
    g.box(a + .05, a + .16, -.20, -.12, zb + .12, zb + .38, tr)
    g.quad(a + .06, a + .10, zb + .14, zb + .36, -.203, chrome())
    # cab
    sm, drv = flat(r.choice(['#8a5a3a', '#4a4450', '#6a4a40']), .7), (W - .52 if f > 0 else .50)
    g.box(x + .05, c['house'][0][0] - .1, .14, W - .12, zl - .02, zl + .04, dark())
    v.seat(c['house'][1][0] - .80, drv - .25, drv + .25, zb - .22, sm, .60)
    v.helm(c['house'][1][0] - .30, drv, zb + .08, .22, .7)
    g.box(c['house'][1][0] - .10, c['house'][0][0], .12, W - .12, zb - .3, zb + .03, flat('#2c2832', .8))
    if who:
        v.who(c['house'][1][0] - .74, drv, zt - .04, .74, who if who != 'any' else None)
    for i, a in enumerate(c['ax']):
        v.wheel(a, c['r'], .2, .05, 'steel', rim=paint('#d8d0c4', .5, .3, .6))
        v.side(a - R_ - .20, a - R_ - .02, c['r'] * .55, c['lo'] + .06, rubber(), .004, arches=False) if i == 0 else None
    if dirt > .3:
        for a in c['ax']:
            v.card(veh_mud(r.randrange(6)), a - R_ - .30, c['lo'] + .18, .85, .34, out=.02, name='mud noink')
    if wash:
        q = '#e8e0d4' if sum(core.lin(col)) < 1.2 else '#6a5c54'
        a0, a1 = c['door']
        v.text('WASH ME', (a0 + a1) / 2 - .02, zb - .28, .15, q, 'RockSalt-Regular.ttf', w=.68, out=.012)
        v.text('no', (a0 + a1) / 2 - .16 * f, zb - .47, .11, q, 'PermanentMarker-Regular.ttf', out=.012)
    if lit:
        _beams(v, c['e'], z + .05, power * 1.2)
    return v.done()


def pickup(K, u, y=219, color=None, face=1, load='crates', dirt=.55, lit=False, who=None, two=True, sign=None, power=60, **at):
    """pickup truck with an open bed. load: crates, mattress, tyres, scrap, lumber, fruit, parcels, coal, dog or None; two = pale lower half;
    sign = a word on the door"""
    r, c = R(), CARS['pickup']
    col = color or r.choice(['#b5482e', '#3a7a8a', '#d8a03a', '#4f7f4a', '#8a4a5a', '#c8b48a'])
    m = coat(col, dirt)
    v = Veh('pickup', u, y, 1.84, face, **at)
    g, W = v.g, v.W
    _car(v, c, m, dirt, lit, who, wheels='steel' if r.random() < .5 else 'slots', bumper=chrome())
    if two:
        v.side(-2.46, 2.30, [(-2.46, .36), (2.30, .36)], .66, coat('#e0d4bc', dirt), .006)
    v.seam([(-.53, .42), (-.53, 1.07)], .020)
    if sign:
        v.text(sign, .32, .90, .15, '#241c28' if sum(core.lin(col)) > .5 else CREAM, SLAB, w=.86)
    x0, x1, z = -2.46, -.60, .75
    if load == 'mattress':
        q = cloth('#e0d8c8', '#7a94b8', .07)
        g.sheet(lambda s_, t: (x0 - .1 + 2.0 * s_, .14, z + .10 + .62 * t + .34 * s_ - .10 * math.sin(math.pi * s_)), 14, 2, q)
        g.sheet(lambda s_, t: (x0 - .1 + 2.0 * s_, .14 + .22 * t, z + .72 + .34 * s_ - .10 * math.sin(math.pi * s_)), 14, 2, q)
        for a in (x0 + .5, x0 + 1.4):
            g.tube([(a, .12, z + .3), (a, .13, z + .94 + (a - x0) * .16), (a, .5, z + .95 + (a - x0) * .16)], .012, flat('#c8a050'), 5)
        g.lathe([(0, 0), (.16, .02), (.18, .1), (.05, .5), (.05, .62), (0, .62)], x1 - .1, .8, z + .3, cloth('#7a3a4a'), 10)
    elif load == 'dog':
        _dog(g, x0 + .62, .52, z)
        cargo(v, 'parcels', x1 - .7, x1, .2, W - .3, z, .5)
    elif load == 'lumber':
        cargo(v, 'lumber', x0 - .7, x1 - .02, .24, W - .3, z + .12, .42)
        g.poly([(x0 - .80, .23, z + .32), (x0 - .72, .23, z + .32), (x0 - .74, .20, z - .02), (x0 - .84, .20, z + .02)], flat('#d8302a'))
    elif load:
        cargo(v, {'crates': 'fruit'}.get(load, load), x0 + .02, x1 - .02, .20, W - .24, z, {'coal': .85, 'scrap': .85, 'tyres': .62, 'parcels': .8}.get(load, .6))
    if lit:
        _beams(v, c['e'], .80, power)
    return v.done()


def _dog(g, a, b, z, c='#a8703a', c2='#f0e4d0'):
    """a sitting dog with its tongue out, looking along +a"""
    m, w = flat(c, .9), flat(c2, .9)
    g.lathe([(0, 0), (.17, .02), (.18, .14), (.13, .36), (.09, .46), (0, .48)], a, b, z, m, 12)
    g.ball(a + .06, b - .02, z + .58, .125, m, 12, rz=.115)
    g.ball(a + .17, b - .02, z + .545, .075, w, 10, rz=.055)
    g.ball(a + .235, b - .02, z + .565, .024, dark(), 7)
    g.poly([(a + .17, b - .03, z + .505), (a + .215, b - .03, z + .51), (a + .21, b - .035, z + .42), (a + .18, b - .035, z + .42)], flat('#e07080', .5))
    g.ball(a + .10, b - .135, z + .60, .016, dark(), 6)
    g.slab([(a - .04, z + .66), (a - .02, z + .48), (a - .10, z + .42), (a - .11, z + .62)], b - .15, b - .10, flat('#7a4a28', .9))
    for o in (.10, .02):
        g.tube([(a + o, b - .08, z + .30), (a + o + .06, b - .10, z + .02), (a + o + .11, b - .10, z + .02)], .036, m if o else w, 7)
    g.tube([(a - .15, b, z + .05), (a - .28, b, z + .08), (a - .34, b, z + .20)], .028, m, 6)
    g.lathe([(.105, 0), (.105, .035)], a + .02, b, z + .455, flat('#c8302a'), 12)


# ================================================================================================= lorries
def _rails(v, a0, a1, z=.62, h=.16):
    """chassis: two dark rails with cross members, propeller shaft, air tank"""
    g, W, m = v.g, v.W, dark()
    for b in (W * .27, W * .68):
        g.box(a0, a1, b, b + .08, z, z + h, m)
    a = a0 + .3
    while a < a1:
        g.box(a, a + .06, W * .27, W * .72, z + .02, z + h - .02, m)
        a += .8
    g.box(a0 + .1, a1 - .1, W * .3, W * .7, z - .10, z - .02, m)


def _flap(v, a, z, w=.42, t=None):
    """mud flap behind a wheel"""
    v.g.box(a - .02, a + .01, .02, .02 + w, z - .46, z, rubber())


def _toolbox(v, a0, a1, z0, z1, c='#8a8f98'):
    g, m = v.g, paint(c, .4, .4, .6)
    g.box(a0, a1, .06, .55, z0, z1, m)
    g.box(a0 + .02, a1 - .02, .050, .062, z0 + .02, z1 - .02, m)
    g.box((a0 + a1) / 2 - .05, (a0 + a1) / 2 + .05, .035, .052, z1 - .10, z1 - .07, chrome())


def _tank(v, a0, a1, z, r=.27, mat=None):
    """fuel tank along the frame"""
    m = mat or metal('#b8bcc4', .22, .05, .4)
    v.g.lathe([(0, a0), (r * .9, a0 + .01), (r, a0 + .04), (r, a1 - .04), (r * .9, a1 - .01), (0, a1)], 0, .06 + r, z, m, 18, 'x')
    for a in (a0 + .18, a1 - .18):
        v.g.lathe([(r + .012, a - .025), (r + .012, a + .025)], 0, .06 + r, z, dark(), 18, 'x')
    v.g.lathe([(.06, 0), (.06, .05), (0, .05)], a1 - .32, .06 + r * .6, z + r * .88, chrome(), 10)


def _boxbody(v, a0, a1, z0, z1, c, art=None, dirt=.35, b=-.10, W=None, lit=False, seams=.92, aw=None, mat=None):
    """lorry body: panel between aluminium edges, rivets, lamps, picture on its side"""
    g, W, m, al = v.g, W or v.W + .10, mat or paint(c, .4, .12 + .3 * dirt, .3 + .6 * dirt), metal('#a8acb4', .4, .1, .55)
    g.box(a0, a1, b, W, z0, z1, m, top=metal('#8a9096', .6, .15, .7, .4))
    for z in (z0 - .03, z1 - .09):
        g.box(a0 - .02, a1 + .02, b - .022, W + .02, z, z + .11, al)
    for a in (a0, a1 - .07):
        g.box(a - .012, a + .082, b - .026, b + .2, z0, z1 - .05, al)
    n = max(2, round((a1 - a0) / seams))
    for i in range(1, n):
        a = a0 + (a1 - a0) * i / n
        g.box(a - .010, a + .010, b - .005, b, z0 + .08, z1 - .09, m)
    for i in range(int((a1 - a0) / .16)):
        a = a0 + .12 + i * .16
        for z in (z0 + .025, z1 - .035):
            g.box(a - .012, a + .012, b - .030, b - .022, z - .012, z + .012, al)
    if art:
        v.card(art, (a0 + a1) / 2, (z0 + z1) / 2 + .02, aw or (a1 - a0 - .30), z1 - z0 - .28, b=b, out=.012, rough=.5)
    am, rd = [emit(x, 5, 2.6) if lit else flat(y, .3, .6) for x, y in (('#ffa030', '#d8862e'), ('#ff3020', '#b3202a'))]
    for a, q in ((a1 - .12, am), ((a0 + a1) / 2, am), (a0 + .12, rd)):
        g.box(a - .05, a + .05, b - .04, b - .02, z1 - .06, z1 - .015, q)
    for a, q in ((a1 - .2, am), ((a0 + a1) / 2, am), (a0 + .2, rd)):
        g.box(a - .06, a + .06, b - .035, b - .02, z0 + .0, z0 + .045, q)


def _litbody(livery, w, h, color, title, sub, note, pic, style=None):
    """picture and body colour for a lorry side"""
    if livery == 'plain' and not title:
        return color or '#c8c4bc', None
    c, art = _livery(livery if livery != 'plain' else 'movers', round(w, 2), round(h, 2), title=title, sub=sub if title is None or sub else '', note=note if title is None or note else '', pic=pic, style=style)
    return color or c, art


def box_truck(K, u, y=219, livery=None, face=1, color=None, cab=None, back='shut', load=None, dirt=.4, lit=False, who=None, title=None, sub=None, note=None, pic=None,
              L=4.7, H=2.0, power=50, **at):
    """lorry with a big box. livery / title / sub / note / pic as in van(); cab = colour of the cab; L, H = size of the box in metres.
    back='open': shutter up, light inside, the tail lift down with `load` on it (parcels, tv, fruit, chairs ..)"""
    r = R()
    livery = livery or r.choice(['movers', 'fruit', 'soda', 'ice', 'bedding', 'paper', 'meat'])
    col, art = _litbody(livery, L - .30, H - .28, color, title, sub, note, pic)
    W, x = 2.1, -.45 + L / 2                                            # x = where the cab begins
    v = Veh('box truck', u, y, W, face, **at)
    g, f, n = v.g, v.f, x + 2.36                                        # n = nose
    if not cab:                                                         # a pale box gets a cab in the colour of its letters
        cab = LIVERY[livery][1]['c1'] if livery in LIVERY and sum(core.lin(col)) > 1.5 else core.shade(col, -.12)
    m = coat(cab, dirt)
    v.bulge, v.ends, v.turn = [(.50, .10), (.74, .06), (1.40, .08), (1.6, .08)], (x, n, .02, .30), .16
    v.arches = [(x + 1.32, .53, .43)]
    top = [(x, 1.42), (x + 1.24, 1.42), (x + 1.32, 1.40), (n - .10, 1.24), (n, 1.12)]
    v.side(x, n, .52, top, m)
    v.shade(x + .05, n - .2, .5, 1.0)
    v.deck(x + 1.22, n, top, m, .07)
    v.house([(x + 1.24, x + .88, 'p'), (x + 1.12, x + .80, 'g'), (x + .20, x + .20, 'p'), (x, x + .02, '')], 1.42, 1.48, 2.10, 2.28, .09, .20, m, pane(), flat('#2a2630', .5), None, .06)
    v.seam([(x + .12, .56), (x + .12, 2.2)])
    v.seam([(x + 1.16, 1.05), (x + 1.16, 1.42)])
    v.side(x + .20, x + .34, 1.20, 1.235, chrome(), .024)
    g.box(x + .16, x + .84, -.02, .30, .40, .46, galv())
    if who:
        v.who(x + .52, W - .5 if f > 0 else .5, 2.10, .74, who if who != 'any' else None)
    v.seat(x + .42, .24, W - .24, 1.14, flat('#4a3a3a', .7), .62)
    v.helm(x + .98, W - .5 if f > 0 else .5, 1.52, .22, .6)
    v.side(n - .13, n - .006, .86, 1.04, emit('#fff0c0', 14, 4.) if lit else flat('#e6ecec', .08, .9), .010)
    v.side(n - .34, n - .18, .88, .98, emit('#ff9a30', 5, 2.6) if lit else flat('#e08a2a', .2, .7), .010)
    q = [(n - .44, .02), (n - .02, .02), (n + .12, .12), (n + .14, .3), (n + .14, W * .8), (n - .3, W * .8)]
    v.plan(q, .48, .70, chrome())
    a = x + 1.08
    g.tube([(a, .1, 1.50), (a + .10, -.16, 1.54), (a + .10, -.16, 1.98), (a, .14, 2.06)], .013, chrome(), 5)
    g.box(a + .04, a + .16, -.22, -.14, 1.58, 1.94, rubber())
    # box, frame, underneath
    b0, b1, z0 = x - .10 - L, x - .10, 1.02
    ax = b0 + 1.42
    _rails(v, b0 + .05, n - .5)
    _boxbody(v, b0, b1, z0, z0 + H, col, art, dirt, lit=lit)
    v.wheel(x + 1.32, .43, .24, .08, 'truck', rim=paint('#d8d0c4', .5, .3, .6))
    v.wheel(ax, .43, .44, .06, 'twin', rim=paint('#d8d0c4', .5, .3, .6))
    g.slab([(ax + .56 * math.cos(t), .46 + .56 * math.sin(t)) for t in (math.pi * i / 10 for i in range(11))] + [(ax + .53 * math.cos(t), .46 + .53 * math.sin(t)) for t in (math.pi * (10 - i) / 10 for i in range(11))], .02, .5, rubber())
    _flap(v, ax - .62, .84)
    _toolbox(v, x - 1.25, x - .62, .48, .92, core.shade(cab, -.3))
    _tank(v, x - .52, x - .02, .70, .22, metal('#5a5860', .5, .3, .7))
    if L > 4.2:                                                         # spare wheel under the floor, lying flat
        g.lathe([(0, 0), (.36, 0), (.40, .05), (.40, .17), (.36, .22), (0, .22)], ax + 1.15, .62, .60, rubber(), 20)
    g.box(b0 - .02, b0 + .06, .1, W - .1, .48, .58, paint('#c8402e', .5, .4, .5))
    v.g.box(b0 - .03, b0 + .02, .02, .22, .74, .90, emit('#ff3020', 5, 2.4) if lit else flat('#b3202a', .2, .8))
    if back == 'open':
        o = .98
        g.box(b0 - 1.36, b0 - .02, -.06, W, o - .05, o, metal('#7a7c84', .5, .5, .6))                       # tail lift
        g.box(b0 - 1.38, b0 - 1.32, -.07, W, o - .06, o + .02, paint('#d8a02e', .5, .5, .5))
        for i in range(5):
            g.box(b0 - 1.30 + i * .26, b0 - 1.17 + i * .26, -.066, -.06, o - .05, o - .0, paint('#d8a02e' if i % 2 else '#241f28', .5, .4, .5))
        g.tube([(b0 + .02, .04, z0 + 1.0), (b0 - 1.0, .02, o)], .014, steel(), 5)
        g.box(b0 - .05, b0 - .0, .0, .05, o, z0 + .1, steel())
        cargo(v, load or {'movers': 'home', 'fruit': 'fruit', 'soda': 'soda', 'tv': 'tv', 'laundry': 'post'}.get(livery, 'parcels'), b0 - 1.26, b0 - .12, .06, .75, o, .86)
        v.lamp(b0 - .22, .6, z0 + H - .25, power, '#ffd49a', size=.15)
        v.glow(b0 - .4, .3, z0 + .9, 34, '#ffd49a', .14)
        g.box(b0 - .05, b0 + .02, .1, W - .1, z0 + H - .20, z0 + H - .02, galv())
    if lit:
        _beams(v, (b0, n), .95, power)
    return v.done()


@art2d.cached
def veh_owl(c='#f4e2b8', c2='#2a2440', c3='#f0b03a', s=300, v=1):
    """NIGHT OWL LINES: an owl with a cap in front of a moon"""
    im = Image.new('RGBA', (s * 2, s * 2), (0, 0, 0, 0))
    d, k = ImageDraw.Draw(im), s * 2
    E = lambda x, y, rx, ry, f, o=None: d.ellipse(((x - rx) * k, (y - ry) * k, (x + rx) * k, (y + ry) * k), fill=f, outline=o, width=int(k * .012))
    E(.5, .5, .48, .48, c3)
    E(.5, .5, .44, .44, None, c2)
    E(.5, .60, .24, .30, '#7a5a48', c2)
    E(.5, .68, .15, .20, c, None)
    for y in (.62, .70, .78):
        for x in (.42, .5, .58):
            d.arc(((x - .035) * k, (y - .03) * k, (x + .035) * k, (y + .03) * k), 0, 180, fill='#a8784a', width=int(k * .012))
    for sg in (-1, 1):
        d.polygon([((.5 + sg * .20) * k, .38 * k), ((.5 + sg * .235) * k, .22 * k), ((.5 + sg * .06) * k, .33 * k)], fill='#7a5a48', outline=c2)
        E(.5 + sg * .10, .43, .095, .095, c, c2)
        E(.5 + sg * .09, .43, .045, .045, c2)
        E(.5 + sg * .075, .415, .014, .014, '#ffffff')
    d.polygon([(.46 * k, .49 * k), (.54 * k, .49 * k), (.5 * k, .56 * k)], fill=c3, outline=c2)
    d.pieslice((.30 * k, .16 * k, .70 * k, .46 * k), 180, 360, fill=c2)
    d.rectangle((.30 * k, .295 * k, .78 * k, .325 * k), fill='#c8402e')
    return im.resize((s, s), Image.LANCZOS)


def lorry(K, u, y=219, livery=None, face=1, cab='#8a2f34', trailer='box', color=None, L=9., H=2.3, dirt=.35, lit=False, who=None, tractor=True, title=None, sub=None, note=None, pic=None,
          load='steel', running=False, power=60, **at):
    """articulated lorry: long nose, sleeper, chrome stacks (NIGHT OWL LINES). trailer = box (livery / title .. as in van), container
    (ribbed, title in stencil), flat (load = steel, pipes, lumber, crates) or None. tractor=False: a trailer left on its legs.
    L, H = trailer in metres; the whole thing is L + 4.3 long (372 units by default). running: smoke from the stacks in the game"""
    r = R()
    W = 2.3
    n = (L + 4.3) / 2 if tractor and trailer else L / 2 if trailer else 3.1     # nose
    v = Veh('lorry', u, y, W, face, **at)
    g, f = v.g, v.f
    red = emit('#ff3020', 5, 2.4) if lit else flat('#b3202a', .2, .8)
    amb = emit('#ffa030', 5, 2.6) if lit else flat('#e08a2a', .3, .7)
    if trailer:
        t1 = n - 4.3 if tractor else n
        t0, z0 = t1 - L, 1.16
        _rails(v, t0 + .1, t1 - .2, z0 - .24, .20)
        if trailer == 'box':
            livery = livery or r.choice(['bedding', 'fruit', 'soda', 'ice', 'meat', 'bread'])
            col, art = _litbody(livery, min(L - .4, (H - .3) * 3.6), H - .30, color, title, sub, note, pic)
            _boxbody(v, t0, t1, z0, z0 + H, col, art, dirt, b=0., W=W, lit=lit, aw=min(L - .4, (H - .3) * 3.6))
        elif trailer == 'container':
            c = color or r.choice(['#b8482e', '#2f6a8a', '#4a7a4a', '#c8882e', '#7a4a6a'])
            _container(v, t0 + .1, t1 - .1, z0 + .04, z0 + .04 + H, c, title or r.choice(['CORMORANT', 'TIDEWATER', 'BLUE ANCHOR', 'HALCYON']), sub or 'BELLWETHER - EVERYWHERE', dirt)
            g.box(t0, t1, .02, W - .02, z0 - .06, z0 + .03, metal('#5a5860', .5, .5, .6))
        else:
            g.box(t0, t1, .0, W, z0 - .06, z0 + .02, wood('#7a5a42', tone=.5), front=metal('#6a6870', .5, .5, .6))
            g.box(t1 - .08, t1, .0, W, z0, z0 + 1.0, metal('#7a7880', .5, .4, .6))
            _freight(v, load, t0 + .3, t1 - .3, .16, W - .2, z0 + .03)
        for i in range(2):                                              # wheels of the trailer, legs, flaps, spare
            v.wheel(t0 + .75 + i * 1.12, .47, .44, .05, 'twin', rim=paint('#c8c4bc', .5, .3, .6))
        _flap(v, t0 + .18, .92)
        g.box(t0 - .02, t0 + .05, .1, W - .1, .50, .60, paint('#c8402e', .5, .4, .5))
        g.box(t0 - .03, t0 + .03, .02, .30, .84, 1.0, red)
        a = t1 - (2.9 if tractor else 1.5)
        dz = .34 if tractor else 0.
        for b in (.16, W - .3):
            g.box(a - .06, a + .06, b, b + .12, .42 + dz, z0 - .1, steel())
            g.box(a - .04, a + .04, b + .02, b + .10, .06 + dz, .5 + dz, chrome())
            g.box(a - .16, a + .16, b - .04, b + .16, .0 + dz, .05 + dz, steel())
        g.tube([(a, .18, z0 - .2), (a + .32, .14, z0 - .24), (a + .32, .10, z0 - .40)], .014, steel(), 5)
        if L > 6.5:
            _toolbox(v, a - 1.6, a - .7, .62, 1.0, '#6a6870')
    if tractor:
        m = coat(cab, dirt * .7)
        x = n - 3.05                                                    # back of the cab
        v.bulge, v.ends, v.turn = [(.6, .12), (1.0, .10), (1.62, .12), (1.9, .12)], (x, n, .02, .26), .16
        v.arches = [(n - .98, .60, .52)]
        top = [(x, 1.66), (n - 1.80, 1.66), (n - 1.72, 1.64), (n - .10, 1.50), (n, 1.36)]
        v.side(x, n, .66, top, m)
        v.shade(x + .05, n - .25, .6, 1.2)
        v.deck(n - 1.82, n, top, m, .10)
        v.house([(n - 1.80, n - 2.12, 'p'), (n - 1.92, n - 2.20, 'g'), (n - 2.86, n - 2.86, 'p'), (x, x, '')], 1.66, 1.72, 2.36, 2.56, .13, .22, m, pane(), flat('#2a2630', .5), None, .07)
        g.box(x - .94, x, .10, W - .10, .86, 2.74, m)                                                      # sleeper
        g.prism([(.10, 2.74), (W - .10, 2.74), (W - .35, 2.98), (.35, 2.98)], x - .94, n - 2.5, m)
        v.window(x - .66, x - .24, 1.86, 2.28, pane(), .08, chrome(), b=.10)
        g.quad(x - .70, x - .20, 1.82, 2.32, .30, roomwall('#c8965a', '#ffb45c', 1.6, 1.6, 2.4) if lit else dark())     # somebody is asleep in here
        g.sheet(lambda s_, t: (x - .64 + .24 * s_, .16 + .02 * math.sin(s_ * 14), 1.88 + .38 * t), 10, 1, cloth('#a8483c'))
        for a, z0_, z1_ in ((n - 2.94, .70, 2.44), (n - 1.86, 1.16, 1.64)):
            v.seam([(a, z0_), (a, z1_)])
        v.side(n - 2.84, n - 2.68, 1.54, 1.575, chrome(), .024)
        # stripes, name, owl
        for o, c in ((0., '#f0b03a'), (.075, CREAM), (.15, '#e8762a')):
            v.side(n - 1.70, n - .20, lambda a, o=o: 1.20 - o + (a - n + 1.7) * .02, lambda a, o=o: 1.25 - o + (a - n + 1.7) * .02, flat(c, .4), .010)
        v.text('NIGHT OWL', n - 2.36, 1.32, .17, '#f4e2b8', SLAB, w=.92)
        v.text('LINES', n - 2.36, 1.12, .12, '#f0b03a', w=.42)
        v.card(veh_owl(), x - .47, 1.38, .62, .62, b=.10, out=.008)
        # louvres, headlamp, bumper, grille edge, horns, lamps on the roof, visor, mirror
        for i in range(6):
            a = n - 1.62 + i * .07
            v.seam([(a, 1.32), (a, 1.48)], .02, dark(), .012)
        v.side(n - .15, n - .008, 1.06, 1.26, emit('#fff0c0', 14, 4.) if lit else flat('#e6ecec', .08, .9), .012)
        v.side(n - .20, n - .004, 1.03, 1.06, chrome(), .016)
        v.side(n - .34, n - .20, 1.10, 1.20, amb, .010)
        g.box(n - .02, n + .05, .22, W - .22, .72, 1.46, chrome())
        q = [(n - .56, .03), (n - .02, .03), (n + .16, .16), (n + .18, .4), (n + .18, W * .8), (n - .3, W * .8)]
        v.plan(q, .40, .72, chrome())
        for i in range(12):
            t0_, t1_ = math.pi * i / 12, math.pi * (i + 1) / 12
            p = [(n - .98 + q * math.cos(t), .52 + q * math.sin(t)) for q, t in ((.595, t0_), (.64, t0_), (.64, t1_), (.595, t1_))]
            g.poly([(a, v.b(a, z) - .014, z) for a, z in p], chrome())
        for i, b in enumerate((.5, .8)):
            g.lathe([(.02, 0), (.03, .34), (.075, .46)], n - 2.62 + i * .1, b, 2.80, chrome(), 10, 'x')
        for i in range(5):
            b = .34 + i * (W - .68) / 4
            g.box(n - 2.24, n - 2.16, b - .05, b + .05, 2.60, 2.67, amb)
        g.box(n - 2.14, n - 1.96, .16, W - .16, 2.40, 2.43, m)
        g.tube([(n - 1.94, .1, 1.80), (n - 1.80, -.16, 1.84), (n - 1.80, -.16, 2.34), (n - 1.98, .14, 2.44)], .014, chrome(), 5)
        g.box(n - 1.86, n - 1.74, -.21, -.13, 1.88, 2.30, chrome())
        # stacks, tank, steps, rear frame, wheels
        for b in (.10, W - .22):
            g.lathe([(.05, 0), (.05, .5), (.085, .52), (.085, 1.45), (.05, 1.48), (.05, 2.06), (.045, 2.10)], x - 1.06, b + .06, 1.10, chrome(), 14)
            for i in range(9):
                g.lathe([(.088, .60 + i * .09), (.088, .64 + i * .09)], x - 1.06, b + .06, 1.10, dark(), 14)
            g.tube([(x - 1.06, b + .06, 3.18), (x - 1.16, b + .06, 3.30)], .046, chrome(), 10)
        if running:
            K.add_ambient('smoke', *v.scr(x - 1.18, .16, 3.36), rate=.8)
        _tank(v, x - .16, x + 1.02, .70, .30)
        for z in (.50, .78):
            g.box(x + .2, x + .74, -.0, .10, z, z + .03, galv())
        _rails(v, n - 6.5 if trailer else -3.1, n - .4, .66)
        e = n - 6.1 if trailer else -2.8
        for a in ((e, e + 1.14) if L > 7 or not trailer else (e + .6,)):
            v.wheel(a, .50, .44, .05, 'twin', rim=metal('#c4c8d0', .25, .05, .3))
            p = [(a + .60 * math.cos(math.pi * i / 10), .54 + .60 * math.sin(math.pi * i / 10)) for i in range(11)]
            g.slab(p + [(a + .57 * math.cos(math.pi * i / 10), .54 + .57 * math.sin(math.pi * i / 10)) for i in reversed(range(11))], .03, .5, chrome())
        v.wheel(n - .98, .50, .26, .08, 'truck', rim=metal('#c4c8d0', .25, .05, .3))
        if not trailer:
            g.box(-2.4, -1.3, .5, W - .5, .84, .92, iron())
            g.box(-3.12, -3.06, .1, .3, .72, .86, red)
        dr = W - .55 if f > 0 else .55
        v.seat(n - 2.70, .25, W - .25, 1.36, flat('#5a3a34', .7), .7)
        v.helm(n - 2.12, dr, 1.76, .24, .6)
        if who:
            v.who(n - 2.58, dr, 2.34, .76, who if who != 'any' else None)
        if lit:
            _beams(v, (t0 if trailer else -3.1, n), 1.15, power)
    return v.done()


def _container(v, a0, a1, z0, z1, c, title, sub='', dirt=.4, b0=0., b1=None, end=False):
    """steel box with ribbed sides and its owner's name"""
    g, b1, m = v.g, v.W if b1 is None else b1, paint(c, .5, .3 + .4 * dirt, .5 + .4 * dirt, under='#7a4028')
    g.box(a0, a1, b0 + .05, b1, z0, z1 - .02, m, top=paint(core.shade(c, -.1), .6, .4, .8))
    x, w = a0 + .12, .155
    while x < a1 - .12 - w:                                             # pressed ribs: outer face, slope, inner face
        g.slab([(x, z0 + .12), (x + w * .62, z0 + .12), (x + w * .62, z1 - .12), (x, z1 - .12)], b0 + .012, b0 + .06, m)
        x += w
    for z in (z0, z1 - .12):
        g.box(a0, a1, b0, b1 + .01, z, z + .12, m)
    for a in (a0, a1 - .12):
        g.box(a, a + .12, b0 - .004, b0 + .10, z0, z1, m)
        for z in (z0, z1 - .11):
            g.box(a - .004, a + .124, b0 - .012, b0 + .1, z, z + .11, metal('#8a8a90', .5, .5, .6))
            g.box(a + .04, a + .08, b0 - .014, b0 - .011, z + .03, z + .08, dark())
    if title:
        L, h = a1 - a0, z1 - z0
        v.text(title, (a0 + a1) / 2, z0 + h * (.56 if sub else .5), min(h * .34, L * .20), CREAM, STEN, w=L * .72, b=b0 + .008)
        if sub:
            v.text(sub, (a0 + a1) / 2, z0 + h * .27, h * .10, CREAM, w=L * .50, b=b0 + .008)
        v.text('BWTU 40%d' % R().randrange(1000, 9999), a1 - .72, z1 - .24, .10, CREAM, w=.80, b=b0 + .008)


def _freight(v, load, a0, a1, b0, b1, z):
    """heavy goods for flat wagons and trailers: steel (beams), coils, pipes, lumber, crates, slab"""
    g, r, L = v.g, R(), a1 - a0
    if load == 'steel':
        m = metal('#8a4a34', .6, .9, .6, .3)
        for k, n in enumerate((4, 4, 3)):
            zz = z + .10 + k * .34
            for i in range(2):
                a = a0 + .4 + i * (L - .8)
                g.box(a - .05, a + .05, b0, b1, zz - .10, zz - .005, wood('#8a6844'))
            for i in range(n):
                b, o = b0 + i * (b1 - b0) / 4 + k * .1, r.uniform(-.12, .12)
                g.box(a0 + o, a1 + o, b, b + .24, zz, zz + .03, m)
                g.box(a0 + o, a1 + o, b + .105, b + .135, zz + .03, zz + .21, m)
                g.box(a0 + o, a1 + o, b, b + .24, zz + .21, zz + .24, m)
        v.text('BELLWETHER  IRONWORKS', a0 + L * .32, z + .22, .085, CREAM, STEN, w=min(2.4, L * .4), b=b0 + .10)
    elif load == 'coils':
        n = max(2, int(L / 1.35))
        for i in range(n):
            a, q = a0 + (i + .5) * L / n, r.uniform(.48, .58)
            g.lathe([(q * .42, .02), (q * .46, 0), (q * .97, 0), (q, .02), (q, 1.2), (q * .42, 1.2)], a, b0 + .1, z + q + .06, metal('#9aa0aa', .3, .25, .3), 30, 'y')
            for t in (.58, .70, .84):
                g.lathe([(q * t, -.004), (q * (t + .02), -.004)], a, b0 + .1, z + q + .06, dark(), 30, 'y')
            g.lathe([(0, .5), (q * .42, .5)], a, b0 + .1, z + q + .06, dark(), 20, 'y')
            for t in (.9, 2.6):
                g.rod((a + q * .4 * math.cos(t), b0 + .092, z + q + .06 + q * .4 * math.sin(t)), (a + q * math.cos(t), b0 + .092, z + q + .06 + q * math.sin(t)), .012, flat('#c8ccd0', .3, .8), 4)
            for sd in (-1, 1):
                g.prism([(b0, z), (b1, z), (b1, z + .16), (b0, z + .16)], a + sd * q * .72 - .07, a + sd * q * .72 + .07, wood('#8a6844'))
    elif load == 'pipes':
        q, m = .17, metal('#7a8a94', .45, .5, .5)
        for k in range(3):
            for i in range(5 - k):
                b, zz = b0 + q + (i + k / 2) * 2 * q, z + .10 + q + k * q * 1.74
                g.lathe([(q * .8, a0 + .02), (q, a0), (q, a1), (q * .8, a1)], 0, b, zz, m, 12, 'x')
        for a in (a0 + .5, a1 - .5):
            g.box(a - .05, a + .05, b0, b1, z, z + .095, wood('#8a6844'))
    elif load == 'lumber':
        cargo(v, 'lumber', a0, a1, b0, b1 - .2, z + .02, 1.0)
    elif load == 'slab':                                                # a piece of machinery under a tarpaulin
        c = cloth('#4a6a5a')
        top = _mound(v, a0 + L * .12, a1 - L * .12, b0, b1, z, 1.35, c, .05, 20, lambda t: min(1., t * 5, (1 - t) * 4) * (1. if t < .55 else .72))
        for i in range(6):
            a = a0 + L * (.18 + .128 * i)
            g.tube([(a, b0 - .02, z), (a, b0 - .02, min(top(a) * .7 + z * .3, z + .8)), (a, b0 + .5, top(a) + .02)], .012, flat('#d8c8a0'), 5)
    else:
        n = max(2, int(L / 1.1))
        for i in range(n):
            a, w, h = a0 + (i + .5) * L / n, r.uniform(.8, 1.0), r.uniform(.7, 1.15)
            m = wood(r.choice(['#b08a56', '#a07a4a', '#c09a66']), tone=.5)
            g.box(a - w / 2, a + w / 2, b0 + .1, b0 + 1.1, z, z + h, m)
            for q in (a - w / 2, a + w / 2 - .09):
                g.box(q, q + .09, b0 + .075, b0 + .1, z, z + h, m)
            for q in (z, z + h - .09):
                g.box(a - w / 2, a + w / 2, b0 + .07, b0 + .1, q, q + .09, m)
            v.text(r.choice(['HEAVY', 'THIS SIDE UP', 'FRAGILE', 'LESS FRAGILE', 'NOT YOURS']), a, z + h / 2, .13, '#3a2430', STEN, w=w * .7, b=b0 + .095)


def truck_back(K, u, y=214, z=0., load='chairs', doors='open', color='#c8c4bc', H=2.1, depth=2.4, lit=True, label='', power=60, plate='BW 4471', d=None):
    """the back of a box truck seen straight on (reversed up to a dock or parked in a yard): doors = open (folded round, load and lamp
    inside), shutter (half way up) or shut (label = sign on the doors). Needs room behind: use it in an opening or on open ground"""
    g, x, d0, W = G('truck back'), X(u), D(y, z) if d is None else d, 2.24
    v = Veh('truck back', u, y, depth, 1, z, None, d0)                  # only for cargo(): here a runs across, b into the box
    al, dk, m = metal('#a8acb4', .4, .1, .5), dark(), paint(color, .45, .35, .6)
    g = v.g
    z0, w = 1.02, W / 2
    for sd in (-1, 1):
        g.box(sd * w, sd * (w - .07), 0, .08, z0, z0 + H, al)
        g.box(sd * w, sd * (w - .03), .08, depth, z0, z0 + H, m)
        g.box(sd * (w - .05), sd * (w - .36), -.03, .03, z0 - .24, z0 - .08, emit('#ff3020', 5, 2.3) if lit else flat('#a8202a', .2, .8))
        g.box(sd * (w - .38), sd * (w - .50), -.03, .03, z0 - .24, z0 - .08, emit('#ffa030', 4, 2.) if lit else flat('#d8862e', .3, .6))
        g.lathe([(.5, 0), (.5, .4)], sd * (w - .42), 1.2, .46, rubber(), 20, 'x')
        for q in (.30, .62):
            g.box(sd * (w - q) - .13, sd * (w - q) + .13, .55, 1.5, 0, .92, rubber())
        g.box(sd * (w - .16), sd * (w - .78), .42, .45, .20, .84, rubber())
    g.box(-w, w, 0, .08, z0 + H - .12, z0 + H, al)
    g.box(-w, w, 0, depth, z0 + H, z0 + H + .03, m)
    g.box(-w, w, -.02, depth, z0 - .06, z0, al, top=wood('#8a6a4a', tone=.6))
    g.box(-w + .1, w - .1, .1, .2, .62, z0 - .06, dk)
    g.box(-w + .05, w - .05, -.10, .02, .44, .58, paint('#d8c8a8', .5, .5, .6))
    for i in range(7):
        g.slab([(-w + .10 + i * .30, .44), (-w + .22 + i * .30, .44), (-w + .32 + i * .30, .58), (-w + .20 + i * .30, .58)], -.106, -.10, paint('#c8402e', .5, .5, .5))
    g.box(-.22, .22, -.05, -.02, .72, .84, flat('#e8e4d8', .4))
    v.text(plate, 0, .78, .09, '#28406a', b=-.05, w=.36)
    for i in range(3):
        g.box(-.3 + i * .3 - .05, -.3 + i * .3 + .05, -.03, 0, z0 + H - .085, z0 + H - .035, emit('#ff3020', 5, 2.3) if lit else flat('#a8202a', .3, .6))
    if doors == 'shut':
        for sd in (-1, 1):
            g.box(sd * .01, sd * (w - .07), .02, .06, z0 + .01, z0 + H - .13, m)
            for q in (.16, .52):
                g.tube([(sd * q, -.01, z0 + .04), (sd * q, -.01, z0 + H - .16)], .017, al, 6)
                g.box(sd * q - .05, sd * q + .16, -.04, -.01, z0 + .74, z0 + .79, al)
        if label:
            v.text(label, 0, z0 + H * .68, .22, '#2a2430', SLAB, w=1.5, b=.02)
    else:
        g.box(-w, w, depth, depth + .04, z0, z0 + H, paint('#b8ac98', .7, .2, .5))
        for i in range(5):
            for sd in (-1, 1):
                g.box(sd * (w - .03), sd * (w - .06), .1, depth, z0 + .3 + i * .36, z0 + .34 + i * .36, wood('#8a6a4a'))
        if load:
            cargo(v, load, -w + .10, w - .10, .30, 1.2, z0 + .01, {'chairs': 1.5, 'home': 1.1, 'parcels': 1.5}.get(load, 1.1))
        if lit:
            g.box(-.16, .16, .6, .74, z0 + H - .05, z0 + H - .01, emit('#ffe6b8', 7, 3.))
            light('AREA', (x, d0 + .5, z + z0 + H - .10), power, '#ffd8a0', 1.2, (math.radians(18), 0, 0), .4)
        if doors == 'open':                                             # doors folded back along the sides: only their edges show
            for sd in (-1, 1):
                g.box(sd * (w + .01), sd * (w + .06), -.02, .9, z0 + .01, z0 + H - .1, m)
                g.box(sd * (w + .06), sd * (w + .09), .0, .05, z0 + .5, z0 + H - .5, al)
        else:
            n = 9
            for i in range(n):
                q = z0 + H - .13 - i * .085
                g.box(-w + .07, w - .07, .02 + (i % 2) * .006, .05, q - .082, q, galv())
            g.tube([(.3, .0, q - .08), (.3, -.01, q - .30)], .008, flat('#d8c8a0'), 4)
    return v.done()


# ================================================================================================= tow truck
def _pontoon(v, a, r, m, b=.02, w=.44, zc=None, back=1.12, nose=1.0, full=.10, tail=0.):
    """rounded old mudguard over the wheel at a: lip in front, shoulder, top"""
    zc = r if zc is None else zc

    def f(s_, t):
        q = math.pi * (back - (back - 1 + nose) * s_)                   # from the back edge over the top to the front edge
        o, bb = [(r + .06, b + .02), (r + .10, b), (r + .10 + full * .7, b + .03), (r + .10 + full, b + .12), (r + .10 + full, b + w)][round(t * 4)]
        e = 1 + .16 * max(0., -math.cos(q)) + .10 * max(0., math.cos(q))
        x, z = o * e * math.cos(q), o * math.sin(q)
        return a + x - tail * max(0., -math.cos(q)) ** 3 * (1 - math.sin(q)), bb, max(.30, zc + z)
    v.g.sheet(f, 18, 4, m)


def _teddy(g, a, b, z, k=1.):
    """one-eyed bear wired to the bumper"""
    m, q = cloth('#a8743c'), flat('#e0c090', .9)
    g.ball(a, b, z + .13 * k, .10 * k, m, 9, rz=.12 * k)
    g.ball(a, b - .06 * k, z + .13 * k, .065 * k, q, 8)
    g.ball(a + .01, b - .02, z + .31 * k, .090 * k, m, 10)
    g.ball(a + .035 * k, b - .09 * k, z + .285 * k, .040 * k, q, 8)
    g.ball(a + .045 * k, b - .125 * k, z + .295 * k, .014 * k, dark(), 6)
    g.ball(a + .045 * k, b - .095 * k, z + .335 * k, .013 * k, dark(), 6)
    for s_ in (-1, 1):
        g.ball(a + s_ * .07 * k, b, z + .385 * k, .034 * k, m, 7)
        g.tube([(a + s_ * .08 * k, b - .03, z + .19 * k), (a + s_ * .16 * k, b - .06, z + .24 * k)], .034 * k, m, 6)
        g.tube([(a + s_ * .05 * k, b - .03, z + .05 * k), (a + s_ * .09 * k, b - .13 * k, z + .03 * k)], .038 * k, m, 6)
    g.tube([(a - .12 * k, b - .06, z + .10 * k), (a, b - .125 * k, z + .115 * k), (a + .12 * k, b - .06, z + .10 * k)], .010, flat('#d83a2a', .4), 4)


def tow_truck(K, u, y=219, face=1, color='#3a7f88', odd='#d09a34', dirt=.7, lit=False, who=None, one=False, beacon='tow beacon', hook='tow hook', tow=None, steam=False,
              title='MERCER', sub='TOWING', power=60, **at):
    """Mara's tow truck: round old cab, MERCER TOWING on the door, one mudguard from another truck, crane with a swinging hook, amber
    beacon (names for the game, None = still), a one-eyed teddy on the bumper. one = near headlamp broken and taped, tow = kind of car
    on the hook ('hatch', 'sedan' ..), steam = the radiator boils"""
    v = Veh('tow truck', u, y, 2.0, face, **at)
    g, f, W = v.g, v.f, v.W
    m, m2, dk = coat(color, dirt), coat(odd, dirt), dark()
    rim = paint('#e4dcc8', .5, .3, .6)
    ax, fx, r = -1.62, 1.92, .42
    _rails(v, -2.9, 2.55, .56, .15)
    g.box(-.1, 2.5, .5, W - .5, .50, 1.0, dk)
    # cab
    v.bulge, v.ends, v.turn = [(.5, .26), (.95, .20), (1.42, .24)], (-.02, 1.30, .14, .05), .10
    v.side(-.02, 1.24, .52, 1.42, m)
    g.box(-.02, .02, .34, W - .34, .52, 1.42, m)
    v.house([(1.20, .86, 'p'), (1.09, .80, 'g'), (.18, .22, 'p'), (.0, .10, '')], 1.42, 1.48, 1.98, 2.14, .24, .38, m, pane(), rubber(), None, .11)
    v.seam([(1.12, .60), (1.14, 1.42)])
    v.seam([(.10, .60), (.10, 1.42)])
    v.side(.16, .30, 1.27, 1.305, chrome(), .024)
    g.slab([(.80, 2.06), (1.06, 1.94), (1.07, 1.965), (.84, 2.10)], .36, W - .36, m)                      # sun visor
    v.text(title, .61, 1.12, .185, CREAM, SLAB, w=.84)
    v.text(sub, .61, .92, .13, '#f0c050', w=.50)
    v.text('EST. 1954', .61, .79, .075, CREAM, w=.32)
    # bonnet, radiator, a spanner for an ornament
    v.bulge, v.ends, v.turn = [(.7, .52), (1.15, .46), (1.45, .52)], (1.0, 2.62, .05, .40), .30
    top = [(1.18, 1.43), (1.90, 1.40), (2.30, 1.33), (2.54, 1.20), (2.62, 1.02)]
    v.side(1.18, 2.62, .62, top, m)
    v.deck(1.18, 2.62, top, m, .13)
    for i in range(7):
        a = 1.42 + i * .085
        v.seam([(a, 1.12), (a + .02, 1.27)], .024, dk, .010)
    v.seam([(1.22, 1.32), (2.40, 1.255)], .022, chrome(), .012)
    g.tube([(2.18, W / 2, 1.46), (2.38, W / 2, 1.50)], .020, chrome(), 6)
    g.ring(2.44, 0, 1.515, .028, .062, W / 2 - .015, W / 2 + .015, chrome(), 12, -140, 140)
    for i in range(6):
        g.box(2.56, 2.65, .62 + i * .15, .67 + i * .15, .72, 1.12, chrome())
    # mudguards: the front one comes from another truck
    _pontoon(v, fx, r, m2, .0, .50, full=.13)
    _pontoon(v, ax, r + .02, m, .0, .55, full=.08)
    tp = flat('#a4a8ac', .35, .5)                                       # gaffer tape holds it
    for a0, z0, a1, z1 in ((1.02, .98, 1.40, 1.06), (1.04, .84, 1.34, .82), (1.10, 1.08, 1.30, .78)):
        g.poly([(a0, .175, z0 - .032), (a1, .02, z1 - .032), (a1, .02, z1 + .032), (a0, .175, z0 + .032)], tp)
    g.box(.02, 1.30, .02, .34, .50, .555, metal('#6a6870', .5, .4, .6))                                   # running board
    for i in range(6):
        g.box(.10 + i * .2, .22 + i * .2, .016, .02, .515, .54, rubber())
    # headlamps on stalks, bumper with a tyre and the bear
    on = emit('#fff0c0', 14, 4.) if lit else flat('#e6ecec', .08, .9)
    for b, q in ((.20, flat('#8a8890', .3) if one else on), (W - .30, on)):
        g.lathe([(0, -.16), (.06, -.15), (.115, -.05), (.125, .0), (.125, .03), (.105, .035)], 2.42, b, 1.06, chrome(), 16, 'x')
        g.lathe([(.108, .03), (.08, .06), (0, .07)], 2.42, b, 1.06, q, 16, 'x')
        g.tube([(2.36, b, .94), (2.36, b + .04, .80)], .024, chrome(), 6)
    if one:
        for t in (-.6, .6):
            g.box(2.44, 2.50, .10, .30, 1.045 + t * .04, 1.075 + t * .04, tp)
    q = [(2.44, .0), (2.74, .0), (2.84, .10), (2.86, .3), (2.86, W * .85), (2.5, W * .85)]
    v.plan(q, .48, .68, metal('#9a9ca4', .35, .5, .5))
    g.lathe([(.12, .02), (.20, 0), (.235, .04), (.235, .12), (.20, .16), (.12, .14)], 2.86, .46, .62, rubber(), 20, 'x')
    _teddy(g, 2.62, .06, .68, 1.12)
    a = 1.02
    g.tube([(a, .26, 1.50), (a + .12, .02, 1.56), (a + .12, .02, 1.92), (a - .06, .30, 1.98)], .012, chrome(), 5)
    g.box(a + .06, a + .18, -.03, .05, 1.60, 1.88, dk)
    # deck, boxes, tail
    pl = metal('#76747c', .45, .5, .6)
    g.box(-2.95, -.08, .06, W - .06, .97, 1.05, m, top=pl)
    g.box(-2.95, -.08, .03, .06, .99, 1.03, chrome())
    for a0, a1 in ((-.98, -.12),):
        g.box(a0, a1, .08, .7, .52, .97, m)
        g.box(a0 + .03, a1 - .03, .068, .08, .55, .93, m)
        g.box((a0 + a1) / 2 - .06, (a0 + a1) / 2 + .06, .045, .07, .86, .89, chrome())
        v.text('24 HOURS', (a0 + a1) / 2, .775, .13, CREAM, w=.60, b=.066)
        v.text('YES, EVEN NOW', (a0 + a1) / 2, .625, .085, '#f0c050', w=.66, b=.066)
    g.box(-2.95, -2.34, .08, .5, .60, .97, m)
    v.text('KETTLE', -2.64, .875, .085, CREAM, w=.34, b=.076)
    v.text('4-4357', -2.64, .725, .12, '#f0c050', w=.44, b=.076)
    g.box(-3.02, -2.95, .0, W, .56, .72, paint('#c8402e', .5, .5, .6))
    _flap(v, ax - .62, .80)
    for b in (.10, W - .3):
        g.box(-3.0, -2.93, b, b + .2, .84, .95, emit('#ff3020', 5, 2.4) if lit else flat('#b3202a', .2, .8))
    # crane: two arms to one head, winch, chain box, spare tyre, broom
    st, tip = paint('#d8a02e', .5, .6, .8, under='#7a4a30'), (-2.72, W / 2, 2.36)
    for b in (.42, W - .42):
        g.tube([(-.34, b, 1.05), (tip[0] + .12, W / 2 + (b - W / 2) * .16, tip[2] - .02)], .055, st, 8)
        g.tube([(-1.30, b, 1.05), (-1.62, W / 2 + (b - W / 2) * .55, 1.80)], .036, st, 7)
        g.box(-.46, -.20, b - .05, b + .05, 1.05, 1.16, st)
    for t in (.32, .62):
        a, z, q = -.34 + (tip[0] + .46) * t, 1.05 + 1.29 * t, (W / 2 - .42) * (1 - .84 * t)
        g.tube([(a, W / 2 - q, z), (a, W / 2 + q, z)], .026, st, 6)
    g.lathe([(.17, 0), (.17, .03), (.09, .04), (.09, .42), (.17, .43), (.17, .46)], -.72, W / 2 - .23, 1.30, metal('#5a5860', .5, .6, .7), 18, 'y')
    for i in range(6):
        g.lathe([(.12, .06 + i * .06), (.135, .09 + i * .06), (.12, .12 + i * .06)], -.72, W / 2 - .23, 1.30, steel(), 16, 'y')
    g.box(-.86, -.58, W / 2 - .28, W / 2 + .28, 1.05, 1.20, dk)
    g.tube([(-.80, W / 2, 1.42), (tip[0] + .02, W / 2, tip[2] + .11)], .013, steel(), 5)
    g.lathe([(.035, 0), (.10, .005), (.085, .03), (.10, .055), (.035, .06)], tip[0], W / 2 - .03, tip[2], steel(), 16, 'y')
    g.lathe([(.17, .02), (.28, 0), (.315, .05), (.315, .15), (.28, .2), (.17, .18)], -1.05, .30, 1.05, rubber(), 22)
    g.lathe([(.17, .02), (.28, 0), (.315, .05), (.315, .15), (.28, .2), (.17, .18)], -1.03, .30, 1.245, rubber(), 22)
    g.tube([(-.16, .24, 1.05), (-.10, .22, 2.18)], .018, wood('#c89a5a'), 6)
    g.slab([(-.17, 1.98), (-.04, 2.0), (.07, 2.30), (-.24, 2.26)], .17, .24, flat('#d8a848', .95))           # broom, bristles up
    for i in range(6):
        g.poly([(-.155 + i * .02, .165, 2.02), (-.145 + i * .02, .165, 2.02), (-.19 + i * .048, .165, 2.27), (-.205 + i * .048, .165, 2.265)], flat('#8a5a24', .95))
    g.box(-.18, -.03, .165, .245, 1.955, 2.0, flat('#b8402e', .6))
    # hook on its cable
    zz = 1.34 if not tow else 1.0
    with v.part('tow hook') as o:
        q, a = v.g, tip[0] - .10
        q.tube([(a, W / 2, tip[2] + .02), (a, W / 2, zz + .30)], .013, steel(), 5)
        q.ball(a, W / 2, zz + .27, .055, st, 8)
        q.tube([(a, W / 2, zz + .24)] + [(a + .075 * math.sin(t), W / 2, zz + .10 - .085 * math.cos(t) * -1) for t in (math.pi * k / 7 for k in range(0, 12))], .026, st, 7)
    if hook and not tow:
        K.sprite(hook, 'sway', *v.scr(tip[0] - .10, W / 2, tip[2] + .02), o, amp=5., speed=.9)
    # beacon
    g.lathe([(.10, 0), (.10, .05), (.07, .06)], .50, W / 2, 2.24, chrome(), 14)
    with v.part('beacon') as o:
        v.g.lathe([(.075, 0), (.085, .04), (.080, .13), (.04, .17), (0, .175)], .50, W / 2, 2.30, emit('#ffa020', 9, 3.2) if beacon else flat('#e08a24', .2, .8), 14)
        if beacon:
            v.lamp(.50, W / 2 - .3, 2.62, power * .5, '#ff9a20', size=.08)
    if beacon:
        x, yy = v.scr(.50, W / 2, 2.38)
        K.flicker(beacon, (x - 40, x + 40, yy - 26, yy + 40), o, 'blink', period=1.1, duty=.5)
        K.glow(x, yy, 30, '#ffa030', .22, flicker='neon')
    # inside, wheels, dirt
    dr = W - .62 if f > 0 else .62
    v.seat(.44, .36, W - .36, 1.06, flat('#7a4a34', .7), .56, False)
    v.helm(.86, dr, 1.44, .21, .6)
    g.box(1.0, 1.2, .3, W - .3, 1.2, 1.44, flat('#2c2832', .8))
    if who:
        v.who(.44, dr, 2.0, .70, who if who != 'any' else None)
    v.wheel(fx, r, .24, .10, 'truck', rim=rim)
    v.wheel(ax, r, .42, .08, 'twin', rim=rim)
    if dirt > .35:
        v.bulge, v.ends, v.turn = [(0, .0)], (-9, 9, .1, .1), 0.
        for a, w in ((-.55, .8), (.62, .9)):
            v.card(veh_mud(R().randrange(6)), a, .66, w, .28, b=.05 if a < 0 else .20, out=.004, name='mud noink')
    if steam:
        K.add_ambient('steam', *v.scr(2.36, W / 2, 1.46), rate=1.)
    if lit:
        v.lamp(2.70, .4, 1.06, power, '#ffe2a0', to=(5.4, .2, -.1), spot=66)
        v.glow(2.6, .2 if not one else W - .4, 1.06, 26, '#ffe6a8', .2)
        v.glow(-3.0, .1, .9, 13, '#ff4a34', .14)
    if tow:
        c, k = CARS[tow], dict(at)
        k.update(tilt=11., pivot=(CARS[tow]['ax'][0], .0))
        nose = c['e'][1]
        car(K, u + f * S * (-3.20 - nose), y, tow, face=face, dirt=.8, **k)
    return v.done()


# ================================================================================================= the bus
def _ceiling(v, a0, a1, z, power, color='#ffe2a4', b=.17, tilt=38):
    """long lamp behind the upper edge of the near side: lights faces and seats, not the street"""
    x, y, zz = v.at((a0 + a1) / 2, 0., z)
    return light('AREA', (x, y + b * v.k, zz), power, color, (a1 - a0) * v.k, (math.radians(tilt), 0, 0), .08 * v.k)


def _strap(g, a, b, z):
    g.box(a - .008, a + .008, b - .012, b + .012, z - .20, z, flat('#4a3a34', .8))
    g.ring(a, 0, z - .25, .035, .052, b - .01, b + .01, flat('#e8e0cc', .4), 12)


def _peopled(v, n, a0, a1, b0, b1, z, k=.84, skip=(), glow=0.):
    """passengers between a0 and a1: most sit (crown at z), some stand; never in front of skip = [(a0, a1)]"""
    r, spots = R(), []
    for _ in range(80):
        a = r.uniform(a0, a1)
        if len(spots) < n and all(abs(a - q) > .44 for q in spots) and not any(p < a < q for p, q in skip):
            spots.append(a)
    for i, a in enumerate(spots):
        st = r.random() < .3
        v.who(a, r.uniform(b0, b1), z + (.30 if st else r.uniform(-.05, .05)), k, back=r.random() < .2, glow=glow)


def bus(K, u, y=219, face=1, route='6', dest='FLOODGATE BRIDGE', doors=None, lit=True, people=7, driver=True, color='#2f6a55', ad='soda', dirt=.4, signal=None, dog=True,
        number='3106', power=240, L=10.2, **at):
    """city bus of the RIVER LINE standing at a stop, lit inside, passengers at the windows, a dog at the last one. Its doors are on the
    side you see when it faces right: doors = 'open', 'shut' or 'none' (driver's side; the default when it faces left). ad = soda, bread,
    bedding, laundry, meat, tv or None; signal = name for an indicator that blinks in the game. 286 units long, 82 high"""
    doors = doors or ('shut' if face >= 0 else 'none')
    r, W, a0, a1 = R(), 2.5, -L / 2, L / 2
    v = Veh('bus', u, y, W, face, **at)
    g, f = v.g, v.f
    m, cr, dk = coat(color, dirt), coat('#e8dcbc', dirt), dark()
    v.bulge = [(.34, .06), (.60, .0), (1.32, .0), (2.24, .04), (2.56, .10), (2.76, .30)]
    v.ends, v.turn = (a0, a1, .30, .42), .24
    fx, rx, r_ = a1 - 2.42, a0 + 2.72, .47
    v.arches = [(fx, r_ + .10, r_ + .01), (rx, r_ + .10, r_ + .01)]
    d1, d2 = (a1 - 1.52, a1 - .56), (a0 + 3.80, a0 + 4.86)
    hd = [(p, q, .44, 2.30) for p, q in (d1, d2)] if doors != 'none' else []
    z0, z1, gap = 1.40, 2.20, .07
    win = []
    spans = [(a0 + .34, d2[0] - .12, 3), (d2[1] + .12, d1[0] - .12, 3)] if hd else [(a0 + .34, a1 - 1.72, 7), (a1 - 1.60, a1 - .56, 1)]
    for p, q, n in spans:
        w = (q - p + gap) / n
        win += [(p + i * w, p + (i + 1) * w - gap, z0, z1) for i in range(n)]
    cor = (a1 - .44, a1 - .05, 1.26, 2.24)                              # windscreen that comes round the corner
    lo = [(a0, .50), (a0 + .2, .36), (a1 - .3, .34), (a1, .46)]
    v.wall(a0, a1, lo, 1.32, m, hd + [cor])
    v.wall(a0, a1, 1.32, 2.76, cr, hd + win + [cor])
    v.side(a0, a1, .5, 2.76, cr, far=True, arches=False)
    v.deck(a0, a1, 2.76, paint('#d8d0b8', .5, .3, .7), .07)
    st = flat('#f0b03a', .4)
    v.wall(a0 + .05, a1 - .04, 1.255, 1.285, st, hd, lift=.004)
    v.wall(a0 + .05, a1 - .04, .50, .53, chrome(), hd, lift=.010)
    v.wall(a0 + .05, a1 - .03, 1.310, 1.335, chrome(), hd, lift=.012)
    v.side(a0 + .1, a1 - .1, 2.535, 2.56, cr, .02)                        # rain gutter
    for p, q, z2, z3 in win:
        v.window(p, q, z2, z3, pane(.07), .09)
        v.seam([(p + .04, z3 - .24), (q - .04, z3 - .24)], .022, chrome(), -.012)
    v.window(*cor, pane(.07), .05)
    # inside
    fl = .80
    g.box(a0 + .1, a1 - .2, .14, W - .1, fl - .05, fl, dk, top=checker('#5a4a48', '#7a6a60', .22))
    g.box(a0 + .1, a1 - .1, W - .16, W - .10, fl, 2.6, roomwall('#d8c89a', '#ffdf9c', 1.5, fl, 2.7) if lit else paint('#d8ceb0', .6, .2, .4))
    n = int((L - 1.) / 1.2)
    for i in range(n):
        x = a0 + .5 + i * (L - 1.) / n
        g.quad(x + .05, x + (L - 1.) / n - .05, 1.42, 2.10, W - .163, roomwall('#5a5a90', '#8a80c0', .9, 1.4, 2.1))
        if i % 2:
            g.quad(x + .1, x + (L - 1.) / n - .1, 2.24, 2.44, W - .164, flat(r.choice(['#c8503a', '#e0b050', '#4f8fa0', '#8a5aa0']), .7))
    sm = flat('#8a3a34', .55)
    x = a0 + .75
    while x < a1 - 2.2:
        if not hd or not d2[0] - .35 < x < d2[1] + .45:
            v.seat(x, .30, .98, fl + .44, sm, .50, False)
            g.tube([(x - .40, .34, fl + .98), (x - .40, .94, fl + .98)], .016, chrome(), 5)
            v.seat(x + .1, W - .95, W - .22, fl + .44, sm, .50, False)
        x += .82
    g.tube([(a0 + .5, .9, 2.42), (a1 - 1.8, .9, 2.42)], .016, chrome(), 6)
    for i in range(9):
        _strap(g, a0 + 1.1 + i * .82, .9, 2.42)
    for p in ((d2[0] - .16, d2[1] + .16, d1[0] - .2) if hd else (a0 + 2.6, a0 + 5.4, a1 - 2.)):
        g.tube([(p, .46, fl), (p, .46, 2.5)], .018, flat('#e8b040', .3), 6)
    dr = W - .62 if f > 0 else .60                                      # driver
    v.seat(a1 - 1.04, dr - .28, dr + .28, fl + .42, sm, .58)
    v.helm(a1 - .56, dr, fl + .78, .25, .80)
    g.box(a1 - .52, a1 - .14, .3, W - .3, fl, 1.30, flat('#3a3640', .8))
    if hd:
        g.box(a1 - .92, a1 - .74, .55, .73, fl, 1.42, silver())           # fare box
    if driver:
        v.who(a1 - 1.02, dr, 2.06, .84, glow=.45 if lit else 0.)
    if people:
        sk = [(d2[0] - .1, d2[1] + .1)] if hd else []
        _peopled(v, people, a0 + (1.5 if dog else .7), a1 - 2.0, .5, 1.5, 2.02, .84, sk, .45 if lit else 0.)
    if dog:
        _dog(g, a0 + .90, .20, 1.17, '#d8984c', '#fbf0dc')
    if lit:
        _ceiling(v, a0 + .6, a1 - .8, 2.50, power)
        g.box(a0 + .6, a1 - 1.6, W - .62, W - .50, 2.52, 2.55, emit('#fff0cc', 5, 2.5))
        v.glow(0, 0, 1.8, 90, '#ffe2a0', .10)
    # doors
    if hd:
        for (p, q) in (d1, d2):
            g.box(p, q, .10, .50, .40, .46, dk, top=checker('#5a5660', '#6a6670', .08))                   # step wells
            g.box(p, q, .50, .56, .46, .62, dk)
            g.box(p, q, .50, 1.0, .60, .64, dk, top=metal('#8a8890', .4, .3, .4))
            g.box(p, q, 1.0, 1.05, .62, fl, dk)
            g.box(p - .03, p, -.004, .10, .42, 2.32, chrome())
            g.box(q, q + .03, -.004, .10, .42, 2.32, chrome())
            v.side(p, q, 2.27, 2.31, rubber(), .006)
            if doors == 'open':
                for a, sg in ((p, 1), (q, -1)):
                    lf = [(a, .04), (a + sg * .05, .04), (a + sg * .11, .46), (a + sg * .06, .46)]
                    v.plan(lf if sg > 0 else lf[::-1], .46, 2.27, m)
                    g.tube([(a + sg * .16, .16, 1.0), (a + sg * .20, .44, 1.0), (a + sg * .20, .44, 1.7)], .016, flat('#e8b040', .3), 6)
            else:
                h = (p + q) / 2
                for x0, x1 in ((p, h - .012), (h + .012, q)):
                    v.wall(x0, x1, .44, 2.28, m, [(x0 + .07, x1 - .07, .74, 2.16)], lift=-.02)
                    v.window(x0 + .07, x1 - .07, .74, 2.16, pane(.07), .07, w=.028)
                g.box(h - .012, h + .012, .015, .06, .46, 2.27, rubber())
        v.text('IN', (d1[0] + d1[1]) / 2, 2.40, .13, '#2a2430', b=.045)
        v.text('OUT', (d2[0] + d2[1]) / 2, 2.40, .13, '#2a2430', b=.045)
    # signs
    s1 = d1[0] - .20 if hd else a1 - 1.75
    v.side(s1 - 2.05, s1, 2.275, 2.515, flat('#16141c', .3), .012)
    q = emit('#ffd890', 5, 3.) if lit else flat('#e8dcb8', .5)
    v.text(route, s1 - (1.86 if f > 0 else .19), 2.395, .20, emit('#ffb040', 5, 3.) if lit else q, SLAB, out=.018)
    v.text(dest, s1 - (.86 if f > 0 else 1.19), 2.395, .145, q, w=min(1.56, .115 * len(dest)), out=.018)
    v.text('RIVER LINE', a0 + (1.9 if hd else L * .36), 2.395, .175, core.shade(color, -.1), RIGHT, w=1.6)
    b0, b1 = (d2[1] + .10, fx - r_ - .16) if hd else (rx + r_ + .2, fx - r_ - .2)
    if ad:
        w = min(b1 - b0 - .1, 3.2)
        x = (b0 + b1) / 2
        v.side(x - w / 2 - .025, x + w / 2 + .025, .60, 1.22, chrome(), .006)
        v.card(veh_ad(ad, round(w, 2), .57, v=ART), x, .91, w, .57, out=.014)
    v.text(number, a1 - .30 if not hd else d1[0] - .24, 1.10, .11, CREAM, w=.26)
    # ends
    amb, red = (emit('#ff9a30', 6, 2.8), emit('#ff2c1c', 6, 2.4)) if lit else (flat('#e08a2a', .2, .7), flat('#b3202a', .2, .8))
    if signal:
        with v.part('bus signal') as o:
            v.side(a1 - .34, a1 - .20, .84, .95, emit('#ff9a30', 9, 3.2), .014)
        x, yy = v.scr(a1 - .27, 0, .9)
        K.flicker(signal, (x - 14, x + 14, yy - 10, yy + 10), o, 'blink', period=.9, duty=.5)
        K.glow(x, yy, 14, '#ffa030', .2, flicker='neon')
    else:
        v.side(a1 - .34, a1 - .20, .84, .95, amb, .014)
    v.side(a1 - .15, a1 - .02, .80, .98, emit('#fff0c0', 14, 4.) if lit else flat('#e6ecec', .08, .9), .012)
    v.side(a0 + .02, a0 + .10, .84, 1.14, red, .012)
    v.side(a0 + .5, a0 + .6, 2.50, 2.53, red, .024)
    v.side(a1 - .6, a1 - .5, 2.50, 2.53, amb, .024)
    for i in range(6):                                                  # engine grille
        v.seam([(a0 + .40, .64 + i * .075), (a0 + 1.55, .64 + i * .075)], .030, dk, .006)
    for a, sg in ((a1, 1), (a0, -1)):
        q = [(a - sg * .50, -.03), (a - sg * .08, -.03), (a + sg * .07, .12), (a + sg * .10, .4), (a + sg * .10, W * .85), (a - sg * .3, W * .85)]
        v.plan(q if sg > 0 else q[::-1], .42, .62, chrome())
    g.tube([(a1 - .10, .14, 2.30), (a1 + .22, .02, 2.36), (a1 + .26, .02, 2.16)], .014, chrome(), 5)
    g.box(a1 + .20, a1 + .32, -.04, .06, 1.80, 2.16, dk)
    g.box(-1.2, .8, .8, W - .8, 2.80, 2.96, paint('#c8c0a8', .5, .3, .7))                                # ventilation on the roof
    v.shade(a0 + .2, a1 - 1.7, .36, .74)
    for a, kind in ((fx, 'truck'), (rx, 'twin')):
        v.wheel(a, r_, .28, .06, kind, rim=paint('#c8c4bc', .5, .3, .6))
    if dirt > .3:
        for a in (fx, rx):
            v.card(veh_mud(r.randrange(6)), a - .95, .54, .9, .34, out=.02, name='mud noink')
    if lit:
        v.lamp(a1 + .12, .3, .90, power * .25, '#ffe2a0', to=(a1 + 2.8, .1, -.1), spot=66)
        v.glow(a1 + .1, 0., .9, 26, '#ffe6a8', .18)
        v.glow(a0, 0., .98, 15, '#ff4a34', .14)
    return v.done()


# ================================================================================================= two wheels, and none of the engine
def _spoked(g, a, b, z, r, w=.10, n=16, rim=None, tyre=True, hub=.12, mat=None):
    """wheel with wire (or, with mat, wooden) spokes, its near face at b"""
    st = rim or chrome()
    if tyre:
        g.lathe([(r * .82, .02), (r * .86, 0), (r * .97, .006), (r, w * .3), (r, w * .7), (r * .97, w - .006), (r * .82, w - .02)], a, b, z, rubber(), 28, 'y')
    g.lathe([(r * .84, .012), (r * .76, .014), (r * .76, w - .014), (r * .84, w - .012)], a, b, z, st, 28, 'y')
    g.lathe([(0, -.03), (r * hub, -.028), (r * hub, w + .02), (0, w + .02)], a, b, z, mat or st, 12, 'y')
    for i in range(n):
        t = i * 2 * math.pi / n
        o = .16 * (1 if i % 2 else -1) if not mat else 0.
        g.rod((a + r * hub * .8 * math.cos(t + o * 2), b + w * .5, z + r * hub * .8 * math.sin(t + o * 2)), (a + r * .78 * math.cos(t), b + w * .5, z + r * .78 * math.sin(t)), .007 if not mat else .020, mat or steel(), 4)


def _guard(g, a, z, r, b0, b1, t0, t1, mat, n=12):
    """mudguard: strip round a wheel from angle t0 to t1 (degrees, 0 = front)"""
    p = [(a + r * math.cos(math.radians(t0 + (t1 - t0) * i / n)), z + r * math.sin(math.radians(t0 + (t1 - t0) * i / n))) for i in range(n + 1)]
    b = (b0 + b1) / 2
    g.sheet(lambda s_, t: (p[round(s_ * n)][0], b0 + (b1 - b0) * t, p[round(s_ * n)][1] + .02 * math.sin(math.pi * t)), n, 3, mat)
    for i in range(n):
        (x0, z0), (x1, z1) = p[i], p[i + 1]
        k = .90
        q = lambda x, zz: (a + (x - a) * k, z + (zz - z) * k)
        g.poly([(x0, b0, z0), (x1, b0, z1), (q(x1, z1)[0], b0, q(x1, z1)[1]), (q(x0, z0)[0], b0, q(x0, z0)[1])], mat)


def motorbike(K, u, y=219, color=None, face=1, lit=False, helmet=True, bags=True, dirt=.3, power=40, **at):
    """heavy motorbike on its stand: chrome, finned twin engine, saddle bags, helmet on the seat; 60 units long"""
    r = R()
    v = Veh('motorbike', u, y, .62, face, **at)
    g, b, m, ch, dk = v.g, .25, coat(color or r.choice(['#b5382e', '#2f62a8', '#d39a2e', '#3a7f5a', '#2a2630']), dirt), chrome(), dark()
    ra, fa, R_ = -.72, .80, .33
    _spoked(g, fa, b - .05, R_, R_, .10)
    _spoked(g, ra, b - .06, R_, R_, .13)
    for p in ([(.42, b, .92), (.06, b, .30), (-.34, b, .30), (ra, b - .08, R_)], [(.42, b, .92), (-.22, b, .72), (-.86, b, .66)], [(-.30, b, .70), (ra, b - .08, R_)], [(-.34, b, .30), (-.24, b, .72)]):
        g.tube(p, .022, dk, 6)
    # engine: two finned cylinders, crankcase, air filter
    g.lathe([(.0, -.02), (.13, -.02), (.16, .02), (.16, .16), (0, .16)], -.12, b - .08, .36, silver(), 18, 'y')
    g.lathe([(.0, -.035), (.055, -.035), (.07, -.02)], -.12, b - .08, .36, ch, 14, 'y')
    g.lathe([(.0, -.02), (.09, -.02), (.11, .02), (.11, .14), (0, .14)], .10, b - .08, .34, silver(), 16, 'y')
    for t in (-.42, .42):
        for i in range(6):
            q = .13 + i * .042
            x, z = -.04 + q * math.sin(t), .38 + q * math.cos(t)
            c, s_ = math.cos(t), math.sin(t)
            p = [(-.085, -.013), (.085, -.013), (.085, .013), (-.085, .013)]
            g.slab([(x + e * c + h * s_, z - e * s_ + h * c) for e, h in p], b - .08, b + .10, metal('#8a8c94', .35, .1, .5))
        x, z = -.04 + .40 * math.sin(t), .38 + .40 * math.cos(t)
        g.ball(x, b, z, .075, ch, 10, rz=.05, ry=.09)
    g.lathe([(0, -.05), (.065, -.05), (.075, -.03), (.075, .02), (0, .02)], -.04, b - .10, .62, ch, 16, 'y')
    # exhaust: two pipes into one long silencer
    for x0 in (-.18, .16):
        g.tube([(x0, b - .08, .62), (x0 + (.10 if x0 > 0 else -.02), b - .13, .50), (x0 + (.08 if x0 > 0 else .02), b - .14, .30), (-.10, b - .14, .24), (-.40, b - .14, .24)], .026, ch, 8)
    g.tube([(-.40, b - .14, .24), (-.52, b - .15, .245), (-.98, b - .15, .275), (-1.08, b - .15, .285)], [.028, .052, .055, .034], ch, 10)
    # tank, seat, guards
    g.ball(.12, b, .84, .30, m, 18, rz=.125, ry=.13)
    g.lathe([(.035, 0), (.035, .02), (0, .025)], .16, b, .955, ch, 10)
    g.poly([(-.06, b - .137, .80), (.32, b - .110, .84), (.33, b - .108, .87), (-.06, b - .135, .845)], flat(CREAM, .4))
    lt = flat('#3a2622', .5, .6)
    g.sheet(lambda s_, t: (-.16 - .66 * s_, b - .12 + .24 * t, .79 - .07 * math.sin(math.pi * min(1., s_ * 1.7)) + .10 * max(0., s_ - .45) * 2 + .03 * math.sin(math.pi * t)), 12, 4, lt)
    g.sheet(lambda s_, t: (-.16 - .66 * s_, b - .12, .68 + .04 * s_ + (.11 - .04 * s_ - .07 * math.sin(math.pi * min(1., s_ * 1.7)) + .10 * max(0., s_ - .45) * 2) * t), 12, 1, lt)
    _guard(g, ra, R_, R_ + .055, b - .11, b + .12, 28, 186, m)
    _guard(g, fa, R_, R_ + .045, b - .09, b + .09, 20, 172, m)
    # fork, bars, lamp, mirror
    g.tube([(.40, b - .07, 1.02), (fa, b - .08, R_)], [.026, .030], ch, 8)
    g.tube([(.40, b + .07, 1.02), (fa, b + .08, R_)], [.026, .030], ch, 8)
    g.tube([(.36, b + .30, 1.10), (.38, b + .1, 1.06), (.38, b - .1, 1.06), (.30, b - .22, 1.16), (.10, b - .23, 1.12)], .015, ch, 6)
    g.tube([(.22, b - .23, 1.142), (.08, b - .23, 1.115)], .024, rubber(), 7)
    g.lathe([(0, -.13), (.05, -.12), (.10, -.03), (.105, .02), (.09, .03)], .60, b, .96, ch, 16, 'x')
    g.lathe([(.09, .025), (.07, .045), (0, .055)], .60, b, .96, emit('#fff0c0', 14, 4.) if lit else flat('#e6ecec', .08, .9), 16, 'x')
    g.tube([(.27, b - .21, 1.15), (.30, b - .24, 1.30)], .008, ch, 4)
    g.ball(.30, b - .24, 1.34, .055, ch, 10, rz=.045, ry=.015)
    g.box(-1.10, -1.04, b - .04, b + .04, .56, .64, emit('#ff3020', 6, 2.4) if lit else flat('#b3202a', .2, .8))
    g.box(-1.12, -1.11, b - .08, b + .08, .44, .55, flat(CREAM))
    g.tube([(-.20, b - .10, .22), (-.34, b - .22, .01)], .016, steel(), 5)
    if bags:
        l2 = flat('#6a3f28', .55, .5)
        g.slab([(-.96, .42), (-.58, .42), (-.55, .70), (-.62, .735), (-.96, .735)], b - .23, b - .10, l2)
        g.slab([(-.985, .60), (-.545, .60), (-.55, .74), (-.62, .765), (-.97, .765)], b - .25, b - .10, flat('#7d4c30', .5, .5))
        for x in (-.87, -.66):
            g.box(x - .015, x + .015, b - .262, b - .25, .50, .66, flat('#2e1c18', .6))
            g.box(x - .022, x + .022, b - .268, b - .26, .545, .59, brass())
    if helmet:
        c = flat(r.choice(['#e8e0d0', '#d8a030', '#c8402e']), .2, .9)
        g.ball(-.52, b - .01, .94, .135, c, 14, rz=.125, ry=.13)
        g.ball(-.45, b - .05, .925, .10, flat('#1a1720', .1, 1.), 10, rz=.055, ry=.10)
        g.lathe([(.137, -.012), (.139, .012)], -.52, b - .01, .87, dk, 14)
    if lit:
        v.lamp(.76, b, .96, power, '#ffe2a0', to=(3.4, .2, -.1), spot=60)
        v.glow(.72, b, .96, 22, '#ffe6a8', .2)
    return v.done()


def scooter(K, u, y=219, color='#5fae9c', face=1, crate="FONG'S", load='noodles', lit=False, dirt=.3, steam=False, power=36, **at):
    """delivery scooter with a wooden crate behind the seat. crate = word on it (None = no crate); load = noodles (paper boxes),
    parcels, cat or None; steam = the noodles are hot"""
    v = Veh('scooter', u, y, .60, face, **at)
    g, b, m, ch, dk = v.g, .27, coat(color, dirt), chrome(), dark()
    cr, ra, fa, R_ = coat(CREAM, dirt), -.56, .64, .225
    for a in (ra, fa):
        g.lathe([(.12, .03), (.14, .0), (R_ * .96, .005), (R_, .035), (R_, .08), (R_ * .96, .11), (.14, .115)], a, b - .06, R_, rubber(), 22, 'y')
        g.lathe([(.145, .01), (.12, .035), (.07, .03), (.06, -.005), (0, -.01)], a, b - .06, R_, silver(), 18, 'y')
    # shell: rear bulge with louvres, floor, leg shield, front guard
    g.sheet(lambda s_, t: (-.98 + 1.02 * s_, b - .20 * math.sin(math.pi * min(1., .10 + .9 * s_)) ** .6 * math.cos((t - .5) * math.pi * .92) ** .5 - 0., .30 + .02 * s_ + (.40 + .10 * math.sin(math.pi * s_)) * t), 16, 8, m)
    g.sheet(lambda s_, t: (-.98 + 1.02 * s_, b - .11 * (1 - t) + .20 * t, .70 + .02 * s_ + .10 * math.sin(math.pi * s_)), 14, 2, m)
    for i in range(5):
        g.box(-.62 + i * .06, -.60 + i * .06, b - .205, b - .10, .46, .60, dk)
    g.tube([(-.86, b - .17, .40), (-.45, b - .215, .39), (-.10, b - .19, .40)], .010, ch, 5)
    g.box(-.10, .40, b - .19, b + .19, .235, .275, cr)
    for o in (-.12, -.04, .04, .12):
        g.box(-.06, .34, b + o - .012, b + o + .012, .275, .286, rubber())
    g.slab([(.34, .235), (.43, .25), (.56, .98), (.50, 1.02), (.46, .98)], b - .21, b + .21, m)
    g.box(.40, .47, b - .222, b - .205, .30, .32, ch)
    g.slab([(.335, .25), (.355, .25), (.475, .98), (.455, .98)], b - .225, b - .21, ch)
    _guard(g, fa, R_, R_ + .06, b - .10, b + .10, 8, 176, m, 10)
    g.tube([(.54, b, .96), (fa, b, R_)], .03, steel(), 7)
    # handlebar, lamp, seat, tail
    g.tube([(.44, b + .30, 1.07), (.50, b + .10, 1.05), (.50, b - .10, 1.05), (.42, b - .26, 1.08)], .019, ch, 6)
    g.tube([(.44, b - .24, 1.078), (.36, b - .30, 1.095)], .026, rubber(), 7)
    g.ball(.54, b, 1.06, .10, m, 12, rz=.085, ry=.09)
    g.lathe([(.075, 0), (.075, .02), (.05, .035), (0, .04)], .60, b, 1.065, emit('#fff0c0', 14, 4.) if lit else flat('#e6ecec', .08, .9), 14, 'x')
    g.lathe([(.082, -.02), (.086, .01)], .60, b, 1.065, ch, 14, 'x')
    g.tube([(.44, b - .24, 1.10), (.42, b - .27, 1.26)], .008, ch, 4)
    g.lathe([(0, -.01), (.06, -.008), (.065, .01), (0, .012)], .41, b - .27, 1.31, ch, 12, 'y')
    st = flat('#4a2e2a', .5, .5)
    g.sheet(lambda s_, t: (-.62 + .66 * s_, b - .14 + .28 * t, .84 + .03 * math.sin(math.pi * t) + .02 * math.cos(s_ * 6)), 10, 4, st)
    g.sheet(lambda s_, t: (-.62 + .66 * s_, b - .14, .77 + (.07 + .02 * math.cos(s_ * 6)) * t), 10, 1, st)
    g.box(-1.02, -.97, b - .05, b + .05, .60, .67, emit('#ff3020', 6, 2.4) if lit else flat('#b3202a', .2, .8))
    g.tube([(-.10, b - .12, .24), (-.18, b - .20, .01)], .014, steel(), 5)
    if crate is not None:
        w = wood('#b8864e', tone=.5)
        g.tube([(-1.10, b - .15, .80), (-.50, b - .15, .80)], .012, ch, 5)
        g.tube([(-.95, b - .15, .80), (-.80, b - .16, .60)], .012, ch, 5)
        x0, x1, z0, z1 = -1.14, -.58, .83, 1.17
        for i in range(3):
            g.box(x0, x1, b - .21, b - .19, z0 + i * .118, z0 + i * .118 + .10, w)
            g.box(x0, x1, b + .19, b + .21, z0 + i * .118, z0 + i * .118 + .10, w)
        for x in (x0, x1 - .02):
            g.box(x, x + .02, b - .19, b + .19, z0, z1, w)
        for x in (x0 + .01, x1 - .05):
            g.box(x, x + .04, b - .225, b - .21, z0, z1, wood('#9a6a3a'))
        g.box(x0, x1, b - .19, b + .19, z0, z0 + .02, w)
        if crate:
            g.box((x0 + x1) / 2 - .20, (x0 + x1) / 2 + .20, b - .222, b - .21, z0 + .09, z0 + .26, flat('#c8302a', .6))
            v.text(crate, (x0 + x1) / 2, z0 + .175, .11, '#ffe6b0', SLAB, w=.36, b=b - .222)
        if load == 'noodles':                                           # paper boxes with wire handles, one pair of chopsticks
            for i in range(4):
                x, q = x0 + .08 + i * .13, .055
                for bb in (b - .10, b + .08):
                    g.prism([(bb - q * .8, z0 + .2), (bb + q * .8, z0 + .2), (bb + q, z1 + .07), (bb - q, z1 + .07)], x - q, x + q, flat('#f4ece0', .8))
                    g.box(x - q * .7, x + q * .7, bb - q - .004, bb - q, z1 - .0, z1 + .04, flat('#c8302a', .7))
                g.ring(x, 0, z1 + .07, .040, .047, b - .105, b - .098, steel(), 10, 0, 180)
            for o in (0, .03):
                g.rod((x0 + .30 + o, b - .16, z1), (x0 + .22 + o * 2, b - .16, z1 + .24), .007, wood('#d8b070'), 4)
            if steam:
                core.K.add_ambient('steam', *v.scr((x0 + x1) / 2, b, z1 + .15), rate=.5)
        elif load == 'cat':
            from .street import cat
            cat(g, (x0 + x1) / 2, b, z0 + .10, '#d88a3a')
        elif load:
            cargo(v, load, x0 + .03, x1 - .03, b - .17, b + .17, z0 + .03, .45)
    if lit:
        v.lamp(.72, b, 1.06, power, '#ffe2a0', to=(3.2, .2, -.1), spot=60)
        v.glow(.66, b, 1.06, 20, '#ffe6a8', .2)
    return v.done()


def handcart(K, u, y=219, load='fruit', face=1, kind='barrow', color=None, title=None, dirt=.5, **at):
    """cart pushed by hand (nose = the end away from the handles). kind: barrow (two big wheels, painted boards, title = word on it),
    flat (warehouse trolley with a push bar), sack (two-wheeled truck, leaning). load as in cargo(): fruit, flowers, fish, soda, parcels,
    post, scrap, coal, home, tv, tyres, lumber or None"""
    r = R()
    v = Veh('handcart', u, y, .86, face, **at)
    g, w2 = v.g, wood('#8a6440')
    m = coat(color or r.choice(['#a8402e', '#3a6f8a', '#4a7f4f', '#c8922e', '#7a4a6a']), dirt)
    tall = {'home': .9, 'soda': .6, 'parcels': .75, 'fruit': .35, 'flowers': .5, 'fish': .36, 'scrap': .6, 'coal': .6, 'post': .5, 'tyres': .58, 'lumber': .4, 'tv': .8}.get(load, .6)
    if kind == 'sack':
        s_, st = math.sin(.30), paint('#c8402e' if not color else color, .5, .5, .6)
        for b in (.14, .52):
            g.tube([(.18, b, .10), (-.22, b, 1.36), (-.36, b, 1.44)], .017, st, 7)
        for t in (.2, .5, .8):
            g.tube([(.18 - .40 * t, .14, .10 + 1.26 * t), (.18 - .40 * t, .52, .10 + 1.26 * t)], .012, st, 5)
        g.box(.16, .52, .10, .56, .075, .10, steel())
        g.lathe([(.05, .0), (.13, .0), (.14, .02), (.14, .07), (.13, .08), (.05, .08)], .06, .06, .14, rubber(), 18, 'y')
        g.lathe([(.06, -.004), (.02, -.01), (0, -.01)], .06, .06, .14, st, 12, 'y')
        if load:
            cargo(v, load, .10 if load != 'parcels' else .17, .62, .12, .54, .11, 1.0)
        return v.done()
    if kind == 'flat':
        g.box(-.78, .78, .06, .80, .24, .30, wood('#a07a4a', tone=.5), front=metal('#6a6870', .5, .5, .6))
        for a in (-.56, .56):
            for b in (.12, .62):
                g.lathe([(0, 0), (.085, 0), (.095, .015), (.095, .05), (0, .05)], a, b, .095, rubber(), 16, 'y')
                g.lathe([(.05, -.006), (0, -.008)], a, b, .095, steel(), 12, 'y')
                g.slab([(a - .05, .24), (a + .05, .24), (a + .015, .08), (a - .015, .08)], b - .012, b - .004, steel())
        g.tube([(-.74, .12, .28), (-.80, .12, .94), (-.80, .74, .94), (-.74, .74, .28)], .020, m, 7)
        g.tube([(-.77, .12, .60), (-.77, .74, .60)], .014, m, 6)
        if title:
            v.text(title, .0, .27, .05, CREAM, b=.06)
        if load:
            cargo(v, load, -.68, .74, .10, .74, .305, tall)
        return v.done()
    a0, a1, z = -.86, .92, .76                                          # barrow
    for b in (.10, .72):
        g.tube([(a1, b, z - .05), (a0, b, z - .05), (a0 - .34, b, z + .05), (a0 - .62, b, z + .14)], [.028, .028, .024, .022], w2, 7)
        g.box(a0 + .08, a0 + .14, b - .025, b + .025, .0, z - .05, w2)
    g.box(a0, a1, .06, .78, z - .02, z + .02, wood('#a07a4a', tone=.5))
    for b, q in ((.045, False), (.78, True)):
        g.box(a0, a1, b, b + .02, z + .02, z + .24, m)
        g.box(a0, a1, b - .006, b + .026, z + .22, z + .25, w2)
    for a in (a0, a1 - .02):
        g.box(a, a + .02, .065, .78, z + .02, z + .24, m)
    if title is None:
        title = {'fruit': "COSTA'S BEST", 'flowers': 'FLOWERS, SORRY', 'fish': 'STILL COLD', 'scrap': 'RAGS, IRON, REGRETS', 'coal': 'COAL', 'post': 'NOT MY MAIL', 'home': 'MOVING UP'}.get(load, '')
    if title:
        v.text(title, (a0 + a1) / 2, z + .12, .13, '#f4e2b8', RIGHT, w=min(1.5, .125 * len(title)), b=.045)
    _spoked(g, .16, -.03, .385, .385, .05, 12, w2, False, .16, w2)
    g.lathe([(.370, .0), (.39, .0), (.39, .05), (.370, .05)], .16, -.03, .385, iron(), 28, 'y')
    _spoked(g, .16, .82, .385, .385, .05, 12, w2, False, .16, w2)
    if load:
        cargo(v, load, a0 + .05, a1 - .05, .09, .76, z + .03, tall)
    return v.done()


# ================================================================================================= rails and rolling stock
GAUGE_W, RAIL = 2.6, .17                                                # common width of the stock; top of the rails above the ground


def track(K, u0, u1, y=219, z=0., wall=0., ballast='#6e665e', sleepers='#5a4638', weeds=6, stop='', d=None):
    """railway track: y = screen line of the near rail, the far one lies behind it (give track and wagons the same y, z and wall).
    ballast = colour of the stones or None; stop = 'l', 'r' or 'lr': buffer stop at that end"""
    r = R()
    v = _rail('track', (u0 + u1) / 2, y, 1, dict(z=z, wall=wall, d=d), 0.)
    g, W, h = v.g, v.W, (u1 - u0) / S / 2
    if ballast:
        g.prism([(-.34, 0), (W + .34, 0), (W + .10, .055), (-.10, .055)], -h, h, gravel(ballast) if ballast else None)
        st = [flat(core.shade(ballast, k), .95) for k in (-.25, .0, .2)]
        for _ in range(int(h * 14)):
            g.ball(r.uniform(-h, h), r.choice([r.uniform(-.30, .1), r.uniform(-.30, W)]), .055, r.uniform(.022, .05), r.choice(st), 5)
    w = wood(sleepers, .9, 1., .7)
    a = -h + .2
    while a < h - .1:
        o = r.uniform(-.03, .03)
        g.box(a - .11 + o, a + .11 + o, -.06 + r.uniform(-.03, .03), W + .06, .02, .085, w)
        for b in (.25, W - .25):
            g.box(a - .06 + o, a + .06 + o, b - .12, b + .12, .085, .098, iron())
            g.ball(a + o + .03, b - .085, .10, .016, steel(), 5)
        a += .62
    ru = metal('#7e4e38', .7, .9, .6)
    for b in (.25, W - .25):
        g.box(-h, h, b - .055, b + .055, .098, .112, ru)
        g.box(-h, h, b - .012, b + .012, .112, .145, ru)
        g.box(-h, h, b - .034, b + .034, .143, RAIL, ru, top=metal('#c4c8d0', .18, .05, .2))
    for _ in range(weeds):
        x, b, m = r.uniform(-h, h), r.choice([-.12, .5, W * .5]), leaf('#5a7a3a', '#8a9a4a')
        for _ in range(9):
            q, t, hh = r.gauss(0, .10), r.uniform(-.09, .09), r.uniform(.10, .28)
            g.poly([(x + q - .011, b, .05), (x + q + .011, b, .05), (x + q + t, b - .02, .05 + hh)], m)
    for sg in ([-1] if 'l' in stop else []) + ([1] if 'r' in stop else []):
        a = sg * (h - .5)
        t, rd = wood('#6a5040'), paint('#c8402e', .5, .6, .8)
        for b in (.18, W - .36):
            g.box(a - .10, a + .10, b, b + .20, .0, 1.20, t)
            q = [(a + sg * .1, 1.0), (a + sg * .1, .8), (a + sg * 1.0, .05), (a + sg * 1.18, .05)]
            g.slab(q if sg < 0 else q[::-1], b + .03, b + .15, t)
        g.box(a - .16 if sg > 0 else a + .02, a - .02 if sg > 0 else a + .16, -.12, W + .12, .92, 1.24, rd)
        for i in range(5):
            g.box(a - sg * .165 - .004, a - sg * .165 + .004, .05 + i * .52, .31 + i * .52, .92, 1.24, flat(CREAM, .6))
        g.lathe([(0, -.05), (.10, -.045), (.12, .0), (.12, .05), (0, .05)], a - sg * .09, -.14, 1.08, flat('#e84a30', .3, .8), 14, 'y')
        g.lathe([(.12, -.055), (.145, -.055), (.145, .05)], a - sg * .09, -.14, 1.08, iron(), 14, 'y')
    return v.done()


def _rail(name, u, y, face, at, lift=RAIL):
    """Veh on the rails: its side stands a hand's width in front of the near rail"""
    at = dict(at)
    z, k = at.get('z', 0.), at.get('k', 1.)
    d = at.pop('d', None)
    d = (D(y, z) if d is None else d) - .22 * k
    return Veh(name, u, y, GAUGE_W, face, d=d, lift=lift * k + at.pop('lift', 0.), **at)


def _axle(v, a, r=.42, z=0., m=None, face=True):
    """railway wheels: tread, flange behind it, dished disc"""
    st, W = m or metal('#6a5a56', .5, .6, .7), v.W
    v.g.lathe([(0, -.025), (r * .20, -.02), (r * .26, .02), (r * .72, .03), (r * .80, .0), (r * .985, .0), (r, .012), (r, .10), (r + .035, .105), (r + .035, .13), (0, .13)], a, .20, r + z, st, 26, 'y')
    v.g.lathe([(r * .86, -.003), (r * .97, -.003)], a, .20, r + z, metal('#c0c4cc', .2, .1, .2), 26, 'y')
    v.g.lathe([(0, 0), (r + .03, 0), (r, .13), (0, .13)], a, W - .33, r + z, st, 18, 'y')
    v.g.tube([(a, .3, r + z), (a, W - .3, r + z)], .05, dark(), 6)


def _bogie(v, a, m=None, r=.42, w=.86):
    """four-wheel truck with side frame, axle boxes and coil springs"""
    g, m = v.g, m or metal('#4c464e', .6, .7, .8, .4)
    for s_ in (-1, 1):
        _axle(v, a + s_ * w, r)
    p = [(-1.12, .36), (-1.0, .30), (-.62, .34), (-.36, .20), (.36, .20), (.62, .34), (1.0, .30), (1.12, .36), (1.12, .50), (1.0, .58), (.52, .58), (.36, .72), (-.36, .72), (-.52, .58), (-1.0, .58), (-1.12, .50)]
    k = w / .86
    g.slab([(a + x * k, z) for x, z in p], .06, .16, m)
    for s_ in (-1, 1):
        g.box(a + s_ * w - .13, a + s_ * w + .13, .02, .10, r - .12, r + .13, m)
        g.box(a + s_ * w - .085, a + s_ * w + .085, .0, .03, r - .08, r + .07, metal('#6a6268', .5, .5, .7))
    g.box(a - .24, a + .24, .050, .064, .28, .62, dark())
    for i in range(3):
        for j in range(5):
            g.lathe([(.05, .0), (.062, .015), (.05, .03)], a - .15 + i * .15, .05, .30 + j * .06, metal('#7a7078', .4, .3, .4), 8)
    g.box(a - .30, a + .30, .2, v.W - .2, .60, .86, dark())


def _coupler(v, a, sg, z=.80):
    """knuckle coupler with its air hose; sg = the way it points"""
    g, b, m = v.g, .62, metal('#5a5258', .5, .6, .8)
    g.box(min(a, a + sg * .26), max(a, a + sg * .26), b - .09, b + .09, z - .09, z + .07, m)
    g.slab([(a + sg * x, zz) for x, zz in ((.22, z - .14), (.42, z - .12), (.44, z + .06), (.36, z + .13), (.22, z + .11))][::sg], b - .13, b + .13, m)
    g.tube([(a - sg * .02, .30, z - .05), (a + sg * .16, .28, z - .18), (a + sg * .24, .30, z - .40), (a + sg * .34, .34, z - .42)], .024, rubber(), 6)


def _frame(v, a0, a1, z0=.92, z1=1.10, m=None, rods=True, brake=True):
    """underframe of a wagon: sills, truss rods, brake gear, corner steps, couplers"""
    g, W, m = v.g, v.W, m or metal('#544c54', .6, .7, .8, .3)
    g.box(a0, a1, .0, .12, z0, z1, m)
    g.box(a0, a1, W - .12, W, z0, z1, m)
    g.box(a0, a1, .12, W - .12, z0 + .06, z1 - .02, dark(), top=metal('#5a5058', .7, .8, .9, .3))
    for sg, a in ((-1, a0), (1, a1)):
        g.box(min(a, a - sg * .10), max(a, a - sg * .10), -.01, W + .01, z0 - .02, z1 + .01, m)
        _coupler(v, a, sg)
        x = a - sg * .42
        g.tube([(x - .15, .02, z0), (x - .15, .0, z0 - .38), (x + .15, .0, z0 - .38), (x + .15, .02, z0)], .016, steel(), 5)
    c = (a0 + a1) / 2
    if rods:
        for b in (.05, .42):
            g.tube([(a0 + 1.9, b, z0), (c - .75, b, z0 - .34), (c + .75, b, z0 - .34), (a1 - 1.9, b, z0)], .017, metal('#7a6a68', .5, .6, .6), 5)
            for x in (-.75, .75):
                g.box(c + x - .035, c + x + .035, b - .03, b + .03, z0 - .36, z0, m)
        g.lathe([(.045, -.10), (.045, .10)], 0, .05, z0 - .34, steel(), 8, 'x') if abs(c) < .01 else None
    if brake:
        g.lathe([(0, -.34), (.13, -.33), (.15, -.28), (.15, .10), (.11, .14), (0, .15)], 0, .52, z0 - .16, m, 14, 'x')
        g.tube([(.15, .52, z0 - .16), (1.2, .52, z0 - .22), (1.5, .6, z0 - .4)], .014, steel(), 5)
        g.box(-1.25, -.80, .36, .62, z0 - .30, z0 - .04, m)


def _rungs(v, a, z0, z1, w=.40, b=-.05, m=None, n=None):
    """ladder on the near side"""
    g, m = v.g, m or steel()
    n = n or max(3, round((z1 - z0) / .30))
    for x in (a - w / 2, a + w / 2):
        g.box(x - .014, x + .014, b, b + .05, z0, z1, m)
    for i in range(n):
        z = z0 + (i + .5) * (z1 - z0) / n
        g.tube([(a - w / 2, b + .01, z), (a + w / 2, b + .01, z)], .012, m, 5)


def _planks(v, a0, a1, z0, z1, b, c, dirt=.5, w=.17, across=False, skip=()):
    """tongue-and-groove boards in three tones of the same paint"""
    g, r = v.g, R()
    ms = [paint(core.shade(c, k), .7, .3 + .5 * dirt, .5 + .5 * dirt, under='#8a7058') for k in (-.07, 0., .06)]
    p, end = (z0, z1) if across else (a0, a1)
    while p < end - .01:
        q = min(p + w, end)
        o = r.uniform(.0, .006)
        if across:
            g.box(a0, a1, b + o, b + .05, p + .004, q - .004, r.choice(ms))
        elif not any(s_ < (p + q) / 2 < e for s_, e in skip):
            g.box(p + .004, q - .004, b + o, b + .05, z0, z1, r.choice(ms))
        p = q


@art2d.cached
def veh_bell(ring='BELLWETHER & WESTERN', c='#efe6d2', bg=None, s=320, v=1):
    """emblem of the railway: a bell in a ring"""
    k = s * 2
    im = Image.new('RGBA', (k, k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if bg:
        d.ellipse((.01 * k, .01 * k, .99 * k, .99 * k), fill=bg)
    d.ellipse((.02 * k, .02 * k, .98 * k, .98 * k), outline=c, width=int(.022 * k))
    d.ellipse((.215 * k, .215 * k, .785 * k, .785 * k), outline=c, width=int(.014 * k))
    f, t = art2d.font(BEB, int(.165 * k)), '  '.join(ring.split(' ')) + '  -  '
    n = len(t)
    for i, ch in enumerate(t):                                          # letters round the ring
        g = Image.new('RGBA', (int(.2 * k), k), (0, 0, 0, 0))
        q = ImageDraw.Draw(g)
        q.text((.1 * k - q.textlength(ch, font=f) / 2, .042 * k), ch, font=f, fill=c)
        lay = Image.new('RGBA', (k, k), (0, 0, 0, 0))
        lay.paste(g, (int(.4 * k), 0))
        im.alpha_composite(lay.rotate(-360 * (i + .5) / n + 150, center=(k / 2, k / 2), resample=Image.BICUBIC))
    d = ImageDraw.Draw(im)
    P = [(.5 + sg * x, y) for sg, pts in ((-1, [(.05, .31), (.10, .36), (.115, .50), (.19, .60)]), (1, [(.19, .60), (.115, .50), (.10, .36), (.05, .31)])) for x, y in pts]
    d.polygon([(x * k, y * k) for x, y in P], fill=c)
    d.rounded_rectangle((.295 * k, .595 * k, .705 * k, .635 * k), .02 * k, fill=c)
    d.ellipse((.455 * k, .62 * k, .545 * k, .70 * k), fill=c)
    d.arc((.455 * k, .255 * k, .545 * k, .345 * k), 0, 360, fill=c, width=int(.018 * k))
    im.putalpha(art2d._rough(im.getchannel('A'), 7, 6, 60, 110))
    return im.resize((s, s), Image.LANCZOS)


@art2d.cached
def veh_chalk(kind='cat', c='#e8e4f0', s=260, v=1):
    """chalk marks railway people and travellers leave on wagons: cat (kind lady lives here), arrow, fish, tally, moon"""
    k = s * 2
    im = Image.new('RGBA', (k, k), (0, 0, 0, 0))
    d, w = ImageDraw.Draw(im), int(k * .022)
    L = lambda *p: d.line([(x * k, y * k) for x, y in p], fill=c, width=w, joint='curve')
    A = lambda x0, y0, x1, y1, a, b: d.arc((x0 * k, y0 * k, x1 * k, y1 * k), a, b, fill=c, width=w)
    if kind == 'cat':
        A(.34, .16, .58, .40, 0, 360)
        L((.37, .20), (.35, .08), (.43, .16)); L((.50, .16), (.56, .08), (.56, .20))
        A(.24, .36, .68, .92, 150, 400)
        L((.24, .78), (.68, .78)); A(.60, .50, .90, .82, 300, 120)
        L((.36, .30), (.24, .27)); L((.56, .30), (.68, .27)); d.ellipse((.41 * k, .25 * k, .43 * k, .27 * k), fill=c); d.ellipse((.49 * k, .25 * k, .51 * k, .27 * k), fill=c)
    elif kind == 'arrow':
        L((.10, .5), (.88, .5)); L((.70, .34), (.88, .5), (.70, .66)); A(.18, .30, .40, .70, 0, 360); L((.52, .36), (.52, .64)); L((.60, .36), (.60, .64))
    elif kind == 'fish':
        L((.18, .5), (.80, .5)); L((.80, .36), (.94, .5), (.80, .64), (.80, .36))
        for i in range(5):
            x, h = .30 + i * .10, .10 + .05 * math.sin(math.pi * i / 4)
            L((x - .03, .5 - h), (x, .5), (x - .03, .5 + h))
        A(.02, .36, .26, .64, 0, 360); d.ellipse((.10 * k, .44 * k, .14 * k, .48 * k), fill=c)
    elif kind == 'tally':
        for j in range(3):
            for i in range(4 if j < 2 else 2):
                x, y = .10 + i * .06 + j * .30, .36
                L((x, y), (x + .01, y + .28))
            if j < 2:
                L((.06 + j * .30, .60), (.34 + j * .30, .40))
    else:
        A(.26, .18, .74, .72, 60, 300); A(.40, .22, .80, .68, 95, 265)
        L((.20, .84), (.80, .84)); L((.20, .92), (.70, .92))
    im.putalpha(art2d._rough(im.getchannel('A'), 3, 2, 70, 190))
    return im.resize((s, s), Image.LANCZOS)


def boxcar(K, u, y=219, color=None, face=1, door='shut', inside='library', road='BELLWETHER|& WESTERN', number=None, tag=None, chalk=True, dirt=.6, L=9.6, lit=True, power=34, **at):
    """goods wagon of planks with a sliding door, emblem, numbers, chalk marks; 270 units long, 108 high, stands on a track().
    door = 'open' shows what is inside: library (somebody lives there with his books), or goods as in cargo(). tag = graffiti word"""
    r = R()
    c = color or r.choice(['#8f4334', '#a8642e', '#4c6a58', '#5a6478', '#7a4a4a'])
    v = _rail('boxcar', u, y, face, at)
    v.L = L
    g, f, W, a0, a1, z0, z1 = v.g, v.f, v.W, -L / 2, L / 2, 1.10, 3.42
    m, ir = paint(c, .65, .5, .8, under='#8a7058'), metal('#564c52', .6, .6, .7, .3)
    for a in (a0 + 1.55, a1 - 1.55):
        _bogie(v, a)
    _frame(v, a0, a1)
    dw = .98                                                            # half the door
    op = door == 'open'
    _planks(v, a0, a1, z0, z1, 0., c, dirt, skip=[(-dw, dw)])
    g.box(a0, a0 + .05, .05, W, z0, z1, m)
    g.box(a1 - .05, a1, .05, W, z0, z1, m)
    g.box(a0, a1, W - .05, W, z0, z1, wood('#8a6a4a') if op else m)
    g.box(a0, a1, .05, W - .05, z0 - .04, z0 + .02, wood('#7a5a40'))
    for a in (a0, -dw - .10, dw, a1 - .10):                              # posts and corner irons
        g.box(a, a + .10, -.03, .02, z0, z1, m if abs(a) < 2 else ir)
    for z in (z0, z1 - .10):
        g.box(a0, a1, -.022, .02, z, z + .10, m)
    for a, b in ((a0 + .12, -dw - .12), (dw + .12, a1 - .12)):           # braces
        s_ = 1 if a < 0 else -1
        p, q = ((a, z0 + .1), (b, z1 - .1)) if s_ < 0 else ((b, z0 + .1), (a, z1 - .1))
        g.rod((p[0], -.004, p[1]), (q[0], -.004, q[1]), .013, ir, 4)
    # roof with its running board, brake wheel
    g.prism([(-.10, z1), (W + .10, z1), (W + .10, z1 + .05), (W / 2, z1 + .26), (-.10, z1 + .05)], a0 - .08, a1 + .08, metal('#5c5660', .6, .8, .9, .3))
    n = int(L / .9)
    for i in range(n + 1):
        a = a0 + i * L / n
        g.prism([(-.105, z1 + .055), (W / 2, z1 + .265), (W / 2, z1 + .30), (-.105, z1 + .09)], a - .025, a + .025, ir)
    g.box(a0 - .10, a1 + .10, W / 2 - .30, W / 2 + .30, z1 + .33, z1 + .37, wood('#9a7a5a', tone=.5))
    for i in range(6):
        a = a0 + .3 + i * (L - .6) / 5
        g.box(a - .03, a + .03, W / 2 - .28, W / 2 + .28, z1 + .24, z1 + .33, ir)
    g.tube([(a0 - .06, .5, z1 - 1.2), (a0 - .06, .5, z1 + .62)], .016, ir, 5)
    g.lathe([(.16, 0), (.18, .01), (.18, .03), (.16, .04)], a0 - .06, .5, z1 + .60, ir, 16)
    for t in range(4):
        g.rod((a0 - .06, .5, z1 + .62), (a0 - .06 + .17 * math.cos(t * 1.57), .5 + .17 * math.sin(t * 1.57), z1 + .62), .008, ir, 4)
    for a in (a0 + .30, a1 - .30):
        _rungs(v, a, z0 + .02, z1 + .05, .40, -.06, ir)
    # sliding door
    o = -2 * dw - .06 if op else r.choice([0, 0, .16]) if door == 'shut' else .5
    g.box(-3 * dw - .1, dw + .1, -.09, -.03, z1 - .20, z1 - .12, ir)
    x0, x1 = -dw + o, dw + o
    _planks(v, x0, x1, z0 + .02, z1 - .16, -.085, core.shade(c, -.10), dirt, .19)
    dm = paint(core.shade(c, -.20), .6, .5, .8, under='#8a7058')
    for a in (x0, x1 - .10):
        g.box(a, a + .10, -.115, -.08, z0 + .02, z1 - .16, dm)
    for z in (z0 + .02, z0 + 1.0, z1 - .27):
        g.box(x0, x1, -.112, -.08, z, z + .11, dm)
    g.rod((x0 + .1, -.10, z0 + .12), (x1 - .1, -.10, z0 + 1.0), .02, dm, 4)
    for a in (x0 + .3, x1 - .3):
        g.box(a - .05, a + .05, -.125, -.085, z1 - .22, z1 - .08, ir)
    g.tube([(x1 - .20, -.12, z0 + .75), (x1 - .20, -.16, z0 + .78), (x1 - .20, -.16, z0 + .95), (x1 - .20, -.12, z0 + .98)], .014, ir, 5)
    if op:
        if inside == 'library':
            _hobo(v, -dw + .05, dw - .05, z0 + .02, power if lit else 0)
        elif inside:
            cargo(v, inside, -dw + .06, dw - .06, .16, W * .6, z0 + .02, 1.7)
            if lit:
                v.lamp(0, .30, z1 - .3, power, '#ffd8a0', size=.12)
    # lettering
    cr, num = '#e8dcc4', number or '%d' % r.randrange(20100, 89900)
    xa, xb = (a0 + .62 - dw - .12) / 2 - .06, (dw + .12 + a1 - .62) / 2 + .06
    if f < 0 and not op:
        xa, xb = xb, xa
    lines = road.split('|')
    for i, t in enumerate(lines):
        v.text(t, xb, z1 - .52 - i * .36, .30 if len(lines) > 1 else .36, cr, SLAB, w=min(2.25, .235 * len(t)), b=0.)
    q = z1 - .62 - len(lines) * .36
    v.text('B&W ' + num, xb, q, .19, cr, w=1.15, b=0.)
    v.text('CAPY 80000   LT WT 44200', xb, q - .25, .085, cr, w=1.35, b=0.)
    v.card(veh_bell(c=cr, v=ART), (x0 + x1) / 2 if op else xa, z1 - 1.02 if not op else z1 - .72, *((1.28, 1.28) if not op else (.86, .86)), b=-.085 if op else 0., out=.014)
    if not op:
        if tag:
            v.card(art2d.graffiti(tag, seed=len(tag)), xa, z0 + .62, 2.1, .95, b=0., out=.018)
    if chalk:
        v.card(veh_chalk(r.choice(['cat', 'fish', 'moon'])), xb - .75, z0 + .42, .46, .46, b=0., out=.016)
        v.text(r.choice(['MILO WAS HERE. TWICE.', 'GOING HOME', 'SEE YOU IN SPRING', 'DOG BITES. LADY KIND.']), xb + .30, z0 + .40, .13, '#f0ecf6', 'RockSalt-Regular.ttf', w=1.45, b=0., out=.016)
        v.card(veh_chalk(r.choice(['arrow', 'tally'])), (x0 + x1) / 2 + .1, z0 + .58, .55, .55, b=-.085, out=.012)
    for a in (a0 + 1.0, a1 - 1.6, dw + .5):
        v.card(art2d.stain(r.randrange(4)), a, z1 - .62, .34, 1.0, b=0., out=.010, name='stain noink')
    return v.done()


def _hobo(v, a0, a1, z, power=34):
    """home of a travelling reader: armchair, lamp, shelves made of fruit boxes, washing, his house rules"""
    g, r, W = v.g, R(), v.W
    x = a0 + .02
    for k in range(4):                                                  # shelves
        w = .74
        g.box(x, x + w, .55, .95, z + k * .40, z + .03 + k * .40, wood('#b8864e', tone=.6))
        for a in (x, x + w - .025):
            g.box(a, a + .025, .55, .95, z + k * .40, z + .40 + k * .40, wood('#a87a46'))
        a = x + .04
        while a < x + w - .09:
            t, hh = r.uniform(.025, .055), r.uniform(.22, .33)
            if r.random() < .10:
                a += .07
                continue
            g.box(a, a + t, .60, .84, z + .03 + k * .40, z + .03 + k * .40 + hh, flat(r.choice(['#b8402e', '#3f6a8a', '#d8a848', '#4a7a50', '#7a4a7a', '#e8dcc0', '#2f4a5a', '#c8702e']), .7))
            a += t + .003
    c = cloth('#8a5a3a', '#a8744a', .06)                                 # armchair
    x = a0 + .92
    g.box(x, x + .72, .42, .95, z + .08, z + .42, c)
    for o in (0, .58):
        g.box(x + o, x + o + .14, .38, .95, z + .08, z + .62, c)
    g.box(x, x + .72, .80, .98, z + .3, z + 1.02, c)
    g.box(x + .20, x + .40, .46, .60, z + .42, z + .45, flat('#c8402e', .7))
    g.quad(x + .23, x + .37, z + .452, z + .455, .47, flat('#f4ecd8'))
    g.lathe([(.10, 0), (.10, .015), (.012, .03), (.012, 1.36)], a1 - .16, .62, z, brass(), 12)              # lamp
    g.lathe([(.17, 1.26), (.09, 1.50)], a1 - .16, .62, z, emit('#ffcf80', 3, 2.) if power else cloth('#d8b070'), 14)
    g.tube([(a0, .40, z + 1.98), (a1, .40, z + 1.90)], .008, flat('#d8c8a0'), 4)
    from .arch import garment
    for o, k, q in ((.98, 'sock', '#c8402e'), (1.12, 'sock', '#c8402e'), (1.40, 'shirt', '#c8d4dc')):
        garment(g, a0 + o, .40, z + 1.955 - o * .03, k, q)
    g.box(a0 + .98, a0 + 1.52, .36, .38, z - .02, z + .30, wood('#c8a068'))
    v.text('BORROW ONE', a0 + 1.25, z + .21, .085, '#3a2430', 'PermanentMarker-Regular.ttf', w=.46, b=.36)
    v.text('BRING TWO', a0 + 1.25, z + .08, .085, '#a8302a', 'PermanentMarker-Regular.ttf', w=.44, b=.36)
    if power:
        v.lamp(a1 - .30, .34, z + 1.32, power, '#ffc878', size=.08)
        v.glow(a1 - .16, .6, z + 1.35, 26, '#ffc878', .16)


def flatcar(K, u, y=219, load='steel', face=1, color='#5a5a68', road='BELLWETHER & WESTERN', dirt=.6, L=9.4, **at):
    """flat wagon with stakes: load = steel (beams), coils, pipes, lumber, crates, slab (a machine under canvas), container, scrap, or None"""
    v = _rail('flatcar', u, y, face, at)
    v.L = L
    g, W, a0, a1, m = v.g, v.W, -L / 2, L / 2, paint(color, .65, .6, .9, under='#8a5a40')
    for a in (a0 + 1.5, a1 - 1.5):
        _bogie(v, a)
    _frame(v, a0, a1, .90, 1.0, rods=False)
    g.slab([(a0, 1.18), (a0, .98), (a0 + 1.9, .92), (a0 + 2.5, .72), (a1 - 2.5, .72), (a1 - 1.9, .92), (a1, .98), (a1, 1.18)], -.02, .06, m)
    g.box(a0, a1, .0, W, 1.12, 1.20, wood('#8a6a4c', tone=.6), front=m)
    n = 9
    for i in range(n):
        a = a0 + .4 + i * (L - .8) / (n - 1)
        g.box(a - .06, a + .06, -.06, .0, 1.0, 1.18, m)
        if load in ('pipes', 'lumber') and i % 2 == 0:
            g.box(a - .035, a + .035, -.045, .015, 1.1, 2.05, wood('#a07a4a'))
    v.text(road, 0, .86, .16, CREAM, w=min(3.6, .17 * len(road)), b=-.02)
    if load == 'container':
        c = R().choice(['#b8482e', '#2f6a8a', '#4a7a4a', '#c8882e', '#7a4a6a'])
        _container(v, a0 + .9, a1 - .9, 1.21, 3.5, c, R().choice(['CORMORANT', 'TIDEWATER', 'BLUE ANCHOR', 'HALCYON']), 'BELLWETHER - EVERYWHERE', dirt)
    elif load == 'scrap':
        cargo(v, 'scrap', a0 + .6, a1 - .6, .1, W - .2, 1.2, 1.2)
    elif load:
        _freight(v, load, a0 + .5, a1 - .5, .12, W - .25, 1.21)
    return v.done()


def tankcar(K, u, y=219, title='MOLASSES', sub='DO NOT HURRY', face=1, color='#2f2b36', band='#d8a03a', dirt=.5, L=9.0, leak=False, name=None, **at):
    """tank wagon with dome, ladder and hand rails. title / sub = what is in it (MILK, WATER, VINEGAR ..). leak: it drips in the game"""
    v = _rail('tankcar', u, y, face, at)
    v.L = L
    g, r, W, a0, a1 = v.g, R(), v.W, -L / 2, L / 2
    m, cr, ir = paint(color, .35, .35 + .3 * dirt, .5 + .4 * dirt, under='#7a4a36', coat=.3), '#f0e4c8', metal('#4c464e', .6, .6, .7, .3)
    for a in (a0 + 1.5, a1 - 1.5):
        _bogie(v, a)
    _frame(v, a0, a1, .92, 1.06, rods=False)
    R_, zc, b = 1.02, 2.22, W / 2
    g.lathe([(0, a0 + .28), (R_ * .55, a0 + .32), (R_ * .88, a0 + .46), (R_, a0 + .74), (R_, a1 - .74), (R_ * .88, a1 - .46), (R_ * .55, a1 - .32), (0, a1 - .28)], 0, b, zc, m, 40, 'x')
    for a in (a0 + .76, -1.10, 1.10, a1 - .76):
        g.lathe([(R_ + .004, a - .05), (R_ + .016, a - .045), (R_ + .016, a + .045), (R_ + .004, a + .05)], 0, b, zc, ir if abs(a) < 2 else paint(band, .4, .4, .5), 40, 'x')
    for a in (a0 + 1.5, a1 - 1.5):                                       # saddles
        g.prism([(b - .95, 1.06), (b + .95, 1.06), (b + .95, 1.70), (b - .95, 1.70)], a - .16, a + .16, ir)
    v.g.lathe([(.46, 0), (.46, .40), (.40, .50), (.26, .55), (0, .57)], 0, b, zc + R_ - .08, m, 24)
    v.g.lathe([(.48, .06), (.49, .09), (.49, .12), (.48, .15)], 0, b, zc + R_ - .08, paint(band, .4, .4, .5), 24)
    g.lathe([(.12, 0), (.12, .07), (.05, .10), (.05, .16), (0, .16)], .12, b, zc + R_ + .48, brass(), 12)
    g.box(-.95, .95, .02, .34, 2.52, 2.56, galv())                      # walkway below the dome with rails
    for a in (-.93, -.31, .31, .93):
        g.tube([(a, .04, 2.56), (a, .04, 3.34)], .014, paint('#e0b040', .5, .4, .5), 5)
        g.box(a - .02, a + .02, .04, .55, 2.36, 2.52, ir)
    for z in (2.96, 3.34):
        g.tube([(-.93, .04, z), (.93, .04, z)], .016, paint('#e0b040', .5, .4, .5), 5)
    _rungs(v, -.66, 1.04, 2.54, .42, -.02, ir)
    g.tube([(a0 + .3, -.02, 1.46), (-.95, -.02, 1.46)], .015, steel(), 5)
    g.tube([(a1 - .3, -.02, 1.46), (-.37, -.02, 1.46)], .015, steel(), 5)
    for a in (a0 + .5, a0 + 1.9, .2, a1 - 1.9, a1 - .5):
        g.box(a - .012, a + .012, -.03, .18, 1.38, 1.48, ir)
    k = b - R_
    x = 2.36 * v.f
    v.text(title, x, 2.36, .46, cr, 'Rye-Regular.ttf', w=min(2.4, .40 * len(title)), b=k - .004)
    v.text(sub, x, 1.93, .185, band, w=min(2.3, .165 * len(sub)), b=k - .002)
    v.text('BWTX %d' % r.randrange(100, 999), -x, 2.40, .21, cr, w=1.2, b=k - .002)
    v.text('CAPY 8000 GAL', -x, 2.12, .12, cr, w=1.2, b=k)
    g.tube([(0, b, 1.25), (0, .55, 1.0), (0, .50, .55)], .05, ir, 8)
    g.lathe([(.09, 0), (.09, .03)], 0, .42, .72, paint('#c8402e', .4, .3, .5), 12, 'y')
    if name == 'cat' or r.random() < .35:                                # warm tank: somebody noticed
        from .street import cat
        cat(g, 2.35, b - .15, zc + R_ - .03, '#d88a3a')
    for a in (-1.9, .55, 2.9):
        v.card(art2d.stain(r.randrange(4)), a, 1.86, .42, 1.1, b=k + .03, out=.03, name='stain noink')
    if leak:
        core.K.add_ambient('drip', *v.scr(0, .50, .52), rate=.4)
    return v.done()


def gondola(K, u, y=219, load='scrap', face=1, color='#7d4436', number=None, dirt=.8, L=8.8, h=1.05, **at):
    """open wagon with ribbed iron sides, heaped with scrap (a bathtub, somebody's fridge), coal or None"""
    v = _rail('gondola', u, y, face, at)
    v.L = L
    g, r, W, a0, a1 = v.g, R(), v.W, -L / 2, L / 2
    m, z0, z1 = paint(color, .65, .7, 1., under='#8a5a40'), 1.08, 1.08 + h
    for a in (a0 + 1.45, a1 - 1.45):
        _bogie(v, a)
    _frame(v, a0, a1, .90, 1.08)
    g.box(a0, a1, .0, .05, z0, z1, m)
    g.box(a0, a1, W - .05, W, z0, z1, m, front=metal('#5a4038', .8, .9, .9))
    for a in (a0, a1 - .05):
        g.box(a, a + .05, .05, W - .05, z0, z1, m)
    g.box(a0 + .05, a1 - .05, .05, W - .05, z0, z0 + .04, dark())
    for b in (-.05, W - .08):
        g.box(a0 - .02, a1 + .02, b, b + .13, z1 - .06, z1 + .03, m)
    n = 9
    for i in range(n + 1):
        a = a0 + .06 + i * (L - .12) / n
        g.prism([(-.085, z0), (.0, z0), (.0, z1 - .06), (-.05, z1 - .06)], a - .055, a + .055, m)
    _rungs(v, a0 + .55, .72, z1 - .06, .38, -.10, steel(), 5)
    _rungs(v, a1 - .55, .72, z1 - .06, .38, -.10, steel(), 5)
    w = (L - .12) / n
    v.text('B&W', a0 + .06 + w * (1.5 if v.f > 0 else 7.5), z0 + h * .56, .34, CREAM, SLAB, w=w * .78, b=0.)
    num = number or '%d' % r.randrange(3100, 9900)
    v.text(num, a0 + .06 + w * (2.5 if v.f > 0 else 6.5), z0 + h * .56, .32, CREAM, w=w * .74, b=0.)
    v.text('RETURN TO', a0 + .06 + w * (6.5 if v.f > 0 else 2.5), z0 + h * .64, .13, CREAM, STEN, w=w * .80, b=0.)
    v.text('IRONWORKS', a0 + .06 + w * (6.5 if v.f > 0 else 2.5), z0 + h * .46, .13, CREAM, STEN, w=w * .80, b=0.)
    v.card(veh_chalk('fish'), a0 + .06 + w * 4.5, z0 + h * .45, .5, .5, b=0., out=.012)
    for i in (0, 3, 5, 8):
        v.card(art2d.stain(r.randrange(4)), a0 + .06 + w * (i + .5), z1 - .40, .3, .7, b=0., out=.008, name='stain noink')
    if load:
        cargo(v, load, a0 + .15, a1 - .15, .10, W - .12, z1 - .22, {'coal': .75, 'scrap': 1.25}.get(load, .9))
    return v.done()


def shunter(K, u, y=219, color='#e0782a', face=1, number='7', name_='LITTLE OTTO', road='BELLWETHER IRONWORKS', lit=False, who='any', running=False, dirt=.6, bell='shunter bell', power=60, **at):
    """small diesel shunting engine with side rods: hazard stripes, brass bell, horn, driver in the cab. running = smoke and a trembling
    exhaust flap in the game; lit = head lamp and cab light. 212 units long, 98 high"""
    v = _rail('shunter', u, y, face, at)
    v.L = 7.1
    g, f, W, r = v.g, v.f, v.W, R()
    m, ye, dk, ir = coat(color, dirt), paint('#e8b83a', .5, .3, .5), dark(), metal('#4c464e', .6, .6, .7, .3)
    a0, a1, zf = -3.45, 3.45, 1.16
    # wheels, rods, frame
    for a in (-1.62, 0, 1.62):
        _axle(v, a, .52, 0., metal('#7a3a30', .5, .5, .6))
        for k in range(5):
            t = k * 1.2566 + .3
            g.rod((a + .10 * math.cos(t), .19, .52 + .10 * math.sin(t)), (a + .40 * math.cos(t), .19, .52 + .40 * math.sin(t)), .030, metal('#8a4236', .5, .4, .5), 5)
        t = -.7
        g.ball(a + .22 * math.cos(t), .08, .52 + .22 * math.sin(t), .055, steel(), 8)
    x, z = .22 * math.cos(-.7), .52 + .22 * math.sin(-.7)
    g.box(-1.62 + x - .08, 1.62 + x + .08, .055, .10, z - .055, z + .055, metal('#aab0ba', .25, .1, .3))
    g.box(a0 + .1, a1 - .1, .34, W - .34, .62, zf - .08, dk)
    g.box(a0 + .1, a1 - .1, .16, .30, .82, zf - .08, ir)
    for a in (-2.5, -.80, .80, 2.5):                                    # sand pipes, brake hangers, steps
        g.box(a - .05, a + .05, .12, .22, .22, .84, ir)
    g.box(a0, a1, .0, W, zf - .08, zf, ir, top=metal('#7a7880', .5, .5, .6))
    # hazard stripes along the edge of the footplate and on the beams
    for a, b in ((a0, a0 + 1.0), (a1 - 1.0, a1)):
        g.box(a, b, -.012, .0, zf - .22, zf + .02, ye)
        for i in range(4):
            x = a + i * .27
            g.slab([(x + .02, zf - .22), (x + .14, zf - .22), (x + .25, zf + .02), (x + .13, zf + .02)], -.016, -.012, dk)
    for sg, a in ((-1, a0), (1, a1)):
        g.box(min(a, a + sg * .10), max(a, a + sg * .10), -.02, W + .02, .62, zf + .04, ye)
        g.box(min(a + sg * .02, a + sg * .102), max(a + sg * .02, a + sg * .102), -.026, -.02, .74, .92, dk)
        _coupler(v, a + sg * .10, sg, .82)
        x = a - sg * .30
        for z in (.34, .62, .90):
            g.box(x - .20, x + .20, -.03, .22, z, z + .035, galv())
        for q in (-.20, .20):
            g.box(x + q - .012, x + q + .012, -.03, -.01, .34, zf - .06, steel())
        g.tube([(a + sg * .02, .05, zf), (a + sg * .02, .05, zf + .92), (a - sg * .24, .05, zf + .92)], .016, ye, 6)
    # bonnet with doors, louvres, grille
    b, h0, h1 = .44, -.72, 3.05
    v.bulge, v.ends, v.turn = [(zf, b), (2.10, b), (2.30, b + .05), (2.42, b + .22)], (h0 - 1, h1, .1, .30), .22
    v.side(h0, h1, zf, 2.42, m)
    v.deck(h0, h1, 2.42, m, .10)
    for i in range(5):
        x = -.55 + i * .62
        v.seam([(x, zf + .10), (x, 2.12)], .018)
        v.seam([(x, 2.12), (x + .56, 2.12)], .014)
        v.side(x + .44, x + .52, 1.68, 1.72, chrome(), .022)
        for k in range(5 if i not in (1,) else 0):
            v.seam([(x + .10, 1.25 + k * .062), (x + .38, 1.25 + k * .062)], .030, dk, .006)
        for zz in (1.32, 1.96):
            v.side(x - .02, x + .03, zz, zz + .08, ir, .016)
    v.side(-.55, 3.02, 2.17, 2.215, flat(CREAM, .5), .008)
    v.side(-.55, 3.02, 1.20, 1.245, flat(CREAM, .5), .008)
    v.text(name_, 1.22, 1.80, .22, CREAM, SLAB, w=min(2.2, .20 * len(name_)))
    for i in range(7):
        g.box(h1 - .01, h1 + .03, .70, W - .70, zf + .16 + i * .15, zf + .22 + i * .15, silver())
    g.lathe([(.10, -.12), (.14, -.04), (.14, .06), (.11, .07)], h1 - .10, W / 2 - .3, 2.62, ir, 16, 'x')
    g.lathe([(.115, .055), (.08, .075), (0, .08)], h1 - .10, W / 2 - .3, 2.62, emit('#fff0c0', 14, 4.) if lit else flat('#e6ecec', .08, .9), 16, 'x')
    g.lathe([(.10, 0), (.10, .50), (.13, .52), (.13, .60), (.09, .62), (0, .62)], 1.72, W / 2 - .2, 2.48, ir, 16)
    with v.part('exhaust flap') as o:
        v.g.slab([(-.13 + 1.72, 3.115), (.13 + 1.72, 3.115), (.13 + 1.72, 3.14), (-.13 + 1.72, 3.14)], W / 2 - .33, W / 2 - .07, dk)
    g.lathe([(.16, 0), (.16, .10), (.12, .14), (0, .15)], .62, W / 2 - .2, 2.50, m, 14)                          # sand box lid
    for q in (-.18, .18):                                               # brass bell in its yoke
        g.tube([(-.16 + q, W / 2 - .5, 2.50), (-.16 + q, W / 2 - .5, 2.86)], .018, ir, 5)
    g.tube([(-.36, W / 2 - .5, 2.86), (.04, W / 2 - .5, 2.86)], .02, ir, 5)
    with v.part('bell') as o:
        q = v.g
        q.lathe([(0, .30), (.05, .29), (.075, .20), (.085, .08), (.13, .0), (.12, .0), (0, .03)], -.16, W / 2 - .5, 2.55, brass(), 18)
        q.ball(-.16, W / 2 - .5, 2.54, .03, dk, 7)
    if bell:
        core.K.sprite(bell, 'sway', *v.scr(-.16, W / 2 - .5, 2.86), o, amp=7., speed=1.6)
    # cab
    c0, c1, bb = -3.0, -.72, .10
    v.bulge, v.ends, v.turn = [(zf, bb), (3.1, bb)], (-9, 9, .1, .1), 0.
    win, dr = (c0 + .86, c1 - .16, 2.02, 2.86), (c0 + .10, c0 + .72, zf + .04, 2.92)
    v.wall(c0, c1, zf, 3.06, m, [win, (c0 + .20, c0 + .62, 2.06, 2.78)])
    v.window(*win, pane(.08), .08)
    v.window(c0 + .20, c0 + .62, 2.06, 2.78, pane(.08), .08)
    v.seam([(c0 + .08, zf + .04), (c0 + .08, 2.92), (c0 + .74, 2.92), (c0 + .74, zf + .04)], .018)
    v.seam([((win[0] + win[1]) / 2, 2.06), ((win[0] + win[1]) / 2, 2.82)], .03, rubber(), -.01)
    v.side(c0 + .62, c0 + .70, 1.84, 1.88, chrome(), .03)
    g.box(c0, c0 + .04, bb, W - bb, zf, 3.06, m)
    g.box(c1 - .04, c1, bb, W - bb, zf, 2.42, m)
    g.box(c0 + .04, c1, W - bb - .05, W - bb, zf, 3.06, roomwall('#c8b48a', '#ffd890', 1.2, zf, 3.0) if lit else paint('#b8a888', .6, .3, .5))
    g.quad(c0 + .9, c1 - .2, 2.1, 2.8, W - bb - .055, roomwall('#5a5a90', '#8a80c0', .8, 2., 2.8))
    g.prism([(-.06, 3.06), (W + .06, 3.06), (W + .06, 3.12), (W * .72, 3.27), (W * .28, 3.27), (-.06, 3.12)], c0 - .16, c1 + .16, m)
    g.tube([(c0 + .74, .02, zf + .02), (c0 + .74, -.02, zf + .1), (c0 + .74, -.02, 2.5)], .014, ye, 5)
    g.tube([(c0 + .08, .02, zf + .02), (c0 + .08, -.02, zf + .1), (c0 + .08, -.02, 2.5)], .014, ye, 5)
    for i, q in enumerate((.7, 1.0)):                                   # horns
        g.lathe([(.02, 0), (.03, .30), (.085, .42)], -1.6 + i * .12, q, 3.36, brass(), 12, 'x')
        g.box(-1.5 + i * .12, -1.44 + i * .12, q - .02, q + .02, 3.24, 3.34, ir)
    v.text(number, -1.32, 1.62, .46, CREAM, SLAB)
    if who:
        v.who(-1.5, W * .5, 2.86, .80, who if who != 'any' else None, glow=.4 if lit else 0.)
    g.box(-1.2, -.9, .5, W - .5, zf, 2.10, flat('#4a4650', .7))
    # rails, tank, small things of the driver
    for x in (-.30, .82, 1.94, 3.02):
        g.tube([(x, .05, zf), (x, .05, zf + .98)], .015, ye, 5)
    for z in (zf + .46, zf + .98):
        g.tube([(-.68, .05, z), (3.38, .05, z)], .015, ye, 5)
    g.tube([(2.45, .05, zf + .06), (2.45, .05, zf + .28)], .10, paint('#c8402e', .4, .2, .3), 10)                 # fire bucket on the rail
    g.lathe([(.055, 0), (.065, .10), (.055, .10)], -.52, .16, zf, flat('#e8e4d8', .3), 10)                       # tea mug
    for i, a in enumerate((-2.0, .4, 2.3)):
        v.card(art2d.stain(r.randrange(4)), a, 1.78 if i else 1.5, .34, .9, b=b if i else bb, out=.012, name='stain noink')
    if running:
        core.K.add_ambient('smoke', *v.scr(1.72, W / 2 - .2, 3.2), rate=.9)
    if lit:
        v.lamp(h1 + .10, W / 2 - .3, 2.62, power, '#ffe2a0', to=(h1 + 4., .2, .2), spot=60)
        v.lamp(-1.7, W * .5, 2.96, power * .7, '#ffd890', size=.1)
        v.glow(h1, W / 2 - .3, 2.62, 30, '#ffe6a8', .2)
    return v.done()


def el_car(K, u, y=219, face=1, lit=True, color='#7e2f3c', road='BELLWETHER ELEVATED', number='408', dest='HARBOR LOOP', people=9, doors='shut', dirt=.4, L=14.6, power=300, **at):
    """car of the elevated railway from the side: lit windows, people sitting and standing in it, sliding doors (doors = 'open' at a
    platform). 409 units long, 106 high on its track(); k = .5 for one passing in the distance"""
    v = _rail('el car', u, y, face, at)
    v.L = L
    g, r, f, W, a0, a1 = v.g, R(), v.f, v.W, -L / 2, L / 2
    m, cr, ir = coat(color, dirt), coat('#e6d8b4', dirt), metal('#4c464e', .6, .6, .7, .3)
    v.bulge, v.ends, v.turn = [(1.0, .02), (1.95, .0), (2.95, .02), (3.20, .10), (3.34, .28)], (a0, a1, .16, .16), .10
    for a in (a0 + 2.3, a1 - 2.3):
        _bogie(v, a, r=.40, w=.92)
    g.box(a0 + .1, a1 - .1, .10, W - .1, .86, 1.02, ir)
    for a, w in ((-2.2, 1.1), (-.7, .7), (.5, 1.3), (2.3, .7)):          # boxes under the floor
        g.box(a - w / 2, a + w / 2, .12, 1.0, .42, .90, metal(r.choice(['#5c5660', '#6a6068', '#50505c']), .6, .6, .8))
        g.box(a - w / 2 + .06, a + w / 2 - .06, .112, .12, .50, .82, ir)
    for sg, a in ((-1, a0), (1, a1)):
        _coupler(v, a, sg, .86)
        g.tube([(a - sg * .5, .02, .9), (a - sg * .5, .0, .52), (a - sg * .2, .0, .52), (a - sg * .2, .02, .9)], .016, steel(), 5)
    n = 3
    dc = [a0 + L * (i + .5) / n for i in range(n)]
    hw = .60
    ho = [(d - hw, d + hw, 1.14, 3.0) for d in dc]
    edges = [a0 + .30] + [x for d in dc for x in (d - hw - .14, d + hw + .14)] + [a1 - .30]
    win = []
    for p, q in zip(edges[::2], edges[1::2]):
        k = max(1, round((q - p) / .98))
        w = (q - p + .10) / k
        win += [(p + i * w, p + (i + 1) * w - .10, 2.02, 2.84) for i in range(k)]
    v.wall(a0, a1, 1.0, 1.90, m, ho)
    v.wall(a0, a1, 1.90, 2.95, cr, ho + win)
    v.wall(a0, a1, 2.95, 3.20, m, ho)
    v.side(a0, a1, 3.20, 3.34, m)
    v.side(a0, a1, 1.0, 3.34, m, far=True, arches=False)
    v.deck(a0 - .04, a1 + .04, 3.34, metal('#6a6470', .6, .6, .8), .16)
    v.wall(a0 + .02, a1 - .02, 1.885, 1.925, flat('#e8a83a', .4), ho, lift=.008)
    v.wall(a0 + .02, a1 - .02, 2.935, 2.965, flat('#e8a83a', .4), ho, lift=.008)
    for i in range(int(L / .20)):                                       # rows of rivets
        a = a0 + .1 + i * .20
        if not any(p - .05 < a < q + .05 for p, q, *_ in ho):
            for z in (1.05, 1.83):
                g.box(a - .012, a + .012, v.b(a, z) - .012, v.b(a, z), z - .012, z + .012, m)
    for p, q, z0, z1 in win:
        v.window(p, q, z0, z1, pane(.06), .07, w=.030)
        v.seam([(p + .03, z1 - .22), (q - .03, z1 - .22)], .020, dark(), -.012)
    # inside
    fl = 1.10
    g.box(a0 + .1, a1 - .1, .10, W - .08, fl - .06, fl, dark(), top=checker('#5a4a48', '#7a6a60', .24))
    g.box(a0 + .1, a1 - .1, W - .14, W - .08, fl, 3.2, roomwall('#cfc49a', '#ffe0a0', 1.4, fl, 3.2) if lit else paint('#c8bc98', .6, .3, .5))
    k = int(L / 1.25)
    for i in range(k):
        x = a0 + .3 + i * (L - .6) / k
        g.quad(x + .1, x + (L - .6) / k - .1, 2.05, 2.72, W - .145, roomwall('#5a5a90', '#8a80c0', .8, 2., 2.8))
        if i % 2:
            g.quad(x + .1, x + (L - .6) / k - .1, 2.80, 3.0, W - .146, flat(r.choice(['#c8503a', '#e0b050', '#4f8fa0', '#8a5aa0', '#5a9a5a']), .7))
    sm = flat('#a8502e', .55)
    for p, q in zip(edges[::2], edges[1::2]):                           # benches along both walls
        g.box(p, q, .12, .50, fl + .40, fl + .46, sm)
        g.box(p, q, .10, .16, fl + .46, fl + .92, sm)
        g.box(p, q, W - .60, W - .14, fl + .40, fl + .46, sm)
    g.tube([(a0 + .4, .9, 2.86), (a1 - .4, .9, 2.86)], .016, chrome(), 6)
    for i in range(int(L / .7)):
        _strap(g, a0 + .7 + i * .7, .9, 2.86)
    for d in dc:
        g.tube([(d, 1.1, fl), (d, 1.1, 3.1)], .020, chrome(), 6)
    if people:
        _peopled(v, people, a0 + .7, a1 - .7, .6, 1.6, 2.42, .88, [(d - .2, d + .2) for d in dc], .45 if lit else 0.)
    for d in dc:
        g.box(d - hw - .04, d - hw, -.012, .10, 1.10, 3.04, chrome())
        g.box(d + hw, d + hw + .04, -.012, .10, 1.10, 3.04, chrome())
        g.box(d - hw, d + hw, -.05, .16, 1.04, 1.12, galv())
        o = hw * .82 if doors == 'open' else 0.
        for x0, x1 in ((d - hw - o, d - .010 - o), (d + .010 + o, d + hw + o)):
            if doors == 'open':
                x0, x1 = max(x0, d - hw), min(x1, d + hw)
                if x1 - x0 < .05:
                    continue
            if x1 - x0 > .4:
                v.wall(x0, x1, 1.13, 3.0, m, [(x0 + .10, x1 - .10, 1.98, 2.86)], lift=-.03)
                v.window(x0 + .10, x1 - .10, 1.98, 2.86, pane(.06), .08, w=.026)
            else:
                v.side(x0, x1, 1.13, 3.0, m, lift=-.03)
        if doors != 'open':
            g.box(d - .012, d + .012, .02, .05, 1.13, 3.0, rubber())
    v.text(road, (edges[2 * (n // 2)] + edges[2 * (n // 2) + 1]) / 2 if n % 2 == 0 else (dc[1] + dc[2]) / 2, 3.075, .15, '#f0c860', RIGHT, w=2.5)
    x = (dc[0] + dc[1]) / 2
    v.side(x - .95, x + .95, 2.985, 3.165, flat('#16141c', .3), .010)
    v.text(dest, x, 3.075, .13, emit('#ffd890', 5, 3.) if lit else flat('#e8dcb8', .5), w=min(1.7, .13 * len(dest)), out=.016)
    v.text(number, (dc[0] + dc[1]) / 2, 1.45, .32, '#f0c860', SLAB, w=.80)
    v.text(number, a1 - .9, 1.45, .26, '#f0c860', SLAB, w=.64)
    g.box(a0 + .4, a0 + .9, W * .3, W * .7, 3.44, 3.60, ir)
    g.box(-1.3, -.2, W * .3, W * .7, 3.46, 3.58, ir)
    g.box(1.2, 2.2, W * .3, W * .7, 3.46, 3.58, ir)
    if lit:
        _ceiling(v, a0 + .5, a1 - .5, 3.02, power)
        v.glow(0, 0, 2.4, 110, '#ffe2a0', .10)
        v.side(a1 - .13, a1 - .02, 1.28, 1.42, emit('#fff0c0', 14, 4.), .012)
        v.side(a0 + .02, a0 + .12, 1.28, 1.42, emit('#ff2c1c', 6, 2.4), .012)
    return v.done()


def steam_engine(K, u, y=219, color='#3f5f4c', face=1, name_='AGNES', number='1', rust=.8, tree=True, steam=False, bird=True, **at):
    """little saddle-tank engine from the first days of the works: tall chimney (a birch grows out of it when tree=True), brass dome, round
    cab windows. rust 0 = polished for a parade, 1 = forgotten on a siding; steam = under steam. 186 units long, 96 high"""
    v = _rail('steam engine', u, y, face, at)
    g, W, r = v.g, v.W, R()
    v.L = 6.0
    m = paint(color, .3 + .4 * rust, rust, .3 + .7 * rust, under='#8a4a30', coat=.5 * (1 - rust))
    ir, dk, br = metal('#4c464e', .6, .3 + .5 * rust, .7, .3 + .3 * rust), dark(), metal('#c89a48', .25 + .3 * rust, .1 + .3 * rust, .5) if rust > .4 else brass()
    rd = paint('#9a3a30', .5, .3 + .6 * rust, .6)
    a0, a1, zf, b = -3.0, 2.9, .98, W / 2
    for a in (-.98, .98):
        _axle(v, a, .56, 0., rd)
        for k in range(9):
            t = k * 6.2832 / 9 + .2
            g.rod((a + .10 * math.cos(t), .19, .56 + .10 * math.sin(t)), (a + .43 * math.cos(t), .19, .56 + .43 * math.sin(t)), .024, rd, 5)
        p = [(a + q * math.cos(t), .56 + q * math.sin(t)) for q, t in ((.43, 2.0), (.43, 2.4), (.43, 2.8), (.43, 3.2), (.30, 3.2), (.30, 2.0))]
        g.slab(p, .165, .19, rd)
    t = -.6
    x, z = .24 * math.cos(t), .56 + .24 * math.sin(t)
    st = metal('#a8a4a4', .3, .1 + .5 * rust, .4, .2 * rust)
    g.box(-.98 + x - .07, .98 + x + .07, .085, .12, z - .045, z + .045, st)
    g.tube([(.98 + x, .07, z), (2.0, .10, .62)], .032, st, 6)
    for a in (-.98, .98):
        g.ball(a + x, .07, z, .06, st, 8)
    g.lathe([(0, 1.96), (.20, 1.96), (.25, 2.0), (.25, 2.56), (.20, 2.60), (0, 2.62)], 0, .22, .62, m, 18, 'x')       # cylinder
    g.lathe([(.255, 2.06), (.265, 2.07), (.265, 2.11), (.255, 2.12)], 0, .22, .62, br, 18, 'x')
    g.box(1.35, 2.0, .06, .13, .70, .735, st)
    g.box(a0 + .1, a1 - .1, .34, W - .34, .66, zf, dk)
    g.box(a0, a1, .0, W, zf - .10, zf, m, top=ir)
    for sg, a in ((-1, a0), (1, a1)):
        g.box(min(a, a + sg * .10), max(a, a + sg * .10), -.02, W + .02, .62, zf + .04, rd)
        _coupler(v, a + sg * .10, sg, .82)
        for bb in (.32, W - .32):
            g.lathe([(.05, 0), (.05, .22), (.15, .24), (.15, .28), (0, .30)], a + sg * .10, bb, .84, ir, 14, 'x') if sg > 0 else g.lathe([(0, -.30), (.15, -.28), (.15, -.24), (.05, -.22), (.05, 0)], a - .10, bb, .84, ir, 14, 'x')
    # boiler, saddle tank with its name plate, chimney, dome
    g.lathe([(.58, -.8), (.58, 1.9), (.60, 1.92), (.60, 2.44), (.52, 2.50), (0, 2.54)], 0, b, 1.72, ir, 26, 'x')
    g.lathe([(.10, 2.50), (.10, 2.58), (.03, 2.60), (0, 2.60)], 0, b, 1.72, br, 12, 'x')
    pr = [(b - .84, 1.36), (b + .84, 1.36), (b + .84, 2.0), (b + .66, 2.34), (b + .3, 2.52), (b - .3, 2.52), (b - .66, 2.34), (b - .84, 2.0)]
    g.prism(pr, -.62, 1.86, m)
    for a in (-.60, .62, 1.80):
        g.prism([(y_ + (.010 if y_ > b else -.010), z_ + (.010 if z_ > 1.5 else 0)) for y_, z_ in pr], a - .03, a + .03, br if a == .62 else ir)
    bb = b - .84
    g.box(.62 - .62, .62 + .62, bb - .03, bb - .012, 1.52, 1.84, br)
    g.box(.62 - .59, .62 + .59, bb - .035, bb - .03, 1.55, 1.81, flat('#8a2a26', .5))
    v.text(name_, .62, 1.68, .20, '#f0d890', SLAB, b=bb - .035, w=min(1.05, .20 * len(name_)))
    g.lathe([(.19, 0), (.15, .10), (.125, .20), (.125, .86), (.19, .94), (.20, 1.02), (.17, 1.04), (.13, 1.0)], 2.20, b, 2.26, ir, 20)
    g.lathe([(.192, .92), (.205, .96), (.205, 1.02), (.17, 1.05)], 2.20, b, 2.26, br, 20)
    g.lathe([(.27, 0), (.25, .06), (.23, .30), (.17, .43), (.07, .50), (0, .51)], .40, b, 2.48, br, 22)
    g.tube([(1.20, b - .1, 2.5), (1.20, b - .1, 2.74)], .022, br, 6)
    g.lathe([(.045, 0), (.045, .13), (.02, .16), (0, .16)], 1.20, b - .1, 2.74, br, 10)
    # cab with a round window, coal bunker
    c0, c1 = -2.30, -.72
    v.bulge, v.ends, v.turn = [(zf, .08)], (-9, 9, .1, .1), 0.
    door = (c0 + .12, c0 + .62, zf, 2.42)
    v.wall(c0, c1, zf, 2.86, m, [door, (c1 - .74, c1 - .18, 1.98, 2.54)])
    n, xc, zc, q = 20, c1 - .46, 2.26, .27
    for i in range(n):                                                  # plate round the round window
        t0, t1 = i * 2 * math.pi / n, (i + 1) * 2 * math.pi / n
        e = lambda t: (xc + min(.29, max(-.29, .42 * math.cos(t))), zc + min(.29, max(-.29, .42 * math.sin(t))))
        g.poly([(e(t0)[0], .078, e(t0)[1]), (e(t1)[0], .078, e(t1)[1]), (xc + q * math.cos(t1), .078, zc + q * math.sin(t1)), (xc + q * math.cos(t0), .078, zc + q * math.sin(t0))][::-1], m)
    g.ring(xc, 0, zc, q - .015, q + .035, .05, .085, br, 24)
    g.poly([(xc + q * math.cos(t), .10, zc + q * math.sin(t)) for t in (i * math.pi / 10 for i in range(20))], pane(.12))
    g.box(c0, c0 + .04, .10, W - .10, zf, 2.86, m)
    g.box(c1 - .04, c1, .10, W - .10, zf, 2.86, m)
    g.box(c0 + .04, c1, W - .14, W - .10, zf, 2.86, m)
    g.box(c0 + .1, c1 - .1, .5, W - .5, zf, 1.9, dk)
    for i in range(3):
        g.lathe([(.05, 0), (.05, .03), (0, .03)], c1 - .30 - i * .16, .55, 2.12 + (i % 2) * .16, br, 10, 'y')
    p = [(-.08, 2.84), (W + .08, 2.84)] + [(b + (b + .08) * math.cos(t), 2.90 + .22 * math.sin(t)) for t in (math.pi * i / 10 for i in range(11))]
    g.prism(p, c0 - .22, c1 + .16, m)
    g.tube([(c0 + .66, .02, zf + .3), (c0 + .66, .0, 2.3)], .014, br, 5)
    v.wall(a0 + .02, c0, zf, 1.94, m)
    g.box(a0 + .02, a0 + .06, .08, W - .08, zf, 1.94, m)
    cargo(v, 'coal', a0 + .10, c0 - .02, .14, W - .14, 1.78, .42)
    v.text(number, (a0 + c0) / 2, 1.44, .34, CREAM, SLAB, b=.08)
    for x in (-2.05, 2.55):                                              # steps, lamp brackets
        for z in (.36, .66):
            g.box(x - .18, x + .18, -.02, .16, z, z + .03, ir)
        for o in (-.18, .18):
            g.box(x + o - .01, x + o + .01, -.02, .0, .36, zf - .08, ir)
    g.lathe([(.09, -.10), (.13, -.04), (.13, .06), (.10, .07)], 2.76, b, 1.30, br, 14, 'x')
    g.lathe([(.10, .06), (.06, .08), (0, .085)], 2.76, b, 1.30, flat('#e8ecec', .1, .9), 14, 'x')
    g.tube([(-.6, bb - .05, 2.08), (1.84, bb - .05, 2.08)], .014, br, 5)
    if tree and rust > .3:                                              # a birch has moved into the chimney
        tr = flat('#d8d0c4', .9)
        x, z = 2.20, 3.26
        g.tube([(x, b, z - .1), (x + .03, b, z + .35), (x + .12, b, z + .80)], [.024, .018, .010], tr, 6)
        g.tube([(x + .03, b, z + .3), (x - .16, b, z + .62)], [.012, .006], tr, 5)
        for o, zz, q in ((.12, .82, .26), (-.15, .62, .19), (.16, .52, .17), (-.02, 1.02, .18)):
            g.leaves(x + o, b, z + zz - q * .6, q, q * 1.3, leaf('#6f9a4a', '#c0b050'), 26, .085)
        for a, zz, q in ((-.4, 2.52, .13), (1.5, 2.50, .10)):
            g.leaves(a, b - .3, zz - .03, q * 1.6, q, leaf('#5a7a3a', '#8a9a4a'), 12, .06)
    if bird:
        from .street import pigeon
        pigeon(g, -1.75, b - .2, 3.09)
    if steam:
        core.K.add_ambient('steam', *v.scr(2.2, b, 3.36), rate=1.2)
        core.K.add_ambient('steam', *v.scr(2.6, .1, .60), rate=.5)
    for a in (-1.9, .1, 1.3):
        v.card(art2d.stain(r.randrange(4)), a, 1.9 if a > 0 else 2.2, .30, .8, b=bb if a > 0 else .08, out=.03, name='stain noink')
    return v.done()


def train(K, u, y=219, stock=('shunter', 'gondola', 'flatcar', 'tankcar', 'boxcar'), face=1, gap=.64, k=1., **at):
    """engine and wagons coupled in a row: u = its front end on screen, the others follow behind. stock = names of the functions here or
    (name, dict(options)). Returns the vehicles; v.L = length of one in metres"""
    import inspect
    out = []
    for q in stock:
        name, o = (q, {}) if isinstance(q, str) else q
        fn = globals()[name]
        p = inspect.signature(fn).parameters
        L = o.get('L', p['L'].default if 'L' in p else {'shunter': 7.1, 'steam_engine': 6.0}[name])
        out.append(fn(K, u - face * S * k * L / 2, y, face=face, k=k, **{**at, **o}))
        u -= face * S * k * (L + gap)
    return out


# ================================================================================================= contact sheets
def _yard(K, wall='#a04a38', d=0.):
    from . import arch, street as st
    st.pavement(K)
    f = arch.Face(-10, K.W + 10, -30, brick(wall, core.shade(wall, -.2), soot=.3), d=d)
    return f


def sheet_street(K):
    """taxi rank and residents' parking"""
    f = _yard(K)
    f.windows([60, 130, 205, 290, 370, 455, 540, 600], 84, 17, 27)
    f.band(120)
    f.done()
    taxi(K, 92, name='cab')
    car(K, 232, kind='coupe', color='#b5382e', dirt=.2)
    car(K, 366, kind='wagon', color='#4f7f92', wood_=True, rack='suitcases', face=-1)
    company_car(K, 530)
    person('towna', X(300), D(222), 0.)


def sheet_market(K):
    """deliveries before the market opens"""
    f = _yard(K, '#7a6a5a')
    f.windows([60, 130, 205, 290, 370, 455, 540, 600], 64, 17, 27)
    f.band(104)
    f.done()
    van(K, 88, livery='bread', side='open')
    van(K, 246, livery='flowers', kind='panel', side='open', face=-1)
    pickup(K, 400, load='crates', color='#3a7a8a')
    van(K, 560, livery='movers', dirt=.8, wash=True, back=True)
    person('towna', X(172), D(222), 0.)


def sheet_loading(K):
    """loading yard at the back of the market hall"""
    f = _yard(K, '#8a5a4a')
    a, b, z0, z1 = f.hole(462, 532, 126, 214)
    f.g.box(a, b, 3., 3.1, z0, z1, flat('#2a2430'))
    f.windows([60, 130, 205, 290, 370], 40, 17, 27)
    f.done()
    truck_back(K, 497, 212, d=.05)
    box_truck(K, 160, livery='soda', back='open')
    lorry(K, 760, livery='bedding', tractor=True, lit=True)
    person('towna', X(330), D(222), 0.)


sheet_loading.size = (960, -28, 360)


def sheet_stop(K):
    """bus stop in front of a repair yard"""
    f = _yard(K, '#a06a4a')
    f.windows([60, 130, 205, 290, 370, 455, 540, 600], 64, 17, 27)
    f.band(104)
    f.done()
    bus(K, 172, doors='open', signal='bus blinker')
    tow_truck(K, 486, lit=False)
    person('towna', X(352), D(222), 0.)
    _show(K)


def sheet_twowheels(K):
    """small wheels: what is left outside the shops overnight"""
    f = _yard(K, '#6a7a86')
    f.windows([60, 150, 240, 330, 420, 510, 600], 104, 17, 27)
    f.band(144)
    f.done()
    motorbike(K, 60, color='#b5382e')
    scooter(K, 136, steam=True)
    handcart(K, 216, load='fruit')
    handcart(K, 296, load='home', face=-1, color='#7a4a6a')
    handcart(K, 372, load='parcels', kind='flat')
    handcart(K, 432, load='soda', kind='sack')
    motorbike(K, 500, color='#2f62a8', face=-1, lit=True)
    handcart(K, 584, load='scrap')
    person('towna', X(330), D(222), 0.)


def _show(K):
    """in a sheet: swinging things stand still in the picture instead of being taken out"""
    for q in K.sprites:
        for o in q['objects']:
            o.hide_render = False


def sheet_yard(K):
    """goods yard of the ironworks"""
    f = _yard(K, '#8a5a4a', d=2.4)
    f.windows([60 + i * 82 for i in range(14)], 44, 17, 27)
    f.band(84)
    f.done()
    track(K, -10, 1100, wall=None, stop='l')
    train(K, 250, stock=('shunter',), lit=True, running=True, wall=None)
    train(K, 1078, stock=('gondola', 'tankcar', ('boxcar', dict(door='open'))), wall=None)
    person('towna', X(262), D(226), 0.)
    _show(K)


sheet_yard.size = (1090, -28, 360)


def sheet_siding(K):
    """the siding behind the foundry, squeezed under the wall"""
    f = _yard(K, '#6a6a78')
    f.windows([60 + i * 82 for i in range(12)], 44, 17, 27)
    f.band(84)
    f.done()
    track(K, -10, 970, stop='r')
    steam_engine(K, 112)
    flatcar(K, 360, load='steel')
    flatcar(K, 644, load='coils', color='#6a4a3a')
    boxcar(K, 930, color='#a8642e', tag='MOLES', face=-1)
    person('towna', X(222), D(226), 0.)


sheet_siding.size = (960, -28, 360)


def sheet_elevated(K):
    """car of the elevated railway at the end of the line"""
    f = _yard(K, '#7a5a6a')
    f.windows([60 + i * 82 for i in range(8)], 44, 17, 27)
    f.band(84)
    f.done()
    track(K, -10, 650)
    el_car(K, 250)
    flatcar(K, 600, load='pipes')
    person('towna', X(476), D(226), 0.)
