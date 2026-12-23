"""What the people of specs_town.py wear, hold and do (tables: wear.py), Tess's bat and ladder, and the face of Harold."""
import math

import numpy as np
from PIL import Image

import draw
import wear
from draw import cloth, GOLD, METAL
from poses import S, civilian_anims, cycle, scene_anims, STANDS, RELAX
from raster import Canvas, Mat, catmull, ellipse_pts, lerp_c, ribbon, seg_quad
from rig import add, sub, mul, norm, perp, lerp, ang_dir, ik2

CREAM = Mat((250, 238, 212), (214, 186, 170), (255, 252, 240))
ROSE = (236, 106, 140)
PAPER = Mat((250, 244, 224), (208, 194, 186), (255, 254, 246))
still = [(0.0, 0.0)] * 12


# ============================================================================= helpers

def after(steps, name, *new):
    """Puts new steps behind the step called name."""
    out = []
    for st in steps:
        out.append(st)
        if st[0] == name:
            out += new
    return out


def hull(pts):
    """Convex hull, counted round."""
    pts = sorted(set((round(x, 4), round(y, 4)) for x, y in pts))

    def half(ps):
        h = []
        for p in ps:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(p)
        return h[:-1]
    return half(pts) + half(pts[::-1])


def span_skirt(F, mat, drop, flare, piping=None, flowers=False, folds=3):
    """A skirt that goes with the legs: cloth stretched round the waist and both knees, the hem hanging below the knees. It covers
    the thighs in every kick, jump and seat."""
    s, b, lw = F.s, F.b, F.b['limb']
    dx, dy = F.drag('hem', 1.0)
    fl = flare + s.pose.get('flare', 0.0)
    down = (0.0, 1.0) if abs(s.lean) < 48 else mul(s.up, -1)
    side = perp(down)
    side = side if side[0] > 0 else mul(side, -1)
    w = add(s.hip, mul(s.up, 3.4))
    pts = [add(w, mul(s.fwd, -b['waist'] - 0.5)), add(w, mul(s.fwd, b['waist'] + b['belly'] * 0.6 + 0.4)),
           add(s.hip, mul(s.pfwd, -b['hip'] - 1.1)), add(s.hip, mul(s.pfwd, b['hip'] + 0.9))]
    if s.pose['seat'] is not None:
        pts.append(add(s.hj_n, (-1.0, 2.9 * lw)))
    rk, hems = 2.1 * lw + 0.8, []
    for kn in (s.knee_n, s.knee_f):
        pts += [q for q in ellipse_pts(kn[0], kn[1], rk, rk, 0, 12) if (q[0] - kn[0]) * down[0] + (q[1] - kn[1]) * down[1] < drop - 0.7]
        seated = s.pose['seat'] is not None
        for sg in (-1, 1):
            wide = rk + (fl if sg < 0 else fl * 0.8) * (0.25 if seated else 1.0)
            h = add(kn, add(mul(down, drop), mul(side, sg * wide)))
            h = add(h, (dx * (1.0 if sg < 0 else 0.5), min(dy, 1.0) * 0.3 - s.pose.get('flare', 0.0) * 0.35))
            hems.append((h[0], min(h[1], -0.6)))
    pts += hems
    H = hull(pts)
    n = len(H)
    key = set((round(x, 4), round(y, 4)) for x, y in hems)
    # the hem: every edge of the hull between two hem corners, with a little wave in it
    k0 = next((i for i in range(n) if H[i] not in key), 0)
    H = H[k0:] + H[:k0]
    poly, hem = [], []
    for i in range(n):
        a, c = H[i], H[(i + 1) % n]
        poly.append(a)
        if a in key and c in key:
            if not hem:
                hem.append(a)
            d = norm(sub(c, a))
            out = (d[1], -d[0])
            k = max(1, int(math.hypot(c[0] - a[0], c[1] - a[1]) / 2.4))
            for q in range(1, 2 * k):
                p = add(lerp(a, c, q / (2.0 * k)), mul(out, 0.4 if q % 2 else -0.1))
                poly.append(p)
                hem.append(p)
            hem.append(c)
    g = F.cv.group(occlude=0.25)
    m = g.fill(g.mask(polys=[poly]), mat, shade=1.3, hi=0.45)
    if hem:
        mid = w
        a, c = hem[0], hem[-1]
        for k in range(1, folds + 1):                   # folds fan out from the waist
            e = lerp(a, c, k / (folds + 1.0))
            t = lerp(mid, e, 0.34)
            g.line([t, lerp(t, e, 0.6), e], 1.0, mat.shadow, 0.95)
            if k % 2:
                g.line([add(lerp(t, e, 0.3), (0.7, 0)), add(e, (0.8, 0))], 0.8, mat.light, 0.8)
        if piping:
            for off, col in piping:
                g.line([lerp(p, w, off / max(6.0, math.hypot(p[0] - w[0], p[1] - w[1]))) for p in hem], 1.0, col, 1.0)
    if flowers:
        flower_field(F, g, s.hip, (0.12, 0.99), rows=(-3.5, 14.5), cols=(-15.0, 15.0))
    g.commit()


def flower_field(F, g, o, up, rows, cols, step=3.0):
    """Small flowers all over the cloth of a group: five petals look like a dot with a heart at this size."""
    cols_ = [((255, 244, 214), (240, 150, 40)), ((255, 138, 152), (255, 236, 150)), ((255, 214, 92), (206, 84, 60))]
    dots = {}
    y, r, i = rows[0], 0, 0
    while y < rows[1]:
        x = cols[0] + (1.5 if r % 2 else 0.0)
        while x < cols[1]:
            c = add(o, (x, y))
            pet, heart = cols_[(i * 2 + r) % 3]
            dots.setdefault((0, pet), []).extend((c[0] + 0.5 * math.cos(a * math.pi / 2), c[1] + 0.5 * math.sin(a * math.pi / 2), 0.46) for a in range(4))
            dots.setdefault((1, heart), []).append((c[0], c[1], 0.34))
            dots.setdefault((0, (36, 116, 104)), []).append((c[0] + 1.3, c[1] + 0.9, 0.3))
            x += step
            i += 1
        y += step * 0.86
        r += 1
    for (_, col), cs in sorted(dots.items()):                       # one mask per colour
        g.shade_region(g.mask(circles=cs), col)


SCRIPT = [[(-1.0, -0.55), (-0.86, -1.0), (-0.72, -0.8), (-0.86, 0.1), (-1.0, 0.48), (-0.66, 0.4)],
          [(-0.6, 0.1), (-0.52, 0.42), (-0.42, 0.0), (-0.36, 0.42), (-0.27, 0.02), (-0.2, 0.42), (-0.1, 0.02), (-0.1, 0.9)],
          [(-0.1, 0.05), (0.02, 0.35), (0.14, -0.7), (0.2, 0.42), (0.32, 0.02), (0.36, 0.42), (0.5, 0.05), (0.52, 0.85), (0.38, 0.8)],
          [(0.62, -0.7), (0.64, 0.42), (0.76, 0.02), (0.82, 0.42), (0.96, -0.6), (1.0, 0.42)],
          [(-0.8, 1.16), (0.1, 0.98), (1.0, 1.1)]]


def lamplight_script(g, c, right, up, rx, ry, w=1.0, clip=True):
    """LAMPLIGHT in a baseball script, underlined. At the size of a sprite it is the swing of it that is read."""
    for st in SCRIPT:
        pts = [add(c, add(mul(right, x * rx), mul(up, -y * ry))) for x, y in st]
        g.line(catmull(pts, False, 4), w, (255, 246, 220), 1.0, clip_to_group=clip)


# ============================================================================= Tess at the fair

def coat_lamplight(F, J, jm):
    """Rose satin, 1959, one size too wide: cream knitted collar, cuffs and waistband, piping down the front, snaps, the script on the
    back coming round the side."""
    s, b = F.s, F.b
    up, fwd, N = s.up, s.fwd, s.neck_base
    g = F.cv.group(occlude=0.3)
    m = g.mask(polys=[F.torso_points(expand=1.0)])
    hem = add(s.hip, mul(up, 1.6))
    dx, dy = F.drag('hem', 0.6)
    m = m * g.mask(polys=[F.halfplane(hem, up)])
    # open in front: the blouse shows down to the waistband
    cut = [add(add(N, mul(fwd, 0.7)), mul(up, 0.8)), add(add(N, mul(fwd, b['chest'] + 4)), mul(up, 0.8)),
           add(add(s.hip, mul(fwd, b['waist'] + 5)), mul(up, 0.0)), add(add(s.hip, mul(fwd, b['waist'] * 0.72)), mul(up, 0.0)),
           add(add(N, mul(fwd, b['chest'] - 1.7)), mul(up, -4.4))]
    m = m * (1 - g.mask(polys=[cut]))
    g.fill(m, jm, shade=1.35, hi=0.55)
    sheen = Mat((255, 190, 200))
    # satin: long soft lights that follow the folds
    for u0, v0, u1, v1, w in ((2.4, -0.35, 6.4, -0.75, 1.6), (6.0, 0.2, 9.4, -0.35, 1.2)):
        g.line([add(add(N, mul(up, -u0)), mul(fwd, v0 * b['back'])), add(add(N, mul(up, -u1)), mul(fwd, v1 * b['back']))], w, sheen.base, 0.9)
    for u0, v0, u1, v1 in ((8.8, -0.9, 7.4, -0.2), (9.8, -0.1, 8.0, 0.45)):
        g.line([add(add(N, mul(up, -u0)), mul(fwd, v0 * b['waist'])), add(add(N, mul(up, -u1)), mul(fwd, v1 * b['waist']))], 0.9, jm.shadow, 0.95)
    # the script begins on the back and comes round to us
    c = add(add(N, mul(up, -4.6)), mul(fwd, -b['back'] * 0.62))
    for st in ([(-1.4, -1.0), (-1.0, 0.7), (-0.5, -0.1), (-0.2, 0.8), (0.4, -1.5), (0.5, 0.8), (1.0, 0.5)], [(-1.6, 1.9), (0.0, 1.6), (1.5, 1.9)]):
        g.line(catmull([add(c, add(mul(fwd, x), mul(up, -y))) for x, y in st], False, 4), 0.9, (255, 246, 220), 1.0)
    # waistband: cream rib with one rose line in it
    for lo, hi_, col in ((0.0, 1.9, CREAM), (0.75, 1.25, Mat(ROSE))):
        band = g.mask(polys=[F.halfplane(add(hem, mul(up, lo - 0.2)), up)]) * g.mask(polys=[F.halfplane(add(hem, mul(up, hi_)), mul(up, -1))])
        g.fill(band * (g.img_a > 0.5), col, shade=0.7 if lo == 0.0 else 0.0, hi=0.0)
    # piping and snaps along the edge
    e = [add(add(N, mul(fwd, 1.6)), mul(up, -1.0)), add(add(N, mul(fwd, b['chest'] - 1.6)), mul(up, -4.4)),
         add(add(s.hip, mul(fwd, b['waist'] * 0.72 - 0.1)), mul(up, 2.6))]
    g.line(e, 1.3, CREAM.base, 1.0)
    for t in (0.25, 0.6, 0.92):
        p = add(lerp(e[1], e[2], t), mul(fwd, -0.95))
        g.dot(p[0], p[1], 0.42, (255, 250, 236), clip_to_group=True)
    # slanted pocket with a piped edge
    p0 = add(add(s.hip, mul(up, 5.2)), mul(fwd, 0.5))
    g.line([p0, add(p0, add(mul(up, -2.0), mul(fwd, -0.9)))], 1.0, CREAM.base, 1.0)
    g.commit()
    # knitted collar, standing up a little
    g = F.cv.group()
    col = [add(add(N, mul(fwd, -2.3)), mul(up, 1.0)), add(add(N, mul(fwd, 0.2)), mul(up, 1.3)), add(add(N, mul(fwd, 2.5)), mul(up, -0.3)),
           add(add(N, mul(fwd, 2.0)), mul(up, -1.9)), add(add(N, mul(fwd, 0.0)), mul(up, -1.2)), add(add(N, mul(fwd, -2.7)), mul(up, -0.7))]
    g.fill(g.mask(polys=[catmull(col, True, 4)]), CREAM, shade=0.5, hi=0.2)
    g.line(catmull([add(add(N, mul(fwd, -2.6)), mul(up, 0.0)), add(add(N, mul(fwd, 0.1)), mul(up, -0.2)), add(add(N, mul(fwd, 2.2)), mul(up, -1.3))], False, 4),
           0.9, ROSE, 1.0)
    g.commit()


