"""Yard Canteen: the locomotive that became a kitchen.

The picture: GERTIE, a saddle-tank engine, stands along the back wall under the menu board, green and brass, as long as four men. She was too heavy to
move, so they built a canteen around her. Her fire cooks the stew, her chimney goes through the roof, dough rises on her warm back and gloves dry
over her. Hank works in front of her as in front of an altar.
The light: ember and lamp light from the right and from her fire; on the left the cold blue dusk of the yard stands in a tall steamed window.

Small stories
* The window: the yard, two furnaces, Switch House 4 with its green light; in the steam somebody's finger has drawn a face, and lost at noughts and crosses.
* The helmets with names on tape: PEREIRA's (Gus) has waited longest. DOT has a daisy.
* The crew photograph with Ray Dukes ringed in red, and Hank, who once had hair.
* The brass plate TOO HEAVY TO MOVE, SO WE BUILT A KITCHEN; the tea urn as tall as a child, HANDS OFF - H.
* Signature: NO CREDIT (OTTO). FIGHTS: OUTSIDE. LIKE GENTLEMEN. jobs_on: the paper under it says JOBS: INSIDE. ASK HANK.
* The MISSING poster of Eli. eli_gone_a: FOUND. FED. - H.
The number on her tank is 9: see the lever chart in Switch House 4."""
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
PREVIEW = ['nico', 'hank', 'dogs_brawler', 'townb', 'tess']
LOOK = dict(ins.LOOKS['warm'], exposure=1.22, shadow_tint='#2a3558', light_tint='#ffc27c', tint=.12, bloom=.55)
META = dict(rim=dict(color='#ffc890', dir=[.35, .9], strength=.42), cast_shadow=dict(dir=[-.22, .30], alpha=.16),
            grade=dict(lift='#0a0c14', gain='#fff8ec', saturation=1.0, contrast=1.02, vignette=.22))
LIGHTMAP = dict(level=.90, floor=.64, tint=(1.02, 1., .96))
STATES = dict(
    eli_gone_a=dict(region=(158, 186, 118, 154), requires='boss_rook'),
    jobs_on=dict(region=(546, 600, 136, 162), requires='boss_otto'),
    first=dict(region=(56, 100, 122, 141), requires='act4_done & ah_letter_7'),            # six old men have their plates before anybody else is served
)

MARK, BEBAS, SLAB, SHRIK, STEN = 'PermanentMarker-Regular.ttf', 'BebasNeue-Regular.ttf', 'AlfaSlabOne-Regular.ttf', 'Shrikhand-Regular.ttf', sf.STENCIL
ORANGE, GREEN, INK, CREAM = '#e8702a', '#2c5a46', '#241a1c', '#f4e8cc'


def light(K):
    ins.light(K, 'warm', floor=1.12, wall=.85, high=1.9, pools=[(180, .55), (255, .8), (400, 1.0), (500, .7), (580, 1.05)])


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
def yard_png(w=1200, h=860):
    """the yard at the last of the dusk: furnaces, sawtooth sheds, Switch House 4 on its brick legs, wagons, a signal"""
    r = random.Random(4)
    im = Image.new('RGB', (w, h))
    d = ImageDraw.Draw(im)
    stops = ((0, (34, 52, 92)), (.34, (66, 88, 134)), (.56, (128, 110, 140)), (.70, (226, 134, 92)), (.76, (246, 170, 104)), (1, (90, 80, 104)))
    for y in range(h):
        t = y / h
        for (a, ca), (b, cb) in zip(stops, stops[1:]):
            if a <= t <= b:
                q = (t - a) / (b - a)
                d.line((0, y, w, y), fill=tuple(int(i + (j - i) * q) for i, j in zip(ca, cb)))
                break
    sm = Image.new('RGBA', (w, h))
    s = ImageDraw.Draw(sm)
    for x0, y0, k in ((330, 200, 1.), (520, 260, .8), (1010, 300, .7)):          # smoke, lit from below
        for i in range(26):
            q = i / 26
            x, y, a = x0 + q * 330 * k + r.uniform(-14, 14), y0 - q * 170 * k + r.uniform(-12, 12), (22 + 62 * q) * k
            s.ellipse((x - a, y - a * .7, x + a, y + a * .7), fill=(58, 62, 96, 90))
            s.ellipse((x - a * .7, y - a * .1, x + a * .6, y + a * .68), fill=(196, 116, 96, 50))
    sm = sm.filter(ImageFilter.GaussianBlur(9))
    im.paste(sm, (0, 0), sm)
    far, mid, near = '#4a5078', '#2f3658', '#1e2440'
    for x in range(0, w, 60):                                                    # far roofs
        a = 540 + r.randrange(40)
        d.rectangle((x, a, x + 62, h), fill=far)
        for k in range(3):
            if r.random() < .5:
                d.rectangle((x + 8 + k * 17, a + 16, x + 14 + k * 17, a + 24), fill='#f0b070')
    for x, y, k in ((330, 200, 1.), (520, 262, .82)):                            # two furnaces
        d.polygon([(x - 34 * k, y), (x + 34 * k, y), (x + 44 * k, y + 140 * k), (x + 80 * k, y + 300 * k), (x + 70 * k, h), (x - 70 * k, h), (x - 80 * k, y + 300 * k), (x - 44 * k, y + 140 * k)], fill=mid)
        d.rectangle((x - 50 * k, y - 8, x + 50 * k, y + 8), fill=near)
        for q in range(4):
            yy = y + (70 + q * 66) * k
            d.rectangle((x - (56 + 10 * q) * k, yy, x + (56 + 10 * q) * k, yy + 7), fill=near)
        d.line((x + 40 * k, y - 30, x + 190 * k, y + 330 * k), fill=near, width=int(20 * k))
        d.ellipse((x - 28 * k, y - 18, x + 28 * k, y - 2), fill='#ffb050')
        d.rectangle((x - 20 * k, y + 306 * k, x + 20 * k, y + 344 * k), fill='#ff9a3c')
    for i in range(5):                                                           # sawtooth shed with a row of light
        x = 640 + i * 78
        d.polygon([(x, 560), (x, 490), (x + 78, 560)], fill=mid)
        d.polygon([(x + 5, 552), (x + 5, 510), (x + 20, 524), (x + 20, 552)], fill='#f0b468')
    d.rectangle((640, 556, 1030, h), fill=mid)
    for i in range(9):
        d.rectangle((660 + i * 40, 590, 684 + i * 40, 620), fill='#ffc878' if i not in (2, 6, 7) else '#3c4468')
    # Switch House 4
    d.rectangle((1052, 470, 1190, 600), fill=near)
    d.polygon([(1036, 472), (1121, 424), (1206, 472)], fill='#161a30')
    for i in range(4):
        d.rectangle((1062 + i * 32, 496, 1086 + i * 32, 540), fill=('#9af0b0', '#ffd890', '#9af0b0', '#9af0b0')[i])
    for x in (1066, 1162):
        d.rectangle((x, 600, x + 20, h), fill='#4a3038')
    d.text((1121, 570), 'SWITCH HOUSE 4', font=art2d.fit(d, 'SWITCH HOUSE 4', BEBAS, 126, 30), fill='#e8d8b0', anchor='mm')
    for x, y, a, c in ((930, 430, '#ff4a34', '#3a4a40'), (586, 500, '#3a2a30', '#50f090')):     # signals: red over green
        d.rectangle((x - 5, y, x + 5, h), fill='#14182a')
        d.rectangle((x - 17, y - 6, x + 17, y + 62), fill='#14182a')
        d.ellipse((x - 11, y + 2, x + 11, y + 24), fill=a)
        d.ellipse((x - 11, y + 32, x + 11, y + 54), fill=c)
    for i, c in enumerate(('#7a4038', '#3f5a68', '#8a6a3c', '#54405a', '#7a4038')):             # a train of hoppers
        x = 60 + i * 188
        d.polygon([(x, 664), (x + 172, 664), (x + 158, 752), (x + 14, 752)], fill=c)
        for k in range(1, 6):
            d.line((x + k * 29, 666, x + k * 29, 750), fill=near, width=4)
        d.rectangle((x - 10, 752, x + 184, 764), fill=near)
        for k in (34, 138):
            d.ellipse((x + k - 19, 756, x + k + 19, 794), fill='#14182a')
        d.polygon([(x + 10, 664), (x + 60, 634), (x + 110, 642), (x + 162, 664)], fill='#262a3e')
    d.rectangle((0, 792, w, h), fill='#2a2c44')
    d.rectangle((0, 796, w, 803), fill='#a08088')
    gl = Image.new('RGB', (w, h))
    q = ImageDraw.Draw(gl)
    for x, y, a, c in ((330, 190, 120, '#a04a18'), (520, 250, 90, '#8a3c14'), (330, 530, 90, '#8a3c10'), (520, 530, 70, '#7a340e'), (1121, 520, 90, '#1e5030'), (930, 443, 40, '#a01c10'), (586, 543, 40, '#0e6030')):
        q.ellipse((x - a, y - a, x + a, y + a), fill=c)
    gl = gl.filter(ImageFilter.GaussianBlur(34))
    from PIL import ImageChops
    return ImageChops.screen(im, gl)


