"""Salt Street. A cathedral that nobody built: it has grown, white and silent, and it is full of people waiting.

The picture: three vaults of unequal width, the middle one so high that it leaves the picture. In it hangs a round window of salt with one lamp
behind it, and its light lies on the floor as eight petals. Under it people sit and wait. On second sight every edge in the room is a right angle.
On third sight one notices the rule: WHAT IS CARVED IS WHITE, WHAT IS REAL HAS A COLOR.
The light: the rose (740, 56), apricot; around it the cool bounce of the whole room, violet in the niches, never black. One small lamp at every
bench end. Mood `lit` (sx_salt_open): six warm wall lamps, and one sees that the ribs of the vault are staircases of cubes.

Small stories
* S1 (160, 204) a bucket for icy days, marked SALT. It is empty. The stairs behind it are swept, one broom wide.
* S2 (300, 104) a birdcage, its door open; the bird of salt sits on the topmost trunk and has its back to it.
* S3 (300, 172) in `lit`: the dust on the counter has a gap in the shape of a sitting cat. She lives in the landing now.
* S4 (497, 178) pillar no. 3 has three smooth hollows at three heights: a tall tongue, a middling one and a child's.
* S5 (709, 190) the hands of the couple have grown together. Nobody has scraped them apart.
* S6 (752, 160) the newspaper has two holes, and behind them are eyes.
* S7 (864, 206) the knitting is real, red wool. The ball has rolled off, and somebody has put a saucer under it.
* S8 (1120, 156) BACK IN FIVE MINUTES, so overgrown that only the edge of the I is ink.
* S9 (1262, 176) one arm of the turnstile shines: once a day somebody turns it so that it does not forget how.
* S10 Mrs. Abernathy (430, 244): in her hand of salt a real cup, and it steams.
And: thirty-one labels TO: THE SEA and one TO: ANYWHERE ELSE; skis with a tag OPTIMIST; a dog of salt on a real leash and beside it fresh water; a
bricklayer's trowel in pillar no. 1 (Miss Boggs wonders still); DO NOT LEAN ON THE WALL. IT IS NOT FINISHED.; a weighing machine that says WAIT.

States: hats (sx_day, only in `lit`): the lost property on the ten who sit, and a paper crown for the dog; salt_nico and salt_tess
(line:services>=10 and >=20): two late passengers on the free places."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from district.sea_line import hour
from kit import art2d
from kit import salt as sa
from kit import under as ul
from kit.arch import *
from scn import geo, rig
from scn.all import *
from scn.core import CT, S
from scn.shade import Sh, cached

DISTRICT = 'sea_line'
PREVIEW = ['nico', 'insp_brawler', 'insp_heavy', 'boggs', 'nico']
LAYERS = []
LOOK, META, LIGHTMAP = hour('sx_salt')
LOOK = dict(LOOK, light_tint='#fff0dc', lift='#1a1730', gain='#fffdf4', shadow_tint='#7f78b4', exposure=1.52, contrast=1.15, sat=1.10)
META = dict(META, grade=dict(META['grade'], lift='#0e0b16', gain='#fffaf0', vignette=.14, contrast=1.05))
LIGHTMAP = dict(LIGHTMAP, tint=(1.02, 1.0, .985))
LATE = dict(
    salt_nico=dict(region=(893, 932, 146, 222), requires='line:services>=10'),
    salt_tess=dict(region=(877, 904, 146, 222), requires='line:services>=20', over='salt_nico'))
STATES = LATE
FED, BEB, MARK, SLAB = 'Federo-Regular.ttf', 'BebasNeue-Regular.ttf', 'PermanentMarker-Regular.ttf', 'AlfaSlabOne-Regular.ttf'
GREEN = '#1f4a3a'
ROSE = (740, 56)
RD = 1.35                                                        # how deep the wall of the crossing stands
TOPZ = 9.6
q4 = lambda v: round(v * 4) / 4.
lit = lambda K: K.mood == 'lit'


def light(K, k=1.):
    up = 1.12 if K.mood == 'lit' else 1.
    rig.sky('#cfcbee', '#dcd6ec', '#b6acd0', .50 * up)
    n = 3
    w = X(K.W) / n
    for i in range(n):                                             # soft panels over the viewer's head: people read everywhere
        o = geo.light('AREA', (w * (i + .5) - 8., -13., 13.), (1900 if i == 1 else 1760) * k * up, '#fff4e2' if K.mood != 'lit' else '#fff0dc', w * .55, size_y=4.)
        o.visible_glossy = False
        geo.aim(o, (w * (i + .5), -1.5, 1.4))


def light_lit(K):
    light(K)


class own:
    """a part with its own dice"""
    def __init__(s, K, seed):
        s.K, s.seed = K, seed

    def __enter__(s):
        s.old, s.K.rng = s.K.rng, random.Random(s.seed)
        return s.K.rng

    def __exit__(s, *a):
        s.K.rng = s.old


def put(path, u, y, w, h, d=-.03, rot=0., glow=.14, name='card sharp', **k):
    """a picture w x h UNITS large with its middle at screen (u, y), d metres deep"""
    return geo.card(path, X(u), Z(y, d), w / 28., h / 26.63, y=d, rot=rot, glow=glow, name=name, **k)


# ================================================================================================= materials
@cached
def wall(c='#fbf2e6', low='#a29acb', dark=1., y0=70., y1=-14., ao=.55):
    """salt that gets lost in violet towards the top of the picture; dark = how much of it"""
    s = Sh('saltwall')
    p, a, b = s.pos(), lin(c), lin(low)
    z = s.xyz(p)[2]
    col = s.mix(s.smooth(s.noise(p, .55, 3.), .34, .74), a, tuple(.72 * i + .28 * j for i, j in zip(a, b)))
    col = s.mix(s.mul(s.inv(s.ao(ao, 3)), .92), col, b)
    e, nor = s.edge(.018, 2)
    col = s.mix(s.mul(e, .45), col, lin('#fffaf4'))
    col = s.mix(s.mul(s.smooth(z, Z(y0), Z(y1)), dark), col, lin('#57548c'))
    return s.pbr(col, rough=.88, normal=nor, spec=.10)


def front_wall(K):
    return wall(dark=.55 if lit(K) else .92)


def niche_wall(K, c='#d9d5ec', dark=None):
    return wall(c, '#8f88c0', dark=(.50 if lit(K) else .90) if dark is None else dark, y0=96., y1=-6., ao=.8)


@cached
def floor_mat():
    """tiles of 46 units under a thin crust: wide shapes, hardly any contrast"""
    s = Sh('saltfloor')
    uv, p = s.uv(), s.pos()
    v, j = s.bricks(uv, 46 / 28., 4.6, .022, .0, .4)
    a, b = lin('#d3c9d2'), lin('#c9bfcd')
    col = s.mix(v, a, b)
    crust = s.smooth(s.noise(s.vec(*[s.mul(i, k) for i, k in zip(s.xyz(p)[:2], (.35, .13))]), 1., 3., .55), .42, .66)
    col = s.mix(s.mul(crust, .62), col, lin('#e2d8da'))
    col = s.mix(s.mul(j, s.mixf(crust, .52, .12)), col, lin('#a89dba'))
    near = s.smooth(s.xyz(p)[1], -2.0, .3)
    col = s.mix(s.mul(near, .45), col, lin('#b5abcc'))
    return s.pbr(col, rough=.62, spec=.18)


@cached
def tinted(c, e=1.):
    return emit(c, e, e)


# ================================================================================================= pictures
@art2d.cached
def petals_png(w=1200, h=416, soft=0):
    """the light of the rose on the floor: eight petals of small squares, brighter toward the middle"""
    r = random.Random(8)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    halo = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(halo)
    cx, cy, sq = w / 2, h / 2, h / w
    d.ellipse((w * .15, h * .15, w * .85, h * .85), fill=80)
    d.ellipse((w * .26, h * .26, w * .74, h * .74), fill=100)
    halo = halo.filter(ImageFilter.GaussianBlur(w * .045))
    im.paste(Image.new('RGBA', (w, h), (255, 170, 148, 255)), (0, 0), halo)
    lay = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    R = w * .485

    def pt(a, rr, side):
        x, y = rr * math.cos(a) - side * math.sin(a), rr * math.sin(a) + side * math.cos(a)
        return cx + x * R, cy + y * R * sq
    for k in range(8):
        a = k * math.pi / 4 + math.pi / 8
        n = 11
        for i in range(n):
            t0, t1 = .22 + .76 * i / n, .22 + .76 * (i + 1) / n
            t = (i + .5) / n
            half = .275 * math.sin(math.pi * min(1., (t * .86 + .10))) ** .8 * (.46 + .62 * t)
            m = max(1, round(half / .042))
            for j in range(-m, m):
                s0, s1 = half * j / m, half * (j + 1) / m
                q = t + r.uniform(-.13, .13)
                c = tuple(round(x + (y - x) * min(1, max(0, q))) for x, y in zip((255, 244, 226), (255, 158, 138)))
                edge = abs(j + .5) > m - 1
                al = round((240 if not edge else 190) - 24 * t + r.uniform(-12, 8))
                o = r.uniform(0, .016) if edge else 0
                d.polygon([pt(a, t0 + .001, s0 + o), pt(a, t1 - .001, s0 + o), pt(a, t1 - .001, s1 - o), pt(a, t0 + .001, s1 - o)], fill=c + (al,))
    for k in range(8):                                             # eight small lights between the tips, and the lamp itself in the middle
        a = k * math.pi / 4
        d.polygon([pt(a, .86, -.030), pt(a, .92, -.030), pt(a, .92, .030), pt(a, .86, .030)], fill=(255, 196, 160, 150))
    for k in range(16):
        a = k * math.pi / 8
        d.polygon([pt(a, .05, -.022), pt(a, .165, -.030), pt(a, .165, .030), pt(a, .05, .022)], fill=(255, 238, 212, 215))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(w / 900.)))
    return im


@art2d.cached
def star_png(n=480):
    p = ul.Pen(n, n)
    c = n / 2
    for k in range(16):
        a = k * math.pi / 8
        R = n * (.47 if k % 2 == 0 else .30)
        for s, col in ((-1, '#c49a50'), (1, '#ddb86c')):
            b = a + s * math.pi / 16
            p.poly([(c, c), (c + R * math.cos(a), c + R * math.sin(a)), (c + n * .13 * math.cos(b), c + n * .13 * math.sin(b))], col)
    p.ell(c, c, n * .07, n * .07, '#e6c680', '#a87c3c', 4)
    p.ell(c, c, n * .488, n * .488, None, '#c49a50', 5)
    return p.done()


@art2d.cached
def path_png(pts, w=1440, h=150, y0=210):
    """one broom wide: the crust is gone, and one sees the strokes"""
    k, r = 3, random.Random(2)
    im = Image.new('L', (w * k, h * k), 0)
    d = ImageDraw.Draw(im)
    fine = []
    for (a, b), (c, e) in zip(pts, pts[1:]):
        n = max(2, int(abs(c - a) / 4))
        fine += [(a + (c - a) * i / n, b + (e - b) * (3 * (i / n) ** 2 - 2 * (i / n) ** 3)) for i in range(n)]
    for x, y in fine:
        d.rectangle(((x - 9) * k, (y - y0 - 5.) * k, (x + 9) * k, (y - y0 + 5.) * k), fill=30)
    im = im.filter(ImageFilter.GaussianBlur(5.))
    out = Image.new('RGBA', im.size, (168, 162, 208, 255))
    out.putalpha(im)
    return out


@art2d.cached
def glow_png(n=400, c0=(255, 250, 232), c1=(255, 150, 116)):
    im = Image.new('RGBA', (n, n))
    px = im.load()
    for y in range(n):
        for x in range(n):
            t = min(1., math.hypot(x - n / 2, y - n / 2) / (n / 2)) ** .9
            px[x, y] = tuple(round(a + (b - a) * t) for a, b in zip(c0, c1)) + (255,)
    return im


@art2d.cached
def sign_png(t, w, h, bg=GREEN, fg='#f4efe2', font=FED, size=.62, gold=True, over=0, seed=1):
    """white enamel capitals on bottle green with a thin gold rule; over = how many squares of salt sit on it"""
    p = ul.Pen(w, h, bg)
    if gold:
        p.rect(h * .07, h * .07, w - h * .07, h - h * .07, None, 0, '#d8b05c', max(2, h * .03))
    ts = (t,) if isinstance(t, str) else t
    for i, q in enumerate(ts):
        p.text(q, font, h * size / len(ts) * (1.12 if len(ts) > 1 else 1.), w / 2, h * (i + .5) / len(ts) + (0 if len(ts) == 1 else (.5 - i) * h * .05), fg, w * .90)
    r = random.Random(seed)
    for _ in range(over):
        s = h * r.uniform(.05, .22)
        x, y = r.choice((r.uniform(0, w * .2), r.uniform(w * .75, w))), h - abs(r.gauss(0, h * .3))
        p.rect(x, y - s, x + s, y, r.choice(('#f6f0ea', '#e4dff0', '#cfcbea')))
    return p.done()


@art2d.cached
def label_png(t, bg='#f4e6c0', fg='#8a2430', w=280, h=150):
    p = ul.Pen(w, h, bg)
    p.rect(8, 8, w - 8, h - 8, None, 0, fg, 5)
    ts = t.split('|')
    for i, q in enumerate(ts):
        p.text(q, BEB, h * .84 / len(ts), w / 2, h * (i + .5) / len(ts), fg, w * .86)
    return p.done()


@art2d.cached
def paper_png(head='SATURDAY', eyes=False, seed=0, w=300, h=270, front=False):
    """white letters on white paper: a relief, nothing else"""
    p, r = ul.Pen(w, h, '#f3eef0'), random.Random(seed)
    hi, lo = '#fffdf8', '#b9b4dc'
    if front:
        for dx, c in ((6, '#8f8bca'), (3, '#b4afdc'), (0, '#fffdf8')):
            p.text(head, SLAB, 104, w / 2 + dx, h * .46 + dx, c, w * .92)
        for y in (12, h - 22, h - 12):
            p.rect(16, y, w - 16, y + 3, lo)
        return p.done()
    for dx, c in ((2.6, lo), (0, hi)):
        p.text(head, SLAB, 44, w / 2 + dx, 34 + dx, c, w * .9)
        for k in range(3):
            for j in range(9 if k != 1 else 4):
                y = 76 + j * 20 + (0 if k != 1 else 104)
                p.rect(18 + k * 92 + dx, y + dx, 18 + k * 92 + r.uniform(60, 80) + dx, y + 7 + dx, c)
    p.rect(110, 74, 190, 164, '#e2ddee', 0, lo, 3)
    p.line([(w / 2, 0), (w / 2, h)], '#d5d0e6', 3)
    im = p.done()
    if eyes:
        d = ImageDraw.Draw(im)
        for x in (112, 188):                                       # S6
            d.ellipse((x - 25, 88, x + 25, 134), fill='#4d4a80')
            d.ellipse((x - 20, 94, x + 20, 130), fill='#fbf6f0')
            d.ellipse((x - 3, 100, x + 17, 124), fill='#5a5790')
            d.ellipse((x + 8, 103, x + 14, 109), fill='#ffffff')
    return im


@art2d.cached
def minutes_png(w=300, h=200):
    """S8"""
    p = ul.Pen(w, h, '#f3eee6')
    for t, y in (('BACK IN', 58), ('FIVE MINUTES', 138)):
        for dx, c in ((2.5, '#b9b4dc'), (0, '#fffdf8')):
            p.text(t, BEB, 62, w / 2 + dx, y + dx, c, w * .88)
    p.rect(77, 112, 83, 164, '#1c1a26')
    return p.done()


@art2d.cached
def cat_png(w=768, h=208):
    """S3: dust on the counter, and where nobody can have put his hand a sitting cat"""
    r = random.Random(5)
    im, m = Image.new('RGBA', (w, h), (0, 0, 0, 0)), Image.new('L', (w, h), 0)
    d, q, c = ImageDraw.Draw(im), ImageDraw.Draw(m), 330
    q.ellipse((c - 78, 84, c + 78, 214), fill=255)                                   # she sat with her back to the luggage
    q.ellipse((c - 48, 18, c + 48, 108), fill=255)
    q.polygon([(c - 46, 62), (c - 50, 0), (c - 8, 30)], fill=255)
    q.polygon([(c + 46, 62), (c + 50, 0), (c + 8, 30)], fill=255)
    q.line([(c + 60, 186), (c + 130, 190), (c + 172, 158), (c + 160, 122)], fill=255, width=24, joint='curve')
    px = m.load()
    for x in range(0, w, 6):
        for y in range(0, h, 6):
            if px[x, y] < 100 and r.random() < .93 * min(1., x / 90, (w - x) / 90):
                d.rectangle((x, y, x + r.choice((5, 6, 8)), y + r.choice((5, 6, 8))), fill=r.choice(((252, 247, 242, 250), (238, 232, 244, 250), (222, 217, 240, 245))))
    return im


# ================================================================================================= the shell
def steps(xc, hw, zs, rise, dz=.25, foot=-.1):
    """a round arch as a staircase: openings [(x0, x1, z0, z1)] in quarters of a metre"""
    out = [(q4(xc - hw), q4(xc + hw), foot, q4(zs))]
    z = q4(zs)
    while z < zs + rise - .01:
        t = (z + dz * .5 - zs) / rise
        h = hw * math.sqrt(max(0., 1 - t * t))
        if h > .12:
            out.append((q4(xc - h), q4(xc + h), z, z + dz))
        z += dz
    return out


def calm(x, z):
    """the calm strip: heads and rings are read against it"""
    lo, hi = Z(214), Z(168)
    return .10 if z < hi else min(1., .10 + (z - hi) / 1.0)


def shell(K):
    f, r = front_wall(K), random.Random(1)
    b = G('dark flat noink')
    b.box(-1, X(K.W) + 1, 4.6, 4.7, -3, 12, flat('#5c5a94', 1.))
    b.build()
    # openings of the front plane, from the west: tunnel, stairs, luggage, the crossing, kiosk, the way in
    keep = steps(X(48), 1.45, 2.55, 1.45) + steps(X(193), 1.50, 2.6, 1.25) + steps(X(330), 3.25, 3.10, 2.65) + steps(X(740), 7.15, 3.0, 9.6, .5) \
        + steps(X(1066), 3.95, 3.25, 3.2) + [(X(1226), X(1274), -.1, q4(Z(137))), (q4(X(1390) - 1.34), q4(X(1390) + 1.34), -.1, q4(Z(103) + .2))]
    g = G('front wall noink')
    sa.skin(g, 0, 51.5, 0, TOPZ, 0, seed=3, mat=f, calm=calm, keep=keep, split=.46)
    g.build()
    # archivolts: the same arches again, one step smaller and one step deeper
    n = niche_wall(K, '#e9e4f0')
    for i, (xc, hw, zs, rise, dz) in enumerate(((X(330), 3.0, 3.0, 2.4, .25), (X(1066), 3.75, 3.1, 3.0, .25), (X(740), 6.75, 2.8, 8.9, .5), (X(740), 6.25, 2.6, 8.2, .5))):
        d = .30 if i < 2 else .36 + .34 * (i - 2)
        g = G('rib %d' % i)
        ks = steps(xc, hw, zs, rise, dz)
        W = hw + 1.0
        sa.skin(g, q4(xc - W), q4(xc + W), 0, min(TOPZ, q4(zs + rise + .75)), d, seed=20 + i, mat=n, calm=calm, keep=ks, split=.12, out=.03, back=.16)
        g.build()
    nd, nx = niche_wall(K), niche_wall(K, '#c9c5e8')
    x, z, R = X(ROSE[0]), Z(ROSE[1], RD), 1.78
    hole = [(q4(x - h), q4(x + h), q4(z + k * .25 - .125), q4(z + k * .25 - .125) + .25) for k in range(-7, 8) for h in [math.sqrt(max(0, R * R - (k * .25) ** 2))] if h > .2]
    g = G('crossing wall noink')
    sa.skin(g, X(530), X(950), 0, TOPZ, RD, seed=9, mat=nd, calm=lambda a, c: .25 + .75 * calm(a, c), keep=hole, split=.40, out=.13)
    g.build()
    g = G('niches noink')
    sa.skin(g, X(230), X(428), 0, 6.4, 2.9, seed=31, mat=nx, calm=calm, split=.3)
    sa.skin(g, X(948), X(1184), 0, 7., 1.55, seed=32, mat=nd, calm=calm, split=.36)
    sa.skin(g, X(1200), X(1300), 0, 4.2, 2.6, seed=33, mat=nx, calm=calm, split=.2)
    g.build()
    # the ribs of the vault: staircases of cubes that climb past the rose
    g = G('vault ribs')
    m = niche_wall(K, '#f2ecf0', .30 if lit(K) else .80)
    for sd in (-1, 1):
        for (x0, z0, x1, z1, w) in ((5.9, 2.9, 1.3, 9.4, .42), (5.9, 2.9, 4.0, 9.4, .34)):
            n_ = 22
            for k in range(n_):
                t = k / (n_ - 1)
                a = x0 + (x1 - x0) * (1 - math.cos(t * math.pi / 2)) if x1 < 2 else x0 + (x1 - x0) * t ** 1.6
                c = z0 + (z1 - z0) * (math.sin(t * math.pi / 2) if x1 < 2 else t)
                xx = x + sd * a
                if math.hypot(xx - x, c + .15 - z) < R + .42:
                    continue
                s = w * (1. + .10 * (k % 2))
                g.box(xx - s / 2, xx + s / 2, RD - .24 - .007 * k - (.05 if w < .4 else 0), RD + .02, c + .002 * k, c + .36 + .003 * k, m)
    g.build()
    g = G('floor')
    g.quadz(-1, X(K.W) + 1, -20, 4.6, 0, floor_mat())
    g.build()


def floor_light(K):
    px = ((1390, 219), (1300, 246), (1180, 268), (1040, 322), (960, 322), (860, 282), (790, 284), (670, 334), (600, 330), (470, 262), (400, 262), (300, 236), (200, 217))
    w, y0, h = 1440, 210, 150
    geo.floor_card(path_png(px, w, h, y0), X(720), (D(y0) + D(y0 + h)) / 2, X(w), D(y0) - D(y0 + h), z=.006, glow=0., name='path noink flat')
    geo.floor_card(star_png(), X(740), D(286), 60 / 28., 60 / 28. * 1.12, z=.010, rough=.4, glow=.10, name='star noink flat')
    dd = D(286 - 26) - D(286 + 26)
    geo.floor_card(petals_png(), X(740), D(286), 156 / 28., dd * 1.04, z=.014, glow=.52, name='petals noink flat')
    o = geo.light('SPOT', (X(740), -1.0, 7.4), 620, '#ffc79c', .8, spot=36)
    geo.aim(o, (X(740), D(286), 0))
    K.glow(740, 280, 84, '#ffb890', .16, rim=.5)


def rose(K):
    """eight petals, each of cubes that point to the lamp; one of them has a crack, mended with wax"""
    x, z, r = X(ROSE[0]), Z(ROSE[1], RD), random.Random(7)
    cols = [sa.lucid('#fff3d8', 1.42), sa.lucid('#ffe0b8', 1.24), sa.lucid('#ffbf9c', 1.10), sa.lucid('#ff9f8c', .98), sa.lucid('#f58592', .90)]
    g, w = G('rose noink'), G('rose tracery noink')
    wm = sa.salt('#f4ecf2', '#a596cc', glow=.04)
    bk = sa.salt('#b9a9d6', '#8a7cba', glow=.10)
    disc = G('rose ground noink')                                    # the ground they stand on: salt with the lamp far behind it
    for i in range(-9, 10):
        for j in range(-9, 10):
            if math.hypot(i, j) < 9.2:
                q = .16 - r.uniform(0, .07)
                disc.box(x + i * .2 - .1, x + i * .2 + .1, RD + q, RD + .5, z + j * .2 - .1, z + j * .2 + .1, bk)
    disc.build()

    def piece(G_, a, rr, side, s, sl, d0, d1, m):
        """a cube whose edges point to the lamp: rr from the middle, side beside the axis a"""
        c0, s0 = math.cos(a), math.sin(a)
        pts = [(rr - sl / 2, side - s / 2), (rr + sl / 2, side - s / 2), (rr + sl / 2, side + s / 2), (rr - sl / 2, side + s / 2)]
        G_.slab([(x + p * c0 - q * s0, z + (p * s0 + q * c0) * 1.0) for p, q in pts], d0, d1, m)
    for k in range(8):
        a = k * math.pi / 4 + math.pi / 8
        n = 8
        for i in range(n):                                           # a petal: narrow at the lamp, full, and a blunt tip
            t = (i + .5) / n
            rr = .50 + 1.06 * t
            half = (.10, .17, .235, .285, .315, .315, .265, .15)[i]
            m = max(1, round(half / .085))
            for j in range(-m, m):
                q = min(4, max(0, int(t * 4.2 + r.uniform(-.35, .55) + (.7 if abs(j + .5) > m - 1 else 0))))
                sd = half * (j + .5) / m
                piece(g, a, rr + r.uniform(-.010, .010), sd, half / m - .010, 1.06 / n - .010, RD - .02 - r.uniform(0, .10) - .10 * (1 - abs(j + .5) / m), RD + .30, cols[q])
        b = a + math.pi / 8                                          # tracery between two petals: a stem that opens into a fork
        for i in range(3):
            piece(w, b, .56 + i * .19, 0, .075 + .012 * i, .18, RD - .12 - .03 * (i % 2), RD + .30, wm)
        for sd in (-1, 1):
            for i in range(4):
                piece(w, b + sd * (.045 + .050 * i), 1.14 + i * .155, 0, .085, .165, RD - .12 - .03 * (i % 2), RD + .30, wm)
        piece(g, b, 1.36, 0, .15, .15, RD - .03, RD + .3, cols[4])          # and a small light in every fork
        piece(g, b, 1.52, 0, .09, .09, RD - .03, RD + .3, cols[3])
    for k in range(16):
        piece(g, k * math.pi / 8, .235, 0, .070, .15, RD - .04, RD + .4, cols[0])
        piece(w, k * math.pi / 8 + .1, .38, 0, .13, .055, RD - .10, RD + .4, wm)
    g.ball(x, RD + .02, z, .13, tinted('#fffaf0', 1.9), 14)
    for k in range(52):                                              # the rim: cubes of all sizes
        a = k * math.pi / 26
        s = r.uniform(.17, .30)
        rr = 1.78 + r.uniform(-.02, .06)
        cx, cz = x + rr * math.cos(a), z + rr * math.sin(a)
        w.box(cx - s / 2, cx + s / 2, RD - r.uniform(.16, .34), RD + .2, cz - s / 2, cz + s / 2, wm)
    g.build()
    w.build()
    a = math.pi / 8 + math.pi / 4 * 5                                  # the crack
    cr, ps, wax = G('wax noink'), [], paint('#e8b23c', .35, .0, .0)
    for i in range(7):
        rr, sd = .55 + i * .15, (.09 if i % 2 else -.07)
        ps.append((x + rr * math.cos(a) - sd * math.sin(a), RD - .27, z + rr * math.sin(a) + sd * math.cos(a)))
    cr.tube(ps, .030, wax, 6)
    for q in ps[1::2]:
        cr.rod(q, (q[0], q[1] - .01, q[2] - .13), .017, wax, 6)
        cr.ball(q[0], q[1] - .01, q[2] - .13, .026, wax, 6)
    cr.build()
    o = geo.light('POINT', (x, RD - 1.2, z - .1), 120, '#ffc49c', .7)
    o.visible_glossy = False
    K.glow(ROSE[0], ROSE[1], 74, '#ffb890', .20)
    K.add_life('shaft', x=740, y=74, w=86, h=226, angle=0, color='#ffc8a4', energy=.07)
    K.add_ambient('dust_motes', 740, 113, w=80, h=34, rate=2.2)


def pillars(K):
    """four of them. No. 3 (497) has three smooth hollows, no. 1 a trowel; no. 4 (443) holds Boggs's second cap"""
    m = wall('#fbf5ee', dark=.50 if lit(K) else .88)
    for i, (u0, u1, no) in enumerate(((420, 466, '4'), (474, 520, '3'), (1180, 1226, '2'), (1274, 1320, '1'))):
        r, g = random.Random(40 + i), G('pillar ' + no)
        x0, x1, z = X(u0), X(u1), 0.
        g.box(x0 - .10, x1 + .10, -.40, .1, 0, .20, m)
        z = .20
        while z < TOPZ:
            h = .50 if z < Z(164) or r.random() < .55 else .25
            k = .012 if z < Z(164) else .07
            a, b, c = r.uniform(-k, k), r.uniform(-k, k), r.uniform(0, k)
            top = max(0., (z - Z(60)) * .16)                           # they widen toward the vault, in steps
            top = round(top * 4) / 4
            if h == .5 and z > Z(164) and r.random() < .4:
                q = x0 + (x1 - x0) * r.choice((.4, .5, .62))
                g.box(x0 + a - top, q, -.30 - c, .1, z, z + h, m)
                g.box(q, x1 + b + top, -.30 - r.uniform(0, k), .1, z, z + h, m)
            else:
                g.box(x0 + a - top, x1 + b + top, -.30 - c, .1, z, z + h, m)
            z += h
        g.build()
        c = G('pillar crust noink ' + no)
        sa.grow(K, [(x0 - .30, x1 + .30, -.62, -.36, 0)], 50 + i, 1, 26, .62, g=c, mat=sa.salt())
        for _ in range(26):                                            # dice on its edges
            zz, s, sd = r.uniform(Z(162), Z(-20)), r.choice((.05, .08, .12)), r.choice((x0, x1))
            c.rbox(sd, -.31 - r.uniform(0, .03), zz, s, s, s, r.uniform(-.07, .07), sa.salt())
        c.build()
        put(sign_png(no, 90, 90, size=.72), (u0 + u1) / 2, 100 if no in '42' else 114, 10, 10, -.38, name='number sharp')
    g = G('hollows')                                                   # S4
    hol, rim_ = paint('#b9b2e2', .25, .0, .0), paint('#fffdf8', .2, .0, .0)
    for u, y, a, b in ((489, 168, 5.6, 5.2), (503, 177, 4.7, 4.4), (491, 189, 3.6, 3.2)):
        xx, zz = X(u), Z(y, -.31)
        for (k, d, mm) in ((1.22, -.327, rim_), (1., -.334, hol)):
            g.slab([(xx + a / 28 * k * math.cos(t * .314), zz + b / 26.6 * k * math.sin(t * .314)) for t in range(20)], d, d + .004, mm)
    g.build()
    h = G('hook')                                                      # Boggs's second cap
    xx, zz = X(443), Z(143, -.4)
    h.rod((xx, -.30, zz), (xx, -.46, zz + .02), .016, brass(), 6)
    navy = cloth('#3a4f80')
    h.lathe([(.20, 0), (.215, .05), (.205, .12), (0, .15)], xx, -.44, zz - .17, navy, 18)
    h.lathe([(.202, -.005), (.206, .035)], xx, -.44, zz - .17, cloth('#c23a32'), 18)
    h.slab([(xx - .17, zz - .175), (xx - .10, zz - .235), (xx + .10, zz - .235), (xx + .17, zz - .175)], -.66, -.62, paint('#1c1c26', .2, 0, 0))
    h.ball(xx, -.655, zz - .095, .036, brass(), 8)
    h.build()
    t = G('trowel')                                                    # a whole bricklayer's trowel, handle outward
    xx, zz = X(1297), Z(140, -.3)
    t.slab([(xx - .26, zz - .02), (xx + .02, zz - .17), (xx + .22, zz - .03), (xx + .02, zz + .17)], -.355, -.325, metal('#9aa0ac', .25, .25, .2))
    t.tube([(xx + .10, -.34, zz - .01), (xx + .10, -.46, zz + .05), (xx + .16, -.52, zz + .01)], .020, steel(), 6)
    t.rod((xx + .15, -.50, zz + .01), (xx + .34, -.72, zz - .10), .046, wood('#c8652a', .4, .3, .1), 9)
    t.build()


