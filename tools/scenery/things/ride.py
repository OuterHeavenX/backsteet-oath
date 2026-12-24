"""What drives through a night call, and two things to play with (make.py thing ride [names]): class Rider in call_twists.gd, Cards and Ball in call_clear.gd.

night_bus              the last bus of the River Line, a short one, lit inside. It only ever drives to the right. The foot of the picture is its nose on the road,
                       under the front bumper: everything else is behind it. 3 frames: the wheels have five holes and turn by a third of the way to the next one
yard_cart              coils on a flat cart of the Ironworks, nose to the left. 3 frames: wheels, the chain rattles
night_cab, night_cab_l a cab to the right and one to the left: words are not mirrored
street_ball            (middle) 8 frames, one whole turn clockwise; the light stays where it is
crate_cards            foot = foot of the crate it lies on (the crate of kit.props: .78 wide, .665 high, .78 deep). They are playing Go Fish"""
import contextlib
import math
import os
import random

import bpy
from PIL import Image, ImageDraw, ImageFont

from kit import art2d
from kit import vehicles as vh
from kit.arch import *
from scn import core, geo
from scn.all import *
from things.kettle import aboard, capped

MARK, SLAB, BEB, BARL = 'PermanentMarker-Regular.ttf', 'AlfaSlabOne-Regular.ttf', 'BebasNeue-Regular.ttf', 'BarlowCondensed-Bold.ttf'
CREAM, INK = '#f6ecd2', '#241a2c'
HOLES = 5                                                               # so many holes or spokes has every wheel: 3 frames bring it to the next one


def turned(i):
    return -i * 2 * math.pi / HOLES / 3


# ================================================================================================= wheels that turn
@contextlib.contextmanager
def rolling(i, rim='#d8d2c4', hub='#8c8a90'):
    """the wheels of kit.vehicles with five large holes, turned as far as frame i wants it"""
    was = vh.Veh.wheel

    def wheel(s, a, r=.32, w=.2, b=.05, kind='cap', white=False, rim_=None, z=0., far=True, **_):
        g, zc = s.g, r + z
        g.lathe([(r * .60, .06), (r * .64, .0), (r * .78, -.014), (r * .94, -.008), (r, .02), (r, w - .02), (r * .94, w), (r * .5, w)], a, b, zc, vh.rubber(), 32, 'y')
        st = paint(rim, .45, .15, .4)
        g.lathe([(r * .64, .0), (r * .60, -.012), (r * .56, .02), (r * .30, .045), (r * .24, .012), (0, .008)], a, b, zc, st, 32, 'y')
        g.lathe([(r * .20, .0), (r * .17, -.03), (r * .06, -.04), (0, -.04)], a, b, zc, paint(hub, .3, .1, .3), 16, 'y')
        for k in range(HOLES):
            t = turned(i) + .3 + k * 2 * math.pi / HOLES
            x, zz, o = a + r * .43 * math.cos(t), zc + r * .43 * math.sin(t), r * .115
            g.poly([(x + o * math.cos(p) * (1.25 if math.sin(p - t) ** 2 > .5 else .9), b + .006, zz + o * math.sin(p) * 1.1) for p in (j * math.pi / 6 for j in range(12))], vh.dark())
        if far:
            g.lathe([(0, 0), (r * .94, 0), (r, .02), (r, w - .02), (0, w)], a, s.W - b - w, zc, vh.rubber(), 18, 'y')
    vh.Veh.wheel = wheel
    try:
        yield
    finally:
        vh.Veh.wheel = was


@contextlib.contextmanager
def quiet_panes(k=.05):
    """less of the street in the glass: there are faces behind it"""
    was = vh.glint
    vh.glint = lambda _=.15: was(k)
    try:
        yield
    finally:
        vh.glint = was


def key(x, y, z, power, c, size=1.2, dx=0., dy=-3.4, dz=1.8):
    q = light('AREA', (x + dx, y + dy, z + dz), power, c, size, (math.radians(62), 0, math.atan2(-dx, 3.4) * -1.), size)
    q.visible_glossy = False


