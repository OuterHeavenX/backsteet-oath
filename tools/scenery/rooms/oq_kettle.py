"""Kettle Street, the street Nico grew up on. From left to right: a fence nobody looks at any more (the sea is behind it), three
brownstones, the Lucky Spoon diner under its roof sign, the laundromat, the alley, Rosie's Records (shut until Tess opens it),
the pawn shop, the Kettle Arms."""
import random

from PIL import Image, ImageDraw

from kit import seagate as sg
from kit import skyport as sp
from kit import street as st
from kit.arch import *
from scn import rig
from scn.all import *

PREVIEW = ['nico', 'dogs_brawler', 'townb', 'dogs_heavy', 'tess', 'duke']
STATES = dict(
    dot_window=dict(region=(476, 524, 112, 224), requires='stage>=floodgate & !boss_rook'),   # "They smashed my window last night, hon"
    eli_gone_a=dict(region=(54, 73, 146, 174), requires='boss_rook'),              # Eli is home: nobody needs the posters any more
    eli_gone_b=dict(region=(1290, 1316, 150, 200), requires='boss_rook'),
    fence_open=dict(region=(0, 178, -28, 306), requires='a4_fence_open'),          # Act IV: the fence comes down, the street has a west
    to_sea=dict(region=(0, 178, -28, 306), requires='act4_done', over='fence_open'),       # the pier is lit, one board is back
    rosie_open=dict(region=(872, 1190, 44, 300), requires='tess_met'),
    rosie_raid=dict(region=(872, 1190, 44, 300), requires='stage==tess_raid', over='rosie_open'),
)
# A Hundred Lamps, by day and in the last light. They lie in the region of rosie_open, but without `over`: rosie_open keeps its own moving parts
LATER = dict(
    window_open=dict(region=(972, 1018, 56, 112), requires='act4_done & ah_letter_12'),       # the window that has been stuck since she was four, and a lamp on the sill
    abel_open=dict(region=(198, 238, 58, 114), requires='act4_done & ah_letter_4'),           # the last paper flower has been thrown: an empty hook
    line_plate=dict(region=(1000, 1026, 150, 174), requires='gate:line & sx_day'),            # the house is a stop now
)
STATES.update(LATER)
# sunlit places on the road, between the shadows of the houses across the street
SUNLIT = [(612, 742, 256, 316), (1196, 1372, 262, 330), (60, 128, 258, 300)]


# The last evening of the story: they walk the whole street towards the sun, which stands at its end
def evening(K):
    rig.sky('#4a5cc4', '#b884b0', '#4c4478', 1.15)
    # The sun shines almost along the house fronts, so every lamp post throws its shadow three houses far. The houses on our side
    # of the street keep the road in shade from about line 264 on; three alleys let long tongues of light through.
    d, r = (1.9, .20, -.50), random.Random(7)
    edge = 214 + 26.63 * -d[2] / d[1] * (264 - 214) / 8.652
    line = rig.skyline(-100, 4300, edge, r, (70, 300), (-26, 30), .4, .1)
    for u, w in ((1050, 190), (1900, 130), (2700, 230)):
        line = [p for p in line if not u <= p[0] <= u + w] + [(u, edge), (u + .1, edge + 420), (u + w - .1, edge + 420), (u + w, edge)]
    rig.sun(d, 74., '#ffa04a', .7, line)
    light('AREA', (X(-190), -3.4, 3.2), 5200, '#ffb052', 5., (0, math.radians(-82), 0), 4.)      # and it is brighter the nearer you get to the sea


# after the story twice more: on the first step of Opening Day, and while the last letter is the only one in the bag
MOODS = dict(evening=dict(requires='a4_evening & !act4_done | gate:line & ah:day==1 | act4_done & ah:evening', light=evening, STATES=LATER,
                          LOOK=dict(exposure=1.02, sat=1.08, contrast=1.12, lift='#120a1c', shadow_tint='#3c3c8c', light_tint='#ffc070', tint=.14, bloom=.6),
                          META=dict(rim=dict(color='#ffb050', dir=[1., .08], strength=.85), cast_shadow=dict(dir=[1.9, .24], alpha=.30)),
                          LIGHTMAP=dict(level=.92, floor=.68, tint=(1.08, 1., .9))))


def SHADE(K):
    """everything on the fronts below this line lies in the shade"""
    return [(-140, 112), (60, 112), (61, 98), (128, 98), (129, 118), (236, 118), (237, 104), (262, 92), (288, 104), (340, 104), (341, 126), (452, 126),
            (453, 112), (560, 112), (561, 100), (640, 100), (641, 116), (770, 116), (771, 92), (782, 92), (783, 108), (884, 108), (885, 122),
            (1010, 122), (1011, 104), (1120, 104), (1121, 90), (1230, 90), (1231, 118), (1330, 118), (1331, 102), (1352, 90), (1374, 102), (1470, 102),
            (1471, 124), (1590, 124), (1591, 106), (1760, 106)]


def west(K):
    """how the west end stands: shut, open, or open for good"""
    return {'fence_open': 'open', 'to_sea': 'sea'}.get(K.state, 'sea' if K.mood else 'shut')


def west_end(K):
    w = west(K)
    if w == 'shut':
        sg.fence(K, 0, 94, posters=K.state != 'eli_gone_a')
    else:
        sg.gate(K, 0, 94, lit=w == 'sea', boards=w == 'open', sign=w == 'sea', hour='evening' if K.mood == 'evening' else 'dusk')


# ================================================================================================= A Hundred Lamps: two windows that open, a plate
def unbuilt(f, fn):
    """builds something and takes it away again: its opening in the wall, its dice and its material numbers stay, so nothing after it changes"""
    n = {k: len(v) for k, v in vars(f.g).items() if isinstance(v, list)}
    with grab() as o:
        fn()
    for k, m in n.items():
        del getattr(f.g, k)[m:]
    for b in list(o):
        b.hide_render = True


def sash_up(f, u, y, w, h, c, head, blow=1.):
    """a sash window with the lower half pushed up behind the upper one, warm inside, and the curtain has found the way out; blow = how far"""
    g, d, T = f.g, f.d, f.trim
    x, hw, z1, z0 = X(u), X(w) / 2, f.z(y), f.z(y + h)
    fm = paint('#e8dcc4', .5, .3, .5, under='#8c8478')
    g.box(x - hw - .10, x + hw + .10, d - .10, d + .10, z0 - .10, z0, T)
    if head == 'stone':
        g.box(x - hw - .13, x + hw + .13, d - .055, d + .10, z1, z1 + .20, T), g.box(x - .10, x + .10, d - .085, d, z1 - .01, z1 + .23, T)
    else:
        g.box(x - hw - .16, x + hw + .16, d - .20, d + .05, z1 + .16, z1 + .24, T), g.box(x - hw - .10, x + hw + .10, d - .06, d + .05, z1, z1 + .16, T)
        for sd in (-1, 1):
            g.box(x + sd * (hw + .07) - .05, x + sd * (hw + .07) + .05, d - .16, d, z1 - .12, z1 + .16, T)
    t, zm = .05, z1 - (z1 - z0) * .40
    for a, b, e0, e1 in ((x - hw, x - hw + t, z0, z1), (x + hw - t, x + hw, z0, z1), (x - hw, x + hw, z0, z0 + .03), (x - hw, x + hw, z1 - t, z1)):
        g.box(a, b, d + .07, d + .15, e0, e1, fm)
    for z, e in ((zm, .06), (zm + .13, .05)):                                       # two bars close together: both sashes are up there
        g.box(x - hw, x + hw, d + (.05 if e > .055 else .10), d + .14, z - e / 2, z + e / 2, fm)
    g.box(x - .013, x + .013, d + .10, d + .13, zm, z1, fm)
    g.quad(x - hw + .02, x + hw - .02, zm, z1, d + .115, glass(refl=.07, dirt=.05))
    den(g, x, hw, z0, z1, d, 'curtain', True, '#ffb45c', None, 74)
    m = cloth(c)
    curtain(g, x + hw * .52, x + hw, z0 + .02, z1, d + .21, m, 3)
    g.sheet(lambda p, q: (x - hw + .02 + (hw * .62 + .05 * q) * p - (.17 * blow) * q ** 1.6 * (1 - .4 * p), d + .20 - (.34 * blow + .12) * q ** 1.3 - .035 * math.sin(p * 13 + q * 4),
                          z1 - .30 - (z1 - z0 - .30) * (.98 - .20 * blow * p) * q + .05 * blow * math.sin(q * 5 + p * 3) * q), 14, 14, m)


def sill_lamp(K, f, u, y):
    """the lamp Rosie always had in this window. Now it stands outside, on the sill"""
    x, d, z = X(u), f.d - .02, f.z(y) + .005
    g = G('sill lamp')
    br = flat('#d8a848', .28, .6, .6)
    g.lathe([(0, 0), (.085, 0), (.09, .02), (.03, .05), (.055, .12), (.02, .19), (.016, .28), (0, .28)], x, d, z, br, 18)
    g.tube([(x + .08, d, z + .02), (x + .13, d + .04, z + .01), (x + .13, d + .2, z + .06)], .010, flat('#3a2a28'), 5)      # its cord goes in over the sill
    g.build()
    q = G('sill shade')
    q.lathe([(.160, .24), (.158, .26), (.085, .50), (.080, .50)], x, d, z, emit('#ffdc98', 5, 2.3), 24)
    q.build()
    sp.halo(x, z + .36, .62, '#ffb860', .30, d - .20)
    geo.light('POINT', (x, d - .34, z + .30), 26, '#ffc070', .10)
    K.glow(u, y - 10, 40, '#ffc070', .20, flicker='slow', rim=.4)


def abels_hook(f, u, y, h):
    """for all those years a paper flower hung here. The hook is still there, a thread, and one petal on the sill"""
    g, d, x = f.g, f.d, X(u) + .06
    zt = f.z(y) - h / 26.63 * .40 - .03
    dk = flat('#2a1c20', .4)
    g.tube([(x, d + .02, zt), (x, d + .02, zt - .08), (x + .035, d + .02, zt - .13), (x + .02, d + .02, zt - .19), (x - .035, d + .02, zt - .19), (x - .055, d + .02, zt - .14)], .016, dk, 7)
    g.tube([(x + .005, d + .015, zt - .195), (x - .02, d + .01, zt - .25), (x + .03, d + .01, zt - .30), (x + .015, d + .01, zt - .35)], .009, flat('#e03a3a', .8), 5)
    z0 = f.z(y + h)
    for k, (a, c) in enumerate(((-.10, '#fffaf0'), (-.02, '#f8c8d0'))):
        g.sheet(lambda p, q, a=a: (X(u) + a + .11 * p, d - .07 + .10 * q, z0 + .012 + .05 * math.sin(p * 3.14) + .02 * k), 5, 3, flat(c, .8))