@art2d.cached
def fog_png(w=1100, h=420):
    """steam on the lower panes: a face, noughts and crosses (crosses let him win), drips"""
    r = random.Random(9)
    a = Image.new('L', (w, h))
    p = a.load()
    for y in range(h):
        for x in range(w):
            p[x, y] = int(min(1., (y / h) * 1.7) * (150 + 14 * math.sin(x * .013) + 10 * math.sin(x * .041 + y * .02)))
    d = ImageDraw.Draw(a)
    for q in range(26):                                                          # drips
        x, y = r.randrange(w), r.randrange(40, h - 90)
        d.line((x, y, x + r.randrange(-3, 4), y + r.randrange(60, 170)), fill=36, width=6)
    x, y = 148, 236                                                               # the face
    d.ellipse((x - 92, y - 92, x + 92, y + 92), outline=6, width=17)
    d.ellipse((x - 46, y - 42, x - 22, y - 8), fill=6)
    d.ellipse((x + 22, y - 42, x + 46, y - 8), fill=6)
    d.arc((x - 54, y - 48, x + 54, y + 52), 20, 160, fill=6, width=16)
    x, y = 818, 150                                                               # noughts and crosses
    for k in (1, 2):
        d.line((x + k * 62, y, x + k * 62 + 5, y + 190), fill=10, width=11)
        d.line((x, y + k * 62, x + 190, y + k * 62 - 4), fill=10, width=11)
    for i, j, t in ((0, 0, 1), (1, 0, 0), (1, 1, 1), (2, 1, 0), (2, 2, 1), (0, 2, 0)):
        cx, cy = x + 31 + i * 62, y + 31 + j * 62
        if t:
            d.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), outline=10, width=9)
        else:
            d.line((cx - 17, cy - 17, cx + 17, cy + 17), fill=10, width=9)
            d.line((cx + 17, cy - 17, cx - 17, cy + 17), fill=10, width=9)
    a = a.filter(ImageFilter.GaussianBlur(2.4))
    im = Image.new('RGBA', (w, h), '#d8dce4')
    im.putalpha(a)
    return im


@art2d.cached
def crew_png(w=460, h=300):
    """the old crew in front of Gertie. Ray Dukes is ringed; Hank has hair"""
    im = Image.new('RGBA', (w, h), '#cbb48c')
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 70), fill='#dccaa4')
    d.rounded_rectangle((60, 34, 400, 150), 40, fill='#6a543c')
    d.rectangle((90, 6, 118, 50), fill='#5a4632')
    d.rectangle((330, 14, 420, 160), fill='#5a4632')
    d.rectangle((346, 34, 402, 76), fill='#cbb48c')
    d.ellipse((190, 54, 238, 102), fill='#e8d8b0')
    d.text((214, 78), '9', font=art2d.font(SLAB, 34), fill='#4a3826', anchor='mm')
    d.rectangle((0, 226, w, h), fill='#a48a64')
    for i, (x, top, coat, hat) in enumerate(((52, 118, '#4a3a2a', 1), (124, 104, '#7a6448', 1), (200, 96, '#3e3024', 0), (276, 106, '#6a5238', 2), (344, 116, '#4a3a2a', 1), (412, 112, '#84704e', 1))):
        d.rounded_rectangle((x - 32, top + 52, x + 32, 300), 16, fill=coat)
        d.ellipse((x - 21, top, x + 21, top + 48), fill='#ecd8b0')
        d.ellipse((x - 11, top + 17, x - 6, top + 23), fill='#3a2a1c')
        d.ellipse((x + 6, top + 17, x + 11, top + 23), fill='#3a2a1c')
        if hat == 1:
            d.pieslice((x - 25, top - 14, x + 25, top + 28), 180, 360, fill='#f0e2be')
            d.rectangle((x - 29, top + 5, x + 29, top + 10), fill='#f0e2be')
        elif hat == 2:                                                            # Hank: hair, a great deal of it, and the moustache
            for k in range(9):
                d.ellipse((x - 36 + k * 7, top - 20 + abs(k - 4) * 4, x - 12 + k * 7, top + 8 + abs(k - 4) * 4), fill='#2e2218')
            d.chord((x - 16, top + 22, x + 16, top + 44), 180, 360, fill='#2e2218')
        else:
            d.pieslice((x - 24, top - 7, x + 24, top + 26), 180, 360, fill='#3a2a1c')
            d.arc((x - 11, top + 16, x + 11, top + 38), 20, 160, fill='#3a2a1c', width=4)
    d.ellipse((160, 78, 242, 166), outline='#d8302a', width=8)
    d.text((201, 196), 'RAY', font=art2d.font(MARK, 48), fill='#fff4dc', anchor='mm', stroke_width=3, stroke_fill='#3a2a1c')
    d.text((292, 258), 'ME, WITH HAIR', font=art2d.fit(d, 'ME, WITH HAIR', MARK, 210, 48), fill='#fff4dc', anchor='mm', stroke_width=3, stroke_fill='#3a2a1c')
    return im


