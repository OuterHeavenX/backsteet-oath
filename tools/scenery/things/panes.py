"""The neighbors at their windows (make.py thing panes [names]): the painted windows of five streets once more, lit from inside, with somebody in them.

pane_oq_kettle, pane_oq_brickrow, pane_cm_gate, pane_nm_marquee, pane_up_velvet, pane_up_white
            one street each. WINDOWS below names its windows in the order of the frames, with the numbers the room was built with (rooms/<street>.py), and who
            lives there. Anchor: the middle of the opening. Four pictures each: 0 looks to the right, 1 to the left, 2 a habit of his own (a sip, a yawn,
            the baby wakes), 3 hooray. Frame = 4 x window + picture; class Panes in scripts/after/call_twists.gd knows the same order
sill_open   one of the three open windows of the man in pajamas (odd_window.gd): the sash is up, nobody is there, the curtains blow out. Anchor: middle of the sill's top
sill_plant, sill_trophy, sill_fish (0 looks to the right, 1 to the left)   what stands on the sill. Foot in the middle
gift_cake, gift_cards   what the wrong neighbors press into his hand. Anchor: where the hand is

The people are drawn by the character generator (tools/art2/chars) in poses of their own; what they hold is drawn here with the same pens.
python things/panes.py <out.png>   all of them on one sheet, without a photograph"""
import hashlib
import inspect
import math
import os
import sys

if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import bpy
from PIL import Image

from kit.arch import *
from scn import core, geo
from scn.all import *
from things.date import pens

M = 1 / 28.
DEN, S = 8., -23.6                                              # texels per unit of a figure; the line of the sill in a figure's own units (feet at 0, up is negative)
BOX = (-17., -56., 19., -20.)

# ================================================================================================= who lives here
# (spec for the character generator) x three: the same habit is somebody else in another street
KINDS = dict(
    curlers=dict(hair='short', face='kind', lashes=True, shirt='#f7ead0', sleeves='long',
                 _of=[dict(skin='light', hcol='auburn', jacket='#e8789a'), dict(skin='deep', hcol='black', jacket='#e0a83a'), dict(skin='tan', hcol='gray', jacket='#58a8b0')]),
    nightcap=dict(hair='bald_fringe', face='kind', fhair='mustache', sleeves='long',
                  _of=[dict(skin='light', hcol='gray', shirt='#8fb4dc', _cap='#3f74c8'), dict(skin='tan', hcol='white', shirt='#e8d8a8', _cap='#c23c3c'), dict(skin='medium', hcol='darkbrown', shirt='#b8d8b0', _cap='#3f9468')]),
    cat=dict(body='heavy', hair='bald_fringe', fhair='mustache', face='kind', shirt='#f6f2e8', sleeves='none',
             _of=[dict(skin='tan', hcol='black', _cat='#e88a34'), dict(skin='deep', hcol='gray', _cat='#f0e8dc'), dict(skin='light', hcol='red', _cat='#6a6478')]),
    child=dict(body='kid', face='cheerful', sleeves='long',
               _of=[dict(skin='tan', hair='bob', hcol='black', shirt='#e8b838'), dict(skin='light', hair='wavy', hcol='red', shirt='#58a0c8', marks=('freckles',)), dict(skin='deep', hair='puff', hcol='black', shirt='#e8748c')]),
    sisters=dict(body='kid', face='cheerful', sleeves='long', lashes=True, hair='braid',
                 _of=[dict(skin='light', hcol='blonde', shirt='#d86a8a'), dict(skin='medium', hcol='black', shirt='#f0c050'), dict(skin='tan', hcol='darkbrown', shirt='#78b8d8')]),
    glasses=dict(body='elder', hair='bun', face='kind', lashes=True, sleeves='long', shirt='#f4e8d0',
                 _of=[dict(skin='light', hcol='white', jacket='#7a4aa0'), dict(skin='medium', hcol='gray', jacket='#c8503c'), dict(skin='light', hcol='gray', jacket='#3a8a78')]),
    baby=dict(face='kind', sleeves='short',
              _of=[dict(skin='tan', hair='loose', hcol='darkbrown', shirt='#5a9a8a', _wrap='#f6e2a0'), dict(skin='medium', hair='long', hcol='black', shirt='#d8705a', lashes=True, _wrap='#bcd8f0'),
                   dict(skin='light', hair='ponytail', hcol='auburn', shirt='#6a80c8', lashes=True, _wrap='#f4c0cc')]),
    noodles=dict(face='cheerful', sleeves='short',
                 _of=[dict(skin='light', hair='spiky', hcol='black', shirt='#d84a3c'), dict(skin='deep', hair='flattop', hcol='black', shirt='#48a0d0'), dict(skin='medium', hair='pompadour', hcol='black', shirt='#e8c040')]),
)
DOWN = dict(look=(1., .45), tilt=5.)


def tools():
    draw, gen, poses, raster, joints = pens()
    import wear_prizes as wp
    return draw, gen, poses, raster, joints, wp


def spec(kind, v):
    draw, gen, poses, raster, joints, wp = tools()
    q = {k: x for k, x in KINDS[kind].items() if k != '_of'}
    q.update(KINDS[kind]['_of'][v])
    if isinstance(q.get('jacket'), str):
        q['jacket'] = gen.V1.J(q['jacket'], kind='jacket') if hasattr(gen, 'V1') else draw.V1.J(q['jacket'])
    return draw.V1.CH(f'pane_{kind}{v}', **q)


def draw_one(sp, pose, before=(), after=(), box=BOX):
    """one figure on a canvas of its own; before / after = [(name of a step, function(frame))]: what is drawn before or after that step"""
    draw, gen, poses, raster, joints, wp = tools()
    look, b = draw.Look(sp), joints.body_for(sp)
    s = joints.solve(poses.Rx(**dict(dict(lean=4., twist=.2, act=True), **pose)), b)
    was, raster.SS = raster.SS, 2
    cv = raster.Canvas(*box, den=DEN)
    cv.line_scale = DEN / 3.2
    f = draw.Frame(cv, look, s, {}, portrait=True)
    for name, step in f.steps():
        for n, fn in before:
            if n == name:
                fn(f)
        step()
        for n, fn in after:
            if n == name:
                fn(f)
    cv.finish(outline_tx=DEN * .50, rim_tx=DEN * .25)
    im = cv.downsample()
    raster.SS = was
    return im


