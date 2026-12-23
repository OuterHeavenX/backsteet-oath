"""Uptown, out of doors: cold, rich, just rained on. Two hours of one night: `blue` (cobalt, a last strip of lemon and apricot on the sea) and `late`
(after one: violet black, the city has gone to bed, half of the Greyline tower is dark, light comes from below and behind).

    from district import uptown
    LAYERS = uptown.pick('blue', 'sky', 'city_below', 'cloud')                     # only what this room can see, from far to near
    MOODS = dict(late=dict(uptown.HOURS['late'], requires='a4_bell_out & !act4_done', LAYERS=uptown.pick('late', 'sky', 'city_below', 'cloud')))

The horizon lies at screen line HORIZON (112), the shore at 137, the city runs down from there; the edge of a plaza at 214 hides its near end.
The black gap, the pier, juts out at x PIER of the layer city_below. Velvet Street wants sky, tower, hill. The ride on the incline has two more: `roofs` (.40) and `gardens` (.62), three terraces
one above the other, so they can slide up or down by 90 units and always show something else. TRACK = the two ends of the incline on the
layer `hill`: kit.marble.far_cars(K) sends the two little lit cars along it."""
import math
import random

import numpy as np

from scn import core, geo, post, rig
from scn.all import *
from scn.skypaint import Sky, fractal, pnoise, smooth
from kit import art2d, skyline as sk, skyport as sp, skyworks as sw

HORIZON, SHORE, PIER = 112., 137., 560.
TRACK = ((664., 184.), (480., 74.))                           # lower and upper end of the incline on the layer `hill`

SUN = (.42, .86, -1.)                                         # the high cold sky at the left: soft, hardly a direction
LOOK = dict(exposure=1.10, white=6., sat=1.10, contrast=1.09, lift='#080d20', gain='#f4f8ff',
            shadow_tint='#28409a', light_tint='#ffdcb0', tint=.10, bloom=.50, bloom_at=1.2, ink='#0c1124')
META = dict(rim=dict(color='#cfe0ff', dir=[-.4, .6], strength=.46), ambient='#c4d0f0', cast_shadow=dict(dir=[.1, .3], alpha=.12),
            grade=dict(lift='#060a18', gain='#f6f9ff', saturation=1.0, contrast=1.04, vignette=.24))
LIGHTMAP = dict(level=.82, floor=.52, tint=(.97, 1., 1.05))
LATE_LOOK = dict(LOOK, exposure=1.10, sat=1.06, contrast=1.12, lift='#0b0818', shadow_tint='#3c2a78', light_tint='#ffb890', bloom=.60, bloom_at=1.05, ink='#0e0a1c')
LATE_META = dict(META, rim=dict(color='#ffb0a0', dir=[.5, .5], strength=.52), ambient='#a8a8c8', cast_shadow=dict(dir=[-.1, .3], alpha=.10),
                 grade=dict(lift='#0a0716', gain='#fbf4ff', saturation=.98, contrast=1.05, vignette=.32))
LATE_MAP = dict(level=.74, floor=.62, tint=(1.03, .98, 1.02))


def light(K, k=1., key=1.):
    """blue hour: cobalt from above, a cold soft front light so that faces read, nothing warm: that comes from windows. k = all, key = front alone"""
    rig.sky('#3c5cac', '#b0b8cc', '#4a4c60', .56 * k)
    sun(SUN, 1.5 * k, '#cfdcff', 9.)
    _front(K, 300 * k * key, '#f2f0f6')


def light_late(K, k=1., key=1.):
    """after one in the morning: violet dark, a little red-violet haze from the horizon, a weak front light. The room's own few lamps do the rest"""
    rig.sky('#23225c', '#5c4a80', '#30283e', .55 * k)
    sun((-.5, .8, -.8), .55 * k, '#a8a4ff', 14.)
    _front(K, 170 * k * key, '#c8c0f0')


def _front(K, p, c):
    n = max(1, round(K.W / 320))
    for i in range(n):
        geo.light('AREA', (X(K.W * (i + .5) / n), -12., 5.), p, c, 7., (math.radians(76), 0, 0), 4.)


# ---------------------------------------------------------------------------------------------- the list of layers
def _layer(name, parallax, veil=None, fn=None, painted=False, **look):
    fn = fn or name
    f = f'../_district/uptown_{fn}.webp'
    d = dict(name=name, fn=fn, file=f, files=[f], width=1024, parallax=parallax, y=-28, to=388, density=2, repeat=True)
    if painted:
        d['painted'] = True
    else:
        look['haze_color'] = sp.seen(veil, dict(LATE_LOOK if 'late' in fn else LOOK, **look))
        d['look'] = look
    return d


HOURS = dict(
    blue=dict(light=light, LOOK=LOOK, META=META, LIGHTMAP=LIGHTMAP, LAYERS=[
        _layer('sky', .05, fn='sky_blue', painted=True),
        _layer('city_below', .12, painted=True),
        _layer('tower', .18, '#4a6cb0', exposure=1.04, haze=.16, haze_from=-3., haze_to=16., ink_a=.45, paint=.6, bloom=.55),
        _layer('hill', .26, '#3c5ca6', exposure=1.10, haze=.40, haze_from=0., haze_to=20., ink_a=.50, paint=.65, bloom=.5),
        _layer('cloud', .36, painted=True),
        _layer('roofs', .40, '#4464ac', exposure=1.08, haze=.30, haze_from=-3., haze_to=12., ink_a=.55, paint=.6, bloom=.5),
        _layer('gardens', .62, '#2c4a90', exposure=1.10, haze=.10, haze_from=-3., haze_to=12., ink_a=.75, bloom=.5)]),
    late=dict(light=light_late, LOOK=LATE_LOOK, META=LATE_META, LIGHTMAP=LATE_MAP, LAYERS=[
        _layer('sky', .05, fn='sky_late', painted=True),
        _layer('city_below', .12, fn='city_late', painted=True),
        _layer('tower', .18, '#352c64', fn='tower_late', exposure=1.02, haze=.16, haze_from=-3., haze_to=16., ink_a=.45, paint=.6, bloom=.55),
        _layer('hill', .26, '#30285c', fn='hill_late', exposure=1.02, haze=.38, haze_from=0., haze_to=20., ink_a=.50, paint=.65, bloom=.5),
        _layer('cloud', .36, fn='cloud_late', painted=True)]))
LAYERS = HOURS['blue']['LAYERS']
MOODS = dict(late=HOURS['late'])                              # `make.py layer uptown all` paints both hours


def pick(hour='blue', *names):
    """the layers of an hour a room wants: pick('blue', 'sky', 'tower', 'hill'). Names: sky (or sky_blue, sky_late), city_below, tower, hill, cloud; blue
    alone has roofs and gardens (for the incline)"""
    if hour not in HOURS:
        hour, names = 'blue', (hour,) + names
    n = {'sky' if q.startswith('sky') else q for q in names}
    return [q for q in HOURS[hour]['LAYERS'] if q['name'] in n]


def lift(layers, dy):
    """the same layers moved dy units down (minus = up): the city seen from higher up, uptown.lift(uptown.pick('blue', 'city_below'), 24)"""
    return [dict(q, y=q['y'] + dy, to=q['to'] + dy) for q in layers]


