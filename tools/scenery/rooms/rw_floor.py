"""Rook's Floor: an arena under a crane. Two steel columns and a yellow girder frame one gray banner like a stage; under it a chess board
as wide as a house is worn into the floor paint, and one lamp hangs over the middle of it as over a ring. Everything else keeps its distance.

Light: night. Four cold shafts of moon slant from the high windows, all from the left; one hard greenish lamp stands over the board; the only
warm thing in the hall is the desk lamp in Rook's glass box on stilts.

Stories, from left to right
* TIMES ANYBODY HAS SAID NO: 0. Under it Eli's posters, one of them struck out in red.
* A piece of the old gym wall the rollers went round: how tall NICO, ELI, TESS and PEG were, a line for every year, and at Nico's last one CHIN STILL TOO HIGH.
* Crates to three heights, all for UPTOWN: MARBLE (REAL), MARBLE (NOT), VIEW, 1 PC., and a small one that holds THANK-YOU NOTES, UNUSED.
* CHIN DOWN. HANDS UP. in old gym paint under the banner; Greyline has rolled gray over it and it came back. Below hang the children's gloves
  of the junior league, a name on every pair. The peg of ROOK, V. is there too: also a child's size.
* The rack of steel pipes has one slot empty. Beside it a coat hanger that waits for a gray coat.
* Rook's box: on the arm of his lamp, where others clip a bill, a photograph of Kettle Street. Under the box he plays chess against himself:
  one castle left on his side, all the pawns on the other.
* The harbor gate is chained. When Rook has fallen, red and blue light comes through the gap (gate_light); after Act IV the morning (gate_day)."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from district import warehouse
from kit import art2d
from kit import street as st
from kit import works as wk
from kit.arch import *
from scn import geo, rig
from scn.all import *
from scn.shade import Sh, cached

FOOT = 214.
PREVIEW = ['nico', 'grays_heavy', 'rook', 'grays_brawler', 'mara']
STATES = dict(
    gate_light=dict(region=(912, 1076, 40, 330), requires='boss_rook & !act4_done'),        # Price and Ines are outside
    gate_day=dict(region=(912, 1076, 40, 330), requires='act4_done'),               # nobody outside but the morning
    eli_gone_a=dict(region=(94, 157, 142, 196), requires='boss_rook'),              # Eli is home: only tape is left
)
LAYERS = []
LOOK = dict(exposure=1.20, white=5.6, sat=1.08, contrast=1.13, lift='#050c12', gain='#f4fffa', shadow_tint='#123e50', light_tint='#e4ffd8', tint=.13, bloom=.60, bloom_at=1.1, ink='#070f14',
            haze=.30, haze_color='#2c5058', haze_from=1., haze_to=9.)
META = dict(warehouse.META, cast_shadow=dict(dir=[0., .2], alpha=.12), rim=dict(color='#ccffe8', dir=[-.1, 1.], strength=.46), clouds=None, ambient='#d4ece8',
            grade=dict(lift='#070e12', gain='#f0fff6', saturation=1., contrast=1.05, vignette=.26))
LIGHTMAP = dict(level=.86, floor=.56, tint=(.97, 1.02, 1.0))
SLAB, CAPS, HAND = 'AlfaSlabOne-Regular.ttf', 'BebasNeue-Regular.ttf', 'PermanentMarker-Regular.ttf'
INK, RED, SLATE = '#1c1f24', '#b8322a', '#56616a'
MOON, WARM = '#b4dcea', '#ffc27a'
BANNER = (398, 722, 65, 138)
BOX = (786, 894)                                                                    # Rook's glass box
GATE = (928, 1062)


class own:
    """a part with its own dice, so that a story state cannot shift what is built after it"""
    def __init__(s, K, seed):
        s.K, s.seed = K, seed

    def __enter__(s):
        s.old, s.K.rng = s.K.rng, random.Random(s.seed)
        return s.K.rng

    def __exit__(s, *a):
        s.K.rng = s.old


def light(K):
    wk.hall_light(K, '#4c7480', '#3a5a60', '#1e2e30', .72, '#a8d4e0', .8, (.5, .9, -1.2))
    geo.light('AREA', (X(560), D(300), 7.5), 560, '#eafff0', 16., (0, 0, 0), 6.)       # enough for faces everywhere
    o = geo.light('SPOT', (X(560), D(290), 9.5), 7600, '#efffd8', .5, spot=60)         # the ring lamp
    o.data.spot_blend = .7
    o = geo.light('SPOT', (X(560), -3.4, 7.2), 900, '#e6ffe0', .4, spot=86)            # and what it does to the banner
    geo.aim(o, (X(560), 0, Z(104)))


# ================================================================================================= pictures
@art2d.cached
def note(rows, bg='#f0ead8', w=200, h=140, border=None):
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=max(3, w // 60))
    for t, f, s, y, c in rows:
        d.text((w / 2, y), t, font=art2d.fit(d, t, f, w - 24, s), fill=c, anchor='mm')
    return im


@art2d.cached
def bannerpic(w=1640, h=370):
    """gray cloth, three towers, the name, and a promise nobody asked for"""
    im = Image.new('RGBA', (w, h), '#4a5964')
    d, r = ImageDraw.Draw(im), random.Random(4)
    for i in range(40):                                                             # weather
        x = r.uniform(0, w)
        d.line((x, 0, x + r.uniform(-30, 30), h), fill=(66 + r.randrange(16), 82 + r.randrange(14), 92 + r.randrange(14), 90), width=r.randrange(6, 40))
    im = im.filter(ImageFilter.GaussianBlur(6))
    d = ImageDraw.Draw(im)
    c = '#eef2ec'
    d.rectangle((14, 14, w - 15, h - 15), outline=c, width=7)
    for x, y in ((96, 176), (150, 122), (204, 66)):
        d.rectangle((x, y, x + 40, 248), fill=c)
    f = art2d.fit(d, 'GREYLINE', SLAB, w - 420, 230)
    d.text((300, 152), 'GREYLINE', font=f, fill=c, anchor='lm')
    d.text((w / 2, 300), 'BUILDING A BETTER BELLWETHER', font=art2d.fit(d, 'BUILDING A BETTER BELLWETHER', CAPS, w - 260, 88), fill='#c6d2d0', anchor='mm')
    return im


@art2d.cached
def oldpaint(w=1200, h=110):
    """what stood on this wall when it was a gym, under gray paint from a roller, and back again"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d, r = ImageDraw.Draw(im), random.Random(7)
    d.text((w / 2, h / 2), 'CHIN DOWN.  HANDS UP.', font=art2d.fit(d, 'CHIN DOWN.  HANDS UP.', CAPS, w - 40, 104), fill=(222, 206, 160, 225), anchor='mm')
    g = Image.new('L', (w, h), 255)
    q = ImageDraw.Draw(g)
    for i in range(16):
        x = r.uniform(0, w)
        q.line((x, 0, x + r.uniform(-20, 20), h), fill=r.choice((130, 160, 190)), width=r.randrange(18, 60))
    g = g.filter(ImageFilter.GaussianBlur(3))
    a = im.getchannel('A')
    from PIL import ImageChops
    im.putalpha(ImageChops.multiply(a, g))
    return im