def crust(K):
    """what has grown along the foot of the wall, everywhere but where people walk through"""
    faces = [(X(a), X(b), -.42, -.02, 0) for a, b in ((92, 146), (240, 262), (396, 416), (524, 552), (940, 958), (1322, 1344), (1430, 1440))]
    g = G('crust noink')
    m = sa.salt()
    sa.grow(K, faces, 61, 1, 20, .62, g=g, mat=m, loaf=4)
    sa.grow(K, [(X(556), X(930), RD - .5, RD - .05, 0)], 62, 6, 90, .8, g=g, mat=m, loaf=16)
    sa.grow(K, [(X(1200), X(1300), .9, 2.4, 0)], 63, 2, 30, .8, g=g, mat=m)
    g.build()


# ================================================================================================= from west to east
def tunnel(K):
    """the platform's end: nobody will ever ride out of it again"""
    x, r = X(48), random.Random(11)
    for i in range(5):                                                 # the tube, ring behind ring, each a little darker
        c = ('#dcd7ee', '#c4c0e6', '#a9a6d8', '#8f8cc8', '#7774b4')[i]
        g = G('bore ring %d' % i)
        ks = steps(x, 1.30 - i * .13, 2.45 - i * .14, 1.35 - i * .15, .125, -.2)
        sa.skin(g, x - 1.75, x + 1.75, -.1, 4.5, .35 + i * .62, seed=70 + i, cell=.5, split=.3, out=.05, mat=wall(c, '#7c79bc', dark=0.), keep=ks, back=.2)
        g.build()
    b = G('end of the line flat')
    b.box(x - 2, x + 2, 3.55, 3.6, -.1, 5, flat('#6a67a6', 1.))
    b.build()
    t = G('teeth')                                                     # castings under salt: the teeth of a gear
    m = sa.salt('#fdf7f0')
    for k in range(-6, 7):
        a = math.pi / 2 - k * .235
        xx, zz = x + 1.60 * math.cos(a), 2.55 + 1.60 * math.sin(a)
        n = len(t.v)
        t.box(xx - .115, xx + .115, -.24, .0, zz - .15, zz + .15, m)
        for q in range(n, len(t.v)):
            X_, Y_, Z_ = t.v[q]
            c, s = math.cos(a - math.pi / 2), math.sin(a - math.pi / 2)
            t.v[q] = (xx + (X_ - xx) * c - (Z_ - zz) * s, Y_, zz + (X_ - xx) * s + (Z_ - zz) * c)
    t.build()
    g = G('buried track noink')
    sa.grow(K, [(x - 1.25, x + 1.25, .05, 2.6, 0)], 12, 5, 90, .75, g=g, loaf=22)
    g.build()
    g = G('rail ends')
    for sd in (-.55, .50):
        g.box(x + sd - .035, x + sd + .035, -.05, 1.2, .10, .17, metal('#9a5a3a', .5, .8, .5))
    g.build()
    p = G('tube')                                                      # the pneumatic tube, and its flap: the only clean brass
    xx = X(128)
    p.tube([(xx, -.12, Z(-30)), (xx, -.12, Z(104))], .125, sa.salt('#fbf5ee'), 14)
    for y in (6, 40, 74):
        p.lathe([(.125, -.05), (.165, -.05), (.165, .05), (.125, .05)], xx, -.12, Z(y), sa.salt('#fbf5ee'), 14)
    p.lathe([(.13, 0), (.155, .02), (.155, .30), (.13, .32)], xx, -.12, Z(103), brass(), 18)
    p.box(xx - .105, xx + .105, -.285, -.262, Z(100, -.28), Z(90, -.28), gold2())
    p.ball(xx, -.30, Z(98, -.3), .026, brass(), 8)
    p.build()
    c = G('tube dice noink')
    r = random.Random(4)
    for _ in range(26):
        s = r.choice((.05, .07, .10))
        zz = r.uniform(Z(80), Z(-20))
        c.rbox(xx + r.uniform(-.13, .13), -.20, zz, s, s, s, r.uniform(-.07, .07), sa.salt())
    c.build()
    b = G('buffer')                                                    # slate with the tally of days without a train: the timetable of a station that never had one
    b.box(X(108), X(125), -.22, -.10, Z(169, -.2), Z(145, -.2), wood('#9a6238', .5, .2, .2))
    b.build()
    put(ul.ul_note(('TRAINS', 'TODAY', '0'), '#2c3a38', '#f0ece0', w=150, h=200, font=MARK), 116.5, 157, 15, 21.5, -.235, glow=.25, name='slate sharp')


