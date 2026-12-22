"""Strand's Taffy Kitchen: a pink kitchen that never stops pulling.

The picture: a fairground organ, cream, rose and gold, whose pipes are jars of taffy as tall as a child. A plush bandmaster conducts them from
the crest. Everything in the room hangs on one shaft under the ceiling that has never been switched off: it turns the wheel, the wheel turns the
arms, the arms fold a rope of taffy, over and over.
The light: the last low sun through the big window at the left, rose on the tiles; a pink neon line over the organ; blue-gold fire on the stove.

Small stories
* The jars: LEMON, CLOVE, SEA SALT, REGRET, MORE LEMON. REGRET is nearly sold out.
* Behind the counter: NO CREDIT. NOT EVEN FAMILY. ESPECIALLY FAMILY.
* The machine has a sign: DO NOT SHAKE HANDS. The recipe has four lines, the last is DON'T STOP.
* The window on the Midway: white sheets over everything. lights: every bulb of the fair.
* Forty photographs of children with sticky faces, exactly forty. In the middle AUG. '79, two of them and one candy floss: THEY OWE ME FOR ELEVEN
  RIDES. a4_booth_done: four new pictures pinned beside it, and TWELVE.
* Under them, at the height of a child, forty years of sticky hands on the tiles. Nobody has ever washed them off.
* A shelf of plush walruses. They listen. One has had some.
* The post where the cousins were measured, the walrus too. A sandal that never got off the floor."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from kit import art2d
from kit import fair as fa
from kit import inside as ins
from kit import props_a4 as pa
from kit.arch import *
from scn import geo
from scn.all import *

FOOT = 196.
PREVIEW = ['nico', 'tess', 'dogs_brawler', 'townb', 'grays_heavy']
LOOK = dict(ins.LOOKS['warm'], exposure=1.44, sat=1.22, shadow_tint='#7a5a9c', light_tint='#ffe0c4', tint=.07, bloom=.5)
META = dict(rim=dict(color='#ffd0b0', dir=[-.7, .4], strength=.42), cast_shadow=dict(dir=[.36, .28], alpha=.15),
            grade=dict(lift='#120810', gain='#fffaf6', saturation=1.02, contrast=1.02, vignette=.18))
LIGHTMAP = dict(level=.92, floor=.68, tint=(1.02, .99, .98))
LAYERS = []                                                                     # four walls; the Midway behind the glass is painted
STATES = dict(
    lights=dict(region=(2, 176, 66, 330), requires='a4_lights_done'),
    a4_booth_done=dict(region=(551, 576, 135, 178), requires='a4_booth_done'),
)

MARK, BEBAS, SLAB, SHRIK, PAC = 'PermanentMarker-Regular.ttf', 'BebasNeue-Regular.ttf', 'AlfaSlabOne-Regular.ttf', 'Shrikhand-Regular.ttf', 'Pacifico-Regular.ttf'
ROSE, DEEP, CREAM, MINT, GOLD, INK = '#e8909e', '#b83a5a', '#fbeedc', '#8accb8', '#e0a83c', '#2c1a26'
TAU = 2 * math.pi


def light(K):
    ins.light(K, 'warm', floor=.94, wall=.76, high=1.3, pools=[(206, .40), (278, .70), (400, 1.15), (560, .95)])
    geo.light('AREA', (X(320), -4.6, 8.6), 300, '#fff0dc', 20., (math.radians(66), 0, 0), 1.6).visible_glossy = False


class own:
    """a part with its own dice, so that a story state cannot shift what is built after it"""
    def __init__(s, K, seed):
        s.K, s.seed = K, seed

    def __enter__(s):
        s.old, s.K.rng = s.K.rng, random.Random(s.seed)
        return s.K.rng

    def __exit__(s, *a):
        s.K.rng = s.old


def enamel(c, wear=.12):
    return paint(c, .28, wear, .2, coat=.4)


def gold():
    return flat(GOLD, .32, .5, .55)


def put(path, u, y, w, h, out=.02, rot=0., glow=.12, name='card sharp', **k):
    """hangs a picture `out` metres in front of the wall, its middle at (u, y)"""
    return geo.card(path, X(u), Z(y, -out), w, h, y=-out, rot=rot, glow=glow, name=name, **k)


def view(path, u0, u1, y0, y1, d, k, name='view noink flat'):
    """a painted view that fills the screen lines y0 to y1, hung d metres behind the wall"""
    o = geo.card(path, X((u0 + u1) / 2), (Z(y0, d) + Z(y1, d)) / 2, X(u1) - X(u0), Z(y0, d) - Z(y1, d), y=d, name=name)
    o.data.materials[0] = backdrop(path, k)
    return o


def word(t, x, z, h, c, y, w=None, font=BEBAS, **k):
    return text(t, x, z, h, flat(c, .6), font, y=y, ext=.002, bev=0, name='t sharp', width=w, **k)


def twist(g, pts, r, cols, turns=2.4, n=7):
    """a rope of several colours turned round each other; pts lie in the plane of the wall"""
    m = len(pts)
    for k, c in enumerate(cols):
        q = []
        for i, p in enumerate(pts):
            a, b = pts[max(i - 1, 0)], pts[min(i + 1, m - 1)]
            dx, dz = b[0] - a[0], b[2] - a[2]
            l = math.hypot(dx, dz) or 1.
            t = TAU * (turns * i / m + k / len(cols))
            e = r * .55 * math.cos(t)
            q.append((p[0] - dz / l * e, p[1] - r * .55 * math.sin(t), p[2] + dx / l * e))
        g.tube(q, r * .62, c, n)


# ================================================================================================= pictures
@art2d.cached
def note(lines, bg='#fff6e4', w=200, h=150, border=None):
    """a note: lines = ((words, font, size, y of the middle, colour), ..)"""
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    for t, f, s, y, c in lines:
        d.text((w / 2, y), t, font=art2d.fit(d, t, f, w * .90, s), fill=c, anchor='mm')
    if border:
        d.rectangle((3, 3, w - 4, h - 4), outline=border, width=5)
    return im


def _rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


STALLS = ((20, 150, 116, 'tent'), (186, 120, 84, 'flat'), (318, 176, 132, 'round'), (510, 130, 92, 'flat'), (650, 170, 120, 'tent'))


@art2d.cached
def midway_png(on=False, w=840, h=520):
    """the Midway through the window: on = the fair is open, else it sleeps under ironed sheets"""
    sky = ((0, '#241a58'), (.35, '#3c2a78'), (.62, '#5a3a80')) if on else ((0, '#8a70b8'), (.30, '#d88aa8'), (.48, '#f8b088'), (.62, '#ffd898'))
    im = Image.new('RGBA', (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = min(y / h, .619)
        for (a, ca), (b, cb) in zip(sky, sky[1:]):
            if a <= t <= b:
                k = (t - a) / (b - a)
                d.line((0, y, w, y), fill=tuple(int(p + (q - p) * k) for p, q in zip(_rgb(ca), _rgb(cb))))
    r = random.Random(5)
    hz = int(h * .62)
    if on:
        for k in range(46):
            x, y = r.uniform(0, w), r.uniform(0, hz * .8)
            d.ellipse((x - 1.6, y - 1.6, x + 1.6, y + 1.6), fill='#f0e8ff')
    for k in range(7):                                                            # long torn clouds
        x, y, l = r.uniform(-60, w), r.uniform(20, hz * .72), r.uniform(120, 300)
        d.polygon([(x, y), (x + l * .4, y - 7), (x + l, y + 1), (x + l * .5, y + 6)], fill=('#4c3a88' if on else '#f6c0b4'))
    d.rectangle((0, hz - 26, w, hz + 6), fill='#2c2c70' if on else '#c87888')
    for k in range(34):
        x, y = r.uniform(0, w), r.uniform(hz - 24, hz + 4)
        d.line((x, y, x + r.uniform(16, 70), y), fill=r.choice(('#ffc868', '#4a4a98', '#6a5ab0') if on else ('#ffe0a8', '#a8607c', '#e8a08c')), width=2)
    glow = Image.new('RGBA', (w, h))
    e = ImageDraw.Draw(glow)
    # the wheel, far away
    cx, cy, R0 = 596, 176, 128
    c = '#3a2a5c' if on else '#a8708c'
    for a, b in ((-60, 1), (60, 1)):
        d.line((cx, cy, cx + a, hz), fill=c, width=8)
    for q in (R0, R0 - 13):
        d.ellipse((cx - q, cy - q, cx + q, cy + q), outline=c, width=4)
    for k in range(12):
        a = k * TAU / 12 + .1
        p = (cx + R0 * math.cos(a), cy + R0 * math.sin(a))
        d.line((cx, cy, *p), fill=c, width=3)
        d.rounded_rectangle((p[0] - 9, p[1] + 2, p[0] + 9, p[1] + 20), 5, fill=(('#e86a7a', '#f0c050', '#6ac8b0')[k % 3] if on else '#c890a0'))
        if on:
            for f in (.33, .66, 1.):
                x, y = cx + R0 * f * math.cos(a), cy + R0 * f * math.sin(a)
                e.ellipse((x - 4, y - 4, x + 4, y + 4), fill=('#ffd080', '#ff9ab0', '#a0f0d8')[k % 3])
    # the boards
    d.rectangle((0, hz, w, h), fill='#5a3a54' if on else '#c89490')
    for k in range(12):
        y = hz + (h - hz) * (k / 12) ** 1.5
        d.line((0, y, w, y), fill='#3e2640' if on else '#a8747c', width=3)
    # the stalls
    for i, (x, ww, hh, kind) in enumerate(STALLS):
        b = hz + 46 + 14 * (i % 2)
        t = b - hh
        if not on:
            f = '#f8f2f8'
            if kind == 'tent':
                pts = [(x - 8, b), (x + 6, t + 40), (x + ww / 2, t - 26), (x + ww - 6, t + 40), (x + ww + 8, b)]
            elif kind == 'round':
                pts = [(x - 6, b)] + [(x + ww / 2 - ww / 2 * math.cos(math.pi * k / 14), t + 52 - 66 * math.sin(math.pi * k / 14)) for k in range(15)] + [(x + ww + 6, b)]
            else:
                pts = [(x - 6, b), (x, t), (x + ww * .3, t + 6), (x + ww * .55, t - 6), (x + ww, t + 2), (x + ww + 6, b)]
            d.polygon(pts, fill=f)
            for k in range(1, 7):                                                 # folds, blue on the side away from the sun
                xx = x + ww * k / 7
                d.line((xx, t + 34 + 8 * math.sin(k * 2), xx + (k - 3.5) * 3, b), fill='#c0b0d8' if k > 3 else '#e4d6e8', width=4)
            d.polygon([(x + ww * .66, t + 40), (x + ww - 4, t + 42), (x + ww + 6, b), (x + ww * .72, b)], fill='#d4c4e2')
            for k in range(3):
                d.line((x + ww * (k + .5) / 3 - 6, b, x + ww * (k + .5) / 3 - 6, b - 12), fill='#a87850', width=4)
        else:
            d.rectangle((x, t + 36, x + ww, b), fill='#6a2a3c')
            d.rectangle((x + 8, t + 44, x + ww - 8, b - 26), fill='#ffd890')
            for k in range(8):
                q = x + 12 + k * (ww - 26) / 7
                d.ellipse((q - 5, b - 48 - 8 * (k % 3), q + 8, b - 34 - 8 * (k % 3)), fill=('#e8607a', '#5ab8a8', '#fff4e0', '#c84a3a')[k % 4])
            d.rectangle((x + 4, b - 26, x + ww - 4, b), fill=('#2f7a78', '#a83048', '#3a5a9a')[i % 3])
            n = 8
            top = [(x + ww / 2, t - 26)] if kind == 'tent' else [(x + 8, t), (x + ww - 8, t)]
            for k in range(n):
                p, q = x - 10 + (ww + 20) * k / n, x - 10 + (ww + 20) * (k + 1) / n
                tp = [top[0], top[0]] if len(top) == 1 else [(x + 8 + (ww - 16) * k / n, t), (x + 8 + (ww - 16) * (k + 1) / n, t)]
                d.polygon([(p, t + 40), (q, t + 40), tp[1], tp[0]], fill=('#d8344a', '#fff0d8')[k % 2])
                d.pieslice((p, t + 30, q, t + 52), 0, 180, fill=('#d8344a', '#fff0d8')[k % 2])
            for k in range(9):
                q = x - 6 + (ww + 12) * k / 8
                e.ellipse((q - 5, t + 48, q + 5, t + 58), fill='#ffd890')
            for k in range(6):
                q = x + ww * (k + .5) / 6
                e.line((q, b + 14, q + r.uniform(-8, 8), b + 14 + r.uniform(20, 70)), fill=(255, 190, 110, 90), width=6)
    if on:
        for (x0, y0), (x1, y1) in (((0, 60), (330, 96)), ((330, 96), (w, 40))):
            for k in range(20):
                t = k / 20
                x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + 60 * 4 * t * (1 - t)
                e.ellipse((x - 5, y - 5, x + 5, y + 5), fill=('#ffd080', '#ff9ab0', '#a0f0d8', '#fff0d0')[k % 4])
        im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(9)))
        im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(3)))
        im.alpha_composite(glow)
    return im


HAIR = ('#2a1c20', '#6a3a20', '#d89a40', '#b04a20', '#4a2a1c', '#e8c070', '#181418')
SKIN = ('#f4c8a0', '#e8b088', '#a86a44', '#7a4a30', '#f8d4b4', '#c88a5c')
WEAR = ('#d8484a', '#3a7aa8', '#e8b840', '#4a9a70', '#8a5aa0', '#f0ead8', '#e8783a')


def head(d, x, y, r, skin, hair, style, mood, rr, sticky=True):
    """a child, seen by somebody who sells sweets: a big head and whatever is left of the taffy around the mouth"""
    if style in (1, 4):                                                           # long hair, or two bunches
        d.ellipse((x - r * 1.25, y - r * 1.1, x + r * 1.25, y + r * 1.3), fill=hair) if style == 1 else None
        if style == 4:
            for s in (-1, 1):
                d.ellipse((x + s * r * 1.35 - r * .5, y - r * .6, x + s * r * 1.35 + r * .5, y + r * .5), fill=hair)
    if style == 5:                                                                # curls all round
        for k in range(11):
            a = math.pi * (k - 1.) / 8 + math.pi
            d.ellipse((x + r * 1.02 * math.cos(a) - r * .42, y + r * 1.02 * math.sin(a) - r * .42, x + r * 1.02 * math.cos(a) + r * .42, y + r * 1.02 * math.sin(a) + r * .42), fill=hair)
    d.ellipse((x - r, y - r, x + r, y + r), fill=skin)
    if style == 0:
        d.pieslice((x - r * 1.05, y - r * 1.12, x + r * 1.05, y + r * .5), 180, 360, fill=hair)
    elif style in (1, 4):
        d.chord((x - r * 1.05, y - r * 1.12, x + r * 1.05, y + r * .9), 195, 345, fill=hair)
    elif style == 2:                                                              # spikes
        for k in range(7):
            a = math.pi + math.pi * (k + .5) / 7
            d.polygon([(x + r * math.cos(a - .30), y + r * math.sin(a - .30)), (x + r * 1.5 * math.cos(a), y + r * 1.5 * math.sin(a)), (x + r * math.cos(a + .30), y + r * math.sin(a + .30))], fill=hair)
        d.chord((x - r * 1.02, y - r * 1.05, x + r * 1.02, y + r * .8), 195, 345, fill=hair)
    elif style == 3:                                                              # paper boat hat
        d.chord((x - r * 1.02, y - r * 1.05, x + r * 1.02, y + r * .8), 195, 345, fill=hair)
        d.polygon([(x - r * .80, y - r * .62), (x + r * .80, y - r * .62), (x + r * .98, y - r * 1.22), (x + r * .16, y - r * 1.10), (x, y - r * 1.52), (x - r * .16, y - r * 1.10), (x - r * .98, y - r * 1.22)], fill='#f8f0e0')
        d.line((x - r * .82, y - r * .66, x + r * .82, y - r * .66), fill='#d8485a', width=max(2, int(r * .12)))
    elif style == 5:
        d.chord((x - r * 1.02, y - r * 1.05, x + r * 1.02, y + r * .7), 200, 340, fill=hair)
    for s in (-1, 1):
        ex, ey = x + s * r * .38, y + r * .08
        if mood == 1:
            d.arc((ex - r * .20, ey - r * .16, ex + r * .20, ey + r * .24), 190, 350, fill=INK, width=max(2, int(r * .10)))
        else:
            d.ellipse((ex - r * .15, ey - r * .20, ex + r * .15, ey + r * .20), fill=INK)
            d.ellipse((ex - r * .10, ey - r * .15, ex, ey - r * .03), fill='#ffffff')
        d.ellipse((x + s * r * .62 - r * .20, y + r * .28, x + s * r * .62 + r * .20, y + r * .52), fill='#f09a90' if skin not in SKIN[2:4] else '#c86a5a')
    if sticky:
        s, c = rr.choice((-1, 1)), rr.choice(('#ff9ab8', '#ffe27a', '#a4e4d0', '#ffffff'))
        for q, z, w in ((.74, .10, .13), (.84, -.04, .08), (.66, -.12, .06)):     # one cheek, and once across the nose
            d.ellipse((x + r * (s * q - w), y + r * (z - w * .8), x + r * (s * q + w), y + r * (z + w * .8)), fill=c)
        d.ellipse((x - s * r * .12 - r * .10, y + r * .80, x - s * r * .12 + r * .10, y + r * .95), fill=c)
    if mood == 2:
        d.ellipse((x - r * .18, y + r * .40, x + r * .18, y + r * .74), fill='#7a1c2c')
    else:
        d.chord((x - r * .46, y + r * .16, x + r * .46, y + r * .80), 8, 172, fill='#7a1c2c')
        d.chord((x - r * .38, y + r * .20, x + r * .38, y + r * .62), 20, 160, fill='#fffaf0')


@art2d.cached
def kid_png(i, w=150, h=166):
    """one of the thirty-nine others"""
    r = random.Random(i * 31 + 4)
    im = Image.new('RGBA', (w, h), ('#fbf4e4', '#f4e8d0', '#ffffff')[i % 3])
    d = ImageDraw.Draw(im)
    bg = ('#8ac0c8', '#f0c890', '#a8b8d8', '#e8a8a0', '#c0d0a0', '#d8c0d8')[(i * 5 + i // 7) % 6]
    x0, y0, x1, y1 = 9, 9, w - 10, h - 32
    d.rectangle((x0, y0, x1, y1), fill=bg)
    d.rectangle((x0, y1 - 26, x1, y1), fill=shade(bg, -.25))
    if i % 4 == 1:
        for k in range(5):
            d.rectangle((x0 + 4 + k * 28, y0, x0 + 17 + k * 28, y0 + 26), fill='#d8485a')
    two = i % 6 == 2
    people = ((w * .33, 78, 27), (w * .69, 84, 25)) if two else ((w * .5 + r.uniform(-8, 8), 76, 35),)
    if i == 17:                                                                   # he had come for the walrus
        people = ((w * .34, 86, 26),)
        d.ellipse((78, 62, 136, 150), fill='#8a9cc4')
        d.ellipse((84, 36, 132, 82), fill='#8a9cc4')
        d.rectangle((88, 30, 128, 44), fill='#f8f4ec')
        d.rectangle((88, 42, 128, 48), fill='#26346a')
        for s in (-1, 1):
            d.ellipse((108 + s * 9 - 11, 60, 108 + s * 9 + 11, 80), fill='#c8d4e8')
            d.ellipse((108 + s * 10 - 3, 52, 108 + s * 10 + 3, 58), fill=INK)
        d.polygon([(90, 82), (126, 82), (108, 100)], fill='#cc3430')
    for k, (x, y, q) in enumerate(people):
        d.pieslice((x - q * 1.25, y + q * .8, x + q * 1.25, y + q * 3.6), 180, 360, fill=r.choice(WEAR))
        head(d, x, y, q, r.choice(SKIN), r.choice(HAIR), r.randrange(6), (0, 0, 1, 2)[r.randrange(4)], r)
    if i % 5 in (0, 3):                                                           # the evidence
        x = x1 - 24
        d.line((x, 88, x, y1), fill='#f8ecd0', width=5)
        d.rounded_rectangle((x - 10, 62, x + 10, 96), 7, fill=r.choice(('#ff8ab0', '#ffe070', '#a0e0c8')))
    im.paste(Image.new('RGBA', (w, 23), im.getpixel((2, 2))), (0, h - 31))
    t = ("'%d" % (48 + i), 'JOEY', 'STICKY', "'6%d" % (i % 10), 'AGAIN', 'ROSE + ED', 'ONE TWIN', "'7%d" % (i % 10), 'NOT MINE', 'PEPPER', 'SAL', "'5%d" % (i % 10), 'MAE', 'BIT ME')[i % 14 if i != 9 else 9]
    if two:
        t = ('THE TWINS', 'ROSE + ED', 'COUSINS')[i // 6 % 3]
    d = ImageDraw.Draw(im)
    d.text((w / 2, h - 17), t, font=art2d.fit(d, t, MARK, w * .8, 24), fill='#5a3a5a', anchor='mm')
    age = (i * 7 % 11) / 10                                                       # the old ones have gone brown
    if i % 5 == 4 or i % 7 == 0:
        g = im.convert('L')
        sep = Image.merge('RGBA', (g.point(lambda v: min(255, int(v * 1.02 + 12))), g.point(lambda v: int(v * .88 + 6)), g.point(lambda v: int(v * .68))) + (im.getchannel('A'),))
        im = Image.blend(im, sep, .86)
    return im


@art2d.cached
def two_png(w=320, h=320):
    """AUG. '79: a boy with black spikes, a girl with red curls, one candy floss"""
    im = Image.new('RGBA', (w, h), '#fffaf0')
    d = ImageDraw.Draw(im)
    d.rectangle((14, 14, w - 15, h - 62), fill='#f4b890')
    d.rectangle((14, 150, w - 15, 176), fill='#5a98a8')
    d.rectangle((14, 176, w - 15, h - 62), fill='#b88868')
    d.ellipse((186, 6, 346, 166), outline='#d87a6a', width=6)
    for k in range(8):
        a = k * TAU / 8
        d.line((266, 86, 266 + 80 * math.cos(a), 86 + 80 * math.sin(a)), fill='#d87a6a', width=4)
    r = random.Random(1)
    for x, c in ((98, '#e8c040'), (222, '#3a78b0')):
        d.pieslice((x - 62, 188, x + 62, 340), 180, 360, fill=c)
    head(d, 98, 146, 50, '#e8b088', '#1c1620', 2, 0, r)
    d.rectangle((50, 108, 146, 120), fill='#d8302c')                              # the headband was new
    head(d, 222, 146, 50, '#f8d4b4', '#c04c1c', 5, 1, r)
    d.line((160, 180, 160, 256), fill='#f8f0dc', width=8)
    for k in range(14):
        a = k * 2.4
        q = 4 + k * 2.4
        d.ellipse((160 + q * math.cos(a) * .8 - 22, 146 + q * math.sin(a) - 22, 160 + q * math.cos(a) * .8 + 22, 146 + q * math.sin(a) + 22), fill=('#ff9ac0', '#ffb4d0', '#ff86b2')[k % 3])
    d.rectangle((0, h - 62, w, h), fill='#fffaf0')
    d.text((w / 2, h - 31), "AUG. '79", font=art2d.font(MARK, 48), fill='#2a3a7a', anchor='mm')
    return im