# ------------------------------------------------------------------------------------------------- what they wear and hold
def mat(c):
    draw, *_ = tools()
    return draw.cloth(c)


def shape(f, polys, c, sh=.5, hi=.25, lines=()):
    """polys in the units of the figure, one inked group"""
    g = f.cv.group()
    g.fill(g.mask(polys=polys), c if not isinstance(c, str) else mat(c), shade=sh, hi=hi)
    for pts, w, col in lines:
        g.line(pts, w, col)
    g.commit()


def oval(x, y, rx, ry=None, a=0.):
    *_, raster, joints, wp = tools()
    return raster.ellipse_pts(x, y, rx, ry or rx, math.radians(a), n=30)


def soft(pts, n=5):
    return tools()[3].catmull(pts, True, n)


def curlers(f):
    """seven pink rollers, front to back, each with its pin"""
    cv = f.cv
    for x, y, a, w in ((-1.05, -.05, 78, .30), (-1.00, -.52, 50, .32), (.98, -.62, -42, .30), (-.62, -.92, 25, .34), (.62, -.96, -22, .33), (0., -1.10, 0, .36)):
        g = cv.group()
        c, n = math.cos(math.radians(a)), math.sin(math.radians(a))
        q = [(x + u * c - v * n, y + u * n + v * c) for u, v in ((-w, -.21), (w, -.21), (w + .05, 0), (w, .21), (-w, .21), (-w - .05, 0))]
        g.fill(g.mask(polys=[f.HP(soft(q, 3))]), mat('#f49ac0'), shade=.5, hi=.35)
        for u in (-w * .45, w * .45):
            g.line(f.HP([(x + u * c + .2 * n, y + u * n - .2 * c), (x + u * c - .2 * n, y + u * n + .2 * c)]), .8, (184, 84, 130))
        g.commit()


def cap_of(c):
    def put(f):
        wp = tools()[-1]
        wp.nightcap(f, mat(c))
    return put


def mug(c, steam=True):
    def put(f):
        x, y = f.s.fist_n
        x, y = x + .7, y - 1.
        shape(f, [oval(x + 2.7, y + .1, 1.35, 1.5)], '#f4ecdc')
        g = f.cv.group()
        g.fill(g.mask(polys=[[(x - 2.3, y - 2.6), (x + 2.3, y - 2.6), (x + 2.1, y + 2.6), (x - 2.1, y + 2.6)]]), mat(c), shade=.6, hi=.4)
        g.fill(g.mask(polys=[oval(x, y - 2.6, 2.3, .62)]), mat('#5a3424'), flat=True)
        g.fill(g.mask(polys=[[(x - 2.2, y - .3), (x + 2.2, y - .3), (x + 2.15, y + .8), (x - 2.15, y + .8)]]), mat('#f6ecd2'), flat=True)
        g.commit()
    return put


def field_glasses(f):
    """two black barrels before her eyes, or in her hand"""
    up = f.s.pose.get('_up', True)
    at = f.H((.78, .12)) if up else (f.s.fist_n[0] + 1.2, f.s.fist_n[1] - 2.)
    a = math.radians(f.s.head_ang + (6 if up else 24))
    c, n = math.cos(a), math.sin(a)
    P = lambda q: [(at[0] + u * c - v * n, at[1] + u * n + v * c) for u, v in q]
    for v in (-1.35, 1.2):
        g = f.cv.group()
        g.fill(g.mask(polys=[P([(-2.6, v - .85), (1.0, v - 1.05), (1.2, v - 1.55), (4.6, v - 1.75), (4.6, v + 1.75), (1.2, v + 1.55), (1.0, v + 1.05), (-2.6, v + .85)])]), mat('#3a3848'), shade=.6, hi=.5)
        g.fill(g.mask(polys=[P([(3.6, v - 1.75), (4.6, v - 1.75), (4.6, v + 1.75), (3.6, v + 1.75)])]), mat('#d8a848'), shade=.4, hi=.3)
        g.fill(g.mask(polys=[P(oval(4.8, v, .62, 1.5))]), mat('#9adcf0'), flat=True)
        g.commit()


def bundle(c, skin, awake):
    def put(f):
        x, y = 3.6, S - 3.9
        shape(f, [soft([(x - 7.4, y - 1.6), (x - 3.4, y - 4.3), (x + 2.2, y - 4.6), (x + 6.4, y - 3.2), (x + 6.8, y + 1.4), (x + 3., y + 4.2), (x - 4., y + 4.4), (x - 7.6, y + 2.4)])], c, .9, .5,
              [([(x - 6, y + 1.8), (x - 1, y + .4), (x + 1.4, y - 3.6)], .9, (170, 130, 90)), ([(x - 3, y + 3.4), (x + 2, y + 2.4)], .8, (170, 130, 90))])
        hx, hy = x + 4.4, y - 2.4
        shape(f, [oval(hx - .3, hy - .5, 4.7, 4.5)], c, .8, .4)
        g = f.cv.group()
        m = tools()[0].skin_mat(dict(skin=skin))
        g.fill(g.mask(polys=[oval(hx, hy, 3.7, 3.4)]), m, shade=.6, hi=.4)
        g.line([(hx - .6, hy - 3.2), (hx + .5, hy - 4.1), (hx + .9, hy - 3.2)], 1.3, (90, 54, 40), clip_to_group=False)
        ink = (52, 30, 40)
        if awake:
            g.line([(hx - 1.7, hy - 1.0), (hx - .7, hy - .5)], 1.2, ink)
            g.line([(hx + 1.9, hy - 1.0), (hx + 1.0, hy - .5)], 1.2, ink)
            g.fill(g.mask(polys=[oval(hx + .2, hy + 1.2, 1.35, 1.25)]), mat('#8a2434'), flat=True)
            g.fill(g.mask(polys=[oval(hx + .2, hy + 1.8, .8, .5)]), mat('#f08a90'), flat=True)
            for q in (-2.6, 2.7):
                g.fill(g.mask(polys=[oval(hx + q, hy + .5, .5, .8)]), mat('#a8e0f8'), flat=True)
        else:
            for q in (-1.4, 1.4):
                g.line([(hx + q - .7, hy - .1), (hx + q, hy + .35), (hx + q + .7, hy - .1)], 1.1, ink)
            g.line([(hx - .4, hy + 1.5), (hx + .2, hy + 1.8), (hx + .8, hy + 1.5)], 1.1, ink)
            for q in (-2.3, 2.3):
                g.dot(hx + q, hy + 1.0, .62, (240, 130, 120), .6)
        g.commit()
        if awake:
            shape(f, [oval(x - .6, y - 3.8, 1.2), oval(hx + 3.4, hy + 3.6, 1.2)], m, .3, .2)
    return put


