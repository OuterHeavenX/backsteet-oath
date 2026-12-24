"""Clothes, caps, luggage, signals and poses of the inspectors of Line 4 (specs_line.py): coat blue, signal red, white cap tops, brass.

Built with the tools of wear_strands.py and wear_desk.py. Every cap is a function of a transform T, so the same cap sits on the head, slides
over the eyes and lies in the hand. Extra pose keys:
  cap_at (dx, dy, degrees)  the cap has slipped          hat_off, hat_ang   it is in the near hand (wear_desk.py)
  watch (0..1 open)         the pocket watch in the near hand          cloth     a cloth under the near hand          punch    the ticket punch in it
  gate   'far' under the far arm | 'back' slung | 'floor' lies behind him | (x, lift) stands before him          gate_ang
  load   trunks on the porter's frame (0..2) | 'floor' they stand behind him          over  a trunk over his head in both hands
  pole   'n' / 'f' in that hand at the angle wang (pole_ang), 'grip' = units of it behind the hand (it is 55 long); lit = rays
  tower  0..3 hatboxes on the hands          loaded 1..3 trunks before him          seat_trunk     blind (a hatbox over the eyes)
  cup / pot (degrees) / stream, wade (height of the water above the anchor)"""
import math

import numpy as np

import poses
import portrait
import rig
import wear
import wear_desk as wd
import wear_strands as ws
from draw import METAL
from poses import P, S
from raster import Mat, catmull, ellipse_pts, hexc, lerp_c, rot, seg_quad
from rig import add, lerp, mul, norm, perp, sub
from wear_desk import BACK, FEET, HEELS, POLISH, _arc, button, panel, skirt_folds
from wear_strands import after, arm_of, arm_side, at, hp, insert, leg_of, leg_parts, overlay, seqs, uv, xy
from wear_town import hull

BLUE, RED, WHITE, BRASS, SHIRT, NAVY, YELLOW = '#3a4f80', '#c8302e', '#f4efe2', '#e8b45a', '#ece8e4', '#3b4468', '#dcae34'
BLUEM = Mat(hexc(BLUE), hexc('#26345a'), hexc('#6480b8'))
REDM = Mat(hexc(RED), hexc('#86203a'), hexc('#f0685a'))
WHITEM = Mat(hexc(WHITE), hexc('#b9b4c6'), (255, 254, 248))
BRASSM = Mat(hexc(BRASS), hexc('#a4662e'), hexc('#ffe6a4'))
BLACKM = Mat(hexc('#37304c'), hexc('#1c1829'), hexc('#8b83aa'))
YELM = Mat(hexc(YELLOW), hexc('#97702e'), hexc('#f7da78'))
CREAMM = Mat(hexc('#ecd9ae'), hexc('#ad8f72'), hexc('#fff3d4'))
TANM = Mat(hexc('#c98a50'), hexc('#83493c'), hexc('#eec08a'))
WOODM = Mat(hexc('#d9a866'), hexc('#8f5f48'), hexc('#f6d79c'))
IRON = Mat(hexc('#4a4a66'), hexc('#2a2840'), hexc('#8d8eb0'))
STEEL = Mat(hexc('#c9d2e4'), hexc('#7f88aa'), (255, 255, 255))
TRUNKS = [Mat(hexc('#b0553c'), hexc('#702c3c'), hexc('#dd8a60')), Mat(hexc('#5f9078'), hexc('#35565c'), hexc('#94c0a0')), Mat(hexc('#c79a4e'), hexc('#84583e'), hexc('#ecc988'))]
PASTEL = [Mat(hexc('#f0a4b6'), hexc('#a86488'), hexc('#ffd2da')), Mat(hexc('#a6dcc0'), hexc('#5f9a98'), hexc('#d6f6e2')), Mat(hexc('#f2dc98'), hexc('#b08e68'), hexc('#fff4cc')),
          Mat(hexc('#a8c8f0'), hexc('#6a80b8'), hexc('#d6e8ff'))]
NUMBER = {'insp_brawler': '7', 'insp_flanker': '12', 'insp_blocker': '3', 'insp_heavy': '14', 'insp_heavy_free': '14', 'insp_weapon': '21', 'insp_thrower': '40', 'boggs': '1', 'finch': '71'}

_H = rig.BODY['heavy']
rig.BODY['l_bell'] = dict(_H, belly=3.5, waist=_H['waist'] * 1.04)
rig.BODY['l_gate'] = dict(_H, w=_H['w'] * 1.10, chest=6.9, back=6.7, waist=5.5, belly=1.1)
rig.BODY['l_tea'] = dict(rig.BODY['elder'], stoop=0.9, w=1.12, chest=4.9, back=4.9, waist=4.9, hip=5.0, belly=1.5, limb=1.06, fist=1.75)


# ============================================================================= small things

GLYPH = {'0': [[(0.1, 0.2), (0.3, 0), (0.5, 0.2), (0.5, 0.8), (0.3, 1), (0.1, 0.8), (0.1, 0.2)]], '1': [[(0.12, 0.24), (0.34, 0), (0.34, 1)]],
         '2': [[(0.08, 0.2), (0.3, 0), (0.52, 0.24), (0.08, 1), (0.56, 1)]], '3': [[(0.08, 0.06), (0.4, 0.02), (0.52, 0.26), (0.26, 0.48), (0.54, 0.72), (0.36, 0.99), (0.06, 0.94)]],
         '4': [[(0.42, 1), (0.42, 0), (0.02, 0.68), (0.62, 0.68)]], '7': [[(0.04, 0), (0.56, 0), (0.22, 1)]],
         'W': [[(0, 0), (0.18, 1), (0.36, 0.3), (0.54, 1), (0.72, 0)]], 'A': [[(0, 1), (0.3, 0), (0.6, 1)], [(0.12, 0.66), (0.48, 0.66)]], 'I': [[(0.1, 0), (0.1, 1)]],
         'T': [[(0, 0), (0.6, 0)], [(0.3, 0), (0.3, 1)]], 'B': [[(0, 0), (0, 1), (0.4, 1), (0.5, 0.75), (0.34, 0.5), (0, 0.5), (0.34, 0.5), (0.46, 0.24), (0.36, 0), (0, 0)]],
         '.': [[(0.04, 0.92), (0.10, 1)]]}
WIDTH = {'W': 0.72, 'I': 0.2, '.': 0.16, '1': 0.44}


def text(g, c, right, down, h, s, rgb, w=1.0, gap=0.24):
    """Capitals and figures drawn with a pen: centre c, height h."""
    tot = sum(WIDTH.get(ch, 0.58) for ch in s) + gap * (len(s) - 1)
    x = -tot / 2
    for ch in s:
        for st in GLYPH[ch]:
            g.line([add(c, add(mul(right, (x + a) * h), mul(down, (b - 0.5) * h))) for a, b in st], w, rgb)
        x += WIDTH.get(ch, 0.58) + gap


def piping(g, pts, w=1.1):
    g.line(pts, w, REDM.base)


def toward(f, r):
    """The way letters run. Everybody but Nico stands at the right of the text box, and his portrait is turned round there."""
    return mul(r, -1) if f.portrait else r


def badge(f, u, v, k=1.0):
    """The enamel oval on the breast; Miss Reed's has no number but her three lights."""
    who = f.L.spec['id']
    g = f.cv.group(line_tx=0.7)
    c = at(f, u, v)
    a = math.atan2(f.s.fwd[1], f.s.fwd[0])
    g.fill(g.mask(polys=[ellipse_pts(c[0], c[1], 2.35 * k, 1.75 * k, a, 26)]), WHITEM, shade=0.3 * k, hi=0.0)
    g.line(ellipse_pts(c[0], c[1], 2.0 * k, 1.4 * k, a, 26), 0.6, BLUEM.base, closed=True)
    if who == 'reed':
        for i, col in enumerate(('#e0402e', '#f2b22e', '#3fae5c')):
            g.dot(*add(c, mul(f.s.fwd, (i - 1) * 1.15 * k)), 0.45 * k, hexc(col))
    else:
        text(g, c, toward(f, f.s.fwd), mul(f.s.up, -1), 1.75 * k, NUMBER[who], hexc('#1c2650'), 1.0 if f.portrait else 0.9)
    g.commit()


def red_collar(f, g, high=1.1):
    wd.collar(f, g, REDM, gold=False, high=high)


# ============================================================================= caps: T maps cap units (1 = head radius, y = 0 the lower edge)

def cap(f, T, k, mat, gold=False, back=False, shade=False):
    """White top like a plate, blue wall, red band, a brass 4, a black peak. One size for all, and it is the largest."""
    tt = lambda pts: [T(x, y) for x, y in pts]
    lw = 1.0
    if shade:                                                           # the clerk's green eyeshade, worn under it
        g = f.cv.group()
        m_ = Mat((70, 176, 112), (34, 106, 92), (156, 232, 170))
        g.fill(g.mask(polys=[tt(catmull([(0.10, 0.02), (0.70, -0.04), (1.16, -0.06), (1.74, 0.26), (1.80, 0.42), (1.30, 0.38), (0.60, 0.26)], True, 5))]), m_, shade=0.08 * k, hi=0.06 * k)
        g.commit()
    g = f.cv.group()
    wall = [(-1.02, -0.30), (-1.46, -0.66), (0.0, -0.80), (1.52, -0.86), (1.04, -0.36), (0.0, -0.20)]
    g.fill(g.mask(polys=[tt(catmull(wall, True, 5))]), BLUEM, shade=0.10 * k, hi=0.05 * k)
    g.commit()
    g = f.cv.group()
    top = catmull([(-1.50, -0.60), (-1.42, -0.86), (-0.60, -1.17), (0.40, -1.32), (1.28, -1.20), (1.62, -0.92), (1.56, -0.74), (0.90, -0.60), (0.0, -0.52), (-0.90, -0.50)], True, 6)
    g.fill(g.mask(polys=[tt(top)]), WHITEM, shade=0.15 * k, hi=0.0)
    g.line(tt(_arc(-1.44, -0.62, 1.56, -0.82, 0.20)), 1.2, REDM.base)
    g.line(tt([(-0.72, -0.98), (-0.30, -0.78)]), 0.8, WHITEM.shadow, 0.9)
    g.line(tt([(0.86, -1.10), (0.74, -0.86)]), 0.8, WHITEM.shadow, 0.9)
    g.commit()
    g = f.cv.group()
    rim = _arc(-1.05, 0.03, 1.05, -0.06, 0.12) + _arc(1.08, -0.44, -1.05, -0.36, 0.12)
    g.fill(g.mask(polys=[tt(rim)]), REDM, shade=0.09 * k, hi=0.05 * k)
    if gold:
        for y in (-0.31, -0.02):
            g.line(tt(_arc(-1.05, y + 0.02, 1.07, y - 0.06, 0.12)), 2.0, BRASSM.shadow)
            g.line(tt(_arc(-1.05, y + 0.02, 1.07, y - 0.06, 0.12)), 1.4, BRASSM.base)
    # the 4, always readable the right way round
    c, r, d = T(0.62, -0.16), T(1.62, -0.19), T(0.62, 0.84)
    r, d = sub(r, c), sub(d, c)
    n = math.hypot(*r)
    r, d = mul(r, 1 / n), mul(d, 1 / n)
    if back:
        r = mul(r, -1)
    r = toward(f, r)
    text(g, c, r, d, 0.46 * k, '4', BRASSM.shadow, 3.0)
    text(g, c, r, d, 0.46 * k, '4', BRASSM.light, 1.5)
    g.commit()
    g = f.cv.group()
    peak = catmull([(0.02, 0.09), (0.60, 0.02), (1.04, -0.08), (1.54, 0.10), (1.68, 0.27), (1.38, 0.30), (0.82, 0.25), (0.36, 0.24)], True, 5)
    g.fill(g.mask(polys=[tt(peak)]), BLACKM, shade=0.07 * k, hi=0.0)
    g.line(tt([(0.66, 0.12), (1.04, 0.06), (1.36, 0.13)]), 1.5, BLACKM.light, 0.95)
    g.commit()


def souwester(f, T, k, mat):
    """Yellow oilskin: a round crown of four pieces, a short brim before, a long one over the neck."""
    tt = lambda pts: [T(x, y) for x, y in pts]
    g = f.cv.group()
    crown = catmull([(-1.04, 0.02), (-1.10, -0.48), (-0.74, -0.96), (-0.04, -1.16), (0.66, -1.00), (1.02, -0.52), (1.02, 0.0)], True, 6)
    g.fill(g.mask(polys=[tt(crown)]), YELM, shade=0.24 * k, hi=0.10 * k)
    for x in (-0.52, 0.10, 0.66):
        g.line(tt(catmull([(x, 0.0), (x * 1.05, -0.52), (x * 0.35 - 0.03, -1.12)], False, 4)), 0.9, YELM.shadow)
    g.line(tt(catmull([(0.30, -0.92), (0.58, -0.78), (0.76, -0.52)], False, 4)), 1.8, YELM.light, 0.95)
    g.commit()
    g = f.cv.group()
    brim = catmull([(-1.02, -0.22), (-0.30, -0.06), (0.50, -0.10), (1.04, -0.30), (1.50, -0.16), (1.62, 0.02), (1.20, 0.08), (0.40, 0.16), (-0.52, 0.22), (-1.24, 0.66), (-1.76, 1.16), (-1.90, 1.00),
                    (-1.62, 0.42), (-1.28, 0.02)], True, 5)
    g.fill(g.mask(polys=[tt(brim)]), YELM, shade=0.09 * k, hi=0.06 * k)
    g.line(tt(catmull([(-1.70, 0.94), (-1.18, 0.44), (-0.50, 0.08), (0.40, 0.03), (1.20, -0.06)], False, 5)), 0.8, YELM.shadow, 0.95)
    g.commit()


