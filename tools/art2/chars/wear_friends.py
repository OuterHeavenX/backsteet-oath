"""New poses for people the game has had for long (tables: wear.py): Nico, Tess, Officer Price, Dot, Pip and the four neighbours.
Their clothes stay as they are. A pose with whole='friend' is drawn by the ordinary steps; the names in its key 'own' change some of
them: another hand, a pocket in the jacket, a thing to hold."""
import math

import wear
import wear_strands  # noqa: F401                (both first: their names come before these in wear.ORDER, and Tess has her
import wear_town     # noqa: F401                 ladder and her bat before anything is added to her)
from draw import GOLD, METAL, rot
from poses import S, STANDS
from raster import Mat, catmull, ellipse_pts, ribbon, seg_quad
from rig import add, sub, mul, norm, perp, lerp, ang_dir, ik2, solve, body_for

still = [(0.0, 0.0)] * 12
PAPER = Mat((250, 244, 224), (208, 194, 186), (255, 254, 246))
CHINA = Mat((250, 246, 240), (206, 196, 206), (255, 255, 255))
LEATHER = Mat((122, 72, 46), (82, 46, 36), (168, 108, 70))
PINK = (236, 106, 140)
INK = (52, 44, 74)
OWN = {}


def own(fn):
    OWN[fn.__name__] = fn
    return fn


def friend(F, _):
    F.s.pose = dict(F.s.pose, whole=None)
    steps = F.steps()
    for name in F.s.pose.get('own', ()):
        steps = OWN[name](F, steps) or steps
    return steps


wear.WEAR['friend'] = friend


def Q(*names, **kw):
    """An acting pose with changed steps."""
    return S(**dict(dict(whole='friend', own=names), **kw))


def before(steps, name, new):
    out = []
    for st in steps:
        if st[0] == name:
            out.append(new)
        out.append(st)
    return out


def behind(steps, name, new):
    out = []
    for st in steps:
        out.append(st)
        if st[0] == name:
            out.append(new)
    return out


def frame_at(c, ang):
    a = math.radians(ang)
    return lambda x, y: add(c, rot((x, y), a))


# ============================================================================= hands and pockets

@own
def pinch(F, steps):
    """The near hand holds something between thumb and forefinger, the little finger is in the way of nobody."""
    plain = F.hand

    def hand(g, wr, fist, kind, hm, lw, far):
        if far:
            return plain(g, wr, fist, kind, hm, lw, far)
        d = norm(sub(fist, wr))
        n, r = perp(d), F.b['fist']

        def at(u, v):
            return add(wr, add(mul(d, u * r), mul(n, v * r)))
        polys = [catmull([at(-0.2, -0.7), at(1.0, -0.95), at(1.35, -0.2), at(1.1, 0.75), at(-0.2, 0.75)], True, 3),
                 seg_quad(at(0.9, -0.62), at(2.35, 0.12), 0.34 * r, 0.24 * r), seg_quad(at(0.6, 0.55), at(2.2, 0.42), 0.34 * r, 0.24 * r),
                 seg_quad(at(0.5, -0.8), at(1.75, -1.5), 0.27 * r, 0.2 * r)]
        g.fill(g.mask(polys=polys, circles=[(*at(2.3, 0.2), 0.26 * r), (*at(1.75, -1.5), 0.2 * r)]), hm, shade=0.45, hi=0.25)
        g.line([at(1.0, 0.12), at(1.9, 0.22)], 0.6, hm.shadow, 0.95)
        g.line([at(0.8, -0.75), at(1.3, -0.45)], 0.6, hm.shadow, 0.8)
    F.hand = hand


@own
def jacket_pocket(F, steps):
    """The near hand in the pocket of the jacket, not of the trousers: a slanting welt, the knuckles under the cloth."""
    def pocket(wr, fist, rw):
        m = F.L.jmat
        d = norm(sub(fist, wr))
        n, r, w = perp(d), F.b['fist'], rw + 0.6

        def at(u, v):
            return add(wr, add(mul(d, u), mul(n, v)))
        g = F.cv.group(inner_line=False)
        g.fill(g.mask(polys=[catmull([at(-0.2, -w), at(0.1, 0), at(-0.2, w), at(r, r * 1.1), at(r * 1.8, r * 0.8), at(r * 2.1, 0),
                                      at(r * 1.8, -r * 0.8), at(r, -r * 1.1)], True, 4)]), m, shade=0.8, hi=0.5)
        g.line([at(r * 1.1, -r * 0.9), at(r * 1.8, -r * 0.6), at(r * 2.0, 0), at(r * 1.8, r * 0.6), at(r * 1.1, r * 0.9)], 0.8, m.shadow, 0.9)
        g.line([at(-0.1, -w - 0.3), at(0.2, 0), at(-0.1, w + 0.3)], 1.3, m.ink, 1.0, clip_to_group=False)
        g.line([at(0.65, -w), at(0.9, 0), at(0.65, w)], 0.8, m.light, 0.9)
        g.commit()
    F.pocket = pocket


# ============================================================================= things

@own
def key(F, steps):
    """A door key in the near fist: 'key' = how far it is turned (0 bit down, 1 seen from the edge), 'click' = two small strokes."""
    p = F.s.pose

    def draw_key():
        w, f = F.s.wr_n, F.s.fist_n
        T = frame_at(add(f, mul(norm(sub(f, w)), F.b['fist'] * 0.7)), math.degrees(math.atan2(f[1] - w[1], f[0] - w[0])))
        g = F.cv.group()
        bit = 1.7 * (1.0 - p.get('key', 0.0)) + 0.3
        g.fill(g.mask(polys=[seg_quad(T(0, 0), T(3.9, 0), 0.5, 0.45), [T(2.2, 0), T(3.9, 0), T(3.9, -bit), T(3.2, -bit), T(3.0, -bit * 0.6), T(2.2, -bit * 0.6)]]),
               GOLD, shade=0.3, hi=0.3)
        g.commit()
        if p.get('click'):
            g = F.cv.group(inner_line=False)
            for a in (-52, 0, 52):
                U = frame_at(T(4.2, 0), a + math.degrees(math.atan2(f[1] - w[1], f[0] - w[0])))
                g.line([U(1.4, 0), U(3.2, 0)], 1.5, (255, 240, 180), 1.0, clip_to_group=False)
            g.commit()
    return before(steps, 'arm_n', ('key', draw_key))