# ---------------------------------------------------------------------------------------------- skies
def _sea(s, top, low, path, x0, w, k):
    """painted sea between the horizon and the shore with a path of light under x0"""
    m = smooth(HORIZON - .5, HORIZON + .5, s.yy) * np.ones((1, s.w), np.float32)
    t = np.clip((s.yy - HORIZON) / 40, 0, 1)[..., None]
    c = post.rgbf(top) * (1 - t) + post.rgbf(low) * t
    s.a += (c - s.a) * m[..., None]
    n = fractal(s.w, s.h, 26, 150, s.np, 3, .6)
    g = np.exp(-(s._dx(x0) / (w * (1 + np.clip(s.yy - HORIZON, 0, 60) / 30))) ** 2)
    s.mix(path, k * m * g * smooth(.44, .64, n) * (1 - smooth(HORIZON + 14, HORIZON + 44, s.yy)))
    s.mix(top, .30 * m * smooth(.5, .7, n))


def sky_blue(W, y0, y1, den):
    s = Sky(W, y0, y1, den, 23)
    s.grade([(-28, '#101c5e'), (0, '#17307e'), (34, '#2450a4'), (62, '#4478c0'), (84, '#86a8ca'), (97, '#dcd2a4'), (106, '#f6b878'), (113, '#f0966c'), (260, '#33508e')], 4.)
    s.stars(120, 66, '#f4f6ff', .10)
    s.glow(420, 112, 460, 40, '#ffd48a', .42)
    s.streaks(30, 98, '#e8b4a8', .52, (2, 15), .40, .22)
    s.streaks(74, 112, '#5a5c98', .60, (2, 30), .42, .16)
    s.bank(107, 7, (90, 190), (6, 11), '#d89a90', '#5a5f9a', 3, deep='#7a6c9c', rim='#ffd8a0', alpha=.85)
    _sea(s, '#c08a88', '#2c4c8c', '#ffdca0', 420, 60, .8)
    return s.done()


def sky_late(W, y0, y1, den):
    s = Sky(W, y0, y1, den, 29)
    s.grade([(-28, '#0a0820'), (30, '#141038'), (74, '#241a52'), (100, '#3c2a66'), (112, '#52386e'), (260, '#161234')], 4.)
    s.stars(330, 104, '#e4e2ff', .12)
    s.glow(420, 116, 480, 44, '#a0607c', .26)
    s.streaks(56, 108, '#120e30', .75, (2, 18), .46, .2)
    s.disc(842, 46, 9, '#f2ead6', .6, '#c8bca8')
    s.glow(842, 46, 46, 46, '#a8a0d8', .30)
    _sea(s, '#3c2f62', '#130f30', '#d8d0f0', 842, 34, .8)
    return s.done()


