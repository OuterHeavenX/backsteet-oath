"""SO DO ELEVEN OTHER PEOPLE. The same door on Velvet Street, some weeks later: twelve lamps burn, no two alike, eleven in the white houses and hers.
Jett looks for the next one in his crate of records, a little portable plays on the step, and the whole street has its curtains open.
The twelve, to be counted: paper lantern, moon, candles in bottles / fish tank, fringe (left house); jellyfish, stable lantern, globe, toadstool / diver's
helmet, fairy lights over the door (right house); and Odette's brass lamp in the brick house, the only window there that is not behind its shutters."""
from cards.jett_street import *

STATE = 'velvet3'
VIEW = (893., 1133., 84., 234.)
LOOK = dict(exposure=1.02, sat=1.18, contrast=1.14)


def ball_ribs(g, x, y, z, r, m, n=7, k=.9):
    for i in range(1, n):
        a = math.pi * i / n
        g.tube([(x + r * 1.01 * math.sin(a) * math.cos(t), y + r * 1.01 * math.sin(a) * math.sin(t), z + r * k * math.cos(a)) for t in np.linspace(math.pi, 2 * math.pi, 13)], .005, m, 4)


def lamp(g, kind, hw, h):
    """one lamp of its own, about .3 m wide, .16 behind the pane"""
    y, br, dk, W_ = .16, ms.gilt(), flat('#2c2434', .6), emit('#fff2d0', 5, 2.4)
    if kind == 'lantern':
        z = h * .52
        g.ball(0, y, z, .145, emit('#ff8c48', 3.4, 1.75), 20, rz=.165)
        ball_ribs(g, 0, y, z, .147, flat('#b84a28'), 8, 1.13)
        for q in (-.17, .17):
            g.lathe([(.055, -.012), (.055, .012)], 0, y, z + q, dk, 14)
        g.tube([(0, y, z + .17), (0, y, h)], .006, dk, 4), g.tube([(0, y, z - .17), (0, y, z - .32)], [.018, .008], flat('#e8b84a'), 6)
    elif kind == 'moon':
        z, a = h * .52, np.linspace(-2.05, 2.05, 22)
        out = [(.165 * math.cos(t + math.pi) + .03, z + .19 * math.sin(t + math.pi)) for t in a]
        inn = [(.13 * math.cos(t * .93 + math.pi) + .085, z + .155 * math.sin(t * .93 + math.pi)) for t in a[::-1]]
        m = emit('#ffe89a', 3.6, 1.95)
        for i in range(21):
            g.poly([(out[i][0], y, out[i][1]), (out[i + 1][0], y, out[i + 1][1]), (inn[20 - i][0], y, inn[20 - i][1]), (inn[21 - i][0], y, inn[21 - i][1])], m)
        g.tube([(-.05, y, z + .17), (-.02, y, h)], .005, flat('#d8d0e8'), 4)
        for x, q in ((.06, .36), (.11, -.02), (-.10, -.33)):
            g.ball(x, y, z + q, .020, W_, 8)
    elif kind == 'bottles':
        for x, q, c in ((-.105, .30, '#3f8a5a'), (.0, .40, '#8a5a2a'), (.105, .25, '#3a6a9a')):
            m = paint(c, .15, 0, 0, coat=1.)
            g.lathe([(0, 0), (.044, 0), (.046, q * .55), (.018, q * .78), (.018, q), (0, q)], x, y, 0, m, 14)
            g.lathe([(.014, q), (.013, q + .13), (0, q + .13)], x, y, 0, flat('#fff2dc'), 9)
            g.lathe([(.024, q - .01), (.020, q + .03), (.012, q + .04)], x, y, 0, flat('#fff2dc'), 9)
            g.ball(x, y, q + .185, .021, emit('#ffd060', 9, 3.), 10, rz=.048)
    elif kind == 'tank':
        z0, w, t = .30, hw - .035, .46
        g.box(-hw, hw, y - .06, y + .08, z0 - .05, z0, wood('#7a4a2c'))
        g.box(-w, w, y + .03, y + .05, z0, z0 + t, emit('#58d8c8', 2.4, 1.35))
        g.box(-w, w, y - .05, y + .03, z0, z0 + .045, flat('#e8c888'))
        for x, q in ((-.15, .30), (-.10, .22), (.16, .26)):
            g.tube([(x + .018 * math.sin(j * 1.3), y, z0 + .04 + q * j / 6) for j in range(7)], [.016 - .0015 * j for j in range(7)], flat('#1f7a4a'), 6)
        for x, q, f, c in ((-.03, .28, 1, '#ff7a28'), (.08, .15, -1, '#ffb030')):
            m = flat(c, .4)
            g.ball(x, y - .02, z0 + q, .052, m, 14, rz=.036, ry=.02)
            g.poly([(x - f * .045, y - .02, z0 + q), (x - f * .095, y - .02, z0 + q + .04), (x - f * .095, y - .02, z0 + q - .04)][::f], m)
            g.ball(x + f * .026, y - .042, z0 + q + .008, .008, dk, 6)
        for x, q in ((.0, .38), (.02, .33), (-.06, .40)):
            g.ball(x, y - .02, z0 + q, .010, W_, 6)
        for x in (-w, w):
            g.box(x - .010, x + .010, y - .06, y + .05, z0, z0 + t + .02, dk)
        g.box(-w, w, y - .06, y + .05, z0 + t, z0 + t + .04, dk)
        c = flat('#2c2030', .9)                                               # who else is interested
        g.lathe([(0, 0), (.075, .01), (.082, .08), (.05, .17), (0, .19)], .12, y - .10, 0, c, 14), g.ball(.12, y - .11, .225, .055, c, 12)
        for sd in (-1, 1):
            g.poly([(.12 + sd * .05, y - .11, .245), (.12 + sd * .012, y - .11, .27), (.12 + sd * .044, y - .11, .32)], c), g.ball(.12 + sd * .020, y - .165, .235, .008, emit('#c8ff80', 2, 1.6), 6)
    elif kind == 'fringe':
        x = -.13
        g.lathe([(0, 0), (.07, 0), (.03, .05), (.05, .16), (.016, .25), (.016, .44)], x, y, 0, br, 14)
        g.lathe([(.155, .42), (.15, .50), (.05, .66), (0, .66)], x, y, 0, emit('#ff6a80', 3.2, 1.8), 18)
        for i in range(15):
            a = math.pi * (1 + i / 14)
            g.box(x + .155 * math.cos(a) - .006, x + .155 * math.cos(a) + .006, y + .155 * math.sin(a), y + .155 * math.sin(a) + .005, .32, .425, flat('#ffd060'))
    elif kind == 'jelly':                                                     # a jellyfish that never was: glass bell, soft light, arms of beads
        g.lathe([(.12, 0), (.12, .05), (.09, .07), (0, .07)], 0, y, 0, br, 18)
        z = .62
        g.lathe([(.125, -.02), (.135, .03), (.11, .11), (.055, .155), (0, .165)], 0, y, z, emit('#d880ff', 3.4, 1.7), 18)
        g.lathe([(.128, -.03), (.132, -.012)], 0, y - .004, z, emit('#ffc0f0', 3, 2.), 18)
        for i, x in enumerate((-.085, -.04, .0, .045, .088)):
            for j in range(9):
                g.ball(x + .018 * math.sin(j * .9 + i * 1.4), y - .02, z - .06 - .046 * j, .0145 - .0008 * j, emit(('#ff9ae0', '#9ad0ff')[i % 2], 3, 1.9), 7)
        g.tube([(.142 * math.cos(t), y - .03, .52 + .47 * math.sin(t)) for t in np.linspace(-.15, math.pi + .15, 24)], .007, flat('#d8d8f0', .2, .8), 5)
    elif kind == 'stable':
        z = h * .36
        m = paint('#3a6a4a', .4, .3, .3)
        g.lathe([(.11, 0), (.11, .04), (.07, .06), (0, .06)], 0, y, z, m, 16), g.lathe([(.10, .30), (.12, .32), (.05, .40), (0, .41)], 0, y, z, m, 16)
        g.lathe([(.085, .06), (.10, .18), (.085, .30)], 0, y, z, emit('#ffb040', 2.6, 1.5), 16)
        g.ball(0, y - .10, z + .17, .026, emit('#fff0b0', 8, 3.), 10, rz=.06)
        for a in (-.108, -.04, .04, .108):
            g.tube([(a, y - .11 * math.sqrt(max(0, 1 - (a / .112) ** 2)), z + .04), (a, y - .11 * math.sqrt(max(0, 1 - (a / .112) ** 2)), z + .31)], .007, m, 5)
        g.tube([(.11 * math.cos(t), y, z + .36 + .20 * math.sin(t)) for t in np.linspace(0, math.pi, 14)], .009, m, 5)
        g.tube([(0, y, z + .56), (0, y, h)], .007, dk, 4)
    elif kind == 'globe':
        z = .44
        g.lathe([(0, 0), (.09, 0), (.09, .02), (.02, .05), (.02, z - .17)], 0, y, 0, br, 16)
        g.ball(0, y, z, .142, emit('#4aa8f0', 2.6, 1.45), 22)
        land = emit('#90e070', 2.4, 1.5)
        for a, b, q in ((-.7, .5, .055), (-.35, .25, .045), (-.45, -.25, .05), (.35, .45, .065), (.55, .05, .055), (.25, -.45, .035), (-.05, .75, .03)):
            g.ball(.133 * math.sin(a) * math.cos(b), y - .133 * math.cos(a) * math.cos(b), z + .133 * math.sin(b), q, land, 10, rz=q * .8, ry=.018)
        g.tube([(.165 * math.cos(t), y - .02, z + .165 * math.sin(t)) for t in np.linspace(-1.75, 1.35, 20)], .010, br, 6)
    elif kind == 'toad':
        g.lathe([(0, 0), (.075, 0), (.05, .08), (.045, .30), (0, .30)], 0, y, 0, emit('#fff0d0', 2.6, 1.5), 16)
        g.lathe([(.05, .27), (.155, .285), (.15, .35), (.10, .43), (0, .47)], 0, y, 0, emit('#ff4a38', 3., 1.7), 20)
        for a, z, q in ((-.085, .37, .026), (.0, .41, .030), (.08, .355, .024), (-.02, .33, .020), (.115, .315, .014), (-.125, .315, .015)):
            g.ball(a, y - math.sqrt(max(.0004, .15 ** 2 - a * a)) * (1.05 - (z - .29) * 3), z, q, emit('#fff8e8', 3, 2.1), 9, ry=.012)
    elif kind == 'diver':
        x, z = -.10, .30
        cu = paint('#d08a4a', .25, .05, .1, coat=.8)
        g.lathe([(.15, -.16), (.16, -.10), (.10, -.06), (0, -.05)], x, y, z - .13, cu, 18), g.box(x - .17, x + .17, y - .08, y + .08, 0, .03, wood('#6a3a28'))
        g.ball(x, y, z + .06, .145, cu, 20)
        g.lathe([(0, 0), (.080, 0), (.080, .02)], x, y - .155, z + .06, emit('#ffe08a', 4, 2.), 20, 'y')
        g.ring(x, y - .16, z + .06, .076, .098, -.02, .02, br, 20)
        for q in (-.026, .026):
            g.box(x + q - .004, x + q + .004, y - .185, y - .178, z - .016, z + .136, br), g.box(x - .078, x + .078, y - .185, y - .178, z + .06 + q - .004, z + .06 + q + .004, br)
        for q in (-1, 1):
            g.ball(x + q * .135, y - .05, z + .07, .035, br, 10)
        g.lathe([(.035, 0), (.035, .05), (0, .06)], x, y, z + .195, br, 12)


