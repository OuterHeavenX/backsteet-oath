"""A Hundred Lamps, the small pictures of Line 4: the pictograms on the door cards, their little marks, the things of the story,
the record shelf. gen_icons.py loads this file. The letters and the large papers are in gen_papers.py.

  dr_*    26 x 26 units at density 4 (104 texels): white enamel on bottle green, exactly one red part
  mk_*     9 x 9 units at density 4
  disc_*, rec_*  40 x 40 units at density 4
  the rest 16 x 16 units at density 2, like every other icon"""
import math

import numpy as np

from gen_icons import icon, new, fin, weapon_icon, REG, CREAM
from vec import hx, mix, bez, star_pts, ell_pts, rot_pts, INK, F_COND_B
from line_kit import U, wave, turn
import items_line

_before = set(REG)
GREEN, GREEN_D, GREEN_L, GOLD, ENAMEL, RED = hx('#1d4b3d'), hx('#123229'), hx('#2f6a57'), hx('#d8b25a'), hx('#f8f5ea'), hx('#ea3a2c')


# ------------------------------------------------------------------------------------------------ door pictograms
class Sign:
    """White strokes and one red part. What is red keeps a narrow green gap to what is white."""
    def __init__(self):
        self.L = U(26, 26, 4, 4)
        self.w = np.zeros((self.L.H, self.L.W), np.float32)
        self.red = self.w.copy()

    def s(self, *lines, w=2.0, closed=False):
        for p in lines:
            self.w = np.maximum(self.w, self.L.stroke(p, w, closed))

    def f(self, *masks):
        for m in masks:
            self.w = np.maximum(self.w, m)

    def cut(self, *masks):
        for m in masks:
            self.w = self.w * (1 - m)

    def r(self, m, gap=.9, over=True):
        if over:
            self.w = self.w * (1 - self.L.dil(m, gap))
        else:
            m = m * (1 - self.L.dil(self.w, gap))
        self.red = np.maximum(self.red, m)

    def done(self):
        L = self.L
        plate = L.rect(.9, .9, 25.1, 25.1, r=3.4)
        L.lin(plate, GREEN_L, GREEN, (4, 0), (13, 20))
        L.fill(np.clip(plate - L.shift(plate, -.7, -.8), 0, 1), GREEN_D)
        rule = np.clip(L.rect(1.7, 1.7, 24.3, 24.3, r=2.7) - L.rect(2.2, 2.2, 23.8, 23.8, r=2.3), 0, 1)
        L.fill(rule, GOLD, .9)
        both = np.maximum(self.w, self.red)
        L.fill(L.shift(both, .45, .6), GREEN_D, .85)
        L.cel(self.w, ENAMEL, light=(-.6, -1), sh_off=.3, li_off=0, sh=hx('#c4d0cc'))
        L.cel(self.red, RED, light=(-.6, -1), sh_off=.4, li_off=.3, sh=hx('#b01c30'), li=hx('#ff8a6a'))
        L.outline(.9, INK)
        return L.image()


def door(name):
    def reg(fn):
        def make():
            s = Sign()
            fn(s, s.L)
            return s.done()
        REG['dr_' + name] = make
        return fn
    return reg


@door('check')
def _(s, L):
    t = lambda p: turn(p, -14, 13, 13)
    s.f(L.poly(t([(4, 7.2), (22, 7.2), (22, 18.8), (4, 18.8)])))
    s.cut(*[L.circle(*t([(x, 13)])[0], 1.9) for x in (3.8, 22.2)])
    s.cut(L.stroke(t([(8.0, 10.4), (11.4, 10.4)]), 1.3), L.stroke(t([(8.0, 13), (10.4, 13)]), 1.3), L.stroke(t([(8.0, 15.6), (11.4, 15.6)]), 1.3))
    s.r(L.circle(*t([(16.0, 13)])[0], 2.9))


