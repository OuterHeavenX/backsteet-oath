"""The Big Top: its canvas, its seats and the hundred and twenty people on them.

    from kit import bigtop as bt
    bt.canvas(K, show=False); bt.tiers(K, 'w'); bt.crowd(K, 'crowd_w', (60, 316, 76, 212), bt.WEST, show=False)

People are figures of the game: they are drawn by the character generator (tools/art2/chars), but sitting, clapping and standing as a crowd does, in clothes and
hats of their own. `figures(jobs)` draws all that are missing in one go (some seconds the first time, then they lie in .cache/bigtop). One row of seats is one
picture per frame, so a hundred people are fifty cards. The cards bring their own light: `house` = colours, `show` = violet shapes with a gold edge."""
import hashlib
import json
import math
import os
import random
import subprocess
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART2 = os.path.join(os.path.dirname(HERE), 'art2', 'chars')
DEN = 4                                                          # texels a unit of every figure picture


# ================================================================================================ the pens of the character generator (own process)
def _one(job):
    """draws one figure: job = dict(base, over, pose, dog); returns nothing, writes <path>.png and .json"""
    sys.path.insert(0, ART2)
    import raster
    if not hasattr(raster.Canvas, '_plain'):
        raster.SS = 2                                             # four samples a texel are enough for somebody who sits in row D
    import gen_chars2 as g
    import poses
    path, den = job['path'], DEN
    k = max(1., den / 2 * .72)
    if not hasattr(raster.Canvas, '_plain'):
        init, fin = raster.Canvas.__init__, raster.Canvas.finish
        raster.Canvas._plain = True

        def init2(self, *a, **kw):
            init(self, *a, **kw)
            self.line_scale = k

        def fin2(self, outline_tx=2., rim=True, rim_tx=1., mirrored=None):
            fin(self, outline_tx * k, rim, rim_tx * k, mirrored)
        raster.Canvas.__init__, raster.Canvas.finish = init2, fin2
        g._plain_spec = g.spec_for
    from PIL import Image
    g.DEN = den
    tup = lambda v: tuple(tup(q) for q in v) if isinstance(v, list) else v
    if job['base'] == 'biscuit':
        r = g._dog_frame((job['pose']['anim'], job['pose']['i']))
    else:
        spec = g._plain_spec(job['base'])
        for a, v in job['over'].items():
            if a.startswith('jacket.'):
                spec['jacket'] = dict(spec['jacket'] or {}, **{a[7:]: v})
            else:
                spec[a] = tup(v)
        g.spec_for = lambda cid: spec
        fr = poses.Rx(**{a: tup(v) for a, v in job['pose'].items()})
        g.anims_for = lambda s: {'one': dict(frames=[fr], fps=5, loop=True, vel=[(0, 0)])}
        r = g.render_frame((job['base'], 'one', 0))
    im = Image.frombytes('RGBA', r[3], r[2])
    im.save(path + f'.{os.getpid()}', 'PNG')
    with open(path[:-4] + '.json', 'w') as fh:
        json.dump(dict(ox=-r[4]['ox'], oy=-r[4]['oy'], head=r[4].get('head', [0, 0, 0]), hand=r[4].get('hand', [0, 0, 0, 0])), fh)
    os.replace(path + f'.{os.getpid()}', path)


def _worker(listfile):
    from multiprocessing import Pool
    with open(listfile) as fh:
        jobs = json.load(fh)
    with Pool(4, maxtasksperchild=60) as p:
        p.map(_one, jobs, chunksize=4)


if __name__ == '__main__':
    _worker(sys.argv[1])
    sys.exit()

import bpy
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from kit import art2d
from scn import core, geo
from scn.all import *
from scn.core import hexmix
from scn.shade import Sh, cached

DIR = os.path.join(core.CACHE, 'bigtop')
FONT = lambda n, s: art2d.font(n, s)


def _job(base, pose, over=None):
    j = dict(base=base, pose=pose, over=over or {}, v=3)
    j['path'] = os.path.join(DIR, hashlib.md5(json.dumps(j, sort_keys=True).encode()).hexdigest()[:16] + '.png')
    return j


def figures(jobs):
    """draws every figure of the list that is not there yet; job = _job(base, pose, over)"""
    os.makedirs(DIR, exist_ok=True)
    miss = {j['path']: j for j in jobs if not os.path.exists(j['path'])}
    if miss:
        f = os.path.join(DIR, f'jobs_{os.getpid()}.json')
        with open(f, 'w') as fh:
            json.dump(list(miss.values()), fh)
        subprocess.run([sys.executable, os.path.abspath(__file__), f], check=True, env=dict(os.environ, OMP_NUM_THREADS='1'))
        os.remove(f)


_seen = {}


def fig(base, pose, over=None):
    """(picture, foot x, foot y, head (x, y, tilt), hand (x, y)) in texels of DEN"""
    j = _job(base, pose, over)
    if j['path'] not in _seen:
        figures([j])
        with open(j['path'][:-4] + '.json') as fh:
            m = json.load(fh)
        _seen[j['path']] = (Image.open(j['path']).convert('RGBA'), m['ox'], m['oy'], m['head'], m['hand'])
    return _seen[j['path']]


# ================================================================================================ how one sits, claps and stands up
SIT = dict(act=True, seat=11.0, hip=(-3.6, 0.0), lean=2.0, tilt=-2.0, fn=(4.4, 0.0), ff=(7.0, 0.0), hn_at=('thigh_n', .75, .6), hf_at=('thigh_f', .85, .6),
           hand_n='relax', hand_f='relax', expr='smile', look=(1.0, 0.2))
FREE = dict(SIT, hn_at=None, hf_at=None, hand_n='open', hand_f='open', eb_n='down', eb_f='down')
UPR = dict(act=True, hip=(-1.0, -17.2), lean=-2.0, tilt=-7.0, fn=(3.0, 0.0), ff=(-3.5, 0.0), hand_n='open', hand_f='open', eb_n='down', eb_f='down', expr='happy', look=(1.0, 0.0))


def poses_of(p):
    """the poses of one person: sit a, b; clap open, shut; up low, high. p may bring its own ('hold': what the hands do while sitting)"""
    q = p.get('hold') or {}
    face = p.get('face', 'smile')
    s = dict(SIT, expr=face, tilt=-2. + p.get('tilt', 0.), lean=2. + p.get('lean', 0.), **{k: v for k, v in q.items() if k not in SIT and k not in ('expr',)})
    s.update(q)
    a = dict(s)
    b = dict(s, **(p.get('b') or dict(tilt=s['tilt'] + p.get('nod', 4.), look=(1.0, .7), head=(0.0, -.3), **({'expr': p['face_b']} if 'face_b' in p else {}))))
    t = p.get('tilt', 0.)
    hi = p.get('clap_y', 0.)
    c0 = dict(FREE, hn=(7.2, -20.5 + hi), hf=(14.6, -27.5 + hi), expr=p.get('face_c', 'happy'), tilt=-4. + t, lean=1.)
    c1 = dict(FREE, hn=(11.0, -23.6 + hi), hf=(12.2, -24.6 + hi), expr=p.get('face_c', 'happy'), tilt=-1. + t, lean=3.)
    e = p.get('reach', 0.)
    u0 = dict(UPR, hn=(12.5, -34.), hf=(6.0, -36.), expr='surprised', hip=(-1., -15.8))
    u1 = dict(UPR, hn=(10.0 + e, -50.), hf=(-7.5 + e, -47.5), expr=p.get('face_u', 'laugh'))
    return dict(a=a, b=b, c0=c0, c1=c1, u0=u0, u1=u1)


NAMES = ('a', 'b', 'c0', 'c1', 'u0', 'u1')


