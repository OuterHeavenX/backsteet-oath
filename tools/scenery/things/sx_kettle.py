"""Single things of Kettle Street, lower level (make.py thing sx_kettle [names]): what a clean floor remembers. All seen from above at the slant of the
room, anchor in the middle; the script fades them.

foot_print   the sole of a sneaker, walking to the right: 0 the left foot, 1 the right one
foot_stain   where somebody has landed: a smear with a few drops
tea_puddle   what was in a fire bucket: water, with a globe in it"""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from kit import art2d
from scn import geo
from scn.all import *


@art2d.cached
def print_png(side=0, w=400, h=200):
    """the tread: bars under the ball of the foot, rings under the heel, a star in the middle"""
    im = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(im)
    ball = [(270 + 112 * math.cos(t), 100 + 74 * math.sin(t) * (.86 + .14 * math.cos(t))) for t in (math.pi * i / 24 for i in range(48))]
    waist = [(110, 62), (200, 44), (200, 150), (110, 142)]
    d.polygon(ball, fill=255)
    d.polygon(waist, fill=150)
    d.ellipse((18, 48, 146, 152), fill=255)
    for x in range(176, 384, 27):                                        # what the tread leaves out
        d.line((x, 10, x + 16, 190), fill=70, width=9)
    d.ellipse((52, 74, 112, 126), outline=70, width=9)
    if side == 0:                                                        # the arch lies on the inner side: for the left foot, walking right, towards us
        d.ellipse((130, 128, 226, 196), fill=0)
    else:
        d.ellipse((130, 4, 226, 72), fill=0)
    im = im.filter(ImageFilter.GaussianBlur(3))
    out = Image.new('RGBA', (w, h), (92, 86, 88, 255))
    out.putalpha(im.point(lambda v: int(v * .86)))
    return out


def blob(w, h, seed, k=.36, l=.33, rough=.10):
    r = random.Random(seed)
    f = [(r.uniform(.3, 1.), r.uniform(0, 6.3)) for _ in range(5)]
    q = []
    for i in range(72):
        t = i * math.pi / 36
        a = 1 + rough * sum(c * math.sin((n + 2) * t + p) / (n + 1.5) for n, (c, p) in enumerate(f))
        q.append((w / 2 + w * k * a * math.cos(t), h / 2 + h * l * a * math.sin(t)))
    return q


def inner(pts, w, h, k, dx=0., dy=0.):
    return [(w / 2 + (x - w / 2) * k + dx, h / 2 + (y - h / 2) * k + dy) for x, y in pts]


@art2d.cached
def smear_png(w=600, h=200):
    im = Image.new('RGBA', (w, h), (104, 92, 84, 0))
    d = ImageDraw.Draw(im)
    p = blob(w, h, 3, .37, .34, .16)
    d.polygon(p, fill=(104, 90, 80, 190))
    d.polygon(inner(p, w, h, .82, 6, -2), fill=(128, 112, 98, 180))
    for i in range(7):                                                   # it has been slid through
        y = h * (.30 + .065 * i)
        d.line((w * .24 + i * 9, y, w * .74 - (i % 3) * 30, y - 5), fill=(150, 134, 116, 170), width=5)
    for x, y, s in ((36, 88, 13), (566, 120, 15), (538, 56, 9), (74, 150, 10)):
        d.ellipse((x - s, y - s * .62, x + s, y + s * .62), fill=(104, 90, 80, 190))
    return im.filter(ImageFilter.GaussianBlur(2.2))


@art2d.cached
def puddle_png(w=920, h=300):
    im = Image.new('RGBA', (w, h), (120, 140, 166, 0))
    d = ImageDraw.Draw(im)
    p = blob(w, h, 9, .40, .36, .20)
    d.polygon([(x, y + 7) for x, y in p], fill=(88, 92, 112, 205))        # the thick edge of the water throws a small shadow
    d.polygon(p, fill=(138, 160, 188, 200))
    d.polygon(inner(p, w, h, .90, 0, 3), fill=(176, 194, 212, 190))
    d.polygon(inner(p, w, h, .62, 40, 14), fill=(206, 214, 220, 185))
    d.ellipse((w * .54, h * .30, w * .66, h * .62), fill=(255, 246, 214, 235))    # one of the globes
    d.line([(x, y + 6) for x, y in p[40:60]], fill=(252, 253, 255, 235), width=8)
    for x, y, s in ((30, 176, 17), (890, 128, 14), (866, 214, 10)):
        d.ellipse((x - s, y - s * .6, x + s, y + s * .6), fill=(150, 170, 196, 210))
    return im.filter(ImageFilter.GaussianBlur(1.8))


def flat_on(K, path, w, h):
    y = K.y
    geo.floor_card(path, X(K.u), D(y), X(w), D(y - h / 2) - D(y + h / 2), z=.01, rough=.6, glow=.12, name='thing floor noink flat')


def foot_print(K, i):
    flat_on(K, print_png(i), 10, 5)


def foot_stain(K, i):
    flat_on(K, smear_png(), 30, 10)


def tea_puddle(K, i):
    flat_on(K, puddle_png(), 46, 15)


THINGS = dict(
    foot_print=dict(fn=foot_print, room='sx_kettle', u=700, y=290, cell=(-8, 8, -5, 5), frames=2),
    foot_stain=dict(fn=foot_stain, room='sx_kettle', u=700, y=290, cell=(-18, 18, -8, 8)),
    tea_puddle=dict(fn=tea_puddle, room='sx_kettle', u=700, y=290, cell=(-26, 26, -10, 10)))
