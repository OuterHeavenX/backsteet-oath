"""Arcade Alley: a street that wants your coins.

The picture: one enormous light box (STARLIGHT ARCADE, glass-block piers, a lit fascia, a sunburst with a star on its tip) between dark plum houses, and next to
it the opposite of it: a black gap whose only light comes through an open door in a tin fence, from headlights and a crowd one cannot quite see.
The light: wet night, the signs are the lamps. Pink, cyan and yellow in the west, warm white out of the alley door, one long calm wall with a tag, red and violet
at the hotel, and a cold lamp over the ladder at the east end, so that the way up is found.

Small stories
* SECOND CHANCE, the pawnbroker, has a window full of televisions. Every one of them still wears its SPARKY'S sticker. LEGALLY FOUND, says the card.
  A saxophone has been on hold for Lou for three years.
* KWIK CHANGE lives from people who cannot wait: four quarters for 1.00, five for 1.25. The arcade next door changes for nothing and says so.
  In front of it a mechanical snail: 25 cents, goes nowhere.
* In the arcade number 3 is sick (sorry. M.), and somebody of the Saints has corrected the sign that forbids their colours.
* Big Mo's fence says NO PEEKING; beside the words are the two best worn peepholes in town, with a crate to stand on. USED PARTS, JUST LIKE YOURS next door.
* The tenants of the high house live on their fire escapes. Below them the wall with six letters on it that is waiting for Kiki.
* HOTEL ARDENT has lost its T. Two gray coats hang in the lobby. On the last ladder a cyan scarf: the way to the roofs."""
import math
import random

from kit import art2d, murals as mu, neon as ne, props as kp, street as st, vehicles as ve
from kit.arch import *
from scn import geo
from scn.all import *
from scn.shade import Sh

PREVIEW = ['nico', 'saints_flanker', 'townb', 'saints_blocker', 'tess', 'saints_weapon']
STATES = dict(
    eli_gone_a=dict(region=(906, 938, 164, 204), requires='boss_rook'),           # Eli is home: nobody needs the posters any more
    eli_gone_b=dict(region=(194, 216, 158, 196), requires='boss_rook'),
    mural_paint2=dict(region=(938, 1263, 122, 300), requires='quest:paint2=done'),   # STARLIGHT NEVER SLEEPS
)
BEB, BUN, RIG, ALF, MARK = 'BebasNeue-Regular.ttf', 'Bungee-Regular.ttf', 'Righteous-Regular.ttf', 'AlfaSlabOne-Regular.ttf', 'PermanentMarker-Regular.ttf'
PINK, CYAN, YEL, VIO = ne.MAGENTA, ne.CYAN, ne.YELLOW, ne.VIOLET
INK, CREAM = '#28203a', '#f0e6d0'


def missing(K, state, u, y, rot, d=-.030):
    if K.state != state:
        card(art2d.poster('missing'), X(u), Z(y, d), .42, .58, y=d, rot=rot, fade=.06, glow=.10, name='card sharp')


# ================================================================================================= the pawnbroker, x 0..200
def pawn(K):
    f = ne._front(0, 200, 44, brick('#7a4258', '#5e3048', grime=.9), brackets=5)
    g, r = f.g, random.Random(3)
    ne._upper(f, 100, (0, 2), 4, fill={0: 'curtain', 1: 'nets', 2: 'person', 3: 'blind'}, head='stone')
    OX = paint('#5a2a2a', .4, .5, .5)
    s = ne._room(f, 40, 190, 150, 207, 2.0, '#b8845a', '#ffb868', .95, wood('#6a4a34'), 80, '#ffd8a0', base_mat=OX, frame='#6a5a50', fill=70)
    f.door(19, 1.05, 2.12, 'shop', '#5a2a2a', lit=True, glow='#ffc070')
    ne._behind(f, 19, seed=1)
    f.band(145, .12, .08, OX)
    # the televisions, stacked like a wall: whoever took them did not even peel the stickers off
    sets, live, y = [], [], s.y0 + .30
    rows = ((.12, 0., 4, .86), (.80, .40, 3, .86), (1.48, .92, 2, .80))
    g.box(X(43), X(43) + 3.55, y - .06, y + .7, 0, .12, OX)
    k = 0
    for z, dx, n, w in rows:
        for i in range(n):
            x = X(45) + .42 + dx + i * .885
            b, d = ne._tv(g, x, y + .03 * ((i * 7 + k) % 3), z, w * (.97 if k % 3 else .92), (k * 2 + 1) % 5, ears=k in (7, 8))
            cx, cz, bw, bh = (b[0] + b[1]) / 2, (b[2] + b[3]) / 2, b[1] - b[0], b[3] - b[2]
            if k in (1, 6):
                live.append((b, d - .004))
                ne._tag("SPARKY'S", U(cx) + 5, SY(z + .06, d - .012), .46, .15, d - .012, '#c8202e', '#ffffff', glow=.45, rot=.05)
            else:
                g.box(b[0], b[1], d - .006, d - .002, b[2], b[3], flat('#26304a', .12))
                ne._tag("SPARKY'S", U(cx), SY(cz, d - .014), bw * .98, .22, d - .014, ('#c8202e', '#f0e6d0')[k % 2], ('#ffffff', '#c8202e')[k % 2], glow=.42, rot=(-.10, .06, .14, -.05)[k % 4])
            k += 1
    ne.tvwall(K, live, ('cat', 'snow'), 5, 'pawn_tv', 1.25)
    # right third: guitars, a saxophone somebody still pays for, clocks that disagree
    yb = s.y1
    for i, (u, z, q, h, c) in enumerate(((152, 1.52, .15, 1.2, '#c8a050'), (166, 1.62, .12, 7.4, '#8a3a2a'), (178, 1.70, .12, 4.75, '#3a6a5a'))):
        ne._wallclock(g, X(u), yb - .02, z, q, h, c)
    ne._guitar(g, X(148), yb - .30, .92, 1.05, '#d8402a', .10)
    ne._guitar(g, X(157), yb - .30, .90, 1.05, '#2a8ac0', -.08)
    ne._saxophone(g, X(169), s.y0 + .50, .92, 1.4)
    light('POINT', (X(166), s.y0 + .12, 1.5), 9, '#ffe0a0', .15)
    ne._tag('HOLD FOR LOU|YEAR 3', 164, 199, .86, .34, s.y0 + .24, '#f0e6d0', '#a81e2a', glow=.35, rot=-.04)
    living('broker', 'townb', X(183), yb - .75, 0., 'idle', 4, 3, clip=(142, 188, 152, 206), dress=4, glow=.45, wait=[2, 6])
    f.done()
    ne._tag('LEGALLY|FOUND', 58, 160, .80, .44, .02, '#ffe04a', INK, glow=.40, rot=.05)
    ne._tag('WE BUY|ANYTHING|(ASK SPARKY)', 19, 178, .74, .50, -.0, '#ffe04a', INK, glow=.32)
    ne.glare(K, 44, 186, 152, 205, '#ffb868', 1.6)
    ne.word(K, 'PAWN', 118, 124, .68, YEL, ALF, face='#5a2a10', width=3.7, power=70, name='pawn_word')
    ne.shape(K, 'balls', 40, 120, 1.25, out=.30, power=0, name='pawn_balls', period=3.2)
    ne.script(K, 'Second Chance', 122, 103, .27, PINK, ne._YEL, power=0, buzz=None, glow=0.)
    q = G('roofs')
    aerial(q, 30, 44, 1.2, 1.5)
    chimney(q, 78, 44, 1.2, .8, 1.0, 3)
    roofvent(q, 150, 44, 1.2, 'turbine')
    q.build()
    from kit import life
    life.flock(K, 'pigeon', 92, 132, 40, n=3, d=-.2)


