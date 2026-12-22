"""Floor 31: Records. Winter made of paper.

The picture: walls of dark green steel shelving, on wheels and up out of the picture, and everything the shredder has ever eaten has drifted
against their feet like snow. Between them one pale field, like a window: forty-nine photographs of the same street.
The light: green enamel lamps, one every 130 units (staff get lamps), pale and a little warm; far above cobalt evening in narrow slits, cold; and
one small honest lamp in PROMISES, KEPT. At the right end the paper stops and marble begins: the private stairs.

Small stories, from left to right
* ON DUTY: four clerks, four handwritings. The same four hands wrote every label in the room. One of them is "under the snow".
* A coat stand with one umbrella, thirty-one floors up, in a room without weather.
* MISSING: every file has its slip, and every slip the same signature. The newest ones are in Price's hand, and louder.
* APOLOGIES, DRAFTS OF is full. APOLOGIES, SENT is an open empty box. In CATS, EVIDENCE BY there still is some evidence: its tail.
* Behind the first row a shelf rolls aside now and then: STAFF BEACH, a deck chair, a palm of shredded green forms, a lamp for a sun.
* The photographs: one a year from the bus stop (whose sign has been brought up here as well). Trees grow, cars change, and in the last ten years
  the boards come. In the first a girl with four plates stands in the door of the diner. In the thirty-ninth a boy gets on a bus. The fiftieth hook is empty.
* PROMISES, KEPT: one thin folder in a niche of its own. PROMISES, OTHER: the rest of the shelf, up out of the picture.
* The licences: everybody looks under L, the drawer is black with fingers. C has a cobweb. (quill_done: C stands open and two hooks are empty.)
* Two hooks, two bottle-green jackets, two plates that both say HARROW OR STONE.
* FORECAST: SNOW. LATER, SNOW. Where the tube is bandaged it really does, and under it stands the CLERK OF THE MONTH, made of paper.

States: snow_deep (after the Paper Trail the drift at the shredder has grown), quill_done, stairs_open, line_dead (the desk without its telephone;
the prop that brings the desk goes away with the telephone, so the room keeps one), night_w and night_e (Tess has the
switchboard: it is as late in these windows as in those of the Atrium)."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from kit import art2d
from kit import inside as ins
from kit.arch import *
from scn import geo
from scn.all import *
from scn.shade import Sh, cached

PREVIEW = ['nico', 'grays_heavy', 'tess', 'townb', 'nico']
LAYERS = []
LOOK = dict(ins.LOOKS['cool'], exposure=1.22, sat=1.12, contrast=1.08, lift='#0a1220', shadow_tint='#1c4058', light_tint='#ffe9ae', tint=.13, bloom=.45, ink='#0c1622')
META = dict(rim=dict(color='#e2f4e4', dir=[-.3, .8], strength=.46), ambient='#c2d2dc', cast_shadow=dict(dir=[.12, .30], alpha=.15),
            grade=dict(lift='#070d16', gain='#f8fffa', saturation=1.02, contrast=1.03, vignette=.22))
LIGHTMAP = dict(level=.88, floor=.62, tint=(.98, 1.02, 1.01))
LATE = 'a4_bell_out & !act4_done'
STATES = dict(
    snow_deep=dict(region=(924, 1006, 172, 222), requires='a4_paper_done'),
    quill_done=dict(region=(776, 850, 138, 218), requires='boss_quill'),
    stairs_open=dict(region=(1010, 1072, 136, 222), requires='boss_quill', over='snow_deep'),
    line_dead=dict(region=(850, 908, 176, 228), requires='a4_line_dead', over='quill_done'),
    night_w=dict(region=(500, 650, -28, 104), requires=LATE),                     # the hour in the windows: after one, as down in the Atrium
    night_e=dict(region=(1008, 1072, -28, 90), requires=LATE),
)

MARK, BEBAS, SLAB, PAC = 'PermanentMarker-Regular.ttf', 'BebasNeue-Regular.ttf', 'AlfaSlabOne-Regular.ttf', 'Pacifico-Regular.ttf'
SEDG, YELL, ROCK, OLEO = 'SedgwickAveDisplay-Regular.ttf', 'Yellowtail-Regular.ttf', 'RockSalt-Regular.ttf', 'OleoScript-Bold.ttf'
HANDS = ((MARK, '#1c2c5a'), (OLEO, '#5a1e30'), (SEDG, '#1a1a22'), (PAC, '#1f4a38'))       # Pym, Oats, Bellamy, Quince
TOP, F = 9.7, -.06                                              # where the shelves leave the picture; the depth of their fronts
STEEL_C = '#2f6550'
LAMPS = (40, 170, 300, 430, 560, 690, 820, 938, 1041)
KRAFT = ('#b89868', '#a88858', '#c8b080', '#8fa4a8', '#7890a0', '#d0c8b0', '#6f8f80', '#b89868', '#8fa4a8', '#8a5a5a')


def light(K):
    ins.light(K, 'cool', floor=.74, wall=.40, high=.34, sky=.72, pools=[(960, .5), (1090, .8)])


class own:
    """a part with its own dice, so that a story state cannot shift what is built after it"""
    def __init__(s, K, seed):
        s.K, s.seed = K, seed

    def __enter__(s):
        s.old, s.K.rng = s.K.rng, random.Random(s.seed)
        return s.K.rng

    def __exit__(s, *a):
        s.K.rng = s.old


def green(t=0.):
    return paint(shade(STEEL_C, t), .36, .30, .40, under='#93a39a')


def put(path, u, y, w, h, d=-.03, rot=0., glow=.14, name='card sharp', **k):
    """a picture w x h UNITS large with its middle at screen (u, y), d metres deep"""
    return geo.card(path, X(u), Z(y, d), w / 28., h / 26.63, y=d, rot=rot, glow=glow, name=name, **k)


# ================================================================================================= pictures
@art2d.cached
def words_png(lines, bg='#f2ead4', w=300, h=110, border=None, lead=1.):
    """lines = ((text, font, colour, share of the height), ..) set in the middle of a card"""
    im = Image.new('RGBA', (w, h), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    tot, y = sum(q[3] for q in lines), h * .04
    for t, f, c, k in lines:
        H = h * .92 * k / tot
        s = art2d.fit(d, t, f, w * .91, int(H * 1.25 * lead))
        b = d.textbbox((0, 0), t, font=s)
        d.text(((w - b[2] - b[0]) / 2, y + H / 2 - (b[1] + b[3]) / 2), t, font=s, fill=c)
        y += H
    if border:
        d.rectangle((2, 2, w - 3, h - 3), outline=border, width=max(3, h // 28))
    return im


def label(a, b='', hand=0, bg='#f2ead4', w=300, h=120):
    f, c = HANDS[hand]
    return words_png(((a, f, c, 1.), (b, f, c, 1.)) if b else ((a, f, c, 1.),), bg, w, h, '#b8a888', .74 if f == PAC else .95)


@art2d.cached
def duty_png(w=420, h=440):
    im = Image.new('RGBA', (w, h), '#ece4cc')
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 84), fill='#1c3f36')
    d.text((w / 2, 44), 'ON DUTY', font=art2d.fit(d, 'ON DUTY', BEBAS, w * .8, 84), fill='#f0dca0', anchor='mm')
    for i, (n, t) in enumerate((('PYM', 'in'), ('Miss Oats', 'in'), ('Bellamy', 'in (since Monday)'), ('Quince', 'under the snow'))):
        f, c = HANDS[i]
        y = 128 + i * 80
        d.line((14, y + 40, w - 14, y + 40), fill='#b8ac90', width=3)
        d.text((22, y), n, font=art2d.fit(d, n, f, 160, 56), fill=c, anchor='lm')
        d.text((w - 20, y), t, font=art2d.fit(d, t, f, 226, 46), fill=c, anchor='rm')
    return im


@art2d.cached
def slip_png(i, loud=0, w=60, h=130):
    """who has it: always the same signature. loud = one of Price's"""
    r = random.Random(i)
    im = Image.new('RGBA', (w, h), '#f6f0dc' if not loud else '#fff8e4')
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 16), fill='#8a2a30')
    for k in range(3):
        d.line((8, 32 + k * 13, w - 8 - r.randrange(18), 32 + k * 13), fill='#8a8a90', width=3)
    p = [(6, 104), (14, 78), (20, 108), (28, 90), (34, 106), (40, 92), (55, 98)]                  # E. Q.
    d.line(p, fill='#1c2c6a', width=5, joint='curve')
    return im


@art2d.cached
def price_png(t, w=300, h=120):
    im = Image.new('RGBA', (w, h), '#fff4c8')
    d = ImageDraw.Draw(im)
    f = art2d.fit(d, t, ROCK, w * .88, 92)
    d.text((w / 2, h * .46), t, font=f, fill='#b01c1c', anchor='mm', stroke_width=3, stroke_fill='#b01c1c')
    d.line((18, h - 16, w - 22, h - 22), fill='#b01c1c', width=7)
    d.line((26, h - 5, w - 40, h - 12), fill='#b01c1c', width=5)
    return im


HOUSES = ((-2, 34, 56, '#b0563c'), (32, 36, 38, '#dcc89c'), (68, 32, 62, '#8a4a3a'), (100, 34, 48, '#5f8a80'))


