"""The guests of the circus ring and the people of the last line: a few more poses for people who have their looks already.

A pose with whole='ring' is drawn as always, step by step, with these keys on top (ring() below):
  one_eye        True: the far eye stays shut, the near one is open
  hat_held       (degrees, scale)   the hard hat of the spec is in the near hand and not on the head
  thumb          degrees            the near fist sticks its thumb out in that direction (0 = to the right, -90 = up)
  darning        (needle, slack)    a red sock over the far hand, a darning needle in the near one (degrees, 0 = to the right, -90 = up)
  scoop          0..3               sawdust between the feet and in the air behind
"""
import copy
import math

import poses
import rig
import wear
from poses import P, S
from raster import Mat, catmull, hexc, rot, seg_quad
from rig import add, lerp, mul, norm, perp, sub
from wear_strands import insert, seqs

SOCK = Mat(hexc('#c8483c'), hexc('#7e2638'), hexc('#ee8468'))
SOCK_TOE = Mat(hexc('#f0dcb4'), hexc('#b08a78'), hexc('#fff6dc'))
DUSTY = Mat(hexc('#d9ac6c'), hexc('#97683f'), hexc('#f6dca2'))
YARN = hexc('#f2564a')
STEEL = hexc('#e8ecf6')


# ============================================================================= what the poses put into the picture

def _hat_in_hand(f, spec, ang, k):
    """The same hat that sits on the head, drawn round the near hand: the hand holds it by the brim."""
    h = copy.copy(f)
    h.L = copy.copy(f.L)
    h.L.spec = spec
    a, R = math.radians(ang), f.R * k
    c = add(f.s.fist_n, rot((0.35 * R, -0.10 * R), a))
    h.H = lambda p: add(c, rot((p[0] * R, (p[1] + 0.42) * R), a))
    h.hat()


def _thumb(f, ang):
    a = math.radians(ang)
    d = (math.cos(a), math.sin(a))
    c, r = f.s.fist_n, f.b['fist']
    hm = f.L.glove if f.L.glove is not None else f.L.skin
    g = f.cv.group()
    p, q = add(c, mul(d, 0.35 * r)), add(c, mul(d, 2.35 * r))
    g.fill(g.mask(polys=[seg_quad(p, q, r * 0.42, r * 0.34)], circles=[(q[0], q[1], r * 0.34)]), hm, shade=0.35, hi=0.25)
    g.commit()


def _sock(f):
    s, r = f.s, f.b['fist']
    d = norm(sub(s.fist_f, s.wr_f))
    n = perp(d)
    if n[0] < 0:
        n = mul(n, -1.0)
    at = lambda u, v: add(s.fist_f, add(mul(d, u * r), mul(n, v * r)))
    g = f.cv.group()
    leg = [at(-3.2, -0.95), at(-1.2, -1.05), at(0.6, -1.15), at(1.5, -0.55), at(1.75, 0.6), at(1.45, 1.9), at(0.55, 2.15), at(-0.1, 1.35), at(-1.4, 0.95), at(-3.2, 0.95)]
    m = g.mask(polys=[catmull(leg, True, 4)])
    g.fill(m, SOCK, shade=0.7, hi=0.35)
    g.fill(g.mask(polys=[catmull([at(1.9, 1.3), at(1.3, 2.4), at(0.2, 2.5), at(0.2, 1.5), at(0.9, 1.15)], True, 3)]) * (m > 0.5), SOCK_TOE, shade=0.3, hi=0.2)
    for u in (-2.9, -2.3):
        g.line([at(u, -1.05), at(u, 1.05)], 0.8, SOCK.shadow, 0.9)
    for k in (-0.35, 0.05, 0.45):                                       # the darn: a small grid in another red
        g.line([at(0.2 + k, -0.55), at(0.2 + k, 0.55)], 0.55, SOCK_TOE.base)
        g.line([at(-0.35, k * 1.1), at(0.8, k * 1.1)], 0.55, SOCK_TOE.base)
    g.commit()


