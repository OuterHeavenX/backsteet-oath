"""Brickrow Lane: the lane where every stoop has an owner. Low rowhouses under one long slate roof that still has the sun, washing
strung across to the houses we do not see, Quinn Garage as a glowing box in the middle, the rec center like a small parish hall, and
at the east end a black brick viaduct that shuts the lane like a wall; its arch is the only bright hole.

Light: the sun is low on the left. Roofs, chimneys and washing are gold, walls below the first floor lie in blue shade. Warm places:
the garage (clerestory, office, open bay), the gym windows, single parlours, the furnace sky seen through the arch.

Stories: 1. Greyline has pinned WE BUY HOUSES to every door and every owner has found another use for it (domino score, seed bags, a
frame of wool: NO THANK YOU DEAR). 2. No. 4 practises the tuba, No. 6 has hung a pillow in the window next to it. 3. No. 8: seven pairs of boots
in a row. 4. Mrs. Alvarez keeps hens on her roof and lets the eggs down in a basket. 5. Wet cement in front of the garage office, 1971:
two pairs of small hands, N and E. 6. The bridge at the end keeps score: BRIDGE 14, TRUCKS 0. 7. Bell Mart: whatever they nail over it,
the old name comes through, and as long as it is only boards the street answers the Bells on them."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from kit import shopfit as sf
from kit import street as st
from kit import vehicles as vh
from kit import works as wk
from kit.arch import *
from scn.all import *

PREVIEW = ['nico', 'dogs_brawler', 'townb', 'dogs_heavy', 'mara', 'townc']
ROAD = st.ROAD
BEB, MARK, SLAB = 'BebasNeue-Regular.ttf', 'PermanentMarker-Regular.ttf', 'AlfaSlabOne-Regular.ttf'
MART, GARAGE = (992, 1248, -4, 262), (484, 800, 36, 262)
STATES = dict(
    brightside_open=dict(region=MART, requires='brightside_open & !brightside_closed'),
    brightside_shut=dict(region=MART, requires='brightside_closed'),
    ransack=dict(region=GARAGE, requires='stage==return_home'),
    partners=dict(region=(498, 782, 66, 110), requires='game_complete | act3_done'),
    tunnel_gate=dict(region=(1604, 1716, 96, 262), requires='!boss_otto'),
    eli_gone_a=dict(region=(600, 619, 156, 182), requires='boss_rook'),            # on his own brother's garage
    eli_gone_b=dict(region=(1426, 1445, 155, 181), requires='boss_rook'),
)
SUNLIT = [(408, 560, 262, 330), (1016, 1150, 256, 318)]


def SHADE(K):
    """the houses across the lane: everything on the fronts below this line lies in the shade"""
    return [(-140, 96), (40, 96), (41, 82), (120, 82), (121, 100), (236, 100), (237, 88), (330, 88), (331, 104), (470, 104), (471, 78), (560, 78),
            (561, 96), (700, 96), (701, 84), (806, 84), (807, 102), (930, 102), (931, 86), (1010, 86), (1011, 92), (1130, 92), (1131, 78), (1236, 78),
            (1237, 98), (1330, 98), (1331, 84), (1470, 84), (1471, 104), (1566, 104), (1567, 72), (1900, 72)]


def into(d, fn):
    """things of a kit that expect the wall at depth 0, moved d metres into a room behind it (they show 8.65 d units higher)"""
    with grab() as o:
        fn()
    for ob in o:
        ob.location.y += d


def own(K, seed):
    """own dice for a part that exists in several states"""
    old, K.rng = K.rng, random.Random(seed)
    return old


# ================================================================================================= pictures of this room only
@art2d.cached
def sheet_note(rows, bg='#f4f2ee', fg='#5a6478', scrawl='', c='#c8302e', w=220, h=150, f='BebasNeue-Regular.ttf', v=2):
    """the company's white notice and what somebody has written across it"""
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    q = (h - 16) / len(rows)
    for i, t in enumerate(rows):
        art2d.line(d, t, f, q * 1.05, 8 + i * q, fg, w - 16)
    if scrawl:
        t = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        art2d.line(ImageDraw.Draw(t), scrawl, MARK, h * .42, h * .3, c, w - 10)
        im.alpha_composite(t.rotate(7, Image.BICUBIC))
    return im


@art2d.cached
def hands(v=2):
    """wet cement, 1971"""
    im = Image.new('RGBA', (360, 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, 354, 194), 8, fill=(150, 138, 140, 150), outline=(70, 60, 74, 170), width=3)
    c = (66, 56, 72, 215)

    def hand(x, y, k, s):
        d.ellipse((x - 17 * k, y - 15 * k, x + 17 * k, y + 20 * k), fill=c)
        for i, (a, n) in enumerate(((-.5, 32), (-.17, 38), (.15, 37), (.45, 31))):
            d.line((x + a * 26 * k, y - 8 * k, x + a * 52 * k, y - n * k), fill=c, width=int(9 * k))
        d.line((x + s * 12 * k, y + 4 * k, x + s * 34 * k, y - 8 * k), fill=c, width=int(9 * k))
    hand(52, 96, 1.25, 1)
    hand(124, 96, 1.25, -1)
    hand(226, 106, .85, 1)
    hand(276, 106, .85, -1)
    f = art2d.font(MARK, 58)
    d.text((70, 116), 'E', font=f, fill=c)
    d.text((228, 116), 'N', font=f, fill=c)
    d.text((296, 140), "'71", font=art2d.font(MARK, 34), fill=c)
    return im


@art2d.cached
def soot(v=1):
    """what smoke leaves on a wall above an opening"""
    im = Image.new('L', (300, 170), 0)
    d = ImageDraw.Draw(im)
    r = random.Random(8)
    for k in range(70):
        t = r.random()
        x, y, q = 150 + r.uniform(-120, 120) * (1 - .45 * t), 160 - 125 * t, r.uniform(12, 30)
        d.ellipse((x - q, y - q * .8, x + q, y + q * .8), fill=int(225 * (1 - .75 * t)))
    im = im.filter(ImageFilter.GaussianBlur(9))
    out = Image.new('RGBA', im.size, (22, 17, 26, 0))
    out.putalpha(im)
    return out


