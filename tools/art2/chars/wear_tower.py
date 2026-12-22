"""Clothes, poses and things of the House (specs_tower.py): the attorney's tails and his ivory crow, chalk stripes and bowlers, the
cream coat with the gold horse, sleeve protectors, a cook's jacket with the sleeves torn off, and the cassette that talks.

Extra pose keys: cane ('floor' = planted, 'tuck' = under the arm, or its angle in degrees, 0 = forward), cane_dx (where the tip stands,
from the hand), book (open in the far hand), crooked (the glasses), gift (what lies in the near hand: envelope, papers, bowl, stamp,
paper), low (the thing is held at the floor), handle (angle of the crane's lever), lamplight (0..1: light of many lamps on her)."""
import math

import numpy as np
from PIL import Image

import poses
import rig
import wear
from draw import GOLD, cloth
from poses import P, RELAX, S
from raster import INK, Canvas, Mat, catmull, ellipse_pts, hexc, lerp_c, ribbon, rot, seg_quad
from rig import add, lerp, mul, norm, perp, sub
from wear_strands import (QuickGroup, _own_stand, after, arm_of, arm_side, at, band, bow_of, covering, hp, insert, leg_of, leg_parts, limb, overlay,
                          seqs, stripes, tint, tors, uv, xy)

IVORY = Mat((255, 246, 220), (214, 186, 160), (255, 255, 248))
WHITE = Mat((255, 252, 246), (204, 200, 222), (255, 255, 255))
CRIMSON = Mat((212, 38, 62), (138, 22, 58), (255, 112, 112))
BRASS = Mat((242, 190, 70), (172, 110, 44), (255, 240, 164))
EBONY = Mat((74, 44, 62), (42, 24, 42), (150, 104, 128))
PAPER = Mat((255, 250, 236), (212, 200, 206), (255, 255, 252))
STEEL = Mat((170, 186, 214), (104, 116, 158), (232, 242, 255))
BEECH = Mat((226, 168, 96), (164, 104, 70), (250, 214, 146))

_B = rig.BODY
_B['quill'] = dict(_B['tall'], R=7.0, neck=2.9, torso=15.8, w=0.98, chest=3.9, back=4.4, waist=2.9, hip=3.3, limb=0.86, stoop=0.7, foot=1.0, fist=1.75)
_B['twins'] = dict(_B['big'], R=7.9, neck=1.1, torso=16.6, w=2.1, chest=9.8, back=9.4, waist=8.8, hip=8.0, belly=1.6, limb=1.86, foot=1.36, fist=2.75)
_B['georgina'] = dict(_B['elder'], R=6.7, neck=1.7, torso=12.4, thigh=7.9, shin=7.6, stoop=0.3, w=0.90, chest=3.7, back=3.9, waist=3.2, hip=3.7, belly=0.2, limb=0.84, foot=0.9)
_B['clerk'] = dict(_B['slim'], R=6.7, neck=1.4, torso=11.4, thigh=7.0, shin=6.7, ua=6.3, fa=5.8, fist=1.5, w=0.88, chest=3.6, back=3.9, waist=3.6, hip=3.5, belly=1.3, limb=0.84, foot=0.92, stoop=0.5)
_B['mags'] = dict(_B['heavy'], R=7.4, neck=1.4, torso=14.2, thigh=8.7, shin=8.3, w=1.42, chest=6.2, back=5.9, waist=6.0, hip=5.9, belly=1.9, limb=1.46, foot=1.12, fist=2.4)


# ============================================================================= tools

def tower_face(f, steps):
    """Everybody of this house is drawn with the quick brush."""
    f.cv.group = lambda **kw: QuickGroup(f.cv, **kw)
    return steps


def express(f, table):
    e = f.s.pose['expr']
    if e in table:
        f.s.pose = dict(f.s.pose, expr=table[e])


def head_piece(f, polys, mat, shade=0.4, hi=0.3, strands=(), lights=(), line_tx=None):
    """Hair or cloth on the head: outlines in head units, rounded."""
    g = f.cv.group(**({'line_tx': line_tx} if line_tx else {}))
    g.fill(g.mask(polys=[f.HP(catmull(p, True, 5)) for p in polys]), mat, shade=shade, hi=hi)
    for s in strands:
        g.line(f.HP(catmull(s, False, 5)), 0.8, mat.shadow, 0.95)
    for s in lights:
        g.line(f.HP(catmull(s, False, 5)), 0.8, mat.light, 0.95)
    g.commit()


def own_nose(f, pts, bridge, under):
    def nose(g):
        L = f.L
        c = catmull(pts, True, 5)
        g.fill(g.mask(polys=[f.HP(c)]), L.skin, shade=0.0, hi=0.0)
        g.line(f.HP(catmull(bridge, False, 5)), 0.95, lerp_c(L.skin.shadow, (90, 30, 50), 0.3), 1.0)
        g.line(f.HP(catmull(under, False, 4)), 0.8, lerp_c(L.skin.shadow, (60, 30, 40), 0.35), 1.0)
    f.nose = nose


def lined(f, *lines, w=0.7, a=0.95):
    old = f.marks

    def marks(g):
        for l in lines:
            g.line(f.HP(catmull(l, False, 4)), w, f.L.skin.shadow, a)
        old(g)
    f.marks = marks


def cuffs_of(shirt, link, a=0.70, c=0.90, grow=0.75, jacket_edge=True):
    """A shirt cuff that looks out of the sleeve, with its link."""
    def w(f, steps):
        def ex(name, cov):
            far = arm_side(name) == 'f'
            if f.s.pose['hand_' + ('f' if far else 'n')] == 'pocket':
                return
            sh, el, wr, r0, r1, r2 = arm_of(f, arm_side(name))
            p, q = lerp(el, wr, a), lerp(el, wr, c)
            band(f, p, q, r2 + grow, r2 + grow - 0.05, f._far(shirt, far), shade=0.5, hi=0.0)
            m = add(lerp(p, q, 0.55), mul(perp(norm(sub(wr, el))), -0.35 * r2))
            g = f.cv.group(inner_line=False)
            g.dot(m[0], m[1], 0.42, INK)
            g.dot(m[0], m[1], 0.30, link)
            g.commit()
        return after(steps, ('arm_n', 'arm_f'), ex)(f)
    return w


# ============================================================================= Everett Quill

def quill_face(f, steps):
    express(f, {'happy': 'wry', 'grin': 'wry', 'laugh': 'wry', 'shout': 'fight', 'effort': 'fight', 'angry': 'cross'})
    if f.s.pose['expr'] == 'cross':                        # he never raises his voice: one eyebrow does it for him
        f.s.pose = dict(f.s.pose, expr='fight')
    own_nose(f, [(0.80, 0.02), (0.95, 0.02), (1.14, 0.18), (1.30, 0.42), (1.29, 0.57), (1.14, 0.55), (0.98, 0.60), (0.82, 0.50)],
             [(0.94, 0.00), (1.12, 0.15), (1.29, 0.42), (1.29, 0.57), (1.15, 0.56)], [(1.14, 0.55), (1.00, 0.61), (0.86, 0.53)])
    lined(f, [(0.10, 0.58), (0.20, 0.72), (0.18, 0.88)], [(0.50, 0.58), (0.41, 0.68), (0.40, 0.80)], [(0.24, 0.46), (0.36, 0.50), (0.48, 0.46)],
          [(0.40, -0.46), (0.62, -0.50), (0.84, -0.44)], [(0.46, -0.60), (0.64, -0.63), (0.80, -0.58)], [(0.50, 0.93), (0.62, 0.90), (0.74, 0.92)])
    return steps


def quill_hair(f, steps):
    """Silver, and all of it from the left: three long strands do the work of a head of hair."""
    hm = f.L.hair
    f.front_hair = f.back_hair = lambda: None

    def draw():
        d = f.drag_local('hair', 0.35)
        dx, dy = d
        side = [(0.02, -0.34), (0.06, -0.06), (-0.10, 0.02), (-0.30, -0.10), (-0.52, 0.06), (-0.54, 0.44), (-0.66, 0.66), (-0.92, 0.56), (-1.09, 0.16), (-1.08, -0.26), (-0.78, -0.46), (-0.34, -0.42)]
        over = [(-1.07, -0.10), (-1.08, -0.50), (-0.92, -0.80), (-0.56, -1.05), (0.0, -1.15), (0.50, -1.06), (0.88 + dx, -0.80 + dy), (1.00 + dx, -0.50 + dy), (0.78, -0.72), (0.50, -0.86), (0.62, -0.62), (0.68, -0.50),
                (0.40, -0.68), (0.10, -0.80), (0.20, -0.62), (0.26, -0.50), (-0.06, -0.66), (-0.34, -0.72), (-0.50, -0.56), (-0.56, -0.36), (-0.80, -0.16)]
        head_piece(f, [side, over], hm, shade=0.24, hi=0.2,
                   strands=[[(-0.94, -0.50), (-0.52, -0.92), (0.06, -1.03), (0.56, -0.95), (0.88 + dx, -0.70 + dy)], [(-0.84, -0.36), (-0.50, -0.74), (-0.02, -0.90), (0.36, -0.78), (0.60, -0.58)], [(-0.98, -0.18), (-0.80, 0.10), (-0.78, 0.46)], [(-0.80, -0.32), (-0.62, 0.0), (-0.64, 0.36)],
                            [(-0.52, -0.32), (-0.24, -0.24), (-0.04, -0.12)]], lights=[[(-0.70, -0.88), (-0.30, -1.02), (0.14, -1.07)]])
    return insert(steps, 'head', 'hair', draw)


def halfmoons(f, steps):
    """Half-moon glasses low on the nose, a thin gold wire over the ear."""
    def draw():
        cr = f.s.pose.get('crooked', 0.0)
        a = math.radians(9.0 * cr)

        def T(x, y):
            q = rot((x - 0.62, y - 0.34), a)
            return f.H((q[0] + 0.62, q[1] + 0.34 + 0.05 * cr))
        g = f.cv.group(inner_line=False)
        for cx, r in ((0.36, 0.25), (0.86, 0.17)):
            arc = [T(cx + r * math.cos(t), 0.29 + 0.21 * math.sin(t)) for t in np.linspace(0, math.pi, 14)]
            g.fill(g.mask(polys=[arc]), Mat((206, 232, 255)), shade=0.0, hi=0.0)
            g.img_a *= 0.62
        g.commit()
        g = f.cv.group(inner_line=False)
        for cx, r in ((0.36, 0.25), (0.86, 0.17)):
            arc = [T(cx + r * math.cos(t), 0.29 + 0.21 * math.sin(t)) for t in np.linspace(0, math.pi, 14)]
            g.line(arc + [arc[0]], 1.25, (150, 92, 34), 1.0, clip_to_group=False)
            g.line([T(cx - r * 0.45, 0.45), T(cx - r * 0.05, 0.33)], 0.9, (255, 255, 255), 1.0, clip_to_group=False)
        g.line([T(0.61, 0.29), T(0.65, 0.25), T(0.70, 0.29)], 1.2, (150, 92, 34), 1.0, clip_to_group=False)
        g.line([T(0.11, 0.29), T(-0.24, 0.12)], 1.2, (150, 92, 34), 1.0, clip_to_group=False)
        g.commit()
    return insert(steps, 'hair', 'halfmoons', draw)


def attorney_vest(f, steps):
    """A satin waistcoat with gold buttons, the watch chain, a crimson cravat with a pearl."""
    def draw():
        s, b = f.s, f.b
        vm = Mat((92, 62, 128), (54, 36, 88), (158, 122, 196))
        g = f.cv.group()
        m = g.mask(polys=[f.torso_points(expand=0.25)])
        u, v = uv(f)
        T = b['torso']
        point = T - 0.6 + np.clip(1.0 - np.abs(v - b['waist'] * 0.72) / 1.6, 0, 1) * 1.6
        m = m * (u > 3.0 + np.abs(v - b['chest'] * 0.46) * -1.25 + 2.6) * (u < point)
        g.fill(m, vm, shade=0.9, hi=0.4)
        tint(g.img_col, stripes(v, 1.3, 0.28) * m, vm.base, vm.light)
        e = [at(f, 5.8, b['chest'] * 0.46), at(f, T * 0.7, b['waist'] * 0.78), at(f, T + 0.4, b['waist'] * 0.72)]
        g.line(e, 0.9, vm.ink, 1.0)
        for k in range(4):
            c = add(lerp(at(f, 7.0, b['chest'] * 0.46), at(f, T - 0.8, b['waist'] * 0.72), k / 3), mul(s.fwd, -0.8))
            g.dot(c[0], c[1], 0.52, BRASS.shadow)
            g.dot(c[0] - 0.1, c[1] - 0.12, 0.38, BRASS.light)
        g.commit()
        g = f.cv.group(line_tx=0.7)                                    # the chain, from the button to the pocket, and the fob
        d = f.drag('hem', 0.3)
        a, c = at(f, T * 0.66, b['waist'] * 0.66), at(f, T * 0.70, -b['waist'] * 0.42)
        mid = add(lerp(a, c, 0.5), (d[0] * 0.4, 2.1 + d[1] * 0.2))
        pts = catmull([a, lerp(lerp(a, c, 0.25), mid, 0.62), mid, lerp(lerp(a, c, 0.75), mid, 0.62), c], False, 5)
        g.fill(g.mask(polys=[ribbon(pts, [0.42] * len(pts))]), BRASS, shade=0.2, hi=0.2)
        for p in pts[::3]:
            g.dot(p[0], p[1], 0.26, BRASS.shadow)
        g.fill(g.mask(circles=[(mid[0] + 0.1, mid[1] + 1.15, 0.85)]), BRASS, shade=0.35, hi=0.25)
        g.commit()
    return after(steps, ('torso',), lambda n, c: draw())(f)


def crow_tails(f, steps):
    """The skirts of the coat: two long points, lined with crimson, like the tail of the bird on his cane."""
    s, b, jm = f.s, f.b, f.L.jmat
    flat = abs(s.lean) > 52
    seated = s.pose['seat'] is not None or s.pose.get('floor')
    dx, dy = f.drag('hem', 1.0)
    dn = mul(s.up, -1) if flat else (0.0, 1.0)
    bk = mul(s.pfwd, -1.0) if not flat else mul(s.fwd, -1.0)
    ky = max(s.knee_n[1], s.knee_f[1])
    ln = 5.0 if seated else (13.0 if flat else max(8.0, ky - s.hip[1] + 6.2))
    root = add(s.hip, mul(s.up, 4.6))

    def tail(far):
        o, mt = (1.9, CRIMSON.darker(0.10)) if far else (0.0, jm)
        a, c = add(root, mul(s.fwd, -b['waist'] - 0.5 + o)), add(root, mul(s.fwd, b['waist'] * 0.55))
        tip = add(add(s.hip, mul(dn, ln - (1.6 if far else 0.0))), add(mul(bk, b['hip'] + 3.4 - o * 1.5), (dx * (0.9 if far else 1.15), dy * 0.4)))
        cut = add(add(s.hip, mul(dn, 1.0)), mul(bk, -1.2))
        g = f.cv.group(occlude=0.2)
        pts = [a, c, cut, add(lerp(cut, tip, 0.55), mul(bk, -1.3)), tip, add(lerp(a, tip, 0.62), mul(bk, 0.9)), add(add(s.hip, mul(bk, b['hip'] + 0.8 - o)), mul(dn, 1.0))]
        g.fill(g.mask(polys=[catmull(pts, True, 4)]), mt, shade=1.0, hi=0.5)
        if not far:
            g.line([lerp(a, c, 0.35), lerp(lerp(a, c, 0.25), tip, 0.86)], 0.9, jm.shadow, 1.0)
            g.line([lerp(a, c, 0.62), lerp(lerp(a, c, 0.7), tip, 0.6)], 0.8, jm.light, 0.75)
            fl = add(lerp(a, c, 0.62), mul(dn, 5.2))
            g.line([add(fl, mul(bk, 1.8)), add(fl, mul(bk, -1.0))], 1.0, jm.ink, 1.0)
            for k in (0.0, 1.0):
                p = add(lerp(a, c, 0.30), mul(dn, 1.2 + 2.2 * k))
                g.dot(p[0], p[1], 0.5, BRASS.shadow)
                g.dot(p[0] - 0.1, p[1] - 0.1, 0.34, BRASS.light)
        g.commit()
    steps = insert(steps, 'leg_f', 'tail_f', lambda: tail(True), before=True)
    if seated:
        return insert(steps, 'leg_f', 'tail_n', lambda: tail(False), before=True)
    return insert(steps, 'lower', 'tail_n', lambda: tail(False))


