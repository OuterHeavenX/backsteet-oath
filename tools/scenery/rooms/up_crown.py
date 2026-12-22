"""The Crown: silence with a view.

PICTURE  Left half a white wall with nothing on it, right half no wall at all: glass from floor to ceiling and the whole glittering town in it, with one black
         gap at the edge of the sea. In front of the glass the only thing in the room that has a face: a golden carousel horse, No. 12, in the only warm light.
LIGHT    `late` (Tess has the switchboard, see district uptown): the town half asleep, violet panes on the carpet, and only the horse is still warm.
         The last of the blue hour comes in through the glass and lies on the carpet in long panes. A slot in the ceiling washes the wall; nobody can find the lamp.
         One narrow warm spot, on the horse, day and night.
STORIES  * The carpet. It is white and nobody walks on it, except along one line, from the sofa to the glass, and once round the horse. The horse does not go round any more; somebody else does.
         * The niche: forty white houses, all with the light on (I own forty). The last place is labelled 41 and is empty. The house that belongs there stands
           next to it, on its own shelf: brick, crooked, a little aerial with a red light. It has not been put in yet.
         * Under a glass dome, like a crown jewel: a bus ticket. CHILD. ONE WAY. (the 6.15, forty years ago). The little clock on the sill has stopped at a quarter past six.
         * Where the telephone was: a pale patch, a blank plate with four screws. (I had it taken out.)
         * there is nothing above this. (steel, lower case)
         * The sofa everyone is afraid of: as long as a boat, and one single dent in it. The roses behind it: fresh, or `tired` (nobody has done the flowers).
         * It is sixteen degrees in here. One cup with lipstick on the sill. A telescope that has pointed at the same spot for years. The window cleaner, thirty-one floors up, has drawn a smile in soap from outside.
         * Two red lamps: one on the roof edge, that breathes; and very small, on a roof far below, the other, in answer.
STATE    `tired` x 408-480: fell_arrested | fell_exposed. The horse is a prop (hide_if act4_done); her reflection goes with her.
         `gone`: a prop leaves its shadow in the room's picture, so this piece of carpet is drawn once more without her: her mark, and flakes of her gold.
FAR      Layers uptown.sky and city_below, the second moved so that the gap stands over the horse (x 715) when the camera comes to her (tell.gd: x 690, zoom 1.2); at the
         sofa it is still behind the wall. Previews show the town as that camera sees it."""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from district import uptown
from kit import art2d
from kit import inside as ins
from kit import life as lf
from kit import marble as ms
from kit import props_a4 as p4
from kit.arch import *
from scn import geo, rig
from scn.all import *
from scn.shade import Sh

FINAL = any(q in sys.argv for q in ('--final', '--post', '--redo'))
PREVIEW = ['nico', 'georgina', 'nico', 'georgina']
PAR, CITY_X = .12, 343 - uptown.PIER                             # the gap at line 343 of the layer = x 715 with the camera's left edge at 423
SHIFT = 0. if FINAL else 423 * (1 - PAR)
GL, GR = 484., 960.                                              # the glass
MULL = (590., 822.)
TOPY = 20.                                                       # its upper edge
STEEL = '#c2c8d2'


def _layers(hour='blue'):
    out = []
    for q in uptown.pick(hour, 'sky', 'city_below'):
        if q['name'] == 'city_below':
            q = dict(q, repeat=False, x=CITY_X + SHIFT, files=q['files'] * 2)
        out.append(q)
    return out


LAYERS = _layers()
LOOK = dict(uptown.LOOK, exposure=1.10, bloom=.45)
META = dict(uptown.META, rim=dict(color='#c4d6ff', dir=[.7, .5], strength=.50), cast_shadow=dict(dir=[-.22, .22], alpha=.14))
LIGHTMAP = dict(level=.90, floor=.66, tint=(.98, 1., 1.05))
STATES = dict(tired=dict(region=(408, 480, 136, 232), requires='fell_arrested | fell_exposed'),
              gone=dict(region=(632, 768, 204, 250), requires='act4_done', moods=(None,)))


def light(K):
    rig.sky('#7f92c8', '#c4cbe0', '#8a8c9c', .40)
    for i, p in enumerate((300, 300, 220)):                      # soft and white from the front: faces, sofa, wall
        geo.light('AREA', (X(160 + 320 * i), -13., 5.5), p * 1.12, '#fdf6ee', 7., (math.radians(74), 0, 0), 4.)
    for i, p in enumerate((300, 270, 150)):                      # from the ceiling: the whole carpet, down to the last line of the picture
        geo.light('AREA', (X(160 + 320 * i), D(330), 8.), p, '#f4f3f8', 10., (0, 0, 0), 9.)
    o = geo.light('AREA', (X(730), 3.4, 5.6), 1050, '#86a4ff', 15., (math.radians(-52), 0, 0), 4.)      # the evening through the glass, falling on the carpet
    o.visible_camera = o.visible_glossy = False
    geo.light('AREA', (X(240), -.9, 7.05), 420, '#f0f4ff', 16., (math.radians(12), 0, 0), .3)            # the slot
    s = geo.light('SPOT', (X(700), D(236) - 2.2, 8.6), 2600, '#ffcf8c', .25, (0, 0, 0), spot=24)          # hers
    geo.aim(s, (X(700), D(232), .9))


def light_late(K):
    """after one. She has not switched anything off; it has only become dark behind the glass"""
    rig.sky('#4e4a8c', '#948eba', '#6c6888', .34)
    for i, p in enumerate((300, 300, 220)):
        geo.light('AREA', (X(160 + 320 * i), -13., 5.5), p * .94, '#f4eaf4', 7., (math.radians(74), 0, 0), 4.)
    for i, p in enumerate((300, 270, 150)):
        geo.light('AREA', (X(160 + 320 * i), D(330), 8.), p * .80, '#e9e4f8', 10., (0, 0, 0), 9.)
    o = geo.light('AREA', (X(730), 3.4, 5.6), 470, '#7a66ea', 15., (math.radians(-52), 0, 0), 4.)        # the night through the glass
    o.visible_camera = o.visible_glossy = False
    geo.light('AREA', (X(240), -.9, 7.05), 420, '#f2f0ff', 16., (math.radians(12), 0, 0), .3)            # the slot
    s = geo.light('SPOT', (X(700), D(236) - 2.2, 8.6), 3000, '#ffcf8c', .25, (0, 0, 0), spot=24)          # hers
    geo.aim(s, (X(700), D(232), .9))


