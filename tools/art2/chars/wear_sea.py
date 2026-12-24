"""Clothes, things, poses and faces of those the last hour is about (specs_sea.py): the frock coat and the green flag of the stationmaster,
the spotless coat of Miss Crisp, the brown jacket and the brushes of a drummer, Georgina's gray coat; the portraits of nobody and of a telephone.

Built like wear_desk.py and wear_tower.py and with their tools. Extra pose keys:
  flag     'tuck' (rolled, under the near arm like a loaf), 'tuck_f' (under the far arm), ('hand', angle) rolled in the near hand,
           ('open', angle of the stick, angle of the cloth, phase) unrolled in the near hand
  watch    the watch lies in the near hand       lantern  it hangs from the near hand       sgift  'ticket' in the open near hand
  desk     'stand' (the high desk and the book), 'book' (the book alone); pen: the near hand writes
  snare    the drum on its stand                 brush_n, brush_f  angle of the brush in that hand
  tool     angle of the ticket punch in the near hand (else it hangs on its ribbon), bite 0..1       slip  the ticket in the far hand
  cloth    'floor' or the angle at which it flies from the near hand (else it hangs at her belt); cloth_k: how long it is
  confetti the little round piece that falls out of a ticket
Every bench, crate and window is NOT in the picture; the high desk (write) and the snare (drum) are."""
import math

import numpy as np
from PIL import Image

import poses
import rig
import wear
import wear_desk as desk
import wear_tower as tower
from draw import Frame, cloth
from poses import P, RELAX, S
from raster import INK, Canvas, Mat, catmull, ellipse_pts, hexc, lerp_c, ribbon, rot, seg_quad
from rig import add, lerp, mul, norm, perp, sub
from wear_desk import BLACKM, GOLDM, WHITEM, braid, button, panel, skirt_folds
from wear_strands import STILL, QuickGroup, _own_stand, after, arm_of, arm_side, at, band, hp, insert, leg_of, leg_parts, limb, overlay, seqs, uv
from wear_tower import express, head_piece, lined, own_nose

NAVY, KETTLE, BROWN, GRAY, BOOT = '#33467c', '#3d5488', '#8c5a38', '#8d92a8', '#6f8256'
SEAM = Mat(hexc('#3f6a5c'), hexc('#2f4a44'), hexc('#7fb49a'))                  # the green of his seams, a little lit
FLAG = Mat((58, 150, 96), (30, 92, 82), (132, 212, 140))
RED = Mat(hexc('#c8302e'), hexc('#84204a'), hexc('#f07a62'))
PAPER = Mat((255, 244, 214), (214, 190, 180), (255, 253, 240))
STEEL = Mat((176, 192, 218), (106, 118, 160), (238, 246, 255))
WOOD = Mat((168, 104, 62), (108, 62, 58), (218, 158, 100))
WHITE = Mat((252, 250, 255), (184, 186, 220), (255, 255, 255))

_B = rig.BODY
_B['arthur'] = dict(_B['slim'], R=6.9, neck=2.5, torso=13.9, thigh=8.6, shin=8.5, ankle=1.5, ua=7.0, fa=6.4, fist=1.62, w=0.92, chest=3.9, back=3.9, waist=3.5, hip=3.6, belly=0.5, limb=0.88, foot=1.04)
_B['crisp'] = dict(_B['georgina'], R=6.8, neck=2.9, torso=14.8, thigh=9.6, shin=9.4, ankle=1.5, ua=7.8, fa=7.2, fist=1.6, stoop=0.0, w=0.90, chest=3.7, back=3.7, waist=2.9, hip=3.5, belly=0.0, limb=0.86, foot=0.95)
_B['frank'] = dict(_B['normal'], R=7.2, neck=1.7, torso=14.0, thigh=8.9, shin=8.5, ankle=1.6, ua=7.6, fa=6.9, fist=2.0, stoop=0.7, w=1.10, chest=4.9, back=5.0, waist=4.4, hip=4.4, belly=0.8, limb=1.08, foot=1.08)
_B['georgina_coat'] = dict(_B['georgina'], torso=11.8, neck=1.3, stoop=0.9, w=0.80, chest=3.6, back=4.0, waist=3.4, hip=3.8)


def behind_head(steps, fn=lambda: None):
    """The hair behind the head: fn in place of the common one."""
    return [(n, fn if n == 'back_hair' else g) for n, g in steps]


def star(d, *names):
    return {k: d[k] for k in names}


# ============================================================================= everybody: the quick brush and the things in their hands

GLAD = dict(lid=0.0, droop=0.10, brow_ang=13, brow_lift=0.09, blush=0.4)          # wide awake and pleased: the happy faces that do not laugh
BACKSET = {'arthur': 4.2, 'crisp': 4.4, 'frank': 4.0}


def sea(f, steps):
    f.cv.group = lambda **kw: QuickGroup(f.cv, **kw)
    s, p = f.s, f.s.pose
    if f.portrait:                                                      # the near shoulder steps back: collar, buttons and chain can be seen
        for n in ('sh_n', 'elb_n', 'wr_n', 'fist_n'):
            setattr(s, n, add(getattr(s, n), mul(s.fwd, -BACKSET.get(f.L.spec['id'], 4.0))))
    before = lambda name, fn, st: insert(st, 'arm_n', name, fn, before=True)
    if p.get('hat_off') and f.L.spec.get('hat'):
        steps = before('hat', lambda: desk.hat_in_hand(f), steps)
    fl = p.get('flag')
    if fl == 'tuck':
        steps = before('flag', lambda: tucked(f, s.sh_n, s.elb_n, s.fist_n), steps)
    elif fl == 'tuck_f':
        steps = insert(steps, 'arm_f', 'flag', lambda: tucked(f, s.sh_f, s.elb_f, s.fist_f), before=bool(p['far_arm_front']))
    elif fl and fl[0] == 'hand':
        steps = before('flag', lambda: in_hand(f, fl[1]), steps)
    elif fl:
        steps = before('flag', lambda: unrolled(f, *fl[1:]), steps)
    if p.get('lantern'):
        steps = before('lantern', lambda: lantern(f), steps)
    if p.get('watch'):
        steps = insert(before('chain', lambda: watch_chain(f), steps), 'arm_n', 'watch', lambda: watch(f))
    if p.get('sgift'):
        steps = before('ticket', lambda: ticket(f, s.fist_n, p.get('sgift_ang', -14.0), (1.4, -1.5)), steps)
    if p.get('slip') is not None:
        steps = insert(steps, 'arm_f', 'slip', lambda: ticket(f, s.fist_f, p['slip'], (2.0, -2.2), 1.15), before=True)
    if p.get('desk'):
        steps = insert(steps, 'arm_f', 'desk', lambda: high_desk(f, p['desk'] == 'stand'), before=True)
    if p.get('pen'):
        steps = before('pen', lambda: pen(f), steps)
    if p.get('snare'):
        steps = insert(steps, 'arm_f', 'snare', lambda: snare(f), before=True)
    for sd in 'nf':
        if p.get('brush_' + sd) is not None:
            steps = insert(steps, 'arm_' + sd, 'brush_' + sd, lambda sd=sd: brush(f, s.fist_n if sd == 'n' else s.fist_f, p['brush_' + sd]), before=True)
    if p.get('tool') is not None:
        steps = before('tool', lambda: tool(f, s.fist_n, p['tool'], p.get('bite', 0.0)), steps)
    if p.get('cloth') is not None:
        steps = before('cloth', lambda: rag(f, p['cloth']), steps)
    if p.get('confetti'):
        steps = steps + [('confetti', lambda: confetti(f, p['confetti']))]
    return steps


def roll(f, back, front):
    """The green flag, rolled round its stick and tied twice with gold cord."""
    d = norm(sub(front, back))
    n = perp(d)
    n = n if n[1] < 0 else mul(n, -1)
    ln = math.dist(back, front)
    T = lambda x, y: add(back, add(mul(d, x), mul(n, y)))
    g = f.cv.group(line_tx=0.9)
    g.fill(g.mask(polys=[seg_quad(T(-3.4, 0), T(ln + 1.8, 0), 0.62, 0.62)]), WOOD, shade=0.3, hi=0.2)
    g.fill(g.mask(circles=[(*T(-3.6, 0), 1.05)]), GOLDM, shade=0.4, hi=0.3)
    g.commit()
    g = f.cv.group()
    pts = [T(0, 1.1), T(1.4, 1.9), T(ln * 0.5, 2.35), T(ln - 1.3, 1.9), T(ln, 1.1), T(ln, -1.1), T(ln - 1.3, -1.8), T(ln * 0.5, -2.1), T(1.4, -1.8), T(0, -1.1)]
    g.fill(g.mask(polys=[catmull(pts, True, 4)]), FLAG, shade=0.9, hi=0.55)
    g.line([T(0.6, -0.2), T(ln * 0.4, 0.35), T(ln - 0.8, -0.5)], 0.9, FLAG.shadow)
    g.line([T(ln - 0.2, 0.6), T(ln - 1.0, 0.0), T(ln - 0.3, -0.6)], 0.8, FLAG.shadow)
    for x in (0.26, 0.74):
        braid(g, [T(ln * x, 2.6), T(ln * x + 0.25, 0.0), T(ln * x, -2.6)], 0.9)
    g.commit()


def tucked(f, sh, el, fist):
    a, b = lerp(sh, el, 0.92), add(fist, (0.2, -2.3))
    d = norm(sub(b, a))
    roll(f, add(a, mul(d, -7.4)), add(b, mul(d, 4.6)))


def in_hand(f, ang):
    h, a = f.s.fist_n, math.radians(ang)
    d = (math.cos(a), math.sin(a))
    roll(f, add(h, mul(d, -1.6)), add(h, mul(d, 13.0)))


def unrolled(f, ang, way, ph):
    """The stick goes on where the straight arm ends; the cloth comes after it, as it is written in the rules."""
    h, a, w = f.s.fist_n, math.radians(ang), math.radians(way)
    d, c = (math.cos(a), -math.sin(a)), (math.cos(w), -math.sin(w))
    n = perp(c)
    P_ = lambda s, t: add(add(h, mul(d, s)), add(mul(c, 13.0 * t), mul(n, 1.7 * math.sin(6.0 * t + ph) * t ** 0.6)))
    g = f.cv.group(line_tx=0.9)
    g.fill(g.mask(polys=[seg_quad(add(h, mul(d, -3.6)), add(h, mul(d, 18.4)), 0.68, 0.6)]), WOOD, shade=0.3, hi=0.2)
    g.fill(g.mask(circles=[(*add(h, mul(d, 18.6)), 1.05)]), GOLDM, shade=0.4, hi=0.3)
    g.commit()
    g = f.cv.group()
    ts = np.linspace(0, 1, 12)
    g.fill(g.mask(polys=[[P_(17.4, t) for t in ts] + [P_(6.0, t) for t in ts[::-1]]]), FLAG, shade=1.0, hi=0.6)
    for t in (0.30, 0.62):
        g.line([P_(16.6, t), P_(12.0, t + 0.05), P_(6.8, t - 0.02)], 1.1, FLAG.shadow)
        g.line([P_(16.4, t + 0.09), P_(8.0, t + 0.10)], 0.9, FLAG.light, 0.8)
    g.line([P_(17.4, 0.92), P_(6.0, 0.92)], 1.6, (236, 244, 214))
    g.commit()


def lantern(f):
    h = f.s.fist_n
    c = add(h, (0.4, 1.6))
    T = lambda x, y: add(c, (x, y))
    iron = Mat((74, 92, 104), (42, 54, 74), (146, 168, 176))
    g = f.cv.group(inner_line=False)
    g.line(catmull([T(-2.7, 3.6), T(-2.2, 0.0), T(-0.4, -1.8), T(1.4, 0.0), T(2.7, 3.6)], False, 5), 1.9, INK, clip_to_group=False)
    g.line(catmull([T(-2.7, 3.6), T(-2.2, 0.0), T(-0.4, -1.8), T(1.4, 0.0), T(2.7, 3.6)], False, 5), 0.8, iron.light, clip_to_group=False)
    g.commit()
    g = f.cv.group()
    g.fill(g.mask(polys=[[T(-2.6, 4.4), T(2.6, 4.4), T(3.1, 10.2), T(-3.1, 10.2)]]), Mat((255, 206, 92), (246, 152, 58), (255, 244, 190)), shade=0.7, hi=0.8)
    g.dot(*T(0, 7.6), 1.35, (255, 250, 220))
    g.fill(g.mask(polys=[catmull([T(-3.4, 4.8), T(-1.9, 2.4), T(-0.9, 1.7), T(0.9, 1.7), T(1.9, 2.4), T(3.4, 4.8)], False, 3) + [T(-3.4, 4.8)], [T(-3.6, 9.9), T(3.6, 9.9), T(3.3, 12.2), T(-3.3, 12.2)]]), iron, shade=0.5, hi=0.4)
    for x in (-1.5, 1.5):
        g.line([T(x, 4.8), T(x * 1.15, 9.9)], 0.9, iron.shadow)
    g.commit()


def watch_chain(f):
    a, c = add(f.s.fist_n, (0.8, -1.2)), at(f, 9.4, f.b['chest'] * 0.8)
    pts = catmull([c, add(lerp(a, c, 0.5), (0.2, 2.0)), a], False, 8)
    g = f.cv.group(inner_line=False)
    g.line(pts, 1.9, GOLDM.shadow, clip_to_group=False)
    g.line(pts, 0.9, GOLDM.light, clip_to_group=False)
    g.commit()


def watch(f):
    c = add(f.s.fist_n, (1.3, -2.6))
    g = f.cv.group(line_tx=0.9)
    g.fill(g.mask(circles=[(c[0], c[1], 2.35), (c[0], c[1] - 2.7, 0.7)]), GOLDM, shade=0.4, hi=0.3)
    g.dot(c[0], c[1], 1.7, (255, 252, 240))
    g.line([add(c, (0, -1.15)), c, add(c, (0.85, 0.1))], 0.8, (60, 40, 60))
    g.commit()


def ticket(f, hand, ang, off, k=1.0):
    c, a = add(hand, off), math.radians(ang)
    T = lambda x, y: add(c, rot((x * k, y * k), a))
    g = f.cv.group(line_tx=0.9)
    g.fill(g.mask(polys=[[T(-2.4, -1.5), T(2.5, -1.5), T(2.5, 1.5), T(-2.4, 1.5)]]), PAPER, shade=0.3, hi=0.0)
    g.line([T(-2.3, -0.75), T(2.4, -0.75)], 1.1, RED.base)
    g.line([T(-1.5, 0.35), T(1.2, 0.35)], 0.7, (110, 96, 130))
    if f.s.pose.get('punched'):
        g.dot(*T(1.6, 0.6), 0.55, (70, 46, 66))
    g.commit()


