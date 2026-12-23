"""The Bore: an iron tube that does not end, and in its wall, cut clean through and numbered, a whale.

THE PICTURE: ring after ring of cast iron, one long quiet beat, broken three times by something round: the whale (x 180-550), the shield of the machine that dug
the tunnel (x 952-1128), three black doors (x 1432-1828). Two halves for the two stops: whale and props in the west, shield and signal box in the east.

THE LIGHT: twelve small lamps in a row, one for every lamp of the line, each with its pool on the floor. They come nearer and nearer to nothing in the west, where the next
station breathes a little cold light. dry: ochre and brass. `wet`: every other lamp is dead, black iron, the whole tube hangs upside down in a skin of water. `deep`: white
paint, rust in tongues, blue glass lamps, two deadlights with the sea in them.

THE STORIES
S1 somebody has turned the bench so that it faces the whale. S2 the skull wears spectacles; the glass is clean. S3 the ninth rib is splinted, the knot is a bow.
S4 an empty fish crate with today's delivery on it. S5 a root: DO NOT CUT. THIS IS A TREE. S6 under the tarpaulin a curve of brass: the eighth window.
S7 a child's mitten on the eleventh sleeve. S8 WHEN? KELLY WED. REED THU., and a ring around DOYLE FRI. S9 one ring has a trouser button instead of a penny.
S10 three sills, the middle one worn deepest, by feet that wanted the easy way."""
import contextlib
import math
import random

from district import sea_line as sl
from kit import bore as bo
from kit import shopfit as sf
from kit import under as ul
from kit.arch import *
from scn import core
from scn.all import *
from scn.shade import Sh, cached

DISTRICT = 'sea_line'
FOOT = 214
HO = sl.HOURS['sx_bore']
LOOK, META, LIGHTMAP = sl.hour('sx_bore', 'dry')
PREVIEW = ['nico']

IDS = 'sx_salt_open sx_canal_open sx_kettle_open sx_sea_open sx_day sx_through sx_lost5 sx_lost10 sx_asleep sx_records sx_late15 sx_depth6'.split()
LAMPS = [(u, 62 if u in (1480, 1630, 1780) else 88, 89 + i, IDS[i]) for i, u in enumerate((1780, 1630, 1480, 1360, 1200, 1040, 880, 720, 560, 400, 240, 80))]
DEAD = (240, 560, 880, 1200, 1480, 1780)                             # in the mood wet
DOORS = (1480, 1630, 1780)
NICHE = bo.arch(105, 45, 123, 34)
WEST = bo.arch(24, 27, 112, 27)
WHALE = bo.whale_hole(190, 540)
HOLES = [WEST, NICHE, WHALE, *[bo.arch(u, 48, 126, 46) for u in DOORS], bo.arch(1890, 27, 118, 14), bo.oval(958, 1122, 44, 200, 2.)]
MARK = 'PermanentMarker-Regular.ttf'
GREEN = '#1c3a30'
T = None


def M(K):
    return K.mood or 'dry'


def pick(K, dry, wet, deep):
    return dict(dry=dry, wet=wet, deep=deep)[M(K)]


def light(K):
    sl.light(K, .92, .62)


def wet_light(K):
    sl.light(K, .84, .56)


def deep_light(K):
    sl.light(K, .60, .50)


STATES = dict(
    bulbs=dict(region=(0, 1920, 38, 112), requires='sx_day'),                                   # the good-bye run: coloured bulbs along the crown
    daily=dict(region=(330, 410, 170, 214), requires='line:services>=30'),                      # a second line under the plate of the whale
)
MOODS = dict(wet=dict(requires='never', light=wet_light, **HO['wet']), deep=dict(requires='never', light=deep_light, **HO['deep']))


@contextlib.contextmanager
def own(K, seed):
    """a part with its own dice, so that what comes after it is the same whether it is built or not"""
    s = K.rng.getstate()
    K.rng.seed(seed)
    try:
        yield
    finally:
        K.rng.setstate(s)


def poses(K, name, region, frames, fps, build, **more):
    sets = []
    for i in range(frames):
        with grab() as o:
            build(i)
        sets.append(o)

    def pose(i):
        for j, o in enumerate(sets):
            for b in o:
                b.hide_render = j != i
    K.anim(name, region, frames, fps, pose, **more)


def board(path, u, y, w, h, d, rot=0., name='board', **k):
    return geo.card(path, X(u), Z(y, d), X(w), h / 26.63, d, rot=rot, name=name + ' solid sharp', **k)


# ================================================================================================= pictures
@ul.drawn
def line_enamel(lines, w=600, h=120, size=.62, bg=GREEN, fg='#f2ecd8', rule='#d8a84a'):
    """the hand of the line: white capitals on bottle green, a thin gold rule"""
    p = ul.Pen(w, h, bg)
    m = h * .07
    p.rect(m, m, w - m, h - m, None, 5, rule, max(2, h * .025))
    lines = (lines,) if isinstance(lines, str) else lines
    n = len(lines)
    for i, t in enumerate(lines):
        p.text(t, 'Federo', h * size / n * 1.15, w / 2, h * (i + .5) / n * .84 + h * .08, fg, w * .88)
    return ul._enamel(p.done(), 3, .18)


@ul.drawn
def paper(lines, w=300, h=200, bg='#efe4c8', fg='#2a2220', font='PermanentMarker', red=None, pin=True, top=.0):
    p = ul.Pen(w, h, bg)
    n, h1 = len(lines), h * (1 - top)
    for i, t in enumerate(lines):
        p.text(t, font, h1 / n * .74, w / 2, h * top + h1 * (i + .52) / n, red if red and i == n - 1 else fg, w * .88)
    if pin:
        p.ell(w / 2, 10, 7, 7, '#c23a30')
    return p.done()


@ul.drawn
def gauge(w=200, h=200):
    p = ul.Pen(w, h, (0, 0, 0, 0))
    p.ell(100, 100, 98, 98, '#f2ead2')
    p.pie(100, 100, 84, 84, 180, 235, '#e0a08a')
    p.pie(100, 100, 84, 84, 235, 360, '#c8d8b8')
    p.ell(100, 100, 58, 58, '#f2ead2')
    p.text('THIRSTY', 'BebasNeue', 34, 58, 128, '#a82a22', 74)
    p.text('NOT', 'BebasNeue', 32, 146, 116, '#2a4a34', 50)
    p.text('THIRSTY', 'BebasNeue', 32, 144, 146, '#2a4a34', 74)
    return p.done()


@ul.drawn
def crest(w=132, h=360):
    """the low wave that runs across the wet floor: a soft bow of light with a finer one behind it"""
    import numpy as np
    from PIL import Image
    y, x = np.mgrid[0:h, 0:w].astype(float)
    t = y / h
    a = np.zeros((h, w))
    for x0, s0, k in ((86, 7.5, .30), (81, 2.6, .30), (56, 5., .14)):
        c = x0 - 30 * (2 * t - 1) ** 2 + 3.5 * np.sin(t * 17 + x0) + 2 * np.sin(t * 41)
        a += k * np.exp(-((x - c) / s0) ** 2) * (.62 + .38 * np.sin(t * 23 + x0 * .7))
    a *= np.clip(np.sin(np.pi * t), 0, 1) ** .7
    im = np.zeros((h, w, 4), np.uint8)
    im[..., :3] = (150, 226, 210)
    im[..., 3] = np.clip(a, 0, 1) * 255
    return Image.fromarray(im, 'RGBA')


@ul.drawn
def paws(w=700, h=180, seed=3):
    """a cat has crossed the wet cement in 1937, and changed its mind once"""
    p, r = ul.Pen(w, h, (0, 0, 0, 0)), random.Random(seed)
    for i in range(15):
        x = 24 + i * 46
        y = 90 + (18 if i % 2 else -18) + 26 * math.sin(i * .5)
        p.ell(x, y, 11, 9, '#5a4a3c')
        for j in range(3):
            p.ell(x + 15, y - 9 + j * 9, 4.5, 4, '#5a4a3c')
    return p.done()


# ================================================================================================= wall and floor
@cached
def cement(mood='dry'):
    """smooth cement, poured in lengths of a hundred units; the seam between two pours has a stud"""
    s = Sh('bore cement')
    p = s.pos()
    x, y, z = s.xyz(p)
    k = 100 / S
    no = s.floor(s.ma('DIVIDE', x, k))
    r = s.n('ShaderNodeTexWhiteNoise', {'Vector': s.vec(no, 2.2, 7.3)}).outputs[0]
    fx = s.absv(s.sub(s.fract(s.ma('DIVIDE', x, k)), .5))
    seam = s.gt(fx, .5 - .022 / k)
    q = s.vec(s.mul(x, 1.), s.mul(y, .34), z)
    n, m, f = s.noise(q, .55, 5, .6), s.noise(q, 2.6, 5, .62), s.noise(p, 34., 3, .7)
    trowel = s.noise(s.vec(s.mul(x, .5), s.mul(y, 1.6), 0.), 1.1, 3, .5, 1.2)
    a, b, c, d = dict(dry=('#8c8070', '#a69a86', '#6e6458', '#beb29c'), wet=('#26302f', '#36423f', '#1a2222', '#46544e'), deep=('#8b93a0', '#a9afb8', '#727c8e', '#ccd0d6'))[mood]
    col = s.mix(s.smooth(n, .34, .66), lin(a), lin(b))
    col = s.mix(s.mul(s.smooth(m, .58, .74), .38), col, lin(c))
    col = s.mix(s.mul(s.smooth(trowel, .54, .66), .22), col, lin(d))
    col = s.times(col, s.mixf(r, .92, 1.07))
    col = s.mix(s.mul(s.gt(f, .66), .20), col, lin(c))
    crack = s.lt(s.absv(s.sub(s.noise(s.vec(x, s.mul(y, .5), 3.), .42, 3, .6, .6), .5)), .0016)
    col = s.mix(s.mul(crack, .40), col, lin(c))
    foot = s.smooth(y, -.9, .1)
    col = s.mix(s.mul(foot, .35), col, lin(c))
    col = s.mix(s.mul(seam, .72), col, [v * .45 for v in lin(c)])
    if mood == 'wet':                                                           # a skin of water: everything stands in it upside down
        w = s.add(s.mul(s.noise(s.vec(s.mul(x, .7), s.mul(y, .55), 0.), 1.5, 2, .5), .7), s.mul(s.noise(s.vec(x, s.mul(y, .6), 4.), 6., 2, .5), .12))
        return s.pbr(col, .055, normal=s.bump(w, .055, .06), spec=1.25)
    if mood == 'deep':
        salt = s.smooth(s.add(s.noise(q, .7, 5, .65), s.mul(foot, .12)), .60, .72)
        col = s.mix(s.mul(salt, .55), col, lin('#e4e6ea'))
        return s.pbr(col, .62, normal=s.bump(f, .10, .008), spec=.35)
    return s.pbr(col, s.mixf(n, .55, .78), normal=s.bump(s.add(s.mul(f, .3), m), .12, .01), spec=.35)