def band_sleeves(F, steps):
    """Cream knitted cuffs with a rose line, and the light on satin."""
    def trim(side):
        s = F.s
        el, wr, sh = (s.elb_n, s.wr_n, s.sh_n) if side == 'n' else (s.elb_f, s.wr_f, s.sh_f)
        lw = F.b['limb']
        far = side == 'f'
        cr = F._far(CREAM, far)
        d = norm(sub(wr, el))
        n = perp(d)
        g = F.cv.group()
        a, c = lerp(el, wr, 0.66), lerp(el, wr, 0.94)
        r = 1.32 * lw + 0.75
        g.fill(g.mask(polys=[seg_quad(a, c, r, r - 0.1)]), cr, shade=0.6, hi=0.0)
        mid = lerp(a, c, 0.5)
        g.line([add(mid, mul(n, r)), add(mid, mul(n, -r))], 0.9, F._far(Mat(ROSE), far).base, 1.0)
        g.commit()
        if not far:
            g = F.cv.group(inner_line=False)
            up1 = norm(sub(el, sh))
            q = perp(up1)
            q = q if q[1] < 0 else mul(q, -1)
            p0, p1 = add(lerp(sh, el, 0.1), mul(q, 0.7 * lw)), add(lerp(sh, el, 0.75), mul(q, 0.6 * lw))
            g.line([p0, p1], 1.3, (255, 190, 200), 0.95, clip_to_group=False)
            m = add(sh, mul(up1, 0.9))                              # piping round the armhole
            g.line([add(m, mul(perp(up1), -2.2 * lw)), add(add(m, mul(up1, 0.4)), (0, 0)), add(m, mul(perp(up1), 2.2 * lw))], 1.0, CREAM.base, 1.0, clip_to_group=False)
            g.commit()
    out = []
    for name, fn in steps:
        if name in ('arm_n', 'arm_f'):
            out.append((name, lambda fn=fn, sd=name[-1]: (fn(), trim(sd))))
        else:
            out.append((name, fn))
    return out


def swing_skirt(F, steps):
    mat = cloth(F.L.spec['skirt'])
    return after(steps, 'lower', ('skirt', lambda: span_skirt(F, mat, 2.4, 2.7, piping=((0.9, (255, 240, 208)), (2.1, (236, 106, 140))))))


def clip_at(F, x, y, a=-24.0):
    g = F.cv.group()
    g.fill(g.mask(polys=[F.H_ell(x - 0.24, y + 0.1, 0.27, 0.19, a + 28), F.H_ell(x + 0.24, y - 0.1, 0.27, 0.19, a - 28)]), CREAM, shade=0.3, hi=0.0)
    g.fill(g.mask(polys=[F.H_ell(x, y, 0.12, 0.13)]), Mat(ROSE), shade=0.1, hi=0.0)
    g.commit()


def hair_clip(F, steps):
    """A cream bow over the ear, where the curls start."""
    return after(steps, 'head', ('clip', lambda: clip_at(F, -0.2, -0.72)))


# ----------------------------------------------------------------------------- Tess from behind

def back_view(F, steps):
    """Tess with her back to us, in whatever she wears (pose key 'whole'='back_view', 'bk' = hip, lean, hands l r, feet l r, tilt,
    flare). The ladder, the first look at the wheel, the middle of a turn."""
    s, b, L = F.s, F.b, F.L
    q = dict(dict(hip=(0.0, -17.6), lean=0.0, l=(-6.4, -17.0), r=(6.4, -17.0), fl=(-2.6, 0.0), fr=(2.6, 0.0), tilt=0.0, up=0.0, flare=0.0, sway=0.0),
             **s.pose['bk'])
    fair = L.jacket['kind'] == 'lamplight'
    k = b['stand_hip'] / 17.9
    hip = mul(q['hip'], k)
    up = ang_dir(q['lean'])
    right = (-up[1], up[0])
    N = add(hip, mul(up, b['torso']))
    lw = b['limb']

    def at(x, u):                       # x to the right, u up from the hip
        return add(add(hip, mul(right, x)), mul(up, u))

    knees = {}
    for sd, sg in (('l', -1), ('r', 1)):
        f = mul(q['f' + sd], k)
        an = (f[0], f[1] - b['ankle'])
        knees[sd] = (at(sg * 1.5, -0.6), ik2(at(sg * 1.5, -0.6), an, b['thigh'], b['shin'], 'back' if sg < 0 else 'fwd')[0], an)

    def leg(sd):
        hj, kn, an = knees[sd]
        g = F.cv.group()
        rh, rk, ra = 2.85 * lw, 2.1 * lw, 1.55 * lw
        g.fill(g.mask(polys=[seg_quad(hj, kn, rh, rk), seg_quad(kn, an, rk, ra)], circles=[(hj[0], hj[1], rh), (kn[0], kn[1], rk)]),
               L.pants, shade=1.0, hi=0.35)
        g.line([add(kn, (-1.2, 0.2)), add(kn, (1.2, 0.5))], 0.8, L.pants.shadow, 0.9)
        sh = [add(an, p) for p in ((-1.7, -0.8), (1.7, -0.8), (1.95, 1.5), (-1.95, 1.5))]
        g.fill(g.mask(polys=[catmull(sh, True, 3)]), L.shoe, shade=0.6, hi=0.2)
        g.line([add(an, (-1.9, 0.9)), add(an, (1.9, 0.9))], 0.9, (200, 60, 60), 1.0)
        g.commit()

    def seat():
        if fair:
            m = cloth(L.spec['skirt'])
            fl = 2.4 + q['flare']
            low = max(knees['l'][1][1], knees['r'][1][1]) + 4.0 - q['flare'] * 0.4
            sw = q['sway']
            pts = [at(-3.4, 3.4), at(3.4, 3.4), at(4.4, 0.0)]
            for sd in 'lr':
                kn = knees[sd][1]
                pts += ellipse_pts(kn[0], kn[1], 2.4, 2.2, 0, 8) + [(kn[0] - 2.0, min(kn[1] + 4.0, low)), (kn[0] + 2.0, min(kn[1] + 4.0, low))]
            pts += [at(-4.4, 0.0), (hip[0] - 4.6 - fl + sw, low), (hip[0] + 4.6 + fl + sw, low)]
            H = hull(pts)
            g = F.cv.group(occlude=0.25)
            g.fill(g.mask(polys=[H]), m, shade=1.2, hi=0.45)
            for x in (-0.66, -0.25, 0.2, 0.62):
                e = (hip[0] + sw + x * (4.6 + fl), low)
                g.line([lerp(at(x * 2.0, 2.0), e, 0.35), e], 1.0, m.shadow, 0.95)
            for off, c in ((0.9, (255, 240, 208)), (2.0, ROSE)):
                g.line([(hip[0] - 14, low - off), (hip[0] + 14, low - off)], 1.0, c, 1.0)
            g.commit()
        else:
            g = F.cv.group()
            pts = [at(-3.2, 3.6), at(3.2, 3.6), at(3.9, 0.0), at(3.0, -3.0), at(0.0, -2.2), at(-3.0, -3.0), at(-3.9, 0.0)]
            g.fill(g.mask(polys=[catmull(pts, True, 4)]), L.pants, shade=1.0, hi=0.35)
            for x in (-1.9, 1.9):
                g.line([at(x - 1.0, 0.8), at(x + 1.0, 0.8), at(x + 0.9, -1.0), at(x, -1.5), at(x - 0.9, -1.0), at(x - 1.0, 0.8)], 0.8, L.pants.light, 0.8)
            g.commit()

    def arm(sd):
        sg = -1 if sd == 'l' else 1
        sh = add(add(N, mul(up, -1.7)), mul(right, sg * (4.2 if fair else 3.7)))
        h = mul(q[sd], k)
        d = sub(h, sh)
        ln = math.hypot(*d)
        reach = (b['ua'] + b['fa']) * 0.99
        if ln > reach:
            h = add(sh, mul(d, reach / ln))
        el = ik2(sh, h, b['ua'], b['fa'], 'back' if sg < 0 else 'fwd')[0]
        g = F.cv.group(occlude=0.25)
        rs, re, rw = 2.3 * lw + 0.5, 1.7 * lw + 0.5, 1.25 * lw + 0.4
        end = lerp(el, h, 0.8 if fair else 0.3)
        f = b['fist']
        g.fill(g.mask(polys=[seg_quad(el, h, 1.6 * lw, 1.15 * lw)], circles=[(h[0], h[1], f)]), L.skin, shade=0.6, hi=0.3)
        for v in (-0.35, 0.35):
            g.line([add(h, (v * f, -0.9 * f)), add(h, (v * f, 0.1))], 0.6, L.skin.shadow, 0.9)
        g.fill(g.mask(polys=[seg_quad(sh, el, rs, re), seg_quad(el, end, re, rw + 0.3)], circles=[(sh[0], sh[1], rs), (el[0], el[1], re)]),
               L.jmat, shade=1.0, hi=0.45)
        n = perp(norm(sub(end, el)))
        if fair:
            a = lerp(el, h, 0.62)
            g.fill(g.mask(polys=[seg_quad(a, end, rw + 0.35, rw + 0.3)]), CREAM, shade=0.5, hi=0.0)
            mid = lerp(a, end, 0.5)
            g.line([add(mid, mul(n, 2.0)), add(mid, mul(n, -2.0))], 0.8, ROSE, 1.0)
            g.line([lerp(sh, el, 0.1), lerp(sh, el, 0.7)], 1.2, (255, 190, 200), 0.9)
        else:
            g.line([add(end, mul(n, 2.2)), add(end, mul(n, -2.2))], 1.0, L.jmat.shadow, 1.0)
            g.line([add(sh, (0, 1.0)), add(el, (0, 0.4))], 0.8, L.jmat.light, 0.7)
        g.commit()

    def torso():
        g = F.cv.group(occlude=0.35)
        w = 5.2 if fair else 4.6
        T = b['torso']
        pts = [at(-1.6, T + 0.6), at(1.6, T + 0.6), at(w - 0.8, T - 0.7), at(w, T - 3.0), at(w - 0.5, 6.0), at(4.3 if fair else 3.9, 1.7),
               at(-4.3 if fair else -3.9, 1.7), at(-w + 0.5, 6.0), at(-w, T - 3.0), at(-w + 0.8, T - 0.7)]
        g.fill(g.mask(polys=[catmull(pts, True, 4)]) * g.mask(polys=[F.halfplane(at(0, 1.7), up)]), L.jmat, shade=1.2, hi=0.5)
        if fair:
            g.line([at(-3.6, T - 3.2), at(-3.2, T - 7.6)], 1.3, (255, 190, 200), 0.8)
            g.line([at(3.3, 5.8), at(2.0, 4.2)], 0.9, L.jmat.shadow, 0.9)
            g.line([at(-3.0, 5.4), at(-1.6, 4.0)], 0.9, L.jmat.shadow, 0.9)
            lamplight_script(g, at(0.0, T - 5.6), right, up, 4.1, 2.0, 1.0)
            for lo, hi_, col in ((1.4, 3.5, CREAM), (2.2, 2.8, Mat(ROSE))):
                g.fill(g.mask(polys=[[at(-6, lo), at(6, lo), at(6, hi_), at(-6, hi_)]]) * (g.img_a > 0.5), col, shade=0.5 if lo < 2 else 0, hi=0.0)
        else:
            g.line([at(-4.2, T - 4.0), at(4.2, T - 4.0)], 0.9, L.jmat.shadow, 1.0)                 # yoke
            g.line([at(-1.9, T - 4.0), at(-1.5, 3.4)], 0.8, L.jmat.shadow, 0.9)
            g.line([at(1.9, T - 4.0), at(1.5, 3.4)], 0.8, L.jmat.shadow, 0.9)
            g.line([at(-5, 3.4), at(5, 3.4)], 0.9, L.jmat.shadow, 1.0)
            for x in (-3.0, 3.0):
                g.dot(*at(x, 2.6), 0.4, (232, 190, 110), clip_to_group=True)
        g.commit()
        if fair:
            g = F.cv.group()
            g.fill(g.mask(polys=[catmull([at(-2.4, T + 1.2), at(2.4, T + 1.2), at(2.9, T - 0.3), at(0, T - 1.0), at(-2.9, T - 0.3)], True, 4)]), CREAM, shade=0.4, hi=0.2)
            g.commit()

    def head():
        R = b['R']
        lift = q['up']                                  # head back: it sinks towards the shoulders
        c = add(add(N, mul(up, b['neck'] + R * (0.86 - 0.16 * lift))), (math.sin(math.radians(q['tilt'])) * R * 0.5, 0.0))
        g = F.cv.group(occlude=0.4)
        for sg in (-1, 1):
            g.fill(g.mask(polys=[ellipse_pts(c[0] + sg * 0.98 * R, c[1] + 0.26 * R, 0.17 * R, 0.24 * R, 0, 14)]), L.skin, shade=0.2, hi=0.0)
        g.commit()
        g = F.cv.group(occlude=0.4)
        dx, dy = F.drag('hair', 0.25)
        a0 = math.radians(q['tilt'])
        curls = []
        for i in range(12):
            a = a0 + 2 * math.pi * i / 12 + 0.2
            low_ = 0.5 + 0.5 * math.sin(a)
            curls.append((c[0] + math.cos(a) * 0.86 * R + dx * low_, c[1] + (math.sin(a) * 0.8 + 0.02 + 0.14 * low_) * R + dy * low_, 0.36 * R))
        m = g.mask(polys=[ellipse_pts(c[0], c[1], 0.98 * R, 0.95 * R, 0, 40)], circles=curls)
        g.fill(m, L.hair, shade=0.95, hi=0.4)
        inner = [(c[0] + math.cos(a0 + i * 2 * math.pi / 7) * 0.46 * R, c[1] + math.sin(a0 + i * 2 * math.pi / 7) * 0.42 * R, 0.32 * R) for i in range(7)]
        for x, y, r in curls + inner:
            g.line(ellipse_pts(x, y, r * 0.96, r * 0.96, 0, 12, a0=0.5, a1=3.2), 0.7, L.hair.shadow, 0.85)
        g.paint_flat(g.mask(polys=[ellipse_pts(c[0] - 0.3 * R, c[1] - (0.62 - 0.25 * lift) * R, 0.4 * R, 0.12 * R, -0.3, 16)]), L.hair.light, 0.85)
        g.commit()
        if fair:
            g = F.cv.group()
            for x, a in ((-0.17, 0.4), (0.17, -0.4)):
                g.fill(g.mask(polys=[ellipse_pts(c[0] + (0.66 + 1.5 * x) * R, c[1] - 0.44 * R, 0.27 * R, 0.2 * R, a, 14)]), CREAM, shade=0.1, hi=0.0)
            g.commit()
    return [('leg_l', lambda: leg('l')), ('leg_r', lambda: leg('r')), ('seat', seat), ('arm_f', lambda: arm('l')), ('arm_n', lambda: arm('r')),
            ('torso', torso), ('head', head)]


