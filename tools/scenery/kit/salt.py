"""Salt Street's salt: it grows (grow, skin), it has people (person), it hangs from ceilings (icicle).

    from kit import salt
    g = G('crust noink'); salt.grow(K, [(x0, x1, d0, d1, z)], seed=3, big=2, small=30, g=g); g.build()      # cubes on faces that look up, metres
    salt.skin(g, x0, x1, z0, z1, d, seed=1, calm=(z, z))                                                    # a wall that has grown: cubes of three sizes
    a = salt.person(K, 'cook', 852, .35)                                                                    # a passenger; a = where the hands, the head and the lap are

Salt has corners: cubes, parallel edges, no slopes, no glints. What is carved is white, what is real has a color.
The passengers are figures of the game's character generator, dressed all in white, their tones laid on a ramp from violet to warm white; twenty dice
of salt lie on whatever looks up. The four solid ones (p_salt_lady, p_salt_boy, p_salt_gentleman, p_salt_nurse) are made in the same way."""
import hashlib
import inspect
import json
import math
import os
import random
import sys

import numpy as np
from PIL import Image

from scn import core, geo
from scn.all import *
from scn.core import CT, S
from scn.shade import Sh, cached

from .props_a4 import NEW

WHITE, SHADE, DEEP = '#f6f0ea', '#8f8fd0', '#5c5a94'
TRUNK, LOAF, DIE = .50, .214, .079                                  # 14, 6 and 2.2 units
RAMP = ((0., '#38356a'), (.20, '#6360a4'), (.45, '#9693d2'), (.66, '#bdb8e4'), (.84, '#e6dff0'), (.95, '#faf3ee'), (1., '#fffaf2'))


# ================================================================================================= materials
@cached
def salt(c='#fbf3e8', low='#aba3cf', rough=.86, glow=.0, ao=.5):
    """white, violet where the light does not come, a little lighter along the edges"""
    s = Sh('salt')
    c, low = lin(c), lin(low)
    p = s.pos()
    n = s.noise(p, 1.3, 3.)
    col = s.mix(s.smooth(n, .35, .75), c, tuple(a * .8 + b * .2 for a, b in zip(c, low)))
    col = s.mix(s.mul(s.inv(s.ao(ao, 3)), .85), col, low)
    e, nor = s.edge(.012, 2)
    col = s.mix(s.mul(e, .5), col, lin('#fffaf4'))
    return s.pbr(col, rough=rough, normal=nor, spec=.12, emit=col, estr=glow)


@cached
def lucid(c='#ffc9a2', e=1.2, cam=None):
    """salt with a lamp behind it"""
    return emit(c, e, cam if cam is not None else e)


# ================================================================================================= what grows
def cube(g, x, y, z, s, a, mat, h=None):
    """a cube standing on z, s metres wide, turned by a"""
    g.rbox(x, y, z, s, s, s if h is None else h, a, mat)


def grow(K, faces, seed=1, big=1, small=24, amount=1., g=None, mat=None, falloff=1.1, loaf=6):
    """faces = [(x0, x1, d0, d1, z)] in metres, all of them looking up. On each `big` places to start from; three generations of cubes around
    them, smaller and lower with the distance. amount = how large everything gets. Returns the G."""
    r = random.Random(seed)
    own = g is None
    g = g or G('grown noink')
    mat = mat or salt()
    for (x0, x1, d0, d1, z) in faces:
        w, dp = x1 - x0, d1 - d0
        for _ in range(max(1, big)):
            sx, sy = r.uniform(x0 + w * .1, x1 - w * .1), r.uniform(d0 + dp * .35, d1 - dp * .2)
            s0 = min(TRUNK * amount * r.uniform(.55, 1.), dp * 1.1)
            if big:
                cube(g, sx, sy, z - s0 * .30, s0, r.uniform(-.07, .07), mat)
                if s0 > .22:
                    s1 = s0 * r.uniform(.38, .55)
                    cube(g, sx + r.uniform(-.25, .25) * s0, sy, z + s0 * .70 - s1 * .2, s1, r.uniform(-.07, .07), mat)
            for k in range(loaf + small):
                f = abs(r.gauss(0, .5)) * falloff * (w * .5 if k >= loaf else s0 * 2.)
                x = sx + r.choice((-1, 1)) * f
                if not x0 < x < x1:
                    x = r.uniform(x0, x1)
                near = max(.35, 1 - abs(x - sx) / max(w, .01))
                s = (LOAF if k < loaf else DIE * r.choice((.7, 1., 1., 1.6))) * min(1., amount * 1.2) * near * r.uniform(.6, 1.1)
                cube(g, x, r.uniform(d0 + s * .5, max(d0 + s * .5 + .001, d1 - s * .5)), z - s * r.uniform(.15, .4), s, r.uniform(-.07, .07), mat)
    if own:
        g.build()
    return g