def wall(K):
    m = M(K)
    bo.rings(K, -48, 1968, m, T, HOLES, special={1200: 'button'})
    g = G('foot of the wall')                                                    # a fillet of cement, where the tube sits in its floor
    cuts = sorted((h.u0, h.u1) for h in HOLES if not h.bottom)
    a, F = -48, flat(pick(K, '#7c6a54', '#222c2a', '#9aa2ac'), pick(K, .8, .2, .7))
    for u0, u1 in cuts + [(1968, 1968)]:
        if u0 - a > 1:
            g.prism([(-.10, 0), (.24, 0), (.24, .17), (.12, .17)], X(a), X(u0), F)
        a = u1
    g.box(X(-60), X(1980), D(404), .3, -.3, 0, cement(m))
    g.build()
    b = pick(K, bo._brass('dry', .12), bo._brass('wet', .14), bo._brass('deep', .10))
    g = G('rails and studs flat')
    for y in (258, 300):                                                         # the rails of the handcar, flush
        e = D(y)
        g.box(X(60), X(1400), e - .19, e + .19, -.01, .003, flat(pick(K, '#54483c', '#141c1c', '#6c7684'), .6))
        g.box(X(60), X(1400), e - .10, e + .10, 0, .008, metal(pick(K, '#8a8074', '#5c6a68', '#98a0aa'), .55, .5, .6, .35))
        for u in range(150, 1400, 240):
            g.box(X(u) - .012, X(u) + .012, e - .10, e + .10, .008, .0095, flat('#1c1814'))
    for u in range(100, 1920, 100):
        for y in (236, 322):
            g.lathe([(.060, 0), (.058, .008), (.040, .014), (0, .015)], X(u), D(y), 0, b, 12)
    g.build()
    if m == 'dry':
        geo.floor_card(paws(), X(1210), D(322), 5.6, 4.4, fade=.45)


def pipes(K):
    """what runs along the crown: two conduits, and a drop to every lamp"""
    g = G('conduits')
    c = pick(K, ('#4a3a30', '#8a6a3c'), ('#141c1e', '#3c5a54'), ('#b0b6bc', '#7c6a5c'))
    for y, r, col in ((44, .055, c[0]), (38.5, .035, c[1])):
        d, z = T.at(y, .22)
        g.tube([(X(-40), d, z), (X(1960), d, z)], r, metal(col, .5, .4, .5, .4), 9, False)
    for u in range(12, 1920, 72):
        d, z = T.at(41, .13)
        g.box(X(u) - .035, X(u) + .035, d - .20, d + .10, z - .16, z + .16, iron())
    g.build()


# ================================================================================================= the twelve lamps
def tag_pic(no, gold):
    return bo.tag(str(no), '#ffd050' if gold else '#a8803c', w=100, h=62)


def lamp(K, i, u, y, no, sid):
    m = M(K)
    dead = m == 'wet' and u in DEAD
    d, x = min(T.at(y)[0] - .55, -.42 if abs(u - 1040) < 5 else 9), X(u)
    z = Z(y + 9, d)                                                              # foot of the lantern
    br, blk = bo._brass(m, .10), pick(K, metal('#5a4028', .45, .3, .5), metal('#26302e', .3, .3, .4), metal('#c0c4c8', .45, .5, .5, .4))
    g = G('lamp %d' % no)
    wd, wz = T.at(y - 16)
    g.tube([(x, wd, wz), (x, d, z + .80), (x, d, z + .70)], .022, blk, 7)
    g.lathe([(0, .74), (.05, .73), (.07, .68), (.17, .62), (.19, .585), (.05, .58)], x, d, z, br if not dead else blk, 16)
    g.lathe([(0, -.03), (.12, -.03), (.15, 0), (.15, .055), (.10, .085), (0, .09)], x, d, z, br if not dead else blk, 16)
    for a in range(5):
        t = a * math.tau / 5 + .3
        g.tube([(x + .125 * math.cos(t), d + .125 * math.sin(t), z + .07), (x + .155 * math.cos(t), d + .155 * math.sin(t), z + .32), (x + .125 * math.cos(t), d + .125 * math.sin(t), z + .59)], .009, blk, 5)
    if m == 'deep':                                                              # blue glass
        g.lathe([(.10, .08), (.125, .20), (.128, .40), (.09, .58)], x, d + .02, z, emit('#7ab4ff', 5, 1.15), 14)
        ul.flame(g, x, d - .13, z + .16, .16, 2.4)
    elif not dead:
        ul.flame(g, x, d - .02, z + .10, .19, 3.6)
        g.lathe([(0, 0), (.016, 0), (.016, .04)], x, d - .02, z + .08, br, 6)
    g.build()
    td = d - .10
    board(tag_pic(no, False), u, y + 15.5, 12.5, 7.6, td, name='lamp tag', glow=.06 if not dead else 0.)
    g = G('tag wire noink')
    g.rod((x, td + .02, z - .02), (x, td + .02, Z(y + 12, td)), .010, blk, 4)
    g.build()
    if not dead:
        c, pw = pick(K, ('#ffcf8c', 1.), ('#ffd49a', 1.05), ('#a4ccff', 1.1))
        ul._lamp('POINT', (x, d - .22, z + .30), 40 * pw, c, .10)
        ul._lamp('AREA', (x, d - 1.3, z + .9), 95 * pw, c, .5, rot=(math.radians(62), 0, 0), spot=None)      # lifts the iron round it
        ul.pool(K, u, 268, 50, 330 * pw, c, 2.2)
        K.glow(u, y + 2, 26, c, .13)
        K.glow(u, 268, 62, c, .09)
    with grab() as o:                                                            # signed: twice the flame, the tag in gold
        g = G('signed %d noink' % no)
        ul.flame(g, x, d - .17, z + .10, .45, 3.4)
        gb = emit('#d89a3c', .7, .62)                                            # and the brass round it is polished
        g.lathe([(0, .74), (.05, .73), (.07, .68), (.17, .62), (.19, .585), (.05, .58)], x, d - .03, z, gb, 16)
        g.lathe([(0, -.03), (.12, -.03), (.15, 0), (.15, .055), (.10, .085), (0, .09)], x, d - .03, z, gb, 16)
        g.lathe([(0, 0), (.030, .04), (.034, .10), (.016, .20), (0, .26)], x, d - .23, z + .11, emit('#fff0c0', 10, 4.6), 8)
        g.build()
        board(tag_pic(no, True), u, y + 15.5, 12.5, 7.6, td - .02, name='gold tag', glow=.75)
    K.sprite('signed_%d' % no, 'still', u, y, o, z=1, requires='lamp:' + sid)
    K.glow(u, 262, 90, '#ffcc80', .22, requires='lamp:' + sid)


def bulbs(K):
    """the last day but one: coloured bulbs, wired to the hooks of the lamps"""
    if K.state != 'bulbs':
        return
    r, g = random.Random(8), G('bulb wire noink')
    d0, cs = {}, ('#ff5a4a', '#ffc040', '#5ad08a', '#5aa8ff', '#ff8ac8', '#ffe8b0')
    us = [-20] + sorted(q[0] for q in LAMPS) + [1940]
    pts = [(u, 46 if u in DOORS else 57) for u in us]
    k = 0
    for (ua, ya), (ub, yb) in zip(pts, pts[1:]):
        n = max(3, round((ub - ua) / 15))
        prev = None
        for j in range(n + 1):
            t = j / n
            u, y = ua + (ub - ua) * t, ya + (yb - ya) * t + (13 if (ub - ua) > 120 else 9) * 4 * t * (1 - t)
            d, z = T.at(y, .42)
            p = (X(u), d, z)
            if prev:
                g.rod(prev, p, .011, flat('#14100e'), 4)
            prev = p
            if j < n:
                c = cs[k % 6]
                k += 1
                g.lathe([(.022, .02), (.024, -.03), (0, -.03)], *p[:2], p[2], flat('#2a2420'), 7)
                g.ball(p[0], p[1], p[2] - .085, .058, emit(c, 8, 2.6), 9, rz=.075)
        for q in (.25, .75):
            u = ua + (ub - ua) * q
            d, z = T.at(ya + 12, .7)
            ul._lamp('POINT', (X(u), d, z), 9, r.choice(cs[:5]), .5)
    g.build()


# ================================================================================================= west: mouth, niche
def west(K):
    m = M(K)
    x, e, z, p = bo.mouth(K, 24, 164, 50, m, n=6, shrink=.77, rise=.10, far=False, d=.55, name='west mouth')
    c = pick(K, '#c8e0ff', '#8fe0d0', '#9ac8ff')

    def far(i):                                                                 # the far light of the next station; now and then somebody passes there
        g = G('far light %d noink' % i)
        g.lathe([(0, 0), (p * .50, 0)], x, e - .04, z, emit(c, 3, 2.1), 20, 'y')
        g.lathe([(p * .5, 0), (p * .8, 0)], x, e - .03, z, emit(c, .5, .45), 20, 'y')
        g.lathe([(p * .8, 0), (p * 1.06, 0)], x, e - .02, z, emit(c, .2, .14), 20, 'y')
        if i:
            q = (i - 3) * p * .22
            g.rod((x + q, e - .06, z - p * .5), (x + q, e - .06, z + p * .06), p * .11, flat('#0a0c10', 1.), 8)
            g.ball(x + q, e - .06, z + p * .17, p * .10, flat('#0a0c10', 1.), 8)
            g.lathe([(p * .15, .0), (p * .12, .06), (0, .07)], x + q, e - .06, z + p * .20, flat('#0a0c10', 1.), 8)
        g.build()
    poses(K, 'far_light', (U(x) - 16, U(x) + 16, SY(z, e) - 16, SY(z, e) + 16), 6, 3, far, wait=[7, 16])
    ul._lamp('AREA', (x, .2, z + .1), 8, c, .8, rot=(math.radians(80), 0, 0))
    K.glow(26, 172, 40, c, .10)
    g = G('mouth hoop')
    bo.edge(K, T, WEST, bo.iron_(m, 'flange'), .085, .5, bo.iron_(m, 'flange'), 'mouth edge', .08)
    # ---- the niche
    g, d, u0, u1 = G('niche'), 1.35, X(60), X(150)
    B = brick(*pick(K, ('#8c6248', '#74503e', '#9c8a74'), ('#3a3230', '#2a2828', '#3c4644'), ('#b8b4b0', '#a8a8ac', '#8c94a4')), grime=.5, tone=.3)
    g.quad(u0 - .4, u1 + .4, 0, Z(98, d), d, B)
    bo.edge(K, T, NICHE, bo.iron_(m, 'flange'), .085, .75, B, 'niche edge', .08)
    g.box(u0, u1, .1, d, -.02, .004, flat(pick(K, '#6e5e4c', '#1c2626', '#8c94a0'), pick(K, .8, .1, .7)))
    g.build()
    geo.light('AREA', (X(105), .5, Z(130, .4)), 44 if m != 'wet' else 20, pick(K, '#ffcf8c', '#a8dcd0', '#a4ccff'), .9, rot=(math.radians(25), 0, 0))
    T.card(line_enamel('THE DRAFT IS NORMAL.', 620, 78, .74), 105, 115.2, 88, 11, .16, 'draft enamel', rough=.35)
    # the brass tube that takes the bag
    g, br, dk, q = G('tube a'), bo._brass(m, .14), flat('#1a120c'), .92
    pipe(g, br, dk, 100, q)
    g.build()
    # ---- S1 the bench does not stand at the wall any more: it looks at the whale
    g, W, I = G('turned bench'), wood(pick(K, '#8a5834', '#4c3a2e', '#8c8480'), .6, .5, .6), paint('#2a2c2a', .4, .5, .5)
    st, x, y0, lift = len(g.v), 0., 0., (.20 if m == 'wet' else 0.)
    for k in range(4):
        g.box(-.88, .88, -.25 + k * .125, -.25 + k * .125 + .10, .42, .46, W)
    for k in range(3):
        g.box(-.88, .88, .27 + k * .015, .30 + k * .015, .56 + k * .15, .68 + k * .15, W)
    for a in (-.72, .72):
        g.box(a - .03, a + .03, -.24, .28, .36, .42, I)
        for b in (-.22, .24):
            g.box(a - .03, a + .03, b - .03, b + .03, 0, .42, I)
        g.box(a - .03, a + .03, .25, .31, .42, 1.0, I)
        g.tube([(a, -.24, .42), (a, -.25, .66), (a, .27, .70)], .022, I, 6)
    if m == 'deep':                                                             # a blanket, white with salt
        g.sheet(lambda a, v: (-.55 + .75 * a, -.30 + .60 * v if v > .25 else -.31, (.49 + .015 * math.sin(a * 14)) if v > .25 else .49 - (.25 - v) * 1.3 - .02 * math.sin(a * 17)), 12, 8, cloth('#c4ccd8', '#a8b4c8', .16))
        bo.dice(g, [(-.5 + .06 * k, -.33 + .02 * (k % 3), .50 - .02 * (k % 4)) for k in range(12)], random.Random(3), .06, 3)
    g.turn(math.radians(62), 0, 0, st)
    g.shift(X(116), D(211) + .12, lift, st)
    if m == 'wet':                                                              # on four bricks
        for a in (-.72, .72):
            for b in (-.22, .24):
                t = math.radians(62)
                g.rbox(X(116) + a * math.cos(t) - b * math.sin(t), D(211) + .12 + a * math.sin(t) + b * math.cos(t), 0, .26, .16, .195, t, flat('#8a4a38', .5))
    g.build()
    if m != 'wet':
        g = G('scratches noink flat')
        for k, (a, b) in enumerate((((72, 210.5), (99, 213.4)), ((84, 208.3), (108, 214.6)))):        # two scratches show how it was turned
            g.wire((X(a[0]), D(a[1]), .010), (X(b[0]), D(b[1]), .010), .0, .012, flat(pick(K, '#c8b494', '#fff', '#e8ecf4') if m != 'wet' else '#444444'), 6)
        g.build()