# ================================================================================================= the shell
def shell(K):
    r = ins.Room(K, wall=brick('#d2bd96', '#c6ae86', '#b09a78', grime=.55, bump=.4), upper=brick('#6a4a40', '#5a3e38', '#4a3834', soot=.5), dado='tile', dado_c='#74382c', dado_y=160,
                 trim='#4a3a34', rail='steel', rail_y=50, post='pipes')
    r.window(85, 22, 140, 98, 'airshaft', style='steel', cols=5, rows=4, sill=None, frame='#3a4a50', beam=0., power=1.6)
    r.done()
    ins._pane(yard_png(), X(12), X(158), Z(121, .5), Z(17, .5), .5, (0., 1., 0., 1.), 1.35, name='yard view noink flat')
    geo.card(fog_png(), X(85), Z(98.5, .10), 138 / 28, 1.52, y=.10, glow=.30, name='card noink')
    o = geo.light('SPOT', (X(30), 5.0, 8.2), 1500, '#a4bcf4', .05)               # the last blue of the evening falls in
    o.data.spot_size, o.data.spot_blend = 1.0, .6
    geo.aim(o, (X(110), -4.4, 0))
    K.add_life('shaft', x=85, y=26, w=120, h=290, angle=-9, color='#a8c0f0', energy=.10)
    g = G('stripe')                                                              # Hank's furnace orange, the same as on the crane hooks
    for a, b in ((-30, 670),):
        g.box(X(a), X(b), -.036, 0, Z(160) + .02, Z(160) + .15, paint(ORANGE, .45, .3, .4))
    g.build()
    ins.floor(K, ins.lino('#7e7064', '#72655b', w=.62, d=1.5, gloss=.22, grime=.5), border=None, path=((86, 372), (150, 312), (260, 262), (400, 286), (560, 262)), wear=.14, wear_c='#e0b890')
    ins.doormat(K, words='WIPE. THEN EAT.')
    r.ducts(24, d=-.5, r=.26, c='#7a6a60', u0=346, u1=676, stars=False, lagged=False, drops=(478, 622))


# ================================================================================================= x 0..200: the cold window
def left(K):
    with grab() as o:                                                            # the furnace breathes
        geo.card(sf_glow_png('#ff8a30'), X(52), Z(38, .44), .95, .95, y=.44, glow=1.6, name='card noink')
    K.flicker('furnace', (38, 66, 24, 52), o, 'slow', every=[3, 6])
    # sill: what people forgot
    g = G('sill things')
    z = Z(121)
    for u, c, h in ((36, '#c8402c', .16), (43, '#e8dcc0', .13), (117, '#4a7a9a', .15), (143, '#d8a03a', .14)):
        g.lathe([(.055, 0), (.065, h), (.055, h), (0, .03)], X(u), -.05, z, flat(c, .3), 14)
    g.build()
    with own(K, 35):
        sf.thermos_shelf(K, 28, 92, 146, words='NOT YOURS')
    ins.radiator(K, 62, w=1.9, top=.82, c='#a89a84')
    g = G('gloves on the radiator')                                              # gloves and socks, more or less in pairs
    for k, (u, c) in enumerate(((42, '#d8a868'), (50, '#d8a868'), (60, '#a8382c'), (71, '#6a7a88'), (79, '#d8c8a0'))):
        x = X(u)
        g.sheet(lambda a, v, x=x, k=k: (x + (a - .5) * .20, -.33 - .02 * math.sin(a * 6), .86 - (.30 + .04 * (k % 2)) * v), 5, 4, cloth(c))
        if k in (0, 1):
            for q in range(4):
                g.box(x - .10 + q * .052, x - .062 + q * .052, -.345, -.325, .44, .58, cloth(c))
    g.build()
    with own(K, 31):
        ins.sink(K, 126, style='trough')
    put(sign_png((('WASH YOUR HANDS.', SLAB, 60, 44, '#f8f0dc'), ("THEY'VE BEEN IN A FOUNDRY.", BEBAS, 50, 108, '#ffd88a')), '#24506a', 520, 148, '#f0e4c4', True), 126, 141, 1.62, .46, .04, glow=.25)
    # Ray Dukes and the crew
    g = G('frame')
    g.box(X(182) - .77, X(182) + .77, -.05, 0, Z(94) - .53, Z(94) + .53, wood('#5a3420', rough=.35))
    g.build()
    put(crew_png(), 182, 94, 1.42, .93, .056, glow=.18)
    if K.state != 'eli_gone_a':
        put(art2d.poster('missing'), 172, 136, .66, .92, .02, rot=.03, fade=.05)
    else:
        put(sign_png((('FOUND.', MARK, 76, 52, '#1a5a2a'), ('FED.', MARK, 76, 132, '#1a5a2a'), ('- H.', MARK, 50, 200, '#2a2a4a')), '#fff2c8', 220, 236), 172, 136, .70, .75, .02, rot=-.04, glow=.2)


@art2d.cached
def sf_glow_png(c, w=128):
    a = Image.new('L', (w, w))
    p = a.load()
    for y in range(w):
        for x in range(w):
            p[x, y] = int(230 * max(0., 1 - math.hypot(x - w / 2, y - w / 2) / (w / 2)) ** 2)
    im = Image.new('RGBA', (w, w), c)
    im.putalpha(a)
    return im