def writer(F, tip, col, end=None, ln=7.0):
    """A pen or a pencil from its tip through the near fist. Thin things are lines: an inked group would be all ink."""
    d = norm(sub(F.s.fist_n, tip))
    top, a = add(tip, mul(d, ln)), add(tip, mul(d, 1.3))
    g = F.cv.group(inner_line=False)
    g.line([tip, a], 1.6, INK, 1.0, clip_to_group=False)
    g.line([a, top], 3.8, INK, 1.0, clip_to_group=False)
    g.line([a, top], 2.0, col, 1.0, clip_to_group=False)
    if end:
        g.line([add(top, mul(d, -1.0)), top], 2.0, end, 1.0, clip_to_group=False)
    g.commit()
    f, w = F.s.fist_n, F.s.wr_n                 # the fingers close over it
    g = F.cv.group(inner_line=False)
    k = F.b['fist']
    g.fill(g.mask(circles=[(*add(f, mul(norm(sub(f, w)), 0.1 * k)), 0.62 * k)]), F.L.skin, shade=0.3, hi=0.2)
    g.commit()


def thumb(F, a, c):
    """The far thumb, laid over what the far hand holds."""
    g = F.cv.group(inner_line=False)
    r = F.b['fist'] * 0.42
    g.fill(g.mask(polys=[seg_quad(a, c, r, r * 0.85)], circles=[(*a, r), (*c, r * 0.85)]), F.L.skin, shade=0.2, hi=0.2)
    g.line([add(a, (r, 0.2)), add(c, (r, 0))], 0.7, F.L.skin.shadow, 1.0, clip_to_group=False)
    g.commit()


def aim(pose, body, sheet, dx, dy):
    """Puts the near hand where the point of the pen is on the sheet the far hand holds."""
    tip = sheet(solve(pose, body), pose)
    return dict(pose, hn_at=('abs', tip[0] + dx, tip[1] + dy))


def squiggle(g, a, c, amp=0.5, k=5):
    n = perp(norm(sub(c, a)))
    g.line([add(lerp(a, c, i / k), mul(n, amp * (1 if i % 2 else -1))) for i in range(k + 1)], 1.0, INK, 1.0)


def word(s, p, i):
    T = frame_at(add(s.fist_f, (0.6, -3.0)), p.get('book_ang', -8.0))
    return T(0.8, -1.5 + 1.9 * i), T(4.2, -2.0 + 1.9 * i)


@own
def notebook(F, steps):
    """A pocket book in the far hand: 'book' = open, shut or snap, 'words' = how many stand in it, the pen writes the last one."""
    p, f = F.s.pose, F.s.fist_f
    T = frame_at(add(f, (0.6, -3.0)), p.get('book_ang', -8.0))
    n = p.get('words', 0)
    line = lambda i: word(F.s, p, i)

    def book():
        g = F.cv.group()
        if p['book'] == 'open':
            g.fill(g.mask(polys=[[T(-5.4, -3.8), T(0, -3.1), T(5.4, -3.8), T(5.4, 3.5), T(0, 4.2), T(-5.4, 3.5)]]), LEATHER, shade=0.3, hi=0.3)
            for sg in (-1, 1):
                g.fill(g.mask(polys=[[T(0, -2.8), T(sg * 2.6, -3.7), T(sg * 4.8, -3.4), T(sg * 4.8, 2.8), T(sg * 2.6, 2.6), T(0, 3.4)]]), PAPER,
                       shade=0.5 if sg > 0 else 0.9, hi=0.0)
            g.line([T(0, -2.9), T(0, 3.4)], 0.9, PAPER.shadow, 1.0)
            for i in range(3):
                g.line([T(-4.0, -1.8 + 1.7 * i), T(-1.0, -1.3 + 1.7 * i)], 0.7, (168, 160, 180), 1.0)
            for i in range(n):
                squiggle(g, *line(i))
        else:
            g.fill(g.mask(polys=[[T(-2.6, -3.6), T(2.6, -3.6), T(2.6, 3.4), T(-2.6, 3.4)]]), LEATHER, shade=0.6, hi=0.5)
            g.fill(g.mask(polys=[[T(1.9, -3.3), T(2.6, -3.3), T(2.6, 3.1), T(1.9, 3.1)]]), PAPER, shade=0.0, hi=0.0)
            g.line([T(-1.8, -3.4), T(-1.8, 3.2)], 0.7, LEATHER.light, 0.9)
            g.line([T(1.0, -3.5), T(1.0, 3.3)], 0.8, (232, 190, 110), 1.0)             # the elastic
        g.commit()
        thumb(F, add(f, (-0.5, -0.6)), add(f, (0.8, -1.8)))
        if p['book'] == 'snap':
            g = F.cv.group(inner_line=False)
            for x, y, u, v in ((4.0, -4.6, 5.8, -6.4), (4.8, -1.8, 7.2, -2.4), (1.6, -5.2, 2.2, -7.4)):
                g.line([T(x, y), T(u, v)], 1.5, (255, 246, 220), 1.0, clip_to_group=False)
            g.commit()

    def pen():
        if p.get('pen', True):
            writer(F, line(n - 1)[1] if n else add(F.s.fist_n, (1.4, -3.4)), (196, 200, 216))
    return behind(before(steps, 'arm_n', ('book', book)), 'arm_n', ('pen', pen))


