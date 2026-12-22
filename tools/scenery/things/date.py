"""Single things of the evening at the fair (make.py thing date [names]): what date.gd and jobs_pier.gd hold up, put down or pull shut.

strip_l, strip_p, strip_k, strip_j   the pictures of the photo booth, 96 x 58 units, taken by a flash: l four times the two of them, p he shows his muscles,
             k he kicks at the lens, j he has jumped out of the picture. The sign behind his head can only be read when he is not in front of it
organ_plate  the brass plate inside the organ, wiped with a thumb, and the paper roll with the song and the name of the man who wrote it
organ_lid    half a hundredweight of iron that nobody has lifted since it was screwed down
booth_curtain the curtain of the painted booth, pulled shut. Frames: 0 still, 1 2 an elbow on the left, 3 4 an elbow on the right
fair_slate   Pepper's slate: eleven strokes
night_barge  far out on the black water, before somebody walks through it and switches on the lamps

What is only drawn and not photographed (python things/date.py [names] [--final]) is made here too, with the pens of the character generator (tools/art2/chars):
strip_paper, strip_gloss (dust, a scratch, somebody's finger), strip_thumb, arm_his, arm_hers, arm_cloth (the hands over the walrus), wheel_two"""
import fcntl
import hashlib
import json
import math
import os
import random
import sys

if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import bpy
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from kit.arch import *
from scn import core, geo, out
from scn.all import *

ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'art2', 'chars')
ABRIL, LIME, BEBAS, BOWL, YELLOW, ROCK, STENCIL = ('AbrilFatface-Regular.ttf', 'Limelight-Regular.ttf', 'BebasNeue-Regular.ttf', 'BowlbyOne-Regular.ttf',
                                                   'Yellowtail-Regular.ttf', 'RockSalt-Regular.ttf', 'StardosStencil-Bold.ttf')


# ---------------------------------------------------------------------------------------------- people, drawn large
def pens():
    """the modules of the character generator"""
    if ART not in sys.path:
        sys.path.append(ART)
    import draw
    import gen_chars2
    import poses
    import raster
    import rig as joints
    return draw, gen_chars2, poses, raster, joints


def rolled(look):
    look.jacket = dict(look.jacket or {}, sleeves='rolled')


def figure(name, who, box=(-26., -62., 26., -16.), den=10., near=None, far=None, fix=None, muscle=False, thin=1., **pose):
    """somebody in a pose of his own, drawn as large as the portraits. box in the units of the figure (feet at 0, 0; up is negative); near, far = elbow, wrist
    and fist of an arm that has to be somewhere exactly. Returns path, box and where the middle of the head is"""
    key = hashlib.md5(repr((who, box, den, near, far, fix and fix.__name__, muscle, thin, sorted(pose.items()))).encode()).hexdigest()[:8]
    p = os.path.join(core.CACHE, f'thing_date_{name}_{key}.png')
    if not os.path.exists(p):
        draw, gen, poses, raster, joints = pens()
        spec = gen.spec_for(who)
        b, look = joints.body_for(spec), draw.Look(spec)
        if fix:
            fix(look)
        s = joints.solve(poses.Rx(**dict(dict(lean=2., twist=.25, hn=(2.6, -12.), hf=(-1.2, -12.5)), **pose)), b)
        for side, q in (('n', near), ('f', far)):
            if q:
                for part, at in zip(('elb', 'wr', 'fist'), q):
                    setattr(s, f'{part}_{side}', at)
        was, raster.SS = raster.SS, 2                             # a photograph is grainy enough: a quarter of the work
        cv = raster.Canvas(*box, den=den)
        cv.line_scale = den / 3. * thin
        f = draw.Frame(cv, look, s, {'tails': (0., 0.)}, portrait=True)
        f.render()
        if muscle:                                                # what he is so proud of
            a, e = s.sh_n, s.elb_n
            m = (a[0] * .42 + e[0] * .58, a[1] * .42 + e[1] * .58 - 2.0)
            g = cv.group()
            g.fill(g.mask(ellipses=[(m[0], m[1], 3.5, 2.5, math.atan2(e[1] - a[1], e[0] - a[0]))]), look.jmat, shade=.9, hi=.6)
            g.commit()
        cv.finish(outline_tx=den * .42 * thin, rim_tx=den * .22)
        im = cv.downsample()
        raster.SS = was
        q = f'{p}.{os.getpid()}'
        im.save(q, 'PNG')
        with open(p[:-4] + '.json', 'w') as fh:
            json.dump([float(v) for v in s.head_c], fh)
        os.replace(q, p)
    with open(p[:-4] + '.json') as fh:
        return p, box, json.load(fh)


# ---------------------------------------------------------------------------------------------- the photo booth
def darkroom(c='#4a4a56', k=.35):
    """no lamp of the room is left on"""
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    geo.world(c, c, '#24242c', k)


def ccw(q):
    a = sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q)))
    return q if a > 0 else q[::-1]


L_ = [  # four times the two of them: who, head x, head y, size, looks left, pose
    [('tess_fair', 29, 30, 1.62, 0, dict(expr='laugh', tilt=-6.)), ('nico', 67, 28, 1.60, 1, dict(expr='grin', tilt=-4., look=(1., .1)))],
    [('tess_fair', 30, 29, 1.62, 0, dict(expr='smile', tilt=-2., look=(.1, .0))), ('nico', 66, 27, 1.60, 1, dict(expr='tender', tilt=3., look=(1., .2)))],
    [('nico', 65, 28, 1.62, 1, dict(expr='tender', tilt=5., look=(1., .25))), ('tess_fair', 31, 29, 1.60, 0, dict(expr='tender', tilt=1., look=(1., .1)))],
    [('nico', 64, 30, 1.62, 1, dict(expr='laugh', tilt=9.)),
     ('tess_fair', 31, 31, 1.62, 0, dict(expr='laugh', tilt=9., near=((3.6, -21.5), (7.6, -30.5), (8.9, -33.2)), hand_n='relax'))],
]
P_ = [
    [('nico', 55, 29, 1.60, 0, dict(expr='effort', tilt=-2., head=(-3., .6), lean=-3., fix=rolled, muscle=True, near=((12., -27.6), (12.9, -35.6), (13.1, -38.4)), hand_n='fist')),
     ('tess_fair', 26, 31, 1.62, 0, dict(expr='laugh', tilt=-7., near=((3.6, -21.5), (7.8, -30.2), (9.1, -32.9)), hand_n='relax'))],
    [('nico', 56, 28, 1.60, 0, dict(expr='wry', tilt=-9., look=(1., .5), head=(-3., .6), lean=-3., fix=rolled, muscle=True, near=((12., -28.6), (12.2, -36.6), (12.2, -39.4)), hand_n='fist')),
     ('tess_fair', 24, 31, 1.62, 0, dict(expr='listen', tilt=3., look=(1., -.1)))],
]
K_ = [
    [('nico', 45.5, 21, 1.28, 0, dict(expr='shout', tilt=-13.)),
     ('tess_fair', 21, 32, 1.62, 0, dict(expr='surprised', tilt=-9., near=((5., -22.), (9.2, -30.5), (10.2, -33.)), hand_n='open'))],
    [('nico', 44.5, 23, 1.28, 0, dict(expr='pain_open', tilt=-24.)),
     ('tess_fair', 20, 31, 1.62, 0, dict(expr='laugh', tilt=-12.))],
]
J_ = [
    [('tess_fair', 28, 33, 1.62, 0, dict(expr='awe', tilt=-15., look=(.7, -1.)))],
    [('tess_fair', 29, 33, 1.62, 0, dict(expr='laugh', tilt=-11., near=((3.6, -21.5), (7.9, -30.5), (9.4, -33.2)), hand_n='relax'))],
]


def booth(K, sag=.30):
    """what is behind everybody: the pleated curtain on its rail, one ring gone, the panel below it, the seat, the sign"""
    px, pz = (lambda a: X(K.u - 48 + a)), (lambda b, d=0.: Z(K.y - 58 + b, d))
    g = G('boothwall')
    g.box(px(-20), px(116), .16, .20, pz(80, .16), pz(20, .16), flat('#3a3038'))
    g.box(px(-20), px(116), .16, .22, pz(19, .16), pz(-12, .16), flat('#3c3440'))
    for a in (14, 58, 92):
        g.box(px(a) - .008, px(a) + .008, .15, .16, pz(80, .16), pz(20, .16), flat('#6a5e58'))
    g.tube([(px(-20), -.03, pz(2.4)), (px(116), -.03, pz(2.4))], .034, chrome(), 10)
    g.build()
    n, w, top, hem = 15, px(112) - px(-16), 4.2, 52.5
    slack = lambda u: .085 * math.exp(-((u - .66) / .035) ** 2) + .012 * (1 - math.cos(u * 2 * math.pi * n)) / 2
    wave = lambda u, v: .078 * math.sin(u * 2 * math.pi * n + 1.1 * math.sin(u * 13)) * (.75 - .15 * v) + .02 * math.sin(u * 61 + v * 3)
    cu = G('boothcurtain')
    fn = lambda u, v: (px(-16) + w * u, wave(u, v), pz(top) - slack(u) * (1 - v) ** 2 - (pz(top) - pz(hem)) * v + .02 * math.sin(u * 2 * math.pi * n) * v)
    cu.sheet(fn, 300, 14, cloth('#b8402e', '#e08a4a', .075))
    cu.build()
    h = G('boothhem')
    h.sheet(lambda u, v: (lambda q: (q[0], q[1] - .016, q[2]))(fn(u, .915 + .092 * v)), 300, 2, cloth('#8a2c22'))
    h.build()
    st = G('stitches noink')
    for k in range(120):
        q = fn((k + .3) / 120, .925)
        st.box(q[0] - .010, q[0] + .010, q[1] - .030, q[1] - .022, q[2] - .004, q[2] + .004, flat('#f0dcb0'))
    st.build()
    r = G('rings')
    for k in range(n):
        u = (k + .25) / n
        if abs(u - .66) > .03:                                    # one of them has been missing for years
            a = px(-16) + w * u
            r.tube([(a, -.03 + .058 * math.cos(t * .5236), pz(2.7) + .062 * math.sin(t * .5236)) for t in range(13)], .009, brass(), 5)
    r.build()
    # the sign hangs just where somebody's head usually is
    s = G('sign')
    for a in (61, 87):
        s.tube([(px(a), -.05, pz(3)), (px(a), -.115, pz(27))], .006, iron(), 5)
    s.box(px(56), px(92), -.14, -.115, pz(41, -.14), pz(27, -.14), paint('#f4ecd8', .3, .3, .3, under='#4a3a34'))
    for q in ((56, 92, 27, 27.8), (56, 92, 40.2, 41), (56, 56.8, 27, 41), (91.2, 92, 27, 41)):
        s.box(px(q[0]), px(q[1]), -.148, -.14, pz(q[3], -.14), pz(q[2], -.14), flat('#8a2418', .4))
    s.build()
    text('PLEASE DO NOT', px(74), pz(30.7, -.15), .115, flat('#2a1a18'), BEBAS, -.15, .0, width=.80, name='text sharp')
    text('JUMP', px(74), pz(36.3, -.15), .215, flat('#8a2418'), BOWL, -.15, .0, width=.86, name='text sharp')