# ================================================================================================= x 195..305: trays, helmets, the line
def trays(K):
    with own(K, 32):
        sf.tray_rack(K, 187, y=215)
        sf.serving_line(K, 206, 302, y=215, cook=None, sign='', c='#5a4a44', power=50, name='line')
        sf.helmets(K, 206, 312, 98, flower=3, name='hats')
    g = G('order shelf')                                                         # plates behind the line
    z = Z(136)
    g.box(X(212), X(302), -.30, 0, z - .04, z, wood('#6a4630'))
    for a in (216, 256, 297):
        g.prism([(-.26, z - .04), (0, z - .24), (0, z - .04)], X(a), X(a) + .04, iron())
    for k, (u, n, c) in enumerate(((219, 9, '#ece4d0'), (230, 5, '#ece4d0'), (241, 7, '#c8d4d0'), (284, 6, '#e0b088'))):
        for q in range(n):
            g.lathe([(.05, 0), (.15, .022), (.145, .026), (0, .010)], X(u), -.16, z + q * .026, flat(shade(c, -.06 * (q % 2)), .25), 18)
    g.lathe([(.13, 0), (.14, .22), (.12, .26), (.12, .30), (.13, .31), (0, .31)], X(255), -.16, z, glass('#d0e0d0', .1, .05, .1), 18)
    g.lathe([(.12, .01), (.125, .13), (0, .15)], X(255), -.16, z, flat('#c89a3c', .4, .6, .4), 14)
    g.build()
    put(sign_png((('STRIKE', BEBAS, 60, 34, '#a82a20'), ('FUND', BEBAS, 60, 88, '#a82a20')), '#fff0c8', 130, 120), 255, SY(z + .13, -.31), .22, .20, .312, glow=.25)
    put(sign_png((('NO CREDIT', SLAB, 90, 50, '#fff4dc'), ('(OTTO)', MARK, 66, 118, '#ffd860')), '#a82a20', 400, 158, '#fff4dc', True), 283, 149.5, 1.4, .50, .06, rot=.02, glow=.25)
    ins.clock(K, 272, 74, r=.27, style='school', time=(5, 52), c='#8a5a34')


# ================================================================================================= x 305..485: Gertie
CY = -.80                                                                        # the middle of the engine stands so far before the wall


