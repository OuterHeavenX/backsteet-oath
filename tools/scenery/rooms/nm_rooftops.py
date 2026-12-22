"""Rooftops: above the noise.

The picture: a long dark deck, and behind a knee-high wall the whole glowing city. One hot thing stands on it, the DRINK FIZZ board on its scaffolding, whose orange
runs down over the wet tar; left of it a magenta skylight, right of it a gap with a street nine floors down. In the east, over Jett's couch, uptown: the
cold white crown of Greyline, taller than everything.
The light: violet night, warm lamps at the hut and the pigeons, magenta and orange from the signs, one cold star.

Small stories
* CITY WATER - NOT FOR DIVING. A towel and a pair of slippers hang on the ladder.
* GRANDMA'S BIRDS: eleven are home, Gloria is out, the lamp stays on. Her knitting and her stool wait beside the loft.
* The third letter of FIZZ is dark. The spare one has been leaning in the foreground since the fitters went to lunch.
* J. VANCE, OFFICE, PLEASE KNOCK: a door in its frame, and no wall anywhere. Best view in Bellwether.
* The back corner belongs to the Saints: KEEP OUT. YES, YOU. When Jett has changed his mind: THURSDAY CLUB, small helmets, and names with chalk marks how far they jump."""
import math
import random

from district import neon_mile as nm
from kit import art2d, neon as ne, skyport as sp, skyworks as sw, street as st
from kit.arch import *
from scn import geo
from scn.all import *

PREVIEW = ['nico', 'saints_flanker', 'jett', 'saints_thrower', 'saints_blocker']
STATES = dict(
    crown_dark=dict(region=(1166, 1318, -28, 138), requires='act4_done'),              # Greyline's crown goes out
    club=dict(region=(1366, 1500, 128, 236), requires='boss_rook'),                    # "Rooftop parkour club meets Thursdays"
)
LAYERS = nm.pick('sky', 'far', 'mid2')
LOOK = dict(nm.LOOK, haze=.42, haze_from=7., haze_to=34., haze_color='#4a2c78')
BEB, BUN, MARK = 'BebasNeue-Regular.ttf', 'Bungee-Regular.ttf', 'PermanentMarker-Regular.ttf'
TOWER = 1242
HUT = 172


# ================================================================================================= the distance that belongs to this roof
def uptown(K):
    """Greyline over everything, a few lower slabs around its feet"""
    dark, y = K.state == 'crown_dark', 24.
    for i, (u, w, t, kd) in enumerate(((1206, 34, 84, 'step'), (1282, 38, 74, 'slab'), (1176, 24, 108, 'slab'), (1312, 26, 104, 'glass'))):
        g = G('uptown')
        sw.night_tower(g, X(u), random.Random(40 + i), .5, y=y + 2 + i * .4, w=w, top=t, kind=kd, on=.24, glow=.6, cell=1.2, lamp=False, z=Z(204, y))
        g.build()
    g = G('greyline')
    sw.crown_tower(g, X(TOWER), random.Random(7), .5, y=y, w=30, top=2, lit=not dark, z=Z(204, y))
    g.build()
    if not dark:
        K.glow(TOWER, 24, 40, '#cfe0ff', .12, unless='act4_done')


def floodgate(K):
    """low in the east: the gate towers of the floodgate, sodium lamps, their light on the river"""
    y, g = 20., G('floodgate')
    m, z0 = flat('#2c2850', .7), Z(204, y)
    for u, t in ((1524, 150), (1552, 153)):
        x = X(u)
        g.box(x - .34, x + .34, y, y + .8, z0, Z(t, y), m)
        g.box(x - .50, x + .50, y - .1, y + .9, Z(t, y), Z(t, y) + .22, m)
        for k in (.25, .95):
            g.box(x - .10, x + .10, y - .02, y, Z(t, y) - k - .30, Z(t, y) - k, emit('#ffb050', 3, 1.8))
    g.box(X(1524), X(1552), y + .1, y + .5, Z(162, y), Z(159, y), m)
    for k in range(9):
        g.ball(X(1500 + k * 11), y - .1, Z(169 + (k % 2) * .8, y), .055, emit('#ffb050', 10, 3.), 6)
    g.quad(X(1490), X(1720), z0 - 1, Z(171, y), y + 1.2, flat('#1c2a5c', .35))                                      # the river in front of the town
    r = random.Random(3)
    for k in range(34):
        u, v = r.uniform(1500, 1604), r.uniform(173, 197)
        g.quad(X(u) - r.uniform(.10, .34), X(u) + .2, Z(v, y), Z(v, y) + .035, y + 1.1 - .001 * k, emit(('#ffb050', '#c878c8', '#7a8ae8')[0 if 1516 < u < 1562 else 1 + k % 2], 1, .9))
    g.build()
    sp.halo(X(1538), Z(164, y), 1.5, '#ff9a40', .22, y - .3, flat_=.5)