# who, middle, (sill line, height, width), colour of the room, its curtains, colour of its light, depth of the back wall, how bright the room is
WIN = [('lantern', UP_L[2], HI, '#c8683c', '#4a7a8a', '#ff9a58', .55, .55), ('moon', UP_L[3], HI, '#2c3a8a', '#e0b860', '#ffe9a0', .55, .70), ('bottles', UP_L[4], HI, '#a84a34', '#6a8a5a', '#ffc060', .55, .60),
       ('tank', DN_L[0], LO, '#1f6a78', '#e88a6a', '#70e8d8', .25, .55), ('fringe', DN_L[1], LO, '#d88a6a', '#8a3a5a', '#ff8a98', .55, .80),
       ('jelly', UP_R[0], HI, '#4a2a80', '#e8a0c0', '#d890ff', .55, .60), ('stable', UP_R[1], HI, '#8a5a2c', '#c84a3a', '#ffb850', .55, .50), ('globe', UP_R[2], HI, '#d8b070', '#3a5a8a', '#80c8ff', .55, .60),
       ('toad', UP_R[3], HI, '#4a7a4a', '#f0e0b8', '#ff7a60', .55, .55), ('diver', DN_R[0], LO, '#e0a850', '#3f8a8a', '#ffd890', .55, .85)]