def carton(f):
    """noodles out of a white box, on two sticks"""
    x, y = f.s.fist_f[0] + .8, f.s.fist_f[1] - 1.2
    up = f.s.pose.get('_up', 0)
    tx, ty = f.s.fist_n
    mx, my = f.H((.84, .74)) if up == 0 else (tx - 1.2, ty - 4.6)
    g = f.cv.group(inner_line=False)
    n = 4
    for k in range(n):
        d = (k - 1.5) * .62
        pts = [(mx + d * .5, my), (mx + d + .5, my + (y - 3 - my) * .5), (x + d * 1.7, y - 2.6)] if up == 0 else [(mx - 1.2 + d, my), (mx - 1.4 + d, my + 3.4), (mx - 1. + d * .8, my + 6.2 + .8 * (k % 2))]
        g.fill(g.mask(lines=[(tools()[3].catmull(pts, False, 5), .62)]), mat('#ffd860'), shade=.1, hi=.1)
    g.commit()
    shape(f, [[(x - 3.4, y - 3.2), (x + 3.4, y - 3.2), (x + 2.5, y + 3.2), (x - 2.5, y + 3.2)]], '#fbf4e6', .6, .3,
          [([(x - 3.1, y - 1.0), (x + 3.1, y - 1.0)], 2.2, (214, 58, 48)), ([(x - 1.2, y + 1.4), (x + 1.2, y + 1.4)], 1.8, (214, 58, 48))])
    for d in (-.45, .55):
        g = f.cv.group()
        g.fill(g.mask(lines=[([(tx + (1.8 if up == 0 else .8), ty + .8 + d), (mx - .2, my + d)], .6)]), mat('#b8562c'), shade=.1, hi=.1)
        g.commit()


def cat_card(c, mood):
    """a cat on the sill, its paws over the edge. mood: 0 looks up at him, 1 out, 2 eyes shut, 3 alarmed"""
    draw, gen, poses, raster, joints, wp = tools()
    was, raster.SS = raster.SS, 2
    cv = raster.Canvas(-8., -18., 8., 3., den=DEN)
    cv.line_scale = DEN / 3.2

    class F:
        pass
    f = F()
    f.cv = cv
    m, d = mat(c), (52, 30, 40)
    shape(f, [soft([(5.4, 1.4), (7.2, -1.2), (6.0, -5.4), (4.6, -4.8), (5.4, -1.4), (3.2, .0)])], m)
    shape(f, [soft([(-3.8, 0), (-3.4, -5.4), (0, -8.2), (3.4, -5.4), (4.4, 0), (0, .5)])], m, .8, .4)
    hx, hy = (-.4, -9.4) if mood != 2 else (-.2, -8.8)
    g = cv.group()
    g.fill(g.mask(polys=[soft([(hx - 3.9, hy + .4), (hx - 2.6, hy - 2.4), (hx, hy - 2.9), (hx + 2.6, hy - 2.4), (hx + 3.9, hy + .4), (hx + 2.4, hy + 2.8), (hx, hy + 3.2), (hx - 2.4, hy + 2.8)]),
                         [(hx - 3.7, hy - .4), (hx - 3.5, hy - 5.0), (hx - .9, hy - 2.6)], [(hx + 3.7, hy - .4), (hx + 3.5, hy - 5.0), (hx + .9, hy - 2.6)]]), m, shade=.6, hi=.4)
    for q in (-1, 1):
        g.fill(g.mask(polys=[[(hx + q * 3.0, hy - 1.8), (hx + q * 3.1, hy - 3.8), (hx + q * 1.7, hy - 2.6)]]), mat('#f0a0a0'), flat=True)
        x = hx + q * 1.7
        if mood == 2:
            g.line([(x - .9, hy - .1), (x, hy + .5), (x + .9, hy - .1)], 1.2, d)
        else:
            g.fill(g.mask(polys=[oval(x, hy - .1, 1.15, 1.15)]), mat('#d8f070'), flat=True)
            g.dot(x + (.35 if mood == 1 else 0), hy - .1, .55 if mood != 3 else .9, d)
        g.line([(hx + q * 1.2, hy + 1.5), (hx + q * 3.6, hy + 1.1 + .2 * q)], .6, (250, 244, 232), clip_to_group=False)
    g.fill(g.mask(polys=[soft([(hx - .6, hy + .9), (hx + .6, hy + .9), (hx, hy + 1.6)], 3)]), mat('#e86a78'), flat=True)
    g.commit()
    shape(f, [oval(-1.9, .5, 1.5, 1.2), oval(1.5, .5, 1.5, 1.2)], '#fdf6ea', .3, .2)
    cv.finish(outline_tx=DEN * .5, rim_tx=DEN * .25)
    im = cv.downsample()
    raster.SS = was
    return im


def fingers(skin, xs):
    """mitts over the edge of the sill, x in units: a picture like that of the cat"""
    draw, gen, poses, raster, joints, wp = tools()
    was, raster.SS = raster.SS, 2
    cv = raster.Canvas(-8., -18., 8., 3., den=DEN)
    cv.line_scale = DEN / 3.2
    m = draw.skin_mat(dict(skin=skin))
    for x in xs:
        g = cv.group()
        g.fill(g.mask(polys=[soft([(x - 1.9, -2.6), (x + 1.9, -2.6), (x + 2.1, .0), (x + 1.4, 1.3), (x - 1.4, 1.3), (x - 2.1, .0)])]), m, shade=.45, hi=.3)
        for q in (-.7, .5):
            g.line([(x + q, -.9), (x + q, 1.1)], .8, m.shadow)
        g.commit()
    cv.finish(outline_tx=DEN * .5, rim_tx=DEN * .25)
    im = cv.downsample()
    raster.SS = was
    return im