# ================================================================================================= the west end: ladder, chimney, hut, water
def west(K):
    ne.firehead(K, 18, label='ARCADE|ALLEY')
    ne.chimneyrow(K, 78, 116)
    ne.stairhut(K, HUT, d=.26, name='hut')                                             # stands behind the line of the parapet: nobody walks through it
    d, rr = 1.2, 1.24                                                                   # the words are the joke of the roof: bigger barrel, fresh paint
    ne.watertower(K, 249, r=rr, h=2.1, legs=1.75, d=d, label=None, name='tank')
    q = rr + .02
    ne._clothpic(ne._paintwords(('CITY WATER', 'NOT FOR DIVING'), '#fff2dc', 760, 330, 'StardosStencil-Bold.ttf', .02, drip=False),
                 lambda a, b: (X(249) + q * math.sin((a - .54) * 1.75), d - q * math.cos((a - .54) * 1.75), 1.75 + 2.1 * (.36 + .50 * b)), 18, 2, .42, 'cloth picture sharp')
    g = G('puddle duck')                                                                # what else the divers left
    g.ball(X(226), -.30, .075, .075, paint('#ffd040', .3, .1, .2), 10, rz=.055)
    g.ball(X(226) + .05, -.30, .155, .045, paint('#ffd040', .3, .1, .2), 8)
    g.box(X(226) + .085, X(226) + .125, -.32, -.28, .145, .16, flat('#ff7a2a'))
    g.build()
    ne.aerials(K, 322, 352, 3, home=False)


# ================================================================================================= the birds, the neighbours, the club below
def birds(K):
    ne.pigeonloft(K, 404, name='loft')
    g, x, d = G('stool'), X(462), -.26                                                  # her stool, her wool, her flask
    W = wood('#8a6446')
    g.lathe([(.20, .44), (.20, .48), (0, .48)], x, d, 0, W, 16)
    for a in range(4):
        g.tube([(x + .13 * math.cos(a * 1.57 + .8), d + .1 * math.sin(a * 1.57 + .8), .44), (x + .19 * math.cos(a * 1.57 + .8), d + .15 * math.sin(a * 1.57 + .8), 0)], .018, W, 6)
    g.ball(x - .06, d, .57, .09, cloth('#ff7aa8'), 12)
    for e in (-.5, .4):
        g.tube([(x - .06, d - .02, .57), (x - .06 + e * .32, d - .03, .80)], .007, steel(), 5)
    g.sheet(lambda p, q: (x + .10 + .05 * p, d - .19 - .01 * math.sin(p * 9), .50 - .44 * q), 4, 6, cloth('#ff7aa8', '#ffd0a0', .06))
    g.lathe([(.05, 0), (.05, .22), (.035, .24), (.035, .30), (0, .30)], x + .34, d, 0, paint('#3a8a7a', .3, .3, .3), 12)
    g.build()
    f = ne.nextroof(K, 474, 560, 146, who='townb', crown=('dish', 'tank', 'vent'))
    ne.washline(K, 474, 560, 176, 4, name='wash')
    ne.skylight(K, 616, name='skylight')
    ne.roofpipes(K, 664, 730)


# ================================================================================================= the board
def board(K):
    ne.fizzboard(K, 740, 960, 40, 102, name='fizz')
    ne._tag('POST 1|SAINTS ONLY', 786, 206, .92, .40, -.06, '#e8d8b8', '#28203a', MARK, -.04, .12)
    g = G('under the board')
    st.crates(g, 838, 217, 2, ('#c84a3a', '#3a6aa8'), fill='bottles')                     # empties of the sponsor
    st.crates(g, 856, 217, 1, ('#c84a3a',), fill='bottles')
    g.build()
    geo.light('AREA', (X(850), -1.6, 4.4), 190, '#ff7a3a', 6.5, (math.radians(14), 0, 0), 1.6)           # its orange on the wet tar
    K.glow(850, 196, 90, '#ff7a3a', .10)


