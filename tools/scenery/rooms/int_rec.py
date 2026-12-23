"""Benny's Rec Center: a gym that is also a parish hall.

The picture: a pale painted hall with a dark green foot. The last sun falls through four high wired windows, four slanting shafts
full of dust, and the strongest of them lands on the boxing ring at the right, under the banner NOBODY FIGHTS ALONE.
The windows are holes in the picture: behind them stand the evening sky and the roofs of the quarter (LAYERS), a River Line train passes
now and then, and the black edge of the viaduct, with what somebody has painted on it for Benny, belongs to the room again.
The light: gold from the upper left; the far corners are plum; one warm hole in the middle, the soup hatch behind Benny.

Small stories on the walls, from left to right
* The hall serves two parishes: choir robes hang beside boxing robes, the hymn board announces rounds, the piano plays both.
* Locker ELI: his sticker, his poster, his gloves still on the hook. (Poster and gloves go home with him: eli_gone_a.)
* The mirror says in soap what Benny has been saying for ten years: NICO: RIGHT HAND UP!
* Between the trophies one frame hangs with its face to the wall. The brass plate below it still says V. ROOK, JUNIOR CHAMPION 1971.
  Benny turned it round. He did not take it down.
* The basketball went up into the truss eleven years ago. It has a note now, a tally and a tenant."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from district import old_quarter
from kit import art2d
from kit import inside as ins
from kit import shopfit as sf
from kit.arch import *
from scn import geo
from scn.all import *
from scn.shade import Sh, cached

FOOT = 196.
PREVIEW = ['nico', 'townb', 'benny', 'towna', 'mae', 'dogs_brawler']
LOOK = dict(ins.LOOKS['warm'], exposure=1.12, shadow_tint='#3c3a74', light_tint='#ffcf86', tint=.12, bloom=.46)
META = dict(rim=dict(color='#ffd090', dir=[1., .35], strength=.42), cast_shadow=dict(dir=[.55, .30], alpha=.18),
            grade=dict(lift='#0c0a14', gain='#fffaf0', saturation=1.02, contrast=1.02, vignette=.18))
LIGHTMAP = dict(level=.90, floor=.58, tint=(1.03, 1., .95))
STATES = dict(eli_gone_a=dict(region=(112, 178, 116, 204), requires='boss_rook'),
              sam_letter=dict(region=(426, 456, 98, 128), requires='act4_done & ah_letter_3'))        # where Benny heard it first

SKY, ROOFS = old_quarter.LAYERS[0], old_quarter.LAYERS[2]
LAYERS = [SKY, dict(ROOFS, y=ROOFS['y'] + 30, to=ROOFS['to'] + 30)]                 # roofs so low that only a water tower and the bakery's sign look in

MARK, BEBAS, SLAB, RYE = 'PermanentMarker-Regular.ttf', 'BebasNeue-Regular.ttf', 'AlfaSlabOne-Regular.ttf', 'Rye-Regular.ttf'
WINDOWS = (76, 232, 388, 544)


def light(K):
    ins.light(K, 'warm', floor=1.05, wall=1.0, high=1.35, pools=[(60, .8), (200, .9), (385, .7), (540, 1.25)])


def leather(c):
    return flat(c, .38, .5)


class own:
    """a part with its own dice, so that a story state cannot shift what is built after it"""
    def __init__(s, K, seed):
        s.K, s.seed = K, seed

    def __enter__(s):
        s.old, s.K.rng = s.K.rng, random.Random(s.seed)
        return s.K.rng

    def __exit__(s, *a):
        s.K.rng = s.old


# ================================================================================================= pictures
@art2d.cached
def beam_png(slant=.62, w=300, h=420, a=150):
    """a shaft of evening light: enters at the top left, runs down to the right, brighter at the top"""
    im = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(im)
    ww = w * (1 - slant)
    for k, (p, q) in enumerate(((.02, .20), (.25, .47), (.52, .74), (.79, .98))):       # four panes, four stripes
        d.polygon([(ww * p, 0), (ww * q, 0), (ww * q + w * slant, h), (ww * p + w * slant, h)], fill=(210, 255, 235, 190)[k])
    im = im.filter(ImageFilter.GaussianBlur(5))
    g = Image.new('L', (1, h))
    for y in range(h):
        t = y / h
        g.putpixel((0, y), int(a * min(1., max(.07, (t - .24) / .20)) * (1 - max(0., t - .3) / .7) ** .9))      # it begins under the glass: the view stays clear
    from PIL import ImageChops
    out = Image.new('RGBA', (w, h), '#ffd890')
    out.putalpha(ImageChops.multiply(im, g.resize((w, h))))
    return out


@art2d.cached
def patch_png(cols=4, rows=3, w=360, h=200, a=120):
    """the window as the sun draws it on the boards"""
    im = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(im)
    for i in range(cols):
        for j in range(rows):
            x0, x1 = 60 + i * (w - 120) / cols + 5, 60 + (i + 1) * (w - 120) / cols - 5
            y0, y1 = 24 + j * (h - 48) / rows + 4, 24 + (j + 1) * (h - 48) / rows - 4
            s = lambda y: (y / h - .5) * 80
            d.polygon([(x0 + s(y0), y0), (x1 + s(y0), y0), (x1 + s(y1), y1), (x0 + s(y1), y1)], fill=a)
    out = Image.new('RGBA', (w, h), '#ffcf80')
    out.putalpha(im.filter(ImageFilter.GaussianBlur(4)))
    return out


@art2d.cached
def sheet_png(lines, bg='#f4ecd8', w=200, h=150, border=None):
    """lines = ((text, font, size, y, colour), ..) on paper, wood or slate"""
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    for t, f, s, y, c in lines:
        q = art2d.fit(d, t, f, w * .90, s)
        b = d.textbbox((0, 0), t, font=q)
        d.text(((w - b[2] - b[0]) / 2, y), t, font=q, fill=c)
    if border:
        d.rectangle((3, 3, w - 4, h - 4), outline=border, width=4)
    return im


@art2d.cached
def ladder_png(names, w=250, h=330):
    """the training ladder: nine slates, the champion on top; the lines are chalk, corrected by a sleeve"""
    r = random.Random(3)
    im = Image.new('RGBA', (w, h), '#7a4a2c')
    d = ImageDraw.Draw(im)
    f = art2d.font(BEBAS, 44)
    b = d.textbbox((0, 0), 'THE LADDER', font=f)
    d.text(((w - b[2]) / 2, 2), 'THE LADDER', font=f, fill='#ffd98a')
    st = (h - 62) / len(names)
    for i, (n, t, c) in enumerate(names):
        y = 54 + i * st
        d.rectangle((12, y, w - 12, y + st - 4), fill='#2c3a3a' if i else '#8a2c30')
        d.ellipse((w * .5, y + 2, w * .9, y + st - 8), fill='#364646' if i else '#983a3c')
        q = art2d.font(MARK, st * .70)
        d.text((20, y - 1 + r.uniform(-1, 1)), n, font=q, fill='#f0c84a')
        d.text((50, y - 1 + r.uniform(-1, 1)), t, font=art2d.fit(d, t, MARK, w * .70, st * .70), fill=c)
    return im


@art2d.cached
def back_of_frame(w=120, h=150):
    """the back of a picture frame: brown paper, tape, wire, a pencilled word"""
    im = Image.new('RGBA', (w, h), '#6a4a30')
    d = ImageDraw.Draw(im)
    d.rectangle((9, 9, w - 10, h - 10), fill='#c8a47a')
    d.rectangle((9, 9, w - 10, 16), fill='#d8bc92')
    d.line((14, 44, w / 2, 30, w - 14, 44), fill='#5a5058', width=3)
    for p in ((9, 9, 34, 20), (w - 36, h - 22, w - 10, h - 10)):
        d.rectangle(p, fill='#e8d8a8')
    for i, t in enumerate(('NOT', 'TODAY.')):
        q = art2d.font(MARK, 27)
        b = d.textbbox((0, 0), t, font=q)
        d.text(((w - b[2]) / 2, 62 + i * 30), t, font=q, fill='#4a3430')
    return im


def put(path, u, y, w, h, out=.03, rot=0., glow=.12, name='card'):
    """picture w x h metres on the wall, its middle at (u, y)"""
    return geo.card(path, X(u), Z(y, -out), w, h, y=-out, rot=rot, glow=glow, name=name)


# ================================================================================================= the hall
@cached
def dusty(c='#ecd2b4', a=.07, band=.10):
    """an old pane of wire glass in a picture that is see-through: even, with two slanting streaks of light and a soft net of wire (real glass, and rods
    thinner than a pixel, would leave grain)"""
    s = Sh('dusty')
    p = s.xyz(s.pos())
    f = s.fract(s.mul(s.sub(p[0], s.mul(p[2], .42)), .40))
    k = s.add(s.mul(s.smooth(f, .30, .37), s.smooth(f, .57, .50)), s.mul(s.mul(s.smooth(f, .63, .66), s.smooth(f, .74, .71)), .7))
    w = lambda v: s.smooth(s.fract(s.mul(v, 1 / .30)), .045, .03)                       # wire, .30 m from one to the next
    net = s.ma('MAXIMUM', w(s.add(p[0], p[2])), w(s.sub(p[0], p[2])))
    e, t, m = s.n('ShaderNodeEmission', {'Strength': .9}), s.n('ShaderNodeBsdfTransparent'), s.n('ShaderNodeMixShader')
    s.set(e.inputs[0], s.mix(net, lin(c), lin('#4a4456')))
    s.set(m.inputs[0], s.add(s.add(a, s.mul(k, band)), s.mul(net, .34)))
    for i, q in ((1, t), (2, e)):
        s.t.links.new(q.outputs[0], m.inputs[i])
    s.t.links.new(m.outputs[0], s.out.inputs[0])
    s.m.cycles.emission_sampling = 'NONE'
    return s.m


def wire_glass(u0, u1, y0, y1):
    g = G('pane noink flat')
    g.quad(X(u0), X(u1), Z(y1), Z(y0), .16, dusty())
    g.build()


def viaduct():
    """the River Line runs behind the lane, at the height of the windows: its parapet, its telegraph wires, its signal, all black against the light
    (unlit, and without a shadow: the sun of these windows is a lamp behind them)"""
    with grab() as o:
        _viaduct()
    for q in o:
        q.visible_shadow = False


def _viaduct():
    d, ink, edge = 2.4, emit('#231a30', .8), emit('#5c4458', .8)
    z = Z(84, d)
    g = G('viaduct noink')
    g.box(X(-20), X(660), d, d + .5, Z(112, d), z, ink)
    g.box(X(-20), X(660), d - .06, d + .56, z, z + .10, emit('#33253c', .8))                             # coping stones, their joints, the last sun along them
    g.box(X(-20), X(660), d - .07, d - .06, z + .055, z + .10, emit('#d08a70', .7))
    k = X(-20)
    while k < X(660):
        g.box(k, k + .035, d - .08, d - .07, z, z + .10, ink)
        k += 1.40
    for u in (256, 564):                                                          # telegraph poles, shorter than their neighbours in the street
        g.tube([(X(u), d + .2, z), (X(u), d + .2, Z(43, d))], .045, ink, 7)
        for y, w in ((47, .52), (52, .40)):
            g.box(X(u) - w, X(u) + w, d + .16, d + .24, Z(y, d) - .035, Z(y, d) + .035, ink)
            for q in (-.9, -.4, .4, .9):
                g.box(X(u) + q * w - .022, X(u) + q * w + .022, d + .17, d + .23, Z(y, d) + .035, Z(y, d) + .12, edge)
    x = X(420)                                                                    # a signal: the line is clear
    g.tube([(x, d + .2, z), (x, d + .2, Z(58, d))], .04, ink, 7)
    g.box(x - .15, x + .15, d + .10, d + .28, Z(68, d), Z(57, d), ink)
    g.ball(x, d + .09, Z(65, d), .075, emit('#5af0a0', 9, 3.4), 10)
    g.ball(x, d + .09, Z(60, d), .075, emit('#5a1f2a', .8), 10)
    g.build()
    w = G('wires noink')
    for y in (46.4, 47.6, 52.2):
        for a, b in ((-60, 256), (256, 564), (564, 700)):
            w.wire((X(a), d + .2, Z(y, d) + .1), (X(b), d + .2, Z(y, d) + .1), .16 if y < 50 else .22, .011)
    w.build()
    b = G('sparrows noink')                                                       # on the lowest wire, all of them but one looking at the ring
    for u, s in ((356, 1), (360.8, 1), (367, -1), (372.6, 1), (384, 1)):
        x, q = X(u), Z(51.2, d) - .14
        b.ball(x, d + .2, q + .075, .085, ink, 9, rz=.07)
        b.ball(x + .06 * s, d + .19, q + .155, .048, ink, 8)
        b.poly([(x - .05 * s, d + .19, q + .09), (x - .20 * s, d + .19, q + .02), (x - .05 * s, d + .19, q + .04)][::s], ink)
    b.build()
    for t, u, side in (('HI', 230.2, 'RIGHT'), ('BENNY', 234.2, 'LEFT')):            # a sash bar stands between the two words
        text(t, X(u), Z(89.4, d), .212, emit('#efe4d6', .8), font=MARK, y=d - .012, ext=.001, bev=0, name='t noink', align=side)


def shell(K):
    wall = brick('#cbb890', '#bda880', '#a89878', grime=.75, bump=.5, tone=.12)
    up = brick('#c2ae8c', '#b09c7c', '#94866e', grime=.85, bump=.5, tone=.14)
    r = ins.Room(K, wall=wall, upper=up, dado='planks', dado_c='#2f5a4c', dado_y=162, trim='#6a3c28', rail='wood', rail_y=111, post='pilaster')
    for i, u in enumerate(WINDOWS):
        with grab() as o:
            r.window(u, 38, 86, 58, 'street_dusk', style='steel', cols=4, rows=3, wire=True, sill=((), 'bottle', 'plant', 'cat')[i] or 'cactus', beam=1.0 if i != 3 else 1.5)
        for q in [q for q in o if q.name.startswith(('view', 'pane'))]:                     # no painted street, no real glass: one looks out
            o.remove(q)
            bpy.data.objects.remove(q)
    with aside(1):
        for u in WINDOWS:
            wire_glass(u - 43, u + 43, 38, 96)
        viaduct()
    s = r.opening(342, 430, 124, 160, 'kitchen', name='hatch', who='townc', power=.8)
    r.truss(24, 'steel', h=1.45, d=-1.1)
    r.done()
    ins.floor(K, ins.boards('#b07a44', worn=.6, gloss=.34), wear=.10)
    ins.courtlines(K, (246, 334), circle=(300, 292, 60))
    ins.doormat(K)
    K.puddle(0, 236, 640, 124, .10)
    return s


def sunshine(K):
    """what the evening does with four windows: shafts in the air, panes on the boards"""
    for i, u in enumerate(WINDOWS):
        a = (.75, .55, .60, 1.0)[i]
        geo.card(beam_png(a=int(118 * a)), X(u + 41), Z(134, -2.9), 6.2, 7.0, y=-2.9 - i * .01, glow=1.5, name='beam noink flat')
        geo.floor_card(patch_png(a=int(78 * a)), X(u + 104), D(272 + (i % 2) * 14), 4.4, 5.6, z=.006 + i * .001, glow=.9, name='sunpatch noink flat')
    geo.light('AREA', (X(530), -1.2, Z(70, -1.2)), 190, '#ffc878', 1.1, (math.radians(12), math.radians(-14), 0), 1.0)


# ================================================================================================= x 0..180: choir, piano, lockers
def parish(K):
    ins.coats(K, 23, 134, 1.0, things=('jacket', 'scarf', 'bag'), n=3, label='CHOIR', free=1)
    g = G('robes')
    for u, c, t in ((12, '#7a2438', '#f0e6d0'), (33, '#2a4a8a', '#e8c040')):       # a choir robe and a boxing robe, one peg apart
        x = X(u)
        m, w = cloth(c, shade(c, .12), .10), cloth(t)
        g.sheet(lambda a, b, x=x: (x + (a - .5) * (.20 + .34 * b ** .7), -.10 - .05 * math.sin(a * 15) * b, Z(136) - .10 - 1.02 * b), 16, 6, m)
        g.slab([(x - .09, Z(136) - .10), (x, Z(136) - .32), (x + .09, Z(136) - .10)], -.17, -.15, w)
    g.build()
    ins.piano(K, 66, None, '#6a3a26', name='metronome')
    sf.chalkboard(K, 62, 112, 116, 148, rows=('THIS WEEK', 'MON > BOXING', 'WED > DANCE', 'THU > LADDER', 'FRI > SOUP'))
    # the hymn board
    P = sheet_png((('HYMNS', RYE, 34, 6, '#ffd98a'), ('14', BEBAS, 46, 46, '#f4ecd8'), ('203', BEBAS, 46, 92, '#f4ecd8'), ('ROUNDS', RYE, 28, 146, '#ffd98a'), ('3', BEBAS, 46, 178, '#ff8a6a')), '#4a2a20', 110, 230, '#8a5a34')
    put(P, 47, 131, .50, 1.05, .05)


def lockers(K):
    gone = K.state == 'eli_gone_a'
    with own(K, 11):
        sf.lockers(K, 124, 172, None, 1.78, '#4f7f86', open_=3, stickers=('N.V.', 'ELI', 'KIKI', '7'))
    with own(K, 12):
        x = X(134)
        if gone:                                                # his gloves are in use again: a note, and a drawing in the poster's place
            put(sheet_png((('BACK ON', MARK, 38, 6, '#1c2456'), ('MONDAYS', MARK, 38, 46, '#1c2456'), ('- ELI', MARK, 34, 88, '#c8302e')), '#fff6da', 150, 130), 134, 132, .46, .40, .03, .05)
        else:
            put(art2d.poster('missing'), 134, 129, .56, .78, .03, .02, .15)
            g = G('gloves of eli')
            for s in (-1, 1):
                g.wire((X(149), -.03, Z(121)), (X(149) + s * .07, -.10, Z(130)), .02, .008, cloth('#efe6d0'))
                g.ball(X(149) + s * .08, -.12, Z(134), .085, leather('#3a6ab0'), 14, rz=.11)
                g.box(X(149) + s * .08 - .05, X(149) + s * .08 + .05, -.16, -.08, Z(131), Z(128.6), cloth('#efe6d0'))
            g.ball(X(149), -.03, Z(121), .02, brass(), 8)
            g.build()
    sf.hoop(K, 164, 104, stuck=False)


# ================================================================================================= x 180..440: mirror, ladder, champions, hatch
LADDER = (('9', 'MAE', '#ffe9b0'), ('8', 'BRICK & TULLY', '#f0ece0'), ('7', 'THE TWINS', '#f0ece0'), ('6', 'BIG JUNE', '#f0ece0'), ('5', 'FATHER PAUL', '#f0ece0'), ('4', 'MOUSE', '#f0ece0'), ('3', 'THE BAKER', '#f0ece0'), ('2', 'YOU?', '#ff9a7a'), ('1', 'HEAVY BAG', '#f0ece0'))


def corner(K):
    sf.mirror(K, 180, 220, 117, 160, words='')
    put(sheet_png((('NICO:', MARK, 40, 4, '#fff6e8'), ('RIGHT', MARK, 40, 50, '#fff6e8'), ('HAND UP!', MARK, 40, 96, '#fff6e8')), (0, 0, 0, 0), 200, 150), 199, 142, .98, .74, .09, .04, .5, 'soap noink flat')
    g = G('lost and found')
    x = X(200)
    g.box(x - .42, x + .42, -.46, -.06, 0, .46, wood('#b08a58', .5, .7))
    g.box(x - .38, x + .38, -.42, -.10, .44, .465, flat('#1c1418'))
    g.ball(x - .20, -.28, .50, .12, leather('#a83028'), 14)
    g.lathe([(.05, 0), (.055, .22), (.075, .30), (0, .30)], x + .16, -.26, .42, cloth('#e8e0d0', '#3a6ab0', .05), 12)
    g.rbox(x + .30, -.3, .44, .10, .24, .10, .3, leather('#2a2430'))
    g.build()
    put(sheet_png((('LOST & FOUND', BEBAS, 44, 4, '#c8302e'), ('1 SHOE, 1 TOOTH', BEBAS, 32, 50, '#2a2433')), '#f4ecd8', 200, 88), 200, 189, .70, .31, .475, -.02)
    put(ladder_png(LADDER), 240, 139, 1.10, 1.50, .10)
    ins.radiator(K, 240, 1.2, .74)
    sf.glove_line(K, 224, 258, 166, name='gloves')


def champions(K):
    sf.trophy_shelf(K, 262, 326, 133, belt=True, who='benny')
    sf.medicine_balls(K, 292, ropes=False)
    # the frame that hangs with its face to the wall
    put(back_of_frame(), 333, 131, .40, .50, .05, -.04, .1)
    put(sheet_png((('V. ROOK', BEBAS, 46, 4, '#3a2418'), ('JUNIOR CHAMPION 1971', BEBAS, 30, 52, '#3a2418')), '#d8a848', 170, 88), 332, 146, .58, .28, .05)


def hatch(K):
    put(sheet_png((('SOUP', SLAB, 46, 4, '#c8302e'), ('FRIDAYS 6 PM', BEBAS, 34, 58, '#2a2433'), ('FIGHTERS LAST', BEBAS, 34, 92, '#2a2433')), '#f4ecd8', 190, 136, '#2f5a4c'), 402, 170, .66, .46, .06)
    put(sheet_png((('1 BELL: ROUND', BEBAS, 40, 8, '#2a2433'), ('3 BELLS: SOUP', BEBAS, 40, 54, '#c8302e')), '#fff2c0', 220, 104), 370, 170, .62, .30, .06, -.03)


# ================================================================================================= x 440..640: the ring
def ringside(K):
    sf.ring(K, 446, 632, 219, words='BELLWETHER YOUTH CLUB', apron='#28508a')
    sf.banner(K, 452, 630, 121, 'NOBODY FIGHTS ALONE', h=.62, bg='#c23a30', fg='#fff2d0', name='banner')
    sf.ring_bell(K, 440, 134)


def upstairs(K):
    """eleven years in the truss: the ball, its note, its tenant"""
    d, u, y = -1.1, 310, 24
    g = G('stuck ball')
    c = (X(u), d, Z(y, d) + .22)
    g.ball(c[0], c[1], c[2], .19, paint('#e07a30', .6, .2, .5), 20)
    for a in (0, 1.05, 2.1):
        g.tube([(c[0] + .193 * math.cos(t) * math.cos(a), c[1] + .193 * math.cos(t) * math.sin(a), c[2] + .193 * math.sin(t)) for t in [k * math.pi / 10 for k in range(21)]], .007, flat('#2a1a18'), 5)
    for k in range(26):                                     # the tenant's housekeeping
        a = K.rng.uniform(0, 6.28)
        g.tube([(c[0] + .30 + .16 * math.cos(a), d + .1 * math.sin(a), Z(y, d) + .08), (c[0] + .30 + .16 * math.cos(a + 1.3), d + .1 * math.sin(a + 1.3), Z(y, d) + .13)], .010, wood('#a8844c'), 4)
    g.build()
    q = G('tenant')
    q.ball(c[0] + .30, d, Z(y, d) + .22, .085, flat('#8a90a4', .8), 14, rz=.075)
    q.ball(c[0] + .385, d - .02, Z(y, d) + .31, .05, flat('#6a7a90', .8), 12)
    q.slab([(c[0] + .43, Z(y, d) + .30), (c[0] + .47, Z(y, d) + .305), (c[0] + .43, Z(y, d) + .325)], d - .03, d - .01, flat('#e0a030'))
    q.build()
    with grab() as o:
        G_ = G('strings')
        for s in (-1, 1):
            G_.tube([(X(u) + s * .36, d - .02, Z(y, d)), (X(u) + s * .36, d - .02, Z(y + 9, d))], .008, flat('#e8dcc0'), 4)
        G_.build()
        P = sheet_png((('ELEVEN YEARS.', MARK, 36, 8, '#2a2433'), ('IT LIVES HERE NOW.', MARK, 30, 54, '#c8302e'), ('- B.', MARK, 30, 92, '#2a2433')), '#fff2c0', 260, 134)
        geo.card(P, X(u), Z(y + 16, d), 1.2, .62, y=d - .03, glow=.25, name='card')
    K.sprite('note', 'sway', u, y, o, amp=1.6, speed=.35)


def lamps(K):
    ins.clock(K, 466, 92, .27, time=(5, 48), style='school', name='clock')
    ins.pennant(K, 15, 34, 92, 'PARISH|CHOIR|SECOND|1961', '#2a4a7a', w=.92)
    ins.pennant(K, 616, 34, 92, 'CITY|CHAMPIONS|1954', '#a8342e', w=.98, name='pennant')
    ins.pendant(K, 154, 64, c='#2f5a4c', power=70, name=None)
    ins.pendant(K, 310, 74, c='#2f5a4c', power=80)
    ins.pendant(K, 466, 66, c='#2f5a4c', power=80, name='lamp3')


def grow(g, u, d, k):
    """a foreground piece is nearer than the room: k times as large, its foot stays where it is"""
    g.v[:] = [(X(u) + (p[0] - X(u)) * k, d + (p[1] - d) * k, p[2] * k) for p in g.v]


def front(K):
    d = D(392)
    with grab() as o:                                       # a heavy bag that somebody has pulled up out of the way
        g = G('fg bag')
        x, z = X(452), Z(36, d)
        g.lathe([(0, 0), (.24, .02), (.27, .10), (.27, 1.3), (0, 1.32)], x, d, z, leather('#7a2a24'), 26)
        g.lathe([(.274, .32), (.274, .44)], x, d, z, paint('#c8c0b0'), 26)
        g.build()
    K.front('bag', [(452, 36)], o, parallax=1.18, soft=.5)
    with grab() as o:                                       # the first row: two chairs with a towel over them
        g = G('fg chairs')
        for k, u in enumerate((560, 586)):
            x = X(u)
            for s in (-.2, .2):
                g.tube([(x + s, d, 0), (x + s * .95, d - .02, .92)], .022, steel(), 8)
            g.box(x - .22, x + .22, d - .04, d + .0, .56, .88, wood('#8a5a34'))
            g.box(x - .22, x + .22, d + .02, d + .42, .42, .46, wood('#8a5a34'))
        g.sheet(lambda a, b: (X(560) + (a - .5) * .34, d - .06 - .01 * math.sin(a * 9), .93 - .42 * b), 8, 4, cloth('#e8e0d0', '#a83a34', .1))
        grow(g, 573, d, 1.65)
        g.build()
    K.front('chairs', [(573, 398)], o, parallax=1.2, soft=.4)


@art2d.cached
def letter_png(w=240, h=310):
    """a brother's hand: he pressed so hard that one could read it from the back"""
    im = Image.new('RGB', (w, h), '#f8efd8')
    d, r = ImageDraw.Draw(im), random.Random(3)
    d.text((22, 12), 'BEN,', font=art2d.font(MARK, 50), fill='#22305e')
    for k in range(7):                                                                  # small words are texture
        y, x = 86 + k * 21, 22
        while x < (214 if k < 6 else 120):
            n = r.randint(12, 34)
            d.line([(x + q * n / 5, y + r.uniform(-3.4, 3.4)) for q in range(6)], fill='#2c3a6a', width=5)
            x += n + 9
    d.text((214, 266), 'SAM', font=art2d.font(MARK, 60), fill='#22305e', anchor='rm')
    for q in (h // 3, 2 * h // 3):                                                       # twice folded, for a long time
        d.line((0, q, w, q), fill='#dcc8a0', width=4)
    return im


@art2d.cached
def thumb_png(w=80, h=96):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((6, 6, w - 6, h - 6), fill=(255, 255, 255, 120))
    for k in range(5):
        d.ellipse((10 + k * 6, 10 + k * 8, w - 10 - k * 6, h - 10 - k * 6), outline=(255, 255, 255, 255), width=4)
    return im


def sam_letter(K):
    """hung beside the banner by a man with chalk on his thumb. Nobody straightens it"""
    x, z, w, h, a = X(440.5), Z(113, -.2), X(12.2), 16. / 26.63, math.radians(3.4)
    g = G('thin frame')
    ins._frame(g, x, z, w, h, wood('#3a2218', .35, .2, .2), -.20, .040, a, .05)
    g.rod((x, -.05, z + h / 2 + .12), (x, -.24, z + h / 2 + .13), .014, steel(), 6)
    for s in (-1, 1):
        g.rod((x, -.23, z + h / 2 + .125), (x + s * w * .36 - a * h / 2, -.23, z + h / 2 + .03 + s * a * w * .36), .007, flat('#3a2a20'), 4)
    g.build()
    geo.card(letter_png(), x, z, w + .01, h + .01, y=-.216, rot=a, glow=.24, rough=.5, name='letter sharp')
    geo.card(thumb_png(), x + .06, z - h / 2 + .015, .105, .13, y=-.256, rot=.5, glow=.5, name='thumb noink')


def build(K):
    shell(K)
    sunshine(K)
    parish(K)
    lockers(K)
    with own(K, 21):
        corner(K)
        champions(K)
        hatch(K)
        ringside(K)
        upstairs(K)
        lamps(K)
        front(K)
    if K.state == 'sam_letter':
        with aside(71):
            sam_letter(K)
    K.glow(386, 142, 40, '#ffc070', .16)
    K.glow(545, 160, 70, '#ffcf80', .14, rim=.5)
    K.glow(300, 280, 80, '#ffd090', .08, rim=.4)
    for u in (120, 300, 560):
        K.add_ambient('dust_motes', u, 150, w=130, h=150, rate=1.6)
    K.add_life('train', y=87, file='../_life/train2_el.webp', density=3, interval=[18, 38], parallax=.92, scale=.62)       # past all four windows, its wheels behind the parapet