def _needle(f, ang, slack):
    s, r = f.s, f.b['fist']
    a = math.radians(ang)
    d = (math.cos(a), math.sin(a))
    c = add(s.fist_n, mul(norm(sub(s.fist_n, s.wr_n)), 0.9 * r))
    p, q = add(c, mul(d, -1.6)), add(c, mul(d, 3.6))
    sock = add(s.fist_f, mul(norm(sub(s.fist_f, s.wr_f)), 0.5 * r))
    g = f.cv.group(inner_line=False)
    mid = add(lerp(p, sock, 0.5), (0.0, slack))
    g.line(catmull([p, mid, sock], False, 8), 0.95, YARN, clip_to_group=False)
    g.line([p, q], 2.0, (44, 30, 48), clip_to_group=False)
    g.line([p, q], 1.0, STEEL, clip_to_group=False)
    g.commit()


def _scoop(f, i):
    """A heap between the feet, and what flies: backwards, out under her coat."""
    x0 = f.s.hip[0]
    g = f.cv.group()
    heap = [(x0 - 11.5, 0.6), (x0 - 9.0, -2.4 - 0.5 * (i % 2)), (x0 - 4.0, -3.2 - 0.7 * ((i + 1) % 2)), (x0 + 1.0, -2.2), (x0 + 4.5, 0.6)]
    g.fill(g.mask(polys=[catmull(heap, True, 4)]), DUSTY, shade=0.5, hi=0.4)
    g.commit()
    g = f.cv.group()
    fly = [((-8.5, -6.5, 1.5), (-12.5, -9.5, 1.15), (-6.0, -4.5, 0.9)), ((-12.0, -10.5, 1.45), (-16.5, -11.0, 1.1), (-9.0, -5.5, 1.0)),
           ((-9.5, -7.5, 1.5), (-15.5, -13.0, 1.1), (-19.0, -7.5, 0.9)), ((-13.0, -9.5, 1.4), (-18.0, -8.0, 1.1), (-8.0, -5.0, 1.0))][i % 4]
    g.fill(g.mask(circles=[(x0 + x, y, r) for x, y, r in fly]), DUSTY, shade=0.25, hi=0.25)
    g.commit()


def ring(f, _):
    p = dict(f.s.pose)
    p.pop('whole')
    f.s.pose = p
    spec = f.L.spec
    if p.get('hat_held'):
        f.L.spec = dict(spec, hat=None)
    if p.get('one_eye'):
        eye = f.eye
        f.eye = lambda g, c, rx, ry, near, e: eye(g, c, rx, ry, near, dict(e, eye='open' if near else 'closed'))
    st = f.steps()
    if p.get('hat_held'):
        st = insert(st, 'arm_n', 'hat_in_hand', lambda: _hat_in_hand(f, spec, *p['hat_held']), before=True)
    if p.get('thumb') is not None:
        st = insert(st, 'arm_n', 'thumb', lambda: _thumb(f, p['thumb']))
    if p.get('darning'):
        st = insert(st, 'arm_f', 'sock', lambda: _sock(f))
        st = insert(st, 'arm_n', 'needle', lambda: _needle(f, *p['darning']), before=True)
    if p.get('scoop') is not None:
        st = insert(st, 'arm_n', 'sawdust', lambda: _scoop(f, p['scoop']), before=True)
    return st


wear.WEAR['ring'] = ring


# ============================================================================= the bows

WIDE = (-34.0, -66.0, 34.0, 2.0)
HEELS = dict(fn=(0.9, 0.0), ff=(-0.7, 0.0), toe_n=-4.0)


def once(frames, fps=7, **kw):
    n = len(frames)
    return dict(dict(frames=frames, fps=fps, loop=False, vel=([(0, 0), (0.7, 0.3), (1.1, 0.7), (0.3, 0.3)] + [(0, 0)] * n)[:n], drag=0.7), **kw)


def B(**kw):
    """What is common to the bows: a weapon, if the game puts one into the hand, hangs down behind."""
    return S(**dict(dict(hip=(0.0, -17.9), wang=128.0, weapon_behind=True, bounds=WIDE, expr='composed'), **kw))


def rhea(A):
    q = dict(fn=(3.6, 0.0), ff=(-3.0, 0.0), toe_n=-4.0, hn_at=('hip', 0.20, 2.2), hand_n='fist', eb_n='back', hf=(2.6, -17.2), twist=0.1)
    A['bow'] = once([B(lean=-1.5, tilt=-6.0, **q), B(lean=0.0, tilt=3.0, look=(1.0, -0.4), **q), B(lean=3.0, tilt=18.0, head=(1.0, 0.8), look=(1.0, -0.9), **q),
                     B(lean=2.6, tilt=15.0, head=(0.8, 0.6), look=(1.0, -0.8), **dict(q, expr='wry'))], fps=7)
    return A