# ================================================================================================= the gap
def gap(K):
    ne.roofgap(K, 972, 1076, name='traffic')
    ne.nextroof(K, 1072, 1160, 152, crown=('vent', 'aerial', 'pots'), lit=.5)
    g = G('plank')                                                                       # the way across, for beginners: tied up since somebody measured it
    x = X(1064)
    g.tube([(x - .1, -.16, 0), (x + .24, .0, 2.25)], .05, wood('#a8845a'), 7)
    g.box(x - .14, x + .2, -.2, -.10, .98, 1.02, cloth('#e8c040'))
    g.build()
    ne.aerials(K, 1128, 1160, 3)


# ================================================================================================= Jett's office
def office(K):
    ne.roofoffice(K, 1168, 1330, name='office')
    g = G('telescope')                                                                   # everybody may look, the first minute is free
    x, d, I = X(1346), -.22, steel()
    for a in (-.28, .28, 0):
        g.tube([(x, d, 1.12), (x + a, d + (.18 if a == 0 else -.06), 0)], .020, I, 6)
    g.tube([(x + .30, d - .06, 1.02), (x - .42, d + .10, 1.44)], [.045, .085], paint('#4a8ad0', .3, .2, .3), 12)
    g.lathe([(.07, 0), (.07, .05), (0, .05)], x, d, 1.10, brass(), 10)
    g.build()


# ================================================================================================= the back corner: Saints first, then the Thursday club
@art2d.cached
def jumps(w=420, h=330):
    """chalk board of the club: names, and how far they have come"""
    from PIL import Image, ImageDraw
    im = Image.new('RGBA', (w, h), '#1f2c3a')
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, h - 1), outline='#a8764a', width=14)
    d.text((w / 2, 48), 'THURSDAY CLUB', font=art2d.font(BEB, 62), fill='#ffd05a', anchor='mm')
    f = art2d.font(MARK, 38)
    for i, (n, k, c) in enumerate((('MIA', .82, '#ff9ac8'), ('BENNY', .55, '#8ae0f0'), ('OLU', .68, '#c8f090'), ('NICO', .16, '#f0e6d0'))):
        y = 108 + i * 52
        d.text((30, y), n, font=f, fill=c, anchor='lm')
        d.line((168, y + 4, 168 + 220 * k, y + 4), fill=c, width=8)
        d.line((168 + 220 * k - 12, y - 8, 168 + 220 * k, y + 4, 168 + 220 * k - 12, y + 16), fill=c, width=6)
    return im


def corner(K):
    f = Face(1376, 1498, 104, brick('#6a4458', '#523446', grime=1.), d=3.2, base=-2.6, trim=stone('#8a7a98'), frame='#a898b8', name='fire wall')      # a blind wall: calm behind the corner
    f.cornice()
    f.roof(2.4)
    f.win(1484, 122, 14, 24, 'sash', 'cat', True, '#ffb45c', power=0)
    f.pipe(1382, 110, foot=False)
    zt = Z(104, 3.2) - .35
    tank(f.g, 1404, SY(zt, 4.3), 4.3, .72, 1.3, .8)
    aerial(f.g, 1446, SY(zt, 4.6), 4.6, 1.9, .3)
    aerial(f.g, 1462, SY(zt, 4.2), 4.2, 1.3, -.2, style='v')
    roofvent(f.g, 1484, SY(zt, 4.3), 4.3, 'turbine')
    f.done()
    card(art2d.mural('BELLWETHER ICE', 'STILL MELTING, STILL HERE', ('Rye-Regular.ttf', BEB), ('#e8dcc0', '#7ad0e8'), '#2c4a78', 760, 330, None, .08), X(1427), Z(141, 3.2), 3.3, 1.44, y=3.17, glow=.34, name='card sharp')
    geo.light('POINT', (X(1428), 2.2, Z(116, 2.2)), 60, '#ffb890', .4)
    club = K.state == 'club'
    g, d = G('corner'), -.34
    for k in range(3 if club else 2):                                                     # gym mats, one more every month
        x = X(1398) + .04 * k
        g.box(x - .75, x + .75, d, d + .30, .02 + .17 * k, .17 + .17 * k, cloth(('#4a7ab8', '#c8505a', '#4a9a7a')[k]))
        g.box(x - .70, x - .40, d - .006, d, .07 + .17 * k, .12 + .17 * k, flat('#e8dcc8'))
    if club:
        z = .53
        for i, c in enumerate(('#ffd040', '#ff5fa0', '#3ad8c0', '#ff8a3a')):              # helmets, small sizes
            x = X(1398) - .52 + i * .35
            g.lathe([(.135, 0), (.14, .05), (.11, .13), (.05, .17), (0, .175)], x, d + .15, z, paint(c, .25, .2, .2), 16)
            for s in (-.05, .0, .05):
                g.box(x + s - .010, x + s + .010, d + .02, d + .10, z + .09, z + .12, flat('#1c1826'))
        for i, c in enumerate(('#d84a5a', '#3a8ad8', '#f0c040')):                           # shoes in a row
            for s in (0, .10):
                g.box(X(1436) + i * .30 + s, X(1436) + i * .30 + s + .075, d - .02, d + .18 - i * .02, 0, .08, flat(c, .6))
    else:
        for i in range(4):                                                                 # cans, a bat rack without bats
            g.lathe([(.035, 0), (.035, .12), (0, .12)], X(1424) + i * .13, d + .05 * (i % 2), 0, flat(('#c84a3a', '#4a9a8a')[i % 2], .3), 9)
        st.chair(g, 1444, 217, '#6a4a8a', kind='folding')
    for q in (-.62, .62):
        g.tube([(X(1468) + q, -.10, 0), (X(1468) + q, -.10, 1.75)], .028, wood('#7a5a44'), 6)
    g.build()
    if club:
        card(jumps(), X(1468), 1.32, 1.42, 1.10, y=-.14, glow=.30, name='card sharp')
    else:
        card(ne._placard(('KEEP OUT', 'YES, YOU'), '#8a3048', '#f0e0c8', 420, 300, MARK, False), X(1468), 1.34, 1.36, .94, y=-.14, glow=.14, rot=-.04, name='card sharp')
    with grab() as o:
        geo.light('POINT', (X(1440), -.9, 2.3), 34 if club else 12, '#ffc880' if club else '#8ab8ff', .3)
    if club:                                                                               # somebody brought a lantern
        q = G('lantern')
        q.lathe([(.07, 0), (.08, .16), (.05, .20), (0, .20)], X(1424), d + .1, 0, emit('#ffc060', 8, 2.6), 12)
        q.lathe([(.09, .20), (.03, .27), (0, .27)], X(1424), d + .1, 0, iron(), 12)
        q.build()


