"""Clothes, hats, things and poses of the Strands (specs_strands.py): striped cloth, straw boaters, bow ties, sandwich boards, medals.

Patterns are worked in after a piece has been drawn and inked: tint() multiplies the painted pixels, so stripes keep the folds, the three
tones and the outline of the cloth below them and always sit on the body. uv() and limb() are the coordinates of torso and limbs.
Extra pose keys: hat_off (the boater is in the near hand), mallet (angle of the mallet in the near hand), gift (what lies in the near
hand), board_up (0..1: the front board is lifted before the face), snore (0..1: size of the bubble)."""
import math

import numpy as np

import poses
import rig
import wear
from draw import GOLD, METAL, cloth
from poses import P, S
from raster import AWAY, INK, SS, Group, Mat, _erode, _shift, catmull, ellipse_pts, hexc, lerp_c, light_of, ribbon, rot, seg_quad, shade_of
from rig import add, lerp, mul, norm, perp, sub

SKY, DEEP, CREAM, CORAL, GINGER, SILVER, STRAW = '#5cb8ee', '#2f7fcf', '#fbf0d4', '#ee5242', '#e0702c', '#d9dce8', '#f2cc6c'
DUNG, PINK = '#f6dfa6', '#f2689a'
sky, deep, cream, coral, white = (hexc(c) for c in (SKY, DEEP, CREAM, CORAL, '#fdfaf2'))
LEATHER = Mat((176, 82, 48), (118, 46, 50), (222, 136, 84))
WOOD = Mat((214, 158, 92), (156, 100, 72), (244, 202, 138))

# broad as a wardrobe, a head shorter than Little Ed
rig.BODY['birdie'] = dict(R=7.9, neck=1.4, torso=15.3, thigh=9.7, shin=9.2, ankle=1.75, ua=8.2, fa=7.5, fist=2.4, stoop=0.0, w=1.52,
                          chest=6.5, back=6.3, waist=5.6, hip=5.6, belly=1.3, limb=1.5, foot=1.25)
rig.BODY['ed'] = dict(rig.BODY['big'], w=1.78, chest=7.9, back=7.4, waist=7.2, hip=6.6, belly=3.8, limb=1.88, foot=1.42, fist=2.75)


# ============================================================================= tools

def overlay(f):
    """A group for stitches, folds and strings on top of what is drawn: no outline, and nothing beside the figure."""
    g = f.cv.group(inner_line=False)
    g.loose = True
    done = g.commit

    def commit():
        g.img_a *= f.cv.a > 0.5
        done()
    g.commit = commit
    return g


def _box(m, pad=0):
    ys = np.flatnonzero(m.any(axis=1))
    if not len(ys):
        return None
    xs = np.flatnonzero(m[ys[0]:ys[-1] + 1].any(axis=0))
    return slice(max(ys[0] - pad, 0), ys[-1] + 1 + pad), slice(max(xs[0] - pad, 0), xs[-1] + 1 + pad)


class QuickGroup(Group):
    """The same pictures as raster.Group, worked out only where something is painted: these people wear a lot of small things."""

    def fill(self, m, mat, shade=0.9, hi=0.35, flat=False, clip=None, deep=0.0, light_dir=None):
        if clip is not None:
            m = m * clip
        bx = _box(m)
        if bx is None:
            return m
        q, away, ppu = m[bx], AWAY if light_dir is None else -np.asarray(light_dir), self.cv.ppu
        col = np.broadcast_to(np.array(mat.base, np.float32) / 255.0, q.shape + (3,)).copy()
        dark = (q > 0.5) & (_shift(q, away * shade * ppu) < 0.5) if shade > 0 and not flat else None
        if dark is not None:
            col[dark] = np.array(mat.shadow, np.float32) / 255.0
        if hi > 0 and not flat:
            lit = (q > 0.5) & (_shift(q, -away * hi * ppu) < 0.5)
            if dark is not None:
                lit &= ~dark
            col[lit] = np.array(mat.light, np.float32) / 255.0
        self._lay(bx, col, q)
        if self.ink is None:
            self.ink = mat.ink
        return m

    def line(self, pts, w_tx, rgb, alpha=1.0, closed=False, clip_to_group=True):
        return super().line(pts, w_tx, rgb, alpha, closed, clip_to_group and not getattr(self, 'loose', False))

    def paint_flat(self, m, rgb, alpha=1.0):
        bx = _box(m)
        if bx is not None:
            self._lay(bx, np.array(rgb, np.float32) / 255.0, m[bx] * alpha)

    def _lay(self, bx, col, m):
        a = m[..., None]
        self.img_col[bx] = self.img_col[bx] * (1 - a) + col * a
        self.img_a[bx] = self.img_a[bx] * (1 - m) + m

    def commit(self):
        cv, bx = self.cv, _box(self.img_a, 14 * SS)
        if bx is None:
            return
        ga, ca, cc = self.img_a[bx], cv.a[bx], cv.col[bx]
        solid = (ga > 0.5).astype(np.float32)
        below = ca > 0.5
        if self.occlude > 0:
            occ = (_shift(solid, -AWAY * self.occ_tx * SS) > 0.5) & (solid < 0.5) & below
            cc[occ] = cc[occ] * np.array([1 - self.occlude * 0.95, 1 - self.occlude, 1 - self.occlude * 0.75], np.float32)
        col = self.img_col[bx].copy()
        if self.inner_line and below.any():
            er = _erode(solid, max(1, int(round(self.line_tx * SS * cv.line_scale))))
            col[(solid > 0.5) & (er < 0.5) & below] = np.array(self.ink if self.ink is not None else INK, np.float32) / 255.0
        a = ga[..., None]
        cv.col[bx] = cc * (1 - a) + col * a
        cv.a[bx] = ca * (1 - ga) + ga
        cv.own(self.img_a)


def xy(cv):
    if not hasattr(cv, '_xy'):
        cv._xy = (np.broadcast_to(cv.x0 + (np.arange(cv.W) + 0.5) / cv.ppu, (cv.H, cv.W)).astype(np.float32),
                  np.broadcast_to((cv.y0 + (np.arange(cv.H) + 0.5) / cv.ppu)[:, None], (cv.H, cv.W)).astype(np.float32))
    return cv._xy


def uv(f, o=None, up=None):
    """Every pixel in torso coordinates: u down from the neck base, v forward."""
    X, Y = xy(f.cv)
    o, up = o or f.s.neck_base, up or f.s.up
    dx, dy = X - o[0], Y - o[1]
    return -(dx * up[0] + dy * up[1]), -dx * up[1] + dy * up[0]


def limb(f, pts, radii):
    """(length along the limb, distance to the side, mask) for a chain of joints."""
    X, Y = xy(f.cv)
    best, S_, L_, M_, run = None, None, None, None, 0.0
    for a, c, ra, rc in zip(pts, pts[1:], radii, radii[1:]):
        ln = max(math.hypot(c[0] - a[0], c[1] - a[1]), 1e-3)
        d = ((c[0] - a[0]) / ln, (c[1] - a[1]) / ln)
        t = (X - a[0]) * d[0] + (Y - a[1]) * d[1]
        l_ = -(X - a[0]) * d[1] + (Y - a[1]) * d[0]
        tc = np.clip(t, 0, ln)
        dist = np.hypot(X - a[0] - d[0] * tc, Y - a[1] - d[1] * tc)
        rel = dist - (ra + (rc - ra) * tc / ln)
        if best is None:
            best, S_, L_ = rel, run + t, l_
        else:
            k = rel < best
            best, S_, L_ = np.where(k, rel, best), np.where(k, run + t, S_), np.where(k, l_, L_)
        run += ln
    return S_, L_, best < 0


def tint(arr, m, src, dst):
    """Dye the painted pixels: cloth of colour src becomes dst, folds and ink stay."""
    ratio = np.clip((np.array(dst, np.float32) + 1) / (np.array(src, np.float32) + 1), 0, 3)
    arr *= 1 + np.asarray(m, np.float32)[..., None] * (ratio - 1)
    np.clip(arr, 0, 1, out=arr)


def covering(f, fn):
    """Run a drawing step and return what it covered."""
    cv, got, old = f.cv, [], f.cv.own
    cv.own = lambda ga: (old(ga), got.append(ga > 0.5))
    fn()
    cv.own = old
    out = np.zeros((cv.H, cv.W), bool)
    for g in got:
        out |= g
    return out


def after(steps, names, extra):
    """extra(name, coverage) runs right after each of the named steps."""
    f_names = names if isinstance(names, tuple) else (names,)

    def wrap(f, name, fn):
        def go():
            extra(name, covering(f, fn))
        return go
    return lambda f: [(n, wrap(f, n, fn) if n in f_names else fn) for n, fn in steps]


def insert(steps, where, name, fn, before=False):
    out = []
    for n, g in steps:
        if n == where and before:
            out.append((name, fn))
        out.append((n, g))
        if n == where and not before:
            out.append((name, fn))
    return out


def at(f, u, v):
    s = f.s
    return add(add(s.neck_base, mul(s.up, -u)), mul(s.fwd, v))


def hp(f, up, fwd):
    """From the hip: up the spine, forward."""
    s = f.s
    return add(add(s.hip, mul(s.up, up)), mul(s.fwd, fwd))


def tors(f, g, u0, u1, expand=0.0, bend=0.0, hem=0.0):
    """Mask of the torso between two heights above the hip; bend: the lower and upper edge curve round the body."""
    s, b = f.s, f.b
    u, v = uv(f, s.hip)
    h = -u + bend * (v / b['chest']) ** 2
    return g.mask(polys=[f.torso_points(expand=expand, hem_drop=hem)]) * ((h > u0) & (h < u1))


def arm_of(f, side):
    s, lw = f.s, f.b['limb']
    sh, el, wr = (s.sh_n, s.elb_n, s.wr_n) if side == 'n' else (s.sh_f, s.elb_f, s.wr_f)
    return sh, el, wr, 2.25 * lw, 1.62 * lw, 1.22 * lw


def leg_of(f, side):
    hj, kn, an, lw = f.leg_geom(side)
    return hj, kn, an, 2.85 * lw, 2.1 * lw, 1.55 * lw


def arm_side(name):
    return 'n' if name.endswith('_n') else 'f'


def dyed(f, far, c):
    """Colour of a pattern on the far limb: as much darker as the cloth itself."""
    return c


def band(f, a, c, ra, rc, mat, lines=0, shade=0.5, hi=0.35, slant=0.0):
    """A cuff, a garter, a bandage: a ring of cloth round a limb."""
    g = f.cv.group()
    g.fill(g.mask(polys=[seg_quad(a, c, ra, rc)]), mat, shade=shade, hi=hi)
    n = perp(norm(sub(c, a)))
    d = norm(sub(c, a))
    for i in range(lines):
        p = lerp(a, c, (i + 0.7) / (lines + 0.4))
        g.line([add(add(p, mul(n, ra + 1)), mul(d, slant)), add(add(p, mul(n, -ra - 1)), mul(d, -slant))], 0.7, mat.shadow, 0.95)
    g.commit()


# ============================================================================= the family face

def strand_face(f, steps):
    """One nose for all of them: round, proud, turned up, a little red at the tip."""
    L = f.L
    f.cv.group = lambda **kw: QuickGroup(f.cv, **kw)

    def nose(g):
        big = 1.12 if L.spec['id'] in ('birdie', 'strands_heavy') else 1.0
        P0 = (0.90, 0.40)
        pts = [(0.84, 0.24), (0.98, 0.24), (1.19, 0.28), (1.29, 0.40), (1.21, 0.53), (1.02, 0.57), (0.84, 0.53)]
        pts = catmull([(P0[0] + (x - P0[0]) * big, P0[1] + (y - P0[1]) * big) for x, y in pts], True, 5)
        g.fill(g.mask(polys=[f.HP(pts)]), L.skin, shade=0.0, hi=0.0)
        g.shade_region(g.mask(polys=[f.H_ell(1.16, 0.45, 0.16, 0.13)]) * g.mask(polys=[f.HP(pts)]), lerp_c(L.skin.base, coral, 0.38))
        g.line(f.HP(pts[24:35] + pts[0:1]), 0.95, lerp_c(L.skin.shadow, (90, 30, 40), 0.25), 1.0)
        g.line(f.HP(pts[14:26]), 0.9, L.skin.shadow, 1.0)
        g.dot(*f.H((1.13, 0.345)), 0.05 * f.R, (255, 246, 232), 0.95)
    f.nose = nose
    return steps


def _shapes(f, front, back=(), hl=-0.46):
    f._hair_shapes = lambda: (list(back), list(front), hl, False)


def _e(x, y, rx, ry, a=0, **o):
    return ('e', (x, y, rx, ry, a), o)


def _p(pts, **o):
    return ('p', pts, o)


FRINGE = [(-0.2, -0.98), (0.98, -0.64), (0.90, -0.34), (0.62, -0.46), (0.40, -0.32), (0.16, -0.48)]