def B(**bk):
    """A pose seen from behind."""
    q = dict(dict(l=(-6.4, -17.0), r=(6.4, -17.0)), **bk)
    return S(whole='back_view', bk=bk, hip=q.get('hip', (0.0, -17.6)), lean=0.0, hn=q['r'], hf=q['l'], drag=1.0)


# ----------------------------------------------------------------------------- the bat

def prop_bat(F):
    """Tess's aluminium bat in both hands: 'bat_ang' = where it points (0 = forward, -90 = up), 'bat_len' < 1 = seen from the end."""
    s = F.s
    a = math.radians(s.pose.get('bat_ang', -90.0))
    ln = s.pose.get('bat_len', 1.0)
    d = (math.cos(a), math.sin(a))
    n = perp(d)
    h = s.fist_n
    P_ = lambda t, r: (add(add(h, mul(d, t * ln)), mul(n, r)), add(add(h, mul(d, t * ln)), mul(n, -r)))
    prof = [(-2.4, 0.62), (4.4, 0.62), (8.0, 1.0), (11.0, 1.45), (17.6, 1.5), (18.6, 1.0)]
    left, right = zip(*[P_(t, r) for t, r in prof])
    alu = Mat((190, 206, 228), (116, 132, 172), (244, 250, 255))
    g = F.cv.group()
    g.fill(g.mask(polys=[list(left) + list(right)[::-1]], circles=[(*add(h, mul(d, -2.6 * ln)), 0.95)]), alu, shade=0.7, hi=0.5)
    grip = [P_(-2.4, 0.7), P_(3.6, 0.7)]
    g.fill(g.mask(polys=[[grip[0][0], grip[1][0], grip[1][1], grip[0][1]]]), Mat((214, 62, 66)), shade=0.4, hi=0.2)
    for t in (10.6, 11.4):
        x, y = P_(t, 1.6)
        g.line([x, y], 0.9, (214, 62, 66), 1.0)
    g.commit()


draw.Frame.prop_bat = prop_bat


def tess_anims(A):
    """The ladder and the bat, for Tess in either jacket."""
    lad = dict(l=(-9.4, -41.5), r=(9.4, -33.0), fl=(-2.2, 0.0), fr=(2.4, -7.0))
    mid = dict(l=(-9.4, -39.4), r=(9.4, -37.6), fl=(-2.3, -2.4), fr=(2.3, -4.4))
    A['climb'] = dict(frames=[
        B(hip=(-0.5, -18.0), lean=-3.0, tilt=4.0, up=0.7, **lad),
        B(hip=(0.0, -19.4), tilt=0.0, up=0.6, **mid),
        B(hip=(0.5, -18.0), lean=3.0, tilt=-4.0, up=0.7, l=(-9.4, -33.0), r=(9.4, -41.5), fl=(-2.4, -7.0), fr=(2.2, 0.0)),
        B(hip=(0.0, -19.4), tilt=0.0, up=0.6, l=(-9.4, -37.6), r=(9.4, -39.4), fl=(-2.3, -4.4), fr=(2.3, -2.4))],
        fps=7, loop=True, vel=still, drag=0.4)
    A['back'] = dict(frames=[B(hip=(0.2, -17.7), up=1.0, tilt=5.0, l=(-6.0, -16.8), r=(6.2, -17.2), fl=(-2.2, 0.0), fr=(3.0, 0.0)),
                             B(hip=(0.2, -18.0), up=1.0, tilt=5.0, l=(-6.0, -17.1), r=(6.2, -17.5), fl=(-2.2, 0.0), fr=(3.0, 0.0)),
                             B(hip=(0.2, -17.9), up=0.4, tilt=-3.0, l=(-6.0, -17.0), r=(6.2, -17.3), fl=(-2.2, 0.0), fr=(3.0, 0.0))],
                     seq=[0, 0, 0, 1, 1, 1, 0, 0, 0, 1, 1, 1, 2, 2, 2, 1], fps=4, loop=True, vel=still, drag=0.4)

    def bat(**kw):
        return S(**dict(dict(prop=('bat',), hand_n='fist', hand_f='fist', eb_n='down', eb_f='down', expr='fight', bounds=(-20.0, -58.0, 32.0, 1.0)), **kw))
    shoulder = dict(hip=(-0.6, -17.0), lean=-1.0, twist=0.35, hn=(4.6, -25.8), hf=(7.4, -25.6), bat_ang=-163.0, fn=(4.4, 0.0), ff=(-4.4, 0.0), toe_f=6.0)
    # 7 steps of 3 ticks = 21 ticks; the bat meets the ball on the fourth, at tick 9
    A['swing'] = dict(frames=[
        bat(**shoulder),
        bat(hip=(-2.0, -16.6), lean=-9.0, twist=0.8, ptwist=0.4, hn=(-5.4, -27.6), hf=(-2.4, -28.6), bat_ang=-158.0, fn=(5.2, -1.6), lift_n=True, toe_n=8.0,
            ff=(-4.6, 0.0), expr='effort', tilt=4.0),
        bat(hip=(0.2, -16.0), lean=3.0, twist=0.1, hn=(6.0, -24.2), hf=(8.6, -25.4), bat_ang=112.0, bat_len=0.8, fn=(7.6, 0.0), ff=(-4.6, 0.0), toe_f=22.0, expr='effort'),
        bat(hip=(1.8, -15.8), lean=11.0, twist=-0.7, ptwist=-0.5, hn=(14.0, -27.4), hf=(15.6, -28.6), bat_ang=-7.0, fn=(7.6, 0.0), ff=(-4.2, 0.0), toe_f=34.0, expr='shout'),
        bat(hip=(2.0, -16.0), lean=9.0, twist=-0.9, ptwist=-0.6, hn=(14.4, -33.0), hf=(15.0, -34.6), bat_ang=-58.0, bat_len=0.9, fn=(7.6, 0.0), ff=(-3.8, 0.0), toe_f=40.0, expr='shout'),
        bat(hip=(1.6, -16.4), lean=3.0, twist=-0.8, hn=(12.0, -31.0), hf=(12.6, -32.8), bat_ang=-84.0, fn=(7.4, 0.0), ff=(-3.8, 0.0), toe_f=34.0, expr='grin', near_arm_back=False),
        bat(**dict(shoulder, hip=(0.4, -17.0), fn=(5.8, 0.0), toe_f=14.0, expr='grin'))],
        contact=3, fps=20, loop=False, vel=[(-0.4, 0), (-0.5, 0), (1.0, 0), (2.0, 0), (0.6, 0), (0, 0), (0, 0)], drag=0.8)
    st = STANDS['tess']

    def rest(k, **kw):
        return bat(**dict(dict(st, hip=(st['hip'][0], st['hip'][1] - 0.3 * k), hn_at=None, hn=(6.6, -24.8 - 0.2 * k), bat_ang=-160.0, hf_at=('hip', 0.9, 1.4),
                               eb_f='back', expr='wry', lean=-1.0 - 0.6 * k), **kw))
    A['bat'] = dict(frames=[rest(0.0), rest(1.0), rest(0.4, blink=True), rest(0.6, bat_ang=-154.0, hn=(6.8, -25.2), tilt=1.0, expr='smile')],
                    seq=[0, 0, 0, 1, 1, 1, 0, 0, 0, 1, 1, 2, 0, 0, 1, 1, 3, 1, 3, 1], fps=5, loop=True, vel=still, drag=0.5)
    tap = dict(hip=(-0.4, -16.6), lean=8.0, hf=(8.8, -21.6), fn=(1.6, 0.0), ff=(-4.6, 0.0), look=(1.0, 0.1), expr='fight', near_arm_back=False)
    A['bat_tap'] = dict(frames=[bat(hn=(7.8, -20.4), bat_ang=62.0, **tap), bat(hn=(7.6, -22.4), bat_ang=30.0, **dict(tap, hf=(8.6, -23.4)))],
                        seq=[0, 1, 0, 1, 0, 0, 0, 0, 0, 0], loop_from=5, fps=8, loop=True, vel=still, drag=0.5)
    # and off she goes, the bat still on her shoulder; only the far arm swings
    legs, v = cycle(8, 34.0, 0.62, 2.4, 1.0, 'civ', 'wry', base=RELAX)
    A['bat_walk'] = dict(frames=[dict(q, act=True, prop=('bat',), hand_n='fist', eb_n='down', hn=(6.4, q['hip'][1] - 7.4), bat_ang=-160.0, bounds=(-20.0, -58.0, 32.0, 1.0))
                                 for q in legs], fps=10, loop=True, stride=34.0, vel=v, drag=0.7)
    return A


# ============================================================================= Odette

def coat_homeknit(F, J, jm):
    """Plum wool, knitted by herself: rows of stitches, a wide rib at the hem, buttons from three different coats, a ball of wool in
    the pocket."""
    s, b = F.s, F.b
    up, fwd, N = s.up, s.fwd, s.neck_base
    dx, dy = F.drag('hem', 0.7)
    g = F.cv.group(occlude=0.3)
    tp = F.torso_points(expand=0.8, hem_drop=1.6)
    low = add(s.hip, mul(up, -1.8))
    m = g.mask(polys=[tp]) * g.mask(polys=[F.halfplane(low, up)])
    bk = add(s.hip, mul(s.pfwd, -b['hip'] - 0.2))
    flap = [add(bk, mul(up, 3.0)), add(bk, mul(s.pfwd, 4.0)), add(add(low, mul(fwd, 1.0)), (dx * 0.3, 0.6)), add(add(low, mul(fwd, -b['hip'] - 1.2)), (dx, 0.6 + dy * 0.2))]
    m = np.maximum(m, g.mask(polys=[flap]))
    cut = [add(add(N, mul(fwd, 0.5)), mul(up, 0.8)), add(add(N, mul(fwd, b['chest'] + 4)), mul(up, 0.8)), add(add(s.hip, mul(fwd, b['hip'] + 6)), mul(up, -5)),
           add(add(s.hip, mul(fwd, b['hip'] * 0.5)), mul(up, -5)), add(add(N, mul(fwd, b['chest'] - 1.9)), mul(up, -4.0))]
    m = m * (1 - g.mask(polys=[cut]))
    g.fill(m, jm, shade=1.2, hi=0.5)
    T = b['torso']
    vs, vl = [], []
    for r in range(8):                                              # stitches: rows of little Vs
        u = 1.6 + r * 1.75
        for c in range(6):
            p = add(add(N, mul(up, -u)), mul(fwd, -b['back'] - 0.2 + c * 1.75))
            for q in ((0.0, 0.35), (0.45, -0.35), (0.9, 0.35)):
                (vs if c % 2 else vl).append(seg_quad(add(p, mul(up, 0.35)) if q[0] < 0.5 else add(p, add(mul(fwd, 0.9), mul(up, 0.35))),
                                                      add(p, add(mul(fwd, 0.45), mul(up, -0.35))), 0.16, 0.16))
    g.shade_region(g.mask(polys=vs), jm.shadow, 0.8)
    g.shade_region(g.mask(polys=vl), jm.light, 0.8)
    band = g.mask(polys=[F.halfplane(add(low, mul(up, 1.7)), mul(up, -1))])
    g.fill(band * (g.img_a > 0.5), jm.darker(0.1), shade=0.5, hi=0.0)
    for c in range(8):                                              # rib
        p = add(add(low, mul(up, 1.5)), mul(fwd, -b['hip'] - 1.4 + c * 1.25))
        g.line([p, add(p, mul(up, -2.2))], 0.7, jm.light, 0.8)
    e = [add(add(N, mul(fwd, 1.3)), mul(up, -0.9)), add(add(N, mul(fwd, b['chest'] - 1.9)), mul(up, -4.0)), add(add(s.hip, mul(fwd, b['hip'] * 0.52)), mul(up, -1.8))]
    g.line(e, 2.0, jm.light, 1.0)
    g.line([add(p, mul(fwd, -0.8)) for p in e], 0.7, jm.shadow, 1.0)
    for t, c in ((0.0, (255, 206, 84)), (0.4, (92, 206, 196)), (0.78, (255, 232, 200))):
        p = add(lerp(e[1], e[2], t), mul(fwd, -0.2))
        g.dot(p[0], p[1], 0.72, jm.ink, clip_to_group=True)
        g.dot(p[0], p[1], 0.52, c, clip_to_group=True)
    g.commit()
    g = F.cv.group()                                                # pocket and the wool in it
    c = add(add(s.hip, mul(up, 2.6)), mul(fwd, 0.1))
    g.fill(g.mask(polys=[ellipse_pts(c[0], c[1] - 1.1, 1.5, 1.35, 0, 18)]), Mat((255, 206, 84)), shade=0.4, hi=0.3)
    g.line([add(c, (-1.0, -1.5)), add(c, (0.9, -0.5))], 0.7, (206, 140, 40), 1.0)
    g.line([add(c, (-0.9, -0.5)), add(c, (0.6, -2.0))], 0.7, (206, 140, 40), 1.0)
    pk = [add(c, add(mul(fwd, x), mul(up, y))) for x, y in ((-1.9, 0.5), (1.9, 0.5), (1.7, -2.6), (-1.7, -2.6))]
    g.fill(g.mask(polys=[pk]), jm, shade=0.4, hi=0.35)
    g.line([pk[0], pk[1]], 1.2, jm.light, 1.0)
    g.commit()
    g = F.cv.group()                                                # shawl collar
    col = [add(add(N, mul(fwd, -2.6)), mul(up, 0.6)), add(add(N, mul(fwd, -0.6)), mul(up, 1.0)), add(add(N, mul(fwd, 1.7)), mul(up, -0.8)),
           add(add(N, mul(fwd, 1.0)), mul(up, -2.2)), add(add(N, mul(fwd, -1.2)), mul(up, -1.4))]
    g.fill(g.mask(polys=[catmull(col, True, 4)]), jm, shade=0.5, hi=0.4)
    for t in (0.2, 0.45, 0.7):
        p = lerp(col[0], col[3], t)
        g.line([add(p, mul(up, 0.9)), add(p, mul(up, -1.0))], 0.7, jm.shadow, 0.8)
    g.commit()