# ================================================================================================= the last bus
@art2d.cached
def missed_png(v=2):
    """the poster on its side"""
    W, H = 1080, 236
    im = Image.new('RGB', (W, H), '#f3e2b4')
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, H], fill='#f6e6ba')
    d.rectangle([12, 12, W - 13, H - 13], outline='#b8352c', width=8)
    a, b = 'IF YOU CAN READ THIS,', 'YOU HAVE MISSED IT.'
    f = art2d.fit(d, a, BARL, W * .90, H * .43)
    for t, y, c in ((a, H * .31, '#2a2030'), (b, H * .69, '#b02a24')):
        q = d.textbbox((0, 0), t, font=f)
        d.text(((W - q[2] - q[0]) / 2, y - (q[1] + q[3]) / 2), t, font=f, fill=c)
    return im


BL, BK, BW = 7.9, .90, 2.5                                              # length and size of the bus, its real width


def night_bus(K, i):
    with rolling(i), quiet_panes():
        _bus(K, i)


def _bus(K, i):
    random.seed(11)
    a0, a1 = -BL / 2, BL / 2
    v = vh.Veh('night bus', K.u - (a1 + .12) * BK * 28., K.y, BW, 1, wall=None, k=BK)
    v.q = .36                                                           # like stage scenery: a real one would show us half a screen of roof
    g = v.g
    gr, cr, dk = vh.coat('#2f7560', .35), vh.coat('#eadfc0', .35), vh.dark()
    v.bulge = [(.34, .06), (.60, .0), (1.32, .0), (2.24, .03), (2.60, .08), (2.80, .26)]
    v.ends, v.turn = (a0, a1, .30, .42), .24
    r_, fx, rx = .47, a1 - 2.26, a0 + 1.72
    v.arches = [(q, r_ + .10, r_ + .01) for q in (fx, rx)]
    door = (a1 - 1.50, a1 - .52)
    dz = (.42, 2.34)
    z0, z1, n = 1.38, 2.16, 5
    p, q, gap = a0 + .30, door[0] - .14, .08
    w = (q - p + gap) / n
    win = [(p + k * w, p + (k + 1) * w - gap, z0, z1) for k in range(n)]
    hd, cor = [(*door, *dz)], (a1 - .40, a1 - .04, 1.26, 2.24)
    lo = [(a0, .50), (a0 + .2, .36), (a1 - .3, .34), (a1, .46)]
    v.wall(a0, a1, lo, 1.26, gr, hd + [cor])
    v.wall(a0, a1, 1.26, 2.80, cr, hd + win + [cor])
    v.side(a0, a1, .5, 2.80, cr, far=True, arches=False)
    v.deck(a0, a1, 2.80, paint('#d8d0b8', .5, .3, .7), .06)
    v.wall(a0 + .05, a1 - .04, 1.215, 1.285, flat('#f0b03a', .4), hd, lift=.006)
    v.wall(a0 + .05, a1 - .04, .50, .54, vh.chrome(), hd, lift=.012)
    v.side(a0 + .1, a1 - .1, 2.63, 2.66, vh.dark(), .02)
    for a, b, zb, zt in win:
        v.window(a, b, zb, zt, vh.pane(.05), .10, w=.045)
        v.seam([(a + .05, zt - .20), (b - .05, zt - .20)], .024, vh.chrome(), -.012)
    v.window(*cor, vh.pane(.05), .05)
    # inside
    fl = .80
    g.box(a0 + .1, a1 - .2, .14, BW - .1, fl - .05, fl, dk, top=flat('#6a5450', .8))
    g.box(a0 + .1, a1 - .1, BW - .16, BW - .10, fl, 2.7, roomwall('#e0b878', '#ffd890', 1.55, fl, 2.7))
    for k in range(5):                                                  # the windows of the other side: night
        a = a0 + .55 + k * 1.22
        g.quad(a, a + 1.02, 1.62, 2.30, BW - .163, flat('#31406a', .4))
        g.quad(a - .04, a + 1.06, 1.57, 1.62, BW - .166, flat('#8a5a3c', .5))
    sm = flat('#a8402e', .55)
    for k in range(n):
        a = win[k][0] + .42
        v.seat(a, .30, 1.0, fl + .44, sm, .50, False)
        g.tube([(a - .40, .34, fl + .98), (a - .40, .94, fl + .98)], .018, vh.chrome(), 5)
    g.tube([(a0 + .5, .9, 2.42), (a1 - 1.8, .9, 2.42)], .016, vh.chrome(), 6)
    for a in (-2.5, -1.2, .1, 1.2):
        vh._strap(g, a, .9, 2.42)
    g.tube([(door[0] - .06, .40, fl), (door[0] - .06, .40, 2.5)], .024, flat('#f0b840', .3), 6)
    da = (door[0] + door[1]) / 2 + .03
    v.seat(da - .10, 1.0, 1.7, fl + .42, sm, .55)
    v.helm(a1 - .60, 1.2, fl + .62, .25, .80)
    g.box(a1 - .52, a1 - .14, .3, BW - .3, fl, 1.24, flat('#3a3640', .8))
    vh._ceiling(v, a0 + .5, a1 - .6, 2.52, 150)
    x, y, z = v.at(da + .2, .1, 2.40)
    light('AREA', (x, y + .1, z), 16, '#ffe2b0', .4, (math.radians(30), 0, 0), .1)
    g.box(a0 + .6, a1 - 1.8, BW - .62, BW - .50, 2.50, 2.54, emit('#fff0cc', 5, 2.5))
    # the door: one leaf, folded in the middle nowhere, a rail to hold on to
    a, b = door
    v.wall(a + .012, b - .012, dz[0] + .02, dz[1] - .02, gr, [(a + .085, b - .085, 1.06, 2.24), (a + .085, b - .085, .60, .98)], lift=-.02)
    v.window(a + .085, b - .085, 1.06, 2.24, vh.pane(.05), .08, w=.032)
    v.window(a + .085, b - .085, .60, .98, vh.pane(.2), .06, w=.032)
    g.box(a + .09, b - .09, .10, .14, .58, 1.0, roomwall('#c89058', '#e8b070', .8, .5, 1.1))
    for q in (a - .02, b - .008):
        g.box(q, q + .028, v.b(a, 1.4) - .008, .10, dz[0], dz[1] + .02, vh.chrome())
    v.side(a, b, dz[1], dz[1] + .04, vh.chrome(), .008)
    g.tube([(a + .06, -.05, .95), (a + .06, -.07, 1.0), (a + .06, -.07, 1.42), (a + .06, -.05, 1.48)], .018, flat('#f0b840', .3), 6)
    # what one can read
    s0, s1 = a1 - 3.86, a1 - .56
    v.side(s0, s1, 2.245, 2.645, flat('#15131b', .35), .012)
    am = emit('#ffc860', 5, 3.)
    v.text('6', s0 + .26, 2.447, .31, emit('#fff4dc', 3, 2.4), SLAB, out=.02, name='veh sharp noink')
    v.text('LAST BUS HOME', s0 + 1.76, 2.447, .235, am, BEB, w=1.98, out=.02, name='veh sharp noink')
    v.text('RIVER LINE', (a0 + s0) / 2 + .10, 2.42, .20, '#2f6a55', 'Righteous-Regular.ttf', w=1.62)
    b0, b1 = rx + r_ + .16, fx - r_ - .16
    aw = b1 - b0
    v.side(b0 - .03, b1 + .03, .59, 1.18, vh.chrome(), .006)
    v.card(missed_png(v=2), (b0 + b1) / 2, .885, aw, .54, out=.016, glow=.45)
    v.text('3113', a0 + .56, 1.05, .15, CREAM, w=.40)
    # lamps, bumpers, mirror
    amb, red = emit('#ff9a30', 6, 2.8), emit('#ff2c1c', 6, 2.4)
    v.side(a1 - .15, a1 - .02, .72, .98, emit('#fff0c0', 14, 4.), .014)
    v.side(a1 - .36, a1 - .20, .84, .94, amb, .014)
    v.side(a0 + .02, a0 + .11, .72, 1.12, red, .012)
    for q in (a0 + .35, a1 - .32):
        v.side(q - .06, q + .06, 2.70, 2.75, amb if q > 0 else red, .024)
    for k in range(5):
        v.seam([(a0 + .28, .60 + k * .075), (a0 + .95, .60 + k * .075)], .032, dk, .008)
    for a, sg in ((a1, 1), (a0, -1)):
        q = [(a - sg * .50, -.03), (a - sg * .08, -.03), (a + sg * .07, .12), (a + sg * .11, .4), (a + sg * .11, BW * .85), (a - sg * .3, BW * .85)]
        v.plan(q if sg > 0 else q[::-1], .40, .62, vh.chrome())
    g.tube([(a1 - .16, .10, 2.30), (a1 + .02, -.05, 2.34), (a1 + .06, -.05, 2.16)], .016, vh.chrome(), 5)
    g.box(a1 - .0, a1 + .11, -.10, -.02, 1.78, 2.16, dk)
    g.box(-2.6, -1.7, .9, BW - .7, 2.84, 2.94, paint('#b9b19b', .5, .4, .5))
    g.tube([(a0 + .30, .20, .36), (a0 - .14, .20, .34)], .045, vh.steel(), 8)
    v.shade(a0 + .2, a1 - 1.7, .36, .74)
    for q in (fx, rx):
        g.box(q - .60, q + .60, .22, .28, .7, 1.12, dk)
    for q in (fx, rx):
        v.wheel(q, r_, .28, .06)
        v.card(vh.veh_mud(int(q) % 6), q - .86, .52, .8, .30, out=.02, name='mud noink')
    v.flush()
    # who is on it: k = size, crown = top of the head against the near side
    v.g = G('night bus wear')
    mid = [(a + b) / 2 for a, b, _, _ in win]
    aboard(v, da, .90, 2.13, .84, 'n_driver', 'townb', glow=.62, fix=capped(False), expr='composed', tilt=0.)      # he has seen everything
    aboard(v, mid[0] - .04, .34, 2.02, .86, 'n_asleep', 'townd', dress=3, glow=.6, expr='bliss', tilt=20.)   # against the glass
    aboard(v, mid[1] - .02, .42, 2.05, .86, 'n_two', 'towna', dress=5, glow=.6, expr='sad', tilt=-3.)
    aboard(v, mid[2] - .02, .42, 2.03, .86, 'n_three', 'townc', dress=2, glow=.6, expr='breath', tilt=-14.)
    aboard(v, mid[3] - .02, .42, 2.06, .86, 'n_four', 'townb', dress=7, glow=.6, expr='composed', tilt=4.)
    aboard(v, mid[4] - .04, .42, 2.01, .86, 'n_five', 'townd', dress=6, glow=.6, expr='wry', tilt=8.)
    v.done()
    x, y, z = v.at(0, 0, 1.)
    key(x - 1.5, y, z, 90, '#a8b8ff', 2.4)
    key(x + 2.2, y, z, 40, '#ffd8a0', 1.6, dy=-3.0)