# ================================================================================================= kwik change, x 200..300
def snail(K):
    """25 cents, three minutes, goes nowhere"""
    x, d = X(281), -.34
    g = G('snail base')
    g.box(x - .42, x + .42, d - .16, d + .20, 0, .20, paint('#6a2a5a', .4, .4, .5))
    g.box(x - .44, x + .44, d - .18, d + .22, .20, .24, steel())
    g.lathe([(.05, .24), (.05, .40), (0, .40)], x, d, 0, rubber(), 10)
    g.box(x + .36, x + .50, d + .02, d + .18, 0, .72, paint('#c89a30', .35, .3, .4))
    g.box(x + .40, x + .46, d + .008, d + .02, .54, .60, emit('#ff5a2a', 4, 1.8))
    g.build()
    with grab() as o:
        g = G('snail')
        B, S1, S2 = paint('#4aa890', .3, .3, .3), paint('#b8487a', .3, .3, .3), paint('#e0a860', .3, .3, .3)
        g.tube([(x - .46, d, .42), (x - .30, d, .46), (x + .10, d, .46), (x + .26, d, .56), (x + .32, d, .78), (x + .40, d, .90)], [.03, .08, .12, .12, .09, .09], B, 12)
        for q, w, m in ((.29, .13, S1), (.215, .16, S2), (.145, .19, S1), (.075, .21, S2)):
            g.lathe([(q, w - .02), (q, -w), (q - .02, -w - .02), (0, -w - .02)], x - .08, d, .74, m, 24, 'y')
        for e in (-.05, .06):
            g.tube([(x + .40 + e, d - .02, .92), (x + .42 + e * 1.8, d - .02, 1.10)], .013, B, 6)
            g.ball(x + .42 + e * 1.8, d - .02, 1.12, .035, flat('#f4f0e0', .3), 9)
            g.ball(x + .43 + e * 1.8, d - .05, 1.12, .016, flat('#181020', .3), 7)
        g.tube([(x + .20, d - .13, .74), (x + .30, d - .13, .76)], .018, chrome(), 6)
        g.build()
    K.sprite('snail', 'sway', 281, SY(.24, d), o, amp=3.2, speed=2.1)


def change(K):
    f = Face(200, 300, 62, brick('#4a5a7e', '#3a4666', grime=.8), trim=stone('#8a90b0'), frame='#c8b8c4', name='front')
    g, r = f.g, random.Random(5)
    f.cornice(h=.36)
    f.roof(1.7)
    f.win(224, 74, 17, 24, lit=True, color='#ffc880', fill='lamp', head='stone', power=0)
    f.win(272, 74, 17, 24, lit=False, fill='blind', head='stone', power=0)
    f.g.holes(X(200) + .02, X(300) - .02, 0, f.z(146), [(X(216), X(252), f.z(186), f.z(152))], -.06, .01, tiles('#3a8a90', .15, .15, grime=.7, offset=0))
    s = ne._room(f, 216, 252, 152, 186, 1.5, '#c8a84a', '#ffd870', 1.0, None, 40, '#ffe0a0', frame='brass', fill=40)
    for k in range(9):                                          # brass bars
        g.tube([(X(218 + k * 4), .06, f.z(186)), (X(218 + k * 4), .06, f.z(152))], .008, brass(), 5)
    g.box(X(213), X(255), -.24, .1, f.z(188), f.z(186), stone('#4a4460', rough=.2))
    for k, n in enumerate((9, 14, 6, 11, 16)):                      # towers of quarters, one is about to fall
        for j in range(n):
            g.lathe([(.034, 0), (.034, .014), (0, .014)], X(219 + k * 3.6) + (.004 * j if k == 4 else 0), .36, f.z(186) + .05 + j * .016, flat(('#d8d8e0', '#b8b8c8')[j % 2], .25, .6, .7), 10)
    living('changer', 'towna', X(240), s.y0 + .85, 0., 'talk', 4, 3, clip=(217, 251, 153, 185), dress=5, glow=.6, wait=[3, 8])
    f.done()
    ne._tag('OPEN|ALWAYS', 206.5, 150, .40, .30, -.075, '#ffe04a', INK, glow=.3)
    ne._card(ne._placard(('4 QUARTERS - 1.00', '5 QUARTERS - 1.25', 'FRIENDLIER THAN NEXT DOOR'), '#fff0c0', '#7a1c4a', 620, 140, BEB, True, '#7a1c4a'), 250, 130, 3.3, .74, -.10, .55)
    f2 = G('board')
    f2.box(X(250) - 1.70, X(250) + 1.70, -.095, -.0, Z(130, -.1) - .41, Z(130, -.1) + .41, chrome())
    f2.build()
    ne.word(K, 'KWIK CHANGE', 250, 108.5, .42, CYAN, RIG, width=3.2, power=50, name='kwik')
    ne._tag('25c|GOES NOWHERE', 281, 165, 1.02, .46, -.075, '#b8487a', '#fff0d0', glow=.35, rot=.03)
    snail(K)
    missing(K, 'eli_gone_b', 206.5, 178, -.04, -.080)        # in front of the tiles
    q = G('roofs')
    dish(q, 222, 62, 1.0)
    q.build()


# ================================================================================================= the Starlight Arcade, x 300..700
FASCIA = (('GAMES', '#ffd95a', '#a01860'), ('25c', '#ff62b8', '#2a0c44'), ('PRIZES', '#54d8ff', '#1c1a5a'), ('GLOW GOLF', '#c08aff', '#28104a'), ('OPEN LATE', '#ffd95a', '#a01860'), ('25c', '#54d8ff', '#1c1a5a'),
          ('AIR HOCKEY', '#ff62b8', '#2a0c44'), ('GAMES', '#c08aff', '#28104a'))