# ------------------------------------------------------------------------------------------------- the four pictures of everybody
A = lambda x, h: ('abs', x, S - h)                              # a hand h units above the sill
UP = dict(eb_n='back', eb_f='back', hand_n='open', hand_f='open')


def person_layers(kind, v, i):
    """[(picture, x of its origin, flip, scale, in front of the sill?)] of picture i, back to front; x in units of a figure from the middle of the window"""
    sp = spec(kind, v)
    q = KINDS[kind]['_of'][v]
    flip = i == 1
    calm_ = i < 2
    if kind == 'curlers':
        p = dict(DOWN, expr='smile', hn_at=A(5.2, 3.6), hf_at=A(6.4, 3.)) if calm_ else dict(expr='bliss', tilt=-5., hn_at=('head', 1.02, 1.12), hf_at=A(4., 1.), eb_n='down') if i == 2 else \
            dict(expr='laugh', tilt=-6., hn_at=('head', 1.42, .55), hf_at=('head', -1.40, -.3), hand_f='open', eb_n='down')
        im = draw_one(sp, dict(p, hand_n='fist'), after=[('head', curlers), ('arm_n', mug(('#3a8ac0', '#d84a3c', '#f0b030')[v]))])
        return [(im, -.8, flip, 1., 0)]
    if kind == 'nightcap':
        p = dict(DOWN, expr='tired', hn_at=A(5., 1.6), hf_at=A(7.4, 1.2)) if calm_ else dict(expr='awe', blink=True, tilt=-11., hn_at=('head', 1.25, 1.2), hand_n='open', hf_at=A(6., 1.), eb_n='down') if i == 2 else \
            dict(DOWN, expr='laugh', tilt=-3., hn_at=A(8.6, 4.4), hf_at=A(9.6, 6.6), hand_n='open', hand_f='open', eb_n='down')
        return [(draw_one(sp, p, after=[('head', cap_of(q['_cap']))]), -.4, flip, .96, 0)]
    if kind == 'cat':
        p = dict(DOWN, expr='smile', hn_at=A(3.6, .8), hf_at=A(6.6, .8)) if calm_ else dict(expr='bliss', tilt=9., hn_at=A(8., 4.), hand_n='open', hf_at=A(5., .6)) if i == 2 else \
            dict(expr='laugh', tilt=-6., hn_at=('head', -1.42, -.25), hf_at=('head', 1.38, -.55), hand_n='fist', hand_f='fist', near_arm_back=True)
        return [(draw_one(sp, p), -3.0, flip, .96, 0), (cat_card(q['_cat'], (0, 1, 2, 3)[i]), 5.0, flip, .92, 1)]
    if kind == 'child':
        k = dict(hip=(0., -12.6), lean=2., near_arm_under=True)                      # stands on something, but not on much
        if i == 3:
            return [(draw_one(sp, dict(k, hip=(0., -16.4), expr='laugh', tilt=-5., near_arm_under=False, near_arm_back=True, hn_at=('head', -1.35, -.6), hf_at=('head', 1.35, -.7), hand_n='open', hand_f='open')), 0., 0, 1., 0)]
        p = dict(k, expr='awe', tilt=-3., look=(1., .3)) if calm_ else dict(k, expr='happy', tilt=7.)
        return [(draw_one(sp, dict(p, hn_at=A(6.6, -3.), hf_at=A(-6.6, -3.))), -.3, flip, 1., 0), (fingers(sp['skin'], (-5.6, 5.6)), 0., 0, 1., 1)]
    if kind == 'sisters':
        big = dict(DOWN, hip=(0., -22.0), expr='smile', hn_at=A(5., .5), hf_at=A(6., .5))
        small = dict(hip=(0., -13.4), near_arm_under=True, expr='awe', look=(1., .2), hn_at=A(6., -3.), hf_at=A(-5., -3.))
        sm = dict(sp, hair='bob', shirt=('#78c0b0', '#e0707c', '#f0d070')[v])
        fa = fb = flip
        if i == 2:                                              # one tells the other what she thinks of it
            big.update(expr='shy', tilt=12., hn_at=('head', 1.15, 1.1), hand_n='open', eb_n='down')
            small.update(expr='laugh')
            fb = True
        elif i == 3:
            big.update(expr='laugh', tilt=-4., hn_at=('head', -1.35, -.5), hf_at=('head', 1.3, -.9), hand_n='open', hand_f='open', near_arm_back=True)
            small.update(expr='laugh', hip=(0., -14.8), near_arm_under=False, hf_at=('head', 1.35, -.6), hand_f='open')
        two = [(draw_one(sp, big), -3.8, fa, .80, 0), (draw_one(sm, small), 3.7, fb, .80, 0)]
        return two + ([] if i == 3 else [(fingers(sp['skin'], (-4.6, 4.8)), 3.6, 0, .80, 1)])
    if kind == 'glasses':
        if calm_:
            p = dict(expr='smile', tilt=9., hn_at=('head', 1.0, .62), hf_at=('head', 1.35, .5), _up=True)
        elif i == 2:
            p = dict(expr='awe', tilt=-2., look=(1., .3), hn_at=A(5.6, 3.), hf_at=('head', .9, 1.2), hand_f='open', _up=False)
        else:
            p = dict(expr='laugh', tilt=-5., hn_at=A(6.4, 3.4), hf_at=('head', -1.5, -.5), hand_f='open', _up=False)
        im = draw_one(dict(sp, glasses=None if calm_ else 'round'), dict(p, hand_n='fist'), before=[('arm_n', field_glasses)])
        return [(im, -2.6 if i != 3 else 0., flip, .98, 0)]
    if kind == 'baby':
        p = dict(expr='tender', tilt=9., look=(.8, .8)) if calm_ else dict(expr='surprised', tilt=4., look=(.8, .9)) if i == 2 else dict(expr='laugh', tilt=-3.)
        im = draw_one(sp, dict(p, hn_at=A(8.4, 2.6), hf_at=A(9., 6.)), before=[('arm_n', bundle(q['_wrap'], sp['skin'], i == 2))])
        return [(im, -1.8, flip, .98, 0)]
    p = dict(DOWN, tilt=0., expr='smile', hn_at=('head', 1.55, 1.05), eb_n='down', _up=0) if calm_ else dict(expr='bliss', tilt=-7., hn_at=('head', 1.55, .85), eb_n='down', _up=0) if i == 2 else \
        dict(expr='laugh', tilt=-6., hn_at=('head', 1.45, .75), eb_n='down', _up=1)
    return [(draw_one(sp, dict(p, hand_n='fist', hf_at=A(6.2, 3.4)), after=[('arm_n', carton)]), -1.4, flip, .98, 0)]


