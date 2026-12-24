"""Gestures of the story scenes (docs/after_hours/4_story.md) for people who have their looks already: a hand on a rail that hums, a broom, a
bandage, a cap in both hands, a driver at his window.

A pose with whole='story' is drawn as always, step by step, with these keys on top (story() below):
  cap        (colour, degrees, scale, where)   a flat cap: where = 'both' is held before the body in the two hands, 'near' in the near hand
  bare       True: the hat of the spec is off (the hair under it stays)
  card       degrees                a small card in the far hand, 'words' = lines written on it, a pencil in the near hand (False: only the card)
The broom is NOT in the picture (callers.gd draws it): the near hand is the upper one, wang = the direction of the stick from there to the
floor (degrees, 90 = down), the far hand closes round it BROOM_GRIP units further down."""
import math

import poses
import wear
from poses import S
from raster import INK, Mat, catmull, hexc, rot
from rig import add, mul
from wear_friends import squiggle, writer
from wear_ring import also
from wear_sea import long_coat
from wear_strands import at, hp, insert, seqs

def mixc(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


PAPER = Mat((255, 250, 232), (206, 190, 196), (255, 255, 250))
PEAK = Mat(hexc('#4a3040'), hexc('#2a1a30'), hexc('#7a5a68'))
BROOM_GRIP = 8.6
WIDE = (-30.0, -58.0, 30.0, 2.0)
FRANKS, DUKES = '#e6cc8e', '#56708f'          # Frank's is a wheat tweed: a green one turned into gray iron under the red lamp of the booth


# ============================================================================= what the poses put into the picture

def _cap(f, col, ang, k, where):
    """A flat cap seen from the side, the peak in front, a button on top."""
    s, m = f.s, Mat(hexc(col))
    c = mul(add(s.fist_n, s.fist_f), 0.5) if where == 'both' else s.fist_n
    a, kk = math.radians(ang), f.R * k
    T = lambda x, y: add(c, rot((x * kk, y * kk), a))
    tt = lambda pts: [T(x, y) for x, y in pts]
    g = f.cv.group()
    g.fill(g.mask(polys=[tt(catmull([(0.52, -0.02), (1.05, -0.06), (1.42, 0.16), (1.36, 0.30), (0.92, 0.26), (0.46, 0.24)], True, 5))]), PEAK, shade=0.3, hi=0.25)
    g.commit()
    g = f.cv.group()
    top = catmull([(-0.92, 0.22), (-1.10, -0.12), (-0.80, -0.48), (-0.12, -0.62), (0.56, -0.50), (1.02, -0.16), (1.12, 0.06), (0.70, 0.18), (0.0, 0.26), (-0.60, 0.30)], True, 6)
    g.fill(g.mask(polys=[tt(top)]), m, shade=0.7, hi=0.45)
    for x in (-0.55, 0.02, 0.56):
        g.line(tt(catmull([(x - 0.10, 0.22), (x - 0.02, -0.16), (-0.06 + 0.35 * x, -0.60)], False, 4)), 0.75, m.shadow, 0.9)
    g.line(tt(catmull([(-0.88, 0.12), (0.0, 0.14), (1.04, 0.0)], False, 4)), 0.9, m.shadow)
    g.dot(*T(-0.10, -0.62), 0.55, m.light)
    g.commit()


def _cap_both(f, col, ang, k, _):
    """The same cap turned a little towards us in two hands: a round crown in eight pieces, a band, a short peak, his far thumb over the edge."""
    s, m = f.s, Mat(hexc(col), mixc(hexc(col), (74, 48, 64), 0.42), mixc(hexc(col), (255, 255, 250), 0.5))
    c = add(mul(add(s.fist_n, s.fist_f), 0.5), (0.4, -0.8))
    a, kk = math.radians(ang), f.R * k
    T = lambda x, y: add(c, rot((x * kk, y * kk), a))
    tt = lambda pts: [T(x, y) for x, y in pts]
    g = f.cv.group()
    g.fill(g.mask(polys=[tt(catmull([(0.30, 0.16), (0.94, 0.06), (1.34, 0.24), (1.28, 0.42), (0.80, 0.46), (0.34, 0.40)], True, 5))]), PEAK, shade=0.3, hi=0.3)
    g.commit()
    g = f.cv.group()
    g.fill(g.mask(polys=[tt(catmull([(-0.90, 0.26), (-1.08, -0.12), (-0.88, -0.58), (-0.14, -0.82), (0.62, -0.66), (1.06, -0.22), (1.06, 0.10), (0.46, 0.28), (-0.30, 0.34)], True, 6))]), m, shade=0.55, hi=0.5)
    for x in (-0.62, -0.08, 0.48):
        g.line(tt(catmull([(x - 0.08, 0.20), (x - 0.04, -0.24), (-0.04 + 0.42 * x, -0.76)], False, 4)), 0.7, m.shadow, 0.95)
    g.line(tt(catmull([(-1.02, -0.22), (0.0, -0.32), (1.00, -0.28)], False, 4)), 0.5, m.shadow, 0.6)
    g.line(tt(catmull([(-0.96, 0.12), (0.02, 0.18), (1.10, 0.0)], False, 4)), 1.0, PEAK.base)
    g.dot(*T(-0.10, -0.81), 0.7, PEAK.base)
    g.commit()
    g = f.cv.group()
    x, y = s.fist_f
    g.fill(g.mask(polys=[catmull([(x - 1.9, y + 2.4), (x - 1.5, y + 0.2), (x - 0.2, y - 0.9), (x + 1.4, y - 0.2), (x + 2.0, y + 2.4), (x, y + 3.2)], True, 5)]), f.L.skin, shade=0.4, hi=0.3)
    g.commit()


def _sheet(f, ang):
    """The frame of the card in the far hand."""
    c, a = add(f.s.fist_f, (1.0, -1.6)), math.radians(ang)
    return lambda x, y: add(c, rot((x, y), a))


def _card(f, ang, words):
    T = _sheet(f, ang)
    g = f.cv.group(line_tx=0.9)
    g.fill(g.mask(polys=[[T(-3.4, -2.7), T(4.2, -2.7), T(4.2, 2.6), T(-3.4, 2.6)]]), PAPER, shade=0.35, hi=0.0)
    g.line([T(-3.0, -1.6), T(3.8, -1.6)], 0.8, (214, 92, 84), 0.95)
    for i in range(words):
        squiggle(g, T(-2.6, -0.4 + 1.4 * i), T(2.6 - 1.2 * (i % 2), -0.4 + 1.4 * i), 0.35, 6)
    g.commit()


def story(f, _):
    p = dict(f.s.pose)
    p.pop('whole')
    f.s.pose = p
    if p.get('bare'):
        f.L.spec = dict(f.L.spec, hat=None)
    st = f.steps()
    if p.get('cap'):
        st = insert(st, 'arm_n', 'cap', lambda: (_cap_both if p['cap'][3] == 'both' else _cap)(f, *p['cap']), before=True)
    if p.get('card') is not None:
        st = insert(st, 'arm_f', 'card', lambda: _card(f, p['card'], p.get('words', 0)))
        if p.get('to') is not None:
            st = insert(st, 'arm_n', 'pencil', lambda: writer(f, _sheet(f, p['card'])(p['to'], -0.4 + 1.4 * max(p.get('words', 1) - 1, 0)), (246, 190, 70), (232, 120, 140), 7.4))
    return st


wear.WEAR['story'] = story


def T(**kw):
    """What is common: a weapon, if the game puts one into the hand, hangs down behind."""
    return S(**dict(dict(whole='story', wang=128.0, weapon_behind=True, bounds=WIDE), **kw))


def once(frames, fps=6, **kw):
    return seqs(frames, fps=fps, loop=False, **kw)


# ============================================================================= everybody who puts a hand on the rail

def feel(A, face='composed', reach=(12.6, -2.6), lean=50.0):
    """On one knee, one flat hand on the iron, the head bent to it as one listens to a chest."""
    def k(b, **kw):
        return T(**dict(dict(hip=(-3.4, -10.2 + 0.15 * b), lean=lean + 0.8 * b, tilt=17.0 + 1.5 * b, fn=(4.6, 0.0), ff=(-10.0, -2.6), toe_f=62.0, lift_f=True, hn_at=('abs',) + reach, hand_n='open',
                             fist_ang_n=5.0, eb_n='back', hf_at=('thigh_n', 0.86, 1.0), hand_f='relax', eb_f='down', look=(1.0, 0.9), expr=face), **kw))
    A['feel'] = seqs([k(0.0, blink=True, expr='listen'), k(1.0, blink=True, expr='listen'), k(0.3, tilt=5.0, look=(1.0, 0.5))], seq=[0, 0, 0, 1, 1, 1, 0, 0, 0, 1, 1, 2, 2, 2, 2, 2], fps=4, drag=0.4)
    up = dict(lean=lean - 7.0, look=(1.0, -0.2))
    A['feel_talk'] = seqs([k(0.0, expr='talk', tilt=-8.0, **up), k(0.6, expr='talk_b', tilt=-11.0, **up)], fps=5, drag=0.4)
    return A


# ============================================================================= Otis Bell, motorman of Line 4

def otis(A):
    def z(b, **kw):                                                     # forty years on his feet: the weight on both heels, a thumb in the cardigan
        return T(**dict(dict(hip=(-0.2, -17.6 - 0.28 * b), lean=2.0 - 0.6 * b, tilt=-1.0 + 0.6 * b, twist=0.2, fn=(1.6, 0.0), ff=(-2.8, 0.0), toe_f=6.0, hn_at=('hip', 0.95, 2.4), hand_n='relax',
                             eb_n='back', hf=(3.4, -17.4), hand_f='relax', expr='easy'), **kw))
    A['stand'] = seqs([z(0.0), z(1.0), z(0.2, blink=True), z(0.6, tilt=-4.0, look=(0.6, -0.4), expr='listen')], seq=[0, 0, 0, 1, 1, 1, 0, 0, 0, 1, 1, 1, 2, 0, 1, 1, 0, 3, 3, 3, 3, 1], fps=4)

    def sit(b, **kw):
        return T(**dict(dict(seat=14.0, hip=(-4.0, 2.8), lean=5.0 - b, tilt=-1.0 + 0.6 * b, fn=(6.2, 0.0), ff=(9.0, 0.0), hn_at=('thigh_n', 0.80, 1.0), hf_at=('thigh_f', 0.90, 0.9), hand_n='relax',
                             hand_f='relax', eb_n='back', eb_f='back', expr='easy'), **kw))
    A['sit'] = seqs([sit(0.0), sit(1.0), sit(0.4, blink=True), sit(0.6, tilt=7.0, look=(1.0, 0.9))], seq=[0, 0, 0, 1, 1, 1, 0, 0, 1, 1, 2, 0, 1, 1, 0, 3, 3, 3, 3, 1], fps=4)
    ges = dict(hn_at=None, hand_n='open', eb_n='down')
    A['sit_talk'] = seqs([sit(0.0, expr='talk', hn=(8.6, -25.0), fist_ang_n=-14.0, **ges), sit(0.8, expr='talk_b', hn=(9.4, -26.8), fist_ang_n=-26.0, tilt=-3.5, **ges)], fps=5)

    def wave(x, y, ang, **kw):
        return T(**dict(dict(hip=(0.0, -17.7), lean=0.0, tilt=-4.0, fn=(1.8, 0.0), ff=(-3.0, 0.0), toe_f=8.0, hn=(x, y), hand_n='open', eb_n='down', fist_ang_n=ang, near_arm_back=True, hf=(2.6, -17.4),
                             hand_f='relax', expr='happy'), **kw))
    A['wave'] = seqs([wave(15.0, -36.0, -112.0), wave(16.4, -34.6, -84.0, tilt=-5.0), wave(17.2, -32.4, -56.0, tilt=-6.0)], seq=[0, 1, 2, 1], fps=7)
    A['look_up'] = seqs([z(0.0, tilt=-19.0, lean=-2.0, look=(0.7, -1.0), expr='listen'), z(1.0, tilt=-21.0, lean=-2.6, look=(0.7, -1.0), expr='listen')], seq=[0, 0, 0, 1, 1, 1], fps=4)

    def dr(b, x=0.0, **kw):                                             # the window begins at his belt: both hands low, the eyes on the track
        return T(**dict(dict(hip=(-0.8, -17.6 - 0.2 * b), lean=6.0 + 0.6 * b, tilt=-3.0, fn=(2.8, 0.0), ff=(-3.4, 0.0), toe_f=6.0, hn=(10.0 + x, -22.6), hf=(12.8, -24.0), hand_n='fist', hand_f='fist',
                             eb_n='down', eb_f='down', fist_ang_n=14.0, fist_ang_f=10.0, look=(1.0, 0.0), expr='composed'), **kw))
    A['drive'] = seqs([dr(0.0), dr(1.0), dr(0.5, 2.0, lean=7.6), dr(0.4, 0.6, tilt=-6.0, expr='smile')], seq=[0, 0, 1, 1, 0, 0, 1, 1, 0, 2, 2, 2, 2, 1, 0, 0, 1, 3, 3, 3, 3, 1], fps=4)

    def lv(x, y, **kw):
        return T(**dict(dict(hn=(x, y), hf=(x + 0.8, y - 2.8), hand_n='fist', hand_f='fist', eb_n='down', eb_f='down', far_arm_front=False, fn=(4.6, 0.0), ff=(-4.8, 0.0), toe_f=10.0, expr='effort',
                             look=(1.0, 0.0)), **kw))
    A['lever'] = once([lv(15.2, -30.6, hip=(1.0, -17.4), lean=8.0, tilt=-9.0, expr='composed', fist_ang_n=-20.0, fist_ang_f=-20.0), lv(15.0, -27.0, hip=(-0.6, -16.4), lean=8.0, tilt=-2.0),
                       lv(13.4, -21.6, hip=(-2.2, -14.6), lean=17.0, tilt=2.0, fist_ang_n=20.0, fist_ang_f=20.0), lv(12.2, -17.4, hip=(-2.6, -13.6), lean=26.0, tilt=0.0, fist_ang_n=34.0, fist_ang_f=34.0, look=(1.0, 0.3))], fps=5)
    return feel(A, 'composed', (12.4, -2.4), 50.0)


def nico(A):
    """The rail, and a hand that has been told to hold still: she works on it (tend), he sits and is brave about it."""
    def h(b, **kw):
        return T(**dict(dict(seat=11.0, hip=(-3.6, 0.0), lean=4.0 - b, tilt=2.0 + 0.8 * b, fn=(4.0, 0.0), ff=(7.0, 0.0), hn_at=('abs', 12.4, -16.2), hand_n='open', fist_ang_n=8.0, eb_n='down',
                             hf_at=('thigh_f', 0.80, 0.6), hand_f='relax', eb_f='back', look=(1.0, 0.5), expr='composed'), **kw))
    A['hold_still'] = seqs([h(0.0), h(1.0), h(0.4, tilt=-3.0, look=(0.9, -0.4), expr='shy')], seq=[0, 0, 0, 1, 1, 1, 0, 0, 0, 1, 1, 2, 2, 2, 2, 1], fps=4, drag=0.4)
    A['hold_still_talk'] = seqs([h(0.0, tilt=-1.0, look=(1.0, 0.1), expr='talk'), h(0.8, tilt=-3.0, look=(1.0, 0.1), expr='talk_b')], fps=5, drag=0.4)
    return feel(A, 'composed', (13.6, -2.4), 52.0)


# ============================================================================= Tess: somebody's hand, a card, a broom

def tess(A):
    def tend(x, y, b=0.0, **kw):                                        # on both knees; the hand she works on lies 12.6 before her, 15 up
        return T(**dict(dict(hip=(-1.8, -10.6 - 0.2 * b), lean=13.0 - b, tilt=9.0, fn=(-10.0, -2.2), ff=(-8.0, -2.2), toe_n=66.0, toe_f=66.0, lift_n=True, lift_f=True, hn_at=('abs', x, y), hf_at=('abs', 13.4, -13.4),
                             hand_n='fist', hand_f='open', fist_ang_n=-6.0, fist_ang_f=-8.0, eb_n='down', eb_f='down', look=(1.0, 0.7), expr='busy'), **kw))
    A['tend'] = seqs([tend(12.4, -18.0), tend(14.6, -16.0, 0.4), tend(11.6, -14.2, 0.8, fist_ang_n=8.0), tend(10.6, -17.0, 0.4, tilt=6.0, expr='wry')], seq=[0, 1, 2, 0, 1, 2, 2, 3, 3, 3, 0, 1, 2, 2], fps=5)
    A['tend_talk'] = seqs([tend(12.0, -16.6, 0.0, lean=9.0, tilt=-7.0, look=(1.0, -0.5), expr='talk'), tend(12.0, -16.4, 0.8, lean=8.4, tilt=-10.0, look=(1.0, -0.5), expr='talk_b')], fps=5)

    def wr(words, to, **kw):
        return T(**dict(dict(hip=(-0.4, -17.8), lean=5.0, tilt=10.0, twist=0.1, fn=(-0.4, 0.0), ff=(3.4, 0.0), toe_f=-10.0, hf=(7.4, -23.0), hand_f='fist', eb_f='down', fist_ang_f=-24.0, hn=(10.4 + to, -27.0 + 1.3 * words),
                             hand_n='fist', eb_n='down', fist_ang_n=-34.0, card=-8.0, words=words, to=to, look=(1.0, 0.9), expr='busy'), **kw))
    A['write'] = seqs([wr(1, -1.4), wr(1, 1.4, tilt=11.0), wr(2, -1.4), wr(2, 1.2, tilt=11.0, expr='wry')], seq=[0, 1, 0, 1, 1, 2, 3, 2, 3, 3, 3], fps=6)
    up = dict(tilt=-3.0, lean=2.0, look=(1.0, -0.2))
    A['write_talk'] = seqs([wr(2, 1.2, **dict(up, expr='talk')), wr(2, 1.2, **dict(up, expr='talk_b', tilt=-5.0))], fps=5)

    def br(fn, ff, foot, hx=5.4, hy=-26.6, **kw):
        """foot = where the broom stands on the floor. Both fists on one line, the upper one is the near one."""
        d = (foot - hx, -1.0 - hy)
        ln = math.hypot(*d)
        d = (d[0] / ln, d[1] / ln)
        a = math.degrees(math.atan2(d[1], d[0]))
        return T(**dict(dict(hip=(-0.6, -17.0), lean=10.0, tilt=3.0, fn=fn, ff=ff, hn_at=('abs', hx, hy), hf_at=('abs', hx + d[0] * BROOM_GRIP, hy + d[1] * BROOM_GRIP), hand_n='fist', hand_f='fist', eb_n='back', eb_f='down',
                             fist_ang_n=a - 78.0, fist_ang_f=a - 74.0, far_arm_front=True, wang=round(a, 1), weapon_behind=False, look=(1.0, 0.7), expr='busy'), **kw))
    A['broom'] = dict(frames=[
        br((4.6, 0.0), (-5.6, -1.6), 12.0, toe_f=30.0, lift_f=True, lean=7.0),
        br((-1.4, 0.0), (1.0, -1.8), 17.5, toe_f=0.0, lift_f=True, lean=10.0, hip=(-0.4, -17.4)),
        br((-5.6, -1.6), (4.6, 0.0), 22.5, 6.6, toe_n=30.0, lift_n=True, lean=13.0),
        br((1.0, -1.8), (-1.4, 0.0), 17.0, toe_n=0.0, lift_n=True, lean=10.0, hip=(-0.4, -17.4))],
        fps=6, loop=True, stride=24.0, vel=[(0.6, 0), (0.6, 0.3), (0.6, 0), (0.6, 0.3)], drag=0.6)
    rest = dict(lean=2.0, tilt=-3.0, look=(1.0, -0.1), toe_f=-8.0, hip=(-0.5, -17.8))
    A['broom_talk'] = seqs([br((-0.4, 0.0), (3.4, 0.0), 13.0, **dict(rest, expr='talk')), br((-0.4, 0.0), (3.4, 0.0), 13.0, **dict(rest, expr='talk_b', tilt=-5.0))], fps=5)
    A['broom_up'] = seqs([br((-0.4, 0.0), (3.4, 0.0), 13.0, **dict(rest, tilt=-15.0, lean=-1.0, look=(0.9, -0.9), expr='listen'))], fps=4)
    return A


# ============================================================================= Frank, bareheaded

def frank(A):
    base = dict(A['stand']['frames'][0])

    def z(**kw):
        return T(**dict({k: base[k] for k in ('hip', 'lean', 'twist', 'tilt', 'fn', 'ff', 'toe_f', 'expr')}, **kw))
    q = dict(hn=(6.0, -20.2), hf=(13.8, -19.8), hand_n='fist', hand_f='fist', eb_n='back', eb_f='down', fist_ang_n=4.0, fist_ang_f=8.0, far_arm_front=True, cap=(FRANKS, -3.0, 0.92, 'both'), lean=2.0)
    kit = [T(**dict(dict(p), snare=False)) for p in A['drum']['frames']]        # at the painted drums of the bandstand: his brushes, no drum of his own
    A['brushes'] = seqs([kit[0], kit[3]], seq=[0, 0, 0, 0, 0, 0, 0, 1], fps=5)
    A['brush_beat'] = once([kit[2], kit[1], kit[0]], fps=8)
    A['cap_hold'] = seqs([z(tilt=6.0, look=(1.0, 0.7), **q), z(tilt=7.5, look=(1.0, 0.7), **dict(q, hn=(6.0, -19.8), hf=(14.0, -19.2), cap=(FRANKS, 4.0, 0.92, 'both'))), z(tilt=-2.0, look=(1.0, -0.1), **q)],
                         seq=[0, 0, 0, 1, 1, 0, 0, 0, 1, 1, 1, 0, 2, 2, 2, 2], fps=4)
    A['cap_hold_talk'] = seqs([z(tilt=0.0, **dict(q, expr='talk')), z(tilt=-2.5, **dict(q, expr='talk_b', cap=(FRANKS, -7.0, 0.92, 'both')))], fps=5)
    A['look_up'] = seqs([z(tilt=-12.0, look=(1.0, -0.8), hn=(3.0, -17.0), hand_n='relax', hf_at=('hip', 0.8, 0.4), hand_f='pocket'), z(tilt=-6.0, look=(1.0, -0.3), hn=(3.0, -17.0), hand_n='relax', hf_at=('hip', 0.8, 0.4), hand_f='pocket')],
                        seq=[0, 0, 0, 0, 0, 1, 1, 1, 1], fps=4)
    s = A['sit']['frames'][0]
    d = dict(hn_at=('thigh_n', 0.72, 1.2), hf_at=('thigh_f', 0.84, 1.0), hand_n='relax', hand_f='relax', eb_n='back', eb_f='back', fn=(5.0, 0.0), ff=(8.0, 0.0), look=(1.0, 0.8), expr='composed')
    A['sit_down'] = once([T(hip=(-1.8, -16.6), lean=20.0, tilt=5.0, **d), T(hip=(-3.6, -15.2), lean=27.0, tilt=3.0, **d), T(seat=14.0, **{k: v for k, v in s.items() if k in ('hip', 'lean', 'tilt', 'twist', 'fn', 'ff', 'hn_at',
                                                                                                                                                     'hf_at', 'hand_n', 'hand_f', 'eb_n', 'eb_f', 'expr', 'look')})], fps=5)
    return A


# ============================================================================= Officer Price

def price(A):
    def z(b, **kw):                                                     # off duty she still stands like a door
        return T(**dict(dict(hip=(0.0, -17.8 - 0.3 * b), lean=0.4 - 0.6 * b, tilt=-1.0 + 0.5 * b, twist=0.15, fn=(1.4, 0.0), ff=(-3.2, 0.0), toe_f=8.0, hn_at=('hip', 0.70, 2.0), hand_n='fist', eb_n='back',
                             hf_at=('hip', 1.05, 2.2), hand_f='fist', eb_f='fwd', expr='composed'), **kw))
    A['stand'] = seqs([z(0.0), z(1.0), z(0.2, blink=True), z(0.5, tilt=4.0, look=(0.3, 0.2), expr='wry')], seq=[0, 0, 0, 1, 1, 1, 0, 0, 0, 1, 1, 1, 2, 0, 1, 1, 0, 3, 3, 3, 3, 1], fps=4)

    def sit(b, **kw):
        return T(**dict(dict(seat=14.0, hip=(-4.0, 2.8), lean=2.0 - b, tilt=-1.0 + 0.6 * b, fn=(6.0, 0.0), ff=(8.8, 0.0), hn_at=('thigh_n', 0.74, 0.9), hf_at=('thigh_f', 0.86, 0.9), hand_n='relax', hand_f='relax',
                             eb_n='back', eb_f='back', expr='composed'), **kw))
    A['sit'] = seqs([sit(0.0), sit(1.0), sit(0.4, blink=True), sit(0.6, tilt=5.0, look=(1.0, 0.8), expr='wry')], seq=[0, 0, 0, 1, 1, 1, 0, 0, 1, 1, 2, 0, 1, 1, 0, 3, 3, 3, 3, 1], fps=4)
    ges = dict(hn_at=None, hand_n='open', eb_n='down')
    A['sit_talk'] = seqs([sit(0.0, expr='talk', hn=(8.6, -24.8), fist_ang_n=-14.0, **ges), sit(0.8, expr='talk_b', hn=(9.6, -26.6), fist_ang_n=-26.0, tilt=-3.5, **ges)], fps=5)

    def wave(x, y, ang, **kw):
        return T(**dict(dict(hip=(0.0, -17.9), lean=0.0, tilt=-3.0, fn=(1.6, 0.0), ff=(-3.4, 0.0), toe_f=8.0, hn=(x, y), hand_n='open', eb_n='down', fist_ang_n=ang, near_arm_back=True, hf_at=('hip', 1.05, 2.2), hand_f='fist',
                             eb_f='fwd', expr='smile'), **kw))
    A['wave'] = seqs([wave(15.6, -36.6, -112.0), wave(17.0, -34.8, -84.0, tilt=-4.0), wave(17.8, -32.4, -56.0, tilt=-5.0)], seq=[0, 1, 2, 1], fps=7)
    return A


# ============================================================================= Duke, who says nothing

def duke(A):
    q = dict(hip=(0.0, -17.7), lean=1.0, fn=(2.4, 0.0), ff=(-3.2, 0.0), hn=(7.4, -26.8), hand_n='fist', eb_n='down', fist_ang_n=-30.0, hf=(2.0, -17.0), hand_f='relax', cap=(DUKES, 14.0, 0.92, 'near'))
    A['cap_off'] = seqs([T(tilt=8.0, look=(1.0, 0.8), expr='composed', **q), T(tilt=9.5, look=(1.0, 0.8), expr='composed', **dict(q, hip=(0.0, -18.0)))], seq=[0, 0, 0, 1, 1, 1], fps=4)
    return A


# ============================================================================= Dot, on the evening she goes out

PLUM, FUR, BRASS = Mat(hexc('#8a4a6e'), hexc('#542a54'), hexc('#c27a96')), Mat(hexc('#f0dcc0'), hexc('#b89a98'), hexc('#fffaf0')), Mat(hexc('#e8b84a'), hexc('#a8703a'), hexc('#fff0b0'))


def good_coat(f, J_, jm):
    """The good coat, plum wool, a round collar of something that was never an animal; under it the pink hem she forgot about."""
    s, b = f.s, f.b
    seated = s.pose['seat'] is not None
    g, m, hem, low = long_coat(f, PLUM, 2.6 if seated else 3.4, 1.9, folds=3, reach=0.86)
    x = b['chest'] * 0.42
    edge = [at(f, 1.8, b['chest'] * 0.7), at(f, 5.0, x), hp(f, 2.8, x), low]
    g.line(edge, 1.0, PLUM.ink)
    g.line([add(q, mul(s.fwd, -1.0)) for q in edge[1:]], 0.7, PLUM.shadow)
    for i in range(3):
        q = at(f, 5.4 + 2.9 * i, x - 2.0)
        g.dot(q[0], q[1], 0.95, PLUM.ink)
        g.dot(q[0], q[1], 0.66, BRASS.base)
        g.dot(q[0] - 0.16, q[1] - 0.18, 0.3, BRASS.light)
    if not seated:
        p = hp(f, 0.8, -b['waist'] * 0.3)
        g.line([add(p, mul(s.fwd, -1.9)), add(p, add(mul(s.fwd, 1.7), mul(s.up, -0.5)))], 1.4, PLUM.shadow)
    g.commit()
    q = lambda v, u: add(add(s.neck_base, mul(s.fwd, v * b['w'])), mul(s.up, u))
    g = f.cv.group()
    g.fill(g.mask(circles=[(*q(v, u), r) for v, u, r in ((-3.0, -0.2, 1.7), (-1.2, -0.9, 1.8), (0.8, -1.4, 1.8), (2.6, -2.0, 1.7), (3.6, -3.4, 1.4))]), FUR, shade=0.7, hi=0.4)
    for v, u in ((-2.2, -0.8), (-0.2, -1.4), (1.8, -2.0)):
        g.line([q(v, u + 0.5), q(v + 0.4, u - 0.5)], 0.7, FUR.shadow, 0.9)
    g.commit()


wear.COATS['y_good'] = good_coat


def dot_coat(A):
    """Only what one does on an evening out: nobody hits a lady in her good coat."""
    A = wear.ANIMS['dot'](A) or A
    return {n: A[n] for n in ('idle', 'walk', 'talk', 'hurt_high', 'stand', 'sit', 'sit_talk', 'wave', 'look_up', 'offer') if n in A}


wear.ANIMS['dot_coat'] = dot_coat

def birdie(A):
    """He sits on her two forearms like a child that has been lost at a fair. She is not even out of breath."""
    base = dict(A['stand']['frames'][0])

    def z(**kw):
        return T(**dict({k: base[k] for k in ('hip', 'lean', 'twist', 'tilt', 'fn', 'ff', 'toe_f', 'expr') if k in base}, **kw))
    q = dict(hn=(12.6, -19.4), hf=(15.0, -20.4), hand_n='fist', hand_f='fist', eb_n='down', eb_f='down', fist_ang_n=8.0, fist_ang_f=8.0, lean=-4.0)
    A['cradle'] = seqs([z(tilt=-9.0, look=(1.0, -0.5), **dict(q, expr='smile')), z(tilt=-7.0, look=(1.0, -0.4), **dict(q, expr='smile', hn=(12.6, -19.0), hf=(15.0, -20.0)))], fps=2)
    A['cradle_talk'] = seqs([z(tilt=-9.0, look=(1.0, -0.5), **dict(q, expr='talk')), z(tilt=-11.0, look=(1.0, -0.5), **dict(q, expr='talk_b'))], fps=5)
    return A


for _who, _fn in dict(birdie=birdie, otis=otis, nico=nico, tess=tess, frank=frank, price=price, duke=duke).items():
    also(_who, _fn)
wear.ORDER += ['feel', 'feel_talk', 'hold_still', 'hold_still_talk', 'drive', 'lever', 'tend', 'tend_talk', 'write', 'write_talk', 'broom', 'broom_talk', 'broom_up', 'sit_down', 'cap_hold', 'cap_hold_talk', 'cap_off', 'cradle', 'cradle_talk', 'brushes', 'brush_beat']
