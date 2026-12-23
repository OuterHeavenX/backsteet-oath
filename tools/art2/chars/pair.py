"""Two people in one picture: dance, hug, kiss, shoulder, forehead.

Two separate sprites cannot hold each other: the order of the limbs changes from arm to arm (her arm lies over his, his
hand lies on her back, her far hand comes round behind his neck). So a couple in an embrace is one drawing, made from the
same bodies, clothes, faces and pose language as everybody else, and packed like any other character:

    python3 tools/art2/chars/gen_chars2.py --pair nico,tess      ->  game/assets/sprites/chars/pair_nico_tess.png/.json

The first id stands on the left and looks right, the second one faces them (except on the bench, where both look right).
Any two ids will do, so a new outfit needs no new poses: --pair nico_suit,tess_dress. The ground point is the middle
between the two. How a scene shows it: README.md, Room.pair_start().
"""
import math

import numpy as np

from raster import Canvas
from rig import P, solve, anchor
from poses import RELAX, SEAT

ORDER = ['dance', 'hug', 'kiss', 'shoulder', 'forehead', 'dance_twirl', 'dance_dip']
# what only happens at the top of the wheel, and only in these clothes
WHEEL = ['hands', 'hands_his', 'hands_hers', 'hands_look', 'hands_down', 'hands_laugh', 'hands_still', 'hands_both', 'hands_cloth']
WHEEL_PAIRS = [('nico', 'tess_fair')]
FAMILY = [('eli', 'mara')]                             # old friends: one hug, and a hard one
GUESTS = [('townb', 'townd'), ('townc', 'towna')]      # who only dances at the edge of the floor


# ----------------------------------------------------------------------------- one canvas, two people

class PairCanvas(Canvas):
    """The shared canvas. It remembers who drew each pixel, for the rim light on each back."""

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.mirrored = np.zeros((self.H, self.W), bool)


class View(Canvas):
    """One person's window on the shared canvas: their own ground point lies at world x, and somebody who faces left draws
    through a mirror, light and shadow included, exactly as the game mirrors a sprite."""

    def __init__(self, cv, x, flip):
        self.base, self.flip = cv, flip
        self.y0, self.den, self.ppu, self.W, self.H, self.tx = cv.y0, cv.den, cv.ppu, cv.W, cv.H, cv.tx
        self.line_scale = cv.line_scale
        self.x0 = (x - cv.x0 - cv.W / cv.ppu) if flip else (cv.x0 - x)

    def _get(self, arr):
        return arr[:, ::-1] if self.flip else arr

    @property
    def col(self):
        return self._get(self.base.col)

    @col.setter
    def col(self, v):
        self.base.col = self._get(v)

    @property
    def a(self):
        return self._get(self.base.a)

    @a.setter
    def a(self, v):
        self.base.a = self._get(v)

    def own(self, ga):
        self.base.mirrored[self._get(ga) > 0.5] = self.flip


# ----------------------------------------------------------------------------- poses

def Q(x, flip=False, **kw):
    """Half of a pair pose: a pose of the usual kind (poses.py) plus
      x         where this person's ground point is (u from the middle of the picture; + = right)
      flip      looks to the left
      hn_on, hf_on   near / far hand lies on the partner: an anchor (rig.anchor) of the partner's body"""
    d = dict(RELAX, act=True, expr='tender', x=x, flip=flip)
    d.update(kw)
    return d


OWN_KEYS = ('x', 'flip', 'hn_on', 'hf_on')


def solve_pair(poses, bodies):
    """Solve both; hands that lie on the partner are aimed once the partner's body is known."""
    plain = [P(**{k: v for k, v in q.items() if k not in OWN_KEYS}) for q in poses]
    first = [solve(p, b) for p, b in zip(plain, bodies)]
    out = []
    for i, (q, p) in enumerate(zip(poses, plain)):
        o, oq = first[1 - i], poses[1 - i]
        touch = {}
        for h in ('hn', 'hf'):
            if q.get(h + '_on'):
                tx, ty = anchor(o, o.b, q[h + '_on'])
                wx = oq['x'] - tx if oq['flip'] else oq['x'] + tx
                touch[h + '_at'] = ('abs', q['x'] - wx if q['flip'] else wx - q['x'], ty)
        out.append(solve(dict(p, **touch), bodies[i]) if touch else first[i])
    return out


