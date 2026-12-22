"""Staff Kitchen: the engine room under the Plaza.

The picture: one enormous copper hood, riveted like the boiler of a ship, stands over two iron ranges; its flue bends and runs along the whole
room under a cold wall of glass blocks. Down here it is orange, loud and alive. Up there, behind the glass, is the Plaza: blue, wet, and one
pair of polished boots that paces up and down and has never looked at the ground.
The light: fire from the ranges, from the left of the middle; copper throws it on. Everything the fire does not reach is the blue of the evening
that falls through the glass and through a barred half-moon window over the coats.

Small stories
* The board DAYS SINCE SOMEBODY SAID THANK YOU, with a 0 chalked over so often that it is grey. thanks: a clean white 1, and a flower.
* Twelve coats that have seen weather on twelve pegs with names, and one radiator for all of them. On the last peg: a black vest with a chain,
  out of use, a folded napkin in its pocket (Mags' youngest). His napkins stand under the board like a cathedral: LOOK AT THE EDGES.
* The pond of the Plaza is over this ceiling (WATER BY APPOINTMENT). It drips into a bucket: NO APPOINTMENT.
* The ranges have names: DORIS and THE OTHER ONE. Two crates came today: LOBSTER goes UP, ONIONS are OURS.
* The bell board of the house: BOARDROOM, FLOOR 31, THE POND, HIM. HIM rings.
* The wall phone, and what somebody has pencilled under it. Around it every number that matters down here.
* Yesterday's wedding cake, one slice out, a fork in it. Bride and groom have sat down in the gap."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from kit import art2d
from kit import inside as ins
from kit import shopfit as sf
from kit.arch import *
from scn import geo
from scn.all import *

FOOT = 196.
PREVIEW = ['nico', 'tess', 'dogs_brawler', 'townb', 'grays_heavy']
LOOK = dict(ins.LOOKS['cool'], exposure=1.44, sat=1.14, contrast=1.08, shadow_tint='#1c3a5c', light_tint='#ffb068', tint=.13, bloom=.55)
META = dict(rim=dict(color='#ffc890', dir=[-.4, .7], strength=.46), cast_shadow=dict(dir=[.28, .30], alpha=.18),
            grade=dict(lift='#060c14', gain='#fffaf2', saturation=1.02, contrast=1.02, vignette=.24))
LIGHTMAP = dict(level=.90, floor=.64, tint=(1.02, 1., .97))
LAYERS = []                                                                     # four walls: no skyline behind them
LATE = 'a4_bell_out & !act4_done'                                               # the water of the Plaza has gone home, half the tower sleeps
STATES = dict(thanks=dict(region=(472, 538, 116, 172), requires='act4_done'),
              night=dict(region=(22, 138, 38, 104), requires=LATE), night_glass=dict(region=(186, 636, -34, 30), requires=LATE))

MARK, BEBAS, SLAB, ROCK, PAC = 'PermanentMarker-Regular.ttf', 'BebasNeue-Regular.ttf', 'AlfaSlabOne-Regular.ttf', 'RockSalt-Regular.ttf', 'Pacifico-Regular.ttf'
INK, CREAM, PENCIL, FIRE = '#1e2228', '#efe6d2', '#33344c', '#ff8a38'
TAU = 2 * math.pi


def light(K):
    ins.light(K, 'warm', floor=1.30, wall=.72, high=.9, pools=[(70, .80), (400, .80), (560, .62), (622, .60)])
    for u in (206, 274):                                                          # the fire: on the floor, on the wall, on everybody
        geo.light('AREA', (X(u), -1.75, .60), 120, FIRE, 1.6, (math.radians(-58), 0, 0), .5).visible_glossy = False
        geo.light('AREA', (X(u), -.70, 1.75), 44, '#ffa050', 1.7, (math.radians(180), 0, 0), .7).visible_glossy = False
    geo.light('AREA', (X(240), -3.0, 1.7), 230, '#ff8a3c', 4.2, (0, 0, 0), 1.6).visible_glossy = False     # and its pool on the floor
    o = geo.light('AREA', (X(214), -4.4, 4.6), 260, '#ffc490', 1.6)
    geo.aim(o, (X(240), 0, 3.4))
    o.visible_glossy = False


class own:
    """a part with its own dice, so that a story state cannot shift what is built after it"""
    def __init__(s, K, seed):
        s.K, s.seed = K, seed

    def __enter__(s):
        s.old, s.K.rng = s.K.rng, random.Random(s.seed)
        return s.K.rng

    def __exit__(s, *a):
        s.K.rng = s.old


def cop(k=0.):
    """copper that stays copper where there is nothing bright to mirror"""
    return metal(shade('#c4754a', k), .27, 0., .45, .72)


def old_cop():
    return metal('#9a5a3a', .42, 0., .6, .55)


def black():
    return paint('#23262e', .42, .25, .4, under='#5a5a60')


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


# ================================================================================================= pictures
@art2d.cached
def note(lines, bg='#f4ecd8', w=200, h=150, border=None, torn=0):
    """a note: lines = ((words, font, size, y of the middle, colour), ..)"""
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    for t, f, s, y, c in lines:
        d.text((w / 2, y), t, font=art2d.fit(d, t, f, w * .90, s), fill=c, anchor='mm')
    if border:
        d.rectangle((3, 3, w - 4, h - 4), outline=border, width=5)
    if torn:
        r = random.Random(torn)
        for x in range(0, w, 8):
            d.rectangle((x, h - r.randrange(2, 8), x + 8, h), fill=(0, 0, 0, 0))
    return im


@art2d.cached
def board_png(n='0', w=640, h=440):
    """the board: enamel letters, a slate for the number"""
    im = Image.new('RGBA', (w, h), '#1f3a44')
    d = ImageDraw.Draw(im)
    d.rectangle((9, 9, w - 10, h - 10), outline='#efe6d2', width=6)
    for t, y, s in (('DAYS SINCE', 56, 72), ('SOMEBODY SAID', 124, 70), ('THANK YOU', 194, 80)):
        d.text((w / 2, y), t, font=art2d.fit(d, t, BEBAS, w * .84, s + 10), fill='#fff2d4', anchor='mm')
    a, b = (w / 2 - 112, 246), (w / 2 + 112, h - 26)
    d.rectangle((a[0] - 9, a[1] - 9, b[0] + 9, b[1] + 9), fill='#8a5a34')
    d.rectangle((*a, *b), fill='#23282a')
    r = random.Random(7)
    sm = Image.new('RGBA', (w, h))                                                # wiped with a sleeve, for years
    e = ImageDraw.Draw(sm)
    for k in range(26 if n == '0' else 9):
        x, y, q = r.uniform(a[0] + 30, b[0] - 30), r.uniform(a[1] + 24, b[1] - 24), r.uniform(18, 44)
        e.ellipse((x - q * 1.5, y - q * .6, x + q * 1.5, y + q * .6), fill=(190, 192, 188, 26))
    im.alpha_composite(sm.filter(ImageFilter.GaussianBlur(9)))
    d = ImageDraw.Draw(im)
    c = (w / 2, (a[1] + b[1]) / 2)
    if n == '0':
        for k in range(16):
            j = lambda s: r.uniform(-s, s)
            v = r.choice((150, 164, 178, 190))
            d.ellipse((c[0] - 50 + j(6), c[1] - 66 + j(5), c[0] + 50 + j(6), c[1] + 66 + j(5)), outline=(v, v + 2, v - 2, 255), width=r.choice((3, 5, 7)))
    else:
        for k in range(3):
            d.line([(c[0] - 30 + k, c[1] - 26), (c[0] + 4 + k, c[1] - 56), (c[0] + 4 + k, c[1] + 54)], fill='#ffffff', width=13, joint='curve')
        d.line((c[0] - 30, c[1] + 56, c[0] + 38, c[1] + 53), fill='#ffffff', width=12)
    return im


@art2d.cached
def slip_png(head, rows, seed=0, c='#f6efdc', w=110, h=150):
    r = random.Random(seed)
    im = Image.new('RGBA', (w, h), c)
    d = ImageDraw.Draw(im)
    d.text((w / 2, 24), head, font=art2d.fit(d, head, MARK, w * .88, 36), fill='#b02a24', anchor='mm')
    d.line((8, 44, w - 8, 44), fill='#7a90a8', width=3)
    for i, t in enumerate(rows):
        d.text((w / 2, 64 + i * 27), t, font=art2d.fit(d, t, MARK, w * .90, 30), fill='#26304a', anchor='mm')
    if r.random() < .5:
        d.ellipse((w - 44, h - 40, w - 6, h - 6), outline=(170, 110, 60, 120), width=5)
    return im


@art2d.cached
def area_png(late=False, w=640, h=370):
    """the Plaza from below: cobalt, the last yellow strip, wet stone, columns, and the fountain nobody is allowed to touch. late: violet black, the
    basin dark and still, a few windows that cannot sleep"""
    im = Image.new('RGB', (w, h))
    d = ImageDraw.Draw(im)
    S_ = ((0, '#142a68'), (.40, '#2c56a8'), (.60, '#7a8cc0'), (.70, '#f0c890'), (.74, '#f6dca0'))
    if late:
        S_ = ((0, '#120e30'), (.40, '#261f58'), (.60, '#43327a'), (.70, '#6a4482'), (.74, '#7a4c80'))
    for y in range(h):
        t = y / h
        for (a, ca), (b, cb) in zip(S_, S_[1:] + ((1.01, S_[-1][1]),)):
            if a <= t < b:
                d.line((0, y, w, y), fill=art2d.ImageColor.getrgb(ca) if a == b else tuple(int(p + (q - p) * (t - a) / (b - a)) for p, q in zip(_rgb(ca), _rgb(cb))))
    r = random.Random(3)
    for k in range(26):
        x, y = r.uniform(0, w), r.uniform(0, h * .4)
        d.ellipse((x - 1.5, y - 1.5, x + 1.5, y + 1.5), fill='#e8f0ff')
    hz = int(h * .74)
    d.rectangle((0, hz, w, h), fill='#3a5a90' if not late else '#1d1a40')
    for k in range(60):
        x, y = r.uniform(0, w), r.uniform(hz, h)
        d.line((x, y, x + r.uniform(20, 90), y), fill=r.choice(('#5a80b8', '#2a4478', '#88a8d8', '#d8c8a8') if not late else ('#2c2860', '#15122e', '#3e3678', '#5a3e70')), width=2)
    for x, ww, top in ((40, 60, .16), (560, 90, -.1), (470, 34, .30)):            # towers, half their windows lit
        d.rectangle((x, h * top, x + ww, hz), fill='#1a2850' if not late else '#110e2a')
        for yy in range(int(h * top) + 10, hz - 8, 13):
            for xx in range(x + 6, x + ww - 8, 12):
                if r.random() < (.45 if not late else .09):
                    d.rectangle((xx, yy, xx + 6, yy + 7), fill=r.choice(('#fff0c0', '#cfe4ff', '#ffd890')))
    glow = Image.new('RGBA', (w, h))
    e = ImageDraw.Draw(glow)
    for k in range(-4, 5) if not late else ():                                    # the fountain
        pts = [(w * .36 + k * 26 * t, hz + 14 - 150 * (1 - abs(k) * .13) * 4 * t * (1 - t) * (1 if t < .5 else 1)) for t in (i / 20 for i in range(21))]
        e.line(pts, fill=(225, 240, 255, 230), width=5, joint='curve')
    im = im.convert('RGBA')
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(5)))
    im.alpha_composite(glow)
    d = ImageDraw.Draw(im)
    d.ellipse((w * .36 - 130, hz + 6, w * .36 + 130, hz + 34), fill='#dfe8f4' if not late else '#5a5488')
    d.ellipse((w * .36 - 116, hz + 10, w * .36 + 116, hz + 28), fill='#88b0e0' if not late else '#1a1738')
    if late:                                                                      # four pipes without water, and the sky lying in the basin
        for x in (-72, -24, 24, 72):
            d.rectangle((w * .36 + x - 3, hz - 5, w * .36 + x + 3, hz + 18), fill='#6a648e')
        d.line((w * .36 - 84, hz + 22, w * .36 + 40, hz + 22), fill='#4c3a72', width=3)
    return im


def _rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


@art2d.cached
def boots_png(kind='boots', w=300, h=260):
    """shoes behind frosted glass"""
    im = Image.new('RGBA', (w, h))
    d = ImageDraw.Draw(im)
    c = (14, 20, 44, 235)
    if kind == 'boots':
        for x in (60, 150):
            d.rectangle((x, 0, x + 52, 170), fill=c)
            d.rectangle((x - 4, 150, x + 56, 214), fill=c)
            d.pieslice((x - 10, 176, x + 104, 268), 180, 360, fill=c)
            d.rectangle((x - 6, 216, x + 104, 228), fill=c)
    else:
        for x in (70, 160):
            d.polygon([(x, 0), (x + 40, 0), (x + 24, 170), (x + 8, 170)], fill=c)
            d.polygon([(x + 2, 160), (x + 30, 160), (x + 78, 214), (x + 80, 226), (x + 48, 226), (x + 12, 190), (x + 6, 226), (x, 226)], fill=c)
        d.rectangle((0, 0, 260, 26), fill=c)
    return im.filter(ImageFilter.GaussianBlur(5))


# ================================================================================================= shell
def shell(K):
    r = ins.Room(K, wall=tiles('#7494a0', .30, .15, '#3c505c', .24, .7, vary=.16, band=(3.02, 3.17, '#c8723c')), upper=stone('#566a80', grime=.8, blocks=(1.5, .62)),
                 dado='tile', dado_c='#28434f', dado_y=168, trim='#30424c', rail='steel', rail_y=104, post='pipes')
    # the half-moon window over the coats: from below, the Plaza
    u0, u1, y0, y1 = 34, 126, 48, 96
    x0, x1, z0, z1 = r.hole(u0, u1, y0, y1)
    dark_out = K.state in ('night', 'night_glass')
    view(area_png(dark_out), u0 - 8, u1 + 8, y0 - 6, y1 + 8, 1.6, 1.25)
    g = G('half moon')
    fm, cx, H, W = iron(), (x0 + x1) / 2, z1 - z0, (x1 - x0) / 2
    st_ = stone('#8a9aa8', blocks=None)
    for s in (-1, 1):                                                             # the wall above the arch, and the arch
        arc = [(cx + s * W * math.cos(t), z0 + H * math.sin(t)) for t in (math.pi / 2 * k / 12 for k in range(13))]
        pts = arc + [(cx + s * W, z1)]
        g.poly([(a, .002, q) for a, q in (pts if s < 0 else pts[::-1])], r.upper)
        for (a, q), (a2, q2) in zip(arc, arc[1:]):
            n = math.hypot(a2 - a, q2 - q)
            g.poly([(a, -.05, q), (a, .30, q), (a2, .30, q2), (a2, -.05, q2)][::-s], st_)
    n = 13
    for k in range(n):                                                            # voussoirs
        a0, a1 = math.pi * k / n + .02, math.pi * (k + 1) / n - .02
        q = lambda a, o: (cx + (W + o) * math.cos(a), z0 + (H + o) * math.sin(a))
        g.slab([q(a0, 0), q(a0, .24 if k == n // 2 else .18), q(a1, .24 if k == n // 2 else .18), q(a1, 0)], -.09 - (.03 if k == n // 2 else 0), -.004, st_)
    for k in range(1, 9):                                                         # bars
        x = x0 + (x1 - x0) * k / 9
        z = z0 + H * math.sqrt(max(0, 1 - ((x - cx) / W) ** 2))
        g.tube([(x, .10, z0), (x, .10, z)], .020, fm, 6)
    g.box(x0, x1, .08, .12, z0 + H * .46, z0 + H * .50, fm)
    g.box(x0 - .20, x1 + .20, -.20, .30, z0 - .07, z0, st_)
    for k, (c, h_) in enumerate((('#c8784a', .16), ('#8a5a40', .20), ('#c8784a', .13))):   # herbs on the sill, they lean to the light
        x = x0 + .50 + k * .34
        g.lathe([(.06, 0), (.085, h_), (.095, h_), (.095, h_ + .02), (.07, h_ + .02)], x, -.09, z0, flat(c, .8), 14)
    g.build()
    lf = G('herbs noink')
    for k in range(3):
        lf.leaves(x0 + .50 + k * .34, -.09, z0 + .16, .12, .22, leaf('#3f8a4a', '#7ab050'), 26, .06)
    lf.build()
    for k, t in enumerate(('BASIL', 'THYME', 'MINE')):
        word(t, x0 + .50 + k * .34, z0 + .075, .055, '#fff4dc', -.185, .15)
    o = geo.light('AREA', (cx, .5, z0 + .7), 90, '#8ab4ff', 2.6, (math.radians(-58), 0, 0), .9)
    # the glass blocks: over there is the pavement
    G0, G1 = 196, 628
    r.clear(G0, G1, -30, 24)
    r.clear(532, 588, 131, 192)                                                   # the plaster by the telephone
    a, b_, z0, z1 = X(G0), X(G1), Z(22), Z(-34)
    g = G('glass blocks')
    n, mz = round((b_ - a) / .31), .31
    rr = random.Random(9)
    ms = [emit(c, 1.0, k) for c, k in (('#3f6cc8', .58), ('#4674d0', .63), ('#5682da', .70), ('#3a64be', .54), ('#4270cc', .60))]
    if dark_out:
        ms = [emit(c, 1.0, k) for c, k in (('#3a3494', .30), ('#423a9e', .33), ('#564aae', .38), ('#342e88', .27), ('#3e369a', .31))]
    dark = flat('#2a3c58', .7)
    g.box(a - .06, b_ + .06, -.03, 0, z0 - .06, z1, dark)
    for i in range(n):
        for j in range(int((z1 - z0) / mz) + 1):
            x = a + (b_ - a) * i / n
            q = min(4, max(0, int(1.6 + 1.5 * math.sin(i * .21 + j * .35) + rr.uniform(-.5, .5))))
            g.box(x + .016, x + (b_ - a) / n - .016, -.055, -.03, z0 + j * mz + .016, z0 + (j + 1) * mz - .016, ms[q])
    g.box(a - .14, b_ + .14, -.16, 0, z0 - .16, z0 - .06, steel())
    g.build()
    geo.light('AREA', ((a + b_) / 2, -.5, z0 + .5), 150, '#8ab4ff', b_ - a, (math.radians(-30), 0, 0), .8).visible_glossy = False
    for nm, kind, u, to, per, bob in (('guard', 'boots', 402, 96, 15., [1.1, .55, 1.5]), ('heels', 'heels', 588, -16, 9., [.6, .9, 1.5])):
        with grab() as o:
            geo.card(boots_png(kind), X(u), Z(3, -.07), 1.55, 1.34, y=-.07, name='shoe noink flat')
        K.sprite(nm, 'drift', u, 3, o, to=[to, 0], period=per, bob=bob)
    r.done()
    ins.floor(K, ins.terrazzo('#76869a', '#5e6c7e', 5.6, .20), border=None, wear=.10, wear_c='#c8d4d8')
    ins.doormat(K, words='WIPE. PLEASE.', c='#5a6a70')
    return r


# ================================================================================================= x 0..150: twelve coats
COATS = (('MAGS', 'coat', '#7a3a34'), ('JOAN', 'coat', '#4a5e74'), ('LEN', 'oilskin', '#d8a838'), ('PIP', 'jacket', '#5a7a5a'), ('ABEL', 'coat', '#4a4038'), ('RITA', 'coat', '#8a6a48'),
         ('BIG LEN', 'coat', '#3a4456'), ('OSCAR', 'jacket', '#8a4a3a'), ('NAN', 'coat', '#6a5a7a'), ('SAUL', 'coat', '#5a6a4a'), ('DEE', 'oilskin', '#c87a3a'), ('MY YOUNGEST', 'vest', '#1c1a20'))


def coats(K):
    g, y = G('coat rail'), 122
    x0, x1, z = X(6), X(152), Z(y)
    wd = wood('#7a5a40', rough=.5)
    g.box(x0, x1, -.03, 0, z - .07, z + .07, wd)
    g.box(x0 - .02, x1 + .02, -.30, 0, z + .26, z + .29, wd)                      # hat shelf
    for a in (x0 + .3, (x0 + x1) / 2, x1 - .3):
        g.prism([(-.26, z + .26), (0, z + .26), (0, z + .06)], a - .02, a + .02, iron())
    st_ = (x1 - x0) / 12
    for i, (nm, kind, c) in enumerate(COATS):
        x = x0 + (i + .5) * st_
        g.tube([(x, -.02, z - .02), (x, -.09, z - .03), (x, -.11, z + .02)], .010, brass(), 5)
        g.box(x - .16, x + .16, -.036, -.03, z + .015, z + .065, flat('#f0e8d0', .8))
        zz = z - .05
        if kind != 'vest':
            v = len(g.v)
            ins._coat(g, x, -.02 - .015 * (i % 2), zz, c, kind, K.rng)
            g.v[v:] = [(x + (p[0] - x) * .80, p[1], zz + (p[2] - zz) * (.98 + .10 * math.sin(i * 2.1))) for p in g.v[v:]]
        else:                                                                     # out of use
            m = paint(c, .35, .1, .2)
            g.sheet(lambda u, v: (x + (u - .5) * 2 * .17 * (.6 + .4 * min(1, (1 - v) * 4) ** .5), -.07 - .045 * math.sin(u * math.pi), zz - .02 - (1 - v) * .56), 12, 7, m)
            for s in (-1, 1):
                g.poly([(x + s * .02, -.125, zz - .06), (x + s * .11, -.115, zz - .06), (x + s * .03, -.130, zz - .30)][::s], flat('#34323c', .5))
            g.box(x - .10, x - .02, -.135, -.12, zz - .42, zz - .36, flat('#34323c', .5))
            g.poly([(x - .095, -.128, zz - .37), (x - .025, -.128, zz - .37), (x - .025, -.128, zz - .30), (x - .06, -.128, zz - .26), (x - .095, -.128, zz - .30)], flat('#ffffff', .8))
            for k in range(9):                                                    # the chain, hung up for good
                t = k / 8
                g.ring(x + .02 + .12 * t, 0, zz - .34 - .16 * math.sin(t * math.pi), .012, .022, -.142, -.130, steel(), 8)
    r = K.rng                                                                     # hats, a flask, twelve umbrellas in one bundle
    for k, (a, c) in enumerate(((.35, '#4a4a58'), (1.0, '#7a5a3a'), (2.1, '#a03a34'), (3.4, '#3a5a5a'))):
        g.lathe([(.16, 0), (.165, .01), (.10, .02), (.09, .11), (.06, .125), (0, .115)], x0 + a, -.16, z + .29, flat(c, .9), 18)
        g.lathe([(.102, .02), (.100, .045)], x0 + a, -.16, z + .29, flat('#e0c890'), 18)
    g.box(x0 + 2.55, x0 + 2.95, -.24, -.05, z + .29, z + .42, flat('#a8b0b8', .4, .5, .4))      # lunch box
    g.box(x0 + 2.55, x0 + 2.95, -.245, -.045, z + .345, z + .355, flat('#5a6068', .4))
    for k in range(3):
        g.lathe([(.05, 0), (.05, .20), (.035, .22), (.035, .27), (0, .27)], x0 + 3.95 + k * .16, -.15, z + .29, paint(('#c83a34', '#3a7a8a', '#d8a840')[k], .3, .2, .2), 12)
    g.build()
    for i, (nm, _, c) in enumerate(COATS):
        word(nm, x0 + (i + .5) * st_, z + .040, .040, INK, -.040, min(.29, .055 * len(nm)))
    put(note((('TWELVE COATS.', BEBAS, 54, 34, INK), ('ONE RADIATOR.', BEBAS, 54, 82, INK), ('BE KIND.', MARK, 44, 128, '#b02a24')), CREAM, 260, 156), 117, 175, .74, .44, .16, rot=-.02, glow=.2)
    ins.radiator(K, 116, w=1.25, top=.62, c='#b8c0bc')
    g = G('socks')
    for k, c in enumerate(('#c8443a', '#e8e0d0', '#c8443a', '#4a7a8a')):          # one pair, one half pair, one lost soul
        x = X(103) + k * .19
        g.tube([(x, -.20, .66), (x, -.27, .60), (x, -.28, .42), (x + .08, -.30, .36)], [.035, .04, .04, .035], cloth(c), 8)
    g.build()
    # what came today
    d = D(214)
    g = G('crates today')
    for x, z, w, h, c, t, t2, tc in ((X(16), 0, 1.10, .50, '#a88a5c', 'ONIONS', 'OURS', '#2a5a3a'), (X(22), .52, .98, .44, '#b89868', 'LOBSTER', 'UPSTAIRS', '#a8302a')):
        for k in range(3):
            g.box(x, x + w, d, d + .03, z + k * h / 3 + .01, z + (k + 1) * h / 3 - .01, wood(c))
        g.box(x + .02, x + w - .02, d + .03, d + .56, z, z + h - .05, wood(shade(c, -.2)))
        for a in (x, x + w - .07):
            g.box(a, a + .07, d - .025, d, z, z + h, wood(shade(c, -.12), along='z'))
        word(t, x + w / 2, z + h * .67, .16, tc, d - .006, w * .66)
        word(t2, x + w / 2, z + h * .24, .11, INK, d - .006, w * .50)
    lob = flat('#c8402c', .4)                                                     # he has not made up his mind yet
    x, z = X(36), .95
    g.ball(x, d + .24, z + .05, .10, lob, 14, .06, .09)
    for s in (-1, 1):
        g.tube([(x + s * .08, d + .14, z + .04), (x + s * .20, d + .04, z + .10), (x + s * .19, d + .01, z + .20)], .022, lob, 7)
        g.ball(x + s * .19, d + .01, z + .24, .055, lob, 10, .075, .03)
        g.box(x + s * .19 - .05, x + s * .19 + .05, d - .035, d - .02, z + .21, z + .245, flat('#e8b84a', .6))
        g.tube([(x + s * .03, d + .14, z + .09), (x + s * .04, d + .11, z + .15)], .008, lob, 5)
        g.ball(x + s * .04, d + .10, z + .16, .016, flat(INK, .2), 7)
    g.build()
    ins.sacks(K, 74, 215, n=2, words='SALT|50 LB', c='#c8bca0')
    K.glow(80, 70, 60, '#8ab4ff' if K.state != 'night' else '#7c6cd8', .13 if K.state != 'night' else .08)


# ================================================================================================= x 150..325: the ranges and the hood
def hood(K):
    g, cx = G('hood'), X(240)
    c, c2 = cop(), cop(-.22)
    zl, zt = Z(119, -1.35), Z(50, -.9)                                            # lip, neck
    w0, w1, d0, d1 = 3.00, .50, -1.55, -1.26
    n = 12
    prof = [(w0 + (w1 - w0) * (t ** .62), zl + .22 + (zt - zl - .22) * t, d0 + (d1 - d0) * t) for t in (k / n for k in range(n + 1))]
    for k in range(n):                                                            # sweeps up like a bell, in riveted plates
        a, b = prof[k], prof[k + 1]
        for i in range(8):
            f = lambda q, w: cx - w + 2 * w * q / 8
            y = lambda q, d: d + .32 * abs(q / 4 - 1) ** 2.2
            g.poly([(f(i, a[0]), y(i, a[2]), a[1]), (f(i + 1, a[0]), y(i + 1, a[2]), a[1]), (f(i + 1, b[0]), y(i + 1, b[2]), b[1]), (f(i, b[0]), y(i, b[2]), b[1])], c if (i // 2) % 2 == 0 else cop(.07), True)
        for s in (-1, 1):
            g.poly([(cx + s * a[0], a[2] + .32, a[1]), (cx + s * a[0], 0, a[1]), (cx + s * b[0], 0, b[1]), (cx + s * b[0], b[2] + .32, b[1])][::s], c2, True)
    for i in (0, 2, 4, 6, 8):                                                     # seams with rivets
        pts = [(cx - p[0] + 2 * p[0] * i / 8, p[2] + .32 * abs(i / 4 - 1) ** 2.2 - .012, p[1]) for p in prof]
        g.tube(pts, .022, c2, 6)
        for p, q in zip(pts, pts[1:]):
            g.ball((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 - .025, (p[2] + q[2]) / 2, .026, cop(.25), 7)
    for z, h, o, m in ((zl, .22, .05, brass()), (zl + .05, .12, .065, cop(-.1))): # the lip
        g.box(cx - w0 - o, cx + w0 + o, d0 - o, 0, z, z + h, m)
    for k in range(25):
        g.ball(cx - w0 + 2 * w0 * k / 24, d0 - .075, zl + .11, .024, brass(), 7)
    # the flue: up, a bend, and the whole length of the room
    fz, fy, fr = Z(40, -.85), -.85, .46
    q = .62
    pts = [(cx, fy, zt - .25), (cx, fy, fz - q - .02)] + [(cx + q - q * math.cos(a), fy, fz - q + q * math.sin(a)) for a in (math.pi / 2 * k / 9 for k in range(10))] + [(X(760), fy, fz)]
    g.tube(pts, fr, c, 26)
    g.tube([(cx, fy, zt - .30), (cx, fy, zt - .10)], fr + .10, brass(), 26)
    for u in (276, 318, 380, 426, 488, 546, 604, 662):
        g.lathe([(fr, -.06), (fr + .055, -.05), (fr + .055, .05), (fr, .06)], X(u), fy, fz, cop(-.18), 26, 'x')
    for u in (352, 516, 640):                                                     # hangers
        for s in (-1, 1):
            g.tube([(X(u), fy + s * .40, fz + .1), (X(u), fy + s * .40, Z(-46, fy))], .018, iron(), 5)
        g.lathe([(fr + .01, -.04), (fr + .03, -.04), (fr + .03, .04), (fr + .01, .04)], X(u), fy, fz, iron(), 26, 'x')
    x = X(452)                                                                    # a patch in the shape it needed, and a pot lid that does the rest
    g.lathe([(0, -.02), (.02, -.03), (.19, -.012), (.20, .01)], x, fy - fr - .015, fz - .02, steel(), 22, 'y')
    g.ball(x, fy - fr - .06, fz - .02, .030, black(), 9)
    g.build()
    # pressure: a gauge on the hood that has opinions
    gx, gz, gd = cx, Z(92, d0 - .1), d0 + .12
    g = G('gauge')
    g.lathe([(0, -.03), (.25, -.03), (.29, -.05), (.30, 0), (.30, .16)], gx, gd, gz, brass(), 30, 'y')
    g.build()
    geo.card(gauge_png(), gx, gz, .50, .50, y=gd - .034, glow=.35, name='card sharp noink')
    with grab() as o:
        q = G('needle')
        q.tube([(0, 0, -.05), (0, 0, .19)], [.016, .006], flat('#c8302a', .4), 6)
        q.ball(0, 0, 0, .026, flat(INK, .3), 9)
        q.build([(gx, gd - .055, gz - .03)])
    seq = (.72, .80, .74, .88, .78, .70)

    def pose(i):
        for e in o:
            e.rotation_euler = (0, seq[max(i, 0)], 0)
    K.anim('gauge', geo.bounds(o, 5.), 6, 7, pose, wait=[2, 6], runs=3)


@art2d.cached
def gauge_png(w=220):
    im = Image.new('RGBA', (w, w))
    d = ImageDraw.Draw(im)
    d.ellipse((2, 2, w - 3, w - 3), fill='#f6eed8')
    d.pieslice((18, 18, w - 19, w - 19), -60, 24, fill='#e07a3a')
    d.ellipse((44, 44, w - 45, w - 45), fill='#f6eed8')
    for k in range(11):
        a = math.radians(-204 + k * 22.8)
        d.line((110 + 88 * math.cos(a), 110 + 88 * math.sin(a), 110 + 100 * math.cos(a), 110 + 100 * math.sin(a)), fill=INK, width=5)
    for t, x, y, s in (('QUIET', 72, 92, 25), ('LUNCH', 146, 92, 25), ('WEDDING', 110, 162, 30)):
        d.text((x, y), t, font=art2d.font(BEBAS, s), fill='#b02a24' if t == 'WEDDING' else INK, anchor='mm')
    return im


def pan(g, x, y, z, r, m, kind='pan', ln=.34):
    """copper hanging from a hook at (x, y, z), its bottom to the viewer"""
    zc = z - ln - r
    g.tube([(x, y, z + .05), (x, y - .03, z), (x, y - .01, z - .03)], .010, iron(), 5)
    if kind == 'pan':
        g.box(x - .020, x + .020, y - .016, y, zc + r * .8, z, black())
        g.lathe([(0, -.03), (r * .82, -.03), (r * .97, .02), (r, .08), (r * .95, .08)], x, y, zc, m, 24, 'y')
    elif kind == 'sauce':
        g.box(x - .018, x + .018, y - .014, y, zc + r * .8, z, brass())
        g.lathe([(0, -.17), (r * .93, -.17), (r, -.14), (r, .06), (r * .96, .06)], x, y, zc, m, 24, 'y')
    elif kind == 'lid':
        zc = z - r - .06
        g.lathe([(0, -.05), (r * .5, -.045), (r, 0), (r * .98, .015)], x, y, zc, m, 24, 'y')
        g.tube([(x, y - .05, zc + .07), (x, y - .10, zc + .04), (x, y - .10, zc - .04), (x, y - .05, zc - .07)], .014, brass(), 6)
    else:                                                                         # ladle, skimmer
        g.tube([(x, y, z), (x, y - .01, z - ln * 1.35)], .012, steel(), 6)
        g.lathe([(0, -.05), (r * .8, -.03), (r, .01)], x, y - .02, z - ln * 1.35 - r * .6, m if kind == 'ladle' else steel(), 16, 'y')


def ranges(K):
    r = K.rng
    d, dp, top = -1.42, 1.32, .92                                                 # front, depth, height
    bk, st_ = black(), sf.ss('#a8adb4', .35)
    x0, x1 = X(170), X(310)
    g = G('splash')                                                               # white tiles behind the fire, black where the wok stood that time
    g.box(x0 - .10, x1 + .10, -.05, -.004, top, Z(121), tiles('#e8dcc4', .20, .20, '#8a7a68', .15, .55, offset=0., vary=.12))
    g.build()
    g = G('ranges')
    names = (('DORIS', 172, 238), ('THE OTHER ONE', 242, 308))
    for q, (nm, u0, u1) in enumerate(names):
        a, b = X(u0), X(u1)
        w = b - a
        g.box(a + .04, b - .04, d + .10, d + dp, 0, .10, flat('#14141a', .8))
        g.box(a, b, d, d + dp, .10, top - .07, bk)
        g.box(a - .02, b + .02, d - .06, d + dp + .02, top - .07, top, paint('#3a3c46', .28, .15, .25, under='#8a8a90'))
        g.tube([(a + .06, d - .15, top - .17), (b - .06, d - .15, top - .17)], .022, brass(), 9)          # towel rail
        for e in (a + .10, (a + b) / 2, b - .10):
            g.tube([(e, d, top - .17), (e, d - .15, top - .17)], .015, brass(), 6)
        for k in range(8 if q == 0 else 7):                                       # taps, one of them a cork
            e = a + .22 + k * (w - .44) / (7 if q == 0 else 6)
            g.lathe([(.034, 0), (.034, -.05), (0, -.055)], e, d, top - .29, flat('#c8a068', .9) if (q, k) == (1, 4) else brass(), 10, 'y')
        for k in range(2):                                                        # ovens with a glowing window
            e, f = a + .07 + k * (w - .10) / 2, a + (k + 1) * (w - .10) / 2 + .02
            g.box(e, f, d - .035, d, .16, .56, paint('#2e313b', .35, .2, .3, under='#777777'))
            g.box(e + .05, f - .05, d - .075, d - .055, .50, .525, brass())
            for s in (e + .08, f - .08):
                g.box(s - .012, s + .012, d - .075, d - .035, .50, .525, brass())
        for k in range(3):                                                        # gas rings, three to a range
            e = a + w * (k + .5) / 3
            for dd in (d + .36, d + .92):
                g.lathe([(.27, .0), (.29, .022), (.24, .026), (.22, .0)], e, dd, top, iron(), 20)
                for s in range(4):
                    t = s * math.pi / 2 + .78
                    g.rod((e + .08 * math.cos(t), dd + .08 * math.sin(t), top + .035), (e + .27 * math.cos(t), dd + .27 * math.sin(t), top + .035), .012, iron(), 5)
    g.build()
    for q, (nm, u0, u1) in enumerate(names):
        a, b = X(u0), X(u1)
        g = G('name plate')
        ww = .66 if q == 0 else 1.10
        g.box((a + b) / 2 - ww / 2, (a + b) / 2 + ww / 2, d - .165 - .012, d - .165, top - .175, top - .035, brass())
        g.build()
        word(nm, (a + b) / 2, top - .105, .095, '#3a1c10', d - .180, ww * .84)
        for k in range(2):                                                        # oven windows
            w = b - a
            e, f = a + .07 + k * (w - .10) / 2, a + (k + 1) * (w - .10) / 2 + .02
            hot = (q, k) != (1, 0)
            sets = []
            for i in range(3 if hot else 1):
                with grab() as o:
                    g = G('fire noink')
                    g.box(e + .16, f - .16, d - .042, d - .036, .23, .43, emit(('#ff7a28', '#ff8c34', '#ff6a1e')[i], 1.0, (1.7, 2.0, 1.5)[i]) if hot else flat('#1a1418', .3))
                    rr = random.Random(q * 10 + k * 3 + i)
                    for t in range(5 if hot else 0):
                        c0 = e + .22 + t * (f - e - .44) / 4 + rr.uniform(-.03, .03)
                        h_ = rr.uniform(.08, .17)
                        g.poly([(c0 - .05, d - .046, .235), (c0 + .05, d - .046, .235), (c0 + rr.uniform(-.03, .03), d - .046, .235 + h_)], emit('#ffd070', 1.2, 2.6))
                    g.build()
                sets.append(o)
            if hot:
                def pose(i, S=sets):
                    for j, o in enumerate(S):
                        for t in o:
                            t.hide_render = j != max(i, 0) % 3
                K.anim(f'oven{q}{k}', geo.bounds(sum(sets, []), 2.), 3, (6, 5, 0, 7)[q * 2 + k], pose)
            else:                                                                 # the cold one has a tenant
                word('CAT. ASK FIRST.', (e + f) / 2, .33, .075, '#ffe8b8', d - .050, .62, MARK)
        K.glow((u0 + u1) / 2, 186, 42, '#ff9a4a', .20, 'flame')
    # flames under the pots
    for q, us in enumerate(((186, 230), (258, 296))):
        sf._flicking(f'gas{q}', [sum((sf._flames(X(u), d + .36, top + .01, .24, .75, 9, i * 7 + k, ('#4a8aff', '#ffb050')) for k, u in enumerate(us)), []) for i in range(4)], 9)
    pots(K, d, top)


def pots(K, d, z):
    z += .06
    g = G('pots')
    c, dd = cop(.05), d + .40
    x = X(186)                                                                    # the soup. It has been the soup for eleven years
    g.lathe([(0, 0), (.34, 0), (.36, .04), (.36, .50), (.385, .51), (.385, .54), (.35, .54)], x, dd, z, c, 30)
    for s in (-1, 1):
        g.tube([(x + s * .36, dd, z + .42), (x + s * .47, dd, z + .42), (x + s * .47, dd, z + .33), (x + s * .36, dd, z + .33)], .020, brass(), 7)
    x2 = X(208.5)
    g.lathe([(0, 0), (.20, 0), (.22, .03), (.22, .24), (.235, .25), (.21, .25)], x2, d + .92, z, cop(-.1), 24)
    g.tube([(x2 + .22, d + .92, z + .20), (x2 + .52, d + .86, z + .26)], .018, brass(), 6)
    x3 = X(230)
    g.lathe([(0, 0), (.24, 0), (.30, .08), (.31, .09), (.28, .085), (0, .05)], x3, dd, z, steel(), 26)
    g.tube([(x3 + .28, dd - .05, z + .08), (x3 + .62, dd - .22, z + .15)], .020, black(), 7)
    for k in range(5):
        a = k * 1.256
        g.ball(x3 + .14 * math.cos(a), dd + .13 * math.sin(a), z + .10, .055, flat('#e8b04a', .5), 9, .035)
    x4 = X(258)                                                                   # long fish kettle
    g.box(x4 - .42, x4 + .42, dd - .15, dd + .15, z, z + .24, cop(-.04))
    g.box(x4 - .44, x4 + .44, dd - .17, dd + .17, z + .24, z + .265, cop(.15))
    g.tube([(x4 - .08, dd, z + .265), (x4 - .06, dd, z + .33), (x4 + .06, dd, z + .33), (x4 + .08, dd, z + .265)], .016, brass(), 6)
    x5 = X(297)
    g.lathe([(0, 0), (.27, 0), (.29, .03), (.29, .36), (.31, .37), (.31, .39), (.28, .39)], x5, dd, z, steel(), 28)
    g.tube([(x5 - .03, dd - .05, z + .30), (x5 + .16, dd - .22, z + .86)], .018, wood('#c89a5a', along='z'), 6)
    x6 = X(279)
    g.lathe([(0, 0), (.17, 0), (.19, .10), (.14, .22), (.06, .26), (.03, .30), (0, .31)], x6, d + .95, z, paint('#c8402c', .25, .15, .2), 22)
    g.tube([(x6 + .15, d + .93, z + .10), (x6 + .27, d + .90, z + .20), (x6 + .30, d + .90, z + .24)], [.035, .025, .020], paint('#c8402c', .25, .15, .2), 8)
    for u in (194, 224, 262, 284):                                                # towels over the rail
        a, m = X(u), cloth(('#f0ece0', '#c8d8dc', '#f0ece0', '#e8c8b0')[u % 4], ('#b84a3a', None, '#3a6a8a', None)[u % 4], .05)
        g.sheet(lambda p, v, a=a: (a + (p - .5) * .30, d - .175 - .010 * math.sin(p * 9), .74 - .40 * (1 - v)), 8, 4, m)
    g.build()
    word('SOUP', x, z + .26, .12, '#5a2412', dd - .372, .34, SLAB)
    with grab() as o:                                                             # lid that talks
        g = G('lid')
        g.lathe([(.37, 0), (.36, .03), (.20, .08), (.05, .10), (.03, .13), (.05, .16), (0, .17)], 0, 0, 0, cop(.12), 28)
        g.build([(x, dd, z + .55)])
    seq = ((0, 0), (.05, .02), (0, 0), (-.05, .018), (.03, .012))

    def pose(i):
        for e in o:
            e.rotation_euler = (0, seq[max(i, 0)][0], 0)
            e.location = (x, dd, z + .55 + seq[max(i, 0)][1])
    K.anim('lid', geo.bounds(o, 3.), 5, 14, pose, wait=[3, 8], runs=6)
    K.add_ambient('steam', 188, SY(z + .72, dd))
    K.add_ambient('steam', 298, SY(z + .45, dd))
    K.add_ambient('steam', 234, SY(z + .15, dd), rate=.6)
    # copper on the rail under the lip, y 128 to 150
    dr = -1.30
    zr = Z(124.5, dr)
    g = G('pan rail')
    g.tube([(X(166), dr, zr + .05), (X(314), dr, zr + .05)], .020, brass(), 8)
    row = (('pan', .21, .30), ('sauce', .15, .26), ('ladle', .09, .40), ('pan', .17, .28), ('lid', .22, .0), ('sauce', .18, .24), ('pan', .24, .22), ('skim', .10, .38), ('sauce', .13, .28), ('lid', .17, .0),
           ('pan', .20, .30), ('ladle', .08, .44), ('sauce', .16, .22), ('pan', .15, .32))
    x = X(170)
    free = []
    for i, (k, q, ln) in enumerate(row):
        x += q + .035
        if i in (3, 8):
            free.append((k, x, q, ln, cop(.10)))
        elif x + q < X(313):
            pan(g, x, dr - .03 * (i % 2), zr, q, (cop(.10), cop(-.12), cop(.22), old_cop())[i % 4], k, ln)
        x += q + .035
    g.build()
    for i, (k, xx, q, ln, m) in enumerate(free):
        with grab() as o:
            g = G('pan loose')
            pan(g, xx, dr - .04, zr, q, m, k, ln)
            g.build()
        K.sprite(f'pan{i}', 'sway', U(xx), SY(zr + .04, dr - .04), o, amp=(2.6, 3.4)[i], speed=(.8, 1.1)[i])


# ================================================================================================= x 318..480: plates that never stop
SLIPS = (('NO. 31', ('SOUP', 'NO SALT', 'NO TALK')), ('HIM', ('EGG', 'ANOTHER', 'EGG')), ('POND', ('1 LEMON', 'FLOATING')), ('TBL 4', ('SORRY', 'FOR THE', 'SOUP')), ('US', ('STEW', 'x 12')), ('NO. 9', ('TOAST', 'CUT', 'SQUARE')),
         ('HIM', ('EGG NO.', 'THREE')), ('ROOF', ('COFFEE', 'WITH', 'A LID')), ('TBL 1', ('CAKE', 'SENT', 'BACK')), ('NO. 31', ('ICE.', 'JUST ICE')), ('BRIDE', ('CHIPS', 'PLEASE')))


def plates(K):
    # order slips like bunting: two wires, y 100 to 128
    r = K.rng
    d = -1.05
    g = G('wires noink')
    pts = [((X(322), d, Z(97, d)), (X(402), d, Z(99, d))), ((X(402), d, Z(99, d)), (X(482), d, Z(96, d)))]
    sag = .17
    for a, b in pts:
        g.wire(a, b, sag, .008, steel(), 16)
    g.build()
    n = 0
    for w, (a, b) in enumerate(pts):
        m = 6 if w == 0 else 5
        for i in range(m):
            t = (i + .55) / m
            x, z = a[0] + (b[0] - a[0]) * t, a[2] + (b[2] - a[2]) * t - sag * 4 * t * (1 - t)
            head, rows = SLIPS[n]
            with grab() as o:
                q = G('peg')
                q.box(x - .018, x + .018, d - .03, d + .01, z - .05, z + .04, wood('#d8a868', along='z'))
                q.build()
                geo.card(slip_png(head, rows, n, ('#f8f0dc', '#f4e4b8', '#e8ecec', '#f6dcd0')[n % 4]), x, z - .24, .33, .45, y=d - .02, glow=.22, name='card sharp')
            if n in (1, 4, 6, 9):
                K.sprite(f'slip{n}', 'sway', U(x), SY(z, d), o, amp=(4.0, 3.0, 5.0, 3.6)[n % 4], speed=(.9, 1.2, .8, 1.05)[n % 4])
            n += 1
    # the rail: an endless chain, back at y 134, in front at y 146
    yb, yf, z = -.16, -1.44, 2.41
    xa, xb, R_ = X(335), X(461), (yb - yf) / 2
    L = xb - xa
    P = 2 * L + TAU * R_
    N, FR = 24, 6

    def at(s):
        s %= P
        if s < L:
            return xa + s, yf
        s -= L
        if s < math.pi * R_:
            a = s / R_ - math.pi / 2
            return xb + R_ * math.cos(a) * .55, (yf + yb) / 2 + R_ * math.sin(a)
        s -= math.pi * R_
        if s < L:
            return xb - s, yb
        a = (s - L) / R_ + math.pi / 2
        return xa + R_ * math.cos(a) * .55, (yf + yb) / 2 + R_ * math.sin(a)
    g = G('chain rail')
    ring = [at(P * k / 80) for k in range(81)]
    zt = z + .30
    g.tube([(x, y, zt) for x, y in ring], .032, steel(), 8)
    g.tube([(x, y, zt + .09) for x, y in ring], .018, brass(), 6)
    for u in (344, 400, 456):                                                     # hung from the flue
        for y in (yf, yb):
            g.tube([(X(u), y, zt), (X(u), y, Z(48, y))], .014, iron(), 5)
        g.box(X(u) - .03, X(u) + .03, yf - .03, yb + .03, zt + .10, zt + .15, iron())
    x = xb + .30                                                                  # the motor, with a boot print where one kicks it
    g.box(x - .10, x + .20, -.50, -.10, zt - .05, zt + .22, paint('#3f6a5a', .4, .4, .5))
    g.lathe([(.10, 0), (.14, .02), (.14, .06), (0, .07)], x + .05, -.30, zt + .22, brass(), 18)
    g.build()
    gp = G('plate noink')
    pl, rim = flat('#f4f1e8', .22, .5), flat('#2f5a80', .3)
    gp.lathe([(0, -.012), (.095, -.012), (.150, -.030), (.170, -.034), (.172, -.022), (.10, .0), (0, .004)], 0, 0, 0, pl, 20, 'y')
    gp.lathe([(.136, -.0275), (.150, -.0325)], 0, -.0015, 0, rim, 20, 'y')
    gp.tube([(0, .01, .30), (0, .01, .14)], .009, iron(), 4)
    gp.tube([(-.10, -.035, -.10), (-.12, .015, -.16), (0, .015, -.19), (.12, .015, -.16), (.10, -.035, -.10)], .009, iron(), 4)
    o = gp.build(at=[(*at(P * k / N), z) for k in range(N)])

    def pose(i):
        for k, e in enumerate(o):
            x, y = at(P * (k + max(i, 0) / FR) / N)
            e.location = (x, y, z)
    K.anim('plates', (318, 478, 125, 154), FR, 9, pose)
    # under it, on the wall: the twelve bowls, and the bells of the house
    y = 164
    g = G('bowl shelf')
    zz = Z(y)
    g.box(X(322), X(424), -.30, 0, zz - .035, zz, sf.ss())
    for a in (X(328), X(418)):
        g.prism([(-.26, zz - .035), (0, zz - .035), (0, zz - .20)], a - .015, a + .015, iron())
    for k in range(12):
        x = X(327) + k * .292
        g.lathe([(.05, 0), (.055, .02), (.115, .10), (.128, .13), (.120, .13), (.05, .03), (0, .025)], x, -.15, zz, flat(('#f2eee2', '#e8dcc8', '#eef0ee')[k % 3], .15, .6), 20)
        g.lathe([(.119, .108), (.126, .124)], x, -.151, zz, flat(('#c8583a', '#3a6a8a', '#c8583a', '#5a8a5a')[k % 4], .3), 20)
    g.build()
    bells(K, 461, 161)
    bench(K)
    K.glow(400, 150, 44, '#ffe0b0', .10)


def bells(K, u, y):
    """who in the house wants something"""
    x, z = X(u), Z(y)
    w, h = 1.28, .66
    g = G('bell board')
    g.box(x - w / 2, x + w / 2, -.12, 0, z - h / 2, z + h / 2, wood('#5a3424', rough=.35))
    g.box(x - w / 2 - .03, x + w / 2 + .03, -.15, 0, z + h / 2, z + h / 2 + .04, wood('#6a4030', rough=.35))
    rows = ('BOARDROOM', 'FLOOR 31', 'THE POND', 'HIM')
    for i, t in enumerate(rows):
        a, b = x - w / 2 + .06 + (i % 2) * (w / 2 - .02), z + h * (.24 if i < 2 else -.22)
        g.box(a, a + w / 2 - .10, -.126, -.12, b - .12, b + .12, flat('#efe4c8', .6))
    g.build()
    for i, t in enumerate(rows):
        a, b = x - w / 2 + .06 + (i % 2) * (w / 2 - .02), z + h * (.24 if i < 2 else -.22)
        word(t, a + (w / 2 - .10) / 2, b + .045, .10, INK, -.130, .46 if len(t) > 4 else .24)
        with grab() as o:
            q = G('bell lamp noink')
            q.lathe([(0, -.03), (.030, -.02), (.034, 0)], a + (w / 2 - .10) / 2, -.128, b - .065, emit('#ff5a2c', 5., 3.) if i == 3 else flat('#8a4a3a', .3), 12, 'y')
            q.build()
        if i == 3:
            lx, ly = U(a + (w / 2 - .10) / 2), SY(b - .065, -.13)
            K.flicker('him', (lx - 5, lx + 5, ly - 5, ly + 5), o, 'blink', period=1.3, duty=.5)
            K.glow(lx, ly, 9, '#ff6a3a', .16, link='him')


def bench(K):
    """where the plates come from: a steel bench with the big sink"""
    d, z = -.92, .90
    a, b = X(330), X(480)
    s, s2 = sf.ss('#a4b0b8', .32), sf.ss('#808c96', .4)
    g = G('wash bench')
    xs = X(352)                                                                   # sink from xs - .7 to xs + .7
    for p, q in ((a, xs - .70), (xs + .70, b)):
        g.box(p, q, d, -.02, z - .05, z, s)
    g.box(xs - .70, xs + .70, d, d + .06, z - .05, z, s)
    g.box(xs - .70, xs + .70, -.10, -.02, z - .05, z, s)
    g.box(xs - .70, xs + .70, d + .04, -.06, z - .16, z - .12, flat('#dcecf0', .5))
    g.box(xs - .74, xs + .74, d + .015, d + .03, z - .42, z - .05, s2)
    g.box(a, b, -.05, -.02, z, z + .10, s)
    for x in (a + .06, xs + .80, b - .06):
        g.box(x - .03, x + .03, d + .03, d + .09, 0, z - .05, s2)
    g.box(xs + .80, b, d + .06, -.08, .26, .29, s2)
    g.tube([(xs, -.05, z + .02), (xs, -.05, z + .44), (xs, -.12, z + .52), (xs, -.34, z + .50), (xs, -.42, z + .38)], .022, chrome(), 8)
    for sd in (-1, 1):
        g.lathe([(.03, 0), (.03, .08), (.05, .09), (0, .10)], xs + sd * .22, -.08, z, brass(), 10)
    r = random.Random(12)
    for k in range(26):                                                           # foam
        g.ball(xs + r.uniform(-.58, .58), r.uniform(d + .12, -.18), z - .10 + r.uniform(0, .05), r.uniform(.05, .11), flat('#f4fbff', .4), 9)
    for k in range(3):
        g.lathe([(0, 0), (.15, .005), (.155, .02), (0, .015)], xs - .3 + k * .16, d + .34, z + .02 + .02 * k, flat('#f4f1e8', .2), 18)
    for x, n, q in ((X(388), 13, .165), (X(401), 8, .165), (X(414), 17, .15)):    # clean, every pile another height
        for k in range(n):
            g.lathe([(0, 0), (.09, 0), (q, .018), (q, .024), (0, .012)], x + r.uniform(-.006, .006), d + .36, z + k * .026, flat('#f4f1e8' if (k + n) % 6 else '#a8c0d0', .2, .5), 20)
    x = X(422.5)
    for k in range(3):                                                            # cutlery in tins
        g.lathe([(.07, 0), (.075, .16), (.07, .16), (.06, .02)], x + k * .20, d + .34, z, flat(('#c8543a', '#5a8a7a', '#d8b050')[k], .4, .4, .3), 14)
        for t in range(6):
            q = t * 1.05 + k
            g.tube([(x + k * .20 + .03 * math.cos(q), d + .34 + .03 * math.sin(q), z + .03), (x + k * .20 + .07 * math.cos(q), d + .34 + .05 * math.sin(q), z + .30 + .03 * (t % 2))], .008, chrome(), 4)
    x = X(440)                                                                    # the staff's pot: big, enamel, chipped
    g.lathe([(0, 0), (.17, 0), (.19, .05), (.17, .28), (.10, .34), (.09, .36), (.03, .39), (0, .42)], x, d + .36, z, paint('#3a6a9a', .25, .3, .3, under='#1c2028'), 24)
    g.tube([(x + .17, d + .36, z + .10), (x + .30, d + .34, z + .30)], [.035, .022], paint('#3a6a9a', .25, .3, .3), 8)
    g.tube([(x - .15, d + .36, z + .28), (x - .28, d + .36, z + .24), (x - .27, d + .36, z + .10), (x - .17, d + .36, z + .08)], .016, black(), 7)
    for k in range(4):                                                            # sacks and tins under it
        g.lathe([(0, 0), (.16, 0), (.16, .34), (.14, .36), (0, .36)], xs + 1.06 + k * .60 + .08 * (k % 2), d + .34, .29, paint(('#b84a34', '#d8b04a', '#4a7a6a', '#b84a34')[k], .35, .3, .4), 20)
    g.build()
    for k, t in enumerate(('PEAS', 'TEA', 'BEANS', 'PEAS')):
        word(t, xs + 1.06 + k * .60 + .08 * (k % 2), .46, .09, '#fff2d4', d + .172, .20)
    K.add_ambient('steam', 352, 172, rate=.8)
    # the pond comes through the ceiling here
    ins.bucket(K, 319, 222, c='#9aa8b0', drip=True, top=70)
    geo.card(note((('NO', MARK, 60, 32, '#1c3a6a'), ('APPOINTMENT', MARK, 50, 82, '#1c3a6a')), '#f6efdc', 240, 116), X(319), Z(213, D(222) - .30), .62, .30, y=D(222) - .30, glow=.2, rot=.04, name='card sharp')


# ================================================================================================= x 480..640: the board, the phone, the cake
def board(K):
    new = K.state == 'thanks'
    u, y, w, h = 505, 143, 1.76, 1.24
    x, z = X(u), Z(y)
    g = G('board frame')
    wd = wood('#6a4630', rough=.4)
    g.box(x - w / 2 - .07, x + w / 2 + .07, -.06, 0, z - h / 2 - .07, z + h / 2 + .07, wd)
    g.box(x - w / 2 - .10, x + w / 2 + .10, -.17, -.0, z - h / 2 - .11, z - h / 2 - .07, wd)            # ledge for the chalk
    g.tube([(x - .22, -.06, z + h / 2 + .05), (x - .22, -.30, z + h / 2 + .20)], .013, brass(), 6)
    g.tube([(x + .22, -.06, z + h / 2 + .05), (x + .22, -.30, z + h / 2 + .20)], .013, brass(), 6)
    g.tube([(x - .40, -.31, z + h / 2 + .19), (x + .40, -.31, z + h / 2 + .19)], .050, cop(), 12)
    zl = z - h / 2 - .07
    g.tube([(x + .26, -.12, zl + .015), (x + .36, -.11, zl + .015)], .014, flat('#ffffff', .9), 6)
    g.box(x - .56, x - .34, -.15, -.07, zl, zl + .06, wood('#c89a5a'))
    g.box(x - .56, x - .34, -.15, -.07, zl + .0, zl + .02, flat('#8a8e90', .9))
    if new:                                                                       # somebody has put a flower there
        g.lathe([(.035, 0), (.045, .02), (.045, .10), (.025, .14), (.025, .16)], x + .62, -.12, zl, glass('#a8d8e0', .3), 12)
        g.tube([(x + .62, -.12, zl + .02), (x + .60, -.12, zl + .30)], .007, flat('#3f8a4a'), 5)
        for k in range(8):
            a = k * TAU / 8
            g.ball(x + .60 + .045 * math.cos(a), -.13, zl + .32 + .045 * math.sin(a), .028, flat('#fff4e8', .7), 8)
        g.ball(x + .60, -.145, zl + .32, .028, flat('#f0b030', .7), 8)
    g.build()
    put(board_png('1' if new else '0'), u, y, w, h, .066, glow=.22)
    geo.light('AREA', (x, -.42, z + h / 2 + .10), 8, '#ffdca8', .8, (math.radians(35), 0, 0), .06)
    K.glow(u, y, 34, '#ffe0b0', .10)


def napkins(K):
    """he folds napkins now. You should see the edges"""
    y = 212
    d = D(y)
    x, z = X(505), .74
    g = G('napkin table')
    wd = wood('#8a6a4c', rough=.45)
    g.box(x - .86, x + .86, d, d + .62, z - .05, z, wd)
    for a in (x - .78, x + .78):
        for e in (d + .06, d + .56):
            g.box(a - .03, a + .03, e - .03, e + .03, 0, z - .05, wd)
    g.box(x - .80, x + .80, d + .05, d + .57, .20, .23, wd)
    wh, sh = flat('#fbf8f0', .8), flat('#d8dce4', .8)
    r = random.Random(4)
    for k in range(5):                                                            # stacks in the shelf below
        for j in range(4 + (k * 3) % 5):
            g.box(x - .70 + k * .30, x - .46 + k * .30, d + .14, d + .46, .232 + j * .032, .258 + j * .032, wh if j % 2 else sh)
    # the cathedral: fans, crowns and a tower
    lv = (((-.62, .16), (-.44, .20), (-.26, .24), (-.08, .28), (.10, .28), (.28, .24), (.46, .20), (.64, .16)), ((-.22, .24), (-.05, .28), (.12, .28), (.29, .22)), ((-.08, .24), (.10, .24)), ((.01, .34),))
    zz = z
    for j, row in enumerate(lv):
        for a, h in row:
            e = d + .30 + .05 * (j % 2)
            for s in (-1, 1):
                g.poly([(x + a, e - .07, zz), (x + a + s * .088, e, zz), (x + a, e, zz + h)][::s], wh if s < 0 else sh)
                g.poly([(x + a + s * .088, e, zz), (x + a, e + .08, zz), (x + a, e, zz + h)][::s], sh)
        zz += (.150, .150, .145, 0)[j]
        if j < 3:
            q = (row[0][0] - .05, row[-1][0] + .05)
            g.box(x + q[0], x + q[1], d + .20, d + .42, zz, zz + .012, wh)
    g.build()
    geo.card(note((('LOOK AT', MARK, 50, 32, '#1c3a6a'), ('THE EDGES', MARK, 50, 82, '#1c3a6a')), '#fff6dc', 220, 114), x, z - .19, .52, .27, y=d - .012, rot=-.03, glow=.2, name='card sharp')


NUMBERS = (('4-1188', 543.5, 158, .03), ('BABYSITTER 5-0142', 560, 137.2, .01), ('BUS: NO', 543.5, 164.5, -.04), ('DOC 7', 576, 158, .05), ('DOT 12', 576.5, 164, -.03), ('NOT HIM', 576, 170.5, .06), ('TUES?', 543, 171, .08))


def telephone(K, u, y):
    """black, heavy, polished by forty years of sleeves"""
    x, z, d = X(u), Z(y, -.02), -.02
    g = G('telephone')
    bk, hi = paint('#26242e', .18, .1, .15, under='#6a6a72', coat=.5), brass()
    g.box(x - .25, x + .25, d - .03, d, z - .38, z + .36, wood('#7a4a30', rough=.35))
    g.prism([(d - .24, z - .32), (d - .03, z - .32), (d - .03, z + .20), (d - .13, z + .20)], x - .19, x + .19, bk)
    dz, dy = z - .08, d - .205
    g.lathe([(0, -.030), (.125, -.026), (.140, -.012), (.140, .05)], x, dy, dz, hi, 28, 'y')
    g.lathe([(0, -.040), (.118, -.036), (.120, -.026)], x, dy, dz, flat('#f4ecd8', .4), 26, 'y')
    for k in range(10):
        a = .9 + k * .52
        g.lathe([(0, -.043), (.019, -.042)], x + .085 * math.sin(a), dy, dz + .085 * math.cos(a), flat('#26242e', .3), 9, 'y')
    g.lathe([(0, -.050), (.036, -.046)], x, dy, dz, flat('#c8402c', .4), 14, 'y')
    for s in (-1, 1):
        g.tube([(x + s * .09, d - .12, z + .18), (x + s * .09, d - .16, z + .26)], .020, hi, 7)
    g.tube([(x - .13, d - .17, z + .30), (x + .13, d - .17, z + .30)], .036, bk, 10)
    for s in (-1, 1):
        g.lathe([(.05, 0), (.075, -.05), (.07, -.075), (0, -.07)], x + s * .17, d - .17, z + .32, bk, 14)
    n = 70
    g.tube([(x - .19 - .16 * math.sin(t * math.pi) + .020 * math.cos(t * n), d - .14 + .020 * math.sin(t * n), z + .24 - .72 * math.sin(t * math.pi * .56) + .18 * t * t) for t in (i / 220 for i in range(221))], .008, bk, 4)
    g.build()


def phone(K):
    x0, x1 = X(535), X(585)
    g = G('phone panel')                                                          # one can write on plaster, not on tiles
    g.box(x0, x1, -.02, 0, Z(190), Z(133), paint('#e6dcc0', .8, .5, .8, under='#a89a80'))
    for a, b, c, e in ((x0 - .05, x1 + .05, Z(133), Z(133) + .05), (x0 - .05, x1 + .05, Z(190) - .05, Z(190)), (x0 - .05, x0, Z(190), Z(133)), (x1, x1 + .05, Z(190), Z(133))):
        g.box(a, b, -.035, 0, c, e, wood('#6a4630', rough=.4))
    g.build()
    put(note((('STAFF CALLS', BEBAS, 92, 48, '#fff2d4'), ('OUTSIDE LINE', BEBAS, 92, 132, '#ffc860')), '#7a2a24', 380, 180, '#fff2d4'), 560, 147, .98, .42, .035, glow=.32)
    telephone(K, 560, 164)
    for t, u, y, rot in NUMBERS:
        text(t, X(u), Z(y, -.024), .112, flat(PENCIL if t != 'NOT HIM' else '#a03a34'), ROCK, y=-.024, ext=.001, bev=0, width=min(1.30 if len(t) > 9 else .50, .092 * len(t)), rot=rot, name='t sharp')
    for i, t in enumerate(('YOUR MOTHER WOULD LIKE', 'TO HEAR FROM YOU.')):
        text(t, X(560), Z(180.5 + i * 5.2, -.024), .125, flat('#22243c'), MARK, y=-.024, ext=.001, bev=0, width=1.62 if i == 0 else 1.26, rot=.012, name='t sharp')
    g = G('pencil')                                                               # on a string, chewed
    a = (X(583.6), -.05, Z(141))
    g.wire(a, (X(583.4), -.06, Z(172)), .02, .005, flat('#e8e0c8'), 8)
    g.tube([(X(583.4), -.06, Z(172)), (X(582.8), -.06, Z(177))], .013, flat('#e8a830', .5), 6)
    g.build()
    K.glow(560, 158, 24, '#ffd8a0', .10)



def tier(g, cx, cy, z, r, h, a0, a1, m, inner):
    """a round of cake with a slice out between the angles a0 and a1"""
    n = 40
    A = [a1 + (TAU - (a1 - a0)) * k / n for k in range(n + 1)]
    p = [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in A]
    for (x, y), (x2, y2) in zip(p, p[1:]):
        g.poly([(x, y, z), (x2, y2, z), (x2, y2, z + h), (x, y, z + h)], m, True)
        g.poly([(cx, cy, z + h), (x, y, z + h), (x2, y2, z + h)], m)
    for (x, y), f in ((p[0], 1), (p[-1], -1)):
        for k in range(5):
            b, t = z + h * k / 5, z + h * (k + 1) / 5
            g.poly([(cx, cy, b), (x, y, b), (x, y, t), (cx, cy, t)][::f], inner[k % 2])
    for k in range(int(26 * r / .4)):                                             # piping round the foot and the edge
        a = a1 + (TAU - (a1 - a0)) * k / int(26 * r / .4)
        g.ball(cx + r * math.cos(a), cy + r * math.sin(a), z + .015, .030, m, 7)
        g.ball(cx + r * .97 * math.cos(a), cy + r * .97 * math.sin(a), z + h, .022, m, 7)


def cake(K):
    y = 222
    d = D(y)
    x, z = X(615), .78
    g = G('cake table')
    cl = cloth('#dfe4ea')
    g.box(x - .84, x + .84, d + .02, d + .92, z - .03, z, cl)
    g.sheet(lambda u, v: (x - .85 + 1.70 * u, d + .012 - .03 * math.sin(u * 31) * (1 - v), .20 + (z - .20) * v + .03 * math.sin(u * 31) * (1 - v)), 60, 4, cl)
    for a in (x - .72, x + .72):
        g.box(a - .03, a + .03, d + .08, d + .14, 0, .24, iron())
    cy = d + .46
    g.lathe([(0, 0), (.20, 0), (.14, .03), (.06, .06), (.06, .12), (.52, .14), (.53, .16), (0, .16)], x, cy, z, chrome(), 34)
    ic, sp = flat('#fdf3e8', .5), (flat('#e8b868', .9), flat('#d8606a', .8))
    a0, a1 = math.radians(-84), math.radians(-38)
    z0 = z + .16
    tier(g, x, cy, z0, .47, .27, a0, a1, ic, sp)
    tier(g, x, cy, z0 + .27, .34, .24, a0, a1, ic, sp)
    tier(g, x, cy, z0 + .51, .21, .21, 0, 1e-4, ic, sp)
    r = random.Random(6)
    for k in range(22):                                                           # sugar roses run down in a line, one has fallen off
        t = k / 21
        a = math.radians(-130 - 40 * math.sin(t * 5))
        rr, zz = ((.49, z0 + .05 + t * .5) if t < .45 else (.36, z0 + .29 + (t - .45) * .6) if t < .78 else (.22, z0 + .53 + (t - .78) * .8))
        g.ball(x + rr * math.cos(a), cy + rr * math.sin(a), zz, .034, flat(('#e88a9a', '#f0b0a0', '#d86a80')[k % 3], .7), 8)
    g.ball(x - .66, d + .16, z + .03, .036, flat('#e88a9a', .7), 9)
    g.tube([(x + .16, cy - .26, z0 + .20), (x + .24, cy - .36, z0 + .56)], .010, chrome(), 6)     # the fork
    for k in (-1, 0, 1):
        g.tube([(x + .16 + k * .018, cy - .26, z0 + .20), (x + .15 + k * .018, cy - .25, z0 + .10)], .006, chrome(), 4)
    # they have sat down in the gap and let their feet hang
    bx, by, bz = x + .10, cy - .24, z0 + .28
    for s, body, hair in ((-1, '#23262e', '#4a3020'), (1, '#ffffff', '#c8783a')):
        q = bx + s * .075
        g.lathe([(.055, 0), (.050, .07), (.030, .13), (0, .14)], q, by, bz, flat(body, .6), 12)
        g.ball(q, by - .005, bz + .185, .052, flat('#f0c8a0', .7), 12)
        g.ball(q, by + .018, bz + .205, .054, flat(hair, .8), 12)
        for e in (-.02, .02):
            g.tube([(q + e, by - .03, bz + .02), (q + e, by - .11, bz + .01), (q + e, by - .12, bz - .09)], .014, flat(body, .6), 6)
    g.build()
    geo.card(note((('YESTERDAY\'S WEDDING', BEBAS, 56, 34, INK), ('HELP YOURSELF.', MARK, 46, 84, '#b02a24'), ('THEY DIDN\'T.', MARK, 46, 130, '#b02a24')), '#fff6dc', 320, 160), x - .28, z - .24, .80, .40, y=d - .034, rot=.02, glow=.2, name='card sharp')
    K.glow(612, 176, 26, '#ffe4c0', .13)
    ins.pendant(K, 606, 112, d=-1.4, style='enamel', c='#2a4a54', power=62, name='lamp cake')


JACKETS = ('MAGS', 'JOAN', 'YOUR NAME HERE', 'PIP', 'BIG LEN')


def jackets(K):
    """white jackets, the names inked inside the collars"""
    y = 126
    z = Z(y)
    g = G('jackets')
    us = (593, 602.2, 611.4, 620.6, 629.8)
    g.box(X(588), X(634), -.03, 0, z - .05, z + .05, wood('#6a4630', rough=.4))
    cards = []
    for i, (u, t) in enumerate(zip(us, JACKETS)):
        x, zz = X(u), z - .05
        m = cloth(('#f6f3ea', '#eceae4', '#fbf8f0', '#e8ecee', '#ffffff')[i])
        g.tube([(x, -.02, z), (x, -.10, z - .01), (x, -.12, z + .04)], .010, brass(), 5)
        v = len(g.v)
        ins._coat(g, x, -.02, zz, '#f4f1e8', 'jacket', random.Random(i))
        g.v[v:] = [(x + (p[0] - x) * .80, p[1], p[2]) for p in g.v[v:]]
        g.poly([(x - .115, -.150, zz + .0), (x + .115, -.150, zz + .0), (x + .02, -.162, zz - .24), (x - .02, -.162, zz - .24)][::-1], flat('#c8d0d8', .9))
        for s in (-1, 1):                                                         # collar, open
            g.poly([(x + s * .10, -.158, zz + .02), (x + s * .19, -.148, zz - .05), (x + s * .12, -.170, zz - .20), (x + s * .03, -.172, zz - .22)][::s], m)
            for k in range(3):
                g.ball(x + s * .06, -.150, zz - .30 - k * .10, .014, flat('#8a94a0', .4), 7)
        cards.append((t, x, zz))
    g.build()
    for t, x, zz in cards:
        geo.card(note((((t, MARK, 60, 34, '#1c2a6a'),) if len(t) < 9 else (('YOUR NAME', MARK, 30, 20, '#1c2a6a'), ('HERE', MARK, 30, 48, '#1c2a6a'))), '#fffaf0', 150, 68), x, zz - .045, .215, .10, y=-.166, glow=.35, name='card sharp')


# ================================================================================================= up high, in front
def high(K):
    r = K.rng
    g = G('pipes')
    for y, d, q, m in ((74, -.18, .085, paint('#b8b4a4', .7, .4, .7, under='#7a6a58')), (82, -.14, .045, old_cop()), (87.5, -.14, .030, paint('#b84034', .4, .3, .5))):
        z = Z(y, d)
        g.tube([(X(318), d, z), (X(760), d, z)], q, m, 12)
        for u in range(330, 740, 58):
            g.box(X(u) - .02, X(u) + .02, d - q - .01, 0, z - q - .012, z + q + .012, iron())
    for u, y in ((368, 74), (540, 74)):                                           # valve wheels
        z, d = Z(y, -.18), -.34
        g.tube([(X(u), -.2, z), (X(u), d, z)], .018, brass(), 7)
        g.ring(X(u), 0, z, .11, .14, d - .02, d + .01, paint('#c8402c', .35, .3, .3), 20)
        for k in range(3):
            a = k * TAU / 3 + .3
            g.rod((X(u), d, z), (X(u) + .12 * math.cos(a), d, z + .12 * math.sin(a)), .010, paint('#c8402c', .35, .3, .3), 5)
    x = X(319)                                                                    # where the pond comes in
    g.build()
    for u, y, t, c in ((420, 74, 'HOT', '#b02a24'), (590, 74, 'HOTTER', '#b02a24')):
        word(t, X(u), Z(y, -.27), .10, c, -.275, .055 * len(t) + .05)
    text('BELOW STAIRS', X(97), Z(8), .92, flat('#8294ac', .9), BEBAS, y=-.008, ext=.002, bev=0, name='t noink flat', width=5.0)
    text('ABOVE AVERAGE', X(121), Z(28.5), .34, flat('#d8dce4', .9), MARK, y=-.010, ext=.002, bev=0, name='t noink flat', width=2.3, rot=.03)
    ins.clock(K, 505, 106, r=.23, time=(7, 26), style='station', d=-.32, name='clock')
    put(note((('KITCHEN TIME', BEBAS, 60, 28, '#fff2d4'), ('5 MIN. AHEAD OF THEM', BEBAS, 40, 72, '#ffc860')), '#1f3a44', 300, 96), 532, 107, .74, .24, .33, glow=.2)
    put(note((('SPEAK', BEBAS, 60, 34, '#fff2d4'), ('UP', BEBAS, 60, 84, '#fff2d4')), '#7a2a24', 130, 116), 158, 142, .30, .27, .02, glow=.2)
    g = G('speaking tube')                                                        # the speaking tube to the boardroom, with a napkin in it
    x, z = X(158), Z(156)
    g.tube([(x, -.06, Z(100)), (x, -.06, z + .16), (x, -.12, z + .04), (x, -.20, z)], .030, brass(), 9)
    g.lathe([(.030, 0), (.045, -.05), (.085, -.10), (.090, -.105)], x, -.19, z, brass(), 18, 'y')
    for k in range(5):
        g.ball(x + .03 * math.cos(k * 1.3), -.30, z + .03 * math.sin(k * 1.3), .038, flat('#fbf8f0', .8), 8)
    g.build()
    lamp = geo.light('AREA', (X(404), -1.9, Z(100, -1.9)), 90, '#ffd6a4', 3.2, (0, 0, 0), .4)
    lamp.visible_glossy = False


def front(K):
    d = D(392)
    with grab() as o:                                                             # copper from the rack over our heads
        g, rr = G('fg pans'), random.Random(2)
        z = Z(-34, d)
        for i, (a, q, k, ln) in enumerate(((-.9, .32, 'pan', .7), (-.05, .22, 'sauce', .5), (.55, .15, 'ladle', .9), (1.05, .28, 'pan', .45))):
            pan(g, X(468) + a, d, z, q, cop(-.2), k, ln)
        g.build()
    K.front('pans', [(468, -6)], o, parallax=1.2, soft=.5, dark=.42)
    with grab() as o:                                                             # the pot nobody has washed yet
        g = G('fg pot')
        x = X(604)
        g.lathe([(0, 0), (.60, 0), (.62, .05), (.62, .62), (.66, .64), (.66, .69), (.60, .69)], x, d + .4, -.35, cop(-.2), 34)
        for s in (-1, 1):
            g.tube([(x + s * .62, d + .4, .15), (x + s * .80, d + .4, .15), (x + s * .80, d + .4, 0), (x + s * .62, d + .4, 0)], .035, brass(), 8)
        g.tube([(x + .1, d + .3, .30), (x + .48, d + .1, .86)], .03, wood('#c89a5a', along='z'), 7)
        g.build()
    K.front('pot', [(604, 396)], o, parallax=1.2, soft=.5, dark=.42)


def build(K):
    shell(K)
    for seed, part in enumerate((coats, hood, ranges, plates, board, napkins, phone, cake, jackets, high, front), 40):
        with own(K, seed):
            part(K)
    K.add_ambient('steam', 470, 60, rate=.5)
    K.add_ambient('embers', 240, 168, w=120, h=20, rate=.6)
