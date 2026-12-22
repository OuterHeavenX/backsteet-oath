"""Benny's Rec Center, open. Victor Rook is not in the picture: he is the lowest pencil mark but one on the door frame, and the reason why
the bicycle with the loose chain has to wait. Benny counts the children in. (rook_box shows the same door later that night.)"""
import math
import random

from PIL import Image, ImageDraw

from cards.eli_pancakes import BEB, MARK, hand
from kit import art2d
from kit import shopfit as sf
from kit import street as st
from kit.arch import *
from scn import rig
from scn.all import *
from mathutils import Matrix

DISTRICT = 'old_quarter'
WIDTH = 270
VIEW = (48., 212., 124., 226.5)
LOOK = dict(exposure=1.12, sat=1.12, contrast=1.1, lift='#0e0c24', shadow_tint='#34409a', light_tint='#ffc870', tint=.13, bloom=.5)
PRINT = dict(warm=.03, vignette=.18)
DX, HW, SILL = 125, 27, .51                                                    # middle of the door, half its width (units), height of the threshold
GLOW = dict(benny=.42, kids=.38)


def light(K):
    rig.sky('#4a62b8', '#c88aa0', '#4a4468', .80)                              # the sun has just gone; the last of it is on the left
    geo.light('AREA', (X(-60), -4.5, 3.2), 260, '#ff9a86', 3., (math.radians(-8), math.radians(-62), 0), 3.)


