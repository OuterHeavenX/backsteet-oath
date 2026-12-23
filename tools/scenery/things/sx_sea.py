"""Single things of Lamplight Pier (make.py thing sx_sea [names]).

train_far, train_near     Number 9 as two pictures, 480 x 118: the wall with the seats, the wall with the doors, both with their windows cut out (kit.subway.shell). Anchor: the left end of the car on
                          the line y 206. The guests are drawn between them (feet at y 186, seats at y 176); behind them, through both, one sees the seven windows
train_near_open           the same near wall, her first door (x + 66) open
train_beams               five bars of light that fall out of her windows onto the platform: same anchor, y 214 to 268, leaning east. Draw it additively or plainly
mirror_win                the glass of her middle window (x + 240, y 142; anchor: its middle): evening outside, lamps inside, so it is a mirror, and in it stands the whole platform with everybody on it"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from kit import seaglass as sg
from kit import subway as sb
from kit import under as ul
from scn import core, geo, out
from scn.all import *

DEEP = dict(bloom=.55)
GUESTS = (('arthur', 1140), ('pip', 1186), ('nico', 1052), ('tess', 1012), ('kiki', 1236), ('rosie', 1290), ('otto', 964))


def far(K, i): sb.shell(K, K.u, 'far')


def near(K, i): sb.shell(K, K.u, 'near')


def near_open(K, i): sb.shell(K, K.u, 'near', open_=True)


@ul.drawn
def beams_png(v=2):
    k, w, h = 6, 540, 66
    yy, xx = np.mgrid[0:h * k, 0:w * k].astype(np.float32) / k
    a = np.zeros_like(yy)
    y0 = 10.                                                                       # the platform's edge, y 216
    t = np.clip((yy - y0) / 52., 0, 1)
    q = sg.net(h * k, w * k, 60, 110, 4, 7.)
    for c in sb.WIN:
        x = xx - (c + 6 + 26 * t)                                                  # leans east
        half = 20 + 3.5 * t
        e = 1 / (1 + np.exp(np.clip((np.abs(x) - half) / (.5 + 1.6 * t), -30, 30)))
        for s in (-.33, .33):                                                      # the bars between the small panes
            e *= 1 - .45 * np.exp(-((x - s * half) / 1.3) ** 2) * (t > .72)
        e *= 1 - .5 * np.exp(-((t - .74) / .025) ** 2)
        a = np.maximum(a, e)
    a *= np.clip((yy - y0) / 1.2, 0, 1) * np.clip((1 - t) / .14, 0, 1) * (.62 - .22 * t) * (.72 + .5 * q)
    c0, c1 = np.array([1., .93, .62]), np.array([.86, .98, .62])
    im = c0 * (1 - t[..., None]) + c1 * t[..., None]
    return Image.fromarray((np.dstack([im, np.clip(a, 0, 1)]) * 255).astype(np.uint8), 'RGBA')


def beams(K, i):
    f, d = beams_png(), -4.
    y = K.y + 33
    c = geo.card(f, X(K.u + 270), Z(y, d), X(540), 66 / 26.63, y=d, name='beams noink sharp flat')
    c.data.materials[0] = backdrop(f, 1.05)


@ul.drawn
def mirror_png(who, stamp):
    """the finished platform, seen the wrong way round, small and golden"""
    k = 12
    base = [Image.open(os.path.join(out.BG, 'sx_sea', f'base_{i}.webp')).convert('RGBA') for i in range(3)]
    full = Image.new('RGBA', (sum(b.width for b in base), base[0].height), (26, 60, 60, 255))
    x = 0
    for b in base:
        full.paste(b, (x, 0), b)
        x += b.width
    x0, x1 = 850, 1350
    im = full.crop((x0 * 3, (92 + 28) * 3, x1 * 3, 388 * 3 + 27 * 3))
    for cid, u in GUESTS:
        try:
            out.actor(im, cid, u, 262 + (u * 7) % 40, x0, 92, 3, 'idle', 0, (u // 10) % 2 == 0)
        except Exception as e:
            print('no figure', cid, e)
    im = im.convert('RGB').transpose(Image.FLIP_LEFT_RIGHT).resize((46 * k, 40 * k), Image.LANCZOS)
    v = np.asarray(im).astype(np.float32) / 255
    v = np.clip(v * 1.35 + .05, 0, 1) * np.array([1.08, .98, .80])
    yy, xx = np.mgrid[0:40 * k, 0:46 * k].astype(np.float32) / k
    s = np.clip(1 - np.abs((xx + yy * .5) % 30 - 9) / 3.2, 0, 1) * .16 + np.clip(1 - np.abs((xx + yy * .5) % 30 - 16) / 1.1, 0, 1) * .10
    v = v + (1 - v) * s[..., None]
    v *= (1 - .35 * np.clip(np.hypot((xx - 23) / 26, (yy - 20) / 22) - .6, 0, 1))[..., None]
    return Image.fromarray((np.clip(v, 0, 1) * 255).astype(np.uint8), 'RGB')


def mirror(K, i):
    p = os.path.join(out.BG, 'sx_sea', 'base_0.webp')
    f, d = mirror_png(GUESTS, int(os.path.getmtime(p))), 1.0
    c = geo.card(f, X(K.u), Z(K.y, d), X(46), 40 / 26.63, y=d, name='mirror noink sharp flat')
    c.data.materials[0] = backdrop(f, 1.)


NEAR = dict(room='sx_sea', u=1174, y=206, cell=(0, 480, -118, 0), cut=True, den=3)
THINGS = dict(
    train_far=dict(NEAR, fn=far), train_near=dict(NEAR, fn=near), train_near_open=dict(NEAR, fn=near_open),
    train_beams=dict(NEAR, fn=beams, cell=(0, 540, 0, 66), look=dict(paint=0, ink_a=0, bloom=.1, exposure=1.)),
    mirror_win=dict(fn=mirror, room='sx_sea', u=1414, y=142, cell=(-23, 23, -20, 20), cut=True, den=4, look=dict(bloom=.2)))