def handlebar(f, steps):
    """The barker's moustache: waxed, curled twice, wider than his face. His mouth sits a little lower to make room."""
    L = f.L
    old = f.mouth

    def mouth(g, e):
        H = f.H
        f.H = lambda p: H((p[0] - 0.02, p[1] + 0.155))
        old(g, e)
        del f.H
    f.mouth = mouth

    def draw():
        hm = L.hair
        up = {'happy': -0.05, 'grin': -0.05, 'laugh': -0.06, 'sad': 0.07, 'pain': 0.04}.get(f.s.pose['expr'], 0.0)
        near = [(0.76, 0.62), (0.58, 0.72), (0.36, 0.74), (0.14, 0.64 + up), (0.02, 0.46 + up), (0.08, 0.30 + up), (0.22, 0.32 + up), (0.22, 0.43 + up)]
        far = [(0.76, 0.62), (0.92, 0.72), (1.10, 0.72), (1.28, 0.62 + up), (1.38, 0.46 + up), (1.33, 0.31 + up), (1.21, 0.33 + up), (1.21, 0.43 + up)]
        ws = [0.105, 0.135, 0.120, 0.090, 0.068, 0.060, 0.052, 0.035]
        for pts in (far, near):
            g = f.cv.group(line_tx=0.8)
            c = catmull(pts, False, 5)
            w = [float(np.interp(i / (len(c) - 1) * 7, range(8), ws)) for i in range(len(c))]
            g.fill(g.mask(polys=[f.HP(ribbon(c, w))]), Mat(hexc('#c9571f'), hexc('#8f3324'), hexc('#f59a4e')), shade=0.28, hi=0.24)
            g.line(f.HP(catmull(pts[1:6], False, 4)), 0.6, hexc('#8f3324'), 0.9)
            g.commit()
    return insert(steps, 'head', 'moustache', draw)


def sideburns(f, steps):
    """The board man: long ginger whiskers down to the jaw, a long face."""
    def draw():
        g = f.cv.group(line_tx=0.7)
        pts = [(-0.42, 0.00), (-0.10, 0.02), (-0.02, 0.40), (0.20, 0.72), (0.16, 0.95), (-0.12, 0.88), (-0.36, 0.62)]
        g.fill(g.mask(polys=[f.HP(catmull(pts, True, 4))]), f.L.hair, shade=0.4, hi=0.25)
        for k in (0.0, 0.18, 0.36):
            g.line(f.HP([(-0.26 + k * 0.4, 0.22 + k), (-0.10 + k * 0.5, 0.42 + k)]), 0.6, f.L.hair.shadow, 0.9)
        g.commit()
    return insert(steps, 'head', 'whiskers', draw)


def rosy(f, steps):
    """Little Ed: round red cheeks and an elastic under the chin."""
    old = f.marks

    def marks(g):
        for x, y, rx, ry in ((0.44, 0.52, 0.20, 0.13), (0.93, 0.52, 0.08, 0.11)):
            g.shade_region(g.mask(polys=[f.H_ell(x, y, rx, ry)]), (240, 118, 108), 0.6)
        old(g)
    f.marks = marks
    return steps


def rouge(f, steps):
    """Birdie's rouge: two honest round spots, blue above the eyes, crow's feet from laughing, pearl earrings."""
    old = f.marks

    def marks(g):
        L = f.L
        g.shade_region(g.mask(polys=[f.H_ell(0.42, 0.52, 0.21, 0.17)]), (238, 92, 104), 0.72)
        g.shade_region(g.mask(polys=[f.H_ell(0.95, 0.50, 0.08, 0.13)]), (238, 92, 104), 0.72)
        g.line(f.HP([(0.18, -0.10), (0.34, -0.165), (0.50, -0.12)]), 1.0, (120, 176, 226), 0.9)
        for dy in (0.0, 0.09):
            g.line(f.HP([(0.05, 0.19 + dy), (-0.04, 0.17 + dy * 1.7)]), 0.65, L.skin.shadow, 0.95)
        g.line(f.HP([(0.52, 0.60), (0.45, 0.70), (0.45, 0.80)]), 0.7, L.skin.shadow, 0.95)
        old(g)
        g.dot(*f.H((-0.27, 0.50)), 0.105 * f.R, (206, 150, 60))
        g.dot(*f.H((-0.27, 0.50)), 0.08 * f.R, (255, 244, 224))
    f.marks = marks
    return steps


def bow_of(f, c, k, mat, tails=False, ang=0.0):
    """A bow tie at c, k = half its width."""
    def T(x, y):
        return add(c, rot((x * k, y * k), ang))
    g = f.cv.group(line_tx=0.8)
    if tails:
        g.fill(g.mask(polys=[[T(-0.1, 0.1), T(-0.75, 1.35), T(-0.35, 1.25), T(0.05, 0.3), T(0.45, 1.2), T(0.8, 1.2), T(0.2, 0.05)]]), mat, shade=0.2,
               hi=0.1)
    g.fill(g.mask(polys=[catmull([T(0.0, -0.12), T(-0.7, -0.62), T(-1.08, -0.5), T(-1.0, 0.0), T(-1.08, 0.5), T(-0.7, 0.62), T(0.0, 0.12)], True, 4),
                         catmull([T(0.0, -0.12), T(0.62, -0.58), T(0.92, -0.48), T(0.86, 0.0), T(0.92, 0.48), T(0.62, 0.58), T(0.0, 0.12)], True, 4)]),
           mat, shade=0.28 * k, hi=0.2 * k)
    for x in (-0.62, 0.56):
        g.line([T(x * 0.3, 0.0), T(x, -0.14)], 0.6, mat.shadow, 0.95)
        g.line([T(x * 0.3, 0.04), T(x * 0.95, 0.2)], 0.6, mat.shadow, 0.95)
    g.fill(g.mask(polys=[ellipse_pts(*T(0, 0), 0.25 * k, 0.33 * k, ang, 16)]), mat, shade=0.12 * k, hi=0.12 * k)
    g.line([T(0.2, -0.3), T(0.25, 0.0), T(0.2, 0.3)], 0.6, mat.ink, 0.8)
    g.line([T(-0.2, -0.3), T(-0.25, 0.0), T(-0.2, 0.3)], 0.6, mat.ink, 0.8)
    g.commit()


def _bow(k, col, u=2.7, v=0.74):
    def w(f, steps):
        def draw():
            kk = k * f.b['w'] ** 0.55
            bow_of(f, at(f, u * f.b['w'] ** 0.4, f.b['chest'] * v), kk, Mat(hexc(col)), ang=math.radians(f.s.lean * 0.9))
        return insert(steps, 'extras', 'bow', draw)
    return w


# ============================================================================= hats

def straw_hat(f, T, k, mat, open_=0.0, lw=1.0):
    """A straw boater. T: (x, y) in hat units (half the brim is 1.45, the brim lies at y = 0) -> world. open_: how far one looks
    into it (the hat in the hand)."""
    g = f.cv.group()
    ry = 0.17 + 0.42 * open_

    def ell(cy, rx, r, a0=0.0, a1=2 * math.pi, n=40):
        return [T(x, cy + y) for x, y in ellipse_pts(0.0, 0.0, rx, r, 0.0, n, a0, a1)]
    top = -0.80
    ct = 0.13 + 0.3 * open_
    brim = g.mask(polys=[ell(0.0, 1.45, ry)])
    crown = g.mask(polys=[[T(-0.88, -0.02), T(-0.82, top), T(0.82, top), T(0.88, -0.02)], ell(top, 0.82, ct), ell(-0.02, 0.88, ry * 0.62)])
    g.fill(brim, mat, shade=0.08 * k, hi=0.05 * k)
    # the brim: a braid of two rings and the lit front edge
    g.line(ell(-0.01, 1.30, ry * 0.80, 0.15, math.pi - 0.15), 0.6, mat.shadow, 0.95)
    g.line(ell(0.0, 1.10, ry * 0.62, 0.2, math.pi - 0.2), 0.6, mat.shadow, 0.8)
    g.shade_region(crown * 0 + g.mask(polys=[ell(0.03, 0.98, ry * 0.75)]), mat.shadow)
    g.fill(crown, mat, shade=0.16 * k, hi=0.12 * k)
    g.shade_region(g.mask(polys=[ell(top, 0.80, ct * 0.92)]), mat.light)
    g.line(ell(top, 0.82, ct, 0.0, math.pi), 0.7, mat.shadow, 1.0)
    for y in (-0.70, -0.60):
        g.line([T(x, y + ct * math.sqrt(max(0, 1 - (x / 0.86) ** 2))) for x in np.linspace(-0.84, 0.84, 12)], 0.55, mat.shadow, 0.7)
    for x in np.linspace(-0.7, 0.7, 8):
        yy = ct * math.sqrt(max(0, 1 - (x / 0.86) ** 2))
        g.line([T(x - 0.05, top + yy + 0.02), T(x + 0.05, top + yy + 0.24)], 0.5, mat.shadow, 0.6)
    # the ribbon, sky blue with a cream line, and its flat bow at the side
    def low(x, y):
        return T(x, y + ry * 0.62 * math.sqrt(max(0, 1 - (x / 0.88) ** 2)))
    xs = np.linspace(-0.875, 0.875, 14)
    rib = [low(x, -0.40) for x in xs] + [low(x, -0.06) for x in xs[::-1]]
    rm = Mat(sky)
    g.fill(g.mask(polys=[rib]) * crown, rm, shade=0.16 * k, hi=0.0)
    g.line([low(x, -0.23) for x in xs], 0.9, white, 1.0)
    g.line([low(x, -0.40) for x in xs], 0.6, rm.shadow, 1.0)
    for dx, w in ((-0.62, 0.20), (-0.28, 0.17)):
        g.fill(g.mask(polys=[[low(-0.45, -0.26), low(dx - 0.02, -0.50), low(dx + (0.05 if dx < -0.45 else -0.05), -0.23), low(dx - 0.02, -0.02)]]), Mat(deep),
               shade=0.04 * k, hi=0.05 * k)
    g.dot(*low(-0.45, -0.24), 0.075 * k, rm.shadow)
    g.commit()


def _on_head(f, cx, cy, k, ang):
    a = math.radians(ang)
    return lambda x, y: f.H(add((cx, cy), rot((x * k, y * k), a)))


def _hat(cx, cy, k, ang, tiny=False):
    def h(f, mat):
        if f.s.pose.get('hat_off'):
            return
        if tiny:
            g = overlay(f)
            g.line(f.HP(catmull([(cx - 0.30, cy + 0.02), (-0.30, -0.30), (-0.10, 0.42), (0.18, 0.92), (0.42, 1.06)], False, 5)), 0.8, (96, 60, 60), 0.95)
            g.img_a *= f.cv.a > 0.5
            g.commit()
        straw_hat(f, _on_head(f, cx, cy, k, ang), f.R * k, mat)
    return h


wear.HATS.update(boater=_hat(0.02, -0.60, 1.0, -5.0), boater_tiny=_hat(0.10, -0.97, 0.50, 9.0, True), boater_back=_hat(-0.24, -0.80, 0.94, -17.0))


def papercap(f, mat):
    """A paper cap folded like a boat, pink piping, a taffy twist printed on the side."""
    g = f.cv.group()
    H = f.HP
    crown = [(-1.00, -0.46), (-0.86, -1.02), (-0.70, -1.24), (0.66, -1.32), (0.90, -0.98), (0.98, -0.54), (0.0, -0.44)]
    fold = [(-1.04, -0.42), (-0.96, -0.98), (0.10, -0.80), (0.96, -1.04), (1.04, -0.52), (0.0, -0.36)]
    g.fill(g.mask(polys=[H(crown)]), mat, shade=0.5, hi=0.2)
    g.line(H([(-0.66, -1.20), (0.0, -1.06), (0.64, -1.28)]), 0.8, mat.shadow, 1.0)
    m = g.fill(g.mask(polys=[H(fold)]), mat, shade=0.55, hi=0.0)
    g.line(H([(-0.95, -0.94), (0.10, -0.76), (0.95, -1.00)]), 1.5, hexc(PINK), 1.0)
    g.line(H([(-1.02, -0.49), (0.0, -0.43), (1.02, -0.58)]), 0.9, hexc(PINK), 1.0)
    c = (0.12, -0.60)
    g.paint_flat(g.mask(polys=[f.H_ell(c[0], c[1], 0.12, 0.085)]) * m, hexc(PINK))
    for sg in (-1, 1):
        g.paint_flat(g.mask(polys=[H([(c[0] + sg * 0.10, c[1]), (c[0] + sg * 0.24, c[1] - 0.09), (c[0] + sg * 0.24, c[1] + 0.09)])]) * m, sky)
    g.commit()


wear.HATS['papercap'] = papercap


def hat_in_hand(f, mat=None, k=0.86):
    """The boater held by its brim in the near hand (bow)."""
    s = f.s
    d = norm(sub(s.fist_n, s.wr_n))
    a = math.radians(s.pose.get('hat_ang', 20.0))
    kk = f.R * k * (0.55 if f.L.spec['id'] == 'strands_heavy' else 1.0)
    c = add(add(s.fist_n, mul(d, 0.6)), rot((1.30 * kk, 0.0), a))
    straw_hat(f, lambda x, y: add(c, rot((x * kk, y * kk), a)), kk, mat or cloth(STRAW), open_=0.35)


# ============================================================================= hair