def skin(g, x0, x1, z0, z1, d, seed=1, cell=.5, split=.42, out=.10, mat=None, calm=None, keep=(), back=.25):
    """a wall that has grown: a net of cubes, some of them split once or twice, each standing out by its own few centimetres. calm(x, z) -> 0..1
    how much of that happens there; keep = [(x0, x1, z0, z1)] openings"""
    r = random.Random(seed)
    mat = mat or salt()

    def free(a, b, c, e):
        return any(a < q[1] - .004 and b > q[0] + .004 and c < q[3] - .004 and e > q[2] + .004 for q in keep)

    def inside(a, b, c, e):
        return any(a >= q[0] - .004 and b <= q[1] + .004 and c >= q[2] - .004 and e <= q[3] + .004 for q in keep)

    def put(a, b, c, e, n):
        if inside(a, b, c, e):
            return
        k = calm((a + b) / 2, (c + e) / 2) if calm else 1.
        if n < 3 and (free(a, b, c, e) or (n < 2 and r.random() < split * k)):
            m, q = (a + b) / 2, (c + e) / 2
            for (p1, p2, p3, p4) in ((a, m, c, q), (m, b, c, q), (a, m, q, e), (m, b, q, e)):
                put(p1, p2, p3, p4, n + 1)
            return
        if free(a, b, c, e):
            return
        o = r.random() ** 1.6 * out * (.12 + .88 * k) * (1.5 if n == 0 else 1.)
        g.box(a, b, d - o, d + back, c, e, mat, skip='kb')
    nx, nz = max(1, round((x1 - x0) / cell)), max(1, round((z1 - z0) / cell))
    for j in range(nz):
        for i in range(nx):
            put(x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx, z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz, 0)


def icicle(K, u, y, ln=10, d=0., g=None, mat=None, seed=None, w=None):
    """ln units long, square in section, in three steps that get thinner; hangs from screen line y"""
    r = random.Random(seed if seed is not None else int(u * 7 + y))
    own, g = g is None, g or G('icicles noink')
    mat = mat or salt()
    x, z, L, a = X(u), Z(y, d), ln / 26.63, r.uniform(-.07, .07)
    w = w or (.05 + L * .17)
    t = 0.
    for k, (q, s) in enumerate(((.42, 1.), (.33, .66), (.25, .36))):
        g.rbox(x + r.uniform(-.1, .1) * w, d, z - t - L * q, w * s, w * s, L * q + .01, a, mat)
        t += L * q
    if own:
        g.build()
    return g


# ================================================================================================= people
def _sit(**k):
    d = dict(act=True, seat=13., hip=(-3.6, 0.), lean=3., tilt=8., fn=(4.4, 0.), ff=(7., 0.), hn_at=('thigh_n', .75, .6), hf_at=('thigh_f', .85, .6), hand_n='relax', hand_f='relax', expr='bliss')
    return dict(d, **k)


def _stand(**k):
    d = dict(act=True, hip=(-.2, -17.8), lean=1., tilt=4., fn=(1.6, 0.), ff=(-3.4, 0.), hn=(3., -17.), hf=(1., -17.), hand_n='relax', hand_f='relax', expr='bliss')
    return dict(d, **k)