def blocks(K, u0, u1):
    """pier of glass blocks, lit from inside: cyan at its head, pink at its foot, dim where people stand in front of it"""
    g, n, z1 = G('blocks'), 3, Z(24)
    w, h, m = (X(u1) - X(u0)) / n, .235, int(z1 / .235)
    for j in range(m):
        t = j / (m - 1)
        low = min(1., max(.30, (t - .06) / .34))
        for i in range(n):
            q = ((i * 5 + j * 3) % 4) / 14
            c = hexmix(PINK, VIO, t * 2) if t < .5 else hexmix(VIO, CYAN, t * 2 - 1)
            g.box(X(u0) + i * w + .018, X(u0) + (i + 1) * w - .018, -.17, -.12, j * h + .018, (j + 1) * h - .018, emit(hexmix(c, '#ffffff', round(q, 2)), 1.4 * low, round((1.15 + q) * low, 2)))
    g.box(X(u0) - .03, X(u1) + .03, -.125, .3, 0, m * h + .03, paint('#1e1436', .3, .2, .3))
    g.box(X(u0) - .06, X(u1) + .06, -.22, .3, m * h + .03, m * h + .13, chrome())
    g.box(X(u0) - .06, X(u1) + .06, -.22, .0, 0, .16, paint('#1e1436', .4, .4, .5))
    g.build()
    light('AREA', ((X(u0) + X(u1)) / 2, -.5, 3.6), 34, '#d880ff', 1.2, (math.radians(-90), 0, 0), 4.)


def starlight(K):
    f = Face(300, 700, 40, stucco('#4a3570', .75, .5, '#7a4a62', .35), trim=stone('#8878b0'), frame='#b8a8c4', name='front')
    g, r = f.g, random.Random(8)
    f.coping(h=.18)
    f.roof(1.9)
    E, T = paint('#28184a', .3, .25, .25), chrome()
    f.win(618, 62, 18, 28, lit=True, color='#a8e88a', fill='blind', head='stone', power=0)          # the room upstairs where they count
    f.win(652, 62, 18, 28, lit=False, fill='blind', head='stone', power=0)
    for u in (618, 652):
        for k in range(6):
            g.tube([(X(u) - .30 + k * .12, -.06, f.z(91)), (X(u) - .30 + k * .12, -.06, f.z(61))], .011, iron(), 5)
    f.ac(652, 98)
    s = ne._open(f, 324, 676, 136, 2.5, '#36246e', '#8a5aff', .85, 3.2, carpet('#241250', '#ff4ab0', .42))
    s.lamps(56, '#b08aff', 5)
    s.fill(56, '#ffb0e0')
    x0, x1, dx, zt = X(324), X(676), X(500), f.z(136)
    for p, q in ((x0, dx - 1.0), (dx + 1.0, x1)):
        g.box(p, q, -.05, .12, 0, .46, E)
        g.box(p, q, -.07, .14, .46, .50, T)
        n = 2
        for i in range(n + 1):
            e = p + (q - p) * i / n
            g.box(e - .035, e + .035, -.02, .06, .5, zt, T)
        g.quad(p, q, .5, zt, .03, glass(refl=.05, dirt=.02))
    t = G('neon low')
    for e in (dx - 1.0, dx + 1.0):
        g.box(e - .10, e + .10, -.12, .2, 0, zt, E)
        t.tube([(e, -.14, .1), (e, -.14, zt - .1)], .016, ne.tube(PINK), 6)
    for p, q in ((x0 + .06, dx - 1.14), (dx + 1.14, x1 - .06)):
        for i, cc in enumerate((CYAN, VIO)):
            t.tube([(p, -.075, .32 - i * .10), (q, -.075, .32 - i * .10)], .012, ne.tube(cc, .8), 6)
    t.build()
    for i in range(70):                                          # stars on the back wall
        x, z = r.uniform(s.x0, s.x1), r.uniform(1.7, 2.7)
        g.box(x - .012, x + .012, s.y1 - .012, s.y1 - .006, z - .012, z + .012, emit(r.choice(('#ffffff', '#8ad8ff', '#ffb0e0', '#ffe890')), 2, 1.5))
    # the machines. The first one from the left is a crane, number 3 is sick
    ne.claw(K, g, X(345), s.y1 - .95, 'claw')
    sets, front = [], s.y1 - .72
    for k in range(5):
        x = X(376 + 23 * k)
        b, y = ne._cab(g, x, front - .10 * (k % 2), (k * 5 + 1) % 6)
        if k == 2:
            card(art2d.label('', '#0c0a14', '#0c0a14', BEB, 60, 44, False), x, (b[2] + b[3]) / 2, b[1] - b[0], b[3] - b[2], y=y, name='card sharp')
        else:
            sets.append((b, y, (k * 5 + 1) % 6))
    for k in range(5):
        c = (k * 5 + 4) % 6
        sets.append((*ne._cab(g, X(538 + 23 * k), front - .10 * ((k + 1) % 2), c), c))
    ne._screens(K, sets, 'games', 5, 1.8)
    # change booth in the middle, far back, so that the door is a door
    yy = s.y1 - .80
    OR = paint('#d8901c', .35, .2, .3)
    g.box(dx - .62, dx + .62, yy, yy + .8, 0, .95, OR)
    g.box(dx - .66, dx + .66, yy - .05, yy + .8, .95, 1.0, T)
    g.box(dx - .62, dx + .62, yy, yy + .8, 1.95, 2.30, OR)
    for e in (-.60, .60):
        g.tube([(dx + e, yy, 1.0), (dx + e, yy, 1.95)], .02, T, 6)
    for e in range(9):
        g.tube([(dx - .48 + e * .12, yy, 1.0), (dx - .48 + e * .12, yy, 1.95)], .006, brass(), 4)
    ne._card(art2d.label('CHANGE IS FREE', '#28104a', '#ffe04a', BEB, 420, 100, False), 500, SY(2.12, yy - .012), 1.18, .28, yy - .012, 1.)
    person('townb', dx, yy + .35, -.12, 'idle', 2, glow=.8, dress=2)
    light('POINT', (dx, yy + .1, 1.85), 22, '#ffd890', .1)
    m = art2d.board(('HIGH SCORES', 'MOM 99990', 'ZED 64200', 'LIL 51750', 'ZED 51749', 'DAD 120'), '#140c2a', '#ff5ac0', '#7affd0', 260, 230)
    card(m, X(656), 1.62, .92, .84, y=s.y1 - .02, glow=1., name='card sharp')
    g.box(X(646), X(668), s.y1 - .42, s.y1 - .04, 0, .72, E)
    ne._trophy(g, X(656), s.y1 - .24, .72, .40)
    floor_card(ne._blacklight(), dx, 1.35, 2.4, 2.2, .006, glow=.75)
    aim(light('AREA', (dx, .25, 2.3), 80, '#ff9ae8', 1.8, None, .4), (dx, -1.1, 0))
    for i, (u, cid, an, d) in enumerate(((402, 'townc', 'victory', 3), (563, 'towna', 'idle', 2), (632, 'townd', 'talk', 4))):
        living('kid%d' % i, cid, X(u), s.y1 - 1.30, 0., an, 4, 5, k=.86, dress=d, glow=.45, flip=i == 1, wait=[i, 2 + i * 2])
    f.done()
    # papers on the glass
    ne._tag('NO. 3 IS SICK|SORRY. M.', 422, 183, 1.02, .50, -.01, '#f4ead8', '#28203a', BEB, .03, .32)
    ne._tag('NO|SAINTS COLORS', 455, 171, .98, .56, -.01, '#f4ead8', '#a81e2a', glow=.30, rot=-.02)
    t = G('spray sharp noink')                                   # and somebody has crossed out the NO
    zc, C = Z(167.5, -.03), flat('#28b8f0', .6)
    for a, b in (((-.20, .10), (.20, -.12)), ((-.20, -.10), (.22, .13))):
        t.tube([(X(455) + a[0], -.03, zc + a[1]), (X(455), -.03, zc + .02), (X(455) + b[0], -.03, zc + b[1])], .026, C, 6)
    t.tube([(X(455) + .10, -.03, zc - .04), (X(455) + .10, -.03, zc - .30)], .010, C, 5)
    t.build()
    ne._tag('THIS TALL|TO LOSE', 545, 180, .82, .42, -.01, '#ffe04a', INK, glow=.32)
    for k in range(9):
        g2 = G('chart sharp') if k == 0 else g2
        g2.box(X(526), X(526) + (.16 if k % 2 else .10), -.022, -.015, .62 + k * .12, .645 + k * .12, flat('#e8d8a0'))
    g2.build()
    card(art2d.graffiti('JETT', 'tag', ('#38a8ff', '#38a8ff', '#1c1420'), 1), X(723), Z(186), 1.5, .72, y=-.02, glow=.14, name='card sharp')
    # the lit fascia: a box of light over the whole width
    y0, y1, w = 112., 130., 352 / 8
    q = G('fascia')
    z0, z1, d = Z(y1, -.36), Z(y0, -.36), -.36
    q.box(X(322), X(678), -.34, 0., z0 - .04, z1 + .04, paint('#1e1436', .3, .2, .3))
    for z in (z0 - .05, z1 + .01):
        q.box(X(322), X(678), -.40, -.33, z, z + .04, chrome())
    for i, (t, bg, fg) in enumerate(FASCIA):
        u = 324 + w * (i + .5)
        card(art2d.label(t, bg, fg, BUN if len(t) < 7 else BEB, 420, 164, False), X(u), (z0 + z1) / 2, X(w) - .05, z1 - z0, y=d, glow=.95 if i != 6 else .55, name='card sharp')
        q.box(X(u + w / 2) - .025, X(u + w / 2) + .025, -.39, -.35, z0, z1, chrome())
    q.build()
    light('AREA', (X(412), -.62, (z0 + z1) / 2 - .2), 70, '#ff9ad8', 6., (math.radians(35), 0, 0), .5)
    light('AREA', (X(588), -.62, (z0 + z1) / 2 - .2), 70, '#b0a0ff', 6., (math.radians(35), 0, 0), .5)
    ne.chasers(K, ne._along([(X(326), -.42, z1 + .10), (X(674), -.42, z1 + .10)], .29), 'fascia', '#ffd890', .036, 3, .75)
    ne.lines(K, 324, 676, (134.5,), CYAN, power=0)
    ne.lines(K, 324, 676, (45.5,), CYAN, power=0)
    blocks(K, 302, 322)
    blocks(K, 678, 698)
    # the sunburst, and the star that has come off its tip and was put back a little crooked
    ne.rays(K, 500, 76, 196, 74, 21, name='burst', power=60)
    ne.word(K, 'STARLIGHT', 500, 69, .74, YEL, BUN, face='#6a4a10', out=.52, width=6.1, power=80, name='starlight')
    ne.word(K, 'ARCADE', 500, 93, .46, PINK, BUN, face='#5a1040', out=.56, width=3.4, power=0, buzz=None, glow=0.)
    ne.shape(K, 'star', 500, 22, 1.25, out=.3, power=30, name='tip')
    q = G('mast')
    q.tube([(X(500), -.1, Z(44)), (X(500), -.1, Z(20))], .035, iron(), 6)
    for a in (-1.5, 1.5):
        q.tube([(X(500) + a, .4, Z(40)), (X(500), -.08, Z(28))], .012, iron(), 5)
    q.box(X(430), X(446), -.18, 0, Z(108), Z(94), paint('#5a5a70', .5, .4, .6))      # transformer
    q.tube([(X(438), -.08, Z(94)), (X(438), -.08, Z(86)), (X(462), -.08, Z(84))], .025, iron(), 6)
    q.build()
    card(art2d.mural('GLOW GOLF', 'IN THE BACK', (ALF, BEB), ('#d8f0a8', '#ffa8d0'), None, 520, 250, None, .25), X(364), Z(78), 2.55, 1.22, y=-.012, glow=.30, name='card sharp')
    q = G('roofs')
    roofvent(q, 352, 40, 1.2, 'turbine')
    roofvent(q, 640, 40, 1.2, 'hood')
    q.build()
    K.glow(420, 180, 60, '#c070ff', .12)
    K.glow(585, 180, 60, '#ff6ac0', .12)


