"""What the game moves about: birds, traffic and trains (LIFE). make.py life paints them once, room_life.gd sets them in motion.

    K.add_life('pigeons', x=376, y=229, count=4)                                                 # pigeon2: they peck, look round, fly off
    K.add_life('pigeons', x=600, y=232, count=3, file='../_life/gull2.webp')                     # gulls at the harbour; crow2.webp the same way
    K.add_life('birds', y=[10, 60], rate=.06, tint='#ffe8d8')                                    # bird2: far away in the sky
    K.add_life('traffic', y=352, files=['../_life/car2_a.webp', '../_life/car2_taxi.webp'], density=3, lights=True, rate=.1)
    K.add_life('train', y=120, file='../_life/train2_el.webp', density=3, interval=[24, 44], parallax=.6)

y is the lower edge of the picture: the feet of a bird stand 1 unit above it, the wheels of a car 3, those of a train 1 to 2.
The game mirrors what travels to the left, so its lettering reads backwards; the pictures ending in _l were made for that direction
(car2_taxi_l, car2_van_l, train2_el_l, train2_freight_l: never mirror them). car2_a to car2_d and all birds carry no words.
No street of the game has a lane for the cars or a place for the crow at the moment, so their pictures are not in _life: a room
that wants one paints it first (make.py life car2_a --final). unit_tests names every picture in _life that no room shows.

The same birds as parts of a set:
    bird(K, 'gull', 320, 96, d=.2, pose='cry')          # a still one: feet on screen line 96, .2 m behind the wall plane
    flock(K, 'pigeon', 200, 330, 84, n=5, d=-.1)        # a row on a ledge, a wire, a sign
    alive(K, 'crow1', 'crow', 436, 90, d=.8)            # looks round and pecks now and then (K.anim), never flies off

Birds are modelled in screen units (a forward, b away from the viewer, z up), so every number can be read off the picture.
"""
import math

from PIL import Image, ImageDraw, ImageFilter

from scn.all import *
from . import art2d, vehicles as vh
from .arch import R


# ================================================================================================= modelling
def _curve(pts, n=4):
    """soft curve through points of any number of values, n steps from one to the next"""
    out = []
    for i in range(len(pts) - 1):
        p = [pts[min(max(i + k, 0), len(pts) - 1)] for k in (-1, 0, 1, 2)]
        for t in (k / n for k in range(n)):
            out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(*p)))
    return out + [tuple(pts[-1])]


def _hull(g, rings, mat, n=16):
    """round body through rings [(a, z, half height, half width)]; mat = material or f(share of the length, degrees from the top)"""
    b, last = len(g.v), len(rings) - 1
    for i, (a, z, h, w) in enumerate(rings):
        t = (Vector(rings[min(i + 1, last)][:2]) - Vector(rings[max(i - 1, 0)][:2])).normalized()
        for q in (2 * math.pi * k / n for k in range(n)):
            g.v.append((a - t.y * h * math.cos(q), -w * math.sin(q), z + t.x * h * math.cos(q)))
    for i in range(last):
        for k in range(n):
            o, k2 = (k + .5) * 360 / n, (k + 1) % n
            g.face((b + i * n + k, b + i * n + k2, b + i * n + n + k2, b + i * n + n + k), mat((i + .5) / last, min(o, 360 - o)) if callable(mat) else mat, True)
    for t, ks in ((0, [b + k for k in reversed(range(n))]), (1, [b + last * n + k for k in range(n)])):
        g.face(ks, mat(t, 90) if callable(mat) else mat)


def _skin(g, fn, nu, nv, mat):
    """curved sheet fn(u, v); mat = material or f(u, v)"""
    b = len(g.v)
    g.v += [tuple(fn(i / nu, j / nv)) for j in range(nv + 1) for i in range(nu + 1)]
    for j in range(nv):
        for i in range(nu):
            q = b + j * (nu + 1) + i
            g.face((q, q + 1, q + nu + 2, q + nu + 1), mat((i + .5) / nu, (j + .5) / nv) if callable(mat) else mat, True)


@mats.cached
def _line(both=False, c='#1a1020'):
    """drawn line: of a shell a little larger than the thing only the far inside is seen, which leaves a dark edge all round it"""
    s = mats.Sh('line')
    e, t, m = s.n('ShaderNodeEmission', {'Color': lin(c), 'Strength': 1.}), s.n('ShaderNodeBsdfTransparent'), s.n('ShaderNodeMixShader', {'Fac': 1.})
    if not both:
        s.t.links.new(s.geo().outputs['Backfacing'], m.inputs[0])
    for a, b in ((t.outputs[0], m.inputs[1]), (e.outputs[0], m.inputs[2]), (m.outputs[0], s.out.inputs[0])):
        s.t.links.new(a, b)
    s.m.cycles.emission_sampling = 'NONE'
    return s.m


def _outline(ob, w):
    """the drawn line round an object made of closed bodies, w metres wide"""
    me = ob.data
    g = G(ob.name.split('.')[0] + ' line flat')
    g.v = [tuple(v.co + v.normal * w) for v in me.vertices]
    for q in me.polygons:
        g.face(q.vertices, _line(), True)
    o = g.build()
    o.visible_diffuse = o.visible_glossy = o.visible_shadow = False
    return o