def bowl_hair(f, steps):
    """Little Ed: a haircut done at home with a bowl."""
    _shapes(f, [_e(-0.12, -0.34, 1.10, 0.84), _p([(-0.2, -0.98), (1.00, -0.70), (1.00, -0.24), (0.70, -0.20), (0.35, -0.22), (0.0, -0.22), (-0.2, -0.3)], face=True),
                _p([(-1.10, -0.35), (-1.06, 0.18), (-0.70, 0.24), (-0.28, 0.02), (-0.2, -0.4)])], hl=-0.30)
    from draw import V1
    f.L.spec = dict(f.L.spec, hair='sideshave')        # a name draw.py has no shapes of its own for
    return steps


def two_buns(f, steps):
    """The mallet girl: a bun on either side, tied with coral ribbon."""
    d = f.drag_local('hair', 0.10)
    a, c = (-0.74 + d[0], -0.98 + d[1]), (0.40 + d[0], -1.20 + d[1])
    _shapes(f, [_e(-0.10, -0.30, 1.05, 0.82), _p(FRINGE, face=True), _e(-0.66, -0.08, 0.40, 0.42), _e(a[0], a[1], 0.43, 0.41, sub=True),
                _e(c[0], c[1], 0.36, 0.35, sub=True), _p([(-0.62, 0.15), (-0.40, 0.72), (-0.34, 0.12)], sub=True)])
    old = f.front_hair

    def hair():
        old()
        g = overlay(f)
        for (x, y), r in ((a, 0.30), (c, 0.25)):
            sp = [(x + math.cos(t) * r * t / 9.4, y + math.sin(t) * r * t / 9.4) for t in np.linspace(1.5, 9.4, 26)]
            g.line(f.HP(sp), 0.65, f.L.hair.shadow, 0.95)
        g.line(f.HP([(a[0] - 0.14, a[1] + 0.40), (a[0] + 0.10, a[1] + 0.40), (a[0] + 0.32, a[1] + 0.26)]), 1.9, coral, 1.0)
        g.line(f.HP([(c[0] - 0.28, c[1] + 0.24), (c[0] - 0.06, c[1] + 0.34), (c[0] + 0.16, c[1] + 0.32)]), 1.9, coral, 1.0)
        g.commit()
    f.front_hair = hair
    return steps


def top_bun(f, steps):
    """Birdie: silver hair pinned up high, a coral ribbon, two pins."""
    d = f.drag_local('hair', 0.08)
    x, y = -0.30 + d[0], -1.36 + d[1]
    _shapes(f, [_e(-0.12, -0.32, 1.08, 0.86), _e(0.42, -0.70, 0.56, 0.30, 18, face=True, sub=True), _e(-0.68, -0.10, 0.42, 0.46), _e(x, y, 0.60, 0.50, sub=True)])
    old = f.front_hair

    def hair():
        old()
        hm = f.L.hair
        g = overlay(f)
        for r in (0.44, 0.27):
            g.line(f.HP(ellipse_pts(x + 0.02, y + 0.02, r * 1.15, r * 0.95, 0.0, 26, 0.5, 5.4)), 0.75, hm.shadow, 0.95)
        for k in (0.0, 0.26, 0.52):
            g.line(f.HP(catmull([(-0.98 + k, -0.32 - k * 0.5), (-0.66 + k, -0.72 - k * 0.3), (-0.34 + k * 0.3, -0.98)], False, 4)), 0.65, hm.shadow, 0.85)
        g.line(f.HP(catmull([(x - 0.40, y + 0.40), (x, y + 0.52), (x + 0.42, y + 0.36)], False, 4)), 2.4, coral, 1.0)
        g.commit()
        c = f.H((x + 0.48, y + 0.34))
        bow_of(f, c, 0.24 * f.R, Mat(coral), ang=math.radians(f.s.head_ang - 20))
    f.front_hair = hair
    return steps


def curls(f, steps):
    """The juggler: a ginger mop that lifts his hat."""
    fr = [_e(-0.12, -0.30, 1.10, 0.86)]
    for x, y, r in ((-1.02, -0.52, 0.34), (-1.12, -0.06, 0.34), (-0.98, 0.38, 0.30), (-0.62, 0.52, 0.24), (-0.50, -1.0, 0.34), (0.10, -1.05, 0.34)):
        fr.append(_e(x, y, r, r, sub=True))
    for x, y, r in ((0.42, -0.66, 0.29), (0.80, -0.56, 0.27), (1.02, -0.36, 0.19)):
        fr.append(_e(x, y, r, r, sub=True, face=True))
    _shapes(f, fr, [_e(-0.92, 0.55, 0.30, 0.28, sub=True)])
    return steps


def pepper_hair(f, steps):
    """A round bob, one curl on the cheek."""
    _shapes(f, [_e(-0.10, -0.28, 1.12, 0.90), _p([(-1.12, -0.3), (-1.20, 0.52), (-0.92, 0.80), (-0.50, 0.74), (-0.22, 0.50), (-0.16, -0.3)], sub=True),
                _p([(-0.2, -1.0), (1.02, -0.66), (1.02, -0.26), (0.80, -0.34), (0.52, -0.22), (0.22, -0.38), (-0.05, -0.2)], face=True)], hl=-0.36)
    return steps


def tail_of_hair(f, steps):
    """The tumbler's horse tail: a long wave that swings after her, tied with cream ribbon."""
    _shapes(f, [_e(-0.06, -0.31, 1.03, 0.82), _p(FRINGE, face=True), _p([(-0.34, 0.0), (-0.12, 0.46), (-0.08, -0.05)], sub=True)])

    def draw():
        hm = f.L.hair
        d = f.drag('hair', 1.5)
        a = f.H((-0.92, -0.56))
        R = f.R
        pts = [a, add(a, (-0.75 * R + d[0] * 0.3, -0.10 * R + d[1] * 0.3)), add(a, (-1.25 * R + d[0] * 0.7, 0.55 * R + d[1] * 0.6)),
               add(a, (-1.20 * R + d[0], 1.25 * R + d[1] * 0.9)), add(a, (-1.55 * R + d[0] * 1.3, 1.80 * R + d[1] * 1.1))]
        pts = [p if p[1] < 1.0 else (p[0] - 0.7 * (p[1] - 1.0), 1.0 + 0.12 * (p[1] - 1.0)) for p in pts]
        c = catmull(pts, False, 5)
        w = [R * float(np.interp(i / (len(c) - 1), [0, 0.25, 0.6, 1], [0.16, 0.34, 0.30, 0.04])) for i in range(len(c))]
        g = f.cv.group()
        g.fill(g.mask(polys=[ribbon(c, w)]), hm, shade=0.7, hi=0.35)
        g.line([add(p, (0.25, 0.3)) for p in c[3:-3]], 0.7, hm.shadow, 0.9)
        g.line([add(p, (-0.5, -0.7)) for p in c[5:-7]], 0.7, hm.light, 0.9)
        g.commit()
        bow_of(f, add(a, (-0.8, -0.5)), 1.7, Mat(hexc(CREAM)), ang=0.9)
    return insert(steps, 'back_hair', 'horse_tail', draw)


# ============================================================================= striped cloth

def stripes(x, period, w=0.5, off=0.0):
    return ((x / period + off) % 1.0) < w


def blazer(f, J_, jm):
    """The barker's blazer: broad stripes, piped edges, brass buttons, a silk handkerchief and a carnation."""
    s, b, L = f.s, f.b, f.L
    g = f.cv.group(occlude=0.3)
    dx, dy = f.drag('hem', 1.0)
    e = 0.55
    body = g.mask(polys=[f.torso_points(expand=e)]) * g.mask(polys=[f.halfplane(add(s.hip, mul(s.up, 1.4)), s.up)])
    hw, hf = b['hip'] + 0.9, b['hip'] + b['belly'] + 0.3
    tail = [hp(f, 3.2, -b['waist'] - 0.5), hp(f, 3.2, b['waist'] * 0.55), add(add(s.hip, mul(s.pfwd, hf * 0.42)), add(mul(s.pup, -3.0), (dx * 0.4, 0))),
            add(add(s.hip, mul(s.pfwd, -0.6)), add(mul(s.pup, -4.6), (dx * 0.7, dy * 0.3))),
            add(add(s.hip, mul(s.pfwd, -hw - 0.7)), add(mul(s.pup, -4.8), (dx, dy * 0.5)))]
    m = np.maximum(body, g.mask(polys=[catmull(tail[:2], False, 1) + tail[2:]]))
    u, v = uv(f)
    front = b['chest'] * 0.30 + np.clip(u - 5.5, 0, 20) * 0.02 + np.clip(4.2 - u, 0, 9) * 0.16
    m = m * (v < front + np.where(u > 11, (11 - u) * 0.30, 0))
    g.fill(m, jm, shade=1.1, hi=0.45)
    tint(g.img_col, stripes(v + 0.02 * (u - 6) ** 2 * 0.1, 2.5, 0.5, 0.1) * m, cream, sky)
    edge = (v > front - 0.55 + np.where(u > 11, (11 - u) * 0.30, 0)) & (m > 0.5)
    g.paint_flat(edge * 1.0, deep)
    # lapel: a cream flap turned back over the stripes
    lap = [at(f, -0.5, 0.2), at(f, 1.2, b['chest'] * 0.62), at(f, 5.6, b['chest'] * 0.34), at(f, 3.6, -0.5), at(f, 2.9, 0.4), at(f, 2.2, -0.9)]
    lm = Mat(hexc(CREAM))
    g.fill(g.mask(polys=[lap]) * (g.img_a > 0.5), lm, shade=0.35, hi=0.2)
    g.line(lap + [lap[0]], 0.8, Mat(deep).shadow, 1.0)
    # pocket and handkerchief, side pocket flap, back seam
    p = at(f, 5.6, -1.9)
    q = [add(p, add(mul(s.fwd, x), mul(s.up, y))) for x, y in ((-1.3, 0.2), (-0.7, 1.5), (0.0, 0.7), (0.6, 1.6), (1.2, 0.2))]
    g.paint_flat(g.mask(polys=[q]) * (g.img_a > 0.5), coral)
    g.line([add(p, mul(s.fwd, -1.4)), add(p, mul(s.fwd, 1.3))], 1.0, Mat(deep).shadow, 1.0)
    fl = hp(f, 0.6, -1.2)
    g.line([add(fl, mul(s.fwd, -1.7)), add(fl, mul(s.fwd, 1.5)), add(add(fl, mul(s.fwd, 1.4)), mul(s.up, -1.1)),
            add(add(fl, mul(s.fwd, -1.6)), mul(s.up, -1.1))], 0.8, Mat(deep).shadow, 0.95)
    for k in (7.4, 10.2):
        c = at(f, k, b['chest'] * 0.30 - 1.5)
        g.dot(c[0], c[1], 0.62, GOLD.shadow)
        g.dot(c[0] - 0.08, c[1] - 0.1, 0.46, GOLD.base)
        g.dot(c[0] - 0.2, c[1] - 0.25, 0.18, GOLD.light)
    c = at(f, 2.7, 0.75)
    for a in np.linspace(0, 2 * math.pi, 6)[:-1]:
        g.dot(c[0] + 0.55 * math.cos(a), c[1] + 0.55 * math.sin(a), 0.42, coral)
    g.dot(c[0], c[1], 0.36, (255, 176, 150))
    g.commit()


def blazer_sleeves(f, steps):
    def ex(name, cov):
        sh, el, wr, r0, r1, r2 = arm_of(f, arm_side(name))
        end = lerp(el, wr, 0.70)
        _, l_, m = limb(f, [sh, el, end], [r0 + 1.2, r1 + 1.2, r2 + 1.5])
        s2, _, _ = limb(f, [sh, el, wr], [r0, r1, r2])
        lim = math.dist(sh, el) + math.dist(el, end)
        tint(f.cv.col, cov & m & (s2 < lim) & stripes(l_, 2.3, 0.5, 0.28), cream, sky)
        far = arm_side(name) == 'f'
        c0, c1 = lerp(el, wr, 0.74), lerp(el, wr, 0.92)
        band(f, c0, c1, r2 + 0.95, r2 + 0.85, f._far(Mat(deep), far), shade=0.5, hi=0.3)
        g = f.cv.group(inner_line=False)
        n = perp(norm(sub(wr, el)))
        for k in (-0.35, 0.45):
            p = add(lerp(c0, c1, 0.5), mul(n, k * r2))
            g.dot(p[0], p[1], 0.3, GOLD.base)
        g.commit()
    return after(steps, ('arm_n', 'arm_f'), ex)(f)


def _jersey(period, w=0.5, bow=0.9):
    """Hoops round the body and the sleeves."""
    def wfn(f, steps):
        def ex(name, cov):
            if name == 'torso':
                u, v = uv(f)
                tint(f.cv.col, cov & stripes(u + bow * (v / f.b['chest']) ** 2, period, w, 0.42), cream, sky)
                return
            sh, el, wr, r0, r1, r2 = arm_of(f, arm_side(name))
            t, l_, m = limb(f, [sh, el, wr], [r0 + 1.4, r1 + 1.4, r2 + 1.4])
            ua = math.dist(sh, el)
            lim = ua * 0.60 if f.L.sleeves == 'short' else ua + math.dist(el, wr) * 0.33
            tint(f.cv.col, cov & (t < lim) & m & stripes(t - 0.6 * (l_ / r0) ** 2, period * 0.92, w, 0.3), cream, sky)
        return after(steps, ('torso', 'arm_n', 'arm_f'), ex)(f)
    return wfn