def high_desk(f, stand):
    """A desk to stand at, and the big book: eleven thousand nine hundred and seventy departures, all of them on time."""
    X, Y = 14.6, -23.6
    T = lambda x, y: (X + x, Y + y - 0.24 * x)
    if stand:
        g = f.cv.group()
        for x in (-4.6, 5.4):
            g.fill(g.mask(polys=[[(X + x - 1.0, Y + 3.0), (X + x + 1.0, Y + 3.0), (X + x * 1.12 + 0.9, 0.0), (X + x * 1.12 - 0.9, 0.0)]]), WOOD, shade=0.4, hi=0.3)
        g.fill(g.mask(polys=[[(X - 5.0, -7.6), (X + 6.0, -7.6), (X + 6.0, -6.0), (X - 5.0, -6.0)]]), WOOD, shade=0.3, hi=0.2)
        g.commit()
        g = f.cv.group()
        g.fill(g.mask(polys=[[T(-6.8, 1.9), T(8.0, 1.9), (X + 7.4, Y + 5.2), (X - 6.2, Y + 5.2)]]), WOOD, shade=0.7, hi=0.4)
        g.dot(X + 0.6, Y + 3.9, 0.7, GOLDM.base)
        g.fill(g.mask(polys=[[T(-7.6, 0.6), T(8.8, 0.6), T(8.8, 2.2), T(-7.6, 2.2)]]), WOOD, shade=0.3, hi=0.5)
        g.commit()
    g = f.cv.group()
    g.fill(g.mask(polys=[[T(-6.8, -0.8), T(7.6, -0.8), T(7.6, 1.0), T(-6.8, 1.0)]]), RED, shade=0.3, hi=0.2)
    g.commit()
    g = f.cv.group(line_tx=0.8)
    left = catmull([T(-6.2, -1.4), T(-3.6, -2.9), T(0.2, -1.6), T(0.2, 0.2), T(-6.2, 0.2)], True, 3)
    right = catmull([T(0.2, -1.6), T(3.6, -3.1), T(7.0, -1.6), T(7.0, 0.2), T(0.2, 0.2)], True, 3)
    g.fill(g.mask(polys=[left, right]), PAPER, shade=0.4, hi=0.0)
    g.line([T(0.2, -1.6), T(0.2, 0.2)], 0.9, PAPER.shadow)
    for y in (-0.9, -0.3):
        g.line([T(-5.4, y - 0.3), T(-1.0, y - 0.3)], 0.6, (130, 110, 150))
        g.line([T(1.4, y - 0.3), T(6.0, y - 0.3)], 0.6, PAPER.shadow)
    g.commit()


def pen(f):
    h = f.s.fist_n
    g = f.cv.group(line_tx=0.8)
    a, b = add(h, (1.7, 2.0)), add(h, (-1.8, -4.4))
    g.fill(g.mask(polys=[seg_quad(a, b, 0.3, 0.55)]), RED, shade=0.2, hi=0.15)
    g.commit()


SNARE = (15.6, -19.0)


def snare(f):
    X, Y = SNARE
    g = f.cv.group()
    for x0, x1 in ((0.0, -4.6), (0.0, 5.0), (0.4, 1.4)):
        g.fill(g.mask(polys=[seg_quad((X + x0, Y + 11.5), (X + x1, 0.0), 0.62, 0.62)]), STEEL, shade=0.3, hi=0.2)
    g.fill(g.mask(polys=[seg_quad((X, Y + 5.0), (X, Y + 12.0), 0.85, 0.85)]), STEEL, shade=0.4, hi=0.2)
    g.commit()
    g = f.cv.group()
    shell = [(X - 7.0, Y)] + [(X + 7.0 * math.cos(t), Y + 5.6 + 1.7 * math.sin(t)) for t in np.linspace(math.pi, 0, 12)] + [(X + 7.0, Y)]
    m = g.fill(g.mask(polys=[shell]), Mat((52, 136, 176), (30, 80, 128), (146, 214, 232)), shade=1.4, hi=0.7)
    for x in (-5.6, -2.2, 2.2, 5.6):
        yy = 1.7 * math.sqrt(1 - (x / 7.0) ** 2)
        g.line([(X + x, Y + yy), (X + x, Y + 5.4 + yy)], 1.1, STEEL.light)
    g.fill(g.mask(polys=[ribbon([(X + 7.0 * math.cos(t), Y + 5.2 + 1.7 * math.sin(t)) for t in np.linspace(math.pi, 0, 14)], [0.55] * 14)]), STEEL, shade=0.2, hi=0.1)
    g.commit()
    g = f.cv.group()
    g.fill(g.mask(polys=[ellipse_pts(X, Y, 7.4, 2.0, 0, 32)]), STEEL, shade=0.3, hi=0.3)
    g.fill(g.mask(polys=[ellipse_pts(X, Y - 0.2, 6.5, 1.5, 0, 32)]), PAPER, shade=0.25, hi=0.0)
    g.commit()


def brush(f, hand, ang, ln=11.0, wd=1.9):
    """A wire brush: a rubber handle, a fan of steel wires."""
    a = math.radians(ang)
    d = (math.cos(a), math.sin(a))
    n = perp(d)
    T = lambda x, y: add(hand, add(mul(d, x), mul(n, y)))
    g = f.cv.group(line_tx=0.8)
    g.fill(g.mask(polys=[[T(ln * 0.42, -0.4), T(ln, -wd), T(ln + 0.5, 0.0), T(ln, wd), T(ln * 0.42, 0.4)]]), Mat((222, 230, 242), (150, 160, 196), (255, 255, 255)), shade=0.3, hi=0.0)
    for y in (-0.5 * wd, 0.0, 0.5 * wd):
        g.line([T(ln * 0.45, y * 0.3), T(ln, y)], 0.6, (120, 128, 166))
    g.fill(g.mask(polys=[seg_quad(T(-2.6, 0), T(ln * 0.46, 0), 0.72, 0.6)]), RED, shade=0.3, hi=0.2)
    g.commit()


def tool(f, h, ang, bite=0.0, k=1.0):
    """The ticket punch: steel pliers with a nose that has eaten eleven kinds of paper."""
    a = math.radians(ang)
    T = lambda x, y: add(h, rot((x * k, y * k), a))
    o = 0.9 * (1 - bite)
    g = f.cv.group(line_tx=0.9)
    g.fill(g.mask(polys=[seg_quad(T(-2.6, -1.2 - o * 0.5), T(2.8, -0.5), 0.55, 0.75), seg_quad(T(-2.6, 1.4 + o * 0.5), T(2.8, 0.5), 0.55, 0.75)]), STEEL, shade=0.35, hi=0.25)
    g.fill(g.mask(polys=[[T(2.2, -1.2), T(5.2, -1.4 - o), T(7.4, -1.0 - o), T(7.4, -0.1 - o), T(4.0, 0.0)], [T(2.2, 1.2), T(5.2, 1.3), T(7.4, 1.0), T(7.4, 0.25), T(4.0, 0.1)]]), STEEL, shade=0.35, hi=0.3)
    g.dot(*T(3.0, 0.0), 0.55, (84, 92, 130))
    g.commit()


def rag(f, how):
    """The cloth. It is white. It has always been white."""
    h = f.s.fist_n
    g = f.cv.group()
    if how == 'floor':
        c = (h[0] + 0.8, 0.0)
        pts = [add(c, p) for p in ((-4.6, -0.2), (-3.2, -1.7), (-0.6, -2.5), (2.2, -2.0), (4.4, -1.3), (5.6, 0.0), (3.4, 0.6), (0.4, 0.35), (-2.6, 0.7))]
        g.fill(g.mask(polys=[catmull(pts, True, 4)]), WHITE, shade=0.6, hi=0.0)
        g.line([add(c, (-2.6, -0.3)), add(c, (0.2, -1.0)), add(c, (3.2, -0.4))], 0.8, WHITE.shadow)
    else:
        a = math.radians(how)
        d = (math.cos(a), -math.sin(a))
        n = perp(d)
        k = f.s.pose.get('cloth_k', 1.0)
        Q_ = lambda x, y: add(h, add(mul(d, x * k), mul(n, y + 0.9 * math.sin(x * 0.62))))
        up, lo = [(0.0, -0.8), (3.0, -2.0), (6.5, -3.0), (10.0, -3.4), (13.0, -2.0)], [(12.0, 0.6), (9.6, 2.6), (6.0, 2.4), (3.0, 1.6), (0.0, 0.8)]
        g.fill(g.mask(polys=[catmull([Q_(*p) for p in up + lo], True, 4)]), WHITE, shade=0.8, hi=0.0)
        g.line([Q_(1.5, 0.0), Q_(6.0, -0.4), Q_(11.0, -0.8)], 0.9, WHITE.shadow)
        g.line([Q_(4.0, 1.1), Q_(9.0, 1.2)], 0.7, WHITE.shadow)
    g.commit()


def confetti(f, k):
    g = f.cv.group(inner_line=False)
    h = f.s.fist_f
    for x, y, r in ((2.6, 3.0 + 4.0 * k, 0.62), (4.4, 1.5 + 5.5 * k, 0.5)):
        g.dot(h[0] + x, h[1] + y, r + 0.35, INK)
        g.dot(h[0] + x, h[1] + y, r, PAPER.base)
    g.commit()


# ============================================================================= Arthur Day

def cap_day(f, T, k, mat):
    """The best cap of the line: white, stiff, two gold cords, the brass 4, a black peak one can see oneself in."""
    tt = lambda pts: [T(x, y) for x, y in pts]
    arc = desk._arc
    g = f.cv.group()
    crown = catmull([(-0.99, -0.34), (-1.27, -0.74), (-1.12, -0.98), (-0.30, -1.16), (0.60, -1.30), (1.18, -1.14), (1.30, -0.86), (1.03, -0.34)], True, 5)
    g.fill(g.mask(polys=[tt(crown)]), WHITEM, shade=0.19 * k, hi=0.0)
    g.line(tt(arc(-1.22, -0.78, 1.27, -0.94, 0.12)), 0.9, WHITEM.shadow)
    for x in (-0.62, 0.0):
        g.line(tt([(x, -0.42), (x * 1.12 + 0.02, -0.66)]), 0.8, WHITEM.shadow)
    g.commit()
    g = f.cv.group()
    g.fill(g.mask(polys=[tt(arc(-1.0, 0.02, 1.0, -0.06, 0.11) + arc(1.04, -0.42, -1.0, -0.36, 0.11))]), mat, shade=0.09 * k, hi=0.0)
    braid(g, tt(arc(-1.0, -0.29, 1.03, -0.35, 0.11)), 1.2)
    braid(g, tt(arc(-1.0, -0.03, 1.0, -0.10, 0.11)), 1.2)
    g.commit()
    g = f.cv.group(line_tx=0.7)
    c = (0.58, -0.44)
    g.fill(g.mask(polys=[tt(ellipse_pts(c[0], c[1], 0.27, 0.31, 0, 20))]), GOLDM, shade=0.06 * k, hi=0.06 * k)
    way = -1 if f.portrait else 1            # in the text box his portrait is turned round, the 4 is not (see wear_line.toward)
    g.line(tt([(c[0] + way * x, c[1] + y) for x, y in ((0.03, 0.18), (0.03, -0.18), (-0.13, 0.06), (0.14, 0.05))]), 1.0, (92, 52, 34))
    g.commit()
    g = f.cv.group()
    peak = catmull([(0.02, 0.06), (0.60, -0.02), (1.02, -0.10), (1.50, 0.10), (1.60, 0.24), (1.34, 0.26), (0.80, 0.20), (0.36, 0.20)], True, 5)
    g.fill(g.mask(polys=[tt(peak)]), BLACKM, shade=0.07 * k, hi=0.0)
    g.line(tt([(0.66, 0.07), (1.02, 0.02), (1.32, 0.10)]), 1.5, BLACKM.light, 0.95)
    g.line(tt(catmull([(0.38, 0.17), (0.80, 0.16), (1.30, 0.21), (1.54, 0.21)], False, 4)), 0.9, GOLDM.base)
    g.commit()


desk.HATS['s_arthur'] = (cap_day, 0.0, -0.45, 1.0, -5.0)
wear.HATS['s_arthur'] = desk._hat('s_arthur')


def arthur_face(f, steps):
    """Thin white hair, a straight nose, and a moustache that has the say: the mouth is only seen when words come out."""
    raw = f.s.pose['expr']
    express(f, {'normal': 'composed', 'neutral': 'composed', 'fight': 'composed', 'easy': 'composed', 'shout': 'talk_b', 'effort': 'composed', 'ko': 'breath', 'pain_open': 'surprised'})
    glad = raw in ('happy', 'smile', 'grin', 'laugh', 'tender', 'bliss')
    low = {'sad': 0.05, 'tired': 0.03, 'pain': 0.03, 'angry': 0.02}.get(raw, 0.0)
    up = -low
    f.L.brow = (170, 168, 200)
    own_nose(f, [(0.95, 0.12), (0.98, 0.10), (1.10, 0.24), (1.21, 0.43), (1.17, 0.55), (1.02, 0.57), (0.86, 0.50)], [(0.99, 0.08), (1.08, 0.20), (1.21, 0.43), (1.17, 0.55), (1.08, 0.56)], [(1.08, 0.56), (0.96, 0.58)])
    if glad:
        lined(f, [(0.02, 0.24), (-0.08, 0.20)], [(0.02, 0.32), (-0.08, 0.34)], [(0.16, 0.50), (0.32, 0.45), (0.48, 0.50)])
    else:
        lined(f, [(0.14, 0.46), (0.30, 0.52), (0.46, 0.47)], [(0.10, 0.58), (0.20, 0.72), (0.18, 0.86)])

    def mouth(g, e):
        m = e['mouth']
        if glad or m in ('line', 'firm', 'smile', 'soft', 'smirk', 'frown', 'wavy', 'slack', 'grit', 'grimace', 'shy', 'lips'):
            return
        ry = {'open_small': 0.05, 'talk_wide': 0.085, 'O': 0.09, 'awe': 0.075}.get(m, 0.07)
        q = g.mask(polys=[f.H_ell(0.68, 0.90, 0.11 if m != 'O' else 0.085, ry)])
        g.paint_flat(q, (92, 30, 44))
        g.line(f.HP(ellipse_pts(0.68, 0.90, 0.11 if m != 'O' else 0.085, ry, 0, 14)), 0.8, f.L.skin.shadow, closed=True)
    f.mouth = mouth

    def hair():
        hm = WHITE
        head_piece(f, [[(-0.24, -0.30), (-0.20, 0.00), (-0.34, 0.10), (-0.44, 0.40), (-0.70, 0.66), (-0.98, 0.42), (-1.10, 0.02), (-1.04, -0.46), (-0.78, -0.82), (-0.30, -1.06), (0.30, -1.08), (0.72, -0.84),
                         (0.86, -0.58), (0.52, -0.76), (0.12, -0.74), (-0.06, -0.52)]], hm, shade=0.30, hi=0.0,
                   strands=[[(0.60, -0.82), (0.10, -0.94), (-0.46, -0.74)], [(-0.30, -0.44), (-0.66, -0.26), (-0.90, 0.10)], [(-0.44, -0.02), (-0.70, 0.14), (-0.82, 0.40)], [(-0.16, -0.62), (-0.56, -0.60), (-0.88, -0.28)]])
    f.front_hair, steps = hair, behind_head(steps)

    def stache():
        if glad:                                                        # full in the middle, and both ends go up
            near = [(0.92, 0.55), (0.74, 0.52), (0.54, 0.56), (0.34, 0.66), (0.18, 0.67), (0.09, 0.57), (0.09, 0.44), (-0.03, 0.42), (-0.09, 0.58), (-0.01, 0.76), (0.18, 0.86), (0.40, 0.86), (0.64, 0.83), (0.88, 0.74)]
            far = [(0.88, 0.55), (1.04, 0.55), (1.16, 0.64), (1.25, 0.61), (1.28, 0.48), (1.38, 0.46), (1.42, 0.61), (1.32, 0.77), (1.16, 0.83), (1.00, 0.81), (0.86, 0.74)]
            fs, ns = [[(0.96, 0.64), (1.12, 0.73), (1.30, 0.64)]], [[(0.82, 0.62), (0.58, 0.65), (0.36, 0.76), (0.12, 0.76), (0.01, 0.60)], [(0.82, 0.70), (0.62, 0.74), (0.44, 0.81)], [(0.76, 0.56), (0.62, 0.58), (0.48, 0.64)]]
        else:
            near = [(0.92, 0.55), (0.70, 0.53), (0.46, 0.58 - 0.3 * up), (0.20, 0.70 - 0.8 * up), (0.00, 0.86 - 1.6 * up), (0.10, 0.93 - 1.5 * up), (0.36, 0.92 - 0.8 * up), (0.62, 0.86 - 0.2 * up), (0.88, 0.76)]
            far = [(0.88, 0.55), (1.04, 0.56), (1.20, 0.68 - 0.7 * up), (1.30, 0.86 - 1.6 * up), (1.20, 0.91 - 1.3 * up), (1.02, 0.86 - 0.5 * up), (0.86, 0.76)]
            fs, ns = [[(0.96, 0.62), (1.10, 0.70 - 0.5 * up), (1.20, 0.82 - 1.2 * up)]], [[(0.80, 0.62), (0.54, 0.67 - 0.2 * up), (0.26, 0.80 - 0.9 * up)], [(0.82, 0.70), (0.60, 0.77 - 0.2 * up), (0.36, 0.86 - 0.7 * up)]]
        for pts, st in ((far, fs), (near, ns)):
            g = f.cv.group(line_tx=0.85)
            g.fill(g.mask(polys=[f.HP(catmull(pts, True, 5))]), WHITE, shade=0.30, hi=0.0)
            for l_ in st:
                g.line(f.HP(catmull(l_, False, 4)), 0.8, WHITE.shadow)
            g.commit()
    return insert(steps, 'head', 'moustache', stache)


