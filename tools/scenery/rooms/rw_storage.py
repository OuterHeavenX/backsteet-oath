"""Storage Floor: a neighbourhood on shelves. Racks as high as a church, and what stands on them is not goods but homes: every bay is the room it was
taken from, wallpaper and all, and in many of them the lamp still burns because nobody had the heart, or the time, to pull the plug. From far away
the shelves look like a street at night. In the middle the nave: a belt that carries the next household past the tall windows, a crane above.

Light: moon and rain through the windows of the far wall, green and cool; against it the warm lamps on the shelves. The lowest shelf is dark, because
people fight in front of it. At the east end the plain white light of the office.

Stories, from left to right: KETTLE 27, an armchair, a lamp, a television that is still on, and LOT 1, CAT, asleep | the board TAKEN IN 4118, GIVEN BACK 1
(THE CAT. IT CAME BACK.) | the bundle of KETTLE ST signs, tied with string | front doors, filed like records; the last still says AT DOT'S. BACK SOON |
children's bicycles, UNCLAIMED | a shelf that gave way and is held up by law books, TEMPORARY | the break room, 4 MIN. | LINE 2 | the packing bench: RULE 1:
NO FAMILY PHOTOS, and whoever packs here has hung up every one of them | four letters from four shops that somebody has put side by side | all the clocks |
window boxes, NOT ON THE LIST. WATERED ANYWAY. | crates for UPTOWN: 1 STREET LAMP (CHARMING) | Eli's poster, and from the night shift: HE LEAVES THE PEAS.

After Act IV (given_back) the shelves of Kettle Street are empty: KETTLE ST WENT HOME, wallpaper with pale places, GIVEN BACK 2690 (the rest rides Friday). The one that is
missing is lot 1. THE CAT. LIKES IT HERE."""
import contextlib
import random

import bpy  # noqa: F401  (must come before mathutils)
from mathutils import Vector
from PIL import Image, ImageDraw

from district import warehouse
from kit import inside as ins
from kit import props as pr
from kit import street as st
from kit import works as wk
from kit.arch import *
from scn import geo, rig
from scn.all import *

PREVIEW = ['nico', 'grays_brawler', 'grays_thrower', 'grays_heavy', 'grays_flanker', 'mara']
STATES = dict(
    eli_gone_a=dict(region=(1794, 1842, 140, 190), requires='boss_rook'),           # Eli is home: nobody needs the poster any more
    given_back=dict(region=(60, 438, 56, 300), requires='act4_done'),               # Kettle Street has its things again, the rest rides Friday
)
LAYERS = []
LOOK = dict(warehouse.LOOK, exposure=1.38, white=5.2, sat=1.12, contrast=1.08, haze=.52, haze_color='#22484c', shadow_tint='#143848', light_tint='#fff0d0', haze_from=2.2, haze_to=13., bloom=.6, tint=.11)
META = dict(warehouse.META, cast_shadow=dict(dir=[0., .2], alpha=0.), clouds=None)
LIGHTMAP = dict(level=.84, floor=.60, tint=(.97, 1.02, 1.0))
SLAB, CAPS, HAND, STEN = 'AlfaSlabOne-Regular.ttf', 'BebasNeue-Regular.ttf', 'PermanentMarker-Regular.ttf', 'StardosStencil-Bold.ttf'
CREAM, INK, RED, SLATE = '#efe6d0', '#1c1f24', '#b8322a', '#56616a'
DP = 1.2                                                                            # the racks are this deep
AISLES = ((214, 262), (430, 500), (800, 1204), (1440, 1476), (1622, 1662))


def light(K):
    rig.sky('#345a62', '#4c6c6a', '#2a3032', .60)
    rig.sun((.45, .75, -1.1), .75, '#c4f0e0', 20.)
    for u in range(120, int(K.W), 240):                                                  # weak lamps nobody sees, for the ground
        geo.light('AREA', (X(u), -4.6, 6.4), 150, '#dceade', 6., (math.radians(24), 0, 0), 3.)
    geo.light('AREA', (X(1000), 2.6, 7.0), 520, '#b8f0e4', 9., (math.radians(-14), 0, 0), 3.)     # the moon in the nave


class own:
    """a part with its own dice, so that no part shifts the next"""
    def __init__(s, K, seed):
        s.K, s.seed = K, seed

    def __enter__(s):
        s.old, s.K.rng = s.K.rng, random.Random(s.seed)
        return s.K.rng

    def __exit__(s, *a):
        s.K.rng = s.old


def lift(objs, z=0., d=0., x=0.):
    for o in objs:
        o.location = o.location + Vector((x, d, z))
    return objs


def up(z, d, fn, *a, **k):
    """builds a thing of the kits on the floor and puts it on a shelf z metres high; d = how far its place moves into the picture"""
    with grab() as o:
        fn(*a, **k)
    return lift(o, z, d)