HATS = {'l_cap': (cap, 0.0, -0.26, 1.10, -6.0), 'l_cap_gold': (lambda f, T, k, m: cap(f, T, k, m, gold=True), 0.0, -0.28, 1.10, -6.0),
        'l_cap_shade': (lambda f, T, k, m: cap(f, T, k, m, shade=True), -0.02, -0.34, 1.10, -9.0),
        'l_cap_back': (lambda f, T, k, m: cap(f, lambda x, y: T(-x, y), k, m, back=True), -0.04, -0.34, 1.08, -16.0),
        'l_souwester': (souwester, 0.0, -0.28, 1.06, -5.0)}


def _hat(name):
    fn, cx, cy, k, ang = HATS[name]

    def h(f, mat):
        p = f.s.pose
        if p.get('hat_off') or p.get('blind') is not None:
            return
        dx, dy, da = p.get('cap_at', (0.0, 0.0, 0.0))
        low = {'insp_brawler': 0.08, 'boggs': -0.10}.get(f.L.spec['id'], 0.0) if f.portrait else 0.0
        fn(f, wd.hat_T(f, cx + dx, cy + dy + low, k, ang + da), f.R * k, mat)
    return h


wear.HATS.update({n: _hat(n) for n in HATS})
wd.HATS.update(HATS)                                                    # so that wear_desk.hat_in_hand knows them


# ============================================================================= everybody

def line(f, steps):
    """First of all: the quick brush, shining shoes, two fingers, and what the pose puts into the near hand."""
    f.L.spec = dict(f.L.spec, body='heavy') if f.L.spec['body'] in ('l_bell', 'l_gate') else f.L.spec      # the broad jaw
    steps = wd.desk(f, steps)
    p, s = f.s.pose, f.s
    hand0 = f.hand

    def hand(g, wr, fist, kind, hm, lw, far):
        """'two': index and middle finger together, as one touches a cap or asks somebody to step aside."""
        if kind != 'two':
            return hand0(g, wr, fist, kind, hm, lw, far)
        hand0(g, wr, fist, 'point', hm, lw, far)
        d = norm(sub(fist, wr))
        n, fr = perp(d), f.b['fist']
        pc = add(wr, mul(d, fr * 0.55))
        F = lambda u, v: add(pc, add(mul(d, u * fr), mul(n, v * fr)))
        g.fill(g.mask(polys=[seg_quad(F(0.6, 0.02), F(2.5, 0.02), fr * 0.27, fr * 0.22)], circles=[(*F(2.5, 0.02), fr * 0.22)]), hm, shade=0.2, hi=0.1)
        g.line([F(0.9, -0.24), F(2.3, -0.25)], 0.7, hm.shadow)
    f.hand = hand
    if p.get('watch') is not None:
        steps = insert(steps, 'arm_n', 'watch', lambda: _watch(f))
    if p.get('cloth') is not None:
        steps = insert(steps, 'arm_n', 'cloth', lambda: _cloth(f), before=True)
    return steps


def _watch(f):
    s = f.s
    d = norm(sub(s.fist_n, s.wr_n))
    c = add(s.fist_n, add(mul(d, 1.9), (0.2, -1.3)))
    g = f.cv.group(inner_line=False)
    a = hp(f, 4.6, f.b['waist'] * 0.72)
    ch = catmull([s.fist_n, add(lerp(s.fist_n, a, 0.45), (-0.2, 3.0)), a], False, 6)
    g.line(ch, 1.9, BRASSM.shadow, clip_to_group=False)
    g.line(ch, 1.1, BRASSM.light, clip_to_group=False)
    g.commit()
    g = f.cv.group()
    if s.pose['watch'] > 0.5:                                           # the lid stands open behind it
        q = add(c, (2.2, -1.9))
        g.fill(g.mask(polys=[ellipse_pts(q[0], q[1], 1.1, 2.0, 0.6, 20)]), BRASSM, shade=0.3, hi=0.2)
    g.fill(g.mask(circles=[(c[0], c[1], 2.15)]), BRASSM, shade=0.35, hi=0.3)
    g.paint_flat(g.mask(circles=[(c[0], c[1], 1.55)]), (255, 252, 240))
    g.line([add(c, (0.0, -1.1)), c, add(c, (0.8, 0.4))], 0.8, hexc('#2a2444'))
    g.commit()


def _cloth(f):
    s = f.s
    d = norm(sub(s.fist_n, s.wr_n))
    n = perp(d)
    c = add(s.fist_n, mul(d, 1.6))
    T = lambda x, y: add(c, add(mul(d, x), mul(n, y)))
    k = s.pose['cloth']
    T0, T = T, lambda x, y: T0(x * 1.5 + 0.4, y * 1.25)
    g = f.cv.group()
    g.fill(g.mask(polys=[catmull([T(-1.0, -2.6), T(1.2, -3.0), T(1.9, -0.6), T(1.6, 2.6), T(0.2, 4.2 + k), T(-1.8, 5.4 + k), T(-2.8, 3.8), T(-1.2, 1.6)], True, 4)]), CREAMM, shade=0.5, hi=0.35)
    g.line([T(-1.6, 4.4), T(-0.2, 2.2), T(0.5, 0.0)], 0.8, CREAMM.shadow)
    g.commit()


def age(f, steps):
    """Lines at the eye and beside the mouth: they have been here for a while."""
    old, sk = f.marks, f.L.skin

    def marks(g):
        for x, y, rx, ry in ((0.42, 0.52, 0.19, 0.12), (0.95, 0.51, 0.07, 0.10)):
            g.shade_region(g.mask(polys=[f.H_ell(x, y, rx, ry)]), lerp_c(sk.base, (236, 96, 92), 0.42), 0.6)
        for ln in ([(0.06, 0.18), (-0.05, 0.14)], [(0.06, 0.27), (-0.05, 0.29)], [(0.47, 0.60), (0.39, 0.70), (0.39, 0.82)]):
            g.line(f.HP(ln), 0.75, sk.shadow, 0.95)
        old(g)
    f.marks = marks
    return steps


def whiskers(f, steps, big=1.0, mat=None):
    """The moustache of the ticket inspector: gray, brushed downwards, a second badge."""
    def draw():
        hm = mat or Mat(hexc('#b9b5c4'), hexc('#77718c'), hexc('#eceaf2'))
        up = {'happy': -0.06, 'grin': -0.06, 'smile': -0.03, 'laugh': -0.06, 'surprised': -0.03, 'sad': 0.05}.get(f.s.pose['expr'], 0.0)
        X = lambda x, y: (0.76 + (x - 0.76) * big, 0.60 + (y - 0.60) * (0.5 + 0.5 * big))
        pts = [X(0.76, 0.52), X(0.96, 0.53), X(1.18, 0.64 + up), X(1.25, 0.82 + up), X(1.06, 0.83), X(0.90, 0.76), X(0.76, 0.73), X(0.60, 0.79), X(0.38, 0.90), X(0.13, 0.86 + up), X(0.20, 0.70 + up), X(0.44, 0.55)]
        g = f.cv.group(line_tx=0.8)
        g.fill(g.mask(polys=[f.HP(catmull(pts, True, 4))]), hm, shade=0.42, hi=0.3)
        for x0, x1 in ((0.66, 0.38), (0.56, 0.26), (0.86, 1.05), (0.92, 1.16)):
            g.line(f.HP([X(x0, 0.59), X((x0 + x1) / 2, 0.66), X(x1, 0.79 + up)]), 0.7, hm.shadow, 0.9)
        g.commit()
    old = f.mouth                                                       # the mouth makes room below it

    def mouth(g, e):
        H = f.H
        f.H = lambda p: H((p[0] - 0.02, p[1] + 0.12))
        old(g, e)
        del f.H
    f.mouth = mouth
    return insert(steps, 'head', 'whiskers', draw)


def cuffs(f, steps):
    def ex(name, cov):
        sh, el, wr, r0, r1, r2 = arm_of(f, arm_side(name))
        far = arm_side(name) == 'f'
        a, c = lerp(el, wr, 0.62), lerp(el, wr, 0.90)
        n = perp(norm(sub(c, a)))
        g = overlay(f)
        for q, w in ((a, 1.5),):
            g.line([add(q, mul(n, r1 + 0.8)), add(q, mul(n, -r1 - 0.8))], w, REDM.shadow if far else REDM.base)
        if not far:
            for t in (0.70, 0.84):
                button(g, add(lerp(el, wr, t), mul(n, r2 * 0.55)), 0.42)
        g.commit()
    return after(steps, ('arm_n', 'arm_f'), ex)(f)


def darn(f, steps):
    """The right elbow, darned in light gray by his own hand."""
    def ex(name, cov):
        sh, el, wr, r0, r1, r2 = arm_of(f, 'n')
        a = norm(sub(el, sh))
        b_ = norm(sub(wr, el))
        o = sub(a, b_)
        o = norm(o) if math.hypot(*o) > 0.25 else perp(a)
        c = add(el, mul(o, r1 * 0.35))
        T = lambda x, y: add(c, add(mul(perp(o), x), mul(o, y)))
        g = overlay(f)
        white = f.L.jacket is None or f.L.jacket.get('sleeves') == 'none'
        m_, ln = ((172, 178, 200), (112, 118, 150)) if white else ((190, 198, 218), (104, 114, 150))
        g.paint_flat(g.mask(polys=[catmull([T(-1.7, -1.3), T(1.6, -1.4), T(1.8, 1.1), T(-1.5, 1.3)], True, 3)]), m_)
        for x in (-1.0, 0.0, 1.0):
            g.line([T(x, -1.3), T(x, 1.2)], 0.6, ln, 0.95)
        g.line([T(-1.6, 0.0), T(1.7, 0.0)], 0.6, ln, 0.95)
        g.commit()
    return after(steps, 'arm_n', ex)(f)


# ============================================================================= coats

def long_coat(f, jm, drop, flare, reach=0.9, badge_at=None, folds=4):
    """Single-breasted, brass buttons, red at the collar, down the front and along the hem."""
    s, b = f.s, f.b
    c, ln = b['chest'], b['torso']
    g = f.cv.group(occlude=0.3)
    poly, hem = panel(f, drop, flare, reach=reach)
    body = g.mask(polys=[f.torso_points(expand=0.6)]) * g.mask(polys=[f.halfplane(add(s.hip, mul(s.up, 0.6)), s.up)])
    g.fill(np.maximum(body, g.mask(polys=[poly])), jm, shade=1.35, hi=0.5)
    skirt_folds(f, g, hem, jm, folds, gold=False)
    if len(hem) > 1:
        w = add(s.hip, mul(s.up, 3.0))
        piping(g, [lerp(p, w, 1.1 / max(6.0, math.dist(p, w))) for p in hem], 1.7)
    x = c * 0.46
    low = lerp(hem[0], hem[-1], 0.70 if hem[0][0] < hem[-1][0] else 0.30) if len(hem) > 1 else hp(f, -8.0, 0.0)
    edge = [at(f, 0.9, x + 0.5), at(f, 5.0, x + 0.2), hp(f, 3.0, x + b['belly'] * 0.35), low]
    e2 = catmull(edge, False, 5)
    g.line(e2, 1.0, jm.ink)
    piping(g, [add(p, mul(s.fwd, 0.55)) for p in e2], 1.0)
    for i in range(4):
        u = 3.2 + i * (ln - 4.4) / 3.0
        button(g, at(f, u, x - 1.3 + b['belly'] * 0.35 * i / 3.0), 0.66)
    g.line([at(f, 2.4, -b['back'] * 0.5), at(f, 7.0, -b['back'] * 0.42), hp(f, 3.0, -b['waist'] * 0.5)], 0.8, jm.shadow, 0.9)
    pk = hp(f, -0.2, -b['hip'] * 0.35)                                  # a pocket flap
    g.line([add(pk, mul(s.fwd, -2.0)), add(pk, add(mul(s.fwd, 1.8), mul(s.up, -0.5)))], 2.0, jm.shadow)
    piping(g, [add(pk, add(mul(s.fwd, -2.0), mul(s.up, -0.9))), add(pk, add(mul(s.fwd, 1.8), mul(s.up, -1.4)))], 0.9)
    red_collar(f, g, high=1.15)
    g.commit()
    if badge_at:
        badge(f, *badge_at)


def bell_coat(f, J_, jm):
    long_coat(f, BLUEM, 4.6, 4.4, badge_at=(5.0, f.b['chest'] * 0.80))


def swing_jacket(f, J_, jm):
    """The runner's: narrow at the shoulder, wide at the hem, no longer than the hip."""
    s, b = f.s, f.b
    c, ln = b['chest'], b['torso']
    dx, dy = f.drag('hem', 1.0)
    g = f.cv.group(occlude=0.3)
    top = g.mask(polys=[f.torso_points(expand=0.4)]) * g.mask(polys=[f.halfplane(hp(f, 5.0, 0), s.up)])
    lo = -1.6
    poly = [at(f, 3.2, -b['back'] - 0.3), hp(f, 4.0, -b['waist'] - 2.4), add(hp(f, lo + 0.7, -b['hip'] - 4.6), (dx * 1.1, dy * 0.3)), add(hp(f, lo - 0.8, -b['hip'] * 0.4), (dx * 0.6, 0)),
            add(hp(f, lo - 0.9, b['hip'] * 0.6), (dx * 0.4, 0)), add(hp(f, lo + 0.5, b['hip'] + 4.4), (dx * 0.6, dy * 0.2)), hp(f, 4.0, b['waist'] + 2.2), at(f, 4.0, c + 0.4)]
    g.fill(np.maximum(top, g.mask(polys=[poly])), BLUEM, shade=1.0, hi=0.45)
    piping(g, [lerp(p, hp(f, 5.0, 0), 0.10) for p in poly[2:6]], 1.7)
    x = c * 0.42
    for v, q in ((-0.5, -0.9), (0.35, 0.45)):
        g.line([hp(f, 5.0, b['waist'] * v), lerp(poly[3], poly[4], 0.5 + q * 0.7)], 0.9, BLUEM.shadow)
    fr = [at(f, 0.8, x), at(f, 6.0, x + 0.3), hp(f, 3.6, x + 0.8), lerp(poly[4], poly[5], 0.36)]
    g.line(fr, 0.9, BLUEM.ink)
    piping(g, [add(p, mul(s.fwd, 0.5)) for p in fr], 0.9)
    for i in range(4):
        button(g, at(f, 2.8 + i * 2.7, x - 1.0 + 0.1 * i), 0.52)
    red_collar(f, g, high=1.3)
    g.commit()
    badge(f, 4.8, c * 0.86, 0.86)