# ================================================================================================= Big Mo's alley, x 700..900 (the gap: 746..858)
def alley(K):
    r = random.Random(21)
    I, xa, xb, F = iron(), X(746), X(858), 5.
    # left: a lean-to of the arcade
    f = Face(700, 746, 90, brick('#5e3c56', '#4a2e46', grime=1.), trim=stone('#7a6a8c'), name='front')
    f.coping(h=.14)
    f.roof(1.6)
    f.conduit([(705, 92), (705, 128), (703, 150)], .025)
    f.done()
    ne.fan(K, 723, 111, .34, 0., 'fan', '#ff9ac8', power=18)
    b = art2d.bill((('ALLEY CAT CUP', BEB, 54, 4, '#c81e2a'), ('TONITE $10', BEB, 58, 56, INK), ('THIS WAY >>', BEB, 54, 112, '#c81e2a')), CREAM, 260, 176, INK)
    card(b, X(723), Z(148), 1.44, .98, y=-.03, glow=.32, rot=.03, name='card sharp')
    # right: parts for cars, and the parts
    f = Face(858, 900, 96, brick('#5a4a70', '#463a5a', grime=1.), trim=stone('#7a6a8c'), name='front')
    f.coping(h=.14)
    f.roof(1.6)
    f.door(879, 1.02, 1.95, 'roller', '#4a5a78', transom=0, lit=False)
    f.done()
    ne._tag('USED PARTS|JUST LIKE YOURS', 879, 121, 1.42, .62, -.03, '#e8a020', INK, glow=.45)
    g = G('hubcaps')
    for i, (u, y) in enumerate(((863, 141), (874, 140), (885, 142), (895, 139))):
        g.lathe([(.15, 0), (.14, -.04), (.08, -.02), (.05, -.05), (0, -.05)], X(u), -.01, Z(y), flat(('#c8c8e0', '#e0c8d8', '#a8b0c8', '#c8c8e0')[i], .3, .6, .4), 18, 'y')
    # the ground runs back, a gutter in the middle
    g.quadz(xa - .1, xb + .1, .02, 13., .006, ne.wettar('#2a263c', .26, .5))
    # houses behind it, their backs in the light of the show
    B1, B2 = brick('#6a4456', '#523446', grime=1.), brick('#54466a', '#403652', grime=1.)
    g.box(xa - 1., X(806), 11.5, 12.5, 0, Z(44, 11.5), B1)
    g.box(X(806), xb + 1., 12., 13., 0, Z(60, 12.), B2)
    for u, y, c in ((762, 62, '#ffb45c'), (786, 58, '#ff9ac8'), (822, 74, '#9ad8ff'), (846, 72, '#ffc880')):
        zz = Z(y, 11.3)
        g.box(X(u) - .26, X(u) + .26, 11.35 if u < 806 else 11.85, 12.1, zz - .46, zz + .1, emit(c, 2, 1.2))
    # the tin fence with its door
    def panel(p, q, h, c):
        g.box(p, q, F, F + .05, 0, h, corrugated(c, .10, .6, .9))
        g.box(p, q, F - .05, F, h - .12, h - .04, wood('#4a3a3c'))
        g.box(p, q, F - .05, F, .30, .38, wood('#4a3a3c'))
    h, dl, dr = 2.62, X(782), X(818)
    x = xa
    for w, c, e in ((.62, '#4a5266', 0), (.67, '#5a4a5c', .06)):
        panel(x, min(x + w, dl), h + e, c)
        x += w
    panel(dr, X(840), h + .04, '#4c5668')
    panel(X(840), xb, h - .06, '#5e4c54')
    for x in (dl - .05, dr - .03):
        g.box(x, x + .09, F - .09, F + .06, 0, h + .16, wood('#5a4640'))
    g.box(dl - .1, dr + .1, F - .09, F + .06, 2.34, 2.62, wood('#5a4640'))
    g.poly([(dl + .02, F + .02, .04), (dl + .30, F + .95, .04), (dl + .30, F + .95, 2.3), (dl + .02, F + .02, 2.3)], corrugated('#5a6478', .10, .6, .9))
    ne._card(art2d.graffiti('NO PEEKING', 'roller', ('#e8dcc8', '#e8dcc8', '#1c1420'), 4), 767.5, SY(1.92, F - .02), 1.24, .46, F - .06, .30)
    for u in (757, 763):                                       # the peepholes, worn smooth
        g.lathe([(.055, 0), (0, 0)], X(u), F - .008, 1.46, emit('#ffd890', 6, 2.6), 12, 'y')
        g.lathe([(.075, 0), (.055, -.006)], X(u), F - .006, 1.46, wood('#8a6a4a'), 12, 'y')
    st.crates(g, 760, SY(0, F - .5), 1, ('#a83a3a',))
    # what is behind the door: a car with its lamps on, and backs. The camera looks down, so all of it stands close behind the fence
    g.box(X(800) - .62, X(800) + .62, 7.7, 7.75, .34, .52, flat('#2a1c2c', .4))
    for q in (-.46, .46):
        g.lathe([(.17, 0), (0, 0)], X(800) + q * .72, 7.68, .74, emit('#fff0c8', 30, 4.8), 18, 'y')
    for nm, y, z1, k0, k1, c0, c1 in (('near', 8.1, 1.9, 1.5, .9, '#ffc070', '#ff9a58'), ('far', 10.9, 1.9, .42, .16, '#ff8a58', '#a8407a')):
        m = Sh('mo haze ' + nm)
        z = m.xyz(m.pos())[2]
        nd = m.n('ShaderNodeEmission', {'Color': m.mix(m.smooth(z, .2, 2.2), lin(c0), lin(c1)), 'Strength': m.mixf(m.smooth(z, .2, 2.0), k0, k1)})
        m.t.links.new(nd.outputs[0], m.out.inputs[0])
        m.m.cycles.emission_sampling = 'NONE'
        q = G('haze noink')
        a, b = (dl - .4, dr + .4) if nm == 'near' else (xa, xb)
        q.quad(a, b, 0, z1 if nm == 'far' else 1.6, y, m.m)
        q.build()
    for u, d, cid, an, i, fl in ((785, 6.2, 'townb', 'idle', 1, False),):
        person(cid, X(u), d, 0., an, i, fl, .06, '#3a2648', 1., 3)
    living('fan_mo', 'towna', X(815), 6.5, 0., 'victory', 4, 6, clip=(784, 816, 111, 170), glow=.06, tint='#3a2648', dress=2, flip=True, wait=[1, 4])
    aim(light('AREA', (X(800), 7.5, 1.75), 1500, '#ffc27a', .7, None, .5), (X(800), 1.2, 0))
    light('AREA', (X(800), 6.6, 2.6), 300, '#ffc890', 1.6, (0, 0, 0), 1.6)
    light('POINT', (X(770), 10.2, 2.2), 60, '#ff9a5a', .4)
    light('POINT', (X(838), 10.2, 2.2), 60, '#ff7ab0', .4)
    # in the dark in front of the fence
    G1 = paint('#2f5a4c', .5, .6, .8)
    g.box(X(748), X(776), 1.9, 2.8, .10, .98, G1)
    g.prism([(1.85, .98), (2.85, .98), (2.85, 1.26)], X(747), X(777), paint('#27493e', .5, .6, .8))
    st.bags(g, 782, SY(0, 2.0), 3, spread=.3)
    st.boxes(g, 756, SY(0, 1.0), 2)
    # a car door, a bumper, hubcaps, a crowbar: they came in with the evening
    D1 = paint('#a8402e', .3, .4, .4)
    x = X(846)
    g.slab([(x - .46, .06), (x + .44, .06), (x + .48, .66), (x - .46, .66)], .70, .78, D1)
    g.tube([(x - .44, .74, .66), (x - .30, .74, 1.06), (x + .34, .74, 1.08), (x + .46, .74, .66)], .03, D1, 6)
    g.box(x + .20, x + .36, .68, .70, .50, .55, chrome())
    g.box(x - .46, x + .46, .685, .70, .30, .34, chrome())
    for u, d in ((828, .55), (833, .42)):
        g.lathe([(.20, 0), (.19, -.05), (.10, -.02), (.06, -.06), (0, -.06)], X(u), d, .20, chrome(), 20, 'y')
    g.tube([(X(838), .50, .03), (X(841), .66, .72), (X(842.5), .67, .78)], .016, steel(), 6)
    # pipes and small lit things that stick out of the side walls
    for x in (xa + .10, xb - .10):
        g.tube([(x, 1.0, 0), (x, 1.0, 5.2)], .05, I, 6)
    for lv in (2.9, 4.4):
        g.box(xb - .8, xb, 2.2, 3.6, lv, lv + .04, I)
        for q in (.45, .9):
            g.box(xb - .82, xb, 2.18, 2.22, lv + q - .015, lv + q + .015, I)
        for k in range(7):
            g.box(xb - .8 + k * .13, xb - .785 + k * .13, 2.185, 2.2, lv, lv + .9, I)
    g.wire((xa, .5, Z(88)), (xb, 1.2, Z(96)), .2)
    g.wire((xa, .4, Z(94)), (xb, .7, Z(86)), .3)
    g.build()
    ne.alleycat(K, 829, SY(h + .04, F), F - .02, '#1a1424', True, name='cat')
    with grab() as o:                                           # lamp on the right wall
        q = G('alley lamp')
        x, z = xb - .36, Z(128, .6)
        q.tube([(xb, .6, z + .16), (x + .1, .6, z + .2), (x, .6, z + .12)], .018, I, 6)
        q.lathe([(.14, 0), (.06, .11), (0, .12)], x, .6, z, paint('#6a2f4c', .5, .3, .5), 14)
        q.ball(x, .6, z - .03, .05, emit('#ffc878', 20, 4), 10)
        q.build()
        light('POINT', (x, .6, z - .2), 55, '#ffb868', .06)
    K.flicker('alley', (806, 862, 112, 218), o, 'buzz', every=[7, 19])
    K.add_ambient('steam', 768, 176, rate=.6)
    K.add_ambient('smoke', 800, 106, rate=.35)
    K.glow(800, 156, 40, '#ffc27a', .2)
    # the sign on a beam across the mouth
    q = G('sign')
    z = Z(66, -.1)
    for e in (.44, .56):
        q.tube([(xa - .1, -.02, z + e), (xb + .1, -.02, z + e)], .03, I, 6)
    for k in range(10):
        q.tube([(xa + k * .4, -.02, z + .44), (xa + k * .4 + .2, -.02, z + .56), (xa + k * .4 + .4, -.02, z + .44)], .010, I, 4)
    q.build()
    ne.word(K, "BIG MO'S", 802, 66, .56, PINK, RIG, out=.10, width=3.7, power=60, face='#4a1040', name='mo')
    ne.word(K, 'ALLEY', 802, 85, .40, CYAN, RIG, out=.10, width=2.2, power=0, buzz=None, glow=0.)
    q = G('posts')
    for x in (xa + .05, xb - .05):
        q.box(x - .05, x + .05, -.06, .04, Z(98), Z(50), I)
    q.build()