@art2d.cached
def strip_png(w=110, h=420):
    """four new pictures of the same two"""
    im = Image.new('RGBA', (w, h), '#fffdf6')
    d = ImageDraw.Draw(im)
    r = random.Random(3)
    for k in range(4):
        y = 7 + k * 103
        d.rectangle((7, y, w - 8, y + 94), fill=('#d8787c', '#7ab0a8', '#d8a860', '#8a88c0')[k])
        a, b = ((36, 74), (32, 78), (40, 70), (38, 72))[k]
        for x, c in ((a, '#c83a34'), (b, '#3a5a9a')):
            d.pieslice((x - 26, y + 64, x + 26, y + 124), 180, 360, fill=c)
        head(d, a, y + 50 + (0, 4, -2, 2)[k], 21, '#e8b088', '#1c1620', 2, (0, 2, 1, 1)[k], r, False)
        d.rectangle((a - 20, y + 33 + (0, 4, -2, 2)[k], a + 20, y + 38 + (0, 4, -2, 2)[k]), fill='#d8302c')
        head(d, b, y + 50 + (0, -3, 3, 0)[k], 21, '#f8d4b4', '#c04c1c', 5, (0, 1, 2, 1)[k], r, False)
        d.rectangle((0, y + 95, w, y + 103), fill='#fffdf6')
    return im