@door('gate')
def _(s, L):
    bar = L.rect(3, 12.0, 23, 17.0, r=.6)
    s.f(bar)
    s.cut(*[L.poly([(x, 17.1), (x + 2.6, 11.9), (x + 5.0, 11.9), (x + 2.4, 17.1)]) for x in (4.2, 9.6, 15.0)])
    s.s([(3.9, 12.4), (22.1, 12.4)], [(3.9, 16.6), (22.1, 16.6)], w=.9)
    s.s([(6.6, 17), (6.6, 22)], [(19.4, 17), (19.4, 22)], [(4.4, 22.4), (8.8, 22.4)], [(17.2, 22.4), (21.6, 22.4)])
    s.f(L.rect(9.4, 10.0, 16.6, 12.4, r=.4))
    s.r(L.poly([(10.2, 9.6), (10.2, 6.8)] + bez((10.2, 6.8), (10.2, 3.6), (13, 3.6)) + bez((13, 3.6), (15.8, 3.6), (15.8, 6.8)) + [(15.8, 9.6)]), .5)


@door('trunks')
def _(s, L):
    for x0, y0, x1, y1 in ((3.4, 16.4, 22.6, 22.8), (5.4, 9.8, 20.2, 15.4), (8.2, 4.2, 18.8, 8.8)):
        s.f(L.rect(x0, y0, x1, y1, r=1))
    s.cut(L.rect(8.8, 9.6, 10.0, 15.6), L.rect(15.6, 9.6, 16.8, 15.6), L.rect(12.9, 4, 14.1, 9), L.rect(11.4, 16.2, 14.6, 17.9), L.rect(6.4, 16.2, 7.6, 23))
    s.r(L.rect(17.2, 15.9, 20.0, 23.2, r=.4), .8)


@door('lost')
def _(s, L):
    s.s([(4.2, 9.2), (21.8, 9.2), (21.8, 21.6), (4.2, 21.6)], closed=True)
    s.s([(9.6, 8.8), (9.6, 5.2), (16.4, 5.2), (16.4, 8.8)])
    s.f(*[L.circle(x, y, 1.0) for x in (4.2, 21.8) for y in (9.2, 21.6)])
    q = L.stroke([(10.4, 13.6)] + bez((10.4, 13.6), (10.4, 11.2), (13, 11.2)) + bez((13, 11.2), (15.6, 11.2), (15.6, 13.3)) + bez((15.6, 13.3), (15.6, 14.9), (13, 15.4), (13, 17.0)), 2.1)
    s.r(np.maximum(q, L.circle(13, 19.6, 1.15)), .6)


@door('phone')
def _(s, L):
    t = lambda p: turn(p, -10, 13, 9)
    s.f(L.poly(t(bez((4.6, 9.2), (6.0, 3.2), (13, 3.2)) + bez((13, 3.2), (20, 3.2), (21.4, 9.2)) + bez((17.8, 9.4), (17.2, 7.2), (13, 7.2)) + bez((13, 7.2), (8.8, 7.2), (8.2, 9.4)))))
    s.f(L.poly(t([(3.2, 8.0), (9.6, 8.0)] + bez((9.6, 8.0), (9.8, 13.4), (6.4, 13.4)) + bez((6.4, 13.4), (3.0, 13.4), (3.2, 8.0)))), L.poly(t([(16.4, 8.0), (22.8, 8.0)] + bez((22.8, 8.0), (23.0, 13.4), (19.6, 13.4)) + bez((19.6, 13.4), (16.2, 13.4), (16.4, 8.0)))))
    n = 220
    c = [(7.0, 15.4)] + [(6.4 + 13.6 * i / n + 1.9 * math.sin(i / n * 2 * math.pi * 4), 19.2 - 2.6 * math.cos(i / n * 2 * math.pi * 4)) for i in range(8, n)] + [(22.6, 17.4)]
    s.r(L.stroke(c, 1.3), .5)


@door('tea')
def _(s, L):
    s.f(L.poly([(3.6, 10.6), (18.4, 10.6)] + bez((18.4, 10.6), (18.2, 19.6), (14.2, 20.0)) + [(7.8, 20.0)] + bez((7.8, 20.0), (3.8, 19.6), (3.6, 10.6))))
    s.s(bez((18.0, 12.4), (23.2, 11.6), (22.4, 15.0), (17.2, 17.2)), w=1.8)
    s.s([(3.8, 22.6), (18.2, 22.6)], w=1.7)
    for x in (8.2, 13.2):
        s.s(bez((x, 8.6), (x - 2.6, 6.6), (x + 2.4, 5.4), (x, 3.4)), w=1.5)
    s.cut(L.stroke([(9.6, 10.4), (9.6, 13)], .9))
    s.r(L.poly([(9.6, 11.9), (12.0, 13.6), (12.0, 18.0), (7.2, 18.0), (7.2, 13.6)]), .75)