def weave(order, steps):
    """Drawing order of a couple, back to front, as a list of words:
      a.arm_n    this step of a (the names are those of draw.Frame.steps)
      b:extras   everything of b up to and including 'extras'
      b          everything of b that is still to do
    A step that has a word of its own is left out of the other two."""
    tokens = order.split()
    todo = {who: list(steps[who]) for who in steps}
    for t in tokens:
        who, _, step = t.partition('.')
        who, _, upto = who.partition(':')
        rest = []
        done = False
        for name, fn in todo[who]:
            mine = name == step if step else (not done and who + '.' + name not in tokens)
            if mine:
                yield fn
                done = bool(upto) and name == upto
            else:
                rest.append((name, fn))
        todo[who] = rest


def render(frame, looks, bodies, secs, bounds, den, make_frame):
    """Draw one pair frame dict(a=Q, b=Q, order=...) and return the finished canvas."""
    qs = (frame['a'], frame['b'])
    solved = solve_pair(qs, bodies)
    x0, y0, x1, y1 = 1e9, 1e9, -1e9, -1e9
    for q, s, b in zip(qs, solved, bodies):
        bx0, by0, bx1, by1 = bounds(s, b)
        bx0, bx1 = (q['x'] - bx1, q['x'] - bx0) if q['flip'] else (q['x'] + bx0, q['x'] + bx1)
        x0, y0, x1, y1 = min(x0, bx0), min(y0, by0), max(x1, bx1), max(y1, by1)
    x0, x1 = math.floor(x0 * 2) / 2.0, math.ceil(x1 * 2) / 2.0
    cv = PairCanvas(x0, y0, x1, y1, den=den)
    steps = {}
    for who, q, s, look, sec in zip('ab', qs, solved, looks, secs):
        steps[who] = make_frame(View(cv, q['x'], q['flip']), look, s, sec).steps()
    for fn in weave(frame['order'], steps):
        fn()
    cv.finish(mirrored=cv.mirrored)
    return cv, solved


# two arm in arm, who only stand and walk (rows of their own), and what they wear under a sheet that has the plain names
ARM = {('nico', 'georgina'): ('nico', 'georgina_coat')}
BOW = [('nico', 'tess')]                               # hand in hand before an audience


def rows(who):
    """The rows of the sheet of a couple, in their order."""
    if who in ARM:
        return ['stand', 'walk']
    if who in GUESTS:
        return ['dance']
    if who in FAMILY:
        return ['squeeze']
    return ORDER + (WHEEL if who in WHEEL_PAIRS else []) + (['bow'] if who in BOW else [])


FEET = dict(a=(-6.6, -11.2), b=(6.9, 11.1))     # near and far foot of each of them, the same whether they dance, kiss or stand
                                                # forehead to forehead: a couple that goes from one to the other stays put


def feet(who, x):
    """fn / ff for somebody whose ground point is at x while the feet stay where FEET has them."""
    return dict(fn=(abs(x) - abs(FEET[who][0]), 0.0), ff=(abs(x) - abs(FEET[who][1]), 0.0))


# far arms round the back first, then the two bodies, then the near arms: his hand on her, hers over his arm
HOLD = 'b.arm_f a.arm_f a b a.arm_n b.arm_n'
# her head lies on his shoulder (over his near arm), his cheek on her hair, her near arm round his back on top
EMBRACE = 'b.arm_f a.arm_f a b:extras a.arm_n b a.head a.tails_f b.arm_n'