def pin_sleeves(f, steps):
    """The board man's shirt: thin blue stripes."""
    def ex(name, cov):
        if name == 'torso':
            _, v = uv(f)
            tint(f.cv.col, cov & stripes(v, 1.55, 0.36), cream, sky)
            return
        sh, el, wr, r0, r1, r2 = arm_of(f, arm_side(name))
        end = lerp(el, wr, 0.72)
        t, l_, m = limb(f, [sh, el, wr], [r0 + 1, r1 + 1, r2 + 1])
        tint(f.cv.col, cov & m & (t < math.dist(sh, el) + math.dist(el, end)) & stripes(l_, 1.55, 0.36), cream, sky)
    return after(steps, ('torso', 'arm_n', 'arm_f'), ex)(f)


def leg_parts(f, name):
    return ('f',) if name == 'leg_f' else ('n',)


def side_stripe(f, steps):
    """A stripe down the outside of the trousers."""
    base = f.L.pants.base
    dst = {'strands_brawler': sky, 'strands_blocker': cream, 'birdie': cream}[f.L.spec['id']]
    up = max(dst) > max(base) or sum(dst) > sum(base)

    def ex(name, cov):
        for side in leg_parts(f, name):
            hj, kn, an, r0, r1, r2 = leg_of(f, side)
            t, l_, m = limb(f, [hj, kn, an], [r0, r1, r2])
            a, c = add(hj, mul(sub(an, hj), 0.0)), an
            k = 0.62 * f.b['limb'] ** 0.5
            zone = cov & m & (np.abs(l_ + 0.15) < k) & (t < math.dist(hj, kn) + math.dist(kn, an) - 0.6) & (t > -1.5)
            col = f._far(Mat(dst), side == 'f').base
            if up:                                         # lighter than the cloth: painted, the ink stays
                ink = f.cv.col.mean(axis=2) < 0.24
                f.cv.col[zone & ~ink] = np.array(col, np.float32) / 255.0
            else:
                tint(f.cv.col, zone, base, dst)
    return after(steps, ('leg_f', 'lower'), ex)(f)


def check_legs(f, steps):
    """The juggler's trousers: big blue checks."""
    def ex(name, cov):
        hj, kn, an, r0, r1, r2 = leg_of(f, leg_parts(f, name)[0])
        t, l_, m = limb(f, [hj, kn, an], [r0 + 0.3, r1 + 0.3, r2 + 0.3])
        z = cov & m & (t < math.dist(hj, kn) + math.dist(kn, an) - 0.3)
        a, c = stripes(t, 3.4, 0.5), stripes(l_ + 0.85, 3.4, 0.5)
        half = tuple((x + y) / 2 for x, y in zip(sky, cream))
        base = f.L.pants.base
        tint(f.cv.col, z & (a ^ c), base, half)
        tint(f.cv.col, z & a & c, base, sky)
        if name == 'lower':
            u, v = uv(f, f.s.hip, f.s.pup)
            z = cov & ~m & (u < 2.6) & (u > -1.6)
            a, c = stripes(u, 3.4, 0.5), stripes(v + 0.85, 3.4, 0.5)
            tint(f.cv.col, z & (a ^ c), base, half)
            tint(f.cv.col, z & a & c, base, sky)
    return after(steps, ('leg_f', 'lower'), ex)(f)


def spectators(f, steps):
    """Two-tone shoes: brown caps on cream leather."""
    def ex(name, cov):
        side = leg_parts(f, name)[0]
        s = f.s
        an, toe = (s.ank_n, s.toe_n) if side == 'n' else (s.ank_f, s.toe_f)
        X, Y = xy(f.cv)
        a, fs = math.radians(toe), f.b['foot']
        dx, dy = (X - an[0]) / fs, (Y - an[1]) / fs
        x, y = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
        z = cov & (y > -1.3) & (y < 2.4) & (x > -2.4) & (x < 5.2) & ((x > 2.5) | ((x < -0.1) & (y > 0.0 + x * 0.4)))
        _, _, leg = limb(f, [s.knee_n if side == 'n' else s.knee_f, an], [1.0, 1.0])
        tint(f.cv.col, z & ~leg, f.L.shoe.base, (176, 88, 46))
    return after(steps, ('leg_f', 'lower'), ex)(f)


# ============================================================================= tumbler

def leotard(f, steps):
    """The leotard ends in short legs over the tights; a big cream star on the chest, dots round it."""
    def trunk(side):
        s = f.s
        hj, kn, an, r0, r1, r2 = leg_of(f, side)
        end = lerp(hj, kn, 0.40)
        m = f._far(f.L.shirt, side == 'f')
        g = f.cv.group(inner_line=False)
        ps = [seg_quad(hj, end, r0 + 0.25, r0 * 0.86 + 0.25)]
        mask = g.mask(polys=ps, circles=[(hj[0], hj[1], r0 + 0.25)])
        if side == 'n':
            mask = np.maximum(mask, tors(f, g, -4.0, 3.4, 0.15))
        g.fill(mask, m, shade=1.1, hi=0.4)
        n = perp(norm(sub(kn, hj)))
        g.line([add(end, mul(n, r0 + 1)), add(end, mul(n, -r0 - 1))], 2.2, f._far(Mat(hexc(CREAM)), side == 'f').base, 1.0)
        g.line([add(end, mul(n, r0 + 1)), add(end, mul(n, -r0 - 1))], 0.7, m.ink, 1.0)
        g.commit()

    def star():
        s = f.s
        c = at(f, 5.4, f.b['chest'] * 0.30)
        g = f.cv.group(inner_line=False)
        a0 = math.atan2(s.up[1], s.up[0])
        pts = []
        for i in range(10):
            r = 2.45 if i % 2 == 0 else 1.05
            pts.append((c[0] + r * math.cos(a0 + i * math.pi / 5) * 0.92, c[1] + r * math.sin(a0 + i * math.pi / 5)))
        g.paint_flat(g.mask(polys=[[add(p, (0.28, 0.32)) for p in pts]]), f.L.shirt.shadow)
        g.paint_flat(g.mask(polys=[pts]), hexc(CREAM))
        g.line([c, pts[0]], 0.6, hexc('#d8b878'), 0.8)
        g.line([c, pts[4]], 0.6, hexc('#d8b878'), 0.8)
        g.line([c, pts[6]], 0.6, hexc('#d8b878'), 0.8)
        # side seam and a cream yoke
        g.line(catmull([at(f, 2.6, -f.b['back'] * 0.5), at(f, 7.0, -f.b['waist'] * 0.55), hp(f, 2.6, -f.b['waist'] * 0.5)], False, 4), 0.7,
               f.L.shirt.shadow, 0.95)
        g.img_a *= f.cv.a > 0.5
        g.commit()
    steps = insert(steps, 'leg_f', 'trunk_f', lambda: trunk('f'))
    steps = insert(steps, 'lower', 'trunk_n', lambda: trunk('n'))
    return insert(steps, 'torso', 'star', star)


def cuffs(f, steps):
    def ex(name, cov):
        far = arm_side(name) == 'f'
        sh, el, wr, r0, r1, r2 = arm_of(f, arm_side(name))
        band(f, lerp(el, wr, 0.66), lerp(el, wr, 0.90), r2 + 0.95, r2 + 0.8, f._far(Mat(hexc(CREAM)), far), lines=1)
    return after(steps, ('arm_n', 'arm_f'), ex)(f)


def sash(f, steps):
    """A coral sash, knotted at the back hip, both ends flying."""
    m = Mat(coral)

    def tails():
        d = f.drag('hem', 1.6)
        d2 = f.drag('tails', 0.5)
        k = hp(f, 1.6, -f.b['waist'] - 0.2)
        for ln, w0, ph in ((9.0, 1.25, 0.0), (7.0, 1.1, 1.0)):
            pts = [k, add(k, (-2.0 + d[0] * 0.4 - ph, 2.2 + d[1] * 0.3 - ph * 0.6)), add(k, (-2.7 + d[0] + d2[0] * 0.3 - ph * 1.5, ln * 0.62 + d[1] * 0.6)),
                   add(k, (-4.2 + d[0] * 1.4 + d2[0] * 0.6 - ph * 1.6, ln + d[1]))]
            pts = [p if p[1] < 1.0 else (p[0] - 0.6 * (p[1] - 1.0), 1.0 + 0.12 * (p[1] - 1.0)) for p in pts]
            c = catmull(pts, False, 5)
            g = f.cv.group()
            g.fill(g.mask(polys=[ribbon(c, [w0 * (0.55 + 0.6 * i / len(c)) for i in range(len(c))])]), m, shade=0.5, hi=0.3)
            g.line(c[3:-2], 0.6, m.shadow, 0.9)
            g.commit()

    def belt():
        g = f.cv.group()
        g.fill(tors(f, g, 0.7, 4.0, 0.45, 0.5), m, shade=0.8, hi=0.4)
        for k in (1.7, 2.8):
            g.line([hp(f, k + 0.7, -f.b['waist'] - 1), hp(f, k - 0.3, 0.0), hp(f, k + 0.3, f.b['waist'] + 1)], 0.7, m.shadow, 0.95)
        g.commit()
        bow_of(f, hp(f, 1.9, -f.b['waist'] + 0.2), 1.7, m, ang=1.2)
    steps = insert(steps, 'leg_f', 'sash_tails', tails, before=True)
    return insert(steps, 'outerwear', 'sash', belt)


def back_boater(f, steps):
    """Her boater hangs on her back by its ribbon; for the bow it is in her hand."""
    def draw():
        if f.s.pose.get('hat_off'):
            return
        s = f.s
        d = f.drag('hem', 0.7)
        a = math.atan2(s.up[1], s.up[0]) + math.radians(6) + d[0] * 0.03
        c = add(at(f, 3.6, -f.b['back'] - 0.5), (d[0] * 0.2, d[1] * 0.2))
        kk = f.R * 0.80
        straw_hat(f, lambda x, y: add(c, rot((x * kk, y * kk), a)), kk, cloth(STRAW), open_=0.0)

    def string():
        if f.s.pose.get('hat_off'):
            return
        g = overlay(f)
        g.line(catmull([at(f, 1.0, -f.b['back'] * 0.9), at(f, -0.3, -0.5), at(f, 1.6, f.b['chest'] * 0.4)], False, 5), 1.0, deep, 1.0)
        g.img_a *= f.cv.a > 0.5
        g.commit()
    steps = insert(steps, 'back_hair', 'boater_b', draw, before=True)
    return insert(steps, 'outerwear', 'string', string)


# ============================================================================= sandwich boards

FONT = {'T': [[(0, 0), (1, 0)], [(0.5, 0), (0.5, 1)]], 'H': [[(0.05, 0), (0.05, 1)], [(0.95, 0), (0.95, 1)], [(0.05, 0.5), (0.95, 0.5)]],
        'I': [[(0.5, 0), (0.5, 1)], [(0.22, 0), (0.78, 0)], [(0.22, 1), (0.78, 1)]],
        'S': [[(0.95, 0.12), (0.6, 0), (0.15, 0.08), (0.1, 0.35), (0.85, 0.62), (0.9, 0.9), (0.45, 1), (0.05, 0.88)]],
        'W': [[(0, 0), (0.22, 1), (0.5, 0.35), (0.78, 1), (1, 0)]], 'A': [[(0.02, 1), (0.5, 0), (0.98, 1)], [(0.22, 0.66), (0.78, 0.66)]],
        'Y': [[(0, 0), (0.5, 0.5), (1, 0)], [(0.5, 0.5), (0.5, 1)]], 'N': [[(0.05, 1), (0.05, 0), (0.95, 1), (0.95, 0)]],
        'O': [[(0.5, 0), (0.95, 0.25), (0.95, 0.75), (0.5, 1), (0.05, 0.75), (0.05, 0.25), (0.5, 0)]]}