def gum_boots(f, steps):
    """Rubber boots, olive green, to the calf, a pale lip and a pale sole. He does not trust it."""
    def ex(name, cov):
        side = leg_parts(f, name)[0]
        s, far = f.s, side == 'f'
        hj, kn, an, r0, r1, r2 = leg_of(f, side)
        toe = math.radians(s.toe_n if side == 'n' else s.toe_f)
        k = f.b['foot']
        T = lambda x, y: add(an, rot((x * k, y * k), toe))
        m_ = f._far(f.L.shoe, far)
        top = lerp(an, kn, 0.66)
        d = norm(sub(top, an))
        n = perp(d)
        n = n if n[0] > 0 else mul(n, -1)
        g = f.cv.group()
        g.fill(g.mask(polys=[[add(top, mul(n, -2.35)), add(top, mul(n, 2.45)), add(an, mul(n, 1.95)), add(an, mul(n, -1.85))],
                             catmull([T(-1.9, -1.4), T(-2.0, 0.7), T(-1.7, 1.55), T(3.7, 1.55), T(4.9, 0.9), T(4.6, -0.2), T(2.9, -1.0), T(1.6, -1.9)], True, 4)]), m_, shade=0.9, hi=0.45)
        g.paint_flat(g.mask(polys=[[T(-2.3, 0.85), T(5.2, 0.85), T(5.2, 2.0), T(-2.3, 2.0)]]) * (g.img_a > 0.5), f._far(Mat((216, 200, 146)), far).base)
        g.line([add(an, mul(n, -1.2)), T(0.6, -0.6), T(2.6, -0.7)], 0.8, m_.shadow)
        if not far:
            g.line([T(2.6, -0.5), T(3.8, 0.0)], 1.0, (214, 228, 178))
        a, c = add(top, mul(n, -2.6)), add(top, mul(n, 2.7))
        g.fill(g.mask(polys=[seg_quad(a, c, 0.62, 0.62)]), f._far(Mat((196, 204, 142), (130, 146, 104)), far), shade=0.2, hi=0.0)
        g.commit()
    return after(steps, ('leg_f', 'lower'), ex)(f)


def long_coat(f, jm, drop, flare, folds=4, reach=0.9, hi=0.5):
    """What all the long coats here share: cloth from the shoulders over both knees. -> group, mask, hem points, lower end of the front edge"""
    s = f.s
    g = f.cv.group(occlude=0.3)
    poly, hem = panel(f, drop, flare, reach=reach)
    body = g.mask(polys=[f.torso_points(expand=0.6)]) * g.mask(polys=[f.halfplane(add(s.hip, mul(s.up, 0.6)), s.up)])
    m = g.fill(np.maximum(body, g.mask(polys=[poly])), jm, shade=1.3, hi=hi)
    skirt_folds(f, g, hem, jm, folds, gold=False)
    if len(hem) > 1:
        a, c = (hem[0], hem[-1]) if hem[0][0] < hem[-1][0] else (hem[-1], hem[0])
        low = lerp(a, c, 0.68)
    else:
        low = hp(f, -8.0, 1.0)
    return g, m, hem, low


def frock(f, J_, jm):
    """A navy frock coat from 1931: green at collar, cuffs and seams, brass buttons, the chain of the watch from the third one to the pocket."""
    s, b = f.s, f.b
    c, ln = b['chest'], b['torso']
    g, m, hem, low = long_coat(f, jm, 3.2, 2.1)
    x = c * 0.34
    edge = [at(f, 1.4, c * 0.72), at(f, 3.6, x + 0.2), hp(f, 3.4, x - 0.2), low]
    g.line([add(p, mul(s.fwd, -0.6)) for p in edge[1:]], 1.5, SEAM.light)
    g.line(edge, 1.0, jm.ink)
    if len(hem) > 1:
        w = hp(f, 3.0, 0.0)
        g.line([lerp(p, w, 1.0 / max(6.0, math.dist(p, w))) for p in hem], 1.1, SEAM.light)
    g.line([at(f, 2.0, -b['back'] * 0.55), at(f, 6.6, -b['back'] * 0.40), hp(f, 3.6, -b['waist'] * 0.42), hp(f, -2.0, -b['hip'] * 0.75)], 1.1, SEAM.light, 0.9)
    g.line([hp(f, 3.4, -b['waist'] - 1.0), hp(f, 3.0, 0.0), hp(f, 3.4, b['waist'] + 1.2)], 0.9, jm.shadow)
    for i in range(4):
        button(g, at(f, 4.0 + i * (ln - 8.0) / 3.0, x + 1.15), 0.62)
    button(g, hp(f, 3.0, -b['waist'] * 0.30), 0.5)
    g.commit()
    if not s.pose.get('watch') and abs(s.lean) < 60:
        g = f.cv.group(inner_line=False)
        a, p = at(f, 4.0 + 1.0 * (ln - 8.0) / 3.0 * 1.5, x + 1.0), at(f, ln * 0.62, -c * 0.30)
        d = f.drag('hem', 0.3)
        q = catmull([a, add(lerp(a, p, 0.5), (0.4 * d[0], 2.3)), p], False, 8)
        g.line(q, 2.0, GOLDM.shadow, clip_to_group=False)
        g.line(q, 1.0, GOLDM.light, clip_to_group=False)
        g.commit()
    g = f.cv.group(line_tx=0.9)                                         # white shirt front and a black bow, then the green collar with its cord
    q = lambda v, u: add(add(s.neck_base, mul(s.fwd, v * b['w'])), mul(s.up, u))
    g.fill(g.mask(polys=[[q(0.2, 0.9), q(3.2, 0.5), q(3.7, -3.0), q(1.6, -3.4)]]), WHITEM, shade=0.3, hi=0.0)
    g.commit()
    g = f.cv.group()
    pts = [q(-2.6, -0.8), q(-2.3, 2.1), q(0.2, 1.8), q(1.9, 1.1), q(2.2, -1.0), q(1.5, -4.2), q(0.2, -2.0)]
    g.fill(g.mask(polys=[catmull(pts, True, 3)]), SEAM, shade=0.5, hi=0.35)
    braid(g, [q(-2.2, 1.6), q(0.2, 1.3), q(1.7, 0.5), q(1.75, -1.2)], 1.0)
    g.line([q(-2.6, -0.8), q(0.2, -2.0), q(1.5, -4.2)], 0.9, SEAM.ink)
    g.commit()
    from wear_strands import bow_of
    bow_of(f, q(2.7, -0.7), 1.55, BLACKM, ang=math.radians(s.lean * 0.9))


def frock_cuffs(f, steps):
    def ex(name, cov):
        far = arm_side(name) == 'f'
        sh, el, wr, r0, r1, r2 = arm_of(f, arm_side(name))
        band(f, lerp(el, wr, 0.56), lerp(el, wr, 0.90), r2 + 1.1, r2 + 1.0, f._far(SEAM, far), shade=0.5, hi=0.3)
        g = overlay(f)
        n = perp(norm(sub(wr, el)))
        gold = f._far(GOLDM, far)
        for t in (0.62, 0.80):
            c = lerp(el, wr, t)
            q = [add(c, mul(n, r2 + 1.0)), add(c, mul(n, -r2 - 1.0))]
            g.line(q, 2.0, gold.shadow)
            g.line(q, 1.1, gold.base)
        g.commit()
    return after(steps, ('arm_n', 'arm_f'), ex)(f)


wear.COATS['s_frock'] = frock
wear.WEAR.update(sea=sea, arthur_face=arthur_face, rubber_boots=gum_boots, frock_cuffs=frock_cuffs)


def held_last(frames, fps=5, **kw):
    return dict(dict(frames=frames, fps=fps, loop=False, vel=STILL, drag=0.5), **kw)


def on_chest(a, r=13.6):
    """Where the hand of a straight arm is, a = degrees above the horizontal."""
    a = math.radians(a)
    return ('chest', 1.6 - r * math.sin(a), 0.6 + r * math.cos(a))