@door('dark')
def _(s, L):
    s.s([(9.4 + 5.2 * math.sin(math.radians(a)), 9.4 - 5.2 * math.cos(math.radians(a))) for a in range(-145, 146, 5)])
    s.s([(6.4, 13.6), (7.2, 16.0), (11.6, 16.0), (12.4, 13.6)])
    s.f(L.rect(6.4, 17.6, 12.4, 19.2, r=.6), L.rect(7.4, 20.2, 11.4, 21.8, r=.8))
    s.s([(7.4, 9.0), (8.8, 11.0), (10.0, 9.0), (11.4, 11.0)], w=1.1)
    s.f(L.rect(15.9, 8.4, 22.9, 21.8, r=1.4))
    s.cut(L.rect(17.4, 9.9, 21.4, 20.3, r=.8))
    s.r(L.rect(18.0, 14.6, 20.8, 19.7, r=.7), .2, over=False)


@door('box')
def _(s, L):
    s.f(L.rect(3.2, 18.2, 22.8, 22.6, r=1.2))
    for x, a in ((6.4, -14), (19.6, 16)):
        p = turn([(x, 18.4), (x, 8.2)], a, x, 18.4)
        s.s(p)
        s.f(L.circle(*p[1], 2.2))
    s.cut(*[L.rect(x - 1.9, 19.7, x + 1.9, 21.1, r=.6) for x in (6.4, 13, 19.6)])
    s.r(np.maximum(L.stroke([(13, 17.0), (13, 7)], 2.1), L.circle(13, 6.2, 2.9)), .8)


@door('choir')
def _(s, L):
    def singer(x, y, k):
        s.f(L.circle(x, y, 3.6 * k), L.poly([(x - 1.8, y + 4.5 * k), (x + 1.8, y + 4.5 * k)] + bez((x + 1.8, y + 4.5 * k), (x + 3.7, y + 5.2 * k), (x + 3.5, 23)) + [(x - 3.5, 23)] + bez((x - 3.5, 23), (x - 3.7, y + 5.2 * k), (x - 1.8, y + 4.5 * k))))
    singer(13, 7.2, 1.16)                                                                          # three of them, and they all mean it
    s.cut(*[L.dil(np.maximum(L.circle(x, 13.0, 3.6), L.rect(x - 3.6, 17.6, x + 3.6, 24, r=1.6)), .9) for x in (6.6, 19.4)])
    for x in (6.6, 19.4):
        singer(x, 13.0, 1.0)
        s.cut(L.ellipse(x, 14.0, 1.6, 1.9))
    mouth = L.ellipse(13, 8.3, 2.2, 2.4)
    s.cut(mouth)
    s.r(L.ellipse(13, 9.5, 2.2, 1.7) * mouth, 0)


@door('whale')
def _(s, L):
    body = [(4.6, 17.0)] + bez((4.6, 17.0), (4.6, 10.6), (12.0, 10.8)) + bez((12.0, 10.8), (17.6, 11.2), (19.2, 14.0)) + bez((19.2, 14.0), (20.6, 13.2), (20.0, 10.6)) + [(17.8, 8.8)] + bez((17.8, 8.8), (20.0, 7.8), (21.2, 9.4)) \
        + bez((21.2, 9.4), (21.8, 7.4), (23.8, 7.6)) + [(22.4, 10.4)] + bez((22.4, 10.4), (23.0, 14.6), (19.6, 17.0))
    s.f(L.poly(body))
    s.cut(L.circle(8.0, 14.0, .85))
    s.s([(3.4, 18.9), (22.6, 18.9)], w=1.9)
    s.s(*[[(x, 21.4), (x, 22.4)] for x in (5.2, 10.4, 15.6, 20.8)], w=2.0)
    jet = np.maximum(L.stroke([(10.6, 9.0), (10.6, 6.4)] + bez((10.6, 6.4), (10.4, 3.2), (7.2, 3.6), (6.4, 6.6)), 1.8), L.stroke([(10.6, 6.8)] + bez((10.6, 6.4), (10.8, 3.2), (14.0, 3.6), (14.8, 6.6)), 1.8))
    s.r(jet, .6)


