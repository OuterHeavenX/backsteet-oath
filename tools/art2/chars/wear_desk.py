"""Clothes, hats, umbrellas and poses of the Front Desk (specs_desk.py): burgundy, brass buttons, gold braid, white gloves, polished shoes.

Built like wear_strands.py and with its tools (QuickGroup, uv, limb, tint, band). Every hat is a function of a transform T, so the same
hat sits on the head and lies in the hand (cap_off).
Extra pose keys: weapon_behind (the thing the game puts into his hand is drawn behind the figure);
furled / furled_f (angle of the shut umbrella in the near / far hand; True = the angle 'wang' of the pose, where the game
shows a weapon), canopy (1 = the umbrella is open before him), hat_off (the hat is in the near hand; hat_ang turns it), bare_n / bare_f (that
hand has taken its glove off), pull (a glove half off the far hand), desk_gift ('card', 'gloves'), plate (0..1: how full the spoon hand is),
napkin (one is tucked into the collar), club (the golf club under the far arm)."""
import math

import numpy as np

import poses
import wear
import wear_strands as ws
from draw import GOLD, METAL
from poses import P, S
from raster import Mat, catmull, ellipse_pts, hexc, lerp_c, rot, seg_quad
from rig import add, lerp, mul, norm, perp, sub
from wear_strands import QuickGroup, after, arm_of, arm_side, at, band, bow_of, hp, insert, leg_of, leg_parts, limb, overlay, seqs, stripes, tint, uv, xy
from wear_town import hull

BURG, WINE, CREAM, BRASS, GLOVE, NIGHT, POLISH, SILVER, GREEN = ('#a81e46', '#7c1539', '#fbf0d4', '#f3bd3f', '#fdfaf4', '#2c2846', '#2b2438', '#dfe3ee',
                                                                '#2f9a68')
burg, wine, cream, brass, white, night = (hexc(c) for c in (BURG, WINE, CREAM, BRASS, GLOVE, NIGHT))
GOLDM = Mat(brass, hexc('#b8741f'), hexc('#ffe79a'))
WHITEM = Mat(white, hexc('#c3bcd8'), (255, 255, 255))
BLACKM = Mat(hexc('#37304c'), hexc('#1c1829'), hexc('#8b83aa'))
BURGM, WINEM, CREAMM = Mat(burg), Mat(wine), Mat(cream)


# ============================================================================= small things

def button(g, p, r=0.55):
    g.dot(p[0], p[1], r, GOLDM.shadow)
    g.dot(p[0] - r * 0.12, p[1] - r * 0.14, r * 0.74, GOLDM.base)
    g.dot(p[0] - r * 0.32, p[1] - r * 0.38, r * 0.30, GOLDM.light)


def braid(g, pts, w=1.6):
    """Gold braid: a dark edge, the gold, a glint."""
    g.line(pts, w + 0.9, GOLDM.shadow)
    g.line(pts, w, GOLDM.base)


def dye(arr, m, src, dst):
    """Cloth of material src becomes dst, light and shadow stay where they are (tint() can only darken a strong red)."""
    lum = arr.mean(axis=2)
    lo, hi = sum(src.shadow) / 765.0, sum(src.base) / 765.0
    t = np.clip((lum - lo) / max(hi - lo, 1e-3), 0, 1)[..., None]
    col = (np.array(dst.shadow, np.float32) * (1 - t) + np.array(dst.base, np.float32) * t) / 255.0
    z = np.asarray(m) > 0.5
    arr[z] = col[z]


def curve(f, u0, v0, v1, sag=0.5, n=7):
    """A line round the body at depth u0 below the neck, from v0 to v1, hanging a little."""
    return [at(f, u0 + sag * math.sin(math.pi * i / (n - 1.0)), v0 + (v1 - v0) * i / (n - 1.0)) for i in range(n)]


def panel(f, drop, flare, v_back=1.0, v_front=1.0, waist_up=3.6, reach=0.9):
    """The skirt of a coat or an apron: hull of the waist and both thighs, so it follows every kick. -> (polygon, hem points)"""
    s, b, lw = f.s, f.b, f.b['limb']
    dx, dy = f.drag('hem', 1.0)
    down = (0.0, 1.0) if abs(s.lean) < 68 else mul(s.up, -1)
    side = perp(down)
    side = side if side[0] > 0 else mul(side, -1)
    w = add(s.hip, mul(s.up, waist_up))
    pts = [add(w, mul(s.fwd, (-b['waist'] - 0.6) * v_back)), add(w, mul(s.fwd, (b['waist'] + b['belly'] * 0.8 + 0.6) * v_front)),
           add(s.hip, mul(s.pfwd, (-b['hip'] - 1.2) * v_back)), add(s.hip, mul(s.pfwd, (b['hip'] + b['belly'] * 0.4 + 1.0) * v_front))]
    rk, hems = (2.85 - 0.75 * reach) * lw + 0.7, []
    for hj, kn in ((s.hj_n, s.knee_n), (s.hj_f, s.knee_f)):
        q = lerp(hj, kn, reach)
        pts += ellipse_pts(q[0], q[1], rk, rk, 0, 10)
        for sg, vv in ((-1, v_back), (1, v_front)):
            h = add(q, add(mul(down, drop), mul(side, sg * (rk + flare) * vv)))
            h = add(h, (dx * (0.9 if sg < 0 else 0.4), min(dy, 1.0) * 0.3))
            hems.append((h[0], min(h[1], -0.5)))
    H = hull(pts + hems)
    key = set((round(x, 4), round(y, 4)) for x, y in hems)
    k0 = next((i for i in range(len(H)) if H[i] not in key), 0)
    H = H[k0:] + H[:k0]
    return H, [p for p in H if p in key]


def skirt_folds(f, g, hem, mat, n=4, gold=True):
    s = f.s
    if len(hem) < 2:
        return
    w = add(s.hip, mul(s.up, 3.0))
    a, c = hem[0], hem[-1]
    for k in range(1, n + 1):
        e = lerp(a, c, k / (n + 1.0))
        t = lerp(w, e, 0.30)
        g.line([t, lerp(t, e, 0.6), e], 1.0, mat.shadow, 0.95)
        if k % 2:
            g.line([add(lerp(t, e, 0.35), (0.65, 0)), add(e, (0.75, 0))], 0.8, mat.light, 0.8)
    if gold:
        braid(g, [lerp(p, w, 1.1 / max(6.0, math.dist(p, w))) for p in hem], 1.0)


def hat_T(f, cx, cy, k, ang):
    a = math.radians(ang)
    return lambda x, y: f.H(add((cx, cy), rot((x * k, y * k), a)))


# ============================================================================= hats: T maps hat units (1 = head radius, y = 0 the lower edge)

def _arc(x0, y0, x1, y1, sag, n=9):
    return [(x0 + (x1 - x0) * i / (n - 1.0), y0 + (y1 - y0) * i / (n - 1.0) + sag * math.sin(math.pi * i / (n - 1.0))) for i in range(n)]


def hat_doorman(f, T, k, mat, inside=False):
    """Peaked cap: a wide burgundy crown, gold braid round the band, a brass badge, a peak like a mirror."""
    tt = lambda pts: [T(x, y) for x, y in pts]
    g = f.cv.group()
    crown = catmull([(-0.99, -0.30), (-1.30, -0.62), (-1.16, -0.80), (-0.30, -0.98), (0.62, -1.16), (1.22, -0.98), (1.30, -0.74), (1.02, -0.30)], True, 5)
    g.fill(g.mask(polys=[tt(crown)]), mat, shade=0.17 * k, hi=0.10 * k)
    g.line(tt(_arc(-1.24, -0.64, 1.27, -0.80, 0.13)), 1.0, mat.shadow)
    g.line(tt(_arc(-1.20, -0.70, 1.23, -0.88, 0.10)), 0.8, GOLDM.base)
    for x in (-0.55, 0.05, 0.75):
        g.line(tt([(x, -0.34), (x * 1.14 + 0.02, -0.56)]), 0.8, mat.shadow, 0.9)
    g.commit()
    g = f.cv.group()
    rim = _arc(-1.0, 0.02, 1.0, -0.06, 0.11) + _arc(1.04, -0.36, -1.0, -0.30, 0.11)
    g.fill(g.mask(polys=[tt(rim)]), WINEM, shade=0.08 * k, hi=0.0)
    braid(g, tt(_arc(-1.0, -0.24, 1.03, -0.30, 0.11)), 1.3)
    braid(g, tt(_arc(-1.0, -0.04, 1.0, -0.11, 0.11)), 1.3)
    g.commit()
    g = f.cv.group(line_tx=0.7)                                         # the badge, a small sun with a bell
    c = (0.62, -0.42)
    star = [(c[0] + (0.31 if i % 2 else 0.22) * math.cos(i * math.pi / 8), c[1] - 0.06 + (0.36 if i % 2 else 0.26) * math.sin(i * math.pi / 8)) for i in range(16)]
    g.fill(g.mask(polys=[tt(star)]), GOLDM, shade=0.06 * k, hi=0.06 * k)
    g.paint_flat(g.mask(polys=[tt(ellipse_pts(c[0], c[1] - 0.06, 0.13, 0.15, 0, 14))]), GOLDM.light)
    g.line(tt(ellipse_pts(c[0], c[1] - 0.06, 0.13, 0.15, 0, 14)), 0.7, GOLDM.shadow, closed=True)
    g.commit()
    g = f.cv.group()
    peak = catmull([(0.02, 0.06), (0.60, -0.02), (1.02, -0.10), (1.50, 0.10), (1.60, 0.24), (1.34, 0.26), (0.80, 0.20), (0.36, 0.20)], True, 5)
    g.fill(g.mask(polys=[tt(peak)]), BLACKM, shade=0.07 * k, hi=0.0)
    g.line(tt([(0.66, 0.07), (1.02, 0.02), (1.32, 0.10)]), 1.5, BLACKM.light, 0.95)
    g.line(tt(catmull([(0.38, 0.17), (0.80, 0.16), (1.30, 0.21), (1.54, 0.21)], False, 4)), 0.9, GOLDM.base)
    g.commit()


def hat_pillbox(f, T, k, mat):
    """A box of pills: burgundy, braid above and below, a brass button in the middle of the lid."""
    tt = lambda pts: [T(x, y) for x, y in pts]
    g = f.cv.group()
    side = _arc(-0.66, 0.0, 0.66, 0.0, 0.13) + _arc(0.70, -0.52, -0.70, -0.52, 0.0)
    g.fill(g.mask(polys=[tt(side)]), mat, shade=0.16 * k, hi=0.10 * k)
    lid = ellipse_pts(0.0, -0.52, 0.70, 0.15, 0, 30)
    g.fill(g.mask(polys=[tt(lid)]), Mat(mat.light, mat.base, mat.light), shade=0.05 * k, hi=0.0)
    braid(g, tt(_arc(-0.70, -0.50, 0.70, -0.50, 0.15)), 1.3)
    braid(g, tt(_arc(-0.66, -0.06, 0.66, -0.06, 0.13)), 1.5)
    for x in np.linspace(-0.5, 0.5, 5):                                 # a zigzag of thin cord between the two
        yy = 0.13 * math.cos(x * 2.2)
        g.line(tt([(x - 0.10, -0.40 + yy), (x, -0.20 + yy), (x + 0.10, -0.40 + yy)]), 0.7, GOLDM.base)
    button(g, T(0.0, -0.55), 0.10 * k)
    g.commit()


def hat_bowler(f, T, k, mat):
    tt = lambda pts: [T(x, y) for x, y in pts]
    g = f.cv.group()
    dome = catmull([(-0.92, 0.02), (-0.95, -0.42), (-0.62, -0.88), (0.02, -1.02), (0.66, -0.88), (0.96, -0.42), (0.92, 0.0)], True, 6)
    g.fill(g.mask(polys=[tt(dome)]), mat, shade=0.26 * k, hi=0.0)
    g.line(tt(catmull([(-0.66, -0.50), (-0.42, -0.74), (-0.08, -0.84)], False, 4)), 2.2, mat.light, 0.9)
    g.fill(g.mask(polys=[tt(_arc(-0.94, -0.02, 0.94, -0.06, 0.12) + _arc(0.96, -0.32, -0.95, -0.28, 0.12))]) * (g.img_a > 0.5), BURGM, shade=0.08 * k, hi=0.0)
    g.line(tt(_arc(-0.95, -0.27, 0.96, -0.31, 0.12)), 0.8, WINEM.shadow)
    g.fill(g.mask(polys=[tt([(-0.60, -0.26), (-0.36, -0.20), (-0.36, 0.06), (-0.60, 0.02)])]), Mat(wine), shade=0.04 * k, hi=0.03 * k)
    g.commit()
    g = f.cv.group()
    brim = catmull([(-1.36, -0.20), (-1.10, 0.02), (-0.30, 0.13), (0.50, 0.12), (1.14, -0.02), (1.42, -0.26), (1.46, -0.10), (1.20, 0.12), (0.50, 0.25),
                    (-0.40, 0.25), (-1.16, 0.13), (-1.42, -0.06)], True, 4)
    g.fill(g.mask(polys=[tt(brim)]), mat, shade=0.06 * k, hi=0.05 * k)
    g.commit()