def scribble(s, p):
    T = frame_at(add(s.fist_f, (0.8, -2.6)), p.get('pad_ang', 10.0))
    return T(p.get('to', 2.0), -1.2 + 1.75 * max(p.get('words', 0) - 1, 0))


@own
def pad(F, steps):
    """Dot's order pad in the far hand, a pencil with a rubber in the near one: 'words' = lines written, 'ear' = it is just coming from
    behind the ear."""
    p, f = F.s.pose, F.s.fist_f
    T = frame_at(add(f, (0.8, -2.6)), p.get('pad_ang', 10.0))
    n = p.get('words', 0)

    def paper():
        g = F.cv.group()
        g.fill(g.mask(polys=[[T(-3.1, -4.0), T(3.1, -4.0), T(3.1, 4.0), T(-3.1, 4.0)]]), PAPER, shade=0.4, hi=0.0)
        g.fill(g.mask(polys=[[T(-3.1, -4.0), T(3.1, -4.0), T(3.1, -2.5), T(-3.1, -2.5)]]), Mat(PINK), shade=0.0, hi=0.0)
        for i in range(3):
            y = -1.2 + 1.75 * i
            if i < n:
                squiggle(g, T(-2.1, y), T(2.0 if i < n - 1 else p.get('to', 2.0), y), 0.5, 6)
            else:
                g.line([T(-2.2, y + 0.4), T(2.2, y + 0.4)], 0.6, (196, 186, 200), 1.0)
        g.commit()
        thumb(F, add(f, (-0.9, -0.4)), add(f, (0.2, -1.5)))

    def pencil():
        tip = F.H((0.02, -0.1)) if p.get('ear') else scribble(F.s, p) if p.get('on', True) else add(F.s.fist_n, (2.2, -3.0))
        writer(F, tip, (246, 190, 70), PINK, 8.0)
    return behind(before(steps, 'arm_n', ('pad', paper)), 'arm_n', ('pencil', pencil))


@own
def plate(F, steps):
    """A diner plate with a pink rim, flat on the near hand; a cup stands on it at 12 in front, 19.6 up."""
    def china():
        f = F.s.fist_n
        c = add(f, (1.3, -1.9))
        g = F.cv.group()
        g.fill(g.mask(polys=[[add(c, q) for q in ((-6.0, 0.2), (6.0, 0.2), (2.8, 2.2), (-2.8, 2.2))]]), CHINA.darker(0.1), shade=0.6, hi=0.0)
        g.fill(g.mask(polys=[ellipse_pts(c[0], c[1], 6.8, 2.0, 0, 36)]), CHINA, shade=0.25, hi=0.4)
        g.line(ellipse_pts(c[0], c[1], 5.9, 1.5, 0, 36), 0.9, PINK, 1.0, closed=True)
        g.line(ellipse_pts(c[0], c[1] + 0.1, 3.7, 0.8, 0, 28), 0.7, CHINA.shadow, 1.0, closed=True)
        g.commit()
        thumb(F, add(f, (-3.2, -0.8)), add(f, (-1.4, -2.3)))
    return behind(steps, 'arm_n', ('plate', china))


def lap(F):
    """The top of the thighs, half-way to the knee."""
    s = F.s
    c = lerp(s.hj_n, s.knee_n, 0.56)
    return (c[0], min(c[1], lerp(s.hj_f, s.knee_f, 0.56)[1]) - 2.5 * F.b['limb'])


@own
def lap_case(F, steps):
    """The briefcase on his knees, in place of the one that hangs from the far hand."""
    def case():
        x, y = lap(F)
        T = lambda u, v: (x + u, y + v)
        g = F.cv.group()
        g.line([T(-1.4, -5.6), T(-1.2, -7.0), T(1.4, -7.0), T(1.6, -5.6)], 1.8, (60, 40, 30), 1.0, clip_to_group=False)
        g.fill(g.mask(polys=[[T(-4.9, -5.7), T(4.9, -5.7), T(5.2, 0.6), T(-5.2, 0.6)]]), Mat((96, 60, 40)), shade=0.7, hi=0.5)
        g.line([T(-5.0, -3.6), T(5.0, -3.6)], 0.8, (60, 40, 30), 1.0)
        for u in (-2.9, 2.9):
            g.fill(g.mask(polys=[[T(u - 0.6, -4.3), T(u + 0.6, -4.3), T(u + 0.6, -2.8), T(u - 0.6, -2.8)]]), GOLD, shade=0.0, hi=0.0)
        g.commit()
    return before([st for st in steps if st[0] != 'held'], 'arm_n', ('case', case))


@own
def lap_bag(F, steps):
    """The groceries on her knees, an arm round them: a loaf, a carton of milk, something green."""
    def bag():
        x, y = lap(F)
        T = lambda u, v: (x + 1.6 + u, y + v)
        g = F.cv.group()
        g.fill(g.mask(polys=[catmull([T(-2.8, -7.0), T(-3.6, -9.6), T(-2.2, -10.6), T(-1.0, -9.4), T(-0.6, -7.0)], True, 4)]), Mat((90, 170, 70)), shade=0.4, hi=0.3)
        g.fill(g.mask(polys=[seg_quad(T(0.6, -6.6), T(1.6, -10.8), 1.2, 1.1)], circles=[(*T(1.6, -10.8), 1.1)]), Mat((206, 146, 84)), shade=0.5, hi=0.4)
        for k in (0.35, 0.7):
            q = lerp(T(0.6, -6.6), T(1.6, -10.8), k)
            g.line([add(q, (-0.7, 0.3)), add(q, (0.6, -0.4))], 0.7, (150, 96, 56), 1.0)
        g.commit()
        g = F.cv.group()
        g.fill(g.mask(polys=[[T(-3.8, -7.4), T(-2.6, -7.0), T(-1.3, -7.6), T(0.0, -7.0), T(1.3, -7.6), T(2.6, -7.0), T(3.8, -7.4), T(3.5, 0.5), T(-3.5, 0.5)]]),
               Mat((196, 160, 112), (150, 112, 74), (226, 200, 160)), shade=0.9, hi=0.4)
        g.line([T(-1.9, -6.6), T(-1.6, 0.2)], 0.7, (150, 112, 74), 0.9)
        g.commit()
    return before([st for st in steps if st[0] != 'held'], 'arm_n', ('bag', bag))


