"""The night over Lamplight Pier: skies, sea, the coast of the town, the far wheel and mist, painted for the four hours of the boardwalk.

    LAYERS = pick('night', 'sea', 'coast', 'wheel')        # district/boardwalk.py hands these pictures to the rooms
    turn(K, 'night', 'midway')                             # the lit wheel really turns (with pick(.., still=False))
    behind(K, 'dusk', 120, 480, d=6)                       # the same view behind panes of glass, inside a set
    afloat(K, 'barge', 420, 158, 'night')                  # something small that drifts over the horizon

It is one night: the same clouds four times, the ship sails from right to left, the stars turn round the pole (400, 60) from eleven until
four, the Plough goes under it, the moon sets. hour is dusk, night, dark or dawn. Horizon = line 150."""
import functools
import hashlib
import math
import os
import random

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from scipy import ndimage as nd

from kit import art2d
from kit import street as st
from kit.arch import *
from scn import post
from scn.all import *
from scn.skypaint import Sky, fractal, smooth

HZ = 150                                                     # screen line of the horizon
SHIP = dict(dusk=612, night=540, dark=404, dawn=296)         # the far ship sails west all night
SUNS = dict(dusk=(236, 140.5), dawn=(640, 141.))             # where the sun stands in the layer (parallax .05); at dawn it comes up behind Rosie's, seen from Wheel Pier
MOON = (158, 119)
LIT = ('night', 'dawn')


# ---------------------------------------------------------------------------------------------- brushes
def _rgb(c):
    return np.array(post.rgbf(c), np.float32)


def _ramp(v, *stops):
    """colours along v: stops = (value, colour)"""
    c = np.stack([_rgb(q) for _, q in stops])
    x = [q for q, _ in stops]
    return np.stack([np.interp(v, x, c[:, i]) for i in range(3)], -1).astype(np.float32)


def _steps(v, n, soft=.22):
    """a few flat tones with short passages between them, the way gouache is laid on"""
    f = np.clip(v, 0, 1) * n
    i = np.floor(f)
    return (i + smooth(.5 - soft, .5 + soft, f - i)) / n


def _into(a, c, k):
    a += (c - a) * np.clip(k, 0, 1)[..., None]


# ---------------------------------------------------------------------------------------------- clouds: one night, one set of clouds
# centre x, base line, width, height, slope
CLOUDS = [(352, 66, 640, 44, -.050), (846, 40, 470, 42, .035), (96, 20, 330, 26, -.03), (668, 100, 330, 19, -.03), (1000, 98, 260, 14, .02),
          (150, 104, 250, 12, .015), (420, 124, 300, 8, 0), (800, 126, 330, 7, 0), (60, 133, 230, 4.5, 0), (560, 138, 260, 3.6, 0)]


@functools.lru_cache(2)
def _clouds(W, y0, y1, den):
    """thickness of the clouds 0..1 and the thin high veils, both without a seam in x"""
    s = Sky(W, y0, y1, den, 77)
    g = np.random.default_rng(77)
    big = fractal(s.w, s.h, 9, 16, g, 5, .56) - .5
    fine = fractal(s.w, s.h, 26, 74, g, 5, .60) - .5
    warp = fractal(s.w, s.h, 14, 20, g, 3) - .5
    T = np.zeros((s.h, s.w), np.float32)
    for x, y, w, h, slope in CLOUDS:
        u = s._dx(x) + warp * 40
        v = s.yy - y - slope * u + warp * h * .9
        t = np.abs(u) / (w / 2)
        up = h * (1.05 - .55 * t ** 1.5) * (1 + big * 1.6)
        e = 1 - t ** 2.4 - np.where(v < 0, (np.maximum(-v, 0) / np.maximum(up, 1)) ** 1.5, (v / (h * .20 + 1.2)) ** 2)
        T = np.maximum(T, np.clip(e * .95 + big * 1.15 + fine * 1.55 - .06, 0, 1) * (e > -1.4))
    T = smooth(.06, .80, T)
    shred = fractal(s.w, s.h, 34, 96, g, 5, .6)               # small torn pieces between the big ones
    lane = np.exp(-((s.yy - 84 + big * 60) / 26) ** 2) + np.exp(-((s.yy - 6 + big * 40) / 18) ** 2)
    T = np.maximum(T, smooth(.66, .84, shred + big * .9) * np.clip(lane, 0, 1) * .7)
    veil = fractal(s.w, s.h, 5, 34, g, 6, .60)
    sh = (np.sin(np.linspace(0, 5, s.h)) * 40 * den).astype(int)
    veil = np.stack([np.roll(veil[i], sh[i]) for i in range(s.h)])
    comb = fractal(s.w, s.h, 70, 30, g, 3)
    V = smooth(.52, .80, veil + (comb - .5) * .16) * smooth(-40, 0, s.yy) * (1 - smooth(70, 120, s.yy))
    H = T * (.35 + 1.3 * fractal(s.w, s.h, 30, 36, g, 4, .56)) # billows: a height for every place of the cloud
    return T.astype(np.float32), V.astype(np.float32), nd.gaussian_filter(H, .9 * den, mode=('nearest', 'wrap')).astype(np.float32)


def _lit(s, T, H, at, reach=1., flat=.40, k=1.5):
    """how much light from the point `at` arrives in the clouds (1 = nothing stands in between), and how far every billow turns towards it"""
    dx = -s._dx(at[0])
    dx, dy = dx * flat * (1 - smooth(s.W * .30, s.W * .49, np.abs(dx))), at[1] - s.yy              # opposite the light there is no left and right
    ln = np.sqrt(dx * dx + dy * dy) + 1e-3
    dx, dy = dx / ln, dy / ln
    ii, jj = np.mgrid[0:s.h, 0:s.w].astype(np.float32)
    tau = np.zeros_like(T)
    for a, b in ((1.2, 1.2), (3., 2.), (5.5, 2.8), (9., 3.8), (14., 5.), (21., 7.)):
        a *= reach * s.den
        tau += nd.map_coordinates(T, ((ii + dy * a).clip(0, s.h - 1), (jj + dx * a) % s.w), order=1, mode='nearest') * b
    a = 4.5 * s.den
    face = H - nd.map_coordinates(H, ((ii + dy * a).clip(0, s.h - 1), (jj + dx * a) % s.w), order=1, mode='nearest')
    return np.exp(-tau * k / 6.), np.clip(.5 + face * 1.9, 0, 1)


def _paint_clouds(s, at, tones, veil, reach=1., alpha=.96, k=1.5, vk=.5, flat=.40, body=.85, thin=0., fade=None):
    """tones = (value, colour) from the shaded heart to the burning edge"""
    T, V, H = _clouds(s.W, s.y0, s.y1, s.den)
    if thin:                                                 # towards morning they dissolve
        T = smooth(thin, 1., T)
    _into(s.a, _rgb(veil), V * vk)
    n = fractal(s.w, s.h, 60, 60, np.random.default_rng(3), 3) - .5
    l, face = _lit(s, T, H, at, reach, flat, k)
    v = _steps(l * .60 + (face - .30) * body + (1 - T) * .20 + n * .16, 6, .30)
    if fade is not None:                                     # a light near the ground does not reach the high ones
        v = v * fade
    _into(s.a, _ramp(v, *tones), smooth(.03, .42, T) * alpha)
    return T


# ---------------------------------------------------------------------------------------------- stars
PLOUGH = [(11.06, 61.75, 1.8), (11.03, 56.38, 2.2), (11.90, 53.69, 2.3), (12.26, 57.03, 3.0), (12.90, 55.96, 1.8), (13.40, 54.93, 2.1), (13.79, 49.31, 1.9)]
CASSIOPEIA = [(.15, 59.15, 2.2), (.68, 56.54, 2.1), (.95, 60.72, 2.1), (1.43, 60.24, 2.5), (1.91, 63.67, 3.0)]
LITTLE_BEAR = [(2.53, 89.26, 1.8), (17.54, 86.59, 3.7), (16.77, 82.04, 3.7), (15.73, 77.79, 3.7), (14.85, 74.16, 2.1), (15.35, 71.83, 2.8), (16.29, 75.76, 4.0)]
SINGLE = [(5.28, 46.0, .3), (5.99, 44.9, 2.2), (14.26, 19.2, .2), (7.58, 31.9, 1.6), (7.76, 28.0, 1.2), (3.41, 49.9, 1.9), (20.69, 45.3, 1.2), (18.62, 38.8, .2),
          (17.94, 51.5, 2.4), (17.51, 52.3, 2.8), (2.07, 42.3, 2.3), (15.58, 26.7, 2.3)]
POLE = (400, 60)


def _star(s, x, y, mag, color='#fff6e6', k=1.):
    """one star; the bright ones have a small halo"""
    if not s.y0 < y < s.y1:
        return
    r = max(.40, 1.0 - .16 * mag)
    b = min(1., 1.25 - .12 * mag) * k
    q = int((r * 5 + 1) * s.den)
    i, j = int((y - s.y0) * s.den), int(x * s.den)
    ii = np.arange(max(0, i - q), min(s.h, i + q + 1))
    jj = np.arange(j - q, j + q + 1)
    d = np.hypot(((ii + .5) / s.den + s.y0 - y)[:, None], ((jj + .5) / s.den - x)[None, :])
    m = np.clip(np.exp(-(d / r) ** 2 * 1.5) + (.16 * np.exp(-(d / (r * 2.6)) ** 2) if mag < 2.6 else 0), 0, 1) * b
    c = s.a[ii[:, None], jj[None, :] % s.w]
    s.a[ii[:, None], jj[None, :] % s.w] = c + (1 - c) * _rgb(color) * m[..., None]


def _stars(s, sidereal, n, low=138, k=1., river=0.):
    """n nameless stars and the real northern sky at that sidereal time (hours): Plough, Cassiopeia, Little Bear, Capella, Arcturus .."""
    r = random.Random(1988)
    sc = 2.2
    a = (sidereal - 21.6) * math.pi / 12                      # the nameless ones turn with the others
    if river:                                                # the Milky Way: a torn band of light, leaning over the sea
        u = (s._dx(700) * .80 + (s.yy - 60) * .60)
        f = fractal(s.w, s.h, 16, 12, np.random.default_rng(8), 5, .6)
        band = np.exp(-(u / 58) ** 2) * smooth(.30, .72, f) * (1 - smooth(95, 145, s.yy))
        rift = np.exp(-((u + 6 + (f - .5) * 60) / 11) ** 2)
        _into(s.a, _rgb('#7f9ad8'), band * (1 - .75 * rift) * river)
        for _ in range(int(900 * river)):
            t, w = r.uniform(-110, 90), r.gauss(0, 30)
            x, y = 700 + w * .8 - t * .60, 60 + w * .60 + t * .80
            _star(s, x % s.W, y, r.uniform(4.6, 6.2), r.choice(('#dfe8ff', '#fff0dc')), .75 * k)
    for _ in range(n):
        d, h = 330 * math.sqrt(r.random()), r.uniform(0, 2 * math.pi) + a
        x, y = POLE[0] - d * 1.55 * math.sin(h), POLE[1] - d * math.cos(h)
        m = 6.0 - 3.0 * r.random() ** 3
        c = r.choice(('#fff6e6', '#dfe8ff', '#dfe8ff', '#fff6e6', '#ffd9b8'))
        if y < low:
            _star(s, x % s.W, y, m, c, k * (1 - .8 * smooth(low - 60, low, np.float32(y))))
    for ra, dec, mag in PLOUGH + CASSIOPEIA + LITTLE_BEAR + SINGLE:
        h, d = (sidereal - ra) * math.pi / 12, (90 - dec) * sc
        x, y = POLE[0] - d * math.sin(h), POLE[1] - d * math.cos(h)
        if y < low + 2:
            _star(s, x % s.W, y, mag - .5, '#ffcf9a' if (ra, dec) == (14.26, 19.2) else '#f4f6ff', min(1., k * 1.25))