def attorney(f, J_, jm):
    """The coat: cut away over the waistcoat, wide satin lapels, a crimson handkerchief, a wing collar and the cravat."""
    s, b = f.s, f.b
    T = b['torso']
    satin = Mat(lerp_c(jm.light, (150, 140, 220), 0.35), jm.base, (196, 188, 246))
    g = f.cv.group(occlude=0.3)
    u, v = uv(f)
    front = b['chest'] * 0.30 - np.clip(u - 7.5, 0, 20) * 0.34 + np.clip(4.0 - u, 0, 9) * 0.22
    m = g.mask(polys=[f.torso_points(expand=0.6)]) * (u < T - 2.6) * (v < front)
    g.fill(m, jm, shade=1.1, hi=0.5)
    g.line([at(f, 3.6, -b['back'] * 0.60), at(f, 8.5, -b['waist'] * 0.72), at(f, T - 2.8, -b['waist'] * 0.5)], 0.8, jm.light, 0.8)
    lap = [at(f, -0.6, -0.4), at(f, 0.6, b['chest'] * 0.52), at(f, 7.8, b['chest'] * 0.34), at(f, 5.2, -0.9), at(f, 3.9, -1.9), at(f, 3.3, -0.7), at(f, 2.5, -1.5)]
    g.fill(g.mask(polys=[lap]) * (g.img_a > 0.5), satin, shade=0.4, hi=0.25)
    g.line(lap + [lap[0]], 0.8, jm.ink, 1.0)
    p = at(f, 6.4, -2.5)
    q = [add(p, add(mul(s.fwd, x), mul(s.up, y))) for x, y in ((-1.1, 0.1), (-0.8, 1.5), (-0.1, 0.8), (0.5, 1.7), (1.0, 0.1))]
    g.fill(g.mask(polys=[q]), CRIMSON, shade=0.2, hi=0.1)
    g.line([add(p, mul(s.fwd, -1.3)), add(p, mul(s.fwd, 1.2))], 1.0, jm.ink, 1.0)
    g.commit()
    g = f.cv.group()                                                    # cravat
    c = at(f, 1.5, b['chest'] * 0.62)
    g.fill(g.mask(polys=[catmull([add(c, (-1.5, -0.7)), add(c, (1.4, -0.7)), add(c, (1.7, 0.8)), add(add(c, mul(s.up, -4.2)), (0.5, 0)), add(add(c, mul(s.up, -4.4)), (-0.8, 0)), add(c, (-1.8, 0.9))], True, 4)]),
           CRIMSON, shade=0.5, hi=0.35)
    g.line([add(c, (-1.2, 0.5)), add(c, (0.2, 1.0)), add(c, (1.3, 0.4))], 0.8, CRIMSON.shadow, 1.0)
    g.dot(c[0] + 0.2, c[1] + 1.7, 0.55, (255, 248, 232))
    g.dot(c[0] + 0.05, c[1] + 1.55, 0.22, (255, 255, 255))
    g.commit()
    g = f.cv.group()                                                    # wing collar: tall, and two points folded down
    c = at(f, 0.0, 0.5)
    g.fill(g.mask(polys=[catmull([add(c, (-2.6, -2.5)), add(c, (2.0, -2.5)), add(c, (2.2, 0.8)), add(c, (-2.4, 0.9))], True, 3)]), WHITE, shade=0.4, hi=0.0)
    for pts in ([(0.0, -2.2), (1.5, 0.2), (0.2, 1.9), (-0.9, 0.0)], [(1.7, -2.3), (3.2, -0.2), (2.5, 1.5), (1.6, 0.0)]):
        w = [add(c, p) for p in pts]
        g.fill(g.mask(polys=[w]), WHITE, shade=0.3, hi=0.0)
        g.line(w + [w[0]], 0.75, (120, 108, 150), 1.0)
    g.commit()


def pin_legs(f, steps):
    """Thin stripes down the trousers."""
    def ex(name, cov):
        hj, kn, an, r0, r1, r2 = leg_of(f, leg_parts(f, name)[0])
        t, l_, m = limb(f, [hj, kn, an], [r0, r1, r2])
        tint(f.cv.col, cov & m & (t < math.dist(hj, kn) + math.dist(kn, an) - 0.6) & stripes(l_, 1.55, 0.30, 0.3), f.L.pants.base, (118, 108, 168))
    return after(steps, ('leg_f', 'lower'), ex)(f)


def crow(f, top, ax, k=1.0):
    """An ivory crow, wings folded, who has heard it all before. ax: up along the cane."""
    n = (-ax[1], ax[0])

    def T(x, y):
        return add(top, add(mul(n, x * k), mul(ax, y * k)))
    g = f.cv.group(line_tx=0.8)
    body = catmull([T(-0.6, -0.4), T(0.8, -0.3), T(1.3, 0.9), T(1.15, 2.0), T(0.9, 3.4), T(0.0, 3.9), T(-0.9, 3.3), T(-1.0, 2.2), T(-1.5, 1.2), T(-3.3, 0.1), T(-3.0, -0.6), T(-1.6, -0.2)], True, 5)
    g.fill(g.mask(polys=[body, [T(0.6, 3.5), T(3.1, 2.5), T(0.9, 2.3)]]), IVORY, shade=0.4 * k, hi=0.3 * k)
    g.line([T(0.4, 1.4), T(-0.8, 0.9), T(-2.5, 0.0)], 0.75, IVORY.shadow, 1.0)
    g.line([T(0.9, 2.95), T(2.4, 2.62)], 0.65, IVORY.shadow, 1.0)
    e = T(0.35, 3.1)
    g.dot(e[0], e[1], 0.34 * k, INK)
    g.commit()


def cane(f, steps):
    p = f.s.pose
    how = p.get('cane')
    if how is None:
        return steps
    s = f.s

    def draw():
        h = s.fist_f if p.get('cane_far') else s.fist_n
        if how == 'floor':
            tip, over = (h[0] + p.get('cane_dx', 0.8), -0.3), 1.6
        elif how == 'tuck':
            a = lerp(s.sh_n, s.elb_n, 0.62)
            d = (math.cos(math.radians(204.0)), -math.sin(math.radians(204.0)))
            tip, h, over = add(a, mul(d, 18.0)), add(a, mul(d, -4.0)), 0.0
        else:
            a = math.radians(how)
            tip, over = add(h, mul((math.cos(a), math.sin(a)), p.get('cane_len', 20.0))), 2.6
        ax = norm(sub(h, tip))
        top = add(h, mul(ax, over))
        g = f.cv.group(line_tx=0.9)
        g.fill(g.mask(polys=[seg_quad(top, tip, 0.86, 0.62)]), EBONY, shade=0.35, hi=0.35)
        t2 = add(tip, mul(ax, 1.7))
        g.fill(g.mask(polys=[seg_quad(t2, tip, 0.72, 0.62)]), STEEL, shade=0.25, hi=0.2)
        g.fill(g.mask(polys=[seg_quad(top, add(top, mul(ax, -1.2)), 1.0, 1.0)]), BRASS, shade=0.3, hi=0.25)
        g.commit()
        crow(f, top, ax)
    if how == 'tuck':
        return insert(steps, 'arm_n', 'cane', draw, before=True)
    return insert(steps, 'arm_f' if p.get('cane_far') else 'arm_n', 'cane', draw, before=True)


# ============================================================================= Harrow and Stone

FLAT = {'happy': 'firm', 'angry': 'cross', 'surprised': 'lift', 'sad': 'tear'}


def twin_face(f, steps):
    """Two faces, one expression. It moves by a millimetre when the occasion demands it."""
    e0 = f.s.pose['expr']
    if e0 in ('ko', 'dizzy'):
        return steps
    f.s.pose = dict(f.s.pose, expr={'talk': 'talk', 'talk_b': 'talk', 'pain': 'breath', 'pain_open': 'normal', 'surprised': 'normal', 'sad': 'normal'}.get(e0, 'normal'))
    own_nose(f, [(0.82, 0.16), (0.98, 0.20), (1.14, 0.38), (1.20, 0.50), (1.10, 0.60), (0.94, 0.60), (0.80, 0.52)], [(0.95, 0.17), (1.10, 0.33), (1.21, 0.49), (1.11, 0.60)],
             [(1.08, 0.60), (0.94, 0.61), (0.82, 0.54)])
    lined(f, [(0.20, 0.44), (0.34, 0.48), (0.48, 0.44)], [(0.56, 0.95), (0.64, 0.92), (0.74, 0.95)], [(0.40, 0.62), (0.33, 0.72), (0.34, 0.86)])
    f.brows = lambda g, e: [g.paint_flat(g.mask(polys=[f.HP(ribbon([(x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2 - 0.02), (x1, y1)], [0.07, 0.10, 0.08]))]), f.L.brow)
                            for x0, y0, x1, y1 in _twin_brows(e0)]
    old = f.mouth

    def mouth(g, e):
        if e['mouth'] == 'open_small':
            return old(g, e)
        k = {'happy': -0.05, 'sad': 0.03}.get(e0, 0.0)
        g.line(f.HP([(0.42, 0.76 + k), (0.62, 0.755), (0.84, 0.75 + (k if k > 0 else 0.0))]), 1.15, lerp_c(f.L.skin.shadow, (92, 24, 40), 0.6))
        if e0 == 'sad':                                                 # one tear, correctly formed
            c = f.H((0.30, 0.62))
            r = 0.085 * f.R
            g.paint_flat(g.mask(polys=[catmull([add(c, (0, -2.1 * r)), add(c, (r, 0.2 * r)), add(c, (0, 1.2 * r)), add(c, (-r, 0.2 * r))], True, 4)]), (150, 214, 255))
            g.dot(c[0] - 0.3 * r, c[1], 0.3 * r, (255, 255, 255))
    f.mouth = mouth
    return steps


def _twin_brows(e0):
    y = -0.20
    if e0 == 'surprised':
        return (0.14, y - 0.18, 0.50, y - 0.16), (0.68, y, 0.93, y)
    if e0 in ('angry', 'shout', 'effort', 'fight'):
        return (0.14, y - 0.02, 0.50, y + 0.06), (0.68, y + 0.06, 0.93, y - 0.02)
    if e0 == 'sad':
        return (0.14, y + 0.03, 0.50, y - 0.03), (0.68, y - 0.03, 0.93, y + 0.03)
    return (0.14, y, 0.50, y), (0.68, y, 0.93, y)


def bowler(f, mat):
    """A hard round hat with a curled brim and a ribbon; it has never been seen off."""
    H = f.HP
    g = f.cv.group()
    crown = catmull([(-0.98, -0.44), (-1.02, -0.92), (-0.72, -1.42), (0.0, -1.62), (0.68, -1.46), (0.98, -0.98), (0.98, -0.52), (0.0, -0.38)], True, 6)
    m = g.fill(g.mask(polys=[H(crown)]), mat, shade=0.9, hi=0.5)
    rib = [(-1.1, -0.72), (0.0, -0.62), (1.1, -0.78), (1.1, -0.30), (-1.1, -0.30)]
    g.fill(g.mask(polys=[H(rib)]) * m, Mat((120, 34, 66), (76, 20, 52), (182, 76, 104)), shade=0.3, hi=0.15)
    g.line(H([(-0.70, -1.12), (-0.46, -1.32), (-0.14, -1.42)]), 1.6, mat.light, 1.0)
    bw = [(-0.72, -0.76), (-0.42, -0.84), (-0.40, -0.44), (-0.72, -0.44)]
    g.fill(g.mask(polys=[H(bw)]) * m, Mat((120, 34, 66), (76, 20, 52), (182, 76, 104)), shade=0.2, hi=0.15)
    g.commit()
    g = f.cv.group()
    brim = catmull([(-1.44, -0.66), (-1.30, -0.44), (-0.70, -0.34), (0.10, -0.32), (0.90, -0.42), (1.34, -0.56), (1.42, -0.76), (1.24, -0.68), (0.80, -0.56), (0.0, -0.48), (-0.80, -0.52), (-1.26, -0.62)], True, 5)
    g.fill(g.mask(polys=[H(brim)]), mat, shade=0.18, hi=0.22)
    g.commit()


wear.HATS['bowler'] = bowler
CHALK = (138, 154, 214)


def chalk_db(f, J_, jm):
    """A double-breasted jacket the size of a door: chalk stripes, six buttons, peaked lapels, a red carnation."""
    s, b = f.s, f.b
    T = b['torso']
    d = f.drag('hem', 0.8)
    seated = s.pose['seat'] is not None
    g = f.cv.group(occlude=0.3)
    u, v = uv(f)
    drop = 1.2 if seated else 3.0
    m = g.mask(polys=[f.torso_points(expand=0.6, hem_drop=drop)]) * (u < T + drop * 0.75 + np.clip(-v, 0, 9) * 0.06)
    if not seated and abs(s.lean) < 50:
        fl = [hp(f, 1.6, -b['hip'] - 0.4), hp(f, 1.6, -1.0), add(hp(f, -3.4, -1.0), (d[0] * 0.5, 0)), add(hp(f, -3.6, -b['hip'] - 1.2), (d[0], d[1] * 0.3))]
        m = np.maximum(m, g.mask(polys=[fl]))
    g.fill(m, jm, shade=1.3, hi=0.55)
    tint(g.img_col, stripes(v + 0.012 * (u - 8) * v, 2.5, 0.22, 0.22) * m, jm.base, CHALK)
    c0 = b['chest'] * 0.40
    edge = [at(f, 6.6, c0 + 2.9), at(f, T * 0.8, c0 + 2.7), at(f, T + drop * 0.7, c0 + 1.6)]
    g.line(edge, 1.1, jm.ink, 1.0)
    for x in (-3.2, 1.5):                                               # six buttons
        for k in range(3):
            c = at(f, 8.0 + 2.7 * k, c0 + x + 0.1 * k)
            g.dot(c[0], c[1], 0.86, jm.ink)
            g.dot(c[0] - 0.05, c[1] - 0.05, 0.66, BRASS.base)
            g.dot(c[0] - 0.22, c[1] - 0.25, 0.26, BRASS.light)
    fl = at(f, T - 1.0, -b['waist'] * 0.42)
    q = [add(fl, add(mul(s.fwd, x), mul(s.up, y))) for x, y in ((-2.4, 0.4), (2.3, 0.4), (2.2, -1.2), (-2.3, -1.2))]
    g.fill(g.mask(polys=[q]) * (g.img_a > 0.5), jm.darker(0.12), shade=0.3, hi=0.3)
    g.line(q + [q[0]], 0.8, jm.ink, 0.9)
    pk = at(f, 6.0, -3.6)
    g.fill(g.mask(polys=[[add(pk, add(mul(s.fwd, x), mul(s.up, y))) for x, y in ((-1.6, 0.0), (-1.4, 1.1), (1.3, 1.3), (1.5, 0.0))]]), WHITE, shade=0.2, hi=0.0)
    g.line([add(pk, mul(s.fwd, -1.9)), add(pk, mul(s.fwd, 1.8))], 1.0, jm.ink, 1.0)
    g.commit()
    g = f.cv.group()                                                    # shirt front, tie
    w = [at(f, -0.6, c0 - 3.4), at(f, -0.4, c0 + 2.6), at(f, 7.0, c0 + 1.2)]
    g.fill(g.mask(polys=[w]), WHITE, shade=0.4, hi=0.0)
    t = [at(f, 0.3, c0 - 1.0), at(f, 0.3, c0 + 0.8), at(f, 1.6, c0 + 0.3), at(f, 6.4, c0 + 1.5), at(f, 6.6, c0 + 0.4), at(f, 1.6, c0 - 0.4)]
    g.fill(g.mask(polys=[t]), Mat((120, 34, 66), (76, 20, 52), (182, 76, 104)), shade=0.3, hi=0.2)
    g.commit()
    for side in (1, 0):                                                 # peaked lapels
        g = f.cv.group(line_tx=0.8)
        if side:
            lap = [at(f, -0.6, c0 + 1.8), at(f, 0.9, c0 + 4.6), at(f, 2.4, c0 + 4.9), at(f, 3.0, c0 + 3.7), at(f, 7.4, c0 + 1.4)]
        else:
            lap = [at(f, -0.8, c0 - 3.6), at(f, 1.4, c0 - 6.3), at(f, 1.6, c0 - 5.2), at(f, 0.8, c0 - 7.6), at(f, 3.6, c0 - 6.0), at(f, 7.6, c0 + 1.2)]
        lm = g.mask(polys=[lap])
        g.fill(lm, jm, shade=0.5, hi=0.4)
        if not side:
            tint(g.img_col, stripes(v + u * 0.5, 2.5, 0.2, 0.3) * lm, jm.base, CHALK)
        g.commit()
    g = f.cv.group(line_tx=0.8)                                         # the carnation
    c = at(f, 4.1, c0 + 4.0)
    pet = [(c[0] + 1.3 * math.cos(a), c[1] + 1.2 * math.sin(a), 0.95) for a in np.linspace(0, 2 * math.pi, 8)[:-1]]
    red = Mat((240, 52, 58), (168, 24, 54), (255, 136, 116))
    g.fill(g.mask(circles=pet + [(c[0], c[1], 1.4)]), red, shade=0.5, hi=0.3)
    for a in np.linspace(0.4, 2 * math.pi + 0.4, 6)[:-1]:
        g.line([c, (c[0] + 1.4 * math.cos(a), c[1] + 1.3 * math.sin(a))], 0.6, red.shadow, 1.0)
    g.dot(c[0] - 0.3, c[1] - 0.4, 0.4, red.light)
    g.commit()
    g = f.cv.group(line_tx=0.8)                                         # collar points
    for pts in ([(-1.0, c0 - 3.4), (-1.0, c0 - 0.6), (1.9, c0 - 1.4), (1.3, c0 - 3.8)], [(-1.0, c0 + 0.4), (-0.6, c0 + 2.6), (1.6, c0 + 2.6), (1.7, c0 + 1.0)]):
        g.fill(g.mask(polys=[[at(f, *p) for p in pts]]), WHITE, shade=0.3, hi=0.0)
    g.commit()