def lou(A):
    q = dict(fn=(5.0, 0.0), ff=(-4.6, 0.0), hand_n='open', hand_f='open', eb_n='down', eb_f='down')
    A['bow'] = once([B(lean=-4.0, tilt=-9.0, expr='grin', hn=(13.0, -39.5), hf=(9.0, -31.0), near_arm_back=True, **q),
                     B(hip=(-0.6, -17.2), lean=12.0, tilt=-4.0, expr='laugh', hn=(15.0, -26.0), hf_at=('chest', 7.0, 5.4), **q),
                     B(hip=(-2.0, -16.4), lean=40.0, tilt=-2.0, expr='laugh', hn=(2.0, -15.5), hf_at=('chest', 8.0, 5.0), **q),
                     B(hip=(-3.2, -15.8), lean=58.0, tilt=-8.0, expr='laugh', hn=(-12.5, -30.5), hf_at=('chest', 8.6, 5.0), **dict(q, eb_n='back'))], fps=8)
    return A


def duke(A):
    q = dict(HEELS, hand_n='open', hand_f='open', eb_n='back', eb_f='back', hn_at=('thigh_n', 0.40, -1.6), hf_at=('thigh_f', 0.55, -0.6), fist_ang_n=78.0, fist_ang_f=78.0)
    A['bow'] = once([B(lean=-3.0, tilt=-7.0, expr='surprised', look=(-0.7, 0.0), **q), B(lean=6.0, tilt=-2.0, expr='busy', **q),
                     B(hip=(-1.4, -18.4), lean=24.0, tilt=-3.0, expr='busy', **dict(q, hn_at=('thigh_n', 0.52, -1.6), hf_at=('thigh_f', 0.70, -0.6))),
                     B(hip=(-2.2, -18.4), lean=35.0, tilt=-4.0, expr='busy', look=(1.0, 0.7), **dict(q, hn_at=('thigh_n', 0.62, -1.6), hf_at=('thigh_f', 0.80, -0.6)))], fps=6)
    return A


def otto(A):
    q = dict(fn=(3.0, 0.0), ff=(-3.0, 0.0), hand_n='relax', eb_n='down', hf_at=('hip', 0.10, -2.4), hand_f='relax', eb_f='back', whole='ring')
    A['bow'] = once([B(lean=0.0, tilt=0.0, hn_at=('head', 1.36, -0.40), fist_ang_n=-105.0, near_arm_back=True, **q),
                     B(lean=0.0, tilt=2.0, hn=(15.5, -38.0), fist_ang_n=-40.0, hat_held=(-10.0, 0.92), near_arm_back=True, **q),
                     B(hip=(-0.8, -17.7), lean=12.0, tilt=9.0, hn_at=('chest', 7.0, 4.6), fist_ang_n=-12.0, hat_held=(52.0, 0.92), look=(1.0, 0.7), **dict(q, expr='shy')),
                     B(hip=(-1.6, -17.5), lean=27.0, tilt=10.0, hn_at=('chest', 7.0, 4.4), fist_ang_n=0.0, hat_held=(78.0, 0.92), **dict(q, expr='bliss'))], fps=6)
    return A


