"""The stalls of the Midway in two conditions: SHUT under ironed white dust sheets (dusk), OPEN with every bulb on (night).

    from kit import fair as fa
    fa.porch(K, -10, 58, open=o); fa.waffles(K, 60, 190, open=o); fa.bottles(K, 200, 430, open=o)
    fa.striker(K, 560, open=o); fa.service_pole(K, 650, open=o); fa.taffy(K, 690, 850, door=760, open=o)
    fa.beach_hut(K, 1000, open=o); fa.lemon(K, 1034, 1108, open=o); fa.ducks(K, 1130, 1340, open=o)
    fa.dodgems(K, 1470, 1740, open=o); fa.gate_inside(K, 1790, 1900, open=o)        # o = K.mood == 'open'

x and y are screen units, sizes are metres, d = metres behind the wall line. Same call, same place, two conditions. Every stall brings its lamps
(power scales them, 0 = none), flickers (three per chasing row of bulbs; chase=False = they just burn) and animations.
Pieces: sheet_over (a dust sheet over anything), canopy, counter, sign, hand_sign, bulb_row, prizes, keeper, queue, balloons, bunting, popcorn;
for the shut street broom, deck_chair, whitewash, tops_line. Birdie paints with one big square hand (BIRDIE), old fairground lettering is OLD.
"""
import math
import random

import bpy

from kit import art2d
from kit.arch import *
from kit.props_a4 import _walrus, horse
from scn import geo
from scn.all import *
from scn.shade import Sh, cached

del sheet_windows, sheet_doors, sheet_roofs            # those belong to kit.arch

BIRDIE, OLD, POSTER, NARROW = 'Bungee-Regular.ttf', 'Rye-Regular.ttf', 'AlfaSlabOne-Regular.ttf', 'BebasNeue-Regular.ttf'
RED, CREAM, GOLD, NAVY, MINT, ROSE, SUN, SKY, PLUM = '#c8302e', '#f6ead0', '#e0a63c', '#23365e', '#58b09a', '#e88a9c', '#f2b838', '#5a92c0', '#5c2a4e'
BULB = '#ffcf86'
TAU = 2 * math.pi


# ---------------------------------------------------------------------------------------------- materials and small helpers
@cached
def lum(c='#f6ead0', k=.18, rough=.5):
    """fairground paint that keeps its colour at night: k = its own light (.1 cloth, .2 boards, .5 letters)"""
    s = Sh('lum')
    col = s.mix(.22, lin(c), s.times(lin(c), s.mix(s.noise(s.uv(), 4., 4), (.55,) * 3, (1.35,) * 3)))
    e, n = s.edge(.012)
    col = s.mix(s.mul(e, .25), col, lin('#fff0d0'))
    return s.pbr(col, rough, normal=n, emit=col, estr=k, spec=.3)


@cached
def gilt(k=.16):
    """gold leaf for scrolls and frames"""
    s = Sh('gilt')
    col = s.mix(s.noise(s.uv(), 9., 4), lin('#b87a24'), lin('#ffd470'))
    return s.pbr(col, .32, .55, emit=col, estr=k)


@cached
def linen(c='#f1ebf2', w=.92, h=.74, glow=.05):
    """white dust sheet, ironed: the creases of its folding every w by h metres, thread and a faint shine"""
    s = Sh('linen')
    p = s.xyz(s.pos())
    line = lambda a, q, off: s.sub(1., s.smooth(s.absv(s.sub(s.fract(s.add(s.ma('DIVIDE', a, q), off)), .5)), 0., .026))
    cr = s.mx(line(p[0], w, .31), line(p[2], h, .12))
    side = s.add(s.mul(s.gt(s.fract(s.add(s.ma('DIVIDE', p[0], w * 2), .155)), .5), .6), s.mul(s.gt(s.fract(s.add(s.ma('DIVIDE', p[2], h * 2), .06)), .5), .4))
    v = s.vec(p[0], p[2], p[1])
    col = s.mix(s.mul(side, .13), lin(c), lin(hexmix(c, '#b8a8c8', .5)))
    col = s.mix(s.mul(cr, .30), col, lin('#a898b4'))
    col = s.mix(s.mul(s.smooth(s.noise(v, 1.3, 4), .52, .78), .16), col, lin('#d8c4a8'))
    n = s.bump(s.add(s.mul(cr, 1.), s.mul(s.noise(v, 60., 2), .06)), .45, .012)
    return s.pbr(col, .88, normal=n, emit=col, estr=glow, spec=.15)


def _seed(u, n=0):
    return random.Random(int(u * 7) + n * 131 + 5)


def _along(p, step, closed=False):
    out, n = [], 0.
    p = [Vector(q) for q in p]
    for a, b in zip(p, p[1:] + (p[:1] if closed else [])):
        s = (b - a).length
        while n < s - 1e-6:
            out.append(tuple(a.lerp(b, n / s)))
            n += step
        n -= s
    return out


def _scroll(g, x, y, z, s=.3, f=1, r=.018, m=None, turns=1.35):
    """gold volute: starts in the middle of its curl and runs out sideways; f = 1 right, -1 left; negative s hangs"""
    pts = []
    for i in range(20):
        t = i / 19
        a, q = turns * TAU * (1 - t) + .4, s * (.10 + .42 * t)
        pts.append((x + f * q * math.cos(a), y, z + q * math.sin(a)))
    ex, _, ez = pts[-1]
    pts += [(ex + f * s * .30, y, ez + s * .02), (ex + f * s * .75, y, ez - s * .22), (ex + f * s * 1.05, y, ez - s * .10)]
    k = abs(r)
    g.tube(pts, [k * (.55 + .8 * min(1, i / 14)) if i < 20 else k * (1.2 - .35 * (i - 19)) for i in range(len(pts))], m or gilt(), 6)