# ============================================================================= Nico from behind

def nico_back(F, _):
    """Nico on a ladder, his back to us (keys as in wear_town.back_view): the red band is knotted behind, the ribbons hang."""
    s, b, L = F.s, F.b, F.L
    q = s.pose['bk']
    k = b['stand_hip'] / 17.9
    hip, up = mul(q['hip'], k), ang_dir(q['lean'])
    right = (-up[1], up[0])
    N = add(hip, mul(up, b['torso']))
    lw, T = b['limb'], b['torso']

    def at(x, u):
        return add(add(hip, mul(right, x)), mul(up, u))

    def leg(sg, f):
        f = mul(f, k)
        an, hj = (f[0], f[1] - b['ankle']), at(sg * 1.6, -0.6)
        kn = ik2(hj, an, b['thigh'], b['shin'], 'back' if sg < 0 else 'fwd')[0]
        g = F.cv.group()
        g.fill(g.mask(polys=[seg_quad(hj, kn, 2.9 * lw, 2.1 * lw), seg_quad(kn, an, 2.1 * lw, 1.6 * lw)],
                      circles=[(*hj, 2.9 * lw), (*kn, 2.1 * lw)]), L.pants, shade=1.0, hi=0.35)
        g.line([add(kn, (-1.3, 0.2)), add(kn, (1.2, 0.6))], 0.8, L.pants.shadow, 0.9)
        g.line([add(lerp(kn, an, 0.86), (-1.7, 0)), add(lerp(kn, an, 0.86), (1.7, 0))], 0.9, L.pants.shadow, 1.0)
        g.commit()
        g = F.cv.group()
        g.fill(g.mask(polys=[catmull([add(an, p) for p in ((-1.7, -0.9), (1.7, -0.9), (2.0, 1.6), (-2.0, 1.6))], True, 3)]), L.shoe, shade=0.6, hi=0.2)
        g.line([add(an, (-2.1, 1.2)), add(an, (2.1, 1.2))], 1.5, (250, 246, 240), 1.0)
        g.commit()

    def seat():
        g = F.cv.group()
        pts = [at(-3.5, 3.6), at(3.5, 3.6), at(4.2, 0.0), at(3.2, -3.0), at(0.0, -2.2), at(-3.2, -3.0), at(-4.2, 0.0)]
        g.fill(g.mask(polys=[catmull(pts, True, 4)]), L.pants, shade=1.0, hi=0.35)
        for x in (-2.0, 2.0):
            g.line([at(x - 1.1, 0.7), at(x + 1.1, 0.7), at(x + 1.0, -1.1), at(x, -1.7), at(x - 1.0, -1.1), at(x - 1.1, 0.7)], 0.8, L.pants.light, 0.9)
        g.commit()

    def arm(sg, h):
        sh = add(add(N, mul(up, -1.8)), mul(right, sg * 4.2))
        h = mul(h, k)
        d = sub(h, sh)
        reach = (b['ua'] + b['fa']) * 0.99
        if math.hypot(*d) > reach:
            h = add(sh, mul(norm(d), reach))
        el = ik2(sh, h, b['ua'], b['fa'], 'back' if sg < 0 else 'fwd')[0]
        rs, re, rw = 2.3 * lw + 0.5, 1.7 * lw + 0.5, 1.3 * lw + 0.4
        end, f = lerp(el, h, 0.72), b['fist']
        g = F.cv.group(occlude=0.25)
        g.fill(g.mask(polys=[seg_quad(el, h, 1.6 * lw, 1.2 * lw)], circles=[(*h, f)]), L.skin, shade=0.6, hi=0.3)
        for v in (-0.35, 0.35):
            g.line([add(h, (v * f, -0.9 * f)), add(h, (v * f, 0.1))], 0.6, L.skin.shadow, 0.9)
        g.fill(g.mask(polys=[seg_quad(sh, el, rs, re), seg_quad(el, end, re, rw + 0.2)], circles=[(*sh, rs), (*el, re)]), L.jmat, shade=1.0, hi=0.45)
        g.fill(g.mask(polys=[seg_quad(lerp(sh, el, 0.34), lerp(sh, el, 0.56), rs + 0.3, rs + 0.1)]) * (g.img_a > 0.5), Mat((214, 52, 56)), shade=0.5, hi=0.2)
        n = perp(norm(sub(end, el)))
        c = lerp(el, h, 0.58)
        g.line([add(c, mul(n, 2.2)), add(c, mul(n, -2.2))], 0.9, L.jmat.shadow, 1.0)
        g.line([add(el, mul(n, 0.9)), add(lerp(el, end, 0.4), mul(n, -0.2))], 0.7, L.jmat.shadow, 0.9)
        g.commit()

    def torso():
        g = F.cv.group(occlude=0.35)
        w = 5.4
        pts = [at(-1.7, T + 0.6), at(1.7, T + 0.6), at(w - 0.8, T - 0.7), at(w, T - 3.0), at(w - 0.5, 6.0), at(4.5, 1.2),
               at(-4.5, 1.2), at(-w + 0.5, 6.0), at(-w, T - 3.0), at(-w + 0.8, T - 0.7)]
        g.fill(g.mask(polys=[catmull(pts, True, 4)]) * g.mask(polys=[F.halfplane(at(0, 1.2), up)]), L.jmat, shade=1.2, hi=0.5)
        g.line([at(0, T - 1.0), at(0, 3.2)], 0.8, L.jmat.shadow, 0.9)
        for sg in (-1, 1):                                                  # the shoulder blades pull at the cloth
            g.line([at(sg * 4.4, T - 3.6), at(sg * 2.2, T - 5.4)], 0.9, L.jmat.shadow, 0.95)
            g.line([at(sg * 4.0, 5.6), at(sg * 2.4, 4.4)], 0.8, L.jmat.shadow, 0.9)
        g.line([at(-6, 3.1), at(6, 3.1)], 1.0, L.jmat.shadow, 1.0)
        for i in range(-4, 5):
            g.line([at(i * 1.05, 2.9), at(i * 1.05, 1.2)], 0.6, L.jmat.shadow, 0.8)
        g.commit()
        g = F.cv.group()
        g.fill(g.mask(polys=[catmull([at(-2.5, T + 1.2), at(2.5, T + 1.2), at(3.0, T - 0.3), at(0, T - 0.9), at(-3.0, T - 0.3)], True, 4)]), L.jmat, shade=0.4, hi=0.4)
        g.commit()

    def head():
        R = b['R']
        lift, a = q['up'], math.radians(q['tilt'])
        c = add(add(N, mul(up, b['neck'] + R * (0.86 - 0.16 * lift))), (math.sin(a) * R * 0.5, 0.0))
        H = lambda x, y: add(c, rot((x * R, y * R), a))
        E = lambda x, y, rx, ry, n=16: [H(*p) for p in ellipse_pts(x, y, rx, ry, 0, n)]
        dx, dy = F.drag_local('hair', 0.3)
        g = F.cv.group(occlude=0.4)
        g.fill(g.mask(polys=[E(-1.0, 0.24, 0.18, 0.25), E(1.0, 0.24, 0.18, 0.25)]), L.skin, shade=0.2, hi=0.0)
        g.fill(g.mask(polys=[[H(-0.5, 0.6), H(0.5, 0.6), H(0.52, 1.12), H(-0.52, 1.12)]]), L.skin, shade=0.8, hi=0.0)
        g.commit()
        g = F.cv.group(occlude=0.4)
        sp = [((-0.78, 0.0), (-1.12, 0.3), (-0.72, 0.46)), ((-0.86, -0.5), (-1.24, -0.5), (-0.88, 0.06)), ((-0.42, -0.86), (-1.12, -1.26), (-0.88, -0.36)),
              ((0.06, -0.94), (-0.4, -1.66), (-0.56, -0.8)), ((0.6, -0.8), (0.52, -1.62), (-0.06, -0.94)), ((0.9, -0.36), (1.26, -1.2), (0.44, -0.86)),
              ((0.88, 0.06), (1.24, -0.44), (0.86, -0.5)), ((0.72, 0.46), (1.12, 0.34), (0.78, 0.0))]
        nape = [(-0.8, 0.3), (-0.62, 0.92), (-0.34, 0.72), (-0.16, 1.06), (0.08, 0.76), (0.34, 1.04), (0.46, 0.7), (0.68, 0.88), (0.8, 0.3)]
        spikes = [[H(*p), H(t[0] + dx, t[1] - 0.1 * lift + dy), H(*r)] for p, t, r in sp]
        g.fill(g.mask(polys=[E(0, -0.12, 0.98, 0.9, 40), [H(*p) for p in nape]] + spikes), L.hair, shade=0.9, hi=0.35)
        for p, t, r in sp[1:7]:
            m = lerp(p, r, 0.5)
            g.line([H(m[0] * 0.62, m[1] * 0.62), H(lerp(m, t, 0.5)[0], lerp(m, t, 0.5)[1])], 0.7, L.hair.light, 0.8)
        g.commit()
        g = F.cv.group()
        g.fill(g.mask(polys=[[H(-1.04, -0.42), H(0, -0.26), H(1.04, -0.42), H(1.02, -0.18), H(0, 0.0), H(-1.02, -0.18)]]), L.band, shade=0.3, hi=0.2)
        g.commit()
        g = F.cv.group()
        t = F.drag('tails', 0.6)
        for sg, ln in ((-1, 1.0), (1, 0.8)):
            pts = [add(H(0.04 * sg, -0.12), (sg * (0.12 + 0.34 * u) * R * u ** 0.5 + t[0] * u, ln * R * 1.15 * u + t[1] * u * 0.5)) for u in (0, 0.25, 0.5, 0.75, 1)]
            g.fill(g.mask(polys=[ribbon(pts, [0.13 * R, 0.17 * R, 0.17 * R, 0.16 * R, 0.13 * R])]), L.band, shade=0.4, hi=0.2)
        g.fill(g.mask(polys=[E(0, -0.12, 0.2, 0.17)]), L.band, shade=0.3, hi=0.3)
        g.commit()
    return [('leg_l', lambda: leg(-1, q['fl'])), ('leg_r', lambda: leg(1, q['fr'])), ('seat', seat), ('arm_f', lambda: arm(-1, q['l'])),
            ('arm_n', lambda: arm(1, q['r'])), ('torso', torso), ('head', head)]