def arthur_anims(A):
    base = dict(hip=(0.0, -17.85), twist=0.45, lean=0.0, tilt=-2.5, fn=(1.8, 0.0), ff=(-2.4, 0.0), expr='composed')
    tuck = dict(flag='tuck', hn=(6.6, -22.6), hand_n='relax', eb_n='back', fist_ang_n=-8.0, hf=(1.8, -17.6), hand_f='relax', eb_f='back')
    free = dict(flag='tuck_f', hf=(8.2, -23.4), hand_f='relax', eb_f='back', fist_ang_f=-8.0, hn=(3.0, -17.2), hand_n='relax', eb_n='back')

    def sunk(d, kw):                                                    # what is not said otherwise moves with the hips
        x, y = kw['hip'][0] - base['hip'][0], kw['hip'][1] - base['hip'][1]
        return dict(d, hn=(d['hn'][0] + x, d['hn'][1] + y), hf=(d['hf'][0] + x, d['hf'][1] + y))

    def Z(**kw):
        return S(**dict(dict(base, **(sunk(tuck, kw) if 'hip' in kw else tuck)), **kw))

    def F(**kw):                                                        # the flag has gone under the far arm: the near hand is free
        return S(**dict(dict(base, **(sunk(free, kw) if 'hip' in kw else free)), **kw))
    A['idle'] = dict(A['idle'], frames=[Z(hip=(0.0, -17.8 - 0.22 * math.sin(2 * math.pi * i / 6)), blink=i == 3) for i in range(6)])
    A['stand'] = seqs([Z(), Z(hip=(0.0, -18.05), tilt=-3.0)], seq=[0, 0, 0, 1, 1, 1], fps=4)
    fr, v = poses.cycle(8, 26.0, 0.63, 2.0, 0.0, 'civ', 'composed', base=RELAX)
    A['walk'] = dict(frames=[dict(p, twist=0.45 + 0.5 * p['twist'], tilt=p['tilt'] - 2.0, **star(tuck, 'flag', 'hand_n', 'eb_n', 'fist_ang_n'), hn=(6.6, -22.6 + 0.3 * math.sin(i * math.pi / 2)), act=True)
                             for i, p in enumerate(fr)], fps=12, loop=True, stride=26.0, vel=v)
    fr, v = poses.cycle(8, 40.0, 0.40, 5.0, 3.0, 'run', 'surprised', run=True, base=RELAX)
    hold = dict(hn_at=('head', -0.66, -0.66), hand_n='open', eb_n='back', fist_ang_n=-70.0)
    A['run'] = dict(frames=[dict(p, twist=0.45, tilt=-3.0, flag='tuck_f', hf=(8.2, -23.6 + 0.6 * math.sin(i * math.pi / 2)), hand_f='relax', eb_f='back', fist_ang_f=-8.0, act=True, **hold) for i, p in enumerate(fr)],
                    fps=15, loop=True, stride=40.0, vel=v)
    say = dict(hand_f='open', eb_f='down')
    A['talk'] = dict(frames=[Z(), Z(expr='talk', hf=(9.6, -25.6), fist_ang_f=-14.0, **say), Z(expr='talk_b', hf=(10.4, -27.2), fist_ang_f=-22.0, tilt=-5.0, **say), Z(expr='talk', hf=(8.0, -22.6), fist_ang_f=-6.0, **say)],
                     fps=5, loop=True, vel=STILL)

    def w(x, y, **kw):
        return F(**dict(dict(hn=(x, y), hand_n='open', eb_n='down', fist_ang_n=-22.0, watch=True), **kw))
    A['watch'] = held_last([F(hn_at=('chest', 9.4, 3.6), hand_n='relax', eb_n='back', fist_ang_n=10.0, tilt=5.0, look=(0.8, 0.9)), w(9.0, -26.4, tilt=9.0, look=(1.0, 0.8)),
                            w(9.6, -29.4, tilt=11.0, look=(0.9, 0.7), expr='busy'), w(9.4, -28.6, tilt=2.0, expr='smile', look=(1.0, 0.1))], seq=[0, 1, 2, 2, 2, 3], fps=5)

    def a(x, y, ang, **kw):
        return Z(**dict(dict(hf=(x, y), hand_f='open', eb_f='down', fist_ang_f=ang), **kw))
    A['answer'] = seqs([Z(tilt=-6.0, look=(-0.9, 0.0), expr='surprised', lean=-2.0), a(8.6, -24.0, -10.0, tilt=3.0, lean=3.0), a(12.2, -27.6, -14.0, expr='talk', lean=4.0, tilt=2.0),
                        a(12.8, -28.8, -24.0, expr='talk_b', lean=3.0, tilt=-1.0)], seq=[0, 0, 1, 2, 3, 2, 3], loop_from=3, fps=6)
    stick = dict(hand_n='fist', eb_n='down', hf_at=('hip', -1.05, 2.0), hand_f='relax', eb_f='back')
    A['flag_tap'] = held_last([Z(**dict(stick, flag=('hand', 78.0), hn=(9.8, -24.6), tilt=4.0, look=(1.0, 0.7), bounds=(-8.0, -56.0, 24.0, 4.0))),
                               Z(**dict(stick, flag=('hand', 84.0), hn=(10.4, -15.4), tilt=6.0, lean=3.0, look=(1.0, 0.7), bounds=(-8.0, -56.0, 24.0, 4.0))),
                               Z(**dict(stick, flag=('hand', 84.0), hn=(10.4, -15.4), tilt=-4.0, lean=1.0, expr='talk', bounds=(-8.0, -56.0, 24.0, 4.0)))], seq=[0, 1, 0, 1, 2, 2], fps=9, contact=1)

    def wave(ang, way, ph, **kw):
        over = 62.0 < ang < 170.0
        return Z(**dict(dict(flag=('open', ang, way, ph), hn_at=on_chest(ang), hand_n='fist', eb_n='down', fist_ang_n=-ang, near_arm_back=over, hf=(0.6, -16.9), hand_f='relax', eb_f='back', twist=0.5 if over else 0.15, lean=-1.0,
                             tilt=-6.0, look=(1.0, -0.4), bounds=(-46.0, -78.0, 46.0, 3.0)), **kw))
    # out of the low front, over the cap to the back and down again, with a straight arm: 8 pictures in 70 ticks
    A['flag_wave'] = dict(frames=[wave(-24.0, -100.0, 0.0), wave(8.0, -78.0, 1.0), wave(36.0, -44.0, 2.0), wave(92.0, 12.0, 3.0), wave(132.0, 60.0, 4.0), wave(108.0, 196.0, 2.6), wave(40.0, 122.0, 1.2), wave(10.0, 98.0, 0.2)],
                          fps=7, loop=True, vel=STILL, drag=0.6)

    def ph(k, y, **kw):
        return S(**dict(dict(base, hn_at=('head', 0.10, 0.84), hand_n='fist', eb_n='fwd', arm_n=(0.66, 1.0), fist_ang_n=-114.0, prop=('receiver',), hf_at=('chest', y, 5.6), hand_f='open', eb_f='down', fist_ang_f=96.0, far_arm_front=True,
                             hip=(0.0, -17.8 - 0.2 * k), look=(0.7, 0.3)), **kw))
    A['phone'] = seqs([ph(0.0, 6.0, expr='surprised'), ph(1.0, 9.0), ph(0.5, 12.0, expr='talk'), ph(0.4, 11.0, expr='talk_b', tilt=-5.0)], seq=[0, 0, 1, 1, 2, 3, 2, 3, 1, 1], loop_from=2, fps=5)
    cap = dict(bounds=(-16.0, -64.0, 26.0, 1.0))
    A['cap_off'] = held_last([F(tilt=0.0, hn_at=('head', 0.95, -0.42), eb_n='down', fist_ang_n=-115.0, **cap), F(lean=1.0, tilt=3.0, hn=(10.0, -39.0), eb_n='down', fist_ang_n=-30.0, hat_off=True, hat_ang=-24.0, **cap),
                              F(lean=1.0, tilt=6.0, hn_at=('chest', 7.0, 4.4), eb_n='down', fist_ang_n=-14.0, hat_off=True, hat_ang=-8.0, look=(1.0, 0.5), **cap),
                              F(lean=2.0, tilt=11.0, hn_at=('chest', 7.4, 4.2), eb_n='down', fist_ang_n=-14.0, hat_off=True, hat_ang=-6.0, expr='tired', look=(1.0, 0.7), **cap)], fps=4)

    def sit(**kw):
        return S(**dict(dict(base, seat=14.0, hip=(-4.6, 3.4), lean=0.0, tilt=-2.0, fn=(6.4, 0.0), ff=(8.2, 0.0), flag='tuck', hn=(4.4, -20.6), hand_n='relax', eb_n='back', fist_ang_n=-6.0, hf_at=('thigh_f', 0.86, 1.4), hand_f='relax',
                             eb_f='back'), **kw))
    down = dict(flag='tuck', hand_n='relax', eb_n='back', fist_ang_n=-8.0, hand_f='relax', eb_f='back')
    A['sit'] = held_last([S(**dict(base, hip=(-1.6, -16.4), lean=11.0, tilt=5.0, look=(0.6, 0.9), fn=(4.6, 0.0), ff=(5.6, 0.0), hn=(7.6, -22.0), hf=(5.4, -18.4), **down)),
                          S(**dict(base, hip=(-4.0, -14.0), lean=20.0, tilt=5.0, look=(0.6, 0.9), fn=(6.0, 0.0), ff=(7.6, 0.0), hn=(7.4, -20.0), hf=(8.4, -17.0), expr='busy', **down)),
                          sit(lean=10.0, tilt=2.0, hn=(5.6, -20.0), expr='breath'), sit()], fps=3)
    A['sit_talk'] = seqs([sit(expr='talk', hf_at=None, hf=(8.2, -24.6), hand_f='open', eb_f='down', fist_ang_f=-16.0), sit(expr='talk_b', hf_at=None, hf=(9.0, -26.0), hand_f='open', eb_f='down', fist_ang_f=-24.0, tilt=-5.0, lean=-1.0)], fps=5)
    lt = dict(lantern=True, hand_n='fist', bounds=(-14.0, -62.0, 28.0, 2.0))
    A['lantern'] = held_last([F(hn=(6.0, -18.0), eb_n='back', **lt), F(hn=(11.4, -25.0), eb_n='down', tilt=1.0, **lt), F(hn=(14.0, -34.0), eb_n='down', tilt=-5.0, look=(1.0, -0.3), **lt),
                              F(hn=(13.6, -39.6), eb_n='down', tilt=-8.0, lean=-1.0, look=(1.0, -0.5), **lt)], fps=5)
    st = dict(fn=(0.6, 0.0), ff=(-0.8, 0.0), hip=(0.0, -18.15), tilt=-7.0, look=(1.0, -0.15), hf_at=('hip', 0.35, -2.6), fist_ang_f=88.0, hn=(5.6, -24.2))
    A['attention'] = seqs([Z(**st), Z(**dict(st, hip=(0.0, -18.0)))], seq=[0, 0, 0, 1, 1], fps=4)

    def o(x, y, **kw):
        return F(**dict(dict(hn=(x, y), hand_n='open', eb_n='down', fist_ang_n=-8.0, sgift='ticket'), **kw))
    A['offer'] = held_last([F(hn_at=('chest', 5.0, 4.0), eb_n='down', fist_ang_n=-120.0, tilt=4.0, look=(1.0, 0.8)), o(8.4, -24.0, tilt=6.0, look=(1.0, 0.8)), o(13.2, -26.2, lean=4.0, tilt=2.0),
                            o(14.0, -26.8, lean=5.0, tilt=0.0, expr='smile')], fps=5)

    def wr(x, y, dk='stand', **kw):
        return S(**dict(dict(base, lean=7.0, tilt=9.0, look=(1.0, 0.9), expr='busy', hn_at=('abs', x, y), hand_n='fist', eb_n='down', fist_ang_n=24.0, pen=True, desk=dk, hf_at=('abs', 9.4, -25.4), hand_f='relax', eb_f='down', fist_ang_f=6.0,
                             bounds=(-12.0, -56.0, 27.0, 1.0)), **kw))
    for n, dk in (('write', 'stand'), ('write_book', 'book')):
        A[n] = seqs([wr(13.6, -29.0, dk), wr(15.4, -29.6, dk), wr(17.2, -29.8, dk), wr(14.4, -33.0, dk, tilt=2.0, look=(1.0, 0.1), expr='composed')], seq=[0, 1, 2, 0, 1, 2, 0, 1, 2, 3, 3, 3], fps=5)
    A['look_down'] = seqs([Z(tilt=17.0, lean=3.0, look=(1.0, 1.0)), Z(tilt=18.0, lean=3.4, hip=(0.0, -18.0), look=(1.0, 1.0), blink=True)], seq=[0, 0, 0, 0, 0, 1], fps=4)
    # ---- with great dignity: the cap stays on, the flag stays under the arm, and nobody mentions it
    hat = dict(hn_at=('head', -0.66, -0.66), hand_n='open', eb_n='back', fist_ang_n=-70.0)
    A['hurt_high'] = dict(A['hurt_high'], frames=[F(hip=(-1.6, -17.4), lean=-9.0, tilt=-9.0, fn=(4.2, 0.0), ff=(-5.0, 0.0), expr='surprised', **hat), F(hip=(-2.2, -17.2), lean=-12.0, tilt=-10.0, fn=(4.2, 0.0), ff=(-5.4, 0.0), expr='pain', **hat),
                                                  F(hip=(-1.0, -17.6), lean=-3.0, tilt=-3.0, fn=(3.2, 0.0), ff=(-4.0, 0.0), **hat)])
    A['hurt_low'] = dict(A['hurt_low'], frames=[F(hip=(-1.4, -16.8), lean=16.0, tilt=2.0, hn_at=('chest', 10.0, 4.6), eb_n='down', fist_ang_n=170.0, expr=e, fn=(4.0, 0.0), ff=(-4.6, 0.0)) for e in ('surprised', 'pain')] +
                         [F(hip=(-0.6, -17.4), lean=6.0, tilt=0.0, hn_at=('chest', 10.0, 4.6), eb_n='down', fist_ang_n=170.0)])
    A['hurt_back'] = dict(A['hurt_back'], frames=[F(hip=(1.6, -17.2), lean=12.0, tilt=-10.0, fn=(6.6, 0.0), ff=(-4.0, 0.0), toe_f=24.0, expr=e, **hat) for e in ('surprised', 'pain')] + [F(hip=(0.6, -17.6), lean=4.0, fn=(4.0, 0.0), **hat)])

    def fl(lean=2.0, **kw):                                             # he sits on the platform, bolt upright, legs out
        return F(**dict(dict(hip=(-5.0, -4.2), lean=lean, tilt=-3.0, fn=(12.0, -0.6), ff=(10.4, -0.8), toe_n=-62.0, toe_f=-56.0, lift_n=True, lift_f=True, hf=(3.6, -11.0), bounds=(-24.0, -44.0, 26.0, 3.0)), **kw))
    A['knockdown'] = dict(A['knockdown'], frames=[F(hip=(-1.8, -17.4), lean=-14.0, tilt=-10.0, fn=(6.0, -3.0), ff=(-2.0, 0.0), toe_n=-24.0, lift_n=True, expr='surprised', **hat),
                                                  F(hip=(-3.6, -11.6), lean=-12.0, tilt=-6.0, fn=(9.0, -5.4), ff=(6.4, -3.6), toe_n=-44.0, toe_f=-34.0, lift_n=True, lift_f=True, expr='surprised', **hat),
                                                  fl(-10.0, expr='pain', **hat), fl(-2.0, tilt=0.0, expr='surprised', **hat), fl(2.0, **hat)])
    rest = dict(hn_at=('thigh_n', 0.72, 1.4), hand_n='relax', eb_n='back')
    A['down'] = seqs([fl(1.0, **rest), fl(2.0, tilt=-4.0, blink=True, **rest)], seq=[0, 0, 0, 0, 0, 1], fps=4)
    A['getup'] = dict(A['getup'], frames=[fl(14.0, hn_at=('abs', -10.0, -1.6), hand_n='open', eb_n='back', expr='busy'),
                                          F(hip=(-2.4, -10.4), lean=16.0, tilt=0.0, fn=(4.6, 0.0), ff=(-7.0, -1.0), toe_f=62.0, lift_f=True, hn_at=('thigh_n', 0.9, 1.0), eb_n='down', expr='busy'),
                                          F(hip=(-1.0, -15.4), lean=9.0, fn=(4.0, 0.0), ff=(-4.0, 0.0), hn_at=('thigh_n', 0.8, 1.0), eb_n='back'), F(hn_at=('chest', 8.0, 4.4), hand_n='open', eb_n='down', fist_ang_n=120.0)])
    A['dizzy'] = dict(A['dizzy'], frames=[F(hip=(x, -17.6), lean=2.5 * x, tilt=-3.0 * x, fn=(3.0, 0.0), ff=(-3.0, 0.0), expr='dizzy', **hat) for x in (-0.9, 0.0, 0.9, 0.0)])
    return A


# ============================================================================= Miss Crisp

def crisp_face(f, steps):
    raw = f.s.pose['expr']
    express(f, {'normal': 'composed', 'neutral': 'composed', 'happy': 'tender', 'smile': 'tender', 'grin': 'tender', 'shout': 'fight', 'effort': 'fight', 'laugh': 'bliss'})
    f.loose_hair = raw == 'happy' and f.portrait
    if f.loose_hair:
        f.portrait_expr_override = dict(GLAD, mouth='soft')
    own_nose(f, [(0.95, 0.12), (0.98, 0.10), (1.11, 0.24), (1.23, 0.36), (1.17, 0.47), (1.00, 0.54), (0.86, 0.48)], [(0.98, 0.09), (1.09, 0.21), (1.23, 0.36), (1.17, 0.47), (1.06, 0.52)], [(1.06, 0.52), (0.94, 0.55)])
    lined(f, [(0.16, 0.47), (0.31, 0.52), (0.46, 0.47)], [(0.44, 0.62), (0.38, 0.72), (0.41, 0.82)], [(0.06, 0.62), (0.18, 0.68), (0.30, 0.66)])
    f.L.brow = (120, 116, 150)
    old = f.mouth

    def mouth(g, e):
        if e['mouth'] in ('line', 'firm', 'frown', 'smile', 'soft'):
            g.paint_flat(g.mask(polys=[f.HP(catmull([(0.50, 0.735), (0.60, 0.70), (0.66, 0.715), (0.72, 0.70), (0.80, 0.73), (0.66, 0.79)], True, 4))]), (190, 84, 92))
        old(g, e)
    f.mouth = mouth
    return steps