def chalk(f, steps):
    """The stripes go on down the sleeves and the trousers."""
    base = f.L.jmat.base

    def ex(name, cov):
        if name.startswith('arm'):
            sh, el, wr, r0, r1, r2 = arm_of(f, arm_side(name))
            t, l_, m = limb(f, [sh, el, wr], [r0 + 0.6, r1 + 0.6, r2 + 0.6])
            tint(f.cv.col, cov & m & (t < math.dist(sh, el) + math.dist(el, wr) * 0.72) & stripes(l_, 2.5, 0.22, 0.4), base, CHALK)
            if arm_side(name) == 'n':                                   # the shoulder seam and three buttons at the cuff
                g = overlay(f)
                d = norm(sub(el, sh))
                n = perp(d)
                g.line(catmull([add(add(sh, mul(n, -r0)), mul(d, 1.2)), add(sh, mul(d, 2.0)), add(add(sh, mul(n, r0)), mul(d, 1.0))], False, 4), 0.9, f.L.jmat.shadow, 0.9)
                d2 = norm(sub(wr, el))
                for k in range(3):
                    p = add(lerp(el, wr, 0.44 + 0.10 * k), mul(perp(d2), 0.55 * r2))
                    g.dot(p[0], p[1], 0.36, BRASS.base)
                g.commit()
            return
        hj, kn, an, r0, r1, r2 = leg_of(f, leg_parts(f, name)[0])
        t, l_, m = limb(f, [hj, kn, an], [r0, r1, r2])
        tint(f.cv.col, cov & m & (t < math.dist(hj, kn) + math.dist(kn, an) - 1.0) & stripes(l_, 2.5, 0.22, 0.35), base, CHALK)
    return after(steps, ('arm_n', 'arm_f', 'leg_f', 'lower'), ex)(f)


def spats(f, steps):
    """White spats with a row of buttons."""
    s, b = f.s, f.b

    def ex(name, cov):
        side = leg_parts(f, name)[0]
        an, toe = (s.ank_n, s.toe_n) if side == 'n' else (s.ank_f, s.toe_f)
        kn = s.knee_n if side == 'n' else s.knee_f
        a = math.radians(toe)
        k = b['foot']

        def T(x, y):
            return add(an, rot((x * k, y * k), a))
        far = side == 'f'
        g = f.cv.group(line_tx=0.8)
        r = 1.55 * b['limb'] + 0.25
        up = norm(sub(kn, an))
        n = perp(up)
        n = n if n[0] > 0 else mul(n, -1)
        top = add(an, mul(up, 1.4))
        pts = [add(top, mul(n, -r)), add(top, mul(n, r)), T(2.9, 0.1), T(2.4, 0.9), T(-1.9, 0.9), T(-2.2, -0.2)]
        g.fill(g.mask(polys=[pts]), f._far(WHITE, far), shade=0.5, hi=0.0)
        for i in range(3):
            p = lerp(add(top, mul(n, -r * 0.1)), T(0.2, 0.5), (i + 0.5) / 3)
            g.dot(p[0], p[1], 0.32, (60, 50, 90))
        g.commit()
    return after(steps, ('leg_f', 'lower'), ex)(f)


# ============================================================================= things in the hand

def things(f, steps):
    p = f.s.pose
    if p.get('book'):
        steps = insert(steps, 'arm_f', 'book', lambda: _book(f))
    k = p.get('gift')
    if k:
        steps = insert(steps, 'arm_n', 'gift', lambda: GIFTS[k](f), before=k in ('envelope', 'paper', 'papers', 'bowl', 'sheets'))
    return steps


def _book(f):
    """The law, open: red leather, two pages, a ribbon."""
    c = add(f.s.fist_f, (1.0, -1.5))
    a = math.radians(f.s.pose.get('book_ang', 0.0))

    def T(x, y):
        return add(c, rot((x, y), a))
    g = f.cv.group()
    leather = Mat((214, 62, 52), (140, 30, 50), (250, 128, 100))
    g.fill(g.mask(polys=[[T(-6.0, -2.9), T(0.0, -0.8), T(0.6, 2.4), T(-5.2, 0.9)], [T(0.0, -0.8), T(6.0, -4.0), T(6.8, -0.4), T(0.6, 2.4)]]), leather, shade=0.4, hi=0.2)
    g.commit()
    g = f.cv.group(line_tx=0.8)
    l_ = catmull([T(-5.6, -3.5), T(-2.6, -3.0), T(0.0, -1.5), T(0.4, 1.4), T(-2.2, 0.5), T(-4.9, 0.1)], True, 3)
    r_ = catmull([T(0.0, -1.5), T(2.4, -3.8), T(5.6, -4.6), T(6.3, -1.2), T(3.2, -0.5), T(0.4, 1.4)], True, 3)
    g.fill(g.mask(polys=[l_]), PAPER.darker(0.04), shade=0.4, hi=0.0)
    g.fill(g.mask(polys=[r_]), PAPER, shade=0.4, hi=0.0)
    for i in range(3):
        g.line([T(-4.7 + 0.1 * i, -2.6 + 0.85 * i), T(-0.8 + 0.1 * i, -1.2 + 0.85 * i)], 0.65, (120, 100, 140), 1.0)
        g.line([T(1.0 + 0.1 * i, -1.6 + 0.85 * i), T(5.0 + 0.1 * i, -3.6 + 0.85 * i)], 0.65, (120, 100, 140), 1.0)
    g.line([T(0.0, -1.5), T(0.4, 1.4)], 0.9, (150, 120, 140), 1.0)
    g.commit()
    g = f.cv.group(line_tx=0.7)
    g.fill(g.mask(polys=[ribbon([T(0.4, 1.4), T(0.9, 3.2), T(0.5, 4.8)], [0.45, 0.45, 0.45])]), BRASS, shade=0.2, hi=0.0)
    g.commit()


def _envelope(f, seal=(212, 38, 62)):
    s = f.s
    c = add(s.fist_n, (2.4, -1.4) if not s.pose.get('low') else (2.4, 0.2))
    a = math.radians(s.pose.get('gift_ang', -12.0))

    def T(x, y):
        return add(c, rot((x, y), a))
    g = f.cv.group()
    g.fill(g.mask(polys=[[T(-4.0, -2.5), T(4.0, -2.5), T(4.0, 2.5), T(-4.0, 2.5)]]), PAPER, shade=0.45, hi=0.0)
    g.line([T(-3.9, -2.3), T(0.0, 0.7), T(3.9, -2.3)], 0.9, (150, 130, 160), 1.0)
    g.dot(*T(0.0, 0.5), 0.95, lerp_c(seal, (60, 0, 30), 0.4))
    g.dot(*T(-0.1, 0.4), 0.72, seal)
    g.commit()


def _paper(f):
    """One sheet."""
    s = f.s
    c = add(s.fist_n, (1.8, -2.2))
    a = math.radians(s.pose.get('gift_ang', 10.0))

    def T(x, y):
        return add(c, rot((x, y), a))
    g = f.cv.group()
    g.fill(g.mask(polys=[[T(-2.6, -3.4), T(2.6, -3.4), T(2.6, 3.4), T(-2.6, 3.4)]]), PAPER, shade=0.4, hi=0.0)
    for i in range(4):
        g.line([T(-1.8, -2.2 + i * 1.25), T(1.8 - 0.8 * (i == 3), -2.2 + i * 1.25)], 0.65, (120, 100, 150), 1.0)
    g.commit()


def _papers(f):
    """A sheaf, fanned out."""
    s = f.s
    a0 = s.pose.get('gift_ang', -30.0)
    for k in (-26.0, -9.0, 8.0, 25.0):
        a = math.radians(a0 + k)
        d, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))

        def T(x, y):
            return add(s.fist_n, add(mul(d, x), mul(n, y)))
        g = f.cv.group(line_tx=0.8)
        g.fill(g.mask(polys=[[T(-0.5, -2.2), T(7.6, -2.6), T(7.8, 2.6), T(-0.5, 2.2)]]), PAPER, shade=0.4, hi=0.0)
        for i in range(3):
            g.line([T(2.0, -1.5 + 1.4 * i), T(6.6, -1.7 + 1.5 * i)], 0.6, (120, 100, 150), 1.0)
        g.commit()


def _bowl(f):
    """Soup, and the steam that says it is hot."""
    c = add(f.s.fist_n, (1.6, -1.5))
    st = f.s.pose.get('steam', 0.0)
    g = f.cv.group(inner_line=False)
    for x, h in ((-1.6, 6.0), (1.0, 7.6)):
        pts = [add(c, (x + 0.8 * math.sin(t * 1.1 + st + x), -3.0 - h * t / 6)) for t in np.linspace(0, 6, 12)]
        g.fill(g.mask(polys=[ribbon(pts, [0.15 + 0.42 * math.sin(math.pi * i / 11) for i in range(12)])]), Mat((255, 252, 246)), shade=0.0, hi=0.0)
    g.img_a *= 0.8
    g.commit()
    blue = Mat((86, 158, 226), (44, 98, 176), (182, 222, 255))
    g = f.cv.group()
    g.fill(g.mask(polys=[catmull([add(c, p) for p in ((-5.0, -2.4), (-3.9, 1.0), (-1.8, 2.4), (1.8, 2.4), (3.9, 1.0), (5.0, -2.4))], True, 4)]), blue, shade=0.6, hi=0.4)
    g.line([add(c, (-4.4, 0.0)), add(c, (0.0, 0.9)), add(c, (4.4, 0.0))], 1.1, (255, 252, 246), 1.0)
    g.fill(g.mask(polys=[ellipse_pts(c[0], c[1] - 2.4, 5.1, 1.35, 0, 24)]), Mat((255, 250, 236)), shade=0.0, hi=0.0)
    g.fill(g.mask(polys=[ellipse_pts(c[0], c[1] - 2.3, 4.3, 0.95, 0, 24)]), Mat((240, 150, 60)), shade=0.0, hi=0.0)
    for x, col in ((-2.0, (250, 214, 90)), (0.4, (96, 170, 80)), (2.1, (226, 90, 50))):
        g.dot(c[0] + x, c[1] - 2.35, 0.5, col)
    g.commit()


def _stamp(f):
    """The city's rubber stamp: a turned handle, a brass band, red rubber."""
    s = f.s
    a = math.radians(s.pose.get('gift_ang', 0.0))
    c = s.fist_n

    def T(x, y):
        return add(c, rot((x, y), a))
    g = f.cv.group(line_tx=0.9)
    g.fill(g.mask(polys=[catmull([T(-0.8, 2.8), T(-0.7, -0.6), T(-1.5, -1.9), T(-1.0, -3.4), T(0.0, -3.8), T(1.0, -3.4), T(1.5, -1.9), T(0.7, -0.6), T(0.8, 2.8)], True, 4)]), BEECH, shade=0.4, hi=0.35)
    g.fill(g.mask(polys=[[T(-2.5, 2.4), T(2.5, 2.4), T(2.5, 3.7), T(-2.5, 3.7)]]), BRASS, shade=0.3, hi=0.25)
    g.fill(g.mask(polys=[[T(-2.2, 3.7), T(2.2, 3.7), T(2.2, 4.6), T(-2.2, 4.6)]]), CRIMSON, shade=0.25, hi=0.0)
    g.commit()


def _small(f):
    """A letter, a thin old thing from an envelope."""
    c = add(f.s.fist_n, (2.0, -1.5))
    g = f.cv.group()
    g.fill(g.mask(polys=[[add(c, p) for p in ((-2.6, -1.2), (2.4, -1.9), (2.8, 0.9), (-2.2, 1.6))]]), Mat((250, 224, 170), (206, 164, 126), (255, 246, 214)), shade=0.35, hi=0.0)
    g.line([add(c, (-1.8, -0.2)), add(c, (2.0, -0.8))], 0.7, (150, 100, 100), 1.0)
    g.commit()


def _coin(f):
    c = add(f.s.fist_n, (1.3, -1.7))
    g = f.cv.group(line_tx=0.8)
    g.fill(g.mask(circles=[(c[0], c[1], 1.25)]), STEEL, shade=0.3, hi=0.3)
    g.dot(c[0] - 0.3, c[1] - 0.35, 0.36, (255, 255, 255))
    g.commit()


GIFTS = {'envelope': _envelope, 'paper': _paper, 'papers': _papers, 'bowl': _bowl, 'stamp': _stamp, 'note': _small, 'coin': _coin}

wear.COATS.update(attorney=attorney, chalk_db=chalk_db)
wear.WEAR.update(tower_face=tower_face, quill_face=quill_face, quill_hair=quill_hair, halfmoons=halfmoons, attorney_vest=attorney_vest, crow_tails=crow_tails, pin_legs=pin_legs,
                 quill_cuffs=cuffs_of(WHITE, BRASS.base), cane=cane, twin_face=twin_face, chalk=chalk, spats=spats, twin_cuffs=cuffs_of(WHITE, BRASS.base, 0.74, 0.90, 0.85), things=things)


# ============================================================================= poses

def wide(body, fn, back=30.0, front=28.0, top=26.0):
    """The same movements on a larger sheet of paper: coats, canes and levers reach further than arms and legs."""
    def go(A):
        A, b = fn(A) or A, rig.body_for(dict(body=body))
        for name, an in list(A.items()):
            fr = []
            for p in an['frames']:
                s = rig.solve(p, b)
                xs, ys = zip(s.head_c, s.hip, s.neck_base, s.fist_n, s.fist_f)
                o = p.get('bounds') or (0.0, 0.0, 0.0, 0.0)
                c = 22.0 if isinstance(p.get('cane'), (int, float)) else 0.0
                fr.append(dict(p, bounds=(min(min(xs) - max(back - 10, c), s.hip[0] - back, o[0]), min(min(ys) - top, s.fist_n[1] - c, o[1]), max(max(xs) + max(c, front - 12), s.hip[0] + front, o[2]), max(9.0, o[3]))))
            A[name] = dict(an, frames=fr)
        return A
    return go


def aloft(A, body, brim=1.0, wave=False):
    """Carrying and throwing: the near hand behind the hat, the far one before the face, both to be seen and the face free; what they hold lies between them.
    wave: how far below the middle of the head the waving hand is held (beside the face, never before it); cheer likewise."""
    b = rig.body_for(dict(body=body))
    R = b['R']
    for name, few in (('carry', 9), ('carry_walk', 9), ('throw', 2)):
        if name not in A:
            continue
        fr = list(A[name]['frames'])
        for i, p in enumerate(fr[:few]):
            s = rig.solve(p, b)
            hx, hy = s.head_c
            fr[i] = dict(p, hf=(hx + R * brim + 3.6, hy - 0.46 * R), hn=(hx - R * brim - 4.0, hy - 0.62 * R), eb_n='down', eb_f='down', hand_n='open', hand_f='open', fist_ang_n=-98.0, fist_ang_f=-80.0, twist=0.7,
                         near_arm_back=False, far_arm_front=False, carry_pt=(1.0, s.fist_n[1] + 3.0))
        A[name] = dict(A[name], frames=fr)
    if wave:
        fr = []
        for i, p in enumerate(A['wave']['frames']):
            s = rig.solve(p, b)
            fr.append(dict(p, hn_at=None, hn=(s.head_c[0] + R + 5.6 + (0.0, 2.2, 0.0, -1.2)[i % 4], s.head_c[1] + wave * R), hand_n='open', eb_n='down', fist_ang_n=(-84.0, -62.0, -84.0, -100.0)[i % 4], near_arm_back=False))
        A['wave'] = dict(A['wave'], frames=fr)
    if wave and 'cheer' in A:
        A['cheer'] = dict(A['cheer'], frames=[p if i == 0 else dict(p, hn=p['hf'], hf=p['hn'], twist=0.7, near_arm_back=False, far_arm_front=False) for i, p in enumerate(A['cheer']['frames'])])
    return A