def vest(f, J_, jm):
    """Blue, piped in red, a dark back, a chain across the middle; the shirt has been ironed."""
    s, b = f.s, f.b
    c, ln, bel = b['chest'], b['torso'], b['belly']
    g = f.cv.group(occlude=0.3)
    u, v = uv(f)
    x = c * 0.42 + bel * 0.35
    vee = np.clip(4.8 - u, 0, 9)
    m = g.mask(polys=[f.torso_points(expand=0.45)]) > 0.5
    m &= (u < ln - 0.4 + np.clip(1.6 - np.abs(np.abs(v - x) - 1.5) * 0.9, 0, 1.6)) & (u > 0.1) & ~((v > x - vee * 0.55) & (v < x + vee * 0.8)) & ~((u < 4.8) & (v < -b['back'] * 0.80))
    g.fill(m * 1.0, BLUEM, shade=1.1, hi=0.45)
    g.paint_flat((m & (v < -b['back'] * 0.40)) * 1.0, BLUEM.shadow)
    piping(g, [at(f, 0.4, x - 2.4), at(f, 4.9, x), at(f, ln - 0.6, x)], 1.1)
    piping(g, [at(f, 0.4, x + 3.2), at(f, 4.9, x)], 1.1)
    for i in range(4):
        button(g, at(f, 6.2 + i * (ln - 7.4) / 3.0, x - 1.0), 0.60)
    ch = catmull([at(f, 9.0, x - 1.0), at(f, 10.8, x - 2.8), at(f, 9.4, x - 4.6)], False, 5)
    g.line(ch, 1.8, BRASSM.shadow)
    g.line(ch, 1.0, BRASSM.light)
    g.commit()
    g = f.cv.group(line_tx=0.8)                                         # the tie, signal red
    q = [at(f, -0.3, x - 1.0), at(f, -0.3, x + 0.9), at(f, 1.4, x + 0.6), at(f, 4.6, x + 0.9), at(f, 5.2, x + 0.1), at(f, 4.6, x - 0.7), at(f, 1.4, x - 0.5)]
    g.fill(g.mask(polys=[q]), REDM, shade=0.3, hi=0.2)
    g.commit()
    badge(f, 6.0, c * 0.86, 0.92 if b['w'] < 1.2 else 1.05)


def cape_coat(f, J_, jm):
    """Oilskin to the hip, wide as a tent, over the long coat."""
    s, b = f.s, f.b
    c, ln = b['chest'], b['torso']
    long_coat(f, BLUEM, 2.6, 1.6)
    dx, dy = f.drag('hem', 1.0)
    g = f.cv.group(occlude=0.35)
    q = lambda v, u: add(add(s.neck_base, mul(s.fwd, v)), mul(s.up, u))
    lo = ln + 1.0
    hem = [add(at(f, lo - 0.5, -b['back'] - 6.4), (dx * 1.1, dy * 0.3)), add(at(f, lo + 1.0, -b['back'] * 0.6), (dx * 0.8, 0)), add(at(f, lo + 1.4, c * 0.4), (dx * 0.6, 0)),
           add(at(f, lo - 0.3, c + 5.6), (dx * 0.7, dy * 0.2))]
    pts = [q(-1.9, 0.9), at(f, 0.9, -b['back'] * 0.86), at(f, ln * 0.5, -b['back'] - 3.0)] + hem + [at(f, ln * 0.5, c + 2.6), at(f, 1.1, c * 0.86), q(1.9, 0.5)]
    m = g.fill(g.mask(polys=[catmull(pts, True, 5)]), YELM, shade=1.25, hi=0.55)
    for i, (t, v) in enumerate(((0.16, -0.62), (0.40, -0.2), (0.62, 0.28), (0.86, 0.7))):
        e = lerp(hem[0], hem[-1], t)
        e = add(e, mul(s.up, -1.0))
        a = at(f, 3.4, c * v)
        g.line([lerp(a, e, 0.12), lerp(a, e, 0.6), e], 1.0, YELM.shadow, 0.95)
        g.line([add(lerp(a, e, 0.45), (0.7, 0)), add(e, (0.8, 0))], 0.9, YELM.light, 0.9)
    g.line([lerp(h, at(f, 4, 0), 0.09) for h in catmull(hem, False, 4)], 0.9, YELM.shadow, 0.95)
    col = [q(-2.3 * b['w'], -0.6), q(-2.0, 1.5), q(0.4, 1.0), q(2.2, 0.8), q(2.9, -1.0), q(0.6, -1.9)]
    g.fill(g.mask(polys=[catmull(col, True, 3)]), YELM, shade=0.4, hi=0.3)
    g.line([q(-2.3, -0.6), q(0.6, -1.9), q(2.9, -1.0)], 1.0, YELM.shadow)
    piping(g, [q(-1.9, 1.25), q(0.4, 0.75), q(2.1, 0.55)], 1.4)
    button(g, q(1.7, -2.0), 0.75)
    g.commit()
    badge(f, 5.8, c * 0.95, 0.95)


def cape_flap(f, steps):
    """The cape falls over the arm down to the elbow; the arm lifts it."""
    def ex(name, cov):
        sd = arm_side(name)
        far = sd == 'f'
        sh, el, wr, r0, r1, r2 = arm_of(f, sd)
        m_ = f._far(YELM, far)
        e = lerp(sh, el, 0.94)
        dn = (0.0, 1.0) if abs(f.s.lean) < 68 else mul(f.s.up, -1)
        g = f.cv.group(occlude=0.0 if far else 0.3)
        pts = ellipse_pts(sh[0], sh[1], r0 + 0.8, r0 + 0.8, 0, 14) + ellipse_pts(e[0], e[1], r1 + 1.1, r1 + 1.1, 0, 14) + [add(lerp(sh, el, 0.62), mul(dn, 4.6)), add(lerp(sh, el, 0.15), mul(dn, 4.0))]
        H = hull(pts)
        g.fill(g.mask(polys=[H]), m_, shade=0.95, hi=0.5)
        g.line([lerp(sh, el, 0.25), add(lerp(sh, el, 0.5), mul(dn, 2.0)), add(lerp(sh, el, 0.6), mul(dn, 4.2))], 1.0, m_.shadow, 0.95)
        g.commit()
    return after(steps, ('arm_n', 'arm_f'), ex)(f)


wear.COATS.update(l_bell=bell_coat, l_swing=swing_jacket, l_vest=vest, l_cape=cape_coat)


# ============================================================================= what hangs on them

def ticket_punch(f, steps):
    """A cream pouch on a strap, and the ticket punch on its chain: at the pouch, or in his hand."""
    s, b = f.s, f.b
    held = s.pose.get('punch')

    def tool(g, T):
        g.fill(g.mask(polys=[seg_quad(T(-2.4, -0.9), T(1.0, -0.2), 0.5, 0.45), seg_quad(T(-2.4, 0.9), T(1.0, 0.2), 0.5, 0.45), [T(0.6, -1.0), T(3.2, -0.9), T(3.4, -0.2), T(1.0, 0.0)],
                             [T(0.6, 1.0), T(3.2, 0.9), T(3.4, 0.3), T(1.0, 0.1)]], circles=[(*T(1.0, 0), 0.8)]), STEEL, shade=0.35, hi=0.25)
        g.dot(*T(1.0, 0), 0.32, STEEL.shadow)

    def pouch():
        d = f.drag('chain', 0.7)
        g = f.cv.group(line_tx=0.8)
        strap = catmull([at(f, 0.6, -b['back'] * 0.10), at(f, 6.0, b['chest'] * 0.02), hp(f, 1.8, -b['hip'] * 0.62)], False, 5)
        g.line(strap, 3.0, CREAMM.ink, clip_to_group=False)
        g.line(strap, 1.9, CREAMM.base, clip_to_group=False)
        g.commit()
        c = add(hp(f, -0.6, -b['hip'] * 0.86), mul(d, 0.4))
        c = (c[0], min(c[1], -4.6))
        T = lambda x, y: add(c, add(mul(s.fwd, x), mul(s.up, -y)))
        g = f.cv.group()
        g.fill(g.mask(polys=[catmull([T(-3.4, -2.4), T(3.2, -2.4), T(3.6, 3.0), T(0, 3.8), T(-3.6, 3.0)], True, 3)]), CREAMM, shade=0.6, hi=0.4)
        g.fill(g.mask(polys=[catmull([T(-3.6, -2.7), T(3.4, -2.7), T(3.4, 0.2), T(0, 1.3), T(-3.5, 0.2)], True, 3)]), CREAMM, shade=0.4, hi=0.3)
        g.line([T(-3.5, 0.3), T(0, 1.4), T(3.4, 0.3)], 0.9, CREAMM.shadow)
        button(g, T(0, 0.4), 0.6)
        g.commit()
        e = s.fist_n if held else add(T(1.6, 6.6), d)
        low = c[1] > -9.0                                               # on the floor the tool lies in the pouch
        if low and not held:
            return
        if not held:
            g = f.cv.group()
            tool(g, lambda x, y: add(e, add(mul((0.18, 0.98), x), mul((-0.98, 0.18), y))))
            g.commit()
        g = f.cv.group(inner_line=False)
        ch = catmull([T(2.0, 1.4), add(lerp(T(2.0, 1.4), e, 0.5), (0.0, 2.6 if held else 0.4)), e], False, 6)
        g.line(ch, 1.8, BRASSM.shadow, clip_to_group=False)
        g.line(ch, 1.0, BRASSM.light, clip_to_group=False)
        g.commit()

    def in_hand():
        d = norm(sub(s.fist_n, s.wr_n))
        n = perp(d)
        c = add(s.fist_n, mul(d, 1.6))
        g = f.cv.group()
        tool(g, lambda x, y: add(c, add(mul(d, x * 1.35), mul(n, y * 1.35))))
        g.commit()
    steps = insert(steps, 'outerwear', 'pouch', pouch)
    if held:
        steps = insert(steps, 'arm_n', 'tool', in_hand, before=True)
    return steps


def satchel(f, steps):
    """The runner's red bag: bangs against her at every step."""
    s, b = f.s, f.b

    def draw():
        d = f.drag('chain', 1.0)
        g = f.cv.group(line_tx=0.8)
        strap = catmull([at(f, 0.5, b['chest'] * 0.30), at(f, 6.0, -b['back'] * 0.05), hp(f, 2.0, -b['hip'] * 1.2)], False, 5)
        g.line(strap, 3.0, REDM.ink, clip_to_group=False)
        g.line(strap, 1.8, REDM.base, clip_to_group=False)
        g.commit()
        c = add(hp(f, 0.2, -b['hip'] * 1.55), mul(d, 0.6))
        T = lambda x, y: add(c, add(mul(s.fwd, x), mul(s.up, -y)))
        g = f.cv.group()
        g.fill(g.mask(polys=[catmull([T(-4.0, -2.6), T(3.6, -2.6), T(3.8, 3.6), T(-4.2, 3.6)], True, 3)]), REDM, shade=0.7, hi=0.4)
        g.fill(g.mask(polys=[catmull([T(-4.2, -2.9), T(3.8, -2.9), T(3.6, 0.6), T(0, 1.4), T(-4.0, 0.6)], True, 3)]), REDM, shade=0.4, hi=0.35)
        g.line([T(-4.0, 0.7), T(0, 1.5), T(3.6, 0.7)], 1.0, REDM.shadow)
        for x in (-2.0, 1.8):
            button(g, T(x, 0.8), 0.55)
        g.commit()
    return insert(steps, 'outerwear', 'satchel', draw)


def whistle(f, steps):
    def draw():
        b, d = f.b, f.drag('chain', 0.6)
        x = b['chest'] * 0.42
        e = add(at(f, 6.6, x + 0.7), d)
        g = f.cv.group(inner_line=False)
        g.line([at(f, -0.2, x - 1.8), e, at(f, -0.2, x + 1.5)], 1.1, WHITEM.base)
        g.commit()
        g = f.cv.group(line_tx=0.7)
        g.fill(g.mask(polys=[[add(e, p) for p in ((-0.6, -0.5), (1.9, -0.5), (1.9, 0.3), (0.4, 0.5))]], circles=[(e[0] - 0.2, e[1] + 0.4, 0.95)]), BRASSM, shade=0.25, hi=0.25)
        g.commit()
    return insert(steps, 'outerwear', 'whistle', draw)


def rolled(f, steps):
    """Trousers rolled twice, bare ankles, canvas shoes: she runs on ties, not on carpets."""
    def ex(name, cov):
        side = leg_parts(f, name)[0]
        hj, kn, an, r0, r1, r2 = leg_of(f, side)
        far = side == 'f'
        sk, pm = f._far(f.L.skin, far), f._far(f.L.pants, far)
        g = f.cv.group()
        a, c = lerp(kn, an, 0.52), lerp(kn, an, 0.98)
        g.fill(g.mask(polys=[seg_quad(a, c, r2 * 0.94, r2 * 0.80)], circles=[(*c, r2 * 0.8)]), sk, shade=0.5, hi=0.25)
        g.commit()
        g = f.cv.group()
        q0, q1 = lerp(kn, an, 0.36), lerp(kn, an, 0.60)
        g.fill(g.mask(polys=[seg_quad(q0, q1, r1 * 1.12, r2 * 1.42)]), Mat(pm.light, pm.base, lerp_c(pm.light, (255, 255, 255), 0.3)), shade=0.4, hi=0.2)
        g.commit()
        g = f.cv.group(inner_line=False)
        f.shoe(g, side)
        g.commit()
    return after(steps, ('leg_f', 'lower'), ex)(f)