def knit_sleeves(F, steps):
    """The stitches go on down the sleeve, and round the cuff there is a rib."""
    def knit():
        s, lw, jm = F.s, F.b['limb'], F.L.jmat
        g = F.cv.group(inner_line=False)
        dark_, light = [], []
        for a, c, n in ((s.sh_n, s.elb_n, 5), (s.elb_n, s.wr_n, 4)):
            d = norm(sub(c, a))
            q = perp(d)
            for i in range(n):
                p = lerp(a, c, (i + 0.3) / n * 0.86)
                for k in (-1.1, 0.0, 1.1):
                    m = add(p, mul(q, k * lw))
                    o = light if k == 0.0 else dark_
                    o.append(seg_quad(add(m, add(mul(q, -0.45), mul(d, -0.35))), add(m, mul(d, 0.35)), 0.15, 0.15))
                    o.append(seg_quad(add(m, add(mul(q, 0.45), mul(d, -0.35))), add(m, mul(d, 0.35)), 0.15, 0.15))
        g.paint_flat(g.mask(polys=dark_), jm.shadow, 0.85)
        g.paint_flat(g.mask(polys=light), jm.light, 0.85)
        g.commit()
    return after(steps, 'arm_n', ('knit_n', knit))


def flower_dress(F, steps):
    mat = cloth(F.L.spec['shirt'])

    def bodice():
        g = F.cv.group(inner_line=False)
        g.fill(g.mask(polys=[F.torso_points()]) * g.mask(polys=[F.halfplane(add(F.s.hip, mul(F.s.up, 2.6)), F.s.up)]), mat, shade=1.0, hi=0.4)
        flower_field(F, g, F.s.neck_base, F.s.up, rows=(1.6, 13.0), cols=(-6.0, 8.0))
        c = add(add(F.s.neck_base, mul(F.s.fwd, 1.0)), mul(F.s.up, -0.5))               # white collar with a brooch
        g.fill(g.mask(polys=[catmull([add(c, (-2.0, -0.8)), add(c, (1.4, -0.6)), add(c, (2.6, 1.3)), add(c, (0.4, 1.6)), add(c, (-1.6, 0.8))], True, 4)]),
               Mat((255, 250, 240)), shade=0.4, hi=0.0)
        g.dot(c[0] + 1.5, c[1] + 0.5, 0.55, (255, 206, 84))
        g.commit()
    steps = after(steps, 'lower', ('skirt', lambda: span_skirt(F, mat, 5.6, 0.9, piping=((0.8, (255, 246, 224)),), flowers=True, folds=2)))
    return after(steps, 'torso', ('bodice', bodice))


def loose_bun(F, steps):
    """The spare knitting needle that holds the bun, the strands that got away, the chain of the glasses."""
    def bun():
        g = F.cv.group()
        g.line(F.HP([(-1.36, -1.17), (-0.38, -0.50)]), 3.0, (70, 44, 66), 1.0, clip_to_group=False)
        g.line(F.HP([(-1.36, -1.17), (-0.38, -0.50)]), 1.5, (92, 206, 196), 1.0, clip_to_group=False)
        g.fill(g.mask(polys=[F.H_ell(-1.37, -1.18, 0.13, 0.13)]), Mat((240, 90, 90)), shade=0.1, hi=0.05)
        g.commit()
        hm = F.L.hair
        g = F.cv.group()
        g.fill(g.mask(polys=[F.H_ell(-0.92, -0.86, 0.48, 0.45)]), hm, shade=0.5, hi=0.25)      # over the middle of the needle
        for a, r in ((0.2, 0.3), (3.0, 0.15)):
            g.line(F.HP(ellipse_pts(-0.92, -0.86, r, r * 0.9, a, 12, a0=0.0, a1=2.3)), 0.8, hm.shadow, 0.95)
        g.commit()
        g = F.cv.group(inner_line=False)
        for st in ([(-0.86, 0.2), (-1.08, 0.42), (-1.1, 0.74)], [(-0.62, 0.36), (-0.7, 0.6), (-0.56, 0.8)], [(-1.2, -0.5), (-1.4, -0.36), (-1.42, -0.1)]):
            p = catmull(st, False, 5)[:-1]
            for grow, col in ((0.045, hm.ink), (0.0, hm.base)):
                ws = [0.075 * (1 - 0.8 * q / (len(p) - 1.0)) + grow for q in range(len(p))]
                g.paint_flat(g.mask(polys=[F.HP(ribbon(p, ws))]), col)
        g.commit()
        g = F.cv.group(inner_line=False)                                                        # the chain
        pts = F.HP([(-0.26, 0.16), (-0.42, 0.5), (-0.5, 0.86)]) + [add(F.s.neck_base, add(mul(F.s.fwd, -1.6), mul(F.s.up, 0.2)))]
        g.line(catmull(pts, False, 5), 1.7, (120, 78, 30), 1.0, clip_to_group=False)
        cp = catmull(pts, False, 5)
        for p in cp[::2]:
            g.dot(p[0], p[1], 0.32, (255, 214, 96))
        g.commit()
    return after(steps, 'head', ('bun', bun))


def slippers(F, steps):
    def pom(an, toe, far):
        a = math.radians(toe)
        c = add(an, (2.4 * math.cos(a) + 0.3 * math.sin(a), 2.4 * math.sin(a) - 0.7 * math.cos(a)))
        g = F.cv.group()
        g.fill(g.mask(circles=[(c[0], c[1], 1.15)]), F._far(Mat((255, 240, 214)), far), shade=0.4, hi=0.3)
        g.commit()
    s = F.s
    steps = after(steps, 'leg_f', ('pom_f', lambda: pom(s.ank_f, s.toe_f, True)))
    return after(steps, 'lower', ('pom_n', lambda: pom(s.ank_n, s.toe_n, False)))


def prop_can(F):
    """A small tin watering can with a dent; nothing comes out of it but the last drop."""
    s = F.s
    a = math.radians(s.pose.get('prop_ang', 0.0))
    h = s.fist_n

    def T(x, y):
        x, y = x * 1.4, y * 1.3
        return add(h, (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)))
    tin = Mat((120, 190, 222), (66, 112, 168), (214, 244, 255))
    g = F.cv.group()
    g.line([T(2.6, 4.2), T(7.4, 0.4)], 3.2, tin.ink, 1.0, clip_to_group=False)
    g.line([T(2.6, 4.2), T(7.4, 0.4)], 1.7, tin.base, 1.0, clip_to_group=False)
    g.fill(g.mask(polys=[[T(6.6, 0.0), T(7.9, -1.6), T(9.0, 0.6), T(7.8, 1.4)]]), tin, shade=0.4, hi=0.2)
    g.commit()
    g = F.cv.group()
    g.line(catmull([T(-2.0, 1.6), T(-1.6, -0.4), T(1.4, -0.6), T(2.6, 1.6)], False, 6), 1.8, tin.ink, 1.0, clip_to_group=False)
    g.fill(g.mask(polys=[[T(-2.8, 1.6), T(2.9, 1.6), T(3.3, 6.4), T(1.4, 6.7), T(0.6, 6.0), T(-0.4, 6.7), T(-3.2, 6.4)]]), tin, shade=1.0, hi=0.5)
    g.line([T(-2.9, 2.7), T(3.0, 2.7)], 0.9, tin.shadow, 1.0)
    g.line([T(0.2, 4.0), T(0.9, 4.8), T(0.4, 5.4)], 0.9, tin.shadow, 1.0)
    g.line([T(0.7, 3.9), T(1.4, 4.8)], 0.8, tin.light, 1.0)
    g.commit()
    if s.pose.get('drop'):
        p = add(T(8.6, 0.6), (0.4, s.pose['drop']))
        g = F.cv.group()
        g.fill(g.mask(polys=[[add(p, (0, -1.1)), add(p, (0.6, 0.1)), add(p, (0, 0.7)), add(p, (-0.6, 0.1))]]), Mat((150, 224, 250)), shade=0.2, hi=0.1)
        g.commit()


def prop_knitting(F):
    """Needles, the scarf that grows out of them, the ball it comes from."""
    s = F.s
    a, c = s.fist_n, s.fist_f
    m = add(lerp(a, c, 0.5), (1.6, -0.6))
    wool, w2 = Mat((255, 206, 84), (212, 140, 52), (255, 240, 170)), (240, 96, 110)
    g = F.cv.group(inner_line=False)
    bx = s.pose.get('ball', 13.0)
    yarn = catmull([add(m, (1.0, 1.0)), (m[0] + 4.0, -14.0), (bx - 0.6, -7.0), (bx, -2.0)], False, 8)
    g.line(yarn, 2.2, wool.ink, 1.0, clip_to_group=False)
    g.line(yarn, 1.0, wool.base, 1.0, clip_to_group=False)
    g.commit()
    g = F.cv.group()
    g.fill(g.mask(circles=[(bx, -2.3, 2.3)]), wool, shade=0.8, hi=0.4)
    for r in (0.7, 1.4):
        g.line(ellipse_pts(bx, -2.3, r, 2.1, 0.7, 14), 0.7, wool.shadow, 0.9)
    g.commit()
    g = F.cv.group()                                    # the scarf over the lap
    kn = s.knee_n
    pts = [add(m, (-2.4, 0.4)), add(m, (2.4, 0.2)), (kn[0] + 1.6, kn[1] - 2.2), (kn[0] + 3.4, kn[1] + 3.4), (kn[0] - 0.8, kn[1] + 4.2), (kn[0] - 2.4, kn[1] - 1.8)]
    g.fill(g.mask(polys=[pts]), wool, shade=0.8, hi=0.4)
    for t in (0.2, 0.5, 0.8):
        g.line([lerp(pts[0], pts[5], t), lerp(pts[1], pts[2], t)], 1.4, w2, 1.0)
    g.line([lerp(pts[5], pts[4], 0.55), lerp(pts[2], pts[3], 0.55)], 1.4, w2, 1.0)
    for i in range(4):
        p = lerp(pts[3], pts[4], i / 3.0)
        g.line([p, add(p, (0, 1.4))], 1.2, wool.shadow, 1.0, clip_to_group=False)
    g.commit()
    k = s.pose.get('needle', 0.0)
    for sg, h in ((1, c), (-1, a)):
        d = norm((0.5 + 0.12 * k * sg, -0.9 * sg * 0.35 - 0.45))
        g = F.cv.group()
        p0, p1 = add(h, mul(d, -4.6)), add(h, mul(d, 6.0))
        g.line([p0, p1], 2.6, (60, 40, 60), 1.0, clip_to_group=False)
        g.line([p0, p1], 1.3, (176, 236, 228), 1.0, clip_to_group=False)
        g.dot(p0[0], p0[1], 0.75, (240, 90, 90))
        g.commit()