def _moon(s, x, y, r, lit='#fff2cc', old='#5a4f92', at=(.72, .52)):
    """thin young moon: the lit edge turned towards the sun under the horizon, the rest just visible"""
    s.glow(x, y, 74, 60, '#e8c0a0', .30, 1.8)
    s.glow(x, y, 24, 22, '#ffe6b8', .34, 1.6)
    d = np.hypot(s._dx(x), s.yy - y)
    e = np.hypot(s._dx(x - at[0] * r * .50), s.yy - y + at[1] * r * .50)
    disc = 1 - smooth(r - .4, r + .4, d)
    _into(s.a, _rgb(old), disc * .55)
    _into(s.a, _rgb(lit), disc * smooth(r * .98 - .4, r * .98 + .4, e))


# ---------------------------------------------------------------------------------------------- the sea
def _sea(s, far, crest, trough, roads=(), ck=.5, tk=.4, calm=1., seed=5):
    """water from the horizon to the lower edge. far = colour by distance (0 horizon .. 1 at line 214); roads = lights that lie on it:
    (x, half width at the horizon, spread, core colour, outer colour, strength, first line, last line)"""
    g = np.random.default_rng(seed)
    q = np.maximum(s.yy - HZ, .12)
    n = np.clip(q / 64, 0, 1)
    row = np.log(q / 1.3 + 1) * 27                            # rows of swell, wider apart towards us
    w1, w2 = fractal(s.w, s.h, 5, 14, g, 3) - .5, fractal(s.w, s.h, 40, 120, g, 3, .6) - .5
    w3 = fractal(s.w, s.h, 13, 60, g, 4, .55) - .5
    wave = np.zeros((s.h, s.w), np.float32)
    for k in range(5):
        m, p = int(g.integers(2, 9)), g.uniform(0, 6.28, 2)
        wave += np.sin(row * (.50 + .31 * k) + p[0] + 1.7 * np.sin(s.xx * 2 * math.pi * m / s.W + p[1] + row * .16) + w1 * 5) / 5
    near = smooth(.05, .5, n)
    wave = wave * .85 + w2 * (1.5 - .7 * near) + w3 * 1.1 * near
    band = .5 + .5 * np.sin(row * .23 + w1 * 6 + .8)          # long broad bands of swell under the small waves
    a = _ramp(np.broadcast_to(n, wave.shape) + (band - .5) * .16 * smooth(.02, .2, n), *far)
    c1 = smooth(.13, .25, wave) * (.35 + .65 * smooth(0, .15, n))
    c2 = smooth(.42, .50, wave) * smooth(.05, .3, n)
    t1 = smooth(.13, .27, -wave) * smooth(.01, .2, n)
    _into(a, _rgb(trough), t1 * tk * calm)
    _into(a, _rgb(crest), (c1 * ck + c2 * ck * .55) * calm)
    dash = fractal(s.w, s.h, 90, 170, g, 2) - .5
    for x, w, spread, core, outer, k, l0, l1 in roads:
        d = np.abs(s._dx(x) + (w1 * q * .5 + w3 * 14 * near) * min(1., w / 7)) / (w + q * spread)
        m = np.clip(1 - d, 0, 1) * smooth(l0 - .1, l0 + 1.2, s.yy) * (1 - smooth(l1 - (l1 - l0) * .5, l1, s.yy))
        _into(a, _rgb(outer), m ** .8 * k * .42)
        _into(a, _rgb(outer), smooth(-.12, .06, wave * .5 + dash + m * .5 - .28) * smooth(.02, .22, m) * k * .8)
        _into(a, _rgb(core), smooth(.02, .16, wave * .5 + dash + m * .62 - .34) * smooth(.10, .5, m) * k)
    u = smooth(HZ - .35, HZ + .35, s.yy)
    s.a = s.a * (1 - u)[..., None] + a * u[..., None]


def _sprite(s, im, x, y, k):
    """lays a drawing (PIL, k texels per unit) on the canvas, its lower middle at (x, y)"""
    im = im.resize((max(1, round(im.width * s.den / k)), max(1, round(im.height * s.den / k))), Image.LANCZOS)
    b = np.asarray(im, np.float32) / 255
    i, j = round((y - s.y0) * s.den) - b.shape[0], round(x * s.den - b.shape[1] / 2)
    jj = np.arange(j, j + b.shape[1]) % s.w
    c = s.a[i:i + b.shape[0]][:, jj]
    s.a[i:i + b.shape[0], jj] = c + (b[..., :3] - c) * b[..., 3:]


TINT = dict(dusk=('#5a3a68', '#ffb070', '#8a4c62'), night=('#161a48', '#c89a70', '#2c2a62'), dark=('#101c40', '#7f9ad8', '#1c2e58'), dawn=('#7f8aa8', '#fff0cc', '#a8aebe'))


