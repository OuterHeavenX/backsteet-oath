"""Number 9, the last train of line 4, at full speed. Three cars seen from inside, and nothing outside but the dark.

THE PICTURE: a lit living room thrown through the night of the tunnel. The car is cut open towards us; behind its windows and over its roof the
tunnel flies past. Each car belongs to somebody else: the first to the passengers of the last night, the second to the people who want to cut her
up, the third to the man who drives her.

THE LIGHT: bare bulbs, warm as butter, against a green tunnel. In the second car most of them are dead and Greyline's clamp lamp throws a cold white
cone on the bare wall. The third is the warmest. Lamps of the tunnel wipe through all three.

THE STORIES
* Car 1, the last night. SO LONG, LINE 4: paper banner and confetti nobody ever swept up. The conductor's cap still lies on its seat, beside the paper
  with LAST TRAIN TONIGHT. The back door stands open, and its card says: REAR DOOR BANGS. IT IS NOT YOU.
* Car 2, the scrap crew. Half the bench is unscrewed and priced, a chalk line says CUT HERE, and under it, in another hand: OUCH. In the dust of the
  window over it: OTIS + THE 9.
* Car 3, his passengers. Otis has put a card on every seat, with the names of those who always sat there. MRS. OSTROW has her knitting. One says YOU.
* After the last run (quest train4) the second car is whole again: a bench sewn from old blankets, and the scrap order says NOT FOR SALE.
* Outside, now and then: the closed station MILL CUT, where one man still waits, and a family in a niche with a banner, GO OTIS GO.

FOR THE GAME: LAYERS holds two strips that repeat and slide by themselves (`scroll`): `tunnel` (the wall) and `tunnel_near` (the iron columns between
the tracks, faster). Their pictures are the parts sp_tunnel.webp and sp_tunnel_near.webp, which this file paints (far off the picture, x 6000)."""
import contextlib
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from kit import art2d, life as lf, skysea as ss, subway as sb, under as ul
from kit.arch import *
from kit.works import _note, _riv, _t
from scn import core, geo, out
from scn.all import *
from scn.shade import Sh, cached

PREVIEW = ['nico', 'grays_brawler', 'grays_flanker', 'grays_weapon', 'moles_brawler', 'grays_blocker', 'lutz', 'otis']
NEVER = 'act4_done & !act4_done'                                     # pictures the layers use; never shown as moving parts
TOP, LOW = -30, 222                                                  # lines the tunnel strips cover
FAR, NEAR = 682, 512                                                 # their lengths; 682 units are 2046 texels at density 3, the most a tablet loads


def _strip(name, w, par, scroll):
    f = f'sp_{name}.webp'
    return dict(name=name, file='../ul_train/' + f, files=[f], width=w, parallax=par, y=TOP, to=LOW, repeat=True, scroll=scroll)


LAYERS = [_strip('tunnel', FAR, .90, 700), _strip('tunnel_near', NEAR, .96, 860)]
STATES = dict(saved=dict(region=(486, 954, 100, 340), requires='quest:train4=done'),
              sea_stop=dict(region=(1210, 1240, 124, 150), requires='gate:line & sx_day'))        # somebody has added a stop to the chart, by hand
LOOK = dict(ul.LOOK, exposure=1.06, sat=1.06, contrast=1.14, lift='#0c0a10', gain='#fff6e8', shadow_tint='#2c3a5c', light_tint='#ffc47c', bloom=.55)
META = dict(rim=dict(color='#ffd8a0', dir=[.15, 1.], strength=.42), cast_shadow=dict(dir=[0., .2], alpha=0.),
            grade=dict(lift='#0c0a0a', gain='#fff4e0', saturation=1.0, contrast=1.04, vignette=.26))
LIGHTMAP = dict(level=.86, floor=.62, tint=(1.03, 1., .95))
HAND, CAPS, SLAB = 'PermanentMarker-Regular.ttf', 'BebasNeue-Regular.ttf', 'AlfaSlabOne-Regular.ttf'


def light(K):
    sb.light(K, .74, .60)


@contextlib.contextmanager
def own(K, seed):
    """a part with its own dice, so that everything after it comes out the same whether it is built or not"""
    s = K.rng.getstate()
    K.rng.seed(seed)
    try:
        yield
    finally:
        K.rng.setstate(s)


@contextlib.contextmanager
def fitted(**parts):
    """the car of the kit with other upholstery, benches or bulbs"""
    old = {k: getattr(sb, k) for k in parts}
    for k, v in parts.items():
        setattr(sb, k, v)
    try:
        yield
    finally:
        for k, v in old.items():
            setattr(sb, k, v)


# ================================================================================================= the tunnel
def _rgb(c):
    return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)


def _blur_x(a, n, wrap=True):
    """the smear of speed: every texel spread over n texels along x"""
    k = np.bartlett(n + 2)[1:-1].astype(np.float32)
    k /= k.sum()
    h = len(k) // 2
    p = np.pad(a, [(0, 0), (h, h)] + [(0, 0)] * (a.ndim - 2), 'wrap' if wrap else 'edge')
    w = p.shape[1]
    f = np.fft.rfft(p, w, axis=1) * np.fft.rfft(k, w).reshape((1, -1) + (1,) * (a.ndim - 2))
    return np.fft.irfft(f, w, axis=1)[:, 2 * h:2 * h + a.shape[1]].astype(np.float32)