wear.WEAR['nico_back'] = nico_back


# ============================================================================= who does what

LONG = [0, 0, 0, 1, 1, 1, 0, 0, 2, 2, 2, 2, 2, 1, 1]


def nico(A):
    # one leg carries him, the other shoe is what he looks at
    def pockets(k, **kw):
        return Q('jacket_pocket', **dict(dict(hip=(-1.2, -17.8 - 0.25 * k), lean=1.0 - 0.6 * k, tilt=15.0 - k, fn=(4.8, 0.0), ff=(-1.8, 0.0), toe_n=-10.0,
                                              hn_at=('hip', 0.62, 4.1), hand_n='pocket', eb_n='back', hf_at=('hip', 0.9, 4.0), hand_f='pocket', eb_f='back',
                                              expr='shy', look=(0.7, 1.0)), **kw))
    A['pockets'] = dict(frames=[pockets(0.0), pockets(1.0), pockets(0.3, toe_n=-26.0, tilt=17.0), pockets(0.4, blink=True)],
                        seq=[0, 0, 0, 1, 1, 1, 0, 0, 2, 2, 0, 2, 2, 0, 1, 1, 3, 0], fps=5, loop=True, vel=still, drag=0.5)
    # somebody has him by the cuff: the wrist is up, the hand hangs from it
    st = STANDS['nico']

    def held(k, **kw):
        return S(**dict(dict(st, hip=(0.2, -17.7 - 0.3 * k), lean=2.0 - 0.6 * k, hn=(0, 0), hn_at=('abs', -8.4, -23.4 - 0.25 * k), hand_n='relax', eb_n='back',
                             fist_ang_n=100.0, hf_at=('hip', 0.8, 0.4), hand_f='pocket', expr='easy'), **kw))
    A['hold_sleeve'] = dict(frames=[held(0.0), held(1.0), held(0.5, look=(-0.9, 0.3), tilt=3.0, expr='smile')], seq=LONG, fps=4, loop=True, vel=still, drag=0.4)

    def lad(l, r, fl, fr, hip, lean, tilt, up):
        bk = dict(l=(-9.4, l), r=(9.4, r), fl=fl, fr=fr, hip=hip, lean=lean, tilt=tilt, up=up)
        return S(whole='nico_back', bk=bk, hip=hip, lean=0.0, hn=bk['r'], hf=bk['l'], bounds=(-18.0, -56.0, 18.0, 1.0))
    A['climb'] = dict(frames=[
        lad(-41.5, -33.0, (-2.4, 0.0), (2.6, -7.0), (-0.5, -18.0), -3.0, 4.0, 0.7), lad(-39.4, -37.6, (-2.5, -2.4), (2.5, -4.4), (0.0, -19.4), 0.0, 0.0, 0.6),
        lad(-33.0, -41.5, (-2.6, -7.0), (2.4, 0.0), (0.5, -18.0), 3.0, -4.0, 0.7), lad(-37.6, -39.4, (-2.5, -4.4), (2.5, -2.4), (0.0, -19.4), 0.0, 0.0, 0.6)],
        fps=7, loop=True, vel=still, drag=0.4)
    # what he lifts lies on both hands, left and right of all that hair: the near arm passes before it (the poses of all fighters hide both arms behind the head)
    for n in ('carry', 'carry_walk'):
        A[n] = dict(A[n], frames=[dict(f, near_arm_back=False, hn=(-9.6, f['hn'][1] + 0.7), hf=(9.0, f['hf'][1] + 0.5), eb_n='back', eb_f='fwd',
                                       carry_pt=(-0.4, f['hn'][1] - 0.5)) for f in A[n]['frames']])
    return A