# ================================================================================================= the high house with the wall, x 900..1300
WALL = (940, 1255)


def fizz_back(K, u0, u1):
    """the big billboard on the next roof, from behind: timber, props, and its light round the edges"""
    g, W_ = G('board back'), wood('#5a4650')
    y0, y1, d = -24, 3, 1.5
    a, b, z0, z1 = X(u0), X(u1), Z(y1, d), Z(y0, d)
    g.box(a, b, d + .05, d + .15, z0, z1, wood('#4a3a4c', along='x'))
    n = 7
    for i in range(n + 1):
        x = a + (b - a) * i / n
        g.box(x - .05, x + .05, d - .04, d + .05, z0 - .9, z1 + .1, W_)
        g.tube([(x, d, z0 + .5), (x, d - .8, Z(12, d - .8))], .03, iron(), 5)
    for z in (z0 + .1, (z0 + z1) / 2, z1 - .1):
        g.box(a, b, d - .08, d - .04, z - .05, z + .05, W_)
    g.quad(a - .1, b + .1, z1 + .02, z1 + .10, d + .3, emit('#8ae8ff', 3, 2.2))
    g.build()


def highhouse(K):
    BR = brick('#7c5060', '#6c4454', '#8a7078', tone=.14, grime=.45, bump=.5)
    f = Face(900, 1300, 12, BR, trim=stone('#8f7f98'), frame='#b8a8c4', name='front')
    g, r = f.g, random.Random(12)
    f.cornice(brackets=9, h=.42)
    f.roof(1.8)
    fills = {0: 'curtain', 1: 'person', 2: 'plant', 3: 'tv', 4: 'nets', 5: 'blind', 6: 'curtain', 7: 'lamp', 8: 'shelf', 9: 'cat', 10: 'curtain', 11: 'person', 12: 'blind', 13: 'lamp', 14: 'plant', 15: 'curtain'}
    lit = {1: '#ffb45c', 3: '#8ab8ff', 6: '#ff9ac8', 8: '#ffc880', 9: '#ffb45c', 11: '#ffd9a0', 13: '#ffb45c', 14: '#9ad8ff'}
    for j, y in enumerate((23, 79)):
        for i in range(8):
            k = j * 8 + i
            f.win(925 + 50 * i, y, 17, 27, 'sash', fills[k], k in lit, lit.get(k, '#ffb45c'), r.choice(('#8a3a4a', '#4a4a7a', '#7a4a7a', '#8a6a4a')), head='stone', power=0)
    for a, b, sd in ((950, 1050, 1), (1150, 1250, -1)):
        f.escape(a, b, [58, 113], sd, ladder=False, clutter=0)
        for y, c in ((58, '#ffb060'), (113, '#ff9ac0')):
            light('POINT', (X(a + (28 if y == 58 else 70)), -.18, f.z(y) + 1.6), 42, c, .06)
    f.ac(1100, 104)
    # the door of the house, with the lamp somebody always leaves on
    f.door(1271, 1.0, 2.08, 'panel', '#3a5a6a', transom=.3, lit=True, glow='#ffc070', number=44)
    f.done()
    f = Face(900, 1300, 12, name='things')
    f.lamp(1271, 141, 'globe', '#ffd090', 36)
    # life on the landings
    q = G('landing')
    z1, z2 = Z(58), Z(113)
    st.bike(q, 1000, SY(z1 + .03, -.55), .1, '#c8583a', z=z1 + .03, basket=False)
    pottery(q, X(958), -.75, z2 + .03, .13, 'flowers')
    pottery(q, X(968), -.78, z2 + .03, .11, 'fern')
    pottery(q, X(1236), -.75, z1 + .03, .13, 'cactus')
    pottery(q, X(1228), -.78, z1 + .03, .10, 'flowers')
    st.boombox(q, X(1182), -.62, z2 + .03, '#4a4a58')
    st.chair(q, 1206, SY(z2 + .03, -.45), '#d8583a', z=z2 + .03, kind='lawn')
    # a drop ladder pulled up and tied: nobody gets in from below
    for e in (-.17, .17):
        q.tube([(X(1030) + e, -1.0, z2 + .05), (X(1030) + e, -1.0, z2 + 1.9)], .016, iron(), 5)
    for k in range(8):
        q.tube([(X(1030) - .17, -1.0, z2 + .15 + k * .23), (X(1030) + .17, -1.0, z2 + .15 + k * .23)], .011, iron(), 5)
    q.build()
    living('tenant', 'townd', X(1008), -.50, z2 + .03, 'idle', 4, 3, glow=.4, dress=4, flip=False, wait=[1, 4])
    ne.alleycat(K, 1164, SY(z1 + .03, -.60), -.60, '#c87a3a', name='cat2')
    ne.washline(K, 1052, 1148, 64, 3, -.70, posts=False, name='wash', kinds=('shirt', 'sock', 'dress', 'towel'))
    ne.stringlights(K, 1050, 1150, 113, 113, .22, .34, ('#ffd890', PINK, CYAN), -.8, .036, 'bulbs', power=0)
    # the light on the wall: even, from lamps under the landings
    aim(light('AREA', (X(1097), -3.4, 3.6), 330, '#ffc8b4', 11.5, None, .8), (X(1097), 0, .9))
    q = G('wall lamps')
    for u in (965, 1035, 1100, 1165, 1235):
        q.tube([(X(u), 0, Z(118)), (X(u), -.35, Z(116)), (X(u), -.42, Z(121, -.42))], .014, iron(), 5)
        q.lathe([(.13, 0), (.05, .10), (0, .11)], X(u), -.42, Z(125, -.42), paint('#3a5a5a', .4, .3, .4), 14)
        q.ball(X(u), -.42, Z(125.6, -.42), .045, emit('#ffd8a8', 10, 3.), 9)
    q.build()
    # six letters, no idea
    if K.state == 'mural_paint2':                                                  # Kiki's answer. It glows
        wall = (940, 1255, 130, 205)
        mu.spread(wall, 0., mu.coat(BR, mu.starlight(), wall, 0., .7, '#744c58', .5, mu.starlight('glow'), 1.3, .60, (.34, .118)))
        for u, c in ((996, PINK), (1106, CYAN), (1206, '#ffc060')):
            K.glow(u, 172, 62, c, .13, requires='quest:paint2=done')
    else:
        card(art2d.graffiti('SAINTS', 'throw', ('#5a9aff', '#6a4ae0', '#1c1430'), 3), X(1156), Z(187), 10.0, 2.65, y=-.014, glow=.10, name='card')
    # bills in layers, the newest on top
    M = art2d.bill((('MORALES', ALF, 40, 14, CREAM), ('FOR', BEB, 34, 66, '#ffd05a'), ('MAYOR', ALF, 50, 200, CREAM), ), '#2a4a8a', 200, 280, CREAM, ('star', 55, 98, 145, 188), (CREAM, '#c8302e'))
    for p, u, y, rot, fd in ((art2d.poster('fight'), 910, 194, .05, .35), (art2d.poster('dance'), 929, 160, -.05, .3), (M, 911, 166, .02, .12), (art2d.poster('gig'), 931, 197, -.07, .4)):
        card(p, X(u), Z(y), .44, .60, y=-.014 - .002 * (u % 5), rot=rot, fade=fd, name='card sharp')
    missing(K, 'eli_gone_a', 921, 182, .03)
    ne._tag('SAINTS: YOUR|MOM CALLED', 1268, 184, .74, .40, .02, CREAM, '#a81e2a', glow=.2, rot=.04)
    q = G('roofs')
    tank(q, 1222, 12, 1.0, .72, 1.2, .5)
    aerial(q, 924, 12, 1.1, 1.0)
    aerial(q, 1276, 12, 1.1, .9, style='v')
    q.build()
    fizz_back(K, 990, 1150)
    # lids and drips under the tag
    q = G('spray noink')
    for u, d, c in ((1098, -.16, '#4a8aff'), (1123, -.30, '#6a4ae0'), (1171, -.22, '#d8d0e0')):
        q.lathe([(.032, 0), (.032, .05), (0, .05)], X(u), d, 0, flat(c, .4), 10)
    q.lathe([(.035, 0), (.035, .16), (.015, .19), (0, .19)], X(1204), -.2, 0, flat('#4a78d8', .3), 10)
    q.build()
    st.splat(K, 1130, 217.5, 26, 3, '#3a5ab0', 1, 0.)