@art2d.cached
def beam_png(on=False, w=560, h=360):
    """the window, laid on the boards by the low sun (or by a thousand bulbs)"""
    im = Image.new('RGBA', (w, h))
    d = ImageDraw.Draw(im)
    c = (255, 196, 120) if on else (255, 172, 112)
    k = 190                                                                       # it leans to the right, away from the sun
    X_ = lambda u, v: 30 + u * 300 + v * k
    n = 3
    fs = ((0, .25), (.29, .71), (.75, 1.))
    for a, b in fs:
        for v0, v1, al in ((0, .60, 74), (.64, .96, 60)):
            q = c
            d.polygon([(X_(a, v0), 20 + v0 * 310), (X_(b, v0), 20 + v0 * 310), (X_(b, v1), 20 + v1 * 310), (X_(a, v1), 20 + v1 * 310)], fill=(*q, al))
    for j in range(10):                                                           # the coloured panes come last
        a, b = j / 10 + .008, (j + 1) / 10 - .008
        q = ((255, 120, 150), (255, 210, 110), (130, 225, 200), (255, 210, 110))[j % 4]
        d.polygon([(X_(a, .70), 20 + .70 * 310), (X_(b, .70), 20 + .70 * 310), (X_(b, .96), 20 + .96 * 310), (X_(a, .96), 20 + .96 * 310)], fill=(*q, 60))
    return im.filter(ImageFilter.GaussianBlur(5 if not on else 9))