# ================================================================================================= pictures
@art2d.cached
def note(rows, bg='#f0ead8', w=200, h=140, border=None):
    """a plain sign: rows = (text, font, size, line, colour)"""
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=max(3, w // 60))
    for t, f, s, y, c in rows:
        d.text((w / 2, y), t, font=art2d.fit(d, t, f, w - 24, s), fill=c, anchor='mm')
    return im


@art2d.cached
def tally(given='1', last=('THE CAT.', 'IT CAME BACK.'), w=440, h=330):
    """the only honest board in the building"""
    im = Image.new('RGBA', (w, h), '#33464a')
    d = ImageDraw.Draw(im)
    d.rectangle((7, 7, w - 8, h - 8), outline='#c8d4cc', width=5)
    for i, (t, n) in enumerate((('TAKEN IN', '4118'), ('GIVEN BACK', given))):
        y = 62 + i * 92
        d.text((26, y), t, font=art2d.font(CAPS, 64), fill='#e8ece0', anchor='lm')
        d.rectangle((w - 172, y - 36, w - 26, y + 36), fill='#12181a')
        d.text((w - 99, y + 2), n, font=art2d.font(CAPS, 70), fill='#f4d060', anchor='mm')
    d.polygon([(26, 218), (w - 34, 210), (w - 28, 306), (32, 312)], fill='#f0e6b8')
    d.text((w / 2, 238), last[0], font=art2d.font(HAND, 38), fill='#3a3a5a', anchor='mm')
    d.text((w / 2, 282), last[1], font=art2d.font(HAND, 38), fill='#3a3a5a', anchor='mm')
    return im


@art2d.cached
def gonehome(w=558, h=348):
    """hangs where the street signs lay, in the hand of somebody with a tow truck"""
    im = Image.new('RGBA', (w, h), '#efe6cc')
    d = ImageDraw.Draw(im)
    d.line((20, 128, w - 22, 124), fill='#c8b890', width=3)
    d.text((w / 2, 72), 'KETTLE ST', font=art2d.fit(d, 'KETTLE ST', SLAB, w - 56, 104), fill='#1e5a48', anchor='mm')
    d.text((w / 2, 190), 'WENT HOME.', font=art2d.fit(d, 'WENT HOME.', HAND, w - 50, 96), fill='#b8322a', anchor='mm')
    d.text((w / 2, 290), 'THE REST RIDES FRIDAY. - MARA', font=art2d.fit(d, 'THE REST RIDES FRIDAY. - MARA', HAND, w - 60, 44), fill='#2c4a8a', anchor='mm')
    return im


@art2d.cached
def palepic(kind='box', w=120, h=120):
    """where something hung for years: the wallpaper is brighter there, dust drew the edge, and the nail is still in"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    (d.ellipse if kind == 'round' else d.rectangle)((8, 8, w - 9, h - 9), fill=(255, 244, 214, 54), outline=(50, 40, 34, 58), width=3)
    d.ellipse((w / 2 - 5, 14, w / 2 + 5, 24), fill=(40, 34, 34, 230))
    return im


@art2d.cached
def treadplate(u=70, v=14, seed=1, k=8):
    """checker plate as it looks from above, u by v units: a seam all round, a rim, a tread one can feel through the soles, four bolts, and rust that
    creeps in from the edges and out onto the floor"""
    import numpy as np
    from PIL import ImageFilter
    r, m = random.Random(seed), 4 * k                                               # m = what the rust reaches around it
    w, h = u * k, v * k
    im = Image.new('RGBA', (w + 2 * m, h + 2 * m), (0, 0, 0, 0))
    halo = Image.new('L', im.size, 0)
    ImageDraw.Draw(halo).rounded_rectangle((m - 10, m - 6, m + w + 10, m + h + 6), 14, fill=150)
    for _ in range(9):
        x, y = m + r.uniform(0, w), m + r.choice((-2, h + 4))
        a, b = r.uniform(18, 52), r.uniform(7, 14)
        ImageDraw.Draw(halo).ellipse((x - a, y - b, x + a, y + b), fill=170)
    halo = halo.filter(ImageFilter.GaussianBlur(9))
    im.paste((74, 62, 50, 255), (0, 0), halo)
    im.putalpha(halo.point(lambda q: int(q * .8)))
    p = Image.new('RGBA', (w, h), '#5a6661')
    d = ImageDraw.Draw(p)
    for j in range(int(h / 17) + 1):
        for i in range(int(w / 34) + 1):
            x, y, s = 17 + i * 34 + (j % 2) * 17, 16 + j * 17, 1 if (i + j) % 2 else -1
            d.line((x - 10, y + 4 * s + 4, x + 10, y - 4 * s + 4), fill='#424d4a', width=4)
            d.line((x - 10, y + 4 * s, x + 10, y - 4 * s), fill='#828e87', width=5)
    g = np.random.default_rng(seed)
    n = np.asarray(Image.fromarray((g.random((max(2, h // 14), max(2, w // 26))) * 255).astype('uint8')).resize((w, h), Image.BICUBIC)).astype(float) / 255
    xx, yy = np.meshgrid(np.arange(w), np.arange(h))
    edge = np.minimum(np.minimum(xx, w - 1 - xx) / 90., np.minimum(yy, h - 1 - yy) / 34.)
    a = np.clip((n - .28 - .62 * np.clip(edge, 0, 1)) * 4., 0, 1) * .78
    p.paste((126, 76, 44, 255), (0, 0), Image.fromarray((a * 255).astype('uint8')))
    d.rectangle((0, 0, w - 1, h - 1), outline='#20282a', width=5)
    d.rectangle((5, 5, w - 6, h - 6), outline='#7e8983', width=7)
    d.line((5, h - 9, w - 6, h - 9), fill='#48534f', width=6)
    for x in (24, w - 25):
        for y in (22, h - 24):
            d.ellipse((x - 11, y - 8, x + 11, y + 8), fill='#28302f')
            d.ellipse((x - 8, y - 7, x + 8, y + 4), fill='#929c95')
    im.alpha_composite(p, (m, m))
    return im


@art2d.cached
def quilt_(a='#b8483c', b='#e8d8b0', c='#3f6a7a', w=320, h=120):
    im = Image.new('RGBA', (w, h), b)
    d = ImageDraw.Draw(im)
    for i in range(8):
        for j in range(3):
            x, y, q = i * 40, j * 40, (a, c)[(i + j) % 2]
            d.polygon([(x + 20, y + 3), (x + 37, y + 20), (x + 20, y + 37), (x + 3, y + 20)], fill=q)
            d.polygon([(x + 20, y + 12), (x + 28, y + 20), (x + 20, y + 28), (x + 12, y + 20)], fill=b)
    return im


def hang(path, u, y, w, h, d, rot=0., name='card sharp', **k):
    return card(path, X(u), Z(y, d), w, h, y=d, rot=rot, name=name, **k)


def sign(rows, u, y, w, h, d, rot=0., bg='#f0ead8', border=None, px=170, **k):
    return hang(note(rows, bg, round(w * px), round(h * px), border), u, y, w, h, d, rot, **k)


def lot(u, y, d, n, what=None, rot=.05):
    """white inventory label: everything here has a number now"""
    if what:
        sign((('LOT ' + str(n), CAPS, 40, 22, SLATE), (what, SLAB, 48, 62, INK)), u, y, .56, .50, d, rot, '#eef0ea', px=180)
    else:
        sign((('LOT', CAPS, 34, 17, SLATE), (str(n), SLAB, 44, 45, SLATE)), u, y, .30, .36, d, rot, '#dfe4dc', px=180)


def film(k=.3, c='#ffd890', e=1.):
    from scn.shade import Sh
    s = Sh(f'sfilm {k} {c} {e}')
    em, tr, m = s.n('ShaderNodeEmission', {'Color': lin(c), 'Strength': e}), s.n('ShaderNodeBsdfTransparent'), s.n('ShaderNodeMixShader')
    m.inputs[0].default_value = k
    for i, q in ((1, tr), (2, em)):
        s.t.links.new(q.outputs[0], m.inputs[i])
    s.t.links.new(m.outputs[0], s.out.inputs[0])
    s.m.cycles.emission_sampling = 'NONE'
    return s.m


# ================================================================================================= the racks
BLUE, ORANGE = '#2c5c78', '#b4602c'


def rack(us, zs, no='', plates=(), top=8.6, broken=None, back='#1c2e34', open_=()):
    """us = x of the uprights, zs = heights of the shelves in metres (top of the board). plates = {(bay, shelf): words on the beam}; broken = (bay, shelf) that is built elsewhere"""
    g, bl, o, wd = G('rack ' + no), paint(BLUE, .45, .45, .6, under='#6a5a50'), paint(ORANGE, .5, .5, .6, under='#6a5a50'), wood('#8a6c48', .6, .85, .7)
    hole, sm = flat('#0e1a22'), steel()
    xs, zs, low = [X(u) for u in us], tuple(zs) + (zs[-1] + 1.85,), zs
    for i, x in enumerate(xs):
        for d in (0., DP - .08):
            g.box(x - .05, x + .05, d, d + .08, .02, top, bl)
        g.box(x - .10, x + .10, -.05, .12, 0, .025, sm)
        z = .25
        while z < top:
            g.quad(x - .014, x + .014, z, z + .055, -.003, hole)
            z += .145
        for k in range(int(top / .9)):
            a, b = (.04, DP - .04) if k % 2 else (DP - .04, .04)
            g.tube([(x, a, .2 + k * .9), (x, b, 1.1 + k * .9)], .016, bl, 5)
        g.box(x - .085, x + .085, -.10, -.04, .02, .62, wk.hazard('#b08c34', '#22282a', .26, .5, .7))
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        for j, z in enumerate(zs):
            if broken == (i, j):
                continue
            g.box(a + .05, b - .05, -.02, .04, z - .15, z - .02, o)
            g.box(a + .05, b - .05, DP - .06, DP, z - .15, z - .02, o)
            for q in (a + .05, b - .11):
                g.box(q, q + .06, -.03, -.02, z - .19, z + .02, o)
                g.lathe([(.016, -.012), (0, -.014)], q + .03, -.03, z - .05, sm, 6, 'y')
            n = max(3, round((b - a) / .22))
            for k in range(n):
                q = a + .05 + (b - a - .1) * k / n
                g.box(q + .004, q + (b - a - .1) / n - .004, .0, DP - .02, z - .02, z, wd)
        if i not in open_:
            g.quad(a, b, 0, top, DP + .03, paint(back, .9, .1, .5))
    g.build()
    g, r = G('top shelf ' + no), random.Random(sum(map(ord, no)) * 7)
    for a, b in zip(xs, xs[1:]):
        attic(g, a + .1, b - .15, zs[-1], 1.1, r)
    g.build()
    for (i, j), t in dict(plates).items():
        x, z = (xs[i] + xs[i + 1]) / 2, zs[j] - .085
        card(note(((t, CAPS, 30, 15, INK),), '#d8d4bc', max(70, 14 * len(t)), 28), x, z, max(.50, .1 * len(t)), .125 * 1.0, y=-.027, name='card sharp')


def paperwall(x0, x1, z0, z1, mat, seed=1, d=DP - .03):
    """the wallpaper came along, with the plaster it hung on: torn at the top"""
    r, g, n = random.Random(seed), G('wallpaper'), 13
    top = [(x0 + (x1 - x0) * i / n, z1 - r.uniform(0, .16) * (i % 2 + .3)) for i in range(n + 1)]
    g.slab([(x0, z0), (x1, z0)] + top[::-1], d, d + .03, mat)
    g.build()


def warm(x0, x1, z1, p=42, c='#ffc67c', tilt=-24):
    """what the lamp of a bay does, as a soft light under the next shelf"""
    geo.light('AREA', ((x0 + x1) / 2, .10, z1 - .22), p, c, (x1 - x0) * .8, (math.radians(-tilt), 0, 0), .3)


def cartons(g, x0, x1, z, h, r, d0=.15, d1=1.0, dark=0., words=()):
    """boxes of a moving day, no two alike"""
    x, ws = x0, list(words)
    while x < x1 - .25:
        w, y = min(r.uniform(.38, .72), x1 - x), z
        while y < z + h - .2:
            q, e = min(r.uniform(.26, .48), z + h - y), r.uniform(0, .10)
            c = shade(r.choice(('#a87e50', '#946c42', '#b48c5c', '#7f6a50')), -dark)
            g.box(x + .01, x + w - .01, d0 + e, d1, y, y + q - .006, flat(c, .9))
            g.quad(x + w / 2 - .025, x + w / 2 + .025, y + .004, y + q - .012, d0 + e - .003, flat(shade('#cdb68a', -dark), .4))
            if ws and w > .5 and q > .30:
                wk._t(ws.pop(0), x + w / 2, y + q * .5, .13, shade('#3a2a30', 0), HAND, y=d0 + e - .008, wear=.1, width=w * .8)
            y += q
            if r.random() < .3:
                break
        x += w


def attic(g, x0, x1, z, h, r, d0=.2, words=()):
    """what stands on the shelves nobody reaches: trunks, chairs upside down, carpets, a globe, a drum, now and then a box"""
    x, last, ws = x0, '', list(words)
    pal = ('#7a3a34', '#2f5a6a', '#8a6a34', '#4a5a3c', '#5a3a58', '#a0583a', '#38505a', '#94864c')
    while x < x1 - .35:
        k = r.choice([q for q in ('box', 'trunk', 'chair', 'rugs', 'globe', 'drum', 'case', 'mirror', 'box', 'shades') if q != last])
        last, c = k, r.choice(pal)
        if k == 'box':
            w = min(r.uniform(.5, .8), x1 - x)
            cartons(g, x, x + w, z, min(h, r.uniform(.4, 1.1)), r, d0, .95, .12, ws[:1])
            ws = ws[1:]
        elif k == 'trunk':
            w = min(r.uniform(.8, 1.05), x1 - x)
            g.box(x + .02, x + w - .02, d0, .9, z, z + .46, paint(c, .5, .5, .5))
            g.prism([(d0, .46), (.9, .46), (.80, .60), (.55, .66), (d0 + .12, .60)], x + .02, x + w - .02, paint(shade(c, .06), .5, .5, .5))
            g.v[-10:] = [(a, b, e + z) for a, b, e in g.v[-10:]]
            for q in (.2, .8):
                g.box(x + w * q - .025, x + w * q + .025, d0 - .012, d0, z, z + .46, brass())
            if r.random() < .6:
                g.box(x + .15, x + w - .2, d0 + .05, .7, z + .67, z + .95, paint(r.choice(pal), .5, .4, .4))
        elif k == 'chair':
            w = min(.52, x1 - x)
            W = wood(r.choice(('#8a5a38', '#6a3a28', '#b08850')), .55, .5, .5)
            for i in range(r.randrange(2, 4) if h > 1. else 1):
                e = z + i * .20
                g.box(x + .06, x + w - .04, d0, d0 + .4, e + .30, e + .35, W)
                for q in (x + .08, x + w - .09):
                    g.box(q, q + .035, d0, d0 + .04, e, e + .30, W), g.box(q, q + .035, d0 + .36, d0 + .4, e, e + .82, W)
                g.box(x + .08, x + w - .06, d0 + .37, d0 + .39, e + .66, e + .80, W)
        elif k == 'rugs':
            w = min(.62, x1 - x)
            for i in range(3):
                q, rr = x + .12 + i * .19, .085
                g.lathe([(0, 0), (rr, 0), (rr, h * r.uniform(.75, 1.)), (0, h * .75)], q, d0 + .15 + .08 * i, z, cloth(r.choice(pal), shade(r.choice(pal), .3), .09), 12)
        elif k == 'globe':
            w = .50
            g.lathe([(.14, 0), (.03, .04), (.03, .12)], x + .25, d0 + .2, z, brass(), 12), g.ball(x + .25, d0 + .2, z + .33, .20, paint('#3a7a8a', .4, .6, .3, under='#c8a868'), 18), g.ring(x + .25, 0, z + .33, .21, .235, d0 + .19, d0 + .21, brass(), 24)
        elif k == 'drum':
            w = .70
            g.lathe([(.31, 0), (.31, .30), (0, .30)], x + .35, d0 + .1, z + .32, paint(c, .4, .3, .3), 24, 'y'), g.lathe([(.29, -.01), (0, -.01)], x + .35, d0 + .1, z + .32, flat('#d8d0b8', .7), 24, 'y'), g.ring(x + .35, 0, z + .32, .29, .325, d0 + .07, d0 + .10, chrome(), 24)
        elif k == 'case':
            w = min(1.0, x1 - x)
            for i in range(3):
                e = r.uniform(0, .12)
                g.box(x + .04 + e, x + w - .14 + e, d0, .8, z + i * .24, z + i * .24 + .22, paint(r.choice(pal), .5, .5, .4)), g.box(x + w * .42 + e, x + w * .56 + e, d0 - .03, d0, z + i * .24 + .13, z + i * .24 + .16, brass())
        elif k == 'mirror':
            w = .62
            g.ring(x + .3, 0, z + .42, .27, .34, d0 + .3, d0 + .36, brass(), 28), g.lathe([(.28, .34), (0, .34)], x + .3, d0, z + .42, flat('#7aa09c', .1), 26, 'y')
        else:
            w = .75
            for i, q in enumerate((.2, .52)):
                g.lathe([(.19, 0), (.10, .24), (0, .24)], x + q, d0 + .2 + .1 * i, z, cloth(r.choice(('#c8605a', '#d8b870', '#6a9a88', '#9a6a98'))), 16)
            g.lathe([(.17, .20), (.08, .42), (0, .42)], x + .3, d0 + .22, z, cloth('#d8c090'), 16)
        x += w + r.uniform(.03, .10)


def sheeted(u0, u1, z, h, seed=1, c='#6c7f84', d=.18, dp=.75):
    """furniture under a dust sheet: one guesses"""
    r = random.Random(seed)
    x0, x1 = X(u0), X(u1)
    bumps = [(r.uniform(.12, .88), r.uniform(.10, .22), r.uniform(.5, 1.)) for _ in range(3)]

    def fn(a, b):
        k = max([.62] + [e * (.5 + .5 * math.cos(math.pi * min(1., max(0., abs(a - m) / w - .35)))) for m, w, e in bumps]) * h
        side = min(1., min(a, 1 - a) / .06)
        fold = .035 * math.sin(a * 46 + seed) * (1 - min(1., b * 1.7))
        if b < .6:
            t = b / .6
            return (x0 + (x1 - x0) * a, d - .05 * (1 - t) + fold, z + .01 + (k * t) * (.25 + .75 * side))
        t = (b - .6) / .4
        return (x0 + (x1 - x0) * a, d + dp * t, z + k * (.25 + .75 * side) + .02 * math.sin(t * 3))
    g = G('sheet')
    g.sheet(fn, 60, 14, cloth(c))
    g.build()


# ================================================================================================= rack 1: Kettle Street 27, x 70..214
def kettle27(K):
    us, zs = (70, 142, 214), (1.72, 3.75, 5.75)
    rack(us, zs, 'A', {(0, 0): 'KETTLE 27', (1, 0): 'KETTLE 27, REAR', (0, 1): 'UPSTAIRS'})
    z = zs[0]
    a, m, b = X(70) + .08, X(142), X(214) - .08
    if K.state == 'given_back':
        return bare27(K, zs, a, m, b)
    r = K.rng
    # the living room
    paperwall(a, m - .08, z, z + 1.72, ins.paper('#c8a25c', '#a87c40', 'damask', .34), 3)
    up(z, 1.12, ins.floor_lamp, K, 82, None, 'fringe', '#e8a850', 1.52, 46)
    up(z, 1.08, ins.armchair, K, 104, None, '#4d7a5c', 'wing')
    ins.cat(K, 104, z + .47, .36, '#c87a38', 'sleep', k=1.25, name='cat')
    with grab() as o:
        ins.television(K, 131, 214, .62, 'soap', 0., 'trolley', None, 14)
    lift(o, z, .50)
    with grab() as tv:
        geo.light('POINT', (X(126), .05, z + 1.1), 9, '#8ac8ff', .1)
    K.flicker('tv glow', (112, 142, 118, 170), tv, 'tv')
    for u, y, w, h, k in ((97, 125, .34, .26, 'wedding'), (111, 122, .28, .36, 'sailor'), (122, 127, .3, .24, 'dog')):
        ins.picture(K, u, SY(Z(y), DP - .04), w, None, k, '#5a3420', (.03, -.05, .02)[u % 3], DP - .05, False)
    lot(92, 163, .02, 1, 'CAT', -.05)
    K.glow(84, 134, 40, '#ffbf6a', .20)
    # the kitchen: the table is still laid
    paperwall(m + .08, b, z, z + 1.66, ins.paper('#7fb0a4', '#d8e0c8', 'dots', .22), 8)
    up(z, .92, ins.table, K, 176, None, 1.0, 'diner', '#d8d0bc', 'coffee', 'both', 'kitchen', '#c8483c', '#d85a48')
    ins.shelf(K, 160, SY(z + 1.32, DP - .05), .95, 'pantry', 1, d=DP - .05)
    ins.clock(K, 199, SY(z + 1.36, DP - .05), .17, (7, 25), 'sunburst', d=DP - .06)
    ins.pendant(K, 178, SY(z + 1.36, .5), .5, 'enamel', '#c8402e', .20, 44, '#ffd090')
    lot(206, 160, -.01, 2)
    warm(m, b, zs[1], 26)
    # upstairs: the bed is made, the bath has its duck
    z = zs[1]
    paperwall(a, m - .08, z, z + 1.6, ins.paper('#8a9cc0', '#6a7ca8', 'stripe', .2), 5)
    g = G('bed')
    W = wood('#7a4a30')
    for x, h in ((a + .10, 1.05), (m - .20, .75)):
        g.box(x - .04, x + .04, .22, .30, z, z + h, W), g.box(x - .04, x + .04, .92, 1.0, z, z + h, W)
        g.box(x - .025, x + .025, .22, 1.0, z + h - .42, z + h - .08, W)
    g.box(a + .12, m - .22, .24, .98, z + .28, z + .55, cloth('#e8e0d0'))
    g.box(a + .50, m - .23, .215, .99, z + .24, z + .60, cloth('#e0d0a8'))
    g.ball(a + .34, .60, z + .62, .20, cloth('#f0ece0'), 14, rz=.10, ry=.32)
    g.build()
    card(quilt_(), (a + m) / 2 + .15, z + .42, m - a - .76, .36, y=.205, name='card quilt')
    up(z, 1.1, ins.floor_lamp, K, 136, None, 'reading', '#5a8ac0', 1.35, 24, True)
    paperwall(m + .08, b, z, z + 1.5, tiles('#b8d8cc', .15, .15, '#5a7a74', offset=0.), 6)
    g, x = G('bath'), X(180)
    en = paint('#e8e6dc', .25, .15, .3)
    g.slab([(x - .60, z + .22), (x - .45, z + .15), (x + .5, z + .15), (x + .72, z + .24), (x + .84, z + .62), (x - .74, z + .62)], .30, .92, en)
    g.box(x - .80, x + .90, .26, .96, z + .60, z + .65, en)
    for q in (-.42, .48):
        g.ball(x + q, .34, z + .07, .075, brass(), 10)
    g.tube([(x - .60, .7, z + .62), (x - .60, .7, z + 1.0), (x - .42, .7, z + 1.0), (x - .42, .7, z + .88)], .025, brass(), 7)
    g.ball(x + .40, .40, z + .70, .085, flat('#f0c030', .5), 10), g.ball(x + .33, .36, z + .80, .055, flat('#f0c030', .5), 10)
    g.poly([(x + .285, .33, z + .79), (x + .22, .33, z + .785), (x + .285, .33, z + .815)], flat('#e07020'))
    g.box(x - .04, x + .40, .245, .255, z + .30, z + .64, cloth('#c86a5a', '#efe0c8', .08))
    g.build()
    warm(a, m, zs[2], 24, '#cfe0ff'), warm(m, b, zs[2], 20)
    g = G('suitcases')
    cases(g, a, b, zs[2])
    g.build()
    # down in the dark: what was too heavy to look at
    sheeted(74, 138, .02, 1.25, 4), sheeted(148, 190, .02, 1.40, 7, '#5f7478')
    g = G('carpets')
    for i, c in enumerate(('#7a3a3a', '#4a5a6a', '#7a6440')):
        x = X(195 + i * 6)
        g.lathe([(.10, 0), (.10, 1.35 - i * .12), (.03, 1.35 - i * .12)], x, .35 + .1 * i, .02, cloth(c, shade(c, .2), .1), 14)
    g.build()


def cases(g, a, b, z):
    x = a + .1
    for w, h, c in ((.8, .5, '#7a4a34'), (.62, .42, '#3f6470'), (.7, .55, '#a07a40'), (.5, .7, '#6a3438'), (.9, .5, '#546a4c'), (.7, .4, '#8a6a4a')):
        if x + w > b:
            break
        g.box(x, x + w, .2, .8, z, z + h, paint(c, .5, .4, .4)), g.box(x + w / 2 - .1, x + w / 2 + .1, .17, .2, z + h * .6, z + h * .66, brass())
        for q in (.18, .82):
            g.box(x + w * q - .02, x + w * q + .02, .19, .2, z, z + h, flat('#2a2224'))
        x += w + .06


def bare27(K, zs, a, m, b):
    """Kettle 27 has gone home. What is left is what one cannot carry: the wallpaper, with a pale place for every picture. And lot 1, by choice"""
    z = zs[0]
    paperwall(a, m - .08, z, z + 1.72, ins.paper('#c8a25c', '#a87c40', 'damask', .34), 3)
    paperwall(m + .08, b, z, z + 1.66, ins.paper('#7fb0a4', '#d8e0c8', 'dots', .22), 8)
    for u, y, w, h, k in ((97, 125, .36, .30, 'box'), (111, 122, .32, .40, 'box'), (122, 127, .34, .28, 'box'), (199, SY(z + 1.36, DP - .05), .40, .40, 'round')):
        hang(palepic(k), u, y, w, h, DP - .05, name='card noink')
    x, g = X(113), G('cat box')                                                     # the best chair in the building: a carton
    c = paint('#a8814f', .85, .1, .3)
    g.box(x - .40, x + .40, .14, .16, z, z + .20, c), g.box(x - .40, x + .40, .66, .68, z, z + .30, c)
    for s in (-1, 1):
        g.box(x + s * .39 - .01, x + s * .39 + .01, .14, .68, z, z + .24, c)
        g.poly([(x + s * .40, .16, z + .24), (x + s * .56, .16, z + .15), (x + s * .56, .66, z + .15), (x + s * .40, .66, z + .24)], c)
    g.box(x - .38, x + .38, .17, .65, z + .06, z + .10, cloth('#c86a5a'))
    g.build()
    ins.cat(K, 113, z + .13, .36, '#c87a38', 'sleep', k=1.25, name='cat at home')
    lot(92, 163, .02, 1, 'CAT', -.05)
    K.glow(84, 134, 40, '#ffbf6a', .20)
    geo.light('POINT', (X(100), -.05, z + 1.25), 20, '#ffc67c', .16)
    warm(a, m, zs[1], 20), warm(m, b, zs[1], 28)
    g, x = G('broom'), X(188)                                                       # and somebody has swept
    g.rod((x, .50, z + .16), (x + .20, .92, z + 1.42), .017, wood('#c89a60', .6), 7)
    g.box(x - .17, x + .15, .45, .53, z + .13, z + .19, wood('#8a5a34', .6)), g.box(x - .16, x + .14, .455, .525, z, z + .13, cloth('#c8a860', '#a88844', .03))
    g.build()
    lot(206, 160, -.01, 2)
    z = zs[1]
    paperwall(a, m - .08, z, z + 1.6, ins.paper('#8a9cc0', '#6a7ca8', 'stripe', .2), 5)
    paperwall(m + .08, b, z, z + 1.5, tiles('#b8d8cc', .15, .15, '#5a7a74', offset=0.), 6)
    hang(palepic(), 92, SY(z + .95, DP - .05), .62, .44, DP - .05, name='card noink')
    warm(a, m, zs[2], 24, '#cfe0ff'), warm(m, b, zs[2], 20)
    g = G('suitcases')                                                              # the top shelf waits for Friday
    cases(g, a, b, zs[2])
    g.build()
    sheeted(82, 126, .02, .30, 4), sheeted(156, 196, .02, .24, 7, '#5f7478')         # dust sheets with nothing left to cover


def tallyboard(K):
    """hangs over the first aisle"""
    u, y, d = 238, 124, -.10
    g, z = G('tally board'), Z(y, d)
    g.box(X(u) - .84, X(u) + .84, d + .01, d + .05, z - .64, z + .64, wk.struct('#3a4a50', .3))
    for q in (-.7, .7):
        g.tube([(X(u) + q, d + .03, z + .64), (X(u) + q, d + .03, 9.4)], .012, steel(), 4)
    g.build()
    hang(tally('2690', ('THE CAT.', 'LIKES IT HERE.')) if K.state == 'given_back' else tally(), u, y, 1.62, 1.215, d)
    geo.light('SPOT', (X(u), -1.5, z + 1.1), 60, '#fff0cc', .2, aim_(X(u), -1.5, z + 1.1, X(u), d, z), spot=62)


def aim_(x, y, z, a, b, c):
    v = Vector((a - x, b - y, c - z))
    return tuple(v.to_track_quat('-Z', 'Y').to_euler())


@contextlib.contextmanager
def vanished(K):
    """builds things as ever, so that the dice fall the same for what comes after them, and takes them away again with their lamps"""
    lists = K.flickers, K.anims, K.sprites, K.glows
    n = [len(q) for q in lists]
    with grab() as o:
        yield
    for q, k in zip(lists, n):
        del q[k:]
    for e in list(o):
        bpy.data.objects.remove(e, do_unlink=True)


# ================================================================================================= rack 2: the street itself, x 262..430
def street_(K):
    us, zs = (262, 346, 430), (1.84, 3.80, 5.70)
    rack(us, zs, 'B', {(0, 0): 'STREET, 1', (1, 0): 'FRONT DOORS 2 - 18', (1, 1): 'SOFAS'})
    a, m, b = X(262) + .08, X(346), X(430) - .08
    gone = K.state == 'given_back'
    with vanished(K) if gone else contextlib.nullcontext():
        treasures(K, zs, a, m, b)
    z = zs[2]
    g = G('roofs of rack 2')
    attic(g, a, m - .1, z, 1.1, K.rng, words=('WINTER', 'HATS')), attic(g, m + .1, b, z, .8, K.rng)
    g.build()
    if gone:
        return bare_street(K, zs, a, m, b)
    sheeted(266, 340, .02, 1.3, 11, '#5a7074'), sheeted(352, 398, .02, 1.45, 14)
    g = G('radiators')
    for k in range(9):
        q = X(405) + k * .085
        g.box(q, q + .06, .3, .44, .10, .92, paint('#8a948c', .5, .4, .6))
    g.build()


def treasures(K, zs, a, m, b):
    # the bundle: six plates of Kettle Street, tied with string like old newspapers
    z, x, g = zs[0], X(305), G('street plates')
    back = [('BRICKROW LN', '#7a4a34', X(292), 1.14, .05), ('BRINE ST', '#2c4a72', X(322), 1.24, -.09), ('TAR LANE', '#5a5a3c', X(281), .84, .10)]
    for t, c, q, h, rot in back:
        card(art2d.street(t, c), q, z + h, 1.7, .40, y=.80 + .03 * abs(rot), rot=rot, name='card sharp')
    for i in range(6, 0, -1):
        e = (i * 37 % 5 - 2) * .022
        g.box(x - 1.12 + e, x + 1.12 + e, .22 + i * .055, .245 + i * .055, z + .02 + i * .045, z + .56 + i * .045, paint('#1e5a48', .4, .4, .4)), g.box(x - 1.12 + e, x + 1.12 + e, .216 + i * .055, .22 + i * .055, z + .52 + i * .045, z + .545 + i * .045, flat('#e8e4d4'))
    g.box(x - 1.12, x + 1.12, .22, .24, z + .01, z + .55, paint('#1e5a48', .4, .3, .4))
    st_ = flat('#d8bc84', .9)
    for q in (-.92, .92):
        g.box(x + q - .018, x + q + .018, .190, .215, z, z + .86, st_)
        g.box(x + q - .018, x + q + .018, .19, .62, z + .84, z + .875, st_)
    g.ring(x + .97, 0, z + .60, .05, .08, .165, .185, st_, 12), g.ring(x + .86, 0, z + .61, .05, .08, .165, .185, st_, 12)
    g.build()
    card(art2d.street('KETTLE ST', '#1e5a48'), x, z + .28, 2.18, .50, y=.212, name='card sharp')
    lot(271, 161, .0, 27, None, .10)
    geo.light('SPOT', (x, -.9, z + 1.75), 90, '#ffe2a8', .12, aim_(x, -.9, z + 1.75, x, .3, z + .35), spot=66)
    K.glow(305, 146, 40, '#ffe2a8', .14)
    g = G('lamp heads')                                                             # two old street lamps lie behind it
    for q, s in ((X(276), 1), (X(334), -1)):
        g.lathe([(.05, 0), (.05, .55), (.09, .58), (.17, .95), (.19, .97), (.06, 1.12), (0, 1.16)], q, .95, z + .30, wk.struct('#2e4a48', .3), 10)
    g.build()
    # doors, filed like records
    g, z = G('doors'), zs[0]
    doors = (('#8a3a34', 2), ('#2f6a78', 4), ('#c89a3c', 6), ('#4a6a48', 10), ('#6a4468', 12), ('#b8543a', 16), ('#28485e', 18))
    for i, (c, n) in enumerate(doors):
        x0, d = m + .12 + i * .325, .95 - i * .105
        M, T = paint(c, .45, .4, .4), paint(shade(c, -.25), .45, .4, .4)
        g.box(x0, x0 + .82, d, d + .045, z + .01, z + 1.70, M)
        for p, q, e, f in ((.10, .37, .12, .62), (.45, .72, .12, .62), (.10, .37, .74, 1.10), (.45, .72, .74, 1.10)):
            g.box(x0 + p, x0 + q, d - .012, d, z + e, z + f, T)
        g.box(x0 + .20, x0 + .62, d - .010, d, z + 1.20, z + 1.58, flat('#c8b878' if i % 2 else '#2a3a40', .3))
        g.lathe([(.035, -.05), (.02, 0)], x0 + .75, d, z + .68, brass(), 10, 'y')
        wk._t(str(n), x0 + .10 if i < 6 else x0 + .41, z + 1.13, .13, '#f0e0a0', SLAB, y=d - .012, wear=.1)
    x0, d = m + .12 + 6 * .325, .95 - .63
    g.box(x0 + .28, x0 + .54, d - .02, d, z + .66, z + .70, brass())
    g.lathe([(.045, 0), (.045, .16), (.022, .22), (.024, .26), (0, .26)], x0 - .10, d - .12, z, flat('#e8ece4', .2), 12)
    g.build()
    card(note((("AT DOT'S.", HAND, 52, 34, '#2c4a8a'), ('BACK SOON', HAND, 52, 86, '#2c4a8a')), '#f4f0e0', 170, 120), x0 + .41, z + 1.38, .50, .36, y=d - .02, rot=.06, name='card sharp')
    warm(m, b, zs[1], 40, '#ffd9a0')
    # above: a sign that never got the message, and sofas
    z = zs[1]
    g = G('shop sign')
    x = (a + m) / 2
    g.box(x - 1.22, x + 1.22, .35, .55, z + .10, z + 1.20, paint('#2a2e4a', .4, .3, .4)), g.box(x - 1.26, x + 1.26, .33, .36, z + .06, z + .12, chrome()), g.box(x - 1.26, x + 1.26, .33, .36, z + 1.18, z + 1.24, chrome())
    g.build()
    text('SORRY', x, z + .96, .22, flat('#f0e6c8'), CAPS, y=.345, ext=.003, bev=0, name='text sharp')
    with grab() as o:
        text("WE'RE OPEN", x, z + .48, .44, emit('#ff7a5a', 6, 2.8), CAPS, y=.33, ext=.012, bev=0, name='text sharp', width=2.1)
        geo.light('POINT', (x, -.1, z + .5), 26, '#ff7a5a', .25)
    K.flicker('sorry open', (262, 346, 56, 116), o, 'buzz', every=[3, 9])
    up(z, 1.1, ins.sofa, K, 388, None, 2.2, '#8a3a48', 'plush')
    with grab() as o:
        ins.sofa(K, 388, None, 2.0, '#3f6878', 'modern', False)
    lift(o, z + .86, 1.1)
    warm(m, b, zs[2], 16)


def bare_street(K, zs, a, m, b):
    """the signs are up again, the doors hang, the sofas are sat on"""
    z, x = zs[0], X(305)
    g, st_ = G('string'), flat('#d8bc84', .9)
    for q in (-.66, .66):                                                           # the string that held the bundle holds the note now
        g.tube([(x + q, .30, z + 1.34), (x + q * .96, .20, zs[1] - .08)], .010, st_, 5)
    for i, (q, d, r_) in enumerate(((-.62, .34, .17), (.50, .28, .13))):
        g.tube([(x + q + r_ * (1 + .12 * i) * math.cos(t * .5), d + r_ * 1.1 * math.sin(t * .5), z + .012 + .002 * t) for t in range(14)], .013, st_, 5)
    g.build()
    card(gonehome(), x, z + .84, 1.86, 1.16, y=.30, rot=-.02, name='card sharp')
    lot(271, 161, .0, 27, None, .10)
    geo.light('SPOT', (x, -.9, z + 1.75), 90, '#ffe2a8', .12, aim_(x, -.9, z + 1.75, x, .3, z + .55), spot=66)
    K.glow(305, 146, 40, '#ffe2a8', .14)
    rows = (('ALL 7 HUNG.', HAND, 60, 40, '#2c4a8a'), ('NO. 4 STICKS.', HAND, 60, 96, '#2c4a8a'))
    card(note(rows, '#f4f0e0', 230, 136), X(388), z + .92, .98, .58, y=DP - .04, rot=.03, name='card sharp')
    g, c = G('loose ends'), flat('#1c2226', .6)                                     # where the shop sign had its plug
    y = zs[1]
    g.tube([(X(300), .50, zs[2] - .15), (X(300), .48, y + 1.1), (X(302), .46, y + .62), (X(306), .46, y + .52)], .014, c, 6)
    g.box(X(306) - .03, X(306) + .05, .43, .49, y + .44, y + .52, c)
    g.build()
    warm(m, b, zs[1], 40, '#ffd9a0'), warm(a, m, zs[2], 24), warm(m, b, zs[2], 24)
    sheeted(356, 404, .02, .28, 14)


# ================================================================================================= rack 3: children, and the shelf that gave way, x 500..676
def bikes(K):
    us, zs = (500, 588, 676), (1.66, 3.62, 5.60)
    rack(us, zs, 'C', {(0, 0): 'AGES 4 TO 11', (0, 1): 'SCHOOL'}, broken=(1, 0))
    a, m, b = X(500) + .08, X(588), X(676) - .08
    z, g = zs[0], G('bikes')
    paperwall(a, m - .08, z, z + 1.9, paint('#6f9496', .8, .5, .6, under='#8a6c48'), 12)
    for u, c, f, dd in ((520, '#c8483c', False, .70), (548, '#3a8a9a', True, .45), (572, '#d8a83a', False, .25)):
        v = len(g.v)
        st.bike(g, u, 214, .10, c, 0., f, u == 548)
        g.v[v:] = [(X(u) + (p - X(u)) * .80, dd + q * .6, z + t * .80) for p, q, t in g.v[v:]]
    g.build()
    # one hangs from the beam above, and its wheel has never quite stopped
    x, d = X(536), .16
    g, zc = G('hung wheel'), z + 1.36
    R_ = .29
    with grab() as o:
        q = G('wheel')
        q.ring(x, 0, zc, R_ - .035, R_, d - .012, d + .012, rubber(), 34), q.ring(x, 0, zc, R_ - .055, R_ - .035, d - .010, d + .010, chrome(), 34)
        for k in range(10):
            t = k * math.pi / 5
            q.rod((x, d, zc), (x + math.cos(t) * R_ * .85, d, zc + math.sin(t) * R_ * .85), .005, steel(), 4)
        q.box(x + .10, x + .20, d - .02, d - .01, zc + .06, zc + .14, flat('#f0d060'))     # a playing card between the spokes
        q.build()
    K.sprite('bike wheel', 'spin', U(x), SY(zc, d), o, speed=46)
    red = paint('#7a4a9a', .3, .2, .3)
    g.tube([(x, d + .03, zc), (x + .42, d + .03, zc + .20), (x + .86, d + .03, zc + .04)], .018, red, 7), g.tube([(x, d + .03, zc), (x - .10, d + .03, zc + .46)], .018, red, 7), g.tube([(x + .42, d + .03, zc + .20), (x + .40, d + .03, zc - .22)], .016, red, 7)
    g.ring(x + .86, 0, zc + .04, .24, .28, d + .02, d + .045, rubber(), 30)
    g.tube([(x - .10, d + .03, zc + .46), (x - .10, d + .03, zs[1] - .1)], .012, steel(), 5)
    g.build()
    sign((('UNCLAIMED', SLAB, 58, 36, CREAM),), 542, SY(zs[1] - .30, -.05), 1.62, .30, -.05, -.02, '#a8352c', CREAM, px=190)
    g = G('claimed')
    g.build()
    sign((('NO', HAND, 56, 26, RED), ('THEY AREN\'T', HAND, 40, 62, INK)), 578, SY(z + .98, -.03), .56, .46, -.03, .07, '#f4e8a0', px=190)
    warm(a, m, zs[1], 48, '#ffe0b0')
    # the bay that gave way
    ang = -.20
    g, ox, oz = G('fallen shelf'), m + .05, zs[0] + .10
    o_, wd = paint(ORANGE, .5, .6, .6, under='#6a5a50'), wood('#8a6c48', .6, .85, .7)
    L = b - m - .02
    P = lambda s, h: (ox + s * math.cos(ang) - h * math.sin(ang), oz + s * math.sin(ang) + h * math.cos(ang))
    def tilt(s0, s1, h0, h1, y0, y1, mat):
        g.slab([P(s0, h0), P(s1, h0), P(s1, h1), P(s0, h1)], y0, y1, mat)
    tilt(0, L, -.15, -.02, -.02, .04, o_), tilt(0, L, -.02, 0, .0, DP - .05, wd)
    r, s = random.Random(5), .10
    for w, h, t in ((.62, .52, 'TOYS'), (.55, .40, ''), (.70, .56, 'NOTICES'), (.52, .44, '')):
        c = r.choice(('#a87e50', '#946c42', '#b48c5c'))
        tilt(s, s + w, .004, h, .16, .90, flat(c, .9)), tilt(s + w / 2 - .025, s + w / 2 + .025, .006, h - .004, .150, .158, flat('#cdb68a', .4))
        if t:
            q = P(s + w / 2, h * .42)
            wk._t(t, q[0], q[1], .14, '#3a2a30' if t == 'TOYS' else RED, HAND if t == 'TOYS' else STEN, y=.145, rot=ang, wear=.1, width=w * .84)
        s += w + .02
    tilt(.20, .74, .54, .90, .22, .85, flat('#9c7648', .9)), tilt(1.30, 1.80, .58, .94, .2, .8, flat('#b08a5a', .9))
    g.build()
    g = G('law books')                                                              # what holds it up
    zz, x = .02, b - .52
    cols = ('#5a2a2a', '#2a3a52', '#3c4a34', '#6a4a2a', '#4a2a44')
    i = 0
    while zz < P(L - .5, -.16)[1] - .06:
        h, e = r.uniform(.085, .13), r.uniform(-.05, .05)
        c = cols[i % 5]
        g.box(x - .24 + e, x + .24 + e, .02, .40, zz, zz + h - .004, paint(c, .6, .3, .4)), g.box(x - .20 + e, x - .16 + e, .016, .02, zz + .01, zz + h - .014, flat('#c8a850')), g.box(x + .13 + e, x + .17 + e, .016, .02, zz + .01, zz + h - .014, flat('#c8a850'))
        zz, i = zz + h, i + 1
    g.build()
    sign((('TEMPORARY', SLAB, 46, 28, INK),), 622, 194, .84, .26, -.02, .06, '#d8b84a', px=190)
    g, zt = G('strings'), Z(194, -.02) + .09
    for q in (612, 632):
        g.tube([(X(q), -.012, zt), (X(q), -.012, P((X(q) - ox) / math.cos(ang), -.10)[1])], .008, flat('#c8b890'), 4)
    g.build()
    g = G('notices noink')                                                          # the ones that slid out
    for k in range(34):
        t = r.random()
        g.rbox(X(640) + r.uniform(-.2, 1.0), D(214 + 7 * r.random() ** 1.5), .004 + .0015 * k, .15, .21, .002, r.uniform(0, 3), flat(r.choice(('#d8d8cc', '#c8ccc4', '#e0dcc8'))))
    for k in range(5):
        q = P(1.62 + k * .09, .50 + .03 * (k % 2))
        g.slab([(q[0], q[1]), (q[0] + .15, q[1] + .04), (q[0] + .10, q[1] + .24), (q[0] - .05, q[1] + .20)], .08 + k * .01, .083 + k * .01, flat('#ece8d8'))
    g.build()
    K.add_ambient('paper', 648, 150, w=50, h=30, rate=.12)
    geo.light('AREA', ((m + b) / 2, -.2, zs[1] - .25), 34, '#e8f0d8', 1.8, (math.radians(24), 0, 0), .3)
    # school things above; and more boxes that hope
    z = zs[1]
    g = G('school')
    for u in (512, 534, 556, 576):
        q = X(u)
        g.box(q - .30, q + .30, .3, .8, z + .62, z + .66, wood('#a87c4c'))
        for e in (-.25, .25):
            g.tube([(q + e, .34, z), (q + e, .34, z + .62)], .016, iron(), 5)
        g.box(q - .22, q + .02, .32, .6, z + .66, z + .72, flat(('#8a3a34', '#3a5a7a', '#5a7a4a', '#c89a3c')[u % 4]))
    g.build()
    card(note((('HOMEWORK:', HAND, 50, 34, '#e8ecdc'), ("DON'T SELL.", HAND, 54, 92, '#f0d880')), '#24403a', 320, 128, '#8a6440'), X(544), z + 1.02, 1.5, .60, y=DP - .06, name='card sharp')
    warm(a, m, zs[2], 26)
    g = G('boxes C')
    cartons(g, m + .1, b, z, 1.45, K.rng, words=('BOOKS', 'BOOKS', 'MORE BOOKS')), attic(g, a, m - .1, zs[2], 1.0, K.rng), attic(g, m + .1, b, zs[2], 1.3, K.rng)
    g.build()
    sheeted(505, 584, .02, 1.2, 21, '#5c7276')


# ================================================================================================= the break room, x 684..800
def breakroom(K):
    f = Face(684, 800, 112, concrete('#6f807c', .9, 2.0, .35), trim=stone('#7f8e88'), name='break room')
    g = f.g
    x0, x1, z0, z1 = f.hole(745, 792, 128, 168)
    fr = wk.struct('#3c4e52', .4)
    for a, b, c, e in ((x0 - .06, x0, z0 - .06, z1 + .06), (x1, x1 + .06, z0 - .06, z1 + .06), (x0, x1, z1, z1 + .06), (x0 - .08, x1 + .08, z0 - .07, z0), ((x0 + x1) / 2 + .16, (x0 + x1) / 2 + .20, z0, z1)):
        g.box(a, b, -.05, .08, c, e, fr)
    g.box(x0 - .5, x1 + .1, 2.0, 2.05, 0, 4.0, roomwall('#a8844c', '#ffc878', .5, 0., 3.2)), g.box(x0 - .5, x1 + .1, .3, 2.0, z0 - .9, z0 - .86, flat('#5a4a3a'))
    g.box(x0 - .1, x1 + .05, .45, .95, z0 - .10, z0 - .05, wood('#8a6440'))
    g.lathe([(.05, 0), (.06, .12), (.05, .12), (.045, .01)], x0 + .30, .50, z0 - .05, flat('#c8483c', .3), 12)
    g.lathe([(.11, 0), (.12, .22), (.09, .30), (.05, .33), (0, .33)], x1 - .30, .6, z0 - .05, paint('#d8a83a', .3, .2, .2), 14)
    geo.light('POINT', ((x0 + x1) / 2, .55, z1 + .05), 44, '#ffcf88', .15)
    card(note((('SMILE', SLAB, 60, 36, RED), ('ON YOUR OWN TIME', CAPS, 40, 84, INK)), '#e8e0c4', 200, 116), x1 - .42, z0 + 1.02, .62, .36, y=1.97, name='card sharp')
    living('guard', 'townb', X(762), 1.15, z0 - 1.12, clip=(747, 775, 130, 168), dress=6, wait=[5, 14])
    f.band(120, .08, .05)
    sign((('BREAK ROOM', SLAB, 50, 30, CREAM), ('4 MIN.', CAPS, 40, 74, '#f0c24a')), 768, 119, 1.30, .50, -.10, 0, '#3a5048', px=190)
    wk.time_clock(g, 721, 164, 0., 2, 'CLOCK IN')
    sign((('LATE IS', CAPS, 40, 22, INK), ('NEVER', SLAB, 46, 56, RED)), 722, 136, .60, .42, -.02, -.03, '#e8dcb0', px=190)
    geo.light('SPOT', (X(714), -1.0, Z(118)), 44, '#ffdca0', .12, aim_(X(714), -1., Z(118), X(714), 0, Z(166)), spot=80)
    wk.ladder(g, 690, 96, None, 0., False)
    f.coping(h=.16)
    f.done()
    g = G('breakroom roof')
    zt = Z(112)
    g.box(X(684) + .02, X(800) - .02, .32, 2.2, zt - .1, zt + .02, concrete('#5f706c', .9, 0))
    g.build()
    # the telephone box of some corner; it is still connected
    with grab() as o:
        q = G('booth')
        pr.p_phone_booth(q, X(760), .55, {})
        q.build()
    lift(o, zt + .02)
    geo.light('POINT', (X(760), .7, zt + 1.9), 22, '#fff0c0', .1)
    g = G('roof things')
    cartons(g, X(690), X(736), zt + .03, 1.1, K.rng, words=('PHONE', 'BOOKS')), cartons(g, X(780), X(800), zt + .03, .5, K.rng)
    g.build()
    lot(781, 92, .3, 311)


# ================================================================================================= the nave: LINE 2, the crane, the far rows, x 800..1204
def farrow(K, d, spans, zs, seed, lamps=.35):
    """a rack further back: silhouettes, boxes, and here and there a lamp somebody left on"""
    r, g = random.Random(seed), G(f'far row {seed}')
    bl, o = paint('#26485a', .6, .3, .5), paint('#8a5030', .6, .4, .5)
    for u0, u1 in spans:
        x0, x1 = X(u0), X(u1)
        n = max(1, round((x1 - x0) / 2.3))
        w = (x1 - x0) / n
        for i in range(n + 1):
            for e in (0., .9):
                g.box(x0 + i * w - .05, x0 + i * w + .05, d + e, d + e + .08, 0, zs[-1] + .2, bl)
        for i in range(n):
            a, b = x0 + i * w + .06, x0 + (i + 1) * w - .06
            for j, z in enumerate((.02,) + tuple(zs)):
                if j:
                    g.box(a, b, d, d + 1., z - .12, z, o)
                h = ((zs[j] - z) if j < len(zs) else 1.0) - .25
                g.quad(a, b, z, z + h + .1, d + .98, flat('#182a2e')) if j < len(zs) else None
                if r.random() < lamps and j:                                       # a lit room, three metres wide
                    c = r.choice(('#ffb860', '#ffc878', '#ff9a68', '#ffe0a0', '#ffd090', '#a8d8e0'))
                    g.quad(a, b, z, z + h, d + .95, roomwall(r.choice(('#8a6440', '#6a7a58', '#8a5a4c', '#5a7080')), c, .9, z - .3, z + h))
                    m, k, F = (a + b) / 2, r.randrange(5), flat(r.choice(('#34444a', '#4a3438', '#3a4834')))
                    if k in (0, 3):                                                 # floor lamp and armchair
                        q, sd = (m + .55, -1) if k else (m - .55, 1)
                        g.lathe([(.16, 0), (.09, .20), (0, .20)], q, d + .5, z + .66, emit(c, 3, 2.4), 12), g.box(q - .012, q + .012, d + .5, d + .52, z, z + .66, iron())
                        q += sd * .75
                        g.box(q - .30, q + .30, d + .3, d + .8, z, z + .36, F), g.box(q - .26, q + .26, d + .6, d + .8, z + .3, z + .82, F)
                    elif k == 1:                                                    # a table under a hanging lamp
                        g.lathe([(.17, 0), (.05, .13), (0, .13)], m, d + .5, z + h - .34, emit(c, 3, 2.4), 12), g.box(m - .006, m + .006, d + .5, d + .51, z + h - .22, z + h + .1, iron())
                        g.box(m - .45, m + .45, d + .3, d + .8, z + .46, z + .51, F)
                        for q in (-.40, .36, -.72, .66):
                            g.box(m + q, m + q + .05, d + .4, d + .45, z, z + (.46 if abs(q) < .5 else .80), F)
                        for q in (-.70, .50):
                            g.box(m + q, m + q + .22, d + .4, d + .7, z + .30, z + .34, F)
                    elif k == 2:                                                    # a bed and a picture
                        g.box(a + .2, b - .3, d + .3, d + .85, z + .16, z + .40, F), g.box(a + .15, a + .21, d + .3, d + .85, z, z + .72, F), g.ball(a + .45, d + .5, z + .44, .14, flat('#a8b0a4'), 10, rz=.07)
                        g.box(m - .1, m + .35, d + .92, d + .94, z + .62, z + .92, F), g.ball(b - .18, d + .4, z + .62, .075, emit(c, 3, 2.6), 10), g.box(b - .26, b - .10, d + .35, d + .5, z, z + .54, F)
                    else:                                                           # a television nobody turned off
                        g.box(m - .32, m + .28, d + .5, d + .8, z + .34, z + .82, F), g.quad(m - .26, m + .14, z + .40, z + .76, d + .495, emit('#a8d8e0', 1.4, 1.25)), g.box(m - .40, m + .36, d + .4, d + .85, z + .28, z + .33, F)
                        g.box(m - .36, m - .32, d + .4, d + .45, z, z + .3, F), g.box(m + .28, m + .32, d + .4, d + .45, z, z + .3, F), g.box(b - .5, b - .1, d + .3, d + .8, z, z + h * .8, F)
                else:
                    cartons(g, a, b, z, h * r.uniform(.6, .95), r, d + .1, d + .9, .25)
    g.build()


def nave(K):
    W0, W1, dw = X(-60), X(K.W + 60), 12.5
    g = G('far wall')
    g.box(W0, W1, dw, dw + .3, 0, 9., concrete('#5a706c', .9, 2.4))
    g.build()
    zr = lambda y: Z(y, dw)
    for i, (a, b) in enumerate(((206, 270), (420, 508), (682, 798), (812, 906), (916, 1000), (1010, 1094), (1104, 1196), (1206, 1294), (1430, 1486), (1612, 1672))):
        q = G(f'far window {i}')
        x0, x1, z0, z1 = X(a), X(b), zr(66), zr(-24)
        q.quad(x0, x1, z0, z1, dw - .02, roomwall('#6a9a96', '#d0f0e4', 1.35, z0 - 1., z1))
        n = round((x1 - x0) / .52)
        m = wk.struct('#22383c', .3)
        for k in range(n + 1):
            e = x0 + (x1 - x0) * k / n
            q.box(e - .018 - .02 * (k in (0, n)), e + .018 + .02 * (k in (0, n)), dw - .08, dw - .03, z0, z1, m)
        k = z0
        while k < z1:
            q.box(x0, x1, dw - .075, dw - .035, k - .018, k + .018, m)
            k += .56
        for k in range(5):                                                          # panes that were mended with whatever there was
            e, h = K.rng.randrange(n), K.rng.randrange(6)
            q.quad(x0 + (x1 - x0) * e / n + .02, x0 + (x1 - x0) * (e + 1) / n - .02, z0 + h * .56 + .02, z0 + h * .56 + .54, dw - .034, flat(K.rng.choice(('#3f6a68', '#7a6a4c', '#2c4a4c'))))
        q.build()
    g = G('moon')
    g.lathe([(.44, 0), (0, 0)], X(984), dw - .036, zr(43), emit('#f4ffee', 3, 2.6), 30, 'y')
    g.build()
    # rain on the glass: short strokes that run down
    for nm, a, b in (('rain w', 850, 950), ('rain e', 1052, 1150)):
        sets, r = [], random.Random(3)
        P_ = [(r.uniform(a + 3, b - 3), 0., r.uniform(2, 5), r.random()) for _ in range(70)]
        for k in range(5):
            with grab() as o:
                q = G('rain noink flat')
                for u, y, l, p in P_:
                    e = 24 + (k / 5 + p) % 1. * 36
                    q.quad(X(u) - .006, X(u) + .006, zr(e + l), zr(e), dw - .034, emit('#dcfff4', 1., 1.15))
                q.build()
            sets.append(o)

        def fn(i, sets=sets):
            for j, s in enumerate(sets):
                for e in s:
                    e.hide_render = j != i
        K.anim(nm, (a, b, 28, 66), 5, 7, fn)
    farrow(K, 8.6, ((204, 274), (420, 512), (680, 968), (1036, 1296), (1428, 1490), (1608, 1676)), (1.35, 2.55), 31, .55)
    farrow(K, 4.4, ((196, 226), (252, 280), (410, 442), (490, 520), (804, 940), (1064, 1206), (1420, 1446), (1472, 1500), (1600, 1630), (1656, 1690)), (1.25, 2.45), 47, .55)
    for u, y, d, nm in ((240, 128, 3.2, 'bulb a'), (466, 118, 3.0, 'bulb b'), (1002, 96, 6.2, 'bulb n'), (1458, 124, 3.0, 'bulb c'), (1642, 116, 3.0, 'bulb d')):
        ins.pendant(K, u, y, d, 'enamel', '#2f5a4c', .30, 130, '#ffd898', name=nm if nm in ('bulb b', 'bulb d') else None)
        K.glow(u, y, 30, '#ffd898', .14)
        g = G('lamp glass')
        g.ball(X(u), d - .02, Z(y, d) - .02, .10, emit('#ffe4b0', 6, 3.2), 10)
        g.build()
    with grab() as o:                                                               # the moon lies on the floor of the nave
        for u, y in ((900, 196), (1000, 190), (1100, 196)):
            wk.lightpool(u, y, 80, 20, '#bff0e2', .13, 16, 3)
    for u in (858, 1056, 1150):
        K.add_life('shaft', x=u, y=10, w=70, h=230, angle=-6, color='#c0f0e4', energy=.09)


BELT = 2.42                                                                         # height of the belt, screen line 150


def line2(K):
    g, o, sm, bl = G('line 2'), paint('#b8642c', .5, .5, .6, under='#6a5a50'), steel(), wk.struct('#3c5058', .4)
    x0, x1, z = X(800), X(1204), BELT
    g.box(x0, x1, .10, 1.02, z - .06, z, rubber())
    for d in (.0, 1.05):
        g.box(x0, x1, d, d + .07, z - .24, z + .03, o)
    x = x0 + .12
    while x < x1:
        g.lathe([(.055, 0), (.055, .06), (0, .06)], x, -.03, z - .12, sm, 12, 'y')
        x += .30
    for u in (822, 922, 1080, 1182):
        for d in (.03, 1.02):
            g.box(X(u) - .05, X(u) + .05, d, d + .06, 0, z - .24, o)
        g.box(X(u) - .11, X(u) + .11, -.02, .14, 0, .02, sm)
        g.tube([(X(u), .06, .5), (X(u), 1.05, 1.9)], .02, o, 5)
    g.box(X(822), X(922), .04, .08, .66, .72, o), g.box(X(1080), X(1182), .04, .08, .66, .72, o)
    g.tube([(x0, -.10, z - .42), (x1, -.10, z - .42)], .010, flat('#c8322a', .5), 5)                    # the stop cord, all the way
    for u in range(822, 1190, 60):
        g.tube([(X(u), 0, z - .2), (X(u), -.10, z - .2), (X(u), -.10, z - .43)], .010, sm, 4)
    # the panel
    a, b = X(962), X(1038)
    g.box(a, b, -.16, .0, .88, z - .28, wk.struct('#46605e', .3)), g.box(a + .04, b - .04, -.17, -.16, .92, z - .32, paint('#5c7872', .5, .4, .5))
    g.box((a + b) / 2 - .06, (a + b) / 2 + .06, -.12, 0, 0, .9, bl)
    for i, c in enumerate(('#c83a2c', '#2f9a5a')):
        g.lathe([(.075, -.03), (.06, -.055), (0, -.06)], a + .36 + i * .32, -.17, 1.12, paint(c, .3, .1, .2), 14, 'y')
    g.lathe([(.16, -.012), (.15, -.02), (0, -.02)], b - .48, -.17, 1.16, flat('#e8e4cc', .4), 20, 'y'), g.rod((b - .48, -.195, 1.14), (b - .38, -.195, 1.24), .009, flat('#b02a20'), 4)
    g.build()
    sign((('LINE 2', SLAB, 60, 30, CREAM),), 986, SY(1.86, -.18), 1.40, .34, -.176, 0, '#2c3f42', px=180)
    sign((('PULL CORD TO STOP.', CAPS, 34, 16, INK), ("DON'T PULL CORD.", CAPS, 34, 44, RED)), 1000, SY(1.47, -.18), 2.0, .33, -.176, 0, '#e0d8b8', px=180)
    with grab() as q:
        l = G('line lamp')
        l.lathe([(.10, -.02), (.09, -.08), (0, -.12)], X(1025), -.17, 1.86, emit('#ffae30', 8, 3.4), 16, 'y')
        l.build()
        geo.light('POINT', (X(1025), -.45, 1.86), 16, '#ffae30', .08)
    K.flicker('line lamp', (1008, 1042, 148, 178), q, 'blink', period=1.8, duty=.5)
    # both ends vanish behind rubber strips
    for nm, u, f in (('mouth w', 806, 1), ('mouth e', 1190, -1)):
        g = G('belt ' + nm)
        a, b = X(u) - .30, X(u) + .34
        g.box(a - .05, b + .05, -.10, 1.2, z + 1.42, z + 1.72, wk.struct('#46605e', .4)), g.box(a - .05, b + .05, -.12, -.10, z + 1.44, z + 1.70, wk.hazard('#b89638', '#22282a', .3, .5, .6))
        for q in (a - .05, b - .03):
            g.box(q, q + .08, -.10, .0, z - .3, z + 1.44, wk.struct('#46605e', .4))
        for k in range(5):
            q = a + (b - a) * k / 5
            g.box(q + .01, q + (b - a) / 5 + .015, .02 + .02 * (k % 2), .03 + .02 * (k % 2), z + .10 + .05 * (k % 3), z + 1.44, paint(('#1c2a2c', '#22343a')[k % 2], .7, .1, .4))
        g.build()
    # the next household
    y0 = SY(z, .1)

    def ride(name, u, n, fn):                                    # one every eight seconds: 28.9 s across, 3.1 s out of sight
        with grab() as o:
            fn(X(u))
        K.sprite(name, 'drift', u, y0 - 20, o, to=[318, 0], mode='pass', speed=11, wait=[3.1, 3.1], phase=round(n * 8 / 28.9, 3))

    def chair_lamp(x):
        g = G('ride a')
        W = wood('#a86a3c')
        for p in (-.19, .19):
            g.box(x + p - .02, x + p + .02, .20, .24, z, z + .42, W), g.box(x + p - .02, x + p + .02, .54, .58, z, z + .95, W)
        g.box(x - .22, x + .22, .18, .58, z + .40, z + .45, W)
        for k in (.60, .76, .90):
            g.box(x - .19, x + .19, .55, .57, z + k, z + k + .06, W)
        g.lathe([(.09, 0), (.03, .05), (.02, .26)], x, .36, z + .45, brass(), 12)
        g.lathe([(.19, 0), (.11, .22), (0, .22)], x, .36, z + .68, emit('#ffce80', 3, 2.2), 16)
        g.build()

    def boxes(x):
        g = G('ride b')
        g.box(x - .42, x + .30, .16, .70, z, z + .50, flat('#a87e50', .9)), g.quad(x - .08, x - .03, z, z + .5, .155, flat('#cdb68a')), g.box(x - .30, x + .22, .20, .66, z + .50, z + .84, flat('#8f6a42', .9))
        g.ball(x + .52, .36, z + .16, .16, flat('#c8483c', .4), 16)
        g.build()
        wk._t('GRANDMA', x - .06, z + .26, .15, '#3a2a30', HAND, y=.148, wear=.1)

    def fish(x):
        g = G('ride c')
        g.box(x - .30, x + .30, .60, .95, z, z + .34, paint('#4a6a7a', .5, .3, .3))
        g.lathe([(.10, 0), (.22, .10), (.24, .22), (.17, .36), (.18, .38)], x, .75, z + .34, film(.34, '#a8e4f0', 1.), 20)
        g.lathe([(.20, .12), (.215, .20), (0, .28)], x, .75, z + .34, film(.5, '#4ab0d0', .9), 18)
        g.ball(x - .03, .52, z + .55, .07, emit('#ff8a30', 1.4, 1.2), 10, rz=.045), g.poly([(x + .03, .52, z + .55), (x + .11, .52, z + .60), (x + .11, .52, z + .50)], emit('#ff8a30', 1.4, 1.2))
        g.build()

    def tuba(x):
        g = G('ride d')
        B = brass()
        g.lathe([(.34, 1.02), (.24, .94), (.13, .72), (.09, .45), (.09, .24)], x, .74, z, B, 20)
        g.tube([(x, .74, z + .30), (x + .06, .74, z + .12), (x + .22, .74, z + .10), (x + .32, .74, z + .24), (x + .32, .74, z + .62), (x + .20, .74, z + .74)], .05, B, 9)
        g.build()
    ride('ride lamp', 840, 0, chair_lamp), ride('ride boxes', 838, 1, boxes), ride('ride fish', 842, 2, fish), ride('ride tuba', 842, 3, tuba)
    # one that got stuck is part of the furniture by now
    g = G('jam')
    q = X(1150)
    g.rbox(q, .55, z, .62, .55, .46, .4, flat('#9c7648', .9)), g.rbox(q + .30, .62, z + .46, .5, .44, .34, -.2, flat('#b08a5a', .9))
    g.build()
    sign((('JAMMED', HAND, 46, 24, RED), ('SINCE EASTER', HAND, 40, 58, INK)), 1150, SY(z + .30, .12), .74, .44, .12, -.05, '#f4e8a0', px=180)
    # the crane
    wk.crane(K, 'crane', 860, 1180, 2, 1096, 74, '2 T', '#c89a34', 'crate', -.5, True, True)
    wk.beacon(K, 'crane lamp', 872, 0, -.5, '#ff5038', 'blink', 2.3, 14)
    K.glow(1000, 160, 40, '#ffce80', .10)


# ================================================================================================= the packing bench, x 1204..1296
def packing(K):
    f = Face(1204, 1296, 78, concrete('#6c7d79', .9, 2.0, .35), trim=stone('#7f8e88'), name='packing wall')
    f.coping(h=.14), f.done()
    g = G('packing roof')
    zt = Z(78)
    g.box(X(1204) + .02, X(1296) - .02, .32, 2.2, zt - .1, zt + .01, concrete('#5f706c', .9, 0))
    attic(g, X(1208), X(1292), zt + .02, 1.2, K.rng, words=('RUSH', 'NO RUSH'))
    g.build()
    sign((('PACKING', SLAB, 44, 38, CREAM), ('RULE 1: NO FAMILY PHOTOS', CAPS, 42, 84, '#f0c24a')), 1250, 100, 2.4, .66, -.03, 0, '#3a5048', '#c8d4cc', px=180)
    ins.frames(K, 1212, 1288, 116, 172, size=(.32, .52), d=0., missing=False)
    g, d = G('bench'), D(217)
    W = wood('#8a6a44', .6, .7, .7)
    g.box(X(1212), X(1288), d, -.04, .84, .90, W), g.box(X(1212), X(1288), d + .04, -.06, .28, .32, W)
    for u in (1214, 1286):
        g.box(X(u) - .04, X(u) + .04, d + .02, d + .10, 0, .84, W), g.box(X(u) - .04, X(u) + .04, -.12, -.05, 0, .84, W)
    g.lathe([(.15, -.42), (.15, .42), (0, .42)], X(1230), -.22, 1.10, flat('#b08a5a', .9), 18, 'x')                             # brown paper
    for q in (-.46, .46):
        g.box(X(1230) + q - .02, X(1230) + q + .02, -.28, -.16, .90, 1.16, iron())
    st.boombox(g, X(1262), -.24, .90, '#6a3a34')
    g.lathe([(.08, -.03), (.08, .03), (.05, .03), (.05, -.03)], X(1282), -.22, .98, flat('#d8b060', .4), 16, 'y')
    cartons(g, X(1218), X(1262), .33, .46, K.rng, d + .06, -.1, .2)
    g.build()
    geo.light('SPOT', (X(1250), -1.5, Z(84)), 120, '#ffe0a8', .15, aim_(X(1250), -1.5, Z(84), X(1250), 0, Z(152)), spot=78)
    K.glow(1250, 146, 46, '#ffe0a8', .12)


# ================================================================================================= rack 4: four letters, x 1300..1440
def letters(K):
    us, zs = (1300, 1440), (1.70, 3.55, 5.45)
    rack(us, zs, 'D', {(0, 0): 'RIVERVIEW PH. 2', (0, 1): 'LETTERS, ASSORTED'})
    a, b, z = X(1300) + .08, X(1440) - .08, zs[0]
    d = .40
    text('H', a + .72, z + .72, 1.18, paint('#c23a2c', .4, .4, .4, under='#e8d8b0'), SLAB, y=d, ext=.09, bev=.01, name='letter')
    g, x = G('letter bulbs'), a + .72
    with grab() as o:
        q = G('H lamps')
        bulbs(q, [(x + sd * .34, d - .10, z + .33 + k * .16) for sd in (-1, 1) for k in range(6)] + [(x + e, d - .10, z + .72) for e in (-.12, .12)], .036, '#ffd890', 3.)
        q.build()
        geo.light('POINT', (x, -.35, z + .8), 22, '#ffcf80', .3)
    K.flicker('letter h', (1300, 1338, 116, 172), o, 'buzz', every=[4, 12])
    x = a + 1.92
    g.lathe([(.60, .0), (.60, .10), (0, .10)], x, d, z + .66, paint('#24405c', .4, .3, .4), 34, 'y')
    g.ring(x, 0, z + .66, .40, .47, d - .06, d - .02, emit('#6ae0e8', 6, 2.4), 40)
    g.box(x - .5, x - .3, d + .02, d + .2, z, z + .2, wood('#8a6a44')), g.box(x + .3, x + .5, d + .02, d + .2, z, z + .2, wood('#8a6a44'))
    geo.light('POINT', (x, -.2, z + .66), 16, '#6ae0e8', .25)
    text('M', a + 3.16, z + .62, 1.02, paint('#dca63c', .35, .3, .3, under='#7a5028', metal=.2), 'Rye-Regular.ttf', y=d - .03, ext=.05, bev=.012, name='letter')
    x = a + 4.36
    g.box(x - .46, x + .46, d, d + .22, z + .02, z + 1.30, paint('#e8b83a', .4, .3, .4)), g.box(x - .41, x + .41, d - .012, d, z + .07, z + 1.25, emit('#fff0c0', 1.4, 1.35))
    text('E', x, z + .66, .92, flat('#28486a', .5), 'BowlbyOne-Regular.ttf', y=d - .03, ext=.004, bev=0, name='text sharp')
    g.build()
    geo.light('POINT', (x, -.3, z + .7), 16, '#fff0c0', .3)
    for i, (u, n) in enumerate(((1335, 88), (1371, 412), (1404, 1033), (1436, 2790))):
        lot(u - 1, 164, -.02, n, None, (-.06, .05, .03, -.04)[i])
    warm(a, b, zs[1], 60, '#ffd8a0')
    K.glow(1370, 142, 60, '#ffd8a0', .12)
    # plans in tubes: what comes instead
    g, r = G('plan tubes'), K.rng
    zz, row = .13, 0
    while zz < 1.42:
        x = a + .14 + .115 * (row % 2)
        while x < b - .1:
            if r.random() < .93:
                c = r.choice(('#8a9490', '#7c8a88', '#96988a', '#6f7f80'))
                e = r.uniform(.05, .16)
                g.lathe([(.10, e), (.10, 1.0)], x, 0., zz, flat(c, .8), 14, 'y'), g.lathe([(.085, e + .03), (0, e + .03)], x, 0, zz, flat('#26343a'), 14, 'y'), g.lathe([(.102, e), (.082, e)], x, 0, zz, flat(shade(c, .15)), 14, 'y')
                if r.random() < .45:
                    g.lathe([(.05, .06), (0, .06)], x, 0, zz, flat('#a8b0a4', .8), 10, 'y')
            x += .232
        zz, row = zz + .20, row + 1
    g.box(a, b, .1, 1.1, 0, .03, wood('#7a6448'))
    g.build()
    # dress dummies from a tailor who made suits for sailors
    g = G('dummies')
    for i, (q, c) in enumerate(((.5, '#c8b088'), (1.25, '#a85a50'), (2.1, '#c8b088'), (3.0, '#5a7a88'))):
        x, zz = a + q, zs[1]
        g.lathe([(.17, 0), (.02, .06), (.02, .55)], x, .6, zz, wood('#5a3a28'), 12), g.lathe([(0, .50), (.17, .55), (.18, .72), (.135, .92), (.19, 1.12), (.17, 1.26), (.055, 1.34), (.05, 1.42), (0, 1.43)], x, .6, zz, cloth(c), 18)
    x = a + 2.1
    g.lathe([(.10, 0), (0, .26)], x, .6, zs[1] + 1.42, flat('#d8483c'), 12), g.ball(x, .6, zs[1] + 1.69, .03, flat('#f0d060'), 8)
    cartons(g, a + 3.5, b, zs[1], 1.2, K.rng, words=('BUTTONS',)), attic(g, a, b, zs[2], 1.2, K.rng, words=('SCARVES', 'ODD SOCKS'))
    g.build()
    warm(a, b, zs[2], 20)


# ================================================================================================= rack 5: time, and the flowers, x 1476..1622
def clocks(K):
    us, zs = (1476, 1549, 1622), (1.78, 3.78, 5.60)
    rack(us, zs, 'E', {(0, 0): 'TIME, VARIOUS', (1, 0): '(NOTHING)', (0, 1): 'LAMPS'})
    a, m, b, z = X(1476) + .08, X(1549), X(1622) - .08, zs[0]
    paperwall(a, m - .08, z, z + 1.78, ins.boards('#7a5a48', dark=.6), 9)
    dd = DP - .08
    for u, h, r_, t, s in ((1483, 1.50, .15, (3, 40), 'school'), (1497, 1.36, .20, (8, 5), 'sunburst'), (1484, 1.02, .16, (11, 55), 'station'), (1512, 1.54, .13, (6, 30), 'school'), (1500, .78, .17, (1, 15), 'school'),
                           (1515, 1.10, .15, (9, 20), 'station'), (1486, .56, .13, (4, 0), 'school'), (1516, .66, .14, (12, 10), 'school')):
        ins.clock(K, u, SY(z + h - .20, dd), r_, t, s, d=dd - .01, c={1483: '#a8483c', 1500: '#3a7a88', 1516: '#c89a3c'}.get(u))
    up(z, 1.05, ins.tallclock, K, 1532, None, '#6a3624', (10, 9))
    with grab() as o:                                                               # one of them runs
        q, x = G('pendulum'), X(1532)
        zp, dp = z + 1.42, .70
        q.box(x - .008, x + .008, dp, dp + .01, zp - .55, zp, brass()), q.lathe([(.07, -.01), (.06, -.02), (0, -.025)], x, dp, zp - .57, brass(), 16, 'y')
        q.build()
    K.sprite('pendulum', 'sway', 1532, SY(zp, dp), o, amp=7, speed=1.0)
    warm(a, m, zs[1], 50, '#ffd08a')
    lot(1543, 161, -.01, 640)
    # not on the list
    g = G('window boxes')
    for u, w, c, h, dd in ((1568, 1.05, '#5a7a4c', 0., .25), (1602, 1.05, '#8a4a38', 0., .30), (1572, 1.0, '#6a5a44', .62, .78), (1604, .9, '#4a6a78', .62, .78)):
        x = X(u)
        g.box(x - w / 2, x + w / 2, dd, dd + .26, z + h, z + h + .22, wood(c, .6, .6, .5))
        if h:
            g.box(x - w / 2, x + w / 2, dd, dd + .3, z, z + h, wood('#6a5038', .6, .8, .6))
        g.leaves(x, dd + .12, z + h + .18, w * .48, .24, leaf('#4a8a4a', '#6aa054'), 60, .085)
        for k in range(9):
            g.ball(x + K.rng.uniform(-.46, .46) * w, dd + .02 + K.rng.uniform(-.05, .05), z + h + .34 + K.rng.uniform(-.07, .10), .045, flat(K.rng.choice({1568: ('#e84a4a', '#ff7a5a'), 1602: ('#f0d050', '#f8f0d8'), 1572: ('#e88ab8', '#f8d8e8'), 1604: ('#b070d8', '#f0e8f8')}[u]), .7), 8)
    x = X(1586)
    c = paint('#4a8a94', .4, .3, .4)
    g.lathe([(.12, 0), (.12, .22), (.09, .25), (.09, .22)], x, .16, z, c, 16), g.tube([(x + .11, .16, z + .06), (x + .30, .16, z + .26)], .022, c, 7), g.tube([(x - .10, .16, z + .22), (x - .22, .16, z + .16), (x - .12, .16, z + .05)], .012, c, 6)
    g.build()
    with grab() as o:
        q = G('grow lamp')
        q.box(m + .2, b - .2, .30, .42, zs[1] - .30, zs[1] - .24, paint('#c8ccc8', .5, .2, .4)), q.tube([(m + .25, .36, zs[1] - .32), (b - .25, .36, zs[1] - .32)], .02, emit('#fff4e0', 14, 4.), 8)
        q.build()
        geo.light('AREA', ((m + b) / 2, .30, zs[1] - .36), 46, '#fff0dc', 1.8, (math.radians(16), 0, 0), .2)
    K.flicker('grow lamp', (1549, 1622, 112, 172), o, 'slow', every=[24, 60])
    sign((('NOT ON THE LIST.', CAPS, 34, 20, INK), ('WATERED ANYWAY.', HAND, 34, 54, '#2f7a4a')), 1586, SY(zs[1] - .78, DP - .06), 1.6, .44, DP - .06, .02, '#f0ead8', px=190)
    K.glow(1586, 140, 40, '#fff0dc', .12)
    # lamps without rooms, and a cage without its bird
    z = zs[1]
    for u, s, c, p in ((1486, 'fringe', '#c8605a', 0), (1504, 'tripod', '#d8c088', 30), (1530, 'fringe', '#6a9a88', 0)):
        up(z, 1.0, ins.floor_lamp, K, u, None, s, c, 1.45, p or 6)
    with grab() as o:
        q, x, zc, w = G('birdcage'), X(1568), zs[2] - .95, brass()
        for k in range(12):
            t = k * math.pi / 6
            q.tube([(x + .20 * math.cos(t), .4 + .20 * math.sin(t), zc), (x + .20 * math.cos(t), .4 + .20 * math.sin(t), zc + .36), (x, .4, zc + .56)], .007, w, 4)
        q.lathe([(.21, 0), (.21, .04), (0, .04)], x, .4, zc - .03, w, 18), q.rod((x, .4, zc + .56), (x, .4, zs[2] - .14), .006, steel(), 4), q.rod((x - .12, .4, zc + .18), (x + .12, .4, zc + .18), .012, wood('#8a6440'), 5)
        q.build()
    K.sprite('birdcage', 'sway', 1568, SY(zs[2] - .14, .4), o, amp=2.6, speed=.7)
    g = G('boxes E')
    attic(g, m + .1, b, z, .8, K.rng, words=('SEED', 'TOOLS')), attic(g, a, b, zs[2], 1.2, K.rng)
    g.build()
    warm(a, m, zs[2], 22)
    sheeted(1480, 1545, .02, 1.3, 33, '#5c7276')
    g = G('fridges')
    for i, (u, c, h) in enumerate(((1563, '#8fa098', 1.42), (1586, '#7a9a9c', 1.28), (1608, '#a09a84', 1.46))):
        x = X(u)
        g.box(x - .34, x + .34, .12, .75, .04, h, paint(c, .4, .4, .6)), g.box(x - .33, x + .33, .105, .12, .06, h * .66, paint(shade(c, -.06), .4, .4, .6)), g.box(x - .33, x + .33, .105, .12, h * .68, h - .02, paint(shade(c, -.06), .4, .4, .6))
        g.box(x + .22, x + .26, .06, .10, h * .42, h * .62, steel())
    g.build()
    card(art2d.chalk('cat'), X(1586), .60, .34, .30, y=.10, name='card')


# ================================================================================================= rack 6: for uptown, x 1662..1780
def uptown(K):
    us, zs = (1662, 1780), (1.86, 4.00, 5.85)
    rack(us, zs, 'F', {(0, 0): 'UPTOWN', (0, 1): 'UPTOWN, LATER'}, back='#24343a')
    a, b, z = X(1662) + .1, X(1780) - .1, zs[0]
    N, E_ = wood('#c89c60', .6, .5, .2), wood('#a87e48', .6, .5, .3)

    def crate(g, x0, x1, z0, z1, d, open_=False):
        n = max(2, round((z1 - z0) / .2))
        for k in range(n):
            g.box(x0, x1, d, d + .7, z0 + (z1 - z0) * k / n + .006, z0 + (z1 - z0) * (k + 1) / n - .006, N)
        for q in (x0, x1 - .10):
            g.box(q, q + .10, d - .025, d, z0, z1, E_)
        g.box(x0, x1, d - .025, d - .001, z1 - .09, z1, E_), g.box(x0, x1, d - .025, d - .001, z0, z0 + .09, E_)
    g = G('uptown crates')
    x = (a + .02, a + 1.62)
    crate(g, *x, z, z + .92, .22)
    q = (x[0] + x[1]) / 2                                                           # the street lamp looks out of its crate, lit
    ir = wk.struct('#24403e', .2)
    g.lathe([(.05, .7), (.05, 1.12), (.12, 1.16)], q, .56, z, ir, 12)
    g.lathe([(.12, 1.16), (.20, 1.50), (.21, 1.52)], q, .56, z, emit('#ffdc98', 5, 2.7), 14), g.lathe([(.25, 1.50), (.10, 1.66), (.03, 1.72), (0, 1.78)], q, .56, z, ir, 14)
    r = K.rng
    for k in range(60):                                                             # wood wool
        e = r.uniform(x[0] + .1, x[1] - .1)
        g.tube([(e, .3 + r.uniform(0, .3), z + .90), (e + r.uniform(-.1, .1), .25, z + 1.0 + r.uniform(0, .06)), (e + r.uniform(-.2, .2), .2, z + .86)], .007, flat(r.choice(('#e0c890', '#d0b478'))), 3)
    geo.light('POINT', (q, .1, z + 1.35), 46, '#ffd48c', .15)
    y = (a + 1.76, b - .02)
    crate(g, *y, z, z + 1.30, .26)
    crate(g, a + .05, a + 1.95, .03, 1.30, .2), crate(g, a + 2.1, b - .1, .03, 1.45, .25)
    crate(g, a + .2, a + 1.5, zs[1], zs[1] + 1.1, .2), crate(g, a + 1.8, b - .2, zs[1], zs[1] + .8, .2), g.tube([(a + 2.6, .55, zs[1] + .7), (a + 2.66, .55, zs[1] + 1.5)], .05, wood('#6a4a30'), 7), g.leaves(a + 2.66, .5, zs[1] + 1.0, .62, .62, leaf('#4a8a4a', '#86ac54'), 150, .10), crate(g, a + .1, b - .3, zs[2], zs[2] + 1.0, .2)
    g.build()
    dk = '#4a3020'
    wk._t('UPTOWN', q, z + .62, .26, '#28343a', STEN, y=.215, wear=.2, width=1.24), wk._t('1 STREET LAMP', q, z + .36, .15, dk, CAPS, y=.215, wear=.1, width=1.2), sign((('(CHARMING)', HAND, 44, 20, RED),), U(q), SY(z + .15, .17), .92, .22, .17, .03, '#f4eed8', px=180)
    q = (y[0] + y[1]) / 2
    wk._t('UPTOWN', q, z + 1.02, .27, '#28343a', STEN, y=.255, wear=.2, width=1.5), wk._t('1 CORNER SHOP', q, z + .72, .17, dk, CAPS, y=.255, wear=.1, width=1.45), wk._t('WITH BELL', q, z + .47, .16, dk, CAPS, y=.255, wear=.1), sign((('NO OWNER', HAND, 44, 21, RED),), U(q), SY(z + .20, .21), .96, .24, .21, -.03, '#f4eed8', px=180)
    wk._t('UPTOWN', a + 1.0, .70, .30, '#3a3a34', STEN, y=.194, wear=.4)
    wk._t('UPTOWN', a + .85, zs[1] + .60, .24, '#28343a', STEN, y=.194, wear=.2), wk._t('PARK, 1 OF 9', a + 2.6, zs[1] + .4, .16, '#28343a', STEN, y=.194, wear=.2)
    warm(a, b, zs[1], 40, '#fff0d0'), warm(a, b, zs[2], 14)
    K.glow(1687, 128, 34, '#ffd48c', .18)


# ================================================================================================= the east end: the office shutter, x 1784..1920
def east(K):
    f = Face(1784, 1990, -40, concrete('#71837f', .9, 2.4, .35), trim=stone('#7f8e88'), name='east wall')
    zt = 3.30
    x0, x1, _, _ = f.hole(1856, 1914, SY(zt))
    g = f.g
    for a, b in ((x0 - .20, x0), (x1, x1 + .20)):
        g.box(a, b, -.14, .16, 0, zt + .1, wk.hazard('#d0a238', '#22282a', .42, .45, .6))
    g.box(x0 - .30, x1 + .30, -.40, .02, zt - .06, zt + .52, paint('#50666a', .5, .5, .6, under=wk.RUSTY))          # the box it rolls into
    slat, z = paint('#6f858a', .5, .5, .6, under=wk.RUSTY), zt - .42
    g.box(x0, x1, -.06, .02, z, z + .13, wk.hazard('#d0a238', '#22282a', .3, .4, .5))
    while z < zt - .16:
        z += .14
        g.prism([(-.04, z), (.02, z), (.02, z + .136), (-.04, z + .136), (-.07, z + .07)], x0, x1, slat)
    for k in range(26):                                                             # chain drive
        g.ring(x1 + .34, 0, zt + .1 - k * .085, .018, .036, -.20 - .012 * (k % 2), -.18 - .012 * (k % 2), steel(), 8)
    # the corridor
    g.box(x0 - .2, x1 + .3, .3, 3.0, -.05, .012, flat('#8a978c', .4)), g.box(x0 - .2, x1 + .3, 3.0, 3.05, 0, 4., roomwall('#8fa49a', '#eef8e4', .30, 0., 3.4))
    for e in (x0 - .2, x1 + .3):
        g.box(e, e + .04, .3, 3., 0, 4., flat('#8a9c94'))
    g.box(x0 - .2, x1 + .3, 2.96, 3.0, .0, 1.15, flat('#7fa39a', .6))
    q = x0 + .34                                                                    # a stool, a tray, a bowl. The peas are on the rim
    for e in (-.15, .15):
        g.box(q + e - .02, q + e + .02, 1.0, 1.04, 0, .56, wood('#8a6440')), g.box(q + e - .02, q + e + .02, 1.26, 1.30, 0, .56, wood('#8a6440'))
    g.box(q - .21, q + .21, .96, 1.34, .56, .60, wood('#8a6440')), g.box(q - .26, q + .26, .95, 1.33, .605, .625, paint('#b8543a', .3, .2, .3))
    g.lathe([(.07, 0), (.14, .07), (.15, .08), (.12, .05), (0, .04)], q - .06, 1.12, .625, flat('#f0ece0', .3), 18)
    for k in range(9):
        g.ball(q + .10 + .035 * (k % 4), 1.0 + .05 * (k // 4), .64, .022, flat('#6ab04a'), 7)
    g.lathe([(.035, 0), (.042, .11), (.036, .11), (.03, .01)], q + .18, 1.18, .625, flat('#5a8ab0', .3), 10)
    sign((('QUIET', SLAB, 50, 30, SLATE), ('PLANNING IN PROGRESS', CAPS, 34, 66, SLATE)), 1880, SY(1.62, 2.93), .90, .46, 2.93, 0, '#e4e8dc', px=190)
    ins.coats(K, 1904, SY(1.52, 2.93), .62, ('coat', 'hat'), 2, d=2.95, free=0)
    geo.light('AREA', ((x0 + x1) / 2, 1.6, 3.35), 80, '#eefff0', 1.6, (0, 0, 0))
    geo.light('AREA', ((x0 + x1) / 2, .5, 2.4), 60, '#f0fff0', 1.4, (math.radians(62), 0, 0), .6)
    f.done()
    sign((('OFFICE', SLAB, 80, 46, CREAM),), 1885, SY(zt + .23, -.42), 1.9, .46, -.415, 0, '#33464a', CREAM, px=190)
    wk.beacon(K, 'shutter lamp', 1862, SY(zt + .52, -.2), -.2, '#ffb030', 'turn', 1.6, 20)
    g = G('horn')
    wk.tannoy(g, 1822, 104, -.02, 2, 34, 12)
    g.build()
    sign((('WHEN IT RINGS', CAPS, 40, 22, INK), ('RUN', SLAB, 60, 62, RED)), 1822, 128, 1.1, .50, -.02, 0, '#d8b84a', INK, px=180)
    if K.state != 'eli_gone_a':
        hang(art2d.poster('missing'), 1809, 158, .56, .78, -.02, -.02, fade=.08)
        sign((('HE LEAVES', HAND, 44, 24, '#2c4a8a'), ('THE PEAS.', HAND, 44, 62, '#2c4a8a')), 1827, 170, .72, .56, -.035, .06, '#f8f0c8', px=150)
    geo.light('SPOT', (X(1816), -1.4, Z(98)), 60, '#ffe8c0', .15, aim_(X(1816), -1.4, Z(98), X(1816), 0, Z(156)), spot=70)
    K.glow(1885, 180, 60, '#f0fff0', .22)
    ins.extinguisher(K, 1790, 176)


def west(K):
    """back to the docks: strips of plastic, and the green night behind them"""
    f = Face(-70, 66, -40, concrete('#71837f', .9, 2.4, .35), trim=stone('#7f8e88'), name='west wall')
    x0, x1, _, z1 = f.hole(4, 56, SY(2.72))
    g = f.g
    for a, b in ((x0 - .16, x0), (x1, x1 + .16)):
        g.box(a, b, -.08, .18, 0, z1 + .1, wk.hazard('#c89c38', '#262a2c', .42, .5, .7))
    g.box(x0 - .2, x1 + .2, -.10, .18, z1, z1 + .20, wk.struct('#46545a', .4))
    g.box(x0 - .4, x1 + .4, .3, 7., -.05, .012, concrete('#5c7470', .5, 0)), g.box(x0 - .6, x1 + .6, 7., 7.05, 0, 7., roomwall('#1c3c44', '#4f8c86', .55, 0., 5.))
    wk.container(g, 14, 5.6, 0., 'BRINE BROS.', 'end', rust=.6)
    f.done()
    geo.light('AREA', ((x0 + x1) / 2, 2.4, 5.), 160, '#a8f0d0', 2., (0, 0, 0))
    n, w = 8, (x1 - x0) / 8
    for i in range(n):
        xa, cut = x0 + i * w, (0., .05, .12, 0., .30, .02, .08, .04)[i]
        with grab() as o:
            q = G('strip noink')
            q.quad(xa - .012, xa + w + .012, .06 + cut, z1, .02 + .02 * (i % 2), film(.10 + .06 * (i % 2), '#a8e8d4'))
            for s in (xa - .010, xa + w - .004):
                q.quad(s, s + .010, .06 + cut, z1, .015 + .02 * (i % 2), film(.40, '#d8fff0', 1.1))
            q.build()
        if i in (2, 5):
            K.sprite(f'strip{i}', 'sway', U(xa + w / 2), SY(z1), o, amp=(1.6, 2.2)[i == 5], speed=.5 + .11 * i)
    sign((('< DOCKS', SLAB, 80, 46, CREAM),), 30, 128, 1.75, .44, -.115, 0, '#3a5048', CREAM, px=190)
    sign((('MIND', CAPS, 60, 34, INK), ('THE CATS', CAPS, 60, 84, INK), ('(1)', HAND, 44, 128, RED)), 32, 98, .8, .80, -.02, .03, '#d8b84a', INK, px=190)


# ================================================================================================= ground, roof, front
def ground(K):
    st.floor(K, wk.castfloor('#66746f', 4.2, 9.5, .45, .16, .35, .4), back=13.)
    wk.lane(K, 60, 1800, 231.5, 2.0, '#b08f3c', .72)
    wk.lane(K, 0, K.W, 339, 2.0, '#b08f3c', .75)
    for t, u in zip('ABCDEF', (238, 465, 780, 1220, 1458, 1642)):
        st.words(K, t, u, 224, 13, 9, '#a89a68', z=.002)
    g = G('chevrons noink flat')                                                    # the way to the office
    c = flat('#8c8258', .9)
    for u in range(1500, 1850, 58):
        for s in (-1, 1):
            p = [(X(u), D(286 + s * 9)), (X(u + 11), D(286)), (X(u + 17), D(286)), (X(u + 6), D(286 + s * 9))]
            g.poly([(a, b, .004) for a, b in (p if s > 0 else p[::-1])], c)
    g.build()
    for a, b, e in ((880, 1010, -40), (560, 700, 30), (1340, 1500, 26), (150, 330, -30)):        # wheels have turned here
        q = G(f'tyre{a} noink flat')
        for off in (0, 13):
            p = [(X(a + (b - a) * i / 20), D(256 + off * .8 + (e * .5 + 30) * (i / 20) ** 2), .003) for i in range(21)]
            for i, (v, w) in enumerate(zip(p, p[1:])):
                if (i * 5 + a) % 7 != 3:
                    q.poly([(v[0], v[1] - .10, .003), (w[0], w[1] - .10, .003), (w[0], w[1] + .10, .003), (v[0], v[1] + .10, .003)], flat('#53605c', .6))
        q.build()
    # checker plate over the holes where something heavy was bolted down; none lies in the light of a roof window, which would end at its edge
    for i, (u, y, w, h) in enumerate(((430, 310, 70, 14), (846, 303, 60, 13), (1376, 303, 76, 15), (1610, 317, 64, 13))):
        geo.floor_card(treadplate(w, h, 3 + i), X(u), D(y), (w + 8) / 28, (h + 8) / 8.652, z=.006, rough=.5)
    st.words(K, 'KEEP AISLES CLEAR', 610, 326, 92, 9, '#8f8a66', z=.002)
    for u, y, w, i in ((230, 296, 26, 0), (690, 322, 22, 1), (1180, 268, 18, 2), (1430, 326, 26, 3), (1700, 254, 18, 1)):
        st.splat(K, u, y, w, 5, '#46524e', i, z=.001, rough=.4)
    st.crack(K, [(380, 280), (408, 286), (430, 284), (476, 296)], z=0.), st.crack(K, [(1236, 306), (1262, 312), (1290, 308)], z=0.)
    for u, y, w, h in ((812, 264, 38, 10), (1394, 254, 34, 9)):                       # it rains in, a little
        st.puddle(K, u, y, w, h, z=0., tint='#4c6c68', alpha=.16)
    K.puddle(0, 230, K.W, 110, .08)
    st.litter(K, 70, 1780, 22, ('wall',), low=False)
    g = G('dropped noink')                                                          # a jar of marbles that did not survive the trip
    r = random.Random(9)
    for i in range(16):
        g.ball(X(476 + r.gauss(0, 14)), D(238 + r.uniform(-4, 7)), .03, .028, flat(r.choice(('#6a9a9c', '#a8785a', '#7a8a5a', '#8a7a9a')), .2), 7)
    g.build()
    for u in (300, 700, 1240, 1560):
        wk.lightpool(u, 292, 90, 22, '#bfeadc', .07, 18, 3)


def spill(K):
    for u, p, c in ((106, 150, '#ffc070'), (182, 90, '#ffc890'), (238, 170, '#ffd090'), (392, 90, '#ffd098'), (466, 230, '#ffcc88'), (768, 120, '#ffc878'), (1250, 110, '#ffdca0'), (1370, 170, '#ffd498'),
                    (1458, 180, '#ffcc88'), (1586, 110, '#fff0d8'), (1642, 210, '#ffcc88'), (1700, 100, '#ffd48c')):
        x = X(u)
        geo.light('SPOT', (x, -.5, 3.4), p * 1.25, c, .9, aim_(x, -.5, 3.4, x, D(240), 0.), spot=74)
    x = X(1885)
    geo.light('SPOT', (x, .5, 2.7), 210, '#f0fff0', 1.2, aim_(x, .5, 2.7, x - .8, D(246), 0.), spot=70)


def roof(K):
    g = G('roof')
    wk.truss(g, -20, 806, -24, .95, -.35, 'warren', '#3a5258')
    wk.truss(g, 1200, 1940, -24, .95, -.35, 'warren', '#3a5258')
    wk.tray(g, 1784, 1850, 84, drops=((1846, 150),))
    g.build()
    wk.striplight(K, 'tube a', 465, 40, 1.5, -.8, 70, '#dcfff0', .9, buzz=[4, 11])
    wk.striplight(K, 'tube b', 1250, 44, 1.5, -.8, 70, '#dcfff0', .9)
    wk.striplight(K, None, 740, 34, 1.5, -.8, 50, '#dcfff0', .9, lit=False, tilt=.12)
    wk.striplight(K, 'tube c', 1642, 40, 1.5, -.8, 70, '#dcfff0', .9, buzz=[7, 16])
    K.glow(465, 44, 46, '#dcfff0', .14), K.glow(1250, 48, 46, '#dcfff0', .14), K.glow(1642, 44, 46, '#dcfff0', .14)


def front(K):
    with grab() as o:                                                               # chairs nobody sits on, upside down on a table
        g, d = G('fg chairs'), D(392)
        W = wood('#7a5a40')
        x = X(300)
        g.box(x - 1.3, x + 1.3, d, d + .8, .66, .74, W), g.box(x - 1.15, x - .1, d + .05, d + .7, 0, .655, wood('#6a5038')), g.box(x + .1, x + 1.15, d + .05, d + .7, 0, .655, wood('#5c4634'))
        for q in (-.7, .05, .75):
            g.box(x + q - .22, x + q + .22, d + .2, d + .6, .76, .82, W)
            for e in (-.19, .19):
                g.rod((x + q + e, d + .25, .8), (x + q + e * 1.2, d + .2, 1.36), .026, W, 6), g.rod((x + q + e, d + .55, .8), (x + q + e * 1.2, d + .6, 1.40), .026, W, 6)
        g.build()
        geo.light('AREA', (X(300) - 1.0, D(388) - 2.0, 2.8), 80, '#dcffe8', 1.1, (math.radians(48), 0, math.radians(-24)), 1.1)
    K.front('chairs', [(300, 388)], o, parallax=1.25)
    for nm, u, kind in (('pallets_a', 930, 'wrapped'), ('pallets_b', 1546, 'cartons')):
        with grab() as o:
            g, d = G('fg ' + nm), D(392)
            wk.goods(g, X(u) - 1.2, X(u) + .1, d, d + .8, 0., .92, kind), wk.goods(g, X(u) + .25, X(u) + 1.2, d + .1, d + .9, 0., .56, 'crates')
            g.build()
        K.front(nm, [(u, 388)], o, parallax=1.25)
    with grab() as o:                                                               # a ballroom's chandelier, on a crane hook
        g, d, x = G('fg chandelier'), D(330), X(570)
        z, B = Z(40, d), brass()
        g.tube([(x, d, z + .1), (x, d, Z(-60, d))], .03, iron(), 6), g.lathe([(0, -.2), (.09, -.10), (.05, 0), (.14, .16), (.05, .34), (.07, .5), (0, .56)], x, d, z, B, 14)
        for k in range(8):
            t = k * math.pi / 4 + .2
            c, s = math.cos(t), math.sin(t)
            g.tube([(x + .08 * c, d + .08 * s, z + .1), (x + .45 * c, d + .3 * s, z - .10), (x + .80 * c, d + .5 * s, z + .06), (x + .82 * c, d + .5 * s, z + .22)], .026, B, 6)
            g.lathe([(.09, 0), (.03, .03), (.03, .22), (0, .27)], x + .82 * c, d + .5 * s, z + .22, flat('#c8c0a8'), 8)
            for e in (.35, .6):
                g.ball(x + e * c, d + e * .62 * s, z - .20, .035, flat('#a8c8c8', .2), 6, rz=.08)
        g.build()
    K.front('chandelier', [(570, 0)], o, parallax=1.18)
    with grab() as o:                                                               # a rolled carpet in a sling
        g, d, x = G('fg carpet'), D(330), X(1330)
        z = Z(14, d)
        g.lathe([(.26, -1.5), (.26, 1.5), (.18, 1.5), (.18, 1.46), (.10, 1.46), (.10, 1.5), (0, 1.5)], x, d, z, cloth('#8a4a40', '#c8a870', .3), 20, 'x')
        for q in (-.8, .8):
            g.tube([(x + q, d - .28, z - .1), (x + q, d, z - .29), (x + q, d + .28, z)], .03, iron(), 6), g.tube([(x + q, d - .2, z + .1), (x, d, z + 2.2)], .024, iron(), 5)
        g.build()
    K.front('carpet', [(1330, 0)], o, parallax=1.18)


def build(K):
    for i, fn in enumerate((ground, nave, west, kettle27, tallyboard, street_, bikes, breakroom, line2, packing, letters, clocks, uptown, east, spill, roof, front)):
        with own(K, 40 + i):
            fn(K)
    K.add_ambient('dust_motes', 1000, 150, w=380, h=110, rate=.7)
    K.add_ambient('dust_motes', 240, 150, w=300, h=100, rate=.35)
    K.add_ambient('drip', 806, 90, rate=.3)