def braces(f, steps):
    """Red suspenders over the shirt, brass clips, the badge on the strap."""
    s, b = f.s, f.b

    def draw():
        c, ln, bel = b['chest'], b['torso'], b['belly']
        g = f.cv.group(line_tx=0.8)
        for v0, v1 in ((c * 0.62, c * 0.70 + bel * 0.4), (-b['back'] * 0.34, -b['waist'] * 0.42)):
            pts = catmull([at(f, 0.2, v0 * 0.6), at(f, 5.0, v0 * 1.05), at(f, ln - 1.6, v1)], False, 5)
            g.line(pts, 4.4, REDM.ink, clip_to_group=False)
            g.line(pts, 3.2, REDM.base, clip_to_group=False)
            g.line([add(p, mul(s.fwd, 0.5)) for p in pts], 0.8, REDM.light, clip_to_group=False)
            button(g, pts[-1], 0.75)
        w = [hp(f, 1.2, -b['waist'] - 1), hp(f, 0.9, 0), hp(f, 1.2, b['waist'] + bel + 1), hp(f, 2.8, b['waist'] + bel + 1), hp(f, 2.5, 0), hp(f, 2.8, -b['waist'] - 1)]
        g.commit()
        g = f.cv.group(line_tx=0.8)
        g.fill(g.mask(polys=[w]) * g.mask(polys=[f.torso_points(expand=0.5)]), TANM, shade=0.4, hi=0.2)
        g.commit()
        badge(f, 6.4, c * 0.72, 1.12)
    return insert(steps, 'outerwear', 'braces', draw)


def kerchief(f, steps):
    s, b = f.s, f.b
    boss = f.L.spec['id'] == 'boggs'
    m_ = Mat(hexc('#e9c25c'), hexc('#a06a3a'), hexc('#fff0b0')) if boss else REDM

    def draw():
        w = b['w']
        q = lambda v, u: add(add(s.neck_base, mul(s.fwd, v * w)), mul(s.up, u))
        d = f.drag('hem', 0.5)
        g = f.cv.group(line_tx=0.8)
        for e in ((0.4, -5.0), (2.9, -4.6)):
            t = add(q(*e), d)
            g.fill(g.mask(polys=[[q(1.2, -0.6), q(2.4, -0.8), t]]), m_, shade=0.3, hi=0.2)
        g.fill(g.mask(polys=[catmull([q(-2.2, -0.5), q(-2.0, 1.5), q(0.2, 1.1), q(2.2, 0.9), q(2.7, -0.9), q(0.4, -1.6)], True, 3)]), m_, shade=0.45, hi=0.3)
        for p in (q(-1.2, 0.3), q(0.3, -0.3), q(1.6, 0.1), q(0.9, 0.7)):
            g.dot(*p, 0.32, (255, 250, 236))
        g.commit()
    return insert(steps, 'extras', 'kerchief', draw)


def garters(f, steps):
    def ex(name, cov):
        sh, el, wr, r0, r1, r2 = arm_of(f, arm_side(name))
        far = arm_side(name) == 'f'
        ws.band(f, lerp(sh, el, 0.50), lerp(sh, el, 0.74), r0 * 0.98 + 0.4, r1 + 0.8, f._far(REDM, far), lines=1)
    return after(steps, ('arm_n', 'arm_f'), ex)(f)


def salt(f, steps):
    """Forty-nine years below a salt mountain: it lies on both shoulders and in one eyebrow."""
    s, b = f.s, f.b

    def shoulder(name, cov):
        sh, el, wr, r0, r1, r2 = arm_of(f, 'n')
        g = overlay(f)
        for i, (x, y) in enumerate(((-2.4, -1.7), (-1.3, -2.8), (0.1, -3.2), (1.5, -2.7), (2.5, -1.5), (-0.6, -1.9), (0.9, -1.8), (-1.9, -0.6), (1.7, -0.5), (0.2, -0.7))):
            g.dot(*add(sh, mul(add(mul(s.fwd, x), mul(s.up, -y)), r0 / 4.6)), 0.62 - 0.05 * (i % 4), (255, 255, 255))
            g.dot(*add(sh, mul(add(mul(s.fwd, x + 0.4), mul(s.up, -y - 0.45)), r0 / 4.6)), 0.26, (168, 172, 206))
        g.commit()

    def brow():
        up, tl = {'surprised': (-0.10, 0.0), 'sad': (0.0, -0.10), 'happy': (-0.05, 0.0), 'angry': (0.05, 0.10)}.get(f.s.pose['expr'], (0.0, 0.0))
        m_ = Mat(hexc('#f1edf0'), hexc('#a9a3bc'), (255, 255, 255))
        for x, w, sg in ((0.30, 0.27, 1), (0.82, 0.17, -0.3)):
            g = f.cv.group(line_tx=0.8)
            y = -0.14 + up * 0.5
            pts = [(x - w, y + 0.05 - tl * sg), (x - w * 0.4, y - 0.09), (x + w * 0.5, y - 0.08), (x + w * 1.05, y + 0.05 + tl * sg), (x + w * 0.4, y + 0.05), (x - w * 0.4, y + 0.07)]
            g.fill(g.mask(polys=[f.HP(catmull(pts, True, 4))]), m_, shade=0.03 * f.R, hi=0.0)
            for q in (-0.4, 0.1, 0.6):
                g.line(f.HP([(x + w * q, y + 0.03), (x + w * (q + 0.22), y - 0.05)]), 0.6, m_.shadow, 0.9)
            g.commit()
        for x, y, r in ((0.10, -0.17, 0.085), (0.29, -0.22, 0.052)):   # one grain, and a smaller one that keeps it company
            c, r = f.H((x, y + up)), r * f.R
            g = f.cv.group(line_tx=0.7)
            g.fill(g.mask(polys=[[add(c, (-r, -r * 0.2)), add(c, (-r * 0.1, -r)), add(c, (r, -r * 0.3)), add(c, (r * 0.8, r * 0.7)), add(c, (-r * 0.6, r * 0.8))]]), Mat((214, 236, 255), (120, 160, 220), (255, 255, 255)), shade=r * 0.5, hi=r * 0.4)
            g.commit()
    steps = after(steps, 'arm_n', shoulder)(f)
    if f.portrait:
        f.brows = lambda g, e: None
        steps = insert(steps, 'head', 'grain', brow)
    return steps


# ============================================================================= luggage

def trunk(f, c, w, h, ang=0.0, kind=0, wb=False, label=True):
    """Seen from the side: a lid, two straps, brass corners, a label from a journey nobody has made. c = middle of the lower edge."""
    a = math.radians(ang)
    T = lambda x, y: add(c, rot((x, y), a))
    m_ = TRUNKS[kind % 3]
    g = f.cv.group()
    g.fill(g.mask(polys=[catmull([T(-w / 2, -0.3), T(-w / 2, -h + 0.8), T(-w / 2 + 0.8, -h), T(w / 2 - 0.8, -h), T(w / 2, -h + 0.8), T(w / 2, -0.3), T(w / 2 - 0.4, 0), T(-w / 2 + 0.4, 0)], True, 2)]), m_, shade=1.0, hi=0.6)
    y = -h * 0.72
    g.line([T(-w, y), T(w, y)], 1.4, m_.ink)
    g.line([T(-w, y + 0.75), T(w, y + 0.75)], 0.8, m_.light)
    for x in (-w * 0.27, w * 0.27):
        q = [T(x - 0.8, 0.5), T(x + 0.8, 0.5), T(x + 0.8, -h - 0.5), T(x - 0.8, -h - 0.5)]
        g.fill(g.mask(polys=[q]) * (g.img_a > 0.5), TANM, shade=0.35, hi=0.2)
        g.fill(g.mask(polys=[[T(x - 1.1, y - 0.9), T(x + 1.1, y - 0.9), T(x + 1.1, y + 1.0), T(x - 1.1, y + 1.0)]]), BRASSM, shade=0.3, hi=0.2)
    for sx in (-1, 1):
        for y0, y1 in ((0.2, -1.9), (-h - 0.2, -h + 1.9)):
            g.fill(g.mask(polys=[[T(sx * w / 2 + sx * 0.3, y0), T(sx * w / 2 + sx * 0.3, y1), T(sx * (w / 2 - 1.9), y0)]]) * (g.img_a > 0.5), BRASSM, shade=0.2, hi=0.0)
    r, d = rot((1, 0), a), rot((0, 1), a)
    if wb:
        text(g, T(0, -h * 0.34), r, d, min(5.0, h * 0.38), 'W', (252, 250, 244), 1.7)      # for Wendell: a letter that is the same from both sides
    elif label:
        q = [T(-2.3, -h * 0.52), T(2.1, -h * 0.56), T(2.2, -h * 0.18), T(-2.2, -h * 0.14)]
        g.fill(g.mask(polys=[q]), CREAMM, shade=0.25, hi=0.0)
        g.line([T(-1.5, -h * 0.42), T(1.4, -h * 0.44)], 0.8, REDM.base)
        g.line([T(-1.5, -h * 0.28), T(0.6, -h * 0.30)], 0.8, BLUEM.base)
    g.commit()


def frame(f, steps):
    """The porter's back frame of ash, two trunks strapped to it: he is a wardrobe from behind."""
    s, b = f.s, f.b
    p = s.pose
    n = p.get('load', 0 if f.portrait else 2)
    if p.get('over'):
        def over():
            c = lerp(s.fist_n, s.fist_f, 0.5)
            trunk(f, add(c, (0.0, -1.0)), 17.0, 14.0, p.get('over_ang', 0.0), 1)
        steps = insert(steps, 'arm_n' if not p['near_arm_back'] else 'head', 'over', over, before=True)
    if n == 'floor':
        return [('trunks', lambda: (trunk(f, (31.0, -1.5), 19.0, 13.0, 0.0, 0), trunk(f, (30.4, -14.6), 16.0, 12.5, -5.0, 1)))] + steps
    if not n:
        return steps
    bk = b['back']
    T = lambda u, v: at(f, u, v - bk)

    def back():
        a = math.degrees(math.atan2(s.fwd[1], s.fwd[0]))
        ln = b['torso']
        g = f.cv.group()
        for x in (-1.4,):                                               # the post against his back, the ledge below, the horns above
            g.fill(g.mask(polys=[seg_quad(T(ln + 1.6, x), T(-13.0, x - 0.4), 0.85, 0.75)]), WOODM, shade=0.4, hi=0.3)
        g.fill(g.mask(polys=[seg_quad(T(ln + 1.0, 0.0), T(ln + 1.0, -14.0), 0.85, 0.75)]), WOODM, shade=0.4, hi=0.3)
        g.commit()
        trunk(f, T(ln + 0.3, -7.9), 12.0, 15.0, a, 0)
        if n > 1:
            trunk(f, T(ln - 14.9, -7.4), 11.0, 12.6, a - 4.0, 1)
        g = f.cv.group(line_tx=0.8)
        rope = [T(ln - 7.0, -14.4), T(ln - 6.4, -8.0), T(ln - 7.2, -1.0)]
        g.line(catmull(rope, False, 4), 2.6, CREAMM.ink, clip_to_group=False)
        g.line(catmull(rope, False, 4), 1.6, CREAMM.base, clip_to_group=False)
        g.commit()

    def straps():
        c = b['chest']
        g = f.cv.group(line_tx=0.8)
        pts = catmull([at(f, 0.0, -bk * 0.55), at(f, 0.6, c * 0.06), at(f, 4.0, c * 0.30), at(f, 8.6, -c * 0.06), at(f, 10.6, -bk * 0.9)], False, 6)
        g.line(pts, 5.0, TANM.ink, clip_to_group=False)
        g.line(pts, 3.6, TANM.base, clip_to_group=False)
        g.line(pts[2:14], 0.9, TANM.light, clip_to_group=False)
        g.commit()
    return [('trunks', back)] + insert(steps, 'extras', 'straps', straps)


def luggage(f, steps):
    """Boggs's own trunks, a W in white paint: before him, or under him with a cup of tea."""
    s, p = f.s, f.s.pose
    n = p.get('loaded', 0)
    if n:
        def pile():
            c = add(lerp(s.fist_n, s.fist_f, 0.5), (6.6, 1.6))
            for i in range(n):
                trunk(f, add(c, (-0.5 * i + (0.8 if i == 1 else 0.0), -13.4 * i)), 19.0 - 1.2 * i, 13.2, (-1.0, 2.0, -3.5)[i] * (1 if n > 1 else 0), (0, 1, 2)[i], wb=True)
        steps = insert(steps, 'arm_n', 'pile', pile, before=True)
    if p.get('seat_trunk'):
        steps = [('seat', lambda: trunk(f, (s.hip[0] - 0.6, 0.0), 13.6, 14.0, 0.0, 0, wb=True))] + steps
    if p.get('cup') is not None:
        steps = insert(steps, 'arm_n', 'cup', lambda: _cup(f, lerp(s.fist_n, s.fist_f, 0.5), big=True), before=True)
    return steps