def east(K):
    g, d = G('roofers'), -.30                                                                # the roofers will be back on Monday, they said
    st.bags(g, 1520, 218, 1)
    for i, (x, z, c) in enumerate(((1508, 0, '#c8b89a'), (1521, 0, '#b8a88a'), (1515, .24, '#d0c0a0'))):
        g.ball(X(x), d, z + .14, .30, cloth(c), 12, rz=.15, ry=.2)
    g.lathe([(.18, 0), (.20, .36), (.21, .37), (.18, .36), (0, .30)], X(1538), d, 0, flat('#1c1a24', .3), 16)
    g.tube([(X(1538) + .05, d, .2), (X(1538) + .24, .0, 1.5)], .022, wood('#a8845a'), 6)
    g.build()
    ne._tag('WET TAR|SINCE MAY', 1520, 184, .80, .42, -.09, '#f0c040', '#28203a', BEB, .05, .16)
    ne.firehead(K, 1580, label='KESSLER ST.|STATION', side=-1, c='#ffc070')


# ================================================================================================= the deck
def ground(K):
    pud = [(66, 262, 48, 8), (258, 258, 40, 6), (430, 254, 44, 6), (640, 262, 50, 6), (548, 306, 50, 8), (842, 252, 92, 10), (930, 300, 56, 8), (1062, 262, 40, 6), (1120, 296, 44, 7),
           (1290, 272, 46, 6), (1420, 316, 50, 7), (1540, 254, 40, 6)]
    ne.rooftop(K, cuts=((8, 28), (HUT - 40, HUT + 40), (1570, 1590)), puddles=pud, patches=8, pools=.32)
    for u, y, k, w, h in ((128, 300, 'arrow', 60, 12), (360, 292, 'cross', 42, 12), (508, 262, 'arrow', 56, 11), (724, 300, 'cross', 42, 12), (986, 250, 'JUMP!', 62, 13), (1170, 312, 'cross', 40, 12), (1396, 268, 'steps', 52, 13)):
        ne.takeoff(K, u, y, k, w, h, '#9a90b4')
    st.chalk(K, 'hopscotch', 1226, 290, 60, 15, '#b8a8d0')
    for u in (330, 690, 1190, 1500):
        st.weeds(K, u, 6, 6)


def grow(g, u, y, k):
    """foreground things are nearer than the fighters: k times their size, about the point where they stand"""
    cx, cy = X(u), D(y)
    g.v[:] = [(cx + (a - cx) * k, cy + (b - cy) * k, c * k) for a, b, c in g.v]