def pipe(g, br, dk, u, d):
    """brass tube, y 100 to 208: hatch with a grip at the height of a hand, collars, a foot"""
    x, z0, z1 = X(u), .02, Z(100, d)
    g.lathe([(.125, z0), (.125, z1)], x, d, 0, br, 20)
    g.lathe([(.125, z1), (.15, z1), (.15, z1 + .05), (.04, z1 + .16), (0, z1 + .16)], x, d, 0, br, 20)
    for z in (.02, .50, 1.55, 2.4, z1 - .30):
        g.lathe([(.125, 0), (.165, .01), (.165, .075), (.125, .085)], x, d, z, br, 20)
    g.box(x - .095, x + .095, d - .165, d - .10, .84, 1.34, br)
    g.box(x - .072, x + .072, d - .172, d - .16, .88, 1.30, dk)
    g.box(x - .066, x + .066, d - .182, d - .17, .89, 1.12, br)
    g.tube([(x - .05, d - .18, 1.02), (x - .04, d - .24, 1.02), (x + .04, d - .24, 1.02), (x + .05, d - .18, 1.02)], .013, dk, 6)


# ================================================================================================= the whale and what belongs to her
def whale(K):
    m = M(K)
    P = bo.whale(K, 190, 540, m, T)
    # six small lamps along the spine, on a wire with clothes pegs
    us, r = [280 + 48 * i for i in range(6)], random.Random(2)
    g, wy = G('whale wire noink'), lambda u: 93.5 + 5 * abs(math.sin((u - 256) / 48 * math.pi))
    pt = lambda u: (X(u), T.at(98)[0] - .02, Z(wy(u), T.at(98)[0] - .02))
    for u in range(238, 552, 6):
        g.rod(pt(u), pt(u + 6), .010, flat('#1c1410'), 4)
    for i, u in enumerate(us):
        for e in (-3.2, 3.2):
            a = pt(u + e)
            g.rbox(a[0], a[1], a[2] - .06, .035, .03, .12, 0, wood('#d8b078', .5))
    g.build()
    for i, u in enumerate(us):
        a = pt(u)
        with grab() as o:
            q = G('whale lamp%d' % i)
            q.lathe([(0, .02), (.03, .02), (.035, -.05), (.08, -.10), (.085, -.12), (.03, -.11)], *a, paint(pick(K, '#3a5a48', '#24403c', '#5a7488'), .4, .4, .4), 12)
            q.ball(a[0], a[1], a[2] - .165, .066, emit(pick(K, '#ffcf80', '#ffdca0', '#bcd8ff'), 8, 3.6), 10, rz=.08)
            q.build()
        K.sprite('whale_lamp%d' % (i + 1), 'sway', u, SY(a[2], a[1]), o, amp=1.0, speed=.55, phase=round(i / 6, 2))
        ul._lamp('POINT', (a[0], a[1] - .10, a[2] - .24), pick(K, 15, 17, 14), pick(K, '#ffc878', '#ffd898', '#a8ccff'), .06)
        K.glow(u, 100, 13, pick(K, '#ffcf80', '#ffdca0', '#bcd8ff'), .11)
    for u, pw in ((236, 34), (330, 30), (450, 24)):                               # and a little from the front, so that the bones stand out of the clay
        o = ul._lamp('AREA', (X(u), -2.0, Z(110, 0)), pw * 2.4, pick(K, '#ffe0b0', '#d8f0e0', '#c8dcff'), .6)
        geo.aim(o, (X(u), 1., Z(136, 1.)))
    # the plate
    d = T.d(182, 192, .16)
    board(line_enamel(('WHALE.', 'PROPERTY OF THE LINE. DO NOT FEED.'), 640, 118, .84), 370, 185.5, 72, 13, d, name='whale plate', rough=.35)
    if K.state == 'daily':
        board(line_enamel('VISITED DAILY', 420, 84, .74), 370, 198.6, 50, 9.6, T.d(190, 206, .17), name='daily plate', rough=.35)
        g = G('daily chains')
        d = T.d(190, 206, .15)
        for e in (-20, 20):
            g.rod((X(370 + e), d - .01, Z(190, d)), (X(370 + e), d - .01, Z(195, d)), .014, bo._brass(m), 5)
        g.build()
    # S4 an empty fish crate with today's delivery on it
    g, W, x, f = G('fish crate'), wood(pick(K, '#a87e4c', '#5c4c3a', '#a8a49c'), .6, .5, .7), X(421), D(215)
    for z in (0, .16, .32):
        g.box(x - .40, x + .40, f - .02, f, z + .02, z + .14, W)
        g.box(x - .40, x + .40, f + .46, f + .48, z + .02, z + .14, W)
        for e in (-.40, .38):
            g.box(x + e, x + e + .02, f, f + .46, z + .02, z + .14, W)
    for e in (-.38, .33):
        g.box(x + e, x + e + .05, f + .0, f + .04, 0, .46, W)
    g.box(x - .38, x + .38, f, f + .46, .02, .04, W)
    g.build()
    geo.card(paper(('TODAY:', '1 COD, LARGE'), 240, 120, pin=False), x + .02, .27, .66, .35, f - .035, rot=-.03, name='crate label solid sharp')
    # the end of a brass rail at knee height, with a velvet rope
    g, br, f = G('velvet rope'), bo._brass(m, .18), D(214.5)
    for u in (506, 540):
        g.lathe([(0, .0), (.13, 0), (.13, .03), (.03, .06), (.026, .80), (.05, .84), (.055, .90), (0, .96)], X(u), f, 0, br, 14)
    rd = cloth(pick(K, '#9a2430', '#5c1c2a', '#8a4458'))
    g.wire((X(506), f - .03, .82), (X(540), f - .03, .82), .30, .036, rd, 14)
    g.tube([(X(506) - .02, f - .03, .82), (X(506) - .18, f - .05, .60), (X(506) - .22, f - .06, .30)], .034, rd, 7)
    g.ball(X(506) - .22, f - .06, .27, .05, br, 8)
    g.build()
    if m == 'wet':                                                                # the drop from her eye, and the cup somebody has put there
        g, x, f = G('cup'), X(243), D(214.5)
        g.lathe([(0, 0), (.09, 0), (.12, .16), (.125, .16), (.105, .02)], x, f, 0, flat('#f0ead8', .3), 14)
        g.tube([(x + .11, f, .13), (x + .18, f, .11), (x + .17, f, .05), (x + .10, f, .04)], .015, flat('#f0ead8', .3), 6)
        g.build()
        y0 = 131

        def drop(i):
            if i < 0:
                return
            q, yy = G('eye drop %d noink' % i), (y0, y0 + 1.5, y0 + 9, y0 + 30, y0 + 62, 0)[i]
            if yy:
                q.lathe([(0, 0), (.030, .03), (.022, .07), (0, .14)], x, D(214.5) - .1, Z(yy + 6, D(214.5) - .1), emit('#c8fff0', 2, 1.5), 8)
            q.build()
        poses(K, 'eye_drop', (236, 250, 128, 212), 6, 8, drop, wait=[3.2, 3.2])


# ================================================================================================= props of 1939, the shelf, the spare window
def props39(K):
    m = M(K)
    g, W, r = G('pit props'), wood(pick(K, '#8c6844', '#4c3e30', '#a49c94'), .6, .6, .7, along='z'), random.Random(5)
    d = .02
    top = Z(44, d)
    for u, a in ((566, .135), (616, .145), (668, .13)):
        g.lathe([(a, 0), (a * .97, top * .4), (a * 1.0, top * .7), (a * .93, top)], X(u), d, 0, W, 14)
        g.box(X(u) - .24, X(u) + .24, d - .20, d + .20, 0, .07, W)
        for e in (-1, 1):                                                         # wedges
            g.slab([(X(u) + e * .05, top - .02), (X(u) + e * .34, top - .02), (X(u) + e * .34, top + .07)][::e], d - .10, d + .10, W)
    g.box(X(553), X(681), d - .17, d + .17, top + .05, top + .33, wood(pick(K, '#7c5a3a', '#40342a', '#948c88'), .6, .6, .7))
    for u in (590, 642):
        g.box(X(u) - .5, X(u) + .5, d - .05, T.at(36)[0], top + .33, top + .39, W)
    g.build()
    q = -.17
    board(line_enamel('MIND THE WHALE', 560, 96, .78), 617, 140, 92, 15.5, q, name='mind the whale', rough=.35)
    g = G('sign nails')
    for u in (574, 660):
        g.lathe([(0, -.02), (.025, -.012), (.03, 0)], X(u), q - .01, Z(140, q), bo._brass(m), 8, 'y')
    g.build()
    if m != 'dry':
        board(paper(('SHE IS BATHING.' if m == 'wet' else 'SHE HAS COMPANY.',), 460, 74, pick(K, '', '#d8ccb0', '#e8e8e4'), '#22282c', pin=False), 619, 156.5, 78, 11.5, q - .01, rot=.02, name='second board')
    # nine candle stumps: eight burned to the same height, the ninth new
    g, z = G('candles'), Z(153, -.26)
    g.box(X(552), X(583), -.36, -.13, z - .045, z, W)
    for k in range(9):
        a = X(554.4 + k * 3.25)
        h = .115 if k < 8 else .33
        g.lathe([(.036, 0), (.034, h), (.02, h - .012), (0, h - .015)], a, -.27 + .03 * (k % 2), z, flat('#efe4c8' if k < 8 else '#fdf6e4', .5), 9)
        g.rod((a, -.27 + .03 * (k % 2), z + h - .02), (a, -.27 + .03 * (k % 2), z + h + .03), .006, flat('#1c1410'), 4)
    # shovel
    x, S_ = X(626), wood('#a87c4c', .5, .5, .6, along='z')
    g.rod((x + .16, -.42, .42), (x - .02, -.16, 1.62), .024, S_, 8)
    g.box(x - .11, x + .07, -.19, -.13, 1.60, 1.66, S_)
    g.sheet(lambda a, v: (x + .20 + (a - .5) * .30 * (1 - max(0, v - .6) * 1.6) + .02 - v * -.05, -.44 - .05 * math.cos((a - .5) * 3) - .07 * v, .46 - .42 * v), 8, 6, metal('#8a8c88', .4, .5, .6))
    g.build()
    # the date, cut into the foot of the middle prop, and very small the weather
    geo.card(cut_date(), X(616), Z(197, -.13), .25, .52, -.137, name='date sharp noink', fade=.05)
    # S5 the root
    g, r = G('the root'), random.Random(3)
    k = pick(K, '#8a6444', '#4a3a30', '#a89c90')
    B = wood(k, .8, .5, .5, along='z')

    def pt(u, y, out=.30):
        d_, z_ = T.at(y, out)
        return X(u), d_, z_
    g.tube([pt(600, 18, .0), pt(597, 34, .20), pt(589, 52), pt(592, 70, .34), pt(586, 88, .30), pt(588, 104, .24)], [.22, .19, .15, .12, .08, .02], B, 10)
    for a, b, c in (((594, 42), (606, 56), (611, 74)), ((590, 56), (577, 66), (573, 84)), ((591, 74), (600, 84), (599, 99)), ((587, 88), (579, 96), (580, 107)), ((606, 56), (616, 62), (620, 76)), ((577, 66), (568, 70), (563, 80))):
        g.tube([pt(*a), pt(*b, .32), pt(*c, .26)], [.075, .05, .012], B, 7)
    for _ in range(16):
        a = r.uniform(566, 616)
        b = r.uniform(58, 84)
        g.tube([pt(a, b, .3), pt(a + r.uniform(-4, 4), b + 9, .33), pt(a + r.uniform(-8, 8), b + r.uniform(12, 24), .28)], [.018, .012, .004], B, 4)
    for u, y in ((570, 82), (612, 76), (598, 97)):                                 # it has been trying
        g.leaves(X(u), T.at(y)[0] - .36, T.at(y)[1] - .08, .10, .16, leaf('#6a9a4a', '#9ac060'), 9, .09)
    d_, z_ = T.at(26, .06)                                                        # broken iron round the place where it came in
    for i in range(9):
        t = i * math.tau / 9
        g.rbox(X(600) + .36 * math.cos(t), d_ - .05, z_ - .1 + .30 * math.sin(t), .16, .06, .13, t, bo.iron_(m, 'flange'))
    g.build()
    d = T.at(78)[0] - .62
    board(paper(('DO NOT CUT.', 'THIS IS A TREE.'), 340, 130, '#f0e4c4', '#a8302a', pin=False), 591, 118.5, 38, 13.5, d, rot=.05, name='tree tag')
    g = G('tag string noink')
    g.tube([(X(592), T.at(72, .5)[0], Z(76, T.at(72, .5)[0])), (X(591), d - .01, Z(112, d))], .009, flat('#e8d8b0'), 4)
    g.build()