# ================================================================================================= the cart of the Ironworks
def chain(g, pts, r=.034, th=.0125, m=None):
    """links along a line: one flat, one on edge"""
    m = m or metal('#c8cedc', .35, .1, .2)
    L, seg = 0., []
    for p, q in zip(pts, pts[1:]):
        d = math.dist(p, q)
        seg.append((L, d, p, q))
        L += d
    n = max(2, round(L / (r * 1.75)))
    for k in range(n):
        s = L * (k + .5) / n
        l0, d, p, q = next((e for e in seg if e[0] + e[1] >= s), seg[-1])
        t = (s - l0) / d
        c = [a + (b - a) * t for a, b in zip(p, q)]
        e = [(b - a) / d for a, b in zip(p, q)]
        f = r * .72 if k % 2 == 0 else r * .10
        o = [(c[0] + e[0] * r * 1.25 * math.cos(w) - e[2] * f * math.sin(w), c[1] + (0. if k % 2 == 0 else r * .7 * math.sin(w)), c[2] + e[2] * r * 1.25 * math.cos(w) + e[0] * f * math.sin(w))
             for w in (j * math.pi / 5 for j in range(11))]
        g.tube(o, th, m, 5, False)


def swag(a, b, sag, n=22, side=0.):
    return [(a[0] + (b[0] - a[0]) * t + side * math.sin(math.pi * t), a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t - sag * 4 * t * (1 - t)) for t in (k / n for k in range(n + 1))]