# ================================================================================================= shell and window
def shell(K):
    r = ins.Room(K, wall=tiles('#fff4e4', .24, .24, '#e0b0a8', .16, .35, offset=0., vary=.10, band=(2.46, 2.70, '#dd7088')), upper=paint('#9cd2c2', .6, .22, .35),
                 dado='tile', dado_c='#de7a90', dado_y=179, trim='#fbeedc', rail='wood', rail_y=100, post='column')
    u0, u1, y0, y1 = 22, 150, 92, 166
    x0, x1, z0, z1 = r.hole(u0, u1, y0, y1)
    on = K.state == 'lights'
    view(midway_png(on), u0 - 8, u1 + 8, y0 - 6, y1 + 10, 1.5, 1.35 if on else 1.22)
    g = G('shop window')
    fm, W = enamel('#f8ecd8'), x1 - x0
    for a, b_, c, e in ((x0, x0 + .05, z0, z1), (x1 - .05, x1, z0, z1), (x0, x1, z1 - .05, z1)):
        g.box(a, b_, -.01, .30, c, e, fm)
    for a, b_ in ((x0 - .14, x0), (x1, x1 + .14)):
        g.box(a, b_, -.07, .01, z0 - .02, z1, fm)
        g.box(a + .04, b_ - .04, -.085, -.07, z0 + .06, z1 - .06, gold())
    g.box(x0 - .20, x1 + .20, -.10, .01, z1, z1 + .16, fm)
    g.box(x0 - .26, x1 + .26, -.16, .01, z1 + .16, z1 + .21, fm)
    g.box(x0 - .24, x1 + .24, -.42, .30, z0 - .07, z0, marble())
    for f in (.27, .73):                                                          # mullions, and a transom with coloured lights
        g.box(x0 + W * f - .03, x0 + W * f + .03, .10, .16, z0, z1, fm)
    zt = z1 - .62
    g.box(x0, x1, .09, .17, zt - .03, zt + .03, fm)
    for k, c in enumerate(('#ff8aa0', '#ffd070', '#8ae0c8', '#ffd070', '#ff8aa0', '#ffd070', '#8ae0c8', '#ffd070', '#ff8aa0', '#8ae0c8')):
        a = x0 + .05 + (W - .10) * k / 10
        g.quad(a + .015, a + (W - .10) / 10 - .015, zt + .03, z1 - .05, .135, glass(c, .06, .03, .05))
        if k:
            g.box(a - .012, a + .012, .12, .15, zt, z1 - .04, fm)
    g.build()
    p = G('pane noink flat')
    p.quad(x0, x1, z0, zt, .15, glass(refl=.05, dirt=.06))
    p.build()
    # half curtains, rose and cream, and a striped pelmet
    c = G('cafe curtains')
    rod = z0 + (zt - z0) * .43
    c.tube([(x0 + .02, .04, rod + .03), (x1 - .02, .04, rod + .03)], .014, brass(), 7)
    for a, b_ in ((x0 + .05, x0 + W * .24), (x1 - W * .24, x1 - .05)):
        c.sheet(lambda u, v, a=a, b_=b_: (a + (b_ - a) * u, .04 - .035 * math.sin(u * 30), z0 + .05 + (rod - z0 - .05) * v), 34, 3, cloth('#f2a0ac', '#fff4e6', .10))
    c.build()
    # on the sill: today's batch in twists, and a gull made of paper
    s = G('sill')
    rr = K.rng
    for k in range(3):
        a = x0 + .46 + k * .62
        s.box(a - .25, a + .25, -.36, -.06, z0, z0 + .02, flat('#d8c8b8', .4, .5, .5))
        for i in range(5):
            for j in range(2):
                q = ('#f07a94', '#fff0e0', '#8ad0bc', '#f4cc60', '#b890d0')[(i + j + k * 2) % 5]
                s.tube([(a - .19 + i * .095, -.28 + j * .13, z0 + .045), (a - .135 + i * .095, -.27 + j * .13, z0 + .045)], .026, flat(q, .3), 7)
    a = x1 - .74
    s.lathe([(.10, 0), (.14, .05), (.15, .26), (.12, .30), (.13, .32)], a, -.20, z0, glass('#e8f4f0', .15, .03, 0.), 18)
    for i in range(16):
        s.ball(a + rr.uniform(-.08, .08), -.20 + rr.uniform(-.07, .07), z0 + .05 + i * .013, .040, flat(('#ff7a9a', '#ffd060', '#8ae0c8', '#fff4e6')[i % 4], .25), 8)
    a = x1 - .28
    s.lathe([(.075, 0), (.095, .17), (.10, .17), (.10, .19), (.08, .19)], a, -.22, z0, enamel(MINT), 14)
    s.build()
    lf = G('geranium noink')
    lf.leaves(a, -.22, z0 + .17, .15, .20, leaf('#4a9a58', '#7ab85a'), 30, .07)
    for k in range(9):
        lf.ball(a + rr.uniform(-.12, .12), -.26 + rr.uniform(-.06, .04), z0 + .30 + rr.uniform(0, .12), .034, flat('#e8405a', .7), 7)
    lf.build()
    if not on:
        o = geo.light('AREA', ((x0 + x1) / 2 - 1.2, 1.2, z1 + .4), 330, '#ffb08a', 2.2, None, 1.4)
        geo.aim(o, ((x0 + x1) / 2 + .6, -3.4, 0))
    else:
        o = geo.light('AREA', ((x0 + x1) / 2, 1.1, z1 + .1), 190, '#ffc070', 2.4, None, 1.2)
        geo.aim(o, ((x0 + x1) / 2 + .2, -3.2, 0))
        for w in range(3):                                                        # three strings of bulbs just outside: they run
            with grab() as q:
                g = G('bulbs noink')
                for k in range(w, 21, 3):
                    t = (k + .5) / 21
                    g.ball(x0 + W * t, .55, Z(118, .55) - .34 * 4 * t * (1 - t) + .10, .042, emit(('#ffd078', '#ff96b0', '#a4f0dc')[k % 3 if k % 2 else 0], 6., 3.), 9)
                g.build()
            K.flicker(f'string{w}', (U(x0), U(x1), 112, 138), q, 'chase', step=w, steps=3, period=.9)
        g = G('cord noink')
        g.wire((x0 - .1, .56, Z(118, .55) + .14), (x1 + .1, .56, Z(118, .55) + .14), .34, .008, flat(INK), 20)
        g.build()
    geo.floor_card(beam_png(on), X(98), D(272), X(136), D(238) - D(306), .009, glow=.45 if on else .55, name='beam noink flat')
    K.glow(86, 128, 62, '#ffc890', .16)
    r.done()
    ins.floor(K, ins.boards('#f4e0d2', w=.52, worn=.25, gloss=.42, dark=.70, tone=.26), wear=.14, wear_c='#fff8ec')
    ins.doormat(K, words='WIPE BOTH.', c='#c87a6a')
    return r


def left(K):
    """under the window: pound boxes, sugar, and a sandal"""
    put(note((('MIND THE HOOKS.', BEBAS, 60, 38, DEEP), ('MIND THE FLOOR.', BEBAS, 60, 92, DEEP), ('MIND PEPPER.', BEBAS, 60, 146, '#2f7a72')), '#fff2dc', 250, 182, '#e8909e'), 161.5, 132, .56, .42, .02, glow=.2)
    d = D(212)
    g = G('pound boxes')
    r = K.rng
    x = X(34)
    for col, (n, w) in enumerate(((5, .46), (3, .46), (4, .46), (2, .46))):
        for k in range(n):
            a = x + col * .50 + r.uniform(-.02, .02)
            c = ('#f4a8b4', '#fdf2e0', '#a8dcc8')[(k + col) % 3]
            g.box(a, a + w, d + .02, d + .38, k * .135, k * .135 + .125, flat(c, .6))
            g.box(a + w * .44, a + w * .56, d + .012, d + .39, k * .135 - .001, k * .135 + .131, flat(DEEP, .5))
        for s in (-1, 1):
            g.ball(x + col * .50 + w / 2 + s * .05, d + .15, n * .135 + .02, .05, flat(DEEP, .5), 9, .03, .03)
    g.build()
    for col, k, t in ((0, 2, '1 LB'), (2, 1, '1 LB'), (1, 0, '1 LB'), (0, 4, 'BIRDIE. HANDS OFF.')):
        word(t, x + col * .50 + .11 if len(t) < 6 else x + .23, k * .135 + .062, .065, INK, d + .008, .15 if len(t) < 6 else .42)
    ins.sacks(K, 118, 216, n=3, words='SUGAR|100 LB', c='#f0e2d0')
    # the sandal
    d = D(219)
    x = X(160)
    g = G('sandal')
    g.lathe([(0, .004), (.30, .006), (.34, .0)], x, d, 0, flat('#f07a9c', .12, .7), 22)
    for k in range(5):
        a = k * 1.3
        g.lathe([(0, .008), (.09, .006), (.10, 0)], x + .30 * math.cos(a), d + .20 * math.sin(a), 0, flat('#f07a9c', .12, .7), 12)
    g.box(x - .13, x + .13, d - .06, d + .06, .02, .055, flat('#b87a40', .6))
    for q in (-.05, .06):
        g.tube([(x + q, d - .06, .05), (x + q, d - .03, .12), (x + q, d + .03, .12), (x + q, d + .06, .05)], .016, flat('#e8402f', .5), 6)
    for q in (-.10, .09, .02):
        g.tube([(x + q, d - .05, .035), (x + q * 1.8, d - .16, .004)], .012, flat('#f07a9c', .2, .7), 5)
    g.build()


# ================================================================================================= the shaft that has never been switched off
def shaft(K):
    d, y = -.95, 40
    z = Z(y, d)
    g = G('line shaft')
    g.tube([(X(-80), d, z), (X(700), d, z)], .040, steel(), 10)
    for u in (150, 330, 470, 620):                                                # hangers
        g.box(X(u) - .07, X(u) + .07, d - .06, d + .06, z - .10, z + .10, enamel('#c8485e', .3))
        g.box(X(u) - .04, X(u) + .04, d - .03, d + .03, z + .1, Z(-46, d), enamel('#c8485e', .3))
    g.build()
    wheels = []
    with grab() as o:
        for u, r_, c in ((258, .62, '#c8485e'), (188, .34, '#3f8a7c'), (536, .46, '#e0a83c')):
            q = G('pulley')
            m = enamel(c, .25)
            q.ring(0, 0, 0, r_ - .06, r_, -.09, .09, m, 30)
            q.lathe([(.09, -.12), (.09, .12)], 0, 0, 0, brass(), 14, 'y')
            for k in range(5):
                a = k * TAU / 5
                q.slab([(.07 * math.cos(a - .5), .07 * math.sin(a - .5)), ((r_ - .05) * math.cos(a - .07), (r_ - .05) * math.sin(a - .07)), ((r_ - .05) * math.cos(a + .07), (r_ - .05) * math.sin(a + .07)), (.07 * math.cos(a + .5), .07 * math.sin(a + .5))], -.03, .03, m)
            wheels += q.build([(X(u), d - .15, z)])

    for i, e in enumerate(wheels):
        def pose(k, e=e, f=(1, -1, 1)[i]):
            e.rotation_euler = (0, f * max(k, 0) * TAU / 5 / 6, 0)
        K.anim(f'pulley{i}', geo.bounds([e], 2.), 6, (10, 14, 9)[i], pose)
    return z, d - .15