def frame_of(p, i):
    """which pose a person has in frame i of the strip: sit 0 1, clap 2 3 4 5, up 6 7 8 9. Everybody has a beat of their own"""
    m = p['m']
    if i < 2:
        return ('a', 'b', 'a')[(i + m % 2)] if m % 5 < 3 else 'a'
    if i < 6:
        if p.get('never'):
            return ('a', 'b', 'a', 'b')[i - 2] if p['never'] == 'nod' else ('a', 'a', 'b', 'b')[i - 2]
        k = m % 10
        beat = 0 if k < 7 else 1                                                  # seven of ten are on it, three a picture late
        if k in (2, 5):
            return ('c0', 'c0', 'c1', 'c1')[(i - 2 + k) % 4]                      # slow and hearty
        return ('c1', 'c0')[(i + beat) % 2]
    if p.get('seated'):
        return 'c1' if i % 2 else 'c0'
    wave = (p['t'] * 2.4)                                                         # 0 in the west .. 1 in the east
    q = i - 6 - wave
    return 'a' if q < -.6 else 'u0' if q < .4 else 'u1' if (i + m) % 3 else 'u1'


# ================================================================================================ things people hold (drawn, not built): fn(d, S) with d = pen, S = texels a unit, (0, 0) = the hand
def pen(w, h, fn, k=4):
    """a small picture w x h units, drawn four times as large as it is used; fn(d, s) works in units from the middle"""
    s = DEN * k
    im = Image.new('RGBA', (round(w * s), round(h * s)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    o = (w / 2, h / 2)
    P = lambda *q: [((q[i] + o[0]) * s, (q[i + 1] + o[1]) * s) for i in range(0, len(q), 2)]
    fn(d, P, s)
    return im.resize((round(w * DEN), round(h * DEN)), Image.LANCZOS)


INK = '#241420'


def _shape(d, P, pts, c, s, w=.5):
    q = P(*pts)
    d.polygon(q, fill=c)
    d.line(q + [q[0], q[1]], fill=INK, width=max(1, round(w * s)), joint='curve')


def _round(d, P, x, y, r, c, s, w=.5, ry=None):
    ry = ry or r
    (x0, y0), (x1, y1) = P(x - r, y - ry, x + r, y + ry)
    d.ellipse((x0, y0, x1, y1), fill=c, outline=INK, width=max(1, round(w * s)))


def _popcorn(d, P, s):
    _shape(d, P, (-2.6, -1.5, 2.6, -1.5, 2.0, 4.6, -2.0, 4.6), '#f2ead6', s)
    for x in (-1.5, .7):
        _shape(d, P, (x, -1.4, x + 1.0, -1.4, x + .8, 4.4, x + .1, 4.4), '#c8342c', s, .01)
    for x, y in ((-1.9, -2.2), (0, -3.0), (1.8, -2.3), (-.8, -1.7), (.9, -1.8)):
        _round(d, P, x, y, 1.15, '#fff0c0', s, .3)


def _thermos(d, P, s):
    _shape(d, P, (-1.7, -3.5, 1.7, -3.5, 1.7, 5, -1.7, 5), '#2f7a5a', s)
    _shape(d, P, (-1.7, .2, 1.7, .2, 1.7, 2.2, -1.7, 2.2), '#e8d8b0', s, .2)
    _shape(d, P, (-1.9, -6.2, 1.9, -6.2, 1.9, -3.5, -1.9, -3.5), '#d8dce0', s)


def _binoc(d, P, s):                                                               # the wrong way round: the wide ends at his eyes
    _shape(d, P, (-3.4, -1.9, 3.2, -1.1, 3.2, 1.1, -3.4, 1.9), '#3a3440', s)
    _shape(d, P, (-4.2, -2.2, -3.0, -2.2, -3.0, 2.2, -4.2, 2.2), '#8a8494', s)


def _book(d, P, s):
    _shape(d, P, (-3.6, -2.6, 0, -1.8, 3.6, -2.6, 3.6, 2.2, 0, 3.0, -3.6, 2.2), '#f6eedc', s)
    for y in (-1.0, .1, 1.2):
        d.line(P(-2.8, y, -.6, y + .5), fill='#6a6a90', width=round(.35 * s))
        d.line(P(.7, y + .5, 2.7, y), fill='#6a6a90', width=round(.35 * s))


def _program(d, P, s):
    _shape(d, P, (-3.4, -4.2, 3.4, -4.2, 3.4, 4.2, -3.4, 4.2), '#f0dcae', s)
    _shape(d, P, (-2.6, -3.4, 2.6, -3.4, 2.6, -1.6, -2.6, -1.6), '#b8322c', s, .01)
    _round(d, P, 0, 1.2, 1.7, '#2a1828', s, .3)


def _umbrella(d, P, s):
    d.line(P(0, -9, 0, 9), fill=INK, width=round(1.9 * s))
    d.line(P(0, -7, 0, 8), fill='#3c4a5c', width=round(1.0 * s))
    d.arc((*P(-3.2, -12.4)[0], *P(.6, -8.2)[0]), 150, 400, fill='#7a4a28', width=round(1.1 * s))


def _knit(d, P, s):                                                                # two left sleeves
    _shape(d, P, (-4, -2, 4, -2, 6.4, 5.2, 3.6, 6, 2.2, 2, 2.0, 6.4, -.8, 6.2, -1.8, 1.4, -4, 1), '#d87a2c', s)
    for y in (-.6, 1.0):
        d.line(P(-3.2, y, 4.0, y), fill='#f4c860', width=round(.5 * s))
    d.line(P(-6, -4.4, 3, -1), fill='#e8e4e0', width=round(.45 * s))
    d.line(P(6, -4.4, -3, -1), fill='#e8e4e0', width=round(.45 * s))


def _sketch(d, P, s):
    _shape(d, P, (-5, -3.4, 4, -4.4, 5, 3.4, -4, 4.4), '#fbf6e8', s)
    d.arc((*P(-3, -1.6)[0], *P(3, 2.4)[0]), 0, 360, fill='#d8342c', width=round(.6 * s))
    d.line(P(-.4, -2.4, .1, .6), fill='#e8a028', width=round(.7 * s))


def _taffy(d, P, s):
    _shape(d, P, (-3.4, -2, 3.4, -2, 2.8, 4, -2.8, 4), '#f6b8c4', s)
    _shape(d, P, (-3.4, -2, 0, -3.4, 3.4, -2), '#fff0ea', s)


def _flag(d, P, s):                                                                # GO NICO on a broomstick; the N is the wrong way round
    d.line(P(9, 20, 9, -15), fill=INK, width=round(1.5 * s))
    d.line(P(9, 20, 9, -15), fill='#c89a5a', width=round(.7 * s))
    _shape(d, P, (8.6, -14.4, -9.6, -13.2, -8.8, -8.0, -9.6, -2.2, 8.6, -3.0), '#fbf2d8', s)
    f = art2d.font('PermanentMarker-Regular.ttf', round(5.3 * s))
    d.text(P(-3.6, -14.6)[0], 'GO', font=f, fill='#c8302c')
    im = Image.new('RGBA', (round(5.2 * s), round(7 * s)), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((round(.3 * s), 0), 'N', font=f, fill='#c8302c')
    im = im.transpose(Image.FLIP_LEFT_RIGHT)
    d._image.alpha_composite(im, tuple(round(v) for v in P(-8.8, -9.4)[0]))
    d.text(P(-4.0, -9.4)[0], 'ICO', font=f, fill='#c8302c')


THINGS = dict(popcorn=(_popcorn, 7, 11), thermos=(_thermos, 6, 14), binoc=(_binoc, 10, 6), book=(_book, 9, 7), program=(_program, 9, 10), umbrella=(_umbrella, 9, 27),
              knit=(_knit, 16, 16), sketch=(_sketch, 12, 11), taffy=(_taffy, 8, 10), flag=(_flag, 22, 42))
_th = {}


def thing(name):
    if name not in _th:
        fn, w, h = THINGS[name]
        _th[name] = pen(w, h, fn)
    return _th[name]


# ================================================================================================ who comes
SKINS, HAIRS = ('light', 'medium', 'tan', 'deep', 'light', 'medium'), ('black', 'brown', 'darkbrown', '#a4532a', '#d8a848', 'gray', 'white', 'black', 'brown')
CUTS_M, CUTS_F = ('short', 'sidepart', 'curly', 'slick', 'bald_fringe', 'combover', 'short'), ('long', 'bun', 'curly', 'ponytail', 'long')
COATS = ('#b8443a', '#3a6ea8', '#4a8a5c', '#d89a34', '#7a4a90', '#2f8a8a', '#c87048', '#5a6478', '#a8586e', '#8a6a44', '#e0c890', '#3c4c80', '#6a8a3c', '#c84a6e', '#486a6a', '#d8745a')
HATS = (('p_party', '#e8504a'), ('p_flatcap', None), ('p_woolcap', None), ('p_propeller', None), ('p_bobble', None), ('p_headscarf', None), ('p_party', '#4a90d8'), ('p_bowler', None), ('p_paper', None), ('p_party', '#58b070'))
KINDS = ('hoodie', 'cardigan', 'jacket', 'track', 'suit')


def town(seed, **kw):
    """somebody from the town: one of the four towns people in a dress of their own"""
    r = random.Random(seed * 131 + 7)
    base = ('towna', 'townb', 'townc', 'townd')[seed % 4]
    she = base == 'townd' or seed % 7 == 3
    old = r.random() < .28
    c, c2 = COATS[(seed * 5 + 3) % 16], COATS[(seed * 7 + 9) % 16]
    o = dict(skin=SKINS[(seed * 3 + seed // 4) % 6], hair=(CUTS_F if she else CUTS_M)[(seed * 2 + seed // 3) % (5 if she else 7)], hcol='gray' if old and r.random() < .6 else HAIRS[(seed * 4 + seed // 5) % 9],
             lashes=she, extras=[], band=None, shirt=r.choice(['white', '#f0e0b8', c2]), face=r.choice(['cheerful', 'neutral', 'kind', 'kind']))
    if not she:
        o['fhair'], o['fhcol'] = (r.choice([None, None, None, 'mustache']), o['hcol'])
    o['glasses'] = r.choice([None, None, None, None, 'round', 'thick'])
    o['jacket'] = dict(color=c, kind=r.choice(KINDS), sleeves='long', open=r.random() < .6, stripe=None, trim=None, length='waist', collar=None)
    if o['jacket']['kind'] == 'suit':
        o['jacket'].update(collar='lapel', open=True)
    if o['jacket']['kind'] == 'hoodie':
        o['jacket'].update(collar='hood', open=False)
    if seed % 3 == 1:
        o['hat'] = HATS[(seed // 3) % 10]
        if o['hat'][1] is None:
            o['hat'] = (o['hat'][0], 'brown')
    p = dict(base=base, over=o, face=r.choice(['smile', 'normal', 'smile', 'happy', 'listen']), tilt=r.uniform(-3, 3), lean=r.uniform(-2, 3), nod=r.choice([4., -5., 6., 3.]),
             reach=r.uniform(-1.5, 2.), clap_y=r.uniform(-2.5, 1.), k=r.choice([1., 1., .97, 1.03, .94]), face_u=r.choice(['laugh', 'happy', 'shout', 'grin']))
    if r.random() < .10:
        p['k'] = .80                                                              # a child
    if r.random() < .16 and 'hat' not in o:
        p['has'] = r.choice(['popcorn', 'program', 'taffy'])
    for a, v in kw.items():
        p[a] = v
    return p


HOLD = dict(hn_at=None, hf_at=None, hn=(9.6, -16.8), hf=(12.4, -17.4), hand_n='relax', hand_f='relax', eb_n='down', eb_f='down')
EYES = dict(hn_at=None, hf_at=None, hn=(10.6, -30.6), hf=(12.0, -31.6), hand_n='fist', hand_f='fist', eb_n='down', eb_f='down')
STILL = dict(hn_at=('thigh_n', .8, .6), hf_at=('thigh_n', .9, 1.2))


def who(base, over=None, **kw):
    """somebody the city knows"""
    return dict(dict(base=base, over=over or {}, face='smile', tilt=0., lean=0., nod=3., k=1.), **kw)


def _row(row, us, named, seed):
    out = []
    for j, u in enumerate(us):
        p = named.get(u, 0)
        if p is None:
            continue
        p = dict(p or town(seed + j))
        p.update(u=u, row=row, m=p.get('m', (seed * 3 + j * 7 + (j * j) % 5) % 10))
        out.append(p)
    return out


GANGJ = lambda c, back=None: {'jacket.color': c}
MIND = dict(never='nod', b=dict(tilt=0.))
WEST = (
    _row(0, [62, 84, 106, 128, 150, 172, 194, 216, 238, 260, 286, 308], {
        62: who('biscuit', dog=True), 84: who('alvarez', dict(extras=[]), has='program', hold=HOLD), 128: who('price', dict(hat=None, extras=[], hair='ponytail'), has='popcorn', hold=HOLD, face_b='talk'),
        150: dict(town(70), face='neutral', never='late'), 286: who('dot', has='thermos', hold=HOLD, face='happy'), 308: who('pip', has='flag', stands=True, k=.94, seated=False)}, 1)
    + _row(1, [62, 84, 106, 128, 150, 172, 194, 216, 238, 262, 284], {
        84: dict(town(12, k=.80), has='binoc', hold=EYES, never='late', face='smile'),
        106: who('dogs_flanker', None, hold=dict(HOLD, hn=(11.5, -19), hf=(14.4, -19.6)), never='late', face='smile', b=dict(hn=(12.6, -25.6), expr='happy')),
        128: who('saints_brawler', None, hold=dict(HOLD, hn=(-1., -18.6), hf=(-2.4, -18.6)), never='nod', face='grin', has2='popcorn', at=(-10.8, -17.5)),
        172: None, 262: who('otis', dict(hat=('p_motorman', 'navy')), face='smile')}, 17)
    + _row(2, [62, 82, 104, 126, 148, 170, 192, 214, 236, 258], {
        **{82 + 22 * i: town(30 + i * 3, hold=STILL, still=True, never='nod', tilt=0., lean=0., nod=0., k=1., m=3, face='normal') for i in range(6)},
        214: who('townd', dict(body='elder', hair='bun', hcol='white', glasses='round', shirt='#e8e0c8', extras=[], dress='#3c4c80', skin='light', **{'jacket.color': '#4a7a9a', 'jacket.kind': 'cardigan'}),
                 has='book', hold=HOLD, face='listen', b=dict(tilt=9., look=(.6, 1.)), never='nod'),                       # Mrs. Lind, who writes it all down for Odette
        236: who('tuck', None, has='umbrella', hold=dict(hn_at=None, hf_at=None, hn=(8.6, -19.), hf=(9.4, -20.4), lean=-3., tilt=-1., expr='normal'), never='nod', face='normal', nod=6.)}, 31)
    + _row(3, [62, 84, 106, 128, 150, 174, 196], {
        84: who('eli', None, m=1, face='grin'), 106: who('mara', None, m=1), 150: None,
        196: who('alvarez', dict(hair='bun', hcol='white', shawl='orange', dress='#7a8a58', extras=[], glasses='thick'), has='knit', hold=dict(HOLD, hn=(8.4, -16.4), hf=(12., -17.)), never='late', face='kind', b=dict(hn=(7.0, -18.2), hf=(13.2, -15.8)), k=1.06)}, 47)
    + _row(4, [64, 86, 106, 128, 150, 172], {
        128: who('townd', dict(hair='long', hcol='#a4532a', hat=('p_goodhat', 'brown'), extras=[], lashes=True, **{'jacket.color': '#7a4a90'}), bighat=True),
        150: dict(town(65), has='program', hold=dict(hn_at=None, hn=(12.5, -31.), hand_n='relax', eb_n='down'), never='late', face='wry')}, 58))
EAST = (
    _row(0, [980, 1002, 1024, 1046], {980: who('sal', None, slice=True), 1024: who('gus', None, bighat2=True), 1046: who('gus', dict(hat=None, fhair=None, shirt='#c8b080', **{'jacket.color': '#5a7a9a', 'jacket.kind': 'cardigan'}), m=6)}, 71)
    + _row(1, [980, 1002, 1024, 1046], {1002: who('hank', None, hold=dict(expr='tired', tilt=12., blink=True, look=(0., 1.)), face='tired', face_c='bliss', face_u='bliss', seated=True), 1024: None}, 77)
    + _row(2, [982, 1002, 1024, 1046], {1002: who('hollis', None, m=0, hold=dict(HOLD, hn=(11.4, -17.5))), 1024: who('rosa', dict(jacket=dict(color='#3c8a84', kind='cardigan', sleeves='long', open=True, stripe=None, trim=None, length='waist', collar=None)), m=4, has='taffy', hold=HOLD),
                                        1046: who('hollis', dict(hair='bun', hcol='white', glasses='round', lashes=True, extras=[], **{'jacket.color': '#a8586e'}), m=6, hold=dict(HOLD, hn=(12.8, -17.5)))}, 84)
    + _row(3, [996, 1018, 1040], {1018: who('kiki', None, has='sketch', hold=dict(HOLD, hn=(12.4, -18.6), hf=(9., -15.6)), never='late', b=dict(hn=(11.0, -16.2), tilt=8., look=(.6, 1.)), face='grin')}, 95)
    + _row(4, [1008, 1030, 1052], {}, 101))
FRONT = [dict(town(120 + i), m=(i * 7 + 3) % 10, back=True) for i in range(14)]


# ================================================================================================ rows of people as pictures
def rowplace(k):
    """(depth, height) of the floor under the feet of row k, in metres"""
    return .22 + .80 * k, .492 * k


def foot(k):
    d, z = rowplace(k)
    return SY(z, d)


def jobs_of(cast, show):
    out = []
    for p in cast:
        if p.get('dog'):
            out += [_job('biscuit', dict(anim='sit', i=i)) for i in (0, 1)] + [_job('biscuit', dict(anim='bark', i=i)) for i in (0, 1)]
        else:
            ps = poses_of(p)
            out += [_job(p['base'], ps[n], p['over']) for n in NAMES]
    return out


def _paste(im, pic, x, y):
    """alpha_composite that may hang over the edge"""
    x, y = round(x), round(y)
    box = (max(0, -x), max(0, -y), min(pic.width, im.width - x), min(pic.height, im.height - y))
    if box[2] > box[0] and box[3] > box[1]:
        im.alpha_composite(pic.crop(box), (max(0, x), max(0, y)))


def one(p, name, flip):
    """(picture, foot x, foot y) of one person with everything they hold, in texels"""
    if p.get('dog'):
        an = dict(a=('sit', 0), b=('sit', 1), c0=('bark', 0), c1=('bark', 1), u0=('bark', 0), u1=('bark', 1))[name]
        pic, ox, oy, _, _ = fig('biscuit', dict(anim=an[0], i=an[1]))
    else:
        if p.get('stands') and name in 'ab':
            ps = dict(UPR, hn=(9.5, -34. if name == 'a' else -37.), hf=(-4., -20.), hand_n='fist', hand_f='relax', expr='happy' if name == 'a' else 'shout')
        elif p.get('stands') and name in ('c0', 'c1'):
            ps = dict(UPR, hn=(9.5, -34. if name == 'c0' else -40.), hf=(-6., -40.), hand_n='fist', expr='shout')
        else:
            ps = poses_of(p)[name]
        pic, ox, oy, head, hand = fig(p['base'], ps, p['over'])
    M = 60
    im = Image.new('RGBA', (pic.width + 2 * M, pic.height + 2 * M), (0, 0, 0, 0))
    im.alpha_composite(pic, (M, M))
    ox, oy = ox + M, oy + M
    if p.get('dog'):
        c = pen(12, 9, lambda d, P, s: _shape(d, P, (-4.4, 3, -5, -2.6, -2.2, 0, 0, -3.6, 2.2, 0, 5, -2.6, 4.4, 3), '#f6c23c', s))
        _paste(im, c, ox + .5 * DEN - c.width / 2 + (3 * DEN), oy - 26 * DEN)
    else:
        hx, hy = ox + head[0], oy + head[1]
        h = p.get('has')
        if h and (name in 'ab' or h == 'flag'):
            t = thing(h)
            x, y = ox + hand[0], oy + hand[1]
            dx, dy = dict(popcorn=(1., -2.), thermos=(0, -2), binoc=(0, 0), book=(1, -2), program=(1., -2.5), umbrella=(0, 6), knit=(1, 2), sketch=(-2, 1), taffy=(1, -1), flag=(-9, -14))[h]
            _paste(im, t, x + dx * DEN - t.width / 2, y + dy * DEN - t.height / 2)
        if p.get('bighat') or p.get('bighat2'):                                   # a hat for two rows; a hat for two brothers
            w = 23 if p.get('bighat') else 21
            brim = pen(2 * w + 2, 17, _hat_lady if p.get('bighat') else _hat_two)
            brim = brim.rotate(-2 if p.get('bighat') else 1, Image.BICUBIC, expand=False)
            _paste(im, brim, hx + (0 if p.get('bighat') else -9.5 * DEN) - brim.width / 2, hy - 15.5 * DEN)
        if p.get('slice') and name in 'ab':
            t = pen(5, 11, lambda d, P, s: (d.line(P(0, 0, 0, 5), fill='#b8bcc4', width=round(.8 * s)), _shape(d, P, (-1.7, -5, 1.7, -5, 1.4, 0, -1.4, 0), '#d8dce4', s, .4)))
            _paste(im, t, ox + 1.5 * DEN, oy - 27 * DEN)
    k = p.get('k', 1.)
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
        ox = im.width - ox
    if k != 1.:
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        ox, oy = ox * k, oy * k
        oy += (1 - k) * 0
    return im, ox, oy


def _hat_lady(d, P, s):
    _round(d, P, 0, 3.2, 22, '#7a2f5c', s, .7, 3.6)
    _shape(d, P, (-8, 2, -7.4, -4.6, -4, -6.6, 4, -6.6, 7.4, -4.6, 8, 2), '#8c3a6c', s, .7)
    _shape(d, P, (-8, 1.8, -7.8, -.8, 7.8, -.8, 8, 1.8), '#f0d8a0', s, .3)
    for x, y, r, c in ((9, 0, 3.0, '#f2a0b8'), (12.4, 1.2, 2.3, '#f6d070'), (6.6, -2.4, 2.2, '#f6eee0')):
        _round(d, P, x, y, r, c, s, .45)
        _round(d, P, x, y, r * .35, '#b8604a', s, .1)


def _hat_two(d, P, s):
    _shape(d, P, (-20, 4.4, -19, -1.0, -12, -5.4, 0, -6.8, 12, -5.4, 19, -1.0, 20, 4.4, 0, 6.0), '#8a6444', s, .7)
    d.line(P(-19, 1.0, 0, 2.4, 19, 1.0), fill='#5c3e2c', width=round(1.2 * s))
    for x in (-13, -6, 6, 13):
        d.line(P(x, -5, x * 1.1, .8), fill='#a07a54', width=round(.5 * s))
    _round(d, P, 0, -6.8, 1.0, '#5c3e2c', s, .3)


def lamp_light(im, k, show, toward, row_y):
    """the light on a finished row. house: a little less for every row, dark toward the seats. show: violet shapes with an edge of gold toward the ring"""
    a = np.asarray(im, np.float32) / 255
    rgb, al = a[..., :3], a[..., 3]
    h = a.shape[0]
    y = (np.arange(h) - (row_y - 40 * DEN)) / (40 * DEN)                          # 0 above the heads, 1 at the feet
    fall = np.interp(y, [0, .42, .78, 1.05], [1.0, .98, .70, .58])[:, None, None]
    if not show:
        lum = rgb.mean(-1, keepdims=True)
        out = (lum + (rgb - lum) * .92) * fall * (np.array([1.08, 1.0, .88]) * (1.0 - .035 * k))
        return Image.fromarray((np.concatenate([np.clip(out, 0, 1), al[..., None]], -1) * 255 + .5).astype('uint8'))
    m = Image.fromarray((al * 255).astype('uint8'))
    e = np.zeros_like(al)
    for r, w in ((1.1, .75), (2.4, .32)):                                         # a sharp edge and a soft one
        s = ImageChops.offset(m, round(-toward * r * DEN), round(.55 * r * DEN)).filter(ImageFilter.GaussianBlur(.28 * r * DEN))
        e += w * np.clip(al - np.asarray(s, np.float32) / 255, 0, 1)
    lum = rgb @ np.array([.3, .55, .15])
    base = np.array([.125, .075, .20]) * (.35 + 1.25 * lum[..., None]) + (rgb - lum[..., None]) * .075
    out = np.clip(base, 0, 1) * (.55 + .45 * fall) * (1.0 - .06 * k) + e[..., None] * np.array([1.65, 1.08, .42]) * fall * (1.0 - .11 * k)
    out = np.minimum(out, np.array([.84, .60, .40]))
    return Image.fromarray((np.concatenate([np.clip(out, 0, 1), al[..., None]], -1) * 255 + .5).astype('uint8'))


def row_picture(cast, k, i, x0, x1, show, flip, toward):
    """row k in frame i as a picture from x0 to x1, 66 units high, feet 4 above its lower edge"""
    ps = sorted((p for p in cast if p['row'] == k), key=lambda p: -p['u'] * toward)
    f = os.path.join(DIR, 'row_' + hashlib.md5((_code() + json.dumps([ps, k, i, x0, x1, show, flip, toward], sort_keys=True)).encode()).hexdigest()[:16] + '.png')
    if os.path.exists(f):
        return f
    im = Image.new('RGBA', (round((x1 - x0) * DEN), 66 * DEN), (0, 0, 0, 0))
    fy = 62 * DEN
    for p in ps:
        n = frame_of(p, i)
        pic, ox, oy = one(p, n, flip != p.get('turn', False))
        if n[0] in 'abc' and not p.get('dog') and not p.get('stands') and p.get('k', 1.) < .9:
            oy += 4.5 * DEN                                                       # children sit on something
        sh = Image.new('RGBA', pic.size, (20, 8, 24, 0))                          # everybody darkens the neighbour a little
        sh.putalpha(pic.getchannel('A').filter(ImageFilter.GaussianBlur(1.1 * DEN)).point(lambda v: v * .42))
        _paste(im, sh, (p['u'] - x0) * DEN - ox - .8 * DEN, fy - oy + 1.0 * DEN)
        _paste(im, pic, (p['u'] - x0) * DEN - ox, fy - oy)
        if p.get('has2'):
            t = thing(p['has2'])
            t = t.transpose(Image.FLIP_LEFT_RIGHT) if flip else t
            _paste(im, t, (p['u'] - x0 + p['at'][0]) * DEN - t.width / 2, fy + p['at'][1] * DEN - t.height / 2)
        if p['base'] == 'mara' and n in ('a', 'b'):                               # one coat for two
            c = pen(40, 21, _coat)
            _paste(im, c, (p['u'] - 11 - x0) * DEN - c.width / 2, fy - 28.5 * DEN)
    im = lamp_light(im, k, show, toward, fy)
    im.save(f + f'.{os.getpid()}', 'PNG')
    os.replace(f + f'.{os.getpid()}', f)
    return f


def _coat(d, P, s):
    _shape(d, P, (-17, -5.5, -10, -9.4, 0, -7.0, 10, -9.4, 17, -5.5, 19, 10, -19, 10), '#6a4a34', s, .7)
    d.line(P(0, -7, -.6, 10), fill='#4a3024', width=round(.6 * s))
    for y in (-3, 1.5, 6):
        d.line(P(-17.6, y, 17.6, y), fill='#8a6446', width=round(.4 * s))
    _shape(d, P, (-6, -9.0, 0, -7, 6, -9.0, 4, -4.4, -4, -4.4), '#e0b070', s, .4)


def _code():
    global _src
    if '_src' not in globals():
        import inspect
        _src = hashlib.md5(''.join(inspect.getsource(f) for f in (one, lamp_light, row_picture, frame_of, poses_of, _coat, _hat_lady, _hat_two)).encode()).hexdigest()
    return _src


def lit_card(path, x0, y0, w, h, d, k=1., name='people'):
    """a picture with its own light at screen x0, y0 (units), d metres deep. Throws no shadow, takes no light"""
    o = card(path, X(x0 + w / 2), Z(y0 + h / 2, d), w / S, h / S / CT, y=d, name=name + ' card noink')
    o.data.materials.clear()
    o.data.materials.append(backdrop(path, k))
    for a in ('visible_shadow', 'visible_diffuse', 'visible_glossy'):
        setattr(o, a, False)
    return o


def crowd(K, name, regions, cast, show=False, flip=False, strength=1., still=False):
    """people in rows. regions = the pieces of screen that become strips, all called `name`; acts sit, clap (only in the show), up"""
    toward = -1 if flip else 1
    lo, hi = min(p['u'] for p in cast), max(p['u'] for p in cast)
    for p in cast:
        p['t'] = (p['u'] - lo) / max(1, hi - lo)
    order = list(range(10)) if show else [0, 1, 6, 7, 8, 9]
    if still:
        order = [0]
    figures(jobs_of(cast, show))
    x0, x1 = lo - 40, hi + 40
    cards = []
    for i in order:
        cards.append([])
        for k in sorted({p['row'] for p in cast}):
            d, z = rowplace(k)
            cards[-1].append(lit_card(row_picture(cast, k, i, x0, x1, show, flip, toward), x0, SY(z, d) - 62, x1 - x0, 66, d, strength, f'{name} {k} {i}'))

    def pose(i):
        for j, q in enumerate(cards):
            for o in q:
                o.hide_render = j != i
    if still:
        return pose(0)
    acts = dict(sit=[0, 2, 1.3], clap=[2, 6, 8], up=[6, 10, 8]) if show else dict(sit=[0, 2, 1.3], up=[2, 6, 8])
    for n, b in enumerate(regions):
        K.anim(f'{name}_{n}' if len(regions) > 1 else name, b, len(order), 2, pose, acts=acts)
        K.anims[-1]['more']['name'] = name                                        # the script calls all pieces by one name


# ================================================================================================ the canvas
CROWN = (640., -60.)
EDGE = 96.                                                        # where the cone meets the hanging wall
REDS = ('#b23a34', '#a8332f', '#ba4238', '#ae3630', '#b43c3a', '#a03030', '#bc443a')
CREAMS = ('#ecd6ae', '#e6cda2', '#efdcb8', '#e8d2aa')


def back(u):
    """depth of the canvas wall behind screen x u: the tent is round, so it comes nearer at the ends"""
    return 5.3 - 1.1 * min(1.2, abs(u - 640) / 660.) ** 2


@cached
def sail(c='#b23a34', show=False, wall=False):
    """old cotton duck, waxed and washed: weave, streaks that run up to the crown, light that comes through it. show: aubergine, only what hangs over the ring glows"""
    s = Sh('sail')
    p = s.xyz(s.pos())
    u = s.mul(p[0], S)
    y = s.sub(s.sub(core.P.foot, s.mul(p[2], S * core.CT)), s.mul(p[1], S * core.ST))
    dx, dy = s.sub(u, CROWN[0]), s.sub(y, CROWN[1])
    ang = s.ma('ARCTAN2', dx, s.mx(dy, 1.))
    r = s.ma('SQRT', s.add(s.mul(dx, dx), s.mul(s.mul(dy, dy), 9.)))              # wide: the glow of the crown is as wide as the ring
    streak = s.noise(s.vec(s.mul(ang, 46.), s.mul(r, .0035), 0.), 1., 4)
    if wall:
        streak = s.noise(s.vec(s.mul(p[0], 5.), s.mul(p[2], .5), 0.), 1., 4)
    stain = s.noise(s.pos(), .55, 5, .62)
    col = s.times(lin(c), s.mix(s.smooth(streak, .28, .72), (.70, .68, .70), (1.14, 1.12, 1.08)))
    col = s.mix(s.mul(s.smooth(stain, .52, .74), .32), col, lin('#6a3a34'))
    near = s.sub(1., s.smooth(r, 60., 620.))
    if show:
        col = s.mix(.62, col, lin('#4a2058'))
        over = s.sub(1., s.smooth(s.absv(dx), 120., 430.))
        k = s.add(.012, s.add(s.mul(s.mul(over, near), .30), s.mul(near, .06)))
        if wall:
            k = .012
        em = s.mix(.45, col, lin('#ff9a70')) if not wall else col
        return s.pbr(col, .95, normal=s.bump(streak, .3, .02), emit=em, estr=k, spec=.05)
    k = s.add(.04, s.mul(near, .42)) if not wall else .05
    return s.pbr(col, .95, normal=s.bump(streak, .3, .02), emit=s.mix(.25, col, lin('#ffc070')), estr=k, spec=.08)


def cone(u, q, bulge=0.):
    """point of the canvas: u = x at its lower edge, q = 0 there .. 1 at the crown"""
    d0 = back(u)
    a = (X(u), d0, Z(EDGE + 8. * min(1.2, abs(u - 640) / 660.) ** 2, d0))
    b = (X(CROWN[0]), 2.8, Z(CROWN[1], 2.8))
    sag = .55 * math.sin(math.pi * min(1., q * 1.02)) ** 1.1
    return a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q - bulge * .6, a[2] + (b[2] - a[2]) * q - sag - bulge


def on_canvas(u, y):
    """(depth, tilt in radians) of the canvas at a screen point, so that patches lie on it"""
    q = (EDGE + 4 - y) / (EDGE + 4 - CROWN[1])
    q = min(.97, max(.0, q))
    u0 = CROWN[0] + (u - CROWN[0]) / max(.06, 1 - q)
    x, d, z = cone(u0, q, .16 * (1 - q))
    return d - .42, math.atan2(u - CROWN[0], y - CROWN[1])


def canvas(K, show=False, n=26, x0=-40., x1=1320.):
    """the tent from inside: a cone of n lanes that all run to one point above the picture, the wall that hangs from its edge, seams, stitches, scallops, ropes"""
    g, w = G('canvas'), G('canvas wall')
    seam, st_ = G('canvas seams'), G('stitches noink')
    dark, thread = flat('#6a2a2c' if not show else '#2a1434', .9), flat('#f4e6c4' if not show else '#5a3a5c', .9)
    main = (x1 - x0) / n
    r = random.Random(26)
    far = (main * 1.5, main * 2.2, main * 3.4, main * 5.5, main * 10, main * 22, main * 60)      # the round tent comes on toward us: lanes that fill the upper corners
    lanes = [(x0 + i * main, main) for i in range(n)]
    a = x0
    for k, w_ in enumerate(far):
        a -= w_
        lanes += [(a, w_), (x0 + x1 - a - w_, w_)]
    for i, (a, step) in enumerate(lanes):
        side = i >= n
        if side:
            i = (i - n) // 2 + (1 if (i - n) % 2 == 0 else 0)                         # goes on in the same turn of red and cream
        c = REDS[(i * 3) % 7] if i % 2 == 0 else CREAMS[(i // 2 * 3) % 4]
        deep = .20 + r.uniform(-.05, .09)
        ph = r.uniform(-.12, .12)

        def lane(p, q, a=a, deep=deep, ph=ph):
            return cone(a + step * p, q * .985, deep * math.sin(math.pi * p) * (1 - q) ** .8 * (1. + .35 * math.sin(math.pi * 2 * (q + ph))))
        g.sheet(lane, 8, 18, sail(c, show))
        if side:
            continue

        def hang(p, q, a=a, i=i):
            u = a + step * p
            d = back(u) + .02 - .09 * math.sin(math.pi * 2 * p + .4 * math.sin(i)) * (1 - .5 * q) - .05 * math.sin(math.pi * 6 * p + i)
            z1 = cone(u, 0)[2] + .02
            return X(u), d, z1 * q
        w.sheet(hang, 12, 6, sail(c, show, True))
        pts = [cone(a, q / 14 * .98, -.02) for q in range(15)]
        seam.tube([(x, d - .05, z - .03) for x, d, z in pts], [.030 * (1 - q / 15 * .7) + .006 for q in range(15)], dark, 5)
        for j in range(46):                                                       # two rows of stitches beside every seam
            q = (j + .5) / 46
            q = q * .9
            for sd in (-1, 1):
                x, d, z = cone(a + sd * 2.6, q, .02)
                x2, d2, z2 = cone(a + sd * 2.6, q + .010, .02)
                t = .010
                st_.poly([(x - t, d - .10, z), (x + t, d - .10, z), (x2 + t, d2 - .10, z2), (x2 - t, d2 - .10, z2)], thread)
        z1 = cone(a, 0)[2]                                                        # the scalloped border over the joint
        for h in range(2):
            u0 = a + step * h / 2
            m = sail(CREAMS[0] if (i + h) % 2 else REDS[0], show, True)
            d = back(u0 + step / 4) - .16
            za = Z(EDGE + 8. * ((u0 + step / 4 - 640) / 660.) ** 2, back(u0)) + .06
            xa, xb = X(u0), X(u0 + step / 2)
            xm, rr = (xa + xb) / 2, (xb - xa) / 2
            w.slab([(xm + rr * math.cos(t), za - .16 + .24 * math.sin(t)) for t in (math.pi + math.pi * e / 8 for e in range(9))] + [(xb, za + .04), (xa, za + .04)], d - .02, d, m)
            seam.tube([(xm + rr * math.cos(t), d - .03, za - .16 + .24 * math.sin(t)) for t in (math.pi + math.pi * e / 8 for e in range(9))], .016, gold(show), 5)
        seam.tube([(X(a + step * e / 4), back(a + step * e / 4) - .20, Z(EDGE + 8. * ((a + step * e / 4 - 640) / 660.) ** 2, back(a + step * e / 4)) + .10) for e in range(5)], .030, gold(show), 6)
    for q in (g, w, seam, st_):
        q.build()


@cached
def gold(show=False):
    s = Sh('gold')
    col = s.mix(s.noise(s.uv(), 9., 4), lin('#b87a24'), lin('#ffd470'))
    return s.pbr(col, .32, .5, emit=col, estr=.03 if show else .14)


# ================================================================================================ the seats: every row from another street
def _bench(g, u0, u1, k, show):
    """green park benches from Meridian Plaza"""
    d, z = rowplace(k)
    m, iron_ = paint('#3f7a4e', .5, .5, .5, under='#7a6a50'), flat('#1c2a26', .5)
    n = max(1, round((u1 - u0) / 86))
    w = (u1 - u0) / n
    for i in range(n):
        a, b = X(u0 + i * w + 2), X(u0 + (i + 1) * w - 2)
        for j in range(4):
            g.box(a, b, d + .02 + j * .11, d + .10 + j * .11, z + .39, z + .425, m)
        for j in range(4):
            g.box(a, b, d + .47 + j * .02, d + .50 + j * .02, z + .52 + j * .125, z + .61 + j * .125, m)
        for x in (a + .05, b - .05, (a + b) / 2):
            g.box(x - .025, x + .025, d + .0, d + .54, z + .34, z + .388, iron_)
            g.tube([(x, d + .04, z), (x, d + .10, z + .2), (x, d + .03, z + .36)], .022, iron_, 6)
            g.tube([(x, d + .52, z), (x, d + .46, z + .34), (x, d + .58, z + 1.02)], .022, iron_, 6)
            g.tube([(x, d + .02, z + .40), (x, d + .0, z + .58), (x, d + .16, z + .64), (x, d + .46, z + .62)], .018, iron_, 6)


def _stools(g, us, k, show):
    """red stools from Dot's counter"""
    d, z = rowplace(k)
    red, ch = paint('#c8302c', .25, .15, .2, coat=.6), chrome()
    for u in us:
        g.lathe([(.17, 0), (.17, .02), (.04, .05), (.035, .32), (.10, .35)], X(u), d + .22, z, ch, 16)
        g.lathe([(.185, .35), (.20, .37), (.20, .385), (.185, .39)], X(u), d + .22, z, ch, 20)
        g.lathe([(.19, .39), (.205, .42), (.18, .46), (0, .47)], X(u), d + .22, z, red, 20)


def _plush(g, us, k, show):
    """burgundy plush from the ORPHEUM, with number plates"""
    d, z = rowplace(k)
    m, m2, gd = cloth('#7a2236'), cloth('#8e2c42'), brass()
    for i, u in enumerate(us):
        x, w = X(u), .36
        prof = [(x - w, z + .12), (x + w, z + .12), (x + w, z + .86), (x + w * .8, z + 1.0), (x + w * .35, z + 1.07), (x, z + 1.09), (x - w * .35, z + 1.07), (x - w * .8, z + 1.0), (x - w, z + .86)]
        g.slab(prof, d + .42, d + .56, m)
        g.slab([(x + (a - x) * .82, z + .12 + (b - z - .12) * .93) for a, b in prof], d + .37, d + .42, m2)
        g.box(x - w * .9, x + w * .9, d + .02, d + .42, z + .30, z + .42, m2)
        for sd in (-1, 1):
            g.box(x + sd * w - .035, x + sd * w + .035, d + .02, d + .50, z + .10, z + .60, wood('#4a2a20', .3, .4, .2))
        g.lathe([(.062, 0), (.062, .012), (0, .014)], x, d + .365, z + .98, gd, 14, 'y')


def _crates(g, us, k, show):
    """fish crates with cushions"""
    d, z = rowplace(k)
    r = random.Random(4)
    for i, u in enumerate(us):
        x, m = X(u), wood(('#b89a6a', '#a8885c', '#c0a478')[i % 3], .5, .8, .7)
        for j in range(3):
            g.box(x - .33, x + .33, d + .02, d + .05, z + .02 + j * .125, z + .125 + j * .125, m)
        for sx in (-.31, .31):
            g.box(x + sx - .03, x + sx + .03, d - .0, d + .5, z, z + .38, m)
        g.box(x - .33, x + .33, d + .02, d + .5, z + .36, z + .385, m)
        g.sheet(lambda p, q: (x - .30 + .60 * p, d + .04 + .44 * q, z + .385 + .10 * (math.sin(math.pi * p) * math.sin(math.pi * q)) ** .4), 8, 6, cloth(('#3a7a9a', '#d8a040', '#b84a5a', '#5a8a4a')[(i * 3) % 4]))
        if i % 2:                                                                 # a second crate as a back
            for j in range(4):
                g.box(x - .30, x + .30, d + .52, d + .55, z + .40 + j * .15, z + .52 + j * .15, m)


def _rattan(g, u0, u1, k, show):
    """rattan bench of Number 9"""
    d, z = rowplace(k)
    a, b = X(u0), X(u1)
    m, fr = _weave('#d8a850'), wood('#7a4a28', .3, .35, .2)
    g.box(a, b, d + .05, d + .50, z + .28, z + .42, m)
    g.box(a, b, d + .50, d + .58, z + .42, z + 1.12, m)
    g.box(a - .03, b + .03, d + .48, d + .60, z + 1.12, z + 1.19, fr)
    for i in range(4):
        x = a + (b - a) * i / 3
        g.box(x - .035, x + .035, d + .46, d + .62, z, z + 1.20, fr)
        g.tube([(x - .25, d + .54, z + 1.18), (x - .2, d + .54, z + 1.28), (x + .2, d + .54, z + 1.28), (x + .25, d + .54, z + 1.18)], .016, brass(), 6)


@cached
def _weave(c='#d8a850'):
    s = Sh('rattan')
    p = s.xyz(s.uv())
    a, b = s.ma('SINE', s.mul(p[0], 95.)), s.ma('SINE', s.mul(p[1], 95.))
    v = s.smooth(s.mul(a, b), -.5, .5)
    return s.pbr(s.times(lin(c), s.mix(v, (.62, .58, .5), (1.1, 1.08, 1.02))), .6, normal=s.bump(v, .4, .01), spec=.3)


def _deck(g, us, k, show):
    """striped deck chairs"""
    d, z = rowplace(k)
    fr = wood('#c89a60', .3, .6, .4)
    cs = (('#2f7ab0', '#f2ead6'), ('#e0a030', '#f2ead6'), ('#3a9a78', '#f2ead6'), ('#d84a5a', '#f2ead6'))
    for i, u in enumerate(us):
        x = X(u)
        for sd in (-1, 1):
            g.rod((x + sd * .30, d - .02, z + .02), (x + sd * .30, d + .62, z + 1.08), .022, fr, 6)
            g.rod((x + sd * .27, d + .55, z + .02), (x + sd * .27, d + .02, z + .46), .020, fr, 6)
        g.rod((x - .31, d + .62, z + 1.08), (x + .31, d + .62, z + 1.08), .024, fr, 6)
        n = 7
        for j in range(n):
            a = x - .26 + .52 * j / n
            g.sheet(lambda p, q, a=a: (a + .52 / n * p, d + .06 + .54 * q, z + .44 + .62 * q - .20 * math.sin(math.pi * q)), 1, 8, cloth(cs[i % 4][j % 2]))


def _gym(g, u0, u1, k, show):
    """gym benches from the rec center"""
    d, z = rowplace(k)
    a, b = X(u0), X(u1)
    g.box(a, b, d + .04, d + .42, z + .36, z + .42, wood('#d8a860', .2, .35, .3))
    for q, c in ((.10, '#2f6ab0'), (.30, '#c8302c')):
        g.box(a, b, d + q, d + q + .03, z + .421, z + .424, flat(c))
    for i in range(3):
        x = a + .2 + (b - a - .4) * i / 2
        g.box(x - .04, x + .04, d + .06, d + .40, z, z + .36, wood('#a87a40', .3, .5, .3))


def _drums(K, g, u0, u1, k, show):
    """planks on oil drums"""
    d, z = rowplace(k)
    n = 3
    for i in range(n):
        u = u0 + (u1 - u0) * (i + .5) / n
        c = ('#2f5a78', '#b8562c', '#4a6a4a')[i]
        g.lathe([(.26, 0), (.27, .01), (.26, .03), (.26, .11), (.275, .125), (.26, .14), (.26, .24), (.275, .255), (.26, .27), (.26, .36), (0, .36)], X(u), d + .28, z, paint(c, .4, .6, .6), 22)
    for j in range(2):
        g.box(X(u0), X(u1), d + .02 + j * .26, d + .25 + j * .26, z + .365, z + .42, wood(('#9a7a54', '#8a6a48')[j], .5, .8, .6))


def _bollards(g, us, k, show):
    """bollards with life vests"""
    d, z = rowplace(k)
    ir, vest = paint('#3a4450', .5, .5, .5), cloth('#e8702c')
    for u in us:
        x = X(u)
        g.lathe([(.22, 0), (.20, .04), (.14, .10), (.13, .28), (.21, .33), (.22, .38), (.15, .42), (0, .43)], x, d + .24, z, ir, 20)
        for sd in (-1, 1):
            g.box(x + sd * .15 - .11, x + sd * .15 + .11, d + .40, d + .50, z + .42, z + .92, vest)
        for q in (.55, .72):
            g.box(x - .27, x + .27, d + .39, d + .398, z + q, z + q + .05, flat('#f2ead6'))


def _pew(g, u0, u1, k, show):
    """one church pew, nobody knows whose"""
    d, z = rowplace(k)
    a, b, m = X(u0), X(u1), wood('#5a3020', .3, .35, .25)
    g.box(a, b, d + .04, d + .46, z + .37, z + .42, m)
    g.box(a, b, d + .48, d + .54, z + .10, z + 1.10, m)
    g.box(a - .04, b + .04, d + .45, d + .58, z + 1.10, z + 1.16, m)
    for x in (a, b):
        g.slab([(x - .05, z), (x + .05, z), (x + .05, z + 1.22), (x, z + 1.34), (x - .05, z + 1.22)], d + .0, d + .60, m)
    n = 7
    for i in range(n):
        x = a + (b - a) * (i + .5) / n
        g.ring(x, 0, z + .86, .07, .095, d + .465, d + .48, m, 14)


ROWS_W = ((60, 316), (60, 294), (60, 272), (60, 214), (60, 184))
ROWS_E = ((964, 1062), (964, 1062), (972, 1062), (984, 1062), (996, 1062))


def tiers(K, side='w', show=False):
    """five rows of steps with the chairs that every street has brought along"""
    rows, cast = (ROWS_W, WEST) if side == 'w' else (ROWS_E, EAST)
    step, nose, front = wood('#7a4a34', .5, .7, .6), paint('#a8342e', .5, .6, .5, under='#5a3a30'), paint('#5c2430', .6, .6, .6, under='#8a5a40')
    g, q = G('tiers ' + side), G('seats ' + side)
    for k in range(1, 5):
        d, z = rowplace(k)
        a, b = X(rows[k][0] - 3), X(rows[k][1] + 4)
        g.box(a, b, d - .20, d + .62, 0, z - .05, front, top=step)
        g.box(a - .01, b + .01, d - .24, d + .62, z - .05, z, step)
        g.box(a - .012, b + .012, d - .25, d - .235, z - .055, z + .004, nose)
        n = max(2, round((b - a) / 1.1))
        for i in range(n + 1):
            x = a + (b - a) * i / n
            g.box(x - .03, x + .03, d - .215, d - .19, 0, z - .06, nose)
    g.build()
    us = {k: [p['u'] for p in cast if p['row'] == k] for k in range(5)}
    every = lambda k, a, st_=22: [a + st_ * i for i in range(int((rows[k][1] - a) / st_) + 1)]
    if side == 'w':
        _bench(q, 60, 316, 0, show)
        _stools(q, [u + 1 for u in (62, 84, 106, 128, 150, 172, 194, 216, 238, 262, 284)], 1, show)
        _plush(q, [62, 82, 104, 126, 148, 170, 192, 214, 236, 258], 2, show)
        _crates(q, [62, 84, 106, 128, 150, 174, 197], 3, show)
        _rattan(q, 60, 184, 4, show)
    else:
        _deck(q, [980, 1002, 1024, 1046], 0, show)
        _gym(q, 966, 1062, 1, show)
        _drums(K, q, 973, 1062, 2, show)
        _bollards(q, [996, 1018, 1040], 3, show)
        _pew(q, 1000, 1060, 4, show)
        text('YARD 6', X(1020), rowplace(2)[1] + .20, .11, flat('#f0e8d0'), 'StardosStencil-Bold.ttf', y=rowplace(2)[0] - .001, ext=.001, bev=0., name='letters sharp flat')
    q.build()


# ================================================================================================ people of the evening who are not in the rows
def player(K, name, base, frames, u, y, d, region, acts, show=False, over=None, flip=False, k=1., dim=1., extra=None, warm=(1., .95, .86), edge=None, gate=None):
    """somebody who works here, as a strip: frames = list of poses (or None = the last one), foot at screen u, y, d metres deep. extra(im, ox, oy, head, hand, i) draws into the picture"""
    figures([_job(base, f, over) for f in frames])
    objs = []
    for i, f in enumerate(frames):
        pic, ox, oy, head, hand = fig(base, f, over)
        M = 40
        im = Image.new('RGBA', (pic.width + 2 * M, pic.height + 2 * M), (0, 0, 0, 0))
        im.alpha_composite(pic, (M, M))
        ox, oy = ox + M, oy + M
        if extra:
            im = extra(im, ox, oy, (ox + head[0], oy + head[1], head[2]), (ox + hand[0], oy + hand[1]), i) or im
        if flip:
            im, ox = im.transpose(Image.FLIP_LEFT_RIGHT), im.width - ox
        a = np.asarray(im, np.float32) / 255
        rgb, al = a[..., :3], a[..., 3]
        out = rgb * np.array(warm) * dim
        if edge:
            toward, col, w = edge
            m = Image.fromarray((al * 255).astype('uint8'))
            s = ImageChops.offset(m, round(-toward * 1.2 * DEN), round(.6 * DEN)).filter(ImageFilter.GaussianBlur(.4 * DEN))
            out = out + (np.clip(al - np.asarray(s, np.float32) / 255, 0, 1) * w)[..., None] * np.array(lin_(col))
        im = Image.fromarray((np.concatenate([np.clip(out, 0, 1), al[..., None]], -1) * 255 + .5).astype('uint8'))
        p = os.path.join(DIR, 'pl_' + hashlib.md5(im.tobytes()).hexdigest()[:16] + '.png')
        if not os.path.exists(p):
            im.save(p + f'.{os.getpid()}', 'PNG')
            os.replace(p + f'.{os.getpid()}', p)
        w, h = im.width * k / DEN, im.height * k / DEN
        objs.append(lit_card(p, u - ox * k / DEN, y - oy * k / DEN, w, h, d, 1., f'{name} {i}'))

    def pose(i):
        for j, o in enumerate(objs):
            o.hide_render = j != i
    if len(objs) == 1:
        return pose(0)
    K.anim(name, region, len(objs), 6, pose, extra=bool(gate), acts=acts, **(gate or {}))
    return objs


def lin_(c):
    return tuple(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))