def _map(g, n0, at=(0., 0., 0.), tilt=0., roll=0., yaw=0., k=1., f=1):
    """turns what was added since n0 about its own origin (roll: near side down, tilt: nose up, yaw: nose into the picture), scales and moves it"""
    cr, sr, ct, st, cy, sy = [fn(math.radians(q)) for q in (roll, tilt, yaw) for fn in (math.cos, math.sin)]
    out = []
    for a, b, z in g.v[n0:]:
        b, z = b * cr - z * sr, z * cr + b * sr
        a, z = a * ct - z * st, z * ct + a * st
        a, b = a * cy - b * sy, b * cy + a * sy
        out.append((at[0] + f * a * k, at[1] + b * k, at[2] + z * k))
    g.v[n0:] = out
    if f < 0:
        g.f = [tuple(reversed(q)) for q in g.f]


# ================================================================================================= birds
# body: rings along the spine (a, z, half height, half width) from the tail to the breast, 0, 0 = the hips
# fold: closed wing from the shoulder to the tip (a, lower edge, upper edge); wing: open wing from the shoulder to the tip, evenly
# spaced (front edge, width); span: arm, hand; stand: for the frames 0 to 3 (body nose up, head a, head z, head nose up); air: head in flight
def _pigeon_fold(a, v):
    x = a - 1.1 * v
    return 'tip' if a < -3.7 else 'bar' if v < .78 and (-1.7 < x < -.85 or -3.4 < x < -2.55) else 'edge' if v < .14 else 'wing'


def _pigeon_open(u, v, top):
    if not top:
        return 'tip' if v > .84 or u > .88 else 'under'
    return 'tip' if v > .78 or u > .90 else 'bar' if v < .62 and (.44 < u < .57 or .70 < u < .83) else 'wing'


def _gull_fold(a, v):
    return 'spot' if -7.0 < a < -6.4 or -9.0 < a < -8.4 else 'tip' if a < -5.4 else 'spot' if a < -4.7 or v < .13 else 'wing'


def _gull_open(u, v, top):
    if v > .97 or .84 < v < .88 and .2 < u < .8:
        return 'spot'
    return 'tip' if v > .76 else 'spot' if u > .84 or not top else 'wing'


def _crow_fold(a, v):
    return 'tip' if a < -4.6 else 'edge' if v < .12 or int((v + a * .05) * 5) % 2 and a < .6 else 'wing'


def _crow_open(u, v, top):
    return 'edge' if v > .66 or u > .62 and int(v * 14) % 2 else 'wing' if top else 'under'


