"""Act IV: things people hit you with, politely. Drawn like the weapons of gen_items.py (grip left, density 2)."""
import numpy as np

from gen_items import Item, WHITE
from vec import hx, mix, bez, ell_pts, F_COND_B, INK

BURGUNDY, BRASS, SILVER = hx('#8a2438'), hx('#d8a848'), hx('#c4ccd8')


def w_umbrella():
    """furled, burgundy and cream like the one the umbrella man opens (chars/wear_desk.py), with a golden crook"""
    it = Item(66, 14)
    L = it.L
    cloth = L.poly([(18, 7), (24, 3.0), (52, 5.4), (56, 7), (52, 8.6), (24, 11.0)])
    it.part(cloth, BURGUNDY)
    for x in range(22, 56, 8):                                                                       # the stripes run round it
        L.fill(L.poly([(x, 2), (x + 4, 2), (x + 7.4, 12), (x + 3.4, 12)]) * cloth, hx('#f2e4cc'), 1.)
    for y0, y1 in ((4.6, 6.2), (9.4, 7.8)):
        it.line([(23, y0), (54, y1)], 0.5, mix(BURGUNDY, INK, .55))
    it.part(L.rect(55.5, 6.2, 63, 7.8), BRASS)
    it.part(L.rect(12, 5.8, 19, 8.2, r=.6), BRASS)
    hook = L.stroke(bez((13, 7), (3, 6.4), (2.6, 11.6)), 2.6)                                         # the crook
    it.part(hook, hx('#d98a3a'))
    it.spec(34, 5.2, 6, .5, .5)
    return it.done(), (13, 7), (63, 7)


def w_golf_club():
    it = Item(68, 18)
    L = it.L
    it.part(L.rect(18, 5.2, 58, 6.8), SILVER)
    it.part(L.rect(4, 4.4, 20, 7.6, r=1), hx('#3a2c34'))
    for x in range(6, 20, 3):
        it.line([(x, 4.4), (x + 1.4, 7.6)], .6, hx('#6a5260'))
    it.part(L.poly([(56, 4.6), (60, 4.4), (64.5, 9), (65, 14.6), (61.5, 15.6), (57, 9)]), hx('#e0e6ee'))
    for k in range(3):
        it.line([(59.6 + k * .7, 9 + k * 1.8), (63.6 + k * .4, 8.6 + k * 1.8)], .5, hx('#8a94a6'))
    it.part(L.rect(53.5, 4.6, 57, 7.4), BURGUNDY)
    return it.done(), (11, 6), (62, 9)


def w_mallet():
    it = Item(48, 28)
    L = it.L
    it.part(L.rect(3, 12.2, 33, 15.8, r=1), hx('#d8a868'))
    it.part(L.rect(4, 11.8, 13, 16.2, r=1), hx('#f0e6d0'))
    for x in (6, 8.6, 11.2):
        it.line([(x, 11.8), (x + 1.2, 16.2)], .6, hx('#b8a888'))
    it.part(L.rect(29, 3, 44, 25, r=2.4), hx('#5ab0dc'))                                              # sky blue and cream: a Strand's
    for y0 in (7, 17.6):
        it.part(L.rect(29, y0, 44, y0 + 3.4), hx('#f4ead2'), contour=False)
    it.part(L.rect(28.4, 2.4, 44.6, 5, r=1), BRASS)
    it.part(L.rect(28.4, 23, 44.6, 25.6, r=1), BRASS)
    it.spec(33, 11.6, 1.2, 3, .55)
    return it.done(), (9, 14), (42, 14)


def w_cloche():
    it = Item(40, 30)
    L = it.L
    dome = L.poly(ell_pts(20, 22, 15, 16, a0=180, a1=360, n=40))
    it.part(dome, SILVER)
    L.fill(L.poly(ell_pts(14, 20, 3, 9, rot=16)) * dome, WHITE, .75)
    L.fill(L.poly(ell_pts(27, 20, 1.4, 6, rot=-18)) * dome, WHITE, .35)
    it.part(L.rect(3, 21.4, 37, 25, r=1.6), hx('#e4e9f0'))
    it.part(L.circle(20, 4.8, 2.4), BRASS)
    it.line([(6, 23.4), (34, 23.4)], .6, hx('#8a94a6'))
    return it.done(), (20, 20), (36, 20)