def quill_anims(A):
    """He walks, he lectures, he raps. Nothing about it is hurried."""
    T = [2 * math.pi * i / 6 for i in range(6)]
    up = dict(hip=(0.0, -17.7), twist=0.4, lean=-1.0, tilt=-3.0, expr='normal', fn=(3.0, 0.0), ff=(-3.0, 0.0), toe_n=-6.0)
    for name, an in A.items():
        for i, p in enumerate(an['frames']):
            fist = p['hand_n'] == 'fist'
            p['cane'] = p['wang'] if fist else -40.0
            p['hand_n'] = 'fist'
            if name.startswith('punch') or name in ('run_punch', 'jump_punch'):
                p['cane'] = -14.0
            if name in ('carry', 'carry_walk', 'pickup', 'throw'):
                p['cane'] = None
            if name in ('run',):
                p['cane'] = 158.0
            if name == 'knockdown':
                p['cane'] = (-70.0, -110.0, 4.0, 4.0, 4.0)[min(i, 4)]
            if name == 'getup':
                p['cane'] = 'floor' if i > 0 else 4.0
            if name == 'dizzy':
                p['cane'] = 'floor'
            if name == 'guard':
                p['cane'] = -92.0
    A['idle'] = dict(frames=[S(**dict(up, hip=(0.0, -17.7 - 0.22 * math.sin(t)), lean=-1.0 - 0.8 * math.sin(t - 0.4), tilt=1.0 + 0.8 * math.sin(t), hn=(7.2, -20.8), hand_n='fist', cane='floor', cane_dx=1.8,
                                          hf=(13.0, -28.6 + 0.4 * math.sin(t - 0.6)), hand_f='open', fist_ang_f=-6.0, eb_f='down', book=True, far_arm_front=True, look=(1.0, 0.7 if i < 4 else 0.0), expr='normal',
                                          blink=(i == 3))) for i, t in enumerate(T)], fps=6, loop=True, vel=[(0, 0.2 * math.cos(t)) for t in T])
    fr, v = poses.cycle(8, 34.0, 0.62, 2.6, 0.0, 'civ', 'normal', base=RELAX)
    for i, p in enumerate(fr):
        p.update(cane=84.0 + 22.0 * math.sin(2 * math.pi * i / 8 + 2.4), cane_len=17.0, hand_n='fist', tilt=p['tilt'] - 2.0)
    A['walk'] = dict(frames=fr, fps=12, loop=True, stride=34.0, vel=v)

    def lec(k, **kw):
        """The lecture: finger up, the book open, the cane under the arm."""
        return S(**dict(dict(up, hip=(0.0, -17.7 - 0.2 * k), cane='tuck', book=True, far_arm_front=True, hf=(13.4, -23.6), hand_f='open', fist_ang_f=-6.0, eb_f='down', hn=(14.0, -39.0), hand_n='point',
                             eb_n='down', fist_ang_n=-84.0, expr='talk'), **kw))
    A['talk'] = dict(frames=[lec(0.0, expr='normal', hn=(7.6, -30.0), fist_ang_n=-60.0, hand_n='relax', look=(1.0, 0.6), tilt=3.0),
                             lec(0.6, expr='talk'), lec(1.0, expr='talk_b', hn=(14.4, -41.0), fist_ang_n=-78.0, tilt=-6.0, lean=-2.5),
                             lec(0.4, expr='talk', hn=(15.0, -35.4), fist_ang_n=-30.0, lean=3.0, tilt=-1.0)], fps=5, loop=True, vel=[(0, 0)] * 4)
    A['stand'] = _own_stand(dict(up, hn=(9.4, -20.4), hf=(9.8, -21.0), hand_n='fist', hand_f='fist', eb_n='back', eb_f='down', cane='floor', cane_dx=0.6, fn=(2.0, 0.0), ff=(-2.6, 0.0), expr='normal'))
    A['offer'] = seqs([S(**dict(up, hn=(8.4, -25.0), hand_n='fist', eb_n='down', gift='envelope', gift_ang=-30.0, cane='floor', cane_far=True, cane_dx=-0.6, hf=(4.0, -19.6), hand_f='fist', expr='normal', tilt=4.0,
                                look=(1.0, 0.8))),
                       S(**dict(up, hn=(15.0, -27.0), hand_n='fist', eb_n='down', fist_ang_n=-6.0, gift='envelope', cane='floor', cane_far=True, cane_dx=-0.8, hf=(3.6, -19.6), hand_f='fist', lean=5.0, expr='wry')),
                       S(**dict(up, hn=(14.7, -26.6), hand_n='fist', eb_n='down', fist_ang_n=-6.0, gift='envelope', cane='floor', cane_far=True, cane_dx=-0.8, hf=(3.6, -19.5), hand_f='fist', lean=4.4, expr='wry'))],
                      seq=[0, 0, 1, 1, 1, 2, 2, 2], loop_from=2)

    def bend(k, **kw):
        """Down to the floor with an envelope for a man who has stopped working."""
        return S(**dict(dict(hip=(-2.6 * k, -17.4 + 1.4 * k), lean=62.0 * k, tilt=-26.0 * k, fn=(4.0, 0.0), ff=(-4.0, 0.0), toe_f=16.0 * k, hn=(9.0 + 6.0 * k, -21.0 + 11.0 * k), hand_n='fist', eb_n='back',
                             gift='envelope', gift_ang=20.0 * k, low=True, cane='floor', cane_far=True, cane_dx=-0.6, hf=(6.0 + 6.0 * k, -20.0 - 0.5 * k), hand_f='fist', eb_f='back', expr='normal', look=(1.0, 0.8)), **kw))
    A['bend'] = seqs([bend(0.45), bend(1.0), bend(0.95, hn=(16.4, -10.6))], seq=[0, 1, 2, 1, 2], loop_from=1, fps=4)
    A['throw'] = dict(frames=[                                          # quill_papers: the sheaf goes behind him, then flat along the lane
        P(hip=(-1.0, -17.2), lean=-6.0, twist=0.5, ptwist=0.3, hn=(-9.0, -30.0), hf=(9.0, -24.0), eb_n='down', gift='papers', gift_ang=160.0, near_arm_back=True, cane='floor', cane_far=True, cane_dx=1.5, expr='fight', fn=(5.0, 0.0)),
        P(hip=(-1.2, -17.0), lean=-9.0, twist=0.7, ptwist=0.4, hn=(-11.0, -33.0), hf=(9.2, -24.0), eb_n='down', gift='papers', gift_ang=184.0, near_arm_back=True, cane='floor', cane_far=True, cane_dx=1.5, expr='fight', fn=(5.0, 0.0)),
        P(hip=(1.4, -16.6), lean=14.0, twist=-0.7, ptwist=-0.5, hn=(17.0, -30.0), hf=(3.0, -22.0), hand_n='open', cane='floor', cane_far=True, cane_dx=-1.0, expr='fight', fn=(7.0, 0.0), toe_f=26.0),
        P(hip=(1.0, -16.8), lean=9.0, twist=-0.5, hn=(14.0, -23.0), hf=(3.4, -22.0), hand_n='open', cane='floor', cane_far=True, cane_dx=-1.0, expr='normal', fn=(7.0, 0.0), toe_f=20.0)],
        contact=2, fps=12, vel=[(-0.4, 0), (-0.4, 0), (1.8, 0), (0.4, 0)])
    A['victory'] = dict(frames=[S(**dict(up, hn=(9.4, -20.4), hf=(9.8, -21.0), hand_n='fist', hand_f='fist', eb_n='back', eb_f='down', cane='floor', expr='normal')),
                                lec(0.0, book=False, hf=(2.0, -18.6), hand_f='relax', far_arm_front=False), lec(1.0, book=False, hf=(2.0, -18.6), hand_f='relax', far_arm_front=False, expr='wry'),
                                S(**dict(up, hn=(9.4, -20.0), hf=(9.8, -20.6), hand_n='fist', hand_f='fist', eb_n='back', eb_f='down', cane='floor', expr='wry', tilt=5.0))], fps=5, loop=False, vel=[(0, 0)] * 4)

    def floor(k, **kw):
        """On the boards against a shelf, the legs out in front, his glasses crooked. Correct all the same."""
        return S(**dict(dict(hip=(-5.4, -4.2), lean=-7.0 + 1.2 * k, tilt=6.0 - 1.0 * k, fn=(12.0, -0.8), ff=(10.4, -0.8), lift_n=True, lift_f=True, toe_n=-64.0, toe_f=-54.0, floor=True, crooked=1.0,
                             hn_at=('thigh_n', 0.62, 1.2), hf_at=('thigh_n', 0.74, 1.8), hand_n='relax', hand_f='relax', eb_n='back', eb_f='back', expr='normal'), **kw))
    A['sit_floor'] = seqs([floor(0.0), floor(1.0), floor(0.4, blink=True), floor(0.6, tilt=-4.0, look=(1.0, -0.4))], seq=[0, 0, 1, 1, 0, 0, 1, 1, 2, 0, 1, 1, 3, 3, 3, 0], fps=4)

    def reach(k, **kw):
        """The paper is a hand's breadth further than his arm."""
        return floor(0.0, **dict(dict(hip=(-5.0, -4.2), lean=20.0 + 8.0 * k, tilt=-16.0 - 4.0 * k, hn_at=None, hn=(15.0 + 2.6 * k, -21.4 - 2.0 * k), hand_n='open', eb_n='down', fist_ang_n=-20.0, look=(1.0, -0.4),
                                      hf_at=('abs', -9.4, -1.6), hand_f='relax', eb_f='back', expr='fight' if k > 0.5 else 'normal'), **kw))
    A['reach'] = seqs([reach(0.0), reach(1.0), reach(0.8, expr='breath')], seq=[0, 1, 1, 0, 1, 1, 2, 2], loop_from=1, fps=5)
    return A


def twin_anims(A):
    for p in A['idle']['frames'] + A['walk']['frames'] + A['guard']['frames']:
        p['twist'] = max(p['twist'], 0.5)
    st = dict(hip=(0.0, -17.6), lean=1.0, tilt=0.0, fn=(4.0, 0.0), ff=(-4.0, 0.0), twist=0.55, hn=(-1.4, -17.8), hf=(11.4, -18.4), hand_n='fist', hand_f='fist', eb_n='back', eb_f='fwd', expr='normal')
    A['stand'] = seqs([S(**st), S(**dict(st, hip=(0.0, -17.9), lean=0.4)), S(**dict(st, blink=True))], seq=[0, 0, 0, 1, 1, 1, 0, 0, 0, 1, 1, 1, 2, 0, 0, 1, 1, 1], fps=4)
    at_ = dict(hip=(0.0, -18.1), lean=-3.0, tilt=-1.0, fn=(1.2, 0.0), ff=(-1.4, 0.0), twist=0.55, hn=(-1.8, -16.4), hf=(6.6, -16.6), hand_n='fist', hand_f='fist', eb_n='back', eb_f='back', expr='normal')
    A['attention'] = seqs([S(**at_), S(**dict(at_, hip=(0.0, -18.2), lean=-3.6)), S(**dict(at_, blink=True))], seq=[0, 0, 0, 1, 1, 1, 0, 0, 0, 1, 1, 1, 2], fps=4)

    def bend(x, y, k, **kw):
        return S(**dict(dict(hip=(-4.4, -14.6 - k), lean=66.0, tilt=-34.0, fn=(4.6, 0.0), ff=(-4.4, 0.0), hn=(x, y), hf=(x + 4.5 - 9.0 * k, y - 0.4), hand_n='open', hand_f='open', eb_n='back', eb_f='back',
                             fist_ang_n=62.0, fist_ang_f=62.0, expr='normal', look=(1.0, 0.9)), **kw))
    A['bend'] = seqs([bend(9.0, -4.0, 0.0), bend(12.0, -3.4, 0.4), bend(10.0, -6.4, 0.9, gift='paper', hand_n='fist', gift_ang=70.0)], seq=[0, 0, 1, 1, 2, 2], fps=4)

    def sit(k, **kw):
        return S(**dict(dict(seat=14.0, hip=(-4.6, 4.6), lean=-1.0 - 0.6 * k, tilt=0.0, twist=0.45, fn=(6.2, 0.0), ff=(8.0, 0.0), hn_at=('thigh_n', 0.80, 0.9), hf_at=('thigh_f', 0.92, 0.9), hand_n='fist', hand_f='fist',
                             eb_n='back', eb_f='back', expr='normal'), **kw))
    A['sit'] = seqs([sit(0.0), sit(1.0), sit(0.3, blink=True)], seq=[0, 0, 0, 1, 1, 1, 0, 0, 0, 1, 1, 1, 2], fps=4)
    A['sit_talk'] = seqs([sit(0.0), sit(0.6, expr='talk', hn_at=None, hn=(9.0, -24.0), hand_n='open', eb_n='down'), sit(0.4, expr='talk')], seq=[0, 1, 2, 1, 2, 0], fps=5)
    return A



# ============================================================================= Georgina Crane

CREAMY = Mat((250, 234, 202), (216, 184, 168), (255, 251, 236))
VELVET = Mat((30, 112, 84), (16, 66, 66), (92, 172, 128))
HORSE = catmull([(-1.75, 0.15), (-1.35, -0.42), (-0.4, -0.50), (0.35, -0.62), (0.75, -1.45), (1.10, -1.62), (1.95, -1.05), (1.85, -0.72), (1.35, -0.85), (1.15, -0.25),
                 (1.05, 0.30), (1.70, 0.62), (1.45, 1.25), (1.15, 1.15), (1.25, 0.82), (0.55, 0.55), (-0.45, 0.52), (-1.05, 0.95), (-1.65, 1.35), (-1.80, 1.12), (-1.35, 0.70),
                 (-1.35, 0.30), (-2.05, 0.75), (-2.25, 0.35)], True, 3)


def lady_face(f, steps):
    """Tired, kind to nobody in particular, and no villain: lines at the eyes, a little rose on the lips."""
    express(f, {'normal': 'composed', 'neutral': 'composed', 'happy': 'gentle', 'fight': 'firm', 'grin': 'smile'})
    if f.s.pose['expr'] == 'gentle':
        f.s.pose = dict(f.s.pose, expr='tender')
    if f.s.pose['expr'] == 'firm':
        f.s.pose = dict(f.s.pose, expr='normal')
    own_nose(f, [(0.84, 0.18), (0.96, 0.22), (1.09, 0.38), (1.10, 0.48), (0.98, 0.54), (0.84, 0.50)], [(0.95, 0.20), (1.05, 0.33), (1.12, 0.45), (1.03, 0.53)], [(1.02, 0.54), (0.92, 0.55), (0.84, 0.52)])
    lined(f, [(0.18, 0.47), (0.32, 0.51), (0.46, 0.47)], [(0.46, 0.63), (0.41, 0.71), (0.42, 0.80)])
    f.L.brow = (150, 134, 168)
    old = f.mouth

    def mouth(g, e):
        if e['mouth'] in ('line', 'firm', 'frown', 'smile', 'soft', 'smirk'):
            up = {'smile': -0.03, 'soft': -0.03, 'smirk': -0.02, 'frown': 0.03}.get(e['mouth'], 0.0)
            g.paint_flat(g.mask(polys=[f.HP(catmull([(0.46, 0.735 + up), (0.58, 0.70), (0.66, 0.715), (0.73, 0.70), (0.82, 0.73 + up), (0.66, 0.80)], True, 4))]), (206, 98, 104))
        old(g, e)
    f.mouth = mouth
    return steps