@cached
def gold2():
    return paint('#e2b04a', .18, .02, .02, metal=.4)


def stairs(K):
    x, m = X(193), wall('#f4eef0', '#9a97d2', dark=0.)
    g = G('stairs')
    a, b = x - 1.25, x + 1.25
    n, up_, dp_ = 7, .30, .30
    tread = wall('#fffaf4', '#c9c4e6', dark=0.)
    for k in range(n):
        d0 = .16 + k * dp_
        g.box(a, b, d0, d0 + dp_ + .02, 0, up_ * (k + 1), m, top=tread)
        g.box(a, b, d0 - .035, d0 + .05, up_ * (k + 1) - .05, up_ * (k + 1) + .008, tread)
    g.box(a - .3, a, .05, 3.2, 0, 4.4, wall('#d9d5ec', '#8a87c6', dark=0.))
    g.box(b, b + .3, .05, 3.2, 0, 4.4, wall('#d9d5ec', '#8a87c6', dark=0.))
    sa.skin(g, a, b, 2.0, 5.5, 2.75, seed=14, mat=wall('#fff0e0', '#c6b0d4', dark=0.), split=.3, out=.08)
    for sd in (a + .10, b - .10):
        g.tube([(sd, .12, 1.10), (sd, 2.2, 3.06)], .032, gold2(), 8)
        for k in (0, 3, 6):
            g.rod((sd, .25 + k * .30, .30 * (k + 1)), (sd, .25 + k * .30, 1.18 + k * .29), .020, gold2(), 6)
    g.build()
    c = G('stairs crust noink')
    r = random.Random(13)
    for k in range(n):                                                 # a path swept clean, one broom wide
        for _ in range(13):
            s = r.choice((.05, .07, .10, .14))
            sd = r.choice((-1, 1))
            xx = x + sd * (1.18 - abs(r.gauss(0, .26)))
            c.rbox(xx, .20 + k * .30 + r.uniform(.05, .22), .30 * (k + 1) - s * .2, s, s, s, r.uniform(-.07, .07), sa.salt())
    c.build()
    o = geo.light('AREA', (x, .9, 4.7), 90, '#ffdcb4', 1.8, size_y=.8)
    o.visible_glossy = False
    geo.aim(o, (x, 2.1, 1.6))
    e = G('enamel plate')
    e.box(X(160), X(228), -.20, -.12, Z(123, -.2), Z(109, -.2), paint(GREEN, .2, .1, .1))
    e.build()
    put(sign_png('WAY OUT', 680, 130, over=5, seed=3), 194, 116, 67, 12.6, -.215, glow=.30, name='way out sharp')
    k = G('sign crust noink')
    sa.grow(K, [(X(160), X(228), -.24, -.08, Z(109, -.2))], 15, 1, 16, .35, g=k, loaf=3)
    k.build()
    # S1: the bucket. It is empty
    b, xx, d = G('bucket'), X(160), -.22
    red = paint('#c8402f', .35, .35, .3, under='#8c9098')
    b.lathe([(.145, 0), (.20, .36), (.212, .37), (.205, .385), (.19, .36), (.135, .03), (0, .03)], xx, d, 0, red, 20)
    b.tube([(xx + .20 * math.cos(t), d - .02, .37 - .17 * math.sin(t) * .8) for t in [i * .314 for i in range(11)]], .010, steel(), 6)
    b.build()
    put(ul.ul_stencil('SALT', '#f8f0e0', w=200, h=90, wear=.1), 160, 207.5, 10.5, 5.6, d - .21, name='bucket word sharp')