# ---------------------------------------------------------------------------------------------- the city as a carpet of lights
def _city(W, y0, y1, den, late=False):
    """rows of houses from the shore down to the foot of the hill, every row nearer and larger; districts have their own lamps. Repeats in x"""
    from PIL import Image, ImageDraw
    from scipy import ndimage as nd
    r, q = random.Random(71), den * 2
    w, h = int(W * q), int((y1 - y0) * q)
    im, li = Image.new('RGBA', (w, h), (0, 0, 0, 0)), Image.new('RGB', (w, h))
    d, e = ImageDraw.Draw(im), ImageDraw.Draw(li)

    def box(D, a, b, c, f, col):                              # units; wraps
        for o in (0, -W, W):
            if a + o < W and c + o > 0:
                D.rectangle([(a + o) * q, (b - y0) * q, max((a + o) * q, (c + o) * q - 1), max((b - y0) * q, (f - y0) * q - 1)], fill=col)

    def hx(c, k=1.):
        return tuple(int(max(0, min(255, v * 255 * k))) for v in post.rgbf(c))
    dim = .40 if late else 1.                                 # how many are still awake
    far, near = (('#2c3060', '#0c0a20') if late else ('#40599a', '#0d1638'))
    old, neon, iron_, rich = ('#ffb860', '#ffd090', '#ff9a50', '#ffe2b0'), ('#ff62b4', '#62d8ff', '#ffc868', '#b48cff', '#ff8a5a'), ('#ff7a40', '#ffb060', '#d8e8ff'), ('#eaf2ff', '#ffe8c0', '#c8dcff')

    def zone(x):
        """what sort of town lies at x: (lamp colours, share of lit windows, height, share of towers)"""
        x = x % W
        z = [(150, old, .30, .75, .02), (420, old, .34, .8, .03), (PIER, old, .22, .7, .0), (760, neon, .34, 1.5, .24), (930, iron_, .12, .8, .06), (1174, old, .30, .75, .02)]
        return min(z, key=lambda v: abs(v[0] - x))[1:]
    coast = [SHORE + 2.2 * math.sin(2 * math.pi * i / W * 3 + 1) + 1.4 * math.sin(2 * math.pi * i / W * 7) for i in range(int(W) + 1)]
    for i in range(int(W)):                                   # the ground the city stands on
        box(d, i, coast[i], i + 1.2, y1, hx(hexmix(near, far, .35)))
    ground = hexmix(near, far, .35)
    # the pier: the black gap. Its dead wheel stands before the last light on the sea
    blk = hx('#0a0a1c' if late else '#121630')
    for o in (0, -W, W):
        P = lambda x, y: ((x + o) * q, (y - y0) * q)
        d.polygon([P(PIER - 62, SHORE + 1), P(PIER + 44, SHORE + 1), P(PIER + 60, SHORE + 17), P(PIER - 78, SHORE + 17)], fill=blk)      # the dark front of the funfair
        A, B = (PIER - 34, SHORE + 3), (PIER + 74, HORIZON + 9)                                                    # the deck runs out to the right
        on_ = lambda t, up=0.: P(A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t - up)
        d.polygon([on_(0), on_(1), on_(1, -1.6), P(A[0] + 22, A[1] + 4)], fill=blk)
        for i in range(26):                                   # piles, and what the water makes of them
            t = i / 25
            x, y = on_(t)
            L_ = (6.5 - 3.2 * t) * q
            d.line([(x, y), (x, y + L_)], fill=blk, width=max(1, int(.42 * q)))
        for t, a, b, k in ((.16, 5, 7, 0), (.21, 5, 7, 0), (.30, 9, 4, 1), (.40, 13, 7, 2), (.52, 7, 3.4, 1), (.60, 6, 4, 1), (.90, 6, 3, 1), (.985, 2, 8, 0)):   # gate towers, stalls, the carousel's dome, the lamp at the end
            x, y = on_(t)
            a, b = a * q, b * q
            if k == 2:
                d.rectangle([x - a / 2, y - b * .55, x + a / 2, y], fill=blk)
                d.pieslice([x - a / 2, y - b * 1.15, x + a / 2, y + b * .1], 180, 360, fill=blk)
                d.line([(x, y - b * 1.6), (x, y - b)], fill=blk, width=max(1, int(.5 * q)))
            else:
                d.polygon([(x - a / 2, y - b * .6), (x, y - b), (x + a / 2, y - b * .6), (x + a / 2, y + q), (x - a / 2, y + q)], fill=blk)
        R0 = 12.
        cx, cy = A[0] + (B[0] - A[0]) * .755, A[1] + (B[1] - A[1]) * .755 - 14.5
        d.ellipse([*P(cx - R0, cy - R0), *P(cx + R0, cy + R0)], outline=blk, width=max(1, int(.95 * q)))
        d.ellipse([*P(cx - R0 * .82, cy - R0 * .82), *P(cx + R0 * .82, cy + R0 * .82)], outline=blk, width=max(1, int(.4 * q)))
        for i in range(12):
            a = i * math.pi / 6 + .2
            x, y = cx + R0 * math.cos(a), cy + R0 * math.sin(a)
            d.line([P(cx, cy), P(x, y)], fill=blk, width=max(1, int(.45 * q)))
            d.rectangle([*P(x - .9, y), *P(x + .9, y + 1.9)], fill=blk)
        for sd in (-6.5, 6.5):
            d.line([P(cx, cy), P(cx + sd, cy + 15)], fill=blk, width=int(1.1 * q))
    # boats and the harbour light
    for x, y, c in ((90, 122, '#ffd890'), (97, 122, '#ffd890'), (260, 118, '#ff6050'), (268, 118.6, '#fff0c8'), (276, 118.6, '#fff0c8'), (700, 126, '#ffd890'), (842, 120, '#7affb0'), (936, 125, '#fff0c8'), (942, 125, '#fff0c8')):
        box(d, x - 3, y, x + 6, y + 1.4, blk)
        box(e, x, y - 1.4, x + .9, y - .5, hx(c))
        for j in range(4):
            box(e, x - .3 + r.uniform(-.4, .4), y + 2 + j * 1.3, x + 1.1, y + 2.5 + j * 1.3, hx(c, .4 - .08 * j))
    # avenues run from the hill to the sea
    ave = [(60, 100), (236, 250), (430, 400), (690, 720), (850, 900)]
    n = 32
    ys = [SHORE + 1.5 + 250 * (i / (n - 1)) ** 1.55 for i in range(n)]
    for i, y in enumerate(ys):
        t = i / (n - 1)
        s_ = 2.5 + 34 * t ** 1.35
        base = hexmix(far, near, min(1, t * 1.5 + .12))
        up = ys[i - 1] if i else SHORE
        lamp = hx('#ffb058' if not late else '#e8904a', .95 if not late else .55)
        # the street in front of the row above: asphalt with its lamps and cars
        x = 0.
        while x < W - .5:
            z, on, hh, tw = zone(x)
            gap = -70 < ((x - PIER + W / 2) % W - W / 2) < 52 and y < SHORE + 19
            a = min(x + s_ * r.uniform(.75, 1.9), W)
            if W - a < s_ * .6:
                a = W
            av = any(abs(x + s_ * .5 - (p + (p2 - p) * t)) < s_ * .55 + 1 for p, p2 in ave)
            if gap or av:
                if av and not gap:                            # a broad street seen lengthwise: two rows of lamps, cars going home
                    box(d, x, up, a, y + .5, hx(hexmix(base, near, .5)))
                x = a
                continue
            H = s_ * hh * r.uniform(.55, 1.25)
            tall = r.random() < tw
            if tall:
                H = s_ * r.uniform(2.1, 3.6) * (1.2 - .45 * t)
            if z is iron_ and r.random() < .16:               # a chimney of the ironworks
                box(d, x + s_ * .3, y - s_ * 2.6, x + s_ * .3 + max(.8, s_ * .16), y, hx(base, .8))
                box(e, x + s_ * .3, y - s_ * 2.6, x + s_ * .3 + max(.7, s_ * .10), y - s_ * 2.6 + max(.7, s_ * .10), hx('#ff3a30'))
            wall = hexmix(base, r.choice(('#6a4a5a', '#3a5a86', '#7a5a50', '#2a3a70')), .16 + .10 * t)
            rf = min(s_ * .42, H)
            b = a - max(.35, s_ * .07)
            box(d, x, y - H - rf, b, y - H, hx(hexmix(wall, far if not late else '#5a5490', .34)))       # roof seen from above
            box(d, x, y - H, b, y, hx(wall))
            box(d, b, y - H - rf * .6, a, y, hx(wall, .55))
            if t > .3 and r.random() < .5:                    # something on the roof
                u = x + (b - x) * r.uniform(.15, .6)
                box(d, u, y - H - rf * .9, u + s_ * .2, y - H - rf * .3, hx(wall, .75))
            if tall:
                box(e, (x + b) / 2, y - H - rf - 1, (x + b) / 2 + .7, y - H - rf - .3, hx('#ff4838' if not late else '#ff3a30'))
            # windows
            cw, ch = max(1.05, s_ * .19), max(1.25, s_ * .24)
            ww, wh = max(.55, cw * .5), max(.65, ch * .52)
            share, v = on * (dim if not late else .28), y - H + ch * .35
            blinds = r.random()
            while v + wh < y - ch * .2:
                u = x + cw * .3
                while u + ww < b - cw * .1:
                    if r.random() < share:
                        c = r.choice(z if r.random() < .84 else rich)
                        box(e, u, v, u + ww, v + wh, hx(c, r.uniform(.45, 1.)))
                        if s_ > 9 and r.random() < .4:
                            box(e, u, v + wh * .55, u + ww, v + wh, hx(c, .28))
                    elif s_ > 7:
                        box(d, u, v, u + ww, v + wh, hx(wall, .62))
                    u += cw
                v += ch
            if z is neon and r.random() < .24 * (dim if late else 1) and s_ > 3.4:       # signs of the Neon Mile
                c = r.choice(neon)
                u, v = x + (b - x) * r.uniform(.1, .5), y - H * r.uniform(.5, .95)
                box(e, u, v, u + s_ * r.uniform(.14, .5), v + s_ * r.uniform(.10, .34), hx(c, .85))
            if r.random() < .75 * (1 if not late else .6):    # street lamp at the corner
                box(e, a - .3, y - max(.4, .05 * s_), a - .3 + max(.55, .06 * s_), y + max(.2, .02 * s_), lamp)
            x = a
        # promenade: the unbroken row of lamps along the water, with the one hole in it
        if i == 0:
            x = 0.
            while x < W:
                if not -64 < x - PIER < 46:
                    box(e, x, coast[int(x)] - 1.0, x + 1.0, coast[int(x)] + .1, hx('#ffe0a0', 1. if not late else .7))
                    box(e, x + .2, coast[int(x)] - 3.2, x + .8, coast[int(x)] - 2.0, hx('#ffc070', .35))       # its reflection on the water
                x += 5.12
    for p, p2 in ave:                                         # the avenues themselves: lit asphalt, two strings of lamps, cars going home
        T = [i / 90 for i in range(91)]
        Y = lambda t: SHORE + 1.5 + 250 * t ** 1.55
        X_, wd = (lambda t: p + (p2 - p) * t), (lambda t: 1.0 + 9. * t ** 1.35)
        for o in (0, -W, W):
            P = lambda x, y: ((x + o) * q, (y - y0) * q)
            d.polygon([P(X_(t) - wd(t), Y(t)) for t in T] + [P(X_(t) + wd(t), Y(t)) for t in T[::-1]], fill=hx(hexmix(near, '#e89048', .34 if not late else .14)))
        t = .004
        while t < 1:
            c = lamp
            z = .5 + 1.1 * t
            for sd in (-1, 1):
                box(e, X_(t) + sd * wd(t) - z / 2, Y(t) - z, X_(t) + sd * wd(t) + z / 2, Y(t), c)
            if r.random() < .75 * dim:
                sd = r.choice((-1, 1))
                u = X_(t) + sd * wd(t) * .4
                box(e, u - z * .5, Y(t) - z * .4, u + z * .5, Y(t), hx('#fff4d8' if sd < 0 else '#ff4a3a', .9))
            t += .010 + .012 * t
    a = np.asarray(im.resize((int(W * den), int((y1 - y0) * den)), Image.LANCZOS)).astype(np.float32) / 255
    L = np.asarray(li.resize((int(W * den), int((y1 - y0) * den)), Image.LANCZOS)).astype(np.float32) / 255
    c, al = a[..., :3], a[..., 3]
    c = np.where(al[..., None] > .02, c / np.maximum(al[..., None], .02), 0) if False else c
    H = c.shape[0]
    yy = (y0 + (np.arange(H, dtype=np.float32) + .5) / den)[:, None]
    g = sum(k * nd.gaussian_filter(L, (s_ * den, s_ * den, 0), mode=('nearest', 'wrap', 'nearest')) for s_, k in ((1.1, .9), (4., 1.5), (13., 1.5)))
    on = (al > .5)[..., None]
    c = c + (1 - c) * np.clip(g * (.55 if not late else .5), 0, .85)
    n = fractal(int(W * den), H, 5, 16, np.random.default_rng(3), 5)          # breath of the city: thin mist that lies in the streets
    mist = smooth(.5, .72, n) * smooth(SHORE, SHORE + 20, yy) * .24
    c = c + (post.rgbf('#6f8cc8' if not late else '#4a3c78') - c) * mist[..., None]
    c = c + (1 - c) * np.clip(L * 1.25, 0, 1)
    al = np.clip(np.maximum(al, np.clip(g.max(-1) * 1.4 + L.max(-1) * 1.5, 0, 1) * (al < .5)), 0, 1)
    al = np.where(yy > SHORE + 6, 1., al)
    return np.concatenate([np.clip(c, 0, 1), al[..., None]], -1).astype(np.float32)