def chair(F):
    """A painted kitchen chair, seat 14 u high, carried out to the stoop."""
    s = F.s
    x = s.hip[0]
    y = -s.pose['seat']
    wood = Mat((112, 196, 150), (56, 130, 116), (196, 244, 200))
    for far in (True, False):
        g = F.cv.group()
        o = 0.9 if far else 0.0
        mt = F._far(wood, True) if far else wood
        polys = [seg_quad((x - 5.6 + o, y - 14.0), (x - 4.4 + o, y), 0.7, 0.75), seg_quad((x - 4.4 + o, y), (x - 5.4 + o, 0.0), 0.75, 0.6),
                 seg_quad((x + 4.6 + o, y), (x + 5.2 + o, 0.0), 0.75, 0.6), seg_quad((x - 4.8 + o, -5.0), (x + 4.9 + o, -5.0), 0.45, 0.45)]
        g.fill(g.mask(polys=polys), mt, shade=0.4, hi=0.25)
        g.commit()
    g = F.cv.group()
    g.fill(g.mask(polys=[[(x - 6.2, y - 14.6), (x - 3.9, y - 14.6), (x - 3.4, y - 11.0), (x - 5.7, y - 11.0)], [(x - 5.9, y - 9.0), (x - 3.6, y - 9.0), (x - 3.4, y - 7.0), (x - 5.6, y - 7.0)],
                         [(x - 5.4, y), (x + 5.8, y), (x + 5.6, y + 1.6), (x - 5.2, y + 1.6)]]), wood, shade=0.4, hi=0.3)
    g.commit()


draw.Frame.prop_can, draw.Frame.prop_knitting = prop_can, prop_knitting


def odette_anims(A):
    """Bent, slow, and nobody's fool."""
    base = dict(hip=(0.0, -17.0), lean=10.0, tilt=-3.0, fn=(2.4, 0.0), ff=(-2.0, 0.0), hn=(7.0, -20.6), hf=(8.2, -21.2), hand_n='relax', hand_f='relax',
                eb_n='back', eb_f='back', expr='easy')

    def O(k=0.0, **kw):
        d = dict(base, lean=base['lean'] - 0.7 * k, hip=(0.0, -17.0 - 0.25 * k))
        d.update(kw)
        return S(**d)
    for n in ('idle', 'walk', 'run'):
        for f in A[n]['frames']:
            f['lean'] += 7.0
            f['tilt'] = f['tilt'] - 2.0
    for f in A['knockdown']['frames']:                               # room for the slippers when she lies down
        f['bounds'] = (-20.0, -20.0, 17.0, 1.0)
    A['idle'] = dict(frames=[O(0.5 - 0.5 * math.cos(2 * math.pi * i / 6), blink=i == 4) for i in range(6)], fps=6, loop=True, vel=still)
    A['stand'] = dict(frames=[O(0.0), O(0.5), O(1.0), O(0.2, blink=True), O(0.5, tilt=-9.0, look=(0.9, -0.5), expr='listen')],
                      seq=[0, 0, 1, 2, 2, 1, 0, 0, 1, 2, 2, 1, 3, 0, 1, 2, 2, 1, 0, 4, 4, 4, 4, 1], fps=5, loop=True, vel=still, drag=0.5)
    talk = [O(0.0, expr='talk'), O(0.4, expr='talk_b', hn=(10.6, -27.0), hand_n='open', eb_n='down', tilt=-6.0),
            O(0.8, expr='talk', hn=(11.4, -28.6), hand_n='point', eb_n='down', tilt=-8.0, fist_ang_n=-50.0),
            O(0.4, expr='talk_b', hn=(8.6, -23.0), hand_n='relax', eb_n='down', tilt=-2.0)]
    A['talk'] = dict(frames=talk, seq=[0, 1, 2, 2, 1, 3], fps=6, loop=True, vel=still)

    def sit(k, **kw):
        return S(**dict(dict(seat=14.0, hip=(-3.2, 0.0), lean=9.0 - 1.0 * k, tilt=-2.0 + 0.5 * k, fn=(5.6, -0.4), ff=(7.4, -0.4), hn_at=('thigh_n', 0.7, 0.9),
                             hf_at=('thigh_n', 0.86, 1.2), hand_n='relax', hand_f='relax'), **kw))
    A['sit'] = dict(frames=[sit(0.0), sit(1.0), sit(0.4, blink=True), sit(0.5, tilt=-8.0, look=(0.8, -0.6), expr='smile')],
                    seq=[0, 0, 0, 1, 1, 1, 0, 0, 0, 1, 1, 2, 0, 0, 1, 1, 3, 3, 3, 3, 1], fps=4, loop=True, vel=still, drag=0.4)
    ges = dict(hn_at=None, eb_n='down')
    A['sit_talk'] = dict(frames=[sit(0.0, expr='talk'), sit(0.6, expr='talk_b', hn=(7.6, -26.6), hand_n='open', tilt=-5.0, **ges),
                                 sit(0.8, expr='talk', hn=(9.0, -28.8), hand_n='point', fist_ang_n=-60.0, tilt=-7.0, **ges),
                                 sit(0.3, expr='talk_b', hn=(7.0, -23.0), hand_n='relax', **ges)], fps=6, loop=True, vel=still, drag=0.4)

    def wave(x, y, a, **kw):
        return O(0.4, **dict(dict(hn_at=('abs', x, y), hand_n='open', eb_n='down', fist_ang_n=a, expr='happy', tilt=-10.0, lean=6.0, near_arm_back=True), **kw))
    A['wave'] = dict(frames=[wave(12.6, -25.0, -50.0, expr='smile', near_arm_back=False), wave(14.2, -33.4, -106.0), wave(15.4, -32.2, -78.0), wave(16.0, -30.4, -50.0)],
                     seq=[0, 1, 2, 3, 2, 1, 2, 3, 2], loop_from=1, fps=7, loop=True, vel=still)

    def water(ang, k, **kw):
        return O(k, **dict(dict(hn=(11.6, -27.0 - 0.6 * k), hand_n='fist', eb_n='down', prop=('can',), prop_ang=ang, hf=(3.0, -17.6), lean=12.0, tilt=1.0, look=(1.0, 0.7),
                                expr='smile', bounds=(0.0, -38.0, 32.0, 1.0)), **kw))
    A['water'] = dict(frames=[water(2.0, 0.0), water(24.0, 0.6), water(32.0, 1.0), water(27.0, 0.6, drop=2.4, expr='listen', tilt=3.0)],
                      seq=[0, 1, 1, 2, 2, 2, 1, 1, 2, 2, 1, 1, 2, 2, 3, 3, 1, 2, 2], loop_from=1, fps=5, loop=True, vel=still, drag=0.5)

    def knit(k, x, **kw):
        return sit(k, **dict(dict(hn_at=None, hf_at=None, hn=(7.2 + x, -24.6 + 0.5 * x), hf=(10.0 - x, -25.4 - 0.4 * x), hand_n='fist', hand_f='fist', eb_n='down', eb_f='down',
                                  prop=('knitting',), needle=x * 2, ball=14.0, chair=True, lean=11.0, tilt=4.0, look=(1.0, 0.9), expr='easy', bounds=(-14.0, -36.0, 20.0, 1.0)), **kw))
    A['knit'] = dict(frames=[knit(0.0, -0.8), knit(0.3, 0.8), knit(0.6, 0.0), knit(0.5, 0.4, tilt=-6.0, look=(1.0, -0.1), expr='wry')],
                     seq=[0, 1, 0, 1, 2, 0, 1, 0, 1, 0, 1, 2, 0, 1, 3, 3, 3, 3, 0, 1], fps=6, loop=True, vel=still, drag=0.3)
    A['look_up'] = dict(frames=[O(0.0, lean=5.0, tilt=-20.0, look=(0.8, -1.0), expr='awe'), O(1.0, lean=5.0, tilt=-21.0, look=(0.8, -1.0), expr='smile')],
                        seq=[0, 0, 0, 1, 1, 1], fps=4, loop=True, vel=still, drag=0.4)
    A['look_down'] = dict(frames=[O(0.0, tilt=13.0, look=(1.0, 1.0), expr='listen'), O(1.0, tilt=12.0, look=(1.0, 1.0), expr='listen')],
                          seq=[0, 0, 0, 1, 1, 1], fps=4, loop=True, vel=still, drag=0.4)
    lau = dict(hn_at=('chest', 3.4, 5.0), hand_n='open', fist_ang_n=-40.0, eb_n='down', expr='laugh')
    A['laugh'] = dict(frames=[O(0.0, lean=4.0, tilt=-15.0, **lau), O(1.0, lean=6.0, tilt=-11.0, **lau), O(0.0, lean=15.0, tilt=2.0, hip=(-0.8, -16.4), **lau),
                              O(0.0, lean=17.0, tilt=5.0, hip=(-0.8, -16.0), **lau)], seq=[0, 1, 0, 1, 2, 3, 2, 3, 2, 1], fps=8, loop=True, vel=still, drag=0.6)

    def peek(k, **kw):
        return O(0.0, **dict(dict(hip=(-2.0 + 2.0 * k, -16.8), lean=12.0 + 7.0 * k, tilt=-10.0 - 4.0 * k, hn_at=('abs', 11.4 + 1.4 * k, -22.0), hf_at=('abs', 11.8 + 1.4 * k, -26.4), hand_n='open', hand_f='open', eb_n='down',
                                  eb_f='down', fist_ang_n=-60.0, fist_ang_f=-60.0, fn=(1.8, 0.0), ff=(-3.6, 0.0), toe_f=18.0 * k, look=(1.0, 0.0)), **kw))
    A['peek'] = dict(frames=[peek(0.0, expr='listen'), peek(1.0, expr='surprised'), peek(0.9, expr='wry')], seq=[0, 0, 1, 1, 1, 2, 2, 2, 2, 2, 2, 2], loop_from=5, fps=5,
                     loop=True, vel=still, drag=0.4)
    A['offer'] = dict(frames=[O(0.0, hn=(8.6, -23.0), hf=(9.6, -24.0), prop=('card',), hand_n='open', hand_f='open', eb_n='down', eb_f='down'),
                              O(0.6, hn=(13.6, -25.4), hf=(13.0, -26.2), prop=('card',), hand_n='open', hand_f='open', eb_n='down', eb_f='down', expr='smile', tilt=-7.0)],
                      seq=[0, 1, 1], loop_from=1, fps=5, loop=True, vel=still, drag=0.4)
    return A


# ============================================================================= Walter

def _mane(d):
    """Swept back from the forehead, long over the collar: a musician's hair, thinner than it was."""
    k = 0.3
    lock = lambda *p: (catmull(list(p), True, 4), {'sub': True})
    front = lambda *p: (catmull(list(p), True, 4), {'sub': True, 'face': True})
    a, b_ = d[0] * k, d[1] * k
    return [(ellipse_pts(-0.3, -0.3, 0.94, 0.8, 0, 40), {}),
            front((0.66, -0.7), (0.5, -1.16), (0.0, -1.3), (-0.62, -1.28), (-1.16, -1.22), (-0.9, -0.98), (-0.3, -0.92), (0.2, -0.66)),
            lock((-0.2, -1.04), (-0.8, -1.06), (-1.26, -0.72), (-1.36 + a, -0.2 + b_), (-1.0, -0.4), (-0.5, -0.66)),
            lock((-0.5, -0.6), (-1.0, -0.42), (-1.3, 0.0), (-1.42 + a, 0.56 + b_), (-0.98, 0.3), (-0.56, -0.1)),
            lock((-0.5, -0.2), (-0.86, 0.08), (-1.06, 0.5), (-1.38 + a, 1.02 + b_), (-0.76, 0.94), (-0.34, 0.3))]


draw.CUSTOM_FRONT['mane'] = _mane
draw.CUSTOM_BACK['mane'] = lambda d: [[(-1.0, 0.0), (-1.24 + d[0] * 0.4, 1.0 + d[1] * 0.4), (-0.8, 1.0), (-0.3, 0.9), (-0.3, 0.1)]]
_shapes = draw.V1.hair_shapes
draw.V1.hair_shapes = lambda st: ([], [], -0.62, False) if st == 'mane' else _shapes(st)


def waistcoat(F, steps):
    def vest():
        s, b = F.s, F.b
        up, fwd, N = s.up, s.fwd, s.neck_base
        g = F.cv.group()
        m = g.mask(polys=[F.torso_points(expand=0.15)]) * g.mask(polys=[F.halfplane(add(s.hip, mul(up, 1.0)), up)])
        m = m * (1 - g.mask(polys=[[add(add(N, mul(fwd, -3)), mul(up, 3)), add(add(N, mul(fwd, 8)), mul(up, 3)), add(add(N, mul(fwd, 8)), mul(up, -3.4)),
                                    add(add(N, mul(fwd, b['chest'] - 1.0)), mul(up, -6.4)), add(N, mul(fwd, 0.4))]]))
        g.fill(m, Mat((255, 236, 190), (214, 170, 128), (255, 250, 226)), shade=0.9, hi=0.3)
        for k in range(3):
            p = add(add(s.hip, mul(up, 3.0 + 2.1 * k)), mul(fwd, b['waist'] * 0.8 + 0.15 * k))
            g.dot(p[0], p[1], 0.42, (190, 126, 60), clip_to_group=True)
        g.commit()
        g = F.cv.group(inner_line=False)                            # a watch chain: gold, the only new thing on him
        a, c = add(add(s.hip, mul(up, 4.6)), mul(fwd, 0.2)), add(add(s.hip, mul(up, 5.0)), mul(fwd, b['waist'] * 0.9))
        g.line(catmull([a, add(lerp(a, c, 0.5), mul(up, -1.3)), c], False, 5), 1.0, (236, 180, 60), 1.0, clip_to_group=False)
        g.commit()
    return after(steps, 'torso', ('vest', vest))