def tight_bun(f, steps):
    """Gray hair, drawn back so tightly that her eyebrows know about it, and a knot like a ball on the top of the back of the head."""
    hm = Mat((186, 190, 212), (124, 126, 168), (236, 240, 252))
    f.front_hair = lambda: None

    def bun():
        g = f.cv.group()
        c = (-0.92, -0.98)
        g.fill(g.mask(polys=[f.H_ell(c[0], c[1], 0.47, 0.44, -20)]), hm, shade=0.9, hi=0.5)
        for r, a0, a1 in ((0.32, 0.4, 4.4), (0.17, 2.0, 6.2)):
            g.line(f.HP(ellipse_pts(c[0], c[1], r, r * 0.94, -0.35, 16, a0, a1)), 0.9, hm.shadow)
        g.commit()
        g = f.cv.group(line_tx=0.8)
        g.fill(g.mask(polys=[f.HP(seg_quad((-1.44, -0.72), (-0.44, -1.34), 0.045, 0.045))], circles=[(*f.H((-0.42, -1.36)), 0.10 * f.R)]), RED, shade=0.0, hi=0.0)
        g.commit()
    steps = behind_head(steps, bun)

    def front():
        head_piece(f, [[(-0.16, -0.36), (-0.22, 0.00), (-0.34, 0.06), (-0.40, 0.36), (-0.62, 0.62), (-0.90, 0.46), (-1.08, 0.06), (-1.07, -0.44), (-0.82, -0.84), (-0.36, -1.06), (0.20, -1.09), (0.66, -0.92),
                         (0.90, -0.62), (0.80, -0.56), (0.46, -0.66), (0.10, -0.60)]], hm, shade=0.34, hi=0.26,
                   strands=[[(0.72, -0.70), (0.20, -0.90), (-0.40, -0.92), (-0.80, -0.78)], [(0.30, -0.64), (-0.16, -0.72), (-0.66, -0.66), (-0.92, -0.60)], [(-0.18, -0.26), (-0.52, -0.40), (-0.90, -0.54)],
                            [(-0.38, 0.14), (-0.66, -0.06), (-0.98, -0.36)], [(-0.62, 0.52), (-0.86, 0.20), (-1.02, -0.20)]])
        if f.loose_hair:
            c = catmull([(0.34, -0.90), (0.62, -0.98), (0.86, -0.80), (0.92, -0.52), (1.06, -0.34), (1.24, -0.30), (1.32, -0.42)], False, 6)
            g = f.cv.group(line_tx=0.8)
            g.fill(g.mask(polys=[f.HP(ribbon(c, [0.012 + 0.075 * math.sin(math.pi * min(1.0, 0.04 + k / (len(c) - 1.0))) for k in range(len(c))]))]), hm, shade=0.0, hi=0.12)
            g.commit()
        g = f.cv.group(line_tx=0.7)
        g.fill(g.mask(circles=[(*f.H((-0.27, 0.50)), 0.10 * f.R)]), WHITE, shade=0.0, hi=0.0)
        g.commit()
    return insert(steps, 'head', 'hair', front)


def kettle_coat(f, J_, jm):
    """Without one crease. Red piping, five buttons, a white collar, the punch on its ribbon, the keys sorted by size, and the cloth."""
    s, b = f.s, f.b
    c, ln, p = b['chest'], b['torso'], s.pose
    g, m, hem, low = long_coat(f, jm, 3.6, 0.9, folds=2, reach=0.95)
    x = c * 0.36
    edge = [at(f, 1.6, c * 0.7), at(f, 3.4, x), hp(f, 3.6, x - 0.3), low]
    g.line([add(q, mul(s.fwd, -0.5)) for q in edge[1:]], 1.4, RED.base)
    g.line(edge, 0.9, jm.ink)
    if len(hem) > 1:
        w = hp(f, 3.0, 0.0)
        g.line([lerp(q, w, 1.0 / max(6.0, math.dist(q, w))) for q in hem], 1.2, RED.base)
    q = [hp(f, 5.2, -9.0), hp(f, 4.8, 0.0), hp(f, 5.2, 9.0), hp(f, 3.5, 9.0), hp(f, 3.1, 0.0), hp(f, 3.5, -9.0)]
    g.fill(g.mask(polys=[q]) * m, BLACKM, shade=0.4, hi=0.0)
    bk = hp(f, 4.1, x + 0.4)
    g.fill(g.mask(polys=[[add(bk, add(mul(s.fwd, i), mul(s.up, j))) for i, j in ((-1.0, -1.0), (1.0, -1.0), (1.0, 1.0), (-1.0, 1.0))]]), GOLDM, shade=0.2, hi=0.2)
    for i in range(4):
        button(g, at(f, 4.0 + i * (ln - 9.6) / 3.0, x + 1.1), 0.52)
    g.line([at(f, 2.4, -b['back'] * 0.5), at(f, 7.4, -b['back'] * 0.42), hp(f, 5.2, -b['waist'] * 0.45)], 0.8, jm.shadow)
    g.commit()
    if abs(s.lean) < 60:
        d = f.drag('chain', 1.0)
        dn = lambda o, k: add(o, (d[0] * k * 0.25, k))
        r = hp(f, 3.4, -b['waist'] * 0.45)                               # the ring: four keys, the smallest in front
        g = f.cv.group(line_tx=0.75)
        g.line(ellipse_pts(*dn(r, 1.0), 1.15, 1.2, 0, 14), 1.0, GOLDM.base, closed=True, clip_to_group=False)
        for i, k in enumerate((5.6, 4.7, 3.9, 3.1)):
            a = add(dn(r, 1.8), (-1.5 + i * 0.95, 0.0))
            e = add(a, (d[0] * 0.3 - 0.4 + 0.2 * i, k))
            g.fill(g.mask(polys=[seg_quad(a, e, 0.36, 0.30), [add(e, (0, -1.3)), add(e, (0.95, -1.2)), add(e, (0.95, -0.2)), add(e, (0, 0.1))]]), GOLDM, shade=0.2, hi=0.15)
        g.commit()
        if p.get('cloth') is None:                                      # the cloth, folded over the belt
            r = hp(f, 4.4, b['waist'] * 0.52)
            g = f.cv.group(line_tx=0.8)
            pts = [r, add(r, (2.3, -0.2)), add(dn(r, 6.4), (2.7, 0.0)), add(dn(r, 7.2), (1.2, 0.0)), add(dn(r, 6.4), (-0.5, 0.0))]
            g.fill(g.mask(polys=[pts]), WHITE, shade=0.5, hi=0.0)
            g.line([add(r, (1.2, 0.4)), add(dn(r, 6.4), (1.1, 0.0))], 0.8, WHITE.shadow)
            g.commit()
    g = f.cv.group()                                                    # collar
    q = lambda v, u: add(add(s.neck_base, mul(s.fwd, v * b['w'])), mul(s.up, u))
    g.fill(g.mask(polys=[catmull([q(-2.5, -0.6), q(-2.1, 2.3), q(0.4, 2.0), q(2.3, 1.2), q(3.4, -1.4), q(2.2, -3.0), q(0.6, -1.6)], True, 3)]), WHITEM, shade=0.45, hi=0.0)
    g.line([q(-1.9, 0.4), q(0.6, 0.1), q(2.2, -2.6)], 0.8, WHITEM.shadow)
    g.commit()
    if abs(s.lean) < 60:                                                # the ribbon, and the punch at its end
        d = f.drag('chain', 1.0)
        e = add(at(f, 7.6 if not f.portrait else 5.0, c * 0.30), (d[0] * 0.3 - 0.4, 0.0))
        g = f.cv.group(inner_line=False)
        for a in (q(-0.4, -1.0), q(2.6, -1.6)):
            g.line([a, e], 2.1, INK)
            g.line([a, e], 1.2, RED.base, clip_to_group=False)
        g.commit()
        if p.get('tool') is None:
            tool(f, add(e, (0.0, 2.0)), 90.0, 0.7, 0.72)


def crisp_cuffs(f, steps):
    """The gloves go over the sleeves, with a fold and one pearl button."""
    def ex(name, cov):
        far = arm_side(name) == 'f'
        sh, el, wr, r0, r1, r2 = arm_of(f, arm_side(name))
        band(f, lerp(el, wr, 0.66), lerp(el, wr, 0.98), r2 + 1.05, r2 + 0.7, f._far(WHITEM, far), shade=0.5, hi=0.0)
        g = overlay(f)
        n = perp(norm(sub(wr, el)))
        c = lerp(el, wr, 0.63)
        g.line([add(c, mul(n, r2 + 1.0)), add(c, mul(n, -r2 - 1.0))], 1.2, f._far(RED, far).base)
        g.dot(*lerp(el, wr, 0.82), 0.42, WHITEM.shadow)
        g.commit()
    return after(steps, ('arm_n', 'arm_f'), ex)(f)


wear.COATS['s_kettle'] = kettle_coat
wear.WEAR.update(crisp_face=crisp_face, tight_bun=tight_bun, crisp_cuffs=crisp_cuffs)


def crisp_anims(A):
    up = dict(hip=(0.0, -17.85), twist=0.4, lean=0.5, tilt=-5.0, fn=(1.4, 0.0), ff=(-2.0, 0.0), toe_n=-4.0, expr='composed')
    fold = dict(hn=(5.6, -21.4), hf=(6.8, -21.8), hand_n='relax', hand_f='relax', eb_n='back', eb_f='back')

    def Z(**kw):
        return S(**dict(dict(up, **fold), **kw))
    for an in A.values():                                               # she makes no fists
        for p in an['frames']:
            for h in ('hand_n', 'hand_f'):
                if p[h] == 'fist':
                    p[h] = 'open' if p.get('expr') != 'effort' else 'fist'
    halt = dict(hn=(5.2, -22.6), hand_n='fist', eb_n='back', tool=-24.0, hf=(11.6, -30.0), hand_f='open', eb_f='down', fist_ang_f=-76.0)
    A['idle'] = dict(A['idle'], frames=[Z(**dict(halt, hip=(-0.2, -17.2 - 0.3 * math.sin(2 * math.pi * i / 6)), lean=2.0, fn=(4.4, 0.0), ff=(-4.0, 0.0), hf=(11.6, -30.0 - 0.5 * math.sin(2 * math.pi * i / 6 - 0.7)), blink=i == 4,
                                                 expr='normal')) for i in range(6)])
    A['stand'] = _own_stand(dict(up, **fold))
    fr, v = poses.cycle(8, 32.0, 0.62, 2.0, 1.0, 'civ', 'composed', base=RELAX)
    A['walk'] = dict(A['walk'], frames=[dict(p, twist=p['twist'] * 0.5 + 0.4, tilt=p['tilt'] - 4.0, act=True) for p in fr], fps=13, stride=32.0, vel=v)
    A['run'] = dict(A['run'], frames=[dict(p, lean=p['lean'] * 0.45, tilt=-6.0, hand_n='open', hand_f='open', expr='composed') for p in A['run']['frames']])
    A['talk'] = dict(A['talk'], frames=[Z(), Z(expr='talk', hn=(9.8, -25.0), hand_n='open', eb_n='down', fist_ang_n=-12.0), Z(expr='talk_b', hn=(10.6, -30.0), hand_n='point', eb_n='down', fist_ang_n=-70.0, tilt=-7.0),
                                         Z(expr='talk', hn=(7.8, -22.0), eb_n='down')], fps=5)
    # the slap of a glove, the punch that clips, the cloth that cracks
    A['punch_a'] = dict(A['punch_a'], frames=[dict(p, hand_f='open', hand_n='relax', lean=p['lean'] * 0.6, fist_ang_f=a) for p, a in zip(A['punch_a']['frames'], (-70.0, -12.0, -10.0, -40.0))])
    A['punch_b'] = dict(A['punch_b'], frames=[dict(p, hand_n='fist', hand_f='open', tool=t, bite=b, lean=p['lean'] * 0.6, expr='busy') for p, t, b in zip(A['punch_b']['frames'], (-40.0, -4.0, -4.0, -20.0), (0.0, 0.0, 1.0, 1.0))])
    A['punch_c'] = dict(A['punch_c'], frames=[dict(p, hand_n='fist', cloth=a, lean=p['lean'] * 0.7, expr='fight') for p, a in zip(A['punch_c']['frames'], (200.0, 214.0, 28.0, 52.0, 8.0, -40.0))])
    for n, w in (('run_punch', (170.0, 6.0, -30.0)), ('jump_punch', (150.0, -20.0)), ('swing', None), ('sweep', None), ('slam', None)):
        if n in A:
            f_ = A[n]['frames']
            A[n] = dict(A[n], frames=[dict(p, hand_n='fist', cloth=(w or [-float(q['wang']) for q in f_])[i]) for i, p in enumerate(f_)])
    g_ = dict(hn=(-1.0, -20.0), hand_n='relax', eb_n='back', hf=(13.4, -33.0), hand_f='open', eb_f='down', fist_ang_f=-86.0, fn=(4.0, 0.0), ff=(-4.6, 0.0), twist=0.7)
    A['guard'] = dict(A['guard'], frames=[Z(**dict(g_, hip=(-0.6, -17.2), lean=-2.0, tilt=-6.0, expr='normal')), Z(**dict(g_, hip=(-1.2, -16.8), lean=-5.0, tilt=-7.0, hf=(12.4, -34.0), expr='composed'))])
    A['victory'] = dict(A['victory'], frames=[Z(), Z(hn_at=('chest', 9.0, 4.2), eb_n='down'), Z(hn_at=('chest', 9.0, 4.2), eb_n='down', lean=14.0, tilt=6.0, expr='bliss'), Z(expr='smile')][:len(A['victory']['frames'])] or None)

    def kn(k, **kw):                                                    # both knees on the tiles
        return S(**dict(dict(up, hip=(-5.0, -9.0), fn=(-10.4, -1.2), ff=(-9.0, -1.2), toe_n=70.0, toe_f=70.0, lift_n=True, lift_f=True, lean=4.0 + k, tilt=2.0, bounds=(-22.0, -46.0, 26.0, 2.0)), **kw))

    def wp(x, **kw):
        return kn(0.0, **dict(dict(lean=46.0 + 0.5 * x, tilt=-18.0, hn_at=('abs', 9.6 + x, -2.6), hand_n='open', eb_n='down', fist_ang_n=40.0, hf_at=('abs', 6.4, -1.4), hand_f='open', eb_f='back', fist_ang_f=20.0, cloth='floor',
                                   look=(1.0, 0.9), expr='busy'), **kw))
    A['wipe'] = seqs([wp(3.0 * math.cos(t)) if i != 4 else wp(3.0 * math.cos(t), expr='fight') for i, t in enumerate(2 * math.pi * k / 6 for k in range(6))], fps=9, drag=1.0)
    still = dict(cloth=-86.0, cloth_k=0.6, hn_at=('abs', 8.6, -10.6), hand_n='fist', eb_n='back', fist_ang_n=40.0, hf_at=('thigh_n', 0.7, 1.4), hand_f='relax', eb_f='back', tilt=16.0, look=(1.0, 0.9), lean=12.0)
    A['kneel_still'] = seqs([kn(0.0, **still), kn(0.0, **dict(still, lean=11.0, expr='tired'))], seq=[0, 0, 0, 1, 1, 1], fps=3)

    def gl(fx, fy, nx, ny, **kw):
        return Z(**dict(dict(hf=(fx, fy), hand_f='open', eb_f='down', fist_ang_f=-82.0, far_arm_front=True, hn=(nx, ny), hand_n='fist', eb_n='down', fist_ang_n=-34.0, look=(1.0, 0.3), tilt=2.0), **kw))
    A['glove'] = held_last([gl(11.0, -32.0, 9.0, -27.4), gl(11.4, -34.6, 9.0, -26.0, expr='busy'), gl(11.6, -36.2, 8.6, -24.4, expr='fight', tilt=0.0),
                            gl(12.0, -35.0, 5.6, -21.4, hand_n='relax', eb_n='back', fist_ang_n=20.0, tilt=-7.0, look=(1.0, 0.0), expr='composed')], fps=6)

    def cl(x, y, t, b, **kw):
        return Z(**dict(dict(hf=(11.4, -30.6), hand_f='fist', eb_f='down', fist_ang_f=-40.0, slip=-20.0, hn=(x, y), hand_n='fist', eb_n='down', tool=t, bite=b, look=(1.0, 0.4), tilt=2.0), **kw))
    A['clip'] = held_last([cl(5.0, -25.4, -30.0, 0.0), cl(7.2, -30.8, -10.0, 0.0, expr='busy'), cl(7.2, -30.8, -10.0, 1.0, expr='fight', punched=True, confetti=0.2),
                           cl(4.4, -24.6, -40.0, 0.3, punched=True, confetti=1.0, hf=(13.6, -30.0), tilt=-5.0, look=(1.0, 0.0))], fps=8, contact=2)
    stiff = dict(up, hip=(0.0, -18.1), tilt=-8.0, fn=(0.6, 0.0), ff=(-0.6, 0.0), hn_at=('hip', 0.10, -2.6), hf_at=('hip', 0.45, -2.6), hand_n='relax', hand_f='relax', eb_n='back', eb_f='back', fist_ang_n=86.0, fist_ang_f=86.0, look=(1.0, -0.15))
    A['attention'] = seqs([S(**stiff), S(**dict(stiff, hip=(0.0, -17.95)))], seq=[0, 0, 0, 1, 1], fps=4)

    def o(x, y, **kw):
        return Z(**dict(dict(hn=(x, y), hand_n='open', eb_n='down', fist_ang_n=-8.0, sgift='ticket', punched=True), **kw))
    A['offer'] = held_last([Z(hn_at=('chest', 9.0, 3.6), eb_n='down', tilt=3.0, look=(1.0, 0.8)), o(8.6, -24.4, tilt=3.0, look=(1.0, 0.8)), o(13.4, -26.8, lean=3.0, tilt=0.0), o(14.2, -27.2, lean=5.0, tilt=0.0, expr='smile')], fps=5)
    A['cap_off'] = held_last([Z(hn=(7.0, -24.0), hand_n='open', eb_n='down'), Z(hn_at=('chest', 5.0, 4.6), hand_n='open', eb_n='down', fist_ang_n=-120.0, tilt=0.0),
                              Z(lean=2.0, tilt=6.0, hn_at=('chest', 4.8, 3.8), hand_n='open', eb_n='down', fist_ang_n=-128.0, expr='composed', look=(1.0, 0.5)),
                              Z(lean=3.0, tilt=11.0, hn_at=('chest', 4.8, 3.6), hand_n='open', eb_n='down', fist_ang_n=-128.0, expr='tired', look=(1.0, 0.7))], fps=4)
    k_ = A['knockdown']['frames']                                       # even flat on her back she folds her hands and shuts her eyes
    k_[-1] = dict(k_[-1], act=True, hn_at=('chest', 6.6, 4.4), hf_at=('chest', 8.2, 5.0), hand_n='relax', hand_f='relax', eb_n='up', eb_f='up', expr='breath')
    A['down'] = seqs([dict(k_[-1])], fps=4)
    return A


