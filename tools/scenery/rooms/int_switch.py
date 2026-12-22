"""Switch House 4: the brain of the yard.

The picture: one black glass wall, fourteen metres long, on which the whole yard thinks in small lamps: loops, sidings, three trains that creep.
Out of its lower edge run the nerves, a brass wire for every lever, down to the iron frame. Everything else in the room serves it.
The light: green from the diagram, blue from the big window over the yard, two small warm places (the stove, the register lamp) and one red lamp, 4-C.

Small stories
* Signature: the lever chart, 9 = DO NOT. Lever 9 is tied down with a padlock and a bow. On the diagram siding 9 runs into a soup bowl: CANTEEN
  (int_canteen shows why: engine No. 9 is the kitchen now).
* The glass case with the interlocking gears: SHE THINKS. PLEASE WAIT.
* The breaker wall. 4-C at x 657: red handle, painted over twice, a chalk skull. breaker_on: thrown, its lamp green; line4_live: LINE 4 wakes on the diagram.
* The corner where Gus sat. gus_held: rope on the radiator, tin plate, two strokes on the wall. Afterwards a chalk fish: GONE FISHING.
* The pigeon-holes with the grey Greyline envelope; the calendar from his brother's bait shop.
* stripped, stripped_panel (train2): coils of copper by the door, half the panel peeled."""
import math
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from kit import art2d
from kit import inside as ins
from kit import shopfit as sf
from kit.arch import *
from scn import geo
from scn.all import *

FOOT = 196.
PREVIEW = ['nico', 'yard_brawler', 'gus', 'townb', 'grays_heavy']
LOOK = dict(ins.LOOKS['cool'], exposure=1.22, shadow_tint='#24406a', light_tint='#ffe0b0', tint=.12, bloom=.60)
META = dict(rim=dict(color='#a8ffd0', dir=[.1, 1.], strength=.40), cast_shadow=dict(dir=[.10, .32], alpha=.16),
            grade=dict(lift='#080c16', gain='#f8fbf6', saturation=1.0, contrast=1.03, vignette=.24))
LIGHTMAP = dict(level=.86, floor=.60, tint=(.97, 1., 1.02))
STATES = dict(
    gus_held=dict(region=(568, 634, 136, 230), requires='!rescued_gus'),
    stripped=dict(region=(12, 146, 150, 232), requires='quest:train2=step1'),
    stripped_panel=dict(region=(696, 752, 90, 206), requires='quest:train2=step1'),
    breaker_on=dict(region=(632, 688, 88, 196), requires='quest:train2=step2 | quest:train2=done'),
    line4_live=dict(region=(180, 560, 26, 44), requires='quest:train2=step2 | quest:train2=done'),
)

MARK, BEBAS, SLAB, STEN = 'PermanentMarker-Regular.ttf', 'BebasNeue-Regular.ttf', 'AlfaSlabOne-Regular.ttf', sf.STENCIL
INK, GRN, RED, AMB = '#161c26', '#3ae070', '#ff3a28', '#ffc040'
DX, DY, DW, DH = 176, 12, 388, 98                                                # the diagram on the wall, in units


def light(K):
    ins.light(K, 'cool', floor=.98, wall=.62, high=1.3, pools=[(60, .5), (215, .5), (310, .8), (420, .7), (510, .75), (600, .55), (690, .9), (775, .6)])


class own:
    """a part with its own dice, so that a story state cannot shift what is built after it"""
    def __init__(s, K, seed):
        s.K, s.seed = K, seed

    def __enter__(s):
        s.old, s.K.rng = s.K.rng, random.Random(s.seed)
        return s.K.rng

    def __exit__(s, *a):
        s.K.rng = s.old


def put(path, u, y, w, h, out=.03, rot=0., glow=.12, name='card sharp', **k):
    """hangs a picture `out` metres in front of the wall"""
    return geo.card(path, X(u), Z(y, -out), w, h, y=-out, rot=rot, glow=glow, name=name, **k)