def hatbox(f, c, w, h, ang, kind, lid=True):
    a = math.radians(ang)
    T = lambda x, y: add(c, rot((x, y), a))
    m_, k_ = PASTEL[kind % 4], PASTEL[(kind + 2) % 4]
    g = f.cv.group()
    g.fill(g.mask(polys=[[T(-w / 2, -h), T(-w / 2, -0.5)] + [T(x, 0.6 * math.cos(x / w * math.pi) - 0.1) for x in np.linspace(-w / 2, w / 2, 9)] + [T(w / 2, -0.5), T(w / 2, -h)]]), m_, shade=0.9, hi=0.5)
    for x in np.linspace(-w * 0.36, w * 0.36, 4):
        g.line([T(x, -h), T(x, 0.6)], 1.5, k_.base, 0.95)
    g.commit()
    if lid:
        g = f.cv.group()
        g.fill(g.mask(polys=[[T(-w / 2 - 0.7, -h - 1.6), T(-w / 2 - 0.7, -h + 0.9)] + [T(x, -h + 0.9 + 0.7 * math.cos(x / w * 2.8)) for x in np.linspace(-w / 2 - 0.7, w / 2 + 0.7, 9)]
                             + [T(w / 2 + 0.7, -h + 0.9), T(w / 2 + 0.7, -h - 1.6)], [T(*q) for q in ellipse_pts(0, -h - 1.6, w / 2 + 0.7, 0.9, 0, 24)]]), k_, shade=0.5, hi=0.4)
        g.line([T(-w / 2, -h - 1.3), T(0, -h - 0.7), T(w / 2, -h - 1.3)], 0.8, k_.shadow)
        g.commit()


def tower(f, steps):
    n = f.s.pose.get('tower', 0)
    if not n:
        return steps

    def draw():
        s = f.s
        c, a = add(lerp(s.fist_n, s.fist_f, 0.5), (3.6, -1.2)), s.pose.get('tower_ang', 4.0)
        for i in range(n):
            hatbox(f, c, 13.0 - 1.4 * i, 7.8, a * (i + 0.6), i)
            c = add(c, rot((0.5 * (-1) ** i, -9.6), math.radians(a * (i + 0.6))))
        g = f.cv.group()                                                # a ribbon round everything, tied on top
        t = add(c, (0.0, -0.4))
        for sg in (-1, 1):
            g.fill(g.mask(polys=[catmull([t, add(t, (sg * 2.6, -2.0)), add(t, (sg * 3.2, -0.4)), add(t, (sg * 1.6, 0.4))], True, 4)]), REDM, shade=0.3, hi=0.25)
        g.commit()
    return insert(steps, 'arm_n', 'tower', draw, before=True)


def blind(f, steps):
    """A hatbox has come down over his cap as far as the nose."""
    k = f.s.pose.get('blind')
    if k is None:
        return steps

    def draw():
        a = math.radians(k)
        T = lambda x, y: f.H(add((0.04, 0.34), rot((x, y), a)))
        m_, k_ = PASTEL[0], PASTEL[2]
        g = f.cv.group()
        g.fill(g.mask(polys=[[T(-1.30, -1.66), T(-1.30, -0.06)] + [T(x, 0.12 * math.cos(x * 1.2)) for x in np.linspace(-1.3, 1.3, 9)] + [T(1.30, -0.06), T(1.30, -1.66)],
                             [T(*q) for q in ellipse_pts(0, -1.66, 1.30, 0.16, 0, 24)]]), m_, shade=1.0, hi=0.6)
        for x in np.linspace(-0.92, 0.92, 4):
            g.line([T(x, -1.7), T(x, 0.12)], 1.7, k_.base)
        g.line([T(*q) for q in ellipse_pts(0, -1.62, 1.16, 0.10, 0, 24)], 0.8, m_.shadow, closed=True)
        g.line([T(x, 0.12 * math.cos(x * 1.2) - 0.10) for x in np.linspace(-1.3, 1.3, 9)], 1.5, k_.base)
        g.commit()
    return insert(steps, 'head', 'blind', draw)


# ============================================================================= the barrier

def lantern(f, c, k=1.0, lens='#ffb43a', ang=0.0):
    """A small box lamp; c = middle of its foot."""
    a = math.radians(ang)
    T = lambda x, y: add(c, rot((x * k, y * k), a))
    lm = Mat(hexc(lens), lerp_c(hexc(lens), (110, 30, 60), 0.45), (255, 244, 214))
    g = f.cv.group()
    h = catmull([T(-1.3, -5.4), T(-1.2, -7.4), T(1.2, -7.4), T(1.3, -5.4)], False, 5)
    g.line(h, 2.4, IRON.ink, clip_to_group=False)
    g.line(h, 1.2, IRON.light, clip_to_group=False)
    g.fill(g.mask(polys=[[T(-2.1, 0), T(-1.9, -4.4), T(1.9, -4.4), T(2.1, 0)], [T(-2.4, -4.2), T(-1.0, -5.9), T(1.0, -5.9), T(2.4, -4.2)]]), IRON, shade=0.35, hi=0.25)
    g.fill(g.mask(circles=[(*T(0.2, -2.3), 1.55 * k)]), lm, shade=0.35, hi=0.4)
    g.dot(*T(-0.2, -2.8), 0.55 * k, (255, 252, 236))
    g.commit()


def plank(f, a, c, r0, r1, n=9):
    """A board from a to c, painted red and white on the slant."""
    d = norm(sub(c, a))
    nn = perp(d)
    if nn[1] < 0:
        nn = mul(nn, -1)
    L = math.dist(a, c)
    g = f.cv.group()
    m = g.fill(g.mask(polys=[[add(a, mul(nn, -r0)), add(c, mul(nn, -r1)), add(c, mul(nn, r1)), add(a, mul(nn, r0))]]), WHITEM, shade=0.7, hi=0.0)
    for i in range(-1, n + 1, 2):
        x0, x1 = (i + 0.1) * L / n, (i + 1.1) * L / n
        q = [add(add(a, mul(d, x0 + 1.6)), mul(nn, -9)), add(add(a, mul(d, x1 + 1.6)), mul(nn, -9)), add(add(a, mul(d, x1 - 1.6)), mul(nn, 9)), add(add(a, mul(d, x0 - 1.6)), mul(nn, 9))]
        z = g.mask(polys=[q]) * m
        ws.tint(g.img_col, z > 0.5, WHITEM.base, REDM.base)
    g.commit()


def wait(f, c, k=1.0, hooks=0.0):
    """An upright plate, the letters one below the other: his picture is turned round when he looks to the left, and so it can be read
    from both sides. c = its middle; hooks = so far up reach the two rings it hangs from."""
    g = f.cv.group()
    q = lambda x, y: add(c, (x * k, y * k))
    for x in (-1.7, 1.7) if hooks else ():
        g.line([q(x, -9.0 - hooks), q(x, -8.6)], 1.3, IRON.ink, clip_to_group=False)
    g.fill(g.mask(polys=[[q(-3.0, -9.0), q(3.0, -9.0), q(3.0, 9.0), q(-3.0, 9.0)]]), Mat(hexc('#2b3a72'), hexc('#1c2650'), hexc('#5a70b0')), shade=0.3, hi=0.2)
    for i, ch in enumerate('WAIT'):
        text(g, q(0.0, -6.3 + 4.2 * i), (1.0, 0.0), (0.0, 1.0), 3.3 * k, ch, (255, 252, 240), 1.5)
    g.commit()


def barrier(f, steps):
    """44 long. Under the far arm it makes a gate of him; before him it is one."""
    s, b = f.s, f.b
    G = s.pose.get('gate')
    if G is None or f.portrait:
        return steps
    if G == 'far':
        def bar():
            a = math.radians(s.pose.get('gate_ang', -3.0))
            d = (math.cos(a), math.sin(a))
            c = add(s.fist_f, mul(d, 1.5))
            plank(f, add(c, mul(d, -21.0)), add(c, mul(d, 21.0)), 2.5, 2.7)
            e = add(c, mul(d, 14.6))
            wait(f, add(e, (0.0, 12.6)), hooks=1.6)
            lantern(f, add(add(c, mul(d, 17.4)), (0.0, -2.4)), 0.92, ang=math.degrees(a))
        out = [('gate', bar)] + [x for x in steps if x[0] != 'arm_f']
        arm = [x for x in steps if x[0] == 'arm_f']
        return out[:1] + arm + out[1:]
    if G in ('back', 'floor'):
        def slung():
            if G == 'floor':
                plank(f, (-19.0, -6.0), (23.0, -5.0), 2.6, 2.6)
                return
            a, c = at(f, b['torso'] + 5.0, -b['back'] - 0.5), at(f, -14.0, -b['back'] - 4.6)
            plank(f, a, c, 2.6, 2.6)
        return [('gate', slung)] + steps
    x, lift = G

    def stood():
        y = -lift
        sl = 0.10
        q = lambda dx, up: (x + dx, y - up - dx * sl)
        for dx in (-8.2, 8.6):                                          # two feet each, spread
            g = f.cv.group()
            for e in (-3.0, 2.6):
                g.fill(g.mask(polys=[seg_quad(q(dx + e, -dx * sl), q(dx + e * 0.12, 27.0), 0.85, 0.75)]), WOODM, shade=0.4, hi=0.3)
            g.commit()
        plank(f, q(-11.5, 13.0), q(11.5, 13.0), 2.7, 2.4, 7)
        plank(f, q(-11.5, 26.0), q(11.5, 26.0), 3.1, 2.8, 7)
        wait(f, q(0.0, 19.6), 1.1)
        lantern(f, q(8.0, 28.6), 1.0)
    return insert(steps, 'arm_n', 'gate', stood, before=True)


# ============================================================================= the pole and the lamp

POLE = 55.0


def pole(f, steps):
    s, p = f.s, f.s.pose
    sd = p.get('pole')
    if not sd or f.portrait:
        return steps
    ang = p.get('pole_ang', p['wang'] if sd == 'n' else -89.0)
    hand = s.fist_n if sd == 'n' else s.fist_f
    grip = p.get('grip', 25.0)
    a = math.radians(ang)
    d = (math.cos(a), math.sin(a))
    n = perp(d)
    T = lambda x, y: add(hand, add(mul(d, x), mul(n, y)))
    mine = f.L.spec['id'] == 'reed'
    lens = Mat(hexc('#fff0b8'), hexc('#d8a860'), (255, 255, 255)) if mine else Mat(hexc('#ff4a38'), hexc('#a81e3e'), hexc('#ffb09a'))

    def draw():
        tip = POLE - grip
        g = f.cv.group()
        g.fill(g.mask(polys=[seg_quad(T(-grip, 0), T(tip - 5.0, 0), 0.85, 0.72)]), WOODM, shade=0.4, hi=0.3)
        for x in (-grip + 1.2, tip - 9.0):
            g.fill(g.mask(polys=[seg_quad(T(x - 1.2, 0), T(x + 1.2, 0), 1.05, 1.0)]), BRASSM, shade=0.4, hi=0.3)
        g.commit()
        if p.get('lit'):                                                # she holds it up: everybody has seen it
            c = T(tip - 2.6, 1.0)
            g = f.cv.group(inner_line=False)
            for i in range(10):
                t = 2 * math.pi * (i + 0.5 * (p['lit'] > 1)) / 10
                e = (math.cos(t), math.sin(t))
                g.fill(g.mask(polys=[seg_quad(add(c, mul(e, 6.4)), add(c, mul(e, 9.6 if i % 2 else 11.4)), 0.7, 0.35)]), Mat(hexc('#ffe79a'), hexc('#ffd05a'), (255, 252, 220)), flat=True)
            g.commit()
        g = f.cv.group()                                                # the lamp: roof, box, a round glass that looks forward
        ring = catmull([T(tip + 0.6, -1.2), T(tip + 2.6, -0.9), T(tip + 2.6, 0.9), T(tip + 0.6, 1.2)], False, 4)
        g.line(ring, 2.4, IRON.ink, clip_to_group=False)
        g.line(ring, 1.2, IRON.light, clip_to_group=False)
        g.fill(g.mask(polys=[[T(tip - 6.4, -2.7), T(tip - 6.4, 2.9), T(tip - 0.8, 2.7), T(tip - 0.8, -2.5)], [T(tip - 1.0, -3.3), T(tip - 1.0, 3.5), T(tip + 1.0, 1.4), T(tip + 1.0, -1.3)]]), IRON, shade=0.5, hi=0.35)
        g.commit()
        g = f.cv.group()
        c = T(tip - 3.5, 0.7)
        g.fill(g.mask(circles=[(*c, 2.35)]), BRASSM, shade=0.3, hi=0.25)
        g.fill(g.mask(circles=[(*c, 1.8)]), lens, shade=0.4, hi=0.4)
        g.dot(c[0] - 0.55, c[1] - 0.6, 0.6, (255, 250, 238))
        g.commit()
    if p.get('weapon_behind'):
        return [('pole', draw)] + steps
    return insert(steps, 'arm_' + sd, 'pole', draw, before=True)


def drops(f, steps):
    """Three drops of glass in one ear: red, amber, green."""
    def draw():
        g = f.cv.group(line_tx=0.6)
        sw = f.drag_local('chain', 0.4)
        for i, col in enumerate(('#e8412e', '#f4b32c', '#3fb863')):
            x, y = -0.30 + sw[0] * (i + 1) * 0.3, 0.48 + 0.155 * i
            c = f.H((x, y))
            m_ = hexc(col)
            g.fill(g.mask(circles=[(*c, 0.092 * f.R)]), Mat(m_, lerp_c(m_, (60, 10, 60), 0.4), (255, 255, 255)), shade=0.02 * f.R, hi=0.02 * f.R)
        g.commit()
    return insert(steps, 'head', 'drops', draw)