@ul.drawn
def cut_date(w=100, h=208):
    p = ul.Pen(w, h, (0, 0, 0, 0))
    for i, t in enumerate(('8/31', '/39', 'HOT')):
        p.text(t, 'BebasNeue', 58 if i < 2 else 40, w / 2, 40 + i * 66, '#2a1a10', w * .9)
    return p.done()


def shelf(K):
    m = M(K)
    d, dk = T.d(132, 166, .15), pick(K, 0, -.2, .1)
    g, W, x0, x1, z = G('not ours'), wood(pick(K, '#8a6038', '#4a3c30', '#a09890'), .6, .5, .6), X(711), X(753), Z(158, d - .2)
    g.box(x0, x1, d - .38, d, z - .05, z, W)
    g.box(x0, x1, d - .03, d + .02, z, z + .92, wood(pick(K, '#94683e', '#4a3c32', '#a8a29c'), .6, .5, .6))
    o = ul._lamp('AREA', (X(732), d - 1.6, z + 1.2), 16, pick(K, '#ffdcaa', '#c8f0e4', '#c0d8ff'), .5)
    geo.aim(o, (X(732), d, z + .3))
    for a in (x0 + .12, x1 - .12):
        g.prism([(d - .30, z - .05), (d, z - .32), (d, z - .05)], a - .02, a + .02, iron())
    IRN, f, br = metal('#8c8a84', .4, .6, .5), d - .20, bo._brass(m)
    # a boot
    L = paint(shade('#7a4a2c', dk), .5, .5, .5)
    a = x0 + .17
    g.lathe([(.075, 0), (.08, .12), (.085, .30), (.095, .33)], a, f, z + .05, L, 12)
    g.ball(a + .10, f - .03, z + .07, .075, L, 9, rz=.06)
    g.box(a - .08, a + .18, f - .10, f + .05, z, z + .03, flat('#2a1c14'))
    # a spoon in a cup of its own, a horseshoe on the wall, a bottle, a key, a link of anchor chain
    a = x0 + .40
    g.lathe([(.05, 0), (.055, .10), (.045, .01), (0, .01)], a, f, z, flat('#d8d0bc', .4), 10)
    g.rod((a, f, z + .04), (a + .05, f, z + .30), .010, metal('#c8ccd0', .2), 6)
    g.ball(a + .065, f, z + .35, .036, metal('#c8ccd0', .2), 8, rz=.055)
    g.tube([(x0 + .66 + .115 * math.cos(t), d - .06, z + .55 + .13 * math.sin(t)) for t in (math.pi * (-.32 + 1.64 * i / 14) for i in range(15))], .026, IRN, 6)
    a = x0 + .68
    g.lathe([(0, 0), (.065, 0), (.07, .03), (.07, .20), (.025, .29), (.025, .36), (.034, .37), (0, .38)], a, f, z, flat(shade('#3a7a5a', dk), .12, .8), 14)
    a = x0 + .93                                                                   # the key hangs
    g.lathe([(.05, -.012), (.05, .012), (.028, .012), (.028, -.012)], a, d - .07, z + .62, br, 12, 'y')
    g.rod((a, d - .07, z + .57), (a, d - .07, z + .34), .013, br, 6)
    g.box(a, a + .06, d - .08, d - .06, z + .35, z + .38, br)
    g.box(a, a + .05, d - .08, d - .06, z + .41, z + .44, br)
    a = x0 + 1.18
    for e, t in ((0, .0),):
        g.tube([(a + .12 * math.cos(q), f - .03, z + .19 + .175 * math.sin(q)) for q in (i * math.tau / 18 for i in range(19))], .042, IRN, 7, False)
        g.box(a - .11, a + .11, f - .05, f - .01, z + .165, z + .215, IRN)
    g.build()
    board(line_enamel('NOT OURS', 340, 84, .74), 732, 129, 36, 9.5, d - .04, name='not ours', rough=.35)
    g = G('small tags sharp')
    for i, (e, zz, f_) in enumerate(((.20, -.10, 0), (.42, -.10, 0), (.66, .33, 1), (.72, -.10, 0), (1.0, .26, 1), (1.20, -.10, 0))):       # each with a tag
        a, q = x0 + e, d - (.10 if f_ else .39)
        g.box(a - .045, a + .045, q - .006, q, z + zz - .035, z + zz + .035, flat('#f0e4c4', .8))
        g.rod((a, q - .003, z + zz + .035), (a, q + .003, z + zz + .09), .004, flat('#d8c8a0'), 3)
        g.box(a - .03, a + .03, q - .009, q - .006, z + zz - .012, z + zz - .004, flat('#5a3a34'))
        g.box(a - .03, a + .015, q - .009, q - .006, z + zz + .008, z + zz + .016, flat('#5a3a34'))
    g.build()


def spare(K):
    """S6 something round under a tarpaulin; below the hem one sees a curve of brass, two bolts and thick glass"""
    m = M(K)
    x, d, R, br = X(775), -.02, .60, bo._brass(m, .20)
    zc = .80
    g = G('eighth window')
    g.ring(x, 0, zc, R * .74, R, d - .02, d + .14, br, 40)
    g.ring(x, 0, zc, R * .70, R * .76, d - .05, d + .02, br, 40)
    g.lathe([(0, 0), (R * .73, 0)], x, d + .05, zc, flat(pick(K, '#3c7a70', '#2a6a64', '#5a90a8'), .06, .9), 30, 'y')
    for k in range(12):
        t = k * math.tau / 12 + .26
        g.lathe([(0, -.07), (.035, -.06), (.042, -.02)], x + R * .87 * math.cos(t), d, zc + R * .87 * math.sin(t), br, 8, 'y')
    for e in (-1, 1):                                                              # it stands in a cradle
        g.slab([(x + e * .20, 0), (x + e * .55, 0), (x + e * .55, .34), (x + e * .44, .34)][::e], d - .10, d + .22, wood('#8a6844', .6, .5, .7))
    g.box(x - .55, x + .55, d + .10, d + .20, 0, .08, wood('#8a6844', .6, .5, .7))
    # chain down from the wall
    top = Z(132, d)
    dw, zw = T.at(116)
    g.tube([(x, dw, zw), (x, d, zw - .10), (x, d, top + .1)], .018, iron(), 6)
    g.build()
    c1, c2 = pick(K, ('#7c7a58', '#5c5a40'), ('#34443c', '#26332e'), ('#a4acb0', '#7c8894'))
    g = G('tarpaulin')

    def cover(a, v):
        e = (a - .5) * 2
        z = top - (top - (zc - R * .60)) * v
        w = .05 + (R * 1.10 - .05) * min(1., (v * 1.22) ** 1.5) * (1 + .03 * math.sin(v * 9))
        fold = math.sin(e * 11 + v * 2) * .045 * min(1., v * 2)
        hem = (.045 * math.sin(e * 7 + 1) - .10 * (1 - e * e) * -1 * .8) * max(0., v - .8) * 5
        return x + e * w, d - .10 - .20 * math.sqrt(max(0., 1 - e * e)) * min(1., v * 1.6 + .2) - fold, z + hem
    g.sheet(cover, 40, 22, cloth(c1))
    g.sheet(lambda a, v: (x + .075 * math.cos(a * math.tau), d - .16 + .075 * math.sin(a * math.tau), top - .16 + .05 * v), 14, 1, cloth('#d8c08a'))
    g.tube([(x + .06, d - .24, top - .14), (x + .16, d - .28, top - .28), (x + .13, d - .30, top - .46)], .018, cloth('#d8c08a'), 5)
    g.build()
    board(paper(('SPARE',), 150, 64, '#f0e4c4', '#28304a', pin=False), 777.5, 155, 17, 7.6, d - .36, rot=-.06, name='spare tag')