def gertie(K):
    gr, gr2, bk, br, og = paint(GREEN, .28, .15, .35, coat=.3), paint(shade(GREEN, -.25), .35, .2, .4), flat('#26262c', .45, .4), brass(), paint(ORANGE, .35, .25, .4)
    st, dk = sf.ss('#c4c8cc', .25), flat('#141418', .7)
    g = G('gertie')
    x0, x1 = X(320), X(480)
    ya, yb = CY - .82, CY + .74
    # rail and sleepers, frame, running board, hazard stripes on the buffer beam
    for d in (CY - .60, CY + .52):
        g.box(X(300), X(486), d - .04, d + .04, .0, .10, steel())
    g.box(x0, x1, CY - .50, CY + .4, .52, .98, bk)
    g.box(x0 - .05, x1 + .05, ya - .06, yb, .98, 1.05, bk)
    g.box(x0 - .05, x1 + .05, ya - .075, ya - .055, .955, 1.06, og)
    g.box(x0 - .16, x0 - .04, ya, yb, .62, 1.14, og)
    for d in (CY - .52, CY + .45):                                               # buffers
        g.lathe([(.09, 0), (.09, -.22), (.07, -.22), (.07, -.34), (.19, -.36), (.19, -.41), (0, -.43)], x0 - .14, d, .86, st, 18, 'x')
    # wheels with red rims, rods
    for u in (352, 389, 426):
        x = X(u)
        g.ring(x, 0, .56, .38, .47, CY - .66, CY - .56, bk, 30)
        g.ring(x, 0, .56, .34, .385, CY - .65, CY - .58, og, 30)
        for k in range(8):
            t = k * math.pi / 4 + .2
            g.rod((x, CY - .61, .56), (x + .36 * math.cos(t), CY - .61, .56 + .36 * math.sin(t)), .024, og, 6)
        g.lathe([(0, -.72), (.09, -.70), (.10, -.56)], x, CY, .56, og, 16, 'y')
        g.lathe([(0, -.80), (.045, -.79), (.045, -.70)], x + .15, CY, .44, st, 10, 'y')
    g.box(X(350), X(432), CY - .775, CY - .735, .40, .48, st)
    g.box(X(326), X(346), CY - .80, CY - .50, .50, .78, gr)                       # cylinder
    g.box(X(325), X(347), CY - .815, CY - .80, .54, .74, br)
    g.rod((X(346), CY - .74, .62), (X(393), CY - .74, .46), .024, st, 6)
    # smokebox, boiler, saddle tank with brass bands
    cz = 1.78
    g.lathe([(0, 0), (.66, .0), (.70, .03), (.70, .74), (0, .74)], X(323), CY, cz, bk, 40, 'x')
    for k in range(12):
        t = k * math.pi / 6
        g.ball(X(323) + .02, CY + .62 * math.cos(t), cz + .62 * math.sin(t), .022, st, 6)
    R_ = .80
    arc = lambda q, a0=-.42, n=26: [(CY + q * math.cos(a0 + (math.pi - 2 * a0) * k / n), cz + q * math.sin(a0 + (math.pi - 2 * a0) * k / n)) for k in range(n + 1)]
    ta, tb = X(343), X(441)
    g.prism(arc(R_), ta, tb, gr, True)
    g.lathe([(.60, 0), (.60, tb - ta)], ta, CY, cz - .12, gr2, 30, 'x')
    for x in (ta + .06, ta + (tb - ta) * .345, ta + (tb - ta) * .655, tb - .10):
        g.prism(arc(R_ + .012), x, x + .055, br, True)
    for k in range(22):                                                          # rivets along the skirt of the tank
        x = ta + .10 + (tb - ta - .2) * k / 21
        g.ball(x, CY - .765, cz - .27, .014, br, 6)
    g.tube([(ta - .04, CY - .80, cz + .30), (ta, CY - .90, cz + .30), (tb + .05, CY - .90, cz + .30)], .018, br, 7)    # hand rail
    for x in (ta, ta + 1.1, ta + 2.3, tb - .1):
        g.rod((x, CY - .90, cz + .30), (x, CY - .74, cz + .30), .014, br, 5)
    # chimney through the roof, dome, whistle
    c = X(334)
    g.lathe([(.36, .66), (.24, .72), (.19, .82), (.18, 1.35), (.235, 1.38), (.235, 1.46), (.19, 1.50)], c, CY, cz, bk, 24)
    g.lathe([(.237, 1.385), (.245, 1.42), (.237, 1.455)], c, CY, cz, br, 24)
    g.tube([(c, CY, cz + 1.48), (c, CY, 9.6)], .175, sf.ss('#8a8088', .4), 20)
    for z in (4.15, 5.4, 6.6):
        g.lathe([(.18, -.03), (.205, -.02), (.205, .02), (.18, .03)], c, CY, z, bk, 20)
    c = X(382)
    g.lathe([(.36, .74), (.30, .80), (.27, .90), (.27, 1.12), (.22, 1.24), (.12, 1.31), (0, 1.33)], c, CY, cz, br, 28)
    g.lathe([(.05, 1.30), (.05, 1.44), (.07, 1.45), (.07, 1.48), (0, 1.48)], c, CY, cz, br, 12)
    # cab: side sheet with a window, arched roof, a lit larder in it
    ca, cb, f = X(441), X(480), ya + .01
    g.holes(ca, cb, 1.05, 2.96, [(ca + .16, cb - .16, 1.98, 2.68), (ca + .36, cb - .36, 1.22, 1.70)], f, f + .05, gr)
    g.box(ca, ca + .04, f + .05, yb, 1.05, 2.96, gr2)
    g.box(cb - .04, cb, f + .05, yb, 1.05, 2.96, gr2)
    g.box(ca, cb, yb - .02, yb, 1.05, 2.96, flat('#7a4a30'))
    for a, b, c_, e in ((ca + .11, ca + .16, 1.93, 2.73), (cb - .16, cb - .11, 1.93, 2.73), (ca + .16, cb - .16, 1.93, 1.98), (ca + .16, cb - .16, 2.68, 2.73)):
        g.box(a, b, f - .02, f + .02, c_, e, br)
    top = [(CY + .98 * math.cos(t), 2.90 + .30 * math.sin(t)) for t in (math.pi * k / 14 for k in range(15))]
    g.prism(top, ca - .14, cb + .12, bk, True)
    for z, n, cols in ((1.98, 5, ('#c8402c', '#e0a83c', '#5a8a5a', '#e8dcc0', '#7a4a8a')), (2.34, 4, ('#e8dcc0', '#d87a3a', '#4a7a9a', '#c8b060'))):    # spices
        g.box(ca + .05, cb - .05, f + .30, f + .55, z - .03, z, wood('#8a5a34'))
        for k in range(n):
            x = ca + .30 + k * .72 / (n - 1)
            g.lathe([(.055, 0), (.055, .15), (.04, .17), (.04, .20), (0, .20)], x, f + .42, z, flat(cols[k], .3), 10)
    g.build()
    geo.light('POINT', ((ca + cb) / 2, f + .2, 2.62), 12, '#ffd090', .10)
    # nameplate and number
    q = G('plates')
    x = X(388)
    q.box(x - .62, x + .62, CY - R_ - .035, CY - R_ + .02, cz - .17, cz + .19, flat('#7a1f1c', .35))
    for a, b, c_, e in ((x - .65, x + .65, cz + .19, cz + .225), (x - .65, x + .65, cz - .205, cz - .17), (x - .65, x - .62, cz - .17, cz + .19), (x + .62, x + .65, cz - .17, cz + .19)):
        q.box(a, b, CY - R_ - .05, CY - R_ + .02, c_, e, br)
    x = X(358)
    q.lathe([(0, -.03), (.21, -.03), (.225, -.02), (.225, .05)], x, CY - R_, cz + .01, br, 26, 'y')
    q.lathe([(0, -.036), (.185, -.034)], x, CY - R_, cz + .01, flat('#7a1f1c', .35), 26, 'y')
    q.build()
    text('GERTIE', X(388), cz + .01, .235, flat('#ffdf90', .3, .6), SLAB, y=CY - R_ - .042, ext=.006, bev=0, name='t sharp')
    text('9', X(358), cz + .01, .25, flat('#ffdf90', .3, .6), SLAB, y=CY - R_ - .042, ext=.004, bev=0, name='t sharp')
    # the fire
    fx, fz = (ca + cb) / 2, 1.46
    q = G('fire door')
    q.box(ca + .32, cb - .32, f - .03, f - .002, 1.70, 1.75, bk)
    q.box(ca + .32, cb - .32, f - .03, f - .002, 1.17, 1.22, bk)
    for a in (ca + .32, cb - .36):
        q.box(a, a + .04, f - .03, f - .002, 1.22, 1.70, bk)
    q.box(cb - .33, cb - .29, f - .52, f - .03, 1.20, 1.72, bk)                   # the door stands open
    for k in range(4):
        a = ca + .42 + k * .165
        q.box(a, a + .022, f - .015, f + .01, 1.22, 1.46, bk)
    q.box(ca + .34, cb - .34, f + .32, f + .34, 1.18, 1.74, emit('#ff8a30', 2.4, 1.7))
    q.build()
    fire = []
    for i in range(4):
        r = random.Random(40 + i)
        with grab() as o:
            q = G('flames noink')
            for k in range(8):
                a = ca + .40 + k * .087
                h = r.uniform(.14, .42)
                q.poly([(a - .07, f + .22 + .01 * k, 1.21), (a + .07, f + .22 + .01 * k, 1.21), (a + r.uniform(-.05, .05), f + .22 + .01 * k, 1.21 + h)], emit(('#ffd860', '#ffb040', '#ff9430')[k % 3], 5, 2.6))
            q.build()
        fire.append(o)

    def pose(i):
        for k, o in enumerate(fire):
            for m in o:
                m.hide_render = k != i % 4
    pose(0)
    K.anim('fire', (U(ca) + 8, U(cb) - 8, 166, 184), 4, 7, pose)
    geo.light('POINT', (fx, f - .30, fz), 26, '#ff8a3c', .12)
    K.glow(U(fx), SY(fz, f), 40, '#ff8a3c', .22, 'flame', rim=.5)
    K.add_ambient('embers', U(fx), SY(fz, f) - 2, rate=.25)
    # headlamp
    with grab() as o:
        q = G('head lamp')
        z = cz + .98
        q.lathe([(0, .0), (.15, .02), (.17, .06), (.17, .10)], X(317), CY - .32, z, emit('#ffe6a8', 7, 3.2), 22, 'x')
        geo.light('POINT', (X(312), CY - .4, z), 15, '#ffd890', .08)
        q.build()
    q = G('lamp case')
    q.lathe([(.175, .06), (.185, .10), (.16, .30), (.08, .36), (0, .36)], X(317), CY - .32, z, br, 22, 'x')
    q.box(X(320), X(326), CY - .36, CY - .28, z - .40, z - .14, bk)
    q.build()
    K.flicker('headlamp', (303, 327, 118, 146), o, 'buzz', every=[7, 15])
    K.glow(314, SY(z, CY - .3), 26, '#ffe0a0', .16, link='headlamp')
    # her pump: one small wheel still turns, and that turns the fan
    x, z, d = X(424), 1.36, CY - .98
    q = G('pump')
    q.box(x - .30, x + .28, d + .03, d + .22, 1.05, 1.17, bk)
    q.lathe([(.11, 0), (.11, .34), (0, .36)], x - .22, d + .13, 1.17, gr2, 14)
    q.build()
    with grab() as o:
        q = G('fly wheel')
        q.ring(x, 0, z, .165, .215, d - .02, d + .02, og, 26)
        for k in range(5):
            t = k * TAU_ / 5
            q.rod((x, d, z), (x + .18 * math.cos(t), d, z + .18 * math.sin(t)), .016, og, 5)
        q.lathe([(0, -.04), (.04, -.035), (.04, .0)], x, d, z, br, 12, 'y')
        q.build()
    K.sprite('flywheel', 'spin', U(x), SY(z, d), o, speed=170)