@art2d.cached
def struck(src, w=200, h=280):
    im = Image.open(src).convert('RGBA').resize((w, h))
    d = ImageDraw.Draw(im)
    for a, b in (((18, 30), (184, 252)), ((182, 24), (20, 256))):
        d.line((a, b), fill='#c02a24', width=17)
    return im


@art2d.cached
def marks(k=12):
    """how tall the junior league was, a line for every year, in the hand of somebody who rules his lines first. The rollers that painted the hall gray went
    round it: somebody stood in front. 48 by 78 units; the lines are where heads were, the wall ends 214 units down"""
    w, h, r = 48 * k, 78 * k, random.Random(4)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((14, 14, w - 15, h - 12), fill=(208, 200, 160, 255))
    for _ in range(26):                                                             # where the roller stopped, and where it did not quite
        x = r.uniform(0, w)
        d.line((x, 8, x + r.uniform(20, 90), 8), fill=(208, 200, 160, 255), width=14)
    for _ in range(30):
        y, a = r.uniform(20, h - 20), r.uniform(10, 30)
        s = r.random() < .5
        d.rectangle((14, y, 14 + a * .6, y + a * 2) if s else (w - 15 - a * .6, y, w - 14, y + a * 2), fill=(0, 0, 0, 0))
    ink, red, Y = '#0a0f12', '#a00c08', lambda y: (y - 133.) * k                      # darker than they look: the light of the window lies over them
    d.line((40, Y(210), 40, Y(163)), fill=ink, width=5)                             # feet, for the doubters
    for f in (1, 2, 3, 4, 5, 6):
        y = 214 - f * .3048 * 26.63
        if y > 164:
            d.line((40, Y(y), 66, Y(y)), fill=ink, width=5)
            d.text((72, Y(y)), str(f), font=art2d.font(CAPS, 30), fill=ink, anchor='lm')
    rows = (('NICO', 80, (182.4, 180.2, 177.8, 175.2, 172.5, 170., 167.)), ('ELI', 82, (183, 180.8, 178.5, 176, 173.4)), ('TESS', 79, (181.2, 178.8, 176.3, 173.8, 171.8)),
            ('PEG', 77, (178.6, 176, 173.4, 171.1, 169.2)))
    for i, (n, first, ys) in enumerate(rows):
        x = 146 + i * 113
        d.line((x, Y(200), x, Y(ys[-1])), fill='#54564c', width=3)
        d.text((x, Y(204.4)), n, font=art2d.font(CAPS, 68), fill=ink, anchor='mm')
        for j, y in enumerate(ys):
            last = i == 0 and j == len(ys) - 1
            d.line((x - 42, Y(y), x + 12, Y(y)), fill=red if last else ink, width=12 if last else 7)
            d.text((x + 17, Y(y) + 1), "'%d" % (first + j), font=art2d.font(CAPS, 29), fill=red if last else ink, anchor='lm')
    for t, y in (('CHIN STILL', 140.4), ('TOO HIGH', 150.2)):
        d.text((w / 2 + 14, Y(y)), t, font=art2d.fit(d, t, CAPS, w - 70, 124), fill=red, anchor='mm')
    d.line((88, Y(156), 88, Y(167), 106, Y(167)), fill=red, width=9)
    return im


@art2d.cached
def tapes(w=220, h=300):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((14, 14, 206, 286), fill=(126, 143, 146, 255))
    for x, y in ((22, 22), (198, 22), (22, 278), (198, 278)):
        d.polygon([(x - 18, y - 6), (x + 14, y - 16), (x + 18, y + 4), (x - 14, y + 14)], fill=(226, 214, 168, 220))
    return im