CASES = ('#a24a30', '#7a3a2a', '#c08a4a', '#3f7a64', '#3f5f94', '#9a2f44', '#d0a860', '#5a4a6a', '#7a8a4a', '#c8653a', '#2f7a8a', '#8a5a3a')


def case(g, x, d, z, w, h, dp=.30, c='#a24a30', kind=0, r=None):
    """a suitcase or a trunk standing with its front at d"""
    m, dk = paint(c, .42, .35, .35, under='#d8b890'), paint(shade(c, -.30), .4, .2, .3)
    g.box(x - w / 2, x + w / 2, d, d + dp, z, z + h, m)
    if kind == 0:                                                      # leather straps
        for q in (-.30, .30):
            g.box(x + q * w - .022, x + q * w + .022, d - .012, d + dp, z - .002, z + h + .006, dk)
            g.box(x + q * w - .026, x + q * w + .026, d - .020, d - .010, z + h * .60, z + h * .60 + .05, brass())
        g.tube([(x - .07, d + dp / 2, z + h), (x - .05, d + dp / 2, z + h + .05), (x + .05, d + dp / 2, z + h + .05), (x + .07, d + dp / 2, z + h)], .014, dk, 6)
    elif kind == 1:                                                    # a trunk: ribs, corners
        for q in (.02, .5, .98):
            g.box(x - w / 2 - .01, x + w / 2 + .01, d - .016, d + dp, z + h * q - .022, z + h * q + .022, wood('#a87a48', .4, .3, .2))
        for q in (-.5, .5):
            for zz in (0, h):
                g.box(x + q * w - .04, x + q * w + .04, d - .026, d + .02, z + zz - .04, z + zz + .04, brass())
        g.box(x - .05, x + .05, d - .030, d - .010, z + h * .44, z + h * .60, brass())
    elif kind == 2:                                                    # striped, two locks
        for k in range(3):
            q = -.32 + .32 * k
            g.box(x + q * w - .035, x + q * w + .035, d - .006, d, z + .012, z + h - .012, paint(shade(c, .24), .5, .2, .3))
        for q in (-.18, .18):
            g.box(x + q * w - .022, x + q * w + .022, d - .018, d, z + h - .09, z + h - .03, brass())
        g.box(x - w / 2 - .004, x + w / 2 + .004, d - .008, d + .004, z + h - .022, z + h - .014, dk)
    else:                                                              # wicker
        for k in range(1, 5):
            g.box(x - w / 2, x + w / 2, d - .008, d, z + h * k / 5 - .008, z + h * k / 5 + .008, dk)
        for k in range(1, 9):
            g.box(x - w / 2 + w * k / 9 - .005, x - w / 2 + w * k / 9 + .005, d - .010, d, z, z + h, dk)