TAU_ = 2 * math.pi


def on_gertie(K):
    """what a kitchen does with a warm engine"""
    cz, top = 1.78, 1.78 + .80
    # hot plate on the running board: two pots
    g = G('hot plate')
    d = CY - 1.02
    g.box(X(340), X(384), d - .22, CY - .80, 1.05, 1.09, iron())
    for u in (344, 380):
        g.prism([(d - .16, 1.05), (CY - .8, .70), (CY - .8, 1.05)], X(u) - .02, X(u) + .02, iron())
    for u, q, h, c in ((349, .19, .30, '#b8bcc0'), (371, .23, .26, '#3f6a8a')):
        m = sf.ss(c) if u == 349 else paint(c, .25, .2, .3)
        g.lathe([(q * .94, 0), (q, .03), (q, h), (q + .02, h + .01), (q - .02, h)], X(u), d, 1.09, m, 24)
        for s in (-1, 1):
            g.tube([(X(u) + s * q, d, 1.09 + h * .8), (X(u) + s * (q + .07), d, 1.09 + h * .82), (X(u) + s * q, d, 1.09 + h * .65)], .014, m, 5)
    g.lathe([(0, .27), (.20, .27)], X(371), d, 1.09, flat('#a8501c', .4), 20)
    g.build()
    lid = []
    for i, (a, dz) in enumerate(((0, 0), (.10, .03), (-.08, .02))):                # the lid cannot keep still
        with grab() as o:
            q = G('lid')
            n = len(q.v)
            q.lathe([(.20, 0), (.19, .02), (.06, .07), (.03, .07), (.04, .12), (0, .13)], 0, d, 0, sf.ss('#c8ccd0'), 22)
            q.v[:] = [(X(349) + p[0] * math.cos(a) - p[2] * math.sin(a), p[1], 1.40 + dz + p[2] * math.cos(a) + p[0] * math.sin(a)) for p in q.v]
            q.build()
        lid.append(o)

    def pose(i):
        for k, o in enumerate(lid):
            for m in o:
                m.hide_render = k != (0, 1, 0, 2, 0)[i % 5]
    pose(0)
    y = SY(1.45, d)
    K.anim('lid', (340, 358, y - 8, y + 8), 5, 9, pose, wait=[2, 5], runs=3)
    K.add_ambient('steam', 349, y - 5, rate=.7)
    K.add_ambient('steam', 371, y, rate=.9)
    # bread rises on her back
    g = G('dough')
    for u, c in ((408, '#d8c8a8'), (425, '#6a8aa0')):
        g.lathe([(.12, 0), (.24, .16), (.26, .17), (.23, .17)], X(u), CY - .10, top - .02, flat(c, .3), 24)
    g.build()
    rise = []
    for i in range(4):
        with grab() as o:
            q = G('rising')
            for u, c, k in ((408, '#e8a040', 0), (425, '#c8402c', 1)):
                h = .10 + .045 * (i if k == 0 else 3 - i)
                q.lathe([(.265, -.05), (.255, .0), (.21, h * .7), (.10, h), (0, h * 1.03)], X(u), CY - .10, top + .155, cloth(c, '#f4ecd8', .07), 24)
            q.build()
        rise.append(o)

    def pose2(i):
        for k, o in enumerate(rise):
            for m in o:
                m.hide_render = k != i % 4
    pose2(1)
    y = SY(top + .25, CY)
    K.anim('dough', (398, 435, y - 9, y + 9), 4, .8, pose2, mode='pingpong')
    # socks on the hand rail
    g = G('socks')
    for u, c in ((420, '#d8c8a0'), (426.5, '#d8c8a0'), (434, '#a8382c')):
        x = X(u)
        g.sheet(lambda a, v, x=x: (x + (a - .5) * .15 + .06 * max(0, v - .75) * 2, CY - .93 - .012 * math.sin(a * 5), cz + .31 - .36 * v), 4, 5, cloth(c, '#f0e8d8', .11))
    g.build()
    K.add_ambient('steam', 382, SY(cz + 1.5, CY), rate=.5)
    # the brass plate
    put(sign_png((('TOO HEAVY TO MOVE,', SLAB, 60, 44, '#4a2c14'), ('SO WE BUILT', SLAB, 60, 104, '#4a2c14'), ('A KITCHEN.', SLAB, 60, 164, '#4a2c14')), '#e8b850', 460, 208, '#8a5a20', True), 461, 88, 1.34, .62, .04, glow=.2)
    ins.pool(K, 392, 140, 150, '#ffdca8', 2.2)


def menu(K):
    """hung over her back; no prices, because Hank decides them when he sees your hands"""
    u0, u1, y0, y1 = 352, 440, 58, 113
    sf.chalkboard(K, u0, u1, y0, y1, rows=('YARD CANTEEN', 'HARD EGGS > HARD', 'GRILLED CHEESE > HOT', 'BEAN CHILI > BRAVE', 'IRON STEW > SINCE MONDAY'), bg='#26302e', accent='#ffb040', frame='#6a4630', seed=3)
    geo.light('AREA', (X(396), -.9, Z(54)), 26, '#ffe0b0', 2.6, (math.radians(42), 0, 0), .1)