def w_milk_bottle():
    it = Item(30, 14)
    L = it.L
    body = np.clip(L.rect(3, 2.4, 18, 11.6, r=1.6) + L.poly([(17, 2.6), (22, 5), (22, 9), (17, 11.4)]) + L.rect(21, 5, 26, 9, r=.8), 0, 1)
    it.part(body, hx('#eef4f6'))
    L.fill(L.rect(3, 6.4, 18, 11.6) * body, hx('#cfdde6'), .55)
    it.part(L.rect(24.6, 4.4, 27.4, 9.6, r=.8), hx('#d8402e'))
    L.fill(L.rect(7, 2.4, 9.4, 11.6) * body, hx('#d8402e'), .9)
    L.fill(L.rect(11, 2.4, 12.4, 11.6) * body, hx('#5ab0dc'), .9)
    it.spec(13, 4.2, 5, .7, .8)
    return it.done(), (8, 7), (27, 7)


def w_baseball():
    it = Item(18, 18)
    L = it.L
    ball = L.circle(9, 9, 6.4)
    it.part(ball, hx('#f6efe0'))
    for s in (-1, 1):
        p = bez((9 + s * 6.6, 3.6), (9 + s * 1.6, 9), (9 + s * 6.6, 14.4))
        it.line(p, .8, hx('#cc3030'), ball)
        for k in (4, 8, 12, 16, 20):
            x, y = p[k]
            it.line([(x - 1.1, y - .5 * s), (x + 1.1, y + .5 * s)], .5, hx('#cc3030'), ball)
    return it.done(), (9, 9), (16, 9)


def w_trunk():
    it = Item(60, 40)
    L = it.L
    box = L.rect(3, 5, 57, 37, r=3)
    it.part(box, hx('#8a5a34'), sh_off=3)
    for x0 in (11, 27.5, 44):                                                                         # wooden ribs
        it.part(L.rect(x0, 4.4, x0 + 5, 37.6, r=1), hx('#c08a4e'))
    it.part(L.rect(2.6, 18, 57.4, 21, r=.8), hx('#5a3a24'))
    for x0, y0 in ((2.4, 4.4), (50.6, 4.4), (2.4, 30.6), (50.6, 30.6)):                               # brass corners
        it.part(L.rect(x0, y0, x0 + 7, y0 + 7, r=1.6), BRASS)
    it.part(L.rect(26, 16, 34, 25, r=1), BRASS)
    L.fill(L.circle(30, 20, 1.2), INK)
    L.fill(L.rect(29.4, 20, 30.6, 23), INK)
    lab = L.poly([(17.4, 8), (26.2, 7.2), (26.8, 14.6), (18, 15.4)])                                  # labels of places it has seen
    it.part(lab, hx('#f0e2b8'))
    L.fill(L.text('OOPS', F_COND_B, 5.2, 22, 11.4, anchor='mm') * lab, hx('#b8302e'))
    it.part(L.ellipse(39, 30, 4.6, 3.8), hx('#6ab0c8'))
    L.fill(L.poly([(35.8, 31), (39, 27.6), (42.2, 31)]), hx('#f4ead2'))
    return it.done(), (30, 26), (54, 20)


def w_cake_box():
    it = Item(46, 38)
    L = it.L
    it.part(L.rect(3, 10, 43, 35, r=1), hx('#f6f0e6'), sh_off=2.4)
    it.part(L.poly([(1.6, 10.6), (6, 5), (40, 5), (44.4, 10.6)]), hx('#fffaf0'))
    it.part(L.rect(20.6, 4.6, 25.4, 35.4), hx('#e8a0b0'), contour=False)
    it.part(L.rect(3, 19, 43, 23), hx('#e8a0b0'), contour=False)
    for s in (-1, 1):                                                                                 # the bow
        it.part(L.poly([(23, 5.4)] + bez((23, 5.4), (23 + s * 11, -2), (23 + s * 9, 7), (23, 6.2))), hx('#f0b4c2'))
    it.part(L.circle(23, 5.6, 1.8), hx('#d8808e'))
    it.part(L.ellipse(11.4, 28.4, 4.2, 3, rot=-20), hx('#f4d43a'))                                    # a lemon, so that nobody makes a mistake
    L.fill(L.text('31', F_COND_B, 10, 34, 29, anchor='mm'), hx('#8a2438'))
    return it.done(), (23, 24), (42, 20)


WEAPONS = {f.__name__[2:]: f for f in (w_umbrella, w_golf_club, w_mallet, w_cloche, w_milk_bottle, w_baseball, w_trunk, w_cake_box)}