def tess(A):
    st = STANDS['tess']

    def hold(k, **kw):
        return Q('pinch', **dict(dict(st, hip=(-0.2, -17.9 - 0.3 * k), lean=1.0 - 0.6 * k, tilt=-5.0, hn_at=('abs', 13.6, -26.2 - 0.25 * k), hand_n='relax', eb_n='down',
                                      fist_ang_n=8.0, expr='wry', look=(-1.0, -0.5)), **kw))
    A['hold_sleeve'] = dict(frames=[hold(0.0), hold(1.0), hold(0.5, tilt=1.0, look=(1.0, 0.1), expr='tender')], seq=LONG[:8] + [1, 1, 0, 0, 0, 2, 2, 2, 1], fps=4,
                            loop=True, vel=still, drag=0.4)

    # the lock is behind her at the height of her hip: in, round, click, out, and the key goes into her pocket
    def lock(x, y, *n, **kw):
        return Q(*n, **dict(dict(hip=(-0.8, -17.7), lean=-5.0, twist=-0.2, tilt=2.0, hn=(x, y), hand_n='fist', eb_n='back', fist_ang_n=172.0, hf=(3.4, -17.6), fn=(1.6, 0.0),
                                 ff=(-3.4, 0.0), toe_f=8.0, look=(-1.0, 0.6), expr='busy', bounds=(-22.0, -40.0, 12.0, 1.0)), **kw))
    A['lock_up'] = dict(frames=[
        lock(-6.4, -23.4, 'key', lean=-1.0, hip=(-0.3, -17.8)), lock(-10.0, -21.4, 'key'), lock(-10.0, -21.8, 'key', key=1.0, lean=-6.5, hip=(-1.0, -17.4), eb_n='down', tilt=5.0),
        lock(-10.0, -21.4, 'key', click=True, expr='grin', tilt=-3.0), lock(-6.6, -19.0, hand_n='relax', fist_ang_n=120.0, lean=0.0, hip=(0.0, -17.8), expr='smile', look=(0.6, 0.0)),
        S(**dict(st, hn_at=('hip', 0.45, 0.4), hand_n='pocket', eb_n='back', expr='wry', tilt=-4.0))],
        seq=[0, 1, 2, 2, 3, 3, 4, 5], fps=11, loop=False, vel=still, drag=0.6)
    return A