# ============================================================================= Frank Sorrel

CURL = Mat((172, 164, 172), (112, 96, 112), (224, 218, 226))
AUBURN = hexc('#9a4a2c')


def frank_face(f, steps):
    """Tess's face, nineteen years further on. He looks at mouths and feet, past everybody; only when he is happy he looks at us."""
    raw = f.s.pose['expr']
    express(f, {'normal': 'composed', 'neutral': 'composed', 'easy': 'composed'})
    if f.portrait:
        f.s.pose = dict(f.s.pose, look={'happy': (-0.9, 0.05), 'surprised': (1.5, 0.2), 'angry': (1.8, 0.2)}.get(raw, (2.1, 0.45)))
    if raw == 'happy':
        f.s.pose = dict(f.s.pose, expr='tender')
        old = f.mouth
        f.mouth = lambda g, e: old(g, dict(e, mouth='smile'))
        f.portrait_expr_override = GLAD
    f.L.brow = (112, 84, 88)
    lined(f, [(0.14, 0.46), (0.30, 0.54), (0.47, 0.48)], [(0.18, 0.54), (0.31, 0.61), (0.44, 0.56)], [(0.46, 0.62), (0.40, 0.72), (0.42, 0.84)], [(0.36, -0.40), (0.60, -0.44), (0.82, -0.40)])
    return steps


def gray_curls(f, steps):
    """Her curls: the same rings, shorter, higher in front, gone gray; a few at the back have not noticed yet."""
    d = f.drag_local('hair', 0.5)
    ring = [(0.66, -0.80, 0.22), (0.40, -0.98, 0.29), (0.04, -1.10, 0.33), (-0.36, -1.08, 0.35), (-0.74, -0.88, 0.35), (-1.02, -0.54, 0.34), (-1.12, -0.14, 0.33), (-1.06, 0.26, 0.31), (-0.84, 0.56, 0.28), (-0.56, 0.70, 0.22)]
    inner = [(0.22, -0.78, 0.26), (-0.14, -0.74, 0.32), (-0.52, -0.56, 0.34), (-0.78, -0.18, 0.33), (-0.72, 0.22, 0.30), (-0.36, -0.30, 0.24), (-0.46, 0.06, 0.22), (-0.50, 0.42, 0.22)]
    mv = lambda q: (q[0] + d[0] * max(0.0, 0.3 - q[0]) * 0.5, q[1] + d[1] * max(0.0, 0.3 - q[0]) * 0.5, q[2])
    ring, inner = [mv(q) for q in ring], [mv(q) for q in inner]
    steps = behind_head(steps)

    def front():
        g = f.cv.group()
        R = f.R
        g.fill(g.mask(polys=[f.HP([(0.40, -0.84), (-0.10, -0.62), (-0.34, -0.30), (-0.38, 0.10), (-0.60, 0.50), (-0.96, 0.20), (-0.96, -0.50), (-0.50, -0.98)])], circles=[(*f.H(q[:2]), q[2] * R) for q in ring + inner]), CURL, shade=0.95, hi=0.45)
        for i, (x, y, r) in enumerate(ring + inner):
            g.line(f.HP(ellipse_pts(x, y, r * 0.92, r * 0.92, 0, 12, 0.5 + 0.3 * (i % 3), 3.3 + 0.3 * (i % 3))), 0.85, AUBURN if i in (7, 8, 14, 17) else CURL.shadow, 0.95)
        g.paint_flat(g.mask(polys=[f.HP(ellipse_pts(-0.10, -1.02, 0.42, 0.10, -0.14, 18))]), CURL.light, 0.85)
        g.commit()
    f.front_hair = front
    return steps


def brown_jacket(f, J_, jm):
    """A brown jacket with the collar up, as somebody stands who waits at a stop. Ribbed hem, a slanting pocket, one button that is not like the others."""
    s, b = f.s, f.b
    c, ln = b['chest'], b['torso']
    g = f.cv.group(occlude=0.3)
    u, v = uv(f)
    seated = s.pose['seat'] is not None
    drop = 0.6 if seated else 2.4
    front = c * 0.52 - np.clip(u - 5.0, 0, 9) * 0.10 + np.clip(3.4 - u, 0, 9) * 0.10
    m = g.fill(g.mask(polys=[f.torso_points(expand=0.75, hem_drop=drop)]) * (v < front) * (u < ln + drop * 0.6), jm, shade=1.25, hi=0.5)
    rib = [hp(f, 1.0 - drop * 0.4, -12), hp(f, 0.6 - drop * 0.4, 0), hp(f, 1.0 - drop * 0.4, 12), hp(f, -8, 12), hp(f, -8, -12)]
    dk = jm.darker(0.18)
    g.fill(g.mask(polys=[rib]) * (m > 0.5), dk, shade=0.3, hi=0.0)
    for k in range(-5, 5):
        g.line([hp(f, 0.7 - drop * 0.4, k * 1.1), hp(f, -3.4, k * 1.1)], 0.6, dk.shadow, 0.9)
    e = [at(f, 3.0, c * 0.54), at(f, 5.0, c * 0.52), hp(f, 0.6, c * 0.42)]
    g.line([add(q, mul(s.fwd, -1.1)) for q in e], 0.8, jm.shadow)
    for i in range(3):
        q = add(at(f, 5.0 + 2.6 * i, c * 0.50), mul(s.fwd, -0.55 - 0.1 * i))
        g.dot(q[0], q[1], 0.55, (70, 36, 34))
        g.dot(q[0] - 0.1, q[1] - 0.12, 0.34, (226, 186, 120) if i != 1 else (150, 200, 220))
    p = hp(f, 3.6, -0.6)
    g.line([add(p, add(mul(s.fwd, -1.6), mul(s.up, 1.5))), add(p, add(mul(s.fwd, 1.2), mul(s.up, -1.4)))], 1.7, dk.shadow)
    g.line([at(f, 2.6, -b['back'] * 0.5), at(f, 7.4, -b['back'] * 0.45), hp(f, 1.6, -b['waist'] * 0.5)], 0.8, jm.shadow)
    g.commit()
    q = lambda x, y: add(add(s.neck_base, mul(s.fwd, x * b['w'])), mul(s.up, y))
    g = f.cv.group()                                                    # the collar, up
    g.fill(g.mask(polys=[catmull([q(-3.0, -1.4), q(-3.3, 2.2), q(-2.4, 4.4), q(-0.6, 3.6), q(1.0, 2.6), q(2.9, 1.8), q(3.6, -0.2), q(2.6, -3.0), q(0.6, -1.2)], True, 3)]), jm, shade=0.6, hi=0.5)
    g.line([q(-2.7, 3.2), q(-0.6, 2.6), q(1.4, 1.5), q(2.6, -2.2)], 0.8, jm.shadow)
    g.line([q(-2.9, -1.0), q(0.6, -1.2), q(2.6, -3.0)], 0.9, jm.ink)
    g.commit()


def back_pocket(f, steps):
    """Two brushes, always. They have not been out of that pocket for a long time."""
    p, s = f.s.pose, f.s
    if p.get('brush_n') is not None or f.portrait or abs(s.lean) > 60:
        return steps
    d = f.drag('hem', 0.6)

    def draw():
        r = add(s.hip, add(mul(s.pfwd, -f.b['hip'] * 0.80), mul(s.pup, -1.4)))
        for a in (222.0, 250.0):
            brush(f, r, a - d[0] * 2.0, 9.0, 1.0)
    return insert(steps, 'lower', 'pocket_brushes', draw)


wear.COATS['s_brown'] = brown_jacket
wear.WEAR.update(frank_face=frank_face, gray_curls=gray_curls, back_pocket=back_pocket)


def frank_anims(A):
    # Tess's way of standing: the weight on one leg, the chin up, the head a little to one side
    base = dict(hip=(-0.5, -17.75), lean=0.5, twist=0.2, tilt=-3.0, fn=(-0.4, 0.0), ff=(3.4, 0.0), toe_f=-10.0, hn=(3.0, -17.0), hand_n='relax', hf_at=('hip', 0.8, 0.4), hand_f='pocket', expr='composed', look=(1.0, 0.45))

    def Z(**kw):
        return S(**dict(base, **kw))
    A['stand'] = seqs([Z(), Z(hip=(-0.5, -18.0)), Z(blink=True), Z(tilt=5.0, look=(0.2, 0.9), toe_f=-22.0)], seq=[0, 0, 0, 1, 1, 1, 0, 0, 1, 1, 2, 0, 1, 1, 3, 3, 3, 3], fps=4)
    A['idle'] = dict(A['idle'], frames=[Z(hip=(-0.5, -17.75 - 0.25 * math.sin(2 * math.pi * i / 6)), blink=i == 3) for i in range(6)])
    for p in A['walk']['frames']:
        p.update(lean=p['lean'] + 1.0, look=(1.0, 0.5), expr='composed', hf_at=('hip', 0.8, 0.4), hand_f='pocket', act=True)
    A['talk'] = dict(A['talk'], frames=[Z(), Z(expr='talk', hn=(9.0, -24.4), hand_n='open', eb_n='down', fist_ang_n=-10.0), Z(expr='talk_b', hn=(9.8, -25.8), hand_n='open', eb_n='down', fist_ang_n=-18.0, tilt=0.0),
                                         Z(expr='talk', hn=(6.6, -21.4), eb_n='down')], fps=5)

    def sit(k, **kw):
        return S(**dict(dict(seat=14.0, hip=(-4.0, 3.2), lean=8.0 - k, tilt=-2.0 + 0.6 * k, twist=0.2, fn=(6.0, 0.0), ff=(9.0, 0.0), hn_at=('thigh_n', 0.80, 1.2), hf_at=('thigh_f', 0.92, 1.0), hand_n='relax', hand_f='relax', eb_n='back', eb_f='back',
                             expr='composed', look=(1.0, 0.6)), **kw))
    A['sit'] = seqs([sit(0.0), sit(1.0), sit(0.4, blink=True), sit(0.5, tilt=7.0, look=(1.0, 1.0))], seq=[0, 0, 0, 1, 1, 1, 0, 0, 1, 1, 2, 0, 1, 3, 3, 3, 3, 1], fps=4)
    A['sit_talk'] = seqs([sit(0.0, expr='talk', hn_at=None, hn=(8.0, -23.6), hand_n='open', eb_n='down', fist_ang_n=-12.0), sit(0.8, expr='talk_b', hn_at=None, hn=(8.8, -25.2), hand_n='open', eb_n='down', fist_ang_n=-22.0)], fps=5)

    def dr(ny, fy, na, fa, **kw):
        return sit(0.0, **dict(dict(hn_at=('abs', 8.6, -21.4 - ny), hf_at=('abs', 12.4, -24.6 - fy), hand_n='fist', hand_f='fist', eb_n='down', eb_f='down', fist_ang_n=-6.0, fist_ang_f=6.0, brush_n=na, brush_f=fa, snare=True, tilt=7.0,
                                    look=(1.0, 0.8), bounds=(-14.0, -50.0, 28.0, 1.0)), **kw))
    A['drum'] = seqs([dr(0.0, 2.6, 6.0, -10.0), dr(0.4, 0.0, 2.0, 26.0, lean=9.0), dr(3.2, 0.2, -30.0, 30.0, tilt=4.0), dr(0.0, 1.4, 8.0, 6.0, lean=9.0, blink=True)], seq=[0, 1, 2, 3], fps=6)

    def ta(a, y, **kw):
        return sit(0.0, **dict(dict(hn_at=('thigh_n', 0.82, 2.0 + y), hand_n='point', fist_ang_n=a, tilt=5.0, look=(0.9, 0.9)), **kw))
    A['drum_air'] = seqs([ta(26.0, 0.0), ta(-14.0, 0.8), ta(26.0, 0.0, tilt=6.5), ta(-14.0, 0.8, look=(1.0, 0.2), tilt=1.0)], seq=[0, 1, 2, 1, 0, 1, 2, 3, 3], fps=6)

    def o(x, y, **kw):
        return Z(**dict(dict(hn=(x, y), hand_n='open', eb_n='down', fist_ang_n=-10.0, fn=(2.0, 0.0), ff=(-3.0, 0.0), toe_f=6.0), **kw))
    A['offer'] = held_last([o(7.0, -22.4, tilt=6.0, look=(1.0, 0.9)), o(11.4, -24.8, lean=3.0, tilt=3.0), o(14.4, -26.4, lean=6.0, tilt=0.0, look=(1.0, 0.2)), o(14.2, -26.0, lean=5.6, tilt=1.0, expr='smile', look=(1.0, 0.0))], fps=5)
    A['wave_off'] = held_last([Z(hn=(9.0, -29.0), hand_n='open', eb_n='down', fist_ang_n=-70.0, tilt=6.0, look=(-0.4, 0.7)), Z(hn=(13.6, -30.4), hand_n='open', eb_n='down', fist_ang_n=-24.0, tilt=11.0, lean=-2.0, look=(-0.8, 0.8)),
                               Z(hn=(12.6, -25.0), hand_n='open', eb_n='down', fist_ang_n=38.0, tilt=13.0, lean=-2.0, look=(-0.8, 0.9), expr='tired')], seq=[0, 1, 2, 1, 2, 2], fps=8)

    def co(a, y, **kw):
        return Z(**dict(dict(hn_at=('hip', 0.35, -2.8 + y), hand_n='point', eb_n='back', fist_ang_n=a, tilt=4.0, look=(0.6, 0.8)), **kw))
    A['count'] = seqs([co(84.0, 0.0), co(52.0, 0.6), co(84.0, 0.0, tilt=6.0), co(52.0, 0.6, tilt=-2.0, look=(1.0, 0.1), expr='listen')], seq=[0, 1, 2, 1, 0, 1, 3, 3], fps=6)
    A['look_down'] = seqs([Z(tilt=17.0, lean=4.0, look=(1.0, 1.0)), Z(tilt=18.0, lean=4.4, hip=(-0.5, -17.95), look=(1.0, 1.0))], seq=[0, 0, 0, 1, 1, 1], fps=4)
    A['happy'] = seqs([Z(expr='happy', tilt=-6.0, look=(0.6, 0.0)), Z(expr='happy', tilt=-8.0, hip=(-0.5, -18.0), look=(0.6, 0.0))], seq=[0, 0, 1, 1], fps=4)
    return A