def soft_bob(f, steps):
    """White, chin-long, parted on the left and brushed once this morning."""
    hm = Mat((248, 246, 255), (178, 182, 222), (255, 255, 255))
    f.front_hair = f.back_hair = lambda: None
    d = f.drag_local('hair', 0.5)
    dx, dy = d

    def back():
        head_piece(f, [[(-0.9, -0.6), (-1.24, 0.0), (-1.26 + dx, 0.62 + dy), (-0.98 + dx, 1.04 + dy), (-0.40 + dx, 1.08 + dy), (0.05, 0.86), (0.0, 0.0)]], hm.darker(0.06), shade=0.5, hi=0.0)

    def front():
        head_piece(f, [[(0.42, -0.98), (0.02, -1.20), (-0.60, -1.12), (-1.06, -0.70), (-1.24, -0.06), (-1.22 + dx, 0.56 + dy), (-0.94 + dx, 0.96 + dy), (-0.46 + dx, 1.00 + dy), (-0.12 + dx, 0.86 + dy),
                         (0.02 + dx, 0.62 + dy), (-0.08, 0.30), (-0.06, -0.10), (0.08, -0.42), (0.34, -0.66)],
                        [(0.28, -1.08), (0.70, -1.02), (1.02, -0.66), (1.12, -0.18), (1.06, 0.02), (0.96, -0.24), (0.76, -0.52), (0.46, -0.68), (0.20, -0.72)]], hm, shade=0.42, hi=0.28,
                   strands=[[(0.16, -0.86), (-0.38, -0.66), (-0.62, -0.10), (-0.60 + dx, 0.44 + dy)], [(-0.10, -1.02), (-0.72, -0.72), (-0.96, -0.08), (-0.92 + dx, 0.52 + dy)],
                            [(0.10, -0.62), (-0.24, -0.20), (-0.28, 0.26), (-0.22 + dx, 0.66 + dy)], [(0.50, -0.90), (0.82, -0.70), (0.98, -0.38)], [(-0.86 + dx, 0.84 + dy), (-0.50 + dx, 0.88 + dy), (-0.16 + dx, 0.74 + dy)]])
    steps = [(n, back if n == 'back_hair' else fn) for n, fn in steps]
    return insert(steps, 'head', 'hair', front)


def cream_coat(f, J_, jm):
    """A long coat of cream wool: velvet collar and cuffs, two flap pockets, horn buttons, and on the lapel the gold horse."""
    s, b = f.s, f.b
    m_ = CREAMY
    dx, dy = f.drag('hem', 0.9)
    seated = s.pose['seat'] is not None
    if seated:
        f.skirt_lap(False, m_, 4.6, 2.4)
    g = f.cv.group(occlude=0.3)
    u, v = uv(f)
    T = b['torso']
    front = b['chest'] * 0.52 + np.clip(3.4 - u, 0, 9) * 0.10
    m = g.mask(polys=[f.torso_points(expand=0.75, hem_drop=0.0)]) * (v < front) * (u < (T - 2.0 if seated else T + 1.0))
    flat = abs(s.lean) > 50
    if not seated and not flat:
        ky = max(s.knee_n[1], s.knee_f[1]) + 3.6
        hx = s.hip[0]
        hw = b['hip']
        sk = [hp(f, 4.4, -b['waist'] - 0.7), hp(f, 4.4, b['waist'] * 0.52), (hx + hw * 0.72, s.hip[1] + 2.0), (hx + hw * 1.05 + dx * 0.4, ky - 0.6), (hx + dx * 0.7, ky + 0.3),
              (hx - hw - 3.0 + dx, ky - 0.2 + dy * 0.3), (hx - hw - 1.7 + dx * 0.4, s.hip[1] + 3.0)]
        m = np.maximum(m, g.mask(polys=[sk[:2] + catmull(sk[2:], False, 4)]))
    elif flat:
        dn = mul(s.up, -1)
        sk = [hp(f, 4.4, -b['waist'] - 0.7), hp(f, 4.4, b['waist'] * 0.6), hp(f, -9.0, b['hip'] * 0.9), hp(f, -9.4, -b['hip'] - 1.8)]
        m = np.maximum(m, g.mask(polys=[sk]))
    g.fill(m, m_, shade=1.2, hi=0.4)
    if not seated and not flat:
        hx, hw = s.hip[0], b['hip']
        for a, c in ((-0.9, -1.7), (-0.25, -0.55), (0.35, 0.45)):
            g.line([hp(f, 2.0, a * hw * 0.7), (hx + c * hw * 0.9 + dx * 0.6, ky - 1.2)], 0.9, m_.shadow, 0.95)
        g.line([(hx - hw - 2.4 + dx, ky - 1.5), (hx + dx * 0.6, ky - 1.0), (hx + hw + dx * 0.4, ky - 1.8)], 0.7, m_.shadow, 0.9)
        e = [hp(f, 4.4, b['waist'] * 0.52), (hx + hw * 0.72, s.hip[1] + 2.0), (hx + hw * 1.05 + dx * 0.4, ky - 0.8)]
        g.line(e, 1.0, m_.ink, 0.9)
    g.line([at(f, 3.0, -b['back'] * 0.62), at(f, 7.0, -b['waist'] * 0.55), at(f, T - 0.5, -b['waist'] * 0.62)], 0.8, m_.shadow, 0.95)
    for k in range(3):
        c = at(f, 6.4 + 2.9 * k, front[0, 0] * 0 + b['chest'] * 0.52 - 1.0 if False else b['chest'] * 0.52 - 1.0)
        g.dot(c[0], c[1], 0.62, (110, 62, 46))
        g.dot(c[0] - 0.12, c[1] - 0.15, 0.36, (206, 140, 86))
    fl = hp(f, 1.6 if not seated else 3.0, -b['waist'] * 0.50)
    if not seated:
        q = [add(fl, add(mul(s.fwd, x), mul(s.up, y))) for x, y in ((-2.0, 0.5), (1.9, 0.2), (1.9, -1.4), (-1.9, -1.1))]
        g.fill(g.mask(polys=[q]), m_, shade=0.3, hi=0.2)
        g.line(q + [q[0]], 0.9, (150, 104, 96), 1.0)
        g.dot(*add(fl, mul(s.up, -0.7)), 0.34, (110, 62, 46))
    g.commit()
    g = f.cv.group(line_tx=0.8)                                         # lapel, then the velvet collar
    lap = [at(f, 0.8, 0.4), at(f, 1.2, b['chest'] * 0.72), at(f, 5.8, b['chest'] * 0.56), at(f, 4.0, -0.2), at(f, 2.6, -1.0)]
    g.fill(g.mask(polys=[lap]), m_, shade=0.35, hi=0.2)
    g.commit()
    g = f.cv.group()
    col = [at(f, -1.0, -2.6), at(f, -1.1, 0.2), at(f, 0.4, 1.7), at(f, 2.6, 0.9), at(f, 2.4, -1.2), at(f, 1.0, -3.0)]
    g.fill(g.mask(polys=[catmull(col, True, 4)]), VELVET, shade=0.6, hi=0.4)
    g.line([at(f, -0.8, -1.9), at(f, 0.0, 0.2), at(f, 1.4, 0.9)], 0.8, VELVET.shadow, 1.0)
    g.commit()


def brooch(f, steps):
    """The gold horse, high on the velvet, where no arm covers it; a hand that goes there lies over its lower edge."""
    s = f.s
    if s.pose.get('no_brooch'):
        return steps

    def draw():
        c, k = at(f, 2.5, f.b['chest'] * 0.62), 1.5
        a = math.radians(s.lean * 0.8 - 8.0)
        g = f.cv.group(line_tx=0.8)
        g.fill(g.mask(polys=[[add(c, rot((x * k, y * k), a)) for x, y in HORSE]]), BRASS, shade=0.28, hi=0.22)
        g.dot(*add(c, rot((1.16 * k, -1.12 * k), a)), 0.2, INK)
        g.commit()
    if math.dist(s.fist_n, at(f, 2.5, 2.0)) < 7.0:
        return insert(steps, 'arm_n', 'brooch', draw, before=True)
    return insert(steps, 'arm_n', 'brooch', draw)


def coat_cuffs(f, steps):
    """Velvet cuffs with a button."""
    def ex(name, cov):
        far = arm_side(name) == 'f'
        sh, el, wr, r0, r1, r2 = arm_of(f, arm_side(name))
        band(f, lerp(el, wr, 0.62), lerp(el, wr, 0.88), r2 + 1.0, r2 + 0.95, f._far(VELVET, far), shade=0.5, hi=0.35)
    return after(steps, ('arm_n', 'arm_f'), ex)(f)


def lever(f, steps):
    """The long lever of the crane: a cast stand with a quadrant, a brass rod, a red ball."""
    an = f.s.pose.get('handle')
    if an is None:
        return steps
    a = math.radians(an)
    o = (LEVER_X, -11.0)
    d = (math.sin(a), -math.cos(a))

    def stand():
        iron = Mat((52, 92, 104), (30, 54, 74), (116, 164, 170))
        g = f.cv.group()
        g.fill(g.mask(polys=[[add(o, p) for p in ((-3.0, 11.0), (-1.9, -1.0), (1.9, -1.0), (3.0, 11.0))], ellipse_pts(o[0], o[1], 4.6, 4.6, 0, 20, math.pi, 2 * math.pi)]), iron, shade=0.8, hi=0.4)
        for t in np.linspace(math.pi * 1.12, math.pi * 1.88, 6):
            g.dot(o[0] + 3.7 * math.cos(t), o[1] + 3.7 * math.sin(t), 0.35, BRASS.base)
        g.commit()
        g = f.cv.group()
        top = add(o, mul(d, 33.0))
        g.fill(g.mask(polys=[seg_quad(o, top, 0.95, 0.72)]), BRASS, shade=0.4, hi=0.3)
        g.fill(g.mask(circles=[(top[0], top[1], 2.0)]), CRIMSON, shade=0.6, hi=0.5)
        g.dot(top[0] - 0.6, top[1] - 0.7, 0.45, (255, 214, 206))
        g.commit()
    return insert(steps, 'arm_f', 'lever', stand, before=True)


LEVER_X = 14.0


def lamplit(f, steps):
    """A hundred lamps come on in front of her: warm light on everything that looks that way."""
    k = f.s.pose.get('lamplight')
    if not k:
        return steps

    def glow():
        X, Y = xy(f.cv)
        cv = f.cv
        hx = f.s.head_c[0]
        w = np.clip((X - hx + 2.0) / 9.0, 0, 1) * np.clip((-Y - 8.0) / 12.0, 0, 1) * k
        w = (np.round(w * 4) / 4)[..., None] * (cv.col.mean(axis=2) > 0.34)[..., None]
        cv.col = np.clip(cv.col * (1 - 0.42 * w) + 0.42 * w * np.array([1.0, 0.86, 0.46], np.float32), 0, 1).astype(cv.col.dtype)
        g = cv.group(inner_line=False)
        for x, y in ((0.40, 0.05), (0.27, 0.16), (0.83, 0.03), (0.76, 0.14)):
            g.dot(*f.H((x, y)), 0.055 * f.R, (255, 226, 130))
        g.commit()
    return steps + [('glow', glow)]


wear.COATS['cream_coat'] = cream_coat
wear.WEAR.update(lady_face=lady_face, soft_bob=soft_bob, coat_cuffs=coat_cuffs, brooch=brooch, lever=lever, lamplit=lamplit)


def georgina_anims(A):
    N = poses.scene_anims('nico')
    base = dict(hip=(0.0, -17.7), twist=0.6, lean=1.0, tilt=-2.0, fn=(1.6, 0.0), ff=(-2.2, 0.0), expr='normal')
    hang = dict(hn=(6.0, -19.4), hf=(7.0, -19.8), hand_n='relax', hand_f='relax', eb_n='back', eb_f='back')

    def Z(**kw):
        return S(**dict(dict(base, **hang), **kw))
    A['idle'] = dict(A['idle'], frames=[Z(hip=(0.0, -17.6 - 0.25 * math.sin(2 * math.pi * i / 6)), blink=i == 3) for i in range(6)])
    A['stand'] = _own_stand(dict(base, **hang))
    fr, v = poses.cycle(8, 25.0, 0.64, 1.7, 1.0, 'civ', 'normal', base=RELAX)         # small steps, straight back
    A['walk'] = dict(frames=[dict(p, twist=p['twist'] * 0.5 + 0.5, tilt=p['tilt'] - 2.0) for p in fr], fps=10, loop=True, stride=25.0, vel=v)
    A['talk'] = dict(frames=[Z(), Z(expr='talk', hn=(9.6, -24.6), hand_n='open', eb_n='down', fist_ang_n=-10.0), Z(expr='talk_b', hn=(10.4, -26.0), hand_n='open', eb_n='down', fist_ang_n=-16.0, tilt=-4.0),
                             Z(expr='talk', hn=(7.6, -21.4), eb_n='down')], fps=5, loop=True, vel=[(0, 0)] * 4)
    A['look_up'] = seqs([Z(tilt=-20.0, lean=-2.0, look=(0.8, -1.0), expr='composed'), Z(tilt=-21.0, lean=-2.6, hip=(0.0, -17.9), look=(0.8, -1.0), expr='composed'),
                         Z(tilt=-20.0, lean=-2.0, blink=True)], seq=[0, 0, 0, 1, 1, 1, 0, 0, 1, 1, 2, 0], fps=4)

    def palm(k, gift='coin', **kw):
        return Z(**dict(dict(hn=(9.4, -24.0 - 0.3 * k), hand_n='open', eb_n='down', fist_ang_n=-14.0, gift=gift, hf=(8.0, -21.0), eb_f='down', tilt=15.0 - k, look=(1.0, 1.0), expr='composed'), **kw))
    A['look_down'] = seqs([palm(0.0), palm(1.0), palm(0.5, blink=True)], seq=[0, 0, 0, 1, 1, 1, 0, 0, 1, 1, 2], fps=4)

    def give(x, y, **kw):
        return Z(**dict(dict(hn=(x, y), hand_n='open', eb_n='down', fist_ang_n=-8.0, gift='coin', lean=5.0, expr='composed'), **kw))
    A['offer'] = seqs([give(8.4, -23.0, lean=2.0, tilt=5.0, look=(1.0, 0.8)), give(14.4, -26.4), give(14.0, -26.0, hip=(0.0, -17.4))], seq=[0, 0, 1, 1, 1, 2, 2, 2], loop_from=2)
    A['wave'] = N['wave']
    A['wave'] = dict(A['wave'], frames=[dict(f, expr='composed' if f['expr'] == 'smile' else 'smile') for f in A['wave']['frames']])

    def touch(k, **kw):
        """Her hand goes to the horse, and there it stays."""
        return Z(**dict(dict(hn_at=('chest', 6.4, 3.6), hand_n='relax', eb_n='down', fist_ang_n=-120.0, hf=(2.4, -18.0), tilt=2.0 - 0.8 * k, hip=(0.0, -17.6 - 0.25 * k), expr='composed', look=(1.0, 0.1)), **kw))
    A['brooch'] = seqs([Z(hn_at=('chest', 8.6, 6.4), hand_n='relax', eb_n='down', fist_ang_n=-120.0, tilt=4.0), touch(0.0), touch(1.0), touch(0.5, blink=True)],
                       seq=[0, 1, 1, 1, 2, 2, 2, 1, 1, 2, 2, 3], loop_from=1, fps=4)

    def sit(k, **kw):
        return S(**dict(dict(seat=14.0, twist=0.55, hip=(-4.6, 4.2), lean=1.0 - 0.8 * k, tilt=-2.0 + 0.5 * k, fn=(6.6, 0.0), ff=(8.0, 0.0), hn_at=('thigh_n', 0.66, 1.3), hf_at=('thigh_n', 0.80, 1.7), hand_n='relax',
                             hand_f='relax', eb_n='back', eb_f='back', expr='normal'), **kw))
    A['sit'] = seqs([sit(0.0), sit(1.0), sit(0.3, blink=True), sit(0.5, tilt=5.0, look=(1.0, 0.8))], seq=[0, 0, 0, 1, 1, 1, 0, 0, 0, 1, 1, 1, 2, 0, 0, 1, 1, 3, 3, 3, 1], fps=4)
    ges = dict(hn_at=None, eb_n='down', hand_n='open')
    A['sit_talk'] = seqs([sit(0.0), sit(0.6, expr='talk', hn=(8.0, -24.6), **ges), sit(0.8, expr='talk_b', hn=(9.0, -26.2), fist_ang_n=-20.0, tilt=-5.0, **ges),
                          sit(0.3, expr='talk', hn=(7.2, -21.6), **dict(ges, hand_n='relax'))], fps=5, seq=None)
    A['sit_offer'] = seqs([sit(0.0, hn=(6.0, -23.0), gift='envelope', gift_ang=-26.0, **dict(ges, hand_n='fist')), sit(0.4, hn=(13.4, -26.6), lean=5.0, gift='envelope', fist_ang_n=-6.0, **dict(ges, hand_n='fist')),
                           sit(0.8, hn=(13.0, -26.2), lean=4.4, gift='envelope', fist_ang_n=-6.0, **dict(ges, hand_n='fist'))], seq=[0, 1, 1, 1, 2, 2, 2], loop_from=1, fps=4)

    def sill(k, **kw):
        """One elbow on the sill, the chin near the hand, the other arm lying along it."""
        return Z(**dict(dict(hip=(-3.0, -17.4), lean=12.0 - 0.8 * k, tilt=-6.0 + 0.8 * k, fn=(-1.0, 0.0), ff=(-4.6, 0.0), toe_f=14.0, hf_at=('abs', 14.6, -26.0), eb_f='down', fist_ang_f=4.0, hand_f='relax',
                             hn_at=('head', 0.62, 1.34), hand_n='fist', eb_n='down', fist_ang_n=-96.0, expr='composed', look=(1.0, 0.4)), **kw))
    A['lean'] = seqs([sill(0.0), sill(1.0), sill(0.4, blink=True), sill(0.6, expr='talk')], seq=[0, 0, 0, 1, 1, 1, 0, 0, 1, 1, 2], fps=4)

    def rail(k, **kw):
        return Z(**dict(dict(hip=(-3.0, -17.5), lean=12.0 - 0.8 * k, tilt=-4.0 + 0.6 * k, fn=(-0.6, 0.0), ff=(-4.4, 0.0), toe_f=12.0, hn_at=('abs', 12.6, -28.2), hf_at=('abs', 14.0, -29.0), eb_n='down', eb_f='down',
                             fist_ang_n=8.0, fist_ang_f=8.0, look=(1.0, 0.1)), **kw))
    A['lean_on'] = seqs([rail(0.0), rail(1.0), rail(0.4, blink=True)], seq=[0, 0, 0, 1, 1, 1, 0, 0, 1, 1, 2], fps=4)

    def pull(deg, **kw):
        a = math.radians(deg)
        q = lambda l_: (LEVER_X + l_ * math.sin(a), -11.0 - l_ * math.cos(a))
        x, y = q(18.5)
        x2, y2 = q(23.0)
        return Z(**dict(dict(hn_at=('abs', x, y), hf_at=('abs', x2, y2), hand_n='fist', hand_f='fist', eb_n='down', eb_f='down', fist_ang_n=-8.0, fist_ang_f=-8.0, handle=deg, fn=(3.0, 0.0), ff=(-4.0, 0.0), toe_f=8.0,
                             expr='composed', look=(1.0, 0.0), bounds=(-10.0, -52.0, 28.0, 1.0)), **kw))
    A['lever'] = seqs([pull(9.0, lean=13.0, hip=(1.0, -17.2)), pull(2.0, lean=5.0), pull(-9.0, lean=-6.0, hip=(-1.0, -17.2), expr='composed'), pull(-7.0, lean=-4.0, hip=(-0.8, -17.3))],
                      seq=[0, 0, 1, 2, 2, 3, 3, 2, 3, 3, 2, 3, 1, 0, 0, 0], fps=6)
    lo = dict(handle=-9.0, bounds=(-10.0, -52.0, 28.0, 1.0), look=(1.0, -0.5))
    A['lamps'] = seqs([pull(-9.0, lean=2.0, tilt=6.0, hip=(-0.8, -17.0), lamplight=0.25), Z(lean=1.0, tilt=-4.0, hn=(10.0, -26.0), hf=(11.0, -28.0), hand_n='open', hand_f='open', eb_n='down', eb_f='down', expr='composed',
                                                                                         lamplight=0.6, **lo),
                       Z(lean=-1.0, tilt=-11.0, hip=(0.0, -18.0), hn=(7.4, -22.6), hf=(9.0, -23.4), eb_n='down', eb_f='down', expr='awe', lamplight=1.0, **lo),
                       Z(lean=-1.4, tilt=-12.0, hip=(0.0, -18.15), hn=(7.2, -22.4), hf=(8.8, -23.2), eb_n='down', eb_f='down', expr='awe', lamplight=0.85, **lo)],
                      seq=[0, 0, 1, 1, 2, 2, 2, 3, 3, 3], loop_from=4, fps=4)

    def low(k, **kw):
        """On the arm of her own crane, 16 above the planks: the anchor lies on the seat, the legs hang below it."""
        return S(**dict(dict(seat=0.0, hip=(-3.0, 0.8), lean=19.0 - 1.4 * k, tilt=17.0 - 0.6 * k, fn=(5.0, 15.0), ff=(7.2, 15.0), hn_at=('thigh_n', 0.80, 1.0), hf_at=('thigh_n', 0.98, 1.5), hand_n='relax', hand_f='relax',
                             eb_n='back', eb_f='back', expr='tired', look=(1.0, 0.9), bounds=(-10.0, -10.0, 10.0, 19.0)), **kw))
    A['slump'] = seqs([low(0.0), low(1.0), low(0.5, expr='breath')], seq=[0, 0, 0, 1, 1, 1, 0, 0, 1, 1, 2, 2], fps=3)
    return A