@art2d.cached
def brakes_png(v=1):
    """in chalk, by one of the fitters"""
    W, H = 1100, 160
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    r, x = random.Random(8), 24
    f = ImageFont.truetype(geo.font_path(BARL), 172)
    for c in 'NO BRAKES!':
        if c == ' ':
            x += 52
            continue
        a = Image.new('RGBA', (170, 190), (0, 0, 0, 0))
        d = ImageDraw.Draw(a)
        q = d.textbbox((0, 0), c, font=f)
        d.text((85 - (q[0] + q[2]) / 2, 95 - (q[1] + q[3]) / 2), c, font=f, fill='#fffaf0')
        im.alpha_composite(a.rotate(r.uniform(-7, 7), resample=Image.BICUBIC).crop((0, 15, 170, 175)), (int(x - 85 + (q[2] - q[0]) / 2), 0))
        x += q[2] - q[0] + 24
    im.putalpha(art2d._rough(im.getchannel('A'), 4, 2, 60, 200))
    return im.crop((0, 0, min(W, int(x) + 10), H)).resize((W, H), Image.LANCZOS)


def yard_cart(K, i):
    random.seed(5)
    a0, a1, W, r = -1.13, 1.13, .92, .175
    v = vh.Veh('yard cart', K.u + (a1 + .10) * 28., K.y, W, -1, wall=None)
    g = v.g
    iron_, edge, dk = paint('#a85a3c', .6, .45, .5), paint('#d08050', .55, .35, .4), vh.dark()
    zb, zt = .30, .585
    g.box(a0, a1, .0, .055, zb, zt, iron_)
    g.box(a0, a1, W - .055, W, zb, zt, iron_)
    for z in (zb, zt - .035):                                           # flanges
        g.box(a0 - .01, a1 + .01, -.028, .0, z, z + .035, edge)
    g.box(a0, a1, .05, W - .05, zt - .05, zt - .015, dk, top=metal('#5a5866', .6, .5, .5))
    for a in (a0, a1 - .05):
        g.box(a, a + .05, .05, W - .05, zb + .02, zt - .002, iron_)
    for a in (-1.05, -.60, .60, 1.05):                                  # rivets
        for z in (zb + .085, zt - .085):
            g.ball(a, -.004, z, .020, edge, 7)
    # nose: a buffer and an eye to pull it by
    g.box(a1, a1 + .06, .30, .62, zb + .06, zb + .20, dk)
    g.ring(a1 + .10, .0, zb + .10, .030, .062, .16, .20, vh.steel(), 14)
    st = metal('#a6acb8', .45, .3, .4)
    for a in (-.74, .74):                                               # four small iron wheels
        for b in (.03, W - .10):
            g.lathe([(r * .74, .0), (r * .76, -.012), (r * .98, -.012), (r, 0), (r, .055), (r * .74, .055)], a, b, r, st, 26, 'y')
            if b > .5:
                continue
            g.lathe([(0, .03), (r * .75, .03)], a, b, r, dk, 20, 'y')
            g.lathe([(r * .24, .02), (r * .22, -.03), (0, -.035)], a, b, r, edge, 14, 'y')
            for k in range(HOLES):
                t = turned(i) + k * 2 * math.pi / HOLES + .2
                c, s = math.cos(t), math.sin(t)
                q = [(a + r * (p * c - o * s), r + r * (p * s + o * c)) for p, o in ((.14, -.10), (.80, -.075), (.80, .075), (.14, .10))]
                g.slab(q, b + .0, b + .02, st)
        g.box(a - .09, a + .09, .004, .04, .22, zb + .01, dk)
    # three coils of steel, with bands, on wooden chocks
    for k, (a, c, e) in enumerate(((-.62, '#c2cfe4', .245), (-.02, '#d6deec', .262), (.60, '#b8c6de', .250))):
        z, b0, b1 = zt + e - .01, .16, .70
        g.lathe([(e, b1), (e, b0 + .012), (e * .985, b0), (e * .40, b0), (e * .38, b0 + .02), (e * .38, b1)], a, 0., z, paint(c, .38, .10, .25), 36, 'y')
        for j, q in enumerate((.90, .80, .70, .60, .50)):               # the edges of the sheet, wound up
            g.lathe([(e * q, b0 - .004), (e * (q - .035), b0 - .004)], a, 0., z, flat('#3c4660' if j % 2 else '#4c5876', .6), 36, 'y')
        for t in (.9 + k * .5, 2.6 + k * .4):                           # steel bands across the ring
            cc, s = math.cos(t), math.sin(t)
            g.slab([(a + e * (p * cc - o * s), z + e * (p * s + o * cc)) for p, o in ((.40, -.06), (1.01, -.06), (1.01, .06), (.40, .06))], b0 - .014, b0 - .006, flat('#e0a43a', .4))
        g.lathe([(0, .60), (e * .38, .60)], a, 0., z, flat('#120f18', .9), 20, 'y')
        for s in (-1, 1):
            g.slab([(a + s * .27, zt - .015), (a + s * .27, zt + .07), (a + s * .16, zt - .015)][::-s or 1], .12, .74, wood('#a87c48'))
    # stakes, the red lamp of the tail, the chain
    for a in (a0 + .05, a1 - .05):
        for b in (.03, W - .06):
            g.box(a - .022, a + .022, b, b + .035, zt - .03, zt + .36, edge)
    la, lz = a0 + .02, zt + .36
    g.lathe([(0, 0), (.055, 0), (.058, .025), (.05, .03)], la, .045, lz, dk, 14)
    g.lathe([(.042, .03), (.052, .07), (.042, .12)], la, .045, lz, emit('#ff4a2c', 7, 2.6), 14)
    g.lathe([(.055, .115), (.035, .15), (.012, .165), (0, .165)], la, .045, lz, dk, 14)
    sw = (0., 1., -1.)[i]
    chain(g, swag((a1 - .05, -.01, zt + .30), (.28, .06, zt + .44), .20 + .02 * sw, side=.02 * sw))
    chain(g, swag((.28, .06, zt + .44), (-.36, .06, zt + .43), .25 - .02 * sw, side=-.025 * sw))
    chain(g, swag((-.36, .06, zt + .43), (a0 + .05, -.01, zt + .28), .20 + .02 * sw, side=.02 * sw))
    e = [(a0 + .02, -.03, zt + .26), (a0 - .035 - .02 * sw, -.04, zt + .02), (a0 - .06 + .025 * sw, -.04, zt - .24), (a0 - .10 - .045 * sw, -.04, .055)]
    chain(g, e)
    v.card(brakes_png(v=1), .0, (zb + zt) / 2 + .003, 1.62, .235, b=-.002, glow=2., name='chalk sharp noink')
    v.done()
    x, y, z = v.at(0, 0, .6)
    key(x - .8, y, z, 105, '#ffe0b8', .9, -1.6, -2.4, 1.6)
    key(x + 1., y, z, 34, '#9db4ff', .9, 1.8, -2.2, 1.0)