# ================================================================================================= the middle: brass tube, tools, pump
def middle(K):
    m = M(K)
    g = G('tube b')
    pipe(g, bo._brass(m, .14), flat('#1a120c'), 800, .0)
    d, z = T.at(100)
    g.tube([(X(800), 0, Z(99, 0) + .1), (X(800), .1, Z(94, .1)), (X(800), d + .1, Z(88, d))], .11, bo._brass(m, .14), 14)
    g.build()
    # tool rack: a man's name burned into every handle
    d = T.d(124, 176, .15)
    g, x0, x1 = G('tool rack'), X(812), X(848)
    g.box(x0, x1, d - .04, d + .04, Z(173, d), Z(124, d), wood(pick(K, '#94683e', '#4a3c32', '#a8a29c'), .6, .6, .6))
    for y in (132, 160):
        g.box(x0, x1, d - .10, d - .04, Z(y + 2, d), Z(y, d), iron())
    H, I = wood('#b88a54', .5, .4, .5, along='z'), metal('#8a8c8a', .35, .5, .5)
    zt = Z(128, d)
    for i, (u, k) in enumerate(((816, 'hammer'), (823, 'chisel'), (830.5, 'wrench'), (838, 'spike'), (844.5, 'saw'))):
        x, q = X(u), d - .13
        if k == 'wrench':
            g.box(x - .035, x + .035, q - .02, q + .02, zt - 1.25, zt - .30, I)
            g.ring(x, 0, zt - .16, .075, .145, q - .025, q + .025, I, 20, -.95, math.pi + .95)
            g.ring(x, 0, zt - 1.34, .045, .095, q - .025, q + .025, I, 18)
            continue
        g.rod((x, q, zt - 1.35), (x, q, zt - .22), .034, H, 8)
        for j in range(5):                                                         # letters, as far as one can see them
            g.box(x - .016, x + .016, q - .038, q - .033, zt - .72 - j * .075, zt - .68 - j * .075, flat('#3c2012'))
        if k == 'hammer':
            g.box(x - .11, x + .11, q - .05, q + .05, zt - .25, zt - .12, I)
        elif k == 'chisel':
            g.box(x - .03, x + .03, q - .02, q + .02, zt - .24, zt + .02, I)
        elif k == 'spike':
            g.rod((x, q, zt - .24), (x, q, zt + .05), .018, I, 6)
        else:
            g.slab([(x - .05, zt - 1.0), (x + .07, zt - .95), (x + .02, zt - .05), (x - .05, zt - .10)], q - .05, q - .04, I)
    g.build()
    # the pump
    g, P, x, f = G('pump'), paint(pick(K, '#3f6a52', '#1f423a', '#7c9aa0'), .35, .5, .6, under='#8a5a38'), X(878), D(215)
    P2, br = paint(pick(K, '#2f5440', '#17322e', '#64828c'), .35, .5, .6), bo._brass(m, .14)
    g.box(x - .74, x + .74, f + .02, f + .62, 0, .12, iron())
    for e in (-.62, .62):
        for q in (f + .07, f + .55):
            g.lathe([(.05, 0), (.05, .05), (0, .06)], x + e, q, .12, iron(), 6)
    g.lathe([(.30, 0), (.33, .04), (.27, .10), (.27, .80), (.33, .86), (.33, .93), (.12, 1.10), (.12, 1.22)], x - .18, f + .32, .12, P, 24)
    g.lathe([(.12, 1.22), (.19, 1.25), (.19, 1.32), (.10, 1.35), (0, 1.36)], x - .18, f + .32, .12, br, 20)
    g.lathe([(.20, -.34), (.24, -.30), (.24, .30), (.20, .34), (0, .34)], x + .38, f + .30, .42, P2, 20, 'x')
    g.lathe([(0, -.34), (.20, -.34)], x + .38, f + .30, .42, P2, 20, 'x')
    ul.wheel(g, x + .42, f - .02, .78, .27, paint('#b03a2c', .4, .5, .5), 5, .4)
    g.rod((x + .42, f - .02, .78), (x + .42, f + .3, .60), .03, iron(), 7)
    for e, a in ((-.46, 1), (.68, -1)):                                             # pipes that go up along the wall and into the floor
        d_, z_ = T.at(118, .12)
        g.tube([(x + e * .6, f + .32, .60), (x + e, f + .30, .62), (x + e, T.at(170)[0] - .14, Z(176, .2)), (x + e, d_, z_), (x + e, *T.at(96, .10)), (x + e, *T.at(47, .2))], .062, P2, 10)
        for y in (172, 120):
            q = T.at(y, .14)
            g.lathe([(.062, -.03), (.10, -.03), (.10, .03), (.062, .03)], x + e, *q, iron(), 12)
    zg = Z(140, f + .1)
    g.lathe([(0, .06), (.29, .06), (.29, -.03), (.265, -.06), (.25, -.03)], x, f + .12, zg, br, 26, 'y')
    g.rod((x, f + .16, zg - .28), (x - .1, f + .30, 1.2), .03, br, 7)
    g.build()
    geo.card(gauge(), x, zg, .50, .50, f + .085, rough=.4, name='gauge solid sharp')

    def needle(i):
        q, t = G('needle %d noink' % i), math.radians((58, 52, 60, 49, 56, 62)[i])
        q.rod((x - .05 * math.cos(t), f + .06, zg - .05 * math.sin(t)), (x + .19 * math.cos(t), f + .06, zg + .19 * math.sin(t)), .012, flat('#1c1410'), 5)
        q.ball(x, f + .055, zg, .026, br, 7)
        q.build()
    poses(K, 'needle', (U(x) - 9, U(x) + 9, 131, 149), 6, 5, needle, wait=[1, 4])
    # what keeps the place clean: broom, pan, feather duster, a row of hooks
    d = T.d(126, 140, .15)
    g, x = G('dusters'), X(927)
    g.box(x - .42, x + .42, d - .05, d, Z(130, d) - .05, Z(130, d) + .05, wood(pick(K, '#8a6038', '#4a3c30', '#a09890'), .6, .5, .6))
    z, B = Z(130, d), wood('#b88a54', .5, .4, .5, along='z')
    for e in (-.30, 0, .30):
        g.tube([(x + e, d - .05, z), (x + e, d - .15, z), (x + e, d - .16, z + .05)], .012, br, 5)
    g.rod((x - .30, d - .15, z), (x - .30, d - .15, z - 1.0), .022, B, 7)
    g.sheet(lambda a, v: (x - .30 + (a - .5) * (.18 + .22 * v), d - .15 - .04 * math.sin(a * 3.14), z - 1.0 - .30 * v), 12, 3, cloth('#d8b060', '#b88c40', .03))
    g.rod((x, d - .15, z + .02), (x, d - .15, z - .42), .017, B, 6)
    r = random.Random(4)
    for _ in range(46):                                                             # ostrich, in good condition
        t, l = r.uniform(0, math.tau), r.uniform(.10, .19)
        z_ = z - .40 - r.uniform(0, .26)
        g.tube([(x, d - .15, z_), (x + l * math.cos(t) * .8, d - .15 + l * math.sin(t) * .5, z_ - .02), (x + l * math.cos(t), d - .15 + l * math.sin(t) * .6, z_ - .09)], [.02, .03, .008], cloth(r.choice(['#6a4a5a', '#8a6a74', '#584050'])), 5)
    g.slab([(x + .16, z - .32), (x + .44, z - .32), (x + .40, z - .05), (x + .20, z - .05)], d - .16, d - .13, paint('#a83a2c', .4, .5, .5))
    g.build()


def shield(K):
    m = M(K)
    bo.shield(K, 1040, 122, 88, m, T)
    for u, y, pw in ((1000, 126, 26), (1084, 126, 26), (1040, 70, 14)):
        o = ul._lamp('AREA', (X(u), -2.4, Z(y - 26, -2.)), pw * 2.4, pick(K, '#ffdcaa', '#c8f0e4', '#c0d8ff'), .7)
        geo.aim(o, (X(u), .4, Z(y, .4)))
    # twelve lunch tins at the foot, dull
    g, r, f = G('lunch tins'), random.Random(7), D(214.5)
    c = ('#7a7a74', '#6c6a60', '#84705a', '#5c6860', '#80786c', '#6e5a4c')
    for i in range(12):
        if m == 'wet' and i == 4:                                                   # this one has gone for a swim
            continue
        x, w, h = X(977 + 11.45 * i), r.uniform(.27, .33), r.uniform(.19, .25)
        M_ = metal(shade(c[i % 6], pick(K, 0, -.2, .12)), .55, .4, .6, .3)
        g.box(x - w / 2, x + w / 2, f - .02, f + .20, 0, h, M_)
        g.prism([(f + .09 + .11 * math.cos(t), h + .07 * math.sin(t)) for t in (math.pi * k / 7 for k in range(8))], x - w / 2 - .008, x + w / 2 + .008, M_)
        g.tube([(x - .06, f + .09, h + .06), (x - .06, f + .09, h + .11), (x + .06, f + .09, h + .11), (x + .06, f + .09, h + .06)], .009, iron(), 5)
        g.box(x - .02, x + .02, f - .03, f - .02, h - .06, h, iron())
    g.build()


# ================================================================================================= the east: loaves of iron, the signal box
def loaves(K):
    """ring castings stacked like loaves; S9 stands behind them: one ring with a trouser button"""
    m = M(K)
    g, r, x, f = G('castings'), random.Random(3), X(1190), D(215.5)
    I = [paint(c, .7 if m != 'wet' else .25, .7, .8, under='#8a5a38') for c in pick(K, ('#6a4c38', '#7c5a40', '#5c4434', '#8a6848'), ('#26302e', '#303c38', '#1e2826', '#3a4640'), ('#b0b4b8', '#c8c8c4', '#a0a4a8', '#bcbcb8'))]
    for row, n in enumerate((3, 3, 2)):
        for k in range(n):
            w = .86
            a, z = x + (k - (n - 1) / 2) * w + r.uniform(-.03, .03) - (.12 if row == 2 else 0), row * .50
            c = r.choice(I)
            arcp = lambda R, q0, q1, n_=9: [(a + R * math.cos(q0 + (q1 - q0) * j / n_) * .95, z - .36 + R * math.sin(q0 + (q1 - q0) * j / n_)) for j in range(n_ + 1)]
            pts = arcp(.80, math.radians(58), math.radians(122)) + arcp(.40, math.radians(140), math.radians(40))
            g.slab(pts, f, f + .62, c)                                              # a segment, lying on its back like a loaf
            for t in (66, 78, 90, 102, 114):
                q = math.radians(t)
                g.lathe([(0, -.004), (.030, -.004)], a + .70 * math.cos(q) * .95, f, z - .36 + .70 * math.sin(q), flat('#140e0a'), 8, 'y')
            if row < 2:
                g.box(a - .40, a + .40, f + .06, f + .16, z + .44, z + .48, wood('#8a6844', .6, .6, .7))
    z = 1.0 + .445
    for i, (e, c) in enumerate(((-.62, '#e8e0cc'), (-.34, '#4a7a9a'), (.26, '#c84a3a'))):
        a = x + e - .06
        g.lathe([(0, 0), (.065, 0), (.072, .02), (.072, .16), (.062, .16), (.060, .03)], a, f + .2, z, flat(shade(c, pick(K, 0, -.2, .05)), .3), 14)
        g.tube([(a + .07, f + .2, z + .13), (a + .13, f + .2, z + .11), (a + .12, f + .2, z + .05), (a + .068, f + .2, z + .04)], .012, flat(shade(c, pick(K, 0, -.2, .05)), .3), 5)
        if i == 1:
            g.rod((a, f + .2, z + .05), (a + .06, f + .22, z + .32), .012, wood('#c89a5c'), 6)
            g.box(a + .035, a + .10, f + .20, f + .24, z + .30, z + .42, flat('#d8d0c0'))
    g.build()


