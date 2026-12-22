"""CAPTAIN HOLT KEEPS THE MARKET. Six in the morning, the first sun is on the awnings and on her: upright as a post between two crates in
which even the fish stand to attention. Round everything runs a line of chalk. 63 DAYS SINCE ANYBODY KICKED THE FISH.
Light: blue morning shade on the ground, one stripe of first sun from the left that finds the captain, gold on the roofs.
For who looks twice: the pigeons keep to their lane, in single file; the last fish of the parade is a very small recruit; one orange is
missing from the top of the pyramid, and there is a chalk ring where it has to go back."""
import math
import random

from PIL import Image, ImageDraw

from cards.gus_chowder import BEBAS, MARK, SLAB, _words, rad
from district import canal_market
from kit import art2d
from kit import water as wt
from kit.arch import R
from kit.life import bird
from rooms.cm_gate import setts
from scn import geo, rig
from scn.all import *

DISTRICT, WIDTH, FOOT = 'canal_market', 156., 214.
VIEW = (0., 156., 137., 234.5)
LAYERS = canal_market.pick('sky', 'far', 'mid2')
LOOK = dict(canal_market.LOOK, exposure=1.0, white=5., contrast=1.10, sat=1.14, light_tint='#ffd49a', shadow_tint='#2a4a86', tint=.17, bloom=.4)
SUN = (.72, .70, -.46)
HOLT = 73.
CREAM = '#f4ead2'


def light(K):
    rig.sky('#7fa6d8', '#d8dcec', '#5f6c94', .86)
    # the houses opposite keep the left half in the shade; the sun has come as far as the captain
    rig.sun(SUN, 15., '#ffd09a', 1.0, [(-60, 163), (40, 160), (99, 162), (99.5, 330), (300, 330)])
    geo.light('AREA', (X(78), -7., 2.8), 62, '#c8d6f4', 4.0, (rad(74), 0, 0), 1.6)