def boards(f, steps):
    """THIS WAY before him, NO, THIS WAY behind him: written from top to bottom, so it can be read whichever way he faces (only the S
    and the N turn round, as hand-lettered ones do)."""
    s, b = f.s, f.b
    up = s.pose.get('board_up', 0.0)
    ln = s.lean
    k = min(1.0, max(0.0, (ln - 66.0) / 24.0 if ln > 0 else (-ln - 26.0) / 34.0))       # they hang; only when he falls they fall with him
    d = f.drag('hem', 1.0)

    def plank(corners, thick, word, arrow, tilt):
        """corners: top left, top right, bottom right, bottom left, from the neck base, y down."""
        a = math.radians(ln * (0.30 + 0.70 * k) + tilt)
        W = [add(s.neck_base, rot(c, a)) for c in corners]
        low = max(p[1] for p in W) - 1.6                # when he ducks they stand on the floor and ride up on him
        if low > 0:
            W = [(x, y - min(low, 6.0)) for x, y in W]
        g = f.cv.group(occlude=0.3)
        wood = [add(p, rot(thick, a)) for p in W]
        g.fill(g.mask(polys=[[W[0], W[1], wood[1], wood[2], wood[3], W[3]], wood, W]), WOOD, shade=0.4, hi=0.0)
        paint = Mat(hexc('#fff3cf'), hexc('#dcb98c'), hexc('#fffbe8'))
        m = g.fill(g.mask(polys=[W]), paint, shade=0.55, hi=0.35)

        def Q(x, y):
            t, l_ = lerp(W[0], W[1], x), lerp(W[3], W[2], x)
            return lerp(t, l_, y)
        g.line([Q(0.08, 0.03), Q(0.92, 0.03), Q(0.92, 0.97), Q(0.08, 0.97)], 1.2, deep, 1.0, closed=True)
        rows = [(ch, 0.27, 0.46) for ch in word]
        n = len(rows) + 1.0
        lw = 0.62
        for i, (ch, x0, w) in enumerate(rows):
            y0 = 0.075 + 0.87 * (i + (0.25 if i > 3 else 0.0) + (0.0 if arrow else 1.0)) / n
            h = 0.87 / n * 0.76
            jig = 0.03 * (i % 3 - 1)
            for st in FONT[ch]:
                g.paint_flat(g.mask(lines=[([Q(x0 + jig + w * x, y0 + h * y) for x, y in st], lw)]) * m, (30, 74, 146))
        if arrow:
            ya = 0.075 + 0.87 * (n - 0.42) / n
            g.paint_flat(g.mask(lines=[([Q(0.20, ya), Q(0.80, ya)], lw * 1.15), ([Q(0.56, ya - 0.035), Q(0.82, ya), Q(0.56, ya + 0.035)], lw)]) * m, coral)
        else:                                           # NO, in red, side by side
            for ch, x0 in (('N', 0.16), ('O', 0.55)):
                for st in FONT[ch]:
                    g.paint_flat(g.mask(lines=[([Q(x0 + 0.29 * x, 0.075 + 0.87 / n * 0.80 * y) for x, y in st], lw * 1.1)]) * m, coral)
        g.commit()
        return W

    c, bk = b['chest'], b['back']

    def front():
        lift = -13.0 * up
        x0, x1 = 0.6 - 3.4 * up, c + 4.6 + 2.0 * up
        plank([(x0, 0.6 + lift), (x1, -0.2 + lift), (x1 + 1.5 - up, 24.6 + lift), (x0 + 1.3 - up, 25.6 + lift)], (0.75, 0.2), 'THISWAY', 1, d[0] * 0.8)

    def back():
        q = 5.2 * k if ln < 0 else 0.0                  # he lies on it
        plank([(-bk - 4.8 + q, -0.4), (-bk + 1.4 + q, 0.6), (-bk + 0.2 + q, 25.4), (-bk - 6.4 + q * 1.2, 24.4)], (-0.75, 0.15), 'THISWAY', 0, d[0] * 1.2)

    def straps():
        g = f.cv.group()
        m = LEATHER
        for v0, v1 in ((-bk - 0.6, c + 0.6), (-bk + 1.2, 1.9)):
            pts = catmull([at(f, 1.9, v0), at(f, -0.1, -bk * 0.35), at(f, 0.0, 0.6), at(f, 1.7 - (8 * up if v1 < 2 else 5 * up), v1)], False, 5)
            g.fill(g.mask(polys=[ribbon(pts, 0.62)]), m, shade=0.25, hi=0.2)
        g.commit()
    steps = insert(steps, 'back_hair', 'board_b', back, before=True)
    steps = insert(steps, 'outerwear', 'straps', straps)
    order = [n for n, _ in steps]
    if up > 0:                                          # before everything but the hands
        arm = dict(steps)['arm_n']
        steps = [(n, g) for n, g in steps if n != 'arm_n']
        i = [n for n, _ in steps].index('whiskers')
        steps[i + 1:i + 1] = [('board_f', front), ('arm_n', arm)]
        return steps
    return insert(steps, 'arm_n' if order.index('arm_n') > order.index('extras') else 'head', 'board_f', front, before=True)


# ============================================================================= Little Ed

def short_jersey(f, steps):
    """The jersey is a size too small: it ends early, a white undershirt shows, two buttons have a hard time at the shoulder."""
    def draw():
        g = f.cv.group()
        m = Mat(white)
        g.fill(tors(f, g, 0.4, 4.6, 0.05, -0.5), m, shade=1.2, hi=0.0)
        for k in range(-3, 4):
            g.line([hp(f, 0.6, k * 1.9), hp(f, 4.2, k * 1.9 + 0.2)], 0.5, m.shadow, 0.8)
        u, v = uv(f, f.s.hip)
        h = -u - 0.5 * (v / f.b['chest']) ** 2
        g.paint_flat(((h > 3.7) & (h < 4.6) & (g.img_a > 0.5)) * 1.0, deep)
        g.commit()
        g = overlay(f)
        # strained folds from the arm hole
        for a, c in (((3.4, 1.2), (4.6, 4.2)), ((5.0, 0.4), (6.0, 4.0)), ((7.4, -1.6), (8.2, 2.4))):
            g.line([at(f, *a), at(f, *c)], 0.8, f.L.shirt.shadow, 0.9)
        g.commit()
    return insert(steps, 'torso', 'undershirt', draw)


def braces(f, steps):
    """Braces with brass clips, and high trousers they hold."""
    m = Mat(coral)

    def draw():
        b = f.b
        g = f.cv.group()
        for v, w in ((b['chest'] * 0.66, 0.85), (-b['back'] * 0.10, 0.95)):
            c = catmull([at(f, 0.6, v * 0.5), at(f, 5.0, v * 1.02), at(f, 9.5, v * 1.08 + 0.3), hp(f, 2.2, v * 1.0)], False, 5)
            g.fill(g.mask(polys=[ribbon(c, w)]), m, shade=0.3, hi=0.25)
            g.line(c, 0.6, hexc('#ffd2b0'), 0.9)
            p = hp(f, 2.4, v)
            g.fill(g.mask(polys=[[add(p, add(mul(f.s.fwd, x), mul(f.s.up, y))) for x, y in ((-1.0, -0.9), (1.0, -0.9), (1.0, 0.9), (-1.0, 0.9))]]), GOLD, shade=0.4,
                   hi=0.3)
        g.commit()
    return insert(steps, 'outerwear', 'braces', draw)


# ============================================================================= mallet girl

def dungarees(f, steps):
    """Cream dungarees: a bib with a big pocket and a pencil, brass buttons, sky blue stitching, turn-ups, a star sewn on the knee."""
    L, b, s = f.L, f.b, f.s
    m = L.overalls
    stitch = deep

    def bib():
        g = f.cv.group()
        c = b['chest']
        pts = [at(f, 4.2, c + 0.5), at(f, 4.4, -0.9), hp(f, 4.6, -b['waist'] * 0.55), hp(f, 3.2, -b['waist'] - 0.8), hp(f, 0.6, -b['waist'] - 0.8),
               hp(f, 0.6, b['waist'] + 0.8), hp(f, 4.0, b['waist'] + 0.7)]
        tm = g.mask(polys=[f.torso_points(expand=0.35)])
        g.fill(g.mask(polys=[pts]) * tm, m, shade=0.9, hi=0.35)
        g.line([at(f, 4.9, c - 0.3), at(f, 5.0, -0.5), hp(f, 4.4, -b['waist'] * 0.40)], 0.7, stitch, 0.95)
        g.line([hp(f, 2.9, -b['waist'] - 1), hp(f, 2.5, 0), hp(f, 2.8, b['waist'] + 1)], 0.8, m.shadow, 1.0)
        q = [at(f, 6.0, 0.4), at(f, 5.9, c - 0.5), at(f, 8.7, c - 0.8), at(f, 8.9, 0.7)]
        g.line(q, 0.8, stitch, 0.95, closed=True)
        g.line([at(f, 5.2, 2.0), at(f, 7.4, 1.7)], 1.3, coral, 1.0)
        for a, z in (((-0.1, -0.2), (4.9, -0.1)), ((0.2, 1.5), (4.8, c - 0.7))):
            x = [at(f, *a), at(f, *z)]
            g.fill(g.mask(polys=[seg_quad(x[0], x[1], 0.75, 0.75)]), m, shade=0.3, hi=0.2)
            g.dot(*x[1], 0.62, GOLD.shadow)
            g.dot(x[1][0] - 0.05, x[1][1] - 0.08, 0.48, GOLD.base)
            g.dot(x[1][0] - 0.18, x[1][1] - 0.2, 0.18, GOLD.light)
        g.dot(*hp(f, 2.2, -b['waist'] * 0.55), 0.5, GOLD.base)
        g.commit()
    f.overall_bib = bib

    def ex(name, cov):
        side = leg_parts(f, name)[0]
        far = side == 'f'
        hj, kn, an, r0, r1, r2 = leg_of(f, side)
        a = lerp(kn, an, 0.62)
        band(f, a, lerp(kn, an, 0.96), r2 + 0.75, r2 + 0.65, f._far(Mat(sky), far), lines=1)
        g = overlay(f)
        n = perp(norm(sub(kn, hj)))
        k = add(lerp(hj, kn, 0.86), mul(n, 0.1))
        if not far:
            g.line([add(lerp(hj, kn, 0.05), mul(n, r0 * 0.35)), add(lerp(hj, kn, 0.45), mul(n, r0 * 0.42))], 0.7, stitch, 0.9)
            sq = [add(k, rot((x, y), 0.25)) for x, y in ((-1.6, -1.6), (1.6, -1.6), (1.6, 1.6), (-1.6, 1.6))]
            g.paint_flat(g.mask(polys=[sq]), coral)
            for i in range(4):
                p, q = sq[i], sq[(i + 1) % 4]
                for t in (0.15, 0.5, 0.85):
                    c = lerp(p, q, t)
                    g.dot(c[0], c[1], 0.17, white)
        g.img_a *= f.cv.a > 0.5
        g.commit()
    return after(steps, ('leg_f', 'lower'), ex)(f)


# ============================================================================= juggler

def waistcoat(f, J_, jm):
    """Sky blue waistcoat, dark back, points at the bottom, brass buttons, a watch chain."""
    s, b = f.s, f.b
    g = f.cv.group(occlude=0.3)
    c = b['chest']
    m = g.mask(polys=[f.torso_points(expand=0.35)])
    u, v = uv(f)
    ln = s.b['torso']
    hem = ln - 0.4 + np.clip(v, 0, 9) * 0.45
    neck = c * 0.05 + np.clip(u - 1.0, 0, 5.0) * 0.55
    z = (m > 0.5) & (u < hem) & (u > 0.2) & ((v < neck) | (u > 6.2)) & ~((u < 4.6) & (v < -b['back'] * 0.86))
    g.fill(z * 1.0, jm, shade=1.0, hi=0.4)
    tint(g.img_col, z & stripes(v, 1.9, 0.26, 0.5), sky, deep)
    g.paint_flat((z & (v < -b['back'] * 0.42)) * 1.0, Mat(deep).shadow, 0.62)
    x = c * 0.05 + 2.8
    g.line([at(f, 0.9, 0.3), at(f, 6.2, x), at(f, ln + 0.6, x - 0.6)], 1.0, jm.ink, 1.0)
    for i in range(4):
        p = at(f, 6.6 + i * 1.95, x - 1.0)
        g.dot(p[0], p[1], 0.52, GOLD.shadow)
        g.dot(p[0] - 0.06, p[1] - 0.08, 0.38, GOLD.light)
    p = [at(f, 9.6, x - 1.1), at(f, 10.7, 0.3), at(f, 9.4, -1.5)]
    g.line(catmull(p, False, 5), 0.9, GOLD.base, 1.0)
    g.line([at(f, 9.3, -2.4), at(f, 9.4, -0.6)], 1.0, jm.ink, 1.0)
    g.commit()


def garters(f, steps):
    def ex(name, cov):
        far = arm_side(name) == 'f'
        sh, el, wr, r0, r1, r2 = arm_of(f, arm_side(name))
        band(f, lerp(sh, el, 0.56), lerp(sh, el, 0.76), r0 + 0.55, r0 * 0.92 + 0.55, f._far(Mat(coral), far), lines=1, hi=0.3)
    return after(steps, ('arm_n', 'arm_f'), ex)(f)


def bottles(f, steps):
    """Two milk bottles stuck in the belt behind his hip."""
    def one(c, a, far):
        def T(x, y):
            return add(c, rot((x, y), a))
        glass = Mat((250, 252, 255), (178, 204, 232), (255, 255, 255))
        glass = f._far(glass, far)
        g = f.cv.group()
        body = catmull([T(-1.55, 3.4), T(-1.6, -0.6), T(-1.25, -1.9), T(-0.80, -2.8), T(-0.80, -4.4), T(0.80, -4.4), T(0.80, -2.8), T(1.25, -1.9), T(1.6, -0.6), T(1.55, 3.4)],
                       True, 3)
        g.fill(g.mask(polys=[body]), glass, shade=0.7, hi=0.0)
        g.line([T(-0.95, 2.4), T(-0.95, -0.6), T(-0.5, -1.9)], 0.9, white, 1.0)
        g.fill(g.mask(polys=[[T(-1.0, -5.3), T(1.0, -5.3), T(1.05, -4.0), T(-1.05, -4.0)]]), Mat(coral), shade=0.2, hi=0.2)
        g.line([T(-1.5, 0.7), T(1.5, 0.7)], 1.3, sky, 1.0)
        g.commit()

    def draw():
        s = f.s
        lean = math.radians(s.lean * 0.6)
        d = f.drag('hem', 0.05)[0]
        one(hp(f, 3.4, -f.b['waist'] - 2.2), lean - 0.85 + d, True)
        one(hp(f, 3.0, -f.b['waist'] + 0.5), lean - 0.42 + d, False)
        g = f.cv.group()
        g.fill(tors(f, g, 0.3, 2.3, 0.5, 0.3), LEATHER, shade=0.4, hi=0.3)
        p = hp(f, 1.2, f.b['waist'] * 0.72)
        g.fill(g.mask(polys=[[add(p, x) for x in ((-1.0, -1.0), (0.9, -1.0), (0.9, 1.0), (-1.0, 1.0))]]), GOLD, shade=0.3, hi=0.3)
        g.commit()
    return insert(steps, 'outerwear', 'bottles', draw, before=True)