def front(K):
    def turbine(name, u, y, c):
        with grab() as o:
            g, x, d = G('fg vent'), X(u), D(y)
            g.lathe([(.34, -.6), (.34, .50), (.30, .52), (.30, .60)], x, d, 0, galv(), 20)
            for k in range(16):
                a = k * math.pi / 8
                g.tube([(x + .30 * math.cos(a), d + .30 * math.sin(a), .58), (x + .47 * math.cos(a + .35), d + .47 * math.sin(a + .35), .84), (x + .16 * math.cos(a + .7), d + .16 * math.sin(a + .7), 1.12)], .030, paint(c, .4, .4, .4), 5)
            g.lathe([(.20, 1.09), (.10, 1.17), (0, 1.18)], x, d, 0, galv(), 16)
            grow(g, u, y, 1.5)
            g.build()
        K.front(name, [(u, y)], o, parallax=1.24)
    turbine('vent_w', 226, 392, '#7a88a8')
    turbine('vent_e', 1322, 394, '#a87a8a')
    with grab() as o:                                                                         # pigeon boxes on the way to Grandma
        g, x, d = G('fg boxes'), X(548), D(388)
        for k, (e, z, c) in enumerate(((-.5, 0, '#a8764a'), (.42, 0, '#8a6a5a'), (-.1, .52, '#b8865a'))):
            g.box(x + e - .44, x + e + .44, d, d + .5, z - (.4 if z == 0 else 0), z + .50, wood(c))
            for q in range(5):
                g.box(x + e - .34 + q * .15, x + e - .27 + q * .15, d - .01, d + .01, z + .14, z + .38, flat('#1c1426'))
        st.pigeon(g, 556, d + .2, 1.02, True)
        grow(g, 548, 388, 1.5)
        g.build()
    K.front('boxes', [(548, 390)], o, parallax=1.22)
    with grab() as o:                                                                          # the spare Z
        g, x, d = G('fg letter'), X(902), D(390)
        P = [(-.62, .02), (.66, .02), (.66, .30), (-.10, .30), (.64, 1.10), (.64, 1.36), (-.62, 1.36), (-.62, 1.08), (.12, 1.08), (-.62, .28)]
        g.slab([(x + p * .98 + q * .16, q - .25) for p, q in P], d, d + .24, paint('#ff7a4a', .4, .4, .4))
        g.tube([(x + p * .80 + q * .16 + .02, d - .03, q * .90 - .19) for p, q in ((-.6, .16), (.56, .16)) ], .03, flat('#e8dcd0', .3), 7)
        g.tube([(x + p * .80 + q * .16 + .02, d - .03, q * .90 - .19) for p, q in ((-.6, 1.24), (.56, 1.24), (-.56, .16)) ], .03, flat('#e8dcd0', .3), 7)
        g.tube([(x + 1.0, d + .1, -.4), (x + .72, d + .1, 1.0)], .04, wood('#8a6a4a'), 6)
        grow(g, 902, 390, 1.55)
        g.build()
        card(ne._placard(('SPARE',), '#e8d8b8', '#28203a', 200, 90, MARK, False), x + .14, .62, .86, .39, y=d - .09, name='card sharp')
    K.front('spare_z', [(902, 390)], o, parallax=1.2)
    with grab() as o:                                                                           # rolls of felt, a gas bottle
        g, x, d = G('fg felt'), X(1490), D(390)
        for e, z in ((-.40, .0), (.02, .0), (-.19, .36)):
            g.lathe([(.21, 0), (.21, .9), (.08, .9), (.08, .88), (0, .88)], x + e, d + .45, z + .02, flat('#3a3648', .8), 18, 'y')
            g.lathe([(.21, 0), (.17, -.004), (.08, -.004), (0, .1)], x + e, d - .0, z + .02, flat('#5a5470', .8), 18, 'y')
        g.lathe([(.20, -.3), (.20, .52), (.12, .64), (.05, .68), (.05, .76), (0, .76)], x + .62, d, 0, paint('#3a7ab8', .35, .4, .4), 18)
        grow(g, 1490, 390, 1.6)
        g.build()
    K.front('felt', [(1490, 390)], o, parallax=1.24)


def build(K):
    ground(K)
    uptown(K)
    floodgate(K)
    west(K)
    birds(K)
    board(K)
    gap(K)
    office(K)
    corner(K)
    east(K)
    front(K)
    K.add_life('train', y=131, file='../_life/train2_el.webp', density=3, interval=[20, 36], parallax=.4, scale=.25)       # on the viaduct of the layer mid2
    K.add_life('birds', y=[14, 70], rate=.03, tint='#6a5a90')
    K.add_ambient('paper', 900, 300, w=300)