def hat_kepi(f, T, k, mat):
    """The porter's round cap: small, stiff, a short peak, PORTER cannot be read on the brass plate, but one knows."""
    tt = lambda pts: [T(x, y) for x, y in pts]
    g = f.cv.group()
    body = _arc(-0.74, 0.02, 0.76, -0.03, 0.12) + _arc(0.70, -0.62, -0.70, -0.56, 0.0)
    g.fill(g.mask(polys=[tt(body)]), mat, shade=0.16 * k, hi=0.10 * k)
    g.fill(g.mask(polys=[tt(ellipse_pts(0.0, -0.59, 0.70, 0.13, -0.04, 28))]), Mat(mat.light, mat.base, mat.light), shade=0.05 * k, hi=0.0)
    g.line(tt(_arc(-0.71, -0.55, 0.71, -0.60, 0.13)), 1.0, mat.shadow)
    braid(g, tt(_arc(-0.74, -0.07, 0.76, -0.12, 0.12)), 1.5)
    g.fill(g.mask(polys=[tt([(0.24, -0.36), (0.68, -0.40), (0.70, -0.16), (0.26, -0.10)])]), GOLDM, shade=0.05 * k, hi=0.04 * k)
    for x in (0.34, 0.44, 0.54):
        g.line(tt([(x, -0.30), (x, -0.18)]), 0.7, GOLDM.shadow)
    g.commit()
    g = f.cv.group()
    peak = catmull([(0.02, 0.10), (0.50, 0.04), (0.86, -0.06), (1.22, 0.10), (1.26, 0.20), (0.90, 0.24), (0.40, 0.22)], True, 5)
    g.fill(g.mask(polys=[tt(peak)]), BLACKM, shade=0.06 * k, hi=0.0)
    g.line(tt([(0.56, 0.12), (0.84, 0.08), (1.04, 0.12)]), 1.3, BLACKM.light, 0.95)
    g.commit()


def hat_flat(f, T, k, mat):
    """The caddy's flat cap in a burgundy window check, a button on top."""
    tt = lambda pts: [T(x, y) for x, y in pts]
    g = f.cv.group()
    peak = catmull([(0.30, 0.02), (1.02, -0.18), (1.48, 0.02), (1.50, 0.16), (1.00, 0.16), (0.40, 0.18)], True, 5)
    g.fill(g.mask(polys=[tt(peak)]), Mat(wine), shade=0.05 * k, hi=0.05 * k)
    g.commit()
    g = f.cv.group()
    top = catmull([(-1.06, 0.12), (-1.24, -0.22), (-0.92, -0.62), (-0.20, -0.80), (0.60, -0.66), (1.20, -0.26), (1.40, 0.00), (0.90, 0.02), (0.20, 0.10), (-0.60, 0.20)],
                  True, 6)
    m = g.fill(g.mask(polys=[tt(top)]), mat, shade=0.20 * k, hi=0.10 * k)
    for i in range(6):
        x = -0.95 + i * 0.42
        g.line(tt(catmull([(x - 0.10, 0.20), (x + 0.06, -0.30), (x + 0.34, -0.80)], False, 3)), 0.9, cream, 0.75)
    for y in (-0.52, -0.26, 0.0):
        g.line(tt(catmull([(-1.30, y + 0.16), (0.0, y - 0.04), (1.45, y + 0.12)], False, 4)), 0.9, cream, 0.75)
    g.line(tt(catmull([(-1.02, 0.12), (-0.30, 0.10), (0.60, -0.04), (1.36, 0.0)], False, 4)), 0.9, mat.shadow)
    g.dot(*T(-0.10, -0.78), 0.10 * k, mat.shadow)
    g.commit()


HATS = {'d_doorman': (hat_doorman, 0.0, -0.44, 1.0, -7.0), 'd_pillbox': (hat_pillbox, 0.26, -0.86, 1.0, 17.0), 'd_bowler': (hat_bowler, 0.0, -0.46, 1.0, -6.0),
        'd_kepi': (hat_kepi, 0.14, -0.72, 0.92, 4.0), 'd_kepi_low': (hat_kepi, 0.02, -0.40, 1.32, -5.0), 'd_flat': (hat_flat, -0.02, -0.48, 1.0, -6.0)}


def _hat(name):
    fn, cx, cy, k, ang = HATS[name]

    def h(f, mat):
        if f.s.pose.get('hat_off'):
            return
        if name == 'd_pillbox':                                         # the strap goes on first: under the hat, round the cheek
            g = overlay(f)
            pts = catmull([(-0.30, -0.66), (-0.30, -0.10), (-0.12, 0.52), (0.22, 0.98), (0.52, 1.08)], False, 6)
            g.line(f.HP(pts), 1.9, hexc('#4a1530'))
            g.line(f.HP(pts), 0.8, GOLDM.base)
            g.commit()
        fn(f, hat_T(f, cx, cy, k, ang), f.R * k, mat)
    return h


wear.HATS.update({n: _hat(n) for n in HATS})


def hat_in_hand(f):
    kind, col = f.L.spec['hat']
    fn, _, _, k, _ = HATS[kind]
    s = f.s
    kk = f.R * k * 0.86
    a = math.radians(s.pose.get('hat_ang', 0.0))
    c = add(s.fist_n, mul(norm(sub(s.fist_n, s.wr_n)), 0.8))
    o = {'d_doorman': (0.62, 0.02), 'd_bowler': (0.62, 0.02), 'd_flat': (0.55, 0.05)}.get(kind, (0.40, 0.0))
    fn(f, lambda x, y: add(c, rot(((x + o[0]) * kk, (y - o[1]) * kk), a)), kk, Mat(hexc(col)))


# ============================================================================= umbrella

def furled(f, hand, ang):
    """Shut and rolled, exactly where the game shows its umbrella: 25 units of it before the hand, the hook behind."""
    a = math.radians(ang)
    d, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    T = lambda x, y: add(hand, add(mul(d, x), mul(n, y)))
    wood = Mat(hexc('#c9763c'), hexc('#83413a'), hexc('#f0b070'))
    g = f.cv.group()
    g.fill(g.mask(polys=[seg_quad(T(-4.4, 0), T(24.4, 0), 0.55, 0.30)]), BLACKM, shade=0.2, hi=0.15)
    hook = catmull([T(2.0, 0), T(-3.0, 0), T(-5.4, 0.7), T(-6.0, 2.3), T(-4.9, 3.5), T(-3.6, 3.1)], False, 5)
    g.line(hook, 3.6, wood.ink, clip_to_group=False)
    g.line(hook, 2.3, wood.base, clip_to_group=False)
    g.line(hook[:12], 0.8, wood.light, clip_to_group=False)
    g.commit()
    g = f.cv.group()
    roll = catmull([T(3.6, -0.9), T(6.0, -1.9), T(9.0, -2.0), T(21.6, -0.7), T(22.4, 0), T(21.6, 0.7), T(9.0, 2.0), T(6.0, 1.9), T(3.6, 0.9)], True, 4)
    m = g.fill(g.mask(polys=[roll]), BURGM, shade=0.7, hi=0.4)
    for x in (6.4, 10.4, 14.4, 18.2):                                   # the cream panels wind round it
        q = [T(x, -2.6), T(x + 1.5, -2.6), T(x + 3.7, 2.6), T(x + 2.2, 2.6)]
        g.paint_flat(g.mask(polys=[q]) * m, cream)
    g.line([T(7.4, -2.4), T(8.0, 0), T(7.4, 2.4)], 1.1, GOLDM.base)
    g.commit()


def open_umbrella(f, front=True, pole=True):
    """The shield: eight panels, burgundy and cream, seen a little from the front. pole: the stick and the hook in his hands."""
    s = f.s
    ang = math.radians(s.pose['wang'])
    d, n = (math.cos(ang), math.sin(ang)), (-math.sin(ang), math.cos(ang))
    k = f.b['arm'] / 14.0
    C = add(s.fist_n, mul(d, 9.4 * k))                                  # the middle of the rim
    if pole:
        g = f.cv.group()
        wood = Mat(hexc('#c9763c'), hexc('#83413a'), hexc('#f0b070'))
        T = lambda x, y: add(s.fist_n, add(mul(d, x), mul(n, y)))
        g.fill(g.mask(polys=[seg_quad(T(-3.0, 0), T(12.0, 0), 0.5, 0.45)]), METAL, shade=0.25, hi=0.15)
        hook = catmull([T(0.5, 0), T(-3.0, 0), T(-5.4, 0.7), T(-6.0, 2.3), T(-4.9, 3.5), T(-3.6, 3.1)], False, 5)
        g.line(hook, 3.6, wood.ink, clip_to_group=False)
        g.line(hook, 2.3, wood.base, clip_to_group=False)
        g.commit()
    if not front:
        return
    R0, H0, th = 20.5, 10.5, math.radians(24.0)

    def pt(ph, t):
        rho, x = R0 * math.sin(t * math.pi / 2), H0 * math.cos(t * math.pi / 2)
        a_, z = x * math.cos(th) - rho * math.cos(ph) * math.sin(th), rho * math.sin(ph)
        return add(C, add(mul(d, a_), mul(n, z)))
    ribs = [math.pi * (i / 4.0 + 0.125) for i in range(9)]
    g = f.cv.group()
    order = sorted(range(8), key=lambda i: math.cos((ribs[i] + ribs[i + 1]) / 2))
    for i in order:
        a0, a1 = ribs[i], ribs[i + 1]
        edge = [pt(a0 + (a1 - a0) * j / 8.0, 1.0 - 0.085 * math.sin(math.pi * j / 8.0)) for j in range(9)]
        poly = [pt(a0, t) for t in np.linspace(0, 1, 9)] + edge + [pt(a1, t) for t in np.linspace(1, 0, 9)]
        mat = BURGM if i % 2 == 0 else CREAMM
        mid = (a0 + a1) / 2
        lit = math.sin(mid) < -0.1
        m = Mat(mat.base if lit or abs(math.sin(mid)) < 0.5 else lerp_c(mat.base, mat.shadow, 0.45), mat.shadow, mat.light)
        k_ = g.fill(g.mask(polys=[poly]), m, shade=0.8, hi=0.6 if lit else 0.0)
        g.line(edge, 1.2, WINEM.base if i % 2 else GOLDM.base)
        g.line([pt(a0, t) for t in np.linspace(0.05, 1, 9)], 1.0, WINEM.ink)
        g.line([pt(a1, t) for t in np.linspace(0.05, 1, 9)], 1.0, WINEM.ink)
        g.line([pt(mid, t) for t in np.linspace(0.45, 0.85, 5)], 0.8, mat.shadow, 0.8)
    g.commit()
    g = f.cv.group()
    tip = pt(0, 0)
    g.fill(g.mask(polys=[seg_quad(add(tip, mul(d, -0.8)), add(tip, mul(d, 3.4)), 0.9, 0.35)]), GOLDM, shade=0.3, hi=0.2)
    g.commit()


# ============================================================================= what is in the hands; bare hands; faces

def _gift(f):
    s, kind = f.s, f.s.pose['desk_gift']
    if kind == 'card':                                                  # a silver salver with a folded card
        c = add(s.fist_n, (1.6, -1.9))
        g = f.cv.group()
        g.fill(g.mask(polys=[ellipse_pts(c[0], c[1], 5.6, 1.5, -0.04, 30)]), Mat(hexc(SILVER), hexc('#8f97b8'), (255, 255, 255)), shade=0.5, hi=0.35)
        g.line(ellipse_pts(c[0], c[1] - 0.15, 4.4, 0.95, -0.04, 24), 0.8, hexc('#8f97b8'), closed=True)
        g.commit()
        g = f.cv.group()
        card = [add(c, p) for p in ((-2.2, -0.4), (-1.5, -4.0), (2.3, -4.3), (2.2, -0.6))]
        g.fill(g.mask(polys=[card]), WHITEM, shade=0.4, hi=0.2)
        for y in (-3.1, -2.2):
            g.line([add(c, (-1.0, y)), add(c, (1.6, y - 0.2))], 0.7, burg)
        g.line([add(c, (-0.9, -1.3)), add(c, (0.6, -1.4))], 0.7, burg)
        g.commit()
        return
    for k, (o, a) in enumerate((((-0.8, -0.5), 1.28), ((0.9, -0.8), 1.05))):       # his gloves, hanging over the open hand
        g = f.cv.group()
        c = add(s.fist_n, o)
        T = lambda x, y: add(c, rot((x + 1.7, y), a))
        palm = [T(-2.4, -1.2), T(1.4, -1.25), T(1.6, 1.2), T(-2.4, 1.15)]
        polys = [catmull(palm, True, 3)] + [seg_quad(T(1.2, v), T(4.2 - abs(v) * 0.5, v * 1.35), 0.42, 0.36) for v in (-0.9, -0.3, 0.3, 0.9)]
        polys.append(seg_quad(T(0.0, 1.0), T(1.9, 2.3), 0.42, 0.34))
        g.fill(g.mask(polys=polys, circles=[(*T(4.2 - abs(v) * 0.5, v * 1.35), 0.37) for v in (-0.9, -0.3, 0.3, 0.9)]), WHITEM, shade=0.35, hi=0.2)
        for v in (-0.5, 0.0, 0.5):
            g.line([T(-1.2, v), T(0.8, v)], 0.6, WHITEM.shadow)
        g.commit()