# ================================================================================================= pictures
@art2d.cached
def sign_png(lines, bg='#f4ecd8', w=300, h=150, border=None, hole=False):
    """lines = ((words, font, size, middle line, colour), ...)"""
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    for t, f, s, y, c in lines:
        d.text((w / 2, y), t, font=art2d.fit(d, t, f, w * .88, s), fill=c, anchor='mm')
    if border:
        d.rectangle((4, 4, w - 5, h - 5), outline=border, width=max(3, h // 30))
    if hole:
        for a in (14, w - 14):
            for b in (14, h - 14):
                d.ellipse((a - 5, b - 5, a + 5, b + 5), fill='#3a2a24')
    return im


@art2d.cached
def below_png(w=1200, h=760):
    """the yard from above: rails run together towards the furnaces, the canteen glows with an engine's chimney on its roof"""
    r = random.Random(7)
    im = Image.new('RGB', (w, h))
    d = ImageDraw.Draw(im)
    stops = ((0, (30, 46, 84)), (.22, (70, 88, 134)), (.34, (150, 112, 134)), (.42, (240, 150, 92)), (.43, (52, 54, 78)), (1, (34, 36, 56)))
    for y in range(h):
        t = y / h
        for (a, ca), (b, cb) in zip(stops, stops[1:]):
            if a <= t <= b:
                q = (t - a) / (b - a)
                d.line((0, y, w, y), fill=tuple(int(i + (j - i) * q) for i, j in zip(ca, cb)))
                break
    sm = Image.new('RGBA', (w, h))
    s = ImageDraw.Draw(sm)
    for x0, y0, k in ((820, 120, 1.), (960, 160, .8), (250, 210, .6)):
        for i in range(24):
            q = i / 24
            x, y, a = x0 - q * 340 * k + r.uniform(-12, 12), y0 - q * 120 * k + r.uniform(-10, 10), (18 + 54 * q) * k
            s.ellipse((x - a, y - a * .7, x + a, y + a * .7), fill=(56, 60, 92, 90))
            s.ellipse((x - a * .6, y, x + a * .7, y + a * .68), fill=(206, 118, 92, 55))
    sm = sm.filter(ImageFilter.GaussianBlur(8))
    im.paste(sm, (0, 0), sm)
    far, near = '#383e62', '#1c2038'
    for x in range(0, w, 54):
        a = 270 + r.randrange(36)
        d.rectangle((x, a, x + 56, 326), fill=far)
        if r.random() < .6:
            d.rectangle((x + 14, a + 14, x + 22, a + 24), fill='#f0b070')
    for x, y, k in ((820, 116, 1.), (960, 158, .78)):
        d.polygon([(x - 26 * k, y), (x + 26 * k, y), (x + 36 * k, y + 90 * k), (x + 58 * k, 330), (x - 58 * k, 330), (x - 36 * k, y + 90 * k)], fill='#282e4e')
        for q in range(3):
            yy = y + (46 + q * 46) * k
            d.rectangle((x - (44 + 6 * q) * k, yy, x + (44 + 6 * q) * k, yy + 6), fill=near)
        d.line((x - 30 * k, y - 20, x - 150 * k, 330), fill=near, width=int(15 * k))
        d.ellipse((x - 22 * k, y - 14, x + 22 * k, y), fill='#ffb050')
    vx, vy = 560, 322                                                            # all rails end there
    for i, x in enumerate(range(-900, 2300, 190)):
        for q in (0, 46):
            d.line((vx + (x + q - vx) * .02, vy + 6, x + q, h + 60), fill='#8a7f96' if i % 3 else '#e0a07c', width=4)
        for k in range(14):                                                      # sleepers
            t = .05 + (k / 14) ** 2 * .95
            a, b, yy = vx + (x - 14 - vx) * t, vx + (x + 60 - vx) * t, vy + (h + 60 - vy) * t
            d.line((a, yy, b, yy), fill='#2a2438', width=max(1, int(9 * t)))
    d.rectangle((vx - 300, vy - 6, vx + 420, vy + 10), fill='#40446a')
    for x, y, k, c in ((420, 470, 1., '#6a3a36'), (330, 560, 1.35, '#3c5a6a'), (760, 450, .9, '#7a5c38'), (850, 540, 1.3, '#5a4258')):          # wagons from above
        d.polygon([(x, y), (x + 54 * k, y), (x + (64 if x > vx else 40) * k, y + 84 * k), (x - (0 if x > vx else 22) * k, y + 84 * k)], fill=c)
        d.polygon([(x + 8 * k, y + 8 * k), (x + 46 * k, y + 8 * k), (x + (52 if x > vx else 32) * k, y + 62 * k), (x + (8 if x > vx else -10) * k, y + 62 * k)], fill='#201e30')
        d.rectangle((x - (0 if x > vx else 22) * k, y + 84 * k, x + (64 if x > vx else 40) * k, y + 112 * k), fill=near)
    # the canteen
    d.rectangle((60, 380, 300, 500), fill='#6a4a40')
    d.polygon([(40, 384), (90, 330), (290, 330), (320, 384)], fill='#2c2a40')
    d.rectangle((236, 262, 262, 352), fill='#22202e')
    d.rectangle((230, 256, 268, 272), fill='#d8a850')
    for i in range(4):
        d.rectangle((78 + i * 56, 408, 116 + i * 56, 456), fill='#ffd070')
        d.line((97 + i * 56, 408, 97 + i * 56, 456), fill='#6a4a40', width=5)
    d.text((180, 480), 'CANTEEN', font=art2d.font(BEBAS, 34), fill='#ffe0a0', anchor='mm')
    for x, y, a, c in ((640, 392, '#ff4a34', '#26382e'), (1050, 380, '#38242a', '#50f090'), (480, 372, '#38242a', '#50f090')):
        d.rectangle((x - 4, y, x + 4, y + 130), fill='#12162a')
        d.rectangle((x - 14, y - 5, x + 14, y + 50), fill='#12162a')
        d.ellipse((x - 9, y + 1, x + 9, y + 19), fill=a)
        d.ellipse((x - 9, y + 26, x + 9, y + 44), fill=c)
    gl = Image.new('RGB', (w, h))
    q = ImageDraw.Draw(gl)
    for x, y, a, c in ((820, 110, 110, '#a04a18'), (960, 154, 80, '#8a3c14'), (180, 440, 150, '#7a4a14'), (640, 402, 44, '#a01c10'), (1050, 414, 44, '#0e6030'), (480, 406, 40, '#0e6030')):
        q.ellipse((x - a, y - a, x + a, y + a), fill=c)
    return ImageChops.screen(im, gl.filter(ImageFilter.GaussianBlur(30)))


# ---- the diagram: everything in units from its upper left corner
L4, SP, M2, S7, S8, S9 = 24, 40, 54, 66, 77, 88


def _arc(cx, cy, rx, ry, a0, a1, n=20):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


TRACKS = (
    [(12, L4), (376, L4)],                                                        # LINE 4
    [(376, SP), (44, SP)] + _arc(44, (SP + S8) / 2, 34, (S8 - SP) / 2, 270, 90) + [(44, S8), (330, S8)] + _arc(330, (SP + S8) / 2, 30, (S8 - SP) / 2, 90, -90),      # the great loop
    [(376, M2), (46, M2)] + _arc(46, (M2 + S7) / 2, 20, (S7 - M2) / 2, 270, 90, 12) + [(46, S7), (318, S7)],    # the small one in it
    [(84, S8), (104, S9), (196, S9)],                                            # siding 9
    [(150, SP), (166, M2)], [(238, M2), (222, SP)], [(120, M2), (134, S7)], [(212, S7), (228, S8)], [(262, S8), (276, S7)], [(290, S7), (304, M2)],
    [(240, S8), (260, S9), (318, S9)],
)


@art2d.cached
def diagram_png(w, h, live, seed=3):
    k = w / DW
    im = Image.new('RGB', (w, h), '#0b1518')
    d = ImageDraw.Draw(im)
    for x in range(0, DW, 8):                                                    # a grid one feels more than sees
        d.line((x * k, 0, x * k, h), fill='#101f22', width=2)
    for y in range(0, DH, 8):
        d.line((0, y * k, w, y * k), fill='#101f22', width=2)
    gl = Image.new('RGB', (w, h))
    q = ImageDraw.Draw(gl)
    for i, t in enumerate(TRACKS):
        p = [(x * k, y * k) for x, y in t]
        c = ('#e8f0d8' if live else '#4a5a5a') if i == 0 else '#dcead8'
        q.line(p, fill='#1c5a48' if i or live else '#0c1c1c', width=int(5.5 * k), joint='curve')
        d.line(p, fill=c, width=int(1.7 * k), joint='curve')
    im = ImageChops.screen(im, gl.filter(ImageFilter.GaussianBlur(2.6 * k)))
    d = ImageDraw.Draw(im)

    def word(t, x, y, s, c='#f0e4b8', f=BEBAS, a='lm'):
        d.text((x * k, y * k), t, font=art2d.font(f, int(s * k)), fill=c, anchor=a)

    def strip(t, x, y, s, c, bg='#f0e8d0', rot=0):
        f = art2d.font(MARK, int(s * k))
        n = d.textlength(t, font=f)
        p = Image.new('RGBA', (int(n + 3 * k), int(s * 1.25 * k)), bg)
        ImageDraw.Draw(p).text((p.width / 2, p.height / 2), t, font=f, fill=c, anchor='mm')
        p = p.rotate(rot, expand=True, resample=Image.BICUBIC)
        im.paste(p, (int(x * k), int(y * k - p.height / 2)), p)
    word('SWITCH HOUSE 4 - YARD DIAGRAM', DW / 2, 10, 11.5, '#ffe6a0', SLAB, 'mm')
    strip('LINE 4', 6, L4 - .5, 7, '#1a2a5a', rot=2)
    if not live:
        strip('ASLEEP', 184, L4, 7, '#a82a20', rot=-2)
    word('SPUR', 84, SP - 5.4, 7)
    word('MAIN', 84, M2 - 5.0, 7)
    word('FOUNDRY', 322, S9 - .3, 7, '#ffb060')
    strip('SHED 3', 300, S7 + .5, 6.4, '#1a2a5a', rot=-2)
    for t, x, y in (('7', 60, S7), ('8', 60, S8), ('9', 108, S9)):
        d.ellipse(((x - 4) * k, (y - 4) * k, (x + 4) * k, (y + 4) * k), fill='#e8b428')
        word(t, x, y + .3, 7.5, '#1a1410', SLAB, 'mm')
    x, y = 206, S9                                                               # siding 9 ends in a bowl of soup
    d.pieslice(((x - 8) * k, (y - 8) * k, (x + 8) * k, (y + 7) * k), 0, 180, fill='#f0e4b8')
    for e in (-4, 0, 4):
        d.line([((x + e + math.sin(i * 1.3) * .8) * k, (y - 2.4 - i) * k) for i in range(6)], fill='#f0e4b8', width=int(.9 * k))
    word('CANTEEN', 217, S9, 7)
    for y in (SP, M2):                                                           # the tunnel swallows two lines
        d.rectangle((371 * k, (y - 4) * k, 380 * k, (y + 4) * k), fill='#0b1518')
    d.pieslice((362 * k, (SP - 8) * k, 400 * k, (M2 + 22) * k), 180, 360, fill='#c8b890')
    d.pieslice((367 * k, (SP - 3) * k, 400 * k, (M2 + 17) * k), 180, 360, fill='#05080a')
    d.rectangle((362 * k, (M2 + 6) * k, 388 * k, (M2 + 26) * k), fill='#0b1518')
    word('TUNNEL', 361, M2 + 11, 6.6)
    r = random.Random(seed)                                                       # one cracked pane
    a = [(286 * k, 0)]
    while a[-1][1] < h * .34:
        a.append((a[-1][0] + r.uniform(-14, 22), a[-1][1] + r.uniform(20, 40)))
    d.line(a, fill='#8ab0a8', width=2)
    d.line((a[3], (a[3][0] + 60, a[3][1] + 34)), fill='#6a908a', width=2)
    return im


@art2d.cached
def fish_png(w=300, h=230):
    """two days in strokes, and what somebody has added since"""
    im = Image.new('RGBA', (w, h))
    d = ImageDraw.Draw(im)
    c = (240, 240, 226, 235)
    d.line((70, 12, 64, 74), fill=c, width=9)
    d.line((98, 10, 95, 76), fill=c, width=9)
    d.ellipse((132, 20, 226, 70), outline=c, width=7)
    d.line((226, 45, 268, 20), fill=c, width=7)
    d.line((226, 45, 268, 72), fill=c, width=7)
    d.line((268, 20, 262, 72), fill=c, width=7)
    d.ellipse((150, 36, 160, 46), fill=c)
    d.text((150, 118), 'GONE', font=art2d.font(MARK, 68), fill=c, anchor='mm')
    d.text((150, 180), 'FISHING', font=art2d.fit(d, 'FISHING', MARK, 280, 68), fill=c, anchor='mm')
    return im


@art2d.cached
def tally_png(w=300, h=230):
    im = Image.new('RGBA', (w, h))
    d = ImageDraw.Draw(im)
    d.line((70, 12, 64, 74), fill=(240, 240, 226, 235), width=9)
    d.line((98, 10, 95, 76), fill=(240, 240, 226, 235), width=9)
    return im


# ================================================================================================= the shell
def shell(K):
    r = ins.Room(K, wall=paint('#66808a', .55, .30, .55, under='#4a4a50'), upper=paint('#3c4c5a', .55, .3, .6), dado='planks', dado_c='#2c4046', dado_y=166, trim='#33424a', rail='steel', rail_y=6, post='column')
    r.window(80, 20, 132, 88, 'airshaft', style='steel', cols=5, rows=3, sill=None, frame='#33424a', beam=0., power=1.6)
    r.done()
    ins._pane(below_png(), X(11), X(149), Z(109, .5), Z(15, .5), .5, (0., 1., 0., 1.), 1.45, name='yard below noink flat')
    o = geo.light('SPOT', (X(20), 5.0, 8.0), 1500, '#a4bcf4', .05)                # the last blue of the evening falls in
    o.data.spot_size, o.data.spot_blend = 1.0, .6
    geo.aim(o, (X(110), -4.4, 0))
    K.add_life('shaft', x=80, y=24, w=112, h=290, angle=-9, color='#a8c0f0', energy=.10)
    g = G('panel seams')                                                         # steel panels, riveted
    m, st = paint('#57707a', .5, .3, .6), steel()
    for u in (150, 180, 220, 260, 300, 340, 380, 420, 460, 620, 760, 800):
        a, b = Z(163), Z(110 if 172 < u < 570 else 9)
        g.box(X(u) - .045, X(u) + .045, -.016, 0, a, b, m)
        z = a + .12
        while z < b:
            for e in (-.028, .028):
                g.lathe([(0, -.030), (.010, -.026), (.012, -.016)], X(u) + e, 0, z, st, 6, 'y')
            z += .30
    g.build()
    ins.floor(K, concrete('#706c68', .7, 2.86, .25), border=None, path=((86, 372), (180, 300), (420, 262), (640, 262)), wear=.12, wear_c='#a8b4b8')
    ins.doormat(K, words='MIND THE LEVERS')
    g = G('floor irons flat')                                                    # grille before the frame, cover of the cable trench
    a, b = X(236), X(382)
    for k in range(30):
        x = a + (b - a) * k / 30
        g.quadz(x, x + (b - a) / 30 * .62, D(232), D(220), .006, flat('#3a4248', .5, .4))
    for k in range(9):
        x = X(456) + k * (X(672) - X(456)) / 9
        g.quadz(x + .02, x + (X(672) - X(456)) / 9 - .02, D(228.5), D(219.5), .006, flat(shade('#4c5258', .05 * (k % 3) - .04), .45, .4))
    g.build()


# ================================================================================================= the brain
def lamp_at(g, u, y, c, on, q=.040):
    g.lathe([(q * 1.45, -.082), (q * 1.45, -.098), (q * 1.05, -.098)], X(DX + u), 0, Z(DY + y, -.09), brass(), 12, 'y')
    if c:
        g.lathe([(0, -.112), (q * .72, -.106), (q, -.092)], X(DX + u), 0, Z(DY + y, -.09), on[c] if c in on else flat(c, .3, .6), 12, 'y')


def diagram(K):
    live = K.state == 'line4_live'
    on = {c: emit(c, 9, 3.0) for c in (GRN, RED, AMB)}
    x0, x1, z0, z1 = X(DX), X(DX + DW), Z(DY + DH), Z(DY)
    g = G('diagram frame')
    ir, br = paint('#2c363e', .4, .3, .6, metal=.4), brass()
    for a, b, c, e in ((x0 - .12, x0, z0 - .12, z1 + .12), (x1, x1 + .12, z0 - .12, z1 + .12), (x0, x1, z0 - .12, z0), (x0, x1, z1, z1 + .12)):
        g.box(a, b, -.13, 0, c, e, ir)
    g.box(x0 - .16, x1 + .16, -.17, 0, z0 - .20, z0 - .12, ir)
    for k in range(1, 5):                                                        # joints of the glass
        x = x0 + (x1 - x0) * k / 5
        g.box(x - .006, x + .006, -.085, -.080, z0, z1, flat('#1c3034', .3))
    k = 0
    while x0 + .1 + k * .42 < x1:
        for z in (z0 - .06, z1 + .06):
            g.lathe([(0, -.150), (.018, -.146), (.022, -.13)], x0 + .1 + k * .42, 0, z, br, 7, 'y')
        k += 1
    g.build()
    geo.card(diagram_png(int(DW * 6), int(DH * 6), live), (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0, y=-.080, rough=.22, glow=.75, name='card sharp')
    r = random.Random(12)
    g = G('lamps noink')
    runs = {'great': (SP, 236), 'main': (M2, 172), 'yard': (S8, 118)}               # where trains creep: eight lamps, 14 units apart
    busy = [(u0 + i * 14, y) for y, u0 in runs.values() for i in range(8)]
    for t in TRACKS:
        if t[0][1] == L4:
            continue
        gone = 7.
        for (ax, ay), (bx, by) in zip(t, t[1:]):
            n = math.hypot(bx - ax, by - ay)
            while gone <= n:
                u, y = ax + (bx - ax) * gone / n, ay + (by - ay) * gone / n
                gone += 14 if n > 20 else 9
                if u < 360 and all(math.hypot(u - a, y - b) > 8 for a, b in busy) and not (S9 - 3 < y and u > 190 and u < 240) and not (300 < u < 324 and y > S7 - 3) and not (abs(u - 60) < 7 and y > 60) and not (abs(u - 108) < 6 and y > 80):
                    lamp_at(g, u, y, r.choice((GRN, GRN, GRN, AMB, RED, '#1c4a30', '#5a4a1c')), on)
            gone -= n
    for i in range(23):                                                          # LINE 4: asleep, or every lamp awake
        u = 48 + i * 14.4
        if live or not 180 < u < 222:
            lamp_at(g, u, L4, (GRN if live else '#22302c'), on)
    g.build()

    for q, (name, (y, u0)) in enumerate(runs.items()):
        h = G('sockets noink')
        lit = []
        for i in range(8):
            lamp_at(h, u0 + i * 14, y, None, on)
            for c in (GRN, AMB, RED):
                with grab() as o:
                    b = G('track lamp noink')
                    b.lathe([(0, -.112), (.029, -.106), (.040, -.092)], X(DX + u0 + i * 14), 0, Z(DY + y, -.09), on[c], 12, 'y')
                    b.build()
                lit.append((i, c, o[0]))
        h.build()

        def pose(f, lit=lit, q=q):
            t = f - 1 if q != 1 else 8 - f                                        # one of them runs the other way
            for k, c, o in lit:
                want = RED if t <= k <= t + 1 else AMB if k == (t - 1 if q != 1 else t + 2) else GRN
                o.hide_render = c != want
        pose(3 + q)
        K.anim('train_' + name, (DX + u0 - 4, DX + u0 + 102, DY + y - 4, DY + y + 4), 10, (1.1, .8, .6)[q], pose, wait=[1 + q, 4 + q])
    for n, (u, y, c, p) in enumerate(((158, 47, AMB, 1.7), (269, 71.5, RED, 2.3), (127, 60, AMB, 2.9))):          # points that are being set
        with grab() as o:
            g = G('point lamp noink')
            lamp_at(g, u, y, c, on, .05)
            g.build()
        K.flicker(f'point{n}', (DX + u - 5, DX + u + 5, DY + y - 5, DY + y + 5), o, 'blink', period=p, duty=.55)
    # it lights the room
    for u in (DX + 60, DX + DW / 2, DX + DW - 60):
        geo.light('AREA', (X(u), -.8, Z(DY + DH) + .3), 34, '#7affb8', 3.4, (math.radians(-38), 0, 0), 1.2)
    geo.light('AREA', (X(DX + DW / 2), -1.2, Z(DY) + .5), 40, '#d8f4e0', 12., (math.radians(38), 0, 0), .2)
    for u in (DX + 90, DX + 290):
        K.glow(u, DY + 60, 80, '#8affb8', .11)


def nerves(K):
    """a wire for every lever, over little wheels, up into the glass"""
    g, br, cols = G('nerves noink'), brass(), (flat('#d8a850', .3, .6, .6), flat('#b8483a', .4), flat('#8a98a0', .3, .6, .5))
    z0, r = Z(DY + DH) - .16, random.Random(3)
    n = 18
    for k in range(n):
        u = 240 + 8 * k + 4
        v = u + (u - 312) * .30
        zb = Z(121 + 1.5 * (k if k < 9 else 17 - k))
        m = cols[(0, 0, 1, 0, 2, 0, 1, 0)[k % 8]]
        if True:
            g.tube([(X(u), -.05 - .004 * (k % 4), Z(174)), (X(u), -.05 - .004 * (k % 4), zb), (X(u) + (X(v) - X(u)) * .98, -.05 - .004 * (k % 4), zb), (X(v), -.05 - .004 * (k % 4), z0)], .011, m, 5)
        for x, z in ((X(u), zb), (X(v), zb)):
            g.lathe([(0, -.085), (.045, -.08), (.045, -.05), (0, -.045)], x, 0, z, br, 12, 'y')
    g.build()


# ================================================================================================= x 0..176: the window, the desk, the stove
def left(K):
    with grab() as o:
        geo.card(glow_png('#ff8a30'), X(103.5), Z(29, .44), 1.0, 1.0, y=.44, glow=1.6, name='card noink')
    K.flicker('furnace', (89, 118, 21, 43), o, 'slow', every=[3, 6])
    with grab() as o:
        geo.card(glow_png('#ff4030'), X(84.5), Z(64.5, .43), .42, .42, y=.43, glow=1.8, name='card noink')
    K.flicker('signal', (77, 92, 57, 72), o, 'blink', period=3.2, duty=.6)
    put(sign_png((('DANGER', SLAB, 90, 58, '#1c1418'), ('HIGH VOLTAGE', BEBAS, 72, 132, '#1c1418')), '#f0c430', 340, 180, '#1c1418', True), 34, 134, 1.25, .66, .04, glow=.15)
    with own(K, 41):
        sf.pigeon_holes(K, 62, 116, 122, 160, odd='GREYLINE', label='TRAINS, BILLS, OTHER')
    put(sign_png((('greyline', BEBAS, 60, 34, '#f0f2f4'),), '#7a848e', 200, 72), 87, 141, .62, .22, .30, rot=.10, glow=.2)      # it does not belong here
    put(sign_png((('greyline', BEBAS, 66, 44, '#3a4650'), ('THIS BUILDING', BEBAS, 40, 100, '#3a4650'), ('IS IN THE WAY.', BEBAS, 40, 142, '#3a4650')), '#f4f4f0', 230, 176), 133, 138, .78, .60, .03, rot=.03, glow=.2)
    if K.state != 'stripped':
        chairs(K)
    with own(K, 43):
        sf.stove(K, 162, y=216, pipe=-40, name='stove')


@art2d.cached
def glow_png(c, w=128):
    a = Image.new('L', (w, w))
    p = a.load()
    for y in range(w):
        for x in range(w):
            p[x, y] = int(230 * max(0., 1 - math.hypot(x - w / 2, y - w / 2) / (w / 2)) ** 2)
    im = Image.new('RGBA', (w, w), c)
    im.putalpha(a)
    return im


def chairs(K):
    """in ordinary times the men sit here and wait for the kettle: a bench, a chess board on a cable drum"""
    with own(K, 42):
        ins.bench(K, 46, y=212, w=1.7, style='gym', c='#7a5a3c', things=True)
        g, d, wd = G('drum'), D(216) + .34, wood('#8a6a44')
        x = X(98)
        g.lathe([(0, 0), (.36, 0), (.36, .06), (.17, .06), (.17, .50), (.36, .50), (.36, .56), (0, .56)], x, d, 0, wd, 26)
        for i in range(4):
            for j in range(4):
                g.box(x - .16 + i * .08, x - .08 + i * .08, d - .16 + j * .08, d - .08 + j * .08, .565, .575, flat('#e8dcc0' if (i + j) % 2 else '#3a2a24', .5))
        for a, b, c, h in ((-.12, -.12, '#f0e8d4', .12), (.04, -.04, '#2a2024', .14), (.12, .04, '#f0e8d4', .09), (-.04, .12, '#2a2024', .09)):
            g.lathe([(.028, 0), (.012, .04), (.014, h * .7), (.024, h * .8), (0, h)], x + a, d + b, .575, flat(c, .4), 9)
        g.build()


def copper_coils(K):
    """what the Yard Boys have stacked by the door"""
    g, cu, r = G('coils'), (flat('#e08c4c', .32, .7, .25), flat('#c06a34', .35, .6, .25)), random.Random(5)
    for u, y, n, q in ((36, 216, 6, .52), (70, 222, 4, .46), (100, 214, 5, .50)):
        d = D(y) + q
        for k in range(n):
            e, f = r.uniform(-.04, .04), r.uniform(-.03, .03)
            z = .07 + k * .125
            for i, (a, b) in enumerate(((0, -.042), (.012, -.014), (0, .014), (.012, .042), (.05, .050), (.09, .046), (.13, .050))):      # turn beside turn
                g.lathe([(q - a + .017 * math.cos(t), z + b + .017 * math.sin(t)) for t in (math.pi * 2 * j / 6 for j in range(7))], X(u) + e, d + f, 0, cu[(i + k) % 2], 30)
            for t in (3.7, 4.5, 5.6):                                             # tied with string
                g.box(X(u) + e + q * math.cos(t) - .02, X(u) + e + q * math.cos(t) + .02, d + f + q * math.sin(t) - .025, d + f + q * math.sin(t) + .02, z - .06, z + .062, flat('#e8dcc0', .9))
    d = D(226)                                                                    # one that rolled away and leans
    g.tube([(X(124) + .34 * math.cos(t), d + .30 + .10 * math.sin(t), .38 + .34 * math.sin(t)) for t in (math.pi * 2 * k / 26 for k in range(27))], .05, cu[0], 8)
    g.tube([(X(124) + .28 * math.cos(t), d + .28 + .10 * math.sin(t), .37 + .28 * math.sin(t)) for t in (math.pi * 2 * k / 26 for k in range(27))], .045, cu[1], 8)
    m = [flat(c, .6) for c in ('#2a2a32', '#a8302a', '#3a5a7a', '#c8a030')]          # the empty skins
    for k in range(16):
        x, y = X(r.uniform(22, 134)), D(r.uniform(218, 227))
        a, n = r.uniform(-.5, .5), r.uniform(.2, .5)
        g.tube([(x, y, .02), (x + n * .5, y + a * .2, .03 + .05 * r.random()), (x + n, y + a * .5, .02)], .018, m[k % 4], 5)
    for s in (-1, 1):                                                             # bolt cutters
        g.tube([(X(84), D(226), .03), (X(84) + .30, D(226) + s * .06, .03), (X(84) + .75, D(226) + s * .20, .03)], .022, m[1], 6)
    g.build()
    put(sign_png((('3 COILS = 1 CRATE', MARK, 60, 34, '#2a2440'), ('(NO CRYING, LOU)', MARK, 50, 84, '#a8302a')), '#e8dcb8', 330, 118), 90, 173, 1.45, .52, .06, rot=-.03, glow=.2)


# ================================================================================================= x 176..390: Gus's hook, the levers
def levers(K):
    with own(K, 44):
        ins.coats(K, 207, y=132, w=1.1, things=('jacket', 'hat'), n=2, label=None, free=0)
    put(sign_png((('G. PEREIRA', BEBAS, 60, 32, '#f0d890'),), '#28404a', 230, 62), 207, 122.5, .92, .25, .04, glow=.25)
    with own(K, 45):
        ins.chair(K, 212, y=212, style='bentwood', c='#7a4c2c')
        sf.lever_frame(K, 240, 384, y=215, n=18, pulled=(2, 5, 12), cloth_=14, first=1)
        sf.block_bells(K, 250, 304, 164)
    # lever 9 is tied down
    x, d = X(240) + (X(384) - X(240)) / 18 * 8.5, D(215)
    g = G('lever nine')
    pink = cloth('#e85a7a')
    g.box(x - .07, x + .07, d + .10, d + .14, .92, 1.06, brass())
    g.tube([(x - .045, d + .12, 1.06), (x - .045, d + .12, 1.14), (x + .045, d + .12, 1.14), (x + .045, d + .12, 1.06)], .014, steel(), 6)
    for s in (-1, 1):
        g.poly([(x, d + .08, 1.27), (x + s * .13, d + .07, 1.36), (x + s * .14, d + .07, 1.20)][::s], pink)
        g.poly([(x, d + .085, 1.27), (x + s * .03, d + .08, 1.25), (x + s * .10, d + .08, 1.06), (x + s * .05, d + .08, 1.06)][::s], pink)
    g.ball(x, d + .07, 1.27, .032, pink, 8)
    g.build()
    sf.chart(K, 350, 145, rows=('LEVERS', '4 = SHED 3', '7 = TUNNEL', '9 = DO NOT'), w=1.75, h=1.30, accent='DO NOT', d=-.13)


# ================================================================================================= x 390..565: the case, the register
def thinker(K):
    """the interlocking: a glass case full of wheels that knows which lever may move"""
    x0, x1, z0, z1 = X(396), X(446), Z(161), Z(121)
    g, wd, br, st = G('case'), wood('#5a3424', rough=.3), brass(), sf.ss('#b0b8bc', .3)
    g.box(x0, x1, -.05, 0, z0, z1, flat('#101a20', .6))
    for a, b, c, e in ((x0 - .08, x0, z0 - .08, z1 + .08), (x1, x1 + .08, z0 - .08, z1 + .08), (x0, x1, z0 - .08, z0), (x0, x1, z1, z1 + .08)):
        g.box(a, b, -.24, 0, c, e, wd)
    for k in range(5):                                                            # locking bars with notches
        z = z0 + .16 + k * .11
        g.box(x0 + .04, x1 - .04, -.09, -.06, z, z + .05, st)
        for i in range(7):
            g.box(x0 + .14 + i * .24 + .05 * (k % 2), x0 + .20 + i * .24 + .05 * (k % 2), -.10, -.055, z + .01, z + .05, flat('#22282e', .5))
    g.build()
    gears = ((408, 134.0, .235, 14, 26, br), (421.5, 131.0, .16, 10, -39, st), (433.5, 135.0, .25, 15, 24, paint('#a8382c', .3, .2, .3)))
    for i, (u, y, q, n, v, m) in enumerate(gears):
        with grab() as o:
            g = G('gear')
            x, z, d = X(u), Z(y), -.14 - .025 * i
            pts = []
            for k in range(n):
                t = 2 * math.pi * k / n
                for e, f in ((-.30, .86), (-.18, 1.), (.18, 1.), (.30, .86)):
                    a = t + e * 2 * math.pi / n
                    pts.append((x + q * f * math.sin(a), z + q * f * math.cos(a)))
            g.ring(x, 0, z, q * .60, q * .87, d - .015, d + .015, m, 30)
            for k in range(n):
                p = pts[k * 4:k * 4 + 4]
                g.slab([p[0], p[1], p[2], p[3]][::-1], d - .015, d + .015, m)
            for k in range(4):
                a = k * math.pi / 2 + .3
                g.rod((x, d, z), (x + q * .66 * math.cos(a), d, z + q * .66 * math.sin(a)), .018, m, 5)
            g.lathe([(0, -.03), (.04, -.026), (.045, .0)], x, d, z, br, 12, 'y')
            g.build()
        K.sprite('gear%d' % i, 'spin', U(x), SY(z, d), o, speed=v)
    geo.light('AREA', ((x0 + x1) / 2, -.7, z1 + .1), 9, '#ffe0a8', 1.4, (math.radians(35), 0, 0), .1)
    put(sign_png((('SHE THINKS.', SLAB, 60, 40, '#f4d890'), ('PLEASE WAIT.', SLAB, 60, 100, '#f4d890')), '#28404a', 400, 140, '#d8a850'), 421, 172.5, 1.36, .44, .10, glow=.25)


def register(K):
    """the signalman's desk: every train that ever passed is in that book"""
    a, b, d = X(466), X(552), D(214)
    g, wd, wd2 = G('desk'), wood('#7a4a2c', rough=.4), wood('#5a3420', rough=.4)
    g.box(a, b, d, d + .72, .74, .79, wd)
    for x0, x1 in ((a + .04, a + .80), (b - .80, b - .04)):
        g.box(x0, x1, d + .04, d + .70, .06, .74, wd2)
        for k in range(3):
            g.box(x0 + .04, x1 - .04, d + .02, d + .04, .11 + k * .21, .29 + k * .21, wd)
            g.ball((x0 + x1) / 2, d + .005, .20 + k * .21, .022, brass(), 7)
    x = X(505)                                                                    # the ledger on its slope
    g.prism([(d + .12, .79), (d + .62, .79), (d + .62, 1.00)], x - .50, x + .50, wd2)
    paper = flat('#f4ecd4', .8)
    for s in (-1, 1):
        g.poly([(x, d + .15, .835), (x + s * .43, d + .15, .845), (x + s * .43, d + .58, 1.025), (x, d + .58, 1.015)][::s], paper)
        for k in range(6):
            t = .12 + k * .14
            g.poly([(x + s * .05, d + .15 + .43 * t, .852 + .18 * t), (x + s * .37, d + .15 + .43 * t, .858 + .18 * t), (x + s * .37, d + .165 + .43 * t, .866 + .18 * t), (x + s * .05, d + .165 + .43 * t, .860 + .18 * t)][::s], flat('#6a6a80', .8))
    g.lathe([(.05, 0), (.055, .06), (.03, .08), (0, .08)], X(526), d + .35, .79, flat('#1c2a4a', .2), 12)
    g.tube([(X(526), d + .35, .86), (X(526) + .12, d + .34, 1.14)], .008, flat('#e8dcc0'), 4)
    for k in range(5):                                                            # envelopes, one every Friday
        g.box(X(536) + .02 * (k % 2), X(536) + .30 + .02 * (k % 2), d + .16, d + .38, .79 + k * .016, .80 + k * .016, flat('#a8aeb4' if k % 2 else '#9aa0a8', .8))
    g.build()
    ins.desk_lamp(K, 477, style='banker', c='#2f8a5a', power=30, at=(X(477), d + .34, .79))
    K.glow(477, 178, 24, '#ffe0a0', .16)
    ins.chair(K, 508, y=222, style='stool')
    sf.wall_phone(K, 470, 141, name='phone')
    sf.wall_clock(K, 521, 136, r=.36, words='RAILWAY TIME', name='railtime')
    with own(K, 46):
        sf.note(K, 549, 133, 'EVERY FRIDAY:|KID, SATCHEL,|ASK NOTHING', w=.95, rot=-.04, tape=True)
        sf.note(K, 547, 156, 'WHO IS V.R.?', w=.80, bg='#f2e08a', rot=.05)


# ================================================================================================= x 565..800: Gus's corner, the breakers
def corner(K):
    held = K.state == 'gus_held'
    ins.radiator(K, 602, w=1.35, top=.84, c='#9aa4a4')
    put(tally_png() if held else fish_png(), 602, 151, 1.15, .88, .026, glow=.35, name='card noink sharp')
    d = D(214)
    g, wd, rope = G('gus corner'), wood('#8a6a44'), flat('#d8c090', .9)
    if held:
        x = X(580)
        g.box(x - .30, x + .30, d + .20, d + .62, .0, .40, wd)                     # the upturned crate he sits on
        for z in (.12, .26):
            g.box(x - .305, x + .305, d + .19, d + .20, z, z + .02, flat('#3a2a20'))
        for k, z in enumerate((.30, .36, .43)):                                   # three turns of rope, one long end, cut
            g.tube([(X(603) - .12, -.33, z), (X(603), -.38, z + .02), (X(603) + .14, -.33, z), (X(603) + .14, -.05, z)], .024, rope, 6)
        g.tube([(X(603) + .05, -.38, .40), (X(608), -.62, .22), (X(611), -1.0, .03), (X(616), -1.4, .03), (X(612), -1.9, .03), (X(604), -2.1, .03), (X(598), -1.8, .03)], .024, rope, 6)
        for k in range(4):
            g.tube([(X(598), -1.8, .03), (X(598) - .10, -1.86 + .05 * k, .03 + .02 * (k % 2))], .007, rope, 3)
        x, y = X(624), d - .1                                                     # tin plate, crust, cup
        g.lathe([(0, .012), (.15, .012), (.21, .045), (.22, .045), (.15, .0)], x, y, 0, sf.ss('#c8ccd0'), 24)
        g.box(x - .07, x + .03, y - .04, y + .05, .015, .07, flat('#a87038'))
        g.lathe([(.055, 0), (.06, .12), (.05, .12), (0, .02)], x + .0, y + .42, 0, sf.ss('#b8c0c8'), 14)
    else:
        x = X(582)
        g.box(x - .28, x + .28, d + .20, d + .60, .0, .36, wd)                     # the crate, the right way up, a geranium on it
        g.lathe([(.09, 0), (.13, .17), (.14, .20), (.11, .20), (0, .17)], x, d + .38, .36, flat('#b8603a', .7), 16)
        for k in range(12):
            t = k * 2.4
            q = .05 + .012 * k
            g.ball(x + q * math.cos(t), d + .38 + q * math.sin(t) * .6, .62 + .05 * math.sin(k * 1.7), .055, leaf() if k % 3 else flat('#e0402c', .6), 7)
        x = X(626)                                                                # the rope hangs coiled where it can be looked at
        for k in range(4):
            g.ring(x, 0, 1.02 - .02 * k, .15 + .01 * k, .185 + .01 * k, -.10 - .03 * k, -.07 - .03 * k, rope, 24)
        g.lathe([(0, -.16), (.03, -.15), (.03, 0)], x, 0, 1.19, iron(), 8, 'y')
    g.build()
    put(art2d.stain(2, 'rust'), 596, 130, .5, 1.0, .018, glow=0., name='stain noink')
    ins.lightbox(K, 599, 122, 'LIVE RAIL', c='#c8402c', w=1.4, h=.32, name='liverail', power=4)


def breakers(K):
    with own(K, 47):
        sf.breaker_panel(K, 638, 746, 98, 190, at=657, thrown=K.state == 'breaker_on', warn='', name='breaker')
    g = G('hazard')                                                               # yellow and black around the one that bites
    for u in (642.5, 671.5):
        for k in range(24):
            z = Z(188) + (Z(100) - Z(188)) * k / 24
            g.box(X(u) - .035, X(u) + .035, -.122, -.112, z, z + (Z(100) - Z(188)) / 24, flat('#e8b428' if k % 2 else '#1c1c22', .5))
    g.build()
    if K.state == 'stripped_panel':
        r = random.Random(8)
        g = G('ripped')
        x0, x1, z0, z1 = X(702), X(744), Z(186), Z(104)
        g.box(x0, x1, -.20, -.17, z0, z1, flat('#0e1014', .9))
        for k in range(5):
            g.box(x0 + .1 + k * .29, x0 + .15 + k * .29, -.22, -.20, z0 + .05, z1 - .05, steel())
        cols = ['#c0764a', '#c0764a', '#a8302a', '#2a2a32', '#c8a030', '#3a5a7a']
        for k in range(26):                                                       # wires pulled out by the handful
            x, z = r.uniform(x0 + .08, x1 - .08), r.uniform(z0 + .9, z1 - .05)
            a, n, o = r.uniform(-.25, .25), r.uniform(.3, 1.1), r.uniform(.05, .22)
            c = cols[k % 6]
            g.tube([(x, -.20, z), (x + a * .3, -.24 - o, z - n * .25), (x + a * .8, -.24 - o * .8, z - n * .7), (x + a, -.24 - o * .5, z - n)], .016, copper() if c == '#c0764a' else flat(c, .5), 5)
        g.slab([(x0 + .02, z0 - .35), (x0 + .70, z0 - .20), (x0 + .55, z0 + .62), (x0 - .10, z0 + .46)], -.42, -.39, paint('#3a4650', .45, .4, .5))    # a cover hangs by one screw
        g.build()
    pic = ins.calendar(K, 771, 128, w=.92, pic='boat', month='OCTOBER', ring=17, word='FISH!')
    put(sign_png((('GONE FISHING', SLAB, 60, 38, '#28508a'), ('- R. PEREIRA', MARK, 52, 92, '#a8302a')), '#fff4d8', 340, 124), 773, 154, 1.25, .43, .04, rot=-.03, glow=.2)
    with own(K, 48):
        ins.lockers(K, 772, n=2, h=.78, open_=9, c='#4a5e66', names=('PEREIRA', 'NIGHT'), top=False)
    g = G('signal lamps')                                                         # two hand lamps on the lockers
    for u, c in ((765, '#ff4a34'), (779, '#50f090')):
        x, d = X(u), -.30
        g.lathe([(.11, 0), (.12, .02), (.12, .24), (.07, .32), (.07, .36), (0, .37)], x, d, .80, paint('#2a2c34', .4, .4, .5), 18)
        g.lathe([(0, -.155), (.055, -.145), (.075, -.11)], x, d, 0.80 + .13, emit(c, 4, 2.0), 16, 'y')
        g.tube([(x - .09, d, 1.10), (x - .08, d, 1.22), (x + .08, d, 1.22), (x + .09, d, 1.10)], .010, iron(), 5)
    g.build()


def above(K):
    for u, y, d, n in ((598, 66, -2.2, 'lamp_b'),):
        if n:
            ins.pendant(K, u, y, d=d, style='enamel', c='#33584e', r=.36, power=70, glow='#ffe6b8', name=n)
    ins.tubelight(K, 772, 44, w=1.5, d=-1.2, n=1, power=60, c='#e8fff4', drop=2.4, name='tired')


def front(K):
    d = D(392)
    with grab() as o:                                                             # a railway lantern somebody has put down
        g = G('fg lantern')
        x, m = X(520), flat('#2a3038', .4, .5)
        g.lathe([(.26, 0), (.28, .04), (.24, .10), (.24, .50), (.26, .54), (.16, .72), (.10, .74), (.10, .84), (0, .86)], x, d, 0, m, 26)
        g.lathe([(0, -.30), (.12, -.28), (.16, -.22)], x, d, .30, emit('#ff5a3a', 3, 1.5), 20, 'y')
        g.tube([(x - .24, d, .54), (x - .26, d, .95), (x - .14, d, 1.12), (x + .14, d, 1.12), (x + .26, d, .95), (x + .24, d, .54)], .022, m, 7)
        g.build()
    K.front('lantern', [(520, 396)], o, parallax=1.2, soft=.35)
    with grab() as o:                                                             # loops of cable from the ceiling
        g = G('fg cable')
        x, z = X(170), Z(-8, d)
        for k in range(5):
            w, h = .75 - .10 * k, 1.25 - .17 * k
            g.tube([(x - w + 2 * w * i / 18, d + .04 * k, z + 1.4 - (1.4 + h) * (1 - (2 * i / 18 - 1) ** 2)) for i in range(19)], .05, flat(('#20262e', '#3a2224', '#20262e', '#2a3a40', '#3a3424')[k], .5), 7)
        g.build()
    K.front('cable', [(170, -8)], o, parallax=1.2, soft=.45)


def build(K):
    shell(K)
    with own(K, 5):
        diagram(K)
        nerves(K)
    with own(K, 6):
        left(K)
        if K.state == 'stripped':
            copper_coils(K)
    with own(K, 7):
        levers(K)
        thinker(K)
        register(K)
    with own(K, 8):
        corner(K)
        breakers(K)
    with own(K, 9):
        above(K)
        front(K)
    K.glow(80, 62, 56, '#8aa8e0', .12)
    K.add_ambient('smoke', 36, 42, rate=.3)
    K.add_ambient('dust_motes', 380, 190, w=420, h=90, rate=.8)