# ================================================================================================= x 485..640: tea, the union, the long table
def urn(K):
    g = G('urn')
    x, d, cu, br = X(499), D(213) + .30, copper(), brass()
    g.box(x - .36, x + .36, d - .28, d + .26, .30, .36, wood('#7a4c30'))
    for a in (-.32, .28):
        for b in (-.24, .20):
            g.box(x + a, x + a + .05, d + b, d + b + .05, 0, .30, wood('#5a3420'))
    g.lathe([(.22, 0), (.26, .02), (.28, .08), (.29, .86), (.31, .88), (.31, .93), (.24, 1.02), (.12, 1.10), (.05, 1.12), (.05, 1.16), (.07, 1.20), (0, 1.23)], x, d, .36, cu, 34)
    for z in (.16, .80):
        g.lathe([(.285, 0), (.305, .015), (.285, .03)], x, d, .36 + z, br, 30)
    g.tube([(x - .02, d - .28, .58), (x - .02, d - .40, .58), (x - .02, d - .42, .50)], .026, br, 8)
    g.box(x - .07, x + .03, d - .40, d - .37, .62, .645, br)
    g.tube([(x + .16, d - .27, .55), (x + .16, d - .27, 1.10)], .018, flat('#8a4a20', .2, .8), 7)
    g.tube([(X(481), CY - .3, 2.0), (X(487), CY - .3, 2.0), (X(490), CY - .4, 1.92), (x, d, 1.86), (x, d, 1.55)], .03, br, 8)          # from the boiler
    g.lathe([(.055, 0), (.06, .10), (.05, .10), (0, .02)], x - .02, d - .42, .365, flat('#ece4d0', .3), 14)
    g.build()
    geo.card(sign_png((('HANDS OFF', MARK, 70, 50, '#b02a20'), ('- H.', MARK, 70, 132, '#2a2440')), '#fff2c8', 280, 186), x - .03, 1.02, .60, .40, y=d - .325, rot=-.05, glow=.25, name='card sharp')
    K.add_ambient('steam', 499, SY(1.6, d), rate=.6)
    g = G('mugs')                                                                # everybody has his own
    z = Z(128)
    g.box(X(487), X(518), -.03, 0, z + .02, z + .10, wood('#6a4630'))
    for k, c in enumerate(('#c8402c', '#e8dcc0', '#4a7a9a', '#e0a83c', '#e8dcc0')):
        a = X(490.5 + k * 6.2)
        if k != 3:
            g.lathe([(.06, 0), (.065, -.14), (.055, -.14), (0, -.02)], a, -.11, z + .0, flat(c, .3), 14)
        g.tube([(a, -.03, z + .05), (a, -.11, z + .06), (a, -.12, z + .02)], .009, br, 5)
    g.build()