# ============================================================================= the city clerk

def clerk_head(f, steps):
    """A round bald head with a tuft over each ear, a pencil behind the near one, ears that stick out."""
    express(f, {'fight': 'busy', 'shout': 'surprised'})
    f.front_hair = f.back_hair = lambda: None
    own_nose(f, [(0.84, 0.28), (0.98, 0.26), (1.15, 0.34), (1.19, 0.46), (1.08, 0.57), (0.92, 0.56), (0.82, 0.48)], [(0.98, 0.27), (1.14, 0.33), (1.19, 0.46), (1.08, 0.57)], [(1.08, 0.57), (0.95, 0.58), (0.86, 0.52)])
    lined(f, [(0.40, -0.40), (0.62, -0.44), (0.84, -0.39)], [(0.45, 0.62), (0.39, 0.72), (0.41, 0.82)])

    def draw():
        head_piece(f, [[(-0.24, -0.14), (-0.42, -0.36), (-0.86, -0.42), (-1.28, -0.24), (-1.08, -0.10), (-1.34, 0.12), (-1.06, 0.22), (-1.20, 0.50), (-0.80, 0.56), (-0.46, 0.44), (-0.40, 0.14)]], f.L.hair,
                   shade=0.35, hi=0.3, strands=[[(-0.44, -0.16), (-0.80, -0.20), (-1.10, -0.18)], [(-0.50, 0.12), (-0.84, 0.10), (-1.14, 0.12)], [(-0.54, 0.36), (-0.92, 0.40)]])
        g = f.cv.group(line_tx=0.8)
        a, c = (-0.72, 0.10), (0.24, -0.26)
        g.fill(g.mask(polys=[f.HP(seg_quad(a, c, 0.07, 0.07))]), BRASS, shade=0.1, hi=0.08)
        g.fill(g.mask(polys=[f.HP([(0.21, -0.32), (0.41, -0.32), (0.26, -0.19)])]), Mat((250, 222, 176)), shade=0.0, hi=0.0)
        g.fill(g.mask(polys=[f.HP(seg_quad(a, (-0.62, 0.06), 0.075, 0.075))]), CRIMSON, shade=0.0, hi=0.0)
        g.commit()
    return insert(steps, 'head', 'tufts', draw)


def eyeshade(f, steps):
    """A green celluloid eyeshade on a leather band."""
    def draw():
        g = f.cv.group(line_tx=0.8)
        g.fill(g.mask(polys=[f.HP(ribbon(catmull([(-1.03, -0.22), (-0.62, -0.42), (0.10, -0.46), (0.92, -0.42)], False, 5), [0.10] * 16))]), Mat((150, 74, 48)), shade=0.1, hi=0.1)
        g.commit()
        g = f.cv.group()
        green = Mat((64, 206, 122), (24, 140, 104), (186, 255, 190))
        g.fill(g.mask(polys=[f.HP(catmull([(0.06, -0.50), (0.50, -0.56), (0.98, -0.46), (1.46, -0.16), (1.58, 0.04), (1.20, -0.10), (0.70, -0.18), (0.22, -0.20)], True, 5))]), green, shade=0.3, hi=0.25)
        g.line(f.HP(catmull([(0.50, -0.44), (0.96, -0.36), (1.30, -0.16)], False, 4)), 1.0, (224, 255, 226), 0.95)
        g.commit()
    return steps[:-1] + [('eyeshade', draw)] + steps[-1:] if steps[-1][0] == 'held' else insert(steps, 'head', 'eyeshade', draw)


def office_brown(f, J_, jm):
    """A brown office jacket, bought with room to grow into: a mustard waistcoat, a teal bow tie, three pens and what became of one."""
    s, b = f.s, f.b
    T = b['torso']
    g = f.cv.group()
    must = Mat((244, 190, 70), (190, 124, 56), (255, 230, 140))
    u, v = uv(f)
    m = g.mask(polys=[f.torso_points(expand=0.2)]) * (u < T - 0.6) * (u > 5.8 - 1.1 * np.abs(v - b['chest'] * 0.5))
    g.fill(m, must, shade=0.8, hi=0.3)
    for k in range(3):
        c = at(f, 6.6 + 2.0 * k, b['chest'] * 0.52 + 0.3 * k)
        g.dot(c[0], c[1], 0.42, (120, 70, 40))
    g.commit()
    g = f.cv.group(occlude=0.3)
    d = f.drag('hem', 0.8)
    drop = 1.0 if s.pose['seat'] is not None else 2.6
    front = b['chest'] * 0.20 + np.clip(4.0 - u, 0, 9) * 0.20 - np.clip(u - 9.0, 0, 9) * 0.20
    m = g.mask(polys=[f.torso_points(expand=0.7, hem_drop=drop)]) * (v < front) * (u < T + drop * 0.7)
    g.fill(m, jm, shade=1.0, hi=0.45)
    weave = (stripes(u, 2.0, 0.24) ^ stripes(v, 2.0, 0.24))
    tint(g.img_col, weave * m, jm.base, lerp_c(jm.base, jm.light, 0.75))
    lap = [at(f, -0.5, -0.2), at(f, 0.8, b['chest'] * 0.48), at(f, 5.8, b['chest'] * 0.20), at(f, 3.8, -1.3), at(f, 3.0, -0.4), at(f, 2.4, -1.3)]
    g.fill(g.mask(polys=[lap]) * (g.img_a > 0.5), jm, shade=0.3, hi=0.3)
    g.line(lap + [lap[0]], 0.8, jm.ink, 1.0)
    p = at(f, 5.2, -2.0)
    for x, c in ((-0.9, (62, 110, 220)), (0.0, (222, 52, 56)), (0.9, (50, 160, 100))):
        g.line([add(p, mul(s.fwd, x)), add(add(p, mul(s.fwd, x)), mul(s.up, 1.4))], 1.3, c, 1.0)
    g.line([add(p, mul(s.fwd, -1.6)), add(p, mul(s.fwd, 1.5))], 1.0, jm.ink, 1.0)
    c = add(p, add(mul(s.up, -1.5), mul(s.fwd, -0.6)))
    g.fill(g.mask(polys=[catmull([add(c, q) for q in ((-1.0, -0.6), (0.2, -0.9), (0.9, 0.1), (0.4, 1.0), (-0.3, 0.6), (-0.9, 0.7))], True, 3)]), Mat((58, 74, 190)), shade=0.0, hi=0.0)
    fl = hp(f, 1.2, -b['waist'] * 0.4)
    g.line([add(fl, mul(s.fwd, -1.6)), add(fl, mul(s.fwd, 1.5)), add(add(fl, mul(s.fwd, 1.4)), mul(s.up, -1.1)), add(add(fl, mul(s.fwd, -1.5)), mul(s.up, -1.1))], 0.8, jm.ink, 0.95)
    g.commit()
    g = f.cv.group(line_tx=0.8)
    for pts in ([(-0.8, -1.4), (-0.8, 0.8), (1.6, 0.2), (1.0, -1.6)], [(-0.8, 1.2), (-0.4, 2.6), (1.6, 2.4), (1.5, 1.3)]):
        g.fill(g.mask(polys=[[at(f, *q) for q in pts]]), WHITE, shade=0.3, hi=0.0)
    g.commit()
    bow_of(f, at(f, 1.9, b['chest'] * 0.56), 1.9, Mat((36, 170, 172), (20, 106, 134), (140, 232, 220)), ang=math.radians(s.lean * 0.9))


def sleeve_protectors(f, steps):
    """Black-green sateen from the elbow to the wrist, an elastic at each end."""
    def ex(name, cov):
        far = arm_side(name) == 'f'
        sh, el, wr, r0, r1, r2 = arm_of(f, arm_side(name))
        sat = f._far(Mat((30, 74, 88), (16, 42, 62), (104, 168, 172)), far)
        a, c = lerp(sh, el, 0.86), lerp(el, wr, 0.92)
        g = f.cv.group()
        mid = lerp(el, wr, 0.42)
        g.fill(g.mask(polys=[seg_quad(a, el, r1 + 0.75, r1 + 1.15), seg_quad(el, mid, r1 + 1.15, r1 + 1.1), seg_quad(mid, c, r1 + 1.1, r2 + 0.75)], circles=[(el[0], el[1], r1 + 1.15)]), sat, shade=0.6, hi=0.4)
        d = norm(sub(c, el))
        n = perp(d)
        for t in (0.3, 0.55):
            q = lerp(el, c, t)
            g.line([add(q, mul(n, -r1 * 0.5)), add(add(q, mul(n, r1 * 0.2)), mul(d, 0.8))], 0.8, sat.light, 0.85)
        g.commit()
        band(f, lerp(el, wr, 0.84), lerp(el, wr, 0.97), r2 + 0.85, r2 + 0.75, f._far(WHITE, far), shade=0.3, hi=0.0)
    return after(steps, ('arm_n', 'arm_f'), ex)(f)


wear.COATS['office_brown'] = office_brown


def ledger(f):
    """A thick form on a board, held flat."""
    c = add(f.s.fist_f, (1.6, -1.6))
    g = f.cv.group()
    g.fill(g.mask(polys=[[add(c, p) for p in ((-6.2, -0.2), (5.6, -2.0), (7.4, 1.0), (-4.6, 2.8))]]), BEECH, shade=0.5, hi=0.25)
    g.commit()
    g = f.cv.group(line_tx=0.7)
    g.fill(g.mask(polys=[[add(c, p) for p in ((-5.0, -0.8), (4.8, -2.3), (6.2, 0.2), (-3.8, 1.8))]]), PAPER, shade=0.3, hi=0.0)
    for i in range(2):
        g.line([add(c, (-3.6 + 0.6 * i, 0.0 + 0.9 * i)), add(c, (1.0 + 0.6 * i, -0.75 + 0.9 * i))], 0.65, (120, 100, 150), 1.0)
    if f.s.pose.get('inked'):
        g.line([add(c, p) for p in ((2.0, -1.4), (4.4, -1.8), (4.9, -0.4), (2.6, 0.0), (2.0, -1.4))], 1.1, (222, 44, 60), 1.0)
    g.commit()


def board_under(f, steps):
    return insert(steps, 'arm_f', 'ledger', lambda: ledger(f)) if f.s.pose.get('ledger') else steps


wear.WEAR.update(clerk_head=clerk_head, eyeshade=eyeshade, sleeve_protectors=lambda f, st: board_under(f, sleeve_protectors(f, st)))


