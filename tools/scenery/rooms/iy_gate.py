"""Yard Gate: the gate of the giant.

The one picture: a lettered iron arch, and behind it, far too big for it, the blast furnace MARTHA with her fire showing under the letters. A coal
conveyor climbs out of the roof of Shed 3, crosses the whole sky and ends over the factory on the right; below it a tip that glows on its rim.
The light: cold blue dusk from the upper left, the last ember of the sun only on what stands high; everything warm comes out of doors and windows.

Left to right, and what the walls tell:
* The gate. The works clock stopped at 3:40, the hour of the walkout. Under it DAYS SINCE THE LAST ACCIDENT, and a chalked nought (`day_one`: when
  Otto is beaten somebody dares to write a 1). The gatekeeper still writes down everybody who comes, which is nobody. A Greyline notice on
  his hut, a union bill pasted over its corner.
* Shed 3. Engine No. 3 has been waiting for a spare part for weeks: plaster on her nose, a card from her friends, and on the wall BACK MONDAY, struck out,
  MONDAY, struck out, MONDAY. NO WORK TODAY says Otto's board; `hiring` turns it round.
* The shelf with the lunch pails, one for each man of the shift. The last one is RAY's. He has been gone for years; somebody keeps it polished and
  puts a flower on it. On the factory wall the old question, scrubbed and still readable: WHERE IS RAY?
* The scrap yard. BEWARE OF DOG, HE IS UNION. The dog is welded together from pipes and gears; he has a bowl and a real bone. The crane LADY LUCK
  only ever catches bathtubs; two lie on the heaps already, and a crow has moved into the third.
* The factory of the Bellwether Iron & Steel Co.: SOLD (`not_sold`: NOT), one window behind new grey plywood, geraniums in a fire bucket."""
import math
import random

from PIL import Image, ImageDraw

from district import ironworks
from kit import art2d
from kit import life as lf
from kit import skyline as sk
from kit import skyworks as sw
from kit import street as st
from kit import works as wk
from kit.arch import *
from kit.works import Shed, struct, tin
from scn.all import *

PREVIEW = ['nico', 'yard_brawler', 'townb', 'yard_heavy', 'tess', 'townc']
LAYERS = ironworks.pick('sky', 'far')                   # the giants behind the wall belong to the room itself
STATES = dict(
    hiring=dict(region=(298, 346, 146, 208), requires='boss_otto'),                # "I start Monday. Real shift, real pay."
    day_one=dict(region=(252, 298, 128, 172), requires='boss_otto'),               # the first day without an accident
    not_sold=dict(region=(1386, 1458, 142, 206), requires='boss_otto'),            # Local 9 has been here with a brush
    stays_open=dict(region=(174, 204, 184, 215), requires='boss_otto'),            # ... and with paper and paste, over Greyline's notices
    hired_back=dict(region=(1262, 1292, 156, 194), requires='boss_otto'),
    eli_gone_a=dict(region=(12, 38, 142, 182), requires='boss_rook'),              # Eli is home: nobody needs the posters any more
    eli_gone_b=dict(region=(1230, 1256, 152, 194), requires='boss_rook'),
)
# two tongues of the last light on the yard, soft and far from the walls
SUNLIT = [(560, 800, 296, 338), (1180, 1400, 300, 340)]
CREAM, INK, RED, SLATE = '#ece4d0', '#1c1a22', '#b8342a', '#5a6678'
SLAB, CAPS, HAND, NARROW = 'AlfaSlabOne-Regular.ttf', 'BebasNeue-Regular.ttf', 'PermanentMarker-Regular.ttf', 'BarlowCondensed-Bold.ttf'
RUST = '#7a4426'


def SHADE(K):
    """the ember only touches the arch, the ridge of the shed, the crane and the head of the factory"""
    return [(-140, 74), (300, 74), (301, 78), (700, 78), (701, 104), (1099, 104), (1100, 58), (1300, 50), (1760, 62)]