def wade(f, steps):
    """The legs end at the water: everything below it is taken away when the figure is finished, a rim of foam lies on the line."""
    h = f.s.pose.get('wade')
    if h is None:
        return steps
    cv, s = f.cv, f.s
    done = cv.finish

    def finish(**kw):
        done(**kw)
        X, Y = xy(cv)
        ph = f.s.pose.get('wade_ph', 0.0)
        ln = -h + 0.35 * np.sin(X * 0.9 + ph * 6.28)
        cv.a[Y > ln] = 0
        for i, kn in enumerate((s.knee_f, s.knee_n)):
            an = s.ank_f if i == 0 else s.ank_n
            t = min(1.0, max(0.0, (-h - kn[1]) / max(an[1] - kn[1], 0.1)))
            cx = lerp(kn, an, t)[0]
            for r, w, al in ((4.2, 0.42, 1.0), (6.6 + ph * 1.2, 0.30, 0.85)):
                e = np.abs(np.sqrt(((X - cx) / r) ** 2 + ((Y + h) / (r * 0.26)) ** 2) - 1.0) * r * 0.26
                z = (e < w) & (Y + h > -0.35)
                cv.a[z] = al
                cv.col[z] = np.array((0.80, 0.96, 0.92), np.float32) if al == 1.0 else np.array((0.50, 0.80, 0.80), np.float32)
    cv.finish = finish
    return steps


# ============================================================================= tea

def _cup(f, c, big=False, steam=True, tea=1.0):
    k = 1.25 if big else 1.0
    T = lambda x, y: add(c, (x * k, y * k))
    g = f.cv.group()
    if not big:
        g.fill(g.mask(polys=[ellipse_pts(*T(0.2, 0.0), 3.5, 0.95, 0, 26)]), WHITEM, shade=0.35, hi=0.2)
        g.line(ellipse_pts(*T(0.2, -0.1), 2.8, 0.55, 0, 24), 0.7, BLUEM.base, closed=True)
    g.commit()
    g = f.cv.group()
    h = catmull([T(1.6, -2.6), T(3.0, -2.6), T(2.7, -1.0), T(1.2, -0.8)], False, 5)
    g.line(h, 2.6, WHITEM.ink, clip_to_group=False)
    g.line(h, 1.4, WHITEM.base, clip_to_group=False)
    g.fill(g.mask(polys=[catmull([T(-2.0, -3.4), T(2.0, -3.4), T(1.7, -1.2), T(0.8, -0.2), T(-0.8, -0.2), T(-1.7, -1.2)], True, 4)]), WHITEM, shade=0.4, hi=0.25)
    g.line([T(-1.9, -1.9), T(0, -1.6), T(1.9, -1.9)], 1.3, BLUEM.base)
    if tea > 0:
        g.paint_flat(g.mask(polys=[ellipse_pts(*T(0, -3.3), 1.7 * k, 0.42 * k, 0, 20)]), hexc('#a4562e'))
    g.commit()
    if steam:
        g = f.cv.group(inner_line=False)
        for x, y in ((-0.7, 0.0), (0.9, -0.8)):
            g.line(catmull([T(x, y - 4.6), T(x + 0.8, y - 5.9), T(x - 0.3, y - 7.2), T(x + 0.5, y - 8.4)], False, 4), 1.4, (236, 236, 248), 0.9, clip_to_group=False)
        g.commit()


def _pot(f, c, ang):
    """The big enamel pot: cream, a blue rim, a dent for every year."""
    a = math.radians(ang)
    T = lambda x, y: add(c, rot((x * 0.76, y * 0.76), a))
    g = f.cv.group()
    sp = [T(3.4, 0.6), T(6.0, -0.4), T(7.2, -3.6), T(8.6, -4.6), T(9.4, -4.0), T(8.2, -2.4), T(7.4, 1.4), T(4.0, 3.2)]
    g.fill(g.mask(polys=[catmull(sp, True, 4)]), CREAMM, shade=0.4, hi=0.3)
    g.commit()
    g = f.cv.group()
    g.fill(g.mask(polys=[catmull([T(-3.6, -3.8), T(3.6, -3.8), T(4.9, 0.2), T(4.0, 4.0), T(-4.0, 4.0), T(-4.9, 0.2)], True, 5)]), CREAMM, shade=0.8, hi=0.5)
    g.line([T(-4.2, 3.6), T(4.2, 3.6)], 1.5, BLUEM.base)
    g.fill(g.mask(polys=[catmull([T(-3.8, -3.6), T(-2.0, -5.4), T(2.0, -5.4), T(3.8, -3.6), T(0, -3.0)], True, 4)]), BLUEM, shade=0.4, hi=0.3)
    g.dot(*T(0, -5.8), 0.85, BRASSM.shadow)
    g.dot(*T(-0.1, -5.9), 0.6, BRASSM.base)
    g.commit()
    g = f.cv.group()
    h = catmull([T(-3.6, -3.0), T(-7.0, -3.4), T(-7.6, 0.6), T(-4.4, 2.2)], False, 5)
    g.line(h, 3.4, BLUEM.ink, clip_to_group=False)
    g.line(h, 2.1, BLUEM.base, clip_to_group=False)
    g.commit()
    return T(9.0, -4.2)


def tea(f, steps):
    s, p = f.s, f.s.pose
    if p.get('cup') is not None:
        steps = insert(steps, 'arm_f' if p.get('cup_far') else 'arm_n', 'cup',
                       lambda: _cup(f, add(s.fist_f if p.get('cup_far') else s.fist_n, (1.3, -1.6)), steam=p['cup'] > 0.5, tea=p['cup']), before=not p.get('cup_far'))
    if p.get('pot') is not None:
        def pot():
            a = math.radians(p['pot'])
            spout = _pot(f, add(s.fist_f, rot((5.8, 0.8), a)), p['pot'])
            if p.get('stream'):
                c = add(s.fist_n, (1.3, -5.2))
                g = f.cv.group(line_tx=0.6)
                q = catmull([spout, add(lerp(spout, c, 0.35), (0.9, -0.2)), c], False, 6)
                g.line(q, 2.6, hexc('#6a2c28'), clip_to_group=False)
                g.line(q, 1.5, hexc('#c8743a'), clip_to_group=False)
                g.commit()
        steps = insert(steps, 'arm_f', 'pot', pot, before=True)     # in the far hand: her face stays before it
    return steps


def bib_number(f, steps):
    def strands():
        g = overlay(f)
        hm = f.L.hair
        for ln in ([(-0.86, -0.30), (-0.30, -0.78), (0.40, -0.84)], [(-0.78, -0.02), (-0.36, -0.52), (0.30, -0.66)], [(-0.60, 0.24), (-0.40, -0.16), (-0.24, -0.40)]):
            g.line(f.HP(catmull(ln, False, 5)), 0.8, hm.shadow, 0.95)
        g.line(f.HP([(-1.02, -0.86), (-0.62, -0.62)]), 1.6, BLUEM.base)                      # one hairpin, coat blue
        g.commit()
    steps = insert(steps, 'head', 'strands', strands)
    return insert(steps, 'outerwear', 'number', lambda: badge(f, 4.6, f.b['chest'] * 0.72, 0.9))


wear.WEAR.update(line=line, l_age=age, l_whiskers=whiskers, l_walrus=lambda f, st: whiskers(f, st, 1.22, Mat(hexc('#f1edf0'), hexc('#a9a3bc'), (255, 255, 255))), l_stripe=wd.stripe(RED), l_cuffs=cuffs, l_darn=darn,
                 l_punch=ticket_punch, l_satchel=satchel, l_whistle=whistle, l_rolled=rolled, l_braces=braces, l_kerchief=kerchief, l_garters=garters, l_salt=salt, l_frame=frame,
                 l_luggage=luggage, l_tower=tower, l_blind=blind, l_gate=barrier, l_pole=pole, l_capeflap=cape_flap, l_drops=drops, l_wade=wade, l_tea=tea, l_bibnumber=bib_number)


# ============================================================================= poses

PEACE = ('stand', 'attention', 'bow', 'look_up', 'cap_off', 'victory', 'watch', 'sit_wall', 'salute', 'cap_fix', 'sleep', 'sit', 'talk', 'wipe', 'sit_tea', 'blind', 'lift', 'loaded1', 'loaded2', 'loaded3')
HOLD = dict(hf_at=('hip', -1.05, 2.0), hand_f='relax', eb_f='back')     # the other hand is behind the back, where it belongs


def put(A, names, **kw):
    for n in names:
        if n in A:
            A[n] = dict(A[n], frames=[dict(p, **kw) for p in A[n]['frames']])
    return A


def each(A, name, *kws):
    A[name] = dict(A[name], frames=[dict(p, **(kws[min(i, len(kws) - 1)])) for i, p in enumerate(A[name]['frames'])])


def manners(A, who, far=None):
    """What all of them have learned: stand, attention, bow, cap_off, watch, sit_wall, salute, cap_fix, sleep, sit. far: what the far hand does meanwhile."""
    A = wd.staff(who)(A)
    fr = far or {}
    hold = dict(HOLD, **fr)
    A['stand'] = seqs([dict(A['stand']['frames'][0], expr='composed', **fr), dict(A['stand']['frames'][2], expr='composed', **fr)], seq=[0, 0, 0, 1, 1, 1], fps=4)
    a = A['attention']['frames']
    A['attention'] = seqs([dict(a[0], **fr), dict(a[1], **fr)], seq=[0, 1], loop_from=1, fps=5)
    A['look_up'] = dict(A['look_up'], frames=[dict(p, **fr) for p in A['look_up']['frames']])
    A['cap_off'] = dict(A['cap_off'], frames=[dict(p, bounds=(-30.0, -72.0, 34.0, 9.0), **fr) for p in A['cap_off']['frames']])

    def w(x, y, **kw):
        return S(**dict(dict(FEET, hip=(-0.2, -17.8), lean=2.0, tilt=9.0, hn=(x, y), hand_n='relax', eb_n='down', fist_ang_n=-24.0, look=(1.0, 0.8), expr='composed'), **dict(hold, **kw)))
    A['watch'] = seqs([w(7.6, -21.6, tilt=5.0, watch=0.0), w(10.6, -28.0, watch=1.0), w(10.4, -27.6, watch=1.0, tilt=-3.0, look=(1.0, -0.1), expr='wry')], seq=[0, 1, 1, 1, 1, 2, 2, 1, 1], loop_from=1, fps=4)

    def c(at_, **kw):
        return S(**dict(dict(HEELS, hip=(-0.2, -18.1), lean=0.0, tilt=-4.0, hn_at=at_, hand_n='two', eb_n='down', fist_ang_n=-128.0, expr='composed', look=(1.0, -0.1)), **dict(hold, **kw)))
    brim = (1.72, 0.02)
    A['salute'] = dict(frames=[c(('chest', 1.0, 9.0), hand_n='relax', fist_ang_n=-60.0), c(('head', *brim), tilt=-6.0), c(('head', brim[0] - 0.04, brim[1] - 0.02), tilt=-1.0, expr='smile')], seq=[0, 1, 1, 2], fps=8,
                       loop=False, vel=ws.STILL, drag=0.4)
    b2 = dict(hand_n='relax', hand_f='relax', eb_n='down', eb_f='down', fist_ang_n=-100.0, fist_ang_f=-70.0)

    def x(n, m, **kw):
        return S(**dict(dict(FEET, hip=(-0.2, -17.9), lean=0.0, tilt=0.0, hn_at=('head', *n), hf_at=('head', *m), far_arm_front=True, expr='busy', look=(0.8, -0.8), **b2), **kw))
    A['cap_fix'] = dict(frames=[x((-0.30, 0.60), (1.46, 0.50), cap_at=(0.10, 0.10, 15.0), tilt=4.0), x((-0.34, 0.12), (1.52, 0.0), cap_at=(0.0, -0.12, -7.0), tilt=-3.0),
                                x((-0.36, 0.22), (1.50, 0.10), tilt=-2.0, expr='smile', look=(1.0, 0.0))], seq=[0, 0, 1, 2], fps=6, loop=False, vel=ws.STILL, drag=0.4)

    def floor(k, **kw):
        return S(**dict(dict(hip=(-5.4, -4.2), lean=-8.0 + 1.6 * k, tilt=7.0 - 2.0 * k, fn=(12.4, -0.8), ff=(10.6, -0.8), lift_n=True, lift_f=True, toe_n=-64.0, toe_f=-54.0, hn_at=('thigh_n', 0.60, 1.0),
                             hf_at=('thigh_f', 0.66, 1.2), hand_n='open', hand_f='open', eb_n='back', eb_f='back', expr='tired' if k < 0.5 else 'breath', cap_at=(0.03, 0.05, 6.0)), **kw))
    A['sit_wall'] = seqs([floor(0.0), floor(1.0)], seq=[0, 0, 1, 1], fps=3)

    def sit(k, **kw):
        return S(**dict(dict(seat=14.0, hip=(-3.0, 0.0), lean=3.0 - 1.0 * k, tilt=-1.0 + 1.0 * k, fn=(7.4, 0.0), ff=(9.6, 0.0), hn_at=('thigh_n', 0.80, 0.7), hf_at=('thigh_f', 0.86, 0.7), hand_n='relax', hand_f='relax',
                             eb_n='back', eb_f='back', head=(0.0, -0.3 * k), expr='composed'), **kw))
    A['sit'] = seqs([sit(0.0), sit(1.0)], seq=[0, 0, 0, 1, 1, 1], fps=4)
    A['sleep'] = seqs([sit(0.0, lean=3.0, tilt=21.0, expr='bliss', cap_at=(0.16, 0.30, 12.0), hn_at=('thigh_n', 0.42, 1.6), hf_at=('thigh_n', 0.52, 2.2)),
                       sit(0.0, lean=1.4, tilt=17.0, head=(0.0, -0.5), expr='bliss', cap_at=(0.16, 0.28, 11.0), hn_at=('thigh_n', 0.42, 1.8), hf_at=('thigh_n', 0.52, 2.4))], seq=[0, 0, 0, 1, 1, 1], fps=3)
    A['victory'] = dict(A['salute'], frames=[dict(p) for p in A['salute']['frames']])
    # and in a fight: the first blow asks for the way with two fingers, the second with an open hand
    for n, kind in (('punch_a', 'two'), ('punch_b', 'open')):
        k = A[n].get('contact', 1)
        A[n] = dict(A[n], frames=[dict(p, **{'hand_n' if p['hn'][0] > p['hf'][0] else 'hand_f': kind}) if i == k else p for i, p in enumerate(A[n]['frames'])])
    return A