BIRDS = dict(
    pigeon=dict(
        size=.90, hip=4.1, head=1.55, neck=(1.75, 1.2), eye=(.42, .22, .60, .34), leg=(2.4, .30), roll=20, climb=16, air=(5.5, 1.7, 2), up=7.2,
        body=[(-4.4, .40, .35, .6), (-3.4, .25, 1.15, 1.2), (-1.7, .0, 2.0, 1.85), (.3, -.10, 2.45, 2.15), (2.0, .15, 2.35, 2.05), (3.2, .75, 1.85, 1.6)],
        tail=[(-3.4, .35, .75, .9), (-5.0, .10, .50, 1.25), (-6.3, -.15, .36, 1.45), (-7.3, -.30, .20, 1.4)],
        fold=[(2.9, .4, 1.0), (2.1, -.8, 1.85), (.6, -1.35, 2.25), (-1.2, -1.15, 2.05), (-3.0, -.55, 1.45), (-4.6, .0, .85), (-6.2, .10, .30)],
        wing=[(.0, 4.6), (.9, 4.8), (1.4, 4.4), (.7, 3.4), (-.7, 2.0), (-2.6, .3)], span=(4.4, 6.0),
        stand=[(24, 4.5, 9.3, 0), (24, 3.0, 9.8, 4), (-22, 5.9, 2.2, -58), (-4, 6.0, 5.6, -20)],
        fold_c=_pigeon_fold, open_c=_pigeon_open, beak='seed', prey='crumb',
        c=dict(back='#a9afc0', side='#9ba1b6', belly='#b4b0c2', rump='#e8e6ea', neck='#8a5a9c', neck2='#2f9478', head='#5c6a86', wing='#c6cad6', bar='#34324a', tip='#565a74', edge='#8a8fa6',
               under='#f0eef0', beak='#4a4258', cere='#f6f0ea', iris='#ff8a2a', leg='#f0604e')),
    gull=dict(
        size=.95, hip=6.0, head=2.05, neck=(2.3, 1.75), eye=(.50, .42, .76, .38), leg=(3.4, .36), roll=20, climb=12, air=(8.0, 1.8, 0), up=13.2,
        body=[(-6.4, .6, .45, .7), (-5.0, .40, 1.45, 1.5), (-2.6, .1, 2.6, 2.4), (.4, -.1, 3.15, 2.8), (2.9, .2, 2.95, 2.6), (4.5, 1.0, 2.35, 2.0)],
        tail=[(-5.0, .5, .9, 1.1), (-7.0, .25, .60, 1.6), (-8.6, .05, .42, 1.9), (-9.6, .0, .25, 1.8)],
        fold=[(4.2, .7, 1.5), (3.1, -.7, 2.5), (.9, -1.5, 2.95), (-1.8, -1.25, 2.65), (-4.6, -.35, 1.85), (-7.4, .35, 1.15), (-10.6, .65, .85)],
        wing=[(.0, 4.4), (1.3, 4.5), (2.0, 4.0), (1.2, 3.1), (-.9, 2.0), (-4.2, .4)], span=(6.6, 9.4),
        stand=[(14, 7.0, 12.4, -4), (14, 5.4, 13.2, 14), (-26, 9.0, 3.4, -52), (-6, 9.2, 7.4, -16)],
        fold_c=_gull_fold, open_c=_gull_open, beak='hook', prey='fry', gape=(1, 30), brow=True,
        c=dict(back='#aab4c6', side='#fbf7f2', belly='#ece6ea', rump='#fbf7f2', neck='#fbf7f2', neck2='#fbf7f2', head='#fffbf4', wing='#97a3ba', tip='#2a2838', edge='#8792aa', spot='#fbf7f2',
               under='#f4f0ee', beak='#f6b22c', cere='#e0402e', iris='#f8e27a', leg='#f0907a', brow='#4c4658')),
    crow=dict(
        size=.92, hip=5.0, head=1.95, neck=(2.05, 1.6), eye=(.52, .34, .42, .25), leg=(3.0, .34), roll=20, climb=14, air=(6.4, 1.6, 0), up=9.2, rough=.42, spec=.55,
        body=[(-5.4, .5, .45, .7), (-4.2, .35, 1.4, 1.4), (-2.1, .05, 2.3, 2.15), (.4, -.05, 2.8, 2.45), (2.5, .25, 2.6, 2.25), (3.9, 1.0, 2.1, 1.8)],
        tail=[(-4.2, .5, .85, 1.1), (-6.2, .2, .60, 1.6), (-8.0, -.05, .45, 1.9), (-9.2, -.2, .28, 1.8)],
        fold=[(3.5, .6, 1.3), (2.6, -.7, 2.2), (.8, -1.4, 2.6), (-1.4, -1.2, 2.35), (-3.6, -.5, 1.7), (-5.6, .0, 1.1), (-7.6, .15, .5)],
        wing=[(.0, 4.8), (.9, 5.0), (1.3, 5.0), (1.1, 4.6), (.6, 4.2), (.1, 3.6)], span=(4.8, 4.6), fingers=5,
        stand=[(20, 6.0, 10.9, -4), (22, 4.3, 11.6, 16), (-24, 7.6, 3.0, -54), (-4, 7.8, 6.6, -14)],
        fold_c=_crow_fold, open_c=_crow_open, beak='pick', prey='nut',
        c=dict(back='#3a3b5a', side='#30304a', belly='#2a283e', rump='#34355a', neck='#383a5a', neck2='#2f2f4a', head='#393c60', wing='#474b78', tip='#24223a', edge='#2d2d4a',
               under='#2f2d48', beak='#5c5a74', cere='#5c5a74', iris='#f0b870', leg='#4c4a62')))
BIRDS['far'] = dict(BIRDS['gull'], size=.40, roll=24, climb=4, up=9., beak='plain', prey=None, gape=None, brow=False, eye=None, legs=False, wing=[(.0, 4.8), (1.5, 5.0), (2.2, 4.6), (1.2, 3.6), (-.9, 2.4), (-4.2, .5)],
                    ink=False, c=dict(dict.fromkeys(BIRDS['gull']['c'], '#f8f5f6'), wing='#efedf4', tip='#b9b6cc', under='#dcd9e8', belly='#d8d4e4', beak='#e6cfa8'))
POSES = dict(stand=0, look=1, cry=1, peck=2, eat=3, up=4, glide=5, down=6, lift=7)
FLAP = {4: (64, 80, 1., -.8, .35), 5: (8, 2, 1., .4, 1.), 6: (-26, -48, .97, 1.2, .8), 7: (30, -30, .84, -1.6, 1.)}   # arm and hand up (degrees), length, how far the
LINE = .32                                                                                                  # tip is swept forward, share of the roll; line round a bird