@art2d.cached
def note(rows, bg='#f4efe4', w=200, h=140, border=None, nails=False, strike=(), dirt=0):
    """a plain sign: rows = (text, font, size, line, colour); strike = lines crossed out by hand"""
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=max(3, w // 60))
    for t, f, s, y, c in rows:
        d.text((w / 2, y), t, font=art2d.fit(d, t, f, w - 28, s), fill=c, anchor='mm')
    for y in strike:
        d.line((w * .14, y + 5, w * .88, y - 6), fill='#e8a05a', width=max(5, h // 26))
    if nails:
        for x, y in ((12, 12), (w - 13, 12), (12, h - 13), (w - 13, h - 13)):
            d.ellipse((x - 5, y - 5, x + 5, y + 5), fill='#6a5a50')
    return im


@art2d.cached
def scrubbed(t, w=560, h=120, c='#e4dccb', v=1):
    """an old question on a wall, scrubbed again and again"""
    im = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(im)
    d.text((w / 2, h / 2), t, font=art2d.fit(d, t, HAND, w - 20, 100), fill=215, anchor='mm')
    r = random.Random(4)
    for _ in range(26):                                                     # strokes of the brush
        x, y, q = r.uniform(0, w), r.uniform(0, h), r.uniform(30, 90)
        d.line((x, y, x + q, y - q * .3), fill=0, width=r.choice((2, 3, 4)))
    o = Image.new('RGBA', (w, h), c)
    o.putalpha(im)
    return o


@art2d.cached
def sold(over=False, w=330, h=236, v=2):
    """the company's board; over = Local 9 has corrected it"""
    im = Image.new('RGBA', (w, h), '#dcdad0')
    d = ImageDraw.Draw(im)
    d.rectangle((0, h - 58, w, h), fill='#3a4c70')
    d.rectangle((4, 4, w - 5, h - 5), outline='#3a4c70', width=5)
    d.text((w / 2, 34), 'greyline dev.', font=art2d.fit(d, 'greyline dev.', NARROW, w - 60, 48), fill=SLATE, anchor='mm')
    d.polygon([(16, 74), (w - 16, 62), (w - 16, 160), (16, 170)], fill='#b8342a')
    d.text((w / 2, 116), 'SOLD', font=art2d.fit(d, 'SOLD', SLAB, w - 70, 92), fill='#f4efe4', anchor='mm')
    d.text((w / 2, h - 31), 'LOFTS WITH FURNACE VIEW', font=art2d.fit(d, 'LOFTS WITH FURNACE VIEW', NARROW, w - 36, 36), fill='#e8e4da', anchor='mm')
    if over:                                                                # a brush of yellow over the name, a red bill over the promise
        d.rounded_rectangle((26, 10, w - 30, 62), 10, fill='#e8c23a')
        d.text((w / 2, 37), 'NOT', font=art2d.fit(d, 'NOT', SLAB, w - 80, 58), fill='#1c1a22', anchor='mm')
        d.rectangle((12, h - 54, w - 10, h - 8), fill='#f0e8d4')
        d.text((w / 2, h - 31), 'SAYS LOCAL 9', font=art2d.fit(d, 'SAYS LOCAL 9', HAND, w - 50, 44), fill='#a8281e', anchor='mm')
    return im


def board(g, path, u, y, w, h, d, rot=0., frame=None, name='card sharp', fade=.08):
    """a picture on a board that hangs d metres in front of the wall"""
    x, z = X(u), Z(y, d)
    if frame:
        g.box(x - w / 2 - .03, x + w / 2 + .03, d - .03, d, z - h / 2 - .03, z + h / 2 + .03, frame)
        d -= .034
    return card(path, x, z, w, h, y=d - .006, rough=.7, fade=fade, rot=rot, name=name)


# ================================================================================================= behind the wall
def behind(K):
    """MARTHA behind the gate, RUTH over the roof of Shed 3, the conveyor across the sky, the tip, and Rail Street very small"""
    for u, fn, k, y, seed, o in (
            (392, sw.blast_furnace, .5, 15., 5, dict(top=-6, side=-1, stoves=2, label=None, power=40.)),
            (114, sw.blast_furnace, .72, 9.2, 3, dict(top=-20, label='MARTHA', power=110., stoves=3)),
            (896, sw.slag_heap, .70, 8.6, 7, dict(w=330, top=86, power=80.)),
            (772, sw.terrace, .5, 7.6, 4, dict(w=84, top=112, n=4, step=.04)),
            (640, sw.stack, .6, 12., 6, dict(top=6, z=0., w=.22, label=None)),
            (1190, sw.stack, .6, 9., 8, dict(top=-12, z=0., w=.24, label=None)),
            (1560, sw.stack, .8, 3.4, 9, dict(top=-22, z=0., w=.42, label='BIW')),
            (868, sw.conveyor, .72, 5.2, 11, dict(w=440, top=10, low=84, label='COAL')),
            (724, sw.yard_lamps, .6, 6.8, 12, dict(w=60, n=1, h=1.9, power=10.))):
        g = G('works')
        fn(g, X(u), random.Random(seed), k, y=y, **o)
        g.build()
    # the house of the Hendersons on Rail Street: four walls, no roof, soot over the windows
    g, y = G('burnt house'), 7.4
    b, z = brick('#4a3634', '#382a2c', soot=.9), 1.05
    x0, x1 = X(706), X(727)
    g.holes(x0, x1, 0, z, [(x0 + .13, x0 + .30, .58, .84), (x1 - .30, x1 - .13, .58, .84), (x0 + .16, x0 + .32, 0, .36)], y, y + .06, b)
    g.slab([(x0, z), (x0 + .25, z), (x0 + .14, z + .20), (x0, z + .32)], y, y + .06, b)
    for i, h in enumerate((.42, .30, .36, .12)):
        g.rod((x0 + .14 + i * .16, y + .1, z - .1), (x0 + .24 + i * .16, y + .1, z + h), .016, flat('#1a161c'), 5)
    g.box(x1 - .12, x1, y, y + .16, z, z + .5, b)
    g.build()
    # when they tap MARTHA the whole cast house and the smoke over it light up
    H = Z(-20, 9.2)
    with grab() as o:
        sw.halo(X(114), .14 * H, .50 * H, '#ff7a2a', .34, 4.6, flat_=.7)
        light('POINT', (X(114), 4.9, .9), 130, '#ff7a30', .5)
    K.flicker('tapping', (52, 176, 66, 160), o, 'slow', every=[7, 16])
    K.glow(114, 122, 60, '#ff7a30', .12, 'flame')
    # freight on the embankment beyond the works
    K.add_life('train', y=127, file='../_life/train2_freight.webp', density=3, interval=[26, 48], parallax=.35, scale=.5)


# ================================================================================================= the gate, x 0..300
def gate(K):
    wk.works_gate(K, 10, 290, 48, open=(0., 58.), power=60)
    wk.gatehouse(K, 'hut', 174, 226, 148, color='#7c4438', power=75, who='townb')
    g = G('gate things')
    # right pier: the clock and the board
    wk.works_clock(g, 275, 114, .36, (3, 40), d=-.43, lit=.22)
    wk.accident_board(g, 275, 150, days=1 if K.state == 'day_one' else 0, w=1.0, d=-.43, head=('DAYS SINCE', 'LAST ACCIDENT'))
    if K.state == 'day_one':                                                # one straight stroke of chalk, a little too big for the box
        card(note((('1', SLAB, 128, 66, '#f4f0e8'),), bg='#1e2226', w=140, h=132, border='#c8b890'), X(275), Z(150, -.43) - .135, .36, .33, y=-.475, name='card sharp')
    # left pier: the poster, the enamel plate
    wk.notice(g, 'hat', 25, 126, .74, d=-.43, rot=.03)
    if K.state != 'eli_gone_a':
        card(art2d.poster('missing'), X(25), Z(162, -.43), .50, .70, y=-.445, rot=-.04, fade=.10, name='card sharp')
    # the hut: Greyline's notice, and what the union thinks of it
    if K.state == 'stays_open':
        card(note((('LOCAL 9', SLAB, 44, 34, RED), ('GATE STAYS', NARROW, 46, 84, INK), ('OPEN', SLAB, 74, 144, INK)), bg='#f4ecd4', w=200, h=200, border=RED), X(189), Z(200, -.26), .64, .64, y=-.275, rot=-.04, name='card sharp')
    else:
        card(note((('NOTICE', SLAB, 46, 34, INK), ('GATE CLOSES', NARROW, 40, 82, INK), ('FOR GOOD', NARROW, 40, 120, INK), ('greyline', NARROW, 44, 168, SLATE))[:4], w=200, h=200, border=SLATE),
             X(189), Z(200, -.26), .62, .62, y=-.275, rot=.02, name='card sharp')
    card(note((('LOCAL 9', SLAB, 44, 34, CREAM), ('MEETS', CAPS, 40, 80, CREAM), ('THURSDAY', CAPS, 46, 118, '#f0c860')), bg='#a83a2c', w=180, h=150),
         X(209), Z(197, -.26), .56, .47, y=-.284, rot=-.09, name='card sharp')
    # his chair, his radio, and a flask: the shift is long when nobody comes
    st.chair(g, 236, 216.5, '#4a6a5a', kind='folding')
    st.boombox(g, X(236), -.30, .50, '#5a4a42')
    # what lies at the foot of the piers
    pottery(g, X(160), -.12, 0, .16, 'dead')
    st.boxes(g, 164, 215.5, 1)
    g.build()
    wk.windsock(K, 'sock', 48, 52, d=.4, pole=.7, k=.9)
    for u in (12, 44, 60, 140, 168, 258, 292):
        st.weeds(K, u, 8, 9)
    q = G('gate bulb')                                                      # a lamp over the leaf that is always shut (steady: MARTHA flickers behind it)
    q.ball(X(150), -.12, Z(77), .06, emit('#ffd090', 16, 4.), 10)
    q.lathe([(.15, .06), (.05, .16), (0, .17)], X(150), -.12, Z(77), paint('#2f5a4c', .5, .4, .6), 12)
    q.build()
    light('POINT', (X(150), -.4, Z(82)), 45, '#ffbe70', .07)


# ================================================================================================= Shed 3, x 300..700
def engine(K, g, u, d0):
    """engine No. 3 looks out of her bay and does not feel well"""
    x, red, cr, dk = X(u), paint('#a83428', .4, .3, .55, under='#4a3030'), paint('#e0d2ac', .4, .3, .5), iron()
    hw = .98
    for sd in (-1, 1):                                                      # wheels, buffers, steps
        g.lathe([(0, -.05), (.40, -.05), (.40, .05)], x + sd * .70, d0 + .30, .42, dk, 20, 'y')
        g.lathe([(.07, 0), (.07, -.22), (.20, -.23), (.20, -.27), (0, -.29)], x + sd * .66, d0, .98, steel(), 18, 'y')
    g.box(x - hw - .08, x + hw + .08, d0, d0 + .12, .76, 1.20, wk.hazard(pitch=.3))
    g.box(x - hw, x + hw, d0 + .02, d0 + 1.2, 1.20, 1.28, dk)
    prof = [(x - hw + .04, 1.28), (x + hw - .04, 1.28), (x + hw - .04, 2.26), (x + hw - .24, 2.46), (x - hw + .24, 2.46), (x - hw + .04, 2.26)]
    g.slab(prof, d0 + .10, d0 + 1.0, red)
    g.box(x - hw + .02, x + hw - .02, d0 + .085, d0 + .1, 1.50, 1.60, cr)
    for k in range(6):                                                      # radiator: her mouth, a little crooked
        g.box(x - .34, x + .34, d0 + .07, d0 + .1, 1.66 + k * .055, 1.69 + k * .055, dk)
    g.box(x - hw + .02, x + hw - .02, d0 + 1.0, d0 + 2., 1.28, 3.02, red)    # the cab with two sleepy windows
    g.box(x - hw - .06, x + hw + .06, d0 + .92, d0 + 2.1, 3.02, 3.10, paint('#5a5a60', .5, .3, .6))
    for sd in (-1, 1):
        a = x + sd * .48
        g.box(a - .32, a + .32, d0 + .975, d0 + .99, 2.52, 2.94, dk)
        g.box(a - .28, a + .28, d0 + .96, d0 + .97, 2.56, 2.90, emit('#ffcf8a', 1.2, .9))
        e = x + sd * .58                                                    # head lamps with their lids half shut
        g.lathe([(.23, .02), (.23, -.10), (.19, -.12)], e, d0 + .10, 2.12, steel(), 22, 'y')
        g.lathe([(.19, -.085), (0, -.10)], e, d0 + .10, 2.12, emit('#ffe2a0', 2.6, 2.1), 22, 'y')
        g.slab([(e + .21 * math.cos(t), 2.13 + .21 * math.sin(t)) for t in (math.pi * k / 10 for k in range(11))], d0 - .05, d0 - .01, red)
    for a in (.7, -.7):                                                     # the plaster on her nose
        s, c = math.sin(a), math.cos(a)
        g.poly([(x - .02 + c * p - s * q, d0 + .060 - .003 * (a > 0), 1.92 + .18 + s * p + c * q) for p, q in ((-.19, -.055), (.19, -.055), (.19, .055), (-.19, .055))], flat('#e8b898', .8))
    text('3', x, 2.36, .20, flat('#e8dcc0', .6), SLAB, y=d0 + .09, ext=.004, bev=0, name='text sharp')
    card(note((('GET WELL', HAND, 50, 40, '#b8342a'), ('SOON', HAND, 50, 96, '#b8342a')), w=190, h=130, border='#e0a040'), x + .06, .98, .50, .34, y=d0 - .02, rot=.07, name='card sharp')


def shed(K):
    f = Shed(300, 700, 84, '#5c6a80', other='#7c8896', rust=.5, low=brick('#6c4440', '#55383a'), name='shed 3')
    wk.wallname(f, 'SHED 3', 354, 101, .64, wear=.32)
    wk.panes(f, 372, 122, 52, 30, lit='#ffb868', e=.9, power=16, broken=.14)
    x0, x1, z1 = wk.bay(K, f, 450, 550, 114, open=.84, fill='lamps', color='#7a3a34', number='3', power=170, glow='#ffb868', name='bay', wicket=False, who=0)
    engine(K, f.g, 492, .62)
    # the fitter has everything he needs but the part
    living('fitter', 'towna', X(533), .55, 0, anim='talk', clip=(520, 546, 150, 213), wait=[2, 7], dress=5)
    q = G('hand lamp')                                                      # on its hook; steady, because the fitter moves in its light
    q.wire((X(533), .3, z1), (X(529), .3, Z(140, .3)), .05, .010, rubber())
    q.ball(X(529), .3, Z(143, .3), .07, emit('#fff0c8', 20, 4.6), 10)
    q.build()
    light('POINT', (X(529), .1, Z(143, .3)), 50, '#ffe0a8', .06)
    # right of the bay: the shelf of the shift
    wk.panes(f, 622, 116, 40, 26, lit='#ff9a48', fire=True, power=18, broken=.05)
    d, r = -.05, random.Random(8)
    zs, a, b = Z(176, d), X(590), X(654)
    f.g.box(a, b, d - .32, d, zs - .05, zs, wood('#7a5a3c'))
    f.g.box(a, b, d - .345, d - .32, zs - .24, zs + .01, wood('#6a4a34'))
    pails = (('#5a7a98', 'GUS'), ('#a8503a', 'HANK'), ('#4f7a5c', 'LOU'), ('#a88a3a', 'BO'), ('#e4e8ec', 'RAY'))
    for i, (c, n) in enumerate(pails):
        x, m = a + .24 + i * .452, paint(c, .25 if n == 'RAY' else .45, 0. if n == 'RAY' else .4, .0 if n == 'RAY' else .5)
        w, h = .165, .25 + .03 * (i % 2)
        f.g.box(x - w, x + w, d - .29, d - .06, zs, zs + h, m)
        f.g.prism([(d - .29, zs + h), (d - .06, zs + h), (d - .10, zs + h + .10), (d - .25, zs + h + .10)], x - w, x + w, m)
        f.g.box(x - w - .004, x + w + .004, d - .296, d - .06, zs + h - .02, zs + h + .005, iron())
        f.g.tube([(x - .07, d - .17, zs + h + .09), (x - .06, d - .17, zs + h + .16), (x + .06, d - .17, zs + h + .16), (x + .07, d - .17, zs + h + .09)], .012, iron(), 5)
        card(note(((n, CAPS, 78, 36, INK),), bg='#efe6cc', w=130, h=68), x, zs - .115, .40, .21, y=d - .352, name='card sharp')
    xr, zd = a + .24 + 4 * .452, zs + .50                                   # Ray's: a daisy stands on it, in an egg cup
    f.g.lathe([(.03, 0), (.045, .07), (.03, .07)], xr - .10, d - .17, zs + .34, flat('#c8542a', .4), 10)
    f.g.tube([(xr - .10, d - .17, zs + .40), (xr - .09, d - .18, zd)], .010, flat('#5a8a4a'), 5)
    for k in range(8):
        t = k * math.pi / 4
        f.g.ball(xr - .09 + .062 * math.cos(t), d - .19, zd + .062 * math.sin(t), .034, flat('#f4f0e4'), 7)
    f.g.ball(xr - .09, d - .225, zd, .036, flat('#f0c040'), 7)
    f.door(684, w=.86, h=2.05, style='steel', color='#3f5c56', transom=0, frame='#39434f', sign='STAFF')
    with grab() as o:                                                       # the lamp over the staff door has a loose contact
        f.lamp(684, 142, 'cage', power=46)
    K.flicker('staff lamp', (668, 700, 128, 226), o, 'buzz', every=[7, 18])
    f.pitched(62, drops=(306, 582))
    wk.lantern(K, f.g, 410, 590, 48, 61, smoke=2)
    f.done()
    # left wall: Otto's board, the engine's timetable, clocking in
    g = G('shed wall')
    if K.state == 'hiring':
        rows = (('NOW', SLAB, 60, 38, CREAM), ('HIRING', SLAB, 60, 96, '#f4d070'), ('REAL SHIFT', NARROW, 46, 150, CREAM), ('REAL PAY', NARROW, 46, 194, CREAM), ('LOCAL 9', NARROW, 36, 234, '#f4d070'))
        board(g, note(rows, bg='#2f6248', w=220, h=260, border=CREAM), 322, 176, 1.08, 1.28, -.06, .0, wood('#8a6a48'))
    else:
        rows = (('NO', SLAB, 64, 38, RED), ('WORK', SLAB, 64, 96, RED), ('TODAY', SLAB, 60, 152, RED), ('OR TOMORROW', NARROW, 40, 200, INK), ('O. KRAGG', HAND, 38, 236, INK))
        board(g, note(rows, bg='#d8cdb4', w=220, h=260, nails=True), 322, 176, 1.08, 1.28, -.06, .035, wood('#6a5a48'))
    board(g, note((('No. 3', SLAB, 46, 28, CREAM), ('BACK MONDAY', HAND, 44, 76, '#f0ece4'), ('MONDAY', HAND, 44, 120, '#f0ece4'), ('MONDAY', HAND, 44, 164, '#f0ece4')),
                  bg='#26302e', w=230, h=190, strike=(76, 120)), 422, 146, 1.0, .82, -.24, -.02, wood('#6a4a34'))
    wk.time_clock(g, 372, 182, racks=2)
    wk.flue(K, g, 330, 74, 1.0, 1.5)
    wk.flue(K, g, 660, 76, .9, 1.1, r=.12, cap='hood', smoke=.4)
    wk.notice(g, 'gloves', 566, 160, .70, d=-.24)
    # at the foot of the wall
    wk.wheelsets(g, 432, 217, n=1, r=.44, chalk=('SINGS FLAT',))
    st.crates(g, 582, 216.5, 2, ('#4a6a78', '#8a4a3a'))
    st.bike(g, 622, 216.5, c='#3a7a6a')
    g.build()
    K.glow(500, 168, 50, '#ffb868', .16, rim=.5)
    K.glow(684, 150, 24, '#ffc878', .12, link='staff lamp')
    for u in (304, 352, 400, 590, 640, 702):
        st.weeds(K, u, 7, 9)


# ================================================================================================= the scrap yard, x 700..1100
def bathtub(g, x, y, z, k=1.):
    """cast iron, enamelled, four feet: the crane likes it"""
    en, ir = paint('#e6e6e0', .25, .3, .5, under='#5a5058'), iron()
    out = [(-.78, .52), (-.74, .20), (-.60, .04), (-.40, 0), (.50, 0), (.66, .06), (.76, .24), (.84, .56)]
    n0 = len(g.v)
    g.slab([(x + a * k, z + b * k) for a, b in out], y - .30 * k, y + .30 * k, en)
    g.tube([(x - .80 * k, y - .32 * k, z + .54 * k), (x + .86 * k, y - .32 * k, z + .57 * k)], .035 * k, en, 8)
    for a in (-.5, .54):
        g.lathe([(.03, -.14 * k), (.06, -.10 * k), (.035, .02)], x + a * k, y - .24 * k, z, ir, 8)
    g.tube([(x + .72 * k, y - .1, z + .55 * k), (x + .72 * k, y - .1, z + .74 * k), (x + .60 * k, y - .1, z + .74 * k)], .025 * k, brass(), 6)
    return n0


def crane(K):
    """scrap crane on its tracks: cab with a light in it, lattice jib, magnet"""
    d, g = 3.0, G('scrap crane')
    x, yl, dk = X(1026), paint('#41706e', .5, .5, .7, under=RUST), iron()
    for sd in (0, .9):
        g.box(x - 1.15, x + 1.15, d + sd, d + sd + .35, 0, .56, dk)
        for k in range(5):
            g.lathe([(0, -.03), (.19, -.03), (.19, .02)], x - .88 + k * .44, d + sd, .28, struct('#5a4a44', .7), 12, 'y')
    g.box(x - .5, x + .5, d + .2, d + 1., .56, .74, dk)
    g.box(x - .78, x + 1.35, d + .05, d + 1.2, .74, 1.9, yl)
    g.box(x + .55, x + 1.42, d + .02, d + 1.22, .80, 1.62, paint('#385e60', .5, .5, .8, under=RUST))
    for k in range(5):
        g.box(x + .68, x + 1.28, d - .0, d + .03, .94 + k * .12, .99 + k * .12, dk)
    g.box(x - .78, x + .30, d, d + 1.2, 1.9, 2.86, yl)
    g.box(x - .86, x + .38, d - .06, d + 1.26, 2.86, 2.94, dk)
    g.box(x - .68, x + .20, d - .015, d, 2.02, 2.76, dk)
    g.box(x - .64, x + .16, d - .025, d - .015, 2.06, 2.72, emit('#ffca80', 1.5, 1.4))
    g.box(x - .26, x - .21, d - .035, d - .025, 2.06, 2.72, dk)
    text('LADY LUCK', x + .10, 1.72, .17, flat('#efe2c4', .7), SLAB, y=d + .04, ext=.003, bev=0, width=1.2, name='text sharp')
    # jib
    tip, foot = (X(818), Z(72, d + .5)), (x - .55, 1.7)
    n = 15
    dx, dz = tip[0] - foot[0], tip[1] - foot[1]
    L = math.hypot(dx, dz)
    nx, nz = -dz / L, dx / L
    P = lambda t, s: (foot[0] + dx * t + nx * s * .17 * (1 - .4 * t), d + .5, foot[1] + dz * t + nz * s * .17 * (1 - .4 * t))
    for s in (-1, 1):
        g.tube([P(0, s), P(1, s)], .035, yl, 6)
    for k in range(n):
        g.tube([P(k / n, 1 if k % 2 else -1), P((k + 1) / n, -1 if k % 2 else 1)], .018, yl, 5)
    g.tube([(x + .5, d + .5, 2.86), (x + .3, d + .5, 4.0), (x - .1, d + .5, 2.86)], .04, yl, 6)
    for s in (.0, .08):
        g.tube([(x + .3, d + .5 + s, 4.0), P(.98, 1)], .012, dk, 4)
    g.lathe([(0, -.05), (.17, -.05), (.17, .05)], tip[0], d + .45, tip[1], dk, 16, 'y')
    g.build()
    light('POINT', (x - .2, d - .5, 2.3), 26, '#ffc880', .08)
    # magnet and what it has caught
    with grab() as o:
        q, tx, y = G('magnet'), tip[0] - .1, d + .5
        zm = Z(116, y)
        for s in (-.05, .05):
            q.tube([(tx + s, y, tip[1]), (tx + s, y, zm + .42)], .014, dk, 4)
        for s in (-.42, 0, .42):
            q.tube([(tx, y, zm + .44), (tx + s, y, zm + .14)], .014, steel(), 4)
        q.lathe([(0, 0), (.52, 0), (.52, .13), (.30, .18), (.0, .20)], tx, y, zm, struct('#4a4f58', .5), 24)
        bathtub(q, tx, y, zm - .60)
        q.build()
        lf.bird(K, 'crow', U(tx) + 18.5, SY(zm - .02, y), d=y - .30, pose='look', face=-1, k=.8)
    K.sprite('magnet', 'sway', U(tip[0]), SY(tip[1], d + .5), o, amp=1.8, speed=.5)
    wk.beacon(K, 'jib lamp', U(tip[0]) + 1, SY(tip[1] + .20, d + .45), d=d + .45, color='#ff5038', period=1.6, power=0, r=.07)


def dog(K, g, u, y=216.5):
    """the watchdog: pipe body, gear for a chest, spring for a tail, jaws from a pair of tongs. He is a member of Local 9"""
    x, d = X(u), D(y)
    ru, dk, st_ = metal('#8a5a40', .5, .6, .4, .7), iron(), metal('#8e8a8a', .4, .35, .4)
    g.box(x - .62, x + .60, d - .02, d + .34, 0, .07, struct('#4a4048', .6))   # his plinth
    # he sits, looking left
    g.tube([(x + .30, d + .17, .24), (x + .10, d + .17, .52), (x - .10, d + .17, .82)], [.23, .20, .17], ru, 14)
    for k in range(4):                                                      # hoops round the barrel
        t = k / 3
        g.ball(x + .30 - .38 * t, d + .17, .25 + .54 * t, .235 - .05 * t, dk, 12, rz=.03)
    for sd in (.04, .30):
        g.tube([(x - .16, d + sd, .72), (x - .24, d + sd, .40), (x - .22, d + sd, .08)], .045, st_, 8)
        g.box(x - .36, x - .16, d + sd - .05, d + sd + .05, .07, .13, dk)
        g.ball(x + .26, d + sd, .24, .17, ru, 12, ry=.07)
        g.box(x + .02, x + .30, d + sd - .05, d + sd + .05, .07, .14, dk)
    g.lathe([(0, -.03), (.15, -.03), (.15, .03)], x - .12, d + .02, .66, brass(), 14, 'y')
    for k in range(8):
        t = k * math.pi / 4
        g.ball(x - .12 + .155 * math.cos(t), d + .02, .66 + .155 * math.sin(t), .03, brass(), 6)
    # head: an iron bucket with jaws, bolts for eyes, ears of angle iron
    g.tube([(x - .10, d + .17, .80), (x - .14, d + .17, 1.0)], .11, st_, 10)
    g.box(x - .34, x + .06, d + .02, d + .32, .96, 1.24, ru)
    g.box(x - .62, x - .32, d + .06, d + .28, 1.04, 1.17, st_)
    g.box(x - .58, x - .30, d + .07, d + .27, .93, .985, st_)
    for k in range(4):
        g.box(x - .59 + k * .065, x - .565 + k * .065, d + .055, d + .06, .99, 1.04, flat('#e8e4d8'))
    g.ball(x - .62, d + .17, 1.17, .045, dk, 8)
    g.ball(x - .24, d + .005, 1.14, .042, emit('#ffb040', 5, 3.), 10)
    for a in (-.06, .0):
        g.slab([(x + a - .02, 1.24), (x + a + .12, 1.24), (x + a + .10, 1.44)], d + .04 + (.2 if a else 0), d + .08 + (.2 if a else 0), dk)
    g.tube([(x - .24, d + .0, .92), (x - .02, d - .0, .90), (x + .06, d + .1, .92)], .028, paint('#b8342a', .5, .3, .4), 6)   # collar
    n = 26                                                                  # tail: a spring
    g.tube([(x + .48 + k * .012, d + .17 + .05 * math.sin(k * 1.4), .26 + k * .016 + .05 * math.cos(k * 1.4)) for k in range(n)], .012, steel(), 5)
    # bowl and bone
    g.lathe([(.17, 0), (.14, .10), (.12, .10), (.11, .03), (0, .03)], x - .98, d + .10, 0, paint('#3a6a8a', .4, .3, .5), 16)
    bz = flat('#ece4d0', .8)
    g.tube([(x - 1.10, d + .02, .13), (x - .86, d + .02, .15)], .022, bz, 6)
    for a, z in ((-1.11, .11), (-1.11, .15), (-.85, .13), (-.85, .17)):
        g.ball(x + a, d + .02, z, .032, bz, 7)


def scrapyard(K):
    crane(K)
    g = G('scrap')
    wk.heap(g, 752, 196, 3.6, 1.6, 'scrap', deep=1.1)
    wk.heap(g, 880, 192, 3.4, 1.25, 'scrap', deep=1.0)
    wk.heap(g, 1072, 200, 2.2, 1.35, 'scrap', deep=.9)
    wk.goods(g, X(790), X(832), 1.1, 1.8, 0, .9, 'tyres', pallet=False)
    g.build()
    g = G('wire')
    wk.fence(g, 700, 1100, 130, 214, post=50, holes=[(866, 194, 26, 34, 'tied')], sheet_=[(1056, 1098)], barb=3)
    wk.notice(g, 'scrap', 792, 160, .92, d=D(214) - .04)
    wk.notice(g, 'dog', 926, 158, 1.02, d=D(214) - .04)
    dog(K, g, 958)
    light('SPOT', (X(940), -1.3, 2.4), 60, '#ffd8a0', .25, spot=44, rot=(math.radians(38), 0, math.radians(-14)))
    # somebody plants what is left over
    x, d = X(730), D(216)
    g.lathe([(.18, 0), (.26, .10), (.30, .42), (.33, .44), (.33, .48), (.26, .48), (0, .44)], x, d + .3, 0, metal('#6a5a58', .5, .6, .6, .6), 18)
    g.leaves(x, d + .3, .46, .30, .38, leaf('#4a7a48', '#7aa050'), 60, .09)
    for k, (a, h) in enumerate(((-.16, 1.05), (.05, 1.28), (.20, .92))):     # sunflowers in a cracked ladle
        g.tube([(x + a * .4, d + .3, .46), (x + a, d + .26, h)], .014, flat('#4a7a40'), 5)
        g.lathe([(.12, 0), (.055, -.015), (.0, -.015)], x + a, d + .22, h, flat('#e8b030', .8), 12, 'y')
        g.lathe([(.055, -.018), (0, -.03)], x + a, d + .22, h, flat('#4a3024', .9), 10, 'y')
    g.build()
    wk.caught(K, 'kite', 750, 116, 'kite')
    wk.caught(K, 'news', 1036, 186, 'paper')
    wk.caught(K, 'bag', 1064, 122, 'bag')
    lf.alive(K, 'crow1', 'crow', 988, 128, d=.03, face=-1)
    K.glow(958, 184, 12, '#ffb040', .08)
    for u in range(708, 1100, 26):
        if abs(u - 935) > 34:
            st.weeds(K, u + (u * 7) % 11, 9, 12)


# ================================================================================================= the factory, x 1100..1600
def factory(K):
    IV = stone('#a4968c')
    f = Face(1100, 1600, 42, brick('#7c4238', '#5c3230', soot=.45), trim=IV, name='factory')
    wk.sawtooth(f, 16, 50)
    wk.wallname(f, 'BELLWETHER IRON & STEEL CO.', 1350, 57, w=13.2, h=.62, font='AbrilFatface-Regular.ttf', wear=.30, color='#e8dcc0')
    f.band(68, .12, .06)
    lit = {1132: ('#ff9040', .05), 1168: ('#ffa048', .10), 1412: ('#ff9040', .04), 1482: ('#ff8436', .08), 1518: ('#ffa850', .16), 1556: ('#ff9040', .05)}
    for u, (c, b) in lit.items():
        wk.panes(f, u, 86, 25, 56, arch=True, fire=True, lit=c, broken=b, mended=.08, power=26 if u in (1132, 1412, 1518) else 0)
    wk.panes(f, 1208, 86, 25, 56, arch=True, lit=None, broken=.30)
    wk.panes(f, 1448, 86, 25, 56, arch=True, lit=None, broken=.5)
    # Greyline's plywood over the seventh window
    g = f.g
    for i in range(3):
        g.box(X(1433), X(1463), -.05 - .004 * i, -.012, Z(143 - i * 24), Z(120 - i * 24), wood('#b49a74', .8, .8, .5))
    text('greyline', X(1448), Z(108), .22, flat('#3a4456', .8), NARROW, y=-.066, ext=.002, bev=0, width=.92, name='text sharp', rot=.03)
    # the goods door under the office of the foreman
    f.door(1350, w=2.2, h=2.2, style='roller', color='#727a84', transom=0, frame='#39434f')
    wk.links(g, [(X(1344), -.04, .50), (X(1350), -.09, .38), (X(1356), -.04, .52)], .03, steel())
    for a, c in ((1346, '#c8a040'), (1350, '#8a8a90'), (1354, '#a85a3a')):   # three locks of three parties
        x = X(a)
        g.box(x - .055, x + .055, -.13, -.09, .24, .35, paint(c, .4, .3, .4))
        g.ring(x, 0, .35, .025, .042, -.12, -.10, steel(), 10, 0, math.pi)
    wk.cabin(K, 'office', 1316, 1384, 79, 143, legs=False, color='#5a6c62', who='townc', dress=6, label='FOREMAN', power=46)
    f.band(150, .10, .05, u0=1100, u1=1312)
    f.band(150, .10, .05, u0=1390, u1=1600)
    for a, b in ((1100, 1321), (1379, 1600)):                               # the foot of the wall stops at the goods door
        g.box(X(a), X(b), -.05, .0, 0, .42, stone('#8a7e78'))
    # the old question
    f.picture(scrubbed('WHERE IS RAY?'), 1176, 175, 3.0, .64, .02, fade=.12, name='card sharp')
    wk.fan(K, 'fan', 1266, 104, r=.52, lit='#ffa860', speed=95, power=30)
    f.pipe(1108, 42)
    f.star(1236, 160)
    if K.state != 'eli_gone_b':
        f.picture(art2d.poster('missing'), 1243, 174, .46, .64, .04, fade=.12)
    # layoffs lists, one over the other, until everybody on them is back
    if K.state == 'hired_back':
        f.picture(note((('HIRED', SLAB, 46, 28, CREAM), ('BACK', SLAB, 46, 70, CREAM), ('ALL OF US', NARROW, 38, 110, '#f0c860'), ('LOCAL 9', NARROW, 38, 146, CREAM)), bg='#a83a2c', w=140, h=170), 1277, 175, .62, .75, -.03, out=.016, name='card sharp')
    for i, (u, y, a) in enumerate(((1274, 172, .05), (1279, 178, -.03)) if K.state != 'hired_back' else ()):
        f.picture(note((('LAID OFF', NARROW, 40, 24, RED),) + tuple(('- - - - - - - -', NARROW, 30, 54 + 17 * k, '#5a5660') for k in range(6)), w=130, h=166), u, y, .40, .52, a, out=.014 + .004 * i, name='card sharp')
    f.lamp(1306, 142, 'gooseneck', power=60)
    f.done()
    # pipes with a leak nobody finds
    g = G('factory wall')
    wk.pipe(g, [(1592, 160), (1478, 160), (1478, 206)], .13, -.22, color='#5a6c74', brackets=True)
    wk.valve(g, 1540, 160, .20, d=-.42, tag=('DO NOT', 'TOUCH. H.'))
    wk.leak(K, g, 1500, 160, d=-.22, r=.13, side=1)
    wk.buckets(g, 1520, 186, n=4)
    pottery(g, X(1540), -.16, Z(186), .11, 'flowers')
    wk.whistle(K, g, 1300, 104, d=-.25, steam=.35)
    # SOLD
    for sd in (-1, 1):
        g.box(X(1421 + sd * 19) - .05, X(1421 + sd * 19) + .05, -.10, -.03, 0, Z(148, -.1), wood('#8a7050', .6, .8, .9, along='z'))
    board(g, sold(K.state == 'not_sold'), 1421, 171, 1.86, 1.33, -.11, .012, wood('#a08a68', .6, .8, .8))
    if K.state != 'not_sold':                                               # somebody has thrown an egg
        g.lathe([(.075, 0), (0, -.004)], X(1438), -.160, Z(158, -.16), flat('#f4f0e4', .3), 9, 'y')
        g.lathe([(.034, -.004), (0, -.016)], X(1438), -.160, Z(158, -.16), flat('#f0b430', .25), 9, 'y')
    # a surveyor has been here: stake with a grey ribbon
    g.box(X(1391) - .03, X(1391) + .03, -.20, -.15, 0, .95, wood('#c8b088', .4, .7, .5, along='z'))
    g.box(X(1391) - .032, X(1391) + .032, -.204, -.146, .80, .95, paint('#c8542a', .5, .2, .4))
    st.bags(g, 1212, 217, 3)
    st.cat(g, 1132, -.12, Z(142.5), '#c88a4a')                             # the warmest sill in the district
    wk.load(g, 1160, 216.5, 'coils', w=1.0, h=.7)
    st.boxes(g, 1262, 216, 2)
    g.build()
    wk.camera(K, 'eye', 1590, 92, side=-1)
    with grab() as o:
        q, x = G('ribbon noink'), X(1391)
        q.sheet(lambda a, v: (x + .03 + .42 * a, -.21 - .03 * math.sin(a * 7), .84 - .20 * a * a + .06 * v), 10, 1, cloth('#a8b0bc'))
        q.build()
    K.sprite('ribbon', 'sway', 1392, SY(.86, -.2), o, amp=9, speed=1.9)
    for u in (1104, 1140, 1190, 1240, 1384, 1450, 1500, 1580):
        st.weeds(K, u, 7, 10)
    # someone upstairs walks past the fire now and then
    with grab() as o:
        light('AREA', (X(1500), -.5, Z(112)), 60, '#ff7a30', 1.6, (math.radians(-80), 0, 0), 1.6)
    K.flicker('hearth', (1452, 1548, 78, 172), o, 'slow', every=[5, 12])
    K.glow(1150, 112, 60, '#ff9040', .14, 'flame')
    K.glow(1500, 112, 64, '#ff9040', .14, 'flame')
    K.glow(1350, 104, 34, '#ffc880', .10)


# ================================================================================================= the yard
def rails(K):
    """one track sunk flush in the cinders, and a siding that bends into the bay"""
    g = G('rails noink flat')
    ra, sl = metal('#8e94a0', .30, .45, .3), wood('#5e5862', grime=.4)
    ya, yb, r = D(287), D(309), random.Random(3)
    x = X(-60)
    while x < X(K.W + 60):                                                  # sleepers show only here and there
        if r.random() < .74:
            g.quadz(x, x + .22, yb - .35, ya + .35, .003 + r.random() * .001, sl) 
        x += .62
    for y in (ya, yb):
        g.box(X(-60), X(K.W + 60), y - .06, y + .06, -.02, .012, ra)
        g.box(X(-60), X(K.W + 60), y + .06, y + .13, -.02, .006, flat('#2a262c', .9))
    for u in (474, 510):                                                    # into the bay: a quarter bend from the right
        x0, n, R_ = X(u), 22, 5.2 + (u - 474) / 28.
        pts = []
        for k in range(n + 1):
            t = math.pi / 2 * k / n
            pts.append((x0 + R_ * (1 - math.cos(t)), -.2 + (ya + .2) * math.sin(t)))
        for (a, b), (c, e) in zip(pts, pts[1:]):
            L = math.hypot(c - a, e - b) or 1.
            nx, ny = -(e - b) / L * .045, (c - a) / L * .045
            g.poly([(a - nx, b - ny, .010), (a + nx, b + ny, .010), (c + nx, e + ny, .010), (c - nx, e - ny, .010)][::-1], ra)
    g.build()


def ground(K):
    st.floor(K, wk.cinder('#6a666c', ruts=(-4.4, -5.6), wet=.30), back=9.4)
    rails(K)
    st.puddle(K, 622, 266, 58, 9, z=0.)
    st.puddle(K, 1090, 326, 50, 8, z=0.)
    st.puddle(K, 236, 330, 44, 7, z=0.)
    st.puddle(K, 1402, 262, 38, 6, z=0.)
    for u, y, w, h, i in ((520, 252, 40, 9, 0), (858, 270, 34, 7, 1), (1210, 252, 30, 7, 2), (1330, 326, 44, 8, 1), (330, 262, 30, 6, 2), (118, 322, 34, 7, 0)):
        st.splat(K, u, y, w, h, i=i, z=0.)
    g, r = G('crumbs noink'), random.Random(12)
    for _ in range(150):                                                    # coke and pellets under the wire and along the rails
        u, y = (r.uniform(740, 1000), r.uniform(216, 225)) if r.random() < .55 else (r.uniform(0, 1600), r.choice((r.gauss(282, 3), r.gauss(314, 3))))
        s = r.uniform(.02, .05)
        g.rbox(X(u), D(y), 0, s, s, s * .8, r.uniform(0, 3), flat(r.choice(('#3a363e', '#4c4650', '#5a4a44')), .9))
    for u, y in ((560, 336), (948, 244), (1290, 268)):                      # a glove, a nut, a glove
        g.box(X(u) - .09, X(u) + .07, D(y) - .1, D(y) + .1, 0, .03, flat('#7a6a50', .9))
    x, d = X(1112), D(216)                                                  # a hard hat somebody left for good
    g.lathe([(.19, 0), (.19, .015), (.13, .02), (.12, .08), (.06, .13), (0, .14)], x, d, 0, paint('#c8a030', .4, .5, .6), 16)
    # near edge: a drain of cast stone along the track, y 344..
    k = concrete('#5e5a62', .8, 0)
    g.box(X(-60), X(K.W + 60), D(352), D(346), -.02, .045, k)
    g.box(X(-60), X(K.W + 60), D(410), D(352), -.30, -.05, flat('#26222a', .9))
    g.build()
    st.litter(K, 0, K.W, 46, ('wall', 'low'), low=False)


# ================================================================================================= in front
def front(K):
    dk = metal('#3c4048', .5, .5, .5, .6)
    with grab() as o:                                                       # two wagons, buffer to buffer, coupled
        g, d, x = G('fg buffers'), D(394), X(1220)
        for sd in (-1, 1):
            p = lambda q0, q1: sorted((x + sd * q0, x + sd * q1))
            g.box(*p(.95, 4.4), d, d + .5, .78, 1.30, paint('#5a3834', .5, .5, .7, under=RUST))
            g.box(*p(1.15, 4.2), d + .1, d + .6, 1.30, 1.62, paint('#6a4038', .5, .5, .7, under=RUST))
            for k in range(5):
                g.box(*p(1.2 + k * .72, 1.3 + k * .72), d + .02, d + .1, 1.30, 1.72, dk)
            for q in (1.9, 3.5):
                g.lathe([(0, -.05), (.46, -.05), (.46, .06)], x + sd * q, d + .1, .46, dk, 26, 'y')
            g.lathe([(0, 0), (.30, .0), (.31, .06), (.10, .10), (.10, .30), (.17, .32), (.17, .52)], x + (.02 if sd > 0 else -.54), d - .06, 1.04, dk, 20, 'x')
        wk.links(g, [(x - .95, d - .1, .92), (x - .4, d - .1, .60), (x + .3, d - .1, .58), (x + .95, d - .1, .92)], .08, dk)
        g.build()
    K.front('buffers', [(1220, 394)], o, parallax=1.25)
    with grab() as o:                                                       # a fat pipe that comes out of the ground and goes back, with its valve
        g, d, c = G('fg valve'), D(394), X(350)
        g.tube([(c - 1.5, d, -.5), (c - 1.5, d, .50), (c - 1.38, d, .80), (c - 1.1, d, .92), (c + 1.1, d, .92), (c + 1.38, d, .80), (c + 1.5, d, .50), (c + 1.5, d, -.5)], .32, dk, 18)
        for q in (-.95, -.25, .75):
            g.lathe([(.44, -.06), (.44, .06), (.32, .06)], c + q, d, .92, dk, 20, 'x')
        q = c - .6
        g.tube([(q, d, 1.2), (q, d, 1.62)], .05, dk, 8)
        g.ring(q, 0, 1.72, .28, .35, d - .05, d + .03, paint('#8a3028', .4, .4, .5), 26)
        for k in range(3):
            a = k * math.pi / 3
            g.tube([(q - .3 * math.cos(a), d, 1.72 - .3 * math.sin(a)), (q + .3 * math.cos(a), d, 1.72 + .3 * math.sin(a))], .025, dk, 6)
        g.build()
    K.front('valve', [(350, 394)], o, parallax=1.25)
    with grab() as o:                                                       # pipes overhead: they dip into the picture and leave it again
        g, d = G('fg pipes'), D(384)
        for y, r, w in ((-8, .28, 84), (8, .13, 68)):
            up = Z(-60, d)
            z = Z(y, d)
            g.tube([(X(680 - w), d, up), (X(680 - w), d, z + .45), (X(680 - w) + .13, d, z + .13), (X(680 - w) + .45, d, z), (X(680 + w) - .45, d, z), (X(680 + w) - .13, d, z + .13), (X(680 + w), d, z + .45), (X(680 + w), d, up)], r, dk, 14)
        for q in (650, 716):
            g.lathe([(.38, -.05), (.38, .05), (.28, .05)], X(q), d, Z(-8, d), dk, 18, 'x')
        g.build()
    K.front('pipes', [(680, 0)], o, parallax=1.14)
    with grab() as o:                                                       # drums and a coil at the lower edge
        g, d = G('fg drums'), D(392)
        for a, c in ((-.42, '#5a4a40'), (.28, '#3f5560')):
            g.lathe([(.30, 0), (.30, .28), (.315, .30), (.30, .32), (.30, .58), (.315, .60), (.30, .62), (.30, .90), (.26, .90), (.26, .87), (0, .87)], X(880) + a, d, 0, paint(c, .5, .5, .7, under=RUST), 20)
        for k in range(4):
            g.ring(X(880) + 1.0, 0, .40, .22, .34, d - .1 + k * .05, d - .06 + k * .05, dk, 22)
        g.build()
    K.front('drums', [(880, 392)], o, parallax=1.25)
    with grab() as o:                                                       # a crane hook that somebody forgot, top right
        g, d = G('fg hook'), D(384)
        for s in (-.10, .10):
            g.tube([(X(1486) + s, d, Z(-40, d)), (X(1486) + s, d, Z(2, d))], .03, dk, 6)
        g.lathe([(0, -.12), (.34, -.12), (.34, .12)], X(1486), d, Z(8, d), paint('#a87a28', .5, .5, .6, under=RUST), 20, 'y')
        z = Z(26, d)
        g.tube([(X(1486), d, z + .3), (X(1486), d, z), (X(1486) + .2, d, z - .18), (X(1486) + .12, d, z - .42), (X(1486) - .12, d, z - .44), (X(1486) - .24, d, z - .24)], [.07, .08, .09, .09, .07, .03], dk, 10)
        g.build()
    K.front('hook', [(1486, 10)], o, parallax=1.18)
    st.fg_plants(K, [(40, 398)], 1.8, flowers=False, parallax=1.3)


def build(K):
    ground(K)
    behind(K)
    gate(K)
    shed(K)
    scrapyard(K)
    factory(K)
    front(K)
    K.add_life('birds', y=[8, 60], rate=.05)
    K.add_life('pigeons', x=746, y=230.4, count=4)
    K.add_life('pigeons', x=154, y=232.2, count=3)
    K.add_ambient('embers', 928, 100, w=60, rate=.4)
    K.add_ambient('sparks', 1250, 140, rate=.25)
    K.add_ambient('paper', 900, 300, w=400)