# ================================================================================================= the cab
CK = .95


def cab(face):
    def f(K, i):
        random.seed(3)
        was = vh.Veh.text
        big = {'BELL CAB': (.42, .682, .20, .90), 'KETTLE 4-4000': (-.555, .682, .20, .62), 'TAXI': (-.2, 1.645, .19, .37), '41': (1.90, .74, .11, None)}

        def text_(s, t, a, z, h, mat, font=vh.BEB, w=None, **k):
            if t in big:
                a, z_, h, w = big[t]
                z = z_ or z
            return was(s, {'KETTLE 4-4000': 'HOLD ON'}.get(t, t), a, z, h, mat, font, w, **k)
        vh.Veh.text = text_
        try:
            with rolling(i, '#e8b83c', '#d8d8dc'), quiet_panes(.04):
                v = vh.taxi(K, K.u - face * 2.37 * CK * 28., K.y, face, True, None, '41', .15, wall=None, k=CK)
        finally:
            vh.Veh.text = was
        v.g = G('cab people')
        aboard(v, .12, .52 if face < 0 else .95, 1.435, .70, 'c_driver', 'townc', dress=4, glow=.95, expr='composed', tilt=2., fix=None)
        aboard(v, -.80, .55, 1.405, .70, 'c_fare', 'townd', dress=2, glow=.95, expr='scared', tilt=-6.)
        v.g.quad(-1.25, .72, .93, 1.36, 1.30, roomwall('#c88a50', '#ffc878', 1.2, .9, 1.4))
        v.done()
        x, y, z = v.at(-.2, .55, 1.36)
        light('AREA', (x, y - .1, z), 26, '#ffe2b0', 1.0, (math.radians(16), 0, 0), .2)
        x, y, z = v.at(0, 0, .6)
        key(x - .8, y, z, 60, '#ffe0c0', 1.4, -1.6, -2.8, 1.8)
        key(x + 1.2, y, z, 24, '#ff8ad0', 1.2, 2., -2.4, .9)
    return f