# ============================================================================= Birdie

def medal_belt(f, steps):
    """The belt of the strongest woman on the coast: a hand wide, gold edges, a plate in front and a medal for every other summer."""
    def draw():
        s, b = f.s, f.b
        g = f.cv.group(occlude=0.35)
        w = b['waist'] + b['belly']
        g.fill(tors(f, g, 0.2, 5.8, 0.65, 0.7), Mat(hexc('#c8443a'), hexc('#7e2440'), hexc('#f07c5c')), shade=0.9, hi=0.35)
        u, v = uv(f, s.hip)
        h = -u + 0.7 * (v / b['chest']) ** 2
        for lo, hi in ((0.2, 0.75), (5.3, 5.8)):
            g.paint_flat(((h > lo) & (h < hi) & (g.img_a > 0.5)) * 1.0, GOLD.base)
        g.commit()

        def medal(x, y, r, rib):
            c = hp(f, y - 0.7 * (x / b['chest']) ** 2, x)
            t = add(c, mul(s.up, r + 1.0))
            g = f.cv.group(line_tx=0.8)
            g.fill(g.mask(polys=[[add(t, mul(s.fwd, -0.9)), add(t, mul(s.fwd, 0.9)), add(c, mul(s.fwd, 0.5)), add(c, mul(s.fwd, -0.5))]]), Mat(rib), shade=0.2, hi=0.0)
            g.fill(g.mask(circles=[(c[0], c[1], r)]), GOLD, shade=0.35 * r, hi=0.28 * r)
            g.line(ellipse_pts(c[0], c[1], r * 0.58, r * 0.58, 0, 14), 0.6, GOLD.shadow, 0.9, closed=True)
            g.commit()
        for x, rib in ((-w * 0.72, sky), (-w * 0.16, sky)):
            medal(x, 2.4, 1.7, rib)
        # the plate
        c = hp(f, 3.0, w * 0.56)
        g = f.cv.group()
        a = math.atan2(s.fwd[1], s.fwd[0])
        g.fill(g.mask(polys=[ellipse_pts(c[0], c[1], 2.5, 3.1, a, 28)]), GOLD, shade=0.8, hi=0.5)
        g.line(ellipse_pts(c[0], c[1], 1.8, 2.35, a, 24), 0.7, GOLD.shadow, 1.0, closed=True)
        n = [(-1.1, -0.35), (1.1, -0.35)]
        for y in (-0.55, 0.55):                         # a dumbbell on it
            g.dot(*add(c, rot((y * 1.9, 0), a)), 0.62, GOLD.shadow)
        g.line([add(c, rot((-0.9, 0), a)), add(c, rot((0.9, 0), a))], 1.0, GOLD.shadow, 1.0)
        g.dot(*add(c, rot((-0.9, -1.6), a)), 0.32, white)
        g.commit()
    return insert(steps, 'outerwear', 'medal_belt', draw)


def bandages(f, steps):
    def ex(name, cov):
        far = arm_side(name) == 'f'
        sh, el, wr, r0, r1, r2 = arm_of(f, arm_side(name))
        band(f, lerp(el, wr, 0.46), lerp(el, wr, 1.02), 1.62 * f.b['limb'] + 0.35, r2 + 0.45, f._far(Mat(hexc('#fff6e2')), far), lines=3, slant=0.45, shade=0.8)
    return after(steps, ('arm_n', 'arm_f'), ex)(f)


def neckerchief(f, steps):
    """A coral kerchief with white dots, knotted at the side of the neck."""
    m = Mat(coral)

    def draw():
        c = f.b['chest']
        g = f.cv.group()
        pts = [at(f, 0.3, -c * 0.62), at(f, -0.9, 0.0), at(f, 0.2, c * 0.60), at(f, 3.1, c * 0.42), at(f, 2.0, -c * 0.1)]
        g.fill(g.mask(polys=[catmull(pts, True, 4)]), m, shade=0.6, hi=0.35)
        for u, v in ((1.0, -2.4), (0.8, -0.6), (1.4, 1.0), (2.2, 2.0), (0.6, 2.4), (0.9, -4.0)):
            g.dot(*at(f, u, v), 0.36, white, clip_to_group=True)
        g.commit()
        bow_of(f, at(f, 2.7, c * 0.80), 2.0, m, tails=True, ang=math.radians(f.s.lean))
    return insert(steps, 'extras', 'kerchief', draw)


def snore(f, steps):
    """Asleep: a bubble at the nose that grows and shrinks."""
    k = f.s.pose.get('snore')
    if not k:
        return steps

    def draw():
        r = f.R * (0.10 + 0.30 * k)
        c = add(f.H((1.26, 0.50)), (r * 0.8, r * 0.35))
        g = f.cv.group(inner_line=False)
        g.fill(g.mask(circles=[(c[0], c[1], r)]), Mat((206, 236, 255), (150, 200, 240), (255, 255, 255)), shade=r * 0.3, hi=0.0)
        g.line(ellipse_pts(c[0], c[1], r * 0.62, r * 0.62, 0, 12, 3.4, 4.7), 1.0, white, 1.0)
        g.commit()
    return steps + [('snore', draw)]


# ============================================================================= Pepper

def pepper_apron(f, steps):
    """Pink stripes with a white frill, a pocket with a lolly in it, the bow behind her back."""
    m = Mat(hexc('#fdeef2'))

    def knot():
        d = f.drag('hem', 0.6)
        k = hp(f, 4.4, -f.b['waist'] - 0.6)
        bow_of(f, k, 2.2, m, tails=True, ang=0.9 + d[0] * 0.05)

    def ex(name, cov):
        s, b = f.s, f.b
        u, v = uv(f)
        z = cov & stripes(v, 2.1, 0.5, 0.2) & (uv(f, (0.0, max(s.knee_n[1], s.knee_f[1]) - 1.6), (0.0, -1.0))[0] < 0)
        tint(f.cv.col, z, (253, 238, 242), hexc(PINK))
        g = f.cv.group()
        p = hp(f, 0.2, 1.0)

        def T(x, y):
            return add(p, add(mul(s.fwd, x), mul(s.up, -y)))
        g.line([T(0.5, 0.4), T(1.1, -2.6)], 1.0, white, 1.0, clip_to_group=False)
        c = T(1.2, -3.2)
        g.fill(g.mask(circles=[(c[0], c[1], 1.35)]), Mat(sky), shade=0.3, hi=0.3)
        g.line(ellipse_pts(c[0], c[1], 0.7, 0.7, 0, 12, 0.4, 5.0), 0.7, white, 1.0)
        g.fill(g.mask(polys=[[T(-1.9, 0), T(2.0, 0), T(1.7, 3.0), T(-1.6, 3.0)]]), Mat(white), shade=0.4, hi=0.0)
        g.line([T(-1.8, 0.6), T(1.9, 0.6)], 0.8, hexc(PINK), 1.0)
        g.commit()
        g = overlay(f)
        o = hp(f, 4.4, 0)
        g.line([hp(f, 4.4, -b['waist'] - 0.4), o, hp(f, 4.4, b['waist'] + 0.5)], 2.4, white, 1.0)
        g.line([hp(f, 3.8, -b['waist'] - 0.4), hp(f, 3.8, 0), hp(f, 3.8, b['waist'] + 0.5)], 0.7, m.shadow, 1.0)
        top = [at(f, 2.7, b['chest'] - 4.4), at(f, 2.5, b['chest'] - 0.2)]
        for i in range(5):
            q = lerp(top[0], top[1], i / 4)
            g.dot(q[0], q[1], 0.62, white)
        q = at(f, 5.4, b['chest'] - 2.4)
        g.paint_flat(g.mask(polys=[ellipse_pts(q[0], q[1], 1.35, 0.85, math.atan2(s.fwd[1], s.fwd[0]), 14)]), deep)
        g.line([add(q, mul(s.fwd, -0.8)), add(q, mul(s.fwd, 0.7))], 0.7, white, 1.0)
        g.img_a *= f.cv.a > 0.5
        g.commit()

    def cut():
        """Wider than the aprons of the other kitchens: round the hips, down to the knee, with a white frill."""
        s, b = f.s, f.b
        d = f.drag('hem', 0.6)
        ky = max(s.knee_n[1], s.knee_f[1]) - 0.4
        bib = [at(f, 2.2, b['chest'] + 0.2), at(f, 2.4, -1.6), hp(f, 4.6, -b['waist'] * 0.5), hp(f, 4.6, b['waist'] + 0.6)]
        x0, x1 = s.hip[0] - b['hip'] * 0.95 + d[0], s.hip[0] + b['hip'] + 2.0 + d[0] * 0.5
        lap = [hp(f, 4.6, -b['waist'] * 0.98), hp(f, 4.6, b['waist'] + 0.6), (x1, ky - 1.0), (x0, ky)]
        g = f.cv.group()
        n = 6
        for i in range(n):
            q = lerp((x0 + 0.7, ky), (x1 - 0.6, ky - 1.0), i / (n - 1))
            g.fill(g.mask(circles=[(q[0], q[1] + 0.35, 1.05)]), Mat(white), shade=0.4, hi=0.0)
        g.commit()
        g = f.cv.group()
        g.fill(g.mask(polys=[bib, lap]), m, shade=0.9, hi=0.4)
        g.commit()
    f.apron = cut
    steps = after(steps, ('outerwear',), ex)(f)
    return insert(steps, 'torso', 'apron_bow', knot, before=True)


def taffy(f, steps):
    """Pink taffy on her elbow, still stretching."""
    def ex(name, cov):
        s = f.s
        e = s.elb_n
        m = Mat(hexc('#ff8fbc'), hexc('#d4528e'), hexc('#ffd0e2'))
        d = f.drag('hem', 1.2)
        g = f.cv.group()
        r = 1.62 * f.b['limb'] + 0.7
        out = norm(sub(e, lerp(s.sh_n, s.wr_n, 0.5))) if math.dist(e, lerp(s.sh_n, s.wr_n, 0.5)) > 0.6 else (-1.0, 0.0)
        c = add(e, mul(out, 0.7))
        blob = [(-r, -0.6), (-0.4, -r * 0.95), (r * 0.9, -0.8), (r * 0.8, r * 0.7), (0.0, r * 0.9), (-r * 0.85, r * 0.6)]
        drip = catmull([add(c, (-0.6, 0.6)), add(c, (-1.1 + d[0] * 0.3, 3.4)), add(c, (-0.8 + d[0] * 0.7, 6.0)), add(c, (-0.9 + d[0] * 0.8, 7.6))], False, 5)
        ws = [float(np.interp(i / (len(drip) - 1), [0, 0.35, 0.7, 0.9, 1], [1.3, 0.55, 0.42, 0.95, 0.5])) for i in range(len(drip))]
        g.fill(g.mask(polys=[catmull([add(c, p) for p in blob], True, 4), ribbon(drip, ws)]), m, shade=0.55, hi=0.35)
        g.dot(c[0] - 0.7, c[1] - 0.8, 0.4, (255, 244, 250))
        g.line([add(c, (-0.6, 0.6)), add(c, (0.8, 0.0))], 0.7, m.shadow, 0.9)
        g.commit()

    def hem(name, cov):
        far = arm_side(name) == 'f'
        sh, el, wr, r0, r1, r2 = arm_of(f, arm_side(name))
        band(f, lerp(sh, el, 0.46), lerp(sh, el, 0.62), r0 + 0.5, r0 * 0.93 + 0.6, f._far(Mat(hexc(PINK)), far), lines=0)
        if not far:
            ex(name, cov)
    return after(steps, ('arm_n', 'arm_f'), hem)(f)


# ============================================================================= things in the hand