def coat_tails(F, J, jm):
    """An evening coat of 1959, let out once and mended twice: satin lapels, cut away in front, two long tails with buttons above
    them, a roll of music in the tail pocket."""
    s, b = F.s, F.b
    up, fwd, N = s.up, s.fwd, s.neck_base
    dx, dy = F.drag('hem', 1.0)
    satin = Mat(lerp_c(jm.light, (150, 180, 250), 0.45), jm.base, (200, 220, 255))
    seated = s.pose['seat'] is not None
    ky = max(s.knee_n[1], s.knee_f[1])
    flat = abs(s.lean) > 48
    dn = mul(up, -1) if flat else (0.0, 1.0)
    bk = mul(s.pfwd, -1.0)
    ln = (abs(s.hip[1]) - 3.0) if seated else (12.6 if flat else ky - s.hip[1] + 5.0)
    root = add(s.hip, mul(up, 3.4))
    for i in (1, 0):                                                # far tail, near tail
        o = 0.0 if i else 1.5
        a, c = add(root, mul(fwd, -b['waist'] - 0.4 + o)), add(root, mul(fwd, 0.6 - 1.6 * i))
        tip = add(add(s.hip, mul(dn, ln - 1.4 * i)), add(mul(bk, b['hip'] + 1.6 - o * 1.1), (dx * (1.0 - 0.2 * i), dy * 0.4)))
        g = F.cv.group(occlude=0.2)
        pts = [a, c, add(lerp(c, tip, 0.55), mul(bk, -0.6)), add(tip, mul(bk, -1.7)), add(tip, mul(bk, 1.4)), add(add(s.hip, mul(bk, b['hip'] + 0.9 - o)), mul(dn, 2.0))]
        g.fill(g.mask(polys=[catmull(pts, True, 3)]), F._far(jm, bool(i)), shade=1.1, hi=0.45)
        if not i:
            g.line([lerp(a, c, 0.55), add(lerp(a, tip, 0.8), mul(bk, -0.2))], 0.9, jm.shadow, 1.0)
            q = add(lerp(a, tip, 0.62), mul(bk, -0.4))                 # the patch, sewn on by somebody who plays better than he sews
            g.fill(g.mask(polys=[[add(q, (-1.2, -1.2)), add(q, (1.2, -1.0)), add(q, (1.1, 1.3)), add(q, (-1.1, 1.1))]]) * (g.img_a > 0.5), Mat((96, 120, 206)), shade=0.2, hi=0.0)
            g.line([add(q, (-1.2, 1.2)), add(q, (1.1, 1.4))], 0.7, (240, 226, 190), 1.0)
        g.commit()
    g = F.cv.group(occlude=0.3)
    m = g.mask(polys=[F.torso_points(expand=0.5)]) * g.mask(polys=[F.halfplane(add(s.hip, mul(up, 2.4)), up)])
    cut = [add(add(N, mul(fwd, 0.4)), mul(up, 0.8)), add(add(N, mul(fwd, b['chest'] + 4)), mul(up, 0.8)), add(add(s.hip, mul(fwd, b['waist'] + 5)), mul(up, -2)),
           add(add(s.hip, mul(fwd, -0.6)), mul(up, -2)), add(add(s.hip, mul(fwd, 0.7)), mul(up, 4.4)), add(add(N, mul(fwd, b['chest'] - 2.4)), mul(up, -5.0))]
    m = m * (1 - g.mask(polys=[cut]))
    g.fill(m, jm, shade=1.2, hi=0.5)
    e = [add(add(N, mul(fwd, 0.6)), mul(up, -0.2)), add(add(N, mul(fwd, b['chest'] - 2.6)), mul(up, -5.0)), add(add(s.hip, mul(fwd, 0.6)), mul(up, 4.0))]
    lap = [add(add(N, mul(fwd, -1.4)), mul(up, 0.4)), e[0], add(e[1], mul(fwd, 0.1)), add(e[1], mul(up, -2.2)), add(add(N, mul(fwd, -0.6)), mul(up, -4.4)),
           add(add(N, mul(fwd, 0.3)), mul(up, -3.6)), add(add(N, mul(fwd, -1.6)), mul(up, -2.4))]
    g.fill(g.mask(polys=[lap]) * (g.img_a > 0.5), satin, shade=0.6, hi=0.3)
    g.line(lap[3:] + [lap[0]], 0.8, jm.ink, 0.95)
    for u, v in ((3.6, -0.1), (5.6, -0.2)):                         # buttons above the tails
        p = add(add(s.hip, mul(up, u)), mul(fwd, v * b['waist'] - 1.2))
        g.dot(p[0], p[1], 0.5, (240, 196, 90), clip_to_group=True)
    g.line([add(add(N, mul(up, -3.4)), mul(fwd, -b['back'] * 0.7)), add(add(N, mul(up, -9.0)), mul(fwd, -b['waist'] * 0.55))], 0.8, jm.light, 0.8)
    g.commit()
    g = F.cv.group()                                                # a carnation, paper
    c = add(add(N, mul(up, -3.6)), mul(fwd, b['chest'] - 3.0))
    g.fill(g.mask(circles=[(c[0] - 0.5, c[1], 0.8), (c[0] + 0.5, c[1] - 0.2, 0.8), (c[0], c[1] - 0.7, 0.75), (c[0], c[1] + 0.5, 0.7)]), Mat((240, 84, 92)), shade=0.3, hi=0.2)
    g.commit()
    g = F.cv.group()                                                # wing collar and white tie
    c = add(add(N, mul(up, -0.2)), mul(fwd, 1.5))
    g.fill(g.mask(polys=[[add(c, (-2.4, -1.0)), add(c, (1.3, -0.9)), add(c, (1.2, 0.8)), add(c, (-2.0, 0.9))]]), Mat((255, 252, 246)), shade=0.4, hi=0.0)
    g.commit()
    g = F.cv.group()
    c = add(c, (0.9, 0.9))
    for sg in (-1, 1):
        g.fill(g.mask(polys=[catmull([c, add(c, (sg * 2.1, -1.25)), add(c, (sg * 2.4, 0.1)), add(c, (sg * 2.0, 1.35))], True, 3)]), Mat((255, 250, 238), (206, 196, 214), (255, 255, 255)), shade=0.4, hi=0.0)
    g.dot(c[0], c[1], 0.65, (232, 222, 226))
    g.commit()


def long_fingers(F, steps):
    """A pianist's hands: the fingers go on where other people's stop."""
    def more(sd):
        s = F.s
        if sd == 'n':                                               # the shoulder seam, sewn again in the wrong colour
            d = norm(sub(s.elb_n, s.sh_n))
            q, lw = perp(d), F.b['limb']
            g = F.cv.group(inner_line=False)
            p = add(s.sh_n, mul(d, 1.0))
            g.line([add(p, mul(q, -1.9 * lw)), add(p, add(mul(q, 1.9 * lw), mul(d, 0.3)))], 0.9, F.L.jmat.shadow, 1.0, clip_to_group=False)
            for k in (-1.4, -0.7, 0.0, 0.7, 1.4):
                m = add(p, mul(q, k * lw))
                g.line([add(m, mul(d, -0.4)), add(m, mul(d, 0.5))], 0.7, (240, 214, 150), 1.0, clip_to_group=False)
            g.commit()
        kind = s.pose['hand_' + sd]
        if kind not in ('open', 'relax'):
            return
        wr, fist = (s.wr_n, s.fist_n) if sd == 'n' else (s.wr_f, s.fist_f)
        d = norm(sub(fist, wr))
        n = perp(d)
        n = n if n[1] > 0 else mul(n, -1)
        fr = F.b['fist']
        sk = F._far(F.L.skin, sd == 'f')
        play = s.pose.get('keys')
        o = add(wr, mul(d, fr * (1.7 if kind == 'open' else 1.35)))
        g = F.cv.group()
        polys = []
        for i, v in enumerate((-0.62, 0.0, 0.62)):
            p0 = add(o, mul(n, v * fr))
            p1 = add(p0, mul(d, fr * (0.9 - 0.12 * abs(i - 1)))) if not play else add(p0, (0.5 + 0.35 * i, 1.7 + (0.5 if (i + play) % 2 else -0.2)))
            polys.append(seg_quad(p0, p1, 0.5, 0.42))
        g.fill(g.mask(polys=polys), sk, shade=0.2, hi=0.1)
        g.commit()
    out = []
    for name, fn in steps:
        out.append((name, (lambda fn=fn, sd=name[-1]: (fn(), more(sd)))) if name in ('arm_n', 'arm_f') else (name, fn))
    return out


def pencil_moustache(F, steps):
    def draw_it():
        g = F.cv.group(inner_line=False)
        hm = F.L.hair
        lip = [(0.40, 0.75), (0.54, 0.66), (0.70, 0.615), (0.80, 0.62), (0.93, 0.665), (0.90, 0.70), (0.78, 0.672), (0.68, 0.675), (0.55, 0.725)]
        g.paint_flat(g.mask(polys=[F.HP(catmull(lip, True, 4))]) * (F.cv.a > 0.5), (112, 92, 118))
        for x, w in ((0.32, 0.17), (0.8, 0.11)):                    # nineteen years of the same four floors under his eyes
            g.line(F.HP(catmull([(x - w, 0.40), (x, 0.45), (x + w, 0.40)], False, 4)), 0.8, F.L.skin.shadow, 0.95, clip_to_group=False)
        g.commit()
    return after(steps, 'head', ('moustache', draw_it))


def piano_stool(F, steps):
    """Drawn with whoever sits: a round stool with a velvet top, so that the picture works in any room. Also Odette's chair."""
    if not F.s.pose.get('stool'):
        return steps

    def stool():
        s = F.s
        x, y = s.hip[0] + 0.4, -s.pose['seat']
        g = F.cv.group()
        w = Mat((150, 78, 54), (92, 40, 52), (220, 146, 96))
        g.fill(g.mask(polys=[seg_quad((x, y + 1.4), (x, -4.6), 1.0, 1.2), seg_quad((x, -5.2), (x - 5.0, -0.2), 0.95, 0.75), seg_quad((x, -5.2), (x + 5.0, -0.2), 0.95, 0.75),
                             seg_quad((x, -5.2), (x + 0.9, 0.3), 0.85, 0.7)]), w, shade=0.6, hi=0.3)
        for k in range(3):
            g.line([(x - 1.0, y + 3.6 + k * 1.3), (x + 1.0, y + 3.2 + k * 1.3)], 0.8, w.shadow, 1.0)
        for fx in (-5.0, 5.0):
            g.dot(x + fx, -0.4, 0.7, (240, 196, 90))
        g.commit()
        g = F.cv.group()
        g.fill(g.mask(polys=[catmull([(x - 5.8, y + 0.6), (x - 5.0, y - 0.7), (x, y - 1.1), (x + 5.0, y - 0.7), (x + 5.8, y + 0.6), (x + 5.0, y + 1.6), (x - 5.0, y + 1.6)], True, 4)]),
               Mat((206, 52, 82)), shade=0.6, hi=0.4)
        g.line([(x - 5.4, y + 1.3), (x + 5.4, y + 1.3)], 1.1, (240, 196, 90), 1.0)
        g.commit()
    return [('stool', stool)] + steps


def kitchen_chair(F, steps):
    return [('chair', lambda: chair(F))] + steps if F.s.pose.get('chair') else steps


def prop_sheet(F):
    """One page of music in the near hand, 'prop_ang' turns it, 'prop_w' < 1 while it is being turned over."""
    s = F.s
    a = math.radians(s.pose.get('prop_ang', 0.0))
    w = s.pose.get('prop_w', 1.0) * 7.6
    h = add(s.fist_n, (0.6, 0.2))

    def T(x, y):
        return add(h, (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)))
    g = F.cv.group()
    g.fill(g.mask(polys=[[T(0, -7.6), T(w, -7.6), T(w, 1.0), T(0, 1.0)]]), PAPER, shade=0.5, hi=0.0)
    if w > 2.5:
        for r in range(3):
            y = -6.3 + r * 2.4
            for q in (0.0, 0.6):
                g.line([T(0.7, y + q), T(w - 0.7, y + q)], 0.55, (150, 140, 170), 0.95)
            for i in range(3):
                p = T(1.4 + i * (w - 2.4) / 2.0, y + 0.3 * ((i + r) % 3))
                g.dot(p[0], p[1], 0.42, (92, 52, 150))                 # purple ink
    g.commit()


draw.Frame.prop_sheet = prop_sheet