@art2d.cached
def kettle(w=360, h=250):
    """a photograph of Kettle Street on a summer evening, taken by somebody who lived there"""
    im = Image.new('RGBA', (w, h), '#f4eedc')
    p = Image.new('RGB', (w - 28, h - 28), '#f0a860')
    d, r = ImageDraw.Draw(p), random.Random(2)
    for y in range(110):
        d.line((0, y, w, y), fill=(246 - y // 3, 178 - y // 4, 104 + y // 3))
    x = -8
    for i, (ww, top, c) in enumerate(((58, 62, '#8a4438'), (52, 78, '#a85a44'), (56, 70, '#74404a'), (96, 104, '#c23a30'), (64, 86, '#b07a50'), (50, 74, '#6a4a5a'))):
        d.rectangle((x, top, x + ww, 180), fill=c)
        for q in range(max(1, ww // 24)):
            d.rectangle((x + 8 + q * 23, top + 14, x + 19 + q * 23, top + 32), fill='#ffdc88')
        if i == 3:
            d.rectangle((x + 6, 128, x + ww - 6, 160), fill='#ffe6a4'), d.rectangle((x + 14, 84, x + ww - 14, 100), fill='#f8ecd0')
        x += ww
    d.rectangle((0, 178, w, h), fill='#6a4a54')
    d.line((0, 196, w, 192), fill='#f0b070', width=6)
    im.paste(p, (14, 14))
    return im


def hang(path, u, y, w, h, d=-.02, rot=0., name='card sharp', **k):
    return card(path, X(u), Z(y, d), w, h, y=d, rot=rot, name=name, **k)


@cached
def worn(c='#8a948c', a=.3, scale=1.1):
    """floor paint of long ago: only where nobody walks much is there anything left of it"""
    s = Sh('worn')
    p = s.pos()
    n = s.smooth(s.noise(p, scale, 5., .62), .36, .62)
    d, t, m = s.n('ShaderNodeBsdfDiffuse', {'Color': lin(c)}), s.n('ShaderNodeBsdfTransparent'), s.n('ShaderNodeMixShader')
    s.set(m.inputs[0], s.mul(n, a))
    for i, q in ((1, t), (2, d)):
        s.t.links.new(q.outputs[0], m.inputs[i])
    s.t.links.new(m.outputs[0], s.out.inputs[0])
    return s.m


# ================================================================================================= the hall
def hall(K):
    f = Face(-60, 1180, -64, concrete('#6a7a7c', .85, 2.4, .35), trim=stone('#7c8a8a'), name='hall wall')
    x0, x1, z0, z1 = f.hole(3, 37, 157)                                             # back to the office
    g = f.g
    fr = wk.struct('#33443f', .3)
    for a, b in ((x0 - .11, x0), (x1, x1 + .11)):
        g.box(a, b, -.05, .24, 0, z1, fr)
    g.box(x0 - .14, x1 + .14, -.07, .24, z1, z1 + .12, fr)
    v = G('office view')
    v.box(x0 - .4, x1 + .6, .24, 3.2, -.05, .012, concrete('#7c8676', .5, 0))
    v.box(x0 - .4, x1 + 1.2, 3.2, 3.25, 0, z1 + .6, roomwall('#7d8c74', '#c8f0c0', .55, 0, 3.))
    v.box(x0 - .45, x0 - .4, .24, 3.2, 0, z1 + .6, flat('#5c6a58')), v.box(x1 + .6, x1 + .65, .24, 3.2, 0, z1 + .6, flat('#5c6a58'))
    v.box(x1 - .55, x1 + .2, 2.5, 3.0, 0, 1.18, paint('#3d6350', .4, .3, .4))         # the corner of the safe
    v.build()
    geo.light('AREA', ((x0 + x1) / 2, 1.6, z1 + .3), 60, '#d8ffd0', 1.0, (0, 0, 0))
    gx0, gx1, _, gz = f.hole(GATE[0], GATE[1], 116)
    f.done()
    g = G('hall steel')
    for u, no in ((48, 'A'), (218, 'B'), (388, 'C'), (732, 'D'), (910, 'E'), (1092, 'F')):
        wk.column(g, u, -40, 'plate', no=no, color='#4a6064', w=.46 if u not in (388, 732) else .58)
    wk.truss(g, -20, 1140, -30, 1.15, -.5, color='#3c5054')
    g.box(X(-20), X(1140), -.06, 0, Z(40), Z(34), wk.struct('#3c5054', .4))
    for u in (133, 303, 817, 1000):
        wk.skylight(K, g, u - 40, u + 40, 44, 92, lit=MOON, e=1.55, power=420, shaft=.16, angle=-20, rows=3, broken=.04, bake=.14)
    wk.tannoy(g, 388, 60, -.38, 1, 30, 12, k=.9)
    g.build()
    # the signs of the building
    hang(note((('OFFICE', CAPS, 64, 38, '#f0ead4'),), '#33443f', 240, 74), 20, 145, 1.05, .32, -.03)


def crane(K):
    wk.crane(K, 'crane', -70, 1190, 8, trolley=340, hook_y=104, swl='10 T', d=-2.2, pendant=False, lamp=True)
    g = G('lamps')
    wk.highbay(g, 560, 50, d=-2.0, drop=1.4, power=0, color='#e8ffdc', r=.40)
    wk.highbay(g, 910, 54, d=-1.5, drop=1.2, power=180, color='#dcffe0', r=.28)
    g.lathe([(0, -.03), (.30, -.03), (.30, .01)], X(560), -2.0, Z(50, -2.0), emit('#f0ffdc', 9, 3.4), 24)
    g.build()
    with grab() as o:
        g = G('tired lamp')
        wk.highbay(g, 218, 54, d=-1.5, drop=1.2, power=180, color='#dcffe0', r=.28)
        g.build()
    K.flicker('tired', (167, 290, 36, 236), o, 'buzz', every=[5, 14])
    K.glow(218, 60, 46, '#dcffe4', .12, link='tired')
    K.glow(560, 60, 80, '#e6ffdc', .20)
    K.glow(910, 60, 46, '#dcffe4', .12)
    K.glow(560, 250, 150, '#e6ffdc', .08)
    wk.chain(K, 'chains', 180, -20, 100, n=2, d=-.6, end='hook')
    wk.chain(K, 'chain_b', 748, -20, 92, n=1, d=-.6, end='ring', speed=.6)


def company(K):
    """the banner: whole, readable, one corner loose"""
    u0, u1, y0, y1 = BANNER
    x0, x1, z1, z0, d = X(u0), X(u1), Z(y0, -.14), Z(y1, -.14), -.14
    w, h = x1 - x0, z1 - z0

    def f(t=0.):
        def q(a, v):
            loose = max(0., (a - .86) / .14) ** 1.6 * max(0., 1 - v * 1.35)          # the lower right corner has lost its rope
            return (x0 + w * a - .34 * loose, d - .05 * (.5 + .5 * math.sin(a * 21 + v * 1.4)) * (.3 + .7 * (1 - v)) - loose * (.42 + .10 * math.sin(t)),
                    z0 + h * v - .03 * h * math.sin(a * math.pi * 7) ** 2 * v + loose * (.34 + .05 * math.sin(t + .7)))
        return q
    N, sets = 8, []
    for i in range(N):
        with grab() as o:
            wk._clothcard(bannerpic(), f(i * math.tau / N), 70, 10, 'banner sharp noink')
        sets.append(o)

    def pose(i):
        for j, q in enumerate(sets):
            for o in q:
                o.hide_render = j != i
    pose(0)
    K.anim('banner', (660, 730, 96, 146), N, 5, pose, wait=[1.5, 5])
    g = G('banner ropes')
    rp = wk.rope_()
    g.rod((x0 - .1, -.10, z1 + .10), (x1 + .1, -.10, z1 + .10), .03, steel(), 8)
    for i in range(9):
        a = x0 + .1 + (w - .2) * i / 8
        g.tube([(a - .05, -.15, z1 - .05), (a, -.10, z1 + .14), (a + .05, -.15, z1 - .05)], .012, rp, 5)
    g.tube([(x0 + .05, -.16, z0 + .06), (x0 - .20, -.02, z0 - .26)], .012, rp, 5)
    g.tube([(x1 + .24, -.02, z0 - .26), (x1 + .23, -.06, z0 - .42), (x1 + .26, -.05, z0 - .70)], .012, rp, 5)
    g.build()


# ================================================================================================= the strip under the wall
def west(K):
    g = G('west board')
    wk.accident_board(g, 90, 121, 0, 1.45, head=('TIMES ANYBODY', 'HAS SAID NO'))
    wk.works_clock(g, 178, 118, .32, time=(11, 56), lit=.5)
    wk.buckets(g, 72, 166, 2)
    g.build()
    hang(marks(), 184, 172, 48 / 28, 78 / 26.63, -.012, 0., name='card noink sharp', rough=.95)       # NICO, ELI, TESS, PEG
    for i, (u, y, w, r_) in enumerate(((107, 170, .50, .04), (127, 167, .50, -.03), (147, 171, .50, .02))):
        if K.state == 'eli_gone_a':
            hang(tapes(), u, y, w * 1.1, .76, -.018, r_)
        else:
            hang(struck(art2d.poster('missing')) if i == 1 else art2d.poster('missing'), u, y, w, .70, -.018, r_, fade=.08)


def crates(K):
    """everything here goes uptown"""
    r = K.rng
    tones = ('#b07a42', '#8e5f34', '#c08a4c', '#94683c', '#a46a38')

    def box(g, x, z, w, h, d0, dp, words, c, small=''):
        m, e = wood(c, .55, .75, .7), wood(shade(c, -.10), .55, .75, .7)
        g.box(x, x + w, d0, d0 + dp, z, z + h, m)
        n = max(3, round(h / .24))
        for i in range(1, n):
            g.box(x + .06, x + w - .06, d0 - .004, d0, z + h * i / n - .006, z + h * i / n + .006, flat(shade(c, -.22)))
        for a, b, c0, c1 in ((x, x + .10, z, z + h), (x + w - .10, x + w, z, z + h)):
            g.box(a, b, d0 - .03, d0, c0, c1, e)
        for c0, c1 in ((z, z + .10), (z + h - .10, z + h)):
            g.box(x + .10, x + w - .10, d0 - .028, d0, c0, c1, e)
        for a in (x + .05, x + w - .05):
            for q in (z + .05, z + h - .05):
                g.lathe([(.014, -.036), (0, -.038)], a, d0, q, steel(), 6, 'y')
        for i, (t, hh, dz) in enumerate(words):
            text(t, x + w / 2, z + h / 2 + dz, hh, flat('#1e1a18' if i else '#2a1c14', .9), 'StardosStencil-Bold.ttf' if i == 0 else CAPS, y=d0 - .006, ext=.001, bev=0, name='text sharp', width=min(w - .30, len(t) * hh * .62))
    g = G('crates')
    d0, x = -.52, X(236)
    box(g, x, 0, 1.55, 1.25, d0, .5, (('UPTOWN', .30, .16), ('MARBLE (REAL)', .20, -.22)), tones[0])
    box(g, x + 1.62, 0, 1.30, 1.10, d0 + .05, .45, (('UPTOWN', .27, .14), ('MARBLE (NOT)', .19, -.20)), tones[1])
    box(g, x + 2.98, 0, 1.75, 1.30, d0 - .02, .5, (('UPTOWN', .32, .16), ('TUB, GOLD-ISH', .20, -.24)), tones[2])
    box(g, x + .30, 1.25, 1.10, .82, d0 + .06, .4, (('UPTOWN', .22, .12), ('VIEW, 1 PC.', .18, -.16)), tones[3])
    box(g, x + 1.70, 1.10, 1.95, 1.18, d0 + .04, .45, (('UPTOWN', .32, .16), ('CHANDELIER, SMUG', .19, -.20)), tones[4])
    box(g, x + 3.78, 1.30, .86, .58, d0 + .10, .35, (('UPTOWN', .16, .10), ('THANK-YOU NOTES', .13, -.09)), tones[0])
    box(g, x + 2.10, 2.28, 1.25, .80, d0 + .08, .4, (('UPTOWN', .24, .12), ('PIANO (LOUD)', .17, -.16)), tones[2])
    g.box(x + 2.02, x + 3.44, d0 + .04, d0 + .49, 2.60, 2.64, wk.struct('#3a4a4c', .2))   # strap of the last one
    g.build()


def gloves(K):
    """the junior league: a peg for everybody, and nobody has come to fetch them"""
    hang(oldpaint(), 548, 151, 8.4, .77, -.012, 0., rough=.95, fade=.18)
    y = 170
    g = G('glove rail')
    g.box(X(430), X(546), -.045, 0, Z(y) - .06, Z(y) + .06, wood('#6e4c30', .5, .6, .6))
    for i, (n, c) in enumerate((('NICO', '#a8362c'), ('ELI', '#a8362c'), ('PEG', '#3c6484'), ('BIG SAL', '#8a5a30'), ('ROOK, V.', '#7a2c28'))):
        u = 441 + i * 23.5
        x, z = X(u), Z(y)
        g.rod((x, -.04, z), (x, -.13, z + .02), .016, brass(), 6)
        hang(note(((n, HAND, 60, 32, INK),), '#e8dfc4', 190, 62), u, y - 6.5, .60, .20, -.02, (-.03, .02, .04, -.02, 0)[i])
        with grab() as o:
            q = G('pair')
            m = paint(c, .35, .35, .3)
            for sd, dz in ((-1, -.30), (1, -.36)):
                a = x + sd * .085
                q.tube([(x, -.12, z + .02), (a, -.12, z + dz + .10)], .008, flat('#e0d8c0'), 4)
                q.lathe([(0, -.02), (.052, -.02), (.056, .07), (.05, .10), (0, .10)], a, -.12, z + dz, flat('#d8d0b8'), 10)
                q.ball(a, -.12, z + dz - .10, .082, m, 12, rz=.105), q.ball(a - sd * .066, -.15, z + dz - .06, .036, m, 8, rz=.055)
            q.build()
        if i in (0, 4):
            K.sprite(f'gloves{i}', 'sway', u, y, o, amp=(2.6, 0, 0, 0, 1.6)[i], speed=.5 + .07 * i)
    g.build()


def rack(K):
    """steel pipes, seven slots, six pipes; a hanger for a gray coat"""
    g, x0, x1, m = G('pipe rack'), X(622), X(676), wk.struct('#5a4a3c', .5)
    for z, dd in ((.34, .30), (1.12, .22)):
        g.box(x0, x1, -dd - .02, -dd + .03, z - .04, z + .04, m), g.box(x0, x1, -.05, 0, z - .04, z + .04, m)
        for i in range(8):
            a = x0 + .04 + (x1 - x0 - .08) * i / 7
            g.box(a - .02, a + .02, -dd, 0, z - .035, z + .035, m)
    for a in (x0, x1 - .06):
        g.box(a, a + .06, -.34, -.28, 0, .38, m), g.box(a, a + .06, -.05, 0, 0, 1.2, m)
    g.box(x0, x1, -.36, 0, .04, .08, m)
    r = random.Random(6)
    for i in range(7):
        if i == 4:
            continue
        a, h = x0 + .16 + (x1 - x0 - .32) * i / 6, r.uniform(1.42, 1.78)
        g.tube([(a, -.24, .08), (a, -.12, h)], r.uniform(.026, .036), metal(('#9aa4a6', '#7e8688', '#a8b0ac')[i % 3], .30, .25, .4), 10)
        g.tube([(a, -.135, h - .20), (a, -.12, h - .02)], .042, cloth('#3a3630'), 9)          # grip tape
    g.build()
    hang(note((('RETURN AFTER USE', CAPS, 40, 30, '#f0ead4'),), '#7a3028', 250, 58), 649, 164, 1.30, .30, -.03, .01)
    g = G('coat hook')
    x, z = X(700), Z(150)
    g.box(x - .14, x + .14, -.03, 0, z - .07, z + .07, wood('#5a4030')), g.tube([(x, -.02, z), (x, -.13, z - .02), (x, -.15, z + .05)], .016, brass(), 6)
    g.build()
    with grab() as o:
        q = G('hanger')
        q.tube([(x, -.13, z + .02), (x + .03, -.13, z - .03), (x, -.13, z - .08)], .008, steel(), 5)
        q.tube([(x - .26, -.13, z - .22), (x, -.13, z - .08), (x + .26, -.13, z - .22)], .020, wood('#a87c4c'), 7), q.rod((x - .26, -.13, z - .23), (x + .26, -.13, z - .23), .012, wood('#a87c4c'), 6)
        q.build()
    K.sprite('hanger', 'sway', 700, 150, o, amp=3.4, speed=.6)


def glassbox(K):
    """his office on stilts: he likes to see who comes, and from where he will not be asked why he keeps that photograph"""
    g, (u0, u1), yf = G('glass box'), BOX, -.74
    x0, x1, z0, z1 = X(u0), X(u1), Z(161, yf), Z(104, yf)
    zs, zt, fr, m = z0 + .66, z1 - .16, wk.struct('#31424a', .35), paint('#4c6068', .5, .5, .6, under=wk.RUSTY)
    w = x1 - x0
    g.box(x0 - .05, x1 + .05, yf - .02, 0, z0 - .14, z0, fr), g.box(x0 - .06, x1 + .06, yf - .04, yf - .02, z0 - .14, z0 - .02, wk.hazard(pitch=.28))
    wk.skin(g, x0, x1, (yf, z0), (yf, zs), m, .20, .022, wk.TRAP)
    g.box(x0, x1, yf + .02, yf + .05, z0, zs, wk.liner()), g.box(x0 - .04, x1 + .04, yf - .05, yf + .08, zs, zs + .05, fr)
    for i in range(4):
        a = x0 + .03 + (w - .06) * i / 3
        g.box(a - .028, a + .028, yf - .02, yf + .03, zs, zt, fr)
    g.quad(x0, x1, zs + .05, zt, yf, glass('#e8f0e8', .07, .03, .06))
    g.box(x0 - .16, x1 + .16, yf - .22, 0, zt, zt + .06, fr), g.box(x0 - .12, x1 + .12, yf - .18, 0, zt + .06, z1, m)
    for a in (x0, x1):
        g.box(a - .02, a + .02, yf, 0, z0, zt, m)
    g.box(x0 + .02, x1 - .02, -.05, -.01, z0, zt, roomwall('#6e5a44', '#ffb860', 1.3, z0 + .1, zt + .2))
    # desk, lamp, photograph, telephone, chair
    dz = z0 + .74
    g.box(x0 + .5, x1 - .5, yf + .12, yf + .50, dz - .05, dz, wood('#6e4428', .5, .4, .5))
    lx = x0 + w * .60
    g.lathe([(.11, 0), (.10, .03), (0, .04)], lx, yf + .30, dz, brass(), 16)
    g.tube([(lx, yf + .30, dz), (lx - .10, yf + .30, dz + .42), (lx + .24, yf + .28, dz + .70)], .014, brass(), 6)
    g.lathe([(.15, -.10), (.11, .04), (.04, .08), (0, .08)], lx + .26, yf + .28, dz + .68, paint('#2f6a4c', .3, .2, .3), 18)
    g.ball(lx + .26, yf + .28, dz + .60, .045, emit('#fff0c0', 14, 4.), 10)
    g.box(lx - .26, lx - .20, yf + .24, yf + .26, dz + .50, dz + .56, steel())
    for a, z, c in ((x0 + .75, dz, '#1e2022'),):                                    # telephone
        g.prism([(yf + .16, z), (yf + .40, z), (yf + .36, z + .11), (yf + .24, z + .13)], a - .13, a + .13, flat(c, .3)), g.tube([(a - .17, yf + .28, z + .16), (a, yf + .28, z + .19), (a + .17, yf + .28, z + .16)], .03, flat(c, .3), 8)
    g.box(x0 + 1.15, x0 + 1.55, yf + .16, yf + .42, dz, dz + .04, flat('#e8dcc0')), g.rod((x0 + 1.2, yf + .2, dz + .05), (x0 + 1.46, yf + .22, dz + .05), .012, flat('#1a2430'), 5)
    c = x0 + w * .36
    g.slab([(c - .27, dz - .1), (c + .27, dz - .1), (c + .30, dz + .56), (c + .16, dz + .68), (c - .16, dz + .68), (c - .30, dz + .56)], -.20, -.10, cloth('#5a2a26'))
    g.box(x1 - .62, x1 - .10, -.09, -.05, dz + .12, dz + .72, flat('#a08058', .9))   # the plan of the harbour, small, and pins in it
    g.box(x1 - .58, x1 - .14, -.10, -.09, dz + .18, dz + .66, flat('#5a86a0', .9)), g.box(x1 - .58, x1 - .14, -.104, -.10, dz + .18, dz + .36, flat('#d8ccA0'.lower(), .9))
    for q in range(5):
        g.ball(x1 - .53 + q * .085, -.115, dz + .28 + .02 * (q % 2), .016, flat('#d8302a'), 6)
    # legs
    for x in (x0 + .12, x1 - .12):
        for yy in (yf + .08, -.10):
            g.box(x - .055, x + .055, yy - .055, yy + .055, .04, z0 - .14, fr), g.box(x - .13, x + .13, yy - .10, yy + .10, 0, .04, fr)
        g.box(x - .062, x + .062, yf + .018, yf + .03, .04, .8, wk.hazard(wear=.6))
        sd = 1 if x < (x0 + x1) / 2 else -1
        g.poly([(x, yf + .10, z0 - .70), (x + sd * .55, yf + .10, z0 - .16), (x + sd * .63, yf + .10, z0 - .16), (x, yf + .10, z0 - .80)][::sd], fr)
    wk.stair(g, u0 - 1, SY(z0, 0), side=-1, d=-.06, w=.60, slope=1.05, color='#46585c')
    g.build()
    card(kettle(), lx - .23, dz + .33,   .70, .50, y=yf + .22, rot=-.08, glow=.35, name='card sharp')
    with grab() as o:
        geo.light('POINT', (lx + .10, yf + .26, dz + .50), 95, WARM, .08)
        geo.light('AREA', ((x0 + x1) / 2, yf + .20, zt - .05), 60, WARM, 2.2, (0, 0, 0), .3)
    a = ((x0 + x1) / 2, yf - .3, z0 + .5)                                             # the box throws a little of it down on the floor
    geo.aim(geo.light('SPOT', a, 130, WARM, .5, spot=88), (X(842), D(250), 0))
    K.glow(842, 130, 62, WARM, .16)
    g = G('name plate')
    q = 1.15
    g.box((x0 + x1) / 2 - q / 2, (x0 + x1) / 2 + q / 2, yf - .20, yf - .185, zt + .02, z1 + .20, paint('#20282a', .5, .3, .3))
    g.build()
    text('V. ROOK', (x0 + x1) / 2, (zt + z1 + .22) / 2, .24, flat('#f0e4c4'), SLAB, y=yf - .204, ext=.002, bev=0, name='text sharp', width=.98)
    wk.beacon(K, 'alarm', 882, SY(z1, yf + .3), d=yf + .3, color='#ff3a28', mode='turn', power=20)


def chess(K):
    """under the box: he plays both sides, and one of them is always about to win"""
    g, x, y = G('chess table'), X(842), -.42
    w = wood('#5e4430', .5, .5, .5)
    g.box(x - .42, x + .42, y - .28, y + .28, .68, .72, w)
    for a in (-.36, .36):
        for b in (-.22, .22):
            g.box(x + a - .025, x + a + .025, y + b - .025, y + b + .025, 0, .68, w)
    a_, b_ = flat('#c8b48a', .5), flat('#4a3626', .5)
    for i in range(8):
        for j in range(8):
            g.quadz(x - .28 + i * .07, x - .21 + i * .07, y - .24 + j * .06, y - .18 + j * .06, .726, (a_, b_)[(i + j) % 2])
    P = [(.032, 0), (.017, .05), (.014, .095), (0, .10)]
    for i, j in ((0, 5), (1, 4), (2, 5), (3, 3), (4, 4), (5, 5), (6, 4), (7, 5)):
        c = flat('#e8dcc0', .4)
        u, v = x - .245 + i * .07, y - .21 + j * .06
        g.lathe(P, u, v, .727, c, 8), g.ball(u, v, .838, .028, c, 7)
    u, v = x + .035, y - .15                                                         # the one castle, larger than life
    k = flat('#7a1e1c', .3)
    g.lathe([(.062, 0), (.042, .06), (.038, .20), (.060, .22), (.060, .28), (.042, .28), (.042, .25), (0, .25)], u, v, .727, k, 12)
    for s, c in ((-.78, '#4a5c60'), (.78, '#6a4a3a')):                               # two stools; only one is worn
        g.lathe([(.17, .44), (.17, .49), (0, .50)], x + s, y, 0, paint(c, .5, .5, .5), 16)
        for q in range(3):
            t = q * math.tau / 3 + .4
            g.rod((x + s + .06 * math.cos(t), y + .06 * math.sin(t), .44), (x + s + .17 * math.cos(t), y + .15 * math.sin(t), 0), .014, steel(), 5)
    g.build()
    with grab() as o:
        q = G('under lamp')
        q.lathe([(.12, 0), (.05, .10), (0, .11)], x, y, 1.62, paint('#33443f', .4, .3, .4), 16), q.lathe([(0, -.004), (.10, -.004), (.10, .01)], x, y, 1.62, emit('#ffe6b0', 8, 2.6), 14)
        q.rod((x, y, 1.72), (x, y, 2.1), .006, rubber(), 4)
        q.build()
        geo.light('SPOT', (x, y, 1.58), 80, WARM, .05, None, spot=100)
    K.flicker('chesslamp', (800, 886, 160, 228), o, 'slow', every=[8, 20])


def gate(K):
    """the harbour gate: two sheets of steel, a chain, a gap one can look through with one eye"""
    on, day = K.state == 'gate_light', K.state == 'gate_day'
    x0, x1, h = X(GATE[0]), X(GATE[1]), Z(116)
    xm, gap = (x0 + x1) / 2, .15 if day else .05 if not on else .075
    g = G('gate')
    fr = wk.struct('#3c5054', .4)
    g.box(x0 - .16, x0, -.10, .22, 0, h + .18, fr), g.box(x1, x1 + .16, -.10, .22, 0, h + .18, fr), g.box(x0 - .16, x1 + .16, -.12, .22, h, h + .20, wk.hazard('#b89034', '#22282a', .4, .55, .7))
    col = '#5c6c62'
    for sd, a, b in ((-1, x0, xm - gap), (1, xm + gap, x1)):
        wk.skin(g, a, b, (.08, .04), (.08, h), wk.tin(col, .5, .7), .17, .035, wk.TRAP)
        for p, q, c, e in ((a, b, .04, .20), (a, b, h - .16, h), (a, a + .12, .04, h), (b - .12, b, .04, h), (a, b, 1.86, 1.98)):
            g.box(p, q, .02, .09, c, e, fr)
    wx0, wx1 = xm - gap - 1.45, xm - gap - .55                                        # the wicket
    g.box(wx0, wx1, -.01, .05, .10, 1.92, paint('#6a7a6a', .45, .5, .6, under=wk.RUSTY)), g.box(wx1 - .16, wx1 - .06, -.06, -.01, .98, 1.02, steel())
    for a, b, c, e in ((wx0 - .04, wx0, .06, 1.96), (wx1, wx1 + .04, .06, 1.96), (wx0, wx1, 1.92, 1.96)):
        g.box(a, b, -.025, .05, c, e, wk.hazard('#b89034', '#22282a', .3, .6, .6))
    g.box(x0, x1, .3, .34, 0, h, flat('#04080a'))
    for s in (-1, 1):                                                                # hasps and the chain
        g.ring(xm + s * (gap + .10), 0, 1.45, .05, .075, -.04, .02, steel(), 14)
    if day:                                                                          # unlocked, and nobody has come to shut it again
        a = xm - gap - .10
        wk.links(g, [(a, -.05, 1.44), (a + .01, -.07, 1.10), (a - .01, -.07, .62)], .05)
        g.box(a - .09, a + .07, -.13, -.05, .46, .62, brass()), g.ring(a + .05, 0, .66, .035, .055, -.10, -.07, steel(), 12)
    else:
        wk.links(g, [(xm - gap - .10, -.05, 1.44), (xm - .02, -.07, 1.30), (xm + gap + .10, -.05, 1.44)], .05)
        wk.links(g, [(xm - gap - .10, -.06, 1.40), (xm, -.08, 1.16), (xm + gap + .10, -.06, 1.40)], .05)
        g.box(xm - .08, xm + .08, -.13, -.05, 1.00, 1.16, brass())
    g.build()
    hang(note((('HARBOR GATE', CAPS, 50, 32, '#f0ead4'), ('KEEP SHUT.', SLAB, 40, 80, '#f0ead4'), ('KEEP QUIET.', SLAB, 40, 124, '#f0ead4')), '#4a5a54', 320, 156, '#f0ead4'), 1030, 142, 1.28, .62, -.02, .012)
    if day:                                                                          # sky, the far shore, the harbor, and a floor that has not seen the sun for years
        q = G('morning gap')
        for a, b, c, e in ((1.62, h, '#bfe2ec', 2.6), (1.10, 1.62, '#ffe6b4', 3.6), (.98, 1.10, '#7f9aa0', 1.4), (.30, .98, '#8cc4c8', 2.2), (0, .30, '#b8a484', 1.6)):
            q.quad(xm - gap, xm + gap, a, b, .27, emit(c, e, 1.25))
        q.quad(x0, x1, .0, .04, .26, emit('#ffdca4', 3, 1.3))
        q.build()
        geo.light('POINT', (xm, -.35, 1.5), 30, '#ffd8a0', .15)
        p = G('sliver noink flat')
        p.poly([(xm - .16, D(217), .006), (xm - 1.35, D(306), .006), (xm - .05, D(306), .006), (xm + .16, D(217), .006)], ray('#ffd898', .46))
        p.build()
        K.glow(995, 190, 64, '#ffd8a0', .14)
        return
    if not on:
        q = G('moon gap')
        q.quad(xm - gap, xm + gap, 0, h, .27, emit(MOON, .8, .55))
        q.build()
        return
    sets = []
    for i, (c, e, s) in enumerate((('#ff3222', '#ff5040', -.5), ('#3a70ff', '#5a90ff', .5))):
        with grab() as o:
            q = G('gap ' + c)
            q.quad(xm - gap, xm + gap, 0, h, .27, emit(e, 5, 1.5)), q.quad(x0, x1, .0, .04, .26, emit(e, 5, 1.4))
            q.build()
            l = geo.light('SPOT', (xm, -.15, 1.2), 170, c, .10, None, spot=60)
            geo.aim(l, (xm + s, D(270), 0))
            geo.light('POINT', (xm, -.35, 1.5), 34, c, .15)
            p = G('sliver noink flat')
            p.poly([(xm - .12, D(217), .006), (xm + s - .55, D(306), .006), (xm + s + .55, D(306), .006), (xm + .12, D(217), .006)], ray(c, .34))
            p.build()
        sets.append(o)

    def pose(i):
        for j, q in enumerate(sets):
            for o in q:
                o.hide_render = j != i
    pose(0)
    K.anim('patrol', (936, 1060, 74, 314), 2, 2.2, pose)
    K.glow(995, 190, 64, '#8a70ff', .20, flicker='slow')


@cached
def ray(c, a=.4):
    s = Sh('ray')
    e, t, m = s.n('ShaderNodeEmission', {'Color': lin(c), 'Strength': .7}), s.n('ShaderNodeBsdfTransparent'), s.n('ShaderNodeMixShader')
    p = s.xyz(s.pos())
    s.set(m.inputs[0], s.mul(s.smooth(p[1], D(308), D(216)), a))
    for i, q in ((1, t), (2, e)):
        s.t.links.new(q.outputs[0], m.inputs[i])
    s.t.links.new(m.outputs[0], s.out.inputs[0])
    s.m.cycles.emission_sampling = 'NONE'
    return s.m


# ================================================================================================= the ground
def ground(K):
    st.floor(K, wk.castfloor('#5e6c70', 4.6, 10.5, .35, .24, .35, .35), back=8.)
    g = G('chess board noink flat')                                                  # eight by eight, 1.6 m each: his name, painted by somebody with a sense of humour
    a, q = X(560) - 6.4, 1.6
    y0 = D(338)
    lt, dk, ln = worn('#a4b0a4', .18, .55), worn('#101a20', .27, .55), worn('#c0c4a8', .34, .9)
    for i in range(8):
        for j in range(8):
            g.quadz(a + i * q, a + (i + 1) * q, y0 + j * q, y0 + (j + 1) * q, .003, lt if (i + j) % 2 else dk)
    for p in ((a - .16, a - .06, y0 - .16, y0 + 8 * q + .16), (a + 8 * q + .06, a + 8 * q + .16, y0 - .16, y0 + 8 * q + .16), (a - .06, a + 8 * q + .06, y0 - .30, y0 - .10), (a - .06, a + 8 * q + .06, y0 + 8 * q + .06, y0 + 8 * q + .20)):
        g.quadz(p[0], p[1], p[2], p[3], .0035, ln)
    g.build()
    g = G('bay corners noink flat')                                                  # where the crane may put things down
    y = worn('#c8a040', .6, .8)
    for u, s in ((128, 1), (992, -1)):
        for v, t in ((240, -1), (334, 1)):
            x, d = X(u), D(v)
            g.quadz(min(x, x + s * 1.5), max(x, x + s * 1.5), d - .16, d + .16, .003, y)
            g.quadz(min(x, x + s * .10), max(x, x + s * .10), min(d, d + t * 2.6), max(d, d + t * 2.6), .0033, y)
    g.build()
    for p in ([(196, 262), (216, 266), (236, 264), (262, 272)], [(884, 300), (902, 292), (930, 296), (950, 290)], [(300, 324), (322, 330), (352, 328)], [(760, 252), (774, 258), (800, 256)]):
        st.crack(K, p, z=0.)
    for u, v, w, i in ((216, 268, 20, 1), (916, 296, 24, 2), (330, 316, 18, 0), (1010, 264, 18, 3)):
        st.splat(K, u, v, w, 5, '#3a4648', i, z=.002, rough=.5)
    for u, v, w, h in ((846, 328, 64, 8), (404, 334, 50, 7)):
        st.puddle(K, u, v, w, h, z=0., tint='#3c5c64', alpha=.18)
    K.puddle(0, 230, K.W, 110, .10)
    g, r = G('splinters noink'), random.Random(12)
    for i in range(16):
        u, v = ((204, 266), (926, 292))[i % 2]
        x, d = X(u + r.uniform(-34, 34)), D(v + r.uniform(-8, 9))
        g.rbox(x, d, .002, r.uniform(.12, .42), .05, .018, r.uniform(-.7, .7), wood('#7c6846'))
    g.build()


def bird(K):
    """a pigeon that lives on the girder and has seen everything"""
    sets = []
    for i in range(5):
        q, x, d, z, t = G('pigeon'), X(478), -2.0, Z(8, -2.2) + .05, (0, .4, 1, 1, .5)[i]
        m = flat('#6a7a86', .7)
        q.ball(x, d, z + .13, .11, m, 10, rz=.10), q.ball(x - .10, d, z + .13, .07, m, 8)
        hx, hz = x + .10 + .05 * t, z + .27 - .10 * t
        q.ball(hx, d, hz, .055, flat('#4a6a6a', .5), 9), q.tube([(x + .07, d, z + .16), (hx, d, hz)], .045, flat('#5a7a7a', .5), 7)
        q.tube([(hx + .04, d, hz), (hx + .10, d, hz - .02)], [.014, .004], flat('#d8a040'), 5), q.ball(hx + .02, d - .05, hz + .01, .012, flat('#ff8a40'), 5)
        sets.append(q.build())

    def pose(i):
        for j, o in enumerate(sets):
            o.hide_render = j != i
    pose(0)
    K.anim('pigeon', (466, 492, -10, 12), 5, 5, pose, mode='pingpong', wait=[3, 9])


def front(K):
    for nm, u, kinds in (('pallets', 236, ('wrapped', 'sacks')), ('reel', 936, ('reel', 'crates'))):
        with grab() as o:
            g, d = G('fg ' + nm), D(396)
            wk.goods(g, X(u) - 1.2, X(u) + .1, d, d + .8, 0., .80, kinds[0])
            wk.goods(g, X(u) + .25, X(u) + 1.3, d + .1, d + .9, 0., .52, kinds[1])
            g.build()
        K.front(nm, [(u, 392)], o, parallax=1.25, dark=.30)


def build(K):
    for i, fn in enumerate((ground, hall, crane, company, west, crates, gloves, rack, glassbox, chess, gate, bird, front)):
        with own(K, 10 + i):
            fn(K)
    for u, w in ((180, 120), (560, 260), (900, 120)):
        K.add_ambient('dust_motes', u, 170, w=w, h=130, rate=.5)
    K.add_ambient('drip', 176, 40, rate=.25)