SRC = hashlib.md5(''.join(inspect.getsource(f) for f in (spec, draw_one, shape, curlers, cap_of, mug, field_glasses, bundle, carton, cat_card, fingers, person_layers)).encode()).hexdigest()[:6]


def bust(kind, v, i):
    """(what is behind the sill, what lies on it): two pictures 40 x 40 units of a figure, the sill's line 36 below the top; the second can be None"""
    key = hashlib.md5(repr((KINDS[kind], v, i, SRC)).encode()).hexdigest()[:8]
    fs = [os.path.join(core.CACHE, f'pane_{kind}{v}_{i}_{n}_{key}.png') for n in 'ab']
    if not all(map(os.path.exists, fs)):
        W, H = round(40 * DEN), round(40 * DEN)
        two = [Image.new('RGBA', (W, H)) for _ in fs]
        for im, x, fl, k, front in person_layers(kind, v, i):
            cat = im.height == round(21 * DEN)
            ox, oy = (8., 18.) if cat else (-BOX[0], S - BOX[1])       # its own middle and the line of the sill
            if fl:
                im, ox, x = im.transpose(Image.FLIP_LEFT_RIGHT), im.width / DEN - ox, x if cat or kind == 'sisters' else -x
            im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
            layer = Image.new('RGBA', (W, H))
            layer.paste(im, (round((20 + x - ox * k) * DEN), round((36 - oy * k) * DEN)))
            line = round(36 * DEN)
            if not front:
                layer.paste((0, 0, 0, 0), (0, line, W, H))
            two[front].alpha_composite(layer)
        for f, im in zip(fs, two):
            im.save(f + f'.{os.getpid()}', 'PNG')
            os.replace(f + f'.{os.getpid()}', f)
    return fs


# ================================================================================================= their windows
BOXES = {('pane_oq_kettle', 649): 102., ('pane_cm_gate', 1102): 101.}      # flower boxes that hang before them (top line)
W_ = '#e9e4da'
WARM = '#ffb45c'
# street: room, [(x of the middle, top line, width, height, style, color of the frame, curtains, who, which of the three)]
WINDOWS = dict(
    pane_oq_kettle=('oq_kettle', [
        (111, 72, 17, 32, 'arch', W_, '#8a7a4a', 'nightcap', 0), (137, 72, 17, 32, 'arch', W_, '#a8483c', 'curlers', 0), (649, 69, 18, 31, 'sash', W_, '#5a7a5a', 'glasses', 0),
        (703, 69, 18, 31, 'sash', W_, '#c89a50', 'baby', 0), (757, 69, 18, 31, 'sash', W_, '#4a6a8a', 'cat', 0), (995, 66, 18, 30, 'sash', W_, '#c86a8a', 'curlers', 1),
        (1065, 66, 18, 30, 'sash', W_, '#a8483c', 'nightcap', 2), (1206, 82, 17, 29, 'sash', W_, '#7a4a6a', 'sisters', 1), (1372, 78, 17, 31, 'sash', W_, '#c89a50', 'child', 0),
        (1468, 78, 17, 31, 'sash', W_, '#5a7a5a', 'noodles', 0), (1500, 78, 17, 31, 'sash', W_, '#a8483c', 'sisters', 0)]),
    pane_oq_brickrow=('oq_brickrow', [
        (26, 95, 18, 27, 'sash', W_, '#8a7a4a', 'curlers', 1), (164, 95, 18, 27, 'sash', W_, '#4a6a8a', 'cat', 1), (450, 95, 18, 27, 'sash', W_, '#c86a8a', 'glasses', 1),
        (824, 84, 18, 28, 'sash', W_, '#8a7a4a', 'nightcap', 1), (1026, 66, 17, 25, 'sash', W_, '#5a7a5a', 'curlers', 2), (1124, 66, 17, 25, 'sash', W_, '#a8483c', 'sisters', 1), (1172, 66, 17, 25, 'sash', W_, '#5a7a5a', 'noodles', 1),
        (1218, 66, 17, 25, 'sash', W_, '#8a7a4a', 'baby', 1), (1264, 72, 18, 24, 'arch', W_, '#c89a50', 'child', 1)]),
    pane_cm_gate=('cm_gate@night', [
        (54, 74, 15, 27, 'sash', W_, '#d8b060', 'glasses', 2), (166, 74, 15, 27, 'sash', W_, '#d8b060', 'nightcap', 2), (569, 68, 15, 29, 'sash', W_, '#a8483c', 'noodles', 2),
        (640, 68, 15, 29, 'sash', W_, '#a8483c', 'baby', 2), (682, 70, 15, 28, 'sash', W_, '#a8483c', 'cat', 2), (732.5, 70, 17, 28, 'sash', W_, '#5a7a9a', 'sisters', 2),
        (1102, 72, 17, 28, 'sash', W_, '#c89a50', 'cat', 0), (1140, 72, 17, 28, 'sash', W_, '#a8483c', 'curlers', 2), (1318, 72, 17, 28, 'sash', W_, '#a8483c', 'child', 2)]),
    pane_nm_marquee=('nm_marquee', [
        (22, 52, 18, 31, 'sash', '#a898b0', '#c8783a', 'cat', 0), (22, 100, 18, 31, 'sash', '#a898b0', '#c8783a', 'curlers', 1), (58, 100, 18, 31, 'sash', '#a898b0', '#c8783a', 'child', 2),
        (214, 80, 17, 29, 'sash', '#b8a8c4', '#7a4a7a', 'noodles', 0), (908, 71.9, 17, 20, 'sash', '#b8a8c4', '#7a4a7a', 'nightcap', 0), (1047, 77.3, 17, 20, 'sash', '#b8a8c4', '#8a6a4a', 'glasses', 0),
        (1197, 77.3, 17, 20, 'sash', '#b8a8c4', '#8a3a4a', 'baby', 1), (1284, 74.85, 17, 20, 'sash', '#b8a8c4', '#8a6a4a', 'sisters', 0)]),
    pane_up_velvet=('up_velvet', [
        (86, 80, 17, 31, 'sash', '#e8dcc0', '#c89a50', 'glasses', 1), (166, 80, 17, 31, 'sash', '#e8dcc0', '#a8483c', 'nightcap', 1), (308, 90, 20, 31, 'sash', '#e8b04a', '#a8483c', 'sisters', 2),
        (456, 80, 20, 31, 'sash', '#6a8a5a', '#c89a50', 'cat', 2), (600.25, 82, 17, 31, 'sash', '#e08a5a', '#c89a50', 'child', 0), (733.75, 82, 20, 31, 'sash', '#e08a5a', '#c89a50', 'baby', 2)]),
    pane_up_white=('up_velvet', [
        (832, 90, 10, 32, 'sash', '#f2f4f8', '#e6e2da', 'curlers', 0), (887, 90, 10, 32, 'sash', '#f2f4f8', '#e6e2da', 'nightcap', 0),
        (932, 90, 10, 32, 'sash', '#f2f4f8', '#e6e2da', 'glasses', 2), (947, 90, 10, 32, 'sash', '#f2f4f8', '#e6e2da', 'child', 1)]),
)