def anims():
    """All pair animations: the usual fields (poses.py) and
      then       (animation, times): what they go on doing by themselves afterwards, each of its steps shown so many times
      spots      where a and b are at the start (u from the middle): the game mirrors the picture so that both keep their
                 sides, and two actors who stand like that are replaced without a jump
    A foot moves only by a step; whoever has the weight on it keeps it where it is."""
    A = {}

    # ---- dance: her hands on his shoulders, his on her waist, rocking from foot to foot and turning a little
    def dance(i, n=8):
        t = 2 * math.pi * i / n
        w, c = math.sin(t), math.cos(t)                 # weight: +1 = on the right foot of the picture
        up = lambda v: 17.0 * max(0.0, v)               # heel of the foot without weight
        a = Q(-8.2, hip=(1.3 * w, -17.9 - 0.3 * abs(c)), lean=0.5 + 3.2 * w, tilt=3.0 - 2.2 * w, twist=-0.45 + 0.35 * c,
              head=(-0.7, 0.0), toe_f=up(w), toe_n=up(-w) * 0.7, **feet('a', 8.2),
              hn_on=('chest', 9.6, 0.9), hand_n='open', fist_ang_n=16.0, eb_n='down',
              hf_on=('chest', 9.0, -1.0), hand_f='relax', eb_f='down', look=(1.0, 0.25), blink=i == 5)
        b = Q(8.2, True, hip=(-1.3 * w, -17.5 - 0.3 * abs(c)), lean=0.5 - 3.2 * w, tilt=-1.0 + 2.6 * w, twist=-0.45 - 0.35 * c,
              head=(-0.7, 0.0), toe_n=up(w) * 0.7, toe_f=up(-w), **feet('b', 8.2),
              hn_on=('chest', 1.6, 0.4), hand_n='relax', fist_ang_n=-10.0, eb_n='down',
              hf_on=('chest', 0.2, -0.5), hand_f='relax', eb_f='down', expr='bliss')
        return dict(a=a, b=b, order=HOLD)
    A['dance'] = dict(frames=[dance(i) for i in range(8)], fps=5, loop=True, drag=0.8)

    # ---- hug: she comes in under his chin, he folds round her; then they stay like that and breathe
    def hug(xa, xb, k=0.0, a=None, b=None, order=EMBRACE):
        qa = Q(xa, hip=(0.0, -18.2 - 0.25 * k), lean=1.0 - 0.7 * k, tilt=9.0 + 0.6 * k, twist=-0.5, fn=(1.4, 0.0), ff=(-3.6, 0.0),
               toe_f=8.0, hn_on=('chest', 6.6, -1.4), hand_n='open', fist_ang_n=14.0, eb_n='down',
               hf_on=('chest', 9.0, -3.0), hand_f='relax', eb_f='down', expr='bliss')
        qb = Q(xb, True, hip=(0.4, -16.0 - 0.25 * k), lean=13.0 - 0.7 * k, tilt=8.0 + 0.5 * k, twist=-0.5, fn=(-2.6, 0.0), ff=(-7.0, 0.0),
               toe_f=22.0, hn_on=('chest', 9.6, -1.6), hand_n='open', fist_ang_n=6.0, eb_n='down',
               hf_on=('chest', 6.0, -3.0), hand_f='relax', eb_f='down', expr='bliss')
        qa.update(a or {})
        qb.update(b or {})
        return dict(a=qa, b=qb, order=order)
    # his arms are open, hers go in under them at the height of his ribs: no hand crosses a face or another hand
    open_a = dict(lean=1.0, tilt=4.0, expr='smile', look=(1.0, 0.3), hn_on=None, hn=(8.4, -19.0), fist_ang_n=8.0, hf_on=None,
                  hf=(9.0, -28.6), hand_f='open', fist_ang_f=-24.0)
    open_b = dict(hip=(0.6, -16.8), lean=9.0, tilt=0.0, expr='tender', hn_on=None, hn=(8.6, -23.4), hf_on=None, hf=(7.6, -25.6),
                  fist_ang_n=4.0, hand_f='open', fist_ang_f=4.0, toe_f=24.0)
    # both take one step: the near foot first, then the far one follows
    step_a = dict(tilt=5.0, fn=(2.2, 0.0), ff=(-5.0, 0.0), toe_f=26.0)
    step_b = dict(lean=10.0, tilt=3.0, fn=(0.0, 0.0), ff=(-8.4, 0.0), toe_f=36.0)
    A['hug'] = dict(frames=[hug(-11.4, 11.4, a=open_a, b=open_b, order=HOLD), hug(-10.0, 10.0, a=step_a, b=step_b),
                            hug(-9.2, 7.4, 0.0, b=dict(toe_f=24.0, toe_n=8.0)), hug(-9.2, 7.4, 1.0),
                            hug(-9.2, 7.4, 0.3, a=dict(tilt=11.0), b=dict(tilt=10.0))],
                    seq=[0, 0, 1, 2, 2, 3, 3, 3, 4, 4, 4], loop_from=5, fps=4, loop=True, drag=0.5)

    # ---- squeeze: the hug of an old friend who has been worried sick. Her chin is over his shoulder, his eyes pop
    def squeeze(k, ea, eb='bliss', **a):
        return hug(-9.2, 5.6, k, a=dict(dict(expr=ea, tilt=-4.0, lean=-3.0, look=(1.0, -0.3)), **a), b=dict(expr=eb, tilt=2.0, toe_f=30.0))
    A['squeeze'] = dict(A['hug'], frames=[hug(-11.4, 11.4, a=dict(open_a, expr='surprised'), b=dict(open_b, expr='effort'), order=HOLD),
                                          hug(-10.0, 9.0, a=dict(step_a, expr='surprised', tilt=0.0), b=dict(step_b, expr='effort')),
                                          squeeze(0.0, 'surprised'), squeeze(1.0, 'effort'), squeeze(0.4, 'bliss', tilt=2.0)],
                        seq=[0, 1, 2, 2, 3, 3, 3, 2, 3, 3, 3, 4, 4, 4, 4, 3, 3], loop_from=11, fps=5)

    # ---- kiss: they look, lean in, close their eyes, and stay
    def kiss(d, ta, tb, k=0.0, ea='tender', eb='tender', a=None, b=None):
        qa = Q(-d, hip=(0.0, -18.3 + 0.15 * k), lean=2.0, tilt=ta, twist=-0.5, toe_f=10.0, **feet('a', d),
               hn_on=('chest', 9.4, 0.0), hand_n='open', fist_ang_n=14.0, eb_n='down', hf_on=('chest', 9.0, -1.0),
               hand_f='relax', eb_f='down', look=(1.0, 0.35), expr=ea)
        qb = Q(d, True, hip=(0.2, -17.2 - 0.35 * k), lean=1.0, tilt=tb, twist=-0.5, **feet('b', d),
               toe_f=10.0 + 9.0 * k, toe_n=8.0 * k, hn_on=('chest', 3.4, 1.8), hand_n='relax', fist_ang_n=-20.0, eb_n='down',
               hf_on=('chest', 1.0, 0.0), hand_f='relax', eb_f='down', look=(1.0, -0.25), expr=eb)
        qa.update(a or {})
        qb.update(b or {})
        return dict(a=qa, b=qb, order=HOLD)
    # the mouths meet only when he looks down and she looks up: her head is a little lower than his
    low = dict(hip=(0.2, -16.7))
    A['kiss'] = dict(frames=[
                      kiss(9.6, 3.0, -3.0), kiss(8.8, 6.0, -7.0, 0.2), kiss(8.3, 10.0, -11.0, 0.5, 'bliss', 'bliss'),
                      kiss(8.0, 13.0, -15.0, 0.8, 'kiss', 'kiss', b=low), kiss(7.8, 14.0, -16.0, 1.0, 'kiss', 'kiss', b=low),
                      kiss(7.8, 15.0, -15.0, 0.7, 'kiss', 'kiss', b=low)],
                     seq=[0, 0, 0, 1, 1, 2, 2, 3, 4, 4, 4, 5, 5, 5], loop_from=8, fps=5, loop=True, drag=0.5)

    # ---- shoulder: side by side on a bench (seat 11 u), both looking the same way, her head on his shoulder
    def shoulder(k, a=None, b=None):
        qa = Q(6.8, seat=SEAT, hip=(-3.6, 0.0), lean=-1.0 - 0.9 * k, tilt=-1.0, head=(0.0, -0.25 * k), fn=(4.6, 0.0), ff=(7.4, 0.0),
               hn_at=('thigh_n', 0.7, 0.6), hf_at=('thigh_f', 0.9, 0.6), look=(1.0, -0.2))
        qb = Q(-6.8, seat=SEAT, hip=(-3.6, 0.0), lean=15.0 - 0.7 * k, tilt=9.0, fn=(5.2, 0.0), ff=(3.0, 0.0), toe_n=-6.0,
               hn_on=('thigh_n', 0.45, 1.2), hand_n='relax', eb_n='down', hf_at=('abs', 9.0, -20.0), look=(1.0, 0.1))
        qa.update(a or {})
        qb.update(b or {})
        return dict(a=qa, b=qb, order='b.arm_f a b')     # her far arm is behind his back
    A['shoulder'] = dict(frames=[shoulder(0.0), shoulder(1.0), shoulder(0.5, b=dict(expr='bliss')),
                                 shoulder(0.4, a=dict(tilt=5.0, look=(0.2, 0.8)), b=dict(expr='bliss'))],
                         seq=[0, 0, 0, 1, 1, 1, 0, 0, 2, 2, 2, 3, 3, 3, 3, 3, 2, 2, 0, 1, 1, 1], fps=4, loop=True, drag=0.4)

    # ---- forehead: foreheads together, eyes closed, near hands joined between them
    def forehead(k, a=None, b=None):
        qa = Q(-8.8, hip=(0.0, -18.0 - 0.2 * k), lean=2.0 - 0.5 * k, tilt=11.0, twist=-0.2, toe_f=8.0, **feet('a', 8.8),
               hn_at=('abs', 9.2, -19.0), hand_n='relax', fist_ang_n=10.0, eb_n='down', hf_at=('abs', 9.6, -21.4), hand_f='relax',
               fist_ang_f=6.0, eb_f='down', expr='bliss')
        qb = Q(8.8, True, hip=(0.0, -17.6 - 0.2 * k), lean=2.0 - 0.5 * k, tilt=9.0, twist=-0.2, toe_f=10.0, **feet('b', 8.8),
               hn_at=('abs', 8.6, -19.6), hand_n='relax', fist_ang_n=4.0, eb_n='down', hf_at=('abs', 8.4, -21.8), hand_f='relax',
               fist_ang_f=2.0, eb_f='down', expr='bliss')
        qa.update(a or {})
        qb.update(b or {})
        return dict(a=qa, b=qb, order=HOLD)
    A['forehead'] = dict(frames=[forehead(0.0), forehead(1.0), forehead(0.6, a=dict(tilt=9.0), b=dict(tilt=11.5))],
                         seq=[0, 0, 0, 1, 1, 1, 0, 0, 0, 1, 1, 2, 2, 2, 2], fps=4, loop=True, drag=0.4)

    # ---- dance_twirl: he lifts his far hand, she turns under it (left, from behind, right, left again), and they dance on
    J0, J1 = (1.8, -41.6), (2.4, -42.4)                         # where the two hands meet while she turns

    def lead(k, j=None, **kw):
        q = Q(-8.6, hip=(0.5 * k, -18.0 - 0.2 * k), lean=1.0 + 1.6 * k, tilt=-3.0 * k, twist=0.15 * k, **feet('a', 8.6), toe_f=12.0 * k, hand_n='relax', hand_f='relax',
              hn=(2.4, -18.4), eb_n='back', eb_f='down', look=(1.0, 0.0), expr='smile')
        if j:
            q.update(hf_at=('abs', j[0] + 8.6, j[1]), hand_f='fist', fist_ang_f=-70.0)
        q.update(kw)
        return q

    def turned(x, j, flip, **kw):
        q = Q(x, flip, hip=(0.0, -18.2), lean=0.0, tilt=0.0, fn=(1.6, 0.0), ff=(-1.8, 0.0), toe_n=14.0, toe_f=20.0, hf_at=('abs', (x - j[0]) if flip else (j[0] - x), j[1]),
              hand_f='fist', eb_f='down', fist_ang_f=-80.0, hn=(5.6, -20.4), hand_n='open', eb_n='back', fist_ang_n=40.0, expr='happy', flare=1.6)
        q.update(kw)
        return q

    def behind(x, j, **bk):
        d = dict(dict(hip=(0.0, -18.2), l=((j[0] - x), j[1]), r=(9.6, -20.0), fl=(-1.6, 0.0), fr=(1.9, 0.0), flare=2.6), **bk)
        return Q(x, whole='back_view', bk=d, hip=(0.0, -18.2), hn=d['r'], hf=d['l'])
    UP = 'a.arm_f a b.arm_f b'
    dance0, dance1 = dance(0), dance(1)
    A['dance_twirl'] = dict(frames=[
        dict(a=lead(0.3, (0.8, -36.0), hn_on=('hip', 0.7, 4.0), hand_n='open', eb_n='down'), b=turned(10.0, (0.8, -36.0), True, lean=1.0, expr='smile', flare=0.0, toe_f=8.0, toe_n=0.0), order=UP),
        dict(a=lead(0.7, J0), b=turned(12.0, J0, True, lean=-3.0, tilt=-3.0, flare=0.8), order=UP),
        dict(a=lead(1.0, J1), b=behind(13.0, J1, sway=1.0, tilt=-6.0), order=UP),
        dict(a=lead(1.0, J1), b=behind(13.2, J1, sway=-1.6, tilt=6.0, r=(8.4, -23.0), flare=3.2), order=UP),
        dict(a=lead(1.0, J1, expr='grin'), b=turned(13.2, J1, False, lean=2.0, tilt=-4.0, flare=3.0, hn=(8.8, -22.0)), order=UP),
        dict(a=lead(0.8, J1, expr='grin'), b=turned(12.6, J1, True, lean=-4.0, tilt=-5.0, flare=2.6, hn=(8.4, -21.0), expr='laugh'), order=UP),
        dict(a=lead(0.4, (1.2, -38.0), hn=(8.0, -21.0), hand_n='open', eb_n='down', expr='smile'), b=turned(10.2, (1.2, -38.0), True, lean=2.0, flare=1.2, hn=(8.4, -25.0), hand_n='relax', toe_f=10.0, toe_n=0.0), order=UP),
        dict(dance0, a=dict(dance0['a'], expr='smile'), b=dict(dance0['b'], expr='happy'))],
        fps=10, loop=False, vel=[(0, 0), (1.0, 0), (1.6, 0), (-1.6, 0), (1.6, 0), (-1.4, 0), (-0.6, 0), (0, 0)], drag=0.9, then=('dance', 2))

    # ---- dance_dip: he steps in, she leans back over his arm, both laugh; up again, and they dance on
    def dip(k, ea='tender', eb='happy', kick=0.0, **kw):
        a = Q(-8.2, hip=(3.8 * k, -17.9 + 2.6 * k), lean=1.0 + 23.0 * k, tilt=4.0 + 4.0 * k, twist=-0.5, fn=(1.6 + 6.4 * k, 0.0), ff=(-3.0 - 2.4 * k, 0.0), toe_f=26.0 * k,
              hn_on=('chest', 8.4 - 1.2 * k, 0.4 - 2.8 * k), hand_n='open', fist_ang_n=10.0 + 14.0 * k, eb_n='down', hf_on=('chest', 5.0, -3.0), hand_f='relax', eb_f='down',
              look=(1.0, 0.5), expr=ea)
        b = Q(8.2, True, hip=(1.0 * k, -17.5 + 1.6 * k), lean=-56.0 * k, tilt=-1.0 - 5.0 * k, twist=-0.4, ptwist=-0.3 * k, ff=(-3.6 * k - 1.0, 0.0), toe_f=0.0,
              fn=(2.4 + 5.6 * kick, -5.4 * kick), lift_n=kick > 0.2, toe_n=-16.0 * kick, hn_on=('chest', 0.9, 0.2), hand_n='relax', fist_ang_n=-24.0, eb_n='down',
              hf_at=('abs', -8.0 - 14.0 * k, -21.0), hand_f='open', eb_f='down', fist_ang_f=150.0, expr=eb)
        a.update(kw.get('a', {}))
        b.update(kw.get('b', {}))
        return dict(a=a, b=b, order='b.arm_f a.arm_f b a a.arm_n b.arm_n')
    free = dict(hf_on=None)
    A['dance_dip'] = dict(frames=[
        dict(dance1, a=dict(dance1['a'], expr='smile'), b=dict(dance1['b'], expr='smile')),
        dip(0.4, 'smile', 'surprised', b=dict(free, hf_at=('abs', 0.0, -23.0), fist_ang_f=60.0)),
        dip(0.85, 'smile', 'happy', 0.6, b=free),
        dip(1.0, 'laugh', 'laugh', 1.0, b=free),
        dip(0.96, 'happy', 'laugh', 0.85, a=dict(tilt=6.0), b=dict(free, tilt=-9.0)),
        dip(0.45, 'happy', 'happy', 0.2, b=dict(free, hf_at=('abs', 0.0, -23.0), fist_ang_f=60.0))],
        seq=[0, 1, 2, 3, 3, 4, 4, 3, 3, 4, 2, 5, 5], fps=10, loop=False, vel=[(0, 0), (0.6, 0), (1.0, 0), (0, 0), (0, 0), (-0.8, 0)], drag=0.7, then=('dance', 2))

    # ---- hands ..: on the bench of the wheel, seat 11 u. Each of them looks out of a window of their own and their near hands
    # lie in each other on the seat between them. Whoever turns round turns on the spot: the hips stay where they are.
    HIPS, JOIN = 11.7, (0.0, -14.2)

    def seated(who, way, k=0.0, hand=JOIN, x=HIPS, **kw):
        """way: 1 looks right, -1 left. hand: where the near hand is, from the middle of the picture (None: in the lap)"""
        hx = -x if who == 'a' else x
        own = dict(lean=8.0 if way < 0 else 9.0, tilt=-2.0, fn=(4.6, 0.0), ff=(7.6, 0.0), hf_at=('thigh_f', 0.95, 0.6)) if who == 'a' else \
            dict(lean=2.0 if way > 0 else -2.0, tilt=-1.0, fn=(7.2, 0.0), ff=(4.2, 0.0), toe_n=-14.0, hf_at=('thigh_f', 0.55, 0.7))
        q = Q(hx + 3.6 * way, way < 0, seat=SEAT, hip=(-3.6, 0.0), hand_n='relax', hand_f='relax', expr='easy' if who == 'a' else 'wry')
        q.update(own)
        q['lean'] -= 0.9 * k
        q['head'] = (0.0, -0.25 * k)
        if hand is None:
            q.update(hn_at=('thigh_n', 0.82, 0.6) if who == 'a' else ('thigh_n', 0.5, 0.8))
        else:
            to = q['x'] - hand[0] if q['flip'] else hand[0] - q['x']
            q.update(hn_at=('abs', to, hand[1]), eb_n='down' if to > 0.0 else 'back', fist_ang_n=20.0 if to > 0.0 else 160.0)
        q.update(kw)
        return q

    def bench(a, b, order='a b a.arm_n b.arm_n'):
        return dict(a=a, b=b, order=order)
    out = [bench(seated('a', -1, k), seated('b', 1, k)) for k in (0.0, 1.0)]
    A['hands'] = dict(frames=out, seq=[0, 0, 0, 1, 1, 1], fps=4, loop=True, drag=0.4)
    A['hands_his'] = dict(frames=[bench(seated('a', -1, 0.0, (-3.4, -16.6), 13.0), seated('b', 1, 0.0, None, 13.0)),
                                  bench(seated('a', -1, 0.4, (-0.6, -13.6), 12.4), seated('b', 1, 0.0, (6.8, -17.8), 12.4))],
                          fps=4, loop=False, drag=0.4, then=('hands', 3))
    A['hands_hers'] = dict(frames=[bench(seated('a', -1, 0.0, None, 13.0), seated('b', 1, 0.0, (3.4, -16.6), 13.0)),
                                   bench(seated('a', -1, 0.4, (-6.8, -17.8), 12.4), seated('b', 1, 0.0, (0.6, -13.6), 12.4))],
                           fps=4, loop=False, drag=0.4, then=('hands', 3))
    # she turns to him, he goes on looking out. hands_down: first she looks at the two hands
    def turned_to(k, a=None, **b):
        return bench(seated('a', -1, k, **(a or {})), seated('b', -1, k, **dict(dict(tilt=1.0, look=(1.0, 0.1), expr='tender'), **b)), 'b a b.arm_n a.arm_n')
    A['hands_look'] = dict(frames=[turned_to(0.0), turned_to(1.0, tilt=2.0)], seq=[0, 0, 0, 1, 1, 1], fps=4, loop=True, drag=0.4)
    A['hands_down'] = dict(frames=[turned_to(0.2, tilt=9.0, look=(0.6, 0.9))], seq=[0, 0, 0, 0, 0], fps=4, loop=False, drag=0.4, then=('hands_look', 3))
    A['hands_laugh'] = dict(frames=[turned_to(0.0, lean=-7.0, tilt=-8.0, expr='laugh'), turned_to(1.0, lean=-4.0, tilt=-3.0, expr='laugh')], fps=7, loop=True, drag=0.6)
    his = dict(expr='shy', tilt=3.0, look=(0.8, 0.7))
    A['hands_still'] = dict(frames=[turned_to(0.0, his, expr='awe', tilt=-1.0), turned_to(1.0, his, expr='awe', tilt=0.0)], seq=[0, 0, 0, 0, 1, 1, 1, 1], fps=4, loop=True, drag=0.3)
    # and he turns to her, all of him
    A['hands_both'] = dict(frames=[bench(seated('a', 1, k, expr='tender', tilt=1.0, look=(1.0, 0.1)), seated('b', -1, k, expr=e, tilt=t, look=(1.0, 0.0)), 'b a b.arm_n a.arm_n')
                                   for k, e, t in ((0.0, 'awe', -3.0), (1.0, 'tender', 0.0), (0.5, 'tender', 1.0))],
                           seq=[0, 0, 0, 0, 1, 1, 1, 2, 2, 2], loop_from=4, fps=4, loop=True, drag=0.4)
    # one hand on his jacket, the clean one
    def cloth(d, k, ea, eb, **b):
        return dict(a=seated('a', 1, k, (1.4 - d, -15.0), x=HIPS - d, lean=10.0 + 2.0 * d, tilt=2.0 + 2.0 * d, expr=ea, look=(1.0, 0.1)),
                    b=dict(seated('b', -1, k, None, x=HIPS - d, lean=1.0 + 3.0 * d, tilt=-2.0 - 2.0 * d, expr=eb, look=(1.0, -0.1)), hn_at=None,
                           hn_on=('chest', 5.6, 3.4), eb_n='down', fist_ang_n=-10.0, **b), order='b a a.arm_n b.arm_n')
    A['hands_cloth'] = dict(frames=[cloth(0.4, 0.0, 'tender', 'tender'), cloth(1.4, 0.4, 'tender', 'tender'), cloth(2.2, 0.8, 'tender', 'bliss')],
                            seq=[0, 0, 0, 1, 1, 2, 2, 2, 2], loop_from=6, fps=5, loop=True, drag=0.4)

    # ---- stand, walk: Nico and Georgina arm in arm, both look the same way; he on the far side, a little ahead, her far hand in the crook of
    # his arm. Her step sets the pace: 21 u of the ground for both, whatever the length of their legs
    from poses import cycle
    LEG = {'a': 1.045, 'b': 0.93}                                   # leg length against the body the poses are written for (rig.BODY)
    XA, XB = 6.0, -6.4

    def linked(a, b):
        a = dict(dict(Q(XA), twist=0.1, hn_at=('chest', 9.0, 7.0), hand_n='relax', eb_n='back', fist_ang_n=-24.0, look=(1.0, 0.0), expr='easy'), **a)
        b = dict(dict(Q(XB), twist=0.3, hf_on=('chest', 9.6, 4.4), hand_f='relax', eb_f='down', fist_ang_f=8.0, look=(1.0, 0.0), expr='composed'), **b)
        return dict(a=a, b=b, order='a a.arm_n b.arm_f b')

    def still(k, **kw):
        return linked(dict(hip=(0.0, -17.7 - 0.25 * k), lean=2.0, tilt=0.5 * k, fn=(1.4, 0.0), ff=(-3.0, 0.0), hf=(2.0, -17.4)), dict(hip=(0.0, -17.5 - 0.25 * k), lean=2.0, tilt=1.0, fn=(1.4, 0.0), ff=(-2.0, 0.0), hn=(3.4, -17.2), **kw))
    A['stand'] = dict(frames=[still(0.0), still(1.0)], seq=[0, 0, 0, 0, 1, 1, 1, 1], fps=4, loop=True, drag=0.4)
    PACE = 21.0
    fa, _ = cycle(8, PACE / LEG['a'], 0.66, 1.6, 2.0, 'civ', 'easy', base=RELAX)
    fb, _ = cycle(8, PACE / LEG['b'], 0.66, 1.4, 2.0, 'civ', 'composed', base=RELAX)
    A['walk'] = dict(frames=[linked({k: v for k, v in p.items() if k in ('hip', 'lean', 'tilt', 'fn', 'ff', 'toe_n', 'toe_f', 'lift_n', 'lift_f', 'ptwist', 'hf', 'hand_f', 'eb_f')},
                                    {k: v for k, v in q.items() if k in ('hip', 'lean', 'tilt', 'fn', 'ff', 'toe_n', 'toe_f', 'lift_n', 'lift_f', 'ptwist', 'hn', 'hand_n', 'eb_n')}) for p, q in zip(fa, fb)],
                     fps=9, loop=True, stride=PACE, drag=0.6)

    # ---- bow: hand in hand, side by side before the audience: a look at each other, the joined hands go up, and both bow, he deeper than she
    def bow(jx, jy, a, b, order='b.arm_n b a.arm_f a a.arm_n'):
        ja, jb = ('abs', jx + 10.4, jy), ('abs', jx - 10.6, jy)
        return dict(a=dict(dict(Q(-10.4), hf_at=ja, hand_f='relax', eb_f='down', fist_ang_f=0.0, hn=(2.6, -17.0), hand_n='relax', eb_n='back', twist=0.3), **a),
                    b=dict(dict(Q(10.6), hn_at=jb, hand_n='relax', eb_n='back', fist_ang_n=180.0, hf=(3.0, -17.4), hand_f='relax', eb_f='back', twist=0.3), **b), order=order)
    A['bow'] = dict(frames=[
        bow(0.4, -18.0, dict(expr='tender', look=(1.0, 0.3), tilt=3.0), dict(flip=True, hn_at=('abs', 10.2, -18.0), fist_ang_n=0.0, eb_n='down', expr='tender', look=(1.0, -0.2), tilt=-2.0)),
        bow(0.2, -31.0, dict(expr='happy', tilt=-6.0, lean=-1.0, hip=(0.0, -18.0)), dict(expr='happy', tilt=-7.0, lean=-2.0, hip=(0.0, -18.0), eb_n='down', fist_ang_n=-160.0)),
        bow(1.6, -20.0, dict(expr='smile', lean=26.0, tilt=6.0, hip=(-1.4, -17.6)), dict(expr='smile', lean=20.0, tilt=5.0, hip=(-1.2, -17.5))),
        bow(2.6, -13.6, dict(expr='bliss', lean=54.0, tilt=8.0, hip=(-3.0, -17.2), hn=(4.6, -13.0)), dict(expr='bliss', lean=46.0, tilt=8.0, hip=(-2.8, -17.2), hf=(6.0, -13.4)))],
        fps=5, loop=False, drag=0.7)

    for n in A:
        A[n]['spots'] = (A[n]['frames'][0]['a']['x'], A[n]['frames'][0]['b']['x'])
    return A