def _decal(path, surf, x, z, w, h, off=.012, nu=14, nv=6, rot=0., name='tag sharp flat', glow=0.):
    """picture that lies on the curved surface y = surf(x, z)"""
    v, f, uv = [], [], []
    c, s_ = math.cos(rot), math.sin(rot)
    for j in range(nv + 1):
        for i in range(nu + 1):
            a, b = (i / nu - .5) * w, (j / nv - .5) * h
            p, q = x + a * c - b * s_, z + a * s_ + b * c
            v.append((p, surf(p, q) - off, q))
            uv.append((i / nu, j / nv))
    for j in range(nv):
        for i in range(nu):
            q = j * (nu + 1) + i
            f.append((q, q + 1, q + nu + 2, q + nu + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    ul = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        p.use_smooth = True
        for li, vi in zip(p.loop_indices, p.vertices):
            ul.data[li].uv = uv[vi]
    me.materials.append(picture(path, .9, glow))
    return link(bpy.data.objects.new(name, me))


@art2d.cached
def hand(rows, w=420, h=140, bg=None, ink='#fffaf0', ink2=None, seed=0, drop=None, border=None, font=BIRDIE, pad=.07, swash=False, old=None):
    """Birdie's painting: rows = ((words, weight), ...) in big square letters, each a little crooked. border: stitch, line, or None.
    old = (words, colour): what stood there before shines through under the first row; swash = brush line under the last row"""
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.new('RGBA', (w, h), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r = random.Random(seed * 17 + w + h)
    if border == 'stitch':
        for a in range(8, w - 8, 14):
            for y in (6, h - 9):
                d.line((a, y, a + 8, y + r.uniform(-1, 1)), fill='#8a7a9a', width=3)
        for a in range(8, h - 8, 14):
            for x in (6, w - 9):
                d.line((x, a, x, a + 8), fill='#8a7a9a', width=3)
    elif border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=5)
    px, py = w * pad, h * (pad + .02)
    tot, y = sum(q[1] for q in rows), py
    H = h - 2 * py
    for i, (t, k) in enumerate(rows):
        rh = H * k / tot
        f = art2d.fit(d, t, font, w - 2 * px, max(8, int(rh * 1.12)))
        c = (ink2 or ink) if i % 2 else ink
        b = d.textbbox((0, 0), 'H', font=f)
        gap = f.size * .03
        tw = sum(d.textlength(q, font=f) + gap for q in t) - gap
        x, base = (w - tw) / 2, y + rh / 2 - (b[1] + b[3]) / 2
        if old and i == 0:
            fo = art2d.fit(d, old[0], font, w * .9, int(h * 1.12))
            d.text((w * .74, y + rh * .44), old[0], font=fo, fill=old[1], anchor='mm')
        for q in t:
            cw = d.textlength(q, font=f)
            if q != ' ':
                n = int(f.size * 1.9)
                L = Image.new('RGBA', (n, n), (0, 0, 0, 0))
                ImageDraw.Draw(L).text((n / 2 - cw / 2, n / 2 - (b[1] + b[3]) / 2), q, font=f, fill=c)
                L = L.rotate(r.uniform(-3.2, 3.2), Image.BICUBIC)
                at = (int(x + cw / 2 - n / 2 + .5), int(base + (b[1] + b[3]) / 2 - n / 2 + r.uniform(-.022, .022) * f.size + .5))
                if drop:
                    S_ = Image.new('RGBA', (n, n), drop)
                    S_.putalpha(L.getchannel('A'))
                    o = max(2, int(f.size * .06))
                    im.alpha_composite(S_, (max(0, at[0] + o), max(0, at[1] + o))) if at[0] + o < w and at[1] + o < h else None
                tmp = Image.new('RGBA', im.size, (0, 0, 0, 0))
                tmp.paste(L, at)
                im.alpha_composite(tmp)
            x += cw + gap
        y += rh
    if swash:
        d.line([(w * .2 + i * w * .06, h - py * .55 + 3 * math.sin(i)) for i in range(11)], fill=ink2 or ink, width=5, joint='curve')
    return im


def hand_sign(K, rows, u, y, w=1.6, h=.6, d=-.02, bg='#7a2a34', ink='#fff4dc', ink2=None, rot=0., glow=.35, board=True, border=None, drop='#2a1420', old=None, seed=0, frame=None, pad=.07):
    """board painted by Birdie: rows = ('WORDS', ...) or (('WORDS', weight), ...); u, y = its middle, w and h in metres; bg None = letters alone; ink2 = colour of every second row; old = (words, colour) that shine through from before"""
    ink2 = ink2 or (RED if int(ink[1:3], 16) < 110 else '#ffcf5a')
    q = tuple((a, 1.) if isinstance(a, str) else tuple(a) for a in rows)
    x, z = X(u), Z(y, d)
    if board and bg:
        g = G('board')
        c, s = math.cos(rot), math.sin(rot)
        for e, dp, m in ((.035, .03, frame or gilt()), (.0, .012, lum(bg, .12))):
            p = [(x + a * c - b * s, z + a * s + b * c) for a, b in ((-w / 2 - e, -h / 2 - e), (w / 2 + e, -h / 2 - e), (w / 2 + e, h / 2 + e), (-w / 2 - e, h / 2 + e))]
            g.slab(p, d - (.02 if e else .026), d + dp, m)
        g.build()
    p = hand(q, int(200 * w), int(200 * h), None, ink, ink2, seed, drop, border, old=old, pad=pad)
    return card(p, x, z, w, h, y=d - .032, glow=glow, rot=rot, name='card sharp')


def bulb_row(K, pts, step=.21, name=None, chase=True, c=BULB, r=.036, steps=3, period=.8, d=-.1, cam=2.9, closed=False, on=True, region=None):
    """row of fairground bulbs along a line: pts = [(u, y), ...] at depth d or [(x, y, z), ...] in metres; a list of such lines makes one circuit.
    c = one colour or a tuple that takes turns; chase = they run (three flickers); on=False = dead glass"""
    runs = pts if isinstance(pts[0][0], (tuple, list)) else [pts]
    P = []
    for q in runs:
        P += _along([p if len(p) == 3 else (X(p[0]), d, Z(p[1], d)) for p in q], step, closed)
    cs = (c,) if isinstance(c, str) else tuple(c)
    k_ = steps if chase and on else 1
    obs = []
    for k in range(k_):
        with grab() as o:
            g = G('bulbs noink')
            for i, p in list(enumerate(P))[k::k_]:
                m = emit(cs[i % len(cs)], 7, cam) if on else flat('#d8d0c8', .15)
                g.lathe([(0, -r * 1.15), (r * .75, -r * .7), (r, 0), (r * .6, r * .8)], *p, m, 7, 'y')
                g.lathe([(r * .62, r * .7), (r * .62, r * 1.7)], *p, flat('#8a6a34', .4), 6, 'y')
            g.build()
        obs.append(o)
    if k_ > 1:
        name = name or f'bulbs{int(U(P[0][0]))}_{int(SY(P[0][2], P[0][1]))}'
        b = region or geo.bounds([e for o in obs for e in o], 3)
        for k, o in enumerate(obs):
            K.flicker(f'{name}_{k}', b, o, 'chase', step=k, steps=steps, period=period)
    return P


def canopy(K, u0, u1, y=124, c1=RED, c2=CREAM, rise=.55, out=.95, val=.26, n=None, d=0., glow=.12, trim=True, sag=.05, flat_=False):
    """striped cloth roof over a counter: y = lower edge of its scalloped border, rise and out in metres. Returns the height of its back edge"""
    g = G('canopy')
    a, b = X(u0), X(u1)
    n = n or max(5, round((b - a) / .34) // 2 * 2 + 1)
    w, yo = (b - a) / n, d - out
    zb = Z(y, yo) + val
    zt = zb + rise
    ms = (lum(c1, glow, .85), lum(c2, glow, .85))
    for i in range(n):
        m, x = ms[i % 2], a + i * w
        g.sheet(lambda p, q: (x + w * p, yo + (out + .04) * q, zb + rise * q - sag * math.sin(q * math.pi) - .012 * math.sin(p * math.pi)), 2, 6, m)
        k = 7
        g.slab([(x + w * .5 + w * .5 * math.cos(t), zb - val * .45 + val * .55 * math.sin(t)) for t in (math.pi + math.pi * j / k for j in range(k + 1))]
               + [(x + w, zb + .01), (x, zb + .01)], yo - .018, yo - .004, m)
        if trim:
            g.tube([(x + w * .5 + w * .5 * math.cos(t), yo - .022, zb - val * .45 + val * .55 * math.sin(t)) for t in (math.pi + math.pi * j / 6 for j in range(7))], .013, gilt(), 5)
    if trim:
        g.tube([(a - .03, yo - .02, zb + .015), (b + .03, yo - .02, zb + .015)], .024, gilt(), 7)
    for x in (a, b):
        g.poly([(x, yo, zb), (x, d + .04, zb), (x, d + .04, zt)], ms[0])
    g.build()
    return zt


def counter(K, u0, u1, y=217, c='#2f6a72', c2=CREAM, h=.92, dp=.6, style='scroll', top='#a8643a', n=None, glow=.12):
    """stall counter: y = screen line of its front foot. style: scroll (panels with gold curls), stripes, diamonds, mirror. Returns (depth of the front, height)"""
    g = G('counter')
    a, b, d = X(u0), X(u1), D(y)
    body, pale, gold = lum(c, glow), lum(c2, glow), gilt()
    g.box(a + .03, b - .03, d + .05, d + dp, 0, .10, flat('#241a24'))
    g.box(a, b, d, d + dp, .09, h - .05, body)
    g.box(a - .05, b + .05, d - .09, d + dp + .02, h - .05, h, paint(top, .25, .3, .25, coat=.5))
    g.box(a - .035, b + .035, d - .055, d, h - .10, h - .052, gold)
    g.box(a - .01, b + .01, d - .03, d, .09, .15, gold)
    if style == 'stripes':
        k = n or round((b - a) / .22)
        for i in range(k):
            g.box(a + (b - a) * i / k, a + (b - a) * (i + .5) / k, d - .012, d + .001, .152, h - .102, pale)
        return (g.build(), (d, h))[1]
    k = n or max(1, round((b - a) / 1.15))
    w = (b - a) / k
    for i in range(k):
        x0, x1, xm, zm = a + w * i + .07, a + w * (i + 1) - .07, a + w * (i + .5), h * .5
        g.box(x0, x1, d - .018, d + .001, .19, h - .14, gold)
        g.box(x0 + .025, x1 - .025, d - .024, d, .215, h - .165, pale if style != 'mirror' else lum('#a8bcd4', .20, .06))
        if style == 'scroll':
            for f in (-1, 1):
                _scroll(g, xm + f * .13, d - .034, zm + .02, .21, f, .013, lum(c, glow + .05))
            g.lathe([(0, -.03), (.06, -.02), (.075, 0)], xm, d - .02, zm + .02, gold, 14, 'y')
        elif style == 'mirror':
            for a_, w_ in ((.22, .10), (.36, .035), (.70, .06)):       # light that lies across the glass
                q, t = x0 + .04 + (x1 - x0 - .3) * a_, .16
                g.slab([(q, .235), (q + w_, .235), (q + w_ + t, h - .185), (q + t, h - .185)], d - .028, d - .023, lum('#e8f2fa', .32, .06))
        elif style == 'diamonds':
            q = max(1, round((x1 - x0) / .3))
            for j in range(q):
                cx, hw = x0 + (x1 - x0) * (j + .5) / q, (x1 - x0) / q * .42
                g.slab([(cx - hw, zm), (cx, zm - .20), (cx + hw, zm), (cx, zm + .20)], d - .034, d - .02, body)
    g.build()
    return d, h


def _crest(kind, w, h):
    """outline of a signboard around (0, 0), counter-clockwise"""
    a, b = w / 2, h / 2
    if kind == 'arch':
        return [(-a, -b), (a, -b), (a, 0)] + [(a * math.cos(t), b * math.sin(t)) for t in (math.pi * i / 22 for i in range(1, 22))] + [(-a, 0)]
    if kind == 'scroll':                                           # shoulders and a bow in the middle
        up = [(a, b * .28), (a * .94, b * .46), (a * .80, b * .46), (a * .66, b * .40), (a * .54, b * .52), (a * .42, b * .78), (a * .22, b * .96), (0, b)]
        lo = [(0, -b), (a * .8, -b), (a * .95, -b * .92), (a, -b * .74)]
        return [(-x, z) for x, z in reversed(lo[1:])] + lo + up + [(-x, z) for x, z in reversed(up[:-1])]
    if kind == 'oval':
        return [(a * math.cos(t), b * math.sin(t)) for t in (TAU * i / 40 for i in range(40))]
    if kind == 'ticket':
        r = min(b * .5, .16)
        out = []
        for cx, cz, t0 in ((a, -b, math.pi), (a, b, -math.pi / 2), (-a, b, 0), (-a, -b, math.pi / 2)):
            out += [(cx + r * math.cos(t0 - math.pi / 2 * i / 5), cz + r * math.sin(t0 - math.pi / 2 * i / 5)) for i in range(6)]
        return out
    return [(-a, -b), (a, -b), (a, b), (-a, b)]


def sign(K, label, u, y, w=3.2, h=.85, kind='scroll', bg='#a8242e', fg=CREAM, d=-.1, sub=None, font=BIRDIE, fit=.80, size=.46, bulbs=True, chase=True, name=None, c=BULB,
         power=26, glow=.5, on=True, dz=0., shadow='#4a1420'):
    """signboard of the fair with raised letters, gold rim and bulbs: u, y = its middle, w and h metres. kind: scroll, arch, oval, ticket, box.
    fit = share of the width the word takes, size = letter height as a share of h, dz lifts the word, sub = small line under it"""
    x, z = X(u), Z(y, d)
    p = _crest(kind, w, h)
    g = G('sign')
    big = lambda e: [(x + a * (1 + 2 * e / w), z + b * (1 + 2 * e / h)) for a, b in p]
    g.slab(big(.07), d - .02, d + .10, gilt())
    g.slab(big(.0), d - .05, d - .015, lum(bg, .16))
    g.slab(big(-.10), d - .058, d - .045, lum(hexmix(bg, '#200a14', .28), .14))
    g.build()
    zt = z + dz - (.0 if not sub else -h * .10)
    wd = w * fit
    def fit_(o):
        k = h * size / max(o.dimensions.y, 1e-3)
        o.scale = (min(k, wd / max(o.dimensions.x, 1e-3)), k, 1)
    big_ = text(label, x, zt, h * size, lum(fg, glow), font, y=d - .10, ext=.025, bev=.006, name='text sharp')
    fit_(big_)
    low = text(label, x + .07 * h * size, zt - .07 * h * size, h * size, lum(shadow, .05), font, y=d - .066, ext=.004, bev=0., name='text sharp')
    low.scale = big_.scale
    if sub:
        card(hand(((sub, 1.),), int(w * 130), int(h * 44), ink='#ffe2a0', drop='#2a1018'), x, zt - h * (size * .5 + .17), w * .66, h * .223, y=d - .064, glow=.4, name='card sharp')
    if bulbs:
        q = [(x + a * (1 - .10 / w), d - .10, z + b * (1 - .10 / h)) for a, b in p]
        bulb_row(K, q, .19, name, chase, c, closed=True, on=on)
    if power and on:
        light('AREA', (x, d - 1.1, z - h * .2), power, '#ffd49a', w * .8, (math.radians(84), 0, 0), .3).visible_glossy = False
    return z


# ---------------------------------------------------------------------------------------------- dust sheets
def _smooth(t):
    t = max(0., min(1., t))
    return t * t * (3 - 2 * t)


def _peg(g, x, y, z, rot=0., k=1.):
    """clothes peg that bites the edge of a sheet"""
    m = flat('#eec48c', .7)
    c, s = math.cos(rot), math.sin(rot)
    for f in (-1, 1):
        q = [(f * .004, -.075), (f * .020, -.075), (f * .024, .0), (f * .017, .075), (f * .003, .055)]
        if f < 0:
            q.reverse()
        g.slab([(x + (a * c - b * s) * k * 1.5, z + (a * s + b * c) * k * 1.5) for a, b in q], y - .045 * k, y + .01, m)
    g.box(x - .030 * k, x + .030 * k, y - .052 * k, y + .012, z - .008, z + .010, steel())


def sheet_over(K, u0=None, u1=None, crest=None, bumps=(), tags=(), d=-.36, back=1.5, hem=.20, amp=.065, folds=None, sag=.10, seam=None, pegs=True, breathe=None, scorch=None, patch=None, seed=None, name=None, c='#f1ebf2'):
    """a dust sheet, ironed, hemmed and pegged. crest = [(u, y), ...] its top line from u0 to u1 (it sags between the points);
    bumps = [(u, y, half width, half height, push in metres, 'box' or 'ball'), ...] what shows underneath (units of the screen);
    tags = [(('ROW', 'ROW'), u, y, width in metres), ...] sewn-on names; seam = u where two sheets meet, pegged; breathe = (u, y) a place about 90 units wide that moves;
    scorch = (u, y) the mark of an iron; patch = (u, y) a mended square.
    (With K alone it draws the sample sheet 'over': make.py sheet takes every name that begins like this one.)"""
    if u0 is None:
        return _over(K)
    r = _seed(u0, 3) if seed is None else random.Random(seed)
    a, b = X(u0), X(u1)
    W = b - a
    cz = [(X(u), Z(y, d)) for u, y in crest]
    B = [(X(q[0]), Z(q[1], d), q[2] / S, q[3] / S / .951, q[4], q[5] if len(q) > 5 else 'box') for q in bumps]
    T = [(q[0], X(q[1]), Z(q[2], d), q[3] if len(q) > 3 else 1.2) for q in tags]
    n = folds or max(3, round(W / .52))
    f1, f2, f3 = (r.uniform(0, TAU) for _ in range(3))
    sx = X(seam) if seam else None
    bx = (X(breathe[0]), Z(breathe[1], d)) if breathe else None

    def crown(q):
        i = next((k for k in range(len(cz) - 1) if q <= cz[k + 1][0]), len(cz) - 2)
        A_, B_ = cz[i], cz[i + 1]
        t = max(0., min(1., (q - A_[0]) / max(B_[0] - A_[0], 1e-6)))
        return A_[1] + (B_[1] - A_[1]) * t - sag * 4 * t * (1 - t) * min(1., (B_[0] - A_[0]) / 1.6)

    def surf(x, z, br=0.):
        t = max(0., min(1., (z - hem) / max(crown(x) - hem, .1)))
        s = (x - a) / W
        ph = s * n * TAU + 1.5 * math.sin(s * 5.1 + f1) + .55 * math.sin(s * 11.3 + f2) + .35 * (1 - t) * math.sin(s * 3 + f3)
        w = math.sin(ph)
        w = math.copysign(abs(w) ** .8, w) + .28 * math.sin(ph * 2.07 + f3)
        k = amp * (.16 + .84 * (1 - t) ** .8)
        o = 0.
        for x_, z_, hw, hh, out, kind in B:
            if kind == 'ball':
                q = abs(x - x_) / hw
                if z < z_:                                          # the cloth hangs from the widest place
                    e = out * math.sqrt(max(0., 1 - q * q)) * math.exp((z - z_) / (hw * (1.1 if hw < .45 else 2.6))) if q < 1 else 0.
                else:
                    q = math.hypot(q, (z - z_) / hh)
                    e = out * math.sqrt(max(0., 1 - q * q)) if q < 1 else 0.
            else:
                e = out * _smooth((hw + .10 - abs(x - x_)) / .14)
                e *= _smooth((z_ + hh + .22 - z) / .26) if z > z_ else 1. if z > z_ - hh else math.exp((z - z_ + hh) / 1.1)
            o = max(o, e)
        for _, x_, z_, w_ in T:
            k *= 1 - .86 * _smooth((w_ * .5 + .35 - abs(x - x_)) / .4) * _smooth((.55 - abs(z - z_)) / .35)
        y = d - o - k * w
        if sx is not None:
            y -= .035 * _smooth((x - sx) / .015)
        if bx:
            y -= br * _smooth((1.25 - abs(x - bx[0])) / 1.1) * _smooth((1.25 - abs(z - bx[1])) / 1.1)
        return y - .05 * (1 - t) ** 2 + .16 * _smooth((t - .955) / .045) ** 2 + .07 * (_smooth((a + .12 - x) / .12) + _smooth((x - b + .12) / .12))

    m, m2 = linen(c), linen(hexmix(c, '#ffffff', .4))
    nu, nz = min(120 if breathe else 170, max(24, int(W / .055))), 40 if breathe else 46
    hemz = lambda x: hem + .03 * math.sin((x - a) * 2.3 + f1) + .015 * math.sin((x - a) * 6.1)

    def cloth_(br):
        g = G('dust sheet')
        for (z0, z1, off, m_, rows) in ((0., 1., 0., m, nz), (None, .085, .007, m2, 2)):
            v0 = len(g.v)
            xs = [a + W * i / nu for i in range(nu + 1)]
            R_ = []
            for j in range(rows + 1):
                line = []
                for x in xs:
                    h0, h1 = hemz(x), crown(x)
                    z = h0 + (h1 - h0) * j / rows if z0 is not None else h0 - .004 + z1 * j / rows
                    line.append((x, surf(x, z, br) - off, z))
                R_.append(line)
            if z0 is not None:                                      # over the top and round the ends
                R_ = [[(a - .01, back, q[0][2])] + q + [(b + .01, back, q[-1][2])] for q in R_]
                for k in (1, 2, 3):
                    R_.append([(x, y_ + (back - y_) * k / 3, z - .05 * k * (k > 1)) for x, y_, z in R_[nz]])
            w = len(R_[0])
            g.v += [p for q in R_ for p in q]
            for j in range(len(R_) - 1):
                for i in range(w - 1):
                    q = v0 + j * w + i
                    g.face((q, q + 1, q + w + 1, q + w), m_, True)
        return g.build()

    if breathe:
        fr = [cloth_(q) for q in (0., .035, .075, .11)]

        def show(i):
            for j, o in enumerate(fr):
                o.hide_render = j != max(i, 0)
        u, y = breathe
        K.anim(name or f'breath{int(u0)}', (max(u - 46, u0), min(u + 46, u1), y - 46, y + 44), 4, 2.2, show, mode='pingpong', wait=[.5, 2.5])
    else:
        cloth_(0.)
    for i, (rows, x, z, w) in enumerate(T):
        rows = (rows,) if isinstance(rows, str) else rows
        h = w * (.30 if len(rows) == 1 else .22 * len(rows)) if max(map(len, rows)) > 5 else w * .42 * len(rows)
        _decal(hand(tuple((q, 1.) for q in rows), int(w * 260), int(h * 260), '#fbf6ea', NAVY, border='stitch', seed=i, pad=.10), surf, x, z, w, h, .022, rot=r.uniform(-.03, .03))
    if scorch:
        _decal(_iron(), surf, X(scorch[0]), Z(scorch[1], d), .44, .66, .034, 26, 14, rot=.12, name='mark flat noink')
    if patch:
        _decal(_patch(), surf, X(patch[0]), Z(patch[1], d), .42, .42, .012, rot=-.12, name='mark flat')
    if pegs:
        g = G('pegs')
        for u, y in crest:
            x = min(max(X(u), a + .10), b - .10)
            for q in (0,):
                z = crown(x + q) - .09
                _peg(g, x + q, surf(x + q, z) - .012, z, r.uniform(-.15, .15), 1.35)
        if sx is not None:
            z = hem + .25
            while z < crown(sx) - .25:
                _peg(g, sx, surf(sx + .02, z) - .012, z, 1.57 + r.uniform(-.2, .2), 1.15)
                z += .46
        g.build()
    return surf


@art2d.cached
def _iron():
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.new('RGBA', (130, 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    p = [(65, 8), (92, 50), (112, 110), (114, 185), (16, 185), (18, 110), (38, 50)]
    d.polygon(p, fill=(176, 112, 52, 210))
    d.polygon([(65 + (x - 65) * .78, 105 + (y - 105) * .80) for x, y in p], fill=(206, 150, 92, 150))
    for x, y in ((65, 45), (45, 90), (85, 90), (40, 140), (90, 140), (65, 115), (65, 165)):
        d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(240, 220, 200, 200))
    return im.filter(ImageFilter.GaussianBlur(2))


@art2d.cached
def _patch():
    from PIL import Image, ImageDraw
    im = Image.new('RGBA', (160, 160), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((8, 8, 152, 152), fill='#c8d8ec')
    for i in range(8, 152, 24):
        d.rectangle((i, 8, i + 10, 152), fill='#88a4cc')
        d.rectangle((8, i, 152, i + 10), fill=(120, 150, 200, 90))
    for i in range(6, 152, 16):
        for q in ((i, 6, i + 8, 10), (i, 150, i + 8, 154), (6, i, 10, i + 8), (150, i, 154, i + 8)):
            d.rectangle(q, fill='#c8302e')
    return im


def ghost(g, x, y, z, rings, folds=9, amp=.05, m=None, seed=0, f=1):
    """small dust sheet over one thing: rings = [(height, half length, half depth), ...] from the hem up, the last one is the crown"""
    m = m or linen()
    r = random.Random(seed)
    p1, p2 = r.uniform(0, 6), r.uniform(0, 6)
    n, H = 54, rings[-1][0]

    def at(v):
        q = v * (len(rings) - 1)
        i = min(int(q), len(rings) - 2)
        t = _smooth(q - i) if i else q - i
        return [rings[i][k] + (rings[i + 1][k] - rings[i][k]) * t for k in range(3)]

    def fn(u, v):
        h, hl, hw = at(v)
        a = u * TAU
        c, s = math.cos(a), math.sin(a)
        k = 1 + amp * (1 - h / H) ** .7 * math.sin(a * folds + p1 + math.sin(a * 2 + p2)) / max(hl, .2) * .9
        e = .72
        return (x + f * hl * k * math.copysign(abs(c) ** e, c), y + hw * k * math.copysign(abs(s) ** e, s), z + h + .015 * math.sin(a * 3 + p2))
    g.sheet(fn, n, 16, m)
    h, hl, hw = rings[-1]
    g.lathe([(hl * .98, 0), (0, .02)], x, y, z + h - .004, m, 16)


# ---------------------------------------------------------------------------------------------- people, prizes, things
def keeper(K, u, d=1.1, who='towna', dress=11, z=0., anim='talk', flip=False, name=None, wait=(3, 9), clip=None, hat=RED):
    """a Strand behind a counter: talks now and then; hat = colour of the paper boat hat all of them wear (None = bare)"""
    x = X(u)
    n = name or f'keeper{int(u)}'
    y = SY(z, d)
    o = living(n, who, x, d, z, anim, clip=clip or (u - 20, u + 20, y - 58, y - 14), wait=list(wait), dress=dress, flip=flip, glow=.40)
    if hat:
        g, q = G('hat'), z + _HEAD[who]
        g.slab([(x - .19, q), (x + .19, q), (x + .23, q + .10), (x + .06, q + .10), (x, q + .19), (x - .06, q + .10), (x - .23, q + .10)], d - .03, d - .015, lum(CREAM, .3))
        g.box(x - .195, x + .195, d - .036, d - .03, q + .01, q + .045, lum(hat, .3))
        g.build()
    return o


_HEAD = dict(towna=1.66, townb=1.66, townc=1.66, townd=1.66)


def queue(K, us, d=-.02, seed=1, flip=False):
    """people waiting as figures of the picture: us = their x; put them only where nobody walks (between two stalls, behind a rope)"""
    r = random.Random(seed)
    for i, u in enumerate(us):
        person(('towna', 'townc', 'townb', 'townd')[(i + seed) % 4], X(u), d + r.uniform(0, .5), 0, r.choice(('idle', 'talk', 'idle')), i % 3, flip=flip if i % 3 else not flip, dress=20 + seed * 7 + i, glow=.36)


def _bottle(g, x, y, z, k=1., m=None, band=RED):
    m = m or lum('#f8f2e4', .16, .2)
    g.lathe([(.040 * k, 0), (.044 * k, .02 * k), (.044 * k, .15 * k), (.024 * k, .21 * k), (.022 * k, .265 * k), (.030 * k, .27 * k), (.030 * k, .285 * k), (0, .285 * k)], x, y, z, m, 10)
    g.lathe([(.0455 * k, .06 * k), (.0455 * k, .11 * k)], x, y, z, lum(band, .16), 10)


def _never(g, x, y, z, k):
    """one of the prizes nobody ever won, k = 0..7"""
    b, w = brass(), lum('#f2ead8', .15, .25)
    if k == 0:                                                      # silver cup
        s = chrome()
        g.lathe([(.10, 0), (.10, .05), (.03, .08), (.03, .14), (.12, .20), (.14, .36), (.13, .36), (.0, .22)], x, y, z, s, 16)
        for f in (-1, 1):
            g.ring(x + f * .15, y, z + .28, .045, .065, y - .01, y + .01, s, 14)
    elif k == 1:                                                    # wireless set
        g.box(x - .20, x + .20, y - .10, y + .10, z, z + .26, wood('#8a4a28', grime=.1))
        g.lathe([(.08, -.02), (.08, .0)], x - .08, y - .10, z + .13, flat('#c8a868'), 16, 'y')
        g.box(x + .03, x + .17, y - .112, y - .10, z + .13, z + .21, emit('#ffd070', 2, 1.6))
        g.ball(x + .10, y - .11, z + .07, .025, b, 8)
    elif k == 2:                                                    # teapot
        g.ball(x, y, z + .13, .13, lum(SKY, .15, .2), 16, .115)
        g.tube([(x + .11, y, z + .10), (x + .19, y, z + .15), (x + .21, y, z + .22)], [.03, .02, .016], lum(SKY, .15, .2), 7)
        g.ring(x - .15, y, z + .14, .05, .07, y - .01, y + .01, lum(SKY, .15, .2), 14)
        g.ball(x, y, z + .255, .025, b, 8)
    elif k == 3:                                                    # lamp with a fringe
        g.lathe([(.08, 0), (.03, .04), (.05, .12), (.02, .22)], x, y, z, b, 12)
        g.lathe([(.16, .18), (.09, .38)], x, y, z, lum(ROSE, .6), 16)
    elif k == 4:                                                    # mantel clock
        g.slab([(x - .19, z), (x + .19, z), (x + .15, z + .10), (x + .11, z + .26), (x, z + .33), (x - .11, z + .26), (x - .15, z + .10)], y - .06, y + .06, wood('#5a2a20', grime=.1))
        g.lathe([(0, -.012), (.085, -.012), (.085, 0)], x, y - .06, z + .19, w, 18, 'y')
        g.box(x - .004, x + .004, y - .078, y - .073, z + .19, z + .25, flat('#1c1418'))
        g.box(x, x + .045, y - .078, y - .073, z + .187, z + .195, flat('#1c1418'))
    elif k == 5:                                                    # doll in a red frock
        g.lathe([(.12, 0), (.05, .17), (.03, .20)], x, y, z, lum(RED, .15, .9), 12)
        g.ball(x, y, z + .25, .062, lum('#f0c8a8', .15), 12)
        g.ball(x, y + .02, z + .275, .066, flat('#6a3a1c'), 12)
    elif k == 6:                                                    # globe
        g.lathe([(.08, 0), (.02, .03), (.02, .08)], x, y, z, b, 12)
        g.ball(x, y, z + .20, .125, lum('#4a8ab0', .15, .25), 16)
        g.ring(x, y, z + .20, .130, .145, y - .01, y + .01, b, 22)
    else:                                                           # goldfish that has been waiting
        g.lathe([(.06, 0), (.13, .09), (.12, .20), (.08, .25)], x, y, z, glass('#bfe6f0', .2), 16)
        g.lathe([(0, .01), (.115, .09), (.112, .18), (0, .18)], x, y, z, glass('#8fd0e0', .1), 16)
        g.ball(x + .01, y - .05, z + .13, .035, emit('#ff8a2a', 1.5, 1.6), 8, .022)
        g.poly([(x + .035, y - .05, z + .13), (x + .075, y - .05, z + .16), (x + .075, y - .05, z + .10)], emit('#ff8a2a', 1.5, 1.6))


def prizes(K, u0, u1, y, d=.3, kind='walrus', s=.55, n=None, hang=True, seed=0, years=("'52", "'58", "'61", "'67", "'71", "'74")):
    """row of prizes with their feet on screen line y. kind: walrus (plush, no tusks; hang = from hooks on a rail, s = size), never (things nobody ever won, each with its year)"""
    r = random.Random(seed * 13 + int(u0))
    a, b = X(u0), X(u1)
    z = Z(y, d)
    if kind == 'walrus':
        n = n or max(1, round((b - a) / (.72 * s / .55 * .92)))
        g = G('plush')
        _walrus(g, 0, 0, 0, 1., tusks=(0, 0), monocle=False)
        P = [(a + (b - a) * (i + .5) / n, d + r.uniform(-.05, .05), z + (r.uniform(-.03, .05) if hang else 0), r.uniform(-.30, .30), s * r.uniform(.93, 1.05)) for i in range(n)]
        o = g.build(at=P)
        if hang:
            g = G('rail')
            top = z + 1.07 * s + .13
            g.tube([(a - .05, d, top), (b + .05, d, top)], .018, brass(), 8)
            for p in P:
                g.tube([(p[0], d, top + .02), (p[0] + .02, d - .02, top - .03), (p[0], p[1], p[2] + 1.05 * p[4])], .007, flat('#d8c8a0'), 5)
            g.build()
        return o
    n = n or max(1, round((b - a) / .56))
    g = G('never won')
    ks = [(i * 3 + seed) % 8 for i in range(n)]
    for i, k in enumerate(ks):
        x = a + (b - a) * (i + .5) / n
        _never(g, x, d, z, k)
        card(hand(((years[(i + seed) % len(years)], 1.),), 100, 60, '#fff6dc', RED, seed=i), x + .11, z + .068, .21, .125, y=d - .24, glow=.3, rot=r.uniform(-.1, .1), name='card sharp')
    return g.build()


def balloons(K, u, y, n=7, h=1.5, d=-.3, name=None, c=(RED, SUN, SKY, ROSE, MINT, CREAM), seed=0, sway=True):
    """bunch of balloons on strings, tied at u, y; it leans in the wind"""
    r = random.Random(seed + int(u))
    x, z = X(u), Z(y, d)
    with grab() as o:
        g = G('balloons')
        for i in range(n):
            t = (i + .5) / n * 2 - 1
            bx, bz = x + t * .52 + r.uniform(-.06, .06), z + h * (1 - .30 * t * t) + r.uniform(-.18, .12)
            by = d - .1 * (i % 3) + .1
            m = lum(c[i % len(c)], .22, .12)
            g.lathe([(0, .27), (.09, .25), (.155, .16), (.165, .08), (.12, -.05), (.05, -.13), (.012, -.16), (.028, -.19)], bx, by, bz, m, 14)
            g.ball(bx - .055, by - .135, bz + .15, .022, emit('#fff8e8', 1.5, 1.7), 6, .035, .01)
            g.wire((bx, by, bz - .17), (x, d, z), .06, .005, flat('#e8dcc8'), 7)
        g.build()
    if sway:
        K.sprite(name or f'balloons{int(u)}', 'sway', u, y, o, amp=3.2, speed=.7)
    return o


def bunting(K, u0, y0, u1, y1, d=-.6, sag=.5, step=.34, c=(RED, CREAM, SKY, SUN, MINT, CREAM), size=.24, noink=True):
    """string of little flags between two points"""
    g = G('bunting noink' if noink else 'bunting')
    a, b = Vector((X(u0), d, Z(y0, d))), Vector((X(u1), d, Z(y1, d)))
    n = max(2, round((b - a).length / step))
    q = lambda t: a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t)))
    g.tube([tuple(q(i / (n * 2))) for i in range(n * 2 + 1)], .008, flat('#6a5a58'), 5)
    for i in range(n):
        p, s = q((i + .1) / n), q((i + .9) / n)
        m = (p + s) / 2
        g.poly([tuple(p), (m.x + .02, d - .05 * (i % 2), m.z - size), tuple(s)], lum(c[i % len(c)], .10, .9))
    g.build()


def broom(g, x, z=0., d=-.05, lean=.12, c='#d8a848'):
    """broom that leans against something; x in metres, d = depth of its head"""
    top = (x + lean, d + .30, z + 1.42)
    g.tube([(x, d, z + .28), top], .016, wood('#b87a48', along='z', grime=.2), 7)
    g.box(x - .06, x + .06, d - .035, d + .035, z + .26, z + .32, paint(RED, .4))
    for i in range(9):
        t = (i - 4) / 4
        g.tube([(x + t * .055, d, z + .27), (x + t * .10, d - .03 * (i % 2), z + .01)], [.014, .017], flat(hexmix(c, '#8a5a28', .12 * (i % 3)), .9), 5)


def deck_chair(g, x, d=-.15, c1='#3a78a8', c2=CREAM, f=1, z=0.):
    """striped deck chair seen from the side it is comfortable on; f = 1 faces right"""
    w = wood('#c89058', grime=.2)
    for y in (d, d + .55):
        g.tube([(x - f * .62, y, z + .98), (x + f * .42, y, z + .02)], .022, w, 6)
        g.tube([(x - f * .40, y, z + .02), (x + f * .48, y, z + .44)], .022, w, 6)
    for k in range(9):
        y0, y1 = d + .02 + .51 * k / 9, d + .02 + .51 * (k + 1) / 9
        m = lum(c1 if k % 2 == 0 else c2, .04, .9)
        g.sheet(lambda u, v: (x + f * (-.60 + 1.06 * u), y0 + (y1 - y0) * v, z + .96 - .56 * u - .32 * math.sin(math.pi * u) ** 1.1), 12, 1, m)
    for u in (-.61, .46):
        g.tube([(x + f * u, d - .03, z + (.965 if u < 0 else .43)), (x + f * u, d + .58, z + (.965 if u < 0 else .43))], .024, w, 7)


def whitewash(g, x, d=-.12, z=0., brush=True):
    """bucket of whitewash with its brush across, two footprints of paint on the boards"""
    g.lathe([(.12, 0), (.155, .27), (.165, .275), (.15, .27), (.13, .05)], x, d, z, galv(), 18)
    g.lathe([(0, .235), (.148, .235)], x, d, z, flat('#fbf8f2', .3), 18)
    for a in (.5, 2.4, 4.4):
        g.tube([(x + .16 * math.cos(a), d - abs(.16 * math.sin(a)), z + .27), (x + .15 * math.cos(a), d - abs(.15 * math.sin(a)) - .005, z + .12)], [.018, .010], flat('#fbf8f2', .4), 5)
    if brush:
        g.tube([(x - .26, d - .10, z + .30), (x + .06, d - .04, z + .295)], .013, wood('#c88a50'), 6)
        g.box(x + .05, x + .19, d - .09, d + .02, z + .27, z + .32, flat('#efe8dc', .9))


def tops_line(K, u0, u1, y=120, d=-.25, n=9, name=None, sag=.45, posts=True):
    """Birdie's washing: n striped bathing tops on a line between two props; they swing in three groups"""
    a, b = X(u0), X(u1)
    z = Z(y, d)
    g = G('line')
    g.wire((a, d, z), (b, d, z), sag, .008, flat('#e8dcc8'), 20)
    if posts:
        for x, l in ((a, -.05), (b, .05)):
            g.tube([(x + l * 2, d + .02, 0), (x, d, z + .06)], .026, wood('#9a7a5c', along='z'), 7)
    g.build()
    cs = (RED, NAVY, '#2f7a6a', RED, '#d0702a', NAVY, PLUM, '#2f7a6a', RED)
    w = (b - a) / n
    for j in range(3):
        with grab() as o:
            g = G('tops')
            for i in range(j * n // 3, (j + 1) * n // 3):
                t = (i + .5) / n
                x, zl = a + (b - a) * t, z - sag * 4 * t * (1 - t)
                h, hw = .56 + .07 * ((i * 5) % 3 - 1), min(.21 + .02 * (i % 3), w * .42)
                k = 9
                for s in range(k):                                  # stripes, a little wider at the hem
                    q0, q1 = zl - .10 - (h - .10) * s / k, zl - .10 - (h - .10) * (s + 1) / k
                    e = .02 * math.sin(i * 2 + s * .5)
                    c = lum(cs[i % 9] if s % 2 == 0 else '#f6f0e4', .05, .9)
                    f0, f1 = hw * (.92 + .08 * s / k), hw * (.92 + .08 * (s + 1) / k)
                    g.poly([(x - f1, d - .01 + e, q1), (x, d - .05 + e, q1), (x + f1, d - .01 + e, q1), (x + f0, d - .01 + e, q0), (x, d - .05 + e, q0), (x - f0, d - .01 + e, q0)], c, True)
                for f in (-1, 1):
                    g.poly([(x + f * hw * .40, d - .02, zl), (x + f * hw * .80, d - .02, zl), (x + f * hw * .92, d - .01, zl - .10), (x + f * hw * .22, d - .02, zl - .10)], lum(cs[i % 9], .05, .9))
                    _peg(g, x + f * hw * .60, d - .02, zl + .01, .1 * f, .9)
            g.build()
        um = u0 + (u1 - u0) * (j + .5) / 3
        K.sprite(f'{name or "tops%d" % int(u0)}_{j}', 'sway', um, y + sag * 22, o, amp=2.2, speed=.55 + .13 * j)


# ---------------------------------------------------------------------------------------------- the shell of a stall
class Stall:
    """the open box of a booth: posts, side walls, back wall, ceiling, one lamp for the inside, one for the boards in front"""

    def __init__(s, K, u0, u1, deep=2.1, c1=RED, c2=CREAM, back='#2c5870', z1=3.7, power=100, floor=0.):
        s.K, s.u0, s.u1, s.deep, s.z1 = K, u0, u1, deep, z1
        s.x0, s.x1, s.xm, s.um = X(u0), X(u1), X((u0 + u1) / 2), (u0 + u1) / 2
        g = s.g = G('stall')
        g.box(s.x0, s.x1, deep, deep + .08, 0, z1, lum(back, .10))
        for x in (s.x0, s.x1 - .07):
            g.box(x, x + .07, -.05, deep, 0, z1, lum(hexmix(back, '#201020', .25), .07))
        g.box(s.x0, s.x1, -.05, deep + .08, z1, z1 + .06, flat('#4a3040'))
        g.box(s.x0, s.x1, -.10, deep, -.02, .03, wood('#7a5a48'))
        for x in (s.x0, s.x1):                                       # barber poles
            s.pole(x, -.38, z1, c1, c2)
        if power:
            light('AREA', (s.xm, .25, z1 - .12), power * 1.4, '#ffd6a0', s.x1 - s.x0 - .6, (math.radians(24), 0, 0), .5)
            q = light('AREA', (s.xm, -2.5, z1 - .4), power * 1.5, '#ffbe74', s.x1 - s.x0 - .3, size_y=.5)
            aim(q, (s.xm, -.7, .3))
            q.visible_glossy = False

    def pole(s, x, y, z1, c1, c2, r=.06):
        """post wound with two colours, gold knobs"""
        g, n = s.g, 10
        ms = (lum(c1, .14, .3), lum(c2, .14, .3))
        v = len(g.v)
        nz = max(6, int(z1 / .09))
        g.v += [(x + r * math.cos(TAU * (i + j * .5) / n), y + r * math.sin(TAU * (i + j * .5) / n), z1 * j / nz) for j in range(nz + 1) for i in range(n)]
        for j in range(nz):
            for i in range(n):
                g.face((v + j * n + i, v + j * n + (i + 1) % n, v + (j + 1) * n + (i + 1) % n, v + (j + 1) * n + i), ms[i // 5], True)
        g.lathe([(.10, 0), (.10, .10), (.065, .14)], x, y, 0, gilt(), 14)
        g.lathe([(.064, 0), (.09, .04), (.064, .08)], x, y, 1.05, gilt(), 14)

    def done(s):
        s.g.build()


def _on(zt, h, d=-.12, dip=.12):
    """screen line of the middle of a sign of height h (metres) whose foot sits dip metres under the back edge of a canopy"""
    return SY(zt + h / 2 - dip, d)


def _finial(g, u, y, d=.0, c=RED, h=.55, flag=True, s=1.):
    """gold ball and pennant on a roof; u, y = where it stands"""
    x, z = X(u), Z(y, d)
    g.lathe([(.05 * s, 0), (.03 * s, .05), (.075 * s, .13), (.03 * s, .20), (.012, .24), (.012, h)], x, d, z, gilt(), 12)
    if flag:
        g.poly([(x + .012, d, z + h), (x + .012, d, z + h - .20), (x + .40, d - .03, z + h - .12)], lum(c, .12, .9))


def _dead_base(K, u0, u1, c=RED, c2=CREAM, y=216):
    """what looks out under the hem of a sheet: the foot of a counter in fair colours and the box behind it"""
    g = G('stall foot')
    a, b, d = X(u0) + .06, X(u1) - .06, D(y) + .10
    g.box(a, b, d, d + 1.2, 0, .5, paint(c, .5, .5, .5))
    n = max(2, round((b - a) / .44))
    for i in range(n):
        g.box(a + (b - a) * i / n, a + (b - a) * (i + .5) / n, d - .012, d, .08, .5, paint(c2, .5, .5, .5))
    g.box(a - .02, b + .02, d - .03, d, 0, .07, paint('#6a3a34', .5, .5, .6))
    g.build()


# ---------------------------------------------------------------------------------------------- the stalls
def bottles(K, u0=200, u1=430, open=False, top=62, power=100, chase=True, who='townb'):
    """Milk Bottle Alley: three shelves of bottles, plush walruses on a rail (y 128-146), the shelf of prizes nobody ever won. Shut: MILK BOTTLES under a sheet"""
    um, w = (u0 + u1) / 2, (u1 - u0) / S
    if not open:
        _dead_base(K, u0 + 4, u1 - 4, '#2f6a72')
        us = [u0 + (u1 - u0) * (i + .5) / 9 for i in range(9)]
        sheet_over(K, u0, u1, [(u0, top + 36), (u0 + 30, top + 26), (um, top + 2), (u1 - 30, top + 26), (u1, top + 36)],
                   [(u, 141, 7.5, 9, .26, 'ball') for u in us] + [(u, 131, 4.6, 5, .24, 'ball') for u in us] + [(um, 194, (u1 - u0) / 2 - 8, 1.5, .14)] + [(um, top + 34, 46, 12, .10)],
                   [(('MILK BOTTLES.', "DON'T THROW."), um - 28, 172, 2.1)], breathe=(u1 - 50, 178), scorch=(u0 + 32, 168), name='breath_bottles')
        g = G('finial')
        _finial(g, um, top + 2, -.1, RED)
        g.build()
        return
    s = Stall(K, u0, u1, 1.9, '#2a7a86', CREAM, '#274a6a', 3.48, power)
    g, r = s.g, _seed(u0)
    xs = s.x0 + w * .66                                             # bottles left of here, old prizes right
    for i in range(int(w / .42)):                                    # striped back wall
        x = s.x0 + .08 + i * .42
        if x + .2 < s.x1 - .08:
            g.box(x, x + .2, 1.885, 1.901, 0, 3.45, lum('#356488', .12))
    for j, y in enumerate((151, 168, 185)):
        z = Z(y, 1.55)
        g.box(s.x0 + .1, xs, 1.48, 1.9, z - .05, z, lum('#c88a4a', .12))
        g.box(s.x0 + .1, xs, 1.462, 1.48, z - .09, z + .012, lum(RED, .18))
        k = int((xs - s.x0 - .5) / .62)
        for i in range(k):
            x = s.x0 + .48 + i * (xs - s.x0 - .85) / max(k - 1, 1)
            hit = r.random() < .22
            for a, q in ((-.10, 0), (0, 0), (.10, 0), (-.05, .272), (.05, .272)):
                if hit and q or hit and a > .05:
                    continue
                _bottle(g, x + a, 1.62, z + q, .95, band=(RED, '#2a7a86', SUN)[(i + j) % 3])
            if hit:                                                 # one lies down
                g.lathe([(.040, 0), (.042, .15), (.022, .21), (.028, .28), (0, .28)], x + .05, 1.58, z + .042, lum('#f8f2e4', .16), 9, 'x')
    g.box(xs + .02, xs + .09, 1.1, 1.9, 0, 3.4, lum('#c88a4a', .12))
    for j, y in enumerate((152, 170, 187)):
        z = Z(y, 1.5)
        g.box(xs + .09, s.x1 - .08, 1.32, 1.9, z - .04, z, lum('#c88a4a', .12))
        prizes(K, U(xs + .14), U(s.x1 - .12), y, 1.6, 'never', seed=j)
    hand_sign(K, (('NOBODY EVER', 1), ('WON THESE!!', 1.15)), U((xs + s.x1) / 2), 136.5, min(1.9, s.x1 - xs - .3), .46, 1.3, '#7a2a34', rot=.03)
    prizes(K, u0 + 9, U(xs) - 4, 145.5, .35, 'walrus', .56)
    s.done()
    d, h = counter(K, u0 + 3, u1 - 3, 217, '#2a7a86', style='scroll')
    g = G('balls')
    for q in (u0 + 60, u1 - 62):                                    # baskets of balls
        x = X(q)
        g.lathe([(.17, 0), (.21, .13), (.225, .13), (.20, .11)], x, d + .28, h, wood('#c89048', grime=.1), 16)
        for i in range(8):
            a = i * 2.4
            g.ball(x + .11 * math.cos(a) * (i > 0), d + .28 + .09 * math.sin(a) * (i > 0), h + .14 + .045 * (i % 3 == 0), .052, lum(CREAM if i % 2 else RED, .15), 9)
    g.build()
    keeper(K, U(xs) - 18, .9, who, 11, flip=True, name='keeper_bottles')
    zt = canopy(K, u0 - 4, u1 + 4, 126, '#2a7a86', CREAM, rise=.42)
    ys = _on(zt, 1.05)
    sign(K, 'MILK BOTTLE ALLEY', um, ys, w * .84, 1.05, 'scroll', '#a8242e', name='alley', d=-.12, size=.40, fit=.82, chase=chase, dz=-.06)
    hand_sign(K, ('TUSKS ARE EXTRA!',), u0 + 46, 121, 2.3, .28, -1.02, NAVY, rot=-.02)
    hand_sign(K, ('3 BALLS 10c!!!',), u1 - 42, 121, 2.0, .28, -1.02, NAVY, rot=.02)
    g = G('roof')
    for q, f in ((u0 + 8, 1), (u1 - 8, -1)):
        _finial(g, q, SY(zt, 0) + 2, -.02, SUN if f > 0 else RED)
    _finial(g, um, ys - 14.5, -.12, RED, .5)
    g.build()
    K.glow(um, 160, 110, '#ffc060', .10)


@art2d.cached
def _scale(w=330, h=640):
    """the four strengths of a man, from the ground up, each with its picture"""
    from PIL import Image, ImageDraw
    im = Image.new('RGBA', (w, h), '#f4e6c4')
    d = ImageDraw.Draw(im)
    rows = [(('STEVEDORE',), '#b8262c', '#ffe9b0'), (("SOMEBODY'S", 'AUNT'), '#e8a42c', '#5a1c2c'), (('POSTMAN',), '#2e7a86', '#fff2d0'), (('WET SOCK',), '#7890a8', '#f8f4e8')]
    q = h / 4
    for i, (t, bg, fg) in enumerate(rows):
        y = i * q
        d.rectangle((0, y, w, y + q), fill=bg)
        d.rectangle((0, y, w, y + 7), fill='#f0c860')
        cx, cy = w * .5, y + q * (.30 if i == 1 else .36)
        L = lambda p, wd=7, c=fg: d.line([(cx + a, cy + b) for a, b in p], fill=c, width=wd, joint='curve')
        if i == 0:                                                  # anchor
            L([(0, -36), (0, 38)], 10), L([(-24, -18), (24, -18)], 9), L([(-38, 12), (-28, 30), (0, 40), (28, 30), (38, 12)], 10)
            d.ellipse((cx - 11, cy - 50, cx + 11, cy - 30), outline=fg, width=7)
        elif i == 1:                                                # a handbag that has been to places
            d.rounded_rectangle((cx - 34, cy - 14, cx + 34, cy + 20), 8, fill=fg)
            d.arc((cx - 20, cy - 38, cx + 20, cy + 8), 180, 360, fill=fg, width=7)
            d.ellipse((cx - 7, cy - 18, cx + 7, cy - 4), fill=bg)
        elif i == 2:                                                # letter
            d.rectangle((cx - 42, cy - 28, cx + 42, cy + 28), outline=fg, width=7)
            L([(-42, -28), (0, 8), (42, -28)], 7)
        else:                                                       # sock, dripping
            d.polygon([(cx - 22, cy - 44), (cx + 8, cy - 44), (cx + 8, cy + 4), (cx + 40, cy + 18), (cx + 34, cy + 36), (cx - 22, cy + 30)], fill=fg)
            for a, b in ((-12, 46), (12, 52), (30, 46)):
                d.ellipse((cx + a - 4, cy + b - 9, cx + a + 4, cy + b + 2), fill='#dff0ff')
        n = len(t)
        for k, s in enumerate(t):
            f = art2d.fit(d, s, BIRDIE, w * .90, 66 if n == 1 else 42)
            d.text((w / 2, y + q * ((.82 if n == 1 else .62 + .25 * k))), s, font=f, fill=fg, anchor='mm')
    return im


def striker(K, u=560, open=False, w=76, power=60, chase=True):
    """the high striker: bell at y 128, the scale WET SOCK, POSTMAN, SOMEBODY'S AUNT, STEVEDORE, lamps that run up to the bell. Shut: the same outline under three sheets, a broad body, a round head
    (the bell and its sun, in a little sheet of its own) and a wide hat (the board with the name)"""
    x = X(u)
    zb = Z(128, -.15)
    if not open:
        g = G('foot')
        g.box(x - .95, x + .95, -.20, .6, 0, .22, paint(RED, .5, .5, .5))
        g.box(x - 1.0, x + 1.0, -.24, .64, 0, .07, paint('#5a2a28', .5, .5, .5))
        g.build()
        sheet_over(K, u - 32, u + 32, [(u - 32, 151), (u - 27, 144), (u - 9, 141), (u + 9, 141), (u + 27, 144), (u + 32, 151)],
                   [(u, 200, 24, 5, .13), (u - 20, 180, 4, 34, .05)], [(('THE BELL.', 'DO NOT', 'WAKE'), u, 172, 1.45)], d=-.34, back=.6, sag=.03, folds=5, hem=.2)
        g = G('bell posts')
        for f in (-1, 1):                                            # what carries the name, and what peeps out between the sheets
            g.tube([(x + f * .98, .22, zb - .7), (x + f * .98, .22, Z(92, .22))], .05, gilt(), 8)
        g.build()
        g = G('bell sheet')                                          # the round head: the bell and its sun
        ghost(g, x, .02, zb - .62, [(0, .74, .24), (.22, .86, .27), (.56, .90, .28), (.92, .78, .25), (1.20, .54, .20), (1.40, .26, .12), (1.46, .10, .08)], 9, .10, seed=4)
        for q, z, a in ((-.52, .60, .45), (.0, .78, .0), (.55, .58, -.45)):
            _peg(g, x + q, -.31, zb + z - .30, a, 1.25)
        g.build()
        sheet_over(K, u - 47, u + 47, [(u - 47, 82), (u - 38, 76), (u - 20, 72), (u, 70.5), (u + 20, 72), (u + 38, 76), (u + 47, 82)], d=-.16, back=.34, sag=.02, folds=7, hem=Z(103, -.16), amp=.055, seed=9, name='bell_hat')
        return
    g = G('striker')
    hw, z0, z1 = 1.02, .22, zb - .46
    g.box(x - 1.22, x + 1.22, -.24, .62, 0, .09, lum('#7a2430', .1))
    g.box(x - 1.12, x + 1.12, -.18, .6, .09, .22, lum(RED, .14))
    g.box(x - hw - .10, x + hw + .10, -.02, .16, .22, z1 + .06, gilt())
    g.box(x - hw, x + hw, -.05, 0, .24, z1 + .02, lum(NAVY, .14))
    th = z1 - .30                                                   # height of the painted scale
    card(_scale(), x + .19, .27 + th / 2, 1.50, th, y=-.062, glow=.42, name='card sharp')
    xt = x - .78                                                    # the track, its runner stopped at SOMEBODY'S AUNT
    g.box(xt - .10, xt + .10, -.08, -.05, .26, z1, lum('#1c2440', .05))
    for f in (-1, 1):
        g.box(xt + f * .075 - .014, xt + f * .075 + .014, -.10, -.05, .24, zb - .2, steel())
    g.box(xt - .075, xt + .075, -.14, -.08, z0 + th * .62, z0 + th * .62 + .13, lum(SUN, .5))
    g.box(xt - .10, x + .10, -.06, 0, zb - .24, zb - .20, steel())
    bx = x - .30                                                    # the bell above
    g.lathe([(0, -.20), (.10, -.19), (.27, -.10), (.31, -.03), (.32, .0), (.30, .0)], bx + .30, -.08, zb, lum('#f0b43c', .22, .22), 26, 'y')
    g.lathe([(0, -.25), (.045, -.24), (.05, -.19)], bx + .30, -.08, zb, lum(RED, .2), 12, 'y')
    p = [(math.cos(math.pi / 2 + i * TAU / 16) * (.92 if i % 2 == 0 else .52), math.sin(math.pi / 2 + i * TAU / 16) * (.92 if i % 2 == 0 else .52)) for i in range(16)]
    g.slab([(x + a, zb + b) for a, b in p], .10, .16, gilt())
    g.slab([(x + a * .9, zb + b * .9) for a, b in p], .06, .11, lum(RED, .22))
    for f in (-1, 1):
        g.tube([(x + f * .95, .40, .2), (x + f * .55, .3, z1 + .3)], .035, wood('#7a5a48', along='z'), 7)
    for f in (-1, 1):                                               # what carries the name
        g.tube([(x + f * .98, .22, z1 - .2), (x + f * .98, .22, Z(92, .22))], .05, gilt(), 8)
        _scroll(g, x + f * .98 - f * .18, .16, z1 + .42, .30, -f, .020)
    g.tube([(x + 1.18, -.30, .10), (x + .98, -.10, 1.10)], .020, wood('#c89058', along='z'), 7)       # the mallet
    g.lathe([(0, -.16), (.10, -.16), (.115, -.12), (.115, .12), (.10, .16), (0, .16)], x + 1.19, -.30, .14, wood('#8a5230'), 14, 'x')
    g.build()
    bulb_row(K, [[(x - hw - .05, -.06, .3), (x - hw - .05, -.06, z1 + .1), (x - .55, -.06, z1 + .3)], [(x + hw + .05, -.06, .3), (x + hw + .05, -.06, z1 + .1), (x + .55, -.06, z1 + .3)]], .20, 'striker', chase, period=.55)
    sign(K, 'HIGH STRIKER', u, 86, 3.1, .92, 'arch', '#b02a34', '#fff2d8', d=.10, size=.40, fit=.80, chase=False, power=power * .3, dz=-.07, glow=.6)
    if power:
        light('AREA', (x, -1.6, 2.7), power, '#ffcf90', 1.6, (math.radians(62), 0, 0), .5).visible_glossy = False
        light('POINT', (x, -.55, zb + .1), power * .25, '#ffc060', .12)
    K.glow(u, 128, 30, '#ffd070', .16)


@art2d.cached
def _river(w=900, h=420):
    """the view a tin duck has: a painted lake, reeds, a mill, a sun with a face"""
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.new('RGBA', (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        d.line((0, y, w, y), fill=art2d_mix('#7a5a9a', '#ffb070', min(1, y / (h * .52))))
    sx, sy = w * .70, h * .36
    for i in range(16):
        a = i * TAU / 16
        d.polygon([(sx + 52 * math.cos(a - .12), sy + 52 * math.sin(a - .12)), (sx + 92 * math.cos(a), sy + 92 * math.sin(a)), (sx + 52 * math.cos(a + .12), sy + 52 * math.sin(a + .12))], fill='#ffd45c')
    d.ellipse((sx - 48, sy - 48, sx + 48, sy + 48), fill='#ffe07a', outline='#d8842c', width=4)
    for f in (-1, 1):
        d.arc((sx + f * 18 - 9, sy - 16, sx + f * 18 + 9, sy), 180, 360, fill='#8a4a20', width=4)
    d.arc((sx - 20, sy - 6, sx + 20, sy + 24), 20, 160, fill='#8a4a20', width=4)
    r = random.Random(4)
    for x, s in ((90, 1.), (330, .7), (480, .55)):
        for k in range(5):
            q = 34 * s
            d.ellipse((x + k * q * .8 - q, 70 + 20 * s - (k % 2) * 16 - q * .6, x + k * q * .8 + q, 70 + 20 * s + q * .5), fill='#ffe6d0')
    d.polygon([(0, h * .50), (w * .2, h * .34), (w * .42, h * .50), (w * .6, h * .43), (w, h * .50), (w, h * .62), (0, h * .62)], fill='#5a8a6a')
    x, y = w * .22, h * .34                                         # the mill
    d.polygon([(x - 26, y + 60), (x + 26, y + 60), (x + 18, y - 24), (x - 18, y - 24)], fill='#f0e0c0')
    d.polygon([(x - 24, y - 22), (x + 24, y - 22), (x, y - 50)], fill='#b8362c')
    for i in range(4):
        a = .5 + i * TAU / 4
        d.line((x, y - 14, x + 62 * math.cos(a), y - 14 + 62 * math.sin(a)), fill='#6a3a28', width=7)
    d.rectangle((0, h * .58, w, h), fill='#3a86a0')
    for i in range(80):
        x, y = r.uniform(0, w), r.uniform(h * .60, h)
        d.arc((x, y, x + 46, y + 14), 200, 340, fill=r.choice(['#8ac8d0', '#2a6a88', '#ffc890']), width=4)
    return im.filter(ImageFilter.GaussianBlur(.6))


def art2d_mix(a, b, t):
    """colour between two hex colours as an RGB tuple"""
    q = hexmix(a, b, t)
    return tuple(int(q[i:i + 2], 16) for i in (1, 3, 5))


def _duck(c='#f2c83a', wing='#c8302e', cap=False):
    """tin duck, .46 m long, swims to the right; its middle stands at 0, 0, 0"""
    g = G('tin duck')
    m = lum(c, .22, .3)
    body = [(-.22, .10), (-.16, .02), (-.02, -.01), (.12, .01), (.17, .08), (.155, .15), (.18, .19), (.18, .27), (.14, .32), (.08, .32), (.04, .27), (.05, .19), (.02, .165), (-.10, .165), (-.18, .19), (-.25, .18)]
    g.slab(body, -.012, .012, m)
    g.slab([(.175, .235), (.265, .215), (.255, .25), (.18, .265)], -.016, .016, lum('#e8742a', .25))
    g.slab([(-.15, .13), (-.06, .055), (.05, .06), (.06, .125), (-.02, .145)], -.022, -.011, lum(wing, .22))
    g.lathe([(0, -.022), (.022, -.022), (.022, -.011)], .125, 0, .262, flat('#1c1418'), 10, 'y')
    g.lathe([(0, -.026), (.008, -.026), (.008, -.02)], .130, 0, .268, flat('#ffffff'), 6, 'y')
    if cap:
        g.slab([(.05, .315), (.17, .315), (.185, .36), (.04, .36)], -.03, .03, lum(CREAM, .3))
        g.box(.05, .17, -.034, .034, .312, .328, lum(NAVY, .2))
    g.box(-.02, .0, -.006, .012, -.22, .0, steel())
    return g


def _waves(g, x0, x1, y, z, m, n=None, a=.05, h=.3, ph=0.):
    n = n or max(3, round((x1 - x0) / .34))
    k = n * 6
    g.slab([(x0, z - h), (x1, z - h)] + [(x1 - (x1 - x0) * i / k, z + a * (1 - 2 * abs(math.sin((i / k * n + ph) * math.pi)))) for i in range(k + 1)], y, y + .02, m)


def ducks(K, u0=1130, u1=1340, open=False, top=64, power=95, chase=True, who='towna'):
    """tin duck gallery: two rows of ducks (y 146 and 160-172) that run in opposite directions, waves, a painted lake, cork guns. Shut: ducks nose to tail under MR. DUCKS"""
    um, w = (u0 + u1) / 2, (u1 - u0) / S
    if not open:
        _dead_base(K, u0 + 4, u1 - 4, '#3a7a5a')
        n = int((u1 - u0 - 26) / 17)
        b = []
        for i in range(n):
            q = u0 + 20 + i * 17
            b += [(q, 169, 7.2, 4.6, .20, 'ball'), (q + 4.6, 161, 3.4, 4.6, .20, 'ball'), (q + 8.2, 162, 1.7, 1.3, .17, 'ball')]
        sheet_over(K, u0, u1, [(u0, top + 44), (u0 + 26, top + 30), (um - 24, top + 20), (um, top + 2), (um + 24, top + 20), (u1 - 26, top + 30), (u1, top + 44)],
                   b + [(um, 195, (u1 - u0) / 2 - 8, 1.5, .13), (um, top + 24, 15, 15, .22, 'ball')], [('MR. DUCKS', um + 12, 137, 2.0)], amp=.045, breathe=(u0 + 52, 188), patch=(u1 - 26, 146), name='breath_ducks')
        return
    s = Stall(K, u0, u1, 2.0, '#2f7a5a', CREAM, '#3a5a6a', 3.36, power)
    g = s.g
    zc = Z(150, 1.98)
    card(_river(), s.xm, zc, w - .16, 2.3, y=1.985, glow=.50, name='card')
    g.box(s.x0 + .07, s.x1 - .07, .7, 1.98, .0, Z(181, .9), lum('#1e5a7a', .10))
    rows = ((172, 1.0, 1, .66, 1.0), (152.5, 1.55, -1, .72, .82))    # foot line, depth, direction, pitch, size
    for y, d, f, p, k in rows:
        z = Z(y, d)
        _waves(g, s.x0 + .07, s.x1 - .07, d - .10, z + .045, lum('#3a94b0' if f > 0 else '#5aaec0', .24), ph=.3, h=.42)
        _waves(g, s.x0 + .07, s.x1 - .07, d - .16, z - .05, lum('#246a90', .2), ph=.0, h=.42)
        g.tube([(s.x0 + .1, d + .03, z - .02), (s.x1 - .1, d + .03, z - .02)], .015, steel(), 6)
    for f in (-1, 1):                                               # painted reeds: here the ducks turn round
        for j, (y, d, *_) in enumerate(rows):
            e, z = (s.x0 + .07) if f < 0 else (s.x1 - .07), Z(y, d)
            for i in range(7):
                q, h_ = e - f * (.04 + .085 * i), (.62 - .045 * i + .10 * (i % 2)) * (1. if j == 0 else .8)
                g.slab([(q - .055, z - .35), (q + .055, z - .35), (q + .012 - f * .05, z + h_), (q - .012 - f * .05, z + h_)], d - .20 - .01 * (i % 2), d - .19 - .01 * (i % 2), lum(('#2f7a4a', '#4a9a58', '#276a50')[i % 3], .18))
                if i % 3 == 1:
                    g.tube([(q - f * .03, d - .22, z + h_ - .16), (q - f * .045, d - .22, z + h_ + .02)], .024, lum('#8a4a28', .16), 7)
    s.done()
    for j, (y, d, f, p, k) in enumerate(rows):
        z = Z(y, d)
        n = int((w + .4) / p) + 2
        a, L = s.x0 - .25, n * p
        cs = (('#f2c83a', RED), ('#f6f0e0', '#2f7aa0'), ('#e88a3c', '#fff0c8'), ('#7ac0a8', PLUM))
        obs = []
        for i in range(n):
            q = _duck(*cs[(i * 3 + j) % 4], cap=(i == 4 and not j)).build(at=[(0, d, z, 0 if f > 0 else math.pi, k)])[0]
            if f < 0:
                q.scale = (-k, k, k)
                q.rotation_euler = (0, 0, 0)
            obs.append(q)

        def pose(t, obs=obs, a=a, L=L, p=p, f=f, j=j, z=z):
            for i, o in enumerate(obs):
                x = a + (i * p + f * p * max(t, 0) / 6 * 1.) % L
                o.location.x = x
                o.location.z = z + .02 * math.sin((i * p + f * p * max(t, 0) / 6) / p * math.pi)
                o.hide_render = not s.x0 + .20 < x < s.x1 - .20
        # colours repeat after four ducks, the loop after one: the row looks endless because the eye follows the waves
        _same(obs)
        K.anim(f'ducks_{j}', (u0 + 4, u1 - 4, y - 13 * k - 2, y + 2), 6, 7 - 2 * j, pose)
    d, h = counter(K, u0 + 3, u1 - 3, 217, '#2f7a5a', style='diamonds')
    g = G('guns')
    for q, a in ((u0 + 46, .30), (um + 16, .24), (u1 - 40, .34)):     # cork guns on chains, corks
        x = X(q)
        g.tube([(x - .30, d + .20, h + .05), (x - .06, d + .26, h + .07)], [.045, .028], wood('#7a4426', grime=.1), 8)
        g.tube([(x - .08, d + .26, h + .075), (x + .34, d + .34, h + .10 + a * .2)], .016, steel(), 8)
        g.ball(x + .35, d + .342, h + .10 + a * .21, .02, lum('#d8a060', .2), 7)
        g.wire((x - .20, d + .2, h + .02), (x - .34, d - .10, h - .16), .08, .006, steel(), 8)
    for i in range(9):
        g.lathe([(.018, 0), (.022, .045), (0, .046)], X(um - 34) + .05 * (i % 5), d + .16 + .06 * (i // 5), h, lum('#d8a060', .16), 7)
    g.build()
    keeper(K, u1 - 30, .62, who, 12, name='keeper_ducks', hat='#2f7a5a', flip=True)
    zt = canopy(K, u0 - 4, u1 + 4, 129, '#2f7a5a', CREAM, rise=.42)
    ys = _on(zt, 1.1)
    sign(K, 'MR. DUCKS!', um, ys, w * .66, 1.1, 'arch', '#1e5a7a', name='ducks', sub='THEY DO NOT DUCK', d=-.12, size=.44, fit=.62, chase=chase, dz=.02)
    prizes(K, u0 + 5, um - w * .33 * S - 4, SY(zt, -.06) + 3, -.06, 'walrus', .72, n=1, hang=False)
    prizes(K, um + w * .33 * S + 4, u1 - 5, SY(zt, -.06) + 3, -.06, 'walrus', .72, n=1, hang=False, seed=2)
    q = _duck('#f2c83a', RED, True)                                  # the boss on the roof
    q.build(at=[(X(um) - .02, -.05, Z(ys - 14, -.05), 0, 2.3)])
    K.glow(um, 164, 100, '#ffd080', .10)


def _same(obs):
    """one mesh for all ducks of a row, so that a loop of one step has no jump"""
    for o in obs[1:]:
        if o.data is not obs[0].data and len(obs) > 1:
            o.data = obs[0].data


def _lemon(g, x, y, z, r, m=None, n=18, f=1):
    """a lemon that lies on its side"""
    prof = [(0, -1.42), (.12, -1.36), (.20, -1.18), (.52, -.92), (.86, -.50), (1., 0), (.88, .48), (.56, .88), (.24, 1.12), (.13, 1.26), (0, 1.30)]
    g.lathe([(a * r, b * r * f) for a, b in prof], x, y, z, m or lum('#f8d83a', .22, .45), n, 'x')


def lemon(K, u0=1034, u1=1108, open=False, top=66, power=60, chase=False, who='townc'):
    """lemon ice: a round kiosk with a lemon on its roof, LEMON ICE 10c painted over an old 5, a crusher, paper cones. Shut: one can see the lemon under the sheet"""
    um, w = (u0 + u1) / 2, (u1 - u0) / S
    if not open:
        _dead_base(K, u0 + 5, u1 - 5, '#d8a82c')
        sheet_over(K, u0, u1, [(u0, 122), (u0 + 9, 114), (um - 21, 99), (um - 12, 86), (um, 81), (um + 12, 86), (um + 21, 99), (u1 - 9, 114), (u1, 122)],
                   [(um, 98, 22, 12, .30, 'ball'), (um, 195, w * S / 2 - 6, 1.5, .12)], [(('LEMON ICE',), um, 146, 1.75)], sag=.04, folds=7, amp=.07)
        return
    s = Stall(K, u0, u1, 1.5, SUN, CREAM, '#e0b040', 3.55, power)
    g = s.g
    for j, y in enumerate((158, 174)):                               # shelves: cones, syrup, lemons
        z = Z(y, 1.2)
        g.box(s.x0 + .07, s.x1 - .07, 1.1, 1.5, z - .04, z, lum(CREAM, .2))
        for i in range(int(w / .24)):
            x = s.x0 + .24 + i * .24
            if j:
                _lemon(g, x, 1.25, z + .075, .075, n=10)
            else:
                g.lathe([(.012, 0), (.075, .21), (.08, .21), (0, .22)], x, 1.25, z, lum('#fff4e0', .25), 10)
                g.ball(x, 1.25, z + .235, .078, lum(('#fff0a0', ROSE, '#a8e4d0', '#fff0a0', '#c8a0e0')[i % 5], .34, .8), 10)
    s.done()
    d, h = counter(K, u0 + 3, u1 - 3, 217, '#e0a82c', '#fff2c8', style='stripes')
    g = G('ice')
    x = X(u0 + 19)                                                  # the heap
    for i, (a, q) in enumerate(((-.18, 0), (0, 0), (.18, 0), (-.09, .115), (.09, .115), (0, .23))):
        _lemon(g, x + a, d + .28, h + .07 + q, .066, n=12, f=1 if i % 2 else -1)
    x = X(um + 9)                                                   # the crusher with its wheel, and a glass tub of ice
    g.box(x - .16, x + .16, d + .2, d + .5, h, h + .30, lum(RED, .2))
    g.lathe([(.10, .30), (.20, .46), (.19, .46)], x, d + .35, h, chrome(), 16)
    g.ring(x + .20, d + .2, h + .24, .12, .145, d + .17, d + .19, steel(), 22)
    g.ball(x + .20, d + .15, h + .11, .025, lum(RED, .2), 8)
    g.build()
    card(hand((('ICE!', 1.),), 120, 60, ink=CREAM), x, h + .16, .26, .13, y=d + .19, glow=.4, name='card sharp')
    K.add_ambient('steam', um + 9, 186, w=8, h=6, rate=.6)
    keeper(K, um + 2, .85, who, 13, name='keeper_lemon', hat=SUN)
    zt = canopy(K, u0 - 6, u1 + 6, 127, SUN, CREAM, rise=.85, out=.95, n=9)
    hand_sign(K, (('LEMON ICE', 1.),), um, 141, 2.3, .46, -.66, '#f6e6a8', '#1f6a3c', '#c8302e', drop='#e0b850', frame=lum('#2f7a4a', .2))
    hand_sign(K, (('10c', 1.),), u1 - 12, 163, .92, .72, -.42, '#f6e6a8', RED, drop=None, old=('5', '#8a9a58'), rot=.06, pad=.20)
    g = G('big lemon')
    zr = Z(84, .3)
    g.lathe([(.30, -.75), (.30, -.62), (.10, -.52), (.10, -.44), (.24, -.36), (.26, -.30)], s.xm, .3, zr, gilt(), 22)
    _lemon(g, s.xm, .3, zr + .16, .50, lum('#f8d83a', .30, .5), 26)
    q = (s.xm + .62, .28, zr + .17)
    g.tube([q, (q[0] + .10, .28, q[2] + .10), (q[0] + .12, .28, q[2] + .26)], .024, lum('#6a5a2a', .14), 7)
    for f, l in ((-1, .52), (1, .60)):                              # two leaves
        e = (q[0] + .11, .26, q[2] + .18)
        P_ = [(e[0] + f * l * t, .26 - .1 * t, e[2] + l * (.62 * t - .35 * t * t) + o * .15 * math.sin(math.pi * t)) for t, o in ((0, 0), (.25, -1), (.55, -1), (.85, -1), (1, 0), (.8, 1), (.5, 1), (.25, 1))]
        g.poly(P_ if f > 0 else P_[::-1], lum('#4aa05a', .22))
    g.build()
    zv = Z(127, -.95) + .26
    bulb_row(K, [(X(u0 - 5), -1.0, zv + .03), (X(u1 + 5), -1.0, zv + .03)], .22, 'lemon', chase, (BULB, '#d8ffb0'))
    if power:
        light('AREA', (s.xm, -2.6, zr), power * .7, '#ffe0a0', 1.4, (math.radians(76), 0, 0), .5).visible_glossy = False
    K.glow(um, 160, 50, '#ffe080', .12)


def _walrus_waffle(g, x, y, z, s=1., m=None, dark_=None):
    """a waffle in the shape of a walrus, face to the front: round head, whisker pads, flippers; no tusks"""
    m, q = m or lum('#e0a04a', .22, .7), dark_ or lum('#a8641e', .12, .8)
    out = []
    for i in range(44):
        t = TAU * i / 44
        r = .46 + .07 * math.cos(2 * t) * -1 + (.10 if abs(math.sin(t) + .45) < .30 and abs(math.cos(t)) > .6 else 0) - (.05 if math.sin(t) > .9 else 0)
        out.append((x + s * r * .95 * math.cos(t), z + s * r * 1.06 * math.sin(t)))
    g.slab(out, y - .05 * s, y + .03 * s, m)
    g.slab([(x + (a - x) * 1.05, z + (b - z) * 1.05) for a, b in out], y - .02 * s, y + .035 * s, q)
    for i in range(-3, 4):                                          # the iron's grid
        a = i * .125 * s
        hh = math.sqrt(max(0, .40 ** 2 - (i * .125) ** 2)) * s
        if hh:
            g.box(x + a - .012 * s, x + a + .012 * s, y - .056 * s, y - .049 * s, z - hh, z + hh, q)
            g.box(x - hh, x + hh, y - .056 * s, y - .049 * s, z + a - .012 * s, z + a + .012 * s, q)
    for f in (-1, 1):
        g.ball(x + f * .12 * s, y - .06 * s, z - .10 * s, .135 * s, m, 14, .11 * s, .06 * s)
        g.ball(x + f * .14 * s, y - .07 * s, z + .13 * s, .035 * s, flat('#3a1c10', .3), 10, None, .02 * s)
        for k in range(3):
            g.tube([(x + f * .17 * s, y - .12 * s, z - (.07 + .035 * k) * s), (x + f * .36 * s, y - .12 * s, z - (.05 + .06 * k) * s)], .007 * s, flat('#5a2c14'), 4)
    g.ball(x, y - .10 * s, z - .02 * s, .055 * s, flat('#3a1c10', .3), 10, .035 * s, .03 * s)


def waffles(K, u0=60, u1=190, open=False, top=68, power=80, chase=True, who='townd'):
    """waffle stand: irons that steam, jars of syrup, a sign that is a waffle that is a walrus. Shut: WAFFLES"""
    um, w = (u0 + u1) / 2, (u1 - u0) / S
    if not open:
        _dead_base(K, u0 + 4, u1 - 4, '#a8502e')
        sheet_over(K, u0, u1, [(u0, 112), (u0 + 22, 102), (um - 20, 94), (um - 13, 72), (um, 67), (um + 13, 72), (um + 20, 94), (u1 - 22, 102), (u1, 112)],
                   [(um, 88, 17, 17, .16, 'ball'), (um, 195, w * S / 2 - 7, 1.5, .13), (u0 + 34, 186, 11, 8, .10, 'ball'), (u0 + 62, 186, 11, 8, .10, 'ball')],
                   [('WAFFLES', um + 6, 141, 2.0)], sag=.08, breathe=(u1 - 47, 178), name='breath_waffles')
        return
    s = Stall(K, u0, u1, 1.7, '#b0522c', CREAM, '#8a3c34', 3.65, power)
    g = s.g
    for i in range(int(w / .3) * 9):                                 # brown and cream tiles behind
        a, b = i % int(w / .3), i // int(w / .3)
        if (a + b) % 2:
            g.box(s.x0 + .08 + a * .3, s.x0 + .37 + a * .3, 1.685, 1.70, .8 + b * .3, 1.09 + b * .3, lum('#e8c088', .16))
    for j, y in enumerate((149, 165)):
        z = Z(y, 1.4)
        g.box(s.x0 + .07, s.x1 - .07, 1.28, 1.7, z - .04, z, lum('#e0a860', .14))
        cs = ('#8a3a14', '#c8302e', '#e8a42c', '#5a2430', '#d86a8a', '#f0e0b0', '#6a8a3a')
        for i in range(int(w / .27)):
            x = s.x0 + .22 + i * .27
            c = cs[(i * 3 + j) % 7]
            g.lathe([(.075, 0), (.08, .16), (.06, .19)], x, 1.45, z, lum(c, .30, .15), 12)
            g.lathe([(.066, .19), (.066, .23), (0, .235)], x, 1.45, z, lum(CREAM if i % 2 else RED, .2), 12)
    s.done()
    d, h = counter(K, u0 + 3, u1 - 3, 217, '#a8482c', style='scroll')
    g = G('irons')
    for i, q in enumerate((u0 + 26, u0 + 48)):                       # two irons, one open
        x = X(q)
        g.lathe([(.05, 0), (.16, .03), (.19, .06), (.19, .10), (.0, .105)], x, d + .32, h, iron(), 18)
        if i:
            g.lathe([(.0, -.02), (.17, -.02), (.19, 0), (.19, .04), (0, .05)], x, d + .50, h + .30, iron(), 18, 'y')
            _lem = lum('#e8b05a', .3, .8)
            g.lathe([(0, .108), (.165, .106), (.165, .125), (0, .13)], x, d + .32, h, _lem, 18)
        else:
            g.lathe([(.19, .11), (.18, .17), (0, .20)], x, d + .32, h, iron(), 18)
        g.tube([(x, d + .13, h + .10), (x, d - .06, h + .12)], .018, wood('#3a2018'), 7)
        K.add_ambient('steam', q, 184, w=10, h=8, rate=1.2)
    x = X(u1 - 34)                                                  # the walrus one has a glass bell to itself
    g.lathe([(.27, 0), (.27, .03), (0, .035)], x, d + .30, h, gilt(), 20)
    _walrus_waffle(g, x, d + .30, h + .27, .44)
    g.lathe([(.25, .03), (.25, .38), (.17, .50), (0, .55)], x, d + .30, h, glass('#e8f4f4', .16), 20)
    g.ball(x, d + .30, h + .57, .03, gilt(), 8)
    for k in range(5):
        g.lathe([(.12, 0), (.13, .025), (0, .03)], X(um + 9), d + .30, h + .03 * k, lum('#e8b05a', .2, .8), 14)
    g.build()
    keeper(K, um - 3, .85, who, 14, name='keeper_waffles', hat='#b0522c')
    zt = canopy(K, u0 - 4, u1 + 4, 124, '#b0522c', CREAM, rise=.42)
    hand_sign(K, ('WAFFLES!!!',), um, 137, 3.0, .50, -.74, '#5a2430', '#ffe2a0', RED, frame=gilt())
    hand_sign(K, ('TUSKS ARE', 'EXTRA'), u1 - 12, 157, .86, .42, -.42, CREAM, RED, NAVY, drop=None, rot=-.05)
    zs = Z(_on(zt, 1.05, -.10), -.10)
    p = _crest('scroll', w * .74, 1.05)
    g = G('gable')
    for e, y0, y1, m in ((.07, -.04, .10, gilt()), (0, -.07, -.03, lum('#7a2a34', .16))):
        g.slab([(X(um) + a * (1 + 2 * e / w), zs + b * (1 + 2 * e)) for a, b in p], y0, y1, m)
    _walrus_waffle(g, X(um), -.12, zs + .10, 1.28, lum('#eeb052', .34, .7))
    for f in (-1, 1):
        _scroll(g, X(um) + f * .82, -.10, zs - .16, .40, f, .026)
        _finial(g, um + f * (w * S / 2 - 5), SY(zt, 0) + 2, -.02, SUN)
    g.build()
    bulb_row(K, [(X(um) + a * .95, -.13, zs + b * .90) for a, b in p], .19, 'waffles', chase, closed=True)
    if power:
        light('AREA', (X(um), -1.4, zs - .2), power * .4, '#ffd49a', 1.6, (math.radians(84), 0, 0), .4).visible_glossy = False
    K.glow(um, 162, 70, '#ffbe70', .12)


def tabby(K, u, z, d=-.2, c='#e08a3a', c2='#a8521e', k=1.35, name=None):
    """ginger cat asleep on an edge z metres high, one paw and its tail hang over; with a name it breathes"""
    x, fr = X(u), []
    for i in range(3 if name else 1):
        with grab() as o:
            g, m, m2, b = G('cat'), lum(c, .06, .9), lum(c2, .06, .9), 1 + .07 * i
            P = lambda a, q, h: (x + a * k, d + q * k, z + h * k)
            g.ball(*P(.05, 0, .105 * b), .25 * k, m, 18, .115 * k * b, .13 * k)
            g.ball(*P(-.21, -.05, .085), .098 * k, m, 16, .082 * k, .09 * k)
            for f in (-1, 1):
                a, h = -.21 + f * .055, .135
                g.slab([(x + (a - .036) * k, z + h * k), (x + (a + .036) * k, z + h * k), (x + (a + f * .014) * k, z + (h + .085) * k)], d - .06 * k, d - .035 * k, m2)
                g.tube([P(-.21 + f * .04 - .020, -.139, .088), P(-.21 + f * .04, -.142, .076), P(-.21 + f * .04 + .020, -.139, .088)], .0065 * k, flat('#2a140c'), 4)
            g.ball(*P(-.21, -.142, .058), .013 * k, flat('#e87a7a'), 7)
            for a in (-.04, .05, .14, .22):                         # stripes over the back
                e = math.sqrt(max(0, 1 - ((a - .05) / .25) ** 2))
                g.tube([P(a, -.13 * e * math.sin(t), .107 * b + .117 * b * e * math.cos(t)) for t in (.1, .5, .9, 1.3)], .012 * k, m2, 5)
            g.tube([P(.26, -.05, .07), P(.33, -.12, .03), P(.345, -.15, -.10), P(.33, -.15, -.20 - .012 * i), P(.36, -.15, -.255 - .012 * i)], [.034 * k, .032 * k, .030 * k, .028 * k, .018 * k], m2, 8)
            g.tube([P(-.12, -.12, .03), P(-.115, -.16, -.03), P(-.115, -.16, -.10)], .026 * k, m, 7)
            g.build()
        fr.append(o)
    if name:
        def pose(i):
            for j, o in enumerate(fr):
                for e in o:
                    e.hide_render = j != max(i, 0)
        y = SY(z, d)
        K.anim(name, (u - 14 * k, u + 14 * k, y - 9 * k, y + 9 * k), 3, 2, pose, mode='pingpong', wait=[.3, .8])


# ---------------------------------------------------------------------------------------------- dodgems
CARS = ('#d0302c', '#2a72b8', '#f0b42c', '#2f9a6a', '#e86a9a', '#e8742a', '#7a4aa0', '#58b8c0')
PHONE = 'QUINN 5-0164'


def _super(hl, hw, e=.62, n=28):
    return [(hl * math.copysign(abs(math.cos(t)) ** e, math.cos(t)), hw * math.copysign(abs(math.sin(t)) ** e, math.sin(t))) for t in (TAU * i / n for i in range(n))]


def _loft(g, x, y, z, rings, m, f=1, cap=True):
    """body from rings [(height, half length, half width, shift in x)], bottom to top"""
    n = 28
    v = len(g.v)
    for h, hl, hw, sx in rings:
        g.v += [(x + f * (a + sx), y + b, z + h) for a, b in _super(hl, hw)]
    for j in range(len(rings) - 1):
        for i in range(n):
            q = (v + j * n + i, v + j * n + (i + 1) % n, v + (j + 1) * n + (i + 1) % n, v + (j + 1) * n + i)
            g.face(q if f > 0 else tuple(reversed(q)), m, True)
    if cap:
        t = v + (len(rings) - 1) * n
        g.face([t + i for i in (range(n) if f > 0 else reversed(range(n)))], m)


def dodgem(g, x, y, z=0., c=CARS[0], f=1, pole=None, number=1, sheet=False, label=True):
    """a dodgem car, 1.55 m long: x, y = its middle, f = 1 drives right; pole = height of the wire net; sheet = only the bumper looks out from under its dust sheet"""
    rub, m = flat('#26222c', .6), lum(c, .16, .14)
    _loft(g, x, y, z, [(.05, .70, .40, 0), (.12, .80, .47, 0), (.34, .80, .47, 0), (.38, .74, .42, 0)], rub, f)
    if label:                                                       # the same telephone number on every bumper
        card(hand(((PHONE, 1.),), 640, 116, ink='#fff2d0', font=NARROW, pad=.02), x, z + .235, 1.16, .21, y=y - .478, glow=.45, name='card sharp')
    if sheet:
        ghost(g, x, y, z + .32, [(.0, .82, .47), (.14, .76, .43), (.34, .68, .40), (.52, .50, .33), (.60, .32, .22), (.64, .20, .14)], 8, .05, seed=number, f=f)
        return
    _loft(g, x, y, z, [(.37, .73, .41, 0), (.46, .74, .42, 0), (.58, .70, .40, 0), (.64, .60, .34, 0)], m, f)
    _loft(g, x, y, z, [(.62, .36, .33, .30), (.72, .30, .29, .30), (.78, .20, .20, .28)], m, f)       # bonnet
    g.box(x - f * .10 - .22, x - f * .10 + .22, y - .28, y + .28, z + .60, z + .66, flat('#3a1c24', .7))
    g.slab([(x - f * .40 + a, z + b) for a, b in ((-.09, .62), (.09, .62), (.05, 1.02), (-.07, 1.02))], y - .30, y + .30, lum(CREAM, .14, .5))
    g.ring(x + f * .10, y, z + .86, .09, .115, y - .012, y + .012, flat('#1c1a20', .4), 16)
    g.tube([(x + f * .10, y, z + .86), (x + f * .26, y, z + .72)], .016, steel(), 6)
    g.box(x - .70, x + .70, y - .432, y - .425, z + .47, z + .50, gilt())
    g.lathe([(0, -.03), (.11, -.028), (.12, 0)], x + f * .28, y - .425, z + .545, lum(CREAM, .24), 18, 'y')
    text(str(number), x + f * .28, z + .545, .13, lum('#8a1c24', .1), BIRDIE, y=y - .462, ext=.003, bev=0, name='t sharp')
    g.ball(x + f * .60, y - .22, z + .60, .065, emit('#ffe8b0', 4, 2.4), 10)
    if pole:
        px = x - f * .66
        g.tube([(px, y, z + .36), (px, y, pole - .18)], .017, chrome(), 8)
        g.tube([(px, y, pole - .20), (px - f * .06, y, pole - .06), (px - f * .16, y, pole - .01)], .013, brass(), 6)
        g.poly([(px, y, z + 1.55), (px, y, z + 1.32), (px - f * .30, y + .02, z + 1.43)], lum(c, .2, .9))


def dodgems(K, u0=1470, u1=1740, open=False, top=62, power=120, chase=True, who='townb', cat=True, sparks=True):
    """dodgem hall: DODGEMS y 130-148 over an open front, eight cars in eight colours, a telephone number on every bumper, sparks on the wire net.
    Shut: eight little ghosts in a dark hall and a cat asleep on the sign"""
    um, w = (u0 + u1) / 2, (u1 - u0) / S
    a, b, zc, deep = X(u0), X(u1), 2.24, 3.7
    net = lambda y: zc - .325 * max(y, 0.)                          # falls to the back exactly as the view does, so no roof shows over the board
    k_ = (lambda c, k=.14, r=.5: lum(c, k, r)) if open else (lambda c, k=.14, r=.5: paint(c, .5, .55, .5))
    g = G('dodgem hall')
    g.box(a, b, -.12, deep, 0, .12, paint('#3a4a5c', .22, .5, .5, metal=.6) if open else paint('#4a5264', .4, .6, .6, metal=.4))
    g.box(a - .05, b + .05, -.20, -.12, 0, .16, k_('#7a2430'))
    n = int(w / .30)
    for i in range(n):
        g.box(a + w * i / n, a + w * (i + .5) / n, -.212, -.20, .02, .13, k_(CREAM))
    g.box(a, b, deep, deep + .1, 0, net(deep) + .05, k_('#34507a', .10))
    for x in (a - .06, b - .06):
        g.prism([(-.05, 0), (deep, 0), (deep, net(deep) + .06), (-.05, zc + .08)], x, x + .12, k_('#2a3a60', .06))
    g.prism([(-.05, zc + .07), (deep, net(deep) + .05), (deep, net(deep) + .09), (-.05, zc + .11)], a, b, flat('#2c2838'))
    for i in range(int(w / .42)):                                   # the wire net
        x = a + .2 + i * .42
        g.tube([(x, 0, zc), (x, deep, net(deep))], .007, steel(), 4)
    for i in range(7):
        g.box(a, b, .3 + i * .5, .312 + i * .5, net(.3 + i * .5) - .014, net(.3 + i * .5) - .002, steel())
    m = 5                                                           # back wall: mirrors between painted panels
    for i in range(m):
        x = a + w * (i + .5) / m
        q = w / m * .36
        g.box(x - q - .06, x + q + .06, deep - .04, deep, .24, 1.12, gilt(.12 if open else 0.))
        g.box(x - q, x + q, deep - .05, deep - .035, 0.29, 1.07, paint('#dfeaf4', .04, .02, .25, metal=1.) if i % 2 == 0 else k_(('#c8302e', '#e0a23a')[i // 2 % 2], .2))
        if i == 1:
            hand_sign(K, (('BENT IT?', 1.), ('QUINN GARAGE', .9), ('5-0164', 1.1)), U(x), SY(.68, deep), q * 2 - .10, .74, deep - .055, None, glow=.45 if open else .10)
        elif i % 2:
            sg = [(x + math.cos(math.pi / 2 + j * TAU / 10) * (.34 if j % 2 == 0 else .15), .68 + math.sin(math.pi / 2 + j * TAU / 10) * (.34 if j % 2 == 0 else .15)) for j in range(10)]
            g.slab(sg, deep - .075, deep - .05, k_(CREAM, .3))
    for x in (a, b):                                                # columns
        g.lathe([(.16, 0), (.16, .14), (.10, .20), (.09, 2.5), (.15, 2.62), (.15, 2.7)], x, -.12, .0, k_(CREAM, .16), 16)
        for i in range(9):
            g.lathe([(.105, 0), (.105, .12)], x, -.12, .32 + i * .25, k_(RED, .16), 16)
    # the big front board: an arch with rays
    zs, R0 = Z(152, -.10), w / 2
    zp = Z(126, -.10)
    hh = Z(top + 4, -.10) - zp
    arc = [(X(um) + (R0 + .02) * math.cos(t), zp + hh * math.sin(t)) for t in (math.pi * i / 36 for i in range(37))]
    g.slab([(a - .02, zs), (b + .02, zs)] + arc, -.10, .02, k_('#a8242e', .15))
    nr = 18
    for i in range(nr):
        t0, t1 = math.pi * i / nr, math.pi * (i + .5) / nr
        p = lambda t, s: (X(um) + (R0 - .22) * s * math.cos(t), zp + .06 + (hh - .24) * s * math.sin(t))
        g.slab([p(t0, .30), p(t0, 1.), p(t1, 1.), p(t1, .30)], -.118, -.10, k_('#f0c050' if i % 2 == 0 else CREAM, .20))
    g.slab([(X(um) + .62 * math.cos(t) * 1.3, zp + .05 + .62 * math.sin(t)) for t in (math.pi * i / 16 for i in range(17))], -.16, -.10, k_('#2a72b8', .2))
    g.tube([(x, -.12, z) for x, z in arc], .045, gilt(.16 if open else .0), 8)
    g.box(a - .06, b + .06, -.17, -.10, zp - .02, zp + .05, gilt(.16 if open else .0))
    g.box(a - .06, b + .06, -.17, -.10, zs - .03, zs + .03, gilt(.16 if open else .0))
    g.build()
    zl, h = Z(139, -.16), .56
    text('DODGEMS', X(um) + .04, zl - .04, h, flat('#3a0f18'), BIRDIE, y=-.125, ext=.006, bev=0., width=w * .62)
    text('DODGEMS', X(um), zl, h, lum(CREAM, .6) if open else paint(CREAM, .5, .5, .4), BIRDIE, y=-.20, ext=.05, bev=.01, width=w * .62)
    hand_sign(K, (('8 CARS!', 1.), ('0 BRAKES!', 1.)), um, 119.5, 1.25, .46, -.17, None, glow=.4 if open else .02)
    for f in (-1, 1):
        hand_sign(K, (('BUMP', 1), ('GENTLY!', 1.)) if f < 0 else (('BUMP', 1), ('HARDER!!', 1.)), um + f * w * S * .41, 139, 1.05, .46, -.14, '#2a72b8', glow=.35 if open else .02, frame=None if open else paint(GOLD, .5))
    gc = G('dodgem cars')
    r = _seed(u0)
    row = w / 4
    for i in range(8):
        j, k = divmod(i, 4)
        f = 1 if (i * 5) % 3 else -1
        x = a + row * (k + (.42 if j == 0 else .66)) + r.uniform(-.06, .06)
        dodgem(gc, x, .72 + j * 1.45 + .12 * (k % 2), .12, CARS[(i * 3) % 8], f, net(.72 + j * 1.45 + .12 * (k % 2)), i + 1, sheet=not open, label=j == 0 or open)
        if open and i in (1, 6):
            person(('towna', 'townc')[i % 2], x - f * .10, .80 + j * 1.45 + .12 * (k % 2), -.30, 'idle', 0, flip=f < 0, dress=31 + i, glow=.4)
    gc.build()
    if not open:
        if cat:
            tabby(K, um + 36, zl + h * .5, -.22, name='dodgem_cat')
        if power:
            light('AREA', (X(um), 1.4, zc - .1), power * .22, '#a8a0e0', w * .8, (math.radians(20), 0, 0), 1.5)
        return
    bulb_row(K, [[(x * 1. , -.16, z - .11) for x, z in arc[1:-1]], [(a + .1, -.20, zp + .015), (b - .1, -.20, zp + .015)], [(a + .1, -.20, zs), (b - .1, -.20, zs)]], .24, 'dodgems', chase, (BULB, BULB, '#ffb0b8'))
    keeper(K, u0 + 14, .10, who, 15, z=.12, name='keeper_dodgems', hat='#2a72b8')
    light('AREA', (X(um), 1.7, zc - .06), power, '#ffd8b0', w * .85, (math.radians(14), 0, 0), 2.2)
    q = light('AREA', (X(um), -1.0, Z(150, -1.)), power * .7, '#ffbe88', w * .8, (math.radians(-12), 0, 0), .4)
    q.visible_glossy = False
    q = light('AREA', (X(um), -2.2, zp + .2), power * .7, '#ffd49a', w * .8, (math.radians(90), 0, 0), .6)
    q.visible_glossy = False
    if sparks:
        for i, (q, y) in enumerate(((u0 + 78, 0), (u1 - 66, 0))):
            zz = net(.55) - .02
            sets = []
            for t in range(3):
                with grab() as o:
                    g = G('sparks noink')
                    rr = random.Random(i * 9 + t)
                    x, dd = X(q), .55
                    for k in range(9 if t else 6):
                        an, l = rr.uniform(math.pi * .95, TAU * 1.02), rr.uniform(.10, .34)
                        g.tube([(x + .05 * math.cos(an), dd, zz + .05 * math.sin(an)), (x + l * math.cos(an), dd - .02, zz - .02 + l * math.sin(an) - .06)], [.012, .003], emit('#bfe4ff', 12, 5), 4)
                    g.ball(x, dd, zz - .02, .035 + .02 * t, emit('#ffffff', 12, 5), 8)
                    g.build()
                    light('POINT', (x, dd - .1, zz - .15), 16, '#a8d0ff', .05)
                sets.append(o)

            def pose(t, sets=sets):
                for k, o in enumerate(sets):
                    for e in o:
                        e.hide_render = k != t - 1
            K.anim(f'spark_{i}', (q - 24, q + 24, SY(zz, .55) - 8, SY(zz, .55) + 30), 4, 14, pose, wait=[1.5 + i, 6])
            K.add_ambient('sparks', q, SY(zz, .55) + 2, w=6, h=4, rate=.5)
    K.glow(um, 180, 130, '#ffc080', .08)


# ---------------------------------------------------------------------------------------------- taffy
def _puller(K, u, z, d, name='taffy_arms', s=1.):
    """the pulling machine: two arms wind a rope of taffy over a hook, eight poses"""
    x = X(u)
    g = G('puller')
    g.box(x - .34 * s, x + .34 * s, d + .05, d + .55, 0, z - .42 * s, lum(MINT, .14))
    g.box(x - .36 * s, x + .36 * s, d + .12, d + .45, z - .42 * s, z + .46 * s, lum(CREAM, .18))
    g.box(x - .30 * s, x + .30 * s, d + .105, d + .12, z - .36 * s, z + .40 * s, lum('#1f6a70', .16))
    g.lathe([(0, -.03), (.06, -.03), (.07, 0)], x, d + .10, z, brass(), 14, 'y')
    g.build()
    fr = []
    for i in range(8):
        t = TAU * i / 8
        with grab() as o:
            g = G('taffy')
            P = []
            for k, (q, r) in enumerate(((t, .30), (-t + 2.2, .22))):
                p = (x + r * s * math.cos(q), d - .04 - .06 * k, z + r * s * math.sin(q))
                g.tube([(x, p[1] + .05, z), (p[0], p[1] + .05, p[2])], .034 * s, lum(SUN, .3), 7)
                g.tube([(p[0], d + .06, p[2]), (p[0], d - .16, p[2])], .020 * s, chrome(), 7)
                P.append(p)
            hx, hz = x, z + .36 * s
            g.tube([(hx, d + .1, hz), (hx, d - .16, hz)], .022, chrome(), 7)
            for off, c in ((0, '#f8a8b8'), (.045, '#fff0e8'), (-.045, '#f07a94')):
                q = []
                for A, B in (((hx, d - .07, hz), P[0]), (P[0], P[1]), (P[1], (hx, d - .07, hz))):
                    A, B = Vector(A), Vector(B)
                    for k in range(6):
                        v = A.lerp(B, k / 6)
                        q.append((v.x + off, v.y - abs(off) * .2, v.z - .10 * s * math.sin(math.pi * k / 6) + off * .5))
                g.tube(q + [q[0]], [.040 * s - .014 * s * math.sin(math.pi * (k % 6) / 6) for k in range(len(q) + 1)], lum(c, .30, .3), 7)
            g.build()
        fr.append(o)

    def pose(i):
        for k, o in enumerate(fr):
            for e in o:
                e.hide_render = k != max(i, 0)
    y = SY(z, d)
    K.anim(name, (u - 13 * s, u + 13 * s, y - 14 * s, y + 13 * s), 8, 8, pose)


def _wrapped(g, x, y, z, r, c=ROSE, rot=0.):
    """one giant taffy in twisted paper"""
    m, m2 = lum(c, .26, .35), lum(CREAM, .26, .35)
    v = len(g.v)
    for k in range(6):
        g.lathe([(r * .60 * math.sin(math.pi * (.14 + .72 * q)), -r + 2 * r * q) for q in (k / 6, (k + .5) / 6, (k + 1) / 6)], 0, 0, 0, m if k % 2 else m2, 18, 'x')
    for f in (-1, 1):
        for i in range(8):
            a0, a1 = TAU * i / 8, TAU * (i + 1) / 8
            g.poly([(f * r * .97, .1 * r * math.cos(a0), .1 * r * math.sin(a0)), (f * r * 1.6, .5 * r * math.cos(a0), .5 * r * math.sin(a0)),
                    (f * r * 1.52, .42 * r * math.cos((a0 + a1) / 2), .42 * r * math.sin((a0 + a1) / 2)), (f * r * 1.6, .5 * r * math.cos(a1), .5 * r * math.sin(a1)), (f * r * .97, .1 * r * math.cos(a1), .1 * r * math.sin(a1))], m if i % 2 else m2)
    c_, s_ = math.cos(rot), math.sin(rot)
    g.v[v:] = [(x + a * c_ - q * s_, y + b, z + a * s_ + q * c_) for a, b, q in g.v[v:]]


def taffy(K, u0=690, u1=850, open=False, door=760, top=70, power=70, chase=True, who='towna'):
    """Strand's Taffy Kitchen: STRAND'S TAFFY y 128-146, its real door at `door`, jars in the left window, the pulling machine in the right one.
    Shut: sheets over the windows, a light behind the door, for somebody lives here"""
    um, w = (u0 + u1) / 2, (u1 - u0) / S
    k_ = (lambda c, k=.12, r=.55: lum(c, k, r)) if open else (lambda c, k=.12, r=.55: paint(c, .5, .5, .5))
    f = Face(u0, u1, top + 44, k_('#d8909a', .10), trim=k_(CREAM), frame='#f4e8d0', name='taffy')
    f.door(door, 1.0, 2.05, 'glass', '#2f7a72', lit=True, glow='#ffc890', sign=None)
    L, Rr = (u0 + 9, door - 24), (door + 24, u1 - 8)
    s1 = f.shop(L[0], L[1], 155, 199, frame='#f4e8d0', depth=1.7, wall='#e8c0a0', headroom=.1)
    s2 = f.shop(Rr[0], Rr[1], 153, 200, frame='#f4e8d0', depth=1.9, wall='#c8dcd0', headroom=.1)
    g = f.g
    if open:
        for s in (s1, s2):
            s.lamps(power, '#ffd6a8', 1, .8)
            s.fill(power * .3)
        cs = (ROSE, '#f8e0a0', '#a8d8c0', RED, '#f6f0e4', '#c890c0', SUN)
        for j, z in enumerate((.62, 1.12, 1.62)):                    # taffy by colour, in jars
            dd = .55 + .22 * j
            g.box(s1.x0 + .1, s1.x1 - .1, dd - .12, dd + .14, z - .03, z, k_('#c88a5a'))
            for i in range(int((s1.x1 - s1.x0 - .3) / .23)):
                x = s1.x0 + .28 + i * .23
                g.lathe([(.085, 0), (.09, .17), (.07, .21)], x, dd, z, glass('#f0f8f8', .15, .03, 0.), 12)
                g.lathe([(0, .005), (.078, .01), (.080, .16), (0, .18)], x, dd, z, lum(cs[(i + j * 3) % 7], .3), 10)
                g.lathe([(.075, .21), (.075, .24), (0, .25)], x, dd, z, lum(cs[(i + j * 3 + 2) % 7], .2), 12)
        _puller(K, Rr[0] + 18, 1.24, .72, s=1.35)
        living('keeper_taffy', who, X(Rr[1] - 13), 1.0, 0, 'talk', dress=16, flip=True, glow=.42, wait=[2, 6], clip=(Rr[0] + 1, Rr[1] - 1, 154, 199))
        g.box(X(Rr[0]), X(Rr[1]), .42, .62, .50, .62, k_(CREAM))
    else:
        for s in (s1, s2):
            s.lamps(power * .25, '#ffb070', 1, .8)
    for a_, b_ in ((u0, door - 18), (door + 18, u1)):
        g.box(X(a_), X(b_), -.06, 0, 0, .40, k_('#8a4a5a'))
        g.box(X(a_), X(b_), -.08, 0, .40, .45, k_(CREAM))
    for i in range(int(w / .5)):                                    # boards, and the pilasters between them
        x = X(u0) + .25 + i * .5
        g.box(x, x + .02, -.006, .002, Z(126, 0), Z(top + 46), flat('#a8606c'))
    for u in (u0 + 3, door - 21, door + 21, u1 - 3):
        g.box(X(u) - .07, X(u) + .07, -.05, .0, 0, Z(151), k_(CREAM))
        g.box(X(u) - .10, X(u) + .10, -.08, .0, Z(151) - .10, Z(151), gilt(.14 if open else 0.))
    f.done()
    g = G('taffy gable')                                            # stepped seaside gable
    q = [(-w / 2, 0), (w / 2, 0), (w / 2, .28), (w * .40, .34), (w * .36, .62), (w * .22, .78), (w * .17, 1.18), (w * .06, 1.36), (0, 1.40), (-w * .06, 1.36), (-w * .17, 1.18), (-w * .22, .78), (-w * .36, .62), (-w * .40, .34), (-w / 2, .28)]
    z0 = Z(top + 44)
    g.slab([(X(um) + a, z0 - .02 + b) for a, b in q], -.02, .10, k_('#d8909a', .10))
    g.tube([(X(um) + a, -.03, z0 + b) for a, b in q[2:] + []], .05, k_(CREAM, .16), 8)
    if open:
        bulb_row(K, [(X(um) + a * .985, -.10, z0 + b) for a, b in q[2:]], .24, chase=False, c=(BULB, '#ffb8c0'))
        _wrapped(g, X(um), -.24, z0 + .62, .52, '#e8607c', .25)
        for f_ in (-1, 1):
            _scroll(g, X(um) + f_ * 1.05, -.08, z0 + .28, .34, f_, .024)
    g.build()
    if not open:
        sf = sheet_over(K, um - 36, um + 36, [(um - 36, 98), (um - 20, 92), (um, 80), (um + 20, 92), (um + 36, 98)], [(um, 97, 19, 9, .22, 'ball'), (um - 25, 97, 6, 6, .14, 'ball'), (um + 25, 97, 6, 6, .14, 'ball')],
                        [], d=-.12, back=-.02, hem=Z(116, -.12), folds=8, amp=.05, sag=.05)
        sheet_over(K, L[0] - 4, L[1] + 3, [(L[0] - 4, 153), (L[1] + 3, 153)], [((L[0] + L[1]) / 2, 201, 14, 2, .10)], [(('JARS',), (L[0] + L[1]) / 2, 178, .80)], d=-.12, back=-.06, hem=.34, folds=4, amp=.045, sag=.02)
        sheet_over(K, Rr[0] - 3, Rr[1] + 4, [(Rr[0] - 3, 151), (Rr[1] + 4, 151)], [(Rr[0] + 17, 176, 9, 8, .14, 'ball')], [(('ARMS.', 'RESTING'), (Rr[0] + Rr[1]) / 2 + 2, 190, 1.25)], d=-.12, back=-.06, hem=.30, folds=7, amp=.045, sag=.02)
    sign(K, "STRAND'S TAFFY", um, 137, w * .95, .72, 'ticket', '#8a2a48', '#fff0d8' if open else '#f0dcc0', name='taffy', d=-.10, size=.52, fit=.84, chase=chase, on=open, glow=.55 if open else .04, power=24 if open else 0)
    hand_sign(K, ('KNOCK.', "WE'RE IN."), door, 172, .66, .38, .02, CREAM, NAVY, drop=None, frame=paint(CREAM), glow=.3)
    if open:
        light('AREA', (X(um), -1.2, Z(122, -1.2)), power * .8, '#ffc48a', w * .7, (math.radians(-10), 0, 0), .4).visible_glossy = False
        light('AREA', (X(um), -1.8, z0 + .3), power * .5, '#ffcfa0', w * .6, (math.radians(90), 0, 0), .4).visible_glossy = False
        for u in (L[0] + 17, Rr[0] + 26):
            canopy(K, u - 24 if u < door else Rr[0] - 3, L[1] + 2 if u < door else Rr[1] + 5, 158, '#e8607c', CREAM, .22, .42, .15, glow=.14)
    K.glow(door, 184, 34, '#ffc070', .14 if open else .10)


# ---------------------------------------------------------------------------------------------- what stands between
def beach_hut(K, u=1000, open=False, w=55, power=30):
    """low hut over the ladder to the beach: BEACH y 134-146, a door 36 units wide, spades, a lifebelt. Same in both conditions, its lantern burns when open"""
    hw = w / 2
    m1, m2 = (lum('#4a90b4', .08), lum(CREAM, .10)) if open else (paint('#4a90b4', .5, .6, .5), paint(CREAM, .5, .6, .5))
    f = Face(u - hw, u + hw, 126, m2, trim=m1, frame='#f4ead6', name='hut')
    g = f.g
    f.door(u, 1.0, 2.1, 'plank', '#2f6a8a', transom=0, lit=False)
    a, b = X(u - hw), X(u + hw)
    for i in range(12):
        x = a + (b - a) * i / 12
        if i % 2 == 0 and not (X(u) - .62 < x + .08 and x < X(u) + .62):
            g.box(x + .01, x + (b - a) / 12, -.014, 0, 0, Z(147), m1)
    f.done()
    g = G('hut roof')
    z = Z(126)
    g.prism([(-.36, z - .02), (1.5, z + .70), (1.5, z + .76), (-.36, z + .06)], a - .12, b + .12, paint('#8a4a40', .6, .3, .4))
    for i in range(5):                                               # tar paper in laps, held by laths
        y, h = -.30 + i * .40, z + .085 + i * .40 * .387
        g.box(a - .13, b + .13, y, y + .06, h - .03, h + .006, paint('#5e2f2c', .6, .3, .3))
    g.box(a - .14, b + .14, -.40, -.35, z - .07, z + .09, m1)
    x = X(u - hw + 4)
    g.ring(x - .02, -.06, 1.25, .13, .23, -.09, -.03, lum('#f2ead8', .1), 26)       # lifebelt, half on the hut
    for k in range(4):
        t = k * TAU / 4 + .4
        g.ring(x - .02, -.06, 1.25, .125, .235, -.095, -.025, lum(RED, .1), 6, t, t + .5)
    x = X(u + hw - 3)
    for i, c in enumerate((RED, SUN)):                               # spades
        g.tube([(x + .10 * i, -.14, .22), (x + .02 + .10 * i, -.04, .92)], .013, wood('#c89058', along='z'), 6)
        g.slab([(x - .06 + .10 * i, .0), (x + .06 + .10 * i, .0), (x + .07 + .10 * i, .24), (x - .07 + .10 * i, .24)], -.17 - .02 * i, -.155 - .02 * i, paint(c, .3))
    lx = X(u + hw - 6)
    g.tube([(lx, 0, 2.2), (lx, -.22, 2.26), (lx, -.22, 2.16)], .012, iron(), 6)
    g.lathe([(.06, 0), (.075, .02), (.075, .15), (.03, .21), (0, .22)], lx, -.22, 1.94, emit('#ffc870', 6, 2.8) if open else glass(), 12)
    g.build()
    if open and power:
        light('POINT', (lx, -.40, 1.95), power, '#ffc070', .08)
        K.glow(U(lx), 162, 26, '#ffc070', .14)
    hand_sign(K, ('BEACH',), u, 140, 1.62, .42, -.40, '#2f6a8a', CREAM, glow=.4 if open else .08, drop=None, frame=m2)
    hand_sign(K, ('MIND YOUR', 'HEAD!'), u, 168, .80, .36, -.02, CREAM, NAVY, drop=None, frame=m1, glow=.25 if open else .05, rot=-.03)


def service_pole(K, u=650, open=False, top=20, to=((590, 84), (696, 106))):
    """the pole that feeds the third stretch: crossarm, insulators, a transformer like a dustbin; its cables end at the places `to` = ((u, y), (u, y)), left and right"""
    g = G('service pole')
    x, z1 = X(u), Z(top, .1)
    g.tube([(x, .1, 0), (x, .1, z1)], [.12, .085], wood('#6a5048', along='z', grime=.6), 10)
    for z, l in ((z1 - .35, .85), (z1 - .85, .60)):
        g.box(x - l, x + l, .0, .10, z - .05, z + .05, wood('#7a5a4c'))
        for k in (-1, -.5, .5, 1):
            g.lathe([(.02, 0), (.045, .03), (.03, .07), (.045, .10), (0, .14)], x + k * l * .92, .05, z + .05, glass('#7ad0c0', .3), 10)
    g.lathe([(.0, 0), (.20, .01), (.22, .06), (.22, .58), (.24, .60), (.10, .68), (0, .70)], x + .32, .02, z1 - 2.1, galv(), 18)
    g.tube([(x + .06, -.03, 0), (x + .06, -.03, z1 - 1.6)], .03, steel(), 7)
    for z in (1.2, 2.2, 3.2):
        g.box(x - .13, x + .13, -.045, .02, z, z + .03, steel())
    for f in (-1, 1):
        for k in (.46, .92):
            q = to[(f + 1) // 2] if to else None
            if q:
                g.wire((x + f * k * .85, .05, z1 - .18), (X(q[0]) + f * .15 * k, .1, Z(q[1], .1)), .06 * abs(X(q[0]) - x) + .1, .012, rubber(), 14)
    for i in range(6):
        g.box(x - .17 + .30 * (i % 2), x + .02 + .02 * (i % 2) + .17 * (i % 2), -.02, .02, 2.5 + i * .3, 2.52 + i * .3, iron())
    if open:
        g.ball(x - .30, -.10, z1 - 1.2, .055, emit('#ffd080', 8, 3), 10)
    g.build()
    hand_sign(K, ('NOT A', 'LADDER!'), u + 1, 150, .70, .42, -.10, SUN, '#3a1420', '#a82028', drop=None, rot=.05, glow=.3 if open else .04, frame=paint('#3a1420'))


def porch(K, u0=-10, u1=58, open=False, top=60, power=60):
    """glass porch of the carousel hall at the west end: iron arch, coloured panes, a horse one can just make out behind them"""
    a, b, xm = X(u0), X(u1), X((u0 + u1) / 2)
    um = (u0 + u1) / 2
    w, ir = b - a, paint('#2f6a5e', .45, .5, .5, under='#8a4a34')
    g = G('porch')
    zs = Z(118)
    rw = roomwall('#d89a5a', '#ffb860', 1.0 if open else .22, 0., 4.)
    g.box(a, b, 1.8, 1.9, 0, zs - .45, rw)
    g.slab([(a, zs - .70), (b, zs - .70), (b, zs)] + [(xm + w / 2 * math.cos(math.pi * i / 24), zs + 1.32 * math.sin(math.pi * i / 24)) for i in range(1, 24)] + [(a, zs)], .30, .34, rw)
    g.box(a, b, 0, 1.8, -.02, .02, wood('#6a4a3c'))
    horse(g, xm + .15, 1.0, 1.0, .95, '#f0c860' if open else '#b89a70')
    n = 4
    for i in range(n + 1):
        x = a + w * i / n
        g.box(x - .04, x + .04, -.06, .06, 0, zs + .02, ir)
    for z in (.55, 1.55, zs):
        g.box(a, b, -.05, .05, z - .04, z + .04, ir)
    g.box(a, b, -.03, .02, 0, .52, paint('#8a3a34', .5, .5, .5))
    g.quad(a, b, .55, zs, .0, glass('#d8e8e4', .16, .06, .4))
    cs = ('#e86a4a', '#e8b43a', '#4aa0a8', '#c85a8a')
    for i in range(n):                                              # coloured top lights
        x = a + w * i / n
        g.quad(x + .04, x + w / n - .04, zs - .52, zs - .04, -.012, glass(cs[i], .1, .05, .1))
    g.box(a, b, -.05, .05, zs - .57, zs - .53, ir)
    for k in range(9):                                              # fan over it
        t = math.pi * k / 8
        g.tube([(xm, 0, zs), (xm + w / 2 * math.cos(t), 0, zs + 1.35 * math.sin(t))], .022, ir, 6)
    g.tube([(xm + w / 2 * math.cos(math.pi * i / 24), 0, zs + 1.35 * math.sin(math.pi * i / 24)) for i in range(25)], .06, ir, 8)
    g.slab([(a, zs)] + [(b, zs)] + [(xm + w / 2 * math.cos(math.pi * i / 24), zs + 1.35 * math.sin(math.pi * i / 24)) for i in range(1, 24)], .04, .05, glass('#e8c890', .1, .05, .3))
    _finial(g, um, SY(zs + 1.38, 0), 0, SUN, .5)
    g.build()
    if open:
        light('AREA', (xm, .5, zs - .1), power, '#ffc070', w * .7, (math.radians(20), 0, 0), .6)
        bulb_row(K, [(xm + (w / 2 - .02) * math.cos(math.pi * i / 24), -.09, zs + 1.35 * math.sin(math.pi * i / 24)) for i in range(25)], .2, 'porch', False)
        K.glow(um, 170, 50, '#ffb860', .12)
    elif power:
        light('AREA', (xm, .5, zs - .1), power * .30, '#ff9a60', w * .7, (math.radians(20), 0, 0), .6)
    hand_sign(K, ('CAROUSEL',) if open else (('CAROUSEL', 1.),), um, 139, w * .80, .40, -.10, '#7a2430', '#ffe2a0', glow=.45 if open else .04)


def gate_inside(K, u0=1790, u1=1900, open=False, power=40):
    """the gate of the pier from inside: COME AGAIN y 132-146, two turnstiles, iron leaves (shut and bolted, or folded back)"""
    a, b, xm, um = X(u0), X(u1), X((u0 + u1) / 2), (u0 + u1) / 2
    ir = paint('#2f5a6a', .45, .5, .5, under='#8a4a34')
    g = G('gate inside')
    zt = Z(126, .6)
    for x in (a, b):
        g.box(x - .22, x + .22, .55, 1.0, 0, zt + .3, stone('#d8c4ac', grime=.6))
        g.box(x - .27, x + .27, .50, 1.05, zt + .3, zt + .42, stone('#e8d8c0'))
        g.ball(x, .78, zt + .62, .20, stone('#e8d8c0'), 16)
    g.box(a, b, .62, .74, zt - .02, zt + .06, ir)
    n = 11
    for i in range(1, n * 2):                                       # leaves
        x = a + .22 + (b - a - .44) * i / (n * 2)
        if open and abs(x - xm) < (b - a) * .32:
            continue
        g.tube([(x, .7, .10), (x, .7, zt)], .017, ir, 6)
        g.lathe([(.03, 0), (.0, .10)], x, .7, zt + .05, gilt(.05), 6)
    for z in (.18, 1.15, 2.3):
        for q in ((a + .22, xm - (b - a) * .32), (xm + (b - a) * .32, b - .22)) if open else ((a + .22, b - .22),):
            g.box(q[0], q[1], .68, .73, z - .025, z + .025, ir)
    if not open:                                                    # the bolt, a chain, a padlock with a ribbon
        g.box(xm - .50, xm + .50, .58, .66, 1.10, 1.17, metal('#7a7078', rust=.7))
        for i in range(8):
            g.ring(xm - .22 + i * .063, .56, 1.02 - .10 * math.sin(math.pi * i / 7), .018, .034, .55, .57, steel(), 9)
        g.box(xm - .08, xm + .08, .50, .56, .78, .92, brass())
    for x in (xm - (b - a) * .20, xm + (b - a) * .20):                 # turnstiles
        g.box(x - .16, x + .16, -.10, .42, 0, .92, paint('#a8302c', .4, .4, .4))
        g.box(x - .19, x + .19, -.14, .46, .92, .99, brass())
        for k in range(3):
            t = .5 + k * TAU / 3
            g.tube([(x + .16, .10, .72), (x + .62, .10 - .22 * math.cos(t), .72 + .24 * math.sin(t))], .022, chrome(), 7)
        g.box(x - .10, x + .10, -.112, -.10, .56, .72, flat(CREAM, .4))
    g.build()
    sign(K, 'COME AGAIN', um, 139, (b - a) * .86, .60, 'ticket', '#23365e', d=.42, size=.52, fit=.82, chase=False, on=open, power=22 if open else 0, name='comeagain', glow=.5 if open else .04)
    hand_sign(K, ('OR', "DON'T GO!"), u1 - 22, 158, .78, .40, .50, CREAM, RED, NAVY, drop=None, rot=.05, glow=.3 if open else .03)
    if open and power:
        light('AREA', (xm, -.7, zt - .1), power, '#ffc88a', (b - a) * .7, (0, 0, 0), .4).visible_glossy = False


def popcorn(K, u, y=218, open=False, c='#b8282c', power=16):
    """popcorn cart, 62 units wide with its handles: a lit glass box half full, brass lamps, two wheels. Shut: a sheet with POPCORN on it"""
    x, d = X(u), D(y) + .05
    g = G('popcorn cart')
    for f in (-1, 1):
        for k in range(8):
            t = k * TAU / 8
            g.tube([(x + f * .42, d, .34), (x + f * .42 + .31 * math.cos(t), d, .34 + .31 * math.sin(t))], .012, lum(SUN, .1), 5)
        g.ring(x + f * .42, d, .34, .29, .34, d - .025, d + .025, lum(SUN, .1), 26)
    g.tube([(x + .70, d + .3, .72), (x + 1.02, d + .3, .80)], .02, brass(), 7)
    if not open:
        g.build()
        surf = sheet_over(K, u - 21, u + 21, [(u - 21, 144), (u - 12, 139), (u + 12, 139), (u + 21, 144)], [(u, 184, 18, 3, .10)], [(('POPCORN',), u, 164, 1.12)], d=d - .04, back=d + .6, hem=.36, folds=5, sag=.02, amp=.05)
        return
    g.box(x - .68, x + .68, d + .06, d + .62, .46, .96, lum(c, .16))
    g.box(x - .62, x + .62, d - .035, d + .06, .65, .95, lum(hexmix(c, '#200a14', .3), .16))
    g.box(x - .72, x + .72, d + .02, d + .66, .96, 1.01, brass())
    for a in (-.60, .60):
        for q in (d + .08, d + .60):
            g.box(x + a - .02, x + a + .02, q - .02, q + .02, 1.0, 1.86, brass())
    g.quad(x - .60, x + .60, 1.02, 1.84, d + .07, glass('#fff4e0', .12, .03, .03))
    g.box(x - .58, x + .58, d + .58, d + .60, 1.0, 1.86, lum('#f8d890', .4))
    r = random.Random(int(u))
    for i in range(150):                                            # the heap
        q = r.uniform(-.55, .55)
        h = .42 * (1 - (q / .75) ** 2)
        g.ball(x + q, d + r.uniform(.12, .42), 1.01 + h * r.random() ** .4, r.uniform(.035, .05), lum(r.choice(('#fff4d8', '#ffe8b0', '#f8d890')), .34), 6)
    g.lathe([(.17, 0), (.19, .16), (.12, .18)], x, d + .35, 1.62, copper(), 16)
    g.box(x - .74, x + .74, d - .02, d + .70, 1.86, 1.94, lum(c, .16))
    v = [(-.72, 0), (.72, 0), (.60, .16), (.2, .26), (0, .30), (-.2, .26), (-.60, .16)]
    g.slab([(x + a, 1.94 + b) for a, b in v], d - .02, d + .66, lum(CREAM, .16))
    g.build()
    card(hand((('POPCORN!', 1.),), 330, 90, ink='#ffe2a0', drop='#3a0c14'), x, .80, 1.16, .28, y=d - .045, glow=.4, name='card sharp')
    card(hand((('HOT', 1.),), 130, 50, ink=RED), x, 2.05, .46, .18, y=d - .03, glow=.3, name='card sharp')
    if power:
        light('POINT', (x, d + .22, 1.76), power, '#ffd890', .08)
    K.glow(u, 172, 26, '#ffd080', .14)


# ---------------------------------------------------------------------------------------------- sample sheets
@art2d.cached
def _sky(hour='dusk', W=640, v=3):
    from PIL import Image
    import numpy as np
    from scn.skypaint import Sky
    s = Sky(W, -28, 215, 2, 7)
    if hour == 'dusk':
        s.grade([(-28, '#4a4a9a'), (30, '#8a66ae'), (76, '#d8809c'), (116, '#ffa878'), (150, '#ffd08a')])
        s.glow(30, 146, 260, 90, '#ffd080', .6)
        s.bank(70, 5, (90, 160), (10, 18), '#ffd0b0', '#a070a0', 12, rim='#ffe8c0', alpha=.8)
        sea, lite = '#b07a88', '#ffcf90'
    else:
        s.grade([(-28, '#141640'), (40, '#201e58'), (100, '#3a2a6c'), (150, '#5a3c78')])
        s.stars(150, 120)
        sea, lite = '#1c1c48', '#6a5a90'
    q = s.yy > 150
    s.mix(sea, np.broadcast_to(q, s.a.shape[:2]).astype(np.float32))
    n = np.sin(s.yy * 2.3 + 2 * np.sin(s.xx * .06)) * q
    s.mix(lite, np.clip(n - .4, 0, 1) * .5)
    return Image.fromarray((np.clip(s.a, 0, 1) * 255).astype('uint8')).convert('RGBA')


def _stage(K, hour):
    """sky, sea and boards for the sample sheets"""
    d = 9.
    z0, z1 = Z(215, d), Z(-30, d)
    me = card(_sky(hour), X(K.W / 2), (z0 + z1) / 2, X(K.W), z1 - z0, y=d, name='solid sky noink')
    me.data.materials.clear()
    me.data.materials.append(backdrop(_sky(hour)))
    g = G('planks')
    m = [wood(c, along='y', grime=.35, rough=.30 if hour == 'night' else .6) for c in ('#8a6e66', '#7c625e', '#96786c')]
    r = random.Random(3)
    x = -1.
    while x < X(K.W) + 1:
        g.box(x, x + .27, -18, 4.3, -.06, 0, r.choice(m), skip='lrkb')
        x += .278
    g.box(-1, X(K.W) + 1, -18, 4.3, -.2, -.07, flat('#1c1420'))
    for z in (.5, 1.0):                                             # the rail of the pier
        g.tube([(-1, 4.2, z), (X(K.W) + 1, 4.2, z)], .035, paint('#e8dcd0', .5), 6)
    for i in range(int(X(K.W) / 1.4) + 2):
        g.box(i * 1.4 - .05, i * 1.4 + .05, 4.15, 4.25, 0, 1.1, paint('#e8dcd0', .5))
    g.build()


def dusk(K):
    """light of the shut street for the sample sheets: low sun from the left, violet sky"""
    world('#5a58c8', '#a08ad0', '#5a4a80', .80)
    sun((.88, .36, -.30), 6.4, '#ffa468', 2.)


def night(K):
    """light of the open street for the sample sheets: the bulbs do the work"""
    world('#1e2064', '#40307c', '#50305a', .62)
    sun((-.4, .7, -1.), .5, '#8a90ff', 8.)


LOOK = dict(exposure=1.10, white=5.8, sat=1.10, contrast=1.07, lift='#0c0a1c', gain='#fff6ec', shadow_tint='#3b2c78', light_tint='#ffcf9c', tint=.10, bloom=.55, bloom_at=1.15, ink='#140c1c')


def _show(K):
    """the sample sheets show the swinging things where they hang"""
    for q in K.sprites:
        for o in q['objects']:
            o.hide_render = False


def _figure(K, u, y=250, c='towna', dress=3):
    person(c, X(u), D(y), dress=dress)


def sheet_shut(K):
    _stage(K, 'dusk')
    waffles(K, 8, 138)
    bottles(K, 150, 350)
    striker(K, 398)
    ducks(K, 442, 634)
    g = G('things')
    broom(g, X(437), d=-.32)
    whitewash(g, X(362), -.30)
    g.build()
    _figure(K, 250)


def sheet_shut2(K):
    _stage(K, 'dusk')
    taffy(K, 4, 164, door=74)
    beach_hut(K, 196)
    lemon(K, 228, 302)
    dodgems(K, 316, 586)
    popcorn(K, 612)
    _figure(K, 220)


def _over(K):
    _stage(K, 'dusk')
    sheet_over(K, 30, 150, [(30, 150), (90, 130), (150, 150)], [(60, 176, 14, 12, .30), (116, 172, 11, 11, .30, 'ball')], [('A BOX', 60, 176, .9)])
    sheet_over(K, 180, 330, [(180, 110), (255, 96), (330, 110)], tags=[(('SOMEBODY', 'IRONED THIS'), 222, 150, 1.9)], seam=286, breathe=(222, 186), scorch=(310, 150), patch=(262, 190))
    sheet_over(K, 360, 440, [(360, 160), (372, 132), (428, 132), (440, 160)], [(400, 140, 18, 9, .28, 'ball')], c='#e6e0f4')
    tabby(K, 400, Z(131, -.1), -.1)
    g = G('things')
    ghost(g, X(490), -.1, .1, [(0, .55, .42), (.3, .50, .38), (.7, .38, .30), (.95, .22, .18), (1.0, .10, .10)], seed=3)
    deck_chair(g, X(560), -.35, RED)
    broom(g, X(452), d=-.3)
    g.build()
    _figure(K, 610)


def sheet_ends(K):
    _stage(K, 'dusk')
    porch(K, 0, 66)
    tops_line(K, 84, 296, 128)
    g = G('things')
    deck_chair(g, X(150), -.35)
    whitewash(g, X(196), -.30)
    broom(g, X(262), d=-.2)
    g.build()
    service_pole(K, 330, to=((66, 84), (460, 98)))
    popcorn(K, 390)
    gate_inside(K, 460, 570)
    bunting(K, 330, 60, 460, 90)
    _show(K)
    _figure(K, 230)


def sheet_open(K):
    _stage(K, 'night')
    waffles(K, 8, 138, True)
    bottles(K, 150, 350, True)
    striker(K, 398, True)
    ducks(K, 442, 634, True)
    _figure(K, 250)


def sheet_open2(K):
    _stage(K, 'night')
    taffy(K, 4, 164, True, door=74)
    beach_hut(K, 196, True)
    lemon(K, 228, 302, True)
    dodgems(K, 316, 586, True)
    popcorn(K, 612, open=True)
    _figure(K, 220)


def sheet_prizes(K):
    _stage(K, 'night')
    porch(K, 0, 66, True)
    counter(K, 84, 160, style='mirror', c=PLUM)
    prizes(K, 88, 156, 191, -.05, 'walrus', .55, hang=False)
    sign(K, 'PRIZES', 122, _on(canopy(K, 80, 164, 128, PLUM, CREAM), .8), 2.4, .8, 'oval', PLUM, name='s1')
    light('AREA', (X(122), -1.6, 3.), 90, '#ffd0a0', 2., (math.radians(40), 0, 0))
    counter(K, 184, 262, style='stripes', c=MINT)
    prizes(K, 186, 260, 191, -.05, 'never')
    hand_sign(K, ('NOT FOR SALE!', 'NOT EVEN TO YOU!'), 222, 140, 2.2, .6)
    light('AREA', (X(222), -1.6, 3.), 90, '#ffd0a0', 2., (math.radians(40), 0, 0))
    service_pole(K, 292, True, to=((164, 100), (480, 98)))
    balloons(K, 330, 190)
    queue(K, (344, 366, 384), d=.1)
    popcorn(K, 424, open=True)
    gate_inside(K, 480, 590, True)
    bunting(K, 292, 60, 480, 90)
    _show(K)
    g = G('cars')
    dodgem(g, X(330), D(262), 0, CARS[1], 1, None, 2)
    dodgem(g, X(400), D(268), 0, CARS[4], -1, None, 5)
    g.build()
    light('AREA', (X(360), -6, 4), 260, '#ffd0a0', 4., (0, 0, 0))


for _f, _l in ((sheet_over, dusk), (sheet_shut, dusk), (sheet_shut2, dusk), (sheet_ends, dusk), (sheet_open, night), (sheet_open2, night), (sheet_prizes, night)):
    _f.light, _f.look = _l, LOOK