def walter_anims(A):
    """Upright from the waist, everything careful: the hands were always the part of him that mattered."""
    base = dict(hip=(0.0, -17.7), lean=2.0, tilt=3.0, fn=(1.8, 0.0), ff=(-2.8, 0.0), toe_f=6.0, hn=(5.4, -19.4), hf=(6.8, -19.8), hand_n='relax', hand_f='relax', eb_n='back',
                eb_f='back', expr='easy')

    def W(k=0.0, **kw):
        return S(**dict(dict(base, hip=(0.0, -17.7 - 0.3 * k), lean=2.0 - 0.6 * k), **kw))
    A['idle'] = dict(frames=[W(0.5 - 0.5 * math.cos(2 * math.pi * i / 6), blink=i == 4) for i in range(6)], fps=6, loop=True, vel=still)
    A['stand'] = dict(frames=[W(0.0), W(1.0), W(0.4, blink=True), W(0.6, tilt=9.0, look=(0.8, 0.9), hn=(6.0, -21.2), hf=(7.6, -20.6))],
                      seq=[0, 0, 0, 1, 1, 1, 0, 0, 0, 1, 1, 2, 0, 0, 1, 1, 3, 3, 3, 3, 1], fps=4, loop=True, vel=still, drag=0.5)
    A['talk'] = dict(frames=[W(0.0, expr='talk'), W(0.5, expr='talk_b', hn=(10.4, -25.0), hand_n='open', eb_n='down', tilt=0.0),
                             W(0.8, expr='talk', hn=(11.4, -26.8), hand_n='open', eb_n='down', tilt=-1.0, fist_ang_n=-30.0),
                             W(0.3, expr='talk_b', hn=(8.0, -21.6), eb_n='down', tilt=4.0)], fps=5, loop=True, vel=still)
    fr, v = cycle(8, 30.0, 0.62, 2.0, 2.4, 'civ', 'easy', base=RELAX)
    for f in fr:
        f.update(act=True, tilt=f['tilt'] + 3.0)
    A['walk'] = dict(frames=fr, fps=10, loop=True, stride=30.0, vel=v)
    A['wave'] = scene_anims('walter')['wave']

    def P_(k, **kw):                                                # at the piano; keys 25 u high, 10 to 17 u in front
        return S(**dict(dict(seat=14.0, stool=True, hip=(-3.4, 0.0), lean=7.0 + 1.6 * k, tilt=6.0 + 2.0 * k, fn=(8.4, 0.0), ff=(4.0, 0.0), toe_f=0.0, eb_n='down', eb_f='down',
                             hand_n='open', hand_f='open', bounds=(-14.0, -44.0, 22.0, 1.0)), **kw))

    def play(k, xn, yn, xf, yf, key, **kw):
        return P_(k, **dict(dict(hn_at=('abs', xn + 1.4, -26.2 - yn), hf_at=('abs', xf + 1.4, -26.4 - yf), fist_ang_n=8.0, fist_ang_f=6.0, keys=key, expr='bliss', toe_n=-10.0 if yn > 1 else 0.0), **kw))
    A['play'] = dict(frames=[play(0.0, 11.6, 0.0, 14.6, 1.8, 1), play(0.5, 11.2, 1.8, 15.0, 0.0, 2), play(1.0, 12.6, 0.0, 15.6, 1.4, 2),
                             play(0.6, 13.2, 2.4, 14.6, 0.0, 1, expr='tender', look=(1.0, 0.8)), play(0.2, 12.0, 0.0, 13.6, 2.2, 1, tilt=1.0),
                             play(-0.8, 10.6, 3.4, 14.0, 0.0, 2, tilt=-4.0)],
                     seq=[0, 1, 0, 2, 3, 2, 4, 5, 4, 1, 0, 1, 2, 3, 4, 5], fps=5, loop=True, vel=still, drag=0.5)
    rest = dict(hn_at=('thigh_n', 0.72, 0.9), hf_at=('thigh_f', 0.9, 0.8), hand_n='relax', hand_f='relax')
    A['sit'] = dict(frames=[P_(-0.4, tilt=0.0, expr='listen', **rest), P_(-1.0, tilt=-1.0, expr='listen', **rest), P_(-0.6, tilt=1.0, blink=True, **rest),
                            P_(0.0, tilt=11.0, look=(0.9, 1.0), expr='tender', **rest)],
                    seq=[0, 0, 0, 1, 1, 1, 0, 0, 0, 1, 1, 2, 0, 0, 1, 1, 3, 3, 3, 3, 3, 1], fps=4, loop=True, vel=still, drag=0.4)
    A['sit_talk'] = dict(frames=[P_(-0.4, tilt=1.0, expr='talk', **rest), P_(-0.7, tilt=-2.0, expr='talk_b', hn=(7.6, -28.0), hf_at=('thigh_f', 0.9, 0.8), hand_f='relax'),
                                 P_(-0.9, tilt=-3.0, expr='talk', hn=(8.8, -29.6), fist_ang_n=-30.0, hf_at=('thigh_f', 0.9, 0.8), hand_f='relax'),
                                 P_(-0.4, tilt=3.0, expr='talk_b', hn=(7.0, -24.6), hand_n='relax', hf_at=('thigh_f', 0.9, 0.8), hand_f='relax')], fps=5, loop=True, vel=still, drag=0.4)
    low = dict(hf_at=('abs', 15.4, -26.4), fist_ang_f=6.0, hand_n='fist', look=(1.0, -0.6), expr='busy', bounds=(-14.0, -50.0, 28.0, 1.0))
    A['page'] = dict(frames=[P_(0.6, hn=(14.0, -36.0), tilt=-7.0, prop=('sheet',), prop_ang=-4.0, **low), P_(0.3, hn=(12.4, -37.4), tilt=-9.0, prop=('sheet',), prop_w=0.5, prop_ang=-10.0, **low),
                             P_(0.0, hn=(9.6, -35.0), tilt=-6.0, prop=('sheet',), prop_w=0.75, prop_ang=8.0, **low), P_(0.4, hn=(12.0, -30.0), tilt=0.0, **dict(low, hand_n='open', expr='smile'))],
                     fps=6, loop=False, vel=still, drag=0.4)
    A['offer'] = dict(frames=[W(0.0, hn=(7.6, -24.0), hand_n='open', eb_n='down', prop=('card',), tilt=8.0, look=(1.0, 0.8), hf=(8.0, -24.6), hand_f='open', eb_f='down'),
                              W(0.5, hn=(13.4, -25.6), hand_n='open', eb_n='down', prop=('card',), tilt=0.0, hf=(13.4, -26.4), hand_f='open', eb_f='down', expr='smile', lean=6.0),
                              W(0.9, hn=(13.2, -25.2), hand_n='open', eb_n='down', prop=('card',), tilt=2.0, hf=(13.2, -26.0), hand_f='open', eb_f='down', expr='tender', lean=6.0)],
                      seq=[0, 1, 1, 1, 2, 2, 2], loop_from=1, fps=5, loop=True, vel=still, drag=0.5)
    A['look_up'] = dict(frames=[W(0.0, lean=-3.0, tilt=-19.0, look=(0.8, -1.0), expr='awe', hn=(1.8, -17.2), hf=(-0.6, -17.6)),
                                W(1.0, lean=-3.0, tilt=-20.0, look=(0.8, -1.0), expr='awe', hn=(1.8, -17.4), hf=(-0.6, -17.8)),
                                W(0.6, lean=-3.0, tilt=-17.0, look=(0.6, -1.0), expr='tender', hn=(1.8, -17.3), hf=(-0.6, -17.7))],
                        seq=[0, 0, 0, 1, 1, 1, 0, 0, 2, 2, 2, 2], fps=4, loop=True, vel=still, drag=0.4)
    return A


# ============================================================================= Harold

LETTERS = {'H': [[(0, 0), (0, 2)], [(1, 0), (1, 2)], [(0, 1), (1, 1)]], 'A': [[(0, 2), (0.5, 0), (1, 2)], [(0.2, 1.3), (0.8, 1.3)]],
           'R': [[(0, 2), (0, 0), (0.9, 0.1), (0.95, 0.8), (0, 1), (1, 2)]], 'O': [[(0.5, 0), (1, 0.5), (1, 1.5), (0.5, 2), (0, 1.5), (0, 0.5), (0.5, 0)]],
           'L': [[(0, 0), (0, 2), (1, 2)]], 'D': [[(0, 0), (0, 2), (0.6, 1.9), (1, 1.3), (1, 0.7), (0.6, 0.1), (0, 0)]]}