def _spread(g, e, q, M, i, sd):
    """open wing of flap frame i; sd = -1 near, 1 far"""
    t1, t2, ln, sw, _ = FLAP[i]
    cs, (arm, hand) = _curve(q['wing'], 4), q['span']
    n = len(cs) - 1
    pts, (b, z), L = [], (1.0, 1.5), (arm + hand) * ln
    for j in range(n + 1):
        v = j / n
        f = min(max((v * (arm + hand) / arm - .72) / .56, 0), 1)
        t = math.radians(t1 + (t2 - t1) * f * f * (3 - 2 * f))
        if j:
            b, z = b + math.cos(t) * L / n, z + math.sin(t) * L / n
        pts.append((b, z, t))
    for top, w in ((True, 0), (False, 0), (None, LINE)):                  # upper side, lower side, and between them the line that shows round the edge
        if w and not q.get('ink', True):
            continue

        def fn(u, v):
            (lead, wide), (b, z, t) = cs[round(v * n)], pts[round(v * n)]
            o = (.10 if top else 0. if w else -.10) + .13 * wide * math.sin(math.pi * u ** .7)
            tooth = 1 + (.10 if v > .45 else .04) * (round(v * n) % 2 - .5) * u
            out_ = w if v > .999 and not q.get('fingers') else 0.
            return 2.2 + lead + sw * v * v + w - (wide * tooth + 2 * w) * u, sd * (b - math.sin(t) * o + math.cos(t) * out_), z + math.cos(t) * o + math.sin(t) * out_
        _skin(e if w else g, fn, 9, n, _line(True) if w else lambda u, v: M[q['open_c'](u, v, top)])
    for k in range(q.get('fingers', 0)):                                 # separate feathers at the end of the hand
        (b, z, t), m = pts[-1], q['fingers'] - 1
        fan, wide, l_ = 24 - 58 * k / m, cs[-1][1] / (m + 1) * 1.05, 3.6 - .32 * abs(k - 1.2) ** 1.4
        a = 2.2 + cs[-1][0] + sw - cs[-1][1] * (k + .3) / (m + 1)
        s_, c_ = math.sin(math.radians(fan)), math.cos(math.radians(fan))
        for x, w, o_ in ((g, 0., .03), (e, LINE, 0.)):
            p = [(a + o * (wide * .5 + w) + (l * l_ + w) * s_, sd * (b + (l * l_ + w) * c_ * math.cos(t) - o_), z + (l * l_ + w) * c_ * math.sin(t)) for o, l in ((1, -.1), (.8, .7), (0, 1), (-.8, .72), (-1, -.1))]
            x.poly(p, _line(True) if w else M['edge' if k % 2 else 'tip'])


def _beak(g, s, q, M, r, gape):
    """beak at the front of a head of radius r, which is centred at 0"""
    kind, up, lo = q['beak'], math.radians(gape * .4), -math.radians(gape * .6)
    turn = lambda pts, t: [(r * .7 + (a - r * .7) * math.cos(t) - z * math.sin(t), b, z * math.cos(t) + (a - r * .7) * math.sin(t)) for a, b, z in pts]
    if kind == 'seed':
        g.tube([(r * .75, 0, -.12), (r + .55, 0, -.22), (r + 1.45, 0, -.62)], [.56, .42, .16], M['beak'], 9)
        s.ball(r + .22, -.12, .20, .36, M['cere'], 9, rz=.26)
    elif kind == 'hook':
        g.tube(turn([(r * .7, 0, .10), (r + .9, 0, .16), (r + 2.0, 0, .10), (r + 2.75, 0, -.22), (r + 2.95, 0, -.72)], up), [.86, .74, .62, .44, .10], M['beak'], 10)
        g.tube(turn([(r * .7, 0, -.40), (r + .9, 0, -.50), (r + 1.8, 0, -.58), (r + 2.4, 0, -.52)], lo), [.62, .50, .46, .14], M['beak'], 10)
        p = turn([(r + 1.75, -.40, -.62)], lo)[0]
        s.ball(*p, .30, M['cere'], 9)
        if gape:
            g.slab([(r * .7, -.3), (r + 1.5, -.95), (r + 1.4, .55), (r * .7, .35)], -.12, .12, flat('#c8323a', .6))
    elif kind == 'pick':
        g.tube(turn([(r * .6, 0, .14), (r + .7, 0, .16), (r + 1.9, 0, .02), (r + 2.9, 0, -.62)], up), [.98, .84, .56, .10], M['beak'], 10)
        g.tube(turn([(r * .6, 0, -.42), (r + .8, 0, -.50), (r + 2.3, 0, -.62)], lo), [.62, .44, .12], M['tip'], 10)
    else:
        g.tube([(r * .7, 0, 0), (r + 1.9, 0, -.3)], [.7, .15], M['beak'], 8)


def _prey(g, q, a, z, held):
    """what it has found: a crumb, a French fry somebody did not mean to share, a brass nut from the ironworks"""
    if q['prey'] == 'crumb':
        g.ball(a + .1, -.3, z, .42, flat('#f2dcae', .8), 7)
    elif q['prey'] == 'fry':
        g.tube([(a - .7, -.75, z + 1.5), (a + .5, -.75, z - 2.3)] if held else [(a - 1.7, -1.1, .36), (a + 1.9, -.7, .36)], .44, flat('#fff3b4', .7), 4)
    elif q['prey'] == 'nut':
        n = len(g.v)
        g.lathe([(0, -.32), (.95, -.32), (.95, .32), (0, .32)], 0, 0, 0, flat('#ffc64a', .25, .8), 6, 'y', False)
        g.lathe([(0, -.35), (.40, -.35), (.40, -.30)], 0, 0, 0, flat('#5a3a1e', .8), 8, 'y', False)
        _map(g, n, (a + .1, -.3, z), tilt=20)