@art2d.cached
def kettle_png(n, w=144, h=100):
    """Kettle Street in the year n (1 .. 49), always from the bus stop. The second house, the diner, never closes"""
    r = random.Random(n)
    im = Image.new('RGB', (w, h), '#f0c890' if n % 4 else '#c8dce4')
    d = ImageDraw.Draw(im)
    snow = n % 7 == 5
    if snow:
        d.rectangle((0, 0, w, h), fill='#c4ccd4')
    ply, S0 = '#ffd68a', 76
    for j, (x, hw, hh, c) in enumerate(HOUSES):
        t, first = S0 - hh, (43, 99, 40, 46)[j]
        dead = n >= first                                           # its shop is shut; the windows above go one after the other
        d.rectangle((x, t, x + hw - 2, S0), fill='#565864' if dead else c)
        d.rectangle((x - 1, t - 4, x + hw - 1, t), fill='#f4f4f4' if snow else '#4a3430')
        for k in range(max(1, (hh - 26) // 14)):
            for q in range(2):
                a, y = x + 4 + q * 15, t + 4 + k * 14
                if n >= first + (k * 2 + q) // 2:
                    d.rectangle((a - 2, y - 1, a + 12, y + 10), fill=ply)
                    d.line((a - 2, y + 4, a + 12, y + 4), fill='#94663a', width=2)
                else:
                    d.rectangle((a, y, a + 9, y + 9), fill='#ffe690' if (j + k + q + n) % 3 else '#4a4a5c')
        if dead:                                                    # new plywood, a white notice
            d.rectangle((x + 1, S0 - 23, x + hw - 3, S0), fill=ply)
            d.line((x + 1, S0 - 12, x + hw - 3, S0 - 12), fill='#94663a', width=3)
            d.rectangle((x + 11, S0 - 20, x + 20, S0 - 6), fill='#ffffff')
        else:
            d.rectangle((x + 3, S0 - 15, x + hw - 5, S0 - 1), fill='#fff0a8')
            d.rectangle((x + 1, S0 - 23, x + hw - 3, S0 - 15), fill=('#a83a34', '#2f8a80', '#3a5a8a', '#d8a030', '#7a3a5a', '#4a8a4a')[(j + n // 9) % 6] if j != 1 else '#d0342c')
    d.rectangle((0, S0, w, S0 + 5), fill='#f4f4f8' if snow else '#cabcaa')
    d.rectangle((0, S0 + 5, w, h), fill='#dfe4ea' if snow else '#6c6468')
    th = min(36, 6 + n)                                             # a tree somebody planted in the first year
    if n < 44:
        d.line((97, 79, 97, 79 - th * .6), fill='#4a3424', width=3)
        if not snow:
            d.ellipse((97 - th * .38, 75 - th * 1.05, 97 + th * .38, 75 - th * .4), fill='#5a9a4c' if n % 3 else '#d88a34')
    else:
        d.rectangle((93, 73, 101, 79), fill='#8a5a34')
    if n % 3 != 1 and n not in (39, 49):                            # a car of its time
        x, c = 20 + (n * 37) % 74, ('#202830', '#7a2a2c', '#4a8aa0', '#d8b050', '#a84a30', '#dcdcdc')[min(5, n // 8)]
        d.rounded_rectangle((x, 82, x + 40, 94), 4, fill=c)
        d.rounded_rectangle((x + 8, 72 + n // 14, x + 30, 86), 4, fill=c)
        d.rectangle((x + 11, 75 + n // 14, x + 27, 82), fill='#d0e4ec')
        for q in (8, 32):
            d.ellipse((x + q - 5, 88, x + q + 5, 98), fill='#181418')

    def man(x, y, c, s=1., hair='#3a2418'):
        d.ellipse((x - 4 * s, y - 24 * s, x + 4 * s, y - 15 * s), fill='#f0c8a0')
        d.pieslice((x - 5 * s, y - 26 * s, x + 5 * s, y - 15 * s), 180, 360, fill=hair)
        d.rectangle((x - 4 * s, y - 15 * s, x + 4 * s, y - 6 * s), fill=c)
        d.rectangle((x - 3 * s, y - 6 * s, x + 3 * s, y), fill='#2c3448')
    if n == 1:                                                      # four plates on her arm
        man(48, 82, '#e85a5a', 1.3)
        for k in range(4):
            d.ellipse((54 + k * 8, 61 - k * 3, 65 + k * 8, 67 - k * 3), fill='#ffffff')
    elif n == 39:                                                   # a boy with a bag, and a bus with its door open
        d.rounded_rectangle((60, 50, 150, 90), 6, fill='#e0a83a')
        d.rectangle((84, 56, 144, 68), fill='#fff4c8')
        d.rectangle((66, 56, 78, 88), fill='#30242c')
        for q in (92, 132):
            d.ellipse((q - 8, 82, q + 8, 98), fill='#181418')
        man(50, 95, '#d8302c', 1.5, '#141018')
        d.rectangle((38, 76, 48, 88), fill='#4a6a3a')
    elif n == 21:                                                   # rose satin
        man(74, 84, '#f05a8c', 1.4)
        man(88, 84, '#3a5a8a', 1.4)
    elif n % 5 == 2:
        man(20 + (n * 13) % 100, 82, r.choice(('#3a5a8a', '#a83a34', '#e0c060', '#4a7a5a')), 1.2)
        if n < 40:
            man(30 + (n * 13) % 100, 82, r.choice(('#7a3a5a', '#e8e0d0', '#5a8a9a')), .9)
    d.rectangle((134, 14, 138, h), fill='#26303c')                  # the post of the bus stop, at the edge every year
    d.rectangle((124, 8, 143, 24), fill='#2f6a9a' if n > 15 else '#2a2a2e')
    if n == 49:                                                     # this year: evening, and the diner's light
        dk = Image.new('RGB', (w, h), '#28345c')
        im2 = Image.blend(im, dk, .55)
        im2.paste(im.crop((32, 38, 67, 76)), (32, 38))
        im = im2
    if n <= 18:
        g = im.convert('L')
        im = Image.merge('RGB', [g.point([int(min(255, v * m + o)) for v in range(256)]) for m, o in ((1.02, 22), (.88, 14), (.66, 6))])
    elif n <= 27:
        im = Image.blend(im.convert('L').convert('RGB'), im, .10)
    elif n > 40 and n != 49:
        im = Image.blend(im, Image.new('RGB', (w, h), '#6a80a0'), .05 + .016 * (n - 40))
    out = Image.new('RGBA', (w + 16, h + 16), '#f8f6ee')
    out.paste(im, (8, 8))
    return out


@art2d.cached
def forecast_png(w=420, h=200):
    im = Image.new('RGBA', (w, h), '#20342f')
    d = ImageDraw.Draw(im)
    for i, (t, s, c) in enumerate((('FORECAST: SNOW.', 78, '#f4f4ea'), ('LATER, SNOW.', 62, '#c8dcd8'))):
        d.text((18, 56 + i * 82), t, font=art2d.fit(d, t, MARK, w * (.90 if i == 0 else .66), s), fill=c, anchor='lm')
    for k in range(3):                                              # a paper flake
        a = k * math.pi / 3
        d.line((368 - 30 * math.cos(a), 144 - 30 * math.sin(a), 368 + 30 * math.cos(a), 144 + 30 * math.sin(a)), fill='#f4f4ea', width=6)
    return im


@art2d.cached
def stamps_png(w=220, h=260):
    """somebody has tried all three"""
    im = Image.new('RGBA', (w, h), '#f4ecd6')
    for i, (t, a, y, c) in enumerate((('RECEIVED', 5, 50, '#2a4a9a'), ('LOST', -7, 130, '#b8242c'), ('NEVER SEEN IT', 3, 208, '#2f6a4a'))):
        q = Image.new('RGBA', (w, 80), (0, 0, 0, 0))
        d = ImageDraw.Draw(q)
        f = art2d.fit(d, t, BEBAS, w * .74, 62)
        b = d.textbbox((w / 2, 40), t, font=f, anchor='mm')
        d.text((w / 2, 40), t, font=f, fill=c, anchor='mm')
        d.rectangle((b[0] - 8, b[1] - 7, b[2] + 8, b[3] + 7), outline=c, width=5)
        q = q.rotate(a, Image.BICUBIC)
        im.alpha_composite(q, (0, y - 40))
    return im


@art2d.cached
def slit_png(seed, late=False, w=60, h=300):
    """the evening, thirty-one floors up: cobalt, first stars, a last strip of apricot far below. late: violet black, and the town has gone to bed"""
    r = random.Random(seed)
    im = Image.new('RGB', (w, h))
    d = ImageDraw.Draw(im)
    st = ((0, (18, 34, 104)), (.55, (44, 84, 176)), (.82, (120, 150, 206)), (.92, (238, 178, 140)), (1., (104, 96, 160)))
    if late:
        st = ((0, (15, 11, 40)), (.50, (30, 24, 74)), (.80, (54, 38, 102)), (.93, (92, 58, 116)), (1., (34, 26, 62)))
    for y in range(h):
        t = y / (h - 1)
        for (a, p), (b, q) in zip(st, st[1:]):
            if a <= t <= b:
                k = (t - a) / (b - a)
                d.line((0, y, w, y), fill=tuple(int(p[i] + (q[i] - p[i]) * k) for i in range(3)))
                break
    for _ in range(9 if not late else 15):
        x, y = r.randrange(w), r.randrange(int(h * (.55 if not late else .72)))
        d.ellipse((x - 1, y - 1, x + 1, y + 1), fill='#f0f4ff')
    for _ in range(26 if not late else 9):
        x, y = r.randrange(w), h - r.randrange(18)
        d.rectangle((x, y, x + 1, y + 1), fill='#ffdc90' if not late else '#c88a50')
    return im.convert('RGBA')


@cached
def snow_mat():
    """a heap of shredded paper from a little distance: strips every way, cream, white and a little pink, blue in the hollows"""
    s = Sh('paper snow')
    p = s.xyz(s.pos())
    a = s.noise(s.vec(s.mul(p[0], 9.), s.mul(p[1], 5.), s.mul(p[2], 46.)), 1., 3, .6, 1.2)
    b = s.noise(s.vec(s.mul(p[0], 40.), s.mul(p[1], 8.), s.mul(p[2], 14.)), 1., 3, .6, 1.2)
    k = s.smooth(s.mx(a, b), .40, .60)
    col = s.mix(k, lin('#b4cadf'), lin('#fdfdfa'))
    col = s.mix(s.mul(s.smooth(s.noise(s.pos(), 3.), .55, .75), .35), col, lin('#f0e4da'))
    return s.pbr(col, .9, normal=s.bump(k, .25, .02), emit=lin('#dcecff'), estr=.07, spec=.1)


@cached
def polished(a='#667a73', b='#5b6e69', w=1.55, d=3.9):
    """large slabs in two near tones, waxed every night by somebody; soft clouds, no cracks"""
    s = Sh('polished')
    p = s.xyz(s.pos())
    cu, cv = s.ma('DIVIDE', p[0], w), s.ma('DIVIDE', p[1], d)
    odd = s.gt(s.fract(s.mul(s.add(s.floor(cu), s.floor(cv)), .5)), .25)
    n = s.noise(s.vec(p[0], s.mul(p[1], .4)), .55, 3, .5)
    col = s.times(s.mix(odd, lin(a), lin(b)), s.mix(n, (.86,) * 3, (1.12,) * 3))
    fu, fv = s.fract(cu), s.fract(cv)
    j = s.mx(s.lt(s.mn(fu, s.inv(fu)), .006), s.lt(s.mn(fv, s.inv(fv)), .008))
    col = s.mix(s.mul(j, .55), col, lin('#33443f'))
    return s.pbr(col, s.add(.17, s.mul(n, .14)), spec=.55)


# ================================================================================================= paper snow
STRIPS = ('#fffcf0', '#f8f0da', '#eef4f8', '#f8e4dc', '#fffdf6', '#e8f2f4')


def strips(r, n, at, size=.10, name='strips noink'):
    """n curled strips; at(r) -> (x, y, z)"""
    g, ms = G(name), [flat(c, .85) for c in STRIPS]
    for i in range(n):
        x, y, z = at(r)
        a, l = r.uniform(0, math.pi), size * r.uniform(.6, 1.7)
        dx, dy, q = math.cos(a) * l, math.sin(a) * l * .7, r.uniform(.01, .06)
        g.tube([(x - dx / 2, y - dy / 2, z), (x, y, z + q), (x + dx / 2, y + dy / 2, z + .004)], .0075, ms[i % 6], 4, caps=False)
    return g.build()


def drift(r, pts, front=218.4, back=F - .02, n=60, wob=.12):
    """snowdrift along a wall: pts = [(u, height in metres), ..]; its foot at screen line `front`; n strips per metre"""
    us = [p[0] for p in pts]
    x0, x1, yf = X(us[0]), X(us[-1]), D(front)
    ph = r.uniform(0, 9)
    pts = list(pts)

    def hgt(x):
        u = U(x)
        for (a, p), (b, q) in zip(pts, pts[1:]):
            if a <= u <= b:
                t = (u - a) / max(1e-6, b - a)
                t = t * t * (3 - 2 * t)
                return p + (q - p) * t
        return 0.

    def pos(u, v):
        x = x0 + (x1 - x0) * u
        h = hgt(x)
        h *= 1 + wob * math.sin(x * 5.1 + ph) + wob * .6 * math.sin(x * 11.7 + ph * 2)
        k = min(1., h / .22)
        y = back + (yf - back) * v * (.45 + .55 * k)
        return x, y, max(.004, 1.45 * h * (1 - v) ** 1.25 + .012 * math.sin(x * 23 + v * 9)) * (1. if v < 1 else 0.)
    g = G('drift')
    g.sheet(lambda u, v: pos(u, v), max(8, int((x1 - x0) * 14)), 7, snow_mat())
    g.build()

    def at(r):
        x, y, z = pos(r.random(), min(1., r.random() ** .8 * 1.08))
        return x, y + r.uniform(-.02, .0), z + .008
    strips(r, int(n * (x1 - x0)), at)


def cap(r, x0, x1, d0, d1, z, h=.06, n=40):
    """snow that lies on something: x0..x1, front d0, back d1"""
    g = G('cap noink')
    ph = r.uniform(0, 9)
    g.sheet(lambda u, v: (x0 + (x1 - x0) * u, d0 + (d1 - d0) * v, z + h * (math.sin(math.pi * u) ** .5) * math.sin(math.pi * (.08 + .84 * v)) * (.8 + .3 * math.sin(u * 9 + ph))), max(6, int((x1 - x0) * 16)), 5, snow_mat())
    g.build()
    strips(r, int(n * (x1 - x0)), lambda r: (r.uniform(x0, x1), d0 + r.uniform(-.01, .10), z + r.uniform(0., h * .7)), .08)


def icicles(K, r, u0, u1, z, d, n, name=None, ln=(.12, .5)):
    """strips that hang down from the edge of a board like icicles; name = they stir"""
    with grab() as o:
        g = G('icicles noink')
        for i in range(n):
            x, l = X(r.uniform(u0, u1)), r.uniform(*ln)
            q = r.uniform(-.03, .03)
            g.tube([(x, d - .012, z + .01), (x + q, d - .02, z - l * .5), (x - q * .6, d - .018, z - l)], .0085, flat(STRIPS[i % 6], .85), 4, caps=False)
        g.build()
    if name:
        K.sprite(name, 'sway', (u0 + u1) / 2, SY(z, d), o, amp=2.2, speed=.7)


# ================================================================================================= shelves
def scribble(g, x, z, w, h, y, r):
    g.box(x - w / 2, x + w / 2, y - .006, y, z - h / 2, z + h / 2, flat('#f0e8d2', .8))
    for k in range(2):
        l = w * r.uniform(.45, .8)
        g.box(x - w * .42, x - w * .42 + l, y - .009, y - .006, z + h * (.12 - k * .36), z + h * (.12 - k * .36) + h * .11, flat(r.choice(('#1c2c5a', '#5a1e30', '#1a1a22', '#1f4a38'))))


def carton(g, a, b, z, h, d, dp, c, r=None):
    g.box(a, b, d, d + dp, z, z + h, flat(c, .85))
    g.box(a - .006, b + .006, d - .012, d + dp, z + h * .80, z + h, flat(shade(c, .10), .85))
    if r:
        w = b - a
        scribble(g, (a + b) / 2, z + h * .50, min(w * .66, .30), h * .32, d - .001, r)
        g.box((a + b) / 2 - .035, (a + b) / 2 + .035, d - .005, d, z + h * .16, z + h * .25, flat('#2a2420', .9))


def fill(g, r, a, b, z, H, d, dp, kind):
    x = a + r.uniform(0, .04)
    if kind == 'boxes':
        pal = [r.choice(KRAFT) for _ in range(2)]
        while x < b - .22:
            w = min(b - x, r.choice((.27, .30, .34, .40)))
            carton(g, x, x + w - .015, z, min(H - .06, r.choice((.30, .33, .36, .38))), d + r.uniform(0, .05), dp - .08, r.choice(pal), r)
            x += w + (r.uniform(.05, .16) if r.random() < .12 else .004)
    elif kind == 'binders':
        c = r.choice(('#3f5f86', '#7a3844', '#c0b492', '#3c4650', '#4f7f6c', '#b88a44'))
        while x < b - .08:
            if r.random() < .10:
                c = r.choice(('#3f5f86', '#7a3844', '#c0b492', '#3c4650', '#4f7f6c', '#b88a44'))
            w, h, e = .082, .35 + r.uniform(-.01, .01), r.uniform(0, .03)
            if r.random() < .05:
                x += .09
                continue
            g.box(x, x + w - .006, d + e, d + dp - .08, z, z + h, flat(c, .6))
            g.box(x + .014, x + w - .020, d + e - .004, d + e, z + h * .50, z + h * .84, flat('#ece4cc'))
            g.box(x + .026, x + w - .032, d + e - .004, d + e, z + h * .16, z + h * .25, flat('#14181c'))
            x += w
    elif kind == 'papers':
        while x < b - .24:
            w, k, zz = r.uniform(.26, .36), r.randint(4, 9), z
            for i in range(k):
                h = r.uniform(.018, .055)
                if zz + h > z + H - .05:
                    break
                e = r.uniform(-.018, .018)
                g.box(x + e + .01, x + w + e - .01, d + r.uniform(0, .04), d + dp - .08, zz, zz + h - .003, flat(r.choice(('#efe6cc', '#e6ddc2', '#d8dede', '#e8d8b0', '#f4eedc', '#c8a878', '#b8c8cc')), .9))
                zz += h
            if r.random() < .5:                                      # red tape
                g.box(x + w / 2 - .012, x + w / 2 + .012, d - .03, d - .022, z, zz + .004, flat('#b8303a', .6))
            x += w + .02
    elif kind == 'rolls':
        n = int((b - a) / .125)
        for j in range(3):
            for i in range(n - j):
                g.lathe([(.022, -.002), (.056, -.002), (.058, .02), (.058, dp - .14)], a + .07 + i * .125 + j * .0625, d + .03 + r.uniform(0, .05), z + .06 + j * .108, flat(r.choice(('#e8dec4', '#cfd8da', '#c8ac7c', '#f0e8d4')), .85), 9, 'y')


KINDS = ('boxes', 'binders', 'boxes', 'papers', 'boxes', 'binders', 'papers', 'rolls')
LOW = [(.18, .54), (.72, .54), (1.26, .54), (1.80, .54)]                       # four boards below the names, which stand at y 139 .. 151 everywhere
NAMES = (2.36, 2.80)


def rack(K, u0, u1, n, special=None, header=None, lo=0., top=TOP, d=F, dp=.46, kinds=KINDS, t=0., first=0, back='#101a1c'):
    """rolling shelf of n bays from the floor (or from height lo) up out of the picture. special = {(bay, board): fn(g, a, b, z, H) or None = empty};
    boards 0 to 3 lie below the header, 4 .. above it. Returns the bays [(x0, x1)]"""
    r, g, x0, x1 = K.rng, G('rack'), X(u0) + .012, X(u1) - .012
    m, m2, br = green(t), green(t + .10), brass()
    W = (x1 - x0) / n
    g.box(x0, x1, d + dp - .02, d + dp, lo, top, flat(back, .9))
    zs = []
    if lo < .5:
        zs += LOW
        g.box(x0, x1, d - .015, d + dp, .07, .165, m)                # the carriage and its wheels
        for i in range(n * 2):
            g.lathe([(0, -.02), (.055, -.02), (.065, 0), (.065, .03)], x0 + (i + .5) * W / 2, d + .02, .068, steel(), 14, 'y')
        g.box(x0, x1, d - .035, d + dp, NAMES[0], NAMES[1], m)
        for z in (NAMES[0], NAMES[1] - .025):
            g.box(x0, x1, d - .045, d - .035, z, z + .025, br)
    z0 = NAMES[1] if lo < .5 else lo
    k = max(1, round((top - z0) / .47))
    zs = zs + [(z0 + (top - z0) * i / k, (top - z0) / k) for i in range(k)]
    if lo >= .5:
        g.box(x0, x1, d - .02, d + dp, lo - .10, lo - .02, m)
    for i in range(n + 1):
        a = x0 + W * i
        g.box(max(x0, a - .032), min(x1, a + .032), d - .018, d + dp - .02, max(lo, .165), top, m)
        g.box(a - .006, a + .006, d - .021, d - .018, max(lo, .165), top, flat('#152a24', .8))
    bays = []
    for i in range(n):
        a, b = x0 + W * i + .036, x0 + W * (i + 1) - .036
        bays.append((a, b))
        for j, (z, H) in enumerate(zs):
            g.box(a, b, d - .010, d + dp - .02, z - .022, z, m2)
            if special and (i, j) in special:
                q = special[(i, j)]
                if q:
                    q(g, a, b, z, H)
                continue
            fill(g, r, a, b, z, H, d + .03, dp, kinds[(i * 3 + j * 5 + first + r.randrange(2)) % len(kinds)])
    g.build()
    if header:
        p = words_png(((header, BEBAS, '#1a2a24', 1.),), '#f0e2b4', 420, 96, '#b89040')
        geo.card(p, (x0 + x1) / 2, sum(NAMES) / 2, min(1.55, (x1 - x0) * .8), .34, y=d - .052, glow=.20, name='card sharp')
    return bays


def big(a_, b_='', hand=0, c='#c0a274', k=.88):
    """a box as wide as the bay with a label that can be read"""
    def fn(g, a, b, z, H):
        d, h = F + .02, H - .09
        carton(g, a + .02, b - .02, z, h, d, .36, c)
        geo.card(label(a_, b_, hand, w=int(300 * (b - a) / 1.0), h=126), (a + b) / 2, z + h * .43, (b - a) * k, h * .72, y=d - .012, glow=.20, name='card sharp')
    return fn


# ================================================================================================= the shell
def shell(K):
    w1 = stone('#8fa6a8', .7, .35, .15, False, .1, blocks=(1.7, 1.18))
    g = G('walls')
    zl, zq = Z(112), Z(122)
    g.holes(X(-70), X(158), 0, zl, [(X(71), X(109), 0, Z(155))], 0, .45, paint('#3c6258', .5, .2, .4, under='#8a9a90'))
    g.holes(X(474), X(676), 0, TOP, [(X(u - 9), X(u + 9), Z(100), Z(-14)) for u in (514, 575, 636)], 0, .45, w1)
    g.box(X(776), X(912), 0, .45, 0, zq, paint('#3c6258', .5, .2, .4, under='#8a9a90'))
    g.holes(X(912), X(1190), 0, TOP, [(X(1022), X(1058), 0, Z(157)), (X(1014), X(1030), Z(84), Z(-14)), (X(1050), X(1066), Z(84), Z(-14))], 0, .45, w1)
    tr = green(-.15)
    for u in (159, 263, 475, 675, 777):                              # iron posts between the shelves
        g.box(X(u) - .05, X(u) + .05, F - .03, .44, 0, TOP, green(-.22))
    for a, b in ((-70, 70), (110, 158), (474, 676), (776, 912), (912, 1010), (1072, 1190)):            # skirting
        g.box(X(a), X(b), -.03, 0, 0, .16, tr)
    for a, b in ((-70, 158), (776, 912)):                            # a rail under the bridging shelves
        g.box(X(a), X(b), -.05, 0, Z(134), Z(131), brass())
    g.build()
    # the slits: evening, cold
    for i, (u, w, y1) in enumerate(((514, 9, 100), (575, 9, 100), (636, 9, 100), (1022, 8, 84), (1058, 8, 84))):
        view = slit_png(i, K.state in ('night_w', 'night_e'))
        geo.card(view, X(u), (Z(y1) + Z(-14)) / 2 - .1, .8, Z(-14) - Z(y1) + .5, y=.52, name='view noink flat').data.materials[0] = backdrop(view, 1.05)
        g = G('slit')
        for q in (-1, 1):
            g.box(X(u + q * w) - .03, X(u + q * w) + .03, -.02, .47, Z(y1), Z(-14), flat('#d8e0e0', .4))
        g.box(X(u - w) - .05, X(u + w) + .05, -.07, .50, Z(y1) - .06, Z(y1) + .02, flat('#d8e0e0', .4))
        for z in (Z(y1 - 34), Z(y1 - 68)):
            g.box(X(u - w), X(u + w), .30, .33, z - .012, z + .012, flat('#1c2a3c', .4))
        g.build()
        for q in (14, 48, 84):
            geo.light('POINT', (X(u), -.55, Z(y1 - q)), 11, '#6f9cff', .45)
        K.glow(u, y1 - 40, 34, '#8ab0ff', .10)
    # floor and rails
    ins.floor(K, polished(), path=None)
    g = G('rails')
    for a, b in ((156, 476), (674, 780)):
        for y in (-.02, -.13):
            g.box(X(a), X(b), y - .022, y + .012, 0, .018, steel())
    g.build()


# ================================================================================================= tubes
def tube(K, pts, d=-.34, r=.088, every=2.4, dark=False):
    """glass tube through screen points [(u, y), ..] with brass collars at its ends, corners and every few metres"""
    P3 = [(X(u), d, Z(y, d)) for u, y in pts]
    g = G('tube')
    gl = glass('#d4ecec', .16, .04, .10)
    hi = emit('#e8fff8', 1.2, .85)
    for i, (p, q) in enumerate(zip(P3, P3[1:])):
        L = math.dist(p, q)
        t = [(b - a) / L for a, b in zip(p, q)]
        g.tube([p, q], r, gl, 16, caps=False)
        vert = abs(t[2]) > .5
        for o, w in ((.50, .011), (-.62, .006)):                      # two lines of light say "glass" from far away
            e = (r * o, -r * .85, 0) if vert else (0, -r * .75, r * o)
            g.tube([tuple(a + b for a, b in zip(p, e)), tuple(a + b for a, b in zip(q, e))], w, hi, 5)
        n = max(1, round(L / every))
        for k in range(n + 1):
            c = [a + (b - a) * k / n for a, b in zip(p, q)]
            h = .11 if k in (0, n) else .05
            g.tube([tuple(a - b * h for a, b in zip(c, t)), tuple(a + b * h for a, b in zip(c, t))], r * (1.30 if k in (0, n) else 1.2), brass(), 16)
    for p in P3[1:-1]:
        g.ball(*p, r * 1.55, brass(), 14)
    g.build()


def capsule(K, name, u, y, to, speed, wait, c='#c8443c', d=-.34):
    vert = abs(to[1]) > abs(to[0])
    x, z = X(u), Z(y, d)
    with grab() as o:
        g = G('capsule')
        t = (0, 0, 1) if vert else (1, 0, 0)

        def seg(a, b, r, m):
            g.tube([(x + t[0] * a, d - .02, z + t[2] * a), (x + t[0] * b, d - .02, z + t[2] * b)], r, m, 14)
        seg(-.15, .15, .060, brass())
        seg(-.19, -.13, .074, flat(c, .9))
        seg(.13, .19, .074, flat(c, .9))
        seg(-.05, .05, .063, flat('#f4ead0', .7))
        g.build()
    K.sprite(name, 'drift', u, y, o, to=to, mode='pass', speed=speed, wait=wait)


def tubes(K):
    tube(K, [(-60, 130), (884, 130), (884, 142)])                    # the main line, all along the room
    tube(K, [(-60, 84), (467, 84), (467, 126)], every=3.2)
    tube(K, [(684, 126), (684, 74), (1000, 74), (1000, -40)], every=3.2)
    tube(K, [(1000, 176), (1000, 112), (1092, 112)], every=3.)     # from the shredder, bandaged
    for a, b in ((0, 0),):
        g = G('brackets')
        for u in (12, 160, 268, 330, 416, 478, 580, 672, 774):
            g.box(X(u) - .02, X(u) + .02, -.34, 0, Z(130, -.34) - .135, Z(130, -.34) - .105, brass())
        g.build()
    x, d, z = X(1092), -.34, Z(112, -.34)
    g = G('bandage')                                                 # it has a cold
    for k in range(5):
        a = -.20 + k * .085
        g.tube([(x - .30 + a, d, z), (x - .22 + a, d, z + .004 * k)], .118 + .004 * (k % 2), flat('#f0e8d8' if k % 2 else '#e0d6c4', .95), 14)
    g.tube([(x - .20, d - .11, z + .06), (x - .10, d - .14, z + .13)], .012, flat('#f0e8d8', .95), 5)
    g.tube([(x, d, z), (x, d, z - .16)], .115, brass(), 16)
    g.lathe([(.115, 0), (.16, -.08), (.15, -.08), (.10, 0)], x, d, z - .16, brass(), 18)
    g.build()
    capsule(K, 'post1', 8, 130, [868, 0], 420, [3, 8])
    capsule(K, 'post2', 462, 84, [-470, 0], 340, [5, 12], '#3f7ab0')
    capsule(K, 'post3', 692, 74, [300, 0], 380, [4, 11], '#e0b040')
    capsule(K, 'post4', 684, 120, [0, -42], 160, [6, 13], '#3f9a6c')
    capsule(K, 'post5', 1000, 172, [0, -54], 150, [7, 15])


# ================================================================================================= x 0 .. 158: the lift, the clerks
def left(K):
    r = K.rng
    rack(K, -70, 158, 6, lo=Z(112) + .1, t=-.05)
    put(duty_png(), 36, 164, 42, 44)
    g = G('duty frame')
    x0, x1, z0, z1 = X(13.5), X(58.5), Z(187.5), Z(140.5)
    g.box(x0, x1, -.022, 0, z0, z1, wood('#5a3a28', rough=.4))
    g.box(X(15), X(57), -.10, -.02, z0 - .05, z0, wood('#6a4630', rough=.4))
    g.tube([(X(52), -.09, z0 + .02), (X(56), -.09, z0 + .16)], .012, flat('#e0b040'), 6)
    # the lift: black granite, brass leaves, a half-moon dial
    b, k = brass(), flat('#1c2226', .2, .6)
    a0, a1, zt = X(71), X(109), Z(155)
    for p, q in ((a0 - .14, a0), (a1, a1 + .14)):
        g.box(p, q, -.06, .42, 0, zt + .14, k)
    g.box(a0 - .14, a1 + .14, -.07, .42, zt, zt + .14, k)
    m = (a0 + a1) / 2
    leaf_ = flat('#d0a250', .30, .5, .35)
    for p, q in ((a0, m - .006), (m + .006, a1)):
        g.box(p, q, .30, .36, 0, zt, leaf_)
        g.box(p + .07, q - .07, .285, .30, .16, zt - .14, flat('#a87c34', .35, .5, .35))
        for i in range(3):                                           # pages, engraved
            z = .40 + i * .56
            g.box(p + .16, q - .16, .275, .285, z, z + .38, leaf_)
            for j in range(4):
                g.box(p + .20, q - .20, .270, .275, z + .06 + j * .08, z + .075 + j * .08, flat('#5a4018', .5))
    g.box(m - .006, m + .006, .32, .34, 0, zt, flat('#0c0c10'))
    g.quadz(a0, a1, -.05, .42, .006, flat('#2a3034', .3))
    zc = zt + .16
    g.ring(m, 0, zc, 0, .43, -.10, -.02, k, 30, 0, math.pi)
    g.ring(m, 0, zc, .40, .44, -.115, -.09, b, 30, 0, math.pi)
    g.ring(m, 0, zc, .0, .385, -.108, -.10, emit('#ffe9b0', 2., 1.25), 30, 0, math.pi)
    for i in range(9):
        t = math.pi * (i + .5) / 9
        g.rod((m + .32 * math.cos(t), -.112, zc + .32 * math.sin(t)), (m + .37 * math.cos(t), -.112, zc + .37 * math.sin(t)), .010, flat('#2a1c10'), 4)
    g.tube([(m, -.118, zc + .02), (m + .31 * math.cos(.16), -.118, zc + .31 * math.sin(.22))], [.018, .006], flat('#a81c24'), 6)
    g.build()
    put(words_png((('31', SLAB, '#2a1c10', 1.),), None, 120, 90), 87.5, 146.5, 9, 6.6, d=-.122, glow=.0)
    # a coat stand with one umbrella
    g = G('coat stand')
    x, d, w = X(136), -.34, wood('#5a3222', rough=.35, along='z')
    g.lathe([(.03, 0), (.036, .4), (.024, .9), (.03, 1.6), (.045, 1.72), (.02, 1.80), (0, 1.84)], x, d, .10, w, 12)
    for t in (.3, 2.4, 4.4):
        g.tube([(x, d, .22), (x + .20 * math.cos(t), d + .16 * math.sin(t), .10), (x + .27 * math.cos(t), d + .2 * math.sin(t), .01)], .020, w, 6)
    for s in (-1, 1):
        g.tube([(x, d, 1.66), (x + s * .13, d - .03, 1.60), (x + s * .20, d - .04, 1.72)], .015, w, 6)
    u = x + .17
    g.tube([(u + .03, d - .05, 1.52), (u + .05, d - .05, 1.62), (u + .01, d - .05, 1.68), (u - .03, d - .05, 1.62)], .013, wood('#8a5a34'), 6)
    g.lathe([(.012, 0), (.055, -.14), (.045, -.66), (.008, -.76), (.006, -.84)], u + .03, d - .05, 1.52, cloth('#8a2a3a', '#6a1c2c', .05), 10)
    g.build()
    # a sledge made of a filing tray
    g = G('sledge')
    x, d = X(28), -.36
    for q in (-.10, .10):
        g.tube([(x - .34, d + q, .02), (x + .30, d + q, .02), (x + .42, d + q, .10), (x + .40, d + q, .18)], .014, flat('#c8443c', .4), 6)
    g.box(x - .30, x + .28, d - .13, d + .13, .07, .10, steel())
    g.box(x - .30, x + .28, d - .14, d - .125, .07, .19, steel())
    g.tube([(x + .40, d, .18), (x + .56, d - .06, .06), (x + .72, d - .04, .02)], .010, flat('#d8c49a'), 5)
    g.build()
    drift(r, [(-60, .34), (-10, .30), (16, .10), (48, .05), (62, .0)], back=-.04, n=70)
    drift(r, [(112, .0), (122, .10), (146, .26), (160, .30)], back=-.04, n=70)


# ================================================================================================= x 158 .. 262: MISSING
def missing(K):
    r = K.rng
    loud = {(2, 3): 'WHERE IS IT?', (1, 1): 'LOST. AGAIN.', (1, 2): 'FOUND ANY?', (2, 1): 'MY WHOLE YEAR'}

    def files(i, j):
        def fn(g, a, b, z, H):
            x, k = a + .01, 0
            while x < b - .10:
                w = r.choice((.09, .11, .13))
                h = r.uniform(.36, .42)
                c = r.choice(('#5f7892', '#54708c', '#6c86a0', '#c4a878', '#4c6480'))
                g.box(x, x + w - .008, F + .05 + r.uniform(0, .03), F + .40, z, z + h, flat(c, .75))
                g.box(x + .012, x + w - .020, F + .040, F + .05, z + h * .78, z + h * .90, flat('#e8dcb8'))
                geo.card(slip_png(k % 4), x + w / 2 + r.uniform(-.008, .008), z + .16, .068, .20, y=F + .028, rot=r.uniform(-.14, .14), glow=.16, name='card noink')
                x, k = x + w, k + 1
            t = loud.get((i, j))
            if t:
                geo.card(price_png(t), (a + b) / 2 + .02, z + .20, .92, .36, y=F - .02, rot=r.uniform(-.06, .06), glow=.26, name='card sharp')
        return fn
    rack(K, 160, 262, 3, {(i, j): files(i, j) for i in range(3) for j in range(4)}, t=.02)
    x, z = X(211), Z(145, F)
    g = G('missing')
    g.box(x - 1.45, x + 1.45, F - .085, F - .04, z - .215, z + .215, flat('#7a1c26', .3))
    g.box(x - 1.49, x + 1.49, F - .070, F - .05, z - .25, z + .25, brass())
    g.build()
    put(words_png((('MISSING', SLAB, '#fff0c8', 1.),), '#96222e', 640, 96, lead=.80), 211, 145, 80, 11.2, d=F - .092, glow=.24)
    drift(r, [(158, .28), (178, .16), (206, .10), (238, .20), (264, .34)], n=75)
    icicles(K, r, 164, 258, LOW[2][0] - .02, F, 9, ln=(.08, .2))


# ================================================================================================= x 262 .. 474: A to G
def a_to_g(K):
    r = K.rng

    def sent(g, a, b, z, H):                                        # nothing has ever been sent
        big('APOLOGIES,', 'SENT', 1, '#d8ccb0')(g, a, b, z - .0, H)

    rack(K, 264, 334, 2, {(0, 3): big('APOLOGIES,', 'DRAFTS OF', 1), (1, 3): sent, (0, 1): big('CATS,', 'EVIDENCE BY', 0, '#a88858'), (1, 1): big('DOGS,', 'LETTERS FROM', 3)}, header='A - G', first=3)
    g = G('drafts')                                                  # they do not fit in any more
    a, b, z = X(265) + .06, X(299) - .06, LOW[3][0] + .45
    for i in range(22):
        g.box(a + r.uniform(0, .5), a + .5 + r.uniform(0, .45), F + .0 + r.uniform(0, .05), F + .3, z + i * .0035, z + i * .0035 + .003, flat(r.choice(('#f4eedc', '#e6ddc2', '#e4ecec')), .9))
    g.build()
    # some evidence is still in there
    with grab() as o:
        g = G('tail')
        x, z = X(297), LOW[1][0] + .42
        g.tube([(x, F - .01, z), (x + .05, F - .07, z - .02), (x + .07, F - .08, z - .16), (x + .03, F - .08, z - .28), (x + .06, F - .08, z - .37), (x + .13, F - .08, z - .40)], [.030, .033, .032, .030, .026, .014], flat('#e08a3c', .95), 9)
        g.build()
    K.sprite('tail', 'sway', 297, SY(LOW[1][0] + .42, F), o, amp=9, speed=1.3)
    with grab() as o:
        d = -.16
        put(words_png((('HANDLE', BEBAS, '#8a1c24', 1.), ('WITH CARE', BEBAS, '#8a1c24', 1.)), '#fff2c4', 260, 124, '#8a1c24'), 300, 174.5, 27, 12.5, d=d, glow=.24)
        g = G('string')
        for q in (-.38, .38):
            g.tube([(X(300) + q, d + .004, Z(168.5, d)), (X(300), d + .004, Z(161, d))], .008, flat('#c8343c'), 5)
        g.build()
    K.sprite('care', 'sway', 300, 161, o, amp=1.8, speed=.8)
    # the gap: a second row, and what the staff keep behind it
    gap(K)
    rack(K, 334, 414, 2, lo=Z(108) + .06, t=-.10)
    rack(K, 414, 474, 2, {(0, 3): big('EVICTIONS,', 'POLITE', 2, '#8fa4a8'), (1, 3): big('GHOSTS,', 'DENIED', 0), (0, 2): big('FAVORS,', 'OWED TO US', 3), (1, 2): big('FAVORS,', 'OWED', 3, '#d0c8b0')}, header='MORE G', first=5)
    drift(r, [(262, .34), (284, .12), (316, .12), (333, .0)], n=75)
    drift(r, [(415, .0), (430, .30), (452, .30), (478, .12)], n=75)
    icicles(K, r, 418, 470, LOW[2][0] - .02, F, 7, name='ice1', ln=(.10, .30))
    icicles(K, r, 268, 330, NAMES[0], F - .04, 8, name='ice2', ln=(.06, .16))


def gap(K):
    r = K.rng
    g = G('behind')
    x0, x1 = X(334), X(414)
    g.box(x0 - 2.5, x1 + 2.5, 3.6, 3.7, 0, TOP, paint('#2c4a4a', .6, .1, .5))
    g.box(x0 - .03, x0, .3, 3.6, 0, TOP, flat('#16262a'))
    g.box(x1, x1 + .03, .3, 3.6, 0, TOP, flat('#16262a'))
    # STAFF BEACH, at d 2.7
    d, x = 2.7, X(351)
    g.box(X(330), X(385), 3.5, 3.58, 0, 4.4, flat('#f0b46a', .9))
    g.lathe([(0, -.02), (.36, -.02), (.36, .0)], X(343.5), 3.44, 1.22, emit('#ffe27a', 3., 2.1), 26, 'y')
    g.quadz(X(330), X(385), 1.95, 3.5, .012, flat('#e8d09a', .95))
    for s in (0, .52):                                               # the deck chair
        g.tube([(x - .35, d + s, .04), (x + .42, d + s, .98)], .024, wood('#c88a4c'), 6)
        g.tube([(x + .36, d + s, .04), (x - .32, d + s, .60)], .024, wood('#c88a4c'), 6)
    cl = cloth('#e8503c', '#fff0d8', .13)
    g.sheet(lambda u, v: (x - .32 + .74 * u, d + .02 + .48 * v, .58 + .42 * u - .34 * math.sin(math.pi * u) ** .8), 12, 3, cl)
    g.lathe([(.17, 0), (.17, .012), (.085, .02), (.08, .10), (0, .115)], x + .40, d + .2, .96, flat('#f4dc90', .9), 16)
    p = X(370)                                                       # a palm of green forms
    g.tube([(p, d + .3, 0), (p - .06, d + .3, .8), (p - .02, d + .3, 1.75)], [.07, .055, .045], flat('#a87c4c', .9), 9)
    for k in range(11):
        t = k * 2 * math.pi / 11
        g.tube([(p, d + .3, 1.75), (p + .30 * math.cos(t), d + .3 + .2 * math.sin(t), 1.95 + .08 * math.sin(t)), (p + .62 * math.cos(t), d + .3 + .3 * math.sin(t), 1.62 + .1 * math.sin(t))], [.02, .05, .008], flat(('#4aa860', '#7ac870', '#3a9058')[k % 3], .8), 4)
    g.build()
    geo.card(words_png((('STAFF BEACH', MARK, '#1a5a8a', 1.),), '#fff6d8', 300, 70, '#c88a4c'), X(357), Z(141, 2.6), 1.42, .36, y=2.6, rot=.03, glow=.45, name='card sharp')
    geo.light('POINT', (X(348), 2.7, 2.7), 60, '#ffc860', .2)
    geo.light('AREA', (X(362), 1.0, 5.2), 60, '#ffe8c0', 1.6, (0, 0, 0), .8)
    q, a, e = G('second row'), X(381), X(414) + .3
    q.box(a, e, 2.36, 2.38, .05, 7., flat('#101a1c'))
    q.box(a, e, 1.99, 2.36, .05, .16, green())
    for x_ in (a, X(414) - .03):
        q.box(x_, x_ + .06, 1.985, 2.38, .10, 7., green())
    rs = random.Random(45)
    for k in range(14):
        q.box(a, e, 1.99, 2.36, .16 + k * .47, .18 + k * .47, green(.1))
        fill(q, rs, a + .06, X(414) - .02, .18 + k * .47, .47, 2.02, .36, ('binders', 'boxes', 'rolls', 'papers')[k % 4])
    q.build()
    geo.light('AREA', (X(396), .6, 3.6), 16, '#ffe6ae', .8, (math.radians(50), 0, 0), .4)
    # the shelf in front of it rolls aside now and then
    W = 1.72
    with grab() as o:
        q, a = G('roller'), X(334) - .20
        m, D_ = green(.06), 1.55
        q.box(a, a + W, D_ + .36, D_ + .38, .10, 7., flat('#101a1c'))
        q.box(a, a + W, D_ - .01, D_ + .38, .05, .16, m)
        for e in (a, a + W / 2, a + W):
            q.box(e - .03, e + .03, D_ - .015, D_ + .38, .10, 7., m)
        rr = random.Random(44)
        for k in range(14):
            z = .18 + k * .47
            q.box(a, a + W, D_ - .01, D_ + .36, z - .02, z, green(.14))
            for e in (0, 1):
                fill(q, rr, a + .04 + e * W / 2, a + W / 2 - .04 + e * W / 2, z, .47, D_ + .02, .36, ('boxes', 'binders', 'papers')[(k + e) % 3])
        q.build()
        geo.card(words_png((('NOTHING HERE', PAC, '#1f4a38', 1.),), '#f2ead4', 330, 80, '#b89040'), a + W / 2 + .06, Z(152, D_), 1.30, .32, y=D_ - .025, glow=.25, name='card sharp')
    pos = (0., .07, .25, .50, .76, .94, 1., 1., 1., 1., 1.)
    far = X(381) - X(334) + .22

    def pose(i):
        for q in o:
            q.location.x = q.get('x0', None) or 0.
            q.delta_location.x = pos[i] * far
    K.anim('roller', (335, 413, 112, 206), len(pos), 5, pose, mode='pingpong', wait=[7, 14])
    s = random.Random(9)
    drift(s, [(334, .0), (350, .07), (392, .08), (414, .0)], front=214.6, back=.60, n=60)


# ================================================================================================= x 474 .. 676: forty-nine photographs
def photos(K):
    r = K.rng
    g = G('frames')
    x0, dx, y0, dy = 502.5, 17.6, 145.6, 12.7
    fw, fh = 15.9, 11.7
    k1, k2 = flat('#20282c', .35), flat('#6a5430', .4)
    for i in range(50):
        c, w = i % 10, i // 10
        u, y = x0 + c * dx, y0 + w * dy
        a, b, z0, z1 = X(u - fw / 2), X(u + fw / 2), Z(y + fh / 2), Z(y - fh / 2)
        if i == 49:                                                  # next year
            g.box(X(u) - .012, X(u) + .012, -.05, 0, Z(y - 4) - .012, Z(y - 4) + .012, brass())
            g.box(a + .02, b - .02, -.002, 0, z0 + .02, z1 - .02, flat('#a4b8ba', .8))
            continue
        tilt = -.09 if i == 38 else 0.                               # one of them has been taken down and looked at
        g.box(a, b, -.030, 0, z0, z1, k1 if i != 38 else k2)
        put(kettle_png(i + 1), u, y, fw - 1.3, fh - 1.3, d=-.036, rot=0., glow=.24)
    g.box(X(490), X(673), -.045, 0, Z(208.6), Z(207.4), brass())
    g.build()
    put(words_png((('KETTLE STREET, FROM THE BUS STOP', BEBAS, '#2a2014', 1.),), '#e4c67c', 760, 84, '#8a6428'), 575, 119, 112, 11, glow=.20)
    # the bus stop itself has come up here too
    g = G('bus stop')
    x, d = X(482), -.30
    g.lathe([(.20, 0), (.20, .05), (.05, .09), (.032, .14), (.032, 2.62), (.045, 2.66), (0, 2.72)], x, d, 0, paint('#2c4a5c', .45, .5, .6, under='#8a5a3a'), 14)
    g.box(x - .27, x + .27, d - .055, d - .035, Z(158, d), Z(141, d), paint('#2f6a9a', .4, .5, .5, under='#8a5a3a'))
    g.build()
    put(words_png((('BUS', BEBAS, '#ffffff', 1.1), ('STOP', BEBAS, '#ffffff', 1.1), ('KETTLE ST', BEBAS, '#ffe070', .7)), '#2f6a9a', 150, 168, '#f4f4f0'), 482, 149.5, 14, 16, d=d - .06, glow=.20)
    put(words_png((('ON LOAN.', PAC, '#1f4a38', 1.),), '#f6f0dc', 200, 70), 482, 166, 13, 4.6, d=d - .05, rot=-.06, glow=.2)
    drift(r, [(474, .12), (492, .16), (520, .07), (560, .04), (610, .06), (648, .12), (678, .26)], back=-.04, n=60)
    pool = geo.light('AREA', (X(585), -1.6, Z(120, -1.6) + .4), 60, '#fff2d4', 5.4, (math.radians(38), 0, 0), .3)
    pool.data.spread = 2.2
    K.glow(585, 172, 60, '#fff4dc', .10)


# ================================================================================================= x 676 .. 776: H to P, mostly P
def promises(K):
    r = K.rng
    sp = {}
    cs = ('#c0a274', '#b0925f', '#8fa4a8', '#d0c8b0', '#a88858')

    def other(i, j):
        if j in (1, 3):
            return big('PROMISES,', 'OTHER', (i + j) % 4, cs[(i * 2 + j) % 5])

        def fn(g, a, b, z, H):
            for q in range(3):
                w = (b - a) / 3
                c = cs[(i + j + q) % 5]
                carton(g, a + q * w + .008, a + (q + 1) * w - .008, z, H - .10, F + .02, .36, c)
                f, ink = HANDS[(q + j) % 4]
                geo.card(words_png((('OTHER', f, ink, 1.),), '#f2ead4', 130, 70, '#b8a888'), a + (q + .5) * w, z + .18, w * .80, .20, y=F + .006, glow=.18, name='card sharp')
        return fn
    for i in range(3):
        for j in range(5 + 14):
            sp[(i, j)] = other(i, j)
    sp[(0, 2)] = sp[(0, 3)] = None
    sp[(0, 1)] = big('LAUGHTER,', 'COMPLAINTS ABOUT', 2, '#8fa4a8', .92)
    sp[(0, 0)] = big('HOPE,', 'RETURNED TO SENDER', 1, '#d0c8b0', .92)
    bays = rack(K, 676, 776, 3, sp, header='H - P')
    # one thin folder, in a niche of its own
    a, b = bays[0]
    m, z = (a + b) / 2, LOW[2][0]
    g = G('kept')
    g.box(a, b, F + .30, F + .32, z, NAMES[0], flat('#2c5a50', .9))
    g.box(a, b, F + .02, F + .30, z + .52, z + .55, green(.1))
    g.box(m - .30, m + .30, F + .10, F + .28, z, z + .05, wood('#6a4028', rough=.3))
    g.slab([(m - .22, z + .05), (m + .22, z + .05), (m + .22, z + .37), (m + .06, z + .37), (m + .03, z + .40), (m - .17, z + .40), (m - .22, z + .37)], F + .20, F + .222, flat('#f0cc78', .7))
    g.box(m - .012, m + .012, F + .188, F + .20, z + .05, z + .39, flat('#c02c38', .6))
    g.box(m - .20, m + .20, F + .02, F + .08, z + .985, z + 1.01, brass())
    for q in range(4):                                               # the rest of the niche: dust, and room for more
        g.box(a + .08 + q * .26, a + .10 + q * .26, F + .1, F + .28, z + .55, z + .75, green(.05))
    g.build()
    geo.card(words_png((('PROMISES,', OLEO, '#5a1e30', 1.), ('KEPT', OLEO, '#5a1e30', 1.)), '#fff4d4', 340, 140, '#c89a3c'), m, z + .77, .98, .40, y=F - .01, glow=.34, name='card sharp')
    geo.light('AREA', (m, F + .06, z + .50), 5.5, '#ffd89a', .8, (math.radians(12), 0, 0), .1)
    K.glow(U(m), 172, 20, '#ffdca0', .14)
    drift(r, [(674, .20), (694, .05), (724, .06), (756, .16), (778, .22)], n=75)
    icicles(K, r, 712, 772, LOW[3][0] - .02, F, 7, name='ice3', ln=(.08, .22))
    # the ladder
    g = G('ladder')
    w = wood('#a8743c', rough=.45, along='z')
    x, L = X(748), 5.6
    for q in (-.20, .20):
        g.tube([(x + q, F - .42, .02), (x + q, F - .06, L)], .024, w, 6)
    for k in range(17):
        t = (k + .7) / 17.4
        g.rod((x - .20, F - .42 + .36 * t, L * t), (x + .20, F - .42 + .36 * t, L * t), .015, w, 6)
    g.tube([(X(676), F - .06, L), (X(776), F - .06, L)], .018, brass(), 7)
    g.build()


# ================================================================================================= x 776 .. 912: licences, two hooks, the desk
def licences(K):
    r = K.rng
    done = K.state in ('quill_done', 'line_dead')
    rack(K, 776, 912, 4, lo=Z(122) + .10, first=2, t=.0)
    x0, w, h, z0, d = X(780), .385, .43, .14, -.42
    g = G('licences')
    m, m2 = wood('#6a4028', rough=.35), wood('#8a5a38', rough=.35)
    x1, zt = x0 + 3 * w + .06, z0 + 4 * h + .06
    g.box(x0 - .02, x1 + .02, d + .03, 0, 0, z0, m)
    g.box(x0, x1, d + .02, 0, z0, zt, m)
    g.box(x0 - .03, x1 + .03, d - .02, 0, zt, zt + .04, m)
    for i, t in enumerate('ABCDEFGHIJKL'):
        a, z = x0 + .03 + (i % 3) * w, z0 + .03 + (3 - i // 3) * h
        o = .30 if done and t == 'C' else 0.
        f = d - o
        g.box(a + .012, a + w - .012, f, d + .03, z + .012, z + h - .012, m2)
        if o:
            g.box(a + .03, a + w - .03, f + .02, d, z + h - .016, z + h - .008, flat('#1a1210', .9))
            for k in range(7):
                g.box(a + .05, a + w - .05, f + .04 + k * .034, f + .05 + k * .034, z + .1, z + h + .02 + .02 * (k % 2), flat('#f4e8c8' if k % 3 else '#c8dce0', .9))
        c = '#f4ead0'
        if t == 'L':                                                 # everybody looks under L
            c = '#a89878'
            for k in range(16):
                g.lathe([(0, -.002), (r.uniform(.014, .026), -.002)], a + w / 2 + r.gauss(0, .09), f - .002, z + .15 + r.gauss(0, .05), flat('#2a1a14', .9), 9, 'y')
        geo.card(words_png(((t, SLAB, '#3a1a1c', 1.),), c, 80, 80, '#b08a40'), a + w / 2, z + h * .66, .20, .19, y=f - .006, glow=.20, name='card sharp')
        g.tube([(a + w / 2 - .06, f, z + .11), (a + w / 2 - .05, f - .035, z + .10), (a + w / 2 + .05, f - .035, z + .10), (a + w / 2 + .06, f, z + .11)], .011, brass(), 5)
        if t == 'C' and not done:
            q = flat('#dce4e4', .9)
            for k in range(5):
                g.rod((a + w - .02, f - .004, z + h - .02), (a + w - .24 + k * .055, f - .004, z + h - .02 - .05 * k), .0035, q, 3)
            for k in (.45, .8):
                g.tube([(a + w - .02 - .22 * k, f - .005, z + h - .03), (a + w - .02 - .15 * k, f - .005, z + h - .02 - .15 * k), (a + w - .03, f - .005, z + h - .02 - .20 * k)], .0035, q, 3)
    g.build()
    put(words_png((('LICENCES', BEBAS, '#f4dc98', 1.),), '#4a2a1c', 300, 74, '#c89a48'), (U(x0) + U(x1)) / 2, SY(zt + .20, -.03), 36, 8.2)
    # two hooks
    for u, s in ((826, 0), (842, 1)):
        put(words_png((('HARROW', BEBAS, '#2a2014', 1.), ('OR STONE', BEBAS, '#2a2014', 1.)), '#e4c67c', 150, 84, '#8a6428'), u, 143.4, 14, 7.6, glow=.18)
        x, z = X(u), Z(151)
        g = G('hook')
        g.box(x - .05, x + .05, -.02, 0, z - .06, z + .06, brass())
        g.tube([(x, -.02, z), (x, -.10, z - .02), (x, -.12, z + .05)], .014, brass(), 6)
        if not done:                                                 # bottle green, both of them, both enormous
            c, c2 = cloth('#1f5a42'), flat('#123828', .8)
            q = -.13
            g.slab([(x - .25, z - 1.02), (x + .25, z - 1.02), (x + .27, z - .30), (x + .20, z - .10), (x + .05, z - .02), (x - .05, z - .02), (x - .20, z - .10), (x - .27, z - .30)], q, q + .11, c)
            g.slab([(x - .29, z - .92), (x - .20, z - .94), (x - .19, z - .16), (x - .25, z - .16)], q - .035, q + .05, c)
            g.slab([(x + .20, z - .94), (x + .29, z - .92), (x + .25, z - .16), (x + .19, z - .16)], q - .035, q + .05, c)
            g.slab([(x - .07, z - .04), (x, z - .42), (x + .07, z - .04)], q - .006, q, flat('#f0ead8', .8))
            for k in (-1, 1):
                g.slab([(x + k * .07, z - .04), (x + k * .13, z - .14), (x + k * .01, z - .44)][::-k], q - .014, q - .004, c2)
            g.box(x - .004, x + .004, q - .010, q - .002, z - 1.0, z - .44, c2)
            for k in range(3):
                g.lathe([(0, -.012), (.016, -.010), (.016, 0)], x + .03, q - .004, z - .52 - k * .15, brass(), 8, 'y')
        g.build()


def desk(K):
    r = K.rng
    d = -.10                                                         # the end of the line: a station with three mouths
    g = G('station')
    x0, x1, z0, z1 = X(869), X(907), Z(178, d), Z(143, d)
    g.box(x0, x1, d, 0, z0, z1, wood('#6a4028', rough=.35))
    g.box(x0 - .03, x1 + .03, d - .02, 0, z1, z1 + .05, brass())
    g.box(x0 - .03, x1 + .03, d - .16, 0, z0 - .04, z0, brass())
    for i in range(3):
        x, z = x0 + (i + .5) * (x1 - x0) / 3, z1 - .42
        g.lathe([(.10, -.02), (.17, -.05), (.17, -.03), (.13, 0)], x, d, z, brass(), 22, 'y')
        g.lathe([(0, -.012), (.13, -.012), (.13, 0)], x, d, z, flat('#0c1214', .4), 20, 'y')
        if i == 2:                                                   # one has got stuck
            g.lathe([(0, -.16), (.075, -.16), (.075, .0)], x, d, z, flat('#c8443c', .9), 14, 'y')
            g.lathe([(0, -.165), (.045, -.165)], x, d, z, brass(), 12, 'y')
        t = ('IN', 'OUT', 'OH NO')[i]
        geo.card(words_png(((t, BEBAS, '#2a2014', 1.),), '#e4c67c', 110, 60), x, z - .30, .34, .19, y=d - .012, glow=.2, name='card sharp')
    with grab() as o:
        b = G('station lamp')
        b.ball((x0 + x1) / 2, d - .06, z1 + .10, .045, emit('#ff5a40', 9, 3.), 10)
        b.build()
        geo.light('POINT', ((x0 + x1) / 2, d - .18, z1 + .10), 3, '#ff6a50', .05)
    K.flicker('station', (876, 900, 130, 152), o, 'blink', period=2.6, duty=.35)
    g.build()
    put(stamps_png(), 859, 158, 16, 22, rot=.04)
    if K.state == 'line_dead':                                       # everything is still there but the telephone
        x, d, w, o = X(880), D(224), .62, .012                      # a finger larger than the prop, whose shadow stays in the set
        g = G('desk')
        m, c, m2 = paint('#35584a', .4, .35, .4, under='#8a9088'), chrome(), paint('#41695a', .4, .3, .3, under='#8a9088')
        g.box(x - w - o, x + w + o, d + .02 - o, d + .60 + o, .70 - o, .745 + o, m)
        g.box(x - w - o, x + w + o, d - .002, d + .006, .712, .738, c)
        g.box(x + .14 - o, x + w - .02 + o, d + .04 - o - .005, d + .58 + o, .035, .688, m)
        for k in range(3):
            g.box(x + .17 - o, x + w - .05 + o, d + .010, d + .024, .08 + k * .205, .265 + k * .205, m2)
            g.box(x + .30, x + .44, d - .004, d + .010, .165 + k * .205, .188 + k * .205, c)
        for q in (d + .06, d + .56):
            g.box(x - w + .02 - o, x - w + .06 + o, q - .02 - o, q + .02 + o, 0, .688, m)
        g.box(x - .07, x + .17, d + .20, d + .42, .757, .760, flat('#8ab09c', .5))                    # a clean square in the dust
        g.box(x - .54, x - .26, d + .11, d + .47, .757, .772, wood('#8a5a34'))
        for k in range(5):
            g.box(x - .52 + .008 * (k % 3), x - .28 + .008 * (k % 2), d + .13, d + .45, .775 + k * .012, .784 + k * .012, flat(['#f4ecd8', '#f0e4b8', '#e8ece8'][k % 3], .8))
        g.tube([(x + w + .02, d + .06, .72), (x + w + .04, d + .05, .40), (x + w - .02, d + .02, .16), (x + w + .06, d, .10)], .013, flat('#17141a', .4), 6)
        g.build()
    ins.desk_lamp(K, 853, z=Z(195, -.10), d=-.16, style='banker', c='#2f9a62', power=10, at=(X(853), -.16, Z(192, -.16)))
    g = G('ledge')
    g.box(X(846), X(862), -.28, 0, Z(192, -.16) - .03, Z(192, -.16), wood('#6a4028', rough=.35))
    g.build()
    drift(r, [(778, .0), (800, .0), (816, .10), (836, .22), (858, .12), (880, .10), (914, .34)], back=-.04, n=65)


# ================================================================================================= x 912 .. 1120: the shredder's corner, the private stairs
def right(K):
    r = K.rng
    deep = K.state in ('snow_deep', 'stairs_open', 'line_dead')
    g = G('board')
    g.box(X(922), X(980), -.03, 0, Z(167.5), Z(140.5), wood('#7a4a30', rough=.5))
    g.box(X(926), X(976), -.09, -.03, Z(168.5), Z(167), wood('#7a4a30', rough=.5))
    g.box(X(960), X(964), -.08, -.05, Z(167), Z(165.6), flat('#f4f4ea'))
    g.build()
    put(forecast_png(), 951, 154, 54, 24.5, d=-.036, glow=.18)
    k = 1.9 if deep else 1.
    with own(K, 61):
        drift(K.rng, [(912, .34), (925, .38), (944, .52 * k), (966, .62 * k), (986, .46 * k), (1000, .22), (1010, .08), (1016, 0.)], back=-.04, front=219, n=150, wob=.05)
    g, x, d = G('cyclone'), X(957), -.55                                # it blows the dust out of the paper, and some of the paper too
    ga, br = paint('#7f9a98', .4, .2, .4, under='#5a4a40'), brass()
    z = Z(92, d)
    g.lathe([(.07, 0), (.09, .06), (.46, 1.25), (.50, 1.32), (.50, 2.35), (.44, 2.46), (0, 2.52)], x, d, z, ga, 30)
    for q in (1.30, 2.34):
        g.lathe([(.505, 0), (.53, .01), (.53, .05), (.505, .06)], x, d, z + q, br, 30)
    g.tube([(x, d, z + 2.4), (x, d, TOP)], .13, ga, 14)
    g.tube([(x + .4, d + .1, z + 2.1), (X(1000), d + .1, z + 2.1)], .12, ga, 14)
    g.tube([(x, d, z), (x, d, z - .22)], .055, cloth('#d8ccb0'), 10)
    for k in range(9):
        t = -2.7 + k * .28
        g.ball(x + .50 * math.cos(t), d + .50 * math.sin(t), z + 1.45, .018, br, 6)
    g.build()
    put(words_png((('DAILY FILING', BEBAS, '#8a1c24', 1.), ('4 TONS', BEBAS, '#8a1c24', 1.)), '#f0e6c8', 260, 130, '#8a1c24'), 957, SY(z + 1.85, d - .52), 20, 11, d=d - .53, glow=.18)
    # marble begins
    M = marble('#e2e2dc', '#8a98a8', .9, .12)
    g = G('portal')
    a0, a1, zt = X(1022), X(1058), Z(157)
    for p, q in ((a0 - .36, a0), (a1, a1 + .36)):
        g.box(p, q, -.10, .44, 0, Z(140), M)
        g.box(p - .04, q + .04, -.14, .0, 0, .22, M)
    g.box(a0, a1, -.10, .44, zt, Z(140), M)
    g.box(a0 - .46, a1 + .46, -.20, .0, Z(140), Z(136), M)
    g.box(a0 - .40, a1 + .40, -.16, .0, Z(141.4), Z(140), brass())
    g.build()
    text('PRIVATE', X(1040), Z(149.6, -.10), .24, flat('#1c2226', .3), 'BebasNeue-Regular.ttf', y=-.125, ext=.012, bev=.002, width=1.24, name='private sharp')
    text('greyline', X(1040), Z(96), .30, flat('#b4c4cc', .3), 'Barlow-Bold.ttf', y=-.03, ext=.02, bev=.003, width=1.5, name='greyline sharp')
    g = G('stairs')
    lac, b = paint('#1a1c22', .16, .05, .1, coat=.6), brass()
    if K.state == 'stairs_open':                                     # white, cold, and up
        for i in range(11):
            g.box(a0 - .5, a1 + .5, .5 + i * .28, .82 + i * .28, 0, .10 + i * .17, stone('#e8ecee', .5, .1, .05, False, .05))
        g.box(a0 - .5, a1 + .5, 3.4, 3.5, 0, 4.5, emit('#d4e4ff', 1.6, 1.25))
        g.box(a0, a0 + .05, .10, .44, 0, zt, lac)
        g.slab([(a1 - .16, 0), (a1, 0), (a1, zt), (a1 - .16, zt)], .30, .34, lac)
        g.ball(a1 - .13, .28, 1.0, .03, b, 9)
        geo.light('AREA', (X(1040), .7, 2.3), 60, '#cfe0ff', 1.0, (math.radians(-20), 0, 0), .6)
        geo.light('AREA', (X(1040), 1.6, 3.4), 50, '#e8f0ff', 1.2, (0, 0, 0), 1.2)
    else:
        m = (a0 + a1) / 2
        for p, q, s in ((a0, m - .005, 1), (m + .005, a1, -1)):
            g.box(p, q, .26, .32, .02, zt, lac)
            for z, h in ((.20, .62), (.96, 1.0)):
                for e0, e1, f0, f1 in ((p + .09, q - .09, z, z + .012), (p + .09, q - .09, z + h, z + h + .012), (p + .09, p + .102, z, z + h), (q - .102, q - .09, z, z + h)):
                    g.box(e0, e1, .25, .262, f0, f1, b)
            e = q - .05 if s > 0 else p + .05
            g.tube([(e, .24, .84), (e, .19, .86), (e, .19, 1.12), (e, .24, 1.14)], .014, b, 7)
        g.box(m - .005, m + .005, .28, .30, .02, zt, emit('#cfe0ff', 3, 2.))
        g.box(a0, a1, .27, .30, .0, .02, emit('#cfe0ff', 5, 2.4))
        geo.light('AREA', (m, .20, .05), 4, '#cfe0ff', 1.1, (math.radians(80), 0, 0), .05)
    g.quadz(a0, a1, -.10, .44, .005, M)
    g.build()
    # clerk of the month
    x, d = X(1096), -.32
    g = G('snowman')
    s = snow_mat()
    for z, q in ((.30, .33), (.76, .235), (1.10, .165)):
        g.ball(x, d, z, q, s, 20)
    g.lathe([(0, 0), (.012, .02), (.028, .20), (0, .21)], x - .02, d - .16, 1.09, flat('#e0a83a', .6), 8, 'y')
    g.tube([(x - .02, d - .15, 1.075), (x - .15, d - .24, 1.055)], [.026, .008], flat('#e8a030', .6), 8)          # a pencil for a nose
    for q in (-.065, .055):
        g.ball(x + q - .02, d - .165, 1.135, .027, flat('#14161c', .3), 8)
    for k in range(3):
        g.ball(x - .01, d - .225 + .02 * k, .90 - k * .10, .018, flat('#b8303a', .5), 8)
    g.lathe([(.150, 0), (.155, .03), (.146, .05)], x, d, 1.215, flat('#1c6a48', .5), 20)                              # and an eyeshade
    g.slab([(x - .18, 1.275), (x + .14, 1.275), (x + .10, 1.305), (x - .14, 1.305)], d - .27, d - .11, flat('#3ac888', .25))
    for q in (-1, 1):
        g.tube([(x + q * .18, d - .04, .84), (x + q * .42, d - .10, 1.0 + .06 * q)], .014, wood('#d8b060'), 5)
    g.box(x + .34, x + .54, d - .13, d - .11, 1.04, 1.18, flat('#f4ecd8'))                                               # it has work to do
    g.build()
    strips(r, 130, lambda r: (lambda t, p, q: (x + q[1] * math.cos(t) * math.cos(p), d - abs(q[1] * math.sin(t) * math.cos(p)), q[0] + q[1] * math.sin(p)))(r.uniform(0, 6.28), r.uniform(-1.2, 1.3), r.choice(((.30, .335), (.30, .335), (.76, .24), (1.10, .168)))), .08)
    put(words_png((('CLERK OF', BEBAS, '#2a2014', 1.), ('THE MONTH', BEBAS, '#2a2014', 1.)), '#e4c67c', 250, 130, '#8a6428'), 1097, 158, 27, 14, glow=.20)
    drift(r, [(1072, .0), (1078, .16), (1096, .42), (1120, .46), (1180, .7)], back=-.04, front=218.8, n=110)
    g = G('shovel')
    g.tube([(X(1116), -.40, .30), (X(1120), -.08, 1.5)], .018, wood('#b8844c'), 7)
    g.box(X(1116) - .16, X(1116) + .16, -.44, -.42, .02, .40, metal('#5a7ab0', .4, .1))
    g.build()


# ================================================================================================= lamps, air, foreground
def lamp(K, u, y, name=None, power=150, d=-1.25, r=.40):
    """a shade of green glass, white inside, on a brass gallery; it glows, and it throws a pale warm pool on shelf and floor"""
    x, z, w = X(u), Z(y, d), '#fff0c0'
    with grab() as o:
        g = G('lamp')
        g.lathe([(r, 0), (r * .97, .05), (r * .74, .15), (r * .40, .225), (r * .24, .25)], x, d, z, ins._shine('#2fae72', 1.15, 0, z, z + .25, .1), 30)
        g.lathe([(r * .22, .20), (r * .60, .15), (r * .95, .012)], x, d, z, emit(w, 3, 1.6), 26)
        g.lathe([(r * .99, -.012), (r * 1.03, .0), (r * 1.0, .016)], x, d, z, brass(), 30)
        g.lathe([(r * .27, .245), (r * .27, .29), (r * .16, .31), (r * .16, .38), (0, .40)], x, d, z, brass(), 14)
        g.ball(x, d, z - .01, .075, emit(w, 26, 3.6), 12)
        ins._hung(g, x, d, z + .39)
        g.build()
    geo.light('SPOT', (x, d, z - .10), power * 2.1, '#ffe6ae', .14, spot=150)
    geo.light('POINT', (x, d + .15, z + .55), power * .055, '#58e09a', .15)
    K.glow(u, y + 10, 50, '#fff0c4', .12)
    ins._swing(K, name, u, d, o)


def lamps(K):
    for i, u in enumerate(LAMPS):
        lamp(K, u, 121 if u == 1041 else (107, 105, 108, 106, 106, 108, 105, 107)[i], {170: 'lamp2', 430: 'lamp4', 938: 'lamp8'}.get(u), 130 if u in (560, 690) else 150)


def catwalk(K):
    """a steel gallery along the upper shelves: grating, rail, a trolley nobody has moved since it snowed on it"""
    r = K.rng
    d0, d1, y = -.95, -.10, 58
    m, br = green(.24), brass()
    for a, b in ((-70, 474), (676, 912)):
        g, x0, x1 = G('catwalk'), X(a), X(b)
        z = Z(y, d0)
        g.box(x0, x1, d0, d1, z - .05, z, flat('#24403a', .6))
        g.box(x0, x1, d0 - .03, d0, z - .17, z + .03, m)
        g.box(x0, x1, d0 - .034, d0 - .03, z - .075, z - .060, br)
        n = round((x1 - x0) / 1.36)
        for k in range(n + 1):
            x = x0 + (x1 - x0) * k / n
            g.tube([(x, d0 + .02, z), (x, d0 + .02, z + .95)], .020, m, 6)
            g.ball(x, d0 + .02, z + .97, .034, br, 8)
            g.slab([(x - .03, z - .60), (x + .03, z - .60), (x + .03, z - .16), (x - .03, z - .16)], d1 - .06, d1, m)
            g.tube([(x, d1 - .04, z - .56), (x, d0 + .05, z - .15)], .020, m, 6)
        for h, q in ((.95, .024), (.50, .013)):
            g.tube([(x0, d0 + .02, z + h), (x1, d0 + .02, z + h)], q, br if h > .9 else m, 7)
        g.build()
        for _ in range(3 if b < 500 else 2):                         # snow has come through here too
            u = r.uniform(max(a, 0) + 20, b - 60)
            cap(r, X(u), X(u + r.uniform(26, 52)), d0 + .06, d1 - .1, z, r.uniform(.12, .24), 55)
        geo.light('AREA', ((x0 + x1) / 2, -3.2, Z(40)), 6 * (x1 - x0), '#cfe4e0', x1 - x0, (math.radians(84), 0, 0), .7).data.spread = 1.2
    z = Z(y, d0)
    for u, w in ((236, .9), (742, .8)):                              # trolleys
        g, x = G('trolley'), X(u)
        for h in (.16, .52):
            g.box(x - w / 2, x + w / 2, d0 + .16, d0 + .60, z + h, z + h + .03, m)
        for q in (-1, 1):
            g.tube([(x + q * w / 2, d0 + .16, z + .08), (x + q * w / 2, d0 + .16, z + .86)], .018, br, 6)
            g.lathe([(0, -.02), (.06, -.02), (.06, .02)], x + q * w * .4, d0 + .16, z + .07, flat('#14181c'), 12, 'y')
        for k, (e, c) in enumerate(((-.24, '#d0c8b0'), (.12, '#8a5a5a'))):
            carton(g, x + e, x + e + .32, z + .55, .30, d0 + .20, .3, c, r)
        carton(g, x - .3, x + .1, z + .19, .28, d0 + .20, .3, '#c0a274', r)
        g.build()
    for i, (a, b) in enumerate(((300, 340), (110, 140), (850, 890))):
        icicles(K, r, a, b, Z(y, d0) - .16, d0 - .03, 7, name=('ice4', None, 'ice5')[i], ln=(.15, .5))
    for u, p in ((104, 34), (366, 30), (800, 34)):                   # little bulkhead lamps under the ceiling of the dark
        g = G('bulkhead')
        zz, d = Z(20), F - .03
        g.lathe([(.12, 0), (.12, -.05), (.10, -.06)], X(u), d, zz, br, 16, 'y')
        g.ball(X(u), d - .07, zz, .085, emit('#ffe6a8', 9, 2.6), 12)
        g.build()
        geo.light('POINT', (X(u), d - .35, zz + .1), p, '#ffdc9c', .1)
        K.glow(u, 22, 26, '#ffe2a4', .08)


def loose(K, name, u, y, to, speed, wait, d=-.9):
    with grab() as o:
        g = G('sheet flat')
        x, z = X(u), Z(y, d)
        g.sheet(lambda a, b: (x - .12 + .24 * a, d + .10 * b, z - .10 + .17 * b + .05 * math.sin(a * 3.1)), 6, 2, flat('#f6f0dc', .8))
        g.build()
    K.sprite(name, 'drift', u, y, o, to=to, mode='pass', speed=speed, wait=wait, bob=[4., 1.6, 26])


def front(K):
    d, r = D(392), random.Random(12)
    with grab() as o:                                                # boxes that did not fit
        g, x = G('fg boxes'), X(196)
        for w, h, z, e in ((1.25, .62, 0., 0.), (1.0, .50, .62, -.08), (.55, .10, 1.12, .1)):
            g.box(x - w / 2 + e, x + w / 2 + e, d, d + .5, z, z + h, flat('#9a7c50', .85))
            g.box(x - w / 2 + e - .02, x + w / 2 + e + .02, d - .02, d + .5, z + h * .78, z + h, flat('#ac8e60', .85))
        g.build()
        strips(r, 60, lambda r: (x + r.uniform(-.5, .5), d + r.uniform(0, .3), 1.16 + r.uniform(0, .12)), .2, 'fg strips noink')
    K.front('boxes', [(196, 396)], o, parallax=1.2, soft=.4)
    with grab() as o:
        g = G('fg shade')
        g.lathe([(.05, .50), (.10, .44), (.52, .06), (.54, 0), (.48, .02), (.05, .40)], X(470), d, Z(10, d), paint('#2f8a5e', .4, .1), 28)
        g.tube([(X(470), d, Z(10, d) + .5), (X(470), d, Z(10, d) + 3)], .02, flat('#1c1a22'), 6)
        g.build()
    K.front('shade', [(470, 10)], o, parallax=1.2, soft=.5)
    with grab() as o:                                                # a drift in the near corner
        g, x = G('fg heap'), X(790)
        g.sheet(lambda u, v: (x - 1.5 + 3. * u, d + .5 * v, .62 * math.sin(math.pi * u) ** 1.3 * math.sin(math.pi * (.5 * v + .25)) - .05), 24, 6, snow_mat())
        g.build()
        strips(r, 130, lambda r: (lambda u: (x - 1.5 + 3. * u, d + .1, .60 * math.sin(math.pi * u) ** 1.3 * r.uniform(.4, 1.) - .02))(r.random()), .2, 'fg strips noink')
    K.front('heap', [(790, 398)], o, parallax=1.2, soft=.4, dark=.42)


def build(K):
    shell(K)
    for i, f in enumerate((left, missing, a_to_g, photos, promises, licences, desk, right, tubes, lamps, front, catwalk)):
        with own(K, 100 + i):
            f(K)
    loose(K, 'sheet1', 620, 40, [-70, 172], 34, [6, 14])
    loose(K, 'sheet2', 1094, 122, [-46, 88], 22, [4, 10])
    K.add_ambient('paper', 1092, 122, w=30, h=20, rate=1.6)
    K.add_ambient('paper', 960, 176, w=60, h=30, rate=1.2)
    K.add_ambient('dust_motes', 575, 150, w=180, h=120, rate=1.2)
    K.glow(90, 146, 26, '#ffe6b0', .14)
    K.glow(1040, 206, 30, '#cfe0ff', .14)