def clerk_anims(A):
    N = poses.scene_anims('nico')
    held = dict(hn=(6.4, -20.6), hand_n='fist', eb_n='back', gift='stamp', gift_ang=18.0)
    base = dict(hip=(0.0, -17.5), twist=0.45, lean=3.0, tilt=0.0, fn=(1.8, 0.0), ff=(-2.4, 0.0), hf=(2.0, -17.6), expr='easy')

    def C(**kw):
        return S(**dict(dict(base, **held), **kw))
    A['idle'] = dict(A['idle'], frames=[C(hip=(0.0, -17.5 - 0.25 * math.sin(2 * math.pi * i / 6)), blink=i == 3) for i in range(6)])
    A['stand'] = _own_stand(dict(base, **held))
    for p in A['walk']['frames']:
        p.update(hn=(6.6 + 0.2 * p['hn'][0], -21.0), hand_n='fist', eb_n='back', gift='stamp', gift_ang=18.0)
    A['talk'] = dict(frames=[C(), C(expr='talk', hn=(9.6, -26.6), eb_n='down', gift_ang=6.0), C(expr='talk_b', hn=(10.4, -29.0), eb_n='down', gift_ang=-10.0, tilt=-4.0), C(expr='talk', hn=(8.0, -23.6), eb_n='down', gift_ang=10.0)],
                     fps=6, loop=True, vel=[(0, 0)] * 4)
    tab = dict(ledger=True, hf=(9.6, -22.0), hand_f='open', fist_ang_f=-8.0, eb_f='down', far_arm_front=True)

    def st(x, y, a, **kw):
        return C(**dict(dict(tab, hn=(x, y), eb_n='down', gift_ang=a, look=(1.0, 0.8), tilt=6.0, expr='busy'), **kw))
    A['stamp'] = seqs([st(12.6, -34.4, -14.0, tilt=0.0, look=(1.0, 0.3), expr='smile'), st(13.6, -40.0, -22.0, tilt=-3.0, lean=0.0, hip=(0.0, -18.0), look=(1.0, 0.6)),
                       st(14.6, -28.4, 0.0, lean=9.0, tilt=11.0, hip=(0.2, -16.4)), st(10.6, -33.0, -8.0, inked=True, expr='smile', look=(1.0, 0.8))], seq=[0, 0, 1, 1, 2, 2, 3, 3, 3, 3, 3, 3], fps=7, contact=4)

    def sit(k, **kw):
        return S(**dict(dict(seat=14.0, hip=(-5.0, 2.4), lean=5.0 - k, tilt=1.0 + 0.5 * k, fn=(3.6 + 0.5 * k, -5.0), ff=(5.6 - 0.4 * k, -4.6), lift_n=True, lift_f=True, toe_n=-8.0, toe_f=-4.0, hn_at=('thigh_n', 0.78, 2.2), hf_at=('thigh_f', 0.88, 1.0), hand_n='fist', hand_f='relax',
                             eb_n='back', eb_f='back', gift='stamp', gift_ang=8.0, expr='easy'), **kw))
    A['sit'] = seqs([sit(0.0), sit(1.0), sit(0.3, blink=True), sit(0.5, tilt=9.0, look=(1.0, 0.9))], seq=[0, 0, 0, 1, 1, 1, 0, 0, 1, 1, 2, 0, 1, 3, 3, 3], fps=4)
    A['look_up'] = seqs([C(tilt=-20.0, lean=0.0, look=(0.8, -1.0), expr='awe'), C(tilt=-21.0, lean=-1.0, hip=(0.0, -17.7), look=(0.8, -1.0), expr='awe')], seq=[0, 0, 0, 1, 1, 1], fps=4)
    A['wave'], A['cheer'] = N['wave'], N['cheer']
    return A


# ============================================================================= Mags Doyle

KERCH = Mat((44, 118, 226), (26, 66, 160), (132, 192, 255))


def cook_face(f, steps):
    express(f, {'normal': 'easy', 'fight': 'busy'})
    f.front_hair = f.back_hair = lambda: None
    own_nose(f, [(0.84, 0.24), (0.98, 0.26), (1.14, 0.36), (1.17, 0.48), (1.06, 0.58), (0.90, 0.57), (0.80, 0.48)], [(0.97, 0.25), (1.13, 0.35), (1.18, 0.48), (1.07, 0.58)], [(1.07, 0.58), (0.94, 0.59), (0.84, 0.53)])
    lined(f, [(0.06, 0.18), (-0.04, 0.14)], [(0.06, 0.26), (-0.04, 0.28)], [(0.46, 0.60), (0.38, 0.70), (0.38, 0.82)])
    old = f.marks

    def marks(g):
        for x, y, rx, ry in ((0.40, 0.53, 0.19, 0.12), (0.95, 0.52, 0.08, 0.11)):
            g.shade_region(g.mask(polys=[f.H_ell(x, y, rx, ry)]), (242, 112, 104), 0.6)
        old(g)
    f.marks = marks
    return steps


def kerchief(f, steps):
    """A blue kerchief with white dots, knotted at the nape; curls that will not stay under it; the spoon behind her ear."""
    d = f.drag_local('tails', 0.8)
    dx, dy = d

    def spoon():
        g = f.cv.group()
        a, c = (-0.14, 0.02), (-1.02, -0.92)
        bowl = lambda k: f.HP([(-1.20 + k * (x * 0.69 - y * 0.72), -1.10 + k * (x * 0.72 + y * 0.69)) for x, y in ellipse_pts(0.0, 0.0, 0.36, 0.25, 0.0, n=24)])
        g.fill(g.mask(polys=[f.HP(seg_quad(a, c, 0.075, 0.085)), bowl(1.0)]), BEECH, shade=0.35, hi=0.3)
        g.commit()
        g = f.cv.group(inner_line=False)
        g.fill(g.mask(polys=[bowl(0.62)]), Mat(BEECH.shadow), shade=0.0, hi=0.0)
        g.commit()

    def cloth_():
        hm = f.L.hair
        head_piece(f, [[(-0.56, 0.02), (-0.86, 0.18), (-1.10, 0.44), (-0.92, 0.62), (-0.98, 0.84), (-0.66, 0.86), (-0.44, 0.66), (-0.50, 0.42), (-0.32, 0.12)]], hm, shade=0.35, hi=0.3,
                   strands=[[(-0.90, 0.36), (-0.70, 0.44), (-0.74, 0.62)]])
        head_piece(f, [[(0.42, -0.72), (0.62, -0.42), (0.84, -0.30), (1.04, -0.36), (1.12, -0.58), (0.92, -0.80)]], hm, shade=0.25, hi=0.25, strands=[[(0.66, -0.58), (0.84, -0.46), (0.98, -0.52)]])
        g = f.cv.group()                                                    # two ends of the knot
        g.fill(g.mask(polys=[f.HP(catmull([(-0.98, -0.02), (-1.50 + dx, 0.06 + dy), (-1.86 + dx * 1.4, 0.44 + dy), (-1.46 + dx, 0.36 + dy), (-1.02, 0.18)], True, 4)),
                             f.HP(catmull([(-0.98, 0.06), (-1.34 + dx, 0.42 + dy), (-1.36 + dx * 1.4, 0.92 + dy), (-1.10 + dx, 0.62 + dy), (-0.88, 0.22)], True, 4))]), KERCH, shade=0.3, hi=0.2)
        g.commit()
        g = f.cv.group()
        cap = catmull([(-0.98, 0.10), (-1.16, -0.36), (-0.98, -0.86), (-0.46, -1.18), (0.16, -1.22), (0.68, -1.04), (1.02, -0.62), (0.70, -0.62), (0.30, -0.54), (-0.10, -0.28), (-0.50, -0.02), (-0.76, 0.12)], True, 5)
        m = g.fill(g.mask(polys=[f.HP(cap)]), KERCH, shade=0.6, hi=0.4)
        for x, y in ((-0.86, -0.30), (-0.62, -0.76), (-0.46, -0.32), (-0.14, -1.00), (-0.10, -0.58), (0.32, -0.84), (0.72, -0.82), (-0.98, -0.62), (0.30, -1.10)):
            g.fill(g.mask(polys=[f.H_ell(x, y, 0.085, 0.085)]) * m, WHITE, shade=0.0, hi=0.0)
        g.line(f.HP(catmull([(-0.80, 0.02), (-0.50, -0.14), (-0.08, -0.42), (0.34, -0.66), (0.90, -0.72)], False, 5)), 0.9, KERCH.shadow, 1.0)
        g.commit()
        g = f.cv.group(line_tx=0.8)
        g.fill(g.mask(polys=[f.H_ell(-1.02, 0.08, 0.17, 0.19)]), KERCH, shade=0.15, hi=0.15)
        g.commit()
    steps = insert(steps, 'head', 'kerchief', cloth_)
    return insert(steps, 'kerchief', 'spoon', spoon)


def torn_jacket(f, steps):
    """A white cook's jacket, double-breasted, blue piping; she took the sleeves off herself, by hand."""
    def body():
        s, b = f.s, f.b
        T = b['torso']
        g = f.cv.group(occlude=0.3)
        u, v = uv(f)
        m = g.mask(polys=[f.torso_points(expand=0.45, hem_drop=1.0)]) * (u < T + 0.6)
        g.fill(m, WHITE, shade=1.2, hi=0.0)
        c0 = b['chest'] * 0.34
        blue = KERCH.base
        g.line([at(f, 0.6, c0 + 3.4), at(f, 4.0, c0 + 3.4), at(f, T, c0 + 3.0)], 1.0, (120, 110, 160), 1.0)
        for x in (-2.2, 1.9):
            for k in range(4):
                c = at(f, 3.4 + 2.5 * k, c0 + x)
                g.dot(c[0], c[1], 0.62, KERCH.shadow)
                g.dot(c[0] - 0.12, c[1] - 0.12, 0.42, blue)
        for a, c in (((5.4, -4.4), (8.2, -3.0)), ((9.2, -4.6), (10.4, -2.4))):
            g.line([at(f, *a), at(f, *c)], 0.8, WHITE.shadow, 1.0)
        for x, y, r, c in ((9.0, 0.3, 0.62, (240, 128, 60)), (8.2, 1.3, 0.38, (240, 128, 60))):
            q = at(f, x, y)
            g.dot(q[0], q[1], r, c)
        g.commit()
        g = f.cv.group(line_tx=0.8)
        col = [at(f, -1.0, -2.4), at(f, -1.0, 2.0), at(f, 0.9, 3.0), at(f, 1.5, 0.8), at(f, 0.9, -2.6)]
        g.fill(g.mask(polys=[catmull(col, True, 4)]), WHITE, shade=0.4, hi=0.0)
        g.line([at(f, -0.6, -2.2), at(f, -0.3, 0.6), at(f, 0.6, 2.8)], 1.0, blue, 1.0)
        g.commit()

    def hole(name, cov):
        """Threads round the arm hole."""
        far = arm_side(name) == 'f'
        s = f.s
        sh, el, wr, r0, r1, r2 = arm_of(f, arm_side(name))
        d = norm(sub(el, sh))
        n = perp(d)
        k = -1 if n[1] > 0 else 1
        r = r0 + 0.55
        z = []
        for i in range(9):
            t = -1.0 + 2.0 * i / 8
            z.append(add(add(sh, mul(n, t * r)), mul(d, (1.7 if i % 2 else 0.5) + 0.9 * (1 - t * t))))
        g = f.cv.group(line_tx=0.8)
        arc = [add(sh, rot(mul(n, r), math.pi * t / 8)) for t in range(9)]
        if (arc[4][0] - sh[0]) * d[0] + (arc[4][1] - sh[1]) * d[1] > 0:
            arc = [add(sh, rot(mul(n, r), -math.pi * t / 8)) for t in range(9)]
        g.fill(g.mask(polys=[z + arc]), f._far(WHITE, far), shade=0.5, hi=0.0)
        g.commit()
    steps = after(steps, ('torso',), lambda n, c: body())(f)
    return after(steps, ('arm_n', 'arm_f'), hole)(f)


def forearms(f, steps):
    """Forty years of pots: forearms like other people's calves, and a small blue fish on the near one."""
    def ex(name, cov):
        far = arm_side(name) == 'f'
        sh, el, wr, r0, r1, r2 = arm_of(f, arm_side(name))
        sk = f._far(f.L.skin, far)
        g = f.cv.group(occlude=0.0)
        a, c, e = lerp(el, wr, 0.05), lerp(el, wr, 0.38), lerp(el, wr, 0.96)
        g.fill(g.mask(polys=[seg_quad(el, c, r1 * 1.02, r1 * 1.52), seg_quad(c, e, r1 * 1.52, r2 * 1.06)], circles=[(c[0], c[1], r1 * 1.52), (el[0], el[1], r1 * 1.02)]), sk, shade=0.9, hi=0.4)
        d = norm(sub(wr, el))
        n = perp(d)
        g.line([add(lerp(el, wr, 0.10), mul(n, -r1 * 0.5)), add(lerp(el, wr, 0.45), mul(n, -r1 * 0.75))], 0.8, sk.shadow, 0.9)
        if not far:
            q = add(c, mul(n, r1 * 0.12))
            T = lambda x, y: add(q, add(mul(d, x), mul(n, y)))
            ink = (52, 98, 170)
            g.line([T(-1.7, 0.0), T(-0.6, -0.75), T(0.7, -0.6), T(1.7, 0.7), T(1.7, -0.7), T(0.7, 0.6), T(-0.6, 0.75), T(-1.7, 0.0)], 0.85, ink, 1.0)
        g.commit()
    return after(steps, ('arm_n', 'arm_f'), ex)(f)


def cook_check(f, steps):
    """Small blue checks, as cooks wear them."""
    def ex(name, cov):
        hj, kn, an, r0, r1, r2 = leg_of(f, leg_parts(f, name)[0])
        t, l_, m = limb(f, [hj, kn, an], [r0 + 0.3, r1 + 0.3, r2 + 0.3])
        z = cov & m & (t < math.dist(hj, kn) + math.dist(kn, an) - 0.3)
        a, c = stripes(t, 2.2, 0.5), stripes(l_ + 0.55, 2.2, 0.5)
        base = f.L.pants.base
        tint(f.cv.col, z & (a ^ c), base, (164, 200, 244))
        tint(f.cv.col, z & a & c, base, (86, 142, 226))
    return after(steps, ('leg_f', 'lower'), ex)(f)


def half_apron(f, steps):
    """A tomato-red apron tied round the middle, a towel through the string, a pocket with a ladle in it."""
    m_ = Mat((232, 74, 60), (160, 34, 62), (255, 150, 116))
    s, b = f.s, f.b
    seated = s.pose['seat'] is not None

    def knot():
        bow_of(f, hp(f, 4.4, -b['waist'] - 0.9), 2.4, m_, tails=True, ang=1.0 + f.drag('hem', 0.6)[0] * 0.05)

    def draw():
        d = f.drag('hem', 0.6)
        g = f.cv.group(occlude=0.25)
        if abs(s.lean) > 50:
            pts = [hp(f, 5.0, -b['waist'] * 0.7), hp(f, 5.0, b['waist'] + b['belly'] * 0.8 + 0.5), hp(f, -7.0, b['hip'] + 1.0), hp(f, -7.4, -b['hip'] * 0.6)]
        else:
            ky = max(s.knee_n[1], s.knee_f[1]) + 0.6
            pts = [hp(f, 5.0, -b['waist'] * 0.85), hp(f, 5.0, b['waist'] + b['belly'] * 0.8 + 0.6), hp(f, 0.5, b['hip'] + b['belly'] * 0.6 + 1.0), (max(s.hip[0] + b['hip'] + 1.6, s.knee_n[0] + 1.0) + d[0] * 0.5, ky - 1.0),
                   (s.hip[0] - b['hip'] * 0.55 + d[0], ky)]
        g.fill(g.mask(polys=[pts]), m_, shade=1.1, hi=0.45)
        for i, t in enumerate((0.3, 0.62)):
            a, c = lerp(pts[0], pts[1], t), lerp(pts[-1], pts[-2], t)
            g.line([lerp(a, c, 0.35), lerp(a, c, 0.92)], 0.9, m_.shadow, 1.0)
        g.line([lerp(pts[-1], pts[0], 0.10), lerp(pts[-2], pts[1], 0.10)], 0.9, m_.light, 1.0)
        g.commit()
        g = f.cv.group(line_tx=0.8)
        w = [hp(f, 4.2, -b['waist'] - 0.6), hp(f, 4.2, b['waist'] + b['belly'] * 0.9 + 0.7), hp(f, 5.8, b['waist'] + b['belly'] * 0.9 + 0.7), hp(f, 5.8, -b['waist'] - 0.6)]
        g.fill(g.mask(polys=[w]), m_, shade=0.3, hi=0.2)
        g.commit()
        if abs(s.lean) < 50:
            g = f.cv.group(line_tx=0.8)                                 # towel
            t0 = hp(f, 5.4, -b['waist'] * 0.55)
            tw = [add(t0, p) for p in ((-1.7, 0.0), (1.4, 0.0), (1.9 + d[0] * 0.3, 7.6), (-1.6 + d[0] * 0.4, 8.4))]
            g.fill(g.mask(polys=[tw]), WHITE, shade=0.5, hi=0.0)
            for y in (0.72, 0.86):
                g.line([lerp(tw[0], tw[3], y), lerp(tw[1], tw[2], y)], 0.9, KERCH.base, 1.0)
            g.commit()
    steps = insert(steps, 'leg_f', 'apron_bow', knot, before=True)
    return insert(steps, 'outerwear', 'half_apron', draw)