def aloft(A, body, scale=1.0):
    """What they carry over the head lies above the cap: the hands left and right of it, the face free."""
    b = rig.body_for(dict(body=body, boss_scale=scale))
    R = b['R']
    for name, few in (('carry', 9), ('carry_walk', 9), ('throw', 2)):
        fr = list(A[name]['frames'])
        for i, p in enumerate(fr[:few]):
            h = rig.solve(p, b).head_c
            top = h[1] - 1.5 * R
            fr[i] = dict(p, hf_at=('abs', h[0] + 1.95 * R, h[1] - 0.95 * R), hn_at=('abs', h[0] - 1.95 * R, h[1] - 1.0 * R), eb_n='down', eb_f='down', hand_n='open', hand_f='open', fist_ang_n=-84.0, fist_ang_f=-96.0, twist=0.7,
                         near_arm_back=False, far_arm_front=False, act=True, carry_pt=(h[0], top))
        A[name] = dict(A[name], frames=fr)
    return A


def sheet_of_paper(body, fn, scale=1.0):
    """Room on the paper for caps, trunks, poles and planks: the frame is cut to the figure afterwards."""
    def go(A):
        A, b = fn(A) or A, rig.body_for(dict(body=body, boss_scale=scale))
        for name, an in list(A.items()):
            fr = []
            for p in an['frames']:
                s = rig.solve(p, b)
                xs, ys = zip(s.head_c, s.hip, s.neck_base, s.fist_n, s.fist_f, s.ank_n, s.ank_f)
                x0, y0, x1, y1 = min(xs) - 13.0, min(ys) - 14.0, max(xs) + 13.0, 9.0
                if p.get('load') == 'floor' or (p.get('load', 2) and body == 'big' and scale == 1.0):
                    x0, y0, x1 = min(x0, s.hip[0] - 34.0), y0 - 10.0, max(x1, 44.0 if p.get('load') == 'floor' else x1)
                if p.get('over') or p.get('tower') or p.get('loaded') or p.get('blind') is not None:
                    x1, y0 = max(x1, 36.0), y0 - 24.0
                G = p.get('gate')
                if G is not None:
                    x0, x1, y0 = min(x0, s.fist_f[0] - 25.0), max(x1, s.fist_f[0] + 27.0), y0 - 8.0
                    if isinstance(G, tuple):
                        x1, y0 = max(x1, G[0] + 16.0), min(y0, -44.0 - G[1])
                if p.get('pole'):
                    h = s.fist_n if p['pole'] == 'n' else s.fist_f
                    a = math.radians(p.get('pole_ang', p['wang'] if p['pole'] == 'n' else -89.0))
                    gr = p.get('grip', 25.0)
                    m_ = 13.0 if p.get('lit') else 7.0
                    for t in (-gr, POLE - gr):
                        x0, x1, y0, y1 = min(x0, h[0] + math.cos(a) * t - m_), max(x1, h[0] + math.cos(a) * t + m_), min(y0, h[1] + math.sin(a) * t - m_), max(y1, h[1] + math.sin(a) * t + 3.0)
                o = p.get('bounds') or (0.0, 0.0, 0.0, 0.0)
                fr.append(dict(p, bounds=(min(x0, o[0]), min(y0, o[1]), max(x1, o[2]), max(y1, o[3]))))
            A[name] = dict(an, frames=fr)
        return A
    return go


def ticket_man(A):
    A = manners(A, 'insp_brawler')
    for n in ('punch_c', 'run_punch'):
        put(A, (n,), punch=True)

    def w(i):
        t = math.pi / 2 * i
        return S(hip=(0.2, -17.7), lean=5.0, tilt=5.0, hn=(13.6 + 1.7 * math.cos(t), -30.0 + 1.7 * math.sin(t)), hand_n='open', eb_n='down', fist_ang_n=-30.0, cloth=0.8 * math.sin(t), expr='busy', look=(1.0, 0.1),
                 fn=(3.0, 0.0), ff=(-3.4, 0.0), toe_f=8.0, **HOLD)
    A['wipe'] = seqs([w(i) for i in range(4)], fps=7)
    return aloft(A, 'l_bell')


def runner(A):
    return aloft(manners(A, 'insp_flanker'), 'slim', 0.98)


def gate_man(A):
    A = manners(A, 'insp_blocker')
    far = dict(gate='far', hf_at=('hip', 0.55, 1.6), hand_f='fist', eb_f='back', act=True)
    for n in ('punch_a', 'punch_b'):                                    # the far arm has the barrier: the near one does all the asking
        A[n] = dict(A[n], frames=[dict(p, hn=p['hf'], hand_n=p['hand_f'], twist=-p['twist'], ptwist=-p['ptwist']) if p['hf'][0] > p['hn'][0] else p for p in A[n]['frames']])
    A['idle'] = dict(A['idle'], frames=[dict(p, hn=(10.0, -31.6 + 0.4 * math.sin(i * math.pi / 3)), hand_n='open', fist_ang_n=-64.0, lean=5.0, tilt=-5.0, gate_ang=-3.0 + 0.8 * math.sin(i * math.pi / 3 - 0.8)) for i, p in enumerate(A['idle']['frames'])])
    A['walk'] = dict(A['walk'], frames=[dict(p, hn=(2.6 - 4.4 * math.cos(i * math.pi / 4), -19.6), hand_n='relax', eb_n='back', lean=5.0, tilt=-3.0, gate_ang=-3.0 + 1.4 * math.sin(i * math.pi / 2)) for i, p in enumerate(A['walk']['frames'])])
    put(A, ('idle', 'walk', 'run', 'jump', 'land', 'punch_a', 'punch_b', 'punch_c', 'kick', 'kick_c', 'jump_kick', 'jump_punch', 'run_punch', 'dropkick', 'hurt_high', 'hurt_low', 'hurt_back', 'dizzy', 'sweep',
            'rising_kick', 'talk', 'cower'), **far)
    put(A, ('pickup', 'carry', 'carry_walk', 'throw', 'slam', 'stand', 'attention', 'look_up', 'cap_off', 'watch', 'salute', 'cap_fix', 'victory'), gate='back')
    each(A, 'knockdown', far, dict(far, gate_ang=-20.0), dict(gate='floor'))
    each(A, 'getup', dict(gate='floor'), dict(gate='floor'), far)
    base = poses.STYLE_BASE['blocker']

    def G(x, lift, hx, **kw):
        return P(**dict(dict(base, gate=(x, lift), hn=(hx, -29.0 - lift), hf=(hx + 1.6, -30.6 - lift), hand_n='fist', hand_f='fist', eb_n='down', eb_f='down', tilt=-6.0, act=True, expr='effort'), **kw))
    A['guard'] = dict(A['guard'], frames=[G(21.0, 0.0, 11.6, hip=(-1.0, -16.4), lean=5.0), G(21.0, 0.0, 11.4, hip=(-1.6, -15.8), lean=8.0, tilt=-9.0)])
    A['swing'] = dict(frames=[G(18.0, 1.5, 9.4, hip=(-1.4, -16.8), lean=-2.0, expr='composed'), G(16.6, 3.0, 8.0, hip=(-2.6, -16.4), lean=-6.0),
                              G(30.0, 1.5, 17.6, hip=(3.4, -14.6), lean=20.0, twist=0.0, fn=(12.0, 0.0), ff=(-8.0, 0.0), toe_f=30.0, expr='shout'),
                              G(29.0, 0.0, 17.0, hip=(3.0, -14.8), lean=18.0, fn=(12.0, 0.0), ff=(-8.0, 0.0), toe_f=26.0), G(22.0, 0.0, 12.0, hip=(0.2, -16.6), lean=6.0, expr='composed')],
                      contact=2, fps=14, vel=[(-0.5, 0), (-0.6, 0), (3.0, 0), (0.3, 0), (-0.4, 0)])
    return aloft(A, 'l_gate')


def porter(A):
    A = manners(A, 'insp_heavy')
    put(A, ('sit_wall', 'sleep', 'sit', 'bow'), load=0)
    each(A, 'knockdown', dict(load=2), dict(load=1), dict(load='floor'))
    each(A, 'getup', dict(load='floor'), dict(load='floor'), dict(load=2))
    A = aloft(A, 'big')
    each(A, 'throw', dict(load=1, over=True, over_ang=-6.0), dict(load=1, over=True), dict(load=1))
    put(A, ('carry', 'carry_walk'), load=1)
    return A


def porter_free(A):
    """The porter after somebody has burst his luggage from behind (line_manners.gd): the same man, and the frame is gone."""
    A = porter(A)
    return put(A, tuple(A), load=0, over=False)


def with_pole(A, who):
    up = dict(pole='f', grip=32.0, hf_at=('abs', 15.0, -32.0), hand_f='fist', eb_f='down', far_arm_front=True, fist_ang_f=None)
    A = manners(A, who, far=up)
    A = aloft(A, 'tall')
    th = lambda i, n: math.sin(2 * math.pi * i / n)
    A['idle'] = dict(A['idle'], frames=[dict(p, hip=(-0.4, -17.2 + 0.3 * th(i, 6)), lean=0.5, twist=0.1, tilt=-3.0, hn=(15.4, -31.0), wang=-87.5 + 1.5 * th(i, 6), pole='n', grip=36.0, act=True, expr='composed', blink=i == 4, **HOLD)
                                        for i, p in enumerate(A['idle']['frames'])])
    A['walk'] = dict(A['walk'], frames=[dict(p, hn=(11.6 + 1.0 * th(i, 8), -26.6), wang=-79.0 + 4.0 * th(i, 8), pole='n', grip=26.0, act=True, tilt=-3.0, hf=(1.0 - 4.4 * th(i, 8), -18.4), hand_f='relax', eb_f='back')
                                        for i, p in enumerate(A['walk']['frames'])])
    for n in ('jump', 'land', 'punch_a', 'punch_b', 'punch_c', 'run_punch', 'jump_punch', 'dizzy', 'cower'):      # a hand at the chest: the pole passes behind her head, never across her eyes
        A[n] = dict(A[n], frames=[dict(p, pole='n', wang=-76.0, grip=24.0) if p['hn'][0] > 12.0 or n == 'punch_c' and p['near_arm_back'] else dict(p, pole='n', wang=-106.0, grip=25.0, weapon_behind=True) for p in A[n]['frames']])
    put(A, ('run',), pole='n', wang=-14.0, grip=25.0, weapon_behind=True)
    put(A, ('kick', 'kick_c', 'jump_kick', 'dropkick', 'rising_kick', 'guard'), pole='n', wang=-104.0, grip=25.0, weapon_behind=True)
    put(A, ('hurt_high', 'hurt_back'), pole='n', wang=-62.0, grip=25.0)
    put(A, ('hurt_low',), pole='n', wang=-14.0, grip=25.0)
    put(A, ('sweep',), pole='n', wang=-24.0, grip=22.0)
    each(A, 'knockdown', *[dict(pole='n', wang=w, grip=25.0) for w in (-40.0, 16.0, 4.0, 5.0, 2.0)])
    each(A, 'getup', *[dict(pole='n', wang=w, grip=g) for w, g in ((2.0, 25.0), (-40.0, 20.0), (-70.0, 22.0), (-86.0, 25.0))])
    put(A, ('getup',), act=True)
    A['guard'] = dict(A['guard'], frames=[P(**dict(poses.STYLE_BASE['weapon'], hip=(-0.8, -16.4), lean=4.0, tilt=-5.0, hn=(9.8, -22.0), hf=(12.6, -34.0), hand_f='fist', hand_n='fist', eb_f='down', wang=-74.0, pole='n', grip=22.0,
                                                   act=True, expr='effort')), P(**dict(poses.STYLE_BASE['weapon'], hip=(-1.4, -15.8), lean=6.0, tilt=-8.0, hn=(9.6, -22.0), hf=(12.6, -33.6), hand_f='fist', hand_n='fist', eb_f='down',
                                                                                       wang=-72.0, pole='n', grip=22.0, act=True, expr='effort'))])
    G = lambda **kw: P(**dict(poses.STYLE_BASE['weapon'], **dict(dict(hand_n='fist', hand_f='fist', pole='n', act=True), **kw)))
    A['swing'] = dict(frames=[G(hip=(-1.4, -17.0), lean=-3.0, twist=0.4, hn=(2.0, -29.0), hf=(9.0, -28.0), wang=-58.0, grip=18.0, expr='composed', eb_n='back'),
                              G(hip=(-2.4, -16.6), lean=-7.0, twist=0.6, hn=(-3.0, -31.0), hf=(8.0, -31.0), wang=-74.0, grip=16.0, expr='effort', eb_n='back', weapon_behind=True),
                              G(hip=(2.4, -14.8), lean=16.0, twist=-0.6, ptwist=-0.4, hn=(18.0, -27.0), hf=(10.0, -24.0), wang=-3.0, grip=14.0, fn=(11.0, 0.0), ff=(-7.6, 0.0), toe_f=30.0, expr='shout'),
                              G(hip=(2.2, -15.0), lean=15.0, twist=-0.5, ptwist=-0.4, hn=(16.0, -23.6), hf=(9.0, -21.0), wang=16.0, grip=14.0, fn=(11.0, 0.0), ff=(-7.6, 0.0), toe_f=26.0, expr='effort'),
                              G(hip=(0.2, -16.8), lean=5.0, hn=(10.4, -26.0), hf=(8.0, -24.0), wang=-52.0, grip=22.0, expr='composed')], contact=2, fps=14, vel=[(-0.5, 0), (-0.6, 0), (2.6, 0), (0.4, 0), (-0.4, 0)])
    return A