# ================================================================================================= to play with
def street_ball(K, i):
    x, y, z, r = X(K.u), D(K.y), .0, 6.55 / 27.4
    z = r                                                               # its foot is the ground; the anchor is moved to its middle by the cell's y below
    a = -i * math.pi / 4                                                # rolls to the right
    c, s = math.cos(a), math.sin(a)
    tip = math.radians(34)
    ct, st = math.cos(tip), math.sin(tip)

    def at(p, k=1.):
        """a point of the ball: first tipped towards us, then turned about the line of sight"""
        px, py, pz = (q * k for q in p)
        py, pz = py * ct - pz * st, py * st + pz * ct
        return x + px * c - pz * s, y + py, z + px * s + pz * c
    g = G('ball')
    g.ball(x, y, z, r, mats_ball(), 40)
    m, n = flat('#3a1c22', .8), 48
    ring = lambda f: g.tube([at(f(k * 2 * math.pi / n)) for k in range(n + 1)], .0145, m, 6, False)
    ring(lambda t: (r * math.cos(t), 0., r * math.sin(t)))
    ring(lambda t: (0., r * math.cos(t), r * math.sin(t)))
    for sg in (-1, 1):                                                  # the two bows
        def bow(t, sg=sg):
            q = (sg * (.62 + .16 * math.cos(2 * t)), math.cos(t) * .8, math.sin(t) * .8)
            d = math.sqrt(sum(e * e for e in q))
            return tuple(r * e / d for e in q)
        ring(bow)
    # where it met a nail: a patch from somebody's bicycle
    for d, h, col in ((.36, 1.012, '#5a2c28'), (.30, 1.02, '#f0c8a0')):
        for w, l in ((d * .5, d),):
            pts = [(-l, -w), (l, -w), (l, w), (-l, w)]
            pts = [(p[0] * .8 - p[1] * .6, p[0] * .6 + p[1] * .8) for p in pts]
            q = []
            for px, pz in pts:
                e = (.40 + px * .55, -.80, .40 + pz * .55)
                dd = math.sqrt(sum(o * o for o in e))
                q.append(at(tuple(r * h * o / dd for o in e)))
            g.poly(q, flat(col, .8))
    g.build()
    key(x, y, z, 11, '#ffe6c8', .7, -1.2, -1.9, 1.6)
    key(x, y, z, 3.5, '#a8b8ff', .7, 1.5, -1.6, .4)