def aprons(K):
    """CLEAN and LESS CLEAN"""
    g, z = G('aprons'), Z(72)
    g.box(X(484), X(514), -.03, 0, z - .05, z + .06, wood('#6a4630'))
    for u, c, c2 in ((491, '#f0e8d8', None), (506, '#d8c4a4', 1)):
        x = X(u)
        g.tube([(x, -.03, z), (x, -.10, z + .01), (x, -.11, z + .05)], .011, brass(), 5)
        g.sheet(lambda a, v, x=x: (x + (a - .5) * (.12 + .44 * min(1, v * 2.2)), -.10 - .035 * math.sin(a * 11) * v, z + .02 - 1.02 * v), 14, 8, cloth(c))
        g.box(x - .13, x + .13, -.150, -.142, z - .74, z - .52, cloth(shade(c, -.10)))
        if c2:                                                                    # Monday, Tuesday, Wednesday
            for a, b, q, m in ((-.10, -.38, .07, '#a8461c'), (.12, -.62, .055, '#c88a28'), (.02, -.88, .08, '#7a3418'), (.16, -.86, .04, '#a8461c')):
                g.lathe([(0, 0), (q, 0)], x + a, -.152, z + b, flat(m), 9, 'y')
    g.build()
    for u, t, w in ((490, 'CLEAN', .42), (507, 'LESS CLEAN', .56)):
        put(sign_png(((t, BEBAS, 60, 34, '#fff4dc'),), '#24506a', 54 * len(t) // 2 + 60, 66), u, 64, w, .17, .04, glow=.25)


def table(K):
    """the long table with its bolted benches: a game of dominoes, somebody's lunch, the paper"""
    wd, wd2, ir, r = wood('#9a6638', rough=.45), wood('#7a4c2c', rough=.5), paint('#3a4a4a', .5, .3, .5), K.rng
    a, b = X(530), X(630)
    d = D(218)
    g = G('long table')
    for q in range(4):
        g.box(a, b, d + .01 + q * .17, d + .17 + q * .17, .71, .755, wd)
    for x in (a + .3, (a + b) / 2, b - .3):
        g.box(x - .03, x + .03, d + .28, d + .36, .06, .71, ir)
        g.box(x - .03, x + .03, d - .42, d + .95, .0, .06, ir)
        for e in (-.36, .86):
            g.box(x - .03, x + .03, d + e, d + e + .06, .06, .42, ir)
    for e in (-.47, .76):
        g.box(a + .05, b - .05, d + e, d + e + .28, .42, .47, wd2)
    z = .755
    for k in range(11):                                                          # dominoes
        x = X(560) + (k % 7) * .10 + (0 if k < 7 else .60)
        g.box(x, x + (.085 if k < 7 else .045), d + .22 + (0 if k < 7 else (k - 6) * .10), d + .30 + (0 if k < 7 else (k - 6) * .10), z, z + .02, flat('#f0e8d4', .4))
    for u, c in ((556, '#e8dcc0'), (585, '#4a7a9a')):
        g.lathe([(.05, 0), (.06, .11), (.05, .11), (0, .08)], X(u), d + .35, z, flat(c, .3), 14)
    g.box(X(600), X(612), d + .20, d + .46, z, z + .15, paint('#c8402c', .35, .4, .4))              # a lunch box, an apple
    g.tube([(X(603), d + .3, z + .15), (X(603), d + .3, z + .20), (X(609), d + .3, z + .20), (X(609), d + .3, z + .15)], .012, iron(), 5)
    g.ball(X(617), d + .3, z + .055, .055, flat('#c83a2a', .3), 12)
    for u, c, h in ((543, '#f4ecdc', .13), (546.5, '#c83020', .22), (550, '#d8a030', .20)):          # salt, two sauces
        g.lathe([(.04, 0), (.045, h * .6), (.018, h * .8), (.018, h), (0, h)], X(u), d + .4, z, flat(c, .3), 12)
    g.build()
    geo.floor_card(sign_png((('GREYLINE BUYS', SLAB, 50, 34, '#241a1c'), ('ANOTHER STREET', SLAB, 50, 80, '#241a1c'), ('................', BEBAS, 60, 124, '#6a6058')), '#e4dcc4', 260, 170), X(537), d + .32, .42, .34, z=z + .006, rot=.15, name='card noink')


def right(K):
    with own(K, 33):
        sf.union_board(K, 528, 628, 60, 118, c='#8a2a22')
    x, z = X(573), Z(132)
    put(sign_png((('FIGHTS: OUTSIDE.', SLAB, 64, 46, '#fff4dc'), ('LIKE GENTLEMEN.', SLAB, 64, 112, '#fff4dc')), '#a8302a', 520, 158, '#fff4dc', True), 573, 130, 1.86, .565, .04, glow=.22)
    if K.state == 'jobs_on':
        put(sign_png((('JOBS: INSIDE.', MARK, 70, 42, '#1a4a7a'), ('ASK HANK.', MARK, 70, 104, '#1a4a7a')), '#fff2b8', 380, 144), 573, 148.5, 1.32, .44, .07, rot=-.03, glow=.22)
    aprons(K)
    with own(K, 34):
        table(K)
    # Biscuit comes for the trains and stays for the crusts
    g = G('bowl')
    d = D(222)
    g.lathe([(.19, 0), (.15, .12), (.13, .12), (.12, .05), (0, .04)], X(512), d + .18, 0, flat('#3a78a8', .3), 22)
    g.build()
    geo.card(sign_png((('BISCUIT', SLAB, 60, 34, '#fff4dc'),), '#3a78a8', 240, 64), X(512), .062, .24, .064, y=d - .012, glow=.2, name='card sharp')


def above(K):
    for i, (u, y, d, n) in enumerate(((168, 66, -2.4, None), (300, 58, -2.2, 'lamp_a'), (466, 60, -2.2, None), (577, 48, -2.2, None))):
        ins.pendant(K, u, y, d=d, style='enamel', c=ORANGE, r=.38, power=84, glow='#ffd49a', name=n)
    ins.fan(K, 236, 40, d=-2.6, r=.95, c='#c08a50', lamp=False, speed=70, name='fan')
    # a line of gloves from the chimney to the window
    a, b, d = X(168), X(328), -.86
    f = lambda t: (a + (b - a) * t, d, 5.0 - .34 * 4 * t * (1 - t))
    g = G('line noink')
    g.tube([f(k / 20) for k in range(21)], .012, flat('#d8c8a0'), 5)
    g.build()
    for n, ts in (('gloves_a', (.12, .20, .27)), ('gloves_b', (.62, .69, .78, .85))):
        with grab() as o:
            g = G('gloves')
            for k, t in enumerate(ts):
                x, _, z = f(t)
                c = cloth(('#d8a868', '#d8a868', '#e8702a', '#c8b890')[k])
                g.sheet(lambda p, v, x=x, z=z: (x + (p - .5) * (.17 + .06 * v), d - .02 * math.sin(p * 6), z + .02 - .27 * v), 4, 3, c)
                for q in range(4):
                    g.box(x - .115 + q * .06, x - .070 + q * .06, d - .015, d + .015, z - .36 + .02 * abs(q - 1.5), z - .24, c)
                g.box(x + .10, x + .17, d - .015, d + .015, z - .22, z - .12, c)
                g.box(x - .012, x + .012, d - .03, d + .03, z - .05, z + .05, wood('#c89a5a'))
            g.build()
        p = f(sum(ts) / len(ts))
        K.sprite(n, 'sway', U(p[0]), SY(p[2], d), o, amp=2.2, speed=.6 if n[-1] == 'a' else .8)


def front(K):
    d = D(392)
    with grab() as o:                                                            # a stack of trays and a sauce bottle at the lower edge
        g = G('fg trays')
        x = X(262)
        for k in range(7):
            e = .03 * math.sin(k * 2.3)
            g.box(x - .62 + e, x + .62 + e, d, d + .5, k * .055, k * .055 + .035, flat(('#6a3420', '#3a4a40', '#5a4a34')[k % 3], .5))
        g.lathe([(.10, 0), (.11, .30), (.04, .42), (.04, .52), (0, .53)], x + .2, d + .2, .39, flat('#8a2018', .3, .5), 18)
        g.build()
    K.front('trays', [(262, 398)], o, parallax=1.2, soft=.4)


@art2d.cached
def first_png(w=560, h=214):
    im = Image.new('RGB', (w, h), '#2a3436')
    d, r = ImageDraw.Draw(im), random.Random(7)
    for k in range(9):                                                           # wiped with a sleeve every morning
        y = r.uniform(20, h - 20)
        d.line((r.uniform(0, 80), y, w - r.uniform(0, 80), y + r.uniform(-16, 16)), fill='#38454a', width=r.randint(10, 26))
    im = im.filter(ImageFilter.GaussianBlur(6))
    d = ImageDraw.Draw(im)
    f = art2d.font(MARK, 168)
    d.text((w / 2 - 4, h / 2 - 2), 'FIRST', font=f, fill='#fffdf2', anchor='mm', stroke_width=2, stroke_fill='#fffdf2')
    d.line((66, h - 24, w - 74, h - 30), fill='#ffd88a', width=9)
    return im


def first(K):
    """two hooks in the sill, a school slate, chalk that is fresh every day"""
    x, z, w, h, y = X(78), Z(131.6, -.10), X(27), 9.6 / 26.63, -.10
    g = G('slate')
    ins._frame(g, x, z, w, h, wood('#c08a50', .4, .3, .3), y + .03, .045, 0., .05)
    g.box(x - w / 2, x + w / 2, y + .005, y + .025, z - h / 2, z + h / 2, flat('#2a3436'))
    for s in (-1, 1):
        g.tube([(x + s * .36, y, z + h / 2 + .02), (x + s * .36, y - .01, z + h / 2 + .10)], .013, brass(), 6)
    g.tube([(x + w / 2 + .03, y - .02, z + h / 2), (x + w / 2 + .09, y - .02, z), (x + w / 2 + .08, y - .02, z - .10)], .007, flat('#e8dcc0'), 4)      # the chalk on its string
    g.tube([(x + w / 2 + .08, y - .02, z - .09), (x + w / 2 + .085, y - .02, z - .21)], .020, flat('#fffdf2', .9), 7)
    g.build()
    geo.card(first_png(), x, z, w, h, y=y - .004, glow=.42, name='card sharp')


def build(K):
    shell(K)
    with own(K, 5):
        left(K)
    with own(K, 6):
        trays(K)
    with own(K, 7):
        gertie(K)
        on_gertie(K)
        menu(K)
    with own(K, 8):
        urn(K)
        right(K)
    with own(K, 9):
        above(K)
        front(K)
    if K.state == 'first':
        with aside(72):
            first(K)
    K.glow(85, 70, 56, '#8aa8e0', .12)
    K.glow(575, 100, 60, '#ffd090', .12)
    K.add_ambient('smoke', 54, 34, rate=.3)
    K.add_ambient('dust_motes', 330, 190, w=300, h=100, rate=.9)