@art2d.cached
def chalk_ring(v=2):
    """a boxing ring as children draw it: seen from above, lines three times as thick across because the picture lies flat"""
    im = Image.new('RGBA', (430, 400), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r = random.Random(3)
    c = (226, 220, 236, 165)
    for k, m in enumerate((12, 46)):
        a, b, e, f = m, m, 430 - m, 400 - m * 1.3
        for (x0, y0, x1, y1, w) in ((a, b, e, b + 5, 17), (e, b, e - 5, f, 6), (e, f, a, f - 6, 17), (a, f, a + 4, b, 6)):
            d.line((x0, y0, x1, y1), fill=c, width=w)
    for x, y, q in ((30, 32, (232, 110, 110, 190)), (400, 350, (120, 160, 240, 190))):
        d.ellipse((x - 16, y - 40, x + 16, y + 40), fill=q)
    f = art2d.font(MARK, 120)
    d.text((62, 110), 'RING', font=f, fill=c)
    for i in range(2600):
        x, y = r.randrange(430), r.randrange(400)
        d.line((x, y, x + 3, y), fill=(0, 0, 0, 0), width=2)
    return im


@art2d.cached
def tunnel_view(v=3):
    """what lies behind the arch: the works in their own light"""
    W, H = 420, 300
    im = Image.new('RGB', (W, H))
    d = ImageDraw.Draw(im)
    a, b, c = (255, 186, 104), (255, 224, 158), (214, 104, 70)
    for y in range(H):
        t = y / H
        p, q, s = (a, b, t / .6) if t < .6 else (b, c, (t - .6) / .4)
        d.line((0, y, W, y), fill=tuple(int(p[i] + (q[i] - p[i]) * s) for i in range(3)))
    r = random.Random(4)
    for x, w, h in ((14, 60, 120), (300, 90, 140), (196, 80, 96)):               # halls
        d.rectangle((x, H - 60 - h, x + w, H), fill='#d08464')
    for x, w, h in ((52, 14, 230), (96, 12, 200), (338, 16, 244), (372, 11, 190)):       # stacks and their smoke
        d.polygon([(x, H - h), (x + w, H - h), (x + w + 4, H), (x - 4, H)], fill='#a85e58')
        for k in range(6):
            d.ellipse((x - 4 + k * 9, H - h - 16 - k * 8, x + 22 + k * 12, H - h + 6 - k * 6), fill='#f6cfa0')
    im = im.filter(ImageFilter.GaussianBlur(3))
    d = ImageDraw.Draw(im)
    d.polygon([(0, H), (0, 236), (90, 224), (150, 232), (270, 232), (330, 222), (W, 238), (W, H)], fill='#7a4450')
    for k in range(12):                                                                # track running away
        y = 234 + k * k * .5
        g = 14 + (y - 234) * 1.6
        d.line((210 - g, y, 210 + g, y), fill='#54303e', width=2 + k // 4)
    for s in (-1, 1):
        d.line((210 + s * 9, 232, 210 + s * 90, H), fill='#ffe2a8', width=4)
    d.line((262, 236, 262, 120), fill='#4a2c3c', width=5)                             # signal
    d.line((262, 128, 236, 128), fill='#4a2c3c', width=5)
    d.ellipse((228, 130, 246, 148), fill='#7affb0')
    return im


# ================================================================================================= the rowhouses, x 0..480
def slate():
    return brick('#6c6880', '#56546c', '#3c3a4c', w=.30, h=.15, grime=.6, bump=.9)


def pitch(g, u0, u1, eave, ridge, mat=None, d=1.7):
    """roof over a rowhouse: slates from the eaves to a ridge d metres behind the wall"""
    x0, x1, ze, zr = X(u0), X(u1), Z(eave), Z(ridge, d)
    g.prism([(-.24, ze - .04), (d * 2 + .2, ze - .04), (d, zr)], x0, x1, mat or slate())
    g.box(x0, x1, -.30, -.16, ze - .13, ze - .01, paint('#4a5a5c', .5, .4, .6))                    # gutter
    g.box(x0, x1, -.12, .02, ze - .30, ze - .04, paint('#d8c8a8', .5, .4, .6))
    for k in range(int((x1 - x0) / .36)):                                                          # ridge tiles
        g.tube([(x0 + .02 + k * .36, d, zr + .03), (x0 + .35 + k * .36, d, zr + .03)], .085, paint('#a85a44', .7, .3, .6), 8)


def dormer(K, u, eave, ridge, d=.35, w=1.05, wall='#e8dcc0', lit=False, back=1.7, h=1.02):
    """window with its own little roof, standing d metres up the slates of a pitch()"""
    g, x, ze, zr = G('dormer'), X(u), Z(eave) - .04, Z(ridge, back)
    zb = ze + (d + .24) / (back + .24) * (zr - ze) - .04
    zt, q, m = zb + h, w / 2, paint(wall, .55, .35, .6)
    g.box(x - q, x + q, d, d + 1.3, zb - .2, zt, slate(), front=m)
    for a, b, c, e in ((-.33, .33, .14, .84), ):
        g.quad(x + a, x + b, zb + c, zb + e, d - .012, roomwall('#c89058', '#ffb450', 1.9 if lit else .05, zb, zt) if lit else flat('#3a4468', .12))
        for t in (-.33, 0, .33):
            g.box(x + t - .03, x + t + .03, d - .05, d - .008, zb + c, zb + e, m)
        for t in (c, (c + e) / 2, e):
            g.box(x - .36, x + .36, d - .05, d - .008, zb + t - .025, zb + t + .025, m)
        g.box(x - .42, x + .42, d - .10, d, zb + c - .07, zb + c - .02, m)
        if not lit:
            curtain(g, x - .30, x - .06, zb + c, zb + e, d - .02, cloth('#c8b8a8'), 3, .01)
    g.slab([(x - q - .15, zt - .04), (x + q + .15, zt - .04), (x, zt + .46)], d - .14, d + 1.7, slate())
    g.slab([(x - q - .04, zt), (x + q + .04, zt), (x, zt + .36)], d - .165, d - .14, m)
    g.build()


def cottage(K, u0, u1, eave, ridge, wall, door, win, ups, trim='#e0d4b8', door_c='#2f6a5a', number=2, who='', lit=(), par='nets', plit=True, cl='#a8483c', fills=None, back=1.7):
    f = Face(u0, u1, eave, wall, trim=stone(trim), name='cottage')
    f.plinth(.5, .03, stone(shade(trim, -.25), blocks=(.6, .25)))
    f.stoop(door, w=1.35, rise=.5, n=3, run=.14, land=.13, color=door_c, number=number, h=1.98, transom=.28, lit=True)
    f.win(win, 142, 25, 40, lit=plit, head='stone', fill=par, cloth_=cl)
    for i, u in enumerate(ups):
        f.win(u, 95, 18, 27, lit=i in lit, head='stone', fill=(fills or {}).get(i, 'curtain'), cloth_=cl)
    f.band(133, .07, .04)
    if who:
        f.picture(art2d.label(who, '#efe6d0', '#3a3040', w=260, h=80), door, 135.5, .78, .22, out=.05)
    pitch(f.g, u0, u1, eave, ridge, d=back)
    f.g.box(X(u0), X(u0) + .2, .3, back * 2, 0, Z(eave), wall)
    f.g.box(X(u1) - .2, X(u1), .3, back * 2, 0, Z(eave), wall)
    return f


def rowhouses(K):
    r = K.rng
    H = [cottage(K, 0, 94, 84, 34, brick('#a85842', '#8c4436'), 28, 70, (26, 68), number=2, who='OKAFOR', door_c='#3a7a4a', lit=(1,), fills={1: 'plant', 0: 'nets'}, par='plant', cl='#8a7a4a'),
         cottage(K, 94, 190, 80, 30, brick('#d8c49a', '#c0a87c', '#a89a80', whitewash=.2), 120, 163, (120, 164), number=4, who='LINDQVIST', door_c='#a83a34', trim='#c8a890', lit=(0,), fills={0: 'lamp', 1: 'bare'}, cl='#4a6a8a'),
         cottage(K, 190, 288, 84, 34, brick('#8a4a4c', '#703a40'), 264, 224, (216, 262), number=6, who='SAL & GUS', door_c='#d09a3a', lit=(1,), fills={1: 'tv', 0: 'curtain'}, par='lamp', cl='#5a7a5a'),
         cottage(K, 288, 386, 78, 28, brick('#5f8a88', '#4c7472', '#7a8a84', whitewash=.12), 322, 361, (320, 361), number=8, who='7 BRANNIGANS', door_c='#5a3050', trim='#e8dcc4', lit=(0, 1), fills={0: 'person', 1: 'curtain'}, par='curtain', cl='#c89a50'),
         cottage(K, 386, 480, 82, 32, brick('#b0644a', '#96503e', whitewash=.1), 448, 407, (407, 450), number=10, who='MISS TUTTLE', door_c='#4a5a9a', lit=(0,), fills={0: 'nets', 1: 'cat'}, par='cat', cl='#c86a8a')]
    a, b, c, d, e = H
    # the company's notices, and what became of them
    a.picture(sheet_note(('greyline', 'WE BUY', 'HOUSES'), scrawl='SEEDS'), 49, 160, .50, .38, -.05, out=.02)
    b.picture(sheet_note(('greyline', 'WE BUY', 'HOUSES'), scrawl='TUBAS?'), 142, 160, .50, .38, .06, out=.02)
    c.picture(sheet_note(('SAL  GUS', 'IIII  IIII', '211  212', 'SINCE 1961'), '#26403a', '#f0ead8', w=220, h=170), 243.7, 160, .36, .42, 0., out=.03)
    d.picture(sheet_note(('greyline', 'WE BUY', 'HOUSES'), scrawl='WE LIVE IN'), 341.5, 158, .36, .30, -.03, out=.02)
    # No. 10: a frame of wool round it
    x, z = X(426.7), Z(166)
    for i in range(5):
        e.g.box(x - .25 + i * .03, x + .25 - i * .03, -.02 - i * .006, 0, z - .28 + i * .03, z + .28 - i * .03, cloth(['#c8485a', '#e8b84a', '#4a8a9a', '#e8dcc8', '#7a4a7a'][i]))
    e.picture(sheet_note(('NO THANK', 'YOU,', 'DEAR'), '#f4ead8', '#8a1f4a', w=120, h=150, f=BEB), 426.7, 166, .27, .34, out=.055)
    for i in range(16):                                                 # downpipe in a knitted sock
        e.g.lathe([(.09, 0), (.098, .05), (.09, .10)], X(479), -.09, .5 + i * .10, cloth(['#c8485a', '#e8b84a', '#4a8a9a', '#e8dcc8'][i % 4]), 10)
    e.planter(407, 124)
    # No. 4: the tuba looks out of the window
    g = b.g
    tx, tz = X(164), Z(112)
    BR = brass()
    g.lathe([(.05, .55), (.07, .25), (.13, .05), (.25, -.08), (.37, -.14), (.39, -.13), (.27, -.04), (.14, .10), (.05, .3), (0, .3)], tx, -.22, tz, BR, 28, 'y')
    g.lathe([(.0, 0), (.045, 0), (.045, .02)], tx, -.02, tz, flat('#1c1420'), 12, 'y')
    b.picture(sheet_note(('PRACTICE', 'ENDS AT 9.', 'MOSTLY.'), '#f2e6b8', '#3a2a3a', w=200, h=150, f=MARK), 180, 166, .34, .28, .04, out=.03)
    c.g.sheet(lambda u, v: (X(207) + u * .62, -.08 - .10 * math.sin(u * 3.14) * math.sin(v * 3.14), Z(123) + v * .60), 8, 8, cloth('#e8e4ec', '#a8b8d8', .06))      # and No. 6 has a pillow for that
    for f in H:
        f.done()
    # roof life
    dormer(K, 48, 84, 34, lit=True)
    dormer(K, 238, 84, 34, wall='#c8b48a')
    dormer(K, 318, 78, 28, wall='#e8dcc4', w=.95)
    with grab() as o:                                                    # one of the seven cannot sleep
        dormer(K, 360, 78, 28, wall='#e8dcc4', w=.95, lit=True)
    K.flicker('seventh', (344, 376, 34, 70), o, 'slow', every=[14, 40])
    g = G('roofs')
    for u, y, n in ((3, 42, 2), (94, 40, 4), (190, 40, 3), (287, 38, 4), (386, 38, 4), (474, 42, 2)):
        chimney(g, u, y, 1.5, .85, 1.15 + .12 * (n % 3), n, smoke=n == 3)
    aerial(g, 136, 38, 1.7, 1.4)
    aerial(g, 262, 42, 1.7, 1.2, bend=.6)
    dish(g, 430, 58, .8)
    g.box(X(146), X(166), .72, .86, Z(58, .8), Z(52, .8), glass('#ffd890', .3))                       # skylight
    g.build()
    p = Face(0, 480, 80, name='pipes')
    for u, y in ((93, 90), (189, 88), (287, 88), (385, 86)):
        p.pipe(u, y)
    p.g.build()
    # what stands on the stoops
    g = G('stoops')
    for i, (u, dd, z) in enumerate(((13, -.22, .5), (41, -.24, .5), (43, -.36, .25), (12, -.42, .02), (45, -.5, 0), (55, -.24, 0), (64, -.26, 0), (74, -.22, 0), (84, -.26, 0))):
        g.lathe([(.10, 0), (.10, .22), (.095, .22), (0, .2)], X(u), dd, z, paint(['#c8302e', '#d8a83a', '#3a6aa8', '#e8e0d0'][i % 4], .35, .4, .4), 14)      # tomatoes in coffee cans
        g.leaves(X(u), dd, z + .2, .16, .5 if i > 3 else .3, leaf('#3f7a3a', '#6a9a44'), 34, .08)
        for k in range(4):
            g.ball(X(u) + r.uniform(-.12, .12), dd - .13, z + r.uniform(.3, .55), .035, paint('#d83a28', .25, 0, 0), 8)
    # the domino table
    x = X(224)
    g.lathe([(.02, .68), (.34, .68), (.34, .72), (0, .72)], x, -.34, 0, wood('#a8703e'), 20)
    g.tube([(x, -.34, 0), (x, -.34, .7)], .035, iron(), 8)
    g.lathe([(.22, 0), (.05, .06)], x, -.34, 0, iron(), 14)
    for k in range(9):
        g.box(x - .22 + k * .05, x - .19 + k * .05, -.50 + .03 * (k % 3), -.42 + .03 * (k % 3), .72, .735 if k < 6 else .79, flat('#f4efe4', .3))
    st.chair(g, 207, 218, '#3a7a8a', kind='folding')
    st.crates(g, 242, 218.4, 2, ('#c84a3a',), fill=None)
    # seven pairs of boots
    for i in range(7):
        k, u = 1.5 - i * .15, 344.5 + i * 6.1 - i * i * .12
        m = paint(['#4a4a5c', '#a85a30', '#3f8a5a', '#e0b040', '#d0403a', '#3f74b8', '#f09ac0'][i], .3, .3, .5)
        for q in (1, 0):                                                 # side by side, toes to the right
            bx, by = X(u) - .045 * q, -.22 + .13 * q
            g.tube([(bx, by, .04), (bx, by, .27 * k)], [.038 * k, .046 * k], m, 9)
            g.tube([(bx, by, .27 * k - .02), (bx, by, .27 * k + .012)], .052 * k, flat('#efe6d0'), 9)
            g.ball(bx + .075 * k, by, .036 * k, .072 * k, m, 10, .036 * k, .036 * k)
            g.box(bx - .04 * k, bx + .145 * k, by - .035, by + .035, 0, .016, flat('#1c1822'))
    st.cat(g, 462, -.12, .5, '#d88a40')
    pottery(g, X(428), -.3, 0, .15, 'flowers')
    g.build()
    # railing of No. 10 in stripes
    g = G('knitting')
    for sd in (-1, 1):
        a = X(448) + sd * .615
        for i in range(8):
            t = i / 8
            g.lathe([(.032, 0), (.038, .05), (.032, .10)], a, -.41, .08 + i * .105, cloth(['#c8485a', '#e8b84a', '#4a8a9a', '#e8dcc8'][i % 4]), 9)
    g.build()
    K.anim('tuba', (150, 180, 96, 128), 2, 3, _puff(K, tx, tz), wait=[5, 13], runs=4)


def _puff(K, x, z):
    """two notes jump out of the tuba"""
    with grab() as o:
        for i, (a, b) in enumerate(((.02, .02), (.20, .16))):
            text('pah' if i else 'oom', x + a - .06, z + b - .02, .13, flat('#fff0c0', .6), font=MARK, y=-.46, ext=.004, name='note noink')
    objs = list(o)

    def pose(i):
        for j, ob in enumerate(objs):
            ob.hide_render = i == 0
    return pose


# ================================================================================================= washing, strung across the lane
def washing_across(K):
    g = G('lines noink')
    L = [((X(282), -.05, Z(86)), (X(66), -7.5, Z(-40, -7.5)), [('sheet', '#f4ead8'), ('shirt', '#c85a4a'), ('trousers', '#3a5a8a'), ('towel', '#e8b84a'), ('dress', '#5aa09a'), ('shirt', '#e8e0d0')]),
         ((X(476), -.05, Z(84)), (X(318), -7.5, Z(-40, -7.5)), [('sock', '#c8485a'), ('sock', '#e8b84a'), ('sock', '#4a8a9a'), ('shirt', '#8ab08a'), ('towel', '#e8e4ec'), ('dress', '#c86a8a')])]
    for n, (a, b, cl) in enumerate(L):
        g.wire(a, b, .35, .011)
        g.lathe([(.05, -.03), (.05, .03)], a[0], a[1] - .05, a[2], steel(), 10, 'y')
        for i, (kind, col) in enumerate(cl):
            t = .14 + i * .118 if n == 0 else .13 + i * .10
            x, y, z = (a[k] + (b[k] - a[k]) * t for k in range(3))
            z -= .35 * 4 * t * (1 - t)
            with grab() as o:
                q = G('garment noink')
                garment(q, 0, 0, 0, 'towel' if kind == 'sheet' else kind, col)
                kx, kz = (3.0, 1.9) if kind == 'sheet' else (1.75, 1.75)
                q.v[:] = [(v[0] * kx + x, v[1] + y, v[2] * kz + z) for v in q.v]
                q.build()
            K.sprite(f'wash{n}{i}', 'sway', U(x), SY(z, y), o, amp=[2.6, 3.4, 4, 3, 4.4, 3.6][i], speed=.85 + .12 * ((i * 2 + n) % 5))
    g.build()


# ================================================================================================= Quinn Garage, x 480..800
def garage(K):
    ran, par_ = K.state == 'ransack', K.state == 'partners'
    old = own(K, 71)
    CR = brick('#dccfae', '#c8b68e', '#a89c84', whitewash=.35, grime=.8)
    TE = paint('#2f6f78', .45, .35, .6, under='#8a6a50')
    f = Face(480, 800, 66, CR, trim=stone('#b8a890'), name='garage')
    g = f.g
    for a, b in ((480, 494.5), (600, 620.5), (659.5, 671.5), (794.5, 800)):                                       # teal skirting, as in the workshop
        g.box(X(a), X(b), -.025, .01, 0, 1.05, brick('#3a7078', '#2f5f68', '#5a7a7a', grime=.9))
        g.box(X(a), X(b), -.03, .01, 1.05, 1.11, paint('#e0a828', .5, .4, .6))
    f.coping(66, .16, stone('#9a8c80'))
    # raised middle with the year
    g.slab([(X(590), Z(66)), (X(690), Z(66)), (X(684), Z(50)), (X(664), Z(44)), (X(616), Z(44)), (X(596), Z(50))], 0, .3, CR)
    g.tube([(X(596), .1, Z(50) + .04), (X(616), .1, Z(44) + .05), (X(664), .1, Z(44) + .05), (X(684), .1, Z(50) + .04)], .09, stone('#9a8c80'), 8)
    text('1951', X(640), Z(55), .34, paint('#2f6f78', .5, .3, .5), font=SLAB, y=-.04, ext=.03)
    f.sign(506, 774, 76, 99, 'QUINN GARAGE' if not par_ else 'QUINN & MERCER REPAIRS', bg='#1f4f8c' if not par_ else '#1f6a5c', fg='#f8ecd0', depth=.24, lamps=0, fit=.66)
    for u in (540, 600, 680, 740):
        gooseneck(g, X(u), 0, Z(73), '#ffe2b0', 0 if ran else 42)
    # clerestory: the whole workshop shines through it
    for a, b in ((498, 596), (608, 660), (674, 790)):
        f.hole(a, b, 107, 121)
        g.quad(X(a), X(b), Z(121), Z(107), .22, roomwall('#c89a5a', '#ffb850', .0 if ran else 2.1, Z(123), Z(106)) if not ran else flat('#2c2836'))
        n = round((b - a) / 9.6)
        for k in range(n + 1):
            x = X(a) + (X(b) - X(a)) * k / n
            g.box(x - .017, x + .017, .02, .06, Z(121), Z(107), TE)
        g.box(X(a), X(b), .02, .06, Z(114) - .014, Z(114) + .014, TE)
        g.quad(X(a), X(b), Z(121), Z(107), .07, glass(refl=.12, dirt=.2))
        g.box(X(a) - .05, X(b) + .05, -.06, .02, Z(121) - .07, Z(121), stone('#b8a890'))
        for k in range(3):                                               # belts and rims hang behind the panes
            x = X(a) + (X(b) - X(a)) * (.2 + k * .3 + .05 * (k % 2))
            g.ring(x, 0, Z(114), .13, .18, .14, .16, flat('#3a2a30'), 18)
    # ---- the roller door
    if ran:
        f.hole(495, 599, 131)
        x0, x1 = X(495), X(599)
        g.box(x0, x1, .3, 3., -.2, .004, concrete('#5a5460'))
        g.quad(x0, x1, 0, 3.4, 2.9, flat('#2e2836'))
        C = corrugated('#6f8a8a', .10, .5, .9, 'z')
        g.slab([(x0, 1.75), (x1, 1.10), (x1, 3.2), (x0, 3.2)], .13, .18, C)                         # it hangs in its rails, bent
        g.slab([(x0 + .9, 1.0), (x0 + 1.9, .92), (x0 + 1.95, 1.40), (x0 + .85, 1.52)], .02, .10, C)
        g.box(x0 - .04, x1 + .04, -.20, .1, 3.12, 3.38, steel())
        for sd, a in ((-1, x0), (1, x1 - .05)):
            g.box(a, a + .05, .05, .2, 0, 3.12, steel())
        for k, (u, z) in enumerate(((512, 0), (524, 0), (514, .5), (560, 0), (574, 0), (566, .5))):
            g.box(X(u), X(u) + .42, 1.2, 1.6, z, z + .46, paint(['#8a8478', '#7a7a84'][k % 2], .6, .4, .6))
        light('POINT', (X(548), 1.6, 2.2), 26, '#ff8a50', .2)
    else:
        f.door(547, w=3.70, h=3.05, style='roller', color='#7c9a98', transom=0, frame='#2f6f78')
        text('NO PARKING', X(547), Z(159), .40, paint('#c8302e', .7, .5, .5, under='#7c9a98'), font=BEB, y=.105, ext=.003, width=X(88))
        text('A TOW TRUCK LIVES HERE', X(547), Z(172), .21, paint('#f0e4c4', .7, .3, .4, under='#7c9a98'), font=BEB, y=.105, ext=.003, width=X(88))
    # ---- the office
    if ran:
        g.quad(X(640) - .6, X(640) + .6, 2.0, 2.6, .58, flat('#241f33'))
    f.door(640, w=1.16, h=2.12, style='shop', color='#2f6a4c', transom=.34, lit=not ran, glow='#ffc070', frame='#e0d2b0')
    f.picture(art2d.label('OFFICE', '#1e5a48', '#f4efe4'), 640, 131, .62, .20, out=.10)
    f.lamp(622, 131, 'gooseneck', power=0 if ran else 40)
    if not ran:
        geo.card(art2d.label('OPEN', '#c8302e', '#f8ecd0'), X(640), Z(172), .40, .17, y=.10, glow=.35, rot=.04)
    else:
        for k in range(5):
            g.poly([(X(630) + k * .16, .10, Z(178)), (X(630) + k * .16 + .16, .10, Z(178)), (X(630) + k * .16 + .1, .10, Z(178) + .2 + .13 * (k % 3))], flat('#bfe0e8', .05, .9))
    f.picture(art2d.bill((('TIRES', SLAB, 46, 10, '#2a2430'), ('NEW 38', BEB, 44, 74, '#2a2430'), ('NEARLY 19', BEB, 44, 120, '#2a2430'), ('HOPEFUL 6', BEB, 44, 166, '#c8302e')), '#e8c24a', 200, 220), 609, 145, .50, .54, out=.02)
    if K.state != 'eli_gone_a':
        f.picture(art2d.poster('missing'), 609.5, 169, .44, .60, -.02, out=.02)
    f.picture(art2d.graffiti('MARA', 'tag', ('#f0d060', '#000', '#000'), 5), 547, 187, .9, .3, .03, out=-.085)
    n = len(K.glows), len(K.ambient)
    bay(K, f, ran)
    for e in K.glows[n[0]:] + K.ambient[n[1]:] + [a['more'] for a in K.anims if a['name'] == 'lift_who']:
        e['unless'] = 'stage==return_home'                               # nobody works there that evening
    f.done()
    sf.number_plates(K, 482, 494, 130, 172, 5)
    # ---- roof: skylight, crane, vent
    q = G('garage roof')
    q.box(X(480), X(800), .3, 2.0, Z(66) - .45, Z(66) - .35, tar())
    for k, u in enumerate((512, 548, 716, 752)):
        x, y0 = X(u), .8
        zb = Z(66) - .34
        q.slab([(x, zb), (x + 1.1, zb), (x + .15, zb + .95)], y0, y0 + 1.1, TE)
        q.poly([(x + .02, y0 - .01, zb + .06), (x + 1.0, y0 - .01, zb + .06), (x + .16, y0 - .01, zb + .84)], emit('#ffb850', 2.6, 1.5) if not ran else flat('#3a3444'))
    roofvent(q, 576, SY(Z(66) - .35, 1.3), 1.3, 'turbine')
    roofvent(q, 700, SY(Z(66) - .35, 1.3), 1.3, 'hood')
    q.build()
    # ---- in front of it, against the wall
    q = G('garage foot')
    for k in range(3):
        q.lathe([(.17, 0), (.29, .02), (.30, .10), (.29, .18), (.17, .20), (.16, .10)], X(618) - (.0 if k < 2 else .02), -.30, k * .2, flat('#2a2830', .8), 20)
    if ran:
        st.boxes(q, 520, 218, 4)
        st.boxes(q, 664, 218, 3, c='#c0b8a8')
        for k, u in enumerate((583, 594)):
            q.rbox(X(u), -.34, 0, .42, .5, 1.1 if k else .32, .2 * k - .1, paint('#5f7468', .5, .4, .6))
        for k in range(26):                                              # Tommy Quinn's invoices
            geo.floor_card(sheet_note(('QUINN', 'PAID', 'THANKS'), '#ece4d0'), X(K.rng.uniform(500, 790)), K.rng.uniform(-1.1, -.1), .22, .5, .006 + k * .0006, rot=K.rng.uniform(0, 6))
        st.shards(K, 640, 221, 26, 40)
    q.build()
    if ran:
        for u, w in ((732, 4.6), (547, 2.6)):
            f.picture(soot(), u, 100 if w > 4 else 116, w, 2.5 if w > 4 else 1.5, out=.30 if w > 4 else .24)
    K.rng = old
    if not ran:
        K.glow(732, 172, 66, '#ffc070', .16, rim=.4, unless='stage==return_home')
        K.glow(640, 176, 34, '#ffc070', .12, unless='stage==return_home')
        K.add_ambient('smoke', 732, 122, w=60, rate=2.2, requires='stage==return_home')
        K.add_ambient('smoke', 552, 130, w=40, rate=1.2, requires='stage==return_home')


def bay(K, f, ran):
    """the open bay: the same workshop one sees inside, with the car on its lift"""
    g = f.g
    a, b, top = 673, 793, 128
    f.hole(a, b, top)
    x0, x1, dp = X(a), X(b), 3.7
    g.box(x0 - .1, x1 + .1, -.02, dp, -.2, .006, concrete('#8a8078', 1., 3.4, .2))
    WL = brick('#a08c7c', '#8a7868', '#b0a290', whitewash=.10, grime=.8)
    g.box(x0 - .2, x1 + .2, dp, dp + .1, 0, 3.6, WL)
    g.box(x0 - .2, x1 + .2, dp - .02, dp, 0, 1.2, paint('#4a6a70', .5, .5, .7))
    g.box(x0 - .12, x0, .3, dp, 0, 3.6, WL)
    g.box(x1, x1 + .12, .3, dp, 0, 3.6, WL)
    g.box(x0 - .1, x1 + .1, .3, dp, 3.5, 3.6, flat('#4a3c40'))
    for s, x in ((1, x0), (-1, x1)):                                     # striped posts that have been hit
        for k in range(7):
            c, e = sorted((x, x + s * .07))
            g.box(c, e, -.05, .16, k * .17, k * .17 + .165, paint('#e0a828' if k % 2 else '#2a2830', .5, .5, .6))
    C = corrugated('#7c9a98', .10, .4, .8, 'z')
    if ran:
        g.slab([(x0, 2.45), (x1, 2.75), (x1, 3.3), (x0, 3.3)], .16, .21, C)
    else:
        g.box(x0, x1, .16, .21, 3.02, 3.3, C)
    g.box(x0 - .04, x1 + .04, -.20, .08, Z(top) - .02, Z(top) + .26, steel())
    if ran:
        sf.car_lift(K, 732, 207, 1.0, c='#d8b04a', kind='hatch', who=None, lamp=False, name=None)
        light('AREA', ((x0 + x1) / 2, 1.6, 3.2), 60, '#ff9a60', 2.6, (0, 0, 0), 1.6)
        for k, (u, z) in enumerate(((684, 0), (697, 0), (690, .46), (768, 0), (781, 0))):
            g.box(X(u), X(u) + .40, .5, .9, z, z + .42, paint(['#a8906a', '#8a8478'][k % 2], .6, .4, .6))
        return
    into(3.45, lambda: sf.bench_wall(K, 676, 790, radio=True, lamp=False, power=0))
    sf.car_lift(K, 733, 205, 1.42, c='#d8b04a', kind='hatch', who='townd', dress=2, power=26)
    g.box(x0 + .02, x0 + .30, 2.3, 3.4, 0, 1.1, paint('#c8302e', .4, .4, .5))
    light('AREA', ((x0 + x1) / 2, 1.7, 3.35), 330, '#ffc27a', 3.4, (0, 0, 0), 2.2)
    light('AREA', ((x0 + x1) / 2, .1, 3.0), 120, '#ffd8a0', 3.4, (math.radians(52), 0, 0), .4)
    light('AREA', ((x0 + x1) / 2, .5, 1.9), 95, '#ffb25c', 3.2, (math.radians(-58), 0, 0), 1.2)       # what falls out on the pavement


# ================================================================================================= the clockmaker and Mrs. Alvarez, x 800..1000
def clockhouse(K):
    W = brick('#9a7088', '#805a72', '#a08a90', whitewash=.12)
    f = Face(800, 892, 62, W, trim=stone('#e0d4c0'), name='clockhouse')
    g = f.g
    x0, x1, xm = X(800), X(892), X(846)
    g.slab([(x0, Z(62)), (x1, Z(62)), (xm, Z(18))], 0, .3, W)                                              # gable to the street
    for s, a in ((-1, x0), (1, x1)):
        p, q = (a + s * .1, Z(62) - .1), (xm, Z(18) + .08)
        g.slab([p, (p[0], p[1] - .16), (q[0], q[1] - .16), q][::(1 if s < 0 else -1)], -.14, 2.1, slate())
        g.slab([(p[0], p[1] - .14), (p[0], p[1] - .32), (q[0], q[1] - .32), (q[0], q[1] - .14)][::(1 if s < 0 else -1)], -.10, .0, paint('#e8dcc0', .5, .4, .6))
    # the clock in the gable: twenty past four, for years
    f.g.lathe([(0, -.06), (.50, -.06), (.54, -.09), (.60, -.08), (.62, 0)], xm, 0, Z(44), paint('#efe6d0', .4, .2, .4), 36, 'y')
    f.g.ring(xm, 0, Z(44), .55, .62, -.11, -.05, brass(), 36)
    for k in range(12):
        t = k * math.pi / 6
        f.g.box(xm + .44 * math.sin(t) - .02, xm + .44 * math.sin(t) + .02, -.075, -.06, Z(44) + .44 * math.cos(t) - .04, Z(44) + .44 * math.cos(t) + .04, flat('#2a2030'))
    for t, n, w in ((4.33 * math.pi / 6, .27, .034), (120 * math.pi / 180, .42, .024)):
        f.g.tube([(xm, -.10, Z(44)), (xm + n * math.sin(t), -.10, Z(44) + n * math.cos(t))], w, flat('#2a2030'), 5)
    f.stoop(824, w=1.35, rise=.5, n=3, run=.14, land=.13, color='#2f5f6a', number=12, h=1.98, transom=.28)
    f.picture(art2d.label('PETROSSIAN', '#efe6d0', '#3a3040', w=260, h=80), 824, 135.5, .78, .22, out=.05)
    f.windows([824, 868], 84, 18, 28, lit=[1], fill={0: 'curtain', 1: 'shelf'}, head='stone')
    f.band(126, .07, .04)
    s = f.shop(845, 888, 140, 192, depth=1.5, frame=paint('#2f5f6a', .5, .4, .6), wall='#c89a64', base_mat=W)
    s.lamps(60)
    s.fill(26)
    r = random.Random(6)
    for i in range(3):
        for k in range(4 - i % 2):                                       # every one shows another time
            x, z, q = s.x0 + .24 + k * .37 + .18 * (i % 2), Z(192) + .20 + i * .46, r.uniform(.12, .17)
            g.box(x - q - .03, x + q + .03, .56, .66, z - q - .05, z + q + .04, wood(r.choice(['#8a4a2a', '#a8703e', '#5a3426'])))
            g.lathe([(0, -.02), (q, -.02), (q + .015, 0)], x, .56, z, flat('#f6eeda', .4), 20, 'y')
            for n, w in ((q * .8, .010), (q * .5, .014)):
                t = r.uniform(0, 6.28)
                g.tube([(x, .53, z), (x + n * math.sin(t), .53, z + n * math.cos(t))], w, flat('#2a1c24'), 4)
    f.picture(sheet_note(('CLOCKS REPAIRED', 'WHILE YOU WAIT', '(BRING A BOOK)'), '#2a3a44', '#f0dca0', w=300, h=130), 866, 200.5, 1.30, .46, out=.03)
    f.done()
    with grab() as o:                                                    # the only pendulum that goes
        q = G('pendulum')
        q.tube([(X(880), .5, Z(150)), (X(880), .5, Z(162))], .008, brass(), 5)
        q.lathe([(0, -.02), (.07, -.01), (.07, 0)], X(880), .5, Z(164), brass(), 16, 'y')
        q.build()
    K.sprite('pendulum', 'sway', 880, SY(Z(150), .5), o, amp=9, speed=3.1)
    q = G('clock roof')
    chimney(q, 808, 46, 1.4, .7, 1.2, 2)
    q.build()


def hen(g, x, y, z, c='#c8743a', k=1., s=1, peck=False):
    m, red = flat(c, .8), flat('#d8302a', .6)
    g.ball(x, y, z + .17 * k, .13 * k, m, 12, .10 * k)
    g.lathe([(.06 * k, 0), (.015 * k, .15 * k)], x - s * .13 * k, y, z + .18 * k, m, 8)
    hx, hz = x + s * (.17 if peck else .13) * k, z + (.08 if peck else .34) * k
    g.tube([(x + s * .08 * k, y, z + .20 * k), (hx, y, hz)], .045 * k, m, 8)
    g.ball(hx, y, hz, .052 * k, m, 9)
    g.ball(hx, y, hz + .05 * k, .028 * k, red, 7)
    g.lathe([(.02 * k, 0), (0, .05 * k)], hx + s * .05 * k, y, hz - .01 * k, flat('#f0b030'), 6)
    for q in (-.03, .03):
        g.tube([(x + q, y, z), (x + q, y, z + .09 * k)], .008, flat('#e0a030'), 4)


def alvarez(K):
    W = brick('#b04a3a', '#923a32', whitewash=.05)
    f = Face(892, 1000, 72, W, trim=stone('#e4d8bc'), name='alvarez')
    f.plinth(.5, .03, stone('#a89a88', blocks=(.6, .25)))
    f.stoop(914, w=1.35, rise=.5, n=3, run=.14, land=.13, color='#2f7a8a', number=14, h=1.98, transom=.28)
    f.picture(art2d.label('ALVAREZ', '#efe6d0', '#3a3040', w=260, h=80), 914, 135.5, .78, .22, out=.05)
    f.win(960, 142, 26, 40, lit=True, fill='candles', cloth_='#d8a83a', head='stone')
    f.windows([914, 962], 90, 18, 28, lit=[0], fill={0: 'plant', 1: 'nets'}, head='stone', cloths=('#2f7a8a', '#d8a83a'))
    f.planter(962, 119)
    f.planter(914, 119)
    f.band(131, .07, .04)
    f.cornice(brackets=5, h=.36, proj=.3, mat=paint('#e4d8bc', .6, .4, .6))
    f.roof(2.2, mat=tar('#7a666a'))
    f.picture(sheet_note(('EGGS 90c', 'ASK THE LADY,', 'NOT THE HENS'), '#f0d060', '#7a2a24', w=220, h=160), 937.6, 175, .60, .46, .03, out=.03)
    f.done()
    # ---- the hen house
    z0 = Z(72) - .35
    g = G('hen house')
    WD, RD = wood('#c08a50', .6, .7, .5, along='z'), paint('#b83a30', .6, .4, .5)
    xa, xb, d = X(902), X(934), .75
    g.box(xa, xb, d, d + 1.0, z0 + .32, z0 + 1.35, WD)
    for x in (xa + .06, xb - .12):
        g.box(x, x + .07, d + .05, d + .12, z0, z0 + .34, WD)
    g.box(xa - .12, xb + .12, d - .18, d + .5, z0 + 1.35, z0 + 1.42, RD)
    g.slab([(xa - .14, z0 + 1.36), (xb + .14, z0 + 1.36), ((xa + xb) / 2, z0 + 1.82)], d - .15, d + 1.1, RD)
    g.box(xa + .16, xa + .56, d - .02, d, z0 + .40, z0 + .92, flat('#2a1a1c'))
    g.slab([(xa + .18, z0 + .42), (xa + .54, z0 + .42), (xa + .54, z0 + .40), (xa + .18, z0 + .40)][::-1], d - .1, d, WD)
    text('LAS SEÑORAS', (xa + xb) / 2 + .02, z0 + 1.12, .15, flat('#fff0d0'), font=BEB, y=d - .01, ext=.004, width=1.0)
    xc, xd = xb + .1, X(988)                                             # the run
    for x in (xc, (xc + xd) / 2, xd):
        g.box(x - .03, x + .03, d - .03, d + .03, z0, z0 + 1.15, WD)
    for z in (z0 + 1.12, z0 + .5):
        g.box(xc, xd, d - .02, d + .02, z - .02, z + .03, WD)
    wm = metal('#a8b0b4', .4, .3, .3)
    n = int((xd - xc) / .21)
    for k in range(n + 8):                                               # wire net
        for s in (-1, 1):
            p = [(xc + (k - 8 if s > 0 else k) * .21 + s * t, z0 + t) for t in (0, 1.1)]
            t0, t1 = (max(0, (xc - p[0][0]) / s), min(1.1, (xd - p[0][0]) / s)) if s > 0 else (max(0, (p[0][0] - xd)), min(1.1, p[0][0] - xc))
            if t1 > t0 + .05:
                g.tube([(p[0][0] + s * t0, d, z0 + t0), (p[0][0] + s * t1, d, z0 + t1)], .005, wm, 3)
    for k in range(60):
        x = K.rng.uniform(xc, xd)
        g.tube([(x, d + K.rng.uniform(.05, .6), z0 + .02), (x + K.rng.uniform(-.15, .15), d + K.rng.uniform(.05, .6), z0 + K.rng.uniform(.02, .10))], .008, flat('#e8c860'), 3)
    hen(g, xc + .35, d + .3, z0 + .02, '#e8dcc8', 1.25, 1)
    hen(g, xc + 1.42, d + .45, z0 + .02, '#5a3a34', 1.2, -1)
    hen(g, X(981), .06, Z(72) + .12, '#f0e4d0', 1.5, -1)                   # and one who does not hold with fences
    # the weather hen
    g.tube([((xa + xb) / 2, d + .3, z0 + 1.8), ((xa + xb) / 2, d + .3, z0 + 2.35)], .014, iron(), 5)
    hen(g, (xa + xb) / 2, d + .3, z0 + 2.25, '#2a2430', .9, 1)
    chimney(g, 994, SY(z0, 1.6), 1.6, .6, 1.3, 2)
    # beam and pulley for the egg basket
    g.box(X(941) - .04, X(941) + .04, -.62, .4, Z(66), Z(66) + .08, WD)
    g.ring(X(941), 0, Z(66) - .07, .02, .07, -.58, -.54, iron(), 14)
    g.build()
    qs = []
    for pk in (False, True):
        with grab() as o:
            q = G('pecking hen')
            hen(q, xc + .92, d + .15, z0 + .02, '#c8743a', 1.35, 1, pk)
            q.build()
        qs.append(o)

    def pose(i):
        for j in (0, 1):
            for ob in qs[j]:
                ob.hide_render = (i % 2) != j
    b = (U(xc + .92) - 9, U(xc + .92) + 10, SY(z0 + .8, d), SY(z0 - .05, d))
    K.anim('hens', b, 2, 4, pose, wait=[2, 6], runs=3)
    with grab() as o:                                                    # eggs come down on a rope
        q = G('basket')
        x, y, zb = X(941), -.56, Z(143, -.56)
        q.tube([(x, y, Z(68, -.56)), (x, y, zb + .32)], .010, flat('#d8c090'), 4)
        for s in (-1, 1):
            q.tube([(x, y, zb + .32), (x + s * .15, y, zb + .12)], .009, flat('#d8c090'), 4)
        q.lathe([(0, 0), (.13, 0), (.18, .14), (.165, .14), (.12, .03), (0, .03)], x, y, zb, wood('#b88448', .6, .7, .3, along='x'), 16)
        for k in range(6):
            q.ball(x + .08 * math.cos(k), y + .06 * math.sin(k * 1.9), zb + .13, .045, flat('#f6ead4', .4), 8, .055)
        q.build()
    K.sprite('eggs', 'sway', 941, SY(Z(68, -.56), -.56), o, amp=1.3, speed=.8)


# ================================================================================================= Bell Mart / Brightside Grill, x 1000..1240
@art2d.cached
def by_hand(rows, c='#241c2c', bg=None, w=300, h=356, v=1):
    """what a neighbour has to say, with a marker: on paper (bg), or straight on the wood. Every line sits a little crooked"""
    r = random.Random(repr(rows))
    im = Image.new('RGBA', (w, h), bg or (0, 0, 0, 0))
    q = (h - 12) / len(rows)
    for i, t in enumerate(rows):
        m = Image.new('L', (w, round(q * 1.6)), 0)
        d = ImageDraw.Draw(m)
        f = art2d.fit(d, t, MARK, w * .90, q * .96)
        d.text((w / 2 + r.uniform(-.02, .02) * w, m.height / 2), t, font=f, fill=255, anchor='mm')
        m = m.rotate(r.uniform(-2.2, 2.2), Image.BICUBIC)
        ink = Image.new('RGBA', m.size, c)
        ink.putalpha(art2d._rough(m, t, 3, 2, 44))
        y = round(6 + (i + .5) * q - m.height / 2)
        im.alpha_composite(ink.crop((0, max(0, -y), w, m.height)), (0, max(0, y)))
    return im


def candle(K):
    """on the step: a candle in a jar, and two milk bottles that somebody has brought back"""
    g = G('candle')
    x, d, z = X(1102.5), -.20, .115
    g.lathe([(.078, 0), (.086, .02), (.086, .165), (.072, .195), (.075, .220), (.067, .220), (.066, .196), (.078, .162), (.078, .012), (0, .012)], x, d, z, glass('#ffd8a0', .08), 18)
    g.lathe([(.052, .012), (.052, .090), (0, .094)], x, d, z, emit('#ffb860', 7, 1.7), 12)
    g.lathe([(0, .100), (.018, .116), (.012, .142), (0, .172)], x, d, z, emit('#ff9c3c', 1100, 6., True), 8)             # the flame lights the step, the slats and the bottles
    for k, u in enumerate((1117.6, 1122.4)):
        g.lathe([(.050, 0), (.053, .15), (.028, .22), (.034, .262), (0, .262)], X(u), d + .07 * k, z, flat(('#c6d6d0', '#b4c8c2')[k], .12, .4), 14)
    g.tube([(X(1117.6), d, z + .25), (X(1117.6) - .02, d, z + .37)], .019, flat('#6aa24a'), 6)
    g.ball(X(1117.6) + .045, d, z + .30, .030, flat('#6aa24a'), 7, rz=.016)
    for k in range(6):
        t = k * math.pi * 2 / 6
        g.ball(X(1117.6) - .02 + .046 * math.cos(t), d - .02, z + .385 + .046 * math.sin(t), .032, flat('#f8f2e6'), 7)
    g.ball(X(1117.6) - .02, d - .05, z + .385, .030, flat('#f0b428'), 7)
    g.build()
    K.glow(1102.5, 207, 26, '#ffb050', .20, 'flame', rim=.3, unless='brightside_open | brightside_closed')


def mart(K):
    s_ = {'brightside_open': 'open', 'brightside_shut': 'shut'}.get(K.state)
    old = own(K, 101)
    GN = paint('#3f7a5c', .5, .45, .7, under='#c8b890')
    f = Face(1000, 1240, 56, brick('#a88a64', '#927450', '#b8a88c', whitewash=.12), trim=stone('#d8c8a8'), name='mart')
    g = f.g
    f.windows([1026, 1076, 1124, 1172, 1218], 66, 17, 25, lit=[1] if not s_ else [], fill={0: 'blind', 1: 'lamp', 2: 'curtain', 3: 'bare', 4: 'nets'}, head='stone')
    K.rng = random.Random(102)
    f.cornice(brackets=7, mat=paint('#5a7a64', .6, .5, .7, under='#b8a890'))
    f.roof(2.0, mat=tar('#7a666a'))
    # the step everybody was told to mind
    with aside(1):
        q = G('step')
        q.box(X(1112) - .60, X(1112) + .60, -.38, .10, 0, .115, stone('#b9a994'))
        q.box(X(1112) - .60, X(1112) + .60, -.40, -.38, .085, .115, stone('#cdbda6'))
        q.build()
    # ---- the side door of all three lives
    if s_ != 'open':
        g.quad(X(1060) - .6, X(1060) + .6, 2.0, 2.5, .5, flat('#241f33'))
    f.door(1060, w=1.06, h=2.14, style='steel', color='#4a6a5a', transom=.24, lit=s_ == 'open', frame='#8a7a68')
    g.box(X(1060) - .20, X(1060) + .20, .06, .10, 1.32, 1.80, flat('#1c1822'))
    for k in range(5):
        g.box(X(1060) - .19 + k * .09, X(1060) - .17 + k * .09, .03, .06, 1.32, 1.80, iron())
    g.box(X(1077.5) - .05, X(1077.5) + .05, -.05, 0, 1.25, 1.42, brass())
    g.ball(X(1077.5), -.06, 1.34, .025, paint('#c8302e', .3), 8)
    f.picture(art2d.label('DELIVERIES', '#e8e0c8', '#2a4a3a', w=260, h=70), 1060, 143.5, .92, .22, out=.10)
    f.lamp(1043, 141, 'bulkhead', power=26)
    # fascia and pilasters under everything
    g.box(X(1002), X(1238), -.10, 0, Z(122), Z(101), GN)
    for u in (1002, 1040, 1080, 1140, 1231):
        g.box(X(u), X(u) + .22, -.07, .01, 0, Z(122), GN)
    WA, WB, DR = (1009, 1039), (1147, 1230), 1112
    if s_ is None or s_ == 'shut':
        P = lambda n, u, y, h=.52, rot=0.: f.picture(art2d.poster(n), u, y, h * .714, h, rot, fade=.22, out=.05)
    if s_ is None:
        text('BELL MART', X(1120), Z(111.5), .52, paint('#f4e4b4', .5, .55, .7, under='#3f7a5c'), font=SLAB, y=-.12, ext=.03, width=X(150))
        g.lathe([(.02, .26), (.10, .24), (.13, .05), (.19, -.06), (0, -.06)], X(1024), -.14, Z(112), brass(), 16)       # the bell
        for a, b in (WA, WB):
            f.hole(a, b, 126, 200)
            g.quad(X(a) - .1, X(b) + .1, Z(200), Z(126), .9, roomwall('#5a5460', '#8a90b0', .8, Z(200), Z(126)))
            n = max(2, round((b - a) / 17))
            w = (b - a) / n
            for i in range(n):
                if b - a > 50 and i == 2:                                # the gap: inside the prices still hang
                    continue
                g.box(X(a + i * w), X(a + (i + 1) * w - .6), -.02 - .012 * (i % 2), .04, Z(201), Z(125.5) - .04 * (i % 2), wood(['#b08a5a', '#a88050', '#9a7448', '#b89462'][i % 4], .8, .85, .9, .5, 'z'))
        gx = 1147 + 2 * 16.6
        geo.card(sheet_note(('MILK', '89c'), '#f4d84a', '#c8302e', w=140, h=120), X(gx + 8), Z(143), .48, .42, y=.045, rot=.05, glow=.35)
        geo.card(sheet_note(('PEACHES', '2 FOR 1'), '#f4efe4', '#c8302e', w=170, h=110), X(gx + 8), Z(162), .52, .36, y=.045, rot=-.05, glow=.35)
        for k in range(4):
            g.lathe([(.055, 0), (.055, .15), (0, .15)], X(gx + 2 + k * 4), .3, Z(199), paint(['#c8483a', '#d8a83a'][k % 2], .4, .3, .5), 12)
        g.quad(X(gx), X(gx + 16), Z(200), Z(126), .06, glass(refl=.12, dirt=.4))
        f.door(DR, w=1.16, h=2.40, style='roller', color='#8a8e94', transom=0, frame='#3f7a5c')
        f.picture(sheet_note(('THANK YOU', 'FOR 31 YEARS.', 'MIND THE STEP.', 'THE BELLS'), '#f4efe0', '#2a3a34', w=230, h=190), DR, 163, .84, .66, .02, out=-.09)
        P('notice', 1017, 150, .56, -.03)
        P('dance', 1031, 154, .54, .03)
        P('fight', 1156, 150, .60, -.02)
        P('greyline', 1173, 152, .56, .03)
        P('gig', 1206, 148, .60, .02)
        P('union', 1222, 152, .56, -.04)
        f.picture(art2d.graffiti('DOGS', 'throw', ('#e8584a', '#b02a30', '#1c1420'), 3), 1212, 183, .98, .48, .03, out=.05)
        # the street answers
        with aside(2):
            f.picture(by_hand(('WE STILL', 'OWE YOU', 'FOR THE', 'MILK.', 'NO. 14')), 1163.6, 181, 1.06, 1.26, .015, out=.05, name='card sharp')
            f.picture(by_hand(('31 YEARS.', 'NOT ONE', 'BAD EGG.', 'MRS. ALVAREZ'), '#2f4a86', '#f6e6a4', 240, 200), 1024, 182, .92, .77, -.05, out=.05)
            f.picture(by_hand(('WE MIND THE', 'STEP. STILL.', 'NO. 8'), '#b03a30', '#f1ece0', 250, 150), 1111, 184, .86, .52, -.04, out=-.09)
            for u, y in ((1024, 171.8), (1100.5, 177.6), (1121.5, 176.8)):                                     # tape
                geo.card(art2d.label(' ', '#d8ccaa', '#d8ccaa', w=60, h=24, border=False), X(u), Z(y), .15, .055, y=-.056 if u < 1050 else .084, rot=.1 if u < 1110 else -.2, name='card noink')
            candle(K)
        # soda clock, stopped at closing time
        g.lathe([(0, -.05), (.26, -.05), (.30, -.10), (.34, 0)], X(1091), 0, Z(133), paint('#c8302e', .4, .4, .5), 28, 'y')
        g.lathe([(0, -.012), (.25, -.012), (.25, 0)], X(1091), -.05, Z(133), flat('#f0e6d0', .4), 28, 'y')
        for t, n in ((3.14, .12), (0., .19)):
            g.tube([(X(1091), -.07, Z(133)), (X(1091) + n * math.sin(t), -.07, Z(133) + n * math.cos(t))], .012, flat('#2a2030'), 4)
        q = G('mart foot')
        st.crates(q, 1010, 218.4, 2, ('#4a8a5a', '#d8a83a'))
        st.bags(q, 1190, 218.4, 3)
        q.build()
    else:
        CR, RE = paint('#f4e6c4', .35, .1 if s_ == 'open' else .5, .2 if s_ == 'open' else .8, under='#8a7a60'), paint('#d8382c', .3, .1 if s_ == 'open' else .5, .3 if s_ == 'open' else .8, under='#6a5a50')
        for k in range(12):                                              # plastic panels over the old front, up to the window sills
            if s_ == 'shut' and k in (0, 1, 5, 8, 9, 10):
                continue
            a = 1002 + k * 19.7
            g.box(X(a), X(a + 19.2), -.22, -.10, Z(121), Z(97), CR)
        LT = s_ == 'open'
        if LT:
            g.box(X(1024), X(1216), -.40, 0, Z(120), Z(99), RE)
            for a, b, c, e in ((1023, 1217, 98, 100), (1023, 1217, 119, 121), (1022, 1024, 98, 121), (1216, 1218, 98, 121)):
                g.box(X(a), X(b), -.43, -.38, Z(e), Z(c), chrome())
            text('BRIGHTSIDE GRILL', X(1120), Z(109.5), .42, emit('#ffd650', 9, 3.6), font='Righteous-Regular.ttf', y=-.42, ext=.02, width=X(168))
            light('AREA', (X(1120), -.9, Z(109)), 34, '#ffc850', 5., (math.radians(-90), 0, 0), .4)
            with grab() as o:
                for u in (1012, 1229):
                    q = G('sun')
                    x, z = X(u), Z(109)
                    q.lathe([(0, -.04), (.21, -.04), (.21, 0)], x, -.44, z, emit('#ffd23a', 7, 3.2), 24, 'y')
                    for k in range(10):
                        t = k * math.pi / 5
                        q.slab([(x + .25 * math.cos(t - .12), z + .25 * math.sin(t - .12)), (x + .36 * math.cos(t), z + .36 * math.sin(t)), (x + .25 * math.cos(t + .12), z + .25 * math.sin(t + .12))], -.46, -.44, emit('#ff9a2a', 7, 3))
                    q.build()
            f.awning(1004, 1042, 123, .8, .42, '#e8b82a', '#d8382c')
            f.awning(1084, 1238, 123, .8, .42, '#e8b82a', '#d8382c')
            rooms = [f.shop(a, b, 134, 198, mull=() if b - a < 40 else ((a + b) / 2,), depth=2.6, wall='#f0c870', floor=checker('#d8382c', '#f4e6c4', .4), base_mat=RE) for a, b in (WA, WB)]
            for s in rooms:
                s.lamps(120, '#ffe0a0')
                s.fill(50)
            s = rooms[1]
            s.pendants((s.x0 + .7, s.x1 - .7), 1.3, .5, 40, shade_='#e8b82a')
            for x in (s.x0 + .45, s.x0 + 1.55, s.x1 - .45):
                g.box(x - .30, x - .18, 1.0, 1.9, .3, 1.35, RE)
                g.box(x + .0, x + .5, 1.0, 1.8, .72, .77, flat('#f4efe4', .2)) if x < s.x1 - .6 else None
            geo.card(art2d.board(('SUNNY MEALS', 'BURGER 1.99', 'FRIES .79', 'EGGS 1.49'), '#c8302e', w=220, h=200), X(1024), Z(155), .84, .74, y=.36, glow=.5)
            person('towna', s.x0 + .85, 1.7, .05, 'talk', 1, dress=5)
            person('townc', s.x0 + 2.1, 1.75, .05, 'talk', 2, flip=True, dress=4)
            f.picture(sheet_note(('SMILE!', "IT'S THE RULE"), '#f4d84a', '#c8302e', w=230, h=120), 1024, 182, .84, .44, out=-.03)
            f.door(DR, w=1.16, h=2.30, style='shop', color='#d8302a', transom=.30, lit=True, glow='#ffd070', frame='#f4e6c4')
            geo.card(art2d.label('OPEN 24 HRS', '#c8302e', '#fff0b0', w=260, h=90), X(DR), Z(168), .72, .26, y=.10, glow=.5)
            q = G('grand noink')                                         # bunting under the cornice
            for i in range(24):
                x, z = X(1004 + i * 9.8), Z(60) - .10 - .22 * abs(math.sin(i * math.pi / 6))
                q.poly([(x, -.45, z), (x + .13, -.45, z - .26), (x + .26, -.45, z)], cloth(['#d8302a', '#f4d84a', '#f4efe4'][i % 3]))
            q.wire((X(1002), -.45, Z(60)), (X(1238), -.45, Z(60)), .15, .008)
            q.build()
            f.picture(sheet_note(('GRAND OPENING!',), '#d8302a', '#fff0b0', w=700, h=90, f=SLAB), 1120, 83, 4.6, .60, out=.46)
            light('AREA', (X(1120), -.5, Z(124)), 40, '#ffd070', 5., (math.radians(-20), 0, 0), .4)
            q = G('grill foot')
            for u in (1090, 1134):
                q.lathe([(.14, 0), (.19, .36), (0, .36)], X(u), -.30, 0, RE, 16)
                q.leaves(X(u), -.30, .34, .18, .4, leaf('#3a9a4a', '#6aba5a'), 50, .10)
            q.build()
        else:
            text('BELL', X(1022), Z(111.5), .50, paint('#c8b888', .6, .8, .9, under='#3f7a5c'), font=SLAB, y=-.11, ext=.004, width=X(34))        # the old name comes through
            text('MART', X(1183), Z(111.5), .50, paint('#c8b888', .6, .8, .9, under='#3f7a5c'), font=SLAB, y=-.11, ext=.004, width=X(38))
            g.box(X(1044), X(1160), -.38, -.10, Z(120), Z(100), RE)
            text('BRIGHTSIDE GRIL', X(1098), Z(110), .36, paint('#d8c890', .5, .5, .8, under='#8a6a5a'), font='Bungee-Regular.ttf', y=-.40, ext=.03, width=X(100))
            text('L', X(1155), Z(114.5), .36, paint('#d8c890', .5, .5, .8), font='Bungee-Regular.ttf', y=-.42, ext=.03, rot=-.6)
            f.picture(sheet_note(('GRAND',), '#a83a34', '#e8d8a0', w=260, h=90, f=SLAB), 1040, 85, 1.9, .60, -.14, out=.10)
            f.hole(*WA, 126, 200)
            s = f.shop(WB[0], WB[1], 126, 200, mull=((WB[0] + WB[1]) / 2,), depth=2., wall='#5a5460', floor=concrete('#4a4654'), base_mat=RE)
            s.lamps(60, '#a8b8e0')
            s.fill(16, '#c8d0f0')
            for k in range(3):                                           # chairs stacked for good
                x = s.x0 + .5 + k * .95
                g.box(x - .4, x + .4, .9, 1.4, .70, .76, wood('#6a4a3a'))
                g.box(x - .03, x + .03, 1.1, 1.2, 0, .7, iron())
                for q in (-.2, .2):
                    g.box(x + q - .15, x + q + .15, 1.0, 1.3, .76, .80, RE)
                    for w in (-.13, .13):
                        g.tube([(x + q + w, 1.1, .8), (x + q + w * 1.1, 1.1, 1.24)], .013, chrome(), 5)
            for a, b in ((X(WA[0]), X(WA[1])), (X(1149), X(1188))):
                n = 2
                for i in range(n):
                    w = (b - a) / n
                    g.box(a + i * w, a + (i + 1) * w - .02, -.03 - .01 * i, .03, Z(201), Z(125) - .05 * i, wood(['#b89462', '#a88050'][i], .8, .7, .7, .5, 'z'))
            f.picture(sheet_note(('BRIGHTSIDE', 'CLOSED.', 'LUCKY SPOON', 'OPEN', '6 A.M.'), '#a8845400', '#fffdf4', w=230, h=330, f=BEB), 1168.5, 160, 1.34, 1.95, .02, out=.065)
            g.quad(X(DR) - .7, X(DR) + .7, 2.2, 2.75, .5, flat('#241f33'))
            f.door(DR, w=1.16, h=2.30, style='panel', color='#6a3a6a', transom=.30, lit=False, frame='#d8c8a0')
            f.picture(sheet_note(('CITY OF', 'BELLWETHER', 'CLOSED BY', 'ORDER'), '#f0e8d0', '#a82a24', w=180, h=220), DR, 164, .50, .60, -.03, out=-.08)
            wk.links(g, [(X(DR) - .62, -.05, 1.25), (X(DR) - .2, -.02, 1.02), (X(DR) + .2, -.02, 1.02), (X(DR) + .62, -.05, 1.25)], .045)
            q = G('shut foot')
            st.bags(q, 1132, 218.4, 3)
            for k in range(3):
                q.box(X(1196 + k * 3), X(1214 + k * 3), -.24 + .05 * k, -.20 + .05 * k, 0, .9, CR)
            q.build()
    f.done()
    p = Face(1000, 1240, 56, name='w')
    p.pipe(1238.5, 62)
    p.g.build()
    q = G('mart roof')
    K.rng = random.Random(103)
    z = Z(56) - .35
    tank(q, 1200, SY(z, 1.2), 1.2, .55, 1.1, .8)
    aerial(q, 1040, SY(z, 1.), 1., 1.6)
    roofvent(q, 1100, SY(z, 1.2), 1.2, 'box')
    q.build()
    K.glow(1120, 116, 90, '#ffc850', .16, requires='brightside_open & !brightside_closed')
    K.rng = old


# ================================================================================================= Benny's Rec Center, x 1240..1560
def rec(K):
    BR = brick('#96584a', '#7c463e', '#a08a7c')
    CS = stone('#dccbab')
    f = Face(1240, 1560, 54, BR, trim=CS, name='rec')
    g = f.g
    for a, b in ((1240, 1254), (1356, 1378), (1422, 1446), (1516, 1560)):
        g.box(X(a), X(b), -.05, .02, 0, .62, stone('#a89c8c', blocks=(.7, .31)))
    f.quoins(mat=CS)
    # a stepped gable over the door, with the big half-round window of the gym in it
    for i, (a, b, y0, y1) in enumerate(((1340, 1460, 54, 42), (1354, 1446, 42, 30), (1370, 1430, 30, 18))):
        g.box(X(a), X(b), 0, .3, Z(y0), Z(y1), BR)
        for c, e in ((a, a + 14), (b - 14, b)) if i < 2 else ((a, b),):
            g.box(X(c) - .06, X(e) + .06, -.08, .36, Z(y1), Z(y1) + .13, CS)
    g.tube([(X(1400), .15, Z(18)), (X(1400), .15, Z(-14))], .03, metal('#c8c0b0', .5), 8)                      # flagpole
    xm, zc, R0 = X(1400), Z(92), 1.52
    for k in range(20):                                                  # lunette: laid on the wall, a lit pane and its bars
        t0, t1 = math.pi * k / 20, math.pi * (k + 1) / 20
        g.poly([(xm, -.03, zc), (xm + R0 * math.cos(t0), -.03, zc + R0 * math.sin(t0)), (xm + R0 * math.cos(t1), -.03, zc + R0 * math.sin(t1))], roomwall('#c8803a', '#ffb450', 1.7, zc - .6, zc + R0))
    g.ring(xm, 0, zc, R0, R0 + .24, -.13, .02, CS, 30, 0, math.pi)
    for t in (30, 60, 90, 120, 150):
        a = math.radians(t)
        g.tube([(xm + .5 * math.cos(a), -.05, zc + .5 * math.sin(a)), (xm + R0 * math.cos(a), -.05, zc + R0 * math.sin(a))], .025, paint('#2a4a7a', .5), 6)
    g.ring(xm, 0, zc, .47, .52, -.08, -.03, paint('#2a4a7a', .5), 20, 0, math.pi)
    g.ring(xm, 0, zc, 1.0, 1.05, -.08, -.03, paint('#2a4a7a', .5), 26, 0, math.pi)
    g.box(xm - R0 - .3, xm + R0 + .3, -.16, .02, zc - .14, zc, CS)
    f.windows([1264, 1302, 1498, 1536], 72, 18, 24, style='arch', lit=[1, 3], fill={0: 'nets', 1: 'fan', 2: 'curtain', 3: 'tv'}, head='stone')
    f.cornice(brackets=0, h=.32, proj=.28, mat=CS, u0=1240, u1=1338)
    f.cornice(brackets=0, h=.32, proj=.28, mat=CS, u0=1462, u1=1560)
    f.sign(1258, 1542, 103, 124, "BENNY'S REC CENTER", bg='#22386a', fg='#f8ecd0', depth=.24, fit=.62)
    for u in (1290, 1345, 1455, 1510):
        gooseneck(g, X(u), 0, Z(100), '#ffe2b0', 40)
    # ---- the door
    f.door(1400, w=1.24, h=2.30, style='double', color='#2f5fa8', transom=.36, lit=True, frame='#dccbab')
    for sd in (-1, 1):
        a, b = sorted((xm + sd * .74, xm + sd * .94))
        g.box(a, b, -.12, .02, 0, 2.78, CS)
        g.lathe([(.10, 0), (.12, .06), (.15, .32), (.05, .40), (0, .46)], xm + sd * .84, -.24, 2.06, iron(), 8)
        g.ball(xm + sd * .84, -.24, 2.22, .10, emit('#ffd890', 12, 4), 10)
        g.box(xm + sd * .84 - .02, xm + sd * .84 + .02, -.24, 0, 2.04, 2.08, iron())
        light('POINT', (xm + sd * .84, -.44, 2.2), 34, '#ffcf88', .1)
    g.box(xm - 1.12, xm + 1.12, -.18, .02, 2.78, 3.12, CS)
    text('EVERYBODY IN', xm, 2.95, .16, flat('#4a3a34'), font=BEB, y=-.185, ext=.004, width=1.35)
    g.box(xm - 1.1, xm + 1.1, -.30, .0, 0, .09, stone('#b8ac98'))
    # ---- left window: the gym
    IR = paint('#2a4a7a', .5, .4, .6)
    s = f.shop(1254, 1356, 134, 194, mull=(1288, 1322), frame=IR, depth=3.0, wall='#b8906a', floor=wood('#b07c48', .5, .4, .3), base_mat=BR)
    s.lamps(190, '#ffcf8a')
    s.fill(60)
    into(2.7, lambda: sf.trophy_shelf(K, 1260, 1290, 184, belt=False, power=0))
    geo.card(art2d.poster('fight'), X(1312), Z(182), .5, .7, y=2.95)
    living('boxer', 'townb', X(1304), 1.5, 0., 'punch_a', 3, 5., dress=3, clip=(1256, 1354, 135, 193), wait=[1.5, 5], glow=.35)
    person('towna', X(1341), 1.9, 0., 'guard', 0, flip=True, dress=4, glow=.35)
    q = G('bag')
    q.lathe([(0, 0), (.17, .02), (.19, .1), (.19, .85), (.15, .95), (0, .96)], X(1324), 1.45, 1.02, paint('#a83028', .4, .3, .4), 18)
    q.tube([(X(1324), 1.45, 1.95), (X(1324), 1.45, 3.0)], .018, steel(), 5)
    q.build()
    # ---- right window: soup night
    s = f.shop(1446, 1516, 134, 194, mull=(1481,), frame=IR, depth=2.6, wall='#8aa08a', floor=wood('#a8784a'), base_mat=BR)
    s.lamps(150, '#ffcf8a')
    s.fill(50)
    g.box(s.x0 + .3, s.x1 - .3, 1.3, 1.9, .74, .80, flat('#e8e0d0', .5))
    for k in range(5):
        x = s.x0 + .45 + k * .42
        if k == 2:
            g.lathe([(.19, 0), (.20, .30), (.18, .32), (0, .32)], x, 1.6, .80, metal('#c0c4cc', .3), 18)
        else:
            g.lathe([(.04, 0), (.10, .07), (.09, .07), (0, .02)], x, 1.5, .80, paint(['#c8483a', '#4a8a9a', '#d8a83a', '#f4f0e8', '#e8e0d0'][k], .3), 12)
    living('cook', 'townd', (s.x0 + s.x1) / 2 + .55, 2.0, 0., flip=True, dress=6, clip=(1448, 1514, 135, 193), wait=[4, 11], glow=.35)
    sf.banner(K, 1453, 1509, 141, 'SOUP. SIT.', h=.34, bg='#f0dca0', name=None)
    K.add_ambient('steam', 1476, 160, rate=.5)
    # ---- notices, the case beside the door, the ball court on the end wall
    f.picture(sheet_note(('YOUTH BOXING 6 PM', 'WED DANCE. FRI SOUP.', 'LOST: ONE GLOVE', 'FOUND: 40 GLOVES'), '#f4ecd4', '#2a3a5a', w=240, h=220), 1364.8, 168, .52, .60, out=.05)
    g.box(X(1364.8) - .29, X(1364.8) + .29, -.03, 0, Z(168) - .33, Z(168) + .33, wood('#7a4a2a'))
    if K.state != 'eli_gone_b':
        f.picture(art2d.poster('missing'), 1435.5, 168, .44, .60, .03, out=.02)
    chalk = flat('#ece6ee', .9)
    x0, x1 = X(1523), X(1555)
    for a, b, c, e in ((x0, x1, Z(140), Z(139)), (x0, x0 + .035, .62, Z(139)), (x1 - .035, x1, .62, Z(139)), (x0, x1, 1.62, 1.655)):
        g.box(a, b, -.006, 0, c, e, chalk)
    for k in range(2):
        g.ring((x0 + x1) / 2, 0, Z(155), .10 + .16 * k, .13 + .16 * k, -.006, 0, chalk, 24)
    f.picture(sheet_note(('RECORD: 212', 'BENNY, 1933', 'AGE 9'), '#00000000', '#ece6ee', w=200, h=140, f=MARK), 1539, 186, .80, .52, .02, out=.02)
    f.done()
    q = G('rec foot')                                                   # bikes of the youth boxing class
    st.bike(q, 1276, 217.4, c='#c83a34')
    st.bike(q, 1322, 217.4, c='#3a8a5a', flip=True, basket=False)
    q.lathe([(0, 0), (.12, .02), (.12, .22), (0, .24)], X(1514), -.24, 0, paint('#d8742a', .6, .3, .4), 16)
    pottery(q, X(1366), -.3, 0, .15, 'bush')
    pottery(q, X(1434), -.3, 0, .15, 'bush')
    q.build()
    q = G('rec roof')
    q.box(X(1240), X(1560), .3, 2.0, Z(54) - .45, Z(54) - .35, tar('#7a666a'))
    z = Z(54) - .35
    roofvent(q, 1262, SY(z, 1.3), 1.3, 'turbine')
    chimney(q, 1316, SY(z, 1.4), 1.4, .8, 1.4, 3, smoke=True)
    roofvent(q, 1486, SY(z, 1.3), 1.3, 'hood')
    aerial(q, 1530, SY(z, 1.), 1., 1.5)
    q.build()
    with grab() as o:
        q = G('flag noink')
        q.sheet(lambda u, v: (X(1401) + u * 1.05, .1 + .06 * math.sin(u * 7), Z(-12) - v * .55 - .05 * u), 12, 4, cloth('#c8302e', '#f0e6d0', .18))
        q.build()
    K.sprite('flag', 'sway', 1401, -12, o, amp=4, speed=1.6)
    K.glow(1400, 172, 40, '#ffd090', .16, rim=.4)
    K.glow(1305, 178, 40, '#ffc880', .10)


# ================================================================================================= the River Line, x 1560..1760
def viaduct(K):
    BK = brick('#4c3f4c', '#3b323f', '#5c5058', grime=1., soot=.5)
    BL = brick('#5a4a54', '#463a46', '#2c2630', w=.2, h=.12, soot=.5)
    CP = stone('#7a6c72')
    top, xm = 84, X(1660)
    x0, x1, zt, r_ = X(1560), X(1830), Z(top), 1.5
    zs, dp = 2.25, 5.0
    g = G('viaduct')
    for a, b in ((x0, xm - r_), (xm + r_, x1)):
        g.box(a, b, 0, 2.6, 0, zt, BK)
    n = 24
    for k in range(n):                                                  # masonry over the arch
        t0, t1 = math.pi - math.pi * k / n, math.pi - math.pi * (k + 1) / n
        xa, xb = xm + r_ * math.cos(t0), xm + r_ * math.cos(t1)
        g.slab([(xa, zs + r_ * math.sin(t0)), (xb, zs + r_ * math.sin(t1)), (xb, zt), (xa, zt)], 0, 2.6, BK)
    for q in range(3):                                                  # three rings of headers
        g.ring(xm, 0, zs, r_ + q * .14, r_ + q * .14 + .125, -.05 - .025 * q, .02, BL, 40, 0, math.pi)
        for sd in (-1, 1):
            a, b = sorted((xm + sd * (r_ + q * .14), xm + sd * (r_ + q * .14 + .125)))
            g.box(a, b, -.05 - .025 * q, .02, 0, zs, BL)
    # ---- through it: floor, track, the works in their own light
    g.box(xm - r_ - .2, xm + r_ + .2, 0, dp + .3, -.2, .004, asphalt('#7a5a58', .5, .3))
    for sd in (-1, 1):
        g.box(xm + sd * .72 - .035, xm + sd * .72 + .035, -.02, dp, .01, .12, metal('#e8b888', .25, .2, .2))
        a, b = sorted((xm + sd * r_, xm + sd * (r_ + .2)))
        g.box(a, b, 2.6, dp, 0, 4, BK)
    v = tunnel_view()
    geo.card(v, xm, 1.05, 3.3, 2.36, y=dp + .1, name='card noink').data.materials[0] = backdrop(v, 1.15)
    # ---- piers, string course, parapet
    for u in (1562, 1606, 1702, 1748):
        g.box(X(u), X(u) + .46, -.16, .02, 0, zt - .30, BK)
        g.box(X(u) - .05, X(u) + .51, -.22, .02, zt - .42, zt - .28, CP)
        g.box(X(u) - .05, X(u) + .51, -.22, .02, 0, .5, stone('#5c525a', blocks=(.56, .25)))
    g.box(x0, x1, -.26, .3, zt - .28, zt - .12, CP)
    g.box(x0, x1, -.10, .25, zt - .12, zt + .42, BK)
    g.box(x0, x1, -.16, .32, zt + .42, zt + .54, CP)
    # blind arch in the left pier: a shrine for the lamp man's tea; right pier: the score
    f = Face(1560, 1760, top, BK, name='viaduct cards')
    f.picture(art2d.stain(1, 'moss'), 1742, 180, 1.0, 2.0, out=.02)
    f.picture(art2d.stain(0, 'drip'), 1590, 130, .9, 2.4, out=.02)
    f.picture(sheet_note(('RAIL TUNNEL',), '#1e4a42', '#f0e6c8', w=520, h=84), 1660, 98.5, 2.9, .44, out=.17)
    f.picture(sheet_note(('LOW BRIDGE', "11 FT 6", 'IT MEANS IT'), '#f0c83a', '#241c28', w=220, h=200), 1591, 142, .72, .66, .02, out=.06)
    f.picture(sheet_note(('BRIDGE  14', 'TRUCKS  0'), '#00000000', '#f0ecf0', w=220, h=130, f=MARK), 1591, 170, 1.15, .68, -.03, out=.03)
    f.picture(art2d.graffiti('DOGS', 'tag', ('#e8584a', '#000', '#000'), 6), 1736, 160, .9, .4, .04, out=.03)
    f.picture(art2d.poster('greyline'), 1733, 184, .42, .58, .02, out=.03)
    f.lamp(1614, 130, 'cage', power=70)
    f.lamp(1709, 130, 'cage', power=70)
    f.g.build()
    # the scars of fourteen trucks along the crown
    for k in range(7):
        a = math.pi * (.36 + .045 * k)
        g.poly([(xm + 1.62 * math.cos(a), -.115, zs + 1.60 * math.sin(a)), (xm + 1.50 * math.cos(a + .05), -.115, zs + 1.50 * math.sin(a + .05)), (xm + 1.72 * math.cos(a + .07), -.115, zs + 1.70 * math.sin(a + .07))], flat('#75666e'))
    # ---- on top: ballast, signal gantry, the cabin
    g.box(x0, x1, .3, 2.6, zt - .1, zt + .02, gravel('#a89890'))
    zz, d = zt, .9
    I = metal('#4a4652', .5, .5, .6, .4)
    gx0, gx1 = X(1574), X(1652)
    for x in (gx0, gx1):
        for s in (-.10, .10):
            g.tube([(x + s, d, zz), (x + s, d, zz + 1.95)], .026, I, 6)
        for k in range(6):
            g.tube([(x - .10, d, zz + k * .33), (x + .10, d, zz + k * .33 + .30)], .012, I, 4)
    for z in (1.70, 1.95):
        g.tube([(gx0 - .12, d, zz + z), (gx1 + .12, d, zz + z)], .028, I, 6)
    for k in range(12):
        x = gx0 + (gx1 - gx0) * k / 12
        g.tube([(x, d, zz + 1.70), (x + (gx1 - gx0) / 24, d, zz + 1.95), (x + (gx1 - gx0) / 12, d, zz + 1.70)], .012, I, 4)
    for u in (1594, 1632):
        g.box(X(u) - .14, X(u) + .14, d - .12, d - .04, zz + 1.12, zz + 1.72, flat('#1c1822', .5))
        for z in (1.56, 1.28):
            g.lathe([(.085, 0), (.085, -.10), (.075, -.10), (.075, 0)], X(u), d - .12, zz + z, flat('#1c1822', .5), 14, 'y')
    g.lathe([(0, -.01), (.065, 0)], X(1594), d - .125, zz + 1.56, emit('#60ffa0', 12, 4), 12, 'y')
    text('RIVER LINE', X(1613), zz + 2.08, .22, flat('#e8dcc0'), font=BEB, y=d, ext=.02)
    g.build()
    with grab() as o:
        q = G('red signal')
        q.lathe([(0, -.01), (.065, 0)], X(1632), d - .125, zz + 1.28, emit('#ff4030', 16, 4.5), 12, 'y')
        q.build()
    K.flicker('signal', (1620, 1644, SY(zz + 1.8, d), SY(zz + 1.0, d)), o, 'blink', period=1.6, duty=.55)
    K.glow(1632, SY(zz + 1.28, d), 20, '#ff5040', .2, link='signal')
    # the signal cabin: tea at every hour
    c = Face(1692, 1748, 42, paint('#5a7a5c', .6, .5, .7, under='#a89878'), d=.6, thick=.12, base=zt + .1, trim=paint('#e8dcc0', .5, .4, .6), name='cabin')
    s = c.shop(1697, 1743, 47, 66, mull=(1708.5, 1720, 1731.5), frame=paint('#e8dcc0', .5, .3, .5), depth=1.4, wall='#c89a5a', zf=zt + .1, headroom=.05)
    s.lamps(46, '#ffc070')
    living('cabin', 'townc', X(1713), 1.3, Z(66, .6) - 1.10, dress=7, clip=(1698, 1742, 47, 66), wait=[5, 14], glow=.5)
    c.g.box(X(1688), X(1752), .4, 2.3, Z(42, .6), Z(42, .6) + .08, slate())
    c.g.slab([(X(1688), Z(42, .6) + .08), (X(1752), Z(42, .6) + .08), (X(1742), Z(42, .6) + .5), (X(1698), Z(42, .6) + .5)], .5, 2.3, slate())
    c.done()
    q = G('cabin things')
    q.lathe([(.055, 0), (.055, .8)], X(1738), 1.2, Z(36, 1.2), iron(), 8)
    for u in (1575, 1684, 1757):                                        # wires of the line
        q.tube([(X(u), 1.9, zt), (X(u), 1.9, Z(10, 1.9))], .035, I, 6)
        q.box(X(u) - .4, X(u) + .4, 1.88, 1.92, Z(16, 1.9), Z(16, 1.9) + .05, I)
    for z in (17, 21):
        q.wire((X(1500), 1.9, Z(z - 1, 1.9)), (X(1830), 1.9, Z(z, 1.9)), .12, .009)
    q.build()
    light('AREA', (xm, 2.6, 2.2), 260, '#ff9c50', 2.8, (math.radians(-78), 0, 0), 2.6)                   # and it lies on the cobbles in front
    if K.state == 'tunnel_gate':
        old = own(K, 5)
        q = G('tunnel gate')
        wk.fencegate(q, 1620, 1700, 126, 211.5, chain=True, sign=None, barb=2, d=.28)
        q.build()
        geo.card(sheet_note(('NO ENTRY', 'BELLWETHER RAIL', 'NOT EVEN BRIEFLY'), '#f0ead8', '#b82a24', w=260, h=170), X(1660), Z(166, .2), 1.15, .75, y=.16)
        K.rng = old
    K.add_ambient('drip', 1640, 114, rate=.4)
    K.glow(1660, 176, 54, '#ffa860', .16, rim=.5)


# ================================================================================================= ground, overhead, foreground
def ground(K):
    st.pavement(K)
    st.dashes(K, 299.5, None, 1560)
    for u in (97, 397, 690, 1077, 1377):
        st.drain(K, u)
    st.manhole(K, 250, 318)
    st.manhole(K, 905, 286, steam=True)
    st.kerb_color(K, 497, 600, c='#d8a83a')
    st.kerb_color(K, 676, 792, c='#d8a83a')
    st.patch(K, 160, 280, 74, 15)
    st.patch(K, 860, 324, 60, 14)
    st.patch(K, 1300, 276, 82, 16)
    st.puddle(K, 350, 330, 34, 7)
    st.puddle(K, 1070, 326, 46, 9)
    st.puddle(K, 1560, 276, 30, 6)
    for i, (u, y, w) in enumerate(((722, 266, 26), (760, 290, 18), (560, 272, 22))):
        st.splat(K, u, y, w, w * .3, i=i)
    st.splat(K, 742, 230, 22, 5, i=1, z=0.)
    geo.floor_card(hands(), X(640), D(230), 1.15, 1.15, .005, name='floor noink flat')
    geo.floor_card(chalk_ring(), X(1476), D(231.5), 2.15, 2.0, .005, name='floor noink flat')           # the youth class was here
    st.chalk(K, 'heart', 128, 232, 13, 9, '#ff9ac0')
    st.chalk(K, 'hopscotch', 332, 231, 52, 16)
    # the old siding: rails in setts, from the arch into the lane
    g = G('siding noink')
    for sd in (-1, 1):
        x = X(1660) + sd * .72
        g.box(x - .04, x + .04, D(243.6), .02, 0, .012, metal('#a89890', .35, .4, .4))
        g.box(x - .04, x + .04, D(326, ROAD), D(252, ROAD), ROAD, ROAD + .012, metal('#a89890', .35, .4, .4))
    g.build()
    for u in (92, 288, 482, 802, 1000, 1242, 1562, 1612, 1708, 1750):
        st.weeds(K, u, 10, 8)
    st.litter(K, 0, 1760, 150, ('wall', 'gutter', 'gutter', 'low'))
    st.leaves_(K, 990, 236, 16, 60)


def overhead(K):
    g = G('cables')
    for a, b, sag in (((480, 78, -.1), (800, 74, -.1), .5), ((800, 74, -.1), (1000, 66, -.12), .3), ((1000, 66, -.12), (1240, 70, -.1), .4)):
        g.wire((X(a[0]), a[2], Z(a[1], a[2])), (X(b[0]), b[2], Z(b[1], b[2])), sag, .010)
    g.build()


def front(K):
    from kit import props as kp
    with grab() as o:                                                    # Mara's tow truck, home between two jobs
        vh.tow_truck(K, 560, 384, face=-1, beacon=None, hook=None, lit=False, wall=None, power=0)
    K.front('tow', [(560, 384)], o, parallax=1.25)
    with grab() as o:
        g = G('fg tyres')
        for k in range(4):
            g.lathe([(.19, 0), (.33, .02), (.35, .11), (.33, .20), (.19, .22), (.18, .11)], X(812) + .04 * (k % 2), D(386), k * .22, flat('#2a2830', .8), 24)
        g.lathe([(.19, 0), (.33, .02), (.35, .11), (.33, .20), (.19, .22), (.18, .11)], X(840), D(384), 0, flat('#2a2830', .8), 24)
        g.build()
    K.front('tyres', [(812, 388)], o, parallax=1.25)
    with grab() as o:
        g = G('fg coupe')
        kp.car(g, X(250), D(374), '#4a7a6a', kind='hatch')
        g.build()
    K.front('hatch', [(250, 386)], o, parallax=1.25)
    with grab() as o:
        g = G('fg pickup')
        kp.car(g, X(1470), D(374), '#8a5a3a', kind='sedan', flip=-1)
        g.build()
    K.front('sedan', [(1470, 386)], o, parallax=1.25)
    with grab() as o:
        g = G('fg meter')
        st.meter_post(g, 1010, 384)
        g.build()
    K.front('meter', [(1010, 384), (1240, 384)], o, parallax=1.3)
    st.fg_plants(K, [(20, 392)], 2.0, parallax=1.3)
    st.fg_rail(K, [(1700, 392)], 3.6, parallax=1.3)


def build(K):
    ground(K)
    rowhouses(K)
    washing_across(K)
    garage(K)
    clockhouse(K)
    alvarez(K)
    mart(K)
    rec(K)
    viaduct(K)
    overhead(K)
    front(K)
    # the River Line: runs behind all roofs of the lane and across the viaduct (its wheels stay behind the parapet)
    K.add_life('train', y=84, file='../_life/train2_el.webp', density=3, interval=[16, 32], parallax=.98)
    K.add_life('birds', y=[6, 40], rate=.06)
    K.add_life('pigeons', x=80, y=229.3, count=4)
    K.add_life('pigeons', x=800, y=233, count=4)
    K.add_ambient('leaves', 900, 290, w=500)
    if K.state:                                             # what has a condition of its own is noted down once, with the empty picture: make.py would add it again for every state
        for q in (K.glows, K.ambient):
            q[:] = [e for e in q if 'requires' not in e and 'unless' not in e]