def luggage(K):
    r, g = random.Random(17), G('luggage')
    y_ = lambda y, d: Z(y, d)
    tags = []

    def row(u0, u1, z, d, hs, dp=.34, skip=(), wmin=.5, wmax=.95):
        a, end, last = X(u0), X(u1), None
        while a < end - .28:
            w = min(end - a, r.uniform(wmin, wmax))
            if end - a - w < .3:
                w = end - a
            c = r.choice([q for q in CASES if q != last])
            last, h, m = c, r.uniform(*hs), a + w / 2
            if not any(s0 < U(m) < s1 for s0, s1 in skip):
                case(g, m, d + r.uniform(-.03, .03), z, w - .025, h, dp, c, r.choice((0, 0, 1, 2, 2, 3)), r)
                if len(tags) < 60:
                    tags.append((U(m) + r.uniform(-4, 4), SY(z + h * r.uniform(.36, .52), d), d - .05))
            a += w
    # behind the counter: five rows, a mountain with its top at x 344
    d0 = .75
    row(258, 416, .95, d0, (.46, .56), skip=((388, 420),))
    g.box(X(250), X(414), d0 + .12, d0 + 1.9, .9, 1.44, paint('#6a4a3c', .7, .1, .3))
    row(296, 390, 1.52, d0 + .16, (.40, .52), skip=((391, 420),))
    g.box(X(300), X(388), d0 + .30, d0 + 1.7, 1.4, 1.98, paint('#5a4438', .7, .1, .3))
    row(306, 384, 2.06, d0 + .36, (.40, .50))
    g.box(X(308), X(382), d0 + .5, d0 + 1.7, 1.9, 2.5, paint('#5a4438', .7, .1, .3))
    row(312, 380, 2.58, d0 + .54, (.36, .46), wmin=.6)
    g.box(X(316), X(374), d0 + .7, d0 + 1.7, 2.5, 2.98, paint('#5a4438', .7, .1, .3))
    row(318, 374, 3.04, d0 + .72, (.34, .40), wmin=.7, wmax=1.2)
    dt = d0 + .84
    zt = Z(101, dt)
    case(g, X(346), dt, zt - .42, 1.12, .42, .44, '#8a2f3c', 1, r)            # the topmost trunk
    g.box(X(334), X(358), dt + .1, dt + .6, 3.2, zt - .42, paint('#5a4438', .7, .1, .3))
    # hatboxes, pram, globe, skis: x 252 to 300
    def hatbox(x, d, z, R, h, c, c2):
        for k in range(16):
            a0, a1 = k * math.pi / 8, (k + 1) * math.pi / 8
            m = paint(c if k % 2 else c2, .6, .05, .1)
            g.poly([(x + R * math.cos(a0), d + R * math.sin(a0), z), (x + R * math.cos(a1), d + R * math.sin(a1), z), (x + R * math.cos(a1), d + R * math.sin(a1), z + h), (x + R * math.cos(a0), d + R * math.sin(a0), z + h)], m)
        g.lathe([(R + .015, h - .07), (R + .018, h + .012), (0, h + .02)], x, d, z, paint(c, .5, .05, .1), 24)
    hatbox(X(262), d0 + .75, 1.46, .28, .32, '#e88a9a', '#f6ead8')
    hatbox(X(266), d0 + .78, 1.80, .23, .27, '#4f8fb0', '#f0e4c0')
    hatbox(X(261), d0 + .75, 2.09, .19, .22, '#e0b04a', '#8a3a4a')
    px, pd, pz = X(284), d0 + .42, 1.50                                      # a pram, a real quilt in it
    tl = paint('#2f6a72', .3, .15, .2)
    g.slab([(px - .30, pz + .30), (px - .22, pz + .14), (px + .20, pz + .14), (px + .30, pz + .30), (px + .31, pz + .48), (px - .31, pz + .48)], pd, pd + .40, tl)
    g.sheet(lambda a, t: (px - .30 + .30 * math.cos(math.pi * (1. - a * .52)) * .95 + .02, pd - .01 + .42 * t, pz + .48 + .34 * math.sin(math.pi * (1 - a * .52))), 9, 2, tl)
    for k, c in enumerate(('#d8584a', '#e8c25a', '#5a9a8a', '#e8a0a8')):
        g.box(px - .04 + k * .085, px + .042 + k * .085, pd - .02, pd + .38, pz + .36 + .012 * (k % 2), pz + .53, cloth(c))
    for q in (-.19, .19):
        g.ring(px + q, 0, pz + .06, .105, .128, pd - .03, pd - .01, steel(), 18)
        for k in range(4):
            aa = k * math.pi / 4
            g.rod((px + q - .11 * math.cos(aa), pd - .02, pz + .06 - .11 * math.sin(aa)), (px + q + .11 * math.cos(aa), pd - .02, pz + .06 + .11 * math.sin(aa)), .005, steel(), 4)
    gx, gd, gz = X(283), d0 + .82, Z(118, d0 + .82)                            # a globe on a case
    case(g, gx, gd - .2, gz - .56, .52, .30, .4, '#c08a4a', 0, r)
    g.lathe([(.13, 0), (.05, .05), (.025, .08), (.025, .14)], gx, gd, gz - .26, brass(), 14)
    g.ball(gx, gd, gz + .06, .19, paint('#4a8fb8', .3, .02, .05), 18)
    for a, b, s in ((-.06, .10, .07), (.05, .06, .09), (.02, -.05, .06), (-.09, .0, .05)):
        g.ball(gx + a, gd - math.sqrt(max(0, .19 ** 2 - a * a - b * b)) + s * .72, gz + .06 + b, s * .8, paint('#c8b060', .5, 0, 0), 8)
    g.ring(gx, 0, gz + .06, .205, .225, gd - .01, gd + .01, brass(), 24, -1.2, 1.9)
    for q, c in ((0, '#c8402f'), (.10, '#c8402f')):                           # skis. Somebody is an optimist
        a = X(256) + q
        g.slab([(a, 1.0), (a + .07, 1.0), (a + .10, 4.20), (a + .06, 4.34), (a + .03, 4.20)], d0 + 1.12 + q * .3, d0 + 1.14 + q * .3, paint(c, .3, .15, .15, under='#e8d0a0'))
    # cello case
    cx, cd, cz = X(398), d0 + .10, .92
    cm = paint('#7a2030', .25, .2, .2, under='#c08a6a')
    prof = [(-.10, 1.98), (-.12, 1.66), (-.14, 1.40), (-.27, 1.22), (-.29, 1.02), (-.20, .84), (-.22, .70), (-.36, .50), (-.37, .24), (-.24, .04), (-.10, 0)]
    out = [(cx + a, cz + b) for a, b in prof] + [(cx - a, cz + b) for a, b in prof[::-1]]
    g.slab(out, cd, cd + .30, cm)
    g.slab([(cx + (a - cx) * .84, cz + .98 + (b - cz - .98) * .90) for a, b in out], cd - .030, cd, paint('#8e2a3a', .22, .2, .2, under='#c08a6a'))
    for zz in (.45, 1.12, 1.7):
        g.box(cx + .10 + (.2 if zz < 1 else .06 if zz < 1.5 else -.03), cx + .17 + (.2 if zz < 1 else .06 if zz < 1.5 else -.03), cd - .045, cd - .02, cz + zz, cz + zz + .07, brass())
    g.build()
    c = G('luggage crust noink')
    sa.grow(K, [(cx - .11, cx + .11, cd, cd + .28, cz + 1.97)], 18, 1, 14, .42, g=c, falloff=.6, loaf=4)      # as if it had snowed
    sa.grow(K, [(cx - .36, cx - .18, cd - .03, cd + .2, cz + .68), (cx + .16, cx + .34, cd - .03, cd + .2, cz + .60)], 19, 0, 9, .7, g=c, loaf=2)
    sa.grow(K, [(X(312), X(330), d0 + .75, d0 + 1.1, 3.4), (X(360), X(376), d0 + .7, d0 + 1.1, 3.4), (X(250), X(262), d0 + .3, d0 + .7, 1.5)], 21, 1, 12, .45, g=c, loaf=4)
    c.build()
    # S2: the cage, its door open, and the bird that has its back to it
    with grab() as o:
        b, bx, bd, bz = G('birdcage noink'), X(300), d0 + .78, Z(113, d0 + .78)
        for k in range(14):
            a = k * math.pi / 7
            if k in (10, 11):
                continue
            q = [(bx + .19 * math.cos(a), bd + .19 * math.sin(a), bz), (bx + .19 * math.cos(a), bd + .19 * math.sin(a), bz + .34)]
            q += [(bx + .19 * math.cos(t) * math.cos(a), bd + .19 * math.cos(t) * math.sin(a), bz + .34 + .17 * math.sin(t)) for t in (.4, .8, 1.2, 1.55)]
            b.tube(q, .0095, gold2(), 5)
        for zz in (0, .17, .34):
            b.tube([(bx + .19 * math.cos(t * .314), bd + .19 * math.sin(t * .314), bz + zz) for t in range(21)], .010, gold2(), 5)
        b.lathe([(0, 0), (.215, 0), (.215, .035), (0, .035)], bx, bd, bz - .03, gold2(), 20)
        b.rod((bx - .10, bd, bz + .20), (bx + .10, bd, bz + .20), .010, wood('#8a5a3a'), 5)
        for q in (.0, .06, .12):
            b.rod((bx - .06 - q, bd - .19 - q * .9, bz + .04), (bx - .06 - q, bd - .19 - q * .9, bz + .30), .008, gold2(), 5)
        b.tube([(bx + .035 * math.cos(t * .7), bd, bz + .55 + .035 * math.sin(t * .7)) for t in range(10)], .010, gold2(), 5)
        b.rod((bx, bd, bz + .58), (bx, bd, Z(74, bd)), .010, brass(), 5)
        b.build()
    K.sprite('cage', 'sway', 300, 75, o, amp=1.0, speed=.35)
    s, m = G('bird'), sa.salt('#fffaf4', glow=.12)
    bx, bz, bd = X(344), zt, dt + .2
    s.ball(bx, bd, bz + .13, .115, m, 14, .125, .10)
    s.ball(bx + .075, bd, bz + .27, .072, m, 12)
    s.slab([(bx - .08, bz + .13), (bx - .27, bz + .05), (bx - .25, bz + .00), (bx - .05, bz + .04)], bd - .03, bd + .03, m)
    s.slab([(bx + .135, bz + .285), (bx + .19, bz + .262), (bx + .135, bz + .25)], bd - .014, bd + .014, m)
    r2 = random.Random(3)
    for _ in range(9):
        q = r2.choice((.03, .045))
        s.rbox(bx + r2.uniform(-.1, .1), bd - .05, bz + r2.uniform(.18, .31), q, q, q, r2.uniform(-.07, .07), m)
    s.v[:] = [(bx + (a - bx) * 1.35, b, bz + (c - bz) * 1.35) for a, b, c in s.v]
    s.build()
    # the labels: thirty-one TO: THE SEA, one TO: ANYWHERE ELSE
    sea = [label_png('TO:|THE SEA'), label_png('TO: THE SEA', '#e8dcc8', '#24406a', 300, 100), label_png('TO|THE SEA', '#f0c86a', '#5a2418')]
    r.shuffle(tags)
    n = 0
    for (u, y, d) in tags:
        if n >= 31 or not 256 < u < 408 or 296 < u < 384 and 109 < y < 128:
            continue
        put(sea[n % 3], u, y, 11.5 if n % 3 != 1 else 13, 6.6 if n % 3 != 1 else 4.8, d, rot=r.uniform(-.16, .16), glow=.2, name='label sharp %d' % n)
        n += 1
    put(label_png('TO:|ANYWHERE ELSE', '#fff4dc', '#c8302a', 340, 170), 398, 140, 17, 9.6, cd - .06, rot=.07, glow=.3, name='label else sharp')
    put(label_png('OPTIMIST', '#fff4dc', '#24406a', 260, 100), 262, 114, 18, 7.6, d0 + .9, rot=-.08, glow=.3, name='label ski sharp')
    # the counter of salt, bell and card
    g, w = G('counter'), wall('#fbf5ee', dark=0.)
    a, b = X(240) + .02, X(420) - .02
    g.box(a, b, -.05, .55, 0, .86, w)
    n = 6
    for k in range(n):
        q0 = a + .12 + k * (b - a - .24) / n
        g.box(q0 + .06, q0 + (b - a - .24) / n - .06, -.085, -.05, .16, .74, w)
    g.box(a, b, -.16, .70, .86, .96, w)
    oak = wood('#9a6238', .45, .2, .3)
    g.box(X(258), X(402), -.20, .68, .955, 1.0, oak)
    g.build()
    if lit(K):
        geo.floor_card(cat_png(), X(306), .24, 3.2, .80, z=1.004, glow=.10, name='dust noink flat')
    c = G('counter crust noink')
    sa.grow(K, [(a, a + .7, -.12, .5, .96), (b - .7, b, -.12, .5, .96)], 23, 1, 26, .5, g=c, loaf=5)
    c.build()
    s = G('bell')
    bx = X(372)
    s.lathe([(.085, 0), (.085, .018), (.075, .022), (.066, .055), (.035, .085), (.010, .092), (.010, .112), (.018, .118), (0, .13)], bx, -.05, 1.0, gold2(), 18)
    s.v[:] = [(bx + (p_ - bx) * 1.6, q_ - .02, 1.0 + (z_ - 1.0) * 1.6) for p_, q_, z_ in s.v]
    s.build()
    put(label_png('PLEASE CLAIM|BEFORE 1940.', '#fff8e8', '#24304a', 360, 150), 346, 166.5, 25, 10.4, -.10, rot=-.02, glow=.25, name='claim sharp')
    # the sign
    e, sd = G('luggage sign'), .22
    e.box(X(289), X(387), sd, sd + .06, Z(125, sd), Z(110.5, sd), paint(GREEN, .2, .1, .1))
    for u in (300, 376):
        e.rod((X(u), sd + .03, Z(111, sd)), (X(u), sd + .03, Z(70, sd)), .012, brass(), 5)
    e.build()
    put(sign_png('LEFT LUGGAGE', 980, 140, size=.66), 338, 117.8, 97, 13.6, sd - .015, glow=.30, name='left luggage sharp')
    k = G('luggage sign crust noink')
    sa.grow(K, [(X(289), X(387), sd - .02, sd + .08, Z(110.5, sd))], 25, 1, 18, .30, g=k, loaf=3)
    k.build()
    _lamp('AREA', (X(336), -.1, 4.2), 60, '#ffe6cc', 3., (X(336), 1.3, 1.9))


def _lamp(kind, at, power, color, size, to=None):
    o = geo.light(kind, at, power, color, size, **(dict(size_y=.5) if kind == 'AREA' else {}))
    o.visible_glossy = False
    if to:
        geo.aim(o, to)
    return o


# ------------------------------------------------------------------------------------------------- the crossing: three benches
BD = .30                                                           # depth of the sitting figures


def bench(K, u0, u1, seed, lamp=True):
    m = wall('#fdf7f0', dark=0.)
    a, b, g = X(u0), X(u1), G('bench %d' % u0)
    g.box(a, b, BD + .03, BD + .56, .40, .485, m)
    g.box(a, b, BD + .50, BD + .58, .485, .98, m)
    g.box(a - .02, b + .02, BD + .46, BD + .62, .98, 1.05, m)
    n = max(2, round((b - a) / 1.1))
    for k in range(n + 1):
        q = a + (b - a) * k / n
        g.box(q - .07 if k else q, q + .07 if k < n else q, BD + .08, BD + .54, 0, .40, m)
    g.build()
    c = G('bench crust noink %d' % u0)
    sa.grow(K, [(a, b, BD + .46, BD + .62, 1.05)], seed, 2, 30, .34, g=c, loaf=8)
    sa.grow(K, [(a, b, BD + .06, BD + .5, 0)], seed + 1, 2, 30, .40, g=c, loaf=8)
    c.build()
    if lamp:                                                         # a small lamp at the end, real brass
        q, l = b + .02, G('bench lamp %d' % u0)
        d = BD + .30
        l.box(q - .05, q + .05, BD + .06, BD + .58, 0, .72, m)
        l.lathe([(.06, 0), (.05, .03), (.018, .05), (.018, .40)], q, d, .72, gold2(), 12)
        l.lathe([(.035, 0), (.075, .05), (.080, .11), (.055, .17), (0, .19)], q, d, 1.12, emit('#ffcf94', 3., 1.7), 14)
        l.lathe([(.05, 0), (.03, .04), (0, .07)], q, d, 1.30, gold2(), 12)
        l.build()
        geo.light('POINT', (q, d - .22, 1.22), 16, '#ffbe84', .10)
        K.glow(U(q), SY(1.2, d), 20, '#ffc890', .13)


def hat_of(K, who):
    h = sa.HATS.get(who)
    if K.state == 'hats' and h:
        return h[0][2:]
    return None


SEATS = dict(oldman=(566, .34, 0), hatlady=(587, .30, 0), girl=(607, .24, 0), mother=(630, .30, 1), he=(696, .30, 0), she=(722, .27, 1),
             reader=(750, .33, 0), sailor=(785, .26, 0), cook=(853, .33, 1), knitter=(870, .26, 1))