def jett(A):
    q = dict(hand_n='open', hand_f='open', eb_n='down', eb_f='down')
    A['bow'] = once([B(hip=(0.0, -18.0), lean=-4.0, tilt=-9.0, expr='wry', fn=(3.0, 0.0), ff=(-2.4, 0.0), hn=(11.5, -34.0), hf=(-9.5, -34.0), **q),
                     B(hip=(-0.6, -17.0), lean=16.0, tilt=-6.0, expr='wry', fn=(5.6, 0.0), ff=(-6.0, 0.0), toe_n=-6.0, toe_f=30.0, hn=(11.5, -26.0), hf=(-11.0, -37.0), **q),
                     B(hip=(-2.0, -15.4), lean=40.0, tilt=-6.0, expr='bliss', fn=(7.4, 0.0), ff=(-9.0, 0.0), toe_n=-12.0, toe_f=52.0, hn_at=('chest', 8.4, 4.8), hf=(-9.0, -42.0), **q),
                     B(hip=(-3.0, -14.4), lean=54.0, tilt=-10.0, expr='bliss', fn=(8.0, 0.0), ff=(-10.5, 0.0), toe_n=-16.0, toe_f=58.0, hn_at=('chest', 8.8, 4.8), hf=(-6.5, -43.0), **q)],
                    fps=7)
    hold = A['carry']['frames'][0]
    b = rig.body_for(dict(body='slim'))
    s = rig.solve(hold, b)
    hn, hf = s.fist_n, s.fist_f

    # the head is pushed before the arms: his flying helmet lies over the picture and would hide them
    def h(**kw):                                                        # the hands are where 'carry' has them, the rest of him hangs from there
        return P(**dict(dict(hn_at=('abs',) + hn, hf_at=('abs',) + hf, hand_n='fist', hand_f='fist', fist_ang_n=-84.0, fist_ang_f=-84.0, eb_n='back', eb_f='fwd', head=(7.6, 8.4),
                             lift_n=True, lift_f=True, wang=hold['wang'], bounds=(-34.0, -66.0, 34.0, 2.0)), **kw))
    A['hang'] = dict(frames=[
        h(hip=(4.2, -27.2), lean=12.0, tilt=-10.0, fn=(-3.2, -12.0), ff=(-6.2, -14.0), toe_n=52.0, toe_f=60.0, expr='effort'),
        h(hip=(7.2, -27.5), lean=0.0, tilt=-2.0, fn=(8.2, -9.2), ff=(6.0, -9.8), toe_n=36.0, toe_f=42.0, expr='grin'),
        h(hip=(10.4, -27.2), lean=-13.0, tilt=6.0, fn=(21.6, -15.1), ff=(19.4, -12.6), toe_n=4.0, toe_f=12.0, expr='shout')], fps=4, loop=True, vel=[(-1.5, 0), (0, 0), (1.5, 0)])
    return A


def mae(A):
    q = dict(fn=(4.0, 0.0), ff=(-3.8, 0.0), toe_f=10.0, hand_n='fist', hand_f='fist', eb_n='down', eb_f='down', fist_ang_n=-62.0, fist_ang_f=-62.0, far_arm_front=True)
    A['bow'] = once([B(lean=1.0, tilt=-4.0, hn=(8.6, -26.0), hf=(11.4, -26.6), **q), B(lean=4.0, tilt=-1.0, hn_at=('chest', 3.6, 8.2), hf_at=('chest', 3.0, 10.4), look=(1.0, -0.3), **q),
                     B(hip=(-1.4, -17.4), lean=27.0, tilt=0.0, hn_at=('chest', 4.4, 7.4), hf_at=('chest', 3.8, 9.6), look=(1.0, -1.0), **dict(q, expr='wry')),
                     B(hip=(-1.0, -17.5), lean=17.0, tilt=1.0, hn_at=('chest', 4.2, 7.6), hf_at=('chest', 3.6, 9.8), look=(1.0, -0.9), **dict(q, expr='smile'))], fps=8)
    F = poses.fighter_anims('hero', 'mae', techniques=True)             # the three Nico learns from a manual: she copies every blow he has
    for n in ('spin_kick', 'slide', 'uppercut'):
        A[n] = F[n]
    k = A['spin_kick']['frames']
    k[2] = dict(k[2], hn=(11.5, -26.5))                                 # her glove is bigger than his hand: not before the mouth

    def sit(k, **kw):
        return S(**dict(dict(seat=16.0, hip=(-3.4, 0.0), lean=43.0 - 3.6 * k, tilt=-29.0 + 2.0 * k, fn=(4.6, 0.0), ff=(7.6, 0.0), hn=(11.6, -15.8 - 0.3 * k), hf=(14.4, -15.6 - 0.3 * k),
                             hand_n='relax', hand_f='relax', eb_n='back', eb_f='back', fist_ang_n=48.0, fist_ang_f=44.0, expr='composed'), **kw))
    A['sit'] = seqs([sit(0.0, expr='breath'), sit(0.6), sit(1.0)], seq=[0, 0, 1, 2, 2, 1], fps=4)
    return A