TALL = dict(nightcap=30.6, cat=29.2, noodles=28.2, curlers=26.8, baby=25.2)      # from the sill to the top of the hair, in units of a figure


def night(k=.5, sky=26.):
    """the lamps of the street at the hour of the calls, and a sky after midnight; what burns behind the window is lit after this"""
    core.K.asleep = False
    for o in bpy.data.objects:
        if o.type == 'LIGHT':
            o.data.energy *= k
    for w in bpy.data.worlds:
        if w.use_nodes:
            for n in w.node_tree.nodes:
                if n.type == 'BACKGROUND':
                    for q in n.inputs:
                        if q.name == 'Strength' and not q.is_linked:
                            q.default_value *= k
    q = light('AREA', (X(core.K.u) - .8, -3.2, Z(core.K.y) + 1.2), sky, '#bcc6ff', 1.6, (math.radians(68), 0, math.radians(-14)), 1.6)
    q.visible_glossy = False


def wall(x, hw, z0, z1):
    """the house around it: it shades the opening and is not in the picture"""
    g = G('wall noink')
    g.holes(x - 2.4, x + 2.4, z0 - 2.4, z1 + 2.4, [(x - hw, x + hw, z0, z1)], 0., .30, flat('#8a5040', .9))
    g.build().is_holdout = True


def opening(g, x, hw, z0, z1, style, frame, cloth_, zm, color=WARM, tone=None, power=62, pelmet=True):
    """frame, sash and curtains as Face.win builds them, with the lower sash pushed up to zm"""
    fm, t = paint(frame, .5, .3, .6, under='#8c8478'), .05
    zt = z1 + (hw if style == 'arch' else 0)
    if style == 'arch':
        g.ring(x, 0, z1, hw - t, hw, .07, .15, fm, 16, 0, math.pi)
    else:
        g.box(x - hw, x + hw, .07, .15, z1 - t, z1, fm)
    for a, b, c, e in ((x - hw, x - hw + t, z0, z1), (x + hw - t, x + hw, z0, z1), (x - hw, x + hw, z0, z0 + t)):
        g.box(a, b, .07, .15, c, e, fm)
    g.box(x - hw, x + hw, .09, .14, zm - .03, zm + .03, fm)
    g.box(x - hw + t, x + hw - t, .125, .155, min(zm + (z1 - z0) * .5, z1 - .06) - .02, min(zm + (z1 - z0) * .5, z1 - .06) + .02, fm)
    g.box(x - .012, x + .012, .10, .13, zm, zt, fm)
    gm = glass(refl=.07, dirt=.05)
    if style == 'arch':
        g.poly([(x - hw + .02, .115, zm)] + [(x + hw - .02, .115, zm)] + [(x + (hw - .02) * math.cos(a), .115, z1 + (hw - .02) * math.sin(a)) for a in (math.pi * k / 14 for k in range(15))], gm)
    else:
        g.quad(x - hw + .02, x + hw - .02, zm, z1, .115, gm)
    m = cloth(cloth_)
    for sd in (-1, 1):
        a, b = sorted((x + sd * hw, x + sd * hw * .72))
        curtain(g, a, b, z0, zt, .30, m, 3)
    if pelmet:
        g.box(x - hw, x + hw, .20, .25, z1 - .10, z1, m)
    # the room behind: warm paper, a picture, a lamp up under the ceiling
    dp = .95
    w = roomwall(tone or '#e0b078', color, 1.7, z0, z1)
    g.box(x - hw - .3, x + hw + .3, dp, dp + .05, z0 - .4, zt + .2, w)
    g.box(x - hw - .35, x - hw - .3, .16, dp, z0 - .4, zt + .2, w)
    g.box(x + hw + .3, x + hw + .35, .16, dp, z0 - .4, zt + .2, w)
    g.box(x - hw - .3, x + hw + .3, .16, dp, zt + .2, zt + .25, flat('#c8b8a0', .9))
    geo.light('POINT', (x, .74, zt - .25), power, color, .12)