def _pull(f):
    """A glove on its way off the far hand: the fingers are long and empty, the near hand holds their tips."""
    s = f.s
    a, c = s.fist_f, s.fist_n
    L = math.dist(a, c)
    d = norm(sub(c, a))
    n = perp(d)
    k = f.s.pose['pull']
    g = f.cv.group()
    root = lerp(a, c, 0.10 + 0.25 * k)
    polys = [seg_quad(root, lerp(a, c, 0.55), 1.7, 1.45)]
    polys += [seg_quad(add(lerp(a, c, 0.5), mul(n, v)), add(c, mul(n, v * 0.45)), 0.45, 0.35) for v in (-1.1, -0.4, 0.4, 1.1)]
    g.fill(g.mask(polys=polys), WHITEM, shade=0.35, hi=0.25)
    for v in (-0.6, 0.6):
        g.line([add(lerp(a, c, 0.45), mul(n, v)), add(lerp(a, c, 0.9), mul(n, v * 0.5))], 0.7, WHITEM.shadow)
    g.commit()


def _plate(f):
    s = f.s
    c = add(s.fist_f, (1.4, -1.7))
    g = f.cv.group()
    g.fill(g.mask(polys=[ellipse_pts(c[0], c[1], 5.2, 1.6, 0, 30), [add(c, p) for p in ((-3.6, 0.6), (3.6, 0.6), (1.8, 2.4), (-1.8, 2.4))]]), WHITEM, shade=0.5, hi=0.35)
    g.line(ellipse_pts(c[0], c[1], 4.6, 1.25, 0, 24), 0.9, burg, closed=True)
    g.paint_flat(g.mask(polys=[ellipse_pts(c[0], c[1], 3.7, 0.95, 0, 24)]), hexc('#e9a24a'))
    g.line([add(c, (-2.4, -0.3)), add(c, (0.2, -0.5))], 0.8, hexc('#ffd98a'))
    g.dot(*add(c, (1.4, 0.1)), 0.4, hexc('#5fae5a'))
    g.dot(*add(c, (-0.6, 0.25)), 0.35, hexc('#e8604a'))
    g.commit()
    if s.pose['plate'] < 0.5:                                           # steam: two short curls
        g = f.cv.group(inner_line=False)
        for x, y in ((-1.6, 0.0), (1.4, -0.9)):
            g.line(catmull([add(c, (x, y - 2.0)), add(c, (x + 0.8, y - 3.4)), add(c, (x - 0.3, y - 4.8)), add(c, (x + 0.5, y - 6.2))], False, 4), 1.5, (238, 236, 248), 0.9,
                   clip_to_group=False)
        g.commit()


def _spoon(f):
    s = f.s
    a = math.radians(s.pose.get('spoon', 20.0))
    d = (math.cos(a), math.sin(a))
    g = f.cv.group()
    m = Mat(hexc(SILVER), hexc('#8089ac'), (255, 255, 255))
    e = add(s.fist_n, mul(d, 5.0))
    g.fill(g.mask(polys=[seg_quad(add(s.fist_n, mul(d, -2.4)), e, 0.42, 0.38), ellipse_pts(e[0] + d[0] * 0.9, e[1] + d[1] * 0.9, 1.5, 0.85, a, 16)]), m, shade=0.25, hi=0.2)
    if s.pose['plate'] > 0.4:
        g.paint_flat(g.mask(polys=[ellipse_pts(e[0] + d[0] * 0.9, e[1] + d[1] * 0.9 - 0.2, 1.05, 0.5, a, 14)]), hexc('#e9a24a'))
    g.commit()


def _napkin(f):
    """Tucked into the collar: a white triangle over buttons and braid."""
    b = f.b
    g = f.cv.group()
    c = b['chest']
    pts = [at(f, 0.2, 0.0), at(f, 0.0, c * 0.6), at(f, 2.0, c * 1.22), at(f, 6.2, c * 1.42), at(f, 11.4, c * 0.95), at(f, 7.0, c * 0.02), at(f, 3.2, -c * 0.28)]
    g.fill(g.mask(polys=[catmull(pts, True, 3)]), WHITEM, shade=0.8, hi=0.4)
    for v in (0.35, 0.62, 0.9):
        g.line([at(f, 1.0, c * (0.25 + v * 0.4)), at(f, 6.4, c * v * 1.05)], 0.8, WHITEM.shadow)
    g.commit()


def _club(f):
    """The golf club under his arm: the head behind him, the grip in the far hand."""
    s = f.s
    a, c = s.fist_f, add(at(f, 5.0, -f.b['back']), (-12.0, 6.0))
    d = norm(sub(c, a))
    n = perp(d)
    g = f.cv.group()
    g.fill(g.mask(polys=[seg_quad(add(a, mul(d, -2.5)), c, 0.5, 0.36)]), METAL, shade=0.2, hi=0.15)
    g.fill(g.mask(polys=[seg_quad(add(a, mul(d, -2.5)), add(a, mul(d, 5.0)), 0.75, 0.62)]), Mat(wine), shade=0.3, hi=0.2)
    head = [add(c, add(mul(d, x), mul(n, y))) for x, y in ((-0.6, -0.6), (1.4, -0.6), (2.3, 1.4), (2.0, 4.2), (0.4, 3.8), (-0.4, 1.2))]
    g.fill(g.mask(polys=[catmull(head, True, 3)]), Mat(hexc(SILVER), hexc('#8089ac'), (255, 255, 255)), shade=0.4, hi=0.25)
    g.commit()


def desk(f, steps):
    """Of everybody: quick drawing, polished shoes, and whatever the pose puts into the hands. First in the list of 'wear'."""
    f.cv.group = lambda **kw: QuickGroup(f.cv, **kw)
    p, L, s = f.s.pose, f.L, f.s
    if f.portrait:                                                      # the shoulder steps back, so collar, buttons and keys can be seen
        for n in ('sh_n', 'elb_n', 'wr_n', 'fist_n'):
            setattr(s, n, add(getattr(s, n), mul(s.fwd, (-4.9 if L.spec['id'] == 'tuck' else -2.7) * f.b['w'])))
    for sd in 'nf':
        if p.get('bare_' + sd):
            steps = [(n, _bare(f, fn) if n == 'arm_' + sd else fn) for n, fn in steps]
    if p.get('hat_off') and L.spec.get('hat'):
        steps = insert(steps, 'arm_n', 'hat_in_hand', lambda: hat_in_hand(f), before=True)
    for key, sd in (('furled', 'n'), ('furled_f', 'f')):
        if p.get(key) is not None and p.get(key) is not False:
            ang = p['wang'] if p[key] is True else p[key]
            hand = s.fist_n if sd == 'n' else s.fist_f
            steps = insert(steps, 'arm_' + sd, 'furled_' + sd, lambda h=hand, a=ang: furled(f, h, a), before=True)
    if p.get('canopy'):
        steps = insert(steps, 'arm_n', 'pole', lambda: open_umbrella(f, front=False), before=True) + [('canopy', lambda: open_umbrella(f, pole=False))]
    if p.get('napkin'):
        steps = insert(steps, 'extras', 'napkin', lambda: _napkin(f))
    if p.get('plate') is not None:
        steps = insert(insert(steps, 'arm_f', 'plate', lambda: _plate(f), before=True), 'arm_n', 'spoon', lambda: _spoon(f), before=True)
    if p.get('pull') is not None:
        steps = insert(steps, 'arm_n', 'pull', lambda: _pull(f), before=True)
    if p.get('desk_gift'):
        steps = insert(steps, 'arm_n', 'desk_gift', lambda: _gift(f), before=p['desk_gift'] == 'card') if p['desk_gift'] != 'gloves' else \
            insert(steps, 'arm_n', 'desk_gift', lambda: _gift(f))
    if p.get('gift'):
        steps = insert(steps, 'arm_n', 'gift', lambda: ws._gift(f), before=True)          # the ticket of the Strands
    if p.get('club'):
        steps = insert(steps, 'arm_f', 'club', lambda: _club(f), before=True)

    def shine(name, cov):
        side = leg_parts(f, name)[0]
        an, toe = (s.ank_n, s.toe_n) if side == 'n' else (s.ank_f, s.toe_f)
        fs, a = f.b['foot'], math.radians(toe)
        T = lambda x, y: add(an, rot((x * fs, y * fs), a))
        g = overlay(f)
        g.line(catmull([T(1.3, 0.0), T(2.5, 0.35), T(3.5, 0.8)], False, 3), 1.2, (188, 182, 222) if side == 'n' else (128, 120, 160), 0.95)
        g.dot(*T(3.75, 0.85), 0.24, (255, 255, 255) if side == 'n' else (188, 182, 222))
        g.commit()
    if L.spec.get('shoes') == POLISH:
        steps = after(steps, ('leg_f', 'lower'), shine)(f)
    return steps


def _bare(f, fn):
    def go():
        keep, f.L.glove = f.L.glove, None
        fn()
        f.L.glove = keep
    return go


# ============================================================================= trousers and sleeves

def stripe(col, w=0.62):
    """A stripe down the outside of the trousers."""
    c = hexc(col)

    def wfn(f, steps):
        def ex(name, cov):
            side = leg_parts(f, name)[0]
            hj, kn, an, r0, r1, r2 = leg_of(f, side)
            t, l_, m = limb(f, [hj, kn, an], [r0, r1, r2])
            zone = cov & m & (np.abs(l_ + 0.15) < w * f.b['limb'] ** 0.5) & (t < math.dist(hj, kn) + math.dist(kn, an) - 0.5) & (t > -1.5)
            ink = f.cv.col.mean(axis=2) < 0.10
            f.cv.col[zone & ~ink] = np.array(f._far(Mat(c), side == 'f').base, np.float32) / 255.0
        return after(steps, ('leg_f', 'lower'), ex)(f)
    return wfn


def cuffs(f, steps):
    """Two rings of gold braid and a brass button above each white glove."""
    def ex(name, cov):
        far = arm_side(name) == 'f'
        sh, el, wr, r0, r1, r2 = arm_of(f, arm_side(name))
        band(f, lerp(el, wr, 0.52), lerp(el, wr, 0.90), r2 + 1.15, r2 + 1.0, f._far(WINEM, far), shade=0.5, hi=0.3)
        g = overlay(f)
        n = perp(norm(sub(wr, el)))
        gold = f._far(GOLDM, far)
        for t, w in ((0.58, 1.5), (0.82, 1.5)):
            c = lerp(el, wr, t)
            q = [add(c, mul(n, r2 + 1.1)), add(c, mul(n, -r2 - 1.1))]
            g.line(q, w + 0.8, gold.shadow)
            g.line(q, w, gold.base)
        c = lerp(el, wr, 0.70)
        for k in (-0.5, 0.55):
            button(g, add(c, mul(n, k * r2)), 0.42)
        g.commit()
    return after(steps, ('arm_n', 'arm_f'), ex)(f)


def epaulettes(f, steps):
    """Gold on the shoulders, with a fringe."""
    def ex(name, cov):
        far = arm_side(name) == 'f'
        sh, el, wr, r0, r1, r2 = arm_of(f, arm_side(name))
        gold = f._far(GOLDM, far)
        a = norm(sub(el, sh))
        out = norm(add(mul(f.s.up, 1.0), mul(a, -0.35)))
        c = add(sh, mul(out, r0 * 0.72))
        side = perp(out)
        T = lambda x, y: add(c, add(mul(side, x), mul(out, y)))
        g = f.cv.group(line_tx=0.8)
        k = f.b['limb'] ** 0.5
        g.fill(g.mask(polys=[catmull([T(-3.0 * k, -2.3), T(-3.1 * k, -0.2), T(-1.9 * k, 1.2), T(0, 1.6), T(1.9 * k, 1.2), T(3.1 * k, -0.2), T(3.0 * k, -2.3), T(0, -1.7)], True, 4)]),
               gold, shade=0.4, hi=0.35)
        g.line([T(-3.0 * k, -0.3), T(0, 0.35), T(3.0 * k, -0.3)], 0.9, gold.shadow)
        for x in (-2.3, -1.4, -0.5, 0.5, 1.4, 2.3):
            g.line([T(x * k, 0.0), T(x * 1.03 * k, -2.4)], 0.8, gold.shadow)
        g.commit()
    return after(steps, ('arm_n', 'arm_f'), ex)(f)


def sleeve_garters(f, steps):
    def ex(name, cov):
        sh, el, wr, r0, r1, r2 = arm_of(f, arm_side(name))
        band(f, lerp(sh, el, 0.60), lerp(sh, el, 0.80), r0 + 0.5, r0 * 0.94 + 0.5, f._far(BURGM, arm_side(name) == 'f'), lines=1, hi=0.3)
    return after(steps, ('arm_n', 'arm_f'), ex)(f)