@art2d.cached
def marks_pic(v=3):
    """how tall they were: a pencil line, a name, an age"""
    im = Image.new('RGBA', (130, 620), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for y, t, c in ((40, 'JO 13', '#3a6ac0'), (150, 'KIKI', '#c8402e'), (268, 'VIC 9', '#1c1420'), (440, 'NICO', '#2f7a4a')):
        d.line((0, y, 90, y - 3), fill=c, width=10)
        f = art2d.fit(d, t, MARK, 126, 64)
        d.text((4, y + 2), t, font=f, fill=c, stroke_width=1, stroke_fill=c)
    return im


def glove(g, x, y, z, m, cuff, k=1., s=1):
    """a child's boxing glove hanging by its lace; (x, y, z) = the middle of its cuff"""
    g.lathe([(0, .0), (.050 * k, 0), (.054 * k, -.07 * k), (.046 * k, -.08 * k)], x, y, z, cuff, 14)
    g.ball(x + .006 * s, y - .01, z - .155 * k, .085 * k, m, 14, rz=.095 * k)
    g.ball(x - .070 * k * s, y - .03, z - .125 * k, .036 * k, m, 10, rz=.055 * k)


def gym(K, FILL=95):
    BR = brick('#96584a', '#7c463e', '#a08a7c')
    CS, BLUE = stone('#dccbab'), paint('#2f5fa8', .4, .4, .5, under='#8a7a5a')
    st.pavement(K)
    f = Face(-20, 300, 40, BR, trim=CS, name='rec')
    g = f.g
    x0, x1, zt = X(DX - HW), X(DX + HW), SILL + 2.14
    f.holes.append((x0, x1, SILL, zt))
    for a, b in ((-20, DX - HW - 6), (DX + HW + 6, 300)):
        g.box(X(a), X(b), -.05, .02, 0, .58, stone('#a89c8c', blocks=(.7, .29)))
    f.sign(DX - 72, DX + 72, 128, 141.5, "BENNY'S REC CENTER", bg='#22386a', fg='#fff0cc', depth=.20, fit=.70)
    for u in (DX - 48, DX, DX + 48):
        geo.light('AREA', (X(u), -.62, Z(118)), 13, '#ffe0a8', .5, (math.radians(38), 0, 0), .2)
    # ---- steps, frame
    for k in range(3):
        g.box(x0 - .22 - .10 * (2 - k), x1 + .22 + .10 * (2 - k), -.36 * (3 - k) + (.0 if k else 0), .02, 0, SILL * (k + 1) / 3 - (.0 if k < 2 else .004), stone('#c4b8a4', grime=.5))
    for a, b in ((x0 - .29, x0), (x1, x1 + .29)):
        g.box(a, b, -.09, .30, SILL, zt + .02, CS)
    g.box(x0 - .36, x1 + .36, -.13, .30, zt, zt + .15, CS)
    card(marks_pic(), x0 - .145, SILL + 1.02, .27, 1.10, y=-.095, name='card sharp noink')
    # ---- the two wings of the door, folded back against the wall
    for s in (-1, 1):
        a, b = sorted((X(DX + s * (HW + 9)), X(DX + s * (HW + 9)) + s * .72))
        g.box(a, b, -.14, -.07, SILL + .03, zt - .02, BLUE)
        for c, e in ((.12, .82), (.98, 1.96)):
            g.box(a + .08, b - .08, -.155, -.14, SILL + c, SILL + e, paint('#24508f' if c < .5 else '#ffce7a', .4, .2, .4) if c < .5 else roomwall('#5a78a8', '#8aa8d8', .25, 0, 3))
        g.box(a + .02, b - .02, -.17, -.14, SILL + .855, SILL + .945, steel())
        hx = (a + b) / 2 - s * .22
        g.tube([(hx - .16, -.15, SILL + .90), (hx - .16, -.24, SILL + .90), (hx + .16, -.24, SILL + .90), (hx + .16, -.15, SILL + .90)], .020, brass(), 8)
    # ---- inside
    dp, z0 = 4.1, SILL
    WL = flat('#e8b878', .9)
    g.box(x0 - 2.4, x1 + 2.4, .28, dp, z0 - .08, z0, wood('#c08a50', .5, .35, .3))
    g.box(x0 - 2.4, x1 + 2.4, dp, dp + .1, 0, 4.5, roomwall('#d8a468', '#ffb650', .55, .4, 2.6))
    g.box(x0 - 2.4, x1 + 2.4, dp - .03, dp, z0, z0 + .12, flat('#6a3a28'))
    for a, b in ((x0 - 2.5, x0 - 2.4), (x1 + 2.4, x1 + 2.5)):
        g.box(a, b, .28, dp, 0, 4.5, WL)
    g.box(x0 - 2.4, x1 + 2.4, .30, dp, 4.4, 4.5, flat('#a88460'))
    f.done()
    card(art2d.poster('fight'), X(DX - 2), z0 + .36, .42, .56, y=dp - .02, name='card sharp')
    card(art2d.poster('gig'), X(DX - 26), z0 + .40, .40, .54, y=dp - .02, rot=.04, name='card sharp')
    for x, y, p in ((X(DX - 10), 2.2, 210), (X(DX + 30), 2.6, 160)):
        geo.light('AREA', (x, y, 4.2), p, '#ffc070', 1.3, (0, 0, 0))
    # what falls out of the door: over the steps, on the pavement, on whoever comes
    geo.light('AREA', (X(DX), .55, zt + .1), 650, '#ffb860', 1.3, (math.radians(-52), 0, 0), .5)
    geo.light('AREA', (X(DX - 20), -5.2, 3.4), FILL * 1., '#ffdcb4', 2.4, (math.radians(62), 0, 0), 1.2)    # a street lamp behind the photographer
    # the corner of the ring
    q = G('ring')
    rx, r0, r1, h = X(DX + 5), 1.9, 3.8, z0 + .55
    q.box(rx, x1 + 2.3, r0, r1, z0, h - .05, cloth('#28508a'))
    q.box(rx - .04, x1 + 2.3, r0 - .04, r1, h - .05, h, flat('#b8a888', .9))
    q.box(rx - .045, x1 + 2.3, r0 - .055, r0 - .04, h - .075, h + .01, flat('#e8b428'))
    q.tube([(rx + .08, r0 + .08, h), (rx + .08, r0 + .08, h + 1.3)], .035, steel(), 10)
    q.box(rx + .02, rx + .17, r0 + .0, r0 + .14, h + .22, h + 1.22, paint('#c8302e', .4, 0., .1))
    for k, c in enumerate(('#c8302e', '#fff4e0', '#3a6ac0')):
        z = h + .38 + k * .34
        q.tube([(rx + .16, r0 + .07, z), (x1 + 2.3, r0 + .07, z - .02)], .024, flat(c, .5), 8)
        q.tube([(rx + .08, r0 + .14, z), (rx + .08, r1, z)], .024, flat(c, .5), 8)
    q.build()
    with grab() as o:                                                          # somebody has just let go of it
        sf.heavy_bag(K, DX - 23, SY(0, 1.35), z=z0 + .58, h=1.05, top=4.2, words='', name='bag')
    p = Matrix.Translation((X(DX - 23), 1.35, 4.2))
    for q in o:
        if 'heavy bag' in q.name:
            q.matrix_world = p @ Matrix.Rotation(-.15, 4, 'Y') @ p.inverted() @ q.matrix_world
    # ---- left: a lit window, under it the bicycle that waits for somebody with patience
    f = Face(-20, 300, 40, name='extras')
    f.g.build()
    g = G('window')
    wa, wb, wc, we = X(40), X(66), Z(180), Z(149)
    g.quad(wa, wb, wc, we, -.02, roomwall('#d89a50', '#ffb850', 1.5, 1.2, 2.5))
    for p in ((wa - .06, wb + .06, we - .02, we + .07), (wa - .10, wb + .10, wc - .10, wc), (wb - .02, wb + .06, wc, we), (X(53) - .02, X(53) + .02, wc, we), (wa, wb, (wc + we) / 2 - .02, (wc + we) / 2 + .02)):
        g.box(p[0], p[1], -.09, .0, p[2], p[3], CS if p[3] > we or p[3] == wc else paint('#2a4a7a', .5))
    g.build()
    g = G('bike')
    st.bike(g, 63, 219.5, c='#c83a34')
    g.build()
    card(hand(('CHAIN IS', 'OFF AGAIN'), '#fff4d0', '#2a2430', 260, 150), X(64), .70, .46, .27, y=-.52, rot=-.07, glow=.1, name='card sharp')
    g = G('chain noink')                                                       # it hangs down to the ground and lies there in a curl
    c0 = X(70)
    g.tube([(c0 - .20, -.46, .30), (c0 - .12, -.47, .10), (c0 - .02, -.50, .012), (c0 + .16, -.56, .012), (c0 + .26, -.50, .012), (c0 + .14, -.45, .012), (c0 + .02, -.52, .012)], .014, metal('#8a8078', .4, .3, .3), 6)
    g.build()
    # ---- right: the board, a flower pot
    rows = ('OPEN', 'MON-SAT', '3 - 9', 'TONIGHT:', 'LATE')
    card(hand(rows, '#26383a', ('#ffd860', '#f4f0e8', '#f4f0e8', '#ff9a8a', '#ff9a8a'), 300, 500, rim='#b08450'), X(194), Z(172), .84, 1.40, y=-.05, glow=.10, name='card sharp')
    g = G('board')
    g.box(X(194) - .45, X(194) + .45, -.045, 0, Z(172) - .73, Z(172) + .73, wood('#8a5a34'))
    g.build()
    pottery(g := G('pot'), X(187), -.30, 0, .17, 'flowers')
    g.build()
    g = G('ball')
    g.ball(X(203), D(223), .12, .12, paint('#d8742a', .6, .1, .2), 18)
    g.build()
    st.chalk(K, 'hopscotch', 176, 222.5, 40, 6)


def door_gloves(K):
    """a pair in the smallest size"""
    g = G('small gloves')
    RD, WH = paint('#d8342c', .35, .1, .15, coat=.3), flat('#fff4e0', .6)
    hx, z = X(DX - HW - 9) - .36 + .22, SILL + .90
    for s, dz in ((-1, -.13), (1, -.21)):
        g.tube([(hx + .01 * s, -.26, z + .015), (hx + .06 * s, -.27, z + dz * .5), (hx + .085 * s, -.27, z + dz)], .008, WH, 5)
        glove(g, hx + .085 * s, -.27, z + dz, RD, WH, 1.25, s)
    g.build()


def build(K):
    gym(K)
    door_gloves(K)
    person('benny', X(DX + 18), -.10, SILL, 'talk', 1, flip=True, glow=GLOW['benny'])
    # two of them: one on the steps, one who has run all the way with her bag
    person('towna', X(DX - 21), -.50, SILL * 2 / 3, 'walk', 1, k=.62, dress=5, glow=GLOW['kids'])
    d = D(222.5)
    person('townd', X(83), d, 0, 'walk', 1, k=.62, dress=4, glow=GLOW['kids'])