def mats_ball():
    return paint('#ff9a44', .62, .10, .3)


@art2d.cached
def fish_card(v=3):
    """the card that lies face up"""
    W, H = 300, 400
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, W - 1, H - 1], 34, fill='#fffaf0')
    d.rounded_rectangle([20, 20, W - 21, H - 21], 24, fill='#a8e4f8')
    d.polygon([(206, 200), (282, 128), (270, 200), (282, 272)], fill='#e8542c', outline=INK)
    d.ellipse([26, 118, 236, 282], fill='#ff7a34', outline=INK, width=12)
    d.polygon([(100, 124), (150, 70), (190, 136)], fill='#e8542c')
    d.ellipse([62, 156, 118, 212], fill='#ffffff', outline=INK, width=8)
    d.ellipse([74, 176, 98, 200], fill=INK)
    d.arc([22, 196, 92, 262], 330, 80, fill=INK, width=10)
    return im


@art2d.cached
def back_card(v=3):
    W, H = 300, 400
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, W - 1, H - 1], 34, fill='#fffaf0')
    d.rounded_rectangle([44, 44, W - 45, H - 45], 20, fill='#f0503c')
    d.polygon([(W / 2, 90), (W - 80, H / 2), (W / 2, H - 90), (80, H / 2)], fill='#ffe0b8')
    return im