def _model(kind, i, g, s, e):
    """one of the 8 poses in units: feet at the origin, looking along +a. g takes the body, s small sharp parts, e the lines round its wings"""
    q = BIRDS[kind]
    M = {k: flat(c, q.get('rough', .75), q.get('spec', .25)) for k, c in q['c'].items()}
    fly, r = i >= 4, q['head']
    nose, ha, hz, ht = (0, *q['air']) if fly else q['stand'][i]
    hip = 0. if fly else q['hip']
    c_, s_ = math.cos(math.radians(nose)), math.sin(math.radians(nose))
    ring = [(a * c_ - z * s_, a * s_ + z * c_ + hip, h, w) for a, z, h, w in q['body']]
    # body and neck in one piece, the head sits on its end
    p, d = Vector(ring[-1][:2]), (Vector(ring[-1][:2]) - Vector(ring[-2][:2])).normalized()
    h = Vector((ha, hz))
    m = p + d * (h - p).length * .45
    for t in (.30, .55, .78, 1.):
        x, w = p * (1 - t) ** 2 + m * 2 * t * (1 - t) + h * t * t, q['neck'][0] + (q['neck'][1] - q['neck'][0]) * t
        ring.append((x.x, x.y, w, w * .94))
    ring, nb = _curve(ring, 3), len(q['body'])

    def coat_(t, o):
        t *= nb + 3
        if t > nb + 2.1:
            return M['head']
        if t > nb - .4:
            return M['neck2' if t > nb + .75 else 'neck']
        return M['rump' if t < 1.1 and o < 100 else 'back' if o < 62 and t < nb - 1.2 else 'belly' if o > 128 else 'side']
    _hull(g, ring, coat_)
    # tail and wings
    n = len(g.v)
    fan = 1.9 if fly else 1.
    _hull(g, _curve([(a, z, hh, w * (1 + (fan - 1) * k / 3)) for k, (a, z, hh, w) in enumerate(q['tail'])], 3), lambda t, o: M['tip' if kind != 'gull' and t > .74 else 'rump'], 14)
    if fly:
        for sd in (-1, 1):
            _spread(g, e, q, M, i, sd)
        if q.get('legs', True):
            for sd in (-1, 1):
                g.tube([(-1.6, sd * .7, -1.6), (-4.2, sd * .7, -1.5), (-5.6, sd * .7, -1.9)], [.34, .28, .2], M['leg'], 6)
    else:
        cs = _curve(q['fold'], 5)
        for sd, w_ in ((-1, 0), (1, 0), (-1, LINE), (1, LINE)):
            def fn(u, v):
                a, lo, hi = cs[round(u * (len(cs) - 1))]
                a, lo, hi = a + w_ * (1 - 2 * u), lo - w_, hi + w_
                z = lo + (hi - lo) * v
                k = next((k for k in range(1, len(q['body'])) if a <= q['body'][k][0]), len(q['body']) - 1)
                (a0, z0, h0, w0), (a1, z1, h1, w1) = q['body'][k - 1], q['body'][k]
                t = min(max((a - a0) / (a1 - a0), 0), 1)
                zc, hh, w = z0 + (z1 - z0) * t, h0 + (h1 - h0) * t, w0 + (w1 - w0) * t
                return a, sd * (w * math.sqrt(max(.08, 1 - ((z - zc) / hh / 1.12) ** 2)) + (.12 if w_ else .24) + .34 * max(math.sin(math.pi * v), 0) ** .6), z
            _skin(e if w_ else g, fn, len(cs) - 1, 9, _line(True) if w_ else lambda u, v: M[q['fold_c'](cs[int(u * (len(cs) - 1))][0], v)])
        for x, k in ((g, n), (e, 0)):
            _map(x, k, (0, 0, hip), tilt=nose)
        l_, w = q['leg']
        for a, b in ((-.55, -1.0), (.85, 1.0)):
            g.tube([(a * .6, b, l_ + 1.4), (a, b, l_ - .2), (a + .1, b, .3)], [w * 1.9, w, w], M['leg'], 7)
            for da, db in ((1.5, -.7), (1.8, .1), (1.4, .8), (-.8, 0)):
                g.tube([(a + .1, b, .34), (a + da * w / .30, b + db, .18)], [w * .8, w * .6], M['leg'], 5)
    # head
    n, o = len(g.v), len(s.v)
    g.ball(0, 0, 0, r * 1.05, M['head'], 18, rz=r * .95, ry=r * .92)
    fr, wide = q.get('gape') or (9, 0)
    _beak(g, s, q, M, r, wide if i == fr else 0)
    if q['eye']:
        a, z, ey, pu = q['eye']
        b = -r * .92 * math.sqrt(1 - (a / r / 1.05) ** 2 - (z / r / .95) ** 2)
        s.lathe([(0, -.04), (ey + .17, -.02), (ey + .17, .3)], a, b, z, _line(True), 16, 'y')
        s.lathe([(0, -.16), (ey * .7, -.13), (ey, -.05)], a, b, z, M['iris'], 16, 'y')
        s.lathe([(0, -.26), (pu * .8, -.23), (pu, -.12), (pu, .1)], a + .05, b, z, flat('#17121e', .3), 12, 'y')
        s.ball(a - .10, b - .27, z + .15, .11, emit('#ffffff', 1.2, 1.2), 6)
        if q.get('brow'):                                                # it knows exactly what you have in your bag
            s.tube([(a - 1.05, b - .02, z + .98), (a + .1, b - .22, z + .62), (a + 1.15, b + .10, z + .16)], [.14, .30, .24], M['brow'], 6)
    if q['prey'] and (i == 3 or fly and q['prey'] != 'crumb'):
        _prey(g, q, r + (1.2 if q['prey'] == 'crumb' else 2.2), -.55, True)
    _map(g, n, (ha, 0, hz), tilt=ht)
    _map(s, o, (ha, 0, hz), tilt=ht)
    if q['prey'] and i == 2:
        _prey(g, q, ha + (r + 2.2) * math.cos(math.radians(ht)) + (.2 if q['prey'] == 'crumb' else -.6), .4 if q['prey'] == 'crumb' else .9, False)
    if fly:
        for x in (g, s, e):
            _map(x, 0, (0, 0, q['up'] + {4: -.3, 5: 0., 6: .7, 7: .4}[i]), tilt=q['climb'], roll=q['roll'] * FLAP[i][4], yaw=q.get('yaw', 8))