@door('turnstile')
def _(s, L):
    s.f(L.circle(7.4, 5.4, 2.3))                                                                    # somebody is coming through
    s.s([(6.8, 9.6), (6.2, 15.4)], w=3.4)
    s.s([(6.2, 15.4), (8.8, 18.6), (8.6, 22.4)], [(6.0, 15.4), (5.2, 19.0), (3.9, 22.4)], w=2.0)
    s.s([(7.2, 9.6), (10.4, 11.8)], w=1.7)
    s.f(L.rect(17.4, 8.0, 22.9, 23, r=1.0))
    s.cut(L.stroke([(17.8, 11.8), (20.6, 19.4)], 3.8))
    s.s([(17.8, 11.8), (20.6, 19.4)], [(17.8, 11.8), (12.6, 19.0)], w=2.0)
    s.r(L.stroke([(11.6, 13.6), (16.0, 12.2)], 2.3), .6)
    s.cut(L.circle(17.8, 11.8, 2.9))
    s.f(L.circle(17.8, 11.8, 2.1))


@door('who')
def _(s, L):
    s.f(L.circle(13, 10.6, 7.4), L.poly([(10.4, 15), (15.6, 15), (18.6, 23), (7.4, 23)]))
    eye = L.poly(bez((7.2, 10.6), (13, 4.6), (18.8, 10.6)) + bez((18.8, 10.6), (13, 16.6), (7.2, 10.6)))
    s.r(np.clip(eye - L.circle(13, 10.4, 1.75), 0, 1), .0)
    s.cut(L.circle(13, 10.4, 1.75))


@door('tide')
def _(s, L):
    for y in (17.0, 21.6):
        s.s(wave(3.6, 22.4, y, 1.3, 2.5, math.pi), w=2.0)
    s.s(wave(3.6, 8.6, 12.4, 1.3, .665, math.pi), wave(17.4, 22.4, 12.4, 1.3, .665, math.pi + .84), w=2.0)
    s.r(np.maximum(L.poly([(13, 3.0), (18.0, 8.4), (8.0, 8.4)]), L.rect(11.6, 8.0, 14.4, 14.2, r=.4)), .8)


@door('mail')
def _(s, L):
    s.f(L.rect(3.2, 6.2, 22.8, 20.4, r=1.2))
    s.cut(L.stroke([(3.4, 7.2), (13, 14.8), (22.6, 7.2)], 1.3), L.stroke([(3.8, 19.8), (9.6, 13.6)], 1.0), L.stroke([(22.2, 19.8), (16.4, 13.6)], 1.0))
    s.r(L.circle(13, 14.2, 3.4), .8)


@door('hush')
def _(s, L):
    s.f(L.circle(13, 12.2, 9.6))
    for sx in (-1, 1):
        s.cut(L.stroke(bez((13 + sx * 2.0, 7.8), (13 + sx * 3.8, 9.8), (13 + sx * 5.8, 7.8)), 1.3))
    hand = np.maximum.reduce([L.stroke([(13, 13.4), (13, 20)], 2.7), L.rect(11.6, 18.6, 19.6, 23.4, r=1.7)])
    s.cut(L.dil(hand, .9))
    s.f(hand)
    s.cut(L.stroke([(14.9, 20.4), (17.6, 20.4)], .7), L.stroke([(14.9, 22.0), (17.6, 22.0)], .7))
    lips = L.poly(bez((7.8, 15.2), (10.6, 12.6), (13, 13.8)) + bez((13, 13.8), (15.4, 12.6), (18.2, 15.2)) + bez((18.2, 15.2), (13, 20.6), (7.8, 15.2)))
    s.r(np.clip(lips - L.dil(hand, .9), 0, 1), .8)