wear.WEAR.update(cook_face=cook_face, kerchief=kerchief, torn_jacket=torn_jacket, forearms=forearms, cook_check=cook_check, half_apron=half_apron)


def mags_anims(A):
    N = poses.scene_anims('nico')
    for k in ('laugh', 'cheer', 'look_up'):
        A[k] = N[k]
    A['wave'] = N['wave']
    st = dict(hip=(0.0, -17.4), twist=0.4, lean=-1.0, tilt=-2.0, fn=(3.6, 0.0), ff=(-3.6, 0.0), hn_at=('hip', 0.30, 3.4), hand_n='fist', eb_n='back', hf_at=('hip', 0.98, 3.4), hand_f='fist', eb_f='fwd', expr='smile')
    A['stand'] = _own_stand(st)
    A['idle'] = dict(A['idle'], frames=[S(**dict(st, hip=(0.0, -17.4 - 0.28 * math.sin(2 * math.pi * i / 6)), blink=i == 3)) for i in range(6)])
    t = dict(st, expr='talk', hn_at=None, eb_n='down', hand_n='open')
    A['talk'] = dict(frames=[S(**dict(st, hn_at=None, hn=(3.2, -17.6), hand_n='relax')), S(**dict(t, hn=(9.6, -26.0))), S(**dict(t, hn=(11.0, -28.4), hand_n='point', fist_ang_n=-30.0, expr='talk_b', lean=3.0)),
                             S(**dict(t, hn=(8.0, -23.0)))], fps=6, loop=True, vel=[(0, 0)] * 4)

    def o(x, y, k, **kw):
        return S(**dict(dict(hip=(0.0, -17.2), lean=5.0, tilt=-3.0, fn=(4.0, 0.0), ff=(-3.8, 0.0), toe_f=10.0, hn=(x, y), hf=(x + 3.0, y - 0.3), hand_n='open', hand_f='open', fist_ang_n=-10.0, fist_ang_f=-10.0,
                             eb_n='down', eb_f='down', gift='bowl', steam=k, expr='smile'), **kw))
    A['offer'] = seqs([o(8.0, -23.6, 0.0, lean=2.0, tilt=5.0, look=(1.0, 0.7)), o(13.0, -25.6, 1.6), o(12.8, -25.2, 3.2, hip=(0.0, -17.0)), o(13.0, -25.4, 4.8)], seq=[0, 0, 1, 1, 2, 2, 3, 3], loop_from=2)
    return A


# ============================================================================= the tape

def tape(exprs):
    """Nobody's face: the cassette somebody left in a deck. Two reels that turn and look, a loop of brown tape for a mouth."""
    shell, label = Mat((64, 72, 150), (36, 38, 104), (138, 154, 226)), Mat((255, 238, 196), (222, 186, 158), (255, 252, 234))
    F = {   # turn of the reels, pupil (x, y), lids from above (0..1), their slant, height of the eye, mouth (curve, gape), tilt of the shell
        'neutral': dict(turn=8, look=(0.25, 0.05), lid=0.24, slant=0.0, mouth=(0.5, 0.0), tilt=-3),
        'happy': dict(turn=34, look=(0.15, -0.25), lid=0.0, slant=0.0, mouth=(2.4, 1.9), tilt=-8, low=0.40),
        'angry': dict(turn=52, look=(0.25, 0.25), lid=0.40, slant=-0.62, mouth=(-1.5, 0.0), tilt=3),
        'surprised': dict(turn=20, look=(0.0, 0.0), lid=0.0, slant=0.0, mouth=(0.0, 2.6), tilt=-1, loops=True),
        'sad': dict(turn=44, look=(-0.1, 0.55), lid=0.36, slant=0.55, mouth=(-1.9, 0.0), tilt=6, tear=True)}
    strip = Image.new('RGBA', (192 * len(exprs), 192), (0, 0, 0, 0))
    for i, e in enumerate(exprs):
        q = F.get(e, F['happy'])
        cv = Canvas(-24.0, -24.0, 24.0, 24.0, den=4.0)
        cv.line_scale = 1.6
        ta = math.radians(q['tilt'])
        T = lambda x, y: rot((x, y), ta)
        TP = lambda pts: [T(*p) for p in pts]

        def rr(x0, y0, x1, y1, r):
            out = []
            for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
                out += [(cx + r * math.cos(math.radians(a0 + 15 * k)), cy + r * math.sin(math.radians(a0 + 15 * k))) for k in range(7)]
            return TP(out)
        if q.get('loops'):                                             # fright: a loop of tape jumps out at the top
            g = cv.group()
            for x, w in ((-5.0, 7.0), (6.0, 5.0)):
                pts = catmull([(x - w * 0.5, -13.0), (x - w * 0.9, -19.5), (x, -22.4), (x + w * 0.9, -19.0), (x + w * 0.4, -13.0)], False, 6)
                g.fill(g.mask(polys=[TP(ribbon(pts, [0.65] * len(pts)))]), Mat((150, 78, 48), (94, 42, 44), (222, 146, 92)), shade=0.3, hi=0.3)
            g.commit()
        g = cv.group()
        g.fill(g.mask(polys=[rr(-21.5, -14.0, 21.5, 14.5, 2.4)]), shell, shade=1.4, hi=0.8)
        for x, y in ((-19.4, -11.9), (19.4, -11.9), (-19.4, 12.4), (19.4, 12.4)):
            c = T(x, y)
            g.dot(c[0], c[1], 1.05, shell.shadow)
            g.dot(c[0], c[1], 0.75, (206, 214, 246))
            g.line([T(x - 0.5, y - 0.5), T(x + 0.5, y + 0.5)], 0.8, shell.shadow, 1.0)
        g.commit()
        g = cv.group()                                                  # the label: a hand has written on it, a heart is on it
        lab = g.mask(polys=[rr(-17.6, -11.8, 17.6, 7.4, 1.6)])
        g.fill(lab, label, shade=0.9, hi=0.4)
        g.fill(g.mask(polys=[TP([(-18, 4.4), (18, 4.4), (18, 7.4), (-18, 7.4)])]) * lab, Mat((240, 92, 122), (180, 48, 100), (255, 160, 170)), shade=0.5, hi=0.0)
        g.fill(g.mask(polys=[TP([(-18, 2.8), (18, 2.8), (18, 4.0), (-18, 4.0)])]) * lab, Mat((255, 178, 66)), shade=0.0, hi=0.0)
        for y in (-9.2, -7.0):
            g.line(TP([(-13.0, y), (15.6, y)]), 0.8, (150, 170, 220), 1.0)
        wr = [(-12.4, -9.4), (-11.6, -10.9), (-10.9, -9.2), (-10.0, -10.4), (-9.0, -9.4), (-8.0, -10.6), (-7.2, -9.3), (-6.0, -10.0), (-4.6, -9.4)]
        g.line(TP(catmull(wr, False, 5)), 1.3, (62, 62, 140), 1.0)
        g.line(TP(catmull([(-2.6, -9.4), (-2.0, -11.0), (-1.2, -9.4), (0.2, -10.2), (1.8, -9.4), (3.4, -10.2), (4.6, -9.6)], False, 5)), 1.3, (62, 62, 140), 1.0)
        g.line(TP([(-16.0, -10.4), (-15.2, -9.0), (-14.4, -10.4)]), 1.3, (220, 52, 84), 1.0)
        h = [(12.6, -10.4), (13.4, -11.2), (14.2, -10.3), (12.7, -8.6), (11.2, -10.2), (11.9, -11.1)]
        g.fill(g.mask(polys=[TP(catmull(h, True, 4))]), Mat((236, 62, 92)), shade=0.0, hi=0.0)
        g.commit()
        g = cv.group()                                                  # the window between the reels
        g.fill(g.mask(polys=[rr(-15.4, -5.9, 15.4, 5.9, 5.6)]), Mat((44, 40, 78), (28, 24, 54), (98, 98, 150)), shade=0.8, hi=0.4)
        for sx, r in ((-1, 5.6), (1, 4.2)):
            for k in (1.0, 0.86):
                g.line([T(sx * 9.4 + sx * -1 * r * k * 1.25 * math.cos(t), r * k * 1.25 * math.sin(t)) for t in np.linspace(-0.62, 0.62, 9)], 1.0, (150, 84, 60), 1.0)
        g.line(TP([(-2.4, 4.4), (-0.4, -4.2)]), 1.2, (150, 160, 214), 0.7)
        g.commit()
        for sx in (-1, 1):                                              # the reels are the eyes
            cx = 9.4 * sx
            g = cv.group()
            teeth = []
            for k in range(6):
                a = math.radians(q['turn'] * (1 if sx < 0 else 1.0) + 60 * k)
                teeth.append(TP([(cx + 5.3 * math.cos(a) + 1.05 * math.sin(a), 5.3 * math.sin(a) - 1.05 * math.cos(a)), (cx + 5.3 * math.cos(a) - 1.05 * math.sin(a), 5.3 * math.sin(a) + 1.05 * math.cos(a)),
                                 (cx + 3.4 * math.cos(a) - 0.8 * math.sin(a), 3.4 * math.sin(a) + 0.8 * math.cos(a)), (cx + 3.4 * math.cos(a) + 0.8 * math.sin(a), 3.4 * math.sin(a) - 0.8 * math.cos(a))]))
            o = T(cx, 0.0)
            g.fill(g.mask(circles=[(o[0], o[1], 5.3)]), WHITE, shade=0.6, hi=0.0)
            g.commit()
            g = cv.group(line_tx=0.8)
            g.fill(g.mask(polys=teeth), Mat((168, 180, 232), (112, 118, 184), (236, 240, 255)), shade=0.3, hi=0.2)
            g.commit()
            g = cv.group()
            px, py = q['look']
            c = T(cx + px * 2.6, py * 2.6)
            r = 2.2 if e != 'surprised' else 1.4
            g.fill(g.mask(circles=[(c[0], c[1], r)]), Mat((40, 30, 58), (24, 18, 38), (90, 76, 120)), shade=0.4, hi=0.3)
            g.dot(c[0] - 0.7, c[1] - 0.8, 0.62, (255, 255, 255))
            g.commit()
            if q['lid'] or q.get('low'):                                # lids in the colour of the label
                g = cv.group()
                disc = g.mask(circles=[(o[0], o[1], 5.75)])
                y = -5.75 + 11.5 * q['lid']
                k = q['slant'] * (1 if sx < 0 else -1)
                if q['lid']:
                    g.fill(disc * g.mask(polys=[TP([(cx - 7, -8), (cx + 7, -8), (cx + 7, y - 7 * k), (cx - 7, y + 7 * k)])]), shell, shade=0.0, hi=0.9)
                if q.get('low'):
                    g.fill(disc * g.mask(polys=[TP(catmull([(cx - 7, 5.75 - 11.5 * q['low'] + 2.2), (cx, 5.75 - 11.5 * q['low'] - 0.6), (cx + 7, 5.75 - 11.5 * q['low'] + 2.2)], False, 5) + [(cx + 7, 8), (cx - 7, 8)])]), shell, shade=0.0, hi=0.6)
                g.commit()
        g = cv.group()                                                  # the raised edge with its holes
        g.fill(g.mask(polys=[TP([(-13.4, 14.5), (-11.4, 8.8), (11.4, 8.8), (13.4, 14.5)])]), shell, shade=0.6, hi=0.5)
        for x in (-10.4, 10.4):
            c = T(x, 12.4)
            g.dot(c[0], c[1], 0.95, (24, 20, 44))
        g.commit()
        bend_, gape = q['mouth']
        g = cv.group(line_tx=0.9)
        y0 = 11.8
        top = catmull([(-6.2, y0 - bend_ * 0.7), (0.0, y0 + bend_ * 0.45), (6.2, y0 - bend_ * 0.7)], False, 8)
        if gape:
            if e == 'surprised':
                mo = ellipse_pts(0.0, y0 + 0.2, 2.6, gape, 0, 24)
            else:
                mo = top + [(x, y) for x, y in catmull([(6.2, y0 - bend_ * 0.7), (3.6, y0 + gape + 0.7), (0.0, y0 + gape + 1.7), (-3.6, y0 + gape + 0.7), (-6.2, y0 - bend_ * 0.7)], False, 6)]
            g.fill(g.mask(polys=[TP(mo)]), Mat((92, 24, 48)), shade=0.0, hi=0.0)
            if e == 'happy':
                g.fill(g.mask(polys=[TP(ellipse_pts(0.0, y0 + gape + 1.0, 2.6, 1.2, 0, 16))]) * (g.img_a > 0.5), Mat((236, 98, 110)), shade=0.0, hi=0.0)
            g.line(TP(mo + [mo[0]]), 2.6, (206, 122, 72), 1.0, clip_to_group=False)
        else:
            g.fill(g.mask(polys=[TP(ribbon(top, [0.75] * len(top)))]), Mat((206, 122, 72), (136, 66, 54), (250, 184, 122)), shade=0.3, hi=0.3)
        g.commit()
        if q.get('tear'):
            g = cv.group(line_tx=0.9)
            c = T(-10.6, 7.8)
            g.fill(g.mask(polys=[catmull([add(c, p) for p in ((0, -2.8), (1.4, 0.3), (0.9, 1.6), (-0.9, 1.6), (-1.4, 0.3))], True, 5)]), Mat((130, 206, 255), (70, 146, 226), (232, 250, 255)), shade=0.5, hi=0.4)
            g.commit()
        cv.finish(outline_tx=2.5, rim_tx=1.4)
        im = cv.downsample()
        strip.alpha_composite(im if im.size == (192, 192) else im.resize((192, 192), Image.LANCZOS), (192 * i, 0))
    return strip


def both(exprs):
    """Harrow and Stone never come one at a time."""
    import portrait
    import specs_extra
    one = portrait.render(specs_extra.EXTRA_BY_ID['twins'], exprs)
    out = Image.new('RGBA', one.size, (0, 0, 0, 0))
    for i in range(len(exprs)):
        im = one.crop((192 * i, 0, 192 * i + 192, 192))
        cell = Image.new('RGBA', (192, 192), (0, 0, 0, 0))
        back = im.resize((156, 156), Image.LANCZOS)
        a = np.asarray(back).astype(np.float32)
        a[..., :3] *= np.array([0.80, 0.80, 0.92], np.float32)
        cell.alpha_composite(Image.fromarray(a.astype(np.uint8), 'RGBA'), (46, 36))
        fr = im.resize((176, 176), Image.LANCZOS).crop((14, 0, 176, 176))
        cell.alpha_composite(fr, (0, 16))
        out.alpha_composite(cell, (192 * i, 0))
    return out


wear.PORTRAIT.update(tape=tape, twins=both)


def sit_for_it(k, d):
    """For the portrait the near shoulder goes back, so that collar, tie and what is pinned on can be seen."""
    def fn(f, steps):
        if f.portrait:
            for n in ('sh_n', 'el_n', 'wr_n', 'fist_n'):
                q = getattr(f.s, n, None)
                if q is not None:
                    setattr(f.s, n, (q[0] - k, q[1] + d))
        return steps
    return fn


wear.WEAR.update(sit_twins=sit_for_it(4.6, 4.2), sit_georgina=sit_for_it(4.2, 1.6), sit_quill=sit_for_it(2.0, 0.6))


def _both_arms(fn, body, brim=1.0, wave=False):
    def go(A):
        A = fn(A) or A
        th = A.get('throw') if body == 'quill' else None                # he throws paper, one-handed
        A = aloft(A, body, brim, wave)
        if th:
            A['throw'] = th
        return A
    return go


wear.STYLE.update(quill='weapon', twins='heavy')
wear.ANIMS.update(quill=wide('quill', _both_arms(quill_anims, 'quill'), 32.0, 32.0), twins=wide('twins', _both_arms(twin_anims, 'twins', 1.35), 30.0, 28.0),
                  georgina=wide('georgina', _both_arms(georgina_anims, 'georgina', 1.15, 0.1), 22.0, 22.0), clerk=wide('clerk', _both_arms(clerk_anims, 'clerk', 1.1, 0.5), 20.0, 22.0), mags=wide('mags', _both_arms(mags_anims, 'mags', 1.1, 0.45), 26.0, 26.0))
for _n in ('bend', 'attention', 'sit_floor', 'reach', 'sit_offer', 'look_down', 'brooch', 'lever', 'lamps', 'stamp'):
    if _n not in wear.ORDER:
        wear.ORDER.append(_n)