def machine(K, zs, ds):
    """the arms: two of them wind a rope of taffy over a hook, for ever"""
    u, z, d, s = 278, 1.62, -.86, 1.78
    x = X(u)
    g = G('puller')
    body, cr = enamel('#7fc4b2', .2), enamel(CREAM)
    g.box(x - .86, x + .86, d + .04, d + .72, .0, .10, black_())
    g.box(x - .82, x + .82, d + .06, d + .70, .10, .72, body)
    g.prism([(d + .06, .72), (d + .70, .72), (d + .60, .84), (d + .18, .84)], x - .80, x + .80, body)
    g.box(x - .70, x + .70, d + .20, d + .56, .84, z + .74, cr)
    for a, b, r_ in ((x - .70, x + .70, .0),):
        g.lathe([(0, 0), (.695, 0), (.695, .34), (0, .34)], x, d + .206, z + .74, cr, 40, 'y')
        g.lathe([(0, 0), (.60, 0), (.60, .02)], x, d + .190, z + .738, enamel('#1f6a70', .1), 40, 'y')
        g.ring(x, 0, z + .74, .60, .66, d + .180, d + .20, gold(), 36, 0, math.pi)
    g.box(x - .60, x + .60, d + .186, d + .20, .94, z + .74, enamel('#1f6a70', .1))
    g.ring(x, 0, z, .56, .60, d + .170, d + .186, gold(), 40)
    g.lathe([(0, .01), (.13, .0), (.15, .06), (.15, .12)], x, d + .05, z, brass(), 20, 'y')
    for s_ in (-1, 1):
        for q in (.98, z + .66):
            g.ball(x + s_ * .53, d + .18, q, .030, brass(), 8)
        for q in (.18, .64):
            g.ball(x + s_ * .74, d + .05, q, .028, brass(), 8)
    fx = x - .98                                                                  # the wheel the belt runs on: at the left
    g.tube([(fx - .05, d + .30, z - .42), (x - .6, d + .30, z - .42)], .05, steel(), 9)
    g.build()
    with grab() as o:                                                             # flywheel, turns with the shaft
        q = G('flywheel')
        q.ring(0, 0, 0, .33, .40, -.06, .06, enamel('#c8485e', .25), 32)
        q.lathe([(.07, -.09), (.07, .08)], 0, 0, 0, brass(), 12, 'y')
        for k in range(5):
            a = k * TAU / 5
            q.tube([(.05 * math.cos(a), 0, .05 * math.sin(a)), (.35 * math.cos(a), 0, .35 * math.sin(a))], .030, enamel('#c8485e', .25), 7)
        f = q.build([(fx, d + .12, z - .42)])
    K.anim('flywheel', geo.bounds(f, 2.), 6, 12, lambda k: setattr(f[0], 'rotation_euler', (0, max(k, 0) * TAU / 5 / 6, 0)))
    b = G('belt')                                                                 # crossed once, as it should be
    lt = flat('#7a4a34', .8)
    for s_ in (-1, 1):
        p = [(X(258) + s_ * .61, ds, zs), (fx + s_ * .39, d + .10, z - .42)]
        b.tube(p, .035, lt, 5)
    b.build()
    fr, N = [], 12
    hx, hz = x, z + .42 * s
    for i in range(N):
        t = TAU * i / N
        with grab() as o:
            g = G('taffy')
            P = []
            for k, (q, r_) in enumerate(((t, .31), (-t + 2.2, .22))):
                p = (x + r_ * s * math.cos(q), d - .06 - .12 * k, z + r_ * s * math.sin(q))
                g.tube([(x, p[1] + .06, z), (p[0], p[1] + .06, p[2])], [.075, .050], enamel('#f0c04c', .1), 9)
                g.tube([(p[0], d + .08, p[2]), (p[0], d - .30, p[2])], .036, chrome(), 9)
                g.ball(p[0], d - .30, p[2], .044, chrome(), 9)
                P.append(p)
            g.tube([(hx, d + .22, hz), (hx, d - .30, hz)], .036, chrome(), 9)
            g.ball(hx, d - .30, hz, .044, chrome(), 9)
            q = []
            for A, B in (((hx, 0, hz + .04), P[0]), (P[0], P[1]), (P[1], (hx, 0, hz + .04))):
                for k in range(9):
                    e = k / 9
                    q.append((A[0] + (B[0] - A[0]) * e, d - .20, A[2] + (B[2] - A[2]) * e - .10 * s * math.sin(math.pi * e)))
            q.append(q[0])
            for off, r_ in ((0., .085), (.10, .060)):
                pts = [(a + off * .6, b_ + (.02 if off else 0), c - off) for a, b_, c in q]
                twist(g, pts, r_, (lum('#f8a0b4'), lum('#fff0e6'), lum('#ee6e8e')), 3.0 + i / N * 0, 7)
            g.build()
        fr.append(o)

    def pose(i):
        for k, o in enumerate(fr):
            for e in o:
                e.hide_render = k != max(i, 0)
    y = SY(z, d - .2)
    K.anim('taffy_arms', (u - 24, u + 24, y - 27, y + 24), N, 9, pose)
    geo.card(note((('DO NOT', SLAB, 60, 42, '#c8304e'), ('SHAKE HANDS.', SLAB, 60, 108, DEEP)), '#fff6e4', 440, 150, DEEP), x, .42, 1.32, .45, y=d + .042, glow=.25, name='card sharp')
    K.glow(278, 160, 34, '#ffd8c0', .10)


def lum(c, k=.24):
    return fa.lum(c, k, .30)


def black_():
    return paint('#4a2a3a', .5, .2, .3)


# ================================================================================================= x 168..240: the stove and the recipe
def stove(K):
    d, z = -1.12, .84
    a, b = X(171), X(236)
    g = G('stove')
    m, cr = enamel('#ee9eac'), enamel(CREAM)
    g.box(a + .05, b - .05, d + .08, -.05, 0, .10, black_())
    g.box(a, b, d, -.04, .10, z - .06, m)
    g.box(a - .03, b + .03, d - .04, -.03, z - .06, z, enamel('#5a4450', .2))
    g.box(a, b, -.09, -.02, z, z + .34, m)
    g.box(a - .02, b + .02, -.20, -.02, z + .34, z + .37, cr)
    w = (b - a) / 2
    for k in range(2):
        e, f = a + .08 + k * (w - .02), a + w - .06 + k * (w - .02)
        g.box(e, f, d - .035, d, .18, .56, cr)
        g.box(e + .06, f - .06, d - .085, d - .065, .50, .525, brass())
        for q in (e + .09, f - .09):
            g.box(q - .012, q + .012, d - .085, d - .03, .50, .525, brass())
    for k in range(5):
        g.lathe([(.040, 0), (.040, -.045), (0, -.05)], a + .20 + k * (b - a - .40) / 4, d, .67, enamel(('#c8485e', MINT)[k == 2]), 12, 'y')
    g.build()
    # two copper kettles, round-bottomed, big enough for a cousin
    dd = d + .52
    for i, (u, r_, h) in enumerate(((187, .42, .40), (219, .47, .46))):
        x = X(u)
        g = G('kettle')
        c = metal('#d8804a', .24, 0., .25, .60)
        zz = z + .12
        g.lathe([(r_ * .72, 0), (r_ * .78, .0), (r_ * .78, .12), (r_ * .72, .12)], x, dd, z, iron(), 24)
        g.lathe([(0, .0), (r_ * .45, .015), (r_ * .78, .10), (r_ * .97, .26), (r_, h), (r_ + .035, h + .01), (r_ + .035, h + .035), (r_ - .02, h + .035), (r_ - .05, h - .08)], x, dd, zz, c, 34)
        g.lathe([(0, h - .055), (r_ - .04, h - .06)], x, dd, zz, lum(('#f4909c', '#f8d070')[i], .35), 30)
        for s in (-1, 1):
            g.tube([(x + s * r_ * .98, dd, zz + h * .82), (x + s * (r_ + .13), dd - .02, zz + h * .84), (x + s * (r_ + .13), dd - .02, zz + h * .60), (x + s * r_ * .97, dd, zz + h * .58)], .022, brass(), 7)
        if i == 0:                                                                # a paddle; a thermometer with a face
            g.tube([(x + .05, dd - .05, zz + h - .1), (x + .30, dd - .14, zz + h + .74)], .022, wood('#d8a868', along='z'), 7)
        else:
            g.tube([(x - .12, dd - .22, zz + h - .1), (x - .16, dd - .30, zz + h + .34)], .016, brass(), 6)
            g.lathe([(0, -.03), (.085, -.03), (.095, 0), (.095, .03)], x - .165, dd - .30, zz + h + .40, brass(), 18, 'y')
            g.lathe([(0, -.034), (.075, -.034)], x - .165, dd - .30, zz + h + .40, flat('#fffaf0'), 16, 'y')
            g.tube([(x - .165, dd - .338, zz + h + .40), (x - .125, dd - .338, zz + h + .44)], .008, flat('#c8302a'), 4)
        g.build()
        sets = []
        for k in range(4):                                                        # it bubbles
            r = random.Random(i * 40 + k)
            with grab() as o:
                q = G('bubbles noink')
                for j in range(9):
                    t, e = r.uniform(0, TAU), r.uniform(.05, r_ - .13)
                    q.ball(x + e * math.cos(t), dd + e * math.sin(t), zz + h - .05, r.uniform(.03, .065), lum(('#ffb4bc', '#ffe49a')[i], .5), 9)
                q.build()
            sets.append(o)
        flames = [flame(x, dd, z + .02, r_ * .62, k + i * 7) for k in range(4)]

        def pose(k, S=sets, F=flames):
            for j in range(4):
                for t in S[j] + F[j]:
                    t.hide_render = j != max(k, 0) % 4
        K.anim(f'kettle{i}', (u - 14, u + 14, SY(zz + h + .06, dd) - 5, SY(z, d + .1) + 1), 4, (7, 8)[i], pose)
        K.add_ambient('steam', u, SY(zz + h + .12, dd))
    geo.light('AREA', (X(203), d + .2, z + .10), 16, '#ffa060', 1.6, (math.radians(90), 0, 0), .1)
    K.glow(203, 176, 34, '#ffb080', .18, 'flame')
    # the recipe
    put(note((('THE RECIPE', SHRIK, 58, 44, DEEP), ('SUGAR', BEBAS, 62, 106, INK), ('SALT WATER', BEBAS, 62, 160, INK), ("DON'T TELL TUCK", BEBAS, 62, 214, INK), ("DON'T STOP", BEBAS, 72, 276, DEEP)), '#fff4de', 330, 324, '#e8909e'), 198, 123, 1.04, 1.02, .03, glow=.24)
    g = G('recipe frame')
    x, zz = X(198), Z(123, -.03)
    for a_, b_, c_, e_ in ((-.57, .57, .51, .57), (-.57, .57, -.57, -.51), (-.57, -.51, -.57, .57), (.51, .57, -.57, .57)):
        g.box(x + a_, x + b_, -.05, 0, zz + c_, zz + e_, enamel('#7fc4b2', .2))
    # copper moulds in a row: a fish, a star, a moon, the walrus
    g.build()
    g = G('paddles')                                                              # three generations of them
    wd = wood('#d8a868', along='z')
    for k, u in enumerate((221, 227.5, 234)):
        xx, q, l = X(u), Z(106), (.95, .80, .62)[k]
        g.tube([(xx, -.05, q), (xx, -.05, q - l)], [.018, .024], wd, 7)
        g.slab([(xx - .075, q - l - .30), (xx + .075, q - l - .30), (xx + .085, q - l - .08), (xx + .03, q - l + .03), (xx - .03, q - l + .03), (xx - .085, q - l - .08)], -.07, -.035, wood(('#b8804a', '#d8a868', '#ecc890')[k], along='z'))
        g.ball(xx, -.05, q + .02, .030, brass(), 8)
    g.build()