def plus_fours(f, steps):
    """Wide knee breeches in cream check, gathered under the knee; long socks with diamonds."""
    pm = f.L.pants

    def ex(name, cov):
        side = leg_parts(f, name)[0]
        far = side == 'f'
        hj, kn, an, r0, r1, r2 = leg_of(f, side)
        ua = math.dist(hj, kn)
        t, l_, m = limb(f, [hj, kn, an], [r0, r1, r2])
        z = cov & m & (t > ua + 0.8) & (t < ua + math.dist(kn, an) - 0.2)
        tint(f.cv.col, z, pm.base, burg)
        du, dv = np.abs(((t - ua) / 3.6) % 1.0 - 0.5), np.abs((l_ / 3.2 + 0.5) % 1.0 - 0.5)
        ink = f.cv.col.mean(axis=2) < 0.16
        f.cv.col[z & ~ink & (du + dv < 0.30)] = np.array(f._far(CREAMM, far).base, np.float32) / 255.0
        g = f.cv.group()
        low = lerp(kn, an, 0.36)
        mat = f._far(pm, far)
        k = f.b['limb']
        body = [seg_quad(hj, kn, r0 + 0.2, r1 + 1.35 * k), seg_quad(kn, low, r1 + 1.35 * k, r2 + 0.75 * k)]
        sag = add(kn, (0.0, 1.0)) if abs(f.s.lean) < 48 else kn
        g.fill(g.mask(polys=body, circles=[(hj[0], hj[1], r0 + 0.2), (sag[0], sag[1], r1 + 1.45 * k)]), mat, shade=1.0, hi=0.4)
        t, l_, _ = limb(f, [hj, kn, low], [r0, r0, r0])
        c1 = f._far(Mat(hexc('#d98f8f')), far).base
        chk = (stripes(t, 3.0, 0.16) | stripes(l_, 3.0, 0.16, 0.42)) & (g.img_a > 0.5)
        tint(g.img_col, chk, mat.base, c1)
        d, n = norm(sub(an, kn)), perp(norm(sub(an, kn)))
        for v in (-0.6, 0.0, 0.6):
            g.line([add(low, mul(n, v * r2)), add(add(low, mul(d, -2.0)), mul(n, v * r1 * 1.3))], 0.9, mat.shadow)
        g.commit()
        band(f, lerp(kn, an, 0.33), lerp(kn, an, 0.45), r2 + 0.85, r2 + 0.75, f._far(WINEM, far), shade=0.4, hi=0.2)
    return after(steps, ('leg_f', 'lower'), ex)(f)


# ============================================================================= coats

def collar(f, g, mat, gold=True, high=1.0, keys=False):
    """A stand-up collar round the neck."""
    s, w = f.s, f.b['w']
    q = lambda v, u: add(add(s.neck_base, mul(s.fwd, v * w)), mul(s.up, u))
    pts = [q(-2.1, -0.5), q(-1.9, 1.5 * high), q(0.2, 1.3 * high), q(2.0, 0.9 * high), q(2.5, -0.8), q(0.4, -1.5)]
    m = g.fill(g.mask(polys=[catmull(pts, True, 3)]), mat, shade=0.45, hi=0.25)
    if gold:
        braid(g, [q(-1.85, 1.15 * high), q(0.2, 0.95 * high), q(1.95, 0.55 * high)], 1.0)
    g.line([q(-2.1, -0.5), q(0.4, -1.5), q(2.5, -0.8)], 0.9, mat.shadow)


def greatcoat(f, J_, jm):
    """The doorman's coat: to the knee, two rows of brass buttons, a belt, braid on every edge."""
    s, b = f.s, f.b
    c = b['chest']
    g = f.cv.group(occlude=0.3)
    poly, hem = panel(f, 3.4, 1.3)
    body = g.mask(polys=[f.torso_points(expand=0.6)]) * g.mask(polys=[f.halfplane(add(s.hip, mul(s.up, 0.6)), s.up)])
    m = g.fill(np.maximum(body, g.mask(polys=[poly])), jm, shade=1.35, hi=0.5)
    skirt_folds(f, g, hem, jm, 4)
    # the overlap of the front, piped in gold, down to the hem
    x = c * 0.02
    low = lerp(hem[0], hem[-1], 0.62) if len(hem) > 1 else hp(f, -8.0, 0.0)
    if hem and hem[0][0] > hem[-1][0]:
        low = lerp(hem[0], hem[-1], 0.38)
    edge = [at(f, 0.9, c * 0.75), at(f, 2.6, x + 0.4), at(f, 5.0, x), hp(f, 3.0, x), low]
    g.line(edge, 1.0, jm.ink)
    g.line([add(p, mul(s.fwd, 0.45)) for p in edge[1:]], 0.9, GOLDM.base)
    ln = b['torso']
    for i in range(4):                                                  # two rows, wider at the chest
        u = 3.5 + i * (ln - 8.2) / 3.0
        for v in (x + 1.35, c * (0.90 - 0.07 * i)):
            button(g, at(f, u, v), 0.62)
    p = add(lerp(hp(f, 1.0, x), low, 0.24), mul(s.fwd, 1.2))
    button(g, p, 0.58)
    # belt with a square buckle
    q = [hp(f, 4.7, -9.0 * b['w']), hp(f, 4.4, 0.0), hp(f, 4.7, 9.0 * b['w']), hp(f, 3.0, 9.0 * b['w']), hp(f, 2.7, 0.0), hp(f, 3.0, -9.0 * b['w'])]
    g.fill(g.mask(polys=[q]) * m, WINEM, shade=0.5, hi=0.0)
    g.line(q[:3], 0.8, WINEM.ink)
    g.line(q[3:], 0.8, WINEM.ink)
    bk = hp(f, 3.7, c * 0.42)
    k = [add(bk, add(mul(s.fwd, x_), mul(s.up, y_))) for x_, y_ in ((-1.2, -1.15), (1.2, -1.15), (1.2, 1.15), (-1.2, 1.15))]
    g.fill(g.mask(polys=[k]), GOLDM, shade=0.25, hi=0.25)
    g.dot(bk[0], bk[1], 0.45, WINEM.base)
    # seam from the shoulder blade to the belt, a slanting pocket flap
    g.line([at(f, 2.4, -b['back'] * 0.5), at(f, 7.0, -b['back'] * 0.42), hp(f, 4.8, -b['waist'] * 0.45)], 0.8, jm.shadow, 0.9)
    pk = hp(f, 0.4, -1.3)
    g.line([add(pk, mul(s.fwd, -1.7)), add(pk, add(mul(s.fwd, 1.5), mul(s.up, -0.5)))], 1.6, WINEM.base)
    collar(f, g, WINEM, high=1.15)
    g.commit()


def spencer(f, J_, jm):
    """The valet's jacket: to the waist and no further, one row of buttons with cords across the chest."""
    s, b = f.s, f.b
    c, ln = b['chest'], b['torso']
    g = f.cv.group(occlude=0.3)
    up = 2.6
    m = g.mask(polys=[f.torso_points(expand=0.5)])
    u, v = uv(f)
    m = m * (u < ln - up + np.clip(np.abs(v - c * 0.45) * -0.55 + 1.6, 0, 1.6))     # a point in front
    g.fill(m, jm, shade=1.1, hi=0.45)
    x = c * 0.45
    hemline = [at(f, ln - up - 0.7 + max(0.0, 1.6 - abs(q - x) * 0.55), q) for q in np.linspace(-b['back'] - 1, c + 2, 14)]
    braid(g, hemline, 1.2)
    g.line([at(f, 0.6, x), at(f, ln, x)], 0.9, jm.ink)
    for i in range(6):
        uu = 1.9 + i * (ln - up - 2.3) / 5.0
        w = (0.56 - 0.045 * i) * c
        for sg in (-1, 1):
            g.line([at(f, uu, x), at(f, uu - 0.25, x + sg * w)], 0.9, GOLDM.base)
            if sg < 0:
                g.dot(*at(f, uu - 0.25, x - w), 0.3, GOLDM.base)
        button(g, at(f, uu, x), 0.55)
    g.line([at(f, 2.4, -b['back'] * 0.5), at(f, 7.0, -b['back'] * 0.42), at(f, ln - up, -b['waist'] * 0.5)], 0.8, jm.shadow, 0.9)
    collar(f, g, jm, high=1.25)
    g.commit()


def _shirt_front(f, g, m):
    pass


def long_waistcoat(f, J_, jm):
    """The umbrella man's: down to the thighs, piped in cream, a chain with a small umbrella on it; a cream cravat above."""
    s, b = f.s, f.b
    c, ln = b['chest'], b['torso']
    g = f.cv.group(occlude=0.3)
    poly, hem = panel(f, 0.6, 0.1, reach=0.42)
    u, v = uv(f)
    top = g.mask(polys=[f.torso_points(expand=0.45)]) * g.mask(polys=[f.halfplane(add(s.hip, mul(s.up, 0.6)), s.up)])
    m = np.maximum(top, g.mask(polys=[poly])) > 0.5
    x = c * 0.42
    m &= ((v < x - np.clip(5.2 - u, 0, 9) * 0.42) | (v > x + np.clip(5.2 - u, 0, 9) * 0.55) | (u > 5.2)) & ~((u < 4.8) & (v < -b['back'] * 0.80)) & (u > 0.0)
    g.fill(m * 1.0, jm, shade=1.15, hi=0.45)
    dye(g.img_col, m & stripes(v - x, 2.5, 0.20, 0.1), jm, Mat(hexc('#d2446a')))          # a woven stripe in its own colour
    g.paint_flat((m & (v < -b['back'] * 0.42) & (u < ln)) * 1.0, WINEM.base, 0.75)
    if len(hem) > 1:
        w = hp(f, 3.0, 0.0)
        g.line([lerp(p, w, 0.6 / max(4.0, math.dist(p, w))) for p in hem], 1.1, cream)
    low = lerp(hem[0], hem[-1], 0.64) if len(hem) > 1 and hem[0][0] < hem[-1][0] else (lerp(hem[0], hem[-1], 0.36) if len(hem) > 1 else hp(f, -5, x))
    g.line([at(f, 1.0, x - 1.9), at(f, 5.2, x + 0.1), hp(f, 2.0, x), low], 1.0, cream)
    g.line([at(f, 1.0, x + 2.4), at(f, 5.2, x + 0.4)], 1.0, cream)
    for i in range(5):
        button(g, at(f, 6.4 + i * (ln - 6.6) / 4.0, x - 1.0), 0.55)
    chain = catmull([at(f, 9.4, x - 1.0), at(f, 11.2, x - 2.6), at(f, 9.8, x - 4.2)], False, 5)
    g.line(chain, 1.7, GOLDM.shadow)
    g.line(chain, 1.0, GOLDM.light)
    g.line([at(f, 9.7, x - 4.9), at(f, 9.8, x - 2.9)], 1.3, jm.ink)
    pk = hp(f, 1.0, -1.0)
    g.line([add(pk, mul(s.fwd, -1.5)), add(pk, add(mul(s.fwd, 1.6), mul(s.up, -0.4)))], 1.4, WINEM.ink)
    g.commit()
    cravat(f)


def cravat(f, col=CREAM):
    b = f.b
    c = b['chest']
    g = f.cv.group(line_tx=0.8)
    M = Mat(hexc(col))
    pts = [at(f, -0.6, -0.4), at(f, -0.5, c * 0.62), at(f, 1.6, c * 0.86), at(f, 4.3, c * 0.60), at(f, 5.0, c * 0.36), at(f, 3.6, c * 0.10), at(f, 1.4, 0.0)]
    g.fill(g.mask(polys=[catmull(pts, True, 3)]), M, shade=0.5, hi=0.25)
    g.line([at(f, 0.2, c * 0.16), at(f, 2.6, c * 0.36), at(f, 4.4, c * 0.44)], 0.8, M.shadow)
    g.line([at(f, 0.2, c * 0.52), at(f, 2.6, c * 0.54)], 0.8, M.shadow)
    button(g, at(f, 2.1, c * 0.44), 0.55)
    g.commit()


def striped_waistcoat(f, J_, jm):
    """Burgundy and cream stripes, dark back, points at the bottom, brass buttons, a luggage check on a chain."""
    s, b = f.s, f.b
    c, ln = b['chest'], b['torso']
    g = f.cv.group(occlude=0.3)
    u, v = uv(f)
    bel = b['belly']
    x = c * 0.42 + bel * 0.35
    m = g.mask(polys=[f.torso_points(expand=0.4)]) > 0.5
    vee = np.clip(5.6 - u, 0, 9)
    m &= (u < ln - 0.6 + np.clip(1.6 - np.abs(np.abs(v - x) - 1.5) * 0.9, 0, 1.6)) & (u > 0.1) & ~((v > x - vee * 0.55) & (v < x + vee * 0.8)) & \
        ~((u < 4.8) & (v < -b['back'] * 0.80))
    g.fill(m * 1.0, CREAMM, shade=1.1, hi=0.4)
    tint(g.img_col, m & stripes(v - x, 2.5, 0.52, 0.26), cream, burg)
    g.paint_flat((m & (v < -b['back'] * 0.40)) * 1.0, WINEM.base)
    g.line([at(f, 0.8, x - 2.6), at(f, 5.6, x), at(f, ln, x)], 1.0, jm.ink)
    g.line([at(f, 0.8, x + 3.4), at(f, 5.6, x)], 1.0, jm.ink)
    for i in range(4):
        button(g, at(f, 6.9 + i * (ln - 8.0) / 3.0, x - 0.95), 0.60)
    chain = catmull([at(f, 9.6, x - 1.0), at(f, 11.6, x - 3.0), at(f, 10.0, x - 5.0)], False, 5)
    g.line(chain, 1.8, GOLDM.shadow)
    g.line(chain, 1.1, GOLDM.light)
    t = at(f, 12.0, x - 3.0)
    g.dot(t[0], t[1], 1.0, GOLDM.shadow)
    g.dot(t[0] - 0.1, t[1] - 0.1, 0.75, GOLDM.base)
    g.line([at(f, 9.8, x - 6.0), at(f, 10.0, x - 3.9)], 1.3, jm.ink)
    g.commit()