def price(A):
    body = body_for({})

    def note(book, words=0, **kw):
        q = Q('notebook', **dict(dict(hip=(0.0, -17.7), lean=3.0, tilt=8.0, fn=(1.8, 0.0), ff=(-3.4, 0.0), toe_f=8.0, hf=(9.0, -25.4), hand_f='fist', eb_f='down', eb_n='down',
                                         hn=(13.4 + 0.2 * words, -29.4 + 1.6 * words), hand_n='fist', book=book, words=words, look=(1.0, 0.9), expr='composed'), **kw))
        return aim(q, body, lambda s, p: word(s, p, words - 1)[1], 0.6, 4.0) if words else q
    A['notebook'] = dict(frames=[
        note('shut', hn=(6.6, -23.6), tilt=6.0, hf=(8.0, -24.4), pen=False),
        note('open', tilt=-2.0, look=(1.0, 0.0), hn=(12.8, -22.4)),
        note('open', 1), note('open', 2, tilt=9.0), note('open', 3, tilt=10.0),
        note('snap', hf=(9.6, -26.4), hn=(6.4, -21.4), pen=False, tilt=-3.0, look=(1.0, 0.0), book_ang=6.0),
        note('shut', hf=(8.0, -21.6), hn=(3.2, -17.2), hand_n='relax', pen=False, tilt=0.0, look=(1.0, 0.0), lean=2.0, book_ang=14.0),
        note('shut', hf=(8.0, -21.8), hn=(3.2, -17.4), hand_n='relax', pen=False, tilt=0.5, look=(1.0, 0.0), lean=1.4, hip=(0.0, -17.95), book_ang=14.0)],
        seq=[0, 1, 1, 2, 2, 3, 3, 4, 4, 4, 1, 5, 5, 6, 6, 6, 7, 7, 7, 6, 6, 6, 7, 7], fps=5, loop=True, vel=still, drag=0.4)
    return A


def dot(A):
    st, body = STANDS['dot'], body_for(dict(body='elder', wide=True))

    def write(words, to, **kw):
        q = Q('pad', **dict(dict(st, hf=(8.6, -23.6), hand_f='fist', eb_f='down', eb_n='down', hn=(11.4 + 0.75 * to, -28.4 + 1.5 * words), hand_n='fist', words=words, to=to,
                                    lean=5.0, tilt=8.0, look=(1.0, 0.9), expr='smile'), **kw))
        return q if q.get('ear') or not q.get('on', True) else aim(q, body, scribble, 1.6, 3.6)
    A['write'] = dict(frames=[
        write(0, 0.0, ear=True, hn=(0, 0), hn_at=('head', -0.5, 0.36), eb_n='back', tilt=2.0, look=(1.0, 0.2)),
        write(1, -0.6), write(1, 2.0, tilt=9.0), write(2, -0.4), write(2, 2.0, tilt=9.0),
        write(2, 2.0, on=False, hn=(9.6, -20.0), tilt=-3.0, look=(1.0, -0.2), expr='easy')],
        seq=[0, 1, 2, 1, 2, 3, 4, 3, 4, 4, 5, 5, 5, 5, 5, 5], loop_from=1, fps=6, loop=True, vel=still, drag=0.4)

    def offer(x, y, **kw):
        return Q('plate', **dict(dict(st, hn=(x, y), hn_at=None, hand_n='open', fist_ang_n=-4.0, eb_n='down', hf_at=('hip', 0.9, 2.2), hf=(3.0, -18.0), hand_f='relax', lean=6.0,
                                      expr='smile', bounds=(0.0, -20.0, 23.0, 1.0)), **kw))
    A['offer'] = dict(frames=[offer(7.4, -20.6, lean=3.0, look=(1.0, 0.7), tilt=5.0), offer(10.9, -18.2), offer(10.9, -18.35, hip=(0.0, -17.85), tilt=-3.0, look=(1.0, -0.4))],
                      seq=[0, 1, 1, 1, 2, 2, 2], loop_from=1, fps=5, loop=True, vel=still, drag=0.5)

    def up(k, **kw):                       # at a hammering above her own door, at a wheel
        return S(**dict(dict(st, hip=(0.0, -17.6 - 0.3 * k), lean=-3.0 - 0.6 * k, tilt=-16.0 - k, look=(0.8, -1.0), expr='awe'), **kw))
    A['look_up'] = dict(frames=[up(0.0), up(1.0), up(0.6, expr='smile', look=(0.3, -1.0), tilt=-12.0)], seq=UP_SEQ, fps=4, loop=True, vel=still, drag=0.4)
    return A


def pip(A):
    def up(j, **kw):                        # j = height of the jump
        return S(**dict(dict(hip=(0.0, -18.0 - j), hn=(10.6, -41.6 - j), hf=(-11.6, -40.6 - j), hand_n='fist', hand_f='fist', eb_n='down', eb_f='down', lean=-3.0, tilt=-8.0,
                             expr='laugh', near_arm_back=True, bounds=(-14.0, -50.0, 14.0, 1.0)), **kw))
    A['cheer'] = dict(frames=[
        S(hip=(-1.4, -12.6), lean=17.0, tilt=-6.0, hn=(-5.6, -17.6), hf=(-7.6, -19.0), hand_n='fist', hand_f='fist', eb_n='back', eb_f='back', fn=(2.8, 0.0), ff=(-3.0, 0.0), expr='grin'),
        up(1.6, fn=(1.8, -1.2), ff=(-2.8, -0.9), toe_n=34.0, toe_f=40.0, lift_n=True, lift_f=True, expr='grin'),
        up(9.0, fn=(5.6, -14.6), ff=(-7.0, -12.6), toe_n=8.0, toe_f=52.0, lift_n=True, lift_f=True, lean=-5.0, tilt=-12.0),
        up(5.0, fn=(4.0, -5.6), ff=(-4.4, -5.2), toe_n=22.0, toe_f=30.0, lift_n=True, lift_f=True, lean=0.0, tilt=-4.0),
        up(-4.0, fn=(3.0, 0.0), ff=(-3.2, 0.0), hn=(11.6, -34.6), hf=(-11.8, -33.4), lean=5.0, tilt=-4.0, expr='happy')],
        seq=[0, 1, 2, 2, 3, 4], fps=10, loop=True, vel=[(0, 1), (0, -4), (0, -2), (0, 3), (0, 2)], contact=1)
    return A