def flame(x, y, z, r_, seed):
    from kit import shopfit as sf
    return sf._flames(x, y, z, r_, .55, 9, seed, ('#5a9aff', '#ffb860'))


# ================================================================================================= x 318..482: the organ
JARS = (('LEMON', '#ffcf3a', '#fff0a0', .66, 1.28, .97), ('CLOVE', '#b8443a', '#f4d8c0', .64, 1.04, .94), ('SEA|SALT', '#7cc4dc', '#ffffff', .68, 1.18, .97), ('REGRET', '#6a4a8a', '#c8b0dc', .68, 1.04, .10), ('MORE|LEMON', '#ffcf3a', '#fff0a0', .78, 1.38, .99))


def organ(K):
    r = K.rng
    x0, x1, xc = X(318), X(482), X(400)
    cr, rs, gd = enamel(CREAM), enamel(ROSE), gold()
    d = -.62
    z0 = Z(190, d - .1)
    g = G('organ case')
    # plinth with keys, back, side towers
    g.box(x0, x1, d - .24, 0, 0, z0 - .10, rs)
    g.box(x0 - .06, x1 + .06, d - .30, 0, 0, .08, black_())
    g.box(x0 - .05, x1 + .05, d - .36, 0, z0 - .05, z0, cr)
    n = 46
    for k in range(n):
        a, b = x0 + .42 + (x1 - x0 - .84) * k / n, x0 + .42 + (x1 - x0 - .84) * (k + 1) / n
        g.box(a + .006, b - .006, d - .34, d - .22, z0 - .12, z0 - .055, flat('#fff8ec', .3))
        if k % 7 in (0, 1, 3, 4, 5):
            g.box(b - .028, b + .028, d - .345, d - .30, z0 - .100, z0 - .054, flat('#3a1c2c', .3))
    zt = Z(100, -.30)
    g.box(x0 + .20, x1 - .20, -.10, -.04, z0, zt, enamel('#f6c8c4', .1))
    for s in (-1, 1):
        xs = xc + s * (x1 - x0) / 2
        a, b = sorted((xs, xs - s * .30))
        g.box(a, b, d - .10, 0, z0, zt + .30, cr)
        g.box(a + .06, b - .06, d - .115, d - .10, z0 + .12, zt - .06, rs)
        xm = (a + b) / 2
        g.tube([(xm + .085 * math.sin(k * .55), d - .16, z0 + .10 + (zt - z0 - .2) * k / 34) for k in range(35)], .028, gd, 7)      # a gold vine
        for k in range(6):
            q = z0 + .25 + k * (zt - z0 - .35) / 6
            g.ball(xm - .05 * (-1) ** k, d - .15, q, .045, enamel(('#d8485e', MINT)[k % 2]), 9)
        g.box(a - .05, b + .05, d - .16, 0, zt + .30, zt + .38, gd)
        g.lathe([(.12, 0), (.16, .04), (.08, .12), (.14, .26), (.10, .40), (.02, .50), (0, .52)], xm, d * .5, zt + .38, gd, 18)
    # the crest: a scalloped gable with rays
    xw = (x1 - x0) / 2 - .28
    prof = [(-xw, 0), (xw, 0)] + [(xw * math.cos(math.pi * k / 30) * (1 + .03 * abs(math.sin(k * 1.57))), .06 + 1.18 * math.sin(math.pi * k / 30) * (1 + .05 * abs(math.sin(k * 1.57)))) for k in range(31)]
    zc = Z(100, -.30) + .32
    g.slab([(xc + a, zc + b) for a, b in prof], -.30, -.10, cr)
    g.tube([(xc + a, -.31, zc + b) for a, b in prof[2:]], .050, gd, 8)
    g.slab([(xc + a * .90, zc + .04 + b * .86) for a, b in prof], -.315, -.30, enamel('#54193a', .1))
    for k in range(13):
        a = math.pi * (k + .5) / 13
        q = lambda e, w: (xc + e * xw * .84 * math.cos(a + w), zc + .10 + e * 1.0 * math.sin(a + w))
        g.poly([(*[q(.34, -.05)[0]], -.322, q(.34, -.05)[1]), (q(.92, -.075)[0], -.322, q(.92, -.075)[1]), (q(.92, .075)[0], -.322, q(.92, .075)[1]), (q(.34, .05)[0], -.322, q(.34, .05)[1])], enamel(('#7c2850', '#8e3a5c')[k % 2]))
    g.build()
    # the sign behind the counter
    s_ = fa.hand((('NO CREDIT.', 1.25), ('NOT EVEN FAMILY.', .9), ('ESPECIALLY FAMILY.', .9)), 760, 236, '#fff4dc', '#8a1f3c', '#2c4a78', 3, None)
    ys = 112
    z = Z(ys, -.36)
    g = G('sign frame')
    g.box(xc - 1.96, xc + 1.96, -.36, -.28, z - .47, z + .47, gd)
    g.build()
    geo.card(s_, xc, z, 3.80, .84, y=-.368, glow=.42, name='card sharp')
    geo.light('AREA', (xc, -1.0, z + .62), 34, '#ffe0c0', 3.4, (math.radians(38), 0, 0), .10).visible_glossy = False
    ropes(K)
    # the pipes
    tot = sum(j[3] * 2 for j in JARS) * .5 + 0
    span = (x1 - x0 - .60)
    gap = (span - sum(j[3] for j in JARS)) / 6
    x = x0 + .30
    dj = d + .06
    for i, (t, c, c2, w, h, full) in enumerate(JARS):
        x += gap
        cx, q = x + w / 2, w / 2
        g = G('sticks')
        r2 = random.Random(i + 3)
        m = (lum(c, .34), lum(c2, .34))
        hh = (h - .12) * full
        for k in range(26 if full > .3 else 5):                                   # sticks of taffy, stood up like pipes in a pipe
            a = r2.uniform(0, TAU)
            e = (q - .07) * math.sqrt(r2.uniform(.25, 1)) if full > .3 else r2.uniform(.02, q - .1)
            px, py = cx + e * math.cos(a), dj + e * math.sin(a) * .9
            if full > .3:
                k_ = 5
                hz = hh * r2.uniform(.86, 1.)
                for s in range(k_):
                    g.tube([(px, py, z0 + .03 + hz * s / k_), (px, py, z0 + .03 + hz * (s + 1) / k_)], .042, m[(s + k) % 2], 6)
            else:
                g.tube([(px - .14, py, z0 + .05 + k * .02), (px + .12, py + .03, z0 + .06 + k * .025)], .036, m[k % 2], 6)
        g.build()
        g = G('jar')
        g.lathe([(q - .02, 0), (q, .02), (q, h - .14), (q * .90, h - .04), (q * .78, h)], cx, dj, z0 + .004, glass('#e6f6f6', .13, .03, .02 if full > .3 else .1), 30)
        for a_, w_ in ((-2.25, .055), (-2.02, .02), (-.95, .03)):                  # light runs down the glass
            g.tube([(cx + (q + .004) * math.cos(a_), dj + (q + .004) * math.sin(a_), z0 + .12), (cx + (q + .004) * math.cos(a_), dj + (q + .004) * math.sin(a_), z0 + h - .18)], w_ * .4, emit('#ffffff', .9, .95), 5)
        g.lathe([(q * .90, h - .05), (q * .92, h - .03), (q * .90, h - .01)], cx, dj, z0 + .004, brass(), 28)
        g.lathe([(q + .02, 0), (q + .03, .02), (q + .02, .05)], cx, dj, z0 + .004, brass(), 28)
        g.lathe([(q * .80, 0), (q * .86, .02), (q * .84, .07), (q * .5, .14), (.04, .17), (.03, .20)], cx, dj, z0 + h, brass(), 26)
        g.ball(cx, dj, z0 + h + .235, .052, enamel(c if i != 2 else '#4a90b0'), 11)
        g.build()
        ls = t.split('|')
        zl = z0 + .50 if full > .3 else z0 + .50
        geo.card(note(tuple((l, SLAB, 80 if len(ls) == 1 else 66, 50 if len(ls) == 1 else 44 + k * 66, '#8a1f3c' if t != 'REGRET' else '#3a2a5a') for k, l in enumerate(ls)), '#fff8e6', 240, 100 if len(ls) == 1 else 154, '#e0a83c'),
                 cx, zl, min(w * .94, .66), min(w * .94, .66) * (.417 if len(ls) == 1 else .642), y=dj - q - .012, glow=.34, name='card sharp')
        if t == 'REGRET':
            geo.card(note((('BACK ON', MARK, 40, 26, INK), ('MONDAY', MARK, 40, 66, INK)), '#f8e070', 150, 92), cx + .03, zl - .24, .26, .16, y=dj - q - .016, rot=-.08, glow=.25, name='card sharp')
        x += w
    # thin pipes between them, full of pearls
    g = G('pearls')
    x = x0 + .30 + gap / 2
    ws = [0] + [j[3] for j in JARS]
    for k in range(6):
        x += (ws[k] + gap) if k else 0
        h = (1.42, 1.22, 1.20, 1.20, 1.24, 1.46)[k]
        for s in range(int(h / .062)):
            g.ball(x, dj + .28, z0 + .05 + s * .062, .034, lum(('#ff7a9a', '#fff4e6', '#8ae0c8', '#ffd060', '#b890d8')[(s * 2 + k) % 5], .2), 7)
        g.lathe([(.045, 0), (.045, h), (.06, h), (.06, h + .05), (.02, h + .09), (0, h + .09)], x, dj + .28, z0, glass('#f0f8f8', .1, .03, 0.), 10)
        g.lathe([(.06, h - .01), (.065, h + .05), (.02, h + .10), (0, h + .10)], x, dj + .28, z0, brass(), 10)
    g.build()
    geo.light('AREA', (xc, -1.7, Z(140, -1.2)), 90, '#ffeedd', 4.6, (math.radians(75), 0, 0), .4).visible_glossy = False
    K.glow(400, 168, 60, '#ffdcc0', .11)
    neon(K, xc, zc)
    bandmaster(K, xc, zc)