def slipover(f, J_, jm):
    """Argyle: cream diamonds on burgundy with thin golden lines through them, ribbed edges."""
    s, b = f.s, f.b
    c, ln = b['chest'], b['torso']
    g = f.cv.group(occlude=0.3)
    u, v = uv(f)
    x = c * 0.42
    m = g.mask(polys=[f.torso_points(expand=0.5)]) > 0.5
    vee = np.clip(4.8 - u, 0, 9)
    m &= (u < ln + 0.3) & (u > 0.0) & ~((v > x - vee * 0.55) & (v < x + vee * 0.75)) & ~((u < 4.6) & (v < -b['back'] * 0.82))
    g.fill(m * 1.0, jm, shade=1.1, hi=0.0)
    pu, pv = 5.2, 3.9
    du, dv = np.abs(((u - 7.4) / pu + 0.5) % 1.0 - 0.5), np.abs(((v - x) / pv + 0.5) % 1.0 - 0.5)
    ink = m & (u < ln - 1.3)
    dye(g.img_col, ink & (du + dv < 0.44), jm, CREAMM)
    tint(g.img_col, ink & (np.abs(du + dv - 0.5) < 0.055) & (du + dv >= 0.44), burg, wine)
    g.paint_flat((ink & (np.abs(du - dv) < 0.045)) * 1.0, brass, 0.95)
    rib = m & (u >= ln - 1.4)
    g.paint_flat(rib * 1.0, WINEM.base)
    for q in np.linspace(-b['back'], c + 1, 12):
        g.line([at(f, ln - 1.3, q), at(f, ln + 0.4, q)], 0.6, WINEM.shadow)
    g.line([at(f, ln - 1.4, -b['back'] - 1), at(f, ln - 1.4, c + 2)], 0.8, WINEM.ink)
    for p in ([at(f, 0.2, x - 2.6), at(f, 4.8, x)], [at(f, 0.2, x + 3.4), at(f, 4.8, x)]):
        g.line(p, 2.0, WINEM.base)
    g.commit()


def dinner_jacket(f, J_, jm):
    """The waiter's: white, to the waist, shawl collar, over a pleated burgundy cummerbund."""
    s, b = f.s, f.b
    c, ln = b['chest'], b['torso']
    u, v = uv(f)
    x = c * 0.50
    g = f.cv.group()                                                    # cummerbund first
    q = g.mask(polys=[f.torso_points(expand=0.25)]) * ((u > ln - 5.6) & (u < ln - 0.4))
    g.fill(q, BURGM, shade=0.9, hi=0.35)
    for k in (4.4, 3.2, 2.0):
        g.line([at(f, ln - k, -b['back'] - 1), at(f, ln - k + 0.35, 0.0), at(f, ln - k, c + 2)], 0.8, BURGM.shadow)
    g.commit()
    g = f.cv.group(occlude=0.3)
    m = g.mask(polys=[f.torso_points(expand=0.55)]) > 0.5
    open_ = 0.6 + np.clip(u - 1.5, 0, 20) * 0.10
    m &= (u < ln - 2.4 + np.clip((v - x) * -0.10, -0.6, 0.8)) & (((v < x - open_)) | (v > x + open_ * 1.3)) & (u > -0.6)
    g.fill(m * 1.0, WHITEM, shade=1.15, hi=0.4)
    lap = [at(f, -0.5, 0.0), at(f, 1.0, x - 0.4), at(f, 6.4, x - 1.0), at(f, 7.4, x - 1.5), at(f, 4.0, -0.9), at(f, 1.4, -1.5)]
    g.fill(g.mask(polys=[catmull(lap, True, 3)]) * (g.img_a > 0.5), Mat(hexc('#efe8f6'), hexc('#b7aed0'), white), shade=0.35, hi=0.2)
    g.line(lap[1:5], 0.9, hexc('#8d83ad'))
    p = at(f, 5.0, -2.2)
    sq = [add(p, add(mul(s.fwd, x_), mul(s.up, y_))) for x_, y_ in ((-1.2, 0.0), (-0.6, 1.4), (0.1, 0.6), (0.7, 1.5), (1.2, 0.1))]
    g.paint_flat(g.mask(polys=[sq]), burg)
    g.line([add(p, mul(s.fwd, -1.4)), add(p, mul(s.fwd, 1.3))], 1.0, hexc('#8d83ad'))
    for k in (8.0, 9.8):
        button(g, at(f, k, x - 2.3), 0.5)
    g.line([at(f, 2.4, -b['back'] * 0.5), at(f, 7.0, -b['back'] * 0.40), at(f, ln - 2.6, -b['waist'] * 0.5)], 0.8, hexc('#b7aed0'))
    g.commit()


def crossed_keys(g, c, k, up, fwd):
    T = lambda x, y: add(c, add(mul(fwd, x * k), mul(up, y * k)))
    for sg in (-1, 1):
        g.line([T(-0.9 * sg, -1.0), T(0.62 * sg, 0.70)], 2.1, GOLDM.shadow)
    for sg in (-1, 1):
        g.line([T(-0.9 * sg, -1.0), T(0.62 * sg, 0.70)], 1.2, GOLDM.light)
        g.line([T(-0.9 * sg, -1.0), T(-0.40 * sg, -1.15)], 1.2, GOLDM.light)
        r = T(0.80 * sg, 0.92)
        g.dot(r[0], r[1], 0.42 * k, GOLDM.shadow)
        g.dot(r[0], r[1], 0.32 * k, GOLDM.light)
        g.dot(r[0], r[1], 0.13 * k, WINEM.base)


def concierge_tails(f, J_, jm):
    """Mr. Tuck's: a tailcoat with gold braid along every edge, a cream waistcoat, crossed keys on the lapel, two tails to the knee."""
    s, b = f.s, f.b
    c, ln = b['chest'], b['torso']
    u, v = uv(f)
    x = c * 0.48
    g = f.cv.group()                                                    # waistcoat
    q = g.mask(polys=[f.torso_points(expand=0.3)]) * ((u > 4.4) & (u < ln + 0.4 - np.abs(v - x) * 0.25) & (v > -1.0))
    q = np.maximum(q, g.mask(polys=[[at(f, 0.6, x - 2.2), at(f, 5.4, x), at(f, 7.0, x - 2.6)], [at(f, 0.6, x + 3.0), at(f, 5.4, x), at(f, 7.0, x + 3.4)]]))
    g.fill(q, CREAMM, shade=0.7, hi=0.35)
    for i in range(3):
        button(g, at(f, 6.6 + i * 2.2, x), 0.48)
    g.commit()
    # the tails hang from the small of the back
    dx, dy = f.drag('hem', 1.0)
    lying = abs(s.lean) > 74
    down = mul(s.up, -1) if lying else (0.0, 1.0)
    if s.pose['seat'] is not None:
        down = (-0.78, 0.36)
    side = perp(down)
    side = side if side[0] > 0 else mul(side, -1)
    kn = 12.4 * b['stand_hip'] / 17.9
    for far in (True, False):
        o = 1.5 if far else 0.0
        r0, r1 = hp(f, 4.0, -b['waist'] - 0.7), hp(f, 3.2, b['waist'] * (0.42 if not far else 0.2))
        e = add(add(s.hip, mul(s.pfwd, -b['hip'] * 0.62 + o)), mul(down, kn * (0.52 if s.pose['seat'] is not None else 1.0) - (0.7 if far else 0.0)))
        e = add(e, (dx * 0.9, min(dy, 1.5) * 0.3))
        a_, c_ = add(e, mul(side, -2.6)), add(e, mul(side, 1.6))
        pts = [r0, r1, add(hp(f, -0.6, b['hip'] * 0.12), (o, 0)), add(lerp(hp(f, -0.6, 0.0), e, 0.6), mul(side, 1.7)), c_, a_, add(add(s.hip, mul(s.pfwd, -b['hip'] - 0.9)), (0, 0.4))]
        pts = [(p[0], min(p[1], -0.4)) for p in pts]
        g = f.cv.group(occlude=0.0 if far else 0.25)
        mt = f._far(jm, far)
        g.fill(g.mask(polys=[pts]), mt, shade=0.9, hi=0.4)
        g.line([pts[2], pts[3], pts[4], pts[5]], 2.0, GOLDM.shadow)
        g.line([pts[2], pts[3], pts[4], pts[5]], 1.2, f._far(GOLDM, far).base)
        if not far:
            g.line([hp(f, 2.0, -b['waist'] * 0.4), lerp(pts[6], a_, 0.75)], 0.9, mt.shadow)
            button(g, hp(f, 2.4, -b['waist'] * 0.55), 0.5)
        g.commit()
    g = f.cv.group(occlude=0.3)
    m = g.mask(polys=[f.torso_points(expand=0.6)]) > 0.5
    cut = ln - 2.8 + np.clip((x - v) * 0.12, -0.4, 1.0)
    gap = np.where(u < 6.4, 2.3 - np.clip(u, 0, 6.4) * 0.16, 1.3 + (u - 6.4) * 0.22)
    m &= (u < cut) & (u > -0.4) & ((v < x - gap) | (v > x + gap * 1.25))
    g.fill(m * 1.0, jm, shade=1.2, hi=0.5)
    E = lambda uu: 2.3 - min(uu, 6.4) * 0.16 if uu < 6.4 else 1.3 + (uu - 6.4) * 0.22
    e0 = [at(f, uu, x - E(uu) - 0.35) for uu in np.linspace(0.2, ln - 2.8, 9)]
    braid(g, e0, 1.4)
    braid(g, [at(f, uu, x + E(uu) * 1.25 + 0.35) for uu in np.linspace(0.2, ln - 3.0, 9)], 1.2)
    braid(g, [at(f, ln - 2.9, q_) for q_ in np.linspace(-b['back'] - 1, x - E(ln - 3) - 0.3, 6)], 1.1)
    lap = [at(f, -0.6, -1.2), at(f, 0.2, x - 2.3), at(f, 6.6, x - 1.8), at(f, 5.0, -1.5), at(f, 3.8, -0.9), at(f, 2.6, -2.2)]
    g.fill(g.mask(polys=[lap]) * (g.img_a > 0.5), WINEM, shade=0.35, hi=0.2)
    g.line(lap[2:], 0.9, GOLDM.base)
    crossed_keys(g, at(f, 1.9, -0.55), 1.05 if not f.portrait else 1.25, s.up, s.fwd)
    for i in range(2):
        button(g, at(f, 8.2 + i * 2.0, x - E(8.0) - 2.2), 0.55)
    g.line([at(f, 3.4, -b['back'] * 0.5), at(f, 7.5, -b['back'] * 0.42), at(f, ln - 3.0, -b['waist'] * 0.45)], 0.8, jm.shadow, 0.9)
    g.commit()
    # wing collar and a black bow
    g = f.cv.group(line_tx=0.8)
    wq = lambda q_, y: add(add(s.neck_base, mul(s.fwd, q_)), mul(s.up, y))
    g.fill(g.mask(polys=[[wq(-1.6, 1.7), wq(2.2, 1.3), wq(2.7, -0.4), wq(1.4, -0.9), wq(-1.7, 0.2)]]), WHITEM, shade=0.4, hi=0.2)
    g.line([wq(0.6, 1.4), wq(1.3, 0.2), wq(2.4, 0.9)], 0.8, WHITEM.shadow)
    g.commit()
    bow_of(f, at(f, 0.7, x + 0.05), 1.75, BLACKM, ang=math.radians(s.lean * 0.9))


wear.COATS.update(d_greatcoat=greatcoat, d_spencer=spencer, d_longvest=long_waistcoat, d_stripes=striped_waistcoat, d_slipover=slipover, d_dinner=dinner_jacket,
                  d_tails=concierge_tails)