def birdie(A):
    q = dict(hand_n='open', hand_f='open', bounds=(-40.0, -72.0, 40.0, 9.0))
    A['bow'] = once([B(hip=(0.0, -17.6), lean=-6.0, tilt=-9.0, expr='happy', fn=(3.6, 0.0), ff=(-3.4, 0.0), toe_f=12.0, hn=(13.5, -44.0), hf=(-9.0, -42.0), near_arm_back=True, eb_n='down', eb_f='down', **q),
                     B(hip=(-0.8, -16.0), lean=10.0, tilt=0.0, expr='smile', fn=(5.4, 0.0), ff=(-7.0, 0.0), toe_f=36.0, hn=(17.0, -25.0), hf=(-12.5, -35.0), eb_n='down', eb_f='down', **q),
                     B(hip=(-2.4, -13.2), lean=36.0, tilt=8.0, expr='bliss', fn=(6.6, 0.0), ff=(-10.0, 0.0), toe_f=56.0, hn=(16.0, -16.5), hf=(-12.0, -32.0), eb_n='down', eb_f='up', **q),
                     B(hip=(-3.4, -11.4), lean=54.0, tilt=10.0, expr='bliss', fn=(6.8, 0.0), ff=(-12.0, 0.0), toe_f=62.0, hn=(9.5, -5.6), hf=(-11.5, -31.0), eb_n='back', eb_f='up', **q)],
                    fps=7)
    return A


def benny(A):
    q = dict(fn=(3.4, 0.0), ff=(-3.4, 0.0), hand_n='fist', hand_f='fist', eb_n='down', eb_f='down', fist_ang_n=-38.0, fist_ang_f=-38.0, far_arm_front=True)
    at = dict(hn_at=('chest', 5.4, 7.2), hf_at=('chest', 4.8, 9.4))
    A['bow'] = once([B(lean=0.0, tilt=-3.0, hn=(8.0, -24.0), hf=(10.4, -24.4), **dict(q, expr='smile')), B(lean=3.0, tilt=0.0, **dict(q, **at)),
                     B(hip=(-1.0, -17.6), lean=17.0, tilt=5.0, **dict(q, expr='bliss', **at)), B(hip=(-2.0, -17.4), lean=31.0, tilt=5.0, **dict(q, expr='bliss', **at))], fps=6)
    return A


# ============================================================================= Kowal: a deck chair, an armchair, a hole