def neon(K, xc, zc):
    """the pink line: what the whole room is about"""
    with grab() as o:
        for t, z, h, w in (('Pull yourself', zc + .73, .36, 2.30), ('together', zc + .32, .36, 1.62)):
            text(t, xc, z, h, emit('#ff6aa4', 5., 3.4), PAC, y=-.42, ext=.012, bev=.0, width=w, name='neon sharp')
        geo.light('AREA', (xc, -.75, zc + .28), 26, '#ff6aa0', 2.6, (math.radians(-90), 0, 0), .5)
    u, y = 400, SY(zc + .52, -.42)
    K.flicker('neon', (354, 446, y - 15, y + 15), o, 'buzz', every=[5, 14])
    K.glow(u, y, 44, '#ff6aa0', .16, link='neon')


def bandmaster(K, xc, zc):
    zz = zc + 1.24
    y = -.24
    g = G('podium')
    g.box(xc - .34, xc + .34, y - .22, y + .16, zz - .10, zz, gold())
    g.build()
    with grab() as o:
        g = G('bandmaster')
        pa._walrus(g, xc, y, zz, .74, tusks=(0, 0), monocle=False)
        g.tube([(xc + .24, y - .10, zz + .30), (xc + .52, y - .16, zz + .66)], .014, flat('#fffaf0', .4), 5)
        for k in range(3):                                                        # gold braid
            g.tube([(xc - .12, y - .20, zz + .17 + k * .055), (xc, y - .23, zz + .16 + k * .055), (xc + .12, y - .20, zz + .17 + k * .055)], .010, gold(), 5)
        g.build()
    K.sprite('bandmaster', 'sway', U(xc), SY(zz, y), o, amp=5., speed=1.6)