def late(K):
    return K.mood == 'late'


MOODS = dict(late=dict(uptown.HOURS['late'], requires='a4_bell_out & !act4_done', light=light_late, LAYERS=_layers('late'),
                       LOOK=dict(uptown.LATE_LOOK, exposure=1.10, bloom=.45, light_tint='#ffc89c'),
                       META=dict(uptown.LATE_META, rim=dict(color='#c8b8ff', dir=[.7, .5], strength=.50), cast_shadow=dict(dir=[-.22, .22], alpha=.14)),
                       LIGHTMAP=dict(level=.86, floor=.66, tint=(1., .98, 1.04))))


# ================================================================================================= pictures
@art2d.cached
def pane_png(w=300, h=420, k=.5, c=(.62, .74, 1.)):
    """evening light on the carpet: soft at the far end"""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    a = np.clip(np.minimum(x, w - x) / 16, 0, 1) * np.clip((h - y) / 8, 0, 1) * np.clip((h - y) / h * 1.05, 0, 1) ** 1.3 * np.clip(y / 60, 0, 1) ** .6 * k
    return Image.fromarray((np.stack([np.full_like(a, c[0]), np.full_like(a, c[1]), np.full_like(a, c[2]), a], -1) * 255).astype(np.uint8))


@art2d.cached
def worn_png(kind, w=900, h=420):
    """where somebody has walked for years: a track, or a ring"""
    k = 1
    im = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(im)
    if kind == 'ring':
        d.ellipse((60, 40, w - 60, h - 40), outline=255, width=54)
    else:
        d.line([(0, h * .62), (w * .3, h * .50), (w * .7, h * .52), (w, h * .60)], fill=255, width=150, joint='curve')
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(17 if kind == 'ring' else 44)), np.float32) / 255
    r = np.random.default_rng(3)
    n = np.asarray(Image.fromarray((r.random((h // 12, w // 12)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
    a = a * (.60 + .55 * n) * (.34 if kind == 'ring' else .30)
    if kind != 'ring':
        a *= np.clip(np.minimum(np.arange(w), w - np.arange(w)) / 240, 0, 1)[None, :]
    return Image.fromarray((np.stack([np.full_like(a, .42), np.full_like(a, .42), np.full_like(a, .56), np.clip(a, 0, 1)], -1) * 255).astype(np.uint8))


@art2d.cached
def stood_png(n=420):
    """where a horse has stood for forty years: the round foot of her pole pressed into the pile, four screws, and some of her gold"""
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n * 2 - 1
    q = np.hypot(x, y)
    a = np.clip((.62 - q) / .05, 0, 1) * .62                                            # flat and a little grey
    c = np.ones((n, n, 3), np.float32) * np.array([.60, .625, .73], np.float32)
    rim = np.exp(-((q - .62) / .045) ** 2)                                              # the edge: dark behind, light in front, as light falls into a hollow
    c = np.where((rim * (y < .15) > .25)[..., None], np.array([.40, .42, .55], np.float32), c)
    c = np.where((rim * (y > .35) > .30)[..., None], np.array([.93, .93, .98], np.float32), c)
    a = np.maximum(a, rim * .80)
    for sx, sy in ((-.34, -.34), (.34, -.34), (-.34, .34), (.34, .34)):
        s = np.exp(-(((x - sx) / .075) ** 2 + ((y - sy) / .11) ** 2) ** 2)
        c, a = c * (1 - s[..., None]) + np.array([.30, .31, .44], np.float32) * s[..., None], np.maximum(a, s * .9)
    im = Image.fromarray((np.concatenate([np.clip(c, 0, 1), np.clip(a, 0, 1)[..., None]], -1) * 255).astype(np.uint8))
    d, r = ImageDraw.Draw(im), random.Random(12)
    for i in range(15):                                                                 # flakes of gold leaf
        t, k, s = r.uniform(0, 6.28), r.uniform(.10, .95), r.uniform(.020, .046) * n
        u, v = n / 2 * (1 + k * math.cos(t)), n / 2 * (1 + k * math.sin(t))
        d.polygon([(u + s * r.uniform(.5, 1.1) * math.cos(b), v + 1.7 * s * r.uniform(.4, 1.) * math.sin(b)) for b in (.2, 1.5, 2.9, 4.1, 5.3)], fill=r.choice(('#f2bf58', '#ffd98a', '#d99a38')))
    return im


@art2d.cached
def ticket_png():
    im = Image.new('RGBA', (300, 200), '#e8c8a0')
    d = ImageDraw.Draw(im)
    d.rectangle((8, 8, 291, 191), outline='#8a3a34', width=5)
    for t, y, s in (('CHILD', 62, 86), ('ONE WAY', 140, 80)):
        d.text((150, y), t, font=art2d.fit(d, t, 'BebasNeue-Regular.ttf', 256, s), fill='#7a2a28', anchor='mm')
    d.ellipse((252, 88, 276, 112), fill=(0, 0, 0, 0))
    return im


@art2d.cached
def soap_png(n=260):
    """a smile, drawn with one finger in soap"""
    im = Image.new('L', (n, n), 0)
    d = ImageDraw.Draw(im)
    d.ellipse((30, 30, n - 30, n - 30), outline=215, width=14)
    d.arc((70, 78, n - 70, n - 62), 20, 160, fill=230, width=14)
    for x in (98, 162):
        d.ellipse((x - 10, 92, x + 10, 120), fill=230)
    d.line((n - 52, n - 60, n - 46, n - 8), fill=140, width=7)     # and it has run a little
    d.line((84, n - 46, 82, n - 14), fill=110, width=6)
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(2.2)), np.float32) / 255
    r = np.random.default_rng(2)
    a *= .55 + .55 * np.asarray(Image.fromarray((r.random((26, 26)) * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC), np.float32) / 255
    return Image.fromarray((np.stack([np.full_like(a, .90), np.full_like(a, .95), np.full_like(a, 1.), np.clip(a, 0, 1) * .8], -1) * 255).astype(np.uint8))


@art2d.cached
def sheen_png(w=400, h=400, slope=.5):
    """what a clean pane shows of itself: two slanting bands"""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    q = x + y * slope
    a = np.zeros((h, w), np.float32)
    for c, b, k in ((250, 46, .085), (330, 14, .06), (470, 26, .05)):
        a += np.clip((b - np.abs(q - c)) / 6, 0, 1) * k
    a *= np.clip(1.1 - y / h, 0, 1)
    return Image.fromarray((np.stack([np.full_like(a, .78), np.full_like(a, .88), np.full_like(a, 1.), a], -1) * 255).astype(np.uint8))


@art2d.cached
def dot_png(c='#ff3428', n=96, core_=.13):
    y, x = np.mgrid[0:n, 0:n]
    q = np.hypot(x - n / 2 + .5, y - n / 2 + .5) / (n / 2)
    a, k = np.clip(1 - q, 0, 1) ** 2.4 * .75, np.clip((core_ - q) / .05 + .5, 0, 1)
    col = np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
    out = col * (1 - k[..., None]) + (col * .35 + .65) * k[..., None]
    return Image.fromarray((np.concatenate([out, np.maximum(a, k)[..., None]], -1) * 255).astype(np.uint8))


@art2d.cached
def cars_png(c='#ffe9c0', n=3, seed=1):
    r = random.Random(seed)
    im = Image.new('RGBA', (60, 320), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    y = 20
    for _ in range(n):
        for x in (22, 34):
            d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=c)
        y += r.randrange(60, 120)
    return im


def glowing(path, u, y, w, h, d, name, k=1.):
    """picture that brings its own light, w x h units"""
    c = geo.card(path, X(u), Z(y, d), w / 28, h / 26.63, d, name=name + ' noink flat')
    c.data.materials[0] = backdrop(path, k)
    return c


def letters(t, u, y, h, c=STEEL, d=-.03, font=ms.FIRM, align='CENTER', width=None):
    return text(t, X(u), Z(y, d), h / 26.63, metal(c, .3, 0., .05, 1.), font, y=d, ext=.012, bev=.002, align=align, width=width, name='letters sharp')


# ================================================================================================= the shell
def shell(K):
    w = stone('#e6e6ec', .62, .06, .10, False, .03)
    mb = marble('#ecebef', '#c6cad8', .42, .22)
    g = G('wall')
    st = (X(47), X(133), 0., 3.35)                               # the way down
    ni = (X(156), X(286), Z(181), Z(127))                        # the niche
    g.holes(X(-30), X(GL - 6), 0, 8.2, [st, ni], 0, .34, mb)
    g.box(X(GL - 6), X(GL + 2), -.10, .40, 0, 8.2, w)              # the end of the wall
    g.build()
    g = G('joints')                                               # shadow gaps: tall panels, each 3.9 m wide, and one long line above the doors
    dk = flat('#6e7694', .9)
    for u in (146, 296, 472):
        g.box(X(u) - .018, X(u) + .018, -.004, .0, 0, 8.2, dk)
    g.box(X(-30), X(GL - 6), -.004, 0, Z(84) - .015, Z(84) + .015, dk)
    g.build()
    g = G('dark panel')                                           # behind the sofa: one slab of blue marble, so that a white head stands out against it
    g.box(X(297.5), X(470.5), -.022, -.004, .10, Z(18.5), marble('#5f6a90', '#98a4c8', .50, .20))
    g.build()
    g = G('skirting')
    for a, b in ((-30, 46), (134, GL - 8)):
        g.box(X(a), X(b), -.03, 0, 0, .10, ms.tin())
    g.build()
    # ---- ceiling: a white soffit that comes towards us, a slot of light behind its edge
    g = G('ceiling')
    g.box(X(-30), X(990), -1.6, -1.25, Z(9, -1.6), Z(9, -1.6) + 3, stone('#c4c9da', .7, .04, .06, False, .02))
    g.box(X(-30), X(990), -1.25, .3, 8.0, 8.2, w)
    g.build()
    g = G('slot noink')
    g.box(X(-30), X(GL - 8), -.10, -.02, Z(18), Z(16.4), emit('#eaf1ff', 3., 1.9))
    g.build()
    text('there is nothing above this.', X(383), Z(106, -.04), 11.5 / 26.63, flat('#f6f8ff', .5), ms.FIRM, y=-.04, ext=.004, bev=0, width=5.4, name='letters sharp noink')
    letters('mind the steps.', 90, 114, 9, '#4a5068', width=2.7)
    stairs(K, st)
    houses(K, ni)
    phone(K)


def stairs(K, st):
    """a cold well with steps going down to the left, light under every tread"""
    x0, x1, _, zt = st
    wl, sl = stone('#a9b0c8', .7, .1, .1, False, .03), ms.black('#2a2c3a', .3)
    g = G('stair well')
    B = 2.5
    g.box(x0 - .3, x1 + .3, B, B + .2, -3, zt + .4, wl)
    g.box(x0 - .3, x0, .30, B, -3, zt + .4, wl)
    g.box(x1, x1 + .3, .30, B, -3, zt + .4, wl)
    g.box(x0, x1, .30, B, zt + .12, zt + .4, wl)
    n = 11
    for i in range(n):
        a, z = x1 - .36 - .245 * i, -.17 * i
        g.box(a - .245, a, .36, B, z - .17 - .3, z - .17, sl, top=ms.black('#3a3e50', .35))
    g.box(x1 - .36, x1, .30, B, -.4, .0, sl)
    g.build()
    g = G('tread light noink')
    for i in range(n):
        a, z = x1 - .36 - .245 * i, -.17 * i
        g.box(a - .012, a - .002, .5, B - .1, z - .06, z - .03, emit('#cfe0ff', 4., 2.))
    g.build()
    g = G('stair rail')
    for q in (.62,):
        pts = [(x1 - .06, B - .12, .98), (x1 - .40, B - .12, .98), (x0 - .1, B - .12, .98 - (x1 - x0 - .36) * .17 / .245)]
        pts = [(a, b - .22, c) for a, b, c in pts]
        g.tube(pts, .035, ms.tin(), 8)
        for t in (0, .33, .66):
            x = x1 - .5 - (x1 - x0) * t
            z = .98 - (x1 - .40 - x) * .17 / .245
            g.tube([(x, B - .34, z), (x, B, z - .06)], .02, ms.tin(), 6)
    g.box(x0 - .02, x0 + .05, -.02, .34, 0, zt, ms.tin()), g.box(x1 - .05, x1 + .02, -.02, .34, 0, zt, ms.tin())      # reveal
    g.box(x0 - .02, x1 + .02, -.02, .34, zt - .05, zt + .02, ms.tin())
    g.build()
    ms.bulb((x0 + x1) / 2, 1.3, zt - .2, 60, '#b8ceff', .5)
    ms.bulb(x0 + .4, 1.4, .3, 16, '#dce6ff', .3)
    letters('31', 108, 152, 17, '#4a5474', B - .02)


def houses(K, ni):
    """forty of them, and the one that is missing"""
    x0, x1, z0, z1 = ni
    r = random.Random(40)
    in_ = stone('#b4bcd4', .7, .05, .1, False, .02)
    g = G('niche')
    g.quad(x0 - .05, x1 + .05, z0 - .05, z1 + .05, .62, in_)
    g.box(x0, x1, .0, .62, z0 - .04, z0, in_), g.box(x0, x1, .0, .62, z1, z1 + .04, in_)
    g.box(x0 - .04, x0, 0, .62, z0, z1, in_), g.box(x1, x1 + .04, 0, .62, z0, z1, in_)
    zm = z0 + .98
    g.box(x0, x1, .05, .60, zm - .035, zm, ms.white())
    g.build()
    wh = [stone(c, .6, .05, .1, False, .02) for c in ('#eef0f6', '#e4e7f0', '#f4f4f6')]
    win, n = emit('#ffe2b4', 3., 1.6), 0
    slow = {}
    pitch = (x1 - x0 - .10) / 21
    g, gw = G('forty houses'), G('forty lights noink')
    for row in (0, 1):
        for i in range(20):
            x, z = x0 + .05 + pitch * (i + .5), (zm, z0)[row]
            w, h = pitch * r.uniform(.72, .86), r.uniform(.30, .62)
            d = .16 + r.uniform(0, .08)
            m = r.choice(wh)
            g.box(x - w / 2, x + w / 2, d, d + .22, z, z + h, m)
            k = r.randrange(4)
            if k == 0:
                g.poly([(x - w / 2, d, z + h), (x + w / 2, d, z + h), (x, d, z + h + .09)], m)
                g.poly([(x - w / 2, d, z + h), (x, d, z + h + .09), (x, d + .22, z + h + .09), (x - w / 2, d + .22, z + h)], m)
                g.poly([(x, d, z + h + .09), (x + w / 2, d, z + h), (x + w / 2, d + .22, z + h), (x, d + .22, z + h + .09)], m)
            elif k == 1:
                g.box(x - w * .3, x - w * .1, d + .08, d + .14, z + h, z + h + .07, m)
            elif k == 2:
                g.box(x - w * .32, x + w * .32, d + .04, d + .2, z + h, z + h + .08, m)
            q = gw
            if (row, i) in ((0, 6), (1, 13), (0, 16)):
                q = G(f'house light {n} noink')
            for a in range(2):
                for b in range(max(1, int(h / .15))):
                    q.box(x - w * .30 + a * w * .36, x - w * .06 + a * w * .36, d - .006, d - .001, z + .06 + b * .15, z + .135 + b * .15, win)
            if q is not gw:
                q.build()
                q.build = None
                slow[(row, i)] = (U(x), SY(z + h / 2, d), n)
            n += 1
    g.build(), gw.build()
    for j, ((row, i), (u, y, n)) in enumerate(slow.items()):
        o = [q for q in bpy.data.objects if q.name.startswith(f'house light {n} ')]
        K.flicker(f'house{j}', (u - 5, u + 5, y - 10, y + 10), o, 'slow', every=[9 + 4 * j, 24 + 5 * j])
    x = x0 + .05 + pitch * 20.5                                  # the free place
    geo.card(pr_card('41'), x, zm - .20, .22, .16, .05, .6, glow=.35, name='label 41 sharp')
    g = G('free place')
    g.box(x - pitch * .42, x + pitch * .42, .14, .42, z0, z0 + .02, ms.tin())
    g.build()
    geo.light('AREA', ((x0 + x1) / 2, .12, z1 - .03), 26, '#e6eeff', x1 - x0 - .3, (0, 0, 0), .12)
    geo.light('AREA', ((x0 + x1) / 2, .10, zm - .06), 18, '#e6eeff', x1 - x0 - .3, (0, 0, 0), .10)
    # ---- No. 41, on a shelf of its own
    u, zz = 305., Z(176)
    g = G('shelf 41')
    g.box(X(u) - .27, X(u) + .27, -.34, 0, zz - .045, zz, ms.white())
    g.build()
    g = G('No 41')
    n0, xx, d = len(g.v), X(u), -.27
    g.box(xx - .17, xx + .17, d, d + .22, zz, zz + .56, brick('#a8523e', '#8a4034', w=.06, h=.022, grime=.3))
    g.box(xx - .19, xx + .19, d - .02, d + .24, zz + .56, zz + .59, stone('#b8a08a', .7, .1, .1, False, .02))
    g.box(xx + .06, xx + .12, d + .08, d + .14, zz + .59, zz + .68, brick('#a8523e', '#8a4034', w=.06, h=.022))
    g.box(xx - .15, xx + .15, d - .035, d, zz + .19, zz + .225, cloth('#2f6a6a'))
    g.box(xx - .14, xx + .02, d - .006, d - .001, zz + .03, zz + .17, emit('#ffc878', 3., 1.8))
    g.box(xx + .05, xx + .12, d - .006, d - .001, zz, zz + .17, paint('#8a2c30', .4, .1, .1))
    for a in (-.09, .06):
        for b in (.27, .42):
            g.box(xx + a - .03, xx + a + .045, d - .006, d - .001, zz + b, zz + b + .085, emit('#ffd890', 3., 1.8) if (a, b) != (.06, .27) else flat('#2a2a3a', .2))
    g.tube([(xx - .07, d + .11, zz + .59), (xx - .055, d + .11, zz + .98)], .008, flat('#5a4a54'), 5)
    for b, l in ((.84, .055), (.91, .035)):
        g.tube([(xx - .06 - l, d + .11, zz + b), (xx - .06 + l, d + .11, zz + b)], .006, flat('#5a4a54'), 4)
    g.build()                                                    # (a little crooked: it is the only one that was made by hand)
    with grab() as o:
        g = G('aerial lamp noink')
        g.ball(xx - .054, d + .11, zz + 1.0, .026, emit('#ff3a2c', 12, 3.), 10)
        g.build()
    K.flicker('aerial', (u - 9, u + 6, SY(zz + 1.12, d), SY(zz + .88, d)), o, 'blink', period=2.6, duty=.45)


@art2d.cached
def pr_card(t, bg='#f4f2ec', fg='#3a3e54'):
    im = Image.new('RGBA', (120, 88), bg)
    d = ImageDraw.Draw(im)
    d.text((60, 46), t, font=art2d.fit(d, t, ms.FIRM, 96, 76), fill=fg, anchor='mm')
    return im


def phone(K):
    """I had it taken out"""
    u, y = 330., 172.
    geo.card(patch_png(), X(u), Z(y), .52, .80, -.030, .8, name='pale patch flat noink')
    g = G('blank plate')
    x, z = X(u), Z(y + 3)
    g.box(x - .10, x + .10, -.052, -.034, z - .12, z + .12, ms.tin())
    for a in (-1, 1):
        for b in (-1, 1):
            g.lathe([(0, .008), (.014, .008), (.014, 0)], x + a * .075, -.054, z + b * .095, flat('#5a6078', .4), 8, 'y')
    g.build()


@art2d.cached
def patch_png():
    im = Image.new('L', (200, 300), 0)
    ImageDraw.Draw(im).rounded_rectangle((16, 16, 184, 284), 26, fill=255)
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(3)), np.float32) / 255 * .55
    return Image.fromarray((np.stack([np.ones_like(a), np.ones_like(a), np.ones_like(a), a], -1) * 255).astype(np.uint8))


# ================================================================================================= the glass and what stands behind it
def glass_wall(K):
    tn = ms.tin('#8f97ac')
    g = G('glass frame')
    zt = Z(TOPY)
    for u in MULL + (GR - 2,):
        g.box(X(u) - .035, X(u) + .035, -.06, .10, .16, zt, tn)
    g.box(X(GL), X(GR + 30), -.06, .12, zt, zt + .10, tn)
    g.box(X(GL), X(GR + 30), -.42, .12, 0, .16, ms.white('#dfe3ee'), top=ms.white('#eceff6'))     # the sill: one long white step
    g.build()
    g = G('above the glass')
    g.box(X(GL), X(GR + 30), 0, .3, zt + .10, 8.2, stone('#aeb6cc', .7, .04, .06, False, .02))
    g.build()
    for i, (a, b) in enumerate(zip((GL,) + MULL, MULL + (GR,))):
        c = geo.card(sheen_png(400, 400, (.5, .42, .6)[i]), X((a + b) / 2), Z(SY((zt + .16) / 2, 0), 2.5), (b - a) / 28 - .1, zt - .2, 2.5, name=f'sheen {i} noink flat')
        c.data.materials[0] = backdrop(sheen_png(400, 400, (.5, .42, .6)[i]), 1.)
    # ---- outside: the roof edge. Dark and calm, because people talk in front of it
    g = G('roof edge')
    rf, pa = ms.wetstone('#20243a', 1.3, 2.6, .6), stone('#3c4568', .5, .1, .2, False, .03)
    y1, zf = 2.7, -.32
    g.quadz(X(GL - 20), X(GR + 40), .16, y1, zf, rf)
    g.box(X(GL - 20), X(GR + 40), y1, y1 + .34, zf - 1, zf + 1.02, pa, top=stone('#7c8ab4', .4, .05, .1, False, .02))
    g.build()
    g = G('roof things')
    m = metal('#566088', .5, .1, .3)
    x, d = X(904), y1 + .16                                      # the lamp that breathes
    g.lathe([(.12, 0), (.12, .05), (.035, .10), (.03, .95), (.07, .98), (.07, 1.03)], x, d, zf + 1.02, m, 12)
    for q in (0, 1, 2):                                          # the cleaner's cradle hangs over the edge
        g.tube([(X(518 + q * 24), y1 - .3, zf), (X(518 + q * 24), y1 - .1, zf + 1.35), (X(518 + q * 24), y1 + .75, zf + 1.42)], .035, m, 6) if q != 1 else None
    for u in (518, 566):
        g.tube([(X(u), y1 + .72, zf + 1.42), (X(u), y1 + .72, zf - .6)], .010, flat('#a8b0cc'), 4)
    g.tube([(X(518), y1 - .1, zf + 1.35), (X(566), y1 - .1, zf + 1.35)], .022, m, 6)
    g.lathe([(.11, 0), (.15, .26), (.155, .27), (.14, .27), (.10, .03), (0, .03)], X(545), y1 - .7, zf, paint('#c8a040', .4, .2, .3), 14)
    g.tube([(X(549), y1 - .72, zf + .1), (X(552), y1 - .62, zf + .92)], .013, wood('#a88a68'), 5)
    g.box(X(552) - .17, X(552) + .17, y1 - .66, y1 - .62, zf + .90, zf + .96, flat('#22263a'))
    g.box(X(845), X(884), 1.4, 2.1, zf, zf + .34, m), g.box(X(849), X(880), 1.39, 1.40, zf + .07, zf + .27, flat('#1a1e30'))       # a vent, and it steams
    g.build()
    with grab() as o:
        g = G('roof lamp noink')
        g.ball(x, d, zf + 2.12, .085, emit('#ff2a20', 6, 1.7), 14)
        g.build()
        glowing(dot_png(), 904, SY(zf + 2.12, d), 44, 44, d + .2, 'roof halo', .55)
        q = geo.light('POINT', (x, d - .5, zf + 1.9), 26, '#ff3a30', .12)
        q.visible_glossy = False
    K.flicker('roof', (860, 950, 118, 214), o, 'blink', period=2.6, duty=.5, phase=.5)
    K.glow(904, SY(zf + 2.12, d), 40, '#ff4034', .14, link='roof')
    K.add_ambient('steam', 866, SY(zf + .4, 1.7), w=20, h=4, rate=3)
    c = glowing(soap_png(), 936, 128, 25, 26, .06, 'soap', .75)
    with grab() as o:                                             # somebody lives up here after all
        lf.bird(K, 'gull', 622, SY(zf + 1.02, y1 + .1), 'stand', 1, d=y1 + .12, k=.95, name='roof gull')
    K.sprite('roof_gull', 'sway', 622, SY(zf + 1.02, y1 + .1), o, amp=1.6, speed=.5, parallax=.9999)


def ghost_mat():
    s = Sh('ghost')
    lp = s.n('ShaderNodeLightPath').outputs['Transparent Depth']
    nz = s.xyz(s.n('ShaderNodeNewGeometry').outputs['Normal'])
    k = s.add(.22, s.mul(.95, s.ma('MAXIMUM', s.add(s.mul(nz[2], .7), s.mul(nz[0], .5)), 0.)))
    e = s.n('ShaderNodeEmission', {'Color': (1., .66, .26, 1)})
    s.t.links.new(k, e.inputs['Strength'])
    mx, tr = s.n('ShaderNodeMixShader'), s.n('ShaderNodeBsdfTransparent')
    s.t.links.new(s.mul(s.lt(lp, .5), .50), mx.inputs[0])         # only the first surface a ray meets shows; the rest is glass
    s.t.links.new(tr.outputs[0], mx.inputs[1])
    s.t.links.new(e.outputs[0], mx.inputs[2])
    s.t.links.new(mx.outputs[0], s.out.inputs[0])
    s.m.cycles.emission_sampling = 'NONE'
    return s.m


def reflection(K):
    """No. 12 in the glass; she looks out to sea"""
    d = -D(232) - .10
    with grab() as o:
        g = G('ghost horse noink flat')
        p4.horse(g, X(700), d, .74, 1., pole=(-.66, 1.0))
        q = g.build()
    m = ghost_mat()
    for q in o:
        if q.type == 'MESH':
            q.data.materials.clear()
            q.data.materials.append(m)
            for f in q.data.polygons:
                f.material_index = 0
            q.visible_diffuse = q.visible_glossy = q.visible_shadow = False
    for q in o:
        q.visible_transmission = False
    K.sprite('reflection', 'drift', 700, SY(0, d), o, to=[0, 0], unless='act4_done')


def far(K):
    """what moves in the town. x, y on the layer city_below; at_ = where it stands in this room"""
    at_ = lambda u: u + CITY_X + SHIFT
    def put(n, f, u, y, w, h, i, kind='drift', px=PAR, sh=None, **more):
        x = at_(u) if sh is None else u + sh
        K.sprite(n, kind, x, y, [glowing(f, x, y, w, h, 40. + i, n)], parallax=px, **more)
    uptown.pier_open(K, dx=CITY_X + SHIFT, repeat=None)           # the black gap is not black any more
    put('rosie', dot_png(), 498, 151, 13, 13, 0, 'flicker', pattern='blink', period=2.6, duty=.5)      # the other red lamp
    for i, (u, c, to) in enumerate(((425, '#ffe9c0', (-4, 26)), (421, '#ff5a48', (4, -26)), (697, '#ffe9c0', (4, 26)), (702, '#ff5a48', (-4, -26)))):
        put(f'cars{i}', cars_png(c, 3, i), u, 154, 4, 21, 1 + i, to=list(to), period=(17, 21, 19, 23)[i])
    put('ferry', dot_png('#ffe2a8', 96, .16), 640, 121, 7, 7, 6, to=[-90, 0], period=120, bob=[.3, 4, 0])
    put('plane', dot_png('#ffffff', 96, .12), 560, 62, 6, 6, 7, px=.05, sh=SHIFT * 1.08, to=[-190, 12], period=64)


# ================================================================================================= what she owns
def sofa(K):
    """x 300 to 460, as long as a boat; its seat front stands where people sit (y 236). One dent, at 400"""
    c = cloth('#f6f4f4', rough=.9)
    c2 = cloth('#e9e9ef', rough=.9)
    x0, x1, df, db = X(300), X(460), D(234), D(234) + 1.35
    g = G('sofa')
    g.box(x0 + .12, x1 - .12, df + .10, db - .1, 0, .10, flat('#4a5068', .6))
    g.box(x0 + .30, x1 - .30, df + .05, db - .1, .10, .42, c2), g.box(x0 + .30, x1 - .30, db - .40, db - .1, .42, .60, c2)
    def pad(a, b, y0, y1, z0, z1, mat, puff=.04, dent=None):
        """a soft block: front and top as one curved skin"""
        def fn(u, v):
            x = a + (b - a) * u
            e = min(1., 14 * min(u, 1 - u)) ** .5
            if v < .42:
                t = v / .42
                y, z = y0 - puff * math.sin(math.pi * min(1., t)) * e, z0 + (z1 - z0) * t * (.97 + .03 * e)
            else:
                t = (v - .42) / .58
                y, z = y0 + (y1 - y0) * t, z1 + puff * .7 * math.sin(math.pi * t) * e - (1 - e) * .03
                if dent:
                    z -= .13 * math.exp(-((x - dent) / .50) ** 2) * math.sin(math.pi * min(1, t * 1.05))
            return x, y, z
        g.sheet(fn, 40 if dent else 14, 24 if dent else 16, mat)
        for x, s in ((a, 1), (b, -1)):
            q = [(x, y1, z0), (x, y0, z0), (x, y0, z1 - .02), (x, y1, z1 - .02)]
            g.poly(q if s > 0 else q[::-1], mat)
    n = 3
    a0, a1 = x0 + .34, x1 - .34
    for i in range(n):
        a, b = a0 + (a1 - a0) * i / n + .004, a0 + (a1 - a0) * (i + 1) / n - .004
        pad(a, b, df, db - .42, .10, .46, c, .05, X(400) if a < X(400) < b else None)
        pad(a, b, db - .46, db - .10, .44, .66, c2, .04)
    pad(x0 + .02, x1 - .02, db - .12, db + .02, .10, .64, c2, .01)
    pad(x0, x0 + .33, df - .04, db, .10, .60, c, .04), pad(x1 - .33, x1, df - .04, db, .10, .60, c, .04)
    g.build()
    g = G('cushion')                                              # one cushion, set on its corner exactly in the middle of its place
    p, z, y = X(330), .60, db - .55
    g.sheet(lambda u, v: (p + .24 * (u + v - 1) * 1.0, y - .10 * (math.sin(math.pi * u) * math.sin(math.pi * v)) ** .5 - .04, z + .24 * (v - u)), 10, 10, cloth('#b8c0da', rough=.8))
    g.build()


def roses(K):
    """on a slim plinth behind the sofa. fresh, or tired"""
    tired = K.state == 'tired'
    r = random.Random(12)
    x, d = X(440), -.32
    g = G('rose plinth')
    g.box(x - .22, x + .22, d - .20, d + .20, 0, 1.06, ms.white('#e4e7f0'))
    g.build()
    z0 = 1.06
    g = G('vase')
    gl = glass('#dfeaf6', .25, .02, .0)
    g.lathe([(.075, 0), (.085, .02), (.075, .10), (.082, .34), (.105, .44)], x, d, z0, paint('#c9d4ea', .10, 0, 0, coat=1.), 20)
    g.build()
    g, gl = G('roses noink'), G('rose leaves noink')
    green = '#8c8a58' if tired else '#3f7a4c'
    heads = ((-.20, .42), (.02, .56), (.22, .40), (-.08, .34), (.13, .28))
    for i, (a, h) in enumerate(heads):
        if tired:                                                # they hang their heads
            s = 1 if a > 0 else -1
            a *= 1.35
            pts = [(x, d, z0 + .40), (x + a * .5, d - .05, z0 + .40 + h * .62), (x + a * 1.05, d - .08, z0 + .40 + h * .66), (x + a * 1.42, d - .10, z0 + .40 + h * .38)]
        else:
            pts = [(x, d, z0 + .40), (x + a * .4, d - .03, z0 + .40 + h * .5), (x + a, d - .06, z0 + .40 + h)]
        g.tube(pts, .012, flat(green), 5)
        p = pts[-1]
        col = ('#b06a58', '#a45c50', '#c07c60')[i % 3] if tired else ('#d0203c', '#e03048', '#b81836')[i % 3]
        k = .084 if tired else .098
        g.ball(p[0], p[1], p[2], k * .72, flat(shade(col, -.25)), 10)
        for j in range(9):                                       # petals round a heart
            t = j * 2.4
            q = .45 + .07 * j
            g.ball(p[0] + k * q * .8 * math.cos(t), p[1] - .02 + k * q * .5 * math.sin(t) - .02, p[2] + k * q * .62 * math.sin(t) + .01, k * (.50 - .012 * j), flat(shade(col, .18 - .05 * (j % 4))), 8, rz=k * .34)
        gl.leaves(p[0] - a * .3, p[1] + .02, p[2] - .20, .08, .14, leaf(green, shade(green, .15)), 5, .085)
    g.build(), gl.build()
    if tired:
        g = G('petals noink')
        for i in range(9):
            if i < 5:
                q = (x + r.uniform(-.19, .19), d - r.uniform(.02, .17), z0 + .012)
            else:                                                # on the back of the sofa, and one on the seat
                q = (X(440) + r.uniform(-.5, .35), D(234) + 1.35 - .10, .685) if i < 8 else (X(436), D(234) + .4, .53)
            g.ball(*q, .045, flat(('#b06a58', '#c07c60')[i % 2]), 8, rz=.012)
        g.build()


def by_the_glass(K):
    # ---- the crown jewel
    x, d = X(549), D(217) + .30
    g = G('ticket plinth')
    g.box(x - .30, x + .30, d - .25, d + .25, 0, 1.00, ms.white('#e6e9f2'))
    g.lathe([(.30, 0), (.30, .04), (.27, .06), (0, .06)], x, d, 1.0, wood('#3a2c34', rough=.25), 28)
    g.box(x - .012, x + .012, d - .02, d + .02, 1.06, 1.14, ms.gilt())
    g.build()
    geo.card(ticket_png(), x, 1.36, .56, .37, d - .03, .7, glow=.40, rot=.05, name='ticket sharp')
    g = G('dome')                                                 # a dome of glass: only its outline and two lights on it
    edge = emit('#c4d8ff', 1.2, 1.1)
    R_, H = .36, .86
    arc = [(-R_, 0), (-R_, H - .36)] + [(R_ * math.cos(t), H - .36 + .36 * math.sin(t)) for t in np.linspace(math.pi, 0, 15)] + [(R_, H - .36), (R_, 0)]
    g.tube([(x + a, d - .05, 1.06 + b) for a, b in arc], .010, edge, 5)
    g.tube([(x + a * .80, d - .20, 1.10 + b * .92) for a, b in arc[2:7]], .013, emit('#ffffff', 1.5, 1.4), 5)
    g.ball(x, d, 1.06 + H + .03, .035, edge, 8)
    g.build()
    geo.light('SPOT', (x, d - 1.2, 4.2), 110, '#ffe6c0', .08, (0, 0, 0), spot=20)
    # ---- on the sill: a clock that has stopped, and a cup
    z, y = .16, -.24
    g = G('clock')
    x = X(606)
    g.box(x - .13, x + .13, y - .02, y + .09, z, z + .30, ms.gilt())
    g.lathe([(0, .012), (.105, .012), (.105, 0)], x, y - .035, z + .155, flat('#f6f2e6', .5), 22, 'y')
    for a, l in ((187, .058), (90, .085)):                        # 6.15
        t = math.radians(a)
        g.tube([(x, y - .052, z + .155), (x + l * math.sin(t), y - .052, z + .155 + l * math.cos(t))], .010, flat('#20243a'), 4)
    g.tube([(x - .05, y + .03, z + .30), (x - .04, y + .03, z + .36), (x + .04, y + .03, z + .36), (x + .05, y + .03, z + .30)], .011, ms.gilt(), 5)
    g.build()
    g = G('cup')
    x = X(792)
    ch = paint('#f4f4f8', .12, 0, 0, coat=1.)
    g.lathe([(0, .01), (.17, .015), (.19, .035)], x, y, z, ch, 22)
    g.lathe([(.05, .03), (.09, .07), (.115, .19), (.118, .20), (.105, .19), (0, .10)], x, y, z, ch, 22)
    g.tube([(x + .11 + .055 * math.sin(t), y, z + .115 + .05 * math.cos(t)) for t in np.linspace(0, math.pi, 8)], .014, ch, 6)
    g.box(x - .055, x + .015, y - .124, y - .112, z + .155, z + .185, flat('#c02a44'))
    g.build()
    # ---- the telescope, for years at the same angle
    x, d = X(862), D(217) + .30
    st_, au = ms.tin('#d4d9e4'), ms.gilt()
    g = G('telescope')
    for a in (-.34, .02, .36):
        g.tube([(x + a, d - (.18 if a == .02 else -.05), 0), (x, d, 1.16)], .022, st_, 6)
    g.lathe([(.05, 0), (.06, .04), (.04, .12)], x, d, 1.12, au, 12)
    A, B = (x + .52, d - .10, 1.17), (x - .62, d + .16, 1.50)
    L = lambda t: tuple(A[i] + (B[i] - A[i]) * t for i in range(3))
    g.tube([L(0), L(.05), L(.06), L(.30), L(.31), L(.92), L(.93), L(1.)], [.03, .03, .05, .05, .072, .072, .088, .088], st_, 16)
    for t in (.06, .31, .925):
        g.tube([L(t - .012), L(t + .012)], .092 if t > .9 else .078 if t > .1 else .056, au, 16)
    g.build()


def curtain(K):
    """a white curtain, drawn back for good; it moves a little, because the glass is colder than the room"""
    for j, (a, b, amp) in enumerate(((488, 510, .5), (498, 519, .9))):
        with grab() as o:
            g = G(f'curtain {j} noink')
            x0, x1, d = X(a), X(b), -.62 - .06 * j
            g.sheet(lambda u, v: (x0 + (x1 - x0) * u * (1 - .10 * math.sin(math.pi * v)), d - .06 * math.sin(u * 28 + j) - .02 * math.sin(v * 5), .05 + (Z(16, d) - .05) * v), 44, 10, cloth(('#cfd6e8', '#e2e7f3')[j], rough=.95))
            g.build()
        K.sprite(f'curtain{j}', 'sway', (a + b) / 2, 16, o, amp=amp, speed=.35 + .1 * j)


# ================================================================================================= carpet
def small_things(K):
    g = G('soffit lines')                                         # two grooves the whole length; the light comes out of one of them, or so people say
    d = -1.602
    for y in (-14, -2):
        g.box(X(-30), X(990), d, d + .004, Z(y, d) - .02, Z(y, d) + .02, flat('#5c6484', .9))
    for i in range(9):
        x = X(60 + 105 * i)
        g.lathe([(0, .02), (.07, .02), (.085, 0)], x, d, Z(-8, d), ms.tin(), 14, 'y')
    g.build()
    g = G('thermostat')
    x, z = X(461), Z(166)
    g.box(x - .23, x + .23, -.05, -.02, z - .16, z + .16, ms.tin('#e4e7ee'))
    g.build()
    letters('16', 461, 166.5, 7, '#4a5068', -.054)


def carpet_mat():
    s = Sh('white carpet')
    uv = s.uv()
    p = s.xyz(uv)
    n, f = s.noise(uv, 1.3, 4, .6), s.noise(uv, 60., 2, .8)
    lane = s.smooth(s.absv(s.sub(s.fract(s.ma('DIVIDE', p[0], 1.9)), .5)), .20, .30)               # the lanes of the machine that cleans it at five every morning
    col = s.mix(s.smooth(n, .3, .75), lin('#d6d6de'), lin('#e8e7ec'))
    col = s.times(col, s.add(.965, s.mul(lane, .05)))
    return s.pbr(col, .97, normal=s.bump(f, .35, .012), spec=.08)


def ground(K):
    g = G('carpet')
    g.quadz(X(-30), X(990), D(404), .0, 0, carpet_mat())
    g.build()
    for a, b, k in ((GL, MULL[0], .34), (MULL[0], MULL[1], .42), (MULL[1], GR, .36)):       # the panes, lying on it, leaning to the left
        geo.floor_card(pane_png(300, 420, k) if not late(K) else pane_png(300, 420, k * .8, (.56, .48, 1.)), X((a + b) / 2) - .9, D(258), (b - a) / 28 - .3, 82 / 8.652, z=.006, skew=-.22, name=f'pane {a} flat noink')
    geo.floor_card(worn_png('ring'), X(700), D(238), 190 / 28, 46 / 8.652, z=.010, name='ring flat noink')
    geo.floor_card(worn_png('track'), X(524), D(252), 250 / 28, 34 / 8.652, z=.008, name='track flat noink')
    geo.floor_card(stood_png(), X(700), D(232) + .34, 1.52, 1.52, z=.012, name='mark flat noink')      # where she stands when she is not there


def front(K):
    ink = flat('#1c2440', .7)
    d = D(396)
    with grab() as o:                                             # a big empty white vase nobody has ever needed
        g = G('fg vase')
        g.lathe([(.30, 0), (.62, .55), (.72, 1.1), (.55, 1.7), (.26, 2.05), (.24, 2.3), (.38, 2.5)], X(18), d, -.6, ink, 26)
        for i in range(7):
            t = -1.1 + .36 * i
            L = 1.5 + .5 * math.sin(i * 2.3)
            g.tube([(X(18), d, 1.8), (X(18) + L * .4 * math.sin(t), d, 1.8 + L * .7), (X(18) + L * math.sin(t), d, 1.8 + L * math.cos(t) * .95)], [.03, .022, .008], ink, 5)
        g.build()
    K.front('vase', [(18, 396)], o, parallax=1.2, soft=.6)
    with grab() as o:                                             # the edge of a column
        g = G('fg column')
        g.box(X(952), X(1000), d, d + .5, -3, 18, ink)
        g.build()
    K.front('column', [(952, 396)], o, parallax=1.25, soft=.8)


def build(K):
    if K.state == 'gone':
        K.data = dict(K.data, props=[q for q in K.data['props'] if 'horse_12' not in q.values()])
    shell(K)
    glass_wall(K)
    ground(K)
    sofa(K)
    roses(K)
    by_the_glass(K)
    curtain(K)
    small_things(K)
    reflection(K)
    far(K)
    front(K)
    K.glow(700, 196, 62, '#ffd49a', .14)
    for u, q, e in ((820, 120, .10), (560, 100, .08)):
        K.glow(u, 170, q, '#8cb0ff' if not late(K) else '#8a78f0', e if not late(K) else e * .8)
    K.add_ambient('dust_motes', 660, 90, w=80, h=130, rate=3)