def _ship(hour, k=24):
    """old freighter hull down on the horizon, one light at the masthead"""
    dark_, edge, mid = TINT[hour]
    im = Image.new('RGBA', (22 * k, 9 * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    p = lambda *q: d.polygon([(x * k, y * k) for x, y in q], fill=dark_)
    b = lambda x, y, x2, y2, c=dark_: d.rectangle((x * k, y * k, x2 * k, y2 * k), fill=c)
    p((1, 6.8), (2.4, 6.5), (20.4, 6.7), (21.4, 6.3), (20.6, 8.8), (2.0, 8.8))
    b(15.2, 4.6, 18.8, 6.8), b(15.8, 3.9, 18.2, 4.7), b(16.5, 2.3, 17.5, 4.)
    b(5.9, 2.2, 6.15, 6.8), b(11.0, 2.4, 11.25, 6.8)
    d.line((6 * k, 3 * k, 9 * k, 5.6 * k), fill=dark_, width=k // 6)
    d.line((11.1 * k, 3.2 * k, 8.4 * k, 5.6 * k), fill=dark_, width=k // 6)
    b(15.2, 4.6, 18.8, 4.75, edge), b(2.4, 6.5, 14, 6.64, edge)
    return im


def _buoy(hour, k=24):
    """bell buoy: a cage on a drum, leaning, a gull asleep on it by day"""
    dark_, edge, mid = TINT[hour]
    im = Image.new('RGBA', (10 * k, 13 * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = art = {'dusk': '#9a3f4a', 'night': '#5a2a52', 'dark': '#2c2a4e', 'dawn': '#c0707a'}[hour]
    d.polygon([(2 * k, 10.4 * k), (8 * k, 10.4 * k), (7.4 * k, 12.6 * k), (2.6 * k, 12.6 * k)], fill=c)
    d.rectangle((1.7 * k, 10 * k, 8.3 * k, 10.7 * k), fill=mid)
    for x0, x1 in ((2.6, 4.2), (7.4, 5.8), (5, 5)):
        d.line((x0 * k, 10 * k, x1 * k, 4.4 * k), fill=dark_, width=int(k * .38))
    d.line((3.3 * k, 7.6 * k, 6.7 * k, 7.6 * k), fill=dark_, width=int(k * .3))
    d.ellipse((4.2 * k, 6.2 * k, 5.8 * k, 7.9 * k), fill=mid)
    d.rectangle((3.9 * k, 4. * k, 6.1 * k, 4.6 * k), fill=mid)
    if hour in ('dusk', 'dawn'):
        d.ellipse((4.0 * k, 2.6 * k, 6.4 * k, 4.1 * k), fill='#fff2e4')
        d.ellipse((5.7 * k, 2.0 * k, 6.7 * k, 3.0 * k), fill='#fff2e4')
        d.polygon([(6.6 * k, 2.4 * k), (7.2 * k, 2.65 * k), (6.6 * k, 2.8 * k)], fill='#e89a40')
        d.polygon([(4.2 * k, 3.1 * k), (2.9 * k, 3.7 * k), (5 * k, 4 * k)], fill='#8a8498')
    d.line((2.6 * k, 10.05 * k, 2.6 * k, 12.4 * k), fill=edge, width=int(k * .3))
    return im.rotate(-7, Image.BICUBIC, center=(5 * k, 11 * k))


def sea_layer(W, y0, y1, den, hour='dusk'):
    """the whole sky with its sea, horizon, far ship and buoy at that hour (the pictures sea_dusk, sea_night, sea_dark, sea_dawn)"""
    s, sky = Sky(W, y0, y1, den, 41), None                    # sky = stars and moon, laid on after the brush: they are the only small sharp things
    if hour == 'dusk':
        sx, sy = SUNS['dusk']
        s.grade([(-28, '#3b2f88'), (6, '#5a43a0'), (38, '#8e54ac'), (70, '#cd6796'), (98, '#ee8372'), (122, '#ffa566'), (140, '#ffc67c'), (HZ, '#ffd896')], 9)
        s.glow(sx, sy, 330, 120, '#ff9a50', .42)
        s.glow(sx, sy, 130, 74, '#ffc868', .62)
        _paint_clouds(s, (sx, sy + 40), [(0, '#5a3f92'), (.22, '#84489a'), (.45, '#c65c86'), (.66, '#f58460'), (.84, '#ffbc72'), (1, '#fff0b8')], '#ff9fa0', vk=.42)
        s.glow(sx, sy, 46, 34, '#fff0b0', .85, 1.3)
        s.disc(sx, sy, 10.4, '#fffdea', .6)
        for x0, x1, y, h in ((214, 262, 143.4, .9), (228, 285, 146.4, .7)):        # two bars of cloud lie across the sun
            m = np.clip(1 - np.abs((s.xx - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2, 0, 1) * np.clip(1.2 - np.abs(s.yy - y) / h, 0, 1)
            _into(s.a, _rgb('#f28a5c'), m * .85)
        _sea(s, [(0, '#ffc684'), (.05, '#f29c72'), (.16, '#cc7880'), (.36, '#a0628e'), (.62, '#7a5292'), (1, '#5c4688')], '#ffb27c', '#4c3a86',
             [(sx, 9, .52, '#fffbe0', '#ffc06a', 1., HZ, 330), (sx + 6, 60, 1.5, '#ffcf90', '#ff9c6a', .34, HZ + 2, 260)], .42, .42)
    elif hour == 'night':
        s.grade([(-28, '#0c0e38'), (20, '#15184e'), (62, '#252366'), (100, '#3b2f7a'), (130, '#563e88'), (HZ, '#74508e')], 9)
        s.glow(860, 158, 300, 120, '#c46a78', .55)
        s.glow(880, 154, 170, 46, '#ffa870', .50)
        s.glow(470, 166, 330, 64, '#d08058', .34)
        keep = s.a.copy()
        _stars(s, 21.6, 420, 134)
        _moon(s, *MOON, 7.2)
        star = s.a - keep
        s.a = keep
        T = _paint_clouds(s, (540, 215), [(0, '#17174a'), (.28, '#28235f'), (.50, '#4a3472'), (.70, '#8a5270'), (.86, '#d08a5c'), (1, '#ffcf86')], '#4c4a94', reach=.9, vk=.30, k=2.1,
                          fade=(.60 + .40 * smooth(-20, 120, s.yy)) * (.80 + .20 * smooth(420, 120, np.abs(s._dx(560)))))
        sky = star * (1 - .93 * smooth(.05, .5, T))[..., None]
        r, cut = random.Random(4), []
        for x, n, spread in ((60, 3, 26), (232, 5, 44), (400, 4, 34), (560, 7, 60), (770, 5, 46), (960, 4, 30)):    # groups of lamps, long and short
            for i in range(n):
                c = r.choice(('#ffc870', '#ffb450', '#ffc870', '#ffd890', '#ff90b0', '#90e8cc'))
                a = HZ + r.uniform(10, 38)
                cut.append((x + r.gauss(0, spread), r.uniform(1.4, 3.6), r.uniform(.02, .07), c, c, r.uniform(.30, .80), a, a + r.uniform(22, 80)))
        _sea(s, [(0, '#8a6296'), (.06, '#5f4e92'), (.20, '#40408a'), (.45, '#303678'), (1, '#222a62')], '#7a6cb8', '#181c50',
             [(MOON[0], 2.6, .20, '#fff4d8', '#d8a8a8', .95, HZ, 226), (880, 60, 1.2, '#ffb890', '#c07088', .5, HZ, 190)] + cut, .42, .45)
    elif hour == 'dark':
        s.grade([(-28, '#040819'), (30, '#081027'), (80, '#0e1b3c'), (118, '#182c56'), (HZ, '#2c4672')], 7)
        s.glow(880, 158, 220, 60, '#5a5a86', .40)
        keep = s.a.copy()
        _stars(s, 2.7, 2100, 144, 1.15, river=.8)
        star = s.a - keep
        s.a = keep
        T = _paint_clouds(s, (400, -300), [(0, '#070e24'), (.45, '#0d1936'), (.75, '#1c2f58'), (1, '#3c5688')], '#101d40', reach=.8, vk=.10, k=2.2, alpha=.86, thin=.45)
        sky = star * (1 - .96 * smooth(.05, .45, T))[..., None]
        _sea(s, [(0, '#6883a6'), (.05, '#50709a'), (.16, '#345384'), (.40, '#24406e'), (1, '#18305a')], '#5f82b4', '#0f2348',
             [(500, 260, .8, '#a8c4e8', '#5474a8', .22, HZ, 240)], .40, .42)
        f = fractal(s.w, s.h, 10, 26, np.random.default_rng(6), 4) - .5
        _into(s.a, _rgb('#86a2c4'), np.exp(-((s.yy - 150.5 + f * 9) / 5.5) ** 2) * (.50 + f * .5))
        _into(s.a, _rgb('#6f8db4'), np.exp(-((s.yy - 163 + f * 16) / 6.) ** 2) * (.20 + f * .7))
    else:
        sx, sy = SUNS['dawn']
        s.grade([(-28, '#6fa6bf'), (14, '#8cc4c6'), (52, '#b4dccb'), (88, '#dbe6cb'), (116, '#f6e2c0'), (136, '#fbd4b8'), (HZ, '#fbd8bc')], 9)
        far = smooth(120, 480, np.abs(s._dx(sx)))
        _into(s.a, _rgb('#8fb0d0'), far * (.50 - .22 * smooth(60, 150, s.yy)))
        s.glow(sx, sy, 440, 120, '#ff9c94', .62)
        s.glow(sx, sy, 270, 128, '#ffe47c', .92)
        keep = s.a.copy()
        _star(s, 96, 42, -.8, '#ffffff', 1.), _star(s, 187, 88, .4, '#ffffff', .95)            # the last two
        sky, s.a = s.a - keep, keep
        _paint_clouds(s, (sx, sy + 34), [(0, '#8fa2c4'), (.25, '#aab0c8'), (.48, '#dcb4bc'), (.68, '#fbc6a8'), (.85, '#ffe8b0'), (1, '#fffbe2')], '#ffe4d8', vk=.40)
        s.glow(sx, sy, 84, 60, '#fff8d0', .95, 1.3)
        s.disc(sx, sy, 10.4, '#fffef2', .6)
        _sea(s, [(0, '#ffe8cc'), (.05, '#f2dccc'), (.18, '#cfd6d8'), (.45, '#b2c8d2'), (1, '#98b6c6')], '#f2ece2', '#7fa2ba',
             [(sx, 11, .6, '#fffdf0', '#ffe4a8', .95, HZ, 300), (sx, 130, 1.6, '#fff0d8', '#fcd6b8', .45, HZ, 250)], .46, .34, .8)
    f = smooth(1.6, 0, np.abs(s.yy - HZ)) * .5                # the horizon itself is a soft thin line
    _into(s.a, _rgb({'dusk': '#ffe0a0', 'night': '#8c6ca0', 'dark': '#7c98bc', 'dawn': '#fff0d8'}[hour]), np.broadcast_to(f, s.a.shape[:2]))
    x = SHIP[hour]
    _sprite(s, _ship(hour), x, HZ + .9, 24)
    if hour != 'dawn':                                        # the ship's one light, and its thread on the water
        s.glow(x - 5, HZ - 6, 9, 8, '#ffe2a8', .55, 2)
        _star(s, x - 5, HZ - 6, 1.2, '#fff0c8')
        for i in range(5):
            _star(s, x - 5 + (i % 2) * .8, HZ + 2.4 + i * 2.1, 3.2 + i * .5, '#ffe2a8', .8)
    _sprite(s, _buoy(hour), 356, 171, 24)
    if hour in ('night', 'dark'):
        s.glow(356.8, 161.6, 12, 11, '#60ffa8', .55, 1.8)
        _star(s, 356.8, 161.8, .4, '#c8ffe0')
        for i in range(4):
            _star(s, 356 + (i % 2) * 1.2, 173 + i * 2.6, 2.6 + i * .5, '#70ffb0', .8)
    out = s.done(1.3, .62, .010)
    if sky is not None:
        out[..., :3] = np.clip(out[..., :3] + sky, 0, 1)
    return out


def mist_layer(W, y0, y1, den):
    """cold torn mist lying on the water, for four in the morning; it slides on its own (scroll)"""
    s = Sky(W, y0, y1, den, 9)
    g = np.random.default_rng(9)
    f, h = fractal(s.w, s.h, 6, 30, g, 5, .56) - .5, fractal(s.w, s.h, 18, 60, g, 4) - .5
    a = np.exp(-((s.yy - 154 + f * 30) / 9) ** 2) * (.46 + f * 1.3) + np.exp(-((s.yy - 176 + h * 24) / 10) ** 2) * np.clip(.12 + f * 1.5, 0, 1) * .8
    a = np.clip(a, 0, .62) * smooth(-.6, .1, f * 2 + .4)
    c = _ramp(np.broadcast_to(np.clip((s.yy - 130) / 60, 0, 1), a.shape), (0, '#b4cae6'), (1, '#6f8fba'))
    return np.concatenate([c, a[..., None].astype(np.float32)], -1).astype(np.float32)


# ---------------------------------------------------------------------------------------------- the coast: the bluff with the back of Kettle Street
# hour: light on the front, on the side that looks at the sun, in the shade; colour of the air, how much of it; lit windows; edge light and its side
AIR = dict(dusk=dict(front=(.66, .46, .56), sun=(1.18, .82, .62), side=(.40, .30, .46), air='#d0708a', k=.24, win=.22, edge='#ffc88a', left=True, glass='#7a5a86'),
           night=dict(front=(.20, .18, .36), sun=(.30, .22, .38), side=(.13, .12, .28), air='#3a3070', k=.30, win=.46, edge='#a8708a', left=True, glass='#1c1c4a'),
           dark=dict(front=(.13, .19, .34), sun=(.17, .24, .42), side=(.09, .13, .26), air='#22386a', k=.34, win=.10, edge='#5c7cb8', left=True, glass='#101c40'),
           dawn=dict(front=(.60, .62, .76), sun=(1.16, .98, .80), side=(.50, .54, .70), air='#e8c8c0', k=.38, win=.08, edge='#fff0c4', left=False, glass='#8a9ab8'))


class _Coast:
    """drawing board for the town: units in, k texels per unit, every colour goes through the light of the hour"""

    def __init__(s, hour, x0, x1, y0, y1, k):
        s.h, s.A, s.x0, s.y0, s.k, s.r = hour, AIR[hour], x0, y0, k, random.Random(41)
        s.im = Image.new('RGBA', (int((x1 - x0) * k), int((y1 - y0) * k)), (0, 0, 0, 0))
        s.d = ImageDraw.Draw(s.im)
        s.lamps = []                                         # (x, y, radius, colour, strength)

    def P(s, x, y):
        return (x - s.x0) * s.k, (y - s.y0) * s.k

    def c(s, base, part='front', far=0.):
        """colour of a thing in this light; far = more air in front of it"""
        q, a = np.array(post.rgbf(base)) * s.A[part], np.array(post.rgbf(s.A['air']))
        q = q + (a - q) * min(1., s.A['k'] + far)
        return tuple(int(v) for v in np.clip(q * 255 + .5, 0, 255)) + (255,)

    def box(s, x, y, x2, y2, c):
        s.d.rectangle((*s.P(x, y), *s.P(x2, y2)), fill=c)

    def poly(s, pts, c):
        s.d.polygon([s.P(*p) for p in pts], fill=c)

    def line(s, pts, w, c):
        s.d.line([s.P(*p) for p in pts], fill=c, width=max(1, int(w * s.k)), joint='curve')

    def lamp(s, x, y, r, c, k=1.):
        s.lamps.append((x, y, r, c, k))

    def window(s, x, y, w, h, on=None):
        on = s.r.random() < s.A['win'] if on is None else on
        s.box(x - .25, y - .25, x + w + .25, y + h + .45, s.c('#e8dcc8', 'front'))
        if on:
            c = s.r.choice(('#ffc868', '#ffb450', '#ffdc98', '#ff9e5c'))
            s.box(x, y, x + w, y + h, c)
            if s.r.random() < .5:
                s.box(x, y, x + w * s.r.uniform(.25, .5), y + h, hexmix(c, '#a8483c', .45))
            s.lamp(x + w / 2, y + h / 2, 5., c, .30)
        else:
            s.box(x, y, x + w, y + h, s.A['glass'])
            s.box(x, y, x + w * .5, y + h * .4, hexmix(s.A['glass'], s.A['edge'], .30))
        s.box(x, y + h * .48, x + w, y + h * .56, s.c('#e8dcc8', 'front'))

    def chimney(s, x, y, w=2.4, h=4.2, pots=2, c='#9a5444'):
        s.box(x, y - h, x + w, y + 1, s.c(c))
        a, b = (x, x + w * .38) if s.A['left'] else (x + w * .62, x + w)
        s.box(a, y - h, b, y + 1, s.c(c, 'sun'))
        s.box(x - .3, y - h - .5, x + w + .3, y - h + .2, s.c('#c8a890'))
        for i in range(pots):
            u = x + w * (i + .5) / pots
            s.box(u - .42, y - h - 1.8, u + .42, y - h - .4, s.c('#d08858', 'sun' if i % 2 else 'front'))

    def house(s, x, w, h, base=128., c='#a8604c', rows=3, cols=2, roof='flat', side=2.6, pots=((.2, 2),), stair=False, on=None, pipe=True):
        """a house of Kettle Street from behind: rear windows, drain, one lit side, chimneys"""
        t = base - h
        a = -side if s.A['left'] else side                   # the flank that looks at the light
        e = x if a < 0 else x + w
        for u, n in pots:
            s.chimney(x + w * u, t + .6, 2.0 + .4 * n, s.r.uniform(3., 4.6), n, c)
        if roof == 'gable':
            s.poly([(x - .8, t + .4), (x + w * .18, t - 4.6), (x + w * .82, t - 4.6), (x + w + .8, t + .4)], s.c('#5a5468'))
            s.poly([(x - .8, t + .4), (x + w * .18, t - 4.6), (x + w * .30, t - 4.6), (x + w * .16, t + .4)] if a < 0 else
                   [(x + w + .8, t + .4), (x + w * .82, t - 4.6), (x + w * .70, t - 4.6), (x + w * .84, t + .4)], s.c('#8a7a88', 'sun'))
        s.poly([(e, t), (e + a, t + .7), (e + a, base), (e, base)], s.c(c, 'sun'))
        s.box(x, t, x + w, base, s.c(c))
        for i in range(int(h / 1.5)):                        # courses of brick, just felt
            y = t + 1.2 + i * 1.5
            s.line([(x + s.r.uniform(0, w * .5), y), (x + s.r.uniform(w * .5, w), y)], .16, s.c(c, 'side'))
        s.box(x - .4, t - .5, x + w + .4, t + .35, s.c('#c8b09a'))
        s.poly([(e, t - .5), (e + a * 1.1, t + .2), (e + a * 1.1, t + 1.), (e, t + .35)], s.c('#d8c0a4', 'sun'))
        gh = (h - 2.6) / rows
        for i in range(rows):
            for j in range(cols):
                ww = min(2.0, w / cols * .42)
                s.window(x + w * (j + .5) / cols - ww / 2 + (.5 if (i + j) % 3 == 0 else 0), t + 1.5 + gh * i, ww, min(3.0, gh * .58), None if on is None else (i, j) in on)
        if pipe:
            u = x + w * s.r.choice((.04, .5, .93))
            s.line([(u, t), (u, base)], .35, s.c('#4a5058', 'side'))
        if stair:                                            # wooden back stairs, the way this street lives
            I = s.c('#6a5a50', 'side')
            for i in range(1, rows):
                y = t + 1.5 + gh * i + gh * .72 - gh
                s.box(x + 1, y, x + w - 1, y + .35, I)
                s.line([(x + 1, y - 1.3), (x + w - 1, y - 1.3)], .2, I)
                p = ((x + 1.4, y), (x + w - 1.4, y + gh)) if i % 2 else ((x + w - 1.4, y), (x + 1.4, y + gh))
                s.line(p, .35, I)
        s.line([(e, t), (e, base)], .22, s.c('#e8c8a8', 'sun'))

    def finish(s, W, y0, y1, den, water=152.2, deep=20.):
        """glow of the lamps, mirror image in the water, and the picture in the size of the layer"""
        im = s.im
        if s.lamps:
            g = Image.new('RGB', im.size)
            d = ImageDraw.Draw(g)
            for x, y, r, c, q in s.lamps:
                (X_, Y_), R_ = s.P(x, y), r * s.k * .5
                f = Image.radial_gradient('L').resize((int(R_ * 2) + 1,) * 2)
                f = ImageChops.invert(f).point(lambda v, q=q: int(max(0, v - 74) / 181 * 255 * q))
                t = Image.new('RGB', g.size)
                b = (int(X_ - R_), int(Y_ - R_))
                patch = Image.composite(Image.new('RGB', f.size, c), Image.new('RGB', f.size), f)
                g.paste(ImageChops.add(g.crop((*b, b[0] + f.width, b[1] + f.height)), patch), b)
            halo = np.asarray(g, np.float32) / 255
        a = np.asarray(im, np.float32) / 255
        if s.lamps:                                          # light that also hangs in the air beside the roofs
            al = np.maximum(a[..., 3], halo.max(-1) * .9)
            rgb = np.where(a[..., 3:] > .5, a[..., :3], halo / np.maximum(halo.max(-1, keepdims=True), 1e-3))
            rgb = np.where(a[..., 3:] > .5, 1 - (1 - rgb) * (1 - halo * .8), rgb)
            a = np.concatenate([rgb, al[..., None]], -1)
        wl = int((water - s.y0) * s.k)
        n = min(a.shape[0] - wl, int(deep * s.k))
        yy = np.arange(n) / s.k
        g = np.random.default_rng(3)
        src = np.clip(wl - 1 - (yy * 2.1 * s.k).astype(int), 0, wl - 1)
        wob = (np.sin(yy * 2.2) * .5 + np.sin(yy * 5.1 + 1) * .35 + (g.random(n) - .5) * .5) * s.k * (.3 + yy / deep)
        jj = np.clip(np.arange(a.shape[1])[None] + wob[:, None].astype(int), 0, a.shape[1] - 1)
        m = a[src[:, None], jj]
        m = nd.gaussian_filter1d(m, .5 * s.k, 1)
        slit = smooth(-.5, .4, np.sin(yy * 3.1 + 2 * np.sin(yy * .7)))[:, None]
        m[..., 3] *= (.62 * (1 - yy / deep)[:, None] ** 1.2) * (.45 + .55 * slit)
        b = a[wl:wl + n]
        q = b[..., 3:]
        a[wl:wl + n] = np.where(q > .02, b, m)
        im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA')
        im = im.resize((round(im.width * den / s.k), round(im.height * den / s.k)), Image.LANCZOS)
        out = np.zeros((round((y1 - y0) * den), round(W * den), 4), np.float32)
        b = np.asarray(im, np.float32) / 255
        i, j = round((s.y0 - y0) * den), round(s.x0 * den)
        b = b[:out.shape[0] - i, :out.shape[1] - j]
        out[i:i + b.shape[0], j:j + b.shape[1]] = b
        return out


def coast_layer(W, y0, y1, den, hour='dusk'):
    """the bluff of the town at the right (x 566 to 1016 of the layer): Seagate and its steps, the back of Kettle Street with the Lucky Spoon's sign from
    behind and Rosie's red lamp at x 716, the hill with Crane's tower, the lighthouse on its rock"""
    s = _Coast(hour, 548, 1024, 30, 190, max(8, int(den * 4)))
    A, r, night_ = s.A, s.r, hour in ('night', 'dark')
    # far behind: the hill and the towers of uptown, almost air
    far = lambda q, part='front', f=.42: s.c(q, part, f)
    pts = [(640, 136)] + [(640 + i * 12, 118 - 24 * math.sin(math.pi * min(1, i / 27.)) - 2.2 * math.sin(i * 1.3)) for i in range(1, 28)] + [(980, 136)]
    s.poly(pts, far('#6a7a6a'))
    for x, w, t in ((764, 9, 74), (775, 12, 64), (789, 8, 80), (814, 13, 60), (829, 9, 72), (840, 14, 80), (752, 8, 90), (858, 10, 88)):
        s.box(x, t, x + w, 112, far('#8a94a8'))
        u = x if A['left'] else x + w * .68
        s.box(u, t, u + w * .32, 112, far('#c8ccd8', 'sun'))
        for i in range(int((108 - t) / 2.6)):
            for j in range(int(w / 2.2)):
                if r.random() < (.40 if hour == 'night' else .22 if hour == 'dark' else .12):
                    s.box(x + 1 + j * 2.2, t + 1.6 + i * 2.6, x + 1.9 + j * 2.2, t + 2.5 + i * 2.6, hexmix('#dfe8ff', A['air'], .25 if night_ else .5))
    s.poly([(799, 112), (799, 58), (801, 52), (804.5, 49), (808, 52), (810, 58), (810, 112)], far('#98a4b8'))    # the Crane tower with its cold crown
    s.box(799 if A['left'] else 806.4, 58, 802.6 if A['left'] else 810, 112, far('#d8dce8', 'sun'))
    s.line([(804.5, 49), (804.5, 41)], .4, far('#5a6478'))
    for i in range(18):
        s.box(800.2, 60 + i * 2.8, 808.8, 60.7 + i * 2.8, hexmix('#e4eeff', A['air'], .30 if night_ else .62))
    if hour != 'dawn':
        s.poly([(799, 58), (801, 52), (804.5, 49), (808, 52), (810, 58)], hexmix('#eaf4ff', A['air'], .10 if night_ else .45))
        s.lamp(804.5, 54, 26, '#b8d0ff', .5 if night_ else .2)
    for i in range(46):                                      # gardens and villas on the slope
        x = r.uniform(668, 940)
        y = 121 - 20 * math.sin(math.pi * (x - 640) / 324) + r.uniform(-1, 8)
        q = r.uniform(1.4, 2.6)
        s.d.ellipse((*s.P(x - q, y - q * 1.3), *s.P(x + q, y + q)), fill=far(r.choice(('#4a6a4a', '#5a7a4c', '#3e5e4e')), r.choice(('front', 'sun', 'side')), .30))
        if i % 4 == 0:
            s.box(x + 2, y - 2.4, x + 6, y + 2, far('#e0d4c4', 'front', .30))
            s.poly([(x + 1.5, y - 2.4), (x + 4, y - 4.4), (x + 6.5, y - 2.4)], far('#8a5a50', 'front', .30))
            if night_ and r.random() < .6:
                s.box(x + 3.4, y - 1.4, x + 4.4, y - .2, '#ffd898')
    # second row: tall tenements of the next street, a gasholder, tanks
    mid = lambda q, part='front': s.c(q, part, .20)
    x = 640
    while x < 930:
        w, t = r.uniform(13, 24), r.uniform(94, 108)
        q = r.choice(('#94584a', '#8a6a5c', '#a8765a', '#77606a', '#b08a6c'))
        if r.random() < .84:
            s.box(x, t, x + w, 130, mid(q))
            u = x if A['left'] else x + w - 2.4
            s.box(u, t, u + 2.4, 130, mid(q, 'sun'))
            s.box(x - .4, t - .6, x + w + .4, t + .3, mid('#b8a08c'))
            for i in range(5):
                for j in range(int(w / 3.6)):
                    on = r.random() < A['win'] * .8
                    s.box(x + 1.6 + j * 3.6, t + 2 + i * 4.4, x + 3. + j * 3.6, t + 4.3 + i * 4.4, r.choice(('#ffc060', '#ffd890', '#ff9e58')) if on else hexmix(A['glass'], A['air'], .3))
            s.box(x + w * .3, t - 3.4, x + w * .3 + 2.2, t, mid('#8a5044'))
            if r.random() < .4:                              # a water tank on legs
                u = x + w * .62
                for v in (-1.6, 1.6):
                    s.line([(u + v, t), (u + v * .8, t - 3)], .35, mid('#4a4450', 'side'))
                s.box(u - 2.3, t - 7, u + 2.3, t - 2.8, mid('#7a5a4a'))
                s.box(u - 2.3 if A['left'] else u + .9, t - 7, u - .9 if A['left'] else u + 2.3, t - 2.8, mid('#b0805c', 'sun'))
                s.poly([(u - 2.7, t - 7), (u, t - 9.4), (u + 2.7, t - 7)], mid('#54485a'))
        x += w + r.uniform(-1, 5)
    # the bluff: rock, a grass edge, a sea wall at its foot
    top = lambda x: 129.0 + .8 * math.sin(x * .11) + .5 * math.sin(x * .31 + 1) + 20 * max(0., (x - 936) / 72.) ** 1.4 + 23 * max(0., (606 - x) / 34.) ** 1.25
    xs = [572 + i * 2 for i in range(219)]
    s.poly([(572, 152.4)] + [(x, min(152.4, top(x))) for x in xs] + [(1010, 152.4)], s.c('#a88a74'))
    for i in range(300):                                     # clefts and ledges, lit on one side
        x = r.uniform(580, 1000)
        y = r.uniform(top(x) + 1., 146)
        if y < 146:
            l, w, q = r.uniform(.8, 2.6), r.uniform(2., 6.), r.random()
            s.poly([(x, y), (x + w, y + r.uniform(-.6, .6)), (x + w * .8, y + l), (x + w * .1, y + l * .8)],
                   s.c(r.choice(('#b89a7c', '#c8a888')), 'sun') if q < .30 else s.c(r.choice(('#8a6a62', '#7a625c', '#9a7a66')), 'side' if q > .66 else 'front'))
    for i in range(34):                                      # allotments on ledges: beds, sheds, bean poles
        x, y = 636 + i * 8.6 + r.uniform(-2, 2), r.uniform(133.5, 138.5)
        w = r.uniform(4, 8)
        s.box(x, y, x + w, y + .9, s.c('#d0bca0', 'sun')), s.box(x, y + .9, x + w, y + 2.2, s.c('#8a7468', 'side'))
        for j in range(int(w / 1.1)):
            u = x + .6 + j * 1.1
            s.d.ellipse((*s.P(u - .7, y - 1.2), *s.P(u + .7, y + .1)), fill=s.c(r.choice(('#7a9a4c', '#94a850', '#5c8450', '#c8a048')), r.choice(('sun', 'front'))))
        if i % 5 == 2:
            s.box(x + 1, y - 3.4, x + 4, y, s.c(r.choice(('#6a8a94', '#a86a50', '#d0b070')))), s.poly([(x + .6, y - 3.3), (x + 2.5, y - 4.8), (x + 4.4, y - 3.3)], s.c('#5a4a50', 'sun'))
    for i in range(330):                                     # grass that hangs over the edge
        x = r.uniform(590, 990)
        y = top(x)
        if y < 148:
            s.poly([(x - 1.2, y - .6), (x + 1.2, y - .7), (x + r.uniform(-.6, .6), y + r.uniform(1, 3.4))], s.c(r.choice(('#6a7a48', '#84904e', '#5a6e48')), r.choice(('front', 'front', 'sun', 'side'))))
    s.box(640, 141.2, 934, 152.4, s.c('#bca690'))            # the promenade wall with its vaults: boat stores, a tea room, one bricked up
    s.box(639, 140.2, 935, 141.5, s.c('#ecd8bc', 'sun'))
    for i in range(29):
        x = 642 + i * 10
        s.d.rectangle((*s.P(x, 145.8), *s.P(x + 7, 152.4)), fill=s.c('#3a2c38', 'side'))
        s.d.pieslice((*s.P(x, 142.6), *s.P(x + 7, 149)), 180, 360, fill=s.c('#3a2c38', 'side'))
        s.d.arc((*s.P(x - .5, 142.1), *s.P(x + 7.5, 149.6)), 180, 360, fill=s.c('#e0c8a8', 'sun'), width=int(.45 * s.k))
        q = r.random()
        if q < .55:                                          # doors in all the colours that were left over from the boats
            c = r.choice(('#4a8a8a', '#c86a50', '#d8b058', '#5a7ab0', '#e0d4c0', '#8a5a78'))
            s.box(x + .5, 146.4, x + 6.5, 152.2, s.c(c)), s.box(x + 3.4, 146.4, x + 3.7, 152.2, s.c('#3a2c38', 'side'))
        elif q < .75 and night_:
            s.box(x + .6, 146.6, x + 6.4, 152.2, '#ffbe68' if hour == 'night' else s.c('#4a4458')), s.lamp(x + 3.5, 149, 8, '#ffb860', .5 if hour == 'night' else 0.)
        elif q < .85:
            s.box(x, 145.4, x + 7, 152.4, s.c('#a87a68'))
        s.line([(x + 8.5, 143), (x + 8.5, 152)], .25, s.c('#8a7a78', 'side'))
    for x, c in ((668, '#d86050'), (729, '#5a90a8'), (791, '#e8c060'), (858, '#e8e0d0')):                            # boats pulled up in front
        s.poly([(x, 150.3), (x + 8, 150.3), (x + 6.8, 152.6), (x + 1, 152.6)], s.c(c)), s.box(x, 150.1, x + 8, 150.6, s.c('#f0e4d0', 'sun'))
    s.poly([(574, 152.4), (590, 150.3), (640, 150.6), (652, 152.4)], s.c('#e6c492'))                                # a tongue of sand below the steps
    # Seagate: the iron arch where the fence stood, and the steps
    s.line([(611, 129), (606, 133), (613, 137.5), (605, 142), (612, 146.5), (604, 150.5)], 1.3, s.c('#d8c8b0', 'sun'))
    I = s.c('#34424c', 'side')
    for u in (608, 616):
        s.box(u - .6, 121.4, u + .6, 129.4, s.c('#c8b8a0'))
    s.d.arc((*s.P(608, 116.4), *s.P(616, 126.4)), 180, 360, fill=I, width=int(.8 * s.k))
    if hour != 'dusk':
        s.lamp(608, 120.6, 7, '#ffe0a0', .7), s.lamp(616, 120.6, 7, '#ffe0a0', .7)
    # the back of Kettle Street, from the sea inland: 31, 33, 35, the Lucky Spoon, Suds & Duds, Rosie's, the Kettle Arms and on
    s.house(622, 15, 24, c='#a8584a', cols=2, pots=((.12, 2), (.62, 1)), stair=True)
    s.house(638.5, 13, 28, c='#b88a68', rows=4, cols=2, roof='gable', pots=((.4, 3),), side=0)
    s.house(653, 15, 23, c='#8a5a54', cols=3, pots=((.7, 2),), stair=True, side=2.2)
    # Rosie's washing line between 33 and 35 and the diner's yard
    s.house(671, 27, 10.5, c='#d8ccc0', rows=1, cols=4, pots=(), on=((0, 1), (0, 2), (0, 3)) if hour != 'dusk' else ((0, 1),), side=2.4)
    s.box(675, 113.0, 676.6, 117.6, s.c('#a8a8b0')), s.box(674.6, 112.4, 677, 113.2, s.c('#c8c8cc'))                  # the kitchen's vent
    for u in (680, 685, 690, 695):                           # the scaffold of the sign, seen from the back
        s.line([(u, 117.6), (u, 106.2)], .4, I)
        s.line([(u, 117.4), (u + 2.6, 111)], .25, I)
    s.box(678.4, 105.8, 697, 112.4, s.c('#6a4048', 'side'))
    s.line([(678.4, 109), (697, 109)], .3, I)
    q = 1. if night_ else .55
    for y in (105.6, 112.6):                                 # its neon is seen as two red lines and a glow over the roof
        s.line([(678.2, y), (697.2, y)], .55, '#ff5a48')
        for i in range(10):
            s.lamp(679.4 + i * 1.85, y, 5, '#ff7048', .42 * q)
    s.lamp(687.6, 109, 34, '#ff7a50', .55 * q)
    s.house(700, 12, 22, c='#b0604c', cols=2, pots=((.3, 2),), side=1.6, on=((1, 0),))
    s.house(713, 15, 27, c='#7c4a50', rows=3, cols=2, pots=((.70, 2),), stair=True, side=1.8, on=((0, 0), (0, 1)))       # Rosie's
    m = 716.4
    for v in (-1.5, 1.5):                                    # her aerial with the small red lamp
        s.line([(m + v, 101), (m, 84.6)], .38, I)
    for i in range(6):
        w = 1.5 * (1 - i / 6.4)
        s.line([(m - w, 100.6 - i * 2.5), (m + w * .8, 98.4 - i * 2.5)], .22, I)
    s.line([(m, 84.6), (m, 82)], .35, I)
    s.d.ellipse((*s.P(m - .75, 80.7), *s.P(m + .75, 82.3)), fill='#ff3a30')
    s.lamp(m, 81.5, 13, '#ff4034', .95 if hour != 'dusk' else .8), s.lamp(m, 81.5, 4.5, '#ffb0a0', .9)
    s.house(729.5, 19, 24, c='#c09a70', rows=3, cols=3, roof='gable', pots=((.14, 2), (.74, 3)), side=0)
    x = 750.
    for w, h, c, ro in ((13, 21, '#a05848', 'flat'), (17, 26, '#8e6e60', 'flat'), (12, 19, '#b87858', 'gable'), (20, 23, '#94544c', 'flat'), (14, 28, '#a88468', 'gable'), (18, 20, '#86565a', 'flat'), (13, 24, '#b06a52', 'flat'), (16, 18, '#9a7a68', 'gable')):
        s.house(x, w, h, c=c, rows=3, cols=2 if w < 16 else 3, roof=ro, pots=((r.uniform(.1, .7), r.randint(1, 3)),), stair=r.random() < .5, side=1.8 if ro == 'flat' else 0)
        x += w + r.choice((.6, 1.4, 5))
    for x0, x1, y in ((637, 654, 116), (668, 672, 121), (760, 778, 117), (812, 836, 119)):                               # washing between the houses
        s.line([(x0, y), ((x0 + x1) / 2, y + 1.2), (x1, y)], .18, I)
        for i in range(int((x1 - x0) / 2.6)):
            u = x0 + 1.4 + i * 2.6
            s.box(u, y + .9, u + 1.5, y + r.uniform(2.4, 3.8), s.c(r.choice(('#f4ecdc', '#e8a0a0', '#a0c0dc', '#f0d088', '#f4ecdc')), r.choice(('front', 'sun'))))
    for x in (628, 664, 706, 746, 806, 868, 900, 926):       # a fence and lamps along the edge
        s.line([(x, 129.6), (x, 123)], .3, I)
        if hour in ('night', 'dark'):
            s.lamp(x, 122.6, 8, '#ffc878', .8 if hour == 'night' else .5)
        s.d.ellipse((*s.P(x - .6, 122), *s.P(x + .6, 123.2)), fill='#ffe2a0' if hour != 'dawn' else s.c('#ffffff'))
    s.line([(x, top(x) - 1.6) for x in range(618, 950, 4)], .25, I)
    for x in range(618, 950, 4):
        s.line([(x, top(x) - 1.7), (x, top(x) + .3)], .25, I)
    # the lighthouse on the last rock
    s.poly([(966, 152.4), (972, 147), (984, 145), (998, 147.5), (1008, 152.4)], s.c('#7a6a68'))
    s.poly([(980, 146), (981.4, 122), (986.6, 122), (988, 146)], s.c('#f0e8dc'))
    s.poly([(980, 146), (981.4, 122), (983.2, 122), (982.8, 146)] if A['left'] else [(988, 146), (986.6, 122), (984.8, 122), (985.2, 146)], s.c('#fff4e4', 'sun'))
    for a, b in ((127, 131), (136, 140.6)):
        s.poly([(980.0 + (146 - a) * .058, a), (988.0 - (146 - a) * .058, a), (988.0 - (146 - b) * .058, b), (980.0 + (146 - b) * .058, b)], s.c('#c04a44'))
    s.box(980.6, 121, 987.4, 122.2, I), s.box(982, 116.8, 986, 121, '#ffe8a8' if hour != 'dawn' else s.c('#dce8ee'))
    s.poly([(981.4, 117), (984, 113.4), (986.6, 117)], s.c('#b04440'))
    if hour != 'dawn':
        s.lamp(984, 118.8, 26, '#ffe8b0', .85 if night_ else .5)
    if hour == 'dawn':                                       # the sun stands behind the roofs and eats their edges
        for x, y, q, c in ((664, 106, 120, '#ffe890'), (700, 100, 90, '#fff0b0'), (728, 100, 70, '#ffe8a0'), (640, 112, 60, '#ffd0a0')):
            s.lamp(x, y, q, c, .42)
    out = s.finish(W, y0, y1, den)
    # warm or cold edges where roofs meet the sky, on the side of the light
    a = out[..., 3]
    q = max(1, round(.55 * den))
    lit_ = np.clip(a - np.roll(a, (round(.35 * den), q if A['left'] else -q), (0, 1)), 0, 1) * (np.arange(a.shape[0]) < (150 - y0) * den)[:, None]
    _into(out[..., :3], _rgb(A['edge']), lit_ * dict(dusk=.85, night=.35, dark=.55, dawn=.9)[hour] * (a > .8))
    n = fractal(out.shape[1], out.shape[0], 120, 50, np.random.default_rng(2), 3)[..., None] - .5
    out[..., :3] = np.clip(out[..., :3] * (1 + n * .22), 0, 1)
    return out.astype(np.float32)


# ---------------------------------------------------------------------------------------------- the wheel of Lamplight Pier from afar
IRON = dict(dusk=('#492b55', '#8a4c62', '#ffc88a'), night=('#1d1846', '#4a2f5c', '#ffb868'), dark=('#0c1636', '#20365e', '#86a6e4'), dawn=('#5d6488', '#9a94a8', '#fff0c8'))
CARS = ('#e85a4a', '#f0b040', '#4ab0c0', '#c85ab0')
BULBS = ('#ff8ac0', '#8ae8ff', '#ffd060')
RIM = '#ffe8a8'


class _Pier:
    """silhouettes with a coloured layer on top; units in"""

    def __init__(s, hour, x0, x1, y0, y1, k):
        s.h, s.x0, s.y0, s.k = hour, x0, y0, k
        s.size = (int((x1 - x0) * k), int((y1 - y0) * k))
        s.m, s.t, s.g = Image.new('L', s.size, 0), Image.new('RGBA', s.size, (0, 0, 0, 0)), Image.new('RGBA', s.size, (0, 0, 0, 0))
        s.d, s.p, s.l = ImageDraw.Draw(s.m), ImageDraw.Draw(s.t), ImageDraw.Draw(s.g)                 # shape, paint, what shines by itself
        s.bulbs = []

    def P(s, x, y):
        return (x - s.x0) * s.k, (y - s.y0) * s.k

    def line(s, pts, w=.5):
        s.d.line([s.P(*q) for q in pts], fill=255, width=max(1, int(w * s.k)), joint='curve')

    def box(s, x, y, x2, y2, c=None):
        s.d.rectangle((*s.P(x, y), *s.P(x2, y2)), fill=255)
        if c:
            s.p.rectangle((*s.P(x, y), *s.P(x2, y2)), fill=c)

    def poly(s, pts, c=None):
        s.d.polygon([s.P(*q) for q in pts], fill=255)
        if c:
            s.p.polygon([s.P(*q) for q in pts], fill=c)

    def ring(s, x, y, r, w):
        s.d.ellipse((*s.P(x - r, y - r), *s.P(x + r, y + r)), outline=255, width=max(1, int(w * s.k)))

    def dot(s, x, y, r, c=None):
        s.d.ellipse((*s.P(x - r, y - r), *s.P(x + r, y + r)), fill=255)
        if c:
            s.p.ellipse((*s.P(x - r, y - r), *s.P(x + r, y + r)), fill=c)


def _stall(p, r, x, t, w, deck, e, dim):
    """the inside of one lit stall: warm back wall, shelves, prizes on strings, a counter with stripes, somebody behind it"""
    c = lambda q: hexmix(q, '#fbe8d0', .35) if dim else q
    B = lambda x0, y0, x1, y1, q: p.l.rectangle((*p.P(x0, y0), *p.P(x1, y1)), fill=c(q))
    h = deck - t
    B(x, t, x + w, deck, '#d8823c'), B(x, t, x + w, t + h * .62, '#ffb858'), B(x + w * .12, t, x + w * .88, t + h * .40, '#ffd68c')
    for i in range(int(w / (2.6 * e))):                      # prizes
        u = x + (1.6 + i * 2.6) * e
        v = t + h * r.uniform(.26, .46)
        p.l.ellipse((*p.P(u - .8 * e, v - .8 * e), *p.P(u + .8 * e, v + .9 * e)), fill=c(r.choice(('#7a92b0', '#c84a50', '#4a9a94', '#f4e8d4', '#8a4a80'))))
    u = x + w * r.uniform(.25, .75)                           # a Strand, and a customer
    p.l.ellipse((*p.P(u - 1.1 * e, t + h * .40), *p.P(u + 1.1 * e, t + h * .40 + 2.4 * e)), fill=c('#5a3040')), B(u - 1.6 * e, t + h * .40 + 2.2 * e, u + 1.6 * e, deck - h * .3, '#5a3040')
    n = max(3, int(w / (2.4 * e)))
    for i in range(n):
        B(x + w * i / n, deck - h * .32, x + w * (i + 1) / n, deck, ('#b8463c', '#f0dcb8')[i % 2])
    B(x, deck - h * .36, x + w, deck - h * .28, '#7a3a34')
    if r.random() < .7:
        u = x + w * r.uniform(.1, .9)
        p.dot(u, deck - 6.2 * e, 1.2 * e), p.box(u - 1.2 * e, deck - 5 * e, u + 1.2 * e, deck - .2 * e)
        p.l.ellipse((*p.P(u - 1.2 * e, deck - 7.4 * e), *p.P(u + 1.2 * e, deck - 5 * e)), fill=c('#3a2440')), B(u - 1.3 * e, deck - 5 * e, u + 1.3 * e, deck, '#3a2440')


def _disc(p, cx, cy, R, lit, upright=True, turn_=.1):
    """rings, sixteen spokes, sixteen cars; the bulbs in the pattern Kettle Street sees through its gate"""
    e = R / 55
    for q, w in ((1., 1.05), (.88, .62), (.42, .60)):
        p.ring(cx, cy, R * q, w * max(e, .7))
    n = 16
    for i in range(n * 2):                                   # the lattice between the two outer rings
        a, b = math.pi * i / n + turn_, math.pi * (i + 1) / n + turn_
        q = (1., .88) if i % 2 else (.88, 1.)
        p.line([(cx + R * q[0] * math.cos(a), cy + R * q[0] * math.sin(a)), (cx + R * q[1] * math.cos(b), cy + R * q[1] * math.sin(b))], .28 * e)
    for i in range(n):
        t = math.pi * i / 8 + turn_
        x, y = cx + R * math.cos(t), cy + R * math.sin(t)
        p.line([(cx, cy), (x, y)], .42 * e)
        t2 = t + math.pi / 16                                # wire stays: a cathedral window
        p.line([(cx + R * .42 * math.cos(t), cy + R * .42 * math.sin(t)), (cx + R * .88 * math.cos(t2), cy + R * .88 * math.sin(t2))], .18 * e)
        p.line([(cx + R * .42 * math.cos(t + math.pi / 8), cy + R * .42 * math.sin(t + math.pi / 8)), (cx + R * .88 * math.cos(t2), cy + R * .88 * math.sin(t2))], .18 * e)
        c, w = CARS[i % 4], 3.5 * e
        if upright:
            p.line([(x - w * .9, y + 2.9 * e), (x, y - .4 * e), (x + w * .9, y + 2.9 * e)], .4 * e)
            p.d.pieslice((*p.P(x - w, y - .6 * e), *p.P(x + w, y + 6.4 * e)), 0, 180, fill=255)
            p.p.pieslice((*p.P(x - w * .8, y + .2 * e), *p.P(x + w * .8, y + 5.7 * e)), 0, 180, fill=c)
            p.d.pieslice((*p.P(x - w * 1.1, y - 2.2 * e), *p.P(x + w * 1.1, y + 2. * e)), 180, 360, fill=255)
            p.p.pieslice((*p.P(x - w * .9, y - 1.7 * e), *p.P(x + w * .9, y + 1.8 * e)), 180, 360, fill='#f0e4cc')
        else:                                                # a round car looks the same whichever way it hangs
            p.dot(x, y, 2.7 * e), p.dot(x, y, 2.0 * e, c), p.dot(x, y, .9 * e, '#f0e4cc')
    p.dot(cx, cy, 3.6 * e), p.dot(cx, cy, 2.2 * e, '#d8a040')
    if lit:
        m = max(48, int(R * 1.7) // 4 * 4)
        p.bulbs += [(cx + R * math.cos(2 * math.pi * i / m), cy + R * math.sin(2 * math.pi * i / m), RIM if i % 2 else '#ffb848', 1.) for i in range(m)]
        for i in range(n):
            t = math.pi * i / 8 + turn_
            k = max(4, int(R / 9))
            p.bulbs += [(cx + R * q * math.cos(t), cy + R * q * math.sin(t), BULBS[i % 3], .9) for q in np.linspace(.20, .84, k)]
        p.bulbs += [(cx + 6 * e * math.cos(t * .785), cy + 6 * e * math.sin(t * .785), RIM, .9) for t in range(8)]


def _ink(p, den, lit, r_bulb=.74):
    """silhouette, colour, edge light and bulbs in one picture; returns float RGBA at `den` texels per unit"""
    dark_, mid, edge = IRON[p.h]
    a = np.asarray(p.m, np.float32) / 255
    y = np.linspace(0, 1, a.shape[0])[:, None]
    c = _ramp(np.broadcast_to(smooth(.25, .85, y), a.shape), (0, dark_), (1, mid))
    t = np.asarray(p.t, np.float32) / 255                     # paint in the light of the hour
    k = dict(dusk=(.52, .36, .42), night=(.62, .46, .50) if lit else (.3, .26, .44), dark=(.16, .22, .40), dawn=(.92, .86, .88))[p.h]
    _into(c, t[..., :3] * np.array(k, np.float32) + _rgb(dark_) * (.50 if p.h == 'dusk' else .12), t[..., 3])
    t = np.asarray(p.g, np.float32) / 255
    _into(c, t[..., :3], t[..., 3])
    q = max(1, int(.34 * p.k)) * (-1 if p.h == 'dawn' else 1)
    rim = np.clip(a - np.roll(a, (q if p.h != 'night' else -q, q) if p.h in ('dusk', 'dawn') else (abs(q), 0), (0, 1)), 0, 1)
    _into(c, _rgb(edge), rim * dict(dusk=.85, night=.45, dark=.62, dawn=.85)[p.h])
    rgb = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)), Image.fromarray((a * 255).astype(np.uint8))
    out = tuple(round(v * den / p.k) for v in p.size)
    pm = np.asarray(rgb[0], np.float32) / 255 * a[..., None]
    f = lambda v: np.asarray(Image.fromarray(v).resize(out, Image.BOX if p.k % den == 0 else Image.LANCZOS), np.float32)
    a = np.clip(f(a), 0, 1)
    c = np.stack([f(pm[..., i].copy()) for i in range(3)], -1) / np.maximum(a, 1e-3)[..., None]
    if lit and p.bulbs:
        core, halo = np.zeros((*a.shape, 3), np.float32), np.zeros((*a.shape, 3), np.float32)
        big = np.zeros_like(a)
        for x, y, col, k in p.bulbs:
            X_, Y_ = (x - p.x0) * den, (y - p.y0) * den
            R_ = r_bulb * den * 4.5
            i0, i1, j0, j1 = max(0, int(Y_ - R_)), min(a.shape[0], int(Y_ + R_) + 1), max(0, int(X_ - R_)), min(a.shape[1], int(X_ + R_) + 1)
            if i1 <= i0 or j1 <= j0:
                continue
            d = np.hypot(np.arange(i0, i1)[:, None] + .5 - Y_, np.arange(j0, j1)[None] + .5 - X_) / (r_bulb * den)
            core[i0:i1, j0:j1] = np.maximum(core[i0:i1, j0:j1], (smooth(1.25, .6, d) * k)[..., None] * _rgb(col))
            big[i0:i1, j0:j1] = np.maximum(big[i0:i1, j0:j1], smooth(1.25, .6, d))
            halo[i0:i1, j0:j1] += (np.clip(1 - d / 4.5, 0, 1) ** 2 * .5 * k)[..., None] * _rgb(col)
        wide = np.stack([nd.gaussian_filter(halo[..., i], 6. * den) for i in range(3)], -1) * 2.4
        z = .55 if p.h == 'dawn' else 1.
        glow = 1 - np.exp(-(halo + wide) * z)
        ga = np.clip(glow.max(-1) * 1.05, 0, 1)
        lum_ = np.maximum(core, glow * .95)
        c = 1 - (1 - np.clip(c, 0, 1)) * (1 - glow * .8)
        A = 1 - (1 - a) * (1 - ga)
        c = (c * a[..., None] + glow / np.maximum(ga, 1e-3)[..., None] * (1 - a[..., None]) * ga[..., None]) / np.maximum(A, 1e-3)[..., None]
        _into(c, np.maximum(core, lum_ * 0) / np.maximum(big, 1e-3)[..., None], big)
        a = np.maximum(A, big)
    return np.concatenate([np.clip(c, 0, 1), a[..., None]], -1).astype(np.float32)


def wheel_layer(W, y0, y1, den, hour='dusk', hub=(470, 126), r=55, disc=True, lit=None):
    """the pier with its wheel seen from the side, hub at `hub`, radius r: legs, pier head with its flag, carousel hall, stalls, lamps, piles, and all of it once
    more upside down in the water. disc=False leaves the wheel itself out (it is hung there by turn())"""
    lit = hour in LIT if lit is None else lit
    k = max(8, int(den * 4))
    cx, cy = hub
    p = _Pier(hour, 0, W, y0, y1, k)
    e, R = r / 55, r
    deck = cy + R * 1.09
    if disc:
        _disc(p, cx, cy, R, lit)
    for sd in (-1, 1):                                       # legs, splayed, tied twice
        p.line([(cx, cy), (cx + sd * R * .62, deck)], 2.0 * e)
        p.line([(cx, cy), (cx + sd * R * .30, deck)], 1.1 * e)
    for q in (.42, .74):
        p.line([(cx - R * .62 * q, cy + R * 1.09 * q), (cx + R * .62 * q, cy + R * 1.09 * q)], .7 * e)
    p.dot(cx, cy, 3.4 * e), p.dot(cx, cy, 2.0 * e, '#d8a040')
    a, b = cx - R * 1.5, W + 4
    p.box(a, deck, b, deck + 1.9 * e)
    p.box(a, deck + .1 * e, b, deck + .5 * e, '#d8b898')
    u, i, r_ = a + 1, 0, random.Random(6)
    while u < b:                                             # piles with braces, mussels at the water line
        p.line([(u, deck), (u + r_.uniform(-.3, .3), deck + 12 * e)], 1.1 * e)
        p.line([(u, deck + 2 * e), (u + 9 * e, deck + 11 * e)] if i % 2 else [(u + 9 * e, deck + 2 * e), (u, deck + 11 * e)], .35 * e)
        u, i = u + 9 * e, i + 1
    for h, w in ((4.6, .5), (2.5, .28)):
        p.line([(a, deck - h * e), (b, deck - h * e)], w * e)
    for i in range(int((b - a) / (2.8 * e))):
        p.line([(a + i * 2.8 * e, deck - 4.6 * e), (a + i * 2.8 * e, deck)], .25 * e)
    x = a + 6 * e                                            # the kiosk on the pier head with its flag, the bandstand
    p.box(x, deck - 12 * e, x + 10 * e, deck, '#b88a7a'), p.box(x + 3 * e, deck - 9 * e, x + 7 * e, deck - 3 * e, '#ffcf80' if lit else '#6a4a68')
    p.poly([(x - 2 * e, deck - 12 * e), (x + 12 * e, deck - 12 * e), (x + 5 * e, deck - 20 * e)], '#c8705a')
    p.line([(x + 5 * e, deck - 19 * e), (x + 5 * e, deck - 32 * e)], .5 * e)
    p.poly([(x + 5 * e, deck - 32 * e), (x + 14 * e, deck - 30 * e), (x + 5 * e, deck - 27 * e)], '#e8d8c0')
    x = cx + R * 1.18                                        # carousel hall: a glass lantern under a round roof
    w = 42 * e
    p.d.pieslice((*p.P(x, deck - 40 * e), *p.P(x + w, deck - 4 * e)), 180, 360, fill=255)
    for i in range(6):                                       # panels of the canopy
        q0, q1 = i / 6, (i + 1) / 6
        f = lambda q: (x + w * q, deck - 22 * e - 17 * e * math.sqrt(max(0, 1 - (2 * q - 1) ** 2)))
        p.p.polygon([p.P(*f(q0)), p.P(*f((q0 + q1) / 2)), p.P(*f(q1)), p.P(x + w * q1, deck - 22 * e), p.P(x + w * q0, deck - 22 * e)], fill=('#c8584a', '#ecd8bc')[i % 2])
    p.poly([(x + w * .42, deck - 38 * e), (x + w * .58, deck - 38 * e), (x + w * .5, deck - 47 * e)], '#d8a040')
    p.box(x - 1 * e, deck - 22 * e, x + w + 1 * e, deck - 19.5 * e, '#d8a040')
    for i in range(9):
        p.line([(x + w * i / 8, deck - 20 * e), (x + w * i / 8, deck)], .8 * e)
        if lit and i < 8:
            u0, u1 = x + w * i / 8 + .5 * e, x + w * (i + 1) / 8 - .5 * e
            p.box(u0, deck - 19 * e, u1, deck - 1.5 * e)
            for j in range(6):                               # brightest under the canopy
                p.l.rectangle((*p.P(u0, deck - 19 * e + j * 2.9 * e), *p.P(u1, deck - 19 * e + (j + 1) * 2.9 * e)), fill=hexmix(hexmix('#ffe0a0', '#e07a38', j / 6 + .12 * (i % 2)), '#fbe8d0', .35 if hour == 'dawn' else 0))
    for i in range(3):                                       # horses, tiny, in front of the light
        q = x + w * (.24 + .25 * i)
        p.dot(q, deck - 8 * e, 2.2 * e), p.line([(q + 1.6 * e, deck - 9 * e), (q + 3.4 * e, deck - 12.6 * e)], 1.2 * e), p.line([(q, deck - 19 * e), (q, deck - 2 * e)], .35 * e)
        if lit:
            p.l.ellipse((*p.P(q - 3 * e, deck - 10 * e), *p.P(q + 2.4 * e, deck - 6.4 * e)), fill='#6a3040')
            p.l.line([p.P(q + 1.2 * e, deck - 8.6 * e), p.P(q + 3 * e, deck - 12.4 * e), p.P(q + 4.4 * e, deck - 11.4 * e)], fill='#6a3040', width=int(1.4 * e * k), joint='curve')
            for v in (-2.2, 1.6):
                p.l.line([p.P(q + v * e, deck - 7 * e), p.P(q + (v - 1.2) * e, deck - 3.6 * e)], fill='#6a3040', width=int(.7 * e * k))
            p.l.line([p.P(q, deck - 19 * e), p.P(q, deck - 2 * e)], fill='#fff0c0', width=max(1, int(.5 * e * k)))
    if lit:
        p.bulbs += [(x + w * i / 12, deck - 20.8 * e, RIM, .9) for i in range(13)]
    x += w + 10 * e                                          # the Midway: striped tents, each a little different
    i = 0
    while x < b:
        w, h = r_.uniform(17, 30) * e, r_.uniform(9, 14) * e
        c = r_.choice(('#c8584a', '#4a90a0', '#d8a048', '#a8587a'))
        t = deck - h
        p.box(x, t, x + w, deck, '#8a6a70')
        if lit:
            _stall(p, r_, x, t, w, deck, e, hour == 'dawn')
        n = max(3, int(w / (3.4 * e)))
        ph = h * r_.uniform(.45, .85)
        for j in range(n):
            q = lambda v: (x + w * (.5 + (v - .5) * .22), t - ph)
            p.poly([(x - 1 * e + (w + 2 * e) * j / n, t + 1.4 * e), q(j / n), q((j + 1) / n), (x - 1 * e + (w + 2 * e) * (j + 1) / n, t + 1.4 * e)], c if j % 2 else '#ecdcc4')
        if not lit:                                          # shut: a dust sheet hangs over the counter
            p.p.rectangle((*p.P(x + 1 * e, t + 2 * e), *p.P(x + w - 1 * e, deck - 1 * e)), fill='#d8ccd0')
        else:
            p.bulbs += [(x + w * j / n, t + 1.6 * e, r_.choice((RIM, '#ffb848', '#ff9ab8', '#a0f0d0')), .9) for j in range(n + 1)]
        p.line([(x + w / 2, t - ph), (x + w / 2, t - ph - 5 * e)], .4 * e), p.poly([(x + w / 2, t - ph - 5 * e), (x + w / 2 + 4 * e, t - ph - 4 * e), (x + w / 2, t - ph - 3 * e)], c)
        x += w + r_.uniform(4, 14) * e
        i += 1
    u = a + 22 * e
    while u < b:                                             # lamp posts and the strings between them
        p.line([(u, deck), (u, deck - 21 * e)], .6 * e)
        p.dot(u, deck - 22 * e, 1.5 * e, '#f4e8d0')
        v = u + 32 * e
        sag = lambda q: (u + (v - u) * q, deck - 20.5 * e + 4 * e * 4 * q * (1 - q))
        p.line([sag(q / 8) for q in range(9)], .2 * e)
        if lit:
            p.bulbs.append((u, deck - 22 * e, '#fff0c0', 1.2))
            p.bulbs += [(*sag(q / 7), RIM if q % 2 else '#ffb848', .8) for q in range(1, 7)]
        u = v
    out = _ink(p, den, lit)
    # the water under it: everything once more, upside down, torn by the swell
    wl = int((deck + 11 * e - y0) * den)
    n = out.shape[0] - wl
    if n > 8:
        yy = np.arange(n) / den
        g = np.random.default_rng(4)
        src = np.clip(wl - 1 - (yy * 1.25 * den).astype(int), 0, wl - 1)
        rowf = np.log(yy / 8 + 1) * 22
        X_ = np.arange(out.shape[1]) / den
        wob = (np.sin(rowf[:, None] * 1.7 + X_[None] * 2 * math.pi * 11 / W) + .6 * np.sin(rowf[:, None] * 3.9 + X_[None] * 2 * math.pi * 23 / W)) * (.35 + yy[:, None] * .035) * den
        jj = np.clip(np.arange(out.shape[1])[None] + wob.astype(int), 0, out.shape[1] - 1)
        m = out[src[:, None], jj]
        wavy = fractal(out.shape[1], n, 60, max(4, n / den / 3.2), g, 3) - .5
        slit = smooth(-.30, .22, np.sin(rowf[:, None] * 2.3 + 2.2 * np.sin(X_[None] * 2 * math.pi * 7 / W)) * .5 + wavy * 2.2)
        blur_ = nd.gaussian_filter(m, (1.3 * den, .5 * den, 0))
        if lit:                                              # every bulb is drawn out into a small upright stroke
            blur_ = np.maximum(blur_, nd.maximum_filter1d(nd.uniform_filter1d(m, max(2, int(1.2 * den)), 1), max(2, int(2.6 * den)), 0) * np.array([1, 1, 1, .85], np.float32))
        m = m * .35 + blur_ * .65
        low = 1 - smooth(R * 1.1, R * 2.1, yy)[:, None]
        m[..., 3] = np.clip(m[..., 3] * (1.25 if lit else .60) * slit * low, 0, 1)
        q = out[wl:, :, 3:]
        out[wl:] = np.where(q > .05, out[wl:], m)
        if not disc:                                         # the turning wheel still lies in the water
            out[wl:] = wheel_layer(W, y0, y1, den, hour, hub, r, True, lit)[wl:]
    return out


# ---------------------------------------------------------------------------------------------- things for the rooms
def _file(name, fn):
    """draws a picture once; drawn again when this file changes"""
    code = hashlib.md5(open(__file__, 'rb').read()).hexdigest()[:10]
    f = os.path.join(art2d.DIR, f'skysea_{name}_{code}.png')
    if not os.path.exists(f):
        im = fn()
        im = im if isinstance(im, Image.Image) else Image.fromarray(post.to8(im), 'RGBA')
        im.save(f + f'.{os.getpid()}', 'PNG')
        os.replace(f + f'.{os.getpid()}', f)
    return f


def shown(K, f, top=3.2):
    """material for a painted picture that comes out of the paint step of this room (its LOOK) in exactly the colours it was painted in"""
    L = dict(post.LOOK, **K.look)
    keys = ('exposure', 'white', 'sat', 'contrast', 'lift', 'gain', 'shadow_tint', 'light_tint', 'tint')

    def make():
        a = np.asarray(Image.open(f).convert('RGBA'), np.float32) / 255
        lin_ = lambda v: np.where(v <= .04045, v / 12.92, ((np.maximum(v, 0) + .055) / 1.055) ** 2.4).astype(np.float32)
        want = np.clip(lin_(a[..., :3]), .0006, 1)
        q = want.copy()
        for _ in range(9):                                   # the paint step backwards
            q = np.clip(q * (want / np.maximum(lin_(post.tone(q, L)), .0006)) ** .85, 0, top)
        return np.concatenate([post.srgb(np.sqrt(q / top)), a[..., 3:]], -1)
    g = _file('shown_' + hashlib.md5((os.path.basename(f) + repr([L.get(n) for n in keys]) + str(top)).encode()).hexdigest()[:10], make)
    m = backdrop(g, top)
    t = m.node_tree
    if not any(n.type == 'GAMMA' for n in t.nodes):          # stored as a square root, so that the dark tones keep their steps
        e = next(n for n in t.nodes if n.type == 'EMISSION')
        i = t.nodes.new('ShaderNodeGamma')
        i.inputs[1].default_value = 2.
        src = e.inputs[0].links[0].from_socket
        t.links.new(src, i.inputs[0]), t.links.new(i.outputs[0], e.inputs[0])
    return m


def view(hour='dusk', x0=0, x1=640, cam=0, names=('sea', 'coast', 'wheel', 'mist'), place='steps', lit=None):
    """file of a painted picture: what a room shows between screen x0 and x1 when the left screen edge stands at `cam` (lines -28 to 388, density 2).
    lit=True / False switches the wheel against the hour (night, still dark: lit=False)"""
    from district import boardwalk as bw

    def make():
        out = Image.new('RGBA', (int((x1 - x0) * 2), 832))
        for n in ('sea', 'coast', 'wheel', 'mist'):
            if n not in names or (n == 'mist' and hour != 'dark'):
                continue
            hub, r = bw.PLACES[place]
            tag = f'{n}_{hour}' + (f'_{place}_{lit}' if n == 'wheel' else '')
            f = dict(sea=lambda: sea_layer(1024, -28, 388, 2, hour), coast=lambda: coast_layer(1024, -28, 388, 2, hour), mist=lambda: mist_layer(1024, -28, 388, 2),
                     wheel=lambda: wheel_layer(1024, -28, 388, 2, hour, hub, r, True, lit))[n]
            t = Image.open(_file(tag, f)).convert('RGBA')
            x = -round((x0 + dict(sea=.05, coast=.12, wheel=bw.WHEEL, mist=.30)[n] * cam) * 2) % 2048 - 2048
            while x < out.width:
                if x > -2048:
                    out.alpha_composite(t.crop((max(-x, 0), 0, min(2048, out.width - x), 832)), (max(x, 0), 0))
                x += 2048
        return out
    return _file('view_' + hashlib.md5(repr((hour, x0, x1, cam, names, place, lit)).encode()).hexdigest()[:10], make)


def behind(K, hour='dusk', u0=0, u1=640, d=9., cam=0, y1=388, **o):
    """hangs that view (see view) as a painted backdrop at depth d metres behind an opening: panes of the carousel hall, a window of the taffy kitchen"""
    f = view(hour, u0, u1, cam, **o)
    z = lambda y: Z(y, d)
    c = geo.card(f, X((u0 + u1) / 2), (z(-28) + z(388)) / 2, X(u1 - u0), z(-28) - z(388), y=d, name='view noink flat')
    c.data.materials[0] = shown(K, f)
    return c


def turn(K, hour='night', place='steps', hub=None, r=None, speed=4., name='farwheel', **more):
    """the far wheel as a moving sprite that turns (degrees a second) on the layer of the pier: take LAYERS=pick(hour, .., place=place, still=False) with it.
    Its cars are round here, so they look right upside down. more: requires / unless"""
    from district import boardwalk as bw
    (hx, hy), r = hub or bw.PLACES[place][0], r or bw.PLACES[place][1]
    m = r + 9 * r / 55 + 22                                  # room for the glow, which ends before the picture does

    def make():
        p = _Pier(hour, -m, m, -m, m, 12)
        _disc(p, 0, 0, r, hour in LIT, upright=False)
        a = _ink(p, 3, hour in LIT)
        q = np.linspace(-m, m, a.shape[0])
        a[..., 3] *= 1 - smooth(m - 20, m, np.hypot(q[:, None], q[None]))
        return a
    f = _file(f'disc_{hour}_{r}', make)
    d = 40.
    c = geo.card(f, X(hx), Z(hy, d), 2 * m / core.S, 2 * m / core.S / core.CT, y=d, name='wheel noink flat')
    c.data.materials[0] = shown(K, f)
    K.sprite(name, 'spin', hx, hy, [c], speed=speed, squash=1., parallax=bw.WHEEL, **more)
    return c


def _boat(what, hour, k=24):
    """small things that swim: barge, trawler, sails"""
    dark_, edge, mid = TINT[hour]
    night_ = hour in ('night', 'dark')
    im = Image.new('RGBA', (32 * k, 26 * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    q = lambda *v: tuple(x * k for x in v)
    poly = lambda c, *v: d.polygon([q(*p) for p in v], fill=c)
    box = lambda c, *v: d.rectangle(q(*v), fill=c)
    line = lambda c, w, *v: d.line([q(*p) for p in v], fill=c, width=max(1, int(w * k)), joint='curve')
    W_ = 24.4                                                # water line
    if what == 'barge':                                      # Crane & Daughter: a black hull, an arm with a ball, one lit cab
        poly(dark_, (3, 20.6), (29, 20.6), (28.2, W_), (4.4, W_))
        box(edge, 3, 20.5, 29, 20.8)
        box(mid, 17, 16.2, 21.5, 20.6), box('#ffdf9c' if night_ else edge, 17.6, 16.9, 20.4, 18.8), box(dark_, 16.7, 15.7, 21.8, 16.3)
        for a in ((18.0, 16.), (19.4, 16.)):
            line(dark_, .35, a, (5.6, 4.6))
        for i in range(7):
            u = i / 7
            line(dark_, .2, (18 - 12.4 * u, 16 - 11.4 * u), (19.4 - 13.8 * (u + .07), 16 - 11.4 * (u + .07)))
        line(dark_, .18, (5.6, 4.6), (5.6, 13.6)), d.ellipse(q(4.5, 13.4, 6.7, 15.6), fill=dark_)
        line(dark_, .2, (21, 15.8), (25.6, 20.4)), box(mid, 23.6, 18.6, 27.6, 20.6)
    elif what == 'trawler':
        poly('#a04a48' if not night_ else mid, (7, 20.2), (23, 21), (26, 19.6), (24.4, W_), (9, W_)), line(edge, .3, (7, 20.2), (23, 21), (26, 19.6))
        box('#e8dcc8' if not night_ else dark_, 18, 16.6, 22, 20.8), box('#ffd890' if night_ else mid, 18.7, 17.4, 21.3, 19), box(dark_, 17.6, 16.2, 22.4, 16.8)
        line(dark_, .3, (14, 20.8), (14, 10)), line(dark_, .2, (14, 10.4), (8, 20)), line(dark_, .2, (14, 10.4), (18, 16.4))
    else:
        poly('#fff0d8' if not night_ else mid, (15, 5), (15, 21.4), (24, 21.4)), poly('#f0c0a8' if not night_ else dark_, (14.2, 7), (14.2, 21.4), (8.5, 21.4))
        line(dark_, .25, (14.6, 4), (14.6, 22)), poly(dark_, (8, 22), (24.6, 22), (22.4, W_), (10, W_))
    box((*Image.new('RGB', (1, 1), dark_).getpixel((0, 0)), 90), 6, W_, 27, W_ + .5)
    return im


def afloat(K, what='sails', x=420, y=156, hour='dusk', size=26, to=(46, 0), period=90, parallax=.05, name=None, **more):
    """something small on the far water that drifts there and back: sails, trawler (lamp lit at night), barge (Crane & Daughter's, with arm and ball).
    x, y = its water line in units of the layer, size = length in units, to = its way, period in seconds. more: requires / unless"""
    f = _file(f'boat_{what}_{hour}', lambda: _boat(what, hour))
    w = size * 32 / 26
    h, d = w * 26 / 32, 38.
    c = geo.card(f, X(x), Z(y - h * (.5 - 1.6 / 26), d), w / core.S, h / core.S / core.CT, y=d, name='boat noink flat')
    c.data.materials[0] = shown(K, f)
    K.sprite(name or f'{what}{int(x)}', 'drift', x, y, [c], to=list(to), period=period, bob=[.5, 5, 1.2], parallax=parallax, **more)
    return c


# ---------------------------------------------------------------------------------------------- contact sheets
def _pier(K, hour, cam=900):
    """a piece of the pier in that light, with people and one red ring, to judge the light and how things read"""
    from kit import pier as pr
    behind(K, hour, 0, 640, d=12., cam=cam)
    pr.deck(K, 0, 640, wet=.5 if hour == 'night' else 0.)
    pr.rail(K, 0, 640)
    for x, on in ((63.3 * 2, hour == 'night'), (63.3 * 7, hour == 'night')):
        pr.lamp(K, x, lit=on)
    pr.lamp_string(K, 63.3 * 2, 63.3 * 3, lit=hour in ('night', 'dark')), pr.lamp_string(K, 63.3 * 6, 63.3 * 7, lit=hour == 'night')
    for i, (who, x, y) in enumerate((('nico', 210, 262), ('townb', 330, 236), ('dogs_heavy', 470, 300), ('towna', 560, 246))):
        geo.person(who, X(x), D(y), flip=i % 2 == 1)

    @art2d.cached
    def ring(v=2):
        im = Image.new('RGBA', (600, 200))
        d = ImageDraw.Draw(im)
        d.ellipse((6, 6, 594, 194), fill=(255, 60, 50, 60), outline=(255, 70, 56, 255), width=12)
        return im
    geo.floor_card(ring(), X(350), D(300), 3.4, 3.4, .02, glow=.9, name='floor noink flat')


def sheet_dusk(K):
    """the light of dusk on planks, rail and people"""
    _pier(K, 'dusk')


def sheet_night(K):
    """the open fair"""
    _pier(K, 'night')


def sheet_dark(K):
    """four in the morning, the first string of lamps is back"""
    _pier(K, 'dark')


def sheet_dawn(K):
    """the first sun"""
    _pier(K, 'dawn', 1100)


def sheet_hours(K):
    """the four skies side by side, 640 units each: dusk and night above, dark and dawn below"""
    for i, h in enumerate(('dusk', 'night', 'dark', 'dawn')):
        f = view(h, 0, 640, (0, 500, 900, 1200)[i])
        x, y = 160 + 320 * (i % 2), 61 + 182 * (i // 2)
        c = geo.card(f, X(x), Z(y + 13, 1), X(318), X(207) / core.CT, y=1. - .1 * (i // 2), name='view noink flat')
        c.data.materials[0] = shown(K, f)


def sheet_moving(K):
    """turn(), afloat() before the night, and the same place at dusk"""
    c = behind(K, 'night', 0, 640, d=60., names=('sea', 'coast'))
    turn(K, 'night', hub=(200, 126), r=55)
    afloat(K, 'barge', 420, 158, 'night'), afloat(K, 'trawler', 520, 170, 'night', 34), afloat(K, 'sails', 340, 154, 'night', 16)
    afloat(K, 'barge', 420, 210, 'dusk', 40, name='b2'), afloat(K, 'trawler', 500, 212, 'dawn', 34, name='t2'), afloat(K, 'sails', 340, 208, 'dusk', 30, name='s2')
    for q in K.sprites:
        for o in q['objects']:
            o.hide_render = False


def _hours():
    from district import boardwalk as bw
    for h, f in (('dusk', sheet_dusk), ('night', sheet_night), ('dark', sheet_dark), ('dawn', sheet_dawn), ('night', sheet_hours), ('night', sheet_moving)):
        f.district, f.light, f.look = 'boardwalk', bw.HOURS[h]['light'], bw.HOURS[h]['LOOK']
    sheet_hours.size, sheet_moving.size = (640, -28, 336), (640, -28, 230)


_hours()