def box7(K):
    """signal box on brick legs: a teapot, a geranium, block bells, and the third lever wears a knitted sleeve"""
    m = M(K)
    x0, x1, f = X(1258), X(1390), -.34
    W, W2 = (paint(c, .5, .5, .6, under='#8a6a48') for c in pick(K, ('#2f5a48', '#244838'), ('#1c3c38', '#16302e'), ('#8aa4ac', '#6c8894')))
    B = brick(*pick(K, ('#8c5a44', '#744a3a', '#a08c78'), ('#3a2e2c', '#2c2626', '#3c4644'), ('#b4aca8', '#a09ca0', '#8c94a4')), grime=.6)
    zf, z1, z0, zt = Z(172, f), Z(112, f), Z(148, f), Z(105, f)
    g = G('box seven')
    for a, b in ((x0 + .10, x0 + .62), (X(1324) - .26, X(1324) + .26), (x1 - .62, x1 - .10)):                                    # legs
        g.box(a, b, f + .06, f + .5, 0, zf, B)
        g.box(a - .04, b + .04, f + .02, f + .54, zf - .10, zf, stone(pick(K, '#a08a70', '#3c4644', '#b4bac0')))
    g.box(x0 + .5, x1 - .5, .25, .30, 0, zf, flat(pick(K, '#2a1c14', '#0a1010', '#3c465c'), .9))                             # the dark below
    g.box(x0, x1, f, f + .06, zf, z0, W)                                                                                     # boards under the window
    for k in range(17):
        a = x0 + .05 + k * (x1 - x0 - .1) / 16
        g.box(a - .010, a + .010, f - .012, f, zf + .06, z0 - .05, W2)
    g.box(x0 - .06, x1 + .06, f - .08, f + .9, zf - .06, zf + .05, W2)
    g.box(x0 - .05, x1 + .05, f - .10, f + .06, z0 - .05, z0 + .02, wood(pick(K, '#a87c4c', '#5c4c3a', '#a8a49c'), .5, .5, .5))
    g.box(x0, x1, f, f + .06, z1, zt, W)
    for a in (x0, x1 - .06):
        g.box(a, a + .06, f, 1.0, zf, zt, W)
        g.box(a - .01, a + .07, f - .02, f + .05, zf, zt, W2)
    n = 5
    for k in range(1, n):
        a = x0 + (x1 - x0) * k / n
        g.box(a - .022, a + .022, f, f + .05, z0, z1, W2)
    g.box(x0, x1, f + .005, f + .045, z1 - .30, z1 - .265, W2)
    r = random.Random(4)
    top = Z(97, f - .15)
    g.prism([(f - .22, zt), (.9, zt + .22), (.9, zt + .28), (f - .22, zt + .07)], x0 - .14, x1 + .14, corrugated(pick(K, '#6c5a48', '#2a3834', '#8c98a0'), .10, .6, .7))
    # inside
    warm = pick(K, ('#c89a5c', '#ffcf8c'), ('#7c7a5c', '#ffdca8'), ('#8ca4b8', '#d8e4ff'))
    g.quad(x0, x1, zf, zt, .55, roomwall(warm[0], warm[1], .42, zf, zt))
    g.box(x0, x1, f + .06, .55, zf, zf + .03, wood('#6a4a30'))
    g.build()
    ul._lamp('AREA', ((x0 + x1) / 2, .05, zt - .12), pick(K, 58, 50, 46), warm[1], 3.4, size_y=.4)
    K.glow(1324, 130, 62, warm[1], .10)
    # the three great levers
    g, st, zb = G('levers'), metal('#dfe4ea', .2, 0, .1), z0 - .25
    for k, (u, c, lean) in enumerate(((1270, '#c8302e', .10), (1320, '#28508a', -.16), (1370, '#e8b428', .12))):
        a, d = X(u), -.12
        p = lambda q: (a + lean * q, d, zb + q)
        g.rod(p(0), p(.86), .042, flat(c, .35, .6), 8)
        g.rod(p(.86), p(1.20), .024, st, 8)
        g.ball(*p(1.22), .040, st, 9)
        g.tube([(p(.90)[0] + .05, d - .02, p(.90)[2]), (p(1.1)[0] + .06, d - .02, p(1.1)[2]), (p(1.16)[0], d, p(1.16)[2])], .011, st, 5)
        if k == 2:                                                                 # knitted, and somebody has counted the stitches
            for j in range(11):
                q = p(.74 + j * .040)
                g.lathe([(.050, -.022), (.066, 0), (.050, .022)], *q, cloth(('#d84a38', '#f0e6d0')[j % 2]), 10)
            q = p(1.20)
            g.ball(q[0], q[1], q[2] + .07, .055, cloth('#f0e6d0'), 8)
    # teapot and geranium on the sill
    zs, d, tp = z0 + .02, f + .16, flat('#8a4a34', .2, .7)
    g.box(x0 + .1, x1 - .1, f + .06, f + .30, zs - .05, zs, wood('#8a6038'))
    a = X(1292)
    g.ball(a, d, zs + .12, .125, tp, 14, rz=.11)
    g.lathe([(.05, .21), (.045, .235), (.018, .245), (.02, .275), (0, .28)], a, d, zs, tp, 10)
    g.tube([(a + .10, d, zs + .10), (a + .19, d, zs + .16), (a + .23, d, zs + .23)], [.032, .022, .016], tp, 7)
    g.tube([(a - .11, d, zs + .19), (a - .20, d, zs + .17), (a - .20, d, zs + .08), (a - .12, d, zs + .06)], .016, tp, 6)
    g.lathe([(0, 0), (.03, 0), (.045, .09), (.038, .09), (.03, .01)], a - .33, d, zs, flat('#efe6d2', .3), 10)
    a = X(1347)
    g.lathe([(0, 0), (.075, 0), (.105, .17), (.115, .17), (.115, .20), (.09, .20), (.08, .16), (0, .16)], a, d, zs, flat('#b8603c', .7), 14)
    g.build()
    g = G('geranium noink')
    g.leaves(a, d, zs + .16, .16, .24, leaf('#4a8a4a', '#6aa054'), 60, .075)
    for e, z_ in ((-.11, .40), (.02, .48), (.13, .39), (.06, .33)):
        g.rod((a + e * .4, d, zs + .2), (a + e, d - .02, zs + z_), .008, flat('#5a8a4a'), 4)
        for _ in range(9):
            t = r.uniform(0, 6.3)
            g.ball(a + e + .035 * math.cos(t), d - .03 + r.uniform(-.02, .02), zs + z_ + .035 * math.sin(t), .024, flat(r.choice(['#e8483c', '#f06a50', '#d83a34'])), 6)
    g.build()
    # block bells on a shelf at the back
    g, zz, d = G('block bells'), z0 + .52, .38
    g.box(X(1284), X(1362), d - .12, .55, zz - .04, zz, wood('#7a4426'))
    for i in range(5):
        a = X(1292 + i * 15.5)
        g.box(a - .15, a + .15, d - .10, .54, zz, zz + .30, wood('#8a5230', rough=.3))
        g.lathe([(0, 0), (.085, 0)], a, d - .105, zz + .15, flat('#f0e8d0'), 14, 'y')
        g.rod((a, d - .112, zz + .15), (a + .06 * math.cos(1 + i), d - .112, zz + .15 + .06 * math.sin(1 + i)), .008, flat('#a82a22'), 4)
        g.lathe([(.08, .0), (.075, .04), (.04, .08), (0, .09)], a, d, zz + .31, bo._brass(m, .3), 12)
    g.build()
    board(line_enamel('BOX 7', 240, 84, .82), 1324, 160.5, 40, 13, f - .03, name='box plate', rough=.35)
    # a ladder with one new rung
    g, x, L = G('box ladder'), X(1249), wood(pick(K, '#8a6440', '#4a3c30', '#a09890'), .6, .6, .7, along='z')
    zt_ = Z(150, -.2)
    for e in (-.17, .17):
        g.rod((x + e, -.46, 0), (x + e, -.12, zt_), .032, L, 7)
    for k in range(7):
        t = (k + .6) / 7.4
        g.rod((x - .19, -.46 + .34 * t, zt_ * t), (x + .19, -.46 + .34 * t, zt_ * t), .024, L if k != 3 else wood('#f0cc88', .3, .4, .1), 7)
    g.build()


# ================================================================================================= three black doors
def doors(K):
    m = M(K)
    ir = pick(K, flat('#2c2a28', .42, .6), flat('#182022', .2, .7), metal('#6c7684', .5, .55, .5, .4))
    lit = pick(K, metal('#7a685a', .42, .25, .4), metal('#46585a', .22, .2, .4), metal('#8c96a4', .5, .5, .5, .4))
    for i, u in enumerate(DOORS):
        h, x, g = HOLES[3 + i], X(u), G('door %d' % (i + 1))
        R_, spring = X(48), Z(172, -.06)
        rise = (172 - 126) / 26.63
        E = lambda t, k, d: (x + (R_ + k) * math.cos(t), d, spring + (rise + k) * math.sin(t))
        N = 26
        for a in range(N):                                                          # the black surround, proud of the rings
            t0, t1 = math.pi * a / N, math.pi * (a + 1) / N
            for k0, k1, d in ((0., .17, -.10),):
                g.poly([E(t0, k0, d), E(t0, k1, d), E(t1, k1, d), E(t1, k0, d)], ir, False)
            g.poly([E(t0, .17, -.10), E(t0, .17, 1.1), E(t1, .17, 1.1), E(t1, .17, -.10)], lit, True)
            g.poly([E(t0, 0, -.10), E(t1, 0, -.10), E(t1, 0, .55), E(t0, 0, .55)], ir, True)
        for s_ in (-1, 1):
            a, b = sorted((x + s_ * R_, x + s_ * (R_ + .17)))
            g.box(a, b, -.10, .9, 0, spring, ir)
        ul.rivets(g, [E(math.pi * (a + .5) / 14, .085, -.10) for a in range(14)] + [(x + s_ * (R_ + .085), -.10, .22 + j * .38) for s_ in (-1, 1) for j in range(4)], .034, lit, 7)
        g.quad(x - R_ - .1, x + R_ + .1, -.02, spring + rise + .2, .70, flat('#030303', 1.))     # behind it, it is black
        # S10 the sill: worn by feet, the middle one deepest
        w, dip = X(47), (.05, .125, .025)[i]
        S_ = stone(pick(K, '#a08c74', '#4c5854', '#b4bac2'), .8, .6)
        pr = lambda e: .19 - dip * math.exp(-(e / .62) ** 2)
        n = 22
        g.sheet(lambda a, v: (x - w + 2 * w * a, -.24 + .5 * v, pr(-w + 2 * w * a)), n, 1, S_)
        for k in range(n):
            a, b = -w + 2 * w * k / n, -w + 2 * w * (k + 1) / n
            g.poly([(x + a, -.24, 0), (x + b, -.24, 0), (x + b, -.24, pr(b)), (x + a, -.24, pr(a))], S_)
        g.build()
        # the sign box: dark and blank, the engine writes on it
        g, d = G('sign box %d' % (i + 1)), -.30
        x0, x1, z0, z1 = X(u - 68), X(u + 68), Z(118, d), Z(84, d)
        g.box(x0, x1, d, 1.0, z0, z1, ir, top=lit)
        for a, b, c, e in ((x0, x1, z1 - .05, z1), (x0, x1, z0, z0 + .05), (x0, x0 + .05, z0, z1), (x1 - .05, x1, z0, z1)):
            g.box(a, b, d - .04, d - .002, c, e, bo._brass(m, .10))
        g.quad(x0 + .05, x1 - .05, z0 + .05, z1 - .05, d - .012, flat(pick(K, '#141c18', '#0c1618', '#1c2638'), .35, .5))
        g.build()
        # the iron plate that lifts
        with grab() as o:
            q, d = G('iron plate %d' % (i + 1)), .02
            zb = .06
            P_ = paint(pick(K, '#37383a', '#1e2829', '#76818f'), pick(K, .36, .22, .6), .35, .5, under=pick(K, '#6a4c38', '#4c6460', '#8a5230'), metal=pick(K, .4, .4, 0.))
            rim = [(x + (R_ - .02) * math.cos(math.pi * a / 30), spring + (rise - .02) * math.sin(math.pi * a / 30)) for a in range(31)]
            q.slab([(x - R_ + .02, zb), (x + R_ - .02, zb)] + rim, d, d + .08, P_)
            rim2 = [(x - R_ + .10, zb + .2)] + [(x + (R_ - .10) * math.cos(math.pi * (1 - a / 30)), spring + (rise - .10) * math.sin(math.pi * a / 30)) for a in range(31)] + [(x + R_ - .10, zb + .2)]
            q.tube([(a, d - .01, b) for a, b in rim2], .045, lit, 7)
            for zz in (.66, 1.62):                                                   # cross ribs
                q.box(x - R_ + .06, x + R_ - .06, d - .07, d, zz - .06, zz + .06, P_)
                q.box(x - R_ + .06, x + R_ - .06, d - .072, d - .06, zz + .045, zz + .062, lit)
            for a in (-.86, 0, .86):
                q.box(x + a - .05, x + a + .05, d - .055, d, zb + .1, spring + rise * math.sqrt(max(0, 1 - (a / R_) ** 2)) - .1, P_)
            ul.rivets(q, [(x - R_ + .16 + k * (2 * R_ - .32) / 14, d - .07, zz) for k in range(15) for zz in (.66, 1.62)], .030, lit, 7)
            ul.rivets(q, [(x + (R_ - .20) * math.cos(math.pi * a / 13), d, spring + (rise - .20) * math.sin(math.pi * a / 13)) for a in range(14)], .030, lit, 7)
            # the ring by which it is lifted, a little brighter where hands have been
            q.lathe([(0, -.10), (.09, -.10), (.12, -.06), (.12, 0)], x, d - .05, 2.20, lit, 14, 'y')
            q.tube([(x + .20 * math.cos(t), d - .16, 2.02 + .20 * math.sin(t)) for t in (a * math.tau / 24 for a in range(25))], .034, bo._brass(m, .12), 8, False)
            q.build()
        K.sprite('sx_door%d' % (i + 1), 'still', u, 214, o, z=3)
        o = ul._lamp('AREA', (x, -1.5, 3.0), 60, pick(K, '#ffd09a', '#bfe8dc', '#b8d0ff'), 1.6)      # so that black iron still has a shape
        geo.aim(o, (x, 0, 1.3))
    # between them: two wall lamps, the notice board
    for k, u in enumerate((1555, 1705)):
        d, g = T.at(134)[0] - .30, G('wall lamp %d' % k)
        z, br = Z(139, d), bo._brass(m, .14)
        g.box(X(u) - .10, X(u) + .10, T.at(134)[0] - .05, T.at(134)[0] + .02, z - .15, z + .40, br)
        g.tube([(X(u), T.at(134)[0] - .04, z - .02), (X(u), d, z - .06), (X(u), d, z)], .020, br, 6)
        g.lathe([(0, 0), (.08, 0), (.10, .04), (.03, .06)], X(u), d, z, br, 12)
        g.lathe([(.05, .06), (.11, .16), (.115, .28), (.07, .40), (.055, .46)], X(u), d, z, emit(pick(K, '#ffd9a0', '#ffe0b0', '#b8d4ff'), 4, 1.55), 14)
        g.build()
        ul._lamp('POINT', (X(u), d - .22, z + .26), pick(K, 30, 26, 28), pick(K, '#ffcf8c', '#ffd8a0', '#a8ccff'), .08)
        K.glow(u, 132, 30, pick(K, '#ffcf8c', '#ffd8a0', '#a8ccff'), .13)
    d = T.d(144, 190, .17)
    g, x0, x1 = G('notice board'), X(1540.5), X(1569.5)
    g.box(x0, x1, d - .03, d + .02, Z(187, d), Z(145, d), wood(pick(K, '#6a4426', '#382a22', '#8a8480'), .6, .5, .5))
    g.box(x0 + .05, x1 - .05, d - .04, d - .03, Z(185, d), Z(147, d), flat(pick(K, '#a87e50', '#5c5240', '#a8a8a4'), .95))
    g.build()
    d -= .05
    board(paper(('LOST:', '1 PASSENGER.', 'FOUND:', '1 PASSENGER.', 'HE IS WALKING.'), 300, 212, red='#a8302a', pin=False), 1555, 156, 24, 16.5, d, rot=-.02, name='lost and found')