def bird(K, kind='pigeon', u=0., y=219, pose='stand', face=1, d=None, k=1., turn=0., name=None):
    """a still bird as part of a set. kind: pigeon (12 units long), gull (21), crow (17), far. pose: stand, look (head back), cry (the gull's look), peck, eat,
    up, glide, down, lift (flying). Feet on screen line y: on the ground, or on something d metres behind the wall plane. turn = degrees nose into the picture"""
    ink = BIRDS[kind].get('ink', True)
    g, s, e = G((name or kind) + ('' if ink else ' noink')), G(kind + ' sharp'), G(kind + ' line flat')
    _model(kind, POSES.get(pose, pose), g, s, e)
    at = (X(u), D(y), 0.) if d is None else (X(u), d, Z(y, d))
    k *= BIRDS[kind]['size'] / S
    out = []
    for x in (g, s, e):
        if x.v:
            _map(x, 0, at, yaw=turn, k=k, f=1 if face >= 0 else -1)
            out.append(x.build())
    if ink:
        out.append(_outline(out[0], LINE * k))
    return out


def flock(K, kind, u0, u1, y, n=5, d=None, poses=('stand', 'look', 'stand', 'peck', 'eat'), k=1.):
    """n still birds in a row between u0 and u1 (a ledge, a wire, the top of a sign): different poses, gaps and sizes, most look the same way"""
    r, w = R(), (u1 - u0) / n
    way = r.choice((-1, 1))
    for i in range(n):
        bird(K, kind, u0 + w * (i + r.uniform(.3, .7)), y, r.choice(poses), way if r.random() < .7 else -way, d, k * r.uniform(.92, 1.08), r.uniform(-14, 14))


def alive(K, name, kind, u, y=219, face=1, d=None, k=1., poses=('stand', 'look', 'peck', 'eat'), fps=2.4, wait=(1.5, 6.)):
    """a bird that looks round and pecks now and then in the game (K.anim) and never flies off: for ledges, roofs, bins behind a fence"""
    sets = [bird(K, kind, u, y, p, face, d, k) for p in poses]

    def pose(i):
        for j, obs in enumerate(sets):
            for o in obs:
                o.hide_render = j != max(i, 0)
    K.anim(name, geo.bounds([o for obs in sets for o in obs], 2.), len(poses), fps, pose, wait=list(wait))
    return sets[0]


# ================================================================================================= traffic
@art2d.cached
def life_shadow(w=480, h=160, v=1):
    """soft shade under a car, darkest between the wheels"""
    im = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((w * .07, h * .22, w * .93, h * .80), h * .2, fill=150)
    d.rounded_rectangle((w * .12, h * .34, w * .88, h * .72), h * .15, fill=235)
    out = Image.new('RGBA', (w, h), (22, 14, 30, 0))
    out.putalpha(im.filter(ImageFilter.GaussianBlur(h * .075)))
    return out


def _driving(fn, shape='step', face=1, folk=1, **o):
    """frame function for LIFE: a vehicle of kit.vehicles on the move, wheels on line 214, with its shade under it and somebody at the wheel.
    folk: 2 = one on the back seat, 3 = and a child in the last window who looks where they come from"""
    def f(K, i=0, u=0, y=214, z=0.):
        v = fn(K, u, y, face=face, wall=None, z=z, lit=True, **o)
        c = vh.CARS.get(shape) or vh.VANS[shape]
        g, (e0, e1), (r0, r1), up = v.g, c['e'], c['ax'], c.get('up', 0.)
        floor_card(life_shadow(), X(u) + v.f * (e0 + e1) / 2, v.d + v.W / 2 - .04, (e1 - e0) * 1.10, v.W * 1.40, z=z + .004, rough=1., name='shade noink flat')
        g.box(r0 + .30, r1 - .30, .34, v.W - .12, .03, .25 + up, flat('#17121f', 1.))         # the dark between the wheels
        if shape in vh.CARS:                                             # far side of the cabin: evening behind the glass, light on the driver
            h, (zb, _, zt, zr) = c['house'], c['zz']
            b = v.W - .29
            g.poly([(h[-1][0] + .06, b, zb), (h[0][0] - .10, b, zb), (h[0][1] - .06, b, zr - .05), (h[-1][1] + .06, b, zr - .05)], roomwall('#2c3454', '#a2a8d0', .6, z + zb - .1, z + zr))
            for a, b, k, back in ((h[1][0] - .66, .56, .60, False), (h[1][0] - 1.74, .70, .57, False), (-1.50, .50, .50, True))[:folk]:
                v.who(a, b, zt + (.03 if k > .55 else -.08), k, back=back, glow=1.5, tint='#ffd8b0')
        return v.done()
    return f