def window(K, kind, u, spec, room, cl, c, back, k):
    y, h, w = spec
    g, hw, fr, m = G('pane'), X(w) / 2, paint('#f2f4f8', .4, .05, .05), cloth(cl)
    g.quad(-hw - .02, hw + .02, -.05, h + .05, back, emit(room, 2., k))
    for sd in (-1, 1):                                                        # curtains wide open, tied back
        g.sheet(lambda a, b: (sd * (hw - (.062 + .045 * abs(2 * b - .8) ** 1.5) * (w / 14) * a), .215 + .012 * math.sin(a * 14), h * b), 10, 10, m)
    g.box(-hw, hw, .19, .235, h - .10, h, m)
    lamp(g, kind, hw, h)
    t = .032
    for a, b, p, q in ((-hw, -hw + t, 0, h), (hw - t, hw, 0, h), (-hw, hw, 0, t), (-hw, hw, h - t, h)):
        g.box(a, b, .03, .09, p, q, fr)
    g.build([(X(u), 0., Z(y))])
    z = Z(y) + h * .45
    ms.bulb(X(u), -.24, z, 9, c, .12)
    K.glow(u, SY(z), 17 if w > 12 else 15, c, .40)


def fairy(K):
    """number eleven hangs in the light over the door"""
    x, z = X(1060 + 5 + (500 / 6) * .155), 2.09
    g = G('fairy noink')
    g.quad(x - .41, x + .41, z, z + .29, .10, emit('#5a3050', 1.6, .8))
    cols = ('#ff5a5a', '#ffd040', '#5ae08a', '#5ab8ff', '#ff8ad0', '#ffa040')
    for row, (a, n) in enumerate(((.235, 8), (.13, 8))):
        for i in range(n):
            t = (i + .5) / n
            q = z + a - .055 * math.sin(math.pi * ((t * 2) % 1))
            g.ball(x - .38 + .76 * t, .03, q, .024, emit(cols[(i * 5 + row * 3) % 6], 4., 2.3), 8, rz=.031)
        g.tube([(x - .40 + .80 * i / 24, .035, z + a + .025 - .055 * math.sin(math.pi * ((i / 12) % 1))) for i in range(25)], .005, flat('#2a3a2a'), 4)
    g.build()
    K.glow(U(x), SY(z + .14), 14, '#ffb0c0', .26)
    ms.bulb(x, -.3, z + .1, 10, '#ffb0a0', .1)