# who: (figure of the game, what is different about it, pose). Tones are grays, they become salt later.
W1, W2, W3, W4 = '#ffffff', '#ebebeb', '#cfcfcf', '#b4b4b4'
_J = lambda kind, c=W2, ln='waist', **k: dict(dict(color=c, kind=kind, sleeves='long', open=True, stripe=None, trim=None, length=ln, collar=None), **k)
CAST = dict(
    oldman=('hollis', dict(jacket=_J('coat', W2, 'long', collar='high'), pants=W3, shoes=W4, shirt=W1, glasses=None, fhair='mustache', fhcol=W1),
            _sit(lean=13., tilt=12., hn=(9.6, -24.4), hf=(9.8, -26.2), hn_at=None, hf_at=None, hand_n='fist', hand_f='fist', fn=(5.6, 0), ff=(8.2, 0))),
    hatlady=('odette', dict(jacket=_J('homeknit', W2), shirt=W1, dress=W3, glasses=None, shoes=W4, hat=('p_goodhat', W1)),
             _sit(lean=0., tilt=9., hn=(8., -21.5), hf=(9., -22.), hn_at=None, hf_at=None)),
    girl=('pip', dict(hair='ponytail', hcol=W2, hat=None, shirt=W1, jacket=None, dress=W2, pants=W3, shoes=W4, sole=W2),
          _sit(lean=15., tilt=17., hip=(-1.6, 0.), fn=(3., 0.), ff=(5., 0.))),
    mother=('townd', dict(shirt=W1, jacket=_J('cardigan', W2), dress=W2, pants=W3, shoes=W4, hcol=W2),
            _sit(lean=5., tilt=14., hn=(9., -23.), hn_at=None, hand_n='relax')),
    he=('townb', dict(shirt=W1, jacket=_J('suit', W2, collar='lapel'), pants=W3, shoes=W4, hcol=W3, fhair='mustache', fhcol=W2),
        _sit(lean=5., tilt=6., hn=(13., -19.5), hf=(12.6, -21.), hn_at=None, hf_at=None, hand_n='fist', hand_f='fist', expr='bliss')),
    she=('rosa', dict(shirt=W1, jacket=_J('coat', W1, 'long'), dress=W2, pants=W3, shoes=W4, hcol=W2),
         _sit(lean=4., tilt=7., hn=(13., -20.), hf=(12.6, -21.5), hn_at=None, hf_at=None, hand_n='fist', hand_f='fist', expr='bliss')),
    reader=('gus', dict(shirt=W1, jacket=_J('coat', W2, collar='high'), pants=W3, shoes=W4, hcol=W2, hat=('p_flatcap', W1)),
            _sit(lean=-1., tilt=0., hn=(9., -29.), hf=(10., -29.), hn_at=None, hf_at=None, hand_n='fist', hand_f='fist', expr='easy')),
    sailor=('townc', dict(shirt=W1, jacket=_J('hoodie', W2, collar='hood', open=False), pants=W2, shoes=W4, hcol=W3),
            _sit(lean=-4., tilt=-15., hn=(10., -19.), hn_at=None, expr='awe', look=(.5, -1.), hand_n='fist')),
    cook=('fong', dict(body='heavy', shirt=W1, jacket=_J('chef', W1, open=False), pants=W3, shoes=W4, hcol=W3, band=None, fhair='mustache', fhcol=W2, apron=W2),
          _sit(lean=-5., tilt=-11., expr='breath', hn=(9., -20.), hn_at=None)),
    knitter=('dot', dict(shirt=W1, dress=W2, apron=W1, hcol=W2, shoes=W4, jacket=_J('cardigan', W1)),
             _sit(lean=5., tilt=15., hn=(10.4, -23.), hf=(11.4, -23.6), hn_at=None, hf_at=None, hand_n='fist', hand_f='fist')),
    courier=('nico', dict(shirt=W1, band=W1, jacket=_J('jacket', W2, stripe=W1), pants=W3, shoes=W2, sole=W1, hcol=W3),
             _sit(lean=4., tilt=-9., expr='awe', look=(.6, -1.), hn_at=('thigh_n', .82, .6), hf_at=('thigh_f', .95, .6))),
    engineer=('tess', dict(shirt=W2, jacket=_J('jacket', W1, sleeves='rolled'), pants=W3, shoes=W2, sole=W1, hcol=W2, marks=()),
              _sit(lean=2., tilt=9., expr='bliss')),
    lady=('odette', dict(body='elder', shirt=W1, jacket=_J('coat', W2, 'long', collar='high'), dress=W3, glasses=None, shoes=W4, hat=('p_goodhat', W1), hcol=W1),
          _stand(hn=(12., -27.), hf=(-4., -17.), hand_n='open', eb_n='down', tilt=3.)),
    boy=('teddy', dict(hat=('p_flatcap', W2), shirt=W1, jacket=_J('vest', W2, sleeves='none', open=False), pants=W3, shoes=W4, hcol=W2, marks=(), sole=W2),
         _stand(tilt=-13., expr='awe', look=(.6, -1.), hn=(5., -18.), hf=(5., -15.), eb_n='back')),
    gentleman=('tuck', dict(jacket=_J('coat', W2, 'long', collar='lapel'), pants=W3, shoes=W4, hcol=W2, fhair='mustache', fhcol=W1, gloves=W1),
               _stand(hf=(15.5, -45.), hn=(3.5, -19.), hand_f='fist', hand_n='fist', eb_f='down', tilt=5., lean=4.)),
    nurse=('alvarez', dict(shirt=W1, jacket=_J('labcoat', W1, 'long'), dress=W2, apron=W1, pants=W3, shoes=W2, hat=('papercap', W1), hcol=W3, glasses=None),
           _stand(hn=(6., -17.4), hf=(5., -20.), hand_n='fist', tilt=7.)))