def signalwoman(A):
    return with_pole(A, 'insp_weapon')


def clerk(A):
    A = manners(A, 'insp_thrower')
    t = dict(tower=3, eb_n='back', eb_f='down', hand_n='open', hand_f='open', fist_ang_n=-6.0, fist_ang_f=-6.0, act=True)
    s_ = lambda i, n: math.sin(2 * math.pi * i / n)
    A['idle'] = dict(A['idle'], frames=[dict(p, hip=(-1.2, -17.0 + 0.35 * s_(i, 6)), lean=-5.0, tilt=2.0, twist=0.2, hn=(12.0, -25.0 + 0.4 * s_(i, 6)), hf=(14.4, -25.4 + 0.4 * s_(i, 6)), tower_ang=2.6 + 1.6 * s_(i, 6), expr='busy',
                                             look=(1.0, -0.6), **t) for i, p in enumerate(A['idle']['frames'])])
    A['walk'] = dict(A['walk'], frames=[dict(p, lean=-4.0, tilt=0.0, hn=(11.6, -25.0), hf=(14.0, -25.4), tower_ang=2.4 + 2.4 * s_(i, 8), expr='busy', look=(1.0, -0.6), **t) for i, p in enumerate(A['walk']['frames'])])
    return aloft(A, 'slim')


def boggs(A):
    A = manners(A, 'boggs')
    ft = dict(fn=(5.0, 0.0), ff=(-4.6, 0.0))

    def l_(x, y, h, ln, tl, **kw):
        return S(**dict(dict(ft, hip=h, lean=ln, tilt=tl, hn=(x, y), hf=(x + 2.6, y - 0.6), hand_n='open', hand_f='open', eb_n='back', eb_f='down', fist_ang_n=-8.0, fist_ang_f=-8.0, expr='composed'), **kw))
    A['lift'] = dict(frames=[l_(12.0, -9.0, (-2.0, -13.6), 34.0, -10.0, look=(1.0, 0.6)), l_(12.0, -13.0, (-2.0, -13.0), 26.0, -8.0, expr='effort'), l_(11.6, -25.0, (-0.8, -16.6), 4.0, -5.0, expr='effort'),
                             l_(11.0, -28.0, (-1.0, -17.4), -6.0, 0.0, expr='smile')], seq=[0, 0, 1, 2, 3], fps=9, loop=False, vel=ws.STILL, drag=0.4, contact=2)
    fr = A['walk']['frames']
    for n in (1, 2, 3):
        A['loaded%d' % n] = dict(A['walk'], frames=[dict(fr[i], loaded=n, lean=-4.0 - 1.4 * n, tilt=2.0, twist=0.2, hn=(10.6, -21.0 + 0.8 * (j - 0.5)), hf=(12.6, -21.6 + 0.8 * (j - 0.5)), hand_n='open', hand_f='open',
                                                          eb_n='back', eb_f='down', fist_ang_n=-4.0, fist_ang_f=-4.0, act=True, expr='composed' if n < 3 else 'effort') for j, i in enumerate((1, 5))],
                                fps=4, stride=A['walk']['stride'], vel=[(0, 0)] * 2)
    B_ = lambda x, y, x2, y2, h, ln, k, **kw: S(**dict(dict(hip=(h, -16.8), lean=ln, tilt=-2.0, hn=(x, y), hf=(x2, y2), hand_n='open', hand_f='open', eb_n='down', eb_f='down', fn=(5.0, 0.0), ff=(-5.0, 0.0), blind=k, expr='awe'), **kw))
    A['blind'] = seqs([B_(13.6, -30.0, 15.0, -36.0, -0.6, 4.0, -4.0), B_(14.6, -33.6, 13.0, -31.0, 0.8, 8.0, 2.0, fn=(6.4, 0.0)), B_(13.0, -35.0, 15.4, -30.0, 0.2, 2.0, 5.0, expr='talk'), B_(14.8, -30.6, 14.0, -35.0, -1.0, -2.0, -2.0, ff=(-6.4, 0.0))],
                      fps=6)

    def t(k, y, **kw):
        return S(**dict(dict(seat=14.0, hip=(-3.0, 0.0), lean=2.0 - 1.0 * k, tilt=2.0, fn=(7.6, 0.0), ff=(9.8, 0.0), hn_at=('chest', y, 7.4), hf_at=('chest', y - 0.3, 10.2), hand_n='relax', hand_f='relax', eb_n='down', eb_f='down',
                             fist_ang_n=-20.0, fist_ang_f=-160.0, cup=1.0, seat_trunk=True, expr='bliss' if k else 'smile'), **kw))
    A['sit_tea'] = seqs([t(0, 7.4, look=(1.0, 0.4)), t(1, 5.6)], seq=[0, 0, 0, 0, 1, 1], fps=3)
    return aloft(A, 'big', 1.08)


def reed(A):
    A = with_pole(A, 'reed')
    F = lambda x, y, a, g, **kw: S(**dict(dict(FEET, hip=(0.0, -17.9), lean=0.0, tilt=-3.0, hn=(x, y), hand_n='fist', eb_n='down', wang=a, pole='n', grip=g, expr='composed'), **dict(HOLD, **kw)))
    A['lamp_flash'] = dict(frames=[F(9.6, -23.0, -40.0, 24.0, lean=4.0, tilt=3.0), F(11.6, -31.0, -58.0, 21.0, tilt=-6.0, look=(1.0, -0.5)), F(11.0, -37.6, -82.0, 18.0, tilt=-10.0, look=(1.0, -0.8), lit=1, toe_n=6.0, hip=(0.0, -18.2)),
                                   F(11.0, -38.0, -84.0, 18.0, tilt=-9.0, look=(1.0, -0.6), lit=2, hip=(0.0, -18.2))], seq=[0, 1, 2, 3], loop_from=2, loop=True, fps=8, contact=2, vel=ws.STILL, drag=0.4)
    fr = A['walk']['frames']
    A['wade'] = dict(A['walk'], frames=[dict(fr[i], wade=9.0, wade_ph=j / 4.0, lean=6.0, wang=-84.0, hn=(14.6, -30.0 - 0.6 * (j % 2)), grip=28.0) for j, i in enumerate((0, 2, 4, 6))], fps=6, vel=A['walk']['vel'][:4])
    return A


def finch(A):
    N = poses.scene_anims('nico')
    st = dict(hip=(0.0, -17.5), lean=2.0, tilt=0.0, fn=(2.4, 0.0), ff=(-2.8, 0.0), hn_at=('hip', 0.95, 3.2), hf_at=('hip', 1.15, 3.6), hand_n='relax', hand_f='relax', eb_n='back', eb_f='back', fist_ang_n=10.0, fist_ang_f=150.0, expr='smile')
    A['stand'] = seqs([S(**st), S(**dict(st, hip=(0.0, -17.75), lean=1.4)), S(**dict(st, hip=(0.0, -17.9), lean=1.0)), S(**dict(st, blink=True)), S(**dict(st, tilt=5.0, look=(0.6, 0.6)))],
                      seq=[0, 0, 1, 2, 2, 1, 0, 0, 1, 2, 2, 1, 3, 0, 4, 4, 4, 1, 0])
    A['idle'] = dict(A['idle'], frames=[S(**dict(st, hip=(0.0, -17.5 - 0.25 * math.sin(math.pi * i / 3)), blink=i == 3)) for i in range(6)])
    A['look_up'] = N['look_up']
    ft = dict(fn=(3.2, 0.0), ff=(-3.2, 0.0), toe_f=6.0)

    def p_(x, y, a, c, **kw):
        return S(**dict(dict(ft, hip=(0.0, -17.4), lean=1.0, tilt=7.0, hf=(x, y), hand_f='fist', eb_f='back', fist_ang_f=a * 0.6 - 4.0, pot=a, cup=c, hn=(13.0, -19.6), hand_n='open', eb_n='down', fist_ang_n=-4.0,
                             far_arm_front=True, expr='busy', look=(1.0, 0.8)), **kw))
    A['pour'] = seqs([p_(6.0, -17.0, -4.0, 0.0, expr='smile', look=(1.0, 0.0), tilt=0.0, hn=(12.4, -23.0)), p_(5.6, -31.6, 10.0, 0.0, lean=-1.0), p_(5.4, -34.4, 30.0, 0.0, stream=True, lean=-2.0), p_(5.4, -35.8, 34.0, 0.6, stream=True, lean=-3.0),
                      p_(5.6, -30.0, 6.0, 1.0), p_(6.0, -17.0, -4.0, 1.0, expr='smile', look=(1.0, 0.0), tilt=-1.0, hn=(13.6, -25.0))], seq=[0, 1, 2, 3, 2, 3, 2, 3, 4, 5, 5, 5, 5], fps=5, loop=False)

    def o(x, y, **kw):
        return S(**dict(dict(ft, hip=(0.0, -17.4), lean=5.0, tilt=0.0, hn=(x, y), hand_n='open', eb_n='down', fist_ang_n=-4.0, cup=1.0, hf=(1.0, -18.4), hand_f='relax', eb_f='back', expr='smile'), **kw))
    A['offer'] = seqs([o(8.0, -23.6, lean=2.0, tilt=5.0, look=(1.0, 0.7)), o(14.0, -26.0), o(13.8, -25.6, hip=(0.0, -17.2), tilt=2.0)], seq=[0, 0, 1, 1, 1, 2, 2, 2], loop_from=2)
    return A


wear.STYLE.update(boggs='heavy', reed='weapon')
wear.ANIMS.update(insp_brawler=sheet_of_paper('l_bell', ticket_man), insp_flanker=sheet_of_paper('slim', runner, 0.98), insp_blocker=sheet_of_paper('l_gate', gate_man), insp_heavy=sheet_of_paper('big', porter), insp_heavy_free=sheet_of_paper('big', porter_free),
                  insp_weapon=sheet_of_paper('tall', signalwoman), insp_thrower=sheet_of_paper('slim', clerk), boggs=sheet_of_paper('big', boggs, 1.08), reed=sheet_of_paper('tall', reed), finch=sheet_of_paper('l_tea', finch))
for _n in ('attention', 'bow', 'cap_off', 'watch', 'sit_wall', 'salute', 'cap_fix', 'sleep', 'wipe', 'lift', 'loaded1', 'loaded2', 'loaded3', 'blind', 'sit_tea', 'lamp_flash', 'wade', 'pour'):
    if _n not in wear.ORDER:
        wear.ORDER.append(_n)


# ============================================================================= faces

def _strip(cid, exprs):
    import gen_chars2 as G
    return portrait.render(G.spec_for(cid), exprs)


SIGNAL = {'neutral': (255, 190, 70), 'happy': (170, 240, 150), 'surprised': (255, 86, 62), 'angry': (255, 86, 62), 'sad': (255, 190, 70)}


def reed_face(exprs):
    """She looks into her own signal: amber at rest, green when she is pleased, red when something is not as it should be."""
    from PIL import Image
    a = np.asarray(_strip('reed', exprs)).astype(np.float32)
    X = np.arange(192, dtype=np.float32)[None, :, None]
    Y = np.arange(192, dtype=np.float32)[:, None, None]
    m = np.clip((X + 0.25 * (Y - 96) - 84) / 70, 0, 1) ** 1.3 * np.clip((Y - 40) / 40, 0.35, 1)
    for i, e in enumerate(exprs):
        c = a[:, i * 192:i * 192 + 192, :3]
        t = np.array(SIGNAL.get(e, SIGNAL['neutral']), np.float32)
        lum = c.mean(axis=2, keepdims=True)
        lit = np.clip(c * t / 255 * 1.12 + t * 0.26 * (lum / 255) ** 0.7, 0, 255)
        k = m * (0.40 if e == 'happy' else 0.54) * np.clip(lum / 60, 0, 1)
        a[:, i * 192:i * 192 + 192, :3] = c * (1 - k) + lit * k
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


def finch_face(exprs):
    """Steam from the urn across the lower edge."""
    from PIL import Image, ImageDraw, ImageFilter
    out = _strip('finch', exprs)
    k = 4
    Y, X = np.mgrid[0:192, 0:192].astype(np.float32)
    for i, e in enumerate(exprs):
        top = 166 + 7 * np.sin(X * 0.055 + i * 1.3) + 4 * np.sin(X * 0.13 + 2 * i)
        bank = np.clip((Y - top) / 30, 0, 1) ** 0.8 * 0.80
        lay = Image.new('L', (192 * k, 192 * k), 0)
        d = ImageDraw.Draw(lay)
        for j, (x, h, w, sg) in enumerate(((22, 62, 3.4, 1), (40, 40, 2.8, -1), (164, 70, 3.4, -1), (182, 44, 2.8, 1), (146, 38, 2.6, 1))):
            for q in range(160):                                        # thin curls, as over every cup in this game
                t = q / 159.0
                r = w * min(1.0, 4 * (1 - t) + 0.35)
                cx, cy = x + sg * 6.5 * math.sin(t * 6.6 + 0.5 * i), 190 - h * t
                d.ellipse([(cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k], fill=int(235 * (1.0 - 0.45 * t)))
        curls = np.asarray(lay.resize((192, 192), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.6))).astype(np.float32) / 255
        st = np.zeros((192, 192, 4), np.uint8)
        st[..., :3] = (240, 243, 255)
        st[..., 3] = np.clip(np.maximum(bank, curls) * 255, 0, 255).astype(np.uint8)
        out.alpha_composite(Image.fromarray(st, 'RGBA'), (192 * i, 0))
    return out


wear.PORTRAIT.update(reed=reed_face, finch=finch_face)