# ================================================================================================= HOTEL ARDENT, x 1300..1530, and the last fire escape, x 1530..1600
def hotel(K):
    ne.hotel(K, 1300, 1530, 34, 'HOTEL ARDENT', brick('#6a4668', '#543654', grime=.85), 'towna', PINK, CYAN, 1415, power=70, tower=1500)
    # two gray coats in the lobby, two hats, a case that never leaves their sight
    q, d = G('coats'), 1.72
    for u, c in ((1335, '#9a9eaa'), (1349, '#7e8492')):
        x, m = X(u), cloth(c, rough=.9)
        q.slab([(x - .19, .62), (x + .19, .62), (x + .15, 1.12), (x + .17, 1.50), (x + .05, 1.58), (x - .05, 1.58), (x - .17, 1.50), (x - .15, 1.12)], d, d + .10, m)
        for sd in (-1, 1):                                       # sleeves, lapels
            p = [(x + sd * .15, 1.50), (x + sd * .20, 1.46), (x + sd * .25, .92), (x + sd * .18, .90)]
            q.slab(p[::-1] if sd > 0 else p, d - .03, d + .02, m)
            p = [(x, 1.24), (x + sd * .09, 1.44), (x + sd * .04, 1.58)]
            q.slab(p if sd > 0 else p[::-1], d - .02, d - .002, flat(shade(c, -.35), .9))
        q.box(x - .155, x + .155, d - .012, d, 1.08, 1.13, flat(shade(c, -.45), .8))
        q.lathe([(.15, 0), (.15, .015), (.095, .02), (.09, .12), (0, .13)], x, d, 1.66, flat(c, .9), 16)
    q.box(X(1328), X(1356), d + .11, d + .14, 1.60, 1.66, wood('#4a2a20'))
    q.box(X(1352), X(1365), .70, .82, .02, .36, flat('#5a5e6a', .4))      # the case that never leaves their sight
    q.build()
    light('POINT', (X(1342), .9, 2.1), 14, '#ffe0c0', .2)
    ne._tag('greyline|lobby reserved', 1362, 160, .78, .32, .02, '#e4e6ea', '#4a5260', RIG, glow=.4)
    st.sandwich(K, 1470, 218, art2d.board(('ROOMS', 'NIGHT 18', 'WEEK 90', 'SULKING 0'), '#2a1c34', '#ffcf6a', '#f0e0d0', 220, 320), .66, 1.0)
    q = G('roofs')
    aerial(q, 1340, 34, 1.2, 1.4)
    dish(q, 1400, 34, 1.0, .5)
    chimney(q, 1440, 34, 1.2, .8, .9, 2, smoke=True)
    q.build()
    f = Face(1300, 1530, 34, name='things')
    f.ac(1369, 110)
    f.conduit([(1392, 56), (1392, 112), (1398, 126)], .02)
    f.g.build()
    from kit import life
    life.flock(K, 'pigeon', 1434, 1462, SY(3.14, -.5), n=2, d=-.5)
    K.add_ambient('steam', 1444, 8, rate=.8)