# ============================================================================= Georgina, on the way back

WOOL = Mat(hexc(GRAY), hexc('#5d6286'), hexc('#c6cadb'))


def undone_bob(f, steps):
    """The same white hair, and nobody has done it this morning."""
    steps = tower.soft_bob(f, steps)
    d = f.drag_local('hair', 0.8)
    hm = WHITE

    def wisps():
        for pts, w in (([(0.30, -1.02), (0.62, -0.84), (0.72, -0.48), (0.66, -0.18), (0.76, 0.02)], (0.12, 0.10, 0.08, 0.05, 0.02)), ([(-1.12, 0.62), (-1.28 + d[0], 0.84 + d[1]), (-1.24 + d[0], 1.10 + d[1])], (0.14, 0.09, 0.02)), ([(-0.70, 0.92), (-0.78 + d[0], 1.12 + d[1]), (-0.68 + d[0], 1.26 + d[1])], (0.12, 0.07, 0.02))):
            c = catmull(pts, False, 5)
            g = f.cv.group(line_tx=0.8)
            g.fill(g.mask(polys=[f.HP(ribbon(c, [float(np.interp(i / (len(c) - 1.0) * (len(w) - 1), range(len(w)), w)) for i in range(len(c))]))]), hm, shade=0.1, hi=0.0)
            g.commit()
    return insert(steps, 'hair', 'wisps', wisps)


def gray_coat(f, J_, jm):
    """Gray wool to the calf, bought to be warm in and for nothing else. The belt hangs open. On the lapel, where a horse used to be: nothing."""
    s, b = f.s, f.b
    c, ln = b['chest'], b['torso']
    seated = s.pose['seat'] is not None
    g, m, hem, low = long_coat(f, WOOL, 3.2 if seated else 5.4, 1.7, folds=4, reach=0.95)
    x = c * 0.42
    edge = [at(f, 1.6, c * 0.72), at(f, 5.0, x), hp(f, 3.0, x), low]
    g.line(edge, 1.0, WOOL.ink)
    g.line([add(q, mul(s.fwd, -1.0)) for q in edge[1:]], 0.7, WOOL.shadow)
    for i in range(3):
        q = at(f, 5.6 + 2.8 * i, x - 1.9)
        g.dot(q[0], q[1], 0.78, (62, 54, 78))
        g.dot(q[0] - 0.14, q[1] - 0.16, 0.44, (138, 128, 156))
    q = [hp(f, 4.8, -9.0), hp(f, 4.4, 0.0), hp(f, 4.8, 9.0), hp(f, 3.3, 9.0), hp(f, 2.9, 0.0), hp(f, 3.3, -9.0)]
    g.fill(g.mask(polys=[q]) * m, WOOL.darker(0.14), shade=0.4, hi=0.0)
    if not seated:
        p = hp(f, 1.2, -b['waist'] * 0.35)
        g.line([add(p, mul(s.fwd, -1.8)), add(p, add(mul(s.fwd, 1.6), mul(s.up, -0.6)))], 1.4, WOOL.shadow)
    g.commit()
    d = f.drag('hem', 1.0)
    g = f.cv.group(line_tx=0.8)
    r = hp(f, 3.8, x - 0.2)
    for o, k in ((0.0, 7.6), (1.2, 5.8)):
        g.fill(g.mask(polys=[seg_quad(add(r, (o * 0.4, 0)), add(r, (o + d[0] * 0.7, k)), 0.62, 0.72)]), WOOL.darker(0.14), shade=0.3, hi=0.0)
    g.commit()
    q = lambda v, u: add(add(s.neck_base, mul(s.fwd, v * b['w'])), mul(s.up, u))
    g = f.cv.group()
    g.fill(g.mask(polys=[catmull([q(-3.2, -1.6), q(-3.4, 1.4), q(-2.2, 2.6), q(0.4, 1.8), q(2.8, 0.8), q(4.2, -1.6), q(3.2, -5.2), q(1.6, -3.4), q(0.2, -2.6)], True, 3)]), WOOL, shade=0.6, hi=0.5)
    g.line([q(-2.6, 1.4), q(0.4, 0.8), q(2.6, -0.6), q(3.0, -4.0)], 0.8, WOOL.shadow)
    g.commit()


def from_behind(f, steps):
    """Georgina on the bench of a train, seen from behind: a coat, two shoulders, white hair. Knees and hands are on the other side,
    and what is below the seat (8 u) belongs to the bench that stands before her."""
    s, b = f.s, f.b
    f.cv.group = lambda **kw: QuickGroup(f.cv, **kw)
    N, H, hx = s.neck_base, s.hip, s.head_c[0]

    def coat():
        g = f.cv.group()
        for sg in (-1, 1):                                              # the arms: elbows close, the hands in her lap
            sh, el = (N[0] + sg * 4.5, N[1] + 2.4), (N[0] + sg * 5.8, N[1] + 9.0)
            g.fill(g.mask(polys=[seg_quad(sh, el, 2.0, 1.8), seg_quad(el, (N[0] + sg * 5.0, N[1] + 11.6), 1.8, 1.6)], circles=[(*sh, 2.0), (*el, 1.8)]), WOOL, shade=0.9, hi=0.4)
        g.commit()
        g = f.cv.group(occlude=0.3)
        y0, y1 = N[1], H[1]
        pts = [(N[0] - 1.4, y0 - 0.4), (N[0] + 1.4, y0 - 0.4), (N[0] + 4.8, y0 + 1.7), (N[0] + 5.0, y0 + 6.0), (H[0] + 4.1, y1 - 4.4), (H[0] + 6.2, y1 + 0.2), (H[0] + 8.2, y1 + 3.4), (H[0] + 6.6, y1 + 4.2),
               (H[0] - 6.6, y1 + 4.2), (H[0] - 8.2, y1 + 3.4), (H[0] - 6.2, y1 + 0.2), (H[0] - 4.1, y1 - 4.4), (N[0] - 5.0, y0 + 6.0), (N[0] - 4.8, y0 + 1.7)]
        m = g.fill(g.mask(polys=[catmull(pts, True, 4)]), WOOL, shade=1.2, hi=0.5)
        g.line([(N[0], y0 + 2.0), (H[0], y1 - 4.6)], 0.9, WOOL.shadow)
        for x in (-0.55, 0.0, 0.55):
            g.line([(H[0] + x * 3.4, y1 - 2.6), (H[0] + x * 8.0, y1 + 3.6)], 1.0, WOOL.shadow)
        g.fill(g.mask(polys=[[(H[0] - 9, y1 - 4.4), (H[0] + 9, y1 - 4.4), (H[0] + 9, y1 - 2.8), (H[0] - 9, y1 - 2.8)]]) * m, WOOL.darker(0.14), shade=0.3, hi=0.0)
        for x in (-1.9, 1.9):
            g.dot(H[0] + x, y1 - 3.6, 0.7, (62, 54, 78))
        g.commit()
        g = f.cv.group()
        g.fill(g.mask(polys=[catmull([(N[0] - 3.4, y0 + 1.6), (N[0] - 3.0, y0 - 1.4), (N[0], y0 - 2.0), (N[0] + 3.0, y0 - 1.4), (N[0] + 3.4, y0 + 1.6), (N[0], y0 + 2.6)], True, 4)]), WOOL, shade=0.6, hi=0.5)
        g.commit()

    def hair():
        hm = Mat((248, 246, 255), (178, 182, 222), (255, 255, 255))
        o = 0.02 * s.pose['tilt']
        T = lambda x, y: f.H((x, y))
        g = f.cv.group(occlude=0.35)
        pts = [(-0.52, -1.02), (0.0, -1.18), (0.52, -1.02), (0.98, -0.52), (1.12, 0.10), (1.10, 0.66), (0.86, 0.98), (0.44, 0.92), (0.10, 1.04), (-0.34, 0.94), (-0.84, 1.00), (-1.10, 0.66), (-1.12, 0.10), (-0.98, -0.52)]
        g.fill(g.mask(polys=[[T(x, y) for x, y in catmull(pts, True, 5)]]), hm, shade=0.9, hi=0.0)
        for pp in ([(0.06 + o, -1.02), (-0.44, -0.62), (-0.68, 0.10), (-0.62, 0.84)], [(0.10 + o, -1.00), (-0.14, -0.40), (-0.24, 0.30), (-0.16, 0.90)], [(0.12 + o, -1.02), (0.36, -0.44), (0.38, 0.30), (0.30, 0.86)],
                   [(0.16 + o, -1.02), (0.66, -0.56), (0.84, 0.10), (0.78, 0.80)]):
            g.line(f.HP(catmull(pp, False, 5)), 0.9, hm.shadow)
        g.commit()
        for pp in ([(0.20, -1.10), (0.46, -1.34), (0.74, -1.30)], [(-1.04, 0.60), (-1.32, 0.80), (-1.36, 1.02)], [(0.96, 0.84), (1.16, 1.04), (1.14, 1.20)]):
            g = f.cv.group(line_tx=0.8)
            c = catmull(pp, False, 5)
            g.fill(g.mask(polys=[f.HP(ribbon(c, [0.09 - 0.075 * i / (len(c) - 1.0) for i in range(len(c))]))]), hm, shade=0.1, hi=0.0)
            g.commit()
    return [('coat', coat), ('head', hair)]


def looks_left(f, steps):
    """The usual drawing in a mirror: this pose looks to the LEFT in the sheet itself."""
    from pair import View
    s = f.s
    f.cv.mirrored = np.zeros((f.cv.H, f.cv.W), bool)
    F = Frame(View(f.cv, 0.0, True), f.L, s, f.sec, f.portrait)
    keep = s.pose
    s.pose = dict(keep, whole=None)
    out = F.steps()

    def turn():
        for n in ('head_c', 'fist_n'):
            q = getattr(s, n)
            setattr(s, n, (-q[0], q[1]))
        s.head_ang = -s.head_ang
    return out + [('turn', turn)]


wear.COATS['s_gray'] = gray_coat
wear.WEAR.update(undone_bob=undone_bob, from_behind=from_behind, looks_left=looks_left)


def georgina_coat_anims(A):
    base = dict(hip=(0.0, -17.5), twist=0.4, lean=3.0, tilt=2.0, fn=(1.4, 0.0), ff=(-2.0, 0.0), expr='composed', hn=(4.6, -17.6), hf=(3.0, -17.4), hand_n='relax', hand_f='relax', eb_n='back', eb_f='back')

    def Z(**kw):
        return S(**dict(base, **kw))
    A['idle'] = dict(A['idle'], frames=[Z(hip=(0.0, -17.45 - 0.22 * math.sin(2 * math.pi * i / 6)), blink=i == 3) for i in range(6)])
    A['stand'] = seqs([Z(), Z(hip=(0.0, -17.75), lean=2.4, tilt=1.4)], seq=[0, 0, 0, 1, 1, 1], fps=4)
    fr, v = poses.cycle(8, 22.0, 0.66, 1.4, 3.0, 'civ', 'composed', base=RELAX)
    A['walk'] = dict(frames=[dict(p, twist=p['twist'] * 0.5 + 0.4, tilt=p['tilt'] + 2.0, act=True) for p in fr], fps=9, loop=True, stride=22.0, vel=v)
    A['talk'] = dict(A['talk'], frames=[Z(), Z(expr='talk', hn=(8.6, -22.6), hand_n='open', eb_n='down', fist_ang_n=-8.0), Z(expr='talk_b', hn=(9.2, -24.0), hand_n='open', eb_n='down', fist_ang_n=-14.0, tilt=0.0), Z(expr='talk', hn=(6.8, -20.4), eb_n='down')], fps=5)
    A['look_up'] = seqs([Z(tilt=-8.0, lean=1.0, look=(0.9, -0.6)), Z(tilt=-20.0, lean=-1.0, look=(0.8, -1.0), expr='awe'), Z(tilt=-21.0, lean=-1.6, hip=(0.0, -17.8), look=(0.8, -1.0), expr='awe')], seq=[0, 1, 1, 1, 2, 2, 2], loop_from=1, fps=4)

    def sit(k, **kw):
        return S(**dict(dict(seat=14.0, twist=0.5, hip=(-4.6, 4.2), lean=3.0 - 0.7 * k, tilt=2.0 - 0.5 * k, fn=(6.6, 0.0), ff=(8.0, 0.0), hn_at=('thigh_n', 0.74, 1.4), hf_at=('thigh_n', 0.88, 1.7), hand_n='relax', hand_f='relax', eb_n='back',
                             eb_f='back', expr='composed'), **kw))
    A['sit'] = seqs([sit(0.0), sit(1.0)], seq=[0, 0, 0, 1, 1, 1], fps=4)
    bk = dict(whole='from_behind', seat=14.0, hip=(0.0, 4.2), lean=0.0, fn=(1.6, 0.0), ff=(-1.6, 0.0), hn=(4.0, -20.0), hf=(-4.0, -20.0), bounds=(-15.0, -46.0, 15.0, 1.0))
    A['sit_back'] = seqs([S(**dict(bk, tilt=0.0)), S(**dict(bk, tilt=-5.0, hip=(0.0, 4.0)))], seq=[0, 0, 0, 0, 1, 1, 1, 1], fps=3)
    A['sit_window'] = seqs([sit(0.0, whole='looks_left', look=(1.1, 0.0), bounds=(-24.0, -48.0, 24.0, 9.0)), sit(1.0, whole='looks_left', look=(1.1, -0.2), tilt=-1.0, blink=False, bounds=(-24.0, -48.0, 24.0, 9.0))], seq=[0, 0, 0, 0, 1, 1, 1, 1], fps=3)
    hf = dict(hand_f='open', eb_f='down')                               # the far hand, so that no sleeve is ever before her face
    A['hand_up'] = held_last([Z(hf=(7.4, -19.8), hand_f='relax', eb_f='down', tilt=0.0), Z(hf=(10.6, -24.6), fist_ang_f=-34.0, tilt=-1.0, **hf), Z(hf=(11.6, -28.0), fist_ang_f=-64.0, tilt=-2.0, expr='awe', **hf)], fps=4)

    def wv(x, y, a, e='composed', **kw):
        return Z(**dict(dict(hf_at=('head', x, y), fist_ang_f=a, expr=e, tilt=-3.0, lean=1.0), **dict(hf_, **kw)))
    hf_ = hf
    A['wave'] = seqs([wv(1.05, 1.15, -96.0), wv(1.25, 1.15, -62.0), wv(1.42, 0.55, -104.0, 'smile'), wv(1.72, 0.62, -62.0, 'smile'), wv(1.42, -0.12, -112.0, 'happy', tilt=-6.0, hip=(0.0, -18.1), toe_f=12.0),
                      wv(1.82, 0.10, -58.0, 'happy', tilt=-7.0, hip=(0.0, -18.2), toe_f=16.0)], seq=[0, 1, 0, 1, 2, 3, 2, 3, 4, 5, 4, 5], loop_from=8, fps=6)
    return A