@door('car')
def _(s, L):
    s.f(L.rect(3.2, 14.6, 22.8, 17.0, r=.6))
    s.s([(10.0, 15), (13, 8.4), (16.0, 15)], w=1.8)
    s.s([(5.4, 10.6), (20.6, 6.0)], w=2.0)
    s.s([(5.4, 9.4), (5.4, 11.8)], [(20.6, 4.8), (20.6, 7.2)], w=1.8)
    s.s(ell_pts(7.6, 20.0, 2.2, 2.2), w=1.7)
    s.s([(3.0, 23.3), (23, 23.3)], w=.9)
    s.r(L.circle(18.4, 20.0, 3.1), .7)


@door('express')
def _(s, L):
    s.s([(6.0, 22.4), (6.0, 3.9), (17.4, 3.9), (17.4, 22.4)])
    s.f(L.poly([(16.6, 3.2), (22.2, 5.8), (22.2, 22.6), (16.6, 23.4)]))
    s.s([(3.4, 22.4), (8, 22.4)], w=2)
    s.r(np.maximum(L.rect(3.4, 11.7, 14.6, 14.7, r=.4), L.poly([(13.6, 8.2), (20.4, 13.2), (13.6, 18.2)])), .8)


@door('senior')
def _(s, L):
    s.f(L.poly([(5.8, 15.6)] + bez((5.8, 15.6), (1.4, 10.6), (3.6, 8.0)) + bez((3.6, 8.0), (13, 1.0), (22.4, 8.0)) + bez((22.4, 8.0), (24.6, 10.6), (20.2, 15.6))))
    s.f(L.poly([(5.8, 16.7), (20.2, 16.7), (20.2, 18.4)] + bez((21.4, 19.4), (13, 24.8), (4.6, 19.4)) + [(5.8, 18.4)]))
    s.r(np.maximum(L.poly(star_pts(8.7, 10.6, 3.6, 1.55, 5)), L.poly(star_pts(17.3, 10.6, 3.6, 1.55, 5))), .0)


@door('cake')
def _(s, L):
    top = [(3.4, 12.6), (18.6, 7.8)] + bez((18.6, 7.8), (22.8, 9.6), (22.8, 12.6))
    s.f(L.poly(top), L.poly([(3.4, 13.8), (22.8, 13.8), (22.8, 22.0), (3.4, 22.0)]))
    s.cut(L.stroke([(3.2, 17.9)] + wave(3.4, 23, 17.9, .5, 3)[1:], 1.3))
    s.r(L.circle(14.6, 6.6, 2.9), .8)


@door('moles')
def _(s, L):
    s.f(L.rect(6.9, 6, 9.1, 15, r=.2), L.poly([(4.0, 13.6), (12.0, 13.6), (12.0, 18.4)] + bez((12.0, 18.4), (11.6, 21.6), (8, 23.2)) + bez((8, 23.2), (4.4, 21.6), (4.0, 18.4))))
    s.s([(5.2, 4.4), (10.8, 4.4), (9.2, 7.2), (6.8, 7.2)], w=1.5, closed=True)
    s.s(bez((15.6, 10.8), (18.4, 3.4), (21.2, 10.8)), w=1.4)
    s.f(L.rect(14.8, 10.4, 22.0, 12.0, r=.5), L.rect(14.4, 20.4, 22.4, 22.4, r=.6))
    s.r(L.rect(15.4, 12.7, 21.4, 19.7, r=1.6), .0)


@door('last')
def _(s, L):
    s.f(L.circle(13, 4.7, 1.7), L.poly([(3.6, 18.4)] + bez((3.6, 18.4), (7.0, 16.0), (7.0, 10.8)) + bez((7.0, 10.8), (7.4, 5.0), (13, 5.0)) + bez((13, 5.0), (18.6, 5.0), (19.0, 10.8)) + bez((19.0, 10.8), (19.0, 16.0), (22.4, 18.4))))
    s.cut(L.stroke([(6.8, 15.6), (19.2, 15.6)], .9))
    s.r(np.clip(L.circle(13, 20.0, 3.2) - L.rect(3, 10, 23, 19.3), 0, 1), .0)