def lastladder(K):
    f = Face(1530, 1600, 56, brick('#4e5074', '#3c3e5c', grime=.9), trim=stone('#8088a8'), frame='#b8a8c4', name='front')
    f.cornice(h=.36)
    f.roof(1.8)
    f.win(1548, 82, 15, 28, lit=True, color='#ffc880', fill='nets', head='stone', power=0)
    f.win(1580, 82, 15, 28, lit=False, fill='curtain', head='stone', power=0)
    f.escape(1538, 1592, [122, 72], 1, ladder=False, clutter=0, mat=metal('#9aa2c0', .5, .5, .5, m=.3))
    f.pipe(1534, 60)
    f.done()
    I, z, x = iron(), Z(122), X(1582)
    q = G('ladder')
    Y1 = paint('#e8b830', .5, .3, .2, under='#8a5a30')
    for e in (-.19, .19):
        q.tube([(x + e, -1.0, z + 1.0), (x + e, -1.0, .95)], .034, Y1, 6)
    zz = 1.02
    while zz < z + .95:
        q.tube([(x - .19, -1.0, zz), (x + .19, -1.0, zz)], .022, Y1, 6)
        zz += .25
    # against the wall: the box that is just high enough
    st.crates(q, 1552, 217.5, 2, ('#3a6aa8', '#a83a3a'))
    pottery(q, X(1546), -.75, z + .03, .13, 'fern')
    q.build()
    with grab() as o:
        q = G('scarf')
        for a, b in ((0, .62), (.10, .46)):
            q.sheet(lambda u, v, a=a, b=b: (x - .22 + a - .07 + .13 * u + .05 * math.sin(v * 5 + a * 9), -1.05 - a * .1, 1.92 - b * v), 3, 8, cloth('#38d8f0'))
        q.ball(x - .19, -1.05, 1.93, .05, cloth('#38d8f0'), 8)
        q.build()
    K.sprite('scarf', 'sway', 1576, SY(1.94, -1.05), o, amp=5, speed=1.1)
    with grab() as o:
        q = G('ladder lamp')
        q.lathe([(.10, 0), (.10, -.05), (.07, -.12), (0, -.13)], X(1560), 0, Z(141), emit('#c8f0ff', 5, 3.0), 14, 'y')
        q.build()
        light('POINT', (X(1562), -.45, Z(143)), 80, '#a8e0ff', .3)
    K.flicker('ladder', (1526, 1606, 128, 226), o, 'buzz', every=[8, 21])
    K.glow(1562, 160, 38, '#a8e0ff', .18, link='ladder')
    ne._tag('ROOF|PIGEONS ONLY', 1555, 163, 1.12, .56, -.03, '#ffe04a', INK, glow=.25)