@art2d.cached
def _dash(w, h, seed=1, t=''):
    """a chalk rectangle on the ground, or a word"""
    r = random.Random(seed)
    im = Image.new('RGBA', (w, h))
    d = ImageDraw.Draw(im)
    if t:
        f = art2d.font(MARK, int(h * .82))
        b = d.textbbox((0, 0), t, font=f)
        q = Image.new('RGBA', (b[2] - b[0] + 8, b[3] - b[1] + 8))
        ImageDraw.Draw(q).text((4 - b[0], 4 - b[1]), t, font=f, fill='#fffdf4')
        im = q.resize((w, h))
        d = ImageDraw.Draw(im)
    else:
        for i in range(3):
            j = lambda: r.uniform(-3, 3)
            p = [(12 + j(), 12 + j()), (w - 12 + j(), 12 + j()), (w - 12 + j(), h - 12 + j()), (12 + j(), h - 12 + j())]
            d.line(p + [p[0]], fill=(255, 253, 244, 235), width=9)
    for _ in range(w * h // 260):
        x, y = r.uniform(0, w), r.uniform(0, h)
        d.ellipse((x - 1, y - 1, x + 1.4, y + 1), fill=(0, 0, 0, 0))
    return im


def chalk(u0, u1, y0, y1, t='', seed=1):
    w, h = X(u1) - X(u0), D(y0) - D(y1)
    floor_card(_dash(int(w * 260), int(h * (260 if t else 150)), seed, t), (X(u0) + X(u1)) / 2, (D(y0) + D(y1)) / 2, w, h, z=.006, name='floor noink flat sharp')


def words(rows, u, z, w, h, d, bg, fgs, font, px=700, name='words card sharp', rot=0., **k):
    return card(_words(tuple(rows), px, int(px * h / w), bg, tuple(fgs), font, **k), X(u), z, w, h, y=d, name=name, rot=rot)


def behind(K):
    from kit import street as st
    st.floor(K, setts('#a29a90'), y1=300, back=5., name='setts')
    wt.stall(K, 20, 'veg', 62, .30, sign='GREENS', h=2.62, trader='townd', power=16)
    wt.stall(K, 134, 'bread', 62, .30, sign='BREAD', colors=('#e0a030', CREAM), h=2.66, trader='townb', power=16)
    wt.stall(K, 77, 'flowers', 50, 1.5, sign='BLOOMS', h=2.95, trader=None, power=16)
    wt.pennants(K, (-10, 141), (60, 143), 6, d=-.2)
    wt.pennants(K, (60, 143), (166, 138), 7, d=-.2)


def notice(K):
    """hung where everybody can read it, and kept up to date"""
    g, u, d = G('notice'), HOLT + 1, -.25
    z = Z(157.2, d)
    g.box(X(u) - .86, X(u) + .86, d, d + .04, z - .29, z + .29, paint('#23314e', .4, .3, .3))
    for s in (-1, 1):
        g.wire((X(u) + s * .66, d + .02, z + .29), (X(u) + s * .72, d + .02, z + 1.1), 0, .010, wt.manila())
    g.build()
    words(['DAYS SINCE ANYBODY', 'KICKED THE FISH'], u + 6.6, z, 1.12, .44, d - .008, (0, 0, 0, 0), ['#f6ecd0', '#f6ecd0'], BEBAS, px=900, pad=.03)
    words(['63'], u - 16., z, .42, .46, d - .012, '#f6ecd0', ['#c02a20'], MARK, px=300, pad=.03, rot=.05, name='number card sharp')


def crate(K, u0, u1, cols, n, recruit=False):
    """a tilted crate, its fish laid out like a company on parade"""
    x0, x1, d0, d1, z0, z1 = X(u0), X(u1), -1.42, -.86, .46, 1.02
    w, L = wood('#c89a62', .4, .6, .3), math.hypot(d1 - d0, z1 - z0)
    a = math.atan2(z1 - z0, d1 - d0)

    def up(g, n0):
        c, s = math.cos(a), math.sin(a)
        g.v[n0:] = [(x, d0 + y * c - z * s, z0 + y * s + z * c) for x, y, z in g.v[n0:]]
    g = G('parade crate')
    n0 = len(g.v)
    g.box(x0, x1, 0, L, -.03, 0, w)
    for p, q in ((-.03, .0), (L, L + .03)):
        g.box(x0 - .03, x1 + .03, p, q, -.12, .10, w)
    for x in (x0, x1):
        g.box(x - .03, x, 0, L, -.12, .10, w)
    up(g, n0)
    for x in (x0 + .1, x1 - .16):
        g.box(x, x + .07, d0 + .02, d0 + .09, 0, z0 - .06, w)
        g.box(x, x + .07, d1 - .02, d1 + .05, 0, z1 - .06, w)
    g.box(x0 + .02, x1 - .02, d0 + .03, d0 + .05, .16, z0 - .08, paint('#2f7a8c', .5, .4, .4))
    g.build()
    i = G('ice noink')
    n0 = len(i.v)
    wt.ice(i, x0 + .01, x1 - .01, .01, L - .01, .035, 420, .038)
    up(i, n0)
    i.build()
    f = G('company')
    n0 = len(f.v)
    st_ = (x1 - x0 - .06) / n
    for k in range(n):
        x, small = x0 + .03 + st_ * (k + .5), recruit and k == n - 1
        wt.fish_(f, x, L * (.52 if not small else .24), .085, .60 if not small else .26, -math.pi / 2, cols[k % len(cols)], .125 if not small else .16)
    up(f, n0)
    f.build()


def market(K):
    crate(K, 8, 54, ('#4f8fb8', '#5c9cc4'), 9, True)
    crate(K, 92, 142, ('#e06a48', '#ea7c58'), 10)
    words(['HERRING. IN LINE.'], 31, .30, 1.35, .17, -1.40, (0, 0, 0, 0), ['#fff0c8'], BEBAS, px=700, pad=.02)
    words(['MULLET. AT EASE.'], 115.5, .30, .86, .17, -1.40, (0, 0, 0, 0), ['#fff0c8'], BEBAS, px=700, pad=.02)
    chalk(4.5, 57.5, 217, 228.4, seed=2)
    chalk(88.5, 145.5, 217, 228.4, seed=3)
    chalk(HOLT - 8, HOLT + 9, 222, 229.5, seed=5)                                   # her own place has one as well
    # the oranges, cut off by the edge of the picture
    g, x, d, q = G('oranges'), X(139), -2.5, .068
    g.box(x - .42, x + .42, d - .40, d + .40, 0, .42, wood('#a8784a', .5, .6, .3))
    r = random.Random(4)
    for lv in range(6):
        m = 6 - lv
        if m == 1:
            break
        for i in range(m):
            for j in range(m):
                if j and i not in (0, m - 1) and lv:
                    continue
                g.ball(x + (i - (m - 1) / 2) * q * 2, d + (j - (m - 1) / 2) * q * 2, .42 + q + lv * q * 1.42, q, flat(r.choice(['#f08a24', '#f49628', '#ea7e1e']), .45, .5), 14)
    g.ball(X(120.5), -2.05, q, q, flat('#f08a24', .45, .5), 14)                    # the deserter
    g.build()
    chalk(117.2, 123.8, 229.2, 234., seed=6)


def people(K):
    person('sabine', X(HOLT), -1.42, 0., 'talk', 0, glow=.06, k=1.10, tint='#e6e2ea')
    x, d, k = X(HOLT + 25), -1.86, .70
    person('towna', x, d, 0., 'look_up', 0, flip=True, glow=.26, dress=4, k=k)
    g = G('ice cream')
    hx, hz = x - 1.9 * k / 28, 17.9 * k / 26.63
    a, b, q = hx - .07, d - .03, hz + .06
    g.lathe([(0, -.20), (.066, .07), (.072, .07), (0, .07)], a, b, q, wood('#d8a050', .3, .6, 0.), 12)
    g.ball(a, b, q + .13, .092, flat('#f79ab4', .5), 16)
    g.ball(a + .01, b, q + .25, .080, flat('#fff2d0', .5), 16)
    g.ball(a + .015, b - .02, q + .335, .028, flat('#d02a30', .3), 8)
    g.build()
    chalk(10, 30, 229.4, 233.4, 'PIGEONS')
    for i, (u, p) in enumerate(((38, 'stand'), (49.5, 'stand'), (61, 'stand'))):
        bird(K, 'pigeon', u, 232.2, pose=p, k=.86)


def build(K):
    behind(K)
    notice(K)
    market(K)
    people(K)