def pane(name):
    def build(K, i):
        u, y, w, h, style, frame, cl, who, v = WINDOWS[name][1][i // 4]
        x, hw, z1, z0 = X(K.u), X(w) / 2, Z(K.y - h / 2.), Z(K.y + h / 2.)
        night(.20 if 'oq_' in name else .7, 30. if 'oq_' in name else 12.)
        small = h < 22
        up = .92 if small else .78
        zm = z0 + (z1 - z0) * up
        wall(x, hw, z0, z1 + (hw if style == 'arch' else 0))
        g = G('pane')
        opening(g, x, hw, z0, z1, style, frame, cl, zm, tone=('#e0b078', '#d8a088', '#d8c090', '#c0c4b8')[i // 4 % 4])
        g.build()
        if (name, u) in BOXES:                                         # the same box of flowers, as far as it reaches up into the opening
            f = Face(K.u - 30, K.u + 30, 40, name='box')
            f.planter(K.u, K.y + BOXES[name, u] - (y + h / 2.), flowers='oq_' in name)
            f.g.build()
            q = G('below noink')                                       # .. and no further: what hangs below the sill stays as it is painted
            q.quad(x - 1.5, x + 1.5, z0 - 2.4, z0 - .01, -.5, flat('#000000'))
            q.build().is_holdout = True
        k = min(.86, (h * up - 1.4) / TALL.get(who, 23.6), (w - 1.6) / 16.) if w > 12 else .60
        a, b = bust(who, v, i % 4)
        zc = z0 + (36 - 20) * k / 26.63
        side = 40 * k
        for p, d in ((a, .19), (b, -.06)):                             # cut to the opening: nobody grows out of the wall
            im = Image.open(p)
            if im.getbbox() is None:
                continue
            half = min(20., (w / 2. - (.9 if d > 0 else .1)) / k)
            q = f'{p[:-4]}_{half:.2f}.png'
            if not os.path.exists(q):
                im.crop((round((20 - half) * DEN), 0, round((20 + half) * DEN), im.height)).save(q + f'.{os.getpid()}', 'PNG')
                os.replace(q + f'.{os.getpid()}', q)
            geo.card(q, x, zc + (Z(0, 0) - Z(0, d)) * 0, half * 2 * k * M, side / 26.63, y=d, glow=.62, rough=.9, name='person pane')
        q = light('AREA', (x - .25, -1.1, z0 + .1), 7, '#ffd8a8', .7, (math.radians(100), 0, 0), .5)
        q.visible_glossy = False
    return build


# ================================================================================================= FIVE FOOT TWO
def sill_open(K, i):
    x, hw, z0, z1 = X(K.u), X(17) / 2, Z(K.y), Z(K.y - 31.)
    night(.25, 30.)
    wall(x, hw, z0, z1)
    g = G('open')
    opening(g, x, hw, z0, z1, 'sash', W_, '#c8503c', z0 + (z1 - z0) * .80, tone='#f0c088', power=95, pelmet=False)
    g.box(x - hw - .10, x + hw + .10, -.12, .10, z0 - .10, z0, stone('#dccdb0'))
    # his curtains have come out to look
    for sd in (-1, 1):
        def blow(u, v, sd=sd):
            q = (1 - v) ** 1.5                                          # 0 at the rail, 1 at the hem
            return (x + sd * (hw * (.60 + .36 * u) + q * (.16 + .20 * u)), .06 - .30 * q + .03 * math.sin(u * 14 + v * 3), z0 + (z1 - z0) * (.80 * v + .30 * (1 - v)) + .10 * q * u + .02 * math.sin(u * 14))
        g.sheet(blow, 18, 10, cloth('#f0e2cc', '#d85a44', .10))
    # what he sees of the room from down there: panelling, a ship in a frame, a lamp that hangs
    g.box(x - hw - .3, x + hw + .3, .90, .95, z0 - .4, z0 + .34, wood('#8a5430'))
    g.box(x - hw - .3, x + hw + .3, .88, .95, z0 + .34, z0 + .38, wood('#b07844'))
    g.box(x - .22, x - .02, .92, .945, z0 + .46, z0 + .66, flat('#6a3c24', .7))
    g.box(x - .20, x - .04, .91, .93, z0 + .48, z0 + .64, flat('#4a90b0', .7))
    g.poly([(x - .16, .905, z0 + .51), (x - .07, .905, z0 + .51), (x - .115, .905, z0 + .62)], flat('#fbf4e4'))
    g.tube([(x + .10, .6, z1), (x + .10, .6, z0 + .82)], .008, flat('#4a3020'), 5)
    g.lathe([(.12, 0), (.04, .11), (0, .11)], x + .10, .6, z0 + .70, emit('#fff0c8', 5, 2.6), 16)
    g.build()


def potted(K, i):
    x, y, z = X(K.u), D(K.y), 0.
    g = G('pot')
    m = paint('#c8562c', .7, .15, .2)
    g.lathe([(0, 0), (.105, 0), (.145, .19), (.17, .19), (.17, .25), (.135, .25), (.13, .22), (0, .22)], x, y, z, m, 24)
    leaf, dry_ = flat('#5a8a3a', .6), flat('#c8a040', .7)
    for k, (dx, h, m2, r) in enumerate(((-.27, .34, dry_, .05), (-.17, .56, leaf, .065), (.0, .68, leaf, .07), (.17, .58, leaf, .065), (.28, .36, dry_, .05))):       # a spider plant that has seen better weeks
        pts = [(x + dx * q, y - .02 - .03 * (k % 2), z + .22 + h * math.sin(q * 2.0) / .92 * .72) for q in (0, .25, .5, .75, 1.)]
        g.tube(pts, [r * .4, r * .6, r * .75, r * .5, .006], m2, 7)
    g.build()
    lamp_(x, y)


def trophy(K, i):
    x, y, z = X(K.u), D(K.y), 0.
    g = G('cup')
    au = dry_gold()
    g.box(x - .13, x + .13, y - .11, y + .11, 0, .10, paint('#5a3220', .5, .1, .1))
    g.box(x - .07, x + .07, y - .118, y - .108, .025, .075, au)
    g.lathe([(0, .10), (.09, .10), (.035, .15), (.03, .22), (.09, .27), (.155, .38), (.175, .52), (.15, .52), (.13, .40), (0, .33)], x, y, z, au, 24)
    for sd in (-1, 1):
        g.tube([(x + sd * .165, y, .47), (x + sd * .27, y, .48), (x + sd * .285, y, .40), (x + sd * .21, y, .32), (x + sd * .13, y, .33)], .022, au, 8)
    g.build()
    lamp_(x, y)


def bowl(K, i):
    x, y, z = X(K.u), D(K.y), 0.
    g = G('water')
    g.lathe([(0, .01), (.10, .01), (.20, .10), (.225, .21), (.19, .32)], x, y + .02, z, flat('#58b4d0', .3), 28)
    g.lathe([(0, .32), (.19, .32)], x, y + .02, z, flat('#a8e0ec', .2), 28)
    g.lathe([(.19, .32), (.15, .385), (.175, .41), (.155, .42)], x, y + .02, z, flat('#d8f4fa', .2), 28)
    g.build()
    s = 1 if i == 0 else -1                                              # he turns round when nobody looks
    f = G('fish')
    c = flat('#ff7a24', .5)
    yy = y - .25
    f.ball(x + s * .03, yy, .19, .085, c, 14, rz=.068, ry=.03)
    q = [(x - s * .03, yy, .19), (x - s * .15, yy, .275), (x - s * .115, yy, .19), (x - s * .15, yy, .105)]
    f.poly(q if s < 0 else q[::-1], c)
    f.ball(x + s * .075, yy - .035, .208, .018, flat('#fff8ec'), 8)
    f.ball(x + s * .082, yy - .052, .208, .010, flat('#1a1226'), 8)
    f.build()
    q = G('shine')
    q.tube([(x - .15, y - .22, .27), (x - .165, y - .22, .20), (x - .14, y - .22, .13)], .012, emit('#ffffff', 1.4, 1.2), 6)
    q.build()
    b = G('bed')
    b.lathe([(0, .02), (.12, .02), (.19, .085), (0, .10)], x, y - .008, z, flat('#e8c878', .8), 24)
    b.build()
    lamp_(x, y)


def dry_gold():
    return flat('#f0b838', .35)


def lamp_(x, y, p=20):
    q = light('AREA', (x - .5, y - 1.4, 1.1), p, '#ffe6c0', .6, (math.radians(62), 0, math.radians(-20)), .6)
    q.visible_glossy = False


def cake(K, i):
    """a slice: two layers, cream between them, a cherry"""
    x, z, y = X(K.u), Z(K.y, -.4), -.4
    g = G('plate')
    g.lathe([(0, -.03), (.12, -.03), (.29, .015), (.30, .03), (0, .005)], x, y, z, paint('#f2f0f4', .25, 0., 0.), 28)
    q = G('slice')
    a, b, c = (x - .23, y - .06), (x + .19, y - .16), (x + .21, y + .13)                # the point, front corner, back corner of the wedge
    for z0, z1, m in ((.01, .10, '#f0c060'), (.10, .135, '#fff6e8'), (.135, .225, '#f0c060'), (.225, .275, '#f7a0b4')):
        o = .012 if z1 - z0 < .06 else 0
        P = [(a[0] - o, a[1] - o), (b[0] + o, b[1] - o), (c[0] + o, c[1] + o)]
        m = flat(m, .7)
        q.poly([(p[0], p[1], z + z1) for p in P], m)
        for k in range(3):
            p, r = P[k], P[(k + 1) % 3]
            q.poly([(p[0], p[1], z + z0), (r[0], r[1], z + z0), (r[0], r[1], z + z1), (p[0], p[1], z + z1)], m)
    q.ball(x + .10, y - .02, z + .325, .062, flat('#d8283c', .25), 14)
    q.tube([(x + .10, y - .02, z + .37), (x + .13, y - .02, z + .44)], .008, flat('#5a8a3a'), 5)
    g.build()
    q.build()
    lamp_(x, y, 22)


def cards(K, i):
    """four of them: a bad hand, held well"""
    from PIL import ImageDraw, ImageFont
    x, z = X(K.u), Z(K.y, -.4)
    for k in range(4):
        p = os.path.join(core.CACHE, f'pane_card_{k}_2.png')
        im = Image.new('RGBA', (200, 290))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((3, 3, 196, 286), 26, '#2a1c30')
        d.rounded_rectangle((13, 13, 186, 276), 18, '#fdf8ec')
        red = k % 2 == 0
        col = '#d02c3c' if red else '#2a2434'
        d.text((22, 16), '2735'[k], fill=col, font=ImageFont.truetype(os.path.join(geo.FONTS, 'AlfaSlabOne-Regular.ttf'), 84))
        cx, cy = 104, 182
        if red:
            d.polygon([(cx, cy + 66), (cx - 62, cy - 10), (cx + 62, cy - 10)], fill=col)
            d.ellipse((cx - 66, cy - 58, cx + 2, cy + 10), fill=col)
            d.ellipse((cx - 2, cy - 58, cx + 66, cy + 10), fill=col)
        else:
            d.polygon([(cx, cy - 66), (cx - 62, cy + 14), (cx + 62, cy + 14)], fill=col)
            d.ellipse((cx - 66, cy - 8, cx + 2, cy + 52), fill=col)
            d.ellipse((cx - 2, cy - 8, cx + 66, cy + 52), fill=col)
            d.polygon([(cx, cy + 10), (cx - 24, cy + 74), (cx + 24, cy + 74)], fill=col)
        im.save(p)
        a = math.radians(30 - 20 * k)
        r = .34
        geo.card(p, x - math.sin(a) * r, z + math.cos(a) * r - .06, .29, .42, y=-.4 - .012 * k, rot=a, glow=.45, name=f'person card solid {k}')
    lamp_(x, -.4, 10)


THINGS = {n: dict(fn=pane(n), room=r, u=700., y=100., cell=(-12, 12, -29, 21), frames=4 * len(ws), den=3) for n, (r, ws) in WINDOWS.items()}
THINGS['pane_oq_kettle']['u'] = 757.
THINGS.update(
    sill_open=dict(fn=sill_open, room='oq_kettle', u=1404., y=112., cell=(-22, 22, -38, 9)),
    sill_plant=dict(fn=potted, room='oq_kettle', u=1404., y=240., cell=(-13, 13, -26, 4), den=4),
    sill_trophy=dict(fn=trophy, room='oq_kettle', u=1404., y=240., cell=(-11, 11, -20, 4), den=4),
    sill_fish=dict(fn=bowl, room='oq_kettle', u=1404., y=240., cell=(-10, 10, -17, 5), den=4, frames=2),
    gift_cake=dict(fn=cake, room='oq_kettle', u=1404., y=200., cell=(-12, 12, -17, 6), den=4),
    gift_cards=dict(fn=cards, room='oq_kettle', u=1404., y=200., cell=(-14, 14, -20, 6), den=4),
)

if __name__ == '__main__':
    tile = 200
    big = Image.new('RGB', (tile * 7, tile * 8), '#d8a060')
    for r, k in enumerate(KINDS):
        for c, (v, i) in enumerate(((0, 0), (0, 1), (0, 2), (0, 3), (1, 0), (2, 0), (2, 3))):
            for p in bust(k, v, i):
                im = Image.open(p).resize((tile, tile), Image.LANCZOS)
                big.paste(im, (c * tile, r * tile), im)
    big.save(sys.argv[1])