def shutters(K):
    """in the brick house only her lamp looks out: the rest sleeps behind plum shutters with a heart in them"""
    g, m, dk = G('shutters'), paint(ms.PLUM, .4, .25, .3, under='#c8a080'), flat('#2a1426')
    for u, y0, w, h in ((1043.5, 148, 20, 34), (976.5, 99, 17, 28), (1010, 99, 17, 28), (1043.5, 99, 17, 28)):
        zt, zb = Z(y0), Z(y0 + h)
        for sd in (-1, 1):
            a, b = sorted((X(u) + sd * .012, X(u) + sd * X(w / 2 + .6)))
            g.box(a, b, -.030, -.006, zb + .02, zt + .02, m)
            n = 9
            for i in range(n):
                z = zb + .10 + (zt - zb) * .52 * i / n
                g.box(a + .05, b - .05, -.040, -.028, z, z + .022, m)
            c, e, s = (a + b) / 2, zt - (zt - zb) * .20, .055
            pts = [(c + s * 16 * math.sin(t) ** 3 / 16, e + s * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]
            g.poly([(p, -.034, q) for p, q in pts][::-1], dk)
    g.build()


def chair(g, u, y, f=1, c='#4a8a8a'):
    """kitchen chair, its seat 14 u high, its back on the side -f"""
    x, d, m = X(u), D(y), paint(c, .45, .4, .3, under='#c8a070')
    h = 13.4 / 26.63
    g.box(x - .22, x + .22, d - .02, d + .40, h - .045, h, m)
    for a in (-.19, .19):
        for b in (.02, .36):
            g.tube([(x + a, d + b, 0), (x + a, d + b, h - .04)], .022, m, 7)
    for b in (.02, .19, .36):
        g.tube([(x - f * .20, d + b, h), (x - f * .27, d + b, h + .50)], .020, m, 7)
    g.tube([(x - f * .265, d + .0, h + .50), (x - f * .265, d + .38, h + .50)], .034, m, 8)


def portable(g, u, y, z=0.):
    """a record player in a small red case, the lid open"""
    x, d = X(u), D(y)
    red, cr = paint('#c83a34', .4, .1, .1), paint('#f4e6c8', .5, .1, .1)
    g.box(x - .24, x + .24, d, d + .36, z, z + .13, red, top=cr)
    g.box(x - .15, x + .10, d - .008, d, z + .025, z + .105, cr)
    for i in range(6):
        g.box(x - .13 + .04 * i, x - .118 + .04 * i, d - .012, d - .007, z + .035, z + .095, flat('#6a3a34'))
    for q in (.145, .195):
        g.ball(x + q, d - .01, z + .065, .018, ms.gilt(), 8)
    g.slab([(x - .24, z + .13), (x + .24, z + .13), (x + .24, z + .46), (x - .24, z + .46)], d + .36, d + .43, red)
    g.box(x - .205, x + .205, d + .352, d + .36, z + .16, z + .43, cr)
    g.lathe([(0, .135), (.155, .135), (.155, .15), (0, .15)], x - .04, d + .18, z, flat('#16121e', .25, .5), 28)
    g.lathe([(0, .152), (.055, .152)], x - .04, d + .18, z, flat('#f0c040', .5), 16)
    g.tube([(x + .18, d + .28, z + .15), (x + .18, d + .28, z + .19), (x + .08, d + .12, z + .17)], .010, ms.gilt(), 6)


def someone(cid, u, y, dress, k=1., i=0, flip=False, pose='talk', d=.36):
    person(cid, X(u), d, Z(y, d), pose, i, glow=.42, k=k, dress=dress, flip=flip)


def dress(K):
    photo.clear(860, 1180)
    cold(K, 780, 1600), night(.15, .18, 200)
    dark_panes(UP_L[:2], HI, 1), dark_panes(UP_R[4:], HI, 11), dark_panes(DN_R[1:], LO, 16)
    for q in WIN:
        window(K, *q)
    fairy(K), shutters(K), open_door(K), key_tag(), pool(.8)
    # ---- behind the panes
    someone('towna', DN_L[1] - 1.8, 191.5, 5, k=.82, flip=False)
    someone('townd', DN_R[0] + 2.8, 199.5, 3, k=.82, flip=True)
    # ---- on the step
    g = G('evening')
    record_crate(g, X(980), D(224), 0, 1.10, n=11)
    chair(g, 1036, 223, -1)
    g.box(X(1004.5), X(1018.5), D(225.5), D(225.5) + .40, 0, .30, wood('#b8864e', rough=.6))
    portable(g, 1011.5, 225.2, .30)
    g.build()
    d = D(224) - .24
    person('jett', X(969), d, 0., 'pickup', 0, glow=.36)
    d = D(223) - .05
    person('odette', X(1035), d, 0., 'sit', 0, flip=True, glow=.36)
    g = G('skates')
    d = child('townc', 1066, 227, 'victory', 1, .76, 2, True)
    shoulder_skates(g, 1067, 227 - 22.5, d - .06, -1, '#e84a5a', .92)
    d = child('townd', 1087, 226, 'talk', 1, .70, 4, True)
    shoulder_skates(g, 1088, 226 - 20.8, d - .06, -1, '#3ac8c0', .85)
    g.build()
    K.glow(1010, 190, 44, '#ffb868', .14)