def leaf(path, cx, cy, cz, w, h, lean, spin, name):
    """a card in space: lean = degrees it is raised out of the table towards us, spin = turned in its own plane"""
    c, s, u, v = math.cos(spin), math.sin(spin), math.cos(math.radians(lean)), math.sin(math.radians(lean))
    q = [(cx + p * c - o * s, cy + (p * s + o * c) * u, cz + (p * s + o * c) * v) for p, o in ((-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h))]
    me = bpy.data.meshes.new(name)
    me.from_pydata(q, [], [(0, 1, 2, 3)])
    geo._uv(me, False)
    me.materials.append(picture(path, .7, .55))
    return link(bpy.data.objects.new(name + ' solid sharp', me))


def dull(c):
    """coin metal that does not mirror the dark street"""
    return paint(c, .4, .05, .2)


def crate_cards(K, i):
    x, y, top = X(K.u), D(K.y), .672
    w, h = .205, .30
    for side, (cx, cy, base) in enumerate(((-.235, .20, .34), (.245, .16, -.30))):          # two hands, thrown down as fans
        for k in range(4):
            leaf(back_card(v=3), x + cx, y + cy - k * .012, top + .012 + k * .010, w, h, 38, base + (1.5 - k) * .30, f'hand {side} {k}')
    for k in range(3):                                                  # the third, neatly: he will be back
        leaf(back_card(v=3), x + .06 + k * .05, y + .60 - k * .012, top + .010 + k * .012, w, h * .9, 50, (1 - k) * .22, f'hand 2 {k}')
    leaf(fish_card(v=3), x - .02, y + .16, top + .012, w * 1.22, h * 1.12, 62, .10, 'the fish')
    g = G('pennies')
    r = random.Random(4)
    for cx, cy, n in ((.155, .07, 5), (.265, .08, 2), (.065, .05, 1)):
        for k in range(n):
            m = dull('#ffd24a' if (k + n) % 3 else '#f4f0e4')
            g.lathe([(0, 0), (.054, 0), (.058, .006), (.058, .024), (.054, .031), (0, .031)], x + cx + r.uniform(-.008, .008), y + cy, top + k * .032, m, 18)
    g.build()
    key(x, y, top, 16, '#ffe6c8', .8, -1.0, -2.0, 1.5)


KETTLE = dict(room='oq_kettle', u=700, y=262, den=3)
THIN = dict(ink_w=.85, ink_a=.90)
THINGS = dict(
    night_bus=dict(KETTLE, fn=night_bus, cell=(-222, 14, -92, 12), frames=3, look=dict(exposure=1.22)),
    yard_cart=dict(fn=yard_cart, room='iy_gate', u=640, y=262, den=4, cell=(-12, 86, -48, 10), frames=3, look=dict(THIN, exposure=1.75)),
    night_cab=dict(fn=cab(1), room='nm_marquee', u=640, y=262, den=3, cell=(-142, 12, -66, 12), frames=3),
    night_cab_l=dict(fn=cab(-1), room='nm_marquee', u=640, y=262, den=3, cell=(-12, 142, -66, 12), frames=3),
    street_ball=dict(KETTLE, fn=street_ball, den=6, cell=(-10, 10, -17, 7), frames=8, look=dict(THIN, exposure=1.75)),
    crate_cards=dict(KETTLE, fn=crate_cards, den=6, cell=(-20, 20, -42, 2), look=dict(THIN, exposure=1.55)))