def _gift(f):
    kind = f.s.pose.get('gift')
    s = f.s
    c = add(s.fist_n, (1.0, -1.2))
    g = f.cv.group()
    if kind == 'ticket':
        def T(x, y):
            return add(add(c, (1.0, -2.2)), rot((x, y), -0.55))
        t = Mat(coral)
        g.fill(g.mask(polys=[[T(-2.8, -1.5), T(2.8, -1.5), T(2.4, -0.7), T(2.8, 0.0), T(2.4, 0.7), T(2.8, 1.5), T(-2.8, 1.5), T(-2.4, 0.7), T(-2.8, 0.0), T(-2.4, -0.7)]]),
               t, shade=0.3, hi=0.25)
        g.line([T(-1.3, -1.4), T(-1.3, 1.4)], 0.7, white, 1.0)
        g.line([T(-0.5, -0.5), T(1.9, -0.5)], 0.8, white, 1.0)
        g.line([T(-0.5, 0.5), T(1.2, 0.5)], 0.7, white, 1.0)
    elif kind == 'flower':                              # Little Ed's paper flower
        top = add(s.fist_n, (1.6, -7.0))
        g.line(catmull([add(s.fist_n, (0.4, 2.0)), s.fist_n, add(top, (0.4, 3.0)), top], False, 5), 1.3, (64, 150, 88), 1.0, clip_to_group=False)
        leaf = add(top, (0.4, 4.0))
        g.fill(g.mask(polys=[catmull([leaf, add(leaf, (1.4, -1.3)), add(leaf, (2.9, -1.2)), add(leaf, (1.6, 0.1))], True, 4)]), Mat((92, 184, 104)), shade=0.2, hi=0.2)
        for i in range(6):
            a = i * math.pi / 3 + 0.3
            g.fill(g.mask(polys=[ellipse_pts(top[0] + 1.7 * math.cos(a), top[1] + 1.7 * math.sin(a), 1.5, 1.05, a, 14)]), Mat(hexc(PINK) if i % 2 else (255, 150, 186)),
                   shade=0.25, hi=0.2)
        g.dot(top[0], top[1], 1.0, (255, 214, 92))
        g.dot(top[0] - 0.25, top[1] - 0.3, 0.35, (255, 246, 200))
    elif kind == 'ball':
        c = add(s.fist_n, (0.9, -2.6))
        g.fill(g.mask(circles=[(c[0], c[1], 2.1)]), Mat(coral), shade=0.6, hi=0.4)
        g.line(ellipse_pts(c[0], c[1], 0.9, 2.05, 0.4, 20), 1.1, white, 1.0, closed=True)
    elif kind == 'taffy':
        c = add(s.fist_n, (0.9, -1.9))
        for sg in (-1, 1):
            g.fill(g.mask(polys=[[add(c, (sg * 1.4, 0)), add(c, (sg * 3.3, -1.5)), add(c, (sg * 2.9, 0)), add(c, (sg * 3.3, 1.5))]]), Mat(sky), shade=0.25, hi=0.2)
        g.fill(g.mask(polys=[ellipse_pts(c[0], c[1], 1.9, 1.4, 0, 18)]), Mat(hexc(PINK)), shade=0.4, hi=0.3)
        g.line([add(c, (-0.9, -0.9)), add(c, (-0.2, 0.9))], 0.9, white, 1.0)
        g.line([add(c, (0.3, -1.1)), add(c, (1.0, 0.7))], 0.9, white, 1.0)
    elif kind == 'parcel':                              # Birdie's: tissue paper and a ribbon; belt, jacket or picture
        def T(x, y):
            return add(add(s.fist_n, (1.2, -3.2)), rot((x, y), -0.10))
        t = Mat(hexc('#fff4e2'), hexc('#e6b9b4'), white)
        g.fill(g.mask(polys=[catmull([T(-4.2, -2.4), T(0, -2.9), T(4.2, -2.3), T(4.3, 2.0), T(0, 2.3), T(-4.3, 2.0)], True, 3)]), t, shade=0.7, hi=0.4)
        g.line([T(-4.2, -0.8), T(4.2, -0.5)], 1.6, coral, 1.0)
        g.line([T(-0.6, -2.8), T(-0.2, 2.2)], 1.6, coral, 1.0)
        g.line([T(1.6, 1.8), T(2.8, 0.4)], 0.6, t.shadow, 1.0)
        g.commit()
        bow_of(f, T(-0.5, -2.6), 1.9, Mat(coral), ang=-0.1)
        return
    g.commit()


def _mallet(f):
    """The hammer pose carries its own mallet: a round wooden head with a sky blue ring."""
    s = f.s
    a = math.radians(s.pose['mallet'])
    d = (math.cos(a), math.sin(a))
    n = perp(d)
    h0, h1 = add(s.fist_n, mul(d, -2.4)), add(s.fist_n, mul(d, 8.4))
    g = f.cv.group()
    g.fill(g.mask(polys=[seg_quad(h0, h1, 0.68, 0.62)]), WOOD, shade=0.3, hi=0.2)
    g.commit()
    g = f.cv.group()

    def T(x, y):
        return add(h1, add(mul(n, x), mul(d, y)))
    g.fill(g.mask(polys=[catmull([T(-3.7, -1.9), T(0, -2.2), T(3.7, -1.9), T(4.0, 0), T(3.7, 1.9), T(0, 2.2), T(-3.7, 1.9), T(-4.0, 0)], True, 4)]), WOOD, shade=0.7, hi=0.4)
    for x in (-2.5, 2.5):
        g.line([T(x, -2.4), T(x * 1.06, 0), T(x, 2.4)], 1.6, sky, 1.0)
    g.line([T(-1.2, -1.0), T(1.0, -1.1)], 0.6, WOOD.shadow, 0.9)
    g.commit()


def hands(f, steps):
    """What the poses put into the near hand; before the arm when the arm is behind the head."""
    p = f.s.pose
    order = [n for n, _ in steps]
    if p.get('hat_off'):
        steps = insert(steps, 'arm_n', 'hat_in_hand', lambda: hat_in_hand(f), before=True)
    if p.get('mallet') is not None:
        steps = insert(steps, 'arm_n', 'mallet', lambda: _mallet(f), before=True)
    if p.get('gift'):
        steps = insert(steps, 'arm_n', 'gift', lambda: _gift(f), before=p['gift'] in ('flower', 'ticket'))
    return steps


def _wear(fn):
    return fn


wear.COATS.update(strand_blazer=blazer, strand_waistcoat=waistcoat)
wear.WEAR.update(handlebar=handlebar, sideburns=sideburns, rosy=rosy, rouge=rouge, bowl_hair=bowl_hair, two_buns=two_buns, top_bun=top_bun,
                 curls=curls, pepper_hair=pepper_hair, tail_of_hair=tail_of_hair, blazer_sleeves=blazer_sleeves, jersey=_jersey(3.0),
                 jersey_wide=_jersey(3.6), pin_sleeves=pin_sleeves, side_stripe=side_stripe, check_legs=check_legs, spectators=spectators, leotard=leotard,
                 cuffs=cuffs, sash=sash, back_boater=back_boater, boards=boards, short_jersey=short_jersey, braces=braces, dungarees=dungarees,
                 garters=garters, bottles=bottles, medal_belt=medal_belt, bandages=bandages, neckerchief=neckerchief, snore=snore,
                 pepper_apron=pepper_apron, taffy=taffy, big_bow=_bow(2.7, CORAL), small_bow=_bow(2.1, CORAL), sky_bow=_bow(2.3, DEEP),
                 strand_face=lambda f, st: hands(f, strand_face(f, st)))


# ============================================================================= poses

STILL = [(0.0, 0.0)] * 12


def seqs(frames, seq=None, **kw):
    d = dict(frames=frames, vel=STILL, fps=5, loop=True, drag=0.5)
    if seq:
        d['seq'] = seq
    d.update(kw)
    return d


def bow_pose(hat=True, big=1.0):
    """A showman's bow: the hat comes off, sweeps out, and he folds at the hip. The last picture is held."""
    h = dict(hat_off=True, bounds=(-26.0, -52.0, 33.0, 1.0)) if hat else {}
    ft = dict(fn=(4.2, 0.0), ff=(-3.8, 0.0), toe_f=10.0)
    first = dict(hn_at=('head', 0.78, -0.66), hand_n='relax', eb_n='down', fist_ang_n=-70.0) if hat else dict(hn=(12.0, -37.0), hand_n='open', eb_n='down')
    return dict(frames=[
        S(hip=(0.1, -17.8), lean=0.0, tilt=-4.0, expr='smile', hf=(-2.4, -18.0), **dict(ft, **first)),
        S(hip=(0.0, -17.9), lean=-3.0, tilt=-6.0, expr='grin', hn=(14.2, -35.5), hand_n='relax', eb_n='down', hf=(-9.0, -29.0), hand_f='open', eb_f='down', hat_ang=-28.0,
          **dict(ft, **h)),
        S(hip=(-1.6, -17.0), lean=32.0, tilt=2.0, expr='smile', hn=(16.5, -21.0), hand_n='relax', eb_n='down', hf=(-10.5, -30.0), hand_f='open', eb_f='down', hat_ang=20.0,
          **dict(ft, **h)),
        S(hip=(-3.2, -16.5), lean=60.0, tilt=-6.0, expr='bliss', hn=(9.0, -11.5), hand_n='relax', eb_n='back', hf=(-9.0, -31.0), hand_f='open', eb_f='up', hat_ang=8.0,
          **dict(ft, **h)),
    ], fps=5, loop=False, vel=[(0, 0), (0.5, 0), (1.5, 1), (0.4, 0.6)], drag=0.8)


def hammer_pose():
    """Nailing something above the head: the far hand holds it, the mallet swings back and taps."""
    def h(x, y, ang, **kw):
        return S(**dict(dict(hip=(0.2, -17.9), lean=1.0, tilt=-17.0, look=(1.0, -0.9), expr='busy', hn=(x, y), hand_n='fist', eb_n='back', near_arm_back=True,
                             hf=(11.4, -45.5), hand_f='relax', eb_f='down', fn=(3.0, 0.0), ff=(-3.0, 0.0), toe_n=8.0, toe_f=10.0, mallet=ang, bounds=(-16.0, -64.0, 20.0, 1.0)), **kw))
    return seqs([h(-3.6, -43.5, -128.0, lean=-2.0), h(1.0, -46.5, -84.0), h(5.6, -45.5, -38.0, lean=4.0, hip=(0.5, -18.2)), h(4.4, -46.0, -58.0, lean=3.0, expr='smile')],
                seq=[0, 0, 0, 1, 2, 3, 3, 1], fps=10, contact=2, vel=[(0, 0), (0.5, 0), (1.0, 0), (0, 0)])


def offer_pose(gift, hand='open', **kw):
    """One hand held out with something small in it."""
    def o(x, y, **k):
        return S(**dict(dict(hn=(x, y), hand_n=hand, eb_n='down', fist_ang_n=-6.0, gift=gift, lean=6.0, fn=(2.8, 0.0), ff=(-3.8, 0.0), toe_f=12.0, hf=(-1.8, -18.4),
                             expr='smile'), **dict(kw, **k)))
    return seqs([o(7.6, -22.5, lean=2.0, tilt=5.0, look=(1.0, 0.8)), o(14.4, -26.0), o(14.0, -25.5, hip=(0.0, -17.4), tilt=-2.0)],
                seq=[0, 0, 1, 1, 1, 2, 2, 2], loop_from=2)


def _scene():
    return poses.scene_anims('nico')


def six(gift, hat=True, hand='open', **kw):
    """What all six of the family can do besides fighting."""
    def fn(A):
        N = _scene()
        A['cheer'], A['look_up'] = N['cheer'], N['look_up']
        A['bow'] = bow_pose(hat)
        A['hammer'] = hammer_pose()
        A['offer'] = offer_pose(gift, hand, **kw)
        A['stand'] = _own_stand(dict(hip=(0.0, -17.7), lean=0.5, tilt=-2.0, fn=(2.6, 0.0), ff=(-3.2, 0.0), toe_n=-6.0, hn_at=('hip', 0.25, 1.6), hand_n='fist', eb_n='back',
                                     hf=(0.6, -17.4)))
        return A
    return fn


def _own_stand(st):
    def stand(k, **kw):
        d = dict(st, hip=(st['hip'][0], st['hip'][1] - 0.34 * k), lean=st['lean'] - 0.7 * k, tilt=st['tilt'] + 0.5 * k)
        d.update(kw)
        return S(**d)
    return seqs([stand(0.0), stand(0.5), stand(1.0), stand(0.2, blink=True), stand(0.5, tilt=st['tilt'] + 4.0, look=(0.3, 0.3))],
                seq=[0, 0, 1, 2, 2, 1, 0, 0, 1, 2, 2, 1, 3, 0, 1, 2, 2, 1, 0, 4, 4, 4, 1, 0])


def barker(A):
    A = six('ticket')(A)

    def c(hx, hy, fx, bx, by, kx, ky, **kw):
        """On all fours: near hand, far hand, near and far foot."""
        return S(**dict(dict(hip=(-7.0, -10.6), lean=74.0, tilt=-44.0, hn=(hx, hy), hf=(fx, -2.0), hand_n='open', hand_f='open', fist_ang_n=10.0, fist_ang_f=10.0,
                             eb_n='back', eb_f='back', fn=(bx, by), ff=(kx, ky), lift_n=True, lift_f=True, toe_n=78.0, toe_f=78.0, kb_n='fwd', kb_f='fwd', expr='scared',
                             near_arm_back=False), **kw))
    A['crawl'] = dict(frames=[c(10.5, -2.0, 4.0, -17.5, -2.2, -13.0, -2.6), c(8.0, -2.0, 7.5, -15.5, -3.6, -15.0, -2.2, hip=(-7.0, -11.1), tilt=-40.0),
                              c(4.5, -2.0, 11.0, -13.0, -2.6, -17.5, -2.2), c(8.0, -4.0, 7.5, -15.0, -2.2, -15.5, -3.6, hip=(-7.0, -11.1), tilt=-40.0)],
                      fps=8, loop=True, stride=16.0, vel=[(1.5, 0)] * 4, drag=0.6)
    return A