HATS = dict(oldman=('p_nightcap', None), hatlady=('p_goodhat', None), girl=('p_party', None), mother=('p_boater', None), he=('p_bowler', None), she=('p_flowers', None),
            reader=('p_motorman', None), sailor=('p_admiral', None), cook=('p_chef', None), knitter=('p_lampshade', None),
            lady=('p_headscarf', None), boy=('p_bobble', None), gentleman=('p_tophat', None), nurse=('p_flatcap', None))
_CODE = None
if 'salt_lady' not in NEW:
    NEW.extend(('salt_lady', 'salt_boy', 'salt_gentleman', 'salt_nurse'))         # the old set of pictures gets a small copy of them too


def _paint(who, den, hat, cells=1.05):
    """draws one passenger: (RGBA picture, foot in texels, anchors in units from the foot). In the generator's own ink, then turned to salt"""
    tool = os.path.join(core.HERE, '..', 'art2', 'chars')
    if tool not in sys.path:
        sys.path.append(tool)
    import gen_chars2 as g
    import hats as hatbook
    import raster
    from draw import Frame, Look
    from poses import P
    from rig import body_for, solve
    base, more, pose = CAST[who]
    spec = dict(g.spec_for(base), skin='light')
    spec.update(more)
    if spec.get('extras'):
        spec['extras'] = tuple(q for q in spec['extras'] if 'headphones' in str(q))
    real = None
    if hat:
        real = hat
        spec['hat'] = hatbook.HATS.get(hat) or (hat, None)
        if spec.get('hair') in ('beehive', 'spiky', 'curly'):
            spec['hair'] = 'short'
    b = body_for(spec)
    s = solve(P(**pose), b)
    x0, y0, x1, y1 = g.pose_bounds(s, b)
    cv = hatbook.Tracking(x0 - 8, y0 - 14, x1 + 8, y1 + 2, den=den)
    cv.line_scale = den / 2 * .80
    f = Frame(cv, Look(spec), s, {})
    whole, keep = f.hat, {}

    def one():
        cv.hat = np.zeros_like(cv.a)
        whole()
        keep['c'], cv.hat = cv.hat, None
    f.hat = one
    f.render()
    cv.finish(outline_tx=2.7 * cv.line_scale, rim=False)
    a = np.asarray(cv.downsample()).astype(np.float32) / 255
    ox, oy = cv.origin_tx()
    cover = None
    if real and 'c' in keep:
        c, ss = keep['c'], raster.SS
        H, W = a.shape[:2]
        cover = c[:H * ss, :W * ss].reshape(H, ss, W, ss).mean(axis=(1, 3)) > .4
        grown = np.zeros_like(cover)                                    # the hat's own dark line belongs to it
        n = max(2, int(cv.line_scale * 2))
        for dy in range(-n, n + 1):
            for dx in range(-n, n + 1):
                grown |= np.roll(np.roll(cover, dy, 0), dx, 1)
        dark = a[..., :3].max(-1) < .42
        cover |= grown & dark
    rgb, al = a[..., :3], a[..., 3]
    L = rgb @ np.array([.30, .56, .14], np.float32)
    L = np.clip((L - .10) / .86, 0, 1)
    rs = np.random.default_rng(int(hashlib.md5(who.encode()).hexdigest()[:6], 16))
    H, W = al.shape
    k = cells * den                                                     # the grain of the salt: little squares, one a hair lighter than the next
    iy, ix = (np.arange(H) / k).astype(int), (np.arange(W) / k).astype(int)
    grain = rs.normal(0, .022, (iy[-1] + 1, ix[-1] + 1))[iy][:, ix]
    big = rs.normal(0, .030, (iy[-1] // 3 + 1, ix[-1] // 3 + 1))[iy // 3][:, ix // 3]
    L = np.clip(L + (grain + big) * (L > .25), 0, 1)
    pos, col = [q[0] for q in RAMP], np.array([[int(q[1][i:i + 2], 16) / 255 for i in (1, 3, 5)] for q in RAMP])
    out = np.stack([np.interp(L, pos, col[:, i]) for i in range(3)], -1)
    # the outline goes in steps: a square that is mostly figure is all figure
    n1, n2 = iy[-1] + 1, ix[-1] + 1
    cnt, tot = np.zeros((n1, n2)), np.zeros((n1, n2))
    np.add.at(cnt, (iy[:, None], ix[None, :]), al)
    np.add.at(tot, (iy[:, None], ix[None, :]), 1.)
    share = (cnt / tot)[iy][:, ix]
    fill = (share > .52) & (al < .99)
    out[fill & (al < .3)] = [int(RAMP[1][1][i:i + 2], 16) / 255 for i in (1, 3, 5)]
    al = np.where(fill, 1., al)
    if cover is not None:
        out[cover] = rgb[cover]
        al = np.where(cover, a[..., 3], al)
    im = Image.fromarray((np.dstack([out, al]) * 255 + .5).astype(np.uint8), 'RGBA')
    q = lambda p: [round(float(p[0]), 2), round(float(p[1]), 2)]
    R = b['R']
    top = [[round((x - ox) / den, 2), round((int(np.argmax(al[:, x] > .5)) - oy) / den, 2)] for x in range(0, W, max(1, int(den))) if (al[:, x] > .5).any()]
    ang = math.radians(s.head_ang)
    at = lambda x, y: q((s.head_c[0] + R * (x * math.cos(ang) - y * math.sin(ang)), s.head_c[1] + R * (x * math.sin(ang) + y * math.cos(ang))))
    m = dict(ox=float(ox), oy=float(oy), R=R, head=q(s.head_c), hn=q(s.fist_n), hf=q(s.fist_f), sh=q(s.sh_n), shf=q(s.sh_f), hip=q(s.hip), knee=q(s.knee_n), neck=q(s.neck_base),
             mouth=at(.72, .52), nose=at(.98, .20), ear=at(-.28, .22), crown=at(0., -1.), top=top, limb=2.85 * b['limb'])
    return im, m


def figure(who, den=4, hat=None):
    """(path of the picture, its facts), kept in .cache like every drawn picture"""
    global _CODE
    if _CODE is None:
        _CODE = inspect.getsource(_paint) + repr(RAMP)
    key = hashlib.md5(repr((who, CAST[who], den, hat, _CODE)).encode()).hexdigest()[:12]
    p = os.path.join(core.CACHE, f'salt_{who}_{key}.png')
    if not os.path.exists(p) or not os.path.exists(p[:-4] + '.json'):
        os.makedirs(core.CACHE, exist_ok=True)
        im, m = _paint(who, den, hat)
        im.save(f'{p}.{os.getpid()}', 'PNG')
        with open(f'{p[:-4]}.json.{os.getpid()}', 'w') as fh:
            json.dump(m, fh)
        os.replace(f'{p[:-4]}.json.{os.getpid()}', p[:-4] + '.json')
        os.replace(f'{p}.{os.getpid()}', p)
    with open(p[:-4] + '.json') as fh:
        return p, json.load(fh)


class Spot:
    """where something is on a passenger: a.at('hn') -> (x, z) in metres; a.d = the depth of the figure"""
    def __init__(s, m, x, z, d, flip, k=1.):
        s.m, s.x, s.z, s.d, s.f, s.k = m, x, z, d, -1 if flip else 1, k

    def p(s, q):
        return s.x + s.f * q[0] * s.k / S, s.z - q[1] * s.k / S / CT

    def at(s, name, dx=0., dy=0.):
        q = s.m[name]
        return s.p((q[0] + dx, q[1] + dy))


def _figure_at(who, x, d, z=0., flip=False, hat=None, glow=.14, k=1., dice=20, den=4, g=None, seed=None):
    """the passenger at x, d in metres: the card and the dice that lie on it"""
    p, m = figure(who, den, hat)
    im, m = Image.open(p), dict(m)
    q = p[:-4] + '_cut.png'                                             # without the empty edges, or the prop would be twice as large as he is
    bb = im.getbbox()
    if not os.path.exists(q):
        im.crop(bb).save(f'{q}.{os.getpid()}', 'PNG')
        os.replace(f'{q}.{os.getpid()}', q)
    p, m['ox'], m['oy'] = q, m['ox'] - bb[0], m['oy'] - bb[1]
    im = Image.open(p)
    u = k / (den * S)
    w, h = im.width * u, im.height * u / CT
    dx = (im.width / 2 - m['ox']) * u * (-1 if flip else 1)
    card(p, x + dx, z + (m['oy'] - im.height / 2) * u / CT, w, h, y=d, glow=glow, flip=flip, rough=.95, name='salt person noink solid ' + who)
    a = Spot(m, x, z, d, flip, k)
    r = random.Random(seed or int(hashlib.md5(who.encode()).hexdigest()[:6], 16))
    own, g = g is None, g or G('dice noink ' + who)
    mat = salt(glow=.20)
    head, R = m['head'], m['R']
    tops = [q for q in m['top'] if q[1] < -8]
    crown = [q for q in tops if abs(q[0] - head[0]) < R * .75]
    rest = [q for q in tops if abs(q[0] - head[0]) >= R * .75]
    lap = [((1 - t) * m['hip'][0] + t * m['knee'][0], (1 - t) * m['hip'][1] + t * m['knee'][1] - m['limb'] * .7) for t in (.45, .6, .8, .95)]
    sho = [(m['shf'][0] - 1.4, m['shf'][1] - 2.0), (m['sh'][0] - 2., m['sh'][1] - 1.6), (m['sh'][0] + .6, m['sh'][1] - 2.2)]
    for i in range(dice):
        pool = (sho if i % 3 == 0 else lap if i % 3 == 1 else crown if not hat and r.random() < .5 else rest) or tops
        q = r.choice(pool)
        X_, Z_ = a.p((q[0] + r.uniform(-1.6, 1.6), q[1] + r.uniform(.2, .9)))
        s = r.choice((.034, .045, .045, .06, .085)) * k
        g.rbox(X_, d - s * .30, Z_ - s * .25, s, s, s, r.uniform(-.07, .07), mat)
    if own:
        g.build()
    return a


def person(K, who, u, d=.3, pose=None, frame=0, props=None, flip=False, hat=None, y=None, **k):
    """a passenger in the picture at screen x u, d metres deep (or with his feet on screen line y). who = a name in CAST: figure and pose are told
    there. hat = one of the lost property, in color; props(a) builds what he holds"""
    if y is not None:
        d = D(y)
    a = _figure_at(who, X(u), d, flip=flip, hat=hat, **k)
    if props:
        props(a)
    return a


# ================================================================================================= the four that can be broken
def _foot(g, x, d, w, seed):
    """what has grown round the shoes"""
    r = random.Random(seed)
    for k in range(16):
        s = r.choice((.04, .05, .07, .10))
        px = x + r.uniform(-w, w)
        g.rbox(px, d + r.uniform(-.02, .16), -.01, s, s, s * r.uniform(.6, 1.), r.uniform(-.07, .07), salt(glow=.22))


def _tag(t, x, z, y, w=.30, h=.16, rot=0., c='#f2e2b4'):
    from . import under as ul
    geo.card(ul.ul_note(t, c, '#5a2a28', w=300, h=int(300 * h / w), font='BebasNeue'), x, z, w, h, y=y, rot=rot, glow=.2, name='tag sharp solid')


def p_salt_lady(g, x, d, p):
    hat = p.get('hat') and 'headscarf'
    a = _figure_at('lady', x, d + .10, glow=.36, hat=hat)
    _foot(g, x, d + .06, .26, 5)
    hx, hz = a.at('hn')                                                # S10: a real cup, he brings her one every day at four
    c = paint('#3f6fb8', .22, .03, .05)
    g.lathe([(0, 0), (.085, .006), (.10, .02), (.086, .02)], hx + .03, d + .06, hz + .055, flat('#f6f0e4', .3), 16)
    g.lathe([(0, .0), (.036, 0), (.058, .035), (.066, .088), (.058, .088), (.050, .04)], hx + .03, d + .06, hz + .076, c, 16)
    g.lathe([(0, 0), (.056, 0)], hx + .03, d + .06, hz + .148, flat('#6a3418', .3), 14)
    g.tube([(hx + .095 + .034 * math.sin(t), d + .055, hz + .12 + .030 * math.cos(t)) for t in (0., .6, 1.2, 1.8, 2.4, 3.1)], .010, c, 6)
    cx = x - .33                                                       # her case: real leather
    lea = paint('#a24a30', .42, .30, .30, under='#d09a70')
    g.box(cx - .22, cx + .22, d + .01, d + .19, .02, .37, lea)
    for q in (-.17, .17):
        g.box(cx + q - .022, cx + q + .022, d + .002, d + .195, .015, .378, paint('#5e2a20', .4, .2, .2))
        g.box(cx + q - .018, cx + q + .018, d - .006, d + .004, .24, .29, brass())
    g.tube([(cx - .07, d + .1, .37), (cx - .05, d + .1, .43), (cx + .05, d + .1, .43), (cx + .07, d + .1, .37)], .014, paint('#5e2a20', .4, .2, .2), 6)
    _tag(('MRS. ABERNATHY', 'TO: YES'), cx - .0, .155, d - .008, .30, .15, -.05)
    grow(None, [(cx - .21, cx + .21, d + .03, d + .17, .37)], 8, 0, 9, .8, g=g, loaf=1)


def p_salt_boy(g, x, d, p):
    a = _figure_at('boy', x, d + .10, glow=.36, hat=p.get('hat') and 'bobble')
    _foot(g, x, d + .06, .20, 6)
    hx, hz = a.at('hn')                                                # a real toy boat under his arm, its sail patched with a ticket
    red, y = paint('#c83c30', .3, .15, .1, under='#e8d0a8'), d + .045
    n = len(g.v)
    g.slab([(hx - .20, hz + .07), (hx - .14, hz - .035), (hx + .15, hz - .035), (hx + .25, hz + .07)], y - .05, y + .05, red)
    g.box(hx - .20, hx + .25, y - .055, y + .055, hz + .060, hz + .078, flat('#f4ead2', .5))
    g.rod((hx + .03, y, hz + .07), (hx + .03, y, hz + .47), .010, wood('#8a5a34'), 6)
    g.slab([(hx + .045, hz + .11), (hx + .235, hz + .11), (hx + .045, hz + .45)], y - .006, y + .004, cloth('#f2dfae'))
    g.slab([(hx + .015, hz + .11), (hx + .015, hz + .37), (hx - .125, hz + .11)], y - .006, y + .004, cloth('#3f7fc0'))
    g.slab([(hx + .065, hz + .15), (hx + .150, hz + .15), (hx + .150, hz + .205), (hx + .065, hz + .205)], y - .014, y - .007, flat('#e8862c', .7))
    g.shift(0, 0, 0, n)


def p_salt_gentleman(g, x, d, p):
    a = _figure_at('gentleman', x, d + .10, glow=.36, hat=None)
    _foot(g, x, d + .06, .24, 7)
    hx, hz = a.at('hf')                                                # he lifts his hat; the brim is worn round where Boggs shakes his hand every morning
    if p.get('hat'):
        m, bnd = paint('#2a2630', .4, .05, .05), flat('#d8342c', .6)
    else:
        m, bnd = salt(glow=.16), salt('#a9a4d4', glow=.10)
    n, hd = len(g.v), d + .26                                          # behind his hand, which has it by the brim
    g.lathe([(0, 0), (.205, 0), (.222, .014), (.215, .030), (.135, .030)], 0, hd, 0, m, 22)
    g.lathe([(.132, .028), (.136, .070)], 0, hd, 0, bnd, 22)
    g.lathe([(.130, .065), (.132, .15), (.112, .205), (.060, .23), (0, .235)], 0, hd, 0, m, 22)
    ca, sa_ = math.cos(-.62), math.sin(-.62)
    for q in range(n, len(g.v)):
        X_, Y_, Z_ = g.v[q]
        X_ += .17                                                      # the brim is where the hand is
        g.v[q] = (hx - .02 + X_ * ca - Z_ * sa_, Y_, hz + .02 + X_ * sa_ + Z_ * ca)
    cx, cz = a.at('hn')                                                # his real stick
    g.rod((cx + .02, d + .03, .0), (cx - .01, d + .03, cz + .06), .015, wood('#7a3a22', .4, .3, .1), 8)
    g.ball(cx - .01, d + .03, cz + .08, .034, brass(), 10)
    nx, nz = a.at('neck', 2.2, 3.4)
    g.box(nx - .035, nx + .035, d + .070, d + .086, nz - .02, nz + .025, cloth('#b0304a'))


def p_salt_nurse(g, x, d, p):
    a = _figure_at('nurse', x, d + .10, glow=.36, hat=p.get('hat') and 'flatcap')
    _foot(g, x, d + .06, .22, 9)
    hx, hz = a.at('hn')                                                # a real first-aid bag; the cross is a plus of red tape, a little crooked
    lea, dk = paint('#3a2f3c', .4, .2, .2, under='#8a6a5a'), paint('#241c28', .4, .1, .1)
    y0, y1, zt = d - .02, d + .15, hz - .06
    g.slab([(hx - .23, zt - .31), (hx + .23, zt - .31), (hx + .235, zt - .06), (hx + .15, zt), (hx - .15, zt), (hx - .235, zt - .06)], y0, y1, lea)
    g.box(hx - .16, hx + .16, y0 + .05, y1 - .05, zt, zt + .022, brass())
    g.tube([(hx - .08, y0 + .08, zt), (hx - .06, y0 + .08, zt + .075), (hx + .06, y0 + .08, zt + .075), (hx + .08, y0 + .08, zt)], .013, dk, 6)
    g.box(hx - .125, hx + .125, y0 - .006, y0, zt - .275, zt - .055, flat('#f6eee0', .6))
    tape = flat('#d8342c', .6)
    n = len(g.v)
    for (w, h, o) in ((.17, .052, .010), (.050, .17, .014)):
        c0, s0, q = math.cos(.13), math.sin(.13), [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
        g.poly([(hx + a_ * c0 - b_ * s0, y0 - o, zt - .165 + a_ * s0 + b_ * c0) for a_, b_ in q], tape)
    g.shift(0, 0, 0, n)


# ================================================================================================= contact sheet
def sheet_people(K):
    st = list(CAST)
    g = G('bench')
    g.box(0, X(K.W), .8, .9, 0, 6., flat('#c8c4dc', .9))
    g.quadz(0, X(K.W), -8, .8, 0, flat('#cfcbe0', .9))
    g.build()
    for i, w in enumerate(st[:12]):
        person(K, w, 28 + i * 50, .3)
    for i, w in enumerate(st[:12]):
        if HATS.get(w):
            person(K, w, 28 + i * 50, y=300, hat=HATS[w][0][2:])
    for i, w in enumerate(st[12:]):
        n = G('p' + w)
        globals()['p_salt_' + w](n, X(60 + i * 60), D(360), {})
        n.build()
        n = G('ph' + w)
        globals()['p_salt_' + w](n, X(340 + i * 60), D(360), dict(hat=1))
        n.build()


sheet_people.district = 'underline'