# ================================================================================================= ground, air, foreground
def ground(K):
    ne.street(K, drains=(96, 470, 930, 1388), steam=((742, 306),))
    for u, y, w, h in ((107, 283, 52, 6), (460, 280, 42, 6), (534, 276, 38, 6), (709, 301, 45, 6), (843, 313, 34, 7), (1174, 265, 45, 8), (1420, 322, 48, 8)):
        st.puddle(K, u, y, w, h, alpha=.2)
    st.manhole(K, 1240, 312)
    st.chalk(K, 'hopscotch', 452, 231, 56, 16, '#c8b8e0')
    for i, (u, y) in enumerate(((806, 220), (803, 227), (809, 234), (812, 241))):      # what drips from a car door on its way in
        st.splat(K, u, y, 9 - i, 3, '#1c1828', i % 3, .002)
    st.litter(K, 0, 1600, 95, ('wall', 'gutter', 'gutter', 'low'))
    for u in (200, 700, 900, 1530):
        st.weeds(K, u, 6, 6)


def front(K):
    with grab() as o:                                           # corner of the newsstand
        g, x, d = G('fg news'), X(132), D(374)
        g.box(x - 1.1, x + 1.1, d, d + .8, 0, .95, wood('#7a3a4a', along='z'))
        g.box(x - 1.2, x + 1.2, d - .1, d + .9, .95, 1.02, wood('#a86a4a'))
        for i in range(4):
            for j in range((5, 8, 3, 6)[i]):
                g.box(x - 1.0 + i * .52 + .01 * (j % 3), x - .60 + i * .52 + .01 * (j % 3), d - .02, d + .4, 1.02 + j * .035, 1.05 + j * .035, flat(('#e8dcc8', '#d0c4b8')[j % 2], .9))
        g.box(x + .64, x + .86, d + .05, d + .2, 1.25, 1.34, brick())
        for e in (-1.12, 1.12):
            g.tube([(x + e, d + .8, 0), (x + e, d + .8, 2.0)], .03, iron(), 6)
        g.wire((x - 1.12, d + .8, 1.95), (x + 1.12, d + .8, 1.95), .06, .012)
        g.build()
        for i in range(5):                                       # pegged on a string over the counter
            card(art2d.cover(i + 3), x - .80 + i * .40, 1.72, .30, .42, y=d + .78, rot=(-.05, .04, .02, -.06, .05)[i], name='card')
        card(art2d.newspaper(), x - .3, .52, .5, .7, y=d - .02, name='card')
    K.front('news', [(132, 374)], o, parallax=1.25, dark=.5)
    with grab() as o:
        g = G('fg cab')
        kp.car(g, X(610), D(374), '#c89a28', kind='sedan')
        g.box(X(610) - .22, X(610) + .22, D(374) + .6, D(374) + .8, 1.45, 1.60, emit('#ffe8a0', 4, 2.4))
        g.build()
    K.front('cab', [(610, 386)], o, parallax=1.25)
    with grab() as o:
        ve.motorbike(K, 1010, 372, color='#4a6ac8', helmet=True)
    K.front('bike', [(1010, 374)], o, parallax=1.22)
    with grab() as o:                                           # luggage of somebody who will not stay after all
        g, x, d = G('fg cases'), X(1400), D(374)
        for a, b, z0, z1, c in ((-.95, .20, 0, .74, '#8a4a34'), (-.80, .08, .74, 1.22, '#3a6a72'), (.28, .92, 0, .98, '#a88a4a')):
            g.box(x + a, x + b, d, d + .3, z0, z1, paint(c, .5, .5, .4))
            for q in (.2, .8):
                g.box(x + a + (b - a) * q - .03, x + a + (b - a) * q + .03, d - .01, d + .31, z0 + .005, z1 + .006, flat('#3a2420', .6))
            g.tube([(x + (a + b) / 2 - .1, d + .15, z1), (x + (a + b) / 2 - .1, d + .15, z1 + .07), (x + (a + b) / 2 + .1, d + .15, z1 + .07), (x + (a + b) / 2 + .1, d + .15, z1)], .015, flat('#2a1a1c'), 5)
        g.build()
    K.front('cases', [(1400, 376)], o, parallax=1.24)
    with grab() as o:                                           # cables across the street, a pair of shoes on them
        g = G('fg wires')
        for a, b, sg in ((-14, -20, .5), (-18, -10, .8)):
            g.wire((X(200), -6., Z(a, -6.)), (X(420), -6., Z(b, -6.)), sg, .02)
        for e in (-.10, .12):
            g.tube([(X(312) + e * .3, -6., Z(-2, -6.)), (X(312) + e, -6., Z(10, -6.))], .008, flat('#d8c8d0'), 4)
            g.box(X(312) + e - .13, X(312) + e + .13, -6.05, -5.95, Z(17, -6.), Z(10, -6.), flat('#d84a5a', .6))
        g.build()
    K.front('shoes', [(310, -4)], o, parallax=1.12)


def build(K):
    ground(K)
    pawn(K)
    change(K)
    starlight(K)
    alley(K)
    highhouse(K)
    hotel(K)
    lastladder(K)
    front(K)
    K.add_ambient('paper', 1040, 300, w=300)
    # signs that would fight with their neighbour for attention simply stay lit (and the budget is 40 moving parts)
    K.flickers[:] = [q for q in K.flickers if not q['name'].startswith(('pawn_balls', 'tip', 'cat2', 'hotel1500top'))]