def baize(f, steps):
    """The young porter's green baize apron: bib, strings, a pocket with a brass-handled brush of luggage labels in it."""
    s, b = f.s, f.b
    c, ln = b['chest'], b['torso']

    def draw():
        M = f.L.apron
        g = f.cv.group(occlude=0.2)
        poly, hem = panel(f, 1.2, 0.3, v_back=0.12)
        u, v = uv(f)
        bib = [at(f, 2.4, -0.5), at(f, 2.3, c * 0.98), at(f, ln - 2.6, b['waist'] + b['belly'] + 0.7), at(f, ln - 2.6, -b['waist'] * 0.34)]
        X, _ = xy(f.cv)
        m = np.maximum(g.mask(polys=[poly]), g.mask(polys=[bib]))
        g.fill(m, M, shade=1.0, hi=0.45)
        skirt_folds(f, g, hem, M, 3, gold=False)
        if len(hem) > 1:
            w = hp(f, 3.0, 0.0)
            g.line([lerp(p, w, 1.0 / max(4.0, math.dist(p, w))) for p in hem], 0.8, M.light)
        g.line([at(f, 3.2, -0.3), at(f, 3.1, c)], 0.8, M.light)
        o = hp(f, 3.6, 0.0)
        g.line([add(o, mul(s.fwd, -b['waist'] * 0.6)), add(o, mul(s.fwd, b['waist'] + 1.0))], 1.6, M.shadow)
        pk = hp(f, -0.6, 1.2)
        q = [add(pk, add(mul(s.pfwd, x_), mul(s.pup, y_))) for x_, y_ in ((-1.9, 1.5), (1.9, 1.3), (1.7, -1.7), (-1.7, -1.6))]
        g.line(q + [q[0]], 0.9, M.shadow)
        g.commit()
        g = f.cv.group(line_tx=0.7)                                     # a label sticks out of the pocket
        lb = [add(pk, add(mul(s.pfwd, x_), mul(s.pup, y_))) for x_, y_ in ((-0.9, 1.4), (-0.6, 3.1), (1.0, 2.9), (0.8, 1.3))]
        g.fill(g.mask(polys=[lb]), CREAMM, shade=0.2, hi=0.1)
        g.line([lerp(lb[0], lb[1], 0.6), lerp(lb[3], lb[2], 0.6)], 0.8, burg)
        g.commit()
        g = overlay(f)
        for v0 in (-0.2, c * 0.85):
            g.line([at(f, 2.5, v0), at(f, -0.3, v0 * 0.35 + 0.2)], 1.5, M.ink)
            g.line([at(f, 2.5, v0), at(f, -0.3, v0 * 0.35 + 0.2)], 0.8, M.base)
        back = hp(f, 3.6, -b['waist'] * 0.5)
        g.line([back, hp(f, 3.8, -b['waist'] - 0.8)], 1.5, M.ink)
        g.commit()
    return insert(steps, 'outerwear', 'baize', draw)


def neck_bow(k, mat, u=1.0, v=0.50):
    def w(f, steps):
        def draw():
            g = f.cv.group(line_tx=0.8)
            s = f.s
            q = lambda q_, y: add(add(s.neck_base, mul(s.fwd, q_ * f.b['w'] ** 0.6)), mul(s.up, y))
            g.fill(g.mask(polys=[[q(-1.7, 1.2), q(2.0, 0.9), q(2.9, -1.0), q(1.5, -1.9), q(0.7, -0.6), q(-0.5, -2.1), q(-1.9, -0.6)]]), WHITEM, shade=0.4, hi=0.2)
            g.line([q(-1.7, 0.7), q(0.7, -0.1), q(2.1, 0.4)], 0.7, WHITEM.shadow)
            g.commit()
            bow_of(f, at(f, u * f.b['w'] ** 0.5, f.b['chest'] * v), k * f.b['w'] ** 0.5, mat, ang=math.radians(s.lean * 0.9))
        return insert(steps, 'extras', 'neck_bow', draw)
    return w


def napkin_arm(f, steps):
    """The waiter's napkin over his forearm, whatever that forearm does."""
    def ex(name, cov):
        s = f.s
        sh, el, wr, r0, r1, r2 = arm_of(f, 'f')
        a, c = lerp(el, wr, 0.30), lerp(el, wr, 0.88)
        d, up = norm(sub(wr, el)), None
        n = perp(d)
        n = n if n[1] < 0 else mul(n, -1)
        dx, dy = f.drag('hem', 0.8)
        fall = (dx * 0.8, 7.4 + min(dy, 1.0) * 0.4)
        a0, c0 = add(a, mul(n, r1 + 0.8)), add(c, mul(n, r2 + 1.0))
        out = [a0, c0, add(add(c, mul(d, 0.5)), mul(n, 0.4)), add(add(c, mul(d, 0.6)), fall), add(lerp(a, c, 0.5), (fall[0], fall[1] - 0.8)), add(a, (fall[0] - 0.3, fall[1] - 0.3)),
               add(a, mul(d, -0.8))]
        out = [(p[0], min(p[1], -0.4)) for p in out]
        g = f.cv.group()
        g.fill(g.mask(polys=[hull(out)]), WHITEM, shade=0.7, hi=0.4)
        lo = [lerp(add(a, fall), add(c, fall), t) for t in (-0.1, 0.5, 1.1)]
        g.line([add(p, (0, -1.3)) for p in lo], 1.0, burg)
        for t in (0.3, 0.7):
            p = lerp(a, c, t)
            g.line([add(p, (0, 0.8)), add(p, (fall[0], fall[1] - 1.8))], 0.8, WHITEM.shadow)
        g.commit()
    return after(steps, ('arm_f',), ex)(f)


# ============================================================================= faces

def walrus(f, steps):
    """The heavy porter's moustache: a broom."""
    def draw():
        hm = f.L.hair
        up = {'happy': -0.05, 'grin': -0.05, 'laugh': -0.06, 'surprised': -0.02}.get(f.s.pose['expr'], 0.0)
        g = f.cv.group(line_tx=0.8)
        pts = [(0.76, 0.52), (0.96, 0.54), (1.20, 0.66 + up), (1.24, 0.86 + up), (1.06, 0.88), (0.90, 0.80), (0.76, 0.76), (0.58, 0.82), (0.38, 0.94), (0.16, 0.94 + up),
               (0.20, 0.74 + up), (0.42, 0.56)]
        g.fill(g.mask(polys=[f.HP(catmull(pts, True, 4))]), hm, shade=0.45, hi=0.3)
        for x0, x1 in ((0.66, 0.36), (0.56, 0.24), (0.86, 1.06), (0.92, 1.18)):
            g.line(f.HP([(x0, 0.60), ((x0 + x1) / 2, 0.68), (x1, 0.84 + up)]), 0.7, hm.shadow, 0.9)
        g.commit()
    return insert(steps, 'head', 'walrus', draw)


def silver_parting(f, steps):
    """Mr. Tuck's hair: brushed flat, and a parting one could rule a ledger with. Long upper lip, a fine long nose, clean white sideburns."""
    L = f.L
    ws._shapes(f, [ws._e(-0.10, -0.26, 1.05, 0.86), ws._p([(-0.30, -0.96), (0.40, -1.12), (1.04, -0.80), (1.05, -0.44), (0.88, -0.30), (0.62, -0.48), (0.20, -0.52)], face=True),
                   ws._e(-0.60, 0.04, 0.38, 0.50)], hl=-0.44)

    def nose(g):
        pts = catmull([(0.86, 0.16), (0.99, 0.18), (1.17, 0.40), (1.21, 0.51), (1.10, 0.59), (0.88, 0.56)], True, 5)
        g.fill(g.mask(polys=[f.HP(pts)]), L.skin, shade=0.0, hi=0.0)
        g.line(f.HP([(0.96, 0.14), (1.09, 0.28), (1.19, 0.48), (1.12, 0.59), (0.97, 0.57)]), 0.95, L.skin.shadow)
        g.line(f.HP([(0.84, 0.50), (0.90, 0.58)]), 0.8, L.skin.shadow)
    f.nose = nose
    old = f.marks

    def marks(g):
        for pts in ([(0.10, 0.34), (0.30, 0.50), (0.46, 0.49)], [(0.40, 0.62), (0.34, 0.74), (0.38, 0.86)], [(0.10, 0.10), (0.00, 0.06)], [(0.10, 0.17), (0.00, 0.18)],
                    [(0.42, -0.34), (0.70, -0.37)]):
            g.line(f.HP(pts), 0.75, L.skin.shadow, 0.95)
        old(g)
    f.marks = marks

    def part():
        g = overlay(f)
        p = catmull([(0.42, -0.50), (0.34, -0.74), (0.10, -0.96), (-0.22, -1.08)], False, 5)
        g.line(f.HP(p), 2.0, L.hair.shadow)
        g.line(f.HP(p), 1.0, L.skin.base)
        for k in (0.0, 0.17, 0.34):                                     # the comb's tracks, near side down, far side forward
            g.line(f.HP(catmull([(0.26 - k * 1.2, -0.72 - k * 0.55), (-0.04 - k, -0.56 - k * 0.2), (-0.34 - k * 0.8, -0.22 + k * 0.1)], False, 4)), 0.7, L.hair.shadow, 0.85)
        for k in (0.0, 0.12, 0.24):
            g.line(f.HP(catmull([(0.42 - k * 0.8, -0.74 - k), (0.72, -0.80 - k * 0.8), (0.96, -0.62 - k * 0.6)], False, 4)), 0.7, L.hair.shadow, 0.85)
        g.commit()
    return insert(steps, 'head', 'parting', part)


def slick(f, steps):
    """The waiter's hair: black, flat, shining."""
    def draw():
        g = overlay(f)
        for k in (0.0, 0.16, 0.32):
            g.line(f.HP(catmull([(0.62 - k * 0.5, -0.80 - k * 0.7), (0.10 - k * 0.6, -0.94 - k * 0.25), (-0.50 - k * 0.5, -0.66 + k * 0.4), (-0.82, -0.20 + k)], False, 5)), 1.0 if k else 1.7,
                   lerp_c(f.L.hair.light, (190, 196, 236), 0.6), 0.9)
        g.commit()
    return insert(steps, 'head', 'slick', draw)


def thin_moustache(f, steps):
    def draw():
        g = overlay(f)
        hm = f.L.hair
        for pts in ([(0.38, 0.68), (0.52, 0.615), (0.68, 0.585)], [(0.76, 0.585), (0.86, 0.60), (0.94, 0.65)]):
            g.line(f.HP(catmull(pts, False, 4)), 1.5, hm.shadow)
        g.commit()
    return insert(steps, 'head', 'thin_moustache', draw)


def monocle(f, steps):
    def draw():
        g = f.cv.group(inner_line=False)
        g.line(f.H_ell(0.33, 0.16, 0.27, 0.32), 1.5, GOLDM.shadow, closed=True, clip_to_group=False)
        g.line(f.H_ell(0.33, 0.16, 0.27, 0.32), 0.9, GOLDM.light, closed=True, clip_to_group=False)
        g.line(f.HP(catmull([(0.10, 0.36), (-0.04, 0.70), (-0.02, 1.05), (0.10, 1.30)], False, 4)), 0.8, GOLDM.base, clip_to_group=False)
        g.line(f.HP([(0.20, 0.02), (0.30, -0.08)]), 1.1, (255, 255, 255), 0.95, clip_to_group=False)
        g.commit()
    return insert(steps, 'head', 'monocle', draw)


wear.WEAR.update(desk=desk, d_stripe=stripe(BURG), d_goldstripe=stripe(BRASS, 0.5), d_cuffs=cuffs, d_epaulettes=epaulettes, d_garters=sleeve_garters, d_plusfours=plus_fours,
                 d_baize=baize, d_blackbow=neck_bow(2.0, BLACKM), d_burgbow=neck_bow(2.2, BURGM), d_napkin=napkin_arm, d_walrus=walrus, d_parting=silver_parting,
                 d_slick=slick, d_monocle=monocle, d_thin=thin_moustache)


# ============================================================================= poses

FEET = dict(fn=(1.7, 0.0), ff=(-1.7, 0.0), toe_n=-6.0)
BACK = dict(hn_at=('hip', -1.28, 2.4), hand_n='relax', eb_n='back', hf_at=('hip', -1.05, 2.0), hand_f='relax', eb_f='back', wang=128.0)     # hands behind him
HEELS = dict(fn=(0.9, 0.0), ff=(-0.7, 0.0), toe_n=-4.0)