def sitters(K):
    P = {}
    for who, (u, d, fl) in SEATS.items():
        P[who] = sa.person(K, who, u, d, flip=bool(fl), hat=hat_of(K, who))
    g = G('real things')
    # the old man's chin rests on a real green umbrella
    a = P['oldman']
    hx, hz = a.at('hn')
    um = paint('#2f8a4a', .55, .05, .3)
    d = a.d - .05
    g.lathe([(.008, 0), (.014, .10), (.034, .16), (.052, .52), (.040, .60), (.016, .66), (.013, hz + .06)], hx, d, .0, um, 12)
    g.lathe([(.050, .44), (.053, .47)], hx, d, 0, cloth('#f0d060'), 12)
    g.tube([(hx, d, hz), (hx, d, hz + .10), (hx + .03, d, hz + .15), (hx + .08, d, hz + .15), (hx + .11, d, hz + .10)], .020, wood('#a8683a', .3, .2, .1), 8)
    mx, mz = a.at('mouth')
    c, r = G('mustache noink'), random.Random(2)
    for _ in range(26):                                                # made of the smallest cubes in the room
        s = r.uniform(.018, .030)
        t = r.uniform(-1, 1)
        c.rbox(mx + t * .085 - .01, a.d - .02, mz + .015 - abs(t) * .028 + r.uniform(-.012, .012), s, s, s, r.uniform(-.1, .1), sa.salt('#fffdf8', glow=.2))
    # fruit of salt on her hat, a pink striped hatbox on her knees
    a = P['hatlady']
    cx, cz = a.at('crown')
    if K.state != 'hats':
        for q, w, s in ((-.10, .10, .062), (-.02, .13, .075), (.07, .11, .058), (.02, .20, .055), (-.07, .18, .048)):
            c.rbox(cx + q, a.d - .02, cz + w - .06, s * 1.5, s, s * 1.5, .06, sa.salt(glow=.12))
    c.build()
    kx, kz = a.p((6.4, -15.8))
    pink, cream = paint('#f07a9a', .5, .02, .05), paint('#fbeede', .5, .02, .05)
    R = .205
    for k in range(18):
        a0, a1 = k * math.pi / 9, (k + 1) * math.pi / 9
        y = a.d - .10
        g.poly([(kx + R * math.cos(a0), y + R * .5 * math.sin(a0), kz), (kx + R * math.cos(a1), y + R * .5 * math.sin(a1), kz), (kx + R * math.cos(a1), y + R * .5 * math.sin(a1), kz + .27), (kx + R * math.cos(a0), y + R * .5 * math.sin(a0), kz + .27)], pink if k % 2 else cream)
    n = len(g.v)
    g.lathe([(R + .012, .20), (R + .016, .275), (0, .285)], 0, 0, kz, pink, 24)
    for q in range(n, len(g.v)):
        X_, Y_, Z_ = g.v[q]
        g.v[q] = (kx + X_, a.d - .10 + Y_ * .5, Z_)
    # the sleeping girl's real blue blanket
    a = P['girl']
    hp, kn = a.at('hip'), a.at('knee')
    bl = cloth('#3f6fd0', '#5f8fe6', .16)
    g.sheet(lambda s_, t: (hp[0] - .16 + (kn[0] - hp[0] + .30) * s_ + .02 * math.sin(t * 9), a.d - .04 - .10 * math.sin(math.pi * min(1, t * 1.4)) - .012 * math.sin(s_ * 19 + t * 3),
                           hp[1] + .22 - .10 * s_ - t * (.42 + .05 * math.sin(s_ * 14))), 22, 12, bl)
    # the sailor: a navy duffel bag, a postcard with the picture down
    a = P['sailor']
    nv, x, d = cloth('#2f4a86'), X(769), .10
    g.lathe([(.13, 0), (.165, .04), (.170, .30), (.160, .48), (.09, .56), (.05, .60), (.085, .66), (0, .655)], x, d, 0, nv, 16)
    g.lathe([(.060, .585), (.066, .605)], x, d, 0, flat('#f4ead2', .7), 14)
    g.box(x - .075, x + .075, d - .185, d - .165, .20, .30, flat('#f4ead2', .7))
    hx, hz = a.at('hn')
    g.build()
    put(postcard_png(), U(hx) + 2.5, SY(hz, a.d - .06) - 2.5, 9.5, 6.6, a.d - .06, rot=.22, glow=.35, name='postcard sharp')
    # S6: the reader and his two holes
    a = P['reader']
    hx, hz = a.at('head')
    put(paper_png(eyes=True), U(hx) + 1.5, SY(hz, a.d) + 1.5, 26, 23.5, a.d - .10, rot=.0, glow=.12, name='salt newspaper sharp solid')
    f, r = G('fingers noink'), random.Random(9)
    for sd in (-1, 1):
        for k in range(3):
            f.box(hx + .05 + sd * .455 - .035, hx + .05 + sd * .455 + .035, a.d - .14, a.d - .06, hz - .30 + k * .062, hz - .25 + k * .062, sa.salt(glow=.12))
    for _ in range(14):
        s = r.choice((.03, .045, .06))
        f.rbox(hx + r.uniform(-.42, .48), a.d - .10, hz + .335 + r.uniform(0, .02), s, s, s, r.uniform(-.07, .07), sa.salt(glow=.1))
    # S5: the hands of the couple have grown together
    a, b = P['he'].at('hn'), P['she'].at('hn')
    mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    for _ in range(26):
        s = r.choice((.035, .05, .07, .09))
        f.rbox(mx + r.gauss(0, .065), P['she'].d - .03, mz - .05 + r.gauss(0, .045), s, s, s, r.uniform(-.07, .07), sa.salt('#fffdf8', glow=.16))
    f.build()
    # the cook's basket with a real loaf
    a, g = P['cook'], G('basket')
    kx, kz = a.p((7., -16.4))
    wk, dk = wood('#c8944a', .6, .2, .1), wood('#9a6a30', .6, .2, .1)
    d = a.d - .14
    g.slab([(kx - .17, kz), (kx + .17, kz), (kx + .22, kz + .19), (kx - .22, kz + .19)], d, d + .15, wk)
    for k in range(4):
        g.box(kx - .175 - .012 * k, kx + .175 + .012 * k, d - .010, d, kz + .03 + k * .045, kz + .045 + k * .045, dk)
    g.tube([(kx + .20 * math.cos(t * .314), d + .06, kz + .18 + .20 * math.sin(t * .314)) for t in range(11)], .013, dk, 6)
    n = len(g.v)
    g.ball(0, d + .06, kz + .21, .085, paint('#c87a30', .6, .1, .1, under='#f0c880'), 14, .075)
    for q in range(n, len(g.v)):
        g.v[q] = (kx + g.v[q][0] * 2., g.v[q][1], g.v[q][2])
    for k in (-.08, 0, .08):
        g.rod((kx + k - .02, d - .022, kz + .235), (kx + k + .02, d - .012, kz + .275), .009, flat('#f4d8a0', .8), 5)
    # S7: red wool
    a, red = P['knitter'], cloth('#d02f3a')
    hx, hz = a.at('hn')
    d = a.d - .07
    g.sheet(lambda s_, t: (hx - .13 + .20 * s_, d - .02 * math.sin(s_ * 12), hz + .02 - t * .32 + .012 * math.sin(s_ * 9)), 10, 8, red)
    for k in range(5):
        g.rod((hx - .13, d - .03, hz - .02 - k * .06), (hx + .07, d - .03, hz - .02 - k * .06), .008, cloth('#a82230'), 4)
    for q in (-1, 1):
        g.rod((hx - .16 * q - .02, d - .04, hz + .13), (hx + .12 * q - .02, d - .04, hz - .01), .009, wood('#e0b878'), 5)
    bx, bd = X(860), -.14
    g.lathe([(0, .010), (.075, .010), (.13, .035), (.135, .042), (.075, .022), (0, .02)], bx, bd, 0, paint('#f6f0e4', .15, 0, 0), 18)
    g.lathe([(.120, .034), (.137, .044)], bx, bd, .001, paint('#3f6fb8', .2, 0, 0), 18)
    g.ball(bx, bd, .115, .092, red, 14)
    for k in range(5):
        aa = k * .6
        g.tube([(bx + .094 * math.cos(t * .5) * math.cos(aa), bd + .094 * math.cos(t * .5) * math.sin(aa) - .002, .115 + .094 * math.sin(t * .5)) for t in range(13)], .007, cloth('#a82230'), 4)
    g.tube([(bx + .07, bd, .06), (bx + .15, bd - .05, .012), (hx + .10, bd - .02, .012), (hx + .12, a.d - .16, .25), (hx + .02, d - .02, hz - .28)], .008, red, 5)
    g.build()


@art2d.cached
def postcard_png(w=190, h=130):
    p = ul.Pen(w, h, '#fbf0d6')
    p.line([(w * .52, 14), (w * .52, h - 14)], '#8a7a60', 3)
    for k in range(4):
        p.line([(12, 26 + k * 24), (84 - 9 * (k % 2), 24 + k * 24)], '#33508c', 4)
        if k > 1:
            p.line([(108, 26 + k * 24), (174, 26 + k * 24)], '#33508c', 4)
    p.rect(140, 12, 176, 54, '#c8402f', 0, '#8a2420', 3)
    return p.done()


def dog(K):
    """a dog of salt on a real leather leash; beside it a bowl with fresh water"""
    x, d, r = X(812), -.02, random.Random(6)
    g, m = G('salt dog'), sa.salt('#fdf7f0', glow=.08)
    g.slab([(x - .17, .02), (x + .10, .02), (x + .13, .22), (x + .10, .42), (x - .01, .50), (x - .12, .36), (x - .19, .16)], d, d + .20, m)      # he sits
    g.box(x + .035, x + .095, d - .05, d + .04, 0, .30, m)
    g.box(x + .105, x + .16, d + .10, d + .18, 0, .30, m)
    g.box(x - .14, x + .02, d - .05, d + .03, 0, .10, m)
    g.box(x - .33, x - .16, d + .06, d + .12, .02, .075, m)
    g.box(x - .35, x - .30, d + .05, d + .13, .05, .16, m)
    hz = .46
    g.slab([(x - .06, hz), (x + .15, hz - .01), (x + .17, hz + .17), (x + .12, hz + .24), (x - .05, hz + .23), (x - .09, hz + .12)], d - .05, d + .17, m)
    g.slab([(x + .14, hz + .01), (x + .28, hz + .025), (x + .29, hz + .10), (x + .15, hz + .14)], d - .01, d + .13, m)
    g.box(x + .265, x + .305, d - .02, d + .06, hz + .075, hz + .115, sa.salt('#8f8cc8'))
    g.slab([(x - .06, hz + .20), (x - .125, hz + .17), (x - .13, hz + .00), (x - .05, hz + .03), (x - .01, hz + .17)], d - .075, d - .045, sa.salt('#dcd8ee', glow=.05))
    g.box(x + .085, x + .125, d - .060, d - .048, hz + .125, hz + .137, flat('#5c5a94', .8))                       # asleep
    grow_ = lambda G_: G_.v.__setitem__(slice(None), [(x + (a - x) * 1.22, b, c * 1.22) for a, b, c in G_.v])
    grow_(g)
    g.build()
    c = G('dog dice noink')
    for _ in range(16):
        s = r.choice((.03, .045, .06))
        c.rbox(x + r.uniform(-.06, .11), d + .02, hz + .225, s, s, s, r.uniform(-.07, .07), m)
        c.rbox(x - r.uniform(.10, .16), d + .05, r.uniform(.18, .36), s, s, s, r.uniform(-.07, .07), m)
    grow_(c)
    c.build()
    l, lea = G('leash'), paint('#b0522a', .45, .15, .1)
    l.box(x - .075, x + .13, d - .062, d + .18, hz - .035, hz + .012, lea)
    l.ball(x + .06, d - .075, hz - .035, .022, brass(), 8)
    grow_(l)
    hx, hz2, hd = X(818), Z(152, RD - .2), RD - .2
    P0, P1 = (x - .02, d + .19, hz * 1.22), (hx, hd - .06, hz2)
    l.tube([(P0[0] + (P1[0] - P0[0]) * t, P0[1] + (P1[1] - P0[1]) * t, P0[2] + (P1[2] - P0[2]) * t - .18 * math.sin(math.pi * t)) for t in [i / 14 for i in range(15)]], .013, lea, 6)
    l.rod((hx, hd + .1, hz2), (hx, hd - .10, hz2 + .01), .014, brass(), 6)
    l.build()
    put(sign_png('DOGS', 220, 90, size=.70), 818, 143, 22, 9.4, RD - .19, glow=.3, name='dogs sharp')
    b = G('bowl')
    bx = X(830)
    b.lathe([(0, .0), (.10, 0), (.13, .015), (.118, .085), (.105, .085), (.10, .06)], bx, -.05, 0, paint('#3f8fc0', .2, .02, .05), 20)
    b.lathe([(0, 0), (.108, 0)], bx, -.05, .068, paint('#a8d8e8', .05, 0, 0), 18)
    b.build()
    if K.state == 'hats':                                                # the paper crown
        c = G('paper crown')
        go = paint('#f0c03a', .3, 0, 0)
        q0, q1, z0 = x - .07, x + .14, hz + .225
        pts = [(q0, z0), (q1, z0)] + [(q1 - (q1 - q0) * k / 6, z0 + (.19 if k % 2 == 0 else .10)) for k in range(7)]
        c.slab(pts, d - .07, d - .05, go)
        c.slab(pts, d + .12, d + .14, go)
        for k in range(3):
            c.ball(q0 + .03 + k * .075, d - .078, z0 + .055, .016, flat(('#d8342c', '#3f8fc0', '#3f9a5a')[k], .5), 6)
        grow_(c)
        c.build()