@ul.drawn
def tunnel_far(w=682, q=3, y0=-30, y1=222):
    """wall and vault of the running tunnel, as the eye sees them at forty miles an hour. Runs round without a joint"""
    W, H, r = w * q, (y1 - y0) * q, np.random.default_rng(9)
    x, y = (np.arange(W) + .5) / q, y0 + (np.arange(H) + .5) / q
    X_, Y_ = np.meshgrid(x, y)
    dx = lambda c: (X_ - c + w / 2) % w - w / 2
    n = _blur_x(np.asarray(Image.fromarray((r.random((H // 4, W // 4)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255, 150)
    n = (n - n.mean()) / n.std()
    n2 = _blur_x(np.asarray(Image.fromarray((r.random((H // 22, W // 60)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255, 90)
    wall = np.full((H, W, 3), _rgb('#7f918a'), np.float32) * (1 + .055 * n + .5 * (n2 - .5))[..., None]
    for yy in np.arange(y0, y1, 14.2):                                    # joints of the boards the concrete was cast in
        wall *= (1 - .30 * np.exp(-((Y_ - yy) / .7) ** 2))[..., None]
    for c in (90, 262, 418, 610):                                         # water has run down here for fifty years
        wall = wall * (1 - .42 * np.exp(-(dx(c) / 15) ** 2)[..., None]) + _rgb('#a8b8a0') * (.22 * np.exp(-(dx(c + 7) / 5) ** 2))[..., None]
    for k in range(8):                                                    # ribs
        d = dx((k + .5) * w / 8)
        wall *= np.where(np.abs(d) < 6.5, 1.22 - .05 * d, 1.)[..., None]
        wall *= (1 - .55 * np.exp(-((d - 9.5) / 3.2) ** 2))[..., None]
    light = np.zeros((H, W, 3), np.float32)
    up = np.interp(Y_, (-30, 10, 60, 120, 181, 200, 222), (.07, .13, .21, .28, .25, .12, .05))
    light += up[..., None] * _rgb('#7fb0b4')
    for c, yy, s, col, k in ((170, 82, 70, '#ff7e22', 1.75), (511, 82, 70, '#ff7e22', 1.75), (340, 158, 30, '#ffa040', .72), (20, 158, 24, '#7ae0c8', .45)):
        light += (k * np.exp(-(dx(c) / s) ** 2 - ((Y_ - yy) / (s * .74)) ** 2))[..., None] * _rgb(col)
    im = wall * light
    lum = light.mean(-1)
    # steam main and cables, high on the vault
    for yy, rr, c in ((46, 7.5, '#a08a74'), (62, 3.2, '#6a8a80')):
        t = (Y_ - yy) / rr
        m = np.abs(t) < 1
        sh = np.clip(.95 - .55 * (t + .45) ** 2, .12, 1) + .5 * np.exp(-((t + .5) / .16) ** 2)
        im = np.where(m[..., None], _rgb(c) * (sh * (lum * 1.1 + .05))[..., None], im)
        im *= (1 - .5 * np.exp(-((Y_ - yy - rr - 2.6) / 2.2) ** 2))[..., None]
        for k in range(8):
            d = dx((k + .1) * w / 8)
            im = np.where(((np.abs(d) < 2.6) & (np.abs(t) < 1.32))[..., None], _rgb('#c0a888') * ((1.0 - .5 * t) * (lum + .05))[..., None], im)
    sag = r.uniform(1.5, 8., (8, 8)).astype(np.float32)
    for i, yy in enumerate((2, 8, 13, 20, 74, 79, 168, 173)):
        s = yy + sag[i][((X_ / w * 8 + .5) % 8).astype(int)] * np.sin(((X_ / w * 8 + .5) % 1) * np.pi) ** 2 * (1 if yy < 100 else .35)
        im *= (1 - .78 * np.exp(-((Y_ - s) / 1.15) ** 4))[..., None]
        im += (.35 * lum * np.exp(-((Y_ - s + 1.3) / .5) ** 2))[..., None] * _rgb('#c8d0c0')
    # the other track: ballast and one bright rail
    im = np.where((Y_ > 200)[..., None], _rgb('#3a3c38') * ((.6 + .12 * n) * (.12 + lum * .5))[..., None], im)
    im += (.55 * np.exp(-((Y_ - 206) / .8) ** 2) * (.15 + lum))[..., None] * _rgb('#d8e0d8')
    # refuges: a dark niche with a whitewashed edge
    for c, glow in ((255, 0), (596, 1)):
        d = np.abs(dx(c))
        zz = np.where(Y_ > 152, d / 15, np.hypot(d / 15, (Y_ - 152) / 13))
        zz = np.where(Y_ > 200, 9, zz)
        im = np.where((zz < 1.18)[..., None], _rgb('#c8ccb8') * (lum * .8 + .05)[..., None], im)
        im = np.where((zz < 1)[..., None], _rgb('#141c1e') + (_rgb('#ffb050') * .7 * np.exp(-((Y_ - 172) / 14) ** 2)[..., None] if glow else 0), im)
    im = _blur_x(np.clip(im, 0, 1.6), 33)
    # the lamps themselves become streaks
    hot = np.zeros((H, W), np.float32)
    halo = np.zeros((H, W), np.float32)
    for c, yy, k in ((170, 84, 1.), (511, 84, 1.), (340, 158, .7)):
        hot += k * (np.hypot(dx(c) / 3.4, (Y_ - yy) / 1.9) < 1)
        halo += k * np.exp(-np.hypot(dx(c) / 26, (Y_ - yy) / 11) * 1.6)
    hot = _blur_x(hot, 58)
    im = im + (halo * .36)[..., None] * _rgb('#ffa040') + np.clip(hot * 2.4, 0, 1.2)[..., None] * _rgb('#ffe0a0')
    im = 1 - np.exp(-1.25 * np.clip(im, 0, 4))
    return Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).convert('RGBA')


@ul.drawn
def tunnel_close(w=512, q=3, y0=-30, y1=222):
    """the iron columns between the two tracks, close to the glass: dark, with a line of lamp light on one edge"""
    W, H = w * q, (y1 - y0) * q
    X_, Y_ = np.meshgrid((np.arange(W) + .5) / q, y0 + (np.arange(H) + .5) / q)
    dx = lambda c: (X_ - c + w / 2) % w - w / 2
    c, a = np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32)
    for u in (128, 384):
        d = dx(u)
        half = 5.5 + 26 * np.clip((10 - Y_) / 30, 0, 1) ** 2
        m = np.abs(d) < half
        c = np.where(m[..., None], _rgb('#1c2a2a') + _rgb('#d89050') * (.62 * np.exp(-((d + half - 1.4) / 1.5) ** 2))[..., None], c)
        a = np.maximum(a, m * .92)
        riv = (np.abs(np.abs(d) - 3) < .8) & ((Y_ % 7) < 1.6)
        c = np.where((riv & m)[..., None], _rgb('#5c6e68'), c)
    g = Y_ < -10                                                           # the girder they carry
    gc = _rgb('#18221f') * (1.25 - .3 * ((Y_ + 30) / 26))[..., None] + _rgb('#c08850') * (.45 * np.exp(-((Y_ + 11.4) / 1.0) ** 2))[..., None]
    gc = np.where((((X_ % 8) < 1.8) & (np.abs(Y_ + 17) < .9))[..., None], _rgb('#6c7c74'), gc)
    c, a = np.where(g[..., None], gc, c), np.where(g, 1., a)
    p = _blur_x(np.dstack([c * a[..., None], a]), 40)
    al = p[..., 3]
    return Image.fromarray((np.clip(np.dstack([p[..., :3] / np.maximum(al, 1e-3)[..., None], al]), 0, 1) * 255).astype(np.uint8))


@ul.drawn
def round_and_round(path, w, over=4, q=3):
    """the strip with a few units of its other end on both sides, so that its picture has no edge"""
    a = np.asarray(Image.open(path).convert('RGBA'))
    return Image.fromarray(np.concatenate([a[:, -over * q:], a, a[:, :over * q]], 1))


def _smear(im, n):
    a = np.asarray(im.convert('RGBA'), np.float32) / 255
    p = _blur_x(np.dstack([a[..., :3] * a[..., 3:], a[..., 3]]), n, False)
    return Image.fromarray((np.clip(np.dstack([p[..., :3] / np.maximum(p[..., 3:], 1e-3), p[..., 3]]), 0, 1) * 255).astype(np.uint8))


@ul.drawn
def ghost_station(w=640, q=3, y0=-30, y1=222):
    """MILL CUT, closed since before the war of the timetables: it is still lit, and somebody is still waiting"""
    p = ul.Pen(w * q, (y1 - y0) * q, k=1)
    T = lambda x, y: (x * q, (y - y0) * q)
    R_ = lambda x0, a, x1, b, c, **k: p.rect(x0 * q, (a - y0) * q, x1 * q, (b - y0) * q, c, **k)
    E_ = lambda x, y, rx, ry, c: p.ell(x * q, (y - y0) * q, rx * q, ry * q, c)
    W_ = lambda t, f, s, x, y, c, wd=None: p.text(t, f, s * q, x * q, (y - y0) * q, c, wd * q if wd else None)
    R_(18, y0, w - 18, y1, '#5d7a6c')
    r = random.Random(4)
    for j in range(int((y1 - y0) / 6) + 1):                               # tiles
        for i in range(-1, int(w / 13) + 1):
            a = 13 * i + (6.5 if j % 2 else 0)
            if 18 < a < w - 30 and r.random() > .03:
                R_(a + .4, y0 + j * 6 + .4, a + 12.6, y0 + j * 6 + 5.6, core.shade('#a9bfa6', r.uniform(-.16, .06)))
    for y, c in ((27, '#2f5f50'), (32, '#c89a3c'), (104, '#2f5f50'), (146, '#2f5f50'), (184, '#2f5f50')):
        R_(18, y, w - 18, y + 4, c)
    for u in (18, 212, 414, w - 32):                                      # piers
        R_(u, y0, u + 14, y1, '#4c6a5e'), R_(u, y0, u + 3, y1, '#86a490')
    R_(228, 44, 398, 92, '#c89a3c'), R_(232, 48, 394, 88, '#e6e2c4'), R_(236, 52, 390, 84, '#1c3a56')
    W_('MILL CUT', 'Federo', 30, 313, 68, '#f2ecd0', 146)
    R_(56, 40, 186, 92, '#22282c'), R_(59, 43, 183, 89, '#14181c')
    W_('NEXT TRAIN', 'BebasNeue', 15, 121, 56, '#8a9a8c'), W_('SOON', 'BebasNeue', 25, 121, 75, '#ffb040')
    R_(446, 40, 590, 92, '#d8c48c'), W_('PATIENCE', 'AlfaSlabOne', 20, 518, 58, '#8a2a24', 128), W_('IS ALSO A LINE', 'BebasNeue', 15, 518, 78, '#2a3a44', 128)
    for u in (120, 316, 520):                                             # small name plates at the height of the car windows
        R_(u - 30, 152, u + 30, 168, '#28406a'), W_('MILL CUT', 'BebasNeue', 12, u, 160, '#f0ead8')
    for u in (90, 300, 500):                                              # globes
        for k, c in ((26, '#c4e0b02c'), (15, '#e0f0c050'), (7, '#fbf6dcff')):
            g = Image.new('RGBA', p.im.size, (0, 0, 0, 0))
            ImageDraw.Draw(g).ellipse([(u - k) * q, (12 - k - y0) * q, (u + k) * q, (12 + k - y0) * q], fill=c)
            p.im.alpha_composite(g.filter(ImageFilter.GaussianBlur(k * .35 if k > 7 else 1)))
    # the man who waits: hat, coat, a suitcase, flowers that have been fresh once; and a pigeon that waits with him
    u = 402
    R_(u - 9, 163, u + 9, y1, '#5a4632'), E_(u, 164, 9, 6, '#5a4632'), E_(u, 152, 5.4, 6.4, '#d8a884'), R_(u - 9, 147, u + 9, 149, '#2c2a34'), R_(u - 5.6, 141, u + 5.6, 148, '#2c2a34')
    R_(u - 2, 160, u + 2, 176, '#e8e0cc'), R_(u - 1, 161, u + 1, 174, '#a83a34')
    R_(u + 6, 164, u + 14, 167, '#5a4632'), E_(u + 15, 160, 2.6, 2.6, '#e8505a'), E_(u + 18, 163, 2.6, 2.6, '#f0c040'), E_(u + 13, 156, 2.6, 2.6, '#f4ecd8')
    R_(u + 20, 180, u + 46, y1, '#8a5a34')
    E_(u + 33, 175, 6, 4, '#8a90a0'), E_(u + 38, 170, 2.6, 2.6, '#5a6a80')
    im = np.asarray(p.done().convert('RGBA'), np.float32) / 255
    x, y = np.meshgrid((np.arange(im.shape[1]) + .5) / q, y0 + (np.arange(im.shape[0]) + .5) / q)
    k = .30 + sum(.62 * np.exp(-((x - u) / 74) ** 2 - ((y - 20) / 90) ** 2) for u in (90, 300, 500)) + .22 * np.exp(-((y - 160) / 22) ** 2)
    im = np.dstack([im[..., :3] * (k[..., None] * np.array([.98, 1.0, .86], np.float32)), im[..., 3] * np.clip(np.minimum(x, w - x) / 14, 0, 1)])
    return _smear(Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)), 7)


@ul.drawn
def ghost_family(w=190, q=3, y0=-30, y1=222):
    """a family of the Moles in a niche, with every lamp they own"""
    p = ul.Pen(w * q, (y1 - y0) * q, k=1)
    Y = lambda y: (y - y0) * q
    p.ell(w * q / 2, Y(166), 74 * q, 34 * q, '#c8ccb8'), p.ell(w * q / 2, Y(168), 69 * q, 31 * q, '#6a3c20'), p.ell(w * q / 2, Y(172), 50 * q, 24 * q, '#b8702c')
    for x, s, f in ((56, 34, 1), (84, 42, 1), (110, 30, -1), (134, 38, -1)):
        ul._mole(p, x * q, Y(196), s * q, f, beam=False, lantern=True)
    b = [(12, 56), (60, 62), (95, 63), (130, 62), (178, 56), (178, 82), (130, 88), (95, 89), (60, 88), (12, 82)]
    p.poly([(x * q, Y(y)) for x, y in b], '#e8dfc4')
    p.text('GO OTIS GO!', HAND, 22 * q, 95 * q, Y(75), '#b83428', 150 * q)
    for x in (13, 177):
        p.line([(x * q, Y(54)), (x * q, Y(140))], '#6a4a30', 2 * q)
    a = np.asarray(p.done().convert('RGBA'), np.float32) / 255
    x, y = np.meshgrid((np.arange(a.shape[1]) + .5) / q, y0 + (np.arange(a.shape[0]) + .5) / q)
    k = .62 + .45 * np.exp(-((x - 95) / 60) ** 2 - ((y - 165) / 30) ** 2)
    a[..., :3] *= k[..., None]
    return _smear(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)), 7)


@ul.drawn
def wipe(w=300, y0=106, y1=344, q=2):
    """what a tunnel lamp does inside a moving car: three windows of light on the floor, a breath of it on the wall"""
    im = Image.new('L', (w * q, (y1 - y0) * q), 0)
    d = ImageDraw.Draw(im)
    Y = lambda y: (y - y0) * q
    for i, (a, k) in enumerate(((60, 26), (117, 40), (174, 26))):
        d.polygon([(a * q, Y(232)), ((a + 40) * q, Y(232)), ((a + 58) * q, Y(306)), ((a + 8) * q, Y(306))], fill=k)
        d.rectangle([a * q, Y(114), (a + 42) * q, Y(213)], fill=k // 2)
    im = im.filter(ImageFilter.GaussianBlur(4.5 * q))
    r = Image.new('RGBA', im.size, '#ffdca0')
    r.putalpha(im)
    return r


def screen(K, path, x0, x1, y0, y1, name):
    """a painted picture that brings its own light, upright, in screen units"""
    c = geo.card(path, X((x0 + x1) / 2), Z((y0 + y1) / 2, 1.), (x1 - x0) / S, (y1 - y0) / 26.63, 1., name=name + ' noink flat')
    c.data.materials[0] = ss.shown(K, path)
    return c


def endless(c, x0, x1, y0, y1):
    """The tool cuts a part out along its corners plus 2 units, which would leave a gap in a strip that repeats. So the corners say a little less than the
    picture shows (a shape key pulls it out to its full size): x0..x1 is what the file will hold."""
    vs = [v.co.copy() for v in c.data.vertices]
    cx, cz = sum(v.x for v in vs) / 4, sum(v.z for v in vs) / 4
    hx, hz = (x1 - x0 - 4.2) / 2 / S, (y1 - y0 - 4.2) / 2 / 26.63
    mx, mz = X((x0 + x1) / 2), Z((y0 + y1) / 2, 1.)
    for v in c.data.vertices:
        v.co.x, v.co.z = mx + math.copysign(hx, v.co.x - cx), mz + math.copysign(hz, v.co.z - cz)
    c.shape_key_add(name='Basis')
    k = c.shape_key_add(name='full')
    for a, b in zip(k.data, vs):
        a.co = b
    k.value = 1.


def tunnel(K):
    os.makedirs(out.DRAFTS, exist_ok=True)
    for name, f, w in (('tunnel', tunnel_far(), FAR), ('tunnel_near', tunnel_close(), NEAR)):
        Image.open(f).save(os.path.join(out.DRAFTS, f'sp_{name}.png'))                 # previews show the strips as layers at once
        c = screen(K, round_and_round(f, w), 5996, 6000 + w + 4, TOP, LOW, name)
        endless(c, 6000, 6000 + w, TOP, LOW)
        K.sprite(name, 'drift', 6000, 0, [c], to=[0, 0], requires=NEVER)
    # what passes only now and then; it starts to the right of the train and leaves it on the left
    for name, f, w, u, wait in (('mill_cut', ghost_station(), 640, K.W + 1060, [15, 29]), ('family', ghost_family(), 190, K.W + 1500, [24, 45])):
        c = screen(K, f, u - w / 2, u + w / 2, TOP, LOW, name)
        K.sprite(name, 'drift', u, 80, [c], to=[-(u + w / 2 + 120), 0], mode='pass', speed=700, wait=wait, parallax=.93)
    # the light of the tunnel lamps goes through the car
    for i, wait in enumerate(([.4, 1.3], [1.1, 3.4])):
        c = screen(K, wipe(), 1500 + 320 * i, 1800 + 320 * i, 106, 344, f'wipe{i}')
        K.sprite(f'wipe{i}', 'drift', 1650 + 320 * i, 225, [c], to=[-(1830 + 320 * i), 0], mode='pass', speed=700, wait=wait)


# ================================================================================================= pictures of the cars
@ul.drawn
def ad(big, small='', bg='#e8dcc0', c='#8a2430', c2='#28303c', font='AlfaSlabOne', size=50, age=.45):
    p = ul.Pen(300, 120, bg)
    p.text(big, font, size, 150, 44 if small else 60, c, 270)
    if small:
        p.text(small, 'BebasNeue', 32, 150, 91, c2, 272)
    p.rect(3, 3, 297, 117, None, 3, c2, 2)
    return ul._aged(p.done(), ul._seed(big), age)


@ul.drawn
def opening_day():
    """the photograph over the bench: the first train of the line, and everybody in a hat"""
    r = random.Random(31)
    p = ul.Pen(300, 120, '#3a2418')
    p.rect(9, 9, 291, 111, '#cdb68a')
    p.text('OPENING DAY', 'BebasNeue', 36, 78, 42, '#3a2418', 118), p.text('1931', 'AlfaSlabOne', 36, 78, 80, '#7a2a20', 118)
    p.rect(146, 14, 286, 106, '#a89068')
    p.rect(182, 20, 250, 104, '#3e2c20', 14), p.rect(190, 34, 210, 58, '#efe2ba', 3), p.rect(222, 34, 242, 58, '#efe2ba', 3), p.ell(216, 72, 11, None, '#f8ecc4'), p.text('9', 'AlfaSlabOne', 17, 216, 72, '#3e2c20')
    for i in range(9):
        x, y = 152 + i * 16 + r.uniform(-2, 2), 88 + r.uniform(-7, 3)
        p.rect(x - 7, y + 5, x + 7, 106, '#241a14', 3), p.ell(x, y, 5, 5.6, '#e0c496'), p.rect(x - 8, y - 5, x + 8, y - 2.4, '#241a14'), p.rect(x - 5, y - 11, x + 5, y - 4, '#241a14')
    p.rect(3, 3, 297, 117, None, 0, '#c8a050', 3)
    return p.done()


@ul.drawn
def route():
    p = ul.Pen(300, 120, '#e8e0c4')
    p.text('LINE 4', 'AlfaSlabOne', 24, 150, 24, '#8a2430')
    p.line([(28, 62), (272, 62)], '#8a2430', 7)
    for i, t in enumerate(('KESSLER', 'MILL CUT', 'FOUNDRY', 'SHORE')):
        x = 28 + i * 81.3
        p.ell(x, 62, 9, None, '#f4ecd0', '#28303c', 4), p.text(t, 'BebasNeue', 21, max(38, min(262, x)), 90, '#28303c')
    p.rect(3, 3, 297, 117, None, 3, '#28303c', 2)
    return ul._aged(p.done(), 4, .4)


@ul.drawn
def farewell(w=620, h=70):
    """paper banner, painted in a hurry by people who were sorry"""
    p = ul.Pen(w, h, '#e9dfc2')
    p.text('SO LONG, LINE 4', 'AlfaSlabOne', 46, w / 2, h / 2, '#9a2c34', w - 60)
    for x in (18, w - 18):
        p.ell(x, h / 2, 6, None, '#28406a')
    return ul._aged(p.done(), 71, .5)


@ul.drawn
def chalk(lines, w, h, color='#e8e4dc', size=60, dash=False):
    p = ul.Pen(w, h)
    for i, t in enumerate(lines):
        p.text(t, HAND, size, w / 2, h * (i + .5) / len(lines), color, w * .94)
    im = p.done()
    im.putalpha(art2d._rough(im.getchannel('A'), ul._seed(lines), 3, 26, 100))
    return im


@ul.drawn
def cutline(w=60, h=300):
    p = ul.Pen(w, h)
    for k in range(9):
        p.line([(w / 2 + (k % 3 - 1), 40 + k * 30), (w / 2 - (k % 2), 58 + k * 30)], '#e8e4dc', 8)
    p.ell(w / 2 - 11, 12, 8, None, None, '#e8e4dc', 4), p.ell(w / 2 + 11, 12, 8, None, None, '#e8e4dc', 4)
    p.line([(w / 2 - 8, 18), (w / 2 + 9, 44)], '#e8e4dc', 5), p.line([(w / 2 + 8, 18), (w / 2 - 9, 44)], '#e8e4dc', 5)
    return p.done()


@ul.drawn
def seatcard(t, red=False):
    p = ul.Pen(260, 84, '#f0e6cc')
    p.rect(4, 4, 256, 80, None, 6, '#8a2430' if red else '#b08a48', 4)
    p.text(t, 'BebasNeue', 66, 130, 43, '#8a2430' if red else '#2a2838', 236)
    return ul._aged(p.done(), ul._seed(t), .25)


def tag(K, name, u, y, words, d=-.10, w=.50, amp=5.):
    """price tag of the scrap crew on a string; it swings"""
    x, z = X(u), Z(y, d)
    with grab() as o:
        g = G('tag ' + name)
        g.tube([(x, d, z), (x, d, z - .13)], .006, flat('#3a3034'), 4)
        g.build()
        _note(words, x, z - .13 - w * .26, w, w * .52, d - .004, 0, bg='#e6cc7c', font=CAPS, size=96, color='#2a2430')
    K.sprite(name, 'sway', u, y, o, amp=amp, speed=1.25)


def stubs(K, u0, u1, n, colors, seed, y0=222, y1=340, k=1.):
    """tickets, confetti: small flat things on the floor, no louder than the floor itself"""
    r = random.Random(seed)
    g = G('litter noink flat')
    for i in range(n):
        x, d, a, s = X(r.uniform(u0, u1)), D(r.triangular(y0, y1, y0)), r.uniform(0, 3.1), r.uniform(.6, 1.3) * k
        h, e = .045 * s, .085 * s
        c, q = math.cos(a), math.sin(a)
        g.poly([(x + px * c - py * q, d + (px * q + py * c) * 1.6, .005 + .0005 * i) for px, py in ((-h, -e), (h, -e), (h, e), (-h, e))], flat(r.choice(colors), .9))
    g.build()


# ================================================================================================= car 1: the last night
SEATS = {}                                                              # the upholstery of the three cars, made in build()


def car_one(K):
    with fitted(rattan=lambda: SEATS['one']):
        sb.car(K, 'one', 0, left='end', dest='LAST TRAIN', power=66, live=(1, 4, 6), cracked=0, marks={6: 'patch'}, fans=(True, None), things=((3, 'bear'),),
               cards=(None, ad('REAR DOOR BANGS', 'IT IS NOT YOU', '#e6dcbc', '#9a2c34', '#28406a', 'BebasNeue', 62), 'sea', ad('LOST: ONE SHOE', 'FOUND: ONE SHOE. NOT THE SAME.', '#2c5c4c', '#f4ecd0', '#f0c040', 'BebasNeue', 54),
                      'sleep', 'fizz', 'bread'))
    g = G('one things')
    sb.leftbehind(g, 240, 'paper', words='LAST TRAIN TONIGHT')
    sb.leftbehind(g, 330, 'umbrella')
    n0 = len(g.v)                                                            # the cap of the last conductor, his punch, and what he had not sold
    x, d, z = X(190), -.33, .508
    sb.leftbehind(g, 190, 'cap')
    g.v[n0:] = [(x + (a - x) * 1.32, d + (b - d) * 1.32, z + (c - z) * 1.32) for a, b, c in g.v[n0:]]
    g.tube([(x + .26, d - .06, z + .02), (x + .40, d - .10, z + .05), (x + .44, d - .10, z + .13)], .018, steel(), 6)
    g.tube([(x + .28, d - .02, z + .10), (x + .41, d - .08, z + .06)], .016, steel(), 6)
    for k in range(4):
        g.quadz(x - .42 + k * .062, x - .365 + k * .062, d - .16, d + .06, z + .004, flat('#d8a8a0' if k % 2 else '#e6d8b8', .9))
    geo.light('SPOT', (x + .1, -1.5, 2.3), 26, '#ffd8a0', .08, spot=30)
    geo.aim(core.bpy.context.scene.objects[-1], (x, d, z + .1))
    # the open end: rail of the last platform, the door that bangs, folded back
    br = brass()
    for z in (.45, .80, 1.10):
        g.tube([(X(-3), -.22, z), (X(12), -.50, z)], .022 if z > 1 else .014, br, 8)
    for u, d in ((1.5, -.31), (6.5, -.40)):
        g.tube([(X(u), d, 0), (X(u), d, 1.10)], .014, br, 6)
    g.box(X(-3), X(13), -.60, .02, -.02, .03, metal('#857f78', .5, .3, .5))
    g.box(X(-3), X(12), -.24, -.20, .03, .74, paint('#4a2228', .5, .5, .6))
    extinguisher(g, 444)
    g.build()
    with grab() as o:                                                       # tail lamp
        g = G('tail lamp')
        x, d, z = X(5.5), -.46, 2.36
        g.tube([(x, d, z), (x, d, z - .16)], .010, iron(), 5)
        g.lathe([(.02, -.14), (.09, -.18), (.095, -.22), (.06, -.23)], x, d, z, paint('#2c3236', .35, .4, .6), 16)
        g.lathe([(.055, -.23), (.075, -.32), (.055, -.42)], x, d, z, emit('#ff3c28', 5, 2.4), 16)
        g.lathe([(.08, -.42), (.085, -.47), (0, -.48)], x, d, z, paint('#2c3236', .35, .4, .6), 16)
        g.build()
    K.sprite('tail', 'sway', 5.5, SY(2.36, -.46), o, amp=7, speed=1.25)
    K.glow(6, SY(2.05, -.46), 26, '#ff5038', .20)
    geo.light('POINT', (X(9), -.85, 1.9), 9, '#ff4a30', .10).visible_glossy = False
    # the banner has let go on one side
    u0, u1, z0, z1 = 192, 303, Z(151.5, -.13), Z(157.5, -.13)
    geo.card(farewell(), X((u0 + u1) / 2), (z0 + z1) / 2, (u1 - u0) / S, .42, y=-.14, rot=-.052, name='banner sharp')
    g = G('banner strings')
    a = X((u0 + u1) / 2)
    hw = (u1 - u0) / S / 2
    zc = (z0 + z1) / 2
    g.tube([(a - hw + .06, -.15, zc + .10), (X(187), -.10, Z(145))], .008, flat('#8a2a34'), 4)
    g.tube([(a + hw - .06, -.15, zc - .10), (X(309), -.10, Z(146))], .008, flat('#8a2a34'), 4)
    r = random.Random(12)
    for i, u in enumerate((104, 156, 184, 312, 372)):                      # streamers over the strap rail
        c, x, n = ('#c8483c', '#4a8a90', '#e0b048', '#4a8a90', '#c8483c')[i], X(u), 15
        l = r.uniform(.40, .72)
        g.tube([(x + .055 * math.sin(k * 1.1), -.60 + .02 * math.cos(k * 1.1), 2.80 - l * k / n) for k in range(n + 1)], .012, flat(c, .9), 4)
    g.build()
    stubs(K, 100, 440, 46, ('#a8685c', '#8a7a58', '#6a7a78', '#a89c84', '#8a8078'), 7, 219, 300, .8)


# ================================================================================================= car 2: the scrap crew, or what became of them
def bare(marks):
    """bench as far as the middle pole; the rest of it has been unscrewed"""
    full = sb.__dict__['_whole_bench']

    def build(g, u0, u1, m=(), arms=True, heat=True):
        full(g, u0, 718, marks, arms, heat)
        a, b, w = X(724), X(u1), paint('#6c2624', .5, .2, .4)
        g.box(a, b, -.006, 0, .12, 1.10, w)                                   # where the seat was the paint is still new
        for k in range(6):
            x = a + (b - a) * (k + .5) / 6
            g.box(x - .03, x + .03, -.05, 0, .10, .42, iron())
            for z in (.62, .98):
                _riv(g, x, -.008, z, .022, steel())
        g.tube([(a, -.16, .16), (b, -.16, .16)], .045, metal('#7a6a5c', .5, .6, .7), 10)      # heating pipe
        g.tube([(a, -.16, .28), (b, -.16, .28)], .030, metal('#8a5a3c', .45, .5, .7), 10)
    return build


def patchwork_bench(g, u0, u1, m=(), arms=True, heat=True):
    with fitted(rattan=lambda: SEATS['two']):
        sb._whole_bench(g, u0, 718, {2: 'patch'}, arms, heat)
    with fitted(rattan=lambda: ul.patchwork(('#8a3a36', '#a8803c', '#3a5c68', '#9a8c6c', '#5a6a44'), .40, .5)):
        sb._whole_bench(g, 722, u1, (), arms, heat)


@ul.drawn
def dusty(w=360, h=200):
    """seventeen years of dust on a pane, and what somebody's finger has written in it"""
    r = np.random.default_rng(5)
    f = ul._field(w, h, 40, 5) * .6 + ul._field(w, h, 7, 6) * .4
    p = ul.Pen(w, h)
    p.text('OTIS', HAND, 92, w / 2, 56, '#ffffff', w * .8, rot=3), p.text('+ THE 9', HAND, 84, w / 2 + 4, 146, '#ffffff', w * .9, rot=-2)
    t = np.asarray(p.done().getchannel('A'), np.float32) / 255
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    e = np.clip(np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / 16, 0, 1)
    a = (.50 + .22 * f) * e * (1 - .97 * t)
    edge = np.asarray(Image.fromarray((t * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)), np.float32) / 255
    a = np.clip(a + .16 * edge * (1 - t), 0, 1)
    return Image.fromarray((np.dstack([np.full((h, w, 3), _rgb('#b0a68a')), a]) * 255).astype(np.uint8))


@ul.drawn
def order(old=False):
    p = ul.Pen(280, 212, '#ece6d6')
    c = '#8a90a0' if old else '#22304c'
    p.rect(8, 8, 272, 204, None, 0, c, 4), p.rect(14, 14, 266, 46, c), p.text('GREYLINE', 'BebasNeue', 34, 140, 30, '#ece6d6')
    p.text('LOT 9', SLAB, 76, 140, 96, c, 240), p.text('CUT FRIDAY', 'BebasNeue', 58, 140, 164, '#b0988c' if old else '#b03024', 240)
    return ul._aged(p.done(), 9, .15)


def doors2(saved):
    """the second door of this car does not shut any more, not at any speed"""
    whole = sb.doorset

    def build(g, u, **k):
        if u < 800 or saved:
            return whole(g, u, **k)
        whole(g, u, open_=.70, words=('', ''))
        x, h = X(u), 22. / S
        rope = flat('#c8a878', .9)
        up, lo = paint('#d6cba8', .35, .25, .5, under='#8a6a50'), paint('#6a2a2a', .35, .3, .55)
        for a, b in ((x - h - .60, x - h - .072), (x + h + .072, x + h + .60)):      # covers of the pockets the leaves run into
            g.box(a, b, -.013, .001, .02, 1.14, lo), g.box(a, b, -.013, .001, 1.185, 2.42, up), g.box(a, b, -.018, .001, 1.14, 1.185, ul.gold())
            for z in (.10, 1.06, 1.27, 2.34):
                for q in (a + .05, b - .05):
                    _riv(g, q, -.013, z, .014, brass())
        for z, sag in ((1.02, .10), (.66, .14)):
            g.wire((x - h, -.07, z), (x + h, -.07, z), sag, .020, rope)
        with grab() as o:
            geo.card(ul.ul_note(('MIND', 'THE NIGHT'), w=240, h=120, seed=2), x, .78, .86, .43, y=-.095, rot=.04, name='card sharp')
        core.cur().sprite('night', 'sway', u, SY(.99, -.095), o, amp=6, speed=1.9)
    return build


def extinguisher(g, u, z=.55, c='#b02c28'):
    x = X(u)
    g.lathe([(.10, 0), (.105, .02), (.105, .46), (.05, .54), (.03, .56), (.03, .62), (0, .63)], x, -.13, z, paint(c, .3, .3, .4), 18)
    g.tube([(x, -.13, z + .60), (x + .11, -.18, z + .52), (x + .13, -.20, z + .28)], .014, flat('#2a2426'), 6)
    g.box(x - .13, x + .13, -.03, 0, z + .16, z + .22, iron())


def car_two(K):
    saved = K.state == 'saved'
    name = 'mended' if saved else 'two'
    bulbs = sb.bulbrow
    row = (lambda K, n, a, b, **k: bulbs(K, n, a, b, dead=0., power=62)) if saved else (lambda K, n, a, b, **k: bulbs(K, n, a, b, dead=.55, power=24, buzz=False))
    with fitted(rattan=lambda: SEATS['two'], bulbrow=row, bench=patchwork_bench if saved else bare({2: 'torn', 4: 'patch'}), doorset=doors2(saved), MAROON='#6a2a2a', CREAM='#d6cba8'):
        sb.car(K, name, 480, dest='FOR HIRE' if saved else 'NOT IN SERVICE', live=(0, 3, 7), fans=(None, saved),
               cards=(None, 'luma', ad('GREYLINE TRIED' if saved else 'GREYLINE BUYS', 'HOMES. TRAINS. MEMORIES.', '#c8d2d4', '#1c3448', '#1c3448', 'BebasNeue', 60, .15), 'spit', ad('YOUR STOP?', 'OTIS KNOWS', '#e0a848', '#3a2430', '#7a2430', size=44), 'rent',
                      ad('NO SMOKING', 'NO SPITTING. NO HURRY.', '#28406a', '#f0ead8', '#f0c040', 'BebasNeue', 62)))
    g = G('two things')
    geo.card(dusty(), X(776.8), 1.66, 1.50, .82, y=.004, rough=.9, glow=.5, name='dust noink flat')
    if saved:
        geo.card(order(True), X(634.8), 1.72, .92, .70, y=-.050, rot=-.04, name='card sharp')
        geo.card(chalk(('NOT', 'FOR SALE'), 300, 200, '#c02818', 92), X(634.8), 1.72, .98, .64, y=-.056, rot=.10, name='card sharp')
        sb.leftbehind(g, 700, 'flowers')
        sb.leftbehind(g, 796, 'lunch')
    else:
        geo.card(order(), X(634.8), 1.72, .92, .70, y=-.050, rot=-.04, name='card sharp')
        # cushions, stacked and priced
        n, wd = 0, wood('#5a3224', .4, .6, .5)
        for k, (dx, a) in enumerate(((0, .02), (.05, -.05), (-.03, .04))):
            z = .02 + k * .16
            g.rbox(X(746) + dx, -.42, z, 1.02, .50, .13, a, SEATS['two'])
            g.rbox(X(746) + dx, -.42, z + .13, 1.04, .52, .022, a, wd)
        sb.scraptools(g, 812, 217)
        # the foreman's lunch, on the wrong side of the law
        x, d, z = X(748), -.44, .505
        g.box(x - .17, x + .13, d - .10, d + .09, z, z + .19, paint('#4a5c64', .35, .5, .5))
        g.tube([(x - .08, d, z + .19), (x - .07, d, z + .24), (x + .03, d, z + .24), (x + .04, d, z + .19)], .010, steel(), 6)
        g.lathe([(.05, 0), (.055, .02), (.055, .22), (.036, .25), (.042, .26), (.042, .32), (0, .33)], x + .27, d, z, paint('#a86a2c', .3, .4, .5), 14)
        _note(('LUTZ.',), x - .02, z + .095, .27, .13, d - .106, 0, bg='#e8e0c8', font=HAND, size=110)
        geo.card(cutline(), X(787), .60, .22, 1.02, y=-.022, name='card sharp')
        geo.card(chalk(('CUT HERE',), 340, 90, size=74), X(766), .93, .98, .25, y=-.022, rot=.03, name='card sharp')
        geo.card(chalk(('OUCH.',), 260, 100, '#f0c860', 84), X(845), .92, .74, .28, y=-.022, rot=-.08, name='card sharp')
        tag(K, 'tag_pole', 720, 172, ('SCRAP', '4c A POUND'), -.58, .66)
        tag(K, 'tag_door', 549, 168, ('DOOR', '2.00'), -.09, .60)
        # clamp lamp of the crew, cold, on the strap rail
        lx, ld, lz = X(826), -.80, 2.66
        g.tube([(lx, -.66, 2.80), (lx, ld, 2.72)], .018, iron(), 6)
        with grab() as o:
            q = G('clamp lamp')
            q.lathe([(.23, -.16), (.21, -.12), (.08, .03), (.06, .12), (0, .13)], lx, ld, lz, paint('#d0a030', .35, .4, .5), 20)
            q.ball(lx, ld, lz - .11, .17, emit('#e6f4ff', 6, 2.8), 16, rz=.12)
            q.build()
            s = geo.light('AREA', (lx, ld - .30, lz - .3), 300, '#c4deff', .5)
            geo.aim(s, (X(806), -1.0, 0))
            s.visible_glossy = False
        K.flicker('clamp', (690, 950, 104, 336), o, 'buzz', every=[6, 14])
        K.glow(826, SY(lz - .1, ld), 40, '#d4e8ff', .17, link='clamp')
        g.tube([(lx, ld, lz + .10), (X(856), -.5, 2.55), (X(861), -.52, 1.4), (X(859), -.42, .10), (X(838), -.42, .05), (X(824), -.30, .10)], .012, flat('#1c1a1e'), 5)
    g.build()
    stubs(K, 730, 940, 16, ('#8a8480', '#5a5450', '#7a7068'), 8, 222, 330)


# ================================================================================================= car 3: his passengers
def lunch_guest(K, x, d=-.42, z=.508):
    """a mouse that has been invited to Big Sal's lunch, or thinks so"""
    fur, pink, poses = flat('#9a8c84', .9), flat('#d89a90', .8), []
    for i, (hz, hx) in enumerate(((.115, -.075), (.165, -.055), (.090, -.095))):
        with grab() as o:
            g = G(f'mouse {i}')
            g.ball(x, d, z + .075, .078, fur, 14, rz=.075)
            g.ball(x + hx, d - .03, z + hz, .050, fur, 12)
            g.ball(x + hx - .045, d - .045, z + hz - .010, .018, pink, 8)
            for q in (-.012, .040):
                g.ball(x + hx + q, d - .02 + q, z + hz + .050, .026, pink, 10, ry=.012)
            g.ball(x + hx - .018, d - .076, z + hz + .012, .010, flat('#141014', .2), 6)
            g.tube([(x + .06, d, z + .03), (x + .15, d - .05, z + .012), (x + .22, d - .02, z + .03 + .02 * i)], [.012, .009, .005], pink, 5)
            g.ball(x - .10, d - .06, z + .035, .026, flat('#e8c860', .7), 6)
            g.build()
        poses.append(o)

    def fn(i):
        for k, o in enumerate(poses):
            for q in o:
                q.hide_render = k != i % 3

    u = U(x)
    K.anim('mouse', (u - 9, u + 9, SY(z + .30, d), SY(z - .03, d)), 3, 5, fn, mode='pingpong', wait=[1.5, 6], runs=3)


def car_three(K):
    def bench(g, u0, u1, m=(), arms=True, heat=True):
        sb._whole_bench(g, u0, 1246, (), arms, heat)

    with fitted(rattan=lambda: SEATS['three'], bench=bench, MAROON='#82262e', CREAM='#e8d8ae'):
        sb.car(K, 'three', 960, right='cab', dest='SHORE', power=76, live=(2, 5, 8), fans=(None, True),
               cards=(None, 'ride', opening_day(), route(), 'hold', 'type', ad('MIND THE GAP', 'IT MINDS YOU', '#e8b85a', '#3a2430', '#8a2430', size=38)))
    g = G('three things')
    n, a, b = 7, X(1061), X(1246)
    n = max(1, round((b - a) / 1.02))
    seat = lambda i: a + (b - a) * (i + .5) / n
    for i, t in ((0, 'MRS. OSTROW'), (2, 'BIG SAL'), (3, 'THE TWINS'), (5, 'YOU')):
        geo.card(seatcard(t, t == 'YOU'), seat(i), .90, .80, .26, y=-.105, name='card sharp')
    # Mrs. Ostrow's knitting: whatever it is, it is getting long
    x, d, z = seat(0) - .1, -.36, .506
    wool = cloth('#3f7a78', '#c8a050', .05)
    g.ball(x - .16, d, z + .09, .095, wool, 14)
    g.box(x - .02, x + .30, d - .14, d + .10, z, z + .045, wool)
    g.box(x + .04, x + .28, -.62, -.585, .12, z + .03, wool)
    for q in (-1, 1):
        g.tube([(x - .20, d - .06, z + .20 + .03 * q), (x + .16, d - .08, z + .08 - .02 * q)], .008, wood('#c89a5c'), 5)
    # Big Sal takes two seats and a lunch for three
    sb.leftbehind(g, U(seat(2)) - 6, 'lunch')
    lunch_guest(K, seat(2) + .30)
    # the twins: a lollipop each
    for q, c, c2 in ((-.13, '#c83a44', '#f0dcc8'), (.13, '#d89a2c', '#f4ead0')):
        xx = seat(3) + q
        g.tube([(xx, -.30, .515), (xx + q * .3, -.20, .74)], .010, flat('#f0e8d8'), 5)
        for rr, cc, k in ((.078, c, 0), (.052, c2, .006), (.030, c, .012)):
            g.lathe([(rr, .02), (rr, -.012 - k), (0, -.014 - k)], xx + q * .3, -.205, .74, flat(cc, .25), 18, 'y')
    # your seat has the cushion
    g.ball(seat(5), -.27, .66, .21, cloth('#a83a3a'), 18, rz=.17, ry=.09)
    g.ring(seat(5), 0, .66, .10, .125, -.362, -.345, flat('#e0b458', .8), 20)
    # the crew cabinet
    x0, x1, wd, dk = X(1262), X(1330), wood('#7a4426', .45, .5, .4), wood('#4a2818', .5, .6, .5)
    m = (x0 + x1) / 2
    g.box(x0, x1, -.04, 0, .06, 1.10, dk)
    for p, q in ((x0, x0 + .04), (x1 - .04, x1), (m - .02, m + .02)):
        g.box(p, q, -.40, -.04, .06, 1.10, wd)
    for zz in (.06, .40, .72):
        g.box(x0, m, -.39, -.04, zz, zz + .03, wd)
    g.box(x0 - .03, x1 + .03, -.44, 0, 1.10, 1.15, wood('#8a5030', .4, .45, .3))
    g.box(x0, x1, -.40, -.05, 0, .06, dk)
    g.box(m + .03, x1 - .05, -.42, -.40, .09, 1.07, wd)
    g.box(m + .12, x1 - .14, -.428, -.42, .18, .58, dk)
    g.ball(m + .10, -.44, .62, .025, brass(), 8)
    geo.card(ul.ul_plate('CREW', bg='#28406a', fg='#f0ead8', w=200, h=80, chips=.2), (m + x1) / 2 - .01, .84, .72, .28, y=-.432, name='card sharp')
    for k, (kind, c, zz, xx) in enumerate((('tin', '#c8a040', .75, .16), ('tin', '#3a6a5a', .75, .36), ('bottle', '#6a4a2a', .75, .56), ('jar', '#c89a40', .75, .78),
                                           ('books', '#8a4a3a', .43, .28), ('can', '#8a2a2c', .43, .74), ('tin', '#a83a34', .09, .20), ('lamp', '#a83a34', .09, .52), ('mug', '#e8e0cc', .09, .84), ('mug', '#5a8a9a', .09, .98))):
        ul.vessel(g, x0 + xx, -.22, zz, kind, c)
    # on the cabinet: first aid, the clock, flowers for the journey
    g.box(x0 + .10, x0 + .62, -.32, -.10, 1.15, 1.50, paint('#dcdccc', .35, .3, .4))
    for bx in ((x0 + .33, x0 + .39, 1.21, 1.43), (x0 + .25, x0 + .47, 1.29, 1.35)):
        g.box(bx[0], bx[1], -.328 - .002 * (bx[2] > 1.25), -.32, bx[2], bx[3], flat('#2f7a50'))
    ul.vessel(g, x0 + 1.06, -.24, 1.15, 'clock', '#a83a34')
    ul.vessel(g, x1 - .42, -.24, 1.15, 'jar', '#8ab0b8')
    g.leaves(x1 - .42, -.24, 1.40, .10, .20, leaf('#4e8a42', '#7ab050'), 18, .05)
    r = random.Random(3)
    for i in range(7):
        g.ball(x1 - .42 + r.uniform(-.15, .15), -.26 + r.uniform(-.06, .04), 1.52 + r.uniform(-.06, .12), .040, flat(('#e8b83a', '#f0ead8', '#d8506a')[i % 3], .8), 8)
    # emergency brake behind glass, on the pillar before the cab door
    x, z = X(1342), 1.86
    g.box(x - .22, x + .22, -.07, -.035, z - .30, z + .30, paint('#a8282c', .3, .3, .3))
    g.box(x - .16, x + .16, -.075, -.07, z - .16, z + .22, flat('#2a1a1c'))
    g.tube([(x - .08, -.10, z + .12), (x, -.10, z - .06), (x + .08, -.10, z + .12)], .020, brass(), 8)
    _t('BRAKE', x, z - .235, .11, '#f0e8d0', CAPS, -.078, wear=.05)
    geo.card(ul.ul_enamel(('CREW', 'ONLY'), w=130, h=120), X(996), 1.62, .40, .37, y=-.012, name='card sharp')
    g.build()
    stubs(K, 1080, 1380, 8, ('#8a7a68', '#a08c74'), 9, 222, 330)


# ================================================================================================= roof, floor, front
@cached
def inlaid(c, c2, line='#3c2c28', w=.86, d=2.7, wear=.6, rug=None):
    """linoleum laid in squares of two browns that have nearly become one, worn pale where everybody walks. rug = colour of a runner down the middle"""
    s = Sh('inlaid')
    p = s.xyz(s.pos())
    n, f = s.noise(s.vec(s.mul(p[0], .5), s.mul(p[1], 1.3)), 1.1, 5), s.noise(s.pos(), 16., 3)
    a, b = s.ma('DIVIDE', p[0], w), s.ma('DIVIDE', s.add(p[1], 60.), d)
    chk = s.gt(s.fract(s.mul(s.add(s.floor(a), s.floor(b)), .5)), .25)
    col = s.mix(chk, lin(c), lin(c2))
    e = s.mx(s.absv(s.sub(s.fract(a), .5)), s.absv(s.sub(s.fract(b), .5)))
    col = s.mix(s.mul(s.smooth(e, .485, .497), .45), col, lin(line))
    col = s.mix(s.mul(s.smooth(n, .35, .75), .35), col, lin(core.shade(c, -.35)))
    mid = s.absv(s.add(p[1], 7.6))
    if rug:                                                                # frayed, trodden through here and there, no louder than the floor
        q = s.add(mid, s.mul(s.sub(f, .5), .9))
        on = s.mul(s.smooth(q, 3.75, 3.6), s.smooth(s.noise(s.vec(s.mul(p[0], .35), s.mul(p[1], .5)), 1.3, 4), .66, .56))
        edge = s.mul(s.smooth(mid, 2.75, 2.85), s.smooth(mid, 3.2, 3.1))
        col = s.mix(s.mul(on, .72), col, s.mix(s.mul(edge, .75), lin(rug), lin('#94703c')))
    path = s.mul(s.smooth(mid, 5.4, 1.2), s.smooth(n, .30, .62))
    col = s.mix(s.mul(path, wear), col, lin(core.hexmix(c, '#b8a68e', .42)))
    col = s.mix(s.mul(s.smooth(f, .62, .74), .16), col, lin(core.shade(c, -.4)))
    return s.pbr(col, s.mixf(path, .42, .30), spec=.4)


def floors(K):
    with fitted(lino=lambda c: inlaid('#6c4e3e', '#594034')):
        sb.carfloor(K, (), 0, 480)
    with fitted(lino=lambda c: inlaid('#54504a', '#474540', wear=.45)):
        sb.carfloor(K, (), 480, 960)
    with fitted(lino=lambda c: inlaid('#6e4c36', '#5c3e30', rug='#6e3034', wear=.3)):
        sb.carfloor(K, (480, 960), 960, 1440)
    if K.state != 'saved':                                                  # where the linoleum has been torn up one sees the boards
        g, r = G('torn floor flat noink'), random.Random(21)
        x, dp = X(706), .82
        for k in range(6):                                                   # board by board, each torn to another length
            d = D(262) - k * dp
            a, b = x + r.uniform(-.3, .5) + .12 * k, x + 2.9 + r.uniform(-.7, .5) + .1 * k
            g.poly([(a, d - dp + .05, .004), (b - .1, d - dp + .05, .004), (b, d, .004), (a + .08, d, .004)], wood(('#84766a', '#8a7b6c', '#7e7166')[k % 3], .85, .7, .4))
        g.build()
    for u, y, r_, p, c in ((236, 262, 118, 330, '#ffbe78'), (1196, 262, 130, 360, '#ffbe78'), (620, 258, 70, 120, '#ffbe78')):
        ul.pool(K, u, y, r_, p, c).visible_glossy = False
    K.puddle(0, 232, K.W, 110, .06)


def roof(K):
    """what stands up into the tunnel: a stowaway, and the things of the men who came over the roof ("Boys! Off the roof!")"""
    d = sb.COVE[-1][0]
    top = sb.COVE[-1][1] + .50
    with grab() as o:
        lf.bird(K, 'pigeon', 240, SY(top + .25, d + .10), 'stand', 1, d=d + .10, k=1.15, name='stowaway')
    K.sprite('stowaway', 'sway', 240, SY(top + .25, d + .10), o, amp=5, speed=2.1)
    g = G('roof things')
    x, z = X(676), top
    for k, u in enumerate((674, 988)):                                      # grapnels, and the rope they came up on
        x = X(u)
        for a in (-.10, 0, .10):
            g.tube([(x, d - .04, z + .02), (x + a, d - .08, z + .16), (x + a * 1.9, d - .13, z + .06)], .016, steel(), 6)
        g.tube([(x, d, z + .03), (x + .5, d + .1, z + .05), (x + 1.1, d + .2, z + .03), (x + 1.5, d + .3, z + .03)], .020, flat('#a8895c', .9), 6)
    x = X(770)                                                               # their bag
    g.ball(x, d + .3, z + .15, .34, cloth('#4a5a62'), 14, rz=.17, ry=.16)
    g.tube([(x - .16, d + .2, z + .26), (x - .05, d + .12, z + .40), (x + .08, d + .12, z + .40), (x + .17, d + .2, z + .26)], .016, flat('#2a2c30'), 6)
    x = X(1236)                                                              # name board of the train, brass letters, seen from its best side
    g.box(X(1150), X(1250), d - .02, d + .04, z + .04, z + .42, paint('#28406a', .35, .35, .5))
    g.box(X(1150) - .03, X(1250) + .03, d - .01, d + .03, z + .42, z + .46, brass())
    for u in (1156, 1244):
        g.box(X(u) - .03, X(u) + .03, d - .01, d + .03, z, z + .06, iron())
    geo.text('NUMBER 9', X(1200), z + .23, .27, ul.gold(.55, '#f0c860'), SLAB, d - .03, .006, 0, name='text sharp')
    geo.light('AREA', (X(1200), d - 1.3, z + 1.1), 34, '#ffd8a0', 1.6, (math.radians(50), 0, 0), .2).visible_glossy = False
    g.build()


def front(K):
    m, wd = paint('#5a2028', .5, .4, .5), wood('#5a3222', .4, .6, .5)
    for name, u, w, y, more in (('seats_a', 236, 128, 376, 'hat'), ('seats_c', 1196, 112, 376, 'basket')):
        with grab() as o:
            g, d = G('fg ' + name), D(y)
            n = 3
            for k in range(n):                                               # three seat backs, a hand's breadth between them
                c, h = X(u - w / 2 + w * (k + .5) / n), w / n / 2 / S - .05
                rim = [(c + sx * (h - .16) + .16 * math.cos(t), .96 + .16 * math.sin(t)) for sx, t0 in ((1, 0), (-1, math.pi / 2)) for t in (t0 + math.pi / 2 * j / 5 for j in range(6))]
                g.slab([(c - h, .0)] + [(c + h, .0)] + rim, d - .04, d + .04, m)
                g.box(c - h + .13, c + h - .13, d - .055, d - .04, .30, .97, sb.rattan('#b88444', wear=.3))
                g.tube([(px, d - .02, pz + .01) for px, pz in [(c + h, .3)] + rim + [(c - h, .3)]], .040, wd, 8)
                q = c + (.18 if k % 2 else -.18)
                g.tube([(q - .13, d, 1.12), (q - .10, d, 1.24), (q + .10, d, 1.24), (q + .13, d, 1.12)], .024, brass(), 8)
            if more == 'hat':
                g.lathe([(.23, 0), (.22, .02), (.135, .04), (.13, .15), (.10, .19), (0, .18)], X(u + 6), d + .02, 1.14, cloth('#4a4438'), 20)
            else:
                g.tube([(X(u) - .22, d, 1.10), (X(u) - .15, d, 1.42), (X(u) + .15, d, 1.42), (X(u) + .22, d, 1.10)], .025, wood('#8a6a40'), 8)
            geo.light('AREA', (X(u) - 1.2, d - 2.2, 2.6), 60, '#ffdcae', 1.4, (math.radians(48), 0, math.radians(-24)), 1.1)     # or it is only a dark shape
            g.build()
        K.front(name, [(u, y)], o, parallax=1.2, dark=.5)
    with grab() as o:                                                         # what the crew has already taken out of her
        g, d = G('fg scrap'), D(380)
        g.box(X(700), X(752), d - .2, d + .3, 0, .95, wood('#6a5638', .5, .7, .6))
        for z in (.30, .62, .93):
            g.box(X(698), X(754), d - .23, d - .2, z - .06, z + .05, wood('#7a6440', .5, .7, .6))
        for k in range(3):
            g.tube([(X(712) + k * .5, d, .9), (X(708) + k * .56, d, 1.34 + .1 * (k % 2))], .045, brass(), 8)
        n = 26
        g.tube([(X(742) + .24 * math.cos(2 * math.pi * k / n), d - .02, 1.16 + .24 * math.sin(2 * math.pi * k / n)) for k in range(n + 1)], .03, flat('#c8bca0'), 7)
        geo.light('AREA', (X(726) - 1.0, d - 2.0, 2.4), 60, '#ffe2bc', 1.1, (math.radians(48), 0, math.radians(-24)), 1.1)
        g.build()
    K.front('scrap', [(726, 380)], o, parallax=1.24, dark=.42)


@ul.drawn
def sea_png(w=440, h=270):
    """there was no room for it on the chart, so it goes on beside it. 20 pixels = one unit, x 1214-1236, y 130.5-144"""
    p, c, hi = ul.Pen(w, h), '#1c62b4', '#58a8e8'
    p.line([(78, 144), (110, 147), (150, 141), (196, 145)], c, 24)
    p.ell(200, 145, 42, 42, c), p.ell(198, 142, 21, 20, '#f4ecd0')
    p.text('THE', 'PermanentMarker', 100, 340, 76, c, 176, rot=3), p.text('SEA', 'PermanentMarker', 112, 338, 178, c, 184, rot=-2)
    p.line([(206, 170), (208, 216), (206, 238)], c, 17), p.ell(206, 244, 14, 17, c), p.ell(202, 239, 5, 6, hi)
    return p.done()


def sea_stop(K):
    """on the slope above the windows, where the cards hang"""
    (d0, z0), (d1, z1) = sb.COVE[0], sb.COVE[1]
    f = lambda y: (214 - y - 26.63 * z0 - 8.652 * d0) / (26.63 * (z1 - z0) + 8.652 * (d1 - d0))        # line of the picture -> share of the slope
    q = lambda u, t: (X(u), d0 + (d1 - d0) * t - .032, z0 + (z1 - z0) * t + .016)
    a, b = f(144.), f(130.5)
    ul.panel(sea_png(), [q(1214, a), q(1236, a), q(1236, b), q(1214, b)], .35, .2, 'blue paint noink sharp flat')


def build(K):
    sb._whole_bench = getattr(sb, '_whole_bench', sb.bench)

    with own(K, 90):
        SEATS.update(one=sb.rattan('#8f6636', wear=.5), two=sb.rattan('#66603e', wear=.8), three=sb.rattan('#8a4e2a', wear=.25))
    for fn, seed in ((tunnel, 1), (floors, 2), (car_one, 3), (car_two, 4), (car_three, 5), (roof, 6), (front, 7)):
        with own(K, 900 + seed):
            fn(K)
    if K.state == 'sea_stop':
        with aside(74):
            sea_stop(K)
    for u in (240, 720, 1200):
        K.add_ambient('dust_motes', u, 180, w=300, h=120)