def staff(who, hat=True, brolly=False):
    """The manners of the whole house: stand, attention, bow, look_up, cap_off; whoever wins bows as well."""
    beh = dict(furled_f=128.0) if brolly else {}

    def fn(A):
        def st(k, **kw):
            return S(**dict(dict(FEET, hip=(-0.4, -17.95 - 0.2 * k), lean=1.0 - 0.6 * k, tilt=-4.0 + 0.5 * k, expr='composed', **dict(BACK, **beh)), **kw))
        A['stand'] = seqs([st(0.0), st(0.5), st(1.0), st(0.4, blink=True), st(0.6, tilt=2.0, look=(1.0, 0.6)), st(0.8, hip=(-0.4, -18.9), toe_n=14.0, toe_f=18.0, tilt=-7.0)],
                          seq=[0, 0, 1, 2, 2, 1, 0, 0, 1, 2, 2, 1, 3, 0, 1, 2, 5, 5, 0, 1, 2, 1, 4, 4, 4, 3, 1, 0])
        stiff = dict(HEELS, hip=(-0.4, -18.15), lean=0.5, tilt=-8.0, hn_at=('hip', 0.10, -2.6), hf_at=('hip', 0.45, -2.6), hand_n='relax', hand_f='relax', eb_n='back', eb_f='back',
                     fist_ang_n=86.0, fist_ang_f=86.0, expr='composed', look=(1.0, -0.15), wang=-98.0, weapon_behind=True)
        if brolly:
            stiff.update(furled=True, weapon_behind=False, hand_n='fist', hn_at=('abs', 6.4, -24.6), fist_ang_n=None, eb_n='back', wang=90.0)
        A['attention'] = seqs([S(**dict(stiff, expr='awe', hip=(-0.4, -18.3))), S(**stiff), S(**dict(stiff, hip=(-0.4, -18.05), lean=0.9))], seq=[0, 1, 1, 2, 2, 1], loop_from=1, fps=5)
        fold = dict(hand_n='relax', eb_n='down', hf_at=('hip', -1.05, 2.4), hand_f='relax', eb_f='back', wang=164.0, weapon_behind=True)
        if brolly:
            fold.update(furled_f=150.0)
        A['bow'] = dict(frames=[
            S(**dict(HEELS, hip=(0.0, -17.9), lean=1.0, tilt=0.0, hn_at=('chest', 9.0, 4.6), expr='smile', **fold)),
            S(**dict(HEELS, hip=(-0.9, -17.7), lean=22.0, tilt=5.0, hn_at=('chest', 9.4, 4.8), expr='composed', **fold)),
            S(**dict(HEELS, hip=(-2.3, -17.4), lean=48.0, tilt=8.0, hn_at=('chest', 9.6, 4.8), expr='bliss', **fold)),
            S(**dict(HEELS, hip=(-3.0, -17.2), lean=64.0, tilt=6.0, hn_at=('chest', 9.6, 4.8), expr='bliss', **fold))],
            fps=5, loop=False, vel=[(0, 0), (0.6, 0.3), (1.2, 0.8), (0.4, 0.5)], drag=0.7)
        A['victory'] = dict(A['bow'], fps=6)
        A['look_up'] = seqs([st(0.0, lean=-4.0, tilt=-21.0, look=(0.8, -1.0), expr='awe'), st(1.0, lean=-4.5, tilt=-22.5, look=(0.8, -1.0), expr='awe'),
                             st(0.6, lean=-3.6, tilt=-18.0, look=(0.3, -1.0), expr='smile')], seq=[0, 0, 0, 1, 1, 1, 0, 0, 2, 2, 2, 2, 1, 1], fps=4)
        rest = dict(HEELS, bounds=(-14.0, -62.0, 28.0, 1.0), hip=(-0.3, -18.0), hf_at=('hip', -1.05, 2.0), hand_f='relax', eb_f='back', wang=128.0, weapon_behind=True, **beh)
        if hat:
            A['cap_off'] = dict(frames=[
                S(**dict(rest, lean=0.0, tilt=0.0, hn_at=('head', 0.95, -0.42), hand_n='relax', eb_n='down', fist_ang_n=-115.0, expr='composed')),
                S(**dict(rest, lean=1.0, tilt=3.0, hn=(9.5, -40.0), hand_n='relax', eb_n='down', fist_ang_n=-30.0, hat_off=True, hat_ang=-24.0, expr='composed')),
                S(**dict(rest, lean=2.0, tilt=7.0, hn_at=('chest', 6.6, 3.4), hand_n='relax', eb_n='down', fist_ang_n=-14.0, hat_off=True, hat_ang=-8.0, expr='composed', look=(1.0, 0.5))),
                S(**dict(rest, lean=2.6, tilt=11.0, hn_at=('chest', 7.0, 3.2), hand_n='relax', eb_n='down', fist_ang_n=-14.0, hat_off=True, hat_ang=-6.0, expr='tired', look=(1.0, 0.7)))],
                fps=5, loop=False, vel=ws.STILL, drag=0.5)
        else:
            A['cap_off'] = dict(frames=[
                S(**dict(rest, lean=0.0, tilt=-2.0, hn=(7.0, -24.0), hand_n='open', eb_n='down', expr='composed')),
                S(**dict(rest, lean=1.0, tilt=2.0, hn_at=('chest', 5.0, 4.4), hand_n='open', eb_n='down', fist_ang_n=-120.0, expr='composed')),
                S(**dict(rest, lean=2.4, tilt=9.0, hn_at=('chest', 4.7, 3.6), hand_n='open', eb_n='down', fist_ang_n=-128.0, expr='tired', look=(1.0, 0.6)))],
                seq=[0, 1, 2, 2], fps=5, loop=False, vel=ws.STILL, drag=0.5)
        return A
    return fn


def doorman(A):
    A = staff('desk_brawler')(A)

    # hammer: 5 pictures at 14 a second, the blow lands with the third (9 ticks), all over after 21. The mallet is the one in his hand.
    def h(x, y, w, **kw):
        return P(**dict(dict(hip=(-0.2, -17.6), lean=3.0, tilt=-3.0, look=(1.0, -0.2), expr='busy', hn=(x, y), hand_n='fist', eb_n='down', wang=w, hf=(17.6, -34.4), hand_f='relax', eb_f='down',
                             fn=(4.2, 0.0), ff=(-4.4, 0.0), toe_f=10.0), **kw))
    A['hammer'] = dict(frames=[h(3.0, -40.0, -108.0, lean=-1.0, twist=0.5, near_arm_back=True), h(-1.6, -43.0, -142.0, lean=-5.0, twist=0.7, expr='effort', near_arm_back=True),
                               h(12.4, -36.6, -22.0, lean=8.0, twist=-0.5, hip=(0.8, -17.4), expr='effort', toe_f=22.0), h(11.0, -37.6, -44.0, lean=6.0, twist=-0.3),
                               h(7.6, -38.0, -84.0, lean=3.0)], contact=2, fps=14, loop=False, vel=[(-0.4, 0), (-0.4, 0), (1.6, 0.4), (0.2, 0), (0, 0)])

    def k(x, **kw):
        return S(**dict(dict(FEET, hip=(0.3, -17.8), lean=2.0, tilt=5.0, hn=(x, -35.6), hand_n='fist', eb_n='down', fist_ang_n=-24.0, hf_at=('hip', -1.05, 2.0), hand_f='relax',
                             eb_f='back', expr='composed', wang=128.0), **kw))
    A['knock'] = dict(frames=[k(12.0), k(15.4, lean=3.0), k(11.0, tilt=-1.0, expr='listen')], seq=[0, 1, 0, 1, 0, 2], fps=13, loop=False, contact=1, vel=ws.STILL, drag=0.4)

    def d(x, y, a, **kw):
        return S(**dict(dict(FEET, hip=(0.6, -17.7), lean=5.0, tilt=7.0, hn=(x, y), hand_n='relax', eb_n='down', fist_ang_n=a, hf_at=('hip', -1.05, 2.0), hand_f='relax', eb_f='back',
                             look=(1.0, 0.4), expr='busy', wang=128.0), **kw))
    A['dust_off'] = dict(frames=[d(10.6, -31.0, 6.0, expr='composed'), d(15.6, -31.6, 30.0), d(17.0, -28.6, -34.0), d(8.6, -26.0, -6.0, tilt=-5.0, lean=0.0, expr='smile', look=(1.0, 0.0))],
                         seq=[0, 1, 2, 1, 2, 3, 3], fps=8, loop=False, vel=ws.STILL, drag=0.4)

    def c(at_, **kw):
        return S(**dict(dict(FEET, hip=(0.0, -17.8), lean=-1.0, tilt=0.0, hn_at=at_, hand_n='point', eb_n='down', fist_ang_n=-118.0, hf_at=('hip', -1.05, 2.0), hand_f='relax', eb_f='back',
                             expr='composed', wang=128.0), **kw))
    A['touch_cap'] = dict(frames=[c(('chest', 1.0, 9.0), hand_n='relax', fist_ang_n=-60.0), c(('head', 1.20, 0.22)), c(('head', 1.20, 0.22), lean=3.0, tilt=7.0, expr='bliss'),
                                  c(('head', 1.24, 0.24), expr='smile')], seq=[0, 1, 2, 2, 3], fps=8, loop=False, vel=ws.STILL, drag=0.4)
    return A


def carried(A, names, **kw):
    """Puts pose keys into every picture of the named animations."""
    for n in names:
        if n in A:
            A[n] = dict(A[n], frames=[dict(p, **(kw if not callable(kw.get('fn')) else kw['fn'](p))) for p in A[n]['frames']])
    return A


FIGHT = ('idle', 'walk', 'run', 'jump', 'land', 'punch_a', 'punch_b', 'punch_c', 'kick', 'kick_c', 'jump_kick', 'jump_punch', 'run_punch', 'dropkick', 'hurt_high', 'hurt_low',
         'hurt_back', 'knockdown', 'getup', 'dizzy', 'swing', 'sweep', 'rising_kick')


def with_umbrella(A, style, cane=False):
    """His umbrella is always with him: shut in the near hand in every fighting pose, just where the game holds its own; open as the guard."""
    base = dict(poses.STYLE_BASE[style], hand_n='fist', hand_f='fist')
    A['walk'] = dict(A['walk'], frames=[dict(p, hn=(1.4 + 1.2 * math.sin(i * math.pi / 4), -20.6), wang=124.0 + 8.0 * math.sin(i * math.pi / 4), eb_n='back', eb_f='back',
                                             hf=(1.2 - 4.6 * math.sin(i * math.pi / 4), -18.6), hand_f='relax', act=True) for i, p in enumerate(A['walk']['frames'])])
    for n in ('kick', 'kick_c', 'jump_kick', 'dropkick', 'rising_kick'):
        A[n] = dict(A[n], frames=[dict(p, wang=142.0) for p in A[n]['frames']])          # never across his face
    for n in ('hurt_high', 'hurt_low', 'hurt_back'):
        A[n] = dict(A[n], frames=[dict(p, wang=130.0) for p in A[n]['frames']])
    A['run'] = dict(A['run'], frames=[dict(p, wang=158.0) for p in A['run']['frames']])
    A['punch_b'] = dict(A['punch_b'], frames=[dict(p, wang=w) for p, w in zip(A['punch_b']['frames'], (-100.0, -78.0, -82.0, -60.0))])
    A['idle'] = dict(A['idle'], frames=[dict(p, hn=(7.8, -25.6 + 0.5 * math.sin(i * math.pi / 3)), wang=26.0 + 5.0 * math.sin(i * math.pi / 3 - 0.6), hf=(-5.6, -24.0), eb_f='back',
                                             hand_f='relax', twist=0.1, tilt=-3.0, lean=3.0, hip=(p['hip'][0], p['hip'][1] - 0.4)) for i, p in enumerate(A['idle']['frames'])])
    A = carried(A, FIGHT, furled=True, bounds=(-40.0, -84.0, 56.0, 9.0))                      # paper enough for its whole length in every direction
    A['knockdown'] = dict(A['knockdown'], frames=[dict(p, wang=w) for p, w in zip(A['knockdown']['frames'], (-28.0, 24.0, 6.0, 4.0, 5.0))])      # beside him on the floor
    A['getup'] = dict(A['getup'], frames=[dict(p, wang=w) for p, w in zip(A['getup']['frames'], (4.0, 32.0, 40.0, 26.0))])
    o = dict(base, canopy=1, weapon_behind=True, bounds=(-28.0, -60.0, 46.0, 1.0), hf=(13.0, -28.4), eb_n='down', eb_f='down', expr='effort')
    A['guard'] = dict(A['guard'], frames=[P(**dict(o, hip=(-0.8, -16.4), lean=5.0, tilt=-3.0, hn=(7.6, -26.6), wang=-3.0)), P(**dict(o, hip=(-1.4, -15.6), lean=8.0, tilt=-5.0, hn=(8.0, -26.2), wang=-5.0))])
    for p in A['talk']['frames']:
        p.update(hf_at=('abs', 9.4, -24.6), hand_f='fist', eb_f='down', furled_f=91.0, wang=128.0, weapon_behind=True, act=True)
    return A


def umbrella_man(A):
    A = with_umbrella(staff('desk_blocker', brolly=True)(A), 'blocker')
    # walks and holds a big one over somebody else (tell.gd): the near hand up before him, nothing in the other. The stick is not in the picture: 12.2 in front
    A['shelter'] = dict(A['walk'], frames=[dict(p, furled=False, hn=(12.2, -32.6), hand_n='fist', eb_n='down', fist_ang_n=-28.0, expr='composed', lean=2.0, twist=p['twist'] * 0.4)
                                           for p in A['walk']['frames']])
    return A


def caddy(A):
    A = staff('desk_weapon')(A)
    for an in ('stand', 'look_up'):                                     # the club the game puts into his hand hangs down behind him
        carried(A, (an,), wang=118.0)
    for an in FIGHT:                                                    # and over the shoulder it is behind his head, not across his eyes
        A[an] = dict(A[an], frames=[dict(p, weapon_behind=-128.0 < p['wang'] < -108.0) for p in A[an]['frames']])

    def w(x, y, a, **kw):
        return S(**dict(dict(hip=(0.0, -17.6), lean=2.0, tilt=8.0, hn=(x, y), hand_n='open', eb_n='down', fist_ang_n=a, hf=(5.0, -25.0), hand_f='fist', eb_f='back', club=True,
                             expr='shy', look=(1.0, -0.4), fn=(1.6, 0.0), ff=(-2.8, 0.0), toe_n=14.0), **kw))
    A['wave'] = seqs([w(7.4, -27.0, -40.0, look=(0.6, 0.9)), w(9.8, -34.6, -108.0), w(10.8, -34.0, -76.0, tilt=5.0), w(10.4, -32.6, -88.0, tilt=10.0, look=(0.5, 0.9))],
                     seq=[0, 1, 2, 1, 2, 3, 3, 3, 1, 2, 1, 3, 3], loop_from=1, fps=7)
    return A