@door('clear')
def _(s, L):
    s.f(L.circle(6.6, 4.3, 1.5))
    s.s([(6.6, 5), (6.6, 19)])
    s.s([(3.4, 19.2), (22.6, 19.2)], w=1.7)
    s.s(*[[(x, 21.6), (x, 22.6)] for x in (5.2, 10.4, 15.6, 20.8)], w=2.0)
    s.r(L.poly([(8.5, 4.6)] + bez((8.5, 4.6), (12.4, 2.8), (15.6, 5.0)) + bez((15.6, 5.0), (18.6, 7.0), (22.6, 5.0)) + bez((22.6, 14.0), (18.6, 16.0), (15.6, 14.0)) + bez((15.6, 14.0), (12.4, 11.8), (8.5, 13.6))), .0)


# ------------------------------------------------------------------------------------------------ marks of a door card
def mark(name):
    def reg(fn):
        def make():
            L = U(9, 9, 4, 6)
            fn(L)
            L.outline(.75, INK)
            return L.image()
        REG['mk_' + name] = make
        return fn
    return reg


@mark('cup')
def _(L):
    L.fill(L.stroke(bez((5.8, 3.6), (8.4, 3.2), (8.0, 5.6), (5.6, 6.0)), .9), CREAM)
    L.bare(L.poly([(1.2, 3.0), (6.4, 3.0)] + bez((6.4, 3.0), (6.4, 7.0), (4.8, 7.2)) + [(2.8, 7.2)] + bez((2.8, 7.2), (1.2, 7.0), (1.2, 3.0))), CREAM, .5, .0)
    L.fill(L.rect(1.0, 7.5, 6.6, 8.1, r=.2), CREAM)
    for x in (2.8, 4.8):
        L.fill(L.stroke(bez((x, 2.4), (x - .8, 1.8), (x + .3, .9)), .6), CREAM)


@mark('note')
def _(L):
    L.bare(L.ellipse(2.5, 7.0, 1.5, 1.15, -18), CREAM, .3, 0)
    L.bare(L.ellipse(6.7, 6.2, 1.5, 1.15, -18), CREAM, .3, 0)
    L.fill(np.clip(L.poly([(3.2, 1.7), (8.1, .9), (8.1, 2.7), (3.2, 3.5)]) + L.rect(3.2, 2, 3.95, 7) + L.rect(7.35, 1.4, 8.1, 6.2), 0, 1), CREAM)


@mark('letter')
def _(L):
    m = L.bare(L.rect(.9, 2.0, 8.1, 7.2, r=.4), CREAM, .5, 0)
    L.fill(L.stroke([(1.0, 2.4), (4.5, 5.1), (8.0, 2.4)], .6) * m, hx('#6a5238'))


@mark('new')
def _(L):
    L.bare(L.rect(.8, 2.0, 8.2, 7.0, r=1.0), CREAM, .45, 0)
    L.fill(L.text('NEW', F_COND_B, 4.7, 4.5, 4.55, 'mm', .12), hx('#a8231f'))


# ------------------------------------------------------------------------------------------------ the story
@icon('white_bottle')
def _():
    """The White One. Twice a day, with water."""
    it = new()
    L = it.L
    t = lambda p: rot_pts(p, 7, 16, 16)
    it.part(L.poly(t([(9, 11.4), (12.2, 8.8), (19.8, 8.8), (23, 11.4), (23, 28), (21.8, 29.4), (10.2, 29.4), (9, 28)])), hx('#f4f3ee'), sh_off=2.4)
    it.part(L.poly(t([(11, 3), (21, 3), (21, 8.6), (11, 8.6)])), hx('#e9e4d6'), sh_off=1.4)
    for x in (13.4, 16, 18.6):
        it.line(t([(x, 4), (x, 7.6)]), .7, hx('#b0a89a'))
    lab = L.poly(t([(9, 14.6), (23, 14.6), (23, 25.6), (9, 25.6)]))
    L.fill(lab, hx('#8fb8c8'))
    L.fill(L.poly(t([(9, 15.6), (23, 15.6), (23, 24.6), (9, 24.6)])), hx('#fdfaf0'))
    x, y = t([(12.9, 20)])[0]
    L.fill(L.poly(star_pts(x, y, 3.3, 1.9, 8)), hx('#f0a830'))                                      # one in the morning
    x, y = t([(19.2, 20)])[0]
    L.fill(np.clip(L.circle(x, y, 2.9) - L.circle(x + 1.5, y - .9, 2.4), 0, 1), hx('#3a5a94'))        # one at night
    it.line(t([(10.8, 12.4), (10.8, 14)]), .9, (255, 255, 255))
    return fin(it)