def seat(K, x=74., y=50.5):
    """the stool, screwed up as high as it goes; the tear has been taped by somebody who does this kind of thing well"""
    px, pz = (lambda a: X(K.u - 48 + a)), (lambda b, d=0.: Z(K.y - 58 + b, d))
    d, z = -.34, pz(y, -.34)
    g = G('stool')
    g.lathe([(0, .16), (.40, .155), (.50, .12), (.535, .06), (.52, .0), (.50, -.01)], px(x), d, z - .16, paint('#a8342c', .25, .2, .3, under='#d8c8b0', coat=.5), 36)
    g.lathe([(.525, 0), (.545, .02), (.545, .07), (.52, .09), (.40, .09)], px(x), d, z - .245, chrome(), 36)
    g.lathe([(.07, 0), (.07, 1.2)], px(x), d, z - 1.4, chrome(), 14)
    g.box(px(x) - .10, px(x) + .16, d - .36, d - .16, z - .024, z - .016, flat('#c8c4bc', .5))
    g.build()


def flash(K, k=1., up=.55):
    """a bulb a hand's breadth above the lens: the middle burns out, the corners stay dark, every head throws a hard shadow on the cloth"""
    x, z = X(K.u - 8), Z(K.y - 42, -3.)
    geo.light('AREA', (x, -3.1, z + up), 330 * k, '#fffaf0', .16, (math.radians(76), 0, math.radians(-7)))
    geo.light('AREA', (X(K.u + 70), -2.2, z + 1.2), 12 * k, '#fff0d8', .9, (math.radians(60), 0, math.radians(50)))


def people(K, row, kind):
    for j, (who, hx, hy, k, left, pose) in enumerate(row):
        hx, hy, k = 48 + (hx - 48) * 1.2, hy + 1.5, k * 1.2          # the lens is a hand's breadth away
        p, box, head = figure(f'{kind}_{who}', who, **pose)
        f = -1 if left else 1
        cx, cy = hx + k * ((box[0] + box[2]) / 2 - head[0]) * f, hy + k * ((box[1] + box[3]) / 2 - head[1])
        d = -.36 - .17 * j
        geo.card(p, X(K.u - 48 + cx), Z(K.y - 58 + cy, d), k * (box[2] - box[0]) / core.S, k * (box[3] - box[1]) / (core.S * core.CT), y=d, rough=.8, glow=.10,
                 flip=bool(left), name='person sharp ' + who)


def sole(K, cx, cy, L=70., W=35., ang=.16, d=-1.05):
    """size nine, and what it has walked through. Toe up; everything in units of the picture"""
    px, pz = (lambda a: X(K.u - 48 + a)), (lambda b, q=d: Z(K.y - 58 + b, q))
    ca, sa = math.cos(ang), math.sin(ang)

    def at(s, t):
        a, b = s * W, (t - .42) * L
        return px(cx + a * ca - b * sa), pz(cy + a * sa + b * ca)
    ts = (0, .015, .05, .11, .19, .28, .38, .48, .58, .68, .78, .87, .94, .985, 1.)
    lf = (.02, .14, .26, .37, .44, .46, .43, .37, .32, .31, .32, .32, .28, .16, .02)
    rt = (.02, .13, .23, .33, .41, .46, .46, .41, .35, .31, .30, .30, .27, .15, .02)
    fine = [k / 60 for k in range(61)]
    lw, rw = (lambda t: float(np.interp(t, ts, lf))), (lambda t: float(np.interp(t, ts, rt)))

    def rim(grow, t0=0., t1=1.):
        T = [t0 + (t1 - t0) * k for k in fine]
        return ccw([at(-lw(t) - grow, t + (grow * .5 if t > .9 else -grow * .5 if t < .1 else 0)) for t in T] + [at(rw(t) + grow, t + (grow * .5 if t > .9 else -grow * .5 if t < .1 else 0)) for t in T[::-1]])
    rub, worn, white = flat('#6a5248', .85), flat('#a8968a', .5), paint('#efe9dc', .5, .2, .55, under='#a89a88')
    g = G('leg')                                                  # the leg behind it, foreshortened: a turned-up cuff and denim
    a, b = px(cx + 3), pz(cy + 12, d + .5)
    den_ = cloth('#3f5a8c', '#4a689c', .02)
    g.lathe([(.56, 0), (.60, .05), (.60, .22), (.55, .26), (.50, .5), (.62, 1.4)], a, d + .30, b, den_, 34, 'y')
    g.lathe([(.61, 0), (.625, .02), (.625, .20), (.61, .22)], a, d + .29, b, cloth('#8aa0c8'), 34, 'y')
    g.build()
    g = G('sole')
    g.slab(rim(.035), d + .10, d + .34, white)                    # the rubber edge of the shoe
    g.slab(rim(.052), d + .15, d + .19, flat('#8a2a24', .5))      # a red line runs round it
    g.slab(rim(.0), d + .03, d + .12, rub)
    ins = rim(-.05)                                               # a raised border
    o = rim(-.005)
    n = len(o)
    for k in range(n):
        q = [o[k], o[(k + 1) % n], ins[(k + 1) % n], ins[k]]
        g.poly([(x, d - .012, z) for x, z in q], rub)
    r = random.Random(9)

    def block(q, m, up=.03):
        g.slab(ccw([at(*v) for v in q]), d - up + .012, d + .035, m)
    # the forefoot: chevrons, flat where he turns on them; the heel: bars, gone on the outside
    for t in [.075 + .046 * k for k in range(9)] + [.755 + .046 * k for k in range(5)]:
        wl, wr, th, dip = lw(t + .02) - .075, rw(t + .02) - .075, .026, .022
        ball = math.hypot(0, (t - .27) * L / W) < .20
        for sd, w in ((-1, wl), (1, wr)):
            in_ = .175 * math.sqrt(max(0, 1 - ((t + .012 - .27) * L / W / .22) ** 2)) + .012 if ball else .006
            if w - in_ < .05:
                continue
            gone = (sd > 0 and t > .84) or (sd < 0 and .2 < t < .3)
            m = worn if gone or r.random() < .14 else rub
            w_ = w - (.09 if gone else 0)
            block([(sd * in_, t), (sd * w_, t + dip), (sd * w_, t + dip + th), (sd * in_, t + th)], m, .012 if m is worn else .032)
    c = at(0, .27)                                                # the point he spins on
    for r0, r1, m in ((.0, .052, worn), (.082, .118, rub), (.146, .182, rub)):
        g.ring(c[0], d, c[1], r0 * W / core.S, r1 * W / core.S, d - .022, d + .035, m, 36)
    g.build()
    text('LEFT', *at(0, .600), .22, flat('#b0a090', .6), BOWL, d + .012, .012, width=.58, rot=-ang, name='text sharp')
    text('9', *at(0, .690), .17, flat('#b0a090', .6), BOWL, d + .012, .012, width=.13, rot=-ang, name='text sharp')
    # half a ticket, and the gum that keeps it there
    tk = G('ticket')
    q = at(.20, .43)
    tk.poly([(q[0] + u * math.cos(.5) - v * math.sin(.5), d - .045, q[1] + u * math.sin(.5) + v * math.cos(.5)) for u, v in ((-.26, -.12), (.18, -.12), (.23, -.05), (.17, .02), (.24, .12), (-.26, .12))], flat('#f0c890', .7))
    tk.build()
    text('ADMIT', q[0] - .03, q[1] + .0, .12, flat('#7a2a20'), BEBAS, d - .052, .0, width=.30, rot=.5, name='text sharp')
    gum = G('gum')
    q = at(.05, .485)
    m = flat('#c48490', .35, .6)
    for dx, dz, rr in ((0, 0, .125), (.10, .03, .09), (-.09, .05, .08), (.03, -.10, .075), (-.05, -.07, .06), (.17, .05, .045)):
        gum.ball(q[0] + dx, d - .035, q[1] + dz, rr, m, 14, rz=rr * .92, ry=.045)
    for dx, dz in ((-.16, -.15), (.02, -.22), (.12, -.17)):
        gum.tube([(q[0], d - .05, q[1] - .03), (q[0] + dx * .6, d - .055, q[1] + dz * .72), (q[0] + dx, d - .02, q[1] + dz)], [.022, .009, .014], m, 6)
    gum.build()