# ================================================================================================= the list the game reads
def _birds(kind, first=0):
    return lambda K, i: bird(K, kind, 0, 213, first + i)


def _el(K, i, face=1):
    """three cars of the elevated railway at half size"""
    cars = [('el_car', dict(number=n, dest='HARBOR LOOP', people=p, dirt=d)) for n, p, d in (('417', 8, .3), ('408', 10, .5), ('396', 6, .4))]
    for v in vh.train(K, face * 315.6, 214, cars, face, k=.5, wall=None, lift=-vh.RAIL * .5, lit=True, power=110):
        v.g.box(-v.L / 2 + .3, v.L / 2 - .3, .46, .54, .40, 1.04, flat('#1d1724', 1.))           # the dark under the floor (feet hang through it)
        v.done()


def _freight(K, i, face=1):
    """goods train at half size: little engine, scrap, molasses, a car with fins on its way to somebody, and the wagon of the man with the books"""
    at = dict(k=.5, wall=None, lift=-vh.RAIL * .5)
    q = vh.train(K, face * 325, 214, [('shunter', dict(lit=True, power=30)), 'gondola', 'tankcar', ('flatcar', dict(load=None)), ('boxcar', dict(door='open', inside='library', color='#8a3f34', power=20))], face, **at)
    v = q[4]                                                            # red lantern at the end of the train
    v.g.box(-4.96, -4.84, .22, .36, 1.62, 1.86, vh.dark())
    v.g.ball(-4.90, .20, 1.74, .10, emit('#ff3a20', 9, 3.), 10)
    v.glow(-4.9, .2, 1.74, 16, '#ff4a30', .2)
    v.done()
    v = q[3]
    vh.car(K, U(v.x), 214, 'classic', '#d8c04a', face, .2, roof='#efe4cc', d=v.d + .2, z=.60, k=.5, wall=None)


_cars = dict(                                # name: (builder, options, half the width of the picture, its upper edge)
    car2_a=(vh.car, dict(kind='sedan', color='#74303c', wheels='cap'), 69, 158),
    car2_b=(vh.car, dict(kind='wagon', color='#3f6a5c', wood_=True, rack='mattress', folk=3), 69, 152),
    car2_c=(vh.car, dict(kind='classic', color='#2f7f86', roof='#efe4cc', folk=2, dirt=.15), 77, 157),
    car2_d=(vh.pickup, dict(color='#b05a2c', load='dog'), 77, 151),
    car2_taxi=(vh.taxi, dict(), 69, 153),
    car2_van=(vh.van, dict(livery='bread', who='townb'), 77, 128))


def _kind(name, o):
    return o.get('kind') or dict(car2_d='pickup', car2_taxi='sedan').get(name, 'step')


def _drive(name, face=1):
    fn, o, _, _ = _cars[name]
    k = _kind(name, o)
    return _driving(fn, k, face, **o)


# "_l" = the same vehicle seen on its way to the left: its lettering can be read and the sun stays on its side. The game must not mirror these
LIFE = dict(
    pigeon2=dict(fn=_birds('pigeon'), cell=(-10, 10, 195, 215), frames=8),
    gull2=dict(fn=_birds('gull'), cell=(-17, 17, 184, 215), frames=8),
    crow2=dict(fn=_birds('crow'), cell=(-14, 14, 191, 215), frames=8),
    bird2=dict(fn=_birds('far', 4), cell=(-7, 7, 202, 216), frames=4),
    train2_el=dict(fn=_el, cell=(-326, 326, 156, 215)),
    train2_freight=dict(fn=_freight, cell=(-337, 337, 155, 216)),
    train2_el_l=dict(fn=lambda K, i: _el(K, i, -1), cell=(-326, 326, 156, 215)),
    train2_freight_l=dict(fn=lambda K, i: _freight(K, i, -1), cell=(-337, 337, 155, 216)))
for _n, (_f, _o, _w, _top) in _cars.items():
    LIFE[_n] = dict(fn=_drive(_n), cell=(-_w, _w, _top, 217))
    if _n in ('car2_taxi', 'car2_van'):
        LIFE[_n + '_l'] = dict(fn=_drive(_n, -1), cell=(-_w, _w, _top, 217))