@icon('mailbag')
def _():
    it = new()
    L = it.L
    hide = hx('#a8683a')
    it.part(np.clip(L.stroke(bez((5.4, 14), (6, 1.4), (26, 1.4), (26.6, 14)), 2.4), 0, 1), mix(hide, INK, .25), sh_off=.6, li_off=.4)
    for x, c in ((9.4, -10), (14.6, 4), (20, -4)):
        it.part(L.poly(rot_pts([(x - 1, 6), (x + 5, 6), (x + 5, 14), (x - 1, 14)], c, x, 10)), hx('#f0e2bc'), sh_off=.6)
    it.part(L.poly([(3.4, 11), (28.6, 11), (29.4, 26.4), (27, 29), (5, 29), (2.6, 26.4)]), hide, sh_off=2.0)
    flap = it.part(L.poly([(3, 10), (29, 10), (28.6, 20.4), (25.4, 22.4), (6.6, 22.4), (3.4, 20.4)]), mix(hide, hx('#e0a060'), .28), sh_off=1.4)
    L.fill(L.text('MAIL', F_COND_B, 10.4, 16, 16.1, 'mm', .5) * flap, hx('#fff0c8'))
    it.part(L.rect(6.4, 20, 9.6, 26, r=.6), hx('#6a3c24'), sh_off=.5)
    it.part(L.rect(6.6, 22.2, 9.4, 25, r=.4), hx('#f0c050'), sh_off=.6, li_off=.4)
    for p in ([(21.4, 21), (25.8, 25.8)], [(25.8, 21), (21.4, 25.8)], [(23.6, 20.4), (23.6, 27.4)]):   # the other buckle is string
        it.line(p, 1.0, hx('#fff4dc'))
    return fin(it)


@icon('ticket1')
def _():
    """Ticket No. 1: one child, one way."""
    it = new()
    L = it.L
    t = lambda p: rot_pts(p, -13, 16, 16)
    card = it.part(L.poly(t([(1.6, 9.2), (2.8, 8), (29.2, 8), (30.4, 9.2), (30.4, 22.8), (29.2, 24), (2.8, 24), (1.6, 22.8)])), hx('#e9d9b0'), sh_off=1.2, li_off=.8)
    blue = hx('#3f62a8')
    for y in (10.4, 21.6):
        it.line(t(wave(4, 28, y, .7, 5)), 1.1, blue, card)
    L.fill(L.text('1', F_COND_B, 13.4, *t([(22.6, 16)])[0], anchor='mm') * card, hx('#d42a26'))
    L.fill(L.stroke(t([(20.4, 20), (24.8, 20)]), 1.1), hx('#d42a26'))
    for x1, y in ((15.6, 13.6), (13.6, 16), (15.6, 18.4)):
        it.line(t([(6, y), (x1, y)]), 1.0, mix(blue, INK, .3), card)
    it.line(t([(17.6, 8), (17.6, 24)]), .7, hx('#b89c68'), card)
    return fin(it)