def sneaker(K, ax, ay, size, pitch, yaw, tied, leg, d=-.62, seed=1):
    """one canvas shoe with a leg in it. ax, ay = the ankle in the picture; pitch turns the toe down, yaw turns it towards us; leg = where the trouser leg leaves the picture"""
    r = random.Random(seed)
    ox, oz = X(K.u - 48 + ax), Z(K.y - 58 + ay, d)
    cp, sp, cy_, sy_ = math.cos(pitch), math.sin(pitch), math.cos(yaw), math.sin(yaw)

    def T(a, b, c):                                               # a towards the toe, b across, c up; the ankle is at (-.30, 0, .36)
        a, c = (a + .30) * size, (c - .36) * size
        b *= size
        a, c = a * cp + c * sp, -a * sp + c * cp
        a, b = a * cy_ - b * sy_, a * sy_ + b * cy_
        return ox + a, d + b, oz + c
    us = (0, .04, .12, .25, .40, .55, .70, .82, .92, .97, 1.)
    wd = (.06, .13, .165, .165, .155, .175, .200, .190, .145, .09, .01)
    hg = (.30, .37, .39, .37, .315, .235, .180, .155, .125, .09, .03)
    w, h = (lambda u: float(np.interp(u, us, wd))), (lambda u: float(np.interp(u, us, hg)))
    can, white, rub = cloth('#b8352c'), paint('#f2ecde', .45, .15, .4, under='#b0a48e'), flat('#6a5248', .85)
    up = lambda u, v, k=1.: T(-.5 + u, -w(u) * k * math.cos(math.pi * v), .06 + h(u) * k * math.sin(math.pi * v) ** .72)
    g = G('sneaker')
    g.sheet(lambda u, v: up(u * .985, v), 44, 18, can)
    g.sheet(lambda u, v: up(.77 + .23 * u * .99, v, 1.045), 14, 18, white)        # the toe cap
    g.sheet(lambda u, v: up(.30 + .34 * u, .34 + .32 * v, 1.03), 10, 8, cloth('#d8d0c0'))   # the tongue
    ring = [(u, -1) for u in [k / 24 for k in range(25)]] + [(u, 1) for u in [k / 24 for k in range(24, -1, -1)]]
    P = lambda s, c, k=.028: (lambda q: T(-.5 + q[0] * 1.03 - .012, q[1] * (w(q[0]) + k), c))(ring[int(round(s * (len(ring) - 1)))])
    g.sheet(lambda s, v: P(s, -.045 + .125 * v), len(ring) - 1, 1, white)
    g.poly([P(k / (len(ring) - 1), -.045) for k in range(len(ring) - 1)], rub)
    g.tube([P(k / (len(ring) - 1), .035, .034) for k in range(len(ring))], .009 * size, flat('#2c3a6a', .5), 5)
    for sd in (.30, .70):                                         # a facing of stitched canvas carries the eyelets
        g.tube([up(.36 + .30 * k / 6, sd, 1.02) for k in range(7)], .016 * size, cloth('#8a2620'), 6)
    g.build()
    la, lace = G('laces'), flat('#f8f4ea', .7)
    for k in range(5):
        u = .37 + k * .062
        for sd in (.30, .70):
            q = up(u, sd, 1.05)
            la.ball(*q, .017 * size, brass(), 8)
        s0, s1 = (.30, .70) if k % 2 else (.70, .30)
        la.tube([up(u + .062 * t / 6, s0 + (s1 - s0) * t / 6, 1.075) for t in range(7)], .015 * size, lace, 6)
        la.tube([up(u + .062 * t / 6, s1 + (s0 - s1) * t / 6, 1.06) for t in range(7)], .015 * size, lace, 6)
    c = up(.36, .5, 1.12)
    if tied:
        for sd in (-1, 1):
            la.tube([(c[0] + sd * .15 * size * math.sin(t * .314) * (1 + .2 * sd), c[1] - .05 - .02 * math.sin(t * .6), c[2] + .10 * size * math.sin(t * .628) - .05 * size * t / 10) for t in range(11)], .014 * size, lace, 6)
            la.tube([(c[0] + sd * .02, c[1] - .04, c[2]), (c[0] + sd * .09 * size, c[1] - .05, c[2] - .09 * size), (c[0] + sd * .13 * size, c[1] - .04, c[2] - .21 * size)], .013 * size, lace, 6)
    else:                                                         # undone: it flies behind him
        for sd, ln in ((-1, .62), (1, .50)):
            q = [(c[0] + sd * (.03 + .24 * t) * size + .06 * size * math.sin(t * 7 + sd), c[1] - .05 - .05 * t, c[2] + size * (.10 * math.sin(t * 3.2) - ln * t * t)) for t in [k / 14 for k in range(15)]]
            la.tube(q, .019 * size, lace, 6)
            la.tube([q[-1], (q[-1][0] + sd * .01, q[-1][1], q[-1][2] - .07 * size)], .017 * size, chrome(), 6)
    la.build()
    # the sock, the turned-up trouser leg, a patch that his grandmother would recognise
    j = G('trouser')
    an, tp = T(-.30, 0, .36), (X(K.u - 48 + leg[0]), d + .10, Z(K.y - 58 + leg[1], d))
    e = lambda t: tuple(an[k] + (tp[k] - an[k]) * t for k in range(3))
    j.tube([e(-.04), e(.05), e(.20)], [.150 * size, .135 * size, .150 * size], cloth('#f0ece0'), 18)
    for t in (.085, .125):
        j.tube([e(t), e(t + .022)], .149 * size, cloth('#b8352c'), 18)
    dn = cloth('#4a6494', '#54709e', .02)
    n = 14
    j.tube([e(.20 + .85 * k / n) for k in range(n + 1)], [size * (.205 + .030 * k / n + .012 * math.sin(k * 1.9 + seed)) for k in range(n + 1)], dn, 22)
    j.tube([e(.185), e(.19), e(.31), e(.315)], [.205 * size, .232 * size, .236 * size, .21 * size], cloth('#90a6cc'), 22)
    j.build()


def strip_l(K, i):
    darkroom(), booth(K), people(K, L_[i], f'l{i}'), flash(K)


def strip_p(K, i):
    darkroom(), booth(K), people(K, P_[i], f'p{i}'), flash(K)


def strip_k(K, i):
    darkroom(), booth(K), people(K, K_[i], f'k{i}')
    sole(K, *((77.5, 34) if i == 0 else (76, 37)), ang=(.17, -.20)[i])
    flash(K, .92)


def strip_j(K, i):
    darkroom(), booth(K), seat(K), people(K, J_[i], f'j{i}')
    if i == 0:
        sneaker(K, 83, 12.5, .92, .50, math.pi - .55, False, (87, -14), -.70, 2)
        sneaker(K, 64, 9.0, .92, .66, math.pi - .40, True, (71, -16), -.86, 5)
    else:
        sneaker(K, 86, 16., .92, .30, math.pi - .75, True, (88, -12), -.70, 3)
        sneaker(K, 66, 7.5, .92, .80, math.pi - .45, False, (74, -18), -.86, 7)
    flash(K, 1.05, -.62)                                          # from lower down, or the shadow of his shoes would eat half of the sign


# ---------------------------------------------------------------------------------------------- the organ
def mask(size, words, font, h, at=None, spread=0., stroke=0):
    """letters as a picture of numbers 0..1; h = height of the capitals in texels, at = middle"""
    im = Image.new('L', size, 0)
    dr = ImageDraw.Draw(im)
    f = ImageFont.truetype(geo.font_path(font), 200)
    b = f.getbbox('H')
    f = ImageFont.truetype(geo.font_path(font), max(6, int(200 * h / (b[3] - b[1]))))
    ws = [f.getlength(c) for c in words]
    x, y = at or (size[0] / 2, size[1] / 2)
    x -= (sum(ws) + spread * (len(words) - 1)) / 2
    b = f.getbbox('H')
    for c, w in zip(words, ws):
        dr.text((x, y - (b[1] + b[3]) / 2), c, fill=255, font=f, stroke_width=stroke)
        x += w + spread
    return np.asarray(im, np.float32) / 255


def soft(a, r):
    return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32) / 255


def cloud(shape, cell, seed, det=4):
    """soft noise 0..1"""
    r, a, k = np.random.default_rng(seed), np.zeros(shape, np.float32), 1.
    for o in range(det):
        n = (max(2, int(shape[0] / cell * 2 ** o) + 2), max(2, int(shape[1] / cell * 2 ** o) + 2))
        q = Image.fromarray((r.random(n) * 255).astype(np.uint8)).resize((shape[1], shape[0]), Image.BICUBIC)
        a += k * np.asarray(q, np.float32) / 255
        k *= .55
    a -= a.min()
    return a / a.max()


def rgb_(c):
    return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


def keep(a, name):
    p = os.path.join(core.CACHE, f'thing_date_{name}_{os.getpid()}.png')
    Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(p)
    return p


def carve(col, m, dark, deep=.80, r=2.2):
    """cuts the mask into a surface: dark ground, its upper left wall in shadow, light on the lower right one"""
    s = soft(m, r)
    gy, gx = np.gradient(s)
    e = (gx + gy) * r * 1.6
    col = col * (1 - m[..., None] * deep) + rgb_(dark) * m[..., None] * deep
    out_ = np.clip(soft(np.roll(m, (int(r), int(r)), (0, 1)), r * .6) - m, 0, 1)
    return np.clip(col + np.clip(-e, 0, 1)[..., None] * .9 * np.array([1., .86, .52]) * m[..., None] + out_[..., None] * .42 * np.array([1., .92, .66]) - np.clip(e, 0, 1)[..., None] * .35 * m[..., None], 0, 1)