wear.STYLE['crisp'] = 'hero'
_arthur = tower.wide('arthur', arthur_anims, 26.0, 24.0)
wear.ANIMS.update(arthur=_arthur, arthur_hat=_arthur, crisp=tower.wide('crisp', tower._both_arms(crisp_anims, 'crisp', 1.1), 28.0, 34.0), frank=tower.wide('frank', tower._both_arms(frank_anims, 'frank', 1.1), 24.0, 24.0),
                  georgina_coat=tower.wide('georgina_coat', tower._both_arms(georgina_coat_anims, 'georgina_coat', 1.15), 22.0, 22.0))
for _n in ('attention', 'look_down', 'cap_off', 'watch', 'answer', 'flag_tap', 'flag_wave', 'lantern', 'write', 'write_book', 'down', 'wipe', 'glove', 'clip', 'kneel_still', 'drum', 'drum_air', 'wave_off', 'count', 'happy',
           'sit_back', 'sit_window', 'hand_up'):
    if _n not in wear.ORDER:
        wear.ORDER.append(_n)


# ============================================================================= portraits

# The room behind them: middle and edge (docs/after_hours/6_art.md 4). None = no room, as the older portraits have it.
ROOM = {}          # as (middle, edge), e.g. {'arthur': ('#3d6a78', '#16303c')}


def in_room(who, strip):
    if ROOM.get(who) is None:
        return strip
    a, b = (np.array(hexc(c), np.float32) for c in ROOM[who])
    y, x = np.mgrid[0:192, 0:192].astype(np.float32)
    t = np.clip(np.hypot(x - 62, y - 66) / 165.0, 0, 1)                 # light from the left
    t = (np.floor(t * 5) / 5)[..., None]
    q = np.minimum(np.minimum(x, 191 - x), np.minimum(y, 191 - y))
    cx, cy = np.maximum(14 - np.minimum(x, 191 - x), 0), np.maximum(14 - np.minimum(y, 191 - y), 0)
    al = np.clip(14.5 - np.hypot(cx, cy), 0, 1) * np.where(q >= 0, 1, 0)
    cell = Image.fromarray(np.dstack([a * (1 - t) + b * t, al * 255]).round().astype(np.uint8), 'RGBA')
    out = Image.new('RGBA', strip.size, (0, 0, 0, 0))
    for i in range(strip.width // 192):
        c = cell.copy()
        c.alpha_composite(strip.crop((192 * i, 0, 192 * i + 192, 192)))
        k = np.asarray(c).copy()
        k[..., 3] = np.minimum(k[..., 3], (al * 255).astype(np.uint8))
        out.paste(Image.fromarray(k, 'RGBA'), (192 * i, 0))
    return out


def person(who):
    def fn(exprs):
        import portrait
        import specs_extra
        portrait.HEADROOM.update(s_cap=2.3, s_bun=1.62)
        return in_room(who, portrait.render(specs_extra.EXTRA_BY_ID[who], exprs))
    return fn


GLYPH = {'N': [[(0, 1), (0, 0), (1, 1), (1, 0)]], 'A': [[(0, 1), (0.5, 0), (1, 1)], [(0.2, 0.65), (0.8, 0.65)]], 'M': [[(0, 1), (0, 0), (0.5, 0.6), (1, 0), (1, 1)]], 'E': [[(1, 0), (0, 0), (0, 1), (1, 1)], [(0, 0.5), (0.8, 0.5)]],
         'F': [[(1, 0), (0, 0), (0, 1)], [(0, 0.5), (0.8, 0.5)]], 'R': [[(0, 1), (0, 0), (0.9, 0.05), (0.9, 0.45), (0, 0.52), (1, 1)]], 'O': [[(0.5, 0), (0, 0.3), (0, 0.7), (0.5, 1), (1, 0.7), (1, 0.3), (0.5, 0)]],
         'T': [[(0, 0), (1, 0)], [(0.5, 0), (0.5, 1)]]}


def strip_of(exprs, draw):
    strip = Image.new('RGBA', (192 * len(exprs), 192), (0, 0, 0, 0))
    for i, e in enumerate(exprs):
        cv = Canvas(-24.0, -24.0, 24.0, 24.0, den=4.0)
        cv.line_scale = 1.6
        cv.group = lambda **kw: QuickGroup(cv, **kw)
        draw(cv, e)
        cv.finish(outline_tx=3.0, rim_tx=1.5)
        im = cv.downsample()
        strip.alpha_composite(im if im.size == (192, 192) else im.resize((192, 192), Image.LANCZOS), (i * 192, 0))
    return strip


def lost(exprs):
    """Nobody: a hat, a coat with the collar up, and between them nothing. On a string a luggage label: NAME, FROM, TO, all three empty."""
    def draw(cv, e):
        a = math.radians({'happy': -4.0, 'sad': 6.0, 'surprised': -6.0, 'angry': 3.0}.get(e, 0.0))
        g1, g2, g3 = Mat((142, 148, 164), (104, 108, 132), (178, 184, 198)), Mat((120, 126, 146), (88, 92, 118), (158, 164, 182)), Mat((74, 78, 100), (58, 62, 84), (92, 96, 118))
        H = lambda x, y: add((0.0, -2.0), rot((x, y + 2.0), a))
        g = cv.group()
        g.fill(g.mask(polys=[catmull([(-19, 25), (-18.4, 14), (-14, 7.6), (-6, 4.0), (6, 4.0), (14, 7.6), (18.4, 14), (19, 25)], False, 5)]), g2, shade=1.6, hi=0.9)
        g.line([(-12.4, 25), (-11.0, 15.4)], 1.0, g2.shadow)
        g.line([(12.6, 25), (11.4, 15.4)], 1.0, g2.shadow)
        g.commit()
        g = cv.group()                                                  # where a face would be
        g.fill(g.mask(polys=[catmull([H(-7.4, -9.0), H(7.4, -9.0), H(7.6, -1.0), (5.0, 6.0), (0, 8.4), (-5.0, 6.0), H(-7.6, -1.0)], True, 5)]), g3, shade=1.6, hi=0.0)
        g.commit()
        for sg in (-1, 1):
            g = cv.group()
            g.fill(g.mask(polys=[[(sg * 0.6, 14.4), (sg * 5.4, 6.6), (sg * 7.6, -2.4), (sg * 12.6, 1.6), (sg * 13.4, 8.0), (sg * 14.6, 12.6), (sg * 8.8, 13.6), (sg * 5.6, 19.0)]]), g1, shade=1.0, hi=0.7)
            g.line([(sg * 7.0, 3.0), (sg * 9.4, 8.0), (sg * 8.8, 13.6)], 1.0, g1.shadow)
            g.commit()
        g = cv.group()
        g.fill(g.mask(polys=[catmull([H(-9.0, -9.6), H(-8.6, -17.6), H(-4.4, -20.6), H(0.0, -18.8), H(4.4, -20.6), H(8.6, -17.6), H(9.0, -9.6)], True, 5)]), g1, shade=1.4, hi=0.9)
        g.fill(g.mask(polys=[[H(-9.4, -13.2), H(9.4, -13.2), H(9.6, -9.0), H(-9.6, -9.0)]]) * (g.img_a > 0.5), g3, shade=0.4, hi=0.0)
        g.line([H(0.0, -18.6), H(0.3, -15.0)], 1.0, g1.shadow)
        g.commit()
        g = cv.group()
        g.fill(g.mask(polys=[catmull([H(-15.6, -9.6), H(-8.0, -11.0), H(0.0, -10.2), H(8.0, -11.0), H(15.6, -9.6), H(14.6, -7.0), H(7.0, -6.2), H(0.0, -5.6), H(-7.0, -6.2), H(-14.6, -7.0)], True, 5)]), g1, shade=0.6, hi=0.4)
        g.commit()
        g = cv.group(inner_line=False)
        g.dot(1.6, 17.4, 0.95, (58, 62, 84))
        g.line(catmull([(1.8, 17.4), (4.6, 17.0), (6.6, 14.6)], False, 6), 1.4, (232, 220, 190), clip_to_group=False)
        g.commit()
        t = math.radians(5.0)                                           # the label: the only thing here that has a colour
        T = lambda x, y: add((8.6, 11.6), rot((x * 0.86, y * 0.70), t))
        g = cv.group()
        g.fill(g.mask(polys=[[T(-6.4, 2.0), T(-4.0, -0.4), T(8.8, -0.4), T(11.0, 2.0), T(11.0, 15.0), T(-6.4, 15.0)]]), Mat((238, 206, 142), (196, 148, 104), (255, 234, 186)), shade=0.7, hi=0.4)
        g.dot(*T(-3.6, 1.8), 1.25, (206, 70, 56))
        g.dot(*T(-3.6, 1.8), 0.6, (58, 40, 52))
        for i, w in enumerate(('NAME', 'FROM', 'TO')):
            y = 4.0 + 3.8 * i
            for j, ch in enumerate(w):
                for ln in GLYPH[ch]:
                    g.line([T(-5.2 + j * 1.75 + px * 1.2, y + py * 2.0) for px, py in ln], 1.0, (84, 52, 58))
            g.line([T(2.6, y + 2.2), T(9.8, y + 2.2)], 0.9, (150, 104, 84))
        g.commit()
    return in_room('lost', strip_of(exprs, draw))


def phone(exprs):
    """The old telephone of the station, black, with a dial. Somebody has lifted the receiver a crack."""
    def draw(cv, e):
        K = Mat((58, 54, 76), (30, 28, 44), (138, 138, 170))
        up = {'happy': 8.0, 'surprised': 15.0, 'angry': 11.0, 'sad': 5.0}.get(e, 9.0)
        g = cv.group()                                                  # cord first
        pts = catmull([(-13.4, -7.0), (-20.4, -2.0), (-19.6, 8.0), (-15.0, 14.6), (-11.0, 15.0)], False, 10)
        for i in range(0, len(pts) - 1, 2):
            g.line(ellipse_pts(*pts[i], 1.25, 1.25, 0, 10), 1.5, (88, 84, 110), closed=True, clip_to_group=False)
        g.commit()
        g = cv.group()
        g.fill(g.mask(polys=[catmull([(-14.6, 20.0), (-13.6, 11.0), (-8.6, 0.8), (-6.6, -4.4), (6.6, -4.4), (8.6, 0.8), (13.6, 11.0), (14.6, 20.0)], True, 4)]), K, shade=1.8, hi=1.1)
        g.line(catmull([(-12.0, 16.6), (-10.6, 9.0), (-7.0, 1.4)], False, 5), 2.0, K.light, 0.9)
        g.commit()
        g = cv.group()
        for x in (-6.2, 6.2):                                           # the fork
            g.fill(g.mask(polys=[[(x - 2.6, -3.6), (x - 2.2, -8.6), (x - 0.9, -8.6), (x - 0.7, -5.8), (x + 0.7, -5.8), (x + 0.9, -8.6), (x + 2.2, -8.6), (x + 2.6, -3.6)]]), K, shade=0.5, hi=0.4)
        g.fill(g.mask(polys=[[(-15.6, 18.2), (15.6, 18.2), (15.6, 21.6), (-15.6, 21.6)]]), K, shade=0.6, hi=0.5)
        g.commit()
        g = cv.group()
        g.fill(g.mask(circles=[(0.0, 8.8, 7.6)]), GOLDM, shade=0.7, hi=0.6)
        g.fill(g.mask(circles=[(0.0, 8.8, 6.5)]), K, shade=0.6, hi=0.0)
        for i in range(10):
            t = math.radians(-250.0 + 30.0 * i)
            g.dot(4.7 * math.cos(t), 8.8 + 4.7 * math.sin(t), 1.12, (255, 244, 214))
        g.dot(0.0, 8.8, 2.6, (255, 244, 214))
        g.line([(0.4, 10.2), (0.4, 7.4), (-1.0, 9.4), (1.3, 9.3)], 1.2, (150, 50, 52))
        g.line([(4.0, 12.6), (5.8, 14.2)], 1.8, GOLDM.light)
        g.commit()
        t = math.radians(-up)                                           # the receiver hinges on the left fork: a crack on the right
        T = lambda x, y: add((-7.0, -9.6), rot((x + 7.0, y + 9.6), t))
        if e != 'sad':
            g = cv.group(inner_line=False)
            for x, y, x1, y1 in ((11.6, -9.6, 14.6, -9.2), (11.4, -7.4, 14.0, -5.6), (11.0, -5.2, 12.4, -3.0)):
                g.line([(x + 1.0, y), (x1 + 2.4, y1 * 1.02)], 2.2, (255, 214, 128), clip_to_group=False)
            g.commit()
        g = cv.group()
        body = [T(-14.0, -11.0), T(-10.0, -15.6), T(0.0, -17.0), T(10.0, -15.6), T(14.0, -11.0), T(9.0, -12.4), T(0.0, -13.2), T(-9.0, -12.4)]
        g.fill(g.mask(polys=[catmull(body, True, 5)] + [catmull([T(x - 3.8, -11.6), T(x - 3.0, -14.2), T(x + 3.0, -14.2), T(x + 3.8, -11.6), T(x + 3.4, -8.4), T(x - 3.4, -8.4)], True, 4) for x in (-10.6, 10.6)]), K, shade=1.0, hi=0.8)
        g.line(catmull([T(-9.0, -14.6), T(0.0, -15.9), T(8.0, -14.9)], False, 5), 1.8, K.light, 0.95)
        for x in (-10.6, 10.6):
            g.line([T(x - 3.5, -9.8), T(x + 3.5, -9.8)], 1.2, GOLDM.base)
        g.commit()
    return in_room('phone', strip_of(exprs, draw))


wear.PORTRAIT.update(arthur=person('arthur'), crisp=person('crisp'), frank=person('frank'), lost=lost, phone=phone)