def board_man(A):
    A = six('ticket')(A)
    base = dict(hand_n='fist', hand_f='fist', board_up=1.0, expr='scared')
    G = lambda **kw: P(**dict(poses.STYLE_BASE['blocker'], **dict(base, **kw)))
    A['guard'] = dict(A['guard'], frames=[
        G(hip=(-1.4, -13.6), lean=7.0, tilt=6.0, hn=(3.6, -25.0), hf=(9.0, -27.0), board_up=0.75),
        G(hip=(-1.6, -12.2), lean=8.0, tilt=9.0, hn=(3.2, -23.0), hf=(9.0, -25.0))])
    return A


def little_ed(A):
    A = six('flower', hand='point', expr='shy', tilt=8.0, look=(0.9, 0.3), lean=8.0)(A)

    def sh(k, **kw):
        return S(**dict(dict(hip=(0.0, -17.2 - 0.2 * k), lean=7.0, tilt=20.0 - 1.5 * k, look=(0.5, 1.0), expr='shy', hn=(6.0, -18.4), hf=(8.0, -19.0), hand_n='relax', hand_f='relax',
                             eb_n='back', eb_f='back', fn=(2.4, 0.0), ff=(-2.8, 0.0)), **kw))
    A['shy'] = seqs([sh(0.0), sh(1.0), sh(0.6, toe_n=26.0, fn=(1.6, 0.0)), sh(0.5, tilt=6.0, look=(0.9, -0.6))],
                    seq=[0, 0, 1, 1, 0, 0, 2, 2, 0, 2, 2, 1, 3, 3, 3, 0])

    def sit(k, **kw):
        return S(**dict(dict(seat=14.0, hip=(-4.0, 3.6), lean=12.0 - k, tilt=10.0 + 0.6 * k, look=(0.7, 0.8), expr='shy', fn=(6.6, 0.0), ff=(9.6, 0.0), toe_n=-6.0,
                             hn_at=('thigh_n', 0.86, 1.0), hf_at=('thigh_n', 1.02, 1.4), hand_n='relax', hand_f='relax', eb_n='back', eb_f='back'), **kw))
    A['sit'] = seqs([sit(0.0), sit(1.0), sit(0.4, blink=True), sit(0.6, tilt=-1.0, look=(0.9, -0.5))], seq=[0, 0, 1, 1, 0, 0, 1, 1, 2, 0, 1, 1, 3, 3, 3, 0])
    st = dict(hip=(0.0, -17.5), lean=3.0, tilt=5.0, fn=(2.2, 0.0), ff=(-3.0, 0.0), hn=(4.6, -18.0), hf=(6.2, -18.6), hand_n='relax', hand_f='relax', eb_n='back', eb_f='back',
              look=(0.8, 0.4))
    A['stand'] = _own_stand(st)
    return A


def birdie(A):
    N = _scene()
    for k in ('wave', 'laugh', 'cheer', 'look_up'):
        A[k] = N[k]
    B = dict(poses.STYLE_BASE['heavy'], hand_n='fist', hand_f='fist')

    def G(**kw):
        return P(**dict(B, **kw))
    T = [2 * math.pi * i / 6 for i in range(6)]
    A['idle'] = dict(frames=[G(hip=(-0.4, -16.4 + 0.4 * math.sin(t)), lean=5.0 + 1.2 * math.sin(t - 0.5), tilt=-6.0 + math.sin(t - 1.0), hn=(9.4, -26.0 + 0.8 * math.sin(t - 0.6)),
                               hf=(13.4, -30.0 + 0.7 * math.sin(t - 0.8)), fn=(6.6, 0.0), ff=(-6.0, 0.0), toe_f=0.0, expr='grin' if i in (1, 2, 3) else 'smile', blink=(i == 4))
                             for i, t in enumerate(T)], fps=7, loop=True, vel=[(0, 0.3 * math.cos(t)) for t in T])
    fl = dict(hip=(0.0, -17.2), fn=(5.4, 0.0), ff=(-5.0, 0.0), toe_f=0.0, near_arm_back=False)
    A['victory'] = dict(frames=[G(hn=(5.0, -24.0), hf=(10.0, -26.0), expr='grin', lean=6.0, hip=(0.0, -16.4)),
                                G(hn=(10.0, -42.0), hf=(-10.5, -42.0), eb_n='down', eb_f='down', arm_n=(0.92, 0.95), expr='laugh', lean=-3.0, tilt=-8.0, **fl),
                                G(hn=(9.4, -43.2), hf=(-10.0, -43.0), eb_n='down', eb_f='down', arm_n=(0.92, 0.95), expr='laugh', lean=-5.0, tilt=-11.0, **fl),
                                G(hn=(10.0, -41.0), hf=(-10.5, -41.0), eb_n='down', eb_f='down', arm_n=(0.92, 0.95), expr='happy', lean=-2.0, tilt=-6.0, **fl)],
                        fps=7, loop=False, vel=[(0, 1), (0, -2), (0, 0), (0, 1)])
    # the clap (otto_slam): both arms swing out behind her, the hands meet in front, low and hard
    wide = dict(hand_n='open', hand_f='open')
    A['slam'] = dict(frames=[G(hip=(-0.6, -16.4), lean=-10.0, tilt=-6.0, hn=(-10.0, -37.0), hf=(16.0, -41.0), eb_n='down', eb_f='down', expr='grin', near_arm_back=True, **wide),
                             G(hip=(0.8, -13.8), lean=24.0, tilt=2.0, hn=(17.6, -21.0), hf=(18.0, -22.6), eb_n='down', eb_f='down', expr='shout', fn=(7.4, 0.0), fist_ang_n=-12.0,
                               fist_ang_f=-12.0, **wide),
                             G(hip=(0.6, -13.4), lean=26.0, tilt=3.0, hn=(16.6, -18.6), hf=(17.0, -20.2), eb_n='down', eb_f='down', expr='laugh', fn=(7.4, 0.0), fist_ang_n=-8.0,
                               fist_ang_f=-8.0, **wide)],
                     contact=1, fps=12, vel=[(-1, -1), (3, 3), (0, 0.5)])
    # the hug (e_grab plays 'carry'): arms wide open, then closed round whoever was there
    A['carry'] = dict(frames=[G(hip=(-0.8, -16.6), lean=-6.0, tilt=-8.0, hn=(9.0, -36.0), hf=(15.5, -42.0), eb_n='down', eb_f='down', expr='happy', **wide),
                              G(hip=(0.6, -15.8), lean=10.0, tilt=-4.0, hn=(17.0, -31.0), hf=(18.5, -36.0), eb_n='down', eb_f='down', expr='happy', fn=(7.4, 0.0), **wide),
                              G(hip=(0.8, -15.6), lean=13.0, tilt=8.0, hn=(9.4, -24.4), hf=(9.0, -29.0), eb_n='fwd', eb_f='fwd', expr='bliss', fn=(7.0, 0.0), fist_ang_n=170.0,
                                fist_ang_f=175.0, **wide)],
                      contact=2, fps=6, loop=False, vel=[(-0.5, 0), (1.5, 0), (0.5, 0)])
    up = [dict(hn=(-11.5, -42.0), hf=(9.0, -52.0), eb_n='back', eb_f='fwd', near_arm_back=False),
          dict(hn=(-9.5, -44.5), hf=(12.5, -50.5), eb_n='back', eb_f='fwd', near_arm_back=False)]
    A['throw'] = dict(A['throw'], frames=[dict(f, **u) for f, u in zip(A['throw']['frames'], up)] + A['throw']['frames'][2:])
    A['hold'] = dict(A['carry_walk'], frames=[A['throw']['frames'][1], G(**dict(dict(A['throw']['frames'][1]), hip=(-0.5, -16.8), expr='grin'))], fps=3, loop=True,
                     vel=[(0, 0.2), (0, -0.2)])
    A['hold'].pop('stride', None)

    def foot(k, **kw):
        """On the boards, the near foot in both hands."""
        return S(**dict(dict(hip=(-6.0, -4.3), lean=6.0 + 7.0 * k, tilt=4.0 + 3.0 * k, fn=(9.6, -12.5 - 0.8 * k), lift_n=True, toe_n=-34.0 - 6.0 * k, ff=(12.0, -0.6), lift_f=True, toe_f=-52.0,
                             kb_n='fwd', hn_at=('shin_n', 1.02, 1.0), hf_at=('shin_n', 0.80, 1.4), hand_n='fist', hand_f='fist', eb_n='down', eb_f='down', expr='pain',
                             look=(1.0, 0.8)), **kw))
    A['sit'] = seqs([foot(0.0), foot(1.0), foot(0.5, expr='pain_open'), foot(0.3, expr='laugh', tilt=-6.0)], seq=[0, 1, 0, 1, 2, 1, 0, 1, 0, 3, 3, 0], fps=6)

    def nap(k, **kw):
        return S(**dict(dict(seat=14.0, hip=(-4.0, 2.4), lean=6.0 - 5.0 * k, tilt=24.0 - 5.0 * k, expr='breath' if k > 0.6 else 'bliss', fn=(7.0, 0.0), ff=(10.4, 0.0), toe_n=-10.0,
                             toe_f=-14.0, hn_at=('chest', 11.2, 4.2), hf_at=('chest', 10.2, 5.6), hand_n='relax', hand_f='relax', fist_ang_n=10.0, fist_ang_f=20.0, eb_n='back',
                             eb_f='down', snore=0.15 + 0.85 * k), **kw))
    A['sleep'] = seqs([nap(0.0), nap(0.45), nap(1.0), nap(0.5, snore=0.6)], seq=[0, 0, 0, 1, 1, 2, 2, 2, 3, 3], fps=3, drag=0.3)

    def rail(k, **kw):
        """One elbow on a rail 27 u high, the chin near the fist, the other fist on the hip."""
        return S(**dict(dict(hip=(-3.4, -17.2 - 0.15 * k), lean=13.0 - 0.8 * k, tilt=-4.0 + 0.8 * k, fn=(-0.6, 0.0), ff=(-5.8, 0.0), toe_f=12.0, hf_at=('abs', 16.0, -28.8), eb_f='down',
                             arm_f=(1.0, 0.85), hand_f='relax', fist_ang_f=0.0, hn_at=('hip', 0.2, 2.2), hand_n='fist', eb_n='back'), **kw))
    A['lean_on'] = seqs([rail(0.0), rail(1.0), rail(0.4, blink=True), rail(0.6, tilt=-10.0, expr='happy')], seq=[0, 0, 0, 1, 1, 1, 0, 0, 1, 1, 2, 0, 1, 1, 3, 3, 3, 1], fps=4)
    A['stand'] = _own_stand(dict(hip=(0.0, -17.5), lean=-1.0, tilt=-2.0, fn=(4.0, 0.0), ff=(-4.0, 0.0), hn_at=('hip', 0.15, 3.4), hand_n='fist', eb_n='back',
                                 hf_at=('hip', 0.95, 3.4), hand_f='fist', eb_f='fwd', expr='smile'))
    A['offer'] = offer_pose('parcel')
    return A


def pepper(A):
    N = _scene()
    for k in ('wave', 'laugh', 'cheer'):
        A[k] = N[k]
    A['offer'] = offer_pose('taffy')
    A['stand'] = _own_stand(dict(hip=(-0.2, -17.7), lean=1.0, tilt=-1.0, fn=(1.0, 0.0), ff=(-3.6, 0.0), toe_f=8.0, hn_at=('hip', 0.30, 2.0), hand_n='fist', eb_n='back',
                                 hf=(5.4, -20.4), expr='smile'))
    return A


def roomy(body, anims):
    """The same movements on a larger sheet of paper: tails, sashes, boards and bottles reach further than arms and legs."""
    def fn(A):
        A, b = anims(A) or A, rig.body_for(dict(body=body))
        for name, an in list(A.items()):
            if not isinstance(an, dict) or 'frames' not in an:
                continue
            fr = []
            for p in an['frames']:
                s = rig.solve(p, b)
                xs, ys = zip(s.head_c, s.hip, s.neck_base)
                o = p.get('bounds') or (0.0, 0.0, 0.0, 0.0)
                fr.append(dict(p, bounds=(min(min(xs) - 30.0, o[0]), min(min(ys) - 26.0, o[1]), max(max(xs) + 26.0, o[2]), max(9.0, o[3]))))
            A[name] = dict(an, frames=fr)
        return A
    return fn


def crew(A):
    """Two of the Yard and one of the Saints, hired at the arch: they nail as the family does, with the family's mallets."""
    A['hammer'] = hammer_pose()
    return A


wear.WEAR['mallet_hand'] = hands
wear.ANIMS.update(yard_brawler=crew, yard_heavy=crew, saints_flanker=crew)
wear.STYLE['birdie'] = 'heavy'
wear.ANIMS.update(strands_brawler=barker, strands_flanker=roomy('slim', six('ticket')), strands_blocker=roomy('normal', board_man), strands_heavy=roomy('ed', little_ed),
                  strands_weapon=roomy('slim', six('ticket', hat=False)), strands_thrower=roomy('slim', six('ball')), birdie=roomy('birdie', birdie), pepper=roomy('slim', pepper))
for _n in ('bow', 'hammer', 'crawl', 'sleep', 'hold'):
    if _n not in wear.ORDER:
        wear.ORDER.append(_n)