# ================================================================================================= contact sheets
def sheet_birds(K):
    """breakfast behind the fish market: who eats what, next to people of the usual size"""
    from . import arch, street as st
    st.pavement(K)
    f = arch.Face(-10, 390, 58, brick('#a4584a', '#84403a', soot=.3), name='market')
    f.windows([44, 118, 192], 92, 17, 26, lit=(1,))
    f.cornice(); f.roof(); f.done()
    g = G('ledges')
    m, w = stone('#b8a898'), wood('#7a5a44')
    g.ubox(236, 372, 96, 100, -.34, 0, m)
    for u in (244, 304, 364):
        g.ubox(u - 3, u + 3, 100, 107, -.24, 0, m)
    g.box(X(400), X(640), .1, 1.6, 0, 2.6, corrugated('#5c6a74', rust=.7), top=tar())
    g.box(X(396), X(644), -.12, 1.7, 2.6, 2.72, paint('#4a4450', .6, .4, .6))
    for u, h in ((436, .9), (470, .62)):
        g.lathe([(.16, 0), (.16, h), (.21, h), (.21, h + .10), (.13, h + .12), (.13, 0)], X(u), .8, 2.7, iron(), 16)
    for u, h in ((420, .86), (560, .86)):                                 # bollards
        g.lathe([(.17, 0), (.16, .1), (.13, .16), (.12, h - .22), (.20, h - .16), (.20, h - .05), (.12, h), (0, h)], X(u), D(219), 0, iron(), 18)
    g.wire((X(372), -.05, Z(70)), (X(640), .3, Z(52)), .16, .016, flat('#1c1a20', .8), 24)
    g.build()
    flock(K, 'pigeon', 236, 372, 96, 6, d=-.18)
    y = lambda h, d: SY(h, d)
    alive(K, 'crow1', 'crow', 436, y(2.7 + 1.02, .8), d=.8)
    bird(K, 'crow', 516, y(2.72, .6), 'eat', -1, .6)
    bird(K, 'crow', 566, y(2.72, .4), 'cry', 1, .4)
    bird(K, 'crow', 606, y(2.72, .7), 'glide', -1, .7)
    for u, h, p, fc in ((420, .86, 'cry', -1), (560, .86, 'stand', 1)):
        bird(K, 'gull', u, y(h, D(219)), p, fc, D(219))
    for u, yy, kind, p, fc in ((300, 262, 'gull', 'peck', 1), (346, 250, 'gull', 'eat', -1), (488, 236, 'gull', 'up', 1), (60, 240, 'pigeon', 'stand', 1), (84, 252, 'pigeon', 'peck', -1), (108, 236, 'pigeon', 'look', 1),
                               (128, 258, 'pigeon', 'eat', -1), (196, 244, 'pigeon', 'up', 1), (222, 238, 'pigeon', 'glide', 1), (246, 246, 'pigeon', 'down', 1), (270, 236, 'pigeon', 'lift', 1), (446, 268, 'crow', 'peck', 1)):
        bird(K, kind, u, yy, p, fc)
    for i, p in enumerate(('up', 'glide', 'down', 'lift')):
        bird(K, 'far', 430 + i * 34, 24 + 6 * (i % 2), p, 1, 3.)
    person('towna', X(160), D(238), dress=2)
    person('townc', X(386), D(246), dress=3, flip=True)


def sheet_traffic(K):
    """evening traffic in front of a garage wall"""
    from . import arch, street as st
    st.pavement(K, y=236)
    f = arch.Face(-10, 650, 60, brick('#8a4c42', '#6c3c3a', soot=.4), name='wall')
    f.windows([60, 140, 220, 300, 380, 460, 540, 610], 96, 17, 26, lit=(1, 4, 5))
    f.cornice(); f.roof(); f.done()
    for n, u, y, l in (('car2_van', 92, 292, 0), ('car2_taxi', 262, 292, 0), ('car2_c', 420, 292, 0), ('car2_d', 570, 292, 0), ('car2_b', 110, 350, 0), ('car2_taxi', 300, 350, -1), ('car2_a', 470, 350, 0)):
        _drive(n, l or 1)(K, 0, u, y, st.ROAD)
    person('townb', X(330), D(228), dress=2)


def sheet_trains(K):
    """the elevated above the yard line, both at half size, as they pass in the distance"""
    g = G('viaduct')
    m, dk = paint('#4a5a5c', .6, .5, .6), metal('#3a3640', .6, .6, .7)
    zt = Z(126)
    g.box(X(-20), X(660), -.1, 1.5, zt - .12, zt - .02, dk)
    g.box(X(-20), X(660), -.12, -.02, zt - .55, zt - .12, m)
    for i in range(24):
        u = i * 28
        g.slab([(X(u), zt - .52), (X(u) + .06, zt - .52), (X(u + 14), zt - .20), (X(u + 14) - .06, zt - .20)], -.14, -.12, m)
        g.slab([(X(u + 28) - .06, zt - .52), (X(u + 28), zt - .52), (X(u + 14) + .06, zt - .20), (X(u + 14), zt - .20)], -.14, -.12, m)
    for u in range(40, 640, 140):
        g.box(X(u) - .11, X(u) + .11, 0, .3, 0, zt - .5, m)
        g.box(X(u) - .11, X(u) + .11, 1.1, 1.4, 0, zt - .5, m)
    g.box(X(-20), X(660), -4, 5, -.4, -.06, gravel('#6a6068'))
    g.box(X(-20), X(660), 5, 5.2, 0, 1.1, brick('#7a4440', '#5e3838', soot=.6))
    g.build()
    v = dict(k=.5, wall=None)
    vh.track(K, -20, 660, 214, z=-.06, wall=None, d=D(214) - .1)
    n0 = [o.name for o in bpy.data.objects]
    _freight(K, 0)
    for o in bpy.data.objects:
        if o.name not in n0:
            o.location.x += X(320)
            o.location.z += .06
    n0 = [o.name for o in bpy.data.objects]
    _el(K, 0, -1)
    for o in bpy.data.objects:
        if o.name not in n0:
            o.location.x += X(320)
            o.location.z += zt


sheet_birds.size = sheet_traffic.size = (640, -10, 360)
sheet_trains.size = (640, 40, 232)