@icon('p_tuna')
def _():
    it = new()
    L = it.L
    t = lambda p: rot_pts(p, -18, 16, 16)
    blue, belly = hx('#3a6a9c'), hx('#dfe9ee')
    it.part(L.poly(t([(23.2, 16)] + bez((23.2, 16), (27, 13), (29.4, 6.6)) + bez((29.4, 6.6), (27.6, 16), (29.8, 25)) + bez((29.8, 25), (26.4, 19), (23.2, 16)))), blue, sh_off=.8)
    it.part(L.poly(t([(12, 10), (18.8, 4.8), (17.8, 11)])), hx('#f0c23a'), sh_off=.6)
    it.part(L.poly(t([(13, 21), (19.4, 27.0), (18, 20)])), hx('#f0c23a'), sh_off=.6)
    body = L.poly(t(bez((1.4, 16.6), (7, 7.4), (16, 8.4), (25.4, 15.4)) + bez((25.4, 16.8), (16, 24.6), (7, 24), (1.4, 16.6))))
    it.part(body, blue, sh_off=0, li_off=1.0)
    L.fill(L.poly(t(bez((1.4, 17.2), (9, 16), (17, 15.6), (25.4, 16.2)) + bez((25.4, 17), (16, 25.4), (6, 25), (1.4, 17.2)))) * body, belly)
    L.fill(L.poly(t(bez((3, 20), (10, 23.4), (18, 21.4), (25, 16.8)) + [(25, 26), (3, 26)])) * body, hx('#a8bccc'))
    for k in range(4):                                                                             # finlets
        L.fill(L.poly(t([(19.2 + k * 1.4, 10.6 + k), (20.4 + k * 1.4, 9.2 + k), (20.4 + k * 1.4, 11.6 + k)])), hx('#f0c23a'))
    x, y = t([(6.0, 14.8)])[0]
    L.fill(L.circle(x, y, 1.9), (255, 255, 255)); L.fill(L.circle(x - .1, y + .2, 1.1), INK)
    it.line(t(bez((1.8, 18), (3.6, 19.4), (5.4, 18.8))), .8, hx('#2a3a54'))
    it.line(t(bez((9.4, 12), (11.2, 15.4), (9.6, 19.4))), .9, hx('#24466c'))
    return fin(it)


@icon('p_whistle')
def _():
    it = new()
    L = it.L
    brass = hx('#e8b648')
    it.part(np.clip(L.circle(6.8, 9.6, 3.6) - L.circle(6.8, 9.6, 1.9), 0, 1), hx('#c8924a'), sh_off=.5, li_off=.4)
    it.line(bez((5, 7.6), (1.6, 1.6), (12, 1.4), (19, 4.4)), 1.7, hx('#d42a26'))
    body = np.clip(L.circle(12, 18.8, 9.2) + L.poly([(12, 9.6), (29.6, 9.6), (29.6, 16.6), (20, 16.6)]), 0, 1)
    it.part(body, brass, sh_off=2.4, li_off=1.2, li=hx('#fff0b0'), sh=hx('#a86e2c'))
    L.fill(L.poly([(16.6, 9), (21.6, 9), (19.4, 13.4), (16.6, 13.4)]), hx('#3a2618'))
    it.part(L.circle(12, 18.8, 5), hx('#c8902e'), sh_off=-1.2, li_off=0, contour=False)
    L.fill(np.clip(L.circle(12, 18.8, 5) - L.circle(12, 18.8, 4.2), 0, 1), hx('#7a4a20'))
    L.fill(L.text('4', F_COND_B, 9, 12, 18.8, 'mm'), hx('#5a3416'))
    it.line([(24.6, 11), (28.4, 11)], 1.0, hx('#fff6d0'))
    it.line(bez((5, 17), (5.6, 13.4), (8.6, 12.0)), 1.2, hx('#fff6d0'))
    return fin(it)


@icon('insp_mark')
def _():
    """A white cap from above. They are quite harmless from above."""
    it = new()
    L = it.L
    it.part(L.circle(16, 16, 13.8), hx('#d8302a'), sh_off=1.6)
    L.fill(L.circle(16, 16, 10.8), hx('#7fa0d0'))
    it.part(L.poly(bez((7.6, 18), (9, 29.6), (23, 29.6), (24.4, 18))), hx('#2a2438'), sh_off=0, li_off=.8, li=hx('#6a6484'))
    it.part(L.ellipse(16, 14.2, 10, 8.8), hx('#f8f5ee'), sh_off=2.2, li_off=0)
    L.fill(np.clip(L.ellipse(15.8, 13.8, 6.4, 5.4) - L.ellipse(15.8, 13.8, 5.4, 4.4), 0, 1), hx('#b8bccc'))
    it.part(L.circle(16, 21.6, 1.9), hx('#f0c040'), sh_off=.4, li_off=.4)
    return fin(it)


for _w in items_line.WEAPONS:
    REG['w_' + _w] = weapon_icon(_w)

import icons_records  # noqa: E402,F401   the record shelf

IDS = [i for i in REG if i not in _before]