def late(K):
    """the free places: a folded newspaper keeps them, until somebody comes"""
    two, one = K.state == 'salt_tess', K.state in ('salt_nico', 'salt_tess')
    x, d = X(887), BD + .05
    g = G('kept places')
    if not two:
        for k, c in enumerate(('#f4ecd8', '#e6dcc4', '#f7f0de')):
            g.box(x - .21 + .012 * k, x + .21 - .01 * k, d + .02, d + .34, .487 + k * .022, .505 + k * .022, flat(c, .85))
        g.box(x - .17, x + .06, d + .008, d + .019, .492, .545, flat('#3a3444', .8))
    if one:
        a = sa.person(K, 'courier', 907, .30)
        zx, zz = a.p((1.8, -23.))
        g.box(zx - .028, zx + .028, a.d - .05, a.d - .035, zz - .10, zz + .04, cloth('#f2b32a'))            # the scrap of cloth at the zipper
        g.box(zx - .012, zx + .055, a.d - .052, a.d - .04, zz - .14, zz - .08, cloth('#f2b32a'))
        nx, nz = a.at('nose')
        s, m = G('nose noink'), sa.salt('#fffaf4', glow=.14)
        s.rbox(nx - .01, a.d - .02, nz - .065, .10, .10, .12, .05, m)                                      # not finished yet
        s.rbox(nx - .03, a.d - .03, nz + .035, .06, .06, .05, .05, m)
        bx, bz = a.p((-2.5, -14.))                                                                         # he got the bag right
        s.box(bx - .20, bx + .13, a.d - .11, a.d - .02, bz - .16, bz + .12, m)
        s.box(bx - .21, bx + .14, a.d - .125, a.d - .01, bz + .01, bz + .14, sa.salt('#ece6f0', glow=.08))
        s.box(bx - .06, bx + .0, a.d - .135, a.d - .12, bz - .03, bz + .03, m)
        s.build()
        st = a.p((-1., -27.))
        w = G('strap')
        w.poly([(st[0] + .10, a.d - .045, st[1] + .02), (st[0] + .15, a.d - .045, st[1]), (bx - .10, a.d - .045, bz + .13), (bx - .16, a.d - .045, bz + .13)], sa.salt('#d9d4ea'))
        w.build()
        c = G('chisel')                                                                                   # leans on the bench
        cx = X(926)
        c.rod((cx - .03, .16, .02), (cx - .055, .26, .30), .012, steel(), 6)
        c.rod((cx - .055, .26, .30), (cx - .075, .33, .47), .024, wood('#c8743a', .4, .2, .1), 8)
        c.build()
        k = G('nico crumbs noink')
        r = random.Random(3)
        for _ in range(12):
            q = r.choice((.025, .035, .05))
            k.rbox(X(918) + r.uniform(-.2, .2), .14 + r.uniform(-.08, .1), 0, q, q, q, r.uniform(-.3, .3), sa.salt())
        k.build()
    if two:
        a = sa.person(K, 'engineer', 888, .24)
        ex, ez = a.at('ear')
        s, red, m = G('headphones'), cloth('#d8342c'), sa.salt('#fffdf8', glow=.14)
        cx, cz = a.at('head')
        R = a.m['R'] / S
        s.tube([(cx + (R + .02) * math.sin(t) - .02, a.d - .045, cz + (R + .05) * math.cos(t)) for t in [-1.75 + i * .25 for i in range(9)]], .020, m, 6)
        s.box(ex - .06, ex + .06, a.d - .085, a.d - .03, ez - .085, ez + .085, m)
        hx, hz, hd = X(880), Z(152, RD - .2), RD - .16                                                       # a real red cord into a hole in the wall
        s.tube([(ex, a.d - .06, ez - .07), (ex - .06, a.d - .05, ez - .22), (ex - .20, a.d + .05, ez - .24), (ex - .27, .8, ez - .05), (hx + .03, hd - .1, hz - .12), (hx, hd + .1, hz)], .012, red, 6)
        s.ring(hx, 0, hz, .03, .055, hd - .02, hd + .02, flat('#6a67a6', .9), 10)
        q = a.p((8.5, -24.))
        s.box(q[0] - .05, q[0] + .05, a.d - .04, a.d + .10, q[1] - .05, q[1] + .05, m)                        # by one cube
        s.build()
    g.build()


# ------------------------------------------------------------------------------------------------- the kiosk
def kiosk(K):
    r, m, wd = random.Random(27), sa.salt('#fdf7f0'), paint('#2a6450', .4, .45, .3, under='#c8b48a')
    x0, x1, d = X(962), X(1128), .05
    g = G('kiosk')
    g.box(x0, x1, d, d + 1.0, 0, 1.0, wd)
    for k in range(7):
        a = x0 + .10 + k * (x1 - x0 - .2) / 7
        g.box(a + .05, a + (x1 - x0 - .2) / 7 - .05, d - .022, d, .20, .86, paint('#235442', .4, .4, .3, under='#c8b48a'))
    g.box(x0 - .10, x1 + .10, d - .20, d + .3, 1.0, 1.06, wood('#9a6238', .45, .3, .3))
    for a in (x0, X(998), X(1094), x1 - .12):
        g.box(a, a + .12, d - .02, d + .12, 1.0, 2.95, wd)
    g.box(x0, x1, d + .55, d + .6, 1.0, 3.0, flat('#8f8cc8', .9))
    zb = 2.80
    g.box(x0 - .12, x1 + .12, d - .14, d + .9, zb, zb + .50, wd)
    g.box(x0 - .17, x1 + .17, d - .19, d + .95, zb + .50, zb + .58, wd)
    g.prism([(d - .26, zb + .58), (d + 1.05, zb + .58), (d + .95, zb + .74), (d + .55, zb + .88), (d + .1, zb + .84), (d - .22, zb + .70)], x0 - .22, x1 + .22, paint('#2f7058', .4, .5, .3, under='#c8b48a'))
    for k in range(int((X(1128) - X(1098)) / .05)):                               # the shutter
        pass
    zz = 1.08
    while zz < zb - .02:
        g.box(X(1098), x1 - .12, d + .06, d + .10, zz, zz + .085, sa.salt('#ebe6f2'))
        zz += .095
    g.build()
    put(sign_png('NEWS', 620, 120, size=.80), 1045, SY(zb + .255, d - .15), 74, 12.4, d - .155, glow=.32, name='news sharp')
    # salt has had it from below and from the right
    c = G('kiosk crust noink')
    sa.grow(K, [(x0 - .2, x1 + .2, d + .1, d + .9, zb + .76)], 28, 4, 90, .95, g=c, mat=m, loaf=22)
    sa.grow(K, [(x0 - .15, x0 + .6, d - .18, d + .0, zb + .56), (X(1078), x1 + .15, d - .18, d + .0, zb + .56)], 29, 1, 24, .36, g=c, mat=m, loaf=5)
    sa.grow(K, [(x0 - .1, X(998), d - .36, d - .02, 0), (X(1088), x1 + .1, d - .36, d - .02, 0)], 30, 2, 30, .75, g=c, mat=m, loaf=8)
    for _ in range(330):                                                          # climbing the boards
        t = abs(r.gauss(0, .42))
        u_, h = x1 + .05 - t * (x1 - x0) * .55, r.uniform(.0, 2.8) * max(.1, 1 - t)
        s = r.choice((.06, .09, .13, .20, .28)) * max(.4, 1 - t * .6)
        if 1.05 < h < 2.80 and X(1000) < u_ < X(1093):
            continue
        if X(1108) < u_ < X(1132) and Z(166, d) < h + s and h < Z(146, d):
            continue
        q = d - .025 if not 1.05 < h else d + .05
        c.box(u_ - s / 2, u_ + s / 2, q - s * r.uniform(.2, .5), q + .06, h, h + s, m)
    c.build()
    # forty newspapers: the front page of the first can be read as relief, the others hang below it
    put(paper_png('SATURDAY', w=560, h=150, front=True), 1046, 149.5, 80, 17.5, d + .10, glow=.12, name='saturday front sharp solid')
    k = 0
    for j in range(3):
        for i in range(13):
            u, y = 1004 + i * 7.0, 163.5 + j * 7.0
            put(paper_png(seed=i % 3), u, y, 11.5, 12.5, d + .34 - .075 * j - .006 * (i % 2), rot=r.uniform(-.03, .03), glow=.16, name='saturday sharp solid %d' % k, tint=('#ffffff', '#ece6f4', '#dcd5ee')[(i + j) % 3])
            k += 1
    w = G('rack')
    for j in range(3):
        zz = Z(170 + j * 7.0, d + .30 - .075 * j)
        w.box(X(999), X(1094), d + .28 - .075 * j, d + .30 - .075 * j, zz, zz + .035, wood('#9a6238', .45, .3, .3))
    w.build()
    s = G('coin dish')                                                            # one copper cent; in `lit` there are two
    sx, sd, sz = X(977), d - .06, 1.06
    s.lathe([(0, .02), (.10, .02), (.15, .055), (.158, .05), (.10, .0), (0, 0)], sx, sd, sz, gold2(), 20)
    for q in ((0., 0.),) + (((.065, .03),) if lit(K) else ()):
        s.lathe([(0, .012), (.044, .012), (.044, 0)], sx + q[0], sd - .03 + q[1], sz + .028, paint('#d8743a', .2, 0, 0, metal=.3), 14)
    s.v[:] = [(sx + (p_ - sx) * 1.35, q_, sz + (z_ - sz) * 1.35) for p_, q_, z_ in s.v]
    s.build()
    j = G('sweets')                                                                # real ones: nobody has eaten a single sweet in forty-nine years
    for zz, cs in ((1.42, ('#e8486a', '#f2b32a', '#5ab06a')), (1.98, ('#f07a3a', '#6a9ad8', '#c84a9a'))):
        j.box(X(965), X(991), d + .20, d + .46, zz - .04, zz, wood('#9a6238', .45, .3, .3))
        for k_, c_ in enumerate(cs):
            jx = X(970.5 + k_ * 7.8)
            j.lathe([(0, 0), (.095, 0), (.10, .03), (.10, .20), (.07, .245)], jx, d + .30, zz, paint(c_, .25, 0, 0), 14)
            j.lathe([(.075, .245), (.080, .30), (0, .31)], jx, d + .30, zz, gold2(), 14)
    j.build()
    put(label_png('EXACT|CHANGE', '#fff8e8', '#24304a', 200, 130), 977, 169.5, 17, 9.4, d + .02, rot=.03, glow=.25, name='change sharp')
    put(minutes_png(), 1112, 156, 22, 14.5, d + .035, rot=-.03, glow=.24, name='five minutes sharp')
    # the weighing machine
    g, x = G('scales'), X(1147)
    red = paint('#c8402f', .3, .35, .3, under='#d8c8a8')
    g.box(x - .28, x + .28, -.12, .42, 0, .14, red)
    g.box(x - .17, x + .17, .06, .36, .14, 1.55, red)
    g.lathe([(.33, 0), (.33, .16), (.30, .18)], x, .30, 1.83, red, 28, 'y')
    g.lathe([(0, 0), (.27, 0)], x, .115, 1.83, flat('#f8f0dc', .5), 28, 'y')
    g.ring(x, 0, 1.83, .275, .325, .085, .115, brass(), 28)
    for k_ in range(12):
        a = k_ * math.pi / 6
        g.rod((x + .19 * math.cos(a), .108, 1.83 + .19 * math.sin(a)), (x + .245 * math.cos(a), .108, 1.83 + .245 * math.sin(a)), .008, flat('#2a2030'), 4)
    g.rod((x, .10, 1.83), (x + .02, .10, 2.05), .011, flat('#c8302a'), 5)
    g.box(x - .10, x + .10, .035, .06, .98, 1.22, brass())
    g.build()
    put(label_png('WAIT.', '#fff8e8', '#24304a', 220, 130), 1147, SY(1.10, .02), 13, 8., .02, glow=.35, name='wait sharp')
    c = G('scales crust noink')
    for _ in range(120):
        h = abs(r.gauss(0, .75))
        s = r.choice((.05, .08, .12, .18)) * (1 if h < 1.3 else .6)
        sd_ = r.choice((-1, 1))
        if h > 2.3 or (.90 < h < 1.32 and True):
            continue
        c.rbox(x + sd_ * r.uniform(.10, .19 if .14 < h < 1.5 else .33), .05 if h > .14 else -.08, h, s, s, s, r.uniform(-.07, .07), m)
    sa.grow(K, [(x - .24, x + .24, .12, .30, 2.13)], 33, 1, 12, .40, g=c, mat=m, loaf=3)
    c.build()
    _lamp('AREA', (X(1050), -.6, 3.6), 46, '#ffe6cc', 4., (X(1050), .3, 1.5))