def waiter(A):
    A = staff('desk_thrower', hat=False)(A)
    arm = dict(hf_at=('chest', 8.8, 7.4), hand_f='fist', eb_f='back', fist_ang_f=-8.0, far_arm_front=True)      # the napkin arm is carried before him
    for n in ('stand', 'look_up', 'bow', 'cap_off', 'talk'):
        A = carried(A, (n,), **arm)

    def o(x, y, **kw):
        return S(**dict(dict(FEET, hip=(0.0, -17.7), lean=5.0, tilt=0.0, hn=(x, y), hand_n='open', eb_n='down', fist_ang_n=-4.0, desk_gift='card', expr='composed', wang=0.0, bounds=(-12.0, -52.0, 30.0, 1.0), **arm), **kw))
    A['offer'] = seqs([o(8.0, -25.0, lean=0.0), o(14.6, -26.6, lean=8.0, tilt=3.0), o(14.4, -26.2, lean=9.0, tilt=5.0, hip=(0.0, -17.4), expr='smile')], seq=[0, 0, 1, 1, 1, 2, 2, 2],
                      loop_from=2)
    return A


SOFA = 14.0


def tuck(A):
    A = staff('tuck', hat=False)(A)
    A = with_umbrella(A, 'hero')
    fr, v = poses.cycle(8, 29.0, 0.64, 2.2, 1.5, 'hero', 'composed', base=poses.RELAX)          # measured steps: he glides, he does not stride
    A['walk'] = dict(A['walk'], stride=29.0, vel=v)
    A['walk'] = dict(A['walk'], frames=[dict(p, lean=1.5, tilt=-5.0, twist=p['twist'] * 0.4, furled=True, hf_at=('hip', -1.05, 2.0), hand_f='relax', eb_f='back', expr='composed', act=True,
                                             hn=(2.4 + 2.4 * math.sin(i * math.pi / 4), -20.0), eb_n='back', wang=126.0 - 10.0 * math.sin(i * math.pi / 4))
                                        for i, p in enumerate(fr)])
    fr = []
    for i in range(6):                                                  # at rest, even in a fight: one hand behind him, one on the hook of the umbrella
        th = math.pi * i / 3
        fr.append(P(**dict(hip=(-0.4, -17.95 + 0.18 * math.sin(th)), lean=1.0 + 0.5 * math.sin(th - 0.5), tilt=-5.0 + 0.6 * math.sin(th - 1.0), twist=0.05, hn_at=('abs', 10.6, -24.6), hand_n='fist',
                           eb_n='down', hf_at=('hip', -1.05, 2.0), hand_f='relax', eb_f='back', fn=(1.8, 0.0), ff=(-1.8, 0.0), toe_n=-6.0, expr='composed', wang=91.0, furled=True, act=True,
                           blink=(i == 4))))
    A['idle'] = dict(frames=fr, fps=6, loop=True, vel=[(0, 0)] * 6)
    G = lambda **kw: P(**dict(poses.GUARD, hand_n='fist', hand_f='relax', furled=True, **kw))
    back = dict(hf=(-8.4, -33.0), eb_f='down')
    A['swing'] = dict(frames=[G(hip=(-1.4, -17.0), lean=-3.0, twist=0.4, hn=(0.6, -31.0), eb_n='back', wang=-6.0, expr='composed', **back),
                              G(hip=(-2.6, -16.4), lean=-7.0, twist=0.6, hn=(-4.6, -31.6), eb_n='back', wang=-3.0, expr='effort', **back),
                              G(hip=(2.6, -14.0), lean=17.0, twist=-0.8, ptwist=-0.4, hn=(22.4, -29.4), eb_n='down', wang=-1.0, fn=(11.6, 0.0), ff=(-8.6, 0.0), toe_f=30.0, expr='shout',
                                hf=(-10.0, -31.0), eb_f='up'),
                              G(hip=(2.4, -14.2), lean=15.0, twist=-0.7, ptwist=-0.4, hn=(20.8, -29.2), eb_n='down', wang=1.0, fn=(11.6, 0.0), ff=(-8.6, 0.0), toe_f=26.0, expr='effort',
                                hf=(-10.0, -30.0), eb_f='up'),
                              G(hip=(0.2, -16.8), lean=3.0, hn=(9.0, -27.0), wang=30.0, expr='composed', **back)], contact=2, fps=14, vel=[(-0.5, 0), (-0.6, 0), (3.0, 0), (0.4, 0), (-0.4, 0)])

    for p in A['swing']['frames']:
        p['bounds'] = (-30.0, -62.0, 56.0, 9.0)                         # the whole length of the umbrella at full stretch

    # on the white sofa, the napkin still in
    def sit(k, **kw):
        return S(**dict(dict(seat=SOFA, hip=(-3.4, 0.0), lean=-1.0 - 0.5 * k, tilt=-4.0 + 0.6 * k, fn=(5.0, 0.0), ff=(6.6, 0.0), hn_at=('thigh_n', 0.80, 0.8), hf_at=('thigh_f', 0.9, 0.8),
                             hand_n='relax', hand_f='relax', napkin=True, expr='composed', wang=0.0), **kw))
    A['sit'] = seqs([sit(0.0), sit(1.0), sit(0.4, blink=True), sit(0.6, tilt=1.0, look=(1.0, 0.6))], seq=[0, 0, 1, 1, 0, 0, 1, 1, 2, 0, 1, 1, 0, 3, 3, 3])
    ges = dict(hn_at=None, eb_n='down')
    A['sit_talk'] = seqs([sit(0.0), sit(0.4, expr='talk', hn=(9.0, -29.0), hand_n='open', **ges), sit(0.8, expr='talk_b', hn=(14.6, -33.6), hand_n='point', fist_ang_n=-4.0, **ges),
                          sit(0.5, expr='talk', hn=(12.8, -31.4), hand_n='open', **ges)], fps=6)

    def eat(k, spoon, hn, **kw):
        return S(**dict(dict(FEET, hip=(-0.4, -17.95), lean=1.0, tilt=2.0, hf=(8.6, -24.6), hand_f='relax', eb_f='down', fist_ang_f=-4.0, plate=k, spoon=spoon, napkin=True,
                             hand_n='fist', eb_n='down', expr='composed', wang=128.0), **dict(hn, **kw)))
    A['eat'] = seqs([eat(0.0, 122.0, dict(hn=(13.6, -30.6)), look=(1.0, 0.8), tilt=7.0), eat(1.0, 168.0, dict(hn=(14.6, -34.4)), look=(1.0, 0.4)),
                     eat(1.0, 186.0, dict(hn_at=('head', 1.52, 0.92)), expr='talk', tilt=3.0), eat(0.45, 140.0, dict(hn=(14.2, -31.6)), expr='bliss', tilt=-7.0)],
                    seq=[0, 0, 1, 2, 2, 3, 3, 3, 3, 0], fps=6)

    # on the floor behind his desk: finger by finger
    def floor(**kw):
        return S(**dict(dict(seat=2.0, hip=(-6.0, 0.0), lean=-5.0, tilt=6.0, fn=(9.4, 0.0), ff=(14.4, 0.0), toe_f=-22.0, hn=(8.0, -20.0), hf=(6.2, -17.6), hand_n='relax', hand_f='relax',
                             eb_n='down', eb_f='down', look=(1.0, 0.9), expr='tired', bounds=(-20.0, -40.0, 26.0, 1.0)), **kw))
    A['gloves'] = seqs([floor(hn=(7.6, -13.4), hf=(5.2, -10.4)), floor(hn=(8.8, -14.8), hf=(3.4, -9.8), pull=0.1, hand_n='fist'), floor(hn=(10.8, -16.0), hf=(2.6, -9.4), pull=0.6, hand_n='fist', tilt=2.0),
                        floor(hn=(11.6, -13.4), hf=(3.0, -9.4), bare_f=True, desk_gift='gloves', hand_n='relax', expr='breath', tilt=0.0),
                        floor(hn_at=('thigh_n', 0.75, 1.0), hf_at=('thigh_f', 0.7, 0.8), bare_n=True, bare_f=True, desk_gift='gloves', expr='composed', tilt=-3.0, look=(1.0, -0.1)),
                        floor(hn_at=('thigh_n', 0.75, 1.0), hf_at=('thigh_f', 0.7, 0.8), bare_n=True, bare_f=True, desk_gift='gloves', expr='composed', tilt=-2.0, lean=-5.6, look=(1.0, 0.2))],
                       seq=[0, 0, 1, 1, 1, 0, 1, 1, 1, 0, 1, 1, 2, 2, 3, 3, 3, 4, 4, 5, 5, 5, 4, 4, 4], loop_from=17)

    def o(x, y, **kw):
        return S(**dict(dict(FEET, hip=(0.0, -17.7), lean=5.0, tilt=0.0, hn=(x, y), hand_n='open', eb_n='down', fist_ang_n=-4.0, desk_gift='gloves', bare_n=True, bare_f=True,
                             hf_at=('hip', -1.05, 2.0), hand_f='relax', eb_f='back', expr='composed', wang=0.0), **kw))
    A['offer'] = seqs([o(8.0, -25.0, lean=0.0, tilt=4.0, look=(1.0, 0.8)), o(14.6, -27.6), o(14.4, -27.2, hip=(0.0, -17.4), tilt=3.0, expr='smile')], seq=[0, 0, 1, 1, 1, 2, 2, 2], loop_from=2)

    def w(x, y, a, **kw):                                               # a wave from the wrist, as one waves to a departing car
        return S(**dict(dict(FEET, hip=(0.0, -17.8), lean=-1.0, tilt=-3.0, hn=(x, y), hand_n='open', eb_n='down', fist_ang_n=a, hf_at=('hip', -1.05, 2.0), hand_f='relax', eb_f='back',
                             expr='smile'), **kw))
    A['wave'] = seqs([w(8.0, -27.0, -40.0, expr='composed'), w(10.6, -36.0, -104.0), w(11.4, -35.4, -76.0), w(11.8, -34.6, -56.0, tilt=0.0)], seq=[0, 1, 2, 3, 2, 1, 2, 3, 2, 1, 1],
                     loop_from=1, fps=7)
    return A


def young_porter(A):
    A = staff('porter')(A)

    def st(k, **kw):                                                    # hands before the apron, not quite sure whether this is the right floor
        return S(**dict(dict(hip=(0.0, -17.6 - 0.25 * k), lean=2.0, tilt=3.0 - 0.6 * k, fn=(1.8, 0.0), ff=(-2.6, 0.0), hn=(6.0, -20.0), hf=(7.0, -20.4), hand_n='relax', hand_f='relax', eb_n='back',
                             eb_f='back', expr='shy', look=(0.9, -0.3)), **kw))
    A['stand'] = seqs([st(0.0), st(1.0), st(0.4, blink=True), st(0.5, look=(-0.9, -0.3), tilt=-2.0, expr='composed'), st(0.6, tilt=8.0, look=(0.6, 0.9))],
                      seq=[0, 0, 1, 1, 0, 0, 1, 2, 0, 3, 3, 3, 1, 1, 0, 4, 4, 1, 1, 2])
    box = dict(hn_at=('abs', 12.0, -22.6), hand_n='open', eb_n='back', fist_ang_n=-4.0, hf_at=('abs', 14.6, -23.6), hand_f='open', eb_f='back', fist_ang_f=-4.0, act=True, wang=0.0)
    fr, v = poses.cycle(6, 26.0, 0.62, 2.4, -2.0, 'civ', 'scared', base=poses.RELAX)
    A['carry'] = dict(A['carry'], frames=[P(**dict(poses.RELAX, hip=(-0.6, -17.5), lean=-5.0, tilt=3.0, fn=(3.4, 0.0), ff=(-3.4, 0.0), expr='shy', look=(1.0, 0.3), **box)),
                                          P(**dict(poses.RELAX, hip=(-0.6, -17.1), lean=-4.4, tilt=3.6, fn=(3.4, 0.0), ff=(-3.4, 0.0), expr='shy', look=(1.0, -0.2), **box))])
    A['carry_walk'] = dict(A['carry_walk'], frames=[dict(p, lean=-5.0, expr='shy', look=(1.0, -0.2), **box) for p in fr], stride=26.0, vel=v)

    def o(x, y, **kw):
        return S(**dict(dict(hip=(0.0, -17.6), lean=6.0, tilt=4.0, fn=(2.4, 0.0), ff=(-3.4, 0.0), toe_f=12.0, hn=(x, y), hand_n='open', eb_n='down', fist_ang_n=-6.0, gift='ticket',
                             hf=(-1.0, -18.0), hand_f='relax', expr='smile'), **kw))
    A['offer'] = seqs([o(7.6, -23.0, lean=2.0, tilt=6.0, look=(1.0, 0.8)), o(14.2, -26.0), o(13.8, -25.6, hip=(0.0, -17.3), expr='shy', look=(1.0, -0.5))], seq=[0, 0, 1, 1, 1, 2, 2, 2],
                      loop_from=2)
    return A


wear.STYLE['tuck'] = 'hero'
wear.ANIMS.update(desk_brawler=doorman, desk_flanker=staff('desk_flanker'), desk_blocker=ws.roomy('normal', umbrella_man), desk_heavy=staff('desk_heavy'), desk_weapon=caddy,
                  desk_thrower=waiter, tuck=ws.roomy('tall', tuck), porter=young_porter)
for _n in ('attention', 'shelter', 'bow', 'cap_off', 'hammer', 'knock', 'dust_off', 'touch_cap', 'gloves', 'eat'):
    if _n not in wear.ORDER:
        wear.ORDER.append(_n)