def bulkhead(K):
    """the door he comes through: a wheel with a scarf round its rim, against the cold iron"""
    m = M(K)
    x, hw, ir = X(1890), X(27), paint(pick(K, '#3f5c4e', '#1c3434', '#8098a4'), .4, .6, .6, under='#8a5a38')
    i2, br, d = paint(pick(K, '#304a3e', '#152828', '#688290'), .4, .6, .6, under='#8a5a38'), bo._brass(m, .14), .16
    g = G('bulkhead')
    r0 = .42

    def rr(w, z0, z1, r):
        pts = []
        for cx, cz, a0 in ((x + w - r, z0 + r, -90), (x + w - r, z1 - r, 0), (x - w + r, z1 - r, 90), (x - w + r, z0 + r, 180)):
            pts += [(cx + r * math.cos(math.radians(a0 + 15 * k)), cz + r * math.sin(math.radians(a0 + 15 * k))) for k in range(7)]
        return pts
    top = Z(119, d)
    g.slab(rr(hw + .16, .0, top + .08, r0 + .12), d - .06, d + .9, i2)
    g.slab(rr(hw - .02, .12, top - .06, r0), d - .16, d - .055, ir)
    g.tube([(a, d - .16, b) for a, b in rr(hw - .12, .22, top - .16, r0 - .08)] + [(rr(hw - .12, .22, top - .16, r0 - .08)[0][0], d - .16, .22)], .030, i2, 6)
    ul.rivets(g, [(a, d - .06, b) for a, b in rr(hw + .07, .06, top + .01, r0 + .05)[::2]], .030, i2, 6)
    for zz in (.55, 1.75):
        g.box(x + hw - .30, x + hw + .14, d - .22, d - .12, zz, zz + .16, br)
    zc = Z(160, d - .3)
    g.lathe([(.10, -.20), (.10, 0)], x + .02, d - .14, zc, i2, 12, 'y')
    ul.wheel(g, x + .02, d - .34, zc, .44, br, 5, .35)
    g.build()
    g, r = G('scarf'), random.Random(2)                                             # wound round and round
    n, cs = 40, ('#c8442e', '#e8b84a', '#c8442e', '#3f6a78')
    R0 = .44
    for k in range(n):
        t0 = math.radians(-60 + 262 * k / n)
        t1 = math.radians(-60 + 262 * (k + 1.15) / n)
        g.rod((x + .02 + R0 * math.cos(t0), d - .34, zc + R0 * math.sin(t0)), (x + .02 + R0 * math.cos(t1), d - .34, zc + R0 * math.sin(t1)), .066 + .006 * (k % 2), cloth(cs[(k // 4) % 4]), 8)
    a = math.radians(202)
    p = (x + .02 + R0 * math.cos(a), zc + R0 * math.sin(a))
    g.sheet(lambda q, v: (p[0] - .06 + .15 * q + .03 * math.sin(v * 5), d - .42 - .02 * math.sin(q * 6 + v * 3), p[1] + .04 - .62 * v), 5, 14, cloth('#c8442e', '#e8b84a', .07))
    for k in range(6):
        g.rod((p[0] - .05 + k * .025, d - .43, p[1] - .57), (p[0] - .05 + k * .026, d - .43, p[1] - .66), .008, cloth('#e8b84a'), 4)
    g.build()
    # the blank plate: the engine writes the station behind it
    g, q = G('blank plate'), T.d(100, 114, .16)
    g.box(X(1862), X(1918), q, q + .05, Z(114, q), Z(102, q), br)
    g.quad(X(1863.2), X(1916.8), Z(112.8, q), Z(103.2, q), q - .004, flat(pick(K, '#1c3a30', '#122c2a', '#2c4858'), .35, .5))
    g.build()


# ================================================================================================= only in one of the three
def moth(K):
    pts = [(0, 0), (4, -4), (7, 1), (3, 6), (-3, 4), (-7, 0), (-5, -6), (-1, -4)]

    def at(i):
        if i < 0:
            return
        g, d = G('moth %d noink' % i), -.7
        u, y = 892 + pts[i][0], 98 + pts[i][1]
        w = (.10, .05)[i % 2]
        for s_ in (-1, 1):
            g.poly([(X(u), d, Z(y, d)), (X(u) + s_ * w, d, Z(y, d) + .07), (X(u) + s_ * w * .8, d, Z(y, d) - .04)][::s_], emit('#e8d0a0', .7, .62))
        g.build()
    poses(K, 'moth', (882, 902, 88, 108), 8, 9, at, extra=True, wait=[2, 7])


def trickle(K, name, u, y0, y1, frames=5):
    """water that runs in a joint; region at most 10 u wide"""
    def at(i):
        g = G('%s %d noink' % (name, i))
        n, q_ = max(3, int((y1 - y0) / 17)), random.Random(int(u))
        g.rod((X(u), *T.at(y0, .10)), (X(u), *T.at(min(y1, y0 + (y1 - y0) * .5), .10)), .006, emit(pick(K, '#c8b898', '#7ac8bc', '#d0e4ff'), .5, .34), 4)
        g.rod((X(u), *T.at(y0 + (y1 - y0) * .5, .10)), (X(u), *T.at(y1, .10)), .006, emit(pick(K, '#c8b898', '#7ac8bc', '#d0e4ff'), .5, .34), 4)
        for k in range(n):
            a = y0 + (y1 - y0) * ((k + (i / frames + q_.uniform(0, .5)) % 1.) / n)
            b = min(y1, a + q_.uniform(3, 11))
            p, q = T.at(a, .11), T.at(b, .11)
            g.rod((X(u + .5 * math.sin(k * 2.1)), *p), (X(u + .5 * math.sin(k * 2.1 + 1)), *q), .012, emit(pick(K, '#e8d8b8', '#b8fff0', '#d0e4ff'), 1.2, pick(K, .62, .85, 1.)), 5)
        g.build()
    poses(K, name, (u - 5, u + 5, y0 - 2, y1 + 2), frames, 9, at)


def wet(K):
    for i, (u, y0, y1) in enumerate(((312, 40, 88), (600, 154, 206), (1176, 24, 146), (1416, 60, 206))):
        trickle(K, 'trickle%d' % (i + 1), u, y0, y1)
    for u in (312, 600, 1176, 1416, 720, 936):                                      # blue green haze out of the joints
        o = ul._lamp('AREA', (X(u), -.9, Z(70, 0)), 24, '#4aa89c', .7)
        geo.aim(o, (X(u), 1., Z(110, 1.)))
        K.glow(u, 120, 60, '#4aa89c', .06)
    K.add_ambient('drip', 312, 60, rate=.5)
    K.add_ambient('drip', 1176, 60, rate=.5)
    K.puddle(0, 218, 1920, 170, alpha=.30)
    # a lunch tin that has gone for a swim
    with grab() as o:
        g, x, d = G('floating tin'), X(1016), D(236)
        M_ = metal('#84705a', .4, .4, .4, .3)
        g.rbox(x, d, .01, .34, .24, .17, .25, M_)
        g.lathe([(.12, -.17), (.12, .17)], x, d, .16, M_, 12, 'x')
        g.tube([(x - .07, d, .26), (x - .07, d, .33), (x + .07, d, .33), (x + .07, d, .26)], .010, iron(), 5)
        g.build()
    K.sprite('lunch_tin', 'drift', 1016, 236, o, to=[7, 1], period=11, bob=[.6, 3.1, 4], z=0)
    # one ripple crosses the floor
    with grab() as o:
        geo.floor_card(crest(), X(40), D(286), 2.2, (D(228) - D(344)), z=.004, glow=1., name='ripple noink flat sharp')
    K.sprite('ripple', 'drift', 40, 300, o, to=[1800, 0], mode='pass', speed=420, wait=[4, 4], z=0)

    def fish(i):                                                                    # in the third puddle; it was not there yesterday either
        if i < 0:
            return
        g, x, d = G('fish %d noink flat' % i), X(1010), D(300)
        c, b = emit('#4c9488', .4, .34), (.0, .05, .0, -.05)[i]
        pts = [(-.45 + .09 * j, .16 * math.sin(math.pi * min(1, j / 9 * 1.0)) ** .8) for j in range(10)]
        body = [(x + a, d + b * math.sin(a * 5) + h, .003) for a, h in pts] + [(x + a, d + b * math.sin(a * 5) - h, .003) for a, h in reversed(pts)]
        g.poly(body[::-1], c)
        g.poly([(x + .30, d + b, .004), (x + .60, d + b * 3 + .24, .004), (x + .52, d + b * 3, .004), (x + .60, d + b * 3 - .24, .004)], c)
        g.lathe([(.025, 0), (0, .001)], x - .30, d + .05, .005, flat('#0a1414'), 7)
        g.build()
    poses(K, 'fish', (990, 1030, 293, 307), 4, 5, fish, extra=True, wait=[1, 5])


def deep(K):
    m, br, r = 'deep', bo._brass('deep', .16), random.Random(11)
    # barnacles in a band, y 176 to 200, along the joints
    g = G('barnacles')
    c = [flat(q, .8) for q in ('#d8d4c4', '#b8b09c', '#ece8dc', '#a09c98')]
    for _ in range(1100):
        k = r.randrange(0, 80)
        u, y = k * 24 + r.gauss(0, 3.4), r.triangular(174, 202, 190)
        if not bo.free(u, y, HOLES, 3.) or 553 < u < 681 or 952 < u < 1128 or 1240 < u < 1400:
            continue
        d, z = T.at(y, .08)
        a = r.uniform(.035, .095)
        g.lathe([(a, 0), (a * .55, -a * 1.1), (a * .35, -a * 1.05), (a * .25, -a * .5), (0, -a * .5)], X(u), d, z, r.choice(c), 7, 'y')
    g.build()
    # salt in the corners
    g = G('salt')
    for _ in range(420):
        u = r.uniform(0, 1920)
        h = 1 + 2.4 * max(0, math.sin(u * .013 + 1.2)) * max(0, math.sin(u * .037))
        if any(q.u0 < u < q.u1 for q in HOLES if not q.bottom) or h < 1.25:
            continue
        a = r.uniform(.035, .085) * min(1.8, h)
        d = D(213) - abs(r.gauss(0, .10)) * h
        g.box(X(u) - a / 2, X(u) + a / 2, d - a, d, 0, a * r.uniform(.6, 1.2), flat(r.choice(['#e8e8ec', '#d0d4e0', '#f4f2ee']), .5))
    for k in range(80):                                                             # icicles from the conduits
        u = r.uniform(4, 1916)
        d, z = T.at(46, .22)
        l = r.uniform(.12, .42)
        g.slab([(X(u) - .035, z), (X(u), z - l), (X(u) + .035, z)], d - .03, d + .03, flat('#e4e8f0', .4))
    g.build()
    # two deadlights with the sea in them
    for i, u in enumerate((640, 1160)):
        d, y, R = T.at(92)[0] - .16, 92, X(20)
        z, x = Z(y, d), X(u)
        g = G('deadlight %d' % i)
        g.ring(x, 0, z, R * .78, R * 1.06, d - .06, d + .5, br, 44)
        g.ring(x, 0, z, R * .74, R * .80, d - .09, d + .02, br, 44)
        for k in range(12):
            t = k * math.tau / 12
            g.lathe([(0, -.05), (.036, -.04), (.042, 0)], x + R * .92 * math.cos(t), d - .06, z + R * .92 * math.sin(t), br, 6, 'y')
        g.build()

        def sea(j, u=u, x=x, z=z, d=d, R=R, i=i):
            geo.card(murk(j, i), x, z, R * 1.62, R * 1.62, d - .02, glow=.42, name='sea %d %d sharp noink' % (i, j))
        poses(K, 'deadlight%d' % (i + 1), (u - 17, u + 17, y - 17, y + 17), 14, 4, sea, sync=True, wait=[16.5, 16.5])
        o = ul._lamp('AREA', (x, d - .15, z), 16, '#4ab098', .7, rot=(math.radians(70), 0, 0))
        K.glow(u, 92, 44, '#4ab098', .13)
    K.add_ambient('drip', 640, 116, rate=.2)


@ul.drawn
def murk(j=0, i=0, w=136, h=136):
    """the sea behind thick glass; in the pictures 1 to 6 (west) or 8 to 13 (east) something very large goes by"""
    from PIL import Image, ImageDraw, ImageFilter
    k = 3
    im = Image.new('RGB', (w * k, h * k))
    q = ImageDraw.Draw(im)
    a, b = (30, 104, 92), (6, 26, 32)
    for y in range(h * k):
        t = min(1., y / (h * k) * 1.15)
        q.line([(0, y), (w * k, y)], fill=tuple(int(a[c] + (b[c] - a[c]) * t) for c in range(3)))
    r = random.Random(5 + i)
    for _ in range(5):                                                              # weed
        x = r.uniform(.1, .9) * w * k
        q.line([(x + 9 * math.sin(s * .8 + j * .45), h * k - s * 26) for s in range(int(r.uniform(4, 9)))], fill=(16, 62, 52), width=9)
    n = j - (1 if i == 0 else 8)
    if 0 <= n < 6:
        x0 = (1.55 - n * .52) * w * k                                               # she comes from the east window's side and is longer than the window
        if i == 0:
            x0 = (-.55 + n * .52) * w * k
        s = 1 if i == 0 else -1
        c = (8, 34, 38)
        q.ellipse([x0 - 330, 110, x0 + 330, 320], fill=c)
        q.polygon([(x0 - s * 280, 200), (x0 - s * 520, 90), (x0 - s * 450, 210), (x0 - s * 520, 320)], fill=c)
        q.ellipse([x0 + s * 236 - 13, 196, x0 + s * 236 + 13, 222], fill=(170, 214, 190))
        q.ellipse([x0 + s * 240 - 6, 202, x0 + s * 240 + 6, 216], fill=(6, 18, 20))
        q.arc([x0 + s * 200 - 110, 200, x0 + s * 200 + 110, 280], 20 if s > 0 else 90, 90 if s > 0 else 160, fill=(26, 80, 74), width=6)
    im = im.filter(ImageFilter.GaussianBlur(3))
    q = ImageDraw.Draw(im)
    for s in range(3):                                                              # the thickness of the glass
        q.arc([14 + s * 13, 14 + s * 13, w * k - 14 - s * 13, h * k - 14 - s * 13], 200 + s * 14, 250 + s * 6, fill=(150 - s * 30, 220 - s * 34, 200 - s * 30), width=5)
    im = im.resize((w, h), Image.LANCZOS).convert('RGBA')
    mask = Image.new('L', (w * 3, h * 3), 0)
    ImageDraw.Draw(mask).ellipse([3, 3, w * 3 - 3, h * 3 - 3], fill=255)
    im.putalpha(mask.resize((w, h), Image.LANCZOS))
    return im


# ================================================================================================= in front of the fight
def front(K):
    m = M(K)
    ir, hi = pick(K, ('#1f2023', '#a8763c'), ('#141c1e', '#5ca89c'), ('#5c687a', '#c8dcf8'))
    I, H = flat(ir, .5, .5), emit(hi, .5, pick(K, .55, .5, .7))
    for i, u in enumerate((700, 1400)):
        with grab() as o:
            g, d, x, w = G('iron rib %d' % i), D(394), X(u), X(22)
            z0, z1 = .0, Z(-34, D(394))
            g.box(x - w, x + w, d, d + .06, z0, z1, I)
            for s_ in (-1, 1):                                                       # two angles riveted to a web
                a, b = sorted((x + s_ * w, x + s_ * (w - .30)))
                g.box(a, b, d - .10, d, z0, z1, I)
                g.box(*sorted((x + s_ * (w - .30), x + s_ * (w - .325))), d - .105, d - .02, z0, z1, H if s_ > 0 else I)
                g.box(*sorted((x + s_ * w, x + s_ * (w - .022))), d - .105, d - .09, z0, z1, H)
                ul.rivets(g, [(x + s_ * (w - .15), d - .10, z0 + .2 + k * .42) for k in range(int((z1 - z0) / .42))], .050, I, 8)
            for k in range(4):                                                       # stiffeners
                zz = z0 + 1.6 + k * 4.1
                g.box(x - w + .32, x + w - .32, d - .07, d, zz, zz + .22, I)
                g.box(x - w + .32, x + w - .32, d - .072, d - .06, zz + .20, zz + .225, H)
                ul.rivets(g, [(x - .22 + j * .22, d - .07, zz + .10) for j in range(3)], .040, I, 8)
            g.build()
            for e, pw, c in ((-7., 900, pick(K, '#ffcf90', '#9ae8dc', '#b8d4ff')), (8., 420, pick(K, '#a8b8d0', '#70b8b0', '#88a8e0'))):      # a cold edge of light
                o_ = geo.light('AREA', (x + e, d - 5., 11.), pw, c, 1.5)
                geo.aim(o_, (x, d, 7.))
        K.front('rib%d' % (i + 1), [(u, 388)], o, parallax=1.0, dark=.55)
    # two cables as thick as a leg, hook to hook; the piece at 480 has the tags. Parallax 1.1 pulls the pieces apart, so each is a tenth longer than its step
    for i, us in enumerate(((0, 960, 1440, 1920), (240, 720, 1200, 1680, 2160), (480,))):
        u = us[1] if i == 0 else us[0]
        with grab() as o:
            g, d, x, L, R_ = G('thick cables %d' % i), D(396), X(u), X(132.2), random.Random(i)
            for y, rr, sag, c in ((372, .21, .34 + .05 * i, '#1c1614'), (383, .24, .46, '#2e231c')):
                g.wire((x - L, d, Z(y - 4, d)), (x + L, d, Z(y - 4, d)), sag, rr, flat(pick(K, c, '#0e1416', '#3c4658'), .5 if m != 'wet' else .2, .5), 26)
            g.tube([(x - L + .1, d + .1, Z(356, d)), (x - L + .1, d - .30, Z(361, d)), (x - L + .1, d - .34, Z(384, d)), (x - L + .1, d - .1, Z(392, d))], .065, I, 8)
            if i == 2:
                for t, a, y in (('TELEPHONE', 486, 376), ('THE OTHER ONE', 545, 382)):
                    w = 46 if a < 500 else 58
                    board(ul.ul_enamel(t, bg='#28486a' if a < 500 else '#7a2a28', w=300 if a < 500 else 380, h=70), a, y, w, 10.5, d - .42, name='cable tag', rough=.4, glow=.2)
                    for e in (-.35, .35):
                        g.tube([(X(a) + e * w / 28, d - .40, Z(y - 5, d)), (X(a) + e * w / 28, d - .30, Z(y - 9, d)), (X(a) + e * w / 28, d, Z(y - 9.5, d))], .02, I, 5)
            g.build()
            o_ = geo.light('AREA', (x, d - 4., 7.), 500, pick(K, '#ffd8a8', '#a8e8dc', '#b8d4ff'), 2.)
            geo.aim(o_, (x, d, .5))
        K.front('cables%d' % i, [(u, 388)] + [(q, 388) for q in us if q != u], o, parallax=1.1, dark=.6)


def build(K):
    global T
    T = bo.Tube()
    m = M(K)
    ul.dark(K, 9., pick(K, '#0c0806', '#04080a', '#0c1220'))
    parts = [wall, pipes, west, whale, props39, shelf, spare, middle, shield, loaves, box7, doors, bulkhead, bulbs]
    parts += dict(dry=[moth], wet=[wet], deep=[deep])[m] + [front]
    for i, f in enumerate(parts):
        with own(K, 100 + i):
            f(K)
    for i, q in enumerate(LAMPS):
        with own(K, 300 + i):
            lamp(K, i, *q)
    if m == 'dry':
        with own(K, 400):
            trickle(K, 'trickle1', 312, 40, 88)
        for u in (80, 400, 720, 1200, 1480):
            K.add_ambient('dust_motes', u, 140, w=110, h=130, rate=.5)