def harold(exprs):
    """The walrus in his case, seen from the front: leather and brass, one gold tusk. Eyes, jaw and lamp make the face."""
    leather, dark = Mat((190, 112, 66), (124, 62, 56), (232, 164, 104)), (70, 34, 46)
    pad = Mat((246, 206, 150), (200, 138, 104), (255, 236, 196))
    brass = Mat((236, 178, 66), (158, 98, 44), (255, 236, 156))
    velvet = Mat((116, 40, 100), (72, 24, 82), (166, 66, 130))
    F = {   # lamp, glow, pupil (x, y, size), lids (upper cover 0..1, tilt), jaw, monocle in place
        'neutral': dict(lamp=(255, 190, 84), glow=0.30, eye=(0.45, 0.1, 1.0), lid=0.42, tilt=0.0, jaw=0.4),
        'happy': dict(lamp=(255, 240, 120), glow=0.75, eye=(0.2, -0.35, 1.15), lid=0.16, tilt=0.35, jaw=3.4, low=0.36),
        'angry': dict(lamp=(255, 74, 60), glow=0.6, eye=(0.0, 0.25, 0.7), lid=0.46, tilt=-0.75, jaw=1.2),
        'surprised': dict(lamp=(214, 250, 255), glow=0.9, eye=(0.0, 0.0, 0.55), lid=0.0, tilt=0.0, jaw=4.4, off=True),
        'sad': dict(lamp=(96, 126, 220), glow=0.18, eye=(-0.1, 0.62, 1.0), lid=0.44, tilt=0.8, jaw=0.0)}
    strip = Image.new('RGBA', (192 * len(exprs), 192), (0, 0, 0, 0))
    for i, e in enumerate(exprs):
        f = F.get(e, F['happy'])
        cv = Canvas(-24.0, -24.0, 24.0, 24.0, den=4.0)
        cv.line_scale = 1.6
        E = lambda x, y, rx, ry, a=0.0, n=40: ellipse_pts(x, y, rx, ry, math.radians(a), n=n)
        arch = lambda r, top, bot: [(-r, bot), (-r, top + r * 0.62)] + [(-r * math.cos(t * math.pi / 16), top + r * 0.62 * (1 - math.sin(t * math.pi / 16))) for t in range(1, 16)] + [(r, top + r * 0.62), (r, bot)]
        g = cv.group()                                              # the case
        g.fill(g.mask(polys=[arch(22.6, -22.8, 23.0)]), brass, shade=1.4, hi=0.7)
        for x in (-21.0, 21.0):
            for y in (-6.0, 3.0, 12.0):
                g.dot(x, y, 0.6, brass.shadow)
                g.dot(x - 0.15, y - 0.15, 0.3, brass.light)
        g.commit()
        g = cv.group()                                              # curtain
        inner = g.mask(polys=[arch(19.4, -19.6, 23.0)])
        g.fill(inner, velvet, shade=1.4, hi=0.0)
        for k in range(-4, 5):
            x = k * 4.4
            g.line([(x * 0.55, -20.0), (x, -6.0), (x * 1.05, 23.0)], 1.8, velvet.shadow, 0.9)
            g.line([(x * 0.55 + 0.8, -20.0), (x + 1.4, -6.0), (x * 1.05 + 1.4, 23.0)], 0.8, velvet.light, 0.8)
        for r, al in ((15.0, 0.16), (11.0, 0.22), (7.0, 0.30)):     # light of the lamp on the velvet
            g.shade_region(g.mask(polys=[E(0, -17.0, r, r * 0.8)]), f['lamp'], al * (0.4 + f['glow']))
        g.commit()
        # shoulders, waistcoat, bow tie
        g = cv.group(occlude=0.3)
        g.fill(g.mask(polys=[catmull([(-17.6, 24.5), (-15.6, 16.0), (-8.0, 12.0), (8.0, 12.0), (15.6, 16.0), (17.6, 24.5)], True, 5)]), Mat((40, 132, 138), (22, 80, 108), (110, 206, 196)), shade=1.3, hi=0.6)
        for x in (-11.5, 11.5):
            g.line([(x * 0.6, 12.0), (x * 0.86, 18.0), (x * 0.8, 24.0)], 1.0, (240, 196, 90), 1.0)
        for x in (-12.6, -10.6, 10.6, 12.6):
            g.dot(x, 16.8, 0.6, (240, 196, 90))
        g.commit()
        j = f['jaw']
        g = cv.group(occlude=0.25)                                  # jaw: a hinged plate that drops
        g.fill(g.mask(polys=[catmull([(-6.4, 6.0), (6.4, 6.0), (6.0, 10.6 + j), (3.0, 12.6 + j), (-3.0, 12.6 + j), (-6.0, 10.6 + j)], True, 4)]), leather, shade=0.9, hi=0.4)
        g.line([(-4.8, 7.0), (-4.6, 11.4 + j)], 1.0, dark, 1.0)     # the two slots of a talking puppet
        g.line([(4.8, 7.0), (4.6, 11.4 + j)], 1.0, dark, 1.0)
        if j > 0.8:
            g.paint_flat(g.mask(polys=[catmull([(-4.2, 6.0), (4.2, 6.0), (3.8, 8.0 + j), (0, 9.0 + j), (-3.8, 8.0 + j)], True, 4)]), (74, 20, 44))
            if j > 2.5:
                g.paint_flat(g.mask(polys=[E(0, 8.2 + j, 2.7, 1.3)]), (214, 82, 96))
        for x in (-5.4, 5.4):
            g.dot(x, 11.0 + j * 0.9, 0.5, brass.base)
        g.commit()
        g = cv.group(occlude=0.35)                                  # head
        head = catmull([(-12.6, 1.0), (-11.8, -6.4), (-6.4, -11.6), (6.4, -11.6), (11.8, -6.4), (12.6, 1.0), (9.6, 7.6), (0, 9.4), (-9.6, 7.6)], True, 6)
        g.fill(g.mask(polys=[head]), leather, shade=1.8, hi=0.8)
        for x in (-1, 1):                                           # seams, stitched
            sm = catmull([(x * 6.8, -11.0), (x * 9.4, -4.0), (x * 9.0, 3.4), (x * 11.0, 5.0)], False, 6)
            g.line(sm, 0.9, leather.shadow, 1.0)
            for p in sm[::3]:
                g.line([(p[0] - 0.65, p[1] - 0.2), (p[0] + 0.65, p[1] + 0.2)], 0.7, (255, 214, 150), 1.0)
            g.dot(x * 11.0, -2.0, 0.65, brass.base)
            g.dot(x * 10.9, 2.0, 0.65, brass.base)
        g.commit()
        # eyes: painted balls behind leather lids
        ex, ey, es = f['eye']
        for sd, cx in ((-1, -4.7), (1, 4.7)):
            g = cv.group()
            ball = E(cx, -3.6, 3.15, 3.35)
            bm = g.mask(polys=[ball])
            g.fill(bm, Mat((252, 246, 230), (206, 184, 190), (255, 255, 250)), shade=0.6, hi=0.0)
            px, py = cx + ex * 1.5, -3.6 + ey * 1.7
            g.paint_flat(g.mask(polys=[E(px, py, 1.75 * es, 1.85 * es)]) * bm, (118, 62, 176))
            for a in range(8):
                t = a * math.pi / 4
                g.line([(px + 0.8 * es * math.cos(t), py + 0.8 * es * math.sin(t)), (px + 1.6 * es * math.cos(t), py + 1.6 * es * math.sin(t))], 0.6, (190, 140, 236), 1.0)
            g.paint_flat(g.mask(polys=[E(px, py, 0.9 * es, 0.95 * es)]) * bm, (28, 16, 40))
            g.paint_flat(g.mask(polys=[E(px + 0.6 * es, py - 0.7 * es, 0.48, 0.48)]) * bm, (255, 255, 255))
            y = -7.1 + 7.0 * f['lid']
            tl = f['tilt'] * 1.5
            lid = g.mask(polys=[[(cx - 5, -12), (cx + 5, -12), (cx + 4, y + tl * (1 if sd > 0 else -1)), (cx - 4, y + tl * (-1 if sd > 0 else 1))]]) * bm
            g.fill(lid, leather.darker(0.06), shade=0.0, hi=0.0)
            g.line([(cx - 4, y + tl * (-1 if sd > 0 else 1)), (cx + 4, y + tl * (1 if sd > 0 else -1))], 1.3, dark, 1.0)
            if f.get('low'):
                yl = -0.3 - 6.6 * f['low'] * 0.62
                lo = g.mask(polys=[catmull([(cx - 4, yl + 1.4), (cx, yl - 0.4), (cx + 4, yl + 1.4), (cx + 4, 2), (cx - 4, 2)], True, 4)]) * bm
                g.fill(lo, leather, shade=0.0, hi=0.0)
                g.line([(cx - 3.2, yl + 0.9), (cx, yl - 0.4), (cx + 3.2, yl + 0.9)], 1.1, dark, 1.0)
            g.commit()
            g = cv.group()                                          # brows: brass plates on a pivot
            by = -9.0 - (1.1 if e in ('surprised', 'happy') else 0.0)
            tt = f['tilt'] * 1.5 * sd
            g.fill(g.mask(polys=[ribbon([(cx - 2.9, by - tt + 0.5), (cx, by - 0.4), (cx + 2.9, by + tt + 0.5)], [0.55, 0.85, 0.55])]), brass, shade=0.4, hi=0.3)
            g.commit()
        # monocle: in the eye, or hanging from its chain
        g = cv.group()
        mc = (4.7, -3.6) if not f.get('off') else (12.4, 9.6)
        ring = g.mask(polys=[E(mc[0], mc[1], 4.3, 4.4)]) * (1 - g.mask(polys=[E(mc[0], mc[1], 3.4, 3.5)]))
        g.fill(ring, brass, shade=0.4, hi=0.3)
        g.commit()
        g = cv.group(inner_line=False)
        g.paint_flat(g.mask(polys=[[(mc[0] - 2.6, mc[1] + 0.4), (mc[0] + 0.6, mc[1] - 3.0), (mc[0] + 1.6, mc[1] - 2.7), (mc[0] - 2.0, mc[1] + 1.4)]]), (255, 255, 255), 0.5)
        ch = catmull([(mc[0] + 3.9, mc[1] + 1.6), (12.6, 4.0), (14.6, 11.0), (12.0, 17.0)], False, 8) if not f.get('off') else catmull([(mc[0] + 2.0, mc[1] + 4.0), (15.6, 15.6), (12.0, 17.0)], False, 8)
        g.line(ch, 1.7, brass.ink, 1.0, clip_to_group=False)
        for p in ch[::2]:
            g.dot(p[0], p[1], 0.42, brass.light)
        g.commit()
        # tusks, then the two fat whisker pads over them
        for sd, mt in ((-1, Mat((255, 244, 214), (206, 178, 160), (255, 255, 246))), (1, Mat((255, 200, 60), (186, 112, 32), (255, 246, 176)))):
            g = cv.group(occlude=0.25)
            g.fill(g.mask(polys=[catmull([(sd * 2.0, 5.0), (sd * 5.2, 5.0), (sd * 5.3, 11.0), (sd * 4.0, 17.4), (sd * 2.8, 14.0), (sd * 2.1, 9.6)], True, 5)]), mt, shade=0.8, hi=0.5)
            g.line([(sd * 4.6, 8.2), (sd * 4.2, 12.6)], 0.9, mt.light, 1.0)
            if sd > 0:
                g.line([(2.3, 9.4), (5.3, 9.0)], 1.0, mt.shadow, 1.0)
            g.commit()
        for sd in (-1, 1):
            g = cv.group(occlude=0.3)
            g.fill(g.mask(polys=[E(sd * 3.9, 4.0, 4.7, 3.9, sd * 12)]), pad, shade=1.1, hi=0.6)
            for x, y in ((2.6, 3.6), (4.6, 2.6), (4.4, 5.0), (6.4, 4.2)):
                g.dot(sd * x, y, 0.42, (150, 84, 70))
            g.commit()
            g = cv.group(inner_line=False)
            for k, (dy, l) in enumerate(((-1.6, 7.6), (0.4, 8.4), (2.2, 7.2))):
                w = catmull([(sd * 5.4, 3.6 + dy * 0.5), (sd * (5.4 + l * 0.6), 3.0 + dy * 1.2), (sd * (5.4 + l), 4.0 + dy * 1.9)], False, 6)
                g.line(w, 1.8, (92, 50, 40), 1.0, clip_to_group=False)
                g.line(w, 0.9, brass.light, 1.0, clip_to_group=False)
            g.commit()
        g = cv.group()
        g.fill(g.mask(polys=[catmull([(-2.7, -0.4), (0, -1.2), (2.7, -0.4), (1.5, 1.7), (0, 2.3), (-1.5, 1.7)], True, 5)]), Mat((72, 38, 58), (40, 18, 40), (150, 96, 116)), shade=0.6, hi=0.5)
        g.commit()
        # turban with a glass jewel and a bent feather
        g = cv.group()
        g.fill(g.mask(polys=[catmull([(1.4, -14.6), (4.2, -20.4), (9.8, -20.6), (10.4, -17.6), (6.4, -17.4), (3.2, -13.4)], True, 5)]), Mat((255, 246, 224), (222, 178, 176), (255, 255, 250)), shade=0.6, hi=0.0)
        g.line([(2.4, -14.4), (5.4, -18.8), (9.6, -19.4)], 0.8, (200, 150, 150), 1.0)
        g.commit()
        g = cv.group(occlude=0.35)
        tb = Mat((72, 86, 214), (44, 42, 150), (144, 168, 255))
        g.fill(g.mask(polys=[catmull([(-12.2, -7.6), (-12.4, -11.6), (-7.6, -16.6), (0, -18.0), (7.6, -16.6), (12.4, -11.6), (12.2, -7.6), (6.0, -10.2), (0, -11.0), (-6.0, -10.2)], True, 5)]), tb, shade=1.2, hi=0.6)
        for a, c, d in (((-11.6, -9.0), (-5.6, -13.0), (1.0, -17.4)), ((-9.6, -8.8), (-4.0, -11.4), (5.6, -16.8)), ((11.4, -9.4), (6.0, -12.4), (1.6, -13.2)), ((9.0, -9.0), (4.4, -11.0), (0.6, -11.6))):
            g.line(catmull([a, c, d], False, 6), 1.0, tb.shadow, 1.0)
        for x in (-9.0, -5.2, 6.8, 10.2):
            g.dot(x, -12.6 + abs(x) * 0.16, 0.42, (255, 226, 130), clip_to_group=True)
        g.commit()
        g = cv.group()
        g.fill(g.mask(polys=[E(0, -13.0, 2.3, 2.6)]), brass, shade=0.4, hi=0.3)
        g.fill(g.mask(polys=[E(0, -13.0, 1.5, 1.8)]), Mat((236, 60, 92), (160, 24, 80), (255, 170, 180)), shade=0.4, hi=0.3)
        g.dot(-0.5, -13.7, 0.45, (255, 240, 240))
        g.commit()
        # lamp on its bracket
        g = cv.group(inner_line=False)
        if f['glow'] > 0.5:
            for a in range(9):
                t = math.pi * (0.04 + a * 0.92 / 8)
                r0, r1 = 4.0, 5.6 + 1.6 * f['glow']
                g.line([(-r0 * math.cos(t) - 11.6, -17.4 + r0 * math.sin(t)), (-r1 * math.cos(t) - 11.6, -17.4 + r1 * math.sin(t))], 1.4, f['lamp'], 0.95, clip_to_group=False)
        g.commit()
        g = cv.group()
        lm = Mat(f['lamp'], lerp_c(f['lamp'], (90, 40, 90), 0.4), (255, 255, 240))
        g.fill(g.mask(polys=[E(-11.6, -16.8, 2.9, 3.1)]), lm, shade=0.7, hi=0.0)
        g.dot(-12.4, -17.6, 0.8, (255, 255, 246), 0.95)
        g.fill(g.mask(polys=[[(-13.8, -20.8), (-9.4, -20.8), (-9.8, -18.7), (-13.4, -18.7)]]), brass, shade=0.4, hi=0.3)
        g.commit()
        # name plate
        g = cv.group(occlude=0.3)
        g.fill(g.mask(polys=[[(-10.6, 18.4), (10.6, 18.4), (11.2, 23.4), (-11.2, 23.4)]]), brass, shade=0.6, hi=0.4)
        for k, ch_ in enumerate('HAROLD'):
            for st in LETTERS[ch_]:
                g.line([(-8.5 + k * 3.0 + x * 2.0, 19.6 + y * 1.35) for x, y in st], 1.5, (92, 34, 60), 1.0)
        g.commit()
        # the glass: one long reflection, low enough to leave the eyes alone
        g = cv.group(inner_line=False)
        gl = g.mask(polys=[[(-19.4, 4.0), (-14.6, -3.0), (-14.6, 1.2), (-19.4, 8.4)], [(-19.4, 11.0), (-13.8, 3.0), (-13.8, 4.8), (-19.4, 13.0)], [(17.0, -8.0), (19.4, -11.4), (19.4, -3.0), (17.0, 0.4)]])
        g.paint_flat(gl, (255, 255, 255), 0.30)
        cv.col = cv.col * (1 - g.img_a[..., None]) + g.img_col
        cv.finish(outline_tx=2.5, rim_tx=1.5)
        img = cv.downsample()
        strip.alpha_composite(img if img.size == (192, 192) else img.resize((192, 192), Image.LANCZOS), (i * 192, 0))
    return strip


# ============================================================================= tables

wear.COATS.update(lamplight=coat_lamplight, homeknit=coat_homeknit, tails=coat_tails)
wear.WEAR.update(knit_sleeves=knit_sleeves, swing_skirt=swing_skirt, band_sleeves=band_sleeves, hair_clip=hair_clip, back_view=back_view, flower_dress=flower_dress, loose_bun=loose_bun,
                 slippers=slippers, waistcoat=waistcoat, long_fingers=long_fingers, pencil_moustache=pencil_moustache, piano_stool=piano_stool, kitchen_chair=kitchen_chair)
wear.ANIMS.update(tess=tess_anims, tess_fair=tess_anims, odette=odette_anims, walter=walter_anims)
wear.PORTRAIT['harold'] = harold
wear.ORDER += ['climb', 'back', 'bat', 'bat_tap', 'bat_walk', 'water', 'knit', 'look_down', 'peek', 'play', 'page']