@art2d.cached
def four_png(w=240):
    im = Image.new('RGBA', (w, w), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((2, 2, w - 3, w - 3), fill='#d8b050'), d.ellipse((11, 11, w - 12, w - 12), fill='#124636'), d.ellipse((22, 22, w - 23, w - 23), outline='#fffaea', width=7)
    d.text((w * .37, w * .50), '4', font=art2d.font('AlfaSlabOne-Regular.ttf', 116), fill='#fffaea', anchor='mm')
    x = w * .735
    d.rectangle((x - 9, 74, x + 9, 134), fill='#fffaea'), d.polygon([(x - 25, 126), (x + 25, 126), (x, 172)], fill='#fffaea')
    return im


def line_plate(f):
    """right under the 41, as straight as if the city had put it there"""
    u, y, r = 1014.6, 162.4, .215
    g = G('line plate')
    g.lathe([(r, -.135), (r + .012, -.130), (r, -.115), (0, -.115)], X(u), 0, Z(y, -.13), flat('#b88c3e', .35, .6, .5), 28, 'y')
    for s in (-1, 1):
        g.box(X(u) - .03, X(u) + .03, -.12, -.02, Z(y, -.13) + s * .12 - .02, Z(y, -.13) + s * .12 + .02, iron())
    g.build()
    geo.card(four_png(), X(u), Z(y, -.14), r * 2, r * 2, y=-.142, rough=.3, glow=.22, name='line plate card solid sharp')


# ================================================================================================= the brownstones, x 94..300
def brownstone(u0, u1, top, wall, door, parlour, upper, pw=19, trim='#d2c2a8', door_c='#7a2a30', number=None, lit=(), cloths=('#a8483c', '#8a7a4a'), fills=None, brackets=4, arch=False, glow='#ffc070', ground_lit=()):
    f = Face(u0, u1, top, wall, trim=stone(trim), name='brownstone')
    # raised ground floor: rough stone below the first band, door on a stoop, tall windows, cellar windows behind bars
    f.g.box(X(u0), X(u1), -.035, .01, 0, .74, stone(shade(trim, -.12), blocks=(.62, .36)))
    f.band(194.3, .09, .07)
    f.band(120, .12, .06)
    f.stoop(door, w=1.24, color=door_c, number=number, h=1.95, transom=.32, glow=glow, lit=True)
    for i, u in enumerate(parlour):
        f.win(u, 140, pw, 40, lit=i in ground_lit, head='hood', cloth_=cloths[i % len(cloths)], fill=(fills or {}).get(('p', i)))
        f.hole(u - 8, u + 8, 199.5, 209.5)
        f.g.quad(X(u - 8), X(u + 8), Z(209.5), Z(199.5), .16, flat('#2a2030') if i not in ground_lit else emit('#ffb860', 1.6, .8))
        for k in range(7):
            f.g.box(X(u - 7.4 + k * 2.4) - .008, X(u - 7.4 + k * 2.4) + .008, .03, .05, Z(209.5), Z(199.5), iron())
    for i, u in enumerate(upper):
        put = lambda: f.win(u, 72, 17, 32, 'arch' if arch else 'sash', lit=i in lit, head='stone' if arch else 'hood', cloth_=cloths[(i + 1) % len(cloths)], fill=(fills or {}).get(i))
        if u == 218 and core.K.state == 'abel_open':
            unbuilt(f, put)
            with aside(77):
                sash_up(f, u, 72, 17, 32, cloths[(i + 1) % len(cloths)], 'hood', blow=.4)
                abels_hook(f, u, 72, 32)
        else:
            put()
    f.cornice(brackets=brackets, h=.42, proj=.36, mat=paint(trim, .7, .5, .7, under='#8a6a50'))
    f.roof(1.9)
    return f


def brownstones(K):
    b = brownstone(94, 173, 33, brick('#7e5040', '#663c34', grime=.9), 111, (140, 162), (111, 137, 160), trim='#c4a88a', number=31, lit=(2,), door_c='#8a3a34', ground_lit=(0,), fills={('p', 0): 'nets', 2: 'person'}, arch=True, pw=15)
    b.done()
    c = brownstone(173, 236, 45, brick('#b05a44', '#934636', whitewash=.3), 215, (188,), (190, 218), trim='#d8c8b0', number=33, lit=(0, 1), door_c='#1f6a62', fills={('p', 0): 'cat', 0: 'shelf', 1: 'curtain'}, brackets=3, ground_lit=(0,))
    c.done()
    d = brownstone(236, 300, 41, brick('#8a4c50', '#703a42'), 254, (282,), (254, 282), trim='#c8b4a8', number=35, lit=(1,), door_c='#5a2430', fills={('p', 0): 'tv', 1: 'blind'}, brackets=3, ground_lit=(0,))
    d.planter(254, 105.5)
    d.done()
    # a room upstairs whose tenant cannot sleep, and the television downstairs
    g = G('roofs')
    chimney(g, 126, 33, 1.1, .8, 1.0, 3, smoke=True)
    chimney(g, 226, 45, 1.1, .6, 1.0, 2)
    aerial(g, 104, 33, 1.2)
    aerial(g, 150, 33, .9, 1.5, bend=.8)
    aerial(g, 262, 41, 1.0, 1.7, style='v')
    dish(g, 204, 45, 1.0)
    roofvent(g, 284, 41, 1.1, 'hood')
    g.build()
    # downpipes in the joints
    g = Face(94, 300, 40, name='pipes')
    for u, y in ((94, 44), (173, 49), (236, 49), (299, 52)):
        g.pipe(u, y)
    g.g.build()
    # washing line from house to house: every piece moves in the game
    g = G('line')
    a_, b_ = (X(107), -.42, Z(108, -.42)), (X(214), -.42, Z(106, -.42))
    for p in (a_, b_):
        g.lathe([(.05, -.02), (.05, .02)], p[0], p[1], p[2], steel(), 10, 'y')
        g.tube([(p[0], 0, p[2] + .05), (p[0], p[1], p[2])], .014, iron(), 5)
    g.wire(a_, b_, .22, .008)
    g.build()
    kinds = [('shirt', '#e8e0d0'), ('sock', '#c85a4a'), ('sock', '#c85a4a'), ('trousers', '#3a5a8a'), ('towel', '#e8c860'), ('dress', '#c86a8a'), ('shirt', '#5a8ac8'), ('towel', '#8ab08a')]
    for i, (kind, col) in enumerate(kinds):
        t = (i + .8) / (len(kinds) + .6)
        x, z = a_[0] + (b_[0] - a_[0]) * t, a_[2] + (b_[2] - a_[2]) * t - .22 * 4 * t * (1 - t)
        with grab() as o:
            g = G('garment noink')
            garment(g, x, -.42, z, kind, col)
            g.build()
        K.sprite(f'wash{i}', 'sway', U(x), SY(z, -.42), o, amp=[3.4, 6, 6, 4, 2.8, 3.6, 3.4, 2.8][i], speed=.9 + .13 * (i % 4))
    # life on the steps of number 33: somebody just went in for more lemonade
    g = G('stoop things')
    st.boombox(g, X(231), -.30, 0, '#4a4a58')
    st.chair(g, 199, 218.4, '#3a8a5a', kind='lawn')
    st.crates(g, 202, 218.6, 1, ('#c84a3a',), fill='bottles')
    pottery(g, X(98), -.3, 0, .15, 'bush')
    pottery(g, X(126), -.3, 0, .15, 'flowers')
    st.bags(g, 294, 218, 3)
    g.box(X(262) - .1, X(262) + .1, -.35, -.2, 0, .16, wood('#8a6a4a'))
    g.build()
    # notices
    w = Face(94, 300, 40, name='bills')
    w.picture(art2d.poster('lostcat'), 234.6, 163, .34, .48, -.04, fade=.25)
    flat('#1e4a6a', .71)                                    # a sign hung here once: its material keeps the numbers of all later ones (see kit.arch.aside)


# ================================================================================================= the Lucky Spoon, x 304..616
WINS = [(311, 347), (351, 387), (391, 427), (481, 517), (521, 557), (561, 597)]


def diner(K):
    RED = paint('#c5302c', .35, .2, .45, under='#5a4038')
    CREAM = paint('#efe4cc', .35, .15, .5, under='#8a8078')
    CH, VINYL = chrome(), paint('#b3202a', .3, 0., .2, coat=.4)
    u0, u1, x0, x1, dx = 304, 616, X(304), X(616), X(460)
    g = G('diner')
    # ---- the front: tiled skirt, chrome sill, a ribbon of windows between fluted enamel panels, red cap with two neon lines
    z1 = Z(195.5)
    door = (dx - .50, dx + .50, 0, Z(147))
    g.box(x0, x1, -.02, .25, 0, .10, steel())
    g.holes(x0, x1, .10, z1, [door], 0, .25, checker())
    for a, b in ((x0, dx - .5), (dx + .5, x1)):
        g.box(a, b, -.08, .25, z1, z1 + .06, CH)
        g.box(a, b, -.035, .02, .30, .34, RED)
    za, zb = Z(192), Z(122)
    g.holes(x0, x1, z1 + .06, Z(112), [(X(a), X(b), za, zb) for a, b in WINS] + [door, (X(442), X(478), Z(147), zb)], 0, .25, CREAM)
    for a, b in ((304, 310.5), (601.5, 616)):                # rounded corners of steel, the way the railway-car builders made them
        n = int((b - a) / 1.6)
        for k in range(n):
            x = X(a + (k + .5) * (b - a) / n)
            g.tube([(x, -.02, z1 + .06), (x, -.02, Z(112))], .026, CH, 7)
    for a, b in ((347.5, 350.5), (388, 391), (428.5, 440), (480, 480.6), (518, 521), (558, 561)):
        n = max(1, int((b - a) / 2.2))
        for k in range(n):                                  # fluting
            x = X(a + (k + .5) * (b - a) / n)
            g.box(x - .022, x + .022, -.03, .0, za + .02, zb - .02, RED if n == 1 else CREAM)
    broken = K.state == 'dot_window'
    for i, (a, b) in enumerate(WINS):
        xa, xb = X(a), X(b)
        for p, q, c, d in ((xa, xa + .05, za, zb), (xb - .05, xb, za, zb), (xa + .05, xb - .05, zb - .05, zb), (xa + .05, xb - .05, za, za + .05)):      # (no two in one plane: black corners)
            g.box(p, q, -.03, .12, c, d, CH)
        g.box(xa - .07, xb + .07, -.16, .02, zb + .03, zb + .09, RED)      # little eyebrow with a lamp in it
        g.box(xa + .1, xb - .1, -.13, -.06, zb + .01, zb + .03, emit('#ffe2b0', 5, 2.6))
        if broken and i == 3:                               # boards and tape where the bottle came through
            for k in range(7):
                z = za + .13 + k * .385
                g.slab([(xa - .05, z - .16), (xb + .05, z - .16 + .03 * (k % 2)), (xb + .05, z + .16), (xa - .05, z + .16 - .02 * (k % 3))], -.075, -.035, wood(('#b08a5a', '#a07a50', '#b8945f')[k % 3]))
                for q in (xa + .02, xb - .02):
                    g.ball(q, -.08, z, .014, iron(), 6)
            geo.card(art2d.label('STILL OPEN HON', '#e8dcc0', '#b3202a', 'PermanentMarker-Regular.ttf', 300, 110), (xa + xb) / 2, Z(156), .92, .34, y=-.09, rot=.03, name='card sharp')
        else:
            g.quad(xa, xb, za, zb, .05, glass(refl=.07, dirt=.05))
            n = 7                                           # scalloped valance
            for k in range(n):
                w = (xb - xa) / n
                g.slab([(xa + k * w, zb - .12), (xa + (k + .5) * w, zb - .20), (xa + (k + 1) * w, zb - .12), (xa + (k + 1) * w, zb), (xa + k * w, zb)], .15, .17, cloth('#c8302c' if k % 2 else '#efe4d0'))
    for k in range(3):
        g.box(x0, x1, -.06, .02, Z(112) + .03 + k * .085, Z(112) + .085 + k * .085, CH)
    g.box(X(u0 - 2), X(u1 + 2), -.34, .3, Z(104), Z(96.5), RED)
    g.box(X(u0 - 2), X(u1 + 2), -.38, .3, Z(96.5), Z(95), CH)
    g.quadz(x0, x1, .3, 2.75, Z(98), tar('#4a4450'))         # roof, seen a little from above
    g.box(x0, x1, 2.7, 2.8, Z(98), Z(98) + .22, CREAM)
    q = G('neon lines')
    q.tube([(x0, -.41, Z(98.5)), (x1, -.41, Z(98.5))], .022, emit('#ff5a50', 9, 3.2), 8)
    q.tube([(x0, -.41, Z(102)), (x1, -.41, Z(102))], .022, emit('#58e0ff', 8, 3.0), 8)
    q.build()
    for k in range(5):                                      # what the two tubes throw on the wall below
        geo.light('AREA', (X(335 + k * 62), -.30, Z(106)), 7, '#ff8a80', 1.6, (math.radians(-30), 0, 0), .1)
    # ---- door under its awning
    for a, b in ((dx - .50, dx - .44), (dx + .44, dx + .50)):
        g.box(a, b, -.03, .2, 0, door[3], RED)
    g.box(dx - .5, dx + .5, -.035, .2, door[3] - .07, door[3], RED)
    g.box(dx - .44, dx + .44, .06, .12, 0, .55, RED)
    for a, b in ((dx - .44, dx - .36), (dx + .36, dx + .44)):
        g.box(a, b, .06, .12, .55, 2.28, RED)
    g.box(dx - .44, dx + .44, .06, .12, 2.28, 2.46, RED)
    g.quad(dx - .36, dx + .36, .55, 2.28, .085, glass(refl=.07, dirt=.05))
    g.box(dx - .40, dx + .40, .045, .06, .08, .38, CH)
    g.tube([(dx + .30, 0, .95), (dx + .30, 0, 1.45)], .02, CH, 8)
    g.box(dx - .62, dx + .62, -.36, .05, 0, .03, steel())
    geo.card(art2d.label('PUSH', '#d8b04a', '#2a2030'), dx + .14, 1.12, .22, .10, y=.08, name='card sharp')
    geo.card(art2d.label('37', '#1e4a8a', '#f4efe4', w=130), X(439), Z(158), .24, .19, y=-.05, name='card sharp')
    geo.card(art2d.label('COME IN', '#efe4d0', '#b3202a'), dx - .12, .72, .34, .13, y=.08, name='card sharp')
    f = Face(u0, u1, 98, name='diner trim')
    f.awning(437, 483, 113, .95, .46)
    f.g.build()
    with grab() as o:
        text('OPEN', dx, 2.03, .13, emit('#ff5040', 12, 3.8), neon=.012, y=.03)
    K.flicker('open', (447, 473, 152, 166), o, 'blink', period=2.4, duty=.8)
    with grab() as o:
        text('EAT', X(329), Z(142), .34, emit('#6af0ff', 11, 3.4), font='Righteous-Regular.ttf', neon=.016, y=.1)
        geo.light('AREA', (X(329), -.12, Z(142)), 12, '#6af0ff', .9, (math.radians(-90), 0, 0), .3)
    K.flicker('eat', (312, 346, 130, 156), o, 'buzz')
    TX = flat('#3a2a34')
    text('COUNTER SERVICE  -  PIES BAKED DAILY', X(369), Z(108.8), .1, TX, font='BebasNeue-Regular.ttf', y=-.065, ext=.003, name='t sharp')
    text('AIR CONDITIONED  -  SINCE 1938', X(545), Z(108.8), .1, TX, font='BebasNeue-Regular.ttf', y=-.065, ext=.003, name='t sharp')
    g.build()
    roof_sign(K, RED)
    inside(K, VINYL, CH, RED, dx)
    # ---- on the roof
    g = G('diner roof')
    roofvent(g, 322, 97, 1.0, 'box')
    roofvent(g, 342, 97, 1.4, 'turbine')
    roofvent(g, 584, 97, 1.2, 'hood')
    g.box(X(598), X(612), .9, 1.9, Z(98), Z(98) + .55, galv())
    for k in range(5):
        g.box(X(599), X(611), .88, .9, Z(98) + .08 + k * .09, Z(98) + .11 + k * .09, iron())
    aerial(g, 607, 97, 2.2, 1.4)
    g.build()
    K.add_ambient('steam', 582, 72, rate=.6)
    K.glow(460, 152, 120, '#ffc070', .10)
    # ---- on the pavement in front of the glass
    g = G('diner foot')
    st.crates(g, 607, 218.4, 2, fill='bottles')
    g.lathe([(.12, 0), (.15, .52), (.15, .56), (.13, .56), (0, .5)], X(434), -.28, 0, chrome(), 16)
    pottery(g, X(307), -.3, 0, .17, 'bush')
    pottery(g, X(484), -.3, 0, .15, 'flowers')
    g.build()
    st.sandwich(K, 414, 218.5, art2d.board(("DOT'S SPECIALS", 'MEATLOAF 3.95', 'PATTY MELT 3.25', 'SOUP 1.50', 'PIE OF THE DAY 1.20'), w=220, h=260), .56, .86)
    if broken:
        st.shards(K, 503, 217, 18, 40)


def roof_sign(K, RED):
    """the big sign: a tin box on an iron frame, bulbs running round it, two neon words, the cyan spoon"""
    g = G('roof sign')
    za, zb = Z(92), Z(57)
    xa, xb = X(352), X(568)
    zc = (za + zb) / 2
    g.box(xa, xb, -.30, -.04, za, zb, paint('#2a2230', .5, .2, .4))
    for a, b, c, d in ((xa - .07, xb + .07, za - .09, za), (xa - .07, xb + .07, zb, zb + .09), (xa - .07, xa, za, zb), (xb, xb + .07, za, zb)):
        g.box(a, b, -.36, 0, c, d, RED)
    I = iron()
    for u in (364, 412, 460, 508, 556):                     # frame, leaning back on the roof
        g.box(X(u) - .04, X(u) + .04, 0, .08, Z(97), zb + .3, I)
        g.tube([(X(u), .06, zb + .1), (X(u), 1.5, Z(97.5))], .026, I, 6)
    for a, b in ((364, 412), (412, 460), (460, 508), (508, 556)):
        g.tube([(X(a), .05, Z(97)), (X(b), .05, zb + .28)], .014, I, 4)
        g.tube([(X(b), .05, Z(97)), (X(a), .05, zb + .28)], .014, I, 4)
    g.box(X(358), X(562), -.02, .06, zb + .26, zb + .31, I)
    g.build()
    # three chains of bulbs: the engine puts them out in turn, so the light runs round the sign
    n = 45
    pts = [(xa + (xb - xa) * i / n, zb + .045) for i in range(n + 1)] + [(xa + (xb - xa) * (n - i) / n, za - .045) for i in range(n + 1)]
    for k in range(3):
        with grab() as o:
            q = G('bulbs')
            bulbs(q, [(x, -.38, z) for i, (x, z) in enumerate(pts) if i % 3 == k], .034)
            q.build()
        K.flicker(f'chase{k}', (349, 571, 53, 96), o, 'chase', step=k, steps=3, period=.6)
    with grab() as o:
        text('LUCKY SPOON', X(476), zc, .56, emit('#ffb42e', 16, 3.4), neon=.018, y=-.41, width=X(158))
        geo.light('AREA', (X(470), -.80, zc), 60, '#ffb040', 5.4, (math.radians(-90), 0, 0), .8)
    text('LUCKY SPOON', X(476), zc, .56, RED, y=-.33, ext=.012, width=X(158), name='text')
    K.flicker('lucky', (388, 566, 58, 92), o, 'buzz', every=[9, 26])
    with grab() as o:
        q, xs = G('spoon'), X(371)
        q.tube([(xs + .14 * math.sin(t), -.40, zc + .24 + .18 * math.cos(t)) for t in (i * 2 * math.pi / 20 for i in range(21))], .019, emit('#7ae8ff', 12, 3.6), 7)
        q.tube([(xs, -.40, zc + .06), (xs, -.40, zc - .42)], .023, emit('#7ae8ff', 12, 3.6), 7)
        q.build()
        geo.light('AREA', (xs, -.7, zc), 14, '#7ae8ff', .5, (math.radians(-90), 0, 0), .9)
    K.flicker('spoon', (362, 381, 56, 94), o, 'buzz', every=[14, 40])
    K.glow(460, 74, 110, '#ffcf5a', .16, link='lucky')


def inside(K, VINYL, CH, RED, dx):
    """what you see through the windows: booths with guests, the counter with Marv behind it, the menu"""
    g = G('diner inside')
    r = R()
    x0, x1, zi, di = X(304), X(616), Z(112), 2.7
    mid = [(X(a) + X(b)) / 2 for a, b in WINS]
    INC = flat('#f0cf94', .8)
    g.box(x0, x1, .25, di, -.02, 0, checker('#2a2630', '#d8cdb8', .42, .25))
    g.box(x0, x1, di, di + .06, 0, zi, INC)
    for a, b in ((x0, x0 + .1), (x1 - .1, x1)):
        g.box(a, b, .25, di, 0, zi, INC)
    g.box(x0, x1, .25, di + .06, zi, zi + .1, flat('#cbb48c', .9))
    g.box(x0 + .1, x1 - .1, di - .03, di, .95, 1.50, checker('#c5302c', '#efe4cc', .13, .3))
    g.box(x0 + .1, x1 - .1, di - .035, di, 1.50, 1.54, CH)
    g.box(x0 + .1, x1 - .1, 1.95, 2.3, 0, 1.03, VINYL)       # counter
    g.box(x0 + .1, x1 - .1, 1.90, 2.34, 1.03, 1.09, CH)
    for i in range(3):
        g.box(x0 + .1, x1 - .1, 1.935, 1.95, .2 + i * .25, .24 + i * .25, CH)
    for i in range(16):
        x = x0 + .5 + i * .68
        g.lathe([(.02, 0), (.15, .01), (.03, .06), (.03, .6), (.18, .62), (.19, .72), (0, .73)], x, 1.62, 0, VINYL, 12)
    for m in mid[1:]:                                       # shelf with glasses, jars and bottles behind the counter
        a = m - .58
        g.box(a, a + 1.16, di - .26, di - .02, 1.56, 1.60, CH)
        for j in range(8):
            h = r.uniform(.08, .20)
            g.lathe([(.045, 0), (.05, h * .7), (.02 if j % 3 else .05, h * .85), (.02 if j % 3 else .05, h), (0, h)], a + .09 + j * .14, di - .14, 1.60, flat(r.choice(['#c84a3a', '#e8d8b0', '#4a7a6a', '#d89a3a', '#e8e4f0', '#8ac0c8']), .3), 9)
    menus = [('BURGERS', 'PLAIN 1.95', 'CHEESE 2.25', 'PATTY MELT 3.25'), ('EGGS', 'ANY WAY 1.40', 'HASH 1.95', 'STEAK 4.75'), ('PIE', 'APPLE 1.20', 'CHERRY 1.25', 'COCONUT 1.35'), ('SHAKES', 'VANILLA 1.10', 'CHOC 1.10', 'MALT 1.25'), ('COFFEE', 'BOTTOMLESS .50', 'TO GO .60', 'DECAF NO')]
    for m, b in zip(mid[1:], menus):
        geo.card(art2d.board(b, w=260, h=150), m, 2.09, 1.14, .62, y=di - .30, glow=.7, name='card sharp')
    for m in (mid[2] + .3, mid[4] - .3):                    # coffee urns, the pie case, the till
        g.lathe([(.12, 0), (.14, .05), (.14, .42), (.10, .48), (0, .52)], m, 2.12, 1.09, CH, 16)
    m = mid[3]
    g.box(m - .42, m + .42, 2.0, 2.26, 1.09, 1.50, glass(refl=.12, dirt=0.))
    g.box(m - .43, m + .43, 1.99, 2.27, 1.50, 1.53, CH)
    for k in range(6):
        g.lathe([(.10, 0), (.11, .05), (0, .08)], m - .28 + (k % 3) * .28, 2.12, 1.11 + .19 * (k // 3), flat(('#c8843a', '#a84a3a', '#e8d8b0', '#c8843a', '#8a5a3a', '#d8a048')[k]), 12)
    g.box(mid[1] - .16, mid[1] + .16, 2.02, 2.28, 1.09, 1.30, CH)
    g.box(mid[1] - .12, mid[1] + .12, 2.14, 2.28, 1.30, 1.42, CH)
    for k, xm in enumerate(mid):                            # a booth at every window
        for sd in (-1, 1):
            g.box(xm + sd * .56, xm + sd * .66, .55, 1.4, 0, 1.12, VINYL)
            g.box(xm + sd * .34, xm + sd * .60, .55, 1.4, 0, .48, VINYL)
            g.box(xm + sd * .54, xm + sd * .68, .53, 1.42, 1.12, 1.16, CH)
        g.box(xm - .30, xm + .30, .42, 1.30, .74, .79, flat('#f4efe6', .3))
        g.box(xm - .31, xm + .31, .41, 1.31, .72, .745, CH)
        g.tube([(xm, 1., 0), (xm, 1., .74)], .04, CH, 8)
        for q, c in ((-.06, '#c0281e'), (.01, '#e0b030')):
            g.lathe([(.03, 0), (.035, .11), (.012, .15), (.01, .18), (0, .18)], xm + q, .52, .79, flat(c, .3), 10)
        g.box(xm + .06, xm + .14, .48, .56, .79, .90, CH)
        if k != 3:                                          # plates and cups
            for sd in (-1, 1):
                g.lathe([(.05, 0), (.12, .02), (0, .015)], xm + sd * .19, .62, .79, flat('#f4f0e8', .2), 14)
                g.ball(xm + sd * .19, .62, .82, .06, flat(('#c8843a', '#d8b04a', '#a84a3a')[(k + sd) % 3]), 8, rz=.03)
                g.lathe([(.035, 0), (.045, .09), (.036, .09), (0, .03)], xm + sd * .10, .80, .79, flat('#f4f0e8', .2), 12)
        g.tube([(xm, .95, zi), (xm, .95, zi - .42)], .01, flat('#1c1a20', .8), 5)
        g.lathe([(.03, .22), (.06, .2), (.21, .02), (.22, 0), (.19, 0)], xm, .95, zi - .64, RED, 18)
        g.ball(xm, .95, zi - .61, .06, emit('#ffdca0', 26, 4.4), 10)
        geo.light('POINT', (xm, .95, zi - .74), 60, '#ffc680', .09)
        geo.light('AREA', (xm, .30, zi - .3), 26, '#ffe0b8', 1.1, (math.radians(58), 0, 0), .3)
    for i in range(6):
        geo.light('AREA', (x0 + 1 + i * 1.9, 1.7, zi - .05), 120, '#ffcf92', 1.2, (0, 0, 0))
    # wall clock and a ceiling fan over the aisle
    g.lathe([(.17, 0), (.17, -.04), (.14, -.045), (0, -.045)], X(454), di - .03, 2.52, flat('#f4efe4', .3), 20, 'y')
    g.ring(X(454), 0, 2.52, .15, .18, di - .09, di - .03, RED, 24)
    g.box(X(454) - .008, X(454) + .008, di - .09, di - .08, 2.52, 2.63, flat('#1c1a20'))
    g.box(X(454), X(454) + .08, di - .09, di - .08, 2.51, 2.53, flat('#1c1a20'))
    g.build()
    # guests: most sit still, two of them talk
    clip = lambda k: (WINS[k][0] + 1.8, WINS[k][1] - 1.8, 128, 191)
    seat = lambda k, sd: mid[k] + sd * .42
    for c, k, sd, dr in (('townd', 5, 1, 0), ('towna', 0, -1, 3), ('townb', 1, 1, 2), ('townc', 2, -1, 4), ('townd', 0, 1, 5)):
        person(c, seat(k, sd), 1.02, -.36, flip=sd > 0, dress=dr)
    living('eat_a', 'townc', seat(1, -1), 1.02, -.36, clip=clip(1), wait=[2, 7], dress=1)
    living('eat_b', 'towna', seat(4, 1), 1.02, -.36, flip=True, clip=clip(4), wait=[1, 6])
    person('townb', seat(4, -1), 1.02, -.36, dress=7)
    living('marv', 'marv', mid[5] - .25, 2.42, 0., clip=clip(5), n=4, wait=[3, 9])
    person('townd', X(449), 1.72, -.12, dress=8)             # at the counter, seen through the door


# ================================================================================================= laundromat, x 620..840
def laundromat(K):
    u0, u1 = 620, 840
    f = Face(u0, u1, 54, brick('#b0583e', '#94452f'), trim=stone('#cdb898'), name='suds')
    f.windows((649, 703, 757, 811), 69, 18, 31, lit=(1, 3), fill={0: 'blind', 1: 'plant', 2: 'fan', 3: 'person'}, head='hood')
    f.ac(757, 101)
    f.planter(649, 102)
    f.planter(811, 102)
    f.cornice(brackets=8)
    f.band(107.5, .09, .06)
    f.roof(2.4)
    f.sign(628, 832, 113, 130, 'SUDS & DUDS', bg='#2c62c0', lamps=4)
    g = f.g
    for u, z, r in ((642, 121, .12), (650, 118.5, .07), (652, 124.5, .05), (818, 121, .12), (809, 118.5, .07), (807, 124.8, .05)):
        g.lathe([(r, 0.), (r * .92, -.025), (r * .8, 0.)], X(u), -.27, Z(z), paint('#e9e4da', .3, .1, .2), 20, 'y')
    s = f.shop(630, 830, 134, 206, mull=(695, 764), depth=2.6, wall='#9cc4cc', floor=checker('#6f8f98', '#cfd8d4', .4, .3), base_mat=concrete('#9a928a'), ceil=flat('#c8d4d0', .9))
    # two layers of machines: washers below, dryers above; three washers are running
    W, D_ = paint('#e6e4dc', .35, .15, .4), paint('#d0d6d4', .35, .15, .4)
    yb, n = 1.75, 9
    step_ = (s.x1 - s.x0 - .5) / n
    CH = chrome()
    for i in range(n):
        x = s.x0 + .25 + step_ * (i + .5)
        for z, m, h in ((.02, W, .86), (.92, D_, .80)):
            y = yb if z < .5 else yb + .12
            g.box(x - .33, x + .33, y, y + .7, z, z + h, m)
            g.box(x - .33, x + .33, y - .012, y, z + h - .13, z + h - .03, CH)
            g.lathe([(.26, 0.), (.25, -.035), (.20, -.04), (.185, -.01)], x, y - .002, z + .36, CH, 22, 'y')
            g.lathe([(.185, .06), (0, .06)], x, y - .002, z + .36, flat('#16222c', .3), 22, 'y')
            g.lathe([(.03, 0), (.03, -.03), (0, -.03)], x - .22, y, z + h - .08, paint('#c5302c'), 10, 'y')
            g.box(x + .08, x + .26, y - .02, y, z + h - .10, z + h - .06, emit('#a0ffc0', 2) if (i * 7 + int(z * 9)) % 3 else rubber())
            if not (z < .5 and i in (3, 4, 5)):
                for q in range(3):                          # still washing behind the glass
                    a = q * 2.1 + i
                    g.ball(x + .09 * math.cos(a), y + .02, z + .33 + .06 * math.sin(a), .075, flat(R().choice(['#c84a4a', '#e8e0d0', '#5a8ac0', '#d8b04a', '#6a9a6a'])), 8, ry=.03)
                g.lathe([(.185, -.012), (0, -.03)], x, y - .002, z + .36, glass('#a8d8e8', .16, .03, 0.), 22, 'y')
    g.box(s.x0 + .1, s.x1 - .1, yb - .02, yb + .8, 1.74, 1.80, CH)
    drums = []
    for i in (3, 4, 5):
        x = s.x0 + .25 + step_ * (i + .5)
        q = G('drum noink')
        for k in range(3):
            for a, c in ((0, ('#c84a4a', '#5a8ac0', '#d8b04a')[i - 3]), (1.0, '#e8e0d0')):
                t = k * 2 * math.pi / 3 + a
                q.ball(.10 * math.cos(t), 0, .10 * math.sin(t), .07, flat(c), 8, ry=.03)
        o = q.build()
        o.location = (x, yb + .02, .38)
        drums.append(o)
        g.lathe([(.185, -.012), (0, -.03)], x, yb - .002, .38, glass('#a8d8e8', .16, .03, 0.), 22, 'y')
    xs = [U(s.x0 + .25 + step_ * (i + .5)) for i in (3, 4, 5)]

    def spin(i):
        for k, o in enumerate(drums):
            o.rotation_euler = (0, (1 if k % 2 else -1) * i * 2 * math.pi / 18, 0)
    yy = SY(.38, yb)
    K.anim('drums', (xs[0] - 6, xs[2] + 6, yy - 6, yy + 6), 6, 12, spin)
    with grab() as o:                                       # the left tube is dying
        s.tubes(1, 210, '#d4f2ff', y=1.5)
        for q in o:
            q.location.x -= 2.3
    K.flicker('tube', (628, 712, 131, 214), o, 'buzz', every=[4, 13])
    for x in (0., 2.3):
        g.box(X(730) + x - .65, X(730) + x + .65, 1.43, 1.57, s.z1 - .10, s.z1 - .02, flat('#d8d8d8'))
        g.tube([(X(730) + x - .6, 1.5, s.z1 - .13), (X(730) + x + .6, 1.5, s.z1 - .13)], .025, emit('#d4f2ff', 18, 5), 8)
        geo.light('AREA', (X(730) + x, 1.5, s.z1 - .18), 210, '#d4f2ff', 1.2, (0, 0, 0), .3)
    s.fill(95, '#e4f8ff')
    # folding table, orange chairs, a notice board
    TB = flat('#efeae0', .3)
    g.box(X(640), X(676), .72, 1.18, .72, .76, TB)
    for u in (642, 674):
        g.box(X(u) - .02, X(u) + .02, .75, 1.14, 0, .72, CH)
    g.box(X(646), X(654), .8, 1.08, .76, 1.0, wood('#d8a060'))
    for k in range(4):
        g.box(X(663) - .16, X(663) + .16, .8, 1.1, .76 + k * .05, .80 + k * .05, flat(['#c84a4a', '#e8e0d0', '#5a8ac0', '#d8b04a'][k]))
    for k in range(4):
        x = X(776 + k * 12)
        m = paint('#d86a2a', .4, .1, .3)
        g.box(x - .17, x + .17, .60, .95, .42, .46, m)
        g.box(x - .17, x + .17, .93, .97, .46, .86, m)
        for a in (-.12, .12):
            g.tube([(x + a, .65, 0), (x + a, .65, .42)], .012, CH, 5)
    person('townb', X(800), .78, -.1, dress=3)
    living('folding', 'townd', X(684), 1.0, 0., clip=(631, 830, 135, 205), wait=[2, 6], flip=True, dress=6)
    f.done()
    text('WASH 75c    DRY 25c', X(728), Z(141), .21, flat('#d8402c', .5), font='BebasNeue-Regular.ttf', y=.02, ext=.002, bev=0, name='t sharp')
    text('OPEN 7 AM - 10 PM', X(662), Z(202), .10, flat('#f4f0e4'), font='BebasNeue-Regular.ttf', y=.02, ext=.002, bev=0, name='t sharp')
    geo.card(art2d.label('NO DYEING', '#f4efe4', '#1e4a8a'), X(820), Z(146), .42, .17, y=.02, name='card sharp')
    geo.card(art2d.label('LOST SOCKS: ASK', '#f0d878', '#2a2030'), X(640), Z(146), .44, .17, y=.02, rot=.04, name='card sharp')
    geo.card(art2d.label('39', '#1e4a8a', '#f4efe4', w=130), X(625.4), Z(152), .24, .19, y=-.02, name='card sharp')
    # roof: the street's water tank and Hank's pigeons
    g = G('suds roof')
    tank(g, 716, 54, 1.4, .74, 1.08, .68)
    coop(g, 768, 54, 1.2)
    chimney(g, 640, 54, 1.0, .7, 1.0, 2)
    aerial(g, 668, 54, 1.0, 1.4)
    roofvent(g, 806, 54, 1.2, 'turbine')
    g.build()
    # at the foot of the wall: a bench where the kid waits, the phone, the fire brigade's pipe
    g = G('suds foot')
    m = wood('#8a5a3a')
    for k in range(3):
        g.box(X(748), X(790), -.44 + k * .13, -.34 + k * .13, .42, .46, m)
    for u in (752, 786):
        g.box(X(u) - .04, X(u) + .04, -.44, -.06, 0, .42, iron())
    g.box(X(779) - .15, X(779) + .15, -.36, -.12, .46, .62, cloth('#d8d0c0'))
    st.crates(g, 744, 218.2, 1, ('#3a6aa8',))
    st.payphone(g, 835, 0.)
    st.standpipe(g, 624, 216.5)
    g.build()
    w = Face(620, 840, 54, name='w')
    w.pipe(618, 60)
    w.conduit([(628, 104), (628, 133)])
    w.g.build()
    geo.card(art2d.label('CALL 1620 AM', '#1e2a4a', '#ffcf6a'), X(835), Z(202), .32, .13, y=-.02, name='card sharp')
    K.glow(730, 172, 90, '#d8f4ff', .10, link='tube')


# ================================================================================================= the alley, x 840..900
def alley(K):
    g = G('alley')
    xa, xb, dp = X(840), X(900), 5.4
    g.box(xa, xb, .0, dp, -.3, .004, asphalt('#3c3644', .75))
    g.box(xa - .2, xb + .2, dp, dp + .3, 0, 3.3, brick('#94584a', '#7a443c', grime=1.))      # wall at the end with a lit back door
    g.box(xa - .2, xb + .2, dp - .08, dp + .38, 3.3, 3.42, stone('#a89888'))
    for z in (0, 1):                                        # broken bottles set in the top of the wall
        for k in range(14):
            x = xa + (xb - xa) * (k + .5) / 14
            g.poly([(x - .03, dp + .1 + z * .1, 3.42), (x + .03, dp + .1 + z * .1, 3.42), (x + .01, dp + .1 + z * .1, 3.5 + .06 * (k % 3))], flat('#6a9a6a', .1, .8))
    g.box(xb - 1.05, xb - .25, dp - .05, dp, 0, 2.05, paint('#7a3a30', .5, .4, .7))
    g.box(xb - 1.0, xb - .3, dp - .06, dp - .05, 1.35, 1.9, emit('#ffb060', 3.2, 1.6))
    geo.light('POINT', (xb - .65, dp - .7, 2.3), 130, '#ff9a58', .1)
    G1 = paint('#2f5a48', .5, .5, .9, under='#7a4a30')
    # bin with the lid propped open, bags, a mattress nobody wanted
    g.box(xa + .10, xa + 1.02, 1.55, 2.5, .12, 1.02, G1)
    for k in range(5):
        g.box(xa + .16 + k * .19, xa + .20 + k * .19, 1.52, 1.55, .16, .98, G1)
    g.prism([(1.5, 1.02), (2.55, 1.02), (2.55, 1.30)], xa + .08, xa + .58, paint('#254a3c', .5, .5, .9, under='#7a4a30'))
    g.poly([(xa + .6, 2.5, 1.02), (xa + 1.02, 2.5, 1.02), (xa + 1.02, 2.62, 1.75), (xa + .6, 2.62, 1.75)], paint('#254a3c', .5, .5, .9, under='#7a4a30'))
    st.bags(g, 868, 201, 5, spread=.5)
    st.bags(g, 850, 210, 3, spread=.25)
    g.slab([(xb - .62, .02), (xb - .10, .02), (xb - .04, 1.72), (xb - .52, 1.72)], 1.1, 1.3, cloth('#d8d0c0', '#8aa0c0', .12))
    zz = st.boxes(g, 888, 211, 2)
    st.crates(g, 846, 199.5, 2)
    # fire escape on the right-hand wall, seen edge on
    I = iron()
    for lv in (2.75, 4.75):
        g.box(xb - .95, xb, 1.4, 4.0, lv, lv + .04, I)
        for q in (.45, .9):
            g.box(xb - .97, xb - .93, 1.4, 4.0, lv + q - .015, lv + q + .015, I)
            g.box(xb - .95, xb, 1.38, 1.42, lv + q - .015, lv + q + .015, I)
        for k in range(8):
            g.box(xb - .95 + k * .13, xb - .935 + k * .13, 1.385, 1.40, lv, lv + .9, I)
    for sd in (0, .4):
        g.tube([(xb - .85 + sd, 1.45, 1.0), (xb - .85 + sd, 1.45, 3.3)], .016, I, 5)
    for k in range(9):
        g.tube([(xb - .85, 1.45, 1.1 + k * .25), (xb - .45, 1.45, 1.1 + k * .25)], .011, I, 5)
    g.tube([(xa + .10, .9, 0), (xa + .10, .9, Z(50))], .055, galv(), 8)
    # wires and one more washing line high up
    g.wire((xa, .5, Z(66)), (xb, .7, Z(60)), .2)
    g.wire((xa, .4, Z(72)), (xb, 1.2, Z(78)), .16)
    washing(g, (xa, 2.4, Z(74, 2.4)), (xb, 2.6, Z(70, 2.6)), 4, .22)
    g.build()
    with grab() as o:                                       # lamp on the laundromat's corner
        q = G('alley lamp')
        x, z = xa + .42, Z(118, .5)
        q.tube([(xa, .5, z + .16), (x - .1, .5, z + .2), (x, .5, z + .12)], .018, I, 6)
        q.lathe([(.14, 0), (.06, .11), (0, .12)], x, .5, z, paint('#2f6a4c', .5, .3, .5), 14)
        q.ball(x, .5, z - .03, .055, emit('#ffc878', 26, 5), 10)
        q.build()
        geo.light('POINT', (x, .5, z - .2), 120, '#ffb868', .06)
    K.flicker('alley', (838, 902, 100, 216), o, 'buzz', every=[7, 19])
    K.glow(852, 119, 22, '#ffc070', .2, link='alley')
    q = G('cat')
    st.cat(q, 862, 1.75, 1.32, '#2a2430')
    q.build()
    K.add_ambient('steam', 884, 168, rate=.7)


# ================================================================================================= Rosie's Records, x 900..1160
def rosie(K):
    """shut: three roller shutters, posters, the mark of a brick. State rosie_open: Tess has the lights on. State rosie_raid: the Gray Jackets were here"""
    is_open = K.state in ('rosie_open', 'rosie_raid', 'window_open', 'line_plate') or bool(K.mood)
    raid = K.state == 'rosie_raid'
    u0, u1 = 900, 1160
    r = random.Random(41)                                   # own dice, so both states share every brick
    old = K.rng
    K.rng = r
    f = Face(u0, u1, 50, brick('#b5664a', '#94493a', whitewash=.25), trim=stone('#d8c8a8'), name='rosie')
    GR = paint('#2f6a4c', .45, .12 if is_open else .45, .4 if is_open else .8, under='#5e4a38')
    ups = (925, 995, 1065, 1135)
    if is_open:
        f.win(ups[0], 66, 18, 30, 'boarded')
        if K.state == 'window_open':
            unbuilt(f, lambda: f.win(ups[1], 66, 18, 30, lit=True, fill='lamp', cloth_='#c86a8a', head='stone'))
            with aside(76):
                sash_up(f, ups[1], 66, 18, 30, '#c86a8a', 'stone')
                sill_lamp(K, f, ups[1] + 1.5, 96)
        else:
            f.win(ups[1], 66, 18, 30, lit=True, fill='lamp', cloth_='#c86a8a', head='stone')
        f.win(ups[2], 66, 18, 30, lit=False, fill='bare')
        f.win(ups[3], 66, 18, 30, lit=True, fill='plant', cloth_='#4a7a8a', head='stone')
        for sd in (-1, 1):                                  # tape over the cracked pane
            f.g.slab([(X(1065) - .3, Z(94) if sd > 0 else Z(68)), (X(1065) - .24, Z(95) if sd > 0 else Z(69)), (X(1065) + .3, Z(68) if sd > 0 else Z(94)), (X(1065) + .24, Z(67) if sd > 0 else Z(93))][::(1 if sd > 0 else -1)], .10, .108, flat('#d8d0b8'))
    else:
        f.win(ups[0], 66, 18, 30, 'boarded')
        f.win(ups[1], 66, 18, 30, lit=False, fill='blind')
        f.win(ups[2], 66, 18, 30, 'broken', lit=False, fill='bare')
        f.win(ups[3], 66, 18, 30, lit=False, fill='nets')
    K.rng = random.Random(42)
    f.ac(960, 100, drip=True)
    f.star(890 + 70, 62)
    f.star(1030, 62)
    f.star(1100, 62)
    f.cornice(mat=paint('#4a6a58', .6, .4, .7, under='#b8a890'), brackets=9)
    f.roof(2.0)
    g = f.g
    # shop front: fascia, pilasters, stall risers
    g.box(X(904), X(1156), -.24, 0, Z(120), Z(104), GR)
    g.box(X(902), X(1158), -.32, 0, Z(104), Z(101.5), GR)
    g.box(X(902), X(1158), -.28, 0, Z(122), Z(120), GR)
    for a in (906, 1013, 1046, 1150):
        g.box(X(a), X(a) + .16, -.09, .02, 0, Z(122), GR)
        g.box(X(a) - .03, X(a) + .19, -.13, .02, 0, .35, GR)
        g.box(X(a) - .02, X(a) + .18, -.12, .02, Z(126), Z(122), GR)
    text("ROSIE'S RECORDS", X(1040), Z(112), .35, paint('#f0d9a0', .5, .05 if is_open else .6, .3 if is_open else .8, under='#4a5a4a'), y=-.25, ext=.025, width=X(152))
    g.lathe([(0, -.02), (.10, -.02), (.10, -.024), (.28, -.02), (.30, 0)], X(922), -.25, Z(112), flat('#18141c', .25), 28, 'y')
    g.lathe([(0, -.03), (.10, -.026)], X(922), -.25, Z(112), paint('#c5302c'), 20, 'y')
    fronts = ((912, 1011), (1052, 1147))
    for a, b in fronts:                                     # the boxes the shutters roll into, over both windows
        g.box(X(a) - .05, X(b) + .05, -.17, .02, Z(127.4), Z(122.2), GR)
        g.box(X(a) - .05, X(b) + .05, -.185, -.17, Z(127.4), Z(126.6), GR)
    if is_open:
        for i, u in enumerate((940, 990, 1070, 1130)):
            gooseneck(g, X(u), 0, Z(99), '#ffe2b0', 46)
        shop_open(K, f, fronts, GR, raid)
    else:
        shop_shut(K, f, fronts, GR)
    f.done()
    w = Face(900, 1160, 50, name='w')
    for u in (898, 1161):
        w.pipe(u, 56)
    w.g.build()
    g = G('rosie roof')
    K.rng = random.Random(43)
    chimney(g, 930, 50, 1.0, .7, 1.0, 2)
    roofvent(g, 1010, 50, 1.2, 'box')
    aerial(g, 1100, 50, 1.0, 1.9)                            # the pirate station's mast hides among the television aerials
    g.tube([(X(1064), 1.2, Z(50, 1.2) - .3), (X(1064), 1.2, Z(12, 1.2))], .02, iron(), 5)
    for k in range(5):
        z = Z(50, 1.2) + .5 + k * .2
        g.tube([(X(1064) - .16, 1.2, z), (X(1064) + .16, 1.2, z)], .008, iron(), 4)
    for sd in (-1, 1):
        g.wire((X(1064), 1.2, Z(16, 1.2)), (X(1064 + sd * 22), 1.2, Z(50, 1.2) - .3), .05, .005)
    g.build()
    K.rng = old


@art2d.cached
def bleached(name, k=.46, v=1):
    """a poster that has hung in the sun for years: the ink pale, the paper yellow, every word still there"""
    im = Image.open(art2d.poster(name)).convert('RGBA')
    out = Image.blend(im.convert('RGB'), Image.new('RGB', im.size, '#dccdb0'), k).convert('RGBA')
    out.putalpha(im.getchannel('A'))
    return out


SLAT, BAR = .105, .13                                       # height of a slat, of the bar at the foot of a shutter


@art2d.cached
def painted_record(size=2.36, z0=.44, n=560, v=1):
    """what Rosie had painted on the big shutter: a record, worn by thirty years of rolling up. size, z0 = metres on the shutter, so that the slats show"""
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    d, c = ImageDraw.Draw(im), n / 2
    d.ellipse((4, 4, n - 4, n - 4), fill='#2b2638')
    for q in (.90, .80, .71, .62, .53):
        d.ellipse((c - c * q, c - c * q, c + c * q, c + c * q), outline='#4c4560', width=4)
    for a in (28, 208):                                      # the shine of the grooves
        d.pieslice((14, 14, n - 14, n - 14), a, a + 26, fill='#5b5473')
    d.ellipse((c - c * .37, c - c * .37, c + c * .37, c + c * .37), fill='#c8402f')
    d.ellipse((c - c * .33, c - c * .33, c + c * .33, c + c * .33), outline='#f0c878', width=5)
    f = art2d.font('AlfaSlabOne-Regular.ttf', 52)
    d.text((c, c - c * .165), "ROSIE'S", font=f, fill='#ffe9bc', anchor='mm')
    d.text((c, c + c * .175), '33 1/3', font=art2d.font('BebasNeue-Regular.ttf', 44), fill='#ffe9bc', anchor='mm')
    d.ellipse((c - 9, c - 9, c + 9, c + 9), fill='#1a1622')
    k, lines = 0, Image.new('RGBA', (n, n), (0, 0, 0, 0))
    cut = ImageDraw.Draw(lines)
    while k * SLAT < size + SLAT:                            # the edges of the slats run through the paint
        y = n - (BAR + k * SLAT - z0) / size * n
        if 0 < y < n:
            cut.line((0, y, n, y), fill=(18, 13, 26, 150), width=5)
            cut.line((0, y - 6, n, y - 6), fill=(190, 180, 205, 90), width=2)
        k += 1
    im.alpha_composite(lines)
    r = random.Random(12)
    m = Image.new('L', (n, n), 0)
    ImageDraw.Draw(m).ellipse((4, 4, n - 4, n - 4), fill=255)
    m = art2d._rough(m, 'record', 9, 34, 96)
    q = ImageDraw.Draw(m)
    for _ in range(26):                                      # scratches run with the slats
        x, y = r.uniform(0, n), r.uniform(0, n)
        q.line((x, y, x + r.uniform(20, 130), y + r.uniform(-2, 2)), fill=0, width=r.choice((1, 2, 3)))
    im.putalpha(Image.composite(m, Image.new('L', (n, n), 0), im.getchannel('A').point(lambda v: 255 if v else 0)))
    return im


def shutter(g, a, b, dent=None):
    """a roller shutter, down to the pavement: slats, rails, a bar with its lock. dent = (x, y) where a brick has hit it: one slat has come out"""
    xa, xb, zt = X(a), X(b), Z(126.8)
    M, S_ = paint('#8c9896', .42, .28, .8, under='#75462f'), steel()
    dx, dz = (X(dent[0]), Z(dent[1])) if dent else (0, 0)
    n = int((zt - BAR) / SLAT) + 1
    for k in range(n):
        za = BAR + k * SLAT
        near = round((za - dz) / SLAT) if dent else 9        # 0 = the slat that was hit: its lower edge has jumped up, the one below hangs

        def skin(u, v):
            x, z = xa + .05 + (xb - xa - .1) * u, za + SLAT * .97 * v
            y = .050 - .030 * math.sin(math.pi * v) ** .8
            if dent:
                y += .070 * math.exp(-((x - dx) / .26) ** 2 - ((z - dz) / .20) ** 2)
            if near in (0, -1):
                s = math.exp(-abs((x - dx + .04) / .36) ** 2.4)
                z += .066 * s * (1 - v) if near == 0 else -.060 * s * v
                y -= .035 * s * (1 - v) if near == 0 else 0
            return x, y, min(z, zt)
        g.sheet(skin, 30 if dent else 1, 4, M)
    for x in (xa, xb - .06):
        g.box(x, x + .06, -.045, .10, 0, zt, S_)
    g.box(xa + .06, xb - .06, -.012, .05, .015, BAR - .01, metal('#6f7a7c', .4, .4, .7))
    xm = (xa + xb) / 2
    g.tube([(xm - .16, -.012, .075), (xm - .14, -.05, .075), (xm + .14, -.05, .075), (xm + .16, -.012, .075)], .012, S_, 6)
    g.box(xb - .34, xb - .24, -.045, -.012, .02, .12, brass())
    g.quad(xa, xb, 0, zt, .16, flat('#16121e', .9))


@art2d.cached
def brick_mark(v=1):
    """red dust where the brick has struck, and the scratches it has left on its way down"""
    im = Image.new('L', (300, 260), 0)
    d, r = ImageDraw.Draw(im), random.Random(3)
    d.polygon([(78, 60), (206, 38), (236, 104), (150, 132), (90, 118)], fill=255)
    for _ in range(26):
        a, q = r.uniform(0, 6.283), r.uniform(50, 124)
        d.line((150 + 40 * math.cos(a), 88 + 26 * math.sin(a), 150 + q * math.cos(a), 88 + q * .7 * math.sin(a)), fill=r.randrange(90, 220), width=r.choice((2, 3, 5)))
    for x in (112, 150, 171, 196):
        d.line((x, 110, x + r.uniform(-8, 14), 250 - r.uniform(0, 60)), fill=150, width=4)
    out = Image.new('RGBA', im.size, '#a04c38')
    out.putalpha(art2d._rough(im, 'brick', 4, 60, 170).point(lambda v: int(v * .88)))
    return out


def shop_shut(K, f, fronts, GR):
    g, r = f.g, R()
    dent = 989, 178
    for _ in range(10):                                     # sheets of plywood hung here once: nobody sees them any more, but the dice and the
        r.uniform(0, .04), r.uniform(0, .05)                # numbers of the materials behind them must fall as they did, or the whole street changes
        wood(r.choice(['#b08a5a', '#a88050', '#9a7448', '#b89462']), .8, .85, .9, .5, 'z'), iron()
    with aside(1) as r1:
        for a, b in fronts:
            f.hole(a, b, 126)
            shutter(g, a, b, dent if a < 1000 else None)
        f.picture(painted_record(), 1099.5, SY(.44 + 1.18), 2.36, 2.36, out=-.008, fade=.0, name='card')
        f.picture(brick_mark(), dent[0] - 1, dent[1] - 2.4, .58, .50, .1, out=.0, name='card noink')
        q = G('crumbs noink')
        for k in range(9):
            x, d, s = X(dent[0]) + r1.uniform(-.34, .30), -.10 - r1.uniform(0, .22), r1.uniform(.018, .042)
            q.box(x - s, x + s, d - s * .7, d + s * .7, 0, s * 1.3, flat(r1.choice(('#a85844', '#8c4838', '#b87058')), .9))
        q.build()
    f.door(1030, w=.96, h=2.42, style='roller', color='#8a8e94', transom=0, frame='#2f6a4c')
    g.box(X(1030) - .05, X(1030) + .05, .02, .06, .22, .32, brass())                # padlock
    g.ring(X(1030), 0, .32, .035, .05, .03, .05, steel(), 14, 0, math.pi)
    P = lambda n, u, y, h=.52, rot=0.: f.picture(art2d.poster(n), u, y, h * .714, h, rot, fade=.22, out=.0)
    P('gig', 924, 150, .62, .03)
    P('dance', 943, 147, .56, -.02)
    P('notice', 963, 158, .56, .02)
    P('radio', 985, 146, .5, -.05)
    P('gig', 1000, 152, .5, .04)
    P('missing', 1060, 142, .56, .02)
    P('fight', 1079, 146, .6, -.03)
    P('sale', 1098, 141, .5, .05)
    P('union', 1137, 142, .58, -.02)
    f.picture(art2d.graffiti('DOGS', 'throw', ('#e8584a', '#b02a30', '#1c1420'), 2), 1031, 186, 1.02, .52, .02, out=-.09, name='card')
    f.picture(art2d.graffiti('CHAIN DOGS', 'tag', ('#c83a34', '#000', '#000'), 4), 1108, 192, 2.2, .62, .03, out=.012, name='card')
    f.picture(art2d.graffiti('RIP DISCO', 'tag', ('#2a2430', '#000', '#000'), 5), 987, 197.5, 1.5, .5, -.03, out=.012, name='card')
    f.picture(art2d.label('CLOSED', '#d8d0c0', '#8a2a28'), 924, 178, .52, .22, .06, out=.012)
    g2 = G('shut foot')
    st.boxes(g2, 1140, 218.4, 2)
    st.bags(g2, 910, 218.6, 3)
    g2.build()
    st.weeds(K, 1050, 12, 14)
    st.weeds(K, 1012, 8, 6)


def shop_open(K, f, fronts, GR, raid):
    g, r = f.g, R()
    WD = wood('#a8703e', .6, .6, .3)
    rooms = []
    for i, (a, b) in enumerate(fronts):
        s = f.shop(a, b, 126, 203, mull=() if raid and i == 0 else ((a + b) / 2,), frame=GR, depth=2.4, wall='#c08a54', floor=wood('#6a4630'), base_mat=GR)
        rooms.append(s)
        for k in range(4):                                  # panels below the glass
            w = (s.x1 - s.x0 - .3) / 4
            g.box(s.x0 + .16 + k * w, s.x0 + .08 + (k + 1) * w, -.07, -.045, .08, .30, GR)
        g.box(s.x0, s.x1, .3, .95, .36, .42, WD)
        n = 0
        for row in range(3):                                # the wall of sleeves behind the glass
            z = s.z1 - .70 - row * .46
            g.box(s.x0 + .05, s.x1 - .05, 1.52, 1.72, z - .20, z - .17, WD)
            for k in range(int((s.x1 - s.x0 - .3) / .42)):
                if raid and r.random() < .45:
                    continue
                geo.card(art2d.sleeve((n * 5 + i * 11) % 24), s.x0 + .34 + k * .42, z, .36, .36, y=1.50, glow=.25, rot=r.uniform(-.03, .03) if not raid else r.uniform(-.5, .5), name='sleeve')
                n += 1
        for k in range(3):                                  # bins in the window
            x = s.x0 + .62 + k * (s.x1 - s.x0 - .9) / 2.35
            g.box(x - .4, x + .4, .42, .84, .42, .74, WD)
            for j in range(5):
                geo.card(art2d.sleeve((j * 3 + k + i * 7) % 24), x + r.uniform(-.03, .03), .82 + j * .012, .33, .33, y=.48 + j * .07, glow=.2, name='sleeve')
        if not raid or i == 1:
            geo.light('AREA', ((s.x0 + s.x1) / 2, 1.1, s.z1 - .05), 230, '#ffc070', 2.8, (0, 0, 0), .8)
            geo.light('AREA', ((s.x0 + s.x1) / 2, .36, s.z1 - .3), 60, '#ffd098', 2.6, (math.radians(20), 0, 0), .2)
        else:
            geo.light('AREA', ((s.x0 + s.x1) / 2, 1.1, s.z1 - .05), 60, '#ff9a60', 1.2, (0, 0, 0), .8)
        with aside(2):                                      # the shutter is up: its bar, its handle
            g.box(X(a) + .02, X(b) - .02, -.06, -.02, Z(129.2), Z(127.4), metal('#6f7a7c', .4, .4, .7))
            xm = (X(a) + X(b)) / 2
            g.tube([(xm - .16, -.06, Z(128.4)), (xm - .14, -.10, Z(128.4)), (xm + .14, -.10, Z(128.4)), (xm + .16, -.06, Z(128.4))], .012, steel(), 6)
    if not raid:
        x = X(986)                                          # two short lines beside the lamp post, so that nothing stands in front of them,
        q = G('neon board')                                 # on a dark board: before the bright sleeves nobody could read them
        q.rbox(x, .17, Z(157, .17), X(43), .03, Z(130.5, .17) - Z(157, .17), 0, flat('#17121f', .6))
        for u in (972, 1000):
            q.tube([(X(u), .17, Z(130.5, .17)), (X(u), .17, s.z1)], .008, iron(), 4)
        q.build()
        with grab() as o:
            text('RECORDS', x, Z(138.2, .12), .36, emit('#ff5fa0', 7, 2.4), font='BebasNeue-Regular.ttf', y=.13, ext=.006, bev=0, width=X(38), name='neon sharp')
            text('NEW & USED', x, Z(150.4, .12), .30, emit('#5fe4f6', 5, 2.0), font='BebasNeue-Regular.ttf', y=.13, ext=.006, bev=0, width=X(38), name='neon sharp')
            geo.light('AREA', (x, -.2, Z(143)), 18, '#ff5fa0', 1.5, (math.radians(-90), 0, 0), .4)
        K.flicker('records', (961, 1012, 126, 160), o, 'buzz', every=[8, 22])
        K.glow(986, 143, 34, '#ff5fa0', .22, link='records')
        geo.card(art2d.bill((('1620 AM', 'AlfaSlabOne-Regular.ttf', 56, 26, '#f4efe4'), ('MIDNIGHT - 3', 'BebasNeue-Regular.ttf', 44, 104, '#ff8ab8')), '#1e2a4a', 260, 170, '#f4efe4'), X(1100), Z(142), .86, .56, y=.12, glow=.5, name='card sharp')
        if not K.mood:                                      # she works here (on the last evening she is outside, with him)
            living('tess', 'tess', X(1078), 1.15, 0., flip=True, clip=(1034, 1158, 128, 202), wait=[3, 9], gate=dict(unless='tess_out'))
        g.lathe([(.05, 0), (.05, .02), (.02, .05), (.015, .5), (0, .5)], X(990), .7, .42, brass(), 12)            # gramophone in the window
        g.lathe([(.02, 0), (.05, .10), (.12, .2), (.24, .26), (.26, .27)], X(990) - .05, .68, .90, brass(), 18)
    else:
        m = flat('#bfe0e8', .05, .9)
        xa, xb = X(fronts[0][0]), X(fronts[0][1])
        for k in range(9):                                  # what is left of the glass
            q = xa + (xb - xa) * k / 8
            g.poly([(q, .035, Z(203)), (q + .42, .035, Z(203)), (q + r.uniform(.05, .3), .03, Z(203) + r.uniform(.15, .7))], m)
        for k in range(26):
            geo.floor_card(art2d.sleeve(k % 24), X(r.uniform(905, 1090)), r.uniform(-1.05, -.15), .34, .34, .006 + k * .0008, rot=r.uniform(0, 6.2), name='sleeve noink')
        for k in range(12):
            q = G('disc noink')
            q.lathe([(.15, .004), (.0, .006)], X(r.uniform(905, 1090)), r.uniform(-1.0, -.2), .01, flat('#18141c', .2), 20)
            q.build()
        st.shards(K, 950, 221, 60, 70)
        f.picture(art2d.graffiti('SOLD', 'roller', ('#e8e4d8', '#000', '#000'), 9), 1100, 160, 2.2, 1.1, .03, out=-.0, name='card')
    # the door: black, a pane, OPEN
    f.door(1030, w=.92, h=2.30, style='shop', color='#241f2a', frame='#2f6a4c', transom=.40, lit=True, glow='#ffc070', sign='OPEN' if not raid else 'CLOSED')
    f.picture(art2d.graffiti('TESS 1620', 'tag', ('#ffd23a', '#000', '#000'), 7), 1101, 206.5, .74, .22, -.02, out=.09, name='card')
    f.picture(art2d.label('41', '#1e4a8a', '#f4efe4', w=130), 1016, 150, .22, .18, out=.10)
    if K.state == 'line_plate':
        with aside(78):
            line_plate(f)
    f.picture(art2d.poster('radio'), 1155, 152, .30, .42, 0., out=.02)
    g2 = G('open foot')
    for u in (1010, 1050):
        g2.lathe([(.14, 0), (.19, .32), (.21, .32), (.21, .36), (0, .34)], X(u), -.32, 0, pot(), 16)
        g2.leaves(X(u), -.32, .34, .20, .42, leaf(), 60, .12)
    g2.build()
    if not raid:
        st.sandwich(K, 1132, 218.5, art2d.bill((('NEW!', 'AlfaSlabOne-Regular.ttf', 50, 14, '#ffd23a'), ('USED!', 'AlfaSlabOne-Regular.ttf', 44, 78, '#ff8ab8'), ('LPs $2', 'BebasNeue-Regular.ttf', 64, 140, '#f4efe4'), ('45s 50c', 'BebasNeue-Regular.ttf', 50, 208, '#8ae0e8')), '#241f2a', 200, 280, '#f4efe4'), .54, .84)


# ================================================================================================= pawn shop and the Kettle Arms, x 1160..1600
def pawn(K):
    f = Face(1160, 1318, 26, brick('#86503f', '#6c3c33', soot=.25), trim=stone('#b8a48c'), name='pawn')
    f.windows((1180, 1206), 82, 17, 29, lit=(0,), fill={0: 'tv', 1: 'blind'}, head='soldier')
    f.win(1298, 82, 17, 29, lit=True, fill='curtain', head='soldier', cloth_='#4a7a5a')
    # half gone: a baker's advert from before the war
    f.picture(art2d.mural("HARMON'S BREAD", 'FIVE CENTS THE LOAF', colors=('#f0dcb0', '#f0b070'), w=1100, h=330, wear=.30), 1246, 65.5, 4.3, 1.25, fade=.25, name='card noink')
    f.cornice(brackets=6, teeth=False)
    f.roof(1.8)
    f.band(119, .12, .07)
    f.sign(1172, 1306, 124, 137, 'PAWN  -  LOANS  -  WE BUY GOLD', font='BowlbyOne-Regular.ttf', bg='#e8c040', fg='#7a1c20', rim='#7a1c20', fit=.9, style='painted')
    s = f.shop(1172, 1268, 142, 200, mull=(1204, 1236), frame='#4a2a24', depth=1.6, wall='#8a7050', floor=wood('#5a4030'), base_mat=paint('#6a2a24', .5, .4, .7), headroom=.2)
    g, r = f.g, R()
    ZS = (.62, 1.28, 1.92)
    for z in ZS:                                            # everything somebody once needed the money for
        g.box(s.x0 + .05, s.x1 - .05, .5, .95, z - .04, z, wood('#8a6040'))
    for k, z in enumerate((ZS[0], ZS[1])):
        st.tvset(g, s.x0 + .55 + k * 1.9, .55, z, .52, dead=k == 0)
    st.boombox(g, s.x0 + 1.4, .6, ZS[0], '#5a3a3a')
    for x, c in ((s.x0 + 1.25, '#c8782a'), (s.x0 + 1.62, '#a83a2a')):       # guitars
        g.ball(x, .62, ZS[1] + .16, .13, wood(c), 14, rz=.16, ry=.04)
        g.ball(x, .62, ZS[1] + .34, .095, wood(c), 14, rz=.11, ry=.04)
        g.box(x - .02, x + .02, .60, .63, ZS[1] + .4, ZS[1] + .84, wood('#4a2a1a'))
        g.lathe([(.04, -.045), (0, -.046)], x, .62, ZS[1] + .24, flat('#1c1420'), 12, 'y')
    for k in range(5):                                      # clocks, a trumpet, gloves
        g.lathe([(.09, 0), (.09, -.05), (0, -.05)], s.x0 + .4 + k * .26, .7, ZS[2] + .11, flat('#f0ece0', .3), 16, 'y')
        g.ring(s.x0 + .4 + k * .26, 0, ZS[2] + .11, .085, .105, .63, .7, brass(), 18)
    x = s.x0 + 2.1
    g.tube([(x, .65, ZS[2] + .10), (x + .42, .65, ZS[2] + .10)], .016, brass(), 7)
    g.lathe([(.015, 0), (.03, .10), (.09, .18)], x + .42, .65, ZS[2] + .10, brass(), 14, 'x')
    for k in range(2):
        g.ball(s.x1 - .45 + k * .17, .65, ZS[0] + .12, .10, paint('#b3202a', .35), 10, rz=.12)
    s.goods(s.x0 + 2.4, s.x1 - .75, ZS[0], .7, ('#c8a050', '#8a8a94', '#6a4a3a'), 'box')
    geo.light('AREA', ((s.x0 + s.x1) / 2, .45, s.z1 - .05), 150, '#ffd8a0', 2.6, (0, 0, 0), .5)
    s.fill(70, '#ffdcae')
    for k in range(9):                                      # folding grille
        a, b = s.x0 + .12 + k * (s.x1 - s.x0 - .2) / 9, s.x0 + .12 + (k + 1) * (s.x1 - s.x0 - .2) / 9
        for q in range(4):
            za, zb = s.g and Z(198) + q * .52, Z(198) + (q + 1) * .52
            for m0, m1 in ((za, zb), (zb, za)):
                g.tube([(a, -.03, m0), (b, -.03, m1)], .007, steel(), 4)
    f.door(1290, w=1.0, h=2.05, style='shop', color='#6a2a24', frame='#4a2a24', lit=False, transom=.3, sign='CLOSED')
    f.lamp(1312, 128, 'cage', power=50)
    f.done()
    # three brass balls: the bracket is baked, the balls swing
    g = G('bracket')
    y = -.75
    g.tube([(X(1166), 0, Z(112)), (X(1166), y, Z(112, y))], .022, iron(), 6)
    g.tube([(X(1166), 0, Z(122)), (X(1166), y * .8, Z(112, y * .8))], .014, iron(), 5)
    g.build()
    zt = Z(112, y)
    with grab() as o:
        g = G('balls')
        g.tube([(X(1166), y, zt), (X(1166), y, zt - .16)], .012, iron(), 5)
        g.tube([(X(1166) - .17, y, zt - .16), (X(1166) + .17, y, zt - .16)], .016, brass(), 6)
        for dx_, dz in ((-.16, .28), (.16, .28), (0, .44)):
            g.tube([(X(1166) + dx_, y, zt - .16), (X(1166) + dx_, y, zt - dz)], .008, brass(), 4)
            g.ball(X(1166) + dx_, y, zt - dz - .09, .10, brass(), 14)
        g.build()
    K.sprite('balls', 'sway', 1166, SY(zt, y), o, amp=2.2, speed=1.1)
    w = Face(1160, 1318, 26, name='w')
    w.picture(art2d.graffiti('CD', 'tag', ('#5ac8e8', '#000', '#000'), 6), 1282, 205, .9, .4)
    if K.state != 'eli_gone_b' and not K.mood:
        w.picture(art2d.poster('missing'), 1310, 176, .40, .56, -.03, fade=.12)
    w.pipe(1318, 30)
    w.g.build()
    g = G('pawn roof')
    chimney(g, 1190, 26, 1.0, .8, .8, 3)
    aerial(g, 1300, 26, 1.0, 1.2)
    g.build()


def kettle_arms(K):
    """number 43: four rooms wide, six bells that work and two that never did"""
    BR = brick('#a85440', '#8a4034')
    f = Face(1318, 1600, 8, BR, trim=stone('#dccdb0'), name='arms', base=Z(121))
    us = (1340, 1372, 1404, 1436, 1468, 1500, 1582)
    f.windows(us, 22, 17, 31, lit=(1, 4, 5), fill={1: 'person', 4: 'lamp', 0: 'nets', 2: 'plant', 3: 'blind', 5: 'curtain', 6: 'curtain'}, head='stone')
    f.windows(us, 78, 17, 31, lit=(0, 3, 6), fill={0: 'cat', 3: 'tv', 1: 'curtain', 2: 'candles', 4: 'plant', 5: 'blind', 6: 'shelf'}, head='stone')
    for y in (22, 78):
        f.win(1542, y, 17, 31, lit=y == 22, head='stone', fill='curtain', cloth_='#5a7a5a')
    f.planter(1404, 111)
    f.planter(1340, 111)
    f.ac(1468, 110)
    f.ac(1436, 54)
    f.band(65, .10, .05)
    f.escape(1522, 1562, (57, 114), side=-1, clutter=.8)
    f.roof(1.6)
    f.done()
    # ---- ground floor: smooth stone blocks, a canopy, a lobby you can look into, windows behind bars
    b = Face(1318, 1600, 121, stone('#cdbb9c', blocks=(.9, .42)), d=-.05, thick=.35, trim=stone('#dccdb0'), name='arms ground')
    b.band(121, .20, .13)
    b.band(127.5, .05, .05)
    b.plinth(.36, .05)
    s = b.shop(1361, 1399, 134, 214, frame='#5a2428', depth=2.5, wall='#e0b880', floor=checker('#3a2a34', '#d8ccb8', .36, .25), headroom=.15)
    g, r = b.g, R()
    DR, BR_ = wood('#5a2a24', .5, .4, .4), brass()
    xm = (s.x0 + s.x1) / 2
    for sd in (-1, 1):                                      # double doors with tall panes
        a0, a1 = sorted((xm, xm + sd * .60))
        for p, q, c, d in ((a0, a0 + .09, 0, 2.25), (a1 - .09, a1, 0, 2.25), (a0, a1, 0, .42), (a0, a1, 2.12, 2.25), (a0, a1, 1.02, 1.10)):
            g.box(p, q, .06, .12, c, d, DR)
        g.tube([(xm + sd * .12, .02, .95), (xm + sd * .12, .02, 1.35)], .018, BR_, 7)
        g.box(a0 + .05, a1 - .05, .05, .06, .06, .30, BR_)
    g.box(X(1361), X(1399), .04, .13, 2.25, 2.33, DR)
    for u in (1358.5, 1401.5):                              # carved posts, two lanterns
        g.box(X(u) - .11, X(u) + .11, -.13, .02, 0, Z(129), stone('#dccdb0'))
        g.box(X(u) - .15, X(u) + .15, -.17, .02, 0, .34, stone('#c8b898'))
        g.box(X(u) - .15, X(u) + .15, -.17, .02, Z(129) - .16, Z(129), stone('#dccdb0'))
        b.lamp(u, 152, 'lantern', '#ffcf90', 45)
    text('43', xm, 2.62, .24, BR_, font='AlfaSlabOne-Regular.ttf', y=.06, ext=.015, name='t sharp')
    # inside: mail boxes, stairs up into the dark, a lamp, last week's papers
    WD = wood('#7a4a34')
    for k in range(6):
        g.box(s.x1 - .62, s.x1 - .02, 1.5 + k * .16, 1.66 + k * .16, 0, .17 * (k + 1), WD)
        g.tube([(s.x1 - .60, 1.55 + k * .16, .17 * (k + 1)), (s.x1 - .60, 1.55 + k * .16, .17 * (k + 1) + .8)], .012, iron(), 5)
    g.tube([(s.x1 - .60, 1.45, .95), (s.x1 - .60, 2.5, 1.98)], .028, WD, 7)
    g.box(s.x0 + .12, s.x0 + .86, s.y1 - .10, s.y1 - .01, 1.02, 1.62, BR_)
    for k in range(8):
        a, c = s.x0 + .15 + (k % 4) * .175, 1.05 + (k // 4) * .285
        g.box(a, a + .16, s.y1 - .12, s.y1 - .10, c, c + .26, metal('#c89a4a', .3, .2, .2))
        g.box(a + .03, a + .13, s.y1 - .125, s.y1 - .12, c + .18, c + .20, flat('#1c1420'))
    s.pendants((xm - .15,), 1.4, .28, 85, '#ffc680', '#3a6a5a')
    s.fill(60, '#ffd8a0')
    b.awning(1354, 1406, 126, 1.0, .42, c1='#7a2430', c2=None, val=.24, label='KETTLE ARMS')
    # bells and names
    g.box(X(1409) - .13, X(1409) + .13, -.075, -.05, 1.12, 1.66, BR_)
    for k in range(8):
        x, z = X(1409) + (-.06 if k % 2 else .06), 1.18 + (k // 2) * .12
        g.lathe([(.016, 0), (.016, -.012), (0, -.012)], x - .035, -.075, z, flat('#1c1420'), 8, 'y')
        g.box(x - .012, x + .045, -.079, -.075, z - .018, z + .018, flat('#f0ead8'))
    # barred windows: a kitchen, a man at the paper, a cat
    for i, (u, fl, lit) in enumerate(((1337, 'nets', True), (1431, 'shelf', True), (1467, 'blind', False), (1500, 'person', True), (1543, 'cat', True), (1582, 'curtain', False))):
        b.win(u, 141, 20, 36, lit=lit, fill=fl, head='stone', cloth_=('#8a7a4a', '#a8483c', '#4a6a8a')[i % 3], power=60)
        for k in range(6):
            a = X(u - 9 + k * 3.6)
            g.tube([(a, -.16, Z(180)), (a, -.16, Z(143))], .011, iron(), 5)
        for y in (146, 160, 177):
            g.box(X(u - 10), X(u + 10), -.175, -.145, Z(y) - .012, Z(y) + .012, iron())
        for sd in (-10, 10):
            for y in (146, 177):
                g.tube([(X(u + sd), -.16, Z(y)), (X(u + sd), .02, Z(y))], .011, iron(), 5)
    # the great flood, and what became of the caretaker's paint
    g.box(X(1418), X(1423.5), -.07, -.05, .90, 1.06, BR_)
    g.box(X(1407), X(1450), -.062, -.05, .885, .895, flat('#3a4a5a'))
    geo.card(art2d.label('HIGH WATER 1953', '#c89a4a', '#2a2030'), X(1420.8), .98, .185, .13, y=-.075, name='card sharp')
    b.done()
    w = Face(1318, 1600, 8, d=-.05, name='w')
    w.picture(art2d.label('NO LOITERING  NO BALL GAMES', '#e8e4d8', '#8a2a28', w=300), 1449, 150, .62, .20)
    w.picture(bleached('fair'), 1449, 168, .36, .50, .02, fade=.35)              # SUMMER '79: nine years of sun
    w.picture(art2d.poster('greyline'), 1518, 158, .40, .56, -.02, fade=.05)
    w.picture(art2d.graffiti('NOT FOR SALE', 'roller', ('#e8e0d0', '#000', '#000'), 8), 1562, 196, 1.5, .42, .02, fade=.05)
    w.picture(art2d.graffiti('CD', 'tag', ('#5ac8e8', '#000', '#000'), 9), 1482, 199, .8, .36, .04)
    w.g.build()
    g = G('arms foot')
    for k, u in enumerate((1566, 1583)):                     # caretaker's bins, painted with the number
        g.lathe([(.20, 0), (.235, .60), (.25, .60), (.25, .64), (.20, .64), (.19, .1), (0, .1)], X(u), -.30, 0, galv(), 18)
        if k:
            g.lathe([(.26, .64), (.25, .69), (.05, .76), (0, .76)], X(u), -.30, 0, galv(), 18)
            g.tube([(X(u) - .05, -.30, .76), (X(u), -.30, .81), (X(u) + .05, -.30, .76)], .012, iron(), 5)
        text('43', X(u), .36, .16, flat('#efe6d4'), font='StardosStencil-Bold.ttf', y=-.535, ext=.001, bev=0, name='t sharp')
    for k in range(4):                                       # milk bottles, a bundle of papers
        g.lathe([(.035, 0), (.037, .13), (.02, .18), (.022, .21), (0, .21)], X(1405.5 + k * 2.2), -.38, 0, flat('#f0efe8', .2), 9)
    g.box(X(1350) - .17, X(1350) + .17, -.42, -.18, 0, .20, flat('#c8c0b0', .9))
    pottery(g, X(1322), -.3, 0, .15, 'fern')
    st.chair(g, 1426, 218.2, '#8a5a3a', kind='kitchen')
    st.standpipe(g, 1530, 216.5)
    g.build()
    g = G('arms roof')
    for u in (1352, 1448, 1560):
        chimney(g, u, 8, .9, .8, .8, 3)
    aerial(g, 1400, 8, .9, 1.0)
    aerial(g, 1510, 8, .9, .9, bend=.5)
    g.build()
    K.glow(1380, 160, 60, '#ffc880', .16)


def ground(K):
    if west(K) == 'shut':
        st.pavement(K)
    else:                                                    # behind the wall line the ground ends at the top of the steps
        st.pavement(K, u1=94, back=.34)
        st.pavement(K, u0=94)
    st.dashes(K, 299.5, 960, None)
    st.dashes(K, 299.5, None, 832)
    st.zebra(K, 852, 6)
    st.words(K, 'BUS STOP', 170, 262, 66, 13)
    st.kerb_color(K, 700, 740)
    for u in (97, 397, 777, 1077, 1377):
        st.drain(K, u)
    st.manhole(K, 745, 300, steam=True)
    st.manhole(K, 1330, 318)
    st.puddle(K, 560, 322, 44, 10)
    st.puddle(K, 1180, 270, 34, 7)
    st.puddle(K, 210, 334, 30, 6)
    st.patch(K, 330, 282, 70, 16)
    st.patch(K, 1010, 322, 54, 14)
    st.patch(K, 1486, 276, 88, 18)
    st.tramrail(K, 1122, 1286, 318)
    st.splat(K, 420, 270, 26, 7, i=1)
    st.splat(K, 1420, 330, 34, 8, i=2)
    st.chalk(K, 'hopscotch', 1330, 231, 56, 18)
    st.chalk(K, 'sun', 236, 233, 18, 12, '#ffd27a')
    st.chalk(K, 'heart', 1068, 234, 14, 10, '#ff9ac0')
    st.litter(K, 0, 1600, 150, ('wall', 'gutter', 'gutter', 'low'))
    st.leaves_(K, 1330, 238, 20, 80)
    for u in (300, 618, 842, 1160, 1600):
        st.weeds(K, u, 9, 8)


def overhead(K):
    """cables from house to house, shoes on the wire, street trees"""
    g = G('cables')
    for a, b, sag in (((300, 44, -.1), (640, 58, -.12), .9), ((300, 50, -.15), (640, 62, -.12), .7), ((560, 98, -.2), (624, 62, -.1), .3), ((640, 58, -.15), (900, 54, -.15), .35), ((900, 54, -.15), (1166, 36, -.15), .5)):
        g.wire((X(a[0]), a[2], Z(a[1], a[2])), (X(b[0]), b[2], Z(b[1], b[2])), sag, .011)
    g.build()


def front(K):
    """out of focus in front of the fight"""
    from kit import props as kp
    with grab() as o:
        g = G('fg car')
        kp.car(g, X(390), D(372), '#a83a34', kind='sedan')
        g.build()
    K.front('car', [(390, 384)], o, parallax=1.25)
    with grab() as o:
        g = G('fg wagon')
        kp.car(g, X(1240), D(372), '#3a7a72', kind='wagon', flip=-1)
        g.build()
    K.front('wagon', [(1240, 384)], o, parallax=1.25)
    with grab() as o:
        g = G('fg meter')
        st.meter_post(g, 770, 384)
        g.build()
    K.front('meter', [(770, 384), (1530, 384)], o, parallax=1.3)
    st.fg_bunting(K, [(1080, 6)], 10., parallax=1.15)
    st.fg_plants(K, [(110, 392)], 2.4, parallax=1.3)
    sg.fence_return(K)


def build(K):
    ground(K)
    west_end(K)
    brownstones(K)
    diner(K)
    laundromat(K)
    alley(K)
    rosie(K)
    pawn(K)
    kettle_arms(K)
    overhead(K)
    front(K)
    K.add_life('birds', y=[10, 60], rate=.06)
    K.add_life('pigeons', x=1375, y=233, count=4)
    K.add_life('pigeons', x=376, y=228.8, count=4)
    K.add_ambient('paper', 900, 300, w=400)
    if K.state:                                             # what has a condition of its own is noted down once, with the empty picture: make.py would add it again for every state
        for q in (K.glows, K.ambient):
            q[:] = [e for e in q if 'requires' not in e and 'unless' not in e]
    if K.state in ('window_open', 'line_plate') and not K.mood:             # her neon and she herself are there already, with rosie_open
        for q in (K.flickers, K.anims, K.sprites):
            q[:] = [e for e in q if e['name'] not in ('records', 'tess')]