def ropes(K):
    """taffy on hooks, y 130 to 150: it has to rest somewhere"""
    d = -1.02
    z = Z(128, d)
    g = G('hook rail')
    g.tube([(X(320), d, z), (X(480), d, z)], .024, brass(), 9)
    for u in (321, 479):
        g.tube([(X(u), d, z), (X(u), -.10, z + .10)], .022, brass(), 7)
        g.ball(X(u), d, z, .045, brass(), 9)
    cols = (('#f8a0b4', '#fff2e6'), ('#ffd860', '#fff6d0'), ('#8ad8c4', '#ffffff'), ('#e85a7a', '#ffc0cc', '#fff2e6'), ('#b890d8', '#f4e8ff'), ('#f09a50', '#fff0d8'))
    n = 13
    sw = {}
    for k in range(n):
        x = X(327) + k * (X(473) - X(327)) / (n - 1)
        ln, w = (.56, .74, .62, .80, .50, .70, .84, .58, .72, .52, .78, .60, .70)[k] * .80, (.10, .13, .11, .12, .10)[k % 5]
        pts = []
        for t in range(19):                                                       # one long loop over the hook
            a = TAU * t / 18 + math.pi / 2
            pts.append((x + w * math.cos(a) * (1 - .35 * math.sin(a)), d - .07, z - .06 - ln / 2 + ln / 2 * math.sin(a)))
        c = [lum(q, .16) for q in cols[(k * 5 + k // 4) % 6]]
        h = sw.setdefault(k, None) if k in (2, 6, 10) else g
        if h is None:
            with grab() as o:
                q = G('rope loose')
                q.tube([(x, d, z), (x, d - .06, z - .02), (x, d - .10, z - .09), (x, d - .06, z - .13)], .012, chrome(), 5)
                twist(q, pts, .062, c, 5.)
                q.build()
            K.sprite(f'rope{k}', 'sway', U(x), SY(z, d), o, amp=(2.4, 3.2, 2.8)[k // 4], speed=(.8, .65, .95)[k // 4])
        else:
            g.tube([(x, d, z), (x, d - .06, z - .02), (x, d - .10, z - .09), (x, d - .06, z - .13)], .012, chrome(), 5)
            twist(g, pts, .062, c, 5.)
    g.build()


# ================================================================================================= x 486..640: the children
def chart(K):
    """where the cousins were measured"""
    x = X(492)
    g = G('height post')
    g.box(x - .17, x + .17, -.06, 0, .17, Z(118), wood('#e8c898', rough=.5, along='z'))
    m = flat('#7a4a5a', .8)
    for k in range(26):
        z = .30 + k * .10
        if z < Z(119):
            g.box(x - .17, x - (.10 if k % 5 == 0 else .13), -.064, -.060, z, z + .012, m)
    g.build()
    for t, z, c in (('PEPPER 4', 1.02, DEEP), ('PEPPER 9', 1.34, DEEP), ('THE TWINS', 1.50, '#2f7a72'), ('BIRDIE, 80', 1.63, '#2c4a78'), ('WALRUS', .80, '#5a6a9a'), ('TUCK (HAT)', 2.12, INK), ('TUCK', 1.90, INK)):
        word(t, x + .03, z, .105, c, -.066, .26, MARK)


def photographs(K):
    """exactly forty"""
    big = (540, 150.5)
    put(two_png(), big[0], big[1], .78, .78, .034, rot=.02, glow=.28)
    g = G('pins')
    g.ball(X(540), -.05, Z(150.5, -.03) + .36, .026, flat('#e8302c', .3), 8)
    put(note((('THEY OWE ME', MARK, 60, 36, '#8a1f3c'), ('FOR ELEVEN RIDES.', MARK, 60, 94, '#8a1f3c')), '#fff0b8', 380, 130), 540, 168.5, 1.10, .36, .036, rot=-.02, glow=.26)
    booth = K.state == 'a4_booth_done'
    if booth:
        put(strip_png(), 560.4, 152.5, .29, 1.06, .036, rot=-.04, glow=.30)
        put(note((('TWELVE.', MARK, 70, 40, '#2c4a78'),), '#ffffff', 210, 80), 565.5, 170, .46, .175, .040, rot=.05, glow=.3)
        g.ball(X(560), -.055, Z(152.5, -.03) + .50, .026, flat('#3a7ac8', .3), 8)
    else:                                                                         # a space somebody has kept free, with the pin already in it
        g.ball(X(560), -.03, Z(152.5, -.03) + .50, .026, flat('#3a7ac8', .3), 8)
        put(note((('KEEP', MARK, 50, 30, '#2c4a78'), ('FREE', MARK, 50, 76, '#2c4a78')), '#ffffff', 130, 104), 560, 145, .27, .215, .024, rot=.06, glow=.2)
    cells = []
    for j in range(5):
        for i in range(12):
            u, y = 504.5 + i * 11.65, 131.5 + j * 10.7
            if 522 < u < 575 and j > 0:
                continue
            cells.append((i, j, u, y))
    r = random.Random(11)
    drop = {(11, 4)}
    cells = [c for c in cells if (c[0], c[1]) not in drop]
    while len(cells) > 39:
        cells.pop(r.randrange(len(cells)))
    assert len(cells) == 39, len(cells)
    for k, (i, j, u, y) in enumerate(cells):
        q = r.uniform(.90, 1.06)
        put(kid_png(k), u + r.uniform(-.9, .9), y + r.uniform(-.5, .5), .332 * q, .367 * q, .016 + .005 * ((i + j) % 2) + .002 * (k % 2), rot=r.uniform(-.10, .10), glow=.16)
    # one string of small lamps that never needed a holiday
    g.build()
    hands(K)
    geo.light('AREA', (X(570), -1.5, Z(108, -1.5)), 60, '#ffe0c0', 4.0, (math.radians(40), 0, 0), .2).visible_glossy = False
    K.glow(540, 150, 24, '#ffe8c0', .13)


@art2d.cached
def hand_png(i=0, c='#c83a6a', w=90, h=100):
    im = Image.new('RGBA', (w, h))
    d = ImageDraw.Draw(im)
    q = (*_rgb(c), 190)
    d.ellipse((22, 42, 68, 92), fill=q)
    for k, (a, l) in enumerate(((-.62, 34), (-.24, 42), (.06, 44), (.36, 38))):
        x, y = 45 + 16 * math.sin(a * 1.2), 52
        d.line((x, y, x + l * math.sin(a), y - l * math.cos(a)), fill=q, width=12)
        d.ellipse((x + l * math.sin(a) - 7, y - l * math.cos(a) - 7, x + l * math.sin(a) + 7, y - l * math.cos(a) + 7), fill=q)
    d.line((64, 66, 82, 50), fill=q, width=12)
    r = random.Random(i)
    for k in range(9):
        x, y = r.uniform(10, 80), r.uniform(10, 90)
        d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(0, 0, 0, 0))
    return im


def hands(K):
    r = random.Random(21)
    for k in range(13):
        u, z = 505 + k * 10.2 + r.uniform(-3, 3), r.uniform(.30, .80)
        geo.card(hand_png(k % 4, ('#fff0e4', '#a82c52', '#fff0e4', '#8a2444')[k % 4]), X(u), z, .20, .22, y=-.034, rot=r.uniform(-.6, .6), flip=bool(k % 2), name='hand noink flat')


def walruses(K):
    y = 115
    z = Z(y)
    g = G('walrus shelf')
    a, b = X(500), X(634)
    g.box(a, b, -.50, 0, z - .05, z, enamel(CREAM))
    g.box(a, b, -.515, -.50, z - .12, z + .01, enamel(ROSE))
    for k in range(int((b - a) / .20)):
        g.lathe([(0, -.012), (.055, -.010), (.055, 0)], a + .10 + k * .20, -.515, z - .055, enamel(CREAM), 10, 'y')
    for u in (506, 567, 628):
        g.prism([(-.44, z - .05), (0, z - .05), (0, z - .34)], X(u) - .02, X(u) + .02, gold())
    g.build()
    P = ((508, .56, .2), (525, .70, -.1), (541, .46, .0), (556, .62, .25), (575, .78, 0.), (593, .52, -.2), (606, .40, .1), (621, .66, -.25))
    g = G('plush')
    for i, (u, s, t) in enumerate(P):
        if i in (2, 6):
            continue
        v = len(g.v)
        pa._walrus(g, X(u), -.27, z, s, tusks=(0, 0), monocle=False)
        g.turn(t, X(u), -.27, v)
        if i == 4:                                                                # he has had some
            for k in range(6):
                q = random.Random(k)
                g.ball(X(u) + q.uniform(-.13, .13) * s, -.27 - .27 * s, z + (.66 + q.uniform(-.05, .05)) * s, .035 * s, lum('#ff6a96'), 8)
            g.tube([(X(u) + .33 * s, -.40, z + .34 * s), (X(u) + .36 * s, -.42, z + .66 * s)], .016, flat('#fff0d8'), 5)
            g.tube([(X(u) + .355 * s, -.42, z + .56 * s), (X(u) + .37 * s, -.42, z + .82 * s)], .05, lum('#ff6a96'), 8)
    g.build()
    for i in (2, 6):                                                              # two small ones cannot sit still
        u, s, t = P[i]
        with grab() as o:
            g = G('plush small')
            pa._walrus(g, X(u), -.30, z, s, tusks=(0, 0), monocle=False)
            g.build()
        K.sprite(f'walrus{i}', 'sway', u, SY(z, -.30), o, amp=(4.5, 6.)[i == 6], speed=(1.0, 1.35)[i == 6])
    geo.card(note((('THEY LISTEN.', MARK, 56, 38, '#2c4a78'),), '#fff6dc', 260, 76), X(567), z - .085, .62, .175, y=-.535, rot=.01, glow=.3, name='card sharp')


def camera(K):
    """the box camera that took all of them; the bird still comes out"""
    x, d = X(620), D(226)
    g = G('camera')
    wd = wood('#8a4a34', rough=.4)
    for a, b in ((-.30, -.05), (.30, -.05), (.02, .42)):
        g.tube([(x, d + .30, 1.08), (x + a, d + .30 + b, 0)], .024, wood('#c89a5a', along='z'), 7)
    g.box(x - .22, x + .22, d + .12, d + .50, 1.08, 1.50, wd)
    g.box(x - .17, x + .17, d + .02, d + .12, 1.12, 1.46, flat('#3a1c28', .8))
    g.box(x - .19, x + .19, d - .02, d + .02, 1.10, 1.48, wd)
    g.lathe([(0, -.05), (.05, -.06), (.085, -.10), (.10, -.10), (.10, 0)], x, d - .02, 1.29, brass(), 20, 'y')
    g.lathe([(0, -.075), (.062, -.080)], x, d - .02, 1.29, flat('#101828', .05, .9), 16, 'y')
    g.box(x - .235, x + .235, d + .22, d + .54, 1.495, 1.525, cloth('#4a2c50'))
    for s in (-1, 1):
        g.box(x + s * .235 - .012, x + s * .235 + .012, d + .22, d + .54, 1.02, 1.525, cloth('#4a2c50'))
    g.wire((x + .22, d + .1, 1.3), (x + .44, d + .05, .78), .10, .008, flat('#a83048'), 10)
    g.ball(x + .44, d + .05, .74, .05, flat('#d8485e', .4), 10, .065)
    g.build()
    with grab() as o:                                                             # flash pan
        q = G('flash noink')
        q.box(x - .46, x - .22, d + .10, d + .16, 1.66, 1.70, emit('#fff6e0', 9., 4.))
        q.build()
        geo.light('POINT', (x - .34, d - .05, 1.76), 26, '#fff0e0', .12)
    g = G('flash pan')
    g.box(x - .48, x - .20, d + .09, d + .17, 1.635, 1.66, steel())
    g.tube([(x - .34, d + .13, 1.64), (x - .34, d + .13, 1.40), (x - .20, d + .2, 1.36)], .014, steel(), 6)
    g.build()
    geo.card(note((('SAY', MARK, 44, 26, DEEP), ('LEMON', MARK, 44, 70, DEEP)), '#fff6dc', 140, 96), x, .92, .34, .23, y=d + .02, rot=.05, glow=.24, name='card sharp')
    return o


def bench(K):
    """a low one: people of four"""
    d = D(212)
    g = G('low bench')
    a, b = X(503), X(562)
    g.box(a, b, d, d + .34, .30, .35, enamel(MINT, .3))
    for x in (a + .14, b - .14):
        g.box(x - .03, x + .03, d + .04, d + .30, 0, .30, enamel(MINT, .3))
    g.box(a + .1, b - .1, d + .02, d + .04, .22, .30, enamel(MINT, .3))
    for k, (x, c) in enumerate(((a + .34, '#e8402f'), (a + .47, '#e8402f'))):     # small rubber boots, waiting
        g.box(x - .04, x + .04, d - .10, d + .08, .0, .05, flat(c, .3))
        g.lathe([(.040, 0), (.045, .16), (.038, .16)], x, d + .04, .03, flat(c, .3), 10)
    x = b - .34                                                                   # a bucket and spade
    g.lathe([(.08, 0), (.115, .20), (.12, .20), (.12, .215), (.10, .21), (.075, .02)], x, d + .16, .35, enamel('#3a88b8', .1), 18)
    g.tube([(x - .12, d + .16, .56), (x - .08, d + .10, .68), (x + .08, d + .10, .68), (x + .12, d + .16, .56)], .008, brass(), 5)
    g.tube([(x + .03, d + .16, .42), (x + .10, d + .14, .82)], .012, flat('#f0c040'), 6)
    g.build()
    word('PLEASE STICK TO THE BENCH', (a + b) / 2, .262, .058, '#2c4a48', d + .016, 1.30)


# ================================================================================================= up high and in front
def high(K):
    for i, (u, y) in enumerate(((60, 74), (230, 78), (560, 78))):
        ins.pendant(K, u, y, d=-1.6, style='enamel', c='#d8687e', r=.34, power=66, name=f'lamp{i}')
    ins.clock(K, 161.5, 113, r=.20, time=(8, 5), style='school', name='clock')
    fa.bunting(K, -30, 60, 160, 52, d=-1.1, sag=.7, step=.36, size=.26)
    fa.bunting(K, 500, 54, 690, 62, d=-1.1, sag=.7, step=.36, size=.26)
    for t, u, w in (("STRAND'S", 236, 4.6), ('SINCE EVER', 545, 4.2)):           # painted when the room was new, twice as large as needed
        text(t, X(u) + .05, Z(9) - .05, .98, flat('#c8607c', .9), SHRIK, y=-.006, ext=.002, bev=0, name='t noink flat', width=w)
        text(t, X(u), Z(9), .98, flat('#fff2de', .9), SHRIK, y=-.012, ext=.002, bev=0, name='t noink flat', width=w)


def front(K):
    d = D(392)
    with grab() as o:                                                             # two ropes on a hook, close to the eye
        g = G('fg ropes')
        for x, ln, w, c in ((X(352), 1.5, .24, ('#e8708c', '#fff0e4')), (X(352) + .75, 1.1, .20, ('#7ac8b4', '#ffffff'))):
            z = Z(-34, d)
            twist(g, [(x + w * math.cos(TAU * t / 22 + math.pi / 2), d, z - ln / 2 + ln / 2 * math.sin(TAU * t / 22 + math.pi / 2)) for t in range(23)], .13, [flat(q, .4) for q in c], 5.)
        g.build()
    K.front('ropes', [(352, 0)], o, parallax=1.2, soft=.5, dark=.45)
    with grab() as o:                                                             # a jar on the next counter
        g = G('fg jar')
        x, r = X(612), random.Random(2)
        for k in range(16):
            a = r.uniform(0, TAU)
            e = .30 * math.sqrt(r.random())
            g.tube([(x + e * math.cos(a), d + .4 + e * math.sin(a), -.3), (x + e * 1.35 * math.cos(a), d + .4 + e * 1.2 * math.sin(a), r.uniform(.8, 1.1))], .062, flat(('#e8708c', '#fff0e4', '#f0c850')[k % 3], .4), 7)
        g.lathe([(.38, -.3), (.42, .3), (.46, .52), (.44, .53)], x, d + .4, 0, glass('#d8ecec', .2), 26)
        g.build()
    K.front('jar', [(612, 392)], o, parallax=1.2, soft=.5, dark=.45)


def build(K):
    shell(K)
    with own(K, 31):
        left(K)
    with own(K, 32):
        zs, ds = shaft(K)
        machine(K, zs, ds)
    for seed, part in enumerate((stove, organ, chart, photographs, walruses, bench), 33):
        with own(K, seed):
            part(K)
    with own(K, 50):
        o = camera(K)
        x, y = 620, SY(1.68, D(226))
        off, on = geo.switch(o)
        K.anim('flash', (596, 640, y - 24, y + 26), 2, 7, lambda i: on() if i == 1 else off(), wait=[7, 15])      # dark in the base picture
    with own(K, 51):
        high(K)
        front(K)
    K.add_ambient('dust_motes', 110, 150, w=130, h=140, rate=2.2)
    K.add_ambient('dust_motes', 420, 120, w=200, h=80, rate=.7)