def kowal(A):
    q = dict(fn=(2.6, 0.0), ff=(-2.6, 0.0), hn_at=('hip', -0.95, 3.2), hand_n='relax', eb_n='back', hf=(2.4, -17.2))
    A['bow'] = once([B(lean=1.0, tilt=-2.0, **q), B(lean=2.0, tilt=4.0, look=(1.0, 0.3), **q), B(lean=4.0, tilt=14.0, head=(0.8, 0.8), look=(1.0, 0.8), **dict(q, expr='tired')),
                     B(lean=5.0, tilt=18.0, head=(1.0, 1.0), look=(1.0, 0.8), **dict(q, expr='tired'))], fps=6)

    def d(k, **kw):
        return S(**dict(dict(hip=(1.3, -10.0), lean=-41.0 + 0.8 * k, tilt=20.0 - 1.6 * k, fn=(19.6, -7.6), ff=(20.6, -8.6), lift_n=True, lift_f=True, toe_n=-70.0, toe_f=-58.0, kb_n='up', kb_f='up',
                             hn_at=('chest', 7.6 - 0.2 * k, 5.4 + 0.5 * k), hf_at=('chest', 6.8 - 0.2 * k, 6.2 + 0.5 * k), hand_n='relax', hand_f='relax', eb_n='down', eb_f='down',
                             fist_ang_n=28.0, fist_ang_f=60.0, far_arm_front=True, expr='composed', blink=True, wang=128.0, weapon_behind=True, bounds=(-36.0, -56.0, 34.0, 2.0)), **kw))
    A['deck'] = seqs([d(0.0), d(0.5), d(1.0), d(0.8, whole='ring', one_eye=True, blink=False, look=(1.0, 0.2))],
                     seq=[0, 0, 1, 2, 2, 1, 0, 0, 1, 2, 2, 1, 0, 0, 1, 3, 3, 3, 3, 2, 2, 1], fps=4, drag=0.3)
    up = dict(blink=False, lean=-34.0, look=(1.0, -0.1))
    A['deck_talk'] = seqs([d(0.4, expr='talk', tilt=16.0, **up), d(0.8, expr='talk_b', tilt=12.0, **up)], fps=5, drag=0.3)
    t = dict(up, hand_n='fist', whole='ring', eb_n='down', far_arm_front=False)
    A['deck_point'] = once([d(0.4, expr='talk', tilt=15.0, hn_at=('chest', 5.0, 9.6), **dict(t, fist_ang_n=-50.0)),
                            d(0.8, expr='wry', tilt=9.0, hn_at=('chest', 2.6, 13.6), thumb=2.0, **dict(t, fist_ang_n=-70.0))], fps=7, drag=0.3)

    def s(**kw):
        return S(**dict(dict(seat=14.0, hip=(-3.6, 0.0), lean=5.0, tilt=12.0, fn=(5.2, 0.0), ff=(7.4, 0.0), hf=(10.4, -21.6), hand_f='fist', eb_f='down', fist_ang_f=-62.0, far_arm_front=True,
                             hand_n='relax', eb_n='down', look=(1.0, 0.8), expr='busy', whole='ring', bounds=(-24.0, -64.0, 30.0, 2.0)), **kw))
    A['darn'] = seqs([s(hn=(11.6, -26.6), fist_ang_n=20.0, darning=(42.0, 0.8)), s(hn=(15.2, -30.4), fist_ang_n=-30.0, darning=(-62.0, 0.4), tilt=11.0),
                      s(hn=(17.4, -34.6), fist_ang_n=-46.0, darning=(-78.0, 0.0), tilt=9.0, lean=4.0), s(hn=(15.6, -29.4), fist_ang_n=0.0, darning=(76.0, 2.4), tilt=11.0)], fps=5)
    lap = dict(hf_at=('thigh_f', 0.80, 2.2), fist_ang_f=8.0, hn_at=('thigh_n', 0.62, 1.6), fist_ang_n=24.0, darning=(-20.0, 2.0), look=(1.0, -0.1))
    A['darn_talk'] = seqs([s(lean=1.0, tilt=-1.0, **dict(lap, expr='talk')), s(lean=0.4, tilt=-4.0, **dict(lap, expr='talk_b'))], fps=5)

    def g(i, n, f, **kw):
        return P(**dict(dict(hip=(-3.6, -13.6), lean=66.0, tilt=-34.0, fn=(6.4, 0.0), ff=(-8.4, 0.0), toe_f=22.0, hn=n, hf=f, hand_n='open', hand_f='open', eb_n='fwd', eb_f='fwd', act=True,
                             far_arm_front=False, expr='effort', wang=128.0, weapon_behind=True, whole='ring', scoop=i, bounds=(-34.0, -52.0, 30.0, 3.0)), **kw))
    A['dig'] = dict(frames=[g(0, (6.0, -4.0), (-1.0, -3.0), fist_ang_n=80.0, fist_ang_f=150.0), g(1, (2.4, -2.6), (3.4, -5.6), fist_ang_n=120.0, fist_ang_f=110.0, hip=(-3.4, -13.2)),
                            g(2, (-2.0, -3.4), (6.6, -4.0), fist_ang_n=155.0, fist_ang_f=80.0), g(3, (3.0, -6.0), (2.6, -2.6), fist_ang_n=105.0, fist_ang_f=125.0, hip=(-3.4, -13.2))],
                    fps=12, loop=True, vel=[(0.6, 0), (0, 0.5), (-0.6, 0), (0, -0.5)])

    def st(k, **kw):
        return S(**dict(dict(hip=(0.0, -15.2 + 0.3 * k), lean=9.0 + 2.0 * k, tilt=-3.0 - 3.0 * k, fn=(1.6, 0.0), ff=(-1.6, 0.0), hn_at=('abs', 13.0, -24.3), hf_at=('abs', -9.0, -24.3),
                             hand_n='open', hand_f='open', eb_n='down', eb_f='down', fist_ang_n=2.0, fist_ang_f=178.0, wang=128.0, weapon_behind=True), **kw))
    A['stuck'] = seqs([st(0.0, expr='fight'), st(1.0, expr='angry')], seq=[0, 0, 0, 1, 1], fps=4)
    return A


def also(who, fn):
    old = wear.ANIMS.get(who)
    wear.ANIMS[who] = (lambda A: fn(old(A) or A)) if old else fn


NEW = dict(rhea=rhea, lou=lou, duke=duke, otto=otto, jett=jett, mae=mae, kowal=kowal, birdie=birdie, benny=benny)
for _who, _fn in NEW.items():
    also(_who, _fn)
wear.ORDER += ['bow', 'deck', 'deck_talk', 'deck_point', 'darn', 'darn_talk', 'dig', 'stuck', 'hang']