# ------------------------------------------------------------------------------------------------- the way in
def gate(K):
    r, m = random.Random(35), wall('#fbf5ee', dark=0.)
    g = G('lintel')
    g.box(X(1226) - .02, X(1274) + .02, -.16, .25, Z(138, -.16), Z(108, -.16), m)
    g.build()
    put(ul.ul_mosaic('SALT STREET', 118, 30, seed=2), 1250, 127, 50, 17.5, -.18, glow=.26, name='mosaic sharp')
    c = G('mosaic crust noink')
    for _ in range(150):                                                       # S A L T can be read, STREET is guessed
        t = 1 - abs(r.gauss(0, .33))
        u, s = 1249 + 27 * t, r.choice((.05, .08, .11, .16)) * (.5 + .5 * max(0, t))
        y = r.uniform(117, 138)
        if u < 1250 + (0 if y < 134 else -10) or u > 1277:
            continue
        if r.random() < .30 and u < 1264:
            continue
        zz = Z(y, -.2)
        c.box(X(u) - s / 2, X(u) + s / 2, -.19 - s * .5, -.17, zz - s / 2, zz + s / 2, sa.salt())
    sa.grow(K, [(X(1226), X(1274), -.24, .0, Z(108, -.16))], 36, 2, 24, .45, g=c, loaf=6)
    c.build()
    b, ox = G('turnstiles'), wood('#7a4a30', .4, .2, .2)
    for i, u in enumerate((1230, 1262)):                                        # brass, grown over
        x = X(u) + (.0 if i else .02)
        b.box(x - .12, x + .12, -.10, .70, 0, .90, gold3())
        b.box(x - .085, x + .085, -.115, -.10, .12, .70, paint('#c08a34', .3, .1, .2))
        b.box(x - .15, x + .15, -.14, .74, .90, .97, ox)
        b.lathe([(.075, 0), (.075, .10), (.05, .14), (0, .15)], x, .28, .97, gold2(), 14)
        for k in range(3):
            a = -.35 + k * 2.09
            shiny = i == 1 and k == 0
            b.rod((x + .05 * math.cos(a), .28 + .05 * math.sin(a), 1.02), (x + .50 * math.cos(a), .28 + .50 * math.sin(a), .93), .024, tinted('#ffd985', 1.05) if shiny else gold3(), 8)      # S9
            b.ball(x + .50 * math.cos(a), .28 + .50 * math.sin(a), .93, .042, tinted('#ffe6a8', 1.15) if shiny else gold3(), 10)
    b.build()
    c = G('turnstile crust noink')
    for x in (X(1230) + .02, X(1262)):
        sa.grow(K, [(x - .15, x + .15, -.10, .7, .97)], int(x * 10), 1, 14, .42, g=c, loaf=4)
        sa.grow(K, [(x - .26, x + .22, -.24, -.05, 0)], int(x * 11), 0, 12, .45, g=c, loaf=3)
        for _ in range(12):
            s, h = r.choice((.05, .07, .09)), abs(r.gauss(0, .30))
            if h < .86:
                c.rbox(x + r.uniform(-.12, .12), -.10 - r.uniform(0, .03), h, s, s, s, r.uniform(-.07, .07), sa.salt())
    c.build()


@cached
def gold3():
    return paint('#d8a446', .25, .08, .15, metal=.25, under='#e8c070')


def door(K):
    """the iron door he comes through; on its hinges crystals as thick as bread, on its wheel none"""
    x, r, g = X(1390), random.Random(41), G('iron door')
    ir, dk = paint('#7d5244', .5, .45, .45, under='#c08a5a'), paint('#54404a', .5, .4, .5, under='#a06048')
    w, H = 1.16, Z(103, -.06)
    g.box(x - w - .24, x + w + .24, -.12, .25, 0, H + .26, dk)
    g.box(x - w, x + w, -.17, -.12, .03, H, ir)
    for q in (-.62, .62):
        g.box(x + q * w - .05, x + q * w + .05, -.20, -.17, .10, H - .08, dk)
    for q in (.62, H - .55):
        g.box(x - w + .02, x + w - .02, -.195, -.17, q, q + .12, dk)
    pts = [(x + a * (w + .10), -.13, .15 + k * .27) for a in (-1, 1) for k in range(int(H / .27))] + [(x - w + .1 + k * .272, -.13, H + .11) for k in range(9)]
    ul.rivets(g, pts, .032, ir)
    zz = Z(160, -.3)
    g.ring(x, 0, zz, .235, .29, -.36, -.31, gold2(), 30)                             # the wheel
    for k in range(5):
        a = k * math.pi * 2 / 5 + .3
        g.rod((x, -.335, zz), (x + .26 * math.cos(a), -.335, zz + .26 * math.sin(a)), .020, gold2(), 7)
        g.ball(x + .29 * math.cos(a), -.335, zz + .29 * math.sin(a), .040, gold2(), 8)
    g.lathe([(.07, 0), (.07, .19), (.05, .21)], x, -.36, zz, gold2(), 14, 'y')
    for y in (128, 184):
        g.box(x + w - .10, x + w + .26, -.24, -.12, Z(y, -.2) - .08, Z(y, -.2) + .08, dk)
    g.build()
    c = G('hinge crystals noink')
    for y in (128, 184):                                                               # as thick as bread
        zz = Z(y, -.3)
        for k in range(16):
            s = r.choice((.12, .20, .28, .34)) * (1 if k > 2 else 1.1)
            c.rbox(x + w + .10 + r.gauss(0, .14), -.26, zz - s / 2 + r.gauss(0, .10), s, s * .8, s, r.uniform(-.07, .07), sa.salt())
    sa.grow(K, [(x - w - .2, x + w + .2, -.20, .05, H + .21)], 42, 3, 34, .6, g=c, loaf=12)
    for _ in range(60):
        s, a = r.choice((.05, .08, .13)), r.choice((-1, 1))
        h = abs(r.gauss(0, 1.))
        c.rbox(x + a * (w + .14), -.13 - r.uniform(0, .04), h, s, s * .9, s, r.uniform(-.07, .07), sa.salt())
    c.build()
    put(sign_png(('DO NOT LEAN', 'ON THE WALL.', 'IT IS NOT', 'FINISHED.'), 300, 330, size=.90, over=5, seed=9), 1335, 131, 25, 28, -.27, glow=.28, name='do not lean sharp')


def lamps(K):
    """the six wall lamps: brass arms, milk glass; they burn once the street is open"""
    on = lit(K)
    for u in (330, 497, 620, 860, 1065, 1297):
        d = {330: -.12, 620: RD - .3, 860: RD - .3, 1065: -.12}.get(u, -.40)
        y = 92 if u != 330 else 62 + 30
        if u in (330, 1065):                                                         # over an arch they hang from it
            d = -.02
        x, z = X(u), Z(y, d - .3)
        g = G('wall lamp %d' % u)
        if u in (330, 1065):
            g.rod((x, d - .3, z + .15), (x, d - .3, z + 1.5), .018, gold2(), 6)
        else:
            g.tube([(x, d + .02, z + .24), (x, d - .14, z + .32), (x, d - .28, z + .26), (x, d - .3, z + .14)], .022, gold2(), 7)
            g.lathe([(.085, 0), (.085, .03), (.03, .05)], x, d + .02, z + .24, gold2(), 14, 'y')
        g.lathe([(.05, .15), (.10, .10), (.11, .06)], x, d - .3, z, gold2(), 14)
        g.lathe([(.07, .09), (.155, .02), (.175, -.08), (.13, -.19), (0, -.23)], x, d - .3, z, emit('#ffd49a', 5., 1.75) if on else paint('#ded8ee', .2, 0, 0), 18)
        g.build()
        if on:
            geo.light('POINT', (x, d - .75, z - .12), 62, '#ffd49a', .16)
            K.glow(u, y, 40, '#ffc890', .16)


def front(K):
    """a railroad that has been snowed in: two rails come up out of heaps of cubes and go under again"""
    r = random.Random(51)
    d = D(384)
    white, rail = sa.salt('#f6f0ea'), metal('#8a6a78', .4, .5, .3)

    def heap(u, w, h, seed, extra=None, name='heap', humps=(0.,)):
        with grab() as o:
            g, q = G('fg heap noink %d' % u), random.Random(seed)
            x = X(u)
            top = lambda t: max(h * max(0., 1 - abs(t - c) / (w * .62)) ** .8 * (1. - .15 * abs(c)) for c in humps)
            for k in range(int(150 * w)):                              # cubes on cubes, the large ones below
                c = q.choice(humps)
                t = c + q.gauss(0, .30) * w
                hh = top(t)
                if hh < .05:
                    continue
                z = q.random() ** .7 * hh
                s = q.choice((.12, .18, .26, .36)) * (1.15 - .55 * z / h)
                g.rbox(x + t, d + q.uniform(-.30, .30), z - s * .6, s, s, s, q.uniform(-.07, .07), white)
            for c in humps:
                for t, s in ((-.34, .5), (.05, .62), (.38, .46)):
                    g.rbox(x + c + t * w, d + .1, -.5, s * w * .62, .5, .5 + top(c + t * w) * .62, q.uniform(-.07, .07), white)
            g.build()
            if extra:
                extra(x, h)
        K.front(f'{name}{u}', [(u, 384)], o, parallax=1.16, dark=.90, soft=.2)

    def rails(x, h):                                                   # they come up out of one heap and go under in the next
        g = G('fg rail %d' % int(x))
        for z, dd in ((.30, .22), (.16, -.38)):
            g.box(x - 1.45, x + 1.45, d + dd - .035, d + dd + .035, z - .02, z + .03, rail)
            g.box(x - 1.45, x + 1.45, d + dd - .012, d + dd + .012, z - .12, z - .02, rail)
        for k in range(5):
            g.box(x - 1.1 + k * .55 - .10, x - 1.1 + k * .55 + .10, d - .55, d + .40, .02, .13, wood('#7a5a4a', .6, .4, .5))
        g.build()

    def switch(x, h):
        g = G('fg switch')
        g.rod((x, d, 0), (x, d, h + .55), .045, paint('#3a3a4c', .5, .3, .2), 8)
        g.box(x - .17, x + .17, d - .17, d + .17, h + .42, h + .80, paint('#3a3a4c', .5, .3, .2))
        g.lathe([(.10, 0), (.10, .04)], x, d - .22, h + .61, emit('#58e0a0', 2., 1.3), 16, 'y')
        g.build()
        c = G('fg cap noink')
        for _ in range(16):
            s = r.choice((.10, .15, .2))
            c.rbox(x + r.uniform(-.15, .15), d + r.uniform(-.1, .1), h + .78, s, s, s, r.uniform(-.07, .07), white)
        c.build()

    def handle(x, h):
        g = G('fg umbrella')
        g.rod((x, d - .1, h - .2), (x + .06, d - .1, h + .42), .030, paint('#c8302a', .4, .1, .1), 8)
        g.tube([(x + .06, d - .1, h + .42), (x + .08, d - .1, h + .60), (x + .16, d - .1, h + .67), (x + .25, d - .1, h + .62), (x + .27, d - .1, h + .52)], .038, wood('#c8843a', .3, .2, .1), 9)
        g.build()
    two = (-1.35, 1.40)
    heap(92, .95, .50, 1, rails, humps=two)
    heap(300, 1.0, .50, 2, switch)
    heap(560, .90, .44, 3, rails, humps=two)
    heap(905, .95, .48, 4, rails, humps=two)
    heap(1120, .95, .54, 5, handle)
    heap(1370, .95, .52, 6, rails, humps=two)


def small_life(K):
    K.add_ambient('dust_motes', 1050, 110, w=180, h=80, rate=.6)
    K.add_ambient('steam', 446, 212, w=3, h=2, rate=.8)                                 # S10: the cup
    r = random.Random(77)
    for i, (u, y) in enumerate(((96, 60), (250, 52), (408, 58), (452, 40), (566, 70), (650, 24), (826, 30), (912, 74), (990, 66), (1160, 48), (1204, 72), (1330, 50))):
        with grab() as o:                                                              # a grain that catches the light, now and then
            g, d = G('sparkle noink %d' % i), -.8
            x, z = X(u), Z(y, d)
            for a, b in ((.085, .010), (.010, .085), (.030, .030)):
                g.poly([(x - a, d, z), (x, d, z - b), (x + a, d, z), (x, d, z + b)], tinted('#fffaf0', 1.6))
                d -= .004
            g.build()
        K.flicker('sparkle%d' % i, (u - 5, u + 5, y - 5, y + 5), o, 'blink', period=5.5 + r.uniform(0, 5), duty=.03, phase=r.random())


def build(K):
    shell(K)
    for i, f in enumerate((floor_light, rose, pillars, crust, tunnel, stairs, luggage)):
        with own(K, 100 + i):
            f(K)
    bench(K, 556, 636, 81)
    bench(K, 684, 796, 83)
    bench(K, 844, 924, 85)
    for i, f in enumerate((sitters, dog, late, kiosk, gate, door, lamps, front, small_life)):
        with own(K, 200 + i):
            f(K)


MOODS = dict(lit=dict(requires='sx_salt_open', light=light_lit, LOOK=dict(LOOK, exposure=1.42, light_tint='#fff0d4'), STATES=dict(
    dict(hats=dict(region=(550, 877, 130, 222), requires='sx_day')), **LATE)))