def city_below(W, y0, y1, den):
    """all of Bellwether from above: amber Old Quarter at the left, the Neon Mile right of the middle, the Ironworks at the right, one black gap"""
    return _city(W, y0, y1, den)


def city_late(W, y0, y1, den):
    return _city(W, y0, y1, den, True)


# ---------------------------------------------------------------------------------------------- the pier, once they have switched it on again
LIT = 'a4_lights_done | act4_done'
HUB = (PIER - 34 + 108 * .755, SHORE + 3 - 19 * .755 - 14.5)   # the wheel of _city: its axle, its radius
RAD = 12.
DECK = lambda t, up=0.: (PIER - 34 + 108 * t, SHORE + 3 - 19 * t - up)
GOLDS, ROSES = ('#ffe8a8', '#ffb848'), ('#ff8ac0', '#8ae8ff', '#ffd060')                                # the bulbs of the wheel, as Kettle Street sees them


def _shine(e, den, parts):
    """lamps on black -> the light they make: core, halo, air. Float RGB"""
    from PIL import Image, ImageFilter
    L = np.zeros((e.height, e.width, 3), np.float32)
    for rad, k in parts:
        q = max(1, int(rad * den / 5))
        b = e.resize((max(1, e.width // q), max(1, e.height // q)), Image.BOX).filter(ImageFilter.GaussianBlur(rad * den / q)) if rad else e
        L = 1 - (1 - L) * (1 - np.clip(np.asarray(b.resize(e.size, Image.BICUBIC), np.float32) / 255 * k, 0, 1))
    return L


def _over(c, a, L):
    """light laid over a drawing with alpha -> RGBA picture"""
    from PIL import Image
    t = 1 - (1 - c * a[..., None]) * (1 - L)
    al = 1 - (1 - a) * (1 - L.max(-1))
    al = np.where(al < .012, 0, al)
    return Image.fromarray((np.concatenate([np.clip(t / np.maximum(al, 1e-3)[..., None], 0, 1), al[..., None]], -1) * 255 + .5).astype(np.uint8))


@art2d.cached
def pier_png(den=8, x0=PIER - 92, y0=80., w=186, h=84):
    """the black gap with its lamps on: stalls under strings of bulbs on the shore, the beads of the deck, the carousel's dome, the lantern at
    the end, and what the sea makes of all that"""
    from PIL import Image, ImageDraw
    r, W, H = random.Random(12), int(w * den), int(h * den)
    im, li = Image.new('RGBA', (W, H)), Image.new('RGB', (W, H))
    d, e = ImageDraw.Draw(im), ImageDraw.Draw(li)
    P = lambda x, y: ((x - x0) * den, (y - y0) * den)
    box = lambda D, a, b, c, f, col: D.rectangle([*P(a, b), *P(c, f)], fill=col)
    dot = lambda x, y, q, c: e.ellipse([*P(x - q, y - q), *P(x + q, y + q)], fill=c)

    def string(a, b, sag, step, q, cols):                     # bulbs on a wire between two points
        n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / step))
        for i in range(n + 1):
            t = i / n
            dot(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + sag * 4 * t * (1 - t), q, cols[i % len(cols)])
    # the shore: a big top, a slide with a spiral of bulbs, the arch one goes in by; before them stalls, no two alike, and a warm street
    def stall(x, y, s, w, c, f, k=.8):
        box(d, x, y - s, x + w, y, '#241a30')
        box(e, x + s * .14, y - s * .60, x + w - s * .14, y - s * .14, hex_(c, k))
        n = max(3, int(w / s * 3.2))
        for i in range(n):                                    # a striped awning
            p, q = x - .14 * s + (w + .28 * s) * i / n, x - .14 * s + (w + .28 * s) * (i + 1) / n
            d.polygon([P(p + .12 * s, y - s * 1.06), P(q - .02 * s, y - s * 1.06), P(q, y - s * .60), P(p, y - s * .60)], fill=f if i % 2 == 0 else '#c8b89c')
        if r.random() < .6:                                   # somebody is hungry
            q = r.uniform(x + s * .2, x + w - s * .3)
            box(d, q, y - s * .34, q + s * .15, y + s * .10, '#1c1426')

    def hex_(c, k):
        return tuple(int(v * 255 * k) for v in post.rgbf(c))
    for y, a, b, k in ((143.2, 56, 38, .20), (148.7, 63, 44, .30), (153.3, 68, 50, .42)):                 # pools of light on trodden ground
        for _ in range(34):
            x, q = PIER + r.uniform(-a, b), r.uniform(1.6, 5.)
            e.ellipse([*P(x - q, y - .30), *P(x + q, y + .34)], fill=hex_('#c87a44', k * r.uniform(.5, 1.)))
    x, y = PIER - 38, 148.4                                   # the big top
    d.polygon([P(x - 11, y), P(x - 11, y - 4.4), P(x - 7, y - 6.8), P(x, y - 11.5), P(x + 7, y - 6.8), P(x + 11, y - 4.4), P(x + 11, y)], fill='#3a2038')
    for i in range(-3, 4):
        d.polygon([P(x, y - 11.5), P(x + i * 3 - .8, y - 4.4), P(x + i * 3 + .8, y - 4.4)], fill='#8a4048')
        string((x, y - 11.3), (x + i * 3.6, y - 4.6 - .5 * (3 - abs(i))), .7, 1.5, .24, GOLDS)
    string((x - 11, y - 4.4), (x + 11, y - 4.4), 0, 1.25, .28, GOLDS)
    for i in range(-3, 4):
        box(e, x + i * 3 - .5, y - 3.2, x + i * 3 + .6, y - .4, hex_('#ffb060', .42 + .16 * (i % 2)))
    box(e, x - 1.6, y - 3.6, x + 1.6, y - .1, hex_('#ffd890', .85))
    dot(x, y - 12.4, .5, '#ff8ac0')
    x, y = PIER + 27, 149.0                                   # the slide
    d.polygon([P(x - 2.9, y), P(x - 1.6, y - 13), P(x + 1.6, y - 13), P(x + 2.9, y)], fill='#4a2438')
    d.polygon([P(x - 2.3, y - 13), P(x, y - 16), P(x + 2.3, y - 13)], fill='#8a3a40')
    for i in range(44):
        t = i / 43
        q = 1.7 + 2.2 * t
        if math.sin(t * 25) > -.35:
            dot(x + q * math.cos(t * 25), y - 12.6 + 12 * t, .27, GOLDS[i % 2])
    dot(x, y - 16.4, .5, '#8ae8ff')
    for x, wd, c, k in ((-58, 5.4, '#ffb858', .6), (-22, 4.6, '#ff9c58', .7), (-15.5, 6.2, '#ffd68c', .6), (3, 5.2, '#ffb858', .7), (10.4, 7.6, '#ff8a78', .55), (34, 5.6, '#ffcf70', .65)):
        stall(PIER + x, 148.4, 3.4, wd, c, r.choice(('#a83440', '#2a7a84', '#b8842c')), k)
    x = PIER - 70
    for wd, c, gap in ((6.4, '#ffb858', 2.2), (5.0, '#ff9c58', 4.6), (9.0, '#ffd68c', 1.4), (5.6, '#ff9a80', 5.2), (7.2, '#ffcf70', 1.8), (5.2, '#ffb050', 17.5), (6.0, '#ffd68c', 2.6), (8.6, '#ff9c58', 1.6), (5.4, '#ffcf70', 5.4),
                      (6.6, '#ffb858', 0)):
        stall(x, 152.8 + r.uniform(-.5, .3), r.uniform(4.0, 5.0), wd, c, r.choice(('#a83440', '#2a7a84', '#b8842c', '#74407e')), r.uniform(.62, .9))
        x += wd + gap
    for a, b, y, g, q in ((-66, -12, 146.6, 9.5, .26), (4, 48, 146.2, 8.5, .26), (-20, 22, 141.2, 7., .22), (-60, -28, 139.8, 8., .2), (28, 44, 140.4, 8., .2)):      # bulbs from pole to pole
        n = max(1, round((b - a) / g))
        for i in range(n):
            string((PIER + a + (b - a) * i / n, y), (PIER + a + (b - a) * (i + 1) / n, y), 1.5, 1.2, q, GOLDS)
    x, y = PIER - 4, 153.4                                    # the arch
    for i in range(25):
        t = math.pi * i / 24
        dot(x + 6.6 * math.cos(t), y - 4.6 - 6.6 * math.sin(t), .42, GOLDS[i % 2])
    for s in (-6.6, 6.6):
        string((x + s, y - 4.6), (x + s, y), 0, 1.0, .36, GOLDS)
    string((x - 5.6, y - 5.2), (x + 5.6, y - 5.2), -1.2, 1.1, .34, ('#ff8ac0',))
    # the deck: beads along its edge, lamps on posts, loops from lamp to lamp
    string(DECK(.02, .3), DECK(1., .3), 0, 1.7, .40, (GOLDS[1], GOLDS[0], GOLDS[1]))
    posts = [.06 + .094 * i for i in range(11)]
    for a, b in zip(posts, posts[1:]):
        string(DECK(a, 4.4), DECK(b, 4.4), 1.5, 1.15, .24, GOLDS)
    for t in posts:
        dot(*DECK(t, 4.6), .62, '#fff0c8')
    for t, a, b in ((.16, 5, 7), (.21, 5, 7), (.30, 9, 4), (.52, 7, 3.4), (.60, 6, 4), (.90, 6, 3)):    # gate towers and stalls
        x, y = DECK(t)
        box(e, x - a * .34, y - b * .52, x + a * .34, y - .5, r.choice(('#ffb858', '#ffd08a', '#ff9c60')))
        string((x - a / 2, y - b * .62), (x, y - b * 1.02), 0, .9, .26, GOLDS)
        string((x, y - b * 1.02), (x + a / 2, y - b * .62), 0, .9, .26, GOLDS)
    x, y = DECK(.40)                                          # the carousel
    box(e, x - 5.6, y - 3.3, x + 5.6, y - .5, '#ffc268')
    for i in range(6):                                        # horses, passing the light
        box(d, x - 5 + i * 1.9, y - 2.4, x - 4.1 + i * 1.9, y - .9, '#5a3020')
    for i in range(7):
        t = math.pi * (i + .5) / 7
        string((x, y - 8.6), (x + 6.5 * math.cos(t), y - 4.0 - .9 * math.sin(t)), -.7 * math.sin(t), 1.0, .25, GOLDS)
    dot(x, y - 10.8, .55, '#ff9ab8')
    for s in (-6.5, 6.5):                                     # the legs of the wheel
        string((HUB[0], HUB[1] + 2), (HUB[0] + s, HUB[1] + 14.4), 0, 1.6, .28, (GOLDS[1],))
    x, y = DECK(.985)                                         # the lantern at the very end
    box(e, x - .8, y - 7.6, x + .8, y - 5.8, '#fff4d8')
    a = np.asarray(im, np.float32) / 255
    L = _shine(li, den, ((0, 1.), (.32, .95), (1.1, .75), (3.6, .55), (10., .42)))
    # the sea takes every lamp of the deck and draws it long, and the waves cut it to pieces
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) / den
    xx, yy = xx + x0, yy + y0
    t = (xx - (PIER - 34)) / 108
    top = SHORE + 3 - 19 * t + 1.2
    shore = SHORE + 1.6
    g = np.random.default_rng(4)
    n = np.asarray(Image.fromarray((g.random((int(h * 1.6), w // 7)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
    col = np.asarray(Image.fromarray((g.random((1, w // 2)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
    q = np.clip((yy - top) / 15, 0, 1)
    k = smooth(0, .8, yy - top) * (1 - q) ** 1.5 * smooth(shore + .4, shore - 1.2, yy) * smooth(.12, .30, t) * smooth(1.06, .97, t)
    k = k * smooth(.36, .66, n) * (.45 + .75 * smooth(.35, .75, col)) * (1 + 1.1 * np.exp(-((xx - HUB[0]) / 9) ** 2))
    L = 1 - (1 - L) * (1 - np.clip(k, 0, .95)[..., None] * post.rgbf('#ffb654'))
    # warm air: round the wheel, and low over everything
    air = .30 * np.exp(-(((xx - HUB[0]) / 21) ** 2 + ((yy - HUB[1]) / 17) ** 2)) + .22 * np.exp(-(((xx - PIER) / 52) ** 2 + ((yy - 143) / 13) ** 2))
    edge = np.clip(np.minimum(np.minimum(xx - x0, x0 + w - xx), np.minimum(yy - y0, y0 + h - yy)) / 16, 0, 1)
    L = 1 - (1 - L) * (1 - (air * edge)[..., None] * post.rgbf('#ff9a4c'))
    return _over(a[..., :3], a[..., 3], L)


@art2d.cached
def rim_png(den=12, q=16.):
    """the wheel's own bulbs, the middle of the picture is the axle: it turns"""
    from PIL import Image, ImageDraw
    n = int(2 * q * den)
    li = Image.new('RGB', (n, n))
    e = ImageDraw.Draw(li)
    at = lambda R, t: ((q + R * math.cos(t)) * den, (q + R * math.sin(t)) * den)

    def dot(R, t, s, c):
        x, y = at(R, t)
        e.ellipse([x - s * den, y - s * den, x + s * den, y + s * den], fill=c)
    for R, w, c in ((RAD, .34, '#a8642c'), (RAD * .82, .18, '#7a4620')):
        e.ellipse([(q - R) * den, (q - R) * den, (q + R) * den, (q + R) * den], outline=c, width=int(w * den))
    for i in range(12):
        t = math.pi * i / 6
        e.line([at(0, t), at(RAD, t)], fill='#6a3c1c', width=int(.16 * den))
        for k in range(5):
            dot(RAD * (.24 + .145 * k), t, .27, ROSES[i % 3])
    for i in range(36):
        dot(RAD, math.pi * i / 18, .46 if i % 3 == 0 else .36, GOLDS[i % 2])
    for i in range(8):
        dot(1.5, math.pi * i / 4, .30, GOLDS[0])
    dot(0, 0, .6, '#fff4d8')
    L = _shine(li, den, ((0, 1.), (.30, .95), (1.0, .7), (3.0, .5)))
    return _over(np.zeros_like(L), np.zeros(L.shape[:2], np.float32), L)


@art2d.cached
def wink_png(seed, den=8, x0=PIER - 64, y0=112., w=142, h=44):
    """a handful of bulbs a little brighter than the others, for a second"""
    from PIL import Image, ImageDraw
    r = random.Random(seed)
    li = Image.new('RGB', (int(w * den), int(h * den)))
    e = ImageDraw.Draw(li)
    pts = [DECK(.06 + .094 * i, 4.6) for i in range(11) if i % 2 == seed % 2]
    pts += [(r.uniform(PIER - 56, PIER + 40), r.choice((137.4, 140.6, 144.5))) for _ in range(7)] + [DECK(r.uniform(.05, .95), .3) for _ in range(4)]
    for x, y in pts:
        x, y, s = (x - x0) * den, (y - y0) * den, r.uniform(.42, .66) * den
        e.ellipse([x - s, y - s, x + s, y + s], fill=r.choice(('#fff6dc', '#ffe8a8', '#ffd0a0')))
    L = _shine(li, den, ((0, 1.), (.5, 1.), (1.6, .9), (4.2, .8)))
    return _over(np.zeros_like(L), np.zeros(L.shape[:2], np.float32), L)


def pier_open(K, dx=0., dy=0., repeat=1024, requires=LIT):
    """the pier in the layer city_below is a black gap until somebody lights it: then these pictures hang on the same parallax. dx, dy = how far this
    room has moved the layer; repeat = its width where it repeats, None where it hangs once"""
    from kit import skysea as ss
    more = dict(parallax=.12, requires=requires, **({'repeat': repeat} if repeat else {}))

    def hang(n, kind, f, x, y, w, h, d, **m):
        c = geo.card(f, X(x + dx), Z(y + dy, d), w / 28., h / 26.63, d, name=n + ' noink flat')
        c.data.materials[0] = ss.shown(K, f)
        c.visible_diffuse = c.visible_glossy = c.visible_shadow = False
        K.sprite(n, kind, x + dx, y + dy, [c], **dict(more, **m))
    hang('pier_lit', 'drift', pier_png(), PIER + 1, 122, 186, 84, 62., to=[0, 0])
    hang('pier_rim', 'spin', rim_png(), HUB[0], HUB[1], 32, 32, 61., speed=4.5, squash=1.)
    for i, per in enumerate((3.4, 4.7)):
        hang(f'pier_wink{i}', 'flicker', wink_png(i + 1), PIER + 7, 134, 142, 44, 60. - i, pattern='blink', period=per, duty=.55, phase=.3 * i)


# ---------------------------------------------------------------------------------------------- cloud below the edge
def _cloud(W, y0, y1, den, light_, shade_, rim, deep):
    """painted twice, before black and before white: the difference is its transparency"""
    out = []
    for bg in (0., 1.):
        s = Sky(W, y0, y1, den, 37)
        s.a[:] = bg
        s.bank(196, 6, (190, 330), (16, 26), light_, shade_, 5, x0=60, rim=rim, deep=deep, sun=(-.3, -.8, .5), alpha=.55)
        s.bank(218, 6, (230, 380), (24, 38), light_, shade_, 6, x0=140, rim=rim, deep=deep, sun=(-.3, -.8, .5), alpha=.92)
        s.bank(246, 7, (240, 360), (34, 46), shade_, deep, 5, x0=20, rim=light_, deep=deep, sun=(-.3, -.8, .5), alpha=.96)
        s.mix(deep, smooth(222, 252, s.yy) * np.ones((1, s.w), np.float32))
        out.append(s.a.copy())
    al = np.clip(1 - (out[1] - out[0]).mean(-1), 0, 1)
    c = np.where(al[..., None] > .01, out[0] / np.maximum(al[..., None], .01), post.rgbf(shade_))
    return np.concatenate([np.clip(c, 0, 1), al[..., None]], -1).astype(np.float32)


def cloud(W, y0, y1, den):
    """a slow bank just below the edge of the Plaza, its tops lit cold from the granite above"""
    return _cloud(W, y0, y1, den, '#b4c8ec', '#4c68a8', '#e8f2ff', '#26397a')


def cloud_late(W, y0, y1, den):
    return _cloud(W, y0, y1, den, '#6a5c98', '#2e2556', '#a894c8', '#150f30')


# ---------------------------------------------------------------------------------------------- tower and hill (built)
def _air(K, late=False):
    if late:
        rig.sky('#2a2668', '#5a4684', '#2c2444', .95)
        sun((-.5, .8, -.8), .8, '#a8a8ff', 10.)
    else:
        rig.sky('#2c50b4', '#98a4cc', '#3c4668', 1.15)
        sun((.5, .8, -.9), 1.5, '#b8ccff', 10.)
        sun((.3, .75, .10), .35, '#ffb888', 16.)


def tower(K):
    """the Greyline tower close by: its crown stands over the roofs, cold white"""
    _air(K)
    sk.Strip(K, 7, .62).at(500, sw.crown_tower, w=66, top=-12, y=5., z=-8.).build()


def _half_tower(g, x, r, k, y=0., w=66, top=-12, z=-8.):
    """one in the morning: the left half of the crown still burns, the right half has been switched off, somebody is always still there"""
    sw.crown_tower(g, x, r, k, y=y, w=w, top=top, z=z, lit=False, somebody=True)
    e, W, h = k / .62, w / core.S, sk.ztop(top, y)
    cr = 1.75 * W
    zc = h - cr
    for i in range(7):
        z0, z1 = zc + cr * .80 * i / 7, zc + cr * .80 * (i + 1) / 7
        g.box(x - W * .40 * (1 - .03 * i), x - W * .05, y + W * .16, y + W * .3, z0, z1, emit(hexmix('#dce8ff', '#5f7cc0', i / 7), 2.4 * (1 - .10 * i), 1.8 - .2 * i))
    sp.halo(x - W * .2, zc + cr * .42, W * 1.7, '#98b0f0', .26, y - .06, p=2.2)


def tower_late(K):
    _air(K, True)
    sk.Strip(K, 7, .62).at(500, _half_tower, w=66, top=-12, y=5., z=-8.).build()


def _crest(x):
    """screen line of the hill's top at x of the layer: a table mountain with two shoulders"""
    x = x % 1024
    pts = [(0, 138), (90, 126), (190, 108), (300, 88), (400, 72), (560, 68), (660, 82), (760, 102), (860, 120), (950, 134), (1024, 138)]
    for (a, p), (b, q) in zip(pts, pts[1:]):
        if a <= x <= b:
            t = (x - a) / (b - a)
            return p + (q - p) * t
    return 134


def _villa(g, x, r, k, y=0., z=0., w=1.2, h=.55, lit=.4, late=False):
    """a pale villa for somebody who is at another one tonight: columns, a flat roof, a lamp on a timer"""
    wall, tr, dk = stone('#dfe2ea', .8, .15, .1, False, .02), stone('#f2f2f4', .7, .1, .1, False, .02), flat('#28325a', .2, .6)
    warm = emit('#ffd9a0', 2.6, 1.7) if not late else emit('#ffc080', 1.6, 1.1)
    a, b, d = x - w / 2, x + w / 2, .55
    g.box(a, b, y, y + d, z, z + h, wall)
    g.box(a - .06, b + .06, y - .08, y + d, z + h, z + h + .045, tr)
    s_ = r.choice((-1, 1))
    c, e = (a + w * .12, a + w * .55) if s_ > 0 else (b - w * .55, b - w * .12)
    if r.random() < .75:
        g.box(c, e, y + .06, y + d, z + h, z + h * 1.62, wall)
        g.box(c - .05, e + .05, y, y + d, z + h * 1.62, z + h * 1.62 + .04, tr)
        for i in range(2):
            u = c + (e - c) * (i + .5) / 2
            g.quad(u - .06, u + .06, z + h * 1.15, z + h * 1.48, y + .055, warm if r.random() < lit else dk)
    n = max(3, int(w / .24))
    for i in range(n):
        u = a + w * (i + .5) / n
        g.quad(u - .062, u + .062, z + h * .16, z + h * .82, y - .004, warm if r.random() < lit else dk)
        g.box(u + w / n / 2 - .018, u + w / n / 2 + .018, y - .07, y - .03, z, z + h, tr)


def _cypress(g, x, y, z, h, r):
    m = leaf(*r.choice((('#1c4a3c', '#2c6048'), ('#204440', '#2e5c50'))))
    g.lathe([(0, 0), (h * .13, h * .10), (h * .15, h * .3), (h * .09, h * .7), (0, h)], x, y, z, m, 8)


def _wood(g, late=False):
    """what stands against the sky along the crest: umbrella pines, round crowns and cypresses in groves, so the hill ends in leaves and not in lawns"""
    r = random.Random(41)
    tones = [leaf(a, b) for a, b in (('#1c4a3c', '#2c6048'), ('#24523f', '#3a7050'), ('#1e463e', '#30625a'))]
    bark = flat('#2a3048' if late else '#34405e', .9)
    u = 0.
    while u < 1024:
        grove = .5 + .5 * math.sin(u * .043 + 1.) * math.sin(u * .017 + 2.2)                  # tall and close here, low and thin there
        h = (.48 + .76 * grove) * r.uniform(.74, 1.22)
        d = 16.8 + r.uniform(0., 1.3)
        z = sk.ztop(_crest(u) - 3 + r.uniform(-3, 4), 16.7) - .1
        m, kind = r.choice(tones), r.choice(('pine', 'round', 'round', 'cypress') if grove > .45 else ('round', 'round', 'cypress'))
        sd = r.randrange(1 << 20)
        for off in (-1024, 0, 1024):
            if -60 < u + off < 1084:
                x = X(u + off)
                if kind == 'pine':
                    lean = (sd % 7 - 3) * .03
                    g.tube([(x, d, z - .4), (x + lean * h, d, z + h * .72)], .022, bark, 5)
                    for q, (dx, dz, k_) in enumerate(((0., 0., 1.), (-.26, -.07, .62), (.25, -.05, .66))):
                        c = h * k_
                        g.lathe([(0, 0), (c * .30, c * .03), (c * .40, c * .12), (c * .33, c * .22), (c * .15, c * .29), (0, c * .31)], x + (lean + dx) * h, d + .05 * q, z + h * (.68 + dz), m, 10)
                elif kind == 'round':
                    for q, (dx, dz, k_) in enumerate(((0., 0., 1.), (-.24, -.04, .70), (.22, -.10, .74))):
                        c = h * k_ * .86
                        g.lathe([(0, 0), (c * .24, c * .10), (c * .36, c * .38), (c * .31, c * .68), (c * .17, c * .90), (0, c)], x + dx * h, d + .06 * q, z + dz * h, m, 10)
                else:
                    _cypress(g, x, d, z, h * 1.25, random.Random(sd))
        u += r.uniform(3.4, 7.5) * (1.25 - .5 * grove)


def _upper_station(g, late=False):
    """where the hill car arrives: a little hall at the upper end of the TRACK, its mouth lit, a clock nobody up there needs, a lamp on the roof"""
    x, y = TRACK[1]
    d = 3.0
    z, x = sk.ztop(y + 5, d), X(x) - .28
    wall, trim, dark = stone('#dfe2ea', .8, .15, .1, False, .02), stone('#f2f2f4', .7, .1, .1, False, .02), flat('#28325a', .5)
    warm = emit('#ffd9a0', 3., 1.9) if not late else emit('#ffb070', 1.4, 1.)
    g.box(x - .62, x + .62, d, d + 1.1, z - .25, z + .52, wall)
    g.box(x - .70, x + .70, d - .06, d + 1.1, z + .52, z + .57, trim)
    g.poly([(x - .70, d - .05, z + .57), (x + .70, d - .05, z + .57), (x, d - .05, z + .92)], trim)
    g.poly([(x - .52, d - .06, z + .60), (x + .52, d - .06, z + .60), (x, d - .06, z + .86)], wall)
    g.ball(x, d - .08, z + .70, .075, emit('#e6f0ff', 4., 2.2) if not late else dark, 10)
    g.box(x - .06, x + .50, d - .02, d - .005, z - .05, z + .40, warm)                          # the mouth, on the side the car comes from
    for u in (-.10, .54):
        g.box(x + u - .035, x + u + .035, d - .07, d, z - .25, z + .52, trim)
    for u in (-.50, -.30):
        g.quad(x + u - .06, x + u + .06, z + .10, z + .38, d - .005, warm if u < -.4 else dark)
    g.tube([(x, d + .4, z + .9), (x, d + .4, z + 1.18)], .012, dark, 5)
    g.ball(x, d + .4, z + 1.2, .036, emit('#ff6a58', 6., 2.6), 8)


def _hill(K, late=False):
    """terraces from the crest down: each a clipped hedge on a pale wall with villas, cypresses, pools; the track of the incline climbs through them"""
    _air(K, late)
    r = random.Random(12)
    g = G('hill')
    wall = stone('#a4acc4' if not late else '#8a84a8', .85, .4, .2, False, .05, blocks=(.5, .16))
    cap = stone('#d8dcea', .8, .1, .1, False, .02)
    hedge, lawn = leaf('#2c6a4c', '#4a8a5a'), leaf('#3c7a54', '#4c8a5e')
    pool = emit('#5ad8e8', 1.6, 1.25)
    lampm = emit('#e6f0ff', 6., 2.6)
    W = K.W
    for j in range(9):
        d = 15. - j * 1.35
        u = 0.
        while u < W - 1:
            q = min(r.uniform(54, 104), W - u)
            if W - u - q < 50:
                q = W - u
            m = u + q / 2
            y = _crest(m) + j * 16 + r.uniform(-5, 5)
            if y < 236:
                z = sk.ztop(y, d)
                hh = r.uniform(.30, .5)
                kind = r.choice(('villa', 'villa', 'pool', 'trees')) if j else 'villa'
                ww = min(X(q) * .62, r.uniform(1.5, 2.5))
                cx, crowd = r.uniform(-.12, .12) * X(q), []
                for i in range(r.randint(2, 5)):
                    crowd.append((r.choice((-1, 1)) * X(q) * r.uniform(.34, .47), r.uniform(.5, 1.15), r.uniform(.4, .8)))
                sd = r.randrange(1 << 20)
                for off in (-W, 0, W):
                    if -200 < u + off < W + 200:
                        a, b = X(u + off), X(u + q + off)
                        c = (a + b) / 2
                        g.box(a, b, d, d + (2.9 if j else 1.7), z - 7, z, wall, top=lawn)      # no deeper: the back edge of a lawn must not show against the sky
                        g.box(a - .03, b + .03, d - .05, d + .06, z - .02, z + .06, cap)
                        g.box(a + .1, b - .1, d - .16, d - .01, z - 7, z - hh, hedge)
                        if kind == 'villa':
                            _villa(g, c + cx, random.Random(sd), .3, d + .9, z, ww, r.uniform(.5, .5) + (sd % 5) * .04, .5 if not late else .12, late)
                        elif kind == 'pool':
                            g.box(c - ww * .4, c + ww * .4, d + .4, d + 1.7, z, z + .02, cap)
                            g.quadz(c - ww * .36, c + ww * .36, d + .55, d + 1.5, z + .03, pool if not late else flat('#1c3a5a', .1, .8))
                            _villa(g, c + ww * .1, random.Random(sd), .3, d + 2.4, z, ww * .55, .42, .5 if not late else 0., late)
                        for dx, dy, h in crowd:
                            _cypress(g, c + dx, d + dy, z, h * 1.3, random.Random(sd))
                        if sd % 3 == 0 and not late:
                            g.ball(a + .3, d + .1, z + .22, .035, lampm, 6)
                            g.tube([(a + .3, d + .1, z), (a + .3, d + .1, z + .2)], .010, flat('#28305a'), 4)
            u += q
    # the incline: a straight cut through all of it, two rails, a lamp at every tenth sleeper
    (x0, y0), (x1, y1) = TRACK
    d = 3.2
    rail, tie = metal('#c8d0e0', .3, 0., .1), flat('#3a4468', .8)
    for off in (-W, 0, W):
        a, b = (X(x0 + off), sk.ztop(y0, d)), (X(x1 + off), sk.ztop(y1, d))
        n = 46
        for w in (-.13, .13):
            g.tube([(a[0] + w, d - .02, a[1]), (b[0] + w, d - .02, b[1])], .017, rail, 5)
        dx, dz = (b[0] - a[0]), (b[1] - a[1])
        g.poly([(a[0] - .42, d + .05, a[1] - .06), (a[0] + .42, d + .05, a[1] - .06), (b[0] + .42, d + .05, b[1] - .06), (b[0] - .42, d + .05, b[1] - .06)], flat('#56628e' if not late else '#3c345e', .9))
        for i in range(n):
            t = i / (n - 1)
            x, z = a[0] + dx * t, a[1] + dz * t
            g.box(x - .22, x + .22, d, d + .03, z - .02, z + .02, tie)
            if i % 5 == 0:
                g.tube([(x + .40, d - .02, z - .05), (x + .40, d - .02, z + .26)], .010, tie, 4)
                g.ball(x + .40, d - .03, z + .29, .034, lampm if not late else emit('#ff9a70', 3., 1.8), 6)
                if not late:
                    sp.halo(x + .40, z + .29, .34, '#cfe0ff', .28, d - .05)
    _upper_station(g, late)
    _wood(g, late)
    g.build()


def hill(K):
    """the hill of the rich: six terraces of clipped green and white villas and the straight cut of the incline between them (see TRACK)"""
    _hill(K)


def hill_late(K):
    _hill(K, True)


# ---------------------------------------------------------------------------------------------- other people's gardens (the ride)
def roofs(K):
    """slate roofs and chimneys of the villas half way up, attic windows, a weathercock, cypresses between them"""
    from kit import marble
    _air(K)
    st = sk.Strip(K, 41, .55)
    for y0, d in ((66, 9.), (150, 5.), (238, 1.)):
        st.row(marble.villa_roof, (84, 150), gaps=.35, gap=(12, 30), y=d, base=y0)
        st.at(512, marble.terrace, y=d + 1.4, w=1024, base=y0 + 8, depth=5., wall=False)
    st.build()


def gardens(K):
    """what the summer car goes past at arm's length: garden walls and on them a table laid for two, a gardener asleep, a dog that cannot believe it, a
    swimming pool with one shoe, washing that nobody was meant to see, a kitchen window. Three terraces, foot lines 100, 192 and 284"""
    from kit import marble
    _air(K)
    st = sk.Strip(K, 19, .85)
    kinds = [('table', 'topiary', 'kitchen', 'pool', 'swing', 'washing'), ('dog', 'table', 'pool', 'gardener', 'washing', 'kitchen'), ('pool', 'gardener', 'topiary', 'dog', 'kitchen', 'table')]
    for j, (y0, d) in enumerate(((100, 8.), (192, 4.), (284, 0.))):
        st.at(512, marble.terrace, y=d, w=1024, base=y0)
        for i in range(6):
            st.at((i + .5) * 1024 / 6 + (j * 47) % 80, marble.garden, y=d, base=y0, w=1024 / 6 - 14, kind=kinds[j][i])
    st.build()