SEAT = 11.0
SIT_SEQ = [0, 0, 0, 1, 1, 1, 0, 0, 0, 1, 1, 2, 0, 0, 1, 1, 3, 3, 3, 3, 1]
UP_SEQ = [0, 0, 0, 1, 1, 1, 0, 0, 2, 2, 2, 2, 1, 1]


def neighbour(sit, own_sit, up, *names, up_names=()):
    """sit: the way this one sits; own_sit: what he or she does now and then; up: looking at something high."""
    def fn(A):
        def s(k, **kw):
            d = dict(sit, seat=SEAT, hip=(sit.get('hx', -3.4), 0.0), lean=sit['lean'] - 1.0 * k, tilt=sit.get('tilt', 0.0) + 0.5 * k, head=(0.0, -0.25 * k))
            d.pop('hx', None)
            return Q(*names, **dict(d, **kw))

        def u(k, **kw):
            d = dict(dict(hip=(0.2, -17.7 - 0.3 * k), lean=-4.0 - 0.6 * k, tilt=-19.0 - k, look=(0.8, -1.0), expr='awe', hn=(1.6, -17.2), hf=(-1.0, -17.4), fn=(2.8, 0.0), ff=(-2.8, 0.0)), **up)
            return Q(*up_names, **dict(d, **kw))
        A['sit'] = dict(frames=[s(0.0), s(1.0), s(0.4, blink=True), s(0.5, **own_sit)], seq=SIT_SEQ, fps=4, loop=True, vel=still, drag=0.5)
        nod = sit.get('tilt', 0.0) + 9.0        # asleep where they sit, chin on the chest (the night before the crane)
        A['doze'] = dict(frames=[s(0.0, blink=True, tilt=nod), s(1.0, blink=True, tilt=nod + 2.5)], seq=[0, 0, 0, 0, 1, 1, 1, 1], fps=3, loop=True, vel=still, drag=0.5)
        flat = A['knockdown']['frames'][-1]                                     # .. and lying down, eyes shut (a knockdown ends with crosses for eyes)
        A['lie'] = dict(frames=[dict(flat, expr='easy', blink=True, tilt=flat['tilt'] + b) for b in (0.0, 2.0)], seq=[0, 0, 0, 0, 1, 1, 1, 1], fps=3, loop=True, vel=still, drag=0.5)
        A['look_up'] = dict(frames=[u(0.0), u(1.0), u(0.6, expr='smile', look=(0.3, -1.0), tilt=-15.0)], seq=UP_SEQ, fps=4, loop=True, vel=still, drag=0.4)
        return A
    return fn


wear.ANIMS.update(
    nico=nico, tess=lambda A: tess(wear_town.tess_anims(A)), tess_fair=lambda A: tess(wear_town.tess_anims(A)), price=price, dot=dot, pip=pip,
    # the jogger gets his breath back, elbows on his knees; he shades his eyes
    towna=neighbour(dict(lean=25.0, tilt=-10.0, fn=(6.4, 0.0), ff=(4.0, 0.0), toe_f=12.0, hn=(10.4, -19.6), hf=(11.8, -20.4), hand_n='relax', hand_f='fist', fist_ang_n=20.0, expr='easy'),
                    dict(tilt=6.0, look=(0.6, 1.0), expr='breath'),
                    dict(hf_at=('head', 1.16, -0.44), hand_f='open', eb_f='fwd', fist_ang_f=-8.0, arm_f=(0.9, 1.0))),
    # the clerk holds on to his briefcase; one hand forgets the knot of the tie
    townb=neighbour(dict(lean=1.0, fn=(6.2, 0.0), ff=(4.6, 0.0), hn_at=('abs', 0.6, -21.9), hf_at=('abs', 4.4, -22.1), hand_n='relax', hand_f='relax', fist_ang_n=24.0, fist_ang_f=24.0, eb_n='back', expr='easy'),
                    dict(tilt=3.0, look=(-0.9, 0.2)), dict(hn_at=('chest', 3.6, 3.6), hand_n='relax', eb_n='down', fist_ang_n=-40.0), 'lap_case'),
    # the boy in the hood: legs out, fists in the pouch, asleep with his eyes open
    townc=neighbour(dict(hx=-2.0, lean=-13.0, tilt=17.0, fn=(8.4, 0.0), ff=(6.0, 0.0), toe_n=-24.0, toe_f=-10.0, hn_at=('hip', 0.8, 4.0), hand_n='pocket', hf_at=('hip', 1.0, 4.0), hand_f='pocket',
                         eb_n='back', eb_f='back', expr='easy', look=(0.7, 0.9)), dict(tilt=5.0, look=(1.0, -0.2), toe_n=-34.0),
                    dict(hn_at=('hip', 0.75, 4.2), hand_n='pocket', eb_n='back', hf_at=('hip', 0.9, 4.2), hand_f='pocket', lean=-8.0, toe_f=6.0), 'jacket_pocket',
                    up_names=('jacket_pocket',)),
    # her shopping on her knees, an arm round it; a hand on her heart
    townd=neighbour(dict(lean=2.0, tilt=2.0, fn=(4.8, 0.0), ff=(6.4, 0.0), hn_at=('abs', 5.0, -16.6), hf_at=('abs', 7.2, -20.4), hand_n='open', hand_f='open', fist_ang_n=-4.0, eb_n='down', expr='smile'),
                    dict(tilt=8.0, look=(0.8, 0.9)), dict(hn_at=('chest', 5.2, 3.4), hand_n='open', eb_n='down', fist_ang_n=-20.0), 'lap_bag'))
for _n in ('pockets', 'hold_sleeve', 'lock_up', 'notebook', 'write', 'doze', 'lie'):
    if _n not in wear.ORDER:
        wear.ORDER.append(_n)