def brass_png(w=276, h=54, k=8):
    """an engraved plate that has not been polished for a generation, except by her thumb a minute ago"""
    W, H = w * k, h * k
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u, v = xx / k, yy / k
    brush = np.random.default_rng(3).random((H, W)).astype(np.float32)
    brush = np.asarray(Image.fromarray((brush * 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(1)).resize((W // 24, H)).resize((W, H), Image.BICUBIC), np.float32) / 255 - .5
    n1, n2, n3 = cloud((H, W), 260, 5), cloud((H, W), 90, 6), cloud((H, W), 40, 7)
    old = rgb_('#7d5526') * (1 - n1[..., None]) + rgb_('#a97c38') * n1[..., None]
    old *= (.80 + .32 * n2)[..., None]
    # the wiped patch: three strokes of a thumb over each other
    d = np.full((H, W), 9., np.float32)
    for cx, cy, rx, ry, a in ((128, 25, 112, 15., -.012), (142, 35, 104, 14.5, .02), (172, 24, 88, 12., -.03)):
        x_, y_ = (u - cx) * math.cos(a) + (v - cy) * math.sin(a), -(u - cx) * math.sin(a) + (v - cy) * math.cos(a)
        d = np.minimum(d, ((np.abs(x_) / rx) ** 3.4 + (np.abs(y_) / ry) ** 2.6) ** (1 / 2.8) + .10 * (n3 - .5) + .30 * brush)
    clean = np.clip((1.02 - d) / .16, 0, 1)
    new = rgb_('#d9a645') * (1 - n2[..., None] * .35) + rgb_('#f6d987') * n2[..., None] * .35
    sheen = np.exp(-(((u - v * .9 - 92) / 24) ** 2)) * .34 + np.exp(-(((u - v * .9 - 206) / 13) ** 2)) * .24
    new = new + sheen[..., None] * np.array([1., .92, .66]) + brush[..., None] * .16
    edge = np.clip(1 - np.abs(d - 1.0) / .05, 0, 1) * .30          # the dirt lies where the thumb has pushed it
    col = old * (1 - clean[..., None]) + new * clean[..., None]
    col *= (1 - edge)[..., None]
    # verdigris: from the corners, round the screws, down from the engraved line
    far_ = np.minimum(np.minimum(np.hypot(u, v), np.hypot(w - u, v)), np.minimum(np.hypot(u, h - v), np.hypot(w - u, h - v)))
    screw = np.min([np.hypot(u - a, v - b) for a in (9, w - 9) for b in (9, h - 9)], 0)
    g = np.clip((26 - far_) / 22 + (n3 - .52) * 1.7, 0, 1) * (1 - clean) + np.clip((7.5 - screw) / 4 + (n3 - .5), 0, 1) * .8 + np.clip(1 - np.abs(v - h + 5.5) / 3, 0, 1) * np.clip(n2 * 1.5 - .70, 0, 1) * .9
    g = np.clip(g, 0, 1)
    gr = rgb_('#3f8f7c') * (1 - n2[..., None]) + rgb_('#8fd0b4') * n2[..., None]
    col = col * (1 - .84 * g[..., None]) + gr * .84 * g[..., None]
    # the engraving
    M = mask((W, H), 'WALK ME WEST', ABRIL, 18.4 * k, (W / 2, 24.2 * k), 1.9 * k)
    line = np.zeros((H, W), np.float32)
    im = Image.fromarray(line)
    dr = ImageDraw.Draw(im)
    for q, t in ((4.0, .8), (6.0, .35)):
        dr.rounded_rectangle((q * k, q * k, W - q * k, H - q * k), 4.5 * k, outline=1., width=max(1, int(t * k)))
    for sd in (-1, 1):                                            # a small wave on both sides of the last line
        pts = [(W / 2 + sd * (33 + t * .42) * k, (43.8 + 1.5 * math.sin(t * .22) * (1 - t / 100)) * k) for t in range(90)]
        dr.line(pts, fill=1., width=int(.55 * k))
        dr.ellipse((W / 2 + sd * 72.5 * k - .9 * k, 42.6 * k, W / 2 + sd * 72.5 * k + .9 * k, 44.4 * k), fill=1.)
    line = np.asarray(im)
    M2 = mask((W, H), 'A SLOW WALTZ', ABRIL, 5.2 * k, (W / 2, 43.8 * k), .8 * k)
    col = carve(col, M, '#33200e', .90, 5.)
    col = carve(col, np.maximum(line, M2), '#33200e', .82, 1.8)
    # scratches
    r, im = random.Random(8), Image.new('L', (W, H), 0)
    dr = ImageDraw.Draw(im)
    for _ in range(34):
        x, y, a, l = r.uniform(0, W), r.uniform(0, H), r.uniform(-.5, .5), r.uniform(4, 34) * k
        dr.line((x, y, x + l * math.cos(a), y + l * math.sin(a)), fill=r.randint(30, 120), width=1)
    col = col + (np.asarray(im, np.float32) / 255)[..., None] * .34 * np.array([1., .9, .6])
    return keep(col, 'brass')


TUNE = [3, 4, 5, 5, 7, 6, 4, 3, 2, 4, 6, 7, 5, 4, 3, 1, 2, 4, 5, 7, 6, 5, 3, 4]


def roll_png(w=236, h=64, k=8):
    """the song as holes in paper, and the name of the man who punched them"""
    W, H = w * k, h * k
    n1, n2 = cloud((H, W), 300, 21), cloud((H, W), 26, 22)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = yy / H
    col = rgb_('#e9d9ae') * (1 - n1[..., None] * .5) + rgb_('#cfb27a') * n1[..., None] * .5
    col *= (1 + (n2 - .5) * .07)[..., None]
    col *= (1 - .20 * np.abs(v * 2 - 1) ** 5)[..., None]
    im = Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8))
    dr = ImageDraw.Draw(im, 'RGBA')
    for q in range(24):                                           # printed guide lines, every beat a finer one
        x = (6 + q * 9.6) * k
        dr.line((x, 0, x, H), fill=(150, 70, 60, 92 if q % 3 == 0 else 38), width=2 if q % 3 == 0 else 1)
    for q in range(20):
        dr.line((0, (5 + q * 2.8) * k, W, (5 + q * 2.8) * k), fill=(110, 90, 70, 26), width=1)
    dr.line((90 * k, 0, 93 * k, 22 * k, 90.5 * k, 40 * k, 92 * k, H), fill=(70, 48, 30, 210), width=3)     # torn once ..
    dr.rectangle((85.5 * k, 0, 97 * k, H), fill=(214, 164, 78, 74))                                        # .. and mended with tape
    dr.line((85.5 * k, 0, 85.5 * k, H), fill=(150, 104, 40, 120), width=2), dr.line((97 * k, 0, 97 * k, H), fill=(150, 104, 40, 120), width=2)
    f = ImageFont.truetype(geo.font_path(ROCK), int(4.3 * k))
    t = Image.new('RGBA', (70 * k, 14 * k), (0, 0, 0, 0))
    ImageDraw.Draw(t).text((2 * k, 0), 'not too fast', fill=(70, 66, 78, 215), font=f)
    t = t.rotate(3, Image.BICUBIC, True)
    im.paste(t, (int(5 * k), int(1.2 * k)), t)
    # holes
    holes = Image.new('L', (W, H), 0)
    dh = ImageDraw.Draw(holes)

    def hole(beat, row, ln):
        x, y = (7.2 + beat * 9.6) * k, (5 + row * 2.8) * k
        while ln > 3.2:                                           # long notes are a row of holes, or the paper would tear
            dh.rounded_rectangle((x, y - .78 * k, x + 2.6 * k, y + .78 * k), .75 * k, fill=255)
            x, ln = x + 3.3 * k, ln - 3.3
        dh.rounded_rectangle((x, y - .78 * k, x + max(ln, 1.6) * k, y + .78 * k), .75 * k, fill=255)
    for b, q in enumerate(TUNE):
        hole(b, 10.4 - q, 7.6 if b % 3 else 9.2)
        if b % 6 == 0:
            hole(b, 12.4 - q, 7.6)
        if b < 12 or b == 23:
            if b % 3 == 0:
                hole(b, 18 - (b // 3) % 3, 6.), hole(b, 19, 4.)
            else:
                [hole(b, r_ + (b // 3) % 2, 2.) for r_ in (13, 14.2, 15.4)]
    m = np.asarray(holes.filter(ImageFilter.GaussianBlur(.8)), np.float32) / 255
    col = np.asarray(im, np.float32)[..., :3] / 255
    lip = np.clip(np.roll(m, (4, 3), (0, 1)) - m, 0, 1)
    col = col * (1 - .93 * m[..., None]) + rgb_('#140c10') * .93 * m[..., None] + lip[..., None] * .20
    # the signature
    s = Image.new('L', (110 * k, 40 * k), 0)
    ds = ImageDraw.Draw(s)
    ds.text((8 * k, 3 * k), 'W. Moss', fill=255, font=ImageFont.truetype(geo.font_path(YELLOW), int(22.5 * k)))
    ds.line([((8 + q * 1.0) * k, (31 + 1.6 * math.sin(q * .07) - (q / 80) ** 2 * 3) * k) for q in range(88)], fill=235, width=int(.9 * k), joint='curve')
    s = s.rotate(6.5, Image.BICUBIC, True)
    m = np.zeros((H, W), np.float32)
    a = np.asarray(s, np.float32) / 255
    y0, x0 = int(19 * k), int(133 * k)
    a = a[:H - y0, :W - x0]
    m[y0:y0 + a.shape[0], x0:x0 + a.shape[1]] = a
    m *= .80 + .20 * n2
    col = col * (1 - .88 * m[..., None]) + rgb_('#4a1f7c') * .88 * m[..., None]
    cup = np.abs(np.hypot(xx / k - 26, yy / k - 66) - 17)         # somebody put his cup down
    col *= (1 - .20 * np.clip(1 - cup / 1.0, 0, 1) * (n1 > .3) - .05 * (np.hypot(xx / k - 26, yy / k - 66) < 17))[..., None]
    return keep(col, 'roll')


def organ_plate(K, i):
    darkroom('#5a4a6a', .30)
    px, pz = (lambda a: X(K.u - 150 + a)), (lambda b, d=0.: Z(K.y - 150 + b, d))
    w1, w2, w3 = wood('#6e3f24', .62, .35, .5, 1.2, 'x'), wood('#6a3a22', .62, .35, .5, 1.2, 'z'), wood('#4a2818', .6, .5, .7, 1., 'x')
    g = G('organbox')
    g.box(px(-4), px(304), .62, .70, pz(156, .62), pz(-6, .62), w3)
    for y0, y1, d in ((-6, 5.5, -.42), (145, 156, -.42), (64.5, 73.5, -.20)):                # top, bottom, the rail between plate and roll
        g.box(px(-6), px(306), d, .62, pz(y1, d), pz(y0, d), w1)
        g.box(px(5), px(295), d - .03, d + .02, pz(y1 - 1.0, d), pz(y1 - 2.1, d), flat('#b87a44', .35))
    for x0, x1 in ((-6, 7), (293, 306)):
        g.box(px(x0), px(x1), -.44, .62, pz(156, -.44), pz(-6, -.44), w2)
        a = x1 - 1.4 if x0 < 0 else x0 + .5
        g.box(px(a), px(a + .9), -.47, -.42, pz(146, -.44), pz(5, -.44), flat('#b87a44', .35))
    g.box(px(6), px(294), -.02, .10, pz(66, -.02), pz(4, -.02), w3)
    g.box(px(11.3), px(288.7), -.10, -.02, pz(62.8, -.10), pz(7.2, -.10), flat('#7a5524', .4))
    g.build()
    geo.card(brass_png(), px(150), pz(35, -.108), 276 / core.S, 54 / (core.S * core.CT), y=-.108, rough=.35, glow=.12, name='brass sharp')
    s = G('screws')
    for n, (a, b) in enumerate(((21, 17), (279, 17), (21, 53), (279, 53))):
        m, t = (flat('#c79a48', .3, .8), (.5, -.9, 2.1)[n % 3]) if n != 1 else (flat('#8a8c98', .3, .8), .78)      # one of them is from another drawer
        s.lathe([(0, -.075), (.075, -.072), (.115, -.045), (.13, 0), (0, 0)], px(a), -.112, pz(b, -.11), m, 22, 'y')
        for tt in ((t,) if n != 1 else (t, t + math.pi / 2)):
            c, q = math.cos(tt), math.sin(tt)
            s.poly([(px(a) + u * c - v * q, -.189, pz(b, -.11) + u * q + v * c) for u, v in ((-.09, -.016), (.09, -.016), (.09, .016), (-.09, .016))], flat('#22160e'))
    s.build()
    # the roll: two spools, the tracker bar behind the paper, the paper
    sp = G('spools')
    for a, r in ((20, .40), (280, .30)):
        z0, z1 = pz(141, -.05), pz(79, -.05)
        sp.lathe([(r, 0), (r, z1 - z0)], px(a), .12, z0, flat('#d8c08c', .85), 34)
        for q in range(4):
            sp.lathe([(r + .004, 0), (r + .004, .008)], px(a), .12, z0 + (z1 - z0) * (.12 + .25 * q), flat('#b49a66'), 34)
        for z, dz in ((z0 - .10, .10), (z1, .10)):
            sp.lathe([(0, 0), (.46, 0), (.47, .02), (.47, dz - .02), (.46, dz), (0, dz)], px(a), .12, z, wood('#3a2018', .5, .3, .3), 34)
        sp.lathe([(.10, 0), (.10, .12), (.05, .17), (0, .17)], px(a), .12, z1 + .10, brass(), 16)
    sp.box(px(144), px(152), -.16, .2, pz(145.5, -.16), pz(74.5, -.16), brass())
    for q in range(3):
        for b in (76.2, 143.8):
            sp.box(px(145.4 + q * 2), px(146.4 + q * 2), -.166, -.16, pz(b + .5, -.16), pz(b - .5, -.16), flat('#1a1014'))
    sp.build()
    geo.card(roll_png(), px(150), pz(110, -.21), 236 / core.S, 63 / (core.S * core.CT), y=-.21, rough=.9, glow=.16, name='roll sharp')
    q = G('paperends')
    for a0, a1, r in ((20, 32.5, .40), (280, 267.5, .30)):        # from the spool to the bar
        q.sheet(lambda u, v: (px(a0 + (a1 - a0) * u), .12 - r * math.cos(min(u * 1.2, 1.) * 1.1) * .98 + (-.21 - .12 + r * math.cos(1.1)) * max(0, u - .4) / .6, pz(141.2, -.21) + (pz(78.8, -.21) - pz(141.2, -.21)) * v), 16, 2, flat('#dcc794', .9))
    q.build()
    # a ticket that somebody has kept here, a cobweb, dust
    t = G('ticket')
    c, z, a = px(276), pz(137, -.36), -.16
    t.poly([(c + u * math.cos(a) - v * math.sin(a), -.36, z + u * math.sin(a) + v * math.cos(a)) for u, v in ((-.70, -.30), (.70, -.30), (.70, .30), (-.70, .30))], flat('#b8402e', .8))
    t.build()
    text('GOOD FOR', c - .025, z + .125, .135, flat('#fff0d0'), BEBAS, -.372, .0, width=.66, rot=a, name='text noink')
    text('ONE DANCE', c + .015, z - .085, .23, flat('#fff0d0'), BEBAS, -.372, .0, width=1.16, rot=a, name='text noink')
    web = G('web noink')
    c = (px(7.5), -.30, pz(74, -.30))
    ends = [(c[0] + 1.05 * math.sin(k * .32), c[1] + .12, c[2] - 1.05 * math.cos(k * .32)) for k in range(6)]
    for e in ends:
        web.rod(c, e, .004, flat('#e8e4f0', .9), 4)
    for r_ in (.35, .55, .75, .92):
        for k in range(5):
            a, b = [tuple(c[n] + (ends[k + j][n] - c[n]) * r_ for n in range(3)) for j in (0, 1)]
            web.wire(a, b, .035, .003, flat('#e8e4f0', .9), 5)
    web.build()
    du, r = G('dust noink'), random.Random(4)
    for _ in range(26):
        a = r.uniform(8, 292)
        du.box(px(a), px(a) + r.uniform(.01, .05), -.44, -.43, pz(145.2, -.44), pz(145.2, -.44) + r.uniform(.006, .02), flat('#b0a498'))
    du.build()
    x, z = px(150), pz(75)
    geo.light('AREA', (x - 3.6, -5.4, z + 4.4), 760, '#ffd9a0', .7, (math.radians(52), 0, math.radians(-32)))
    geo.light('AREA', (x + 6.5, -4.6, z + 1.), 170, '#9a9cff', 1.6, (math.radians(78), 0, math.radians(56)))
    geo.light('SPOT', (x - .6, -5.6, z + 2.4), 420, '#fff0cc', .25, (math.radians(70), 0, math.radians(-6)), spot=44)


def organ_lid(K, i):
    """carried like a tray, 34 units above the ground"""
    x, y, z = X(K.u), D(K.y), 34 / (core.S * core.CT)
    ru, dk = metal('#8a5236', .7, .85, .5), metal('#5a3c36', .7, .6, .6)
    geo.light('AREA', (x - 1.3, y - 2.0, z + 1.7), 150, '#ffcf94', .8, (math.radians(50), 0, math.radians(-32)))      # the lamps over the organ
    W, Dp = .555, .27
    g = G('lid')
    g.box(x - W, x + W, y - Dp, y + Dp, z - .035, z + .035, ru)
    for a, b, c, d in ((-W, W, -Dp - .014, -Dp + .03), (-W, W, Dp - .03, Dp + .014)):
        g.box(x + a, x + b, y + c, y + d, z - .055, z + .052, dk)
    for a in (-W, W):
        g.box(x + a - .02, x + a + .02, y - Dp - .01, y + Dp + .01, z - .055, z + .052, dk)
    for a in (-.42, .42):
        for b in (-.17, .17):
            g.lathe([(.045, 0), (.05, .015), (.035, .035), (0, .04)], x + a, y + b, z + .035, dk, 6)
    g.tube([(x - .13, y - .05, z + .035), (x - .13, y - .05, z + .10), (x + .13, y - .05, z + .10), (x + .13, y - .05, z + .035)], .018, iron(), 8)
    g.tube([(x + W * .2 + .05 * k, y - Dp - .02, z - .06 - .035 * math.sin(k * 1.1) ** 2 - .008 * k) for k in range(9)], .013, flat('#241c20', .6), 6)      # the seal has let go
    g.build()
    text('DO NOT OPEN', x, z - .003, .066, flat('#f0dcb0'), STENCIL, y - Dp - .020, .0, width=.62, name='text sharp')


# ---------------------------------------------------------------------------------------------- the fair
def booth_curtain(K, i):
    """as in kit.props_a4.p_photo_booth, but shut"""
    x, d0, H = X(1390.), D(222.) + .02, 2.10
    a0, a1 = x - .625, x - .022
    side, k = {0: (0, 0.), 1: (-1, .5), 2: (-1, 1.), 3: (1, .5), 4: (1, 1.)}[i]
    u0, v0 = (.24, .40) if side < 0 else (.78, .34)

    def fn(u, v):
        b = k * math.exp(-((u - u0) / .17) ** 2 - ((v - v0) / .13) ** 2)
        drag = k * .5 * math.exp(-((u - u0) / .26) ** 2) * max(0, v - v0)
        return (a0 + (a1 - a0) * u + side * .035 * b, d0 + .035 + .026 * math.sin(u * 34 + .5 * math.sin(v * 3 + u * 5)) * (.4 + .6 * v) * (1 - .8 * b) - .19 * b - .05 * drag,
                H - .17 - (H - .58) * v + .035 * drag)
    geo.light('AREA', (x, d0 - .30, H + .2), 30, '#ffdca0', 1.2, (math.radians(35), 0, 0), size_y=.3)      # the sign above it
    g = G('curtain')
    g.sheet(fn, 90, 26, cloth('#c8422e', '#e07a3a', .07))
    g.build()
    h = G('hem')
    h.sheet(lambda u, v: (lambda q: (q[0], q[1] - .006, q[2]))(fn(u, .95 + .052 * v)), 90, 1, cloth('#8e2a20'))
    h.build()
    p = G('pin')                                                  # a safety pin where the cloth has torn
    q = fn(.60, .70)
    p.tube([(q[0] - .035, q[1] - .02, q[2]), (q[0] + .035, q[1] - .02, q[2] + .006), (q[0] + .04, q[1] - .02, q[2] - .012), (q[0] - .03, q[1] - .02, q[2] - .016)], .0045, chrome(), 5)
    p.build()


def fair_slate(K, i):
    """held up in a shop window, 18 units above the pavement"""
    x, y, z = X(K.u), D(K.y), 18 / (core.S * core.CT)
    w, h = .455, .70
    fr = wood('#b87a48', .4, .5, .3, 1., 'x')
    geo.light('AREA', (x - .5, y - 1.5, z + 1.5), 26, '#ffe0b0', .7, (math.radians(48), 0, math.radians(-18)))      # the shop's own lamp
    g = G('slate')
    g.box(x - w + .04, x + w - .04, y, y + .03, z + .04, z + h - .04, flat('#26343a', .75))
    for a, b, c, d in ((-w, w, 0, .07), (-w, w, h - .07, h), (-w, -w + .07, .02, h - .02), (w - .07, w, .02, h - .02)):
        g.box(x + a, x + b, y - .025, y + .04, z + c, z + d, fr)
    for a in (-w + .035, w - .035):
        for b in (.035, h - .035):
            g.lathe([(0, -.012), (.013, -.008), (.013, 0)], x + a, y - .025, z + b, brass(), 8, 'y')
    g.tube([(x - w + .03, y - .02, z + h - .02), (x - w - .035, y - .03, z + h - .16), (x - w - .02, y - .03, z + .22)], .008, flat('#e8dcc0'), 5)       # a sponge on a string
    g.rbox(x - w - .02, y - .03, z + .12, .085, .05, .10, .2, flat('#e8b84a', .9))
    g.build()
    # what was counted before has only been wiped
    im = Image.new('RGBA', (512, 380), (0, 0, 0, 0))
    dr, r = ImageDraw.Draw(im), random.Random(3)
    for _ in range(26):
        a, b = r.uniform(20, 440), r.uniform(20, 340)
        dr.line((a, b, a + r.uniform(40, 130), b + r.uniform(-16, 16)), fill=(210, 222, 214, 34), width=r.randint(14, 34))
    im = im.filter(ImageFilter.GaussianBlur(7))
    ch = Image.new('L', (512, 380), 0)
    dc = ImageDraw.Draw(ch)

    def stroke(a, b, c, d):
        n = 40
        for q in range(n + 1):
            t = q / n
            dc.ellipse([v + s for v, s in zip((a + (c - a) * t, b + (d - b) * t) * 2, (-9 + r.uniform(-1.5, 1.5),) * 2 + (9 + r.uniform(-1.5, 1.5),) * 2)], fill=255)
    for q in range(2):
        a = 46 + q * 196
        for j in range(4):
            stroke(a + j * 36 + r.uniform(-3, 3), 92 + r.uniform(-8, 8), a + j * 36 + r.uniform(-5, 5), 288 + r.uniform(-8, 8))
        stroke(a - 24, 262, a + 134, 112)
    stroke(452, 88, 448, 292)
    n = np.random.default_rng(2).random((380, 512))
    a = np.asarray(ch, np.float32) / 255 * np.where(n < .16, .35, 1.)
    q = np.asarray(im, np.float32) / 255
    al = q[..., 3] * (1 - a) + a
    c = q[..., :3] * (1 - a[..., None]) + np.array([.98, .97, .90]) * a[..., None]
    p = keep(np.concatenate([c, al[..., None]], -1), 'chalk')
    geo.card(p, x, z + h / 2, 2 * w - .15, h - .15, y=y - .006, rough=.95, glow=.30, name='chalk noink sharp')
    # her fingers over the edge, and the chalk she has not put down
    f, sk = G('fingers'), flat('#c98a62', .6)
    for j in range(4):
        zz = z + .22 + j * .070
        f.tube([(x + w + .05, y - .015, zz - .01), (x + w - .02, y - .055, zz), (x + w - .085 - .008 * (j % 3), y - .050, zz + .006)], [.034, .036, .030], sk, 10)
    f.tube([(x + w + .10, y + .05, z + .20), (x + w + .04, y + .0, z + .33), (x + w + .05, y + .02, z + .46)], [.075, .085, .07], sk, 12)
    f.build()
    q = G('chalkstick')
    q.tube([(x + w - .10, y - .085, z + .505), (x + w + .045, y - .075, z + .58)], .020, flat('#fbf8ee', .9), 8)
    q.build()


def night_barge(K, i):
    """a hull, seven hatches and a wheelhouse, a mile away and dark. The lamps are the script's"""
    x, y, z = X(K.u), D(K.y), 0.
    hu, dk = flat('#3a2c48', .8), flat('#2a2038', .8)
    g = G('barge')
    g.slab(ccw([(x - .86, z + .13), (x - .80, z - .03), (x + .72, z - .03), (x + .90, z + .17), (x + .74, z + .12)]), y - .1, y + .1, hu)
    g.box(x - .80, x + .74, y - .105, y - .1, z + .075, z + .095, flat('#7a5a78', .7))
    for k in range(5):
        a = x - .50 + k * .22
        g.box(a - .09, a + .09, y - .07, y + .07, z + .12, z + .165 + .012 * (k % 2), dk)
    g.box(x + .10, x + .36, y - .07, y + .07, z + .12, z + .33, hu)
    g.box(x + .07, x + .39, y - .09, y + .09, z + .33, z + .36, dk)
    for a in (.13, .22, .30):
        g.box(x + a, x + a + .05, y - .078, y - .07, z + .22, z + .29, flat('#5a5078', .3))
    g.tube([(x - .60, y, z + .12), (x - .60, y, z + .52)], .009, dk, 5)
    g.tube([(x + .30, y, z + .36), (x + .30, y, z + .47)], .022, dk, 8)
    g.wire((x - .60, y, z + .50), (x + .10, y, z + .34), .04, .004, dk)
    for k in range(4):                                            # the captain has been washing
        a = x - .36 + k * .08
        g.box(a, a + .05, y - .004, y + .004, z + .33 - .012 * k - .055 - .02 * (k % 2), z + .385 - .03 * k, flat(['#8a7a9a', '#6a6a92', '#9a7a86', '#74749a'][k], .8))
    g.build()


FLASH = dict(sat=0., tint=0., lift='#070707', gain='#ffffff', contrast=1.20, exposure=1.36, white=4.4, bloom=.5, bloom_at=1.5, paint=.34, brush=.8, ink='#141214', ink_w=.42, ink_a=.72, haze=0.)
BRASS = dict(sat=1.12, tint=.08, lift='#0c0810', gain='#fff8ec', contrast=1.10, exposure=1.0, bloom=.35, bloom_at=1.4, paint=.40, brush=1., ink_w=.55, ink_a=.8, haze=0.)
SHOT = dict(room='int_records', u=320., y=240., cell=(-48, 48, -58, 0), den=6, look=FLASH, cut=True)
THINGS = {
    'strip_l': dict(SHOT, fn=strip_l, frames=4),
    'strip_p': dict(SHOT, fn=strip_p, frames=2),
    'strip_k': dict(SHOT, fn=strip_k, frames=2),
    'strip_j': dict(SHOT, fn=strip_j, frames=2),
    'organ_plate': dict(fn=organ_plate, room='int_records', u=320., y=260., cell=(-156, 156, -156, 6), den=4, look=BRASS, cut=True),
    'organ_lid': dict(fn=organ_lid, room='bw_carousel', u=870., y=262., cell=(-22, 22, -46, -20), den=6),
    'booth_curtain': dict(fn=booth_curtain, room='bw_midway@open', u=1390., y=223., cell=(-26, 8, -60, 0), frames=5, den=4),
    'fair_slate': dict(fn=fair_slate, room='bw_midway@open', u=808., y=214., cell=(-22, 24, -48, -12), den=6),
    'night_barge': dict(fn=night_barge, room='bw_gondola', u=586., y=172., cell=(-32, 32, -22, 8), den=6),
}


# ---------------------------------------------------------------------------------------------- drawn, not photographed: f() -> frames [RGBA 0..255], den, ox, oy
def strip_paper():
    """the strip itself, 106 x 263 units, not quite flat, with a shadow under it. The four pictures come on top"""
    k, m = 4, 9
    W, H = (106 + 2 * m) * k, (263 + 2 * m) * k
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u, v = (xx + .5) / k - m, (yy + .5) / k - m
    bow = lambda x: .9 * np.sin(np.clip(x / 106, 0, 1) * math.pi)      # it still wants to be a roll: both ends curl
    n = cloud((H, W), 30, 31)
    top, low = -.5 + bow(u) * .6 + .10 * (n - .5), 262.2 + bow(u) + u / 106 * .9
    a = np.clip((u - .15 * np.sin(v / 40)) * k + .5, 0, 1) * np.clip((106 - u + .22 * np.sin(v / 31 + 1)) * k + .5, 0, 1) * np.clip((v - top) * k + .5, 0, 1) * np.clip((low - v) * k + .5, 0, 1)
    c = rgb_('#fbf7ea')[None, None] * np.ones((H, W, 1), np.float32)
    s = 1 - .10 * np.clip((v - 246) / 17, 0, 1) ** 2 - .05 * np.clip((16 - v) / 16, 0, 1) ** 2 + .025 * np.exp(-((v - 238) / 7) ** 2) - .05 * (u / 106) ** 3 + .03 * (cloud((H, W), 7, 32, 2) - .5)
    c = c * s[..., None]
    c = c * (1 - .07 * np.clip(cloud((H, W), 220, 33) * 2 - 1.1, 0, 1)[..., None] * np.array([.2, .5, 1.]))      # the bath was not quite fresh
    for i in range(4):                                            # where the pictures lie the emulsion has a dark edge
        y0 = 5 + i * 63
        d = np.maximum(np.maximum(5 - u, u - 101), np.maximum(y0 - v, v - y0 - 58))
        e = np.clip(1 - (d - .1) / (.55 + .4 * n), 0, 1) * (d > -1)
        c = c * (1 - .62 * e[..., None])
    edge = np.clip(1.1 - np.minimum(np.minimum(u, 106 - u), np.minimum(v - top, low - v)), 0, 1)
    c = c * (1 - .22 * edge[..., None])
    im = Image.fromarray((np.concatenate([np.clip(c, 0, 1), a[..., None]], -1) * 255).astype(np.uint8))
    # the machine prints what it is, the attendant stamps the evening
    t = Image.new('L', im.size, 0)
    d = ImageDraw.Draw(t)
    f = ImageFont.truetype(geo.font_path(BEBAS), int(5.0 * k))
    d.text(((5 + m) * k, (254.0 + m) * k), 'FOUR POSES  No. 0412', fill=150, font=f)
    im.paste(Image.new('RGBA', im.size, (70, 60, 74, 255)), (0, 0), t)
    q = Image.new('L', (44 * k, 10 * k), 0)
    d = ImageDraw.Draw(q)
    d.rounded_rectangle((2, 2, 38 * k - 3, 7.4 * k), 1.3 * k, outline=255, width=2)
    d.text((19 * k, 3.9 * k), 'SAT  LATE', fill=255, font=ImageFont.truetype(geo.font_path(STENCIL), int(5.6 * k)), anchor='mm')
    w = (np.asarray(q, np.float32) / 255 * np.clip(.35 + 1.1 * cloud((10 * k, 44 * k), 18, 34), 0, 1) * 215).astype(np.uint8)
    q = Image.fromarray(w).rotate(1.5, Image.BICUBIC, True)
    im.paste(Image.new('RGBA', q.size, (108, 40, 140, 255)), (int((63 + m) * k), int((252.6 + m) * k)), q)
    sh = Image.new('L', im.size, 0)
    sh.paste(im.getchannel('A'), (int(1.6 * k), int(2.6 * k)))
    sh = sh.filter(ImageFilter.GaussianBlur(2.6 * k)).point(lambda z: int(z * .46))
    b = Image.new('RGBA', im.size, (16, 8, 24, 255))
    b.putalpha(sh)
    b.alpha_composite(im)
    return [b], k, m * k, m * k


def strip_gloss():
    """what lies on the pictures: a shine, dust, a hair, a scratch, a finger, a corner that has been bent"""
    k = 4
    W, H = 106 * k, 263 * k
    S_ = 3
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u, v = xx / k, yy / k
    l = np.zeros((H, W), np.float32)                              # light
    q = (v + u * .55)
    l += .15 * np.exp(-((q - 84) / 13) ** 2) + .09 * np.exp(-((q - 113) / 6) ** 2) + .07 * np.exp(-((q - 232) / 15) ** 2)
    cell = np.zeros((H, W), bool)
    for i in range(4):
        cell |= (u > 5) & (u < 101) & (v > 5 + 63 * i) & (v < 63 + 63 * i)
    l *= np.where(cell, 1., .3)
    big = Image.new('L', (W * S_, H * S_), 0)
    d, r = ImageDraw.Draw(big), random.Random(12)
    p = lambda a, b: (a * k * S_, b * k * S_)
    for _ in range(95):                                           # dust
        a, b, t = r.uniform(6, 100), r.uniform(6, 252), r.uniform(.12, .42)
        d.ellipse((*p(a - t, b - t), *p(a + t, b + t)), fill=r.randint(90, 235))
    for a, b, n, tw in ((24, 88, 26, .5), (83, 150, 18, -.8), (62, 21, 12, 1.1), (14, 203, 15, .9), (91, 236, 10, -.6)):      # fluff
        w, pts = r.uniform(0, 6), []
        for _ in range(n):
            pts.append(p(a, b))
            a, b, w = a + math.cos(w) * .8, b + math.sin(w) * .8, w + tw * r.uniform(.0, .5)
        d.line(pts, fill=190, width=int(.26 * k * S_), joint='curve')
    b = 131.                                                      # a scratch right through the third picture and into the fourth
    for a0, a1, y0, y1, f in ((71, 66, 133, 158, 210), (65.6, 60.5, 160, 187, 235), (60.2, 57, 189, 204, 150)):
        d.line((*p(a0, y0), *p(a1, y1)), fill=f, width=int(.32 * k * S_))
    d.line((*p(73.5, 140), *p(70.5, 155)), fill=120, width=int(.2 * k * S_))
    for a0, y0, a1, y1 in ((96, 5, 101, 11), (93.5, 5, 101, 14.5), (98, 7.2, 99.5, 9.5)):      # the corner cracked when it was bent
        d.line((*p(a0, y0), *p(a1, y1)), fill=220, width=int(.3 * k * S_))
    w = np.asarray(big.resize((W, H), Image.LANCZOS), np.float32) / 255
    # the finger: somebody could not wait until it was dry
    cx, cy, an = 20., 118., .5
    x_, y_ = (u - cx) * math.cos(an) + (v - cy) * math.sin(an), -(u - cx) * math.sin(an) + (v - cy) * math.cos(an)
    rr = np.hypot(x_ / 7.2, y_ / 9.6)
    wob = .16 * np.sin(np.arctan2(y_, x_) * 2 + 1.) + .10 * np.sin(np.arctan2(y_, x_) * 3)
    rid = np.clip(np.sin((np.hypot(x_ * 1.15, y_ * .86 + .9) + wob * 3) * 5.2) * 1.4 + .3, 0, 1)
    f = np.clip((1.02 - rr) / .22, 0, 1) * rid * np.clip(.35 + cloud((H, W), 20, 41), 0, 1) * cell
    white = np.clip(l + w + .30 * f, 0, 1)
    stain = .16 * np.clip(cloud((H, W), 180, 42) * 2.2 - 1.45, 0, 1) * cell
    al = white + stain * (1 - white)
    c = (np.array([1., .985, .94]) * white[..., None] + np.array([.42, .26, .10]) * (stain * (1 - white))[..., None]) / np.maximum(al, 1e-4)[..., None]
    return [Image.fromarray((np.clip(np.concatenate([c, al[..., None]], -1), 0, 1) * 255 + .5).astype(np.uint8))], k, 0, 0


def strip_thumb():
    """her hand on the edge of the strip: 0, 0 is five units inside the right edge, beside the picture she means"""
    draw, gen, poses, raster, joints = pens()
    look, den = draw.Look(gen.spec_for('tess_fair')), 6
    x0, y0, x1, y1 = -22., -24., 92., 60.
    cv = raster.Canvas(x0, y0, x1, y1, den=den)
    cv.line_scale = 5.2
    sk, wool = look.skin, look.jmat
    cat, quad, lerp = raster.catmull, raster.seg_quad, lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    w0, dr = (50., 15.), (math.cos(.42), math.sin(.42))
    P = lambda u, v: (w0[0] + dr[0] * u - dr[1] * v, w0[1] + dr[1] * u + dr[0] * v)
    # the sleeve, cut off like a sticker, and its ribbed cuff
    g = cv.group()
    g.fill(g.mask(polys=[cat([P(3, -13), P(10, -15.6), P(21, -17.5), P(33, -17), P(35.5, -8), P(33.5, 2), P(36, 11), P(32, 19), P(20, 18.5), P(9, 16.4), P(3, 13)], True, 6)]), wool, shade=5., hi=1.8)
    for q in ([P(14, -13), P(18, -6), P(17, 1)], [P(24, 15), P(21.5, 8), P(23, 2)], [P(29, -14), P(27, -7)]):
        g.line(cat(q, False, 6), 1.1, wool.shadow, .95)
    g.commit()
    # three fingers go behind the paper
    edge = np.zeros((cv.H, cv.W), np.float32)
    edge[:, int((5.4 - x0) * cv.ppu):] = 1.
    for a, b, r in (((36, 30), (4, 36.5), 5.6), ((36, 22), (2, 27.5), 6.2), ((34, 13), (2, 17.5), 6.4)):
        g = cv.group()
        g.fill(g.mask(polys=[quad(a, b, r + .8, r)], circles=[(*a, r + .8), (*b, r)]) * edge, sk, shade=2.4, hi=1.1)
        c = lerp(a, b, .55)
        g.line([(c[0] - .6, c[1] - r * .75), (c[0] + .4, c[1] - r * .2)], .9, sk.shadow, .9)
        g.commit()
    g = cv.group()                                                # the back of the hand
    g.fill(g.mask(polys=[cat([(19, -9), (31, -14.5), (44, -9), (58, 4), (60, 22), (50, 33), (39, 37.5), (31, 33), (27, 20), (21, 8)], True, 6)]), sk, shade=4.2, hi=1.6)
    for q in ([(33.5, 16), (37, 15), (39.5, 16.4)], [(34, 25), (37.6, 24.4), (40, 25.6)], [(48, 2), (45, 9), (45.5, 15)]):
        g.line(cat(q, False, 6), 1., sk.shadow, .85)
    g.commit()
    g = cv.group()
    cu = cat([P(-1, -13.5), P(9, -15.5), P(11, -5), P(11, 6), P(9, 16.5), P(-1, 14.5), P(.8, 5), P(.8, -4)], True, 6)
    g.fill(g.mask(polys=[cu]), wool.darker(.10), shade=2.6, hi=1.2)
    for v in range(-12, 15, 3):
        g.line([P(.6, v * .95), P(10.2, v * 1.08)], .8, wool.shadow, .8)
    g.commit()
    # the thumb
    g = cv.group(occlude=.30, occ_tx=6.)
    th = cat([(33, -10), (22, -12.6), (12, -9.6), (3, -9.4), (-7, -9.2), (-14.2, -6.2), (-17.2, .2), (-14.4, 6.2), (-7, 8.0), (3, 7.4), (13, 8.2), (22, 11.5), (31, 12)], True, 7)
    g.fill(g.mask(polys=[th]), sk, shade=2.8, hi=1.2)
    nail = g.mask(ellipses=[(-10.2, -1.4, 5.4, 4.5, -.12)])
    M = raster.Mat
    g.fill(nail, M(raster.light_of(sk.base, .75), raster.light_of(sk.base, .2), raster.light_of(sk.base, 1.)), shade=1.0, hi=.8)
    g.line(cat([(-6.4, -5.4), (-4.7, -1.7), (-6.2, 2.4), (-9.6, 3.6)], False, 8), 1.0, sk.shadow, 1.)
    g.line(cat([(-9.6, 3.4), (-13.8, 2.0), (-15.8, -.6), (-14.4, -4.2), (-10.2, -6.1), (-6.6, -5.5)], False, 8), .8, sk.shadow, .9)
    g.line([(-13.4, -3.2), (-11.6, -4.3)], 1.3, (255, 246, 236), .9)
    for q in ([(4.4, -7.4), (5.6, -3.4), (4.8, 0.)], [(7.0, -7.2), (8.0, -4.4), (7.6, -2.)]):
        g.line(cat(q, False, 6), 1., sk.shadow, .95)
    # a plaster: she has been at the wheel's fuse box
    ba = g.mask(polys=[[(14, -14), (22, -15), (24.5, 14), (16.5, 13)]]) * (g.img_a > .5)
    g.fill(ba, M((238, 200, 160), (206, 160, 122), (250, 226, 196)), shade=2., hi=.9)
    g.line([(14.2, -10.6), (16.6, 9.4)], .8, (150, 96, 74), .9), g.line([(22.1, -13.2), (24.2, 11.4)], .8, (150, 96, 74), .9)
    for q in range(5):
        g.dot(18.2 + .35 * q + (q % 2) * 1.5, -7.6 + q * 3.7, .55, (190, 140, 108), clip_to_group=True)
    g.commit()
    cv.finish(outline_tx=den * .95, rim_tx=den * .4)
    return [cv.downsample()], den, -x0 * den, -y0 * den


def _arm(who, sh, lap, to, hand, bones=(11., 10.), n=8):
    """a whole arm for every step of the way from the lap to the walrus: the sleeve folds anew each time"""
    draw, gen, poses, raster, joints = pens()
    spec, den, pics = gen.spec_for(who), 6, []
    x0, x1 = min(sh[0], to[0], lap[0]) - 13., max(sh[0], to[0], lap[0]) + 13.
    y0, y1 = -42., -4.
    f = 1. if to[0] > sh[0] else -1.
    for i in range(n):
        t = (i + 1) / n
        t = t * t * (3 - 2 * t)
        h = (lap[0] + (to[0] - lap[0]) * t, lap[1] + (to[1] - lap[1]) * t - 5.5 * math.sin(math.pi * t))
        a, b = bones
        dx, dy = h[0] - sh[0], h[1] - sh[1]
        w = max(math.hypot(dx, dy) - 2., 1.)                      # the wrist is two units short of the hand
        w = min(w, a + b - .3)
        q = math.atan2(dy, dx)
        g = math.acos(max(-1, min(1, (a * a + w * w - b * b) / (2 * a * w))))
        el = (sh[0] + a * math.cos(q + f * g), sh[1] + a * math.sin(q + f * g))
        wr = (sh[0] + w * math.cos(q), sh[1] + w * math.sin(q))
        cv = raster.Canvas(x0, y0, x1, y1, den=den)
        cv.line_scale = 2.6
        look, s = draw.Look(spec), joints.solve(poses.Rx(), joints.body_for(spec))
        s.sh_n, s.elb_n, s.wr_n = sh, el, wr
        e = math.atan2(wr[1] - el[1], wr[0] - el[0])
        if t > .6:                                                # the hand comes down on top of it
            e += f * .55 * (t - .6) / .4
        s.fist_n = (wr[0] + 2.2 * math.cos(e), wr[1] + 2.2 * math.sin(e))
        s.pose = dict(s.pose, hand_n=hand if t > .3 else 'relax')
        draw.Frame(cv, look, s, {}).arm('n')
        cv.finish(outline_tx=den * .62, rim_tx=den * .3)
        pics.append(cv.downsample())
    return pics, den, -x0 * den, -y0 * den


def arm_his():
    return _arm('nico', (-22.4, -29.6), (-15.5, -13.5), (.5, -20.2), 'open')


def arm_hers():
    return _arm('tess_fair', (24.6, -29.2), (16.5, -13.5), (-.6, -22.3), 'open')


def arm_cloth():
    return _arm('tess_fair', (12.6, -30.4), (8.5, -14.), (-6.6, -24.4), 'open')


def wheel_two():
    """the two of them at the top of the wheel, from the sea: seven units high, dark before the light of the cabin. 0 two people .. 4 one shape"""
    den, up, k = 8, 4, .20
    a, b = figure('sea_nico', 'nico', den=10., expr='tender', tilt=4.), figure('sea_tess', 'tess_fair', den=10., expr='tender', tilt=4.)
    pics = []
    for i in range(5):
        t = i / 4
        t = t * t * (3 - 2 * t)
        im = Image.new('L', (22 * den * up, 12 * den * up), 0)
        for (p, box, head), f in ((a, 1), (b, -1)):
            q = Image.open(p).getchannel('A')
            q = q.resize((int((box[2] - box[0]) * k * den * up), int((box[3] - box[1]) * k * den * up)), Image.LANCZOS)
            hx = (head[0] - box[0]) * k * den * up
            if f < 0:
                q, hx = q.transpose(Image.FLIP_LEFT_RIGHT), q.width - hx
            q = q.rotate(-f * 9 * t, Image.BICUBIC, center=(hx, q.height))
            x = 11 * den * up - f * (3.7 + (1.7 - 3.7) * t) * den * up - hx
            im.paste(255, (int(x), int(11.4 * den * up - q.height)), q)
        m = np.asarray(im.resize((22 * den, 12 * den), Image.LANCZOS), np.float32) / 255
        rim = np.clip(m - soft(np.roll(m, 1, 0), 1.), 0, 1)
        c = rgb_('#1c1226') * (1 - rim[..., None]) + rgb_('#a8603a') * rim[..., None]
        m[int(11.0 * den):] = 0
        pics.append(Image.fromarray((np.concatenate([c, m[..., None]], -1) * 255).astype(np.uint8)))
    return pics, den, 11 * den, 11 * den


DRAWN = dict(strip_paper=strip_paper, strip_gloss=strip_gloss, strip_thumb=strip_thumb, arm_his=arm_his, arm_hers=arm_hers, arm_cloth=arm_cloth, wheel_two=wheel_two)


def main():
    final, names = '--final' in sys.argv, [a for a in sys.argv[1:] if not a.startswith('-')]
    folder, rows = os.path.join(out.BG, '_things'), []
    for name, fn in DRAWN.items():
        if names and name not in names:
            continue
        pics, den, ox, oy = fn()
        al = np.max([np.asarray(p.getchannel('A')) for p in pics], 0) > 2
        ys, xs = np.where(al)
        x0, x1, y0, y1 = max(xs.min() - 1, 0), min(xs.max() + 2, al.shape[1]), max(ys.min() - 1, 0), min(ys.max() + 2, al.shape[0])
        pics = [p.crop((x0, y0, x1, y1)) for p in pics]
        sheet = Image.new('RGBA', ((x1 - x0) * len(pics), y1 - y0), (0, 0, 0, 0))
        for i, p in enumerate(pics):
            sheet.paste(p, (i * (x1 - x0), 0))
        if final:
            size = out.save(sheet, os.path.join(folder, name + '.webp'))
            with open(os.path.join(folder, 'things.json'), 'a+') as fh:
                fcntl.flock(fh, fcntl.LOCK_EX)
                fh.seek(0)
                every = json.loads(fh.read() or '{}')
                every[name] = dict(w=int(x1 - x0), h=int(y1 - y0), ox=round(float(ox - x0), 2), oy=round(float(oy - y0), 2), den=den, frames=len(pics))
                fh.seek(0)
                fh.truncate()
                fh.write('{\n' + ',\n'.join(f' {json.dumps(k)}: {json.dumps(every[k])}' for k in sorted(every)) + '\n}\n')
            print(name, sheet.size, len(pics), 'frames', f'{(size or 0) / 1024:.0f} KB')
        bg = Image.new('RGBA', sheet.size, (112, 100, 140, 255))
        bg.alpha_composite(sheet)
        rows.append(bg.convert('RGB'))
        bg.convert('RGB').save(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'out', f'thing_date_{name}.png'))
        print(name, sheet.size, flush=True)


if __name__ == '__main__':
    main()
